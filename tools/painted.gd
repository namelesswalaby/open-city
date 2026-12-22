extends SceneTree
## Development tool, headless (item 809): a painted model keeps its painting in the game.
##     godot --headless --path . -s tools/painted.gd [-- --painted-break | --painted-break=kept | --painted-break=art]
## Reads kit_shopfront_wide_b_painted.glb (art/MODELLING.md, rule 5: a plain shape with a painted
## image) as the game reads a model (Mods.model), gives two copies the game's look the way a block
## scene's pieces get it (core/block_scene.gd: Look.convert, shared), and holds them to:
##   1. the image is drawn: the painted surfaces' material samples the model's own image, 512
##      across, with mipmaps (and block-compressed where this machine's renderer can say so);
##   2. one material: both copies wear the very same material on each surface, and it keeps the
##      corner snap (oc_snap);
##   3. two tints: Look.wall_tint gives each copy its own wall colour, only "wall" takes it;
##   4. kept: a copy recorded by the kept city (core/baked.gd, _record) and made again (_make)
##      keeps its wall tint;
##   5. a flat-coloured model (kit_shopfront_wide_b) looks as it did: the plain shader, its own colour.
##   6. far off and on the paper map no building of a block that has painted ones is a white box: each has the
##      mean colour of its walls (mods/base/painted.json, "color"; core/block_scene.gd, _piece).
## --painted-break=white leaves the sheets' own white, and must FAIL.
## --painted-break drops the image (as before item 809) and must FAIL; --painted-break=kept drops
## a kept copy's tint and must FAIL; --painted-break=art draws a 512 image that is not the model's
## own (its sheet mirrored) and must FAIL: what is drawn is compared with the sheet read from the
## .glb's own bytes, whose size and SHA-1 every run prints (the pinned input, Codex row 714).
## Ends with PAINTED: PASS or FAIL.

const MODEL := "models/kit_shopfront_wide_b_painted.glb"
const FLAT := "models/kit_shopfront_wide_b.glb"
const RED := Color(0.62, 0.18, 0.12)
const BLUE := Color(0.20, 0.32, 0.55)
const PINNED_SHEET := "407b50befca45cdbe765b78983e802a3284f9155"   # (art/data/kit_shopfront_wide_b_painted_sheet.png at 23cea5c97, 61,688 bytes: the input Codex pinned, row 714)
const ART_SLACK := 0.04       # (S3TC's error on this sheet is well under it; a mirrored sheet is far over)

var fails: Array = []


