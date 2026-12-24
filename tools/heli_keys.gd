extends Node
## Check (item 240; walaby, 2026-12-07 20:44: "lets change the helicopter controls so wsad
## controls the pitch and your height is controlled by space and control. and to make it more
## intuitive lets change the crouch key to left control"; "also lets get a radio in the
## chopper"; "maybe that should be our engine switch for the helicopter").
##     -- --host --helikeys --port=24651        (no window needed)
##     ... --helikeys-break                      the controls as before item 240 (core/player.gd
##                                               HELI_OLD): must FAIL
## Every key is sent as a real key event (both codes set, as tools/airseat.gd does), so what is
## checked is the shipped binding as well as the code behind it. Parts, each one HELIKEYS line:
##   K1 Ctrl     the Left Control key is bound to crouch and the helicopter's descent, nothing else
##   K2 engine   at the controls on the ground, engine off: Space does not lift it and the rotor
##               stays still; N starts the engine; held Space does not lift it while the rotor
##               runs up; at full revs it climbs
##   K3 hold     Space let go: it holds its height (within 1 m over 3 s)
##   K4 down     Ctrl: it comes down
##   K5 nose     W: the nose goes down and it flies forward, holding its height
##   K6 turn     A: it turns left and banks into the turn
##   K7 back     S, from a hover: the nose comes up and it moves backward
##   K8 radio    its radio is on and playing a station
##   K9 hud      the vehicle's health bar says HELI, the driving HUD shows no speed of its own
##               (the flying instruments' airspeed is the one), the instruments show the
##               engine and the rotor's revs and no throttle
##   K10 off     N in the air stops the engine: the rotor runs down and it comes down
##   K11 car     in a car, Ctrl held does nothing: no brake, no handbrake, no pitch, no throttle
##   K12 foot    on foot, Ctrl crouches
##   K13 yaw     (card Q5) in a hover, each of the Left and Right arrow keys and the pad's LB and RB held 3 s:
##               it turns that way at least 60 degrees, banks under 5 and drifts under 3 m
##   K14 yaw     the same in forward flight (Left key, then RB): the nose turns at least four fifths as far as in
##               the hover, and it banks no more than its file's "bank" and 3 degrees (it asked for 15 degrees of
##               139 and judged no bank; Codex, 2026-12-23). It does bank: turned across its way it slides, and
##               leans to stop that, as it does hands off
##   K16 both    in a hover, A and the Left key held together 3 s, then D and the Right key, turn it as far as that
##               arrow key alone, within a tenth: the two were added up, twice the turning speed (Gemini, 2026-12-23)
##   K15 dial    in the helicopter LB and RB leave the station alone; the full stop and comma keys change it
##   K17 prompt  on a pad the driving HUD names a button for the dial only when one works there: none as shipped, the
##               bumpers once the yaw is moved off them, the new ones once the dial is moved
##     ... --helikeys-break=yaw                  the yaw is not passed on: K13 and K14 must FAIL
##     ... --helikeys-break=prompt               no button is ever named in a helicopter: K17 must FAIL
##     ... --helikeys-break=double               the two turns added up with no limit: K16 must FAIL
##     ... --helikeys-break=half                 the two together turn it half as hard: K16 must FAIL
##     ... --helikeys-break=weak                 the yaw weaker the faster it flies: K14 must FAIL
## With a guest (both copies with --helikeys-guest instead of --helikeys):
##     -- --host --helikeys-guest --port=N       and  -- --join=127.0.0.1 --helikeys-guest --port=N
## the host puts a helicopter out, the guest flies it up by its own keys and holds the Left key, then RB, 3 s each:
##   G1, G2      the host's helicopter turned by the guest's own angle within 5 degrees, at least 60
##   G3, G4      the guest's view and nose never jumped back, its nose came back less than 3 degrees from its furthest
##               while the key was held and for 3 s after, and its copy never snapped to the host's
## The guest ends HELIKEYS guest: PASS or FAIL. --helikeys-break=yaw on the guest: the yaw never leaves it, must FAIL.
## --helikeys-break=jump on the guest: its nose jumps 10 degrees back and forth again after the key is let go, must FAIL.
## Ends HELIKEYS: PASS or HELIKEYS: FAIL (n).

const Controls := preload("res://core/controls.gd")
const RUNWAY_Z := -400.0
const RUNWAY_EAST := 2238.0

var main: Node
var me: Node3D
var craft: Node3D
var failed := 0
var _rest := 0.5
var _watching := false            # host, with a guest: adding up how far the guest's helicopter turns
var _watched := 0.0
var _watch_from := 0.0
var _reports: Array = []          # host: [what, the guest's own angle, the host's]
var _guest_done := false


func run(m: Node) -> void:
	main = m
	name = "HeliKeys"              # (the same path on both copies, for the guest's reports)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if me.cam == null:                 # (headless, a player has no view and takes no input events)
		me.make_view()
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:police", "base:traffic"]:
			Rules.set_value(rule, 0)
		Rules.set_value("base:fall_harm", false)
	me.auto_engine = false
	if "--helikeys-break=yaw" in OS.get_cmdline_user_args():
		load("res://core/vehicle.gd").yaw_sent = false
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	await _wait(3.0)
	if "--helikeys-guest" in OS.get_cmdline_user_args():
		if multiplayer.is_server():
			await _host_half()
		else:
			await _guest_half()
		return
	_ctrl_bindings()
	await _helicopter()
	await _car()
	await _foot()
	print("HELIKEYS: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


func _check(what: String, ok: bool) -> void:
	print("HELIKEYS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += 1.0 / 60.0


## A key down or up, as a keyboard sends it.
func _key(code: Key, down: bool, echo := false) -> void:
	var k := InputEventKey.new()
	k.physical_keycode = code
	k.keycode = code
	k.pressed = down
	k.echo = echo
	if code == KEY_CTRL:
		k.ctrl_pressed = down
	Input.parse_input_event(k)


## Hold keys for `seconds` (each frame sent again, marked an echo, as a keyboard's repeat is).
func _hold(codes: Array, seconds: float) -> void:
	var t := 0.0
	var first := true
	while t < seconds:
		for c in codes:
			_key(c, true, not first)
		first = false
		await get_tree().physics_frame
		t += 1.0 / 60.0
	for c in codes:
		_key(c, false)
	await get_tree().physics_frame


func _tap(code: Key) -> void:
	_key(code, true)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_key(code, false)
	await get_tree().physics_frame


func _height() -> float:
	var p: Vector3 = craft.global_position
	return p.y - main.ground(Vector3(p.x, 0.0, p.z)).y


func _nose() -> float:
	return asin(clampf(craft.global_basis.z.y, -1.0, 1.0))


func _bank() -> float:
	return asin(clampf(craft.global_basis.x.y, -1.0, 1.0))


func _heading() -> float:
	return atan2(craft.global_basis.z.x, craft.global_basis.z.z)


func _ahead_speed() -> float:
	var b: Basis = craft.global_basis
	return craft.linear_velocity.dot(Vector3(b.z.x, 0.0, b.z.z).normalized())


## K1: which actions the Left Control key sets off.
func _ctrl_bindings() -> void:
	var hits: Array = []
	for action in InputMap.get_actions():
		var a := str(action)
		if a.begins_with("ui_"):
			continue
		for ev in InputMap.action_get_events(action):
			if ev is InputEventKey and (ev.physical_keycode == KEY_CTRL or ev.keycode == KEY_CTRL):
				hits.append(a)
	hits.sort()
	_check("K1 Ctrl is bound to %s (wanted: crouch and heli_down, nothing else)" % str(hits), hits == ["crouch", "heli_down"])


func _spawn(kind: String) -> Node3D:
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
	main.rpc_id(1, "request_spawn", kind, Transform3D(Basis(Vector3.UP, -PI * 0.5), where))
	await _wait(3.0)
	var v: Node3D = main.find_entity(kind, where, 6.0)
	if v == null:
		return null
	me.pending_vehicle = v
	v.rpc_id(1, "request_enter")
	await _wait(1.0)
	return v if me.vehicle == v else null


func _put_away() -> void:
	if is_instance_valid(craft):
		if craft.driver_id != 0:
			craft.rpc_id(1, "request_exit")
			await _wait(0.5)
		main.rpc_id(1, "request_remove", str(craft.name))
		await _wait(0.5)
	craft = null
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	me.velocity = Vector3.ZERO
	await _wait(1.0)


func _helicopter() -> void:
	craft = await _spawn("base:helicopter")
	if craft == null:
		_check("K2 a helicopter is spawned and the player is at its controls", false)
		return
	await _wait(1.0)
	_rest = _height()
	# K2: the engine.
	await _hold([KEY_SPACE], 3.0)
	var off_rise := _height() - _rest
	var off_spin: float = craft.rotor_spin
	var was_on: bool = craft.engine_on
	await _tap(KEY_N)
	await _wait(0.2)
	var on_after_n: bool = craft.engine_on
	var t := 0.0
	var early_rise := 0.0
	var spin_when_lifted := -1.0
	var from := _height()
	while t < 8.0:
		_key(KEY_SPACE, true, t > 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if craft.rotor_spin < 0.95:
			early_rise = maxf(early_rise, _height() - _rest)
		elif spin_when_lifted < 0.0 and _height() - _rest > 0.3:
			spin_when_lifted = craft.rotor_spin
	_key(KEY_SPACE, false)
	var climbed := _height() - from
	_check("K2 engine off: 3 s of Space rose it %.2f m, the rotor at %.2f (engine on at the start: %s); N started it: %s; while the rotor ran up it rose %.2f m; it left the ground with the rotor at %.2f; in 8 s of Space it climbed %.1f m" % [
			off_rise, off_spin, was_on, on_after_n, early_rise, spin_when_lifted, climbed],
		not was_on and off_rise < 0.1 and off_spin < 0.01 and on_after_n and early_rise < 0.1 and spin_when_lifted > 0.99 and climbed > 8.0)
	if climbed < 3.0:
		await _put_away()
		return
	# Climb on to a safe height for the rest.
	while _height() < 25.0 and t < 20.0:
		_key(KEY_SPACE, true, true)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	_key(KEY_SPACE, false)
	# K3: let go, it holds its height.
	await _wait(2.0)
	var y0: float = craft.global_position.y
	await _wait(3.0)
	var drift: float = craft.global_position.y - y0
	_check("K3 keys let go: in 3 s its height changed %.2f m (within 1)" % drift, absf(drift) < 1.0)
	# K4: Ctrl, down.
	y0 = craft.global_position.y
	await _hold([KEY_CTRL], 2.0)
	var fell: float = y0 - craft.global_position.y
	_check("K4 Ctrl held 2 s: it came down %.1f m (at least 1.5), the pilot still at the controls: %s" % [fell, me.vehicle == craft], fell > 1.5 and me.vehicle == craft)
	await _wait(2.0)
	# K5: W, nose down and forward.
	y0 = craft.global_position.y
	var low_nose := 0.0
	t = 0.0
	while t < 6.0:
		_key(KEY_W, true, t > 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		low_nose = minf(low_nose, _nose())
	_key(KEY_W, false)
	var fwd := _ahead_speed()
	var dy: float = craft.global_position.y - y0
	_check("K5 W held 6 s: nose down %.0f degrees, %.1f m/s forward (at least 12), height changed %.1f m (within 8)" % [rad_to_deg(-low_nose), fwd, dy],
		low_nose < deg_to_rad(-10.0) and fwd > 12.0 and absf(dy) < 8.0)
	# K6: A, a turn to the left, banking into it.
	var h0 := _heading()
	var lean := 0.0
	t = 0.0
	while t < 3.0:
		_key(KEY_A, true, t > 0.0)
		_key(KEY_W, true, t > 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		lean = minf(lean, _bank())
	_key(KEY_A, false)
	_key(KEY_W, false)
	var turned := wrapf(_heading() - h0, -PI, PI)
	_check("K6 A held 3 s (with W): it turned %.0f degrees left (at least 30), banked %.0f degrees into it" % [rad_to_deg(turned), rad_to_deg(-lean)],
		turned > deg_to_rad(30.0) and lean < deg_to_rad(-5.0))
	# K7: hands off to a hover, then S: nose up and backward.
	await _wait(9.0)
	var high_nose := 0.0
	t = 0.0
	while t < 4.0:
		_key(KEY_S, true, t > 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		high_nose = maxf(high_nose, _nose())
	_key(KEY_S, false)
	var back := _ahead_speed()
	_check("K7 S held 4 s from a hover: nose up %.0f degrees, %.1f m/s backward (at least 3)" % [rad_to_deg(high_nose), -back], high_nose > deg_to_rad(8.0) and back < -3.0)
	# K8: the radio.
	var station: String = main.radio.station_of(craft) if main.get("radio") != null else ""
	var on: Dictionary = main.radio.what_is_on(station) if station != "" else {}
	_check("K8 its radio has one (has_radio %s), is on station '%s', playing '%s'" % [craft.has_radio, station, str(on.get("title", ""))],
		craft.has_radio and station != "" and not on.is_empty())
	# K9: the HUD.
	await _wait(0.5)
	var hud: Node = main.get("drive_hud")
	var fv: Node = main.get("flight_view")
	var word: String = str(hud.health_word) if hud != null else ""
	var speed_seen: bool = hud != null and hud._speed != null and hud._speed.visible
	var line: String = str(fv.line) if fv != null else ""
	_check("K9 the health bar says '%s' (wanted HELI); the driving HUD shows a speed of its own: %s; the instruments say '%s'" % [word, speed_seen, line],
		word == "HELI" and not speed_seen and line.contains("Engine on") and line.contains("Rotor") and not line.contains("Throttle"))
	await _yaw()
	await _dial()
	# K10: N in the air, the engine off: the rotor runs down and it comes down. (High, so that
	# the engine started again catches it before the ground.)
	t = 0.0
	while _height() < 70.0 and t < 25.0:
		_key(KEY_SPACE, true, t > 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	_key(KEY_SPACE, false)
	await _wait(2.0)
	var h_before := _height()
	await _tap(KEY_N)
	await _wait(0.2)
	var off_now: bool = not craft.engine_on
	await _wait(3.0)
	var spin_3: float = craft.rotor_spin
	var h_3 := _height()
	_check("K10 N in the air at %.0f m: engine off %s; after 3 s the rotor at %.2f, the height %.0f m (came down %.1f m, at least 3)" % [h_before, off_now, spin_3, h_3, h_before - h_3],
		off_now and spin_3 < 0.5 and h_before - h_3 > 3.0)
	await _tap(KEY_N)                 # started again, and caught
	await _hold([KEY_SPACE], 5.0)
	print("HELIKEYS note: the engine started again at %.0f m, after 5 s of Space it is at %.0f m, the rotor at %.2f" % [h_3, _height(), craft.rotor_spin])
	await _put_away()
	var t2 := 0.0
	while me.dead and t2 < 15.0:
		await _wait(0.5)
		t2 += 0.5
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	await _wait(2.0)


func _button(code: JoyButton, down: bool) -> void:
	var b := InputEventJoypadButton.new()
	b.button_index = code
	b.pressed = down
	b.pressure = 1.0 if down else 0.0
	Input.parse_input_event(b)


## One yaw control held 3 s (with W too, in forward flight): how far the nose turned to the left, the most
## it banked and how far it drifted; `back` is the furthest the nose and the player's view turned
## the other way in one physics step.
func _yaw_held(input: Array, forward: bool, left: bool) -> Dictionary:
	var from: Vector3 = craft.global_position
	var was := _heading()
	var view: float = me.rotation.y
	var out := {"turned": 0.0, "bank": 0.0, "drift": 0.0, "back": 0.0, "view_back": 0.0, "view": 0.0, "far": 0.0, "lost": 0.0}
	var way := 1.0 if left else -1.0
	if input[0] == "pad":
		_button(input[1], true)
	var t := 0.0
	while t < 3.0:
		if input[0] == "key":
			_key(input[1], true, t > 0.0)
			if input.size() > 2:
				_key(input[2], true, t > 0.0)
		if forward:
			_key(KEY_W, true, true)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var step := wrapf(_heading() - was, -PI, PI)
		var view_step := wrapf(me.rotation.y - view, -PI, PI)
		was = _heading()
		view = me.rotation.y
		out["turned"] += step
		out["view"] += view_step
		out["back"] = maxf(out["back"], -step * way)
		out["far"] = maxf(out["far"], out["turned"] * way)
		out["lost"] = maxf(out["lost"], out["far"] - out["turned"] * way)
		out["view_back"] = maxf(out["view_back"], -view_step * way)
		out["bank"] = maxf(out["bank"], absf(_bank()))
		var off: Vector3 = craft.global_position - from
		out["drift"] = maxf(out["drift"], Vector2(off.x, off.z).length())
	if input[0] == "pad":
		_button(input[1], false)
	else:
		_key(input[1], false)
		if input.size() > 2:
			_key(input[2], false)
	if forward:
		_key(KEY_W, false)
	return out


const YAWS := [["the Left key", ["key", KEY_LEFT], true], ["the Right key", ["key", KEY_RIGHT], false],
	["LB", ["pad", JOY_BUTTON_LEFT_SHOULDER], true], ["RB", ["pad", JOY_BUTTON_RIGHT_SHOULDER], false]]


func _yaw() -> void:
	await _wait(5.0)
	var alone := {}                 # what turned it -> how far, in a hover
	for y in YAWS:
		await _wait(5.0)           # (to a hover)
		var o: Dictionary = await _yaw_held(y[1], false, y[2])
		var turned: float = o["turned"] * (1.0 if y[2] else -1.0)
		alone[y[0]] = turned
		_check("K13 %s held 3 s in a hover: it turned %.0f degrees %s (at least 60), banked %.1f (under 5), drifted %.1f m (under 3)" % [
				y[0], rad_to_deg(turned), "left" if y[2] else "right", rad_to_deg(o["bank"]), o["drift"]],
			turned > deg_to_rad(60.0) and o["bank"] < deg_to_rad(5.0) and o["drift"] < 3.0)
	for pair in [["A", KEY_LEFT, KEY_A, YAWS[0]], ["D", KEY_RIGHT, KEY_D, YAWS[1]]]:
		await _wait(5.0)
		var y: Array = pair[3]
		var both: Dictionary = await _yaw_held(["key", pair[1], pair[2]], false, y[2])
		var turned: float = both["turned"] * (1.0 if y[2] else -1.0)
		_check("K16 %s and %s held 3 s together in a hover: it turned %.0f degrees %s, %s alone %.0f (within a tenth)" % [
				pair[0], y[0], rad_to_deg(turned), "left" if y[2] else "right", y[0], rad_to_deg(alone[y[0]])],
			turned > deg_to_rad(60.0) and absf(turned - alone[y[0]]) <= alone[y[0]] * 0.1)
	for y in [YAWS[0], YAWS[3]]:
		await _wait(9.0)           # (to a hover: the turn before left it flying backward)
		await _hold([KEY_W], 6.0)
		var fast := _ahead_speed()
		var o: Dictionary = await _yaw_held(y[1], true, y[2])
		var turned: float = o["turned"] * (1.0 if y[2] else -1.0)
		var most: float = float(craft.fly["rotor"].get("bank", 0.35))
		_check("K14 %s held 3 s at %.0f m/s forward (at least 12): the nose turned %.0f degrees %s (at least four fifths of the %.0f in a hover), banked %.1f (%.1f at most)" % [
				y[0], fast, rad_to_deg(turned), "left" if y[2] else "right", rad_to_deg(alone[y[0]]), rad_to_deg(o["bank"]), rad_to_deg(most) + 3.0],
			fast > 12.0 and turned > alone[y[0]] * 0.8 and o["bank"] < most + deg_to_rad(3.0))
	await _wait(6.0)


func _dial() -> void:
	var seen: Array = []
	for b in [JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_LEFT_SHOULDER]:
		var before: String = main.radio.station_of(craft)
		_button(b, true)
		await _wait(0.3)
		_button(b, false)
		await _wait(0.3)
		seen.append(before == main.radio.station_of(craft))
	var keys: Array = []
	for k in [KEY_PERIOD, KEY_COMMA]:
		var before: String = main.radio.station_of(craft)
		await _tap(k)
		await _wait(0.6)
		keys.append(before != main.radio.station_of(craft))
	_check("K15 in the helicopter RB and LB left the station alone: %s; the full stop and comma keys changed it: %s" % [seen, keys],
		seen == [true, true] and keys == [true, true])
	await _prompt()


## What the HUD names for the dial on a pad, and whether RB and the D-pad's right side change the station.
func _prompt() -> void:
	var kept: bool = Controls.keep_user
	var was: Dictionary = Controls.user.duplicate(true)
	Controls.keep_user = false       # (nothing of this is written to the player's own file)
	for step in [["as shipped", {}, false, false, false],
			["the yaw moved to the D-pad", {"heli_yaw_left": ["left"], "heli_yaw_right": ["right"]}, true, true, false],
			["the dial moved to the D-pad", {"radio_prev": ["left"], "radio_next": ["right"]}, true, false, true]]:
		Controls.reset()
		for a in step[1]:
			Controls.rebind(a, "pad", step[1][a])
		var changed: Array = []
		for b in [JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_DPAD_RIGHT]:
			var before: String = main.radio.station_of(craft)
			_button(b, true)
			await _wait(0.3)
			_button(b, false)
			await _wait(0.6)
			changed.append(before != main.radio.station_of(craft))
		var named := str(main.drive_hud.read.get("key", ""))
		_check("K17 on a pad, %s: the HUD names '%s' for the dial (a button named: %s wanted); RB and the D-pad's right side change the station: %s (%s wanted)" % [
				step[0], named, step[2], changed, [step[3], step[4]]],
			Controls.pad and (named != "") == step[2] and changed == [step[3], step[4]] and (step[0] != "the dial moved to the D-pad" or not named.contains("rb")))
	Controls.reset()
	for a in was:
		Controls.user[a] = was[a]
		Controls._bind(a)
	Controls.keep_user = kept


## The host's half with a guest: a helicopter for them, and how far it turns here.
func _host_half() -> void:
	var t := 0.0
	while multiplayer.get_peers().is_empty() and t < 300.0:
		await _wait(0.5)
		t += 0.5
	if multiplayer.get_peers().is_empty():
		_check("a guest joined", false)
	else:
		var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
		main.rpc_id(1, "request_spawn", "base:helicopter", Transform3D(Basis(Vector3.UP, -PI * 0.5), where))
		await _wait(3.0)
		craft = main.find_entity("base:helicopter", where, 6.0)
		_check("a helicopter for the guest", craft != null)
		t = 0.0
		while craft != null and not _guest_done and not multiplayer.get_peers().is_empty() and t < 240.0:
			await get_tree().physics_frame
			t += 1.0 / 60.0
			if _watching:
				_watched += wrapf(_heading() - _watch_from, -PI, PI)
			_watch_from = _heading()
		_check("the guest flew both turns and said so (%d of 2)" % _reports.size(), _reports.size() == 2 and _guest_done)
		for i in _reports.size():
			var r: Array = _reports[i]
			_check("G%d the guest's %s: on the guest it turned %.1f degrees, on the host %.1f (within 5, and at least 60)" % [
					i + 1, r[0], rad_to_deg(r[1]), rad_to_deg(r[2])],
				absf(r[1] - r[2]) < deg_to_rad(5.0) and absf(r[2]) > deg_to_rad(60.0) and signf(r[2]) == (1.0 if i == 0 else -1.0))
	print("HELIKEYS: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(1.0)
	main.quit_quietly()


@rpc("any_peer", "reliable")
func _turn_begins() -> void:
	_watched = 0.0
	_watching = true


@rpc("any_peer", "reliable")
func _turn_ends(what: String, turned: float) -> void:
	_watching = false
	_reports.append([what, turned, _watched])


@rpc("any_peer", "reliable")
func _all_done() -> void:
	_guest_done = true


## The guest's half: gets in, starts it, climbs, and yaws by its own key and pad button.
func _guest_half() -> void:
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
	var t := 0.0
	while craft == null and t < 120.0:
		await _wait(0.5)
		t += 0.5
		craft = main.find_entity("base:helicopter", where, 6.0)
	if craft != null:
		me.position = craft.global_position + Vector3(0.0, 0.5, 3.0)      # (the host lets a guest in only from beside it)
		await _wait(1.0)
		me.pending_vehicle = craft
		craft.rpc_id(1, "request_enter")
		await _wait(2.0)
	if craft == null or me.vehicle != craft:
		_check("the guest is at the controls", false)
	else:
		await _tap(KEY_N)
		await _hold([KEY_SPACE], 9.0)
		await _wait(5.0)
		_check("the guest is up at %.0f m (at least 10), flying its own copy: %s" % [_height(), craft.predicting], _height() > 10.0 and craft.predicting)
		for i in 2:
			var y: Array = YAWS[0] if i == 0 else YAWS[3]
			var snaps: int = craft.predict_stats["snaps"]
			_turn_begins.rpc_id(1)
			await _wait(0.5)
			var h := _heading()
			var o: Dictionary = await _yaw_held(y[1], false, y[2])
			# 3 s more, every step of them looked at: it stops turning, and both copies agree.
			var way := 1.0 if y[2] else -1.0
			var all: float = o["turned"]
			var far: float = o["far"]
			var lost: float = o["lost"]
			var was := _heading()
			for s in 180:
				if "--helikeys-break=jump" in OS.get_cmdline_user_args() and (s == 60 or s == 90):
					craft.global_basis = Basis(Vector3.UP, deg_to_rad(-10.0 if s == 60 else 10.0) * way) * craft.global_basis
				await get_tree().physics_frame
				all += wrapf(_heading() - was, -PI, PI)
				was = _heading()
				far = maxf(far, all * way)
				lost = maxf(lost, far - all * way)
			_turn_ends.rpc_id(1, str(y[0]), all)
			await _wait(0.5)
			var snapped_by: int = craft.predict_stats["snaps"] - snaps
			_check("G%d %s: the guest's nose turned %.0f degrees from %.0f, the view %.0f with it; the furthest back in one step: nose %.2f, view %.2f degrees (each under 1); the most it came back from its furthest, held and for 3 s after, %.1f degrees (under 3); snaps to the host %d" % [
					i + 3, y[0], rad_to_deg(o["turned"]), rad_to_deg(h), rad_to_deg(o["view"]), rad_to_deg(o["back"]), rad_to_deg(o["view_back"]), rad_to_deg(lost), snapped_by],
				absf(o["turned"]) > deg_to_rad(60.0) and absf(o["view"]) > deg_to_rad(45.0) and o["back"] < deg_to_rad(1.0) and o["view_back"] < deg_to_rad(1.0) and lost < deg_to_rad(3.0) and snapped_by == 0)
	_all_done.rpc_id(1)
	print("HELIKEYS guest: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	main.quit_quietly()


func _car() -> void:
	craft = await _spawn("base:sedan")
	if craft == null:
		_check("K11 a car is spawned and the player is at its wheel", false)
		return
	await _wait(1.0)
	var worst := 0.0
	var t := 0.0
	while t < 1.5:
		_key(KEY_CTRL, true, t > 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		worst = maxf(worst, maxf(maxf(absf(craft.in_brake), absf(craft.in_hand)), maxf(absf(craft.in_pitch), absf(craft.in_throttle))))
	_key(KEY_CTRL, false)
	_check("K11 in a car, Ctrl held 1.5 s: the most any control moved was %.2f (brake, handbrake, pitch, throttle); still at the wheel: %s" % [worst, me.vehicle == craft],
		worst < 0.01 and me.vehicle == craft)
	await _put_away()


func _foot() -> void:
	await _wait(1.0)
	var before: String = me.stance
	await _tap(KEY_CTRL)
	await _wait(0.5)
	var after: String = me.stance
	await _tap(KEY_CTRL)
	await _wait(0.5)
	_check("K12 on foot, Ctrl: stance '%s' became '%s', and again '%s'" % [before, after, me.stance], before == "" and after == "crouch" and me.stance == "")
