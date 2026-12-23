extends Node
## Check (item 837): a way the map marks "traffic": false stays free of everyday cars.
##     -- --port=24631 --host --notraffic          (headless; ends NOTRAFFIC: PASS or FAIL; about 6 minutes)
##     -- ... --notraffic-old     the break: ways.gd does not read the word (must FAIL)
## Runs on the ways tool's map (tools/ways.gd) with its country "lane" marked "traffic": false, a road
## that leaves the ring. Verdicts:
##   marked:  the lane's stretches are all shut both ways (city.traffic_closed), the ring's are not,
##            and city.traffic_closures is empty (the word is the map's, not the rule's);
##   route:   every stretch of the lane is still in city.roads both ways, so a player's or the police's route may use it;
##   closures: a rule's closure (city.traffic_closures) on the ring, then one on the lane, then all cleared:
##            the lane stays shut throughout, the ring's stretch opens again;
##   ring:    the same everyday car moved 30 m or more along the ring beside it, near and far alike
##            (a still car, or one far car sampled again and again, proves nothing);
##   near:    for 300 s (a third with no closure, a third with one on the far side of the ring, a third cleared),
##            no near car (ambient.gd) is more than 40 m along the lane, and none turned in;
##   far:     over the same 300 s, no far stand-in car (core/far_crowd.gd) is drawn on the lane;
##   drive:   then a player in a sedan drives from the ring 400 m into the lane and back out to the ring.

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
	var linked := 0
	for id: int in lane["segs"]:
		var k: Array = city.ways.seg_keys[id]
		if city.roads.get(k[0], []).has(k[1]) and city.roads.get(k[1], []).has(k[0]):
			linked += 1
	_check(linked == lane["segs"].size() and linked > 0, "route: %d of the lane's %d stretches are in city.roads both ways (a player's route may use them)" % [linked, lane["segs"].size()])
	var ring_pts: Array = []
	for id: int in ring["segs"]:
		var k: Array = city.ways.seg_keys[id]
		ring_pts.append([city.corner_pos(k[0]), city.corner_pos(k[1])])
	# A rule's closures come and go while the game runs; the map's word must outlast them.
	var lane_k: Array = city.ways.seg_keys[lane["segs"][1]]
	var far_ring: int = (36 + ring["segs"].size() / 2) % ring["segs"].size()
	var ring_k: Array = city.ways.seg_keys[ring["segs"][far_ring]]
	var ring_close := Vector4i(ring_k[0].x, ring_k[0].y, ring_k[1].x, ring_k[1].y)
	city.traffic_closures[ring_close] = true
	var with_ring: bool = city.traffic_closed(ring_k[0], ring_k[1]) and _lane_shut(lane)
	city.traffic_closures[Vector4i(lane_k[0].x, lane_k[0].y, lane_k[1].x, lane_k[1].y)] = true
	var with_lane: bool = _lane_shut(lane)
	city.traffic_closures.clear()
	var cleared: bool = _lane_shut(lane) and not city.traffic_closed(ring_k[0], ring_k[1])
	_check(with_ring and with_lane and cleared, "closures: the lane shut with a ring closure (%s), with a lane closure (%s), and after both are cleared, with the ring open again (%s)" % [with_ring, with_lane, cleared])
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
	var ring_first := {}         # near car's id -> where it was first seen on the ring
	var ring_moved := 0.0
	var far_first := {}          # far car ("lane number") -> where it was first drawn on the ring
	var far_moved := 0.0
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
		if clock >= SECS / 3.0 and clock < SECS * 2.0 / 3.0:
			city.traffic_closures[ring_close] = true      # an unrelated closure, on the ring's far side
		elif not city.traffic_closures.is_empty():
			city.traffic_closures.clear()
		me.global_position = Vector3(spot.x, me.global_position.y, spot.z)
		for c: Dictionary in ambient.cars:
			if not is_instance_valid(c["node"]):
				continue
			var p: Vector3 = c["node"].global_position
			if c["a"] in ring["keys"] and c["b"] in ring["keys"]:
				var id: int = c["node"].get_instance_id()
				if not ring_first.has(id):
					ring_first[id] = p
				ring_moved = maxf(ring_moved, _flat(p - ring_first[id]))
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
				for s: Array in ring_pts:
					if _dist(p, s[0], s[1]) < 16.0:
						var key := parts[1] + " " + parts[2]
						if not far_first.has(key):
							far_first[key] = p
						far_moved = maxf(far_moved, _flat(p - far_first[key]))
						break
				if (p - Vector3(start.x, 0.0, start.z)).length() < KEEP:
					continue
				for s: Array in pts:
					if _dist(p, s[0], s[1]) < ON:
						far_on += 1
						far_what = "at (%.0f, %.0f)" % [p.x, p.z]
						break
	city.traffic_closures.clear()
	_check(ring_moved >= 30.0 and far_moved >= 30.0, "ring: one near car moved %.0f m along the ring, one far car %.0f m (want 30 m each)" % [ring_moved, far_moved])
	_check(near_on == 0, "near: %d car-steps on the lane or routed onto it in %.0f s %s (want 0)" % [near_on, SECS, near_what])
	_check(far_seen > 0 and far_on == 0, "far: %d far cars drawn on the lane out of %d seen %s (want 0 of some)" % [far_on, far_seen, far_what])
	await _drive(me, lane)
	print("NOTRAFFIC: %s" % ("PASS" if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), "; ".join(failed)]))
	main.quit_quietly()


