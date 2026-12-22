extends Node
## Development tool: people on foot and the vehicles coming at them (P54; core/vehicle.gd
## warn_walkers, core/npc.gd dodge, mods/base/rules/dodging.json).
##     -- --host --dodge
## On a floor of its own high over the map:
## A CAR rolls at 12 m/s at three people: one dead on its line, one at its corner, one well
## clear. The first two get off its line sideways and are not run down; the third does not
## stir, nor does somebody behind it. With the rule off the one on its line stands there and
## is run down (so the checks above can fail).
## A PLANE at head height, coming in at 30 m/s: someone under the wing gets out of the way,
## someone past the wingtip does not; the same plane well over the roofs frightens nobody.
## A BOAT coming at a pier's edge at 8 m/s: the one standing in its way moves.
## A HELICOPTER hovering low with somebody at the controls: whoever is under the rotor backs
## away, nobody further off; the same one high up, or with nobody at the controls, sends
## nobody.
## AT 45 MPH (item 655: walaby, "theyre almost impossible to hit with a car lol"): cars at 20 m/s,
## each at one person on its line. Those facing away are hit (they notice too late); of those
## facing it, most get out of the way; one facing away with the horn going hears it and does too.
## A trial counts only if its car's nose went over the walker's first line at 15 m/s or more, and
## one who got away must have stood 0.4 m clear of its flank as it went by (Codex 849: a car that
## never came was counted as a dodge). Faults: --dodge-break=still (the 45 mph cars never move),
## --dodge-break=see360 (everyone sees all round, the fault item 655 mended); each FAILs.
## Ends with DODGE: PASS or FAIL.

const AT := Vector3(0, 0, 0)
const FLOOR := 300.0
const KIND := "base:pedestrian"
const EXPECTED := 18
const CROSS_SPEED := 15.0         # m/s: a car slower than this past the walker's first line is no trial
const CLEAR := 0.4                # metres past the car's half width that one who got away stood as it went by

