extends SceneTree
## Development tool (item 821): somebody lives there. Now and then a home's light is switched, or a
## soft shadow crosses a lit window, by the game's shared clock (core/blocks/night_glass.gd, LIFE_CODE).
##     godot --headless --path . -s tools/window_life.gd [-- --life-clock-hold]
##     godot --path . -s tools/window_life.gd [-- --shot=<png>]   (in a window: the shader is compiled, and
##                                                                 the frame is timed with it on and off)
## Reads the painted hardware store (kit_shopfront_wide_b_painted, the flat above it: "life": [1, 2] in
## mods/base/painted.json) as a block scene's piece gets it, four copies in a row, and holds them to:
##   W1 the same draw: every copy's painted surfaces wear one lit material, shared, whose shader runs
##      oc_life on the window light; no node or surface is added; two home windows are listed; the
##      one shared strip of shadows is 256 by 256 at most; a model with no "life" is left as it was;
##   W2 the clock (NightGlass.life_tick, a quarter second at a time for 40 minutes, at 21:00, full
##      night): about one thing a minute at the house (0.4 to 2.5), shadows and switches both; never
##      two of its windows changing at once; a shadow only ever on a lit window, gone in LIFE_WALK (6 s);
##   W3 fewer lights late: of 300 houses' home windows, fewer lit at 03:00 than at 21:00 (a third fewer);
##   W4 host and guest: a guest's clock begun elsewhere, put right by the host's (life_heard), shows
##      every window the same at every step after;
##   W5 (in a window only) the shader compiles; the draws are the same with it on and off; the GPU's
##      time for the frame with it on and off, the four houses filling the view at night; more
##      than 0.1 ms dearer FAILS.
## --life-clock-hold: the clock stands still (W2 FAILS). Ends with WINDOW_LIFE: PASS or FAIL.

const SHOP := "models/kit_shopfront_wide_b_painted.glb"
const PLAIN := "models/kit_shopfront_narrow_f_painted_glass.glb"

var fails: Array = []


