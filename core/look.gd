extends RefCounted
## The look of the game. Every material is made here, so the whole picture can
## change style at once.
##
##     const Look := preload("res://core/look.gd")
##     mesh.material_override = Look.mat("#c0392b")
##     mesh.material_override = Look.mat(colour, {"rough": 0.5, "glow": Color.RED, "glow_on": false})
##     Look.glow(material, true)            # switch its glow on
##     Look.tint(material, Color.BLACK)     # change its colour
##
## Options for mat(): "rough" (0-1), "metal" (0-1), "glow" (a colour), "glow_power",
## "glow_on" (default true when "glow" is given), "unshaded" (ignores light),
## "snap": false (never wobbles; for sheets with corners kilometres away, like the sea,
## where one snapped corner would tilt the whole thing).
## A colour with alpha below 1 is see-through, and so is one with "clear": true (item 816); with an
## "image" too, the image's own alpha times the colour's is drawn.
##
## The old-console look ("retro" rules) has two halves:
##   1. Corners snap to a coarse grid, so edges wobble as things move. That
##      happens in every material's vertex step, driven by one global number.
##   2. The finished picture is cut down to a few hundred lines and a limited
##      set of colours. That is the screen pass at the bottom of this file.
##      Colours between two shades are mixed as a pattern of dots; the rule "Retro dither"
##      sets how much (at 1, flat areas turn into a screen-door pattern on a big screen).
## A mod's own shader joins in by calling Look.with_snap() on its code.

const SNAP_UNIFORM := "global uniform float oc_snap;      // snap grid, in lines down the screen; 0 = off\n"

## Goes inside vertex(), after anything that moves VERTEX. Shadows are left alone.
## (A shader that sets POSITION at all must set it every time, or nothing is drawn.)
const SNAP_CODE := """
	vec4 oc_clip = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	if (oc_snap > 0.0 && !IN_SHADOW_PASS) {
		vec2 grid = vec2(oc_snap * VIEWPORT_SIZE.x / VIEWPORT_SIZE.y, oc_snap) * 0.5;
		oc_clip.xyz /= oc_clip.w;
		oc_clip.xy = floor(oc_clip.xy * grid + 0.5) / grid;
		oc_clip.xyz *= oc_clip.w;
	}
	POSITION = oc_clip;
"""

const SURFACE := """
shader_type spatial;
//@mode
uniform vec4 albedo : source_color = vec4(1.0);
uniform float rough = 1.0;
uniform float metal = 0.0;
uniform vec3 glow : source_color = vec3(0.0);
uniform float glow_power = 0.0;

void vertex() {
	//@snap
}

void fragment() {
	ALBEDO = albedo.rgb;
	//@night
	ROUGHNESS = rough;
	METALLIC = metal;
	EMISSION = glow * glow_power;
	//@alpha
}
"""

## Item 809: a painted model (art/MODELLING.md, rule 5) keeps its image. One material is shared
## by every copy; a copy's own wall colour is an instance parameter on it ("wall_tint", alpha 1:
## Look.wall_tint), worn only by the surfaces whose role takes a tint ("wall"). Alpha 0 (left
## out) keeps the model's own colour. The corner colours carry the shade baked in Blender.
const PAINTED_UNIFORMS := """uniform sampler2D image : source_color, filter_linear_mipmap, repeat_enable;
uniform float use_vertex = 0.0;
uniform float take_tint = 0.0;
instance uniform vec4 wall_tint : source_color = vec4(0.0);
"""
const PAINTED_ALBEDO := """vec3 base = mix(albedo.rgb, wall_tint.rgb, take_tint * step(0.5, wall_tint.a));
	ALBEDO = base * texture(image, UV).rgb * mix(vec3(1.0), COLOR.rgb, use_vertex);"""

## A painted model may carry a second, small picture: the light on it at full night (its glTF
## emissive image, art/lib/oc_painter_signs.py). It follows oc_night and the surface's own colour
## (so a dark letter stays dark and vertex shade and wall tint still count; neon on black glass
## keeps a floor of 0.18). Same surface, no real light (item 819).
const NIGHT_LIGHT_UNIFORMS := """uniform sampler2D night_light : source_color, filter_linear_mipmap, repeat_enable;
uniform float night_light_power = 1.4;
"""
const NIGHT_LIGHT := """
	EMISSION += texture(night_light, UV).rgb * max(ALBEDO, vec3(0.18)) * night_light_power * clamp(oc_night, 0.0, 1.0);"""

