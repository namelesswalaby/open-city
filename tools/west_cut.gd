extends Node
## 557. Run on the streamed map, using actual driver inputs and the local walker.
## godot --headless --fixed-fps 60 --path . -- --host --map=base:region --port=27557 --west-cut-check
## Pictures: --host --map=base:region --shots --views=res://staging/chatgpt/west_views.json --reach=25 --out=west
const ORIGIN := Vector3(-10000, 0, 560)
var east := Vector3(110.4, 0, -2.2).normalized()
var north := Vector3.UP.cross(east)
var main: Node
var me: Node3D
var per: Node
var failures := 0


func run(m: Node, play: bool) -> void:
	main = m
	if not multiplayer.is_server() or main.map_id != "base:region":
		push_error("West cut needs --solo --map=base:region or a local region host.")
		get_tree().quit(1)
		return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	# Optional play start, with the usual traffic and no change to normal spawns.
	if play:
		await _place(Vector3(-8140, 0, 513))
		var at: Vector3 = main.ground(Vector3(-8140, 0, 508))
		var van := await _board("van", at)
		_check(me.in_car and van.driver_id == me.peer_id, "westbound in van before the one-mile sign")
		return
	per = Hooks.get_node("base_perimeter")
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:perimeter", true)
	if "--whole-forest" in OS.get_cmdline_user_args():
		var tour: Node = load("res://tools/forest_edge.gd").new()
		add_child(tour)
		await tour.run(main, me, per)
		return
	await _place(_point(150, 8))
	_check(is_instance_valid(per.approach), "west approach present")
	if failures == 0:
		var traffic := Hooks.get_node("base_ambient")
		var road := _way("east_west")
		var ramp := _way("east_west_to_col_-4_2_1")
		var exit_index := road.find(ramp[0])
		_check(main.city.traffic_closed(road[0], road[1]) and not main.city.traffic_closed(road[2], road[3]) and
			traffic._choices(main.city, road[exit_index + 1], ramp[0]) == [ramp[1]], "traffic leaves at the last westbound exit, no spawn beyond the cut")
		_check(_solid(88, 9) and not _solid(150, 0), "closed at the cut, open across the median")
		var first := await _wood()
		var forest: Node = per.forest
		await _drive("van", 430, 150, 3.2)
		await _walk()
		await _place(_point(150, 8))
		Rules.set_value("base:perimeter", false)
		await get_tree().create_timer(0.3).timeout
		_check(not is_instance_valid(per.approach) and not _solid(88, 9) and _solid(150, 0) and not main.city.traffic_closed(road[0], road[1]), "rule off restores old road and divider")
		_check(is_instance_valid(forest) and per.forest == forest, "woods remain with the rule off")
		Rules.set_value("base:perimeter", true)
		await _place(_point(3750, 8))
		_check(not is_instance_valid(per.approach) and not is_instance_valid(per.forest), "stack and forest streamed out")
		await _place(_point(150, 8))
		var second := await _wood()
		_check(first == second and first != 0, "same trunks on return")
		_check(_solid(88, 9) and _solid(125, 0) and _solid(171, 0), "barrier and both divider ends on return")
		var clear := true
		for d in range(129, 168):
			clear = clear and not _solid(d, 0)
		_check(clear, "no divider or lamp collisions in reloaded gap")
		await _drive("van", 430, 150, 3.2)
		await _drive("bus", 213, 143, 5.8)
		await _walk()
	print("WEST CUT: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)


# 563. Inspect the actual collision shapes, independent of grove load order.
func _wood() -> int:
	for tick in 240:
		if is_instance_valid(per.forest) and per.forest.ready_to_view:
			break
		await get_tree().physics_frame
	if not is_instance_valid(per.forest) or not per.forest.ready_to_view:
		_check(false, "forest failed to load")
		return 0
	var wood: Node = per.forest
	var rows := {}
	var signatures := []
	var count := 0
	var clear := true
	for grove in wood.get_children():
		var body := grove.get_node_or_null("Trees")
		if body == null:
			continue
		var positions := PackedVector3Array()
		for trunk in body.get_children():
			if trunk is CollisionShape3D:
				var pos: Vector3 = trunk.global_position
				var p := Vector2(pos.x, pos.z)
				positions.append(pos)
				count += 1
				if p.x < -9950:
					rows[floori((p.y + 50) / 100)] = true
				if not Rect2(-10050, -50, 600, 1600).has_point(p) or absf(p.x + 9650) < 14 or absf((pos - ORIGIN).dot(north)) < 26 or not wood.clear_of_roads(p):
					clear = false
		signatures.append(hash(positions))
	signatures.sort()
	_check(count > 4000 and count == wood.planted and rows.size() == 16 and clear,
		"563 forest, %d trunks across %d west rows, roads and walk clear" % [count, rows.size()])
	var beyond := 0
	for tile in per.belt.live:
		var node: Node = per.belt.live[tile]
		if is_instance_valid(node) and tile.x < 0:
			if not node.find_children("*", "CollisionShape3D", true, false).is_empty():
				_check(false, "collision outside west edge")
			beyond += 1
	_check(beyond > 0, "%d tiles of distant west trees" % beyond)
	return hash(signatures)


func _way(id: String) -> Array:
	for way in main.city.ways.list:
		if way.name == id:
			return way["keys"]
	return []


func _check(ok: bool, message: String) -> void:
	print("557 ", "ok " if ok else "FAIL ", message)
	if not ok:
		failures += 1


func _point(d: float, offset: float) -> Vector3:
	return ORIGIN + east * d + north * offset


func _solid(d: float, offset: float) -> bool:
	var p: Vector3 = main.ground(_point(d, offset))
	var ray := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.45, p + Vector3.UP * 0.35)
	return not me.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


