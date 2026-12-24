extends Node
## Check: a gamepad from start to finish (pool P92; the seed, 2026-12-07 18:24).
##     -- --host --padplay --port=...
## One copy plays a session with a made-up pad and nothing else (Input.parse_input_event: the same
## actions, the same menus' focus and the same _unhandled_input as a pad in someone's hands). No key
## and no mouse event is made. Where the script does something itself (puts the player beside a thing
## it spawned, a person to fight, the sea for the boat, putting things back afterwards) it says so in a
## PADPLAY place line: those are not under test, everything else is.
##   P1 options  Start opens them, the pad's focus in them; the d-pad reaches the tabs and changes
##               tab; on Game the d-pad reaches the look-speed slider and right raises it; B closes
##   P2 rebind   on Keys the d-pad reaches jump's pad button; A, then X, binds jump to X; the d-pad
##               reaches "Every key as shipped" and A puts A back
##   P3 menu     d-pad up opens the spawn menu on the kinds, focus on the first; A opens Vehicles; the
##               d-pad down and A ("More" turning the page) spawn a sedan; B goes back a screen at a
##               time, as 0 does, and on the kinds closes the menu
##   P4 foot     the left stick walks, X runs further, A jumps
##   P5 fight    LB/RB reach bare hands; LT guards and faces the one ahead; RT strikes and hurts them
##   P6 drive    Y gets in, RT drives, the left stick steers, LT brakes, Y gets out
##   P7 fly      the menu's helicopter: Y in, RT climbs, the left stick pitches it forward
##   P8 boat     the menu's motorboat, spawned on the shore: Y in, RT drives it, Y out into the water
##   P9 map      Back opens the map, Back closes it
## Then one PADPLAY gap line for each action the controls files say a pad cannot do yet (pad_gap),
## and for each thing found that a pad could not do in the run.
##     --padplay-break=nopad   makes every pad event on device 7 with the buttons shifted (B for A,
##                             and so on): menus and play must FAIL
## Runs headless (the player is given its view, as tools/handplay.gd does). Ends PADPLAY: PASS or FAIL.

const Controls := preload("res://core/controls.gd")
const Options := preload("res://core/options.gd")
const EXPECT := 9                 # every step says at least one verdict: a script error part way must not pass

var main: Node
var me: Node
var failed := 0
var said := 0
var steps_done := 0
var breaking := false
var spawned: Array = []           # nodes, as the host makes them
var findings: Array = []


func run(m: Node) -> void:
	main = m
	main.trainer.classic = true       # (this checks the classic menus, kept behind Settings > Classic menus; the one menu is tools/trainer.gd, item 357)
	name = "PadPlay"
	breaking = "--padplay-break=nopad" in OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	Hooks.on("entity_spawned", func(info: Dictionary): spawned.append(info["entity"]))
	Hooks.on("player_told", func(i): print("PADPLAY told: %s (at %s, facing %.2f)" % [i.get("text", ""), me.global_position, me.rotation.y]))      # (a spawn refused says so here)
	_home = me.global_position
	if me.cam == null:
		me.make_view()
		print("PADPLAY place: headless, the player was given its view (Player.make_view) so it takes input events")
	await _wait(3.0)
	Net.ui_open = false
	await _button(JOY_BUTTON_LEFT_STICK)       # (who-is-that with nobody near: tells the game a pad is in hand)
	await _wait(0.3)
	var began := Time.get_ticks_msec()
	for st in [["P1 options", _options], ["P2 rebind", _rebind], ["P3 menu", _menu], ["P4 foot", _foot], ["P5 fight", _fight],
			["P6 drive", _drive], ["P7 fly", _fly], ["P8 boat", _boat], ["P9 map", _map]]:
		var was := failed
		var t0 := Time.get_ticks_msec()
		print("PADPLAY %s begins" % st[0])
		await st[1].call(st[0])
		steps_done += 1
		print("PADPLAY %s: %s in %.1f s" % [st[0], "done" if failed == was else "FAILED", (Time.get_ticks_msec() - t0) / 1000.0])
		await _tidy()
	Controls.reset()
	Options.set_pad("look", 1.0, false)
	for action in Controls.bound:
		var spec: Dictionary = Controls.bound[action] if Controls.bound[action] is Dictionary else {}
		if spec.has("pad_gap"):
			print("PADPLAY gap %s: %s" % [action, spec["pad_gap"]])
	for f in findings:
		print("PADPLAY gap found: %s" % f)
	var ok := failed == 0 and said >= EXPECT and steps_done == 9
	print("PADPLAY: %s (%d steps, %d verdicts, %d failed, %.0f s)" % ["PASS" if ok else "FAIL", steps_done, said, failed, (Time.get_ticks_msec() - began) / 1000.0])
	get_tree().quit(0 if ok else 1)


