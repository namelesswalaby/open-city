extends Node
## The driving HUD: shown for this machine's own player while they drive a vehicle, and
## gone (the node freed) the moment they are not at the wheel. It sits in the stack at the
## bottom of the screen, above the health and the weapons, on the right as shipped:
##   the speed       a number in km/h or mph (the options' "Speed in miles an hour", else
##                   the file's "units") and a dial whose ticks light up, to
##                   the vehicle's own "needle_top_kmh"
##   the gear        R moving backwards, N standing with no throttle, else 1, 2, 3...: the
##                   same make-believe gearbox the engine sound runs (core/car_sound.gd rev),
##                   so the number changes when the engine is heard to shift. Not on an
##                   aircraft, a bike, or a vehicle whose file says "gears": false
##   the vehicle's health   a bar that falls with damage, with a warning while it smokes
##                   and another while it burns
##   the handbrake   a light, lit while it is pulled (only on a vehicle that has one)
##   the radio       the station and the song (core/radio.gd), with the key or the pad's
##                   button that turns the dial (from the controls file's list of every control)
## The wanted level stays where it is (main.status_line).
##
## What a guest sees: its own car is simulated on its own machine (core/vehicle.gd,
## "predicting"), so the speed shown is the speed it feels; health and fire are the host's,
## shared with everyone.
##
## The settings are a data file, hud/driving.json in a mod (a later mod's replaces an
## earlier one's), and each vehicle's own file may say:
##     "hud": { "needle_top_kmh": 180, "gears": false, "health_word": "VAN" }
## The health bar's word is the vehicle's kind from the words' "kinds" (CAR, BIKE, HELI...),
## or its own "health_word". In an aircraft the speed is not shown here: the flying
## instruments' airspeed is the one speed on the screen.
## Nothing about one vehicle is in this script.
##
## For script mods and tests, through get_tree().current_scene.drive_hud:
##     drive_hud.panel       the HUD itself (a PanelContainer named "DrivingHud"), null when not driving
##     drive_hud.read        what it shows: {speed (in its units), units, speed_ms, needle (0..1),
##                           gear ("" none), health (0..1), warn ("", "smoke", "fire"), hand, station, song, artist, key}
##     drive_hud.units()     "km/h" or "mph" as chosen now

const Ui := preload("res://core/ui.gd")
const CarSound := preload("res://core/car_sound.gd")
const Controls := preload("res://core/controls.gd")
const Options := preload("res://core/options.gd")
const HelpView := preload("res://core/help_view.gd")
const PER := {"km/h": 3.6, "mph": 2.236936}
const DEFAULTS := {"units": "mph", "h": "end", "needle_top_kmh": 200.0, "font_size": 15, "speed_size": 30,
	"needle_size": [170, 8], "health_size": [170, 6], "low_at": 0.3, "bar_linger": 5.0, "bar_fade": 0.6, "still_kmh": 1.5, "radio_action": "radio_next",
	"colours": {"text": "#ffffff", "dim": "#ffffff8c", "back": "#0d0f1499", "needle": "#ffd866", "needle_back": "#ffffff24",
		"health": "#6cd06a", "health_low": "#ff5a4a", "hand_on": "#ff5a4a", "hand_off": "#ffffff30", "fire": "#ff7a2a"},
	"words": {"health": "CAR", "hand": "(P)", "fire": "ON FIRE: GET OUT", "smoke": "SMOKING", "radio_off": "Radio off",
		"kinds": {"car": "CAR", "bike": "BIKE", "boat": "BOAT", "tank": "TANK", "plane": "PLANE", "helicopter": "HELI"}},
	"show": {"speed": true, "gear": true, "health": true, "handbrake": true, "radio": true}}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate(true)
var panel: PanelContainer = null
var read: Dictionary = {}
var shown_for: Node = null          # the vehicle the HUD was made for
var stats := {"made": 0, "freed": 0}

