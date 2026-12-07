extends RefCounted
## The wet ground's look (DEVLOG Iteration 287, Part 6; Windows 100).
##
## The weather's keeper calls  WetLook.apply(city, wet, rain)  whenever either changes (every
## frame is fine: it does nothing when they have not). It sets the two numbers every shader
## reads, oc_wet and oc_rain (as oc_night is set), and lays the wet pass
## (core/wet_pass.gdshader) over the plain ways' material while the ground is wet, taking it
## off when it is dry, so a dry day draws exactly what it drew before and costs nothing more.
## The laid ways (setts, slabs, chips: core/ways_pattern.gdshader) read the two numbers
## themselves. **Most streets are drawn by the squares' ground** (core/square.gd,
## GROUND_SHADER: asphalt, pavements, lots, verges in one shader every square shares), and
## that file is one of the stamp's: so the wet is put into the one shared Shader at run time,
## the first time the ground is wet (ground_wet()), never into square.gd's text. Water lies in
## puddles on the asphalt, less on paving (POOLS), least on grass and lots. The look's numbers
## are data: mods/base/looks/wet.json.
##
## The kept city is not touched (rule W8): the kept squares name their materials ("ways",
## "ways_pattern": core/baked.gd), and neither this file nor the shaders are among the
## files a square's stamp is made from (core/baked.gd, SHAPERS). Changing how wet it is
## bakes nothing again. tools/weather_look.gd holds to it.

const Look := preload("res://core/look.gd")
const PASS := preload("res://core/wet_pass.gdshader")
const NUMBERS := {"darken": "wet_darken", "roughness": "wet_roughness", "puddle_size": "puddle_size",
	"puddles": "puddles", "puddle_darken": "puddle_darken", "rings": "rings", "ring_speed": "ring_speed"}

static var wet := 0.0
static var rain := 0.0
static var _data: Dictionary = {}
static var _pass: ShaderMaterial
static var _pattern_done: Material      # the laid ways' material the look's numbers were last put on
static var ground_done := false          # the squares' ground shader carries the wet

## Where the wet goes into the ground's shader: its last two lines, as core/square.gd has them.
const GROUND_END := "\tALBEDO = col;\n\tROUGHNESS = 0.95;\n}"
const GROUND_WET := """	float oc_rough = 0.95;
	vec3 oc_n = NORMAL;
	bool oc_road = corner ? junction > 0.5 : (on_x || on_z);
	float oc_pools = oc_road ? 1.0 : (m < lot_half ? 0.15 : (ring > 0.5 && m < half_size - road_half ? 0.45 : 0.0));
	wet_ground((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, TIME, VIEW_MATRIX, oc_pools, col, oc_rough, oc_n);   // the wet (core/wet_look.gd)
	ALBEDO = col;
	ROUGHNESS = oc_rough;
	NORMAL = oc_n;
}"""


## Makes the two numbers (they are listed in project.godot too, for the editor).
static func register() -> void:
	Look.global_number("oc_wet")
	Look.global_number("oc_rain")


## The look's numbers, from every mod's looks/wet.json (a later mod's keys win).
static func data() -> Dictionary:
	if _data.is_empty():
		var looks: Dictionary = Mods.data("looks")
		for id in looks:
			if str(id).get_slice(":", 1) == "wet":
				_data.merge(looks[id], true)
	return _data


static func apply(city: Node, wet_now: float, rain_now: float) -> void:
	register()
	wet_now = clampf(wet_now, 0.0, 1.0)
	rain_now = clampf(rain_now, 0.0, 1.0)
	if wet_now != wet:
		RenderingServer.global_shader_parameter_set("oc_wet", wet_now)
	if rain_now != rain:
		RenderingServer.global_shader_parameter_set("oc_rain", rain_now)
	wet = wet_now
	rain = rain_now
	if wet > 0.0 and not ground_done and city != null:
		ground_wet(city)
	var ways = city.get("ways") if city != null else null
	if ways == null:
		return
	var plain: BaseMaterial3D = ways.get("_material")
	if plain != null:
		if wet > 0.0 and plain.next_pass != wet_pass():
			plain.next_pass = wet_pass()
		elif wet <= 0.0 and plain.next_pass == _pass and _pass != null:
			plain.next_pass = null
	var laid: ShaderMaterial = ways.get("_pattern_material")
	if laid != null and laid != _pattern_done:
		_numbers(laid)
		_pattern_done = laid


## Puts the wet into the squares' shared ground shader (once; every square's ground material
## uses that one Shader, kept squares too: core/baked.gd builds them on it). False if the
## shader is not made yet or is not the text this expects (then the ground stays dry, and
## tools/weather_look.gd's G3 says so).
static func ground_wet(city: Node) -> bool:
	if ground_done:
		return true
	var shader: Shader = city.get("_ground_shader")
	if shader == null:
		return false
	var code := shader.code
	if not code.contains(GROUND_END) or not code.contains("shader_type spatial;"):
		push_warning("WetLook: the ground's shader is not the one this knows (core/square.gd, GROUND_SHADER); the ground is drawn dry.")
		return false
	register()
	code = code.replace(GROUND_END, GROUND_WET)
	code = code.replace("shader_type spatial;", "shader_type spatial;\n" + inlined())
	shader.code = code
	ground_done = true
	return true


## The wet's shader text with the look's numbers written in as its uniforms' defaults: the
## ground's materials are each square's own and many, so the numbers go into the one shader.
static func inlined() -> String:
	var text := FileAccess.get_file_as_string("res://core/wet.gdshaderinc")
	var d := data()
	var find := RegEx.new()
	for key: String in NUMBERS:
		if d.has(key):
			find.compile("uniform float %s = [-0-9.]+;" % NUMBERS[key])
			text = find.sub(text, "uniform float %s = %s;" % [NUMBERS[key], "%.4f" % float(d[key])])
	return text


## The wet pass, made once, with the look's numbers on it.
static func wet_pass() -> ShaderMaterial:
	if _pass == null:
		_pass = ShaderMaterial.new()
		_pass.shader = PASS
		_pass.render_priority = 1
		_numbers(_pass)
	return _pass


static func _numbers(m: ShaderMaterial) -> void:
	var d := data()
	for key: String in NUMBERS:
		if d.has(key):
			m.set_shader_parameter(NUMBERS[key], float(d[key]))
