extends Node
## Buses: a service along the streets, stopping at the bus shelters (queue item 175; walaby,
## 2026-12-07: "We have a bus stop but we don't have a bus"). The host's.
##
## A route is a file in a mod's buses/ folder:
##     { "name": "Town line", "vehicle": "base:bus", "stop_kind": "base:bus_shelter",
##       "from": [0, 0], "within": 800, "stops": 6,      its stops: the shelters of that kind within
##                                                       that many metres of "from", the nearest first
##       "dwell": 5.0,          seconds a bus stands with its doors open at each stop, at least
##       "wait_most": 12.0,     ...and at most, while people are still walking to its door
##       "waiting": [1, 3],     how many people wait at a stop a bus is coming to (when none are)
##       "riding": [1, 3],      how many are aboard a bus when it is sent out
##       "off_after": [1, 3],   how many stops a person rides
##       "driverless": true,    nobody at the wheel: Megacorp runs it, an empty cab (item 321; the vehicle's "driverless" says the same for any car the game drives)
##       "color": "#2f6d9e" }
## A line a map places (item 798) says "placed": true and gives no "from", "within" or "stops" count: it
## runs only on a map that lists it under "bus_lines", with its stops as places [x, z] at the kerb, in
## the order they are served (lines_of, _placed_route; mods/base/buses/street_line.json, tools/bus_street.gd):
##     "bus_lines": [ {"id": "high_street", "line": "base:street_line", "stops": [[-200, -43], [-100, -43], ...]} ]
## Any line may also have:
##       "hours": [5.5, 23.5],  the game's hours it runs (to before from: past midnight); no bus is sent out outside them
##       "headway": 600,        seconds between buses at a stop: it keeps out (a round's time) / headway buses, at least
##       "cruise": 8.0,         one, at most "most"; a round's time is its length at "cruise" m/s and "dwell" at each stop.
##       "most": 4              Without a headway, the rule base:buses says how many.
## A line in the country, with a timetable (Wend County's works bus: mods/base/buses/works_line.json, tools/nw_festival.gd):
##       "ways": true,          it may drive the map's own roads (core/ways.gd) too, and turn round where one ends
##       "calls": [ {"stop": 0, "at": 5.583, "leaves": 5.667}, {"stop": 0, "at": 6.417} ]
##                              the hours (on the game's clock) a bus comes to a stop, the first of its stops being 0, and
##                              the hour it leaves, never sooner. With calls it has no headway: a bus is sent out for each
##                              call a player is near enough to see, and drives its whole round while somebody is near it.
## The stops are found from the map (city.street_things, the same on every machine): a shelter
## stands on the kerb of a street, and the bus stops in the lane beside it, the street driven the
## way that has the shelter on its right (traffic keeps right). Shelters too near a junction for a
## bus to stand clear of it are left out, and so are the motorways. Between two stops the bus takes
## the fewest streets, never turning back; the last stop leads back to the first, so a route is a
## loop of junctions.
##
## A bus is a vehicle (mods/base/vehicles/bus.json) driven by the traffic script with the other
## cars (mods/base/scripts/ambient.gd), so it keeps to its lane, stops at the lights and lines,
## gives way and waits behind what is ahead, as they do. This script only says which way it turns
## at each junction (next_of), where it is to stop (halt_for) and when it may go on (holding).
## Its "service" in the vehicle file says where people stand inside it ("inside") and its doors
## are the vehicle's shared `doors_open`. The people riding are kept in its space by core/aboard.gd
## and core/npc.gd ("aboard"), as on the metro (item 173: carried, not running in place).
##
## The rule base:buses is how many buses each route keeps awake: each is sent out on its route
## where no player is near enough to see it appear (the traffic's reach), and is taken away when
## it is past the traffic's reach of every player. 0: no buses.
## A player takes a seat with B (core/player.gd, the vehicle's "passengers"), or with the use key at
## a passenger door (item 230: the bus's "drive_doors" give the wheel only from the driver's door,
## core/offers.gd). The use key at the driver's door takes the wheel: then it is the player's (a theft, as any car taken from its driver) and leaves
## the service; whoever is aboard stays aboard. A hard crash throws the people aboard out.
##
## The map (core/map_view.gd) draws each route's loop and stops from map_routes(), on every machine:
## the routes are worked out from the map alone, so a guest has the same ones as the host.
##
## Tests: `--buses-off` keeps the service from running (tools/bus.gd must then FAIL).
## Events: bus_stopped {vehicle, stop, boarded, left}.

const ViewCone := preload("res://core/view_cone.gd")
const THROW_DV := 7.0        # m/s: a change of speed in one step this big throws the people aboard out
const DOOR_NEAR := 1.6        # metres from the door at which someone walking to it gets on
const WALK_MOST := 9.0        # seconds anyone is given to walk to the door
const ALIGHT_CLEAR := 2.5     # seconds before someone who got off can touch the bus again...
const ALIGHT_MOST := 12.0     # ...or longer while they still stand against its side (_against), up to this many
const ALIGHT_ROOM := 0.6      # metres out from its sides and ends that count as against it

var off := OS.get_cmdline_user_args().has("--buses-off")
const OUT_ALONG := [0.0, -1.0, -2.0, 1.0, -3.0, -4.0, 2.0]   # metres along the bus from its door tried, in turn, for someone getting off (_out_place)
const OUT_RADIUS := 0.32         # the room a person getting off needs, m (a little over a pedestrian's own)
const OUT_LIFT := 0.15           # put a hand's breadth over the surface (a kerb's lip): they settle onto it
var _break_air := OS.get_cmdline_user_args().has("--bus-break=air")     # made fault: people waiting put 9 m up, and again round a bus standing at their stop, as before item 256 (tools/bus.gd must FAIL)
var _break_reboard := OS.get_cmdline_user_args().has("--bus-break=reboard")   # made fault: those just put off may be called straight back on, as before item 438
var _break_slowmap := OS.get_cmdline_user_args().has("--busdoor-break=slowmap")   # made fault: an empty map_routes() answer not kept, as before item 462 (tools/busdoor.gd's B6 must FAIL)
var _break_order := OS.get_cmdline_user_args().has("--bus-break=order")   # made fault: a map's stops served nearest first, not in its order (item 798: tools/bus_street.gd must FAIL)
var _break_hours := OS.get_cmdline_user_args().has("--bus-break=hours")   # made fault: a route's hours not kept (item 798: tools/bus_street.gd must FAIL)
var _break_early := OS.get_cmdline_user_args().has("--break=early")   # made fault: a timetable's bus does not wait for its hour (tools/nw_festival.gd must FAIL)
var _break_twice :=OS.get_cmdline_user_args().has("--bus-break=twice")   # made fault: those called to a door left among the traffic's walkers too, as before item 260 (tools/weathers_people.gd's P2b must FAIL)
var routes: Array = []        # [{id, def, path: [Vector2i], stops: [{leg, along, at, waiting: []}], vehicle}]
var buses: Array = []         # the traffic script's entries for the buses awake (ambient.cars), with this script's keys
var stats := {"routes": 0, "stops": 0, "buses_sent": 0, "buses_gone": 0, "doors_opened": 0, "boarded": 0, "left": 0,
	"missed": 0, "thrown": 0, "stolen": 0, "waiting_put": 0}
