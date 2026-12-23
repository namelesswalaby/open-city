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
##      the mask holds every window mods/base/painted.json lists, each its own number, at each
##      window's centre and on every texel whose middle is inside it, and every wall texel outside the windows is dark;
##   N2 dusk and morning (NightGlass.window_lit, the shader's own sums): none lit by day (oc_night 0)
##      or at first dusk (0.05); some lit at full night, more than at half dark; the two buildings
##      do not light the same windows;
##   F1 the far version (oxgate_bank_tower_painted, the one painted model with a `_far` beside it):
##      BlockScene.attach_far puts it in; the near meshes end, and the far ones begin, at its
##      "far_at" in painted.json; the far one fades in over the near; every mesh of both has the same
##      middle (the distance is measured there), so from 0 to 600 m exactly one is shown at every
##      distance outside the margin (no gap, no flicker) and both inside it;
##      The same is held of the hardware store once its `_far` lands (until then it is said, not failed);
##   F2 a model with no `_far` beside it is left alone: a copy of the store's file in a folder of its
##      own under user://, so the store's far landing never fails it.
##   F3 the near version stays solid until the far one is whole over it, so nobody sees a room through its walls.
## --room-fade-break: the near version fades too, as it did before 2026-12-22 (F3 FAILS);
## --nightlit-break: the windows ignore the night (N2 FAILS); --far-break: no far version (F1 FAILS);
## --mask-thin-break: each window's rim left dark, its centre right (N1 FAILS);
## --mask-shift-break: the mask's windows drawn 6 texels off, their numbers kept (N1 FAILS).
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
	var step := float(lit.get("step", 4))            # how much coarser the mask is than the picture
	var ids: Array = []                              # each window's number: its place in the list, or the one written fifth (panes of one window)
	for i in windows.size():
		ids.append(int(windows[i][4]) if windows[i].size() > 4 else i + 1)
	var numbers := {}
	for id in ids:
		numbers[id] = true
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
	# item 822 run 2 (Codex 818): the outside and the inside part held apart, each to the data. The
	# inside (the room behind the glass) reads the rooms' mask when painted.json lists rooms, and is
	# left plain when it lists none (the hardware store has an inside and no rooms)
	var has_rooms := false
	for g in lit.get("rooms", []):
		if g is Array and not g.is_empty():
			has_rooms = true
	var rooms_mask: Texture2D = NightGlass.window_mask(name, "rooms") if has_rooms else null
	var outside: Array = []
	var inside_n := 0
	var inside_ok := 0
	for mi: MeshInstance3D in copies[0].find_children("*", "MeshInstance3D", true, false):
		var is_in: bool = NightGlass._is_inside(mi, copies[0])
		for s in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(s)
			if not (m is ShaderMaterial) or m.get_shader_parameter("image") == null:
				continue
			if not is_in:
				outside.append(m)
				continue
			inside_n += 1
			var lm = m.get_shader_parameter("lit_mask")
			if (has_rooms and lm == rooms_mask and m.shader.code.contains("oc_window_light")) or (not has_rooms and lm == null and not m.shader.code.contains("oc_window_light")):
				inside_ok += 1
	print("PAINTED_NIGHT: inside part: %d painted surfaces, %d as the data wants (rooms listed: %s)" % [inside_n, inside_ok, has_rooms])
	if inside_ok != inside_n:
		_fail("%d of the inside part's %d surfaces are not as the data wants (rooms listed: %s)" % [inside_n - inside_ok, inside_n, has_rooms])
	for m in outside:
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
	print("PAINTED_NIGHT: %d painted outside surfaces a copy, all lit materials, shared by both copies: %s" % [lit_mats, ma == mb])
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
		if seen.size() != numbers.size():
			_fail("the mask holds %d windows, painted.json lists %d" % [seen.size(), numbers.size()])
		# each window's own number at its centre, and the wall dark: every texel outside all the
		# windows (each grown by one texel for the rounding) is 0 (Codex, row 736: a shifted mask
		# that keeps its 8 numbers passed the count above)
		var centres_ok := 0
		for i in windows.size():
			var r: Array = windows[i]
			var cx := clampi(floori((float(r[0]) + float(r[2])) * 0.5 / step), 0, img.get_width() - 1)
			var cy := clampi(floori((float(r[1]) + float(r[3])) * 0.5 / step), 0, img.get_height() - 1)
			var v := roundi(img.get_pixel(cx, cy).r * 255.0)
			if v != ids[i]:
				_fail("window %d's centre (%d, %d in the mask) holds %d, not %d" % [i + 1, cx, cy, v, ids[i]])
			else:
				centres_ok += 1
		# (every texel, not the centre alone: item 810, Codex 2026-12-23. One in two windows' overlap may hold either number.)
		var held := 0
		var wrong := 0
		var first_wrong := ""
		for y in img.get_height():
			for x in img.get_width():
				var may := []
				for i in windows.size():
					var r: Array = windows[i]
					var px := (x + 0.5) * step
					var py := (y + 0.5) * step
					if px > float(r[0]) + 0.01 and px < float(r[2]) - 0.01 and py > float(r[1]) + 0.01 and py < float(r[3]) - 0.01:
						may.append(ids[i])
				if may.is_empty():
					continue
				var v := roundi(img.get_pixel(x, y).r * 255.0)
				if v in may:
					held += 1
				else:
					wrong += 1
					if first_wrong == "":
						first_wrong = "(%d, %d) holds %d, not %s" % [x, y, v, may]
		print("PAINTED_NIGHT: mask: %d texels inside the windows hold their window's number, %d do not" % [held, wrong])
		if held == 0 or wrong > 0:
			_fail("%d texels inside the windows do not hold their window's number: %s" % [wrong, first_wrong])
		var wall_lit := 0
		var wall_dark := 0
		var first_lit := Vector2i(-1, -1)
		for y in img.get_height():
			for x in img.get_width():
				var inside := false
				for r: Array in windows:
					if x >= floori(float(r[0]) / step) - 1 and x < ceili(float(r[2]) / step) + 1 and y >= floori(float(r[1]) / step) - 1 and y < ceili(float(r[3]) / step) + 1:
						inside = true
						break
				if inside:
					continue
				if img.get_pixel(x, y).r > 0.0:
					wall_lit += 1
					if first_lit.x < 0:
						first_lit = Vector2i(x, y)
				else:
					wall_dark += 1
		print("PAINTED_NIGHT: mask: %d of %d window centres hold their own number; wall %d texels dark, %d lit" % [centres_ok, windows.size(), wall_dark, wall_lit])
		if wall_dark == 0:
			_fail("the mask has no wall outside the windows to check")
		if wall_lit > 0:
			_fail("%d wall texels of the mask are lit (the first at %s): the windows are not where painted.json puts them" % [wall_lit, first_lit])
	else:
		_fail("no window mask")

	# N2: dusk, night, morning; two buildings, two patterns
	var sets := []
	for p in at:
		var by := {}
		for night in [0.0, 0.05, 0.5, 1.0]:
			var on: Array = []
			for id: int in numbers:
				if NightGlass.window_lit(id, p, share, night):
					on.append(id)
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

	# F1: the far version takes over (the bank tower; and the hardware store too, once its far lands)
	_far_check(mods, dir, TOWER, Look, BlockScene, NightGlass)
	var shop_far := dir.path_join(SHOP).get_basename() + "_far.glb"
	if FileAccess.file_exists(shop_far):
		_far_check(mods, dir, SHOP, Look, BlockScene, NightGlass)
	else:
		print("PAINTED_NIGHT: the hardware store has no %s yet: it stays near at every distance (owed by the PC)" % shop_far.get_file())

	# F2: a model with no far version is left alone. The fixture is a copy of the store's file in a
	# folder of its own under user://, so no far can ever be beside it (Codex, Crucible row 736: the
	# store's own far landing must not fail this case).
	var lone_dir := "user://painted_night_lone"
	DirAccess.make_dir_recursive_absolute(lone_dir)
	DirAccess.remove_absolute(lone_dir.path_join("lone_painted_far.glb"))
	var lone_path := lone_dir.path_join("lone_painted.glb")
	var fa := FileAccess.open(lone_path, FileAccess.WRITE)
	fa.store_buffer(FileAccess.get_file_as_bytes(dir.path_join(SHOP)))
	fa.close()
	var lone: Node3D = mods.model(lone_path)
	if lone == null:
		_fail("the lone fixture (%s) did not load" % lone_path)
	else:
		root.add_child(lone)
		if BlockScene.attach_far(lone, lone_path) != null:
			_fail("a model with no _far beside it (the lone fixture) got a far version")
		else:
			print("PAINTED_NIGHT: F2 a model with no _far beside it (the lone fixture) stays near at every distance")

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


