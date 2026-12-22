extends Node
## Check (item 676, the mend; Dave, Crucible row 878: "a player sees cars vanish on an open motorway").
##     -- --port=24631 --host --map=base:region --farclosed      (headless; ends FARCLOSED: PASS or FAIL)
##     -- ... --closed-old     the break: a far car only vanishes inside a closed stretch, as before (must FAIL)
## A far stand-in car on a way (core/far_crowd.gd) whose road ahead is closed (city.traffic_closures,
## e.g. the perimeter's west detour) used to be drawn whole up to the closed stretch and vanish 1 to 3 m
## into it, in sight. Now it fades out over CLOSE_FADE metres before one and back in over as much after.
## One stretch in the middle of a motorway is closed one way (+1) for the check, the city's own
## closures set aside and put back after. Verdicts:
##   approach: going +1, 50 m before it nothing, 30 m before partly faded, 10 m before more;
##   inside:   going +1, in it, not drawn (15);
##   way out:  going +1, 10 m past it more faded than 30 m past, 50 m past nothing;
##   other:    the other lane (-1), before, in and after the stretch, never faded;
##   live:     the far crowd's own census, over two minutes of its clock with the eye on that stretch,
##             puts no +1 car inside it, fades at least one +1 car near it, and draws -1 cars through
##             it; a run with no +1 or no -1 cars there is a FAIL (empty lanes prove nothing).

var main: Node
var failed: Array = []


func _check(ok: bool, what: String) -> void:
	print("FARCLOSED %s: %s" % ["ok" if ok else "FAILED", what])
	if not ok:
		failed.append(what)


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for i in 30:
		await get_tree().physics_frame
	var city: Node = main.city
	var far: Node = main.far_crowd
	# A motorway stretch with room before and after it.
	var w := -1
	var s := -1
	var along := PackedFloat32Array()
	for way: Dictionary in city.ways.list:
		if str(way.get("kind", "")) != "motorway" or (way["keys"] as Array).size() < 6:
			continue
		var shape: Array = far._way_shape(int(way["index"]))
		var al: PackedFloat32Array = shape[1]
		var whole: float = al[al.size() - 1]
		for k in range(1, al.size() - 2):
			if al[k] > 200.0 and whole - al[k + 1] > 200.0 and al[k + 1] - al[k] > 15.0:
				w = int(way["index"])
				s = k
				along = al
				break
		if w >= 0:
			break
	_check(w >= 0, "a motorway stretch with 200 m of road each side (way %d, stretch %d)" % [w, s])
	if w < 0:
		_end()
		return
	var keys: Array = city.ways.list[w]["keys"]
	var saved: Dictionary = city.traffic_closures.duplicate()
	city.traffic_closures.clear()
	city.traffic_closures[Vector4i(keys[s].x, keys[s].y, keys[s + 1].x, keys[s + 1].y)] = true
	var a: float = along[s]
	var b: float = along[s + 1]
	var f := func(at: float, dir: int) -> int:
		return far.shut_fade(w, along, clampi(along.bsearch(at, false) - 1, 0, along.size() - 2), at, dir)
	var ap := [f.call(a - 50.0, 1), f.call(a - 30.0, 1), f.call(a - 10.0, 1)]
	_check(ap[0] == 0 and ap[1] > 0 and ap[1] < 15 and ap[2] > ap[1], "approach: fifteenths faded 50, 30, 10 m before the closed stretch %s (want 0, some, more)" % [ap])
	var mid: int = f.call((a + b) * 0.5, 1)
	_check(mid == 15, "inside: %d fifteenths in the closed stretch (want 15)" % mid)
	var out := [f.call(b + 10.0, 1), f.call(b + 30.0, 1), f.call(b + 50.0, 1)]
	_check(out[0] > out[1] and out[1] > 0 and out[2] == 0, "way out: fifteenths 10, 30, 50 m past it %s (want more, some, 0)" % [out])
	var other := [f.call(a - 10.0, -1), f.call((a + b) * 0.5, -1), f.call(b + 10.0, -1)]
	_check(other == [0, 0, 0], "other lane: fifteenths before, in and after it going -1 %s (want 0s)" % [other])
	# Live: the far crowd's census with the eye on the stretch, the anchor far off (no ring hides a car).
	var p0: Vector3 = city.corner_pos(keys[s])
	var p1: Vector3 = city.corner_pos(keys[s + 1])
	var eye := (p0 + p1) * 0.5 + Vector3.UP * 2.0
	var anchors := [eye + Vector3(5000.0, 0.0, 5000.0)]
	var run_dir := ((p1 - p0) * Vector3(1, 0, 1)).normalized()
	var plus_in := 0
	var plus_near := 0
	var plus_faded := 0
	var minus_in := 0
	var looks := 0
	var t := 0.0
	while t < 120.0:
		looks += 1
		var said: Dictionary = far.census(eye, t, anchors)
		var faded: Dictionary = {}
		for sl: Array in far.sky_lines:
			faded[str(sl[0])] = int(sl[1])
		var dirs: Dictionary = {}
		for l: Array in far._way_lanes:
			if int(l[3]) == w:
				dirs[int(l[0])] = int(l[5])
		for line: String in said["lines"]:
			var parts := line.split(" ")
			if parts[0] != "c" or not dirs.has(int(parts[1])):
				continue
			var p := Vector3(float(parts[3]), 0.0, float(parts[4]))
			var rel := (p - p0) * Vector3(1, 0, 1)
			var u := rel.dot(run_dir)
			var side := absf(rel.dot(run_dir.cross(Vector3.UP)))
			if side > 20.0:
				continue
			var inside := u > 0.5 and u < b - a - 0.5
			if int(dirs[int(parts[1])]) > 0:
				if inside:
					plus_in += 1
				elif u > -CLOSE_NEAR and u < b - a + CLOSE_NEAR:
					plus_near += 1
					if int(faded.get("%s %s" % [parts[1], parts[2]], 0)) > 0:
						plus_faded += 1
			elif inside:
				minus_in += 1
		t += 0.5
	_check(plus_in == 0, "live: %d far cars going +1 drawn inside the closed stretch over %d looks (want 0)" % [plus_in, looks])
	_check(plus_near > 0 and plus_faded > 0, "live: %d far cars going +1 within %.0f m of it, %d of them faded (want some, some)" % [plus_near, CLOSE_NEAR, plus_faded])
	_check(minus_in > 0, "live: %d far cars going -1 drawn through it, the lane not closed (want some)" % minus_in)
	city.traffic_closures.clear()
	for k in saved:
		city.traffic_closures[k] = saved[k]
	_end()


const CLOSE_NEAR := 40.0


func _end() -> void:
	print("FARCLOSED: %s" % ("PASS" if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), "; ".join(failed)]))
	main.quit_quietly()
