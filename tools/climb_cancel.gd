extends Node
## Check: a climb or a vault is off the moment the climber is knocked down, staggered, downed, killed,
## moved or seated, and the body falls from somewhere free: never inside the wall, never on the ledge
## (core/player.gd _cancel_climb).
##     -- --host --climbcancel [--port=N]
## The host's run ends with a swimmer: unhurt they climb out of a held sheet of water; down, the jump
## key does not climb, heaves at the water and asks to come round; come round, they climb out.
##     -- --host --climbcancel=guest   with   -- --join=127.0.0.1 --climbcancel=guest   beside it
## The course is a floor high in the air with a wall per case, built by each machine for itself. With a
## guest, the guest climbs (its own machine carries its climb) and the host does the harm; each judges
## what it sees. Ends with CLIMBCANCEL: PASS or FAIL (CLIMBCANCEL_GUEST: on =guest; the guest's own
## line is CLIMBCANCEL guest:). Made faults --climbcancel-break=keep (nothing cancels, as before) and
## --climbcancel-break=stay (cancelled where the body is, not brought back out): FAIL.

const BodyHealth := preload("res://core/body_health.gd")
const HeldWater := preload("res://core/held_water.gd")

const FLOOR := 60.0
const AT := Vector3(300.0, 0.0, 300.0)
const FACE := -2.0               # every wall's near face, from the course's middle
const START := -1.4              # where a climber stands
const POOL_X := 76.0             # the water case: its own wall, clear of the others
const POOL_TOP := 2.0            # the water's surface, over the course's floor
const BANK := 2.6                # the wall's top, over the floor: within reach of a swimmer

## name: [x, height of the wall, its depth, what is done to the climber, how far through the climb (0..1)]
const LANES := {
	"knocked early": [0.0, 2.0, 3.0, "knock", 0.3], "knocked late": [8.0, 2.0, 3.0, "knock", 0.75],
	"vault": [16.0, 1.0, 0.3, "knock", 0.5], "staggered": [24.0, 2.0, 3.0, "shove", 0.75],
	"downed": [32.0, 2.0, 3.0, "downed", 0.75], "killed": [40.0, 2.0, 3.0, "death", 0.75],
	"moved": [48.0, 2.0, 3.0, "teleport", 0.6], "seated": [56.0, 2.0, 3.0, "car", 0.3],
	"way back blocked": [64.0, 2.0, 3.0, "blocked", 0.75]}
const GUEST_CASES := ["knocked late", "vault", "staggered", "downed", "killed"]

var main: Node
var me: Node3D
var failed := 0
var tag := "CLIMBCANCEL"


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		tag = "CLIMBCANCEL_GUEST"
		if not multiplayer.is_server():
			tag = "CLIMBCANCEL guest"
			await _guest()
			return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_course()
	await _wait(0.3)
	if mode == "guest":
		await _with_guest()
	else:
		for lane in LANES:
			await _case(lane)
		await _water_case()
	_end()


func _end() -> void:
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly(0 if failed == 0 else 1)


## One case on the host's own body.
func _case(lane: String) -> void:
	var l: Array = LANES[lane]
	var what: String = l[3]
	var car: Node3D = null
	if what == "car":
		car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), _on(float(l[0]) + 3.0, 0.8, 0.0)), "transient": true})
		await _wait(1.2)
	await _stand(lane)
	var climbs: int = me.climbs
	var went: bool = me.try_climb()
	while not me._climb.is_empty() and float(me._climb["t"]) / float(me._climb["time"]) < float(l[4]):
		await get_tree().physics_frame
	var mid: bool = went and not me._climb.is_empty()
	var at_up: float = me.global_position.y - FLOOR
	var block: Node = null
	match what:
		"knock":
			me.knock_down.rpc_id(1, Vector3(0, 1.0, 0))
		"shove":
			me.shove.rpc_id(1, Vector3(0, 1.0, 1.0))
		"downed":
			_down(1)
		"death":
			main.combat.damage(me, 100000.0)
		"teleport":
			me.teleport.rpc_id(1, _on(float(l[0]), 0.05, 6.0))
		"car":
			me.pending_vehicle = car
			car.request_enter()
		"blocked":          # something has come into the space over where the climb began
			block = _box(Vector3(l[0], 2.4, START), Vector3(1.0, 0.4, 0.5))
			for i in 2:        # (a body just added is not in the physics space until the next step)
				await get_tree().physics_frame
			me.knock_down.rpc_id(1, Vector3.ZERO)
	for i in 2:
		await get_tree().physics_frame
	var seen := {"over": false, "inside": 0.0}
	match what:
		"death":
			await _watch(me, lane, 1.5, seen)
		"car":
			await _wait(0.8)
			var seated: bool = me.in_car and me._climb.is_empty()
			me._use()
			await _watch(me, lane, 2.0, seen)
			seen["seated"] = seated and not me.in_car
		_:
			await _watch(me, lane, 1.0, seen)
			var t := 0.0
			while me.stance == "bail" and t < 8.0:
				await _watch(me, lane, 0.1, seen)
				t += 0.1
			await _watch(me, lane, 1.5, seen)
	var up: float = me.global_position.y - FLOOR
	var z: float = me.global_position.z - AT.z
	var ok: bool = mid and not seen["over"] and float(seen["inside"]) <= 0.05 and me._climb.is_empty() and me.climbs == climbs \
			and me.stance != "climb" and me.stance != "vault" and z > FACE
	match what:
		"death":
			ok = ok and me.dead and absf(up) < 0.3
		"teleport":
			ok = ok and absf(up) < 0.1 and absf(z - 6.0) < 0.3
		"car":
			ok = ok and seen["seated"]
		_:
			ok = ok and absf(up) < 0.15 and me.is_on_floor()
	_say(ok, "%s (at %.2f of the climb, %.2f m up): under way %s, ever on or past the ledge %s, deepest in the wall after %.2f m, now %.2f m up and %.2f m short of the face, stance '%s', climbs finished %d%s" % [
		lane, float(l[4]), at_up, mid, seen["over"], seen["inside"], up, z - FACE, me.stance, me.climbs - climbs, (", seated and out again %s" % seen.get("seated")) if what == "car" else ""])
	if block != null:
		block.queue_free()
	if car != null:
		car.queue_free()
	await _back(1)


## A swimmer at a bank, with the jump key pressed: unhurt, down, and come round again.
func _water_case() -> void:
	_box(Vector3(POOL_X, BANK * 0.5, FACE - 1.5), Vector3(3.0, BANK, 3.0))
	var sheet := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(6.0, 0.02, 5.0)
	sheet.mesh = mesh
	sheet.set_meta("water_level", FLOOR + POOL_TOP)
	main.add_child(sheet)
	sheet.global_position = AT + Vector3(POOL_X, FLOOR + POOL_TOP - 0.01, 0.5)
	HeldWater.hold(sheet)

	# Unhurt first: the bank can be climbed from this water, so what follows can tell.
	await _float()
	var was: String = me.stance
	var climbs: int = me.climbs
	await _jump()
	await _wait(1.5)
	var up: float = me.global_position.y - FLOOR
	_say(was == "swim" and me.climbs == climbs + 1 and absf(up - BANK) < 0.15,
		"swimmer unhurt: stance '%s', the jump key climbs out (climbs %d, now %.2f m up)" % [was, me.climbs - climbs, up])

	await _float()
	_down(1)
	var s: Dictionary = main.combat.bodies[1]
	s["pain"] = 100.0              # (too much to come round by itself while this case runs)
	await _wait(0.5)
	was = me.stance
	climbs = me.climbs
	var thrashes: int = me.thrashes
	var down: bool = me.downed_now()
	await _jump()
	var asked: bool = bool(s.get("stand_requested", false))
	var heaved: int = me.thrashes - thrashes
	await _wait(float(BodyHealth.part("downed").get("least_secs", 6.0)) + 1.5)
	_say(was == "swim" and down and me.climbs == climbs and heaved == 1 and not me.downed_now(),
		"swimmer down: stance '%s', down %s, the jump key climbs nothing (climbs %d), heaves at the water %d, asked to come round %s, down after the stun %s" % [was, down, me.climbs - climbs, heaved, asked, me.downed_now()])

	await _float()
	climbs = me.climbs
	await _jump()
	await _wait(1.5)
	up = me.global_position.y - FLOOR
	_say(me.climbs == climbs + 1 and absf(up - BANK) < 0.15,
		"swimmer come round: the jump key climbs out (climbs %d, now %.2f m up)" % [me.climbs - climbs, up])
	sheet.queue_free()
	await _back(1)


