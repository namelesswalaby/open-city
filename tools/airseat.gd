extends Node
## Getting out of a flying helicopter (item 212; walaby, 2026-12-07, flying with a playtester
## aboard: "I pushed something I didn't mean to, and we jumped out of the helicopter. Both of us
## were kicked out"). It was X, the remove key under S: aimed from the chase camera through the
## aircraft, it deleted it, and Z (undo) deleted the helicopter just spawned; a vehicle gone puts
## everyone in it on foot. Now the build keys do nothing in a seat, and in the air the use key is
## held to get out (core/vehicle.gd leave_hold, core/player.gd _leave_step).
##
## Host (-- --host --airseat=pilot) flies; a guest (--join=... --airseat=ride) rides. Up in the
## air, each of them taps every key bound to anything a seat might do (the screens that open a
## menu aside), sent as real key presses; the host holds that both stay seated all the while. The
## pilot's use key held a moment, short of the hold, leaves him seated; held the whole hold, he is
## out and the helicopter, rotor winding down, falls with the guest still in its seat. The guest
## then holds its own use key and is out in the air. The verdict is the host's, from the seats
## it keeps (what the guest asked for is what the host gave it): "AIRSEAT: PASS".
## --airseat-break=hold (on the host): a tap gets out in the air (core/vehicle.gd air_guard off);
## --airseat-break=keys: the build keys work in a seat (core/player.gd build_in_seat). Each must turn it red.

const RUNWAY_Z := -400.0
const RUNWAY_EAST := 2238.0
const SKIP := ["pause", "map", "menu", "rules", "help", "overlay", "mark", "who", "talk", "photo", "debug_menu"]      # (each opens a screen: not keys a pilot presses in flight; menu_* and photo_* too. debug_menu, F7, since Iteration 520 opens the one menu, which keeps every key after it: item 297)

const TRACE := false
var main: Node
var me: Node3D
var failed := 0
var road := OS.get_cmdline_user_args().has("--airseat-road")  # both copies, same runway and seat check


