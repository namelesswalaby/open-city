extends Node
## Check: a police car on a chase does not drive into the people who only happen to be on the road (mods/base/scripts/police.gd
## make_way). It used to steer straight at its quarry through whoever was between: "rear end the guy, and continue to drive and
## push him around" (NAM-134, Windows 874).
## On a pad in the air, a unit at three stars coming up at 20 m/s, its quarry 190 m on:
## T1 a car ahead doing 6 m/s, room beside it: not touched, and passed;
## T2 a car standing across its way, room beside it: not touched, and passed;
## T3 a car ahead doing 6 m/s between two walls, no room: not touched, and followed (the unit stays within 25 m behind it);
## T4 somebody on foot standing in its way: not touched, and passed;
## T5 nobody in its way: as quick as the chase speed allows;
## T6 a car standing between two walls with the quarry on foot 22 m beyond it: not touched, and the crew get out, and stay out;
## T7 the same with the quarry 50 m beyond: not touched, and the crew stay in rather than hop out and in;
## T8 a wall ahead and an empty car parked close behind, then 1.8 m behind: it gets out of there all the same, and touches the car
##    at no more than 1.5 m/s;
## T9 stood between two cars with drivers, walls on both sides, for 30 s: it touches neither.
## With --spare-guest and a second copy of the game joined (-- --join=127.0.0.1 --spare-guest): G1 alone, as T4 with the guest,
##    who is not wanted, standing in the way.
## A chase of somebody else (chases.gd), a police car behind a driver of the city's:
## C1 they brake hard for a light from 14 m/s: not touched;
## C2 another car, doing 4 m/s, between the two: not touched, and passed;
## C3 they have pulled over, a car standing between two walls in the way: not touched, and given up, not waited at for ever.
##     godot --headless --path . tools/spare_traffic.tscn -- --host --map=base:city
## Ends with SPARE_TRAFFIC: PASS or FAIL. Made fault: --spare-break=ram (nobody seen, as before) must FAIL.
## --spare-street=SECS: the real streets with their traffic instead, the quarry going along a long road at three stars for that
##    long: how often a unit drove into somebody is printed, and what looking out costs, as numbers, never a verdict.

## --spare-chases=SECS: the same count for the police's chases of other people, one after another in the real traffic.

const ROAD := 220.0
const PAD := Vector3(0, 90, 0)

var main: Node
var cops: Node
var me: Node3D
var failed := 0
var pad := Vector3.ZERO
var rams: Array = []          # [what, closing speed]
var push_steps := 0
var was := {}                 # vehicle -> its velocity the step before
var touching := {}


