extends Node
## Test: a pad that feels like a pad (core/controls.gd "sticks" and "steering", core/rumble.gd).
##     -- --host --padfeel        (needs no window)
## Made pad events (Input.parse_input_event, as a pad in someone's hands sends them) at 0.1,
## 0.3, 0.6 and 1.0 on the left stick and on each trigger, read the way the player reads
## them, and then driven: in a car through the player's own controls, and in a bike, a tank
## and an aircraft. Each verdict on the reading and the steering is also worked out for the
## reading before this change (Input.get_axis with the actions' dead zones, the wheels at a
## fixed 2.5 a second) and printed as "old: ok" or "old: FAIL", so it is seen that the
## verdict can fail. Then the rumble: a made crash, a soft slowing that is not one, a shot
## from a pistol and from a tank, being hurt, the engine's hum, the light bar's colours, the
## options' slider, and nothing sent to a pad when there is none. Ends PADFEEL: PASS or FAIL.
## A real pad in someone's hands is the judge of how it feels: this checks the sums.

const Controls := preload("res://core/controls.gd")
const Rumble := preload("res://core/rumble.gd")
const Options := preload("res://core/options.gd")
const STEPS := [0.1, 0.3, 0.6, 1.0]
const ROAD_Z := -400.0      # the airport's runway (as tools/handbrake.gd): flat, nothing to hit
const RUNWAY_WEST := 1262.0
const OLD_RATE := 2.5       # the wheels' fixed rate before this change (radians a second)

