extends Node
## Development tool: traffic and people on a town's streets (item 102; Windows 84 (c), Windows 86).
## `--waytraffic` on its own drives the ways tool's made map (tools/way_traffic.gd); with
## `--town=<name>` it runs this instead, on base:region (or the map given with --map=):
##     -- --host --waytraffic --town=stanehollow     (needs no window; about three minutes)
##     ... --town-flags     the town's blocks lent with "pavement_ring": false (the PC's
##                          default for the town's scenes): people then walk only a block's
##                          own "paths" (base:terrace has them), and the ways' corners are the
##                          junctions' (tools/tighten.gd's overlap is 0)
##     ... --town-bare      no blocks lent: the town's own streets (Back Walls) are not
##                          there and nobody has a pavement, so "the route" and "people" must FAIL
##     ... --town-break=lane  a car is judged against the lane on the other side of its
##                          street: "to the cross" and "the strips" must FAIL
## Until the town's blocks are in the map (the PC's items 51 to 56), the four centre squares
## are lent a block (base:terrace), as the PC's trial did (Windows 86): a block on open country
## draws its own streets, and those four squares' streets are Back Walls.
## Verdicts:
##   1. the route: every stretch from the link's city end to Quarry Road's west end, to the
##      cross and once round Back Walls is a road a car may drive;
##   2. to the cross: a car on the link going towards the town is steered along that route
##      (the player kept beside it, since traffic lives only near a player) and reaches the
##      cross, never more than 1.6 m from the middle of its lane away from the junctions;
##   3. round Back Walls: the same car drives Back Walls' eight stretches in order;
##   4. the strips: every car seen in the town over the run keeps inside its road's width
##      and near its lane's middle, away from the junctions; a stretch that ends in nothing
##      (a dead end, where a car turns round) is counted apart and said, not judged;
##   5. people: people walk the town, and none of them steps into a carriageway.
## Ends with WAYTRAFFIC: PASS or WAYTRAFFIC: FAIL.

const VERDICTS := 5
const SIDE := 26.0
const LANE_ERR := 1.6
const END_CLEAR := 16.0          # metres from a junction where a car is turning, not judged on its lane
const TOWNS := {
	"stanehollow": {
		"lend": "base:terrace",
		"squares": [[71, 54], [72, 54], [71, 55], [72, 55]],
		"link": "quarry_town_link",          # its run starts at the town end
		"box": [6900.0, 5200.0, 7400.0, 5700.0],   # x0, z0, x1, z1: what counts as in the town
		"cross": [7150.0, 5450.0],
		# From the link's town end (Quarry Road's west end) along Quarry Road to Back Walls and
		# the cross, north to Back Walls, then once round it clockwise from the north arm.
		"streets": [[6950.0, 5450.0], [7050.0, 5450.0], [7150.0, 5450.0], [7150.0, 5350.0],
			[7250.0, 5350.0], [7250.0, 5450.0], [7250.0, 5550.0], [7150.0, 5550.0],
			[7050.0, 5550.0], [7050.0, 5450.0], [7050.0, 5350.0], [7150.0, 5350.0]],
		"ring_from": 3,                      # streets[3..11] are Back Walls, 8 stretches
	},
}

var main: Node
var city: Node
var ambient: Node
var me: Node3D
var town: Dictionary
var failed: Array = []
var said := 0
var clock := 0.0
var looking := false
var break_lane := false
var dead: Dictionary = {}       # the town's junctions with one road out: dead ends
var seg_list: Array = []         # the town's stretches: [a, b, half width]
var s := {"cars": {}, "car_steps": 0, "out": 0, "out_what": "", "widest": 0.0, "widest_what": "", "out_by": {}, "dead_steps": 0, "dead_out": 0, "dead_worst": 0.0, "dead_by": {},
	"walkers": {}, "walk_steps": 0, "in_road": 0, "in_road_what": "", "nearest": INF}


static func _args() -> Array:
	return Array(OS.get_cmdline_user_args())


static func _town_name() -> String:
	for a: String in _args():
		if a.begins_with("--town="):
			return a.get_slice("=", 1)
	return ""


## The map with the town's blocks lent (main.gd calls this before the city is built).
static func made_map(base: Dictionary) -> Dictionary:
	var t: Dictionary = TOWNS.get(_town_name(), {})
	if t.is_empty():
		push_error("WAYTRAFFIC: no town '%s' (known: %s)" % [_town_name(), TOWNS.keys()])
		return base
	if _args().has("--town-bare"):
		return base
	var id: String = t["lend"]
	if _args().has("--town-flags"):
		var blocks: Dictionary = Mods.data("blocks")
		if blocks.has(id):
			var flags: Dictionary = (blocks[id] as Dictionary).duplicate(true)
			flags["pavement_ring"] = false
			blocks[id + "_flags"] = flags
			id += "_flags"
	var m: Dictionary = base.duplicate(true)
	var cells: Array = m.get("cells", [])
	var taken := {}
	for c: Dictionary in cells:
		taken[Vector2i(int(c["at"][0]), int(c["at"][1]))] = true
	var lent: Array = []
	for q: Array in t["squares"]:
		if not taken.has(Vector2i(q[0], q[1])):
			cells.append({"at": [q[0], q[1]], "block": id})
			lent.append(q)
	m["cells"] = cells
	# (Since Windows 104 every square of Stanehollow has its own block, so nothing is lent: P35.)
	print("WAYTRAFFIC: %s lent on %s" % [id, lent] if not lent.is_empty() else "WAYTRAFFIC: nothing lent, the town's own blocks stand on %s" % [t["squares"]])
	return m


