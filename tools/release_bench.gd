extends "res://tools/cost_tour.gd"
## Development tool (item 368): two of walaby's lag places timed in a window, so a release build
## can be set beside the debug copy players run (the same project folder, two Godot programs).
##     <godot> --path . --disable-vsync -- --host --releasebench --map=base:region --port=24601
## The places are tools/cost_tour.gd's, held 30 s each once nothing waits to be built:
##   station  on foot on the Ditch Line's Yards platform (Warehouses' underground station), a train in
##   hover    a helicopter held at 95 m near (-120, -1050)
## With --bench-all also the spawn (start), the pickup at 6 km/h and Oxgate's crossroads, in the cost tour's order.
## The frame rate is not capped (Engine.max_fps 0; start it with --disable-vsync), so the frame rate
## is what the machine can do. One line each:
##   BENCH: <place> build=<debug|release> fps=F mean_ms=M p99_ms=P worst_ms=W script_ms=S
##          render_cpu_ms=C gpu_ms=G frames=N
## script: Godot's process + physics monitors, the mean a frame; render_cpu and gpu: the main
## viewport's measured render times (RenderingServer), the mean a frame. Not a check: it judges
## nothing, it measures.

const BENCH_SECS := 30.0

var _vp: RID
var _rend: Array = []           # [cpu ms, gpu ms] a frame while sampling


func run(m: Node) -> void:
	main = m
	_hold = BENCH_SECS
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	Engine.max_fps = 0
	Net.ui_open = false
	city = main.city
	me = main.local_player()
	_vp = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_vp, true)
	print("BENCH: version %s, build %s, renderer %s, %s" % [ProjectSettings.get_setting("application/config/version"),
		"debug" if OS.is_debug_build() else "release", RenderingServer.get_current_rendering_method(),
		RenderingServer.get_video_adapter_name()])
	if "--bench-all" in OS.get_cmdline_user_args():    # perf/overnight: every one of the cost tour's places, not two
		await _sample("start", BENCH_SECS, 0.0)
		await _station()
		await _pickup()
		await _hover()
		await _crossroads()
	else:
		await _station()
		await _hover()
	print("BENCH: DONE")
	main.quit_quietly()


func _process(d: float) -> void:
	super(d)
	if _on:
		_rend.append([RenderingServer.viewport_get_measured_render_time_cpu(_vp) + RenderingServer.get_frame_setup_time_cpu(),
			RenderingServer.viewport_get_measured_render_time_gpu(_vp)])


func _sample(moment: String, secs: float, _waited: float, hold: Callable = Callable(), _cars: int = -1) -> void:
	_frames.clear()
	_rend.clear()
	_on = true
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < secs * 1000.0:
		await get_tree().process_frame
		if hold.is_valid():
			hold.call()
	_on = false
	var wall := (Time.get_ticks_msec() - t0) / 1000.0
	var n := maxi(1, _frames.size())
	var ms: Array = _frames.map(func(f): return f[0])
	ms.sort()
	var sum := 0.0
	var script := 0.0
	for f in _frames:
		sum += f[0]
		script += f[1] + f[2]
	var cpu := 0.0
	var gpu := 0.0
	for r in _rend:
		cpu += r[0]
		gpu += r[1]
	var nr := maxi(1, _rend.size())
	var worst: float = ms[-1] if not ms.is_empty() else 0.0
	var p99: float = ms[mini(ms.size() - 1, int(ms.size() * 0.99))] if not ms.is_empty() else 0.0
	print("BENCH: %s build=%s fps=%.1f mean_ms=%.2f p99_ms=%.1f worst_ms=%.1f script_ms=%.2f render_cpu_ms=%.2f gpu_ms=%.2f frames=%d" % [
		moment, "debug" if OS.is_debug_build() else "release", _frames.size() / wall, sum / n, p99, worst,
		script / n, cpu / nr, gpu / nr, _frames.size()])
