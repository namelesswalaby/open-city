extends Node
## Check: the mill's sluice lever (item 107; core/sluice.gd, core/blocks/sluice.gd, the lever
## "SluiceLever" in mods/base/blocks/mill.tscn). One command, on the game's own map:
##     -- --host --sluice [--port=N] [--sluice-break=reach]
## The host starts its two guests itself (the same program and folder, --join=127.0.0.1 on its
## port, each with a kept-city cache of its own), the second only near the end, and stops them.
##   S1  the mill's square is built: its lever stands there, and its followers (the wheel, the
##       runner stone, their two sounds, the meal) are marked to follow it.
##   S2  with nobody touching it the water is on: the wheel and the runner stone turn.
##   S3  the host's own lever: shut; once eased the wheel and the stone stand still, both sounds
##       are paused and the meal stops.
##   S4  a guest at the lever opens it: the host takes the request.
##   S5  the host shuts it: the guest sees it within a second.
##   S6  the guest's own machine follows it: its wheel and stone stand still, sounds paused.
##   S7  a second press within a second of the last is not heard (once a second at most).
##   S8  a guest out of reach (12 m off) is refused: the sluice stays as it was.
##   S9  a guest who joins late is told: it agrees with the host, and its wheel stands still.
## Ends SLUICE: PASS or FAIL. --sluice-break=reach (on the host) takes the reach check away:
## S8 must FAIL.

const CELL := Vector2i(-64, -67)       # the mill falls' square on the region map (tools/mill_place.gd)
const ID := "mill"
const CHECKS := 9

