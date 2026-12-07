extends Node
## Check: P81, fog and storm at five places against the bar (the PC's weather pass, 2026-12-07). The
## pictures, with a window, by day and at 23:00 (tools/fog_storm_views.json):
##     -- --host --map=base:region --shots --views=tools/fog_storm_views.json --weather=fog --out=fog_storm_fog
##     (and --weather=storm)
## The worst three they showed are mended; this checks those three in the game, headless:
##     -- --host --fogstorm --port=N
## Ends FOGSTORM: PASS or FAIL. It reads what is set, not what is drawn.
##   F1 a car's headlight cones (core/car_lights.gd) are brightest at the lamp and gone at the far end:
##      the cone mesh's end nearer the headlamp has the shader's "near" at 1, the other at 0. (They
##      were four times brighter at the far end: a hard bright disc on every beam in fog and rain.)
##   F2 rain at night (core/rain.gd) takes the lights round it: the streak shader is lit, with a
##      BACKLIGHT, its own night colour dim against the sky (under 35% of the day's) and its lamp-lit
##      colour as bright as the day's. (Every streak at night was 62% as bright as by day, lamps or none.)
##   F3 thick fog begins at the eye (core/haze.gd): held fog at 13:00 hides at least 20% at 20 m and
##      45% at 50 m (it hid nothing for 28 m, then closed like a wall); a storm much less than fog at
##      50 m (the rain's air is not fog); clear puts the haze's own begin and curve back.
## --fogstorm-break=cone gives the cones their old falloff (F1 must FAIL), =rain the streaks their old
## night colour (F2), =fog the haze its old begin and curve under the weather (F3).

const Weather := preload("res://core/weather.gd")
const CarLights := preload("res://core/car_lights.gd")
const Haze := preload("res://core/haze.gd")

