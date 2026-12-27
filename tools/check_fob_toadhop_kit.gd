## godot --headless --path . tools/check_fob_toadhop_kit.tscn [-- --break=missing]
## Read the distributed GLBs directly, without relying on editor imports or cached models.
extends Node

const BASE := "res://mods/base/"
const PREFIX := "fob_toadhop_"
const SIZES := {
	"jersey_barrier": Vector3(3, 0.85, 0.6),
	"hesco_wall": Vector3(4, 2.2, 1.2),
	"watchtower": Vector3(3.5, 8.5, 3.5),
	"gatehouse": Vector3(27, 6.5, 6),
	"barracks": Vector3(14, 3.8, 7),
}
const EPS := 0.002
var failures := 0


func require(ok: bool, why: String) -> void:
	if not ok:
		failures += 1
		print("FOB_TOADHOP_KIT fault: ", why)


func check_prop(id: String, size: Vector3) -> void:
	var path := BASE + "props/" + id + ".json"
	if not FileAccess.file_exists(path):
		require(false, "missing " + path)
		return
	var parser := JSON.new()
	if parser.parse(FileAccess.get_file_as_string(path)) != OK or not parser.data is Dictionary:
		require(false, "invalid prop " + path + " " + parser.get_error_message())
		return
	var prop: Dictionary = parser.data
	var v = prop.get("size")
	require(v is Array and v.size() == 3 and all_numbers(v)
			and Vector3(v[0], v[1], v[2]).is_equal_approx(size), id + " prop size")
	require(prop.get("shape") == "box" and float(prop.get("mass", 0)) > 0
			and not str(prop.get("name", "")).is_empty(), id + " prop fields")
	require(prop.get("model") == "models/" + id + ".glb" and
			prop.get("model_far") == "models/" + id + "_far.glb", id + " prop model paths")


func all_numbers(values: Array) -> bool:
	for value in values:
		if typeof(value) not in [TYPE_FLOAT, TYPE_INT]:
			return false
	return true


func geometry(piece: String, triangles: PackedVector3Array, pos: Transform3D) -> bool:
	# Every triangle over a lane or a sidewalk clears 4.6 m. Sample the roof from above.
	var roof := [false, false, false, false, false]
	var samples := [Vector3(0, 5, 0), Vector3(-6.8, 5, -3.3), Vector3(6.8, 5, -3.3),
			Vector3(-6.8, 5, 2.3), Vector3(6.8, 5, 2.3)]
	for i in range(0, triangles.size(), 3):
		var a := pos * triangles[i]
		var b := pos * triangles[i + 1]
		var c := pos * triangles[i + 2]
		if piece == "gatehouse":
			if minf(a.y, minf(b.y, c.y)) < 4.6 and minf(a.x, minf(b.x, c.x)) < 11.0 and maxf(a.x, maxf(b.x, c.x)) > -11.0:
				return false
		elif piece == "barracks":
			for j in samples.size():
				var hit = Geometry3D.ray_intersects_triangle(samples[j], Vector3.DOWN, a, b, c)
				if hit != null and absf(hit.y - 3.8) < EPS:
					roof[j] = true
	return piece != "barracks" or not roof.has(false)


func check_model(piece: String, tail: String, expected: Vector3) -> int:
	var id := PREFIX + piece + tail
	var path := BASE + "models/" + id + ".glb"
	if "--break=missing" in OS.get_cmdline_user_args() and id == PREFIX + "watchtower_far":
		path = path.replace(".glb", "_missing.glb")
	if not FileAccess.file_exists(path):
		require(false, "missing " + path)
		return 0
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		require(false, "GLB load " + id)
		return 0
	var scene := doc.generate_scene(state)
	if scene == null:
		require(false, "GLB scene " + id)
		return 0
	var materials := state.get_materials()
	require(materials.size() == 1, id + " expected one material")
	var meshes := scene.find_children("*", "MeshInstance3D", true, false)
	if scene is MeshInstance3D:
		meshes.append(scene)
	var box := AABB()
	var total := 0
	var booth := false
	for node: MeshInstance3D in meshes:
		var mesh := node.mesh
		var pos := node.transform
		var parent := node.get_parent()
		while parent is Node3D:
			pos = parent.transform * pos
			parent = parent.get_parent()
		var bounds := pos * mesh.get_aabb()
		box = bounds if total == 0 else box.merge(bounds)
		booth = booth or (node.name.ends_with("_booth_island") and bounds.position.x >= 11.99)
		require(mesh.get_surface_count() == 1, id + " mesh surfaces")
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i) as StandardMaterial3D
			require(mat != null and materials.has(mat) and mat.resource_name == "painted"
					and mat.albedo_texture != null and mat.albedo_texture.get_width() >= 128
					and mat.albedo_texture.get_width() <= 1024, id + " painted sheet")
			require((mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_TEX_UV) != 0, id + " UVs")
			if piece in ["watchtower", "gatehouse", "barracks"]:
				require(mat != null and mat.emission_enabled and mat.emission_texture != null, id + " night texture")
		var faces := mesh.get_faces()
		total += int(faces.size() / 3.0)
		require(geometry(piece, faces, pos), id + " clearance or roof")
	require(total > 0 and total <= (100 if tail != "" else 600), id + " triangle budget")
	require(box.size.distance_to(expected) < EPS and absf(box.position.y) < EPS, id + " bounds " + str(box))
	if piece == "gatehouse":
		require(booth and meshes.size() == 2, id + " modular booth")
	if piece == "hesco_wall":
		require(absf(box.position.x + 2) < EPS and absf(box.end.x - 2) < EPS, id + " 4 m repeat")
	scene.free()
	return total


func _ready() -> void:
	var wanted: Array[String] = []
	for piece: String in SIZES:
		var id := PREFIX + piece
		check_prop(id, SIZES[piece])
		wanted.append(id + ".json")
		wanted.append(id + ".glb")
		wanted.append(id + "_far.glb")
		var near_count := check_model(piece, "", SIZES[piece])
		var far_count := check_model(piece, "_far", SIZES[piece])
		if near_count > 0 and far_count > 0:
			require(far_count < near_count, id + " far reduction")
			print(id, " triangles near/far ", near_count, "/", far_count)
	for folder in ["props", "models"]:
		for file in DirAccess.get_files_at(BASE + folder):
			if file.begins_with(PREFIX) and file.get_extension() in ["glb", "json"]:
				require(file in wanted, "unexpected " + file)
	print("FOB_TOADHOP_KIT: PASS" if failures == 0 else "FOB_TOADHOP_KIT: FAIL (%d)" % failures)
	get_tree().quit(0 if failures == 0 else 1)
