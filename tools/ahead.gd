extends Node
## Development tool: how far ahead of something moving fast the city is built (iteration 135,
## Part 1, check A1, with A2, A3 and A4 as verdicts). Grown from Ada's probe.
##
##   godot --headless --path . -- --host --ahead --map=base:region
##   switches: --ahead=old    rules 2, 3 and 5 of the design turned off (today they are not
##                            built, so it is the same; item 8's code reads `ahead_old`)
##             --secs=N       seconds a run (40)
##             --fps=60|30    only that frame rate (both, 60 first)
##             --only=city    only the runs whose name begins so ("city 130", "country")
##             --ahead-reach=N  judge against a reach of N m while the city builds to its own:
##                            A4's second half and A2 must then FAIL (the proof that they can)
##             --ahead-fault=far  the city ignores its reach (builds to the view) and builds its
##                            far squares first (a made fault: A4's second half must FAIL)
##             --ahead-fault=wake|nowake  the city's air height put at 100 km or at 5 m (made
##                            faults: A5's first or second verdict must FAIL)
##             --ahead-fault=supply  the city's feed held at STREAM.feed, as before item 42 (a made
##                            fault: A9 must FAIL, and at 30 frames a second A2's old misses come back)
##             --ahead-a8     only A8: the budget forced to 0.5 ms a frame, then given back
##             --ahead-file   also times every square's kept file as the runs read it: the disk, the
##                            checksum, the unpacking and the stamp apart (item 537). Run it with
##                            --bake-dir=<name>, twice: the first run fills that cache, the second reads it
##             --ahead-stamp  only ST1 to ST13: the files a square's stamp needs, hashed on another
##                            thread (item 537; the note over _stamp says what each asks and its faults)
##             --ahead-a5     only A5: high in the air wakes nothing, low down wakes
##
## An extra anchor of the city is moved in a straight line at 31, 50, 60, 95 and 130 m/s,
## through the middle of the city (from (-3300, -550) east) and over open country (from
## (4500, 6050) east), with traffic, police and people off. "ahead" is the distance from the
## mover along its heading to the first square with no shell, looked for every 25 m.
## For each run (A1): squares built a second, ms of block work a square (by piece) and a
## frame, the slowest frame of block work, ahead on average over the second half and at its
## least, the most waiting. Then the verdicts:
##   A2 ahead: never under 3 s of travel, and on average over the second half 0.9 of
##      reach + lead or more (reach and lead from the city when it has them: item 8;
##      otherwise the view distance and 0, which is what the loader does today).
##   A3 underneath: the square under the mover built, and a ray down finds ground, every frame.
##   A4 a clean edge: no half-built square dropped, and no square built beyond the reach (and
##      the 50 m a half-built square is finished in) in a frame where one inside three quarters
##      of it is still missing; both measured from the disc's centre, `lead` ahead.
##   A5 nothing woken from the air: the mover 200 m above the ground at 130 m/s wakes no block;
##      20 m above it at 20 m/s it does (so it can fail both ways). First an extra anchor (the
##      city takes one more than 80 m above the ground as in the air), then the player at the
##      controls of a real jet (130 m/s) and a real helicopter (60 m/s), 200 m up and 20 m up.
##   A4's half-built squares: --ahead-fault=starve puts back the order before Iteration 158 (a
##      square begun is not finished first) and the drops must come back.
##   A7 the cost: the slowest frame of block work in a run is 12 ms or under. Each frame over it
##      is printed (OVER, up to 12 a run) with its pieces; --ahead-fault=ceiling puts back the
##      ceiling as Iteration 149 left it (a piece judged by its average alone, waking unjudged).
##      A7 street (item 39): no frame's share of a square's ways is over 12 ms (the circle's square
##      was 300 ms in one); --ahead-fault=street builds them in one piece again and must fail.
##   A8 the reach corrects itself: with the budget forced to 0.5 ms a frame the reach falls to
##      the least (350 m) while A3 holds; with the budget back it returns within 30 s.
##   A9 the feed is measured (item 42): at the end of a run the city's feed is its own measured
##      supply (squares built a second while squares waited, over the last few seconds, at the
##      frame rate it really got), times STREAM.supply_share, not the shipped STREAM.feed; and the
##      reach for the run's speed is the one that feed gives. Every line says the measured figure.
## Ends AHEAD: PASS (n verdicts) or AHEAD: FAIL (n): <which>. Also prints FEED: two thirds of
## the most squares a second the loader gave at each frame rate, and the reach that gives.

const SPEEDS := [31.0, 50.0, 60.0, 95.0, 130.0]
const LINES := [
	["city", Vector3(-3300.0, 0.0, -550.0), Vector3(1.0, 0.0, 0.0)],
	["country", Vector3(4500.0, 0.0, 6050.0), Vector3(1.0, 0.0, 0.0)],
]
const Baked := preload("res://core/baked.gd")
const Middle := preload("res://core/middle.gd")
const LEAST_REACH := 350.0          # the design's floor on the reach (for the radii printed with FEED)

var main: Node
var city: Node
var old := false
var secs := 40.0
var only := ""
var rates: Array = [60, 30]
var said := 0
var failed: Array = []
var best_rate := {}                 # fps -> the most squares a second seen
var forced_reach := 0.0            # --ahead-reach=N: the verdicts judge against this reach, not the city's (to show A2 and A4 can fail)
var fault_far := false              # --ahead-fault=far
var fault_supply := false           # --ahead-fault=supply
var fault_starve := false           # --ahead-fault=starve: a square begun is not finished first (A4's drops must come back)
var fault_ceiling := false          # --ahead-fault=ceiling: the frame's ceiling as Iteration 149 left it (A7 must fail)
var stamp_only := ""                # --stamp-only=ST2: one part of --ahead-stamp ("" all; ST6 is always last)
var fault_hole := false             # --stamp-hole: a square waits for ever for its stamp's files (ST3 must fail)
var fault_street := false           # --ahead-fault=street: a square's ways built in one piece, as before item 39 (A7 street must fail)
var fault_air := 0.0                # --ahead-fault=wake|nowake: the city's air height put wrong
var mode := ""                      # "a8", "a5" or "" (the measure and A2 to A4, A7)
var altitude := 0.0                 # the mover's height above the ground in a run (A5)
var stream_set := {}                # --stream-<key>=N: the city's STREAM numbers changed for this run
var file_log = null                 # --ahead-file: Baked.parts_log, every file read
var held := Vector3.ZERO            # where the player is held, away from both lines


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a == "--ahead=old":
			old = true
		elif a.begins_with("--secs="):
			secs = float(a.substr(7))
		elif a.begins_with("--only="):
			only = a.substr(7)
		elif a.begins_with("--fps="):
			rates = [int(a.substr(6))]
		elif a.begins_with("--ahead-reach="):
			forced_reach = float(a.substr(14))
		elif a == "--ahead-fault=far":
			fault_far = true
		elif a == "--ahead-fault=supply":
			fault_supply = true
		elif a == "--ahead-fault=starve":
			fault_starve = true
		elif a == "--ahead-fault=ceiling":
			fault_ceiling = true
		elif a == "--ahead-fault=street":
			fault_street = true
		elif a == "--ahead-fault=wake":
			fault_air = 100000.0             # nothing counts as in the air: A5 high must FAIL
		elif a == "--ahead-fault=nowake":
			fault_air = 5.0                  # everything over 5 m counts as in the air: A5 low must FAIL
		elif a.begins_with("--stream-"):         # --stream-ceiling_peak=0.5: one of the city's STREAM numbers, for this run
			stream_set[a.substr(9).get_slice("=", 0)] = float(a.get_slice("=", 1))
		elif a == "--ahead-a8":
			mode = "a8"
		elif a == "--ahead-a5":
			mode = "a5"
		elif a == "--ahead-stamp":
			mode = "stamp"
		elif a.begins_with("--stamp-only="):
			stamp_only = a.substr(13)
		elif a == "--stamp-hole":
			fault_hole = true
		elif a == "--ahead-file":
			Baked.parts_log = []
			file_log = []
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	if file_log != null:
		file_log = Baked.parts_log       # (what was read before the runs is counted too: the first squares)
		city.square_file_log = []
	if "ahead_old" in city:
		city.set("ahead_old", old)
	if fault_far:
		city.set("fault_far_first", true)
	for key in stream_set:
		city.stream[key] = stream_set[key]
	if fault_hole:
		city.stamp_near_waits = true
		city.stream["stamp_wait_secs"] = 100000.0
	if fault_starve:
		city.set("fault_starve", true)
	if fault_supply:
		city.set("fault_supply", true)
	if fault_ceiling:
		city.set("fault_ceiling", true)
	if fault_street:
		city.set("fault_street_whole", true)
	if fault_air > 0.0:
		city.stream["air_height"] = fault_air
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	# The player keeps a disc of his own, and the spawn is on the city line: he is taken to
	# the corner of the map farthest from both lines and held there, so the mover's squares
	# are the mover's alone.
	var me: Node3D = main.local_player()
	var best := Vector3.ZERO
	var best_d := -1.0
	for cx in [city.lo.x + 3, city.hi.x - 3]:
		for cz in [city.lo.y + 3, city.hi.y - 3]:
			var p := Vector3(cx * city.cell_size, 0.0, cz * city.cell_size)
			var d := INF
			for line: Array in LINES:
				var a: Vector3 = line[1]
				var b: Vector3 = a + (line[2] as Vector3) * SPEEDS.max() * secs
				d = minf(d, Geometry3D.get_closest_point_to_segment(p, a, b).distance_to(p))
			if d > best_d:
				best_d = d
				best = p
	me.set_physics_process(false)
	best.y = city.height(best.x, best.z) + 1.0
	me.global_position = best
	held = best
	city.refresh(true)
	await get_tree().create_timer(2.0).timeout
	print("AHEAD the player held at (%.0f, %.0f), %.0f m from the nearest line" % [best.x, best.z, best_d])
	print("AHEAD view %.0f m (taken down beyond %.0f), square %.0f m, budget %d usec a frame (%d in a hurry), map %s, rules %s, %.0f s a run, physics %d a second" % [
		city.shell_within, city.shell_beyond, city.cell_size, city.WORK_BUDGET_USEC, city.HURRY_BUDGET_USEC,
		str(city.map.get("name", "?")), "old" if old else "as built", secs, Engine.physics_ticks_per_second])
	if mode == "a8":
		await _a8()
		rates = []
	elif mode == "a5":
		await _a5()
		rates = []
	elif mode == "stamp":
		await _stamp()
		rates = []
	# In a window vsync would pace the frames by the screen, not by --fps (Windows 72: the PC's
	# screen runs at 30 Hz, so its "60" half drew 30): off while the runs set the rate.
	var vsync := DisplayServer.window_get_vsync_mode()
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		print("AHEAD in a window: vsync off for the runs (the screen %.0f Hz)" % DisplayServer.screen_get_refresh_rate())
	for fps: int in rates:
		Engine.max_fps = fps
		for line: Array in LINES:
			for v: float in SPEEDS:
				var name := "%s %d @%d" % [line[0], int(v), fps]
				if only != "" and not name.begins_with(only):
					continue
				await _one(name, line[1], line[2], v, fps)
	Engine.max_fps = 0
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(vsync)
	for fps in best_rate:
		var feed: float = float(best_rate[fps]) * 2.0 / 3.0
		var radii := ""
		for v: float in SPEEDS:
			radii += " %d m/s %.0f m," % [int(v), clampf(feed * 10000.0 / (2.0 * v), LEAST_REACH, city.shell_within)]
		print("AHEAD FEED at %d frames a second: %.1f squares a second (two thirds of the most, %.1f); reach =%s" % [fps, feed, best_rate[fps], radii])
	if file_log != null:
		_say_files()
	if said == 0:
		failed.append("nothing was judged")       # (a part that broke off, or a part or run nobody has: unknown is no pass)
	print("AHEAD: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL (%d of %d): %s" % [failed.size(), said, "; ".join(failed)]))
	get_tree().quit()