## Item 833: a painted car (models/sedan_painted.glb) draws body, roof and bare trim in one surface,
## its role "paint". The corner colour's alpha says which colour a face takes: 1 the car's body colour
## (albedo), 0.5 its roof colour ("roof"), 0 none ("bare", white until a wreck burns it); its RGB stays
## the shade baked in Blender. Only a painted "paint" surface gets it (Look._converted).
const PAINT_MASK_UNIFORMS := """uniform vec4 roof : source_color = vec4(1.0);
uniform vec4 bare : source_color = vec4(1.0);
"""
const PAINT_MASK_ALBEDO := """vec3 coat = COLOR.a > 0.75 ? albedo.rgb : (COLOR.a > 0.25 ? roof.rgb : bare.rgb);
	ALBEDO = coat * texture(image, UV).rgb * COLOR.rgb;"""
## The role of a painted car's surface that carries the mask.
const MASKED_ROLE := "paint"

## The roles of a painted model that take a copy's wall tint.
const TINTED_ROLES := ["wall"]

const SCREEN := """
shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_nearest;
uniform float lines = 240.0;       // picture height in lines; 0 = leave the size alone
uniform float levels = 32.0;       // shades per colour channel; 0 = leave the colours alone
uniform float dither = 0.4;        // 0..1: how much of the step between two shades is mixed as a dot pattern

const float BAYER[16] = float[16](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);

void fragment() {
	vec2 real = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 res = real;
	float dot_px = 1.0;
	if (lines > 0.0 && lines < real.y) {
		// Dots are a whole number of real pixels across, so every dot is the same square.
		dot_px = max(1.0, floor(real.y / lines + 0.5));
		res = real / dot_px;
	}
	vec2 cell = floor(SCREEN_UV * res);
	vec3 col = texture(screen, (cell + 0.5) / res).rgb;
	if (levels > 1.0) {
		int i = int(mod(cell.x, 4.0)) + int(mod(cell.y, 4.0)) * 4;
		// Ordered dither, so banding turns into a pattern. At full strength every colour between
		// two shades is a pattern of both, which on a big screen (big dots) looks like a screen
		// door; so only the part of each step nearest its edge is mixed ("dither"), and less of
		// it the bigger the dots are.
		float nudge = ((BAYER[i] + 0.5) / 16.0 - 0.5) * clamp(dither, 0.0, 1.0) * min(1.0, 3.0 / dot_px);
		col = clamp(floor(col * (levels - 1.0) + 0.5 + nudge) / (levels - 1.0), 0.0, 1.0);
	}
	COLOR = vec4(col, 1.0);
}
"""

static var _shaders: Dictionary = {}
static var _screen: ColorRect
static var _registered := false
static var _snap := 0.0
static var _night_break := "--waternight-break" in OS.get_cmdline_user_args()     # (tools/water_night.gd's break: "night" ignored, as before item 365)
static var _shared: Dictionary = {}      # "<source material>|<role>|<colour>" -> the one material every sharing model uses
static var _images: Dictionary = {}      # a model's image (its instance id) -> the one painted_image() made of it (item 809)
static var _painted_break := "--painted-break" in OS.get_cmdline_user_args()     # (tools/painted.gd's fault: the image dropped, as before item 809)
static var _art_break := "--painted-break=art" in OS.get_cmdline_user_args()     # (tools/painted.gd's fault: a 512 image drawn that is not the model's own)
static var _nolight_break := "--signnight-break" in OS.get_cmdline_user_args()     # (tools/sign_night.gd's fault: the night picture dropped, as before item 819)
static var _mask_break := "--paintmask-break" in OS.get_cmdline_user_args()     # (tools/painted_car.gd's fault: the mask ignored, body colour everywhere, as before item 833)
static var _clear_break := "--clearglass-break" in OS.get_cmdline_user_args()     # (tools/clear_glass.gd's fault: a see-through model material drawn solid, as before item 816)
static var _window_break := "--painted-break=window" in OS.get_cmdline_user_args()     # (tools/painted.gd and painted_block.gd's fault: one painted window blacked out, the rest the model's own; Codex row 743)


