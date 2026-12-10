extends Node
## Check (item 400, the robot player at its smallest; Ada's idea 1, agreed by walaby 2026-12-09):
## a robot plays the host's player at random for a set time, from a seed, through the same input
## a person gives (the keys' actions): it walks somewhere, goes to a car and gets in, drives about,
## gets out, and again. It logs one kind of fault: **stuck**, the player not moving for ten seconds
## while trying to (walking, going to a car, driving, or getting out). A real player turns from a
## wall and backs a car off one, and so does the robot, so a fault is a place it could not leave.
##     godot --headless --path . -- --host --roam --port=24611
##     ... --roam-seed=N       the seed (default 1): the same seed plays the same choices again
##     ... --roam-secs=S       how long it plays (default 150)
##     ... --roam-break        the stuck test fires on every ten seconds of trying, moved or not,
##                             so the check must FAIL (CONTRIBUTING.md: a check shown to fail)
## Each fault is one line, "ROAM FAULT stuck: ...", with the place, what the player was in, what
## it was doing and the seed, and the command that runs the same game again. Then one "ROAM ok" or
## "ROAM FAIL" line a verdict (it walked, got into a car, drove, got out, and was never stuck), and
## ROAM: PASS or ROAM: FAIL (n). The same seed is not the same frame for frame (traffic and people
## move by the clock), but the robot's choices are.

const SAMPLE := 0.5            # seconds between looks
const STUCK_FOR := 10.0        # trying this long ...
const STUCK_ROOM := 1.5        # ... without leaving a circle of this many metres: stuck
const BLOCKED_FOR := 2.0       # on foot, this long under half a metre: turn, as a person would
const CAR_BLOCKED_FOR := 3.0   # in a car, this long under a metre: back off
const CAR_LOOK := 80.0         # cars this near may be gone to
const MOST_LINES := 12         # fault lines printed at most (all are counted)

var main: Node
var me: Node3D
var rng := RandomNumberGenerator.new()
var seed_n := 1
var secs := 150.0
var broken := false
var failed := 0
var t := 0.0
var state := "walk"            # walk, seek, drive, leave
var trying := false
var samples: Array = []        # [time, position, trying]
var faults := 0
var walked := 0.0
var driven := 0.0
var entries := 0
var exits := 0
var spawned := 0
var last_pos := Vector3.ZERO
var made_last: Node3D = null