## F1 for one model with a `_far` beside it: the near meshes end, and the far ones begin, at its
## far_at, fading over one margin, all measured from one middle; 0 to 600 m has no gap.
func _far_check(mods, dir: String, file: String, Look, BlockScene, NightGlass) -> void:
	var model := file.get_file().get_basename()
	var tower: Node3D = mods.model(dir.path_join(file))
	if tower == null:
		_fail("%s is not there" % file)
		return
	root.add_child(tower)
	Look.convert(tower, {}, true)
	var near: Array = tower.find_children("*", "MeshInstance3D", true, false)
	var far: Node3D = BlockScene.attach_far(tower, dir.path_join(file))
	var want := float(NightGlass.painted(model).get("far_at", NightGlass.far_defaults().get("at", -1.0)))
	if far == null:
		_fail("%s's far version is not put in (%s_far.glb is beside it)" % [model, model])
	else:
		var far_meshes: Array = far.find_children("*", "MeshInstance3D", true, false)
		if far is MeshInstance3D:
			far_meshes.append(far)
		print("PAINTED_NIGHT: %s: %d near meshes, %d far, far_at %.0f" % [model, near.size(), far_meshes.size(), want])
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
		for mi: MeshInstance3D in far_meshes:
			if absf(mi.visibility_range_begin - want) > 0.01 or mi.visibility_range_end != 0.0:
				_fail("far %s is drawn from %.1f to %.1f, not from %.1f" % [mi.name, mi.visibility_range_begin, mi.visibility_range_end, want])
			if mi.visibility_range_fade_mode != GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF:
				_fail("far %s does not fade in" % mi.name)
			margin = maxf(margin, mi.visibility_range_begin_margin)
		if margin <= 0.0:
			_fail("the far version comes in all at once")
		# F3: the near one, its room with it, is solid until the far one is whole over it, and gone at once then
		for mi: MeshInstance3D in near:
			var last := mi.visibility_range_end + mi.visibility_range_end_margin
			if mi.visibility_range_fade_mode != GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED:
				_fail("near %s goes see-through at %.0f m: what is inside shows through its walls" % [mi.name, mi.visibility_range_end - mi.visibility_range_end_margin])
			elif mi.visibility_range_begin != 0.0 or last < want + margin or last > want + margin + 2.0:
				_fail("near %s is drawn from %.1f to %.1f, not to %.1f, where the far one is whole" % [mi.name, mi.visibility_range_begin, last, want + margin])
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
		print("PAINTED_NIGHT: %s, 0 to 600 m: %d distances with nothing drawn, %d with both (the fade, %.0f m either side of %.0f)" % [model, gaps, both, margin, want])
		if gaps > 0:
			_fail("%d distances with neither the near nor the far %s" % [gaps, model])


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