func _initialize() -> void:
	await process_frame
	var Look = load("res://core/look.gd")
	var NG = load("res://core/blocks/night_glass.gd")
	var mods = root.get_node_or_null("Mods")
	if mods == null:
		_fail("no Mods autoload")
		return _end()
	var dir: String = mods.dir_of("base")
	var name := SHOP.get_file().get_basename()
	var homes: Array = NG.life_windows(name)
	var lit: Dictionary = NG.painted(name).get("lit", {})
	var share := float(lit.get("share", 0.5))
	print("WINDOW_LIFE: %s has %d home windows: %s" % [name, homes.size(), homes])
	if homes.size() != 2:
		_fail("the store's flat should list 2 home windows, not %d" % homes.size())
		return _end()

	# W1: the same draw
	var copies: Array = []
	var width := 0.0
	for i in 4:
		var c: Node3D = mods.model(dir.path_join(SHOP))
		root.add_child(c)
		Look.convert(c, {}, true)
		var before := _count(c)
		NG.paint_windows(c, name)
		if _count(c) != before:
			_fail("lighting the windows added nodes or surfaces (%s to %s)" % [before, _count(c)])
		if i == 0:
			width = _box(c).size.x + 0.5
		c.position = Vector3((i - 1.5) * width, 0, 0)
		copies.append(c)
	var mats := _surfaces(copies[0])
	if mats != _surfaces(copies[3]):
		_fail("the copies do not share their materials")
	var life_mats: Array = []
	for m in mats:
		if m is ShaderMaterial and m.shader.code.contains("on = oc_life(id, uv, at, night, on);"):
			life_mats.append(m)
	if life_mats.is_empty():
		_fail("no painted surface of the store runs oc_life")
	for m: ShaderMaterial in life_mats:
		var strip: Texture2D = m.get_shader_parameter("life_strip")
		if strip == null:
			_fail("a life material has no strip")
		elif strip.get_width() > 256 or strip.get_height() > 256:
			_fail("the strip is %dx%d, over walaby's 256x256" % [strip.get_width(), strip.get_height()])
		if int(m.get_shader_parameter("life_count")) != 2:
			_fail("life_count is %s, not 2" % m.get_shader_parameter("life_count"))
	var plain: Node3D = mods.model(dir.path_join(PLAIN))
	root.add_child(plain)
	Look.convert(plain, {}, true)
	NG.paint_windows(plain, PLAIN.get_file().get_basename())
	for m in _surfaces(plain):
		if m is ShaderMaterial and m.shader.code.contains("oc_life"):
			_fail("the glass shop, which lists no homes, got the homes' shader")
	plain.queue_free()
	var geo: Dictionary = NG.life_geometry(copies[0], name)
	print("WINDOW_LIFE: W1 the flat's storeys %s, each home window's %s, span %s" % [geo["storeys"], geo["floor_of"], geo["span"]])
	if geo["storeys"].is_empty():
		_fail("no storey found for the flat's windows")
	print("WINDOW_LIFE: W1 %d life materials, strip %s" % [life_mats.size(), "%dx%d" % [life_mats[0].get_shader_parameter("life_strip").get_width(), life_mats[0].get_shader_parameter("life_strip").get_height()] if not life_mats.is_empty() and life_mats[0].get_shader_parameter("life_strip") != null else "none"])

	# W2: the clock moves things, one window at a time
	var at: Vector3 = Vector3(37, 0, -112)
	var step := 0.25
	var minutes := 40.0
	NG.life_clock = 3600.0 * 7.0
	var was: Array = []
	var changes := 0
	var shadows := 0
	var together := 0
	var dark_shadow := 0
	var long_shadow := 0
	var run := [0, 0]
	var clock0: float = NG.life_clock
	for n in int(minutes * 60.0 / step):
		var clock: float = NG.life_tick(step, 21.0)
		var now: Array = []
		for k in homes.size():
			now.append(NG.life_at(int(homes[k][0]), k, homes.size(), at, share, 1.0, 21.0, clock))
		if not was.is_empty():
			var moved := 0
			for k in homes.size():
				if now[k]["on"] != was[k]["on"]:
					moved += 1
					changes += 1
				if now[k]["shadow"] and not was[k]["shadow"]:
					moved += 1
					shadows += 1
			if moved > 1:
				together += 1
		for k in homes.size():
			if now[k]["shadow"] and not now[k]["on"]:
				dark_shadow += 1
			run[k] = run[k] + 1 if now[k]["shadow"] else 0
			if run[k] * step > NG.LIFE_WALK + 0.01:
				long_shadow += 1
		was = now
	var rate := float(changes + shadows) / minutes
	print("WINDOW_LIFE: W2 over %d min (clock %.0f to %.0f s): %d switches, %d shadows, %.2f a minute; together %d, shadow on a dark window %d, too long %d" % [minutes, clock0, NG.life_clock, changes, shadows, rate, together, dark_shadow, long_shadow])
	if rate < 0.4 or rate > 2.5:
		_fail("%.2f things a minute, not about one (0.4 to 2.5)" % rate)
	if changes == 0 or shadows == 0:
		_fail("no switches (%d) or no shadows (%d) in %d minutes" % [changes, shadows, minutes])
	if together > 0:
		_fail("two windows changed at once %d times" % together)
	if dark_shadow > 0 or long_shadow > 0:
		_fail("a shadow on a dark window (%d) or longer than %.1f s (%d)" % [dark_shadow, NG.LIFE_WALK, long_shadow])

	# W3: fewer lights late
	var lit_at := {21.0: 0, 3.0: 0}
	for hour in lit_at:
		for i in 300:
			var p := Vector3(i * 13 % 997, 0, i * 29 % 991)
			for k in homes.size():
				if NG.life_at(int(homes[k][0]), k, homes.size(), p, share, 1.0, hour, 1000.0 + i * 0.0)["on"]:
					lit_at[hour] += 1
	print("WINDOW_LIFE: W3 home windows lit of 600: %d at 21:00, %d at 03:00" % [lit_at[21.0], lit_at[3.0]])
	if float(lit_at[3.0]) > float(lit_at[21.0]) * 0.67:
		_fail("not fewer lights late at night (%d at 03:00, %d at 21:00)" % [lit_at[3.0], lit_at[21.0]])

	# W4: the guest sees what the host sees
	var host_clock := 5000.0
	NG.life_clock = 71234.5                  # the guest's own start
	NG.life_heard(host_clock)
	var differ := 0
	for n in 2400:
		host_clock += step
		var g: float = NG.life_tick(step, 21.0)
		for k in homes.size():
			if NG.life_at(int(homes[k][0]), k, homes.size(), at, share, 1.0, 21.0, host_clock) != NG.life_at(int(homes[k][0]), k, homes.size(), at, share, 1.0, 21.0, g):
				differ += 1
	print("WINDOW_LIFE: W4 guest against host over 10 min: %d steps differ" % differ)
	if differ > 0:
		_fail("the guest saw %d steps differently from the host" % differ)

	if DisplayServer.get_name() != "headless":
		await _frame_cost(copies, life_mats, width)
	else:
		print("WINDOW_LIFE: W5 not run (headless: run it in a window for the shader and the frame time)")
	_end()