## A material in the given colour (a Color or a "#rrggbb" string).
## o: "rough", "metal", "unshaded", "snap", "glow" (+ "glow_power", "glow_on"), and "night": the share
## of the colour left at full night (the global oc_night), for a colour that stands in for daylight
## scattered in it (water: item 365), where a painted colour lit by the night's blue fill glows. Left out, 1.
static func mat(color, o: Dictionary = {}) -> ShaderMaterial:
	var c: Color = color if color is Color else Color.from_string(str(color), Color.GRAY)
	var key := ("u" if o.get("unshaded", false) else "s") + ("a" if c.a < 1.0 or o.get("clear", false) else "o") + ("s" if o.get("snap", true) else "n")
	if o.has("night") and float(o["night"]) < 1.0 and not _night_break:
		key += "d"
	if o.get("image") is Texture2D:
		if o.get("mask", false):
			key += "m"
		key += "lt" if o.get("night_light") is Texture2D else "t"
	var m := ShaderMaterial.new()
	m.shader = _shader(key)
	if key.contains("d"):
		m.set_shader_parameter("night_keep", clampf(float(o["night"]), 0.0, 1.0))
	if key.ends_with("t"):
		m.set_shader_parameter("image", o["image"])
		m.set_shader_parameter("use_vertex", 1.0 if o.get("vertex", false) else 0.0)
		m.set_shader_parameter("take_tint", 1.0 if o.get("tint", false) else 0.0)
		if key.contains("m"):     # (no letter before it is an "m": u/s, a/o, s/n, d)
			var r = o.get("roof", c)
			m.set_shader_parameter("roof", r if r is Color else Color.from_string(str(r), c))
			m.set_shader_parameter("bare", Color.WHITE)
		if key.ends_with("lt"):
			m.set_shader_parameter("night_light", o["night_light"])
	m.set_shader_parameter("albedo", c)
	m.set_shader_parameter("rough", float(o.get("rough", 1.0)))
	m.set_shader_parameter("metal", float(o.get("metal", 0.0)))
	if o.has("glow"):
		var g: Color = o["glow"] if o["glow"] is Color else Color.from_string(str(o["glow"]), Color.WHITE)
		m.set_shader_parameter("glow", g)
		m.set_meta("glow_power", float(o.get("glow_power", 2.5)))
		m.set_shader_parameter("glow_power", m.get_meta("glow_power") if o.get("glow_on", true) else 0.0)
	return m


## Smoke that is lit by the scene (so it is dark at night, not a glowing grey: pool P85) and
## that thickens, spreads and thins away over a puff's life, so no puff vanishes at full size.
## Gives `bits` its colour ramp and growth, and returns the material for its mesh.
static func fading_smoke(bits: CPUParticles3D, colour: Color) -> StandardMaterial3D:
	var soot := StandardMaterial3D.new()
	soot.albedo_color = Color.WHITE
	soot.vertex_color_use_as_albedo = true
	soot.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	soot.roughness = 1.0
	soot.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	var thin := Gradient.new()
	thin.set_color(0, Color(colour, colour.a * 0.5))
	thin.set_color(1, Color(colour.lightened(0.15), 0.0))
	thin.add_point(0.15, colour)
	thin.add_point(0.6, Color(colour.lightened(0.08), colour.a * 0.6))
	bits.color_ramp = thin
	var grow := Curve.new()
	grow.add_point(Vector2(0.0, 0.55))
	grow.add_point(Vector2(1.0, 1.0))
	bits.scale_amount_curve = grow
	bits.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return soot


static func tint(m: ShaderMaterial, color: Color) -> void:
	m.set_shader_parameter("albedo", color)


## A burnt wreck (item 833): every colour a material draws goes most of the way to soot: its own,
## and a painted car's roof and bare trim too (a police car's white must not stay white).
static func burn(m: ShaderMaterial, k: float = 0.85) -> void:
	var soot := Color(0.05, 0.05, 0.05)
	for p in ["albedo", "roof", "bare"]:
		var c = m.get_shader_parameter(p)
		if c is Color:
			m.set_shader_parameter(p, (c as Color).lerp(soot, k))
	m.set_shader_parameter("rough", 1.0)


static func color_of(m: ShaderMaterial) -> Color:
	return m.get_shader_parameter("albedo")


## Switch a material's glow on or off. Give a colour and power to change them too.
static func glow(m: ShaderMaterial, on: bool, color = null, power: float = -1.0) -> void:
	if color != null:
		m.set_shader_parameter("glow", color)
	if power >= 0.0:
		m.set_meta("glow_power", power)
	m.set_shader_parameter("glow_power", float(m.get_meta("glow_power", 2.5)) if on else 0.0)