func _initialize() -> void:
	await process_frame
	var Look = load("res://core/look.gd")
	var Baked = load("res://core/baked.gd")
	var mods = root.get_node_or_null("Mods")
	if mods == null:
		_fail("no Mods autoload")
		return _end()
	var dir: String = mods.dir_of("base")
	var a: Node3D = mods.model(dir.path_join(MODEL))
	var b: Node3D = mods.model(dir.path_join(MODEL))
	if a == null or b == null:
		_fail("the painted model is not there (%s)" % MODEL)
		return _end()
	root.add_child(a)
	root.add_child(b)
	var roles: Dictionary = Look.convert(a, {}, true)
	Look.convert(b, {}, true)
	print("PAINTED: roles %s" % [roles.keys()])

	# 1. the image is drawn
	var sheet := _sheet_of(dir.path_join(MODEL))
	var painted = roles.get("painted")
	var wall = roles.get("wall")
	for pair in [["painted", painted], ["wall", wall]]:
		var m = pair[1]
		if not (m is ShaderMaterial):
			_fail("role %s: no game material" % pair[0])
			continue
		var img = m.get_shader_parameter("image")
		if not (img is Texture2D) or not m.shader.code.contains("texture(image, UV)"):
			_fail("role %s: its image is dropped (only the flat colour %s)" % [pair[0], Look.color_of(m)])
			continue
		var im: Image = img.get_image()
		print("PAINTED: %s corner shade on: %s" % [pair[0], m.get_shader_parameter("use_vertex")])
		print("PAINTED: %s image %dx%d mipmaps=%s format=%s compressed=%s (s3tc here: %s)" % [pair[0], img.get_width(), img.get_height(),
			im.has_mipmaps() if im else "?", im.get_format() if im else "?", im.is_compressed() if im else "?", RenderingServer.has_os_feature("s3tc")])
		if sheet != null and (img.get_width() != sheet.get_width() or img.get_height() != sheet.get_height()):
			_fail("role %s: image %dx%d, the model's own sheet is %dx%d" % [pair[0], img.get_width(), img.get_height(), sheet.get_width(), sheet.get_height()])
		if im != null and not im.has_mipmaps():
			_fail("role %s: the image has no mipmaps (it shimmers far off)" % pair[0])
		if im != null and RenderingServer.has_os_feature("s3tc") and not im.is_compressed():
			_fail("role %s: the renderer takes S3TC but the image is not compressed" % pair[0])
		if not m.shader.code.contains("oc_snap"):
			_fail("role %s: lost the corner snap" % pair[0])
		# the very art: what is drawn is the sheet inside the model's own file, pixel for pixel
		# (within block compression's error), not just any 512 image (Codex, row 711)
		if sheet == null:
			_fail("the model's file holds no sheet to compare with")
		elif im != null:
			var off := _differ(im, sheet)
			print("PAINTED: %s drawn against the model's own sheet: mean difference %.4f (%.2f allowed)" % [pair[0], off, ART_SLACK])
			if off > ART_SLACK:
				_fail("role %s: the image drawn is not the model's own sheet (mean difference %.3f)" % [pair[0], off])

	# 2. one material among the copies
	var ma := _surfaces(a)
	var mb := _surfaces(b)
	if ma.size() != mb.size() or ma.is_empty():
		_fail("the copies have %d and %d surfaces" % [ma.size(), mb.size()])
	else:
		for i in ma.size():
			if ma[i] != mb[i]:
				_fail("surface %d: the two copies wear different materials (%s, %s)" % [i, ma[i], mb[i]])
				break
	print("PAINTED: %d surfaces a copy, %d materials between them" % [ma.size(), _distinct(ma + mb)])

	# 3. two tints
	Look.wall_tint(a, RED)
	Look.wall_tint(b, BLUE)
	var ta = _tint_of(a)
	var tb = _tint_of(b)
	print("PAINTED: tints %s and %s" % [ta, tb])
	if not (ta is Color and tb is Color) or not ta.is_equal_approx(Color(RED, 1.0)) or not tb.is_equal_approx(Color(BLUE, 1.0)):
		_fail("the two copies do not wear their two tints (%s, %s)" % [ta, tb])
	if wall is ShaderMaterial and wall.get_shader_parameter("take_tint") != 1.0:
		_fail("the wall does not take the tint")
	if painted is ShaderMaterial and not (painted.get_shader_parameter("take_tint") in [0.0, null]):
		_fail("the painted surfaces take the wall's tint too")

	# 4. kept: recorded and made again by the kept city, a copy keeps its tint
	var mi := _first_painted(a)
	if mi == null:
		_fail("no mesh of the copy wears the painted material")
	else:
		var keep_path := "res://mods/base/models/kit_shopfront_wide_b_painted.glb::painted_test_%d" % mi.mesh.get_instance_id()
		mi.mesh.take_over_path(keep_path)        # (as an imported block scene's mesh is named: core/baked.gd, _res_name)
		var rec = Baked._record(null, mi)
		if rec is String:
			_fail("the kept city refuses the copy: %s" % rec)
		else:
			var again = Baked._make(null, rec)
			var t2 = again.get_instance_shader_parameter("wall_tint") if again is GeometryInstance3D else null
			var same: bool = again is MeshInstance3D and again.mesh == mi.mesh and again.get_surface_override_material(0) == mi.get_surface_override_material(0)
			print("PAINTED: kept copy: overrides %s, tint %s, same mesh and material %s" % [rec.get("overrides"), t2, same])
			if not same:
				_fail("the kept copy comes back without the shared painted material")
			if not (t2 is Color) or not t2.is_equal_approx(Color(RED, 1.0)):
				_fail("the kept copy comes back without its wall tint (%s)" % [t2])
			if again is Node:
				again.free()

	# 5. a flat-coloured model looks as it did
	var flat: Node3D = mods.model(dir.path_join(FLAT))
	if flat == null:
		_fail("no flat model (%s)" % FLAT)
	else:
		root.add_child(flat)
		var srcs := {}
		for f: MeshInstance3D in flat.find_children("*", "MeshInstance3D", true, false):
			for s in f.mesh.get_surface_count():
				var src = f.mesh.surface_get_material(s)
				if src is BaseMaterial3D:
					srcs[str(src.resource_name)] = src
		var flat_roles: Dictionary = Look.convert(flat, {}, true)
		var plain: ShaderMaterial = Look.mat(Color.GRAY)
		var checked := 0
		for role in flat_roles:
			var m: ShaderMaterial = flat_roles[role]
			if m.shader != plain.shader:
				_fail("flat role %s: not the plain shader" % role)
			if srcs.has(role) and srcs[role].albedo_texture == null:
				checked += 1
				if not Look.color_of(m).is_equal_approx(srcs[role].albedo_color):
					_fail("flat role %s: colour %s, the model's %s" % [role, Look.color_of(m), srcs[role].albedo_color])
		print("PAINTED: flat model: %d roles, %d held to their own colour" % [flat_roles.size(), checked])
		if checked == 0:
			_fail("the flat model has no colour to compare")
		Look.wall_tint(flat, RED)
		if _tint_of(flat) != null:
			_fail("a flat model took a wall tint")
	_far_colours(dir)
	_end()