## Put the host's body in the pool, facing the bank, and let it settle.
func _float() -> void:
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0
	me.global_position = _on(POOL_X, POOL_TOP - 1.3, START)
	await _wait(0.8)


## The jump key, pressed once.
func _jump() -> void:
	await get_tree().physics_frame
	Input.action_press("jump")
	for i in 2:
		await get_tree().physics_frame
	Input.action_release("jump")


## The host's half with a guest: the guest is put at each wall, climbs by itself, and is harmed here.
func _with_guest() -> void:
	var guest: Node3D = null
	var waited := 0.0
	while guest == null and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
		for p in main.players.get_children():
			if p != me and p.get("peer_id") != null and int(p.peer_id) != 1:
				guest = p
	_say(guest != null, "a guest joined (%.0f s)" % waited)
	if guest == null:
		return
	me.teleport.rpc_id(1, _on(-20.0, 0.05, 6.0))
	await _wait(8.0)
	var peer: int = int(guest.peer_id)
	for lane in GUEST_CASES:
		var l: Array = LANES[lane]
		guest.teleport.rpc_id(peer, _on(float(l[0]), 0.05, START))
		var t := 0.0
		while guest.stance != "climb" and guest.stance != "vault" and t < 12.0:
			await get_tree().physics_frame
			t += 1.0 / Engine.physics_ticks_per_second
		var mid: bool = guest.stance == "climb" or guest.stance == "vault"
		await _wait(0.1 if lane == "vault" else 0.6)
		match str(l[3]):
			"knock":
				guest.knock_down.rpc_id(peer, Vector3(0, 1.0, 0))
			"shove":
				guest.shove.rpc_id(peer, Vector3(0, 1.0, 1.0))
			"downed":
				_down(peer)
			"death":
				main.combat.damage(guest, 100000.0)
		await _wait(1.5 if l[3] == "death" else 4.5)
		var up: float = guest.global_position.y - FLOOR
		var z: float = guest.global_position.z - AT.z
		_say(mid and absf(up) < 0.3 and z > FACE and guest.stance != "climb" and guest.stance != "vault",
			"%s, the guest as the host sees it: climb seen %s, now %.2f m up and %.2f m short of the face, stance '%s'" % [lane, mid, up, z - FACE, guest.stance])
		await _back(peer)
		await _wait(1.0)
	await _wait(6.0)                       # (the guest's verdict is in its own log)


## The guest's half: put at a wall, it climbs, and watches what becomes of its own body.
func _guest() -> void:
	var waited := 0.0
	while (main.local_player() == null or not main.in_game) and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	me = main.local_player()
	if me == null:
		get_tree().quit()
		return
	_course()
	var left: Array = GUEST_CASES.duplicate()
	var t := 0.0
	while not left.is_empty() and t < 90.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		for lane in left:
			var l: Array = LANES[lane]
			if me.global_position.distance_to(_on(float(l[0]), 0.0, START)) < 0.4 and me.is_on_floor() and not me.dead and me.stance == "":
				left.erase(lane)
				await _guest_case(lane)
				break
	_say(left.is_empty(), "every case was tried (not tried: %s)" % [left])
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	await _wait(3.0)
	get_tree().quit(0 if failed == 0 else 1)