static func is_glowing(m: ShaderMaterial) -> bool:
	var p = m.get_shader_parameter("glow_power")
	return p != null and float(p) > 0.0


static func glow_color(m: ShaderMaterial) -> Color:
	var g = m.get_shader_parameter("glow")
	return g if g is Color else Color.BLACK


## Gives an imported model (from Mods.model) the game's materials. Each surface is
## recoloured by the NAME of the material it had in the model file, its "role":
## colors = {"shirt": Color.RED} paints every "shirt" surface red, and roles not
## listed keep the model's own colour. Returns role -> material (one per role, so
## Look.tint / Look.glow on it changes every part with that role).
##
## share = true: every model converted from the same file with the same colours uses
## the SAME materials, instead of a set of its own. Right for things that are never
## recoloured or lit up one at a time (a gun, a bin, a hydrant): fewer materials for the
## machine to keep and draw. Wrong for anything whose materials are changed later with
## Look.tint or Look.glow, because the change would show on all of them.
static func convert(root: Node, colors: Dictionary = {}, share: bool = false) -> Dictionary:
	var by_role: Dictionary = {}
	var meshes: Array = root.find_children("*", "MeshInstance3D", true, false)
	if root is MeshInstance3D:
		meshes.append(root)
	for mi: MeshInstance3D in meshes:
		if mi.mesh == null:
			continue
		for i in mi.mesh.get_surface_count():
			var src: Material = mi.mesh.surface_get_material(i)
			var role := str(src.resource_name) if src else ""
			if not by_role.has(role):
				by_role[role] = shared_for(src, true, colors) if share else _converted(src, colors)
			mi.set_surface_override_material(i, by_role[role])
		if mi.mesh.get_surface_count() > 0 and _all_clear(mi):     # (item 816: a pane of glass casts no shadow; it is a mesh of its own, so the walls still do)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return by_role


## Item 816: does every surface of `mi` wear a see-through material (a model's glass)?
static func _all_clear(mi: MeshInstance3D) -> bool:
	for i in mi.mesh.get_surface_count():
		if not is_clear(mi.get_active_material(i)):
			return false
	return true


## Is `m` one of the game's see-through materials (drawn after the solid ones, in the transparent pass)?
static func is_clear(m: Material) -> bool:
	return m is ShaderMaterial and m.shader != null and m.shader.code.contains("ALPHA =")


## Is a model's own material `src` see-through (glTF alpha blend: Godot imports it as alpha, or
## alpha with a depth pre-pass)? Item 816: the shop's glass_clear, factor 1, its alpha in its image.
static func _source_clear(src: Material) -> bool:
	if _clear_break or not (src is BaseMaterial3D):
		return false
	var t: int = (src as BaseMaterial3D).transparency
	return t == BaseMaterial3D.TRANSPARENCY_ALPHA or t == BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS


## The material convert() makes for a model's own material `src`.
static func _converted(src: Material, colors: Dictionary) -> Material:
	var role := str(src.resource_name) if src else ""
	var c = colors.get(role)
	var rough := 0.9
	var o := {}
	if src is BaseMaterial3D:
		rough = src.roughness
		if c == null:
			c = src.albedo_color
		if src.albedo_texture != null and not _painted_break:     # (item 809: a painted model keeps its image)
			o = {"image": painted_image(src.albedo_texture), "vertex": src.vertex_color_use_as_albedo, "tint": role in TINTED_ROLES}
			if role == MASKED_ROLE and not _mask_break:     # (item 833: a painted car's body, roof and bare trim in one surface)
				o["mask"] = true
				o["roof"] = colors.get("roof", c)
			if src.emission_enabled and src.emission_texture != null and not _nolight_break:     # (item 819: the light on a sign at night)
				o["night_light"] = painted_image(src.emission_texture)
	o["rough"] = rough
	if _source_clear(src):
		o["clear"] = true
	return mat(c if c != null else Color.GRAY, o)


