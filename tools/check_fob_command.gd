## godot --headless --path . tools/check_fob_command.tscn [-- --break=door|--break=size]
## Measure shipped meshes in game coordinates, including the pre-import collision geometry.
extends Node

const ROOT := "res://mods/base/models/fob_command_"
const SIZE := {
	"post": Vector3(12, 4.4, 8),
	"comms": Vector3(6, 7, 2.5),
	"generator": Vector3(4, 2.4, 2),
	"fuel": Vector3(6, 2.6, 5),
	"washhouse": Vector3(6, 3, 2.6),
	"flagpole": Vector3(1.2, 9, 2),
}
# Points on physically distinct surfaces, including low ones beside taller masses.
const TOPS := {
	"post": [Vector3(-2.4, 0.94, -0.5), Vector3(3, 1.1, -1), Vector3(1.6, 1.2, 3.5),
			Vector3(-1.6, 1.2, 3.5), Vector3(0, 3.7, 0)],
	"comms": [Vector3(0, 3.2, 0), Vector3(-2.2, 7, 0)],
	"generator": [Vector3(-0.5, 2.1, 0), Vector3(1.5, 1, 0.37)],
	"fuel": [Vector3(-1.32, 2.42, 0), Vector3(1.32, 2.42, 0),
			Vector3(0, 1.6, 1.8), Vector3(2.92, 0.32, 0), Vector3(0, 0.1, 0)],
	"washhouse": [Vector3(0, 3, 0), Vector3(1, 0.18, 1.22)],
	"flagpole": [Vector3(0, 9, -0.4), Vector3(0.5, 0.24, -0.4)],
}
const EPS := 0.002
var faults := 0


func demand(ok: bool, what: String) -> void:
	if not ok:
		faults += 1
		print("FOB_COMMAND fault: ", what)


func top_at(faces: PackedVector3Array, point: Vector3, lift := 10.0) -> bool:
	var top := -INF
	for i in range(0, faces.size(), 3):
		var hit = Geometry3D.ray_intersects_triangle(point + Vector3.UP * lift,
				Vector3.DOWN, faces[i], faces[i + 1], faces[i + 2])
		if hit != null:
			top = maxf(top, hit.y)
	return absf(top - point.y) < EPS


func walk(faces: PackedVector3Array) -> bool:
	# The threshold is a single 6 cm step. Sweep a 1 x 2 m gauge from
	# outside the bags to the aisle between the map table and counter.
	var aisle := AABB(Vector3(-0.5, 0.0601, -1.5), Vector3(1, 2, 6))
	for i in range(0, faces.size(), 3):
		var span := AABB(faces[i], Vector3.ZERO).expand(faces[i + 1]).expand(faces[i + 2])
		if aisle.intersects(span):
			return false
	for x in [-0.45, 0.0, 0.45]:
		for j in 40:
			if not top_at(faces, Vector3(x, 0.06, 2.55 - j * 0.1), 0.2):
				return false
	return true


func inspect(key: String, far: bool) -> int:
	var id := key + ("_far" if far else "")
	var path := ROOT + id + ".glb"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if not FileAccess.file_exists(path) or doc.append_from_file(path, state) != OK:
		demand(false, "missing or unreadable " + id)
		return 0
	var scene := doc.generate_scene(state)
	if scene == null:
		demand(false, "empty scene " + id)
		return 0
	if id == "fuel" and "--break=size" in OS.get_cmdline_user_args():
		# Extend the pump housing beyond the front lip in memory.
		var overhang := MeshInstance3D.new()
		var cover := BoxMesh.new()
		cover.size = Vector3(0.7, 0.1, 1.2)
		var panel := ArrayMesh.new()
		panel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, cover.get_mesh_arrays())
		panel.surface_set_material(0, state.get_materials()[0])
		overhang.mesh = panel
		overhang.position = Vector3(0, 1.55, 2.1)
		scene.add_child(overhang)
	var meshes := scene.find_children("*", "MeshInstance3D", true, false)
	if scene is MeshInstance3D:
		meshes.append(scene)
	var mats := state.get_materials()
	var visible := PackedVector3Array()
	var solid := PackedVector3Array()
	var collisions := 0
	var room := 0
	var bounds := AABB()
	for node: MeshInstance3D in meshes:
		var pose := node.transform
		var parent := node.get_parent()
		while parent is Node3D:
			pose = parent.transform * pose
			parent = parent.get_parent()
		var mesh := node.mesh
		var points := pose * mesh.get_faces()
		if node.name == &"solid-colonly":
			solid.append_array(points)
			collisions += 1
			continue
		var box := pose * mesh.get_aabb()
		bounds = box if visible.is_empty() else bounds.merge(box)
		visible.append_array(points)
		if node.name == &"inside":
			room += int(points.size() / 3.0)
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		demand(mesh.get_surface_count() == 1 and mat != null and mats.has(mat)
				and mat.resource_name == "painted" and mat.albedo_texture != null
				and mat.albedo_texture.get_width() <= 1024 and mat.albedo_texture.get_height() <= 1024
				and (mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_TEX_UV) != 0, id + " painted surface")
		if key != "flagpole":
			demand(mat != null and mat.emission_enabled and mat.emission_texture != null, id + " night texture")
	scene.free()
	var expected: Vector3 = SIZE[key]
	demand(bounds.size.distance_to(expected) < EPS and bounds.get_center().distance_to(
			Vector3.UP * expected.y / 2) < EPS, id + " bounds " + str(bounds))
	var outside := int(visible.size() / 3.0) - room
	var budget := 100 if far else (600 if key in ["post", "washhouse"] else 300)
	demand(outside > 0 and outside <= budget, id + " triangle budget")
	demand(mats.size() == 1, id + " material count")
	demand((room > 0) == (id == "post"), id + " inside")
	demand(collisions == (0 if far else 1), id + " solid-colonly count")
	if not far:
		var envelope := bounds.grow(EPS)
		var grounded := false
		for vertex in solid:
			if not envelope.has_point(vertex):
				demand(false, id + " collision outside model")
				break
			grounded = grounded or absf(vertex.y) < EPS
		demand(grounded, id + " collision misses ground")
		for point: Vector3 in TOPS[key]:
			var lift := 0.3 if key == "post" else 10.0
			demand(top_at(solid, point, lift), id + " solid at " + str(point))
			demand(top_at(visible, point, lift), id + " surface at " + str(point))
		if key == "post":
			if "--break=door" in OS.get_cmdline_user_args():
				var door := BoxMesh.new()
				door.size = Vector3(1.6, 2.4, 0.16)
				solid.append_array(Transform3D(Basis.IDENTITY, Vector3(0, 1.26, 2.52)) * door.get_faces())
			demand(walk(visible) and walk(solid), "post doorway or approach blocked")
	print(id, " outside=", outside, " inside=", room, " solid=", int(solid.size() / 3.0), " materials=", mats.size())
	return outside


func _ready() -> void:
	var movement = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/movement/on_foot.json"))
	demand(movement is Dictionary and float(movement.get("step", {}).get("height", 0)) >= 0.06,
			"post threshold exceeds walk step")
	for key: String in SIZE:
		var near_count := inspect(key, false)
		var far_count := inspect(key, true)
		if near_count and far_count:
			demand(far_count < near_count, key + " far reduction")
	print("FOB_COMMAND: PASS" if faults == 0 else "FOB_COMMAND: FAIL (%d)" % faults)
	get_tree().quit(0 if faults == 0 else 1)
