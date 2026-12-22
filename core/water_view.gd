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
## Event (this machine only): view_under_water {under}.
## A player's own swimming is in core/player.gd; drowning harm is the host's (core/combat.gd).

const DEFAULTS := {"color": "#17485e", "wash": 0.5, "muffle_hz": 700.0, "bar": "#8fd8ff", "bar_low": "#ff6a55", "low_at": 0.25,
	"bar_back": "#ffffff24", "bar_size": [80, 8]}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var under := false
var breath := 1.0
var stats := {"went_under": 0}
var bar: Control                   # the breath bar (a Ui.Bar); its parent holds it and its name
var _wash: ColorRect
var _muffle := -1                  # where the low-pass sits among the Master bus's effects, or -1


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


func _process(_delta: float) -> void:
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
