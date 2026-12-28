extends Node
## Test: the steering is not jerky (item 628; walaby, 2026-12-18 18:29: "we need to fix the
## steering as it exists cuz its way too jerky on both keyboard and controller").
##     -- --host --steerfeel          (needs no window)
##     -- --host --steerfeel --steerfeel-break    the same with the numbers before item 628 (must FAIL)
## A sedan on the airport's runway, held at walking pace (2 m/s) and then at 30 m/s. At each
## speed: the steer key held (A) until the wheels stop, then let go; and the stick pushed
## to the stop at once, then let go. For each it prints how far the wheels went (a share of
## the car's full lock), how long from the middle to there and back, and the biggest step in
## one physics step. The verdicts (core/controls.gd "steering", the controls file's numbers):
##   at walking pace a key still reaches full lock, in 0.25 to 0.45 s, and comes back no slower;
##   at 30 m/s a key takes at least 0.4 s to reach its lock, the lock is at most 0.6 of full,
##   and the stick snapped over takes at least 0.25 s and never jumps more than 0.03 rad a step.
## Ends STEERFEEL: PASS or FAIL. A driver's hands are the judge of how it feels: this checks
## the sums.

const Controls := preload("res://core/controls.gd")
const ROAD_Z := -400.0      # the airport's runway (as tools/pad_feel.gd): flat, nothing to hit
const RUNWAY_WEST := 1262.0
## The steering numbers before item 628 (for --steerfeel-break).
const OLD := {"rate": 2.5, "rate_max": 9.0, "follow": 1.2, "key_jump": 0.4,
	"fast_rate": 2.5, "fast_rate_max": 9.0, "fast_lock": 1.0, "centre": 1.0}

var main: Node
var fails := 0
var verdicts := 0
var car: Node3D
var speed := 0.0


func run(m: Node, old := false) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	if old:
		Controls.steering.merge(OLD, true)
	await _wait(0.5)
	car = await _spawn("base:sedan", RUNWAY_WEST + 80.0)
	if car == null:
		_verdict(false, "a sedan is spawned and the player gets in")
	else:
		var dt := get_physics_process_delta_time()
		print("STEERFEEL sedan: max_steer %.2f rad, a physics step %.4f s, steering %s" % [car.max_steer, dt, Controls.steering])
		for v: float in [2.0, 30.0]:
			speed = v
			var key: Dictionary = await _hold(func(d): _key(KEY_A, d))
			var stick: Dictionary = await _hold(func(d): _axis(JOY_AXIS_LEFT_X, -1.0 if d else 0.0))
			print("STEERFEEL at %.0f m/s, key held:  to %.2f of full lock in %.2f s, back in %.2f s, biggest step %.3f rad" % [v, key["reach"], key["out"], key["back"], key["step"]])
			print("STEERFEEL at %.0f m/s, stick snapped: to %.2f of full lock in %.2f s, back in %.2f s, biggest step %.3f rad" % [v, stick["reach"], stick["out"], stick["back"], stick["step"]])
			if v < 5.0:
				_verdict(key["reach"] > 0.98, "at walking pace a key still turns to full lock (%.2f)" % key["reach"])
				_verdict(key["out"] >= 0.25 and key["out"] <= 0.45, "at walking pace a key takes 0.25 to 0.45 s to full lock (%.2f s)" % key["out"])
				_verdict(key["back"] <= key["out"] + 0.02, "and the wheels come back no slower than they went (%.2f s back, %.2f out)" % [key["back"], key["out"]])
				_verdict(stick["reach"] > 0.98, "at walking pace the stick still turns to full lock (%.2f)" % stick["reach"])
			else:
				_verdict(key["out"] >= 0.4, "at 30 m/s a key takes at least 0.4 s to reach its lock (%.2f s)" % key["out"])
				_verdict(key["reach"] <= 0.6, "at 30 m/s the lock is at most 0.6 of full (%.2f)" % key["reach"])
				_verdict(stick["out"] >= 0.25, "at 30 m/s the stick snapped over takes at least 0.25 s (%.2f s)" % stick["out"])
				_verdict(stick["step"] <= 0.03, "at 30 m/s no step of the wheels is over 0.03 rad (%.3f)" % stick["step"])
				_verdict(key["back"] <= key["out"] + 0.02, "and the wheels come back no slower than they went (%.2f s back, %.2f out)" % [key["back"], key["out"]])
			for frames: int in [3, 4, 12]:
				var sweep: Dictionary = await _hold(func(d): _axis(JOY_AXIS_LEFT_X, -1.0 if d else 0.0), frames)
				print("STEERFEEL at %.0f m/s, %d-frame stick ramp: inputs %s, rates %s, lock %.2f, out %.3f s, back %.3f s, step %.3f rad" %
					[v, frames, sweep["input"], sweep["rates"], sweep["reach"], sweep["out"], sweep["back"], sweep["step"]])
				_verdict(absf(float(sweep["reach"]) - float(stick["reach"])) <= 0.02 and sweep["out"] > 0.0 and sweep["back"] > 0.0,
					"the %d-frame sweep reaches the same lock as a snapped stick and returns to centre" % frames)
				if v > 5.0:
					_verdict(sweep["step"] <= 0.03, "the %d-frame sweep at 30 m/s stays within 0.03 rad a step" % frames)
	print("STEERFEEL: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


## Press (press.call(true)) and hold until the wheels have stopped moving, then let go
## (press.call(false)) until they are back in the middle; the car held at `speed` throughout.
func _hold(press: Callable, ramp := 0) -> Dictionary:
	await _steady(0.6)
	var dt := get_physics_process_delta_time()
	var last: float = car.steering
	var step := 0.0
	var trace: Array = []
	var inputs := []
	var rates := []
	if ramp == 0:
		press.call(true)
	for i in int(1.5 / dt):
		if i < ramp:
			_axis(JOY_AXIS_LEFT_X, -float(i + 1) / ramp)
		await _held()
		if i <= ramp:
			inputs.append(snappedf(car.in_steer, 0.001))
			rates.append(snappedf(absf(car.steering - last) / dt, 0.001))
		step = maxf(step, absf(car.steering - last))
		last = car.steering
		trace.append(absf(car.steering))
	var top: float = trace[-1]
	var out := 0.0
	for i in trace.size():
		if trace[i] >= top * 0.98:
			out = (i + 1) * dt
			break
	press.call(false)
	var back := 0.0
	for i in int(1.5 / dt):
		await _held()
		step = maxf(step, absf(car.steering - last))
		last = car.steering
		if back == 0.0 and absf(car.steering) <= top * 0.02:
			back = (i + 1) * dt
	return {"reach": top / car.max_steer, "out": out, "back": back, "step": step, "input": inputs, "rates": rates}


## Hold the car straight down the runway at `speed` for `seconds`.
func _steady(seconds: float) -> void:
	for i in int(seconds / get_physics_process_delta_time()):
		await _held()


func _held() -> void:
	car.global_position.z = ROAD_Z
	car.global_basis = Basis(Vector3.UP, PI * 0.5)
	car.linear_velocity = car.global_basis.z * speed
	car.angular_velocity = Vector3.ZERO
	if car.global_position.x > RUNWAY_WEST + 1800.0:       # (back to the west end before the runway runs out)
		car.global_position.x = RUNWAY_WEST + 80.0
	await get_tree().physics_frame


func _spawn(id: String, x: float) -> Node3D:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(x - 4.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)
	var where: Vector3 = main.ground(Vector3(x, 0.6, ROAD_Z))
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.0)
	var found: Node3D = main.find_entity(id, where, 3.0)
	if found == null:
		return null
	me.pending_vehicle = found
	found.rpc_id(1, "request_enter")
	await _wait(0.8)
	return found if me.vehicle == found else null


func _axis(axis: int, value: float) -> void:
	var ev := InputEventJoypadMotion.new()
	ev.device = 0
	ev.axis = axis
	ev.axis_value = value
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _key(code: int, down: bool) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = code
	ev.pressed = down
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
