extends Node
## Check: a bus runs one street from end to end (item 798; mods/base/scripts/buses.gd, a "placed" line).
##     host:  -- --host --bus-street [--bus-street-guest] [--bus-street-rounds=N]   (no window needed; about 14 minutes)
##     guest: -- --join=127.0.0.1 --bus-street=guest
## It runs on a place of its own, made here and in no file: the ways tool's land with its town and ways
## taken away and, in their place, a test street 400 m long from (-250, -50) to (150, -50), with a block of
## side streets at each end the bus goes round to turn ([[-1, 0], [-1, 1], [-2, 1], [-2, 0]] and
## [[2, 0], [2, 1], [1, 1], [1, 0]] in junctions), a railroad crossing on it at x = 20, and the line
## base:street_line placed by the map's own "bus_lines" with eight stops, as a map of the PC's will.
## The crossing has no timer: this check is the train, and shuts it as the bus first comes up to it.
## It asks:
##   route    the line is built with the map's eight stops in the map's order;
##   hours    at 03:00, outside the line's hours, no bus is sent out (15 s); at 13:00 one is;
##   rounds   the bus serves its stops ROUNDS times round, each stop in turn, opening its doors within
##            8 m of each (the place is the kerb, 7 m from the middle of the street), and misses none;
##   train    it is held at the shut crossing once (stood still within 30 m of the track, gates down),
##            and goes on when the crossing opens;
##   people   people got on and got off at its stops;
##   guest    a guest sees the same: the line's eight stops on its map, the bus's doors open at all
##            eight, the bus standing at the shut crossing (its own line, "BUS_STREET guest: PASS").
## Ends "BUS_STREET: PASS" or "BUS_STREET: FAIL" and quits with 0 or 1. --bus-break=order (the map's
## stops served nearest first) must FAIL "route"; --bus-break=hours (hours not kept) must FAIL "hours".

const WaysTool := preload("res://tools/ways.gd")

const OWN_NAME := "Bus street (the bus street check's own map)"
const LINE_ID := "test_street"
const XING := "street_rail"
const XING_AT := Vector2(20.0, -50.0)
## The stops, in the order the bus serves them: east along the street on its south kerb, round the
## east block, west on the north kerb, round the west block. Each 7 m right of the street's middle.
const STOPS := [[-200.0, -43.0], [-100.0, -43.0], [100.0, -43.0], [143.0, 0.0], [100.0, 43.0], [-100.0, -57.0], [-200.0, 43.0], [-243.0, 0.0]]

var main: Node
var city: Node
var xs: Node
var service: Node
var failures := 0
var rounds_wanted := 3


static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = WaysTool.made_map(base)
	m["name"] = OWN_NAME
	m.erase("grid")
	m["ways"] = []
	m["roads"] = [[[-2, 0], [2, 0]], [[2, 0], [2, 1], [1, 1], [1, 0]], [[-1, 0], [-1, 1], [-2, 1], [-2, 0]]]
	m["spawn"] = [0, 1, 0]
	m["crossings"] = [{"id": XING, "at": [XING_AT.x, XING_AT.y], "track": 90.0, "width": 10.0, "kind": "base:gated"}]
	m["bus_lines"] = [{"id": LINE_ID, "line": "base:street_line", "stops": STOPS}]
	return m


func _check(ok: bool, label: String) -> void:
	print("BUS_STREET ", "ok " if ok else "FAIL ", label)
	if not ok:
		failures += 1


func _route() -> Dictionary:
	for r in service.routes:
		if str(r["id"]) == LINE_ID:
			return r
	return {}


func _bus_of(r: Dictionary) -> Dictionary:
	for c in service.buses:
		if is_same(c["route"], r) and is_instance_valid(c["node"]):
			return c
	return {}


func _hold_over(v: Node3D, side: float) -> void:
	var me: Node = main.local_player()
	if me == null or v == null:
		return
	me.global_position = v.global_position + Vector3(side, 9.0, 0.0)
	if me is CharacterBody3D:
		me.velocity = Vector3.ZERO