var main: Node
var failed := 0
var brk := ""


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--fogstorm-break="):
			brk = arg.get_slice("=", 1)
	CarLights.break_cone = brk == "cone"
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:day_length", 0.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)

	# F1 the cones
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var home: Vector3 = main.ground(Vector3(float(s[0]), 1.0, float(s[2])))
	var f1 := true
	var f1_text: Array = []
	for kind in ["sedan", "van", "motorcycle"]:
		var car: Node3D = main.spawn_entity({"id": "base:" + kind, "xform": Transform3D(Basis(), home + Vector3(6.0, 0.6, 0)), "transient": true})
		if car == null:
			f1 = false
			f1_text.append("%s not made" % kind)
			continue
		(car as RigidBody3D).freeze = true
		await _wait(0.3)
		var cl = car.get("lights_look")
		if cl == null or cl.cones.is_empty():
			f1 = false
			f1_text.append("%s: no cones" % kind)
		else:
			for c in cl.cones:
				var mi: MeshInstance3D = c[0]
				var mesh := mi.mesh as CylinderMesh
				var mat := mi.material_override as ShaderMaterial
				var ends: Array = _end_vs(mesh)             # [bottom's v, top's v], read again here
				var bottom := mi.transform * Vector3(0, -mesh.height * 0.5, 0)
				var top := mi.transform * Vector3(0, mesh.height * 0.5, 0)
				var lamp_is_bottom := bottom.z < top.z       # the lamp is the end nearer the car's middle
				var lamp_v: float = ends[0] if lamp_is_bottom else ends[1]
				var far_v: float = ends[1] if lamp_is_bottom else ends[0]
				var at_lamp := _near(mat, lamp_v)
				var at_far := _near(mat, far_v)
				var ok := at_lamp > 0.99 and at_far < 0.01
				f1 = f1 and ok
				f1_text.append("%s %s: near %.2f at the lamp, %.2f at the far end" % [kind, c[1] if c[1] != "" else "lamp", at_lamp, at_far])
		car.queue_free()
		await _wait(0.2)
	_check("F1 the headlight cones fade away from the lamp: " + "; ".join(f1_text), f1)

	# F2 rain at night
	_at(23.0)
	_hold("storm")
	await _wait(4.0)
	var rain: Node = main.get("weather_keeper").get("rain_node") if main.get("weather_keeper") else null
	if rain == null:
		_check("F2 rain at night: no rain node in a held storm", false)
	else:
		var mat := (rain.streaks.draw_pass_1 as Mesh).surface_get_material(0) as ShaderMaterial
		if brk == "rain":
			mat.set_shader_parameter("night_color", Color("#7d8796"))
		var code := mat.shader.code
		var mode_line := ""
		for line in code.split("\n"):
			if line.begins_with("render_mode"):
				mode_line = line
		var lit := not ("unshaded" in mode_line) and "BACKLIGHT" in code
		var day_l := _lum(mat.get_shader_parameter("day_color"))
		var night_l := _lum(mat.get_shader_parameter("night_color"))
		var lamp_l := _lum(mat.get_shader_parameter("lit_color"))
		_check("F2 rain at night takes the lights: shader lit %s, night's own %.2f of the day's (want under 0.35), lamp-lit %.2f of it (want 0.8 or more)" % [
			lit, night_l / maxf(day_l, 1e-4), lamp_l / maxf(day_l, 1e-4)], lit and night_l < 0.35 * day_l and lamp_l >= 0.8 * day_l)

	# F3 the fog from the eye
	var haze: Node = main.get("haze")
	haze.break_near = brk == "fog"
	_at(13.0)
	_hold("fog")
	await _wait(6.0)
	var fog20 := _hidden(20.0)
	var fog50 := _hidden(50.0)
	var fog_text := "fog: %.0f%% hidden at 20 m, %.0f%% at 50 m (begin %.1f, end %.1f, curve %.2f)" % [fog20 * 100, fog50 * 100,
		main.env.fog_depth_begin, main.env.fog_depth_end, main.env.fog_depth_curve]
	_hold("storm")
	await _wait(6.0)
	var storm50 := _hidden(50.0)
	var storm_text := "storm: %.0f%% at 50 m" % [storm50 * 100]
	_hold("clear")
	await _wait(6.0)
	var view: float = haze.view
	var back: bool = absf(main.env.fog_depth_begin - view * 0.25) < 1e-3 and absf(main.env.fog_depth_curve - Haze.CURVE) < 1e-3
	_check("F3 thick fog from the eye: %s; %s; clear: begin %.1f, curve %.2f (want %.1f, %.2f)" % [fog_text, storm_text,
		main.env.fog_depth_begin, main.env.fog_depth_curve, view * 0.25, Haze.CURVE],
		fog20 >= 0.2 and fog50 >= 0.45 and storm50 < fog50 * 0.5 and back)

	print("FOGSTORM: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.get_tree().quit(0 if failed == 0 else 1)


## Godot's depth fog: pow(smoothstep(begin, end, d), curve) x density.
func _hidden(d: float) -> float:
	var e: Environment = main.env
	var t := smoothstep(e.fog_depth_begin, e.fog_depth_end, d)
	return pow(t, e.fog_depth_curve) * e.fog_density


## The cone shader's "near" for a UV.y, from its own uniforms.
func _near(mat: ShaderMaterial, v: float) -> float:
	var lamp_v := float(mat.get_shader_parameter("lamp_v"))
	var far_v := float(mat.get_shader_parameter("far_v"))
	return clampf((v - far_v) / (lamp_v - far_v + 1e-5), 0.0, 1.0)


func _end_vs(mesh: Mesh) -> Array:
	var a: Array = mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var lo := INF
	var hi := -INF
	var ends := [0.0, 0.0]
	for i in v.size():
		if v[i].y < lo:
			lo = v[i].y
			ends[0] = uv[i].y
		if v[i].y > hi:
			hi = v[i].y
			ends[1] = uv[i].y
	return ends


func _lum(c) -> float:
	var col: Color = c if c is Color else Color.BLACK
	return 0.2126 * col.r + 0.7152 * col.g + 0.0722 * col.b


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