var _built := false
var _map_cache = null         # map_routes(), worked out once
var _warm := 1.5
var _timer := 0.0
var _clear_later: Array = []  # [[npc, bus, seconds left]]: someone who got off, kept from touching it for a moment


func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	if off or main == null or not multiplayer.is_server() or not main.get("in_game"):
		return
	var ambient: Node = Hooks.get_node_or_null("base_ambient")
	if ambient == null or main.get("city") == null:
		return
	if _warm > 0.0:
		_warm -= delta
		return
	if not _built:
		_built = true
		build(main.city, ambient)
	_step(main, ambient, delta)
	_timer -= delta
	if _timer <= 0.0:
		_timer = 0.5
		_keep(main, ambient)


# --- the routes ---

func build(city: Node, ambient: Node) -> void:
	routes.clear()
	_map_cache = null             # the map's routes worked out again, from the host's running ones
	var all: Dictionary = lines_of(city)
	for id in all:
		var r: Dictionary = all[id]
		var made := _route(city, ambient, str(id), r)
		if made.is_empty():
			print("BUSES route %s: not enough stops found" % id)
			continue
		routes.append(made)
		stats["routes"] += 1
		stats["stops"] += (made["stops"] as Array).size()
		print("BUSES route %s (%s): %d stops, a loop of %d streets, %.0f m" % [id, r.get("name", id), made["stops"].size(), made["path"].size(), float(made["length"])])


## The routes this map runs, id -> its definition: every file in buses/, but for those marked
## "placed": true, which run only where a map lists them under "bus_lines" (item 798), with their stops
## given there, in the order they are served:
##     "bus_lines": [ {"id": "high_street", "line": "base:street_line", "stops": [[x, z], ...]} ]
## The entry's own keys (any of the line's: "hours", "headway", "dwell", "color", ...) win over the line's.
func lines_of(city: Node) -> Dictionary:
	var out := {}
	var all: Dictionary = Mods.data("buses")
	for id in all:
		if not bool((all[id] as Dictionary).get("placed", false)):
			out[id] = all[id]
	var m: Dictionary = {}
	if city != null and city.get("map") is Dictionary:
		m = city.get("map")
	for e in m.get("bus_lines", []):
		if not e is Dictionary or not all.has(str(e.get("line", ""))):
			print("BUSES a map's line has no line of that name in buses/: %s" % str(e))
			continue
		var r: Dictionary = (all[str(e["line"])] as Dictionary).duplicate(true)
		r.merge(e, true)
		out[str(e.get("id", e["line"]))] = r
	return out


## Whether a route runs at this hour: its "hours" [from, to] on the game's clock (to before from: past
## midnight); every hour when it has none.
static func in_hours(def: Dictionary, hour: float) -> bool:
	var h = def.get("hours")
	if not h is Array or (h as Array).size() < 2:
		return true
	var a := float(h[0])
	var b := float(h[1])
	return (hour >= a and hour < b) if a <= b else (hour >= a or hour < b)


## How many buses a route keeps out: the time a round takes (its length at its "cruise" m/s and its
## dwell at each stop) over its "headway" (seconds between buses at a stop), at least one, at most its
## "most"; with no headway, the rule base:buses. None outside its hours, nor with the rule at 0.
func wanted(r: Dictionary, rule: int, hour: float) -> int:
	var def: Dictionary = r["def"]
	if rule <= 0 or (not in_hours(def, hour) and not _break_hours):
		return 0
	if def.has("calls"):
		return 99                    # (as many as are on the road: _call sends each out)
	if not def.has("headway"):
		return rule
	var round_secs: float = float(r["length"]) / float(def.get("cruise", 8.0)) + (r["stops"] as Array).size() * float(def.get("dwell", 5.0))
	return clampi(ceili(round_secs / maxf(float(def["headway"]), 1.0)), 1, int(def.get("most", 6)))


