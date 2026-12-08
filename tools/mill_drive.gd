extends Node
## Check: the mill's drive (item 154; core/blocks/mill_drive.gd, "MillDrive" in
## mods/base/blocks/mill.tscn, its clock in core/sluice.gd). One command, on the game's own map:
##     -- --host --milldrive [--port=N] [--milldrive-break=link|clock]
## The host starts one guest itself (the same program and folder, --join=127.0.0.1 on its port,
## with a kept-city cache of its own) and stops it. The PC's models may not have the parts yet,
## so on each machine the check puts three bare ones by the drive, named as the PC's will be
## (`mill_gate`, `mill_shaft`, a box `mill_belt`), and leaves `mill_wheel` and
## `mill_stone_runner` to whatever the models hold.
##   D1  the mill's square is built: its drive stands there, finds the three parts by name, and
##       skips what is missing without an error.
##   D2  the host shuts the lever: the shaft comes to rest within 20 s; then the gate is down and
##       neither sound is playing.
##   D3  the host opens it: 5 s on, the shaft turns above half its full speed, the gate is up and
##       both sounds play.
##   D4  both sounds are louder in the basement (under the wheel's wall) than at the door.
##   D5  the guest's shaft, turning steadily, stands within 10 degrees of the host's at the same
##       instant (the same machine's wall clock, read by both).
##   D6  the same, 3 s into a coast down after the host shut the lever (the drive easing).
## Ends MILLDRIVE: PASS or FAIL. --milldrive-break=link (the drive does not follow the lever):
## D2 must FAIL. --milldrive-break=clock (each machine by its own clock): D5 and D6 must FAIL,
## unless the two processes' clocks happen to stand within 10 degrees of a turn apart.

const CELL := Vector2i(-64, -67)       # the mill falls' square on the region map (tools/mill_place.gd)
const ID := "mill"
const CHECKS := 6
const BASEMENT := Vector3(-6.0, -2.5, 26.0)     # (the scene's space: the drive stands at its origin)
const DOOR := Vector3(-2.8, 1.2, 34.5)          # the main door, in the street side (art/mill.py DOOR_X)

