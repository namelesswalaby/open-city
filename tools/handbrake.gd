extends Node
## Test: the handbrake, for drifting.
##     -- --host --handbrake        (needs no window)
## On the airport's runway, where there is nothing to hit, a car is driven, by the player's own controls (auto_drive and auto_hand, the same path
## Space takes), up to speed along a straight road and turned three ways:
##   turn      the wheel turned hard, no handbrake: the tyres hold, the tail follows the nose
##   drift     the same, with the handbrake pulled for a moment and then let go: the tail
##             swings out (the body points well away from where it is going), and the back
##             tyres get their grip back after it is let go
##   straight  the handbrake alone, wheel straight: it slows and stays pointing the same way
## Then: an aircraft and a tank have no handbrake (Space stays their brakes), and the
## handbrake comes to the host as the driver's own control. Ends HANDBRAKE: PASS or FAIL.

const ROAD_Z := -400.0      # the airport's runway (see tools/flight.gd): wide, flat, nothing to hit
const RUNWAY_WEST := 1262.0
const CARS := ["base:sedan", "base:police_car"]
const STEER := -0.5     # half the wheel: at 13 m/s full lock rolls a car over with or without the handbrake (a finding of its own)

var main: Node
var fails := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	for id: String in CARS:
		if not Mods.defs.has(id):
			_verdict(false, "%s is in the mods" % id)
			continue
		var turn: Dictionary = await _try(id, "turn", RUNWAY_WEST + 60.0)
		var drift: Dictionary = await _try(id, "drift", RUNWAY_WEST + 260.0)
		var straight: Dictionary = await _try(id, "straight", RUNWAY_WEST + 460.0)
		if turn.is_empty() or drift.is_empty() or straight.is_empty():
			_verdict(false, "%s: could be spawned and driven three times" % id)
			continue
		print("HANDBRAKE %s turn: %s" % [id, turn])
		print("HANDBRAKE %s drift: %s" % [id, drift])
		print("HANDBRAKE %s straight: %s" % [id, straight])
		_verdict(turn["v0"] > 11.0 and drift["v0"] > 11.0 and straight["v0"] > 11.0,
			"%s got up to speed each time (%.1f, %.1f, %.1f m/s)" % [id, turn["v0"], drift["v0"], straight["v0"]])
		_verdict(turn["slip"] < 12.0,
			"%s: turned hard with no handbrake, the tyres hold (the body at most %.1f degrees off its path)" % [id, turn["slip"]])
		_verdict(drift["slip"] > 25.0 and drift["slip"] > turn["slip"] * 2.0,
			"%s: with the handbrake pulled the tail swings out (%.1f degrees off its path, against %.1f without)" % [id, drift["slip"], turn["slip"]])
		_verdict(drift["yaw"] > turn["yaw"] + 15.0,
			"%s: the handbrake turns it further in the same time (%.1f degrees, against %.1f)" % [id, drift["yaw"], turn["yaw"]])
		_verdict(drift["held_grip"] < drift["grip"] * 0.5 and drift["held_brake"] > 1.0,
			"%s: while pulled the back tyres' grip is let go (%.2f of %.2f) and the back wheels are braked (%.1f)" % [id, drift["held_grip"], drift["grip"], drift["held_brake"]])
		_verdict(drift["after_grip"] > drift["grip"] * 0.99 and drift["after_seen"] == 0.0,
			"%s: once let go the back tyres get all their grip back (%.2f of %.2f, %.2f of the handbrake left)" % [id, drift["after_grip"], drift["grip"], drift["after_seen"]])
		_verdict(drift["up"] > 0.7 and turn["up"] > 0.7,
			"%s: stays on its wheels (up %.2f, %.2f)" % [id, drift["up"], turn["up"]])
		_verdict(straight["slowed"] > 4.0 and straight["yaw"] < 20.0,
			"%s: the handbrake alone, wheel straight, slows it (%.1f m/s in 1.5 s) and it keeps pointing the same way (%.1f degrees)" % [id, straight["slowed"], straight["yaw"]])
	# Vehicles with no handbrake: Space is their brakes.
	for id: String in ["base:plane", "base:tank"]:
		if Mods.defs.has(id):
			var none: Dictionary = await _spawned_hand(id)
			_verdict(none.get("spawned", false) and none.get("empty", false), "%s has no handbrake (its brakes stay on Space)" % id)
	print("HANDBRAKE: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", ": ", what)


