extends "res://tools/oxgate_freight_row.gd"
## Check: Oxgate University north of Station Street (tools/make_oxgate_stadium.py), in the real game on the squares the city builds:
##   F0 every square stands, with the buildings it was written with, on ground with no hole in it;
##   F1 a person walks Station Street's sidewalk, in at every door of the heating plant and the fieldhouse, under the
##      grandstand by each of its eight ways, round to the field at both its ends and into the parking lot: a capsule swept a
##      quarter metre at a time over the floor under it, no step higher than STEP;
##   F2 the army truck's box goes along the coal drive, the yard and the lot's aisles;
##   F3 a real army truck, somebody at its wheel, is driven in and out of the coal yard and through the lot;
##   F4 the player goes with the keys from the sidewalk under the grandstand, up a rear stair to the top, along it and down
##      an aisle between the seats;
##   F5 every painted building's windows are ready to light at night, close by and in its far version.
##   F6 the ground under the grandstand is level from end to end: no grass over its floor, and no gap under it;
##   F7 a ball meets each goalpost's crossbar;
##   F8 each goalpost stands behind its end line, and not in the field.
##     godot --headless --path . tools/oxgate_stadium.tscn -- --solo --map=base:region
## Ends with OXGATE_STADIUM_GAME: PASS or FAIL. To see it fail: --break=post (a post on the sidewalk, F1), --break=lane (a crate in
## the coal drive, F2 and F3), --break=gone (a building read as missing, F0), --break=stair (a box across the rear stair, F4).
## --only=walk or --only=drive for half of it; --only=small for F6, F7 and F8 (--break=slope, --break=bar must fail).

const WAYS := "res://tools/oxgate_stadium_routes.json"
const AISLE := -7011.03          # the middle of the stair aisle climbed, and of the one come down, 22.37 m east of it
const BACK := 7637.65            # along the back of the stand: the rear stair and the top walk


