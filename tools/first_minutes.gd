extends Node
## Check: a new player's first minutes (item 193, from a guest's first play, Windows 133).
## Both copies run it:
##     host:  godot --headless --path . -- --host --firstminutes --port=24611
##     guest: godot --headless --path . -- --join=127.0.0.1 --firstminutes --port=24611
## (`--firstminutes-alone` on the host does not wait for a guest; the guest verdicts then fail.)
## On a floor of its own high above the town, a person who cannot walk away stands just ahead,
## where the crosshair is. Made-up key and mouse events, as tools/hands.gd makes them:
##   keys      a prompt's <use> reads [E] from the keyboard and the pad's own name on a pad,
##             (core/controls.gd, say_keys; tools/prompt_keys.py reads every prompt's words)
##   click     the fists up (combat, bare hands), the window loses the focus (the notification
##             the game gets from the system); the first click back is swallowed: no blow, no
##             harm to the person, not wanted; the next click punches (the gate lets it by)
##   look      the focus lost again; a look round with the mouse arms the click: the first
##             click after it punches (someone coming back by the keyboard is not made to click twice)
##   health    full health, free hands: the bar is not seen; a blow: it is seen at once, with
##             the number; healed, it stays a moment, is part-faded, then gone; fists up at full
##             health: seen (a fight on)
##   guest     the guest's own first click after losing the focus is swallowed (no blow the
##             host sees); a blow the host gives the guest shows the guest's bar, and healing
##             fades it on the guest's own screen
## `-- --firstclick-break` lets every click through as before (click and guest-click FAIL);
## `-- --healthbar-break` keeps the bar off on foot as before (health and guest-health FAIL).
## Ends FIRST_MINUTES: PASS or FAIL (n).

const Movement := preload("res://core/movement.gd")
const Controls := preload("res://core/controls.gd")

var main: Node
var combat: Node
var me: Node3D
var failed := 0
var verdicts := 0
var spot := Vector3.ZERO
var guest := 0
var dummy: Node3D
var _fired: Array = []           # [peer, weapon] of every weapon_fired the host saw
var _guest_steps: Dictionary = {}
var _guest_said: Dictionary = {}     # step -> [ok, report]


func run(m: Node) -> void:
	main = m
	combat = m.combat
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	# Item 231 made the base game's bar always seen (hud/health.json); what is checked here is
	# the "relevant" a mod may still choose, so it is chosen for this run, on both copies.
	combat._health_read = true
	combat._read_health_hud()
	if not combat.HEALTH_OLD:
		combat.health_mode = "relevant"
	Net.ui_open = false
	if me.cam == null:
		me.make_view()             # (headless: without a view the player takes no input events)
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:stamina", "base:health_regen"]:
		Rules.set_value(rule, 0)
	Hooks.on("weapon_fired", func(info): _fired.append([int(info.by), str(info.weapon)]))
	var waited := 0.0
	if not "--firstminutes-alone" in OS.get_cmdline_user_args():
		while main.players.get_child_count() < 2 and waited < 40.0:
			await _wait(0.5)
			waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != 1:
			guest = int(p.peer_id)
	print("FIRST_MINUTES a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])
	spot = main.ground(Vector3(40, 1, 44)) + Vector3.UP * 60.0
	_box(spot + Vector3(0, -0.5, 0), Vector3(60, 1, 60))
	await _stand()
	dummy = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot + Vector3(0.5, 0.9, -1.5)), "path": [spot + Vector3(0.5, 0.9, -1.5)], "transient": true})
	await _wait(0.4)
	dummy.health = 1000.0
	dummy.freeze = true
	Movement.conf()["hands"]["hit"] = 1.0       # (a blow forces combat this long: short, so the bar's fade is reached)

	_keys_part()
	await _health_part()
	await _click_part()
	await _look_part()
	await _guest_part()

	print("FIRST_MINUTES: %s (%d verdicts)" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, verdicts])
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


func _stand() -> void:
	me.global_position = spot + Vector3(0, 0.05, 0)
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0
	me.pitch = -0.2
	me.pivot.rotation.x = me.pitch
	me.auto_move = false
	await _wait(0.4)


func _heat(peer: int) -> int:
	return int((Net.shared.get("heat", {}) as Dictionary).get(peer, 0))


## A left click, held a few frames: [blows and shots by the host, harm to the person].
func _click() -> Array:
	await _wait(0.45)
	var shots := _fired.filter(func(f): return f[0] == 1).size()
	var health: float = dummy.health
	_mouse(MOUSE_BUTTON_LEFT, true)
	for i in 4:
		await get_tree().physics_frame
	_mouse(MOUSE_BUTTON_LEFT, false)
	await _wait(0.4)
	return [_fired.filter(func(f): return f[0] == 1).size() - shots, health - dummy.health]


