extends Node
## Check: the cinematic camera stays on, left alone and while flying (item 362; walaby, 2026-12-09,
## flying the helicopter himself: "the cinematic camera seems to only engage for a period of time
## before going back to first person mode"). It was the keys: any key but walking left it, and a
## helicopter is flown with Space and Ctrl (climb, descend), so the first climb ended it. Now the keys
## in base:cinema_camera "keep_keys" (walking, driving, flying, horn, radio) keep it (core/cine_cam.gd keeps).
##     -- --host --cineidle
## Verdicts:
##   ride    a passenger in a parked sedan, the cinematic camera on, nobody touching anything for
##           `secs` of game time (300; past the idle camera's 60 s, core/idle_cam.gd): still on, still
##           the current camera, still cutting
##   fly     the pilot of a helicopter, up and let go (it holds its height), the same 300 s: still on
##   keys    in the air, each key bound to heli_up, heli_down, heli_left, heli_nose_down, engine aside
##           (it would come down), pressed and let go as a real key: still on; then the hands key (K,
##           not one of them): off, and the player's own camera current again
## The game runs `fast` times quicker (Engine.time_scale, the physics ticks raised with it, so a step
## stays 1/60 s of game time): 300 s each in about a minute and a half.
## Made fault: --cinecam-break=keys (only walking keeps it, as before item 362): "keys" FAILS.
## Ends CINEIDLE: PASS or FAIL.

const CineCam := preload("res://core/cine_cam.gd")
const VERDICTS := 3
const RUNWAY := Vector3(2218.0, 1.0, -400.0)      # (the airfield's runway on the city map, tools/airseat.gd)

var main: Node
var me: Node3D
var failed: Array = []
var said := 0
var secs := 300.0
var fast := 4.0


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cineidle-secs="):
			secs = float(a.get_slice("=", 1))
		if a.begins_with("--cineidle-fast="):
			fast = maxf(float(a.get_slice("=", 1)), 1.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if me.cam == null:
		me.make_view()          # (headless makes no view, and without one the player takes no keys: tools/handplay.gd)
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	Rules.set_value(CineCam.RULE, true)
	Engine.physics_ticks_per_second = int(60.0 * fast)
	Engine.max_physics_steps_per_frame = int(8.0 * fast)
	Engine.time_scale = fast
	await _ride()
	await _fly()
	Engine.time_scale = 1.0
	Engine.physics_ticks_per_second = 60
	_finish()


## Turns the cinematic camera on with the view key, as a player does: third, first, cinematic.
func _cine_on() -> bool:
	var view := _action_key("view")
	me.set("first_person", false)
	me._unhandled_input(view)
	me._unhandled_input(view)
	return me.cine_on()


## `secs` of game time with no input: "" if the camera is still on, else when and how it ended.
func _alone(ride: Node3D) -> String:
	var cine: Node = me.get("_cine")
	var cuts0 := int(cine.stats["cuts"])
	me.idle_cam.touched()       # (the view key's press, as a real one would: the idle camera counts from here)
	var drifts0 := int(me.idle_cam.stats["drifts"])
	var t := 0.0
	while t < secs:
		await get_tree().process_frame
		t += get_process_delta_time()
		if not me.cine_on() or not cine.cam.current:
			return "ended at %.0f s (on %s, current %s, vehicle %s, aboard '%s', can %s, allowed %s)" % [t, me.cine_on(),
				cine.cam.current, me.vehicle, me.aboard, CineCam.can(me), CineCam.allowed()]
		if me.vehicle != ride:
			return "out of the seat at %.0f s" % t
	if int(cine.stats["cuts"]) - cuts0 < int(secs / float(CineCam.conf()["hold_max"])) / 2:
		return "on, but only %d cuts in %.0f s" % [int(cine.stats["cuts"]) - cuts0, secs]
	if int(me.idle_cam.stats["drifts"]) == drifts0:
		return "on, but the idle camera never began to drift: it was not tried"
	return ""


func _ride() -> void:
	me.global_position = main.ground(RUNWAY + Vector3(-60.0, 0.0, 26.0)) + Vector3.UP * 0.2
	await _wait(3.0)        # (the ground there built before the car is put on it)
	var at: Vector3 = main.ground(RUNWAY + Vector3(-60.0, 0.0, 20.0))
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), at + Vector3.UP * 0.6), "transient": true})
	await _wait(2.0)
	me.global_position = car.global_position + car.global_basis.x * -2.2 + Vector3.UP * 0.2
	await _wait(0.3)
	me._ride()
	await _wait(1.0)
	if me.vehicle != car or me.riding < 0:
		_verdict("ride", false, "not given a passenger seat (vehicle %s, seat %d, reach %.1f m, riders %s)" % [me.vehicle, me.riding,
			car.reach_from(me.global_position), car.riders])
		return
	if not _cine_on():
		_verdict("ride", false, "the view key did not turn the cinematic camera on")
		return
	var why: String = await _alone(car)
	var cine: Node = me.get("_cine")
	_verdict("ride", why == "", "a passenger, %.0f s alone: %s; %d cuts, kinds %s, idle drifts %d" % [secs, "still on" if why == "" else why,
		int(cine.stats["cuts"]), cine.stats["kinds"], int(me.idle_cam.stats["drifts"])])
	if me.cine_on():
		me.get("_cine").stop()
	me._use()
	await _wait(1.0)
	car.queue_free()


