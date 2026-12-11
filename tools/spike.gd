extends Node
## Check: nothing of a damaged car reaches further than the car is long (item 489: walaby saw a
## grey polygon some 15 m long shoot sideways from a damaged Borg 220 in a shootout).
##     -- --host --spike
## For each vehicle built on the Borg 220 (the county cruiser, the SPI car): every part is
## dented and crumpled, the car is shot all over, rammed into a wall, has its parts knocked
## off and is wrecked and burnt out. After each step every corner of every mesh still on the
## car is measured from the car's middle, and every corner of every loose piece from that
## piece's middle: none may be further than the car's length (its own reach when new, plus
## half a metre for a dent). Ends with SPIKE: PASS or FAIL.
## Made fault: --spike-break=dent (a dent pushes one corner 15 m out: the check must FAIL).

var main: Node
var failed := 0
var worst := 0.0
var worst_what := ""
var dir := ""
var shot: Camera3D
var shots := 0


func run(m: Node) -> void:
	main = m
	if DisplayServer.get_name() != "headless":        # with a window: pictures in .test/spike/, to look for what is drawn only
		dir = ProjectSettings.globalize_path("res://.test/spike")
		DirAccess.make_dir_recursive_absolute(dir)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	var me: Node3D = main.local_player()
	var home := me.global_position
	for body in get_tree().current_scene.find_children("*", "VehicleBody3D", true, false):
		if body.global_position.distance_to(home) < 40.0:
			body.queue_free()
	await _wait(0.3)
	for id in ["base:county_cruiser", "base:spi_car", "base:borg_220"]:
		await _one(id, main.ground(Vector3(home.x + 9, 0.6, home.z)), home)
	print("SPIKE: furthest corner past what was allowed: %.2f m (%s)" % [worst, worst_what])
	print("SPIKE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _one(id: String, at: Vector3, home: Vector3) -> void:
	var car: Node = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at), "transient": true})
	await _wait(1.5)
	var fig: Node3D = car.figure
	if dir != "":
		if shot == null:
			shot = Camera3D.new()
			shot.fov = 80.0
			add_child(shot)
		shot.make_current()
	var specs: Dictionary = fig.def["parts"]
	var reach := _reach(car, car)
	var length: float = maxf(float(car.body_size.z), reach * 2.0)
	var allow := reach + 0.5
	_say(reach > 1.0 and reach < 6.0, "%s: new, its furthest corner is %.2f m from its middle (length %.2f)" % [id, reach, length])
	if OS.get_cmdline_user_args().has("--spike-break=dent"):
		_break_one(fig)

	# Every part dented, then crumpled (the shell too, by hits at its corners).
	for part_name in specs.keys():
		var stands := float(specs[part_name].get("health", 0.0))
		if stands <= 0.0 or fig.is_glass(part_name) or not fig.parts.has(part_name):
			continue
		car.hurt(stands * 0.4, 1, {"part": part_name, "sever": false})
		car.hurt(stands * 0.3, 1, {"part": part_name, "sever": false})
	for k in 24:
		var p: Vector3 = car.global_transform * Vector3(randf_range(-1, 1) * car.body_size.x * 0.5, randf_range(0.3, 1.4), randf_range(-1, 1) * car.body_size.z * 0.5)
		car.hurt(12.0, 1, {"at": p, "sever": false})
	await _wait(0.3)
	await _check(car, allow, length, id + " dented and crumpled all over (marks '%s')" % car.marks)

	# Rammed into another car side on, at 25 m/s, twice.
	for pass_n in 2:
		var wall: Node = main.spawn_entity({"id": "base:van", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), car.global_position + car.global_basis.z * 9.0), "transient": true})
		await _wait(0.4)
		car.sleeping = false
		car.linear_velocity = car.global_basis.z * 25.0
		for f in 20:
			await _wait(0.05)
			await _check(car, allow, length, id + " ramming (%d), %.1f m/s" % [pass_n + 1, car.linear_velocity.length()])
		wall.queue_free()
		await _wait(0.5)
		car.global_transform = Transform3D(Basis(), main.ground(Vector3(home.x + 9, 0.6, home.z)))
		car.linear_velocity = Vector3.ZERO
		car.angular_velocity = Vector3.ZERO
		await _wait(0.3)

	# Shot all over, parts allowed to come off.
	for k in 120:
		var p: Vector3 = car.global_transform * Vector3(randf_range(-1, 1) * car.body_size.x * 0.55, randf_range(0.2, 1.5), randf_range(-1, 1) * car.body_size.z * 0.55)
		car.hurt(9.0, 1, {"at": p})
		if k % 10 == 0:
			await _wait(0.05)
			await _check(car, allow, length, id + " shot %d times (lost '%s')" % [k + 1, car.lost])
	# Every part that is left knocked off.
	for part_name in specs.keys():
		if fig.parts.has(part_name) and float(specs[part_name].get("health", 0.0)) > 0.0:
			car.hurt(float(specs[part_name]["health"]) + 1.0, 1, {"part": part_name})
	for f in 10:
		await _wait(0.1)
		await _check(car, allow, length, id + " stripped (lost '%s')" % car.lost)
	# Wrecked, burnt and burst.
	car.hurt(car.health + 1.0, 1, {})
	for f in 40:
		await _wait(0.25)
		await _check(car, allow, length, id + " wrecked, fire %d" % car.fire)
	car.queue_free()
	for body in get_tree().get_nodes_in_group("debris"):
		body.queue_free()
	await _wait(0.3)


