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
##   L5 rain on a car reads apart from rain on the road (core/rain.gd, looks/rain.json): in rain with a car
##      beside the eye, the car carries beads that rise higher (at least 1.5x the road splash's top speed)
##      and are smaller than the road's splash; and the streaks fall the same way whichever way the camera
##      looks (their direction is the world's, unchanged by turning the camera 90 and 180 degrees).
##   L6 lightning is in the sky, not the ground flickering (core/bolt_look.gd, night_look's flash_dir):
##      a strike 1,500 m to the east at 22:00 in a storm lifts the ambient light by no more than 2.5
##      (it was 6), the sky takes a flash of 0.6 or more, aimed within 10 degrees of the strike's bearing,
##      and the sky shader keeps the flash to that side ("flash_aim" 0.5 or more).
##   L7 the map has no square end (core/city.gd, _build_far_ring; the map's "far_ring"): on the region map
##      the land goes on past the extent as a drawn ring, so from the air there is no straight shore
##      and no square corner: ring pieces drawn, and the ring's land stands above the water 1 km and
##      2.5 km past the middle of each side and past each corner, higher out there than at the edge.
##      (--far-ring-off leaves the ring out: L7 must FAIL.)
##   L8 thin wires do not flicker (core/square.gd, WIRE_SHADER; the pole's "wire_thick", "wire_fade"):
##      every block's telegraph wires are drawn by the wire shader, a few centimetres thick, fading out
##      by their fade distance, so at 60 m (a 1080-line screen, the camera's own lens) the wire shows at
##      under half (it covers a fraction of a pixel there), not as a whole pixel breaking up.
##   L9 a rainbow when the rain stops (core/night_look.gd, _rainbow; sky.json "rainbow_*"): in the storm
##      at 17:00 there is none; once the weather goes clear the sky's rainbow is over 0.05 within 5 s.
##   L10a heat shimmer (core/heat_shimmer.gd; sky.json "shimmer"): off in the base game even after
##      6 s at 14:30 held clear. L10b with strength 1 the pass is shown and over 0.3 within 6 s;
##      overcast, fog, rain, 23:00 and 08:00 want none.
##   L12 the sun's glint goes with the cloud (core/night_look.gd, `glint`; sky.json "sun_glint_cloud"; item 335):
##      at 18:00 the sun's specular is whole held clear, under a fifth of it overcast, none in rain and storm; the sky's hard disc likewise.
##   L11 poles do not crawl (core/batch.gd, the thin parts; sky.json "thin_parts"): the telegraph pole's
##      shaft lies within the rule's radius, is drawn at its own width at 10 m and a pixel or more wide at
##      400 m on 1080 lines (it would be under half a pixel, breaking up as the camera moves).
## --looklessons-break=sun gives the sun the clock's steps (L1 must FAIL), =grade takes the grade away
## (L2), =air gives every place the same air (L4), =rain leaves the beads off cars (L5), =bolt brings back
## the old flash (L6), =wires draws the wires whole at every distance (L8), =rainbow leaves it out (L9),
## =shimmer never shimmers (L10b), =thin turns the thin parts off (L11), =glint leaves the sun's specular
## whole under any cloud (L12).

const Weather := preload("res://core/weather.gd")
const Main := preload("res://core/main.gd")
const NightLook := preload("res://core/night_look.gd")
const Rain := preload("res://core/rain.gd")
const Square := preload("res://core/square.gd")
const HeatShimmer := preload("res://core/heat_shimmer.gd")
const Batch := preload("res://core/batch.gd")

var main: Node
var failed := 0
var said := 0             # verdicts printed: a script error inside a part stops it short and prints none (it once ended PASS so)
var brk := []            # every --looklessons-break= given (the sweep gives them all at once, and each breaks its own part)
var air_only := false     # --looklessons-air: L4 alone (it wants the region map, the rest are quicker on the default one)


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--looklessons-break="):
			brk.append(arg.get_slice("=", 1))
	Main.sun_break = "sun" in brk
	NightLook.grade_break = "grade" in brk
	NightLook.air_break = "air" in brk
	NightLook.bolt_break = "bolt" in brk
	NightLook.glint_break = "glint" in brk
	Rain.beads_break = "rain" in brk
	Square.wire_break = "wires" in brk
	HeatShimmer.shimmer_break = "shimmer" in brk
	if "thin" in brk:
		Batch.set_thin(0.2, 0.0)
	if "rainbow" in brk:
		main.night_look.data["rainbow_strength"] = 0.0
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

	if not air_only:
		await _rain_check()
		await _bolt_check()
		_wire_check()
		await _rainbow_check()
		await _glint_check()
		await _shimmer_check()
		_thin_check()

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
		var city: Node = main.city
		var pieces := int(city.stats.get("far_ring_pieces", 0))
		var lo_c: Vector2i = city._ext_lo
		var hi_c: Vector2i = city._ext_hi + Vector2i.ONE
		var mid := (lo_c + hi_c) / 2
		var ends: Array = []
		var dry := true
		for out: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1)]:
			var edge := Vector2i(hi_c.x if out.x > 0 else (lo_c.x if out.x < 0 else mid.x), hi_c.y if out.y > 0 else (lo_c.y if out.y < 0 else mid.y))
			var h_edge: float = city._far_ring_at(edge, lo_c, hi_c).y
			var h1: float = city._far_ring_at(edge + out * 10, lo_c, hi_c).y
			var h2: float = city._far_ring_at(edge + out * 25, lo_c, hi_c).y
			ends.append("%s %.0f/%.0f/%.0f" % [out, h_edge, h1, h2])
			if h1 <= city.water_level + 0.5 or h2 <= city.water_level + 0.5 or h2 < h_edge:
				dry = false
		_check("L7 the map has no square end: %d ring pieces drawn; heights at the edge / 1 km / 2.5 km past it: %s (want pieces, and land above the water, rising)" % [pieces, ", ".join(ends)],
			pieces > 0 and dry)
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

	var want := 2 if air_only else 15        # L4 and L7; or L1, three L2, two L3, two L5, L6, L8, L9, L10a and b, L11 and L12
	if said != want:
		print("CHECK FAIL: %d verdicts printed, %d wanted (a part stopped short: look for SCRIPT ERROR above)" % [said, want])
		failed += 1
	print("LOOKLESSONS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.get_tree().quit(0 if failed == 0 else 1)


## L5: beads on a car against the road's splash, and the streaks' fall against the camera's turning.
func _rain_check() -> void:
	_hold("rain")
	_at(13.0)
	var me: Node3D = main.local_player()
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), main.ground(me.global_position + Vector3(4, 0, 0)) + Vector3.UP * 0.6), "transient": true})
	var cam := get_viewport().get_camera_3d()
	var own_cam: Camera3D = null
	if cam == null:                  # (headless: no camera is current, so one is put at the eye for the check)
		own_cam = Camera3D.new()
		main.add_child(own_cam)
		own_cam.global_position = me.global_position + Vector3(0, 1.7, 0)
		own_cam.make_current()
		cam = own_cam
	var rain: Node3D = Rain.new()
	add_child(rain)
	rain.rain = 0.8
	rain.wind = 0.4
	await _wait(2.5)
	var carried: Array = rain.bead_cars()
	var road := rain.splashes.process_material as ParticleProcessMaterial
	var bead_pm: ParticleProcessMaterial = (rain.beads[0][0] as GPUParticles3D).process_material if not rain.beads.is_empty() else null
	var road_size: float = (rain.splashes.draw_pass_1 as QuadMesh).size.x
	var bead_size: float = (rain.beads[0][0].draw_pass_1 as QuadMesh).size.x if not rain.beads.is_empty() else INF
	var up_road: float = road.initial_velocity_max
	var up_bead: float = bead_pm.initial_velocity_max if bead_pm else 0.0
	var on_car: bool = car in carried
	_check("L5 rain on a car: the car beside the eye carries beads %s (%d cars carry them); beads up to %.1f m/s against the road's %.1f (want 1.5x or more), %.2f m against the road's %.2f (want smaller)" % [
		on_car, carried.size(), up_bead, up_road, bead_size, road_size], on_car and up_bead >= up_road * 1.5 and bead_size < road_size)
	var dirs: Array = []
	if cam:
		var was := cam.global_transform
		for turn in [0.0, PI * 0.5, PI]:
			cam.global_transform = Transform3D(was.basis.rotated(Vector3.UP, turn), was.origin)
			await get_tree().process_frame
			await get_tree().process_frame
			dirs.append(rain.streaks.global_transform.basis * rain.slant())
		cam.global_transform = was
	var same := dirs.size() == 3 and (dirs[0] as Vector3).angle_to(dirs[1]) < 0.01 and (dirs[0] as Vector3).angle_to(dirs[2]) < 0.01
	_check("L5 rain falls the same way whichever way the camera looks: %s" % [dirs], same)
	rain.queue_free()
	if own_cam:
		own_cam.queue_free()
	if is_instance_valid(car):
		car.queue_free()


## L8: the wires' material, and what share of a pixel a wire covers at 60 m.
func _wire_check() -> void:
	var wires: Array = main.find_children("Wires", "MeshInstance3D", true, false)
	var shaded := 0
	var worst := 0.0
	var thick := 0.0
	var fade := 0.0
	var fov := 70.0
	var cam := get_viewport().get_camera_3d()
	if cam:
		fov = cam.fov
	for w: MeshInstance3D in wires:
		var m := w.material_override as ShaderMaterial
		if m == null or m.shader == null or not str(m.shader.code).contains("uniform float thick") or m.get_shader_parameter("thick") == null:
			continue
		shaded += 1
		thick = float(m.get_shader_parameter("thick"))
		fade = float(m.get_shader_parameter("fade"))
		var px := thick * 0.5 * 1080.0 / tan(deg_to_rad(fov) * 0.5) / 60.0
		worst = maxf(worst, clampf(px, 0.2, 1.0) * (1.0 - smoothstep(fade * 0.6, fade, 60.0)))
	_check("L8 thin wires do not flicker: %d blocks' wires, %d drawn by the wire shader (%.3f m thick, fading by %.0f m); at 60 m a wire shows at %.2f (want under 0.5)" % [
		wires.size(), shaded, thick, fade, worst], wires.size() > 0 and shaded == wires.size() and worst < 0.5 and fade > 0.0)


## L9: no rainbow in the storm; one once it clears, at 17:00.
func _rainbow_check() -> void:
	var nl: Node = main.night_look
	_hold("storm")
	_at(17.0)
	await _wait(2.0)
	var during: float = nl.rainbow
	_hold("clear")
	await _wait(5.0)
	var after: float = nl.rainbow
	var shown := float(nl.mat.get_shader_parameter("rainbow"))
	var sun: DirectionalLight3D = main.sun
	var up := rad_to_deg(asin(clampf(sun.global_transform.basis.z.normalized().y, -1.0, 1.0))) if sun else 0.0
	_check("L9 a rainbow when the rain stops: %.2f in the storm (want 0), %.2f once clear, the sky's %.2f (want over 0.05), the sun %.1f deg up" % [
		during, after, shown, up], during == 0.0 and after > 0.05 and shown > 0.05)


## L12: the sun's glint goes with the cloud (item 335): at 18:00 its specular is whole held clear, under a
## fifth held overcast, and none in rain and in a storm, where the sky's disc is veiled whole too; its diffuse
## light stays the weather's `sun` share. And it comes back once clear again.
func _glint_check() -> void:
	var nl: Node = main.night_look
	var sun: DirectionalLight3D = main.sun
	var out := {}
	_at(18.0)
	for state in ["clear", "overcast", "rain", "storm", "clear"]:
		_hold(state)
		await _wait(6.0)
		var key: String = state if not out.has(state) else state + " again"
		out[key] = [sun.light_specular, sun.light_energy, nl.overcast, float(nl.mat.get_shader_parameter("sun_disc"))]
	var base := float(out["clear"][0])
	var words := []
	for k in out:
		words.append("%s %.3f (energy %.2f, lid %.2f, the sky's disc %.2f)" % [k, out[k][0], out[k][1], out[k][2], out[k][3]])
	_check("L12 the sun's glint goes with the cloud at 18:00: specular %s (want clear's over 0.3 and back again, overcast's under a fifth of it, rain's and storm's under 0.01, the lid 0.99 or more in rain; the sky's disc whole when clear, under 0.01 overcast and in rain)" % ", ".join(words),
		base > 0.3 and float(out["clear again"][0]) > base * 0.95 and float(out["overcast"][0]) < base * 0.2
		and float(out["rain"][0]) < 0.01 and float(out["storm"][0]) < 0.01 and float(out["rain"][2]) >= 0.99
		and float(out["clear"][3]) > 0.99 and float(out["overcast"][3]) < 0.01 and float(out["rain"][3]) < 0.01)


## L11: a telegraph pole's shaft is within the thin rule, and drawn a steady pixel wide far off.
func _thin_check() -> void:
	# (Read from the model file: a mesh made at run time gives back no corners on a headless renderer.
	# Batch.flatten keeps the model's own coordinates, its parts' places applied, so they are the same.)
	var def: Dictionary = Mods.data("street").get("base:telegraph_pole", {})
	var path: String = main.city.model_path(str(def.get("model", "")), Mods.dir_of("base"))
	var scene = load(path) if path != "" and ResourceLoader.exists(path) else null
	var model: Node3D = scene.instantiate() if scene is PackedScene else null
	if model == null:
		print("L11: no model at %s" % path)
	var mesh: Mesh = null
	var shaft := 0.0
	if model:
		for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			mesh = mi.mesh
			for i in mesh.get_surface_count():
				for v: Vector3 in mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
					var at: Vector3 = mi.transform * v
					if at.y < 1.0:          # the shaft's foot, its widest (a prism has corners only at its ends)
						shaft = maxf(shaft, Vector2(at.x, at.z).length())
		model.free()
	var cam: Camera3D = get_viewport().get_camera_3d()
	var focal := 1.0 / tan(deg_to_rad((cam.fov if cam else 70.0) * 0.5))
	var near := Batch.thin_drawn(shaft, 10.0, 1080.0, focal)
	var real_near := 2.0 * shaft / (2.0 * 10.0 / (focal * 1080.0))
	var far := Batch.thin_drawn(shaft, 400.0, 1080.0, focal)
	var radius := float(Batch.material().get_shader_parameter("thin_radius"))
	_check("L11 poles do not crawl: the pole's shaft %.3f m from its axis (the rule's %.2f); drawn %.1f px wide at 10 m (its own %.1f) and %.2f px at 400 m (want 1 or more, on 1080 lines)" % [
		shaft, radius, near, real_near, far], mesh != null and shaft > 0.0 and shaft < radius and absf(near - real_near) < 0.01 and far >= 1.0)


## L10: the base game keeps the pass hidden. A mod can still bring it back.
func _shimmer_check() -> void:
	var nl: Node = main.night_look
	var sh: Node = nl.shimmer
	var d: Dictionary = nl.data["shimmer"]
	_hold("clear")
	_at(14.5)
	await _wait(6.0)
	var base: float = d["strength"]
	var pass_strength := float(sh.material_override.get_shader_parameter("strength"))
	_check("L10a base heat shimmer after 6 s at 14:30, clear: setting %.2f, strength %.2f, pass %.2f, shown %s (want all 0 and hidden)" % [
		base, sh.strength, pass_strength, sh.visible], base == 0.0 and sh.strength == 0.0 and pass_strength == 0.0 and not sh.visible)

	d["strength"] = 1.0
	await _wait(6.0)
	var live: float = sh.strength
	var shown := float(sh.material_override.get_shader_parameter("strength"))
	var up: float = nl.sun_height()
	var others := []
	var worst := 0.0
	for c in [["overcast", 14.5, 0.85, 0.0, 0.0], ["fog", 14.5, 0.0, 1.0, 0.0], ["rain", 14.5, 0.6, 0.0, 0.6], ["night", 23.0, 0.0, 0.0, 0.0], ["morning", 8.0, 0.0, 0.0, 0.0]]:
		var sun_at: float = up if c[1] == 14.5 else (-20.0 if c[1] == 23.0 else 25.0)
		var w: float = sh.wanted(d, c[1], sun_at, c[2], c[3], c[4])
		worst = maxf(worst, w)
		others.append("%s %.2f" % [c[0], w])
	_check("L10b heat shimmer with strength 1: %.2f after 6 s at 14:30, clear, the sun %.1f deg up (the pass's %.2f, shown %s; want over 0.3 and visible); %s (want each 0)" % [
		live, up, shown, sh.visible, ", ".join(others)], live > 0.3 and shown > 0.3 and sh.is_inside_tree() and sh.visible and worst == 0.0)
	d["strength"] = base
	sh.tick(0.0, 10.0)


## L6: a strike 1,500 m east at 22:00 in a storm, lit in the sky and not on the ground.
func _bolt_check() -> void:
	_hold("storm")
	_at(22.0)
	await _wait(1.0)
	var keeper: Node = main.weather_keeper
	var storm: Node = keeper.lightning if keeper else null
	if storm:
		storm.conf["see"] = 0.0
	var bolt: Node = main.bolt_look
	await _wait(1.1)
	var nl: Node = main.night_look
	var me: Node3D = main.local_player()
	var place := me.global_position + Vector3(1500, 0, 0)
	place.y = 0.0
	place.y = main.ground(place).y
	var rest: float = main.env.ambient_light_energy
	bolt.strike(place, "bolt/296/0/0/1")
	await get_tree().process_frame
	await get_tree().process_frame
	var amb: float = main.env.ambient_light_energy
	var sky_flash := float(nl.mat.get_shader_parameter("flash"))
	var dir: Vector3 = nl.mat.get_shader_parameter("flash_dir")
	var off := rad_to_deg(dir.angle_to(Vector3.RIGHT))
	var aim := float(nl.mat.get_shader_parameter("flash_aim"))
	_check("L6 lightning in the sky: ambient %.2f at the flash (at rest %.2f; want a jump of 2.5 or less), the sky's flash %.2f (want 0.6 or more), aimed %.1f deg off the strike (want 10 or less), flash_aim %.2f (want 0.5 or more)" % [
		amb, rest, sky_flash, off, aim], amb - rest <= 2.5 and sky_flash >= 0.6 and off <= 10.0 and aim >= 0.5)
	await _wait(1.0)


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
	said += 1
	if not good:
		failed += 1
	print("CHECK %s: %s" % ["ok" if good else "FAIL", label])


func _lum(c) -> float:
	var col: Color = c if c is Color else Color.BLACK
	return 0.2126 * col.r + 0.7152 * col.g + 0.0722 * col.b
