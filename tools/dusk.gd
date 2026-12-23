extends Node
## Development tool: the day's light follows its data (DEVLOG Iteration 222).
##     godot --headless --path . -- --host --dusk --port=N        (about half a minute)
## Ends DUSK: PASS or FAIL. Every light level is read back from the game (the sky's
## brightness, the sun, the moon, the street lamps), not from the formula alone.
##   D1 the rule file holds the curve: start 16:30, sunrise 06:30, sunset 19:30, twilight 1.5 h.
##   D2 the light at sunrise, noon, sunset and midnight is the data's: horizon_light, 1,
##      horizon_light, 0; at midnight no sun and the moon at the data's moonlight.
##   D3 dusk is a fade: the light falls at every quarter hour from 16:30 to full dark, which
##      comes at sunset + twilight, not before.
##   D4 the sun is warm near the horizon: redder at sunset than at noon.
##   D5 the lamps (street lamps and the flag every car's headlights read) switch at the light
##      threshold: off a tenth of an hour before the evening's threshold hour, on a tenth
##      after; on before the morning's, off after; and that hour is in the dusk.
##   D6 a different data file (tools/dusk_other.json) moves all of it: its own sunrise,
##      noon, sunset and midnight light, and its own lamp hours, over half an hour from ours.
##   D7 a game started at 16:30 with a 60-minute day: daylight at the start, the lamps on
##      3.75 to 8.75 real minutes in, full dark 8.75 to 15 minutes in.
## --dusk-break: the curve as if it were still in the script (the data ignored): D6 must FAIL.

