extends Node
## Check: earthworks, the land cut over an area (core/earthworks.gd; Windows 84, Part 1, the
## Mac's check; Iteration 239).
##     -- --host --earth --port=24611       (needs no window; about a minute)
## It runs on the ways tool's own map (tools/ways.gd) with one made earthwork in the hills east
## of the town, so nothing waits for the PC's pit: "made_pit", face 3 m, bare, three levels cut
## (a top bench at 9 m, a lower bench at 4 m whose east side runs with the top's (rule 3: one
## face of both), a flooded floor at 0.5 m under water at 3 m in square [8, 1]) and one ramp
## from the top bench down to the lower. Verdicts:
##   E1 read    the record is read with no fault: 1 earthwork, 3 levels, 1 ramp, the squares it
##              reaches known
##   E2 floor   every 5 m on each level's floor (2 m or more inside its face, off the ramp and
##              off any later level's line), the land is the level's y to 0.05 m
##   E3 face    across each line, every 10 m along it, the ground goes from the land to the
##              floor within `face` + one 2 m step
##   E4 ramp    every 2 m along the ramp and across it to half a metre inside its edges, the
##              land is the run's own height to 0.05 m
##   E5 solid   with the squares built, rays down every 4 m over the earthwork meet the ground
##              at height() (to 0.1 m), and level rays from each floor 1 m up meet every face
##              2.5 m or higher
##   E6 rim     the player walked off the top bench's rim lands on the bench below, on their feet
##   E7 guest   a guest's heights: the record sent as text and read again shapes 200 places
##              exactly as the host's does, and a heights job on another thread gives the main
##              thread's heights over the squares the earthwork cuts
##   E8 swim    the player put in the flooded level swims at the water's level
##   E9 cost    a square's heights job with the earthwork's edges in it costs no more than one
##              with a way (best of five each)
##   E10 sides  on the region's own map (mods/base/maps/region.json, read, not played): at every corner of the 2 m
##              ground grid near an earthwork's line, the game has it on the side an exact count of the line's
##              crossings gives, and at the places where one wrong answer had left a spike or a pit (SPIKES)
## Made faults, each of which must fail:
##     --earth-break=flat    the levels and ramps are read and left out (E2, E4, E6, E8 fail)
##     --earth-break=wide    every face 20 m (E3 fails)
##     --earth-break=side    each tile's own edges forgotten, so that all of a tile is on its middle's side (E10 fails)
##     --earth-break=place   one more named place, far from every line: it is not tested, and E10 says so and fails
##     --earth-break=rim     the quarry's rim taken out and its deeper levels left: its four named places are untested, and E10 says so and fails
## Ends with EARTH: PASS or EARTH: FAIL.

const WaysTool := preload("res://tools/ways.gd")
const Earthworks := preload("res://core/earthworks.gd")

const NAME := "made_pit"
const FACE := 3.0
const TOP := [[660.0, -20.0], [940.0, -20.0], [950.0, 120.0], [930.0, 230.0], [670.0, 230.0], [650.0, 110.0]]
const LOWER := [[720.0, 40.0], [944.29, 40.0], [950.0, 120.0], [940.91, 170.0], [720.0, 170.0]]      # its east side on the top's
const FLOOR := [[765.0, 65.0], [835.0, 65.0], [835.0, 135.0], [765.0, 135.0]]
const LEVELS := [9.0, 4.0, 0.5]
const WATER := 3.0
const WATER_CELL := [8, 1]
const RAMP := [[680.0, 100.0, 9.0], [740.0, 100.0, 4.0]]
const RAMP_WIDTH := 8.0
const VERDICTS := 10
const REGION := "res://mods/base/maps/region.json"
## Corners of the ground that had been put on the wrong side of a line: by Geometry2D.is_point_in_polygon the lake's six
## and the gorge's six; by Iteration 1029's own count, where a line runs through a tile's turn, the quarry's four and the
## lake's three more; and by the first, two beside the smaller arm. Each names the edge it guards by how far
## off that edge runs, at the most (metres): an edge taken away or moved off leaves its place untested, whatever other line reaches the square.
const SPIKES := [[-6502.0, 10004.0, 80.0], [-7032.0, 10042.0, 30.0], [-7010.0, 10050.0, 25.0], [-8260.0, 10036.0, 18.0], [-6988.0, 10058.0, 16.0], [-8702.0, 10060.0, 2.0],
	[-8598.0, 8818.0, 17.0], [-8158.0, 9852.0, 6.0], [-8246.0, 9358.0, 9.0], [-8244.0, 9292.0, 6.0], [-8342.0, 9832.0, 7.0], [-8238.0, 9916.0, 5.0],
	[7798.0, 5306.0, 4.0], [7802.0, 5306.0, 4.0], [7598.0, 5756.0, 3.0], [7602.0, 5756.0, 3.0],
	[-8698.0, 10060.0, 2.0], [-6702.0, 10060.0, 2.0], [-6698.0, 10060.0, 2.0],
	[-2248.0, 5606.0, 62.0], [-1874.0, 6248.0, 28.0]]

var main: Node
var city: Node
var me: Node
var failed: Array = []
var said := 0


static func record() -> Dictionary:
	var levels: Array = []
	var lines := [TOP, LOWER, FLOOR]
	for n in 3:
		levels.append({"y": LEVELS[n], "how": "cut", "line": lines[n]})
	return {"name": NAME, "face": FACE, "bare": true, "color": "#8b8780", "face_color": "#77736b",
		"levels": levels, "ramps": [{"width": RAMP_WIDTH, "run": RAMP}]}


## The ways tool's map, the made pit and its water.
static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = WaysTool.made_map(base)
	m["name"] = "Earth (the earthworks check's own map)"
	m["earthworks"] = [record()]
	m["waters"] = [{"name": "the made pit's water", "level": WATER, "cells": [WATER_CELL]}]
	return m


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	var earth: RefCounted = city.earth
	var lines: Array = []
	for l in [TOP, LOWER, FLOOR]:
		var pl := PackedVector2Array()
		for p in l:
			pl.append(Vector2(p[0], p[1]))
		lines.append(pl)

	# E1
	var e: Dictionary = earth.list[0] if earth.list.size() == 1 else {}
	_verdict("E1 read", earth.faults.is_empty() and not e.is_empty() and (e["levels"] as Array).size() == 3 and (e["ramps"] as Array).size() == 1 and earth.touch.size() >= 9,
		"%d earthworks, faults %s; %d levels, %d ramps; it reaches %d squares" % [earth.list.size(), earth.faults,
			0 if e.is_empty() else (e["levels"] as Array).size(), 0 if e.is_empty() else (e["ramps"] as Array).size(), earth.touch.size()])
	if e.is_empty():
		_finish()
		return

	# E2: the floors.
	var floor_n := 0
	var floor_worst := 0.0
	var floor_where := ""
	for n in 3:
		var line: PackedVector2Array = lines[n]
		var lo := Vector2(INF, INF)
		var hi := -lo
		for p in line:
			lo = lo.min(p)
			hi = hi.max(p)
		var x := lo.x
		while x <= hi.x:
			var z := lo.y
			while z <= hi.y:
				var p := Vector2(x, z)
				z += 5.0
				if Earthworks.depth_in(line, p) < FACE + 2.0 or _near_ramp(p, 1.0):
					continue
				var later := false
				for m2 in range(n + 1, 3):
					later = later or Earthworks.depth_in(lines[m2], p) > -0.5
				if later:
					continue
				floor_n += 1
				var off := absf(city.height(p.x, p.y) - LEVELS[n])
				if off > floor_worst:
					floor_worst = off
					floor_where = "level %d at (%.0f, %.0f): %.2f, its y %.1f" % [n, p.x, p.y, city.height(p.x, p.y), LEVELS[n]]
			x += 5.0
	_verdict("E2 floor", floor_n > 1000 and floor_worst <= 0.05, "%d places on the three floors; at most %.3f m off (%s)" % [floor_n, floor_worst, floor_where])

	# E3: the faces.
	var faces := 0
	var widest := 0.0
	var wide_where := ""
	for n in 3:
		var line: PackedVector2Array = lines[n]
		for i in line.size():
			var a := line[i]
			var b := line[(i + 1) % line.size()]
			var along := (b - a).normalized()
			var inward := Vector2(-along.y, along.x)
			if not Geometry2D.is_point_in_polygon((a + b) * 0.5 + inward, line):
				inward = -inward
			var s := FACE + 6.0
			while s < a.distance_to(b) - FACE - 6.0:
				var at := a + along * s
				s += 10.0
				var inner := at + inward * (FACE + 4.0)
				if _near_ramp(at, 6.0) or _near_ramp(inner, 2.0) or _other_line_near(lines, n, at, inner):
					continue
				var top: float = city.height(at.x, at.y)
				var bottom: float = city.height(inner.x, inner.y)
				if top - bottom < 1.0:
					continue
				var left := 0.0
				var reached := FACE + 4.0
				var d := -2.0
				while d <= FACE + 4.0:
					var q := at + inward * d
					var h: float = city.height(q.x, q.y)
					if absf(h - top) <= 0.05:
						left = d
					if absf(h - bottom) <= 0.05 and d < reached:
						reached = d
					d += 0.1
				faces += 1
				var width := reached - left
				if width > widest:
					widest = width
					wide_where = "level %d at (%.0f, %.0f): %.1f m to %.1f m down over %.1f m" % [n, at.x, at.y, top, bottom, width]
	_verdict("E3 face", faces >= 40 and widest <= FACE + city.STEP, "%d places across the lines; the widest face %.1f m (face %.1f + one %.0f m step) (%s)" % [faces, widest, FACE, city.STEP, wide_where])

	# E4: the ramp.
	var ramp_n := 0
	var ramp_worst := 0.0
	var a3 := Vector3(RAMP[0][0], RAMP[0][2], RAMP[0][1])
	var b3 := Vector3(RAMP[1][0], RAMP[1][2], RAMP[1][1])
	var run_len := Vector2(a3.x, a3.z).distance_to(Vector2(b3.x, b3.z))
	var dir := Vector2(b3.x - a3.x, b3.z - a3.z).normalized()
	var across := Vector2(-dir.y, dir.x)
	var t := 0.0
	while t <= run_len:
		var mid := Vector2(a3.x, a3.z) + dir * t
		var y := lerpf(a3.y, b3.y, t / run_len)
		var o := -(RAMP_WIDTH * 0.5 - 0.5)
		while o <= RAMP_WIDTH * 0.5 - 0.5:
			var q := mid + across * o
			ramp_n += 1
			ramp_worst = maxf(ramp_worst, absf(city.height(q.x, q.y) - y))
			o += 1.0
		t += 2.0
	_verdict("E4 ramp", ramp_n > 150 and ramp_worst <= 0.05, "%d places on the ramp; at most %.3f m off its run" % [ramp_n, ramp_worst])

	# E6 first (it brings the player, and so the squares, to the pit).
	var rim := Vector3(800.0, 0.0, -24.0)
	rim.y = city.height(rim.x, rim.z) + 1.0
	await _put(rim, Vector3(0, 0, 1))
	var start_y: float = me.global_position.y
	Input.action_press("move_fwd")
	for i in 120:
		await get_tree().physics_frame
	Input.action_release("move_fwd")
	for i in 150:
		await get_tree().physics_frame
	var at_y: float = me.global_position.y
	var feet := at_y - LEVELS[0]
	var p6 := Vector2(me.global_position.x, me.global_position.z)
	var on_bench := Earthworks.depth_in(lines[0], p6) > 0.0 and Earthworks.depth_in(lines[1], p6) < 0.0
	_verdict("E6 rim", start_y - at_y > 3.0 and on_bench and feet > 0.0 and feet < 1.5 and me.is_on_floor() and not me.dead,
		"walked off the rim at (800, -24) from %.1f m: now at (%.1f, %.1f), %.2f m above the top bench (%.1f), on the floor %s, stance '%s', dead %s" % [
			start_y, p6.x, p6.y, feet, LEVELS[0], me.is_on_floor(), me.stance, me.dead])

	# E5: solid everywhere.
	city.extra_anchors.append(Vector3(800.0, 0.0, 100.0))
	city.refresh(false, false)
	await _settled(90.0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = city.get_world_3d().direct_space_state
	var downs := 0
	var down_bad := 0
	var down_worst := 0.0
	var down_where := ""
	var x5 := 640.0
	while x5 <= 960.0:
		var z5 := -32.0
		while z5 <= 240.0:
			var h: float = city.height(x5, z5)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x5, h + 30.0, z5), Vector3(x5, h - 30.0, z5)))
			downs += 1
			var off := 99.0 if hit.is_empty() else absf(hit["position"].y - h)
			if off > 0.1:
				down_bad += 1
				down_where = "(%.0f, %.0f): %s, height() %.2f" % [x5, z5, "nothing" if hit.is_empty() else "%s at %.2f" % [hit["collider"].name, hit["position"].y], h]
			down_worst = maxf(down_worst, minf(off, 99.0))
			z5 += 4.0
		x5 += 4.0
	var levels_n := 0
	var level_missed := 0
	var level_where := ""
	for n in 3:
		var line: PackedVector2Array = lines[n]
		for i in line.size():
			var a := line[i]
			var b := line[(i + 1) % line.size()]
			var along := (b - a).normalized()
			var inward := Vector2(-along.y, along.x)
			if not Geometry2D.is_point_in_polygon((a + b) * 0.5 + inward, line):
				inward = -inward
			var s := FACE + 4.0
			while s < a.distance_to(b) - FACE - 4.0:
				var at := a + along * s
				s += 10.0
				var inner := at + inward * (FACE + 3.0)
				var outer := at - inward * 2.0
				var floor_y: float = city.height(inner.x, inner.y)
				if city.height(outer.x, outer.y) - floor_y < 2.5 or _near_ramp(at, 6.0):
					continue
				levels_n += 1
				var from := Vector3(inner.x, floor_y + 1.0, inner.y)
				var to := Vector3(outer.x, floor_y + 1.0, outer.y) - Vector3(inward.x, 0.0, inward.y) * 4.0
				var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to))
				if hit.is_empty():
					level_missed += 1
					level_where = "level %d at (%.0f, %.0f)" % [n, at.x, at.y]
	_verdict("E5 solid", downs > 4000 and down_bad == 0 and levels_n >= 30 and level_missed == 0,
		"%d rays down, %d off by more than 0.1 m (worst %.3f; %s); %d level rays at faces 2.5 m or higher, %d met nothing (%s)" % [
			downs, down_bad, down_worst, down_where, levels_n, level_missed, level_where])

	# E7: what a guest makes.
	var again: RefCounted = Earthworks.new()
	again.break_flat = earth.break_flat          # (a made fault is the same on every machine too)
	again.break_wide = earth.break_wide
	again.lowest = earth.lowest
	again.setup(JSON.parse_string(JSON.stringify(city.map.get("earthworks", []))), city.cell_size)
	var rng := RandomNumberGenerator.new()
	rng.seed = 235
	var same := 0
	var differ := ""
	for i in 200:
		var x := rng.randf_range(630.0, 970.0)
		var z := rng.randf_range(-40.0, 250.0)
		var k := Vector2i(roundi(x / city.cell_size), roundi(z / city.cell_size))
		var base := 10.0 + rng.randf() * 8.0
		var plain := base - rng.randf()
		var host_h: float = Earthworks.shape_from(earth.plan(k), x, z, lerpf(base, plain, Earthworks.bare_t(earth.plan(k), x, z)))
		var guest_h: float = Earthworks.shape_from(again.plan(k), x, z, lerpf(base, plain, Earthworks.bare_t(again.plan(k), x, z)))
		if host_h == guest_h:
			same += 1
		elif differ == "":
			differ = "(%.1f, %.1f): host %.4f, guest %.4f" % [x, z, host_h, guest_h]
	var job_n := 0
	var job_bad := 0
	for k: Vector2i in [Vector2i(7, 0), Vector2i(8, 1), Vector2i(9, 2)]:
		var job: Dictionary = city._heights_snap(k)
		var task := WorkerThreadPool.add_task(Callable(city, "_heights_job").bind(job))
		WorkerThreadPool.wait_for_task_completion(task)
		var grid: Array = city._height_grid(k, 3)
		var mine: PackedFloat32Array = grid[1]
		var theirs: PackedFloat32Array = job["out"]
		for i in mine.size():
			job_n += 1
			if absf(mine[i] - theirs[i]) > 0.0005:
				job_bad += 1
	_verdict("E7 guest", same == 200 and job_n > 9000 and job_bad == 0,
		"the record read again from text: %d of 200 places the same%s; a heights job on another thread over 3 squares: %d points, %d not the main thread's" % [
			same, "" if differ == "" else " (" + differ + ")", job_n, job_bad])

	# E8: the flooded level.
	var wet := Vector3(800.0, 0.0, 100.0)
	wet.y = maxf(WATER, city.height(wet.x, wet.z)) + 1.5
	await _put(wet, Vector3(1, 0, 0))
	for i in 240:
		await get_tree().physics_frame
	var depth: float = me.water_depth()
	_verdict("E8 swim", me.stance == "swim" and depth > 0.0 and depth < 1.5 and city.water_at(800.0, 100.0) == WATER,
		"put in at (800, 100): stance '%s', %.2f m under the water at %.1f (its level here %.1f; the floor %.2f)" % [me.stance, depth, WATER, city.water_at(800.0, 100.0), city.height(800.0, 100.0)])

	# E9: the cost of a heights job: the earthwork's squares against eight squares a way crosses.
	var plain_ms := _best_job(Vector2i(12, 8))
	var pit := _costs(earth.touch.keys())
	var way_keys: Array = []
	for k: Vector2i in city.ways.near:
		if way_keys.size() < 8 and city.ways.in_cell.has(k) and not earth.touch.has(k) and not (city.ways.shape_copy(k)[0] as Array).is_empty():
			way_keys.append(k)
	var way := _costs(way_keys)
	_verdict("E9 cost", pit[0] > 0.0 and way[0] > 0.0 and pit[0] <= way[0] and pit[1] <= way[1],
		"a heights job (best of five each): the earthwork's %d squares %.2f ms on average, the worst %.2f (%s); %d squares with a way %.2f ms on average, the worst %.2f (%s); a square of open country with neither [12, 8] %.2f ms" % [
			earth.touch.size(), pit[0], pit[1], pit[2], way_keys.size(), way[0], way[1], way[2], plain_ms])
	_sides()
	_finish()


