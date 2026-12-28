extends Node
## Pictures of people on Oxgate's Main Street, to judge a new person beside today's (the same spot, camera, light and
## weather for both), and what a crowd of each costs. Solo region, in a window:
##     godot --path . --disable-vsync --audio-driver Dummy res://tools/person_look.tscn -- --solo --map=base:region --no-capture --look=stand
## --look= a comma list of: stand (side by side at 3, 10 and 30 m, front, and close, back and side), walk (both walking past),
## sit (both on a bench), fall (both knocked over), cut (a pistol held, then a forearm and a shin cut off),
## turn (the head turned each way, for gaps at the neck),
## crowd (60 of each: triangles, surfaces, draw calls, frame time).
## --look-old=20 the street design today's person wears; --look-new=base:town_woman the new person's kind; --look-out= the folder.
## Pictures go to .test/looks/person/. Ends PERSON_LOOK: DONE, with a line of numbers for each crowd.
const Weather := preload("res://core/weather.gd")
const Figure := preload("res://core/figure.gd")
const AT := Vector3(-7480.0, 0.0, 7959.7)          # the south pavement of Main Street, block 10: in the sun in the afternoon
var main: Node
var cam := Camera3D.new()
var out := "res://.test/looks/person"
var old_style := 20
var new_kind := "base:town_woman"
var spot := AT
var face := Vector3.LEFT                             # the way they face: west along the pavement


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("PERSON_LOOK: a window is needed")
		get_tree().quit(2)
		return
	Net.no_capture = true
	call_deferred("run")


func arg(name: String, fallback: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % name):
			return a.split("=", true, 1)[1]
	return fallback


func frames(n: int) -> void:
	for i in n:
		await RenderingServer.frame_post_draw


func shot(name: String, wait := 4) -> void:
	await frames(wait)
	var saved := get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(out.path_join(name + ".png")))
	if saved != OK:
		push_error("Failed to save " + name)
	print("PERSON_LOOK picture ", name)


## A pick whose street body is `style`, on the first of its builds, with the standard bust and seat.
func pick_for(style: int) -> int:
	var conf: Dictionary = Mods.data("figures").get("base:person", {}).get("human_rig", {})
	var count := int(conf.get("count", 23))
	var builds: Array = conf.get("builds", {}).get("%02d" % style, [])
	var cut := int(float(conf.get("curves", {}).get("vixen", {}).get("share", 0.0)) * 1000.0)
	for p in 400000:
		if 1 + Figure.number_for(p, "street body") % count != style:
			continue
		if not builds.is_empty() and Figure.number_for(p, "street build") % builds.size() != 0:
			continue
		if Figure.number_for(p, "vixen") % 1000 < cut or Figure.number_for(p, "bust") % 3 != 1 or Figure.number_for(p, "seat") % 3 != 1:
			continue
		if absf(_size(p) - 1.0) > 0.012:
			continue
		return p
	return 0


## How tall a pedestrian of this pick is, against the model (core/npc.gd).
func _size(p: int) -> float:
	var span: Array = Mods.defs.get("base:pedestrian", {}).get("build", {}).get("height", [1.0, 1.0])
	return lerpf(float(span[0]), float(span[1]), float(Figure.number_for(p, "tall") % 1000) / 999.0)


func person(kind: String, at: Vector3, pick: int, to := Vector3.ZERO) -> Node:
	var origin := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
	var way := to if to != Vector3.ZERO else face * 0.4
	var w: Node = main.spawn_entity({"id": kind, "xform": Transform3D(Basis(), origin), "path": [origin, origin + way],
		"pick": pick, "nerve": 1.0, "temper": 0.0, "fighter": false, "armed": false, "transient": true})
	return w


