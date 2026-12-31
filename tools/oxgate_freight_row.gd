extends "res://tools/oxgate_downtown.gd"
## Check: Oxgate's freight row (tools/make_oxgate_freight_row.py), in the real game on the squares the city builds:
##   F0 every square stands, with the buildings it was written with, on ground with no hole in it;
##   F1 a person walks Depot Street's sidewalk from Water Street to Mill Street, and in at every way in of the four buildings from
##      the pavement: a capsule swept a quarter metre at a time over the floor under it, no step higher than STEP;
##   F2 the army truck's box goes along every lane, aisle and yard;
##   F3 a real army truck, somebody at its wheel, is driven: in off Water Street, along the west lane and out to Depot; in and out of
##      the freight yard; along the east lane and through the yard. On the paving, meeting nothing, unhurt;
##   F4 the player goes up both stairs of the freight house with the keys, turns at the top and walks in at a freight door;
##   F5 every painted building's windows are ready to light at night, close by and in its far version.
##     godot --headless --path . tools/oxgate_freight_row.tscn -- --solo --map=base:region
## Ends with OXGATE_FREIGHT_ROW_GAME: PASS or FAIL. To see it fail: --break=post (a post on the sidewalk, F1), --break=lane (a crate in
## the west lane, F2 and F3), --break=gone (a building read as missing, F0), --break=treads (a step up
## tried at one distance only, as it was before the stairs were mended, F4). --only=walk or --only=drive for half of it.

const ROUTES := "res://tools/oxgate_freight_row_routes.json"
const TRUCK := "army_truck"
const PART := 0.25             # metres a person goes in one sweep: less than a stair is deep, so no two are taken as one

var only_part := ""


func _say(ok: bool, what: String) -> void:
	print("OXGATE_FREIGHT_ROW_GAME %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _land(x: float, z: float) -> Vector3:
	return main.ground(Vector3(x, 0, z))              # (y = 0: ground() adds the land's height to it)


## The floor near a height, for somebody who stands at it: a dock's steps, a room's floor. -INF for none within a step or so.
func _near_floor(x: float, z: float, y: float) -> float:
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, y + 0.6, z), Vector3(x, y - 0.6, z), FIXED))
	return hit["position"].y if hit.has("position") else -INF


func run() -> void:
	main = get_parent()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only_part = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROUTES))
	if only_part != "drive":
		await _walk_all(plan)
	if only_part != "drive":
		await _climb("south", [Vector2(-7567, 7580.5), Vector2(-7567, 7575.6), Vector2(-7568.6, 7575.8), Vector2(-7570, 7576.4), Vector2(-7581, 7576.4), Vector2(-7581, 7571)])
		await _climb("north", [Vector2(-7567, 7559.5), Vector2(-7567, 7564.4), Vector2(-7568.6, 7564.2), Vector2(-7570, 7563.6), Vector2(-7596, 7563.6), Vector2(-7596, 7569)])
	if only_part != "walk":
		for nm: String in plan["trucks"]:
			await _truck(nm, plan["trucks"][nm], plan["paving"])
	print("OXGATE_FREIGHT_ROW_GAME: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var city: Node = main.city
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)


