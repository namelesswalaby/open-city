extends Node
## Development tool: what a player can do on foot, tried on a course built for it.
##     -- --host --onfoot        (needs no window)
## The course is a floor high in the air with walls of known heights on it, so nothing
## in the city gets in the way. The host's own player is put in front of each one.
## Climbing: a step is walked, a low wall vaulted, a ledge climbed, a higher wall caught
## from a jump, one higher still not; no room on top, no climb; the rule switches it off.
## Prints one ONFOOT line per check and ends with ONFOOT: PASS or FAIL.

const Movement := preload("res://core/movement.gd")

const FLOOR := 60.0            # how high the course floor is
const AT := Vector3(300.0, 0.0, 300.0)

var main: Node
var me: Node3D
var failed := 0
var _stances: Array = []
var _climbed: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Hooks.on("player_stance", func(info): _stances.append(info))
	Hooks.on("player_climbed", func(info): _climbed.append(info))
	var c: Dictionary = Movement.conf()["climb"]
	_box(Vector3(0, -0.5, 0), Vector3(80, 1, 80))          # the floor: its top is at FLOOR
	# Each lane runs north (-Z) from its start to a wall whose near face is at z = -2.
	var lanes := {
		"step": [0.0, 0.4, 3.0], "low wall": [6.0, 1.0, 0.3], "ledge": [12.0, 2.0, 3.0], "high wall": [18.0, 3.0, 3.0],
		"too high": [24.0, 4.2, 3.0], "no room": [30.0, 2.0, 3.0], "rule": [-6.0, 1.0, 0.3]}
	for lane in lanes:
		var l: Array = lanes[lane]
		_box(Vector3(l[0], l[1] * 0.5, -2.0 - l[2] * 0.5), Vector3(3.0, l[1], l[2]))
	_box(Vector3(30.0, 2.0 + 0.9 + 0.1, -3.5), Vector3(3.0, 0.2, 3.0))      # a roof 0.9 m above the "no room" ledge
	await _wait(0.3)

	# 1. A step is not a climb.
	await _stand("step", lanes)
	var step: Dictionary = me.find_ledge()
	_say(step.is_empty() and not me.try_climb(), "a step %.2f m high is not climbed (least %.2f): found %s" % [0.4, c["least"], step])

	# 2. A low wall is vaulted: over it and down the far side, quickly.
	await _stand("low wall", lanes)
	var low: Dictionary = me.find_ledge()
	var began := Time.get_ticks_msec()
	var went: bool = me.try_climb()
	var again: bool = me.try_climb()               # not twice at once
	await get_tree().physics_frame
	await get_tree().physics_frame
	var stance_then: String = me.stance
	var pose_then: String = me.figure.pose if me.figure else "?"
	await _until(func(): return me.stance == "", 2.0)
	var took := (Time.get_ticks_msec() - began) / 1000.0
	await _wait(0.8)
	_say(went and not again and not low.is_empty() and low["vault"] and low["thin"] and absf(float(low["height"]) - 1.0) < 0.06 and stance_then == "vault" and pose_then == "vault"
			and _z() < -2.3 - 0.35 and absf(me.global_position.y - FLOOR) < 0.1 and me.is_on_floor() and absf(took - float(c["vault_time"])) < 0.12 and me.climbs == 1,
		"a wall %.2f m high and 0.3 thick is vaulted: found %.2f m, a vault %s, stance '%s', pose '%s', over in %.2f s, now %.2f m past its near face on the ground (%.2f above the floor), a second try while at it refused %s" % [
			1.0, low.get("height", -1.0), low.get("vault", "?"), stance_then, pose_then, took, -2.0 - _z(), me.global_position.y - FLOOR, not again])

	# 3. A ledge is climbed: up, and standing on top.
	await _stand("ledge", lanes)
	var ledge: Dictionary = me.find_ledge()
	began = Time.get_ticks_msec()
	went = me.try_climb()
	await get_tree().physics_frame
	await get_tree().physics_frame
	stance_then = me.stance
	pose_then = me.figure.pose if me.figure else "?"
	var highest := 0.0
	var through := 0.0             # how far into the wall the body was while still below its top
	while me.stance != "" and Time.get_ticks_msec() - began < 4000:
		await get_tree().physics_frame
		highest = maxf(highest, me.global_position.y - FLOOR)
		if me.global_position.y - FLOOR < 2.0 - 0.25:
			through = maxf(through, -2.0 + 0.35 - _z())
	took = (Time.get_ticks_msec() - began) / 1000.0
	await _wait(0.5)
	var due := float(c["climb_time"]) + float(c["climb_time_per_m"]) * 2.0
	_say(went and not ledge.is_empty() and not ledge["vault"] and not ledge["thin"] and absf(float(ledge["height"]) - 2.0) < 0.06 and stance_then == "climb" and pose_then == "climb"
			and absf(me.global_position.y - FLOOR - 2.0) < 0.1 and me.is_on_floor() and _z() < -2.3 and absf(took - due) < 0.15 and through < 0.2 and me.figure.pose == "",
		"a ledge %.2f m high is climbed: found %.2f m, stance '%s', pose '%s', up in %.2f s (%.2f due), standing %.2f m above the floor, %.2f m in from the edge, pose after '%s'; while below the top the body was at most %.2f m into the wall" % [
			2.0, ledge.get("height", -1.0), stance_then, pose_then, took, due, me.global_position.y - FLOOR, -2.0 - _z(), me.figure.pose, through])

	# 4. A higher wall: out of reach from the ground, caught from a jump.
	await _stand("high wall", lanes)
	var from_ground: Dictionary = me.find_ledge()
	var caught := await _jump_and_hold()
	await _until(func(): return me.stance == "", 4.0)
	await _wait(0.5)
	_say(from_ground.is_empty() and caught["caught"] and absf(me.global_position.y - FLOOR - 3.0) < 0.1 and me.is_on_floor(),
		"a wall %.2f m high is out of reach from the ground (most %.2f; found %s) and caught from a jump: caught %s with the feet %.2f m up, the top %.2f m above them (most in the air %.2f), now standing %.2f m above the floor" % [
			3.0, c["most"], from_ground, caught["caught"], caught["feet"], caught["height"], c["most_in_air"], me.global_position.y - FLOOR])

	# 5. One higher still is not caught.
	await _stand("too high", lanes)
	var missed := await _jump_and_hold()
	await _wait(0.6)
	_say(not missed["caught"] and absf(me.global_position.y - FLOOR) < 0.1 and missed["top"] > 1.1,
		"a wall %.2f m high is not caught from a jump (the jump reached %.2f m; %.2f would be needed), and the player lands where they stood" % [4.2, missed["top"], 4.2 - float(c["most_in_air"])])

	# 6. No room on top: no climb.
	await _stand("no room", lanes)
	var cramped: Dictionary = me.find_ledge()
	_say(cramped.is_empty() and not me.try_climb(), "a ledge with a roof 0.9 m above it is not climbed: found %s" % [cramped])

	# 7. The rule.
	await _stand("rule", lanes)
	Rules.set_value("base:climbing", 0)
	await _wait(0.1)
	var off: Dictionary = me.find_ledge()
	var off_try: bool = me.try_climb()
	Rules.set_value("base:climbing", 1)
	await _wait(0.1)
	var on_again: Dictionary = me.find_ledge()
	_say(off.is_empty() and not off_try and not on_again.is_empty(), "with the rule Climbing off nothing is climbed (%s), and with it on again it is (%s)" % [off.is_empty() and not off_try, not on_again.is_empty()])

	# What was said about it all.
	var names: Array = _stances.filter(func(s): return s["id"] == me.peer_id).map(func(s): return s["stance"])
	_say(names == ["vault", "", "climb", "", "climb", ""] and _climbed.size() == 3 and _climbed[0]["vault"] and not _climbed[1]["vault"] and me.climbs == 3,
		"every climb was announced: stances %s, %d finished (%s)" % [names, _climbed.size(), _climbed.map(func(k): return "%s %.2f m" % ["vault" if k["vault"] else "climb", k["height"]])])

	print("ONFOOT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


## Put the player 0.6 m short of a lane's wall, facing it, and let them settle.
func _stand(lane: String, lanes: Dictionary) -> void:
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0                       # facing -Z, at the wall
	me.global_position = AT + Vector3(float(lanes[lane][0]), FLOOR + 0.05, -2.0 + 0.6)
	for i in 12:
		await get_tree().physics_frame


## Jump, and hold the jump key all the way (which is what catches a ledge): what happened.
func _jump_and_hold() -> Dictionary:
	var out := {"caught": false, "feet": 0.0, "height": 0.0, "top": 0.0}
	me.velocity.y = float(Movement.conf()["jump"])
	for i in 90:
		await get_tree().physics_frame
		var up: float = me.global_position.y - FLOOR
		out["top"] = maxf(out["top"], up)
		if i > 1 and me.is_on_floor():
			break
		if not me.is_on_floor() and me.velocity.y > -float(Movement.conf()["climb"]["catch_falling"]):
			var ledge: Dictionary = me.find_ledge()
			if me.try_climb():
				out["caught"] = true
				out["feet"] = up
				out["height"] = ledge.get("height", 0.0)
				break
	return out


## How far north or south of the course's own middle the player is (the walls' near faces are at -2).
func _z() -> float:
	return me.global_position.z - AT.z


func _box(center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mesh.mesh = bm
	body.add_child(mesh)
	main.add_child(body)
	body.global_position = AT + Vector3(center.x, FLOOR + center.y, center.z)


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("ONFOOT ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