## The image a painted model's material draws (item 809): the model's own when it already has
## mipmaps (an imported .glb's); otherwise one copy with them made, and squeezed to the card's
## block format (S3TC, else ETC2) where this machine can, so a 512 image is 171 kB, not 1,365.
## Made once per image, shared by every material that uses it.
static func painted_image(tex: Texture2D) -> Texture2D:
	var id := tex.get_instance_id()
	if _images.has(id):
		return _images[id]
	var out: Texture2D = tex
	var img := tex.get_image()
	if img != null and not img.has_mipmaps():
		img = img.duplicate() as Image
		if img.is_compressed():
			img.decompress()
		img.generate_mipmaps()
		var squeeze := -1
		if RenderingServer.has_os_feature("s3tc"):
			squeeze = Image.COMPRESS_S3TC
		elif RenderingServer.has_os_feature("etc2"):
			squeeze = Image.COMPRESS_ETC2
		# GPU support does not imply an encoder. The player zip uses the editor
		# binary. Export templates can sample the mipmaps but cannot encode them.
		if squeeze >= 0 and OS.has_feature("editor"):
			var packed := img.duplicate() as Image
			if packed.compress(squeeze, Image.COMPRESS_SOURCE_SRGB) == OK:
				img = packed
		out = ImageTexture.create_from_image(img)
	if _art_break and out.get_image() != null:    # (tools/painted.gd's fault: wrong art of the same size, the model's own sheet mirrored)
		var wrong := out.get_image().duplicate() as Image
		if wrong.is_compressed():
			wrong.decompress()
		wrong.clear_mipmaps()
		wrong.flip_x()
		wrong.generate_mipmaps()
		if OS.has_feature("editor") and RenderingServer.has_os_feature("s3tc"):
			wrong.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_SRGB)
		out = ImageTexture.create_from_image(wrong)
	if _window_break and out.get_image() != null:    # (the first window of mods/base/painted.json, [26, 44, 150, 140] of 512, painted black)
		var dark := out.get_image().duplicate() as Image
		if dark.is_compressed():
			dark.decompress()
		dark.clear_mipmaps()
		var k := dark.get_width() / 512.0
		dark.fill_rect(Rect2i(Vector2i(Vector2(26, 44) * k), Vector2i(Vector2(124, 96) * k)), Color.BLACK)
		dark.generate_mipmaps()
		if RenderingServer.has_os_feature("s3tc"):
			dark.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_SRGB)
		out = ImageTexture.create_from_image(dark)
	_images[id] = out
	return out


## Gives one copy of a model (every mesh under `root`) its own wall colour (item 809): its painted
## surfaces of a tinted role wear it, over the shared material. A flat-coloured model ignores it.
static func wall_tint(root: Node, color: Color) -> void:
	var meshes: Array = root.find_children("*", "GeometryInstance3D", true, false)
	if root is GeometryInstance3D:
		meshes.append(root)
	for g: GeometryInstance3D in meshes:
		if _has_painted(g):
			g.set_instance_shader_parameter("wall_tint", Color(color, 1.0))


static func _has_painted(g: GeometryInstance3D) -> bool:
	if not (g is MeshInstance3D) or (g as MeshInstance3D).mesh == null:
		return false
	var mi := g as MeshInstance3D
	for s in mi.mesh.get_surface_count():
		var m := mi.get_active_material(s)
		if m is ShaderMaterial and m.shader != null and m.shader.code.contains("instance uniform vec4 wall_tint"):
			return true
	return false


## The one material convert(.., share = true) gives every model whose material is `src` (made
## here if none is yet and `make`; null if not). The kept city names it "look" (core/baked.gd).
static func shared_for(src: Material, make: bool = true, colors: Dictionary = {}) -> Material:
	var role := str(src.resource_name) if src else ""
	var c = colors.get(role)
	if c == null and src is BaseMaterial3D:
		c = src.albedo_color
	var key := "%d|%s|%s" % [src.get_instance_id() if src else 0, role, c]
	if not _shared.has(key):
		if not make:
			return null
		_shared[key] = _converted(src, colors)
	return _shared[key]


## Adds the corner snapping to a spatial shader. The code needs a `//@snap` line
## inside vertex(), after anything that moves VERTEX.
static func with_snap(code: String) -> String:
	if not code.contains("//@snap"):
		push_error("Look.with_snap: the shader has no //@snap line in vertex().")
		return code
	register()
	return code.replace("shader_type spatial;", "shader_type spatial;\n" + SNAP_UNIFORM).replace("//@snap", SNAP_CODE)


