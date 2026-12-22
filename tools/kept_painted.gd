extends SceneTree
## Item 817: the kept city keeps painted buildings, their lit windows and their far versions.
##
##     godot --headless --path . -s tools/kept_painted.gd [-- --keptpaint-break=lit | --keptpaint-break=far]
##
## Each painted model is placed as a block scene's piece is (core/block_scene.gd pieces_more: the
## imported model's copy, Look.convert, NightGlass.paint_windows, attach_far, its wall tint), under
## a block's root. The kept city reads the block (core/baked.gd _read_nodes), the records go through
## bytes as a square's file does, and it is put back (_put_nodes): a first visit. That copy is read
## and put back again: a second visit. Both must be the block as built:
##   1. kept at all (before item 817 a lit surface was "a material nobody can name" and the whole
##      block was refused, built again at every visit);
##   2. paint: each surface the very material it was built with (the shared look, or the lit one);
##   3. lit windows: as many lit surfaces as built, each reading the window mask at night;
##   4. wall tint: each mesh's own;
##   5. one version at a time: past the switch's margin only the far meshes are drawn, inside it
##      only the near; every mesh of both the same box (core/block_scene.gd attach_far);
##   6. the second visit's signature (core/baked.gd signature) is the first's and the build's.
## The models: kit_shopfront_wide_b_painted (lit windows, mods/base/painted.json) and
## oxgate_bank_tower_painted (a far version); no model has both yet, so the bank is also given the
## shopfront's windows here, as a model with both would have them.
## --keptpaint-break=lit names no lit material (as before 817) and must FAIL; --keptpaint-break=far
## keeps no distances or box (as before 817) and must FAIL.
## The host and a guest build and keep their squares with this same code; no network is involved.
## Ends with KEPT_PAINTED: PASS or FAIL.

const MODELS := ["kit_shopfront_wide_b_painted", "oxgate_bank_tower_painted"]
const TINT := Color(0.62, 0.18, 0.12)

var fails: Array = []


func _initialize() -> void:
	await process_frame
	var Look = load("res://core/look.gd")
	var Baked = load("res://core/baked.gd")
	var BlockScene = load("res://core/block_scene.gd")
	var NightGlass = load("res://core/blocks/night_glass.gd")
	var mods = root.get_node_or_null("Mods")
	if mods == null:
		_fail("no Mods autoload")
		return _end()
	var dir: String = mods.dir_of("base")
	var shop_lit = NightGlass.painted("kit_shopfront_wide_b_painted").get("lit")
	if not (shop_lit is Dictionary):
		_fail("the shopfront has no lit windows in painted.json")
		return _end()
	NightGlass._read_painted()
	NightGlass._painted_data["oxgate_bank_tower_painted"] = NightGlass.painted("oxgate_bank_tower_painted").duplicate()
	NightGlass._painted_data["oxgate_bank_tower_painted"]["lit"] = shop_lit

	var city := Node.new()
	var cs := GDScript.new()
	cs.source_code = "extends Node\nvar broken_things := {}\n"
	cs.reload()
	city.set_script(cs)
	root.add_child(city)

	# The block as built.
	var built := Node3D.new()
	built.name = "Built"
	root.add_child(built)
	var pieces: Array = []
	for i in MODELS.size():
		var path := dir.path_join("models/%s.glb" % MODELS[i])
		var packed := load(path) as PackedScene
		if packed == null:
			_fail("%s is not imported" % path)
			continue
		var node := packed.instantiate() as Node3D
		node.position = Vector3(40.0 * i, 0, 0)
		Look.convert(node, {}, true)
		NightGlass.paint_windows(node, node.scene_file_path.get_file().get_basename())
		BlockScene.attach_far(node, node.scene_file_path)
		Look.wall_tint(node, TINT)
		built.add_child(node)
		pieces.append(node)
	if pieces.size() != MODELS.size():
		return _end()
	var want := _facts(built, "built")
	if int(want["lit"]) == 0:
		_fail("nothing was lit as built (the check checks nothing)")
	if int(want["far"]) == 0:
		_fail("no far version was attached as built (the check checks nothing)")

	# First visit, then a second from the first.
	var first = _visit(Baked, city, built, "first")
	if first == null:
		return _end()
	var second = _visit(Baked, city, first, "second")
	if second == null:
		return _end()
	for pair in [[first, "first"], [second, "second"]]:
		var got := _facts(pair[0], pair[1])
		for key in ["surfaces", "lit", "tints", "far", "ranges"]:
			if got[key] != want[key]:
				_fail("%s visit: %s %s, built %s" % [pair[1], key, got[key], want[key]])
		_one_at_a_time(pair[0], pair[1])
	var d1: String = Baked.differ(Baked.signature(built.get_children()), Baked.signature(first.get_children()))
	var d2: String = Baked.differ(Baked.signature(first.get_children()), Baked.signature(second.get_children()))
	print("KEPT_PAINTED: signature built/first: %s; first/second: %s" % [d1 if d1 != "" else "same", d2 if d2 != "" else "same"])
	if d1 != "":
		_fail("the first visit differs from the build: %s" % d1)
	if d2 != "":
		_fail("the second visit differs from the first: %s" % d2)
	_end()


