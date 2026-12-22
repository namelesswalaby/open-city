extends SceneTree
## Development tool (item 822): the room behind a glass shop's window is lit at night.
##     godot --headless --path . -s tools/room_night.gd [-- --rooms-break]
## A painted see-through shop (kit_shopfront_narrow_f_painted_glass) has a part named "inside", the
## room seen through its glass, drawn with the same painted sheet as its walls. mods/base/painted.json
## lists where the goods stand in that sheet ("rooms", one list of rects a room). Read as the
## windows are (core/blocks/night_glass.gd), by the same clock: no real light, no new draw, no new
## material kind. Two copies of the shop are read as a block scene's pieces are (Mods.model,
## Look.convert, NightGlass.paint_windows) and held to:
##   R1 the rooms' mask: one number a room, at each rect's centre, the rest of the sheet dark;
##   R2 the inside part's surfaces read the rooms' mask, the walls' the windows' mask; the same
##      materials in both copies (shared), the same number of surfaces as before (no new draw);
##      the room's light is under the window's (the signs lead) and the shader follows oc_night;
##   R3 the clock (NightGlass.window_lit): no room lit by day or at first dusk; at full night some
##      shop's room is lit and some shop's is dark (a shut shop), by where the building stands;
##   R4 the kept city gives the rooms' material its name and takes it back the same.
## --rooms-break: the rooms list is ignored (R2 FAILS). Ends with ROOM_NIGHT: PASS or FAIL.

const SHOP := "models/kit_shopfront_narrow_f_painted_glass.glb"

var fails: Array = []


