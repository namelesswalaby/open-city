extends Node
## Check: the perimeter (item 481; mods/base/scripts/perimeter.gd, mods/base/rules/perimeter.json).
##     host:  -- --host --perimeter --port=N
##     guest: -- --join=127.0.0.1 --perimeter --port=N      (started within 30 s of the host)
## Piece 1, the roads. First, with everyone at the spawn, far from the edge:
##   A1 nothing stands and nothing runs: no shut road made, no step awake;   (--perimeter-break=idle must FAIL)
##   A2 what a step costs asleep (printed, microseconds; not a verdict).
## With a guest: the guest drives its own car over the second shut road's strip.
##   K1 (host) the guest's car was spiked and the guest's heat is at rung three at least;
##   G1 (guest) the barrier and the strip stand on its own machine;
##   G2 (guest) its own car's tyres were crippled on its machine (the grip its wheels have);  (=grip)
##   G3 (guest) its rung reached it: three at least.                                          (=heat)
## Then the host, alone, at the first shut road:
##   R1 near the edge the barrier (a solid body) and the strip stand;
##   R2 a car driven over the strip has its tyres' grip cut to the rule's share;              (=grip)
##   R3 its driver, at no heat, is at rung three (at least three);                            (=heat)
##   R4 a second car over it at rung three puts its driver at rung five (two rungs);          (=heat)
##   R7 every other road end, by the same data: its barrier stands, a car over its strip is spiked, its driver
##      at rung three at least;                                                                 (=grip, =heat)
##   R5 with the rule off, nothing stands and a car over the place keeps its tyres;           (=rule)
##   R6 back at the spawn with the rule on again, it all goes and sleeps.
## Piece 2, the treeline (item 486), the host at the middle of the rule's first stretch:
##   T1 just inside back_at (awake) nobody is warned and nobody comes;
##   T2 within warn_at the warning is shown (the toast's text) and nobody comes yet;           (warn)
##   T3 within rush_at, "count" of the kind come out of the trees, between the player and the
##      edge, after this player;                                                                (rush)
##   T4 they kill the player standing there (hand to hand);
##   T5 dead, they are called off: none left;                                                   (linger)
##   T6 again, and the player walks back inside: they are called off, the player alive;        (linger)
##   T7 with the rule off, past rush_at: no warning, nobody comes.                             (rule)
## With a guest, after G3: G4 the guest is warned on its own machine (warn); G5 they come out of the trees on its
## machine, the kind's people near it (rush); G6 back inside, they are gone from its machine (linger); K2 (host)
## the rush was for the guest; K3 (host) it was called off when the guest went back.
## Ends with PERIMETER: PASS or FAIL (host), PERIMETER guest: PASS or FAIL (guest).

const RULE := "base:perimeter"
const CAR := "base:sedan"
const BOAT := "base:motorboat"
const HELI := "base:helicopter"
const Buoyancy := preload("res://core/buoyancy.gd")

var main: Node
var per: Node
var cops: Node
var me: Node3D
var failed := 0
var home := Vector3.ZERO


func run(m: Node) -> void:
	main = m
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:traffic"]:
			Rules.set_value(rule, 0)
		Rules.set_value("base:respawn_on_click", false)     # (T4: the dead player comes back by themselves)
		Rules.set_value("base:teleport", true)         # (a guest is moved to the edge as from the big map)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	per = Hooks.get_node("base_perimeter")
	cops = Hooks.get_node("base_police")
	await _wait(2.0)
	if OS.get_cmdline_user_args().has("--edge-boats"):       # (a check of its own: a player in a boat at the edge)
		var boats: Node = load("res://tools/edge_boat.gd").new()
		boats.name = "EdgeBoat"
		main.add_child(boats)
		boats.run(m, per)
		return
	home = me.global_position
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _host() -> void:
	print("PERIMETER edge %s, %d shut roads: %s" % [per.edge, per.sites.size(), per.sites.map(func(s): return "%s at %s" % [s["kind"], _at(s).snappedf(1.0)])])
	_say(per.sites.size() >= 2, "the map's ways have shut roads where they meet the edge (%d)" % per.sites.size())
	if per.sites.size() < 2:
		_end()
		return
	_say(per.edge_dist(me.global_position) > float(per.conf["near"]) and not per.awake and per.stats["awake_steps"] == 0 and per.stats["built"] == 0,
		"A1 at the spawn (%.0f m from the edge) nothing stands and nothing runs: awake %s, %d steps awake of %d, %d made" % [per.edge_dist(me.global_position), per.awake, per.stats["awake_steps"], per.stats["steps"], per.stats["built"]])
	var t0 := Time.get_ticks_usec()
	for i in 2000:
		per._physics_process(0.0)
	print("PERIMETER A2 asleep, a step costs %.2f microseconds with %d players (2000 steps)" % [(Time.get_ticks_usec() - t0) / 2000.0, main.players.get_child_count()])

	# --- a guest, if one comes ---
	var guest: Node3D = null
	var waited := 0.0
	while waited < 30.0 and guest == null:
		for p in main.players.get_children():
			if int(p.peer_id) != 1:
				guest = p
		await _wait(0.5)
		waited += 0.5
	if guest != null:
		var gid := int(guest.peer_id)
		var spiked_before: int = per.stats["spiked"]
		var t := 0.0
		while t < 120.0 and cops.level_of(gid) < 3:
			await _wait(1.0)
			t += 1.0
		print("PERIMETER the host refused %s" % [Net.refused])
		_say(per.stats["spiked"] > spiked_before and cops.level_of(gid) >= 3, "K1 the guest's car was spiked on the host (%d) and the guest is at rung %d" % [per.stats["spiked"] - spiked_before, cops.level_of(gid)])
		await _wait(4.0)          # (the guest's G3 reads its rung first)
		cops._forget(gid)
		t = 0.0
		while t < 90.0 and not per.rushed.has(gid):
			await _wait(0.25)
			t += 0.25
		var sent: int = int(per.rushed.get(gid, 0))
		_say(sent == int(per.tree["count"]), "K2 the guest went on past the treeline and %d came out of the trees after it" % sent)
		t = 0.0
		while t < 30.0 and per.rushes.has(gid):
			await _wait(0.25)
			t += 0.25
		_say(sent > 0 and not per.rushes.has(gid), "K3 the guest went back inside (or died) and they were called off (%s)" % [not per.rushes.has(gid)])
		t = 0.0
		while t < 120.0 and int(per.stats.get("locked_" + str(gid), 0)) == 0:
			await _wait(0.25)
			t += 0.25
		while t < 120.0 and not per.held.is_empty():
			await _wait(0.25)
			t += 0.25
		_say(int(per.stats.get("locked_" + str(gid), 0)) > 0 and per.held.is_empty(), "K4 the guest's boat was locked at the shore (%d) and let go (%s)" % [int(per.stats.get("locked_" + str(gid), 0)), per.held.is_empty()])
		await _wait(5.0)          # the guest's own verdicts
	else:
		print("PERIMETER no guest came (the guest's verdicts are not run)")

	# --- the host's own ---
	var s: Dictionary = per.sites[0]
	await _go_to(s)
	_say(per.awake and s["node"] != null and s["node"].find_child("Barrier", true, false) is StaticBody3D,
		"R1 near the edge (%.0f m) the barrier, a solid body, and the strip stand" % per.edge_dist(me.global_position))
	var share := float(per.roads["tyres"])
	var v: Node3D = await _drive_over(s)
	_say(v != null and absf(float(v.tyres) - share) < 0.001 and _wheel_grip(v) < share + 0.01,
		"R2 a car over the strip has its tyres at %s of their grip (the rule's %.2f), its wheels hold %.2f at most" % [v.tyres if v else "?", share, _wheel_grip(v)])
	_say(cops.level_of(1) == 3, "R3 its driver, at no heat, is at rung %d (at least three)" % cops.level_of(1))
	await _out(v)
	v = await _drive_over(s)
	_say(cops.level_of(1) == mini(5, (cops.response["level_at"] as Array).size()), "R4 the next car over it, at rung three, puts its driver at rung %d (two more)" % cops.level_of(1))
	await _out(v)
	cops._forget(1)

	# R7: every other road end, by the same data: its barrier stands and its strip spikes a car.
	for i in range(1, per.sites.size()):
		var o: Dictionary = per.sites[i]
		await _go_to(o)
		var stands: bool = o["node"] != null and o["node"].find_child("Barrier", true, false) is StaticBody3D
		var w: Node3D = await _drive_over(o)
		_say(stands and w != null and absf(float(w.tyres) - share) < 0.001 and cops.level_of(1) >= 3,
			"R7 road end %d (%s at %s): the barrier stands (%s), a car over its strip has its tyres at %s, its driver at rung %d" % [i, o["kind"], _at(o).snappedf(1.0), stands, w.tyres if w else "?", cops.level_of(1)])
		await _out(w)
		cops._forget(1)
	if per.sites.size() > 1:
		await _go_to(s)           # (back to the first, for R5)

	await _treeline()
	for edge_side in ["east", "south", "west", "north"]:
		if edge_side == "east" or _wet_spot(edge_side) != Vector3.INF:
			await _beam_host("sea", true, edge_side)
		else:
			print("PERIMETER no open water meets the %s edge (read from the map): no boat to hold there" % edge_side)
	await _beam_host("air", true)

	Rules.set_value(RULE, false)
	await _beam_host("sea", false)
	await _wait(0.5)
	var gone: bool = s["node"] == null and not per.awake
	v = await _drive_over(s)
	_say(gone and v != null and float(v.tyres) == 1.0 and cops.level_of(1) == 0,
		"R5 with the rule off nothing stands (%s) and a car over the place keeps its tyres (%s), its driver at rung %d" % [gone, v.tyres if v else "?", cops.level_of(1)])
	await _out(v)
	var warned_off: int = per.stats["warned"]
	var rushes_off: int = per.stats["rushes"]
	await _go_point(_tree_spot(float(per.tree["rush_at"]) - 10.0))
	await _wait(float(per.tree["after"]) + 2.0)
	_say(per.stats["warned"] == warned_off and per.stats["rushes"] == rushes_off and _kind_near(me.global_position, 200.0) == 0,
		"T7 with the rule off, %.0f m from the edge: %d warnings, %d rushes" % [per.edge_dist(me.global_position), per.stats["warned"] - warned_off, per.stats["rushes"] - rushes_off])
	Rules.set_value(RULE, true)
	_place(home)
	await _wait(1.5)
	_say(not per.awake and s["node"] == null, "R6 back at the spawn with the rule on, it all went and sleeps (awake %s)" % per.awake)
	print("PERIMETER stats %s" % [per.stats])
	_end()


