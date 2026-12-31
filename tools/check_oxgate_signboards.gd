extends Node

const WALLS := {
	"mall": Vector2(14, 1.6),
	"emergency": Vector2(16, 1.05),
	"motors": Vector2(22.15, 1.38),
	"bell_pharmacy": Vector2(14, 1.15),
	"hollis_drug": Vector2(22, 1.15),
	"shoe_barn": Vector2(22, 1.25),
	"prairie_medical": Vector2(20, 1.15),
	"oxgate_furniture": Vector2(14, 1.15),
	"tri_county_tire": Vector2(14.5, 0.85),
}
var failures := 0


func require(ok: bool, reason: String) -> void:
	if not ok:
		print("FAIL ", reason)
		failures += 1


func check_model(key: String, post: bool, far: bool) -> void:
	var label := key + ("_post" if post else "_wall") + ("_far" if far else "")
	var path := "res://mods/base/models/oxgate_signboards_" + label + ".glb"
	if not ResourceLoader.exists(path):
		require(false, label + " missing")
		return
	var scene := load(path) as PackedScene
	if scene == null:
		require(false, label + " failed to import")
		return
	var root := scene.instantiate()
	var shapes := root.find_children("*", "CollisionShape3D", true, false)
	require(far or not shapes.is_empty(), label + " missing collision")
	var meshes := root.find_children("*", "MeshInstance3D", true, false)
	require(meshes.size() == 1, label + " visible meshes")
	for node in meshes:
		var mesh := (node as MeshInstance3D).mesh
		var size := mesh.get_aabb().size
		var target: Vector2 = Vector2(6, 5) if post else WALLS[key]
		require(Vector2(size.x, size.y).distance_to(target) < 0.01, label + " wrong size")
		require(mesh.get_surface_count() == 1, label + " surfaces")
		var tris := mesh.get_faces().size() / 3
		require(tris > 0 and tris <= (100 if far else 300), label + " budget")
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		require(mat != null and mat.albedo_texture != null and mat.emission_enabled
			and mat.emission_texture != null and mat.emission_texture != mat.albedo_texture,
			label + " missing day or night paint")
		if mat and mat.albedo_texture and mat.emission_texture:
			var pixels := Vector2(512, 128) if far else Vector2(1024, 256)
			require(mat.albedo_texture.get_size() == pixels and mat.emission_texture.get_size() == pixels,
				label + " texture size")
		print(label, " triangles ", tris)
	root.free()


func _ready() -> void:
	for key in WALLS:
		for far in [false, true]:
			check_model(key, false, far)
			check_model(key, true, far)
	print("OXGATE_SIGNBOARDS: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)
