extends Node
## Development tool: a car drives over each bridge of region.json (the PC's Windows 21 and
## 30), driven by mods/base/scripts/ambient.gd.
##     -- --host --bridges --map=base:region          (no window; about three minutes)
##     ... --bridges-stop-short                       a made fault: every crash is stopped 2.7 to 2.95 m short of the rail's line, touching nothing (the rails lines must FAIL)
##     ... --bridges-only=east_bridge                  one bridge
##     ... --bridges-at=x,z                            the bridge of a way that has several: the deck run within 120 m of that place (none: no bridge)
##     ... --bridges-model=x,z,half                    the rail crashes aimed along a model's rails (half m each side of x,z): near both their ends and at the middle
##     ... --bridges-angle=45                          the rail crashes at 45 degrees (default 30), and --bridges-model's crashes are ten: both ends, the quarters and the middle
##     ... --bridges-back                              the car driven the other way, from the way's
##                                                     last place towards its first
##     ... --bridges-no-kerbs                          kerbs built with no shapes (core/ways.gd kerb_solid)
##     ... --bridges-no-deck                           every deck's solid body taken away as
##                                                     its square is built: it must FAIL
##     ... --bridges-break=end                      the car falls through the road from its last metres on the deck:
##                                                     the drive must FAIL
##     ... --bridges-no-rails                          every built square's WayThings (the rails'
##                                                     bodies) taken away: the rail check must FAIL
##     ... --bridges-turn=left|on|right             the road the car takes at the deck's far end (it chooses by chance without)
##     ... --bridges-old-end                        the end judged as Iteration 1162 judged it: with --bridges-turn=right row_5_1 must FAIL
##     ... --bridges-rails-only                        the rail check alone, no drive over
##     ... --bridges-nose-only                         the crashes into the kerb rail's own ends alone (_noses)
##     ... --bridges-scrape-only                       of those, only the cars that scrape along it
##     ... --bridges-nose-only --bridges-break=seams   the rail's solids square boxes again: MUST fail
##     ... --bridges-break=ramp                      that rail's ends turned down into the deck, as first built (core/ways.gd): a car climbs them and hangs there, and the noses must FAIL
##     ... --bridges-crash-say                         every step of every crash printed
## And the rails (the bridge rule, B6, Iteration 135 Part 3): on each bridge a car with nobody
## in it is sent at CRASH_SPEED m/s into the rail at CRASH_ANGLE degrees, at the middle of
## the deck and RAIL_END m from each end, on both sides (six crashes): it must stay on the
## deck, never LOW m under its top, for CRASH_WATCH seconds. At an end that lies on the land a car may
## leave it for the land beside; the rail itself must stop one on each side where there is a drop.
## And where a rail stands on the deck's kerb (_noses): at each end of the deck a car is sent at CRASH_SPEED dead straight into
## the rail's own end, its middle on the rail and again NOSE_ASIDE m nearer the road. It must stay on the bridge or the land before it,
## never climb the rail (NOSE_CLIMB), come to rest on its wheels, and then drive NOSE_FREE m away under its own power, in reverse or forwards. The one aimed at the
## rail must be stopped by it. Then two a side are sent the other way, off the bridge, scraping along the rail at SCRAPE_ANGLE
## and past its end, under the same rules. The bridges of KERB_RAILED must have that rail at both ends.
## For each bridge a traffic car is put on the road before its deck, given the bridge's
## next stretch at every junction, and followed (the player is held 25 m above and beside
## it, so the traffic round it lives on and nothing of the player's touches a road). It
## checks, every physics step:
##   1. end to end: the car drives every deck stretch of the bridge, in order, and off the
##      far end, OFF_ON metres on along the land with the road under it, within FOLLOW_LIMIT seconds;
##   2. the deck's height: on a deck stretch the car is never more than LOW m below the
##      deck's top (falling through), nor more than HIGH above it (thrown);
##   3. its lane: away from the junctions, never more than LANE_OFF m from its lane's middle.
## Then, where the bridge crosses another way (a motorway), the player is held above the
## crossing and the traffic on that way watched: at least two of its cars pass under the
## deck at speed, on their own road's height, and none stands still near it.
## One verdict for each bridge. Ends with BRIDGES: PASS or BRIDGES: FAIL, and exits 1 on FAIL.

const BRIDGES := ["east_bridge", "south_bridge", "mill_town_bridge", "west_bridge", "north_west_bridge", "row_5_1", "row_6_1"]     # Windows 21 over the two motorways; Windows 30 and Windows 32 (the two to the west) over the main river; Main Street's and Bottom Road's over Oxgate's gorge
const FOLLOW_LIMIT := 150.0      # seconds the car may take from being put down to leaving the deck
const LOW := 1.5                 # metres below a deck's top that count as falling through
const HIGH := 2.0                # metres above it that count as thrown
const OFF_ON := 10.0              # metres past the deck's end the car is followed, on the land (it counts as on its next road up to 9 m before a junction)
const OFF_LOW := 0.5              # metres under the road's top there that count as fallen
const LANE_OFF := 1.6            # metres from the middle of the lane
const LANE_FROM := 12.0          # lanes are looked at this far from both ends of a stretch
const UNDER_LIMIT := 90.0        # seconds to watch the way underneath at most, after the car is over
const UNDER_NEAR := 30.0         # metres from the crossing that count as under the deck
const STUCK := 20.0              # seconds standing still near the crossing that count as stuck
const CRASH_SPEED := 20.0        # m/s into the rail
const BESIDE := 0.6                # a deck's end over the land: the land beside it within this of its top is no drop (Windows 674)
const CRASH_ANGLE := 30.0        # degrees off the road's line
const CRASH_RUN := 9.0           # metres the car runs before the rail
const CRASH_WATCH := 3.0         # seconds watched after it is sent
const TOUCH := 2.3                 # a sedan's middle within this of the rail's line has touched it: its corner is 1.9 m ahead of its middle at CRASH_ANGLE, and the rail's face stands up to TOUCH_IN inside the line
const TOUCH_IN := 0.4              # a rail whose face stands further in than this (the bridge's look says where: _rail_in) is touched from that much further off
const RAIL_END := 2.0            # metres from each end of the deck for the end crashes
const NOSE_RUN := 6.0            # metres before the deck's end a car starts from for the crash into the rail's end (further back the kerb of the junction before the north-west bridge stands in its way)
const KERB_RAILED := ["west_bridge", "north_west_bridge", "east_bridge", "south_bridge"]
const SCRAPE_ANGLE := 10.0       # degrees off the rail's line for the car that scrapes along it
const SCRAPE_FROM := [4.0, 5.3]    # metres before the rail's end where it touches, a car for each
const NOSE_ASIDE := 0.75         # metres nearer the road its middle passes the second time
const NOSE_CLIMB := 0.5           # its middle may come this far up over the deck: the rail is no ramp
const NOSE_LEVEL := 0.94         # its up against the world's, at rest, at least (20 degrees: the decks climb at 3)
const NOSE_FREE := 4.0           # metres it must then drive
const TRAFFIC := 12
const UNDER_TRAFFIC := 20         # the crowd while the way underneath is watched