## Read `block` as the kept city does, through bytes, and put it back under a new root.
func _visit(Baked, city: Node, block: Node3D, label: String):
	var got = Baked._read_nodes(city, Vector2i(0, 0), block, block.get_children())
	if got is String:
		_fail("%s visit: the kept city refuses the block: %s" % [label, got])
		return null
	var recs = bytes_to_var(var_to_bytes(got[0]))
	var back := Node3D.new()
	back.name = label.capitalize()
	root.add_child(back)
	Baked._put_nodes(city, recs, {}, back)
	print("KEPT_PAINTED: %s visit: %d records kept and put back" % [label, recs.size()])
	return back


## What the block shows: each mesh's surfaces' materials (by identity), how many are lit, the
## tints, how many far versions, and each mesh's distances and box.
func _facts(block: Node3D, label: String) -> Dictionary:
	var surfaces: Array = []
	var lit := 0
	var tints: Array = []
	var ranges: Array = []
	var far := 0
	for mi: MeshInstance3D in block.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m := mi.get_active_material(s)
			surfaces.append(m.get_instance_id() if m else 0)
			if m is ShaderMaterial and m.shader.code.contains("oc_window_light") and m.get_shader_parameter("lit_mask") != null:
				lit += 1
		tints.append(var_to_str(mi.get_instance_shader_parameter("wall_tint")))
		ranges.append([mi.visibility_range_begin, mi.visibility_range_begin_margin, mi.visibility_range_end, mi.visibility_range_end_margin, mi.visibility_range_fade_mode, var_to_str(mi.global_transform * mi.custom_aabb)])
	for n in block.find_children("Far", "", true, false):
		far += 1
	print("KEPT_PAINTED: %s: %d surfaces, %d lit, %d far versions, %d meshes" % [label, surfaces.size(), lit, far, ranges.size()])
	return {"surfaces": surfaces, "lit": lit, "tints": tints, "far": far, "ranges": ranges}


## Past the switch only the far meshes are drawn, inside it only the near; the same box for all.
func _one_at_a_time(block: Node3D, label: String) -> void:
	for piece: Node3D in block.get_children():
		var far := piece.get_node_or_null("Far")
		if far == null:
			continue
		var far_meshes: Array = far.find_children("*", "MeshInstance3D", true, false)
		var near: Array = []
		for mi: MeshInstance3D in piece.find_children("*", "MeshInstance3D", true, false):
			if not far.is_ancestor_of(mi):
				near.append(mi)
		var box = null
		var at := 0.0
		var margin := 0.0
		for mi: MeshInstance3D in far_meshes:
			at = maxf(at, mi.visibility_range_begin)
			margin = maxf(margin, mi.visibility_range_begin_margin)
		if at <= 0.0:
			_fail("%s visit, %s: the far version has no distance to begin at" % [label, piece.name])
			continue
		for d in [at - margin - 1.0, at + margin + 1.0]:
			var n_on := 0
			var f_on := 0
			for mi: MeshInstance3D in near:
				n_on += int(_drawn(mi, d))
			for mi: MeshInstance3D in far_meshes:
				f_on += int(_drawn(mi, d))
			print("KEPT_PAINTED: %s visit, %s at %.0f m: %d of %d near and %d of %d far drawn" % [label, piece.name, d, n_on, near.size(), f_on, far_meshes.size()])
			if d < at and (n_on != near.size() or f_on != 0):
				_fail("%s visit, %s at %.0f m: near and far drawn together, or the near missing" % [label, piece.name, d])
			if d > at and (n_on != 0 or f_on != far_meshes.size()):
				_fail("%s visit, %s at %.0f m: near and far drawn together, or the far missing" % [label, piece.name, d])
		for mi: MeshInstance3D in near + far_meshes:
			var b: AABB = piece.global_transform.affine_inverse() * mi.global_transform * mi.custom_aabb
			if mi.custom_aabb.size == Vector3.ZERO:
				_fail("%s visit, %s: a mesh without the shared box" % [label, piece.name])
				break
			if box == null:
				box = b
			elif not (b.position.is_equal_approx(box.position) and b.size.is_equal_approx(box.size)):
				_fail("%s visit, %s: the meshes' boxes differ (%s, %s)" % [label, piece.name, b, box])
				break


## Whether a mesh is drawn at distance d (fading counts as drawn).
func _drawn(mi: MeshInstance3D, d: float) -> bool:
	if mi.visibility_range_begin > 0.0 and d < mi.visibility_range_begin - mi.visibility_range_begin_margin:
		return false
	if mi.visibility_range_end > 0.0 and d > mi.visibility_range_end + mi.visibility_range_end_margin:
		return false
	return true


func _fail(why: String) -> void:
	fails.append(why)
	print("KEPT_PAINTED: fault: " + why)


func _end() -> void:
	print("KEPT_PAINTED: PASS" if fails.is_empty() else "KEPT_PAINTED: FAIL (%d: %s)" % [fails.size(), fails[0]])
	quit(0 if fails.is_empty() else 1)
