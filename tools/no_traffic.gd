extends Node
## Check (item 837): a way the map marks "traffic": false stays free of everyday cars.
##     -- --port=24631 --host --notraffic          (headless; ends NOTRAFFIC: PASS or FAIL; about 6 minutes)
##     -- ... --notraffic-old     the break: ways.gd does not read the word (must FAIL)
## Runs on the ways tool's map (tools/ways.gd) with its country "lane" marked "traffic": false, a road
## that leaves the ring. Verdicts:
##   marked:  the lane's stretches are all shut both ways (city.traffic_closed), the ring's are not,
##            and city.traffic_closures is empty (the word is the map's, not the rule's);
##   route:   the lane is still in city.roads, so a player's or the police's route may use it;
##   ring:    everyday cars did drive the ring beside it (an empty world proves nothing);
##   near:    for 300 s, no near car (ambient.gd) is more than 40 m along the lane, and none turned in;
##   far:     over the same 300 s, no far stand-in car (core/far_crowd.gd) is drawn on the lane.

const WaysTool := preload("res://tools/ways.gd")
const SECS := 300.0
const KEEP := 45.0           # a car this far from the ring's end of the lane is "on" it if within ON of its middle line
const ON := 6.0

var main: Node
var city: Node
var failed: Array = []


func _check(ok: bool, what: String) -> void:
	print("NOTRAFFIC %s: %s" % ["ok" if ok else "FAILED", what])
	if not ok:
		failed.append(what)


func _dist(p: Vector3, a: Vector3, b: Vector3) -> float:
	var ab := (b - a) * Vector3(1, 0, 1)
	var ap := (p - a) * Vector3(1, 0, 1)
	var t := clampf(ap.dot(ab) / maxf(ab.length_squared(), 0.001), 0.0, 1.0)
	return (ap - ab * t).length()


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for i in 30:
		await get_tree().physics_frame
	city = main.city
	var ambient: Node = Hooks.get_node("base_ambient")
	var far: Node = main.far_crowd
	var lane: Dictionary = {}
	var ring: Dictionary = {}
	for way: Dictionary in city.ways.list:
		if way["name"] == "lane":
			lane = way
		elif way["name"] == "ring":
			ring = way
	var shut_all := true
	var pts: Array = []
	for id: int in lane["segs"]:
		var k: Array = city.ways.seg_keys[id]
		shut_all = shut_all and city.traffic_closed(k[0], k[1]) and city.traffic_closed(k[1], k[0])
		pts.append([city.corner_pos(k[0]), city.corner_pos(k[1])])
	var ring_open := true
	for id: int in ring["segs"]:
		var k: Array = city.ways.seg_keys[id]
		ring_open = ring_open and not city.traffic_closed(k[0], k[1]) and not city.traffic_closed(k[1], k[0])
	_check(shut_all and ring_open and city.traffic_closures.is_empty(), "marked: the lane's %d stretches shut both ways, the ring's open, the rule's closures empty (%s %s)" % [pts.size(), shut_all, ring_open])
	var first: Vector2i = city.ways.seg_keys[lane["segs"][0]][0]
	var linked := false
	for n in city.roads.get(first, []):
		linked = linked or n == city.ways.seg_keys[lane["segs"][0]][1]
	_check(linked, "route: the lane is still in city.roads from the ring (a player's route may use it)")
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 12)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	var start: Vector3 = pts[0][0]
	var along: Vector3 = (pts[1][1] - start) * Vector3(1, 0, 1)
	var me: Node3D = main.local_player()
	var spot: Vector3 = start + along.normalized() * 70.0 + along.normalized().cross(Vector3.UP) * 25.0
	me.global_position = Vector3(spot.x, city.height(spot.x, spot.z) + 1.0, spot.z)
	var t := 0.0
	while not (city._to_build.is_empty() and city._to_wake.is_empty()) and t < 60.0:
		await get_tree().create_timer(0.25).timeout
		t += 0.25
	var near_on := 0
	var near_what := ""
	var ring_seen := {}
	var far_on := 0
	var far_seen := 0
	var far_what := ""
	var clock := 0.0
	var next_far := 0.0
	var eye: Vector3 = pts[2][0] + Vector3.UP * 2.0
	var anchors := [eye + Vector3(5000.0, 0.0, 5000.0)]
	while clock < SECS:
		await get_tree().physics_frame
		clock += get_physics_process_delta_time()
		me.global_position = Vector3(spot.x, me.global_position.y, spot.z)
		for c: Dictionary in ambient.cars:
			if not is_instance_valid(c["node"]):
				continue
			var p: Vector3 = c["node"].global_position
			if _dist(p, start, start) > 0.0 and ring_seen.size() < 1000 and c["a"] in ring["keys"] and c["b"] in ring["keys"]:
				ring_seen[c["node"].get_instance_id()] = true
			if city.traffic_closed(c["a"], c["b"]) or city.traffic_closed(c["b"], c["a"]):
				near_on += 1
				near_what = "route %s>%s" % [c["a"], c["b"]]
			if (p - start).length() < KEEP:
				continue
			for s: Array in pts:
				if _dist(p, s[0], s[1]) < ON:
					near_on += 1
					near_what = "at (%.0f, %.0f)" % [p.x, p.z]
					break
		if clock >= next_far:
			next_far = clock + 2.0
			var said: Dictionary = far.census(eye, clock, anchors)
			for line: String in said["lines"]:
				var parts := line.split(" ")
				if parts[0] != "c":
					continue
				far_seen += 1
				var p := Vector3(float(parts[3]), 0.0, float(parts[4]))
				if (p - Vector3(start.x, 0.0, start.z)).length() < KEEP:
					continue
				for s: Array in pts:
					if _dist(p, s[0], s[1]) < ON:
						far_on += 1
						far_what = "at (%.0f, %.0f)" % [p.x, p.z]
						break
	_check(ring_seen.size() > 0, "ring: %d everyday cars drove the ring beside the lane (want some)" % ring_seen.size())
	_check(near_on == 0, "near: %d car-steps on the lane or routed onto it in %.0f s %s (want 0)" % [near_on, SECS, near_what])
	_check(far_seen > 0 and far_on == 0, "far: %d far cars drawn on the lane out of %d seen %s (want 0 of some)" % [far_on, far_seen, far_what])
	print("NOTRAFFIC: %s" % ("PASS" if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), "; ".join(failed)]))
	main.quit_quietly()