func _ready() -> void:
	call_deferred("run")


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _say(ok: bool, what: String) -> void:
	print("SPARE_TRAFFIC %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if not multiplayer.is_server():      # the guest: stands in the way until the host is done
		_block(PAD + Vector3(0, -0.5, ROAD * 0.5), Vector3(60, 1, ROAD + 40.0))
		while main.in_game and is_instance_valid(me):
			me.global_position = PAD + Vector3(0, 1.0, 40.0)
			me.velocity = Vector3.ZERO
			await get_tree().physics_frame
		return
	cops = Hooks.get_node("base_police")
	main.debug_menu.god[1] = true
	Rules.set_value("base:time_of_day", 13.0)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--spare-chases="):
			await _others(float(a.get_slice("=", 1)))
			get_tree().quit(0)
			return
		if a.begins_with("--spare-street="):
			await _street(float(a.get_slice("=", 1)))
			get_tree().quit(0)
			return
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	cops._tick = 1e9          # (no other unit is sent, and no route looked for down on the streets)
	await _wait(3.0)
	pad = PAD
	_block(pad + Vector3(0, -0.5, ROAD * 0.5), Vector3(60, 1, ROAD + 40.0))
	var r := {}
	if OS.get_cmdline_user_args().has("--spare-guest"):
		while main.players.get_child_count() < 2:
			await _wait(0.5)
		await _wait(6.0)
		r = await _chase("guest", 0.0, 0.0, false, 190.0)
		_say(r.rams == 0 and r.pushed < 0.3 and r.passed < 20.0 and r.stood, "G1 another player on foot in the way, not wanted: touched %d times (hardest %.1f m/s), passed after %.1f s, they stood there %s" % [r.rams, r.hardest, r.passed, r.stood])
		print("SPARE_TRAFFIC: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit(0 if failed == 0 else 1)
		return
	if OS.get_cmdline_user_args().has("--spare-only=boxed"):
		await _boxed(0.4)
		await _boxed(1.8)
		await _queued()
		get_tree().quit(0)
		return
	r = await _chase("car", 6.0, 0.0, false, 190.0)
	_say(r.rams == 0 and r.pushed < 0.3 and r.passed < 20.0, "T1 a car ahead at 6 m/s: touched %d times (hardest %.1f m/s, pushed for %.1f s), passed after %.1f s" % [r.rams, r.hardest, r.pushed, r.passed])
	r = await _chase("car", 0.0, 90.0, false, 190.0)
	_say(r.rams == 0 and r.pushed < 0.3 and r.passed < 20.0, "T2 a car standing across the way: touched %d times (hardest %.1f m/s, pushed for %.1f s), passed after %.1f s" % [r.rams, r.hardest, r.pushed, r.passed])
	r = await _chase("car", 6.0, 0.0, true, 190.0)
	_say(r.rams == 0 and r.pushed < 0.3 and r.gap < 25.0, "T3 a car ahead at 6 m/s, walls on both sides: touched %d times (hardest %.1f m/s, pushed for %.1f s), %.0f m behind it at the end" % [r.rams, r.hardest, r.pushed, r.gap])
	r = await _chase("person", 0.0, 0.0, false, 190.0)
	_say(r.rams == 0 and r.pushed < 0.3 and r.passed < 20.0, "T4 somebody on foot in the way: touched %d times (hardest %.1f m/s), passed after %.1f s" % [r.rams, r.hardest, r.passed])
	r = await _chase("", 0.0, 0.0, false, 190.0)
	_say(r.passed < 9.0, "T5 nobody in the way: 100 m in %.1f s (within 9)" % r.passed)
	r = await _chase("car", 0.0, 0.0, true, 62.0, true)
	_say(r.rams == 0 and r.pushed < 0.3 and r.out < 16.0 and r.stayed, "T6 a car standing between walls, the quarry 22 m beyond: touched %d times (hardest %.1f m/s, pushed for %.1f s), the crew out after %.1f s, and out still 3 s on %s" % [r.rams, r.hardest, r.pushed, r.out, r.stayed])
	r = await _chase("car", 0.0, 0.0, true, 90.0)
	_say(r.rams == 0 and r.pushed < 0.3 and r.out == INF, "T7 the same, the quarry 50 m beyond: touched %d times, the crew in it %s" % [r.rams, r.out == INF])
	await _boxed(0.4)
	await _boxed(1.8)
	await _queued()
	r = await _after_another(false)
	_say(r.rams == 0 and r.pushed < 0.3 and r.near < 30.0, "C1 a chased driver brakes hard for a light: touched %d times (hardest %.1f m/s, pushed for %.1f s), the police car %.0f m behind" % [r.rams, r.hardest, r.pushed, r.near])
	r = await _after_another(true, true)
	_say(r.rams == 0 and r.pushed < 0.3 and r.ended < 30.0, "C3 a chased driver pulled over, a car standing between walls in the way: touched %d times (hardest %.1f m/s, pushed for %.1f s), over after %.1f s (%s)" % [r.rams, r.hardest, r.pushed, r.ended, r.how])
	r = await _after_another(true)
	_say(r.rams == 0 and r.pushed < 0.3 and r.passed, "C2 another car between the police and a chased driver: touched %d times (hardest %.1f m/s, pushed for %.1f s), passed %s" % [r.rams, r.hardest, r.pushed, r.passed])
	print("SPARE_TRAFFIC: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## The police after a car of the city's on the pad, 14 m/s for 5 s, then standing; or going on, with another car put between.
func _after_another(between: bool, jam := false) -> Dictionary:
	rams.clear()
	touching.clear()
	push_steps = 0
	cops.heat.clear()
	me.global_position = pad + Vector3(20.0, 1.0, 60.0)
	var chases: Node = Hooks.get_node("base_chases")
	chases._next = 1e9
	var q: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), pad + Vector3(0, 0.8, 30.0)), "transient": true})
	q.autopilot = true
	await _wait(0.6)
	var got := {"rams": 0, "hardest": 0.0, "pushed": 0.0, "near": INF, "passed": false, "ended": INF, "how": ""}
	if not chases.start_on(q, "car"):
		return got
	var ch: Dictionary = chases.chases[-1]
	ch["lasts"] = 1e9
	var car: Node3D = ch["car"]
	var o: Node3D = null
	if between:
		o = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), pad + Vector3(0, 0.8, 20.0)), "transient": true})
		o.autopilot = true
	var walls: Array = []
	if jam:
		for side in [1.0, -1.0]:
			walls.append(_block(pad + Vector3(side * 2.6, 1.5, 60.0), Vector3(1, 3, 130)))
		ch["lasts"] = 0.5
		chases.conf["arrest_share"] = 1.0
		q.global_position = pad + Vector3(0, 0.8, 60.0)
		o.global_position = pad + Vector3(0, 0.8, 35.0)
	var t := 0.0
	while t < (40.0 if jam else 14.0) and got.ended == INF and q.global_position.z - pad.z < ROAD - 20.0:
		if ch["state"] == "done":
			got.ended = t
			got.how = ch["how"]
		for x in [[q, 0.0 if jam or (t > 5.0 and not between) else 14.0], [o, 0.0 if jam else 4.0]]:
			if x[0] != null:
				x[0].in_steer = 0.0
				x[0].in_throttle = clampf((x[1] - x[0].linear_velocity.length()) * 0.6, 0.0, 1.0)
				x[0].in_brake = 1.0 if x[1] == 0.0 else 0.0
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		_look([car])
	got.rams = rams.size()
	for x in rams:
		got.hardest = maxf(got.hardest, x[1])
	got.pushed = push_steps * get_physics_process_delta_time()
	got.near = car.global_position.distance_to(q.global_position)
	got.passed = o != null and car.global_position.z > o.global_position.z + 3.0
	chases.chases.clear()
	for n in [car, q, o] + walls:
		if is_instance_valid(n):
			n.queue_free()
	await _wait(0.5)
	return got


