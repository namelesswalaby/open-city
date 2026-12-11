extends Node
## Test: S and the left trigger stop a car briskly (item 475).
##     host:  -- --host --stopping                    (needs no window)
##     guest: -- --join=127.0.0.1 --stopping=guest --port=N   (within 40 s of the host)
## On the airport's runway a car is driven up to 72 km/h, then let go to the player's own
## controls (Controls.driving(), the path a real key and pad take, not auto_drive's brake) and the
## "brake, reverse" pedal held: once as the key S (Input.action_press), once as the pad's left
## trigger pulled all the way (a joypad motion event, through the InputMap's dead zone and the
## "trigger" curve). Prints the distance and time to a stop. A real car on a dry road stops from
## 72 km/h in some 25 m (8 m/s/s); the pedal must stop it within STOP_M, the trigger as well as
## the key, and once stopped, still held, it must back up (the same pedal is reverse).
## Then the guest does the same with the key on its own (predicted) sedan.
## --stopping-break=pedal: the old way (the pedal only the engine pushing backward), so it goes red.

const ROAD_Z := -400.0      # the airport's runway (see tools/flight.gd)
const RUNWAY_WEST := 1262.0
const CARS := ["base:sedan"]          # the cars held to STOP_M; the others are printed
const ALSO := ["base:pickup", "base:van", "base:borg_220"]
const FROM := 20.0          # m/s (72 km/h)
const STOP_M := 25.0        # metres from FROM, at most (the old way, the engine alone pushing back, took 28.5 m)
const GUEST_X := 900.0

var main: Node
var fails := 0
var verdicts := 0
var _break := false
var _guest_said: Array = []


func run(m: Node, mode: String = "") -> void:
	main = m
	name = "StoppingTest"
	_break = "--stopping-break=pedal" in OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if mode == "guest":
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	var slot := 0
	for id: String in CARS + ALSO:
		if not Mods.defs.has(id):
			_verdict(false, "%s is in the mods" % id)
			continue
		for how in ["key", "trigger"]:
			var r: Dictionary = await _stop(id, how, RUNWAY_WEST + 40.0 + (slot % 4) * 200.0)
			slot += 1
			if r.is_empty():
				_verdict(false, "%s: could be spawned and driven (%s)" % [id, how])
				continue
			print("STOPPING %s %s: from %.1f m/s stopped in %.1f m and %.2f s (%.1f m/s/s); pedal %.2f, wheel brake %.1f, engine %.0f; then backing at %.1f m/s" % [
				id, how, r["v0"], r["far"], r["took"], r["v0"] / maxf(0.01, r["took"]), r["pedal"], r["wheel_brake"], r["engine"], r["back"]])
			if not id in CARS:
				continue
			_verdict(r["v0"] > FROM - 0.5, "%s (%s) got up to speed (%.1f m/s)" % [id, how, r["v0"]])
			_verdict(r["pedal"] > 0.99, "%s: the %s reaches the car whole (%.2f of the pedal)" % [id, how, r["pedal"]])
			_verdict(r["stopped"] and r["far"] < STOP_M, "%s: the %s held stops it from 72 km/h within %.0f m (%.1f m, %.2f s)" % [id, how, STOP_M, r["far"], r["took"]])
			_verdict(r["wheel_brake"] > float(Mods.defs[id].get("brake", 40.0)) * 0.99 and r["engine"] == 0.0, "%s: the %s at speed is the wheel brakes (%.1f) with the engine let off (%.0f N), not reverse" % [id, how, r["wheel_brake"], r["engine"]])
			_verdict(r["back"] < -0.5, "%s: still held once stopped, the %s backs it up (%.1f m/s)" % [id, how, r["back"]])
	var waited := 0.0
	while _guest_said.is_empty() and waited < 90.0:
		await get_tree().physics_frame
		waited += get_physics_process_delta_time()
	_verdict(not _guest_said.is_empty(), "a guest joined and braked (%.0f s waited)" % waited)
	for said: Array in _guest_said:
		_verdict(bool(said[0]), "guest: " + str(said[1]))
	print("STOPPING: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", ": ", what)


@rpc("any_peer", "reliable")
func guest_said(ok: bool, what: String) -> void:
	_guest_said.append([ok, what])


