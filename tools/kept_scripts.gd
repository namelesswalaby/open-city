extends SceneTree
## The kept city keeps a square whose buildings carry the block scenes' own scripts: windows lit at night
## (core/blocks/night_glass.gd), a glowing sign (glow.gd) and a piece that stands at its own height (stand_at.gd).
##
##     godot --headless --path . -s tools/kept_scripts.gd [-- --keptscripts-break=refused | --keptscripts-break=dark]
##
## The pieces of three real blocks are made as the game makes them (core/block_scene.gd) and stood as built. The kept city reads them
## (core/baked.gd _read_nodes) and puts them back, all at once (_put_nodes) and a slice at a time (put_begin, put_more): a first
## and a second visit. A frame later both must be the pieces as built:
##   1. kept at all (before 2026-12-23: "a node with a script", and the square built live at every visit);
##   2. every mesh, surface, material and place the build's own (core/baked.gd signature: the lit panes among them, corner by corner);
##   3. as many panes found and lit, and as many surfaces glowing, as built; some of each;
##   4. no copy of a lit mesh in the records: they name the model's own.
## --keptscripts-break=refused (any script refuses, as before) and =dark (a kept script does not do its work again) must FAIL.
## The host and a guest build and keep their squares with this same code; no network is involved.
## laid_ground.gd reads the real land, so the game's own check holds it (the sweep's kept_oxgate).
## Ends with KEPT_SCRIPTS: PASS or FAIL.

const TAKEN := [["oxgate_edge_e3", "res://core/blocks/night_glass.gd"], ["oxgate_gorge_stair", "res://core/blocks/stand_at.gd"],
	["motel", "res://core/blocks/glow.gd"]]

var fails: Array = []


func _initialize() -> void:
	await process_frame
	var Baked = load("res://core/baked.gd")
	var BlockScene = load("res://core/block_scene.gd")
	var mods = root.get_node_or_null("Mods")
	if mods == null:
		_fail("no Mods autoload")
		return _end()
	var city := Node.new()
	var cs := GDScript.new()
	cs.source_code = "extends Node\nvar broken_things := {}\nvar ways = null\nvar _wire_mats := {}\n"
	cs.reload()
	city.set_script(cs)
	root.add_child(city)

	var built := Node3D.new()
	built.name = "Built"
	built.position = Vector3(1200, 3, -700)      # (away from nought: lit panes are chosen by where they stand)
	root.add_child(built)
	for t: Array in TAKEN:
		var block: Dictionary = BlockScene.read(mods.dir_of("base").path_join("blocks/%s.tscn" % t[0]))
		if block.is_empty():
			_fail("no block %s" % t[0])
			continue
		var made: Array = BlockScene.pieces(block)       # (the game's own way: core/city.gd, _stand_pieces)
		var here := Node3D.new()                     # (one square each, side by side)
		here.name = str(t[0])
		here.position = Vector3(100.0 * built.get_child_count(), 0, 0)
		var has := false
		for m: Array in made:
			has = has or _first(m[1], t[1]) != null
			m[1].transform = Transform3D(m[0]["basis"], Vector3(m[0]["pos"][0], m[0]["pos"][1], m[0]["pos"][2]))
			here.add_child(m[1], true)
		built.add_child(here)
		if not has:
			_fail("%s has no piece with %s" % t)
	if fails.size() > 0:
		return _end()
	for i in 3:
		await process_frame
	var want := _facts(built, "built")
	for key in ["panes", "lit", "glow", "stands"]:
		if int(want[key]) == 0:
			_fail("nothing as built has any %s (the check checks nothing)" % key)
	var from := built
	for label: String in ["first", "second"]:
		var got = Baked._read_nodes(city, Vector2i.ZERO, from, from.get_children())
		if got is String:
			_fail("%s visit: the kept city refuses the pieces: %s" % [label, got])
			break
		var bytes := var_to_bytes(got[0])
		for rec: Dictionary in got[0]:
			if rec.has("made"):
				_fail("%s visit: %s is kept as a mesh of its own, not by its model's name" % [label, rec["name"]])
		var back := Node3D.new()
		back.name = label.capitalize()
		back.position = built.position
		root.add_child(back)
		if label == "first":
			Baked._put_nodes(city, bytes_to_var(bytes), {}, back)
		else:
			var job: Dictionary = Baked.put_begin(bytes_to_var(bytes), back)
			while not Baked.put_more(city, job, 500):
				await process_frame
		for i in 3:
			await process_frame
		var now := _facts(back, "%s visit, %d records, %d bytes" % [label, got[0].size(), bytes.size()])
		for key in want:
			if now[key] != want[key]:
				_fail("%s visit: %s %s, built %s" % [label, key, now[key], want[key]])
		var d: String = Baked.differ(Baked.signature(built.get_children()), Baked.signature(back.get_children()))
		if d != "":
			_fail("%s visit differs from the build: %s" % [label, d.left(400)])
		from = back
	_end()


func _first(n: Node, path: String) -> Node:
	if n.get_script() != null and n.get_script().resource_path == path:
		return n
	for ch in n.get_children():
		var got := _first(ch, path)
		if got != null:
			return got
	return null


func _facts(block: Node3D, label: String) -> Dictionary:
	var out := {"panes": 0, "lit": 0, "glow": 0, "stands": 0, "nodes": 0}
	var stack: Array = [block]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		out["nodes"] += 1
		stack.append_array(n.get_children())
		if n is MeshInstance3D and n.mesh != null:
			for s in n.mesh.get_surface_count():
				var m: Material = n.get_active_material(s)
				if m is ShaderMaterial and m.shader.code.contains("oc_night * COLOR.r"):
					out["panes"] += 1
					for c: Color in n.mesh.surface_get_arrays(s)[Mesh.ARRAY_COLOR]:
						if c.r > 0.5:
							out["lit"] += 1
				elif m is StandardMaterial3D and m.emission_enabled:
					out["glow"] += 1
				elif m is ShaderMaterial and float(_num(m.get_shader_parameter("glow_power"))) > 0.0:
					out["glow"] += 1
		if n is Node3D and n.get_parent() != null and n.get_parent().get_parent() == block:
			out["stands"] += int(absf(n.global_position.y - block.global_position.y) > 0.01)
	print("KEPT_SCRIPTS: %s: %s" % [label, out])
	return out


func _num(v) -> float:
	return float(v) if v is float or v is int else 0.0


func _fail(why: String) -> void:
	fails.append(why)
	print("KEPT_SCRIPTS: not so: ", why)


func _end() -> void:
	print("KEPT_SCRIPTS: ", "PASS" if fails.is_empty() else "FAIL (%d)" % fails.size())
	quit(0 if fails.is_empty() else 1)
