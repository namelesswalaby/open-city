extends Control
## The flying instruments: shown for this machine's own player while they are at the
## controls of an aircraft (a vehicle whose file has "flight"; see core/vehicle.gd). One
## line at the bottom of the screen, in the middle, beside the driving HUD (main.vehicle_band):
## airspeed, height above the ground, climb, throttle (in a helicopter: the engine, on or off,
## and the rotor's revs), and a warning when the wing is close to letting go or has let go.
##
## The settings are a data file, hud/flight.json in a mod. A later mod's file of the same
## name replaces an earlier one's:
##     { "units": "knots", "height_units": "ft", "climb_units": "ft/min", "text": "#ffffff", "warn": "#ffcf5a", "stall": "#ff5a4a", "back": "#0d0f1499", "font_size": 15, "warn_at": 1.15 }
##   units         "knots", "mph", "m/s" or "km/h" for the airspeed (American by default: item 601)
##   height_units  "ft" or "m"           climb_units   "ft/min" or "m/s"
##   text      the readout's colour     warn, stall   its colour when slow, and when stalled
##   back      what is behind it        warn_at       "slow" is under this many times the stall speed, off the ground
##
## For script mods and tests, through get_tree().current_scene.flight_view:
##     flight_view.showing   is the readout up?           flight_view.line   the words on it
##     flight_view.state     "" (fine), "slow" or "stall"
##     flight_view.shown_climb   the climb as shown (smoothed; under 0.05 m/s it reads "0.0")
##     flight_view.panel_rect()  where the panel is on the screen (it keeps one size while the numbers change)

const DEFAULTS := {"units": "knots", "height_units": "ft", "climb_units": "ft/min", "text": "#ffffff", "warn": "#ffcf5a", "stall": "#ff5a4a", "back": "#0d0f1499", "font_size": 15, "warn_at": 1.15}
const Ui := preload("res://core/ui.gd")
const PER := {"m/s": 1.0, "km/h": 3.6, "knots": 1.944, "mph": 2.236936}
const HEIGHT_PER := {"m": 1.0, "ft": 3.28084}
const CLIMB_PER := {"m/s": 1.0, "ft/min": 196.850}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var showing := false
var line := ""
var state := ""
var shown_climb := 0.0                # the climb and airspeed as shown: smoothed over a few frames (item 356)
var shown_speed := 0.0
var shown_height := 0.0
var _panel: PanelContainer
var _words: Label                    # (kept for mods that looked for it: the first field)
var _row: HBoxContainer
var _fields: Array = []              # one Label a value, each its own fixed width, so the panel never moves with its numbers (item 356)
var unsteady := false              # the readout as before item 356 (no fixed widths, no smoothing, no dead band): tools/heli_still.gd --helistill-break
var _sized := ""                     # the units and the kind of craft the fields were last measured for

const DEAD := 0.05                   # a climb under this (m/s) is shown as 0.0, with no sign: a body rocking on its skids
const SMOOTH := 0.25                 # how long (s) the shown climb and airspeed take to follow (a first-order lag)
const GAP := "    "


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
	_panel = Ui.place(Ui.panel(14, 6, Color.from_string(str(conf["back"]), Ui.BACK)), Ui.MID | Control.SIZE_EXPAND, Ui.END)
	_panel.name = "Flight"
	_row = HBoxContainer.new()
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_row.add_theme_constant_override("separation", 0)
	_panel.add_child(_row)
	for i in 6:                      # airspeed, height, climb, engine or throttle, rotor, warning
		var f := Ui.label("", int(conf["font_size"]))
		f.clip_text = true
		_row.add_child(f)
		_fields.append(f)
	_words = _fields[0]
	_panel.hide()
	main.vehicle_band.add_child(_panel)      # in the band above the bottom row, beside the driving HUD


