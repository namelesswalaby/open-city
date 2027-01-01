extends "res://tools/oxgate_downtown.gd"
## Check: Oxgate's works, glass and cereal, and the dark mills (tools/make_oxgate_cereal.py), in the real game on the squares the city builds:
##   W0 every square stands, with what it was written with, on ground with no hole in it, and each street beside it goes on or turns;
##   W1 every building that is open is walked into, at its front and at its back door: a person's own capsule, over a floor
##      with no step higher than STEP;
##   W2 there is nothing in the way for 3 m before each of those doors;
##   W4 a pickup drives each way in, yard and lane from end to end;
##   W6 a person walks the ways the squares list, from the sidewalk past every front door and round both courts of the mills;
##   W7 the game's longest truck (base:army_truck), somebody at its wheel, is driven by the pedals along each of ROUTES in
##      tools/make_oxgate_cereal.py: its wheels on the paving, meeting nothing solid, unhurt;
##   W5 every painted building's windows are ready to light at night, close by and in its far version.
##   W9 no ring of sidewalk runs through the boiler house's lots, with bays painted over it and cars parked on it (--break=ring: it must fail).
##   W8 Mill Street and Oat Street have every lamp post their squares were written with, lit at 23:00 (--break=lamps, --break=onelamp).
##      --break=lamps reads the street lights as out.
##     godot --headless --path . tools/oxgate_cereal.tscn -- --solo --map=base:region      (--piece=glass, packing, cereal, mill, mills or boilers for one of them; --piece=trucks: only W7)
## Ends with OXGATE_CEREAL_WALK: PASS or FAIL. To see it fail: --break=shut (a pane across a door, W1), --break=path (a box
## before a door, W2), --break=post (a post in a way in, W4), --break=gone (a building read as missing, W0),
## --break=arm (the works gate's arm down, W4), --break=walk (a post on the sidewalk, W6), --break=corner (a block in the truck's way out of its second corner, W7).

const ROUTES := "res://tools/oxgate_cereal_routes.json"
const TRUCK := "army_truck"


func _street_lights(root: Node3D, k: Vector2i, written: Array) -> void:
	var lamps := root.get_node_or_null("Lamps")
	var posts: Array[Vector3] = []
	var lights: Array[Vector3] = []
	if lamps:
		for child in lamps.get_children():
			if child is CollisionShape3D:
				posts.append(child.global_position)
			elif child is OmniLight3D and child.is_visible_in_tree() and child.light_energy > 0 and broke != "lamps":
				lights.append(child.global_position)
	for street in ["Mill Street", "Oat Street"]:
		var mill: bool = street == "Mill Street"
		if (mill and k.x != -74) or (not mill and k.y != 71):
			continue
		var count := 0
		for p in posts:
			var offset := p.x + 7450.0 if mill else p.z - 7050.0
			if offset < 7.0 or offset > 14.0:
				continue
			if lights.any(func(l: Vector3): return l.y > p.y and Vector2(l.x, l.z).distance_to(Vector2(p.x, p.z)) < 3.0):
				count += 1
		var due := 0
		for at: Vector3 in written:
			var off := k.x * 100.0 + at.x + 7450.0 if mill else k.y * 100.0 + at.z - 7050.0
			due += int(off >= 7.0 and off <= 14.0)
		count -= int(broke == "onelamp")
		_say(count > 0 and count == due, "W8 %s beside %s at 23:00: %d lit posts of the %d it was written with" % [street, k, count, due])


func _say(ok: bool, what: String) -> void:
	print("OXGATE_CEREAL_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## A person goes along a line of places (metres from a square's middle), every metre: what they meet, or where the floor steps.
func _stroll(middle: Vector3, line: Array) -> Array:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.7
	var met: Array = []
	var last := -INF
	for n in line.size() - 1:
		var a := Vector3(line[n][0], 0, line[n][1])
		var b := Vector3(line[n + 1][0], 0, line[n + 1][1])
		var parts := maxi(1, ceili(a.distance_to(b)))
		for i in parts + 1:
			var p: Vector3 = main.ground(middle + a.lerp(b, float(i) / parts))
			var y := _floor(p + Vector3.UP * 0.5)
			if y == -INF:
				met.append("no floor at (%.1f, %.1f)" % [p.x, p.z])
			elif last > -INF and absf(y - last) > STEP:
				met.append("a step of %.2f m at (%.1f, %.1f)" % [absf(y - last), p.x, p.z])
			last = y
			if i < parts:
				var q: Vector3 = main.ground(middle + a.lerp(b, float(i + 1) / parts))
				var high := maxf(p.y, q.y) + 1.2
				if _goes(body, Basis.IDENTITY, Vector3(p.x, high, p.z), Vector3(q.x, high, q.z)) < 1.0:
					met.append(_met(body, Vector3(q.x, high, q.z)))
	return met


## The point of a line a distance ahead of one of its points, run on straight past the end.
func _ahead(line: PackedVector2Array, i: int, far: float) -> Vector2:
	var left := far
	while i + 1 < line.size():
		var d := line[i].distance_to(line[i + 1])
		if d >= left:
			return line[i].move_toward(line[i + 1], left)
		left -= d
		i += 1
	return line[-1] + (line[-1] - line[-6]).normalized() * left


## The truck driven the whole length of a route by the pedals and wheel a player has. The squares are waited for as it comes to them.
func _route(nm: String, points: Array, paving: Array, block: bool) -> void:
	var line := PackedVector2Array()
	for p: Array in points:
		line.append(Vector2(p[0], p[1]))
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var head := (_ahead(line, 0, 4.0) - line[0]).normalized()
	var at: Vector3 = main.ground(Vector3(line[0].x, 0, line[0].y)) + Vector3.UP * 0.9
	var side := Vector3(head.y, 0, -head.x) * 2.6
	me.global_position = at + side
	city.refresh(true)
	var t := 0.0
	while t < 60.0 and not city.ground_ready(at):
		await get_tree().create_timer(0.5).timeout
		me.global_position = at + side
		t += 0.5
	await get_tree().create_timer(3.0).timeout
	me.set_physics_process(true)
	var car: Node3D = main.spawn_entity({"id": "base:" + TRUCK, "xform": Transform3D(Basis(Vector3.UP, atan2(head.x, head.y)), at), "transient": true})
	await get_tree().create_timer(1.5).timeout
	me.global_position = car.global_position + side
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.5).timeout
	if me.vehicle != car:
		_say(false, "W7 %s: nobody in the seat of the truck" % nm)
		car.queue_free()
		return
	if block:
		var q := line[line.size() / 2]
		_block(Transform3D(Basis.IDENTITY, main.ground(Vector3(q.x, 0, q.y)) + Vector3.UP), Vector3(6, 2, 6))
	var def: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/vehicles/%s.json" % TRUCK))
	var half := Vector2(float(def["track"]), float(def["wheel_base"])) * 0.5
	var box := BoxShape3D.new()
	box.size = Vector3(def["body"][0], 2.2, def["body"][2])
	var health: float = car.health
	var near := 0
	var off := 0.0
	var off_at := Vector2.ZERO
	var met := ""
	var still := 0
	var arrived := false
	for frame in 60 * 240:
		var here := Vector2(car.global_position.x, car.global_position.z)
		for i in range(near, mini(near + 12, line.size())):
			if line[i].distance_to(here) < line[near].distance_to(here):
				near = i
		if near >= line.size() - 2:
			arrived = true
			break
		var aim := _ahead(line, near, 5.0)
		var local := car.to_local(Vector3(aim.x, car.global_position.y, aim.y))
		var bend := absf(angle_difference((line[mini(near + 4, line.size() - 1)] - line[near]).angle(), (_ahead(line, mini(near + 24, line.size() - 1), 2.0) - line[mini(near + 24, line.size() - 1)]).angle()))
		var want := 2.6 if bend > 0.12 else 7.0            # (m/s: slow into a corner, as a driver goes)
		var speed: float = car.linear_velocity.length()
		me.auto_drive = Vector3(clampf((want - speed) * 0.8, 0.0, 1.0), clampf(atan2(local.x, local.z) * 1.65, -1.0, 1.0), clampf((speed - want - 0.4) * 0.75, 0.0, 1.0))
		await get_tree().physics_frame
		still = still + 1 if car.linear_velocity.length() < 0.3 and frame > 180 else 0
		if still > 240:
			break
		for sx: float in [-1.0, 1.0]:
			for sz: float in [-1.0, 1.0]:
				var w3: Vector3 = car.global_transform * Vector3(sx * half.x, 0, sz * half.y)
				var w := Vector2(w3.x, w3.z)
				var out := INF
				for r: Array in paving:
					if r.size() == 4:
						out = minf(out, w.distance_to(w.clamp(Vector2(r[0], r[1]), Vector2(r[2], r[3]))))
					else:                        # (a stretch of a public road: its two ends and half its width)
						out = minf(out, maxf(0.0, w.distance_to(Geometry2D.get_closest_point_to_segment(w, Vector2(r[0], r[1]), Vector2(r[2], r[3]))) - float(r[4])))
				if out > off:
					off = out
					off_at = w
		if met == "":
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = box
			q.collision_mask = FIXED
			q.exclude = [car.get_rid()]
			var c: Vector3 = car.global_position
			q.transform = Transform3D(Basis(Vector3.UP, car.global_rotation.y), Vector3(c.x, (main.ground(Vector3(c.x, 0, c.z)) as Vector3).y + 0.55 + box.size.y * 0.5, c.z))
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
	_say(bad.is_empty(), "W7 %s: the truck from (%.0f, %.0f) to (%.0f, %.0f), %d m, a wheel at most %.2f m off the paving%s" % [nm, line[0].x, line[0].y, line[-1].x, line[-1].y, line.size() / 2, off, "" if bad.is_empty() else ": " + "; ".join(bad)])
	car.rpc_id(1, "request_exit")
	await get_tree().create_timer(1.0).timeout
	me.auto_drive = null
	car.queue_free()
	await get_tree().create_timer(0.5).timeout
	me.set_physics_process(false)


func run() -> void:
	main = get_parent()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--piece="):
			piece = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		for of: String in ["glass", "packing", "cereal", "mill", "mills", "boilers"]:
			if nm.begins_with("oxgate_%s_" % of) and piece in ["", of]:
				squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(not squares.is_empty() or piece == "trucks", "W0 %d squares on the map" % squares.size())
	if piece == "boilers":
		for i in [-74, -73]:
			for j in range(71, 75):
				var expected := "oxgate_boilers_%d_%d" % [-i, j]
				_say(squares.get(expected) == Vector2i(i, j), "W0 %s at (%d, %d)" % [expected, i, j])
		_say(squares.size() == 8, "W0 exactly eight boiler squares")
		# The gate spans the yard road just across Mill Street.
		if not squares.is_empty():
			squares["oxgate_mills_75_72"] = Vector2i(-75, 72)
	me.set_physics_process(false)              # (held up over each square: he looks on, and does not fall)
	var todo := {"gone": true, "shut": true, "path": true, "post": true, "walk": true}      # each made fault is made once
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		var middle := Vector3(k.x * 100.0, 0, k.y * 100.0)
		me.global_position = main.ground(middle) + Vector3.UP * 40.0
		var t := 0.0
		while t < 90.0 and not (city.is_loaded(k) and range(9).all(func(n): return city.is_loaded(k + Vector2i(n % 3 - 1, n / 3 - 1)))):
			await get_tree().create_timer(0.5).timeout
			me.global_position = main.ground(middle) + Vector3.UP * 40.0
			t += 0.5
		await get_tree().create_timer(1.0).timeout
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "W0 %s was not built" % nm)
			continue
		if nm.begins_with("oxgate_boilers_"):
			main.apply_light(23.0)
			var as_written: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
			var spots: Array = [] if as_written.get_node_or_null("Lamps") == null else as_written.get_node("Lamps").get_children().map(func(l): return (l as Node3D).position)
			as_written.free()
			_street_lights(root, k, spots)
			var ring: bool = city.cells[k]["block"].get("pavement_ring", true) or broke == "ring"
			_say(not ring, "W9 %s: the game's own ring of sidewalk, 39 to 43 m from the middle, %s" % [nm, "runs through its lots" if ring else "is off"])
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		var drives: Array = scene.get_meta("drives", [])
		var holds: int = scene.get_meta("holds", 0)
		var strolls: Array = scene.get_meta("paths", [])
		scene.free()
		var built: Array = (root as Node).find_children("*", "Node3D", true, false).filter(func(n): return n.has_meta("about"))
		if broke == "gone" and not built.is_empty() and todo.erase("gone"):
			built.pop_back()
		var holes := 0
		for x in range(-48, 49, 6):
			for z in range(-48, 49, 6):
				if _floor(main.ground(middle + Vector3(x, 0, z)) + Vector3.UP * 0.5) == -INF:
					holes += 1
		var stops: Array = []
		for corner: Vector2i in [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]:
			if (city.roads.get(corner, []) as Array).size() == 1:
				stops.append(corner)
		_say(built.size() == holds and holes == 0 and stops.is_empty(), "W0 %s: %d buildings stand (written with %d), %d holes in the ground, streets that stop: %s" % [nm, built.size(), holds, holes, "none" if stops.is_empty() else str(stops)])
		var open: Array = built.filter(func(b): return b.has_meta("front"))
		if not open.is_empty():
			var b: Node3D = open[0]
			var front: float = b.get_meta("front")
			if broke == "shut" and todo.erase("shut"):
				_block(b.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, front - 1.0)), Vector3(19, 4, 0.2))
			if broke == "path" and todo.erase("path"):
				_block(b.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.0, front + 2.5)), Vector3(19, 2, 0.3))
		if broke == "post" and not drives.is_empty() and todo.erase("post"):
			var a: Array = drives[0]
			_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3((a[0][0] + a[1][0]) * 0.5, 0, (a[0][1] + a[1][1]) * 0.5)) + Vector3.UP), Vector3(0.3, 2, 0.3))
		if nm == "oxgate_mills_75_72" and piece == "boilers":
			var boom := root.find_child("boom", true, false) as Node3D
			_say(boom != null, "W0 the yard gate has its arm")
			if boom and broke == "arm":
				boom.basis = Basis.IDENTITY
		if broke == "walk" and not strolls.is_empty() and todo.erase("walk"):
			var a: Array = strolls[0]
			_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3((a[0][0] + a[1][0]) * 0.5, 0, (a[0][1] + a[1][1]) * 0.5)) + Vector3.UP), Vector3(0.2, 2, 0.2))
		await get_tree().physics_frame
		await get_tree().physics_frame
		var shut: Array = []
		var blocked: Array = []
		var least := INF
		var high := 0.0
		var ways := 0
		var body := CapsuleShape3D.new()
		body.radius = 0.3
		body.height = 1.7
		for b: Node3D in open:
			for side: String in ["front", "back", "left"].filter(func(n): return b.has_meta(n)):
				var at := Node3D.new()                      # the building as it is seen from that side
				b.add_child(at)
				if side == "back":
					at.rotation.y = PI
				if side == "left":
					at.rotation.y = -PI * 0.5
				if side == "front" and b.has_meta("door_x"):
					at.position.x = b.get_meta("door_x")
				var front: float = b.get_meta(side)
				var deep: float = b.get_meta("deep")
				var w := _way_in(at, 70.0 if side == "left" else float(b.get_meta("half")), front, deep)
				var u := _underfoot(at, w[0], front + 1.2, front - deep, front)
				ways += 1
				if w[1] < 0.8 or u[0] > STEP or u[1] > 0.0:
					shut.append("%s's %s (at x %.1f, %.1f m wide, a step of %.2f m, %.2f m with no floor)" % [b.name, side, w[0], w[1], u[0], u[1]])
				else:
					least = minf(least, w[1])
					high = maxf(high, u[0])
					var p: Vector3 = at.global_transform * Vector3(w[0], 0, front + 3.6)
					var q: Vector3 = at.global_transform * Vector3(w[0], 0, front + 0.6)
					var y := maxf(_floor(main.ground(Vector3(p.x, 0, p.z)) + Vector3.UP * 0.5), _floor(main.ground(Vector3(q.x, 0, q.z)) + Vector3.UP * 0.5)) + 1.2
					if _goes(body, Basis.IDENTITY, Vector3(p.x, y, p.z), Vector3(q.x, y, q.z)) < 1.0:
						blocked.append("%s's %s: %s" % [b.name, side, _met(body, Vector3(q.x, y, q.z))])
				at.free()
		if ways > 0:
			_say(shut.is_empty(), "W1 %s: %d doorways walked in at, the narrowest %.1f m, the highest step %.2f m%s" % [nm, ways - shut.size(), least, high, "" if shut.is_empty() else "; shut: %s" % "; ".join(shut)])
			_say(blocked.is_empty(), "W2 %s: the way to the door is clear at %d%s" % [nm, ways - shut.size() - blocked.size(), "" if blocked.is_empty() else "; not %s" % "; ".join(blocked)])
		for line: Array in drives:
			var met := _drive(middle, line)
			_say(met.is_empty(), "W4 %s: a pickup goes from %s to %s%s" % [nm, line[0], line[-1], "" if met.is_empty() else ": in it, %s" % "; ".join(met.slice(0, 3))])
		for line: Array in strolls:
			var met := _stroll(middle, line)
			_say(met.is_empty(), "W6 %s: a person walks from %s to %s%s" % [nm, line[0], line[-1], "" if met.is_empty() else ": in the way, %s" % "; ".join(met.slice(0, 3))])
		var dark: Array = []
		var lit := 0
		for b: Node3D in built:
			var model := b.scene_file_path.get_file().get_basename()
			if model.contains("_painted") and not ["shed", "glass_warehouse", "oxgate_silo", "_empty"].any(func(w): return model.contains(w)):
				if NightGlass.painted(model).has("lit") and NightGlass.painted(model + "_far").has("lit"):
					lit += 1
				else:
					dark.append("%s (%s)" % [b.name, model])
		if lit + dark.size() > 0:
			_say(dark.is_empty(), "W5 %s: %d painted buildings with windows to light, near and far%s" % [nm, lit, "" if dark.is_empty() else "; dark: %s" % ", ".join(dark)])
	if piece in ["", "mill", "mills", "trucks"]:
		var drawn: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROUTES))
		for nm: String in drawn["routes"]:
			await _route(nm, drawn["routes"][nm], drawn["paving"], broke == "corner" and nm == drawn["routes"].keys()[0])
	print("OXGATE_CEREAL_WALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