var main: Node
var fails := 0
var verdicts := 0
var old_prop := {}          # what the old reading made of each row: in proportion or not


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	await _wait(0.5)
	_reading()
	await _in_car()
	for id: String in ["base:motorcycle", "base:tank", "base:plane"]:
		await _other(id)
	await _rumble_on_foot()
	_light_and_options()
	print("PADFEEL: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


# --- the reading: no vehicle, just what the code makes of the stick and the triggers ---
func _reading() -> void:
	var rows := {"steer": [[], []], "steer_r": [[], []], "throttle": [[], []], "brake": [[], []], "walk": [[], []]}
	for v: float in STEPS:
		_axis(JOY_AXIS_LEFT_X, -v)
		rows["steer"][0].append(Controls.driving()["steer"])
		rows["steer"][1].append(Input.get_axis("steer_right", "steer_left"))
		rows["walk"][0].append(Controls.move_vector().length())
		rows["walk"][1].append(Input.get_vector("move_left", "move_right", "move_fwd", "move_back").length())
		_axis(JOY_AXIS_LEFT_X, v)
		rows["steer_r"][0].append(-float(Controls.driving()["steer"]))
		rows["steer_r"][1].append(-Input.get_axis("steer_right", "steer_left"))
		_axis(JOY_AXIS_LEFT_X, 0.0)
		_axis(JOY_AXIS_TRIGGER_RIGHT, v)
		rows["throttle"][0].append(Controls.driving()["throttle"])
		rows["throttle"][1].append(Input.get_axis("drive_back", "drive_fwd"))
		_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
		_axis(JOY_AXIS_TRIGGER_LEFT, v)
		rows["brake"][0].append(-float(Controls.driving()["throttle"]))
		rows["brake"][1].append(-Input.get_axis("drive_back", "drive_fwd"))
		_axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	for what in rows:
		var now: Array = rows[what][0]
		var old: Array = rows[what][1]
		print("PADFEEL %s at %s: now %s, old %s" % [what, STEPS, _r(now), _r(old)])
		old_prop[what] = _proportional(old)
		_verdict(_proportional(now), _proportional(old),
			"%s: every push from 0.1 to 1.0 counts, more for more, all of it at 1.0 and less before (%s)" % [what, _r(now)])
	# a key is all or nothing, as before
	_key(KEY_A, true)
	var key_steer: float = Controls.driving()["steer"]
	_key(KEY_A, false)
	_verdict(is_equal_approx(key_steer, 1.0), true, "the A key still steers all the way (%.2f)" % key_steer)


## In proportion: each step gives something, more than the one before, the last all of it.
func _proportional(vals: Array) -> bool:
	if vals.size() != STEPS.size():
		return false
	for i in vals.size():
		if float(vals[i]) <= 0.0:
			return false
		if i > 0 and float(vals[i]) <= float(vals[i - 1]):
			return false
		if i < vals.size() - 1 and float(vals[i]) >= 0.999:
			return false
	return absf(float(vals[-1]) - 1.0) < 0.001


# --- in a car, through the player's own controls ---
func _in_car() -> void:
	var me: Node3D = main.local_player()
	var car: Node3D = await _spawn("base:sedan", RUNWAY_WEST + 80.0)
	if car == null:
		_verdict(false, null, "a car is spawned and the player gets in")
		return
	var max_steer: float = car.max_steer
	# Hold each step: the wheels settle where the stick is, in proportion.
	var settled: Array = []
	var biggest := 0.0
	var rate_top := float(Controls.steering.get("rate_max", 9.0)) * Controls.rate_scale
	var last: float = car.steering
	for v: float in STEPS:
		_axis(JOY_AXIS_LEFT_X, -v)
		for i in 30:
			await get_tree().physics_frame
			biggest = maxf(biggest, absf(car.steering - last))
			last = car.steering
		settled.append(car.steering / max_steer)
	print("PADFEEL car wheels held at %s: %s of full lock (the stick shaped: %s)" % [STEPS, _r(settled), _r(STEPS.map(func(s): return Controls.shape(s, "steer")))])
	var match_ok := true
	for i in STEPS.size():
		match_ok = match_ok and absf(float(settled[i]) - Controls.shape(STEPS[i], "steer")) < 0.02
	_verdict(match_ok and _proportional(settled), old_prop.get("steer", false),
		"the car's wheels settle in proportion to the stick, read by the player's own controls (%s)" % _r(settled))
	var step_max := rate_top * get_physics_process_delta_time() * 1.05
	_verdict(biggest <= step_max, true,
		"no jump between steps bigger than the fastest rate allows (%.3f rad, at most %.3f)" % [biggest, step_max])
	# A stick swung fast, from the middle to the stop in 0.12 s: the wheels keep up.
	var fast: Dictionary = await _swing(car, false)
	var slow_old: Dictionary = await _swing(car, true)
	print("PADFEEL fast swing: now %s, at the old fixed rate %s" % [fast, slow_old])
	_verdict(fast["at_full"] > 0.85, slow_old["at_full"] > 0.85,
		"a stick swung to the stop in 0.12 s: the wheels are %.0f%% of the way there 0.05 s later (at the old fixed rate, %.0f%%)" % [fast["at_full"] * 100.0, slow_old["at_full"] * 100.0])
	_verdict(fast["jump"] <= step_max, true, "and still no jump bigger than the fastest rate (%.3f rad)" % fast["jump"])
	# A key: the old rate, not the stick's.
	_axis(JOY_AXIS_LEFT_X, 0.0)
	await _frames(40)
	var before: float = car.steering
	_key(KEY_A, true)
	await _frames(1)
	var first: float = absf(car.steering - before)
	await _frames(3)
	_key(KEY_A, false)
	var key_step := float(Controls.steering.get("rate", 2.5)) * Controls.rate_scale * get_physics_process_delta_time()
	_verdict(first <= key_step * 1.05 and first > 0.0, true,
		"a key turns the wheels at the slow rate, as before (%.3f rad in a step, at most %.3f)" % [first, key_step])
	# The triggers: throttle and brake by how far they are pulled.
	var thr: Array = []
	for v: float in STEPS:
		_axis(JOY_AXIS_TRIGGER_RIGHT, v)
		await _frames(2)
		thr.append(car.in_throttle)
	_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	var brk: Array = []
	for v: float in STEPS:
		_axis(JOY_AXIS_TRIGGER_LEFT, v)
		await _frames(2)
		brk.append(-float(car.in_throttle))
	_axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	_verdict(_proportional(thr), old_prop.get("throttle", false), "the right trigger is the car's throttle by how far it is pulled (%s)" % _r(thr))
	_verdict(_proportional(brk), old_prop.get("brake", false), "the left trigger is its brake and reverse by how far it is pulled (%s)" % _r(brk))
	# Rumble: the engine hums, a made crash is felt by its force, braking is not a crash.
	await _frames(3)
	var hum := Rumble.felt
	_verdict(hum.x > 0.0, false, "the engine's hum is felt while driving (weak %.3f, strong %.3f)" % [hum.x, hum.y])
	var want: Dictionary = Controls.rumble.get("events", {}).get("crash", {})
	var dt := get_physics_process_delta_time()
	var soft: Array = await _jolt(car, 6.0, 5.8)          # 12 m/s a second: hard braking, not a crash
	_verdict(soft.is_empty(), true, "slowing as hard brakes do is not felt as a crash (%d jolts)" % soft.size())
	var crash: Array = await _jolt(car, 20.0, 0.0)         # 20 m/s gone in one step: a wall
	_verdict(crash.size() == 1 and _same(crash[0], want, 1.0), false,
		"a made crash at 20 m/s is one jolt at the data's full strength (%s; the data says %s)" % [crash, want])
	var knock: Array = await _jolt(car, 8.0, 4.0)          # 4 m/s gone in a step: a knock
	var knock_amount := Rumble.crash_amount(4.0 / dt)
	var got := float(knock[0][2]) / maxf(float(want.get("strong", 1.0)), 0.001) if knock.size() == 1 else -1.0
	_verdict(knock.size() == 1 and absf(got - knock_amount) < 0.1 and got < 0.6 and _same(knock[0], want, got), false,
		"a knock is felt less, by its force (%s: %.2f of full, %.2f expected from 4 m/s in a step)" % [knock, got, knock_amount])
	await _leave(car)


## Bring the car to `from` m/s and hold it there long enough to be the last crash's past,
## then change it to `to` in one step: the crash jolts that change asks for.
func _jolt(car: Node3D, from: float, to: float) -> Array:
	for i in 30:
		car.linear_velocity = car.global_basis.z * from
		await _frames(1)
	Rumble.asked.clear()
	car.linear_velocity = car.global_basis.z * to
	await _frames(3)
	return Rumble.asked.filter(func(a): return a[0] == "crash")


## Swing the stick from the middle to the left stop over 0.12 s, and see how far the
## wheels have got 0.05 s after it arrived. old: with the wheels at the old fixed rate.
func _swing(car: Node3D, old: bool) -> Dictionary:
	_axis(JOY_AXIS_LEFT_X, 0.0)
	await _frames(40)
	var keep: Dictionary = Controls.steering.duplicate()
	if old:
		Controls.steering["rate"] = OLD_RATE
		Controls.steering["rate_max"] = OLD_RATE
	var dt := get_physics_process_delta_time()
	var frames := int(ceil(0.12 / dt))
	var jump := 0.0
	var last: float = car.steering
	for i in frames:
		_axis(JOY_AXIS_LEFT_X, -float(i + 1) / frames)
		await _frames(1)
		jump = maxf(jump, absf(car.steering - last))
		last = car.steering
	for i in int(ceil(0.05 / dt)):
		await _frames(1)
		jump = maxf(jump, absf(car.steering - last))
		last = car.steering
	var out := {"at_full": snappedf(car.steering / car.max_steer, 0.01), "jump": snappedf(jump, 0.001)}
	Controls.steering = keep
	_axis(JOY_AXIS_LEFT_X, 0.0)
	await _frames(40)
	return out


# --- a bike, a tank, an aircraft: the same reading reaches each ---
func _other(id: String) -> void:
	if not Mods.defs.has(id):
		_verdict(false, null, "%s is in the mods" % id)
		return
	var car: Node3D = await _spawn(id, RUNWAY_WEST + 300.0)
	if car == null:
		_verdict(false, null, "%s is spawned and the player gets in" % id)
		return
	_axis(JOY_AXIS_TRIGGER_RIGHT, 0.3)
	_axis(JOY_AXIS_LEFT_X, -0.6)
	await _frames(3)
	var thr: float = car.in_throttle
	var st: float = car.in_steer
	_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	_axis(JOY_AXIS_LEFT_X, 0.0)
	var want_t := Controls.shape(0.3, "trigger")
	var want_s := Controls.shape(0.6, "steer")
	_verdict(absf(thr - want_t) < 0.01 and absf(st - want_s) < 0.01, null,
		"%s: the right trigger at 0.3 and the stick at 0.6 reach it as %.2f and %.2f (shaped: %.2f, %.2f)" % [id, thr, st, want_t, want_s])
	if not car.tank.is_empty():
		Rumble.asked.clear()
		main.local_player().auto_aim = Vector2.ZERO
		main.local_player()._gun_click = true
		await _frames(2)
		var gun: Array = Rumble.asked.filter(func(a): return a[0] == "big_gun")
		_verdict(gun.size() == 1 and _same(gun[0], Controls.rumble.get("events", {}).get("big_gun", {}), 1.0), false,
			"the tank's gun is felt at the data's strength (%s)" % [gun])
		main.local_player().auto_aim = null
	await _leave(car)


# --- on foot: a pistol shot, and being hurt ---
func _rumble_on_foot() -> void:
	var me: Node3D = main.local_player()
	if me.cam == null:          # (headless: the player has no camera; _fire aims from one)
		var arm := SpringArm3D.new()
		var cam := Camera3D.new()
		me.add_child(arm)
		arm.add_child(cam)
		me.arm = arm
		me.cam = cam
	await _frames(2)
	Rumble.asked.clear()
	var pistol := ""
	for id in main.combat.weapons:
		if str(id).ends_with("pistol"):
			pistol = str(id)
	me._next_fire = 0.0
	me._fire(pistol)
	var shot: Array = Rumble.asked.filter(func(a): return a[0] == "shot")
	_verdict(pistol != "" and shot.size() == 1 and _same(shot[0], Controls.rumble.get("events", {}).get("shot", {}), 1.0), false,
		"a pistol shot is felt at the data's strength (%s, %s)" % [pistol, shot])
	Rumble.asked.clear()
	var hp: float = main.combat.health_of(me.peer_id)
	main.combat.health[me.peer_id] = hp - 20.0
	await _frames(2)
	var hit: Array = Rumble.asked.filter(func(a): return a[0] == "hit")
	_verdict(hit.size() == 1, false, "being hurt by 20 is felt (%s)" % [hit])
	main.combat.health[me.peer_id] = hp


# --- the light bar, the options, and no pad ---
func _light_and_options() -> void:
	var l: Dictionary = Controls.rumble.get("light", {})
	var off := Color.from_string(str(l.get("off", "#000000")), Color.BLACK)
	_verdict(Rumble.light_color(0, 1.3) == off, false, "the light bar is dark when nobody wants you")
	var changes := []
	for stars in [1, 5]:
		var n := 0
		var was := Rumble.light_color(stars, 0.0)
		for i in 300:
			var c := Rumble.light_color(stars, i / 100.0)
			if c != was:
				n += 1
				was = c
		changes.append(n)
	_verdict(changes[0] > 0 and changes[1] > changes[0] * 2, false,
		"wanted, it flashes the police's colours, faster with more stars (%d changes in 3 s at one star, %d at five)" % changes)
	Options.set_pad("light", 0.0, false)
	_verdict(Rumble.light_color(3, 0.5) == off, false, "the options' box turns the light off")
	Options.set_pad("light", 1.0, false)
	Options.set_pad("rumble", 0.0, false)
	Rumble.play("shot")
	Rumble.step(get_physics_process_delta_time(), 0)
	var muted := Rumble.felt
	Options.set_pad("rumble", 1.0, false)
	_verdict(muted == Vector2.ZERO, false, "the options' rumble slider at 0 is off (%s)" % muted)
	Options.set_pad("dead", 3.0, false)
	var inside := Controls.shape(0.2, "steer")
	Options.set_pad("dead", 1.0, false)
	_verdict(inside == 0.0 and Controls.shape(0.2, "steer") > 0.0, false, "the options' dead zone reaches the steering (0.2 of the stick: %.3f at x3, %.3f at x1)" % [inside, Controls.shape(0.2, "steer")])
	_verdict(Input.get_connected_joypads().is_empty() and Rumble.sent == 0, false,
		"with no pad plugged in, nothing is sent to one (%d pads, %d messages)" % [Input.get_connected_joypads().size(), Rumble.sent])


# --- helpers ---
func _spawn(id: String, x: float) -> Node3D:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(x - 4.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)
	var where: Vector3 = main.ground(Vector3(x, 0.6, ROAD_Z))
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.0)
	var car: Node3D = main.find_entity(id, where, 3.0)
	if car == null:
		return null
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)
	return car if me.vehicle == car else null


func _leave(car: Node3D) -> void:
	_axis(JOY_AXIS_LEFT_X, 0.0)
	_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	_axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	main.local_player()._use()
	await _wait(0.6)
	main.rpc_id(1, "request_remove", str(car.name))
	await _wait(0.4)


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


## A jolt [name, weak, strong, seconds] is the data's at `amount`.
func _same(got: Array, want: Dictionary, amount: float) -> bool:
	return absf(float(got[1]) - minf(1.0, float(want.get("weak", -1.0)) * amount)) < 0.01 \
		and absf(float(got[2]) - minf(1.0, float(want.get("strong", -1.0)) * amount)) < 0.01 \
		and absf(float(got[3]) - float(want.get("seconds", -1.0))) < 0.001


func _r(vals: Array) -> String:
	return str(vals.map(func(v): return snappedf(float(v), 0.001)))


## old_ok: what the reading before this change gives (false where the thing did not exist: there was no rumble), null where it says nothing.
func _verdict(ok: bool, old_ok, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", " (old: ", "-" if old_ok == null else ("ok" if old_ok else "FAIL"), "): ", what)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
