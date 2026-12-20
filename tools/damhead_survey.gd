## Sample the final bed after works and roads. See check_damhead.py.
extends Node

const Hull := preload("res://core/buoyancy.gd")
const Square := preload("res://core/square.gd")


func _ready() -> void:
	var main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	var city = main.city
	var path := "user://damhead.csv"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--shore-file="):
			path = arg.trim_prefix("--shore-file=")
	var data := FileAccess.open(path, FileAccess.WRITE)
	var pins := FileAccess.open(path + ".pins", FileAccess.WRITE)
	if data == null or pins == null:
		print("DAMHEAD: FAIL could not write the survey")
		get_tree().quit(1)
		return
	var start := Time.get_ticks_msec()
	for x in range(5250, 8201, 5):
		var line := PackedStringArray()
		for z in range(-7200, -5399, 5):
			var y: float = city.height(x, z)
			var w: float = city.water_at(x, z)
			# Zero is the shore. Dry ground outside the lake cannot count as a pool.
			line.append("%.4f" % (y - 30.0 if w == 30.0 else maxf(0.001, y - 30.0)))
		data.store_line(",".join(line))
	data.close()
	print("DAMHEAD samples in ", Time.get_ticks_msec() - start, " ms")
	for x in range(6100, 6881, 5):
		for z in range(-5640, -5424, 5):
			pins.store_line("%d,%d,%.6f,%.1f" % [x, z, city.height(x, z), city.water_at(x, z)])
	pins.close()
	# Compare both terrain paths including the three extra points on every
	# side of the board used for normals. Include neighbouring ungraded tiles.
	var wrong := 0
	var count := 0
	for k in [Vector2i(64,-55), Vector2i(65,-55), Vector2i(68,-56), Vector2i(60,-56),
			Vector2i(68,-57), Vector2i(75,-60), Vector2i(74,-62), Vector2i(79,-69),
			Vector2i(71,-56), Vector2i(56,-56), Vector2i(64,-67), Vector2i(68,-65)]:
		var job: Dictionary = city._heights_snap(k)
		Square._heights_job(job)
		var expected := PackedFloat32Array()
		var wide: int = job["wide"]
		expected.resize(wide * wide)
		expected = city._height_rows(k, expected, wide, 0, wide)
		if job["out"] != expected:
			wrong += 1
			print("DAMHEAD worker differs in ", k)
		count += wide * wide
	print("DAMHEAD worker samples ", count)
	# A submerged hull, the swimming depth query and the map must agree.
	# The lake has no sealed rooms in the valley or on the launch channel.
	var probes := 0
	for x in range(5500, 8101, 20):
		for z in range(-7100, -5500, 20):
			var wet: bool = city.water_at(x, z) == 30.0 and city.height(x, z) < 30.0
			var hull := Hull.water(city, x, z, 29.9)
			var depth: float = city.water_depth_at(Vector3(x, 29.9, z))
			if (hull.x == 30.0) != wet or (depth > 0.0) != wet:
				wrong += 1
				if wrong < 6:
					print("DAMHEAD water differs at ", Vector2(x, z))
			probes += 1
	print("DAMHEAD hull and depth probes ", probes)
	for p in [Vector2(6767.7,-5580), Vector2(6205,-5458), Vector2(6296,-5464), Vector2(7540,-6031),
			Vector2(7500,-6000), Vector2(7500,-6100), Vector2(6500,-5500), Vector2(6400,-5500)]:
		print("DAMHEAD ", p, " ground=", city.height(p.x, p.y), " water=", city.water_at(p.x, p.y))
	print("DAMHEAD BED: ", "PASS" if wrong == 0 else "FAIL")
	if wrong:
		get_tree().quit(1)
	else:
		main.quit_quietly()
