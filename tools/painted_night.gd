extends SceneTree
## Development tool (item 810): a painted model's windows light at night, and its far version
## takes over past a distance set in data.
##     godot --headless --path . -s tools/painted_night.gd [-- --nightlit-break | --far-break]
##     godot --path . -s tools/painted_night.gd     (in a window: the shaders are compiled too, so a fault prints SHADER ERROR)
## Reads two copies of the painted hardware store (kit_shopfront_wide_b_painted) as the game reads a
## model (Mods.model), puts the game's look on them as a block scene's pieces get it
## (core/block_scene.gd: Look.convert, shared, NightGlass.paint_windows), stands them 300 m apart,
## and holds them to:
##   N1 the windows are read from a mask in the same material: every painted surface wears one lit
##      material shared by both copies, whose shader samples the mask and adds its light to EMISSION;
##      the mask holds every window mods/base/painted.json lists, each its own number;
##   N2 dusk and morning (NightGlass.window_lit, the shader's own sums): none lit by day (oc_night 0)
##      or at first dusk (0.05); some lit at full night, more than at half dark; the two buildings
##      do not light the same windows;
##   F1 the far version (oxgate_bank_tower_painted, the one painted model with a `_far` beside it):
##      BlockScene.attach_far puts it in; the near meshes end, and the far ones begin, at its
##      "far_at" in painted.json; both fade over the same margin; every mesh of both has the same
##      middle (the distance is measured there), so from 0 to 600 m exactly one is shown at every
##      distance outside the margin (no gap, no flicker) and both inside it;
##   F2 the hardware store has no `_far` yet: attach_far leaves it alone (said, not failed).
## --nightlit-break: the windows ignore the night (N2 FAILS); --far-break: no far version (F1 FAILS).
## Ends with PAINTED_NIGHT: PASS or FAIL.

const SHOP := "models/kit_shopfront_wide_b_painted.glb"
const TOWER := "models/oxgate_bank_tower_painted.glb"

var fails: Array = []


