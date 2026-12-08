extends Node
## Test: photo mode (core/photo_mode.gd, mods/base/photo/).
##     -- --host --photo [--port=N]          (with no window, every check but the picture's file)
##     godot --path . -- --host --photo      (with a window: the picture too)
## Alone, nothing else about:
##   P1 the key's action (photo) goes into photo mode: active, the HUD not seen, photo mode's
##      camera is the one drawing, the player's keys stand still (Net.ui_open)
##   P2 the HUD shown again by something else is hidden again by the next frame
##   P3 the leash: the camera pushed 100 m away stops within "leash" of the player's head
##   P4 the field of view: below fov_min is fov_min, 55 is 55 on the camera
##   P5 the hour (host): set to 18.5, the time-of-day rule is 18.5 and the sun has moved
##   P6 the move keys move the camera and not the player (move_fwd held half a second)
##   P7 the filters: none and the base game's three, in order; choosing one shows its shade
##   P8 the second press saves the picture and leaves: with a window, a PNG in user://photos/
##      the size of the game's own frame; with none, not judged (said so)
##   N1 the note (item 264) beside the picture: with a window, photo_<..>.json beside the PNG; with
##      none, save_note() on a made-up picture path in user://photos/; read back, it has every
##      field (version, map, x z h, area, heading, hour, weather, riding, fps, worst_ms, cpu_ms,
##      gpu_ms, people, cars, camera), x and z are the player's as P was pressed, the version is
##      the game's, and no value names a folder (no slash of either kind)
##   P9 out again: the HUD seen, the player's keys back, the player's camera drawing again
## Ends PHOTO: PASS or FAIL.
## `-- --photo-break` (core/photo_mode.gd) leaves the HUD up in photo mode: P1 and P2 must FAIL.
## `-- --photo-note-break` writes no note: N1 must FAIL.

