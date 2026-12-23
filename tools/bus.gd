extends Node
## Check: the bus service (queue item 175; mods/base/scripts/buses.gd). Both halves:
##     host:  -- --host --bus --port=N            (no window; one to three minutes)
##     guest: -- --join=127.0.0.1 --bus --port=N  (started a few seconds after the host)
##     ... --buses-off on the host: the service does not run, and this check must FAIL
##     ... --bus-stops=3   how many stops to follow it through (3)
## The host sends a bus out on the first route two streets before one of its stops, with the
## ordinary traffic on, and holds its own player 30 m above the bus as it goes. It follows the bus
## through the stops and counts: the doors that opened, how far the front door stood from the
## shelter each time, the people who got on and off, and everything the bus touched that is not
## the ground (a car, a person, a post, a wall). PASS when the bus stopped with its doors open at
## each stop (the front door within 5 m of the shelter), at least one person got on and one got
## off, and it touched nothing. Ends with BUS: PASS or BUS: FAIL.
## Item 257 added: nobody on foot within 12 m of the bus over ALOFT m in the air (--bus-break=air: FAIL).
## Item 256 added: nobody knocked down within 12 m of the bus with no other car by them (a fall, or
## the bus), the bus never standing over 45 s with its doors shut (stuck: it prints why), and its
## time from the way along the route (4 m/s and 25 s a stop), not 70 s a stop.
##     ... --bus-break=air on the host: people waiting put 9 m up and round the bus at its stop: FAIL
##     ... --bus-near   prints everyone on foot within 12 m of the bus twice a second while its doors are open
## Item 449 added: --bus-side=N puts N people, one at a time, on a crossing at the moving bus's side (by
## its front, 0.9 m off its flank, x below zero in its space, as the sweep's reds had them), walking across
## its way; touching it fails, as anyone does (the sweep's `busside`). `--bus-break=side` lets them walk
## along a moving vehicle's flank as round a parked one (core/npc.gd, the rule before item 449): FAIL.
## The guest holds its player over the bus too, and counts what it sees: the doors opening (the
## shared doors_open), the people aboard drawn inside the bus (each within its "inside", however
## it moves), and the bus moving. Ends with BUSGUEST: PASS or FAIL: the doors seen open at as
## many stops as the host's, and riders seen inside it.
## Both halves also check the bus's look (item 182, art/bus.py): drawn as its model, the model's
## doors hidden while open and shown while shut, the destination boards reading the route's name
## (`--bus-look-break` on the host must FAIL). `--bus-shots` (host, with a window) takes the
## pictures of it by day, at night and in the rain instead (.test/bus_look/, BUSSHOTS: PASS).

var main: Node
var city: Node
var clock := 0.0
var _boarded_seen := 0
var _last_on: Array = [-INF, "nobody"]    # [clock, name]: who got on last, and when (item 260: the knock beside the door came the step after a boarding)
var bus: Node3D
var _hold_over: Node3D
var _hold_at := Vector3.INF      # (held here every step until the bus is out: the player must not fall while the world loads)
var touches: Array = []
var knocks: Array = []           # people knocked down within 12 m of the bus with no other car by them (item 256)
var aloft: Array = []            # people on foot within 12 m of the bus held up in the air (item 257: --bus-break=air put them 9 m up and nobody fell)
var _aloft_seen: Dictionary = {}
const ALOFT := 2.5               # metres from a person's middle down to the ground under them, and to the bus's middle, past which they are in the air (standing: about 0.95)
const STAND_MOST := 45.0         # seconds the bus may stand with its doors shut (a red light, a queue) before it is stuck
var _was_open := false
var _statics: Dictionary = {}
var _guest_word: Array = []      # [ok, what it saw]: the guest's verdict, on the host
var _guest_expected := OS.get_cmdline_user_args().has("--bus-guest")   # a guest is to join (the sweep's run): its verdict is needed
var _guest_joined := false
var side_want := 0               # --bus-side=N (item 449): people to put on a crossing at the moving bus's side
var side_put: Array = []         # [who, clock] put there
var _side_next := 0.0