func _route(city: Node, ambient: Node, id: String, r: Dictionary) -> Dictionary:
	var vid := str(r.get("vehicle", "base:bus"))
	if not Mods.defs.has(vid):
		return {}
	if r.get("stops") is Array:
		return _placed_route(city, ambient, id, r, vid)
	var kind := str(r.get("stop_kind", "base:bus_shelter"))
	var f: Array = r.get("from", [0, 0])
	var centre := Vector3(float(f[0]), 0, float(f[1]))
	var within := float(r.get("within", 800.0))
	var kc: Vector2i = city.cell_of(centre)
	var n := ceili(within / float(city.cell_size))
	var found: Array = []
	var legs_seen: Dictionary = {}
	for dx in range(-n, n + 1):
		for dz in range(-n, n + 1):
			var k := kc + Vector2i(dx, dz)
			if not city.in_map(k) or not city.cells.has(k):
				continue
			var o: Vector3 = city.origin(k)
			for t in city.street_things(k):
				if str(t["id"]) != kind:
					continue
				var at: Vector3 = o + (t["xform"] as Transform3D).origin
				if Vector2(at.x - centre.x, at.z - centre.z).length() > within:
					continue
				var leg := _kerb_leg(city, ambient, at)
				if leg.is_empty() or legs_seen.has([leg["a"], leg["b"]]):
					continue
				legs_seen[[leg["a"], leg["b"]]] = true
				found.append(leg)
	if found.size() < 2:
		return {}
	found.sort_custom(func(x, y): return Vector2(x["at"].x - centre.x, x["at"].z - centre.z).length() < Vector2(y["at"].x - centre.x, y["at"].z - centre.z).length())
	# The nearest stop first, then each time the nearest of the rest that can be driven to.
	var order: Array = [found.pop_front()]
	var legs: Array = []          # the junctions from each stop to the next
	while order.size() < int(r.get("stops", 6)) and not found.is_empty():
		var last: Dictionary = order[-1]
		found.sort_custom(func(x, y): return last["at"].distance_to(x["at"]) < last["at"].distance_to(y["at"]))
		var took := false
		for i in mini(found.size(), 6):
			var way := _streets(city, last["a"], last["b"], found[i]["a"], found[i]["b"])
			if not way.is_empty():
				legs.append(way)
				order.append(found[i])
				found.remove_at(i)
				took = true
				break
		if not took:
			break
	var home := _streets(city, order[-1]["a"], order[-1]["b"], order[0]["a"], order[0]["b"])
	if order.size() < 2 or home.is_empty():
		return {}
	legs.append(home)
	# One loop: a0, b0, ..., a1, b1, ... ; the street after the last junction is back to a0.
	var path: Array = []
	var stops: Array = []
	for i in order.size():
		var way: Array = legs[i]          # from a_i (way[0]) to b_next (way[-1])
		stops.append({"leg": path.size(), "along": float(order[i]["along"]), "at": order[i]["at"], "waiting": [], "name": "%s %d" % [r.get("name", id), i + 1]})
		path.append_array(way.slice(0, way.size() - 2))      # (the next stop's a and b begin the next part)
	var length := 0.0
	for i in path.size():
		length += city.corner_flat(path[i]).distance_to(city.corner_flat(path[(i + 1) % path.size()]))
	return {"id": id, "def": r, "vehicle": vid, "path": path, "stops": stops, "length": length}


## A route whose stops a map gives, as places [x, z] at the kerb (item 798): each the stop of the
## street beside it driven with it on the right, served in the order given; between two, the fewest
## streets, as for the others. {} if a place has no street beside it or two cannot be driven between.
func _placed_route(city: Node, ambient: Node, id: String, r: Dictionary, vid: String) -> Dictionary:
	var order: Array = []
	for p in r["stops"]:
		var at := Vector3(float(p[0]), 0.0, float(p[1]))
		at.y = city.height(at.x, at.z)
		var leg := _kerb_leg(city, ambient, at, bool(r.get("ways", false)))
		if leg.is_empty():
			print("BUSES route %s: no street beside the stop at %s" % [id, str(p)])
			return {}
		order.append(leg)
	if _break_order:
		var first = order.pop_front()
		order.sort_custom(func(x, y): return first["at"].distance_to(x["at"]) < first["at"].distance_to(y["at"]))
		order.push_front(first)
	if order.size() < 2:
		return {}
	var legs: Array = []
	for i in order.size():
		var j := (i + 1) % order.size()
		var way := _streets(city, order[i]["a"], order[i]["b"], order[j]["a"], order[j]["b"], bool(r.get("ways", false)))
		if way.is_empty():
			print("BUSES route %s: no way from stop %d to stop %d" % [id, i + 1, j + 1])
			return {}
		legs.append(way)
	var path: Array = []
	var stops: Array = []
	for i in order.size():
		var way: Array = legs[i]
		stops.append({"leg": path.size(), "along": float(order[i]["along"]), "at": order[i]["at"], "waiting": [], "name": "%s %d" % [r.get("name", id), i + 1]})
		path.append_array(way.slice(0, way.size() - 2))
	var length := 0.0
	for i in path.size():
		length += city.corner_flat(path[i]).distance_to(city.corner_flat(path[(i + 1) % path.size()]))
	return {"id": id, "def": r, "vehicle": vid, "path": path, "stops": stops, "length": length}


## The street a shelter at `at` is the stop of: {a, b, along, at}, driven from a to b with the
## shelter on its right, or {} (none near, or too near a junction).
func _kerb_leg(city: Node, ambient: Node, at: Vector3, ways: bool = false) -> Dictionary:
	var best := {}
	var nearest := INF
	for seg in city.road_segments_near([at], 160.0):
		for pair in [[seg[0], seg[1]], [seg[1], seg[0]]]:
			var a: Vector2i = pair[0]
			var b: Vector2i = pair[1]
			if not city.roads.get(a, []).has(b) or (city.way_of(a, b) != null and not ways) or city.road_broken(a, b):      # (item 268: no stop on a broken street)
				continue
			var from: Vector3 = city.corner_pos(a)
			var flat: Vector3 = (city.corner_pos(b) - from) * Vector3(1, 0, 1)
			var len := flat.length()
			var dir := flat / maxf(len, 0.01)
			var rel: Vector3 = (at - from) * Vector3(1, 0, 1)
			var along := rel.dot(dir)
			var side: float = rel.dot(dir.cross(Vector3.UP))     # (the traffic's right: ambient._right, worked out here so the map can ask on any machine)
			if side < 2.0 or side > 14.0 or along < 26.0 or along > len - 20.0:
				continue
			if side < nearest:
				nearest = side
				best = {"a": a, "b": b, "along": along, "at": at}
	return best


## The junctions from the street a0 > b0 to the street a1 > b1, both included, by the fewest
## streets and never turning back: [a0, b0, ..., a1, b1], or [] if there is no such way near.
func _streets(city: Node, a0: Vector2i, b0: Vector2i, a1: Vector2i, b1: Vector2i, ways: bool = false) -> Array:
	var start := [a0, b0]
	var came: Dictionary = {start: null}
	var queue: Array = [start]
	var head := 0
	while head < queue.size() and head < 6000:
		var s: Array = queue[head]
		head += 1
		if s[0] == a1 and s[1] == b1 and head > 1:
			var out: Array = []
			var cur = s
			while cur != null:
				out.push_front(cur[1])
				var prev = came[cur]
				if prev == null:
					out.push_front(cur[0])
				cur = prev
			return out
		for nx: Vector2i in city.roads.get(s[1], []):
			if (nx == s[0] and not (ways and (city.roads.get(s[1], []) as Array).size() == 1)) or (city.way_of(s[1], nx) != null and not ways) or city.road_broken(s[1], nx):      # (item 268: never along a broken street, the metro cut in it)
				continue
			var st := [s[1], nx]
			if not came.has(st):
				came[st] = s
				queue.append(st)
	if a0 == a1 and b0 == b1:
		return []
	return []


