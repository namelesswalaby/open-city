extends Node
## Measurement (item 280): frame time and draw calls standing at Oxgate's centre (base:region), in a window.
##     -- --host --oxgatecost --map=base:region --port=N [--oxgate-merge=on] [--oxgate-max-draws=N] [--oxgate-at=X,Z] [--oxgate-look=X,Z]
## Puts the player at Oxgate's centre, waits until nothing waits to be built, and for SECS seconds reads
## Godot's draw calls, objects, GPU and CPU render time and the frame time. Prints
##     OXGATE: <fps>, frame <ms>, GPU <ms>, CPU draw <ms>, objects <n>, draw calls <n>, merged <n> -> <m>
## and the triangles drawn. --oxgate-eye=H stands that camera H metres above the ground in place of 12 (1.7: someone on the sidewalk).
## --oxgate-views=FILE.json reads several cameras in one run, the whole list twice over (--oxgate-once: once): [{"name", "from": [x, up, z], "at": [x, up, z],
## "hour", "weather", "fov", "lod"}, ..], heights over the ground; it prints one VIEW line for each and saves its picture in .test/<--out=, or cost>/.
## Ends OXGATECOST: PASS when it read frames and a GPU time, and with --oxgate-max-draws=N the calls
## are at most N (the check that a merge holds). --oxgate-merge=on puts core/block_merge.gd on (off by default: the "before").
## --oxgate-at=X,Z stands the player somewhere else in the town (the mall's car park, the flats, the strip: Windows 401), and
## --oxgate-look=X,Z looks from 12 m above that spot at a point on the ground, with a camera of the tool's own: without
## it the view is wherever the player's camera happens to face, and two runs drew 1,999 and 5,049 objects.

const BlockMerge := preload("res://core/block_merge.gd")
const Weather := preload("res://core/weather.gd")
const SECS := 8.0
const VIEW_SECS := 3.0
var AT := Vector2(-6850.0, 6850.0)

var main: Node


func run(m: Node) -> void:
	main = m
	var max_calls := -1
	var look := Vector2.INF
	var eye := 12.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--oxgate-max-draws="):
			max_calls = int(a.get_slice("=", 1))
		if a.begins_with("--oxgate-at="):
			var xz := a.get_slice("=", 1).split(",")
			if xz.size() == 2:
				AT = Vector2(float(xz[0]), float(xz[1]))
		if a.begins_with("--oxgate-eye="):
			eye = float(a.get_slice("=", 1))
		if a.begins_with("--oxgate-look="):
			var lk := a.get_slice("=", 1).split(",")
			if lk.size() == 2:
				look = Vector2(float(lk[0]), float(lk[1]))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	var city: Node = main.city
	var p: Node3D = main.local_player()
	p.global_position = main.ground(Vector3(AT.x, 0.0, AT.y)) + Vector3.UP * 0.3
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 90000:
		p.global_position.x = AT.x
		p.global_position.z = AT.y
		await get_tree().process_frame
		if city._to_build.size() == 0 and Time.get_ticks_msec() - t0 > 5000:
			break
	for i in 120:
		await get_tree().process_frame
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--oxgate-views="):
			await _views(a.get_slice("=", 1), p)
			return
	if look != Vector2.INF:
		var cam := Camera3D.new()
		add_child(cam)
		var own: Array = p.find_children("*", "Camera3D", true, false)
		if own.size() > 0:
			cam.far = (own[0] as Camera3D).far
			cam.fov = (own[0] as Camera3D).fov
		cam.look_at_from_position(main.ground(Vector3(AT.x, 0.0, AT.y)) + Vector3.UP * eye, main.ground(Vector3(look.x, 0.0, look.y)), Vector3.UP)
		cam.current = true
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for i in 30:
		await get_tree().process_frame
	var n := 0
	var t := 0.0
	var gpu := 0.0
	var cpu := 0.0
	var objects := 0.0
	var calls := 0.0
	var tris := 0.0
	var last := Time.get_ticks_usec()
	while t < SECS:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		t += (now - last) / 1e6
		last = now
		n += 1
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp)
		objects += Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
		calls += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		tris += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	print("OXGATE at (%.0f, %.0f): %.1f fps, frame %.1f ms, GPU %.2f ms, CPU draw %.2f ms, objects %.0f, draw calls %.0f, triangles %.0f, merged %d pieces, %d meshes into %d surfaces, scene pieces %d" % [
		AT.x, AT.y, n / t, t * 1000.0 / n, gpu / n, cpu / n, objects / n, calls / n, tris / n, BlockMerge.stats[0], BlockMerge.stats[1], BlockMerge.stats[2], int(city.stats.get("scene_pieces", 0))])
	var fail := ""
	if n < 10 or cpu <= 0.0:
		fail = "no frames or no render time read (headless?)"
	elif max_calls >= 0 and calls / n > max_calls:
		fail = "%.0f draw calls, over %d" % [calls / n, max_calls]
	print("OXGATECOST: " + ("PASS" if fail == "" else "FAIL (" + fail + ")"))
	get_tree().quit(0 if fail == "" else 1)