## --ahead-stamp (item 537): the files a square's stamp needs are hashed on another thread and the
## square waits for them. Every part starts as the first run after an update does: no stamp known.
##   ST1 a square's stamp is the same whichever way its files were hashed: there and then on the main
##       thread (the plain way, twice: the control), a slice at a time by the idle bake (Baked.warm),
##       and on the other thread for the loader. --stamp-fault=dash must FAIL it (before item 537 the
##       idle bake's way gave 60 scene squares of 60 another stamp, and their good files were stale).
##   ST2 driving into squares nobody has stamped: the most one square's stamp takes of a frame is under
##       12 ms. --stamp-fault=main (hashed on the main thread, as before) must FAIL it.
##   ST3 the other thread held back 2 s a file, ST4 its answers thrown away: the square underneath is
##       always there with its ground, and once the mover stops no square is missing.
##   ST5 left behind while squares wait for their files, then come back to: none missing.
##   ST7 arrives far off as a respawn does, the thread still held back: ground under it within 120 steps.
##   ST8 a player standing still, the idle bake at each of its three stages (core/bake_ahead.gd): it gets
##       on, passes no square over, and no file is hashed on the main thread; and once with the other
##       thread's answers thrown away: it still gets on (its files hashed a slice a frame). With
##       --stamp-only=ST8, --stamp-fault=main and --bake-fault=skip must FAIL it.
##   ST9 the idle bake with a piece longer than a frame's ceiling, on the commonest kind of square it has yet
##       to do: it still gets on. One slow reading of 15 ms (on the rings, and among the dear squares): held a
##       second, never let through while the player walks, then done and measured afresh. One of 50 ms: a few
##       squares passed over, then the same. A piece that takes 35 ms every time: done once, and its squares
##       passed over from then on. With --stamp-only=ST9, --bake-fault=hold (held for good, as before) must FAIL it.
##   ST11 the idle bake on a slow disk: no kept file read, or finished off, on the main thread. With
##       --stamp-only=ST11, --bake-fault=maindisk (both on the main thread, as before) must FAIL it.
##   ST13 driving on a slow disk, and on one far too slow: no kept file read or finished off on the main thread, ground
##       always there. --disk-as-is: one drive with no made fault, over files kept before. With --stamp-only=ST13, --bake-fault=maindisk must FAIL it.
##   ST12 a junction gets the same stamp once it is drawn: --stamp-only=ST12 --stamp-fault=paint must FAIL.
##   ST10 the middle level's tiles (core/middle.gd) round a player, with no stamp known: each is read, its
##       squares' stamps worked out and the tile put in, with no file hashed on the main thread and no
##       frame over 12 ms of it; a tile with another stamp is refused; and with the other thread's answers
##       thrown away they still come in. With --stamp-only=ST10, --stamp-fault=main must FAIL it.
##   ST6 quits with the thread at work: the run must still end with code 0 and no error.
## --stamp-hole: a square whose files are late is never let through, nor one missing beside a player
## (a made fault: ST3 and ST7 must FAIL). --stamp-fault=lost must FAIL ST1's other thread.
func _stamp() -> void:
	var squares: Array = city.cells.keys()
	squares.sort()
	squares = squares.filter(func(k): return (city.cells[k]["block"] as Dictionary).has("scene"))
	var step := maxi(1, squares.size() / 60)
	var some: Array = []
	for i in range(0, squares.size(), step):
		some.append(squares[i])
	var given := str(Baked.fault_hash)                # (the run's own made fault, if any: --stamp-fault)
	var ways := {"plain": {}, "again": {}, "idle bake": {}, "other thread": {}}
	var here := 0                                     # (the other thread's way: files hashed on the main thread all the same, and there)
	var there := 0
	for way: String in (ways if stamp_only in ["", "ST1"] else {}):
		_fresh_start()
		for k: Vector2i in some:
			match way:
				"plain", "again":
					ways[way][k] = Baked.stamp_of(city, k)
				"idle bake":
					while not Baked.warm(city, k, 6000):
						pass
					ways[way][k] = Baked.expected(city, k)
				"other thread":
					var main_was := int(Baked.hash_stats()[0])
					var off_was := int(Baked.hash_off_stats()[0])
					var files: Array = Baked.stamp_ask(city, k)
					var until := Time.get_ticks_msec() + 20000
					while not Baked.hash_ready(files) and Time.get_ticks_msec() < until:
						Baked.hash_pump()
						OS.delay_usec(200)
					ways[way][k] = Baked.expected(city, k)
					here += int(Baked.hash_stats()[0]) - main_was
					there += int(Baked.hash_off_stats()[0]) - off_was
	for way: String in (["again", "idle bake", "other thread"] if stamp_only in ["", "ST1"] else []):
		var other: Array = some.filter(func(k): return ways[way][k] != ways["plain"][k])
		_verdict("ST1 stamps, %s" % way, other.is_empty() and some.size() >= 50 and (way != "other thread" or (here == 0 and there > 0)),
			"%d of %d scene squares get another stamp than the plain way%s" % [other.size(), some.size(), "" if way != "other thread" else "; %d files hashed on the other thread, %d on the main one" % [there, here]])
	if stamp_only in ["", "ST12"]:
		_stamp_paint()
	city.stream["keep_mb"] = 0.0             # (a square come back to is built again, not taken from memory)
	city.stream["idle_speed"] = -1.0         # (the idle bake held still: it hashes and builds squares of its own once the mover stops)
	Engine.max_fps = 60
	if stamp_only in ["", "ST2"]:
		await _stamp_drive("", "", 18.0)         # (once unjudged, so that the squares have kept files to be read)
		await _stamp_drive("ST2 no stall", given, 18.0)
	if stamp_only in ["", "ST13"]:
		if "--disk-as-is" in OS.get_cmdline_user_args():      # (to measure this machine's own disk: the files kept by a run before, their pages put out of memory, and one drive)
			await _disk_drive("ST13 driving, the disk as it is", 0)
		else:
			await _stamp_drive("", "", 18.0)         # (once unjudged, for the kept files)
			await _disk_drive("ST13 driving, a slow disk", SLOW_MS)
			if not Baked.fault_main_disk:        # (the old way waits for each of its 70 files: seven minutes)
				await _disk_drive("ST13 driving, a disk far too slow", 6000)
	if stamp_only in ["", "ST3"]:
		await _stamp_drive("ST3 late", "late" if given == "" else given, 14.0)
	if stamp_only in ["", "ST4"]:
		await _stamp_drive("ST4 lost", "lost" if given == "" else given, 14.0)
	if stamp_only in ["", "ST5"]:
		await _stamp_left(given)
	if stamp_only in ["", "ST7"]:
		await _stamp_arrive(given)
	if stamp_only in ["", "ST8"]:
		for stage: String in ["dear", "stamps", "idle"]:
			await _stamp_idle(stage, given)
		if given == "":
			await _stamp_idle("stamps", "lost")
	if stamp_only in ["", "ST10"] and not Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--bake-dir=")):
		_verdict("ST10 middle tiles", false, "it throws tiles away: give it a --bake-dir of its own")
	elif stamp_only in ["", "ST10"]:
		await _stamp_middle(given)
		if given == "":
			await _stamp_middle("lost")
	# (After ST10: it throws away the kept files the tiles are made from.)
	if stamp_only in ["", "ST9"]:
		if not Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--bake-dir=")):
			_verdict("ST9 a slow reading", false, "it throws kept files away: give it a --bake-dir of its own")
		else:
			await _idle_slow("idle", 15.0)
			await _idle_slow("idle", 50.0)
			await _idle_slow("dear", 15.0)
			await _idle_slow("idle", 35.0, true)
	if stamp_only in ["", "ST11"]:
		if not Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--bake-dir=")):
			_verdict("ST11 a slow disk", false, "it spoils kept files: give it a --bake-dir of its own")
		else:
			await _idle_disk("idle")
			await _idle_disk("dear")
	# ST6: quit with the task at work (the runner reads the exit code).
	_fresh_start()
	Baked.fault_hash = "late"
	Baked.stamp_ask(city, some[0])
	Baked.hash_pump()
	_verdict("ST6 quit", not Baked.hash_idle(), "quitting with the other thread at work" if not Baked.hash_idle() else "nothing was out: not tried")


