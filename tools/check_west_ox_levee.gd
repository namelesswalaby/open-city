## Raw GLBs, in Godot axes. Layer 1 is solid-colonly, layer 2 is visible geometry.
extends Node3D

const BASE := "res://mods/base/"
const SIZES := {
	"levee_deck": Vector3(7, 2.6, 5),
	"levee_stair": Vector3(2, 3, 6),
	"levee_ramp_gate": Vector3(3.4, 1.2, 0.4),
	"yard_junk": Vector3(3, 1.4, 2),
	"porch_couch": Vector3(2, 0.9, 0.9),
	"fence_tarp": Vector3(3, 1.8, 0.3),
	"burn_barrel": Vector3(0.7, 1, 0.7),
}
const EPS := 0.006
var failures := 0


func require(ok: bool, what: String) -> void:
	if not ok:
		failures += 1
		print("WEST_OX_LEVEE: FAIL ", what)


func body(stage: Node3D, shape: Shape3D, layer: int, at := Vector3.ZERO) -> void:
	var fixed := StaticBody3D.new()
	fixed.collision_layer = layer
	fixed.position = at
	var child := CollisionShape3D.new()
	child.shape = shape
	fixed.add_child(child)
	stage.add_child(fixed)


func box(size: Vector3) -> BoxShape3D:
	var shape := BoxShape3D.new()
	shape.size = size
	return shape


func clear(shape: Shape3D, at: Vector3, layers := 3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.transform.origin = at
	q.collision_mask = layers
	return get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


func height(x: float, z: float, layer: int) -> float:
	var ray := PhysicsRayQueryParameters3D.create(Vector3(x, 4, z), Vector3(x, -0.2, z), layer)
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	return -1.0 if hit.is_empty() else float(hit.position.y)


func stairs() -> void:
	var movement: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BASE + "movement/on_foot.json"))
	var limit := float(movement.step.height)
	var walker := CapsuleShape3D.new()
	walker.height = 1.8
	walker.radius = 0.35
	for x: float in [0.0, -0.48, 0.48]:
		var last := 0.0
		for i in 128:
			var z := 3.0 - (i + 0.5) * 6.0 / 128
			var y := height(x, z, 1)
			if y - last > limit + EPS:
				require(false, "stair step too high to climb at z=%.3f (%.3f > %.3f)" % [z, y - last, limit])
				return
			# The walking plane runs through tread centers, within half a riser.
			var tread := height(x, z, 2)
			var expected := (floorf((3.0 - z) / 0.375) + 1) * 0.1875
			if y < last - EPS or absf(tread - expected) > EPS or absf(tread - y) > 0.094 + EPS:
				require(false, "stair missing or mismatched tread at z=%.3f" % z)
				return
			# Clear the next nosing under the leading edge of the capsule.
			var lift := maxf(y, height(x, maxf(-2.98, z - walker.radius), 1))
			if lift - y > limit + EPS or not clear(walker, Vector3(x, lift + 0.915, z)):
				require(false, "stair blocked at z=%.3f" % z)
				return
			last = y
		require(absf(last - 3) < EPS, "stair must reach trail height")


func traverse(stage: Node3D) -> void:
	# A capsule can catch a nosing even with every rise below the step limit.
	# Use the actual player's step and slide, without input, networking or a figure.
	body(stage, box(Vector3(4, 0.2, 3)), 1, Vector3(0, -0.1, 4.5))
	body(stage, box(Vector3(4, 0.2, 3)), 1, Vector3(0, 2.9, -4.5))
	var actor = preload("res://core/player.gd").new()
	actor.floor_max_angle = deg_to_rad(50)
	actor.floor_snap_length = 0.35
	actor.collision_mask = 1
	actor.col = CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 1.8
	actor.col.shape = capsule
	actor.col.position.y = 0.9
	actor.add_child(actor.col)
	actor.position = Vector3(0, 0.002, 4.2)
	stage.add_child(actor)
	actor.set_physics_process(false)
	actor.set_process(false)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var dt := 1.0 / Engine.physics_ticks_per_second
	for direction in [-1, 1]:
		for i in range(ceili(3.0 / dt)):
			await get_tree().physics_frame
			actor.velocity = Vector3(0, minf(0, actor.velocity.y) - 9.8 * dt, 5 * direction)
			actor._off_floor = 0.0 if actor.is_on_floor() else actor._off_floor + dt
			if actor._step_up(dt) > 0:
				actor.floor_snap_length = 0
			actor.move_and_slide()
			actor.floor_snap_length = 0.35
			if actor.position.z * direction > 4.15:
				break
		var goal := 3.0 if direction < 0 else 0.0
		if actor.position.z * direction < 4.15 or absf(actor.position.y - goal) > 0.05:
			require(false, "stair player stopped at " + str(actor.position))
			return
	print("stair player walked up and down")


func deck() -> void:
	# Trail at +Z. The gauge straddles the threshold and continues onto the floor.
	require(clear(box(Vector3(1.99, 2, 2.8)), Vector3(0, 2.52, 1.5)), "deck 2 m trail opening shut")
	for layer in [1, 2]:
		for x in [-2.8, 0.0, 2.8]:
			for z in [-2.1, 0.0, 2.1]:
				require(absf(height(x, z, layer) - 1.5) < EPS, "deck walking surface")
		for i in 33:
			var x := -3.2 + i * 0.2
			require(height(x, -2.43, layer) >= 2.5, "deck marsh rail")
			if absf(x) > 1:
				require(height(x, 2.43, layer) >= 2.5, "deck trail rail")
		for side in [-1, 1]:
			require(height(side * 1.015, 2.43, layer) >= 2.5, "deck opening too wide")
			for i in 23:
				require(height(side * 3.43, -2.2 + 0.2 * i, layer) >= 2.5, "deck side rail")