func _fly() -> void:
	var at: Vector3 = main.ground(RUNWAY + Vector3(-20.0, 0.0, 0.0))
	me.global_position = at + Vector3(6.0, 0.2, 6.0)
	var craft: Node3D = main.spawn_entity({"id": "base:helicopter", "xform": Transform3D(Basis(Vector3.UP, -PI * 0.5), at + Vector3.UP * 0.8), "transient": true})
	await _wait(2.0)
	me.pending_vehicle = craft
	craft.request_enter()
	await _wait(1.0)
	if me.vehicle != craft:
		_verdict("fly", false, "not at the controls")
		_verdict("keys", false, "not at the controls")
		return
	me.auto_drive = Vector4(1.0, 0.0, 0.0, 0.0)
	await _wait(9.0)
	me.auto_drive = Vector4.ZERO
	var high := _height(craft)
	if not _cine_on():
		_verdict("fly", false, "the view key did not turn the cinematic camera on")
		_verdict("keys", false, "not on")
		return
	var why: String = await _alone(craft)
	var cine: Node = me.get("_cine")
	_verdict("fly", why == "" and high > 10.0, "the pilot, up %.0f m, %.0f s alone (%.0f m up at the end): %s; %d cuts, idle drifts %d" % [high, secs,
		_height(craft), "still on" if why == "" else why, int(cine.stats["cuts"]), int(me.idle_cam.stats["drifts"])])
	if not me.cine_on():
		_cine_on()
	var kept: Array = []
	var left: Array = []
	for a: String in ["heli_up", "heli_down", "heli_left", "heli_nose_down"]:
		var ev := _action_key(a)
		if ev == null:
			left.append(a + " (no key)")
			continue
		me._unhandled_input(ev)
		await _wait(0.1)
		var up: InputEventKey = ev.duplicate()
		up.pressed = false
		me._unhandled_input(up)
		if me.cine_on():
			kept.append(a)
		else:
			left.append(a)
			_cine_on()
	me._unhandled_input(_action_key("hands"))
	var leaves: bool = not me.cine_on() and (me.cam as Camera3D).current
	_verdict("keys", left.is_empty() and leaves, "flying keys kept it: %s; left it: %s; the hands key %s" % [kept, left,
		"left it, the player's camera current" if leaves else "DID NOT leave it"])
	me.auto_drive = Vector4.ZERO


func _action_key(action: String) -> InputEventKey:
	if not InputMap.has_action(action):
		return null
	for ev: InputEvent in InputMap.action_get_events(action):
		if ev is InputEventKey:
			var e: InputEventKey = ev.duplicate()
			e.pressed = true
			return e
	return null


func _height(v: Node3D) -> float:
	if not is_instance_valid(v):
		return -1.0
	return v.global_position.y - main.city.height(v.global_position.x, v.global_position.z)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout       # (game time: the timer runs at time_scale)


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CHECK %s: cineidle %s: %s" % ["ok" if ok else "FAIL", what, text])


func _finish() -> void:
	if said != VERDICTS:
		failed.append("count")
		print("CHECK FAIL: cineidle: %d verdicts given, %d expected" % [said, VERDICTS])
	print("CINEIDLE: ", "PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed))
	main.quit_quietly()