var main: Node
var fails := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	await _wait(1.0)
	main._set_ui_open(false)          # (as the first click into the game does)
	await _checks()
	print("PHOTO: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _press(action: String) -> void:
	var e := InputEventAction.new()
	e.action = action
	e.pressed = true
	Input.parse_input_event(e)
	await get_tree().process_frame
	var up := InputEventAction.new()
	up.action = action
	up.pressed = false
	Input.parse_input_event(up)
	await get_tree().process_frame


func _checks() -> void:
	var photo: Node = main.photo
	var me: Node3D = main.local_player()
	var windowed := DisplayServer.get_name() != "headless"
	var player_cam: Camera3D = get_viewport().get_camera_3d()
	var leash := float(photo.conf["leash"])

	# P1
	var me_at: Vector3 = me.global_position
	await _press("photo")
	await get_tree().process_frame
	_verdict(photo.active and not main.hud.is_visible_in_tree() and get_viewport().get_camera_3d() == photo.cam and Net.ui_open,
		"P1 the photo key: in photo mode %s, HUD seen %s, its camera drawing %s, the player's keys still %s"
		% [photo.active, main.hud.is_visible_in_tree(), get_viewport().get_camera_3d() == photo.cam, Net.ui_open])

	# P2
	main.hud.show()
	await get_tree().process_frame
	await get_tree().process_frame
	_verdict(not main.hud.is_visible_in_tree(), "P2 the HUD shown again by something else: seen a frame later %s" % main.hud.is_visible_in_tree())

	# P3
	photo.move_by(Vector3(100, 0, 0))
	await get_tree().process_frame
	var head: Vector3 = me.global_position + Vector3(0, 1.6, 0)
	var off: float = photo.cam.global_position.distance_to(head)
	_verdict(off <= leash + 0.05 and off >= leash - 0.5, "P3 the leash: pushed 100 m, the camera is %.2f m from the head (leash %.1f)" % [off, leash])

	# P4
	photo.set_fov(5.0)
	var low: float = photo.cam.fov
	photo.set_fov(55.0)
	_verdict(is_equal_approx(low, float(photo.conf["fov_min"])) and is_equal_approx(photo.cam.fov, 55.0),
		"P4 the field of view: 5 gives %.1f (fov_min %.1f), 55 gives %.1f" % [low, float(photo.conf["fov_min"]), photo.cam.fov])

	# P5
	var sun_was: Vector3 = main.sun.rotation_degrees
	var hour_ok: bool = photo.set_hour(18.5)
	await get_tree().process_frame
	var hour := float(Rules.get_value("base:time_of_day", -1.0))
	_verdict(hour_ok and is_equal_approx(hour, 18.5) and main.sun.rotation_degrees.distance_to(sun_was) > 1.0,
		"P5 the hour on the host: set %s, the rule %.2f, the sun moved %.1f degrees" % [hour_ok, hour, main.sun.rotation_degrees.distance_to(sun_was)])

	# P6
	photo.move_by(-photo._offset + Vector3(0, 0.5, 3.0))       # (back near the player, room to move)
	await get_tree().process_frame
	var cam_was: Vector3 = photo.cam.global_position
	var me_was: Vector3 = me.global_position
	Input.action_press("move_fwd")
	await _wait(0.5)
	Input.action_release("move_fwd")
	await get_tree().process_frame
	var cam_moved: float = photo.cam.global_position.distance_to(cam_was)
	var me_moved: float = Vector2(me.global_position.x, me.global_position.z).distance_to(Vector2(me_was.x, me_was.z))
	_verdict(cam_moved > 0.8 and me_moved < 0.1, "P6 move_fwd held 0.5 s: the camera moved %.2f m, the player %.2f m" % [cam_moved, me_moved])

	# P7
	var ids: Array = photo.filter_ids
	var picked: bool = photo.choose_filter("mono")
	_verdict(ids.size() >= 4 and ids[0] == "none" and ids.has("warm") and ids.has("mono") and ids.has("faded") and picked and photo._shade.visible,
		"P7 the filters: %s; black and white chosen %s, its shade seen %s" % [ids, picked, photo._shade.visible])
	photo.choose_filter("none")

	var test_png := "user://photos/photo_notetest_%d.png" % OS.get_process_id()
	var test_note := "" if windowed else str(photo.save_note(test_png))    # (while photo mode's camera is up, as shoot() writes it)

	# P8
	var done := [false, ""]
	var shoot := func():
		done[1] = await photo.shoot()
		done[0] = true
	shoot.call()
	var waited := 0.0
	while not done[0] and waited < 5.0:
		await get_tree().process_frame
		waited += get_process_delta_time()
	var path: String = done[1]
	if windowed:
		var img := Image.load_from_file(path) if path != "" and FileAccess.file_exists(path) else null
		var frame := get_viewport().get_visible_rect().size
		_verdict(img != null and path.begins_with("user://photos/") and img.get_size() == Vector2i(frame),
			"P8 the picture: %s, %s, frame %s" % [path if path != "" else "none", str(img.get_size()) if img != null else "not read", Vector2i(frame)])
	else:
		print("CHECK skip: P8 the picture is not judged with no window (path %s); run with a window for it" % (path if path != "" else "none"))
	# N1
	var note_path: String = (path.get_basename() + ".json") if windowed and path != "" else test_note
	_check_note(note_path, me_at)
	if not windowed and test_note != "":
		DirAccess.remove_absolute(test_note)
	_verdict(not photo.active, "P8 after the picture: out of photo mode %s" % (not photo.active))

	# P9
	await get_tree().process_frame
	var back_cam: bool = get_viewport().get_camera_3d() == player_cam or not windowed
	_verdict(main.hud.is_visible_in_tree() and not Net.ui_open and back_cam,
		"P9 out again: HUD seen %s, the player's keys back %s, the player's camera drawing %s" % [main.hud.is_visible_in_tree(), not Net.ui_open, back_cam])
	Rules.set_value("base:time_of_day", 13.0)


func _check_note(note_path: String, me_at: Vector3) -> void:
	if note_path == "" or not FileAccess.file_exists(note_path):
		_verdict(false, "N1 the note beside the picture: none written (%s)" % (note_path if note_path != "" else "no path"))
		return
	var n = JSON.parse_string(FileAccess.get_file_as_string(note_path))
	if not n is Dictionary:
		_verdict(false, "N1 the note: not a JSON object")
		return
	var want := ["version", "map", "x", "z", "h", "area", "heading", "hour", "weather", "riding",
		"fps", "worst_ms", "cpu_ms", "gpu_ms", "people", "cars", "camera"]
	var missing := want.filter(func(k): return not (n as Dictionary).has(k))
	var foldered := []
	for k in n:
		var v := str(n[k])
		if "/" in v or "\\" in v:
			foldered.append(k)
	var here := Vector2(float(n.get("x", 1e9)), float(n.get("z", 1e9))).distance_to(Vector2(me_at.x, me_at.z))
	var version_ok := str(n.get("version", "")) == str(ProjectSettings.get_setting("application/config/version", "?"))
	var cam_ok: bool = n.get("camera") is Dictionary and (n["camera"] as Dictionary).has("fov")
	_verdict(missing.is_empty() and foldered.is_empty() and here < 1.0 and version_ok and cam_ok,
		"N1 the note: missing %s, values naming a folder %s, %.2f m from where P was pressed, version %s (%s), camera %s; area '%s', %s people, %s cars"
		% [missing, foldered, here, n.get("version", "-"), version_ok, cam_ok, n.get("area", "-"), n.get("people", "-"), n.get("cars", "-")])