## T8: a unit with half its nose at the end of a wall, an empty car parked `room` m behind it, its quarry beyond the wall.
func _boxed(room: float) -> void:
	cops.units.clear()
	rams.clear()
	touching.clear()
	var hardest := 0.0
	var wall := _block(pad + Vector3(4.1, 1.5, 33.5), Vector3(8, 3, 1))
	var v: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), pad + Vector3(0, 0.8, 30.0)), "transient": true})
	var o: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), pad + Vector3(0, 0.8, 30.0 - 4.2 - room)), "transient": true})
	v.autopilot = true
	await _wait(0.6)
	var u := {"node": v, "target": 1, "row": cops.row_of(3), "crew_in": 2, "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0,
		"path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": false}
	cops.units.append(u)
	var t := 0.0
	while t < 40.0 and v.global_position.z - pad.z < 38.0:
		_heat()
		main.combat.heal(1)
		me.global_position = pad + Vector3(-15.0, 1.0, 80.0)
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		var first := touching.is_empty()
		var came: float = (was.get(v, Vector3.ZERO) - was.get(o, Vector3.ZERO)).length()
		_look([v])
		if first and not touching.is_empty():
			hardest = came
		t += get_physics_process_delta_time()
	_say(t < 12.0 and hardest <= 1.5, "T8 a wall ahead and an empty car %.1f m behind: past the wall after %.1f s (within 12), touched it at %.1f m/s (at most 1.5)" % [room, t, hardest])
	cops.units.clear()
	for n in [wall, v, o]:
		n.queue_free()
	await _wait(0.5)


func _queued() -> void:
	cops.units.clear()
	touching.clear()
	rams.clear()
	var made: Array = []
	for side in [1.0, -1.0]:
		made.append(_block(pad + Vector3(side * 2.6, 1.5, 30.0), Vector3(1, 3, 60)))
	var v: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), pad + Vector3(0, 0.8, 30.0)), "transient": true})
	v.autopilot = true
	for z in [37.0, 24.3]:
		var o: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), pad + Vector3(0, 0.8, z)), "transient": true})
		o.autopilot = true
		o.in_brake = 1.0
		made.append(o)
	await _wait(0.6)
	var u := {"node": v, "target": 1, "row": cops.row_of(3), "crew_in": 2, "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0,
		"path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": false}
	cops.units.append(u)
	var t := 0.0
	while t < 30.0:
		_heat()
		main.combat.heal(1)
		me.global_position = pad + Vector3(0, 1.0, 190.0)
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		_look([v])
		t += get_physics_process_delta_time()
	_say(touching.is_empty(), "T9 stood between two cars with drivers for 30 s: touched %d of them" % touching.size())
	cops.units.clear()
	for n in made + [v]:
		n.queue_free()
	await _wait(0.5)