var main: Node
var me: Node3D
var failed := 0
var said := 0
var _stage_x := 0.0
var _break := ""                  # --dodge-break=still: the 45 mph cars never move (their trials must not pass);
                                  # --dodge-break=see360: everyone sees all round (the old fault, item 655)


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--dodge-break="):
			_break = a.get_slice("=", 1)
	if _break == "see360":
		Mods.rules["base:dodging"]["see_arc"] = 360.0
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(260, 1, 260)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = AT + Vector3(0, FLOOR - 0.5, 0)
	await _wait(0.3)
	me.velocity = Vector3.ZERO
	me.global_position = _on(Vector3(100, 0, 100), 0.05)
	await _wait(0.5)
	for n in get_tree().get_nodes_in_group("npcs"):
		if n.global_position.y < FLOOR - 50.0:
			n.queue_free()

	# --- a car ---
	var car_run: Dictionary = await _car(Vector3(-60, 0, 0), true)
	_say(car_run["in"].dodges > 0 and car_run["in_hit"] == 0.0 and car_run["in_side"] > 1.5,
		"the one on the car's line got off it sideways (%d dodges, %.1f m off the line at most, run down at %.1f m/s)" % [car_run["in"].dodges, car_run["in_side"], car_run["in_hit"]])
	_say(car_run["edge"].dodges > 0 and car_run["edge_hit"] == 0.0,
		"the one at its corner got out of the way (%d dodges, run down at %.1f m/s)" % [car_run["edge"].dodges, car_run["edge_hit"]])
	_say(car_run["clear"].dodges == 0 and car_run["behind"].dodges == 0,
		"nobody well clear of it or behind it stirred (%d, %d)" % [car_run["clear"].dodges, car_run["behind"].dodges])
	_say(car_run["car"].sent_aside >= 2, "the car counts the people it sent aside (%d)" % car_run["car"].sent_aside)
	Rules.set_value("base:dodging", false)
	var off_run: Dictionary = await _car(Vector3(60, 0, 0), false)
	Rules.set_value("base:dodging", true)
	_say(off_run["in"].dodges == 0 and off_run["in_hit"] > 0.0,
		"with the rule off the one on its line stood there and was run down (%d dodges, hit at %.1f m/s)" % [off_run["in"].dodges, off_run["in_hit"]])

	# --- a plane at head height, then high ---
	var plane: Node3D = await _vehicle("base:plane", Vector3(-60, 2.6, -80))
	var wing := await _someone(Vector3(-56, 0, -96))       # 4 m off its line, 16 m ahead: under the wing
	var past := await _someone(Vector3(-51, 0, -96))       # 9 m off: past the wingtip (5.2 + 1.2)
	await _warn(plane, Vector3(0, 0, -30))
	_say(wing.dodges > 0 and past.dodges == 0, "a plane coming in at head height: under the wing moved (%d), past the tip did not (%d)" % [wing.dodges, past.dodges])
	await _wait(1.6)
	var calm := await _someone(Vector3(-60, 0, -100))
	plane.global_position = _on(Vector3(-60, 0, -80), 30.0)
	await get_tree().physics_frame
	await _warn(plane, Vector3(0, 0, -30))
	_say(calm.dodges == 0, "the same plane 30 m up frightened nobody on its line (%d)" % calm.dodges)
	_say(plane.sent_aside == 1, "the plane sent one aside in all (%d)" % plane.sent_aside)

	# --- a boat at a pier's edge ---
	var boat: Node3D = await _vehicle("base:motorboat", Vector3(30, 0.4, -60))
	var on_pier := await _someone(Vector3(30.5, 0, -68))
	await _warn(boat, Vector3(0, 0, -8))
	_say(on_pier.dodges > 0 and boat.sent_aside == 1, "a boat coming at the pier's edge: the one in its way moved (%d, the boat says %d)" % [on_pier.dodges, boat.sent_aside])

	# --- a helicopter ---
	var heli: Node3D = await _vehicle("base:helicopter", Vector3(60, 4.0, -60))
	heli.autopilot = true                                  # (somebody at the controls: the game)
	var under := await _someone(Vector3(63, 0, -60))
	var away := await _someone(Vector3(78, 0, -60))
	await _wait(0.4)                                       # (its own step looks every tenth of a second)
	_say(under.dodges > 0 and away.dodges == 0 and heli.washed >= 1, "a helicopter hovering low: under the rotor backed off (%d), 18 m off did not (%d); washed %d" % [under.dodges, away.dodges, heli.washed])
	var pull := _flat(under.global_position - heli.global_position)
	await _wait(1.0)
	_say(_flat(under.global_position - heli.global_position) > pull + 1.5, "and moved away from under it (%.1f m to %.1f m)" % [pull, _flat(under.global_position - heli.global_position)])
	heli.global_position = _on(Vector3(60, 0, -60), 25.0)
	var high_under := await _someone(Vector3(58, 0, -58))
	await _wait(0.4)
	_say(high_under.dodges == 0, "the same helicopter 25 m up sent nobody (%d)" % high_under.dodges)
	heli.autopilot = false
	heli.global_position = _on(Vector3(60, 0, -60), 4.0)
	await _wait(0.4)
	_say(high_under.dodges == 0, "nor with nobody at the controls, low (%d)" % high_under.dodges)
	heli.queue_free()

	# --- at 45 mph, by which way they face ---
	me.velocity = Vector3.ZERO
	me.global_position = _on(Vector3(0, 0, 125), 0.05)        # (behind the cars, between two lanes: a vehicle far from everyone is put away)
	await _wait(0.5)
	var rush: Dictionary = await _rush(["away", "away", "away", "face", "face", "face", "face", "face", "face", "horn"])
	# (Codex 849: a car that never came is no dodge. A trial counts only if its car crossed the
	# walker's first line at CROSS_SPEED or more; one who got away was clear of its side as it passed.)
	var came := 0
	for v in rush["speeds"]:
		came += 1 if v >= CROSS_SPEED else 0
	_say(came == 10, "every car crossed its walker's first line at speed (%d of 10; at %s m/s)" % [came, str(rush["speeds"])])
	var away_hit := 0
	var face_clear := 0
	for r in rush["away"]:
		away_hit += 1 if r["speed"] >= CROSS_SPEED and r["hit"] > 0.0 else 0
	for r in rush["face"]:
		face_clear += 1 if _got_away(r) else 0
	_say(rush["away"].size() == 3 and away_hit == 3, "at 20 m/s the ones facing away were hit (%d of 3; %s)" % [away_hit, str(rush["away"])])
	_say(rush["face"].size() == 6 and face_clear >= 4, "of those facing it, most got clear of its side (%d of 6; %s)" % [face_clear, str(rush["face"])])
	_say(rush["horn"].size() == 1 and _got_away(rush["horn"][0]), "one facing away with the horn going heard it and got clear of its side (%s)" % str(rush["horn"]))

	_say(said == EXPECTED - 1, "every part ran (%d of %d lines)" % [said + 1, EXPECTED])
	print("DODGE: %s (%d)" % ["PASS" if failed == 0 else "FAIL", failed])
	get_tree().quit()