## The painted sheet inside a .glb (its first image), read from the file's own bytes, not through
## the engine's loader; prints its size and SHA-1 so a run says which art it held the game to.
func _sheet_of(path: String) -> Image:
	var data := FileAccess.get_file_as_bytes(path)
	if data.size() < 28 or data.decode_u32(0) != 0x46546C67:
		return null
	var jlen := data.decode_u32(12)
	var j = JSON.parse_string(data.slice(20, 20 + jlen).get_string_from_utf8())
	if not (j is Dictionary) or j.get("images", []).is_empty():
		return null
	var bv: Dictionary = j["bufferViews"][int(j["images"][0]["bufferView"])]
	var at := 20 + jlen + 8 + int(bv.get("byteOffset", 0))
	var png := data.slice(at, at + int(bv["byteLength"]))
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA1)
	h.update(png)
	var sha := h.finish().hex_encode()
	print("PAINTED: the model's sheet: %d bytes, sha1 %s%s" % [png.size(), sha, " (the 61,688-byte sheet of 23cea5c97)" if sha == PINNED_SHEET else " (not 23cea5c97's sheet)"])
	var img := Image.new()
	if img.load_png_from_buffer(png) != OK:
		return null
	return img


## Mean difference (0 to 1, over red, green and blue) between two images at full size, every
## fourth pixel each way; 1.0 when their sizes differ.
func _differ(a: Image, b: Image) -> float:
	var x := a.duplicate() as Image
	var y := b.duplicate() as Image
	for im in [x, y]:
		if im.is_compressed():
			im.decompress()
		if im.has_mipmaps():
			im.clear_mipmaps()
	if x.get_size() != y.get_size():
		return 1.0
	var sum := 0.0
	var n := 0
	for py in range(0, x.get_height(), 4):
		for px in range(0, x.get_width(), 4):
			var p := x.get_pixel(px, py)
			var q := y.get_pixel(px, py)
			sum += (absf(p.r - q.r) + absf(p.g - q.g) + absf(p.b - q.b)) / 3.0
			n += 1
	return sum / maxi(n, 1)


func _surfaces(n: Node) -> Array:
	var out: Array = []
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			out.append(mi.get_surface_override_material(s))
	return out


func _distinct(list: Array) -> int:
	var seen := {}
	for m in list:
		seen[m] = true
	return seen.size()


func _first_painted(n: Node) -> MeshInstance3D:
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m = mi.get_surface_override_material(s)
			if m is ShaderMaterial and m.get_shader_parameter("image") != null:
				return mi
	return null


func _tint_of(n: Node):
	var mi := _first_painted(n)
	if mi == null:
		for g: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			if g.get_instance_shader_parameter("wall_tint") != null:
				return g.get_instance_shader_parameter("wall_tint")
		return null
	return mi.get_instance_shader_parameter("wall_tint")


## 6. what the far view and the paper map paint each building.
func _far_colours(dir: String) -> void:
	var BlockScene = load("res://core/block_scene.gd")
	var looked := 0
	var painted := 0
	var white: Array = []
	for f in DirAccess.get_files_at(dir.path_join("blocks")):
		if not f.ends_with(".tscn") or not FileAccess.get_file_as_string(dir.path_join("blocks").path_join(f)).contains("_painted"):
			continue
		painted += 1
		for b: Dictionary in BlockScene.read(dir.path_join("blocks").path_join(f)).get("buildings", []):
			looked += 1
			var c := Color.from_string(str(b["color"]), Color.WHITE)
			if minf(c.r, minf(c.g, c.b)) > 0.93:
				white.append("%s %s" % [f.get_basename(), b["id"]])
	print("PAINTED: %d buildings in %d painted blocks looked at from far off, %d white" % [looked, painted, white.size()])
	if looked == 0:
		_fail("no building in a painted block (the check checks nothing)")
	if not white.is_empty():
		_fail("%d buildings are white boxes far off: %s" % [white.size(), ", ".join(white.slice(0, 5))])


func _fail(why: String) -> void:
	fails.append(why)
	print("PAINTED: fault: " + why)


func _end() -> void:
	print("PAINTED: PASS" if fails.is_empty() else "PAINTED: FAIL (%d: %s)" % [fails.size(), fails[0]])
	quit(0 if fails.is_empty() else 1)
