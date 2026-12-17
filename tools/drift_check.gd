extends "res://tools/handbrake.gd"
## Run this scene with -- --solo --seed=574. Same runway and actual wheels as --handbrake.
## Compare a short pull followed by releasing the wheel, without automatic countersteering inputs.

func _ready() -> void:
	Net.no_capture = true
	call_deferred("_compare")

func _compare() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	for id in ["base:sedan", "example_car:kestrel"]:
		var before := await _tap(id, true)
		var after := await _tap(id, false)
		print("TAP ", id, " before ", before, " after ", after)
		if before.is_empty() or after.is_empty():
			_verdict(false, id+" car present")
			continue
		_verdict(after.peak >= 12 and after.peak < 60 and after.end < 6 and after.up > 0.82, id+" slide then catch")
		_verdict(after.speed > before.speed + 0.15 and after.speed < after.entry+4, id+" carries speed through release")
	print("DRIFT CHECK: ", "PASS" if fails == 0 else "FAIL")
	main.quit_quietly()

func _tap(id: String, old: bool) -> Dictionary:
	var me = main.local_player()
	var car = await _spawn(id, Vector3(RUNWAY_WEST + 85.0, 0.6, ROAD_Z))
	if car == null or me.vehicle != car:
		return {}
	if old:
		car.handbrake.drift.erase("assist")
		car.handbrake.drift.from = 10.0
	for i in 900:
		if car.linear_velocity.length() >= 16.8:
			break
		me.auto_drive = Vector3(1, _straight(car), 0)
		me.auto_hand = 0.0
		await get_tree().physics_frame
	var out := {"entry":car.linear_velocity.length(),"peak":0.0,"up":1.0}
	for i in 150:
		me.auto_drive = Vector3(0.72, -0.78 if i < 28 else 0.0, 0.0)
		me.auto_hand = 1.0 if i >= 4 and i < 22 else 0.0
		await get_tree().physics_frame
		var v: Vector3 = car.linear_velocity * Vector3(1,0,1)
		var slip := absf(rad_to_deg(v.signed_angle_to(car.global_basis.z * Vector3(1,0,1),Vector3.UP)))
		if i == 60:
			out.speed = v.length()
		out.peak = maxf(out.peak,slip)
		out.up = minf(out.up,car.global_basis.y.y)
		out.end = slip
	await _leave(car)
	return out