var kind := ""                      # what is driven: car, bike, boat, tank, plane or helicopter (kind_of)
var health_word := ""               # the health bar's label: the words' "kinds" for it (item 240: a helicopter's said CAR)
var _speed: Label
var _unit: Label
var _gear: Label
var _dial: Control
var _location: Label
var _auto: Label
var _fraction := 0.0
var _location_left := 0.0
var _health: Ui.Bar
var _warn: Label
var _hand: Label
var _radio: Label
var _song: Label
var _artist: Label
var _badge: TextureRect
var _badge_station := ""
var _station_art := {}
var _key_box: HBoxContainer
var _key_for := ""                  # the markup the key box was drawn for
var _rev := {}                      # the gearbox's state for the car shown (CarSound.rev)
var _top_ms := 55.0
var _gears := true
var bar_wanted := false            # (for tests) the health bar means something now (item 457)
var bar_shown := 0.0               # (for tests) how much of the health bar is seen, 0 gone to 1 full
var _health_row: HBoxContainer
var _bar_quiet := 1.0e9            # seconds since the health bar last meant something
var _bar_last := -1.0              # the health last frame (a fall is a hit)
var _broken := false               # `-- --drivehud-break`: the speed shown in m/s, labelled as km/h (tools/drivehud.gd D2 must FAIL)
var _broken_freed := false         # `-- --drivehud-break=freed`: a panel with no car is left up, as before (tools/drivehud.gd D11 must FAIL)


func setup(m: Node) -> void:
	main = m
	name = "DriveHud"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "driving":
			conf = DEFAULTS.duplicate(true)
			for k in found[id]:
				if conf.get(k) is Dictionary and found[id][k] is Dictionary:
					(conf[k] as Dictionary).merge(found[id][k], true)
				else:
					conf[k] = found[id][k]
	_broken = "--drivehud-break" in OS.get_cmdline_user_args()
	_broken_freed = "--drivehud-break=freed" in OS.get_cmdline_user_args()
	main.add_child(self)


func units() -> String:
	var u := Options.speed_unit if Options.speed_unit != "" else str(conf["units"])
	return u if PER.has(u) else "km/h"


func _colour(key: String) -> Color:
	return Color.from_string(str(conf["colours"].get(key, "#ffffff")), Color.WHITE)


func _on(part: String) -> bool:
	return bool(conf["show"].get(part, true))


## The vehicle this machine's player is driving, or null.
func driving() -> Node:
	var me: Node = main.local_player() if main and main.get("in_game") == true else null
	if me == null or not is_instance_valid(me.vehicle):
		return null
	var car: Node = me.vehicle
	if not car.is_in_group("vehicles") or int(car.get("driver_id")) != multiplayer.get_unique_id():
		return null        # a passenger sees no HUD
	return car


func _process(delta: float) -> void:
	var car := driving()
	# A car removed from under its driver: the freed car is equal to null, as "nobody's at the wheel" is,
	# so the first test alone saw no change and the panel stayed up. A panel with no car goes too.
	if car != shown_for or (car != null and panel == null) or (car == null and panel != null and not _broken_freed):
		_free()
		if car != null:
			_make(car)
	if panel != null:
		_refresh(car, delta)


func _free() -> void:
	if panel != null:
		panel.queue_free()
		panel = null
		stats["freed"] += 1
	shown_for = null
	read = {}