## No stamp known and no index trusted, as on the first start after an update.
func _fresh_start() -> void:
	Baked.forget()
	Baked._index = Baked.new()
	Baked.world_part(city)


const STAMP_FROM := Vector3(5600.0, 0.0, 5700.0)       # east through the walled fields and Stanehollow: the squares whose stamps took 200 to 551 ms


const STAMP_LEFT := Vector2i(-3, -8)                    # ST7: from the offices in the city...
const STAMP_TO := Vector2i(74, 54)                      # ...to the quarry's gate, never visited, its files not hashed (not the other way: the city is kept in memory from the start of play)


## The mover brought to `at` with nothing built round it, and its disc begun.
func _stamp_place(at: Vector3) -> void:
	city.extra_anchors.clear()
	city.refresh(false, false)
	for n in 60:
		await get_tree().physics_frame


## The squares within `r` of the mover that are not built.
func _missing(at: Vector3, r: float) -> int:
	var out := 0
	var mid: Vector2i = city.cell_of(at)
	var n := int(ceil(r / city.cell_size)) + 1
	for j in range(mid.y - n, mid.y + n + 1):
		for i in range(mid.x - n, mid.x + n + 1):
			var k := Vector2i(i, j)
			if city.in_map(k) and not city.is_loaded(k) and city._distance_to_cell(k, [at]) <= r:
				out += 1
	return out


## Up to `most` seconds stopped at `at`: how long until nothing within 600 m is missing (-1: never).
func _settled(at: Vector3, most: float) -> float:
	var t := 0.0
	while t < most:
		if _missing(at, 600.0) == 0 and city._stamp_out.is_empty():
			return t
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	return -1.0


func _stamp_drive(name: String, fault: String, secs_on: float) -> void:
	await _stamp_place(STAMP_FROM)
	_fresh_start()
	Baked.fault_hash = fault
	city._stamp_out.clear()
	var asks0 := int(city.stats.get("stamp_asks", 0))
	var late0 := int(city.stats.get("stamp_late", 0))
	var lost0 := int(Baked.hash_off_stats()[2])
	var at := _place(STAMP_FROM)
	city.extra_anchors.append(at)
	city.refresh(false, true)                # (what is under it at once, as a player who arrives)
	city.square_file_log = []
	city.stats.erase("heights_piece_most_us")
	city.stats.erase("heights_piece_most")
	city.stats.erase("stamp_ask_most")
	city.stats.erase("stamp_ask_most_at")
	var main0 := int(Baked.hash_stats()[0])
	var under := 0
	var hollow := 0
	var gone := 0.0
	var yard: Array = []             # the same small sum, timed every step: a step the machine held up shows here too, whatever the game was at
	while gone < secs_on:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		gone += dt
		at = _place(at + Vector3(60.0 * dt, 0.0, 0.0))
		city.extra_anchors[0] = at
		if not city.is_loaded(city.cell_of(at)):
			under += 1
		elif not _solid_under(at):
			hollow += 1
		var a := Time.get_ticks_usec()
		var sum := 0
		for i in 20000:
			sum += i ^ sum
		yard.append((Time.get_ticks_usec() - a) / 1000.0)
	var settled: float = await _settled(at, 45.0)
	var asks := int(city.stats.get("stamp_asks", 0)) - asks0
	var late := int(city.stats.get("stamp_late", 0)) - late0
	var lost := int(Baked.hash_off_stats()[2]) - lost0
	if name == "":
		print("AHEAD ST2 the squares kept first: %d waited for their files, settled in %.1f s" % [asks, settled])
		return
	var most := float(city.stats.get("stamp_ask_most", 0.0))      # (what a stamp takes of a frame: its files listed, or the stamp itself)
	for e: Array in city.square_file_log:
		most = maxf(most, float(e[2]))
	var on_main := int(Baked.hash_stats()[0]) - main0             # (files hashed on the main thread: none, however fast the disk)
	var said_so := "%d squares waited for their files, the wait given up %d times, %d files not given back, %d hashed on the main thread; the most one square's stamp took of a frame %.1f ms (listing its files: %s) over %d squares read; the heights piece's slowest %s; nothing underneath in %d steps, no ground in %d; %s" % [
		asks, late, lost, on_main, most, str(city.stats.get("stamp_ask_most_at", "none")), city.square_file_log.size(), str(city.stats.get("heights_piece_most", "unknown")), under, hollow,
		"all within 600 m built %.1f s after it stopped" % settled if settled >= 0.0 else "%d squares within 600 m STILL MISSING 45 s after it stopped" % _missing(at, 600.0)]
	var whole := under == 0 and hollow == 0 and settled >= 0.0
	if name.begins_with("ST2"):
		yard.sort()
		print("AHEAD ST2 the machine: the same sum every step took %.1f ms in the middle and %.1f ms at most, over 12 ms in %d of %d steps (it decides nothing)" % [yard[yard.size() / 2], yard[-1], yard.filter(func(x): return x > 12.0).size(), yard.size()])
		_verdict(name, whole and most < 12.0 and on_main == 0 and city.square_file_log.size() >= 20 and (asks > 0 or fault == "main"), said_so)
	elif fault == "late":
		_verdict(name, whole, said_so)
		_verdict("ST3 waits given up", asks > 0 and late > 0, "%d squares waited, %d waits given up (none: the thread was not held back, and this shows nothing)" % [asks, late])
	elif fault == "lost":
		_verdict(name, whole, said_so)
		_verdict("ST4 answers thrown away", asks > 0 and lost > 0, "%d squares waited, %d files not given back" % [asks, lost])
	else:
		_verdict(name, whole, said_so)
	city.square_file_log = null


## ST5: gone while squares wait for their files (each is dropped half begun), then back.
func _stamp_left(given: String) -> void:
	await _stamp_place(STAMP_FROM)
	_fresh_start()
	Baked.fault_hash = "late" if given == "" else given
	var there := _place(STAMP_FROM + Vector3(1100.0, 0.0, 0.0))
	city.extra_anchors.append(there)
	var waiting := 0
	for n in 120:
		await get_tree().physics_frame
		waiting = maxi(waiting, city._stamp_out.size())
		if waiting >= int(city.stream["heights_jobs"]):
			break
	var drops0 := int(city.stats.get("dropped_builds", 0))
	city.extra_anchors.clear()
	city.refresh(false, false)
	for n in 60:
		await get_tree().physics_frame
	var left: int = city._stamp_out.size()
	var drops := int(city.stats.get("dropped_builds", 0)) - drops0
	city.extra_anchors.append(there)
	var settled: float = await _settled(there, 45.0)
	_verdict("ST5 left and come back to", waiting > 0 and drops > 0 and left == 0 and settled >= 0.0,
		"%d squares waiting when it left, %d dropped half built, %d still down as waiting after; %s" % [waiting, drops, left,
			"back, all within 600 m built in %.1f s" % settled if settled >= 0.0 else "back, %d squares within 600 m STILL MISSING after 45 s" % _missing(there, 600.0)])


## ST7: put down a long way off, as a respawn or a teleport is (its squares queued, not built at once),
## while the other thread is held back on the files of the place left. player.gd holds a player for
## their ground 120 steps at most, then lets go: it must be there before that.
func _stamp_arrive(given: String) -> void:
	await _stamp_place(STAMP_FROM)
	_fresh_start()
	Baked.fault_hash = "late" if given == "" else given
	var from := _place(city.origin(STAMP_LEFT))
	city.extra_anchors.append(from)
	for n in 600:
		await get_tree().physics_frame
		if city._stamp_out.size() >= int(city.stream["heights_jobs"]):
			break
	var waiting: int = city._stamp_out.size()
	var there := _place(city.origin(STAMP_TO))
	var was_there := city.is_loaded(city.cell_of(there)) as bool
	var main0 := int(Baked.hash_stats()[0])
	city.extra_anchors[0] = there
	city.refresh(false, false)
	var steps := 0
	while steps < 1200 and not (city.is_loaded(city.cell_of(there)) and _solid_under(there)):
		await get_tree().physics_frame
		steps += 1
	var hashed := int(Baked.hash_stats()[0]) - main0
	_verdict("ST7 arriving", steps < 120 and waiting > 0 and hashed > 0 and not was_there,
		"%d squares waiting where it left; the ground under it there after %d steps (a player is held 120), %d files hashed on the main thread for it%s" % [waiting, steps, hashed, "; it was built already: shows nothing" if was_there else ""])


