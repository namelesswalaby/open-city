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
const HeldWater := preload("res://core/held_water.gd")
const Dry := preload("res://core/dry.gd")
const NightGlass := preload("res://core/blocks/night_glass.gd")
static var _white_break := "--painted-break=white" in OS.get_cmdline_user_args()    # (tools/painted.gd's fault: painted buildings are white boxes far off)
static var _far_break := "--far-break" in OS.get_cmdline_user_args()     # (tools/painted_night.gd's fault: no far version, as before item 810)

static var _packed: Dictionary = {}     # a block scene's path -> its PackedScene, once pieces() has needed it
static var _asked: Dictionary = {}      # a block scene's path -> the name its threaded load was asked under ("" if the asking failed): out on Godot's loading threads (item 38)
## How the block scenes were read: "thread" by Godot's threaded loading (request()), "main" by
## pieces() on the main thread, "fallback" sent to a thread that failed and read again on the
## main thread, "waited" pieces() wanting one still on its way, "far_main" a far model (attach_far)
## read from the disk on the main thread.
static var stats := {"asked": 0, "thread": 0, "main": 0, "main_ms": 0.0, "fallback": 0, "fallback_ms": 0.0, "waited": 0, "far_main": 0, "far_main_ms": 0.0}
## The far models of each block scene's pieces (noted by read()), asked of the loading threads with
## the scene and then held, as the scenes are: read inside one piece of pieces_more, from a disk that
## had not given it yet, one piece took 84 ms and no slice could cut it (Piece 7 B).
static var _far_of: Dictionary = {}     # a block scene's path -> {far file: true}
static var _far_asked: Dictionary = {}  # a far file out on the loading threads
static var _far_held: Dictionary = {}   # a far file -> its PackedScene
static var _farload_break := "--farload-break" in OS.get_cmdline_user_args()    # (tools/build_tail.gd's fault: far models not asked for, read on the main thread as before)


## Starts loading a block's scene on Godot's loading threads, the first time a square of it
## is begun (core/city.gd), so that pieces() finds it ready. Mods.models_on_main (--models=main)
## turns it off; Mods.models_fault (--models-fault) takes every one as refused by the loading
## threads, so every one must fall back to the main thread.
static func request(block: Dictionary) -> void:
	if not block.has("scene") or block.get("pieces", []).is_empty():
		return
	var path := str(block["scene"])
	if Mods.models_on_main:
		return
	if not Mods.models_fault and not _far_break and not _farload_break:
		for far: String in _far_of.get(path, {}):
			if not _far_held.has(far) and not _far_asked.has(far) and ResourceLoader.load_threaded_request(far, "PackedScene") == OK:
				_far_asked[far] = true
	if _packed.has(path) or _asked.has(path):
		return
	stats["asked"] += 1
	if Mods.models_fault:
		_asked[path] = ""                # (as if the loading threads refused it)
		return
	_asked[path] = path if ResourceLoader.load_threaded_request(path, "PackedScene") == OK else ""


## True when pieces() can have this block's scene without loading or waiting: loaded, never
## asked for, or back from the loading threads (taken in here).
static func ready(block: Dictionary) -> bool:
	var path := str(block.get("scene", ""))
	for far: String in _far_of.get(path, {}):
		if _far_asked.has(far):
			if ResourceLoader.load_threaded_get_status(far) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				return false
			_take_far(far)
	if not _asked.has(path):
		return true
	var name: String = _asked[path]
	if name != "" and ResourceLoader.load_threaded_get_status(name) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		return false
	_take(path)
	return true


## A city can close before the next building step collects its threaded loads.
## Pair each successful request with a get, keeping the results for a return to title.
static func finish_requests() -> void:
	for path: String in _far_asked.keys():
		_take_far(path)
	for path: String in _asked.keys():
		var name: String = _asked[path]
		_asked.erase(path)
		if name == "" or ResourceLoader.load_threaded_get_status(name) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
			continue
		var got := ResourceLoader.load_threaded_get(name) as PackedScene
		if got != null:
			_packed[path] = got
			stats["thread"] += 1


## Takes a far model back from the loading threads (waiting if it is not done); one that failed there
## is left for far_copy to read.
static func _take_far(far_path: String) -> void:
	_far_asked.erase(far_path)
	var got := ResourceLoader.load_threaded_get(far_path) as PackedScene
	if got != null:
		_far_held[far_path] = got


## Takes a scene back from the loading threads (waiting if it is not done); one that failed
## there is loaded here, on the main thread.
static func _take(path: String) -> void:
	var name: String = _asked[path]
	_asked.erase(path)
	var got: PackedScene = null
	if name != "" and ResourceLoader.load_threaded_get_status(name) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		got = ResourceLoader.load_threaded_get(name) as PackedScene
	if got != null:
		_packed[path] = got
		stats["thread"] += 1
		return
	var began := Time.get_ticks_usec()
	_packed[path] = load(path) as PackedScene
	stats["fallback"] += 1
	stats["fallback_ms"] += (Time.get_ticks_usec() - began) / 1000.0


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
	if top.has_meta("lamps_out"): block["lamps_out"] = top.get_meta("lamps_out")      # item 839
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
		elif child.get_class() == "Node3D" and child.get_script() == null and child.scene_file_path == "" and not child.has_meta("dry"):
			_gather(top, child, here, block)       # a folder
		else:
			_piece(top, child, here, block)