# --- P1, P2: the options and the keys ---

func _focus() -> Control:
	return get_viewport().gui_get_focus_owner()


## Presses one d-pad direction until `want` returns true of the focus, at most `most` times.
func _dpad_until(button: int, want: Callable, most: int) -> int:
	for i in most:
		var f := _focus()
		if f != null and want.call(f):
			return i
		await _button(button)
	var f := _focus()
	return most if f != null and want.call(f) else -1


func _options(label: String) -> void:
	var panel: Control = main.options_panel
	await _button(JOY_BUTTON_START)
	await _wait(0.3)
	var f := _focus()
	_say(panel.visible and f != null and panel.is_ancestor_of(f), "%s: Start opens the options (%s), the pad's focus on %s" % [label, panel.visible, _name(f)])
	var tabs: TabContainer = panel.tabs
	var ups := await _dpad_until(JOY_BUTTON_DPAD_UP, func(c): return c == tabs or c == tabs.get_tab_bar(), 30)
	var tab0 := tabs.current_tab
	await _button(JOY_BUTTON_DPAD_RIGHT)
	await _wait(0.2)
	var tab1 := tabs.current_tab
	_say(ups >= 0 and tab1 == tab0 + 1, "%s: the d-pad reaches the tabs (%d presses up, focus %s) and right turns to the next (%d to %d, '%s')" % [label, ups, _name(_focus()), tab0, tab1, tabs.get_tab_title(tab1) if tab1 >= 0 else "?"])
	if tabs.current_tab != 1:
		tabs.current_tab = 1
		findings.append("the options' tabs could not be changed with the d-pad (put on Game by the script)")
	var slider: Control = panel._pad_sliders["look"][0] if panel._pad_sliders.has("look") else null
	var downs := await _dpad_until(JOY_BUTTON_DPAD_DOWN, func(c): return c == slider, 60)
	var look0 := Options.pad_look
	for i in 3:
		await _button(JOY_BUTTON_DPAD_RIGHT)
	var look1 := Options.pad_look
	_say(downs >= 0 and look1 > look0, "%s: on Game the d-pad reaches the look speed (%d presses down) and right raises it (%.2f to %.2f)" % [label, downs, look0, look1])
	if downs < 0:
		findings.append("the look speed slider on the Game tab could not be reached with the d-pad (stopped on %s)" % _name(_focus()))
	Options.set_pad("look", look0, false)
	await _button(JOY_BUTTON_B)
	await _wait(0.3)
	_say(not panel.visible and not Net.ui_open and me.stance != "crouch", "%s: B closes them (open %s, the mouse free %s), and does not crouch ('%s')" % [label, panel.visible, Net.ui_open, me.stance])


