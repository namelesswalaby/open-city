extends Node
## Measurement: what each kind of thing on Oxgate's Main Street costs to draw. In a window, from one camera 12 m up, it hides
## one kind at a time and reads the draws, the processor's drawing time and the graphics card's, against the same view
## with everything shown, read again each time just before.
##     godot --path . --disable-vsync --resolution 1920x1080 tools/oxgate_where.tscn -- --solo --map=base:region --at=-7060,7950 --look=-7360,7950 --time=13 --weather=clear [--moving]
## (--shadows: what each kind's shadows cost, not the thing itself.)
## (--moving: with people and traffic; without, the parked cars only.) Prints a WHERE line a kind, the dearest first.

const SECS := 2.5
const KINDS := [      # the first that a thing's path holds
	["people", ["/pedestrian", "/jogger"]], ["parked and moving cars", ["/Entities/"]],
	["traffic lights", ["/Signals/"]], ["trees", ["/Trees/", "Tree"]], ["the forest at the edge", ["/EdgeForest/"]],
	["the far city and country", ["/FarView/", "/FarCountry/"]], ["street lamps", ["/Lamps/", "Lamp"]],
	["bins, benches, hydrants", ["/Street/"]], ["wires and poles", ["Wire", "Pole"]], ["shop signs", ["/Signs/"]], ["adverts", ["/Ads/"]],
	["road paint models", ["_marks_"]], ["tracks", ["track", "Track", "rail_"]], ["roads", ["/Ways"]], ["ground", ["/Ground/"]],
	["yards, sheds, garages", ["/Yard_"]], ["buildings", ["/World/"]], ["the rest", ["/"]]]

var main: Node
var vp: RID


func _ready() -> void:
	call_deferred("run")


func _arg(name: String, or_else: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with(name + "="):
			return a.get_slice("=", 1)
	return or_else


func _xz(s: String) -> Vector2:
	return Vector2(float(s.get_slice(",", 0)), float(s.get_slice(",", 1)))


func _read(secs := SECS) -> Dictionary:
	for i in 12:
		await get_tree().process_frame
	var o := {"n": 0, "t": 0.0, "gpu": 0.0, "cpu": 0.0, "calls": 0.0, "prims": 0.0, "script": 0.0, "physics": 0.0}
	var last := Time.get_ticks_usec()
	while o["t"] < secs:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		o["t"] += (now - last) / 1e6
		last = now
		o["n"] += 1
		o["gpu"] += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		o["cpu"] += RenderingServer.viewport_get_measured_render_time_cpu(vp)
		o["calls"] += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		o["prims"] += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		o["script"] += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		o["physics"] += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
	for k in ["gpu", "cpu", "calls", "prims", "script", "physics"]:
		o[k] /= o["n"]
	o["ms"] = o["t"] * 1000.0 / o["n"]
	return o


func _kinds() -> Dictionary:
	var out := {}
	for n: GeometryInstance3D in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		if not n.is_visible_in_tree():
			continue
		var path := str(n.get_path())
		for k: Array in KINDS:
			if (k[1] as Array).any(func(w): return path.contains(w)):
				(out.get_or_add(k[0], []) as Array).append(n)
				break
	return out


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	if not "--moving" in OS.get_cmdline_user_args():
		Rules.set_value("base:pedestrians", 0)
		Rules.set_value("base:traffic", 0)
	var at := _xz(_arg("--at", "-7060,7950"))
	var look := _xz(_arg("--look", "-7360,7950"))
	var p: Node3D = main.local_player()
	p.global_position = main.ground(Vector3(at.x, 0, at.y)) + Vector3.UP * 0.3
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 90000 and (main.city._to_build.size() > 0 or Time.get_ticks_msec() - t0 < 15000):
		await get_tree().process_frame
	var cam := Camera3D.new()
	add_child(cam)
	var own: Array = p.find_children("*", "Camera3D", true, false)
	if own.size() > 0:
		cam.far = own[0].far
		cam.fov = own[0].fov
	cam.look_at_from_position(main.ground(Vector3(at.x, 0, at.y)) + Vector3.UP * float(_arg("--height", "12")), main.ground(Vector3(look.x, 0, look.y)))
	cam.current = true
	vp = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await _read(2.0)
	var all := await _read(6.0)
	print("WHERE everything at %s looking to %s: %.1f fps, %.0f draws, %.2f M triangles, drawing %.2f ms on the processor, %.2f on the card; the game's own frame work %.1f ms, a physics step %.1f ms" % [at, look, 1000.0 / all["ms"], all["calls"], all["prims"] / 1e6, all["cpu"], all["gpu"], all["script"], all["physics"]])
	var only_shadows := "--shadows" in OS.get_cmdline_user_args()
	var rows: Array = []
	for k: Array in KINDS + [["shadows of the sun", []]]:
		var before := await _read()
		var hid: Array = []
		var suns: Array = []
		if k[1].is_empty():
			for l: DirectionalLight3D in get_tree().root.find_children("*", "DirectionalLight3D", true, false):
				if l.shadow_enabled:
					l.shadow_enabled = false
					suns.append(l)
		else:
			hid = _kinds().get(k[0], [])
			if only_shadows:
				hid = hid.filter(func(n): return n.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON)
			for n: GeometryInstance3D in hid:
				if only_shadows:
					n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				else:
					n.visible = false
		var after := await _read()
		for n in hid:
			if is_instance_valid(n) and only_shadows:
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			elif is_instance_valid(n):
				n.visible = true
		for l in suns:
			l.shadow_enabled = true
		rows.append([before["calls"] - after["calls"], "WHERE %-26s %5.0f draws  %6.0f thousand triangles  %5.2f ms processor  %5.2f ms card  %5.2f ms a frame  (%d things)" % [k[0], before["calls"] - after["calls"], (before["prims"] - after["prims"]) / 1000.0, before["cpu"] - after["cpu"], before["gpu"] - after["gpu"], before["ms"] - after["ms"], hid.size()]])
	rows.sort_custom(func(a, b): return a[0] > b[0])
	for r: Array in rows:
		print(r[1])
	print("WHERE: %s" % ("PASS" if all["gpu"] > 0.0 and rows[0][0] > 0.0 else "FAIL (no window, or nothing was drawn)"))
	main.quit_quietly(0 if all["gpu"] > 0.0 and rows[0][0] > 0.0 else 1)
