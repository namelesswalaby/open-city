extends Node
## Development tool (pool P3): a ten-minute drive, and where the frame time goes.
##     -- --port=24611 --host --longdrive --map=base:region      (headless or in a window; about eleven minutes)
##     --secs=N            game seconds driven (600)
##     --longdrive-fault   puts back the cost this tool found and Iteration 262 took away (city.road_segments_near
##                         looking at every stretch on the map): D3's cost must FAIL
##     --longdrive-from=X  begin where the motorway reaches x X (a short look at one place, with --secs)
##     --render-scale=S    draw the 3D at S of the window's size (Godot's scaling_3d_scale, 0.25 to 1; pool P101,
##                         the game on a slow machine: with the rules turned down, --rule=base:view_distance=160 ...)
##     --longdrive-route=x,z;x,z;...  drive this line on the ground instead of the motorway (item 265: the bus's
##                         stretch of base:region), at --longdrive-speed=M m/s (8), there and back in --secs
##     --longdrive-fault=walkers  every traffic car sorts every person on foot again, every step (item 265): D4 must FAIL
##     --longdrive-fault=lanes    every person looks at the lanes every step again (item 265)
##     --longdrive-fault=junctions    omit a local junction (D5 must fail)
##     --uncapped          in a window, no 60 cap and no vsync: a frame's total is then what drawing it costs this
##                         machine, the card's share too (P101: a capped frame is 16.7 ms however light it is)
## Also prints LONGDRIVE memory: the most memory the drive held (Godot's static memory and the card's video
## memory, sampled every frame) and the nodes and objects at the end, and the 99th-centile frame (P101).
## The player is carried along the east-west motorway of region.json from its west end, through
## the city it runs into, to its east end and back, at the speed that does that and a fifth of
## it back in --secs (25 to 60 m/s; 40 in ten minutes), a metre over the road, as tools/popin.gd carries it. The kept city is on (the
## game's default), and traffic, people and police at the game's own numbers, so every frame holds
## what a frame in play holds. In a window the frame rate is capped at 60, as a game is; headless
## it runs uncapped, so that a frame's wait for its turn is not counted as work.
## Each frame is split by tools/frame_marks.gd (physics scripts, physics engine, scripts, tidying,
## drawing) and by the game's own clocks, read as they add up:
##     loader       the city's block work (city.stats "pieces", the A7 figure of tools/ahead.gd)
##     city step    the whole of city._physics_process (the loader, the middle level, the refresh)
##     middle       the middle level's tiles put in (core/middle.gd put_ms)
##     traffic      the traffic's driving and keeping the street full (ambient.gd drive_ms, keep_ms)
##     far crowd    the far people and cars (core/far_crowd.gd usec)
## Also LONGDRIVE squares (card H03): the frames a square was read from its file in, against those a square built live was
## finished and written in.
## Prints the worst 20 frames with all of that, then, for each part, its worst frame and how many
## frames it was over A7's 12 ms. Verdicts:
##     D1 a frame of the city's step (city step) is never over 12 ms more than OVER_LEAST times
##     D2 the drive went the whole way (the motorway's east end reached, --secs driven)
##     D3 the roads near a place (city.road_segments_near, which the traffic asks every half second
##        and which cost 4 to 12 ms a time looking at every stretch on the map): the same answer as
##        that look at 60 places along the motorway, and the slowest ask at most D3_MS (1 ms)
## Ends LONGDRIVE: PASS (n verdicts) or LONGDRIVE: FAIL (n): which.

const FrameMarks := preload("res://tools/frame_marks.gd")
const RunSettings := preload("res://tools/run_settings.gd")
const Npc := preload("res://core/npc.gd")
const D4_LOADER_MS := 100.0  # route: the city's block work in one frame at most (item 265: a square built at once was 500 to 770 ms)
const D4_LOOKS_MS := 1.0     # route: the walkers' lane looks and the cars' look for walkers, ms a physics step on average (item 265: 0.55 mended, 1.5 with the cars' old look)
const CEILING := 12.0
const OVER_LEAST := 3        # frames of the city's step over the ceiling allowed in ten minutes (a cold disc at the start)
const WORST := 20
const LONG_MS := 50.0
const LONG_MOST := 1000
const D3_MS := 1.0           # the roads near a place, one ask (4 to 12 ms before Iteration 262)

