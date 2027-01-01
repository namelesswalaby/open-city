extends Node
## Rendered integration check, solo region. See the human rig notes for the command.
const Figure := preload("res://core/figure.gd")
const Weather := preload("res://core/weather.gd")
const OUT := "res://.test/554/"
## How many street designs there are (human_rig.count), as the game reads it.
var street_count: int:
	get:
		return int(Mods.data("figures").get("base:person", {}).get("human_rig", {}).get("count", 23))
var main: Node
var cam := Camera3D.new()
var failed := false
var frame := 0
var record := false

func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("A window is required for the human mesh check")
		get_tree().quit(2)
		return
	Net.no_capture = true
	call_deferred("run")

func check(ok: bool, what: String) -> bool:
	if not ok:
		print("HUMAN FAIL ", what)
		failed = true
	return ok

func frames(n: int, capture := false) -> void:
	for i in n:
		await RenderingServer.frame_post_draw
		if capture and record:
			get_viewport().get_texture().get_image().save_jpg(OUT + "frame%04d.jpg" % frame, 0.95)
			frame += 1

func snap(label: String) -> void:
	get_viewport().get_texture().get_image().save_jpg(OUT + label + ".jpg", 0.96)

func spawn(at: Vector3, pick: int, kind := "base:pedestrian") -> Node:
	var origin := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
	return main.spawn_entity({"id": kind, "xform": Transform3D(Basis(), origin),
		"path": [origin, origin + Vector3.RIGHT * 5], "pick": pick, "nerve": 0.97,
		"temper": 0.1, "fighter": false, "armed": false, "transient": true})

func ready_body(actor: Node) -> bool:
	return check(actor != null and actor.figure != null and actor.figure.human != null and
		actor.figure.human.get_bone_count() == 19 and actor.figure.human.surface.is_visible_in_tree(),
		"expected visible human with nineteen bones on " + str(actor))

func contact(actor: Node, seat: Transform3D) -> void:
	var rig = actor.figure.human
	var hip: Vector3 = rig.to_global(rig.get_bone_pose(0).origin)
	var gap := hip - seat.origin
	var feet := []
	for side in ["_l", "_r"]:
		var foot: Vector3 = rig.to_global(rig.pos("shoe" + side) - Vector3.UP * 0.08)
		feet.append(foot.y - seat.origin.y)
		check(absf(foot.y - seat.origin.y + 0.45) < 0.08, "sole on pavement " + str(foot))
		check((seat.origin - foot).dot(seat.basis.z) > 0.26, "feet ahead of seat")
	print("HUMAN sitting=", rig.sitting, " hip relative to seat=", gap, " soles=", feet, " style=", rig.style)
	check(is_equal_approx(rig.sitting, 1.0) and not rig.distant, "full seated rig")
	check(Vector2(gap.x, gap.z).length() < 0.06 and absf(gap.y - 0.1) < 0.035, "pelvis on bench")

