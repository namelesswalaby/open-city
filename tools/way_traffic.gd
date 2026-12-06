extends Node
## Development tool: traffic on ways (mods/base/scripts/ambient.gd driving the roads of
## core/ways.gd).
##     -- --host --waytraffic        (needs no window; a few minutes: one car is followed
##                                    once round a 7.5 km ring at motorway speed)
##     ... --kerbs-in-lanes          kerbs solid on another way's paving too (core/ways.gd
##                                    kerb_clear off)
##     ... --median-turns            cars may turn left across the ring's median barrier
##                                    (ambient.gd median_barriers off): the on ramp backs up
## It runs on the ways tool's own map (tools/ways.gd): a ring motorway of six lanes with a
## 4 m median, an avenue of four lanes that leaves the town and bridges the ring, a one-way
## ramp off the ring onto the avenue and one from the avenue onto the ring, and a country
## road that meets the ring. With the traffic rule turned up it checks:
##   1. lanes: cars on the ring keep to its lanes, three each way, none in the median;
##   2. give way by rank: the lesser road's lane has the give-way line where ways meet;
##   3. off: a ring car sent down the off ramp drives it in order and joins the avenue,
##      waiting at its line until the avenue is clear;
##   4. on: an avenue car sent up the on ramp gives way to the ring and joins it;
##   5. round the ring: that car is followed (the player is moved along beside it, since
##      traffic lives only near a player) until it has driven all 72 stretches of the ring;
##   6. the bridge: cars put on the avenue's deck are on it, none under it, they drive off
##      its ends, and ring cars pass beneath on the land;
##   7. one way: across the whole run no car goes against a one-way stretch, by its route
##      or by its wheels once it is 5 m along it (before that it is still turning off the
##      road it came along), watched here and by ambient.gd's own count;
##   8. far off: the far crowd (core/far_crowd.gd) has cars on the ring, in its lanes, and
##      none jumps.
## Which car is sent where is chosen by this tool (it sets the car's next turning, always
## to a road that may be driven), so that the ramps are tried every run, not by chance.
## Ends with WAYTRAFFIC: PASS or WAYTRAFFIC: FAIL.

const WaysTool := preload("res://tools/ways.gd")
const VERDICTS := 8
const SIDE := 26.0               # the player is kept this far to the right of the car being followed
const LAP_LIMIT := 600.0         # seconds the lap may take at most

var main: Node
var ambient_off_median := false
var me: Node3D
var city: Node
var ambient: Node
var failed: Array = []
var said := 0
var clock := 0.0
var ring: Array = []             # the ring's junctions, place 0 to 71
var at_ring: Dictionary = {}     # junction -> its place on the ring
var off: Array = []
var on: Array = []
var avenue: Array = []
var lane_road: Array = []
var ring_way: Dictionary = {}
var looking := false

# What is seen of every car on a way, every physics step (from here, not from ambient.gd's own counts).
var w := {
	"lane_samples": 0, "lane_err": 0.0, "lane_err_what": "", "nearest_middle": INF, "lanes": {},
	"ramp_steps": 0, "ramp_cars": {}, "wrong": 0, "wrong_what": "", "against": 0, "against_what": "",
	"deck_steps": 0, "deck_low": INF, "deck_high": -INF, "under": 0, "under_what": "", "deck_cars": {}, "deck_left": 0,
	"under_passes": 0, "under_pass_high": -INF,
	"ramp_joins": 0, "across_median": 0, "across_what": "",
}
var _was: Dictionary = {}        # car (instance id) -> the stretch it was on last step


