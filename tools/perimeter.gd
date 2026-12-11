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
## Ends with PERIMETER: PASS or FAIL (host), PERIMETER guest: PASS or FAIL (guest).

const RULE := "base:perimeter"
const CAR := "base:sedan"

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
		Rules.set_value("base:teleport", true)         # (a guest is moved to the edge as from the big map)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	per = Hooks.get_node("base_perimeter")
	cops = Hooks.get_node("base_police")
	await _wait(2.0)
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
		await _wait(8.0)          # the guest's own verdicts
		cops._forget(gid)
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

	Rules.set_value(RULE, false)
	await _wait(0.5)
	var gone: bool = s["node"] == null and not per.awake
	v = await _drive_over(s)
	_say(gone and v != null and float(v.tyres) == 1.0 and cops.level_of(1) == 0,
		"R5 with the rule off nothing stands (%s) and a car over the place keeps its tyres (%s), its driver at rung %d" % [gone, v.tyres if v else "?", cops.level_of(1)])
	await _out(v)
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
	_end()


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
