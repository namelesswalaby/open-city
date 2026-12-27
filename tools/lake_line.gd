extends Node
## Check: the Lake Line (Damhead, Option C) is a service a player can use. On base:region:
##     -- --host --lakeline --map=base:region
## With a guest in (-- --join=127.0.0.1 --lakeline --map=base:region) and --lakeline-pair on the
## host, the guest rides too and reports. Verdicts:
##   line     the line stops at the Circle, West 1, Upper Street and the Civic Campus, both ways
##   platform West 1's platform is under the player's feet beside the train, at its floor
##   board    at West 1 a player walks forward through an open door and is aboard
##   ride     the train stops at Upper Street and then the Civic Campus with the player aboard
##   alight   at the Civic Campus the player walks off and stands on the station's floor
##   back     from there, the same way aboard again, West 1 and off onto its platform
## Made fault: --lakeline-break=side (the player walks from the wrong side of the train: board
## must FAIL). Ends with LAKELINE: PASS or FAIL.

const LINE := "lake_line"
const WANT := ["circle", "west1", "upper_street", "civic_campus"]

var main: Node
var trains: Node
var me: Node3D
var failed: Array = []
var report: Dictionary = {}
var side_break := OS.get_cmdline_user_args().has("--lakeline-break=side")


func _ready() -> void:
	name = "LakeLineCheck"


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	me = main.local_player()
	var began := Time.get_ticks_msec()
	while not trains.circuits.has(LINE) and Time.get_ticks_msec() - began < 60000:
		await get_tree().physics_frame
	if not trains.circuits.has(LINE):
		_verdict("line", false, "core/trains.gd made no circuit for " + LINE)
		_finish()
		return
	if OS.get_cmdline_user_args().has("--lakeline-shots"):
		await _shots()
		return
	if multiplayer.is_server() and OS.get_cmdline_user_args().has("--lakeline-pair"):
		while multiplayer.get_peers().is_empty():
			await get_tree().create_timer(0.5).timeout
	_line()
	if await _ride("west1", "out", ["upper_street", "civic_campus"], "board", "ride", "alight"):
		await _ride("civic_campus", "back", ["upper_street", "west1"], "board_back", "back", "alight_back")
	if not multiplayer.is_server():
		_said.rpc_id(1, failed)
		await get_tree().create_timer(1.0).timeout
	elif OS.get_cmdline_user_args().has("--lakeline-pair"):
		began = Time.get_ticks_msec()
		while report.is_empty() and Time.get_ticks_msec() - began < 420000:
			await get_tree().create_timer(0.5).timeout
		_verdict("guest", not report.is_empty() and report["failed"].is_empty(), str(report.get("failed", "no report")))
	_finish()


@rpc("any_peer", "reliable")
func _said(what: Array) -> void:
	report = {"failed": what}


func _verdict(key: String, ok: bool, say: String) -> void:
	print("LAKELINE %s: %s: %s" % [key, "ok" if ok else "FAIL", say])
	if not ok:
		failed.append(key)


func _finish() -> void:
	var who := "" if multiplayer.is_server() else " guest"
	print("LAKELINE%s: %s (%d failed)" % [who, "PASS" if failed.is_empty() else "FAIL", failed.size()])
	get_tree().quit(0 if failed.is_empty() else 1)


func _line() -> void:
	var c: Dictionary = trains.circuits[LINE]
	var out: Array = []
	var back: Array = []
	for s: Dictionary in c["segs"]:
		if s["kind"] == "dwell" and s["station"] != "":
			(out if s["leg"] == "out" else back).append(s["station"])
	var rev := WANT.duplicate()
	rev.reverse()
	_verdict("line", out == WANT and back == rev, "out %s, back %s, %d trains %.0f s apart" % [out, back, int(c["n"]), float(c["headway"])])


func _x_of(station: String) -> float:
	var c: Dictionary = trains.circuits[LINE]
	for s: Dictionary in c["segs"]:
		if s["kind"] == "dwell" and s["station"] == station:
			return float(s["x0"])
	return 0.0


