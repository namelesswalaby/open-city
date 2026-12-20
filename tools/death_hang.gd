extends Node
## Check: a guest dies and comes back at its home, and neither game stalls (item 190; the guest's
## first-play recording, item 180, Windows 133: "the game hung right after the guest died and came
## back at the cottage, and they could not switch away from it"). One command, the host starts its
## own guest (the same program and folder, joined on its port, a secret of its own):
##     godot --headless --path . -- --host --deathhang --port=N [--deathhang-cases=shot,car]
## On the game's own map (base:region) unless --map= says otherwise. The guest is given the first
## cottage of the map's "homes" as its home (its record in the world file, as taking it at the door
## would), and is then killed again and again, each time put first by the map's spawn (500 m from the
## cottage) in one state and killed by one cause:
##   causes: shot, car (run over), fall (a real one, from 70 m), drowning, fire, explosion (a real
##           blast at its feet), arrest (the police's own bust: come_back_at "busted")
##   states: on foot, driving a car with its radio on, on a motorcycle, in a motorboat, in a
##           helicopter, carrying a crate, in free hands (out of combat), and one death 1.6 km
##           off, by the map's farthest home, once the cottage's square is not built on the guest's
##           machine at all (it builds what is within its 800 m view)
## As in a player's game, a click brings the dead back (rule base:respawn_on_click): the guest's machine
## clicks the mouse twice a second while dead (a mouse event to the player's own input handler; headless,
## with no camera for the handler, what it calls: ask_back);
## `--deathhang-noclick` turns the rule off and they come back by themselves. For each death, D1: the guest is back (not dead) within the respawn time and 6 s, standing
## within 3 m of the cottage's wake point on its own machine, not fallen through (y within 2 m of
## the wake point's), and still there 4 s later; and D2: neither game stalled: the host's longest
## frame and the guest's (each measured by a heartbeat every frame) under STALL_MS, and the
## guest's heartbeats to the host never more than STALL_MS apart; unless, on that machine, a thread
## that only sleeps 50 ms at a time was held at least half as long: then the whole program was
## held (a busy disk, other programs), the machine and not the game, and it is said in a note.
## `--deathhang-window` (host): the guest it starts has a window, so what only drawing does (a shader
## compiled the first time the cottage is seen) is in its frames too; for a machine nobody is playing on.
## Ends DEATHHANG: PASS or FAIL (n). `--deathhang-break` (host): the guest's game holds one frame for
## 3 s as it comes back from each death; every D2 must FAIL.

const LIMIT := 900.0
const STALL_MS := 2500.0
const CAUSES := ["shot", "car", "fall", "drowning", "fire", "explosion", "arrest"]
const STATES := ["car", "motorcycle", "motorboat", "helicopter", "prop", "hands", "unbuilt"]
const VEHICLES := {"car": "base:sedan", "motorcycle": "base:motorcycle", "motorboat": "base:motorboat", "helicopter": "base:helicopter"}

var main: Node
var failed := 0
var checks := 0
var want := 0
var pids: Array = []
var said: Dictionary = {}
var guest := 0
var g_body: Node3D
var home := ""
var machine_slow: Array = []     # deaths where a long frame was the machine's (its sleeper held as long), said at the end
var wake := Vector3.ZERO
var beat_at := 0                 # host: msec of the guest's last heartbeat
var beat_gap := 0.0              # host: the longest gap between two of them in this death (ms)
var frame_gap := 0.0             # this machine: the longest frame in this death (ms)
var _last_frame := 0
var held := 0.0                  # this machine: the most a thread that only sleeps 50 ms at a time overslept in this death (ms)
var _sleeper: Thread
var _stop := false
var _stall_ms := 0               # guest, --deathhang-break: one frame this long as it comes back (D2 must FAIL)
var _was_dead := false
var _clicking := false           # guest: click the mouse now and then while dead, as a player does on the death screen
var _click_in := 0.0
var _clicks := 0


func _process(delta: float) -> void:
	var now := Time.get_ticks_usec()
	if _last_frame > 0:
		frame_gap = maxf(frame_gap, (now - _last_frame) / 1000.0)
	_last_frame = now
	if main == null or multiplayer.multiplayer_peer == null:
		return
	if multiplayer.is_server():
		if beat_at > 0:
			beat_gap = maxf(beat_gap, float(Time.get_ticks_msec() - beat_at))
	elif main.in_game:
		if Engine.get_process_frames() % 6 == 0:
			_beat.rpc_id(1)
		var me: Node = main.local_player()
		if me != null and _clicking and me.dead:
			_click_in -= delta
			if _click_in <= 0.0:
				_click_in = 0.5
				for down in [true, false]:
					var ev := InputEventMouseButton.new()
					ev.button_index = MOUSE_BUTTON_LEFT
					ev.pressed = down
					ev.position = Vector2(400, 300)
					if me.get("cam") != null:
						me._unhandled_input(ev)      # (the player's own handler: a headless game has no window to send it through)
					elif down:
						me.ask_back()                # (...nor a camera, without which the handler hears nothing: what it calls)
					_clicks += 1
		if me != null and _stall_ms > 0:
			if me.dead:
				_was_dead = true
			elif _was_dead:
				_was_dead = false
				OS.delay_msec(_stall_ms)