func run(m: Node, mode: String = "") -> void:
	main = m
	name = "BusStreetTest"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bus-street-rounds="):
			rounds_wanted = int(a.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	xs = Hooks.get_node("base_crossings")
	service = Hooks.get_node("base_buses")
	if mode == "guest":
		await _guest_half()
		return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 12)
	Rules.set_value("base:buses", 1)
	Rules.set_value("base:time_of_day", 3.0)
	var me: Node = main.local_player()
	var t := 0.0
	while t < 60.0 and (_route().is_empty() or not xs.list.has(XING)):
		me.global_position = Vector3(0.0, city.height(0.0, 0.0) + 1.5, 0.0)
		await _wait(0.5)
		t += 0.5
	var r := _route()
	# route: eight stops, in the map's order.
	var order_ok := not r.is_empty() and (r["stops"] as Array).size() == STOPS.size()
	if order_ok:
		for i in STOPS.size():
			var at: Vector3 = r["stops"][i]["at"]
			if Vector2(at.x, at.z).distance_to(Vector2(STOPS[i][0], STOPS[i][1])) > 1.0:
				order_ok = false
	_check(order_ok, "route: the line built with the map's %d stops in its order (%s; a loop of %d junctions, %.0f m)" % [STOPS.size(), "none" if r.is_empty() else str((r["stops"] as Array).map(func(s): return [roundi(s["at"].x), roundi(s["at"].z)])), 0 if r.is_empty() else (r["path"] as Array).size(), 0.0 if r.is_empty() else float(r["length"])])
	_check(xs.list.has(XING), "crossing: the map's crossing is built")
	if not order_ok or not xs.list.has(XING):
		_end()
		return
	# A guest, when one is to come: wait for it, so it sees the whole run.
	if OS.get_cmdline_user_args().has("--bus-street-guest"):
		t = 0.0
		while t < 90.0 and multiplayer.get_peers().is_empty():
			await _wait(0.5)
			t += 0.5
		_check(not multiplayer.get_peers().is_empty(), "guest: a guest joined (%.0f s waited)" % t)
		await _wait(8.0)
	# hours: none sent at 03:00.
	t = 0.0
	var sent_at_night := false
	while t < 15.0:
		me.global_position = Vector3(0.0, city.height(0.0, 0.0) + 1.5, 0.0)
		await _wait(0.5)
		t += 0.5
		if not _bus_of(r).is_empty():
			sent_at_night = true
	_check(not sent_at_night, "hours: no bus sent out at 03:00, outside the line's hours %s" % str(r["def"].get("hours")))
	if sent_at_night:
		_end()
		return
	Rules.set_value("base:time_of_day", 13.0)
	t = 0.0
	var c := {}
	while t < 60.0 and c.is_empty():
		me.global_position = Vector3(0.0, city.height(0.0, 0.0) + 1.5, 0.0)
		await _wait(0.5)
		t += 0.5
		c = _bus_of(r)
	_check(not c.is_empty(), "hours: a bus sent out at 13:00 (%.0f s)" % t)
	if c.is_empty():
		_end()
		return
	var v: Node3D = c["node"]
	print("BUS_STREET the bus %s is out at %s, its next stop %d" % [v.name, v.global_position.round(), int(c["stop_i"]) + 1])
	# Follow it round.
	var st0: Dictionary = service.stats.duplicate()
	var opened: Array = []       # [stop index, metres from the stop's place]
	var was_open := false
	var shut_done := false
	var shut_at := -1.0
	var held := false
	var held_secs := 0.0
	var went_on := false
	var last_d := INF
	var want_opens := rounds_wanted * STOPS.size()
	t = 0.0
	var limit := 400.0 * rounds_wanted + 120.0
	while t < limit and opened.size() < want_opens + 1:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		if not is_instance_valid(v) or not service.buses.has(c):
			_check(false, "rounds: the bus was taken away or lost after %.0f s, %d stops served" % [t, opened.size()])
			_end()
			return
		_hold_over(v, 0.0)
		if bool(c["open"]) and not was_open:
			var i := int(c["stop_i"])
			var at: Vector3 = r["stops"][i]["at"]
			var d := Vector2(v.global_position.x - at.x, v.global_position.z - at.z).length()
			opened.append([i, d])
			print("BUS_STREET doors open at stop %d (%.1f m from its place), %.0f s, %d served" % [i + 1, d, t, opened.size()])
		was_open = bool(c["open"])
		# The train: the crossing shut as the bus first comes up to it along the street.
		var dx := Vector2(v.global_position.x, v.global_position.z).distance_to(XING_AT)
		if not shut_done and dx < 95.0 and dx > 55.0 and dx < last_d - 0.01 and absf(v.global_position.z - XING_AT.y) < 12.0:
			shut_done = true
			shut_at = t
			xs.shut(XING)
			print("BUS_STREET the train: the crossing shut, the bus %.0f m from it at %.1f m/s" % [dx, v.linear_velocity.length()])
		last_d = dx
		if shut_done and shut_at >= 0.0:
			if xs.closed(XING) and dx < 30.0 and v.linear_velocity.length() < 0.3:
				held_secs += dt
				held = true
			if t - shut_at > 22.0:
				xs.open(XING)
				shut_at = -1.0
				print("BUS_STREET the train has gone: the crossing opens (the bus held %.1f s)" % held_secs)
		if held and shut_at < 0.0 and not went_on and dx > 25.0:
			went_on = true
	# rounds: each stop in turn, near its place.
	var in_turn := opened.size() >= want_opens
	var far := 0.0
	for k in opened.size():
		far = maxf(far, float(opened[k][1]))
		if k > 0 and int(opened[k][0]) != (int(opened[k - 1][0]) + 1) % STOPS.size():
			in_turn = false
	var each: Dictionary = {}
	for k in mini(opened.size(), want_opens):
		each[int(opened[k][0])] = int(each.get(int(opened[k][0]), 0)) + 1
	var all_rounds := each.size() == STOPS.size() and each.values().all(func(n): return n >= rounds_wanted)
	var missed: int = int(service.stats["missed"]) - int(st0["missed"])
	_check(in_turn and all_rounds and far <= 8.0 and missed == 0, "rounds: %d stops served in %.0f s (wanted %d: %d rounds of %d), each in turn %s, each stop %s times, the farthest %.1f m from its place, %d missed" % [opened.size(), t, want_opens, rounds_wanted, STOPS.size(), in_turn, str(each), far, missed])
	_check(held and held_secs > 3.0 and went_on, "train: held at the shut crossing %.1f s, and went on when it opened (%s)" % [held_secs, went_on])
	var on: int = int(service.stats["boarded"]) - int(st0["boarded"])
	var off: int = int(service.stats["left"]) - int(st0["left"])
	_check(on > 0 and off > 0, "people: %d got on and %d got off (%d put waiting)" % [on, off, int(service.stats["waiting_put"]) - int(st0["waiting_put"])])
	_end()