## Spawn, drive up to speed, do one of the three, and say what happened.
func _try(id: String, how: String, from_x: float) -> Dictionary:
	var me: Node3D = main.local_player()
	var car: Node3D = await _spawn(id, Vector3(from_x, 0.6, ROAD_Z))
	if car == null:
		return {}
	var t := 0.0
	while car.linear_velocity.length() < 13.0 and t < 12.0:
		me.auto_drive = Vector3(1, _straight(car), 0)
		me.auto_hand = 0.0
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var out := {"v0": car.linear_velocity.length(), "slip": 0.0, "yaw": 0.0, "grip": 0.0, "held_grip": 0.0, "held_brake": 0.0, "after_grip": 0.0, "after_seen": -1.0, "up": 1.0, "slowed": 0.0}
	var rear: VehicleWheel3D = car._rear[0] if not car._rear.is_empty() else null
	if rear:
		out["grip"] = float(rear.get_meta("grip", 0.0))
	var h0 := _heading(car)
	var turned := 0.0
	var last := h0
	t = 0.0
	var span := 1.5
	while t < span:
		var steer := 0.0 if how == "straight" else STEER
		var hand := 0.0
		if how == "straight":
			hand = 1.0
		elif how == "drift":
			hand = 1.0 if t < 0.6 else 0.0
		me.auto_drive = Vector3(0.3 if how != "straight" else 0.0, steer, 0)
		me.auto_hand = hand
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var h := _heading(car)
		turned += absf(wrapf(h - last, -PI, PI))
		last = h
		var v: Vector3 = car.linear_velocity * Vector3(1, 0, 1)
		if v.length() > 2.0:
			var fwd: Vector3 = car.global_basis.z * Vector3(1, 0, 1)
			out["slip"] = maxf(out["slip"], rad_to_deg(fwd.angle_to(v)))
		out["up"] = minf(out["up"], car.global_basis.y.y)
		if how == "drift" and t > 0.3 and t < 0.5 and rear:
			out["held_grip"] = rear.wheel_friction_slip
			out["held_brake"] = rear.brake
	out["yaw"] = rad_to_deg(turned)
	out["at"] = car.global_position.snapped(Vector3.ONE * 0.1)
	out["slowed"] = out["v0"] - (car.linear_velocity * Vector3(1, 0, 1)).length()
	if how == "drift" and rear:
		me.auto_drive = Vector3(0, 0, 0)
		me.auto_hand = 0.0
		var w := 0.0
		while w < 1.0:
			await get_tree().physics_frame
			w += get_physics_process_delta_time()
		out["after_grip"] = rear.wheel_friction_slip
		out["after_seen"] = car.hand_seen
	await _leave(car)
	return out


## For a vehicle with no handbrake: is it so, and does Space still reach its brakes?
func _spawned_hand(id: String) -> Dictionary:
	var car: Node3D = await _spawn(id, Vector3(RUNWAY_WEST + 60.0, 0.6, ROAD_Z))
	if car == null:
		return {}
	var out := {"spawned": true, "empty": not car.has_handbrake()}
	await _leave(car)
	return out


func _spawn(id: String, at: Vector3) -> Node3D:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(at.x - 4.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)               # the airport is built round the player
	var where: Vector3 = main.ground(at)
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.0)
	var car: Node3D = main.find_entity(id, where, 3.0)
	if car == null:
		print("HANDBRAKE ", id, ": could not be spawned")
		return null
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)
	if me.vehicle != car:
		print("HANDBRAKE ", id, ": could not get in")
	return car


func _leave(car: Node3D) -> void:
	var me: Node3D = main.local_player()
	me.auto_drive = null
	me.auto_hand = 0.0
	me._use()
	await _wait(0.6)
	main.rpc_id(1, "request_remove", str(car.name))
	await _wait(0.4)


func _heading(car: Node3D) -> float:
	var f: Vector3 = car.global_basis.z
	return atan2(f.x, f.z)


func _straight(car: Node3D) -> float:
	return clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