## ST8: the idle bake at `stage`, nobody moving, for up to 12 s, every stamp to be worked out afresh.
func _stamp_idle(stage: String, given: String) -> void:
	var bake: Node = city.bake_ahead
	await _stamp_place(STAMP_FROM)
	var me: Node3D = main.local_player()               # (it bakes round the player: brought from the map's corner to the city)
	var there := _place(city.origin(STAMP_LEFT))
	if me.global_position.distance_to(there) > 50.0:
		held = there
		me.global_position = there
		city.refresh(false, true)
	var settled: float = await _settled(there, 45.0)
	for n in 1800:                                     # (and the loader done: a square of its own half built would have its stamp forgotten under it)
		if city._to_build.all(func(k): return city.is_loaded(k)):
			break
		await get_tree().physics_frame
	var quiet: bool = city._to_build.all(func(k): return city.is_loaded(k))
	_fresh_start()
	Baked.fault_hash = given
	bake.stage = stage
	bake.at = 0
	bake.done.clear()
	bake.passed.clear()
	bake._ring_at = Vector2i.MAX
	bake.stats["idle_most"] = 0.0
	city.stream["idle_speed"] = 6.0
	var main0 := int(Baked.hash_stats()[0])
	var ms0 := float(Baked.hash_stats()[1])
	var off0 := int(Baked.hash_off_stats()[0])
	var pieces0 := int(bake.stats["idle_pieces"])
	var most := 0.0                                   # (the most hashing in one frame of the main thread, ms)
	var late := 0                                     # (the pieces that got something done, with 3 s to go)
	for n in 720:
		if n == 540:
			late = int(bake.stats.get("idle_done", 0))
		var was := float(Baked.hash_stats()[1])
		await get_tree().physics_frame
		most = maxf(most, float(Baked.hash_stats()[1]) - was)
	var stamped: int = Baked._seen.size()
	var over := _passed_over(bake, stage)
	var on: bool = int(bake.stats.get("idle_done", 0)) > late or stage == "idle" and bake._ring > bake._rings()     # (still getting on at the end, or all of it done)
	city.stream["idle_speed"] = -1.0
	if bake.mine != Vector2i.MAX and city.cell_at(bake.mine).has("building"):
		city._drop_build(bake.mine)
	bake.mine = Vector2i.MAX
	var on_main := int(Baked.hash_stats()[0]) - main0
	var off := int(Baked.hash_off_stats()[0]) - off0
	var lost := given == "lost"
	_verdict("ST8 idle, %s%s" % [stage, ", answers lost" if lost else ""], settled >= 0.0 and quiet and on and over == 0 and stamped >= 10 and ((on_main > 0 and most < 12.0) if lost else (on_main == 0 and off > 0)),
		"%d squares passed over, %s at the end; %d stamps worked out in 12 s over %d pieces; %d files hashed on the main thread (%.1f ms in all, %.1f ms the most in a frame), %d on the other; the longest piece %.1f ms, %s%s" % [
			over, "getting on" if on else "STUCK", stamped, int(bake.stats["idle_pieces"]) - pieces0, on_main, float(Baked.hash_stats()[1]) - ms0, most, off, float(bake.stats["idle_most"]), str(bake.stats["idle_most_at"]), "" if quiet and settled >= 0.0 else "; the loader was not done before it began: unknown"])


## ST9: every kept file of the rings and the dear squares thrown away, so that the bake builds them, and the piece "street" of
## the commonest kind of square among them said to have taken `ms`: once (`real` false), or every time it is done (`real`).
## In the 15 ms ring case the player walks for the first 3 s of the hold.
func _idle_slow(stage: String, ms: float, real: bool = false) -> void:
	var bake: Node = city.bake_ahead
	await _stamp_place(STAMP_FROM)
	var me: Node3D = main.local_player()
	var there := _place(city.origin(STAMP_LEFT))
	if me.global_position.distance_to(there) > 50.0:
		held = there
		me.global_position = there
		city.refresh(false, true)
	var settled: float = await _settled(there, 45.0)
	for n in 1800:
		if city._to_build.all(func(k): return city.is_loaded(k)):
			break
		await get_tree().physics_frame
	var quiet: bool = city._to_build.all(func(k): return city.is_loaded(k))
	_fresh_start()
	Baked.fault_hash = ""
	var kinds: Dictionary = {}
	var near: Dictionary = {}
	for r in range(0, bake._rings() + 1):
		for i in maxi(1, 8 * r):
			near[bake._ring_square(city.cell_of(there), r, i)] = true
	for k: Vector2i in near.keys() + bake.dear:
		_throw_away(k)
	for k: Vector2i in near if stage == "idle" else bake.dear:
		if near.has(k) and bake.kept_set.has(k) and not city.is_loaded(k) and not bake._wanted(k):
			var of: String = city._est_key("street", k)
			kinds[of] = int(kinds.get(of, 0)) + 1
	var key := ""
	for of: String in kinds:
		if key == "" or int(kinds[of]) > int(kinds[key]):
			key = of
	bake.stage = stage
	bake.at = 0
	for d: Dictionary in [bake.done, bake.passed, bake._again, bake._only, bake._faded, bake._tried]:
		d.clear()
	bake._ring_at = Vector2i.MAX
	for e in ["let_through", "passed_over", "idle_dropped"]:
		bake.stats[e] = 0
	city.stream["idle_speed"] = 6.0
	var e: Array = [ms, ms]                           # (the slowest, e[1], changes only when the piece is measured)
	city._est[key] = e
	var walks := stage == "idle" and ms < 20.0
	var walked := 0.0
	var before := 0
	var moving := 0                                   # (let through while the player walked)
	var hit := Vector2i.MAX                           # (the first square of that kind held for it)
	var baked_at := 0
	var began := 0
	var hold := -1                                    # (how long it was held, ms)
	var times := 0                                    # (how often a piece of that kind was then done)
	var last := ms
	for n in 1500:
		await get_tree().physics_frame
		if float(e[1]) != ms:
			times += 1
			e[1] = ms
			if real:
				e[0] = last * 0.8 + ms * 0.2
		last = float(e[0])
		if hit == Vector2i.MAX and bake._held_at != Vector2i.MAX and city._next_kind(bake._held_at) == key:
			hit = bake._held_at
			began = Time.get_ticks_msec()
			before = int(bake.stats["let_through"]) + int(bake.stats["passed_over"])
			baked_at = int(bake.stats["idle_baked"]) + int(bake.stats["dear_baked"])
		if hit != Vector2i.MAX and walks and walked < 3.0:
			walked += get_physics_process_delta_time()
			me.global_position = there + Vector3(3.0 * minf(walked, 3.0 - walked), 0.0, 0.0)      # (out and back at a walk)
			moving = int(bake.stats["let_through"]) + int(bake.stats["passed_over"]) - before
			began = Time.get_ticks_msec()
		elif hit != Vector2i.MAX and hold < 0 and bake._held_at != hit:
			hold = Time.get_ticks_msec() - began
	me.global_position = there
	city.stream["idle_speed"] = -1.0
	if bake.mine != Vector2i.MAX and city.cell_at(bake.mine).has("building"):
		city._drop_build(bake.mine)
	bake.mine = Vector2i.MAX
	var after := int(bake.stats["idle_baked"]) + int(bake.stats["dear_baked"]) - baked_at
	var through := int(bake.stats["let_through"])
	var over := int(bake.stats["passed_over"])
	city._est.erase(key)
	var ok := settled >= 0.0 and quiet and hit != Vector2i.MAX and after >= 3 and through > 0 and moving == 0 and hold > float(city.stream["idle_hold_secs"]) * 900.0 and times > 0
	if real:
		ok = ok and times == 1 and over >= 3
	elif ms > float(city.stream["idle_most_ms"]):
		ok = ok and over > 0
	_verdict("ST9 %s, %s of %d ms" % [stage, "a piece always" if real else "one slow reading", int(ms)], ok,
		"street of %s (%d squares of that kind): %s held %d ms standing still%s, %d squares baked after it in 25 s; that kind done %d times; %d pieces let through after a hold, %d squares passed over, %d let go half built%s" % [
			key, int(kinds.get(key, 0)), hit, hold, " (%d let through or passed over while the player walked)" % moving if walks else "", after, times, through, over, int(bake.stats["idle_dropped"]), "" if quiet and settled >= 0.0 else "; the loader was not done before it began: unknown"])


