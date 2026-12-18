extends Node
## Check (item 614): a bad day is seen. Two people on the sidewalk by the player's start at 1 p.m.; one's
## bad day begins as a sulk, the other's as a cry (core/npc.gd start_break). Each must take that pose, the
## pose must be in mods/base/people/poses.json, and the figure's head and both arms (upper and fore) must be
## turned well off standing (over 0.25 rad) and most of the way there (core/figure.gd pose_reached).
## With a window it saves a picture of the two from 7 m, the game alone (no menus or HUD), in
## .test/baddaypose/ (the DEVLOG's pictures are copied from there).
##     -- --host --baddaypose [--port=N]
## Made fault --pose-break=bare (the two poses taken out of the shared list): BADDAYPOSE: FAIL.
## Ends with BADDAYPOSE: PASS or FAIL.

const Figure := preload("res://core/figure.gd")

var main: Node
var me: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	await _wait(2.0)
	if OS.get_cmdline_user_args().has("--pose-break=bare"):
		Figure.shared_poses.erase("cry")
		Figure.shared_poses.erase("sulk")
	var base: Vector3 = me.global_position + me.global_basis.z * -6.0
	var people: Array = []
	for i in 2:
		var at: Vector3 = main.ground(base + me.global_basis.x * (1.2 if i == 0 else -1.2)) + Vector3.UP * 0.95
		var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(me.global_basis.rotated(Vector3.UP, PI), at), "path": [at], "transient": true, "fighter": false, "armed": false})
		people.append(p)
	await _wait(1.0)
	people[0].start_break({"do": "sulk", "secs": 60})
	people[1].start_break({"do": "cry", "secs": 60})
	await _wait(0.5)
	if DisplayServer.get_name() == "headless":          # (a headless machine draws no limbs: step them here, as tools/aimed.gd does)
		for f in 90:
			for p in people:
				if p.figure != null:
					p.figure.animate(1.0 / 60.0)
	else:
		await _wait(1.0)
	for i in 2:
		var p: Node3D = people[i]
		var kind: String = ["sulk", "cry"][i]
		var fig = p.get("figure")
		var asked: Dictionary = fig.pose_turns() if fig != null else {}
		var reached: Array = []
		for part in ["head", "upper_arm_l", "upper_arm_r", "forearm_l", "forearm_r"]:
			if asked.has(part) and (asked[part] as Vector3).length() > 0.25 and fig.pose_reached(part) > 0.7:
				reached.append(part)
		_say(p.pose == kind and fig != null and fig.pose == kind and Figure.shared_poses.has(kind) and reached.size() == 5,
			"a %s: pose '%s' (figure '%s'), in poses.json %s, %d joints asked; the head and both arms turned off standing and there: %s" % [kind, p.pose, fig.pose if fig != null else "-", Figure.shared_poses.has(kind), asked.size(), reached])
	if DisplayServer.get_name() != "headless":
		await _picture(people)
	for p in people:
		p.end_break()
		p.queue_free()
	print("BADDAYPOSE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


func _picture(people: Array) -> void:
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 50.0
	cam.make_current()
	me.visible = false
	for layer in main.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	var dir := ProjectSettings.globalize_path("res://.test/baddaypose")
	DirAccess.make_dir_recursive_absolute(dir)
	var mid: Vector3 = (people[0].global_position + people[1].global_position) * 0.5
	var facing: Vector3 = people[0].global_basis.z
	facing.y = 0.0
	facing = facing.normalized()
	# The two from 6 m (street distance), then each from 3 m, a little to one side, at eye height.
	var shots := [["sulk_and_cry_day", mid, 6.0], ["sulk_day", people[0].global_position, 3.0], ["cry_day", people[1].global_position, 3.0]]
	for shot in shots:
		var at: Vector3 = shot[1]
		var side: Vector3 = facing.cross(Vector3.UP) * float(shot[2]) * 0.25
		cam.look_at_from_position(at + facing * float(shot[2]) + side + Vector3(0, 0.75, 0), at + Vector3(0, 0.1, 0))
		await _wait(1.0)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join(str(shot[0]) + ".png"))
		print("BADDAYPOSE picture: .test/baddaypose/%s.png" % shot[0])


func _say(ok: bool, what: String) -> void:
	print("BADDAYPOSE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