func _guest_half() -> void:
	await _wait(3.0)
	var said: Array = []
	var r: Dictionary = await _stop("base:sedan", "key", RUNWAY_WEST + GUEST_X)
	if r.is_empty():
		said.append([false, "could spawn and drive a sedan"])
	else:
		print("STOPPING guest sedan key: %s" % r)
		said.append([r["predicted"], "its own sedan is predicted (simulated on the guest)"])
		said.append([r["v0"] > FROM - 0.5, "got up to speed (%.1f m/s)" % r["v0"]])
		said.append([r["wheel_brake"] > 39.0 and r["engine"] == 0.0, "S at speed is its own copy's wheel brakes (%.1f) with the engine let off (%.0f N)" % [r["wheel_brake"], r["engine"]]])
		said.append([r["stopped"] and r["far"] < STOP_M, "S held stops its sedan from 72 km/h within %.0f m (%.1f m, %.2f s)" % [STOP_M, r["far"], r["took"]]])
	for s: Array in said:
		print("STOPPING guest ", "ok" if s[0] else "FAIL", ": ", s[1])
		rpc_id(1, "guest_said", s[0], s[1])
	var bad := 0
	for s: Array in said:
		if not s[0]:
			bad += 1
	print("STOPPING guest: ", "PASS" if bad == 0 and not said.is_empty() else "FAIL (%d)" % bad)
	await _wait(1.5)
	get_tree().quit()


## Up to FROM by auto_drive, then auto_drive let go and the pedal held by `how`, the real way in.
func _stop(id: String, how: String, from_x: float) -> Dictionary:
	var me: Node3D = main.local_player()
	var car: Node3D = await _spawn(id, Vector3(from_x, 0.6, ROAD_Z))
	if car == null:
		return {}
	if _break:
		car.back_brakes = false
	var t := 0.0
	while _forward(car) < FROM and t < 20.0:
		me.auto_drive = Vector3(1, _straight(car), 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var out := {"v0": _forward(car), "far": 0.0, "took": 0.0, "stopped": false, "pedal": 0.0, "wheel_brake": 0.0, "engine": 0.0, "back": 0.0,
		"predicted": bool(car.get("predicting"))}
	me.auto_drive = null
	_press(how, true)
	var from: Vector3 = car.global_position
	t = 0.0
	while t < 12.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if t > 0.2 and t < 0.6:
			out["pedal"] = maxf(out["pedal"], -float(car.in_throttle))
			out["wheel_brake"] = maxf(out["wheel_brake"], float(car.brake))
			out["engine"] = float(car.engine_force)
		if _forward(car) < 0.3:
			out["stopped"] = true
			break
	out["far"] = (car.global_position - from).length()
	out["took"] = t
	var w := 0.0
	while w < 1.5:
		await get_tree().physics_frame
		w += get_physics_process_delta_time()
	out["back"] = _forward(car)
	_press(how, false)
	await _leave(car)
	return out


## The pedal as the key S, or as the pad's left trigger all the way (down) or let go.
func _press(how: String, down: bool) -> void:
	if how == "key":
		if down:
			Input.action_press("drive_back", 1.0)
		else:
			Input.action_release("drive_back")
		return
	var e := InputEventJoypadMotion.new()
	e.device = 0
	e.axis = JOY_AXIS_TRIGGER_LEFT
	e.axis_value = 1.0 if down else 0.0
	Input.parse_input_event(e)


func _forward(car: Node3D) -> float:
	return car.linear_velocity.dot(car.global_basis.z)


func _spawn(id: String, at: Vector3) -> Node3D:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(at.x - 4.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)               # the airport is built round the player
	var where: Vector3 = main.ground(at)
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.0)
	var car: Node3D = main.find_entity(id, where, 3.0)
	if car == null:
		print("STOPPING ", id, ": could not be spawned")
		return null
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)
	if me.vehicle != car:
		print("STOPPING ", id, ": could not get in")
	return car


func _leave(car: Node3D) -> void:
	var me: Node3D = main.local_player()
	me.auto_drive = null
	me._use()
	await _wait(0.6)
	main.rpc_id(1, "request_remove", str(car.name))
	await _wait(0.4)


func _straight(car: Node3D) -> float:
	return clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