func _walk_all(plan: Dictionary) -> void:
	var me: Node3D = main.local_player()
	var city: Node = main.city
	me.set_physics_process(false)                     # (held up over each square: he looks on, and does not fall)
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.4                                 # (its feet a step up, its head at 1.7 m)
	# Each way in pieces of half a metre; a piece belongs to the square its start lies in, and every one has to be gone.
	var ways := {}
	for nm: String in plan["people"]:
		var bits: Array = []
		var line: Array = plan["people"][nm]
		for n in line.size() - 1:
			var a := Vector2(line[n][0], line[n][1])
			var b := Vector2(line[n + 1][0], line[n + 1][1])
			var parts := maxi(1, ceili(a.distance_to(b) / PART))
			for i in parts:
				bits.append([a.lerp(b, float(i) / parts), a.lerp(b, float(i + 1) / parts)])
		ways[nm] = {"bits": bits, "at": 0, "y": INF, "step": 0.0, "bad": []}
	var spoiled := false
	for nm: String in plan["squares"]:
		var k := Vector2i(int(plan["squares"][nm][0]), int(plan["squares"][nm][1]))
		squares[nm] = k
	var order: Array = squares.keys()
	order.sort_custom(func(a, b): return squares[a].x < squares[b].x)      # (west to east, as the sidewalk is walked)
	for nm: String in order:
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
		var dark: Array = built.filter(func(b): return not NightGlass.painted(model.get(str(b.name), "")).has("lit") or not NightGlass.painted(model.get(str(b.name), "") + "_far").has("lit"))
		if not built.is_empty():
			_say(dark.is_empty(), "F5 %s: %d of %d painted buildings have windows to light, near and far%s" % [nm, built.size() - dark.size(), built.size(), "" if dark.is_empty() else "; dark: %s" % [dark.map(func(b): return "%s (%s)" % [b.name, model.get(str(b.name), "?")])]])
		if broke == "post" and k.x == -79:
			_block(Transform3D(Basis.IDENTITY, _land(-7912, 7641) + Vector3.UP), Vector3(0.3, 2, 0.3))
		if broke == "lane" and k.x == -79:
			_block(Transform3D(Basis.IDENTITY, _land(-7920, 7554) + Vector3.UP * 0.5), Vector3(1, 1, 1))
		await get_tree().physics_frame
		await get_tree().physics_frame
		for name: String in ways:
			var w: Dictionary = ways[name]
			while w["at"] < w["bits"].size():
				var p: Vector2 = w["bits"][w["at"]][0]
				var q: Vector2 = w["bits"][w["at"]][1]
				if roundi(p.x / 100.0) != k.x:
					break
				w["at"] += 1
				if w["y"] == INF:
					w["y"] = _floor(_land(p.x, p.y) + Vector3.UP * 0.5)
				var y := _near_floor(q.x, q.y, w["y"])
				if y == -INF:
					w["bad"].append("no floor at (%.1f, %.1f)" % [q.x, q.y])
					w["y"] = _floor(_land(q.x, q.y) + Vector3.UP * 0.5)
					continue
				w["step"] = maxf(w["step"], absf(y - w["y"]))
				if absf(y - w["y"]) > STEP:
					w["bad"].append("a step of %.2f m at (%.1f, %.1f)" % [absf(y - w["y"]), q.x, q.y])
				var up: float = maxf(y, w["y"]) + STEP + 0.75
				if _goes(body, Basis.IDENTITY, Vector3(p.x, up, p.y), Vector3(q.x, up, q.y)) < 1.0:
					w["bad"].append("in the way at (%.1f, %.1f), %s" % [q.x, q.y, _met(body, Vector3(q.x, up, q.y))])
				w["y"] = y
		var truck := BoxShape3D.new()
		truck.size = Vector3(2.1, 2.2, 5.2)
		var met: Array = []
		var lines := 0
		for line: Array in plan["drives"]:
			var a := Vector2(line[0][0], line[0][1])
			var b := Vector2(line[1][0], line[1][1])
			if roundi((a.x + b.x) / 200.0) != k.x:
				continue
			lines += 1
			var basis := Basis.looking_at(Vector3(b.x - a.x, 0, b.y - a.y).normalized())
			var parts := ceili(a.distance_to(b) / 2.0)
			for i in parts:
				var p := _land(lerpf(a.x, b.x, float(i) / parts), lerpf(a.y, b.y, float(i) / parts))
				var q := _land(lerpf(a.x, b.x, float(i + 1) / parts), lerpf(a.y, b.y, float(i + 1) / parts))
				var y := maxf(p.y, q.y) + 1.45
				if _goes(truck, basis, Vector3(p.x, y, p.z), Vector3(q.x, y, q.z)) < 1.0:
					met.append("(%.0f, %.0f) %s" % [q.x, q.z, _met(truck, Vector3(q.x, y, q.z))])
		if lines > 0:
			_say(met.is_empty(), "F2 %s: a truck's box goes along %d lanes and aisles%s" % [nm, lines, "" if met.is_empty() else "; in it %s" % "; ".join(met.slice(0, 3))])
	for name: String in ways:
		var w: Dictionary = ways[name]
		if w["at"] < w["bits"].size():
			w["bad"].append("only %d of its %d pieces were gone" % [w["at"], w["bits"].size()])
		_say(w["bad"].is_empty(), "F1 %s: %d m walked, the highest step %.2f m%s" % [name, roundi(w["bits"].size() * PART), w["step"], "" if w["bad"].is_empty() else "; %d faults: %s" % [w["bad"].size(), "; ".join(w["bad"].slice(0, 3))]])
	me.set_physics_process(true)


## The player, by the walking key, from the ground through these places; in the end on the shed's floor, 1.1 m up.
func _climb(nm: String, way: Array) -> void:
	var me: Node3D = main.local_player()
	me.step_far_only = broke == "treads"
	var foot := _land(way[0].x, way[0].y)
	me.global_position = foot + Vector3.UP * 0.3
	me.velocity = Vector3.ZERO
	var t := 0.0
	while t < 60.0 and not main.city.ground_ready(foot):
		await get_tree().create_timer(0.5).timeout
		t += 0.5
	await get_tree().create_timer(1.5).timeout
	var got := 0
	Input.action_press("move_fwd")
	for p: Vector2 in way.slice(1):
		var left := 60 * 20
		while left > 0 and Vector2(me.global_position.x, me.global_position.z).distance_to(p) > 0.3:
			var to := Vector3(p.x - me.global_position.x, 0, p.y - me.global_position.z)
			me.global_basis = Basis.looking_at(to.normalized())
			await get_tree().physics_frame
			left -= 1
		if left == 0:
			break
		got += 1
	Input.action_release("move_fwd")
	await get_tree().create_timer(0.5).timeout
	var up := me.global_position.y - foot.y
	_say(got == way.size() - 1 and up > 0.95 and up < 1.35, "F4 the player went up the %s stairs and in at a freight door by the keys: %d of %d turns, %.2f m up, at (%.1f, %.1f)" % [nm, got, way.size() - 1, up, me.global_position.x, me.global_position.z])


## The place on a line so far on from one of its points.
func _on(line: PackedVector2Array, i: int, far: float) -> Vector2:
	while i + 1 < line.size():
		var d := line[i].distance_to(line[i + 1])
		if d >= far:
			return line[i].move_toward(line[i + 1], far)
		far -= d
		i += 1
	return line[i]


## A real truck driven a whole way, by the pedals and wheel a player has.
func _truck(nm: String, way: Array, paving: Array) -> void:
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
	var car: Node3D = main.spawn_entity({"id": "base:" + TRUCK, "xform": Transform3D(Basis(Vector3.UP, atan2(head.x, head.y)), at), "transient": true})
	await get_tree().create_timer(1.5).timeout
	me.global_position = car.global_position + side * 2.6
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.5).timeout
	if me.vehicle != car:
		_say(false, "F3 %s: nobody in the seat of the %s" % [nm, TRUCK])
		car.queue_free()
		return
	if broke == "lane" and only_part == "drive":
		_block(Transform3D(Basis.IDENTITY, _land(-7920, 7554) + Vector3.UP), Vector3(3, 2, 1))
	var def: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/vehicles/%s.json" % TRUCK))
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
	_say(bad.is_empty(), "F3 the %s %s: %d m, a wheel at most %.2f m off the paving%s" % [TRUCK, nm, line.size(), off, "" if bad.is_empty() else ": " + "; ".join(bad)])
	car.rpc_id(1, "request_exit")
	await get_tree().create_timer(1.0).timeout
	me.auto_drive = null
	car.queue_free()
