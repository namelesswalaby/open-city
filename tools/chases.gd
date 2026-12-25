extends Node
## Check: the police chase other people too (item 303, part 2; mods/base/scripts/chases.gd).
##   godot --headless --path . -- --host --chases=car       a traffic car: the data's timer starts a chase of it,
##                                                          the police car comes in behind, siren going, follows it
##                                                          down the runway, and at the end stops it and arrests
##                                                          (an officer out beside it); a second gets away
##   godot --headless --path . -- --host --chases=runner    a person on foot: they run, the car comes after them,
##                                                          and at the end they are taken down and held
##   godot --headless --path . -- --host --chases=take      the player takes the police car (in the middle of the chase, after
##                                                          an arrest, after an escape) and rides in it as it is wrecked:
##                                                          it is never taken from them, and nothing else steers it
##   godot --headless --path . -- --host --chases=guest     with   -- --join=127.0.0.1 --chases=guest   beside it: a
##                                                          guest takes it, drives it and leaves it; both still see it
##   godot --headless --path . -- --host --chases=after     what a player's taking leaves behind: a police car taken and left
##                                                          far off is kept (not one put on in passing), a stand-down does not
##                                                          clear it away, an arrested driver's car taken is not freed, and a
##                                                          quarry pulling over when the police car is taken drives on
## Made faults: --chases-break=still (the police car never moves: "follows" must FAIL), --chases-break=take (the chase
## frees a car a player is driving, as it did until 2026-12-24: "take" and "guest" must FAIL).
## Prints one CHASES line per verdict and ends with CHASES <PART>: PASS or FAIL (the guest, CHASES GUEST guest:), and
## exits 1 on a FAIL.

const ROAD_Z := -400.0      # the airport's runway (tools/alive.gd)
const RUNWAY_WEST := 1262.0
const FAR := 600.0          # far enough that the square a car stands in is put away (core/city.gd _stash)

var main: Node
var me: Node3D
var part := ""
var failed := 0
var chases: Node
var put_out := 0            # every "driver_put_out" there has been
var car_of_chase: Node3D


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--chases="):
			part = arg.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if part == "guest" and not multiplayer.is_server():
		chases = Hooks.get_node_or_null("base_chases")
		await _the_guest()
		return
	Hooks.on("driver_put_out", func(_info): put_out += 1)
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	chases = Hooks.get_node_or_null("base_chases")
	if chases == null:
		_say(false, "the chases script is loaded (base_chases)")
	else:
		chases.conf["first_after"] = 9999.0       # nothing starts by itself until a part says so
		chases._next = 9999.0
		me.position = main.ground(Vector3(RUNWAY_WEST, 1.0, ROAD_Z - 14.0))
		await _wait(2.5)                          # the airport is built round the player
		match part:
			"car":
				await _car()
			"runner":
				await _runner()
			"take":
				await _take()
			"after":
				await _after()
			"guest":
				await _host_of_guest()
			_:
				_say(false, "a part this tool knows (car, runner, take, after, guest), not '%s'" % part)
	print("CHASES %s: %s" % [part.to_upper(), "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly(0 if failed == 0 else 1)


func _say(ok: bool, what: String) -> void:
	print("CHASES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _drive_on(v: Node, seconds: float, speed: float) -> void:
	var t := 0.0
	while t < seconds and is_instance_valid(v):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var ahead := Vector3(v.global_position.x + 40.0, v.global_position.y, ROAD_Z)      # keep along the runway, eastward
		var local: Vector3 = v.global_transform.affine_inverse() * ahead
		v.in_steer = clampf(atan2(local.x, local.z) * 1.6, -1.0, 1.0)
		v.in_throttle = 1.0 if v.linear_velocity.length() < speed else 0.0
		v.in_brake = 0.0


func _car() -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	var at: Vector3 = main.ground(Vector3(RUNWAY_WEST + 80.0, 0.6, ROAD_Z))
	var v: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), at), "transient": true})
	await _wait(0.6)
	if v == null or amb == null:
		_say(false, "a traffic car was put on (%s) and the traffic script is there (%s)" % [v != null, amb != null])
		return
	v.autopilot = true
	var c: Dictionary = {"node": v, "a": Vector2i(0, 0), "b": Vector2i(1, 0), "next": Vector2i(2, 0), "from": v.global_position, "born": Time.get_ticks_msec(),
			"wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
	c.merge(amb._new_driver(v), true)
	amb.cars.append(c)
	var pace := float(c["speed"])
	# (1) the data's timer: every, near and runner_share decide; with every 0.5 s it starts at once.
	chases.conf["every"] = [0.5, 0.5]
	chases.conf["near"] = [0.0, 300.0]
	chases.conf["runner_share"] = 0.0
	chases._next = 0.3
	var t := 0.0
	while t < 3.0 and chases.chases.is_empty():
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	chases._next = 9999.0
	if chases.chases.is_empty():
		_say(false, "the data's timer starts a chase of a traffic car near the player (stats %s)" % [chases.stats])
		return
	var ch: Dictionary = chases.chases[0]
	var car: Node3D = ch["car"]
	var gap0: float = car.global_position.distance_to(v.global_position)
	_say(ch["quarry"] == v and car.siren and gap0 < float(chases.conf["behind"]) + 6.0,
		"the data's timer starts a chase of the traffic car: a police car %.1f m behind it, siren %s" % [gap0, car.siren])
	_say(bool(c.get("flee", false)) and float(c["speed"]) > pace * 1.3,
		"the quarry flees: it runs the lights and drives at %.2f of its pace" % [float(c["speed"]) / maxf(pace, 0.01)])
	amb.cars.erase(c)          # (from here the test drives it, straight down the runway)
	var car_from: Vector3 = car.global_position
	await _drive_on(v, 9.0, 13.0)
	var moved: float = car.global_position.distance_to(car_from)
	var gap: float = car.global_position.distance_to(v.global_position)
	_say(moved > 40.0 and gap < 40.0, "the police car follows it (moved %.1f m, %.1f m behind it now)" % [moved, gap])
	# (2) the end: an arrest. The quarry pulls over, an officer gets out beside it.
	chases.conf["arrest_share"] = 1.0
	ch["lasts"] = float(ch["t"])
	t = 0.0
	while t < 12.0 and ch["state"] != "done":
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var o = ch.get("officer")
	_say(ch["how"] == "arrest" and is_instance_valid(o) and (o as Node3D).global_position.distance_to(v.global_position) < 8.0 and v.linear_velocity.length() < 1.5,
		"at its end it is pulled over and arrested: %s, an officer beside it %s (%.1f m off), it stands (%.1f m/s), in %.1f s" % [ch["how"], is_instance_valid(o), (o as Node3D).global_position.distance_to(v.global_position) if is_instance_valid(o) else -1.0, v.linear_velocity.length(), t])
	# (3) another gets away: the police car gives up, its siren off.
	var v2: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(Vector3(RUNWAY_WEST + 200.0, 0.6, ROAD_Z))), "transient": true})
	await _wait(0.6)
	v2.autopilot = true
	var began: bool = chases.start_on(v2, "car")
	var ch2: Dictionary = chases.chases[-1] if began else {}
	chases.conf["arrest_share"] = 0.0
	if began:
		ch2["lasts"] = 0.5
		await _wait(4.5)
	_say(began and ch2["how"] == "escape" and not (ch2["car"] as Node).siren and int(chases.stats["escapes"]) >= 1,
		"another gets away: the police car stops, its siren off (%s)" % [ch2.get("how", "not begun")])


func _runner() -> void:
	var at: Vector3 = main.ground(Vector3(RUNWAY_WEST + 70.0, 1.0, ROAD_Z))
	var n: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, -PI * 0.5), at), "path": [at], "transient": true, "armed": false})
	await _wait(1.0)
	if n == null:
		_say(false, "a person was put on")
		return
	var began: bool = chases.start_on(n, "runner")
	if not began:
		_say(false, "a chase of a person on foot begins (stats %s)" % [chases.stats])
		return
	var ch: Dictionary = chases.chases[-1]
	var car: Node3D = ch["car"]
	_say(car.siren and n.scared > 0.0, "a police car comes after somebody on foot, siren %s; they run (%.1f s)" % [car.siren, n.scared])
	var n_from: Vector3 = n.global_position
	var car_from: Vector3 = car.global_position
	await _wait(6.0)
	var ran: float = n.global_position.distance_to(n_from)
	var moved: float = car.global_position.distance_to(car_from)
	_say(ran > 8.0 and moved > 8.0, "they run and the police car follows (they ran %.1f m, it moved %.1f m, %.1f m apart)" % [ran, moved, car.global_position.distance_to(n.global_position)])
	chases.conf["arrest_share"] = 1.0
	ch["lasts"] = float(ch["t"])
	var t := 0.0
	while t < 20.0 and ch["state"] != "done":
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	_say(ch["how"] == "arrest" and is_instance_valid(ch.get("officer")) and is_instance_valid(n) and n.knocked > 0.0,
		"at its end they are caught and held down, an officer beside them (%s in %.1f s)" % [ch["how"], t])


## Still in the world (the old fault: freed from under the player).
func _there(n) -> bool:
	return is_instance_valid(n) and not n.is_queued_for_deletion()


## A chase of a standing car at `x` along the runway, the player beside the road: the chase's record, or {}.
func _a_chase(x: float) -> Dictionary:
	me.global_position = main.ground(Vector3(x, 1.0, ROAD_Z - 14.0)) + Vector3.UP * 0.2
	await _wait(0.8)
	var v: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(Vector3(x + 60.0, 0.6, ROAD_Z))), "transient": true})
	await _wait(0.6)
	v.autopilot = true
	if not chases.start_on(v, "car"):
		_say(false, "a chase begins at %.0f (stats %s)" % [x, chases.stats])
		return {}
	var ch: Dictionary = chases.chases[-1]
	ch["lasts"] = 999.0
	return ch


## Gets the player in at the wheel, from beside it.
func _take_it(car: Node3D) -> void:
	me.global_position = car.global_transform * Vector3(2.2, 0.4, 0.0)
	me.pending_vehicle = car
	car.request_enter()
	await _wait(0.3)


## Drives with the pedals and wheel held for `seconds`: how many steps anything else had them, and how far it went.
func _drive_it(car, seconds: float, held: Vector3) -> Dictionary:
	var from: Vector3 = car.global_position if _there(car) else Vector3.ZERO
	me.auto_drive = held
	var steps := 0
	var fought := 0
	var far := 0.0
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if not _there(car):
			break
		far = maxf(far, car.global_position.distance_to(from))
		if t < 0.2:
			continue
		steps += 1
		if absf(car.in_throttle - held.x) > 0.02 or absf(car.in_steer - held.y) > 0.02 or absf(car.in_brake - held.z) > 0.02:
			fought += 1
	me.auto_drive = null
	return {"steps": steps, "fought": fought, "far": far}


## A police car standing within a few metres of `at`, or null.
func _parked(at: Vector3) -> Node3D:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if _there(v) and v.def_id == str(chases.conf["vehicle"]) and v.global_position.distance_to(at) < 5.0:
			return v
	return null


## Out of it, so far off that its square is put away and the chase would clear up after itself, and back again:
## where it was left, and whether a police car stands there.
func _leave_it(car) -> Dictionary:
	if not _there(car):
		return {"at": Vector3.ZERO, "found": false}
	await _drive_it(car, 1.5, Vector3(0.0, 0.0, 1.0))
	me._use()
	await _wait(0.5)
	var at: Vector3 = car.global_position
	me.global_position = main.ground(at + Vector3(-FAR, 1.0, 0.0)) + Vector3.UP * 0.2
	await _wait(4.0)
	me.global_position = main.ground(at + Vector3(0.0, 1.0, -14.0)) + Vector3.UP * 0.2
	await _wait(4.0)
	return {"at": at, "found": _parked(at) != null}


func _take() -> void:
	Rules.set_value("base:police", 0)          # (no units come for the theft: only the chase is here)
	chases.conf["stays"] = 1.0
	chases.conf["gone"] = 120.0

	# (1) in the middle of the chase
	var ch: Dictionary = await _a_chase(RUNWAY_WEST + 20.0)
	if ch.is_empty():
		return
	var car = ch["car"]
	await _wait(1.0)
	await _take_it(car)
	var took: bool = me.in_car and me.vehicle == car
	var got: Dictionary = await _drive_it(car, 4.0, Vector3(0.6, 0.3, 0.0))
	_say(took and _there(car) and me.in_car and not chases.chases.has(ch),
		"taken in the middle of the chase: in (%s), the car still there after 4 s of driving (%s), still in it (%s), the chase has let it go (%s)" % [took, _there(car), me.in_car, not chases.chases.has(ch)])
	_say(_there(car) and got["steps"] > 100 and got["fought"] == 0 and got["far"] > 8.0,
		"nothing else works the pedals or the wheel (%d of %d steps), and it goes where it is driven (%.1f m)" % [got["fought"], got["steps"], got["far"]])
	var left: Dictionary = await _leave_it(car)
	_say(left["found"], "left, the player far off and back again: the car is where it was left (%s)" % [left["found"]])
	await _clear()

	# (2) after an arrest: the officer is out, so the seat is empty
	ch = await _a_chase(RUNWAY_WEST + 20.0)
	if ch.is_empty():
		return
	car = ch["car"]
	var quarry = ch["quarry"]
	chases.conf["arrest_share"] = 1.0
	ch["lasts"] = float(ch["t"]) + 1.0
	await _until(func(): return ch["state"] == "done", 20.0)
	var officer = ch["officer"]
	var events := put_out
	var seen: int = car.driver_seen()["who"] if _there(car) else 99
	await _wait(0.5)
	await _take_it(car)
	got = await _drive_it(car, 2.0, Vector3(0.5, -0.3, 0.0))
	_say(ch["how"] == "arrest" and seen == -1 and put_out == events and _there(car) and me.in_car and got["fought"] == 0,
		"taken after an arrest (%s): nobody shown at the wheel (seen %d, -1 wanted), nobody thrown out (%d), the car still there (%s), nothing fighting the driver (%d)" % [ch["how"], seen, put_out - events, _there(car), got["fought"]])
	_say(_there(officer) and _there(quarry), "while the player is near, the officer (%s) and the one arrested (%s) stay" % [_there(officer), _there(quarry)])
	left = await _leave_it(car)
	_say(left["found"] and not _there(officer) and not _there(quarry) and not chases.chases.has(ch),
		"with the player far off, the officer and the one arrested are cleared away (%s, %s) and the car is not (%s)" % [not _there(officer), not _there(quarry), left["found"]])
	await _clear()

	# (3) after it got away: the police car stands, its officers still aboard
	ch = await _a_chase(RUNWAY_WEST + 20.0)
	if ch.is_empty():
		return
	car = ch["car"]
	chases.conf["arrest_share"] = 0.0
	ch["lasts"] = float(ch["t"]) + 1.0
	await _until(func(): return ch["state"] == "done", 20.0)
	await _wait(0.5)
	await _take_it(car)
	got = await _drive_it(car, 2.0, Vector3(0.5, 0.3, 0.0))
	_say(ch["how"] == "escape" and _there(car) and me.in_car and got["fought"] == 0,
		"taken after it gave up (%s): the car still there (%s), in it (%s), nothing fighting the driver (%d)" % [ch["how"], _there(car), me.in_car, got["fought"]])
	left = await _leave_it(car)
	_say(left["found"], "left, the player far off and back again: still there (%s)" % [left["found"]])
	await _clear()

	# (4) riding in it as a passenger when it is wrecked: the chase does not take the wreck from under them
	ch = await _a_chase(RUNWAY_WEST + 20.0)
	if ch.is_empty():
		return
	car = ch["car"]
	await _wait(4.0)
	me.global_position = car.global_transform * Vector3(-2.2, 0.4, 0.0)
	me.pending_ride = car
	car.request_ride()
	await _wait(0.3)
	var aboard: bool = me.in_car and me.riding >= 0
	car.hurt(car.health + 1.0, 0, {})
	await _wait(0.5)
	_say(aboard and _there(car) and not chases.chases.has(ch),
		"a passenger in it as it is wrecked: aboard (%s), the wreck still there (%s), the chase over (%s)" % [aboard, _there(car), not chases.chases.has(ch)])