func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	record = "--record-rig" in OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	var me: Node = main.local_player()
	me.first_person = false
	var finder := preload("res://tools/sit_people.gd").new()
	finder.main = main
	var a := str(finder._thing_near(me.global_position, "base:bench", 2, 3)[0])
	finder.free()
	if not check(a != "", "bench near player"):
		get_tree().quit(1)
		return
	var b := a.left(-1) + "1"
	var one: Transform3D = main.seats.place(a)
	var two: Transform3D = main.seats.place(b)
	var front := -one.basis.z.normalized()
	var side := one.basis.x.normalized()
	var focus := one.origin.lerp(two.origin, 0.5) + Vector3.UP * 0.45
	me.global_position = one.origin + front * 0.66
	me.global_position.y = main.city.stand_on(me.global_position) + 0.05
	main.add_child(cam)
	Engine.max_fps = 60
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	get_window().mode = Window.MODE_WINDOWED
	await frames(3)
	get_window().size = Vector2i(1920, 1080)
	get_window().unresizable = true
	cam.fov = 51.0
	cam.current = true
	cam.look_at_from_position(focus + front * 2.78 + side * 0.95 + Vector3.UP * 0.32, focus)
	main.city.refresh()
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	for i in 175:
		await get_tree().physics_frame
	var person := spawn(two.origin + front * 0.62, 1200000001)
	person.rotation.y = atan2(front.x, front.z)
	me.rotation.y = person.rotation.y + PI
	person.set_physics_process(false)
	person.freeze = true
	await frames(8)
	if not ready_body(me) or not ready_body(person):
		get_tree().quit(1)
		return
	print("HUMAN bench ", a, " feet ", me.global_position, " ", person.global_position, " facing ", front)
	await frames(15, true)
	snap("before")
	check(me.sit(a), "player can sit")
	person.freeze = false
	person.seat = b
	check(person._sit_step(0.01) and person.sitting, "pedestrian takes seat")
	person.set_physics_process(true)
	await frames(5, true)
	snap("mid")
	if record:
		for actor in [me, person]:
			check(actor.figure.human.sitting > 0 and actor.figure.human.sitting < 1, "smooth entry")
	await frames(35, true)
	snap("seated")
	contact(me, one)
	contact(person, two)
	check(str(main.seats.taken.get(b)) == str(person.name) and me.seat == a, "seat owners")
	for i in 45:
		cam.look_at_from_position(focus + front * 2.78 + side * lerpf(0.95, -1.5, smoothstep(0, 44, i)) + Vector3.UP * 0.32, focus)
		await frames(1, true)
	snap("side")
	me.unseat()
	person.stand_up("test")
	await frames(5, true)
	snap("rise")
	if record:
		for actor in [me, person]:
			var rig = actor.figure.human
			check(rig.sitting > 0 and rig.sitting < 1, "smooth exit")
			for side_name in ["_l", "_r"]:
				var knee: Vector3 = rig.to_global(rig.pos("shin" + side_name))
				check((knee - one.origin).dot(front) > 0.25, "knees clear of the bench")
	await frames(30, true)
	snap("after")
	for actor in [me, person]:
		check(actor.figure.human.sitting == 0 and actor.seat == "", "released and standing")
		print("HUMAN standing ", actor.figure.human.sitting, " ", actor.seat)
	person.queue_free()
	me.visible = false
	me.global_position = focus + front * 5
	await frames(5)
	await proportions(a, front, side)
	await crowd(me)
	print("HUMAN_RIG: ", "FAIL" if failed else "PASS")
	get_tree().quit(1 if failed else 0)

# Pick the ends of the ordinary height range without changing the actor's scale.
func proportions(a: String, front: Vector3, side: Vector3) -> void:
	var group := []
	var spots := []
	var labels := [9, 6, 22]
	for i in 3:
		var seat := a.left(-1) + str(i)
		var xf = main.seats.place(seat)
		if not check(xf != null, "bench seat " + str(i)):
			return
		var index := 0
		for n in range(1000, 90000):
			if 1 + Figure.number_for(n, "street body") % street_count != labels[i]:
				continue
			var tall := Figure.number_for(n, "tall") % 1000
			var wide := Figure.number_for(n, "wide") % 1000
			if (i == 0 and tall < 35 and wide > 500) or (i == 1 and tall > 965 and wide < 300) or (i == 2 and wide > 970):
				index = n
				break
		var p := spawn(xf.origin + front * 0.62, index)
		p.rotation.y = atan2(front.x, front.z)
		p.set_physics_process(false)
		p.freeze = true
		if ready_body(p):
			check(p.figure.human.style == labels[i], "body selection")
		group.append(p)
		spots.append(xf)
	var focus: Vector3 = spots[1].origin + Vector3.UP * 0.53
	cam.look_at_from_position(focus + front * 3.05 + side * 0.37, focus)
	await frames(16, true)
	snap("builds")
	for i in 3:
		var p = group[i]
		p.freeze = false
		p.seat = a.left(-1) + str(i)
		check(p._sit_step(0.01) and p.sitting, "build takes seat")
		p.set_physics_process(true)
		await frames(9, true)
	await frames(28, true)
	snap("fits")
	var left = group[0].figure.human
	var span: float = left.pos("upper_l").distance_to(left.pos("upper_r"))
	check(span > 0.25 and span < 0.30 and left.design.hips > 1.2, "shoulder fit and full hips on style 09")
	print("HUMAN style 09 shoulder centres=", span, " hip factor=", left.design.hips)
	for i in 3:
		contact(group[i], spots[i])
	for i in 33:
		cam.look_at_from_position(focus + front * 3.05 + side * lerpf(0.37, 2.6, smoothstep(0,32,i)), focus)
		await frames(1, true)
	snap("fits_side")
	for actor in group:
		actor.stand_up("test")
	await frames(14, true)
	for actor in group:
		actor.queue_free()

