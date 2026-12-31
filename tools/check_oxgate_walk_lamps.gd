extends Node

const PREFIX := "res://mods/base/models/oxgate_walk_lamps_"
const TYPES := ["railing", "post", "wall", "handrail", "hanging"]
var failures := 0


func _ready() -> void:
	for kind in TYPES:
		var near_count := check_model(kind, false)
		var far_count := check_model(kind, true)
		if far_count >= near_count:
			fail(kind, "far mesh did not simplify")
	print("OXGATE_WALK_LAMPS: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)


func fail(id: String, reason: String) -> void:
	failures += 1
	print(id, " ", reason)


func check_model(kind: String, far: bool) -> int:
	var id := kind + ("_far" if far else "")
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(PREFIX + id + ".glb", state) != OK:
		fail(id, "cannot load GLB")
		return 0
	var scene := doc.generate_scene(state)
	if scene == null:
		fail(id, "cannot instantiate GLB")
		return 0
	var meshes := scene.find_children("*", "MeshInstance3D", true, false)
	if scene is MeshInstance3D:
		meshes.append(scene)
	var solids := 0
	var count := 0
	var roles := []
	for node in meshes:
		var mesh: Mesh = node.mesh
		if str(node.name).ends_with("-colonly"):
			if not mesh.get_faces().is_empty():
				solids += 1
			continue
		count += int(mesh.get_faces().size() / 3.0)
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i) as BaseMaterial3D
			if mat == null or mat.albedo_texture == null or mesh.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV] == null:
				fail(id, "missing paint or UV")
				continue
			roles.append(mat.resource_name)
			var lit := mat.emission_enabled and mat.emission_texture != null
			if lit != (mat.resource_name == "lamp"):
				fail(id, "only the lamp must have a night texture")
	if roles.size() != 2 or not roles.has("painted") or not roles.has("lamp"):
		fail(id, "expected one housing and one lens")
	if solids != (0 if far else 1):
		fail(id, "unexpected collision mesh count")
	if count <= 0 or count > (48 if far else 100):
		fail(id, "outside triangle budget")
	print(id, " drawn triangles ", count)
	scene.free()
	return count
