extends Node
## Development tool: ways, the roads that can lie anywhere on the map (core/ways.gd).
##     -- --host --ways        (needs no window; under a minute)
## It runs on a map of its own, made here and not in any file: 6 km of open country round
## a town of 36 blocks, with a ring motorway, an avenue that leaves the town's corner on
## the diagonal and crosses the ring on a bridge, a ramp off the ring and one onto it (each
## one way), and a country road that ends nowhere. It checks that the runs become
## junctions with places, that one-way stretches are kept to, that the route finder and
## on_road() use them, that the land under a way is level across and a straight slope
## along, that what is built is where the form says (the ground under the strip, the deck
## of the bridge solid by itself), that the pieces handed to whatever draws roads add up
## to the whole road, that the one crossing without a meeting is found, and that the map
## draws them, and that no scattered tree stands on or beside a way. Last it reads the ways of every installed map that has any, and says what
## it finds in them. It ends with WAYS: PASS or WAYS: FAIL.
##
## On another map:   -- --host --ways --map=base:region
## Three verdicts are about the made map's own roads and are skipped, with a line saying
## why (the route, on_road, on the deck). The other ten are asked of whatever ways the map
## has: read without a fault, every place where the map gave it, one-way stretches kept
## to, the land under every stretch level across, the pieces adding up, every crossing
## without a meeting at least 5 m apart in height (a bridge), every deck solid along its
## length and the ground under the strip near the start where the form says, the map
## drawing every stretch, no scattered tree on or beside a way, lights of three phases at
## every six-arm corner (a way through a crossing of two streets), and every installed map read.

const Ways := preload("res://core/ways.gd")

const REACH := 30            # the map is this many squares each way from the middle
const TOWN := ["HHSSHH", "HPSSOH", "SSCKSS", "SSEASS", "HOSSPH", "HHSSHH"]      # in the base map's own legend
const RING := 1200.0         # the ring's radius, round (0, 0)
const RING_PLACES := 72
const DIAG := Vector2(0.70710678, 0.70710678)
const CORNER := Vector2(250.0, 250.0)      # the town's south-east corner, a corner of the squares: [3, 3]
const BRIDGE_UP := 9.0       # the avenue's deck is this far above the land where it crosses the ring
const VERDICTS := 16
const OWN_NAME := "Ways (the ways tool's own map)"
const ANY_VERDICTS := 11     # on a map not its own (see _any_map)
const CLEAR := 5.0           # a crossing without a meeting must be at least this far apart in height
const CORNER_DECK := 707.1068     # the avenue's bank top, this far along it, is on the corner [8, 8] (item 12)
const DECK_GROUP := 600.0    # on another map, decks within this of a group's first are built and looked at together ("built")
const DECK_WAIT := 60.0      # seconds a group's squares may take to be built
# How far a deck's top may be from the way's own height at any of the three rays across it. The slab is the
# hull of its two end cross-sections, so on a curved, wide way (the ring, 25 m) its outer edge rides a few cm
# off the centre line's height (3.5 cm at 12.5 m across, ring at (-1695.7, 932.1); the middle and the far edge
# are within 3 mm). A real fault (a deck a step high or low, a missing slab) is metres or at least 10 cm.
const DECK_OFF_MAX := 0.05
const RING_BEND := 30.0      # degrees a roundabout's ring may turn at one place, as tools/check_ways.py allows it: a ring of 12 straights ("the pieces")
const SEAM_NUDGE := 0.02     # a deck ray that misses is cast again this far before and after it along the way ("built")


var main: Node
var me: Node3D
var city: Node
var failed: Array = []
var said := 0


## The map this tool runs on, made from the game's own (for its colours, legend and street furniture).
static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = base.duplicate(true)
	for key in ["roads", "main_roads", "waters", "cells", "traffic_lights"]:
		m.erase(key)
	m["name"] = OWN_NAME
	m["extent"] = [-REACH, -REACH, REACH - 1, REACH - 1]
	m["country"] = {"name": "Open country", "rough": 2.5, "ground_color": "#6f7d45", "verge_color": "#66783f", "scatter": []}
	m["grid"] = {"origin": [-3, -3], "rows": TOWN}
	m["spawn"] = [-50, 1, -50]
	var rows: Array = []
	for j in range(-REACH, REACH + 1):
		var row: Array = []
		for i in range(-REACH, REACH + 1):
			row.append(snappedf(corner(i, j), 0.01))
		rows.append(row)
	m["heights"] = {"origin": [-REACH, -REACH], "rows": rows}
	m["ways"] = made_ways()
	return m


## How high the made-up land is at a corner of the squares: gentle hills, level under the
## town, falling to the seabed over the last three squares before the map's edge.
static func corner(i: int, j: int) -> float:
	var h := 9.0 + 5.0 * sin(i * 0.21) * cos(j * 0.17) + 3.0 * sin(i * 0.05 + j * 0.07)
	var town := maxf(absf(i - 0.5), absf(j - 0.5))
	h = lerpf(8.0, h, clampf((town - 4.0) / 4.0, 0.0, 1.0))
	var edge := minf(minf(i + REACH, REACH - i), minf(j + REACH, REACH - j))
	return lerpf(-6.0, h, clampf(edge / 3.0, 0.0, 1.0))


## The land between the corners, as a map maker would work it out (the ground itself
## rolls a little off this).
static func land_at(x: float, z: float) -> float:
	var fi := x / 100.0 + 0.5
	var fj := z / 100.0 + 0.5
	var i := floori(fi)
	var j := floori(fj)
	return lerpf(lerpf(corner(i, j), corner(i + 1, j), fi - i), lerpf(corner(i, j + 1), corner(i + 1, j + 1), fi - i), fj - j)


static func ring_place(n: int) -> Vector2:
	var turn := TAU * n / RING_PLACES
	return Vector2(cos(turn), sin(turn)) * RING


static func avenue_place(along: float) -> Vector2:
	return CORNER + DIAG * along


static func _xz(p: Vector2) -> Array:
	return [snappedf(p.x, 0.01), snappedf(p.y, 0.01)]


static func made_ways() -> Array:
	var ring: Array = []
	for n in RING_PLACES:
		ring.append(_xz(ring_place(n)))
	# The avenue: on the land for 600 m, up a bank, over the ring on a deck (the ring is
	# 846 m along it), down a bank, on the land to 1,500 m.
	var avenue: Array = []
	for n in 7:
		avenue.append(_xz(avenue_place(n * 100.0)))
	var over := avenue_place(846.0)
	var top := snappedf(land_at(over.x, over.y) + BRIDGE_UP, 0.01)
	# (The bank's top is on the corner of the squares [8, 8], at (750, 750), 707.1 m along:
	# a place with a height on a corner at another height keeps its own, item 12.)
	for step in [[CORNER_DECK, 4.0], [800.0, 0.0], [900.0, 0.0], [1000.0, 4.0]]:
		var p := avenue_place(step[0])
		avenue.append([snappedf(p.x, 0.01), snappedf(p.y, 0.01), top - step[1]])
	for n in range(11, 16):
		avenue.append(_xz(avenue_place(n * 100.0)))
	# A ramp off the ring (from its place 8) to the avenue 500 m along, and one from the
	# avenue 400 m along onto the ring (at its place 10). Each shares its ends with both.
	var off: Array = []
	var on: Array = []
	for n in 5:
		off.append(_xz(ring_place(8).lerp(avenue_place(500.0), n / 4.0)))
		on.append(_xz(avenue_place(400.0).lerp(ring_place(10), n / 4.0)))
	# A country road west from the ring's place 36, bending south, to nowhere.
	var lane: Array = []
	var at := ring_place(36)
	var heading := PI
	for n in 14:
		lane.append(_xz(at))
		at += Vector2(cos(heading), sin(heading)) * 100.0
		heading -= deg_to_rad(6.0)
	return [
		{"name": "ring", "kind": "motorway", "run": ring, "closed": true, "lanes": 6, "median": 4.0, "speed": 31, "rank": 3},
		{"name": "avenue", "kind": "avenue", "run": avenue, "lanes": 4, "speed": 14, "rank": 2},
		{"name": "ring_off", "kind": "ramp", "run": off, "lanes": 1, "one_way": true, "speed": 16},
		{"name": "ring_on", "kind": "ramp", "run": on, "lanes": 1, "one_way": true, "speed": 16},
		{"name": "lane", "kind": "country", "run": lane, "lanes": 2, "speed": 20},
	]