## Every corner still on the car from its middle, every loose piece's from that piece's middle.
func _check(car: Node3D, allow: float, length: float, what: String) -> void:
	var r := _reach(car, car)
	if dir != "" and shots < 400:
		shot.look_at_from_position(car.global_position + Vector3(7, 5, 9), car.global_position + Vector3(0, 0.6, 0))
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join("%03d.png" % shots))
		shots += 1
	_note(r - allow, what + ", on the car")
	if r > allow:
		_say(false, "%s: a corner %.2f m from the car's middle (allowed %.2f)" % [what, r, allow])
	for body: Node3D in get_tree().get_nodes_in_group("debris"):
		if body.is_queued_for_deletion() or not body.is_inside_tree():
			continue
		var pr := _reach(body, body)
		_note(pr - length * 0.5, what + ", a loose piece")
		if pr > length * 0.5:
			_say(false, "%s: a loose piece (%s) has a corner %.2f m from its middle (the car is %.2f long)" % [what, body.name, pr, length])


func _note(over: float, what: String) -> void:
	if worst_what == "" or over > worst:
		worst = over
		worst_what = what


## The furthest corner of any mesh shown under `root`, from `from`'s middle (its origin, raised to the middle of its box).
func _reach(root: Node3D, from: Node3D) -> float:
	var middle: Vector3 = from.global_position
	if from.get("body_size") != null:
		middle = from.global_transform * Vector3(0, 0.25 + from.body_size.y * 0.5, 0)
	var far := 0.0
	for n in [root] + root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi == null or mi.mesh == null or not mi.is_visible_in_tree():
			continue
		var xf := mi.global_transform
		for i in mi.mesh.get_surface_count():
			var verts = mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			for v in verts:
				far = maxf(far, (xf * v).distance_to(middle))
	return far


## The made fault: one corner of the bonnet 15 m out to the side, as a dent gone wrong.
func _break_one(fig: Node3D) -> void:
	var mi: MeshInstance3D = fig._own_meshes(fig.parts["bonnet"])[0]
	var arrays: Array = mi.mesh.surface_get_arrays(0)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	verts[0] += Vector3(15, 0, 0)
	arrays[Mesh.ARRAY_VERTEX] = verts
	var bent := ArrayMesh.new()
	bent.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mi.mesh = bent


func _say(ok: bool, what: String) -> void:
	print("SPIKE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
