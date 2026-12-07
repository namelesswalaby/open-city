extends Node
## Check: combat and free hands (core/player.gd "Combat and free hands", core/combat.gd; item 178).
## Both copies run it:
##     host:  godot --headless --path . -- --host --hands --port=24611
##     guest: godot --headless --path . -- --join=127.0.0.1 --hands --port=24611
## (`--hands-alone` on the host does not wait for a guest; the guest verdicts then fail.)
## On a floor of its own high above the town, a person who cannot walk away stands just ahead,
## where the crosshair is. Everything is done with made-up key and mouse events (the player is
## given its view so that it takes them headless):
##   start     a new player starts with free hands, and no mark on the screen
##   free      a click with free hands raises no blow, no shot and no harm at the person ahead,
##             and with nothing to pick up it is the use key (held while the button is);
##             nor with a pistol taken out (2) and put away (K): the gun is not shown
##   combat    K again: the mark says so, the pistol is shown, and the click shoots the person;
##             bare hands (1) in combat: the fists are up and the click punches
##   draw      with free hands, 2 alone draws the pistol (combat), and the pad's bumper steps to free
##   forced    a blow from someone puts free hands into combat for the data's "hit" seconds
##             (shortened to 1.2 s here, and seen to run out), a police chase for "chase"
##   rule      base:hands_mode off: always combat, the click punches as before
##   car       at the wheel the click is the horn, in either mode, and fights nothing
##   guest     the guest starts free; the host sees its body with empty hands; it takes out the
##             pistol: the host sees the gun drawn; puts it away (K): empty hands again; bare
##             hands in combat: the host sees raised fists; a shot it asks for with free hands
##             (a made-up request, no draw) is refused by the host
## `--hands-break` puts back the click as it was before (it fights whatever the mode, and the
## host takes any shot): the free and guest-refusal verdicts must FAIL.
## Ends HANDS: PASS or FAIL (n).

const Movement := preload("res://core/movement.gd")

var main: Node
var combat: Node
var me: Node3D
var failed := 0
var verdicts := 0
var spot := Vector3.ZERO
var guest := 0
var dummy: Node3D
var _fired: Array = []           # [peer, weapon] of every weapon_fired the host saw
var _guest_steps: Dictionary = {}     # step -> true once the guest says it has done it
var _use_held := false           # the use key was down while the last click was held


func run(m: Node) -> void:
	main = m
	combat = m.combat
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if me.cam == null:
		me.make_view()             # (headless: without a view the player takes no input events)
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:stamina"]:
		Rules.set_value(rule, 0)
	Hooks.on("weapon_fired", func(info): _fired.append([int(info.by), str(info.weapon)]))
	var waited := 0.0
	if not "--hands-alone" in OS.get_cmdline_user_args():
		while main.players.get_child_count() < 2 and waited < 40.0:
			await _wait(0.5)
			waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != 1:
			guest = int(p.peer_id)
	print("HANDS a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])
	spot = main.ground(Vector3(40, 1, 44)) + Vector3.UP * 60.0
	_box(spot + Vector3(0, -0.5, 0), Vector3(60, 1, 60))
	await _stand()
	dummy = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot + Vector3(0.5, 0.9, -1.5)), "path": [spot + Vector3(0.5, 0.9, -1.5)], "transient": true})
	await _wait(0.4)
	dummy.health = 1000.0
	dummy.freeze = true

	await _start_and_free()
	await _combat_part()
	await _draw_part()
	await _forced_part()
	await _rule_part()
	await _car_part()
	await _guest_part()

	print("HANDS: %s (%d verdicts)" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, verdicts])
	await _wait(0.5)
	get_tree().quit(1 if failed else 0)