func run(m: Node) -> void:
	main = m
	town = TOWNS.get(_town_name(), {})
	break_lane = _args().has("--town-break=lane")
	if town.is_empty():
		print("WAYTRAFFIC: FAIL: no town '%s'" % _town_name())
		get_tree().quit(1)
		return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	var began := Time.get_ticks_msec()

	# 1. The route, as keys of the road net.
	var link: Dictionary = {}
	for way: Dictionary in city.ways.list:
		if way["name"] == town["link"]:
			link = way
	var route: Array = []
	var gaps: Array = []
	if link.is_empty():
		gaps.append("no way named %s" % town["link"])
	else:
		var keys: Array = link["keys"].duplicate()
		keys.reverse()                   # from the city's end to the town's
		route = keys.duplicate()
		var streets: Array = town["streets"]
		for n in range(1, streets.size()):
			var prev: Vector2i = route[-1]
			var nxt = _key_from(prev, Vector2(streets[n][0], streets[n][1]))
			if nxt == null:
				gaps.append("(%.0f, %.0f) to (%.0f, %.0f)" % [streets[n - 1][0], streets[n - 1][1], streets[n][0], streets[n][1]])
				break
			route.append(nxt)
		if city.corner_flat(keys[-1]).distance_to(Vector2(streets[0][0], streets[0][1])) > 1.0:
			gaps.append("the link ends at %s, not at Quarry Road's west end" % city.corner_flat(keys[-1]))
	var ring_at: int = (route.size() - (town["streets"].size() - int(town["ring_from"]))) if gaps.is_empty() else -1
	var cross_at: int = ring_at - 1
	_verdict("the route", gaps.is_empty(),
		("%d stretches from the link's city end at %s: %d of the link, 2 of Quarry Road to the cross, 1 north to Back Walls and 8 round it, each a road that may be driven that way" % [
			route.size() - 1, city.corner_flat(route[0]), link["keys"].size() - 1]) if gaps.is_empty() else "no road from " + "; ".join(gaps))
	_town_segments()

	# 2 and 3. A car on the link, sent to the cross and round Back Walls.
	var seen := {"p": -1, "to_cross": -1.0, "ring": 0, "lane_err": 0.0, "lane_what": "", "lost": "", "top": 0.0, "secs": 0.0}
	if gaps.is_empty():
		var city_end: Vector2 = city.corner_flat(route[0])
		var into: Vector2 = (city.corner_flat(route[2]) - city_end).normalized()
		var stand: Vector2 = city_end + into * 120.0 + Vector2(-into.y, into.x) * 30.0
		_put_me(Vector3(stand.x, 0.0, stand.y))
		await _settled(40.0)
		looking = true
		Rules.set_value("base:traffic", 10)
		var losses: Array = []
		for attempt in 4:      # (a car can be taken out of the traffic before it is far along: another is chosen, up to four)
			var car: Dictionary = {}
			Rules.set_value("base:traffic", 10)
			var waited := clock
			var link_n: int = link["keys"].size()
			while car.is_empty() and clock - waited < 120.0:
				await get_tree().physics_frame
				for c: Dictionary in ambient.cars:
					if not is_instance_valid(c["node"]):
						continue
					var ia := route.find(c["a"])
					var ib := route.find(c["b"])
					if ia >= 0 and ib == ia + 1 and ib < link_n and c["node"].global_position.distance_to(me.global_position) < 90.0:
						car = c
						seen["p"] = ib
						break
			if car.is_empty():
				seen["lost"] = "no car came along the link towards the town in 120 s"
			else:
				Rules.set_value("base:traffic", 6)
				var t0 := clock
				while clock - t0 < 420.0:
					await get_tree().physics_frame
					if not is_instance_valid(car["node"]) or not ambient.cars.has(car):
						seen["lost"] = "the car was taken out of the traffic between %s and %s (%s)" % [car.get("a"), car.get("b"),
							"its node gone" if not is_instance_valid(car["node"]) else ("wrecked" if car["node"].wrecked else ("taken by a player" if car["node"].driver_id != 0 else "idle %.0f s, ground under it loaded %s" % [car["idle"], city.is_loaded(city.cell_of(car["node"].global_position))]))]
						break
					var node: Node3D = car["node"]
					_follow(node)
					seen["top"] = maxf(seen["top"], node.linear_velocity.length())
					var p: int = seen["p"]
					if p + 1 < route.size() and car["a"] == route[p] and car["b"] == route[p + 1]:
						p += 1
						seen["p"] = p
						if p == cross_at + 1 and seen["to_cross"] < 0.0:
							seen["to_cross"] = clock - t0
						if p > ring_at:
							seen["ring"] = p - ring_at
					elif car["b"] != route[p]:
						seen["lost"] = "it left the route: on %s to %s, where the route went %s to %s" % [car["a"], car["b"], route[p - 1], route[p]]
						break
					if p == route.size() - 1:
						var at := Vector2(node.global_position.x, node.global_position.z)
						if at.distance_to(city.corner_flat(route[p])) < 12.0:
							seen["ring"] = route.size() - 1 - ring_at
							seen["secs"] = clock - t0
							break
					else:
						if car["b"] == route[p]:
							car["next"] = route[p + 1]
					var err := _lane_error(car)
					if err > seen["lane_err"]:
						seen["lane_err"] = err
						seen["lane_what"] = "from %s to %s, lane %d" % [car["a"], car["b"], car["lane"]]
				if seen["secs"] == 0.0:
					seen["secs"] = clock - t0
			if seen["lost"].begins_with("the car was taken out") and int(seen["p"]) < link["keys"].size() and attempt < 3:
				losses.append(seen["lost"])
				seen = {"p": -1, "to_cross": -1.0, "ring": 0, "lane_err": 0.0, "lane_what": "", "lost": "", "top": 0.0, "secs": 0.0}
				continue
			break
		if not losses.is_empty():
			print("WAYTRAFFIC cars lost on the link before this one: %s" % "; ".join(losses))
	_verdict("to the cross", seen["to_cross"] >= 0.0 and seen["lane_err"] < LANE_ERR,
		"a car on the link going towards the town was sent to the cross: %s; never more than %.2f m from the middle of its lane away from the junctions (%s); at most %.1f m/s%s" % [
			("it reached the cross %.0f s after it was chosen" % seen["to_cross"]) if seen["to_cross"] >= 0.0 else "it did not reach the cross",
			seen["lane_err"], seen["lane_what"], seen["top"], "; " + seen["lost"] if seen["lost"] != "" else ""])
	_verdict("round Back Walls", seen["ring"] == 8,
		"it then drove %d of Back Walls' 8 stretches in order, %.0f s in all%s" % [seen["ring"], seen["secs"], "; " + seen["lost"] if seen["lost"] != "" else ""])

	# 5. People: stand at the cross and let the town fill.
	Rules.set_value("base:traffic", 8)
	_put_me(Vector3(town["cross"][0] + 20.0, 0.0, town["cross"][1] + 20.0))
	await _settled(30.0)
	looking = true
	Rules.set_value("base:pedestrians", 24)
	var tp := clock
	while clock - tp < 50.0:
		await get_tree().physics_frame
	looking = false

	# 4. The strips, over the whole run.
	print("WAYTRAFFIC the strips, the furthest from its lane: %s; steps outside, by stretch: %s" % [s["widest_what"], s["out_by"]])
	print("WAYTRAFFIC dead ends (not judged): %d junctions of the town have one road out (%s); %d steps of cars on the stretches into them, %d of them outside the road's width or off the lane (by stretch: %s), at worst %.2f m" % [
		dead.size(), dead.keys(), s["dead_steps"], s["dead_out"], s["dead_by"], s["dead_worst"]])
	_verdict("the strips", s["car_steps"] > 1500 and s["out"] == 0 and s["cars"].size() >= 3,
		"%d cars were seen in the town over %d steps: %d steps with one outside its road's width or more than %.1f m from its lane's middle (away from the junctions)%s; the furthest from its lane's middle was %.2f m" % [
			s["cars"].size(), s["car_steps"], s["out"], LANE_ERR, " (the last: " + s["out_what"] + ")" if s["out_what"] != "" else "", s["widest"]])
	_verdict("people", s["walkers"].size() >= 4 and s["walk_steps"] > 2000 and s["in_road"] == 0,
		"%d people walked in the town over %d steps (%d pavement loops there); %d steps in a carriageway%s; the nearest any came to a road's middle line was %.1f m" % [
			s["walkers"].size(), s["walk_steps"], _town_loops(), s["in_road"], " (the last: " + s["in_road_what"] + ")" if s["in_road_what"] != "" else "", s["nearest"]])

	if said != VERDICTS:
		failed.append("%d verdicts given, %d expected" % [said, VERDICTS])
	print("WAYTRAFFIC %s took %.0f s (%.0f s of game time)" % [_town_name(), (Time.get_ticks_msec() - began) / 1000.0, clock])
	print("WAYTRAFFIC: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


func _physics_process(delta: float) -> void:
	clock += delta
	if looking:
		_look()


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("WAYTRAFFIC %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


func _in_town(p: Vector2) -> bool:
	var b: Array = town["box"]
	return p.x > b[0] and p.x < b[2] and p.y > b[1] and p.y < b[3]


## The roads of the town: every stretch with both ends in its box, with its half width.
func _town_segments() -> void:
	seg_list.clear()
	dead.clear()
	for a: Vector2i in city.roads:
		if not _in_town(city.corner_flat(a)):
			continue
		if city.arms(a).size() == 1:
			dead[a] = true
		for b: Vector2i in city.roads[a]:
			if not _in_town(city.corner_flat(b)):
				continue
			var w = city.way_of(a, b)
			seg_list.append([a, b, float(w["width"]) * 0.5 if w != null else city.ROAD_HALF])


func _town_loops() -> int:
	var n := 0
	for loop: Array in city.pavement_loops():
		if _in_town(Vector2(loop[0].x, loop[0].z)):
			n += 1
	return n


func _look() -> void:
	for c: Dictionary in ambient.cars:
		var v: Node3D = c["node"]
		if not is_instance_valid(v):
			continue
		var p := Vector2(v.global_position.x, v.global_position.z)
		if not _in_town(p):
			continue
		var fa: Vector2 = city.corner_flat(c["a"])
		var fb: Vector2 = city.corner_flat(c["b"])
		var dn := (fb - fa).normalized()
		var along := (p - fa).dot(dn)
		if along < END_CLEAR or along > fa.distance_to(fb) - END_CLEAR or c["dodge"] > 0.0 or c["back"] > 0.0:
			continue
		s["cars"][v.get_instance_id()] = true
		s["car_steps"] += 1
		var aside := (p - fa).dot(Vector2(-dn.y, dn.x))
		var w = city.way_of(c["a"], c["b"])
		var half: float = float(w["width"]) * 0.5 if w != null else city.ROAD_HALF
		var err := _lane_error(c)
		if dead.has(c["a"]) or dead.has(c["b"]):
			s["dead_steps"] += 1
			s["dead_worst"] = maxf(s["dead_worst"], maxf(err, absf(aside) - half))
			if absf(aside) > half or err > LANE_ERR:
				s["dead_out"] += 1
				var dw := "%s>%s" % [c["a"], c["b"]]
				s["dead_by"][dw] = int(s["dead_by"].get(dw, 0)) + 1
			continue
		if err > s["widest"]:
			s["widest"] = err
			s["widest_what"] = "%s at %s, %.1f m right of the middle of %s to %s (%s, half width %.1f), lane %d, %.1f m/s, line '%s'" % [v.def_id, p.round(), aside, c["a"], c["b"], w["name"] if w != null else "a street of the squares", half, c["lane"], v.linear_velocity.length(), c["line"]]
		if absf(aside) > half or err > LANE_ERR:
			var where := "%s>%s" % [c["a"], c["b"]]
			s["out_by"][where] = int(s["out_by"].get(where, 0)) + 1
			s["out"] += 1
			s["out_what"] = "%s at %s, %.1f m right of the middle of %s to %s (half width %.1f), %.2f m off its lane" % [v.def_id, p.round(), aside, c["a"], c["b"], half, err]
	for wk: Dictionary in ambient.walkers:
		var n: Node3D = wk["node"]
		if not is_instance_valid(n):
			continue
		var p := Vector2(n.global_position.x, n.global_position.z)
		if not _in_town(p):
			continue
		s["walkers"][n.get_instance_id()] = true
		s["walk_steps"] += 1
		for sg: Array in seg_list:
			var a: Vector2 = city.corner_flat(sg[0])
			var b: Vector2 = city.corner_flat(sg[1])
			var d := p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b))
			s["nearest"] = minf(s["nearest"], d)
			if d < float(sg[2]):
				s["in_road"] += 1
				s["in_road_what"] = "at %s, %.1f m from the middle of %s to %s (half width %.1f)" % [p.round(), d, sg[0], sg[1], sg[2]]
				break