## Gives a car the traffic's driver, as a car among the traffic has.
func _traffic_drives(amb: Node, v: Node3D) -> void:
	var c: Dictionary = {"node": v, "a": Vector2i(0, 0), "b": Vector2i(1, 0), "next": Vector2i(2, 0), "from": v.global_position, "born": Time.get_ticks_msec(),
			"wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
	c.merge(amb._new_driver(v), true)
	amb.cars.append(c)


func _after() -> void:
	Rules.set_value("base:police", 0)
	chases.conf["stays"] = 1.0
	chases.conf["gone"] = 120.0
	var amb: Node = Hooks.get_node_or_null("base_ambient")

	# (1) a patrol car put on in passing: a player's once taken
	me.global_position = main.ground(Vector3(RUNWAY_WEST + 40.0, 1.0, ROAD_Z - 14.0)) + Vector3.UP * 0.2
	await _wait(0.8)
	var patrol: Node3D = main.spawn_entity({"id": str(chases.conf["vehicle"]), "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(Vector3(RUNWAY_WEST + 40.0, 0.6, ROAD_Z))), "transient": true})
	await _wait(0.6)
	patrol.add_to_group("patrols")
	await _take_it(patrol)
	var took: bool = me.in_car and me.vehicle == patrol
	var marked: bool = patrol.is_in_group("patrols")
	var left: Dictionary = await _leave_it(patrol)
	_say(took and not marked and left["found"], "a police car put on in passing, taken (%s), is no police unit's (%s), and is where it was left after the player has been far off (%s)" % [took, not marked, left["found"]])
	await _clear()

	# (2) a police unit's car, its officers on foot, taken and left: the stand-down does not clear it away
	var police: Node = Hooks.get_node_or_null("base_police")
	var at: Vector3 = main.ground(Vector3(RUNWAY_WEST + 40.0, 0.6, ROAD_Z))
	me.global_position = at + Vector3(0.0, 1.0, -14.0)
	await _wait(0.8)
	var unit: Node3D = main.spawn_entity({"id": str(chases.conf["vehicle"]), "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), at), "transient": true})
	var officer: Node3D = main.spawn_entity({"id": str(chases.conf["npc"]), "xform": Transform3D(Basis(), main.ground(at + Vector3(0.0, 0.0, 30.0))), "transient": true})
	await _wait(0.6)
	unit.autopilot = true
	await _take_it(unit)
	me._use()
	await _wait(0.5)
	var u := {"node": unit, "target": 1, "row": {}, "crew_in": 0, "crew": [officer], "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": 0.0, "met": false}
	police.units.append(u)
	for i in 6:
		police._manage_units(main, 0.0)
	await _wait(0.3)
	_say(_there(unit) and not police.units.has(u), "the police stand down: the car the player took and left is still there (%s), the unit over (%s)" % [_there(unit), not police.units.has(u)])
	if _there(officer):
		officer.queue_free()
	await _clear()

	# (3) after an arrest the player takes the arrested driver's car and drives off in it
	var ch: Dictionary = await _a_chase(RUNWAY_WEST + 20.0)
	if ch.is_empty():
		return
	var quarry: Node3D = ch["quarry"]
	chases.conf["arrest_share"] = 1.0
	ch["lasts"] = float(ch["t"]) + 1.0
	await _until(func(): return ch["state"] == "done", 20.0)
	await _wait(0.5)
	var police_car = ch["car"]
	await _take_it(quarry)
	took = me.in_car and me.vehicle == quarry
	await _drive_it(quarry, 9.0, Vector3(1.0, 0.0, 0.0))
	var away: float = quarry.global_position.distance_to(police_car.global_position) if _there(quarry) and _there(police_car) else -1.0
	await _wait(1.0)
	_say(ch["how"] == "arrest" and took and _there(quarry) and me.in_car and not chases.chases.has(ch),
		"the arrested driver's car taken (%s) and driven off (%.0f m from the police car when last seen): still there (%s), still in it (%s), the chase over (%s)" % [took, away, _there(quarry), me.in_car, not chases.chases.has(ch)])
	left = await _leave_it(quarry) if _there(quarry) else {"at": Vector3.ZERO}
	var kept := false
	if _there(quarry):
		kept = true
	else:
		for v in get_tree().get_nodes_in_group("vehicles"):
			if _there(v) and v.def_id == "base:sedan" and v.global_position.distance_to(left["at"]) < 5.0:
				kept = true
	_say(kept, "left, the player far off and back again: it is where it was left (%s)" % kept)
	await _clear()

	# (4) the police car taken while the quarry is pulling over: the quarry drives on
	me.global_position = main.ground(Vector3(RUNWAY_WEST + 20.0, 1.0, ROAD_Z - 14.0)) + Vector3.UP * 0.2
	await _wait(0.8)
	var v: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(Vector3(RUNWAY_WEST + 80.0, 0.6, ROAD_Z))), "transient": true})
	await _wait(0.6)
	v.autopilot = true
	_traffic_drives(amb, v)
	if not chases.start_on(v, "car"):
		_say(false, "a chase begins of a car among the traffic (stats %s)" % [chases.stats])
		return
	ch = chases.chases[-1]
	car_of_chase = ch["car"]
	chases.conf["arrest_share"] = 1.0
	ch["lasts"] = 0.0
	await _until(func(): return ch["state"] == "stop", 2.0)
	var pulling: bool = ch["state"] == "stop"
	me.global_position = car_of_chase.global_transform * Vector3(2.2, 0.4, 0.0)
	me.pending_vehicle = car_of_chase
	car_of_chase.request_enter()
	await _wait(0.5)
	var back: bool = chases._traffic_of(v) != null
	_say(pulling and me.in_car and _there(v) and back and v.in_brake < 0.99 and not bool(chases._traffic_of(v).get("flee", false) if back else true),
		"the police car taken while the quarry pulls over (%s): the quarry is back among the traffic (%s), not held braked (brake %.2f), and not fleeing" % [pulling, back, v.in_brake if _there(v) else -1.0])


## The chases and every car gone before the next part, and the player on foot.
func _clear() -> void:
	for c in chases.chases.duplicate():
		chases._forget(c)
	for v in get_tree().get_nodes_in_group("vehicles"):
		v.queue_free()
	await _wait(0.5)


func _until(done: Callable, seconds: float) -> void:
	var t := 0.0
	while t < seconds and not done.call():
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _host_of_guest() -> void:
	Rules.set_value("base:police", 0)
	chases.conf["stays"] = 1.0
	chases.conf["gone"] = 120.0
	var guest: Node3D = null
	var waited := 0.0
	while guest == null and waited < 90.0:
		await _wait(0.25)
		waited += 0.25
		for p in main.players.get_children():
			if p != me and p.get("peer_id") != null and int(p.peer_id) != 1:
				guest = p
	_say(guest != null, "a guest joined (%.0f s)" % waited)
	if guest == null:
		return
	var peer := int(guest.peer_id)
	await _wait(1.0)
	guest.teleport.rpc_id(peer, main.ground(Vector3(RUNWAY_WEST + 20.0, 1.0, ROAD_Z - 18.0)) + Vector3.UP * 0.2)
	await _wait(3.0)
	var ch: Dictionary = await _a_chase(RUNWAY_WEST + 20.0)
	if ch.is_empty():
		return
	var car = ch["car"]
	await _wait(4.0)
	guest.teleport.rpc_id(peer, car.global_transform * Vector3(2.2, 0.4, 0.0))
	await _wait(1.5)
	Net.share("chases_car", str(car.name))
	await _until(func(): return not _there(car) or car.driver_id == peer, 10.0)
	var took: bool = _there(car) and car.driver_id == peer
	_say(took, "the guest takes the chase's police car (%s)" % took)
	await _wait(0.7)
	var from: Vector3 = car.global_position if _there(car) else Vector3.ZERO
	var steps := 0
	var fought := 0
	var far := 0.0
	var t := 0.0
	while t < 3.0 and _there(car):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if not _there(car):
			break
		far = maxf(far, car.global_position.distance_to(from))
		steps += 1
		if absf(car.in_throttle - 0.5) > 0.02 or absf(car.in_steer - 0.3) > 0.02 or absf(car.in_brake) > 0.02:
			fought += 1
	_say(_there(car) and car.driver_id == peer and not chases.chases.has(ch) and steps > 100 and fought == 0 and far > 5.0,
		"on the host the guest drives it: still there (%s), the chase has let it go (%s), nothing else on its controls (%d of %d steps), %.1f m" % [_there(car), not chases.chases.has(ch), fought, steps, far])
	await _until(func(): return not _there(car) or car.driver_id == 0, 12.0)
	await _wait(0.5)
	var at := Vector3.ZERO
	var found := false
	if _there(car):
		at = car.global_position
		var off: Vector3 = main.ground(at + Vector3(-FAR, 1.0, 0.0)) + Vector3.UP * 0.2
		guest.teleport.rpc_id(peer, off)
		me.global_position = off + Vector3(0.0, 0.0, 6.0)
		await _wait(4.0)
		guest.teleport.rpc_id(peer, main.ground(at + Vector3(0.0, 1.0, -14.0)) + Vector3.UP * 0.2)
		me.global_position = main.ground(at + Vector3(0.0, 1.0, -20.0)) + Vector3.UP * 0.2
		await _wait(5.0)
		found = _parked(at) != null
	_say(found, "the guest out of it, everyone far off and back: the car is where it was left on the host (%s)" % found)
	Net.share("chases_left", at)
	await _until(func(): return multiplayer.get_peers().is_empty(), 15.0)


func _the_guest() -> void:
	await _until(func(): return Net.shared.has("chases_car"), 150.0)
	var car = null
	for v in get_tree().get_nodes_in_group("vehicles"):
		if str(v.name) == str(Net.shared.get("chases_car", "")):
			car = v
	_say(car != null, "the guest sees the chase's police car")
	if car != null:
		me.pending_vehicle = car
		car.request_enter.rpc_id(1)
		await _until(func(): return me.in_car, 5.0)
		var took: bool = me.in_car
		var from: Vector3 = car.global_position if _there(car) else Vector3.ZERO
		me.auto_drive = Vector3(0.5, 0.3, 0.0)
		await _wait(4.5)
		var far: float = car.global_position.distance_to(from) if _there(car) else -1.0
		_say(took and _there(car) and me.in_car and far > 5.0,
			"the guest is at its wheel (%s) and after 4.5 s of driving it is still there (%s), with them in it (%s), %.1f m on" % [took, _there(car), me.in_car, far])
		me.auto_drive = Vector3(0.0, 0.0, 1.0)
		await _wait(1.5)
		if _there(car):
			me._use()
		me.auto_drive = null
		await _until(func(): return Net.shared.has("chases_left"), 30.0)
		await _wait(0.5)
		var back: bool = Net.shared.has("chases_left") and _parked(Net.shared["chases_left"]) != null
		_say(back, "left, far off and back, the guest sees it where it was left (%s)" % back)
	print("CHASES GUEST guest: %s" % ["PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly(0 if failed == 0 else 1)
