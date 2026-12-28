## Run with -- --break=gap or -- --break=gate to exercise the two route failures.
extends Node

const SIZES := {
	"perimeter_wall": Vector3(10, 5, 0.6),
	"perimeter_gate": Vector3(8, 5, 0.8),
	"light_mast": Vector3(1.6, 12, 1.6),
	"radar_mast": Vector3(3, 14, 3),
	"motor_pool_roof": Vector3(12, 4.6, 8),
	"helipad_pad": Vector3(16, 0.3, 16),
}
const EPS := 0.002
var failures := 0


func require(ok: bool, why: String) -> void:
	if not ok:
		failures += 1
		print("FOB_PERIMETER FAIL ", why)


func hits(faces: PackedVector3Array, point: Vector3, direction := Vector3.FORWARD) -> bool:
	for i in range(0, faces.size(), 3):
		if Geometry3D.segment_intersects_triangle(point - direction, point + direction,
				faces[i], faces[i + 1], faces[i + 2]) != null:
			return true
	return false


func clear_lane(faces: PackedVector3Array, half_width: float, height: float) -> bool:
	for i in range(0, faces.size(), 3):
		var span := AABB(faces[i], Vector3.ZERO).expand(faces[i + 1]).expand(faces[i + 2])
		if span.position.y < height and span.position.x < half_width - EPS and span.end.x > EPS - half_width:
			return false
	return true


func shape(piece: String, faces: PackedVector3Array, label: String) -> void:
	match piece:
		"perimeter_wall":
			var pitch := 10.05 if "--break=gap" in OS.get_cmdline_user_args() else 10.0
			var row := faces.duplicate()
			row.append_array(Transform3D(Basis.IDENTITY, Vector3.RIGHT * pitch) * faces)
			var closed := true
			for y in [0.02, 1.4, 3.6, 4.98]:
				for x in [4.999, 5.001, 5.025, 5.051]:
					closed = closed and hits(row, Vector3(x, y, 0))
			require(closed, label + " gap between adjacent walls")
		"perimeter_gate":
			if "--break=gate" in OS.get_cmdline_user_args() and label.ends_with("solid"):
				faces.append_array(PackedVector3Array([Vector3(-2.5, 0, 0), Vector3(2.5, 0, 0),
						Vector3(2.5, 5, 0), Vector3(2.5, 5, 0), Vector3(-2.5, 5, 0), Vector3(-2.5, 0, 0)]))
			require(clear_lane(faces, 2.5, 4.6), label + " gate blocked")
			for x in [-2.51, 2.51]:
				require(hits(faces, Vector3(x, 1, 0)), label + " gate jamb")
		"motor_pool_roof":
			require(clear_lane(faces, 5, 4), label + " truck clearance")
			for x in [-5.6, 5.6]:
				for z in [-3.6, 3.6]:
					require(hits(faces, Vector3(x, 1, z)), label + " post")
				require(hits(faces, Vector3(x / 2, 4.6, 0), Vector3.DOWN), label + " canopy")
		"helipad_pad":
			for x in [-7, 0, 7]:
				for z in [-7, 0, 7]:
					require(hits(faces, Vector3(x, 0.3, z), Vector3.DOWN * 0.01), label + " landing surface")
		"light_mast":
			require(hits(faces, Vector3(0, 5, 0)), label + " pole")
		"radar_mast":
			require(hits(faces, Vector3(0, 0.6, 1)), label + " cabinet")
			require(hits(faces, Vector3(0, 12, 0), Vector3.BACK * 2), label + " dish")


func check_model(piece: String, tail: String, expected: Vector3) -> int:
	var id := "fob_" + piece + tail
	var path := "res://mods/base/models/" + id + ".glb"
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
	var total := 0
	var solids := 0
	var far := tail != ""
	for node: MeshInstance3D in meshes:
		var pos := node.transform
		var parent := node.get_parent()
		while parent is Node3D:
			pos = parent.transform * pos
			parent = parent.get_parent()
		var mesh := node.mesh
		var faces := pos * mesh.get_faces()
		var bounds := pos * mesh.get_aabb()
		var solid := node.name == &"solid-colonly"
		var label := id + (" solid" if solid else " visible")
		require(bounds.size.distance_to(expected) < EPS and absf(bounds.position.y) < EPS
				and Vector2(bounds.get_center().x, bounds.get_center().z).length() < EPS, label + " bounds " + str(bounds))
		shape(piece, faces, label)
		if solid:
			solids += 1
			continue
		total += int(faces.size() / 3.0)
		require(mesh.get_surface_count() == 1, id + " surface count")
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		require(mat != null and materials.has(mat) and mat.albedo_texture != null
				and (mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_TEX_UV) != 0, id + " painted sheet")
		if piece in ["light_mast", "radar_mast", "helipad_pad"]:
			require(mat != null and mat.emission_enabled and mat.emission_texture != null, id + " night sheet")
	require(solids == (0 if far else 1) and meshes.size() == solids + 1, id + " mesh or solid count")
	require(total > 0 and total <= (100 if far else (120 if piece == "perimeter_wall" else 600)), id + " triangles")
	scene.free()
	return total


func _ready() -> void:
	for piece: String in SIZES:
		var near_count := check_model(piece, "", SIZES[piece])
		var far_count := check_model(piece, "_far", SIZES[piece])
		if near_count and far_count:
			require(far_count < near_count, piece + " far reduction")
			print(piece, " triangles near/far ", near_count, "/", far_count)
	print("FOB_PERIMETER: PASS" if failures == 0 else "FOB_PERIMETER: FAIL (%d)" % failures)
	get_tree().quit(0 if failures == 0 else 1)