## Bare hands with the fists up (combat): 1, then K if that did not do it (as tools/hands.gd).
func _fists_up() -> void:
	await _tap(KEY_1)
	await _wait(0.2)
	if not me.armed():
		await _tap(KEY_K)
	await _wait(0.3)


func _hands_free() -> void:
	if me.armed():
		await _tap(KEY_K)
	await _wait(0.3)


# --- keys in prompts ---

func _keys_part() -> void:
	var keys := Controls.say_keys("Hold <use> to take it.", 0)
	var pad_name := Controls.plain("{%s}" % str((Controls.def_of("use").get("buttons", ["?"]) as Array)[0]))
	var on_pad := Controls.say_keys("Hold <use> to take it.", 1)
	var key: String = str((Controls.def_of("use").get("keys", ["?"]) as Array)[0])
	var left_alone := Controls.say_keys("a <b> and <nothing_bound> stay as written", 0)
	_say(keys == "Hold [%s] to take it." % key and on_pad == "Hold [%s] to take it." % pad_name and key != "" and left_alone == "a <b> and <nothing_bound> stay as written",
		"keys: a prompt's <use> reads '%s' from the keyboard and '%s' on a pad; words in <> that are no action stay ('%s')" % [keys, on_pad, left_alone])


# --- health on foot ---

func _shown_state() -> Array:
	var bar = combat.get("_health_bar")
	var seen: bool = bar != null and is_instance_valid(bar) and (bar.get_parent() as Control).visible
	return [combat.health_wanted, snappedf(combat.health_shown, 0.01), seen, str(combat._health_label.text) if combat.get("_health_label") != null else "-"]


func _health_part() -> void:
	await _wait(0.5)
	var s0 := _shown_state()
	_say(not me.armed() and not s0[0] and float(s0[1]) == 0.0 and not s0[2], "health: free hands at full health, the bar is not seen (wanted %s, shown %.2f, visible %s)" % [s0[0], s0[1], s0[2]])
	combat.damage(me, 20.0, 0, {"weapon": combat.bare, "from": dummy.global_position, "at": me.global_position + Vector3.UP, "dir": Vector3(0, 0, 1)})
	await _wait(0.5)
	var s1 := _shown_state()
	var left: float = combat.health_of(1)
	_say(s1[0] and float(s1[1]) >= 0.99 and s1[2] and left < combat.max_health() and s1[3] == str(int(ceil(left))), "health: a blow, the bar is seen at once (wanted %s, shown %.2f, visible %s) and reads '%s'" % s1)
	await _wait(1.2)              # (past the forced combat: only the hurt keeps it now)
	var s2 := _shown_state()
	combat.heal(1)
	var linger := float(combat.health_conf.get("linger", 3.0))
	var fade := float(combat.health_conf.get("fade", 0.6))
	await _wait(linger * 0.5)
	var s3 := _shown_state()
	await _wait(linger * 0.5 + fade * 0.5)
	var s4 := _shown_state()
	await _wait(fade + 0.4)
	var s5 := _shown_state()
	_say(s2[0] and not s3[0] and float(s3[1]) >= 0.99 and float(s4[1]) > 0.0 and float(s4[1]) < 1.0 and float(s5[1]) == 0.0 and not s5[2],
		"health: still hurt after the fight it is seen (%s); healed, it stays %.1f s (%.2f half-way), is fading (%.2f), then gone (%.2f, visible %s)" % [s2[0], linger, s3[1], s4[1], s5[1], s5[2]])
	await _fists_up()
	await _wait(0.3)
	var s6 := _shown_state()
	await _hands_free()
	_say(me.armed() == false and s6[0] and float(s6[1]) > 0.0, "health: fists up at full health, a fight on: the bar is seen (wanted %s, shown %.2f)" % [s6[0], s6[1]])


# --- the click into the window ---

func _click_part() -> void:
	await _stand()
	await _fists_up()
	var ready: bool = me.armed() and me.weapon == ""
	var heat0 := _heat(1)
	var swallowed0: int = Net.clicks_swallowed
	Net.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT)     # the system says the game lost the focus
	var disarmed: bool = not Net.clicks_armed
	var r := await _click()
	await _wait(0.6)
	var heat1 := _heat(1)
	_say(ready and disarmed and r[0] == 0 and r[1] <= 0.0 and heat1 == heat0 and Net.clicks_swallowed == swallowed0 + 1,
		"click: fists up (%s), the focus lost (clicks disarmed %s); the first click back raises no blow (%d), no harm (%.1f), no wanted (%d to %d); swallowed %d" % [ready, disarmed, r[0], r[1], heat0, heat1, Net.clicks_swallowed - swallowed0])
	r = await _click()
	_say(r[0] == 1 and r[1] > 0.0, "click: the next click punches the person ahead (%d blow, %.1f harm)" % r)