var main: Node
var city: Node
var me: Node3D
var ambient: Node
var marks: FrameMarks
var secs := 600.0
var speed := 30.0
var line: PackedVector3Array = PackedVector3Array()
var length := 0.0
var _along := 0.0            # metres from the west end, over there and back (0 .. 2 * length)
var _clock := 0.0
var _moving := false
var _prev := {}
var _pending := {}           # frame number -> the game's clocks' share of it
var worst: Array = []        # the worst frames, slowest first
var long_ones: Array = []    # [ms, at, spot] of every frame of LONG_MS or more (LONG_MOST at most), in the order they came
var parts := {}              # part -> [worst ms, frames over the ceiling]
var sums := {}               # part -> ms added up over every frame (item 265: the means, to set one build beside another)
var frames_seen := 0
var failed: Array = []
var said := 0
var reached_east := false
var fault := false
var _start_along := 0.0
var render_scale := 1.0        # --render-scale=S (P101)
var totals := PackedFloat32Array()   # every frame's total, for the centiles (P101)
var square_frames := {"read": [], "kept": []}   # card H03: the totals of the frames a square was read from its file in, and of those a square built live was finished and kept in
var mem_peak := 0.0            # the most static memory seen while driving, bytes (P101)
var gpu := PackedFloat32Array()    # the card's time for each frame drawn, ms (RenderingServer's measure; P101)
var vmem_peak := 0.0           # the most video memory seen while driving, bytes
var route := PackedVector3Array()   # --longdrive-route (item 265)
var route_speed := 8.0
var fault_walkers := false
var from_x := -INF             # --longdrive-from=X: begin where the motorway reaches x X (a short look at one place)


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--secs="):
			secs = float(a.get_slice("=", 1))
		elif a.begins_with("--longdrive-from="):
			from_x = float(a.get_slice("=", 1))
		elif a.begins_with("--render-scale="):
			render_scale = clampf(float(a.get_slice("=", 1)), 0.25, 1.0)
		elif a.begins_with("--longdrive-route="):
			for pair in a.get_slice("=", 1).split(";", false):
				route.append(Vector3(float(pair.get_slice(",", 0)), 0.0, float(pair.get_slice(",", 1))))
		elif a.begins_with("--longdrive-speed="):
			route_speed = float(a.get_slice("=", 1))
		elif a == "--longdrive-fault=walkers":
			fault_walkers = true
		elif a == "--longdrive-fault=lanes":
			Npc.lane_fault = true
		elif a == "--longdrive-fault":
			fault = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	ambient = _ambient()
	if fault_walkers and ambient:
		ambient.set("fault_walkers", true)
	line = route if route.size() >= 2 else _motorway()
	if line.size() < 2:
		print("LONGDRIVE: FAIL (no east_west motorway: run with --map=base:region)")
		get_tree().quit(1)
		return
	for i in line.size() - 1:
		length += line[i].distance_to(line[i + 1])
	speed = clampf(1.2 * length / secs, 25.0, 60.0)     # the whole motorway and a fifth of it back: 40 m/s in ten minutes
	if route.size() >= 2:
		speed = route_speed
	if from_x > -INF:
		for i in line.size() - 1:
			if line[i + 1].x >= from_x:
				break
			_along += line[i].distance_to(line[i + 1])
	_start_along = _along
	if fault:
		city.set("fault_longdrive", true)
	# In a window the frame is capped at 60, as a game is. Headless nothing is drawn, so a capped
	# frame's wait for its turn would be counted as tidying: there it runs uncapped, and a frame's
	# total is its work alone.
	Engine.max_fps = 0 if DisplayServer.get_name() == "headless" or OS.get_cmdline_user_args().has("--uncapped") else 60
	if OS.get_cmdline_user_args().has("--uncapped") and DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	get_viewport().scaling_3d_scale = render_scale
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	me.set_physics_process(false)
	_place()
	print("LONGDRIVE: map %s, motorway %.0f m from x %.0f to %.0f, %.1f m/s for %.0f s; traffic %s, people %s, police %s; kept city %s; view %s m, far crowd %s, render scale %.2f%s" % [
		city.map.get("name", "?"), length, line[0].x, line[-1].x, speed, secs, Rules.get_value("base:traffic"),
		Rules.get_value("base:pedestrians"), Rules.get_value("base:police"),
		"off" if OS.get_cmdline_user_args().has("--bake=off") else "on", Rules.get_value("base:view_distance"),
		Rules.get_value("base:far_crowd"), get_viewport().scaling_3d_scale, " (FAULT)" if fault else ""])
	city.refresh(true)
	for n in 60:
		await get_tree().physics_frame
	marks = FrameMarks.new()
	add_child(marks)
	process_priority = 900000           # after the game's scripts, before the marks' tail
	_prev = _clocks()
	_moving = true
	while _clock < secs:
		await get_tree().physics_frame
	_moving = false
	_report()


