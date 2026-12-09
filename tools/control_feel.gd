extends Node
## Checks that the controls keep their feel (item 297; walaby, 2026-12-08, sent the words of three
## videos on what a port's cut-down controls lost, what a game's makers cut, and how a later one
## was made: we take the lessons, nothing of theirs). One part a run:
##     -- --host --controlfeel=hands    one press, one blow; nothing done you did not ask for; a press acts on the press
##     -- --host --controlfeel=camera   the look curve, one sensitivity everywhere, its weight, the vehicle views
##     -- --host --controlfeel=exit     a tap of use in a fast car stops it first; held, a bail at speed
##     -- --host --controlfeel=water    forward on the stick dives; a fall from height takes you under
##     ... --controlfeel-break=<what>   the fault a verdict guards against, made by the tool (CONTRIBUTING.md):
##                                      curve, weight, cine (camera); exit (exit); dive, plunge (water); autopunch (hands)
## Each prints one CONTROLFEEL line per verdict and ends with CONTROLFEEL <PART>: PASS or FAIL.
##
## Where the game already had a lesson, its own check is named here rather than repeated:
##   a trigger's pressure is a car's, a bike's, a tank's and an aircraft's throttle by degrees:
##   tools/pad_feel.gd (padfeel) "the right trigger is the car's throttle by how far it is pulled",
##   and its line for each other vehicle. Free look from a car and an aircraft is car_look
##   (core/player.gd _pad_step), tried here in the camera part.
## Not in the game, so not checked: a bicycle (pedalling), a forklift's forks, a tow hook, a
##   tipper's bed. When they come, their lift goes on the right stick by degrees (the item's words).

const CineCam := preload("res://core/cine_cam.gd")
const Controls := preload("res://core/controls.gd")
const Movement := preload("res://core/movement.gd")
const Options := preload("res://core/options.gd")

const FLOOR := 300.0
const AT := Vector3(-300.0, 0.0, -300.0)
const ROAD_Z := -400.0      # the airport's runway (tools/handbrake.gd)
const RUNWAY_WEST := 1262.0