func _look_part() -> void:
	Net.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	var disarmed: bool = not Net.clicks_armed
	await _wait(0.4)
	var e := InputEventMouseMotion.new()
	e.relative = Vector2(3, 0)
	e.screen_relative = Vector2(3, 0)
	Input.parse_input_event(e)
	await _wait(0.1)
	var armed: bool = Net.clicks_armed
	me.rotation.y = 0.0
	me.pitch = -0.2
	me.pivot.rotation.x = me.pitch
	var r := await _click()
	_say(disarmed and armed and r[0] == 1 and r[1] > 0.0, "look: the focus lost (disarmed %s), a look round with the mouse arms the click (%s): it punches (%d blow, %.1f harm)" % [disarmed, armed, r[0], r[1]])
	await _hands_free()


# --- the guest ---

func _guest_part() -> void:
	if guest == 0:
		_say(false, "guest: no guest joined")
		return
	var body: Node3D = null
	for p in main.players.get_children():
		if int(p.peer_id) == guest:
			body = p
	if body == null:
		_say(false, "guest: no body for the guest on the host (players: %s)" % [main.players.get_children().map(func(p): return "%s/%d" % [p.name, int(p.peer_id)])])
		return
	body.global_position = spot + Vector3(-3, 0.05, 0)
	await _wait(0.8)
	await _ask(1)                 # the guest: stand, fists up, lose the focus, click
	var guest_blows := _fired.filter(func(f): return f[0] == guest).size()
	var said: Array = _guest_said.get(1, [false, "nothing"])
	_say(said[0] and guest_blows == 0, "guest-click: the guest's first click after losing the focus is swallowed (%s), and the host saw %d blows from it" % [said[1], guest_blows])
	await _ask(2)                 # the guest: fists away, report the bar at full health
	combat.damage(body, 20.0, 0, {"weapon": combat.bare, "from": body.global_position + Vector3(0, 0, -1), "at": body.global_position + Vector3.UP, "dir": Vector3(0, 0, 1)})
	await _wait(0.8)
	await _ask(3)                 # report: seen
	await _wait(1.0)
	combat.heal(guest)
	await _wait(float(combat.health_conf.get("linger", 3.0)) + float(combat.health_conf.get("fade", 0.6)) + 0.8)
	await _ask(4)                 # report: gone
	var a: Array = _guest_said.get(2, [false, "?"])
	var b: Array = _guest_said.get(3, [false, "?"])
	var c: Array = _guest_said.get(4, [false, "?"])
	_say(a[0] and b[0] and c[0], "guest-health: on the guest's own screen, at full health %s; after a blow %s; healed %s" % [a[1], b[1], c[1]])


func _ask(step: int) -> void:
	_guest_steps.erase(step)
	do_step.rpc_id(guest, step)
	var t := 0.0
	while not _guest_steps.has(step) and t < 10.0:
		await _wait(0.1)
		t += 0.1
	if not _guest_steps.has(step):
		_say(false, "guest: step %d not done in 10 s" % step)


@rpc("authority", "call_remote", "reliable")
func do_step(step: int) -> void:
	_run_step(step)


func _run_step(step: int) -> void:
	var ok := false
	var report := ""
	match step:
		1:
			Movement.conf()["hands"]["hit"] = 1.0
			await _fists_up()
			var ready: bool = me.armed()
			var swallowed0: int = Net.clicks_swallowed
			Net.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
			_mouse(MOUSE_BUTTON_LEFT, true)
			for i in 4:
				await get_tree().physics_frame
			_mouse(MOUSE_BUTTON_LEFT, false)
			await _wait(0.6)
			ok = ready and Net.clicks_swallowed == swallowed0 + 1
			report = "fists up %s, swallowed %d" % [ready, Net.clicks_swallowed - swallowed0]
		2:
			await _hands_free()
			await _wait(float(combat.health_conf.get("linger", 3.0)) + float(combat.health_conf.get("fade", 0.6)) + 0.4)      # (the fists were up a moment ago: past the linger)
			var s := _shown_state()
			ok = not me.armed() and not s[0] and float(s[1]) == 0.0
			report = "unseen (wanted %s, shown %.2f)" % [s[0], s[1]]
		3:
			var s := _shown_state()
			ok = s[0] and float(s[1]) >= 0.99 and s[2] and s[3] != "100" and s[3] != "-"
			report = "seen (wanted %s, shown %.2f, visible %s, '%s')" % s
		4:
			var s := _shown_state()
			ok = not s[0] and float(s[1]) == 0.0 and not s[2]
			report = "gone (wanted %s, shown %.2f, visible %s, '%s')" % s
	said.rpc_id(1, step, ok, report)


@rpc("any_peer", "call_remote", "reliable")
func said(step: int, ok: bool, report: String) -> void:
	_guest_steps[step] = true
	_guest_said[step] = [ok, report]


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
	print("FIRST_MINUTES %s %s" % ["ok  " if ok else "FAIL", what])


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