func run(m: Node) -> void:
	main = m
	city = main.city
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	if not multiplayer.is_server():
		await _guest()
		return
	multiplayer.peer_connected.connect(func(_id): _guest_joined = true)
	var want := 3
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bus-stops="):
			want = int(arg.get_slice("=", 1))
		if arg.begins_with("--bus-side="):
			side_want = int(arg.get_slice("=", 1))
		if arg.begins_with("--bus-turn="):
			_turn_want = arg.get_slice("=", 1)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:buses", 0)            # (none sent by the service itself: the test sends its own)
	var service: Node = Hooks.get_node_or_null("base_buses")
	var t0 := clock
	while clock - t0 < 6.0 and (service == null or not service._built):
		await get_tree().physics_frame
	if service == null or service.off or service.routes.is_empty():
		_end(false, "no bus route is running (service %s, off %s, routes %d)" % [service != null, service.off if service != null else "-", service.routes.size() if service != null else 0])
		return
	var r: Dictionary = service.routes[0]
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bus-crowd="):
			# Item 438: a crowd at the door, every run: N waiting at each stop, N aboard, all getting off at
			# the first (the sweep's throws, 18 to 156 m/s, came when a few stood by the door; now many do).
			var n := int(arg.get_slice("=", 1))
			r["def"]["waiting"] = [n, n]
			r["def"]["riding"] = [n, n]
			r["def"]["off_after"] = [1, 1]
	var stops: Array = r["stops"]
	var path: Array = r["path"]
	var leg: int = posmod(int(stops[0]["leg"]) - 2, path.size())
	print("BUS route %s: %d stops at %s" % [r["id"], stops.size(), stops.map(func(s): return "leg %d, %.0f m along (%.0f, %.0f)" % [s["leg"], s["along"], s["at"].x, s["at"].z])])
	# The player over the start, the world built there, then the bus.
	var a0: Vector3 = city.corner_pos(path[leg])
	_hold_at = a0
	_hold(a0)
	city.refresh()
	await get_tree().create_timer(4.0).timeout
	var c: Dictionary = service.send_for_test(main, 0, leg, 0.35)
	if c.is_empty():
		_end(false, "no bus could be sent out")
		return
	bus = c["node"]
	_hold_over = bus
	if "--bus-look-break" in OS.get_cmdline_user_args():      # made fault: the doors stay drawn while open, the boards blank (the look checks must FAIL)
		bus._door_panels.clear()
		for b in bus.sign_boards:
			b.text = ""
	if "--bus-shots" in OS.get_cmdline_user_args():
		await _shots(c)
		return
	bus.contact_monitor = true
	bus.max_contacts_reported = maxi(bus.max_contacts_reported, 8)
	bus.body_entered.connect(_touched)
	Hooks.on("npc_knocked", func(i):
		var n = i.get("entity")
		if is_instance_valid(bus) and is_instance_valid(n) and n.global_position.distance_to(bus.global_position) < 12.0:
			var fast := ""
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v != bus and v.global_position.distance_to(n.global_position) < 6.0:
					fast += " %s %.1f m/s %.1f m off;" % [v.name, v.linear_velocity.length(), v.global_position.distance_to(n.global_position)]
			var by := ""
			for o in get_tree().get_nodes_in_group("npcs"):
				if o != n and o.global_position.distance_to(n.global_position) < 2.0:
					by += " %s %.2f m off (aboard '%s', %.1f m/s);" % [o.name, o.global_position.distance_to(n.global_position), o.get("aboard"), o.linear_velocity.length()]
			print("BUS %s was knocked down beside the bus at %.1f s: %s, stood up for '%s'; cars near:%s; people within 2 m:%s; the last to get on: %s, %.1f s before" % [n.name, clock, _who(n), n.get("stood_for"), fast if fast != "" else " none", by if by != "" else " none", _last_on[1], clock - float(_last_on[0])])
			if fast == "" and knocks.size() < 6:    # (no other car by them: a fall, or the bus; one hit by passing traffic is not the bus's)
				knocks.append("%s was knocked down %.1f m from the bus at %.1f s" % [n.name, n.global_position.distance_to(bus.global_position), clock]))
	var s0: Dictionary = service.stats.duplicate()
	_boarded_seen = int(s0["boarded"])
	print("BUS sent: %s on leg %d (%s > %s), %d aboard, its first stop %d, %d traffic cars within %.0f m taken away (item 818)" % [bus.name, leg, c["a"], c["b"], c["riders"].size(), c["stop_i"], int(service.stats.get("test_cleared", 0)), service.TEST_CLEAR])
	if "--bus-lead" in OS.get_cmdline_user_args():
		_put_lead(c)
	var touches_look: Array = []   # what is wrong with the bus's look (item 182): its model, doors, board
	_look_faults(bus, str(r["def"].get("sign", r["def"].get("name", ""))), touches_look)
	var opened: Array = []         # [stop name, front door from the shelter (m), seconds]
	# Its time: the way to the last stop along the route at 4 m/s, and 25 s for each stop (its doors,
	# the lights). (Item 256: it was 70 s a stop, and stop 1 to 2 is four streets: 85 to 106 s in good
	# runs, so a run with a red light or two ran out of time with nothing wrong.)
	var way := _route_metres(path, leg, 0.35, stops, int(c["stop_i"]), want)
	var budget := way / 4.0 + 25.0 * want
	print("BUS the way to stop %d: %.0f m, %.0f s given" % [want, way, budget])
	t0 = clock
	var next_say := 10.0
	var standing := 0.0             # seconds stood still with its doors shut, on end
	var stood_most := 0.0
	while clock - t0 < budget and opened.size() < want:
		await get_tree().physics_frame
		if not is_instance_valid(bus):
			_end(false, "the bus was taken away")
			return
		standing = standing + get_physics_process_delta_time() if bus.linear_velocity.length() < 0.3 and not bus.doors_open else 0.0
		if standing > stood_most:
			stood_most = standing
			if stood_most > STAND_MOST and stood_most - get_physics_process_delta_time() <= STAND_MOST:
				var amb: Node = Hooks.get_node_or_null("base_ambient")
				var foot: Array = amb._walker_ahead(bus, 0.0) if amb != null else []
				print("BUS stuck: stood %.0f s with its doors shut at %.1f s, line %s, person ahead %s" % [STAND_MOST, clock, c.get("line", ""), "none" if foot.is_empty() else "%s %.1f m (%s)" % [foot[0].name, foot[1], _who(foot[0])]])
		if bus.doors_open != _was_open:
			_look_faults(bus, str(r["def"].get("sign", r["def"].get("name", ""))), touches_look)
		if Engine.get_physics_frames() % 10 == 0:
			_look_aloft()
		if bus.doors_open and OS.get_cmdline_user_args().has("--bus-near") and Engine.get_physics_frames() % 30 == 0:
			for n in get_tree().get_nodes_in_group("npcs"):
				if n.aboard == "" and n.global_position.distance_to(bus.global_position) < 12.0:
					print("BUS near %.1f s: %s %.2f m over the ground, sitting %s, %s" % [clock, n.name, n.global_position.y - city.height(n.global_position.x, n.global_position.z), n.get("seat"), _who(n)])
		if r["def"].get("off_after") == [1, 1]:
			_trace_crowd()
		if bus.doors_open and not _was_open:
			var s: Dictionary = stops[int(c["stop_i"])]
			var door: Vector3 = bus.to_global(c["door"])
			opened.append([s["name"], Vector2(door.x - s["at"].x, door.z - s["at"].z).length(), clock - t0])
			print("BUS doors open at %s after %.1f s: front door %.1f m from the shelter, %d aboard" % [s["name"], clock - t0, opened[-1][1], c["riders"].size()])
		if not bus.doors_open and _was_open:
			print("BUS doors shut: %d got on, %d got off, %d aboard" % [int(c.get("on_here", 0)), int(c.get("off_here", 0)), c["riders"].size()])
		_was_open = bus.doors_open
		if side_want > 0:
			_stage_side()
		_watch_lead()
		if _turn_want != "":
			_stage_turn(c, _turn_want)
			_watch_turn()
		if int(service.stats["boarded"]) != _boarded_seen:
			_boarded_seen = int(service.stats["boarded"])
			_last_on = [clock, str(c["riders"][-1]["node"].name) if not c["riders"].is_empty() and is_instance_valid(c["riders"][-1]["node"]) else "?"]
		if clock - t0 > next_say:
			next_say += 10.0
			print("BUS %.0f s: on leg %d (%s > %s), %.1f m/s, line %s, open %s, next stop %d" % [clock - t0, c["leg"], c["a"], c["b"], bus.linear_velocity.length(), c.get("line", ""), c["open"], c["stop_i"]])
			if bus.linear_velocity.length() < 0.3 and not c["open"]:      # (standing with its doors shut: why, item 256)
				var amb: Node = Hooks.get_node_or_null("base_ambient")
				var foot: Array = amb._walker_ahead(bus, 0.0) if amb != null else []
				print("BUS   standing: wait %.1f, still %.1f, idle %.1f, back %.1f, round %s, person ahead %s" % [float(c.get("wait", 0)), float(c.get("still", 0)), float(c.get("idle", 0)), float(c.get("back", 0)), c.get("round") != null,
					"none" if foot.is_empty() else "%s %.1f m ahead (%s)" % [foot[0].name, foot[1], _who(foot[0])]])
	# Out of the last stop.
	var t1 := clock
	while clock - t1 < (30.0 if r["def"].get("off_after") == [1, 1] else 6.0) and is_instance_valid(bus) and bus.doors_open:      # (--bus-crowd: the whole crowd on and off, the doors shut)
		await get_tree().physics_frame
		if r["def"].get("off_after") == [1, 1]:
			_trace_crowd()
	var got_on: int = int(service.stats["boarded"]) - int(s0["boarded"])
	var got_off: int = int(service.stats["left"]) - int(s0["left"])
	var bad: Array = []
	if opened.size() < want:
		bad.append("the doors opened at %d of %d stops in %.0f s" % [opened.size(), want, budget])
	for o in opened:
		if float(o[1]) > 5.0:
			bad.append("at %s the front door stood %.1f m from the shelter" % [o[0], o[1]])
	if got_on < 1:
		bad.append("nobody got on")
	if got_off < 1:
		bad.append("nobody got off")
	if int(service.stats["missed"]) > int(s0["missed"]):
		bad.append("%d stops passed without stopping" % (int(service.stats["missed"]) - int(s0["missed"])))
	bad.append_array(touches)
	bad.append_array(knocks)
	bad.append_array(leaps)
	bad.append_array(aloft)
	if _turn_cut != "":
		bad.append(_turn_cut)
	if _turn_want != "" and _turn_close == INF:
		bad.append("no car was put to turn in beside the bus (--bus-turn=%s): no junction it went straight over had such an arm" % _turn_want)
	if "--bus-lead" in OS.get_cmdline_user_args() and _lead_close == INF:
		bad.append("no car was seen in front of the bus (--bus-lead)")
	elif _lead_close < LEAD_KEEP:
		bad.append("the bus came within %.2f m of the car in front (it keeps %.1f m)" % [_lead_close, LEAD_KEEP])
	if side_put.size() < side_want:
		bad.append("only %d of %d people were put at the moving bus's side" % [side_put.size(), side_want])
	if stood_most > STAND_MOST:
		bad.append("the bus stood %.0f s on end with its doors shut (more than %.0f s: stuck)" % [stood_most, STAND_MOST])
	bad.append_array(touches_look)
	var said := "%d stops (%s), %d got on, %d got off, %d people waiting were put at the stops, touched nothing, %s" % [opened.size(), ", ".join(opened.map(func(o): return "%s door %.1f m off at %.0f s" % o)), got_on, got_off, int(service.stats["waiting_put"]) - int(s0["waiting_put"]), _look_said(bus)]
	if _lead_close < INF:
		said += "; the car put in front came within %.1f m of its nose" % _lead_close
	if _turn_close < INF:
		said += "; the car put to turn in beside it came within %.1f m of its middle" % _turn_close
	if side_want > 0:
		var waited := 0
		for e in side_put:
			waited += 1 if is_instance_valid(e[0]) and int(e[0].get("side_waits")) > 0 else 0
		said += "; %d people put at its side as it drove, %d of them stood for it" % [side_put.size(), waited]
	# The guest says what it saw (guest_said); give it a moment to finish and leave first.
	var t2 := clock
	while clock - t2 < 25.0 and multiplayer.get_peers().size() > 0:
		await get_tree().physics_frame
	if _guest_word.is_empty() and (_guest_expected or _guest_joined):
		bad.append("the guest said nothing of what it saw")
	elif not _guest_word.is_empty() and not bool(_guest_word[0]):
		bad.append("the guest: " + str(_guest_word[1]))
	if not _guest_word.is_empty():
		said += "; the guest: " + str(_guest_word[1])
	_end(bad.is_empty(), said if bad.is_empty() else "; ".join(bad))


