extends Node
## Development tool: a seat granted after a teleport must not pull the player back (item 724).
##     -- --host --seatport            (break: add --seatport-break=off; must FAIL)
## Four cases, each: the player is put 200 m off by the host's teleport, and 2 s later is where
## they were put, on foot, with no driving panel (in_car false) and no seat held on the host.
##  A. the driver's seat is granted one frame after the teleport.
##  B. the driver's seat is asked for, the teleport comes before the next step, the host grants it.
##  C. a passenger seat likewise.
##  D. the host revokes driver_id of a seated player (the player must be out, on foot).
## The break puts the old behaviour back (the pending requests survive the teleport): it must FAIL.
## Ends with SEATPORT: PASS or FAIL.

var main: Node
var failed := 0
var off := false


func run(m: Node) -> void:
	main = m
	off = OS.get_cmdline_user_args().has("--seatport-break=off")
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await get_tree().create_timer(1.0).timeout
	var me: Node3D = main.local_player()
	var home: Vector3 = me.global_position
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), home + Vector3(4, 1, 0)), "transient": true})
	await get_tree().create_timer(1.0).timeout
	var away := home + Vector3(200, 0, 0)

	# A: granted one frame after the teleport
	me.pending_vehicle = car
	me.teleport(away)
	_old(me, car, false)
	await get_tree().physics_frame
	car.driver_id = me.peer_id
	await _settle(me, car, "A: a driver's grant one frame after the teleport", away)

	# B: asked, teleported before the next step, granted by the host
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	me.teleport(home)
	_old(me, car, false)
	await _settle(me, car, "B: asked and teleported in one step", home)

	# C: a passenger seat
	me.pending_ride = car
	car.rpc_id(1, "request_ride", -1)
	me.teleport(away)
	_old(me, car, true)
	await _settle(me, car, "C: a passenger seat asked for and teleported", away)

	# D: seated driver, driver_id revoked
	await get_tree().create_timer(0.5).timeout
	me.global_position = home
	car.global_position = home + Vector3(3, 0.5, 0)
	await get_tree().create_timer(0.5).timeout
	me._get_in(car, false)
	var t := 0.0
	while not me.in_car and t < 3.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	_say(me.in_car, "D: the player is in the car to begin with")
	car.driver_id = 0
	await get_tree().create_timer(1.0).timeout
	_say(not me.in_car and me.vehicle == null, "D: with driver_id revoked the player is on foot (in_car %s)" % me.in_car)
	_end()


## The break: the requests outlive the teleport, as they did.
func _old(me: Node3D, car: Node3D, ride: bool) -> void:
	if not off:
		return
	if ride:
		me.pending_ride = car
	else:
		me.pending_vehicle = car


func _settle(me: Node3D, car: Node3D, what: String, at: Vector3) -> void:
	await get_tree().create_timer(2.0).timeout
	var d := Vector2(me.global_position.x - at.x, me.global_position.z - at.z).length()
	_say(d < 5.0, "%s: %.1f m from where they were put" % [what, d])
	_say(not me.in_car and me.vehicle == null, "%s: on foot, no driving panel (in_car %s)" % [what, me.in_car])
	_say(car.driver_id != me.peer_id and car.seat_of(me.peer_id) < 0, "%s: the host holds no seat for them (driver %d)" % [what, car.driver_id])
	if me.in_car:
		me._use()
		await get_tree().create_timer(0.5).timeout


func _say(ok: bool, what: String) -> void:
	print("SEATPORT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("SEATPORT: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)