func run(m: Node) -> void:
	main = m
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--roam-seed="):
			seed_n = int(arg.get_slice("=", 1))
		elif arg.begins_with("--roam-secs="):
			secs = float(arg.get_slice("=", 1))
		elif arg == "--roam-break":
			broken = true
	rng.seed = seed_n
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	me.make_view()
	Rules.set_value("base:police", 0)          # a robot is not a criminal yet: the police are not what is tested
	await _wait(2.0)
	last_pos = _pos()
	print("ROAM seed %d for %.0f s from (%.0f, %.0f, %.0f)%s" % [seed_n, secs, last_pos.x, last_pos.y, last_pos.z, " (break: stuck fires on every ten seconds of trying)" if broken else ""])
	_sample_loop()                             # (runs beside the robot, keeping the time)
	while t < secs:
		var left := secs - t
		match state:
			"walk":
				await _walk(rng.randf_range(4.0, 12.0))
				state = "seek"
			"seek":
				await _seek()
			"drive":
				await _drive(minf(left, rng.randf_range(10.0, 25.0)))
				state = "leave"
			"leave":
				await _leave()
				state = "walk"
	_release_all()
	_say(walked >= 20.0, "it walked: %.0f m on foot" % walked)
	_say(entries >= 1, "it got into a car: %d time(s)%s" % [entries, " (%d brought to it, none parked near)" % spawned if spawned else ""])
	_say(driven >= 40.0, "it drove: %.0f m at the wheel" % driven)
	_say(exits >= 1, "it got out: %d time(s)" % exits)
	_say(faults == 0, "never stuck: %d stuck fault(s) in %.0f s (seed %d)" % [faults, secs, seed_n])
	print("ROAM: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("ROAM %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _press(action: String) -> void:       # a tap, as an event (the use key is read from events)
	for down in [true, false]:
		var ev := InputEventAction.new()
		ev.action = action
		ev.pressed = down
		ev.strength = 1.0 if down else 0.0
		Input.parse_input_event(ev)
		Input.flush_buffered_events()
		await get_tree().physics_frame


func _hold(action: String, down: bool) -> void:
	if down:
		Input.action_press(action)
	else:
		Input.action_release(action)


func _release_all() -> void:
	for a in ["move_fwd", "sprint", "drive_fwd", "drive_back", "steer_left", "steer_right"]:
		_hold(a, false)
	trying = false


func _pos() -> Vector3:
	return me.vehicle.global_position if me.vehicle != null else me.global_position


func _in() -> String:
	if me.vehicle != null:
		return "at the wheel of %s" % str(me.vehicle.def_id)
	return "dead" if me.dead else "on foot"


## Twice a second: how far it went, and the stuck test.
func _sample_loop() -> void:
	while t < secs and is_inside_tree():
		await _wait(SAMPLE)
		t += SAMPLE
		var p := _pos()
		var step := p.distance_to(last_pos)
		if step < 30.0:                        # (a respawn or a seat change is not a walk)
			if me.vehicle != null:
				driven += step
			elif not me.dead:
				walked += step
		last_pos = p
		if me.dead:
			samples.clear()
			continue
		samples.append([t, p, trying])
		while samples.size() > 1 and t - float(samples[0][0]) > STUCK_FOR:
			samples.pop_front()
		if t - float(samples[0][0]) < STUCK_FOR - 0.01:
			continue
		var stuck := true
		for s in samples:
			if not s[2] or (not broken and (s[1] as Vector3).distance_to(p) > STUCK_ROOM):
				stuck = false
				break
		if stuck:
			faults += 1
			if faults <= MOST_LINES:
				print("ROAM FAULT stuck: seed %d, %.1f s in, at (%.1f, %.1f, %.1f), %s, %s for %.0f s without leaving %.1f m; again: -- --host --roam --roam-seed=%d --roam-secs=%.0f" % [
					seed_n, t, p.x, p.y, p.z, _in(), _doing(), STUCK_FOR, STUCK_ROOM, seed_n, ceilf(t + 5.0)])
			samples.clear()


func _note(what: String) -> void:          # one line a step, so a seed's game can be followed
	var p := _pos()
	print("ROAM %5.1f s: %s at (%.0f, %.0f)" % [t, what, p.x, p.z])


func _doing() -> String:
	return {"walk": "walking", "seek": "walking to a car", "drive": "driving", "leave": "getting out"}.get(state, state)


## How far it went in the last `span` seconds (from the samples).
func _moved_in(span: float) -> float:
	var far := 0.0
	var p := _pos()
	for s in samples:
		if t - float(s[0]) <= span:
			far = maxf(far, (s[1] as Vector3).distance_to(p))
	return far


func _respawn_if_dead() -> void:
	if not me.dead:
		return
	_release_all()
	_note("dead")
	await _wait(3.0)
	while me.dead and t < secs:
		await _press("jump")
		await _wait(1.0)


func _face(heading: float) -> void:
	me.rotation.y = heading


## Walk on a heading for a while, turning away when held up.
func _walk(span: float) -> void:
	await _respawn_if_dead()
	_face(rng.randf_range(-PI, PI))
	_hold("sprint", rng.randf() < 0.4)
	_hold("move_fwd", true)
	trying = true
	var end := t + span
	var turned_at := t
	while t < end and t < secs and me.vehicle == null:
		await _wait(SAMPLE)
		if me.dead:
			await _respawn_if_dead()
			_hold("move_fwd", true)
			trying = true
		if t - turned_at >= BLOCKED_FOR and _moved_in(BLOCKED_FOR) < 0.5:
			_face(me.rotation.y + rng.randf_range(PI * 0.5, PI * 1.5))
			turned_at = t
	_release_all()


## The nearest car nobody drives, parked or still, within CAR_LOOK; null if none.
func _a_car() -> Node3D:
	var best: Node3D = null
	var best_d := CAR_LOOK
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.wrecked or int(v.driver_id) != 0 or not v.riders.has(0):      # (as the player's own use key asks)
			continue
		var def: Dictionary = Mods.defs.get(v.def_id, {})
		if not def.has("engine_force") or def.has("flight") or def.has("boat"):      # a road vehicle: the robot drives, it does not fly or sail yet
			continue
		if v is RigidBody3D and (v as RigidBody3D).linear_velocity.length() > 1.0:
			continue
		if v.global_position.y < me.global_position.y - 20.0 or v.global_position.y > me.global_position.y + 30.0:
			continue
		var d: float = v.global_position.distance_to(me.global_position)
		if d < best_d:
			best = v
			best_d = d
	return best


## Walk to a car and get in. None near, or none reached in 30 s: one is brought beside the player
## (counted), so that every seed drives.
func _seek() -> void:
	await _respawn_if_dead()
	var car := _a_car()
	var given_up := t + 30.0
	_hold("move_fwd", true)
	trying = true
	var turned_at := t
	var aside_until := -1.0
	while car != null and is_instance_valid(car) and t < given_up and t < secs and me.vehicle == null:
		var to: Vector3 = car.global_position - me.global_position
		if t >= aside_until:
			_face(atan2(-to.x, -to.z))
		if Vector2(to.x, to.z).length() < 4.0 and car.reach_from(me.global_position) < 4.0:
			_hold("move_fwd", false)
			await _press("use")
			await _wait(1.0)
			if me.vehicle != null:
				break
			_hold("move_fwd", true)
		await _wait(SAMPLE)
		if me.dead:
			await _respawn_if_dead()
			_hold("move_fwd", true)
			trying = true
		if t - turned_at >= BLOCKED_FOR and _moved_in(BLOCKED_FOR) < 0.5:
			_face(me.rotation.y + (PI * 0.5 if rng.randf() < 0.5 else -PI * 0.5))      # step round it
			aside_until = t + 1.5
			turned_at = t
		if not is_instance_valid(car) or int(car.driver_id) != 0 or car.wrecked:      # (taken, wrecked, or let go by the streets that keep it)
			car = _a_car()
	_release_all()
	if t >= secs:
		return
	if me.vehicle == null:
		var at: Vector3 = me.global_position - me.global_basis.z * 4.0
		var made: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, me.rotation.y + PI * 0.5), main.ground(at + Vector3.UP * 0.6) + Vector3.UP * 0.6), "transient": true})
		await _wait(1.0)
		if made != null:
			spawned += 1
			made_last = made
			me.pending_vehicle = made
			made.rpc_id(1, "request_enter")
			await _wait(1.0)
	if me.vehicle != null:
		entries += 1
		_note("into %s%s" % [str(me.vehicle.def_id), " (brought to it)" if made_last != null and me.vehicle == made_last else ""])
		state = "drive"
	else:
		state = "walk"


## Drive about: full throttle, the wheel turned now and then, backing off what it hits.
func _drive(span: float) -> void:
	var end := t + span
	var steer_at := t
	var blocked_at := t
	trying = true
	_hold("drive_fwd", true)
	while t < end and t < secs and me.vehicle != null:
		if t >= steer_at:
			_hold("steer_left", false)
			_hold("steer_right", false)
			var r := rng.randf()
			if r < 0.25:
				_hold("steer_left", true)
			elif r < 0.5:
				_hold("steer_right", true)
			steer_at = t + rng.randf_range(1.0, 4.0)
		await _wait(SAMPLE)
		if t - blocked_at >= CAR_BLOCKED_FOR and _moved_in(CAR_BLOCKED_FOR) < 1.0:
			_hold("drive_fwd", false)                 # back off, the wheel the other way
			var left := Input.is_action_pressed("steer_left")
			_hold("steer_left", not left)
			_hold("steer_right", left)
			_hold("drive_back", true)
			await _wait(2.0)
			_hold("drive_back", false)
			_hold("drive_fwd", true)
			blocked_at = t
			steer_at = t + 1.0
	_release_all()


## Get out: a tap of use (at speed it brakes and then gets out), again every two seconds.
func _leave() -> void:
	trying = true
	var given_up := t + STUCK_FOR + 5.0
	while me.vehicle != null and t < given_up and t < secs:
		await _press("use")
		await _wait(2.0)
	trying = false
	if me.vehicle == null:
		exits += 1
		_note("out")
