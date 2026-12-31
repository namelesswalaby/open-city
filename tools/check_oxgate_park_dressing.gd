extends Node

const PREFIX := "res://mods/base/models/oxgate_park_dressing_"
const PIECES := ["dock", "picnic_table", "bench", "lamp", "slide", "flower_bed"]
var failures := 0


func require(ok: bool, detail: String) -> void:
	if not ok:
		print("Mismatch ", detail)
		failures += 1


func inspect(piece: String, far: bool) -> AABB:
	var path := PREFIX + piece + ("_far" if far else "") + ".glb"
	if not ResourceLoader.exists(path):
		require(false, path)
		return AABB()
	var scene := load(path) as PackedScene
	if not scene:
		require(false, path)
		return AABB()
	var root := scene.instantiate()
	var meshes := root.find_children("*", "MeshInstance3D", true, false)
	var shapes := root.find_children("*", "CollisionShape3D", true, false)
	require(shapes.is_empty() == far, path + " collision")
	for shape in shapes:
		require(shape.shape != null and not shape.disabled, path + " solid")
	require(meshes.size() == 1, path + " mesh count")
	var bounds := AABB()
	for instance in meshes:
		var mesh: Mesh = instance.mesh
		bounds = mesh.get_aabb()
		require(mesh.get_surface_count() == 1, path + " surfaces")
		var tris := mesh.get_faces().size() / 3
		require(tris > 0 and tris <= (100 if far else 300), path + " triangles")
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		require(mat != null and mat.albedo_texture != null, path + " paint")
		if piece == "lamp":
			require(mat != null and mat.emission_enabled and mat.emission_texture != null, path + " glass")
		print(path, " triangles=", tris, " bounds=", bounds)
	root.free()
	return bounds


func _ready() -> void:
	for piece in PIECES:
		var near_box := inspect(piece, false)
		var far_box := inspect(piece, true)
		require(near_box.position.distance_to(far_box.position) < 0.15 and
			near_box.end.distance_to(far_box.end) < 0.15, piece + " LOD bounds")
		if piece == "dock":
			require(is_equal_approx(near_box.size.z, 4.0), "dock repeat")
		else:
			require(absf(near_box.position.y) < 0.01, piece + " ground")
	print("OXGATE_PARK_DRESSING: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)