var main: Node
var failed := 0
var checks := 0
var said: Dictionary = {}
var pids: Array = []


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		await _guest()
		return
	get_tree().create_timer(300.0).timeout.connect(func():
		_check(false, "the check finished in 300 s")
		_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var city = main.city
	city.extra_anchors = [city.origin(CELL)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	await _until(func(): return _drive() != null and not main.sluice.levers(ID).is_empty(), 90.0)
	var drive: Node3D = _drive()
	if drive == null:
		for i in CHECKS:
			_check(false, "the mill's drive stands (none in 90 s)")
		_end()
		return
	var before: Array = drive.parts.keys()
	_add_parts(drive)
	await _wait(1.2)
	var found: Array = drive.parts.keys()
	found.sort()
	_check(found.has("mill_gate") and found.has("mill_shaft") and found.has("mill_belt") and drive.state.has("run"),
		"D1 the square built in %.1f s; the drive found %s (before the check's three: %s); missing ones skipped, the drive still running (run %.1f s)" % [
			(Time.get_ticks_msec() - began) / 1000.0, found, before, float(drive.state.get("run", -1.0))])

	var lever: Node3D = main.sluice.levers(ID)[0]
	var me: Node3D = main.local_player()
	me.teleport(lever.global_position + lever.global_basis.x.normalized() * 1.0 + Vector3(0, 0.1, 0))
	await _wait(2.0)

	# D2: shut, to rest within 20 s.
	main.sluice.press(ID)
	var t0 := Time.get_ticks_msec()
	var rest_at := -1.0
	while (Time.get_ticks_msec() - t0) / 1000.0 < 24.0:
		var sp := await _speed(drive)
		if sp >= 0.0 and sp < 0.001:
			rest_at = (Time.get_ticks_msec() - t0) / 1000.0
			break
	var gate_y := _gate_lift(drive)
	_check(not main.sluice.running(ID) and rest_at >= 0.0 and rest_at <= 20.0 and not drive.grind.playing and not drive.belt.playing and gate_y < 0.01,
		"D2 the host shuts the lever (shut %s): the shaft at rest after %.1f s (20 allowed, -1 never); the gate lifted %.2f m; grinding playing %s, belt playing %s" % [
			not main.sluice.running(ID), rest_at, gate_y, drive.grind.playing, drive.belt.playing])

	# D3: open, above half speed 5 s on.
	await _wait(1.1)
	main.sluice.press(ID)
	await _wait(5.0)
	var full: float = float(drive.shaft_rpm) / 60.0 * TAU
	var sp3 := await _speed(drive)
	gate_y = _gate_lift(drive)
	_check(main.sluice.running(ID) and sp3 > 0.5 * full and gate_y > 0.5 * float(drive.gate_lift) and drive.grind.playing and drive.belt.playing,
		"D3 the host opens it: 5 s on the shaft turns %.2f rad/s (full %.2f, half wanted); the gate lifted %.2f m of %.2f; grinding playing %s, belt playing %s" % [
			sp3, full, gate_y, float(drive.gate_lift), drive.grind.playing, drive.belt.playing])

	# D4: louder in the basement than at the door.
	var down: Vector3 = drive.to_global(BASEMENT)
	var door: Vector3 = drive.to_global(DOOR)
	var words: Array = []
	var ok4 := true
	for p: AudioStreamPlayer3D in [drive.grind, drive.belt]:
		var b := _heard(p, down)
		var d := _heard(p, door)
		ok4 = ok4 and b > d and p.bus == &"Ambience"
		words.append("%s on %s: %.1f dB in the basement, %.1f at the door" % [p.name, p.bus, b, d])
	_check(ok4, "D4 " + ", ".join(words))

	# D5 and D6: the guest.
	var a := await _start_guest()
	if a == 0:
		for i in CHECKS - checks:
			_check(false, "a guest joined (none in 120 s)")
		_end()
		return
	var a_body: Node3D = main.players.get_node_or_null(str(a))
	a_body.teleport.rpc_id(a, lever.global_position + lever.global_basis.z.normalized() * 4.0 + Vector3(0, 0.5, 0))
	var r: Dictionary = await _ask(a, "ready", 90.0)
	print("MILLDRIVE guest ready: %s" % [r])
	var worst := await _compare(a, drive, 5)
	_check(worst <= 10.0, "D5 turning steadily, the guest's shaft stands within %.1f degrees of the host's at the same instant (worst of 5; 10 allowed; the guest's clock known %s)" % [worst, r.get("clock", "?")])

	main.sluice.press(ID)
	await _wait(3.0)
	var sp6 := await _speed(drive)
	worst = await _compare(a, drive, 3)
	_check(worst <= 10.0 and sp6 > 0.0 and sp6 < full * 0.95,
		"D6 3 s into the coast down (the host's shaft at %.2f rad/s of %.2f), the guest's shaft within %.1f degrees of the host's (worst of 3; 10 allowed)" % [sp6, full, worst])
	_end()


## The host's shaft angle at the guest's wall-clock instant, against the guest's: the worst gap, degrees.
func _compare(peer: int, drive: Node3D, times: int) -> float:
	var worst := -1.0
	for i in times:
		var r: Dictionary = await _ask(peer, "angle", 5.0)
		if not r.has("angle"):
			return INF
		var ago := Time.get_unix_time_from_system() - float(r["unix"])
		var st: Dictionary = main.sluice.drive_at(ID, main.sluice.drive_params(ID), main.sluice.clock() - ago)
		var host_angle := fposmod(float(st["run"]) * float(drive.shaft_rpm) / 60.0 * TAU, TAU)
		var gap := rad_to_deg(absf(angle_difference(host_angle, float(r["angle"]))))
		print("MILLDRIVE compare %d: host %.1f deg, guest %.1f deg (%.3f s ago), gap %.1f" % [i, rad_to_deg(host_angle), rad_to_deg(float(r["angle"])), ago, gap])
		worst = maxf(worst, gap)
		await _wait(0.3)
	return worst


func _start_guest() -> int:
	var had: Array = main.players.get_children().map(func(p): return int(p.peer_id))
	var port := Net.PORT
	var extra: Array = []
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
		elif arg.begins_with("--milldrive-break="):
			extra.append(arg)
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), "--"])
	args.append_array(["--join=127.0.0.1", "--port=%d" % port, "--milldrive", "--bake-dir=milldrive_%d" % port])
	args.append_array(extra)
	var pid := OS.create_process(OS.get_executable_path(), args)
	print("MILLDRIVE guest started (process %d)" % pid)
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
	print("MILLDRIVE guest is peer %d after %.1f s" % [found, t])
	return found