func run(m: Node) -> void:
	main = m
	if OS.get_cmdline_user_args().has("--signals-two"):
		main.city.signal_third = false        # (the six-arm corners' third phase taken out, to show "six-arm lights" failing)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Engine.max_fps = 60
	await get_tree().create_timer(2.0).timeout
	await _settled(40.0)
	var ways: RefCounted = city.ways
	if str(main.map.get("name", "")) != OWN_NAME:
		await _any_map(ways)
		return
	var by_name: Dictionary = {}
	for w: Dictionary in ways.list:
		by_name[w["name"]] = w

	# 1. The runs are read: five ways, their places are junctions, and the places two runs
	#    share are one junction each.
	var rep: Dictionary = ways.report()
	var ring_keys: Array = by_name["ring"]["keys"]
	var avenue_keys: Array = by_name["avenue"]["keys"]
	var off_keys: Array = by_name["ring_off"]["keys"]
	var on_keys: Array = by_name["ring_on"]["keys"]
	var shared: bool = off_keys[0] == ring_keys[8] and off_keys[-1] == avenue_keys[5] and on_keys[0] == avenue_keys[4] and on_keys[-1] == ring_keys[10] and by_name["lane"]["keys"][0] == ring_keys[36]
	var at_corner: bool = avenue_keys[0] == Vector2i(3, 3) and city.roads[Vector2i(3, 3)].has(avenue_keys[1]) and city.arms(Vector2i(3, 3)).size() == 3
	var made_expected := 72 + 15 + 3 + 3 + 13
	_verdict("read", ways.list.size() == 5 and ways.faults.is_empty() and shared and at_corner and int(rep["made"]) == made_expected and int(rep["corners"]) == 1 and int(rep["meetings"]) == 6
			and int(rep["short"]) == 0 and int(rep["long"]) == 0 and int(rep["sharp"]) == 0 and int(rep["decks"]) == 3,
		"%d ways, %d stretches, %d junctions made (%d expected) and %d on a corner of the squares; %d where three roads or more meet; %d stretches are decks; %d too short, %d too long, %d bends too sharp; faults: %s" % [
			ways.list.size(), int(rep["stretches"]), int(rep["made"]), made_expected, int(rep["corners"]), int(rep["meetings"]), int(rep["decks"]), int(rep["short"]), int(rep["long"]), int(rep["sharp"]), ways.faults])

	# 2. A junction's key says where it is: the place the map gave, at the land's height
	#    or the height the map gave.
	var worst_place := 0.0
	var worst_height := 0.0
	for n in RING_PLACES:
		var p: Vector3 = city.corner_pos(ring_keys[n])
		worst_place = maxf(worst_place, Vector2(p.x, p.z).distance_to(ring_place(n)))
		worst_height = maxf(worst_height, absf(p.y - city.graded_height(p.x, p.z)))
	var deck_top: float = city.corner_pos(avenue_keys[8]).y
	var over := avenue_place(846.0)
	var given_off := _given_off(main.map.get("ways", []), by_name)
	var bank_top: Vector3 = city.corner_pos(avenue_keys[7])
	var on_corner_kept: bool = avenue_keys[7].y == Ways.ROW and absf(bank_top.y - (deck_top - 4.0)) < 0.001 and absf(city.corner_height(Vector2i(8, 8)) - bank_top.y) > 1.0
	_verdict("places", worst_place < 0.011 and worst_height < 0.001 and absf(deck_top - snappedf(land_at(over.x, over.y) + BRIDGE_UP, 0.01)) < 0.001 and city.corner_pos(Vector2i(3, 3)).distance_to(Vector3(250.0, city.corner_height(Vector2i(3, 3)), 250.0)) < 0.001
			and on_corner_kept and float(given_off[0]) <= Ways.HEIGHT_JOIN + 0.001,
		"the ring's 72 junctions are at most %.3f m from the places given and %.3f m off the land; the avenue's deck is at %.2f m, as given; its bank top on the corner [8, 8] is at %.2f m (given %.2f, the corner's land %.2f; %s); every place with a height of its own at most %.3f m off it (%s); the corner [3, 3] is where it always was" % [
			worst_place, worst_height, deck_top, bank_top.y, deck_top - 4.0, city.corner_height(Vector2i(8, 8)), "a junction of its own" if avenue_keys[7].y == Ways.ROW else "taken as the corner", float(given_off[0]), given_off[1]])

	# 3. One way: the ramps are driven in the order of their places only.
	var one_way := true
	for keys: Array in [off_keys, on_keys]:
		for n in keys.size() - 1:
			if not city.roads[keys[n]].has(keys[n + 1]) or city.roads[keys[n + 1]].has(keys[n]) or not city.arms(keys[n + 1]).has(keys[n]):
				one_way = false
	var ring_at: Vector3 = city.corner_pos(ring_keys[7])
	var avenue_at: Vector3 = city.corner_pos(avenue_keys[3])
	var down: PackedVector3Array = city.route(ring_at, avenue_at)
	var up: PackedVector3Array = city.route(avenue_at, ring_at)
	var down_keys := _keys_of(down)
	var up_keys := _keys_of(up)
	var down_off: bool = down_keys.has(off_keys[2]) and not down_keys.has(on_keys[2])
	var up_on: bool = up_keys.has(on_keys[2]) and not up_keys.has(off_keys[2])
	_verdict("one way", one_way and down_off and up_on and _drivable(down_keys) and _drivable(up_keys),
		"each ramp's stretches go one way; from the ring to the avenue the way is %d points down the off ramp (%.0f m), and back it is %d points up the on ramp (%.0f m); neither goes against a one-way stretch" % [
			down.size(), _length(down), up.size(), _length(up)])

	# 4. The way by road from the town to the end of the country road: found, every step a
	#    stretch of road that may be driven, by the avenue, the on ramp and round the ring.
	var lane_end: Vector3 = city.corner_pos(by_name["lane"]["keys"][-1])
	var began := Time.get_ticks_usec()
	var quick: PackedVector3Array = city.route(Vector3(-50.0, 0.0, -50.0), lane_end)
	var quick_usec := Time.get_ticks_usec() - began
	var short: PackedVector3Array = city.route(Vector3(-50.0, 0.0, -50.0), lane_end, true)
	var quick_keys := _keys_of(quick)
	var on_ring := 0
	for key in quick_keys:
		if ring_keys.has(key):
			on_ring += 1
	_verdict("the route", quick.size() > 20 and _drivable(quick_keys) and _drivable(_keys_of(short)) and quick[-1].distance_to(lane_end) < 1.0 and on_ring > 20 and _length(short) <= _length(quick) + 0.5,
		"from the town to the end of the country road: %d points and %.0f m the quickest way, %d of them on the ring; %.0f m the shortest; worked out in %.1f ms" % [
			quick.size(), _length(quick), on_ring, _length(short), quick_usec / 1000.0])

	# 5. on_road() finds a way from beside it.
	var beside := avenue_place(250.0) + Vector2(DIAG.y, -DIAG.x) * 30.0
	var found: Dictionary = city.on_road(Vector3(beside.x, 0.0, beside.y))
	var found_way = city.way_of(found["ends"][0], found["ends"][1]) if not found.is_empty() else null
	_verdict("on_road", found_way != null and found_way["name"] == "avenue" and absf(float(found["off"]) - 30.0) < 0.05 and absf(float(found["t"]) - 0.5) < 0.01,
		"30 m to one side of the avenue, 250 m along it: the nearest road is %s, %.2f m off, %.2f of the way along its stretch" % [found_way["name"] if found_way != null else "none", float(found.get("off", -1.0)), float(found.get("t", -1.0))])

	# 6. The land under a way on the land: level from side to side, and a straight slope
	#    from one place to the next.
	var samples := 0
	var beside_another := 0  # places where another way runs close enough to shape the same ground: the higher rank keeps its surface, so they are judged apart
	var worst_beside := 0.0
	var worst_across := 0.0
	var worst_along := 0.0
	var worst_where := ""
	var untouched := 0.0     # how far the land's own shape is from the road's, at the worst (so that the test is of something)
	for id in ways.seg.size():
		if ways.seg[id][7] > 0.5:
			continue
		var w: Dictionary = ways.list[ways.seg_way[id]]
		var a: Vector3 = city.corner_pos(ways.seg_keys[id][0])
		var b: Vector3 = city.corner_pos(ways.seg_keys[id][1])
		var side := _ground_side(w, a, b)
		for n in range(2, 9):        # (the middle of each stretch: at its ends another stretch has a say)
			var p := a.lerp(b, n / 10.0)
			var mid: float = city.height(p.x, p.z)
			var across := maxf(absf(city.height(p.x - side.x, p.z - side.z) - mid), absf(city.height(p.x + side.x, p.z + side.z) - mid))
			if _beside_another(ways, id, Vector2(p.x, p.z), Vector2(side.x, side.z)):
				beside_another += 1
				worst_beside = maxf(worst_beside, maxf(across, absf(mid - p.y)))
				continue
			samples += 1
			untouched = maxf(untouched, absf(city.base_height(p.x + side.x, p.z + side.z) - p.y))
			if across > worst_across or absf(mid - p.y) > worst_along:
				worst_where = "%s at %s" % [w["name"], p.round()]
			worst_across = maxf(worst_across, across)
			worst_along = maxf(worst_along, absf(mid - p.y))
	_verdict("the land under it", samples > 500 and worst_across < 0.03 and worst_along < 0.03 and untouched > 0.5 and beside_another > 5 and worst_beside < 0.6,
		"%d places along the stretches on the land: the road's edges are at most %.3f m off its middle, and its middle at most %.3f m off the straight slope between its places (worst: %s); without the road the land would be up to %.2f m off. %d more places are beside another way, where the lesser road is bent to meet the greater: at most %.2f m off there" % [
			samples, worst_across, worst_along, worst_where, untouched, beside_another, worst_beside])

	# 7. The pieces handed to whatever draws roads add up to the whole of every way, cut
	#    at the edges of the squares, none missing and none twice.
	var piece_length: Dictionary = {}
	var pieces := 0
	var gap := 0.0
	for k: Vector2i in ways.in_cell:
		for p: Dictionary in city.way_strips(k):
			pieces += 1
			piece_length[p["name"]] = float(piece_length.get(p["name"], 0.0)) + Vector2(p["line"][0].x - p["line"][1].x, p["line"][0].z - p["line"][1].z).length()
			var middle: Vector3 = (p["line"][0] + p["line"][1]) * 0.5
			if city.cell_of(middle) != k:
				gap = 999.0
			for n in 2:
				gap = maxf(gap, absf(p["across"][n].length() - 1.0))       # (how far off 1 the across-vector is at a bend: a little, never much)
	var whole := true
	var lengths: Array = []
	for w: Dictionary in ways.list:
		var real := 0.0
		for n in w["keys"].size() - 1:
			real += ways.length(w["keys"][n], w["keys"][n + 1])
		lengths.append("%s %.0f m" % [w["name"], real])
		if absf(real - float(piece_length.get(w["name"], 0.0))) > 0.05:
			whole = false
			lengths[-1] += " (pieces: %.1f m)" % float(piece_length.get(w["name"], 0.0))
	_verdict("the pieces", whole and pieces > 150 and gap < 0.02,
		"%d pieces in %d squares; each way's pieces add up to its length (%s); across-vectors at most %.4f off a length of 1" % [pieces, ways.in_cell.size(), ", ".join(lengths), gap])

	# 8. Where two roads cross and do not meet, one is a bridge: the avenue over the ring.
	var crossings: Array = ways.crossings()
	var first: Dictionary = crossings[0] if crossings.size() > 0 else {}
	_verdict("crossings", crossings.size() == 1 and first["ways"].has("ring") and first["ways"].has("avenue") and float(first["gap"]) >= 5.0,
		"%d crossing without a meeting: %s" % [crossings.size(), ", ".join(crossings.map(func(c): return "%s at %s, %.1f m apart in height" % [c["ways"], c["at"].round(), float(c["gap"])]))])

	# 9. Built: by the bridge, the ground under the road is where the form says, the strip
	#    is drawn, and the deck is solid by itself, with no gap along it.
	var bridge := Vector3(over.x, 0.0, over.y)
	city.extra_anchors.append(bridge)
	var before_bridge := avenue_place(540.0)
	city.extra_anchors.append(Vector3(before_bridge.x, 0.0, before_bridge.y))
	city.refresh(false, false)
	await _settled(90.0)
	var drawn := 0
	var deck_bodies := 0
	for k: Vector2i in ways.in_cell:
		var cell = city._have(k)
		if cell != null and cell["root"] != null:
			if cell["root"].get_node_or_null("Ways") != null:
				drawn += 1
			if cell["root"].get_node_or_null("WayDecks") != null:
				deck_bodies += 1
	var deck_rays := 0
	var deck_missed := 0
	var deck_off := 0.0
	var a8: Vector3 = city.corner_pos(avenue_keys[7])        # CORNER_DECK (707 m) along: the foot of the deck
	var a10: Vector3 = city.corner_pos(avenue_keys[10])      # 1,000 m along: its other foot
	# (The edges are taken half a metre inside the paving, as the ground's are below: the deck's
	# paving ends at exactly 7.50 m, and a ray there lies on the kerb's inner face, a tie that the
	# kerb won on one side from Iteration 203 on: item 66.)
	var deck_edge: float = ways.paved_of(ways.way_of(avenue_keys[7], avenue_keys[8])) - 0.5
	var along := 2.0
	while along < 1000.0 - CORNER_DECK - 2.0:
		for off in [-deck_edge, 0.0, deck_edge]:
			var p2: Vector2 = avenue_place(CORNER_DECK + along) + Vector2(DIAG.y, -DIAG.x) * off
			var want := _deck_height(along, a8.y, deck_top, a10.y)
			var hit := _ray_from(p2.x, p2.y, want + 3.0, want - 3.0)
			deck_rays += 1
			if hit.is_empty() or str(hit["collider"].name) != "WayDecks":
				deck_missed += 1
				if deck_missed <= 6:
					print("WAYS deck missed at %.0f m along the deck, %.2f m to the side, square %s, want %.2f: %s" % [along, off, city.cell_of(Vector3(p2.x, 0.0, p2.y)), want, "nothing" if hit.is_empty() else "%s (%s) at %.2f m" % [hit["collider"].name, hit["collider"].get_parent().name if hit["collider"].get_parent() != null else "-", hit["position"].y]])
			else:
				deck_off = maxf(deck_off, absf(hit["position"].y - want))
		along += 3.0
	var ground_rays := 0
	var ground_off := 0.0
	var ground_missed := 0
	var ground_where := ""
	# (The edges are taken half a metre inside the paving: past it the kerb and pavement are
	# solid since Iteration 136, and a ray there meets them, not the ground.)
	var edge: float = ways.paved_of(ways.way_of(avenue_keys[4], avenue_keys[5])) - 0.5
	for n in range(5, 60):           # the avenue on the land, 400 m to 695 m along, every 5 m, at its middle and both edges
		for off in [-edge, 0.0, edge]:
			var s := 400.0 + n * 5.0
			var p3: Vector2 = avenue_place(s) + Vector2(DIAG.y, -DIAG.x) * off
			var stretch := int(s / 100.0)
			var want2: float = lerpf(city.corner_pos(avenue_keys[stretch]).y, city.corner_pos(avenue_keys[stretch + 1]).y, (s - _avenue_along(stretch)) / (_avenue_along(stretch + 1) - _avenue_along(stretch)))
			var hit2 := _ray_from(p3.x, p3.y, want2 + 30.0, want2 - 30.0)
			ground_rays += 1
			if hit2.is_empty() or str(hit2["collider"].name) != "Ground":
				ground_missed += 1
				print("WAYS ground missed at %.0f m along, %.0f m to the side: %s" % [s, off, "nothing" if hit2.is_empty() else "%s at %.2f m" % [hit2["collider"].name, hit2["position"].y]])
			else:
				if absf(hit2["position"].y - want2) > ground_off:
					ground_where = "%.0f m along, %.0f m to the side: %.2f against %.2f, height() %.2f" % [s, off, hit2["position"].y, want2, city.height(p3.x, p3.y)]
				ground_off = maxf(ground_off, absf(hit2["position"].y - want2))
	_verdict("built", drawn >= 6 and deck_bodies >= 2 and deck_missed == 0 and deck_off < 0.02 and ground_missed == 0 and ground_off < Ways.LIFT - 0.02,
		"%d squares near the bridge have a strip and %d a deck; %d rays down along the deck (its middle and %.2f m to each side), %d missed it, the deck at most %.3f m from its height; %d rays down along 300 m of the avenue on the land, %d missed the ground, which is at most %.3f m from the road's slope (%s; the strip lies %.2f m above)" % [
			drawn, deck_bodies, deck_rays, deck_edge, deck_missed, deck_off, ground_rays, ground_missed, ground_off, ground_where, Ways.LIFT])

	_cost(ways)
	_look_drawn(ways)
	_street_looks(ways)

	# 10. Something stands on the deck, and the ring passes underneath.
	var on_deck := avenue_place(846.0)
	var crate: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis.IDENTITY, Vector3(on_deck.x + 3.0, deck_top + 1.0, on_deck.y - 3.0))})
	me.global_position = Vector3(on_deck.x, deck_top + 1.2, on_deck.y)
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO
	await get_tree().create_timer(3.0).timeout
	var crate_y: float = crate.global_position.y - deck_top if is_instance_valid(crate) else -99.0
	var feet: float = me.global_position.y - deck_top
	var under := _ray_from(on_deck.x, on_deck.y, deck_top - Ways.DECK_THICK - 0.2, deck_top - 30.0)
	var room: float = deck_top - Ways.DECK_THICK - under["position"].y if not under.is_empty() else -1.0
	_verdict("on the deck", crate_y > 0.0 and crate_y < 1.0 and feet > -0.1 and feet < 1.3 and room > 4.5,
		"three seconds after being put on the bridge a crate is %.2f m above the deck and the player %.2f m; the ring's ground is %.1f m below the underside" % [crate_y, feet, room])
	city.extra_anchors.clear()

	# 11. The map draws them: the avenue's line is there, and the country beside it is not road.
	var view = main.get("map_view")
	var on_line := avenue_place(350.0)
	var off_line := on_line + Vector2(DIAG.y, -DIAG.x) * 60.0
	var main_colour := Color(str(view.style["main_road"])) if view != null else Color.BLACK
	var is_road: bool = view != null and view.colour_at(on_line.x, on_line.y).is_equal_approx(main_colour)
	var is_not: bool = view != null and not view.colour_at(off_line.x, off_line.y).is_equal_approx(main_colour)
	var lane_mid: Vector3 = city.corner_pos(by_name["lane"]["keys"][6])
	var lane_drawn: bool = view != null and view.colour_at(lane_mid.x, lane_mid.z).is_equal_approx(Color(str(view.style["road"])))
	_verdict("the map", is_road and is_not and lane_drawn and int(view.stats.get("ways", 0)) == ways.seg.size(),
		"%d stretches of ways drawn (%d read); the avenue is the main roads' colour on its line and not 60 m to the side; the country road is the streets' colour" % [int(view.stats.get("ways", 0)) if view != null else -1, ways.seg.size()])

	# 12. Scattered trees stand clear of the ways.
	_trees_off_ways(ways)

	# 13. Every installed map that has ways: read, and what is found said.
	_installed_maps()

	# 14. The junction cut's corner points (Ada's J3): four made junctions, each arm's mouth.
	_junction_mouths()
	_finish(VERDICTS)