func _physics_process(_delta: float) -> void:
	if main != null and multiplayer.multiplayer_peer != null and multiplayer.is_server():
		if _no_falls:
			main.combat._fall_of.clear()


var _no_falls := true            # (the check's teleports are not falls; off while a fall is the cause)


@rpc("any_peer", "call_remote", "unreliable")
func _beat() -> void:
	if multiplayer.is_server():
		var now := Time.get_ticks_msec()
		if beat_at > 0:
			beat_gap = maxf(beat_gap, float(now - beat_at))
		beat_at = now


## A thread that only sleeps: when it oversleeps, the whole program was held (the machine: its disk,
## other programs), not one frame of the game. A frame the game itself spends does not hold it.
func _sleep_loop() -> void:
	while not _stop:
		var t0 := Time.get_ticks_usec()
		OS.delay_msec(50)
		held = maxf(held, (Time.get_ticks_usec() - t0) / 1000.0 - 50.0)


func _exit_tree() -> void:
	_stop = true
	if _sleeper != null and _sleeper.is_started():
		_sleeper.wait_to_finish()


func run(m: Node) -> void:
	main = m
	_sleeper = Thread.new()
	_sleeper.start(_sleep_loop)
	if not multiplayer.is_server():
		await _guest()
		return
	get_tree().create_timer(LIMIT).timeout.connect(func():
		_check(false, "the check finished in %.0f s" % LIMIT)
		_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var clicks := not OS.get_cmdline_user_args().has("--deathhang-noclick")
	Rules.set_value("base:respawn_on_click", clicks)      # (as a player's game: a click on the death screen brings them back)
	Rules.set_value("base:police", 0)        # (the arrest is the police's own bust, called here: no chase to wait on)
	Rules.set_value("base:wake_places", 0)   # (Windows 588, as item 703 for comeback and home: since Windows 492 an arrest wakes a player outside the police station; this check is about coming back home without a hang, so the wake places stay quiet)
	var entries: Array = main.map.get("homes", [])
	for e in entries:
		if str(e.get("home", "")) == "base:cottage" and main.homes.places.has(str(e.get("id", ""))):
			home = str(e["id"])
			break
	if home == "":
		_check(false, "the map has a cottage among its homes")
		_end()
		return
	wake = (main.homes.places[home]["wake"] as Node3D).global_position
	var cases: Array = []
	for c in CAUSES:
		cases.append(["foot", c])
	for s in STATES:
		cases.append([s, "shot" if s != "unbuilt" else "fall"])
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--deathhang-cases="):
			var only := arg.get_slice("=", 1).split(",")
			cases = cases.filter(func(c): return only.has(c[0]) or only.has(c[1]))
	want = cases.size() * 2 + 1
	guest = await _start_guest()
	if guest == 0:
		_check(false, "a guest joined (none in 120 s)")
		_end()
		return
	g_body = main.players.get_node_or_null(str(guest))
	# The guest's home: the cottage, in its record, as taking it at the door would leave it.
	var key: String = main.world_save.keys.get(guest, "")
	var rec: Dictionary = main.world_save.record(guest)
	rec["home"] = home
	main.world_save.changed()
	main.homes._publish()
	var told: Variant = main.come_back_at(guest, "died")
	_check(key != "" and told is Vector3 and (told as Vector3).distance_to(wake) < 0.1, "the guest (key %s) holds %s and comes back at its wake point (%s)" % [key != "", home, told])
	for c in cases:
		await _death(str(c[0]), str(c[1]))
	_end()


## One death: put the guest by the spawn in `state`, kill it by `cause`, watch it come back.
func _death(state: String, cause: String) -> void:
	var what := "%s, %s" % [state, cause]
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var from := Vector3(float(s[0]), float(s[1]), float(s[2]))
	if state == "unbuilt":           # (beyond the guest's view of the cottage, 800 m: the far end of the map's homes)
		var far_at := from
		for e in main.map.get("homes", []):
			var at: Array = e.get("at", [0, 0])
			var p := Vector3(float(at[0]), from.y, float(at[1]))
			if p.distance_to(wake) > far_at.distance_to(wake):
				far_at = p
		from = far_at + Vector3(0, 0, -25)
	var start: Vector3 = main.ground(from + Vector3(randf_range(-6, 6), 40.0, randf_range(-6, 6)))
	main.combat.heal(guest)
	g_body.teleport.rpc_id(guest, start + Vector3.UP * 0.2)
	await _wait(1.5)
	var made: Node = null
	match state:
		"car", "motorcycle", "motorboat", "helicopter":
			var side: Vector3 = start + Vector3(3.0, 0.5, 0.0)
			made = main._server_spawn({"id": VEHICLES[state], "xform": Transform3D(Basis(), main.ground(side + Vector3.UP * 30.0) + Vector3.UP * 0.6)}, 1)
			await _wait(1.0)
			await _ask("board", {})
		"prop":
			made = main._server_spawn({"id": "base:crate", "xform": Transform3D(Basis(), start + Vector3(0.0, 1.0, 1.5))}, 1)
			await _wait(0.6)
			await _ask("grab", {"name": str(made.name) if made else ""})
		"hands":
			await _ask("hands", {})
		"unbuilt":
			await _ask("let_go", {}, 20.0)
	var before: Dictionary = await _ask("look", {})
	# The kill.
	frame_gap = 0.0
	beat_gap = 0.0
	held = 0.0
	await _ask("reset", {"stall": 3000 if OS.get_cmdline_user_args().has("--deathhang-break") else 0})
	var dead_at := Time.get_ticks_msec()
	match cause:
		"shot":
			main.combat.damage(g_body, 1000.0, 1, {"weapon": "base:pistol"})
		"car":
			main.combat.damage(g_body, 1000.0, 0, {"run_over": true, "speed": 20.0})
		"fall":
			_no_falls = false
			g_body.teleport.rpc_id(guest, g_body.global_position + Vector3.UP * 70.0)
			await _until(func(): return main.combat.is_dead(guest), 12.0)
			_no_falls = true
		"drowning":
			main.combat.damage(g_body, 1000.0, 0, {"drowned": true})
		"fire":
			main.combat.damage(g_body, 1000.0, 0, {"fire": true})
		"explosion":
			main.combat.explode(g_body.global_position, {}, 1, "base:grenade_launcher")
			await _wait(0.3)
			if not main.combat.is_dead(guest):
				main.combat.damage(g_body, 1000.0, 1, {"explosion": true})
		"arrest":
			g_body.teleport.rpc_id(guest, main.come_back_at(guest, "busted"))    # (as police.gd _bust does)
	var died: bool = main.combat.is_dead(guest) or cause == "arrest"
	await _until(func(): return not main.combat.is_dead(guest), float(Rules.get_value("base:respawn_time", 3.0)) + 6.0)
	await _wait(2.0)
	var back: Dictionary = await _ask("look", {}, 10.0)
	await _wait(4.0)
	var later: Dictionary = await _ask("look", {}, 10.0)
	var gap: Dictionary = await _ask("gap", {}, 10.0)
	var secs := (Time.get_ticks_msec() - dead_at) / 1000.0
	var d := _off(back)
	var d2 := _off(later)
	var dy := absf(float(later.get("y", -999.0)) - wake.y)
	_check(died and not main.combat.is_dead(guest) and not bool(back.get("dead", true)) and d < 3.0 and d2 < 3.0 and dy < 2.0,
		"D1 %s: died (%s), back at the cottage on the guest's machine (%.1f m from its wake point, %.1f m 4 s later, %.1f m off its height; before, it was %.0f m away and the cottage's square built there: %s)" % [what, died, d, d2, dy, _off(before), before.get("home_built", "?")])
	var g_gap := float(gap.get("frame_gap", 99999.0))
	var g_held := float(gap.get("held", 0.0))
	# A long frame is the game's unless the sleeper on that machine was held nearly as long (the machine).
	var host_game := frame_gap >= STALL_MS and held < frame_gap * 0.5
	var guest_game := g_gap >= STALL_MS and g_held < g_gap * 0.5
	var beats_game := beat_gap >= STALL_MS and maxf(held, g_held) < beat_gap * 0.5
	var machine := (frame_gap >= STALL_MS or g_gap >= STALL_MS or beat_gap >= STALL_MS) and not (host_game or guest_game or beats_game)
	if machine:
		machine_slow.append(what)
	_check(not host_game and not guest_game and not beats_game and not gap.is_empty(),
		"D2 %s: the game stalled nowhere over %.0f s (longest frame: host %.0f ms, guest %.0f ms; guest's heartbeats at most %.0f ms apart; the machine held each program at most host %.0f ms, guest %.0f ms%s)" % [what, secs, frame_gap, g_gap, beat_gap, held, g_held, ": the machine was slow, not the game" if machine else ""])
	if made != null and is_instance_valid(made):
		made.queue_free()


func _off(r: Dictionary) -> float:
	if not r.has("x"):
		return 9999.0
	return Vector2(float(r["x"]) - wake.x, float(r["z"]) - wake.z).length()


func _start_guest() -> int:
	var port := Net.PORT
	var map := "base:region"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
		elif arg.begins_with("--map="):
			map = arg.get_slice("=", 1)
	var args := PackedStringArray(["--path", ProjectSettings.globalize_path("res://"),
		"--log-file", ProjectSettings.globalize_path("res://.test/deathhang_guest_%d.log" % port), "--"])
	if not OS.get_cmdline_user_args().has("--deathhang-window"):
		args.insert(0, "--headless")
	args.append_array(["--join=127.0.0.1", "--port=%d" % port, "--deathhang", "--map=%s" % map, "--player-secret=deathhang-guest", "--bake-dir=deathhang_%d" % port])
	var pid := OS.create_process(OS.get_executable_path(), args)
	print("DEATHHANG guest started (process %d)" % pid)
	if pid > 0:
		pids.append(pid)
	var found := 0
	var t := 0.0
	while found == 0 and t < 120.0:
		for b in main.players.get_children():
			if int(b.peer_id) != 1:
				found = int(b.peer_id)
		await _wait(0.25)
		t += 0.25
	print("DEATHHANG guest is peer %d after %.1f s" % [found, t])
	if found != 0:
		await _ask("ready", {}, 90.0)
	return found


func _ask(step: String, arg: Dictionary, limit: float = 15.0) -> Dictionary:
	said.erase(step)
	guest_step.rpc_id(guest, step, arg)
	await _until(func(): return said.has(step), limit)
	if not said.has(step):
		print("DEATHHANG no report from the guest for '%s' in %.0f s" % [step, limit])
	return said.get(step, {})


# --- the guest ---

@rpc("authority", "call_remote", "reliable")
func guest_step(step: String, arg: Dictionary) -> void:
	var r := {}
	var me: CharacterBody3D = main.local_player()
	match step:
		"ready":
			await _until(func(): return main.in_game and main.local_player() != null, 60.0)
		"board":
			for i in 20:
				if me.vehicle != null:
					break
				me._use()
				await _wait(0.25)
			r["in"] = me.vehicle != null
		"grab":
			var p: Node = main.entities.get_node_or_null(str(arg.get("name", ""))) if main.get("entities") != null else null
			if p != null and p.has_method("pick_up"):
				me.held = p
				me.hold_dist = 2.0
				p.pick_up()
			r["held"] = me.held != null
		"hands":
			main.combat.request_hands.rpc_id(1, false)
			await _wait(0.5)
			r["armed"] = main.combat.armed_of(multiplayer.get_unique_id())
		"let_go":
			# Far off, this machine lets the cottage's square go by itself (nothing built there).
			var k: Vector2i = main.city.cell_of(_wake_here())
			await _until(func(): return not main.city.is_loaded(k), 25.0)
			r["let_go"] = not main.city.is_loaded(k)
			r["solid"] = main.city.solid_at(_wake_here())
		"reset":
			frame_gap = 0.0
			held = 0.0
			_stall_ms = int(arg.get("stall", 0))
			_was_dead = false
			_clicking = true
		"look":
			r = {"x": me.global_position.x, "y": me.global_position.y, "z": me.global_position.z, "dead": me.dead,
				"home_built": main.city.is_loaded(main.city.cell_of(_wake_here())), "held_for_ground": me.get("_held_for_ground"), "restand": me.get("_restand"), "ui_open": Net.ui_open, "cam": me.get("cam") != null, "clicks": _clicks}
		"gap":
			r = {"frame_gap": frame_gap, "held": held}
	print("DEATHHANG guest step %s: %s" % [step, r])
	guest_says.rpc_id(1, step, r)


func _wake_here() -> Vector3:
	for pid in main.homes.places:
		if str(main.homes.places[pid]["home"]) == "base:cottage":
			return (main.homes.places[pid]["wake"] as Node3D).global_position
	return Vector3.ZERO


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		said[step] = report


func _guest() -> void:
	get_tree().create_timer(LIMIT).timeout.connect(func(): get_tree().quit())
	while true:
		await _wait(0.5)
		if main.in_game and (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
	get_tree().quit()


# --- both ---

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while not cond.call() and Time.get_ticks_msec() - t0 < limit * 1000.0:
		await get_tree().physics_frame
	return cond.call()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": deathhang, ", what)


var _ended := false

func _end() -> void:
	if _ended:
		return
	_ended = true
	if not machine_slow.is_empty():
		print("DEATHHANG note: the machine, not the game, held a frame over %.1f s in %s" % [STALL_MS / 1000.0, machine_slow])
	if want > 0 and checks != want:
		failed += 1
		print("CHECK FAIL: deathhang, %d verdicts, %d expected (a step did not run)" % [checks, want])
	print("DEATHHANG: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	for pid in pids:
		OS.kill(pid)
	get_tree().quit(1 if failed else 0)
