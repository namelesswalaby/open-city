extends Node
## Check: a ramp's named join (item 707; core/ways.gd, "A ramp's named join"). A ramp built to
## the rules leaves and joins a motorway at its outer lane's edge, metres off its middle line,
## where no place of the motorway lies, so it can never share one. Its end names the place it
## joins instead, and traffic is linked there and nowhere else.
##     -- --host --rampjoin        (needs no window; about two minutes)
## It runs on a map of its own, made here and not in any file: the ways tool's land and town
## (tools/ways.gd) with a straight motorway east to west 1,500 m south of the middle, an exit
## leaving its eastbound carriageway at the outer lane's edge 14.25 m off its middle line,
## named to its place 10, a country road, and an entrance coming back along the same edge,
## named to its place 20. It asks:
##   joins    the map's ways read without a fault, and both joins linked, one way, the ramp's way round;
##   drawn    nothing is drawn for a join: the motorway's two places stay plain places of two arms,
##            with no junction made there, and no stretch of road lies along a join;
##   lane     at the motorway's end of each join, join_lane() is the motorway's outer lane (lane 0),
##            measured square to the join (it was the innermost, 6.8 m off, until 2026-12-20);
##   route    the way by road (city.route, the path search) from the motorway onto the exit, and from
##            the entrance back onto the motorway, through the two joins;
##   off, on  a sedan on self-drive (N) with a pin takes them: from the eastbound carriageway off at
##            the exit to the country road, and from the country road on at the entrance, east along
##            the motorway; each reaches its pin whole, never standing still more than 8 s.
## Ends "RAMPJOIN: PASS" or "RAMPJOIN: FAIL". --rampjoin-break=nojoin makes the same map with
## no joins (the ramps' ends lie where they lie, joined to nothing), and every verdict but
## "drawn" must FAIL.

const Ways := preload("res://core/ways.gd")
const WaysTool := preload("res://tools/ways.gd")

const OWN_NAME := "Ramp join (the ramp join check's own map)"
const MOTOR_Z := 1500.0      # the motorway's middle line, east to west
const EDGE_OFF := 14.25      # a ramp's middle line this far off it: the outer lane's edge (12.5 m) and half a lane
const OFF_PLACE := 10        # the exit is named to this place of the motorway (x -500)...
const ON_PLACE := 20         # ...and the entrance to this one (x 500)
const AMB_OFF := 2.2         # metres an ambient car may be from a join's lane middle at worst
const AMB_MEAN := 1.0        # ...and on average over the join (item 730: its lane taken at its aim, about 0.2; the old aim, --rampjoin-break=ambient-aim, 1.7 m out all along)
const STILL_MOST := 8.0      # seconds a trip may stand still, as tools/east_end.gd

var main: Node
var city: Node
var failures := 0


## The map this check runs on: the ways tool's (its land and town), with these ways in place of its own.
static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = WaysTool.made_map(base)
	m["name"] = OWN_NAME
	var motorway: Array = []
	for n in 31:
		motorway.append([-1500.0 + n * 100.0, MOTOR_Z])
	var y := MOTOR_Z + EDGE_OFF
	var off := [[-440.0, y], [-360.0, y + 1.75], [-285.0, MOTOR_Z + 30.0], [-215.0, MOTOR_Z + 55.0], [-155.0, MOTOR_Z + 95.0], [-110.0, MOTOR_Z + 145.0]]
	var link := [[-110.0, MOTOR_Z + 145.0], [-55.0, MOTOR_Z + 190.0], [0.0, MOTOR_Z + 205.0], [55.0, MOTOR_Z + 190.0], [110.0, MOTOR_Z + 145.0]]
	var on := [[110.0, MOTOR_Z + 145.0], [155.0, MOTOR_Z + 95.0], [215.0, MOTOR_Z + 55.0], [285.0, MOTOR_Z + 30.0], [360.0, y + 1.75], [440.0, y]]
	var ramp_off := {"name": "ramp_off", "kind": "ramp", "run": off, "lanes": 1, "one_way": true, "speed": 16}
	var ramp_on := {"name": "ramp_on", "kind": "ramp", "run": on, "lanes": 1, "one_way": true, "speed": 16}
	if not "--rampjoin-break=nojoin" in OS.get_cmdline_user_args():
		ramp_off["joins"] = [{"end": "first", "way": "motorway", "place": OFF_PLACE, "side": "right"}]
		ramp_on["joins"] = [{"end": "last", "way": "motorway", "place": ON_PLACE, "side": "right"}]
	m["ways"] = [
		{"name": "motorway", "kind": "motorway", "run": motorway, "lanes": 6, "median": 4.0, "speed": 31, "rank": 3},
		ramp_off,
		{"name": "link", "kind": "country", "run": link, "lanes": 2, "speed": 14},
		ramp_on,
	]
	return m