func _make(car: Node) -> void:
	shown_for = car
	_rev = {}
	var def: Dictionary = Mods.data("vehicles").get(str(car.get("def_id")), {})
	var own: Dictionary = def["hud"] if def.get("hud") is Dictionary else {}
	var fly: Dictionary = car.get("fly") if car.get("fly") is Dictionary else {}
	var bike: Dictionary = car.get("bike") if car.get("bike") is Dictionary else {}
	kind = kind_of(car)
	_top_ms = float(own.get("needle_top_kmh", float(fly["top_speed"]) * 3.6 if fly.has("top_speed") else conf["needle_top_kmh"])) / 3.6
	_gears = _on("gear") and fly.is_empty() and bike.is_empty() and bool(own.get("gears", true))
	var size := int(conf["font_size"])
	var speed_here := _on("speed") and fly.is_empty()
	panel = Ui.panel(0, 0, Color.TRANSPARENT) if speed_here else Ui.panel(12, 8, _colour("back"))
	panel.name = "DrivingHud"
	panel.size_flags_horizontal = ({"begin": Ui.BEGIN, "mid": Ui.MID, "end": Ui.END}.get(str(conf["h"]), Ui.END)) | Control.SIZE_EXPAND
	var stack := VBoxContainer.new()
	stack.add_theme_constant_override("separation", 4)
	stack.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(stack)
	# The speed and the gear.
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 6)
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_speed = Ui.label("0", int(conf["speed_size"]), _colour("text"))
	_speed.custom_minimum_size.x = int(conf["speed_size"]) * 2.0
	_speed.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_unit = Ui.label(units(), size, _colour("dim"))
	_unit.size_flags_vertical = Control.SIZE_SHRINK_END
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_gear = Ui.label("", int(conf["speed_size"]), _colour("text"))
	_hand = Ui.label(str(conf["words"]["hand"]), size, _colour("hand_off"))
	_hand.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for n in [_speed, _unit, gap, _hand, _gear]:
		top.add_child(n)
	_speed.visible = speed_here
	_unit.visible = speed_here
	_gear.visible = _gears
	_hand.visible = _on("handbrake") and car.has_method("has_handbrake") and car.has_handbrake()
	if speed_here:
		_location_left = 0.0
		_dial = Control.new()
		_dial.custom_minimum_size = Vector2(276, 180)
		_dial.clip_contents = true
		_dial.draw.connect(_draw_dial)
		stack.add_child(_dial)
		_dial.add_child(top)
		top.position = Vector2(20, 30)
		top.size = Vector2(236, 44)
		gap.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		top.alignment = BoxContainer.ALIGNMENT_CENTER
		_speed.custom_minimum_size.x = 0
		_gear.add_theme_font_size_override("font_size", size)
		_gear.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_unit.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_location = Ui.label("", 19, Color("#63d6ff"))
		_location.position = Vector2(21, 76)
		_location.size = Vector2(234, 28)
		_location.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_location.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_dial.add_child(_location)
		_auto = Ui.label("", Ui.SMALL, _colour("text"))
		_auto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		stack.add_child(_auto)
	else:
		_dial = null
		stack.add_child(top)
	var ns: Array = conf["needle_size"]
	# The vehicle's health.
	var hrow := HBoxContainer.new()
	hrow.add_theme_constant_override("separation", 6)
	hrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var kinds: Dictionary = conf["words"].get("kinds", {}) if conf["words"].get("kinds") is Dictionary else {}
	health_word = str(own.get("health_word", kinds.get(kind, conf["words"]["health"])))
	var hname := Ui.label(health_word, Ui.SMALL, _colour("dim"))
	var hs: Array = conf["health_size"]
	_health = Ui.Bar.new().setup(float(hs[0]) - 40.0, float(hs[1]), _colour("health"))
	_health.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hrow.add_child(hname)
	hrow.add_child(_health)
	hrow.visible = _on("health")
	stack.add_child(hrow)
	_health_row = hrow
	_bar_quiet = 1.0e9             # a whole vehicle's bar starts hidden; a damaged one's comes in on the first frame
	_bar_last = -1.0
	bar_shown = 0.0
	_warn = Ui.label("", Ui.SMALL, _colour("fire"))
	_warn.hide()
	stack.add_child(_warn)
	# The radio.
	var rrow := HBoxContainer.new()
	rrow.add_theme_constant_override("separation", 6)
	rrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_key_box = HBoxContainer.new()
	_key_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_key_for = ""
	_badge_station = ""
	_badge = TextureRect.new()
	_badge.custom_minimum_size = Vector2(26, 26)
	_badge.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_badge.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_badge.hide()
	_radio = Ui.label("", Ui.SMALL, _colour("text"))
	_radio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_radio.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_key_box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	rrow.add_child(_badge)
	rrow.add_child(_radio)
	rrow.add_child(_key_box)
	_song = Ui.label("", Ui.SIZE, _colour("text"))
	_artist = Ui.label("", Ui.SMALL, _colour("text").lerp(_colour("dim"), 0.5))
	var radio_rows := VBoxContainer.new()
	radio_rows.add_theme_constant_override("separation", 2)
	radio_rows.custom_minimum_size.x = maxf(float(ns[0]), 228.0)
	for label: Label in [_radio, _song, _artist]:
		label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	radio_rows.add_child(rrow)
	radio_rows.add_child(_song)
	radio_rows.add_child(_artist)
	radio_rows.visible = _on("radio") and car.get("has_radio") != false and main.get("radio") != null and main.radio.enabled()
	if speed_here:
		radio_rows.position = Vector2(22, 107)
		radio_rows.size = Vector2(232, 72)
		radio_rows.custom_minimum_size.x = 0
		radio_rows.add_theme_constant_override("separation", 0)
		for label: Label in [_radio, _song, _artist]:
			label.autowrap_mode = TextServer.AUTOWRAP_OFF
			label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_badge.custom_minimum_size = Vector2(18, 18)
		_dial.add_child(radio_rows)
		stack.move_child(_dial, stack.get_child_count() - 1)
	else:
		stack.add_child(radio_rows)
	Ui.hush(panel)
	main.vehicle_band.add_child(panel)      # in the band above the bottom row, beside the flying instruments
	stats["made"] += 1


# The lower edge cuts through the circle, leaving room for the radio inside the arc.
func _draw_dial() -> void:
	var center := Vector2(138, 136)
	var radius := 134.0
	var rim := Color(0.8, 0.87, 0.95, 0.85)
	_dial.draw_circle(center, radius, _colour("back"))
	_dial.draw_arc(center, radius, 0, TAU, 128, rim, 1.5, true)
	for i in range(13):
		var direction := Vector2.from_angle(PI - 0.27 + i * 0.18)
		var length := 20.0 if i % 3 == 0 else 11.0
		var tint := _colour("needle") if i > 0 and i / 12.0 <= _fraction else rim
		_dial.draw_line(center + direction * radius, center + direction * (radius - length), tint, 2.0, true)


## What kind of vehicle it is, for the health bar's word: "helicopter", "plane", "bike",
## "boat", "tank" or "car".
static func kind_of(car: Node) -> String:
	var fly = car.get("fly")
	if fly is Dictionary and not (fly as Dictionary).is_empty():
		return "helicopter" if (fly as Dictionary).has("rotor") else "plane"
	for k in ["bike", "boat", "tank"]:
		var d = car.get(k)
		if d is Dictionary and not (d as Dictionary).is_empty():
			return k
	return "car"


## The key or the pad's button that turns the radio's dial, as the list of every control
## gives it ("" if the list has none).
func radio_key() -> String:
	var action := str(conf["radio_action"])
	for section in Controls.help:
		for row in (Controls.help[section] as Dictionary).get("rows", []):
			if row is Dictionary and action in (row.get("actions", []) as Array):
				return HelpView.line_of(row, Controls.pad)     # (what they are bound to now, when the player has moved them)
	return ""


## Whether the pad's button for the dial turns this helicopter's nose instead (the bumpers do, until a player moves one
## of the two), as core/radio.gd tells them apart.
func dial_yaws(car: Node) -> bool:
	if not (car.get("fly") as Dictionary).has("rotor") or "--helikeys-break=prompt" in OS.get_cmdline_user_args():
		return (car.get("fly") as Dictionary).has("rotor")      # (made fault: hidden in every helicopter, as it was)
	for e in InputMap.action_get_events(str(conf["radio_action"])):
		if e is InputEventJoypadButton and (e.is_action("heli_yaw_left") or e.is_action("heli_yaw_right")):
			return true
	return false


