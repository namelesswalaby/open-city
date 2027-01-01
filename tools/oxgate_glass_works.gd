extends "res://tools/oxgate_freight_row.gd"
## The glass works on Second Street. The freight row's floor, capsule, clearance and night
## checks cover the time office and both closed service doors. Drive the works lane in a sedan.
## Faults: --break=post, --break=lane, --break=gone, --break=dark or --break=gap.

const WAYS := "res://tools/oxgate_glass_works_routes.json"
const SEDAN := "sedan"
const SITES := [Vector2i(-78, 86), Vector2i(-77, 86), Vector2i(-76, 86), Vector2i(-78, 87), Vector2i(-77, 87)]


func _say(ok: bool, what: String) -> void:
	print("OXGATE_GLASS_WORKS_GAME %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## A ray through the common vertex of the ground triangles can miss every
## face. Require a floor on all four sides and check the highest step.
func _near_floor(x: float, z: float, y: float) -> float:
	var hit := super._near_floor(x, z, y)
	if hit != -INF or fmod(x, 2.0) != 0 or fmod(z, 2.0) != 0:
		return hit
	var low := INF
	var high := -INF
	for dx in [-0.05, 0.05]:
		for dz in [-0.05, 0.05]:
			var side := super._near_floor(x + dx, z + dz, y)
			low = minf(low, side)
			high = maxf(high, side)
	_say(low != -INF and high - low < 0.01, "F1 ground vertex at (%.1f, %.1f), four sides %.3f to %.3f m" % [x, z, low, high])
	return high if low != -INF else -INF


## Read the ground shader's rectangles in drawing order. The crossing stripes are paint
## on the walk. A drive across it must also have a continuous paved crossing.
func _paved(look: Dictionary, x: float, z: float) -> bool:
	var colour: Color = look["lot"]
	for i in int(look["rect_count"]):
		var rect: Vector4 = look["rects"][i]
		if absf(x - rect.x) < rect.z and absf(z - rect.y) < rect.w:
			colour = look["rect_cols"][i]
	return colour.is_equal_approx(Color("#8d8d88")) or colour.is_equal_approx(Color("#dbdbd4"))


func _lit_lamps(cell: Dictionary) -> Array[OmniLight3D]:
	var lamps: Array[OmniLight3D] = []
	var root: Node = cell.get("root")
	if root != null:
		for light in root.find_children("*", "OmniLight3D", true, false):
			if light.is_in_group("street_lights") and light.is_visible_in_tree() and light.light_energy > 0 and light.omni_range > 0:
				lamps.append(light)
	return lamps


func _lot_light(city: Node, k: Vector2i, places: Array) -> void:
	var lamps := _lit_lamps(city.cells[k])
	for p: Vector2 in places:
		var at := _land(p.x, p.y)
		var on := lamps.any(func(light): return light.global_position.distance_to(at) < light.omni_range)
		_say(on, "F8 lamp reaches %s at 23:00" % p)


func _night_street(city: Node) -> void:
	Rules.set_value("base:time_of_day", 23.0)
	main.apply_light(23.0)
	var player: Node3D = main.local_player()
	player.set_physics_process(false)
	for row in [86, 87]:
		var at := _land(-7850, row * 100)
		player.global_position = at + Vector3.UP * 2.0
		city.refresh(true)
		var waited := 0
		while waited < 120 and not city.ground_ready(at):
			await get_tree().create_timer(0.5).timeout
			waited += 1
		await get_tree().create_timer(1.0).timeout
		for col in [-79, -78]:
			var k := Vector2i(col, row)
			var cell: Dictionary = city.cells[k]
			var look: Dictionary = city._ground_look(k, cell["block"])
			var x := 41.0 if col == -79 else -41.0
			var gaps := 0
			for i in range(-100, 100 if row == 86 or col == -78 else 86):
				var z := i * 0.5 + 0.25
				if not _paved(look, x, z) or (broke == "gap" and col == -78 and row == 86 and i == 0):
					gaps += 1
			_say(gaps == 0, "F6 Second Street %s, %d half-metre gaps" % [k, gaps])
			var lit := 0
			for light in _lit_lamps(cell):
				if absf(light.global_position.x - (col * 100 + x)) > 5:
					continue
				if broke == "dark" and col == -78:
					light.light_energy = 0.0
				else:
					lit += 1
			_say(city.lamps_lit and lit >= 2, "F7 Second Street %s, %d lamps lit at 23:00" % [k, lit])
		if row == 86:
			_lot_light(city, Vector2i(-78, 86), [Vector2(-7797, 8645), Vector2(-7768, 8645)])
			_lot_light(city, Vector2i(-77, 86), [Vector2(-7733, 8645), Vector2(-7650, 8591)])
		else:
			var office: Node = city.cells[Vector2i(-78, 87)]["root"]
			var rooms := office.find_children("RoomLightTimeOffice", "OmniLight3D", true, false)
			_say(rooms.size() == 1 and rooms[0].is_visible_in_tree() and rooms[0].light_energy > 0, "F9 time office lit at 23:00")
			_lot_light(city, Vector2i(-78, 87), [Vector2(-7820.8, 8725), Vector2(-7807, 8720), Vector2(-7786, 8685)])
			_lot_light(city, Vector2i(-77, 87), [Vector2(-7718, 8685), Vector2(-7680, 8685)])
	var flats := Vector2i(-78, 88)
	var next: Dictionary = city._ground_look(flats, city.cells[flats]["block"])
	_say(_paved(next, -41, -49.75), "F6 the pavement meets the flats")
	player.global_position = _land(-7841, 8700) + Vector3.UP * 0.3
	player.velocity = Vector3.ZERO
	player.set_physics_process(true)


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var expected := {}
	for k: Vector2i in SITES:
		var nm := "oxgate_glassworks_%d_%d" % [-k.x, k.y]
		expected[nm] = k
		var found: String = city.cells.get(k, {}).get("block_id", "")
		_say(found == "base:" + nm and not (broke == "gone" and k == SITES[0]), "F0 %s at %s, found %s" % [nm, k, found])
	if failed == 0:
		var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WAYS))
		var addresses: Dictionary = plan["squares"]
		var match_map := addresses.size() == expected.size()
		for nm: String in expected:
			var pos: Array = addresses.get(nm, [])
			match_map = match_map and pos.size() == 2 and Vector2i(int(pos[0]), int(pos[1])) == expected[nm]
		_say(match_map and plan["people"].size() == 6 and plan["cars"].size() == 2, "routes and addresses")
		if failed == 0:
			for r in ["base:police", "base:pedestrians", "base:traffic"]:
				Rules.set_value(r, 0)
			await _night_street(city)
		if failed == 0:
			if broke == "post":
				_block(Transform3D(Basis.IDENTITY, _land(-7820.8, 8731) + Vector3.UP), Vector3(0.4, 2, 0.4))
			if broke == "lane":
				_block(Transform3D(Basis.IDENTITY, _land(-7740, 8645) + Vector3.UP), Vector3(2, 2, 6))
			await _walk_all(plan)
			if failed == 0:
				for nm: String in plan["cars"]:
					await _sedan(nm, plan["cars"][nm], plan["paving"])
			else:
				# The sweep holds the player 40 m up. Set him down before the shutdown wait.
				var player: Node3D = main.local_player()
				player.global_position = _land(-7673, 8610) + Vector3.UP * 0.3
				player.velocity = Vector3.ZERO
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	# The city's bake report prints as it leaves the tree.
	var verdict := "OXGATE_GLASS_WORKS_GAME: %s" % ("PASS" if failed == 0 else "FAIL")
	main.tree_exited.connect(func(): print(verdict))
	main.quit_quietly(0 if failed == 0 else 1)


## A real car driven by the freight row's steering and wheel checks.
func _sedan(nm: String, way: Array, paving: Array) -> void:
	var line := PackedVector2Array()
	for p: Array in way:
		line.append(Vector2(p[0], p[1]))
	var metres := 0.0
	for i in range(1, line.size()):
		metres += line[i - 1].distance_to(line[i])
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var head := (_on(line, 0, 5.0) - line[0]).normalized()
	var at := _land(line[0].x, line[0].y) + Vector3.UP * 0.9
	var side := Vector3(head.y, 0, -head.x)
	me.global_position = at + side * 2.6
	city.refresh(true)
	var t := 0.0
	while t < 90.0 and not city.ground_ready(at):
		await get_tree().create_timer(0.5).timeout
		t += 0.5
	await get_tree().create_timer(2.0).timeout
	var car: Node3D = main.spawn_entity({"id": "base:" + SEDAN, "xform": Transform3D(Basis(Vector3.UP, atan2(head.x, head.y)), at), "transient": true})
	await get_tree().create_timer(1.5).timeout
	me.global_position = car.global_position + side * 2.6
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.5).timeout
	if me.vehicle != car:
		_say(false, "F3 %s: nobody in the seat of the %s" % [nm, SEDAN])
		car.queue_free()
		return
	var def: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/vehicles/%s.json" % SEDAN))
	var half_track: float = float(def.get("track", 1.7)) * 0.5
	var half_base: float = float(def.get("wheel_base", 3.1)) * 0.5
	var box := BoxShape3D.new()
	box.size = Vector3(def["body"][0], 1.8, def["body"][2])
	var health: float = car.health
	var near := 0
	var off := 0.0
	var off_at := Vector2.ZERO
	var met := ""
	var still := 0
	var arrived := false
	for frame in 60 * 240:
		var here := Vector2(car.global_position.x, car.global_position.z)
		for i in range(near, mini(near + 8, line.size())):
			if line[i].distance_to(here) < line[near].distance_to(here):
				near = i
		if near >= line.size() - 3:
			arrived = true
			break
		var aim := _on(line, near, 5.0)
		var turn := absf((_on(line, near, 4.0) - line[near]).angle_to(_on(line, near, 14.0) - _on(line, near, 8.0)))
		var want := lerpf(6.0, 2.6, clampf(turn / 0.5, 0.0, 1.0))
		var local := car.to_local(Vector3(aim.x, car.global_position.y, aim.y))
		var speed: float = car.linear_velocity.length()
		me.auto_drive = Vector3(clampf((want - speed) * 0.8, 0.0, 1.0), clampf(atan2(local.x, local.z) * 1.65, -1.0, 1.0), clampf((speed - want - 0.4) * 0.75, 0.0, 1.0))
		await get_tree().physics_frame
		still = still + 1 if car.linear_velocity.length() < 0.3 and frame > 180 else 0
		if still > 240:
			break
		for sx in [-1.0, 1.0]:
			for sz in [-1.0, 1.0]:
				var w3: Vector3 = car.global_transform * Vector3(sx * half_track, 0, sz * half_base)
				var w := Vector2(w3.x, w3.z)
				var out := INF
				for r: Array in paving:
					out = minf(out, w.distance_to(w.clamp(Vector2(r[0], r[1]), Vector2(r[2], r[3]))))
				if out > off:
					off = out
					off_at = w
		if met == "":
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = box
			q.collision_mask = FIXED
			q.exclude = [car.get_rid()]
			var c: Vector3 = car.global_position
			q.transform = Transform3D(Basis(Vector3.UP, car.global_rotation.y), Vector3(c.x, _land(c.x, c.z).y + 0.55 + box.size.y * 0.5, c.z))
			for hit: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(q, 1):
				met = "%s at (%.1f, %.1f)" % [(hit["collider"] as Node).get_path(), c.x, c.z]
	me.auto_drive = Vector3(0, 0, 1)
	var bad: Array = []
	if not arrived:
		bad.append("stopped at (%.1f, %.1f)" % [car.global_position.x, car.global_position.z])
	if met != "":
		bad.append("met " + met)
	if off > 0.3:
		bad.append("a wheel %.2f m off the paving at (%.1f, %.1f)" % [off, off_at.x, off_at.y])
	if car.health < health:
		bad.append("health %.0f of %.0f" % [car.health, health])
	_say(bad.is_empty(), "F3 the %s %s: %.2f m, a wheel at most %.2f m off the paving%s" % [SEDAN, nm, metres, off, "" if bad.is_empty() else ": " + "; ".join(bad)])
	car.rpc_id(1, "request_exit")
	await get_tree().create_timer(1.0).timeout
	me.auto_drive = null
	car.queue_free()
