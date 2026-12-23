extends SceneTree
## Development tool, headless (item 816): a shop's clear glass stays see-through in the game.
##     godot --headless --path . -s tools/clear_glass.gd [-- --clearglass-break]
## Reads kit_shopfront_wide_painted_glass.glb (the painters' sample: its glass a mesh of its own,
## "glass", one surface "glass_clear", glTF alpha blend, factor 1, its alpha in its 256x128 image),
## puts two copies through what a block scene's pieces get (core/block_scene.gd, pieces_more:
## Look.convert shared, NightGlass.paint_windows, attach_far), and holds them to:
##   1. see-through: the glass wears a material drawn with ALPHA = its colour's alpha times its
##      image's, so the converted alpha of every texel is the imported one (printed: both ranges);
##   2. one material: both copies' glass wear the very same material;
##   3. drawn after the solid parts: the glass is in the transparent pass, the wall, the painted
##      front and the room behind it ("inside") are not;
##   4. no shadow from the pane: the glass mesh casts none, the wall mesh still does;
##   5. the room stays until the far swap: "inside" is drawn as far out as the walls are, so at
##      3, 10 and 20 m (and on to the far copy) the glass shows a room, not an empty shell;
##   6. kept: the glass recorded by the kept city (core/baked.gd, _record) and made again (_make)
##      keeps the shared see-through material and casts no shadow; the wall keeps its shadow;
##   7. the controls: the painted kit_shopfront_wide_b_painted and the flat kit_shopfront_wide_b
##      have nothing see-through (all solid, as before).
## --clearglass-flip reads the converted glass's image upside down, the same levels in other places: must FAIL.
## --clearglass-break draws a see-through model material solid (as before item 816): must FAIL.
## Ends with CLEARGLASS: PASS or FAIL.

