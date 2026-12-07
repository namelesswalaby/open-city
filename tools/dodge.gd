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
## Ends with DODGE: PASS or FAIL.

const AT := Vector3(0, 0, 0)
const FLOOR := 300.0
const KIND := "base:pedestrian"
const EXPECTED := 14

var main: Node
var me: Node3D
var failed := 0
var said := 0
var _stage_x := 0.0


func run(m: Node) -> void:
	main = m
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
	plane.warn_walkers(Vector3(0, 0, -30))
	await get_tree().physics_frame
	_say(wing.dodges > 0 and past.dodges == 0, "a plane coming in at head height: under the wing moved (%d), past the tip did not (%d)" % [wing.dodges, past.dodges])
	await _wait(1.6)
	var calm := await _someone(Vector3(-60, 0, -100))
	plane.global_position = _on(Vector3(-60, 0, -80), 30.0)
	await get_tree().physics_frame
	plane.warn_walkers(Vector3(0, 0, -30))
	await get_tree().physics_frame
	_say(calm.dodges == 0, "the same plane 30 m up frightened nobody on its line (%d)" % calm.dodges)
	_say(plane.sent_aside == 1, "the plane sent one aside in all (%d)" % plane.sent_aside)

	# --- a boat at a pier's edge ---
	var boat: Node3D = await _vehicle("base:motorboat", Vector3(30, 0.4, -60))
	var on_pier := await _someone(Vector3(30.5, 0, -68))
	boat.warn_walkers(Vector3(0, 0, -8))
	await get_tree().physics_frame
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


func _vehicle(id: String, spot: Vector3) -> Node3D:
	var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), _on(Vector3(spot.x, 0, spot.z), spot.y)), "transient": true})
	await _wait(0.3)
	v.freeze = true
	return v


func _someone(spot: Vector3) -> Node3D:
	var at := _on(spot, 0.95)
	var who: Node3D = main.spawn_entity({"id": KIND, "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "fighter": false, "nerve": 0.5})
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
