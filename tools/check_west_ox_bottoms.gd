## Measure raw standalone GLBs. Run with -- --break=stair or -- --break=door.
extends Node3D

const ROOT := "res://mods/base/"
const PREFIX := "west_ox_bottoms_"
# In Godot order, width, height, depth. The street is toward +Z.
const SIZE := {
	"house": Vector3(8, 6.2, 10),
	"house_shut": Vector3(8, 6.2, 10),
	"pump": Vector3(0.8, 1.4, 0.8),
	"propane": Vector3(2.8, 1.4, 1.1),
	"culvert": Vector3(4, 1.2, 2),
	"stand": Vector3(3, 2.4, 1.8),
}
const ENTRY := Vector3(-1.5, 1.76, 0.9)
const EPS := 0.008
var failures := 0


func demand(ok: bool, what: String) -> void:
	if not ok:
		failures += 1
		print("WEST_OX_BOTTOMS fault: ", what)


func data(path: String) -> Dictionary:
	var parser := JSON.new()
	if FileAccess.file_exists(path) and parser.parse(FileAccess.get_file_as_string(path)) == OK and parser.data is Dictionary:
		return parser.data
	demand(false, "missing or invalid " + path)
	return {}


func obstacle(parent: Node3D, shape: Shape3D, layer: int, at := Vector3.ZERO) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = layer
	body.position = at
	var child := CollisionShape3D.new()
	child.shape = shape
	body.add_child(child)
	parent.add_child(body)