## --bus-side=N (item 449): with the bus driving slowly (1.5 to 4.5 m/s, doors shut: pulling out, turning,
## as in the sweep's reds), every 3 s someone on foot near it is put on a crossing beside it, 1 m in front
## of its middle and 0.8 m off its flank, walking at their pace on an errand across the road, and asked
## out of a car's way (step_aside: on a crossing that hurries them on across)
## through where the bus is. They must wait for it to pass, not walk into it or along it.
func _stage_side() -> void:
	if not side_put.is_empty() and clock - float(side_put[-1][1]) < 1.5 and Engine.get_physics_frames() % 6 == 0 and is_instance_valid(side_put[-1][0]):
		var w: Node3D = side_put[-1][0]      # (the last one put: how they went, for a red's why)
		print("BUS side   %.2f s: %s, heavy ahead %s %.2f m, stood for it %d, path_i %d, back_to %s" % [clock, _who(w), w.get("_heavy_face"), float(w.get("_heavy_near")), int(w.get("side_waits")), int(w.path_i), w.get("_back_to")])
	if side_put.size() >= side_want or clock < _side_next or bus.doors_open or bus.linear_velocity.length() < 1.5 or bus.linear_velocity.length() > 4.5:
		return
	var size: Vector3 = bus.body_size if bus.get("body_size") is Vector3 else Vector3(2.5, 2.7, 11.0)
	var best: Node3D = null
	for n in get_tree().get_nodes_in_group("npcs"):
		if str(n.aboard) != "" or n.dead or n.limp or n.knocked > 0.0 or n.seat != "" or n.party != "" or n.angry > 0.0 or n.watching > 0.0 or side_put.any(func(e): return e[0] == n):
			continue
		if best == null or n.global_position.distance_to(bus.global_position) < best.global_position.distance_to(bus.global_position):
			best = n
	if best == null or best.global_position.distance_to(bus.global_position) > 90.0:
		if Engine.get_physics_frames() % 60 == 0:
			print("BUS side %.1f s: nobody on foot within 90 m of the bus to put at its side (%d people)" % [clock, get_tree().get_nodes_in_group("npcs").size()])
		return
	_side_next = clock + 3.0
	var z := 1.0
	var at: Vector3 = bus.to_global(Vector3(-(size.x * 0.5 + 0.8), 0, z))
	var to: Vector3 = bus.to_global(Vector3(size.x * 0.5 + 8.0, 0, z))
	at.y = city.height(at.x, at.z) + 0.95
	to.y = city.height(to.x, to.z) + 0.95
	best.global_position = at
	PhysicsServer3D.body_set_state(best.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, best.global_transform)
	PhysicsServer3D.body_set_state(best.get_rid(), PhysicsServer3D.BODY_STATE_LINEAR_VELOCITY, Vector3.ZERO)
	var pace: Vector3 = (to - at).normalized() * float(best.walk_speed)
	PhysicsServer3D.body_set_state(best.get_rid(), PhysicsServer3D.BODY_STATE_LINEAR_VELOCITY, pace)
	best.linear_velocity = pace
	best.path = [at, to]
	best.path_i = 1
	best.crossings = PackedInt32Array([0])
	best.one_way = true
	best.arrived = false
	best._back_to = null
	best.step_aside(to - at, 1.0)          # (as a car behind asks them out of its way: on a crossing, on across. The sweep's reds were this hurry, 2.7 to 3.9 m/s)
	side_put.append([best, clock])
	print("BUS side %.1f s: %s put on a crossing 0.8 m off the bus's flank, %.1f m behind its front, walking at it, the bus at %.1f m/s, %s" % [clock, best.name, size.z * 0.5 - z, bus.linear_velocity.length(), _who(best)])