func _box(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at


## The host's player on the floor, facing the person (who stands half a metre to the right, where
## the camera's line from over the shoulder passes), looking a little down at their chest.
func _stand() -> void:
	me.global_position = spot + Vector3(0, 0.05, 0)
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0
	me.pitch = -0.2
	me.pivot.rotation.x = me.pitch
	me.auto_move = false
	await _wait(0.4)


## A click with the left mouse button, held for a few frames; what it raised: [blows and shots by the host, harm to the person].
func _click() -> Array:
	await _wait(0.45)            # (past the last blow's wait)
	var shots := _fired.filter(func(f): return f[0] == 1).size()
	var health: float = dummy.health
	_mouse(MOUSE_BUTTON_LEFT, true)
	for i in 4:
		await get_tree().physics_frame
	_use_held = Input.is_action_pressed("use")
	_mouse(MOUSE_BUTTON_LEFT, false)
	await _wait(0.4)
	return [_fired.filter(func(f): return f[0] == 1).size() - shots, health - dummy.health]


# --- start and free hands ---

func _start_and_free() -> void:
	_say(not me.armed() and not combat.armed_of(1) and main.hands_view.showing == "", "start: a new player has free hands (%s, the host's record %s) and no mark (%s)" % [not me.armed(), not combat.armed_of(1), main.hands_view.showing])
	var r := await _click()
	_say(r[0] == 0 and r[1] <= 0.0, "free hands, bare: a click at the person ahead raises no blow (%d) and no harm (%.1f)" % r)
	_say(_use_held and not Input.is_action_pressed("use"), "free hands: with nothing to pick up the click holds the use key down (%s) and lets it go (%s)" % [_use_held, not Input.is_action_pressed("use")])
	await _tap(KEY_2)
	await _wait(0.3)
	var drawn: bool = me.armed() and me.weapon == "base:pistol" and is_instance_valid(me._gun)
	await _tap(KEY_K)
	await _wait(0.3)
	_say(drawn and not me.armed() and me._gun == null and me.figure.pose == "", "2 draws the pistol (%s); K puts it away: free (%s), no gun shown (%s), empty hands (pose '%s')" % [drawn, not me.armed(), me._gun == null, me.figure.pose])
	r = await _click()
	_say(r[0] == 0 and r[1] <= 0.0, "free hands, the pistol put away: a click raises no shot (%d) and no harm (%.1f)" % r)


# --- combat ---

func _combat_part() -> void:
	await _tap(KEY_K)
	await _wait(0.3)
	_say(me.armed() and is_instance_valid(me._gun) and main.hands_view.showing == str(main.hands_view.conf["combat"]), "K again: combat (%s), the pistol shown (%s), the mark '%s'" % [me.armed(), is_instance_valid(me._gun), main.hands_view.showing])
	var r := await _click()
	_say(r[0] == 1 and r[1] > 0.0 and not _use_held, "combat: the click shoots the person ahead: %d shot, %.1f harm, and is not the use key" % r)
	await _tap(KEY_1)
	await _wait(0.3)
	var fists: String = str(combat.weapons[combat.bare].get("pose", ""))
	_say(me.armed() and me.weapon == "" and me.fists_up > 0.0 and me.figure.pose == fists, "bare hands in combat: the fists are up (%.2f s, pose '%s')" % [me.fists_up, me.figure.pose])
	r = await _click()
	_say(r[0] == 1 and r[1] > 0.0 and _fired[-1][1] == combat.bare, "combat, bare: the click punches the person ahead: %d blow, %.1f harm" % r)


# --- drawing and the pad's step ---

func _draw_part() -> void:
	await _tap(KEY_K)
	await _wait(0.3)
	var free_first: bool = not me.armed()
	me._cycle(1)                # the pad's right bumper from free: bare hands, in combat
	await _wait(0.2)
	var step1: bool = me.armed() and me.weapon == ""
	me._cycle(-1)               # back: the free step
	await _wait(0.2)
	var step0: bool = not me.armed()
	_say(free_first and step1 and step0, "the pad's bumpers: free, then bare hands in combat (%s), and back to free (%s)" % [step1, step0])
	await _tap(KEY_2)
	await _wait(0.3)
	_say(me.armed() and me.weapon == "base:pistol", "with free hands, 2 alone draws the pistol: combat (%s)" % me.armed())
	await _tap(KEY_1)
	await _tap(KEY_K)
	await _wait(1.8)            # (past own_wait: the host's word is what shows now)
	_say(not me.armed() and not combat.armed_of(1), "free again, and the host's record agrees (%s)" % (not combat.armed_of(1)))


# --- forced combat ---

func _forced_part() -> void:
	var conf: Dictionary = Movement.conf()["hands"]
	var t0: float = combat._now()
	combat.damage(me, 1.0, 0, {"weapon": combat.bare, "from": dummy.global_position, "at": me.global_position + Vector3.UP, "dir": Vector3(0, 0, 1)})
	await _wait(0.3)
	var left: float = float(combat.hands_auto.get(1, -1.0)) - t0
	_say(me.armed() and combat.forced_of(1) and absf(left - float(conf["hit"])) < 0.5 and main.hands_view.showing == str(main.hands_view.conf["forced"]),
		"a blow from someone: combat forced (%s) for the data's %.0f s (%.2f s), the mark '%s'" % [me.armed(), float(conf["hit"]), left, main.hands_view.showing])
	await _tap(KEY_K)            # put away by choice: the forced spell ends
	await _wait(1.8)
	var ended: bool = not me.armed() and not combat.forced_of(1)
	var was := float(conf["hit"])
	conf["hit"] = 1.2
	combat.damage(me, 1.0, 0, {"weapon": combat.bare, "from": dummy.global_position})
	await _wait(0.4)
	var on: bool = me.armed()
	await _wait(1.3)
	_say(ended and on and not me.armed() and not combat.armed_of(1), "K ends a forced spell (%s); a hit with \"hit\" at 1.2 s puts combat on (%s) and it runs out by itself (%s)" % [ended, on, not me.armed()])
	conf["hit"] = was
	combat.damage(me, 1.0, 0, {"from": dummy.global_position, "crash": true})        # a car, not a person
	await _wait(0.4)
	_say(not me.armed(), "harm with no weapon (a car) leaves the hands free (%s)" % (not me.armed()))
	var heat_was = Net.shared.get("heat", {})
	Net.share("heat", {1: 2})
	await _wait(0.6)
	var chased: bool = me.armed() and combat.forced_of(1)
	Net.share("heat", heat_was if heat_was is Dictionary else {})
	t0 = combat._now()
	await _wait(0.6)
	left = float(combat.hands_auto.get(1, -1.0)) - t0
	_say(chased and me.armed() and absf(left - float(conf["chase"])) < 1.0, "a police chase: combat forced (%s), and after it the data's %.0f s more (%.2f s)" % [chased, float(conf["chase"]), left])
	await _tap(KEY_K)
	await _wait(1.8)


# --- the rule ---

func _rule_part() -> void:
	Rules.set_value("base:hands_mode", 0)
	await _wait(0.3)
	var r := await _click()
	_say(me.armed() and r[0] == 1 and r[1] > 0.0, "the rule off: always combat (%s), the click punches as before: %d blow, %.1f harm" % [me.armed(), r[0], r[1]])
	Rules.set_value("base:hands_mode", 1)
	await _wait(0.3)


# --- in a car ---

func _car_part() -> void:
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), spot + Vector3(-4, 1.0, 0))})
	await _wait(1.0)
	me._get_in(car, false)
	var t := 0.0
	while me.vehicle != car and t < 4.0:
		await _wait(0.1)
		t += 0.1
	var results: Array = []
	for mode in [false, true]:
		me.set_hands(mode)
		await _wait(0.2)
		var shots := _fired.filter(func(f): return f[0] == 1).size()
		_mouse(MOUSE_BUTTON_LEFT, true)
		await _wait(0.4)
		var on: bool = car.horn
		_mouse(MOUSE_BUTTON_LEFT, false)
		await _wait(0.4)
		results.append([on, not car.horn, _fired.filter(func(f): return f[0] == 1).size() - shots])
	_say(me.vehicle == car and results.all(func(r): return r[0] and r[1] and r[2] == 0), "at the wheel the click holds the horn and fights nothing, free and in combat: [horn on, off after, blows] %s" % [results])
	if me.vehicle != null:
		me._use()
	await _wait(0.5)
	car.queue_free()
	me.set_hands(false)
	await _stand()
	await _wait(1.6)