func look(from: Vector3, at: Vector3, fov := 50.0) -> void:
	cam.fov = fov
	cam.look_at_from_position(from, at)


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	out = arg("look-out", out)
	old_style = int(arg("look-old", str(old_style)))
	new_kind = arg("look-new", new_kind)
	if not Mods.defs.has(new_kind):
		new_kind = ""                                    # (not made yet: today's person alone)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number(arg("look-weather", "clear")))
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", float(arg("look-hour", "16.0")))
	get_window().mode = Window.MODE_WINDOWED
	await frames(2)
	get_window().size = Vector2i(1920, 1080)
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	var me: Node3D = main.local_player()
	main.add_child(cam)
	cam.current = true
	var a := arg("look-at", "")
	if a != "":
		spot = Vector3(float(a.get_slice(",", 0)), 0, float(a.get_slice(",", 1)))
	me.global_position = main.ground(spot + Vector3(0, 0, -1.5)) + Vector3.UP * 0.5
	me.visible = false
	face = {"n": Vector3.FORWARD, "s": Vector3.BACK, "e": Vector3.RIGHT, "w": Vector3.LEFT}[arg("look-face", "w")]
	look(spot + Vector3(0, 30, 12), spot)
	var cell := Vector2i(roundi(spot.x / 100.0), roundi(spot.z / 100.0))
	var t := 0.0
	while t < 80.0 and not main.city.is_loaded(cell):
		await get_tree().create_timer(0.5).timeout
		t += 0.5
	await get_tree().create_timer(4.0).timeout
	me.global_position = main.ground(spot + Vector3(40, 0, -1.0)) + Vector3.UP * 0.5      # out of the picture
	me.set_physics_process(false)
	spot.y = main.city.stand_on(spot)
	print("PERSON_LOOK at ", spot, " after ", t, " s")
	for what in arg("look", "stand").split(",", false):
		match what:
			"where":
				for h in [[60.0, 40.0], [12.0, 14.0]]:
					look(spot + Vector3(0, h[0], 0) + face * h[1], spot)
					await shot("where_%d" % int(h[0]))
			"stand":
				await stand()
			"walk":
				await walk()
			"sit":
				await sit()
			"fall":
				await fall()
			"crowd":
				await crowd()
			"cut":
				await cut()
			"turn":
				await turn()
	print("PERSON_LOOK: DONE")
	main.quit_quietly()


## The pair, standing: today's on the camera's left, the new one on its right.
func pair(gap := 0.9, walk_to := Vector3.ZERO) -> Array:
	var side := face.cross(Vector3.UP).normalized()       # the camera's left, looking at their faces
	var people := [person("base:pedestrian", spot + side * gap * 0.5, pick_for(old_style), walk_to)]
	if new_kind != "":
		people.append(person(new_kind, spot - side * gap * 0.5, 1, walk_to))
	return people


func stop(people: Array, settle := 50) -> void:
	await frames(settle)
	for w in people:
		w.process_mode = Node.PROCESS_MODE_DISABLED


func stand() -> void:
	var people := pair()
	for w in people:
		w.rotation.y = atan2(face.x, face.z)
	await frames(40)                                    # onto their feet
	for w in people:
		w.set_physics_process(false)                    # standing still, breathing
		w.freeze = true
	await frames(30)
	var mid := spot + Vector3.UP * 0.95
	for d in [3.0]:
		look(mid + face * d + Vector3.UP * 0.65, mid + Vector3.UP * (0.0 if d > 4.0 else 0.0), 50.0)
		await shot("stand_%02dm" % int(d))
	var side := face.cross(Vector3.UP).normalized()
	look(mid + face * 2.0 + Vector3.UP * 0.55, mid + Vector3.UP * 0.5, 30.0)
	await shot("stand_close")
	var who := ["old", "new"]
	for i in people.size():
		var head := head_of(people[i])
		look(head + face * 0.95 + side * 0.25 + Vector3.UP * 0.02, head + Vector3.UP * 0.04, 34.0)
		await shot("stand_face_" + who[i])
	look(mid - face * 3.0 + Vector3.UP * 0.65, mid, 50.0)
	await shot("stand_back_03m")
	for w in people:
		w.rotation.y += PI * 0.5
	await frames(20)
	look(mid + face * 3.0 + Vector3.UP * 0.65, mid, 50.0)
	await shot("stand_side_03m")
	for w in people:
		w.rotation.y -= PI * 0.75
	await frames(20)
	await shot("stand_quarter_03m")
	look(mid + face * 2.0 + Vector3.UP * 0.2, mid + Vector3.UP * -0.1, 30.0)
	await shot("stand_hands")
	for w in people:
		w.queue_free()
	await frames(3)