## --bus-crowd (item 438): each step, how everyone within 12 m of the bus stood the step before; said
## for one who has just got on or off (how they stood, how far they were moved) and for one on foot
## going over 8 m/s (who was near, and how they stood), so a throw names what threw it.
var _was: Dictionary = {}
var leaps: Array = []
func _trace_crowd() -> void:
	var now: Dictionary = {}
	for n in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(bus) or n.global_position.distance_to(bus.global_position) > 12.0:
			continue
		now[n] = [n.global_position, str(n.aboard), n.freeze, n.freeze_mode, n.get("sitting"), n.linear_velocity.length()]
		var w: Array = _was.get(n, [])
		if w.is_empty():
			continue
		if (str(w[1]) == "") != (str(n.aboard) == ""):
			print("BUS crowd %.2f s: %s %s, moved %.2f m in a step; before: frozen %s (mode %d), sitting %s, %.1f m/s" % [clock, n.name, "got on" if n.aboard != "" else "got off", n.global_position.distance_to(w[0]), w[2], w[3], w[4], w[5]])
		if n.aboard == "" and n.linear_velocity.length() > 8.0 and float(w[5]) <= 8.0:
			var by := ""
			for o in _was:
				if is_instance_valid(o) and o != n and o.global_position.distance_to(n.global_position) < 4.0:
					by += " %s (%.2f m off, aboard '%s', frozen %s, moved %.2f m this step);" % [o.name, o.global_position.distance_to(n.global_position), o.aboard, o.freeze, o.global_position.distance_to(_was[o][0])]
			var lp: Vector3 = bus.global_transform.affine_inverse() * n.global_position
			var lw: Vector3 = bus.global_transform.affine_inverse() * w[0]
			print("BUS crowd %.2f s: %s on foot at %.1f m/s (%.1f the step before); near:%s; in the bus's space was (%.2f, %.2f, %.2f) now (%.2f, %.2f, %.2f), moved %.2f m, frozen %s was %s, bus %.1f m/s" % [clock, n.name, n.linear_velocity.length(), w[5], by, lw.x, lw.y, lw.z, lp.x, lp.y, lp.z, n.global_position.distance_to(w[0]), n.freeze, w[2], bus.linear_velocity.length()])
			if n.linear_velocity.length() > 20.0 and leaps.size() < 6:
				leaps.append("%s on foot by the bus went from %.1f to %.1f m/s in a step at %.1f s" % [n.name, w[5], n.linear_velocity.length(), clock])
	_was = now


## Anyone on foot, not aboard, within 12 m of the bus and in the air (item 257): over ALOFT m above the
## ground under them and above the bus's own middle, with nothing under them within ALOFT (so one on a
## bridge's deck, a station's stair or platform beside it is not counted). Each person once; the bus putting someone in the air (thrown, or put up by a fault) fails.
func _look_aloft() -> void:
	if not is_instance_valid(bus):
		return
	for n in get_tree().get_nodes_in_group("npcs"):
		if not (n is Node3D) or str(n.get("aboard")) != "" or _aloft_seen.has(n.get_instance_id()):
			continue
		var p: Vector3 = n.global_position
		if p.distance_to(bus.global_position) > 12.0:
			continue
		var up: float = p.y - city.height(p.x, p.z)
		if up <= ALOFT or p.y - bus.global_position.y <= ALOFT:
			continue
		# (Up a station's stair, on a platform or a roof: standing on something. In the air is nothing
		# under them within ALOFT; item 257's first runs counted people 9 to 11 m up beside stops 1 and 2 with no fault made.)
		var q := PhysicsRayQueryParameters3D.create(p, p + Vector3.DOWN * ALOFT)
		if n is CollisionObject3D:
			q.exclude = [(n as CollisionObject3D).get_rid()]
		var under: Dictionary = get_viewport().world_3d.direct_space_state.intersect_ray(q)
		if not under.is_empty():
			continue
		_aloft_seen[n.get_instance_id()] = true
		print("BUS %s in the air beside the bus at %.1f s: %.2f m over the ground, nothing under them within %.1f m, %s" % [n.name, clock, up, ALOFT, _who(n)])
		if aloft.size() < 6:
			aloft.append("%s was %.1f m in the air %.1f m from the bus at %.1f s" % [n.name, up, p.distance_to(bus.global_position), clock])


## Metres along the route from `share` of the way down street `leg` (path[leg] > path[leg + 1]) to
## the `want`th stop from stop `first`, by the streets the bus drives.
func _route_metres(path: Array, leg: int, share: float, stops: Array, first: int, want: int) -> float:
	var street := func(i: int) -> float: return city.corner_flat(path[posmod(i, path.size())]).distance_to(city.corner_flat(path[posmod(i + 1, path.size())]))
	var at_leg := leg
	var at := share * float(street.call(leg))
	var total := 0.0
	for k in want:
		var s: Dictionary = stops[posmod(first + k, stops.size())]
		var guard := 0
		while posmod(at_leg, path.size()) != int(s["leg"]) or float(s["along"]) < at:
			total += float(street.call(at_leg)) - at
			at_leg += 1
			at = 0.0
			guard += 1
			if guard > path.size() + 1:
				return total
		total += float(s["along"]) - at
		at = float(s["along"])
	return total