# Look for a complete band of triangles spanning the neck and head.
# A distance mesh with two separate caps can look fine until the chin lifts.
func check_neck(rig, mesh: ArrayMesh) -> void:
	var neck: int = rig.find_bone("neck")
	var head: int = rig.find_bone("head")
	var data := mesh.surface_get_arrays(0)
	var vertices: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var bones: PackedInt32Array = data[Mesh.ARRAY_BONES]
	var edges := {}
	for i in range(0, vertices.size(), 3):
		if bones[i*4] != neck and bones[i*4] != head:
			continue
		var high := []
		var low := []
		for j in range(i, i+3):
			if bones[j*4] == head:
				high.append(vertices[j])
			elif bones[j*4] == neck:
				low.append(vertices[j])
		if high.size() == 2 and low.size() == 1:
			for p in high:
				edges[p] = edges.get(p, 0) + 1
				check(p.y > 0.045 and low[0].y < 0.03, "join reaches skull and collar")
	check(edges.size() >= 6 and edges.values().all(func(n): return n == 2),
		"continuous neck ring for style " + str(rig.style))

func crowd(me: Node) -> void:
	var origin: Vector3 = main.ground(Vector3(-213, 0, -550))
	me.global_position = origin + Vector3.RIGHT * 12
	me.visible = false
	cam.look_at_from_position(origin + Vector3(7.9, 2.4, 0), origin + Vector3.UP)
	main.city.refresh()
	for i in 90:
		await get_tree().physics_frame
	var people := []
	var found := {}
	for pick in range(1001, 2000):
		var id := 1 + Figure.number_for(pick, "street body") % street_count
		if found.has(id):
			continue
		found[id] = true
		var offset := Vector3(-1.95 * float((id - 1) / 8), 0, ((id - 1) % 8 - 3.5) * 1.19)
		var p := spawn(origin + offset, pick)
		p.set_physics_process(false)
		p.freeze = true
		p.rotation.y = PI / 2.0
		p.global_position.y = main.city.stand_on(p.global_position) + p._half
		people.append(p)
		if ready_body(p):
			check(p.figure.human.style == id, "stable look " + str(id))
			var design: Dictionary = p.figure.human.design
			if p.figure.painted.is_empty():      # (a painted person's neck and head are one skin: tools/painted_people.gd)
				check_neck(p.figure.human, design.near)
				check_neck(p.figure.human, design.far)
			check(design.far.surface_get_array_len(0) < design.near.surface_get_array_len(0), "fewer distant vertices")
		if people.size() == 23:
			break
	check(people.size() == 23, "all street designs")
	await frames(24)
	snap("lineup")
	if "--rig-break=detail" in OS.get_cmdline_user_args():
		people[0].figure.human.cutoff = 10000
	for metres in [19.0, 10.0]:
		var far: bool = metres > 15.0
		for i in 90:
			for p in people:
				p.global_position.x += 0.036
			cam.look_at_from_position(origin + Vector3(metres + 0.036 * (i+1), 2.5, 0), origin + Vector3(0.036 * (i+1), 0.9, 0))
			await frames(1, not far)
		var count := 0
		for p in people:
			var rig = p.figure.human
			if rig.distant:
				count += 1
			check(rig.distant == far and rig.surface.mesh == (rig.design.far if far else rig.design.near), "correct walking mesh at " + str(metres))
		print("HUMAN actors=", people.size(), " reduced=", count, " size=", get_viewport().get_texture().get_size())
		snap("far" if far else "near")
		if far:
			# Exercise a cached stride through the actual solver on every design.
			for p in people:
				p._limp.start()
			await frames(5)
			for p in people:
				var rig = p.figure.human
				check(ready_body(p) and not rig.distant and rig.surface.mesh == rig.design.near and p._limp.bodies.size() == 9, "distant handoff " + str(rig.style))
				p._limp.stop(0.01)
			for i in 4:
				await get_tree().physics_frame
			for p in people:
				check(not p.figure.limp and p._limp.bodies.is_empty(), "released distant rig")
			print("HUMAN distant handoffs=", people.size())
	if "--rig-cost" in OS.get_cmdline_user_args():
		await compare(people, origin, false)
	if "--rig-blocks" in OS.get_cmdline_user_args():
		await compare(people, origin, true)
	for p in people:
		p.queue_free()
	await frames(4)
	var officer := spawn(origin, 1200000011, "base:officer")
	var robot := spawn(origin + Vector3.RIGHT, 1200000012, "base:android_officer")
	if ready_body(officer):
		check(officer.figure.human.wardrobe, "officer retains uniform")
	check(robot.figure and robot.figure.human == null, "android keeps its own model")
	officer.queue_free()
	robot.queue_free()
	await falls(me, origin)
	await cabin_test(me, origin)