func _physics_process(delta: float) -> void:
	if not _moving:
		return
	_clock += delta
	_along += speed * delta
	if _along >= length:
		reached_east = true
	_place()


func _process(_delta: float) -> void:
	if not _moving or marks == null:
		return
	var f := Engine.get_process_frames()
	var now := _clocks()
	var share := {}
	for k in now:
		share[k] = float(now[k]) - float(_prev.get(k, 0.0))
	share["at"] = _clock
	share["x"] = me.global_position.x
	share["spot"] = me.global_position
	share["log"] = ", ".join(city.frame_log) if city.frame_logged == f else ""
	share["cars"] = get_tree().get_nodes_in_group("vehicles").size()
	share["keep parts"] = ""
	if ambient and float(share["keeping"]) > 1.0:
		var kp: Dictionary = ambient.stats.get("keep_parts", {})
		share["keep parts"] = ", ".join(kp.keys().map(func(n): return "%s %.1f" % [n, kp[n] / 1000.0]))
	_pending[f] = share
	_prev = now
	if marks.frames.is_empty() or not _pending.has(f - 1):
		return
	var fr: Dictionary = marks.frames[-1]
	var mine: Dictionary = _pending[f - 1]
	_pending.erase(f - 1)
	frames_seen += 1
	totals.append(float(fr["total"]))
	for kind: String in square_frames:
		if float(mine[kind]) > 0.0:
			square_frames[kind].append(float(fr["total"]))
	gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
	mem_peak = maxf(mem_peak, Performance.get_monitor(Performance.MEMORY_STATIC))
	vmem_peak = maxf(vmem_peak, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED))
	var row := {"total": fr["total"], "physics scripts": fr["physics_scripts"], "physics engine": fr["physics_engine"],
		"scripts": fr["scripts"], "tidying": fr["tidying"], "drawing": fr["drawing"], "steps": fr["steps"],
		"loader": mine["loader"], "city step": mine["city step"], "middle": mine["middle"],
		"traffic": mine["traffic"], "keeping": mine["keeping"], "far crowd": mine["far crowd"], "walkers ahead": mine["walkers ahead"], "lane looks": mine["lane looks"],
		"at": mine["at"], "x": mine["x"], "spot": mine["spot"], "log": mine["log"], "cars": mine["cars"], "keep parts": mine["keep parts"]}
	for p in ["total", "physics scripts", "physics engine", "scripts", "tidying", "drawing", "loader", "city step", "middle", "traffic", "keeping", "far crowd", "walkers ahead", "lane looks"]:
		var v := float(row[p])
		sums[p] = float(sums.get(p, 0.0)) + v
		var w: Array = parts.get(p, [0.0, 0, 0.0])
		if v > float(w[0]):
			w[0] = v
			w[2] = row["at"]
		if v > CEILING:
			w[1] = int(w[1]) + 1
		parts[p] = w
	sums["physics steps"] = float(sums.get("physics steps", 0.0)) + float(row["steps"])
	if float(row["city step"]) > CEILING and said < 12:
		said += 1
		print("LONGDRIVE OVER: city step %.1f ms at %.0f s (x %.0f): %s" % [row["city step"], row["at"], row["x"], row["log"] if row["log"] != "" else "?"])
	if float(row["total"]) >= LONG_MS and long_ones.size() < LONG_MOST:
		long_ones.append([row["total"], row["at"], row["spot"]])
	if worst.size() < WORST or float(row["total"]) > float(worst[-1]["total"]):
		worst.append(row)
		worst.sort_custom(func(a, b): return float(a["total"]) > float(b["total"]))
		if worst.size() > WORST:
			worst.pop_back()


## The game's clocks that add up, in ms.
func _clocks() -> Dictionary:
	var loader := 0.0
	var all: Dictionary = city.stats.get("pieces", {})
	for piece in all:
		if piece != "freeing":
			loader += float(all[piece][1])
	var mid := 0.0
	if not city.middle.is_empty():
		mid = float(city.middle.get("put_ms", 0.0))
	var traffic := 0.0
	var keep := 0.0
	if ambient:
		traffic = float(ambient.stats.get("drive_ms", 0.0)) + float(ambient.stats.get("keep_ms", 0.0))
		keep = float(ambient.stats.get("keep_ms", 0.0))
	var crowd := 0.0
	if main.far_crowd:
		crowd = float(main.far_crowd.stats.get("usec", 0)) / 1000.0
	return {"loader": loader, "city step": float(city.stats.get("step_usec", 0)) / 1000.0, "middle": mid,
		"traffic": traffic, "keeping": keep, "far crowd": crowd, "read": city.bake_stats["read"], "kept": city.bake_stats["kept"],
		"walkers ahead": float(ambient.stats.get("walkers_usec", 0)) / 1000.0 if ambient else 0.0, "lane looks": Npc.lane_usec / 1000.0}


func _report() -> void:
	print("LONGDRIVE settings: %s" % RunSettings.line(get_viewport()))
	print("LONGDRIVE: %d frames in %.0f s of game time, %.1f frames a second" % [frames_seen, _clock, frames_seen / maxf(1.0, _clock)])
	print("LONGDRIVE worst %d frames (ms):" % worst.size())
	for r: Dictionary in worst:
		print("  %.1f at %.0f s (x %.0f, %d cars): physics scripts %.1f, physics engine %.1f (%d steps), scripts %.1f, tidying %.1f, drawing %.1f | loader %.1f, city step %.1f, middle %.1f, traffic %.1f (keeping the street full %.1f: %s), far crowd %.1f | %s" % [
			r["total"], r["at"], r["x"], r["cars"], r["physics scripts"], r["physics engine"], r["steps"], r["scripts"], r["tidying"], r["drawing"],
			r["loader"], r["city step"], r["middle"], r["traffic"], r["keeping"], r["keep parts"], r["far crowd"], r["log"]])
	for l: Array in long_ones:
		var at: Vector3 = l[2]
		var named: String = main.lag_recorder.district_at(city, at)
		print("LONGDRIVE where: %.1f ms at %.2f s, x %.0f z %.0f, %s" % [l[0], l[1], at.x, at.z, named if named != "" else "open country"])
	print("LONGDRIVE parts (worst frame ms at s, frames over %.0f ms of %d):" % [CEILING, frames_seen])
	for p in parts:
		var w: Array = parts[p]
		print("  %-16s %6.1f ms at %4.0f s, %d over%s" % [p, w[0], w[2], w[1], (", %.1f ms over the ceiling" % (float(w[0]) - CEILING)) if float(w[0]) > CEILING else ""])
	var means := PackedStringArray()
	for p in sums:
		means.append("%s %.2f" % [p, float(sums[p]) / maxf(1.0, frames_seen)])
	print("LONGDRIVE means (ms a frame): %s" % ", ".join(means))
	var sorted := totals.duplicate()
	sorted.sort()
	var p99 := float(sorted[int(sorted.size() * 0.99)]) if sorted.size() > 0 else 0.0
	var p50 := float(sorted[int(sorted.size() * 0.5)]) if sorted.size() > 0 else 0.0
	print("LONGDRIVE frames: median %.1f ms, 99th centile %.1f ms, worst %.1f ms, %d over 16.7 ms, %d over 33.3 ms (render scale %.2f)" % [
		p50, p99, float(sorted[-1]) if sorted.size() > 0 else 0.0, Array(sorted).filter(func(v): return v > 16.7).size(),
		Array(sorted).filter(func(v): return v > 33.3).size(), get_viewport().scaling_3d_scale])
	for kind: String in square_frames:       # (card H03)
		var fs: Array = square_frames[kind]
		fs.sort()
		var all := 0.0
		for v: float in fs:
			all += v
		print("LONGDRIVE squares %s: %d frames, %.1f ms on average, 99th centile %.1f ms, worst %.1f ms" % ["read from their files" if kind == "read" else "built live and kept",
			fs.size(), all / maxf(1.0, fs.size()), fs[int(fs.size() * 0.99)] if not fs.is_empty() else 0.0, fs[-1] if not fs.is_empty() else 0.0])
	var g := gpu.duplicate()
	g.sort()
	var gsum := 0.0
	for v in g:
		gsum += v
	print("LONGDRIVE card: %.2f ms a frame on average, 99th centile %.2f ms, worst %.2f ms (0: not measured, headless or a driver without the card's clock)" % [
		gsum / maxf(1.0, g.size()), float(g[int(g.size() * 0.99)]) if g.size() > 0 else 0.0, float(g[-1]) if g.size() > 0 else 0.0])
	print("LONGDRIVE memory: static %.0f MB at most (%.0f MB at the end), video %.0f MB at most, %d nodes, %d objects" % [
		mem_peak / 1048576.0, Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0, vmem_peak / 1048576.0,
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_COUNT))])
	_d3()
	if route.size() >= 2:
		var steps := maxf(1.0, float(sums.get("physics steps", 0.0)))      # (a step, not a frame: headless frames are uncapped)
		var looks := (float(sums.get("walkers ahead", 0.0)) + float(sums.get("lane looks", 0.0))) / steps
		_verdict("D4 the route, block work", float(parts.get("loader", [0.0])[0]) <= D4_LOADER_MS, "the most in one frame %.1f ms (at most %.0f)" % [float(parts.get("loader", [0.0])[0]), D4_LOADER_MS])
		_verdict("D4 the route, looks for walkers", looks <= D4_LOOKS_MS, "%.2f ms a physics step (at most %.1f): cars' %.2f, walkers' lane looks %.2f" % [
			looks, D4_LOOKS_MS, float(sums.get("walkers ahead", 0.0)) / steps, float(sums.get("lane looks", 0.0)) / steps])
	var city_over: int = int(parts.get("city step", [0.0, 0])[1])
	# (on a route, item 265, D1 is said but not judged: D4 judges the block work)
	_verdict("D1 the city's step", city_over <= OVER_LEAST or route.size() >= 2, "%d frames over %.0f ms (at most %d), the worst %.1f ms" % [city_over, CEILING, OVER_LEAST, float(parts.get("city step", [0.0])[0])])
	var could := _start_along + speed * secs >= length       # (a short look, --secs or --longdrive-from, is not asked to reach the east end)
	_verdict("D2 the whole way", (reached_east or not could) and _clock >= secs - 0.5, "east end %s, %.0f of %.0f s" % ["reached" if reached_east else ("NOT reached" if could else "not in reach of this run"), _clock, secs])
	print("LONGDRIVE: %s" % (("PASS (%d verdicts)" % (7 if route.size() >= 2 else 5)) if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), ", ".join(failed)]))
	await get_tree().create_timer(0.3).timeout
	get_tree().quit(0 if failed.is_empty() else 1)