func _ask(peer: int, step: String, limit: float) -> Dictionary:
	var key := "%d:%s" % [peer, step]
	said.erase(key)
	guest_step.rpc_id(peer, step)
	await _until(func(): return said.has(key), limit)
	if not said.has(key):
		print("MILLDRIVE no report from %d for '%s' in %.0f s" % [peer, step, limit])
	return said.get(key, {})


@rpc("authority", "call_remote", "reliable")
func guest_step(step: String) -> void:
	var r := {}
	match step:
		"ready":
			await _until(func(): return _drive() != null, 85.0)
			var drive := _drive()
			if drive != null:
				_add_parts(drive)
				await _until(func(): return main.trains.clock_known() and drive.parts.has("mill_shaft"), 30.0)
				await _wait(1.0)
				r = {"parts": drive.parts.keys(), "clock": main.trains.clock_known(), "rtt": main.trains.clock_rtt}
		"angle":
			var drive := _drive()
			if drive != null and drive.parts.has("mill_shaft"):
				await get_tree().process_frame
				r = {"angle": _node_angle(drive.parts["mill_shaft"][0], drive.shaft_axis), "unix": Time.get_unix_time_from_system()}
	guest_says.rpc_id(1, step, r)


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		said["%d:%s" % [multiplayer.get_remote_sender_id(), step]] = report


func _guest() -> void:
	get_tree().create_timer(300.0).timeout.connect(func(): get_tree().quit())
	while true:
		await _wait(0.5)
		if main.in_game and (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
	get_tree().quit()


# --- both ---

func _drive() -> Node3D:
	for n in get_tree().get_nodes_in_group("mill_drives"):
		if is_instance_valid(n) and n.is_inside_tree() and str(n.id) == ID:
			return n
	return null


## Three bare parts by the drive, named as the PC's models will name them.
func _add_parts(drive: Node3D) -> void:
	var at: Vector3 = drive.to_global(drive.belt_at)
	var shaft := Node3D.new()
	shaft.name = "mill_shaft"
	var gate := Node3D.new()
	gate.name = "mill_gate"
	var belt := MeshInstance3D.new()
	belt.name = "mill_belt_001"            # (a copy's number, as Blender gives one)
	var box := BoxMesh.new()
	box.size = Vector3(0.2, 2.0, 0.05)
	box.material = StandardMaterial3D.new()
	belt.mesh = box
	for n: Node3D in [shaft, gate, belt]:
		drive.get_parent().add_child(n)
		n.global_position = at
		n.add_to_group("drive_parts")       # (as core/block_scene.gd does for a model's nodes named mill_*)
	drive.find_parts()


## How far the shaft turns in 0.1 s, as rad/s, read from its node.
func _speed(drive: Node3D) -> float:
	var list: Array = drive.parts.get("mill_shaft", [])
	if list.is_empty():
		return -1.0
	var n: Node3D = list[0]
	var a0 := _node_angle(n, drive.shaft_axis)
	var t0 := Time.get_ticks_usec()
	await _wait(0.1)
	return absf(angle_difference(a0, _node_angle(n, drive.shaft_axis))) / maxf(0.001, (Time.get_ticks_usec() - t0) / 1000000.0)


## A part's angle about its axis from where it stood at first (the drive keeps that, drive_rest).
func _node_angle(n: Node3D, axis: Vector3) -> float:
	var rest: Transform3D = n.get_meta("drive_rest", n.transform)
	var rel: Basis = rest.basis.inverse() * n.basis
	var q := rel.get_rotation_quaternion()
	var a := q.get_angle()
	if q.get_axis().dot(axis.normalized()) < 0.0:
		a = -a
	return fposmod(a, TAU)


func _gate_lift(drive: Node3D) -> float:
	var list: Array = drive.parts.get("mill_gate", [])
	if list.is_empty():
		return -1.0
	var n: Node3D = list[0]
	var rest: Transform3D = n.get_meta("drive_rest", n.transform)
	return n.position.distance_to(rest.origin)


## A sound's level at a point: its volume less the inverse-distance fall-off (Godot's default model).
func _heard(p: AudioStreamPlayer3D, at: Vector3) -> float:
	var d := maxf(0.1, p.global_position.distance_to(at))
	return p.volume_db + linear_to_db(p.unit_size / d)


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
	print("CHECK ", "ok" if ok else "FAIL", ": milldrive, ", what)


var _ended := false

func _end() -> void:
	if _ended:
		return
	_ended = true
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: milldrive, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("MILLDRIVE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	for pid in pids:
		OS.kill(pid)
	get_tree().quit(1 if failed else 0)
