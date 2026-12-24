extends Node
## Check (host alone): a car driven at the medical offices' north front, and a scan of the low solids in Oxgate's squares.
##     -- --host --lowsolid --map=base:region --bake-dir=A --port=N     (about two minutes)
##   L1 the offices (kit_medical_offices, 80 x 36 m at z 7603 to 7639, x -6240 to -6160 at the medical block): a sedan at
##      full throttle from 25 m off, on the line of the north entry's door (x -6200), on the blank wall 14 m either side, and
##      over the foundation's apron: where each stops, and how fast it met the front. The door line must take the car as far
##      as the threshold (its nose within 1 m of z 7603): a door a car cannot reach is a door in a wall.
##   L2 the low solids of the five town squares (a solid under 0.3 m tall, its top 0.01 to 0.3 m over the ground, that is not
##      part of a wall or a kerb the maker means): counted and listed, each with its node path, its size and place.
## Ends with LOWSOLID: PASS or FAIL.
const SQUARES := {"strip": Vector2(-6450.0, 8050.0), "mall": Vector2(-6150.0, 8250.0), "hospital": Vector2(-6200.0, 7750.0), "medical": Vector2(-6200.0, 7600.0), "clinic": Vector2(-6000.0, 7750.0)}
var main: Node
var city: Node
var me: Node3D
var failed := 0
var said := 0
var only := ""


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--lowsolid-only="):
			only = a.get_slice("=", 1)
	name = "LowSolid"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	if only != "scan":
		await _front()
	if only != "front":
		await _scan()
	print("LOWSOLID: %s" % ("PASS" if failed == 0 and said >= (2 if only == "front" else 1 if only == "scan" else 3) else "FAIL (%d failed, %d verdicts)" % [failed, said]))
	get_tree().quit(0 if failed == 0 and said >= (2 if only == "front" else 1 if only == "scan" else 3) else 1)


func _say(ok: bool, what: String) -> void:
	print("LOWSOLID %s %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	var t := 0.0
	while t < s:
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _put(at: Vector3) -> void:
	if me.vehicle != null:
		me._use()
		await _wait(0.5)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 40.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	await _wait(2.0)


func _front() -> void:
	var z0 := 7603.0
	await _put(Vector3(-6200.0, float(main.ground(Vector3(-6200.0, 0.0, 7580.0)).y) + 1.0, 7580.0))
	var results := {}
	for lane: Vector3 in [Vector3(-6200.0, 25.0, 1.0), Vector3(-6186.0, 25.0, 1.0), Vector3(-6214.0, 25.0, 1.0), Vector3(-6228.0, 25.0, 1.0), Vector3(-6200.0, 9.0, 0.6)]:
		var x := lane.x
		var gy := float(main.ground(Vector3(x, 0.0, z0 - lane.y)).y)
		var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, 0.0), Vector3(x, gy + 0.6, z0 - lane.y)), "transient": true})
		await _wait(1.5)
		me.global_position = car.global_position + Vector3(2.5, 0.5, 0.0)
		me._use()
		await _wait(0.5)
		if me.vehicle != car:
			me.global_position = car.to_global(Vector3(-2.6, 0.5, 0.0))
			await _wait(0.5)
			me._use()
			await _wait(0.5)
		var t := 0.0
		var peak := 0.0
		var stopped := 0.0
		var last := car.global_position
		while t < 14.0:
			me.auto_drive = Vector3(lane.z, 0.0, 0.0)
			await get_tree().physics_frame
			t += 1.0 / 60.0
			var sp: float = car.linear_velocity.length()
			peak = maxf(peak, sp)
			if sp < 0.3 and t > 3.0:
				stopped += 1.0 / 60.0
				if stopped > 1.5:
					break
			else:
				stopped = 0.0
		me.auto_drive = Vector3.ZERO
		var nose := car.global_position.z + 2.3
		results[str(x) + str(lane.y)] = nose
		var d := car.global_position
		print("LOWSOLID note: lane x %.0f from %.0f m off at throttle %.1f: the sedan's middle stopped at (%.1f, %.2f, %.1f), nose z %.1f (the front at %.0f), peak %.1f m/s, %.1f s" % [x, lane.y, lane.z, d.x, d.y - gy, d.z, nose, z0, peak, t])
		me._use()
		await _wait(0.5)
		car.queue_free()
		await _wait(0.5)
	_say(float(results["-6200.025.0"]) >= z0 - 1.0, "L1 the sedan on the door's line (x -6200), full throttle from 25 m off, takes its nose to z %.1f: the threshold is at z %.0f" % [results["-6200.025.0"], z0])
	_say(float(results["-6200.09.0"]) >= z0 - 1.0, "L1 and from 9 m off at throttle 0.6 (the town check's start), its nose reaches z %.1f: the threshold is at z %.0f" % [results["-6200.09.0"], z0])


func _scan() -> void:
	for sq: String in SQUARES:
		var at: Vector2 = SQUARES[sq]
		await _put(Vector3(at.x, float(main.ground(Vector3(at.x, 0.0, at.y)).y) + 1.0, at.y))
		var found := []
		var n_shapes := 0
		for cs in get_tree().root.find_children("*", "CollisionShape3D", true, false):
			var c: CollisionShape3D = cs
			if c.shape == null or c.disabled or c.get_parent().name == "Ground" or str(c.get_path()).begins_with("/root/Main/Debris") or c.get_parent() is RigidBody3D:
				continue
			var gp := c.global_position
			if Vector2(gp.x - at.x, gp.z - at.y).length() > 130.0:
				continue
			n_shapes += 1
			var ab := _world_aabb(c)
			if ab.size.y <= 0.0 or ab.size.y >= 0.3 or ab.size.x < 0.3 and ab.size.z < 0.3:
				continue
			var cx := ab.get_center()
			var g := float(main.ground(Vector3(cx.x, 0.0, cx.z)).y)
			var top := ab.end.y - g
			if top > 0.01 and top < 0.3:
				found.append("%s  size %.1f x %.2f x %.1f at (%.0f, %.0f), top %.2f m over the ground" % [str(c.get_path()).trim_prefix("/root/Main/World/"), ab.size.x, ab.size.y, ab.size.z, cx.x, cx.z, top])
		print("LOWSOLID note: %s: %d shapes within 130 m, %d low solids (under 0.3 m tall, top 0.01 to 0.3 m over the ground)" % [sq, n_shapes, found.size()])
		for i in mini(found.size(), 12):
			print("LOWSOLID note:   %s" % found[i])
	_say(true, "L2 the squares were scanned")


func _world_aabb(c: CollisionShape3D) -> AABB:
	var local := AABB()
	var s := c.shape
	if s is BoxShape3D:
		local = AABB(-(s as BoxShape3D).size / 2.0, (s as BoxShape3D).size)
	else:
		var mesh := s.get_debug_mesh()
		if mesh == null:
			return AABB()
		local = mesh.get_aabb()
	var out := AABB()
	var first := true
	for i in 8:
		var corner := local.position + local.size * Vector3(i & 1, (i >> 1) & 1, (i >> 2) & 1)
		var w := c.global_transform * corner
		if first:
			out = AABB(w, Vector3.ZERO)
			first = false
		else:
			out = out.expand(w)
	return out
