extends Control
## What being in the water is like for this machine's player: with the camera under the
## surface the screen takes the colour of the water and everything heard is muffled, and
## while the lungs are not full a bar beside the health shows how much breath is left.
##
## The settings are a data file, hud/water.json in a mod. A later mod's file of the same
## name replaces an earlier one's:
##     { "color": "#17485e", "wash": 0.5, "muffle_hz": 700,
##       "bar": "#8fd8ff", "bar_low": "#ff6a55", "low_at": 0.25, "bar_back": "#ffffff24", "bar_size": [80, 8] }
##   color, wash   the colour laid over the view under water, and how solid it is (0..1)
##   muffle_hz     under water, everything on the Master bus is low-passed here (0 = leave the sound alone)
##   bar, bar_low  the breath bar's colour, and its colour once no more than "low_at" (0..1) is left
##   bar_back      what is behind it          bar_size   its width and height in pixels
##
## For script mods, through get_tree().current_scene.water_view:
##     water_view.under      true while this machine's camera is under water
##     water_view.breath     what the bar shows, 0..1 (this machine's own player)
##     water_view.stats      {"went_under": times the camera has gone under}
##     water_view.ring(at, strength)   a splash's ring on the water there (eight at once; a ninth takes the oldest's place)
## Event (this machine only): view_under_water {under}.
## The look of the water itself is core/water.gdshader; sheet() makes its material for core/city.gd.
## A player's own swimming is in core/player.gd; drowning harm is the host's (core/combat.gd).

const DEFAULTS := {"color": "#17485e", "wash": 0.5, "muffle_hz": 700.0, "bar": "#8fd8ff", "bar_low": "#ff6a55", "low_at": 0.25,
	"bar_back": "#ffffff24", "bar_size": [80, 8]}

const Look := preload("res://core/look.gd")
const RING_FOR := 2.5              # seconds a ring lasts (core/water.gdshader fades it by then)
const WAKE_NEAR := 70.0            # metres from the eye within which boats and swimmers leave rings
# Under water the view wavers, and takes the water's colour (the rect's own).
const WAVER := """
shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform float pixels = 3.5;         // how far a pixel moves, on a 1080-line screen
void fragment() {
	vec2 p = SCREEN_UV * vec2(SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x, 1.0);
	vec2 off = vec2(sin(p.y * 19.0 + TIME * 1.7 + sin(p.x * 7.0 + TIME)), cos(p.x * 15.0 - TIME * 1.3 + sin(p.y * 6.0)));
	COLOR = vec4(mix(texture(screen, SCREEN_UV + off * pixels / 1080.0).rgb, COLOR.rgb, COLOR.a), 1.0);
}
"""

static var _ripples: NoiseTexture2D      # one picture of ripples for every sheet
static var _plain := "--water-plain" in OS.get_cmdline_user_args()     # the flat colour as before, to set a picture beside

static var _break := _break_asked()     # testing (tools/water_look.gd)

var main: Node
var _rings: Array = []             # [where, seconds since, strength], newest last
var _wake_in := 0.0
var conf: Dictionary = DEFAULTS.duplicate()
var under := false
var breath := 1.0
var stats := {"went_under": 0}
var bar: Control                   # the breath bar (a Ui.Bar); its parent holds it and its name
var _wash: ColorRect
var _muffle := -1                  # where the low-pass sits among the Master bus's effects, or -1


static func _break_asked() -> String:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--waterlook-break="):
			return arg.get_slice("=", 1)
	return ""


## The material of one sheet of water: `o` is what Look.mat() takes ("rough", "metal", "night").
static func sheet(color: Color, o: Dictionary) -> ShaderMaterial:
	if _plain or "--waternight-break" in OS.get_cmdline_user_args():
		return Look.mat(color, o)
	if _ripples == null:
		var noise := FastNoiseLite.new()
		noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		noise.seed = 7
		noise.frequency = 0.022
		noise.fractal_octaves = 4
		_ripples = NoiseTexture2D.new()
		_ripples.width = 256
		_ripples.height = 256
		_ripples.seamless = true
		_ripples.as_normal_map = true
		_ripples.bump_strength = 6.0
		_ripples.generate_mipmaps = true
		_ripples.noise = noise
	var m := ShaderMaterial.new()
	m.shader = preload("res://core/water.gdshader")
	m.set_shader_parameter("albedo", color)
	m.set_shader_parameter("night_keep", clampf(float(o.get("night", 1.0)), 0.0, 1.0))
	m.set_shader_parameter("rough", float(o.get("rough", 0.08)))
	m.set_shader_parameter("metal", float(o.get("metal", 0.2)))
	m.set_shader_parameter("ripples", _ripples)
	return m


