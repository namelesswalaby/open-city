extends "res://tools/street_moves.gd"
## Loose, unpushed: how often people in a move are drawn anew at several distances, and how far a hand jumps each time.
func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 15.0)
	var origin: Vector3 = main.ground(PLACE)
	var me: Node3D = main.local_player()
	me.global_position = origin + Vector3(12, 1, 0)
	me.visible = false
	main.add_child(cam)
	cam.fov = 60.0
	var eye := origin + Vector3(20.0, 1.7, -1.0)
	cam.look_at_from_position(eye, origin + Vector3(-25.0, 0.9, -1.0))
	main.city.refresh()
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	for i in 120:
		await get_tree().physics_frame
	cam.current = true
	var all := []
	for d in [6.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0]:
		for k in 3:
			var at := origin + Vector3(20.0 - d, 0, -1.0 + (k - 1) * (0.7 + d * 0.06))
			all.append([d, ["talk", "phone", "lean"][k], stand(at, PI / 2, pick_of(STYLES[(all.size()) % STYLES.size()], true), ["talk", "phone", "lean"][k])])
	for i in 240:
		await get_tree().physics_frame
	var out := "res://.test/moves_far"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var last := {}
	var seen := {}
	var most := {}
	var gap := {}
	var longest := {}
	var t0 := Time.get_ticks_usec()
	var n := 0
	while Time.get_ticks_usec() - t0 < 8000000:
		await get_tree().process_frame
		n += 1
		for i in all.size():
			var rig = all[i][2].figure.human
			var b: int = rig.find_bone("hand_r")
			if b < 0:
				b = rig.get_bone_count() - 1
			var p: Vector3 = rig.get_bone_global_pose(b).origin
			var now := Time.get_ticks_usec() / 1000.0
			if i in last and p.distance_to(last[i]) > 0.00001:
				seen[i] = int(seen.get(i, 0)) + 1
				most[i] = maxf(float(most.get(i, 0.0)), p.distance_to(last[i]))
				longest[i] = maxf(float(longest.get(i, 0.0)), now - float(gap.get(i, now)))
				gap[i] = now
			last[i] = p
	var secs := (Time.get_ticks_usec() - t0) / 1000000.0
	print("FARMOVES frames a second %.1f" % (n / secs))
	for i in all.size():
		var f = all[i][2].figure
		print("FARMOVES %4.0f m %-5s drawn anew %.1f times a second, longest wait %.0f ms, biggest jump of a hand %.1f cm, move '%s' weight %.2f far %s" % [all[i][0], all[i][1], int(seen.get(i, 0)) / secs, float(longest.get(i, 0.0)), float(most.get(i, 0.0)) * 100.0, f.human.moves.name, f.human.moves.weight, f.human.moves.far])
	for i in 6:
		for k in 15:
			await get_tree().physics_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out.path_join("far_%d.png" % i))
	print("FARMOVES: DONE")
	get_tree().quit()