func _others(secs: float) -> void:
	await _wait(12.0)
	var chases: Node = Hooks.get_node("base_chases")
	chases.conf["every"] = [1.0, 2.0]
	chases.conf["near"] = [10.0, 150.0]
	chases.conf["most"] = 3
	chases.conf["stays"] = 1.0
	chases._next = 0.5
	var steps := 0
	var going := 0
	var longest := 0.0
	while steps < secs * 60.0:
		await get_tree().physics_frame
		steps += 1
		var cars: Array = []
		for ch in chases.chases:
			if is_instance_valid(ch["car"]) and ch["state"] != "done":
				cars.append(ch["car"])
				going += 1
				longest = maxf(longest, float(ch["t"]))
		_look(cars)
	print("SPARE_TRAFFIC chases: %.0f s, %s, %.0f s of driving, the longest %.0f s: drove into somebody %d times (%d at over 3 m/s), pushing for %.1f s; %s" % [secs, chases.stats, going / 60.0, longest, rams.size(), rams.filter(func(x): return x[1] > 3.0).size(), push_steps / 60.0, rams.map(func(x): return "%s %.1f" % x)])


func _block(at: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at
	return body


func _heat() -> void:
	cops.heat[1] = float(cops.response["level_at"][2]) + 0.5
	cops._last_crime[1] = cops._now()


## One unit from the pad's near end, `what` 40 m ahead of it at `pace`, turned `yaw`; the quarry held `far` m on.
func _chase(what: String, pace: float, yaw: float, walls: bool, far: float, stay := false) -> Dictionary:
	cops.units.clear()
	rams.clear()
	touching.clear()
	push_steps = 0
	var made: Array = []
	if walls:
		for side in [1.0, -1.0]:
			made.append(_block(pad + Vector3(side * 2.6, 1.5, ROAD * 0.5 - 5.0), Vector3(1, 3, ROAD + 10.0)))
	var v: Node3D = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), pad + Vector3.UP * 0.8), "transient": true})
	v.autopilot = true
	var o: Node3D = null
	var at := pad + Vector3(0, 0.8, 40.0)
	if what == "car":
		o = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), at), "transient": true})
		o.autopilot = true
	elif what == "person":
		o = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "transient": true, "pick": 7})
		o.set_physics_process(false)          # (stands there: whether people jump aside is their own check)
	elif what == "guest":
		for p in main.players.get_children():
			if p != me:
				o = p
	await _wait(0.6)
	var u := {"node": v, "target": 1, "row": cops.row_of(3), "crew_in": 2, "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0,
		"path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": false}
	cops.units.append(u)
	v.linear_velocity = Vector3(0, 0, 20.0)
	var got := {"rams": 0, "hardest": 0.0, "pushed": 0.0, "passed": INF, "gap": INF, "out": INF, "stayed": false, "stood": what != "guest" or o.global_position.distance_to(at) < 2.0}
	var t := 0.0
	while t < 20.0 and v.global_position.z - pad.z < ROAD - 50.0:
		_heat()
		main.combat.heal(1)
		me.global_position = pad + Vector3(0, 1.0, far)
		me.velocity = Vector3.ZERO
		u["path"] = PackedVector3Array()
		if what == "car":
			o.in_steer = 0.0
			o.in_throttle = clampf((pace - o.linear_velocity.length()) * 0.6, 0.0, 1.0)
			o.in_brake = 1.0 if pace == 0.0 else 0.0
		await get_tree().physics_frame
		_look([v])
		t += get_physics_process_delta_time()
		var ahead: float = (o.global_position.z if o != null else pad.z + 97.0) - v.global_position.z
		if got.passed == INF and ahead < -3.0:
			got.passed = t
		got.gap = absf(ahead)
		if int(u["crew_in"]) == 0:
			got.out = t
			if stay:          # (the police's own half-second step on: it is what puts a crew back in)
				cops._last_unit[1] = 1e9
				cops._tick = 0.0
				for i in 180:
					_heat()
					me.global_position = pad + Vector3(0, 1.0, far)
					me.velocity = Vector3.ZERO
					await get_tree().physics_frame
				cops._tick = 1e9
				got.stayed = int(u["crew_in"]) == 0
			break
	got.rams = rams.size()
	for x in rams:
		got.hardest = maxf(got.hardest, x[1])
	got.pushed = push_steps * get_physics_process_delta_time()
	cops.units.clear()
	for n in u["crew"] + made + [v, o if what != "guest" else null]:
		if is_instance_valid(n):
			n.queue_free()
	await _wait(0.5)
	return got


