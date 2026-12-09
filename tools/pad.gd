extends Node
## Development tool: playing with a pad (core/controls.gd, mods/base/controls/).
##     -- --host --pad
## Pad input is made up and fed in as a real pad's would be (Input.parse_input_event), so
## it goes through the same actions as a pad in someone's hands. Checks: the controls file
## makes every action and names nothing unknown; the left stick walks, slower part way;
## the right stick turns and looks up, not inside its dead zone, faster with the options'
## look speed; the bumpers step through the weapons; the right trigger fires, the left
## guards; B crouches and does not open the options, Start does and B closes them; the
## menu takes the pad's focus; in a car the right trigger drives and fires nothing; the
## hints follow the device last touched; holding a thing, the d-pad's up and down push and
## pull it and open no menu. Ends with PAD: PASS or FAIL.
## Needs a window: a player in a headless run has no camera and takes no input.

const Controls := preload("res://core/controls.gd")
const Options := preload("res://core/options.gd")
const Hints := preload("res://core/hints.gd")

var main: Node
var failed := 0
var home := Vector3.ZERO         # where every walk starts


func run(m: Node) -> void:
	main = m
	main.trainer.classic = true       # (this checks the classic menus, kept behind Settings > Classic menus; the one menu is tools/trainer.gd, item 357)
	if DisplayServer.get_name() == "headless":
		print("PAD: FAIL (started headless: run it with a window, a headless player has no camera and takes no input)")
		get_tree().quit(1)
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	for body in get_tree().get_nodes_in_group("vehicles") + get_tree().get_nodes_in_group("grabbable"):
		if body.global_position.distance_to(me.global_position) < 15.0:
			body.queue_free()
	await _wait(0.3)

	# --- the file ---
	var missing: Array = []
	var pads := 0
	for action in Controls.bound:
		if not InputMap.has_action(action):
			missing.append(action)
			continue
		for ev in InputMap.action_get_events(action):
			if ev is InputEventJoypadButton or ev is InputEventJoypadMotion:
				pads += 1
	_say(missing.is_empty() and Controls.problems.is_empty() and Controls.bound.size() >= 30 and pads >= 30,
		"%d actions in the controls file, all made, %d pad bindings, nothing unknown (missing %s, problems %s)" % [Controls.bound.size(), pads, missing, Controls.problems])
	_say(_has_button("jump", JOY_BUTTON_A) and _has_button("pause", JOY_BUTTON_START) and _has_button("use", JOY_BUTTON_Y) and not _has_button("pause", JOY_BUTTON_B),
		"A jumps, Y uses, Start pauses, and B is not pause")

	# --- room to walk: face the clearest way, and start every walk from here ---
	var space0 := me.get_world_3d().direct_space_state
	var clear_m := -1.0
	for i in 16:
		var turn := i * PI / 8.0
		var q := PhysicsRayQueryParameters3D.create(me.global_position + Vector3.UP * 0.5, me.global_position + Vector3.UP * 0.5 + Vector3(-sin(turn), 0, -cos(turn)) * 25.0)
		q.exclude = [me.get_rid()]
		var hit := space0.intersect_ray(q)
		var free_m: float = 25.0 if hit.is_empty() else me.global_position.distance_to(hit.position)
		if free_m > clear_m:
			clear_m = free_m
			me.rotation.y = turn
	home = me.global_position
	print("PAD walking with %.1f m clear ahead" % clear_m)

	# --- the left stick walks ---
	var full := await _walk(-1.0)
	var half := await _walk(-0.55)
	_say(full > 3.5 and half > 0.6 and half < full * 0.8, "the left stick walks: %.2f m in a second full forward, %.2f part way" % [full, half])
	_say(Controls.pad, "after the pad was used, the game knows it is a pad")

	# --- walking on by itself, and the run switch ---
	_tap(KEY_N)
	await _wait(0.4)
	var a0: Vector3 = me.global_position
	await _wait(1.0)
	var auto_went := Vector2(me.global_position.x - a0.x, me.global_position.z - a0.z).length()
	var auto_was: bool = me.auto_move
	print("PAD auto: went %.2f m, stance '%s', on the floor %s, speed %.2f, at %s" % [auto_went, me.stance, me.is_on_floor(), Vector2(me.velocity.x, me.velocity.z).length(), me.global_position])
	_tap(KEY_S)
	await _wait(0.5)
	var a1: Vector3 = me.global_position
	await _wait(0.5)
	var auto_after := Vector2(me.global_position.x - a1.x, me.global_position.z - a1.z).length()
	_say(auto_was and auto_went > 3.5 and not me.auto_move and auto_after < 0.2,
		"N walks on by itself (%.2f m in a second with nothing held), and a touch of S stops it (%.2f m in the next half second)" % [auto_went, auto_after])
	me.global_position = home
	await _wait(0.3)
	Options.set_run_toggle(true, false)
	_tap(KEY_SHIFT)
	var switched := await _walk(-1.0)        # (the stick held, the run key long since let go)
	await _wait(0.3)
	var dropped := await _walk(-1.0)         # stood still in between: walking again
	Options.set_run_toggle(false, false)
	_say(switched > full * 1.35 and dropped < full * 1.15, "with the run switch on, one press of Shift runs (%.2f m in a second, walking is %.2f) until you stand still; after that it is a walk again (%.2f)" % [switched, full, dropped])
	me.stamina = 1.0

	# --- the right stick looks ---
	var yaw0: float = me.rotation.y
	_axis(JOY_AXIS_RIGHT_X, 0.1)
	await _wait(0.1)
	var inside: Vector2 = Controls.look_step(1.0, Options.pad_look, Options.pad_dead)      # what the look code makes of it: nothing
	await _wait(0.4)
	var drift := absf(angle_difference(yaw0, me.rotation.y))     # (other things can nudge the facing a little)
	_axis(JOY_AXIS_RIGHT_X, 1.0)
	await _wait(0.5)
	_axis(JOY_AXIS_RIGHT_X, 0.0)
	var turned := angle_difference(me.rotation.y, yaw0)        # right is a smaller angle
	Options.set_pad("look", 2.0, false)
	yaw0 = me.rotation.y
	_axis(JOY_AXIS_RIGHT_X, 1.0)
	await _wait(0.25)          # (half the time at twice the speed: about the same turn, kept under half a circle)
	_axis(JOY_AXIS_RIGHT_X, 0.0)
	var turned2 := angle_difference(me.rotation.y, yaw0)
	Options.set_pad("look", 1.0, false)
	var pitch0: float = me.pitch
	_axis(JOY_AXIS_RIGHT_Y, -1.0)
	await _wait(0.3)
	_axis(JOY_AXIS_RIGHT_Y, 0.0)
	_say(inside == Vector2.ZERO and drift < 0.02 and turned > 1.0 and turned2 > turned * 0.8 and me.pitch > pitch0 + 0.3,
		"the right stick turns right %.2f rad in half a second (%.2f in a quarter at twice the look speed), looks up %.2f, and a stick at 0.1 turns nothing (%s; %.4f rad in half a second)" % [turned, turned2, me.pitch - pitch0, inside, drift])

	# --- weapons ---
	var order: Array = main.combat.order
	me._select(0)
	await _button(JOY_BUTTON_RIGHT_SHOULDER)
	var first: String = me.weapon
	await _button(JOY_BUTTON_LEFT_SHOULDER)
	var back: String = me.weapon
	await _button(JOY_BUTTON_LEFT_SHOULDER)
	var last: String = me.weapon
	_say(order.size() > 0 and first == order[0] and back == "" and last == order[-1], "RB goes to the first weapon (%s), LB back to hands, LB again to the last (%s)" % [first, last])
	me._select(order.find("base:pistol") + 1 if order.has("base:pistol") else 1)
	await _wait(0.3)
	var shots0: int = main.combat.stats["shots"]
	_axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await _wait(0.8)
	_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	await _wait(0.3)
	var shot: int = main.combat.stats["shots"] - shots0
	var trigger_left: bool = me._trigger
	_say(shot >= 1 and not trigger_left, "RT fires %s (%d shots) and letting go stops it" % [me.weapon, shot])
	me._select(0)
	await _wait(0.3)
	_axis(JOY_AXIS_TRIGGER_LEFT, 1.0)
	await _wait(0.4)
	var guarding: String = me.stance
	_axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	await _wait(0.3)
	_say(guarding == "block" and me.stance != "block", "LT holds the guard up (stance '%s'), and letting go drops it" % guarding)

	# --- B and Start ---
	await _button(JOY_BUTTON_B)
	await _wait(0.3)
	var crouched: String = me.stance
	var opened_by_b: bool = main.options_panel.visible
	await _button(JOY_BUTTON_A)       # stands up again
	await _wait(0.4)
	var stood: String = me.stance
	var y0: float = me.global_position.y
	var top := y0
	await _button(JOY_BUTTON_A)
	for i in 10:
		await _wait(0.05)
		top = maxf(top, me.global_position.y)
	await _wait(0.8)
	_say(stood == "" and top > y0 + 0.4, "A from a crouch stands up ('%s'), and A again jumps %.2f m" % [stood, top - y0])
	await _button(JOY_BUTTON_START)
	await _wait(0.2)
	var opened: bool = main.options_panel.visible and Net.ui_open
	var focus: Control = get_viewport().gui_get_focus_owner()
	var focus_in: bool = focus != null and main.options_panel.is_ancestor_of(focus)
	await _button(JOY_BUTTON_B)
	await _wait(0.2)
	await _wait(0.3)
	var crouched_after: bool = me.stance == "crouch"
	_say(crouched == "crouch" and not opened_by_b and opened and focus_in and not main.options_panel.visible and not Net.ui_open and not crouched_after,
		"B crouches ('%s') and opens nothing (%s); Start opens the options (%s) with the pad on %s (in the menu: %s); B closes them (still open: %s, mouse free: %s) without crouching too (%s)" % [crouched, opened_by_b, opened, focus.get_class() if focus else "nothing", focus_in, main.options_panel.visible, Net.ui_open, crouched_after])

	# --- a held thing: the d-pad pushes and pulls it, and opens no menu (pool P16) ---
	await _wait(0.3)
	var box: Node = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), me.global_position - me.global_basis.z * 2.5 + Vector3.UP), "transient": true})
	await _wait(0.3)
	me.held = box                     # (as if picked up: the host's say in the matter is not what is tested)
	me.hold_dist = 3.0
	await _button(JOY_BUTTON_DPAD_UP)
	await _button(JOY_BUTTON_DPAD_UP)
	var pushed: float = me.hold_dist
	await _button(JOY_BUTTON_DPAD_DOWN)
	var pulled: float = me.hold_dist
	var menu_while_held: bool = main.spawn_menu.visible
	me.held = null
	if is_instance_valid(box):
		main.rpc_id(1, "request_remove", str(box.name))
	await _button(JOY_BUTTON_DPAD_UP)
	var menu_after: bool = main.spawn_menu.visible
	if menu_after:
		await _button(JOY_BUTTON_B)          # (B closes it: up on its first button is moving up, P92)
	_say(pushed > 3.5 and pulled < pushed and not menu_while_held and menu_after,
		"holding a thing, d-pad up pushes it (3.0 to %.1f m) and down pulls it (%.1f m), with no spawn menu (%s); with nothing held up opens the menu (%s)" % [pushed, pulled, menu_while_held, menu_after])

	# --- a car ---
	await _wait(0.5)
	var at: Vector3 = me.global_position + me.global_basis.x * 3.0
	at.y = main.city.surface(at.x, at.z) + 0.6             # (main.ground adds the height to the y it is given)
	var space := me.get_world_3d().direct_space_state
	var best_turn := 0.0
	var best_room := -1.0
	for i in 8:                       # face the car down the clearest way, so the test is not about a wall
		var ahead := Vector3(sin(i * PI / 4.0), 0, cos(i * PI / 4.0))
		var q := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.4, at + Vector3.UP * 0.4 + ahead * 40.0)
		var hit := space.intersect_ray(q)
		var room: float = 40.0 if hit.is_empty() else at.distance_to(hit.position)
		if room > best_room:
			best_room = room
			best_turn = i * PI / 4.0
	var car: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, best_turn), at), "transient": true})
	print("PAD the car faces %.0f degrees, %.0f m clear ahead" % [rad_to_deg(best_turn), best_room])
	await _wait(1.0)
	me.global_position = car.global_position + car.global_basis.x * 2.2 + Vector3.UP * 0.3     # beside it, in reach
	await _wait(0.4)
	print("PAD before Y: %.2f m from the car, stance '%s', dead %s, menu open %s, driver %s" % [me.global_position.distance_to(car.global_position), me.stance, me.dead, Net.ui_open, car.driver_id])
	await _button(JOY_BUTTON_Y)
	var waited := 0.0
	while not me.in_car and waited < 4.0:
		await _wait(0.1)
		waited += 0.1
	await _wait(1.0)
	var weapon_before: String = me.weapon
	shots0 = main.combat.stats["shots"]
	_axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	for i in 4:
		await _wait(0.5)
		print("PAD driving: %.1f m/s forward, throttle axis %.2f, the car %.2f m above the ground, wrecked %s, flooded %s, asleep %s, host's throttle %s" % [_ahead(car), Input.get_axis("drive_back", "drive_fwd"),
			car.global_position.y - main.city.surface(car.global_position.x, car.global_position.z), car.get("wrecked"), car.get("flooded"), (car as RigidBody3D).sleeping, car.get("in_throttle")])
	var speed: float = _ahead(car)
	_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	await _button(JOY_BUTTON_RIGHT_SHOULDER)
	print("PAD car: %s, in it: %s, waited %.1f s" % [car, me.in_car, waited])
	_say(me.in_car and speed > 3.0 and main.combat.stats["shots"] == shots0 and me.weapon == weapon_before,
		"Y gets in; in the car RT drives (%.1f m/s after 2 s), fires nothing, and RB leaves the weapon alone" % speed)
	_axis(JOY_AXIS_TRIGGER_LEFT, 1.0)
	await _wait(2.5)
	_axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	var after: float = _ahead(car)
	_say(speed > 3.0 and after < speed * 0.6, "LT brakes: %.1f m/s forward, down from %.1f" % [after, speed])

	# --- hints follow the device ---
	var def := {"text": "E  get in", "pad": "Y  get in"}
	var on_pad: String = Hints.line_of(def)
	_key(KEY_W)
	await _wait(0.1)
	var on_keys: String = Hints.line_of(def)
	_say(on_pad == "Y  get in" and on_keys == "E  get in" and not Controls.pad, "a hint reads '%s' after the pad and '%s' after a key" % [on_pad, on_keys])

	print("PAD: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _walk(push: float) -> float:
	var me: Node3D = main.local_player()
	_axis(JOY_AXIS_LEFT_Y, push)
	await _wait(0.4)
	var from: Vector3 = me.global_position
	await _wait(1.0)
	var gone := Vector2(me.global_position.x - from.x, me.global_position.z - from.z).length()
	print("PAD walk: push %.2f, went %.2f m, stance '%s', on the floor %s, speed %.2f, stamina %.2f, auto %s, run on %s, at %s" % [push, gone, me.stance, me.is_on_floor(), Vector2(me.velocity.x, me.velocity.z).length(), me.stamina, me.auto_move, me._run_on, me.global_position])
	_axis(JOY_AXIS_LEFT_Y, 0.0)
	await _wait(0.4)
	me.global_position = home      # back where it started, so the next part has the same room
	return gone


## How fast the car is going forward (backwards is less than 0).
func _ahead(car: Node) -> float:
	if not car is RigidBody3D:
		return 0.0
	return (car as RigidBody3D).linear_velocity.dot((car as Node3D).global_basis.z)      # (a vehicle faces +Z)


func _has_button(action: String, button: int) -> bool:
	for ev in InputMap.action_get_events(action):
		if ev is InputEventJoypadButton and ev.button_index == button:
			return true
	return false


func _axis(axis: int, value: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.device = 0
	e.axis = axis
	e.axis_value = value
	Input.parse_input_event(e)


func _button(button: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.device = 0
		e.button_index = button
		e.pressed = down
		e.pressure = 1.0 if down else 0.0
		Input.parse_input_event(e)
		await _wait(0.12)


func _tap(code: int) -> void:
	_key(code)


func _key(code: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = code
		e.keycode = code
		e.pressed = down
		Input.parse_input_event(e)


func _say(ok: bool, what: String) -> void:
	print("PAD %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