func _put(at: Vector3, yaw: float) -> void:
	me.global_position = at
	me.rotation.y = yaw
	me.velocity = Vector3.ZERO
	me._ride_v = Vector3.ZERO
	me._aboard_state.erase("body")
	me._aboard_state.erase("v_seen")


## The train next to stand at `station` going `leg`, doors wide: its number, or -1.
func _wait_for(station: String, leg: String, most: float) -> int:
	var c: Dictionary = trains.circuits[LINE]
	var until := Time.get_ticks_msec() + int(most * 1000.0)
	while Time.get_ticks_msec() < until:
		for n in int(c["n"]):
			var a: Dictionary = trains.train_at(LINE, n)
			if str(a.get("station", "")) == station and a["leg"] == leg and float(a.get("door", 0.0)) > 0.95 and float(a["u"]) < 4.0:
				return n
		await get_tree().physics_frame
	return -1


## Walk straight along `dir` until `done` says so, for `most` seconds.
func _walk(dir: Vector3, done: Callable, most: float) -> bool:
	var until := Time.get_ticks_msec() + int(most * 1000.0)
	me.auto_move = true
	while Time.get_ticks_msec() < until and not done.call():
		me.rotation.y = atan2(-dir.x, -dir.z)
		await get_tree().physics_frame
	me.auto_move = false
	return done.call()


func _ride(from: String, leg: String, stops: Array, v_board: String, v_ride: String, v_off: String) -> bool:
	var c: Dictionary = trains.circuits[LINE]
	var car: Dictionary = c["car"]
	var stop := {"station": from, "leg": leg, "x": _x_of(from)}
	var side := 1.0 if leg == "out" else -1.0
	var mid: Transform3D = trains.car_transform(LINE, {"x": stop["x"], "leg": leg}, 1)
	var across: Vector3 = (mid.basis.x * side).normalized()          # from the track to the platform
	var spot: Transform3D = trains.platform_spot(LINE, stop, 1)
	# (the middle car's middle doorway; with the made fault, the far side of the train)
	var at := Vector3(spot.origin.x, spot.origin.y + 0.05, spot.origin.z)
	if side_break:
		at -= across * (2.0 * (at - mid.origin).dot(across))
	_put(at, atan2(across.x, across.z))
	for i in 90:
		await get_tree().physics_frame
	if from == "west1":
		var floor_at: float = mid.origin.y + float(car["floor"])
		_verdict("platform", me.is_on_floor() and absf(me.global_position.y - floor_at) < 0.3,
			"feet %.2f, the car's floor %.2f, on floor %s" % [me.global_position.y, floor_at, me.is_on_floor()])
	var n := await _wait_for(from, leg, 360.0)
	if n < 0:
		_verdict(v_board, false, "no train stood at %s going %s in 360 s" % [from, leg])
		return false
	var toward := -across if not side_break else across
	var on := await _walk(toward, func(): return str(me.aboard) != "", 5.0)
	if on:          # (in from the doorway to the aisle, as a rider would)
		var inside: Node3D = preload("res://core/aboard.gd").find(get_tree(), str(me.aboard))
		await _walk(toward, func(): return absf((inside.global_transform.affine_inverse() * me.global_position).x) < 0.3, 3.0)
	for i in 30:
		await get_tree().physics_frame
	on = on and str(me.aboard).begins_with("Train_%s_%d_" % [LINE, n])
	_verdict(v_board, on, "train %d at %s: aboard '%s' at %s" % [n, from, me.aboard, me.global_position])
	if not on:
		return false
	var met: Array = []
	var until := Time.get_ticks_msec() + 240000
	while Time.get_ticks_msec() < until and str(me.aboard) != "":
		var a: Dictionary = trains.train_at(LINE, n)
		var here := str(a.get("station", ""))
		if here != "" and here != from and (met.is_empty() or met[-1] != here):
			met.append(here)
		if here == stops[-1] and float(a.get("door", 0.0)) > 0.95:
			break
		await get_tree().physics_frame
	var rode := met == stops and str(me.aboard) != ""
	_verdict(v_ride, rode, "stood at %s, aboard '%s'" % [met, me.aboard])
	if not rode:
		return false
	var there: Transform3D = trains.car_transform(LINE, trains.train_at(LINE, n), 1)
	var leave: Vector3 = (there.basis.x * (1.0 if trains.train_at(LINE, n)["leg"] == "out" else -1.0)).normalized()
	# (first along the car to the nearest doorway, as a rider would: the ride leaves them where it leaves them)
	var body: Node3D = preload("res://core/aboard.gd").find(get_tree(), str(me.aboard))
	var local: Vector3 = body.global_transform.affine_inverse() * me.global_position
	var doors := int(car["doors"])
	var door_z := 0.0
	var near := INF
	for i in doors:
		var z := float(car["length"]) * (i + 0.5) / doors - float(car["length"]) / 2.0
		if absf(z - local.z) < near:
			near = absf(z - local.z)
			door_z = z
	var along: Vector3 = body.global_basis.z.normalized() * signf(door_z - local.z)
	await _walk(along, func(): return absf((body.global_transform.affine_inverse() * me.global_position).z - door_z) < 0.25, 5.0)
	var off := await _walk(leave, func(): return str(me.aboard) == "" and (me.global_position - there.origin).dot(leave) > float(car["width"]) / 2.0 + 0.8, 5.0)
	for i in 120:
		await get_tree().physics_frame
	var floor_y: float = there.origin.y + float(car["floor"])
	off = off and me.is_on_floor() and absf(me.global_position.y - floor_y) < 0.4
	_verdict(v_off, off, "at %s: feet %.2f, the car's floor %.2f, on floor %s, aboard '%s', %.2f m out from the car's middle" % [stops[-1], me.global_position.y, floor_y, me.is_on_floor(), me.aboard, (me.global_position - there.origin).dot(leave)])
	return off