func _rebind(label: String) -> void:
	var panel: Control = main.options_panel
	await _button(JOY_BUTTON_START)
	await _wait(0.3)
	var tabs: TabContainer = panel.tabs
	await _dpad_until(JOY_BUTTON_DPAD_UP, func(c): return c == tabs or c == tabs.get_tab_bar(), 30)
	var keys: Control = panel.keys_tab
	for i in 4:
		if tabs.get_current_tab_control() == keys:
			break
		await _button(JOY_BUTTON_DPAD_RIGHT)
	var on_keys := tabs.get_current_tab_control() == keys
	if not on_keys:
		tabs.current_tab = keys.get_index()
		findings.append("the Keys tab could not be reached with the d-pad (put there by the script)")
	var row: Array = keys._rows.get("jump", [])
	var pad_button: Control = row[1] if row.size() > 1 else null
	var key_button: Control = row[0] if row.size() > 0 else null
	var downs := await _dpad_until(JOY_BUTTON_DPAD_DOWN, func(c): return c == pad_button or c == key_button, 80)
	if _focus() == key_button:
		await _button(JOY_BUTTON_DPAD_RIGHT)
	var reached := pad_button != null and _focus() == pad_button
	await _button(JOY_BUTTON_A)
	await _wait(0.2)
	await _button(JOY_BUTTON_X)
	await _wait(0.3)
	var now_x := _has_button("jump", JOY_BUTTON_X)
	var a_gone := not _has_button("jump", JOY_BUTTON_A)
	_say(on_keys and reached and now_x and a_gone, "%s: the d-pad reaches the Keys tab (%s) and jump's pad button (%d presses, focus %s); A then X binds jump to X (%s, A gone %s)" % [label, on_keys, downs, _name(_focus()), now_x, a_gone])
	var all: Control = keys.find_child("AllShipped", true, false)
	if "--padplay-break=nochain" in OS.get_cmdline_user_args():
		for b: Control in [all, panel.find_child("AsShipped", true, false), panel.find_child("Resume", true, false), panel.find_child("CopyLog", true, false)] + keys.row_buttons().reduce(func(a, r): return a + r, []):
			for side in ["top", "bottom"]:
				b.set("focus_neighbor_" + side, NodePath())
	var to_all := await _dpad_until(JOY_BUTTON_DPAD_DOWN, func(c): return c == all, 200)
	await _button(JOY_BUTTON_A)
	await _wait(0.3)
	_say(to_all >= 0 and _has_button("jump", JOY_BUTTON_A) and not _has_button("jump", JOY_BUTTON_X), "%s: the d-pad reaches 'Every key as shipped' (%d presses) and A puts jump back on A (%s)" % [label, to_all, _has_button("jump", JOY_BUTTON_A)])
	if to_all < 0:
		findings.append("'Every key as shipped' could not be reached with the d-pad (stopped on %s)" % _name(_focus()))
	await _button(JOY_BUTTON_DPAD_DOWN)
	var at_reset: bool = _focus() != null and _focus().name == "AsShipped"
	await _button(JOY_BUTTON_DPAD_DOWN)
	var at_copy: bool = _focus() != null and _focus().name == "CopyLog"
	await _button(JOY_BUTTON_DPAD_UP)
	await _button(JOY_BUTTON_DPAD_UP)
	var back_up := _focus() == all
	await _button(JOY_BUTTON_DPAD_UP)
	var last_row: Array = keys.row_buttons().back()
	var at_last: bool = not last_row.is_empty() and _focus() == last_row[0]
	_say(at_reset and at_copy and back_up and at_last, "%s: down from 'Every key as shipped' goes As shipped (%s), then the report row (%s); up twice is back on it (%s) and once more the last key (%s)" % [label, at_reset, at_copy, back_up, at_last])
	if not (at_reset and at_copy and back_up and at_last):
		findings.append("the Keys tab's end does not chain with the d-pad")
	Controls.reset()
	await _button(JOY_BUTTON_B)
	await _wait(0.3)
	if panel.visible:
		await _button(JOY_BUTTON_START)
		await _wait(0.3)
	_say(not panel.visible and not Net.ui_open, "%s: the options closed from the Keys tab by the pad (open %s)" % [label, panel.visible])


# --- P3: the spawn menu ---