## Ada's J3 (Iteration 135): four made junctions read on a stub, each arm's mouth (core/ways.gd
## mouth()) within 0.25 m of the corner-point sum worked out here from the geometry alone:
## two avenues at 90 degrees, an avenue meeting another at 60, an avenue ending on a corner
## of the squares between four streets, a ramp joining at 10 degrees (its nose: CORNER_MOST).
## With --ways-break-mouth every mouth is taken as the widest half-width, the old rule: it must fail.
func _junction_mouths() -> void:
	var stub := Stub.new()
	var c60 := Vector2(cos(deg_to_rad(60.0)), sin(deg_to_rad(60.0))) * 100.0
	var c10 := Vector2(cos(deg_to_rad(10.0)), sin(deg_to_rad(10.0))) * 100.0
	var defs: Array = [
		{"name": "x_we", "kind": "avenue", "run": [[-100.0, 0.0], [0.0, 0.0], [100.0, 0.0]], "lanes": 2},
		{"name": "x_ns", "kind": "avenue", "run": [[0.0, -100.0], [0.0, 0.0], [0.0, 100.0]], "lanes": 2},
		{"name": "t_main", "kind": "avenue", "run": [[900.0, 0.0], [1000.0, 0.0], [1100.0, 0.0]], "lanes": 4},
		{"name": "t_60", "kind": "avenue", "run": [[1000.0, 0.0], [1000.0 + c60.x, c60.y]], "lanes": 2},
		{"name": "to_corner", "kind": "avenue", "run": [[2050.0, 50.0], [2050.0 + 70.71, 50.0 + 70.71]], "lanes": 2},
		{"name": "r_main", "kind": "avenue", "run": [[2900.0, 0.0], [3000.0, 0.0], [3100.0, 0.0]], "lanes": 4},
		{"name": "r_slip", "kind": "ramp", "run": [[3000.0, 0.0], [3000.0 + c10.x, c10.y]], "lanes": 1, "one_way": true},
	]
	stub.take({"cell_size": 100.0, "ways": defs})
	var corner := Vector2i(21, 1)                 # (2050, 50): four streets of the squares meet here
	for n: Vector2i in [Vector2i(20, 1), Vector2i(22, 1), Vector2i(21, 0), Vector2i(21, 2)]:
		stub.roads[corner] = stub.roads.get(corner, []) + [n]
		stub.roads[n] = [corner]
	var w: RefCounted = Ways.new()
	stub.ways = w
	w.setup(stub, defs)
	var paved := {}
	for d: Dictionary in defs:
		var look: Dictionary = w.look_of(str(d["kind"]))
		paved[d["name"]] = int(d["lanes"]) * Ways.lane_width(d) * 0.5 + Ways.shoulder_of(d, look)
	# Worked out here by brute force, not by core/ways.gd's sum: across the arm every 5 mm, the
	# furthest along it a point still lies in the neighbour's carriageway (between its two edges,
	# and past the junction's middle). Up to 90 degrees this is J3's corner point.
	var sum := func(p_arm: float, p_n: float, deg: float) -> float:
		var a := deg_to_rad(deg)
		var best := 0.0
		var c := -p_arm
		while c <= p_arm + 0.0001:
			var hi := (p_n + c * cos(a)) / sin(a)          # the neighbour's far edge
			var lo := (-p_n + c * cos(a)) / sin(a)         # its near edge
			if cos(a) < 0.0:
				hi = minf(hi, c * sin(a) / -cos(a))          # its lanes start at the junction's middle
			elif cos(a) > 0.0:
				lo = maxf(lo, -c * sin(a) / cos(a))
			if hi > maxf(lo, 0.0):
				best = maxf(best, hi)
			c += 0.005
		return minf(Ways.CORNER_MOST, best)
	var key_at := func(x: float, z: float) -> Vector2i:
		for k: Vector2i in w.place:
			if w.flat(k).distance_to(Vector2(x, z)) < 1.0:
				return k
		return Vector2i(int(x / 100.0 + 0.5), int(z / 100.0 + 0.5))
	var cases: Array = [         # [label, junction, arm's far end, expected]
		["90: x_we east", key_at.call(0.0, 0.0), key_at.call(100.0, 0.0), paved["x_ns"]],
		["90: x_ns south", key_at.call(0.0, 0.0), key_at.call(0.0, 100.0), paved["x_we"]],
		["60: the joining arm", key_at.call(1000.0, 0.0), key_at.call(1000.0 + c60.x, c60.y), maxf(sum.call(paved["t_60"], paved["t_main"], 60.0), sum.call(paved["t_60"], paved["t_main"], 120.0))],
		["60: the main road's arm on the sharp side", key_at.call(1000.0, 0.0), key_at.call(1100.0, 0.0), sum.call(paved["t_main"], paved["t_60"], 60.0)],
		["60: the main road's arm on the wide side", key_at.call(1000.0, 0.0), key_at.call(900.0, 0.0), maxf(0.0, sum.call(paved["t_main"], paved["t_60"], 120.0))],
		["corner of the squares: the avenue", corner, key_at.call(2120.71, 120.71), sum.call(paved["to_corner"], float(stub.ROAD_HALF), 45.0)],
		["10: the slip's nose", key_at.call(3000.0, 0.0), key_at.call(3000.0 + c10.x, c10.y), sum.call(paved["r_slip"], paved["r_main"], 10.0)],
	]
	var worst := 0.0
	var said_cases := PackedStringArray()
	var broken := OS.get_cmdline_user_args().has("--ways-break-mouth")
	for c: Array in cases:
		var got: float = w.half_width_at(c[1]) if broken else w.mouth(c[1], c[2])
		worst = maxf(worst, absf(got - float(c[3])))
		said_cases.append("%s %.2f (sum %.2f)" % [c[0], got, float(c[3])])
	_verdict("junction mouths", worst <= 0.25, "each arm's mouth against J3's corner-point sum, worst %.2f m off: %s" % [worst, "; ".join(said_cases)])
	stub.ways = null
	stub.free()


## Faults in a map's own ways are that map's, and are reported here, not failed here: the
## verdict is that reading them is quick and the same twice.
func _installed_maps() -> void:
	var began := 0
	var read_all := true
	var read_any := 0
	for id: String in Mods.maps:
		var def: Dictionary = Mods.maps[id]
		if not def.get("ways") is Array or def["ways"].is_empty():
			continue
		read_any += 1
		var stub := Stub.new()
		stub.take(def)
		began = Time.get_ticks_usec()
		var theirs: RefCounted = Ways.new()
		stub.ways = theirs
		theirs.setup(stub, def["ways"])
		var took := (Time.get_ticks_usec() - began) / 1000.0
		var again_stub := Stub.new()
		again_stub.take(def)
		var again: RefCounted = Ways.new()
		again_stub.ways = again
		again.setup(again_stub, def["ways"])
		var same: bool = again.place.size() == theirs.place.size() and again.seg_keys == theirs.seg_keys
		var r: Dictionary = theirs.report()
		var cross: Array = theirs.crossings()
		var close: Array = cross.filter(func(c): return float(c["gap"]) < 5.0)
		print("WAYS map %s: %d ways, %d stretches, %d junctions made, %d on corners of the squares, %d where roads meet, %d decks; %d stretches too short, %d too long, %d bends too sharp; %d faults; %d crossings without a meeting, %d of them less than 5 m apart in height; read in %.0f ms" % [
			id, int(r["ways"]), int(r["stretches"]), int(r["made"]), int(r["corners"]), int(r["meetings"]), int(r["decks"]), int(r["short"]), int(r["long"]), int(r["sharp"]), int(r["faults"]), cross.size(), close.size(), took])
		for fault in theirs.faults.slice(0, 8):
			print("WAYS map %s fault: %s" % [id, fault])
		for c in close.slice(0, 8):
			print("WAYS map %s crossing too close: %s at %s, %.1f m apart" % [id, c["ways"], c["at"].round(), float(c["gap"])])
		if not same or took > 3000.0:
			read_all = false
		stub.ways = null
		again_stub.ways = null
		stub.free()
		again_stub.free()
	_verdict("installed maps", read_all, "%d installed map(s) with ways read, each twice with the same junctions (their numbers are in the lines above)" % read_any)