func check_limp(p: Node) -> void:
	if not ready_body(p):
		return
	var rig = p.figure.human
	check(p.figure.limp and p._limp.active and p._limp.bodies.size() == 9, "nine active joints")
	check(not rig.pose_only and not rig.distant and rig.surface.mesh == rig.design.near, "full skin during fall")
	for key in rig.original:
		check(key.layers == 0, "no double body")
	for i in 19:
		var xf: Transform3D = rig.get_bone_pose(i)
		check(xf.is_finite() and absf(xf.basis.determinant() - 1.0) < 0.001, "rigid bone " + str(i))
	for side in ["_l", "_r"]:
		for pair in [["upper_arm", "upper"], ["forearm", "fore"], ["thigh", "thigh"], ["shin", "shin"]]:
			var from_solver: Basis = rig.part_transform(p.figure, pair[0] + side).basis.orthonormalized()
			var drawn: Basis = rig.get_bone_pose(rig.find_bone(pair[1] + side)).basis
			check(drawn.is_equal_approx(from_solver), "solver rotation " + str(pair))
		check(is_equal_approx(rig.pos("fore" + side).distance_to(rig.pos("hand" + side)), 0.26), "wrist follows elbow")
		check(is_equal_approx(rig.pos("shin" + side).distance_to(rig.pos("shoe" + side)), 0.41 * rig.leg), "shoe follows knee")
	print("HUMAN fall style=", rig.style, " bodies=", p._limp.bodies.size(), " hinges=", p._limp.hinge_angles())

func falls(me: Node, at: Vector3) -> void:
	var group := []
	for id in [9, 6, 22]:
		for pick in range(1001, 2000):
			if 1 + Figure.number_for(pick, "street body") % street_count == id:
				var p := spawn(at + Vector3(0, 0, (group.size() - 1) * 2.15), pick)
				p.rotation.y = PI / 2
				p.set_physics_process(false)
				p.freeze = true
				p.global_position.y = main.city.stand_on(p.global_position) + p._half
				group.append(p)
				break
	cam.look_at_from_position(at + Vector3(4.2, 2.65, 0.23), at + Vector3.UP * 0.65)
	await frames(15, true)
	for p in group:
		p.freeze = false
		p.set_physics_process(true)
		p.knocked = 2.2
		p._upright(false)
		p.sleeping = false
		p.angular_velocity = Vector3(0.28, 0.11, 3.5 if p == group[1] else -3.5)
	await frames(14, true)
	snap("fall")
	await frames(28, true)
	snap("down")
	if "--rig-break=limp" in OS.get_cmdline_user_args():
		group[0].figure.human.show_original(true)
	for p in group:
		check_limp(p)
	if record:
		var previous := []
		var seen := {}
		var worst := 0.0
		for step in 58:
			await frames(1, true)
			for i in group.size():
				var rig = group[i].figure.human
				var head: Vector3 = rig.to_global(rig.get_bone_pose(4).origin)
				if step == 0:
					previous.append(head)
				worst = maxf(worst, head.distance_to(previous[i]))
				previous[i] = head
				if not rig.rise_from.is_empty():
					seen[i] = true
					if i == 1 and rig.rise_time > 0.28 and rig.rise_time < 0.32:
						snap("getting_up")
		check(seen.size() == 3 and worst < 0.43, "continuous return from floor")
		print("HUMAN rising=", seen.size(), " largest head step=", worst)
	for i in 180:
		if group.all(func(p): return not p.figure.limp):
			break
		await get_tree().physics_frame
	if not record:
		for i in 24:
			await get_tree().physics_frame
	await frames(4, true)
	snap("recovered")
	for p in group:
		check(not p.figure.limp and p._limp.bodies.is_empty() and ready_body(p) and p.figure.human.rise_from.is_empty(), "pedestrian recovers")
		p.queue_free()
	me.visible = true
	me._limp.start()
	for i in 12:
		await get_tree().physics_frame
	await frames(2)
	check_limp(me)
	me._limp.stop(0.1)
	for i in 12:
		await get_tree().physics_frame
	await frames(2)
	check(not me.figure.limp and me._limp.bodies.is_empty() and ready_body(me), "player recovers")
	me.visible = false

