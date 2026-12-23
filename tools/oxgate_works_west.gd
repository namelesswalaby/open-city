extends "res://tools/oxgate_downtown.gd"
## Check: Oxgate's glass works, way out and hot end (tools/make_oxgate_works_west.py), in the real game on the squares the city builds:
##   W0 every square stands, with what it was written with, on ground with no hole in it, and each street beside it goes on or turns;
##   W1 every building that is open is walked into, at its front and at its back door: a person's own capsule, over a floor
##      with no step higher than STEP;
##   W2 there is nothing in the way for 3 m before each of those doors;
##   W4 a pickup drives each way in, yard and lane from end to end;
##   W5 every painted building's windows are ready to light at night, close by and in its far version.
##   W6 every way in a building lists ("doors": the halls' truck doors, the shed's open ends) is walked at its middle and near
##      both its sides, 3 m outside to 3 m in;
##   W7 every truck a square lists ("trucks") goes its whole way at its own size, back axle on the line and nose swinging out:
##      the sand truck round through the shed, the delivery truck under the bridge between the halls.
##   W8 the way the walkers go in each square, along its pavements and through the yard, is walked from end to end.
##     godot --headless --path . tools/oxgate_works_west.tscn -- --solo --map=base:region      (--piece=out or hot for one of them)
## Ends with OXGATE_WORKS_WEST_WALK: PASS or FAIL. To see it fail: --break=shut (a pane across a door, W1), --break=path (a box
## before a door, W2), --break=post (a post in a way in, W4), --break=side (a post at one side of a wide door, W6), --break=truck (a post in a truck's way, W7), --break=pavement (a post on a pavement, W8), --break=gone (a building read as missing, W0).


func _say(ok: bool, what: String) -> void:
	print("OXGATE_WORKS_WEST_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## The ground under a place in the world. (main.ground() adds a place's own height to it: a place that has one already would be looked for in the air.)
func _land(p: Vector3) -> Vector3:
	return main.ground(Vector3(p.x, 0, p.z))


## A shape taken along a straight way in steps no longer than half a metre: where it is stopped, or INF if it is not. (One long
## cast is felt for at a few places along it only, and a thin post between two of them is missed.)
func _stopped(shape: Shape3D, basis: Basis, a: Vector3, b: Vector3) -> Vector3:
	var parts := maxi(1, ceili(a.distance_to(b) * 2.0))
	for i in parts:
		if _goes(shape, basis, a.lerp(b, float(i) / parts), a.lerp(b, float(i + 1) / parts)) < 1.0:
			return a.lerp(b, float(i + 1) / parts)
	return Vector3.INF


## Every way in a building lists: [how many were walked, the highest step, what is wrong].
func _doors(b: Node3D, spoil: bool) -> Array:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.7
	var bad: Array = []
	var high := 0.0
	var walked := 0
	for d: Array in b.get_meta("doors"):
		var at := Node3D.new()                              # the building as it is seen from that side: its door ahead, down its own z
		b.add_child(at)
		at.rotation.y = {"s": 0.0, "n": PI, "e": PI * 0.5, "w": -PI * 0.5}[d[2]]
		var p: Vector3 = at.transform.basis.inverse() * Vector3(d[0], 0, d[1])
		if spoil and float(d[3]) > 4.0:
			spoil = false
			_block(at.global_transform * Transform3D(Basis.IDENTITY, Vector3(p.x + float(d[3]) * 0.5 - 0.5, 1.0, p.z)), Vector3(0.3, 2, 0.3))
			await get_tree().physics_frame
			await get_tree().physics_frame
			print("OXGATE_WORKS_WEST_WALK made fault: a post at ", at.global_transform * Vector3(p.x + float(d[3]) * 0.5 - 0.5, 1.0, p.z))
		for side: float in [0.0, -1.0, 1.0]:
			var x: float = p.x + side * (float(d[3]) * 0.5 - 0.5)
			var u := _underfoot(at, x, p.z + 3.0, p.z - 3.0, p.z)
			var from: Vector3 = at.global_transform * Vector3(x, 0, p.z + 3.0)
			var to: Vector3 = at.global_transform * Vector3(x, 0, p.z - 3.0)
			var y := maxf(maxf(_land(from).y, _land(to).y), maxf(_floor(from), _floor(to))) + 1.2
			high = maxf(high, u[0])
			if u[0] > STEP or u[1] > 0.0:
				bad.append("%s's door at (%.1f, %.1f): a step of %.2f m, %.2f m with no floor" % [b.name, d[0], d[1], u[0], u[1]])
			elif _stopped(body, Basis.IDENTITY, Vector3(from.x, y, from.z), Vector3(to.x, y, to.z)) != Vector3.INF:
				bad.append("%s's door at (%.1f, %.1f), %.1f m from its middle, is shut" % [b.name, d[0], d[1], side * (float(d[3]) * 0.5 - 0.5)])
		walked += 1
		at.free()
	return [walked, high, bad]


## A truck at its own size along its back axle's line, every half metre, its nose the way the line goes: [metres gone, what it meets].
func _truck(middle: Vector3, t: Dictionary) -> Array:
	var box := BoxShape3D.new()
	box.size = Vector3(t["wide"], float(t["high"]) - 0.35, t["long"])
	var slim := SphereShape3D.new()                        # (to name what it met: its box turned square would name things it never came near)
	slim.radius = float(t["long"]) * 0.5
	var met: Array = []
	var gone := 0.0
	var line: Array = t["line"]
	for n in line.size() - 1:
		var a := middle + Vector3(line[n][0], 0, line[n][1])
		var b := middle + Vector3(line[n + 1][0], 0, line[n + 1][1])
		var ahead := (b - a).normalized()
		var parts := maxi(1, ceili(a.distance_to(b) * 2.0))
		for i in parts:
			var axle := a.lerp(b, float(i) / parts)
			var mid := axle + ahead * (float(t["long"]) * 0.5 - float(t["tail"]))
			var y := -INF
			for k: float in [-0.5, 0.0, 0.5]:                # (its wheels are on the ground, wherever that is highest under it)
				y = maxf(y, main.ground(mid + ahead * float(t["long"]) * k).y)
			mid.y = y + 0.35 + box.size.y * 0.5
			if _goes(box, Basis.looking_at(ahead), mid, mid + ahead * 0.5) < 1.0 and met.size() < 4:
				met.append(_met(slim, mid))
		gone += a.distance_to(b)
	return [gone, met]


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
		if nm.begins_with("oxgate_glass_") and (piece == "" or (piece == "hot") == (int(c["at"][0]) >= -78)):
			squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(not squares.is_empty(), "W0 %d squares on the map" % squares.size())
	me.set_physics_process(false)              # (held up over each square: he looks on, and does not fall)
	var todo := {"gone": true, "shut": true, "path": true, "post": true, "side": true, "truck": true, "pavement": true}      # each made fault is made once
	var trucks_of := {}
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
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		var drives: Array = scene.get_meta("drives", [])
		var holds: int = scene.get_meta("holds", 0)
		trucks_of[nm] = scene.get_meta("trucks", [])
		var foot: Array = (scene.get("more") as Dictionary).get("paths", {}).get("pavement", [])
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
			for side in (["front", "back"] if b.has_meta("back") else ["front"]):
				var at := Node3D.new()                      # the building as it is seen from that side
				b.add_child(at)
				if side == "back":
					at.rotation.y = PI
				var front: float = b.get_meta(side)
				var deep: float = b.get_meta("deep")
				var w := _way_in(at, b.get_meta("half"), front, deep)
				var u := _underfoot(at, w[0], front + 1.2, front - deep, front)
				ways += 1
				if w[1] < 0.8 or u[0] > STEP or u[1] > 0.0:
					shut.append("%s's %s (at x %.1f, %.1f m wide, a step of %.2f m, %.2f m with no floor)" % [b.name, side, w[0], w[1], u[0], u[1]])
				else:
					least = minf(least, w[1])
					high = maxf(high, u[0])
					var p: Vector3 = at.global_transform * Vector3(w[0], 0, front + 3.6)
					var q: Vector3 = at.global_transform * Vector3(w[0], 0, front + 0.6)
					var y := maxf(_floor(_land(p) + Vector3.UP * 0.5), _floor(_land(q) + Vector3.UP * 0.5)) + 1.2
					if _goes(body, Basis.IDENTITY, Vector3(p.x, y, p.z), Vector3(q.x, y, q.z)) < 1.0:
						blocked.append("%s's %s: %s" % [b.name, side, _met(body, Vector3(q.x, y, q.z))])
				at.free()
		if ways > 0:
			_say(shut.is_empty(), "W1 %s: %d doorways walked in at, the narrowest %.1f m, the highest step %.2f m%s" % [nm, ways - shut.size(), least, high, "" if shut.is_empty() else "; shut: %s" % "; ".join(shut)])
			_say(blocked.is_empty(), "W2 %s: the way to the door is clear at %d%s" % [nm, ways - shut.size() - blocked.size(), "" if blocked.is_empty() else "; not %s" % "; ".join(blocked)])
		for line: Array in drives:
			var met := _drive(middle, line)
			_say(met.is_empty(), "W4 %s: a pickup goes from %s to %s%s" % [nm, line[0], line[-1], "" if met.is_empty() else ": in it, %s" % "; ".join(met.slice(0, 3))])
		var trucks: Array = trucks_of.get(nm, [])
		for b: Node3D in built.filter(func(n): return n.has_meta("doors")):
			var got: Array = await _doors(b, broke == "side" and todo.erase("side"))
			_say(got[2].is_empty() and got[0] > 0, "W6 %s: %s, %d ways in walked at the middle and both sides, the highest step %.2f m%s" % [nm, b.name, got[0], got[1], "" if got[2].is_empty() else "; %s" % "; ".join(got[2])])
		if foot.size() > 1:
			var person := CapsuleShape3D.new()
			person.radius = 0.3
			person.height = 1.7
			if broke == "pavement" and todo.erase("pavement"):
				_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3((foot[0][0] + foot[1][0]) * 0.5, 0, (foot[0][2] + foot[1][2]) * 0.5)) + Vector3.UP), Vector3(0.3, 2, 0.3))
				await get_tree().physics_frame
				await get_tree().physics_frame
			var met: Array = []
			var far := 0.0
			for n in foot.size() - 1:
				var a := Vector3(foot[n][0], 0, foot[n][2])
				var b := Vector3(foot[n + 1][0], 0, foot[n + 1][2])
				var parts := maxi(1, ceili(a.distance_to(b) * 2.0))
				for i in parts:
					var p: Vector3 = main.ground(middle + a.lerp(b, float(i) / parts))
					var q: Vector3 = main.ground(middle + a.lerp(b, float(i + 1) / parts))
					var y := maxf(p.y, q.y) + 1.2
					if met.size() < 3 and _goes(person, Basis.IDENTITY, Vector3(p.x, y, p.z), Vector3(q.x, y, q.z)) < 1.0:
						met.append(_met(person, Vector3(q.x, y, q.z)))
				far += a.distance_to(b)
			_say(met.is_empty() and far > 50.0, "W8 %s: the walkers' way is clear, %d m out and back%s" % [nm, far, "" if met.is_empty() else "; in it, %s" % "; ".join(met)])
		for lorry: Dictionary in trucks:
			if broke == "truck" and todo.erase("truck"):
				var q: Array = lorry["line"][lorry["line"].size() / 2]
				_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3(q[0], 0, q[1])) + Vector3.UP), Vector3(0.3, 2, 0.3))
				await get_tree().physics_frame
				await get_tree().physics_frame
			var got := _truck(middle, lorry)
			_say(got[1].is_empty() and got[0] > 20.0, "W7 %s: a truck the size of %s (%.1f by %.1f by %.1f m) goes %d m%s" % [nm, lorry["model"], lorry["long"], lorry["wide"], lorry["high"], got[0], "" if got[1].is_empty() else ": in it, %s" % "; ".join(got[1])])
		var dark: Array = []
		var lit := 0
		for b: Node3D in built:
			var model := b.scene_file_path.get_file().get_basename()
			if model.contains("_painted") and not model.contains("shed") and not model.contains("glass_warehouse"):      # (neither has a window: DARK in tools/make_painted_json.py)
				if NightGlass.painted(model).has("lit") and NightGlass.painted(model + "_far").has("lit"):
					lit += 1
				else:
					dark.append("%s (%s)" % [b.name, model])
		if lit + dark.size() > 0:
			_say(dark.is_empty(), "W5 %s: %d painted buildings with windows to light, near and far%s" % [nm, lit, "" if dark.is_empty() else "; dark: %s" % ", ".join(dark)])
	print("OXGATE_WORKS_WEST_WALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