var main: Node
var me: Node3D
var part := ""
var broken: Array = []     # every --controlfeel-break given (check.py gives a check's breaks together)
var failed := 0


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--controlfeel="):
			part = arg.get_slice("=", 1)
		elif arg.begins_with("--controlfeel-break="):
			broken.append(arg.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	me.make_view()          # (headless the player has no view and takes no input: tools/handplay.gd does the same)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	if broken.has("curve"):
		Controls.look["curve"] = 1.0
	if broken.has("weight"):
		Controls.look["weight"] = 0.0
	if broken.has("exit"):
		Movement.conf()["exit"]["stop_above"] = 9999.0
	if broken.has("dive"):
		Movement.conf()["swim"]["dive_look"] = 99.0
	match part:
		"hands":
			await _hands()
		"camera":
			await _camera()
		"exit":
			await _exit()
		"water":
			await _water()
		_:
			_say(false, "a part this tool knows (hands, camera, exit, water), not '%s'" % part)
	print("CONTROLFEEL %s: %s" % [part.to_upper(), "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("CONTROLFEEL %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _release() -> void:
	for a in ["move_fwd", "move_back", "sprint", "jump", "crouch", "fire", "aim", "use", "drive_fwd"]:
		if InputMap.has_action(a):
			Input.action_release(a)
	_axis(JOY_AXIS_RIGHT_X, 0.0)
	_axis(JOY_AXIS_RIGHT_Y, 0.0)


func _axis(axis: int, value: float) -> void:
	var ev := InputEventJoypadMotion.new()
	ev.device = 0
	ev.axis = axis
	ev.axis_value = value
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


## A button as the game hears it: an event (so _input sees it) and the action's state.
func _press(action: String, down: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = down
	ev.strength = 1.0 if down else 0.0
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _box(center: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = center
	return body


func _stand(at: Vector3) -> void:
	_release()
	me.rotation.y = 0.0
	me.global_position = at
	me.velocity = Vector3.ZERO
	await _wait(0.6)


# --- hands: (2) one press, one blow; (3) nothing you did not ask for; (4) a press acts on the press ---

func _hands() -> void:
	_box(AT + Vector3(0, FLOOR - 0.5, 0), Vector3(40, 1, 80))
	# (4) jump on the press: the body leaves the ground while the button is still down.
	await _stand(AT + Vector3(0, FLOOR + 0.2, 20))
	var on_floor_before: bool = me.is_on_floor()
	Input.action_press("jump")
	await _frames(3)
	var vy: float = me.velocity.y
	var still_held := Input.is_action_pressed("jump")
	Input.action_release("jump")
	_say(on_floor_before and still_held and vy > 1.0, "jump acts on the press: rising at %.1f m/s three steps after it, the button still down" % vy)
	await _wait(1.2)
	# (2) one press, one blow: fists up, nothing to pick up, the trigger held two seconds.
	me.set_hands(true)
	me.weapon = ""
	await _stand(AT + Vector3(0, FLOOR + 0.2, 20))
	var blows := 0
	var last: float = me._next_fire
	Input.action_press("fire")
	var t := 0.0
	while t < 2.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		if broken.has("autopunch") and int(t * 60.0) % 20 == 0:
			me._primary(true)              # the fault: a held button punching again and again
		if me._next_fire != last:
			blows += 1
			last = me._next_fire
	Input.action_release("fire")
	await _frames(2)
	_say(blows == 1, "one press, one blow: the trigger held 2 s with bare fists threw %d punch(es)" % blows)
	# Three presses, three blows (each waits out the fist's rate).
	blows = 0
	for i in 3:
		Input.action_press("fire")
		await _frames(3)
		if me._next_fire != last:
			blows += 1
			last = me._next_fire
		Input.action_release("fire")
		await _wait(0.8)
	_say(blows == 3, "three presses, three blows (%d)" % blows)
	# Fire acts on the press: the blow is thrown in the steps while the button is still down (counted above).
	# (3) no climbing just because you sprint into a wall: a 1.2 m wall (well within a climb), run at for 2 s.
	_box(AT + Vector3(0, FLOOR + 0.6, 10), Vector3(6, 1.2, 0.4))
	await _stand(AT + Vector3(0, FLOOR + 0.2, 16))
	var climbs_before: int = me.climbs
	var y0: float = me.global_position.y
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	var climbed_stance := false
	t = 0.0
	while t < 2.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		climbed_stance = climbed_stance or me.stance == "climb" or me.stance == "vault"
	_release()
	_say(me.climbs == climbs_before and not climbed_stance and me.global_position.y < y0 + 0.5,
		"sprinting into a 1.2 m wall for 2 s does not climb it (climbs %d, height %+.2f m)" % [me.climbs - climbs_before, me.global_position.y - y0])
	# And the jump does: so the wall is one that can be climbed, and the verdict above can fail.
	Input.action_press("move_fwd")
	Input.action_press("jump")
	await _wait(1.2)
	_release()
	_say(me.climbs == climbs_before + 1, "the jump at the same wall climbs it (the wall can be climbed)")
	# (3) nothing picked up by walking past it: a loose box walked through.
	var prop: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), AT + Vector3(0, FLOOR + 0.4, 2)), "transient": true}) if Mods.defs.has("base:crate") else null
	await _stand(AT + Vector3(0, FLOOR + 0.2, 6))
	Input.action_press("move_fwd")
	await _wait(2.0)
	_release()
	_say(me.held == null, "walking past%s picks nothing up (held: %s)" % [" a crate" if prop != null else "", me.held])
	if prop != null:
		prop.queue_free()
	# (3) every action can be cancelled: a climb under way, taken away by the use of another body
	# is not a lock. A climb lasts only its data's time (at most climb_time + climb_time_per_m x 2.4 s).
	var c: Dictionary = Movement.conf()["climb"]
	var longest := float(c["climb_time"]) + float(c["climb_time_per_m"]) * float(c["most"])
	_say(longest <= 1.5, "the longest climb lasts %.2f s, within 1.5 s: nothing holds you longer" % longest)
	me.set_hands(false)


# --- camera: (5) ---

func _camera() -> void:
	_box(AT + Vector3(0, FLOOR - 0.5, 0), Vector3(40, 1, 80))
	await _stand(AT + Vector3(0, FLOOR + 0.2, 20))
	print("CONTROLFEEL (the game: ui_open %s, camera %s, pad look x%.2f)" % [Net.ui_open, me.cam, Options.pad_look])
	# The curve: a slight push turns it slowly, a full push fast.
	_axis(JOY_AXIS_RIGHT_X, 0.35)
	var slight := Controls.look_step(1.0).x
	_axis(JOY_AXIS_RIGHT_X, 1.0)
	var full := Controls.look_step(1.0).x
	_axis(JOY_AXIS_RIGHT_X, 0.0)
	_say(full > 0.0 and slight > 0.0 and slight / full < 0.2,
		"a slight push (0.35) turns at %.0f%% of a full push's speed (curve %.1f in data; a straight line would give 24%%)" % [slight / maxf(full, 0.0001) * 100.0, float(Controls.look.get("curve", 0.0))])
	# The weight, by the clock: in the first 50 ms of a full push it turns well under what a stick with
	# no weight would (the full speed x 50 ms); 0.3 s on it turns at the full speed; let go, it turns on
	# a little in the next 50 ms rather than stopping dead.
	var span := 0.05
	var y0: float = me.rotation.y
	var t0 := Time.get_ticks_usec()
	_axis(JOY_AXIS_RIGHT_X, 1.0)
	await _wait(span)
	var first := absf(angle_difference(y0, me.rotation.y)) / (float(Time.get_ticks_usec() - t0) / 1e6)
	await _wait(0.3)
	var t_a := Time.get_ticks_usec()
	var y_a: float = me.rotation.y
	await _wait(0.25)
	var per_second := absf(angle_difference(y_a, me.rotation.y)) / (float(Time.get_ticks_usec() - t_a) / 1e6)
	var y2: float = me.rotation.y
	var t2 := Time.get_ticks_usec()
	_axis(JOY_AXIS_RIGHT_X, 0.0)
	await _wait(span)
	var after := absf(angle_difference(y2, me.rotation.y)) / (float(Time.get_ticks_usec() - t2) / 1e6)
	_say(first > 0.0 and first < full * 0.6, "the swing has weight: over its first 50 ms it turns at %.2f rad a second, under 60%% of the full %.2f" % [first, full])
	_say(per_second > full * 0.9 and per_second < full * 1.1, "and it reaches the stick's full speed: %.2f rad a second, of %.2f" % [per_second, full])
	_say(after > full * 0.15 and after < full, "let go, it settles rather than stopping dead: %.2f rad a second over the next 50 ms" % after)
	await _wait(0.5)
	# One sensitivity: on foot, aiming, first person, each turned by the same push.
	var on_foot := await _turn_once(func(): return me.rotation.y)
	me.set_hands(true)
	Input.action_press("aim")
	await _frames(3)
	var aiming := await _turn_once(func(): return me.rotation.y)
	Input.action_release("aim")
	me.set_hands(false)
	me.first_person = true
	me._update_camera()
	var first_p := await _turn_once(func(): return me.rotation.y)
	me.first_person = false
	me._update_camera()
	# In a car: the stick turns car_look, the free look.
	var car := await _get_in()
	var in_car := 0.0
	var cine_ok := false
	if car != null:
		in_car = await _turn_once(func(): return -float(me.car_look))
		# The cinematic camera among the vehicle views, for the driver too.
		cine_ok = CineCam.can(me) and not broken.has("cine")
		car.request_exit()
		await _wait(0.5)
		car.queue_free()
	var all := [on_foot, aiming, first_p, in_car]
	var lo: float = all.min()
	var hi: float = all.max()
	_say(lo > 0.0 and (hi - lo) / hi < 0.05, "the same push turns every view alike (rad in 0.4 s: on foot %.3f, aiming %.3f, first person %.3f, free look in a car %.3f)" % all)
	_say(car != null and in_car > 0.0, "the right stick looks round from a car (free look)")
	_say(cine_ok, "the cinematic camera is one of the driver's views (core/cine_cam.gd can)")


func _turn_once(read: Callable) -> float:
	await _wait(0.3)
	var a: float = read.call()
	_axis(JOY_AXIS_RIGHT_X, 0.6)
	await _wait(0.4)
	_axis(JOY_AXIS_RIGHT_X, 0.0)
	var b: float = read.call()
	await _wait(0.3)
	return absf(angle_difference(a, b))


func _get_in() -> Node3D:
	_release()
	me.position = main.ground(Vector3(RUNWAY_WEST + 56.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)                    # the airport is built round the player
	var where: Vector3 = main.ground(Vector3(RUNWAY_WEST + 60.0, 0.6, ROAD_Z))
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), where), "transient": true})
	await _wait(1.0)
	if car == null:
		return null
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)
	if me.vehicle != car:
		car.queue_free()
		return null
	return car