var main: Node
var failed := 0
var checks := 0
var said: Dictionary = {}       # host: "<peer>:<step>" -> the guest's report
var pids: Array = []            # host: the guests it started
var _watch_from := false        # guest: the sluice's state when "watch" came
var _seen_at := -1.0            # guest: when it changed after that (unix seconds)


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		await _guest()
		return
	get_tree().create_timer(400.0).timeout.connect(func():
		_check(false, "the check finished in 400 s")
		_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var city = main.city
	city.extra_anchors = [city.origin(CELL)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	await _until(func(): return not main.sluice.levers(ID).is_empty(), 90.0)
	var levers: Array = main.sluice.levers(ID)
	var f := _followers()
	_check(not levers.is_empty() and f["turn"] == 2 and f["sound"] == 2 and f["particles"] == 1,
		"S1 the mill's square built in %.1f s: %d lever(s) '%s', followers: %d turning, %d sounds, %d particles (2, 2, 1 wanted)" % [
			(Time.get_ticks_msec() - began) / 1000.0, levers.size(), ID, f["turn"], f["sound"], f["particles"]])
	if levers.is_empty():
		_end()
		return
	var lever: Node3D = levers[0]
	var at_lever: Vector3 = lever.global_position + lever.global_basis.x.normalized() * 1.0 + Vector3(0, 0.1, 0)
	var away: Vector3 = lever.global_position + lever.global_basis.z.normalized() * 12.0 + Vector3(0, 0.5, 0)
	print("SLUICE lever at %s, the spot at it %s, the spot away %s" % [lever.global_position, at_lever, away])
	var me: Node3D = main.local_player()
	me.teleport(at_lever)
	await _wait(2.0)

	var moved := await _moved()
	_check(main.sluice.running(ID) and moved[0] > 0.01 and moved[1] > 0.01,
		"S2 left alone the water is on (%s): in 0.1 s the wheel turned %.3f rad, the stone %.3f" % [main.sluice.running(ID), moved[0], moved[1]])

	var d := me.global_position.distance_to(lever.global_position)
	main.sluice.press(ID)
	await _wait(0.1)
	var shut: bool = not main.sluice.running(ID)
	await _wait(float(lever.ease_seconds) + 0.5)
	moved = await _moved()
	var look := _look()
	_check(shut and moved[0] < 0.0001 and moved[1] < 0.0001 and look["paused"] == 2 and not look["meal"],
		"S3 the host's lever, %.2f m from it: shut (%s, answer '%s'); %.1f s on, in 0.1 s the wheel turned %.4f rad, the stone %.4f; sounds paused %d of 2; meal falling %s" % [
			d, shut, main.sluice.last_answer.get(1, "?"), float(lever.ease_seconds) + 0.5, moved[0], moved[1], look["paused"], look["meal"]])

	# The first guest.
	var a := await _start_guest("a")
	if a == 0:
		for i in CHECKS - checks:
			_check(false, "a guest joined (none in 120 s)")
		_end()
		return
	var a_body: Node3D = main.players.get_node_or_null(str(a))
	a_body.teleport.rpc_id(a, at_lever)
	await _until(func(): return is_instance_valid(a_body) and a_body.global_position.distance_to(lever.global_position) <= float(lever.reach), 30.0)
	await _ask(a, "ready", 60.0)            # (its own copy of the mill built)
	d = a_body.global_position.distance_to(lever.global_position)
	await _ask(a, "press", 5.0)
	await _until(func(): return main.sluice.running(ID), 3.0)
	_check(main.sluice.running(ID) and main.sluice.last_answer.get(a, "?") == "",
		"S4 the guest at the lever (%.2f m, as the host sees it) opens it: open %s, the host's answer '%s'" % [d, main.sluice.running(ID), main.sluice.last_answer.get(a, "?")])

	await _wait(1.1)
	await _ask(a, "watch", 5.0)
	var t0 := Time.get_unix_time_from_system()
	main.sluice.press(ID)
	var r: Dictionary = await _ask(a, "seen", 5.0)
	var late := float(r.get("seen_at", -1.0)) - t0 if float(r.get("seen_at", -1.0)) > 0.0 else INF
	_check(not main.sluice.running(ID) and late <= 1.0 and not bool(r.get("running", true)),
		"S5 the host shuts it: the guest saw it %.3f s later (1 allowed), and shows it shut (%s)" % [late, not bool(r.get("running", true))])

	main.sluice.press(ID)                  # (within a second of the last)
	await _wait(0.3)
	_check(not main.sluice.running(ID) and main.sluice.last_answer.get(1, "") == "too often",
		"S7 a second press 0.3 s after the last is not heard: still shut (%s), the host's note '%s'" % [not main.sluice.running(ID), main.sluice.last_answer.get(1, "")])

	await _wait(float(lever.ease_seconds) + 0.5)
	r = await _ask(a, "look", 5.0)
	_check(int(r.get("turn", 0)) == 2 and float(r.get("wheel", 1.0)) < 0.0001 and float(r.get("stone", 1.0)) < 0.0001 and int(r.get("paused", 0)) == 2 and not bool(r.get("meal", true)),
		"S6 the guest's own mill follows: its wheel turned %.4f rad in 0.1 s, its stone %.4f (%d turning nodes), sounds paused %d of 2, meal falling %s" % [
			float(r.get("wheel", -1.0)), float(r.get("stone", -1.0)), int(r.get("turn", 0)), int(r.get("paused", 0)), r.get("meal", "?")])

	a_body.teleport.rpc_id(a, away)
	await _until(func(): return is_instance_valid(a_body) and a_body.global_position.distance_to(lever.global_position) > 8.0, 10.0)
	await _wait(1.0)
	d = a_body.global_position.distance_to(lever.global_position)
	await _ask(a, "press", 5.0)
	await _wait(1.0)
	_check(not main.sluice.running(ID) and main.sluice.last_answer.get(a, "") != "",
		"S8 the guest %.1f m from the lever (reach %.1f) is refused: still shut (%s), the host's answer '%s'" % [
			d, float(lever.reach), not main.sluice.running(ID), main.sluice.last_answer.get(a, "")])

	# The late joiner.
	var b := await _start_guest("b")
	if b == 0:
		_check(false, "S9 a second guest joined (none in 120 s)")
		_end()
		return
	var b_body: Node3D = main.players.get_node_or_null(str(b))
	b_body.teleport.rpc_id(b, away)
	r = await _ask(b, "ready", 60.0)
	await _wait(1.0)
	r = await _ask(b, "look", 5.0)
	var host_on: bool = main.sluice.running(ID)
	var b_on := bool(r.get("running", true))
	var still := float(r.get("wheel", 1.0)) < 0.0001 and float(r.get("stone", 1.0)) < 0.0001
	_check(b_on == host_on and (host_on or (still and int(r.get("paused", 0)) == 2)),
		"S9 the late joiner agrees: the host's sluice open %s, the guest's %s; its wheel turned %.4f rad in 0.1 s, its stone %.4f, sounds paused %d of 2" % [
			host_on, b_on, float(r.get("wheel", -1.0)), float(r.get("stone", -1.0)), int(r.get("paused", 0))])
	_end()


func _start_guest(tag: String) -> int:
	var had: Array = main.players.get_children().map(func(p): return int(p.peer_id))
	var port := Net.PORT
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
	# Headless and this project, said outright: OS.get_cmdline_args() comes back without --headless and --path,
	# so the guest opened a window (Iteration 293, pool P18); a cache for each port, so two runs share none.
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), "--"])
	args.append_array(["--join=127.0.0.1", "--port=%d" % port, "--sluice", "--bake-dir=sluice_%s_%d" % [tag, port]])
	var pid := OS.create_process(OS.get_executable_path(), args)
	print("SLUICE guest %s started (process %d)" % [tag, pid])
	if pid > 0:
		pids.append(pid)
	var found := 0
	var t := 0.0
	while found == 0 and t < 120.0:
		for p in main.players.get_children():
			if not int(p.peer_id) in had:
				found = int(p.peer_id)
		await _wait(0.25)
		t += 0.25
	print("SLUICE guest %s is peer %d after %.1f s" % [tag, found, t])
	return found


