extends RefCounted
## Blocks that are Godot scenes.
##
## A block of town can be a scene in a mod's blocks/ folder, made in the editor from models
## and the marker nodes in core/blocks/ (block.gd says what can go in one). This script
## reads such a scene into the same description a block data file gives, so the rest of the
## city (the level ground under buildings, the far view, the map, turning a block, waking
## and putting away its things) treats both alike. A scene wins over a data file of the
## same name.
##
## What a scene adds to the description:
##   "scene"     the scene's path
##   "pieces"    everything in it that just stands there (a model, a mesh, a light), each
##               { "path": where it is in the scene, "id": its name, "pos": [x, y, z],
##                 "basis": how it is turned }. The city copies each out of the scene and
##               stands it on the land (see pieces()).
## and each piece 3 m or more across (or with the metadata "pad") is also listed under
## "buildings" with "piece": true, so that it gets level ground and a box in the far view.
## Nothing is drawn for such an entry: the piece is the building.

const Look := preload("res://core/look.gd")

static var _packed: Dictionary = {}     # a block scene's path -> its PackedScene, once pieces() has needed it


## The table of blocks with every mod's block scenes added: "mod:name" -> description.
static func merge(blocks: Dictionary) -> Dictionary:
	var out: Dictionary = blocks.duplicate()
	var told := false
	for m in Mods.mods:
		var dir := str(m["dir"]).path_join("blocks")
		if not DirAccess.dir_exists_absolute(dir):
			continue
		var files: Array = Array(DirAccess.get_files_at(dir))
		files.sort()
		for f: String in files:
			if f.get_extension() != "tscn":
				continue
			var missing := _not_imported(dir.path_join(f))
			if not missing.is_empty() and not told:
				told = true
				print("IMPORT NEEDED: %s is assembled from models Godot has not imported yet (%s). Open the project in the editor once, or run  godot --headless --path . --import  and start again. Until then that block is missing its buildings and Godot's own errors follow." % [dir.path_join(f), ", ".join(missing)])
			var block := read(dir.path_join(f))
			if not block.is_empty():
				out["%s:%s" % [m["id"], f.get_basename()]] = block
	return out


## The models a block scene is assembled from that Godot has not imported: a copy of the
## project that was never opened in the editor has none of them (the game runs straight
## from a download in every other way, so this is said in plain words, once).
static func _not_imported(path: String) -> Array:
	var missing: Array = []
	if not OS.has_feature("editor"):      # a build carries its models ready-made in its pack
		return missing
	var text := FileAccess.get_file_as_string(path)
	var find := RegEx.new()
	find.compile("path=\"(res://[^\"]+\\.(?:glb|gltf))\"")
	for hit in find.search_all(text):
		var model := hit.get_string(1)
		var made := ConfigFile.new()
		if made.load(model + ".import") != OK or not FileAccess.file_exists(str(made.get_value("remap", "path", ""))):
			missing.append(model.get_file())
	return missing


## One block scene as a description. Empty if it cannot be read.
static func read(path: String) -> Dictionary:
	var packed := load(path) as PackedScene
	if packed == null:
		push_warning("BlockScene: could not read %s" % path)
		return {}
	var top := packed.instantiate() as Node3D
	if top == null:
		push_warning("BlockScene: the root of %s is not a Node3D" % path)
		return {}
	var block: Dictionary = top.block_data() if top.has_method("block_data") else {"name": str(top.name)}
	block["scene"] = path
	for list in ["buildings", "entities", "paint", "lamps", "pieces"]:
		if not block.has(list):
			block[list] = []
	if not block.has("paths"):
		block["paths"] = {}
	_gather(top, top, Transform3D.IDENTITY, block)
	top.free()
	return block


static func _gather(top: Node3D, parent: Node, at: Transform3D, block: Dictionary) -> void:
	for child in parent.get_children():
		if not child is Node3D:
			continue
		var here: Transform3D = at * (child as Node3D).transform
		if child.has_method("block_item"):
			var item: Dictionary = child.block_item(here)
			block[item["list"]].append(item["data"])
		elif child is Path3D:
			var points: Array = []
			var curve: Curve3D = child.curve
			for i in (curve.point_count if curve else 0):
				var p: Vector3 = here * curve.get_point_position(i)
				points.append([p.x, p.y, p.z])
			block["paths"][str(child.name).to_lower()] = points
		elif child.get_class() == "Node3D" and child.get_script() == null and child.scene_file_path == "":
			_gather(top, child, here, block)       # a folder
		else:
			_piece(top, child, here, block)


static func _piece(top: Node3D, node: Node3D, at: Transform3D, block: Dictionary) -> void:
	block["pieces"].append({"path": top.get_path_to(node), "id": str(node.name), "pos": [at.origin.x, at.origin.y, at.origin.z], "basis": at.basis})
	var pad = _meta(node, "pad", null)
	if node is Light3D or (pad is bool and not pad):
		return
	var box := AABB()
	var first := true
	var colour := Color(0.6, 0.57, 0.52)
	var meshes: Array = node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		meshes.append(node)
	for m: MeshInstance3D in meshes:
		if m.mesh == null:
			continue
		var part: AABB = (at * _within(m, node)) * m.get_aabb()
		box = part if first else box.merge(part)
		if first and m.mesh.get_surface_count() > 0 and m.mesh.surface_get_material(0) is BaseMaterial3D:
			colour = m.mesh.surface_get_material(0).albedo_color
		first = false
	if first or not (pad is String or minf(box.size.x, box.size.z) >= 3.0):
		return
	var middle := box.get_center()
	block["buildings"].append({
		"id": str(node.name), "piece": true, "pos": [middle.x, at.origin.y, middle.z],
		"size": [box.size.x, float(_meta(node, "height", box.end.y - at.origin.y)), box.size.z],
		"color": "#" + Color.from_string(str(_meta(node, "far_color", "")), colour).to_html(false),
		"pad": pad if pad is String else true, "walk_in": bool(_meta(node, "walk_in", false)),
		"windows": false, "detail": false, "footing": false})


static func _meta(node: Node, key: String, fallback):
	return node.get_meta(key) if node.has_meta(key) else fallback


## Where a node is, seen from one of the nodes it is inside.
static func _within(n: Node3D, root: Node3D) -> Transform3D:
	var x := Transform3D.IDENTITY
	var at: Node = n
	while at != root and at is Node3D:
		x = (at as Node3D).transform * x
		at = at.get_parent()
	return x


## A fresh copy of each piece of a block scene, taken out of the scene and wearing the
## game's look: [[its entry in "pieces", the node], ...]. The caller places and keeps them.
static func pieces(block: Dictionary) -> Array:
	var out: Array = []
	if not block.has("scene") or block.get("pieces", []).is_empty():
		return out
	var path := str(block["scene"])
	if not _packed.has(path):            # kept: read() lets go of it, and loading it again from the disk each time a block is built cost a frame of hundreds of ms (Iteration 158, A7)
		_packed[path] = load(path) as PackedScene
	var packed: PackedScene = _packed[path]
	if packed == null:
		return out
	var top := packed.instantiate()
	for entry in block["pieces"]:
		var node := top.get_node_or_null(entry["path"]) as Node3D
		if node == null:
			continue
		node.get_parent().remove_child(node)
		node.owner = null
		Look.convert(node, {}, true)
		out.append([entry, node])
	top.free()
	return out