func run(m: Node, which: String) -> void:
	if which == "room" or which == "roomride":       # another check: getting out boxed in (tools/way_out.gd)
		var way: Node = load("res://tools/way_out.gd").new()
		way.name = "WayOutCheck"                     # (the same path on both machines: the guest reports to it)
		m.add_child(way)
		way.run(m, which)
		return
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if me.cam == null:                 # (headless, a player has no view and takes no input events: tools/handplay.gd)
		me.make_view()
	if "--airseat-break=hold" in OS.get_cmdline_user_args():
		preload("res://core/vehicle.gd").air_guard = false
	if "--airseat-break=keys" in OS.get_cmdline_user_args():
		preload("res://core/player.gd").build_in_seat = true
	if which == "ride":
		await _ride()
	else:
		for rule in ["base:pedestrians", "base:police", "base:traffic"]:
			Rules.set_value(rule, 0)
		Rules.set_value("base:fall_harm", false)
		await _pilot()
	if which != "ride":
		print("AIRSEAT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	else:
		print("AIRSEAT guest: done, %d of its own checks failed" % failed)
	main.quit_quietly()


## Every key bound to something a seat might do, once each (a key under two actions, S for
## walking back and braking, once).
func _keys() -> Array:
	var out: Array = []
	var seen := {}
	for action in InputMap.get_actions():
		var a := str(action)
		if a.begins_with("ui_") or a.begins_with("menu_") or a.begins_with("photo") or a in SKIP:
			continue
		for ev in InputMap.action_get_events(action):
			if ev is InputEventKey:
				var code: int = ev.physical_keycode if ev.physical_keycode != 0 else ev.keycode
				if not seen.has(code):
					seen[code] = a
					out.append(ev)
	return out


## A key down or up, as tools/handplay.gd makes them (both codes set). A held key is sent again
## every frame (_hold), as handplay holds one.
func _key(ev: InputEventKey, down: bool, echo := false) -> void:
	var code: Key = ev.physical_keycode if ev.physical_keycode != KEY_NONE else ev.keycode
	var k := InputEventKey.new()
	k.physical_keycode = code
	k.keycode = code
	k.pressed = down
	k.echo = echo
	Input.parse_input_event(k)


## Hold a key until `seconds` have passed or `until` says so; the seconds it was held. After
## the first, each frame's press is marked an echo, as a keyboard's own repeat is (sent as fresh
## presses, one landed after the pilot was out, beside the door, and put him back in).
func _hold(ev: InputEventKey, seconds: float, until: Callable = Callable()) -> float:
	var t0 := Time.get_ticks_msec()
	var first := true
	while Time.get_ticks_msec() - t0 < int(seconds * 1000.0) and not (until.is_valid() and until.call()):
		_key(ev, true, not first)
		first = false
		await get_tree().physics_frame
		if TRACE:
			print("AIRSEAT trace: use down %s, held %.2f, view %s, ui %s, vehicle %s" % [Input.is_action_pressed("use"), me._leave_held, me.cam != null, Net.ui_open, me.vehicle])
	_key(ev, false)
	await _frames(2)
	return (Time.get_ticks_msec() - t0) / 1000.0


func _use_key() -> InputEventKey:
	for ev in InputMap.action_get_events("use"):
		if ev is InputEventKey:
			return ev
	return null


## Tap each key (down two frames, up), and after each look whether we are still seated.
## Returns the keys after which we were not.
func _tap_all(craft: Node3D) -> Array:
	var bad: Array = []
	for ev in _keys():
		_key(ev, true)
		await _frames(2)
		_key(ev, false)
		await _frames(6)
		if Net.ui_open:                    # (should not happen: the keys that open a screen are left out)
			Net.ui_open = false
		if is_instance_valid(craft) and craft.get("engine_on") == false and craft.driver_id == me.peer_id:
			craft.rpc_id(1, "request_engine", true)      # (N is the engine switch since item 240: the pilot starts it again at once)
		if me.vehicle != craft or not is_instance_valid(craft):
			bad.append(OS.get_keycode_string(ev.physical_keycode if ev.physical_keycode != 0 else ev.keycode))
			break
	return bad


# --- the host: the pilot ---------------------------------------------------------------------

func _pilot() -> void:
	me.position = main.ground(Vector3(RUNWAY_EAST - 20.0, 1.0, RUNWAY_Z + 16.0))
	var took := 0.0
	while took < 60.0 and main.players.get_child_count() < 2:
		await _wait(0.5)
		took += 0.5
	await _wait(4.0)
	var guest := _guest_id()
	if guest == 0:
		_check("a guest joins", false)
		return
	var where: Vector3 = main.ground(Vector3(RUNWAY_EAST - 40.0, 0.8, RUNWAY_Z))
	var model := "base:sedan" if road else "base:helicopter"
	main.rpc_id(1, "request_spawn", model, Transform3D(Basis(Vector3.UP, -PI * 0.5), where))
	await _wait(3.0)
	var craft: Node3D = main.find_entity(model, where, 6.0)
	if craft == null:
		_check("%s is spawned" % model, false)
		return
	me.pending_vehicle = craft
	craft.rpc_id(1, "request_enter")
	await _wait(1.0)
	_check("the pilot gets in (on the ground a tap of the use key needs no hold: %.1f s)" % craft.leave_hold(), me.vehicle == craft and craft.leave_hold() == 0.0)
	if me.vehicle != craft:
		return
	took = 0.0
	while took < 30.0 and craft.seat_of(guest) < 0:
		await _hover(0.5, 0.0)
		took += 0.5
	_check("the guest is given a seat: %d" % craft.seat_of(guest), craft.seat_of(guest) >= 0)
	if craft.seat_of(guest) < 0:
		return
	if road:
		var start := craft.global_position
		await _hover(6.0, 1.0)
		_check("host drives the sedan with the guest aboard", craft.global_position.distance_to(start) > 5.0 and craft.seat_of(guest) >= 0)
		await _hover(5.0, 0.0)
		return
	# Up, then hover while both tap every key. The guest starts its own once it sees it 12 m up.
	var lost := false
	var t0 := Time.get_ticks_msec()
	me.auto_drive = Vector4(1.0, 0.0, 0.0, 0.0)
	while Time.get_ticks_msec() - t0 < 9000:
		await get_tree().physics_frame
		lost = lost or not is_instance_valid(craft) or craft.seat_of(guest) < 0
	me.auto_drive = Vector4.ZERO
	var high := _height(craft)
	_check("up: %.0f m over the ground, the hold to get out now %.1f s" % [high, craft.leave_hold()], high > 15.0 and craft.leave_hold() > 0.5)
	var bad: Array = await _tap_all(craft)
	_check("in the air the pilot taps every key a seat might use (%d of them): still at the controls, the helicopter still there; out after: %s" % [_keys().size(), str(bad)],
		bad.is_empty() and is_instance_valid(craft) and craft.driver_id == multiplayer.get_unique_id())
	if not bad.is_empty() or not is_instance_valid(craft):
		return
	# The guest is tapping its own keys meanwhile: hover until it has had time for all of them.
	t0 = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 6000:
		await get_tree().physics_frame
		lost = lost or craft.seat_of(guest) < 0
	_check("the guest stayed in its seat all the while it tapped its keys (on the host's word)", not lost)
	var use := _use_key()
	await _hold(use, 0.4)
	await _wait(0.3)
	_check("the use key held 0.4 s in the air, short of the hold: the pilot still at the controls", me.vehicle == craft and craft.driver_id == multiplayer.get_unique_id())
	var before := _height(craft)
	var held: float = await _hold(use, 2.5, func(): return me.vehicle == null)
	await _frames(3)                   # (the host's own request is answered a frame later)
	_check("the use key held: the pilot is out after %.2f s, %.0f m up, the seat free on the host: %s" % [held, before, str(craft.driver_id == 0)],
		me.vehicle == null and craft.driver_id == 0 and held > 0.8 and before > 10.0)
	await _wait(1.0)
	_check("the pilot gone, the guest is still in its seat a second later (seat %d), %.0f m up" % [craft.seat_of(guest), _height(craft)], craft.seat_of(guest) >= 0)
	var top := _height(craft)
	took = 0.0
	var out_at := -1.0
	while took < 12.0:
		await _wait(0.1)
		took += 0.1
		if craft.seat_of(guest) < 0:
			out_at = _height(craft)
			break
	_check("the guest gets out with its use key held, %.0f m up (the pilot left it at %.0f m)" % [out_at, top], out_at > 1.5)
	await _wait(4.0)
	_check("nobody at the controls, the helicopter comes down: %.0f m to %.0f m in %.0f s" % [top, _height(craft), took + 4.0], _height(craft) < top - 3.0)
	await _wait(2.0)


func _hover(seconds: float, throttle: float) -> void:
	me.auto_drive = Vector4(throttle, 0.0, 0.0, 0.0)
	await _wait(seconds)


func _guest_id() -> int:
	for p in main.players.get_children():
		if int(str(p.name)) != multiplayer.get_unique_id():
			return int(str(p.name))
	return 0


# --- the guest: the passenger ----------------------------------------------------------------

func _ride() -> void:
	var took := 0.0
	var heli: Node3D = null
	var near := Vector3(RUNWAY_EAST - 40.0, 0.0, RUNWAY_Z)
	while took < 60.0 and heli == null:
		await _wait(0.5)
		took += 0.5
		heli = main.find_entity("base:sedan" if road else "base:helicopter", Vector3(near.x, main.ground(near).y + 0.8, near.z), 10.0)
	if heli == null:
		_check("the guest sees the vehicle", false)
		return
	while took < 60.0 and heli.driver_id == 0:
		await _wait(0.5)
		took += 0.5
	me.position = heli.global_position + heli.global_basis.x * 2.5
	await _wait(1.0)
	me.pending_ride = heli
	heli.rpc_id(1, "request_ride")
	await _wait(2.0)
	_check("the guest takes a seat", me.vehicle == heli)
	if me.vehicle != heli:
		return
	if "--airseat-break=order" in OS.get_cmdline_user_args():
		heli.get_node("NetBody").process_physics_priority = 0
	# At the next step boundary both transforms from the previous tick are final.
	var worst := 0.0
	var samples := 0
	var last := heli.global_position
	took = 0.0
	while took < (6.0 if road else 30.0) and is_instance_valid(heli) and me.vehicle == heli and me.riding >= 0 and (road or _height(heli) < 12.0):
		await get_tree().physics_frame
		took += get_physics_process_delta_time()
		if not is_instance_valid(heli) or me.vehicle != heli or me.riding < 0:
			break
		if heli.global_position.distance_to(last) > 0.01:
			samples += 1
			worst = maxf(worst, me.global_position.distance_to(heli.to_global(heli.seats[me.riding])))
		last = heli.global_position
	_check("the guest follows the same vehicle pose over %d moving ticks, worst seat gap %.3f m" % [samples, worst], samples >= (60 if road else 3) and worst <= 0.01)
	if road:
		return
	var bad: Array = await _tap_all(heli)
	_check("the passenger taps every key in the air: still seated; out after %s" % str(bad), bad.is_empty())
	took = 0.0
	while took < 40.0 and is_instance_valid(heli) and heli.driver_id != 0:
		await _wait(0.1)
		took += 0.1
	await _wait(1.0)
	_check("the pilot gone, the passenger still in its seat (as it sees it)", me.vehicle == heli)
	var use := _use_key()
	var held: float = await _hold(use, 2.5, func(): return me.vehicle == null)
	_check("the passenger holds its use key and is out after %.2f s" % held, me.vehicle == null)
	await _wait(3.0)


# --- helpers ---------------------------------------------------------------------------------

func _height(v: Node3D) -> float:
	if not is_instance_valid(v):
		return -1.0
	var p: Vector3 = v.global_position
	return p.y - main.city.height(p.x, p.z)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _check(what: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("AIRSEAT ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