const ALPHA_SLACK := 4       # of 255: what the image's compression may move a texel's alpha by
const NAME := "kit_shopfront_wide_painted_glass"
const PAINTED := "models/kit_shopfront_wide_b_painted.glb"
const FLAT := "models/kit_shopfront_wide_b.glb"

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
	var path := dir.path_join("models/%s.glb" % NAME)
	var copies: Array = []
	for i in 2:
		var n: Node3D = mods.model(path)
		if n == null:
			_fail("the sample is not there (%s)" % path)
			return _end()
		copies.append(n)
	# what was imported, before the game's look
	var src_glass := _mesh(copies[0], "glass")
	if src_glass == null:
		_fail("the sample has no mesh named glass")
		return _end()
	var src: BaseMaterial3D = src_glass.mesh.surface_get_material(0) as BaseMaterial3D
	var imported := _alpha_range(src.albedo_texture, src.albedo_color.a) if src else []
	print("CLEARGLASS: imported %s transparency %d, factor %.2f, image alpha %s of 255 (%d levels)" % [src.resource_name, src.transparency, src.albedo_color.a, imported.slice(0, 2), imported[2] if imported.size() > 2 else 0])
	var had := _alphas(src.albedo_texture, src.albedo_color.a) if src else PackedByteArray()
	for n: Node3D in copies:
		root.add_child(n)
		Look.convert(n, {}, true)
		NightGlass.paint_windows(n, NAME)
		BlockScene.attach_far(n, path)

	# 1. see-through, its own alpha kept
	var glass := []
	for n: Node3D in copies:
		glass.append(_mesh(n, "glass"))
	var g: MeshInstance3D = glass[0]
	var gm: Material = g.get_active_material(0)
	var clear: bool = Look.is_clear(gm)
	var code: String = gm.shader.code if gm is ShaderMaterial and gm.shader else ""
	var keeps_image := code.contains("ALPHA = albedo.a * texture(image, UV).a")
	var fac: float = (Look.color_of(gm) as Color).a if gm is ShaderMaterial else -1.0
	var tex = gm.get_shader_parameter("image") if gm is ShaderMaterial else null
	var drawn: Array = _alpha_range(tex, fac) if clear and keeps_image and tex is Texture2D else [255, 255, 1]
	print("CLEARGLASS: converted see-through %s, image alpha kept %s, factor %.2f, alpha drawn %s of 255" % [clear, keeps_image, fac, drawn.slice(0, 2)])
	if not clear:
		_fail("the glass is drawn solid (its material writes no ALPHA)")
	elif not keeps_image:
		_fail("the glass ignores its image's alpha")
	if drawn.slice(0, 2) != imported.slice(0, 2):
		_fail("the glass's alpha %s is not the imported %s" % [drawn.slice(0, 2), imported.slice(0, 2)])

	# (texel by texel, each in its own place: the lowest and highest alone passed an image turned over; item 816, Codex 2026-12-23)
	var now := _alphas(tex, fac, "--clearglass-flip" in OS.get_cmdline_user_args()) if clear and keeps_image and tex is Texture2D else PackedByteArray()
	# (the game draws a compressed copy of the image: its alpha moves by up to 3 of 255 on 2026-12-23)
	var wrong := absi(now.size() - had.size())
	var most := 0
	for i in mini(now.size(), had.size()):
		var off := absi(now[i] - had[i])
		most = maxi(most, off)
		wrong += int(off > ALPHA_SLACK)
	var over := _alphas(src.albedo_texture, src.albedo_color.a, true) if src else PackedByteArray()
	var apart := 0
	for i in mini(over.size(), had.size()):
		apart += int(absi(over[i] - had[i]) > ALPHA_SLACK)
	print("CLEARGLASS: %d of %d texels' alpha is over %d of 255 from the imported one in its place, the furthest %d off; the control, the image turned over: %d are" % [wrong, had.size(), ALPHA_SLACK, most, apart])
	if had.is_empty() or wrong > 0:
		_fail("%d of %d texels of the glass are not as see-through as imported" % [wrong, had.size()])
	if apart < had.size() / 10:
		_fail("the control: the sample's image is the same turned over, so its places cannot be told")

	# 2. one material
	if (glass[1] as MeshInstance3D).get_active_material(0) != gm:
		_fail("the two copies' glass wear different materials")

	# 3. drawn after the solid parts
	var solid := 0
	for mi: MeshInstance3D in copies[0].find_children("*", "MeshInstance3D", true, false):
		if mi == g or _under_far(mi, copies[0]):
			continue
		for s in mi.mesh.get_surface_count():
			var m := mi.get_active_material(s)
			solid += 1
			if Look.is_clear(m):
				_fail("%s surface %d (%s) is see-through too" % [mi.name, s, mi.mesh.surface_get_material(s).resource_name])
			elif m is ShaderMaterial and gm is ShaderMaterial and m.render_priority > gm.render_priority:
				_fail("%s is sorted after the glass" % mi.name)
	print("CLEARGLASS: %d solid surfaces in the opaque pass, the glass in the transparent pass: %s" % [solid, clear])

	# 4. shadows
	var wall := _mesh(copies[0], NAME)
	var inside := _mesh(copies[0], "inside")
	print("CLEARGLASS: shadows: glass %d, wall %d, inside %d (0 off)" % [g.cast_shadow, wall.cast_shadow if wall else -1, inside.cast_shadow if inside else -1])
	if g.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
		_fail("the glass casts a shadow")
	if wall == null or wall.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
		_fail("the wall lost its shadow")

	# 5. the room behind it, at 3, 10 and 20 m and on to the far swap
	if inside == null:
		_fail("no room behind the glass (no mesh named inside)")
	else:
		var far_at: float = wall.visibility_range_end if wall else 0.0
		for d in [3.0, 10.0, 20.0]:
			var see := []
			for mi: MeshInstance3D in [g, inside, wall]:
				see.append(mi.visible and (mi.visibility_range_end <= 0.0 or d < mi.visibility_range_end) and d >= mi.visibility_range_begin)
			print("CLEARGLASS: at %d m glass %s, room %s, wall %s" % [d, see[0], see[1], see[2]])
			if not (see[0] and see[1] and see[2]):
				_fail("at %d m the shop is not all drawn (glass, room, wall: %s)" % [d, see])
		if not is_equal_approx(inside.visibility_range_end, far_at) or not is_equal_approx(g.visibility_range_end, far_at):
			_fail("the room or glass goes before the far swap (%s, %s, walls %s)" % [inside.visibility_range_end, g.visibility_range_end, far_at])
		print("CLEARGLASS: far swap at %s m; room to %s, glass to %s" % [far_at, inside.visibility_range_end, g.visibility_range_end])

	# 6. kept and made again
	for pair in [[g, false], [wall, true]]:
		var mi: MeshInstance3D = pair[0]
		if mi == null:
			continue
		mi.mesh.take_over_path("res://mods/base/models/%s.glb::clear_test_%d" % [NAME, mi.mesh.get_instance_id()])
		var rec = Baked._record(null, mi)
		if rec is String:
			_fail("the kept city refuses %s: %s" % [mi.name, rec])
			continue
		var again = Baked._make(null, rec)
		var same: bool = again is MeshInstance3D and again.get_active_material(0) == mi.get_active_material(0)
		var shadow: bool = again is GeometryInstance3D and again.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		print("CLEARGLASS: kept %s: same material %s, shadow %s" % [mi.name, same, shadow])
		if not same:
			_fail("the kept %s comes back in another material" % mi.name)
		if shadow != pair[1]:
			_fail("the kept %s comes back with shadow %s" % [mi.name, shadow])
		if again is Node:
			again.free()

	# 7. the controls
	for p in [PAINTED, FLAT]:
		var c: Node3D = mods.model(dir.path_join(p))
		if c == null:
			_fail("no control %s" % p)
			continue
		root.add_child(c)
		Look.convert(c, {}, true)
		var seen := 0
		for mi: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false):
			for s in mi.mesh.get_surface_count():
				seen += 1
				if Look.is_clear(mi.get_active_material(s)):
					_fail("the control %s has a see-through surface" % p)
			if mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				_fail("the control %s lost a shadow" % p)
		print("CLEARGLASS: control %s: %d surfaces, all solid" % [p.get_file(), seen])
	_end()