## Pictures (not a check): the arch from the reviewed viewpoints, and a train standing at West 1,
## by day and at night, into .test/lakeline/.
func _shots() -> void:
	const Weather := preload("res://core/weather.gd")
	me.visible = false
	var ui = main.get("hud")
	if ui is CanvasItem or ui is CanvasLayer:
		ui.visible = false
	var cam := Camera3D.new()
	add_child(cam)
	cam.current = true
	var c: Dictionary = trains.circuits[LINE]
	var mid: Transform3D = trains.car_transform(LINE, {"x": _x_of("west1"), "leg": "out"}, 1)
	var views := [
		["outflow", Vector3(6432, 2.4, -5195), Vector3(6422, 44, -5339), 61.0, false],
		["banks", Vector3(6436, 10, -5050), Vector3(6434, 64, -5338), 48.0, false],
		["arch", Vector3(6365, 11, -5256), Vector3(6424, 30, -5337), 50.0, false],
		["crest", Vector3(6403, 35.7, -5453), Vector3(6420, 53, -5338), 65.0, false],
		["deck", Vector3(6368, 41.5, -5322), Vector3(6440, 38.5, -5340), 60.0, false],
		["train", mid * Vector3(8.0, 2.6, -26.0), mid * Vector3(1.0, 1.8, 0.0), 62.0, true],
	]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/lakeline"))
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	# (the player stands on West 1's south platform, so the station and the trains near it are made)
	for i in 60:
		me.teleport(trains.platform_spot(LINE, {"station": "west1", "leg": "out", "x": _x_of("west1")}, 1).origin + Vector3.UP * 0.2)
		await get_tree().create_timer(0.5).timeout
		if main.city.idle() and i > 10:
			break
	for hour in [14.0, 22.3]:
		Rules.set_value("base:time_of_day", hour)
		await get_tree().create_timer(3.0).timeout
		for view in views:
			if view[4]:
				await _wait_for("west1", "out", 360.0)
			cam.fov = view[3]
			cam.look_at_from_position(view[1], view[2])
			for i in (90 if view[4] else 240):
				await RenderingServer.frame_post_draw
			var file := "res://.test/lakeline/%s_%s.jpg" % [view[0], "day" if hour < 18 else "night"]
			get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path(file), 0.9)
			print("SHOT %s draws=%d prims=%d" % [file.get_file(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
					RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	main.quit_quietly()