# --- what the map shows ---

## Every route as the big map draws it, on any machine (item 230: "you cannot see the bus lines on the
## map"): [{id, title, color, points (world x, z, the loop's junctions in order, closed),
## stops: [{title, x, z}]}]. The host's running routes when built; else worked out here from the map.
func map_routes(city: Node) -> Array:
	if _map_cache != null:
		return _map_cache
	var made: Array = routes
	if made.is_empty() and city != null:
		var all: Dictionary = lines_of(city)
		for id in all:
			var r := _route(city, null, str(id), all[id])
			if not r.is_empty():
				made = made + [r]       # (a new array: the host's own list is never touched from here)
	var out: Array = []
	for r: Dictionary in made:
		var pts := PackedVector2Array()
		for k: Vector2i in r["path"]:
			pts.append(city.corner_flat(k))
		if pts.size() > 0:
			pts.append(pts[0])
		var stops: Array = []
		for st: Dictionary in r["stops"]:
			stops.append({"title": str(st["name"]), "x": float(st["at"].x), "z": float(st["at"].z)})
		var def: Dictionary = r["def"]
		out.append({"id": str(r["id"]), "title": str(def.get("name", r["id"])), "color": Color(str(def.get("color", "#2f6d9e"))),
			"points": pts, "stops": stops})
	# Kept even when empty (item 462: an empty answer worked out again three times a draw cost 190 ms a
	# frame with the whole map open), and thrown away only when build() makes the routes; never kept with
	# no city to work it out from.
	if city != null and not (_break_slowmap and out.is_empty()):
		_map_cache = out
	return out


# --- what the traffic script asks ---

## The junction after the one a bus has just reached (its entry's b), and the leg it is now on.
func next_of(c: Dictionary) -> Vector2i:
	var path: Array = c["route"]["path"]
	c["leg"] = (int(c["leg"]) + 1) % path.size()
	return path[(int(c["leg"]) + 2) % path.size()]


## Metres from a bus's nose to where its nose stands at its next stop, if that is on the street it
## is on and ahead (INF otherwise). `done`: metres along the street its middle is.
func halt_for(c: Dictionary, done: float) -> float:
	var s: Dictionary = c["route"]["stops"][int(c["stop_i"])]
	if int(s["leg"]) != int(c["leg"]) or c.get("served", false):
		return INF
	return float(s["along"]) + float(c["door_ahead"]) - done - float(c["half"])


func holding(c: Dictionary) -> bool:
	return c.get("open", false)


# --- the buses ---

func _keep(main: Node, ambient: Node) -> void:
	var city: Node = main.city
	var anchors: Array = []
	for p in main.players.get_children():
		anchors.append(p.global_position)
	buses = buses.filter(func(c): return is_instance_valid(c["node"]))
	var rule := int(Rules.get_value("base:buses", 1))
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	# The pedestrians rule turned down below the people this service has out: gone at once, as the
	# traffic script's walkers are (those waiting first, then those riding).
	var over: int = people_out() - int(Rules.get_value("base:pedestrians", 0))
	for r in routes:
		for st in r["stops"]:
			while over > 0 and not (st["waiting"] as Array).is_empty():
				var w = st["waiting"].pop_back()
				if is_instance_valid(w):
					w.queue_free()
					over -= 1
	for c in buses:
		# (then those walking to a door: since item 260 they are in no other list while they walk, so the
		# traffic's own trim cannot take them, and a rule turned to 0 left them standing by the bus)
		while over > 0 and not (c["boarding"] as Array).is_empty():
			var b = c["boarding"].pop_back()
			if is_instance_valid(b):
				b.queue_free()
				over -= 1
	for c in buses:
		while over > 0 and not (c["riders"] as Array).is_empty():
			var rd: Dictionary = c["riders"].pop_back()
			if is_instance_valid(rd["node"]):
				rd["node"].queue_free()
				over -= 1
	for c in buses.duplicate():
		var v: Node3D = c["node"]
		if not ambient.cars.has(c):
			continue                       # (taken by a player, or wrecked: no longer the service's to take away)
		var d: float = ambient._nearest(v.global_position, anchors)
		var count_here: int = buses.filter(func(o): return is_same(o["route"], c["route"]) and ambient.cars.has(o)).size()
		var wanted_off: bool = d > ambient._r("bus_gone") and (ambient._in_view(main, v.global_position) == INF or d > float(ambient.reach["gone_seen"])) or (count_here > wanted(c["route"], rule, hour) and not c.get("kept", false))
		# Item 291: never while a player can see it (it drives on until nobody does); no ground under it, at once.
		if c.get("due", false):
			wanted_off = false             # a timetable's bus on its way to its call
		if wanted_off and not ambient.view_old and ambient._in_view(main, v.global_position) < INF:
			wanted_off = false
		if wanted_off or not city.is_loaded(city.cell_of(v.global_position)):
			_take_away(ambient, c)
	if anchors.is_empty():
		return
	for r in routes:
		if (r["def"] as Dictionary).has("calls"):
			_call(main, ambient, r, rule, hour, anchors)
			continue
		var awake: int = buses.filter(func(o): return is_same(o["route"], r) and ambient.cars.has(o)).size()
		if awake < wanted(r, rule, hour):
			_send_out(main, ambient, r, anchors)


const CALL_FROM := [70.0, 520.0]   # how far up the road from its stop a timetable's bus is put on, m
const CALL_PACE := 9.0             # m/s it is reckoned to come at, with CALL_SPARE seconds in hand
const CALL_SPARE := 6.0
const CALL_SEEN := 300.0           # past this many metres from every player it may be put on in sight, if there is nowhere else

