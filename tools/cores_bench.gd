extends Node
## Development tool (item 374): what a busy place costs a frame, a physics step and the main thread, in a window.
##     -- --host --coresbench=stand,drive --map=base:region          (about a minute)
##     -- --host --coresbench=start --map=base:region --bake-dir=<a new name>      (the first minute with no kept squares)
## stand: on foot downtown (0, 0), once nothing waits to be built, SECS seconds. drive: a pickup moved at DRIVE_MPS
## along the streets from there, the straightest way on at each corner, the same way every run. start: from the moment
## the game is entered, START_SECS, whatever waits.
## For each: the frame's time (median, 95th, worst; the frame rate is not capped and vsync is off), what it was made of
## (tools/frame_marks.gd), each script's share of a physics step (tools/step_systems.gd), the traffic script's own
## parts, and the city's block work on the main thread by piece. --coresbench-secs=N holds each N seconds.
## --coresbench-noidle: the kept city is not baked meanwhile for standing still (core/bake_ahead.gd), which differs from run to run.
## Nothing is judged: compare two builds run back to back, twice each.

const FrameMarks := preload("res://tools/frame_marks.gd")
const StepSystems := preload("res://tools/step_systems.gd")
const START_SECS := 60.0
const DRIVE_MPS := 13.0
const PARTS := ["total", "physics_scripts", "physics_engine", "scripts", "tidying", "drawing", "after", "draw_gpu", "steps", "shaders"]

var main: Node
var city: Node
var me: Node3D
var marks: Node
var sys: Node
var secs := 20.0
var rows: Array = []
var on := false
var _seen: Dictionary = {}


func run(m: Node) -> void:
	main = m
	var what: Array = ["stand", "drive"]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--coresbench="):
			what = Array(a.get_slice("=", 1).split(","))
		elif a.begins_with("--coresbench-secs="):
			secs = float(a.get_slice("=", 1))
	seed(374)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	marks = FrameMarks.new()
	add_child(marks)
	sys = StepSystems.new()
	add_child(sys)
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	Net.ui_open = false
	for r in get_tree().root.find_children("*", "", true, false):       # (its own look at the steps, a few seconds a minute, would move the bands of ours)
		if r.get_script() != null and r.get_script().resource_path.ends_with("lag_recorder.gd"):
			r.off = true
	city = main.city
	me = main.local_player()
	if "--coresbench-noidle" in OS.get_cmdline_user_args():
		city.stream["idle_speed"] = -1.0
	print("CORES: version %s, map %s, %d processors, window %s, %s" % [ProjectSettings.get_setting("application/config/version"), main.map_id,
		OS.get_processor_count(), str(get_viewport().get_visible_rect().size), RenderingServer.get_video_adapter_name()])
	if "start" in what:
		await _hold("start", START_SECS, Callable())
	if "stand" in what:
		var at: Vector3 = main.ground(Vector3.ZERO) + Vector3.UP * 0.2
		var keep := func() -> void:
			if me.global_position.distance_to(at) > 3.0:
				me.global_position = at
		me.global_position = at
		await _settle(keep)
		await _hold("stand", secs, keep)
	if "drive" in what:
		await _drive()
	print("CORES: DONE")
	main.quit_quietly()


func _process(_d: float) -> void:
	if on and not marks.frames.is_empty() and not is_same(marks.frames[-1], _seen):
		_seen = marks.frames[-1]
		rows.append(_seen)


func _settle(keep: Callable) -> void:
	var t0 := Time.get_ticks_msec()
	var calm := 0
	city.refresh(false, true)
	while Time.get_ticks_msec() - t0 < 60000 and calm < 60:
		await get_tree().physics_frame
		keep.call()
		calm = calm + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() == 0 and Time.get_ticks_msec() - t0 > 1000 else 0
	print("CORES: settled in %.1f s" % [(Time.get_ticks_msec() - t0) / 1000.0])
	var fill := Time.get_ticks_msec()          # the street fills
	while Time.get_ticks_msec() - fill < 8000:
		await get_tree().physics_frame
		keep.call()


## The corners from the one nearest the middle, the straightest way on each time.
func _route(metres: float) -> Array:
	var best = null
	for k in city.roads:
		if best == null or city.corner_pos(k).length() < city.corner_pos(best).length():
			best = k
	var out: Array = [best]
	var dir := Vector3.RIGHT
	var gone := 0.0
	while gone < metres:
		var here = out[-1]
		var next = null
		var score := -INF
		for n in city.roads.get(here, []):
			if n in out:
				continue
			var to: Vector3 = (city.corner_pos(n) - city.corner_pos(here)) * Vector3(1, 0, 1)
			var s := to.normalized().dot(dir) - (0.5 if city.corner_pos(n).length() > 500.0 else 0.0)
			if s > score:
				score = s
				next = n
		if next == null:
			break
		dir = ((city.corner_pos(next) - city.corner_pos(here)) * Vector3(1, 0, 1)).normalized()
		gone += city.corner_pos(next).distance_to(city.corner_pos(here))
		out.append(next)
	return out


