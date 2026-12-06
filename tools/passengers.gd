extends Node
## Development tool: passengers (core/vehicle.gd "Passengers", core/player.gd _use, _ride).
##     -- --host --passengers          (no window needed; about half a minute)
## Every vehicle in the mods has a passenger seat, not where its driver sits and inside its
## body (a motorcycle's behind its rider). On a floor of its own: E beside a car that a
## player is driving puts this player in its passenger seat, the driver stays at the
## wheel; the one riding is seen there (with no steering wheel), goes where the car goes,
## and does not drive it; E gets them out by their own door. B takes a seat in a parked
## car with nobody at the wheel and leaves the wheel free; one player is never in two seats;
## a full car takes nobody more. A shot through the bodywork reaches the rider, a death
## frees the seat, and a car that bursts kills whoever rides in it.
## Ends with PASSENGERS: PASS or FAIL.

const AT := Vector3(0, 0, 0)
const FLOOR := 300.0
const DRIVER := 77                 # a player who is not here, at the wheel (the host never asks them anything)

var main: Node
var combat: Node
var me: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	combat = m.combat
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_say(InputMap.has_action("ride"), "the controls have a key for getting in as a passenger (\"ride\")")

	# --- the stage ---
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = AT + Vector3(0, FLOOR - 0.5, 0)
	await _wait(0.3)
	me.velocity = Vector3.ZERO
	me.global_position = _on(Vector3(0, 0, 30), 0.05)
	combat.heal(1)
	await _wait(0.5)

	# --- every vehicle has a seat for a passenger, inside it ---
	var x := -80.0
	var bad: Array = []
	var counted := 0
	for id in Mods.defs:
		if not (Mods.defs[id] is Dictionary and str(Mods.defs[id].get("kind", "")) == "vehicle"):
			continue
		var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), _on(Vector3(x, 0, -60), 3.0)), "transient": true})
		x += 14.0
		if v == null or v.get("riders") == null:
			continue
		counted += 1
		var seat_ok: bool = v.seats.size() >= 1 and v.riders.size() == v.seats.size()
		var driver_at: Vector3 = v._v3(v._driver_def.get("seat"), Vector3(0.38, 0.95, 0.3))
		for s: Vector3 in v.seats:
			var half: Vector3 = v.body_size * 0.5 + Vector3(0.3, 0.3, 0.3)
			if s.distance_to(driver_at) < 0.4 or absf(s.x) > half.x or absf(s.z) > maxf(half.z, absf(driver_at.z) + 0.3) or absf(s.y - driver_at.y) > 0.5:
				seat_ok = false
		if not seat_ok:
			bad.append("%s %s (driver %s, body %s)" % [id, v.seats, driver_at, v.body_size])
		if id == "base:motorcycle":
			_say(v.seats.size() == 1 and absf(v.seats[0].x) < 0.01 and v.seats[0].z < driver_at.z - 0.3,
				"a motorcycle's passenger sits behind its rider (%s, rider at %s)" % [v.seats, driver_at])
		v.queue_free()
	_say(counted >= 10 and bad.is_empty(), "all %d vehicles have a passenger seat inside the body (or no further out than the driver's own), near the driver's height and away from the driver's seat%s" % [counted, "" if bad.is_empty() else ": not " + "; ".join(bad)])
	await _wait(0.3)

	# --- E beside a car a player is driving ---
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), _on(Vector3.ZERO, 0.6)), "transient": true})
	await _wait(1.2)
	car.driver_id = DRIVER
	me.global_position = car.global_position + car.global_basis.x * -2.2 + Vector3.UP * 0.2
	await _wait(0.3)
	me._use()
	await _wait(0.4)
	_say(me.in_car and me.vehicle == car and me.riding == 0 and car.riders[0] == 1 and car.driver_id == DRIVER,
		"E beside a car a player drives: this player rides in its passenger seat and the driver keeps the wheel (in a car %s, seat %d, riders %s, driver %d)" % [me.in_car, me.riding, car.riders, car.driver_id])
	await _wait(0.3)
	var seen: Array = car.riders_seen()
	var fig: Node = car.get_node_or_null("Rider0")
	_say(seen.size() == 1 and seen[0]["who"] == 1 and seen[0]["figure"] and fig != null and fig.get_node_or_null("wheel") == null and fig.position.distance_to(car.seats[0]) < 0.01,
		"the one riding is seen in the seat, in no steering wheel (%s)" % [seen])
	# The car goes off; the rider goes with it, and their controls drive nothing.
	me.auto_drive = Vector3(1.0, 1.0, 0.0)
	car.global_position += Vector3(0, 0, 25)
	car.linear_velocity = Vector3.ZERO
	await _wait(1.0)
	var off: float = me.global_position.distance_to(car.to_global(car.seats[0]))
	_say(off < 0.5, "the rider goes where the car goes (%.2f m from the seat)" % off)
	_say(is_zero_approx(car.in_throttle) and is_zero_approx(car.in_steer), "a passenger's controls do not drive (throttle %.2f, steering %.2f)" % [car.in_throttle, car.in_steer])
	me.auto_drive = null
	me.first_person = true
	me._update_camera()
	await _wait(0.2)
	if me.pivot != null:
		var eye: Vector3 = car.to_local(me.pivot.global_position)
		_say(eye.distance_to(car.rider_eye(0)) < 0.05, "the passenger's own eyes are in their own seat (%s, the seat's eyes at %s)" % [eye, car.rider_eye(0)])
	else:
		print("PASSENGERS (not checked without a window: where the passenger's eyes are)")
	_say(fig != null and not fig.visible, "looking out through their own eyes, the passenger does not see themselves")
	me.first_person = false
	me._update_camera()
	me._use()
	await _wait(0.4)
	var out_side: float = (me.global_position - car.global_position).dot(car.global_basis.x)
	_say(not me.in_car and me.vehicle == null and me.riding == -1 and car.riders[0] == 0 and car.driver_id == DRIVER and out_side < -0.5,
		"E again: out of the door beside the seat (the car's right, %.1f m), the seat empty and the driver still in it" % out_side)
	await _wait(0.3)
	_say(car.riders_seen()[0]["figure"] == false, "an empty seat shows nobody")

	# --- a full car takes nobody more ---
	car.riders = PackedInt32Array([DRIVER + 1])
	me._use()
	await _wait(0.4)
	_say(not me.in_car and car.riders[0] == DRIVER + 1 and car.driver_id == DRIVER, "a car whose seats are all taken takes nobody more")
	car.riders = PackedInt32Array([0])
	me.pending_ride = null
	me.pending_vehicle = null

	# --- B in a parked car with nobody at the wheel ---
	car.driver_id = 0
	me.global_position = car.global_position + car.global_basis.x * -2.2 + Vector3.UP * 0.2
	await _wait(0.3)
	me._ride()
	await _wait(0.4)
	_say(me.in_car and me.riding == 0 and car.driver_id == 0, "B in a parked car: a passenger, and the wheel left free (seat %d, driver %d)" % [me.riding, car.driver_id])
	car.request_enter()                  # (as if this player asked for the wheel as well)
	await _wait(0.2)
	_say(car.driver_id == 0 and car.riders[0] == 1, "one player is never in two seats (driver %d, riders %s)" % [car.driver_id, car.riders])
	car.request_ride(-1)
	await _wait(0.2)
	_say(Array(car.riders).count(1) == 1, "nor in two passenger seats (%s)" % [car.riders])

	# --- what the car suffers, the rider suffers ---
	combat.heal(1)
	var before: float = combat.health_of(1)
	combat.damage(car, 100.0, 0, {"weapon": "base:pistol"})
	await _wait(0.2)
	_say(combat.health_of(1) < before, "a shot through the bodywork reaches the rider (health %.0f, then %.0f)" % [before, combat.health_of(1)])
	combat.damage(me, 1000.0, 0, {})
	await _wait(0.5)
	_say(car.riders[0] == 0 and not me.in_car, "a death frees the seat (riders %s, in a car %s)" % [car.riders, me.in_car])
	var waited := 0.0
	while combat.is_dead(1) and waited < 10.0:
		await _wait(0.25)
		waited += 0.25
	combat.heal(1)
	me.global_position = car.global_position + car.global_basis.x * -2.2 + Vector3.UP * 0.2
	await _wait(0.5)
	me._ride()
	await _wait(0.4)
	var rode: bool = me.riding == 0
	car._fire_by = 0
	car._burst()
	await _wait(0.3)
	_say(rode and combat.is_dead(1), "a car that bursts kills whoever rides in it (riding %s, dead %s)" % [rode, combat.is_dead(1)])

	print("PASSENGERS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## A point on the stage: over `v`, `up` metres above the floor.
func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(AT.x + v.x, AT.y + FLOOR + up, AT.z + v.z)


func _say(ok: bool, what: String) -> void:
	print("PASSENGERS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