static func _piece(top: Node3D, node: Node3D, at: Transform3D, block: Dictionary) -> void:
	block["pieces"].append({"path": top.get_path_to(node), "id": str(node.name), "pos": [at.origin.x, at.origin.y, at.origin.z], "basis": at.basis})
	if node.scene_file_path != "":
		var far_file := _far_path(node.scene_file_path)
		if ResourceLoader.exists(far_file, "PackedScene"):
			if not _far_of.has(block["scene"]):
				_far_of[block["scene"]] = {}
			_far_of[block["scene"]][far_file] = true
	var pad = _meta(node, "pad", null)
	if node is Light3D or (pad is bool and not pad) or node.has_meta("dry"):
		return                                   # (item 354: a dry box is a sealed volume, not a building)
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
	# A painted model's first surface is a white sheet with its picture on it: far off and on the paper map it wears the mean colour
	# of its outside walls, worked out when mods/base/painted.json is written (tools/make_painted_json.py).
	var mean := str(NightGlass.painted(node.scene_file_path.get_file().get_basename()).get("color", ""))
	if mean != "" and not _white_break:
		colour = Color.from_string(mean, colour)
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
	var job := pieces_begin(block)
	while not pieces_more(job, 1 << 40):
		pass
	return job["out"]


## pieces() over several frames (item 60: the police station's pieces were 12 to 27 ms in one
## frame): pieces_begin, then pieces_more until it is true, each call doing parts (the scene
## made, then one piece a part) until `usec` has gone (at least one). job["out"] is the list.
static func pieces_begin(block: Dictionary) -> Dictionary:
	return {"block": block, "top": null, "next": 0, "out": [],
		"done": not block.has("scene") or block.get("pieces", []).is_empty()}


static func pieces_more(job: Dictionary, usec: int) -> bool:
	var began := Time.get_ticks_usec()
	while not job["done"]:
		var block: Dictionary = job["block"]
		if job["top"] == null:
			var path := str(block["scene"])
			if _asked.has(path):
				stats["waited"] += 1
				_take(path)
			if not _packed.has(path):            # kept: read() lets go of it, and loading it again from the disk each time a block is built cost a frame of hundreds of ms (Iteration 158, A7)
				var t := Time.get_ticks_usec()
				_packed[path] = load(path) as PackedScene
				stats["main"] += 1
				stats["main_ms"] += (Time.get_ticks_usec() - t) / 1000.0
			var packed: PackedScene = _packed[path]
			if packed == null:
				job["done"] = true
				break
			job["top"] = packed.instantiate()
		else:
			var list: Array = block["pieces"]
			var entry: Dictionary = list[int(job["next"])]
			job["next"] = int(job["next"]) + 1
			var node := (job["top"] as Node).get_node_or_null(entry["path"]) as Node3D
			if node != null:
				node.get_parent().remove_child(node)
				node.owner = null
				Look.convert(node, {}, true)
				if node.scene_file_path != "":     # (item 810: a painted model's windows at night, and its far version)
					NightGlass.paint_windows(node, node.scene_file_path.get_file().get_basename())
					attach_far(node, node.scene_file_path)
				if node.has_meta("wall_tint"):   # (item 809: this copy of a painted model in its own wall colour, one material shared)
					Look.wall_tint(node, Color.from_string(str(node.get_meta("wall_tint")), Color.WHITE) if node.get_meta("wall_tint") is String else node.get_meta("wall_tint"))
				_mark_grinds(node)
				job["out"].append([entry, node])
			if int(job["next"]) >= list.size():
				(job["top"] as Node).free()
				job["top"] = null
				job["done"] = true
		if usec <= 0 or Time.get_ticks_usec() - began >= usec:
			break
	return job["done"]


## The parts of a painted model that are its room, not its outside (core/square_fade.gd keeps them unseen while a square fades in).
const ROOMS := ["inside", "hall"]
static var _room_break := "--room-fade-break" in OS.get_cmdline_user_args()    # (the fault again: walls half see-through, the room showing through them)


