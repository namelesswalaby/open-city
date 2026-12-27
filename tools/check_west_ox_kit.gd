## Standalone GLBs, without an editor import. --break=door or --break=bounds injects one fault.
extends Node3D

const ROOT := "res://mods/base/"
const PREFIX := "west_ox_"
const SIZE := {
	"shotgun_house": Vector3(5.2, 4.2, 11.5),
	"doublewide": Vector3(8.4, 3.4, 15.5),
	"bait_pawn": Vector3(11, 4.6, 8.5),
	"corner_market": Vector3(10, 4, 8),
	"dive_bar": Vector3(12, 4.2, 8.5),
	"corrugated_leanto": Vector3(4.2, 2.6, 5.5),
	"pickup_on_blocks": Vector3(5, 1.7, 2),
}
# Independent street plans: door center X, finished floor Y and front wall Z.
const ENTRY := {
	"shotgun_house": Vector3(-1.04, 0.48, 3.54),
	"doublewide": Vector3(-1.25, 0.6, 5.29),
	"bait_pawn": Vector3(0.55, 0.16, 2.18),
	"corner_market": Vector3(1.34, 0.16, 2.45),
	"dive_bar": Vector3(-1.45, 0.16, 2.23),
}
const EPS := 0.008
var failures := 0


func demand(ok: bool, what: String) -> void:
	if not ok:
		failures += 1
		print("WEST_OX_KIT fault: ", what)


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


func walk(key: String, step: float) -> bool:
	var door: Vector3 = ENTRY[key]
	var gauge := BoxShape3D.new()
	gauge.size = Vector3(1.0, 2.0, 0.28)
	if not clear(gauge, door + Vector3(0, 1.012, -0.08)):
		return false
	var walker := CapsuleShape3D.new()
	walker.radius = 0.35
	walker.height = 1.8
	var start: float = SIZE[key].z / 2.0
	var last := 0.0
	# Follow the steps to 1.5 meters inside. Lift the feet over the leading tread.
	for i in range(ceili((start - door.z + 1.5) / 0.05)):
		var z := start - 0.025 - 0.05 * i
		var ground := height_at(door.x, z, last + step + 0.04, 1)
		if ground < -EPS or absf(ground - last) > step + EPS:
			return false
		if absf(height_at(door.x, z, ground + 0.2, 2) - ground) > EPS:
			return false
		var front := height_at(door.x, z - 0.36, ground + step + 0.04, 1)
		if not clear(walker, Vector3(door.x, maxf(ground, front) + 0.915, z)):
			return false
		last = ground
	return absf(last - door.y) < EPS


func drive() -> bool:
	var sedan := data(ROOT + "vehicles/sedan.json")
	if not sedan.has("body") or not sedan.has("cabin"):
		return false
	var body: Array = sedan.body
	var cab: Array = sedan.cabin
	var box := BoxShape3D.new()
	var high := float(sedan.get("body_at", 0.25)) + float(body[1]) + float(cab[1])
	box.size = Vector3(maxf(2.4, maxf(body[0], cab[0])), maxf(2.0, high), maxf(body[2], cab[2]))
	for i in 52:
		if not clear(box, Vector3(0, box.size.y / 2.0, 5.1 - 0.1 * i)):
			return false
	return true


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
				and mat.albedo_texture.get_width() <= 1024
				and (mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_TEX_UV) != 0, id + " painted surface")
		if key in ENTRY:
			demand(mat != null and mat.emission_enabled and mat.emission_texture != null, id + " night texture")
	var expected: Vector3 = SIZE[key]
	if id == "west_ox_shotgun_house" and "--break=bounds" in OS.get_cmdline_user_args():
		bounds.size.x += 0.5
	demand(bounds.size.distance_to(expected) < EPS and bounds.get_center().distance_to(Vector3.UP * expected.y / 2) < EPS,
			id + " bounds " + str(bounds))
	var limit := 100 if far else (250 if key == "corrugated_leanto" else 600)
	demand(seen > 0 and seen <= limit and mats.size() == 1, id + " outer triangles or materials")
	demand((inside > 0 and inside <= 220) if key in ENTRY and not far else inside == 0, id + " inside")
	demand(solid == 0 if far else solid > 0, id + " solid-colonly")
	print(id, " outside=", seen, " inside=", inside, " solid=", solid, " materials=", mats.size())
	scene.free()
	if not far:
		if key == "shotgun_house" and "--break=door" in OS.get_cmdline_user_args():
			var plug := BoxShape3D.new()
			plug.size = Vector3(1.2, 2.15, 0.15)
			obstacle(stage, plug, 1, ENTRY[key] + Vector3(0, 1.075, -0.08))
		await get_tree().physics_frame
		await get_tree().physics_frame
		if key in ENTRY:
			demand(walk(key, step), id + " doorway or approach blocked")
			if key in ["bait_pawn", "corner_market", "dive_bar"]:
				var z := -expected.z / 2 + 2.0
				for layer in [1, 2]:
					demand(absf(height_at(0, z, 2.0, layer) - 1.24) < EPS, id + " counter")
		elif key == "corrugated_leanto":
			demand(drive(), id + " sedan clearance")
	stage.free()


func _ready() -> void:
	var movement := data(ROOT + "movement/on_foot.json")
	var step := float(movement.get("step", {}).get("height", 0))
	var pickup := PREFIX + "pickup_on_blocks"
	var prop := data(ROOT + "props/" + pickup + ".json")
	var size = prop.get("size", [])
	demand(prop.get("model") == "models/" + pickup + ".glb" and prop.get("shape") == "box"
			and float(prop.get("mass", 0)) > 0 and size is Array and size.size() == 3
			and Vector3(size[0], size[1], size[2]).is_equal_approx(SIZE.pickup_on_blocks), "pickup prop")
	for file in DirAccess.get_files_at(ROOT + "props"):
		if file.begins_with(PREFIX) and file.ends_with(".json"):
			demand(file == pickup + ".json", "unexpected prop " + file)
	for file in DirAccess.get_files_at(ROOT + "models"):
		if file.begins_with(PREFIX) and file.ends_with(".glb"):
			demand(file.get_basename().trim_prefix(PREFIX).trim_suffix("_far") in SIZE, "unexpected GLB " + file)
	for key: String in SIZE:
		await inspect_piece(key, false, step)
		await inspect_piece(key, true, step)
	print("WEST_OX_KIT: PASS" if failures == 0 else "WEST_OX_KIT: FAIL (%d)" % failures)
	get_tree().quit(0 if failures == 0 else 1)