func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


func _lane_shut(lane: Dictionary) -> bool:
	for id: int in lane["segs"]:
		var k: Array = city.ways.seg_keys[id]
		if not (city.traffic_closed(k[0], k[1]) and city.traffic_closed(k[1], k[0])):
			return false
	return true


## The player in a sedan, from the ring's end of the lane 400 m along it and back, steered as a
## player steers (player.gd's auto_drive stands for the keys): the map's word keeps everyday cars off, not them.
func _drive(me: Node3D, lane: Dictionary) -> void:
	var keys: Array = lane["keys"]
	var go: Array = []
	for n in range(1, 5):
		go.append(city.corner_pos(keys[n]))
	var back: Array = [city.corner_pos(keys[3]), city.corner_pos(keys[2]), city.corner_pos(keys[1]), city.corner_pos(keys[0])]
	var from: Vector3 = city.corner_pos(keys[0])
	var dir: Vector3 = ((go[0] - from) * Vector3(1, 0, 1)).normalized()
	var at: Vector3 = from + dir * 30.0
	at.y = city.height(at.x, at.z) + 0.8
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), at), "transient": true})
	me.global_position = at + dir.cross(Vector3.UP) * 4.0 + Vector3.UP
	await get_tree().create_timer(1.0).timeout
	if car == null:
		_check(false, "drive: a sedan to drive")
		return
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(1.0).timeout
	if me.vehicle != car:
		_check(false, "drive: the player got in the sedan")
		return
	var deepest := 0.0
	var off := 0.0
	var reached := false
	var home := false
	var t := 0.0
	var aim: Array = go + back
	var i := 0
	while t < 150.0 and not home:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var p: Vector3 = car.global_position
		var to: Vector3 = (aim[i] - p) * Vector3(1, 0, 1)
		if to.length() < (25.0 if i == go.size() - 1 else 12.0) and i < aim.size() - 1:
			i += 1
			continue
		var fwd: Vector3 = (car.global_basis.z * Vector3(1, 0, 1)).normalized()
		var bend := atan2(to.dot(Vector3.UP.cross(fwd)), to.dot(fwd))
		var speed: float = (car.linear_velocity * Vector3(1, 0, 1)).length()
		var want := 14.0 if absf(bend) < 0.4 else 6.0
		me.auto_drive = Vector3(1.0 if speed < want else 0.0, clampf(bend * 2.0, -1.0, 1.0), 0.0 if speed < want + 3.0 else 0.6)
		deepest = maxf(deepest, (p - from).dot(dir))
		if not reached:
			var near := INF
			for n in 4:
				near = minf(near, _dist(p, city.corner_pos(keys[n]), city.corner_pos(keys[n + 1])))
			off = maxf(off, near)
		reached = reached or (p - go[-1]).length() < 25.0
		home = reached and _flat(p - from) < 15.0
	me.auto_drive = null
	_check(reached and home and off < 10.0, "drive: the player drove %.0f m into the lane, reached its 400 m place (%s), kept within %.1f m of its middle going (want under 10), and came back to the ring (%s) in %.0f s" % [deepest, reached, off, home, t])