func _check(ok: bool, label: String) -> void:
	print("RAMPJOIN ", "ok " if ok else "FAIL ", label)
	if not ok:
		failures += 1


func _way(name: String) -> Dictionary:
	for w: Dictionary in city.ways.list:
		if w["name"] == name:
			return w
	return {}


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	if str(main.map.get("name", "")) != OWN_NAME:
		_check(false, "the check's own map is loaded (it is %s)" % main.map.get("name", ""))
		_end()
		return
	var ways: RefCounted = city.ways
	var mk: Array = _way("motorway")["keys"]
	var off_keys: Array = _way("ramp_off")["keys"]
	var on_keys: Array = _way("ramp_on")["keys"]
	var off_from: Vector2i = mk[OFF_PLACE]
	var on_to: Vector2i = mk[ON_PLACE]

	# joins: read, and linked one way, the ramp's way round.
	var off_linked: bool = city.roads.get(off_from, []).has(off_keys[0]) and not city.roads.get(off_keys[0], []).has(off_from)
	var on_linked: bool = city.roads.get(on_keys[-1], []).has(on_to) and not city.roads.get(on_to, []).has(on_keys[-1])
	_check(ways.faults.is_empty() and ways.joins.size() == 2 and off_linked and on_linked,
		"joins: %d named joins; motorway place %d to the exit's first place %s; the entrance's last place to motorway place %d %s; faults: %s" % [
			ways.joins.size(), OFF_PLACE, "linked, one way" if off_linked else "NOT linked", ON_PLACE, "linked, one way" if on_linked else "NOT linked", ways.faults])

	# drawn: no junction, no arm, no stretch for a join.
	var recs: Dictionary = ways.junction_records().records
	var joined_segs := 0
	for s: Array in city.road_segments():
		if ways.is_join(s[0], s[1]):
			joined_segs += 1
	_check(not recs.has(off_from) and not recs.has(on_to) and city.arms(off_from).size() == 2 and city.arms(on_to).size() == 2
			and city.arms(off_keys[0]).size() == 1 and joined_segs == 0,
		"drawn: motorway places %d and %d have %d and %d arms, %s; the ramps' joined ends have %d and %d; %d stretches of road along a join" % [
			OFF_PLACE, ON_PLACE, city.arms(off_from).size(), city.arms(on_to).size(),
			"no junction made at either" if not recs.has(off_from) and not recs.has(on_to) else "a junction made", city.arms(off_keys[0]).size(), city.arms(on_keys[-1]).size(), joined_segs])

	# lane: across a join a car starts (an exit) or ends (an entrance) in the motorway's OUTER lane,
	# lane 0 by core/ways.gd lane_offset(), its middle measured square to the join (2026-12-20: the
	# helper took the innermost lane, 6.8 m off, and every other verdict here still passed; Codex,
	# staging/chatgpt/ramp_lane_713.md).
	var mdef: Dictionary = _way("motorway")
	var outer: float = Ways.lane_offset(mdef, 0)
	var lanes := []
	for pair in [[off_from, off_keys[0], 0.0, OFF_PLACE], [on_keys[-1], on_to, 1.0, ON_PLACE]]:
		var d: Vector2 = (ways.flat(pair[1]) - ways.flat(pair[0])).normalized()
		var md: Vector2 = (ways.flat(mk[pair[3] + 1]) - ways.flat(mk[pair[3] - 1])).normalized()
		var want: float = outer * absf(md.dot(d))
		var got: float = ways.join_lane(pair[0], pair[1], pair[2])
		lanes.append([got, want])
	_check(absf(absf(lanes[0][0]) - lanes[0][1]) < 0.1 and absf(absf(lanes[1][0]) - lanes[1][1]) < 0.1,
		"lane: at the motorway's end of each join the car is in its outer lane (%.2f m off its middle line, %.3f m square to the join): the exit's %.3f m, the entrance's %.3f m" % [
			outer, lanes[0][1], lanes[0][0], lanes[1][0]])

	# route: the path search through the joins.
	var west := Vector3(-800.0, 0.0, MOTOR_Z + 5.0)
	var east := Vector3(900.0, 0.0, MOTOR_Z + 5.0)
	var country := Vector3(0.0, 0.0, MOTOR_Z + 205.0)
	var j_off: Array = []
	var j_on: Array = []
	var p_off: PackedVector3Array = city.route(west, country, false, j_off)
	var p_on: PackedVector3Array = city.route(country, east, false, j_on)
	var via_off := _follows(j_off, off_from, off_keys[0])
	var via_on := _follows(j_on, on_keys[-1], on_to)
	_check(not p_off.is_empty() and via_off and not p_on.is_empty() and via_on,
		"route: from the motorway (-800, %.0f) to the country road %s, %s; from the country road to the motorway (900, %.0f) %s, %s" % [
			MOTOR_Z, "%d points" % p_off.size() if not p_off.is_empty() else "no way", "through the exit's join" if via_off else "NOT through the exit's join",
			MOTOR_Z, "%d points" % p_on.size() if not p_on.is_empty() else "no way", "through the entrance's join" if via_on else "NOT through the entrance's join"])

	# off, on: driven by a sedan on self-drive.
	var me: Node = main.local_player()
	await _trip(me, "off: from the eastbound carriageway off at the exit, to the country road", "motorway", 7, 1, country, "ramp_off")
	await _trip(me, "on: from the country road on at the entrance, east along the motorway", "link", 2, 1, east, "ramp_on")      # (from past the first trip's car, left at its pin)
	await _ambient_trips(me, ways, mk, off_keys, on_keys, [j_off, j_on])
	_end()