var main: Node
var me: Node3D
var city: Node
var ambient: Node
var failed: Array = []
var said := 0
var clock := 0.0
var no_deck := false
var no_rails := false
var stop_short := false
var touch := TOUCH                # how near the rail's line a car's middle counts as touching, on the bridge of the last crash
var end_gone := false            # --bridges-break=end: the car falls through the road from where it turns to its next road, 9 m or less before the deck's end
var rails_only := false
var nose_only := false
var scrape_only := false
var angle := CRASH_ANGLE          # --bridges-angle=N: the rail crashes at N degrees off the road's line (a harder one: 45)
var back := false                # the car over each bridge driven against the way's order of places
var _stripped_rails := 0
var _hold := Vector3.INF         # where the player is held (in the air)
var _car: Dictionary = {}        # the traffic car being followed
var _stripped := 0               # deck bodies taken away (--bridges-no-deck)


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	if main.map_id != "base:region":
		print("BRIDGES: FAIL: this tool is for region.json; run it with --map=base:region (it is on %s)" % main.map_id)
		get_tree().quit(1)
		return
	no_deck = OS.get_cmdline_user_args().has("--bridges-no-deck")
	no_rails = OS.get_cmdline_user_args().has("--bridges-no-rails")
	stop_short = OS.get_cmdline_user_args().has("--bridges-stop-short")
	end_gone = OS.get_cmdline_user_args().has("--bridges-break=end")
	rails_only = OS.get_cmdline_user_args().has("--bridges-rails-only")
	scrape_only = OS.get_cmdline_user_args().has("--bridges-scrape-only")
	nose_only = scrape_only or OS.get_cmdline_user_args().has("--bridges-nose-only")
	back = OS.get_cmdline_user_args().has("--bridges-back")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bridges-angle="):
			angle = float(arg.get_slice("=", 1))
	if OS.get_cmdline_user_args().has("--bridges-no-kerbs"):
		city.ways.kerb_solid = false      # (kerbs built with no shapes from here on: to tell whether a kerb stops the car)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	var began := Time.get_ticks_msec()
	var names: Array = BRIDGES.duplicate()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bridges-only="):
			names = Array(arg.get_slice("=", 1).split(","))
	var by_name: Dictionary = {}
	for way: Dictionary in city.ways.list:
		by_name[way["name"]] = way
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bridges-columns="):
			await _columns(arg.get_slice("=", 1).split(","))
	for name: String in names:
		if not by_name.has(name):
			_verdict(name, false, "no way of that name on the map")
			continue
		if not rails_only and not nose_only:
			await _bridge(by_name[name])
		if not nose_only:
			await _rails(by_name[name])
		await _noses(by_name[name])
	print("BRIDGES took %.0f s (%.0f s of game time)%s" % [(Time.get_ticks_msec() - began) / 1000.0, clock, "; --bridges-no-deck: %d deck bodies taken away" % _stripped if no_deck else ""])
	print("BRIDGES: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


## --bridges-columns=x,z,dx,dz,y0,y1: every solid standing in the water, as built. A boat goes along the arm (unit dx,dz) through the
## channel's middle (x,z), so rays are sent along the arm, 60 m each way, on tracks every 1 m across it (45 m each side of the
## middle) at heights from y0 down to y1 every 2 m: the model's piers and any bent the road's own look would stand (the ground itself
## is left out). A track a solid stands on is blocked. Prints the nearest blocked track each side of the middle and what blocks it:
## the clear width between them is the verdict, at least the boats' 40 m channel.
func _columns(a: PackedStringArray) -> void:
	var at := Vector3(float(a[0]), 0.0, float(a[1]))
	var dir := Vector3(float(a[2]), 0.0, float(a[3])).normalized()
	var across := Vector3(-dir.z, 0.0, dir.x)
	_hold_at(at)
	await _settled(40.0)
	await get_tree().create_timer(1.0).timeout
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var near := {-1.0: INF, 1.0: INF}
	var who := {-1.0: "", 1.0: ""}
	var seen := {}
	var o := -45.0
	while o <= 45.0:
		var y := float(a[4])
		while y >= float(a[5]):
			var base := at + across * o + Vector3(0, y, 0)
			var d := -60.0
			while d < 60.0:
				var q := PhysicsRayQueryParameters3D.create(base + dir * d, base + dir * 60.0)
				var hit: Dictionary = space.intersect_ray(q)
				if hit.is_empty():
					break
				var col: Node = hit["collider"]
				d = (hit["position"] - base).dot(dir) + 0.3
				if str(col.name) == "Ground":
					continue
				var nm := str(col.get_parent().name) + "/" + str(col.name)
				var key := "%s at %+.0f m across, %+.0f m along, y %.0f" % [nm, o, d - 0.3, y]
				seen[key] = true
				var side := -1.0 if o < 0.0 else 1.0
				if absf(o) < near[side]:
					near[side] = absf(o)
					who[side] = key
			y -= 2.0
		o += 1.0
	var clear: float = near[-1.0] + near[1.0]
	var keys: Array = seen.keys()
	var found: bool = near[-1.0] < INF and near[1.0] < INF      # (a solid on both sides: a bridge that is not loaded, or has none, has found nothing, and nothing is not a pass)
	_verdict("columns at (%.0f, %.0f)" % [at.x, at.z], found and clear >= 40.0 and near[-1.0] >= 20.0 and near[1.0] >= 20.0, ("" if found else "NO SOLID FOUND on %s (is the bridge in the map? on the plain map this is the made fault, and it must FAIL): " % ("either side" if near[-1.0] == INF and near[1.0] == INF else "one side")) + "the nearest blocked track %.0f m one side (%s) and %.0f m the other (%s) of the channel's middle: %.0f m clear between the columns (the boats' channel is 40 m); %d solids' hits in all, the first: %s" % [near[-1.0], who[-1.0], near[1.0], who[1.0], clear, keys.size(), "; ".join(keys.slice(0, 6))])


## The deck stretches of one bridge of a way: a run of deck stretches with no other between. A way may hold several bridges
## (Q34's, an arm's): the first run is the bridge, or, with --bridges-at=x,z, the run that comes within 120 m of that place.
func _deck_run(keys: Array) -> Array:
	var runs: Array = [[]]
	for i in keys.size() - 1:
		if city.ways.is_deck(keys[i], keys[i + 1]):
			runs[-1].append(i)
		elif not runs[-1].is_empty():
			runs.append([])
	runs = runs.filter(func(r): return not r.is_empty())
	if runs.is_empty():
		return []
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bridges-at="):
			var xz := arg.get_slice("=", 1).split(",")
			var want := Vector2(float(xz[0]), float(xz[1]))
			for r: Array in runs:
				for i in r:
					if city.corner_flat(keys[i]).distance_to(want) <= 120.0 or city.corner_flat(keys[i + 1]).distance_to(want) <= 120.0:
						return r
			return []
	return runs[0]


## One bridge: a car over it, then the way underneath.
func _bridge(way: Dictionary) -> void:
	Rules.set_value("base:traffic", 0)
	_car = {}
	await get_tree().create_timer(1.0).timeout
	var keys: Array = way["keys"]
	if back:
		keys = keys.duplicate()
		keys.reverse()
	var decks: Array = _deck_run(keys)      # indices i of keys whose stretch i -> i + 1 is a deck, of one bridge
	if decks.is_empty():
		_verdict(way["name"], false, "the way has no deck stretch")
		return
	var i0: int = decks[0]
	var i1: int = decks[-1]
	var deck_len := 0.0
	for i in decks:
		deck_len += city.ways.length(keys[i], keys[i + 1])
	# The road the car is put on: the stretch before the deck along the way, or, if the deck
	# starts at the way's first place, the road into it that is most nearly straight on.
	var from: Vector2i
	var into: Vector2i = keys[i0]
	if i0 > 0:
		from = keys[i0 - 1]
	else:
		var best := -2.0
		var ahead: Vector2 = (city.corner_flat(keys[1]) - city.corner_flat(keys[0])).normalized()
		for n: Vector2i in city.arms(into):
			if n == keys[1] or not city.roads.get(n, []).has(into):
				continue
			var dot: float = (city.corner_flat(into) - city.corner_flat(n)).normalized().dot(ahead)
			if dot > best:
				best = dot
				from = n
		if best < -1.0:
			_verdict(way["name"], false, "no road leads into the deck's first place %s" % into)
			return
	var route: Array = [from]        # every junction the car is to pass, in order, to the end of the deck and one beyond
	for i in range(i0, mini(i1 + 2, keys.size())):
		route.append(keys[i])
	# --bridges-turn=left|on|right: the road it takes where the deck's way ends, by its side of the deck's line (without it the car chooses, by chance)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bridges-turn="):
			var end: Vector2i = keys[i1 + 1]
			var out_way: Vector2 = (city.corner_flat(end) - city.corner_flat(keys[i1])).normalized()
			var side := out_way.rotated({"left": -PI / 2.0, "right": PI / 2.0}.get(a.get_slice("=", 1), 0.0) as float)
			for n: Vector2i in city.arms(end):
				if n != keys[i1] and city.roads.get(end, []).has(n) and (city.corner_flat(n) - city.corner_flat(end)).normalized().dot(side) > 0.8:
					route.append(n)
					break
			print("BRIDGES turn %s at %s: %s" % [a.get_slice("=", 1), end, route[-1] if route[-1] != end else "NO SUCH ROAD, by chance"])
	var flat: Vector3 = (city.corner_pos(into) - city.corner_pos(from)) * Vector3(1, 0, 1)
	var start_t := clampf(1.0 - 30.0 / maxf(flat.length(), 1.0), 0.15, 0.6)      # (30 m before the junction, or as far back as the stretch allows)
	var spot: Vector3 = Vector3(1, 0, 1) * city.corner_pos(from) + flat * start_t + ambient._right(flat.normalized()) * ambient._lane_off(city, from, into, 0)
	_hold_at(spot + ambient._right(flat.normalized()) * 25.0)
	await _settled(40.0)
	if no_deck:
		_strip_decks()
	# The way underneath, if there is one.
	var under := {"way": "", "passed": {}, "stuck": 0, "high": -INF, "watched": 0.0, "while_over": 0, "still": {}, "mid": Vector3.ZERO}
	var crossing = null
	for c: Dictionary in city.ways.crossings():
		if c["ways"].has(way["name"]):
			var other: String = c["ways"][0] if c["ways"][1] == way["name"] else c["ways"][1]
			crossing = c
			under["way"] = other
			under["mid"] = c["at"]
			break
	# The car.
	var at := Vector3(spot.x, city.road_height(from, into, spot.x, spot.z) + 0.08, spot.z)
	var node: Node = main.spawn_entity({"id": "base:sedan" if Mods.defs.has("base:sedan") else ambient._ids("vehicle")[0], "xform": Transform3D(Basis.looking_at(-flat.normalized(), Vector3.UP), at), "color": "#c04030", "transient": true})
	if node == null:
		_verdict(way["name"], false, "no car could be put down at %s" % at.round())
		return
	node.autopilot = true
	node.linear_velocity = flat.normalized() * ambient.CAR_STARTS_AT
	var car := {"node": node, "a": from, "b": into, "next": route[2] if route.size() > 2 else into, "from": at, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
	car.merge(ambient._new_driver(node))
	ambient.cars.insert(0, car)      # (the front of the list: a smaller crowd is trimmed from the back)
	_car = car
	Rules.set_value("base:traffic", TRAFFIC)
	var got := {"deck_seen": [], "low": INF, "high": -INF, "below": 0, "below_what": "", "lane_worst": 0.0, "lane_looks": 0, "lane_what": "", "off_end": false, "lost": "", "secs": 0.0, "top": 0.0, "off_least": INF}
	var t0 := clock
	var last_strip := clock
	while clock - t0 < FOLLOW_LIMIT:
		await get_tree().physics_frame
		if not is_instance_valid(car["node"]) or not ambient.cars.has(car):
			got["lost"] = "the car was taken out of the traffic %.0f s after, on its way from %s to %s" % [clock - t0, car.get("a"), car.get("b")]
			break
		var v: Node3D = car["node"]
		var n := route.find(car["b"])
		if n >= 1 and n + 1 < route.size() and car["a"] == route[n - 1]:
			car["next"] = route[n + 1]                 # (ambient.gd chooses again only at the junction before)
		if no_deck and clock - last_strip > 0.5:
			last_strip = clock
			_strip_decks()
		_hold_at(v.global_position + (-v.global_basis.x * Vector3(1, 0, 1)).normalized() * 25.0)
		if crossing != null:
			_watch_under(under)
		got["top"] = maxf(got["top"], v.linear_velocity.length())
		if city.ways.is_deck(car["a"], car["b"]):
			var key := "%s>%s" % [car["a"], car["b"]]
			if got["deck_seen"].is_empty() or got["deck_seen"][-1] != key:
				got["deck_seen"].append(key)
			var low: float = v.global_position.y - city.ways.height_on(car["a"], car["b"], v.global_position.x, v.global_position.z)
			got["low"] = minf(got["low"], low)
			got["high"] = maxf(got["high"], low)
			if low < -LOW or low > HIGH:
				got["below"] += 1
				if got["below_what"] == "":
					got["below_what"] = "%.1f m %s the deck at %s, %.0f s after" % [absf(low), "below" if low < 0.0 else "above", v.global_position.round(), clock - t0]
			var fa: Vector2 = city.corner_flat(car["a"])
			var fb: Vector2 = city.corner_flat(car["b"])
			var dn := (fb - fa).normalized()
			var p := Vector2(v.global_position.x, v.global_position.z)
			var along := (p - fa).dot(dn)
			if along > LANE_FROM and along < fa.distance_to(fb) - LANE_FROM and car["dodge"] <= 0.0 and car["back"] <= 0.0:
				var err := absf((p - fa).dot(Vector2(-dn.y, dn.x)) - ambient._lane_off(city, car["a"], car["b"], car["lane"]))
				got["lane_looks"] += 1
				if err > got["lane_worst"]:
					got["lane_worst"] = err
					got["lane_what"] = "lane %d at %s" % [car["lane"], p.round()]
		elif car["a"] == keys[i1 + 1] and not got["deck_seen"].is_empty():
			# (it has turned to its next road, which it does before the junction: follow it over the last of the deck and OFF_ON metres on along the land)
			var last_flat: Vector2 = city.corner_flat(keys[i1 + 1])
			var ahead_flat: Vector2 = (last_flat - city.corner_flat(keys[i1])).normalized()
			var here_flat := Vector2(v.global_position.x, v.global_position.z)
			if end_gone and not got.has("cut"):
				got["cut"] = true
				(v as CollisionObject3D).collision_layer = 0      # (nothing holds it from here: taking the deck away alone dropped it by next to nothing, its end lies on the bank)
				(v as CollisionObject3D).collision_mask = 0
			var on := (here_flat - last_flat).dot(ahead_flat)
			var aside := absf((here_flat - last_flat).cross(ahead_flat))      # (a car that turns right keeps to the near lane of the cross street, short of the deck's end line but off to its side: it has left the deck too)
			var road_y: float = city.ways.height_on(keys[i1], keys[i1 + 1], here_flat.x, here_flat.y) if on < 0.0 and aside < OFF_ON else city.road_height(car["a"], car["b"], here_flat.x, here_flat.y)
			got["off_least"] = minf(got["off_least"], v.global_position.y - road_y)
			if here_flat.distance_to(last_flat) >= OFF_ON and (on > -1.0 or (aside >= OFF_ON and not "--bridges-old-end" in OS.get_cmdline_user_args())):
				got["off_end"] = got["off_least"] > -OFF_LOW
				got["secs"] = clock - t0
				if not got["off_end"]:
					got["lost"] = "not lost, but it fell %.2f m under the road as it left the deck" % -got["off_least"]
				break
		elif v.global_position.y < city.height(v.global_position.x, v.global_position.z) - 3.0:
			got["below"] += 1
			if got["below_what"] == "":
				got["below_what"] = "%.1f m under the land at %s, %.0f s after (off the deck's route)" % [city.height(v.global_position.x, v.global_position.z) - v.global_position.y, v.global_position.round(), clock - t0]
	if not got["off_end"] and got["lost"] == "" and is_instance_valid(car["node"]):
		var at_end: Node3D = car["node"]
		got["lost"] = "not lost; at the end it was at %s, going %.1f m/s, on its way from %s to %s" % [at_end.global_position.round(), at_end.linear_velocity.length(), car.get("a"), car.get("b")]
	var want: Array = decks.map(func(i): return "%s>%s" % [keys[i], keys[i + 1]])
	var in_order: bool = got["deck_seen"] == want
	if crossing != null:
		under["while_over"] = under["passed"].size()
		var mid: Vector3 = crossing["at"]
		Rules.set_value("base:traffic", UNDER_TRAFFIC)
		_hold_at(Vector3(mid.x, 0.0, mid.z) + Vector3(18.0, 0.0, 18.0))
		var t1 := clock
		while clock - t1 < UNDER_LIMIT and (under["passed"].size() < 2 or clock - t1 < 10.0):
			await get_tree().physics_frame
			if no_deck and clock - last_strip > 0.5:
				last_strip = clock
				_strip_decks()
			_watch_under(under)
		under["watched"] = clock - t1
	var under_ok: bool = crossing == null or (under["passed"].size() >= 2 and under["stuck"] == 0 and under["high"] < 1.5)
	var ok: bool = (got["lost"] == "" or got["lost"].begins_with("not lost")) and got["off_end"] and in_order and got["below"] == 0 and got["lane_looks"] > 0 and got["lane_worst"] < LANE_OFF and under_ok
	_verdict(way["name"], ok, "a car put on the road from %s to %s drove %s of the deck's %d stretches (%.0f m) in order (%s)%s, %s; on the deck it was %.2f to %.2f m above its top, %d steps more than %.1f m below or %.1f m above%s; %d lane looks, at most %.3f m from its lane's middle%s; at most %.1f m/s%s. %s" % [
		city.corner_flat(from).round(), city.corner_flat(into).round(), got["deck_seen"].size(), decks.size(), deck_len, in_order,
		(" and off the far end, %.0f m on along the land, never under %.2f m from its road there, %.0f s after it was put down" % [OFF_ON, got["off_least"], got["secs"]]) if got["off_end"] else " and did NOT leave the far end",
		got["lost"] if got["lost"] != "" else "not lost", got["low"], got["high"], got["below"], LOW, HIGH, (" (first: " + got["below_what"] + ")") if got["below_what"] != "" else "",
		got["lane_looks"], got["lane_worst"], (" (" + got["lane_what"] + ")") if got["lane_what"] != "" else "", got["top"],
		"" if in_order else " (seen %s, wanted %s)" % [got["deck_seen"], want],
		("Underneath, %s at %s: %d of its cars passed within %.0f m of the crossing at speed (%d while the car was being followed, the rest in %.0f s watched after), at most %.2f m above their road; %d stood %.0f s near it" % [under["way"], crossing["at"].round(), under["passed"].size(), UNDER_NEAR, under["while_over"], under["watched"], under["high"], under["stuck"], STUCK]) if crossing != null else "It crosses no way (water), so no traffic underneath to watch."])
	if is_instance_valid(car["node"]):
		ambient.cars.erase(car)
		car["node"].queue_free()
	_car = {}


## The bridge rule's rail check: six crashes into the rail of one bridge's deck.
func _rails(way: Dictionary) -> void:
	Rules.set_value("base:traffic", 0)
	var keys: Array = way["keys"]
	var decks: Array = _deck_run(keys)
	var total := 0.0
	for i in decks:
		total += city.ways.length(keys[i], keys[i + 1])
	if decks.is_empty():
		_verdict(way["name"] + " rails", false, "the way has no deck stretch")
		return
	# Places along the whole deck: RAIL_END from its start (the car driven back towards the
	# start, so it runs on the deck), the middle, and RAIL_END from its end.
	var where: Array = [[RAIL_END, -1.0, "start"], [total * 0.5, 1.0, "middle"], [total - RAIL_END, 1.0, "end"]]
	# --bridges-model=x,z,half: the rails are a model's, standing half metres each side of (x, z) on the deck: the crashes are aimed along
	# them, RAIL_END from each of their ends and at their middle, not along the whole deck (which runs on past them over plain land)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bridges-model="):
			var m := arg.get_slice("=", 1).split(",")
			var at := Vector2(float(m[0]), float(m[1]))
			var reach := float(m[2])
			var cum := 0.0
			var best := INF
			var d_c := 0.0
			for i in decks:
				var fa: Vector2 = city.ways.flat(keys[i])
				var fb: Vector2 = city.ways.flat(keys[i + 1])
				var l: float = fa.distance_to(fb)
				var t := clampf((at - fa).dot(fb - fa) / maxf(l * l, 0.001), 0.0, 1.0)
				var gap: float = (fa + (fb - fa) * t).distance_to(at)
				if gap < best:
					best = gap
					d_c = cum + t * l
				cum += city.ways.length(keys[i], keys[i + 1])
			where = [[maxf(d_c - reach + RAIL_END, 0.0), -1.0, "start"], [d_c - reach * 0.5, -1.0, "quarter"], [d_c, 1.0, "middle"], [d_c + reach * 0.5, 1.0, "three-quarter"], [minf(d_c + reach - RAIL_END, total), 1.0, "end"]]
	var half: float = float(way["width"]) * 0.5 + city.ways.outside(str(way["kind"]))
	var kept: Array = []
	var held := {-1.0: 0, 1.0: 0}      # crashes the rail itself stopped, over a drop, on each side
	var bad := 0
	for w in where:
		for side: float in [-1.0, 1.0]:
			# (A car stopped short of the rail by something on the deck, a lamp on an avenue's
			# pavement, has tested nothing: it is tried again 5 m on, towards the deck's middle.)
			var r: Array = []
			for tries in 3:
				var dd: float = float(w[0]) + 5.0 * tries * (1.0 if float(w[0]) < total * 0.75 else -1.0)
				r = await _crash(keys, decks, dd, float(w[1]), side, half, str(way["kind"]))
				if r[2]:
					break
			kept.append("%s %s: %s" % [w[2], "left" if side < 0.0 else "right", r[1]])
			if not r[0]:
				bad += 1
			elif r.size() > 3 and r[3]:
				held[side] += 1
	_verdict(way["name"] + " rails", bad == 0 and held[-1.0] > 0 and held[1.0] > 0, "the rail itself stopped %d on the left and %d on the right over a drop (one each side wanted; a car touches it within %.2f m of its line); " % [held[-1.0], held[1.0], touch] + "%d of %d crashes at %.0f m/s and %.0f degrees into the rail stayed on the deck (%.0f m of deck%s): %s" % [2 * where.size() - bad, 2 * where.size(), CRASH_SPEED, angle, total, "; --bridges-no-rails: %d bodies of ways' things taken away" % _stripped_rails if no_rails else "", "; ".join(kept)])


## The crashes into the ends of the rail on a deck's kerb. Nothing is asked of a bridge that has none.
func _noses(way: Dictionary) -> void:
	Rules.set_value("base:traffic", 0)
	var keys: Array = way["keys"]
	var decks: Array = _deck_run(keys)
	if decks.is_empty():
		return
	var kept: Array = []
	var bad := 0
	for e in 2:
		var a: Vector2i = keys[decks[0]] if e == 0 else keys[decks[-1] + 1]
		var b: Vector2i = keys[decks[0] + 1] if e == 0 else keys[decks[-1]]
		var own: String = city.ways.look_name_at(a, b)
		if own == "":
			own = str(way["kind"])
		if _guard_in(own) <= 0.0:
			if KERB_RAILED.has(way["name"]):
				bad += 1
				kept.append("%s: FAULT: no rail on its kerb" % ["start" if e == 0 else "end"])
			continue
		var line: float = float(way["width"]) * 0.5 + city.ways.outside(own) - _guard_in(own)
		for side: float in [-1.0, 1.0]:
			for aside: float in ([] if scrape_only else [0.0, NOSE_ASIDE]):
				var r: Array = await _nose(a, b, side, line, aside, line + _guard_in(own))
				kept.append("%s %s%s: %s" % ["start" if e == 0 else "end", "left" if side < 0.0 else "right", "" if aside == 0.0 else " %.2f m in" % aside, r[1]])
				print("BRIDGES %s, rail's %s" % [way["name"], kept[-1]])
				if not r[0]:
					bad += 1
			for from: float in SCRAPE_FROM:
				var sc: Array = await _nose(a, b, side, line, 0.0, line + _guard_in(own), from)
				kept.append("%s %s scraping off the bridge from %.1f m in: %s" % ["start" if e == 0 else "end", "left" if side < 0.0 else "right", from, sc[1]])
				print("BRIDGES %s, rail's %s" % [way["name"], kept[-1]])
				if not sc[0]:
					bad += 1
	if kept.is_empty():
		return
	_verdict(way["name"] + " rail ends", bad == 0, "%d of %d cars sent into the end of the kerb's rail, or along it and past its end, at %.0f m/s came to rest on their wheels and drove away: %s" % [kept.size() - bad, kept.size(), CRASH_SPEED, "; ".join(kept)])


## One of them, onto the deck at place a towards b: [whether it did as asked, what was seen].
func _nose(a: Vector2i, b: Vector2i, side: float, line: float, aside: float, edge: float, scrape_from := 0.0) -> Array:
	var fa: Vector2 = city.ways.flat(a)
	var dn: Vector2 = (city.ways.flat(b) - fa).normalized()
	var right := Vector2(-dn.y, dn.x)
	var start: Vector2 = fa - dn * NOSE_RUN + right * side * (line - aside)
	var go := dn
	var scrape := scrape_from > 0.0
	if scrape:                       # (its front corner, 2.1 m ahead and 0.9 m out, comes to the rail scrape_from before the end)
		go = -dn * cos(deg_to_rad(SCRAPE_ANGLE)) + right * side * sin(deg_to_rad(SCRAPE_ANGLE))
		start = fa + dn * (scrape_from + 2.0) + right * side * (line - 0.1 - 0.9 - 2.1 * sin(deg_to_rad(SCRAPE_ANGLE))) - go * 5.0
	_hold_at(Vector3(fa.x, 0.0, fa.y) - Vector3(right.x, 0.0, right.y) * side * 25.0)
	await _settled(40.0)
	var y0: float = maxf(city.height(start.x, start.y), city.ways.height_on(a, b, start.x, start.y))
	var dir3 := Vector3(go.x, 0.0, go.y)
	var node: Node = main.spawn_entity({"id": "base:sedan" if Mods.defs.has("base:sedan") else ambient._ids("vehicle")[0], "xform": Transform3D(Basis.looking_at(-dir3, Vector3.UP), Vector3(start.x, y0 + 0.6, start.y)), "color": "#3070c0", "transient": true})
	if node == null:
		return [false, "no car could be put down"]
	node.autopilot = true
	node.in_brake = 1.0
	await get_tree().create_timer(0.8).timeout      # (down on its wheels first)
	node.linear_velocity = dir3 * CRASH_SPEED
	var v: Node3D = node
	var met := -1.0                  # its speed as its nose came to the rail's end
	var least := INF                 # scraping: the nearest the deck's end, or the furthest past it, its middle got
	var far := -INF                  # how far past the deck's end its middle got
	var high := 0.0                  # how far up over the deck it got there
	var near := -INF                 # scraping: how near the rail's line its middle came on the deck
	var over := false                # past the deck's outer edge, or under its top
	var t0 := clock
	var still := 0.0
	while clock - t0 < 7.0 and still < 0.5:
		await get_tree().physics_frame
		if not is_instance_valid(node):
			return [false, "the car was taken away"]
		var rel := Vector2(v.global_position.x, v.global_position.z) - fa
		var on := rel.dot(dn)
		far = maxf(far, on)
		least = minf(least, on)
		if scrape and on > 0.0:
			near = maxf(near, rel.dot(right) * side - line)
		if met >= 0.0 and on > -3.0:
			high = maxf(high, v.global_position.y - city.ways.height_on(a, b, v.global_position.x, v.global_position.z))
		if OS.get_cmdline_user_args().has("--bridges-crash-say"):
			print("BRIDGES nose t %.2f on %.2f across %.2f up %.2f v %s level %.2f spin %s" % [clock - t0, on, rel.dot(right) * side - line, v.global_position.y - city.ways.height_on(a, b, v.global_position.x, v.global_position.z), node.linear_velocity.snapped(Vector3.ONE * 0.1), v.global_basis.y.y, node.angular_velocity.snapped(Vector3.ONE * 0.1)])
		if met < 0.0 and (on < scrape_from + 2.6 if scrape else on > -2.6):
			met = node.linear_velocity.length()
		if on > 0.0 and (rel.dot(right) * side > edge or v.global_position.y < city.ways.height_on(a, b, v.global_position.x, v.global_position.z) - LOW):
			over = true
		node.in_steer = 0.0
		node.in_throttle = 0.5 if met < 0.0 else 0.0
		node.in_brake = 0.0 if met < 0.0 or clock - t0 < 2.0 else 1.0      # (let go at the rail, and the brake on once the crash is over)
		still = still + get_physics_process_delta_time() if node.linear_velocity.length() < 0.2 and met >= 0.0 else 0.0
	var level: float = v.global_basis.y.y
	var at := v.global_position
	var went := 0.0
	var how := "neither way"
	for way: float in [-1.0, 1.0]:      # in reverse first, as anybody would, then forwards
		t0 = clock
		var from := v.global_position
		while clock - t0 < 3.0 and went < NOSE_FREE:
			node.in_brake = 0.0
			node.in_throttle = way
			await get_tree().physics_frame
			went = maxf(went, Vector2(v.global_position.x - from.x, v.global_position.z - from.z).length())
		if went >= NOSE_FREE:
			how = "in reverse" if way < 0.0 else "forwards"
			break
	var up: float = v.global_basis.y.y
	var stuck := scrape and least > -3.0      # (it never got past the end: caught on the rail on its way)
	var hit := near > -1.35 if scrape else aside > 0.0 or far < 0.0      # (it did touch the rail, or the rail's end did stop it)
	var ok := hit and not stuck and met >= CRASH_SPEED * 0.5 and not over and high <= NOSE_CLIMB and level >= NOSE_LEVEL and went >= NOSE_FREE and up >= NOSE_LEVEL
	var said_it := "%s%.1f m/s at the end, its middle %.1f m past it and %.2f m up at most, at rest leaning %.0f degrees at %s, then drove %.1f m (%s), leaning %.0f%s" % ["" if ok else "FAULT: ", maxf(met, 0.0), -least if scrape else far, high, rad_to_deg(acos(clampf(level, -1.0, 1.0))), at.round(), went, how, rad_to_deg(acos(clampf(up, -1.0, 1.0))), (", OFF THE BRIDGE" if over else "") + ("" if hit else ", NOT STOPPED BY THE RAIL'S END" if not scrape else ", NEVER TOUCHED THE RAIL, %.2f m off its line" % -near) + (", CAUGHT ON THE RAIL" if stuck else "")]
	node.queue_free()
	return [ok, said_it]


## One crash: [stayed on, what was seen, reached the rail]. Stayed on: it reached the rail,
## its middle never crossed the deck's outer edge, and it was never LOW m under the deck's top.
func _crash(keys: Array, decks: Array, at_d: float, heading: float, side: float, half: float, kind := "") -> Array:
	var d := at_d
	var a: Vector2i = keys[decks[0]]
	var b: Vector2i = keys[decks[0] + 1]
	for i in decks:
		a = keys[i]
		b = keys[i + 1]
		var l: float = city.ways.length(a, b)
		if d <= l or i == decks[-1]:
			break
		d -= l
	var own: String = city.ways.look_name_at(a, b)      # (a stretch may wear a look of its own, wider than its kind's: Oxgate's Main is a country road with a main street's kerbs and walks over its bridge, and the rail stands at their outer edge)
	if kind != "" and own != "" and own != kind:
		half += city.ways.outside(own) - city.ways.outside(kind)
	half -= _guard_in(own if own != "" else kind)         # (a barrier on the deck's kerb stands before the parapet: the crash is into that, and its line is the one not to be crossed)
	var fa: Vector2 = city.ways.flat(a)
	var fb: Vector2 = city.ways.flat(b)
	var dn := (fb - fa).normalized()
	var right := Vector2(-dn.y, dn.x)
	var hit := fa + dn * d + right * side * half          # the rail's line, at the place
	var go := (dn * heading).rotated(deg_to_rad(angle))
	if (go.dot(right) > 0.0) != (side > 0.0):
		go = (dn * heading).rotated(-deg_to_rad(angle))
	var start := hit - go * CRASH_RUN
	_hold_at(Vector3(hit.x, 0.0, hit.y) + Vector3(right.x, 0.0, right.y) * -side * 25.0)
	await _settled(40.0)
	if no_rails:
		_strip_rails()
	var y0: float = city.ways.height_on(a, b, start.x, start.y)
	var land_gap: float = city.ways.height_on(a, b, hit.x, hit.y) - city.height(hit.x, hit.y)      # the land under the rail's line here, below the deck's top (Windows 674: a deck's end over the land)
	var dir3 := Vector3(go.x, 0.0, go.y)
	var node: Node = main.spawn_entity({"id": "base:sedan" if Mods.defs.has("base:sedan") else ambient._ids("vehicle")[0], "xform": Transform3D(Basis.looking_at(-dir3, Vector3.UP), Vector3(start.x, y0 + 0.6, start.y)), "color": "#3070c0", "transient": true})
	if node == null:
		return [false, "no car could be put down", true]
	node.autopilot = true            # (driven by this tool, not the traffic: an empty car brakes)
	await get_tree().physics_frame
	node.linear_velocity = dir3 * CRASH_SPEED
	var t0 := clock
	var low := INF
	var out := -INF                  # how far past the rail's line it got, at most
	var at_rail := -1.0              # its speed as its middle came within 3 m of the rail's line (its front corner about to touch)
	var where_low := Vector3.ZERO
	var drop := 0.0                  # past the rail's line: the most the land there lay under the deck's top
	while clock - t0 < CRASH_WATCH:
		await get_tree().physics_frame
		if not is_instance_valid(node):
			return [false, "the car was taken away", true]
		var v: Node3D = node
		node.in_steer = 0.0
		node.in_brake = 0.0
		node.in_throttle = 0.5 if at_rail < 0.0 else 0.0      # (held at speed up to the rail, then let go)
		var p := Vector2(v.global_position.x, v.global_position.z)
		var past := (p - fa).dot(right) * side - half
		if stop_short and past > -2.95:             # (--bridges-stop-short: stopped by nothing before it is at the rail)
			node.linear_velocity = Vector3.ZERO
		out = maxf(out, past)
		if at_rail < 0.0 and past > -3.0:
			at_rail = v.linear_velocity.length()
		var top: float = city.ways.height_on(a, b, p.x, p.y)
		if past >= 0.0:
			drop = maxf(drop, top - city.height(p.x, p.y))
		if OS.get_cmdline_user_args().has("--bridges-crash-say"):
			print("BRIDGES crash t %.2f at %s v %s past %.2f above %.2f freeze %s sleep %s" % [clock - t0, v.global_position, node.linear_velocity, past, v.global_position.y - top, node.freeze, node.sleeping])
		if v.global_position.y - top < low:
			low = v.global_position.y - top
			where_low = v.global_position
	# (Codex, Crucible 948: a car that comes to within 3 m of the rail's line at a crawl, or stopped, has crashed into
	# nothing. It reached the rail only at half the crash's speed or more; under that the crash is tried again.)
	# (Codex, be55c8b52: nor has one that came on at speed and stopped 2 m short of it.)
	touch = TOUCH + maxf(0.0, _rail_in(own if own != "" else kind) - TOUCH_IN)
	var reached := at_rail >= CRASH_SPEED * 0.5 and out > -touch
	# Windows 674: a deck's end may lie over the land (Oxgate's bridge at Main runs 13 m on from its abutment to Water
	# Street). A car that leaves the road there is on the ground beside it, as beside any road: no drop, so no rail is
	# asked for. BESIDE is the most the land may lie under the deck's top for that.
	# Tightened after Codex's check (Crucible 879): it holds only where the land under the rail's own line at the crash's
	# place is that near the deck's top (so never in mid-span, whatever the car then lands on), only for a car that
	# came at the line at speed, and only for one that truly left the road.
	var beside := reached and at_rail >= CRASH_SPEED * 0.5 and out > 0.0 and land_gap < BESIDE and low > -LOW and drop < BESIDE
	var ok := reached and low > -LOW and (out < 0.0 or beside)
	var said_it := "%s, %.1f m/s at the rail, at most %.1f m past its line, at least %.2f m above the deck's top%s" % [("left it for the land beside it, %.2f m down at most (no rail there, and no drop: the land %.2f m under the deck's top at the rail's line)" % [drop, land_gap]) if beside else "stayed on" if ok else ("NEVER REACHED THE RAIL AT SPEED" if not reached else "WENT OVER"), maxf(at_rail, 0.0), out, low, "" if ok else " (at %s)" % where_low.round()]
	node.queue_free()
	return [ok, "%s (at %.0f m along the deck)" % [said_it, at_d], reached, ok and not beside and land_gap >= BESIDE]


## How far inside the rail's line the face of a deck's own rail stands, from its look and the rail's solid (0 where its look has none:
## a bridge railed by its model). A parapet 0.4 m inside the line stops a sedan's middle 2.4 m short of it, touching.
func _rail_in(look_name: String) -> float:
	var most := 0.0
	var guarded := _guard_in(look_name) > 0.0
	for p: Dictionary in city.ways.look_of(look_name).get("pieces", []):
		if guarded and str(p.get("where", "edge")) == "pavement" and str(p.get("on", "both")) != "land":
			for s: Dictionary in Mods.data("street").get(str(p["id"]), {}).get("solid", []):
				most = maxf(most, float(s.get("size", [0.4, 1.0, 0.4])[2]) * 0.5 - float(s.get("pos", [0, 0, 0])[2]))      # (at most: its line is the barrier's own)
			continue
		if guarded or str(p.get("on", "both")) == "land" or str(p.get("where", "edge")) != "edge" or not bool(p.get("joined", false)):
			continue
		for s: Dictionary in Mods.data("street").get(str(p["id"]), {}).get("solid", []):
			most = maxf(most, -float(p.get("back", 0.0)) + float(s["size"][2]) * 0.5 + absf(float(s["pos"][2])))
	return most


## How far inside the deck's outer edge the line of a barrier on its kerb lies, from its look (0 where it has none).
func _guard_in(look_name: String) -> float:
	var look: Dictionary = city.ways.look_of(look_name)
	if not look.get("kerb") is Dictionary:
		return 0.0
	for p: Dictionary in look.get("pieces", []):
		if str(p.get("where", "edge")) == "pavement" and str(p.get("on", "both")) != "land" and bool(p.get("joined", false)):
			return float(look["kerb"].get("pavement", 0.0)) - float(p.get("back", 0.0))
	return 0.0


## --bridges-no-rails: every built square's ways' things (the rails, barriers and kerbs) taken away.
func _strip_rails() -> void:
	for k: Vector2i in city.cells.keys() + city._open.keys():
		var cell = city._have(k)
		if cell == null or cell["root"] == null:
			continue
		for d: Node in cell["root"].find_children("WayThings", "", true, false):
			d.get_parent().remove_child(d)
			d.queue_free()
			_stripped_rails += 1
		for d: Node in cell["root"].find_children("*", "Node3D", true, false):      # (a bridge railed by a model, not by the road: Oxgate's at Main, Windows 674)
			if d.has_meta("deck_rail") and not d.is_queued_for_deletion():
				d.get_parent().remove_child(d)
				d.queue_free()
				_stripped_rails += 1


## The traffic on the way underneath, near the crossing: cars that pass at speed, and any standing still.
func _watch_under(under: Dictionary) -> void:
	var mid: Vector3 = under["mid"]
	var dt := get_physics_process_delta_time()
	for c: Dictionary in ambient.cars:
		if not is_instance_valid(c["node"]) or is_same(c, _car):
			continue                 # (a car freed this step: not looked at, and never held in a typed variable)
		var v: Node3D = c["node"]
		var w = city.way_of(c["a"], c["b"])
		if w == null or w["name"] != under["way"]:
			continue
		var d := Vector2(v.global_position.x - mid.x, v.global_position.z - mid.z).length()
		if d < UNDER_NEAR and v.linear_velocity.length() > 5.0:
			under["passed"][v.get_instance_id()] = true
			under["high"] = maxf(under["high"], v.global_position.y - city.road_height(c["a"], c["b"], v.global_position.x, v.global_position.z))
		var still: Dictionary = under["still"]
		if d < UNDER_NEAR * 2.0 and v.linear_velocity.length() < 0.5:
			var id := v.get_instance_id()
			still[id] = float(still.get(id, 0.0)) + dt
			if still[id] >= STUCK and still[id] - dt < STUCK:
				under["stuck"] += 1
		else:
			still.erase(v.get_instance_id())


func _physics_process(delta: float) -> void:
	clock += delta
	if _hold != Vector3.INF and me != null:
		me.global_position = _hold
		if me.get("velocity") != null:
			me.velocity = Vector3.ZERO


## Hold the player 25 m above the land here: in reach of the traffic, touching nothing.
func _hold_at(at: Vector3) -> void:
	_hold = Vector3(at.x, city.height(at.x, at.z) + 25.0, at.z)
	me.global_position = _hold


## --bridges-no-deck: every deck's solid body in a built square, taken away.
func _strip_decks() -> void:
	for k: Vector2i in city.cells.keys() + city._open.keys():      # (open country's squares, where most of this map's ways are, are kept apart from the blocks)
		var cell = city._have(k)
		if cell == null or cell["root"] == null:
			continue
		for d: Node in cell["root"].find_children("WayDecks", "", true, false):
			d.get_parent().remove_child(d)
			d.queue_free()
			_stripped += 1


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("BRIDGES %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


## Wait until nothing is waiting to be built or brought to life (or `most` seconds have gone).
func _settled(most: float) -> void:
	var t := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - t < most * 1000.0:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout
