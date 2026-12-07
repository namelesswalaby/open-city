extends Node
## Check: the PC's weather looks (Windows 110; Ada's design, Iteration 287, the PC's asks (2), (4)
## and (5)): the sky under cloud, the fog's look, and the bolt with its scorch. Host only; headless
## is enough (it reads what is set, not what is drawn: the pictures are --shots with
## --views=tools/sky_look_views.json and --weather=):
##     -- --host --skylook [--skylook-break] --port=N
## Ends SKYLOOK: PASS or FAIL.
##   S1 clear changes nothing (W6): at 13:00 and 21:00 in clear, the sky's numbers and the haze's
##      colour are the very ones night_look gives with no weather keeper at all.
##   S2 a storm at 13:00: the sky is a grey lid (a cool grey: at most a fifth of clear's blue), darker than clear's, covered (overcast
##      1, the cloud's cover 1.0), the sun's disc veiled; at midnight no stars.
##   S3 the cloud drifts in a storm's wind, and stands still in clear.
##   S4 a dusk under rain keeps little of clear's colour (at most a third of it).
##   S5 fog: the haze's colour by the hour (pale grey at noon, dark at 22:00, rose at the dusk's
##      hour); lamps glow in fog at 22:00 (glows laid at lamps, strength over 0); none in clear.
##   S6 a bolt 1,500 m off: its mesh reaches from the ground to the cloud's base (600 m); the sky's
##      flash and the ambient light jump while it lasts and are back to rest half a second on; a
##      scorch lies where it struck.
##   S7 four strikes in one second draw three (the fourth dropped); with the flashes option "off"
##      the sky never flashes.
##   S8 the same key gives the same bolt, to the vertex; another key another.
## --skylook-break leaves the weather out of the sky (no grey, no drift) and the cap out: S2, S3,
## S4 and S7 must FAIL.

const BoltLook := preload("res://core/bolt_look.gd")
const Options := preload("res://core/options.gd")
const Weather := preload("res://core/weather.gd")

var main: Node
var failed := 0
var broken := false


func run(m: Node) -> void:
	main = m
	broken = "--skylook-break" in OS.get_cmdline_user_args()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	var nl: Node = main.night_look
	var keeper: Node = main.weather_keeper
	var bolt: Node = main.bolt_look
	if broken:
		nl.data["clouds"] = 1.0           # every weather's cloud is then clear's own: no grey, and...
		nl.data["cloud_drift"] = 0.0      # ...no drift
		nl.data["dusk_under_cloud"] = 0.0
		bolt.break_cap = true

	# S1: clear against no keeper at all.
	await _weather("clear")
	var same := true
	var worst := ""
	for hour in [13.0, 21.0]:
		_at(hour)
		await _frames(2)
		var with := _sky_numbers()
		var saved_seen: Dictionary = keeper.seen
		var saved_rec: Dictionary = keeper.record
		main.weather_keeper = null
		main.apply_light(hour)
		var without := _sky_numbers()
		main.weather_keeper = keeper
		main.apply_light(hour)
		for k in with:
			if str(with[k]) != str(without[k]):
				same = false
				worst = "%s at %.0f: %s against %s" % [k, hour, with[k], without[k]]
		keeper.seen = saved_seen
		keeper.record = saved_rec
	_check("S1 clear is the sky as it was, at 13:00 and 21:00 (%s)%s" % ["the same" if same else "differs", "" if same else ": " + worst], same)

	# S2: a storm at noon.
	_at(13.0)
	await _frames(2)
	var clear_top: Color = nl.mat.get_shader_parameter("top_color")
	await _weather("storm")
	_at(13.0)
	await _frames(2)
	var top: Color = nl.mat.get_shader_parameter("top_color")
	var hz: Color = nl.mat.get_shader_parameter("horizon_color")
	var blue := top.b - (top.r + top.g) * 0.5
	var cover := float(nl.mat.get_shader_parameter("clouds"))
	var lid := float(nl.mat.get_shader_parameter("overcast"))
	_check("S2 a storm at 13:00: the sky %s (blue over grey %.3f, clear's %.3f), horizon %s, darker (%.3f against %.3f), cover %.2f, overcast %.2f" % [top.to_html(false), blue, clear_top.b - (clear_top.r + clear_top.g) * 0.5, hz.to_html(false), top.get_luminance(), clear_top.get_luminance(), cover, lid],
		blue < 0.2 * (clear_top.b - (clear_top.r + clear_top.g) * 0.5) and top.get_luminance() < clear_top.get_luminance() - 0.05 and cover >= 0.99 and lid >= 0.99)
	_at(0.0)
	await _frames(2)
	var stars := float(nl.mat.get_shader_parameter("stars"))
	_check("S2b a storm at midnight: stars %.2f" % stars, stars < 0.01)

	# S3: drift.
	_at(13.0)
	var d0: Vector2 = nl.drift
	var storm_wind := float(keeper.record.get("wind", 0.0))
	await _wait(1.0)
	var moved: float = nl.drift.distance_to(d0)
	await _weather("clear")
	var c0: Vector2 = nl.drift
	await _wait(1.0)
	var still: float = nl.drift.distance_to(c0)
	_check("S3 the cloud drifts %.4f a second in a storm (wind %.2f), %.4f in clear" % [moved, storm_wind, still], moved > 0.01 and still == 0.0)

	# S4: a dusk under rain, at clear's best dusk hour of the evening.
	var best_h := 18.0
	var best := 0.0
	var h := 14.0
	while h <= 22.0:
		_at(h)
		if nl.dusk > best:
			best = nl.dusk
			best_h = h
		h += 0.1
	await _weather("rain")
	_at(best_h)
	await _frames(2)
	_check("S4 a dusk at %.1f: clear's colour %.2f, under rain %.2f" % [best_h, best, nl.dusk], best > 0.5 and nl.dusk <= best / 3.0)

	# S5: fog.
	await _weather("fog")
	var fogs := {}
	for hour in [13.0, 22.0, best_h]:
		_at(hour)
		await _frames(2)
		fogs[hour] = main.env.fog_light_color
	var noon: Color = fogs[13.0]
	var night: Color = fogs[22.0]
	var dusk_c: Color = fogs[best_h]
	_check("S5 the fog's colour: noon %s, 22:00 %s, %.1f %s (murk %.2f)" % [noon.to_html(false), night.to_html(false), best_h, dusk_c.to_html(false), nl.murk],
		nl.murk > 0.99 and noon.get_luminance() > 0.5 and absf(noon.r - noon.b) < 0.06 and night.get_luminance() < 0.2 and dusk_c.r > dusk_c.b + 0.04)
	_at(22.0)
	await _frames(2)
	var glow: Node = main.fog_glow
	var laid_fog: int = glow.lay(400.0) if glow.strength > 0.0 else 0
	await _frames(2)
	var fog_strength: float = glow.strength
	await _weather("clear")
	_at(22.0)
	await _frames(3)
	_check("S5b lamps glow in fog at 22:00: %d glows laid, strength %.2f; in clear %.2f, drawn %s" % [laid_fog, fog_strength, glow.strength, glow.visible],
		laid_fog > 0 and fog_strength > 0.1 and glow.strength == 0.0 and not glow.visible)

	# S6: a bolt.
	await _weather("storm")
	_at(22.0)
	await _frames(2)
	# The storm's own strikes (core/lightning.gd, Iteration 318) are kept off the look while S6 and
	# S7 strike by hand: they took the cap's places and put their bolts and scorches last in the lists.
	var storm: Node = keeper.lightning
	var storm_see = storm.conf.get("see") if storm else null
	if storm:
		storm.conf["see"] = 0.0
	await _wait(1.1)
	var me: Node3D = main.local_player()
	var place := me.global_position + Vector3(1500, 0, 0)
	# The land's height there: main.ground() adds it to the y it is given, so the y goes to 0 first
	# (from the player's own y, the place stood 6.6 m too high, and the check matched only while the
	# bolt's ray found nothing out there and fell back to the same place: Iteration 322's seabed
	# now catches it under land whose square is not built, 9 m down).
	place.y = 0.0
	place.y = main.ground(place).y if main.has_method("ground") else 0.0
	var foot: Vector3 = bolt._ground_at(place)
	var made: bool = bolt.strike(place, "bolt/1/0/0/1")
	var mi: MeshInstance3D = bolt.bolts[-1][0] if made else null
	var scorch: Decal = bolt.scorches[-1][0] if made else null
	await _frames(2)
	var aabb: AABB = mi.mesh.get_aabb() if mi else AABB()
	var sky_flash := float(nl.mat.get_shader_parameter("flash"))
	var amb: float = main.env.ambient_light_energy
	await _wait(0.6)
	var sky_after := float(nl.mat.get_shader_parameter("flash"))
	var amb_after: float = main.env.ambient_light_energy
	var scorch_off: float = Vector2(scorch.global_position.x - place.x, scorch.global_position.z - place.z).length() if is_instance_valid(scorch) else INF
	_check("S6 a bolt 1,500 m off: drawn %s, from %.1f to %.1f m up (the land %.1f, the bolt's ray met %.1f); sky flash %.2f then %.2f, ambient %.2f then %.2f; a scorch %.1f m from the place" % [made, aabb.position.y, aabb.end.y, place.y, foot.y, sky_flash, sky_after, amb, amb_after, scorch_off],
		made and aabb.position.y <= place.y + 1.0 and aabb.end.y >= place.y + 590.0 and aabb.end.y >= foot.y + 590.0 and sky_flash > 0.25 and amb > 2.0 and sky_after == 0.0 and absf(amb_after - 1.0) < 0.001 and scorch_off < 1.0)

	# S7: the cap, and the option.
	await _wait(1.1)
	var drawn := 0
	for i in 4:
		if bolt.strike(place + Vector3(i * 30, 0, 0), "bolt/1/0/0/%d" % (10 + i)):
			drawn += 1
		await _wait(0.2)
	await _wait(1.1)
	# The player's option, as the game reads it: core/lightning.gd hands it to the look every frame,
	# so setting the look's own `flashes` was undone at once.
	Options.set_flashes("off", false)
	await _frames(2)
	bolt.strike(place, "bolt/1/0/0/99")
	var most := 0.0
	for i in 20:
		await get_tree().process_frame
		most = maxf(most, float(nl.mat.get_shader_parameter("flash")))
	Options.set_flashes("full", false)
	if storm:
		if storm_see == null:
			storm.conf.erase("see")
		else:
			storm.conf["see"] = storm_see
	_check("S7 four strikes in 0.8 s draw %d (3 wanted); with the flashes off the sky flashes at most %.2f" % [drawn, most], drawn == 3 and most == 0.0)

	# S8: the shape from the key.
	var a: ArrayMesh = BoltLook.shape(Vector3(10, 0, 20), "bolt/7/1/2/3")
	var b: ArrayMesh = BoltLook.shape(Vector3(10, 0, 20), "bolt/7/1/2/3")
	var c: ArrayMesh = BoltLook.shape(Vector3(10, 0, 20), "bolt/7/1/2/4")
	var va: PackedVector3Array = a.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var vb: PackedVector3Array = b.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var vc: PackedVector3Array = c.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	_check("S8 one key, one bolt (%d vertices, the same: %s); another key another (%s)" % [va.size(), va == vb, va != vc], va == vb and va != vc and va.size() > 100)

	await _weather("clear")
	print("SKYLOOK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## The sky's numbers and the haze's colour, as text, for S1.
func _sky_numbers() -> Dictionary:
	var nl: Node = main.night_look
	var out := {}
	for k in ["top_color", "horizon_color", "cloud_color", "clouds", "glow", "stars", "night", "sun_up"]:
		out[k] = nl.mat.get_shader_parameter(k)
	out["haze"] = main.env.fog_light_color
	return out


## Stand a weather and let the keeper take it whole (no easing: a test's jump, as a world begun).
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


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _check(label: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
