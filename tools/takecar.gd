extends Node
## Development tool: take cars from their drivers, the awkward ways.
##     -- --host --takecar        (needs no window)
## 1. Moving traffic. Turns the traffic rule up, then five times over gets into a car the
##    traffic script is driving at speed, and keeps it rolling. Each time: the driver
##    lands on the road wearing what they wore, is not run over by their own car or
##    flung, gets up and runs; the traffic script lets the car go and reports the theft.
## 2. Doors that are blocked. A standing car with nothing in the way, with a crate at the
##    driver's door, with crates at both doors, with crates at all four places beside it
##    (then behind it), and boxed in all round (then onto the roof); never put inside anything.
## Prints one TAKECAR line per check and ends with TAKECAR: PASS or FAIL.

var main: Node
var failed := 0
var _put_out: Array = []       # every "driver_put_out" there has been
var _stolen: Array = []        # every "vehicle_stolen" and "police_car_stolen"
var _knocked_by: Dictionary = {}   # who was knocked down -> what was nearest and moving when it happened
var _knocked: Array = []       # everyone something has knocked down ("npc_knocked": a blow, unlike being put out)


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Hooks.on("driver_put_out", func(info): _put_out.append(info))
	Hooks.on("vehicle_stolen", func(info): _stolen.append(info))
	Hooks.on("police_car_stolen", func(info): _stolen.append(info))      # (a patrol among the traffic)
	Hooks.on("npc_knocked", func(info):
		_knocked.append(info.entity)
		# What was nearest when it happened, for the report: the fastest-moving car within 6 m.
		var who := "nothing near"
		var best := 0.3
		for v in get_tree().get_nodes_in_group("vehicles"):
			var d: float = v.global_position.distance_to(info.entity.global_position)
			if d < 6.0 and v.linear_velocity.length() > best:
				best = v.linear_velocity.length()
				who = "a %s %.1f m away at %.1f m/s (%s)" % [v.def_id, d, best, "traffic" if v.autopilot else ("the player's" if v.driver_id != 0 else "nobody driving")]
		_knocked_by[info.entity] = who)
	for rule in ["base:pedestrians", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:traffic", 14)
	var me: Node3D = main.local_player()
	var ambient: Node = Hooks.get_node("base_ambient")

	# --- 1. moving traffic ---
	var tried: Dictionary = {}
	var taken := 0
	var waited := 0.0
	while taken < 5 and waited < 70.0:
		var pick: Node3D = null
		for c in ambient.cars:
			var v: Node3D = c["node"]
			if is_instance_valid(v) and not tried.has(v.get_instance_id()) and v.driver_id == 0 and not v.wrecked and v.linear_velocity.length() > 4.0 and v.driver_seen()["who"] == 0:
				pick = v
				break
		if pick == null:
			await _wait(0.25)
			waited += 0.25
			continue
		tried[pick.get_instance_id()] = true
		taken += 1
		await _take_moving(me, pick, ambient, taken)
	_say(taken == 5, "five moving traffic cars were found and taken (%d, after waiting %.0f s in all for cars at speed)" % [taken, waited])

	# --- 2. blocked doors ---
	Rules.set_value("base:traffic", 0)
	await _wait(1.5)
	var cases := [["nothing in the way", []], ["a crate at the driver's door", [0]], ["crates at both doors", [0, 1]], ["crates at all four places beside it", [0, 1, 2, 3]],
		["crates all round", [0, 1, 2, 3, 4, 5]]]
	for i in cases.size():
		await _take_blocked(me, Vector3(20.0 + i * 9.0, 0.5, 48.0), str(cases[i][0]), cases[i][1])

	print("TAKECAR: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


func _take_moving(me: Node3D, car: Node3D, ambient: Node, n: int) -> void:
	var kind: String = car.def_id
	var speed: float = car.linear_velocity.length()
	var wore: Dictionary = car.driver_seen()["colors"]
	var events := _put_out.size()
	var thefts := _stolen.size()
	me.pending_vehicle = car
	car.request_enter()
	me.auto_drive = Vector3(0.3, 0.0, 0.0)          # keep it rolling, as someone making off with it would
	for i in 3:
		await get_tree().physics_frame
	var info: Dictionary = _put_out[-1] if _put_out.size() == events + 1 else {}
	var person: Node3D = info.get("driver")
	if person == null:
		_say(false, "%d: a %s at %.1f m/s: nobody was put out" % [n, kind, speed])
		me._use()
		me.auto_drive = null
		return
	var wears: Dictionary = main._person_colours(person)
	var landed: Vector3 = person.global_position
	var let_go: bool = not car.autopilot and not ambient.cars.any(func(c): return c["node"] == car) and _stolen.size() == thefts + 1 and int(_stolen[-1].by) == 1
	var top_speed := 0.0
	var top_height := 0.0
	var nearest := INF          # how near the middle of the car the person came, on the flat, while the car rolled on
	var story: Array = []       # every half second: what the person was doing, for the report if this fails
	for i in 150:
		await get_tree().physics_frame
		if not is_instance_valid(person):
			break
		if i % 30 == 0:
			story.append(_seen(person, landed, i / 60.0))
		top_speed = maxf(top_speed, person.linear_velocity.length())
		top_height = maxf(top_height, person.global_position.y - main.city.height(person.global_position.x, person.global_position.z))
		nearest = minf(nearest, ((person.global_position - car.global_position) * Vector3(1, 0, 1)).length())
	me.auto_drive = Vector3(0.0, 0.0, 1.0)
	for i in 7:
		await _wait(0.5)
		if is_instance_valid(person):
			story.append(_seen(person, landed, 2.5 + (i + 1) * 0.5))
	var alive: bool = is_instance_valid(person) and not person.dead
	var up: bool = alive and not person.limp
	var ran: float = person.global_position.distance_to(landed) if alive else -1.0
	var same: bool = wears.size() == 3 and ["shirt", "skin", "hair"].all(func(r): return wears[r] == wore.get(r))
	var unhurt: bool = alive and person.health >= 99.0 and not _knocked.has(person)
	if not (unhurt and up):
		for i in 12:            # how long until they are up, if ever
			await _wait(0.5)
			if is_instance_valid(person):
				story.append(_seen(person, landed, 6.0 + (i + 1) * 0.5))
		print("TAKECAR   %d: what the driver did (seconds: state, metres from landing, m/s): %s" % [n, "; ".join(story)])
	if not unhurt:
		print("TAKECAR   %d: the driver was hurt: alive %s, health %s, knocked down by a blow: %s" % [n, alive, person.health if is_instance_valid(person) else "gone", _knocked_by.get(person, "no")])
	_say(same and let_go and unhurt and up and ran > 4.0 and top_speed < speed * 0.5 + 4.5 and top_height < 2.5 and nearest > 0.9 and me.in_car and int(info.by) == 1 and car.driver_seen()["who"] == 1,
		"%d: a %s taken at %.1f m/s: the same person on the road (%s), never nearer the car's middle than %.1f m, never faster than %.1f m/s or higher than %.1f m, unhurt (%s), then up (%s) and %.1f m on; the traffic script let the car go and reported it (%s)" % [
			n, kind, speed, same, nearest, top_speed, top_height, unhurt, up, ran, let_go])
	me._use()
	me.auto_drive = null
	await _wait(0.5)


func _take_blocked(me: Node3D, at: Vector3, what: String, blocked: Array) -> void:
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, -PI * 0.5), main.ground(at)), "transient": true})
	car.autopilot = true
	await _wait(1.2)
	# The four places a driver can land, as core/vehicle.gd tries them.
	var seat := Vector3(0.38, 0.95, 0.12)
	var out_by: float = car.body_size.x * 0.5 + 0.75
	var spots: Array = [Vector3(out_by, 0, seat.z), Vector3(-out_by, 0, seat.z), Vector3(out_by, 0, seat.z - 1.6), Vector3(-out_by, 0, seat.z - 1.6),
		Vector3(0, 0, -car.body_size.z * 0.5 - 0.75), Vector3(0, 0, car.body_size.z * 0.5 + 0.75)]
	var crates: Array = []
	for i in blocked:
		var flat: Vector3 = car.global_transform * spots[i]
		var crate: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), main.ground(Vector3(flat.x, 0.5, flat.z))), "transient": true})
		crate.freeze = true
		crates.append(crate)
	# Item 433: the taker stands a little way before the car's nose, as a player at its door would be
	# near it. (Until then the first of these was taken from wherever the last moving car was left,
	# often over 150 m off, and the street keeper took the new person off at once as too far from anyone.)
	me.global_position = main.ground(car.global_transform * Vector3(0, 0, car.body_size.z * 0.5 + 3.5)) + Vector3.UP * 0.2
	await _wait(0.5)
	var events := _put_out.size()
	me.pending_vehicle = car
	car.request_enter()
	# The moment they are put out, before the physics has moved anything: are they inside something?
	# (Item 433: boxed in, they were put inside the crate at the driver's door and shot out of it.)
	var person = _put_out[-1].get("driver") if _put_out.size() == events + 1 else null
	var inside := "nothing"
	if is_instance_valid(person):
		var q := PhysicsShapeQueryParameters3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.3
		cap.height = 1.6
		q.shape = cap
		q.transform = Transform3D(Basis(), person.global_position)
		q.exclude = [person.get_rid(), car.get_rid()] + main.players.get_children().map(func(p): return p.get_rid())
		var hits: Array = me.get_world_3d().direct_space_state.intersect_shape(q, 4)
		if not hits.is_empty():
			inside = ", ".join(hits.map(func(h): return str(h.collider.name)))
	for i in 3:
		await get_tree().physics_frame
	if person != null and not is_instance_valid(person):
		person = null
	var where := -1
	var top_speed := 0.0
	if person:
		var local: Vector3 = car.global_transform.affine_inverse() * person.global_position
		for i in spots.size():
			if (Vector3(local.x, 0, local.z) - spots[i]).length() < 0.5:
				where = i
		if local.y > 1.6:                 # (standing on the road their middle is about 1.03 over the car's)
			where = spots.size()          # on the roof
		for i in 120:
			await get_tree().physics_frame
			if is_instance_valid(person):
				top_speed = maxf(top_speed, person.linear_velocity.length())
	var expect := 0
	while blocked.has(expect):
		expect += 1               # (all six taken: 6, the roof)
	var alive: bool = person != null and is_instance_valid(person) and not person.dead and person.health >= 99.0
	_say(person != null and where == expect and alive and top_speed < 7.0 and inside == "nothing",
		"a standing car with %s: the driver was put inside %s, landed at place %d of 0 to 5, 6 the roof (wanted %d), never faster than %.1f m/s, unhurt (%s)" % [what, inside, where, expect, top_speed, alive])
	me._use()
	await _wait(0.4)
	for crate in crates:
		crate.queue_free()
	car.autopilot = false


func _seen(person: Node3D, landed: Vector3, t: float) -> String:
	var state := "dead" if person.dead else ("limp" if person.limp else ("down" if person.knocked > 0.0 else "up"))
	return "%.1f: %s, %.1f m, %.1f m/s" % [t, state, person.global_position.distance_to(landed), person.linear_velocity.length()]


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("TAKECAR ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
