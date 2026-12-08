extends Node
## Check: item 296, the look against the remasters' mistakes (what a port and a remaster of a PS2-era
## crime game got wrong in how it looked; the lessons only). Headless, it reads what is set, not what
## is drawn (the pictures are judged on the PC with a window):
##     -- --host --looklessons --port=N                                  (L1 to L3)
##     -- --host --map=base:region --looklessons --looklessons-air --port=N   (L4)
## Ends LOOKLESSONS: PASS or FAIL.
##   L1 shadows move smoothly, not in steps (core/main.gd, _sun_frame): with the clock at an hour a
##      minute, the sun turns every drawn frame, never more than 0.1 degree past what the frame's length
##      allows at 0.6 degree a second, and goes on turning
##      (it jumped a quarter of a degree once a second, as the clock ticked, and stood still between).
##   L2 each weather looks its own (core/night_look.gd, _grade; mods/base/looks/sky.json): held clear at
##      13:00 leaves the weather's grade at 1 (the picture is the place's air alone); overcast is duller (saturation 0.8 or less,
##      contrast under 1) and darker (the ambient light under clear's); fog duller still, and its colour
##      by day pale (luminance 0.6 or more: white, not grey), at 23:00 not black (0.12 or more).
##   L3 people's skin is matte and keeps its colour through the 24 hours: every skin material on the
##      people about has a roughness of 0.8 or more (no wax), and at no hour is the skin, lit by the
##      ambient light, the sun and the moon, yellower than at noon (its (r+g)/2 - b, over r+g+b, no more
##      than 0.03 above noon's). (Moonlight turning it grey-blue is the night's look, and allowed.)
##   L4 the places do not all look alike (core/night_look.gd, the air by place; sky.json "air_by_era",
##      "air_open"): standing in a town and then in the old city (a streetcar district) at 13:00, clear, the
##      town's picture is richer (saturation over the other's by 0.1) and the two hazes' colours apart.
## --looklessons-break=sun gives the sun the clock's steps (L1 must FAIL), =grade takes the grade away
## (L2), =air gives every place the same air (L4).

const Weather := preload("res://core/weather.gd")
const Main := preload("res://core/main.gd")
const NightLook := preload("res://core/night_look.gd")