## W5: draws and GPU time, the four houses in view at night, the homes' shader on and off.
func _frame_cost(copies: Array, life_mats: Array, width: float) -> void:
	var NG = load("res://core/blocks/night_glass.gd")
	var box := _box(copies[0])
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.fov = 60.0
	cam.position = Vector3(0, box.get_center().y, width * 2.6)
	cam.look_at(Vector3(0, box.get_center().y, 0))
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.02, 0.02, 0.05)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.15, 0.15, 0.2)
	root.add_child(env)
	RenderingServer.global_shader_parameter_set("oc_night", 1.0)
	# a moment when a shadow crosses the first house
	var homes: Array = NG.life_windows(SHOP.get_file().get_basename())
	var share := 0.6
	var when := -1.0
	for n in 40000:
		var t := 100.0 + n * 0.25
		for k in homes.size():
			if NG.life_at(int(homes[k][0]), k, homes.size(), copies[1].global_position, share, 1.0, 21.0, t)["shadow"]:
				when = t + 3.0              # (half way: the figure is in the second house's middle)
				break
		if when >= 0.0:
			break
	NG.life_clock = when
	var vp := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var off: Dictionary = {}
	for m: ShaderMaterial in life_mats:
		var s := Shader.new()
		s.code = m.shader.code.replace("on = oc_life(id, uv, at, night, on);", "")
		var o: ShaderMaterial = m.duplicate()
		o.shader = s
		off[m] = o
	var result := {}
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var modes: Array = []
	for r in 4:
		modes.append_array(["on%d" % r, "off%d" % r])
	for mode in modes:
		for c in copies:
			for mi: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false):
				for s in mi.mesh.get_surface_count():
					var m := mi.get_surface_override_material(s)
					var back := m
					for k in off:
						if m == off[k]:
							back = k
					mi.set_surface_override_material(s, off[back] if mode.begins_with("off") and off.has(back) else back)
		var gpu := 0.0
		var draws := 0
		var began := 0
		for f in 330:
			NG.life_clock = when            # (held on the shadow's moment, so the dear path is the one timed)
			RenderingServer.global_shader_parameter_set("oc_life_clock", when)
			RenderingServer.global_shader_parameter_set("oc_hour", 21.0)
			await process_frame
			if f == 30:
				began = Time.get_ticks_usec()
			if f >= 30:
				gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
				draws = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		result[mode] = [gpu / 300.0, draws, (Time.get_ticks_usec() - began) / 1000.0 / 299.0]
		if mode == "on0":
			var shot := ""
			for a in OS.get_cmdline_user_args():
				if a.begins_with("--shot="):
					shot = a.substr(7)
			if shot != "":
				root.get_texture().get_image().save_png(shot)
	var walls := {"on": [], "off": []}
	var gpus := {"on": 0.0, "off": 0.0}
	for mode in modes:
		var k := "on" if mode.begins_with("on") else "off"
		walls[k].append(result[mode][2])
		gpus[k] += result[mode][0] / 4.0
	walls["on"].sort()
	walls["off"].sort()
	var on_ms: float = (walls["on"][1] + walls["on"][2]) * 0.5     # (the middle two of four rounds)
	var off_ms: float = (walls["off"][1] + walls["off"][2]) * 0.5
	print("WINDOW_LIFE: W5 four houses at night filling %s, a shadow crossing (clock %.2f), vsync off: whole frame ms on %s, off %s; middle on %.4f, off %.4f, dearer by %.4f; GPU timer on %.4f off %.4f (0 = this driver gives none); draws on %d, off %d" % [root.get_visible_rect().size, when, walls["on"], walls["off"], on_ms, off_ms, on_ms - off_ms, gpus["on"], gpus["off"], result["on0"][1], result["off0"][1]])
	var period := 1000.0 / maxf(DisplayServer.screen_get_refresh_rate(), 1.0)
	if gpus["on"] <= 0.0 and absf(off_ms - period) < 0.05:
		print("WINDOW_LIFE: W5 the frame time is UNKNOWN here: every frame is the display's %.2f ms and the GPU timer gives none (measure on the PC)" % period)
	result["on"] = result["on0"]
	result["off"] = result["off0"]
	if result["on"][1] != result["off"][1]:
		_fail("the draws differ with the homes' shader on (%d) and off (%d)" % [result["on"][1], result["off"][1]])
	if on_ms - off_ms > 0.1:
		_fail("the homes' shader costs %.4f ms a frame, over 0.1" % (on_ms - off_ms))


func _count(n: Node) -> Array:
	var nodes := n.find_children("*", "", true, false).size()
	var surfaces := 0
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		surfaces += mi.mesh.get_surface_count()
	return [nodes, surfaces]


func _box(n: Node3D) -> AABB:
	var box := AABB()
	var first := true
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = mi.global_transform * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box


func _surfaces(n: Node) -> Array:
	var out: Array = []
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			out.append(mi.get_surface_override_material(s))
	return out


func _fail(why: String) -> void:
	fails.append(why)
	print("WINDOW_LIFE: FAIL - %s" % why)


func _end() -> void:
	print("WINDOW_LIFE: %s" % ("PASS" if fails.is_empty() else "FAIL (%d)" % fails.size()))
	quit(0 if fails.is_empty() else 1)
