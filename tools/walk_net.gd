extends Node
## Check (item 292): do the walkers' pavements join up? Every block of the map's pavement loops
## (city._foot_loops, the same the people are given), joined where a person can cross
## (core/walk_net.gd), counted into connected groups. A group of fewer than SMALL blocks is a
## patch people walk round and round: each is listed with where it is. walaby sent a video of an
## older game's walkers kept inside the patch of path that joined up; this is that, looked for.
##     -- --host --walknet [--map=base:region]          the count; WALKNET: PASS or FAIL
##     -- --host --walknet --walknet-break              no crossings at all: every block alone (must FAIL)
##     -- --host --walknet --map=base:region --walknet-no-ways  the sidewalk ends cannot join (must FAIL)
## PASS: no small group, apart from blocks nobody can walk to (listed in errands.json "alone").

const WalkNet := preload("res://core/walk_net.gd")
const SMALL := 3


func run(main: Node) -> void:
	await get_tree().process_frame
	var city: Node = main.city
	WalkNet.walls = false                 # (the same for every block, built or not: the game adds a wall ray where they are built)
	if OS.get_cmdline_user_args().has("--walknet-break"):
		WalkNet.conf()["join"] = 0.01
		WalkNet.conf()["reach_alone"] = 0.0
	var r: float = city.cell_size * 0.5 - city.ROAD_HALF - 2.0
	var loops: Array = []
	var began := Time.get_ticks_msec()
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cells[k]
		for loop: Array in city._foot_loops(k, cell, r):
			if loop.size() >= 2:
				loops.append(loop)
	var net := WalkNet.new()
	net.build(city, loops)
	var first_ms := Time.get_ticks_msec() - began
	var again := Time.get_ticks_msec()
	WalkNet.new().build(city, loops)      # (built again: what the crossings remembered save, as when the game builds it again)
	print("WALKNET built in %d ms, again in %d ms" % [first_ms, Time.get_ticks_msec() - again])
	for crossing: Array in net.way_crossings:
		var roads := {}
		for n: Vector2i in city.arms(crossing[2]):
			var w = city.way_of(crossing[2], n)
			if w != null:
				roads["%s (%s)" % [w["name"], w["kind"]]] = true
		print("WALKNET crossing %s to %s at %s: %s" % [net.points[crossing[0]], net.points[crossing[1]], city.corner_flat(crossing[2]), ", ".join(roads.keys())])
	var groups: Array = net.groups()
	var alone: Array = WalkNet.conf().get("alone", [])
	var small := 0
	var listed := 0
	print("WALKNET %d loops, %d points, %d crossings, %d groups (%d ms)" % [loops.size(), net.points.size(), net.crossings, groups.size(), Time.get_ticks_msec() - began])
	for g: PackedInt32Array in groups:
		var cells := {}
		var kinds := {}
		var mid := Vector3.ZERO
		for i: int in g:
			var k: Vector2i = city.cell_of(net.points[i])
			cells[k] = true
			kinds[str(city.cells.get(k, {}).get("block_id", "?"))] = true
			mid += net.points[i]
		mid /= g.size()
		var line := "WALKNET group of %d blocks, %d points, about (%.0f, %.0f), square %s: %s" % [cells.size(), g.size(), mid.x, mid.z, str(city.cell_of(mid)), ", ".join(kinds.keys().slice(0, 4))]
		if cells.size() >= SMALL:
			print(line)
			continue
		var excused := true
		for kd in kinds:
			if not alone.has(kd):
				excused = false
		if excused:
			print(line + " (alone by design)")
			continue
		small += 1
		if listed < 60:
			print(line + " SMALL" + (" (" + _why(net, city, g) + ")" if listed < 12 else ""))
			listed += 1
	var biggest: int = 0
	if not groups.is_empty():
		var cs := {}
		for i: int in groups[0]:
			cs[city.cell_of(net.points[i])] = true
		biggest = cs.size()
	print("WALKNET biggest group %d blocks; %d small groups" % [biggest, small])
	print("WALKNET: %s" % ("PASS" if small == 0 and not groups.is_empty() else "FAIL"))
	get_tree().quit(0)


## Why a small group joins nothing: its point nearest another group's, how far, and what stopped the join.
func _why(net, city: Node, g: PackedInt32Array) -> String:
	var inside := {}
	for i: int in g:
		inside[i] = true
	var best := [INF, -1, -1]
	for i: int in g:
		for j in net.points.size():
			if inside.has(j):
				continue
			var d: float = net.points[i].distance_to(net.points[j])
			if d < best[0]:
				best = [d, i, j]
	if best[1] < 0:
		return "nothing else"
	var a: Vector3 = net.points[best[1]]
	var b: Vector3 = net.points[best[2]]
	var c: Dictionary = WalkNet.conf()
	return "nearest other %.1f m, (%.0f, %.0f) to (%.0f, %.0f); motorway %s, lanes %s" % [best[0], a.x, a.z, b.x, b.z,
		city.no_foot_between(a, b), city.lanes_between(a, b, float(c["lane_most"]))]