func _finish(expected: int) -> void:
	if said != expected:
		failed.append("%d verdicts given, %d expected" % [said, expected])
	print("WAYS: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


## How far the worst place with a height of its own is from that height, as built: [metres, where].
func _given_off(defs, by_name: Dictionary) -> Array:
	var worst := 0.0
	var where := "none"
	for d in (defs if defs is Array else []):
		if not d is Dictionary or not d.get("run") is Array or not by_name.has(str(d.get("name", ""))):
			continue
		var keys: Array = by_name[str(d["name"])]["places"]
		for i in mini(d["run"].size(), keys.size()):
			var p = d["run"][i]
			if p is Array and p.size() >= 3:
				var off := absf(city.corner_pos(keys[i]).y - float(p[2]))
				if off > worst:
					worst = off
					where = "%s place %d" % [d["name"], i]
	return [worst, where]


func _skip(name: String, why: String) -> void:
	print("WAYS %s: skipped. %s" % [name, why])


## The verdicts that hold for any map's ways (the tool run with --map=).
func _any_map(ways: RefCounted) -> void:
	var defs: Array = main.map.get("ways", []) if main.map.get("ways") is Array else []
	print("WAYS on %s (%s): not the tool's own map, so the verdicts about its made roads are skipped" % [main.map_id, main.map.get("name", "")])
	var rep: Dictionary = ways.report()

	# 1. Read: the map has ways, and reading them found no fault. (Stretches shorter,
	#    longer or more sharply bent than the form asks are said, not failed.)
	_verdict("read", ways.list.size() > 0 and ways.faults.is_empty(),
		"%d ways (%d in the file), %d stretches, %d junctions made and %d on a corner of the squares; %d where three roads or more meet; %d stretches are decks; %d too short, %d too long, %d bends too sharp (said, not failed); %d faults%s" % [
			ways.list.size(), defs.size(), int(rep["stretches"]), int(rep["made"]), int(rep["corners"]), int(rep["meetings"]), int(rep["decks"]), int(rep["short"]), int(rep["long"]), int(rep["sharp"]), ways.faults.size(),
			(": " + "; ".join(ways.faults.slice(0, 8))) if not ways.faults.is_empty() else ""])

	# 2. Places: every place of every run is a junction where the map put it, at the height
	#    the map gave or at the land's.
	var by_name: Dictionary = {}
	for w: Dictionary in ways.list:
		by_name[w["name"]] = w
	var places := 0
	var worst_place := 0.0
	var worst_height := 0.0
	var worst_where := ""
	var unmatched := 0
	for n in defs.size():
		var d = defs[n]
		if not d is Dictionary or not d.get("run") is Array:
			continue
		var w = by_name.get(str(d.get("name", "way %d" % n)))
		if w == null or w["places"].size() < d["run"].size():
			unmatched += 1
			continue
		for i in d["run"].size():
			var p = d["run"][i]
			if not p is Array or p.size() < 2:
				continue
			var key: Vector2i = w["places"][i]
			var at: Vector3 = city.corner_pos(key)
			if not w["keys"].has(key):
				unmatched += 1
			var off := Vector2(at.x, at.z).distance_to(Vector2(float(p[0]), float(p[1])))
			var high := 0.0
			off = maxf(0.0, off - Ways.JOIN)     # (a place within Ways.JOIN of a corner of the squares or of another run's place is that junction)
			if p.size() >= 3:            # a place with a height of its own is at it, corner or not (item 12: within Ways.HEIGHT_JOIN, as two runs' heights may differ)
				high = maxf(0.0, absf(at.y - float(p[2])) - Ways.HEIGHT_JOIN)
			elif d.has("grade") and i > 0 and i < d["run"].size() - 1:
				high = absf(at.y - float(d["grade"][i]))
			elif key.y == Ways.ROW:      # (a corner of the squares is at the squares' own height)
				high = absf(at.y - (float(ways.given[key]) if ways.given.has(key) else (city.base_height(at.x, at.z) if ways._on_tracks(key) else city.graded_height(at.x, at.z))))
			places += 1
			if off > worst_place or high > worst_height:
				worst_where = "%s place %d" % [w["name"], i]
			worst_place = maxf(worst_place, off)
			worst_height = maxf(worst_height, high)
	_verdict("places", places > 0 and unmatched == 0 and worst_place < 0.011 and worst_height < 0.001,
		"%d places: at most %.3f m further than %.0f m (where places are one junction) from where the map put them, and %.3f m off the height given (past %.2f m) or the land's (worst: %s); %d runs not matched to a way" % [
			places, worst_place, Ways.JOIN, worst_height, Ways.HEIGHT_JOIN, worst_where if worst_where != "" else "none", unmatched])

	# 3. One way: every one-way stretch can be driven forwards and not back.
	var one_way_stretches := 0
	var wrong: Array = []
	for w: Dictionary in ways.list:
		if not w["one_way"]:
			continue
		for id in w["segs"]:
			var a: Vector2i = ways.seg_keys[id][0]
			var b: Vector2i = ways.seg_keys[id][1]
			one_way_stretches += 1
			if not city.roads[a].has(b) or city.roads[b].has(a) or not city.arms(b).has(a):
				wrong.append("%s from place %d" % [w["name"], ways.seg_at[id]])
	_verdict("one way", wrong.is_empty(),
		"%d one-way stretches, %d of them wrong%s" % [one_way_stretches, wrong.size(), (": " + ", ".join(wrong.slice(0, 8))) if not wrong.is_empty() else ""])

	# 4. The land under every stretch on the land: level across, a straight slope along
	#    (where another way shapes the same ground, the lesser road is bent to the greater).
	var samples := 0
	var beside_another := 0
	var worst_beside := 0.0
	var worst_across := 0.0
	var worst_along := 0.0
	var land_where := ""
	for id in ways.seg.size():
		if ways.seg[id][7] > 0.5:
			continue
		var w: Dictionary = ways.list[ways.seg_way[id]]
		var a: Vector3 = city.corner_pos(ways.seg_keys[id][0])
		var b: Vector3 = city.corner_pos(ways.seg_keys[id][1])
		var side := _ground_side(w, a, b)
		for n in range(2, 9):
			var p := a.lerp(b, n / 10.0)
			var mid: float = city.height(p.x, p.z)
			var across := maxf(absf(city.height(p.x - side.x, p.z - side.z) - mid), absf(city.height(p.x + side.x, p.z + side.z) - mid))
			if _beside_another(ways, id, Vector2(p.x, p.z), Vector2(side.x, side.z)):
				beside_another += 1
				worst_beside = maxf(worst_beside, maxf(across, absf(mid - p.y)))
				continue
			samples += 1
			if across > worst_across or absf(mid - p.y) > worst_along:
				land_where = "%s at %s" % [w["name"], p.round()]
			worst_across = maxf(worst_across, across)
			worst_along = maxf(worst_along, absf(mid - p.y))
	_verdict("the land under it", samples > 0 and worst_across < 0.03 and worst_along < 0.03,
		"%d places along the stretches on the land: the road's edges at most %.3f m off its middle, and its middle at most %.3f m off the straight slope (worst: %s). %d more places are beside another way: at most %.2f m off there (said, not failed)" % [
			samples, worst_across, worst_along, land_where, beside_another, worst_beside])

	# 5. The pieces handed to whatever draws roads add up to the whole of every way.
	var piece_length: Dictionary = {}
	var pieces := 0
	var gap := 0.0
	var gap_where := ""
	# What a bend must do, wherever it is: keep the road its width (the across-vector reaches exactly 1 square to its
	# stretch) and leave no gap (the two stretches of a way end on one line). A roundabout's ring (item 647: closed,
	# one-way and named roundabout_*, tools/check_ways.py's is_roundabout) may bend RING_BEND at a place; any other
	# way, the ring road and the Circle too, no more than an across-vector 0.02 over 1 allows (23 degrees).
	# Made faults: `--ways-break-mitre` reads every bend square to its own stretch, as if no strip were mitred, and
	# `--ways-break-ring` reads each ring as if it had half as many straights, each bend twice as sharp; each must
	# fail "the pieces".
	var unmitred := OS.get_cmdline_user_args().has("--ways-break-mitre")
	var half_ring := OS.get_cmdline_user_args().has("--ways-break-ring")
	var ring_gap := 1.0 / cos(deg_to_rad(RING_BEND) * 0.5) - 1.0
	var rings: Dictionary = {}           # the names of the roundabouts' rings
	for w: Dictionary in ways.list:
		if w["closed"] and w["one_way"] and str(w["name"]).begins_with("roundabout_"):
			rings[w["name"]] = true
	var ring_off := 0.0                  # the most an across-vector on a ring is over 1
	var ring_where := ""
	var width_off := 0.0
	var width_where := ""
	var bends: Dictionary = {}           # [way, place] -> the across-vectors of its strips' ends there
	var meets: Dictionary = {}           # a place where two ways meet end to end -> [[name, across]] of the two ends there
	var astray := 0
	for k: Vector2i in ways.in_cell:
		for p: Dictionary in city.way_strips(k):
			pieces += 1
			piece_length[p["name"]] = float(piece_length.get(p["name"], 0.0)) + Vector2(p["line"][0].x - p["line"][1].x, p["line"][0].z - p["line"][1].z).length()
			if city.cell_of((p["line"][0] + p["line"][1]) * 0.5) != k:
				astray += 1
			var right := Vector3(-(p["line"][1].z - p["line"][0].z), 0.0, p["line"][1].x - p["line"][0].x).normalized()
			for n in 2:
				var over: Vector3 = right if unmitred else p["across"][n]
				if absf(over.dot(right) - 1.0) > width_off and over.length() < 1.999:       # (at 2 long it is held by the cap: a meeting's, judged below)
					width_off = absf(over.dot(right) - 1.0)
					width_where = " (the worst %s at (%.0f, %.0f))" % [p["name"], p["line"][n].x, p["line"][n].z]
				if p["t"][n] < 0.000001 or p["t"][n] > 0.999999:
					var place := [int(p["way"]), p["ends"][0] if p["t"][n] < 0.5 else p["ends"][1]]
					if not bends.has(place):
						bends[place] = []
					bends[place].append([p["name"], over])
				# Two ways meeting end to end with nothing else at the place (Iteration 181) are
				# mitred like one way's bend, however sharp the meeting: there the across-vector
				# may be up to 2 long (Ways.mitre's cap), and what must hold is that the two
				# strips end on one line (below). Everywhere else it is 1, a little more at a bend.
				var t_end: float = p["t"][n]
				if ways.draw_junctions and (t_end < 0.000001 or t_end > 0.999999):
					var j: Vector2i = p["ends"][0] if t_end < 0.5 else p["ends"][1]
					var nbs: Array = []
					for nb: Vector2i in city.arms(j):
						if not nbs.has(nb):
							nbs.append(nb)
					if nbs.size() == 2:
						var far: Vector2i = p["ends"][1] if t_end < 0.5 else p["ends"][0]
						var on: Vector2i = nbs[0] if nbs[1] == far else nbs[1]
						var o: int = ways.edges.get(city._road_key(j, on), -1)
						var me: int = ways.edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
						if o >= 0 and me >= 0 and ways.seg_way[o] != ways.seg_way[me]:
							if not meets.has(j):
								meets[j] = []
							meets[j].append([p["name"], p["across"][n]])
							continue
				var off_1: float = absf(p["across"][n].length() - 1.0)
				if rings.has(p["name"]):
					if half_ring and p["across"][n].length() > 1.0001:       # (the across-vector is 1 / cos of half the bend)
						off_1 = 1.0 / cos(2.0 * acos(1.0 / p["across"][n].length())) - 1.0
					if off_1 > ring_off:
						ring_off = off_1
						ring_where = " (the worst %s at (%.0f, %.0f))" % [p["name"], p["line"][n].x, p["line"][n].z]
				elif off_1 > gap:
					gap = off_1
					gap_where = " (the worst %s at (%.0f, %.0f))" % [p["name"], p["line"][n].x, p["line"][n].z]
	# Each end-to-end meeting: both ends' across-vectors on one line (the same vector, or turned
	# round where the two ways both start or both end there), and no longer than the cap.
	var meet_off := 0.0
	var meet_where := ""
	var meet_count := 0
	for j: Vector2i in meets:
		var ends: Array = meets[j]
		meet_count += 1
		var off := 99.0
		if ends.size() == 2:
			var a: Vector3 = ends[0][1]
			var b: Vector3 = ends[1][1]
			off = minf(a.distance_to(b), a.distance_to(-b))
			off = maxf(off, maxf(a.length(), b.length()) - 2.0)
		if off > meet_off:
			meet_off = off
			meet_where = " (the worst %s at %s)" % [" and ".join(ends.map(func(e): return str(e[0]))), j]
	# Each place a way carries on through: its two strips' ends on one line.
	var bend_off := 0.0
	var bend_where := ""
	var bend_count := 0
	for place: Array in bends:
		var at: Array = bends[place]
		if at.size() != 2:                   # (a way's own end)
			continue
		bend_count += 1
		var apart: float = (at[0][1] as Vector3).distance_to(at[1][1])
		if apart > bend_off:
			bend_off = apart
			bend_where = " (the worst %s at %s)" % [at[0][0], place[1]]
	var short_of: Array = []
	for w: Dictionary in ways.list:
		var real := 0.0
		for id in w["segs"]:
			real += ways.length(ways.seg_keys[id][0], ways.seg_keys[id][1])
		if absf(real - float(piece_length.get(w["name"], 0.0))) > 0.05:
			short_of.append("%s %.1f m, pieces %.1f m" % [w["name"], real, float(piece_length.get(w["name"], 0.0))])
	_verdict("the pieces", pieces > 0 and short_of.is_empty() and astray == 0 and gap < 0.02 and ring_off <= ring_gap and width_off < 0.001 and bend_count > 0 and bend_off < 0.001 and meet_off < 0.001,
		"%d pieces in %d squares; %d ways whose pieces do not add up to their length%s; %d pieces outside their square; across-vectors at most %.4f off a length of 1%s, on the %d roundabouts' rings %.4f (%.4f allowed)%s; the road at most %.4f of its half-width off its width%s; %d places a way carries on through, its two ends at most %.4f off one line%s; %d places where two ways meet end to end, their two ends at most %.4f off one line%s" % [
			pieces, ways.in_cell.size(), short_of.size(), (" (" + "; ".join(short_of.slice(0, 6)) + ")") if not short_of.is_empty() else "", astray, gap, gap_where, rings.size(), ring_off, ring_gap, ring_where, width_off, width_where, bend_count, bend_off, bend_where, meet_count, meet_off, meet_where])

	# 6. Crossings: where two roads cross and do not meet, one is a bridge.
	var crossings: Array = ways.crossings()
	var close: Array = crossings.filter(func(c): return float(c["gap"]) < CLEAR)
	_verdict("crossings", close.is_empty(),
		"%d crossings without a meeting, %d of them less than %.0f m apart in height%s" % [crossings.size(), close.size(), CLEAR,
			(": " + ", ".join(close.slice(0, 8).map(func(c): return "%s at %s, %.1f m" % [c["ways"], c["at"].round(), float(c["gap"])]))) if not close.is_empty() else ""])

	# 7. Built: every deck solid along its length and across its width (rays down onto it),
	#    and the ground under the strip where the form says, near the start.
	#    The decks are looked at a group at a time: the squares under one group (decks within
	#    DECK_GROUP m of its first) are built, and waited for, before its rays are cast. Built
	#    all at once (314 decks across 20 km on region.json), the squares were not all there
	#    when the rays went down, and 15 to 68 decks were said to be missing that were not.
	var deck_ids: Array = []
	for id in ways.seg.size():
		if ways.seg[id][7] > 0.5:
			deck_ids.append(id)
	var groups: Array = []           # [[deck ids]]
	var left: Array = deck_ids.duplicate()
	while not left.is_empty():
		var first: Vector3 = _deck_mid(ways, left[0])
		var group: Array = left.filter(func(id): return _deck_mid(ways, id).distance_to(first) < DECK_GROUP)
		groups.append(group)
		left = left.filter(func(id): return not group.has(id))
	var deck_rays := 0
	var deck_missed: Array = []
	var deck_miss_where: Array = []  # the first missed rays: where, and what they met instead
	var deck_seams := 0              # rays that came down on the edge two slabs share, and met the deck 2 cm either side
	var deck_unbuilt: Array = []     # decks whose squares were not built in time: not looked at, and a failure
	var deck_off := 0.0
	var deck_off_where := ""      # (item 341: where the worst deck is, so a red says which)
	var deck_waits := 0.0
	var no_slab := OS.get_cmdline_user_args().has("--ways-no-slab")      # (shows the verdict can fail: every deck's solid body taken away once its square is built)
	for group: Array in groups:
		city.extra_anchors.clear()
		var cells: Dictionary = {}
		for id in group:
			for p: Vector3 in _deck_points(ways, id):
				city.extra_anchors.append(Vector3(p.x, 0.0, p.z))
			var a0: Vector3 = city.corner_pos(ways.seg_keys[id][0])
			var b0: Vector3 = city.corner_pos(ways.seg_keys[id][1])
			var across: Vector3 = Vector3(-(b0.z - a0.z), 0.0, b0.x - a0.x).normalized() * float(ways.list[ways.seg_way[id]]["width"]) * 0.5
			for p: Vector3 in _deck_points(ways, id, 3.0):
				for s: float in [-1.0, 0.0, 1.0]:
					cells[city.cell_of(p + across * s)] = true      # (every square a ray of this deck comes down in, its edges' too)
		city.refresh(false, false)
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < DECK_WAIT * 1000.0 and cells.keys().any(func(k): return city.in_map(k) and not city.is_loaded(k)):      # (a square off the map is never built: its rays are counted as not built)
			await get_tree().create_timer(0.2).timeout
		deck_waits = maxf(deck_waits, (Time.get_ticks_msec() - t0) / 1000.0)
		await get_tree().physics_frame
		await get_tree().physics_frame        # (bodies made this step are in the space the next)
		if no_slab:
			for k: Vector2i in cells:
				var cell = city._have(k)
				if cell != null and cell["root"] != null:
					for d: Node in cell["root"].find_children("WayDecks", "", true, false):
						d.get_parent().remove_child(d)
						d.queue_free()
			await get_tree().physics_frame
		for id in group:
			var w: Dictionary = ways.list[ways.seg_way[id]]
			var a: Vector3 = city.corner_pos(ways.seg_keys[id][0])
			var b: Vector3 = city.corner_pos(ways.seg_keys[id][1])
			var side := Vector3(-(b.z - a.z), 0.0, b.x - a.x).normalized()
			var half: float = float(w["width"]) * 0.5
			var steps := maxi(2, int(a.distance_to(b) / 3.0))
			var missed := 0
			var unbuilt := 0
			for n in range(1, steps):
				var c := a.lerp(b, float(n) / steps)
				for off: float in [-half, 0.0, half]:
					var p := c + side * off
					if not city.is_loaded(city.cell_of(p)):
						unbuilt += 1
						continue
					var hit := _ray_named(p.x, p.z, c.y + 3.0, c.y - 3.0, "WayDecks")
					deck_rays += 1
					if hit.is_empty():
						# A deck is one convex slab a square, cut at the square's edge, so a ray that
						# comes down exactly on that edge (508 + 14 x 3 m = 550 on col_-6_1) runs in
						# the face two slabs share and meets neither. Iteration 246 cast it again 1 mm
						# either side: 28.400 both, the deck's own height. So a miss is cast again
						# SEAM_NUDGE m before and after along the way: met at the deck's height both
						# times, it is a seam (said, not failed); a gap wider than twice that still fails.
						var along := (b - a).normalized()
						var before := _ray_named(p.x - along.x * SEAM_NUDGE, p.z - along.z * SEAM_NUDGE, c.y + 3.0, c.y - 3.0, "WayDecks")
						var after := _ray_named(p.x + along.x * SEAM_NUDGE, p.z + along.z * SEAM_NUDGE, c.y + 3.0, c.y - 3.0, "WayDecks")
						if not before.is_empty() and not after.is_empty() \
								and absf(before["position"].y - c.y) < 0.02 and absf(after["position"].y - c.y) < 0.02:
							deck_seams += 1
							continue
						missed += 1
						if deck_miss_where.size() < 6:      # (where it went down, and the first thing it met instead, so a red says why)
							var any := _ray_named(p.x, p.z, c.y + 3.0, c.y - 30.0, "")
							deck_miss_where.append("(%.1f, %.2f, %.1f), %.1f m across, %s" % [p.x, c.y, p.z, off,
								"nothing within 30 m" if any.is_empty() else "met %s at %.2f" % [any["collider"].name, any["position"].y]])
					elif absf(hit["position"].y - c.y) > deck_off:
						deck_off = absf(hit["position"].y - c.y)
						deck_off_where = "%s at (%.1f, %.1f), %.1f m across: %.3f against %.3f" % [w["name"], p.x, p.z, off, hit["position"].y, c.y]
			if missed > 0:
				deck_missed.append("%s from place %d: %d" % [w["name"], ways.seg_at[id], missed])
			if unbuilt > 0:
				deck_unbuilt.append("%s from place %d: %d" % [w["name"], ways.seg_at[id], unbuilt])
	_cost(ways)
	print("WAYS decks: %d in %d groups (decks within %.0f m of a group's first), the longest wait for a group's squares %.1f s%s" % [deck_ids.size(), groups.size(), DECK_GROUP, deck_waits, "; --ways-no-slab: every deck's solid body taken away" if no_slab else ""])
	var ground_rays := 0
	var ground_missed := 0
	var ground_off := 0.0
	var ground_where := ""
	var stretches_looked := 0
	var missed_by: Dictionary = {}
	var edge_slips := 0
	var missed_where := ""
	for id in ways.seg.size():
		if ways.seg[id][7] > 0.5:
			continue
		var a: Vector3 = city.corner_pos(ways.seg_keys[id][0])
		var b: Vector3 = city.corner_pos(ways.seg_keys[id][1])
		var cell = city._have(city.cell_of((a + b) * 0.5))
		if cell == null or cell["root"] == null:
			continue                 # (only what is built near the start and the decks)
		stretches_looked += 1
		var w: Dictionary = ways.list[ways.seg_way[id]]
		var side := Vector3(-(b.z - a.z), 0.0, b.x - a.x).normalized() * (float(w["width"]) * 0.5)
		for n in range(2, 9):
			var c := a.lerp(b, n / 10.0)
			if _beside_another(ways, id, Vector2(c.x, c.z), Vector2(side.x, side.z)):
				continue
			for s: float in [-1.0, 0.0, 1.0]:
				var p := c + side * s
				var here = city._have(city.cell_of(p))
				if here == null or here["root"] == null:
					continue             # (the square this point is in is not built)
				var hit := _ray_named(p.x, p.z, c.y + 30.0, c.y - 30.0, "Ground")
				ground_rays += 1
				if hit.is_empty():
					hit = _ray_named(p.x + 0.013, p.z + 0.017, c.y + 30.0, c.y - 30.0, "Ground")
					if not hit.is_empty():
						edge_slips += 1     # (a ray straight down exactly on an edge of the ground's triangles can slip through: not a hole)
				if hit.is_empty():
					ground_missed += 1
					var what := _ray_from(p.x, p.z, c.y + 30.0, c.y - 30.0)
					var by := "nothing" if what.is_empty() else str(what["collider"].name)
					missed_by[by] = int(missed_by.get(by, 0)) + 1
					if missed_where == "":
						missed_where = "%s at %s, square %s (live %s, has a Ground %s, height() %.2f)" % [w["name"], p.round(), city.cell_of(p), here["live"], here["root"].find_child("Ground", true, false) != null, city.height(p.x, p.z)]
				elif absf(hit["position"].y - c.y) > ground_off:
					ground_off = absf(hit["position"].y - c.y)
					ground_where = "%s at %s: %.2f against %.2f" % [w["name"], p.round(), hit["position"].y, c.y]
	city.extra_anchors.clear()
	_verdict("built", deck_missed.is_empty() and deck_unbuilt.is_empty() and deck_rays > 0 and deck_off < DECK_OFF_MAX and ground_missed == 0 and ground_off < Ways.LIFT - 0.02,
		"%d decks, %d rays down along and across them, %d decks missed somewhere%s, %d rays came down on the edge two slabs share and met the deck %.0f cm before and after (said, not failed), %d with squares not built in %.0f s%s, at most %.3f m from their height%s; %d stretches on the land built, %d rays down onto them, %d slipped through an edge of the ground's triangles and met it 2 cm aside, %d missed the ground%s, which is at most %.3f m from the road's slope (%s; the strip lies %.2f m above)" % [
			deck_ids.size(), deck_rays, deck_missed.size(), (" (" + ", ".join(deck_missed.slice(0, 6)) + "; the first rays that missed: " + "; ".join(deck_miss_where) + ")") if not deck_missed.is_empty() else "", deck_seams, SEAM_NUDGE * 100.0,
			deck_unbuilt.size(), DECK_WAIT, (" (" + ", ".join(deck_unbuilt.slice(0, 6)) + ")") if not deck_unbuilt.is_empty() else "", deck_off, (" (" + deck_off_where + ")") if deck_off_where != "" else "",
			stretches_looked, ground_rays, edge_slips, ground_missed, (" (first at %s; what they met first: %s)" % [missed_where, missed_by]) if ground_missed > 0 else "", ground_off, ground_where if ground_where != "" else "none", Ways.LIFT])

	# 8. The map draws every stretch.
	var view = main.get("map_view")
	_verdict("the map", view != null and int(view.stats.get("ways", 0)) == ways.seg.size(),
		"%d stretches of ways drawn on the map (%d read)" % [int(view.stats.get("ways", 0)) if view != null else -1, ways.seg.size()])

	_skip("the route", "It drives from the made town to the end of the made country road; on another map there is no pair of places it knows to be joined.")
	_skip("on_road", "It stands 30 m beside the made avenue, 250 m along it, and expects that avenue back.")
	_skip("on the deck", "It puts a crate and the player on the made avenue's bridge over the made ring; the decks of this map are checked by rays in \"built\".")

	# 9. Scattered trees stand clear of the ways.
	_trees_off_ways(ways)

	# 10. Lights at the six-arm corners (a way through a crossing of two streets).
	_six_arm_lights()

	# 11. Every installed map that has ways.
	_installed_maps()
	_finish(ANY_VERDICTS)


## Every corner where a way's two arms meet four street arms has lights of three phases
## (core/city.gd, six_arm_corners and signal_phase): a post for each arm traffic comes in
## along, facing it; through the whole round no two roads whose paths cross are let go
## together, no way's arm goes with a street's, and every arm gets its green. Then the
## way's own phase is taken out (city.signal_third), its arms going with the streets they
## are nearest in line with, and the same count must find clashes: the check can fail.
## `--signals-two` takes it out for the whole run, to show this verdict failing.
func _six_arm_lights() -> void:
	var corners: Array = city.six_arm_corners()
	if corners.is_empty():
		_verdict("six-arm lights", true, "no corner here where a way's two arms meet four street arms")
		return
	var named: Dictionary = {}
	for light in get_tree().get_nodes_in_group("traffic_lights"):
		named[str(light.name)] = light
	var lit := 0
	var posts := 0
	var facing_wrong: Array = []
	var no_post: Array = []
	var in_road: Array = []
	for j: Vector2i in corners:
		if not city.signals.has(j) or not city.signal_ways.has(j):
			continue
		lit += 1
		for n: Vector2i in _arms_in(j):
			var light = named.get("Light %d %d from %d %d" % [j.x, j.y, n.x, n.y])
			if light == null:
				no_post.append("%s from %s" % [j, n])
				continue
			posts += 1
			var going: Vector3 = ((city.corner_pos(j) - city.corner_pos(n)) * Vector3(1, 0, 1)).normalized()
			var faces: Vector3 = -light.global_transform.basis.z
			if Vector3(faces.x, 0, faces.z).normalized().dot(going) < 0.99:
				facing_wrong.append("%s from %s" % [j, n])
			if city._in_other_road(j, n, light.global_position):
				in_road.append("%s from %s" % [j, n])
	var third_was: bool = city.signal_third
	city.signal_third = true
	var shown := _six_arm_round(corners)
	city.signal_third = false
	var without := _six_arm_round(corners)
	city.signal_third = third_was
	if not third_was:
		shown = without
	var some: Array = []
	for f in [no_post, facing_wrong, in_road]:
		some.append((" (" + ", ".join(f.slice(0, 4)) + ")") if not f.is_empty() else "")
	_verdict("six-arm lights", lit == corners.size() and no_post.is_empty() and facing_wrong.is_empty() and in_road.is_empty()
			and shown["clash"] == 0 and shown["never"] == 0 and shown["way_with_street"] == 0 and without["clash"] > 0,
		"%d six-arm corners (first %s), %d with lights of three phases; %d posts, %d missing%s, %d not facing their arm%s, %d standing in another road's lanes%s; through the round of %d steps (green %s s, amber %s s, all red %s s): %d times roads whose paths cross go together, %d arms never green, %d steps a way's arm goes with a street's; with the way's own phase taken out, %d clashes (must be more than 0)%s" % [
			corners.size(), corners[0], lit, posts, no_post.size(), some[0], facing_wrong.size(), some[1], in_road.size(), some[2],
			city.SIGNAL_ROUND, city.signal_times()[0], city.signal_times()[1], city.signal_times()[2],
			shown["clash"], shown["never"], shown["way_with_street"], without["clash"],
			"" if third_was else "; THE THIRD PHASE IS OFF FOR THIS RUN (--signals-two)"])


## Every road into j that traffic comes in along (one-way stretches out of j are left out).
func _arms_in(j: Vector2i) -> Array:
	return city.arms(j).filter(func(n): return city.roads.get(n, []).has(j))


## Through every step of the lights' round at these corners: how often two roads whose
## paths cross show anything but red together, how many arms are never let go, and at
## how many steps a way's arm goes with a street's.
func _six_arm_round(corners: Array) -> Dictionary:
	var out := {"clash": 0, "never": 0, "way_with_street": 0}
	for j: Vector2i in corners:
		if not city.signals.has(j):
			continue
		var arms_in := _arms_in(j)
		var went: Dictionary = {}
		for step in city.SIGNAL_ROUND:
			var going: Array = []
			var way_go := false
			var street_go := false
			for n: Vector2i in arms_in:
				if city.light_for(n, j, step) != "red":
					going.append(((city.corner_pos(j) - city.corner_pos(n)) * Vector3(1, 0, 1)).normalized())
					went[n] = true
					if city.is_way(n, j):
						way_go = true
					else:
						street_go = true
			for p in going.size():
				for q in range(p + 1, going.size()):
					if absf(going[p].dot(going[q])) < 0.9:
						out["clash"] += 1
			if way_go and street_go:
				out["way_with_street"] += 1
		out["never"] += arms_in.size() - went.size()
	return out


## No tree of a scatter stands within half a way's width plus city.WAY_ROOM of its middle
## line (core/city.gd, on_way_strip), counted over every square that holds a stretch and
## the eight round each; and trees still stand, both in those squares and in open country
## away from any way. The map's open country is given TEST_SCATTER for this when its own
## "scatter" is empty (the made map's is, and region.json's may be), and the same squares
## are counted with "anywhere": true, which keeps nothing clear, to show that the count
## can find a tree on a way: there must be some.
const TEST_SCATTER := {"kind": "tree", "count": 12, "area": [-50, -50, 50, 50], "gap": 4, "height": [5, 9], "seed": 7}

func _trees_off_ways(ways: RefCounted) -> void:
	var started := Time.get_ticks_msec()
	var own: Array = city.country.get("scatter", []) if city.has_country else []
	var lent: bool = city.has_country and not own.any(func(e): return e is Dictionary and str(e.get("kind", "tree")) == "tree")
	if lent:
		city.country["scatter"] = own + [TEST_SCATTER]
	var near: Dictionary = {}
	for k: Vector2i in ways.in_cell:
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				near[k + Vector2i(dx, dz)] = true
	var bands := func(k: Vector2i) -> Array:       # worked out here, not with city._way_bands
		var out: Array = []
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				for st: Dictionary in ways.strips(k + Vector2i(dx, dz)):
					var line: PackedVector3Array = st["line"]
					out.append([Vector2(line[0].x, line[0].z), Vector2(line[1].x, line[1].z), float(st["width"]) * 0.5 + city.WAY_ROOM, st["name"]])
		return out
	var trees := 0
	var on_way := 0
	var unguarded := 0
	var squares := 0
	var worst := ""
	for k: Vector2i in near:
		var cell = city.cell_at(k)
		if cell == null:
			continue
		var here: Array = []
		var got := false
		for s in cell["block"].get("scatter", []):
			if not s is Dictionary or str(s.get("kind", "tree")) != "tree":
				continue
			if not got:
				here = bands.call(k)
				got = true
				squares += 1
			var o: Vector3 = city.origin(k)
			var loose: Dictionary = s.duplicate()
			loose["anywhere"] = true
			# ("anywhere" does not lift the rules "lands" and "where": scatter_spots would still return nothing
			# for a scatter that has them, and the control would count 0 unguarded trees whatever it guards.)
			loose.erase("lands")
			loose.erase("where")
			for pass_ in 2:
				for spot in city.scatter_spots(k, s if pass_ == 0 else loose):
					var p := Vector2(o.x + spot[0].x, o.z + spot[0].z)
					if pass_ == 0:
						trees += 1
					for b: Array in here:
						var d := p.distance_to(Geometry2D.get_closest_point_to_segment(p, b[0], b[1]))
						if d < b[2] - 0.001:
							if pass_ == 1:
								unguarded += 1
							else:
								on_way += 1
								if worst == "":
									worst = "first at %s, %.1f m from the middle of %s (reach %.1f)" % [p.round(), d, b[3], b[2]]
							break
	# Away from every way: open country squares with no stretch within a square of them.
	var away := 0
	var away_squares := 0
	if city.has_country:
		var r := 0
		for k: Vector2i in near:
			r = maxi(r, maxi(absi(k.x), absi(k.y)))
		for i in range(-r, r + 1, 7):
			for j in range(-r, r + 1, 7):
				var k := Vector2i(i, j)
				if near.has(k) or city.cells.has(k) or away_squares >= 60:
					continue
				var cell = city.cell_at(k)
				if cell == null:
					continue
				away_squares += 1
				for s in cell["block"].get("scatter", []):
					if s is Dictionary and str(s.get("kind", "tree")) == "tree":
						away += city.scatter_spots(k, s).size()
	if lent:
		city.country["scatter"] = own
	_verdict("trees off the ways", squares > 0 and on_way == 0 and unguarded > 0 and trees > 0 and away > 0,
		"%s; %d squares on or by a way with a tree scatter, %d trees in them, %d within half a way's width plus %.0f m of its middle%s; with nothing kept clear %d would be (the count can find them); %d trees in %d squares of open country away from any way; %.1f s" % [
			"the map's open country lent a scatter for this" if lent else "the map's own scatter", squares, trees, on_way, city.WAY_ROOM, (" (" + worst + ")") if worst != "" else "", unguarded, away, away_squares, (Time.get_ticks_msec() - started) / 1000.0])


## Enough of a city for core/ways.gd to read a map's ways without building the map:
## where the corners are and how high the land is between them (no rolling, no blocks).
class Stub extends Node:
	var cell_size := 100.0
	var map: Dictionary = {}
	var roads: Dictionary = {}
	var _ranks: Dictionary = {}
	var ways: RefCounted
	var _h: Dictionary = {}
	var _low := -6.0

	func take(def: Dictionary) -> void:
		map = def
		cell_size = float(def.get("cell_size", 100.0))
		_low = float(def.get("seabed", float(def.get("water_level", 0.0)) - 6.0))
		var heights: Dictionary = def.get("heights", {})
		var first: Array = heights.get("origin", [0, 0])
		var rows: Array = heights.get("rows", [])
		for j in rows.size():
			for i in rows[j].size():
				_h[Vector2i(int(first[0]) + i, int(first[1]) + j)] = float(rows[j][i])

	func _road_key(a: Vector2i, b: Vector2i) -> Vector4i:
		return Vector4i(a.x, a.y, b.x, b.y) if a < b else Vector4i(b.x, b.y, a.x, a.y)

	func arms(j: Vector2i) -> Array:
		var out: Array = roads.get(j, [])
		return out + ways.into[j] if ways != null and ways.into.has(j) else out

	func corner_height(n: Vector2i) -> float:
		return _h.get(n, _low)

	func graded_height(x: float, z: float) -> float:
		return base_height(x, z)      # (no roll here to leave out)

	func base_height(x: float, z: float) -> float:
		var fi := x / cell_size + 0.5
		var fj := z / cell_size + 0.5
		var i := floori(fi)
		var j := floori(fj)
		return lerpf(lerpf(corner_height(Vector2i(i, j)), corner_height(Vector2i(i + 1, j)), fi - i), lerpf(corner_height(Vector2i(i, j + 1)), corner_height(Vector2i(i + 1, j + 1)), fi - i), fj - j)

	const ROAD_HALF := 7.0           # (city.ROAD_HALF)

	func corner_flat(n: Vector2i) -> Vector2:
		var p := corner_pos(n)
		return Vector2(p.x, p.z)

	func corner_pos(n: Vector2i) -> Vector3:
		if n.y == 1 << 20:           # (Ways.ROW)
			return ways.pos(n)
		return Vector3((n.x - 0.5) * cell_size, corner_height(n), (n.y - 0.5) * cell_size)


## The look (mods/base/ways/ways_look.json) is drawn, not the plain strip: in the squares
## built now, the street things and lamps of every kind the look gives some to, and the
## paint's white in the paving's colours.
func _look_drawn(ways: RefCounted) -> void:
	var kinds_with_things: Dictionary = {}
	var kinds_drawn: Dictionary = {}
	var lamps := 0
	var painted := 0
	var white := Color("#e8e6df")
	var colours: Dictionary = {}     # "kind part" -> what the file gives and what is drawn
	var off_colour: Array = []
	var read_as := "?"
	var no_srgb := OS.get_cmdline_user_args().has("--ways-linear-colours")
	if no_srgb and ways._material != null:
		ways._material.vertex_color_is_srgb = false     # (shows the verdict can fail: the material as it was before this fix)
	for k: Vector2i in ways.in_cell:
		var cell = city._have(k)
		if cell == null or cell["root"] == null:
			continue
		for st: Dictionary in ways.strips(k):
			var look: Dictionary = ways.look_of(str(st["kind"]))
			if not st["deck"]:
				for spec in look.get("pieces", []):
					if str(spec.get("on", "both")) != "deck" and (str(spec.get("where", "")) != "median" or float(st["median"]) >= float(spec.get("median_min", 0.01))):
						kinds_with_things[str(spec["id"]).get_slice(":", 1)] = st["kind"]
		var things: Node = cell["root"].get_node_or_null("WayThings")
		if things != null:
			for mm: Node in things.get_children():
				if mm is MultiMeshInstance3D:
					kinds_drawn[str(mm.name)] = true
		for c: Node in cell["root"].get_children():      # (item 236: a kind with a "sweep" is drawn as one run, in a WayRails mesh)
			if c is MeshInstance3D and String(c.name).begins_with("WayRails"):
				for n in c.get_meta("kinds", []):
					kinds_drawn[str(n)] = true
		var lamp_body: Node = cell["root"].get_node_or_null("WayLamps")
		if lamp_body != null:
			lamps += lamp_body.get_children().filter(func(n): return n is OmniLight3D).size()
		var drawn: Node = cell["root"].get_node_or_null("Ways")
		if drawn is MeshInstance3D and drawn.mesh != null and drawn.mesh.get_surface_count() > 0:
			var cols = drawn.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
			if cols is PackedColorArray and Array(cols).any(func(c): return c.is_equal_approx(white)):
				painted += 1
			# The colours as the file gives them: the file's are sRGB (as a colour picker
			# shows them), so the material must read the vertex colours as sRGB; what it
			# draws, taken back to sRGB, must be the file's colour.
			var mat: Material = drawn.material_override
			var as_srgb: bool = mat is BaseMaterial3D and mat.vertex_color_is_srgb
			read_as = "sRGB" if as_srgb else "linear"
			for st: Dictionary in ways.strips(k):
				var look: Dictionary = ways.look_of(str(st["kind"]))
				var named := {}
				if look.get("surface") is Dictionary and look["surface"].has("color"):
					named["paving"] = str(look["surface"]["color"])
				if look.get("kerb") is Dictionary:
					named["kerb"] = str(look["kerb"].get("color", "#a19e95"))
					named["pavement"] = str(look["kerb"].get("pavement_color", "#8d8d88"))
				for part: String in named:
					var label := "%s %s" % [st["kind"], part]
					if colours.has(label):
						continue
					var want := Color(named[part])
					if not (cols is PackedColorArray and Array(cols).any(func(c): return c.is_equal_approx(want))):
						continue
					# The albedo the renderer works with is linear: sRGB-read colours are converted, others taken as they are.
					var linear: Color = want.srgb_to_linear() if as_srgb else want
					var shown := linear.linear_to_srgb()
					colours[label] = "file %s, drawn %s" % [_rgb(want), _rgb(shown)]
					if absf(shown.r - want.r) > 0.01 or absf(shown.g - want.g) > 0.01 or absf(shown.b - want.b) > 0.01:
						off_colour.append(label)
	print("WAYS colours (the ways' material reads its vertex colours as %s%s): %s" % [read_as, "; --ways-linear-colours: the material put back to linear" if no_srgb else "", "; ".join(colours.keys().map(func(n): return "%s: %s" % [n, colours[n]]))])
	_verdict("the look", not kinds_with_things.is_empty() and kinds_with_things.keys().all(func(n): return kinds_drawn.has(n)) and lamps > 0 and painted > 0 and colours.size() >= 3 and off_colour.is_empty(),
		"street things the looks give the ways on the land here: %s; drawn: %s; %d lamp lights; %d squares with white paint; %d of the look's colours found drawn, %d not as the file gives them%s" % [kinds_with_things.keys(), kinds_drawn.keys(), lamps, painted, colours.size(), off_colour.size(), (" (" + ", ".join(off_colour) + ")") if not off_colour.is_empty() else ""])


static func _rgb(c: Color) -> String:
	return "(%d, %d, %d)" % [roundi(c.r * 255.0), roundi(c.g * 255.0), roundi(c.b * 255.0)]


## What the ways cost the squares built now that have some: draws (a surface of a mesh, or of
## the mesh a batch repeats) and solid shapes, under the nodes core/ways.gd makes ("Way...").
## Said, not judged: the numbers before and after a change to the drawing go in the DEVLOG.
func _cost(ways: RefCounted) -> void:
	var squares := 0
	var draws := 0
	var shapes := 0
	var most_draws := 0
	var most_shapes := 0
	var bodies := 0
	var most_bodies := 0
	for k: Vector2i in ways.in_cell:
		var cell = city._have(k)
		if cell == null or cell["root"] == null:
			continue
		var d := 0
		var b := 0
		var o := 0
		for top: Node in cell["root"].get_children():
			if not str(top.name).begins_with("Way"):
				continue
			for n: Node in [top] + top.find_children("*", "", true, false):
				if n is MeshInstance3D and n.mesh != null:
					d += n.mesh.get_surface_count()
				elif n is MultiMeshInstance3D and n.multimesh != null and n.multimesh.mesh != null:
					d += n.multimesh.mesh.get_surface_count()
				elif n is CollisionShape3D:
					b += 1
				elif n is CollisionObject3D:
					o += 1
		squares += 1
		bodies += o
		most_bodies = maxi(most_bodies, o)
		draws += d
		shapes += b
		most_draws = maxi(most_draws, d)
		most_shapes = maxi(most_shapes, b)
	print("WAYS cost: %d squares with ways built; draws %.1f a square (at most %d), bodies %.1f a square (at most %d), solid shapes %.1f a square (at most %d)" % [
		squares, draws / maxf(1.0, squares), most_draws, bodies / maxf(1.0, squares), most_bodies, shapes / maxf(1.0, squares), most_shapes])


## The squares' streets as ways (Iteration 159, Part 2, S3), read as the game reads a look,
## though no map uses them yet: "street" and "main_street" reach exactly as far as the ground
## shader paints a street (paved to ROAD_HALF, the pavement out to the lot's edge), their
## colours are colours, and their centre paint lies where the shader's line does.
## (`--ways-break-street` reads them 0.1 m wide of the shader, and this must fail.)
func _street_looks(ways: RefCounted) -> void:
	var off := 0.1 if OS.get_cmdline_user_args().has("--ways-break-street") else 0.0
	var notes: Array = []
	var ok := true
	for kind: String in ["street", "main_street"]:
		var look: Dictionary = ways.look_of(kind)
		if look.is_empty():
			ok = false
			notes.append("%s: no look" % kind)
			continue
		var lanes := int(look.get("lanes", 0))
		var half := lanes * Ways.LANE * 0.5
		var paved: float = half + float(look.get("shoulder", -1.0)) + off
		var outer: float = half + ways.outside(kind) + off
		var want_outer: float = city.cell_size * 0.5 - city.LOT
		var cols: Array = [look.get("surface", {}).get("color", ""), look.get("kerb", {}).get("color", ""), look.get("kerb", {}).get("pavement_color", "")]
		for p in look.get("paint", []):
			cols.append(p.get("color", ""))
		var bad_cols := cols.filter(func(c): return not Color.html_is_valid(str(c)))
		var lines: Array = []
		for p in look.get("paint", []):
			if str(p.get("at", "")) == "centre":
				lines.append_array(Ways.paint_lines({"width": lanes * Ways.LANE, "median": 0.0, "one_way": false, "lanes": lanes}, p))
		var want_lines: Array = [-0.2, 0.2] if kind == "main_street" else [0.0]
		var lines_ok := lines.size() == want_lines.size()
		for i in mini(lines.size(), want_lines.size()):
			lines_ok = lines_ok and absf(float(lines[i]) - float(want_lines[i])) < 0.005
		var good := lanes >= 2 and absf(paved - city.ROAD_HALF) < 0.005 and absf(outer - want_outer) < 0.005 and bad_cols.is_empty() \
			and lines_ok and look.get("crossings") is Dictionary
		ok = ok and good
		notes.append("%s: lanes %d, paved %.2f (the shader's %.2f), outer %.2f (%.2f), centre lines at %s%s" % [kind, lanes, paved, city.ROAD_HALF, outer, want_outer, lines,
			(", colours not read: %s" % [bad_cols]) if not bad_cols.is_empty() else ""])
	_verdict("street looks", ok, "; ".join(notes))


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("WAYS %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


## Wait until nothing is waiting to be built or brought to life (or `most` seconds have gone).
func _settled(most: float) -> void:
	var began := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - began < most * 1000.0:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout


func _ray_from(x: float, z: float, top: float, bottom: float) -> Dictionary:
	return city.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, top, z), Vector3(x, bottom, z)))


## The middle of a deck stretch.
func _deck_mid(ways: RefCounted, id: int) -> Vector3:
	return (city.corner_pos(ways.seg_keys[id][0]) + city.corner_pos(ways.seg_keys[id][1])) * 0.5


## Points along a deck stretch, no more than 50 m apart, its ends included: the squares
## under them are the ones its rays need.
func _deck_points(ways: RefCounted, id: int, apart: float = 50.0) -> Array:
	var a: Vector3 = city.corner_pos(ways.seg_keys[id][0])
	var b: Vector3 = city.corner_pos(ways.seg_keys[id][1])
	var n := maxi(1, ceili(a.distance_to(b) / apart))
	var out: Array = []
	for i in n + 1:
		out.append(a.lerp(b, float(i) / n))
	return out


## A ray straight down that passes through whatever is not called `name` (a tree, a car)
## and returns where it meets the first thing that is, or {}.
func _ray_named(x: float, z: float, top: float, bottom: float, name: String) -> Dictionary:
	var space: PhysicsDirectSpaceState3D = city.get_world_3d().direct_space_state
	var query := PhysicsRayQueryParameters3D.create(Vector3(x, top, z), Vector3(x, bottom, z))
	var skip: Array[RID] = []
	for n in 8:
		query.exclude = skip
		var hit: Dictionary = space.intersect_ray(query)
		if hit.is_empty() or name == "" or str(hit["collider"].name) == name:
			return hit
		skip.append(hit["rid"])
	return {}


