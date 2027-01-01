extends Node
## Check: West Ox's bridge carries four lanes of traffic, two each way (NAM-174; walaby, 2026-12-27: "the one
## bridge is four lanes wide"). On region.json, Main Street over the river, x -8550 to -8050 at z 7950.
##     tools/four_lanes.tscn -- --host --map=base:region  (no window; a guest beside it: --fourlanes=guest)
##     ... --fourlanes-break=two                          the bridge back to two lanes: must FAIL, the guest's log too
##     ... --fourlanes-break=touch                        a third car put down with its nose in the first one's tail: must FAIL
##     ... --traffic-break=merge                          cars out of two lanes into one blind to each other, as before: must FAIL
##     ... --fourlanes-break=paint                        the lines between the lanes left out: must FAIL
## It asks:
##   road     the bridge's way has four lanes of 3.5 m from kerb to kerb with no shoulder left, a line painted
##            between the two lanes each way, a sidewalk each side, and at its west end its lanes run on into
##            West Ox's Main Street without a step to the side;
##   east, west   two cars side by side are driven over the whole bridge by the town's own drivers while two more
##            come the other way: the pair get PAST m past the far end and the other two to the bridge's end within SECS, each in its own lane on
##            the deck (LANE_OFF at most from its middle), at the deck's height, and no two cars' outlines meet, on the
##            deck or where the two lanes become one past Water Street;
##   merge    eight pairs side by side, twice over, go through the lights at Water Street into the one lane beyond, buses among them,
##            seven turn off there by each corner, a car just behind a bus among them, and four come up to a car standing past the lights; no two outlines meet, and all get through;
##   town     the town's own traffic, put on by the game, uses each of the four lanes of the deck, and nobody stands
##            STUCK s on it;
##   guest    (the guest's log) a guest on the bridge's sidewalk sees cars moving along each of the four lanes at the
##            deck's height.
## Ends FOURLANES: PASS or FAIL; the guest FOURLANES guest: PASS or FAIL.

const WAY := "west_ox_bridge"
const MAIN_STREET := "west_ox_main"
const LANES := 4
const MID := Vector3(-8250.0, 29.5, 7959.3)     # on the south sidewalk, over the river
const PAST := 60.0               # past Water Street, where the two lanes each way become one
const SECS := 150.0
const MERGES := [["base:sedan", "base:sedan", 0.0], ["base:sedan", "base:sedan", 2.0], ["base:sedan", "base:sedan", -2.0], ["base:van", "base:pickup", 0.0], ["base:pickup", "base:van", 3.0],
	["base:bus", "base:sedan", 0.0], ["base:sedan", "base:bus", 0.0], ["base:bus", "base:sedan", 4.0]]
const TURNS := [["base:sedan", "base:sedan", 0.0], ["base:sedan", "base:sedan", 2.0], ["base:sedan", "base:sedan", -2.0], ["base:bus", "base:sedan", 0.0], ["base:van", "base:bus", 0.0],
	["base:bus", "base:sedan", 2.5], ["base:sedan", "base:bus", -2.5]]      # (the last two: a car 2.5 m behind a bus, in either lane; a long vehicle gets on with its turn later than a car)
const QUEUES := [["base:sedan", "base:sedan", 0.0], ["base:sedan", "base:sedan", 3.0], ["base:bus", "base:sedan", 0.0], ["base:van", "base:pickup", -3.0]]
const QUEUE_AT := 30.0            # metres past Water Street's middle a car stands
const QUEUE_SECS := 25.0
const TOUCH := 0.2                # metres between two outlines: two cars that bump come to rest a centimetre or so apart
const LANE_OFF := 1.0             # a sedan is 1.8 m wide in a lane of 3.5: this far off it still does not reach the next lane
const HEIGHT := 1.5
const NEAR_ENDS := 12.0           # a stretch's first and last metres are not looked at (bridges.gd's own rule)
const ONCOMING := 130.0           # the other pair is put down this far ahead
const TOWN_SECS := 300.0
const GUEST_SECS := 420.0
const STUCK := 20.0