## ST13: the drive of ST2 with every kept file `slow` ms longer to read or finish off: not once does a frame wait for one,
## there is always ground under the car, and where the files come too late the squares are built from the map.
func _disk_drive(name: String, slow: int) -> void:
	await _stamp_place(STAMP_FROM)
	_fresh_start()
	Baked.fault_hash = ""
	var at := _place(STAMP_FROM)
	city.extra_anchors.append(at)
	city.refresh(false, true)
	var began: float = await _settled(at, 45.0)
	var main0 := int(Baked.disk_main[0])
	var ms0 := float(Baked.disk_main[1])
	Baked.disk_main[2] = 0.0
	var late0 := int(city.stats.get("file_late", 0))
	var stamps0 := int(Baked.hash_stats()[0])
	var reads0 := Baked.reads
	city.stats["pieces"] = {}
	var used0 := int(city.bake_stats.get("heights", 0))
	Baked.fault_slow_ms = slow
	var under := 0
	var hollow := 0
	var gone := 0.0
	var longest := 0.0
	var longest_in := ""
	var steps: Array = []
	var last := Time.get_ticks_usec()
	while gone < 18.0:
		await get_tree().physics_frame
		var step := (Time.get_ticks_usec() - last) / 1000.0
		steps.append(step)
		if step > longest:
			longest = step
			longest_in = ", ".join(city.frame_log) if city.frame_logged >= Engine.get_process_frames() - 1 else "no block work"
		last = Time.get_ticks_usec()
		var dt := get_physics_process_delta_time()
		gone += dt
		at = _place(at + Vector3(60.0 * dt, 0.0, 0.0))
		city.extra_anchors[0] = at
		if not city.is_loaded(city.cell_of(at)):
			under += 1
		elif not _solid_under(at):
			hollow += 1
	var settled: float = await _settled(at, 45.0)
	Baked.fault_slow_ms = 0
	var on_main := int(Baked.disk_main[0]) - main0
	var late := int(city.stats.get("file_late", 0)) - late0
	var used := int(city.bake_stats.get("heights", 0)) - used0
	var hashed := int(Baked.hash_stats()[0]) - stamps0
	var tried := used >= 20 if slow < 5000 else late > 0
	var h: Array = (city.stats.get("pieces", {}) as Dictionary).get("heights", [0, 0.0, 0.0, ""])
	print("AHEAD ST13 what a square's beginning took of the main thread (its files asked for, its stamp, its file): %d pieces, %.1f ms in all, %.1f ms the longest (%s)" % [int(h[0]), float(h[1]), float(h[2]), str(h[3])])
	_verdict(name, began >= 0.0 and settled >= 0.0 and under == 0 and hollow == 0 and on_main == 0 and hashed == 0 and tried,
		"%d kept files read, %d squares put back from theirs, %d waits for one given up; %d read or finished off on the main thread (%.0f ms in all, %.0f ms the longest) with the disk %d ms slower a file; the longest step %.0f ms (%s), %d over 25 ms; nothing underneath in %d steps, no ground in %d; %s%s" % [
			Baked.reads - reads0, used, late, on_main, float(Baked.disk_main[1]) - ms0, float(Baked.disk_main[2]), slow, longest, longest_in, steps.filter(func(x): return x > 25.0).size(), under, hollow,
			"all within 600 m built %.1f s after it stopped" % settled if settled >= 0.0 else "%d squares STILL MISSING 45 s after it stopped" % _missing(at, 600.0),
			"" if hashed == 0 else "; %d files hashed on the main thread" % hashed])


## ST12: a junction's stamp before it is drawn and after (its paint is then in its record): the same.
func _stamp_paint() -> void:
	var recs: Array = city.ways.junction_records().records.values()
	var painted := 0
	var moved := 0
	for rec: Dictionary in recs:
		var paint = rec.get("paint")
		rec.erase("paint")
		Baked.drop_cache()
		var before := Baked._rec_part(rec, {})
		if rec.get("drawn", false):
			city.ways.junction_paint_of(rec)
		elif paint != null:
			rec["paint"] = paint
		Baked.drop_cache()
		if rec.has("paint"):
			painted += 1
			moved += 1 if Baked._rec_part(rec, {}) != before else 0
	Baked.drop_cache()
	_verdict("ST12 a junction's paint", painted >= 50 and moved == 0, "%d of %d junctions painted; %d get another stamp once they are (none wanted)" % [painted, recs.size(), moved])


## ST11: nobody moving, on a disk made slow (every kept file read or finished off takes SLOW_MS longer), a third of the
## files round the player made stale: the bake finds the good ones good and makes the others again, and not once is a
## kept file read or finished off on the main thread, where the frame would wait for it.
const SLOW_MS := 150
func _idle_disk(stage: String) -> void:
	var bake: Node = city.bake_ahead
	await _stamp_place(STAMP_FROM)
	var me: Node3D = main.local_player()
	var there := _place(city.origin(STAMP_LEFT))
	if me.global_position.distance_to(there) > 50.0:
		held = there
		me.global_position = there
		city.refresh(false, true)
	var settled: float = await _settled(there, 45.0)
	for n in 1800:
		if city._to_build.all(func(k): return city.is_loaded(k)):
			break
		await get_tree().physics_frame
	var quiet: bool = city._to_build.all(func(k): return city.is_loaded(k))
	Baked.fault_hash = ""
	var fresh_of := "idle_fresh" if stage == "idle" else "dear_fresh"
	var baked_of := "idle_baked" if stage == "idle" else "dear_baked"
	var ours := func(k: Vector2i) -> bool: return bake.done.has(k) and not bake._loaders(k) and not bake._wanted(k)
	var pool: Array = []
	var stale: Array = []
	var was := [0, 0, int(bake.stats["dear_refused"])]
	var before: Array = []
	for go in 2:                                       # (first the files made, on the disk as it is; then a third made stale, and the slow disk)
		if go == 1:
			for k: Vector2i in bake.done:
				if ours.call(k) and (stage == "idle" or bake.dear.has(k)):
					pool.append(k)
			for i in range(0, pool.size(), 3):
				var data = Baked.load_file(Baked.path_of(city, pool[i]))
				if data != null:
					data.stamp += "x"
					Baked.save(data, Baked.path_of(city, pool[i]))
					stale.append(pool[i])
			before = Baked.disk_main.duplicate()
			Baked.disk_main[2] = 0.0
			Baked.fault_slow_ms = SLOW_MS
			was[0] = int(bake.stats[fresh_of])
			was[1] = int(bake.stats[baked_of])
		bake.stage = stage
		bake.at = 0
		for d: Dictionary in [bake.done, bake.passed, bake._again, bake._only, bake._faded, bake._tried]:
			d.clear()
		bake._ring_at = Vector2i.MAX
		city.stream["idle_speed"] = 6.0
		for n in 1800:
			await get_tree().physics_frame
			if stage == "dear" and bake.stage != "dear" and bake.saving.is_empty():
				break
			if go == 0 and stage == "idle" and bake.done.keys().filter(ours).size() >= 24:
				break
			if go == 1 and stale.all(func(k): return bake.done.has(k)) and int(bake.stats[fresh_of]) - int(was[0]) >= pool.size() - stale.size():
				break
		city.stream["idle_speed"] = -1.0
		if bake.mine != Vector2i.MAX and city.cell_at(bake.mine).has("building"):
			city._drop_build(bake.mine)
		bake.mine = Vector2i.MAX
		for n in 600:
			if bake.saving.is_empty():
				break
			await get_tree().physics_frame
	Baked.fault_slow_ms = 0
	var on_main: int = int(Baked.disk_main[0]) - int(before[0])
	var ms := float(Baked.disk_main[1]) - float(before[1])
	var longest := float(Baked.disk_main[2])
	var good := stale.filter(func(k): return Baked.head_stamp(Baked.path_of(city, k)) == Baked.expected(city, k)).size()
	var found := int(bake.stats[fresh_of]) - int(was[0])
	var made := int(bake.stats[baked_of]) - int(was[1])
	var refused := int(bake.stats["dear_refused"]) - int(was[2])
	_verdict("ST11 a slow disk, %s" % stage, settled >= 0.0 and quiet and stale.size() >= 2 and good == stale.size() and found >= pool.size() - stale.size() and found > 0 and made >= stale.size() and refused == 0 and on_main == 0,
		"%d kept files round the player, %d made stale; %d found good, %d of the stale made again and good (%d squares made, %d refused); %d read or finished off on the main thread (%.0f ms in all, %.0f ms the longest, %s) with the disk %d ms slower a file%s" % [
			pool.size(), stale.size(), found, good, made, refused, on_main, ms, longest, str(Baked.disk_main[3]) if on_main > 0 else "none", SLOW_MS, "" if quiet and settled >= 0.0 else "; the loader was not done before it began: unknown"])


## Square k's kept file, thrown away unless the loader has the square up.
func _throw_away(k: Vector2i) -> void:
	if not city.is_loaded(k):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(Baked.path_of(city, k)))


## ST10: tiles made from the files of the squares the loader has built and kept, one of them with a stamp
## that is not its own, and the game left to read them in with nothing known.
func _stamp_middle(given: String) -> void:
	var st: Dictionary = city.middle
	var there := _place(city.origin(STAMP_LEFT))
	city.stream["idle_speed"] = -1.0
	held = there
	main.local_player().global_position = there
	city.refresh(false, true)
	var settled: float = await _settled(there, 45.0)
	for n in 1800:                                     # (and the loader done, so that no file is written again under a tile)
		if city._to_build.all(func(k): return city.is_loaded(k)):
			break
		await get_tree().physics_frame
	if not city._to_build.all(func(k): return city.is_loaded(k)):
		settled = -1.0
	if settled < 0.0 or not st.get("on", false):
		_verdict("ST10 middle tiles", false, "not tried: %s" % ("no middle level on this map" if settled >= 0.0 else "the city round the player never settled"))
		return
	st["on"] = false                                   # (no tile read while they are made)
	for n in 600:
		if st["loading"].values().all(func(id): return WorkerThreadPool.is_task_completed(id)):
			break
		await get_tree().physics_frame
	Middle.finish(st)
	st["results"].clear()
	for t: Vector2i in st["tiles"].keys():
		Middle.drop(city, st, t)
	Baked.fault_hash = ""
	_fresh_start()                                     # (the tiles' stamps made from the same records as the ones they are held to)
	var mid: Vector2i = Middle.tile_of(city.cell_of(there))
	var good: Array = []
	var stale := Vector2i.MAX
	for j in range(-1, 2):
		for i in range(-1, 2):
			var t := mid + Vector2i(i, j)
			var tile = Middle.make(city, t)
			if tile == null or tile.squares.size() < 4:
				continue
			if stale == Vector2i.MAX:
				stale = t
				tile.stamp += "x"
			else:
				good.append(t)
			Middle.save(tile, Middle.path_of(city, t))
	for e in ["checked", "checking", "exists"]:
		st[e] = {}
	if st.has("check_most"):
		st["check_most"] = 0.0
	_fresh_start()
	Baked.fault_hash = given
	var main0 := int(Baked.hash_stats()[0])
	var off0 := int(Baked.hash_off_stats()[0])
	var most := 0.0                                   # (the most hashing in one frame of the main thread, ms)
	var took := -1.0
	st["on"] = true
	# A square for a player waiting for its files: nothing is asked for here until it has them.
	var nobody := Vector2i(1 << 20, 1 << 20)
	city._stamp_out[nobody] = true
	for n in 60:
		await get_tree().physics_frame
	var gave_way: bool = given == "main" or Baked.hash_idle() and st["checked"].is_empty() and int(Baked.hash_off_stats()[0]) == off0
	var read_in: int = st["results"].size()
	city._stamp_out.erase(nobody)
	var began := Time.get_ticks_msec()
	for n in 1800:
		var was := float(Baked.hash_stats()[1])
		await get_tree().physics_frame
		most = maxf(most, float(Baked.hash_stats()[1]) - was)
		if st["checked"].has(stale) and good.all(func(t): return st["checked"].has(t)) and good.all(func(t): return st["tiles"].has(t) or not st["checked"][t]):
			took = (Time.get_ticks_msec() - began) / 1000.0
			break
	var on_main := int(Baked.hash_stats()[0]) - main0
	var off := int(Baked.hash_off_stats()[0]) - off0
	var within: Array = good.filter(func(t): return st["tiles"].has(t))
	var refused: bool = st["checked"].get(stale, true) == false and not st["tiles"].has(stale)
	var frame := float(st.get("check_most", -1.0))     # (-1: the code before this does not say)
	Baked.fault_hash = ""
	for t: Vector2i in good + [stale]:
		Middle.drop(city, st, t)
		st["checked"][t] = false
		DirAccess.remove_absolute(ProjectSettings.globalize_path(Middle.path_of(city, t)))
	var lost := given == "lost"
	_verdict("ST10 middle tiles%s" % (", answers lost" if lost else ""), good.size() >= 3 and within.size() == good.size() and refused and took >= 0.0 and gave_way and (read_in > 0 or given == "main") and frame > 0.0 and frame < 12.0 and most < 12.0 and ((on_main > 0) if lost else (on_main == 0 and off > 0)),
		"%d of %d tiles put in, %s; all known after %.1f s; %d files hashed on the main thread (%.1f ms the most in a frame), %d on the other; working out their stamps took %.1f ms of a frame at most; while a square for a player waited, %s" % [
			within.size(), good.size(), "the one with another stamp refused" if refused else "THE ONE WITH ANOTHER STAMP NOT REFUSED", took, on_main, most, off, frame, "nothing was asked for" if gave_way else "FILES WERE ASKED FOR"])