## Every new touch of a unit's car on somebody who is no part of it: counted when the unit was going at them, and faster than they at it.
func _look(cars: Array) -> void:
	for v in cars:
		for b in v.get_colliding_bodies():
			if not _bystander(b):
				continue
			var key := "%d %d" % [v.get_instance_id(), b.get_instance_id()]
			var to: Vector3 = ((b.global_position - v.global_position) * Vector3(1, 0, 1)).normalized()
			var mine: float = was.get(v, Vector3.ZERO).dot(to)
			if Engine.get_physics_frames() - int(touching.get(key, -1000)) > 60 and mine > 1.0 and mine > -was.get(b, Vector3.ZERO).dot(to):
				rams.append([str(b.get("def_id")), (was.get(v, Vector3.ZERO) - was.get(b, Vector3.ZERO)).dot(to)])
				for u in cops.units:
					if u["node"] == v:
						print("SPARE_TRAFFIC touch: %s, from the unit %s, its speed %.1f, theirs %s, reverse %.1f, steer %.2f, brake %.1f, round %s, seen %s, quarry %.0f m" % [b.name, v.global_basis.inverse() * (b.global_position - v.global_position), was.get(v, Vector3.ZERO).length(), b.linear_velocity, u["reverse"], v.in_steer, v.in_brake, u.get("round"), (u.get("near", []) as Array).has(b), v.global_position.distance_to(me.global_position)])
			if v.linear_velocity.dot(to) > 0.5:
				push_steps += 1
			touching[key] = Engine.get_physics_frames()
	was.clear()
	for n in get_tree().get_nodes_in_group("vehicles"):
		was[n] = n.linear_velocity


func _bystander(b: Node) -> bool:
	if b.get("peer_id") != null and b is CharacterBody3D:
		return cops.level_of(int(b.peer_id)) < 1
	if b.is_in_group("npcs"):
		return not b.has_meta("police_unit") and b.get("dead") != true
	if not b.is_in_group("vehicles") or b.is_police_car() or int(b.driver_id) != 0:
		return false
	return not cops.units.any(func(u): return u["node"] == b)


func _street(secs: float) -> void:
	await _wait(12.0)          # (the traffic comes)
	var home := me.global_position
	var steps := 0
	var unit_steps := 0
	var moving := 0.0
	var line: Array = []
	var best := INF
	for seg in main.city.road_segments():
		var a: Vector3 = Vector3(main.city.corner_flat(seg[0]).x, 0, main.city.corner_flat(seg[0]).y)
		var b: Vector3 = Vector3(main.city.corner_flat(seg[1]).x, 0, main.city.corner_flat(seg[1]).y)
		var score := a.distance_to(home) + 4.0 * maxf(0.0, 250.0 - a.distance_to(b))      # (near, and long if it can be)
		if score < best:
			best = score
			line = [a, b]
	print("SPARE_TRAFFIC street: along %s to %s" % line)
	var mets := 0
	var cost: Array = []
	var sent := {}
	while steps < secs * 60.0:
		_heat()
		main.combat.heal(1)
		moving += 14.0 / 60.0
		var long: float = line[0].distance_to(line[1])
		var flat: Vector3 = line[0].lerp(line[1], pingpong(moving, long) / long)
		me.global_position = main.ground(Vector3(flat.x, home.y, flat.z)) + Vector3.UP
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		steps += 1
		var cars: Array = []
		for u in cops.units:
			if is_instance_valid(u["node"]) and u["crew_in"] > 0:
				cars.append(u["node"])
				sent[u["node"].get_instance_id()] = true
				unit_steps += 1
		_look(cars)
		if steps % 20 == 0 and not cars.is_empty() and cops.has_method("make_way"):
			var u: Dictionary = cops.units.filter(func(x): return x["node"] == cars[0])[0].duplicate()
			var t0 := Time.get_ticks_usec()
			for i in 12:
				cops.make_way(u, cars[0], me.global_position, 0.0, 15.0, 1.0 / 60.0)
			cost.append((Time.get_ticks_usec() - t0) / 12.0)
		mets = maxi(mets, get_tree().get_nodes_in_group("vehicles").size())
	cost.sort()
	if not cost.is_empty():
		print("SPARE_TRAFFIC street: looking out costs %.0f microseconds a unit a step, 95th in a hundred %.0f" % [cost[cost.size() / 2], cost[int(cost.size() * 0.95)]])
	var hard := rams.filter(func(x): return x[1] > 3.0).size()
	print("SPARE_TRAFFIC street: %.0f s, %d units, %.0f s of driving, most vehicles %d: drove into somebody %d times (%d at over 3 m/s), pushing for %.1f s; %s" % [secs, sent.size(), unit_steps / 60.0, mets, rams.size(), hard, push_steps / 60.0, rams.map(func(x): return "%s %.1f" % x)])