func _say(ok: bool, what: String) -> void:
	print("OXGATE_STADIUM_GAME %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only_part = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WAYS))
	if only_part != "drive":
		await _small()
	if only_part != "drive" and only_part != "small":
		if broke == "post":
			_block(Transform3D(Basis.IDENTITY, _land(-7000, 7641) + Vector3.UP), Vector3(0.3, 2, 0.3))
		if broke == "lane":
			_block(Transform3D(Basis.IDENTITY, _land(-7169, 7620) + Vector3.UP * 0.5), Vector3(1, 1, 1))
		await _walk_all(plan)
		await _stand()
	if only_part != "walk" and only_part != "small":
		for nm: String in plan["trucks"]:
			if broke == "lane" and only_part == "drive":
				_block(Transform3D(Basis.IDENTITY, _land(-7169, 7620) + Vector3.UP), Vector3(3, 2, 1))
			await _truck(nm, plan["trucks"][nm], plan["paving"])
	print("OXGATE_STADIUM_GAME: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var city: Node = main.city
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)


## The player, by the walking key, up the grandstand from Station Street and down between its seats.
func _small() -> void:
	var me: Node3D = main.local_player()
	var middle := Vector3(-6950, 0, 7600)
	var city: Node = main.city
	var waited := 0.0
	var squares := [Vector2i(-70, 76), Vector2i(-69, 76)]
	while waited < 90.0 and not squares.all(func(k): return city.is_loaded(k) and city.cells[k].get("root") != null):
		me.global_position = main.ground(middle) + Vector3.UP * 30.0
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
	await get_tree().create_timer(1.0).timeout
	if not squares.all(func(k): return city.is_loaded(k) and city.cells[k].get("root") != null):
		_say(false, "F6 the field's squares did not load in 90 s")
		return
	var found: Array = (city.cells[squares[1]]["root"] as Node).find_children("Grandstand*", "Node3D", true, false)
	if found.is_empty():
		_say(false, "F6 no grandstand")
		return
	var stand: Node3D = found[0]
	var low := INF
	var high := -INF
	for x in range(-7036, -6862, 3):
		for z: float in [7630.0, 7633.0, 7636.0]:
			var d: float = city.surface(x, z) + (0.12 * (x + 6950) / 87.0 if broke == "slope" else 0.0) - stand.global_position.y
			low = minf(low, d)
			high = maxf(high, d)
	# (its floor is drawn 7 cm above its foot)
	_say(high < 0.06 and low > -0.1, "F6 the ground under the grandstand is %.2f to %.2f m from its foot; its floor is 0.07 m up" % [low, high])
	var space := me.get_world_3d().direct_space_state
	for x: float in [-7004.85, -6895.15]:
		var bar: Vector3 = main.ground(Vector3(x, 0, 7588.4)) + Vector3.UP * 3.05
		var q := PhysicsRayQueryParameters3D.create(bar + Vector3(4, 0, 1.5), bar + Vector3(-4, 0, 1.5))
		if broke == "bar":                                     # (the made fault: a ball goes through both goals)
			for s: Vector2i in squares:
				for g: Node in (city.cells[s]["root"] as Node).find_children("*", "StaticBody3D", true, false):
					if "goalpost" in str(g.get_path()).to_lower() or "goalpost" in str(g.owner.scene_file_path if g.owner else ""):
						q.exclude += [(g as StaticBody3D).get_rid()]
		_say(not space.intersect_ray(q).is_empty(), "F7 the goalpost at %.0f: a ball meets its crossbar" % x)
		var out := signf(x + 6950.0)                         # (1.4 m behind the crossbar, off the field)
		var feet := main.ground(Vector3(x, 0, 7588.4)) as Vector3
		var post := PhysicsRayQueryParameters3D.create(feet + Vector3(out * 4, 1, 0), feet + Vector3(out * 0.5, 1, 0))
		var turned := PhysicsRayQueryParameters3D.create(feet + Vector3(-out * 4, 1, 0), feet + Vector3(-out * 0.5, 1, 0))
		_say(not space.intersect_ray(post).is_empty() and space.intersect_ray(turned).is_empty(), "F8 the goalpost at %.0f: its post stands behind the end line, and nothing stands in the field" % x)


func _stand() -> void:
	var me: Node3D = main.local_player()
	var way := [Vector2(AISLE, 7641), Vector2(AISLE, BACK), Vector2(AISLE + 8.7, BACK), Vector2(AISLE + 22.37, BACK), Vector2(AISLE + 22.37, 7628.8)]
	var foot := _land(way[0].x, way[0].y)
	me.global_position = foot + Vector3.UP * 0.3
	me.velocity = Vector3.ZERO
	var t := 0.0
	while t < 60.0 and not main.city.ground_ready(foot):
		await get_tree().create_timer(0.5).timeout
		t += 0.5
	await get_tree().create_timer(1.5).timeout
	if broke == "stair":
		_block(Transform3D(Basis.IDENTITY, Vector3(AISLE + 4.0, foot.y + 2.5, BACK)), Vector3(0.3, 5, 1.6))
	var got := 0
	var top := 0.0
	Input.action_press("move_fwd")
	for p: Vector2 in way.slice(1):
		var left := 60 * 20
		while left > 0 and Vector2(me.global_position.x, me.global_position.z).distance_to(p) > 0.3:
			var to := Vector3(p.x - me.global_position.x, 0, p.y - me.global_position.z)
			me.global_basis = Basis.looking_at(to.normalized())
			await get_tree().physics_frame
			top = maxf(top, me.global_position.y - foot.y)
			left -= 1
		if left == 0:
			break
		got += 1
	Input.action_release("move_fwd")
	await get_tree().create_timer(0.5).timeout
	var up := me.global_position.y - foot.y
	_say(got == way.size() - 1 and top > 5.0 and top < 6.2 and up > 0.2 and up < 1.6, "F4 the player went under the grandstand, up to its top and down an aisle by the keys: %d of %d turns, %.2f m at the highest, %.2f m up at the end, at (%.1f, %.1f)" % [got, way.size() - 1, top, up, me.global_position.x, me.global_position.z])