## Squares the idle bake has gone past at this stage with no stamp worked out: not the loader's, not too far off.
func _passed_over(bake: Node, stage: String) -> int:
	var past: Array = []
	var me: Vector2i = city.cell_of(main.local_player().global_position)
	if stage == "idle":
		for r in mini(bake._ring, bake._rings() + 1):
			for i in maxi(1, 8 * r):
				past.append(bake._ring_square(bake._ring_at, r, i))
		past = past.filter(func(k): return bake.kept_set.has(k))
	elif stage == "dear" and bake.stage == "dear":
		past = bake.dear.slice(0, bake.at)
	elif stage == "dear":                              # (it has gone on to the stamps)
		past = bake.dear.duplicate()
		past.append_array(bake.every.slice(0, bake.at))
	else:
		past = bake.every.slice(0, bake.at)
	var shells: Array = city._shells(city._anchor_list())
	return past.filter(func(k):
		var far: bool = stage == "dear" and maxi(absi(k.x - me.x), absi(k.y - me.y)) > bake._rings()
		var near: bool = stage != "stamps" and shells.any(func(sh): return city._cell_gap(k, sh[0]) <= float(sh[1]) + city.cell_size)
		return not Baked._seen.has(k) and not far and not near and not bake._loaders(k)).size()


## --ahead-file: what the squares' kept files cost, part by part (item 537).
func _say_files() -> void:
	_spread("file, disk", file_log.map(func(e): return e[1]))
	_spread("file, checksum", file_log.map(func(e): return e[2]))
	_spread("file, unpacking", file_log.map(func(e): return e[3]))
	_spread("square, file read", city.square_file_log.map(func(e): return e[1]))
	_spread("square, stamp", city.square_file_log.map(func(e): return e[2]))
	print("AHEAD FILES square, its stamp's files listed or its stamp made as it is begun: most %.2f ms (%s)" % [float(city.stats.get("stamp_ask_most", 0.0)), str(city.stats.get("stamp_ask_most_at", "none"))])
	var worst: Array = city.square_file_log.duplicate()
	worst.sort_custom(func(x, y): return x[1] + x[2] > y[1] + y[2])
	for e: Array in worst.slice(0, 5):
		print("AHEAD FILES slowest: %s read %.2f ms, stamp %.2f ms" % [e[0], e[1], e[2]])


func _spread(what: String, ms: Array) -> void:
	if ms.is_empty():
		print("AHEAD FILES %s: unknown (none timed)" % what)
		return
	ms.sort()
	print("AHEAD FILES %s: %d timed, median %.2f ms, 95 in 100 under %.2f ms, most %.2f ms, %.1f ms in all" % [
		what, ms.size(), ms[ms.size() / 2], ms[mini(int(ms.size() * 0.95), ms.size() - 1)], ms[-1], ms.reduce(func(x, y): return x + y, 0.0)])


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("AHEAD %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


## The reach and the lead the city keeps for an anchor at this speed (item 8 gives the
## city `ahead_reach(v)` and `ahead_lead(v)`; until then, and with --ahead=old, today's).
func _reach(v: float) -> float:
	if forced_reach > 0.0:
		return forced_reach
	if not old and city.has_method("ahead_reach"):
		return float(city.call("ahead_reach", v))
	return city.shell_within


func _lead(v: float) -> float:
	if not old and city.has_method("ahead_lead"):
		return float(city.call("ahead_lead", v))
	return 0.0


func _ahead(at: Vector3, dir: Vector3) -> float:
	var d := 0.0
	var far: float = city.shell_beyond + 300.0
	while d <= far:
		var k: Vector2i = city.cell_of(at + dir * d)
		if not city.in_map(k):
			return far                   # the map ends here: nothing more to build (the country line reaches the east edge at about 38 s at 130 m/s)
		if not city.is_loaded(k):
			return d
		d += 25.0
	return far


func _ms_total() -> float:
	var total := 0.0
	var all: Dictionary = city.stats.get("pieces", {})
	for piece in all:
		if piece != "freeing":
			total += float(all[piece][1])
	return total


func _solid_under(at: Vector3) -> bool:
	var h: float = city.height(at.x, at.z)
	var hit: Dictionary = city.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(at.x, h + 60.0, at.z), Vector3(at.x, h - 30.0, at.z)))
	return not hit.is_empty()


## The squares within `r` of the mover that are built: cell -> true.
func _built_near(at: Vector3, r: float) -> Dictionary:
	var out := {}
	var mid: Vector2i = city.cell_of(at)
	var n := int(ceil(r / city.cell_size)) + 1
	for j in range(mid.y - n, mid.y + n + 1):
		for i in range(mid.x - n, mid.x + n + 1):
			var k := Vector2i(i, j)
			if city.is_loaded(k):
				out[k] = true
	return out


func _place(at: Vector3) -> Vector3:
	at.y = city.height(at.x, at.z) + altitude
	return at