func _ground_side(w: Dictionary, a: Vector3, b: Vector3) -> Vector3:
	var reach := float(w["width"]) * 0.5 + maxf(Ways.VERGE, float(w.get("shoulder", Ways.VERGE)))
	return Vector3(-(b.z - a.z), 0.0, b.x - a.x).normalized() * reach


# Keep the old exclusion for ordinary roads. A wider road's extra reach only matters
# where it can shape one of the three places actually measured.
func _default_level(ways: RefCounted, id: int) -> float:
	var w: Dictionary = ways.list[ways.seg_way[id]]
	if not w.has("shoulder") and Ways.lane_width(w) == Ways.LANE:
		return ways.seg[id][6]
	var half := (int(w["lanes"]) * Ways.LANE + float(w["median"])) * 0.5 + float(w["parking"])
	return half + ways.outside(str(w["kind"])) + Ways.LEVEL


func _beside_another(ways: RefCounted, id: int, p: Vector2, side: Vector2) -> bool:
	var k := Vector2i(roundi(p.x / 100.0), roundi(p.y / 100.0))
	var own := _default_level(ways, id)
	for j in range(-1, 2):
		for i in range(-1, 2):
			for other in ways.in_cell.get(k + Vector2i(i, j), PackedInt32Array()):
				if ways.seg_way[other] == ways.seg_way[id] or ways.seg[other][7] > 0.5:
					continue
				var a := Vector2(ways.seg[other][0], ways.seg[other][1])
				var d := Vector2(ways.seg[other][2], ways.seg[other][3]) - a
				var other_level := _default_level(ways, other)
				var t := clampf((p - a).dot(d) / d.length_squared(), 0.0, 1.0)
				if p.distance_to(a + d * t) < other_level + ways.BLEND + own:
					return true
				if own == ways.seg[id][6] and other_level == ways.seg[other][6]:
					continue
				var reach: float = ways.seg[other][6] + ways.seg[other][9]
				for probe: Vector2 in [p, p - side, p + side]:
					t = clampf((probe - a).dot(d) / d.length_squared(), 0.0, 1.0)
					if probe.distance_to(a + d * t) < reach:
						return true
	return false