## E10: every corner of the ground grid near a line of the region's earthworks, on the right side of it.
func _sides() -> void:
	var all: RefCounted = Earthworks.new()
	var works: Array = (JSON.parse_string(FileAccess.get_file_as_string(REGION)) as Dictionary).get("earthworks", [])
	if "--earth-break=rim" in OS.get_cmdline_user_args():
		for e: Dictionary in works:
			if e["name"] == "stanehollow_quarry":
				(e["levels"] as Array).remove_at(0)
	all.setup(works, 100.0)
	var forget := "--earth-break=side" in OS.get_cmdline_user_args()
	var names := {}                   # (a plan's step holds its line and not whose it is)
	for e: Dictionary in all.list:
		for l: Dictionary in e["levels"]:
			names[l["line"]] = e["name"]
	var asked := 0
	var wrong := 0
	var where := ""
	# (the game's own plan of each square: a rectangle worked out here a hair wider than the game's had hidden twelve
	# wrong answers, Iteration 1029)
	for k: Vector2i in all.touch:
		for e: Array in all.plan(k)[1]:
			for step: Array in e[2]:
				if float(step[5]) >= 0.0:
					continue                     # (no edge within the face of the square)
				var line: PackedVector2Array = step[3]
				if forget:
					for t in (step[11] as Array).size():
						step[11][t] = PackedVector2Array()
				for n in 51:
					var z := k.y * 100.0 - 50.0 + n * 2.0
					var across := PackedFloat64Array()
					var a := line[line.size() - 1]
					for b in line:
						if (a.y > z) != (b.y > z):
							across.append(a.x + (z - a.y) * (b.x - a.x) / (b.y - a.y))
						a = b
					for m in 51:
						var x := k.x * 100.0 - 50.0 + m * 2.0
						var past := 0
						for c in across:
							past += int(c > x)
						asked += 1
						if (Earthworks._t(step, Vector2(x, z)) > 0.0) == (past & 1 == 1) or _off_line(line, Vector2(x, z)) < 0.001:
							continue             # (on the line itself both sides are the same height)
						wrong += 1
						if where == "":
							where = "; the first (%.0f, %.0f), %s" % [x, z, names.get(line, "?")]
	# The named places, each on its own: one that no line comes near is not a place that passed.
	var places: Array = SPIKES.duplicate()
	if "--earth-break=place" in OS.get_cmdline_user_args():
		places.append([5000.0, -5000.0, 50.0])
	var untested: Array = []
	var astray: Array = []
	for s: Array in places:
		var p := Vector2(s[0], s[1])
		var met := 0
		for e: Array in all.plan(Vector2i(roundi(p.x / 100.0), roundi(p.y / 100.0)))[1]:
			for step: Array in e[2]:
				if float(step[5]) >= 0.0 or _off_line(step[3], p) > float(s[2]):
					continue
				met += 1
				if (Earthworks._t(step, p) > 0.0) != (Earthworks.depth_in(step[3], p) > 0.0) and not s in astray:
					astray.append(s)
		if met == 0:
			untested.append(s)
	_verdict("E10 sides", asked > 500000 and wrong == 0 and untested.is_empty() and astray.is_empty(),
		"the region's %d earthworks: %d corners of the ground asked near their lines, %d on the wrong side%s; the named places: %d of %d tested%s, %d wrong%s" % [
			all.list.size(), asked, wrong, where, places.size() - untested.size(), places.size(),
			"" if untested.is_empty() else " (near no line: %s)" % str(untested), astray.size(), "" if astray.is_empty() else " " + str(astray)])