## Asks a guest to do a step and waits for its report ({} if none in `limit` seconds).
func _ask(peer: int, step: String, limit: float) -> Dictionary:
	var key := "%d:%s" % [peer, step]
	said.erase(key)
	guest_step.rpc_id(peer, step)
	await _until(func(): return said.has(key), limit)
	if not said.has(key):
		print("SLUICE no report from %d for '%s' in %.0f s" % [peer, step, limit])
	return said.get(key, {})


@rpc("authority", "call_remote", "reliable")
func guest_step(step: String) -> void:
	var r := {}
	match step:
		"ready":
			await _until(func(): return not main.sluice.levers(ID).is_empty() and _followers()["turn"] == 2, 55.0)
			r = _followers()
			r.erase("nodes")
		"press":
			main.sluice.press(ID)
		"watch":
			_watch_from = main.sluice.running(ID)
			_seen_at = -1.0
		"seen":
			await _until(func(): return _seen_at > 0.0, 3.0)
			r = {"seen_at": _seen_at, "running": main.sluice.running(ID)}
		"look":
			var moved := await _moved()
			r = _look()
			r["wheel"] = moved[0]
			r["stone"] = moved[1]
			r["running"] = main.sluice.running(ID)
	print("SLUICE guest step %s: %s" % [step, r])
	guest_says.rpc_id(1, step, r)


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		said["%d:%s" % [multiplayer.get_remote_sender_id(), step]] = report


func _guest() -> void:
	get_tree().create_timer(400.0).timeout.connect(func(): get_tree().quit())
	Net.shared_changed.connect(func(key, _v):
		if key == "sluices" and _seen_at < 0.0 and main.sluice.running(ID) != _watch_from:
			_seen_at = Time.get_unix_time_from_system())
	while true:
		await _wait(0.5)
		if main.in_game and (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
	get_tree().quit()


# --- both ---

func _followers() -> Dictionary:
	var out := {"turn": 0, "sound": 0, "particles": 0, "nodes": []}
	for n in get_tree().get_nodes_in_group("sluice_followers"):
		if not is_instance_valid(n) or not n.is_inside_tree() or str(n.get_meta("sluice", "")) != ID:
			continue
		out["nodes"].append(n)
		if "run" in n:
			out["turn"] += 1
		elif n is AudioStreamPlayer3D:
			out["sound"] += 1
		elif n is CPUParticles3D or n is GPUParticles3D:
			out["particles"] += 1
	return out


## How far the wheel and the runner stone turn in 0.1 s, [wheel, stone] in radians (0.1 s: the
## runner, at 120 a minute, goes a whole turn in 0.1 s and would seem not to have moved).
func _moved() -> Array:
	var turns: Array = _followers()["nodes"].filter(func(n): return "run" in n)
	if turns.size() < 2:
		return [-1.0, -1.0]
	turns.sort_custom(func(x, y): return float(x.rpm) < float(y.rpm))    # (the wheel is the slow one)
	var a0: Array = turns.map(func(n): return float(n.angle()))
	await _wait(0.1)
	var out: Array = []
	for i in 2:
		out.append(absf(angle_difference(a0[i], float(turns[i].angle()))) if is_instance_valid(turns[i]) else -1.0)
	return out


func _look() -> Dictionary:
	var out := {"turn": 0, "paused": 0, "meal": false}
	for n in _followers()["nodes"]:
		if "run" in n:
			out["turn"] += 1
		elif n is AudioStreamPlayer3D and (n as AudioStreamPlayer3D).stream_paused:
			out["paused"] += 1
		elif (n is CPUParticles3D or n is GPUParticles3D) and n.emitting:
			out["meal"] = true
	return out


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": sluice, ", what)


var _ended := false

func _end() -> void:
	if _ended:
		return
	_ended = true
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: sluice, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("SLUICE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	for pid in pids:
		OS.kill(pid)
	get_tree().quit(1 if failed else 0)