## Opens the spawn menu and spawns the thing with this id, by the d-pad and A only. Returns it, or null.
func _spawn_by_pad(id: String, label: String) -> Node:
	if main.spawn_menu.visible:
		main.spawn_menu.hide()
	await _button(JOY_BUTTON_DPAD_UP)
	await _wait(0.3)
	if not main.spawn_menu.visible:
		_say(false, "%s: d-pad up opens the spawn menu" % label)
		return null
	var kind: String = Mods.menu_group(Mods.defs[id])
	var at := -1
	for i in main.spawn_slots.size():
		if main.spawn_slots[i].get("kind", "") == kind:
			at = i
	for i in at:
		await _button(JOY_BUTTON_DPAD_DOWN)
	await _button(JOY_BUTTON_A)
	await _wait(0.2)
	spawned.clear()
	for page in 10:
		var target := -1
		var more := -1
		for i in main.spawn_slots.size():
			if main.spawn_slots[i].get("id", "") == id:
				target = i
			if main.spawn_slots[i].has("more"):
				more = i
		var go: int = target if target >= 0 else more
		if go < 0 or main.spawn_kind != kind:
			break
		var b: Control = main._spawn_list.get_child(go)
		await _dpad_until(JOY_BUTTON_DPAD_DOWN, func(c): return c == b, 12)
		await _button(JOY_BUTTON_A)
		await _wait(0.6)
		if target >= 0:
			break
	for n in spawned:
		if is_instance_valid(n) and str(n.get("def_id") if n.get("def_id") != null else "") == id:
			return n
	for n in spawned:
		if is_instance_valid(n) and n.is_in_group("vehicles"):
			return n
	return null


func _menu(label: String) -> void:
	await _button(JOY_BUTTON_DPAD_UP)
	await _wait(0.3)
	var f := _focus()
	_say(main.spawn_menu.visible and main.spawn_kind == "" and f != null and main.spawn_menu.is_ancestor_of(f), "%s: d-pad up opens the spawn menu on the kinds, the focus on %s" % [label, _name(f)])
	await _button(JOY_BUTTON_DPAD_UP)                # (up at the top: the menu must not shut under the pad)
	await _wait(0.2)
	var stayed: bool = main.spawn_menu.visible
	_say(stayed, "%s: d-pad up again, on the first button, keeps the menu open (%s)" % [label, stayed])
	if not stayed:
		findings.append("d-pad up on the spawn menu's first button shuts the menu (up is both the menu and moving up in it)")
	main.spawn_menu.hide()
	Net.ui_open = false
	var car: Node = await _spawn_by_pad("base:sedan", label)
	var screen: String = main.spawn_kind
	_say(car != null and main.spawn_menu.visible, "%s: A on Vehicles, the d-pad down and A spawn a sedan (%s), the menu stays on %s" % [label, _name(car), screen])
	var page: int = main.spawn_page
	var bs := 0
	while main.spawn_kind != "" and main.spawn_menu.visible and bs < 4:      # (a page back each, then the kinds)
		await _button(JOY_BUTTON_B)
		await _wait(0.2)
		bs += 1
	var back_to: String = main.spawn_kind
	var open_then: bool = main.spawn_menu.visible
	await _button(JOY_BUTTON_B)
	await _wait(0.3)
	_say(open_then and back_to == "" and bs == page + 1 and not main.spawn_menu.visible and not Net.ui_open, "%s: from page %d of %s, B goes back a screen at a time (%d presses to the kinds, the menu open %s), and B on the kinds closes it (open %s, the mouse free %s)" % [label, page + 1, screen, bs, open_then, main.spawn_menu.visible, Net.ui_open])
	if car != null:
		main.rpc_id(1, "request_remove", str(car.name))


# --- P4, P5: on foot and fighting ---

func _foot(label: String) -> void:
	_face_clear()
	var from: Vector3 = me.global_position
	var ahead: Vector3 = -me.global_basis.z
	_axis(JOY_AXIS_LEFT_Y, -1.0)
	await _wait(1.5)
	var walked: float = (me.global_position - from).dot(ahead)
	await _press(JOY_BUTTON_X, true)
	var mid: Vector3 = me.global_position
	await _wait(1.0)
	var ran: float = (me.global_position - mid).dot(ahead)
	await _press(JOY_BUTTON_X, false)
	_axis(JOY_AXIS_LEFT_Y, 0.0)
	await _wait(0.5)
	_say(walked > 3.0 and ran > walked / 1.5 * 1.2, "%s: the left stick walks %.1f m in 1.5 s; with X held it runs %.1f m in 1 s" % [label, walked, ran])
	var y0: float = me.global_position.y
	var top := y0
	await _button(JOY_BUTTON_A)
	for i in 12:
		await _wait(0.05)
		top = maxf(top, me.global_position.y)
	await _wait(0.8)
	_say(top > y0 + 0.4, "%s: A jumps %.2f m" % [label, top - y0])