## A timetable's bus: when a call is due and a player is near its stop, one bus is put on the road short of
## it, out of sight, as far off as there is time for. One a call; none once the hour has come (it would be late).
func _call(main: Node, ambient: Node, r: Dictionary, rule: int, hour: float, anchors: Array) -> void:
	var minutes := float(Rules.get_value("base:day_length", 60.0))
	if rule <= 0 or minutes <= 0.0:
		return                       # (a clock that stands: no hour comes)
	var calls: Array = r["def"]["calls"]
	for n in calls.size():
		var due: float = fposmod(float(calls[n]["at"]) - hour, 24.0) * minutes * 60.0 / 24.0      # seconds of play until then
		var sent := "%d:%d" % [int(Net.shared.get("day", 0)), n]
		if due <= 0.0 or due > CALL_FROM[1] / CALL_PACE + CALL_SPARE or r.get("sent", "") == sent:
			continue
		var stop: Dictionary = r["stops"][int(calls[n].get("stop", 0))]
		if ambient._nearest(stop["at"], anchors) > ambient._r("bus_far"):
			continue
		var path: Array = r["path"]
		var tries: Array = []
		var back: float = float(stop["along"])
		for i in path.size():
			var leg: int = posmod(int(stop["leg"]) - 1 - i, path.size())
			var long: float = main.city.corner_flat(path[leg]).distance_to(main.city.corner_flat(path[(leg + 1) % path.size()]))
			for share: float in [0.8, 0.5, 0.2]:
				var off: float = back + long * (1.0 - share)
				if off >= CALL_FROM[0] and off <= CALL_FROM[1] and off / CALL_PACE + CALL_SPARE >= due and off / CALL_PACE <= due + CALL_SPARE:
					tries.push_front([leg, share])
			back += long
			if back > CALL_FROM[1]:
				break
		var c := _send_out(main, ambient, r, anchors, -1, 0.3, tries) if not tries.is_empty() else {}
		if not c.is_empty():
			r["sent"] = sent
			c["due"] = true              # (not taken away before it has been there)
			c["stop_i"] = int(calls[n].get("stop", 0))
			if calls[n].has("leaves"):
				c["leaves"] = float(calls[n]["leaves"])


## Is it still standing for its hour to leave?
func _early(c: Dictionary) -> bool:
	if not c.has("leaves"):
		return false
	var left := fposmod(float(c["leaves"]) - float(Rules.get_value("base:time_of_day", 13.0)), 24.0)
	if left > 0.0 and left < 1.0 and not _break_early:
		return true
	c.erase("leaves")
	return false


## (Item 373: its own far and gone in traffic/reach.json, bus_far and bus_gone, wider than the cars':
## a bus keeps to its route, and at the cars' 90 m it was seldom near enough to be put on at all.)
## A bus put on its route: on a street of it between the traffic's near and far reach of the
## players, out of their sight, already under way.
func _send_out(main: Node, ambient: Node, r: Dictionary, anchors: Array, leg: int = -1, along_share: float = 0.3, only: Array = []) -> Dictionary:
	var city: Node = main.city
	var path: Array = r["path"]
	var tries: Array = []
	if leg >= 0:
		tries = [leg]
	elif not only.is_empty():
		tries = only
	else:
		for i in path.size():
			tries.append(i)
		tries.shuffle()
	for one in tries:
		var i: int = one[0] if one is Array else one
		if one is Array:
			along_share = one[1]
		var a: Vector2i = path[i]
		var b: Vector2i = path[(i + 1) % path.size()]
		var from: Vector3 = city.corner_pos(a)
		var flat: Vector3 = (city.corner_pos(b) - from) * Vector3(1, 0, 1)
		var dir := flat.normalized()
		var spot: Vector3 = Vector3(1, 0, 1) * from + flat * along_share + ambient._right(dir) * ambient._lane_off(city, a, b, 0)
		var at := Vector3(spot.x, city.road_height(a, b, spot.x, spot.z) + 0.08, spot.z)
		if leg < 0:
			var d: float = ambient._nearest(at, anchors)
			if d < ambient._r("near") or d > (ambient._r("bus_far") if only.is_empty() else INF) or not city.ground_ready(at) or not ambient._space_is_clear(at, 22.0) or ambient._cleared(at):
				continue
			if ambient._in_view(main, at, ViewCone.CAR_MARGIN, ViewCone.SPARE_ADD) < (ambient._r("seen_near") if ambient.view_old else INF if only.is_empty() else CALL_SEEN):      # (item 291: only where nobody sees it)
				continue
		var node: Node = main.spawn_entity({"id": r["vehicle"], "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), at), "transient": true, "color": str(r["def"].get("color", "#2f6d9e")), "sign": str(r["def"].get("sign", r["def"].get("name", ""))), "driverless": bool(r["def"].get("driverless", false))})
		if node == null:
			return {}
		node.autopilot = true
		node.linear_velocity = dir * ambient.CAR_STARTS_AT
		var c := {"node": node, "a": a, "b": b, "next": path[(i + 2) % path.size()], "from": at, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
		c.merge(ambient._new_driver(node))
		c["speed"] = float(Mods.defs[r["vehicle"]].get("traffic_speed", 0.8))      # (a bus driver is steady: no speeders)
		var service: Dictionary = Mods.defs[r["vehicle"]].get("service", {})
		c["corner"] = float(c["corner"]) * float(service.get("corner", 1.0))      # (a long vehicle takes its corners slower: "corner" in its "service")
		var door: Vector3 = node.entrances[0] if not node.entrances.is_empty() else Vector3(-1.9, 0, float(c["half"]) - 1.0)
		c.merge({"bus": self, "route": r, "leg": i, "stop_i": _stop_after(r, i, along_share * flat.length()), "open": false, "served": false,
			"door_ahead": float(c["half"]) - door.z, "door": door, "riders": [], "boarding": [], "dwell": float(r["def"].get("dwell", service.get("dwell", 5.0))),
			"board_reach": float(service.get("board_reach", 9.0)), "last_vel": node.linear_velocity, "stops_made": 0})
		ambient.cars.append(c)
		buses.append(c)
		stats["buses_sent"] += 1
		var span: Array = r["def"].get("riding", [1, 3])
		for k in _make_room(main, ambient, randi_range(int(span[0]), int(span[1]))):
			var npc := _new_rider(main, c)
			if npc != null:
				_seat(c, npc, randi_range(1, int(r["def"].get("off_after", [1, 3])[1])))
		return c
	return {}


## The first stop at or after a place on the route (a leg, metres along it).
func _stop_after(r: Dictionary, leg: int, along: float) -> int:
	var stops: Array = r["stops"]
	var best := 0
	var best_d := INF
	var n: int = (r["path"] as Array).size()
	for i in stops.size():
		var d: float = fposmod(float(int(stops[i]["leg"]) - leg), float(n))
		if d == 0.0 and float(stops[i]["along"]) < along + 12.0:
			d = float(n)           # (behind it on this street: round the loop)
		if d < best_d:
			best_d = d
			best = i
	return best


func _take_away(ambient: Node, c: Dictionary) -> void:
	for rd in c["riders"]:
		if is_instance_valid(rd["node"]):
			rd["node"].queue_free()
	for s in c["route"]["stops"]:
		s["waiting"] = (s["waiting"] as Array).filter(func(n): return is_instance_valid(n))
	_let_boarding_go(ambient, c)
	ambient.let_go(c["node"])
	ambient.note_gone(c["node"], "bus service")
	c["node"].queue_free()
	buses.erase(c)
	stats["buses_gone"] += 1


func _step(main: Node, ambient: Node, delta: float) -> void:
	for i in range(_clear_later.size() - 1, -1, -1):
		var e: Array = _clear_later[i]
		e[2] -= delta
		# (and not while they still stand within reach of its side: item 256, the bus that moved off
		# touched someone just off who had not yet walked clear; ALIGHT_MOST at the latest)
		if e[2] <= 0.0 and e[2] > ALIGHT_CLEAR - ALIGHT_MOST and is_instance_valid(e[0]) and is_instance_valid(e[1]) and _against(e[1], e[0]):
			continue
		if e[2] <= 0.0 or not is_instance_valid(e[0]) or not is_instance_valid(e[1]):
			if is_instance_valid(e[0]) and is_instance_valid(e[1]):
				e[0].remove_collision_exception_with(e[1])
			_clear_later.remove_at(i)
	for c in buses.duplicate():
		var v = c["node"]
		if not is_instance_valid(v):
			_let_boarding_go(ambient, c)
			buses.erase(c)
			continue
		# A hard crash: the people aboard are thrown out, at the speed the bus had.
		var dv: float = (v.linear_velocity - c["last_vel"]).length()
		if dv > THROW_DV and not c["riders"].is_empty():
			_throw_all(c, c["last_vel"])
		c["last_vel"] = v.linear_velocity
		var in_service: bool = ambient.cars.has(c)
		if not in_service:
			if v.doors_open:
				v.doors_open = false
			if v.driver_id != 0 and not c.get("stolen", false):
				c["stolen"] = true
				stats["stolen"] += 1
			c["open"] = false
			_let_boarding_go(ambient, c)
			continue
		var r: Dictionary = c["route"]
		var s: Dictionary = r["stops"][int(c["stop_i"])]
		var city: Node = main.city
		var from: Vector3 = city.corner_pos(c["a"])
		var dir: Vector3 = ((city.corner_pos(c["b"]) - from) * Vector3(1, 0, 1)).normalized()
		var done: float = ((v.global_position - from) * Vector3(1, 0, 1)).dot(dir)
		var to_stop := halt_for(c, done)
		# Waiting people at the stop it is coming to, out of sight of the players: not at the one it
		# stands at (item 256: _open empties that stop's waiting, and it was filled again round the bus).
		if (not c["open"] or _break_air) and (s["waiting"] as Array).filter(func(n): return is_instance_valid(n)).is_empty() and not s.get("filled", false) and v.global_position.distance_to(s["at"]) < 170.0:
			s["filled"] = true
			_put_waiting(main, ambient, r, s)
		if not c["open"]:
			if to_stop < 1.6 and to_stop > -2.5 and v.linear_velocity.length() < 0.5:
				_open(main, ambient, c, s)
			elif to_stop < -6.0 and to_stop > -INF and int(s["leg"]) == int(c["leg"]):
				stats["missed"] += 1             # (past it without stopping: on to the next)
				_next_stop(c)
			if c.get("served", false) and int(s["leg"]) != int(c["leg"]):
				c["served"] = false
			continue
		# The doors are open: people walk to them and get on; when the time is up and nobody is
		# still coming, the doors shut and it goes on.
		c["dwell_left"] = float(c["dwell_left"]) - delta
		c["open_for"] = float(c["open_for"]) + delta
		var door_at: Vector3 = v.to_global(c["door"])
		for npc in c["boarding"].duplicate():
			if not is_instance_valid(npc) or npc.dead or npc.limp:
				c["boarding"].erase(npc)
				if is_instance_valid(npc) and not npc.dead:
					_hand_back(ambient, npc)      # (knocked down on the way: still out, on foot again)
				continue
			var gap := Vector2(npc.global_position.x - door_at.x, npc.global_position.z - door_at.z).length()
			if gap < DOOR_NEAR or float(c["open_for"]) > WALK_MOST:
				c["boarding"].erase(npc)
				if gap < 4.0:
					_board(ambient, c, npc)
				else:
					_hand_back(ambient, npc)      # (did not make it: on foot again)
		var most := float(r["def"].get("wait_most", 12.0))
		if c["dwell_left"] <= 0.0 and not _early(c) and (c["boarding"].is_empty() or float(c["open_for"]) > most):
			for npc in c["boarding"]:
				if is_instance_valid(npc):
					_hand_back(ambient, npc)
			c["boarding"] = []
			v.doors_open = false
			c["open"] = false
			c["served"] = true
			c["stops_made"] = int(c["stops_made"]) + 1
			Hooks.emit("bus_stopped", {"vehicle": v, "stop": s["name"], "boarded": c.get("on_here", 0), "left": c.get("off_here", 0)})
			_next_stop(c)


func _next_stop(c: Dictionary) -> void:
	var n: int = (c["route"]["stops"] as Array).size()
	var was: int = int(c["stop_i"])
	c["stop_i"] = (was + 1) % n
	# (Served stays true while the next stop is on this same street behind it: halt_for asks the leg.)
	c["served"] = int(c["route"]["stops"][int(c["stop_i"])]["leg"]) == int(c["leg"]) and float(c["route"]["stops"][int(c["stop_i"])]["along"]) < float(c["route"]["stops"][was]["along"])


func _open(main: Node, ambient: Node, c: Dictionary, s: Dictionary) -> void:
	var v = c["node"]
	v.doors_open = true
	c.erase("due")
	c["open"] = true
	c["dwell_left"] = float(c["dwell"])
	c["open_for"] = 0.0
	c["on_here"] = 0
	c["off_here"] = 0
	stats["doors_opened"] += 1
	# Off first: whoever has ridden their stops.
	for rd in c["riders"].duplicate():
		rd["off"] = int(rd["off"]) - 1
		if int(rd["off"]) <= 0:
			_alight(main, ambient, c, rd)
	# Then on: those waiting here, and anybody else on foot close by who is going its way (one in three).
	var door_at: Vector3 = v.to_global(c["door"])
	var coming: Array = (s["waiting"] as Array).filter(func(n): return is_instance_valid(n) and not n.dead and not n.limp and n.aboard == "")
	for n in s["waiting"]:
		if is_instance_valid(n):
			n.sit_first = false             # (no longer waiting, whether it boards or is handed back: item 530, it kept the shelter's seat rule at 03:00 after getting off)
		if is_instance_valid(n) and not coming.has(n):
			_hand_back(ambient, n)          # (hurt or frightened off: not coming, but still out)
	# (not those it has just put off: item 438, the walkers by the door they were added to, called on again in
	# the next step, jumped back inside through the people put off beside them)
	var just_off: Array = [] if _break_reboard else _clear_later.filter(func(e): return is_same(e[1], v)).map(func(e): return e[0])
	for w in ambient.walkers.duplicate():
		var npc = w["node"]
		if is_instance_valid(npc) and not coming.has(npc) and not just_off.has(npc) and npc.aboard == "" and not npc.dead and npc.global_position.distance_to(door_at) < float(c["board_reach"]) and randf() < 0.34:
			coming.append(npc)
			# (out of the traffic's walkers while the bus has them in `boarding`: item 259, counted in both
			# lists, people_out() and the walkers together rose with nobody more, and ambient's trim then took
			# walkers off at once, one in a player's view. _let_boarding_go and _hand_back put them back.)
			if not _break_twice:
				ambient.walkers.erase(w)
	s["waiting"] = []
	s["filled"] = false
	for npc in coming:
		if npc.has_method("stand_up"):
			npc.stand_up("bus")                 # (their bus: up off the bench first)
		npc.path = [door_at, door_at]
		npc.path_i = 0
		c["boarding"].append(npc)


func _board(ambient: Node, c: Dictionary, npc: Node) -> void:
	var span: Array = c["route"]["def"].get("off_after", [1, 3])
	_seat(c, npc, randi_range(int(span[0]), int(span[1])))
	for w in ambient.walkers.duplicate():
		if is_same(w["node"], npc):
			ambient.walkers.erase(w)
	stats["boarded"] += 1
	c["on_here"] = int(c.get("on_here", 0)) + 1


## Someone put aboard, standing in a free place inside, for `off` stops.
func _seat(c: Dictionary, npc: Node, off: int) -> void:
	var v = c["node"]
	npc.add_collision_exception_with(v)
	var box: AABB = v.get_meta("inside", AABB(Vector3(-0.9, 0.45, -4.0), Vector3(1.8, 2.0, 8.0)))
	var k: int = c["riders"].size()
	var x := box.position.x + 0.25 if k % 2 == 0 else box.end.x - 0.25
	var z := box.end.z - 0.8 - fmod(float(k / 2) * 1.3, maxf(1.0, box.size.z - 1.2))
	npc.aboard_at = Vector3(x, box.position.y, z)
	npc.aboard_yaw = PI * 0.5 if x < 0.0 else -PI * 0.5
	npc.aboard = String(v.name)
	npc.path = []
	c["riders"].append({"node": npc, "off": off})


func _new_rider(main: Node, c: Dictionary) -> Node:
	var v: Node3D = c["node"]
	var kind := "base:pedestrian"
	if not Mods.defs.has(kind):
		return null
	var npc: Node = main.spawn_entity({"id": kind, "xform": v.global_transform * Transform3D(Basis(), Vector3(0, 1.4, 0)), "path": [], "transient": true,
		"pick": 800_000_000 + randi() % 100_000_000})
	return npc


## Where someone getting off is put (item 257): beside the door, on the built surface under it (not
## city.ground() of the door's own place, which adds the land's height again: 9 to 11 m up on town
## line's high streets), at the first place along the bus's side where a person fits: not in the
## shelter, nor in someone just put off (two riders off together were put in one place, and both
## were flung at 100 m/s and more the moment they stood there). If none is free, the door's own.
func _out_place(main: Node, v: Node3D, c: Dictionary, npc: Node) -> Vector3:
	var side := -0.8 if c["door"].x < 0.0 else 0.8
	var space := v.get_world_3d().direct_space_state
	var shape := CapsuleShape3D.new()
	shape.radius = OUT_RADIUS
	shape.height = 1.6
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.exclude = [v.get_rid()] + ([npc.get_rid()] if npc is CollisionObject3D else [])
	var first := Vector3.INF
	for dz in OUT_ALONG:
		var at: Vector3 = v.to_global(c["door"] + Vector3(side, 0, float(dz)))
		at.y = main.city.stand_on(at) + 0.95 + OUT_LIFT
		if first == Vector3.INF:
			first = at
		q.transform = Transform3D(Basis(), at + Vector3.UP * 0.05)
		if space.intersect_shape(q, 1).is_empty():
			return at
	stats["off_crowded"] = int(stats.get("off_crowded", 0)) + 1
	return first


## Off at the door, onto the kerb, and away along the pavement.
func _alight(main: Node, ambient: Node, c: Dictionary, rd: Dictionary) -> void:
	c["riders"].erase(rd)
	var npc = rd["node"]
	if not is_instance_valid(npc):
		return
	var v: Node3D = c["node"]
	var out: Vector3 = _out_place(main, v, c, npc)
	npc.aboard = ""
	npc.freeze = false
	npc.global_position = out
	npc.linear_velocity = Vector3.ZERO
	if npc.get("_up_grace") != null:
		# (as one just up off a seat, core/npc.gd: for half a second a speed past their pace is held to it,
		# not taken for a blow. Item 257: put off at the kerb, some read 43 to 206 m/s on that very step and
		# were knocked flying with nothing near them; the more the further they were moved from inside.)
		npc._up_grace = 0.5
	var back: Vector3 = -v.global_basis.z * Vector3(1, 0, 1)
	npc.path = [out, out + back.normalized() * 25.0]
	npc.path_i = 1
	_clear_later.append([npc, v, ALIGHT_CLEAR])
	ambient.walkers.append({"node": npc, "from": out, "age": 0.0})
	stats["left"] += 1
	c["off_here"] = int(c.get("off_here", 0)) + 1


## Is `npc` within ALIGHT_ROOM of the bus's body (its sides, its ends), at its height?
func _against(v: Node3D, npc: Node3D) -> bool:
	var size: Vector3 = v.body_size if v.get("body_size") is Vector3 else Vector3(2.5, 2.7, 11.0)
	var p: Vector3 = v.global_transform.affine_inverse() * npc.global_position
	return absf(p.x) < size.x * 0.5 + ALIGHT_ROOM and absf(p.z) < size.z * 0.5 + ALIGHT_ROOM and p.y > -1.5 and p.y < 4.0      # (its cabin stands over the body: 4 m covers both)


## Everyone walking to a bus's door given back to the people on foot (the bus taken away, freed, or out of
## the service): while in `boarding` they are in no other list (_open), so nothing else would ever take them off.
func _let_boarding_go(ambient: Node, c: Dictionary) -> void:
	for npc in c["boarding"]:
		if is_instance_valid(npc) and not npc.dead:
			_hand_back(ambient, npc)
	c["boarding"] = []


## Someone the service had (waiting, walking to a door) given back to the traffic script's people on foot.
func _hand_back(ambient: Node, npc: Node) -> void:
	for w in ambient.walkers:
		if is_same(w["node"], npc):
			return
	ambient.walkers.append({"node": npc, "from": npc.global_position, "age": 0.0})


func _throw_all(c: Dictionary, vel: Vector3) -> void:
	var v: Node3D = c["node"]
	for rd in c["riders"]:
		var npc = rd["node"]
		if not is_instance_valid(npc):
			continue
		npc.aboard = ""
		npc.freeze = false
		_clear_later.append([npc, v, 0.6])
		npc.thrown(v.global_position, vel * 0.9 + Vector3.UP * 2.5, 2.5)
		stats["thrown"] += 1
	c["riders"] = []


## People waiting at a stop: on the pavement by the shelter, pacing a step or two.
func _put_waiting(main: Node, ambient: Node, r: Dictionary, s: Dictionary) -> void:
	var span: Array = r["def"].get("waiting", [1, 3])
	var city: Node = main.city
	for k in _make_room(main, ambient, randi_range(int(span[0]), int(span[1]))):
		# (s.at is the shelter's place, its height already in it: ground() adds the land's height, so from
		# the flat point. Item 256: from s.at itself they were put twice as high, 9 m up on a hill, fell,
		# were knocked down by the fall, and one thrown against the bus standing there.)
		var at: Vector3 = city.ground(Vector3(s["at"].x, 0, s["at"].z) + Vector3(randf_range(-1.6, 1.6), 0, randf_range(-1.6, 1.6)) + Vector3.UP * (9.0 if _break_air else 0.0)) + Vector3.UP * 0.95
		if ambient._in_view(main, at) < ambient.WALKER_SEEN_NEAR or ambient._cleared(at):
			continue                       # (nobody pops up in plain view, nor inside a clear-out)
		var npc: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at, at + Vector3(0.6, 0, 0.4)], "transient": true,
			"pick": 810_000_000 + randi() % 100_000_000})
		if npc != null:
			if npc.get("sit_first") != null:
				npc.sit_first = true            # (the shelter's bench before standing: core/npc.gd, item 188)
			s["waiting"].append(npc)
			stats["waiting_put"] += 1