# --- exit: (4) a tap stops first, held bails out ---

func _exit() -> void:
	var ex: Dictionary = Movement.conf()["exit"]
	# A tap at speed: the car brakes, and we are out only once it has slowed.
	var car := await _up_to_speed()
	if car == null:
		_say(false, "a sedan to drive")
		return
	var v0: float = car.linear_velocity.length()
	me.auto_drive = null
	_press("use", true)
	await _frames(2)
	_press("use", false)
	var out_at := -1.0
	var t := 0.0
	while t < 8.0 and me.vehicle != null:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
	if me.vehicle == null:
		out_at = car.linear_velocity.length()
	_say(out_at >= 0.0 and out_at <= float(ex["out_below"]) + 0.5 and t > 0.3,
		"a tap of use at %.1f m/s stops the car first: out after %.1f s, the car then at %.1f m/s" % [v0, t, out_at])
	await _wait(0.5)
	car.queue_free()
	# Throttle cancels the stop: tapped, then the throttle, and we are still in.
	car = await _up_to_speed()
	if car != null:
		me.auto_drive = null
		_press("use", true)
		await _frames(2)
		_press("use", false)
		await _frames(6)
		Input.action_press("drive_fwd")
		await _wait(2.0)
		Input.action_release("drive_fwd")
		_say(me.vehicle == car and not me.stop_to_leave, "the throttle after the tap cancels it: still driving (%.1f m/s)" % car.linear_velocity.length())
		me._use()
		await _wait(0.5)
		car.queue_free()
	# Held at speed: a bail, out while it is still fast.
	car = await _up_to_speed()
	if car != null:
		var bails: int = me.bails_out
		me.auto_drive = null
		_press("use", true)
		t = 0.0
		while t < 2.0 and me.vehicle != null:
			await get_tree().physics_frame
			t += 1.0 / Engine.physics_ticks_per_second
		_press("use", false)
		var v_out: float = car.linear_velocity.length()
		_say(me.vehicle == null and me.bails_out == bails + 1 and v_out > float(ex["stop_above"]) and t <= float(ex["bail_hold"]) + 0.2,
			"held, use bails out at speed: out after %.2f s (the data's %.2f) with the car at %.1f m/s" % [t, float(ex["bail_hold"]), v_out])
		await _wait(0.5)
		car.queue_free()
	# Slow or still, a tap is out at once, as always.
	car = await _get_in()
	if car != null:
		await _wait(0.5)
		_press("use", true)
		await _frames(2)
		_press("use", false)
		await _frames(2)
		_say(me.vehicle == null, "standing still, a tap of use is out at once")
		car.queue_free()