func _fight(label: String) -> void:
	var presses := 0
	while not (me.weapon == "" and me.armed()) and presses < 20:      # (bare hands: no weapon, the fists up)
		await _button(JOY_BUTTON_RIGHT_SHOULDER)
		presses += 1
	_say(me.weapon == "" and me.armed(), "%s: RB steps to bare hands (weapon '%s', fists up %s) in %d presses" % [label, me.weapon, me.armed(), presses])
	var at: Vector3 = main.ground(me.global_position + (-me.global_basis.z) * 1.6 + Vector3.UP * 0.9)
	var spar: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "fighter": true})
	print("PADPLAY place: a person to fight put 1.6 m ahead (the menu has no people to fight)")
	await _wait(0.6)
	if not is_instance_valid(spar):
		_say(false, "%s: the person to fight is there" % label)
		return
	spar.health = 1000.0
	_axis(JOY_AXIS_TRIGGER_LEFT, 1.0)
	var held := 0.0
	while me.locked == null and held < 2.0:
		await _wait(0.1)
		held += 0.1
	var guarded: bool = me.stance == "block"
	var locked: Node = me.locked
	var h0: float = spar.health
	for i in 3:
		_axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
		await _wait(0.15)
		_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
		await _wait(0.6)
	_axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	await _wait(0.4)
	var h1: float = spar.health if is_instance_valid(spar) else -1.0
	_say(guarded and locked == spar, "%s: LT raises the guard ('%s') and faces the one ahead (%s)" % [label, me.stance if not guarded else "block", _name(locked)])
	_say(h1 < h0 - 10.0, "%s: three pulls of RT hurt them (health %.0f to %.0f)" % [label, h0, h1])
	if is_instance_valid(spar):
		spar.queue_free()


# --- P6, P7, P8: a car, a helicopter, a boat ---

func _get_in(v: Node3D, label: String) -> bool:
	me.global_position = v.global_position + v.global_basis.x * 2.2 + Vector3.UP * 0.3
	print("PADPLAY place: the player put beside the %s" % _name(v))
	await _wait(0.4)
	await _button(JOY_BUTTON_Y)
	var waited := 0.0
	while not me.in_car and waited < 4.0:
		await _wait(0.1)
		waited += 0.1
	_say(me.in_car and me.vehicle == v, "%s: Y gets in (%.1f s)" % [label, waited])
	if not me.in_car:
		var o = main.get("offers")
		if o != null:
			var seen := []
			for c in o.offers:
				seen.append("%s %s %.1f m%s" % [c.get("verb"), _name(c.get("thing")), float(c.get("d", 0.0)), " faced" if c.get("faced") else ""])
			print("PADPLAY why: the offers %s; the winner %s; done %s; stance '%s'" % [seen, o.winner.get("verb", "none"), o.done.slice(-3), me.stance])
			print("PADPLAY why: the car's reach %.1f m (player at %s, car at %s), ui_open %s (spawn menu %s, rules %s, options %s), vehicle %s, in_game %s, local %s" % [v.reach_from(me.global_position), me.global_position, v.global_position, Net.ui_open, main.spawn_menu.visible, main.rules_panel.visible, main.options_panel.visible, me.get("vehicle"), main.in_game, main.local_player() == me])
	await _wait(0.6)
	return me.in_car


func _ahead(v: Node) -> float:
	return (v as RigidBody3D).linear_velocity.dot((v as Node3D).global_basis.z) if v is RigidBody3D else 0.0