## The bus's look (item 182, art/bus.py): it is drawn as its model, not the stand-in boxes; the
## model's doors are hidden while the doors are open and shown while shut; the destination board
## carries the route's name (`want_sign`; "" on a guest, which takes the host's word: not empty).
## Each fault is added to `bad` once. `--bus-look-break` on the host breaks the doors and boards: FAIL.
func _look_faults(v: Node, want_sign: String, bad: Array) -> void:
	if not is_instance_valid(v):
		return
	var faults: Array = []
	var fig: Node3D = v.get("figure")
	if fig == null:
		faults.append("the bus is drawn as the stand-in boxes, not its model")
	else:
		for part_name in fig.def.get("doors", []):
			var p: Node3D = fig.parts.get(part_name)
			if p == null:
				faults.append("the model has no door part %s" % part_name)
			elif p.visible == v.doors_open:
				faults.append("the door %s is %s while the doors are %s" % [part_name, "shown" if p.visible else "hidden", "open" if v.doors_open else "shut"])
		if fig.def.get("doors", []).is_empty():
			faults.append("the bus's figure names no doors")
	var boards: Array = v.get("sign_boards")
	if boards.is_empty():
		faults.append("the bus has no destination board")
	for b in boards:
		if b.text == "" or (want_sign != "" and b.text != want_sign.to_upper()):
			faults.append("a destination board reads '%s', not '%s'" % [b.text, want_sign.to_upper()])
	for f in faults:
		if not bad.has(f):
			bad.append(f)
			print("BUS look: %s" % f)


func _look_said(v: Node) -> String:
	if not is_instance_valid(v):
		return "the bus gone before its look was read"
	var boards: Array = v.get("sign_boards")
	return "drawn as %s, %d boards reading '%s'" % ["its model" if v.get("figure") != null else "boxes", boards.size(), boards[0].text if not boards.is_empty() else ""]


## --bus-shots (with a window): the bus's look in pictures (item 182), in the day, at night and in
## the rain, saved to .test/bus_look/; the bus is stood still where it was sent out, with its riders
## aboard. Ends BUSSHOTS: PASS when every picture was saved and the look checks above hold.
const SHOTS := [
	{"name": "b01_day_front", "from": [-7.0, 2.4, 13.0], "at": [0, 1.4, 0], "hour": 13.0},
	{"name": "b02_day_kerb_doors_open", "from": [-10.0, 1.8, 2.5], "at": [0, 1.5, 0.5], "hour": 13.0, "open": true},
	{"name": "b03_day_back", "from": [6.0, 2.6, -13.0], "at": [0, 1.4, 0], "hour": 13.0},
	{"name": "b04_day_far", "from": [-4.0, 9.0, 110.0], "at": [0, 1.4, 0], "hour": 13.0},
	{"name": "b05_night_front", "from": [-7.0, 2.4, 13.0], "at": [0, 1.4, 0], "hour": 22.5},
	{"name": "b06_night_kerb", "from": [-9.0, 1.8, -1.0], "at": [0, 1.5, 0.5], "hour": 22.5},
	{"name": "b07_night_inside", "from": [0.0, 2.0, -4.5], "at": [0, 1.4, 4.0], "hour": 22.5},
	{"name": "b08_rain_front", "from": [-7.0, 2.4, 13.0], "at": [0, 1.4, 0], "hour": 15.0, "rain": true},
	{"name": "b09_rain_dusk_kerb", "from": [-9.0, 1.8, 2.0], "at": [0, 1.5, 0.5], "hour": 19.6, "rain": true, "open": true},
]


func _shots(c: Dictionary) -> void:
	var dir := ProjectSettings.globalize_path("res://.test/bus_look")
	DirAccess.make_dir_recursive_absolute(dir)
	get_window().size = Vector2i(1280, 720)
	await get_tree().create_timer(3.0).timeout          # (it settles on its wheels)
	bus.linear_velocity = Vector3.ZERO                   # (autopilot stays on: the lights follow the hour, as on the street)
	bus.freeze = true
	var service: Node = Hooks.get_node_or_null("base_buses")
	if service:
		service.set_physics_process(false)               # (it would shut the doors and drive on)
	var cam := Camera3D.new()
	cam.far = 1500.0
	main.add_child(cam)
	var me: Node3D = main.local_player()
	var look_bad: Array = []
	var saved := 0
	for view in SHOTS:
		Rules.set_value("base:time_of_day", float(view["hour"]))
		Rules.set_value(main.Weather.RULE, view.get("rain", false))
		Rules.set_value(main.Weather.HOLD, main.Weather.hold_number("rain") if view.get("rain", false) else 0)
		bus.doors_open = view.get("open", false)
		var from: Vector3 = bus.to_global(Vector3(view["from"][0], view["from"][1], view["from"][2]))
		var at: Vector3 = bus.to_global(Vector3(view["at"][0], view["at"][1], view["at"][2]))
		me.visible = false                                    # (held 30 m over the bus by _hold: the world loads round it)
		cam.look_at_from_position(from, at, Vector3.UP)
		cam.current = true
		await get_tree().create_timer(4.0 if view.get("rain", false) else 2.0).timeout
		_look_faults(bus, "", look_bad)
		var night: bool = float(view["hour"]) >= 21.0
		var lit: bool = bus._cabin_light != null and bus._cabin_light.visible
		if night and not lit:                                 # (by day it may be on too, in the rain's gloom: Daylight.lamps)
			look_bad.append("%s: the inside light is off at night" % view["name"])
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		if image and image.save_png(dir.path_join(view["name"] + ".png")) == OK:
			saved += 1
			print("SHOT %s" % view["name"])
	var ok := saved == SHOTS.size() and look_bad.is_empty()
	print("BUSSHOTS: %s (%d of %d pictures in .test/bus_look/, %s%s)" % ["PASS" if ok else "FAIL", saved, SHOTS.size(), _look_said(bus), "" if look_bad.is_empty() else "; " + "; ".join(look_bad)])
	get_tree().quit(0 if ok else 1)


## The guest's verdict, sent to the host.
@rpc("any_peer", "reliable")
func guest_said(ok: bool, text: String) -> void:
	_guest_word = [ok, text]
	print("BUS the guest says: %s" % text)