func _place(p: Vector3) -> void:
	p = main.ground(p) + Vector3.UP * 0.35
	for i in 1800:
		me.global_position = p
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		if main.city.ground_ready(p):
			break
	await get_tree().create_timer(1.8).timeout
	_check(main.city.ground_ready(p), "loaded ground at %s" % p.snappedf(0.1))


func _board(kind: String, p: Vector3) -> VehicleBody3D:
	var v: VehicleBody3D = main.spawn_entity({"id": "base:" + kind, "transient": true,
		"xform": Transform3D(Basis.looking_at(east, Vector3.UP), p + Vector3.UP * 0.65)})
	await get_tree().create_timer(1.0).timeout
	me.pending_vehicle = v
	v.request_enter()
	await get_tree().create_timer(0.5).timeout
	_check(me.in_car, "boarded " + kind)
	return v


# Rear axle follows the 9 m arc on A04. Only touch the pedals and wheel after boarding.
func _drive(kind: String, start: int, turn: int, wheelbase: float) -> void:
	var p := _point(start, 9)
	await _place(_point(start, 5))
	var v := await _board(kind, main.ground(p))
	var other: VehicleBody3D
	var waited := 0
	if kind == "bus":
		other = main.spawn_entity({"id": "base:sedan", "transient": true,
			"xform": Transform3D(Basis.looking_at(-east, Vector3.UP), main.ground(_point(turn, -9)) + Vector3.UP * 0.6)})
	var path := PackedVector3Array()
	for i in range(start + 4, turn, -1):
		path.append(_point(i, 9))
	for i in 29:
		var angle := PI * i / 28.0
		path.append(_point(turn - 9 * sin(angle), 9 * cos(angle)))
	for i in range(turn + 1, 240):
		path.append(_point(i, -9))
	var at := 0
	var worst := 0.0
	var good := true
	var hp: float = v.health
	for tick in 3600:
		var face := v.global_basis.z
		var axle := v.global_position - face * wheelbase * 0.5
		axle.y = 0.0
		while at < path.size() - 1 and axle.distance_squared_to(path[at + 1]) < axle.distance_squared_to(path[at]):
			at += 1
		worst = maxf(worst, axle.distance_to(path[at]))
		if at > path.size() - 15 or worst > 6 or not me.in_car:
			break
		var speed := v.linear_velocity.dot(face)
		if speed < -0.4 or v.health < hp or v.tyres < 1.0:
			good = false
		var target := clampf((start - turn - at - 13) * 0.16 + 4.0, 4.0, 16.0)
		# The late bus arrives while a sedan occupies the eastbound lane.
		# Hold the bus westbound until the other vehicle clears the opening.
		if is_instance_valid(other) and (other.global_position - ORIGIN).dot(east) < turn + 30:
			if (axle - ORIGIN).dot(east) < turn + 12:
				target = 0
				if absf(speed) < 0.25:
					waited += 1
				if waited >= 30:
					other.linear_velocity = east * 7 + Vector3.UP * other.linear_velocity.y
		var aim := path[mini(at + maxi(5, roundi(speed * 0.65)), path.size() - 1)] - axle
		var angle := wrapf(atan2(aim.x, aim.z) - atan2(face.x, face.z), -PI, PI)
		var steer := atan2(2.0 * wheelbase * sin(angle), aim.length()) / float(v.max_steer)
		me.auto_drive = Vector3(clampf((target - speed) * 0.6, 0, 1), clampf(steer, -1, 1), clampf((speed - target) * 0.4, 0, 1))
		await get_tree().physics_frame
	if is_instance_valid(other):
		_check(waited >= 30 and (other.global_position - ORIGIN).dot(east) >= turn + 30, "yielded to sedan in the return lane")
		other.queue_free()
	_check(good and at > path.size() - 15 and v.global_basis.z.dot(east) > 0.96,
		"%s one forward turn, no damage, rear axle %.2f m off line at most, end %s (%d/%d)" % [kind, worst, v.global_position.snappedf(0.1), at, path.size()])
	me.auto_drive = Vector3(0, 0, 1)
	await get_tree().create_timer(2).timeout
	if me.in_car:
		me._use()
	me.auto_drive = null
	await get_tree().create_timer(0.6).timeout
	v.queue_free()
	await get_tree().create_timer(0.3).timeout


func _walk() -> void:
	var foot := Vector3(-9935, 0, 696)
	await _place(foot)
	var route := [foot]
	for i in range(0, 31):
		var t := float(i) / 30
		route.append(Vector3(-9930,0,696).bezier_interpolate(Vector3(-9837,0,696), Vector3(-9710,0,643), Vector3(-9650,0,553), t))
	var top := 0.0
	me.auto_move = true
	for trip in 2:
		for target: Vector3 in route:
			for tick in 300:
				var diff := target - me.global_position
				diff.y = 0
				if diff.length() < 1.4:
					break
				me.rotation.y = atan2(-diff.x, -diff.z)
				await get_tree().physics_frame
				top = maxf(top, me.global_position.y)
				if tick == 299:
					me.auto_move = false
					_check(false, "stuck walking at %s toward %s" % [me.global_position, target])
					return
		_check((me.global_position.y > 35.4 if trip == 0 else me.global_position.y < 22), "walk %d of 2, at %s, peak %.2f" % [trip + 1, me.global_position, top])
		route.reverse()
	me.auto_move = false