func _drive(label: String) -> void:
	_face_clear()
	var car: Node3D = await _spawn_by_pad("base:sedan", label)
	await _close_menu()
	if car == null:
		_say(false, "%s: a sedan from the menu" % label)
		return
	await _wait(0.8)
	if not await _get_in(car, label):
		return
	_axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await _wait(2.0)
	var speed := _ahead(car)
	var yaw0: float = car.rotation.y
	_axis(JOY_AXIS_LEFT_X, -1.0)
	await _wait(0.8)
	_axis(JOY_AXIS_LEFT_X, 0.0)
	var turned := absf(angle_difference(yaw0, car.rotation.y))
	_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	_say(speed > 3.0 and turned > 0.1, "%s: RT drives (%.1f m/s after 2 s), the left stick steers (%.2f rad in 0.8 s)" % [label, speed, turned])
	var fast := _ahead(car)
	_axis(JOY_AXIS_TRIGGER_LEFT, 1.0)
	await _wait(2.0)
	_axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	var slow := _ahead(car)
	_say(slow < fast * 0.6, "%s: LT brakes (%.1f to %.1f m/s)" % [label, fast, slow])
	await _wait(1.0)
	await _button(JOY_BUTTON_Y)
	await _wait(1.0)
	_say(not me.in_car, "%s: Y gets out" % label)
	main.rpc_id(1, "request_remove", str(car.name))


func _fly(label: String) -> void:
	_face_clear()
	var heli: Node3D = await _spawn_by_pad("base:helicopter", label)
	await _close_menu()
	if heli == null:
		_say(false, "%s: a helicopter from the menu" % label)
		return
	await _wait(1.0)
	if not await _get_in(heli, label):
		return
	await _button(JOY_BUTTON_X)        # the engine (item 240), then the rotor's run-up
	await _wait(3.0)
	_say(heli.get("engine_on") == true, "%s: X starts the engine (on: %s)" % [label, heli.get("engine_on")])
	var y0: float = heli.global_position.y
	_axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await _wait(6.0)
	var climbed: float = heli.global_position.y - y0
	_say(climbed > 3.0, "%s: RT climbs %.1f m in 6 s" % [label, climbed])
	var from: Vector3 = heli.global_position
	_axis(JOY_AXIS_LEFT_Y, -1.0)
	await _wait(3.0)
	_axis(JOY_AXIS_LEFT_Y, 0.0)
	_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	var flat := Vector2(heli.global_position.x - from.x, heli.global_position.z - from.z).length()
	_say(flat > 5.0, "%s: the left stick forward flies it on %.1f m in 3 s" % [label, flat])
	# LT brings it down (item 240), so that Y is a tap: in the air it must be held (item 212).
	var high: float = heli.global_position.y
	_axis(JOY_AXIS_TRIGGER_LEFT, 1.0)
	var took := 0.0
	while took < 30.0 and heli.leave_hold() > 0.0:
		await _wait(0.25)
		took += 0.25
	_axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	await _wait(1.5)
	_say(heli.leave_hold() == 0.0, "%s: LT brings it down %.1f m in %.1f s" % [label, high - heli.global_position.y, took])
	await _button(JOY_BUTTON_Y)
	await _wait(1.0)
	_say(not me.in_car, "%s: Y gets out (stance '%s')" % [label, me.stance])
	print("PADPLAY place: the helicopter taken away and the player put on the ground")
	main.rpc_id(1, "request_remove", str(heli.name))
	await _wait(0.5)


func _boat(label: String) -> void:
	var city = main.city
	var level := float(city.water_level)
	var shore := Vector3.INF
	var out_dir := Vector3.ZERO
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 4.0
			if out_dir == Vector3.ZERO and city.height(p.x, p.z) < level - 4.0 and city.height(p.x + d.x * 80.0, p.z + d.z * 80.0) < level - 4.0:
				out_dir = d
				shore = p
		if out_dir != Vector3.ZERO:
			break
	if out_dir == Vector3.ZERO:
		_say(false, "%s: the sea in the map" % label)
		return
	for i in 400:
		var p := shore - out_dir * i
		if level - float(city.height(p.x, p.z)) < 0.3:
			shore = p - out_dir * 15.0
			break
	me.global_position = Vector3(shore.x, city.surface(shore.x, shore.z) + 0.5, shore.z)
	me.velocity = Vector3.ZERO
	print("PADPLAY place: the player put on dry land 15 m in from the sea")
	await _wait(2.0)
	var boat: Node3D = await _spawn_by_pad("base:motorboat", label)
	await _close_menu()
	if boat == null:
		_say(false, "%s: a motorboat from the menu" % label)
		return
	await _wait(1.0)
	if not await _get_in(boat, label):
		return
	boat.global_transform = Transform3D(Basis.looking_at(-out_dir, Vector3.UP), boat.global_position)
	_axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await _wait(3.0)
	var speed := _ahead(boat)
	_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	_say(speed > 3.0, "%s: RT drives the boat (%.1f m/s after 3 s)" % [label, speed])
	await _wait(1.5)
	await _button(JOY_BUTTON_Y)
	await _wait(1.0)
	_say(not me.in_car, "%s: Y gets out (stance '%s')" % [label, me.stance])
	main.rpc_id(1, "request_remove", str(boat.name))