func _one(name: String, start: Vector3, heading: Vector3, speed: float, fps: int, verdicts := true) -> void:
	if city.has_method("reset_reach"):
		city.reset_reach()
	var at := _place(start)
	var dir := heading.normalized()
	var side := Vector3(-dir.z, 0.0, dir.x)
	var reach := _reach(speed)
	var lead := _lead(speed)
	city.extra_anchors.clear()
	city.extra_anchors.append(at)
	var t0 := Time.get_ticks_msec()
	city.refresh(true)                       # everything within the view, at once: the start is a full disc
	var settle_ms := Time.get_ticks_msec() - t0
	for n in 30:
		await get_tree().physics_frame
	var built0: int = city.loaded_count()
	var loads0: int = int(city.stats.get("loads", 0))
	var dropped0: int = int(city.stats.get("dropped_builds", 0))
	var ms0 := _ms_total()
	var pieces0: Dictionary = (city.stats.get("pieces", {}) as Dictionary).duplicate(true)
	city.stats.erase("street_jobs")         # (item 39: each run's squares' ways on their own)
	city.stats.erase("street_by_block")
	city.stats.erase("buildings_jobs")
	city.stats.erase("snap_most_ms")        # (item 537, run 2: the slowest snap is this route's own, not the run's so far)
	city.stats.erase("snap_most")
	city.stats.erase("heights_piece_most_us")
	city.stats.erase("heights_piece_most")
	var heights0 := _heights_counts()        # (and the worker figures this route's, by difference)
	print("AHEAD %s: start with %d squares built (made at once in %d ms), ahead %.0f, to the side %.0f; reach %.0f, lead %.0f" % [
		name, built0, settle_ms, _ahead(at, dir), _ahead(at, side), reach, lead])
	var began := Time.get_ticks_msec()
	var frames := 0
	var least := INF
	var sum_late := 0.0
	var n_late := 0
	var most_waiting := 0
	var under_missing := 0
	var not_solid := 0
	var edge_faults := 0
	var edge_first := ""
	var slowest_work := 0.0
	slowest_what = ""
	var over12 := 0
	var sum_want := 0.0
	var wakes0: int = int(city.stats.get("wakes", 0))
	var next_say := 10.0
	var gone := 0.0
	var last_frame := -1
	var ms_last := ms0
	var work_this_frame := 0.0
	var scan_r := reach + lead + 150.0          # (the disc is centred `lead` ahead)
	var built_before := _built_near(at, scan_r)
	while gone < secs:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		gone += dt
		at = _place(at + dir * speed * dt)
		city.extra_anchors[0] = at
		# Block work is done once a drawn frame (city._work): count it a drawn frame.
		var f := Engine.get_process_frames()
		var ms_now := _ms_total()
		# The work since the last sample was done in the frame of that sample (the city works in
		# its _physics_process, after this wakes): it is added before that frame is closed. Until
		# Iteration 158 it was added after, to the next frame, so that at 60 frames a second a
		# frame of two physics steps after one of one counted two frames' work as one.
		work_this_frame += ms_now - ms_last
		ms_last = ms_now
		if f != last_frame:
			if work_this_frame > slowest_work:
				slowest_what = ", ".join(city.frame_log) if city.frame_logged == last_frame else "unknown (not logged)"
			slowest_work = maxf(slowest_work, work_this_frame)
			if work_this_frame > 12.0:
				over12 += 1
				if over12 <= 12:
					print("AHEAD %s OVER: %.1f ms at %.1f s: %s" % [name, work_this_frame, gone, ", ".join(city.frame_log) if city.frame_logged == last_frame else "unknown (not logged)"])
			work_this_frame = 0.0
			last_frame = f
			frames += 1
		var a := _ahead(at, dir)
		least = minf(least, a)
		if not city.is_loaded(city.cell_of(at)):
			under_missing += 1
		elif not _solid_under(at):
			not_solid += 1
		most_waiting = maxi(most_waiting, city._to_build.size())
		if gone >= secs * 0.5:
			sum_late += a
			n_late += 1
			sum_want += _reach(speed) + _lead(speed)     # (the city's reach may be cut while it runs: rule 3)
		# A4: a square newly built beyond the reach while one inside three quarters of it is missing.
		# (Judged from the disc's centre, `lead` ahead of the mover along its heading: item 8's rule 2.)
		var centre := at + dir * _lead(speed)
		var r_now := _reach(speed)
		var built_now := _built_near(at, scan_r)
		var beyond := false
		var others: Array = city._anchors().filter(func(p): return p != at)   # the player at the spawn keeps a disc of his own
		for k: Vector2i in built_now:
			if not built_before.has(k) and city._distance_to_cell(k, [centre]) > r_now + city.SHELL_KEEP \
					and (others.is_empty() or city._distance_to_cell(k, others) > city.shell_beyond):
				beyond = true
				break
		if beyond:
			var mid: Vector2i = city.cell_of(centre)
			var n := int(ceil(r_now * 0.75 / city.cell_size)) + 1
			var gap := Vector2i.ZERO
			var found := false
			for j in range(mid.y - n, mid.y + n + 1):
				for i in range(mid.x - n, mid.x + n + 1):
					var k := Vector2i(i, j)
					if not found and not built_now.has(k) and city.in_map(k) and city._distance_to_cell(k, [centre]) <= r_now * 0.75:
						gap = k
						found = true
			if found:
				edge_faults += 1
				if edge_first == "":
					edge_first = "at %.0f s, %s missing %.0f m from the disc's centre" % [gone, gap, city._distance_to_cell(gap, [centre])]
		built_before = built_now
		if gone >= next_say:
			next_say += 10.0
			print("AHEAD %s: %4.0f s, %5.0f m gone: ahead %4.0f m, to the side %4.0f m, %d built, %d waiting; %s" % [name, gone, speed * gone, a, _ahead(at, side), city.loaded_count(), city._to_build.size(), _feed_said(speed)])
	slowest_work = maxf(slowest_work, work_this_frame)
	var wall := (Time.get_ticks_msec() - began) / 1000.0
	var loads: int = int(city.stats.get("loads", 0)) - loads0
	var drops: int = int(city.stats.get("dropped_builds", 0)) - dropped0
	var ms := _ms_total() - ms0
	var rate := loads / maxf(0.001, wall)
	best_rate[fps] = maxf(float(best_rate.get(fps, 0.0)), rate)
	var by_piece := ""
	var all: Dictionary = city.stats.get("pieces", {})
	for piece in all:
		var was: Array = pieces0.get(piece, [0, 0.0, 0.0, ""])
		var count: int = int(all[piece][0]) - int(was[0])
		if count > 0:
			by_piece += " %s %d x %.2f ms," % [piece, count, (float(all[piece][1]) - float(was[1])) / count]
	var mean_late := sum_late / maxf(1.0, n_late)
	var need: float = 2.0 * reach * speed / (city.cell_size * city.cell_size)
	print("AHEAD %s RESULT: %.0f m/s for %.0f s (%.1f s by the clock, %d drawn frames, %.0f a second): needs %.1f squares a second, built %d = %.1f a second; %.2f ms of block work a square, %.2f ms a frame, slowest frame of block work %.1f ms; ahead %.0f m on average over the second half, least %.0f m; most waiting %d" % [
		name, speed, gone, wall, frames, frames / maxf(0.001, wall), need, loads, rate, ms / maxf(1.0, loads), ms / maxf(1.0, frames), slowest_work, mean_late, least, most_waiting])
	print("AHEAD %s PIECES:%s" % [name, by_piece])
	print("AHEAD %s FEED: %s" % [name, _feed_said(speed)])
	# Item 39: a square's ways drawn over several frames; its longest one frame's share, over the
	# whole run so far, and the circle's own (each "street" in PIECES above is one such share).
	var sj: Array = city.stats.get("street_jobs", [])
	if not sj.is_empty():
		var circle: Array = (city.stats.get("street_by_block", {}) as Dictionary).get("base:circle_monument", [])
		print("AHEAD %s STREET: %d squares' ways; the longest share %.1f ms (%s, in %d frames; its slowest part %s, %.1f ms); the most frames %d (%s); the circle's square: %s" % [
			name, int(sj[0]), float(sj[1]), sj[2], int(sj[3]), sj[6], float(sj[7]), int(sj[4]), sj[5],
			("longest share %.1f ms, in %d frames; its slowest part %s, %.1f ms" % [float(circle[0]), int(circle[1]), circle[2], float(circle[3])]) if not circle.is_empty() else "not built"])
	var bj: Array = city.stats.get("buildings_jobs", [])     # (item 60: a square's buildings made over several frames)
	if not bj.is_empty():
		print("AHEAD %s BUILDINGS: %d squares' buildings; the longest share %.1f ms (%s, in %d frames); the slowest part %s, %.1f ms (%s)" % [
			name, int(bj[0]), float(bj[1]), bj[2], int(bj[3]), bj[4], float(bj[5]), bj[6]])
	last_wakes = int(city.stats.get("wakes", 0)) - wakes0
	last_under = under_missing + not_solid
	print("AHEAD %s WAKES: %d blocks woken; frames of block work over 12 ms: %d of %d; reach cap now %.0f m; things slower than 5 ms to make, so far (count, slowest ms): %s" % [name, last_wakes, over12, frames, float(city.get("reach_cap")), str(city.stats.get("slow_spawns", {}))])
	if not verdicts:
		city.extra_anchors.clear()
		return
	var want := sum_want / maxf(1.0, n_late)
	_verdict("%s A2 ahead" % name, least >= 3.0 * speed and mean_late >= 0.9 * want,
		"least %.0f m (3 s of travel is %.0f m); %.0f m on average over the second half against 0.9 x (reach + lead, %.0f on average: at the start reach %.0f + lead %.0f) = %.0f m" % [
			least, 3.0 * speed, mean_late, want, reach, lead, 0.9 * want])
	_verdict("%s A3 underneath" % name, under_missing == 0 and not_solid == 0,
		"the square underneath not built in %d of %d steps, built but no ground under a ray in %d" % [under_missing, int(round(gone * Engine.physics_ticks_per_second)), not_solid])
	_verdict("%s A4 clean edge" % name, drops == 0 and edge_faults == 0,
		"%d half-built squares dropped; %d frames built a square beyond the reach with one missing inside three quarters of it%s" % [
			drops, edge_faults, (" (first " + edge_first + ")") if edge_first != "" else ""])
	# A9: the feed is the city's own measure (within a fifth of what the measure alone says: the feed
	# follows it down at most STREAM.supply_fall a second), not the shipped constant, and the reach
	# for this speed is the one that feed gives.
	var measured: bool = city.has_method("feed_measured") and float(city.feed_measured()) > 0.0 and not city.fault_supply
	var want_feed: float = float(city.feed_measured()) if city.has_method("feed_measured") else -1.0
	var feed_now: float = float(city.call("feed")) if city.has_method("feed") else float(city.stream["feed"])
	var cap_now: float = city.shell_within if city.reach_cap <= 0.0 else minf(city.reach_cap, city.shell_within)
	var reach_from := minf(maxf(minf(feed_now * city.cell_size * city.cell_size / (2.0 * speed), cap_now), float(city.stream["least_reach"])), city.shell_within)
	_verdict("%s A9 feed measured" % name, measured and absf(feed_now - float(city.feed_now)) < 0.01 and absf(feed_now - want_feed) <= 0.2 * want_feed and absf(float(city.ahead_reach(speed)) - reach_from) < 0.5,
		"%s; the feed in use %.2f, %s, against %.2f from the measure alone (within a fifth wanted); reach %.0f m against %.0f m from that feed" % [
			_feed_said(speed), feed_now, "the shipped constant (a made fault)" if city.fault_supply else ("measured" if measured else "NOT measured yet"), want_feed, float(city.ahead_reach(speed)), reach_from])
	# A7 street (item 39): no frame's share of a square's ways, the circle's included, over 12 ms.
	# --ahead-fault=street builds each square's ways in one piece, as before, and must fail.
	var sj7: Array = city.stats.get("street_jobs", [])
	if not sj7.is_empty():
		_verdict("%s A7 street" % name, float(sj7[1]) <= 12.0,
			"the longest one frame's share of a square's ways %.1f ms (12 or under), %s, in %d frames; its slowest part %s, %.1f ms" % [float(sj7[1]), sj7[2], int(sj7[3]), sj7[6], float(sj7[7])])
	print("AHEAD %s heights (this route only): %s" % [name, _heights_said(heights0)])
	_verdict("%s A7 cost" % name, slowest_work <= 12.0,
		"slowest frame of block work %.1f ms (12 or under); %d of %d frames over 12 ms; the slowest was: %s" % [slowest_work, over12, frames, slowest_what])
	city.extra_anchors.clear()
	city.refresh(false, false)
	for n in 20:
		await get_tree().physics_frame