## Both walking along the pavement towards the camera, pictured as they pass 30, 10 and 3 m, then from the side.
func walk() -> void:
	var from := spot
	spot = from - face * 3.0
	var people := pair(0.9, face * 60.0)
	spot = from
	var eye := from + face * 33.0
	for d in [30.0, 10.0, 3.0]:
		var t := 0.0
		while t < 40.0:
			var mid := middle(people)
			look(Vector3(eye.x, mid.y + 0.75, eye.z), mid + Vector3.UP * 0.1, 50.0)
			if Vector2(mid.x - eye.x, mid.z - eye.z).length() <= d:
				break
			await get_tree().process_frame
			t += get_process_delta_time()
		await shot("walk_%02dm" % int(d), 1)
	var side := face.cross(Vector3.UP).normalized()
	for i in 3:                                          # from the road side, ahead of them, so neither hides the other
		var mid := middle(people)
		look(mid + side * 2.6 + face * 2.4 + Vector3.UP * 0.4, mid + Vector3.UP * 0.05, 50.0)
		await shot("walk_quarter_%d" % i, 1)
		await frames(8)
	for i in 2:
		var mid := middle(people)
		look(mid - face * 3.0 + Vector3.UP * 0.65, mid, 50.0)
		await shot("walk_back_%d" % i, 1)
		await frames(11)
	for w in people:
		w.queue_free()
	await frames(3)


## Where a person's head is, from their own rig.
func head_of(w: Node3D) -> Vector3:
	var rig = w.figure.human
	return rig.global_transform * rig.get_bone_pose(4).origin if rig != null else w.global_position + Vector3.UP * 0.7


func middle(people: Array) -> Vector3:
	var m := Vector3.ZERO
	for w in people:
		m += w.global_position / people.size()
	return m


## Both on the nearest bench with two seats.
func sit() -> void:
	var finder := preload("res://tools/sit_people.gd").new()
	finder.main = main
	var a := str(finder._thing_near(spot, "base:bench", 2, 2)[0])
	finder.free()
	if a == "":
		print("PERSON_LOOK sit: no bench with two seats near ", spot)
		return
	var places := [main.seats.place(a), main.seats.place(a.left(-1) + "1")]
	var front: Vector3 = -(places[0] as Transform3D).basis.z.normalized()
	var mid: Vector3 = (places[0] as Transform3D).origin.lerp((places[1] as Transform3D).origin, 0.5)
	# today's person on the camera's left again
	if ((places[0] as Transform3D).origin - mid).dot(front.cross(Vector3.UP)) < 0.0:
		places.reverse()
	look(mid + front * 6.0 + Vector3.UP * 2.0, mid)
	main.local_player().global_position = main.ground(mid + front * 2.0 - front.cross(Vector3.UP) * 30.0) + Vector3.UP * 0.5
	await get_tree().create_timer(1.5).timeout
	var kinds := ["base:pedestrian", new_kind]
	var people := []
	for i in 2:                                          # one at a time: two arriving together push each other off their marks
		if kinds[i] == "":
			continue
		var w := person(kinds[i], (places[i] as Transform3D).origin + front * 0.62, pick_for(old_style) if i == 0 else 1)
		w.rotation.y = atan2(front.x, front.z)
		people.append(w)
		await frames(30)
		w.seat = a if places[i] == main.seats.place(a) else a.left(-1) + "1"
		var took: bool = w._sit_step(0.01) and w.sitting
		await frames(60)
		print("PERSON_LOOK sit ", ["old", "new"][i], " on ", w.seat, ": ", took, ", sitting now ", w.sitting)
	await frames(90)
	mid += Vector3.UP * 0.45
	for d in [3.0]:                          # higher the further off, and round to the first clear line of sight
		var eye: Vector3 = mid + front * d + Vector3.UP * (0.75 + 0.14 * (d - 3.0))
		for turn in [0.0, 20.0, -20.0, 40.0, -40.0, 60.0, -60.0]:
			eye = mid + front.rotated(Vector3.UP, deg_to_rad(turn)) * d + Vector3.UP * (0.75 + 0.14 * (d - 3.0))
			var hit: Dictionary = cam.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(eye, mid))
			if hit.is_empty() or (hit.position as Vector3).distance_to(mid) < 1.5:
				break
		look(eye, mid, 50.0)
		await shot("sit_%02dm" % int(d))
	look(mid + front * 2.3 + front.cross(Vector3.UP) * 1.9 + Vector3.UP * 0.5, mid, 50.0)
	await shot("sit_quarter")
	look(mid - front.cross(Vector3.UP) * 2.8 + front * 0.3 + Vector3.UP * 0.3, mid, 50.0)
	await shot("sit_side")
	for w in people:
		w.queue_free()
	await frames(3)


