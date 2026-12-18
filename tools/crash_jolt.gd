extends Node
## Check (items 611, 612): crashes are felt. On a floor of its own, high over the map:
##   1. at the wheel of a sedan, a crash of 15 m/s jolts the camera (movement "crash_kick"), and it settles
##      within its time; a knock of 3 m/s does not (item 611; made fault --crashkick-break);
##   2. on a motorcycle, a crash of 15 m/s throws the rider off: out of the saddle, down as after a bail,
##      and up again by themselves; a knock of 6 m/s leaves them riding (item 611; --bikethrow-break);
##   3. a car at 13 m/s run into a player on foot knocks them down and they get up; one at 6 m/s hurts
##      them and they keep their feet (item 612; movement "knocked_down" car_from; --knockdown-break).
##     -- --host --crashjolt [--port=N]
## Ends with CRASHJOLT: PASS or FAIL.

const FLOOR := 320.0

var main: Node
var me: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if me.cam == null:
		me.make_view()
	_stage()
	me.global_position = _on(Vector3(0, 0, 30), 0.1)
	await _wait(1.0)
	await _camera_part()
	await _bike_part()
	await _car_part()
	print("CRASHJOLT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


func _camera_part() -> void:
	var car: Node3D = await _vehicle("base:sedan", Vector3(0, 0, 0))
	await _board(car)
	var at_wheel: bool = me.in_car and car.driver_id == 1
	var before: int = me.crash_kicks
	car._crash(Vector3(0, 0, -3.0))           # (a knock under "from")
	await _wait(0.3)
	var light: int = me.crash_kicks - before
	car._crash(Vector3(0, 0, -15.0))
	var most := 0.0
	var t := 0.0
	while t < 0.25:
		await get_tree().process_frame
		t += get_process_delta_time()
		most = maxf(most, Vector2(me.cam.h_offset, me.cam.v_offset).length())
	await _wait(0.6)
	var settled: bool = me.cam.h_offset == 0.0 and me.cam.v_offset == 0.0
	_say(at_wheel and light == 0 and me.crash_kicks - before == 1 and most > 0.02 and settled,
		"at the wheel (%s): a 3 m/s knock jolts nothing (%d); a 15 m/s crash jolts the camera (%.2f m at most, the kick %.2f m) and it settles (%s)" % [at_wheel, light, most, me.last_crash_kick, settled])
	me._use()
	await _wait(0.6)
	car.queue_free()
	await _wait(0.3)


func _bike_part() -> void:
	var bike: Node3D = await _vehicle("base:motorcycle", Vector3(10, 0, 0))
	await _board(bike)
	var riding: bool = me.in_car and bike.driver_id == 1
	var downs: int = me.knocked_downs
	bike._crash(Vector3(0, 0, -6.0))
	await _wait(0.4)
	var kept: bool = me.in_car and me.knocked_downs == downs
	bike.linear_velocity = bike.global_basis.z * 15.0
	bike._crash(Vector3(0, 0, -15.0))
	await _wait(0.4)
	var thrown: bool = not me.in_car and me.stance == "bail" and me.knocked_downs == downs + 1
	var t := 0.0
	while me.stance == "bail" and t < 8.0:
		await _wait(0.1)
		t += 0.1
	_say(riding and kept and thrown and me.stance == "" and not me.dead,
		"on a motorcycle (%s): a 6 m/s knock leaves the rider on (%s); a 15 m/s crash throws them off and down (%s), and they are up %.1f s later" % [riding, kept, thrown, t])
	bike.queue_free()
	me.global_position = _on(Vector3(0, 0, 30), 0.1)
	await _wait(0.5)


func _car_part() -> void:
	var fast := await _run_into(13.0)
	var t := 0.0
	while me.stance == "bail" and t < 8.0:
		await _wait(0.1)
		t += 0.1
	var slow := await _run_into(6.0)
	_say(fast["hit"] and fast["down"] and me.stance == "" and not me.dead and slow["hit"] and not slow["down"],
		"a car at 13 m/s knocks the player down (hit %s, down %s) and they are up %.1f s later; one at 6 m/s hits them (%s) and they keep their feet (down %s)" % [fast["hit"], fast["down"], t, slow["hit"], slow["down"]])


## A sedan driven at `speed` m/s into the player standing on foot; was it a hit, and were they knocked down?
func _run_into(speed: float) -> Dictionary:
	main.combat.heal(1)
	me.global_position = _on(Vector3(-30, 0, 10), 0.1)
	me.velocity = Vector3.ZERO
	var car: Node3D = await _vehicle("base:sedan", Vector3(-30, 0, -8))
	await _wait(0.3)
	var hits := int(Hooks.counts.get("player_run_over", 0))
	var downs: int = me.knocked_downs
	var t := 0.0
	while int(Hooks.counts.get("player_run_over", 0)) == hits and t < 4.0:
		car.linear_velocity = Vector3(0, car.linear_velocity.y, speed)
		car.angular_velocity = Vector3.ZERO
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
	var hit := int(Hooks.counts.get("player_run_over", 0)) > hits
	await _wait(0.4)
	var down: bool = me.knocked_downs > downs and me.stance == "bail"
	car.queue_free()
	await _wait(0.3)
	return {"hit": hit, "down": down}


func _vehicle(id: String, at: Vector3) -> Node3D:
	var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), _on(at, 0.8)), "transient": true})
	await _wait(1.2)
	return v


func _board(v: Node3D) -> void:
	me.global_position = v.global_position + Vector3(-2.0, 0, 0)
	await _wait(0.2)
	me.pending_vehicle = v
	v.request_enter()
	await _wait(0.8)


func _stage() -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = Vector3(0, FLOOR - 0.5, 0)


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(v.x, FLOOR + up, v.z)


func _say(ok: bool, what: String) -> void:
	print("CRASHJOLT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