# --- P9: the map ---

func _map(label: String) -> void:
	await _button(JOY_BUTTON_BACK)
	await _wait(0.4)
	var opened: bool = main.map_view.is_open()
	await _button(JOY_BUTTON_BACK)
	await _wait(0.4)
	_say(opened and not main.map_view.is_open() and not Net.ui_open, "%s: Back opens the map (%s) and Back closes it (open %s)" % [label, opened, main.map_view.is_open()])


# --- between steps ---

## B backs a page at a time, then to the kinds, then shuts the menu: as many presses as the pages walked
## (a fixed three stopped being enough when the vehicles grew to a third page, Iteration 552).
func _close_menu() -> void:
	for i in main.spawn_page + 3:
		if not main.spawn_menu.visible:
			break
		await _button(JOY_BUTTON_B)
		await _wait(0.15)


func _tidy() -> void:
	for a in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y, JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		_axis(a, 0.0)
	if me.in_car:
		await _button(JOY_BUTTON_Y)
		await _wait(1.0)
	main.spawn_menu.hide()
	main.options_panel.hide()
	main.map_view.close()
	Net.ui_open = false
	await _wait(0.3)
	if me.in_car or me.stance in ["swim", "dive"] or me.global_position.distance_to(_home) > 1.0:
		me.global_position = _home + Vector3.UP * 0.3
		me.velocity = Vector3.ZERO
		await _wait(1.0)


var _home := Vector3.INF


## Faces the clearest way from where the player stands (and keeps that place as home).
func _face_clear() -> void:
	if _home == Vector3.INF:
		_home = me.global_position
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var best := -1.0
	for i in 16:
		var turn := i * PI / 8.0
		var from: Vector3 = me.global_position + Vector3.UP * 0.5
		var q := PhysicsRayQueryParameters3D.create(from, from + Vector3(-sin(turn), 0, -cos(turn)) * 25.0)
		q.exclude = [me.get_rid()]
		var hit := space.intersect_ray(q)
		var room: float = 25.0 if hit.is_empty() else from.distance_to(hit.position)
		if room > best:
			best = room
			me.rotation.y = turn


# --- the made-up pad ---

func _device() -> int:
	return 7 if breaking else 0


func _axis(axis: int, value: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.device = _device()
	e.axis = axis
	e.axis_value = value
	if breaking:
		e.axis = (axis + 1) % JOY_AXIS_SDL_MAX
	Input.parse_input_event(e)


func _press(button: int, down: bool) -> void:
	var e := InputEventJoypadButton.new()
	e.device = _device()
	e.button_index = ((button + 1) % 15) as JoyButton if breaking else button as JoyButton
	e.pressed = down
	e.pressure = 1.0 if down else 0.0
	Input.parse_input_event(e)
	await _wait(0.06)


func _button(button: int) -> void:
	await _press(button, true)
	await _wait(0.06)
	await _press(button, false)
	await _wait(0.06)


func _has_button(action: String, button: int) -> bool:
	for ev in InputMap.action_get_events(action):
		if ev is InputEventJoypadButton and ev.button_index == button:
			return true
	return false


func _name(n) -> String:
	if n == null or not is_instance_valid(n):
		return "nothing"
	var s: String = n.name
	if n is Button and (n as Button).text != "":
		s += " '%s'" % (n as Button).text.left(30)
	return s


func _say(ok: bool, what: String) -> void:
	said += 1
	if not ok:
		failed += 1
	print("PADPLAY %s: %s" % ["ok" if ok else "FAIL", what])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