## [lowest, highest, how many levels] of an image's alpha times `factor`, in 255ths.
func _alpha_range(tex, factor: float) -> Array:
	if not (tex is Texture2D):
		return [int(round(factor * 255.0)), int(round(factor * 255.0)), 1]
	var img: Image = (tex as Texture2D).get_image()
	if img == null:
		return [-1, -1, 0]
	img = img.duplicate() as Image
	if img.is_compressed():
		img.decompress()
	img.clear_mipmaps()
	var lo := 999
	var hi := -1
	var levels := {}
	for y in img.get_height():
		for x in img.get_width():
			var a := int(round(img.get_pixel(x, y).a * factor * 255.0))
			lo = mini(lo, a)
			hi = maxi(hi, a)
			levels[a] = true
	return [lo, hi, levels.size()]


## Every texel's alpha times `factor`, in 255ths, row by row; `turned`: of the image turned over.
func _alphas(tex, factor: float, turned := false) -> PackedByteArray:
	var out := PackedByteArray()
	var img: Image = (tex as Texture2D).get_image() if tex is Texture2D else null
	if img == null:
		return out
	img = img.duplicate() as Image
	if img.is_compressed():
		img.decompress()
	img.clear_mipmaps()
	if turned:
		img.flip_y()
	for y in img.get_height():
		for x in img.get_width():
			out.append(clampi(int(round(img.get_pixel(x, y).a * factor * 255.0)), 0, 255))
	return out


func _mesh(n: Node, name: String) -> MeshInstance3D:
	if n is MeshInstance3D and n.name == name:
		return n
	for mi: MeshInstance3D in n.find_children(name, "MeshInstance3D", true, false):
		if not _under_far(mi, n):
			return mi
	return null


func _under_far(mi: Node, top: Node) -> bool:
	var p: Node = mi
	while p != null and p != top:
		if p.name == "Far":
			return true
		p = p.get_parent()
	return false


func _fail(why: String) -> void:
	fails.append(why)
	print("CLEARGLASS: fault: " + why)


func _end() -> void:
	print("CLEARGLASS: PASS" if fails.is_empty() else "CLEARGLASS: FAIL (%d: %s)" % [fails.size(), fails[0]])
	quit(0 if fails.is_empty() else 1)
