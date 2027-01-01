extends "res://tools/oxgate_downtown.gd"
## Sawmill Lane on base:region. Stream the squares, check the six houses against the
## drawing, sweep the drives and approaches and find a walk from each door to every room.
## --break=cell hides a square, --break=lot displaces a house, --break=way blocks a walk.

const ROUTES := "res://tools/oxgate_sawmill_lane_routes.json"
const GRID := 0.2
var body := CapsuleShape3D.new()


func _say(ok: bool, what: String) -> void:
	print("OXGATE_SAWMILL_LANE_GAME %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:police", "base:traffic", "base:pedestrians"]:
		Rules.set_value(rule, 0)
	body.radius = 0.3
	body.height = 1.4
	var plan = JSON.parse_string(FileAccess.get_file_as_string(ROUTES)) if FileAccess.file_exists(ROUTES) else null
	if not plan is Dictionary:
		_say(false, "S0 Sawmill Lane has no routes")
	else:
		await _visit(plan)
	print("OXGATE_SAWMILL_LANE_GAME: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0
	var city: Node = main.city
	for frame in 3600:
		await get_tree().process_frame
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
		if quiet >= 10:
			break
	main.quit_quietly(0 if failed == 0 else 1)


func _visit(plan: Dictionary) -> void:
	var city: Node = main.city
	var player: Node3D = main.local_player()
	player.set_physics_process(false)
	var rooms := 0
	var cars := 0
	var homes := 0
	for name: String in plan.squares:
		var at: Array = plan.squares[name]
		var key := Vector2i(at[0], at[1])
		var middle := Vector3(key.x * 100, 0, key.y * 100)
		player.global_position = main.ground(middle) + Vector3.UP * 40
		city.refresh(true)
		for tick in 180:
			if range(9).all(func(n): return city.is_loaded(key + Vector2i(n % 3 - 1, n / 3 - 1))):
				break
			await get_tree().create_timer(0.5).timeout
		await get_tree().create_timer(1.0).timeout
		var root: Node = city.cells.get(key, {}).get("root")
		if broke == "cell" and name == plan.squares.keys()[0]:
			root = null
		if root == null or city.cells[key].block_id != "base:" + name:
			_say(false, "S0 missing square " + name)
			continue
		cars += city.cells[key].block.get("entities", []).size()
		var holes := 0
		for x in range(-48, 49, 6):
			for z in range(-48, 49, 6):
				if _floor(main.ground(middle + Vector3(x, 0, z))) == -INF:
					holes += 1
		_say(holes == 0, "S0 %s: %d holes" % [name, holes])
		for house: Dictionary in plan.homes:
			if house.square != name:
				continue
			homes += 1
			var node: Node3D = root.find_child(house.name, true, false)
			if node == null:
				_say(false, "S1 missing house " + house.name)
				continue
			var position := Vector2(node.global_position.x, node.global_position.z)
			if broke == "lot" and homes == 1:
				position += Vector2(100, 0)
			var expected := Vector2(house.at[0], house.at[1])
			var front := node.global_basis.z
			_say(position.distance_to(expected) < 0.05 and front.dot(Vector3(house.front[0], 0, house.front[1])) > 0.9999,
				"S1 %s lot and facing at %s, expected %s" % [house.name, position, expected])
			if broke == "way" and homes == 1:
				var point: Array = house.walk[1]
				var ground: Vector3 = main.ground(Vector3(point[0], 0, point[1]))
				_block(Transform3D(Basis.IDENTITY, ground + Vector3.UP), Vector3(1, 2, 1))
				await get_tree().physics_frame
				await get_tree().physics_frame
			_walk(house.name, house.walk)
			var hits := _drive(Vector3.ZERO, house.drive)
			_say(hits.is_empty(), "S3 %s drive: %s" % [house.name, "clear" if hits.is_empty() else hits[0]])
			rooms += _rooms(node, house)
	_say(homes == 6 and rooms == 45, "S4 %d homes, %d of 45 rooms reached" % [homes, rooms])
	_say(cars == 15, "S5 %d of 15 parked vehicles" % cars)
	player.set_physics_process(true)
	if broke == "":
		await _play(plan.homes[0])


## Take the player from the pavement to the farmhouse hall with the walking key.
func _play(house: Dictionary) -> void:
	var player: Node3D = main.local_player()
	var line: Array = house.walk
	var start: Array = line[0]
	var foot: Vector3 = main.ground(Vector3(start[0], 0, start[1]))
	player.global_position = foot + Vector3.UP * 0.3
	player.velocity = Vector3.ZERO
	main.city.refresh(true)
	for tick in 120:
		if main.city.ground_ready(foot):
			break
		await get_tree().create_timer(0.5).timeout
	await get_tree().create_timer(1.5).timeout
	var got := 0
	Input.action_press("move_fwd")
	for index in range(1, line.size()):
		var target := Vector2(line[index][0], line[index][1])
		for frame in 1200:
			var delta := target - Vector2(player.global_position.x, player.global_position.z)
			if delta.length() < 0.25:
				got += 1
				break
			player.global_basis = Basis.looking_at(Vector3(delta.x, 0, delta.y).normalized())
			await get_tree().physics_frame
		if got != index:
			break
	Input.action_release("move_fwd")
	_say(got == line.size() - 1, "S6 farmhouse by the walking key: %d of %d points, at %s" % [got, line.size() - 1, player.global_position])


func _step(a: Vector3, b: Vector3) -> float:
	var ray := PhysicsRayQueryParameters3D.create(b + Vector3.UP * (STEP + 0.001), b - Vector3.UP * STEP, FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(ray)
	if not hit.has("position"):
		return -INF
	var y: float = hit.position.y
	var lift := Vector3.UP * (maxf(y, a.y) + STEP + 0.75)
	if _goes(body, Basis.IDENTITY, Vector3(a.x, 0, a.z) + lift, Vector3(b.x, 0, b.z) + lift) < 1.0:
		return -INF
	return y


func _walk(label: String, line: Array) -> void:
	var p: Vector3 = main.ground(Vector3(line[0][0], 0, line[0][1]))
	p.y = _floor(p)
	for index in range(1, line.size()):
		var end := Vector3(line[index][0], 0, line[index][1])
		var start := Vector3(p.x, 0, p.z)
		var count := maxi(1, ceili(start.distance_to(end) / GRID))
		for i in range(1, count + 1):
			var next := start.lerp(end, float(i) / count)
			next.y = p.y
			next.y = _step(p, next)
			if next.y == -INF:
				_say(false, "S2 %s blocked walk at (%.2f, %.2f)" % [label, next.x, next.z])
				return
			p = next
	_say(true, "S2 %s walk clear" % label)


## Flood only from the outside step. A second storey can be reached only through
## consecutive floor hits, each with room for a person's capsule above it.
func _rooms(node: Node3D, house: Dictionary) -> int:
	var start := Vector2(house.entry[0], house.entry[1])
	var origin := node.to_global(Vector3(start.x, 0, start.y))
	origin.y = _floor(origin)
	var queue: Array[Vector3] = [origin]
	var seen := {}
	var targets: Dictionary = house.rooms.duplicate()
	var count := targets.size()
	var cursor := 0
	while cursor < queue.size() and not targets.is_empty():
		var p := queue[cursor]
		cursor += 1
		var local := node.to_local(p)
		for name: String in targets.keys():
			var t: Array = targets[name]
			if local.distance_to(Vector3(t[0], t[1], t[2])) < 0.35:
				targets.erase(name)
		for direction in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
			var q: Vector2 = Vector2(local.x, local.z) + direction * GRID
			if absf(q.x) > house.bounds[0] or absf(q.y) > house.bounds[1]:
				continue
			var key := Vector3i(roundi((q.x - start.x) / GRID), roundi(local.y / 2.0), roundi((q.y - start.y) / GRID))
			if seen.has(key):
				continue
			var next := node.to_global(Vector3(q.x, local.y, q.y))
			next.y = _step(p, next)
			if next.y > -INF:
				seen[key] = true
				queue.append(next)
	_say(targets.is_empty(), "S4 %s: %d of %d rooms reached, missing %s" % [house.name, count - targets.size(), count, targets.keys()])
	return count - targets.size()
