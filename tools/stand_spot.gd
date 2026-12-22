extends Node
## Check: where somebody getting up from a seat stands (core/seats.gd stand_spot and _in_sight, item 677).
##     -- --host --standspot --port=N
##   SS1 a fixed wall between a seat and a spot hides the spot.
##   SS2 a loose box alone between them does not (it is pushed, it is not a wall).
##   SS3 a loose box in front of a fixed wall still leaves the wall hiding the spot (run 2: the ray
##       stopped at the loose box and never saw the shelter's panel behind it).
##   SS4 at the bus shelter nearest the spawn, every spot in front of its first seat filled with a
##       loose crate: the spot given is inside no crate, and in sight of the seat (run 2: a spot with no
##       room was raised 0.3 m, and the body was pushed out of the crate, through the panel or not).
## Break: --standspot-break=firsthit (the ray stops at a loose thing: SS3 must FAIL);
##        --standspot-break=raise (the old way out: SS4 must FAIL).

const Kinds := preload("res://core/kinds.gd")
const CHECKS := 4

var main: Node
var seats: Node
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	seats = main.seats
	for arg in OS.get_cmdline_user_args():
		if str(arg).begins_with("--standspot-break="):
			seats.breaks[str(arg).substr(18)] = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:police", 0)
	var me: CharacterBody3D = main.local_player()
	await _wait(2.0)
	var space := me.get_world_3d().direct_space_state

	# SS1 to SS3, in the air far over the spawn, where nothing else is.
	var base := Vector3(0, 400, 0)
	var p := base + Vector3(0, -0.45, -1.0)
	var wall := _body(StaticBody3D.new(), base + Vector3(0, 0, -0.48), Vector3(2, 2, 0.05))
	await _frames(3)
	_check(not seats._in_sight(space, base, p, me), "SS1 a fixed wall hides the spot past it")
	wall.queue_free()
	var box := _body(RigidBody3D.new(), base + Vector3(0, 0.1, -0.25), Vector3(0.6, 0.6, 0.15))
	await _frames(3)
	_check(seats._in_sight(space, base, p, me), "SS2 a loose box alone does not hide the spot")
	wall = _body(StaticBody3D.new(), base + Vector3(0, 0, -0.48), Vector3(2, 2, 0.05))
	await _frames(3)
	_check(not seats._in_sight(space, base, p, me), "SS3 a loose box in front of a fixed wall: the wall still hides the spot")
	wall.queue_free()
	box.queue_free()

	# SS4: the shelter.
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var seat := _shelter_seat(Vector3(float(s[0]), float(s[1]), float(s[2])))
	print("STANDSPOT shelter seat %s" % seat)
	if seat == "" or seats.place(seat) == null:
		_check(false, "SS4 a bus shelter's seat near the spawn")
		_end()
		return
	var x: Transform3D = seats.place(seat)
	me.global_position = x.origin - x.basis.z * 6.0 + Vector3.UP
	await _wait(1.0)
	var ahead := -x.basis.z
	var side := x.basis.x
	var offs: Array = [ahead * 0.55, ahead * 0.55 + side * 0.6, ahead * 0.55 - side * 0.6, side * 0.75, -side * 0.75, ahead * 1.1,
		ahead * 0.55 + side * 1.2, ahead * 0.55 - side * 1.2, ahead * 1.1 + side * 0.7, ahead * 1.1 - side * 0.7, ahead * 1.5]
	var crates: Array = []
	for off: Vector3 in offs:
		var at: Vector3 = x.origin + off
		at.y = float(main.city.stand_on(at)) + 0.05 + 0.6
		crates.append(_body(RigidBody3D.new(), at, Vector3(0.7, 1.2, 0.7)))
	me.global_position = x.origin + ahead * 8.0 + Vector3.UP
	await _frames(3)
	var got: Vector3 = seats.stand_spot(seat, me)
	var inside := 0
	for c: Node3D in crates:
		var d := (got - c.global_position).abs()
		if d.x < 0.35 and d.y < 0.6 and d.z < 0.35:
			inside += 1
	var seen: bool = seats._in_sight(space, x.origin, got, me)
	_check(inside == 0 and seen, "SS4 every spot in front taken by a crate: stood at %s, inside %d crates, in sight of the seat %s" % [got, inside, seen])
	for c in crates:
		c.queue_free()
	_end()


## A body of one box, frozen, on layer 1 (what _in_sight's rays meet).
func _body(b: PhysicsBody3D, at: Vector3, size: Vector3) -> PhysicsBody3D:
	if b is RigidBody3D:
		(b as RigidBody3D).freeze = true
	b.collision_layer = 1
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	b.add_child(cs)
	main.add_child(b)
	b.global_position = at
	return b


func _shelter_seat(from: Vector3) -> String:
	var best := ""
	var best_d := INF
	var k0: Vector2i = main.city.cell_of(from)
	for dx in range(-8, 9):
		for dz in range(-8, 9):
			var k := k0 + Vector2i(dx, dz)
			if not main.city.in_map(k):
				continue
			var things: Array = main.city.street_things(k)
			for n in things.size():
				if str(things[n]["id"]) != "base:bus_shelter":
					continue
				var at: Vector3 = main.city.origin(k) + (things[n]["xform"] as Transform3D).origin
				if at.distance_to(from) < best_d:
					best_d = at.distance_to(from)
					best = "s:%d,%d,%d:0" % [k.x, k.y, n]
	return best


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": standspot, ", what)


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: standspot, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("STANDSPOT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	get_tree().quit()