func _guest() -> void:
	var want := 3
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bus-stops="):
			want = int(arg.get_slice("=", 1))
	var opens := 0
	var riders_seen := 0
	var outside := 0.0              # the farthest a rider was drawn from the bus's inside (m)
	var moved := 0.0
	var last := Vector3.INF
	var look_bad: Array = []
	var measure_at := 0.0
	var t0 := clock
	while clock - t0 < 360.0 and (opens < want or measure_at > 0.0):          # (over the host's time for the way: _route_metres)
		await get_tree().physics_frame
		if bus == null or not is_instance_valid(bus):
			bus = null
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v.get("def_id") == "base:bus" and v.is_in_group("walkable"):
					bus = v
					_hold_over = v
					print("BUSGUEST sees %s at %s" % [v.name, v.global_position.round()])
					break
			continue
		if last != Vector3.INF:
			moved += bus.global_position.distance_to(last)
		last = bus.global_position
		if bus.doors_open != _was_open:
			_look_faults(bus, "", look_bad)
		if bus.doors_open and not _was_open:
			opens += 1
			measure_at = clock + 0.5
		# The riders, half a second after the doors are seen open (item 256: read on the very frame,
		# a rider the host had just taken off was still `aboard` here but already put outside, before
		# its `aboard` came: 2.6 and 2.8 m "outside the bus" in 2 of 5 runs, never drawn there).
		if measure_at > 0.0 and clock >= measure_at:
			measure_at = 0.0
			var here := 0
			for n in get_tree().get_nodes_in_group("npcs"):
				if n.get("aboard") == String(bus.name):
					here += 1
					var local: Vector3 = bus.global_transform.affine_inverse() * n.global_position
					var box: AABB = bus.get_meta("inside")
					var off: float = local.clamp(box.position, box.end + Vector3.UP * 1.0).distance_to(local)
					if off > 0.6:
						print("BUSGUEST %s is aboard but %.2f m outside its inside, at (%.2f, %.2f, %.2f) in its space" % [n.name, off, local.x, local.y, local.z])
					outside = maxf(outside, off)
			riders_seen = maxi(riders_seen, here)
			print("BUSGUEST doors seen open (%d) with %d aboard, the bus has come %.0f m" % [opens, here, moved])
		_was_open = bus.doors_open
	var bad: Array = []
	if opens < want:
		bad.append("the doors were seen open %d times of %d" % [opens, want])
	if riders_seen < 1:
		bad.append("nobody was seen aboard")
	if outside > 0.6:
		bad.append("a rider was drawn %.2f m outside the bus" % outside)
	if moved < 50.0:
		bad.append("the bus was seen to come only %.0f m" % moved)
	bad.append_array(look_bad)
	var verdict := "doors seen open %d times, up to %d riders seen inside, the farthest %.2f m from its inside, the bus seen to come %.0f m, %s" % [opens, riders_seen, outside, moved, _look_said(bus)] + ("" if bad.is_empty() else ": " + "; ".join(bad))
	print("BUSGUEST: %s %s" % ["PASS" if bad.is_empty() else "FAIL", verdict])
	guest_said.rpc_id(1, bad.is_empty(), verdict)
	await get_tree().create_timer(1.5).timeout
	get_tree().quit(0 if bad.is_empty() else 1)


func _hold(at: Vector3) -> void:
	var me: Node3D = main.local_player()
	if me == null:
		return
	me.global_position = Vector3(at.x, city.height(at.x, at.z) + 30.0, at.z)
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


func _physics_process(delta: float) -> void:
	clock += delta
	if _hold_over != null and is_instance_valid(_hold_over):
		_hold(_hold_over.global_position - _hold_over.global_basis.z * 12.0)
	elif _hold_at != Vector3.INF:
		_hold(_hold_at)


