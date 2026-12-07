extends Node
## Check (pool P75): a soak, the long drive to every town and back. The host alone, headless, on the
## game's own map (the region), the kept city on, traffic and people at the game's numbers, police off.
##     -- --host --tour --map=base:region --port=N             (headless; about fifteen minutes at the standard 50 m/s)
##     --tour-speed=S       metres a second along the roads (50)
##     --tour-laps=N        the whole tour N times; with two or more, T4 and T5 judge home after the last lap
##                          against home after the first (one lap judges against the start, looser)
##     --tour-legs=N        drive only the first N legs, then straight home by road (a short look)
##     --tour-break=leak    the tool keeps a node out of the tree every second and never frees it:
##                          T4 (orphans) and T5 (objects) must FAIL
## The player is carried by road (city.route, the quickest way, as the map draws it to a waypoint),
## 1.2 m over it, facing the way it goes, as tools/drive_popin.gd carries one: from the spawn to
## Stanehollow's cross, to the quarry beside it, to the mill village at the other corner of the map,
## and home to the spawn. It waits SETTLE seconds at the spawn before it sets off and again when it
## is home, and STOP seconds at each place.
## Every SAMPLE seconds, and at each place, one line:
##     TOUR sample <s> at <place|road> x <x> z <z> mem <MB> objects <n> resources <n> nodes <n> orphans <n>
##          up <n> loaded <n> live <n> to_free <n> cells <n> open <n> people <n> vehicles <n>
##          far <m> loads <n> unloads <n> freed <n> worst <ms>
## (mem Godot's static memory; up the squares with something built or half built; far the farthest of
## them from the player; cells the city's dictionary of squares, open country included.)
## Every square the player's own square passes through is looked at as the player leaves it.
## Verdicts:
##   T1 the whole way: every leg found by road and ending within LEG_OFF of its place, the spawn reached again
##   T2 every square loaded: each square the player was in had its ground built while it was there
##   T3 every square freed: no square with something on it further from the player than the city's
##      keeping distance (shell_beyond) and two squares at two samples running (the kept city's idle
##      bake, core/bake_ahead.gd, builds one far square at a time and is left out); and at home the squares
##      up are no more than at the start and UP_SHARE (and UP_MORE)
##   T4 nothing left behind: orphan nodes at home no more than before and ORPHANS_MORE (ORPHANS_FIRST)
##   T5 memory flat: objects and nodes at home within GROW_SHARE (GROW_FIRST), static memory within
##      MEM_MB (MEM_FIRST): the numbers in brackets for one lap, against the start
## Printed besides: the worst frame and when (the tool's own samples left out), frames over 50 and
## 100 ms, and the script lists (every Array and Dictionary a node's script holds, as tools/soak.gd
## counts them) that grew from the start to home.
## Ends TOUR: PASS (5 verdicts) or TOUR: FAIL (n): which.

const SPEED := 50.0
const SAMPLE := 15.0
const SETTLE := 20.0
const STOP := 5.0
const HEIGHT := 1.2
# Two laps (--tour-laps=2) judge home after the last lap against home after the first: what the
# first lap fills (the content's models and sounds, caches keyed by the junctions and lines passed)
# is filled by then, so anything still growing is kept by mistake. One lap judges against the start,
# looser, by what one lap measured to fill (Iteration 356: orphans +24, objects +13%, memory +50 MB).
const ORPHANS_MORE := 8
const GROW_SHARE := 0.10         # (the traffic at the spawn alone swings objects by 5 to 8%)
const MEM_MB := 24.0
const ORPHANS_FIRST := 40
const GROW_FIRST := 0.20
const MEM_FIRST := 80.0
const SLOW_MS := 250.0             # a frame this long is printed with what the city's step did in it
const LEG_OFF := 300.0         # a leg must end this near its place (else the map is not the region)
const UP_SHARE := 0.05         # the squares up at home within this share of the start's (and UP_MORE)
const UP_MORE := 4
const LIST_GROW := 64              # a script list that grew by more than this from start to home is printed
const PLACES := [
	# [name, x, z]: where each leg ends (the road nearest the point)
	["Stanehollow", 7150.0, 5450.0],
	["the quarry", 7450.0, 5550.0],
	["the mill village", -6250.0, -6850.0],
]

var main: Node
var city: Node
var me: Node3D
var speed := SPEED
var legs_most := 99
var laps := 1
var _homes: Array = []             # the sample at home after each lap but the last
var _slow_said := 0
var leak := false
var _kept: Array = []              # --tour-break=leak: nodes never freed
var path := PackedVector3Array()   # the whole drive, point by point
var marks: Array = []              # [metres along path, place name] where a stop is
var length := 0.0
var _along := 0.0
var _seg := 0
var _seg_from := 0.0               # metres along the path at path[_seg]
var _moving := false
var _clock := 0.0
var _last_us := 0
var _worst := 0.0
var _worst_ever := 0.0
var _worst_at := ""
var _over50 := 0
var _over100 := 0
var _skip_frame := false
var _square := Vector2i(1 << 30, 0)
var _square_loaded := false
var squares_passed := 0
var squares_unloaded: Array = []   # squares the player was in whose ground was never built while there
var far_most := 0.0
var far_bad: Array = []            # [s, square, metres] of squares kept too far out two samples running
var far_out := 0                   # squares seen too far out at one sample (the bake's own left out)
var _out_last := {}
var failed: Array = []
var _start := {}
var _start_lists := {}
var _next_leak := 0.0
var _running := false


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--tour-speed="):
			speed = float(a.get_slice("=", 1))
		elif a.begins_with("--tour-legs="):
			legs_most = int(a.get_slice("=", 1))
		elif a.begins_with("--tour-laps="):
			laps = maxi(1, int(a.get_slice("=", 1)))
		elif a == "--tour-break=leak":
			leak = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	Rules.set_value("base:police", 0)
	Rules.set_value("base:fall_harm", false)
	Engine.max_fps = 0 if DisplayServer.get_name() == "headless" else 60
	var home := Vector3(me.global_position.x, 0.0, me.global_position.z)
	var stops: Array = []
	for i in mini(legs_most, PLACES.size()):
		stops.append(PLACES[i])
	stops.append(["the spawn", home.x, home.z])
	var from := home
	var whole := true
	for s: Array in stops:
		var to := Vector3(float(s[1]), 0.0, float(s[2]))
		var r: PackedVector3Array = city.route(from, to)
		var leg := 0.0
		for i in r.size() - 1:
			leg += r[i].distance_to(r[i + 1])
		var off := INF if r.size() < 2 else Vector2(r[-1].x - to.x, r[-1].z - to.z).length()
		print("TOUR leg to %s: %d points, %.0f m by road, ending %.0f m from the place" % [s[0], r.size(), leg, off])
		if r.size() < 2 or off > LEG_OFF:
			whole = false             # (no road, or the nearest road far from the place: the wrong map)
			continue
		for p in r:
			var flat := Vector3(p.x, 0.0, p.z)
			if path.is_empty() or path[-1].distance_to(flat) > 0.5:
				path.append(flat)
		marks.append([_path_length(), str(s[0])])
		from = path[-1]
	var one := path.duplicate()
	var one_marks := marks.duplicate()
	var one_len := _path_length()
	for lap in range(1, laps):
		for p in one:
			if path[-1].distance_to(p) > 0.5:
				path.append(p)
		for mk: Array in one_marks:
			marks.append([float(mk[0]) + one_len * lap + 0.0, mk[1]])
	length = _path_length()
	marks[-1][0] = length
	if not whole or path.size() < 2:
		_verdict("T1 the whole way", false, "a leg has no road, or ends over %.0f m from its place (run with --map=base:region)" % LEG_OFF)
		_end()
		return
	print("TOUR: %.0f m by road through %d places at %.0f m/s (about %.0f s), the kept city %s, traffic %s, people %s" % [
		length, marks.size(), speed, length / speed + 2.0 * SETTLE + STOP * marks.size(),
		"off" if OS.get_cmdline_user_args().has("--bake=off") else "on", Rules.get_value("base:traffic"), Rules.get_value("base:pedestrians")])
	me.set_physics_process(false)
	_place()
	city.refresh(true)
	_running = true
	_last_us = Time.get_ticks_usec()
	await _wait(SETTLE)
	_start = _sample("the spawn")
	_start_lists = _lists()
	_moving = true
	var mark := 0
	var next_sample := SAMPLE
	while mark < marks.size():
		await get_tree().physics_frame
		if _clock >= next_sample:
			next_sample += SAMPLE
			_sample("road")
		if _along >= float(marks[mark][0]):
			_moving = false
			_along = float(marks[mark][0])
			_place()
			var name: String = marks[mark][1]
			mark += 1
			await _wait(SETTLE if mark == marks.size() else STOP)
			var s := _sample(name)
			if mark == marks.size():
				_home(s)
				return
			if name == "the spawn":
				_homes.append(s)
			_moving = true


