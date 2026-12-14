extends Node
## Check: the weather's grip (Ada's design, Iteration 287, Part 7 and rules W5, W6, W10; WS4),
## both halves, started by tools/weathers.gd for --weathers=grip:
##     host:  -- --host --weathers=grip --seed=1 --port=P
##     guest: -- --join=127.0.0.1 --weathers=grip --port=P   (a few seconds after the host)
## On the airport's runway (tools/handbrake.gd's: flat, wide, nothing to hit), traffic, people and
## police off. The host waits for the guest, then:
##   R0 the pin: a test stands dry (Weather.wet_now() 0), a car's wet share 1 and its tyres their
##      file's grip (W6)
##   R1 the stopping distance from 20 m/s, the brake full on and the wheel straight, in standing
##      rain (the hold at rain: wet 1) longer than dry by a fifth or more; the tyres at grip x
##      wet_grip meanwhile, and the car's wet x open 1
##   R2 the handbrake still swings the tail in the rain (tools/handbrake.gd's sums: the body more
##      than 25 degrees off its path and twice as far as with the wheel alone; on its wheels)
##   R3 dry under a deck: a slab the check lays 6 m over the runway; a car driven under it in
##      the rain has wet x open 0, its tyres their dry grip, and one in the open beside it 1
##   R4 dry in the metro's box: Weather.open_at() 0 a metre over the floor of the first stretch
##      under the land, and 1 on the land straight above it (W10)
##   G1 the guest's own car in the rain: the same wet share on the guest as the host has for it
##   G2 the guest drives the same course dry and in the rain (twice from rest to 15 m/s, a swerve,
##      and the brake full on to a stand): its car is put right by the host (pulls and jumps) no
##      more often in the wet than in the dry, and no further apart on average (allowing a quarter
##      and three more, or under WET_RATE_CEIL; and half again apart: the count from one dry run to the
##      next went 12 to 105)
##      (and the same in its stops alone, where a wet share on one machine only shows most)
## `--weathers-break=host` on the host (which tells the guest) gives the wet's share on the host
## only (Vehicle.wet_on_guest false on the guest): the guest's car brakes and corners as if dry
## while the host's copy slides, so G1 and both G2 must FAIL.

const Weather := preload("res://core/weather.gd")
## G2's counts swing on unchanged code (item 377: over 17 sweep runs the dry course was put right
## 12 to 105 times, 5 runs failed on the course's count
## and 4 on the stops'), so a wet count under these passes
## whatever the dry one did: healthy runs reached 0.107 a step (0.171 in the stops), the break
## 0.276 (0.464). The distance apart, which never went over 0.027 m healthy and 0.045 m (0.079)
## broken, is still held to the dry one's.
const WET_RATE_CEIL := 0.15
const WET_STOP_CEIL := 0.25
const Vehicle := preload("res://core/vehicle.gd")

const ROAD_Z := -400.0                 # the airport's runway (tools/flight.gd)
const RUNWAY_WEST := 1262.0
const STEER := -0.5                    # tools/handbrake.gd's half lock

var main: Node
var brk := ""
var failed := 0
var checks := 0
var _go := false                       # guest: the host says drive
var _rain_set := false                 # guest: the host has set the rain
var _guest_wants := ""                 # host: the guest's last ask
var _guest_said: Array = []            # host: the guest's report


func run(m: Node, brk_arg: String) -> void:
	main = m
	brk = brk_arg
	if brk == "host":
		Vehicle.wet_on_guest = false
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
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


func _rain(on: bool) -> void:
	Rules.set_value(Weather.RULE, 1 if on else 0)
	Rules.set_value(Weather.HOLD, Weather.hold_number("rain") if on else 0)


# --- the host ---

func _host() -> void:
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	var started := Time.get_ticks_msec()
	while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - started < 60000:
		await get_tree().physics_frame
	if multiplayer.get_peers().is_empty():
		_check(false, "G0 no guest came in 60 s")
		_end()
		return
	var guest: int = multiplayer.get_peers()[0]
	_rain(false)
	# R0 and R1: the stop, dry and then in standing rain.
	var dry := await _stop(false, RUNWAY_WEST + 60.0)
	var wet := await _stop(true, RUNWAY_WEST + 200.0)
	print("WEATHERS grip dry stop: %s" % dry)
	print("WEATHERS grip wet stop: %s" % wet)
	_check(not dry.is_empty() and dry["wet_now"] == 0.0 and dry["share"] == 1.0 and dry["slip"] == dry["grip"],
		"R0 the pin: dry (wet now %s), the car's wet share %s, its tyres %s of their file's %s" % [dry.get("wet_now"), dry.get("share"), dry.get("slip"), dry.get("grip")])
	_check(not dry.is_empty() and not wet.is_empty() and dry["v0"] > 19.0 and wet["v0"] > 19.0 and wet["dist"] >= dry["dist"] * 1.2,
		"R1 the stop from 20 m/s in standing rain is %.1f m against %.1f m dry (%.2f times; a fifth longer or more wanted)" % [wet.get("dist", 0.0), dry.get("dist", 0.0), wet.get("dist", 0.0) / maxf(0.01, dry.get("dist", 0.0))])
	_check(not wet.is_empty() and wet["wet_open"] == 1.0 and absf(wet["slip"] - wet["grip"] * wet["wet_grip"]) < 0.001,
		"R1 meanwhile the car's wet x open is %s and its tyres %.3f (grip %.2f x wet_grip %.2f)" % [wet.get("wet_open"), wet.get("slip", 0.0), wet.get("grip", 0.0), wet.get("wet_grip", 0.0)])
	# R2: the handbrake in the rain.
	_rain(true)
	var turn := await _swing(false, RUNWAY_WEST + 340.0)
	var drift := await _swing(true, RUNWAY_WEST + 480.0)
	print("WEATHERS grip wet turn: %s" % turn)
	print("WEATHERS grip wet drift: %s" % drift)
	_check(not turn.is_empty() and not drift.is_empty() and drift["slip"] > 25.0 and drift["slip"] > turn["slip"] * 2.0 and drift["up"] > 0.7 and turn["up"] > 0.7,
		"R2 in the rain the handbrake still swings the tail: %.1f degrees off its path, against %.1f with the wheel alone; on its wheels (up %.2f, %.2f)" % [drift.get("slip", 0.0), turn.get("slip", 0.0), drift.get("up", 0.0), turn.get("up", 0.0)])
	# R3: under a deck.
	var deck := await _under_deck(RUNWAY_WEST + 620.0)
	print("WEATHERS grip under a deck: %s" % deck)
	_check(not deck.is_empty() and deck["under"] == 0.0 and deck["share"] == 1.0 and deck["slip"] == deck["grip"] and deck["beside"] == 1.0,
		"R3 in the rain under a deck the car's wet x open is %s, its share %s, its tyres %s of %s; in the open beside it the sky says %s" % [deck.get("under"), deck.get("share"), deck.get("slip"), deck.get("grip"), deck.get("beside")])
	# R4: the metro's box.
	var box := _metro_box()
	print("WEATHERS grip the metro's box: %s" % box)
	_check(not box.is_empty() and box["in"] == 0.0 and box["above"] == 1.0,
		"R4 Weather.open_at() in the metro's box %s (%s), on the land straight above it %s" % [box.get("in"), box.get("at"), box.get("above")])
	# G1, G2: the guest's drive, dry then wet.
	_rain(false)
	_drive_now.rpc_id(guest, brk)
	var shares: Array = []
	started = Time.get_ticks_msec()
	while _guest_said.is_empty() and Time.get_ticks_msec() - started < 150000:
		if _guest_wants == "rain":
			_guest_wants = ""
			_rain(true)
			await _wait(1.0)
			_rain_now.rpc_id(guest)
		if Weather.wet_now() > 0.0:
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v.get("driver_id") == guest and v.wet_open > 0.0:
					shares.append(v.wet_share())
		await get_tree().physics_frame
	if _guest_said.is_empty():
		_check(false, "G1 the guest never reported (150 s)")
		_end()
		return
	var g: Array = _guest_said
	print("WEATHERS grip the guest said: dry %d steps, put right %d times, jumped %d, %.4f m apart on average; wet %d steps, %d, %d, %.4f m; its car's wet share %.4f" % g.slice(0, 9))
	var host_share: float = shares[shares.size() / 2] if not shares.is_empty() else -1.0
	_check(absf(host_share - float(g[8])) < 0.0001 and float(g[8]) < 1.0,
		"G1 the guest's own car in the rain: its wet share %.4f there and %.4f on the host" % [float(g[8]), host_share])
	print("WEATHERS grip the guest's stops alone: dry %d steps, put right %d times, %.4f m apart on average; wet %d steps, %d, %.4f m" % g.slice(9, 15))
	var dry_rate := float(g[1] + g[2]) / maxf(1.0, float(g[0]))
	var wet_rate := float(g[5] + g[6]) / maxf(1.0, float(g[4]))
	_check(g[0] > 300 and g[4] > 300 and (int(g[5] + g[6]) <= int(g[1] + g[2]) * 1.25 + 3 or wet_rate <= WET_RATE_CEIL) and int(g[6]) <= int(g[2]) and float(g[7]) <= float(g[3]) * 1.5 + 0.01,
		"G2 the guest's own car is put right no more often in the wet (%d pulls and jumps in %d steps, %.4f a step; %.4f m apart on average) than in the dry (%d in %d, %.4f; %.4f m)" % [g[5] + g[6], g[4], wet_rate, g[7], g[1] + g[2], g[0], dry_rate, g[3]])
	var dry_stop := float(g[10]) / maxf(1.0, float(g[9]))
	var wet_stop := float(g[13]) / maxf(1.0, float(g[12]))
	_check(g[9] > 60 and g[12] > 60 and (wet_stop <= dry_stop * 1.5 + 0.02 or wet_stop <= WET_STOP_CEIL) and float(g[14]) <= float(g[11]) * 1.5 + 0.01,
		"G2 and in its stops alone, where the brake meets the wet (%d put right in %d steps, %.3f a step, %.4f m apart, against %d in %d, %.3f, %.4f m dry)" % [g[13], g[12], wet_stop, g[14], g[10], g[9], dry_stop, g[11]])
	_rain(false)
	_end()


## Spawn, get in, and set going at 20 m/s along the runway; then the brake full on to a stand.
func _stop(wet: bool, x: float) -> Dictionary:
	_rain(wet)
	var car: Node3D = await _spawn("base:sedan", Vector3(x, 0.6, ROAD_Z))
	if car == null:
		return {}
	var me: Node3D = main.local_player()
	me.auto_drive = Vector3(0, 0, 0)
	await _wait(0.6)                       # (the car asks how wet it is four times a second)
	var out := {"wet_now": Weather.wet_now(), "share": car.wet_share(), "wet_open": car.wet_open, "wet_grip": car.wet_grip,
		"grip": float(car._rear[0].get_meta("grip", 0.0)), "slip": car._rear[0].wheel_friction_slip}
	car.linear_velocity = car.global_basis.z * Vector3(1, 0, 1) * 20.0
	car.angular_velocity = Vector3.ZERO
	await get_tree().physics_frame
	out["v0"] = (car.linear_velocity * Vector3(1, 0, 1)).length()
	var from: Vector3 = car.global_position
	var t := 0.0
	while t < 10.0 and (car.linear_velocity * Vector3(1, 0, 1)).length() > 0.3:
		me.auto_drive = Vector3(0, _straight(car), 1)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if t > 0.2 and t < 0.25:
			out["slip"] = car._rear[0].wheel_friction_slip
	out["dist"] = snappedf(((car.global_position - from) * Vector3(1, 0, 1)).length(), 0.01)
	out["took"] = snappedf(t, 0.01)
	await _leave(car)
	return out


## tools/handbrake.gd's turn (hand false) and drift (hand true), from 13 m/s.
func _swing(hand: bool, x: float) -> Dictionary:
	var car: Node3D = await _spawn("base:sedan", Vector3(x, 0.6, ROAD_Z))
	if car == null:
		return {}
	var me: Node3D = main.local_player()
	me.auto_drive = Vector3(0, 0, 0)
	await _wait(0.6)
	car.linear_velocity = car.global_basis.z * Vector3(1, 0, 1) * 13.0
	await get_tree().physics_frame
	var out := {"slip": 0.0, "up": 1.0, "share": car.wet_share()}
	var t := 0.0
	while t < 1.5:
		me.auto_drive = Vector3(0.3, STEER, 0)
		me.auto_hand = 1.0 if hand and t < 0.6 else 0.0
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var v: Vector3 = car.linear_velocity * Vector3(1, 0, 1)
		if v.length() > 2.0:
			out["slip"] = maxf(out["slip"], rad_to_deg((car.global_basis.z * Vector3(1, 0, 1)).angle_to(v)))
		out["up"] = minf(out["up"], car.global_basis.y.y)
	out["slip"] = snappedf(out["slip"], 0.1)
	out["up"] = snappedf(out["up"], 0.01)
	await _leave(car)
	return out


## A slab laid 6 m over the runway; a car parked under it, in the rain.
func _under_deck(x: float) -> Dictionary:
	_rain(true)
	var at: Vector3 = main.ground(Vector3(x, 0.6, ROAD_Z))
	var deck := StaticBody3D.new()
	deck.name = "TestDeck"
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(30, 1, 30)
	shape.shape = box
	deck.add_child(shape)
	main.add_child(deck)
	deck.global_position = at + Vector3(0, 6.5, 0)
	var car: Node3D = await _spawn("base:sedan", Vector3(x, 0.6, ROAD_Z))
	if car == null:
		deck.queue_free()
		return {}
	main.local_player().auto_drive = Vector3(0, 0, 1)
	await _wait(0.6)
	var out := {"under": car.wet_open, "share": car.wet_share(), "grip": float(car._rear[0].get_meta("grip", 0.0)),
		"slip": car._rear[0].wheel_friction_slip, "beside": Weather.open_at(at + Vector3(0, 0.5, 25.0))}
	await _leave(car)
	deck.queue_free()
	return out


## The middle of the first stretch of the metro's box (core/lines.gd's _under), a metre over its
## floor, and 2 m over its roof. The tests' town (base:city) has no line, so when the city has none
## the lines of base:region are read into a core/lines.gd of the check's own and lent to the city
## for the two questions (city.under_at asks it), and taken back after.
func _metro_box() -> Dictionary:
	var city = main.city
	if city == null or city.ways == null:
		return {}
	var kept = city.ways.lines
	var lines = kept
	var whose := "the map's own"
	if lines == null or (lines.get("_under") as Array).is_empty():
		var region: Dictionary = Mods.maps.get("base:region", {})
		lines = load("res://core/lines.gd").new()
		lines.setup(region.get("lines", []), Mods.data_by_id("lines"))
		whose = "base:region's, lent"
	if (lines._under as Array).is_empty():
		return {}
	# The lent lines are base:region's laid over the test town, so a stretch's middle may lie under one
	# of the town's buildings or the land: then "on the land straight above it" is not open and the
	# check says nothing. Take the first place along the stretches whose 40 m above the roof holds no
	# solid by a plain ray (not Weather.open_at, which is what is under test); the first stretch's
	# middle is tried first.
	var u: Array = lines._under[0]
	var mid: Vector3 = (u[1] + u[2]) * 0.5
	var space: PhysicsDirectSpaceState3D = main.get_viewport().find_world_3d().direct_space_state
	var found := false
	for cand: Array in lines._under:
		for t in [0.5, 0.25, 0.75, 0.1, 0.9, 0.0, 1.0]:
			var m: Vector3 = (cand[1] as Vector3).lerp(cand[2], t)
			var roof := Vector3(m.x, m.y + float(cand[4]) + 2.0, m.z)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(roof + Vector3.UP * 0.3, roof + Vector3.UP * 40.0))
			if hit.is_empty() or hit["collider"] is RigidBody3D or hit["collider"] is CharacterBody3D:
				u = cand
				mid = m
				found = true
				break
		if found:
			break
	var p := Vector3(mid.x, mid.y + 1.0, mid.z)
	var top := Vector3(p.x, mid.y + float(u[4]) + 2.0, p.z)
	city.ways.lines = lines
	var out := {"lines": whose, "line": u[0], "at": p.snapped(Vector3.ONE * 0.1), "in": Weather.open_at(p), "above": Weather.open_at(top), "top": snappedf(top.y, 0.1)}
	city.ways.lines = kept
	return out


func _end() -> void:
	print("WEATHERS: %s (%d verdicts%s)" % ["PASS" if failed == 0 else "FAIL", checks, "" if failed == 0 else ", %d failed" % failed])
	for peer in multiplayer.get_peers():
		_quit.rpc_id(peer)
	await _wait(0.5)
	main.quit_quietly()


@rpc("authority", "reliable")
func _quit() -> void:
	main.quit_quietly()


@rpc("any_peer", "reliable")
func _guest_asks(what: String) -> void:
	_guest_wants = what


@rpc("any_peer", "reliable")
func _guest_report(nums: Array) -> void:
	_guest_said = nums


# --- the guest ---

@rpc("authority", "reliable")
func _drive_now(host_brk: String) -> void:
	if host_brk == "host":                 # (the break is the host's switch; the sweep gives it to the host alone)
		Vehicle.wet_on_guest = false
	_go = true


@rpc("authority", "reliable")
func _rain_now() -> void:
	_rain_set = true


func _guest() -> void:
	while not _go:
		await get_tree().physics_frame
	var dry := await _course(RUNWAY_WEST + 100.0)
	_guest_asks.rpc_id(1, "rain")
	while not _rain_set:
		await get_tree().physics_frame
	var wet := await _course(RUNWAY_WEST + 450.0)
	if dry.is_empty() or wet.is_empty():
		_guest_report.rpc_id(1, [0, 0, 0, 0.0, 0, 0, 0, 0.0, -1.0, 0, 0, 0.0, 0, 0, 0.0])
		return
	_guest_report.rpc_id(1, [dry["steps"], dry["pulls"], dry["snaps"], dry["apart"], wet["steps"], wet["pulls"], wet["snaps"], wet["apart"], wet["share"],
		dry["brake_steps"], dry["brake_pulls"], dry["brake_apart"], wet["brake_steps"], wet["brake_pulls"], wet["brake_apart"]])


## Twice from rest to 15 m/s and the brake full on to a stand, a swerve between; how often the
## host put this machine's car right meanwhile.
func _course(x: float) -> Dictionary:
	var car: Node3D = await _spawn("base:sedan", Vector3(x, 0.6, ROAD_Z + 12.0))
	if car == null:
		return {}
	var me: Node3D = main.local_player()
	me.auto_drive = Vector3(0, 0, 1)
	await _wait(1.0)
	var st0: Dictionary = car.predict_stats.duplicate()
	var share := 1.0
	var braking := {"steps": 0, "pulls": 0, "snaps": 0, "matched": 0, "sum": 0.0}     # the stops alone, where a wet share on one machine only shows
	for go in 2:
		var t := 0.0
		while (car.linear_velocity * Vector3(1, 0, 1)).length() < 15.0 and t < 8.0:
			me.auto_drive = Vector3(1, _straight(car, ROAD_Z + 12.0), 0)
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
		share = minf(share, car.wet_share())
		t = 0.0
		while t < 0.8:
			me.auto_drive = Vector3(0.4, 0.35 if t < 0.4 else -0.35, 0)
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
		t = 0.0
		var b0: Dictionary = car.predict_stats.duplicate()
		while (car.linear_velocity * Vector3(1, 0, 1)).length() > 0.3 and t < 6.0:
			me.auto_drive = Vector3(0, _straight(car, ROAD_Z + 12.0), 1)
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
		for key in ["steps", "pulls", "snaps", "matched", "sum"]:
			braking[key] += car.predict_stats[key] - b0[key]
	me.auto_drive = Vector3(0, 0, 1)
	await _wait(1.0)
	var st: Dictionary = car.predict_stats
	var matched: int = st["matched"] - st0["matched"]
	var out := {"steps": st["steps"] - st0["steps"], "pulls": st["pulls"] - st0["pulls"], "snaps": st["snaps"] - st0["snaps"],
		"apart": (st["sum"] - st0["sum"]) / maxf(1.0, matched), "share": share, "predicting": car.predicting,
		"brake_steps": braking["steps"], "brake_pulls": braking["pulls"] + braking["snaps"], "brake_apart": braking["sum"] / maxf(1.0, braking["matched"])}
	print("WEATHERS grip guest course at x %.0f: %s" % [x, out])
	await _leave(car)
	return out


# --- both ---

func _spawn(id: String, at: Vector3) -> Node3D:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(at.x - 4.0, 1.0, at.z - 12.0))
	await _wait(2.5)                       # (the airport is built round the player)
	var where: Vector3 = main.ground(at)
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	var car: Node3D = null
	for attempt in 30:
		await _wait(0.1)
		car = main.find_entity(id, where, 3.0)
		if car != null:
			break
	if car == null:
		print("WEATHERS grip: %s could not be spawned at %s" % [id, where])
		return null
	await _wait(0.5)
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	for attempt in 40:
		await _wait(0.05)
		if me.vehicle == car:
			break
	if me.vehicle != car:
		print("WEATHERS grip: could not get into %s" % id)
	return car


func _leave(car: Node3D) -> void:
	var me: Node3D = main.local_player()
	me.auto_drive = null
	me.auto_hand = 0.0
	me._use()
	await _wait(0.6)
	main.rpc_id(1, "request_remove", str(car.name))
	await _wait(0.4)


func _straight(car: Node3D, z := ROAD_Z) -> float:
	return clampf((car.global_position.z - z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4)