var main: Node
var failed := 0
var brk := ""
var air_only := false     # --looklessons-air: L4 alone (it wants the region map, the rest are quicker on the default one)


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--looklessons-break="):
			brk = arg.get_slice("=", 1)
	Main.sun_break = brk == "sun"
	NightLook.grade_break = brk == "grade"
	NightLook.air_break = brk == "air"
	air_only = "--looklessons-air" in OS.get_cmdline_user_args()
	for rule in ["base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:day_length", 0.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)

	var env: Environment = main.env
	var nl: Node = main.night_look
	if not air_only:
		# L1 the sun, frame by frame
		_hold("clear")
		_at(16.0)
		await _wait(1.5)
		Rules.set_value("base:day_length", 24.0)        # an hour a minute
		var sun: DirectionalLight3D = main.sun
		var xs: Array = []
		var dts: Array = []
		var t := 0.0
		while t < 4.5:
			await get_tree().process_frame
			var dt := get_process_delta_time()
			t += dt
			xs.append(sun.rotation_degrees.x)
			dts.append(dt)
		Rules.set_value("base:day_length", 0.0)
		var most := 0.0          # the biggest step past what the frame's own length allows (0.6 deg a second: over twice the clock's pace)
		var most_step := 0.0
		var still := 0
		for i in range(1, xs.size()):
			var step := absf(float(xs[i]) - float(xs[i - 1]))
			most_step = maxf(most_step, step)
			most = maxf(most, step - 0.6 * float(dts[i]))
			if step < 1e-6:
				still += 1
		var moved := absf(float(xs[-1]) - float(xs[0]))
		var frames := xs.size() - 1
		_check("L1 the sun turns smoothly: %d frames, moved %.2f deg, the biggest step %.3f deg, %.3f past its frame's share (want 0.1 or less), %d frames still (want under a fifth)" % [
			frames, moved, most_step, most, still], frames > 10 and moved > 0.5 and most <= 0.1 and still * 5 < frames)

		# L2 the weathers
		_at(13.0)
		_hold("clear")
		await _wait(5.0)
		var clear_amb := _lum(env.ambient_light_color)
		var clear_ok: bool = nl.grade_seen == Vector2(1, 1) and (not env.adjustment_enabled or is_equal_approx(env.adjustment_saturation, nl.air_now.x))
		_check("L2 clear at 13:00 leaves the picture to the place's air alone: weather's grade %s, adjustment %s (saturation %.2f, the place's %.2f)" % [
			nl.grade_seen, env.adjustment_enabled, env.adjustment_saturation, nl.air_now.x], clear_ok)
		_hold("overcast")
		await _wait(6.0)
		main.weather_keeper._ease(0.0, true)           # (the keeper eases into a weather: take it whole)
		main.apply_light(13.0)
		var g: Vector2 = nl.grade_seen
		var oc_amb := _lum(env.ambient_light_color)
		_check("L2 overcast is dull and darker: saturation %.2f (want 0.8 or less), contrast %.2f (under 1), ambient %.3f against clear's %.3f, adjustment %s" % [
			g.x, g.y, oc_amb, clear_amb, env.adjustment_enabled], g.x <= 0.8 and g.y < 1.0 and oc_amb < clear_amb and env.adjustment_enabled)
		_hold("fog")
		await _wait(6.0)
		main.weather_keeper._ease(0.0, true)
		main.apply_light(13.0)
		var fg: Vector2 = nl.grade_seen
		var fog_day := _lum(env.fog_light_color)
		_at(23.0)
		await _wait(1.0)
		var fog_night := _lum(env.fog_light_color)
		_check("L2 fog is duller still and pale: saturation %.2f (under overcast's %.2f), its colour's luminance %.2f at 13:00 (want 0.6 or more), %.2f at 23:00 (0.12 or more)" % [
			fg.x, g.x, fog_day, fog_night], fg.x < g.x and fog_day >= 0.6 and fog_night >= 0.12)
		_hold("clear")
		main.weather_keeper._ease(0.0, true)

		# L3 skin
		Rules.set_value("base:pedestrians", 12)
		_at(13.0)
		await _wait(6.0)
		var roughs: Array = []
		var skin_colour := Color("#d9a77f")
		for e in main.entities.get_children():
			var fig = e.get("figure")
			if fig is Node and fig.get("roles") is Dictionary and fig.roles.has("skin"):
				var mt = fig.roles["skin"]
				if mt is ShaderMaterial:
					roughs.append(float(mt.get_shader_parameter("rough")))
					skin_colour = mt.get_shader_parameter("albedo")
		var least := 1.0
		for r in roughs:
			least = minf(least, float(r))
		var noon_y := 0.0
		var worst_y := -INF
		var worst_h := 0
		for h in range(0, 24):
			_at(float(h))
			await get_tree().process_frame
			var y := _yellow(skin_colour, env)
			if h == 12:
				noon_y = y
			if y > worst_y:
				worst_y = y
				worst_h = h
		_check("L3 skin matte: %d people's skin, least roughness %.2f (want 0.8 or more)" % [roughs.size(), least], roughs.size() > 0 and least >= 0.8)
		_check("L3 skin no yellower than at noon at any hour: noon %.3f, the yellowest %.3f at %02d:00 (want no more than 0.03 above noon)" % [
			noon_y, worst_y, worst_h], worst_y <= noon_y + 0.03)

	if air_only:
		# L4 the air by place
		_at(13.0)
		var d = main.city.districts if main.city else null
		var spots := {}          # "town", "city", "open" -> a square
		var cells: Dictionary = main.city.cells if main.city else {}
		if d:
			for k: Vector2i in d._of:
				if str(d.defs.get(d._of[k], {}).get("era", "")) == "towns":
					spots["town"] = k
					break
			for k: Vector2i in cells:
				if not d._of.has(k):
					spots["city"] = k
					break
			if spots.has("town"):
				var tk: Vector2i = spots["town"]
				for r in range(3, 40):
					var k := tk + Vector2i(r, 0)
					if not cells.has(k) and not d._of.has(k):
						spots["open"] = k
						break
		if spots.size() < 3:
			_check("L4 the air by place: this map lacks a town, a city square in no district or open country (found %s)" % [spots.keys()], false)
		else:
			var seen := {}
			for place in ["town", "city", "open"]:
				var k: Vector2i = spots[place]
				var at := Vector3(k.x * d.cell_size, 0.0, k.y * d.cell_size)
				main.local_player().global_position = main.ground(at + Vector3(0, 2, 0))
				await _wait(7.0)
				seen[place] = [nl.air_where, nl.air_now.x, env.fog_light_color]
			var tw: Array = seen["town"]
			var cw: Array = seen["city"]
			var ow: Array = seen["open"]
			var c1: Color = tw[2]
			var c2: Color = cw[2]
			var apart := absf(c1.r - c2.r) + absf(c1.g - c2.g) + absf(c1.b - c2.b)
			_check("L4 the air by place: town (%s) saturation %.2f, haze %s; city (%s) %.2f, haze %s; open country (%s) %.2f, haze %s (want the town's and the country's richer than the city's by 0.1, the town's and city's hazes apart by 0.05 or more: %.3f)" % [
				tw[0], tw[1], c1.to_html(false), cw[0], cw[1], c2.to_html(false), ow[0], ow[1], (ow[2] as Color).to_html(false), apart],
				float(tw[1]) > float(cw[1]) + 0.1 and float(ow[1]) > float(cw[1]) + 0.1 and apart >= 0.05)

	print("LOOKLESSONS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.get_tree().quit(0 if failed == 0 else 1)


## The skin's yellowness under the light now: (r+g)/2 - b over r+g+b, of the skin lit by the ambient
## light, the sun and the moon (each by its height).
func _yellow(skin: Color, env: Environment) -> float:
	var light := Color(env.ambient_light_color) * env.ambient_light_energy
	for l: DirectionalLight3D in [main.sun, main.moon]:
		if l and l.visible:
			var up := maxf(0.0, l.global_transform.basis.z.y if l.is_inside_tree() else l.transform.basis.z.y)
			light += l.light_color * l.light_energy * up
	var c := Color(skin.r * light.r, skin.g * light.g, skin.b * light.b)
	var sum := c.r + c.g + c.b
	return ((c.r + c.g) * 0.5 - c.b) / maxf(sum, 1e-5)


func _at(hour: float) -> void:
	Rules.set_value("base:time_of_day", hour)


func _hold(state: String) -> void:
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number(state))


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _check(label: String, good: bool) -> void:
	if not good:
		failed += 1
	print("CHECK %s: %s" % ["ok" if good else "FAIL", label])


func _lum(c) -> float:
	var col: Color = c if c is Color else Color.BLACK
	return 0.2126 * col.r + 0.7152 * col.g + 0.0722 * col.b