func run(m: Node) -> void:
	main = m
	if OS.get_cmdline_user_args().has("--median-turns"):      # (the fault found in Iteration 150 put back: cars may turn left across the ring's median barrier; "on the ring" should fail)
		ambient_off_median = true
	if OS.get_cmdline_user_args().has("--kerbs-in-lanes"):      # (the fault of Iteration 136 put back: kerb shapes on another way's paving, as at the on ramp's merge; "on the ring" must fail)
		while main.city == null or main.city.ways == null:
			await get_tree().process_frame
		main.city.ways.kerb_clear = false
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	if ambient_off_median:
		ambient.median_barriers = false
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	var by_name: Dictionary = {}
	for way: Dictionary in city.ways.list:
		by_name[way["name"]] = way
	ring_way = by_name["ring"]
	ring = ring_way["keys"].slice(0, WaysTool.RING_PLACES)
	for n in ring.size():
		at_ring[ring[n]] = n
	off = by_name["ring_off"]["keys"]
	on = by_name["ring_on"]["keys"]
	avenue = by_name["avenue"]["keys"]
	lane_road = by_name["lane"]["keys"]
	var began := Time.get_ticks_msec()

	# 2 first (it needs no cars): where ways meet, the lesser road gives way.
	var lines := {
		"the on ramp into the ring": [city.line_at(on[-2], ring[10]), "give_way"],
		"the ring at the on ramp": [city.line_at(ring[9], ring[10]), ""],
		"the off ramp into the avenue": [city.line_at(off[-2], avenue[5]), "give_way"],
		"the avenue at the off ramp": [city.line_at(avenue[4], avenue[5]), ""],
		"the country road into the ring": [city.line_at(lane_road[1], ring[36]), "give_way"],
		"the ring at the country road": [city.line_at(ring[35], ring[36]), ""],
		"the ring where the off ramp leaves": [city.line_at(ring[7], ring[8]), ""],
	}
	var lines_ok := true
	var said_lines: Array = []
	for what: String in lines:
		said_lines.append("%s: %s" % [what, "\"%s\"" % lines[what][0] if lines[what][0] != "" else "nothing"])
		if lines[what][0] != lines[what][1]:
			lines_ok = false
	var right_ok: bool = city.right_of_way(ring[9], ring[10]) and city.right_of_way(avenue[4], avenue[5]) and not city.right_of_way(on[-2], ring[10])
	_verdict("give way", lines_ok and right_ok and city.signals.is_empty(),
		"%s; the ring and the avenue have the right of way where a ramp joins them, the ramp does not; no traffic lights" % "; ".join(said_lines))

	# 3. Off the ring: stand by the ring near the off ramp, let the traffic come, and send
	#    the first ring car coming up to place 8 down the ramp.
	_put_me(_beside_ring(7, 40.0))
	await _settled(40.0)
	looking = true
	Rules.set_value("base:traffic", 12)
	var first_off: Dictionary = {}
	var waited := clock
	while first_off.is_empty() and clock - waited < 90.0:
		await get_tree().physics_frame
		for c: Dictionary in ambient.cars:
			if is_instance_valid(c["node"]) and at_ring.has(c["a"]) and at_ring.has(c["b"]) and _heading_for(c, 8) and _ring_up(c):      # (up the places: on the ramp's side of the median barrier)
				first_off = c
				break
	var off_seen := {"ramp": [], "held": false, "held_secs": 0.0, "went_gap": INF, "on_avenue": false, "secs": 0.0, "lost": ""}
	var told_why := 0
	if not first_off.is_empty():
		var t0 := clock
		while clock - t0 < 120.0:
			await get_tree().physics_frame
			if not is_instance_valid(first_off["node"]) or not ambient.cars.has(first_off):
				off_seen["lost"] = "the car was taken out of the traffic at %s" % [first_off.get("a")]
				break
			_follow(first_off["node"])
			if first_off["b"] == ring[8] and first_off["next"] != off[1]:
				first_off["next"] = off[1]
			if first_off["b"] == avenue[5]:
				if first_off["next"] != avenue[4]:
					first_off["next"] = avenue[4]
				if first_off["line"] == "held":
					off_seen["held"] = true
					off_seen["held_secs"] += get_physics_process_delta_time()
					if off_seen["held_secs"] > 4.0 * (told_why + 1) and told_why < 4:
						told_why += 1
						_why_held(avenue[5], first_off)
				elif first_off["line"] == "go" and off_seen["went_gap"] == INF:
					off_seen["went_gap"] = _gap_for(avenue[5], first_off)
			if off.slice(1).has(first_off["b"]) and (off_seen["ramp"].is_empty() or off_seen["ramp"][-1] != first_off["b"]):
				off_seen["ramp"].append(first_off["b"])
			if first_off["a"] == avenue[5] and first_off["b"] == avenue[4]:
				off_seen["on_avenue"] = true
				off_seen["secs"] = clock - t0
				break
	var in_order: bool = off_seen["ramp"] == off.slice(1)
	_verdict("off the ring", not first_off.is_empty() and in_order and off_seen["held"] and off_seen["on_avenue"] and off_seen["went_gap"] > 2.0,
		("no ring car came up to the off ramp in 90 s" if first_off.is_empty() else
		"a %s on the ring was sent down the off ramp at place 8: it drove the ramp's %d stretches in order (%s), stood at the avenue's give-way line (%s, for %.1f s) and went when the nearest avenue car was %s away, and was on the avenue towards the town %.0f s after the ramp was chosen%s" % [
			first_off["node"].def_id if is_instance_valid(first_off["node"]) else "car", off_seen["ramp"].size(), in_order, off_seen["held"], off_seen["held_secs"],
			("%.1f s" % off_seen["went_gap"]) if off_seen["went_gap"] < INF else "more than the road could show", off_seen["secs"], "; " + off_seen["lost"] if off_seen["lost"] != "" else ""]))

	# 4 and 5. On the ring, and round it: stand by the avenue before the on ramp; send the
	#    first car going out of town up the ramp, then once round the ring.
	Rules.set_value("base:traffic", 0)
	await get_tree().create_timer(1.0).timeout
	var out_at: Vector2 = WaysTool.avenue_place(330.0) + Vector2(WaysTool.DIAG.y, -WaysTool.DIAG.x) * -30.0
	_put_me(Vector3(out_at.x, 0.0, out_at.y))
	await _settled(30.0)
	Rules.set_value("base:traffic", 10)
	var rider: Dictionary = {}
	waited = clock
	while rider.is_empty() and clock - waited < 90.0:
		await get_tree().physics_frame
		for c: Dictionary in ambient.cars:
			if is_instance_valid(c["node"]) and ((c["a"] == avenue[2] and c["b"] == avenue[3]) or (c["a"] == avenue[3] and c["b"] == avenue[4]) or (c["a"] == on[0] and c["b"] == on[1])):
				rider = c
				break
	var on_seen := {"ramp": [], "held": false, "held_secs": 0.0, "went_gap": INF, "joined": false, "lost": "",
		"t": {}, "kerb_secs": 0.0, "backed": 0, "ahead": 0, "blocks": []}      # (where its time went: when it reached each part, s from being chosen)
	var lap := {"stretches": 0, "places": [], "secs": 0.0, "top": 0.0, "metres": 0.0, "lane_err": 0.0, "slowest_mid": INF}
	if not rider.is_empty():
		Rules.set_value("base:traffic", 6)      # (fewer for the lap: the car is followed, not the crowd)
		var t0 := clock
		var lap_from := -1.0
		var last_b: Vector2i = rider["b"]
		var last_pos: Vector3 = rider["node"].global_position
		var skip := OS.get_cmdline_user_args().has("--skip-lap")      # (--skip-lap: up the ramp and onto the ring only, for a quick look: 40 s from joining it, up to 120 s to get there)
		var lap_limit := 120.0 if skip else LAP_LIMIT
		while clock - t0 < lap_limit:
			await get_tree().physics_frame
			if skip and on_seen["joined"] and clock - lap_from > 40.0:
				break
			if not is_instance_valid(rider["node"]) or not ambient.cars.has(rider):
				on_seen["lost"] = "the car was taken out of the traffic on its way from %s to %s" % [rider.get("a"), rider.get("b")]
				break
			var node: Node3D = rider["node"]
			_follow(node)
			var ts: Dictionary = on_seen["t"]
			if absf(float(node.get("_kerb_given"))) > 0.001:
				on_seen["kerb_secs"] += get_physics_process_delta_time()
			if rider["back"] > 0.0 and not on_seen.get("backing", false):
				on_seen["backed"] += 1
				ts["backed up %d" % on_seen["backed"]] = clock - t0
			on_seen["backing"] = rider["back"] > 0.0
			if rider["b"] == on[1] and not ts.has("ramp"):
				ts["ramp"] = clock - t0
			if rider["b"] == ring[10] and not ts.has("last stretch"):
				ts["last stretch"] = clock - t0
				for o: Dictionary in ambient.cars:
					if not is_same(o, rider) and o["b"] == ring[10] and o["a"] == rider["a"] and is_instance_valid(o["node"]):
						on_seen["ahead"] += 1
			if rider["b"] == ring[10] and rider["line"] == "held" and not ts.has("line"):
				ts["line"] = clock - t0
			if rider["b"] == ring[10] and rider["line"] == "go" and not ts.has("went"):
				ts["went"] = clock - t0
			if rider["b"] == ring[10] and not on_seen["joined"] and on_seen["blocks"].size() < 8 and clock - float(on_seen.get("block_at", -99.0)) > 4.0:
				var head: Array = ambient._queues.get(ring[10], [])
				if not head.is_empty() and float(head[0]["held"]) > 3.0:
					on_seen["block_at"] = clock
					on_seen["blocks"].append(_what_blocks(ring[10], head[0]))
			# Where it is to go next: up the ramp from the avenue, then round the ring, up the places.
			if rider["b"] == avenue[4] and rider["a"] == avenue[3]:
				rider["next"] = on[1]
			elif at_ring.has(rider["b"]):
				rider["next"] = ring[(int(at_ring[rider["b"]]) + 1) % ring.size()]
			if rider["b"] == ring[10] and not on_seen["joined"]:
				if rider["line"] == "held":
					on_seen["held"] = true
					on_seen["held_secs"] += get_physics_process_delta_time()
				elif rider["line"] == "go" and on_seen["went_gap"] == INF:
					on_seen["went_gap"] = _gap_for(ring[10], rider)
			if on.slice(1).has(rider["b"]) and (on_seen["ramp"].is_empty() or on_seen["ramp"][-1] != rider["b"]):
				on_seen["ramp"].append(rider["b"])
			if rider["a"] == ring[10] and rider["b"] == ring[11] and not on_seen["joined"]:
				on_seen["joined"] = true
				lap_from = clock
				ts["joined"] = clock - t0
			if on_seen["joined"]:
				lap["metres"] += Vector2(node.global_position.x - last_pos.x, node.global_position.z - last_pos.z).length()
				lap["top"] = maxf(lap["top"], node.linear_velocity.length())
				lap["lane_err"] = maxf(lap["lane_err"], _lane_error(rider))
				if rider["b"] != last_b and at_ring.has(rider["a"]) and at_ring.has(rider["b"]):
					lap["stretches"] += 1
					lap["places"].append(at_ring[rider["a"]])
					if lap["stretches"] >= ring.size():
						lap["secs"] = clock - lap_from
						break
			last_b = rider["b"]
			last_pos = node.global_position
	var on_order: bool = on_seen["ramp"] == on.slice(1)
	# (Stood at the line, or went from it: at a give-way line a driver who finds the ring clear
	# rolls on in the same step it reaches the line, never seen "held"; went_gap still says it
	# did not pull out in front of a ring car.)
	_verdict("on the ring", not rider.is_empty() and on_order and (on_seen["held"] or on_seen["t"].has("went")) and on_seen["joined"] and on_seen["went_gap"] > 2.0 and w["across_median"] == 0,
		("no car came along the avenue towards the on ramp in 90 s" if rider.is_empty() else
		"a car on the avenue was sent up the on ramp: it drove the ramp's %d stretches in order (%s), stood at the ring's give-way line (%s, for %.1f s; or rolled over it, finding the ring clear: %s), went when the nearest ring car was %s away, and joined the ring (%s)%s" % [
			on_seen["ramp"].size(), on_order, on_seen["held"], on_seen["held_secs"], not on_seen["held"] and on_seen["t"].has("went"), ("%.1f s" % on_seen["went_gap"]) if on_seen["went_gap"] < INF else "more than the road could show", on_seen["joined"], "; " + on_seen["lost"] if on_seen["lost"] != "" else ""])
		+ "; %d cars went onto the ring from the on ramp or off it down the off ramp, %d of them across the median barrier%s" % [w["ramp_joins"], w["across_median"], w["across_what"]])
	if not rider.is_empty():
		var parts: Array = []
		for key in on_seen["t"]:
			parts.append("%s %.0f" % [key, on_seen["t"][key]])
		print("WAYTRAFFIC on the ring, where its time went (s from being chosen, of %.0f): %s; %d cars ahead of it on the last stretch; a kerb turned its wheels for %.1f s" % [
			120.0 if OS.get_cmdline_user_args().has("--skip-lap") else LAP_LIMIT, ", ".join(parts), on_seen["ahead"], on_seen["kerb_secs"]])
		for b in on_seen["blocks"]:
			print("WAYTRAFFIC on the ring, the first car at its line: " + b)
	var places_in_order := true
	for n in lap["places"].size():
		if int(lap["places"][n]) != (10 + n) % ring.size():
			places_in_order = false
	var ring_length := 0.0
	for n in ring.size():
		ring_length += city.ways.length(ring[n], ring[(n + 1) % ring.size()])
	if OS.get_cmdline_user_args().has("--skip-lap"):      # (40 s cannot be a lap of the ring: not judged, rather than a FAIL every time)
		print("WAYTRAFFIC round the ring: not judged (--skip-lap). %d stretches of %d in 40 s, at most %.1f m/s, never more than %.2f m from the middle of its lane" % [lap["stretches"], ring.size(), lap["top"], lap["lane_err"]])
	else:
		_verdict("round the ring", lap["stretches"] == ring.size() and places_in_order and lap["metres"] > ring_length * 0.97 and lap["top"] > 22.0 and lap["lane_err"] < 1.6,
			"followed from the on ramp: %d of the ring's %d stretches driven, place after place in order (%s), %.0f m of the ring's %.0f m in %.0f s (%.1f m/s on average, %.1f at most; the ring's speed is %.0f), never more than %.2f m from the middle of its lane away from the places%s" % [
				lap["stretches"], ring.size(), places_in_order, lap["metres"], ring_length, lap["secs"], lap["metres"] / maxf(lap["secs"], 0.1), lap["top"], float(ring_way["speed"]), lap["lane_err"],
				"; " + on_seen["lost"] if on_seen["lost"] != "" else ""])

	# 6. The bridge: stand beside the place the avenue crosses the ring, and watch.
	Rules.set_value("base:traffic", 0)
	await get_tree().create_timer(1.0).timeout
	var bridge: Vector2 = WaysTool.avenue_place(846.0) + Vector2(WaysTool.DIAG.y, -WaysTool.DIAG.x) * 45.0 + WaysTool.DIAG * 30.0
	_put_me(Vector3(bridge.x, 0.0, bridge.y))
	await _settled(30.0)
	var deck_sent_before: int = ambient.stats["deck_spawns"]
	Rules.set_value("base:traffic", 16)
	var t_bridge := clock
	while clock - t_bridge < 75.0 and not (int(ambient.stats["deck_spawns"]) - deck_sent_before >= 3 and w["deck_left"] >= 2 and w["under_passes"] >= 2 and clock - t_bridge > 30.0):
		await get_tree().physics_frame
	var deck_sent: int = int(ambient.stats["deck_spawns"]) - deck_sent_before
	_verdict("the bridge", deck_sent >= 3 and float(ambient.stats["deck_spawn_off"]) < 0.6 and w["under"] == 0 and w["deck_low"] > -1.0 and w["deck_left"] >= 2 and w["under_passes"] >= 1 and w["under_pass_high"] < 3.0,
		"in %.0f s %d cars were put on the avenue's deck, at most %.2f m from its height; %d cars were on it, over %d steps, from %.2f to %.2f m above it; %d steps more than 1.5 m below it%s; %d drove off one of its ends; %d ring cars passed under it at place 9, at most %.2f m above the land there" % [
			clock - t_bridge, deck_sent, float(ambient.stats["deck_spawn_off"]), w["deck_cars"].size(), w["deck_steps"], w["deck_low"], w["deck_high"], w["under"], ": " + w["under_what"] if w["under_what"] != "" else "",
			w["deck_left"], w["under_passes"], w["under_pass_high"]])

	# 1. Lanes, from everything seen on the ring.
	var each: int = city.ways.lanes_each_way(ring_way)
	var lane_list: Array = w["lanes"].keys()
	lane_list.sort()
	_verdict("lanes", w["lane_samples"] > 2000 and w["lane_err"] < 1.6 and w["nearest_middle"] > float(ring_way["median"]) * 0.5 + 0.6 and w["lanes"].size() >= 4,
		"%d looks at cars on the ring between its places: the furthest from the middle of its lane was %.2f m off (%s); the nearest to the ring's middle line was %.2f m from it (the median is %.0f m, so 2 m each side); lanes used, by way and lane (0 the kerb lane, %d each way): %s" % [
			w["lane_samples"], w["lane_err"], w["lane_err_what"], w["nearest_middle"], float(ring_way["median"]), each, lane_list])

	# 7. One way, over the whole run.
	_verdict("one way", w["wrong"] == 0 and w["against"] == 0 and int(ambient.stats["wrong_way"]) == 0 and int(ambient.stats["against"]) == 0 and w["ramp_cars"].size() >= 3 and w["ramp_steps"] > 300,
		"%d cars were on the ramps over %d steps (%d times one backed up a few metres to go round something): %d steps with a car's route against its stretch's run%s, %d moving backwards along it faster than 2 m/s%s; ambient.gd counted %d and %d" % [
			w["ramp_cars"].size(), w["ramp_steps"], int(ambient.stats.get("ramp_backed", 0)), w["wrong"], " (" + w["wrong_what"] + ")" if w["wrong_what"] != "" else "", w["against"], " (" + w["against_what"] + ")" if w["against_what"] != "" else "",
			int(ambient.stats["wrong_way"]), int(ambient.stats["against"])])

	# 8. Far off: the far crowd's cars on the ring, seen from a place on it.
	looking = false
	var eye: Vector3 = city.corner_pos(ring[0])
	var census: Dictionary = main.far_crowd.census(eye, 1000.0, [eye], [0, 12, true])
	var on_lane := 0
	var off_lane := 0
	var worst_lane := 0.0
	for l: String in census["lines"]:
		var parts := l.split(" ")
		if parts[0] != "c" or int(parts[1]) >= 0:
			continue
		var p := Vector2(float(parts[3]), float(parts[4]))
		var miss := _off_any_lane(p)
		worst_lane = maxf(worst_lane, miss)
		if miss < 0.6:
			on_lane += 1
		else:
			off_lane += 1
	var moved: Dictionary = main.far_crowd.moved(eye, 1000.0, 1000.5, [0, 12, true])
	_verdict("far off", on_lane >= 4 and off_lane == 0 and int(moved["same"]) >= 4 and float(moved["most"]) < float(ring_way["speed"]) * 1.1 * 0.5 + 0.5,
		"from the ring's place 0, the far crowd has %d cars on the ways between 150 m and the edge of the built ground, %d in a lane of the ring (at most %.2f m off one) and %d off every lane; half a second later %d of them are the same cars, the furthest having moved %.1f m" % [
			on_lane + off_lane, on_lane, worst_lane, off_lane, int(moved["same"]), float(moved["most"])])

	var expected: int = VERDICTS - (1 if OS.get_cmdline_user_args().has("--skip-lap") else 0)      # (the lap is not judged with --skip-lap)
	if said != expected:
		failed.append("%d verdicts given, %d expected" % [said, expected])
	print("WAYTRAFFIC took %.0f s (%.0f s of game time); ambient.gd sent %d cars onto ways" % [(Time.get_ticks_msec() - began) / 1000.0, clock, int(ambient.stats["way_cars_sent"])])
	print("WAYTRAFFIC went round a wreck or a car left standing %d times (waited for the way to clear %d)" % [int(ambient.stats.get("wreck_round", 0)), int(ambient.stats.get("wreck_waited", 0))])
	print("WAYTRAFFIC: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


func _physics_process(delta: float) -> void:
	clock += delta
	if looking:
		_look_at_all()


## Every car on a way, every step: its lane on the ring, which way it goes on a one-way
## stretch, how high it is on a deck, and what it has just driven off or under.
func _look_at_all() -> void:
	for c: Dictionary in ambient.cars:
		var v: Node3D = c["node"]
		if not is_instance_valid(v):
			continue
		var way = city.way_of(c["a"], c["b"])
		if way == null:
			continue
		var key := v.get_instance_id()
		var fa: Vector2 = city.corner_flat(c["a"])
		var fb: Vector2 = city.corner_flat(c["b"])
		var dn: Vector2 = (fb - fa).normalized()
		var p := Vector2(v.global_position.x, v.global_position.z)
		var going := Vector2(v.linear_velocity.x, v.linear_velocity.z)
		if way["one_way"]:
			w["ramp_steps"] += 1
			w["ramp_cars"][key] = true
			var run: Array = city.ways.seg_keys[city.ways.edges[city._road_key(c["a"], c["b"])]]
			if run[0] != c["a"]:
				w["wrong"] += 1
				w["wrong_what"] = "%s from %s to %s" % [way["name"], c["a"], c["b"]]
			if going.dot(dn) < -2.0 and c["back"] <= 0.0 and float(c.get("since_back", 99.0)) > 1.5 and (p - fa).dot(dn) > 5.0:      # (driving backwards along it: not the coast after backing up to go round something, which is counted apart)
				w["against"] += 1
				w["against_what"] = "%s from %s to %s at %.1f m/s" % [way["name"], c["a"], c["b"], going.length()]
		if way["name"] == "ring":
			var along := (p - fa).dot(dn)
			var aside := (p - fa).dot(Vector2(-dn.y, dn.x))          # (to the right of the way it goes)
			if along > 25.0 and along < fa.distance_to(fb) - 25.0 and going.length() > 8.0 and c["dodge"] <= 0.0 and c["back"] <= 0.0:
				w["lane_samples"] += 1
				var err := absf(aside - city.ways.lane_offset(way, c["lane"]))
				if err > w["lane_err"]:
					w["lane_err"] = err
					w["lane_err_what"] = "lane %d, %.2f m right of the middle line" % [c["lane"], aside]
				w["nearest_middle"] = minf(w["nearest_middle"], aside)
				w["lanes"]["%s %d" % ["up" if _ring_up(c) else "down", c["lane"]]] = true
		var deck: bool = city.ways.is_deck(c["a"], c["b"])
		if deck:
			var low: float = v.global_position.y - city.ways.height_on(c["a"], c["b"], v.global_position.x, v.global_position.z)
			w["deck_steps"] += 1
			w["deck_cars"][key] = true
			w["deck_low"] = minf(w["deck_low"], low)
			w["deck_high"] = maxf(w["deck_high"], low)
			if low < -1.5:
				w["under"] += 1
				w["under_what"] = "%s %.1f m below the deck at %s" % [v.def_id, -low, v.global_position.round()]
		var was = _was.get(key)
		if was != null and was[1] != c["b"]:
			if city.ways.is_deck(was[0], was[1]) and not deck:
				w["deck_left"] += 1
			# Onto the ring from the on ramp, or off it onto the off ramp: which side of the median
			# barrier (up the places is the ramps' side: a turn the other way crosses it).
			var joined_ring: bool = was[0] == on[3] and was[1] == ring[10]
			var left_ring: bool = was[1] == ring[8] and at_ring.has(was[0]) and c["b"] == off[1]
			if joined_ring or left_ring:
				w["ramp_joins"] += 1
				if (joined_ring and c["b"] == ring[9]) or (left_ring and was[0] == ring[9]):
					w["across_median"] += 1
					w["across_what"] = " (the last: %s to %s to %s)" % [was[0], was[1], c["b"]]
			if c["a"] == ring[9] and at_ring.has(was[0]):
				w["under_passes"] += 1
				w["under_pass_high"] = maxf(w["under_pass_high"], v.global_position.y - city.height(v.global_position.x, v.global_position.z))
		_was[key] = [c["a"], c["b"]]


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("WAYTRAFFIC %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


## Is this ring car coming up to the ring's place n (on the stretch into it, or the one before)?
func _heading_for(c: Dictionary, n: int) -> bool:
	var a: int = at_ring[c["a"]]
	var b: int = at_ring[c["b"]]
	return (b == n and absi(a - b) == 1) or (b == n - 1 and a == n - 2) or (b == n + 1 and a == n + 2)


## Is a ring car going up its places (the order of its run)?
func _ring_up(c: Dictionary) -> bool:
	return (int(at_ring.get(c["b"], 0)) - int(at_ring.get(c["a"], 0)) + ring.size()) % ring.size() == 1


## How far a ring car is from the middle of its lane (0 near a place, where it is turning).
func _lane_error(c: Dictionary) -> float:
	var fa: Vector2 = city.corner_flat(c["a"])
	var fb: Vector2 = city.corner_flat(c["b"])
	var dn := (fb - fa).normalized()
	var p := Vector2(c["node"].global_position.x, c["node"].global_position.z)
	var along := (p - fa).dot(dn)
	if along < 25.0 or along > fa.distance_to(fb) - 25.0 or c["dodge"] > 0.0 or c["back"] > 0.0:
		return 0.0
	return absf((p - fa).dot(Vector2(-dn.y, dn.x)) - city.ways.lane_offset(ring_way, c["lane"]))


## Why a car has stood at a line so long: what is near the junction, as ambient.gd sees it.
func _why_held(j: Vector2i, c: Dictionary) -> void:
	var mid: Vector2 = city.corner_flat(j)
	var sizes: Vector2 = ambient._sizes(city, j, c["a"])
	var said_cars: Array = []
	for o: Dictionary in ambient.cars:
		if not is_instance_valid(o["node"]) or is_same(o, c):
			continue
		var away := Vector2(o["node"].global_position.x - mid.x, o["node"].global_position.z - mid.y).length()
		if away < 80.0:
			said_cars.append("%s>%s line '%s' %.0f m off at %.1f m/s, its own line '%s'" % [o["a"], o["b"], city.line_at(o["a"], o["b"]), away, o["node"].linear_velocity.length(), o["line"]])
	var crossing = ambient._crossing.get(j)
	print("WAYTRAFFIC why held at %s after %.0f s: free %s; queue %d, first is it: %s; let across: %s; sizes %s; near: %s" % [j, c["held"], ambient._junction_free(j, c["node"], get_tree().get_nodes_in_group("vehicles"), city, sizes),
		ambient._queues.get(j, []).size(), not ambient._queues.get(j, []).is_empty() and is_same(ambient._queues[j][0], c),
		("%s>%s at %s" % [crossing["a"], crossing["b"], crossing["node"].global_position.round()]) if crossing != null and is_instance_valid(crossing["node"]) else "nobody", sizes, said_cars])


## What keeps the junction from being free for the car standing first at its line, by the
## tests of ambient.gd's _junction_free: the car let across, cars moving in the box (coming
## or going), and cars coming in along a road with no line, by the stretch they come along.
func _what_blocks(j: Vector2i, c: Dictionary) -> String:
	var mid: Vector3 = city.corner_pos(j)
	var sizes: Vector2 = ambient._sizes(city, j, c["a"])
	var box_coming := 0
	var box_going := 0
	for o: Dictionary in ambient.cars:
		var n = o["node"]
		if is_same(o, c) or not is_instance_valid(n) or n.linear_velocity.length() <= 0.5:
			continue
		var to: Vector3 = (mid - n.global_position) * Vector3(1, 0, 1)
		if to.length() < sizes.y:
			if n.linear_velocity.dot(to) > 0.0:
				box_coming += 1
			else:
				box_going += 1
	var coming: Dictionary = {}
	for o: Dictionary in ambient.cars:
		var n = o["node"]
		if is_same(o, c) or not is_instance_valid(n) or o["b"] != j or city.line_at(o["a"], j) != "":
			continue
		var off: float = Vector2(n.global_position.x - mid.x, n.global_position.z - mid.z).length()
		if off < sizes.y + maxf(n.linear_velocity.length(), 3.6) * ambient.GAP:
			var key := "from %s%s" % [o["a"], " (where it is to go)" if o["a"] == c.get("next") else ""]
			coming[key] = int(coming.get(key, 0)) + 1
	return "held %.1f s, free %s; let across: %s; moving in the box (%.1f m): %d coming, %d going; coming in with no line: %s" % [
		c["held"], ambient._junction_free(j, c["node"], get_tree().get_nodes_in_group("vehicles"), city, sizes),
		_crosser(j, mid), sizes.y, box_coming, box_going, coming]


func _crosser(j: Vector2i, mid: Vector3) -> String:
	if not ambient._crossing.has(j):
		return "nobody"
	var o: Dictionary = ambient._crossing[j]
	if not is_instance_valid(o["node"]):
		return "a car no longer there"
	var n: Node3D = o["node"]
	return "%s>%s>%s, %.1f m from the middle at %.1f m/s, line '%s', in %s, backing %.1f, still %.1f, wait %.1f, driver %s" % [
		o["a"], o["b"], o.get("next"), Vector2(n.global_position.x - mid.x, n.global_position.z - mid.z).length(), n.linear_velocity.length(),
		o["line"], o.get("in"), o["back"], o.get("still", 0.0), o.get("wait", 0.0), n.get("driver_id")]


## When a car goes from a give-way line: how many seconds off the junction the nearest car
## with the right of way is (coming in along a road with no line), INF if none is coming.
func _gap_for(j: Vector2i, me_car: Dictionary) -> float:
	var mid: Vector2 = city.corner_flat(j)
	var best := INF
	for o: Dictionary in ambient.cars:
		if is_same(o, me_car) or not is_instance_valid(o["node"]) or o["b"] != j or city.line_at(o["a"], j) != "":
			continue
		var pace: float = maxf(o["node"].linear_velocity.length(), 0.5)
		var away := Vector2(o["node"].global_position.x - mid.x, o["node"].global_position.z - mid.y).length()
		best = minf(best, away / pace)
	return best


## How far a place is from the nearest lane of the ring (its middle, either way).
func _off_any_lane(p: Vector2) -> float:
	var best := INF
	for n in ring.size():
		var a: Vector2 = city.corner_flat(ring[n])
		var b: Vector2 = city.corner_flat(ring[(n + 1) % ring.size()])
		var d := b - a
		var t := clampf((p - a).dot(d) / d.length_squared(), 0.0, 1.0)
		var aside := absf((p - a - d * t).length())
		for lane in city.ways.lanes_each_way(ring_way):
			best = minf(best, absf(aside - city.ways.lane_offset(ring_way, lane)))
	return best


func _beside_ring(n: int, out: float) -> Vector3:
	var p: Vector2 = WaysTool.ring_place(n) * (1.0 + out / WaysTool.RING)
	return Vector3(p.x, 0.0, p.y)


func _put_me(at: Vector3) -> void:
	me.global_position = Vector3(at.x, city.height(at.x, at.z) + 1.0, at.z)
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


var _moved_at := -1.0

## Keep the player beside a car (to its right, off the road), so that the traffic round it
## lives on and the ground ahead of it is built.
func _follow(car: Node3D) -> void:
	if clock - _moved_at < 0.5:
		return
	_moved_at = clock
	var right: Vector3 = (-car.global_basis.x * Vector3(1, 0, 1)).normalized()     # (a vehicle's front is +Z, so its right is -X)
	_put_me(car.global_position + right * SIDE)


## Wait until nothing is waiting to be built or brought to life (or `most` seconds have gone).
func _settled(most: float) -> void:
	var t := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - t < most * 1000.0:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout
