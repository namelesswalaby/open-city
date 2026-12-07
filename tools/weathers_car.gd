extends Node
## Check: the weather on a car, and the stand-in umbrella under a roof (Ada's design, Iteration 287,
## Part 7 and Part 8, rule W10; WS8), both halves.
##     host:  -- --host --weathers=car --port=P
##     guest: -- --join=127.0.0.1 --weathers=car --port=P   (a few seconds after the host)
## Started by tools/weathers.gd for =car. High over the spawn (above the town's roofs, so that the
## sky over it is open), the host lays a floor and can put a roof 6 m over the car's path (on both
## machines: a roof is a solid each machine has). A sedan with the game at its wheel (autopilot) is
## carried round a circle of 30 m at 20 m/s by the check (frozen, so nothing but the check moves it;
## the guest's copy glides after the host's as any car does). A walker who carries an umbrella in
## rain stands on the floor. Then:
##   C1 wipers by the rain: clear, drizzle, rain and storm give 0, 1, 2, 2 as the file's rain says
##      (under 0.15 none, under 0.6 slow, else fast), on the car the game drives
##   C2 parked in rain (stood still, the game at the wheel): spray 0; nobody at the wheel: wipers 0
##   C3 dry (clear), 20 m/s: spray 0
##   C4 rain, in the open, 20 m/s: spray over 0.5, and as core/weather.gd's sum says (within 0.05)
##   C5 rain, under the roof, 20 m/s: spray 0, open 0
##   C6 the umbrella: up in rain in the open (the PC's model in the hand, core/umbrella.gd), down
##      under the roof
##   G1 the guest's copy: the same wipers in each weather, and spray 0 parked, dry and under the roof,
##      over 0.5 at 20 m/s in the open rain, within 0.1 of the host's; its walker's umbrella the same
## `--weathers-break=open` (on both: core/weather.gd open_ignored, every place open): C5, C6 and G1
## must FAIL.

const Weather := preload("res://core/weather.gd")
const Figure := preload("res://core/figure.gd")
const RADIUS := 30.0
const SPEED := 20.0
const UP := 150.0                    # metres over the spawn's ground

var main: Node
var failed := 0
var checks := 0
var states: Dictionary = {}
var car: RigidBody3D
var centre := Vector3.ZERO
var moving := false
var _angle := 0.0
var _roof: StaticBody3D
var _floor: StaticBody3D
var _guest_reports: Dictionary = {}


func run(m: Node) -> void:
	main = m
	if OS.get_cmdline_user_args().has("--weathers-break=open"):
		Weather.open_ignored = true
		print("WEATHERS: the break: open ignored")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.shared_changed.connect(_on_shared)
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("WEATHERS %s %s" % [what, "PASS" if ok else "FAILED"])


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _hold(name: String) -> void:
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number(name))


func _num(state: String, key: String, fallback: float) -> float:
	return float((states.get(state, {}) as Dictionary).get(key, fallback))


## The wipers the file's rain gives (Part 3: none under 0.15, slow under 0.6, else fast).
func _wipers_for(state: String) -> int:
	var r := _num(state, "rain", 0.0)
	return 0 if r < 0.15 else (1 if r < 0.6 else 2)


func _end() -> void:
	print("WEATHERS: ", "PASS (%d verdicts)" % checks if failed == 0 else "FAIL (%d of %d)" % [failed, checks])
	Net.share("wxcar_end", true)
	await _wait(2.0)                     # (the guest leaves first)
	get_tree().quit(0 if failed == 0 else 1)


@rpc("any_peer", "reliable")
func _report(phase: String, data: Dictionary) -> void:
	if multiplayer.is_server():
		_guest_reports[phase] = data


## The floor and the roof, laid the same on both machines from what the host shares.
func _on_shared(key, v) -> void:
	if key == "wxcar_centre":
		centre = Vector3(float(v[0]), float(v[1]), float(v[2]))
		_lay_floor()
	elif key == "wxcar_roof":
		_set_roof(bool(v))


func _plate(at: Vector3, size: Vector3, name: String) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.name = name
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	cs.shape = box
	b.add_child(cs)
	main.add_child(b)
	b.global_position = at
	return b


func _lay_floor() -> void:
	if _floor == null:
		_floor = _plate(centre + Vector3(0, -3.0, 0), Vector3(90, 1, 90), "WxCarFloor")


func _set_roof(on: bool) -> void:
	if on and _roof == null:
		_roof = _plate(centre + Vector3(0, 6.0, 0), Vector3(90, 1, 90), "WxCarRoof")
	elif not on and _roof != null:
		_roof.queue_free()
		_roof = null


func _physics_process(delta: float) -> void:
	if car == null or not is_instance_valid(car) or not multiplayer.is_server():
		return
	if moving:
		_angle += SPEED / RADIUS * delta
	var at := centre + Vector3(cos(_angle), 0, sin(_angle)) * RADIUS
	car.global_transform = Transform3D(Basis(Vector3.UP, -_angle), at)


## Spray, open and wipers of `c` sampled for `secs` (the car looks four times a second): the
## median spray, the least and most.
func _sample(c: Node, secs: float) -> Dictionary:
	var sprays: Array = []
	var opens: Array = []
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < secs * 1000.0:
		await _wait(0.25)
		if is_instance_valid(c):
			sprays.append(float(c.spray))
			opens.append(float(c.open))
	sprays.sort()
	return {"spray": sprays[sprays.size() / 2] if not sprays.is_empty() else -1.0,
		"low": sprays.front() if not sprays.is_empty() else -1.0, "high": sprays.back() if not sprays.is_empty() else -1.0,
		"open": opens.back() if not opens.is_empty() else -1.0, "wipers": int(c.wipers) if is_instance_valid(c) else -1}


## Up, and (with a figure) the PC's model in the hand, not the old stand-in cone (Windows 109).
func _umbrella_of(n: Node) -> bool:
	return is_instance_valid(n) and bool(n.umbrella) and (n.figure == null or (bool(n._umbrella_held) and is_instance_valid(n.figure.held) and str(n.figure.held.name) == "Umbrella"))


## Phase `name`: tell the guest, wait for things to settle, sample here, wait for the guest's word.
func _phase(name: String, settle: float = 1.5) -> Dictionary:
	Net.share("wxcar_phase", name)
	await _wait(settle)
	var here: Dictionary = await _sample(car, 2.0)
	var started := Time.get_ticks_msec()
	while not _guest_reports.has(name) and Time.get_ticks_msec() - started < 10000:
		await get_tree().physics_frame
	here["guest"] = _guest_reports.get(name, {})
	return here


func _host() -> void:
	var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/weather/states.json"))
	states = parsed.get("states", {}) if parsed is Dictionary else {}
	var me: Node3D = main.local_player()
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	_hold("clear")
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var ground: Vector3 = main.ground(Vector3(float(s[0]), 1.0, float(s[2])))
	centre = ground + Vector3.UP * UP
	Net.share("wxcar_centre", [centre.x, centre.y, centre.z])
	_lay_floor()
	_set_roof(false)
	Net.share("wxcar_roof", false)
	me.teleport(centre + Vector3(0, -1.5, 0))
	var started := Time.get_ticks_msec()
	while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - started < 60000:
		await get_tree().physics_frame
	if multiplayer.get_peers().is_empty():
		_check(false, "C0 no guest came in 60 s")
		await _end()
		return
	car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), centre + Vector3(RADIUS, 0, 0)), "transient": true})
	car.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	car.freeze = true
	car.autopilot = true
	var rain_umb := _num("rain", "umbrellas", 0.0)
	var pick := 4000
	for p in range(4000, 9000):
		if (Figure.number_for(p, "umbrella") % 1000) / 1000.0 < rain_umb - 0.05:
			pick = p
			break
	var spot := centre + Vector3(0, -1.6, 0)
	var walker: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot), "path": [spot, spot + Vector3(0.8, 0, 0)], "pick": pick, "armed": false, "transient": true})
	Net.share("wxcar_walker", str(walker.name))
	await _wait(4.0)                     # (the guest's copies made, the walker standing)

	# C1: wipers by the rain
	var lines: Array = []
	var c1 := true
	var g_wipers := true
	var g_lines: Array = []
	for st in ["clear", "drizzle", "rain", "storm"]:
		_hold(st)
		var r: Dictionary = await _phase("wipers_" + st, 1.0)
		var want := _wipers_for(st)
		lines.append("%s %d (%d)" % [st, int(r["wipers"]), want])
		c1 = c1 and int(r["wipers"]) == want
		var g: Dictionary = r["guest"]
		g_lines.append("%s %s" % [st, str(g.get("wipers", "no word"))])
		g_wipers = g_wipers and int(g.get("wipers", -1)) == want
	_check(c1, "C1 wipers by the rain (the file's): %s" % ", ".join(lines))

	# C2: parked in rain
	_hold("rain")
	moving = false
	var parked: Dictionary = await _phase("parked")
	car.autopilot = false
	await _wait(1.0)
	var nobody_wipers := int(car.wipers)
	car.autopilot = true
	_check(float(parked["high"]) == 0.0 and nobody_wipers == 0 and float(Weather.now().get("wet", 0.0)) > 0.9,
		"C2 parked in rain (wet %.2f): spray %.3f at most, wipers %d with the game at the wheel, %d with nobody" % [
			float(Weather.now().get("wet", 0.0)), float(parked["high"]), int(parked["wipers"]), nobody_wipers])

	# C3: dry, 20 m/s
	_hold("clear")
	moving = true
	var dry: Dictionary = await _phase("dry")
	_check(float(dry["high"]) == 0.0, "C3 dry at %.0f m/s: spray %.3f at most" % [SPEED, float(dry["high"])])

	# C4: rain, open, 20 m/s
	_hold("rain")
	var wet: Dictionary = await _phase("rain_open")
	var want_spray := Weather.spray_for(float(Weather.now().get("wet", 0.0)), 1.0, SPEED)
	var umb_open := _umbrella_of(walker)
	_check(float(wet["spray"]) > 0.5 and absf(float(wet["spray"]) - want_spray) < 0.05 and float(wet["open"]) == 1.0,
		"C4 rain in the open at %.0f m/s: spray %.3f (%.3f to %.3f; the sum says %.3f), open %.0f" % [
			SPEED, float(wet["spray"]), float(wet["low"]), float(wet["high"]), want_spray, float(wet["open"])])

	# C5: rain, under the roof, 20 m/s
	_set_roof(true)
	Net.share("wxcar_roof", true)
	var under: Dictionary = await _phase("rain_roof")
	var umb_roof := _umbrella_of(walker)
	_check(float(under["high"]) == 0.0 and float(under["open"]) == 0.0,
		"C5 rain under a roof at %.0f m/s: spray %.3f at most, open %.0f" % [SPEED, float(under["high"]), float(under["open"])])

	# C6: the umbrella
	_check(umb_open and not umb_roof and is_instance_valid(walker),
		"C6 the walker's umbrella (number %d) in rain: up in the open %s, down under the roof %s" % [pick, umb_open, not umb_roof])

	# G1: the guest
	var gp: Dictionary = parked["guest"]
	var gd: Dictionary = dry["guest"]
	var gw: Dictionary = wet["guest"]
	var gu: Dictionary = under["guest"]
	var g_ok: bool = g_wipers and float(gp.get("high", 1)) == 0.0 and float(gd.get("high", 1)) == 0.0 \
		and float(gw.get("spray", 0)) > 0.5 and absf(float(gw.get("spray", 0)) - float(wet["spray"])) < 0.1 \
		and float(gu.get("high", 1)) == 0.0 and gw.get("umbrella") == umb_open and gu.get("umbrella") == umb_roof
	_check(g_ok, "G1 the guest's copy: wipers %s; spray parked %s, dry %s, open rain %s (the host %.3f), under the roof %s; its walker's umbrella open %s, roof %s" % [
		", ".join(g_lines), str(gp.get("high", "no word")), str(gd.get("high", "no word")), str(gw.get("spray", "no word")),
		float(wet["spray"]), str(gu.get("high", "no word")), str(gw.get("umbrella", "?")), str(gu.get("umbrella", "?"))])

	moving = false
	_set_roof(false)
	Net.share("wxcar_roof", false)
	Rules.set_value(Weather.RULE, false)
	Rules.set_value(Weather.HOLD, 0)
	await _end()


func _guest() -> void:
	var started := Time.get_ticks_msec()
	while not Net.shared.has("wxcar_centre") and Time.get_ticks_msec() - started < 120000:
		await get_tree().physics_frame
	if Net.shared.has("wxcar_centre"):
		_on_shared("wxcar_centre", Net.shared["wxcar_centre"])
		main.local_player().teleport(centre + Vector3(2, -1.5, 2))
	var done: Dictionary = {}
	while not Net.shared.has("wxcar_end") and Time.get_ticks_msec() - started < 300000:
		await get_tree().physics_frame
		var phase := str(Net.shared.get("wxcar_phase", ""))
		if phase == "" or done.has(phase):
			continue
		done[phase] = true
		var settle := 1.0 if phase.begins_with("wipers_") else 1.5
		await _wait(settle)
		var c: Node = _the_car()
		var r: Dictionary = await _sample(c, 2.0) if c != null else {"spray": -1.0, "high": -1.0, "wipers": -1}
		var w: Node = null
		for n in get_tree().get_nodes_in_group("npcs"):
			if str(n.name) == str(Net.shared.get("wxcar_walker", "")):
				w = n
		r["umbrella"] = _umbrella_of(w)
		print("WEATHERS guest %s %s" % [phase, str(r)])
		_report.rpc_id(1, phase, r)
	await _wait(0.3)
	get_tree().quit(0)


## The guest's copy of the check's car: the sedan nearest the circle's middle.
func _the_car() -> Node:
	var best: Node = null
	var best_d := INF
	for n in get_tree().get_nodes_in_group("vehicles"):
		if is_instance_valid(n) and str(n.get("def_id")) == "base:sedan":
			var d: float = (n as Node3D).global_position.distance_to(centre)
			if d < best_d:
				best_d = d
				best = n
	return best if best_d < RADIUS + 10.0 else null