func clear(shape: Shape3D, at: Vector3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.transform = Transform3D(Basis.IDENTITY, at)
	q.collision_mask = 3  # both the authored solid and the visible triangles
	return get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


func height_at(x: float, z: float, top: float, layer: int) -> float:
	var ray := PhysicsRayQueryParameters3D.create(Vector3(x, top, z), Vector3(x, -0.25, z), layer)
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	return -1.0 if hit.is_empty() else float(hit.position.y)


func block(stage: Node3D, at: Vector3, size: Vector3) -> void:
	var plug := BoxShape3D.new()
	plug.size = size
	obstacle(stage, plug, 1, at)


func test_entry(step: float) -> void:
	var gauge := BoxShape3D.new()
	gauge.size = Vector3(1.0, 2.0, 0.32)
	if not clear(gauge, ENTRY + Vector3(0, 1.01, -0.08)):
		demand(false, "door: blocked 1.0 x 2.0 m opening")
		return
	var walker := CapsuleShape3D.new()
	walker.radius = 0.35
	walker.height = 1.8
	var last := 0.0
	var rises := 0
	# Sample tread support across the walking line, then clear the capsule's
	# leading edge at the next nosing. End two meters inside the room.
	for i in 122:
		var z := 4.975 - 0.05 * i
		var y := height_at(ENTRY.x, z, ENTRY.y + 0.15, 1)
		if y < 0 or absf(y - last) > step + EPS:
			demand(false, "stair: rise %.3f m at Z %.3f, limit %.3f" % [y - last, z, step])
			return
		if y - last > EPS:
			rises += 1
		for dx in [-0.34, 0.0, 0.34]:
			for layer in [1, 2]:
				if absf(height_at(ENTRY.x + dx, z, ENTRY.y + 0.15, layer) - y) > EPS:
					demand(false, "stair: unsupported or invisible footing at Z %.3f" % z)
					return
		var front := height_at(ENTRY.x, z - walker.radius, ENTRY.y + 0.15, 1)
		if not clear(walker, Vector3(ENTRY.x, maxf(y, front) + 0.915, z)):
			demand(false, "approach: player obstructed at Z %.3f" % z)
			return
		last = y
	demand(rises >= 4 and absf(last - ENTRY.y) < EPS, "stair: failed to reach inside")


func cross_porch(stage: Node3D) -> void:
	# Exercise the game's actual step solver and Jolt against only the authored solid.
	# No figure, input, camera or networking is needed for this straight approach.
	block(stage, Vector3(ENTRY.x, -0.1, 6), Vector3(4, 0.2, 3))
	var body := preload("res://core/player.gd").new()
	body.position = Vector3(ENTRY.x, 0.002, 5.8)
	body.collision_mask = 1
	body.floor_max_angle = deg_to_rad(50)
	body.col = CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 1.8
	body.col.shape = capsule
	body.col.position.y = 0.9
	body.add_child(body.col)
	stage.add_child(body)
	body.set_physics_process(false)
	body.set_process(false)
	var speed := float(preload("res://core/movement.gd").conf().walk)
	for i in 150:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		body.velocity.z = -speed
		body.velocity.y = 0.0 if body.is_on_floor() else body.velocity.y - 20.0 * dt
		body._off_floor = 0.0 if body.is_on_floor() else body._off_floor + dt
		body.floor_snap_length = 0.0 if body._step_up(dt) > 0 else 0.35
		body.move_and_slide()
		if body.position.z < ENTRY.z - 1.5:
			break
	print("Walk from ground ended at ", body.position, " step-up total=", body.stepped_up)
	demand(body.position.z < ENTRY.z - 1.5 and absf(body.position.y - ENTRY.y) < 0.03
			and body.stepped_up > 0, "player could not walk into house")


func probe(key: String, step: float) -> void:
	var gauge := BoxShape3D.new()
	gauge.size = Vector3(0.15, 0.15, 0.15)
	match key:
		"house":
			test_entry(step)
			demand(clear(gauge, Vector3(1, 0.8, 0)), "underfloor blocked")
		"house_shut":
			demand(not clear(gauge, Vector3(-1.35, 2.6, 3.25)), "boarded door open")
			demand(clear(gauge, Vector3(-1.5, 0.8, 4.1)), "stair on shut house")
		"pump":
			demand(absf(height_at(-0.12, -0.14, 1.6, 1) - 1.4) < 0.25, "pump barrel missing")
			demand(absf(height_at(0.32, -0.32, 1.6, 1) - 0.1) < EPS, "pump slab missing or blocked")
		"propane":
			demand(clear(gauge, Vector3(0, 0.09, 0)), "gap between tank feet blocked")
			demand(height_at(0, 0, 1.6, 1) > 1.2, "tank missing")
		"culvert":
			gauge.size = Vector3(0.45, 0.45, 2.1)
			demand(clear(gauge, Vector3(0, 0.55, 0)), "pipe blocked")
			demand(absf(height_at(0, 0, 1.4, 1) - 1.2) < EPS, "driveway missing")
		"stand":
			demand(clear(gauge, Vector3(0, 1.45, 0.3)), "counter opening blocked")
			demand(height_at(0, 0.3, 1.5, 1) > 0.75, "counter missing")


func inspect_piece(key: String, far: bool, step: float) -> void:
	var id := PREFIX + key + ("_far" if far else "")
	var path := ROOT + "models/" + id + ".glb"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if not FileAccess.file_exists(path) or doc.append_from_file(path, state) != OK:
		demand(false, "missing or unreadable " + id)
		return
	var scene := doc.generate_scene(state)
	if scene == null:
		demand(false, "no scene " + id)
		return
	var meshes := scene.find_children("*", "MeshInstance3D", true, false)
	if scene is MeshInstance3D:
		meshes.append(scene)
	var bounds := AABB()
	var seen := 0
	var inside := 0
	var solid := 0
	var mats := state.get_materials()
	var stage := Node3D.new()
	add_child(stage)
	for node: MeshInstance3D in meshes:
		var transform_to_root := node.transform
		var parent := node.get_parent()
		while parent is Node3D:
			transform_to_root = parent.transform * transform_to_root
			parent = parent.get_parent()
		var mesh := node.mesh
		var points := transform_to_root * mesh.get_faces()
		var count := int(points.size() / 3.0)
		var is_solid := node.name == &"solid-colonly"
		if not far and count > 0:
			var shape := ConcavePolygonShape3D.new()
			shape.backface_collision = true
			shape.set_faces(points)
			obstacle(stage, shape, 1 if is_solid else 2)
		if is_solid:
			solid += count
			continue
		var part := transform_to_root * mesh.get_aabb()
		bounds = part if seen + inside == 0 else bounds.merge(part)
		if node.name == &"inside":
			inside += count
		else:
			seen += count
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		demand(mesh.get_surface_count() == 1 and mat != null and mats.has(mat)
				and mat.resource_name == "painted" and mat.albedo_texture != null
				and mat.albedo_texture.get_width() <= 1024 and mat.albedo_texture.get_height() <= 1024
				and (mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_TEX_UV) != 0, id + " painted surface")
		if key == "house":
			demand(mat != null and mat.emission_enabled and mat.emission_texture != null, id + " night texture")
	var expected: Vector3 = SIZE[key]
	var limit := 100 if far else (600 if key.begins_with("house") else 300)
	demand(bounds.size.distance_to(expected) < EPS and bounds.get_center().distance_to(Vector3.UP * expected.y / 2) < EPS,
			id + " bounds " + str(bounds))
	demand(seen > 0 and seen <= limit and mats.size() == 1, id + " outer triangles or materials")
	demand(inside > 0 if key == "house" and not far else inside == 0, id + " inside")
	demand(solid == 0 if far else solid > 12, id + " shaped solid-colonly")
	print(id, " outside=", seen, " inside=", inside, " solid=", solid, " materials=", mats.size())
	scene.free()
	if not far:
		if key == "house":
			var args := OS.get_cmdline_user_args() + OS.get_cmdline_args()
			if "--break=door" in args:
				block(stage, ENTRY + Vector3(0, 1.075, -0.08), Vector3(1.2, 2.15, 0.16))
			if "--break=stair" in args:
				block(stage, Vector3(ENTRY.x, 0.4, 4.84), Vector3(1.5, 0.8, 0.32))
		await get_tree().physics_frame
		await get_tree().physics_frame
		var before := failures
		probe(key, step)
		if key == "house" and failures == before:
			await cross_porch(stage)
	stage.free()


func _ready() -> void:
	var movement := data(ROOT + "movement/on_foot.json")
	var step := float(movement.get("step", {}).get("height", 0))
	for key: String in SIZE:
		await inspect_piece(key, false, step)
		await inspect_piece(key, true, step)
	print("WEST_OX_BOTTOMS: PASS" if failures == 0 else "WEST_OX_BOTTOMS: FAIL (%d)" % failures)
	get_tree().quit(0 if failures == 0 else 1)
