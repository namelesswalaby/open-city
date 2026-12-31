extends Node

const PREFIX := "res://mods/base/models/oxgate_rail_yard_"
# Minimum number of separate collision shapes in each near model.
const PIECES := {"track": 3, "buffer": 3, "platform": 4, "dock": 3, "signal": 3}
var failures := 0


func require(ok: bool, reason: String) -> void:
	if not ok:
		failures += 1
		print("Rail yard issue ", reason)


func inspect(piece: String, far: bool) -> void:
	var key := piece + ("_far" if far else "")
	var path := PREFIX + key + ".glb"
	if not ResourceLoader.exists(path):
		require(false, key + " missing")
		return
	var scene := load(path) as PackedScene
	if scene == null:
		require(false, key + " failed to load")
		return
	var root := scene.instantiate()
	var shapes := 0
	for shape in root.find_children("*", "CollisionShape3D", true, false):
		if shape.shape != null and not shape.disabled and shape.get_parent() is StaticBody3D:
			shapes += 1
	require(shapes == 0 if far else shapes >= PIECES[piece], key + " collision")
	var meshes := root.find_children("*", "MeshInstance3D", true, false)
	require(meshes.size() == 1, key + " mesh count")
	for child in meshes:
		var mesh := child.mesh as Mesh
		if mesh == null or mesh.get_surface_count() != 1:
			require(false, key + " surfaces")
			continue
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		require(mat != null and mat.albedo_texture != null, key + " paint")
		if piece == "signal":
			require(mat != null and mat.emission_enabled and mat.emission_texture != null, key + " night lens")
		var triangles := mesh.get_faces().size() / 3.0
		var limit := 100 if far else 300
		if "--break=budget" in OS.get_cmdline_user_args() and piece == "track":
			limit = 1
		require(triangles > 0 and triangles <= limit, key + " budget")
		var bounds := mesh.get_aabb()
		if piece in ["track", "platform", "dock"]:
			require(absf(bounds.position.z + 4.5) < 0.005 and absf(bounds.end.z - 4.5) < 0.005, key + " joins")
		if piece == "track":
			require(absf(bounds.end.y - 0.30) < 0.005, key + " rail height")
			var vertices: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			for x in [-0.7885, -0.7165, 0.7165, 0.7885]:
				for z in [-4.5, 4.5]:
					var found := false
					for vertex in vertices:
						if vertex.distance_to(Vector3(x, 0.30, z)) < 0.005:
							found = true
							break
					require(found, key + " rail end")
		print(key, " triangles=", triangles, " shapes=", shapes)
	root.free()


func _ready() -> void:
	for piece in PIECES:
		inspect(piece, false)
		inspect(piece, true)
	print("OXGATE_RAIL_YARD: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)