func _off_line(line: PackedVector2Array, p: Vector2) -> float:
	var best := INF
	for i in line.size():
		best = minf(best, p.distance_to(Geometry2D.get_closest_point_to_segment(p, line[i], line[(i + 1) % line.size()])))
	return best


## [the mean, the worst, which] of the best of five heights jobs of each square.
func _costs(keys: Array) -> Array:
	var sum := 0.0
	var worst := 0.0
	var which := Vector2i.ZERO
	for k: Vector2i in keys:
		var ms := _best_job(k)
		sum += ms
		if ms > worst:
			worst = ms
			which = k
	return [sum / maxf(keys.size(), 1.0), worst, which]


func _best_job(k: Vector2i) -> float:
	var best := INF
	for i in 5:
		var job: Dictionary = city._heights_snap(k)
		city._heights_job(job)
		best = minf(best, float(job["ms"]))
	return best


func _near_ramp(p: Vector2, more: float) -> bool:
	var a := Vector2(RAMP[0][0], RAMP[0][1])
	var b := Vector2(RAMP[1][0], RAMP[1][1])
	return p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)) < RAMP_WIDTH * 0.5 + Earthworks.RAMP_BLEND + more


## Does another line come near a transect from `at` (on line n) to `inner`, other than by
## running with line n where the transect starts (rule 3)?
func _other_line_near(lines: Array, n: int, at: Vector2, inner: Vector2) -> bool:
	for m2 in lines.size():
		if m2 == n:
			continue
		for c: Vector2 in lines[m2]:
			if c.distance_to(at) < FACE + 4.0 or c.distance_to(inner) < FACE + 4.0:
				return true            # (beside another line's corner its face comes in from the side)
		var touching := absf(Earthworks.depth_in(lines[m2], at)) < 0.5
		if touching:
			continue
		if absf(Earthworks.depth_in(lines[m2], inner)) < FACE + 2.0 or absf(Earthworks.depth_in(lines[m2], at)) < FACE + 2.0:
			return true
	return false


func _put(at: Vector3, facing: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	me.rotation.y = atan2(-facing.x, -facing.z)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 30.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	for i in 10:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame


func _finish() -> void:
	if said != VERDICTS:
		failed.append("%d verdicts given, %d expected" % [said, VERDICTS])
	print("EARTH: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("EARTH %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


func _settled(most: float) -> void:
	var began := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - began < most * 1000.0:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout
