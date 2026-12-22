extends "res://tools/oxgate_downtown.gd"
## Check: Oxgate's works, glass and cereal, and the dark mills (tools/make_oxgate_works_west.py), in the real game on the squares the city builds:
##   W0 every square stands, with what it was written with, on ground with no hole in it, and each street beside it goes on or turns;
##   W1 every building that is open is walked into, at its front and at its back door: a person's own capsule, over a floor
##      with no step higher than STEP;
##   W2 there is nothing in the way for 3 m before each of those doors;
##   W4 a pickup drives each way in, yard and lane from end to end;
##   W5 every painted building's windows are ready to light at night, close by and in its far version.
##     godot --headless --path . tools/oxgate_works_west.tscn -- --solo --map=base:region      (--piece=glass, packing, cereal or mills for one of them)
## Ends with OXGATE_WORKS_WEST_WALK: PASS or FAIL. To see it fail: --break=shut (a pane across a door, W1), --break=path (a box
## before a door, W2), --break=post (a post in a way in, W4), --break=gone (a building read as missing, W0).


func _say(ok: bool, what: String) -> void:
	print("OXGATE_WORKS_WEST_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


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
		for of: String in ["glass", "packing", "cereal", "mills"]:
			if nm.begins_with("oxgate_%s_" % of) and piece in ["", of]:
				squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(not squares.is_empty(), "W0 %d squares on the map" % squares.size())
	me.set_physics_process(false)              # (held up over each square: he looks on, and does not fall)
	var todo := {"gone": true, "shut": true, "path": true, "post": true}      # each made fault is made once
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
			for side: String in ["front", "back", "left"].filter(func(n): return b.has_meta(n)):
				var at := Node3D.new()                      # the building as it is seen from that side
				b.add_child(at)
				if side == "back":
					at.rotation.y = PI
				if side == "left":
					at.rotation.y = -PI * 0.5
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
					var y := maxf(_floor(main.ground(p) + Vector3.UP * 0.5), _floor(main.ground(q) + Vector3.UP * 0.5)) + 1.2
					if _goes(body, Basis.IDENTITY, Vector3(p.x, y, p.z), Vector3(q.x, y, q.z)) < 1.0:
						blocked.append("%s's %s: %s" % [b.name, side, _met(body, Vector3(q.x, y, q.z))])
				at.free()
		if ways > 0:
			_say(shut.is_empty(), "W1 %s: %d doorways walked in at, the narrowest %.1f m, the highest step %.2f m%s" % [nm, ways - shut.size(), least, high, "" if shut.is_empty() else "; shut: %s" % "; ".join(shut)])
			_say(blocked.is_empty(), "W2 %s: the way to the door is clear at %d%s" % [nm, ways - shut.size() - blocked.size(), "" if blocked.is_empty() else "; not %s" % "; ".join(blocked)])
		for line: Array in drives:
			var met := _drive(middle, line)
			_say(met.is_empty(), "W4 %s: a pickup goes from %s to %s%s" % [nm, line[0], line[-1], "" if met.is_empty() else ": in it, %s" % "; ".join(met.slice(0, 3))])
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
	print("OXGATE_WORKS_WEST_WALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
