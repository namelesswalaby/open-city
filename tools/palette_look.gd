extends Node
## Check: sunrise, noon and sunset across the palette (Windows 125, pool P64). Host only;
## headless is enough (it reads what is set; the pictures are --shots with
## --views=tools/palette_views.json, once with --weather=clear and once with --weather=fog):
##     -- --host --palettelook [--palettelook-break] --port=N
## Ends PALETTELOOK: PASS or FAIL.
##   P1 the dusk sky lights the ground: in clear at 06:00 and 19:00 the ambient light is at least
##      PEAK_FLOOR bright (it was 0.26 at 06:00 before), and warmer than the night's blue.
##   P2 noon and midnight are as they were: the ambient light at 12:00 and 00:00 is the clock's own
##      (main's NIGHT_AMBIENT to DAY_AMBIENT by the light), so tools/weathers.gd's 13:00 sums hold.
##   P3 in fog a lamp's glow by day is faint: at 12:00 at most HALF_DAY of its strength at 22:00,
##      and there is still one (over 0).
##   P4 at 06:00 and 19:00 in fog the glow is at full strength (the lamps' own hours).
## --palettelook-break sets dusk_ambient_strength 0 and lamp_glow_day 1: P1 and P3 must FAIL.

const Daylight := preload("res://core/daylight.gd")
const Weather := preload("res://core/weather.gd")
const PEAK_FLOOR := 0.30
const HALF_DAY := 0.5

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	var nl: Node = main.night_look
	if "--palettelook-break" in OS.get_cmdline_user_args():
		nl.data["dusk_ambient_strength"] = 0.0
		nl.data["lamp_glow_day"] = 1.0
	var curve := Daylight.curve(Mods.rules.get("base:time_of_day", {}))

	await _weather("clear")
	for hour in [6.0, 19.0]:
		_at(hour)
		await _frames(2)
		var amb: Color = main.env.ambient_light_color
		var lum := amb.get_luminance()
		var night_tint: Color = main.NIGHT_AMBIENT
		var warmer := (amb.r - amb.b) > (night_tint.r - night_tint.b)
		_check("P1 %05.2f clear: ambient %s, brightness %.3f (at least %.2f), warmer than night's blue %s (dusk %.2f)" % [hour, _hex(amb), lum, PEAK_FLOOR, warmer, nl.dusk], lum >= PEAK_FLOOR and warmer)
	for hour in [12.0, 0.0]:
		_at(hour)
		await _frames(2)
		var want: Color = main.NIGHT_AMBIENT.lerp(main.DAY_AMBIENT, Daylight.light(hour, curve))
		var amb: Color = main.env.ambient_light_color
		_check("P2 %05.2f clear: ambient %s is the clock's own %s" % [hour, _hex(amb), _hex(want)], amb.is_equal_approx(want))

	await _weather("fog")
	var glow: Node = main.fog_glow
	var at := {}
	for hour in [22.0, 12.0, 6.0, 19.0]:
		_at(hour)
		await _frames(3)
		at[hour] = float(glow.strength) if glow else -1.0
	var night := float(at[22.0])
	_check("P3 fog: the glow at 12:00 %.3f is over 0 and at most %.0f%% of 22:00's %.3f" % [at[12.0], HALF_DAY * 100.0, night],
		night > 0.0 and at[12.0] > 0.0 and at[12.0] <= night * HALF_DAY)
	_check("P4 fog: the glow at 06:00 %.3f and 19:00 %.3f is 22:00's %.3f" % [at[6.0], at[19.0], night],
		night > 0.0 and absf(at[6.0] - night) < 0.02 and absf(at[19.0] - night) < 0.08)

	print("PALETTELOOK: %s (%d failed)" % ["PASS" if failed == 0 else "FAIL", failed])
	get_tree().quit(0)


func _weather(state: String) -> void:
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number(state))
	var keeper: Node = main.weather_keeper
	keeper.record = Weather.now()
	keeper.seen = {}
	await _frames(3)
	main.apply_light(float(Rules.get_value("base:time_of_day", 13.0)))


func _at(hour: float) -> void:
	Rules.set_value("base:time_of_day", hour)
	main.apply_light(hour)


func _hex(c: Color) -> String:
	return "#" + c.to_html(false)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _check(label: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
