extends SceneTree
## Development tool (pool P78): every model in mods/base/models/, measured as the game imports it.
##     godot --headless --path . --script tools/model_audit.gd -- --out=<file.json>
## For each .glb: its triangles, the triangles of its farthest level of detail (Godot's importer
## makes the levels, `meshes/generate_lods` in each .import; a mesh it cannot thin keeps one),
## and its solids (the StaticBody3D / CollisionShape3D the importer makes of a '-colonly' or
## '-convcolonly' object). Writes one JSON object; tools/model_audit.py reads it, finds where
## each model is used on the map and gives the verdicts.

func _init() -> void:
	var out := "user://model_audit.json"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out = a.substr(6)
	var dir := "res://mods/base/models/"
	var names: Array = []
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".glb"):
			names.append(f)
	names.sort()
	var result := {}
	for f in names:
		var ps = load(dir + f)
		if not ps is PackedScene:
			result[f.get_basename()] = {"error": "not a scene"}
			continue
		var root: Node = ps.instantiate()
		var m := {"tris": 0, "far_tris": 0, "meshes": 0, "meshes_no_lod": 0, "solids": 0, "solid_tris": 0}
		_walk(root, m)
		result[f.get_basename()] = m
		root.free()
	var fa := FileAccess.open(out, FileAccess.WRITE)
	fa.store_string(JSON.stringify(result, " "))
	fa.close()
	print("MODELAUDIT measured %d models into %s" % [result.size(), out])
	quit(0)


func _walk(n: Node, m: Dictionary) -> void:
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
		var mesh: Mesh = (n as MeshInstance3D).mesh
		m["meshes"] += 1
		var any_lod := false
		for s in mesh.get_surface_count():
			var d: Dictionary = RenderingServer.mesh_get_surface(mesh.get_rid(), s)
			var arrays := mesh.surface_get_arrays(s)
			var idx = arrays[Mesh.ARRAY_INDEX]
			var t := 0
			if idx != null and idx.size() > 0:
				t = idx.size() / 3
			else:
				t = (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() / 3
			m["tris"] += t
			var lods: Array = d.get("lods", [])
			if lods.is_empty():
				m["far_tris"] += t
			else:
				any_lod = true
				# Each lod is {"edge_length": f, "index_data": PackedByteArray}; the last is the farthest.
				var bytes: PackedByteArray = lods[lods.size() - 1].get("index_data", PackedByteArray())
				var per := 2 if int(d.get("vertex_count", 0)) <= 65535 else 4
				m["far_tris"] += bytes.size() / per / 3
		if not any_lod:
			m["meshes_no_lod"] += 1
	if n is CollisionShape3D:
		m["solids"] += 1
		var sh: Shape3D = (n as CollisionShape3D).shape
		if sh is ConcavePolygonShape3D:
			m["solid_tris"] += (sh as ConcavePolygonShape3D).get_faces().size() / 3
		elif sh is ConvexPolygonShape3D:
			m["solid_tris"] += (sh as ConvexPolygonShape3D).points.size()
		else:
			m["solid_tris"] += 12
	for c in n.get_children():
		_walk(c, m)