# --- the guest ---

func _guest_part() -> void:
	if guest == 0:
		_say(false, "guest: no guest joined")
		return
	var body: Node3D = main.players.get_node_or_null(str(guest))
	await _ask(1)                # the guest stands; free hands as it started
	_say(body != null and not combat.armed_of(guest) and body._gun == null and body.figure.pose == "", "guest: starts free; the host sees its body with empty hands (gun %s, pose '%s')" % [body._gun != null if body else "?", body.figure.pose if body else "?"])
	await _ask(2)                # 2: the pistol
	await _wait(0.5)
	_say(combat.armed_of(guest) and is_instance_valid(body._gun) and body.figure.pose == "aim", "guest takes out the pistol: the host sees it drawn (gun %s, pose '%s')" % [is_instance_valid(body._gun), body.figure.pose])
	await _ask(3)                # K: put away
	await _wait(0.5)
	_say(not combat.armed_of(guest) and body._gun == null and body.figure.pose == "", "guest puts it away (K): the host sees empty hands (gun %s, pose '%s')" % [body._gun != null, body.figure.pose])
	var refused: int = combat.hands_stats["refused"]
	var shots := _fired.filter(func(f): return f[0] == guest).size()
	await _ask(4)                # a shot asked for straight, with free hands
	await _wait(0.6)
	_say(combat.hands_stats["refused"] == refused + 1 and _fired.filter(func(f): return f[0] == guest).size() == shots, "a shot the guest asks for with free hands is refused by the host (%d refused, %d shots)" % [combat.hands_stats["refused"] - refused, _fired.filter(func(f): return f[0] == guest).size() - shots])
	await _ask(5)                # 1 then K: bare hands, combat
	await _wait(0.5)
	var fists: String = str(combat.weapons[combat.bare].get("pose", ""))
	_say(combat.armed_of(guest) and body._gun == null and body.figure.pose == fists, "guest in combat with bare hands: the host sees raised fists (pose '%s')" % body.figure.pose)
	await _tap(KEY_2)            # the host draws: does the guest see it?
	await _wait(0.6)
	await _ask(6)
	await _tap(KEY_K)
	await _wait(0.6)
	await _ask(7)


