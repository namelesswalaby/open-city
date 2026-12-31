extends Node

const ROOT := "res://mods/base/models/oxgate_freight_yard_"
const HEIGHTS := {"sign": 2.6, "pallets": 0.8, "crates": 1.65, "drums": 0.9,
	"lamp": 4.8, "wheel_stop": 0.16}
var failures := 0


func require(ok: bool, path: String, reason: String) -> void:
	if not ok:
		failures += 1
		print(path, " failed ", reason)


func inspect_asset(kind: String, far: bool) -> void:
	var path := ROOT + kind + ("_far.glb" if far else ".glb")
	var packed := load(path) as PackedScene
	require(packed != null, path, "load")
	if packed == null:
		return
	var model := packed.instantiate()
	add_child(model)
	var meshes := model.find_children("*", "MeshInstance3D", true, false)
	if model is MeshInstance3D:
		meshes.append(model)
	require(meshes.size() == 1, path, "one visible mesh")
	for node in meshes:
		var part := node as MeshInstance3D
		var mesh := part.mesh
		if mesh == null or mesh.get_surface_count() != 1:
			require(false, path, "one surface")
			continue
		var count := mesh.get_faces().size() / 3.0
		print(path, " triangles ", count)
		require(count > 0 and count <= (100 if far else 300), path, "budget")
		var bounds := part.global_transform * mesh.get_aabb()
		require(absf(bounds.position.y) < 0.005, path, "ground")
		require(absf(bounds.size.y - float(HEIGHTS[kind])) < 0.005, path, "height")
		var mat := part.get_active_material(0) as BaseMaterial3D
		require(mat != null and mat.albedo_texture != null, path, "paint")
		if kind == "lamp":
			require(mat != null and mat.emission_enabled and mat.emission_texture != null,
				path, "lit lens")
	var solids := 0
	for node in model.find_children("*", "CollisionShape3D", true, false):
		var collision := node as CollisionShape3D
		if collision.shape != null and not collision.disabled and collision.get_parent() is StaticBody3D:
			solids += 1
	require((solids == 0) if far else (solids > 0), path, "collision")
	model.free()


func _ready() -> void:
	for kind in HEIGHTS:
		inspect_asset(kind, false)
		inspect_asset(kind, true)
	print("OXGATE_FREIGHT_YARD: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)