## The people this service has out: waiting at its stops, or riding its buses. They count against
## the pedestrians rule (mods/base/scripts/ambient.gd, _carried).
func people_out() -> int:
	var n := 0
	for c in buses:
		for rd in c["riders"]:
			if is_instance_valid(rd["node"]):
				n += 1
		for w in c["boarding"]:
			if is_instance_valid(w):
				n += 1
	for r in routes:
		for s in r["stops"]:
			for w in s["waiting"]:
				if is_instance_valid(w):
					n += 1
	return n


## Room for `k` more people out on foot, under the pedestrians rule: as many as there is room for,
## after taking off walkers nobody can see, the farthest first (the same people, put where the
## bus wants them). How many may be put.
func _make_room(main: Node, ambient: Node, k: int) -> int:
	var free: int = int(ambient.stats.get("people_wanted", 0)) - ambient.walkers.size() - people_out()
	if free >= k:
		return k
	var anchors: Array = []
	for p in main.players.get_children():
		anchors.append(p.global_position)
	var far: Array = ambient.walkers.filter(func(w): return is_instance_valid(w["node"]))
	far.sort_custom(func(x, y): return ambient._nearest(x["node"].global_position, anchors) > ambient._nearest(y["node"].global_position, anchors))
	for w in far.slice(0, 12):
		if free >= k:
			break
		if ambient._in_view(main, w["node"].global_position) == INF:
			ambient.walkers.erase(w)
			w["node"].queue_free()
			free += 1
			stats["made_room"] = int(stats.get("made_room", 0)) + 1
	return clampi(free, 0, k)


