extends "res://tools/oxgate_downtown.gd"
## Check: Eastfield Row (tools/make_eastfield_row.py) in the real game, on the square the city builds:
##   E1 every shop is walked into from its sidewalk: a person's own capsule goes in at the door, over a floor with no step higher than STEP;
##   E2 a pickup's box goes in off the south street, across the court and out to the north street, and back along the bays;
##   E3 each street tree stands on the ground with a trunk a body stops at.
##     godot --headless --path . tools/eastfield_walk.tscn -- --solo --map=base:region
## --break=shut (a pane across a door, E1), --break=post (a post in the way in, E2), --break=ghost (the trees' trunks not solid, E3) must FAIL.
## Ends with EASTFIELD_WALK: PASS or FAIL.

const AT := Vector2i(9, -3)
const DRIVES := [[[14, 47], [14, 0], [19, 0], [19, -47]], [[19, 0], [-20, 0]], [[14, 0], [30, 0]]]


func _tell(ok: bool, what: String) -> void:
	print("EASTFIELD_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var middle := Vector3(AT.x * 100.0, 0, AT.y * 100.0)
	var t := 0.0
	while t < 90.0 and not main.city.is_loaded(AT):
		main.local_player().global_position = main.ground(middle + Vector3(0, 0, -46)) + Vector3.UP * 0.5
		await get_tree().create_timer(0.5).timeout
		t += 0.5
	await get_tree().create_timer(2.0).timeout
	var root = main.city.cells.get(AT, {}).get("root")
	if root == null:
		_tell(false, "the square was not built")
	else:
		var shops: Array = (root as Node).find_children("Shop*", "Node3D", true, false).filter(func(n): return n.has_meta("front"))
		var trees: Array = (root as Node).find_children("Tree*", "Node3D", true, false).filter(func(n): return str(n.name).trim_prefix("Tree").is_valid_int())   # by name: a square brought back from the kept city has lost the file a model came from
		if broke == "shut" and not shops.is_empty():
			_block(shops[1].global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, float(shops[1].get_meta("front")) - 1.0)), Vector3(14, 4, 0.2))
		if broke == "post":
			_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3(14, 0, 30)) + Vector3.UP), Vector3(0.3, 2, 0.3))
		if broke == "ghost":
			for tree: Node in trees:
				for s: CollisionShape3D in tree.find_children("*", "CollisionShape3D", true, false):
					s.disabled = true
		for i in 3:
			await get_tree().physics_frame
		var shut: Array = []
		var least := INF
		var high := 0.0
		for s: Node3D in shops:
			var front: float = s.get_meta("front")
			var w := _way_in(s, _half(s), front)
			var u := _underfoot(s, w[0], front + 1.2, front - 3.0, front)
			if w[1] < 0.8 or u[0] > STEP or u[1] > 0.0:
				shut.append("%s %s (%.1f m wide, a step of %.2f m, %.2f m with no floor)" % [s.name, s.get_meta("about", ""), w[1], u[0], u[1]])
			else:
				least = minf(least, w[1])
				high = maxf(high, u[0])
		_tell(shops.size() == 13 and shut.is_empty(), "E1 %d of %d shops walked into, the narrowest way in %.1f m, the highest step %.2f m%s" % [shops.size() - shut.size(), shops.size(), least, high, "" if shut.is_empty() else "; shut: " + ", ".join(shut)])
		for line: Array in DRIVES:
			var met := _drive(middle, line)
			_tell(met.is_empty(), "E2 a pickup drives %s%s" % [line, "" if met.is_empty() else "; it meets " + ", ".join(met)])
		var wrong: Array = []
		var body := SphereShape3D.new()
		body.radius = 0.3
		for tree: Node3D in trees:
			var p := tree.global_position
			var land: float = main.ground(Vector3(p.x + 0.8, 0, p.z)).y
			if absf(p.y - land) > 0.25:
				wrong.append("%s at %s stands %.2f m off the ground (%.2f)" % [tree.name, p, p.y - land, land])
			if _goes(body, Basis.IDENTITY, p + Vector3(1.5, 1.2, 0), p + Vector3(-1.5, 1.2, 0)) >= 1.0:
				wrong.append("%s is walked through" % tree.name)
		_tell(trees.size() == 10 and wrong.is_empty(), "E3 %d trees%s" % [trees.size(), "" if wrong.is_empty() else "; " + ", ".join(wrong)])
	print("EASTFIELD_WALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)