## --bus-lead (item 818): a traffic car standing in the bus's lane LEAD_GAP m in front of its nose as it is
## sent out at the traffic's starting pace, as a car pulling away from a line or the back of a queue is
## (the sweep's `busside` red: the bus touched a runabout 5.5 s after it was sent, at 6.0 m/s). The bus
## must stand off it, as any traffic does; touching it fails as anything does. `--bus-break=gap` (the
## traffic, mods/base/scripts/ambient.gd) lets the bus ignore the room to the car in front: FAIL.
const LEAD_GAP := 9.0
const LEAD_KEEP := 1.5           # metres the bus keeps off the car in front, at the least (the traffic plans 2.5: ambient.gd; with --bus-break=gap it came to 0.78)
var lead: Node3D
var _lead_close := INF           # the least room seen between the bus's nose and the lead car's back (m)
func _put_lead(c: Dictionary) -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	var a: Vector2i = c["a"]
	var b: Vector2i = c["b"]
	var dir: Vector3 = ((city.corner_pos(b) - city.corner_pos(a)) * Vector3(1, 0, 1)).normalized()
	var id := "base:sedan"
	var half_car: float = float(Mods.defs[id].get("body", [1.8, 0.7, 4.4])[2]) * 0.5
	var spot: Vector3 = bus.global_position * Vector3(1, 0, 1) + dir * (float(c["half"]) + LEAD_GAP + half_car)
	var at := Vector3(spot.x, city.road_height(a, b, spot.x, spot.z) + 0.08, spot.z)
	lead = main.spawn_entity({"id": id, "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), at), "color": "#c8b040", "transient": true})
	if lead == null or amb == null:
		print("BUS lead: no car could be put in front")
		return
	lead.autopilot = true
	var car := {"node": lead, "a": a, "b": b, "next": c["next"], "from": at, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": int(c["lane"])}
	car.merge(amb._new_driver(lead))
	amb.cars.append(car)
	print("BUS lead: %s put standing %.1f m in front of the bus's nose on %s>%s lane %d, the bus at %.1f m/s" % [lead.name, LEAD_GAP, a, b, int(c["lane"]), bus.linear_velocity.length()])


## --bus-turn=right|left (item 830): the bus coming up to a junction it goes straight over, on a road with
## no line, a traffic sedan (--bus-turn-borg: a Borg 220, the sweep's `busturn`) is put standing at the give-way line of a side arm of that junction, to turn into
## the road the bus goes on along (right: from the bus's right, turning right into its lane; left: from its
## left, across it). The test holds it there until the bus is TURN_EARLY m further off than the old give-way
## rule held a car for (the box and GAP seconds at the bus's pace of the moment), then lets it go to its own rules. Going straight goes
## first: the car must not pull out into the bus's way (with the left turn and the Borg, and
## --traffic-break=turnin, it did: touched at 13.6 s, the Borg at 3.7 m/s across the bus's lane). Touching it fails, as anything does; so does a run
## where no such junction came (no car put). Other traffic within 45 m of that junction (and not near the bus) is taken away first, so the car's own rule decides, not who else is passing.
var turner: Node3D
var _turn_close := INF           # the least room seen between the bus and the turning sedan (centre to centre, m)
var _turn_tried := false
var _turn_want := ""
const TURN_EARLY := 3.0          # metres beyond where the old give-way rule (the box and GAP s at its pace) holds a car that the bus is when the car is put at its line (--bus-turn-early=M to try others)
var _turn_car: Dictionary = {}
var _turn_released := false
var _turn_from := Vector3.ZERO   # where the turning car was put
var _turn_cut := ""              # said once it pulls out in front of the bus (a failure)
const TURN_CUT := 1.5            # metres off its line that count as pulling out
func _stage_turn(c: Dictionary, which: String) -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	if amb != null:
		amb._settle()                # (item 374: the drivers think on a thread; their entries and sizes are theirs until then)
	if _turn_tried:
		# Held at its line by the test until the bus is TURN_EARLY m beyond where the old rule holds a car for, at
		# its pace of the moment; then let go to its own rules (its give-way pause over), first in the line's queue.
		if _turn_released or _turn_car.is_empty() or not is_instance_valid(turner) or not is_instance_valid(bus):
			return
		var jj: Vector2i = _turn_car["b"]
		var hold_now: float = float(amb._sizes(city, jj, _turn_car["bus_a"]).y) + maxf(bus.linear_velocity.length(), 3.6) * float(amb.GAP)
		var off_now: float = amb._off(bus, city.corner_pos(jj))
		if off_now <= hold_now + _turn_early():
			_turn_released = true
			_turn_car["pause"] = 0.0
			# Nothing else coming in or about the junction (oncoming traffic held it in one run of three): its rule
			# is judged against the bus alone.
			for o in amb.cars.duplicate():
				var on: Node = o["node"]
				if is_instance_valid(on) and on != turner and not o.has("bus") and int(on.get("driver_id")) == 0 and (o["b"] == jj or o["a"] == jj or on.global_position.distance_to(city.corner_pos(jj)) < 45.0) \
						and on.global_position.distance_to(bus.global_position) > 20.0:
					amb.let_go(on)
					amb.note_gone(on, "cleared for the turn test")
					on.queue_free()
			var q: Array = amb._queues.get(jj, [])
			q.erase(_turn_car)
			q.push_front(_turn_car)
			print("BUS turn: %s let go to its own rules at %.2f s, the bus %.1f m off at %.1f m/s (the old rule held a car for within %.1f m), its line '%s'" % [turner.name, clock, off_now, bus.linear_velocity.length(), hold_now, _turn_car.get("line")])
		return
	if bus.doors_open or bus.linear_velocity.length() < 3.0:
		return
	var a: Vector2i = c["a"]
	var j: Vector2i = c["b"]
	var n = c.get("next")
	if amb == null or n == null or not amb._straight_on(city, a, j, n) or city.line_at(a, j) != "":
		return
	var mid: Vector3 = city.corner_pos(j)
	var pace: float = bus.linear_velocity.length()
	var hold_at: float = float(amb._sizes(city, j, a).y) + maxf(pace, 3.6) * float(amb.GAP)
	var off: float = amb._off(bus, mid)
	if off > hold_at + 30.0 or off < hold_at + 12.0:      # (put early, then held by the test: above)
		return
	for s: Vector2i in city.arms(j):
		if s == a or s == n or city.traffic_closed(s, j) or city.line_at(s, j) != "give_way":
			continue
		if amb._turns_right(city, s, j, n) != (which == "right"):
			continue
		_turn_tried = true
		var dir: Vector3 = ((mid - city.corner_pos(s)) * Vector3(1, 0, 1)).normalized()
		var kind := "base:borg_220" if OS.get_cmdline_user_args().has("--bus-turn-borg") else "base:sedan"
		var half_car: float = float(Mods.defs[kind].get("body", [1.8, 0.7, 4.4])[2]) * 0.5
		var d: float = float(amb._sizes(city, j, s).x) + half_car + 1.0       # (its nose a metre short of its line)
		for o in amb.cars.duplicate():
			var on: Node = o["node"]
			if is_instance_valid(on) and not o.has("bus") and int(on.get("driver_id")) == 0 and on.global_position.distance_to(mid) < 45.0 and on.global_position.distance_to(bus.global_position) > 30.0:
				amb.let_go(on)
				amb.note_gone(on, "cleared for the turn test")
				on.queue_free()
		var spot: Vector3 = mid * Vector3(1, 0, 1) - dir * d + amb._right(dir) * float(amb._lane_off(city, s, j, 0))
		var at := Vector3(spot.x, city.road_height(s, j, spot.x, spot.z) + 0.08, spot.z)
		turner = main.spawn_entity({"id": kind, "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), at), "color": "#30a0c0", "transient": true})
		if turner == null:
			print("BUS turn: no car could be put on %s>%s" % [s, j])
			return
		turner.autopilot = true
		_turn_from = turner.global_position
		var car := {"node": turner, "a": s, "b": j, "next": n, "from": at, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
		car.merge(amb._new_driver(turner))
		# Standing at its line, held (as ambient.gd's line rule makes it), its pause long until the test lets it go.
		car.merge({"line": "held", "held": 0.0, "first_for": 0.0, "held_from": [1.0, 0.0], "stood": true, "past": -INF, "pause": 1.0e9, "bus_a": a}, true)
		if not amb._queues.has(j):
			amb._queues[j] = []
		amb._queues[j].push_front(car)
		amb.cars.push_front(car)      # (first, as the oldest: a traffic over its number takes off its newest, and it was this one)
		_turn_car = car
		print("BUS turn: %s put standing at its give-way line on %s>%s (%.1f m from the middle), to turn %s into %s>%s; the bus %.1f m off on %s>%s at %.1f m/s going straight" % [turner.name, s, j, d, which, j, n, off, a, j, pace])
		return


func _turn_early() -> float:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bus-turn-early="):
			return float(arg.get_slice("=", 1))
	return TURN_EARLY


func _watch_turn() -> void:
	if turner == null or not is_instance_valid(turner) or not is_instance_valid(bus):
		return
	var gap: float = ((turner.global_position - bus.global_position) * Vector3(1, 0, 1)).length()
	# Pulled out in front: it left its line (TURN_CUT m from where it was put) while still ahead of the bus. With the rule
	# off it did so at once, the bus 41 m off, and the bus braked from 8.3 to 4.3 m/s for it (touching in one run of
	# three, not in the others): a touch alone does not say the rule held, so this does.
	var ahead: float = (bus.global_transform.affine_inverse() * turner.global_position).z
	var moved: float = ((turner.global_position - _turn_from) * Vector3(1, 0, 1)).length()
	if _turn_cut == "" and ahead > 0.0 and moved > TURN_CUT:
		_turn_cut = "%s pulled out from its give-way line in front of the bus going straight at %.2f s (it %.1f m off its line, %.1f m ahead of the bus, the bus at %.1f m/s): going straight goes first" % [turner.name, clock, moved, ahead, bus.linear_velocity.length()]
		print("BUS turn: " + _turn_cut)
	if gap < _turn_close:
		_turn_close = gap
		if Engine.get_physics_frames() % 6 == 0 or gap < 7.0:
			var rel: Vector3 = bus.global_transform.affine_inverse() * turner.global_position
			print("BUS turn  %.2f s: %s %.1f m from the bus (%.1f aside, %.1f along), the bus at %.1f m/s, it at %.1f m/s" % [clock, turner.name, gap, rel.x, rel.z, bus.linear_velocity.length(), turner.linear_velocity.length()])


## The room between the bus's nose and the lead car's back, along the bus (item 818).
func _watch_lead() -> void:
	if lead == null or not is_instance_valid(lead) or not is_instance_valid(bus):
		return
	var fwd: Vector3 = (bus.global_basis.z * Vector3(1, 0, 1)).normalized()
	var along: float = ((lead.global_position - bus.global_position) * Vector3(1, 0, 1)).dot(fwd)
	var aside: float = absf(((lead.global_position - bus.global_position) * Vector3(1, 0, 1)).dot(fwd.cross(Vector3.UP)))
	if along > 0.0 and aside < 2.5:
		var room: float = along - float(bus.body_size.z) * 0.5 - float(lead.body_size.z) * 0.5
		if room < _lead_close:
			_lead_close = room
			if Engine.get_physics_frames() % 6 == 0 or room < 1.0:
				print("BUS lead  %.2f s: %.2f m between the bus's nose and %s, the bus at %.1f m/s, it at %.1f m/s" % [clock, room, lead.name, bus.linear_velocity.length(), lead.linear_velocity.length()])


func _touched(other: Node) -> void:
	if other is StaticBody3D:
		var key := "%s/%s" % [other.get_parent().name if other.get_parent() != null else "", other.name]
		if not _statics.has(key):
			_statics[key] = true
			print("BUS static touch: %s at %.1f s (the bus %.2f m above the road there)" % [key, clock, bus.global_position.y - city.height(bus.global_position.x, bus.global_position.z) if is_instance_valid(bus) else 0.0])
		return
	if not (other is VehicleBody3D or other is CharacterBody3D or other.is_in_group("npcs")):
		var key2 := str(other.name).rstrip("0123456789")
		if not _statics.has(key2):
			_statics[key2] = true
			print("BUS touched a loose thing: %s (%s) at %.1f s (a ball, debris: not counted)" % [other.name, other.get_class(), clock])
		return
	if is_instance_valid(bus) and bus.linear_velocity.length() < 0.3 and other.is_in_group("npcs") and other.linear_velocity.length() < 2.5 and float(other.get("knocked")) <= 0.0:
		# (Item 449: someone walking past the bus standing, at a light, brushing its corner. Any harm
		# shows as a knock, counted on its own (knocks); the fault is the bus moving into people.)
		print("BUS %s brushed past the bus standing at %.1f s: %s" % [other.name, clock, _who(other)])
		return
	if touches.size() < 12:
		var what := "the bus touched %s (%s) at %.1f s, at %.1f m/s" % [other.name, other.get_class(), clock, bus.linear_velocity.length() if is_instance_valid(bus) else 0.0]
		touches.append(what)
		print("BUS " + what)
		print("BUS   %s" % _who(other))
		if other is VehicleBody3D:
			print("BUS   %s" % _car_word(other))


## What a person the bus touched was doing (item 256): where they stood in the bus's space, how
## fast, down or not, and the service's word on them (got off here, walking to a door, waiting).
func _who(n: Node) -> String:
	if not is_instance_valid(bus) or not (n is Node3D):
		return "-"
	var local: Vector3 = bus.global_transform.affine_inverse() * (n as Node3D).global_position
	var said := "at (%.2f, %.2f, %.2f) in the bus's space, %.1f m/s" % [local.x, local.y, local.z, (n.get("linear_velocity") if n.get("linear_velocity") is Vector3 else Vector3.ZERO).length()]
	for k in ["limp", "knocked", "aboard", "dead"]:
		if n.get(k) != null:
			said += ", %s %s" % [k, n.get(k)]
	var service: Node = Hooks.get_node_or_null("base_buses")
	if service != null:
		for c in service.buses:
			if c.get("boarding", []).has(n):
				said += ", walking to its door"
		for e in service._clear_later:
			if is_same(e[0], n):
				said += ", got off %.1f s ago" % (service.ALIGHT_CLEAR - float(e[2]))
	if n.get("path") is Array and not (n.path as Array).is_empty():
		var p: Vector3 = n.path[clampi(int(n.path_i), 0, n.path.size() - 1)]
		var lp: Vector3 = bus.global_transform.affine_inverse() * p
		said += ", walking to (%.1f, %.1f) in the bus's space" % [lp.x, lp.z]
	return said


## A car the bus touched (item 257): its traffic entry and the bus's, side by side: which street and
## lane each was on, where in it, and what each was doing (the bus pulling out, standing, turning).
func _car_word(o: Node) -> String:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	if amb == null:
		return "no traffic"
	var mine: Dictionary = {}
	var its: Dictionary = {}
	for e in amb.cars:
		if is_same(e["node"], bus):
			mine = e
		elif is_same(e["node"], o):
			its = e
	var word := func(e: Dictionary) -> String:
		if e.is_empty():
			return "not traffic"
		return "%s>%s>%s lane %s, line '%s', back %.1f, dodge %.1f, wait %.1f, round %s" % [e["a"], e["b"], e["next"], e["lane"], e.get("line", ""), float(e.get("back", 0)), float(e.get("dodge", 0)), float(e.get("wait", 0)), e.get("round") != null]
	var vel: Vector3 = bus.global_transform.basis.inverse() * (o.linear_velocity as Vector3)
	return "the car: %s, going (%.1f, %.1f) in the bus's space; the bus: %s, open %s, steer %.2f, ahead sees %s" % [word.call(its), vel.x, vel.z, word.call(mine), bus.doors_open, float(bus.get("in_steer")) if bus.get("in_steer") != null else 0.0, amb._ahead(bus, 4.0, city)]


func _end(ok: bool, why: String) -> void:
	print("BUS: %s (%s)" % ["PASS" if ok else "FAIL", why])
	get_tree().quit(0 if ok else 1)
