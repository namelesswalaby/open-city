extends RefCounted
## The wet ground's look (DEVLOG Iteration 287, Part 6; Windows 100).
##
## The weather's keeper calls  WetLook.apply(city, wet, rain)  whenever either changes (every
## frame is fine: it does nothing when they have not). It sets the two numbers every shader
## reads, oc_wet and oc_rain (as oc_night is set), and lays the wet pass
## (core/wet_pass.gdshader) over the plain ways' material while the ground is wet, taking it
## off when it is dry, so a dry day draws exactly what it drew before. With oc_wet 0 the wet's
## functions in a shader return at once.
## **Nothing is left for the first rain (Windows 856).** A shader or a pass met for the first time is
## built by the graphics card's driver before the next frame, and the first drizzle of a session
## stopped the game for 1.9 s on the Windows PC. So both shaders are made wet before they are first
## drawn, the passes are laid once behind the title and taken off when play begins (`getting_ready`),
## and the walk over the whole scene at the first rain is done a little a frame (step()).
## The laid ways (setts, slabs, chips: core/ways_pattern.gdshader) read the two numbers
## themselves. **Most streets are drawn by the squares' ground** (core/square.gd,
## GROUND_SHADER: asphalt, pavements, lots, verges in one shader every square shares), and
## that file is one of the stamp's: so the wet is put into the one shared Shader at run time,
## as soon as the city has made it (ground_wet()), never into square.gd's text. Water lies in
## puddles on the asphalt, less on paving (POOLS), least on grass and lots. The look's numbers
## are data: mods/base/looks/wet.json.
##
## The kept city is not touched (rule W8): the kept squares name their materials ("ways",
## "ways_pattern": core/baked.gd), and neither this file nor the shaders are among the
## files a square's stamp is made from (core/baked.gd, SHAPERS). Changing how wet it is
## bakes nothing again. tools/weather_look.gd holds to it.

const Look := preload("res://core/look.gd")
const BuildingDetail := preload("res://core/building_detail.gd")
const PASS := preload("res://core/wet_pass.gdshader")
const NUMBERS := {"darken": "wet_darken", "roughness": "wet_roughness", "puddle_size": "puddle_size",
	"puddles": "puddles", "puddle_darken": "puddle_darken", "rings": "rings", "ring_speed": "ring_speed",
	"grass_gloss": "grass_gloss", "gutter": "gutter", "gutter_width": "gutter_width", "wall_gloss": "wall_gloss",
	"wall_runs": "wall_runs", "roof_pools": "roof_pools", "roof_gloss": "roof_gloss"}

static var wet := 0.0
static var rain := 0.0
static var _data: Dictionary = {}
static var _pass: ShaderMaterial
static var _pattern_done: Material      # the laid ways' material the look's numbers were last put on
static var ground_shader: Shader = null   # the one made wet (by identity: a new scene brings a new shader)
static var ground_done := false          # the squares' ground shader carries the wet

