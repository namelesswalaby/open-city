extends Node

const BASE := "res://mods/base/models/oxgate_cemetery_grounds_"
# Minimum width and height in metres.
const SIZES := {
	"arches": Vector2(3, 1), "obelisks": Vector2(3, 1.5), "markers": Vector2(3, 0.4),
	"fence": Vector2(2.99, 1.4), "piers": Vector2(5.5, 2),
	"bench": Vector2(1.7, 0.8), "urn": Vector2(0.5, 0.8)
}
var errors := 0


func require(ok: bool, label: String) -> void:
	if not ok:
		print("Missing or invalid ", label)
		errors += 1


func inspect_model(key: String, far: bool) -> Vector3:
	var id := key + ("_far" if far else "")
	var path := BASE + id + ".glb"
	var scene := load(path) as PackedScene if ResourceLoader.exists(path) else null
	require(scene != null, id)
	if scene == null:
		return Vector3.ZERO
	var model := scene.instantiate()
	var meshes := model.find_children("*", "MeshInstance3D", true, false)
	var solids := model.find_children("*", "CollisionShape3D", true, false)
	require(meshes.size() == 1, id + " mesh count")
	require(solids.is_empty() == far, id + " collision")
	var size := Vector3.ZERO
	for collider: CollisionShape3D in solids:
		require(collider.shape != null and not collider.disabled, id + " shape")
		if collider.shape is ConcavePolygonShape3D:
			var faces: PackedVector3Array = collider.shape.get_faces()
			require(not faces.is_empty(), id + " empty collision")
			for i in range(0, faces.size(), 3):
				var left := minf(faces[i].x, minf(faces[i+1].x, faces[i+2].x))
				var right := maxf(faces[i].x, maxf(faces[i+1].x, faces[i+2].x))
				if key == "piers":
					require(right <= -2.099 or left >= 2.099, id + " drive clearance")
				elif key in ["arches", "obelisks", "markers"]:
					var middle := left >= -0.6 and right <= 0.6
					require(middle or right <= -0.85 or left >= 0.85, id + " grave spacing")
	for item: MeshInstance3D in meshes:
		var mesh := item.mesh
		size = item.get_aabb().size
		require(size.x >= SIZES[key].x and size.y >= SIZES[key].y and size.z > 0, id + " dimensions")
		require(absf(item.get_aabb().position.y) < 0.01, id + " ground")
		require(mesh.get_surface_count() == 1, id + " surface")
		var mat := item.get_active_material(0) as BaseMaterial3D
		require(mat != null and mat.albedo_texture != null, id + " paint")
		var count := mesh.get_faces().size() / 3
		print(id, " triangles ", count)
		require(count > 0 and count <= (100 if far else 300), id + " budget")
	model.free()
	return size


func _ready() -> void:
	for key in SIZES:
		var near_size := inspect_model(key, false)
		var far_size := inspect_model(key, true)
		require(near_size.distance_to(far_size) < 0.18, key + " LOD bounds")
	print("OXGATE_CEMETERY_GROUNDS: ", "PASS" if errors == 0 else "FAIL")
	get_tree().quit(0 if errors == 0 else 1)