func _up_to_speed() -> Node3D:
	var car := await _get_in()
	if car == null:
		return null
	var t0 := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t0 < 4000000:
		me.auto_drive = Vector3(1, clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4), 0)
		await get_tree().physics_frame
	me.auto_drive = Vector3(0.3, clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4), 0)
	await _frames(2)
	return car


# --- water: (6) ---

func _water() -> void:
	var sea := _find_sea()
	if sea[1] == Vector3.ZERO:
		_say(false, "deep water found")
		return
	var at: Vector3 = sea[0]
	var level := float(main.city.water_level)
	var swim: Dictionary = Movement.conf()["swim"]
	# Afloat at the surface: forward with the camera level swims along the top.
	await _settle(at)
	me.pitch = 0.0
	Input.action_press("move_fwd")
	await _wait(2.0)
	_release()
	_say(me.stance == "swim", "forward with the camera level swims on the top (%s)" % me.stance)
	# Looking down, forward dives.
	await _settle(at)
	me.pitch = -0.8
	var deepest := 0.0
	Input.action_press("move_fwd")
	var t := 0.0
	while t < 2.5:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		deepest = maxf(deepest, me.water_depth())
	_release()
	_say(me.stance == "dive" and deepest > float(swim["float"]) + float(swim["under"]) + 0.5,
		"looking down, forward on the stick dives: %s, the feet %.1f m under" % [me.stance, deepest])
	# Under water, looking up, forward comes up.
	me.pitch = 0.8
	Input.action_press("move_fwd")
	await _wait(2.5)
	_release()
	me.pitch = 0.0
	_say(me.water_depth() < deepest - 1.0, "under water, looking up, forward rises (%.1f m, from %.1f)" % [me.water_depth(), deepest])
	# A fall from 12 m: under before rising.
	await _settle(at)
	me.global_position = Vector3(at.x, level + 12.0, at.z)
	me.velocity = Vector3.ZERO
	deepest = 0.0
	var went_under := false
	t = 0.0
	while t < 5.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		if broken.has("plunge") and me.water_depth() > 0.0 and me.velocity.y < 0.0:
			me.velocity.y = 0.0                     # a fall stopped dead at the top
		deepest = maxf(deepest, me.water_depth())
		went_under = went_under or me.stance == "dive"
	_say(went_under and deepest > float(swim["float"]) + float(swim["under"]) + 1.0 and me.water_depth() < deepest,
		"a fall from 12 m takes you under (feet %.1f m down) before you rise (%.1f m after 5 s)" % [deepest, me.water_depth()])


func _settle(at: Vector3) -> void:
	_release()
	var city: Node = main.city
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 10.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	await _wait(3.0)


func _find_sea() -> Array:
	var city: Node = main.city
	var level := float(city.water_level)
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 4.0
			if city.height(p.x, p.z) < level - 5.0:
				return [Vector3(p.x, level + 1.5, p.z), d]
	return [Vector3.ZERO, Vector3.ZERO]