## For the tests: send out a bus on a route at a given street of its loop.
func send_for_test(main: Node, route: int, leg: int, along_share: float) -> Dictionary:
	var ambient: Node = Hooks.get_node_or_null("base_ambient")
	if route >= routes.size():
		return {}
	var c := _send_out(main, ambient, routes[route], [], leg, along_share)
	if not c.is_empty():
		c["kept"] = true                  # (not taken off for the rule's number: the test sets it to 0 so no other bus is sent)
		# A bus sent for the game is put only where no vehicle is within TEST_CLEAR m (_send_out's _space_is_clear);
		# one sent for a test at a given street is put there whatever stands there, so the traffic there is taken
		# away, as the game would have waited for. (Item 818: the sweep's `busside` red, the bus touching a runabout
		# at 6.0 m/s at 5.5 s, was the moment it was sent: put on top of it, not driven into it.)
		var at: Vector3 = c["node"].global_position
		for o in ambient.cars.duplicate():
			var n: Node = o["node"]
			if n != c["node"] and is_instance_valid(n) and not o.has("bus") and int(n.get("driver_id")) == 0 and n.global_position.distance_to(at) < TEST_CLEAR:
				ambient.let_go(n)
				ambient.note_gone(n, "bus sent for a test")
				n.queue_free()
				stats["test_cleared"] = int(stats.get("test_cleared", 0)) + 1
	return c
const TEST_CLEAR := 22.0