func _refresh(car: Node, delta: float) -> void:
	if car == null or not is_instance_valid(car):
		return                         # (the vehicle taken away under its driver: pool P92)
	# What this machine knows of the speed: its own sums on the host and for a guest's own
	# (predicted) car; what the host says for one it does not simulate.
	var vel: Vector3 = car.net_vel if (car.freeze and not multiplayer.is_server()) else car.linear_velocity
	var ms := vel.length()
	var forward: float = vel.dot(car.global_basis.z)
	var u := units()
	var shown := ms * (1.0 if _broken else float(PER[u]))
	var gear := ""
	if _gears:
		var s: Dictionary = main.car_sound.set_of(car) if main.get("car_sound") != null else {}
		if s.is_empty() or str(s.get("revs", "gears")) == "throttle":
			s = {"gears": [10.0, 18.0, 28.0, 42.0], "idle_rpm": 850.0, "redline_rpm": 5600.0, "revs": "gears"}
		CarSound.rev(_rev, absf(forward), maxf(float(car.in_throttle), 0.0), delta, s)
		if forward < -float(conf["still_kmh"]) / 3.6:
			gear = "R"
		elif ms < float(conf["still_kmh"]) / 3.6 and absf(float(car.in_throttle)) < 0.05:
			gear = "N"
		elif ms < float(conf["still_kmh"]) / 3.6 and float(car.in_throttle) < 0.0:
			gear = "R"
		else:
			gear = str(int(_rev.get("gear", 0)) + 1)
	var full: float = maxf(float(car.get("full_health")), 1.0)
	var health: float = clampf(float(car.get("health")) / full, 0.0, 1.0)
	if car.get("wrecked") == true:
		health = 0.0
	var warn := "fire" if int(car.get("fire")) == 1 else ("smoke" if int(car.get("smoke")) >= 2 else "")
	var hand: bool = maxf(float(car.get("in_hand")), 0.0 if multiplayer.is_server() else float(car.get("_want_hand"))) > 0.5
	var station := ""
	var song := ""
	var artist := ""
	var tuned := ""
	if main.get("radio") != null:
		var id: String = main.radio.station_of(car)
		if id != "":
			tuned = id
			station = str(main.radio.stations[id].get("name", id))
			var on: Dictionary = main.radio.what_is_on(id)
			if not on.is_empty():
				song = str(on["title"])
				artist = str(on.get("by", "")).strip_edges()
	var key := "" if Controls.pad and dial_yaws(car) else radio_key()      # (a helicopter's bumpers yaw: no pad button for the dial)
	read = {"speed": shown, "units": u, "speed_ms": ms, "needle": clampf(ms / _top_ms, 0.0, 1.0), "gear": gear,
		"health": health, "warn": warn, "hand": hand, "station": station, "song": song, "artist": artist, "key": key}
	# Put it on the screen.
	_speed.text = "%d" % roundi(shown)
	var me: Node = main.local_player()
	var auto_text: String = (("  AUTO " + (me.self_drive.profile_name + " · " if me.self_drive.profile_name != "" else "· ") + me.self_drive.state) if me != null and me.get("self_drive") != null else "")
	_unit.text = u if _dial != null else u + auto_text
	_gear.text = gear
	if _dial != null:
		_auto.text = auto_text.strip_edges()
		_auto.visible = not _auto.text.is_empty()
		_location_left -= delta
		if _location_left <= 0.0 and main.get("play_info") != null:
			_location_left = 0.25
			_location.text = main.play_info.driving_location(car.global_position)
		if _fraction != read["needle"]:
			_fraction = read["needle"]
			_dial.queue_redraw()
	_health.value = health
	_health.colour = _colour("health_low" if health <= float(conf["low_at"]) else "health")
	_bar_seen(health, warn, delta)
	_warn.visible = warn != ""
	_warn.text = str(conf["words"].get(warn, "")) if warn != "" else ""
	_hand.add_theme_color_override("font_color", _colour("hand_on" if hand else "hand_off"))
	_radio.text = station if station != "" else str(conf["words"]["radio_off"])
	_song.text = song
	_song.visible = not song.is_empty()
	_artist.text = artist
	_artist.visible = not artist.is_empty()
	if tuned != _badge_station:
		_badge_station = tuned
		_badge.texture = _station_logo(tuned)
		_badge.visible = _badge.texture != null
	if key != _key_for:
		_key_for = key
		for c in _key_box.get_children():
			c.queue_free()
		if key != "":
			var line := Ui.line(key, Ui.SMALL)
			Ui.hush(line)
			_key_box.add_child(line)


## Whether the health bar is seen (item 457), by the player's option "HUD bars": Always, Off,
## or Auto: hidden while the vehicle is whole in ordinary travel; in on a hit, a fault (smoke,
## fire) or getting into a damaged one; it stays while damaged, and fades "bar_linger" seconds
## after it is whole again (over "bar_fade" seconds).
func _bar_seen(health: float, warn: String, delta: float) -> void:
	var mode := Options.hud_bars
	var hit := _bar_last >= 0.0 and health < _bar_last - 0.0005
	_bar_last = health
	var whole := health >= 0.999 and warn == ""
	bar_wanted = mode == "always" or (mode == "auto" and (not whole or hit))
	_bar_quiet = 0.0 if bar_wanted else _bar_quiet + delta
	var on := mode != "off" and _bar_quiet <= float(conf["bar_linger"])
	var secs := 0.2 if on else float(conf["bar_fade"])
	bar_shown = move_toward(bar_shown, 1.0 if on else 0.0, delta / maxf(secs, 0.001))
	read["bar_shown"] = bar_shown
	if _health_row != null:
		_health_row.modulate.a = bar_shown
		_health_row.visible = _on("health") and bar_shown > 0.0

## Optional artwork beside station.json. Cache misses too, so changing songs
## or vehicles never reopens an unchanged station's file.
func _station_logo(id: String) -> Texture2D:
	if id.is_empty():
		return null
	if not _station_art.has(id):
		_station_art[id] = null
		var dir := str(main.radio.stations[id].get("dir", ""))
		var path := dir.path_join("logo.svg")
		if not dir.is_empty() and FileAccess.file_exists(path):
			var image := Image.new()
			if image.load_svg_from_string(FileAccess.get_file_as_string(path)) == OK:
				_station_art[id] = ImageTexture.create_from_image(image)
	return _station_art[id]