## Each field as wide as the widest it can be: its template with every 8 made the font's
## widest figure, so "Climb -0.4" and "Climb +12.0", or a height of 9 m and of 10 m, take
## the same room, and the centred panel keeps one size and place while the numbers change.
func _measure(units: String, heli: bool) -> void:
	_sized = units + ("/heli" if heli else "/plane")
	var font: Font = _fields[0].get_theme_font("font")
	var fs := int(conf["font_size"])
	var wide := "8"
	var most := 0.0
	for d in "0123456789":
		var w := font.get_string_size(d, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		if w > most:
			most = w
			wide = d
	var hu := _height_units()
	var cu := _climb_units()
	var plates := ["Airspeed 8888 %s" % units, GAP + "Height 88888 %s" % hu, GAP + ("Climb +8888 %s" % cu if cu == "ft/min" else "Climb +88.8 %s" % cu),
		GAP + ("Engine OFF" if heli else "Throttle 888%"), GAP + "Rotor 888%", GAP + "STALL: let the nose down"]
	for i in plates.size():
		var w := font.get_string_size(plates[i].replace("8", wide), HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		if i == 3 and heli:
			w = maxf(w, font.get_string_size(GAP + "Engine on", HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x)
		_fields[i].custom_minimum_size.x = ceilf(w) + 2.0


func panel_rect() -> Rect2:
	return _panel.get_global_rect()


func _height_units() -> String:
	var u := str(conf.get("height_units", "ft"))
	return u if HEIGHT_PER.has(u) else "ft"


func _climb_units() -> String:
	var u := str(conf.get("climb_units", "ft/min"))
	return u if CLIMB_PER.has(u) else "ft/min"


## A climb as the readout shows it: one decimal, signed, but 0.0 with no sign near zero.
static func climb_text(v: float) -> String:
	if absf(v) < DEAD or absf(snappedf(v, 0.1)) < 0.05:
		return " 0.0"
	return "%+.1f" % v


func _process(delta: float) -> void:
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
	# Smoothed for showing only (the warnings below judge the true numbers): a body rocking
	# on its skids moves a few cm/s up and down each frame, and the readout should not.
	var k := 1.0 if unsteady or not showing else 1.0 - exp(-maxf(delta, 0.0) / SMOOTH)
	shown_climb = lerpf(shown_climb, vel.y, k)
	shown_speed = lerpf(shown_speed, airspeed, k)
	shown_height = lerpf(shown_height, maxf(height, 0.0), k)
	var now := ""
	if height > 1.5:
		if live and bool(craft.flight.get("stalled", false)):
			now = "stall"
		elif airspeed < stall * float(conf["warn_at"]):
			now = "slow"
	var units := str(conf["units"]) if PER.has(str(conf["units"])) else "m/s"
	var heli: bool = craft.fly.has("rotor")
	var hu := _height_units()
	var cu := _climb_units()
	var climb := ("%+.1f" % shown_climb if unsteady else climb_text(shown_climb))
	if cu == "ft/min":
		climb = "%+.0f" % (shown_climb * CLIMB_PER[cu]) if unsteady or absf(shown_climb) >= DEAD else "0"
	var parts := ["Airspeed %3.0f %s" % [shown_speed * float(PER[units]) if shown_speed > 0.25 or unsteady else 0.0, units],
		GAP + "Height %4.0f %s" % [shown_height * HEIGHT_PER[hu], hu], GAP + "Climb %s %s" % [climb, cu], "", "", ""]
	if heli:                           # a helicopter (item 240): its engine switch and the rotor's revs, not a throttle
		parts[3] = GAP + "Engine %s" % ("on" if bool(craft.get("engine_on")) else "OFF")
		if live:
			parts[4] = GAP + "Rotor %3.0f%%" % (float(craft.get("rotor_spin")) * 100.0)
	elif live:
		parts[3] = GAP + "Throttle %3.0f%%" % (maxf(float(craft.in_throttle), 0.0) * 100.0)
	if now == "stall":
		parts[5] = GAP + "STALL: let the nose down"
	elif now == "slow":
		parts[5] = GAP + "SLOW"
	var words := "".join(parts)
	if unsteady:
		for f in _fields:
			f.custom_minimum_size.x = 0.0
			f.clip_text = false
	elif _sized != units + ("/heli" if heli else "/plane"):
		_measure(units, heli)
	if words != line or now != state or not showing:
		showing = true
		line = words
		state = now
		var colour := Color.from_string(str(conf["stall" if state == "stall" else ("warn" if state == "slow" else "text")]), Color.WHITE)
		for i in _fields.size():
			_fields[i].text = parts[i]
			_fields[i].visible = parts[i] != ""
			_fields[i].add_theme_color_override("font_color", colour)
		_panel.show()