func _guest() -> void:
	var s: Dictionary = {}
	var t := 0.0
	while per.sites.size() < 2 and t < 10.0:
		await _wait(0.5)
		t += 0.5
	if per.sites.size() < 2:
		_say(false, "the guest found the shut roads")
		_end()
		return
	s = per.sites[1]
	await _go_to(s)
	_say(per.awake and s["node"] != null and s["node"].find_child("Barrier", true, false) is StaticBody3D,
		"G1 on the guest's machine the barrier and the strip stand (%.0f m from the edge)" % per.edge_dist(me.global_position))
	var out: Vector3 = s["out"]
	var start: Vector3 = me.global_position + Vector3.UP.cross(out) * 3.5      # beside the guest: it gets in from near it
	start.y = 0.0
	main.rpc_id(1, "request_spawn", CAR, Transform3D(Basis.looking_at(-out, Vector3.UP), main.ground(start) + Vector3.UP * 0.6))
	await _wait(2.0)
	var v: Node3D = null
	for i in 10:
		v = _nearest_car(start)
		if v != null:
			break
		await _wait(0.5)
	if v == null:
		var cars: Array = main.entities.get_children().filter(func(e): return e is VehicleBody3D).map(func(e): return e.global_position.distance_to(start))
		print("PERIMETER guest: no car within 15 m of %s; the player at %s; the cars' distances %s" % [start.snappedf(0.1), me.global_position.snappedf(0.1), cars])
		_say(false, "G2 the guest's car came")
		_end()
		return
	me.pending_vehicle = v
	v.rpc_id(1, "request_enter")
	await _wait(1.5)
	print("PERIMETER guest: in its car %s (driver %d), %.1f m short of the strip" % [me.in_car, int(v.driver_id), -(v.global_position - _at(s)).dot(out)])
	await _push(v, s)
	print("PERIMETER guest: pushed, now %.1f m past the strip" % (v.global_position - _at(s)).dot(out))
	await _wait(2.0)
	var share := float(per.roads["tyres"])
	_say(absf(float(v.tyres) - share) < 0.001 and _wheel_grip(v) < share + 0.01,
		"G2 its own car's tyres were crippled on its machine: %s of their grip, its wheels hold %.2f at most" % [v.tyres, _wheel_grip(v)])
	_say(int(cops._own_level) >= 3, "G3 its rung reached it: %d" % cops._own_level)
	if me.in_car:
		me._use()
	await _wait(1.0)
	var warned: int = per.stats["warned"]
	await _go_point(_tree_spot(float(per.tree["warn_at"]) - 10.0) + _along_side(-300.0))
	await _wait(1.0)
	_say(per.stats["warned"] > warned and per.said == str(per.tree["warning"]),
		"G4 the guest is warned on its own machine (%d), \"%s\"" % [per.stats["warned"] - warned, per.said])
	var past: Vector3 = _tree_spot(float(per.tree["rush_at"]) - 10.0) + _along_side(-300.0)
	_place(past)
	var seen := 0
	t = 0.0
	while t < 15.0 and seen < int(per.tree["count"]):
		await _wait(0.2)
		t += 0.2
		seen = _kind_near(me.global_position, 80.0)
	_say(seen == int(per.tree["count"]), "G5 on the guest's machine %d came out of the trees (%.0f m from the edge)" % [seen, per.edge_dist(me.global_position)])
	_place(_tree_spot(float(per.tree["back_at"]) + 10.0) + _along_side(-300.0))
	t = 0.0
	while t < 15.0 and _kind_near(past, 300.0) > 0:
		await _wait(0.25)
		t += 0.25
	_say(seen > 0 and _kind_near(past, 300.0) == 0 and not me.dead, "G6 back inside, alive (%s), they are gone from its machine (%d left)" % [not me.dead, _kind_near(past, 300.0)])
	await _beam_guest()
	_end()


## Piece 3, the beam, a guest's own boat: it drives out at the shore, the throttle held all the while.
##   G7 on its machine the ship, the beam and the hum are shown over its boat;                  (=beam, =hum)
##   G8 its boat, which it predicts, is drawn back in "pull" metres from where it was locked.     (=pull)
func _beam_guest() -> void:
	var bm: Dictionary = per.beam
	var side := "south"      # (the lake's edge, where the water was not held before Iteration 1052; the east, if no water meets it)
	if _wet_spot(side) == Vector3.INF:
		side = "east"
	var out: Vector3 = _side_out(side)
	var spot: Vector3 = _wet_spot(side)
	if spot == Vector3.INF:
		_say(false, "G7 open water meets the %s edge" % side)
		return
	await _go_point(spot)
	var wet: Vector3 = Buoyancy.find_water(main.city, spot, 1.2)
	if wet == Vector3.INF:
		_say(false, "G7 the shore has water near %s" % spot.snappedf(1.0))
		return
	main.rpc_id(1, "request_spawn", BOAT, Transform3D(Basis.looking_at(-out, Vector3.UP), wet))
	await _wait(2.0)
	var v: Node3D = null
	for i in 10:
		v = _nearest_car(wet)
		if v != null:
			break
		await _wait(0.5)
	if v == null:
		_say(false, "G7 the guest's boat came")
		return
	me.pending_vehicle = v
	v.rpc_id(1, "request_enter")
	await _wait(1.5)
	var shown: int = per.beam_seen["shown"]
	var path := str(v.get_path())
	Input.action_press("drive_fwd")
	var t := 0.0
	while t < 40.0 and not per.held.has(path):
		await _wait(0.1)
		t += 0.1
	var locked_in: float = per.edge_dist(v.global_position)
	var at: Vector3 = v.global_position
	await _wait(0.5)
	var show = per._shows.get(path)
	var hum: AudioStreamPlayer3D = show.get_node_or_null("Hum") if show != null and is_instance_valid(show) else null
	_say(per.held.has(path) and per.beam_seen["shown"] > shown and show.get_node_or_null("Beam") != null and hum != null and hum.stream != null and hum.playing,
		"G7 its boat (driving %s) at the %s edge locked %.1f m from it; on its machine the ship, the beam and the hum (%s)" % [me.in_car, side, locked_in, hum != null and hum.stream != null and hum.playing])
	while t < 60.0 and per.held.has(path):
		await _wait(0.25)
		t += 0.25
	Input.action_release("drive_fwd")
	await _wait(1.0)
	var back := Vector2(v.global_position.x - at.x, v.global_position.z - at.z).length()
	_say(per.held.is_empty() and per.edge_dist(v.global_position) > locked_in + float(bm["pull"]) * 0.9 and not is_instance_valid(show),
		"G8 its own boat, throttle open, was drawn %.0f m back in (%.0f m from the edge), the ship gone (%s)" % [back, per.edge_dist(v.global_position), not is_instance_valid(show)])
	if me.in_car:
		me._use()


## Piece 3, the beam, on the host: a craft of the kind driven out over its first stretch of edge.
##   B1 (sea) / C1 (air) it is locked within lock_at;                                     (=beam)
##   B2 / C2 the ship, the beam and the hum are there, over it;                           (=hum)
##   B3 / C3 it is drawn "pull" metres back in (the aircraft at the height it was locked) and let go, the ship gone;  (=pull)
##   B4 with the rule off, a boat driven out to 5 m from the edge is not locked.          (=rule)
func _beam_host(kind: String, rule_on: bool, side := "east") -> void:
	var bm: Dictionary = per.beam
	var st: Dictionary = bm["kinds"][kind]["stretches"][0]
	if kind == "sea":
		st = {"side": side, "from": 0.0, "to": 0.0}
	var out: Vector3 = _side_out(str(st["side"]))
	var spot: Vector3 = _side_spot(st, float(bm["lock_at"]) + 45.0)
	if kind == "air":
		var mid := (float(st["from"]) + float(st["to"])) * 0.5
		spot = _side_spot(st, float(bm["lock_at"]) + 45.0) + _along_side_of(str(st["side"]), 2500.0 - mid)
	if kind == "sea":
		spot = _wet_spot(side)       # (read from the map: where the water meets this edge, not a number written here)
		print("PERIMETER the %s edge: open water found at %s" % [side, spot.snappedf(1.0)])
		if spot == Vector3.INF:
			_say(false, "B1 open water meets the %s edge" % side)
			return
	await _go_point(spot)
	var at: Vector3
	if kind == "sea":
		at = Buoyancy.find_water(main.city, spot, 1.2)
		if at == Vector3.INF:
			_say(false, "B1 the %s shore has water near %s" % [side, spot.snappedf(1.0)])
			return
	else:
		at = main.ground(spot) + Vector3.UP * 60.0
	var v: Node3D = main.spawn_entity({"id": BOAT if kind == "sea" else HELI, "xform": Transform3D(Basis.looking_at(-out, Vector3.UP), at), "transient": true})
	await _wait(1.0)
	me.pending_vehicle = v
	v.request_enter()
	await _wait(1.0)
	var path := str(v.get_path())
	var locked: int = int(per.stats.get("locked", 0))
	var shown: int = per.beam_seen["shown"]
	var b := ("B-" + side + " " if side != "east" else "B") if kind == "sea" else "C"
	var y0: float = v.global_position.y
	var t := 0.0
	var stop := 5.0 if not rule_on else -INF
	while t < 30.0 and not per.held.has(path) and per.edge_dist(v.global_position) > stop:
		v.linear_velocity = Vector3(out.x * 12.0, v.linear_velocity.y if kind == "sea" else (y0 - v.global_position.y), out.z * 12.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var locked_in: float = per.edge_dist(v.global_position)
	var from: Vector3 = v.global_position
	if not rule_on:
		await _wait(1.0)
		_say(not per.held.has(path) and int(per.stats.get("locked", 0)) == locked and per.beam_seen["shown"] == shown,
			"B4 with the rule off, the boat %.1f m from the edge is not locked (%d locks, %d shown)" % [per.edge_dist(v.global_position), int(per.stats.get("locked", 0)) - locked, per.beam_seen["shown"] - shown])
		await _out(v)
		return
	await _wait(0.3)
	_say(per.held.has(path) and locked_in <= float(bm["lock_at"]) + 0.5 and locked_in > 0.0, "%s1 the %s locked %.1f m from the edge (lock_at %.0f)" % [b, kind, locked_in, float(bm["lock_at"])])
	var show = per._shows.get(path)
	var hum: AudioStreamPlayer3D = show.get_node_or_null("Hum") if show != null and is_instance_valid(show) else null
	_say(show != null and show.get_node_or_null("Ship") != null and show.get_node_or_null("Beam") != null and hum != null and hum.stream != null and hum.playing,
		"%s2 the ship, its beam and its hum over it (sound %s)" % [b, hum != null and hum.stream != null and hum.playing])
	t = 0.0
	while t < float(bm["most"]) + 5.0 and per.held.has(path):
		v.linear_velocity += Vector3(out.x, 0.0, out.z) * 0.5          # (its engine still pulling out)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	await _wait(0.5)
	var back := Vector2(v.global_position.x - from.x, v.global_position.z - from.z).length()
	var high := v.global_position.y - from.y
	_say(not per.held.has(path) and absf(back - float(bm["pull"])) < float(bm["let_go"]) + 6.0 and t < float(bm["most"]) and not is_instance_valid(show)
			and (kind == "sea" or absf(high) < 5.0),
		"%s3 drawn %.0f m back in (pull %.0f) in %.1f s, %+.1f m in height, let go, the ship gone (%s)" % [b, back, float(bm["pull"]), t, high, not is_instance_valid(show)])
	await _out(v)


## Where open water meets a side of the map, read from the map itself: along the side, 60 m in from it, every 100 m, the middle of
## the longest run that is 1.2 m deep or more (INF when no water meets that side). The corners' last 1000 m are left out: a boat there is
## at two edges at once.
func _wet_spot(side: String) -> Vector3:
	var depth := float(per.beam["lock_at"]) + 45.0
	var best := Vector3.INF
	var best_n := 0
	var run: Array = []
	var m := -9500.0
	while m <= 9500.0:
		var p := _side_spot({"side": side, "from": m, "to": m}, depth)
		var w: Vector2 = Buoyancy.water(main.city, p.x, p.z)
		if w.x - w.y >= 1.2:
			run.append(p)
			if run.size() > best_n:
				best_n = run.size()
				best = run[run.size() / 2]
		else:
			run = []
		m += 100.0
	return best


## The way out of the map from a side, flat.
func _side_out(side: String) -> Vector3:
	match side:
		"north":
			return Vector3.FORWARD
		"south":
			return Vector3.BACK
		"west":
			return Vector3.LEFT
	return Vector3.RIGHT


## The middle of a stretch of edge, `depth` metres in from its side (flat).
func _side_spot(st: Dictionary, depth: float) -> Vector3:
	var mid := (float(st["from"]) + float(st["to"])) * 0.5
	match str(st["side"]):
		"north":
			return Vector3(mid, 0.0, per.edge.position.y + depth)
		"south":
			return Vector3(mid, 0.0, per.edge.end.y - depth)
		"west":
			return Vector3(per.edge.position.x + depth, 0.0, mid)
	return Vector3(per.edge.end.x - depth, 0.0, mid)


func _along_side_of(side: String, m: float) -> Vector3:
	return Vector3(m, 0.0, 0.0) if side == "north" or side == "south" else Vector3(0.0, 0.0, m)


## Piece 2, the treeline: the host alone.
func _treeline() -> void:
	var tw: Dictionary = per.tree
	var warned: int = per.stats["warned"]
	await _go_point(_tree_spot(float(tw["back_at"]) + 3.0))
	await _wait(1.0)
	print("PERIMETER treeline: the ground at %s is at %.1f m (water %.1f)" % [me.global_position.snappedf(0.1), me.global_position.y, float(main.map.get("water_level", 0.0))])
	_say(per.awake and per.stats["warned"] == warned and per.rushes.is_empty(), "T1 just inside (%.0f m from the edge) nobody is warned (%d) and nobody comes" % [per.edge_dist(me.global_position), per.stats["warned"] - warned])
	_place(_tree_spot(float(tw["warn_at"]) - 10.0))
	await _wait(1.5)
	_say(per.stats["warned"] > warned and per.said == str(tw["warning"]) and per.rushes.is_empty(),
		"T2 at %.0f m the warning is shown (%d): \"%s\"; nobody comes yet (%d)" % [per.edge_dist(me.global_position), per.stats["warned"] - warned, per.said, per.rushes.size()])
	var t0 := Time.get_ticks_msec()
	_place(_tree_spot(float(tw["rush_at"]) - 10.0))
	var t := 0.0
	while t < float(tw["after"]) + 5.0 and not per.rushes.has(1):
		await _wait(0.1)
		t += 0.1
	var sent: Array = per.rushes.get(1, [])
	var mine := sent.filter(func(o): return is_instance_valid(o) and str(o.def_id) == str(tw["npc"]) and int(o.foe) == 1 and per.tree_where(o.global_position).get("in", INF) < per.tree_where(me.global_position).get("in", -INF))
	_say(sent.size() == int(tw["count"]) and mine.size() == sent.size(), "T3 %.1f s past rush_at, %d came out of the trees (%d of the kind, between the player and the edge, after the player)" % [(Time.get_ticks_msec() - t0) / 1000.0, sent.size(), mine.size()])
	t = 0.0
	while t < 30.0 and not me.dead:
		await _wait(0.1)
		t += 0.1
	_say(me.dead, "T4 they killed the player in %.1f s (dead %s)" % [(Time.get_ticks_msec() - t0) / 1000.0, me.dead])
	await _wait(0.5)
	_say(not per.rushes.has(1) and sent.all(func(o): return not is_instance_valid(o) or o.is_queued_for_deletion()), "T5 dead, they were called off (%d of %d still stand)" % [sent.filter(func(o): return is_instance_valid(o) and not o.is_queued_for_deletion()).size(), sent.size()])
	t = 0.0
	while t < 15.0 and me.dead:
		await _wait(0.25)
		t += 0.25
	await _go_point(_tree_spot(float(tw["rush_at"]) - 10.0))
	t = 0.0
	while t < float(tw["after"]) + 5.0 and not per.rushes.has(1):
		await _wait(0.1)
		t += 0.1
	sent = per.rushes.get(1, [])
	_place(_tree_spot(float(tw["back_at"]) + 5.0))
	await _wait(0.5)
	_say(sent.size() > 0 and not per.rushes.has(1) and not me.dead and sent.all(func(o): return not is_instance_valid(o) or o.is_queued_for_deletion()),
		"T6 they came again (%d) and the player walked back inside alive (%s): called off (%s)" % [sent.size(), not me.dead, not per.rushes.has(1)])


## The middle of the first stretch of treeline, `depth` metres in from its side (flat).
func _tree_spot(depth: float) -> Vector3:
	var st: Dictionary = per.tree["stretches"][0]
	var mid := (float(st["from"]) + float(st["to"])) * 0.5
	match str(st["side"]):
		"north":
			return Vector3(mid, 0.0, per.edge.position.y + depth)
		"south":
			return Vector3(mid, 0.0, per.edge.end.y - depth)
		"west":
			return Vector3(per.edge.position.x + depth, 0.0, mid)
	return Vector3(per.edge.end.x - depth, 0.0, mid)


## Metres along the first stretch's side (the guest's half is kept apart from the host's).
func _along_side(m: float) -> Vector3:
	var side := str(per.tree["stretches"][0]["side"])
	return Vector3(m, 0.0, 0.0) if side == "north" or side == "south" else Vector3(0.0, 0.0, m)


## How many of the treeline's kind stand within `r` of `at`, on this machine.
func _kind_near(at: Vector3, r: float) -> int:
	return main.entities.get_children().filter(func(e): return str(e.get("def_id")) == str(per.tree["npc"]) and not e.is_queued_for_deletion() and e.global_position.distance_to(at) < r).size()


## The player to a place, until the ground there is made.
func _go_point(at: Vector3) -> void:
	_place(at)
	var t := 0.0
	while t < 60.0 and not main.city.ground_ready(at):
		await _wait(0.5)
		t += 0.5
	_place(at)
	await _wait(1.5)


## The player to the shut road's inside, standing, until the ground there is made.
func _go_to(s: Dictionary) -> void:
	var at: Vector3 = _at(s) - Vector3(s["out"]) * 15.0        # 115 m from the edge: within "near" (120)
	_place(at)
	var t := 0.0
	while t < 60.0 and not main.city.ground_ready(at):
		await _wait(0.5)
		t += 0.5
	_place(at)
	await _wait(1.5)


## Where a shut road's strip is, on the flat (its height is found when it is made).
func _at(s: Dictionary) -> Vector3:
	var at: Vector3 = s["at"]
	return Vector3(at.x, 0.0, at.z)


func _place(at: Vector3) -> void:
	if not multiplayer.is_server():
		main.rpc_id(1, "request_teleport", at.x, at.z)       # a guest asks the host, as from the map
		return
	me.velocity = Vector3.ZERO
	me.global_position = main.ground(Vector3(at.x, 0.0, at.z)) + Vector3.UP * 0.3


## Host: a car 25 m inside the strip, the player at its wheel, pushed out over it.
func _drive_over(s: Dictionary) -> Node3D:
	var out: Vector3 = s["out"]
	var start: Vector3 = _at(s) - out * 25.0
	_place(start + Vector3.UP.cross(out) * 4.0)          # beside it, not under it
	await _wait(0.5)
	var v: Node3D = main.spawn_entity({"id": CAR, "xform": Transform3D(Basis.looking_at(-out, Vector3.UP), main.ground(start) + Vector3.UP * 0.6), "transient": true})
	await _wait(1.0)
	me.pending_vehicle = v
	v.request_enter()
	await _wait(1.0)
	await _push(v, s)
	return v


func _push(v: Node3D, s: Dictionary) -> void:
	var out: Vector3 = s["out"]
	if not multiplayer.is_server():          # a guest's car is its own to move: it drives it, as a player does
		Input.action_press("drive_fwd")
		for i in 600:
			if (v.global_position - _at(s)).dot(out) > 4.0:
				break
			await get_tree().physics_frame
		Input.action_release("drive_fwd")
		Input.action_press("drive_back")
		await _wait(1.0)
		Input.action_release("drive_back")
		return
	for i in 150:                 # 2.5 s at 18 m/s: over the strip, short of the barrier
		var along: float = (v.global_position - _at(s)).dot(out)
		if along > 6.0:
			v.linear_velocity = Vector3(0.0, v.linear_velocity.y, 0.0)
			break
		v.linear_velocity = Vector3(out.x * 18.0, v.linear_velocity.y, out.z * 18.0)
		await get_tree().physics_frame
	await _wait(0.6)


func _out(v: Node3D) -> void:
	if me.in_car:
		me._use()
	await _wait(0.6)
	if is_instance_valid(v):
		v.queue_free()
	await _wait(0.3)


func _nearest_car(at: Vector3) -> Node3D:
	var best: Node3D = null
	for e in main.entities.get_children():
		if e is VehicleBody3D and (best == null or e.global_position.distance_to(at) < best.global_position.distance_to(at)):
			best = e
	return best if best != null and Vector2(best.global_position.x - at.x, best.global_position.z - at.z).length() < 15.0 else null


func _wheel_grip(v: Node3D) -> float:
	if v == null:
		return -1.0
	var most := 0.0
	for w in v.find_children("*", "VehicleWheel3D", true, false):
		most = maxf(most, (w as VehicleWheel3D).wheel_friction_slip / float(w.get_meta("grip", 2.6)))      # the share its wheels hold
	return most


func _say(ok: bool, what: String) -> void:
	print("PERIMETER%s %s: %s" % ["" if multiplayer.is_server() else " guest", "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("PERIMETER%s: %s" % ["" if multiplayer.is_server() else " guest", "PASS" if failed == 0 else "FAIL"])
	await _wait(1.0)
	get_tree().quit(0 if failed == 0 else 1)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
