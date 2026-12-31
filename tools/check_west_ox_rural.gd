extends Node

const PREFIX := "res://mods/base/models/west_ox_rural_"
const PARTS := ["pole", "wire", "mailbox_314", "mailbox_528", "mailbox_701",
	"sign_north", "sign_south", "gate", "culvert"]

var failed := false


func require(ok: bool, detail: String) -> void:
	if not ok:
		failed = true
		push_error(detail)


func inspect(part: String, far: bool) -> AABB:
	var path := PREFIX + part + ("_far" if far else "") + ".glb"
	var scene := load(path) as PackedScene
	require(scene != null, path)
	if scene == null:
		return AABB()
	var root := scene.instantiate()
	var meshes := root.find_children("*", "MeshInstance3D", true, false)
	if root is MeshInstance3D:
		meshes.append(root)
	var shapes := root.find_children("*", "CollisionShape3D", true, false)
	require(shapes.is_empty() == far, path + " collision")
	for child in shapes:
		require(child.shape != null and not child.disabled, path + " empty solid")
	require(meshes.size() == 1, path + " visible mesh count")
	var bounds := AABB()
	for child in meshes:
		var visual := child as MeshInstance3D
		var mesh := visual.mesh
		require(mesh != null and mesh.get_surface_count() == 1, path + " surface")
		if mesh == null or mesh.get_surface_count() != 1:
			continue
		var mat := visual.get_active_material(0) as BaseMaterial3D
		require(mat != null and mat.albedo_texture != null, path + " paint")
		var tris := mesh.get_faces().size() / 3
		require(tris > 0 and tris <= (100 if far else 300), path + " budget")
		bounds = mesh.get_aabb()
		require(bounds.size.x > 0 and bounds.size.y > 0 and bounds.size.z > 0, path)
		if part == "wire":
			require(absf(bounds.position.x) < 0.01 and absf(bounds.end.x - 24.0) < 0.01
				and bounds.position.y > 6.0, path + " span")
		else:
			require(absf(bounds.position.y) < 0.02, path + " ground")
		print(path, " triangles ", tris, " bounds ", bounds)
	root.free()
	return bounds


func _ready() -> void:
	for part in PARTS:
		var near_box := inspect(part, false)
		var far_box := inspect(part, true)
		require(near_box.position.distance_to(far_box.position) < 0.13
			and near_box.end.distance_to(far_box.end) < 0.13, part + " LOD mismatch")
	print("WEST_OX_RURAL: ", "FAIL" if failed else "PASS")
	get_tree().quit(1 if failed else 0)