## D3: the roads near a place, as the traffic asks every half second (ambient.gd, its "far" and
## half a square), at 60 places along the motorway: the same stretches, in the same order, as a
## look at every stretch on the map gives; and the slowest ask at most D3_MS.
func _d3() -> void:
	var within: float = 50.0 + float(city.cell_size) * 0.5
	if ambient and ambient.has_method("_r"):
		within = float(ambient._r("far")) + city.cell_size * 0.5
	var slowest := 0.0
	var differ := 0
	var found := 0
	var was: bool = city.fault_longdrive
	var wrong := 0
	var junctions := 0
	var omit := "--longdrive-fault=junctions" in OS.get_cmdline_user_args()
	for n in 60:
		var at := _at(length * n / 59.0)
		var k: Vector2i = city.cell_of(at)
		var o: Vector3 = city.origin(k)
		var local: Array = city.walk_junctions_near(k)
		var expected: Array = []
		for j: Vector2i in city.roads:
			var p: Vector2 = city.corner_flat(j)
			if absf(p.x - o.x) <= 1.6 * city.cell_size and absf(p.y - o.z) <= 1.6 * city.cell_size:
				expected.append(j)
		if omit and not local.is_empty():
			local.pop_back()
		junctions += expected.size()
		if local != expected:
			wrong += 1
		var t0 := Time.get_ticks_usec()
		var got: Array = city.road_segments_near([at], within)
		slowest = maxf(slowest, (Time.get_ticks_usec() - t0) / 1000.0)
		city.fault_longdrive = true
		var every: Array = city.road_segments_near([at], within)
		city.fault_longdrive = was
		found += got.size()
		if got != every:
			differ += 1
	_verdict("D3 roads near, the same", differ == 0, "%d of 60 places differ from a look at every stretch; %d stretches found in all, within %.0f m" % [differ, found, within])
	_verdict("D3 roads near, the cost", slowest <= D3_MS, "the slowest ask %.2f ms (at most %.1f)" % [slowest, D3_MS])
	_verdict("D5 pavement junctions in road order", wrong == 0 and junctions > 0, "%d of 60 places differ, %d junctions" % [wrong, junctions])


func _verdict(name: String, ok: bool, what: String) -> void:
	print("LONGDRIVE %s: %s (%s)" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


## The player at `_along` metres: out along the motorway, then back.
func _place() -> void:
	var p := _at(_along)
	var dir := (_at(_along + 1.0) - p) * Vector3(1, 0, 1)      # (_at folds at the east end: this is the way the drive goes)
	me.global_position = p + Vector3.UP
	if dir.length() > 0.01:
		me.rotation.y = atan2(-dir.x, -dir.z)
	me.velocity = Vector3.ZERO


## The point on the ground `along` metres down the motorway from its west end (and back, past its east end).
func _at(along: float) -> Vector3:
	var d := fmod(along, 2.0 * length)
	var back := d > length
	if back:
		d = 2.0 * length - d
	var i := 0
	while i < line.size() - 2 and d > line[i].distance_to(line[i + 1]):
		d -= line[i].distance_to(line[i + 1])
		i += 1
	var a: Vector3 = line[i]
	var b: Vector3 = line[i + 1]
	var t := clampf(d / maxf(0.01, a.distance_to(b)), 0.0, 1.0)
	return main.ground(a.lerp(b, t))


func _motorway() -> PackedVector3Array:
	var out := PackedVector3Array()
	for w in city.ways.list:
		if str(w["name"]) == "east_west":
			for k in w["keys"]:
				var p: Vector3 = city.ways.pos(k)
				out.append(Vector3(p.x, 0.0, p.z))
	if out.size() >= 2 and out[0].x > out[-1].x:
		out.reverse()
	return out


func _ambient() -> Node:
	for n in Hooks.get_children():
		if n.get_script() and str(n.get_script().resource_path).ends_with("ambient.gd"):
			return n
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n.get_script() and str(n.get_script().resource_path).ends_with("scripts/ambient.gd"):
			return n
	return null