func _initialize() -> void:
	await process_frame
	var Look = load("res://core/look.gd")
	var NightGlass = load("res://core/blocks/night_glass.gd")
	var mods = root.get_node_or_null("Mods")
	if mods == null:
		_fail("no Mods autoload")
		return _end()
	var dir: String = mods.dir_of("base")
	var name := SHOP.get_file().get_basename()
	var lit: Dictionary = NightGlass.painted(name).get("lit", {})
	var rooms: Array = lit.get("rooms", [])
	var room_ids := 0
	for g in rooms:
		if not (g as Array).is_empty():
			room_ids += 1
	print("ROOM_NIGHT: %s lists %d rooms and %d windows" % [name, room_ids, lit.get("windows", []).size()])
	if room_ids == 0:
		_fail("mods/base/painted.json lists no rooms for %s" % name)
		return _end()

	# R1: the mask
	var mask: Texture2D = NightGlass.window_mask(name, "rooms")
	if mask == null:
		_fail("no mask for the rooms")
		return _end()
	var img := mask.get_image()
	var ok := 0
	var total := 0
	var id := 0
	for g in rooms:
		if (g as Array).is_empty():
			continue
		id += 1
		for r: Array in g:
			total += 1
			var cx := clampi(floori((float(r[0]) + float(r[2])) * 0.5 * img.get_width() / float(lit["image"][0])), 0, img.get_width() - 1)
			var cy := clampi(floori((float(r[1]) + float(r[3])) * 0.5 * img.get_height() / float(lit["image"][1])), 0, img.get_height() - 1)
			if roundi(img.get_pixel(cx, cy).r * 255.0) == id:
				ok += 1
	var seen := {}
	var dark := 0
	for y in img.get_height():
		for x in img.get_width():
			var v := roundi(img.get_pixel(x, y).r * 255.0)
			if v > 0:
				seen[v] = true
			else:
				dark += 1
	print("ROOM_NIGHT: mask %dx%d: %d of %d rects hold their room's number, %d rooms in it, %d texels dark" % [img.get_width(), img.get_height(), ok, total, seen.size(), dark])
	if ok != total:
		_fail("%d of %d room rects do not hold their room's number at their centre" % [total - ok, total])
	if seen.size() != room_ids:
		_fail("the mask holds %d rooms, painted.json lists %d" % [seen.size(), room_ids])
	if dark == 0:
		_fail("the rooms' mask has no dark texel: the whole sheet would glow")

	# R2: the surfaces
	var at := [Vector3(10, 0, 20), Vector3(310, 0, -140)]
	var copies: Array = []
	var before := -1
	for p in at:
		var c: Node3D = mods.model(dir.path_join(SHOP))
		if c == null:
			_fail("the shop is not there (%s)" % SHOP)
			return _end()
		root.add_child(c)
		c.position = p
		Look.convert(c, {}, true)
		var plain := _surfaces(c)
		if before < 0:
			before = plain.size()
		NightGlass.paint_windows(c, name)
		var lit_s := _surfaces(c)
		if lit_s.size() != before:
			_fail("a copy has %d surfaces after lighting, %d before: a draw was added" % [lit_s.size(), before])
		copies.append([c, plain, lit_s])
	var inside_n := 0
	var wall_n := 0
	var wins_mask: Texture2D = NightGlass.window_mask(name)
	var power_room := -1.0
	var power_wall := -1.0
	for k in copies[0][0].find_children("*", "MeshInstance3D", true, false).size():
		pass
	for mi: MeshInstance3D in copies[0][0].find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(s)
			if not (m is ShaderMaterial) or m.get_shader_parameter("lit_mask") == null:
				continue
			var code: String = m.shader.code
			if not code.contains("float night = clamp(oc_night, 0.0, 1.0);"):
				_fail("%s's light does not follow oc_night" % mi.name)
			var is_inside: bool = NightGlass._is_inside(mi, copies[0][0])
			if is_inside:
				inside_n += 1
				power_room = float(m.get_shader_parameter("lit_power"))
				if m.get_shader_parameter("lit_mask") != mask:
					_fail("the inside part (%s) does not read the rooms' mask" % mi.name)
			else:
				wall_n += 1
				power_wall = float(m.get_shader_parameter("lit_power"))
				if m.get_shader_parameter("lit_mask") != wins_mask:
					_fail("the walls (%s) do not read the windows' mask" % mi.name)
	print("ROOM_NIGHT: %d inside surfaces read the rooms' mask, %d wall surfaces the windows'; surfaces %d before and after; power room %.2f, window %.2f" % [inside_n, wall_n, before, power_room, power_wall])
	if inside_n == 0:
		_fail("no surface of the inside part lights its rooms")
	if wall_n == 0:
		_fail("no wall surface lights its windows")
	# run 2 (Codex 815): the room must be lit at all, and under the window: 0 < room < wall (a room
	# power of 0 passed "under the window" with 19 dots in its mask and no light)
	if inside_n > 0 and wall_n > 0 and not (power_room > 0.0 and power_room < power_wall):
		_fail("the room's light (%.2f) is not between nothing and the window's (%.2f): it must be lit, and the signs must lead" % [power_room, power_wall])
	if _surfaces(copies[0][0]) != _surfaces(copies[1][0]):
		_fail("the two copies do not share their materials")

	# R3: the clock, as the shader's own sums
	var share := float(lit.get("rooms_share", 0.85))
	var on_night := 0
	var off_night := 0
	for i in 40:
		var p := Vector3(i * 17.0, 0, i * 5.0)
		if NightGlass.window_lit(1, p, share, 0.0) or NightGlass.window_lit(1, p, share, 0.05):
			_fail("a room is lit by day or at first dusk at %s" % p)
			break
		if NightGlass.window_lit(1, p, share, 1.0):
			on_night += 1
		else:
			off_night += 1
	print("ROOM_NIGHT: of 40 shops at full night, %d lit and %d dark (shut)" % [on_night, off_night])
	if on_night == 0 or off_night == 0:
		_fail("at full night %d shops are lit and %d dark: want some of each" % [on_night, off_night])

	# R4: the kept city's names
	var base_m: Material = null
	for mi: MeshInstance3D in copies[0][0].find_children("*", "MeshInstance3D", true, false):
		if NightGlass._is_inside(mi, copies[0][0]):
			base_m = copies[0][1][_index(copies[0][0], mi)]
			var made := mi.get_surface_override_material(0)
			var kname: String = NightGlass.kept_name(made, base_m)
			var back = NightGlass.kept_material(kname, base_m)
			print("ROOM_NIGHT: kept name %s, taken back the same: %s" % [kname, back == made])
			if kname != "lit:" + name + "#rooms" or back != made:
				_fail("the kept city does not name the rooms' material and give it back (%s)" % kname)
			break
	_end()


func _index(top: Node, want: MeshInstance3D) -> int:
	var i := 0
	for mi: MeshInstance3D in top.find_children("*", "MeshInstance3D", true, false):
		if mi == want:
			return i
		i += mi.mesh.get_surface_count()
	return -1


func _surfaces(n: Node) -> Array:
	var out: Array = []
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			out.append(mi.get_surface_override_material(s))
	return out


func _fail(why: String) -> void:
	fails.append(why)
	print("ROOM_NIGHT: FAIL - %s" % why)


func _end() -> void:
	print("ROOM_NIGHT: %s" % ("PASS" if fails.is_empty() else "FAIL (%d)" % fails.size()))
	quit(0 if fails.is_empty() else 1)