## Item 810: where a model file has a `<name>_far` beside it (art/lib/oc_painter.py's far_model:
## four pictures on plain boxes), a copy of the far one is put inside `node` (a copy of the model,
## wearing the game's look) and takes over past the distance mods/base/painted.json sets (the
## model's "far_at", else "far" "at"). Godot's visibility ranges do the switch on the drawing
## thread, so it costs the game nothing a frame: the far meshes fade in across a margin either side
## of that distance, over the near ones, which stay solid and go once the far are whole. (Until
## 2026-12-22 both faded, and for 24 m every building stood half see-through with its rooms showing:
## walaby, from the helicopter: "I see the interiors of homes because theres no walls".) Every mesh of both is given the same box (custom_aabb, the
## two models' boxes together), because the distance is measured to a box's middle: one distance
## for both, so they can never both be out (a gap) nor swap back and forth (a flicker).
## Returns the far copy, or null when there is none.
static func attach_far(node: Node3D, model_path: String) -> Node3D:
	if _far_break or node.has_node("Far"):
		return null
	var far_path := _far_path(model_path)
	var near: Array = node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		near.append(node)
	var far := far_copy(far_path)
	if far == null:
		return null
	var name := model_path.get_file().get_basename()
	var data := NightGlass.painted(name)
	var defaults := NightGlass.far_defaults()
	var at := float(data.get("far_at", defaults.get("at", 160.0)))
	var margin := float(data.get("far_margin", defaults.get("margin", 12.0)))
	node.add_child(far)
	var far_meshes: Array = far.find_children("*", "MeshInstance3D", true, false)
	if far is MeshInstance3D:
		far_meshes.append(far)
	var box := AABB()
	var first := true
	for mi: MeshInstance3D in near + far_meshes:
		if mi.mesh == null:
			continue
		var part: AABB = _within(mi, node) * mi.mesh.get_aabb()
		box = part if first else box.merge(part)
		first = false
	for mi: MeshInstance3D in near + far_meshes:
		mi.custom_aabb = _within(mi, node).affine_inverse() * box
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	for mi: MeshInstance3D in near:
		if _room_break:
			mi.visibility_range_end = at
			mi.visibility_range_end_margin = margin
			continue
		mi.visibility_range_end = at + margin + 0.5        # (solid until the far one is whole: a wall that fades is a wall you see the furniture through)
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	for mi: MeshInstance3D in far_meshes:
		mi.visibility_range_begin = at
		mi.visibility_range_begin_margin = margin
	return far


static func _far_path(model_path: String) -> String:
	return model_path.get_basename() + "_far." + model_path.get_extension()


## A copy of a far model wearing the game's look and its lit windows, named "Far" and holding the
## metadata "far_path" (the kept city makes it again from that file: core/baked.gd, item 817);
## null when there is no such file. Its distances and box are attach_far's to set.
static func far_copy(far_path: String) -> Node3D:
	var far: Node3D = null
	if ResourceLoader.exists(far_path, "PackedScene"):
		if _far_asked.has(far_path):
			_take_far(far_path)
		if not _far_held.has(far_path):
			var began := Time.get_ticks_usec()
			_far_held[far_path] = load(far_path) as PackedScene
			stats["far_main"] += 1
			stats["far_main_ms"] += (Time.get_ticks_usec() - began) / 1000.0
		var packed: PackedScene = _far_held[far_path]
		far = packed.instantiate() as Node3D if packed else null
	elif FileAccess.file_exists(far_path):
		far = Mods.model(far_path)
	if far == null:
		return null
	Look.convert(far, {}, true)
	NightGlass.paint_windows(far, far_path.get_file().get_basename())
	far.name = "Far"
	far.set_meta("far_path", far_path)
	return far


## A node given the metadata "grind" in the editor (an Array of polylines, each an Array of
## Vector3 in that node's own space) is an edge a board grinds (core/skate.gd).
## Since item 107, a node with the metadata "sluice" (a sluice's id) follows that sluice
## (core/sluice.gd): it goes in the group "sluice_followers". Since item 154, a node whose name
## begins "mill_" goes in "drive_parts", for a mill's drive to find (core/blocks/mill_drive.gd);
## since P55, one beginning "quarry_" too (core/blocks/quarry_drive.gd).
## Since P43, a MeshInstance3D with the metadata "water_level" holds water at its sheet's height
## (core/held_water.gd). Since item 354, a node with the metadata "dry" is a sealed volume, never water
## (core/dry.gd): a plain Node3D with it is placed as a piece (not read as a folder), and none is a building.
static func _mark_grinds(node: Node) -> void:
	if node.has_meta("grind"):
		node.add_to_group("grinds")
	if node.has_meta("sluice"):
		node.add_to_group("sluice_followers")
	if node.has_meta("water_level") and node is MeshInstance3D:
		HeldWater.hold(node)                     # (P43: a sheet of water held above the map's, a mill's pool: core/held_water.gd)
	if node.has_meta("dry") and node is Node3D:
		Dry.hold(node)                           # (item 354: a sealed volume, never water: core/dry.gd)
	if String(node.name).begins_with("mill_") or String(node.name).begins_with("quarry_"):
		node.add_to_group("drive_parts")         # (item 154: a mill drive turns the ones it knows by name, core/blocks/mill_drive.gd; P55, the quarry's, core/blocks/quarry_drive.gd)
	for c in node.get_children():
		if not c.has_meta("far_path"):           # (a far version has no parts to grind or drive, and comes back from a kept file without them)
			_mark_grinds(c)
