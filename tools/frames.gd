extends Node
## Development tool (the PC's, Windows 72): why the window draws what it draws in the air.
##     -- --port=24601 --host --frames --map=base:region     (in a window: a frame needs drawing)
## A camera of its own 300 m over the ground (the ring's east side, as tools/haze.gd's pictures,
## and the middle of the city), looking ahead and 24 degrees down, the city's anchor under it.
## When nothing waits to be built it holds still and, for SECS seconds each, measures:
##   vsync on, then vsync off (no cap), then with vsync off one thing taken away at a time:
##   the sun's shadows, the haze, the far view, the built squares, MSAA.
## Then the same flight as the pictures (130 m/s north along the ring) with vsync on and off.
## Each line: frames a second, the mean and slowest frame (ms), the CPU's and the GPU's time to
## draw the view (RenderingServer's measure), process and physics time, objects, draw calls and
## primitives in view.
## Ends FRAMES: PASS when every measure was taken (a frame drawn, the GPU's time read), and says
## which it is: "screen" (vsync on draws the screen's own refresh rate and vsync off draws far
## more: the screen sets the rate), "vsync" (vsync on halves the refresh rate because a frame is
## a little too long), "gpu" (the GPU's time is most of a frame) or "cpu".
## Godot's process and physics monitors are printed but do not fit the frame times measured here
## (process 24 ms a frame at 474 frames a second, Windows 72), so no verdict rests on them.
## --frames-fault=nogpu leaves the GPU's measure off: FRAMES must FAIL (the proof it can).
## --frames-at=X,Z[,UP] measures one place instead (a town's middle, item 274: before and after its
## blocks), the camera UP metres over it (default 30) looking east and down; --frames-quick takes
## only vsync on and off there, nothing taken away. A fourth number turns the camera from east (0)
## towards north (90) (item 277); --frames-shot=NAME saves what it sees, once built, to
## .test/frames/NAME.png (the game alone: the viewport, no window).

const SECS := 4.0
const UP := 300.0
const PLACES := [
	["ring", Vector3(3560.0, 0.0, -700.0), Vector3(0.0, 0.0, 1.0)],
	["middle", Vector3(-1800.0, 0.0, -550.0), Vector3(1.0, 0.0, 0.0)],
]

var main: Node
var cam: Camera3D
var vp: RID
var failed: Array = []
var fault_nogpu := false
var hz := 60.0


