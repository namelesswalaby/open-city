extends Control
## The flying instruments: shown for this machine's own player while they are at the
## controls of an aircraft (a vehicle whose file has "flight"; see core/vehicle.gd). One
## line at the bottom of the screen: airspeed, height above the ground, climb, throttle,
## and a warning when the wing is close to letting go or has let go.
##
## The settings are a data file, hud/flight.json in a mod. A later mod's file of the same
## name replaces an earlier one's:
##     { "units": "m/s", "text": "#ffffff", "warn": "#ffcf5a", "stall": "#ff5a4a", "back": "#00000080", "font_size": 16, "warn_at": 1.15 }
##   units     "m/s", "km/h" or "knots" for the airspeed (height is always metres)
##   text      the readout's colour     warn, stall   its colour when slow, and when stalled
##   back      what is behind it        warn_at       "slow" is under this many times the stall speed, off the ground
##
## For script mods and tests, through get_tree().current_scene.flight_view:
##     flight_view.showing   is the readout up?           flight_view.line   the words on it
##     flight_view.state     "" (fine), "slow" or "stall"

const DEFAULTS := {"units": "m/s", "text": "#ffffff", "warn": "#ffcf5a", "stall": "#ff5a4a", "back": "#00000080", "font_size": 16, "warn_at": 1.15}
const PER := {"m/s": 1.0, "km/h": 3.6, "knots": 1.944}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var showing := false
var line := ""
var state := ""


func setup(m: Node) -> void:
	main = m
	name = "FlightView"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "flight":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.hud.add_child(self)
	main.hud.move_child(self, 0)       # under the words on the screen


func _process(_delta: float) -> void:
	var me: Node = main.local_player() if main and main.get("in_game") == true else null
	var craft: Node = me.vehicle if me != null and is_instance_valid(me.vehicle) else null
	if craft == null or not ("fly" in craft) or craft.fly.is_empty():
		if showing:
			showing = false
			line = ""
			state = ""
			queue_redraw()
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
	if live:
		words += "    Throttle %3.0f%%" % (maxf(float(craft.in_throttle), 0.0) * 100.0)
	if now == "stall":
		words += "    STALL: let the nose down"
	elif now == "slow":
		words += "    SLOW"
	if words != line or now != state or not showing:
		showing = true
		line = words
		state = now
		queue_redraw()


func _draw() -> void:
	if not showing:
		return
	var font := get_theme_default_font()
	var px := int(conf["font_size"])
	var wide := font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var at := Vector2((size.x - wide) * 0.5, size.y - 128.0)
	draw_rect(Rect2(at - Vector2(10, px + 4), Vector2(wide + 20, px + 14)), Color.from_string(str(conf["back"]), Color(0, 0, 0, 0.5)))
	var key := "stall" if state == "stall" else ("warn" if state == "slow" else "text")
	draw_string(font, at, line, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color.from_string(str(conf[key]), Color.WHITE))