## ambient: ambient traffic (mods/base/scripts/ambient.gd, item 713) sent along the motorway takes the
## exit and the entrance: on each join it keeps within AMB_OFF m of join_lane() (never the streets'
## 3.5 m, which would aim at the motorway's middle line or its rail) and comes off the join onto the
## next road. --rampjoin-break=ambient-lane gives it the old lane on a join, and this must FAIL;
## --rampjoin-break=ambient-aim takes a join's lane at the car, not at the point it aims for (item 730:
## 1.7 m out, against 0.3 to 0.5 m), and this must FAIL too.
func _ambient_trips(me: Node, ways: RefCounted, mk: Array, off_keys: Array, on_keys: Array, routes: Array) -> void:
	var ambient: Node = Hooks.get_node("base_ambient")
	if "--rampjoin-break=ambient-lane" in OS.get_cmdline_user_args():
		ambient.join_lanes = false
	if "--rampjoin-break=ambient-aim" in OS.get_cmdline_user_args():
		ambient.join_aim = false
	if me.vehicle != null:
		me._use()
		await get_tree().create_timer(0.8).timeout
	var trips := [["exit", "motorway", 7, routes[0]], ["entrance", "link", 2, routes[1]]]
	for trip in trips:
		var w := _way(trip[1])
		var keys: Array = w["keys"]
		var at: int = trip[2]
		var from: Vector2i = keys[at]
		var into: Vector2i = keys[at + 1]
		var route: Array = trip[3]
		var flat: Vector3 = (city.corner_pos(into) - city.corner_pos(from)) * Vector3(1, 0, 1)
		var spot: Vector3 = city.corner_pos(from) * Vector3(1, 0, 1) + flat * 0.3 + ambient._right(flat.normalized()) * ambient._lane_off(city, from, into, 0)
		me.global_position = Vector3(spot.x, city.height(spot.x, spot.z) + 25.0, spot.z)
		city.refresh(true)
		var held := Vector3(spot.x, city.height(spot.x, spot.z) + 25.0, spot.z)
		for frame in 2400:
			me.global_position = held         # (held up there: it fell and died while the ground was being built)
			if city.ground_ready(spot):
				break
			await get_tree().physics_frame
		for frame in 80:
			me.global_position = held
			await get_tree().physics_frame
		var y: float = city.road_height(from, into, spot.x, spot.z) + 0.5
		var node: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(-flat.normalized(), Vector3.UP), Vector3(spot.x, y, spot.z)), "color": "#c04030", "transient": true})
		if node == null:
			_check(false, "ambient %s: a car could be put down" % trip[0])
			continue
		node.autopilot = true
		node.linear_velocity = flat.normalized() * ambient.CAR_STARTS_AT
		var car := {"node": node, "a": from, "b": into, "next": route[route.find(into) + 1] if route.has(into) else into, "from": spot, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
		car.merge(ambient._new_driver(node))
		ambient.cars.insert(0, car)
		Rules.set_value("base:traffic", 4)
		var joined := false
		var looks := 0
		var err_sum := 0.0
		var worst := 0.0
		var worst_at := ""
		var lost := ""
		var done := false
		var on_join := 0.0         # (item 730: what a long stay on the join was: seconds on it, standing, going round, the traffic's go-rounds)
		var stood := 0.0
		var aside_t := 0.0
		var rounds0 := 0
		var t := 0.0
		while t < 120.0:
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
			if not is_instance_valid(car["node"]) or not ambient.cars.has(car):
				var why: String = "freed" if not is_instance_valid(car["node"]) else ("wrecked" if car["node"].wrecked else "let go")
				var last_gone: Array = ambient.gone_log[-1] if not ambient.gone_log.is_empty() else []
				lost = ", taken out of the traffic %.0f s after (%s; the traffic's last car taken off: %s)" % [t, why, last_gone]
				break
			var v: Node3D = car["node"]
			var n := route.find(car["b"])
			if n >= 1 and n + 1 < route.size() and car["a"] == route[n - 1]:
				car["next"] = route[n + 1]
			me.global_position = Vector3(v.global_position.x, v.global_position.y + 25.0, v.global_position.z)
			if ways.is_join(car["a"], car["b"]):
				if not joined:
					rounds0 = int(ambient.stats["went_round"])
				joined = true
				on_join += get_physics_process_delta_time()
				if v.linear_velocity.length() < 0.5:
					stood += get_physics_process_delta_time()
				if car["dodge"] > 0.0 or car["back"] > 0.0 or car.get("round") != null:
					aside_t += get_physics_process_delta_time()
				var fa: Vector2 = city.corner_flat(car["a"])
				var fb: Vector2 = city.corner_flat(car["b"])
				var dn := (fb - fa).normalized()
				var p := Vector2(v.global_position.x, v.global_position.z)
				var along := (p - fa).dot(dn)
				var span := fa.distance_to(fb)
				if along > 2.0 and along < span - 2.0:
					var err := absf((p - fa).dot(Vector2(-dn.y, dn.x)) - ways.join_lane(car["a"], car["b"], along / span))
					looks += 1
					err_sum += err
					if err > worst:
						worst = err
						worst_at = " at (%.0f, %.0f), %.0f m along, %.1f m/s, dodging %s" % [p.x, p.y, along, v.linear_velocity.length(), car["dodge"] > 0.0 or car["back"] > 0.0]
			elif joined:
				done = true         # off the join, onto the next road
				break
		_check(done and lost == "" and looks > 3 and worst < AMB_OFF and err_sum / maxf(looks, 1) < AMB_MEAN,
			"ambient %s: a car sent along the %s %s the join, %d lane looks, %.2f m from the join's lane on average, at most %.2f m%s%s; %.1f s on the join, %.1f s of it standing, %.1f s going round something, the traffic's go-rounds meanwhile %d" % [
				trip[0], trip[1], "took" if joined else "did NOT take", looks, err_sum / maxf(looks, 1), worst, worst_at, lost, on_join, stood, aside_t, int(ambient.stats["went_round"]) - rounds0 if joined else 0])
		if is_instance_valid(car["node"]):
			ambient.cars.erase(car)
			car["node"].queue_free()
		Rules.set_value("base:traffic", 0)


## Does a path of junctions step from a to b?
func _follows(path: Array, a: Vector2i, b: Vector2i) -> bool:
	for i in path.size() - 1:
		if path[i] == a and path[i + 1] == b:
			return true
	return false


func _end() -> void:
	print("RAMPJOIN: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 2)


## A sedan on `way_name` at its stretch from place `at`, heading along its places (dir 1), in its
## right-hand lane; N with a pin at `pin`; up to 150 s to reach it. It must pass along `by`.
## (As tools/east_end.gd's trips.)
func _trip(me: Node, label: String, way_name: String, at: int, dir: int, pin: Vector3, by: String) -> void:
	var w := _way(way_name)
	var keys: Array = w["keys"]
	var a: Vector3 = city.corner_pos(keys[at] if dir > 0 else keys[at + 1])
	var b: Vector3 = city.corner_pos(keys[at + 1] if dir > 0 else keys[at])
	var along := ((b - a) * Vector3(1, 0, 1)).normalized()
	var side := along.cross(Vector3.UP)
	var spawn := a.lerp(b, 0.4) + side * float(city.ways.lane_offset(w, 0))
	if me.vehicle != null:          # out of the last trip's car, which is left where it stopped
		me._use()
		await get_tree().create_timer(0.8).timeout
	me.global_position = spawn + side * 3.0 + Vector3(0, 2, 0)
	city.refresh(true)
	for frame in 2400:
		if city.ground_ready(spawn):
			break
		await get_tree().physics_frame
	await get_tree().create_timer(1.3).timeout
	spawn.y = city.road_height(keys[at], keys[at + 1], spawn.x, spawn.z) + 0.9
	var xf := Transform3D(Basis(Vector3.UP, atan2(along.x, along.z)), spawn)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": xf, "transient": true})
	await get_tree().create_timer(0.75).timeout
	me.global_position = car.global_position + side * 2.3
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.5).timeout
	if me.vehicle != car:
		_check(false, "%s: driver in seat" % label)
		return
	if me.cam == null:
		me.make_view()
	main.map_view.set_waypoint(pin)
	var n := InputEventKey.new()
	n.keycode = KEY_N
	n.physical_keycode = KEY_N
	n.pressed = true
	me._unhandled_input(n)
	if me.self_drive == null:
		_check(false, "%s: N engages self-drive with the pin (%s)" % [label, "no road route to it" if city.route(car.global_position, pin).is_empty() else "it did not"])
		return
	var drive = me.self_drive
	var still := 0.0
	var worst_still := 0.0
	var through := {}
	var t := 0.0
	var stop_at := ""
	while t < 150.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		if me.self_drive == null:
			break
		through[str(drive.way_name) if str(drive.way_name) != "" else "a join"] = true
		if car.linear_velocity.length() < 0.5:
			still += dt
			if still > worst_still:
				worst_still = still
				stop_at = "(%.0f, %.0f) on %s, %s" % [car.global_position.x, car.global_position.z, drive.way_name, drive.state]
		else:
			still = 0.0
	var gap := Vector2(car.global_position.x, car.global_position.z).distance_to(Vector2(pin.x, pin.z))
	var ended: String = drive.ended if drive != null else ""
	_check(ended == "Waypoint reached" and gap < 25.0 and worst_still <= STILL_MOST and car.health >= 300 and through.has(by),
		"%s: %s, %.0f m from the pin in %.0f s, longest stop %.1f s%s, health %.0f, by %s" % [label, ended if ended != "" else "not ended", gap, t, worst_still,
			" at " + stop_at if stop_at != "" else "", car.health, ", ".join(through.keys())])