## Both thrown over backwards with today's fall, pictured in the air, on the ground, and getting up.
func fall() -> void:
	var people := pair(1.5)
	for w in people:
		w.rotation.y = atan2(face.x, face.z)
	await frames(50)
	var mid := spot + Vector3.UP * 0.5
	look(mid + face * 3.4 + Vector3.UP * 1.0, mid - face * 0.6, 50.0)
	for w in people:
		w.thrown(w.global_position + face, -face * 3.2 + Vector3.UP * 1.5, 7.0, 0.0)
	for i in 4:
		await frames(9)
		await shot("fall_air_%d" % i, 1)
	await get_tree().create_timer(2.2).timeout
	mid = middle(people)
	for d in [3.0]:
		look(mid + face * d + Vector3.UP * (1.3 if d < 4.0 else 1.6), mid, 50.0)
		await shot("fall_down_%02dm" % int(d))
	look(mid + Vector3.UP * 3.6 + face * 0.6, mid, 50.0)
	await shot("fall_down_above")
	look(mid + face * 3.4 + Vector3.UP * 1.0, mid, 50.0)
	var t := 0.0
	var n := 0
	while t < 9.0 and n < 5:
		await get_tree().create_timer(0.45).timeout
		t += 0.45
		if people.any(func(w): return w.knocked <= 0.0):
			mid = middle(people)
			look(mid + face * 3.4 + Vector3.UP * 1.0, mid, 50.0)
			await shot("fall_rise_%d" % n, 1)
			n += 1
	for w in people:
		w.queue_free()
	await frames(3)


## Both standing with the head turned left, right, up and down, seen from in front and from behind: where a gap
## opens between hair, neck and collar if there is one. The rig is stopped and the two bones are set by hand.
func turn() -> void:
	var people := pair(1.2)
	for w in people:
		w.rotation.y = atan2(face.x, face.z)
	await frames(40)
	var rest := []
	for w in people:
		w.set_physics_process(false)
		w.set_process(false)
		w.freeze = true
		w.figure.set_process(false)
		w.figure.set_physics_process(false)
		w.figure.human.set_process(false)
		rest.append([w.figure.human.get_bone_pose(3), w.figure.human.get_bone_pose(4)])
	var side := face.cross(Vector3.UP).normalized()
	var turns := {"left": Basis(Vector3.UP, 1.0), "right": Basis(Vector3.UP, -1.0), "up": Basis(Vector3.RIGHT, -0.45), "down": Basis(Vector3.RIGHT, 0.55)}
	for key in turns:
		for i in people.size():
			var rig = people[i].figure.human
			var neck: Transform3D = rest[i][0]
			var head: Transform3D = rest[i][1]
			var half: Basis = Basis.IDENTITY.slerp(turns[key], 0.5)
			rig.set_bone_pose(3, Transform3D(neck.basis * half, neck.origin))
			rig.set_bone_pose(4, Transform3D(head.basis * turns[key], neck.origin + neck.basis * half * neck.basis.inverse() * (head.origin - neck.origin)))
		await frames(3)
		var who: Node3D = people[people.size() - 1]
		var head_at := head_of(who)
		look(head_at + face * 1.0 + side * 0.45 - Vector3.UP * 0.02, head_at - Vector3.UP * 0.07, 34.0)
		await shot("turn_%s_front" % key, 2)
		look(head_at - face * 1.0 + side * 0.45 + Vector3.UP * 0.05, head_at - Vector3.UP * 0.07, 34.0)
		await shot("turn_%s_back" % key, 2)
		look(head_at - side * 1.1 - Vector3.UP * 0.02, head_at - Vector3.UP * 0.07, 34.0)
		await shot("turn_%s_side" % key, 2)
	for w in people:
		w.queue_free()
	await frames(3)


## Both with a pistol in the hand, then with the left forearm and the right shin cut off: the held thing and the
## severed parts are the figure's own eleven parts, so this shows hers are painted like her skin.
func cut() -> void:
	var people := pair(1.5)
	for w in people:
		w.rotation.y = atan2(face.x, face.z)
	await frames(40)
	for w in people:
		w.set_physics_process(false)
		w.freeze = true
		w.drawn = "base:pistol"
		w._show_drawn()
	await frames(20)
	var mid := spot + Vector3.UP * 0.95
	look(mid + face * 3.0 + Vector3.UP * 0.5, mid, 50.0)
	await shot("hold_03m")
	for w in people:
		w.lost = "forearm_l,shin_r"
		w._show_lost(false)
	await frames(6)
	await shot("cut_03m_at_once", 1)
	await frames(70)
	look(mid + face * 3.0 + Vector3.UP * 0.5, mid - Vector3.UP * 0.3, 50.0)
	await shot("cut_03m")
	look(mid + face * 1.8 + Vector3.UP * 0.2, mid - Vector3.UP * 0.5, 50.0)
	await shot("cut_close")
	for w in people:
		w.queue_free()
	await frames(3)