var last_wakes := 0


## The city's cumulative heights counters, to take a route's own share by difference (item 537).
func _heights_counts() -> Dictionary:
	var out := {}
	for key in ["heights_jobs", "heights_reaped", "heights_job_ms", "heights_waits", "heights_waited_ms"]:
		out[key] = float(city.stats.get(key, 0.0))
	return out


## One route's heights figures (item 537, run 2): the main thread's slowest snap, the worker's time
## a square, and the main thread's waits for a worker; a figure with no sample is "unknown", never 0.
func _heights_said(before: Dictionary) -> String:
	var now := _heights_counts()
	var d := {}
	for key in now:
		d[key] = now[key] - float(before.get(key, 0.0))
	var snap := "unknown (no snap timed)"
	if city.stats.has("snap_most_ms"):
		snap = "%.1f ms, %s" % [float(city.stats["snap_most_ms"]), str(city.stats.get("snap_most", "?"))]
	var job := "unknown (no job taken)"
	if d["heights_reaped"] > 0.0:
		job = "%.1f ms each over %d" % [d["heights_job_ms"] / d["heights_reaped"], int(d["heights_reaped"])]
	var waits := "none"
	if d["heights_waits"] > 0.0:
		waits = "%d, %.1f ms in all, %.1f ms each" % [int(d["heights_waits"]), d["heights_waited_ms"], d["heights_waited_ms"] / d["heights_waits"]]
	var piece := "unknown (none timed)"
	if city.stats.has("heights_piece_most_us"):
		piece = "%.1f ms, %s" % [float(city.stats["heights_piece_most_us"]) / 1000.0, str(city.stats.get("heights_piece_most", "?"))]
	return "%d jobs begun; the heights piece's slowest %s; snap on the main thread most %s; worker %s; main thread waited for a worker: %s" % [int(d["heights_jobs"]), piece, snap, job, waits]


## The city's feed as it stands: the measured supply, the feed it gives (or the shipped one), and
## the reach that makes at this speed.
func _feed_said(speed: float) -> String:
	if not city.has_method("feed"):
		return "feed %.1f (shipped; the city measures none)" % float(city.stream["feed"])
	return "measured supply %.1f squares a second over %.0f s of work, feed %.1f (the measure alone %.1f; shipped %.1f%s), reach at %.0f m/s %.0f m" % [
		float(city.supply), float(city.supply_secs), float(city.call("feed")), float(city.feed_measured()), float(city.stream["feed"]),
		", held there: a made fault" if city.fault_supply else "", speed, float(city.ahead_reach(speed))]
var last_under := 0
var slowest_what := ""              # the pieces of block work in a run's slowest frame, as city.frame_log has them ("piece ms, ...")


## A5: high in the air wakes nothing; low down it wakes. (60 frames a second, the city line.)
func _a5() -> void:
	Engine.max_fps = 60
	var line: Array = LINES[0]
	altitude = 200.0
	await _one("air 130 at 200 m", line[1], line[2], 130.0, 60, false)
	var high := last_wakes
	altitude = 20.0
	await _one("low 20 at 20 m", line[1], line[2], 20.0, 60, false)
	var low := last_wakes
	altitude = 0.0
	_verdict("A5 high: nothing woken", high == 0, "%d blocks woken by a mover 200 m above the ground at 130 m/s (0 wanted)" % high)
	_verdict("A5 low: blocks woken", low > 0, "%d blocks woken by a mover 20 m above the ground at 20 m/s (some wanted)" % low)
	# The same with the player at the controls of a real aircraft (the branch the city takes for a
	# player: in_car, a vehicle whose file has "flight", more than 80 m above the ground), not an
	# extra anchor: the jet at 130 m/s and the helicopter at 60, each 200 m up, then each 20 m up at 20.
	for plan: Array in [["base:jet", 130.0], ["base:helicopter", 60.0]]:
		var made := await _flown(plan[0], 200.0, plan[1], line[1], line[2])
		var low_made := await _flown(plan[0], 20.0, 20.0, line[1], line[2])
		_verdict("A5 %s high: nothing woken" % plan[0], made[0] and made[1] == 0,
			"the player at the controls %s; %d blocks woken flying 200 m above the ground at %.0f m/s for %.0f s (0 wanted)" % ["yes" if made[0] else "NO", made[1], plan[1], A5_SECS])
		_verdict("A5 %s low: blocks woken" % plan[0], low_made[0] and low_made[1] > 0,
			"the player at the controls %s; %d blocks woken flying 20 m above the ground at 20 m/s for %.0f s (some wanted)" % ["yes" if low_made[0] else "NO", low_made[1], A5_SECS])


const A5_SECS := 15.0


## The player in a real aircraft of this kind, flown (moved, the aircraft held still in its own
## physics) in a straight line `up` m above the ground at `speed` m/s for A5_SECS. Returns
## [the player was at its controls the whole way, blocks woken while it flew].
func _flown(kind: String, up: float, speed: float, start: Vector3, heading: Vector3) -> Array:
	var me: Node3D = main.local_player()
	city.extra_anchors.clear()
	city.reset_reach()
	var at := start
	at.y = city.height(at.x, at.z) + up
	var craft: Node3D = main.spawn_entity({"id": kind, "xform": Transform3D(Basis(Vector3.UP, -PI * 0.5), at)})
	if craft == null:
		print("AHEAD A5 %s: could not be made" % kind)
		return [false, -1]
	craft.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	craft.freeze = true
	me.set_physics_process(true)
	me.pending_vehicle = craft
	craft.request_enter()
	for n in 10:
		await get_tree().physics_frame
	var aboard: bool = me.get("in_car") == true and me.get("vehicle") == craft and not (craft.get("fly") as Dictionary).is_empty()
	city.refresh(false, true)
	for n in 30:                             # the speed settles, and what was woken round the spawn point is counted before
		await get_tree().physics_frame
		at = at + heading * speed * get_physics_process_delta_time()
		at.y = city.height(at.x, at.z) + up
		craft.global_position = at
	var wakes0: int = int(city.stats.get("wakes", 0))
	var gone := 0.0
	while gone < A5_SECS:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		gone += dt
		at = at + heading * speed * dt
		at.y = city.height(at.x, at.z) + up
		craft.global_position = at
		aboard = aboard and me.get("in_car") == true and me.get("vehicle") == craft
	var woken: int = int(city.stats.get("wakes", 0)) - wakes0
	print("AHEAD A5 %s %.0f m up at %.0f m/s: at the controls %s, %d blocks woken, the player %.0f m above the ground at the end" % [
		kind, up, speed, str(aboard), woken, me.global_position.y - city.height(me.global_position.x, me.global_position.z)])
	# The aircraft gone (the player is on foot where it was: core/player.gd), and the player back
	# where he was held.
	craft.queue_free()
	for n in 5:
		await get_tree().physics_frame
	me.set_physics_process(false)
	me.global_position = held
	city.refresh(false, false)
	for n in 20:
		await get_tree().physics_frame
	return [aboard, woken]


## A8: with the budget forced to 0.5 ms a frame (both budgets) at 30 frames a second the reach
## falls to the least, and the square underneath is there all the while; with the budget back
## (60 frames a second) the reach is back to its first value within 30 s.
func _a8() -> void:
	var line: Array = LINES[0]
	var first: float = city.ahead_reach(60.0)
	var least_r: float = float(city.stream["least_reach"])
	Engine.max_fps = 30
	city.forced_budget_usec = 500
	var keep_secs := secs
	secs = 40.0
	await _one("a8 starved 60 @30", line[1], line[2], 60.0, 30, false)
	var low: float = float(city.stats.get("least_reach_cap", INF))
	var under := last_under
	city.forced_budget_usec = 0
	Engine.max_fps = 60
	# The budget back: the same mover goes on (from where the cap was left), and the time until
	# the reach is its first value again is counted.
	var cap_then: float = city.reach_cap
	var at: Vector3 = (line[1] as Vector3) + (line[2] as Vector3) * 60.0 * secs
	city.extra_anchors.clear()
	city.extra_anchors.append(at)
	var back := -1.0
	var gone := 0.0
	city.reach_cap = cap_then
	while gone < 30.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		gone += dt
		at = _place(at + (line[2] as Vector3) * 60.0 * dt)
		city.extra_anchors[0] = at
		if back < 0.0 and city.ahead_reach(60.0) >= first - 0.5:
			back = gone
	city.extra_anchors.clear()
	secs = keep_secs
	print("AHEAD A8: first reach %.0f m; starved, the cap fell to %.0f m (least %.0f); %.0f m when the budget came back; back to %.0f m after %.1f s" % [first, low, least_r, cap_then, first, back])
	_verdict("A8 falls", low <= least_r + 0.5, "the cap fell to %.0f m with the budget at 0.5 ms (the least is %.0f)" % [low, least_r])
	_verdict("A8 underneath", under == 0, "the square underneath missing or not solid in %d steps while starved" % under)
	_verdict("A8 returns", back >= 0.0 and back <= 30.0, "back to %.0f m after %.1f s (30 s or less; -1 = never)" % [first, back])