func run(m: Node) -> void:
	main = m
	var places: Array = PLACES
	var up := UP
	var quick := false
	var shot := ""
	for a in OS.get_cmdline_user_args():
		if a == "--frames-fault=nogpu":
			fault_nogpu = true
		elif a == "--frames-quick":
			quick = true
		elif a.begins_with("--frames-shot="):
			shot = a.trim_prefix("--frames-shot=")
		elif a.begins_with("--frames-at="):
			var v: PackedStringArray = a.trim_prefix("--frames-at=").split(",")
			up = float(v[2]) if v.size() > 2 else 30.0
			var turn := deg_to_rad(float(v[3])) if v.size() > 3 else 0.0
			places = [["at %s,%s" % [v[0], v[1]], Vector3(float(v[0]), 0.0, float(v[1])), Vector3(cos(turn), 0.0, -sin(turn))]]
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:view_distance", 800.0)
	var city: Node = main.city
	var me: Node3D = main.local_player()
	var player_cam: Camera3D = me.cam
	cam = Camera3D.new()
	cam.far = player_cam.far if player_cam else 2500.0
	main.add_child(cam)
	cam.make_current()
	vp = get_viewport().get_viewport_rid()
	if not fault_nogpu:
		RenderingServer.viewport_set_measure_render_time(vp, true)
	hz = DisplayServer.screen_get_refresh_rate()
	if hz <= 0.0:
		hz = 60.0
	print("FRAMES: map %s, window %s, screen %.1f Hz, driver %s, adapter %s, MSAA %d, shadow distance %.0f m, camera clip %.0f m, view %.0f m" % [
		main.map_id, str(get_viewport().get_visible_rect().size), hz, RenderingServer.get_current_rendering_driver_name(),
		RenderingServer.get_video_adapter_name(), get_viewport().msaa_3d, main.sun.directional_shadow_max_distance, cam.far, 800.0])
	var verdict := ""
	for place: Array in places:
		var at: Vector3 = place[1]
		var dir: Vector3 = place[2]
		var y: float = city.height(at.x, at.z) + up
		city.extra_anchors.clear()
		city.extra_anchors.append(Vector3(at.x, y, at.z))
		cam.global_position = Vector3(at.x, y, at.z)
		cam.look_at(cam.global_position + dir * 100.0 + Vector3(0.0, -45.0 if up > 100.0 else -up * 0.6, 0.0))
		var began := Time.get_ticks_msec()
		while (Time.get_ticks_msec() - began) < 60000 and not city._to_build.is_empty():
			await get_tree().process_frame
		for i in 30:
			await get_tree().process_frame
		if shot != "":
			DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/frames"))
			get_viewport().get_texture().get_image().save_png("res://.test/frames/%s.png" % shot)
			print("FRAMES: picture .test/frames/%s.png" % shot)
		var name: String = place[0]
		_vsync(true)
		var on: Dictionary = await _measure(name + " vsync on")
		_vsync(false)
		var off: Dictionary = await _measure(name + " vsync off")
		if quick:
			_vsync(true)
			print("FRAMES %s: vsync on %.1f fps; off %.1f fps, frame %.1f ms, slowest %.1f ms, GPU %.1f ms, CPU draw %.1f ms" % [
				name, on["fps"], off["fps"], off["mean"], off["slowest"], off["gpu"], off["cpu"]])
			continue
		main.sun.shadow_enabled = false
		await _measure(name + " no shadows")
		main.sun.shadow_enabled = true
		main.env.fog_enabled = false
		await _measure(name + " no haze")
		main.env.fog_enabled = true
		var far: Node3D = city.get_node_or_null("FarView")
		if far:
			far.visible = false
			await _measure(name + " no far view")
			far.visible = true
		var hidden: Array = []
		for c in city.get_children():
			if c is Node3D and c != far and (c as Node3D).visible:
				(c as Node3D).visible = false
				hidden.append(c)
		await _measure(name + " no built squares (%d nodes hidden)" % hidden.size())
		for c: Node3D in hidden:
			c.visible = true
		var msaa := get_viewport().msaa_3d
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
		await _measure(name + " no MSAA")
		get_viewport().msaa_3d = msaa
		if name == "ring":
			# What the pictures do: fly north along the ring at the jet's speed.
			_vsync(true)
			await _measure("ring flying 130 m/s vsync on", dir * 130.0, y)
			_vsync(false)
			await _measure("ring flying 130 m/s vsync off", dir * 130.0, y)
		_vsync(true)
		var kind := "cpu"
		var frame_ms: float = off["mean"]
		if absf(on["fps"] - hz) < hz * 0.05 and off["fps"] > on["fps"] * 1.5:
			kind = "screen"
		elif on["fps"] < hz * 0.6 and off["fps"] > on["fps"] * 1.3:
			kind = "vsync"
		elif off["gpu"] > 0.75 * frame_ms:
			kind = "gpu"
		print("FRAMES %s: %s (vsync on %.1f fps; off %.1f fps, frame %.1f ms, GPU %.1f ms, CPU draw %.1f ms, process %.1f ms, physics %.1f ms; a %.0f Hz screen's frame is %.1f ms)" % [
			name, kind, on["fps"], off["fps"], frame_ms, off["gpu"], off["cpu"], off["process"], off["physics"], hz, 1000.0 / hz])
		if verdict == "":
			verdict = kind
	city.extra_anchors.clear()
	_vsync(true)
	print("FRAMES: %s" % ("PASS (%s)" % verdict if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


func _vsync(on: bool) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if on else DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0


## SECS seconds of frames; with a velocity the camera and the anchor fly.
func _measure(what: String, vel := Vector3.ZERO, y := 0.0) -> Dictionary:
	var city: Node = main.city
	for i in 10:
		await get_tree().process_frame
	var n := 0
	var t := 0.0
	var slowest := 0.0
	var gpu := 0.0
	var cpu := 0.0
	var process := 0.0
	var physics := 0.0
	var objects := 0.0
	var calls := 0.0
	var prims := 0.0
	var last := Time.get_ticks_usec()
	while t < SECS:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		var dt := (now - last) / 1000.0
		last = now
		t += dt / 1000.0
		n += 1
		slowest = maxf(slowest, dt)
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp)
		process += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		physics += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		objects += Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
		calls += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		prims += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		if vel != Vector3.ZERO:
			var p := cam.global_position + vel * (dt / 1000.0)
			p.y = y
			cam.global_position = p
			city.extra_anchors[0] = p
	var r := {"fps": n / t, "mean": t * 1000.0 / n, "slowest": slowest, "gpu": gpu / n, "cpu": cpu / n,
			"process": process / n, "physics": physics / n}
	print("FRAMES %s: %.1f fps, frame %.1f ms (slowest %.1f), GPU %.2f ms, CPU draw %.2f ms, process %.1f ms, physics %.1f ms, objects %.0f, draw calls %.0f, primitives %.0fk, waiting %d" % [
		what, r["fps"], r["mean"], slowest, r["gpu"], r["cpu"], r["process"], r["physics"], objects / n, calls / n, prims / n / 1000.0, city._to_build.size()])
	if r["gpu"] <= 0.0:
		failed.append(what + ": no GPU time read")
	if n < 10:
		failed.append(what + ": %d frames" % n)
	return r