var main: Node
var me: Node3D
var city: Node
var ambient: Node
var way: Dictionary = {}
var clock := 0.0
var fault := ""
var _hold := Vector3.INF
var _fails: Array = []


func _ready() -> void:
	main = get_parent()
	_run()


func _run() -> void:
	var guest := OS.get_cmdline_user_args().has("--fourlanes=guest")
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fourlanes-break="):
			fault = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	if main.map_id == "base:region" and city.ways != null:
		for w: Dictionary in city.ways.list:
			if w["name"] == WAY:
				way = w
		if way.is_empty():             # (the map before NAM-174, for this check to fail on: the bridge was the west end of Oxgate's two-lane road)
			for w: Dictionary in city.ways.list:
				if w["name"] == "row_5_1":
					way = w.duplicate()
					way["keys"] = w["keys"].filter(func(k: Vector2i) -> bool: return city.corner_flat(k).x < -8049.0)
	if guest:
		await _guest()
		return
	if way.is_empty():
		print("FOURLANES road: FAIL: no such bridge on %s" % main.map_id)
		print("FOURLANES: FAIL (road)")
		get_tree().quit(1)
		return
	if fault == "two":
		way["lanes"] = 2
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	if OS.get_cmdline_user_args().has("--fourlanes-only=merge"):      # (for working on it: never a pass of the whole)
		await _merge(way["keys"])
		print("FOURLANES: FAIL (only the merge was asked for)")
		get_tree().quit(1)
		return
	_road()
	await _pair("east", way["keys"])
	var other: Array = way["keys"].duplicate()
	other.reverse()
	await _pair("west", other)
	if fault == "":                   # (the made faults are in the road and the pairs; the merge has its own, --traffic-break=merge)
		await _merge(way["keys"])
	await _town()
	print("FOURLANES: %s" % ("PASS" if _fails.is_empty() else "FAIL (%s)" % ", ".join(_fails)))
	get_tree().quit(0 if _fails.is_empty() else 1)


func _physics_process(delta: float) -> void:
	clock += delta
	if _hold != Vector3.INF and me != null:
		me.global_position = _hold
		if me.get("velocity") != null:
			me.velocity = Vector3.ZERO


func _say(name: String, ok: bool, what: String) -> void:
	print("FOURLANES %s: %s: %s" % [name, "ok" if ok else "FAIL", what])
	if not ok:
		_fails.append(name)


## The road as the map and its look give it.
func _road() -> void:
	var keys: Array = way["keys"]
	var deck := 0
	while deck < keys.size() - 2 and not city.ways.is_deck(keys[deck], keys[deck + 1]):
		deck += 1
	var look: Dictionary = city.ways.look_of(city.ways.look_name_at(keys[deck], keys[deck + 1]))
	var shoulder: float = city.ways.shoulder_of(way, look)
	var wide: float = float(way["width"]) + 2.0 * shoulder
	var kerb: Dictionary = look.get("kerb", {})
	var lines: Array = []
	for paint: Dictionary in look.get("paint", []):
		if paint.get("at") == "lanes" and fault != "paint":
			lines = city.ways.paint_lines(way, paint)
	lines.sort()
	var step := INF                   # each lane's middle on the bridge and on Main Street west of it
	for w: Dictionary in city.ways.list:
		if w["name"] == MAIN_STREET and w["lanes"] == way["lanes"]:
			step = 0.0
			for lane in LANES / 2:
				step = maxf(step, absf(city.ways.lane_offset(w, lane) - city.ways.lane_offset(way, lane)))
	_say("road", way["lanes"] == LANES and absf(wide - 14.0) < 0.01 and shoulder < 0.01 and lines == [-3.5, 3.5] and float(kerb.get("pavement", 0.0)) >= 3.0 and step < 0.01,
		"%d lanes in %.1f m from kerb to kerb, %.1f m of it shoulder; lines between lanes at %s; a sidewalk of %.1f m each side; its lanes are %.2f m aside of Main Street's" % [way["lanes"], wide, 2.0 * shoulder, lines, float(kerb.get("pavement", 0.0)), step])