## What 60 of each cost in the street: standing near (the near model, whatever the distance: the rig only swaps
## to the far model for someone walking at full pace past its "distance"), and walking 34 m off (the far model).
## Each is measured twice, turn about, with the empty street before and after.
func crowd() -> void:
	Engine.max_fps = 0
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var kinds := [["old", "base:pedestrian", pick_for(old_style)]]
	if new_kind != "":
		kinds.append(["new", new_kind, 1])
	var side := face.cross(Vector3.UP).normalized()
	var mid := spot + side * 4.0                      # out in the road, where there is room
	for view in [["standing", 9.5, 4.2, false], ["walking", 34.0, 9.0, true]]:
		look(mid + face * view[1] + Vector3.UP * view[2], mid + Vector3.UP * 0.6, 50.0)
		var last := -1
		for i in 30:                                   # until the city has finished arriving round this camera
			await get_tree().create_timer(1.0).timeout
			var now := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
			if now == last:
				break
			last = now
		print("PERSON_LOOK crowd %s empty before: %s" % [view[0], await measure()])
		for turn in 2:
			for kind in kinds:
				var empty: Dictionary = await measure()
				var people := []
				for i in 60:
					var at := mid + side * ((i % 10) - 4.5) * 0.95 - face * (int(i / 10.0) - 2.5) * 1.1
					var w := person(kind[1], at, kind[2], -face * 80.0 if view[3] else Vector3.ZERO)
					w.rotation.y = atan2(-face.x, -face.z) if view[3] else atan2(face.x, face.z)
					people.append(w)
				await frames(50)
				if not view[3]:
					for w in people:
						w.set_physics_process(false)
						w.freeze = true
				await frames(40)
				if view[3]:
					var m0 := middle(people)
					look(m0 + face * view[1] + Vector3.UP * view[2], m0 + Vector3.UP * 0.6, 50.0)
				var m: Dictionary = await measure()
				var far := 0
				for w in people:
					far += 1 if w.figure.human.distant else 0
				var mesh: Mesh = people[0].figure.human.surface.mesh
				print("PERSON_LOOK crowd %s %s run %d: the model drawn has %d triangles, %d corners, %d surfaces (%d of 60 on the far model); with 60: %s; over the empty street just before: %+.2f ms frame, %+.2f ms renderer on the processor, %+.2f ms on the card, %+d draw calls, %+d triangles drawn, %+d objects" % [
					view[0], kind[0], turn + 1, mesh.get_faces().size() / 3, mesh.surface_get_array_len(0), mesh.get_surface_count(), far, m,
					m.frame_ms - empty.frame_ms, m.render_cpu_ms - empty.render_cpu_ms, m.render_gpu_ms - empty.render_gpu_ms, m.calls - empty.calls, m.triangles - empty.triangles, m.objects - empty.objects])
				if turn == 0:
					await shot("crowd_%s_%s" % [view[0], kind[0]])
				for w in people:
					w.queue_free()
				await frames(30)
				look(mid + face * view[1] + Vector3.UP * view[2], mid + Vector3.UP * 0.6, 50.0)
		print("PERSON_LOOK crowd %s empty after: %s" % [view[0], await measure()])
	RenderingServer.viewport_set_measure_render_time(vp, false)


## Two and a half seconds of frames: the time of one, what the renderer says it spent, and what it drew.
func measure() -> Dictionary:
	await frames(30)
	var vp := get_viewport().get_viewport_rid()
	var n := 0
	var cpu := 0.0
	var gpu := 0.0
	var began := Time.get_ticks_usec()
	while Time.get_ticks_usec() - began < 2500000:
		await RenderingServer.frame_post_draw
		n += 1
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu()
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
	var took := (Time.get_ticks_usec() - began) / 1000.0
	return {"frame_ms": snappedf(took / n, 0.01), "render_cpu_ms": snappedf(cpu / n, 0.01), "render_gpu_ms": snappedf(gpu / n, 0.01),
		"calls": int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)),
		"triangles": int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)),
		"objects": int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME))}
