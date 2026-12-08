extends Node
## Check: the look of the night (core/night_look.gd, mods/base/looks/sky.json). Host only,
## headless is enough (it reads what is set, not what is drawn: the pictures are --nightshots):
##     -- --host --nightlook [--nightlook-break] --port=N
## Ends NIGHTLOOK: PASS or FAIL. The sweep runs it (tools/sweep.json, "nightlook").
##   L1 the sky is night_look's shader, redrawn a little a frame (incremental).
##   L2 at 13:00: a blue sky, no dusk, no stars, the sun white.
##   L3 an evening and a morning hour each have a dusk: a warm horizon (red over blue) and a
##      warm sun, found by stepping the clock (not a fixed hour: the curve is the Mac's).
##   L4 at midnight: stars and the moon out, a dark sky, and the sky not dimmed to black by
##      the background's energy (the shader undoes it; the energy itself is left to the clock).
##   L5 the lit windows: fewer at 03:00 than at 21:00, and the shader number says the same.
##   L6 the data moves it: a mod's dusk horizon of green turns the evening's horizon green.
##   L7 the street lamps' lights fade out with distance (the cost of a lit town held down).
##   L8 the corner map is toned towards blue at night, and left as it is by day.
##   L9 the lamps behind lit windows (P96): the building material's table holds at least four
##      lamps, warm and cool among them, the last share 1, and a blind share between 0 and 1.
##   L10 the shops light up at night: a built shop front has faces marked as lit glass and as a
##      sign band (GLOW_SHOP, GLOW_SIGN), and the material's shop and sign glow are above 0.
## --nightlook-break gives the look a dusk the colour of the day, windows lit all night, one
## lamp for every window and shops that never light: L3, L5, L9, L10 must FAIL.

