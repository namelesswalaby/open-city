## godot --headless --path . tools/check_fob_toadhop_kit.tscn [-- --break=missing|--break=solid]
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
			not prop.has("model_far"), id + " near-only prop reference")


func all_numbers(values: Array) -> bool:
	for value in values:
		if typeof(value) not in [TYPE_FLOAT, TYPE_INT]:
			return false
	return true


# Probe the actual collision triangles at independent points on the plans.
func surface_at(faces: PackedVector3Array, point: Vector3, approach := Vector3.DOWN) -> bool:
	for i in range(0, faces.size(), 3):
		var a := faces[i]
		var b := faces[i + 1]
		var c := faces[i + 2]
		var hit = Geometry3D.ray_intersects_triangle(point - approach * 0.1, approach, a, b, c)
		if hit != null and hit.distance_to(point) < EPS:
			return true
	return false


func supports(piece: String, faces: PackedVector3Array) -> bool:
	match piece:
		"gatehouse":
			for x in [-11.5, 11.5]:
				if not surface_at(faces, Vector3(x, 1.3, 0.38), Vector3.FORWARD):
					return false
			return surface_at(faces, Vector3(0, 6.5, 0)) and surface_at(faces, Vector3(13.5, 3.36, 0))
		"watchtower":
			for x in [-1.45, 1.45]:
				for z in [-1.45, 1.45]:
					if not surface_at(faces, Vector3(x, 1.3, z + 0.1), Vector3.FORWARD):
						return false
			return surface_at(faces, Vector3(0, 6.97, 0))
		"barracks":
			for i in 3:
				for x in [-3.6, -3.1, -2.6]:
					if not surface_at(faces, Vector3(x, (i + 1) * 0.186, 3.34 - 0.32 * i)):
						return false
			return surface_at(faces, Vector3(0, 1.3, 2.3), Vector3.FORWARD)
	return false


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
		elif piece == "watchtower":
			# Keep two perpendicular 1 m wide, 2 m high passages through the legs.
			var span := AABB(a, Vector3.ZERO).expand(b).expand(c)
			if span.position.y < 2.0 and ((span.position.x < 0.5 and span.end.x > -0.5)
					or (span.position.z < 0.5 and span.end.z > -0.5)):
				return false
		elif piece == "barracks":
			# A tread hidden inside a single enclosing box cannot support a walker.
			var span := AABB(a, Vector3.ZERO).expand(b).expand(c)
			if span.position.x < -2.6 and span.end.x > -3.6 and span.end.z > 2.51 \
					and span.end.y > 0.56 and span.position.y < 2.56:
				return false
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
	var solid_count := 0
	var needs_solid := tail.is_empty() and piece in ["watchtower", "gatehouse", "barracks"]
	for node: MeshInstance3D in meshes:
		var mesh := node.mesh
		var pos := node.transform
		var parent := node.get_parent()
		while parent is Node3D:
			pos = parent.transform * pos
			parent = parent.get_parent()
		if node.name == &"solid-colonly":
			solid_count += 1
			var hits := pos * mesh.get_faces()
			if piece == "gatehouse" and "--break=solid" in OS.get_cmdline_user_args():
				# Make a collision-only wall across the route in memory.
				hits.append_array(PackedVector3Array([Vector3(-11, 0, 0), Vector3(11, 0, 0), Vector3(0, 4, 0)]))
			require(supports(piece, hits) and geometry(piece, hits, Transform3D.IDENTITY), id + " solid support or clearance")
			continue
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
	require(solid_count == (1 if needs_solid else 0), id + " solid-colonly count")
	require(total > 0 and total <= (100 if tail != "" else 600), id + " triangle budget")
	require(box.size.distance_to(expected) < EPS and absf(box.position.y) < EPS, id + " bounds " + str(box))
	if piece == "gatehouse":
		require(booth and meshes.size() - solid_count == 2, id + " modular booth")
	if piece == "hesco_wall":
		require(absf(box.position.x + 2) < EPS and absf(box.end.x - 2) < EPS, id + " 4 m repeat")
	scene.free()
	return total


func _ready() -> void:
	var wanted: Array[String] = []
	for piece: String in SIZES:
		var id := PREFIX + piece
		if piece in ["jersey_barrier", "hesco_wall"]:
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
