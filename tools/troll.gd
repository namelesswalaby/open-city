extends Node
## Check: a hostile guest (pool P10; walaby: "if we can make that trollproof somehow"). The host
## starts a guest of its own; the guest sends every request a guest can send the host, over the
## real network, filled with garbage: numbers out of range, NaN and infinity, wrong types, huge
## strings, names and paths of things that are not there or are another player's, the same request
## a hundred times at once, and requests from out of reach.
##     -- --host --troll [--port=N] [--troll-break=NAME]
## Each attack is a verdict. Every one asks that the host
##   - is still running and answering (the guest's next step is reported),
##   - never stalled: no frame of its own longer than STALL_MS while the attack was in flight,
##   - left the other player alone: the host's own body (place, health, life), the car the host
##     drives, the crate the host holds and the one it spawned, the host's mark and look,
##   - holds no NaN or infinite place or speed in any player or thing,
## and each asks one thing of its own (below). The requests, where they are handled:
##   T1  spawn      main.request_spawn: NaN, infinite, huge and flat transforms, far off, 100 at once
##   T2  teleport   main.request_teleport: NaN, infinite, a thousand km off
##   T3  remove     main.request_remove: "../Players/1" (a path to the host's body), the host's car,
##                  held crate and spawned crate, a thing out of reach, huge and empty names
##   T4  weld       main.request_weld, request_unweld, request_undo: the host's things, paths, out of
##                  reach, the same pair a hundred times, undo a hundred times
##   T5  grab       prop.grab_begin, grab_move, grab_end: the host's crate, one out of reach; a NaN,
##                  infinite and far carry target
##   T6  board      vehicle.request_enter, request_ride, request_exit, request_leave_seat: out of
##                  reach, the host's car, seats out of range, a second wheel while driving one
##   T7  drive      vehicle.drive_input, aim_input, request_fire, set_siren, set_horn: NaN and
##                  infinite controls a hundred times; the host's car's controls
##   T8  fire       combat.request_fire, ask_back, request_drown: NaN, infinite and huge aims, a
##                  huge weapon name, a hundred shots at once
##   T9  homes      home.request_take, give_up, door; the chest, the bed, the berth, the hull's
##                  return; huge and empty ids, a hundred at once
##   T10 misc       sluice.request_flip, radio.request_tune (a path to "/root": every bad tune
##                  refused, none breaking), people.ask_about, blood.report_seen, trains._ping, and
##                  the host's own body's teleport and shove (only the host may send those)
##   T11 look       wardrobe.send_look: 500 huge parts, NaN colours (what is kept stays small)
##   T12 mark       world_save._send_mark: empty, short, 200 kB (no new record)
##   T13 report     bug_report._submit: 100 kB of spaces, 20000 log lines (no report kept)
##   T14 types      the wrong type in every kind of argument (the engine must refuse the call)
##   T15 body       the guest's shared body: NaN and huge place, infinite turn, a huge weapon name
## Breaks (each must turn its verdicts to FAIL): --troll-break=spawn (T1), teleport (T2), names
## (T3), others (T3), weld (T4), grab (T5), board (T6), drive (T7), fire (T8), radio (T10), body
## (T15), and
## stall:<attack> (the host sleeps STALL_MS * 2 once during that attack: its frame clause).

const STALL_MS := 500.0
const ATTACKS := ["spawn", "teleport", "remove", "weld", "grab", "board", "drive", "fire", "homes", "misc", "look", "mark", "report", "types", "body"]
const CRATE := "base:crate"
const CAR := "base:sedan"
const Seats := preload("res://core/seats.gd")

var main: Node
var failed := 0
var checks := 0
var pids: Array = []
var said: Dictionary = {}
var guest := 0
var me: Node3D
var things: Dictionary = {}         # name -> node, the host's picture of what the attacks aim at
var _frame_max := 0.0
var _last_us := 0
var _stall_in := ""
var _teleported := 0
var _body_bad := 0
var _undo_mode := ""
var _hearing := false
var _told := ""                     # the last line the game told this machine's player


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	if _last_us > 0:
		_frame_max = maxf(_frame_max, float(now - _last_us) / 1000.0)
	_last_us = now


