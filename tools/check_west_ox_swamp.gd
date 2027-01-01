extends Node

# Minimum height in metres, near and far triangle ceilings, solid wood.
const PROPS := {
	"cypress_a": [8.0, 320, 110, true],
	"cypress_b": [6.0, 220, 80, true],
	"snag": [4.0, 140, 55, true],
	"cattails": [1.3, 90, 32, false],
	"reeds": [0.8, 60, 20, false],
	"log": [0.45, 90, 30, true],
	"lily_pads": [0.01, 65, 24, false],
}
var errors: Array[String] = []


func inspect(key: String, far: bool) -> int:
	var spec: Array = PROPS[key]
	var name_stem := "west_ox_swamp_" + key + ("_far" if far else "")
	var path := "res://mods/base/models/" + name_stem + ".glb"
	var scene := load(path) as PackedScene
	if scene == null:
		errors.append("Cannot load " + path)
		return 0
	var root := scene.instantiate()
	var meshes := root.find_children("*", "MeshInstance3D", true, false)
	if root is MeshInstance3D:
		meshes.append(root)
	var triangles := 0
	if meshes.size() != 1:
		errors.append(name_stem + " expected one visible mesh")
	else:
		var mesh := (meshes[0] as MeshInstance3D).mesh
		if mesh == null or mesh.get_surface_count() != 1:
			errors.append(name_stem + " expected one surface")
		else:
			var mat := mesh.surface_get_material(0) as BaseMaterial3D
			if mat == null or mat.albedo_texture == null or not (mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_TEX_UV):
				errors.append(name_stem + " missing painted sheet or UVs")
			elif key == "cypress_a":
				if mat.transparency != BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or mat.cull_mode != BaseMaterial3D.CULL_DISABLED:
					errors.append(name_stem + " expected two-sided alpha-scissor leaf cards")
				elif mat.albedo_texture.get_image().detect_alpha() == Image.ALPHA_NONE:
					errors.append(name_stem + " missing leaf gaps")
			if mesh.get_aabb().size.y < float(spec[0]):
				errors.append(name_stem + " below minimum height")
			triangles = mesh.get_faces().size() / 3
			if triangles < 1 or triangles > int(spec[2 if far else 1]):
				errors.append(name_stem + " triangle count %d" % triangles)
	var solid := false
	for shape in root.find_children("*", "CollisionShape3D", true, false):
		if (shape as CollisionShape3D).shape != null:
			solid = true
	if solid != (bool(spec[3]) and not far):
		errors.append(name_stem + " unexpected collision state")
	root.free()
	return triangles


func _ready() -> void:
	for key in PROPS:
		var near_count := inspect(key, false)
		var far_count := inspect(key, true)
		if far_count >= near_count:
			errors.append(key + " far mesh must be cheaper")
		print(key, " near ", near_count, " far ", far_count)
	for message in errors:
		print(message)
	print("WEST_OX_SWAMP: ", "PASS" if errors.is_empty() else "FAIL")
	get_tree().quit(0 if errors.is_empty() else 1)