## Where the wet goes into the ground's shader: its last two lines, as core/square.gd has them.
const GROUND_END := "\tALBEDO = col;\n\tROUGHNESS = 0.95;\n}"
const GROUND_WET := """	float oc_rough = 0.95;
	vec3 oc_n = NORMAL;
	bool oc_road = corner ? junction > 0.5 : (on_x || on_z);
	float oc_pools = oc_road ? 1.0 : (m < lot_half ? 0.15 : (ring > 0.5 && m < half_size - road_half ? 0.45 : 0.0));
	float oc_grass = oc_road ? 0.0 : wet_grassy(col);
	oc_pools *= 1.0 - oc_grass;
	wet_surface((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, TIME, VIEW_MATRIX, oc_pools, mix(1.0, grass_gloss, oc_grass), col, oc_rough, oc_n);   // the wet (core/wet_look.gd)
	float oc_gutter = road_half - (on_x ? min(west, east) : min(north, south));   // metres to the kerb (Windows P79)
	if (oc_road && !corner) {
		wet_gutter((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, TIME, VIEW_MATRIX, oc_gutter, col, oc_rough, oc_n);
	}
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


static var _registered := false


static func apply(city: Node, wet_now: float, rain_now: float) -> void:
	if not _registered:                 # (the keeper calls this every frame: ask the settings once)
		register()
		_registered = true
	wet_now = clampf(wet_now, 0.0, 1.0)
	rain_now = clampf(rain_now, 0.0, 1.0)
	if wet_now != wet:
		RenderingServer.global_shader_parameter_set("oc_wet", wet_now)
	if rain_now != rain:
		RenderingServer.global_shader_parameter_set("oc_rain", rain_now)
	wet = wet_now
	rain = rain_now
	if (wet > 0.0 or not break_unready) and city != null and city.get("_ground_shader") != null and (not ground_done or city.get("_ground_shader") != ground_shader):
		ground_wet(city)
	if (wet > 0.0 or not break_unready) and not buildings_done:
		buildings_wet()
	var laid_on := wet > 0.0 or getting_ready
	var ways = city.get("ways") if city != null else null
	if ways == null:
		return
	var plain: BaseMaterial3D = ways.get("_material")
	if plain != null:
		if laid_on and plain.next_pass != wet_pass():
			plain.next_pass = wet_pass()
		elif not laid_on and plain.next_pass == _pass and _pass != null:
			plain.next_pass = null
	var laid: ShaderMaterial = ways.get("_pattern_material")
	if laid != null and laid != _pattern_done:
		_numbers(laid)
		_pattern_done = laid
	models(city, laid_on)


## The models' outdoor materials (Windows 117): a platform's concrete and slabs, a stone wall, a
## slate roof. (Not a deck or timber: the covered bridge's are under its own roof, and a material
## does not know whether a roof is over it.) Each model's materials are named after their role (art/lib/oc_build.py,
## mat()), and a glb's materials are one set shared by every copy of it, so the wet pass is laid
## once on each material whose name holds a word of wet.json's "surfaces", with that word's pools
## and gloss, and taken off again when it is dry. While wet, every node added to the tree is
## looked at as it comes (a square streamed in, a block's scene), so a model first loaded in the
## rain wets too. The kept squares are not touched (W8): only the material resources change.
static var _surface_passes: Dictionary = {}    # word -> ShaderMaterial
static var _wetted: Dictionary = {}            # Material -> the pass laid on it
static var _watching := false
static var _tree: SceneTree
static var _to_walk: Array = []                # nodes still to be looked at by the walk, the next one last
static var getting_ready := false              # the passes are laid though it is dry (the keeper: behind the title)
static var break_unready := "--firstrain-break=unready" in OS.get_cmdline_user_args()     # (made fault: nothing is readied, as before Windows 856)
const WALK_USEC := 1500                        # the walk's share of a frame


static func models(city: Node, on: bool) -> void:
	if on and not _watching and city != null and city.is_inside_tree():
		_watching = true
		_tree = city.get_tree()
		_to_walk = [_tree.root]
		_tree.node_added.connect(_on_added)
		if break_unready:
			step(1 << 40)
	elif not on and _watching:
		_watching = false
		_to_walk.clear()
		if _tree and _tree.node_added.is_connected(_on_added):
			_tree.node_added.disconnect(_on_added)
		for m: Material in _wetted:
			if is_instance_valid(m) and m.next_pass == _wetted[m]:
				m.next_pass = null
		_wetted.clear()


static func _on_added(node: Node) -> void:
	if node is MeshInstance3D:
		_wet_mesh(node)


## The next part of the walk over the scene: the keeper calls it every frame, and it stops after `usec`.
## What is added meanwhile is looked at as it comes.
static func step(usec: int = WALK_USEC) -> void:
	if _to_walk.is_empty():
		return
	var until := Time.get_ticks_usec() + usec
	while not _to_walk.is_empty():
		var node = _to_walk.pop_back()
		if not is_instance_valid(node):
			continue
		if node is MeshInstance3D:
			_wet_mesh(node)
		_to_walk.append_array(node.get_children())
		if Time.get_ticks_usec() >= until:
			return


static func _wet_mesh(mi: MeshInstance3D) -> void:
	var mesh := mi.mesh
	if mesh == null:
		return
	for s in mesh.get_surface_count():
		_wet_material(mesh.surface_get_material(s))
		_wet_material(mi.get_surface_override_material(s))


static func _wet_material(m: Material) -> void:
	if m == null or not m is BaseMaterial3D or _wetted.has(m) or m.next_pass != null:
		return
	var word := surface_of(m.resource_name)
	if word == "":
		return
	var layer: ShaderMaterial = _surface_passes.get(word)
	if layer == null:
		var conf: Dictionary = data().get("surfaces", {}).get(word, {})
		layer = ShaderMaterial.new()
		layer.shader = PASS
		layer.render_priority = 1
		_numbers(layer)
		layer.set_shader_parameter("pools", float(conf.get("pools", 0.0)))
		layer.set_shader_parameter("gloss", float(conf.get("gloss", 1.0)))
		_surface_passes[word] = layer
	m.next_pass = layer
	_wetted[m] = layer


## The word of wet.json's "surfaces" a material's name holds ("" for none): the role is the
## name, or its first part before an underscore or a dot ("concrete_dark", "deck.001").
static func surface_of(material_name: String) -> String:
	var surfaces: Dictionary = data().get("surfaces", {})
	var n := material_name.to_lower()
	if surfaces.has(n):
		return n
	for cut in ["_", ".", " "]:
		var first := n.get_slice(cut, 0)
		if surfaces.has(first):
			return first
	return ""


## Puts the wet into the squares' shared ground shader (once; every square's ground material
## uses that one Shader, kept squares too: core/baked.gd builds them on it), before it is first drawn. False if the
## shader is not made yet or is not the text this expects (then the ground stays dry, and
## tools/weather_look.gd's G3 says so).
static func ground_wet(city: Node) -> bool:
	var shader: Shader = city.get("_ground_shader")
	if shader == null:
		return false
	if ground_done and shader == ground_shader:
		return true
	var code := shader.code
	if not code.contains(GROUND_END) or not code.contains("shader_type spatial;"):
		push_warning("WetLook: the ground's shader is not the one this knows (core/square.gd, GROUND_SHADER); the ground is drawn dry.")
		return false
	register()
	code = code.replace(GROUND_END, GROUND_WET)
	code = code.replace("shader_type spatial;", "shader_type spatial;\n" + inlined())
	shader.code = code
	ground_done = true
	ground_shader = shader
	return true


## Puts the wet into the city's one building shader (Windows P79): every generated building's
## walls, footings and roofs are drawn by core/building_detail.gd's one material, kept squares
## too (core/baked.gd builds them on it). As with the ground, the text is changed at run time, before
## it is first drawn, never in building_detail.gd (one of the stamp's SHAPERS: W8), so a dry day
## looks as it did and bakes nothing again. False if the text is not what this expects.
const BUILDING_VERTEX := "\twpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;\n"
const BUILDING_END := "\tALBEDO = col;\n\tROUGHNESS = rough;\n\tEMISSION = glow;\n}"
const BUILDING_WET := """	vec3 oc_n = NORMAL;
	wet_building(wpos, smoothstep(0.75, 0.95, oc_wn.y), TIME, VIEW_MATRIX, col, rough, oc_n);   // the wet (core/wet_look.gd)
	ALBEDO = col;
	ROUGHNESS = rough;
	NORMAL = oc_n;
	EMISSION = glow;
}"""
static var buildings_done := false


static func buildings_wet() -> bool:
	if buildings_done:
		return true
	var mat: ShaderMaterial = BuildingDetail._the_material()
	var code := mat.shader.code
	if not code.contains(BUILDING_END) or not code.contains(BUILDING_VERTEX) or not code.contains("varying vec3 wpos;"):
		push_warning("WetLook: the buildings' shader is not the one this knows (core/building_detail.gd, SHADER); the buildings are drawn dry.")
		return false
	register()
	code = code.replace(BUILDING_END, BUILDING_WET)
	code = code.replace(BUILDING_VERTEX, BUILDING_VERTEX + "\toc_wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);\n")
	code = code.replace("wpos", "oc_bpos")    # (the wet's functions take a `wpos` of their own: a varying of that name clashes)
	code = code.replace("varying vec3 oc_bpos;", "varying vec3 oc_bpos;\nvarying vec3 oc_wn;\n" + inlined())
	mat.shader.code = code
	buildings_done = true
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