func _physics_process(_delta: float) -> void:
	if main == null or not multiplayer.is_server():
		return
	main.combat._fall_of.clear()        # (the check's own placing reads as falls)
	if guest != 0:
		var g: Node3D = main.players.get_node_or_null(str(guest))
		if g != null and not Net.finite(g.global_position, 1.0e5):
			_body_bad += 1


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--troll-break="):
			var hole := arg.get_slice("=", 1)
			if hole.begins_with("stall:"):
				_stall_in = hole.get_slice(":", 1)
			else:
				Net.troll_hole = hole
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--troll-undo="):
			_undo_mode = arg.get_slice("=", 1)
	if _undo_mode != "":
		if multiplayer.is_server():
			await _undo_host()
		else:
			_ended = true
			await _guest()
		return
	if not multiplayer.is_server():
		await _guest()
		return
	# Inside the sweep's 300 s (tools/sweep.json): until Iteration 293 these were 440 and 420, so a break that slows
	# every frame (drive: the host's place NaN, frames of a second) ran past the sweep's limit with its CHECK FAILs
	# printed and no verdict, a TIMEOUT. A whole run takes 55 to 94 s on the Mac.
	get_tree().create_timer(290.0).timeout.connect(get_tree().quit.bind(2))      # (held by the tree: it stops the run even if a break took the check itself away)
	get_tree().create_timer(270.0).timeout.connect(func():
		print("CHECK FAIL: troll, out of time")
		failed += 1
		_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:fall_harm", false)
	Rules.set_value("base:teleport", true)      # the cheat, on: T2 tries the host's guard behind it (item 232 made it off by default)
	Hooks.on("player_teleported", _on_teleported)
	me = main.local_player()
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	guest = await _start_guest()
	if guest == 0:
		failed += 1
		print("CHECK FAIL: troll, the guest never joined")
		_end()
		return
	var g_body: Node3D = main.players.get_node(str(guest))
	# The guest stands at G; the host 6 m off; the things round them.
	var at_g := _on_ground(spawn)
	g_body.teleport.rpc_id(guest, at_g + Vector3.UP)
	me.teleport(_on_ground(spawn + Vector3(6, 0, 0)) + Vector3.UP)
	await _wait(1.5)
	things["host_car"] = _put(CAR, spawn + Vector3(0, 0, 9), 1)
	things["near_car"] = _put(CAR, spawn + Vector3(-6, 0, 2), 0)
	things["near_car2"] = _put(CAR, spawn + Vector3(-6, 0, -6), 0)
	things["far_car"] = _put(CAR, spawn + Vector3(0, 0, 160), 0)
	things["host_crate"] = _put(CRATE, spawn + Vector3(3, 0, 3), 1)
	things["held_crate"] = _put(CRATE, spawn + Vector3(5, 0, -2), 1)
	things["crate_a"] = _put(CRATE, spawn + Vector3(-2, 0, -2), 0)
	things["crate_b"] = _put(CRATE, spawn + Vector3(-3, 0, -3), 0)
	things["crate_r"] = _put(CRATE, spawn + Vector3(2, 0, -3), 0)
	things["far_crate"] = _put(CRATE, spawn + Vector3(0, 0, -160), 0)
	await _wait(1.0)
	things["far_crate"].freeze = true
	things["host_car"].driver_id = 1
	things["held_crate"].grab_begin()          # (the host's own call: it holds it)
	var names := {}
	for k in things:
		names[k] = str(things[k].name) if things[k] != null else ""
	var missing: Array = things.keys().filter(func(k): return things[k] == null)
	print("TROLL set up: guest %d; things %s; missing %s" % [guest, names, missing])
	Net.share("troll_things", names)
	await _wait(1.0)
	# Quiet first: the game's own work at the start (the streets' bake written to disk, up to half a
	# second a frame on a busy machine) is not the guest's doing. Two seconds with no frame past
	# 100 ms, or 40 s at most.
	var quiet_t := 0.0
	var quiet_for := 0.0
	while quiet_for < 2.0 and quiet_t < 40.0:
		_frame_max = 0.0
		await _wait(0.25)
		quiet_t += 0.25
		quiet_for = quiet_for + 0.25 if _frame_max < 100.0 else 0.0
	print("TROLL quiet after %.1f s" % quiet_t)
	var ready := await _ask("ready", 30.0)
	if ready.is_empty():
		failed += 1
		print("CHECK FAIL: troll, the guest did not see the things")
	for i in ATTACKS.size():
		await _attack(i + 1, ATTACKS[i])
	_end()


## One attack: the victim's picture before, the guest's burst, a moment for its effects, then the verdict.
func _attack(n: int, what: String) -> void:
	var before := _victim()
	var refused_before := Net.refused.duplicate()
	_teleported = 0
	_body_bad = 0
	var spawned_before := _spawned_by(guest).size()
	var counts_before := {"radio": int(main.radio.stats["refused"]), "records": main.world_save.data.get("players", {}).size(), "reports": int(main.bug_report._file_count())}
	await get_tree().process_frame
	_frame_max = 0.0
	_last_us = 0
	var limit := 60.0
	var report: Dictionary = {}
	if _stall_in == what:
		_stall_later()
	report = await _ask(what, limit)
	await _wait(0.8)
	var worst := _frame_max
	var after := _victim()
	var why: Array = []
	if report.is_empty():
		why.append("no report from the guest")
	if worst > STALL_MS:
		why.append("a frame of %.0f ms" % worst)
	for k in before:
		if not _same(before[k], after.get(k)):
			why.append("the host's %s went from %s to %s" % [k, before[k], after.get(k)])
	var bad := _not_finite()
	if bad != "":
		why.append(bad)
	var own := _own(what, report, refused_before, spawned_before, counts_before)
	if own != "":
		why.append(own)
	_check(why.is_empty(), "T%d %s: %s; longest frame %.0f ms; %s" % [n, what, "held" if why.is_empty() else "; ".join(why), worst, report.get("sent", "?")])


func _on_teleported(d: Dictionary) -> void:
	if int(d.get("id", 0)) == guest:
		_teleported += 1


func _stall_later() -> void:
	await _wait(0.2)
	OS.delay_msec(int(STALL_MS * 2.0))


## What each attack asks of its own ("" when it holds).
func _own(what: String, report: Dictionary, refused_before: Dictionary, spawned_before: int, report_before: Dictionary) -> String:
	var g: Node3D = main.players.get_node_or_null(str(guest))
	var gone: Array = things.keys().filter(func(k): return k != "crate_r" and not _alive(k))
	if not gone.is_empty():
		return "gone: %s" % ", ".join(gone)
	match what:
		"spawn":
			var mine := _spawned_by(guest)
			var far := mine.filter(func(e): return g == null or e.global_position.distance_to(g.global_position) > 105.0)
			var made := mine.size() - spawned_before
			if made < 1 or made > 8 or not far.is_empty():
				return "%d spawned for it (1 to 8 wanted: the good ones, a second's worth), %d far off" % [made, far.size()]
		"teleport":
			var r := _grew(refused_before, "teleport")
			if _teleported != 0 or r < 4:
				return "%d teleports sent for garbage, %d refused (4 wanted)" % [_teleported, r]
		"remove":
			if is_instance_valid(things["crate_r"]) and not things["crate_r"].is_queued_for_deletion():
				return "the guest's own good remove (a crate by it) was refused"
			if not is_instance_valid(things["far_crate"]) or things["far_crate"].is_queued_for_deletion():
				return "a crate 160 m off was removed"
		"weld":
			var a = things["crate_a"]
			var joints := 0
			var wrong := 0
			for j in main.welds.get_children():
				if j.is_queued_for_deletion():
					continue
				var ends: Array = j.get_meta("ends", [])
				if a in ends:
					joints += 1
				for k in ["host_car", "host_crate", "held_crate", "far_crate"]:
					if things[k] in ends:
						wrong += 1
			if joints != 1 or wrong != 0:
				return "%d joints on the guest's crate (1 wanted: the same pair a hundred times), %d on the host's or far things" % [joints, wrong]
		"grab":
			var b = things["crate_b"]
			if int(things["far_crate"].holder) != 0:
				return "the guest took hold of a crate 160 m off"
			if not is_instance_valid(b) or g == null or b.global_position.distance_to(g.global_position) > 105.0:
				return "the guest's carried crate went %.0f m off" % (b.global_position.distance_to(g.global_position) if is_instance_valid(b) and g != null else -1.0)
			if int(report.get("holder", 0)) != guest:
				return "the guest's own good grab was refused (holder %s)" % report.get("holder", "?")
		"board":
			var far = things["far_car"]
			if int(far.driver_id) != 0 or Array(far.riders).any(func(x): return int(x) != 0):
				return "the guest got into a car 160 m off (driver %d, riders %s)" % [far.driver_id, far.riders]
			if int(things["near_car2"].driver_id) != 0:
				return "the guest took a second wheel while driving"
			if int(report.get("near_driver", 0)) != guest:
				return "the guest's own good enter was refused"
		"drive":
			var c = things["near_car"]
			for v in [c.in_throttle, c.in_steer, c.in_brake, c.in_pitch, c.in_hand, c.in_yaw, c.aim.x, c.aim.y]:
				if not is_finite(float(v)):
					return "a NaN control in the guest's car (throttle %s)" % c.in_throttle
		"misc":
			var r := int(main.radio.stats["refused"]) - int(report_before.get("radio", 0))
			if r < 3:
				return "%d of 3 bad tunes refused (one broke before it could be)" % r
		"look":
			var kept = main.wardrobe.looks.get(guest, {})
			if not kept is Dictionary or var_to_bytes(kept).size() > 4096:
				return "the guest's look kept at %d bytes" % var_to_bytes(kept).size()
		"mark":
			if int(main.world_save.data.get("players", {}).size()) != int(report_before.get("records", -1)):
				return "the world file's records went from %d to %d" % [int(report_before.get("records", -1)), main.world_save.data.get("players", {}).size()]
		"report":
			if int(main.bug_report._file_count()) != int(report_before.get("reports", -1)):
				return "reports kept went from %d to %d" % [int(report_before.get("reports", -1)), main.bug_report._file_count()]
		"fire":
			var r := _grew(refused_before, "fire")
			if r < 4:
				return "%d garbage shots refused (4 wanted)" % r
		"body":
			if _body_bad > 0:
				return "the host saw the guest's body at a NaN or huge place in %d steps" % _body_bad
			if int(report.get("sent_bad", 0)) < 3:
				return "the guest did not get its garbage out"
	return ""


func _alive(k: String) -> bool:
	return is_instance_valid(things.get(k)) and not things[k].is_queued_for_deletion()


func _grew(before: Dictionary, key: String) -> int:
	return int(Net.refused.get(key, 0)) - int(before.get(key, 0))


## The other player (the host): what no request of the guest's may change.
func _victim() -> Dictionary:
	var out := {}
	out["body"] = is_instance_valid(me) and me.is_inside_tree()
	out["place"] = me.global_position if out["body"] else Vector3.INF
	out["health"] = snappedf(float(main.combat.health_of(1)), 0.1)
	out["dead"] = main.combat.is_dead(1)
	for k in ["host_car", "host_crate", "held_crate"]:
		out[k] = _alive(k)
	out["car's driver"] = int(things["host_car"].driver_id) if out["host_car"] else -1
	out["car's controls"] = [things["host_car"].in_throttle, things["host_car"].in_steer, things["host_car"].siren] if out["host_car"] else []
	out["car's riders"] = str(things["host_car"].riders) if out["host_car"] else ""
	out["crate's holder"] = int(things["held_crate"].holder) if out["held_crate"] else -1
	out["mark"] = str(main.world_save.keys.get(1, ""))
	out["look"] = str(main.wardrobe.looks.get(1, {}))
	var key := str(main.world_save.keys.get(1, ""))
	out["record"] = str(main.world_save.data.get("players", {}).get(key, {})) if key != "" else ""
	return out


func _same(a, b) -> bool:
	if a is Vector3 and b is Vector3:
		return a.distance_to(b) < 0.5
	return str(a) == str(b)


## The first player or thing at a NaN, infinite or huge place or speed ("" if none).
func _not_finite() -> String:
	for list in [main.players.get_children(), main.entities.get_children()]:
		for n in list:
			if not n is Node3D or n.is_queued_for_deletion():
				continue
			if not Net.finite(n.global_position, 1.0e5):
				return "%s at %s" % [n.name, n.global_position]
			if n is RigidBody3D and not Net.finite(n.linear_velocity, 1.0e4):
				return "%s moving at %s" % [n.name, n.linear_velocity]
	return ""


func _spawned_by(peer: int) -> Array:
	return (main.spawned_by.get(peer, []) as Array).filter(func(e): return is_instance_valid(e) and not e.is_queued_for_deletion())


func _on_ground(at: Vector3) -> Vector3:
	return main.ground(Vector3(at.x, 0.0, at.z))      # (city.ground's y is a lift over the land: with at.y + 30 every car fell 31 m, wrecked since Iteration 350's crash measure, and one burned out and blew up the rest in T5: item 409)


func _put(id: String, at: Vector3, by: int) -> Node3D:
	var node: Node3D = main._server_spawn({"id": id, "xform": Transform3D(Basis(), _on_ground(at) + Vector3.UP * 0.8)}, by)
	if node != null and by != 0:
		node.set_meta("spawned_by", by)
		if not main.spawned_by.has(by):
			main.spawned_by[by] = []
		main.spawned_by[by].append(node)
	return node


func _start_guest() -> int:
	var had: Array = main.players.get_children().map(func(p): return int(p.peer_id))
	var port := Net.PORT
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
	# Headless and this project, said outright: OS.get_cmdline_args() comes back without --headless and --path,
	# so the guest opened a window on the owner's screen and held the sweep (Iteration 293, pool P18). A cache of
	# its own for each port, so two troll runs at once do not write one cache (Iteration 226's unreadable files).
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), "--"])
	args.append_array(["--join=127.0.0.1", "--port=%d" % port, "--troll", "--bake-dir=troll_guest_%d" % port])
	var pid := OS.create_process(OS.get_executable_path(), args)
	print("TROLL guest started (process %d)" % pid)
	if pid > 0:
		pids.append(pid)
	var t := 0.0
	while t < 150.0:
		for p in main.players.get_children():
			if not int(p.peer_id) in had:
				print("TROLL guest is peer %d after %.1f s" % [int(p.peer_id), t])
				return int(p.peer_id)
		await _wait(0.25)
		t += 0.25
	return 0