func _views(file: String, p: Node3D) -> void:
	var list = JSON.parse_string(FileAccess.get_file_as_string(file))
	if not (list is Array) or list.is_empty():
		print("OXGATECOST: FAIL (no views in %s)" % file)
		get_tree().quit(1)
		return
	var out := "cost"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out = a.get_slice("=", 1)
	var folder := ProjectSettings.globalize_path("res://.test/" + out)
	DirAccess.make_dir_recursive_absolute(folder)
	var cam := Camera3D.new()
	add_child(cam)
	var own: Array = p.find_children("*", "Camera3D", true, false)
	if own.size() > 0:
		cam.far = (own[0] as Camera3D).far
		cam.fov = (own[0] as Camera3D).fov
	cam.current = true
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value(Weather.RULE, true)
	var own_lod: float = get_viewport().mesh_lod_threshold
	var own_fov: float = cam.fov
	var bad := 0
	var turns := 1 if "--oxgate-once" in OS.get_cmdline_user_args() else 2
	for turn in turns:
		for v: Dictionary in list:
			Rules.set_value("base:time_of_day", float(v.get("hour", 12.0)))
			Rules.set_value(Weather.HOLD, Weather.hold_number(str(v.get("weather", "clear"))))
			var from := Vector3(v["from"][0], 0.0, v["from"][2])
			var at := Vector3(v["at"][0], 0.0, v["at"][2])
			cam.look_at_from_position(main.ground(from) + Vector3.UP * float(v["from"][1]), main.ground(at) + Vector3.UP * float(v["at"][1]), Vector3.UP)
			get_viewport().mesh_lod_threshold = float(v.get("lod", own_lod))      # (0: every model whole, none of the import's own far simplifying)
			cam.fov = float(v.get("fov", own_fov))
			var began := Time.get_ticks_msec()
			while Time.get_ticks_msec() - began < 3000 or (main.city._to_build.size() > 0 and Time.get_ticks_msec() - began < 30000):
				await get_tree().process_frame
			var ms: Array[float] = []
			var sums := {"gpu": 0.0, "draw": 0.0, "game": 0.0, "calls": 0.0, "tris": 0.0, "objects": 0.0}
			var t := 0.0
			var last := Time.get_ticks_usec()
			while t < VIEW_SECS:
				await get_tree().process_frame
				var now := Time.get_ticks_usec()
				ms.append((now - last) / 1000.0)
				t += (now - last) / 1e6
				last = now
				sums["gpu"] += RenderingServer.viewport_get_measured_render_time_gpu(vp)
				sums["draw"] += RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu()
				sums["game"] += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
				sums["calls"] += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
				sums["tris"] += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
				sums["objects"] += Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
			var n := ms.size()
			ms.sort()
			if n < 10 or sums["gpu"] <= 0.0:
				bad += 1
			print("VIEW %s turn %d: %.1f fps, middle frame %.2f ms, GPU %.2f ms, CPU draw %.2f ms, game %.2f ms, draws %.0f, triangles %.0f, objects %.0f" % [v["name"], turn + 1, n / t, ms[n / 2],
				sums["gpu"] / n, sums["draw"] / n, sums["game"] / n, sums["calls"] / n, sums["tris"] / n, sums["objects"] / n])
			if turn == 0:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("%s/%s.png" % [folder, v["name"]])
	print("OXGATECOST: " + ("PASS (%d views, %d times)" % [list.size(), turns] if bad == 0 else "FAIL (%d views gave no frames or no graphics time)" % bad))
	get_tree().quit(0 if bad == 0 else 1)