# How high the avenue's deck is, this far along from its foot at 700 m: climbing for
# 100 m, level for 100 m over the ring, and down for 100 m.
## The avenue's deck's height this far past its foot (CORNER_DECK along): up to the top at
## 800 m, level to 900 m, down to the far foot at 1,000 m.
func _deck_height(along: float, foot: float, top: float, far_foot: float) -> float:
	var up := 800.0 - CORNER_DECK
	if along < up:
		return lerpf(foot, top, along / up)
	if along < up + 100.0:
		return top
	return lerpf(top, far_foot, (along - up - 100.0) / 100.0)


## How far along the avenue its place n is (every 100 m, but the bank top on the corner).
static func _avenue_along(n: int) -> float:
	return CORNER_DECK if n == 7 else n * 100.0


# The junctions a way by road passes, from its points (its first and last are places on a road, not junctions).
func _keys_of(points: PackedVector3Array) -> Array:
	var out: Array = []
	for i in range(1, points.size() - 1):
		var best = null
		var p := Vector2(points[i].x, points[i].z)
		for key: Vector2i in city.roads:
			if city.corner_flat(key).distance_to(p) < 0.01:
				best = key
				break
		out.append(best)
	return out


# Is every step of a run of junctions one that may be driven?
func _drivable(keys: Array) -> bool:
	for n in keys.size() - 1:
		if keys[n] == null or keys[n + 1] == null or not city.roads[keys[n]].has(keys[n + 1]):
			return false
	return not keys.is_empty()


func _length(points: PackedVector3Array) -> float:
	var total := 0.0
	for i in range(1, points.size()):
		total += Vector2(points[i].x - points[i - 1].x, points[i].z - points[i - 1].z).length()
	return total