func _initialize() -> void:
	await process_frame
	var Look = load("res://core/look.gd")
	var NightGlass = load("res://core/blocks/night_glass.gd")
	var BlockScene = load("res://core/block_scene.gd")
	var mods = root.get_node_or_null("Mods")
	if mods == null:
		_fail("no Mods autoload")
		return _end()
	var dir: String = mods.dir_of("base")
	var name := SHOP.get_file().get_basename()
	var lit: Dictionary = NightGlass.painted(name).get("lit", {})
	var windows: Array = lit.get("windows", [])
	var share := float(lit.get("share", 0.0))
	print("PAINTED_NIGHT: %s lists %d windows, share %.2f, far at %s" % [name, windows.size(), share, NightGlass.painted(name).get("far_at")])
	if windows.is_empty():
		_fail("mods/base/painted.json lists no windows for %s" % name)
		return _end()

	# N1: the mask, in the same material, shared
	var at := [Vector3(10, 0, 20), Vector3(310, 0, -140)]
	var copies: Array = []
	for p in at:
		var c: Node3D = mods.model(dir.path_join(SHOP))
		if c == null:
			_fail("the hardware store is not there (%s)" % SHOP)
			return _end()
		root.add_child(c)
		c.position = p
		Look.convert(c, {}, true)
		var n: int = NightGlass.paint_windows(c, name)
		print("PAINTED_NIGHT: copy at %s: %d surfaces light their windows" % [p, n])
		if n == 0:
			_fail("no surface of the copy at %s lights its windows" % p)
		copies.append(c)
	var ma := _surfaces(copies[0])
	var mb := _surfaces(copies[1])
	if ma != mb:
		_fail("the two copies do not share their materials")
	var lit_mats := 0
	for m in ma:
		if m is ShaderMaterial and m.get_shader_parameter("image") != null:
			var code: String = m.shader.code
			if not code.contains("texture(lit_mask, uv)") or not code.contains("EMISSION = glow * glow_power + oc_window_light(UV, NODE_POSITION_WORLD);"):
				_fail("a painted surface's shader does not read the window mask into its light")
			elif m.get_shader_parameter("lit_mask") == null:
				_fail("a painted surface has no window mask")
			else:
				lit_mats += 1
			if not code.contains("float night = clamp(oc_night, 0.0, 1.0);"):
				_fail("the windows' light does not follow oc_night (the game's night)")
			if not code.contains("oc_snap"):
				_fail("the lit material lost the corner snap")
	print("PAINTED_NIGHT: %d painted surfaces a copy, all lit materials, shared by both copies: %s" % [lit_mats, ma == mb])
	if lit_mats == 0:
		_fail("no painted surface reads the window mask")
	var mask: Texture2D = NightGlass.window_mask(name)
	if mask != null:
		var img := mask.get_image()
		var seen := {}
		for y in img.get_height():
			for x in img.get_width():
				var v := roundi(img.get_pixel(x, y).r * 255.0)
				if v > 0:
					seen[v] = true
		print("PAINTED_NIGHT: mask %dx%d, %d windows in it" % [img.get_width(), img.get_height(), seen.size()])
		if seen.size() != windows.size():
			_fail("the mask holds %d windows, painted.json lists %d" % [seen.size(), windows.size()])
	else:
		_fail("no window mask")

	# N2: dusk, night, morning; two buildings, two patterns
	var sets := []
	for p in at:
		var by := {}
		for night in [0.0, 0.05, 0.5, 1.0]:
			var on: Array = []
			for i in windows.size():
				if NightGlass.window_lit(i + 1, p, share, night):
					on.append(i + 1)
			by[night] = on
		print("PAINTED_NIGHT: building at %s lit: day %s, dusk %s, half dark %s, night %s" % [p, by[0.0], by[0.05], by[0.5], by[1.0]])
		if not by[0.0].is_empty():
			_fail("the building at %s has windows lit by day (oc_night 0): %s" % [p, by[0.0]])
		if not by[0.05].is_empty():
			_fail("the building at %s has windows lit at first dusk: %s" % [p, by[0.05]])
		if by[1.0].is_empty():
			_fail("the building at %s has no window lit at full night" % p)
		if by[1.0].size() < by[0.5].size():
			_fail("the building at %s has fewer windows lit at full night than at half dark" % p)
		sets.append(by[1.0])
	if sets[0] == sets[1]:
		_fail("both buildings light the same windows at night (%s)" % [sets[0]])

	# F1: the far version takes over
	var tower: Node3D = mods.model(dir.path_join(TOWER))
	if tower == null:
		_fail("the bank tower is not there (%s)" % TOWER)
		return _end()
	root.add_child(tower)
	Look.convert(tower, {}, true)
	var near: Array = tower.find_children("*", "MeshInstance3D", true, false)
	var far: Node3D = BlockScene.attach_far(tower, dir.path_join(TOWER))
	var want := float(NightGlass.painted("oxgate_bank_tower_painted").get("far_at", -1.0))
	if far == null:
		_fail("the bank tower's far version is not put in (oxgate_bank_tower_painted_far.glb is beside it)")
	else:
		var far_meshes: Array = far.find_children("*", "MeshInstance3D", true, false)
		if far is MeshInstance3D:
			far_meshes.append(far)
		print("PAINTED_NIGHT: tower: %d near meshes, %d far, far_at %.0f" % [near.size(), far_meshes.size(), want])
		if near.is_empty() or far_meshes.is_empty():
			_fail("the tower has %d near and %d far meshes" % [near.size(), far_meshes.size()])
		var middle = null
		var margin := -1.0
		for mi: MeshInstance3D in near + far_meshes:
			var c: Vector3 = (tower.global_transform.affine_inverse() * mi.global_transform * (mi.custom_aabb if mi.custom_aabb.has_volume() else mi.get_aabb())).get_center()   # (what the drawing measures to)
			if middle == null:
				middle = c
			elif c.distance_to(middle) > 0.01:
				_fail("%s's middle is %s, not %s: the two are measured from different places" % [mi.name, c, middle])
			if mi.visibility_range_fade_mode != GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF:
				_fail("%s does not fade" % mi.name)
		for mi: MeshInstance3D in near:
			if absf(mi.visibility_range_end - want) > 0.01 or mi.visibility_range_begin != 0.0:
				_fail("near %s is drawn from %.1f to %.1f, not to %.1f" % [mi.name, mi.visibility_range_begin, mi.visibility_range_end, want])
			margin = mi.visibility_range_end_margin
		for mi: MeshInstance3D in far_meshes:
			if absf(mi.visibility_range_begin - want) > 0.01 or mi.visibility_range_end != 0.0:
				_fail("far %s is drawn from %.1f to %.1f, not from %.1f" % [mi.name, mi.visibility_range_begin, mi.visibility_range_end, want])
			if absf(mi.visibility_range_begin_margin - margin) > 0.01 or margin <= 0.0:
				_fail("far %s fades over %.1f m, the near over %.1f" % [mi.name, mi.visibility_range_begin_margin, margin])
		var gaps := 0
		var both := 0
		for step in 1200:
			var d := step * 0.5
			var shown := 0
			for mi: MeshInstance3D in [near[0], far_meshes[0]]:
				var from := mi.visibility_range_begin - (mi.visibility_range_begin_margin if mi.visibility_range_begin > 0.0 else 0.0)
				var to := mi.visibility_range_end + mi.visibility_range_end_margin if mi.visibility_range_end > 0.0 else INF
				if d >= from and d < to:
					shown += 1
			if shown == 0:
				gaps += 1
			elif shown == 2:
				both += 1
		print("PAINTED_NIGHT: 0 to 600 m: %d distances with nothing drawn, %d with both (the fade, %.0f m either side of %.0f)" % [gaps, both, margin, want])
		if gaps > 0:
			_fail("%d distances with neither the near nor the far tower" % gaps)

	# F2: a model with no far version is left alone
	var lone: Node3D = mods.model(dir.path_join(SHOP))
	root.add_child(lone)
	if BlockScene.attach_far(lone, dir.path_join(SHOP)) != null:
		_fail("the hardware store got a far version, but none is beside it")
	else:
		print("PAINTED_NIGHT: the hardware store has no kit_shopfront_wide_b_painted_far.glb yet: it stays near at every distance (owed by the PC)")

	if DisplayServer.get_name() != "headless":
		var cam := Camera3D.new()
		root.add_child(cam)
		cam.position = Vector3(10, 4, 40)
		cam.look_at(Vector3(10, 4, 20))
		RenderingServer.global_shader_parameter_set("oc_night", 1.0)
		for i in 3:
			await process_frame
		print("PAINTED_NIGHT: drew a frame at night (a fault in the shader prints SHADER ERROR above)")
	_end()


func _surfaces(n: Node) -> Array:
	var out: Array = []
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			out.append(mi.get_surface_override_material(s))
	return out


func _fail(why: String) -> void:
	fails.append(why)
	print("PAINTED_NIGHT: FAIL - %s" % why)


func _end() -> void:
	print("PAINTED_NIGHT: %s" % ("PASS" if fails.is_empty() else "FAIL (%d)" % fails.size()))
	quit(0 if fails.is_empty() else 1)
