extends Node

# Expected visual bounds in placement coordinates, including the submerged piles.
const BOUNDS := {
	"deck": AABB(Vector3(-2.4, -2.4, -3.2), Vector3(4.8, 3.5, 3.2)),
	"rail": AABB(Vector3(-1.2, 0, -0.09), Vector3(2.4, 1.1, 0.18)),
	"bench": AABB(Vector3(-0.95, 0, -0.36), Vector3(1.9, 0.93, 0.64)),
	"sign": AABB(Vector3(-0.7, 0, -0.10), Vector3(1.4, 2.4, 0.24)),
	"stairs": AABB(Vector3(-0.9, 0, -2.88), Vector3(1.8, 2.44, 2.88)),
}
var errors := 0


func require(ok: bool, message: String) -> void:
	if not ok:
		errors += 1
		print("WEST_OX_LEVEE: ", message)


func inspect(piece: String, far: bool) -> void:
	var id := "west_ox_levee_" + piece + ("_far" if far else "")
	var scene := load("res://mods/base/models/" + id + ".glb") as PackedScene
	require(scene != null, id + " missing")
	if scene == null:
		return
	var model := scene.instantiate()
	add_child(model)
	var shapes := model.find_children("*", "CollisionShape3D", true, false)
	require(shapes.is_empty() == far, id + " unexpected collision count")
	for shape: CollisionShape3D in shapes:
		require(shape.shape != null and not shape.disabled, id + " invalid collision")
	var visuals := model.find_children("*", "MeshInstance3D", true, false)
	require(visuals.size() == 1, id + " expected one visual")
	for item: MeshInstance3D in visuals:
		var mesh := item.mesh
		if mesh == null or mesh.get_surface_count() != 1:
			require(false, id + " expected one surface")
			continue
		var mat := item.get_active_material(0) as BaseMaterial3D
		require(mat != null and mat.albedo_texture != null, id + " missing paint")
		var tris := mesh.get_faces().size() / 3
		require(tris > 0 and tris <= (100 if far else 300), id + " triangle budget")
		var bounds := item.global_transform * item.get_aabb()
		var expected: AABB = BOUNDS[piece]
		require(bounds.position.distance_to(expected.position) < 0.002 and
				bounds.end.distance_to(expected.end) < 0.002, id + " placement bounds")
		print(id, " triangles ", tris, " bounds ", bounds)
	model.free()


func _ready() -> void:
	for piece in BOUNDS:
		inspect(piece, false)
		inspect(piece, true)
	print("WEST_OX_LEVEE: ", "PASS" if errors == 0 else "FAIL")
	get_tree().quit(0 if errors == 0 else 1)