func _home(end: Dictionary) -> void:
	_verdict("T1 the whole way", true, "%.0f m by road in %.0f s, %d places" % [length, _clock, marks.size()])
	_verdict("T2 every square loaded", squares_unloaded.is_empty(), "%d squares passed, %d with no ground while the player was in them%s" % [
		squares_passed, squares_unloaded.size(), (": " + str(squares_unloaded.slice(0, 8))) if not squares_unloaded.is_empty() else ""])
	var base: Dictionary = _homes[0] if not _homes.is_empty() else _start
	var base_name := "home after lap 1" if not _homes.is_empty() else "the start"
	var up_most := int(float(_start["up"]) * (1.0 + UP_SHARE)) + UP_MORE
	var up_ok: bool = int(end["up"]) <= up_most
	_verdict("T3 every square freed", far_bad.is_empty() and up_ok, "the farthest square up %.0f m from the player, the idle bake's own left out (kept to %.0f m and two squares); %d seen out at one sample, %d still out at the next%s; up at home %d, at the start %d (at most %d)" % [
		far_most, city.shell_beyond, far_out, far_bad.size(), (": " + str(far_bad.slice(0, 4))) if not far_bad.is_empty() else "", end["up"], _start["up"], up_most])
	var o_more := ORPHANS_MORE if not _homes.is_empty() else ORPHANS_FIRST
	_verdict("T4 nothing left behind", int(end["orphans"]) <= int(base["orphans"]) + o_more, "orphan nodes %d at home, %d at %s (at most %d more); people %d / %d, vehicles %d / %d" % [
		end["orphans"], base["orphans"], base_name, o_more, end["people"], base["people"], end["vehicles"], base["vehicles"]])
	var share := GROW_SHARE if not _homes.is_empty() else GROW_FIRST
	var mem_most := MEM_MB if not _homes.is_empty() else MEM_FIRST
	var obj_g := float(end["objects"]) / maxf(1.0, float(base["objects"])) - 1.0
	var node_g := float(end["nodes"]) / maxf(1.0, float(base["nodes"])) - 1.0
	var mem_g := float(end["mem"]) - float(base["mem"])
	_verdict("T5 memory flat", obj_g <= share and node_g <= share and mem_g <= mem_most, "against %s: objects %d -> %d (%+.1f%%), nodes %d -> %d (%+.1f%%; at most %+.0f%%), static memory %.1f -> %.1f MB (%+.1f, at most %.0f); resources %d -> %d" % [
		base_name, base["objects"], end["objects"], 100.0 * obj_g, base["nodes"], end["nodes"], 100.0 * node_g, 100.0 * share, base["mem"], end["mem"], mem_g, mem_most, base["resources"], end["resources"]])
	print("TOUR frames: the worst %.0f ms (%s), %d over 50 ms, %d over 100 ms" % [_worst_ever, _worst_at, _over50, _over100])
	var lists := _lists()
	var grew := []
	for k in lists:
		var d := int(lists[k]) - int(_start_lists.get(k, 0))
		if d > LIST_GROW:
			grew.append([d, k])
	grew.sort_custom(func(a, b): return a[0] > b[0])
	for g in grew.slice(0, 20):
		print("TOUR list grew %s %d -> %d" % [g[1], int(_start_lists.get(g[1], 0)), int(lists[g[1]])])
	_end()


func _end() -> void:
	print("TOUR: %s" % ("PASS (5 verdicts)" if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), ", ".join(failed)]))
	for n in _kept:
		n.free()
	_kept.clear()
	await get_tree().create_timer(0.3).timeout
	get_tree().quit(0 if failed.is_empty() else 1)


func _physics_process(delta: float) -> void:
	if city == null:
		return
	if _running:
		_clock += delta
	if leak and _clock >= _next_leak and _clock > 0.0:
		_next_leak += 1.0
		for i in 50:
			_kept.append(Node.new())
	if _moving:
		_along = minf(_along + speed * delta, length)
		_place()
	if path.size() < 2:
		return
	var k: Vector2i = city.cell_of(me.global_position)
	if k != _square:
		if _square.x != (1 << 30) and _moving:
			squares_passed += 1
			if not _square_loaded:
				squares_unloaded.append(_square)
		_square = k
		_square_loaded = false
	if not _square_loaded and city.is_loaded(k):
		_square_loaded = true