## The junctions a car passes along `keys`, with the road straight on before and after them.
func _route(keys: Array) -> Array:
	return [_straight(keys[1], keys[0])] + keys + [_straight(keys[-2], keys[-1])]


func _straight(a: Vector2i, b: Vector2i) -> Vector2i:
	var ahead: Vector2 = (city.corner_flat(b) - city.corner_flat(a)).normalized()
	var best := a
	var most := 0.5
	for n: Vector2i in city.arms(b):
		var dot: float = (city.corner_flat(n) - city.corner_flat(b)).normalized().dot(ahead)
		if n != a and dot > most:
			most = dot
			best = n
	return best


## A car of the town's traffic, `at` metres along the route from its second place (the bridge's first), in `lane`.
func _put(route: Array, at: float, lane: int, colour: String, kind := "base:sedan") -> Dictionary:
	var n := 1
	while n < route.size() - 2 and at > city.ways.length(route[n], route[n + 1]):
		at -= city.ways.length(route[n], route[n + 1])
		n += 1
	var a: Vector2i = route[n]
	var b: Vector2i = route[n + 1]
	var flat: Vector3 = ((city.corner_pos(b) - city.corner_pos(a)) * Vector3(1, 0, 1)).normalized()
	var spot: Vector3 = city.corner_pos(a) * Vector3(1, 0, 1) + flat * at + ambient._right(flat) * ambient._lane_off(city, a, b, lane)
	spot.y = city.road_height(a, b, spot.x, spot.z) + 0.08
	var node: Node = main.spawn_entity({"id": kind, "xform": Transform3D(Basis.looking_at(-flat, Vector3.UP), spot), "color": colour, "transient": true})
	if node == null:
		return {}
	node.autopilot = true
	node.linear_velocity = flat * ambient.CAR_STARTS_AT
	var car := {"node": node, "a": a, "b": b, "next": route[mini(n + 2, route.size() - 1)], "from": spot, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": lane}
	car.merge(ambient._new_driver(node))
	ambient.cars.insert(0, car)
	return car


## Two cars side by side over the bridge along `keys`, two more coming the other way.
func _pair(name: String, keys: Array) -> void:
	for c: Dictionary in ambient.cars.duplicate():
		if is_instance_valid(c["node"]):
			c["node"].queue_free()
	ambient.cars.clear()
	var route := _route(keys)
	var back := route.duplicate()
	back.reverse()
	var start: Vector2 = city.corner_flat(keys[0])
	var along: Vector2 = (city.corner_flat(keys[-1]) - start).normalized()
	var side := Vector2(-along.y, along.x)
	var length: float = start.distance_to(city.corner_flat(keys[-1]))
	_hold_over(start + along * 20.0 + side * 25.0)
	await _settled()
	var pair: Array = []
	for lane in LANES / 2:
		pair.append(_put(route, 15.0, lane, "#c04030"))
	var tail: Array = [_put(route, 12.0, 0, "#40a040")] if fault == "touch" else []       # (its nose 1.2 m inside the first car's tail)
	var others: Array = []
	for lane in LANES / 2:
		others.append(_put(back, length - ONCOMING, lane, "#3050c0"))
	if pair.has({}) or others.has({}):
		_say(name, false, "a car could not be put down")
		return
	# These four and no more, and no fewer: the town's count is the mean of what every player's district asks for, and a guest may stand in a quiet one.
	var crowd_was: bool = ambient.crowd_old
	var hours_was: bool = ambient.hours_flat
	ambient.crowd_old = true
	ambient.hours_flat = true
	# The pairs part: nobody is taken off for being far from the player.
	var gone_was: float = ambient.reach["gone"]
	ambient.reach["gone"] = 600.0
	# And none of the far crowd's drawn cars is made a real one: the town lets those go over its count, then takes off any car to be right again.
	var extra_was = ambient.reach.get("hand_extra", 4)
	ambient.reach["hand_extra"] = -100
	Rules.set_value("base:traffic", 4 + tail.size())
	var handed: int = int(ambient.stats.get("handed_over", 0))
	var done := {}
	var worst := 0.0
	var off_deck := ""
	var nearest := INF                # between two cars' outlines, seen from above: below 0 they are in one another
	var nearest_at := Vector3.ZERO
	var back_over := {}
	var looks := 0
	var lanes_seen := {}
	var lost := ""
	var t0 := clock
	while clock - t0 < SECS and (done.size() < pair.size() or back_over.size() < others.size()) and lost == "":
		await get_tree().physics_frame
		var least := INF          # the first and the last of the cars still on their way: the player stays half way between, as a car goes
		var most := -INF          # with its square when that is put away, some 200 m from every player
		for half: Array in [[pair, route, done, "the car"], [others, back, back_over, "the oncoming car"]]:
			for i in half[0].size():
				var c: Dictionary = half[0][i]
				if not is_instance_valid(c["node"]) or not ambient.cars.has(c):
					if not half[2].has(i):
						lost = "%s in lane %d was taken off the road %.0f s after at %s, %s (the last taken: %s; the player over %s; the town had %d cars of the %s it wanted, %d made real from afar)" % [half[3], i, clock - t0, c.get("was"), "its body gone" if not is_instance_valid(c["node"]) else "a wreck" if c["node"].wrecked else "its body still there, driver %s" % c["node"].driver_id, ambient.gone_log.slice(-3), _hold.round(), ambient.cars.size(), ambient.stats.get("cars_wanted"), int(ambient.stats.get("handed_over", 0)) - handed]
					continue
				_steer(c, half[1])
				var p: Vector3 = c["node"].global_position
				c["was"] = p.round()
				var f := Vector2(p.x, p.z)
				var gone := (f - start).dot(along)
				if not half[2].has(i) and (gone > length + PAST if half[0] == pair else gone < NEAR_ENDS):
					half[2][i] = clock - t0
				if not half[2].has(i):
					least = minf(least, gone)
					most = maxf(most, gone)
		if least <= most:
			_hold_over(start + along * (least + most) / 2.0 + side * 25.0)
		var bodies: Array = []
		for c: Dictionary in pair + others + tail:
			if not is_instance_valid(c["node"]):
				continue
			var v: Node3D = c["node"]
			bodies.append(v)
			if c["a"] == c["b"] or not city.ways.is_deck(c["a"], c["b"]):
				continue
			var fa: Vector2 = city.corner_flat(c["a"])
			var fb: Vector2 = city.corner_flat(c["b"])
			var dn := (fb - fa).normalized()
			var f := Vector2(v.global_position.x, v.global_position.z)
			var on := (f - fa).dot(dn)
			if on < 0.0 or on > fa.distance_to(fb):
				continue
			var up: float = v.global_position.y - city.ways.height_on(c["a"], c["b"], f.x, f.y)
			if absf(up) > HEIGHT and off_deck == "":
				off_deck = "%.1f m from the deck's height at %s" % [up, v.global_position.round()]
			if on > NEAR_ENDS and on < fa.distance_to(fb) - NEAR_ENDS:
				var across := (f - fa).dot(Vector2(-dn.y, dn.x))
				worst = maxf(worst, absf(across - ambient._lane_off(city, c["a"], c["b"], c["lane"])))
				lanes_seen[_lane_at(f)] = true
				looks += 1
		for i in bodies.size():
			for j in range(i + 1, bodies.size()):
				var gap := _gap(bodies[i], bodies[j])
				if gap < nearest:
					nearest = gap
					nearest_at = bodies[i].global_position
	Rules.set_value("base:traffic", 0)
	ambient.crowd_old = crowd_was
	ambient.hours_flat = hours_was
	ambient.reach["gone"] = gone_was
	ambient.reach["hand_extra"] = extra_was
	_say(name, lost == "" and done.size() == pair.size() and back_over.size() == others.size() and looks > 0 and worst <= LANE_OFF and off_deck == "" and nearest > TOUCH and lanes_seen.size() == LANES,
		"%d of 2 cars side by side got %.0f m past the far end (%s)%s; %d of the 2 coming the other way got to the bridge's end; %d looks on the deck, %d of its 4 lanes driven, at most %.2f m from a lane's middle; %s; the nearest two cars came %.2f m, side to side, at %s" % [done.size(), PAST, ", ".join(done.values().map(func(s): return "%.0f s" % s)), "" if lost == "" else "; " + lost, back_over.size(), looks, lanes_seen.size(), worst, "always at its height" if off_deck == "" else off_deck, nearest, nearest_at.round()])


## Where the four lanes become two, past Water Street's lights: pairs put down side by side before the lights, one level with
## the other or up to a length behind it, long vehicles among them, straight on, round each corner, and straight on into a queue:
## a car standing QUEUE_AT m past the lights for QUEUE_SECS. No two may touch, and both must get through.
func _merge(keys: Array) -> void:
	var at: Vector2i = keys[-1]
	var straight := _route(keys)
	var corner: Vector2 = city.corner_flat(at)
	var along: Vector2 = (corner - city.corner_flat(keys[0])).normalized()
	var length: float = corner.distance_to(city.corner_flat(keys[0]))
	var was := [ambient.crowd_old, ambient.hours_flat, ambient.reach.get("hand_extra", 4)]
	ambient.crowd_old = true
	ambient.hours_flat = true
	ambient.reach["hand_extra"] = -100
	_hold_over(corner + Vector2(-along.y, along.x) * 25.0 + along * 25.0)
	Rules.set_value("base:traffic", 0)
	_clear()
	await _settled()
	var runs: Array = []
	for pair: Array in MERGES + MERGES:          # (twice: the lights stand otherwise the second time)
		runs.append([pair, straight, "straight on", false])
	var turns := 0
	for n: Vector2i in city.arms(at):
		if n == keys[-2] or n == straight[-1]:
			continue
		turns += 1
		var way_round := "left" if along.cross((city.corner_flat(n) - corner).normalized()) < 0.0 else "right"
		for pair: Array in TURNS:
			runs.append([pair, keys + [n, _straight(at, n)], way_round, false])
	for pair: Array in QUEUES:
		runs.append([pair, straight, "into a queue", true])
	var touched: Array = []
	var late: Array = []
	var nearest := INF
	var level := 0
	var turned := 0                    # of those round a corner
	var turned_level := 0
	for run: Array in runs:
		_clear()
		await get_tree().physics_frame
		await get_tree().physics_frame
		var pair: Array = run[0]
		turned += 1 if run[2] in ["left", "right"] else 0
		var route: Array = run[1]
		var start_at: float = length - 45.0
		if route[0] == keys[0]:
			route = [straight[0]] + route       # (_put counts from the route's second place)
		var two: Array = [_put(route, start_at, 0, "#c04030", pair[0]), _put(route, start_at - float(pair[2]), 1, "#3050c0", pair[1])]
		var stood: Dictionary = _put(route, length + QUEUE_AT, 0, "#40a040") if run[3] else {}
		Rules.set_value("base:traffic", 3 if run[3] else 2)
		var name := "%s beside %s, %.0f m back, %s" % [pair[0].get_slice(":", 1), pair[1].get_slice(":", 1), pair[2], run[2]]
		var least := INF
		var least_at := ""
		var before := ""                   # the same where the two begin to let each other in (ambient.gd's MERGE_FROM)
		var met := ""                      # how the two stood to each other as the first of them reached the junction, and its light
		var t0 := clock
		var through := {}                  # (kept once it is so: the first drives on, and may be out of the game before the second has had its green)
		while clock - t0 < 60.0 + (QUEUE_SECS if run[3] else 0.0) and through.size() < 2:
			await get_tree().physics_frame
			var bodies: Array = []
			if not stood.is_empty() and is_instance_valid(stood["node"]):
				bodies.append(stood["node"])
				_steer(stood, route)
				if clock - t0 < QUEUE_SECS:
					stood["node"].linear_velocity = Vector3.ZERO
					stood["still"] = 0.0
					stood["back"] = 0.0
			for i in two.size():
				var c: Dictionary = two[i]
				if c.is_empty() or not is_instance_valid(c["node"]):
					continue
				bodies.append(c["node"])
				_steer(c, route)
				var f := Vector2(c["node"].global_position.x, c["node"].global_position.z)
				if c["a"] != route[route.find(at) - 1] and f.distance_to(corner) > 45.0 and (f - corner).dot((city.corner_flat(route[route.find(at) + 1]) - corner).normalized()) > 40.0:
					through[i] = true
			if met == "" and two.all(func(c: Dictionary) -> bool: return not c.is_empty() and is_instance_valid(c["node"])):
				var p: Array = two.map(func(c: Dictionary) -> float: return (Vector2(c["node"].global_position.x, c["node"].global_position.z) - corner).dot(along))
				var beside: bool = absf(p[0] - p[1]) < float(two[0]["half"]) + float(two[1]["half"])
				if before == "" and maxf(p[0], p[1]) > -ambient.MERGE_FROM:
					before = "side by side" if beside else "one behind the other"
					level += 1 if beside else 0
					turned_level += 1 if beside and run[2] in ["left", "right"] else 0
				if maxf(p[0], p[1]) > -5.0:
					met = "%s, %.1f m apart, light %s after %.0f s" % ["side by side" if beside else "one behind the other", absf(p[0] - p[1]), city.light_for(route[route.find(at) - 1], at), clock - t0]
			for i in bodies.size():
				for j in range(i + 1, bodies.size()):
					var gap := _gap(bodies[i], bodies[j])
					if gap < least:
						least = gap
						least_at = "(%s at %.1f m/s and %s at %.1f m/s, after %.1f s)" % [bodies[i].global_position.snapped(Vector3.ONE * 0.1), bodies[i].linear_velocity.length(), bodies[j].global_position.snapped(Vector3.ONE * 0.1), bodies[j].linear_velocity.length(), clock - t0]
		nearest = minf(nearest, least)
		print("FOURLANES merge: %s: %s %.0f m before, at the lights %s; nearest %.2f m %s; %d through in %.0f s" % [name, before, ambient.MERGE_FROM, met, least, least_at, through.size(), clock - t0])
		if least <= TOUCH:
			touched.append("%s: %.2f m" % [name, least])
		if through.size() < 2:
			late.append(name + "".join(two.map(func(c: Dictionary) -> String:
				if c.is_empty() or not is_instance_valid(c["node"]):
					return " [gone]"
				return " [%s, %.1f m/s, line '%s', light %s, held by %s, gives to %s, room %.1f, wait %.0f]" % [c["node"].global_position.round(), c["node"].linear_velocity.length(), c.get("line", ""), city.light_for(c["a"], c["b"]), c.get("q_by"), c.get("gives"), c.get("q_room", INF), c["wait"]])))
		Rules.set_value("base:traffic", 0)
	_clear()
	ambient.crowd_old = was[0]
	ambient.hours_flat = was[1]
	ambient.reach["hand_extra"] = was[2]
	_say("merge", touched.is_empty() and late.is_empty() and turns >= 2 and level >= runs.size() * 3 / 4 and turned_level >= turned * 3 / 4, "%d pairs out of two lanes into one at Water Street, round %d corners too, %d of them side by side as they came up to it (%d of the %d that turned): %d touched (%s), %d not through in time (%s); the nearest two came %.2f m, side to side" % [runs.size(), turns, level, turned_level, turned, touched.size(), "; ".join(touched), late.size(), "; ".join(late), nearest])


func _clear() -> void:
	for c: Dictionary in ambient.cars.duplicate():
		if is_instance_valid(c["node"]):
			c["node"].queue_free()
	ambient.cars.clear()


## The room between two cars' outlines on the ground, metres; below 0, how deep one is in the other.
func _gap(a: Node3D, b: Node3D) -> float:
	var halves: Array = []
	for v: Node3D in [a, b]:
		var size: Array = Mods.defs[v.def_id]["body"]
		halves.append(Vector2(float(size[0]) / 2.0, float(size[2]) / 2.0))
	var apart := Vector2(b.global_position.x - a.global_position.x, b.global_position.z - a.global_position.z)
	var most := -INF
	var axes: Array = []
	for v: Node3D in [a, b]:
		axes.append(Vector2(v.global_basis.x.x, v.global_basis.x.z).normalized())
		axes.append(Vector2(v.global_basis.z.x, v.global_basis.z.z).normalized())
	for axis: Vector2 in axes:
		var reach := 0.0
		for k in 2:
			reach += halves[k].x * absf(axis.dot(axes[2 * k])) + halves[k].y * absf(axis.dot(axes[2 * k + 1]))
		most = maxf(most, absf(apart.dot(axis)) - reach)
	return most


## Keep a car to its route: ambient.gd chooses the road after next only at the junction before.
func _steer(c: Dictionary, route: Array) -> void:
	var n := route.find(c["b"])
	if n >= 1 and n + 1 < route.size() and c["a"] == route[n - 1]:
		c["next"] = route[n + 1]


## Which of the four lanes a place on the bridge is in, from the north kerb (0) to the south (3); -1 for none.
func _lane_at(f: Vector2) -> int:
	var z := f.y - 7950.0
	return -1 if absf(z) >= 7.0 else int(floorf((z + 7.0) / 3.5))


## The game's own traffic.
func _town() -> void:
	_hold = MID
	await _settled()
	Rules.set_value("base:traffic", 30)
	var got := _watch()
	var still := {}
	var stuck := ""
	var guests: bool = main.players.get_child_count() > 1
	var t0 := clock
	while clock - t0 < TOWN_SECS and (_full(got).size() < LANES or guests or clock - t0 < 60.0):
		await get_tree().physics_frame
		_look(got)
		for c: Dictionary in ambient.cars:
			if not is_instance_valid(c["node"]) or not city.ways.is_deck(c["a"], c["b"]):
				continue
			var id: int = c["node"].get_instance_id()
			still[id] = float(still.get(id, 0.0)) + 1.0 / 60.0 if c["node"].linear_velocity.length() < 0.5 else 0.0
			if still[id] > STUCK and stuck == "":
				stuck = "a car stood %.0f s at %s" % [STUCK, c["node"].global_position.round()]
	_say("town", _full(got).size() == LANES and stuck == "", "the town's own cars drove %s in %.0f s; %s" % [_lanes_said(got), clock - t0, "none stood still" if stuck == "" else stuck])


func _guest() -> void:
	_hold = MID
	var got := _watch()
	var t0 := clock
	while clock - t0 < GUEST_SECS and _full(got).size() < LANES:
		await get_tree().physics_frame
		_look(got)
	var ok: bool = _full(got).size() == LANES and way.get("lanes", 0) == LANES and fault != "two"
	print("FOURLANES guest saw: %s: cars at the deck's height moving along %s" % ["ok" if ok else "FAIL", _lanes_said(got)])
	print("FOURLANES guest: %s" % ("PASS" if ok else "FAIL"))
	get_tree().quit(0 if ok else 1)


## Cars seen along each lane: a car counts once it has gone 20 m along the deck within one lane.
func _watch() -> Dictionary:
	return {"from": {}, "lanes": {}}


func _look(got: Dictionary) -> void:
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		var p := v.global_position
		if p.x < -8440.0 or p.x > -8070.0 or absf(p.z - 7950.0) > 7.0 or absf(p.y - 29.3) > HEIGHT:
			continue
		var lane := _lane_at(Vector2(p.x, p.z))
		var id := v.get_instance_id()
		var was: Array = got["from"].get(id, [-1, 0.0])
		if was[0] != lane:
			got["from"][id] = [lane, p.x]
		elif (p.x - float(was[1])) * (1.0 if lane >= 2 else -1.0) > 20.0:      # (east on the south half, west on the north: nobody drives on the left)
			got["lanes"].get_or_add(lane, {})[id] = true


func _full(got: Dictionary) -> Array:
	return got["lanes"].keys()


func _lanes_said(got: Dictionary) -> String:
	var out: Array = []
	for lane in LANES:
		out.append("%d" % (got["lanes"].get(lane, {}) as Dictionary).size())
	return "its lanes, north to south: %s cars" % ", ".join(out)


func _hold_over(at: Vector2) -> void:
	_hold = Vector3(at.x, maxf(city.height(at.x, at.y), 20.0) + 25.0, at.y)
	me.global_position = _hold


func _settled() -> void:
	var t := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - t < 40000:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout
