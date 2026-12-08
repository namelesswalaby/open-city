extends Control
## The flying instruments: shown for this machine's own player while they are at the
## controls of an aircraft (a vehicle whose file has "flight"; see core/vehicle.gd). One
## line at the bottom of the screen, in the middle, beside the driving HUD (main.vehicle_band):
## airspeed, height above the ground, climb, throttle (in a helicopter: the engine, on or off,
## and the rotor's revs), and a warning when the wing is close to letting go or has let go.
##
## The settings are a data file, hud/flight.json in a mod. A later mod's file of the same
## name replaces an earlier one's:
##     { "units": "m/s", "text": "#ffffff", "warn": "#ffcf5a", "stall": "#ff5a4a", "back": "#0d0f1499", "font_size": 15, "warn_at": 1.15 }
##   units     "m/s", "km/h" or "knots" for the airspeed (height is always metres)
##   text      the readout's colour     warn, stall   its colour when slow, and when stalled
##   back      what is behind it        warn_at       "slow" is under this many times the stall speed, off the ground
##
## For script mods and tests, through get_tree().current_scene.flight_view:
##     flight_view.showing   is the readout up?           flight_view.line   the words on it
##     flight_view.state     "" (fine), "slow" or "stall"

const DEFAULTS := {"units": "m/s", "text": "#ffffff", "warn": "#ffcf5a", "stall": "#ff5a4a", "back": "#0d0f1499", "font_size": 15, "warn_at": 1.15}
const Ui := preload("res://core/ui.gd")
const PER := {"m/s": 1.0, "km/h": 3.6, "knots": 1.944}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var showing := false
var line := ""
var state := ""
var _panel: PanelContainer
var _words: Label


func setup(m: Node) -> void:
	main = m
	name = "FlightView"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "flight":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.hud.add_child(self)
	_panel = Ui.place(Ui.panel(14, 6, Color.from_string(str(conf["back"]), Ui.BACK)), Ui.MID, Ui.END)
	_panel.name = "Flight"
	_words = Ui.label("", int(conf["font_size"]))
	_panel.add_child(_words)
	_panel.hide()
	main.vehicle_band.add_child(_panel)      # in the band above the bottom row, beside the driving HUD


func _process(_delta: float) -> void:
	var me: Node = main.local_player() if main and main.get("in_game") == true else null
	var craft: Node = me.vehicle if me != null and is_instance_valid(me.vehicle) else null
	if craft == null or not ("fly" in craft) or craft.fly.is_empty():
		if showing:
			showing = false
			line = ""
			state = ""
			_panel.hide()
		return
	# What this machine knows: on the host, and on a guest flying its own aircraft, the
	# flight sums themselves; on a guest whose aircraft the host moves, the speed it is told.
	var vel: Vector3 = craft.net_vel if craft.freeze else craft.linear_velocity
	var airspeed: float = maxf(vel.dot(craft.global_basis.z), 0.0)
	var stall: float = float(craft.fly.get("stall_speed", 25.0))
	var at: Vector3 = craft.global_position
	var height: float = at.y - main.ground(Vector3(at.x, 0.0, at.z)).y      # (ground() adds the height it is given)
	var live: bool = multiplayer.is_server() or bool(craft.predicting)
	var now := ""
	if height > 1.5:
		if live and bool(craft.flight.get("stalled", false)):
			now = "stall"
		elif airspeed < stall * float(conf["warn_at"]):
			now = "slow"
	var units := str(conf["units"]) if PER.has(str(conf["units"])) else "m/s"
	var words := "Airspeed %3.0f %s    Height %4.0f m    Climb %+5.1f m/s" % [airspeed * float(PER[units]), units, maxf(height, 0.0), vel.y]
	if craft.fly.has("rotor"):         # a helicopter (item 240): its engine switch and the rotor's revs, not a throttle
		words += "    Engine %s" % ("on" if bool(craft.get("engine_on")) else "OFF")
		if live:
			words += "    Rotor %3.0f%%" % (float(craft.get("rotor_spin")) * 100.0)
	elif live:
		words += "    Throttle %3.0f%%" % (maxf(float(craft.in_throttle), 0.0) * 100.0)
	if now == "stall":
		words += "    STALL: let the nose down"
	elif now == "slow":
		words += "    SLOW"
	if words != line or now != state or not showing:
		showing = true
		line = words
		state = now
		_words.text = line
		_words.add_theme_color_override("font_color", Color.from_string(str(conf["stall" if state == "stall" else ("warn" if state == "slow" else "text")]), Color.WHITE))
		_panel.show()
