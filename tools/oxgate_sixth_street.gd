extends "res://tools/oxgate_downtown.gd"
## Sixth Street. Check the map and its road links before streaming any squares.
## Walk the arena doors and the locked gate, then drive a sedan on each new street.
## --break=gone removes a building from the count. --break=post blocks the central door.
## --break=lane obstructs Walnut Street. --break=gap and --break=dark spoil a street edge.

const SIXTH_ROUTES := "res://tools/oxgate_sixth_street_routes.json"
const CAR := "sedan"
const PART := 0.25
const SIDES := [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]
const WALK := Color("8d8d88")


func _say(ok: bool, what: String) -> void:
	print("Sixth Street %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SIXTH_ROUTES))
	var city: Node = main.city
	_say(plan["squares"].size() == 10 and plan["people"].size() == 12 and plan["cars"].size() == 2, "ten squares, twelve approaches and two streets")
	for nm: String in plan["squares"]:
		var k := Vector2i(int(plan["squares"][nm][0]), int(plan["squares"][nm][1]))
		_say(city.cells.get(k, {}).get("block_id", "") == "base:" + nm, "on the map at %s: %s" % [k, nm])
	for road: Array in plan["roads"]:
		var a := Vector2i(int(road[0][0]), int(road[0][1]))
		var b := Vector2i(int(road[1][0]), int(road[1][1]))
		_say(b in city.roads.get(a, []) and a in city.roads.get(b, []), "street from %s to %s" % [a, b])
	if failed == 0:
		if broke == "lane":
			_block(Transform3D(Basis.IDENTITY, _land(-7300, 8152) + Vector3.UP), Vector3(1, 2, 4))
		await _walk_all(plan)
		for nm: String in plan["cars"]:
			if failed:
				break
			await _drive_car(nm, plan["cars"][nm], plan["paving"])
	var quiet := 0
	for frame in 3600:
		await get_tree().process_frame
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
		if quiet >= 10:
			break
	# The city prints its bake totals when it leaves the tree.
	main.tree_exiting.connect(_verdict)
	main.quit_quietly(0 if failed == 0 else 1)


func _verdict() -> void:
	print("OXGATE_SIXTH_STREET_GAME: %s" % ("PASS" if failed == 0 else "FAIL"))


func _land(x: float, z: float) -> Vector3:
	return main.ground(Vector3(x, 0, z))              # (y = 0: ground() adds the land's height to it)


## The floor near a height, for somebody who stands at it: a dock's steps, a room's floor. -INF for none within a step or so.
func _near_floor(x: float, z: float, y: float) -> float:
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, y + 0.6, z), Vector3(x, y - 0.6, z), FIXED))
	return hit["position"].y if hit.has("position") else -INF


func _walk_all(plan: Dictionary) -> void:
	var me: Node3D = main.local_player()
	var city: Node = main.city
	me.set_physics_process(false)                     # (held up over each square: he looks on, and does not fall)
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.4                                 # (its feet a step up, its head at 1.7 m)
	# The gate approach crosses a seam. Each start has all eight neighbours loaded.
	var walked := 0
	var spoiled := false
	for nm: String in plan["squares"]:
		var k := Vector2i(int(plan["squares"][nm][0]), int(plan["squares"][nm][1]))
		squares[nm] = k
	var order: Array = squares.keys()
	for nm: String in order:
		if failed:
			break
		var k: Vector2i = squares[nm]
		var middle := Vector3(k.x * 100.0, 0, k.y * 100.0)
		me.global_position = main.ground(middle) + Vector3.UP * 40.0
		var t := 0.0
		while t < 90.0 and not range(9).all(func(n): return city.is_loaded(k + Vector2i(n % 3 - 1, n / 3 - 1))):
			await get_tree().create_timer(0.5).timeout
			me.global_position = main.ground(middle) + Vector3.UP * 40.0
			t += 0.5
		await get_tree().create_timer(1.0).timeout
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "F0 %s was not built" % nm)
			continue
		main.apply_light(23.0)
		_check_streets(k, root)
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		var holds: int = scene.get_meta("holds", 0)
		var model := {}                               # building -> its model, from the square's own scene: a square put back from the kept city has no file names (core/baked.gd)
		for n in scene.find_children("*", "Node3D", true, false):
			if n.has_meta("about"):
				model[str(n.name)] = n.scene_file_path.get_file().get_basename()
		scene.free()
		var built: Array = (root as Node).find_children("*", "Node3D", true, false).filter(func(n): return n.has_meta("about"))
		if broke == "gone" and not built.is_empty() and not spoiled:
			spoiled = true
			built.pop_back()
		var holes := 0
		for x in range(-48, 49, 6):
			for z in range(-48, 49, 6):
				if _floor(main.ground(middle + Vector3(x, 0, z)) + Vector3.UP * 0.5) == -INF:
					holes += 1
		_say(built.size() == holds and holes == 0, "F0 %s: %d buildings stand (written with %d), %d holes in the ground" % [nm, built.size(), holds, holes])
		if nm == "oxgate_sixth_73_85":
			_say(model.get("CokeWorks") == "oxgate_coke_site_painted", "the fenced site stands on the old works")
			continue
		if nm == "oxgate_sixth_73_81":
			_say(model.get("Arena") == "oxgate_arena_painted", "Beepis Arena stands on Court")
			var rooms: Array = root.find_children("RoomLight*", "OmniLight3D", true, false)
			var on: Array = rooms.filter(func(lamp): return lamp.is_visible_in_tree() and lamp.light_energy > 0 and lamp.omni_range > 0)
			_say(on.size() == 12, "F8 %d of 12 hall and concourse lights on at 23:00" % on.size())
		var dark: Array = built.filter(func(b): return not NightGlass.painted(model.get(str(b.name), "")).has("lit") or not NightGlass.painted(model.get(str(b.name), "") + "_far").has("lit"))
		if not built.is_empty():
			_say(dark.is_empty(), "F5 %s: %d of %d painted buildings have windows to light, near and far%s" % [nm, built.size() - dark.size(), built.size(), "" if dark.is_empty() else "; dark: %s" % [dark.map(func(b): return "%s (%s)" % [b.name, model.get(str(b.name), "?")])]])
		if broke == "post" and nm == "oxgate_sixth_73_81":
			_block(Transform3D(Basis.IDENTITY, _land(-7306, 8059) + Vector3.UP), Vector3(0.4, 2, 0.4))
		await get_tree().physics_frame
		await get_tree().physics_frame
		for name: String in plan["people"]:
			var line: Array = plan["people"][name]
			var start := Vector2(line[0][0], line[0][1])
			if Vector2i(roundi(start.x / 100.0), roundi(start.y / 100.0)) != k:
				continue
			var end := Vector2(line[1][0], line[1][1])
			_walk_door(name, body, start, end)
			if name == "Locked survey gate":
				var inside := _land(-7350, 8543) + Vector3.UP
				var outside := _land(-7350, 8546) + Vector3.UP
				_say(_goes(body, Basis.IDENTITY, outside, inside) < 1.0, "F9 the gate bars the way into the works")
			walked += 1
		var car_box := BoxShape3D.new()
		car_box.size = Vector3(2.1, 2.2, 5.2)
		var met: Array = []
		var lines := 0
		for line: Array in plan["drives"]:
			var a := Vector2(line[0][0], line[0][1])
			var b := Vector2(line[1][0], line[1][1])
			if Vector2i(roundi((a.x + b.x) / 200.0), roundi((a.y + b.y) / 200.0)) != k:
				continue
			lines += 1
			var basis := Basis.looking_at(Vector3(b.x - a.x, 0, b.y - a.y).normalized())
			var parts := ceili(a.distance_to(b) / 2.0)
			for i in parts:
				var p := _land(lerpf(a.x, b.x, float(i) / parts), lerpf(a.y, b.y, float(i) / parts))
				var q := _land(lerpf(a.x, b.x, float(i + 1) / parts), lerpf(a.y, b.y, float(i + 1) / parts))
				var y := maxf(p.y, q.y) + 1.45
				if _goes(car_box, basis, Vector3(p.x, y, p.z), Vector3(q.x, y, q.z)) < 1.0:
					met.append("(%.0f, %.0f) %s" % [q.x, q.z, _met(car_box, Vector3(q.x, y, q.z))])
		if lines > 0:
			_say(met.is_empty(), "F2 %s: a car's box goes along %d lanes and aisles%s" % [nm, lines, "" if met.is_empty() else "; in it %s" % "; ".join(met.slice(0, 3))])
	_say(walked == plan["people"].size(), "walked %d of %d approaches" % [walked, plan["people"].size()])
	me.set_physics_process(true)


## The ground shader takes the last slab over a point, then paints the road.
## At 50 m reach a manual pavement must cover the full strip back to the kerb.
func _check_streets(k: Vector2i, root: Node3D) -> void:
	var city: Node = main.city
	var block: Dictionary = city.cells[k]["block"]
	var look: Dictionary = city._ground_look(k, block)
	var lights := root.find_children("*", "OmniLight3D", true, false)
	for side in 4:
		if not city._side_has_road(k, side):
			continue
		var outward: Vector2 = SIDES[side]
		var across := Vector2(-outward.y, outward.x)
		var gap := false
		for metre in range(-43, 43):
			var point := outward * 41.0 + across * (metre + 0.5)
			var paved: bool = look["ring"] > 0.5 and look["lot_half"] <= 39.0
			if look["lot_half"] > 41.0:
				for i in int(look["rect_count"]):
					var r: Vector4 = look["rects"][i]
					if absf(point.x - r.x) < r.z and absf(point.y - r.y) < r.w:
						var colour: Color = look["rect_cols"][i]
						paved = colour.is_equal_approx(WALK)
			if broke == "gap" and k == Vector2i(-73, 81) and side == 2 and metre == 0:
				paved = false
			if not paved:
				gap = true
				break
		var lit := 0
		for light: OmniLight3D in lights:
			var pos := Vector2(light.position.x, light.position.z)
			if light.is_in_group("street_lights") and light.is_visible_in_tree() and light.light_energy > 0 and pos.dot(outward) >= 38.0:
				lit += 1
		if broke == "dark" and k == Vector2i(-73, 81) and side == 2:
			lit = 0
		_say(not gap, "F6 %s side %d: %s" % [k, side, "sidewalk gap" if gap else "continuous sidewalk"])
		_say(lit > 0, "F7 %s side %d: %d lit lamps at 23:00" % [k, side, lit])


func _walk_door(name: String, body: CapsuleShape3D, start: Vector2, end: Vector2) -> void:
	var count := ceili(start.distance_to(end) / PART)
	var p := start
	var floor_y := _floor(_land(p.x, p.y) + Vector3.UP * 0.5)
	var highest := 0.0
	for i in count:
		var q := start.lerp(end, float(i + 1) / count)
		var y := _near_floor(q.x, q.y, floor_y)
		if y == -INF or absf(y - floor_y) > STEP:
			_say(false, "F1 %s: uneven floor at %s" % [name, q])
			return
		highest = maxf(highest, absf(y - floor_y))
		var up := maxf(y, floor_y) + STEP + 0.75
		var target := Vector3(q.x, up, q.y)
		if _goes(body, Basis.IDENTITY, Vector3(p.x, up, p.y), target) < 1.0:
			_say(false, "F1 %s: in the way at %s, %s" % [name, q, _met(body, target)])
			return
		p = q
		floor_y = y
	_say(true, "F1 %s: %.1f m walked, highest step %.2f m" % [name, start.distance_to(end), highest])


func _on(line: PackedVector2Array, i: int, far: float) -> Vector2:
	while i + 1 < line.size():
		var d := line[i].distance_to(line[i + 1])
		if d >= far:
			return line[i].move_toward(line[i + 1], far)
		far -= d
		i += 1
	return line[i]


## A real car driven a whole way, by the pedals and wheel a player has.
func _drive_car(nm: String, way: Array, paving: Array) -> void:
	var line := PackedVector2Array()
	for p: Array in way:
		line.append(Vector2(p[0], p[1]))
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
	var car: Node3D = main.spawn_entity({"id": "base:" + CAR, "xform": Transform3D(Basis(Vector3.UP, atan2(head.x, head.y)), at), "transient": true})
	await get_tree().create_timer(1.5).timeout
	me.global_position = car.global_position + side * 2.6
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.5).timeout
	if me.vehicle != car:
		_say(false, "F3 %s: nobody in the seat of the %s" % [nm, CAR])
		car.queue_free()
		return
	var def: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/vehicles/%s.json" % CAR))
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
	_say(bad.is_empty(), "F3 the %s %s: %d m, a wheel at most %.2f m off the paving%s" % [CAR, nm, line.size(), off, "" if bad.is_empty() else ": " + "; ".join(bad)])
	car.rpc_id(1, "request_exit")
	await get_tree().create_timer(1.0).timeout
	me.auto_drive = null
	car.queue_free()