const Daylight := preload("res://core/daylight.gd")

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	Daylight.ignore_data = "--dusk-break" in OS.get_cmdline_user_args()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await get_tree().create_timer(0.5).timeout
	Rules.set_value("base:day_length", 0.0)
	var def: Dictionary = Mods.rules.get("base:time_of_day", {})
	_check("D1 the rule file holds the curve: start %s, sunrise %s, sunset %s, twilight %s" % [def.get("default"), def.get("sunrise"), def.get("sunset"), def.get("twilight")],
		is_equal_approx(float(def.get("default", -1)), 16.5) and is_equal_approx(float(def.get("sunrise", -1)), 6.5)
		and is_equal_approx(float(def.get("sunset", -1)), 19.5) and is_equal_approx(float(def.get("twilight", -1)), 1.5))
	var base := _raw(def)
	_curve_checks("D2", "D5", base, def)
	# D3: dusk fades.
	var falls := true
	var trace := []
	var h := 16.5
	var last := 2.0
	var dark_at := -1.0
	while h <= 23.0:
		var l := _light_at(h)
		trace.append("%.2f:%.2f" % [h, l])
		if l > last + 0.001 or (l > 0.001 and last <= 0.001):
			falls = false
		if l <= 0.005 and dark_at < 0.0:
			dark_at = h
		last = l
		h += 0.25
	print("DUSK the light from 16:30: ", " ".join(trace))
	var full_dark := float(base["sunset"]) + float(base["twilight"])
	_check("D3 dusk is a fade: the light falls each quarter hour (%s), full dark at %.2f (sunset + twilight %.2f)" % [falls, dark_at, full_dark],
		falls and dark_at >= full_dark - 0.26 and dark_at <= full_dark + 0.26)
	# D4: the sun warm near the horizon.
	_at_hour(float(base["sunset"]) - 0.25)
	var low: Color = main.sun.light_color
	_at_hour(13.0)
	var noon: Color = main.sun.light_color
	_check("D4 the sun is warm near the horizon: at sunset %s, at 13:00 %s" % [low.to_html(false), noon.to_html(false)],
		(low.r - low.b) > (noon.r - noon.b) + 0.2)
	# D6: another data file moves it all.
	var other_file := FileAccess.get_file_as_string("res://tools/dusk_other.json")
	var other_data = JSON.parse_string(other_file)
	if typeof(other_data) != TYPE_DICTIONARY:
		_check("D6 tools/dusk_other.json read", false)
	else:
		var saved := def.duplicate()
		for key in other_data:
			def[key] = other_data[key]
		var before := failed
		_curve_checks("D6", "D6", _raw(other_data), def)
		var ours: Array = Daylight.lamp_hours(base)
		var theirs: Array = Daylight.lamp_hours(_raw(other_data))
		print("DUSK lamp hours: ours %s, the other file's %s" % [ours, theirs])
		_check("D6 the other file's lamp hours %s are over half an hour from ours %s" % [theirs, ours],
			absf(float(theirs[1]) - float(ours[1])) > 0.5 and absf(float(theirs[0]) - float(ours[0])) > 0.5)
		def.clear()
		def.merge(saved)
		print("DUSK D6 %s" % ("held" if failed == before else "FAILED"))
	# D7: the start.
	var hours: Array = Daylight.lamp_hours(base)
	var start := float(def.get("default", 16.5))
	var per_min := 24.0 / float(Mods.rules.get("base:day_length", {}).get("default", 60.0))     # game hours a real minute
	var lamps_min := (float(hours[1]) - start) / per_min
	var dark_min := (full_dark - start) / per_min
	var start_light := _light_at(start)
	_check("D7 a start at %.2f: light %.2f, the lamps on %.1f real minutes in, full dark %.1f minutes in" % [start, start_light, lamps_min, dark_min],
		start_light > 0.6 and lamps_min >= 3.75 and lamps_min <= 8.75 and dark_min >= 8.75 and dark_min <= 15.0)
	_at_hour(13.0)
	Daylight.ignore_data = false
	print("DUSK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await get_tree().create_timer(0.3).timeout
	get_tree().quit(1 if failed else 0)


## Light levels at sunrise, noon, sunset and midnight, and the lamps at their threshold
## hours, all as the data in `c` sets them, read back from the game.
func _curve_checks(tag: String, lamp_tag: String, c: Dictionary, _def: Dictionary) -> void:
	var rise := float(c["sunrise"])
	var set_ := float(c["sunset"])
	var low := float(c["horizon_light"])
	var at := [rise, (rise + set_) / 2.0, set_, fposmod((rise + set_) / 2.0 + 12.0, 24.0)]
	var want := [low, 1.0, low, 0.0]
	var got := []
	var ok := true
	for i in 4:
		got.append(snappedf(_light_at(at[i]), 0.001))
		if absf(float(got[i]) - float(want[i])) > 0.01:
			ok = false
	var moon_ok: bool = not main.sun.visible and main.moon.visible and absf(main.moon.light_energy - float(c["moonlight"])) < 0.01
	_check("%s the light at sunrise %.2f, noon %.2f, sunset %.2f, midnight %.2f is %s (the data's %s); at midnight no sun, the moon at %.2f (%s)" % [tag, at[0], at[1], at[2], at[3], got, want, main.moon.light_energy, moon_ok],
		ok and moon_ok)
	var hours: Array = Daylight.lamp_hours(c)
	var off := float(hours[0])
	var on := float(hours[1])
	var seen := []
	var flags := []
	for hh in [on - 0.1, on + 0.1, off - 0.1, off + 0.1]:
		_at_hour(hh)
		seen.append(main.city.lamps_lit)
		flags.append(Daylight.lamps)
	var in_dusk := on > set_ - 3.0 and on < set_ + float(c["twilight"]) and off > rise - float(c["twilight"]) and off < rise + 3.0
	_check("%s the lamps switch at the light threshold %s: off at dawn %.2f, on at dusk %.2f; either side street lamps %s, headlight flag %s; in the dusk and dawn (%s)" % [lamp_tag, c["lamps_below"], off, on, seen, flags, in_dusk],
		off > 0.0 and on > 0.0 and seen == [false, true, true, false] and flags == seen and in_dusk)


## The game's light at an hour: set the clock and read the sky's brightness back
## (core/main.gd: background energy = 0.05 + 0.95 * light).
func _light_at(hour: float) -> float:
	_at_hour(hour)
	return (main.env.background_energy_multiplier - 0.05) / 0.95


func _at_hour(hour: float) -> void:
	Rules.set_value("base:time_of_day", hour)
	main._apply_rule("base:time_of_day", float(Rules.get_value("base:time_of_day")))


## What a data file asks for, read straight from it (the defaults filling its gaps), never
## through the game's own reading of it, so that a game that ignores the data cannot agree.
func _raw(d: Dictionary) -> Dictionary:
	var c: Dictionary = Daylight.DEFAULTS.duplicate()
	for key in Daylight.DEFAULTS:
		if d.has(key):
			c[key] = d[key]
	return c


func _check(label: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])