func _drive() -> void:
	var route := _route(DRIVE_MPS * secs + 50.0)
	var at := func(gone: float) -> Transform3D:
		var i := 0
		while i < route.size() - 2 and gone > ((city.corner_pos(route[i + 1]) - city.corner_pos(route[i])) * Vector3(1, 0, 1)).length():
			gone -= ((city.corner_pos(route[i + 1]) - city.corner_pos(route[i])) * Vector3(1, 0, 1)).length()
			i += 1
		var a: Vector3 = city.corner_pos(route[i])
		var dir: Vector3 = ((city.corner_pos(route[i + 1]) - a) * Vector3(1, 0, 1)).normalized()
		var p: Vector3 = a + dir * gone + Vector3(-dir.z, 0, dir.x) * 2.0
		p.y = city.road_height(route[i], route[i + 1], p.x, p.z) + 0.6
		return Transform3D(Basis.looking_at(-dir), p)
	var start: Transform3D = at.call(0.0)
	me.global_position = start.origin + Vector3(2, 0.5, 0)
	var car: Node3D = main.spawn_entity({"id": "base:pickup", "xform": start})
	car.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	car.freeze = true
	me.set_physics_process(true)
	me.pending_vehicle = car
	car.request_enter()
	for i in 20:
		await get_tree().physics_frame
		car.global_transform = start
	var keep := func() -> void:
		car.global_transform = start
	await _settle(keep)
	print("CORES: at the wheel: %s; the way: %s" % [me.get("in_car"), str(route.slice(0, 8))])
	var t0 := Time.get_ticks_msec()
	await _hold("drive", secs, func() -> void:
		car.global_transform = at.call(DRIVE_MPS * (Time.get_ticks_msec() - t0) / 1000.0))


func _hold(name: String, hold: float, keep: Callable) -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	var a0: Dictionary = amb.stats.duplicate(true) if amb != null else {}
	var p0: Dictionary = (city.stats.get("pieces", {}) as Dictionary).duplicate(true)
	var w0 := int(city.stats.get("work_usec", 0))
	var b0: Dictionary = city.bake_stats.duplicate(true)
	rows.clear()
	sys.reset()
	sys.slow_ms = 25.0
	on = true
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < hold * 1000.0:
		await get_tree().physics_frame
		if keep.is_valid():
			keep.call()
	on = false
	var n := rows.size()
	if n == 0:
		print("CORES: %s no frames" % name)
		return
	var line := PackedStringArray()
	for k: String in PARTS:
		var each: Array = rows.map(func(r): return float(r[k]))
		each.sort()
		var sum := 0.0
		for v in each:
			sum += v
		line.append("%s %.2f/%.2f/%.2f/%.1f" % [k, sum / n, each[n / 2], each[int(n * 0.95)], each[-1]])
	print("CORES: %s %d frames in %.0f s. mean/median/95th/worst ms: %s" % [name, n, hold, ", ".join(line)])
	var over: Array = rows.duplicate()
	over.sort_custom(func(x, y): return x["total"] > y["total"])
	for r: Dictionary in over.slice(0, 6):
		print("CORES: %s   slow frame %s" % [name, marks.told(r)])
	var s: Array = sys.step_ms.duplicate()
	s.sort()
	print("CORES: %s steps %d: scripts median %.2f ms, 95th %.2f, worst %.1f" % [name, s.size(), s[s.size() / 2], s[int(s.size() * 0.95)], s[-1]])
	for r in sys.table().slice(0, 14):
		print("CORES: %s   %s (%d) %.3f ms a step" % [name, r[0], r[1], r[2] / 1000.0])
	for st: Dictionary in sys.slow.slice(0, 6):
		var sp: Dictionary = st["parts"]
		var sk := sp.keys()
		sk.sort_custom(func(x, y): return sp[x] > sp[y])
		print("CORES: %s   slow step %.1f ms: %s" % [name, st["ms"], ", ".join(sk.slice(0, 4).map(func(k): return "%s %.1f" % [k, sp[k] / 1000.0]))])
	if amb != null:
		var steps := maxi(1, int(amb.stats.get("drive_steps", 0)) - int(a0.get("drive_steps", 0)))
		var words := PackedStringArray()
		for k in ["drive_ms", "keep_ms", "wait_ms", "think_ms", "walkers_usec"]:
			if amb.stats.has(k):
				words.append("%s %.3f" % [k, (float(amb.stats[k]) - float(a0.get(k, 0.0))) / steps])
		print("CORES: %s traffic a step: %s; %d cars, %d walkers, %d vehicles, %d people" % [name, ", ".join(words), amb.cars.size(), amb.walkers.size(),
			get_tree().get_nodes_in_group("vehicles").size(), get_tree().get_nodes_in_group("npcs").size()])
	var p1: Dictionary = city.stats.get("pieces", {})
	var pk := p1.keys()
	var spent := func(k) -> float: return float(p1[k][1]) - (float(p0[k][1]) if p0.has(k) else 0.0)
	pk.sort_custom(func(x, y): return spent.call(x) > spent.call(y))
	print("CORES: %s block work %.0f ms on the main thread" % [name, (int(city.stats.get("work_usec", 0)) - w0) / 1000.0])
	for k in pk:
		var c := int(p1[k][0]) - (int(p0[k][0]) if p0.has(k) else 0)
		if c > 0:
			print("CORES: %s   piece %s: %d, %.0f ms, %.2f each; slowest yet %.1f at %s" % [name, k, c, spent.call(k), spent.call(k) / c, p1[k][2], p1[k][3]])
	print("CORES: %s squares read %d, live %s, stale %d" % [name, int(city.bake_stats.get("squares_read", 0)) - int(b0.get("squares_read", 0)), str(city.bake_stats.get("live", {})), int(city.bake_stats.get("stale", 0))])