func _wait(secs: float) -> void:
	var t := 0.0
	while t < secs:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	print("BUS_STREET: %s (%d failed)" % ["PASS" if failures == 0 else "FAIL", failures])
	await _wait(2.0)
	main.quit_quietly(0 if failures == 0 else 1)


## The guest: the line on its map, the bus's doors seen open at all eight stops, the bus seen standing
## at the shut crossing.
func _guest_half() -> void:
	var bad: Array = []
	var routes: Array = service.map_routes(city)
	var mine: Dictionary = {}
	for x in routes:
		if str(x["id"]) == LINE_ID:
			mine = x
	var same := not mine.is_empty() and (mine["stops"] as Array).size() == STOPS.size()
	if same:
		for i in STOPS.size():
			if Vector2(float(mine["stops"][i]["x"]), float(mine["stops"][i]["z"])).distance_to(Vector2(STOPS[i][0], STOPS[i][1])) > 1.0:
				same = false
	if not same:
		bad.append("the line's stops on its map are not the map's eight (%s)" % str(mine.get("stops", "none")))
	var bus: Node3D = null
	var seen: Dictionary = {}
	var held := false
	var was_open := false
	var last_at := Vector3.ZERO
	var t := 0.0
	while t < 900.0 and (seen.size() < STOPS.size() or not held):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if bus == null or not is_instance_valid(bus):
			bus = null
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v.get("def_id") == "base:bus":
					bus = v
					print("BUS_STREET guest sees %s at %s" % [v.name, v.global_position.round()])
					break
			if bus == null:
				var me: Node = main.local_player()
				me.global_position = Vector3(0.0, city.height(0.0, 0.0) + 1.5, 0.0)
				if me is CharacterBody3D:
					me.velocity = Vector3.ZERO
			continue
		_hold_over(bus, 3.0)
		if bus.doors_open and not was_open:
			for i in STOPS.size():
				if Vector2(bus.global_position.x - STOPS[i][0], bus.global_position.z - STOPS[i][1]).length() < 9.0:
					seen[i] = true
					print("BUS_STREET guest: doors open at stop %d, %.0f s" % [i + 1, t])
		was_open = bus.doors_open
		var dx := Vector2(bus.global_position.x, bus.global_position.z).distance_to(XING_AT)
		var moved := bus.global_position.distance_to(last_at) / maxf(get_physics_process_delta_time(), 0.001)      # (its speed as seen here: a guest's copy may carry no velocity)
		last_at = bus.global_position
		if xs.list.has(XING) and xs.closed(XING) and dx < 30.0 and moved < 0.3 and not held:
			held = true
			print("BUS_STREET guest: the bus stands at the shut crossing, %.0f m from it" % dx)
	if seen.size() < STOPS.size():
		bad.append("the doors seen open at %d of the %d stops (%s)" % [seen.size(), STOPS.size(), str(seen.keys())])
	if not held:
		bad.append("the bus never seen standing at the shut crossing")
	print("BUS_STREET guest: %s %s" % ["PASS" if bad.is_empty() else "FAIL", "; ".join(bad) if not bad.is_empty() else "eight stops on its map, the doors open at all eight, the bus held at the crossing"])
	await _wait(1.5)
	main.quit_quietly(0 if bad.is_empty() else 1)