func _guest_case(lane: String) -> void:
	me.rotation.y = 0.0
	me.velocity = Vector3.ZERO
	await _wait(0.5)
	var climbs: int = me.climbs
	var went: bool = me.try_climb()
	var t := 0.0
	while (me.stance == "climb" or me.stance == "vault") and t < 4.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
	await get_tree().physics_frame
	var seen := {"over": false, "inside": 0.0}
	var up := 0.0
	var z := 0.0
	var died := false
	t = 0.0
	while t < 4.0:
		up = me.global_position.y - FLOOR
		z = me.global_position.z - AT.z
		died = died or me.dead
		await _watch(me, lane, 0.1, seen)
		t += 0.1
		if died and t > 1.0:
			break
	if not died:
		up = me.global_position.y - FLOOR
		z = me.global_position.z - AT.z
	_say(went and not seen["over"] and float(seen["inside"]) <= 0.05 and me._climb.is_empty() and me.climbs == climbs and absf(up) < 0.3 and z > FACE and (died or lane != "killed"),
		"%s, on the guest's own machine: climbed %s, ever on or past the ledge %s, deepest in the wall after %.2f m, %.2f m up and %.2f m short of the face, climbs finished %d" % [
			lane, went, seen["over"], seen["inside"], up, z - FACE, me.climbs - climbs])


## Watch a body for a while: was it ever on or past the ledge, and how far into the wall at most.
func _watch(body: Node3D, lane: String, seconds: float, seen: Dictionary) -> void:
	var l: Array = LANES[lane]
	var h: float = l[1]
	var far: float = FACE - float(l[2])
	var r: float = (me.col.shape as CapsuleShape3D).radius
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		var p: Vector3 = body.global_position - AT - Vector3(float(l[0]), FLOOR, 0.0)
		if absf(p.x) > 1.5 or p.z < -8.0 or p.z > 4.0:
			continue          # (gone elsewhere: a respawn)
		if p.z < FACE and p.y > minf(h - 0.3, 0.6):
			seen["over"] = true
		if p.y < h - 0.05 and p.z + r > far:
			seen["inside"] = maxf(float(seen["inside"]), FACE - (p.z - r))


func _down(peer: int) -> void:
	BodyHealth.go_down(main.combat.bodies.get_or_add(peer, BodyHealth.fresh()))
	main.combat._share()


## A player as they were: alive again if killed, on their feet, unhurt.
func _back(peer: int) -> void:
	var t := 0.0
	while main.combat.is_dead(peer) and t < 10.0:
		await _wait(0.2)
		t += 0.2
	if main.combat.bodies.has(peer):
		BodyHealth.wake(main.combat.bodies[peer])
	main.combat.heal(peer)
	main.combat._share()
	await _wait(0.5)


func _stand(lane: String) -> void:
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0
	me.global_position = _on(float(LANES[lane][0]), 0.05, START)
	for i in 20:
		await get_tree().physics_frame


func _course() -> void:
	_box(Vector3(24.0, -0.5, 0.0), Vector3(120, 1, 40))
	for lane in LANES:
		var l: Array = LANES[lane]
		_box(Vector3(l[0], l[1] * 0.5, FACE - l[2] * 0.5), Vector3(3.0, l[1], l[2]))


func _box(center: Vector3, size: Vector3) -> Node3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = AT + Vector3(center.x, FLOOR + center.y, center.z)
	return body


func _on(x: float, up: float, z: float) -> Vector3:
	return AT + Vector3(x, FLOOR + up, z)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("%s %s: %s" % [tag, "ok" if ok else "FAIL", what])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
