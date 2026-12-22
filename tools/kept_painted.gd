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
## kit_shed_painted (a far version, no windows). Run 2 (Codex, Crucible row 776): nothing
## is lent between them and nothing is held only to the build. On the build and on both visits,
## each piece by itself: every painted surface of the shop wears the shop's own window mask
## (NightGlass.window_mask of that model) and lamp, every one of the shed none; every mesh of the
## shop the shop's tint and of the shed the shed's (two tints, so a swap shows).
##   7. a far version whose file cannot be read on the way back (the record's file renamed) leaves
##      the near drawn at every distance (before run 2: 0 of 2 near and 0 of 1 far past the switch).
## --keptpaint-break=lit names no lit material (as before 817) and must FAIL; --keptpaint-break=far
## keeps no distances or box (as before 817) and must FAIL; --keptpaint-break=lost leaves the near
## cut off when the far is lost (as before run 2) and must FAIL; --keptpaint-break=dark builds the
## shop without its windows (Codex's dark shop, which run 1 passed) and must FAIL.
## The host and a guest build and keep their squares with this same code; no network is involved.
## Ends with KEPT_PAINTED: PASS or FAIL.

const MODELS := ["kit_shopfront_wide_b_painted", "kit_shed_painted"]
const TINTS := [Color(0.62, 0.18, 0.12), Color(0.20, 0.32, 0.55)]
const SHOP := "kit_shopfront_wide_b_painted"

var fails: Array = []
var far_at := 160.0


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
	var shop_mask = NightGlass.window_mask(SHOP)
	if shop_mask == null:
		_fail("the shopfront has no window mask")
		return _end()
	if NightGlass.painted(MODELS[1]).get("lit") != null:
		_fail("the shed has windows of its own now: this check's dark piece is no longer dark")
	far_at = float(NightGlass.painted(MODELS[1]).get("far_at", 160.0))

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
		if not (MODELS[i] == SHOP and "--keptpaint-break=dark" in OS.get_cmdline_user_args()):
			NightGlass.paint_windows(node, node.scene_file_path.get_file().get_basename())
		BlockScene.attach_far(node, node.scene_file_path)
		Look.wall_tint(node, TINTS[i])
		built.add_child(node)
		pieces.append(node)
	if pieces.size() != MODELS.size():
		return _end()
	var want := _facts(built, "built")
	_own(built, "built", shop_mask, shop_lit)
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
		_own(pair[0], pair[1], shop_mask, shop_lit)
		_one_at_a_time(pair[0], pair[1])
	var d1: String = Baked.differ(Baked.signature(built.get_children()), Baked.signature(first.get_children()))
	var d2: String = Baked.differ(Baked.signature(first.get_children()), Baked.signature(second.get_children()))
	print("KEPT_PAINTED: signature built/first: %s; first/second: %s" % [d1 if d1 != "" else "same", d2 if d2 != "" else "same"])
	if d1 != "":
		_fail("the first visit differs from the build: %s" % d1)
	if d2 != "":
		_fail("the second visit differs from the first: %s" % d2)
	_far_lost(Baked, city, first)
	_end()


## Each piece holds its own: the shop's painted surfaces lit with the shop's mask and lamp, the
## shed's none; each piece's meshes its own tint. Held to the data, not to the build.
func _own(block: Node3D, label: String, mask: Texture2D, lit: Dictionary) -> void:
	# item 822 run 2 (Codex 815): the shop's outside and its inside part are held apart, each to the
	# data: every painted outside surface wears the windows' mask; an inside part wears the rooms'
	# mask when painted.json lists rooms for the shop, and none when it lists none (Wide B lists its room since Windows 674)
	var NightGlass = load("res://core/blocks/night_glass.gd")
	var lamp := Color.from_string(str(lit.get("lamp", "")), Color.BLACK)
	var has_rooms := false
	for g in lit.get("rooms", []):
		if g is Array and not g.is_empty():
			has_rooms = true
	var rooms_mask = NightGlass.window_mask(SHOP, "rooms") if has_rooms else null
	var far_mask = NightGlass.window_mask(SHOP + "_far")      # (null while the shop has no far version)
	for i in MODELS.size():
		var piece := block.get_child(i) as Node3D
		var outside := 0
		var out_mask := 0
		var inside := 0
		var in_mask := 0
		var other := 0
		var tinted := 0
		var meshes: Array = piece.find_children("*", "MeshInstance3D", true, false)
		for mi: MeshInstance3D in meshes:
			if mi.get_instance_shader_parameter("wall_tint") == TINTS[i]:
				tinted += 1
			var is_in: bool = NightGlass._is_inside(mi, piece)
			var is_far := str(piece.get_path_to(mi)).begins_with("Far")      # (the far version is lit from its own list)
			for s in mi.mesh.get_surface_count():
				var m := mi.get_active_material(s) as ShaderMaterial
				if m == null or m.get_shader_parameter("image") == null:
					continue
				var lm = m.get_shader_parameter("lit_mask")
				var own_light: bool = lm != null and m.shader.code.contains("oc_window_light") and m.get_shader_parameter("lit_lamp") == lamp
				if is_in:
					inside += 1
					if rooms_mask != null and lm == rooms_mask and own_light:
						in_mask += 1
					elif lm != null:
						other += 1
				else:
					outside += 1
					if lm != null and lm == (far_mask if is_far else mask) and own_light:
						out_mask += 1
					elif lm != null:
						other += 1
		print("KEPT_PAINTED: %s, %s: outside %d painted surfaces, %d with the shop's window mask; inside %d, %d with its rooms' mask (rooms listed: %s); %d with another; %d of %d meshes its own tint" % [label, MODELS[i], outside, out_mask, inside, in_mask, has_rooms, other, tinted, meshes.size()])
		if outside + inside == 0:
			_fail("%s, %s: no painted surface (the check checks nothing)" % [label, MODELS[i]])
		if MODELS[i] == SHOP:
			if outside == 0 or out_mask != outside:
				_fail("%s: the shop's windows are not its own (%d of %d outside surfaces with its mask)" % [label, out_mask, outside])
			var want_in := inside if has_rooms else 0
			if in_mask != want_in:
				_fail("%s: the shop's inside part: %d of %d surfaces with the rooms' mask, the data wants %d" % [label, in_mask, inside, want_in])
			if other != 0:
				_fail("%s: %d of the shop's surfaces wear another mask or lamp" % [label, other])
		if MODELS[i] != SHOP and out_mask + in_mask + other != 0:
			_fail("%s: the shed wears windows it has none of (%d)" % [label, out_mask + in_mask + other])
		if tinted != meshes.size():
			_fail("%s, %s: %d of %d meshes wear its own tint" % [label, MODELS[i], tinted, meshes.size()])


## The far version's file cannot be read on the way back: the near must be drawn at every distance.
func _far_lost(Baked, city: Node, block: Node3D) -> void:
	var got = Baked._read_nodes(city, Vector2i(0, 0), block, block.get_children())
	if got is String:
		_fail("lost far: the kept city refuses the block: %s" % got)
		return
	var recs = bytes_to_var(var_to_bytes(got[0]))
	var renamed := 0
	for rec: Dictionary in recs:
		if rec["kind"] == "Far":
			rec["path"] = str(rec["path"]).get_basename() + "_gone.glb"
			renamed += 1
	if renamed == 0:
		_fail("lost far: no far version kept (the check checks nothing)")
		return
	var back := Node3D.new()
	back.name = "Lost"
	root.add_child(back)
	Baked._put_nodes(city, recs, {}, back)
	for i in MODELS.size():
		var piece := back.get_child(i) as Node3D
		var near: Array = piece.find_children("*", "MeshInstance3D", true, false)
		for d in [far_at - 20.0, far_at + 20.0, 2000.0]:
			var on := 0
			for mi: MeshInstance3D in near:
				on += int(_drawn(mi, d))
			print("KEPT_PAINTED: lost far, %s at %.0f m: %d of %d drawn" % [MODELS[i], d, on, near.size()])
			if on != near.size() or near.is_empty():
				_fail("lost far, %s at %.0f m: %d of %d meshes drawn" % [MODELS[i], d, on, near.size()])
		for ch in piece.get_children():
			if str(ch.name).begins_with("Far"):
				_fail("lost far, %s: a stand-in for the lost far version stays (%s)" % [MODELS[i], ch.name])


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