func gate() -> void:
	# Placement assumption: a 5.6 m path leaves 1.1 m around either end.
	var sedan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BASE + "vehicles/sedan.json"))
	var car := box(Vector3(sedan.body[0], sedan.body[1], sedan.body[2]))
	var cycle := box(Vector3(0.8, 1.7, 1.9))
	for side in [-1, 1]:
		require(clear(cycle, Vector3(side * 2.25, 0.9, 0)), "gate bicycle clearance")
		for i in 20:
			var x: float = side * i * (2.8 - car.size.x / 2) / 19
			require(not clear(car, Vector3(x, 0.6, 0), 1), "gate admits a sedan")


func check_solid(key: String) -> void:
	match key:
		"levee_stair": stairs()
		"levee_deck": deck()
		"levee_ramp_gate": gate()
		"burn_barrel":
			require(height(0, 0, 1) > 0.9 and height(0.3, 0.3, 1) < 0, "drum profile")
		"porch_couch":
			require(height(-0.2, -0.36, 1) > 0.8 and height(-0.2, 0.18, 1) > 0.3
					and height(-0.2, 0.18, 1) < 0.55 and height(0.8, 0.1, 1) > 0.25, "back, seat and cooler")
		"yard_junk":
			require(height(-1.1, 0.4, 1) > 0.8 and height(1.1, 0.4, 1) > 0.7
					and height(0, 0.6, 1) < 0.8 and height(0, -0.55, 1) > 1, "yard pile profile")
		"fence_tarp":
			for x in [-1.48, -0.75, 0.0, 0.75, 1.48]:
				require(not clear(box(Vector3(0.03, 1.5, 0.6)), Vector3(x, 0.87, 0), 1), "fence gap")


func warm_vents(mat: StandardMaterial3D) -> bool:
	if mat == null or not mat.emission_enabled or mat.emission_texture == null:
		return false
	var image := mat.emission_texture.get_image()
	if image == null:
		return false
	var hot := 0
	var dark := 0
	for y in image.get_height():
		for x in image.get_width():
			var color := image.get_pixel(x, y)
			if color.r > 0.45 and color.r > color.g and color.g > color.b:
				hot += 1
			if color.r < 0.05:
				dark += 1
	return hot > 30 and dark > hot


func inspect_piece(key: String, far: bool) -> void:
	var id := "west_ox_" + key + ("_far" if far else "")
	var path := BASE + "models/" + id + ".glb"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if not FileAccess.file_exists(path) or doc.append_from_file(path, state) != OK:
		require(false, "missing or unreadable " + id)
		return
	var scene := doc.generate_scene(state) as Node3D
	if not scene:
		require(false, "no scene " + id)
		return
	var stage := Node3D.new()
	add_child(stage)
	var nodes := scene.find_children("*", "MeshInstance3D", true, false)
	if scene is MeshInstance3D:
		nodes.append(scene)
	var bounds := AABB()
	var seen := 0
	var solid := 0
	var materials := state.get_materials()
	for part: MeshInstance3D in nodes:
		var xf := part.transform
		var parent := part.get_parent()
		while parent is Node3D:
			xf = parent.transform * xf
			parent = parent.get_parent()
		var mesh := part.mesh
		var points := xf * mesh.get_faces()
		var count := int(points.size() / 3.0)
		var collision := part.name == &"solid-colonly"
		if not far and count > 0:
			var shape := ConcavePolygonShape3D.new()
			shape.backface_collision = true
			shape.set_faces(points)
			body(stage, shape, 1 if collision else 2)
		if collision:
			solid += count
			continue
		if seen == 0 and count > 0:
			bounds = AABB(points[0], Vector3.ZERO)
		for p in points:
			bounds = bounds.expand(p)
		seen += count
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		require(mesh.get_surface_count() == 1 and mat != null and materials.has(mat)
				and mat.resource_name == "painted" and mat.albedo_texture != null
				and mat.albedo_texture.get_width() <= 1024 and mat.albedo_texture.get_height() <= 1024
				and (mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_TEX_UV) != 0, id + " painted sheet")
		if key == "burn_barrel":
			require(warm_vents(mat), id + " warm, masked night texture")
	var size: Vector3 = SIZES[key]
	require(bounds.size.distance_to(size) < EPS and bounds.get_center().distance_to(Vector3.UP * size.y / 2) < EPS,
			id + " bounds " + str(bounds))
	require(seen > 0 and seen <= (100 if far else 600) and materials.size() == 1
			and nodes.size() == (1 if far else 2), id + " triangles, meshes or materials")
	require(solid == 0 if far else solid > 0, id + " solid-colonly")
	print(id, " triangles=", seen, " solid=", solid, " materials=", materials.size())
	scene.free()
	if not far:
		if key == "levee_deck" and "--break=deck" in OS.get_cmdline_user_args():
			body(stage, box(Vector3(2, 1.1, 0.14)), 1, Vector3(0, 2.05, 2.43))
		if key == "levee_stair" and "--break=stair" in OS.get_cmdline_user_args():
			body(stage, box(Vector3(2, 0.8, 0.3)), 1, Vector3(0, 0.4, 2.85))
		await get_tree().physics_frame
		await get_tree().physics_frame
		var before := failures
		check_solid(key)
		if key == "levee_stair" and failures == before:
			await traverse(stage)
	stage.free()


func _ready() -> void:
	for key: String in SIZES:
		await inspect_piece(key, false)
		await inspect_piece(key, true)
	print("WEST_OX_LEVEE: PASS" if failures == 0 else "WEST_OX_LEVEE: FAIL (%d)" % failures)
	get_tree().quit(0 if failures == 0 else 1)
