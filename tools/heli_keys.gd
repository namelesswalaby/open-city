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
## Ends HELIKEYS: PASS or HELIKEYS: FAIL (n).

const RUNWAY_Z := -400.0
const RUNWAY_EAST := 2238.0

var main: Node
var me: Node3D
var craft: Node3D
var failed := 0
var _rest := 0.5


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if me.cam == null:                 # (headless, a player has no view and takes no input events)
		me.make_view()
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	me.auto_engine = false
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	await _wait(3.0)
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