## Ask the guest to do a step and wait until it says it has (or 6 s).
func _ask(step: int) -> void:
	_guest_steps.erase(step)
	do_step.rpc_id(guest, step)
	var t := 0.0
	while not _guest_steps.has(step) and t < 6.0:
		await _wait(0.1)
		t += 0.1
	if not _guest_steps.has(step):
		_say(false, "guest: step %d not done in 6 s" % step)


@rpc("authority", "call_remote", "reliable")
func do_step(step: int) -> void:
	_run_step(step)


func _run_step(step: int) -> void:
	var report := ""
	match step:
		1:
			me.rotation.y = PI
			report = "free %s" % (not me.armed())
		2:
			await _tap(KEY_2)
		3:
			await _tap(KEY_K)
			await _wait(1.8)
		4:
			combat.request_fire.rpc_id(1, "base:pistol", me.global_position + Vector3(0, 30, -5), 12345)
		5:
			await _tap(KEY_1)
			await _tap(KEY_K)
		6, 7:
			var host_body: Node3D = main.players.get_node_or_null("1")
			var want_gun := step == 6
			var sees: bool = host_body != null and (is_instance_valid(host_body._gun) == want_gun) and (host_body.figure.pose == ("aim" if want_gun else ""))
			report = "the host's body: gun %s, pose '%s'" % [is_instance_valid(host_body._gun) if host_body else "?", host_body.figure.pose if host_body else "?"]
			said.rpc_id(1, step, sees, report)
			return
	said.rpc_id(1, step, true, report)


@rpc("any_peer", "call_remote", "reliable")
func said(step: int, ok: bool, report: String) -> void:
	_guest_steps[step] = true
	if step == 6:
		_say(ok, "the guest sees the host draw the pistol: %s" % report)
	elif step == 7:
		_say(ok, "the guest sees the host put it away: %s" % report)


func _guest_half() -> void:
	var t := 0.0
	while t < 240.0 and main.in_game:
		await _wait(0.5)
		t += 0.5
	get_tree().quit(0)


# --- events and words ---

func _tap(code: Key) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = code
		e.keycode = code
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().physics_frame
		await get_tree().physics_frame


func _mouse(button: MouseButton, down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = button
	e.pressed = down
	var mid := get_viewport().get_visible_rect().size * 0.5
	e.position = mid
	e.global_position = mid
	Input.parse_input_event(e)


func _say(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		failed += 1
	print("HANDS %s %s" % ["ok  " if ok else "FAIL", what])


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