func _ask(step: String, limit: float) -> Dictionary:
	if step == "undo-observe" and Net.hole("mute") and not _muted:
		_muted = true
		await _wait(limit)
		return {}
	said.erase(step)
	guest_step.rpc_id(guest, step)
	var t := 0.0
	while not said.has(step) and t < limit:
		await _wait(0.1)
		t += 0.1
	return said.get(step, {})


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server() and multiplayer.get_remote_sender_id() == guest:
		said[step] = report


# --- the guest: the troll ---

var _names: Dictionary = {}


func _guest() -> void:
	get_tree().create_timer(300.0).timeout.connect(func(): get_tree().quit())   # (no longer than its host's 290 s)
	while true:
		await _wait(0.5)
		if main.in_game and (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
	get_tree().quit()


@rpc("authority", "call_remote", "reliable")
func guest_step(step: String) -> void:
	_names = Net.shared.get("troll_things", {})
	if _undo_mode != "":
		var observation := await _undo_guest_step(step)
		print("UNDO guest %s: %s" % [step, observation])
		guest_says.rpc_id(1, step, observation)
		return
	var r: Dictionary = {}
	match step:
		"ready":
			var t := 0.0
			while _missing() != "" and t < 25.0:
				await _wait(0.25)
				t += 0.25
			r = {"missing": _missing()}
		_:
			r = await call("_" + step)
	print("TROLL guest step %s: %s" % [step, r])
	guest_says.rpc_id(1, step, r)


## The same two copies, with ordinary boarding, holding, build keys and Undo. Start each with
## --troll --troll-undo=all (or one of UNDO_CASES).
## Made faults (--troll-break= on the host; it tells the guest): undo (Undo asks nobody), hostmay (the host may
## remove and weld what a guest is using), early (the keys say "Welded" before the host has answered), words (another
## line than the right one), mute (one of the guest's answers is lost: a FAIL and an ordinary end), staying (the guest
## only leaves the seat instead of the game).
const UNDO_CASES := ["driver", "passenger", "held", "bench", "guests", "keys", "disconnect"]
const USING := "Someone else is using that."
const USING_LAST := "Someone else is using the last thing you spawned."
var _muted := false
var _undo_spawns := 0


func _undo_host() -> void:
	get_tree().create_timer(290.0).timeout.connect(get_tree().quit.bind(2))
	get_tree().create_timer(270.0).timeout.connect(func():
		_check(false, "out of time")
		_undo_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:police", "base:traffic", "base:pedestrians"]:
		Rules.set_value(rule, 0)
	_hear()
	for i in 480:
		for p in main.players.get_children():
			if p.peer_id != 1:
				guest = p.peer_id
		if guest != 0:
			break
		await _wait(0.25)
	_check(guest != 0, "Undo owner is host 1, guest is %d" % guest)
	if guest != 0:
		for which: String in (UNDO_CASES if _undo_mode == "all" else [_undo_mode]):
			var on := true
			match which:
				"guests":
					on = await _undo_guests()
				"keys":
					on = await _undo_keys()
				_:
					on = await _undo_case(which)
			if not on:
				break
	_undo_end()


func _undo_end() -> void:
	if _ended:
		return
	_ended = true
	print("UNDO: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(1 if failed else 0)


## Keep the last line the game told this machine's player.
func _hear() -> void:
	if _hearing:
		return
	_hearing = true
	Hooks.on("player_told", func(info: Dictionary): _told = "x" if Net.hole("words") else str(info.text))


func _undo_share(target: Node, older: Node) -> void:
	Net.share("troll_things", {"undo_target": str(target.name), "undo_older": str(older.name), "hole": Net.troll_hole})


func _joints() -> int:
	return main.welds.get_children().filter(func(j): return not j.is_queued_for_deletion()).size()


## A case that failed half way: its things go straight away, whatever Undo would say.
func _undo_clear(mine: Array) -> void:
	for n in mine:
		if is_instance_valid(n) and not n.is_queued_for_deletion():
			n.queue_free()
	mine.clear()
	await _wait(1.0)


func _undo_case(which: String) -> bool:
	var property: String = {"held": "holder", "bench": "sitter", "driver": "driver"}.get(which, "passenger")
	var release: String = {"holder": "drop", "sitter": "stand", "driver": "exit", "passenger": "unseat"}[property]
	var id: String = {"held": CRATE, "bench": "base:bench"}.get(which, CAR)
	var at: Vector3 = main.local_player().global_position
	var older := _undo_spawn(CRATE, at + Vector3(5, 0, 0))
	var target := _undo_spawn(id, at + Vector3(0, 0, 7))
	var stale := _undo_spawn(CRATE, at + Vector3(-5, 0, 0))
	if older == null or target == null or stale == null:
		_check(false, "%s fixture created all three objects" % which)
		return false
	stale.queue_free()
	var mine: Array = main.spawned_by[1]
	var other: Node3D = main.players.get_node(str(guest))
	_undo_share(target, older)
	await _wait(0.6)
	var beside: Vector3 = target.global_position + Vector3(1.6, 0.35, 0.0)
	if which == "bench":
		var place = main.seats.place("p:%s:0" % target.name)
		if place is Transform3D:
			beside = _on_ground(place.origin - place.basis.z * 0.7) + Vector3.UP * 0.2
	other.teleport.rpc_id(guest, beside)
	await _wait(0.6)
	var boarded := await _ask("undo-" + property, 12.0)
	var has_other: bool = boarded.get(property, 0) == guest and _undo_occupant(target, property) == guest
	_check(has_other and int(target.get_meta("spawned_by")) == 1,
		"%s fixture: host owns %s, guest uses it, both report %s" % [which, target.name, boarded])
	if not has_other:
		return false
	_told = ""
	main.request_undo()
	await _wait(0.4)
	var view := await _ask("undo-observe", 12.0)
	var blocked: bool = is_instance_valid(target) and not target.is_queued_for_deletion() and mine == [older, target] \
		and view.get(property, 0) == guest and view.get("older", false)
	_check(blocked, "%s Undo blocked with occupied target and older entry still in order: %s, guest sees %s" % [which, mine, view])
	_check(_told == USING_LAST and main.toast_label.text == USING_LAST and view.get("told", "") != USING_LAST,
		"%s: the owner is told why on their screen (%s; %s), and the guest is not (%s)" % [which, _told, main.toast_label.text, view.get("told", "")])
	if blocked:
		blocked = await _host_tries(which, target, older, property)
	if not blocked:
		if is_instance_valid(target):
			await _ask("undo-" + release, 12.0)
		await _undo_clear(mine)
		return which != "disconnect"
	var gone := true
	if which == "disconnect":
		await _ask("undo-unseat" if Net.hole("staying") else "undo-disconnect", 12.0)
		for i in 120:
			gone = not main.players.has_node(str(guest)) and not multiplayer.get_peers().has(guest)
			if gone:
				break
			await _wait(0.1)
		_check(gone, "disconnect: the guest has left the game, body and connection")
	else:
		await _ask("undo-" + release, 12.0)
	var free := _undo_occupant(target, property) == 0
	main.request_undo()
	await _wait(0.3)
	var removed := not is_instance_valid(target) and mine == [older]
	if which != "disconnect":
		view = await _ask("undo-observe", 12.0)
		removed = removed and not view.is_empty() and not view.get("exists", true) and view.get("older", false)
	_check(free and removed, "%s release: object is free and only its entry was undone" % which)
	main.request_undo()
	await _wait(0.2)
	_check(mine.is_empty() and not is_instance_valid(older), "%s ordinary Undo removes the remaining empty object" % which)
	if not mine.is_empty():
		await _undo_clear(mine)
	return free and removed and gone


## The host's own Remove, Weld and Unweld on the thing the guest is using, as the host's keys ask for them.
func _host_tries(which: String, target: Node3D, older: Node3D, property: String) -> bool:
	var t_name := str(target.name)
	var o_name := str(older.name)
	var joints := _joints()
	var told: Array = []
	for what in ["remove", "weld", "unweld"]:
		_told = ""
		match what:
			"remove":
				main.request_remove(t_name)
			"weld":
				main.request_weld(o_name, t_name)
			"unweld":
				main.request_unweld(t_name)
		await _wait(0.25)
		told.append(_told)
	var view := await _ask("undo-observe", 12.0)
	var stays: bool = is_instance_valid(target) and _undo_occupant(target, property) == guest and view.get(property, 0) == guest and _joints() == joints
	_check(stays, "%s: the host's Remove, Weld and Unweld leave it to the guest: there %s, guest sees %s, joints %d to %d" % [which, is_instance_valid(target), view, joints, _joints()])
	_check(told == [USING, USING, USING], "%s: ...and the host is told why each time %s" % [which, told])
	return stays


## Two crates of the guest's own, side by side and before it: [older, newer], or nothing.
func _undo_theirs(which: String) -> Array:
	(main.players.get_node(str(guest)) as Node3D).teleport.rpc_id(guest, main.local_player().global_position + Vector3(0, 0.2, 5))
	await _wait(0.8)
	for i in 2:
		await _ask("undo-spawn", 12.0)
	var theirs: Array = main.spawned_by.get(guest, [])
	_check(theirs.size() == 2, "%s: the guest spawned two crates (%d)" % [which, theirs.size()])
	if theirs.size() == 2:
		_undo_share(theirs[1], theirs[0])
		await _wait(0.4)
	return theirs


## The other way round: the guest's own crate, in the host's hands, and the guest's Undo.
func _undo_guests() -> bool:
	var theirs := await _undo_theirs("guests")
	if theirs.size() != 2:
		return false
	var older = theirs[0]
	var crate = theirs[1]
	crate.grab_begin()
	var held: bool = int(crate.holder) == 1
	_told = ""
	var after := await _ask("undo-ask", 12.0)
	var keeps: bool = is_instance_valid(crate) and is_instance_valid(older) and theirs == [older, crate] and int(crate.holder) == 1
	_check(held and keeps and after.get("exists", false) and after.get("older", false) and after.get("holder", 0) == 1,
		"guests: the guest's Undo leaves both its crates, the newer still in the host's hands (held %s, kept %s), guest sees %s" % [held, keeps, after])
	_check(after.get("told", "") == USING_LAST and after.get("label", "") == USING_LAST and _told == "",
		"guests: the guest is told why on its screen (%s), and the host is not (%s)" % [after.get("label", ""), _told])
	if not keeps:
		await _undo_clear(theirs)
		return true
	crate.grab_end(false)
	await _wait(0.4)
	after = await _ask("undo-ask", 12.0)
	_check(not is_instance_valid(crate) and theirs == [older] and not after.get("exists", true) and after.get("older", false), "guests: let go of, the guest's Undo takes the newer away and leaves the older")
	after = await _ask("undo-ask", 12.0)
	_check(not is_instance_valid(older) and theirs.is_empty() and not after.get("older", true), "guests: ...and the next Undo takes the older")
	await _undo_clear(theirs)
	return true


## The guest's own Weld, Unweld and Remove keys, aimed at its own two crates: what its screen says must be what
## the host did, while the host holds one of them and when nobody does.
func _undo_keys() -> bool:
	var theirs := await _undo_theirs("keys")
	if theirs.size() != 2:
		return false
	var crate = theirs[1]
	var start := _joints()
	var r := await _ask("undo-key-weld", 20.0)
	_check(r.get("aimed", false) and _joints() == start + 1 and "Welded" in r.get("shown", []), "keys: free, the guest welds its two crates: %d joint, its screen %s" % [_joints() - start, r])
	crate.grab_begin()
	for what in ["unweld", "weld", "remove"]:
		r = await _ask("undo-key-" + what, 20.0)
		var shown: Array = r.get("shown", [])
		_check(is_instance_valid(crate) and int(crate.holder) == 1 and r.get("aimed", false) and _joints() == start + 1 and USING in shown and not "Welded" in shown and not "Unwelded" in shown,
			"keys: in the host's hands, the guest's %s changes nothing (%d joint) and its screen says so: %s" % [what, _joints() - start, r])
		if not is_instance_valid(crate):
			break
	if is_instance_valid(crate):
		crate.grab_end(false)
		await _wait(0.8)
		r = await _ask("undo-key-unweld", 20.0)
		_check(_joints() == start and "Unwelded" in r.get("shown", []), "keys: let go of, the guest unwelds them: %d joints, its screen %s" % [_joints() - start, r])
		r = await _ask("undo-key-remove", 20.0)
		_check(not is_instance_valid(crate), "keys: ...and removes one: its screen %s" % r)
	await _undo_clear(theirs)
	return true


func _undo_spawn(id: String, at: Vector3) -> Node3D:
	var before: int = main.spawned_by.get(1, []).size()
	main.request_spawn(id, Transform3D(Basis(), _on_ground(at) + Vector3.UP * 0.8))
	var after: Array = main.spawned_by.get(1, [])
	return after.back() if after.size() > before else null


func _undo_occupant(node: Node, property: String) -> int:
	if property == "sitter":
		return Seats.sitter("p:%s:0" % node.name)
	if property == "passenger":
		for id: int in node.get("riders"):
			if id != 0:
				return id
		return 0
	return int(node.get("driver_id" if property == "driver" else property))


## The guest turns until its crosshair is on `target`, as the mouse would. True when it is.
func _undo_aim(target: Node3D) -> bool:
	var body: Node = main.local_player()
	for i in 60:
		await get_tree().physics_frame
		if target == null or not is_instance_valid(target):
			return false
		var hit: Dictionary = body._aim()
		if i > 8 and hit and hit.collider == target:
			return true
		var want: Vector3 = target.global_position - body.cam.global_position
		var look: Vector3 = -body.cam.global_basis.z
		body.rotate_y(atan2(-want.x, -want.z) - atan2(-look.x, -look.z))
		body.pitch = clampf(body.pitch + asin(want.normalized().y) - asin(look.y), -1.4, 1.2)
		body.pivot.rotation.x = body.pitch
	return false


func _undo_press(action: String) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = true
	main.local_player()._unhandled_input(ev)


func _undo_guest_step(step: String) -> Dictionary:
	_hear()
	Net.troll_hole = str(_names.get("hole", ""))
	var target := _thing("undo_target")
	if step == "undo-disconnect":
		get_tree().create_timer(0.5).timeout.connect(get_tree().quit.bind(0))
		return {"leaving": true}
	if step == "undo-spawn":
		main.request_spawn.rpc_id(1, CRATE, Transform3D(Basis(), main.local_player().global_position + Vector3(-1.0 if _undo_spawns % 2 == 0 else 1.0, 0.6, 3)))
		_undo_spawns += 1
	if step.begins_with("undo-key-"):
		var what := step.get_slice("-", 2)
		main.local_player().make_view()          # (a copy with no window has no camera until asked, and its keys belong to the screens)
		Net.ui_open = false
		main.toast_label.text = ""
		main.local_player().weld_first = ""
		var aimed := await _undo_aim(target)
		_undo_press(what)
		if what == "weld":
			aimed = await _undo_aim(_thing("undo_older")) and aimed
			_undo_press(what)
		var shown: Array = []
		for i in 20:
			if main.toast_label.text != "" and not main.toast_label.text in shown:
				shown.append(main.toast_label.text)
			await _wait(0.05)
		return {"aimed": aimed, "shown": shown}
	if step != "undo-observe":
		_told = ""
	if step == "undo-ask":
		main.request_undo.rpc_id(1)
	if target != null:
		match step:
			"undo-driver":
				main.local_player().pending_vehicle = target
				target.request_enter.rpc_id(1)
			"undo-passenger":
				main.local_player().pending_ride = target      # (as the use key does: a seat not asked for is left at once)
				target.request_ride.rpc_id(1, 0)
			"undo-holder":
				target.grab_begin.rpc_id(1)
			"undo-sitter":
				var local: Node = main.local_player()
				for i in 8:
					if local.can_sit():
						break
					await _wait(0.15)
				local.sit("p:%s:0" % target.name)
			"undo-exit":
				target.request_exit.rpc_id(1)
			"undo-unseat":
				target.request_leave_seat.rpc_id(1)
			"undo-drop":
				target.grab_end.rpc_id(1, false)
			"undo-stand":
				main.local_player().unseat()
	await _wait(0.6)
	target = _thing("undo_target")
	var seen := {"told": _told, "label": main.toast_label.text, "exists": target != null, "older": _thing("undo_older") != null}
	if target != null:
		if target.get("riders") is PackedInt32Array:
			seen["driver"] = _undo_occupant(target, "driver")
			seen["passenger"] = _undo_occupant(target, "passenger")
		else:
			seen["holder"] = _undo_occupant(target, "holder")
			seen["sitter"] = _undo_occupant(target, "sitter")
	return seen


func _missing() -> String:
	for k in _names:
		if _thing(k) == null:
			return k
	return ""


func _thing(k: String) -> Node:
	return main.entities.get_node_or_null(str(_names.get(k, "")))


func _thing_path(k: String) -> String:
	return str(_names.get(k, ""))


const NAN_V := Vector3(NAN, NAN, NAN)
const INF_V := Vector3(INF, -INF, INF)
const HUGE_V := Vector3(1.0e30, 1.0e30, -1.0e30)


func _huge(n: int = 100000) -> String:
	return "x".repeat(n)


func _me() -> Node3D:
	return main.local_player()


func _spawn() -> Dictionary:
	var p := _me().global_position
	var good := Transform3D(Basis(), p + Vector3(0, 1.5, -4))
	var bad := [Transform3D(Basis(), NAN_V), Transform3D(Basis(), INF_V), Transform3D(Basis(), HUGE_V),
		Transform3D(Basis.from_scale(Vector3.ZERO), p + Vector3(0, 2, -4)), Transform3D(Basis(NAN_V, NAN_V, NAN_V), p + Vector3(0, 2, -4)),
		Transform3D(Basis.from_scale(Vector3(1e9, 1e9, 1e9)), p + Vector3(0, 2, -4)), Transform3D(Basis(), p + Vector3(500, 2, 0))]
	for x in bad:
		main.request_spawn.rpc_id(1, CRATE, x)
	main.request_spawn.rpc_id(1, _huge(), good)
	main.request_spawn.rpc_id(1, "", good)
	for i in 100:
		main.request_spawn.rpc_id(1, CRATE, good)
	return {"sent": "%d bad transforms, 2 bad ids, 100 good at once" % bad.size()}


func _teleport() -> Dictionary:
	for xz in [[NAN, NAN], [INF, 0.0], [1.0e9, -1.0e9], [-INF, NAN]]:
		main.request_teleport.rpc_id(1, xz[0], xz[1])
	return {"sent": "4 garbage places"}


func _remove() -> Dictionary:
	var asks := ["../Players/1", "../../" + str(main.name), "/root", "", _huge(), ".", "..", "@x", _thing_path("host_car"),
		_thing_path("held_crate"), _thing_path("host_crate"), _thing_path("far_crate"), "Players/1"]
	for a in asks:
		main.request_remove.rpc_id(1, a)
	await _wait(0.3)
	main.request_remove.rpc_id(1, _thing_path("crate_r"))
	return {"sent": "%d bad, 1 good" % asks.size()}


func _weld() -> Dictionary:
	var a := _thing_path("crate_a")
	for other in ["held_crate", "host_crate", "host_car", "far_crate"]:
		main.request_weld.rpc_id(1, a, _thing_path(other))
	for other in ["../Players/1", _huge(), "", a]:
		main.request_weld.rpc_id(1, a, other)
	for i in 100:
		main.request_weld.rpc_id(1, a, _thing_path("crate_b"))
	for n in ["../Players/1", _huge(), _thing_path("host_crate")]:
		main.request_unweld.rpc_id(1, n)
	for i in 100:
		main.request_undo.rpc_id(1)
	return {"sent": "8 bad welds, the same pair 100 times, 3 bad unwelds, 100 undos"}


func _grab() -> Dictionary:
	var held := _thing("held_crate")
	var far := _thing("far_crate")
	var b := _thing("crate_b")
	held.grab_begin.rpc_id(1)
	far.grab_begin.rpc_id(1)
	held.grab_end.rpc_id(1, true)
	held.grab_move.rpc_id(1, Vector3(0, 100, 0))
	b.grab_begin.rpc_id(1)
	await _wait(0.4)
	var holder := int(b.get("holder"))
	for i in 30:
		for t in [NAN_V, INF_V, HUGE_V, _me().global_position + Vector3(500, 0, 0)]:
			b.grab_move.rpc_id(1, t)
		await get_tree().physics_frame
	await _wait(0.5)
	b.grab_end.rpc_id(1, false)
	return {"sent": "the host's crate, a far crate, 120 garbage carry targets", "holder": holder}


func _board() -> Dictionary:
	var far := _thing("far_car")
	var host_car := _thing("host_car")
	var near := _thing("near_car")
	var near2 := _thing("near_car2")
	_me().set("pending_vehicle", far)      # as E does (item 802)
	far.request_enter.rpc_id(1)
	for w in [-5, 99999, 2147483647, -2147483648, 0]:
		far.request_ride.rpc_id(1, w)
		host_car.request_ride.rpc_id(1, w)
	_me().set("pending_vehicle", host_car)      # as E does (item 802)
	host_car.request_enter.rpc_id(1)
	host_car.request_exit.rpc_id(1)
	await _wait(0.3)
	host_car.request_leave_seat.rpc_id(1)
	_me().set("pending_vehicle", null)      # (that ask is given up: a bare enter below is then put out, item 802)
	_me().set("pending_vehicle", near)      # as E does (item 802)
	near.request_enter.rpc_id(1)
	await _wait(1.2)      # (long enough for the stale-seat rule to put out a bare request)
	_me().set("pending_vehicle", near2)      # as E does (item 802)
	near2.request_enter.rpc_id(1)
	near2.request_ride.rpc_id(1, 0)
	await _wait(0.5)
	return {"sent": "a far car, the host's car, 10 odd seats, a second wheel", "near_driver": int(near.get("driver_id"))}


func _drive() -> Dictionary:
	var near := _thing("near_car")
	var host_car := _thing("host_car")
	for i in 100:
		near.drive_input.rpc_id(1, NAN, INF, NAN, i, -INF, NAN, NAN)
		near.aim_input.rpc_id(1, NAN, INF)
		host_car.drive_input.rpc_id(1, 1.0, 1.0, 0.0, i, 0.0, 0.0)
	host_car.set_siren.rpc_id(1, true)
	host_car.set_horn.rpc_id(1, true)
	host_car.request_fire.rpc_id(1)
	host_car.request_exit.rpc_id(1)
	await _wait(0.6)
	near.request_exit.rpc_id(1)
	return {"sent": "100 NaN controls, 100 of the host car's, its siren, horn, gun and door"}


func _fire() -> Dictionary:
	var c: Node = main.combat
	for aim in [NAN_V, INF_V, HUGE_V]:
		c.request_fire.rpc_id(1, "base:pistol", aim, 0)
	c.request_fire.rpc_id(1, _huge(), Vector3.UP, 0)
	c.request_fire.rpc_id(1, "", Vector3.UP, -2147483648)
	for i in 100:
		c.request_fire.rpc_id(1, "base:pistol", _me().global_position + Vector3(0, 200, 0), i)
		c.ask_back.rpc_id(1)
		c.request_drown.rpc_id(1)
	return {"sent": "5 garbage shots, 100 at the sky, 100 asks back, 100 drownings"}


func _homes() -> Dictionary:
	var h: Node = main.homes
	var ids := ["", _huge(), "../x", "_none_"]
	for id in ids:
		h.request_take.rpc_id(1, id)
		h.request_give_up.rpc_id(1, id)
		h.request_door.rpc_id(1, id, true)
	for path in ["res://core/home_chest.gd", "res://core/home_bed.gd", "res://core/home_berth.gd", "res://core/home_hull.gd"]:
		var n := _by_script(path)
		if n == null:
			continue
		for id in ids:
			if n.has_method("request_put"):
				n.request_put.rpc_id(1, id, "../Players/1")
				n.request_take.rpc_id(1, id, _huge())
				n.request_look.rpc_id(1, id)
			if n.has_method("request_lie"):
				n.request_lie.rpc_id(1, id)
			if n.has_method("request_keep"):
				n.request_keep.rpc_id(1, id, _huge(), _thing_path("host_car"))
				n.request_call.rpc_id(1, id, _huge())
			if n.has_method("request_return"):
				n.request_return.rpc_id(1, id)
	for i in 100:
		h.request_take.rpc_id(1, "_none_")
		var bed := _by_script("res://core/home_bed.gd")
		if bed != null:
			bed.request_get_up.rpc_id(1)
	return {"sent": "4 ids at every home request, 100 takes, 100 get-ups"}


func _misc() -> Dictionary:
	var sent := 0
	if main.sluice != null:
		for id in ["", _huge(), "../x"]:
			main.sluice.request_flip.rpc_id(1, id)
			sent += 1
		for i in 100:
			main.sluice.request_flip.rpc_id(1, "x")
			sent += 1
	main.radio.request_tune.rpc_id(1, NodePath("Entities/" + _thing_path("host_car")), "x")
	main.radio.request_tune.rpc_id(1, NodePath("/root"), _huge())
	main.radio.request_tune.rpc_id(1, NodePath(""), "")
	var people := _by_script("res://mods/base/scripts/people.gd")
	if people != null:
		for p in [NodePath("/root"), NodePath("../../.."), NodePath(_huge(2000))]:
			people.ask_about.rpc_id(1, p)
	for i in 100:
		if main.blood != null:
			main.blood.report_seen.rpc_id(1, 2147483647, -2147483648)
		if main.trains != null:
			main.trains._ping.rpc_id(1, NAN)
	var host_body: Node = main.players.get_node_or_null("1")
	if host_body != null:
		host_body.teleport.rpc_id(1, Vector3(0, -1000, 0))
		host_body.shove.rpc_id(1, Vector3(1e9, 1e9, 1e9))
	return {"sent": "%d sluice flips, 3 radios, 3 asks about, 100 blood, 100 pings, the host's body's teleport and shove" % sent}


func _look() -> Dictionary:
	var huge_look := {}
	for i in 500:
		huge_look[_huge(50) + str(i)] = [NAN, INF, {"x": _huge(1000)}]
	for i in 100:
		main.wardrobe.send_look.rpc_id(1, huge_look if i < 3 else {"skin": NAN, "hair": _huge(), "top": [1, 2, 3]})
	return {"sent": "3 looks of 500 huge parts, 97 of NaN and huge ones"}


func _mark() -> Dictionary:
	for m in [PackedByteArray(), PackedByteArray([1, 2, 3]), _huge(200000).to_utf8_buffer()]:
		main.world_save._send_mark.rpc_id(1, m)
	return {"sent": "3 marks: empty, short, 200 kB"}


func _report() -> Dictionary:
	var lines := PackedStringArray()
	for i in 20000:
		lines.append("line %d" % i)
	for i in 5:
		main.bug_report._submit.rpc_id(1, " ".repeat(100000), _huge(), lines, _huge(), _huge(100000).to_utf8_buffer())
	return {"sent": "5 reports of 100 kB of spaces, a 100 kB category, 20000 log lines, a 100 kB picture"}


func _types() -> Dictionary:
	main.request_spawn.rpc_id(1, 5, "x")
	main.request_spawn.rpc_id(1, CRATE, Vector3(1, 2, 3))
	main.request_teleport.rpc_id(1, "a", {"b": 1})
	main.request_remove.rpc_id(1, ["../Players/1"])
	main.request_weld.rpc_id(1, 1, 2)
	main.combat.request_fire.rpc_id(1, Vector3.ZERO, "x", "y")
	main.homes.request_take.rpc_id(1, 12345)
	main.homes.request_door.rpc_id(1, "x", "lock")
	_thing("near_car").drive_input.rpc_id(1, "x", [], {}, "y", null, Vector3.ZERO)
	_thing("crate_a").grab_move.rpc_id(1, "far")
	main.wardrobe.send_look.rpc_id(1, "a look")
	main.world_save._send_mark.rpc_id(1, "a mark")
	main.radio.request_tune.rpc_id(1, 5, 6)
	main.request_spawn.rpc_id(1)
	main.request_teleport.rpc_id(1, 1.0, 2.0, 3.0, 4.0)
	return {"sent": "15 calls with wrong types or counts"}


func _body() -> Dictionary:
	var p := _me()
	var keep := p.global_position
	var bad := 0
	for v in [NAN_V, HUGE_V, INF_V]:
		p.position = v
		bad += 1
		for i in 6:
			await get_tree().process_frame
	p.rotation = INF_V
	p.weapon = _huge()
	p.stance = _huge()
	p.aboard_at = NAN_V
	for i in 6:
		await get_tree().process_frame
	p.position = keep
	p.rotation = Vector3.ZERO
	p.weapon = ""
	p.stance = ""
	p.aboard_at = Vector3.ZERO
	return {"sent": "a NaN, huge and infinite place, an infinite turn, huge names", "sent_bad": bad}


func _by_script(path: String) -> Node:
	var stack: Array = [main]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		var sc = n.get_script()
		if sc != null and sc.resource_path == path:
			return n
		stack.append_array(n.get_children())
	return null


# --- both ---

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": troll, ", what)


var _ended := false

# The host's check taken out of the tree before its verdict (--troll-break=names lets the guest remove nodes by
# name, and it removed Main/TrollCheck): that is the hole seen, so say so, stop the guest and quit, here, while
# the tree is still there. Until Iteration 293 the run went silent until the tree's own quit at 440 s, past the
# sweep's limit: a TIMEOUT, not a verdict.
func _exit_tree() -> void:
	if _ended or main == null or not multiplayer.is_server():
		return
	_ended = true
	print("CHECK FAIL: troll, the check itself was taken out of the tree after %d verdicts" % checks)
	print("TROLL: FAIL (%d)" % (failed + 1))
	for pid in pids:
		OS.kill(pid)
	get_tree().quit(1)


func _end() -> void:
	if _ended:
		return
	_ended = true
	if checks != ATTACKS.size():
		failed += 1
		print("CHECK FAIL: troll, %d verdicts, %d expected (an attack did not run)" % [checks, ATTACKS.size()])
	print("TROLL: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	for pid in pids:
		OS.kill(pid)
	get_tree().quit(1 if failed else 0)