## A car rolling at 12 m/s down -z from `start`, with three people ahead of it and one
## behind. Returns them, how far the one on its line got off it, and how hard each was hit.
func _car(start: Vector3, keep_going: bool) -> Dictionary:
	var car: Node3D = await _vehicle("base:sedan", start + Vector3(0, 0.6, 0))
	car.freeze = false
	var who := {
		"in": await _someone(start + Vector3(0, 0, -20)),
		"edge": await _someone(start + Vector3(1.8, 0, -24)),
		"clear": await _someone(start + Vector3(7.0, 0, -20)),
		"behind": await _someone(start + Vector3(0, 0, 8)),
	}
	for k in ["in", "edge"]:
		who[k].last_run_down = 0.0
	var most := 0.0
	var t := 0.0
	while t < 3.0:
		if car.global_position.z > start.z - 35.0:
			car.linear_velocity = Vector3(0, car.linear_velocity.y, -12.0)
		most = maxf(most, absf(who["in"].global_position.x - start.x))
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	who["car"] = car
	who["in_side"] = most
	who["in_hit"] = who["in"].last_run_down
	who["edge_hit"] = who["edge"].last_run_down
	return who


## Cars at 20 m/s (45 mph), side by side 24 m apart, each down -z at one person 40 m ahead on
## its line: "away" faces away from it, "face" faces it, "horn" faces away with its horn going.
## Returns, for each kind, one row a trial: "speed", how fast its car's nose went over the
## walker's first line (from where it was frame to frame, not what it was told; 0 if it never got
## there), "side", the least room between the walker and the car's flank while the car went by
## them (metres past its half width; negative: in its way; -99 if it never went by), and "hit",
## how hard they were run down (0 for not). "speeds" lists every car's, in order.
func _rush(kinds: Array) -> Dictionary:
	seed(655)
	var cars: Array = []
	var who: Array = []
	var line := AT.z + 70.0
	for i in kinds.size():
		var x := -108.0 + 24.0 * i
		var car: Node3D = await _vehicle("base:sedan", Vector3(x, 0.6, 110))
		car.freeze = _break == "still"
		var turned := Basis(Vector3.UP, PI) if kinds[i] != "face" else Basis()
		var p := await _someone(Vector3(x, 0, 70), turned)
		p.last_run_down = 0.0
		cars.append(car)
		who.append(p)
	var speed: Array = []
	var side: Array = []
	var was: Array = []
	for i in cars.size():
		speed.append(0.0)
		side.append(-99.0)
		was.append(cars[i].global_position)
	var t := 0.0
	while t < 3.0:
		for i in cars.size():
			var car: Node3D = cars[i]
			if not is_instance_valid(car):
				continue
			if car.global_position.z > 30.0:
				car.linear_velocity = Vector3(0, car.linear_velocity.y, -20.0)
			if kinds[i] == "horn":
				car.horn = true
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		for i in cars.size():
			var car: Node3D = cars[i]
			if not is_instance_valid(car):
				continue
			var now: Vector3 = car.global_position
			var half_len: float = car.body_size.z * 0.5
			if speed[i] == 0.0 and now.z - half_len < line and was[i].z - half_len >= line:
				speed[i] = (was[i].z - now.z) / dt
			var p: Node3D = who[i]
			var pz: float = p.global_position.z
			if speed[i] > 0.0 and now.z - half_len < pz + 0.4 and now.z + half_len > pz - 0.4:
				var gap: float = absf(p.global_position.x - now.x) - car.body_size.x * 0.5
				side[i] = gap if side[i] == -99.0 else minf(side[i], gap)
			was[i] = now
	var out := {"away": [], "face": [], "horn": [], "speeds": []}
	for i in kinds.size():
		var row := {"speed": snappedf(speed[i], 0.1), "side": snappedf(side[i], 0.01), "hit": snappedf(who[i].last_run_down, 0.1)}
		out[kinds[i]].append(row)
		out["speeds"].append(row["speed"])
		if is_instance_valid(cars[i]):
			cars[i].queue_free()
	return out


## Got away: its car came over their first line at speed, went by them, did not hit them, and
## they were clear of its flank as it did.
func _got_away(r: Dictionary) -> bool:
	return r["speed"] >= CROSS_SPEED and r["hit"] == 0.0 and r["side"] >= CLEAR


## Warn whoever is in its way as its own step does, ten times a second for most of a second.
func _warn(v: Node3D, vel: Vector3) -> void:
	for i in 8:
		v.warn_walkers(vel)
		await _wait(0.1)


func _vehicle(id: String, spot: Vector3) -> Node3D:
	var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), _on(Vector3(spot.x, 0, spot.z), spot.y)), "transient": true})
	await _wait(0.3)
	v.freeze = true
	return v


func _someone(spot: Vector3, facing := Basis()) -> Node3D:
	var at := _on(spot, 0.95)
	var who: Node3D = main.spawn_entity({"id": KIND, "xform": Transform3D(facing, at), "path": [at], "transient": true, "fighter": false, "nerve": 0.5})
	await _wait(0.3)
	who.health = 1000.0
	return who


func _flat(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(AT.x + v.x, AT.y + FLOOR + up, AT.z + v.z)


func _say(ok: bool, what: String) -> void:
	said += 1
	print("DODGE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