func cabin_test(me: Node, at: Vector3) -> void:
	var spot := Vector3(at.x, main.city.stand_on(at) + 0.03, at.z)
	var car: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.IDENTITY, spot), "transient": true})
	car.freeze = true
	car.set_physics_process(false)
	car.driver_id = me.peer_id
	cam.look_at_from_position(spot + Vector3(0.7, 1.58, 2.02), spot + Vector3(0, 1.23, 0.12))
	await frames(5)
	if check(car._cabin != null, "driver has a cabin rig"):
		var start: Vector3 = car._cabin.pos("hand_l")
		car.steering = car.max_steer * 0.7
		await frames(4)
		var moved := start.distance_to(car._cabin.pos("hand_l"))
		check(moved > 0.05, "wrist follows steering wheel")
		snap("driver")
		me.first_person = true
		await frames(3)
		check(car._cabin.surface.get_instance_shader_parameter("hide_head") == true, "first person hides driver's head")
		me.first_person = false
		car.driver_id = 0
		car.riders[0] = me.peer_id
		await frames(4)
		check(car._rider_shown[0] != null and car._rider_shown[0].has_node("CabinRig"), "passenger has a cabin rig")
		snap("rider")
		print("HUMAN steering wrist travel=", moved)
	car.queue_free()

# Identical camera and positions with rendering detail forced up or automatic.
func compare(people: Array, origin: Vector3, blocks: bool) -> void:
	Engine.max_fps = 0
	var rigs := []
	var initial := []
	for p in people:
		initial.append(p.global_position)
		rigs.append(p.figure.human)
	cam.look_at_from_position(origin + Vector3(49 if blocks else 24, 3.0 if blocks else 2.5, 0), origin + Vector3(6, 0.95, 0))
	await frames(50)
	for auto_detail in [false, true, true, false, true, false, false, true]:
		for j in people.size():
			var use_old: bool = blocks and not auto_detail
			rigs[j].show_original(use_old)
			people[j].figure.human = null if use_old else rigs[j]
			rigs[j].cutoff = 15.0 if auto_detail else 10000.0
		var calls := 0
		var start := 0
		var total := 0
		for i in 160:
			if i == 40:
				start = Time.get_ticks_usec()
			for j in people.size():
				people[j].global_position = initial[j] + Vector3.RIGHT * (i * 0.028 - 3.0)
			await frames(1)
			if i >= 40:
				calls += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
				for p in people:
					if p.figure.human != null and p.figure.human.distant:
						total += 1
		print("HUMAN cost blocks=", blocks, " auto=", auto_detail, " calls=", calls / 120.0, " sampled=120 reduced=", total / 120.0, " fps=", 120000000.0 / (Time.get_ticks_usec() - start))
		check(total == (120 * people.size() if auto_detail else 0), "matched camera detail")
		if blocks:
			snap("distant" if auto_detail else "blocks")