func setup(m: Node) -> void:
	main = m
	name = "WaterView"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "water":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.hud.add_child(self)
	main.hud.move_child(self, 0)       # under the words on the screen
	_wash = ColorRect.new()
	_wash.set_anchors_preset(Control.PRESET_FULL_RECT)
	_wash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var c := Color.from_string(str(conf["color"]), Color(0.09, 0.28, 0.37))
	_wash.color = Color(c.r, c.g, c.b, clampf(float(conf["wash"]), 0.0, 1.0))
	_wash.visible = false
	if not _plain:
		var waver := ShaderMaterial.new()
		waver.shader = Shader.new()
		waver.shader.code = WAVER
		_wash.material = waver
	add_child(_wash)
	var size_of: Array = conf["bar_size"]
	bar = main.vital("BREATH", float(size_of[0]), float(size_of[1]), Color.from_string(str(conf["bar"]), Color.WHITE))
	bar.back = Color.from_string(str(conf["bar_back"]), bar.back)
	bar.get_parent().hide()
	if float(conf["muffle_hz"]) > 0.0:
		for e in AudioServer.get_bus_effect_count(0):
			if AudioServer.get_bus_effect(0, e).has_meta("water_muffle"):
				_muffle = e              # an earlier WaterView's (the scene was reloaded): reuse it
		if _muffle < 0:
			var low := AudioEffectLowPassFilter.new()
			low.set_meta("water_muffle", true)
			low.cutoff_hz = float(conf["muffle_hz"])
			AudioServer.add_bus_effect(0, low)
			_muffle = AudioServer.get_bus_effect_count(0) - 1
		AudioServer.set_bus_effect_enabled(0, _muffle, false)
		AudioServer.set_bus_effect_enabled(0, _muffle, false)


func _exit_tree() -> void:
	if _muffle >= 0:
		AudioServer.set_bus_effect_enabled(0, _muffle, false)


## A splash's ring on the water at `at`: strength 1 is a person going in.
func ring(at: Vector3, strength: float = 1.0) -> void:
	_rings.append([Vector2(at.x, at.z), 0.0, clampf(strength, 0.0, 1.5)])
	if _rings.size() > 8 and _break != "nine":
		_rings.pop_front()


func _draw_rings(delta: float) -> void:
	if _rings.is_empty() or _break == "ring":
		return
	for r in _rings:
		r[1] += delta
	_rings = _rings.filter(func(r): return r[1] < RING_FOR)
	var all := PackedVector4Array()
	for r in _rings:
		all.append(Vector4(r[0].x, r[0].y, r[1], r[2]))
	all.resize(8)                      # (the rest are zeros, no ring; written once more when the last has gone)
	for s in get_tree().get_nodes_in_group("water_sheets"):
		s.material_override.set_shader_parameter("rings", all)


## Boats under way and people swimming, near the eye, leave rings behind them.
func _wakes(delta: float, eye: Vector3, city: Node) -> void:
	_wake_in -= delta
	if _wake_in > 0.0 or _break == "wake":
		return
	_wake_in = 0.45
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.get("boat") is Dictionary and not v.boat.is_empty() and v.linear_velocity.length() > 1.5 and v.global_position.distance_to(eye) < WAKE_NEAR:
			ring(v.global_position + v.global_basis.z * 1.5, clampf(v.linear_velocity.length() / 10.0, 0.3, 1.0))
	for p in main.players.get_children():
		if str(p.get("stance")) == "swim" and p.global_position.distance_to(eye) < WAKE_NEAR and absf(float(city.water_over(p.global_position)) - p.global_position.y) < 2.0:
			ring(p.global_position, 0.35)


func _process(delta: float) -> void:
	_draw_rings(delta)
	var cam := get_viewport().get_camera_3d()
	var city = main.get("city") if main else null
	var me: Node = main.local_player() if main and main.get("in_game") == true else null
	# Where the eye is: the camera, or with no camera (a machine with no screen) the player's own head.
	var eye := Vector3(0, INF, 0)
	if cam != null:
		eye = cam.global_position
	elif me != null and not me.in_car:
		eye = me.global_position + Vector3(0, 1.6, 0)
	var now_under: bool = city != null and main.get("in_game") == true and eye.y < float(city.water_over(eye))
	if eye.y < INF and city != null and not _plain and main.get("in_game") == true:
		_wakes(delta, eye, city)
	if now_under != under:
		under = now_under
		_wash.visible = under
		if _muffle >= 0:
			AudioServer.set_bus_effect_enabled(0, _muffle, under)
		if under:
			stats["went_under"] += 1
		Hooks.emit("view_under_water", {"under": under})
	var left: float = float(me.breath) if me != null else 1.0
	if not is_equal_approx(left, breath):
		breath = left
		bar.value = breath
		bar.colour = Color.from_string(str(conf["bar_low" if breath <= float(conf["low_at"]) else "bar"]), Color.WHITE)
	bar.get_parent().visible = breath < 0.999