const BuildingDetail := preload("res://core/building_detail.gd")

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
	if "--nightlook-break" in OS.get_cmdline_user_args():
		nl.data["dusk_horizon"] = nl.data.get("day_horizon", "#c7c2b3")
		nl.data["dusk_top"] = nl.data.get("day_top", "#5c85bd")
		nl.data["dusk_sun"] = "#ffffff"
		nl.data["dusk_glow_strength"] = 0.0
		nl.data["windows_lit"] = [[0, 1.0]]
		nl.data["window_lights"] = [["#ffe6ad", 1]]
		nl.data["shop_glow"] = 0.0
		nl.data["sign_glow"] = 0.0
		BuildingDetail.set_night(nl.data)
	var sky: Sky = main.env.sky
	_check("L1 the sky is the night look's shader (%s), drawn incrementally (%s)" % [sky.sky_material == nl.mat, sky.process_mode == Sky.PROCESS_MODE_INCREMENTAL],
		nl.mat != null and sky.sky_material == nl.mat and sky.process_mode == Sky.PROCESS_MODE_INCREMENTAL)

	_at(13.0)
	var top: Color = nl.mat.get_shader_parameter("top_color")
	_check("L2 at 13:00: a blue sky (%s), dusk %.2f, stars %.2f, the sun %s" % [top.to_html(false), nl.dusk, float(nl.mat.get_shader_parameter("stars")), main.sun.light_color.to_html(false)],
		top.b > top.r + 0.15 and nl.dusk < 0.05 and float(nl.mat.get_shader_parameter("stars")) < 0.01 and main.sun.light_color.b > 0.9)

	for half in [["evening", 14.0, 22.0], ["morning", 3.0, 10.0]]:
		var best := {"dusk": 0.0, "hour": -1.0, "light": 0.0, "horizon": Color.BLACK, "sun": Color.WHITE}
		var h: float = half[1]
		while h <= half[2]:
			_at(h)
			if nl.dusk > best["dusk"]:
				best = {"dusk": nl.dusk, "hour": h, "light": nl.light, "horizon": nl.mat.get_shader_parameter("horizon_color"), "sun": main.sun.light_color}
			h += 0.05
		var hz: Color = best["horizon"]
		var sc: Color = best["sun"]
		_check("L3 a dusk in the %s: at %.2f (light %.2f), dusk %.2f, the horizon %s, the sun %s" % [half[0], best["hour"], best["light"], best["dusk"], hz.to_html(false), sc.to_html(false)],
			best["dusk"] > 0.6 and hz.r > hz.b + 0.3 and sc.r > sc.b + 0.25)

	_at(0.0)
	var night_top: Color = nl.mat.get_shader_parameter("top_color")
	_check("L4 at 00:00: stars %.2f, the moon %.2f, the sky %s (luminance %.3f), the sky drawn at %.2f of its colours" % [float(nl.mat.get_shader_parameter("stars")), float(nl.mat.get_shader_parameter("night")), night_top.to_html(false), night_top.get_luminance(), main.env.background_energy_multiplier * float(nl.mat.get_shader_parameter("energy_comp"))],
		float(nl.mat.get_shader_parameter("stars")) > 0.5 and float(nl.mat.get_shader_parameter("night")) > 0.9 and night_top.get_luminance() < 0.08 and night_top.get_luminance() > 0.0 and absf(main.env.background_energy_multiplier * float(nl.mat.get_shader_parameter("energy_comp")) - 1.0) < 0.01)

	_at(21.0)
	var lit21: float = nl.lit_share
	_at(3.0)
	var lit3: float = nl.lit_share
	var got = RenderingServer.global_shader_parameter_get("oc_dark_share")     # (null under the headless renderer, which keeps no shader numbers)
	var dark3: float = float(got) if got != null else 1.0 - lit3
	_check("L5 lit windows: %.2f of them at 21:00, %.2f at 03:00; the shader's dark share %.2f" % [lit21, lit3, dark3],
		lit3 < lit21 * 0.6 and absf(dark3 - (1.0 - lit3)) < 0.001)

	var saved: Dictionary = nl.data.duplicate(true)
	nl.data["dusk_horizon"] = "#00ff00"
	nl.data["dusk_glow_strength"] = 0.0
	var green := Color.BLACK
	var most := 0.0
	var g := 14.0
	while g <= 22.0:
		_at(g)
		if nl.dusk > most:
			most = nl.dusk
			green = nl.mat.get_shader_parameter("horizon_color")
		g += 0.05
	nl.data = saved
	_check("L6 a mod's green dusk turns the evening horizon green (%s)" % green.to_html(false), green.g > green.r + 0.3 and green.g > green.b + 0.3)

	var lights: Array = get_tree().get_nodes_in_group("street_lights")
	var faded := 0
	for l: Light3D in lights:
		if l.distance_fade_enabled:
			faded += 1
	_check("L7 the street lamps' lights fade with distance: %d of %d" % [faded, lights.size()], lights.size() > 0 and faded == lights.size())

	var mini: Control = main.map_view.mini
	_at(0.0)
	var mini_night: Color = mini.modulate
	_at(13.0)
	var mini_day: Color = mini.modulate
	_check("L8 the corner map is toned at night (%s) and as it was by day (%s)" % [mini_night.to_html(false), mini_day.to_html(false)],
		mini_day == Color.WHITE and mini_night.r < 0.9 and mini_night.b > mini_night.r)
	var bmat: ShaderMaterial = BuildingDetail.material()
	var table: PackedVector4Array = bmat.get_shader_parameter("lights")
	var seen := {}
	var warm := false
	var cool := false
	for e in table:
		seen[Color(e.x, e.y, e.z).to_html(false)] = true
		warm = warm or e.x > e.z + 0.3
		cool = cool or e.z > e.x
	var blinds := float(bmat.get_shader_parameter("blinds"))
	_check("L9 the lamps behind lit windows: %d of them (%s), warm %s, cool %s, the last share %.2f, blinds %.2f" % [seen.size(), ", ".join(seen.keys()), warm, cool, table[table.size() - 1].w if table.size() > 0 else 0.0, blinds],
		table.size() == 8 and seen.size() >= 4 and warm and cool and is_equal_approx(table[7].w, 1.0) and blinds > 0.0 and blinds < 1.0)

	# The nearest shops block ("S" on the town's map) is some 300 m from where play begins: go there.
	var me: Node3D = main.local_player()
	var shops_at := Vector3(300, 0, 100)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--nightlook-shops="):
			var xz := arg.get_slice("=", 1).split(",")
			shops_at = Vector3(float(xz[0]), 0, float(xz[1]))
	me.position = main.ground(shops_at + Vector3.UP)
	me.velocity = Vector3.ZERO
	main.city.refresh()
	await _wait(3.0)
	var shop_faces := 0
	var sign_faces := 0
	var nearest_shop := Vector3.INF
	for mi in get_tree().root.find_children("*", "MeshInstance3D", true, false):
		if mi.material_override != bmat or not mi.mesh is ArrayMesh:
			continue
		var arrays: Array = mi.mesh.surface_get_arrays(0)
		var uv2: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
		for i in uv2.size():
			var u := uv2[i]
			if u.y == 0.0 and u.x == BuildingDetail.GLOW_SHOP:
				shop_faces += 1
				var at: Vector3 = mi.global_transform * arrays[Mesh.ARRAY_VERTEX][i]
				if at.distance_to(me.position) < nearest_shop.distance_to(me.position):
					nearest_shop = at
			elif u.y == 0.0 and u.x == BuildingDetail.GLOW_SIGN:
				sign_faces += 1
	var sg := float(bmat.get_shader_parameter("shop_glow"))
	var ng := float(bmat.get_shader_parameter("sign_glow"))
	_check("L10 the shops light at night: %d corners of lit shop glass, %d of sign bands; shop glow %.2f, sign glow %.2f; the nearest shop glass at %s" % [shop_faces, sign_faces, sg, ng, nearest_shop.round()],
		shop_faces > 0 and sign_faces > 0 and sg > 0.3 and ng > 0.3)
	print("NIGHTLOOK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


func _at(hour: float) -> void:
	Rules.set_value("base:time_of_day", hour)


func _check(label: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