static func _shader(key: String) -> Shader:
	if not _shaders.has(key):
		register()
		var code := SURFACE
		if key[0] == "u":
			code = code.replace("//@mode", "render_mode unshaded;")
		if key[1] == "a":
			# item 816: a painted see-through surface keeps its image's alpha (times the colour's)
			code = code.replace("//@alpha", "ALPHA = albedo.a * texture(image, UV).a;" if key.ends_with("t") else "ALPHA = albedo.a;")
		if key.length() > 3 and key[3] == "d":
			code = code.replace("uniform float rough", "global uniform float oc_night;\nuniform float night_keep = 1.0;\nuniform float rough")
			code = code.replace("//@night", "ALBEDO *= mix(1.0, night_keep, clamp(oc_night, 0.0, 1.0));")
		if key.ends_with("t"):         # (item 809: a painted model's image, its corner shade and a wall tint each copy may have)
			code = code.replace("uniform float rough", PAINTED_UNIFORMS + "uniform float rough")
			if key.contains("m"):     # (item 833)
				code = code.replace("uniform float rough", PAINT_MASK_UNIFORMS + "uniform float rough")
				code = code.replace("ALBEDO = albedo.rgb;", PAINT_MASK_ALBEDO)
			else:
				code = code.replace("ALBEDO = albedo.rgb;", PAINTED_ALBEDO)
		if key.ends_with("lt"):        # (item 819: a painted model's light at night)
			var add := NIGHT_LIGHT_UNIFORMS
			if not code.contains("global uniform float oc_night"):
				add = "global uniform float oc_night;\n" + add
			code = code.replace("uniform float rough", add + "uniform float rough")
			code = code.replace("EMISSION = glow * glow_power;", "EMISSION = glow * glow_power;" + NIGHT_LIGHT)
		var s := Shader.new()
		s.code = with_snap(code) if key[2] == "s" else code
		_shaders[key] = s
	return _shaders[key]


## The global number every material reads. Safe to call more than once.
static func register() -> void:
	if _registered:
		return
	_registered = true
	global_number("oc_snap")
	# How many lines the finished picture is cut down to (0: it is not). Fine patterns fade out sooner when it is.
	global_number("oc_lines")


static var _added_globals := {}

## Makes a number every material can read, starting at 0. project.godot lists the same
## numbers under [shader_globals], so that the editor can draw the game's materials (the
## preview scenes: see tools/preview.gd); where it does, the number is already there.
static func global_number(number: String) -> void:
	# RenderingServer keeps runtime globals when Leave rebuilds the title scene.
	if not ProjectSettings.has_setting("shader_globals/" + number) and not _added_globals.has(number):
		RenderingServer.global_shader_parameter_add(number, RenderingServer.GLOBAL_VAR_TYPE_FLOAT, 0.0)
		_added_globals[number] = true


## Apply the retro rules. `host` is any node in the scene; the screen pass is
## added under it the first time, on a layer below the HUD so text stays sharp.
static func apply(host: Node, on: bool, lines: float, wobble: float, colors: float, dither: float = 0.4) -> void:
	register()
	var snap := 0.0
	if on and wobble > 0.0:
		snap = (lines if lines > 0.0 else 720.0) / wobble
	_snap = snap
	RenderingServer.global_shader_parameter_set("oc_snap", snap)
	RenderingServer.global_shader_parameter_set("oc_lines", lines if on else 0.0)
	if DisplayServer.get_name() == "headless":
		return
	if _screen == null or not is_instance_valid(_screen):
		var layer := CanvasLayer.new()
		layer.name = "LookScreen"
		layer.layer = 0
		host.add_child(layer)
		_screen = ColorRect.new()
		_screen.set_anchors_preset(Control.PRESET_FULL_RECT)
		_screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var sm := ShaderMaterial.new()
		var s := Shader.new()
		s.code = SCREEN
		sm.shader = s
		_screen.material = sm
		layer.add_child(_screen)
	_screen.visible = on and (lines > 0.0 or colors > 1.0)
	var mat_s: ShaderMaterial = _screen.material
	mat_s.set_shader_parameter("lines", lines)
	mat_s.set_shader_parameter("levels", colors)
	mat_s.set_shader_parameter("dither", dither)


## What is switched on right now (for tests).
static func state() -> Dictionary:
	return {
		"snap": _snap,
		"screen": _screen != null and is_instance_valid(_screen) and _screen.visible,
	}