func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	var ms := (now - _last_us) / 1000.0
	_last_us = now
	if _skip_frame:
		_skip_frame = false
		return
	if _clock < 1.0:
		return
	_worst = maxf(_worst, ms)
	if ms > _worst_ever:
		_worst_ever = ms
		_worst_at = "at %.0f s, x %.0f z %.0f" % [_clock, me.global_position.x, me.global_position.z]
	if ms > SLOW_MS and _slow_said < 12:
		_slow_said += 1
		var f := Engine.get_process_frames()
		var what := ", ".join(city.frame_log) if city.frame_logged >= f - 1 else "-"
		print("TOUR slow frame %.0f ms at %.0f s, x %.0f z %.0f, up %d, to_free %d: %s" % [ms, _clock, me.global_position.x, me.global_position.z, city._up.size(), city._to_free.size(), what])
	if ms > 50.0:
		_over50 += 1
	if ms > 100.0:
		_over100 += 1


func _sample(where: String) -> Dictionary:
	var at := me.global_position
	var far := 0.0
	var baking = city.bake_ahead.mine if city.bake_ahead != null else null
	var out_now := {}
	for k: Vector2i in city._up:
		if baking != null and k == baking:
			continue                  # (the kept city's idle bake, one far square at a time, taken down when done)
		var d := Vector2(k.x * city.cell_size - at.x, k.y * city.cell_size - at.z).length()
		far = maxf(far, d)
		if d > city.shell_beyond + 2.0 * city.cell_size:
			out_now[k] = d
			if _out_last.has(k):      # (still there a sample later: not on its way down)
				far_bad.append([int(_clock), k, int(d)])
	_out_last = out_now
	far_most = maxf(far_most, far)
	far_out += out_now.size()
	var s := {"mem": Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
		"objects": int(Performance.get_monitor(Performance.OBJECT_COUNT)),
		"resources": int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)),
		"nodes": int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		"orphans": int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),
		"up": city._up.size(), "loaded": city.loaded_count(), "live": city.live_count(), "to_free": city._to_free.size(),
		"cells": city.cells.size(), "open": city.open_count(),
		"people": get_tree().get_nodes_in_group("npcs").size(), "vehicles": get_tree().get_nodes_in_group("vehicles").size()}
	print("TOUR sample %.0f at %s x %.0f z %.0f mem %.1f objects %d resources %d nodes %d orphans %d up %d loaded %d live %d to_free %d cells %d open %d people %d vehicles %d far %.0f loads %d unloads %d freed %d worst %.0f" % [
		_clock, where, at.x, at.z, s["mem"], s["objects"], s["resources"], s["nodes"], s["orphans"], s["up"], s["loaded"], s["live"],
		s["to_free"], s["cells"], s["open"], s["people"], s["vehicles"], far, int(city.stats.get("loads", 0)), int(city.stats.get("unloads", 0)),
		int(city.stats.get("freed", 0)), _worst])
	_worst = 0.0
	_skip_frame = true
	return s


func _lists() -> Dictionary:
	var lists := {}
	_census(get_tree().root, lists)
	_skip_frame = true
	return lists


func _census(n: Node, lists: Dictionary) -> void:
	var s: Script = n.get_script()
	if s != null and n != self:
		var file := str(s.resource_path).get_file()
		for p in n.get_property_list():
			if not (int(p["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE):
				continue
			var t := int(p["type"])
			if t == TYPE_ARRAY or t == TYPE_DICTIONARY or (t >= TYPE_PACKED_BYTE_ARRAY and t <= TYPE_PACKED_VECTOR4_ARRAY):
				var v = n.get(p["name"])
				if v != null:
					var key := "%s:%s" % [file, p["name"]]
					lists[key] = int(lists.get(key, 0)) + v.size()
	for k in n.get_children():
		_census(k, lists)


func _path_length() -> float:
	var l := 0.0
	for i in path.size() - 1:
		l += path[i].distance_to(path[i + 1])
	return l


## The player `_along` metres down the path, 1.2 m over the road, facing the way it goes.
func _place() -> void:
	while _seg < path.size() - 2 and _along > _seg_from + path[_seg].distance_to(path[_seg + 1]):
		_seg_from += path[_seg].distance_to(path[_seg + 1])
		_seg += 1
	var a: Vector3 = path[_seg]
	var b: Vector3 = path[_seg + 1]
	var t := clampf((_along - _seg_from) / maxf(0.01, a.distance_to(b)), 0.0, 1.0)
	var p: Vector3 = a.lerp(b, t)
	me.global_position = main.ground(p) + Vector3.UP * HEIGHT
	var dir := b - a
	if dir.length() > 0.01:
		me.rotation.y = atan2(-dir.x, -dir.z)
	me.velocity = Vector3.ZERO


func _verdict(name: String, ok: bool, what: String) -> void:
	print("TOUR %s: %s (%s)" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


func _wait(seconds: float) -> void:
	var until := _clock + seconds
	while _clock < until:
		await get_tree().physics_frame