## How far a car is from the middle of its lane (0 near a junction, where it is turning).
func _lane_error(c: Dictionary) -> float:
	var fa: Vector2 = city.corner_flat(c["a"])
	var fb: Vector2 = city.corner_flat(c["b"])
	var dn := (fb - fa).normalized()
	var p := Vector2(c["node"].global_position.x, c["node"].global_position.z)
	var along := (p - fa).dot(dn)
	if along < END_CLEAR or along > fa.distance_to(fb) - END_CLEAR or c["dodge"] > 0.0 or c["back"] > 0.0:
		return 0.0
	var want: float = ambient._lane_off(city, c["a"], c["b"], c["lane"])
	if break_lane:
		want = -want                     # (--town-break=lane: judged against the other side's lane)
	return absf((p - fa).dot(Vector2(-dn.y, dn.x)) - want)


## The road key at a place that a car may drive to from `from`, or null.
func _key_from(from: Vector2i, at: Vector2):
	for k: Vector2i in city.roads.get(from, []):
		if city.corner_flat(k).distance_to(at) < 1.0:
			return k
	return null


func _put_me(at: Vector3) -> void:
	me.global_position = Vector3(at.x, city.height(at.x, at.z) + 1.0, at.z)
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


var _moved_at := -1.0

func _follow(car: Node3D) -> void:
	if clock - _moved_at < 0.5:
		return
	_moved_at = clock
	var right: Vector3 = (-car.global_basis.x * Vector3(1, 0, 1)).normalized()
	_put_me(car.global_position + right * SIDE)


func _settled(most: float) -> void:
	var t := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - t < most * 1000.0:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout
