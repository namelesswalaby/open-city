extends "res://tools/oxgate_freight_row.gd"
## Oxgate's station quarter. The freight row's capsule, ground, lamp and night
## glass checks cover the walks, doors and platform arches. Drive a sedan east
## through the Mill Street junction to the end of Depot Street.
## --break=post puts a post at the hotel. --break=lane blocks Depot.
## --break=gone removes a building from the count.
## --break=lamps puts out the lot lights. --break=walk removes a pavement ring.

const PLAN := "res://tools/oxgate_station_quarter_routes.json"
const SITES := [Vector2i(-74, 76), Vector2i(-73, 76), Vector2i(-74, 77), Vector2i(-73, 77), Vector2i(-74, 78)]


func _say(ok: bool, what: String) -> void:
	print("OXGATE_STATION_QUARTER_GAME %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _verdict() -> void:
	print("OXGATE_STATION_QUARTER_GAME: %s" % ("PASS" if failed == 0 else "FAIL"))


func run() -> void:
	main = get_parent()
	# The city prints its bake report on exit. Give the verdict after that.
	main.tree_exited.connect(_verdict, CONNECT_ONE_SHOT)
	var listed: Array = main.map.get("cells", [])
	var plan = JSON.parse_string(FileAccess.get_file_as_string(PLAN)) if FileAccess.file_exists(PLAN) else null
	var planned: Dictionary = plan.get("squares", {}) if plan is Dictionary else {}
	_say(planned.size() == SITES.size(), "the routes cover all five squares")
	for k: Vector2i in SITES:
		var nm := "oxgate_station_%d_%d" % [-k.x, k.y]
		var at: Array = planned.get(nm, [])
		_say(at.size() == 2 and at[0] == k.x and at[1] == k.y, "route square %s" % nm)
		_say(listed.any(func(c): return c["block"] == "base:" + nm and c["at"][0] == k.x and c["at"][1] == k.y), "F0 %s at %s" % [nm, k])
	var depot: Array = main.map.get("ways", []).filter(func(w): return w["name"] == "depot_street")
	_say(depot.size() == 1 and depot[0]["run"] == [[-7450.0, 7650.0], [-7330.0, 7650.0]], "Depot Street from Mill to the forecourt")
	if failed != 0:
		get_tree().quit(1)
		return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	var city: Node = main.city
	for k: Vector2i in SITES:
		_say(city.cells.get(k, {}).get("block_id", "") == "base:oxgate_station_%d_%d" % [-k.x, k.y], "F0 loaded %s" % k)
	if failed == 0:
		if broke == "post":
			_block(Transform3D(Basis.IDENTITY, _land(-7404, 7670) + Vector3.UP), Vector3(0.4, 2, 0.4))
		if broke == "lane":
			_block(Transform3D(Basis.IDENTITY, _land(-7400, 7650) + Vector3.UP), Vector3(1, 2, 8))
		await _walk_all(plan)
		await _frontages(city)
		# The walker is held 40 m up during the sweeps. Set him down before
		# physics takes over, including when a made fault stops the drive.
		var me: Node3D = main.local_player()
		me.global_position = _land(-7378, 7641) + Vector3.UP * 0.3
		me.velocity = Vector3.ZERO
		if failed == 0:
			await _sedan(plan["trucks"].values()[0])
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	await main.quit_quietly(0 if failed == 0 else 1)


## The grid draws its pavement between 39 and 43 m from the square's centre.
## Depot and northern Mill have their own kerbs. Check the actual live lights,
## one square at a time, within the distance at which they cast light.
func _frontages(city: Node) -> void:
	Rules.set_value("base:time_of_day", 23.0)
	main.apply_light(23.0)
	var me: Node3D = main.local_player()
	for k: Vector2i in SITES:
		var cell: Dictionary = city.cells[k]
		var block: Dictionary = cell["block"]
		var mid := Vector2(k) * 100.0
		me.global_position = _land(mid.x, mid.y) + Vector3.UP * 40
		me.set_physics_process(false)
		city.refresh(true)
		await get_tree().physics_frame
		var surface: Dictionary = city._ground_look(k, block)
		if broke == "walk" and k == Vector2i(-74, 78):
			surface["lot_half"] = 50.0
		var ring: bool = surface["ring"] > 0.5 and surface["lot_half"] <= 39.0
		var lights: Array[Vector2] = []
		var root: Node = cell["root"]
		if root != null:
			for light in root.find_children("*", "OmniLight3D", true, false):
				if light.get_parent().name != "Lamps":
					continue
				if broke == "lamps":
					light.light_energy = 0
				if light.is_visible_in_tree() and light.light_energy > 0 and light.omni_range > 0:
					lights.append(Vector2(light.global_position.x, light.global_position.z) - mid)
		_say(city.lamps_lit and lights.size() == block.get("lamps", []).size() and not lights.is_empty(),
			"F6 %s at 23:00, %d of %d lamps lit" % [k, lights.size(), block.get("lamps", []).size()])
		for side in 4:
			if not city._side_has_road(k, side):
				continue
			var edge: Vector2 = [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN][side]
			_say(ring, "F7 %s grid sidewalk %s" % [k, edge])
			_say(lights.any(func(p): return p.dot(edge) >= 35 and p.dot(edge) <= 43),
				"F6 %s grid frontage %s" % [k, edge])
		if k.y <= 77:
			var sign_z := 1 if k.y == 76 else -1
			_say(lights.any(func(p): return p.y * sign_z >= 35 and p.y * sign_z <= 43), "F6 %s Depot frontage" % k)
			# The way's raised pavement runs from the junction to the end.
			# Sample the solid at the middle of its four-metre band.
			var gaps := []
			var start := -7425 if k.x == -74 else -7350
			var stop := -7350 if k.x == -74 else -7333
			for x in range(start, stop):
				var foot := _land(x, 7650 - sign_z * 9)
				if _near_floor(foot.x, foot.z, foot.y) < foot.y + 0.1:
					gaps.append(x)
			_say(gaps.is_empty(), "F7 %s Depot pavement, %d missing metres %s" % [k, gaps.size(), gaps.slice(0, 3)])
		if k == Vector2i(-74, 76):
			_say(lights.any(func(p): return p.x <= -35), "F6 Mill north of Depot")
	me.set_physics_process(true)


func _sedan(way: Array) -> void:
	var me: Node3D = main.local_player()
	var start := _land(way[0][0], way[0][1]) + Vector3.UP * 0.9
	me.global_position = start + Vector3.FORWARD * 2.6
	main.city.refresh(true)
	await get_tree().create_timer(2.0).timeout
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI / 2), start), "transient": true})
	await get_tree().create_timer(1.5).timeout
	me.global_position = car.global_position + Vector3.FORWARD * 2.6
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.5).timeout
	if me.vehicle != car:
		_say(false, "F3 nobody in the driver's seat")
		car.queue_free()
		return
	var health: float = car.health
	var far := 0.0
	var goal: float = way.back()[0]
	for frame in 60 * 60:
		var pos := car.global_position
		for side in [-0.8, 0.8]:
			for end in [-1.3, 1.3]:
				var wheel: Vector3 = car.global_transform * Vector3(side, 0, end)
				far = maxf(far, absf(wheel.z - 7650.0))
		if pos.x >= goal or far > 7.0 or car.health < health:
			break
		var aim := car.to_local(Vector3(pos.x + 5.0, pos.y, start.z))
		var speed: float = car.linear_velocity.length()
		me.auto_drive = Vector3(clampf((6.0 - speed) * 0.8, 0, 1), clampf(atan2(aim.x, aim.z) * 1.65, -1, 1), clampf((speed - 6.4) * 0.75, 0, 1))
		await get_tree().physics_frame
	me.auto_drive = Vector3(0, 0, 1)
	_say(car.global_position.x >= goal and far <= 7.0 and car.health >= health,
		"F3 sedan east on Depot, %.1f m to x %.1f, farthest wheel %.2f m from the middle, health %.0f of %.0f" % [car.global_position.x - start.x, car.global_position.x, far, car.health, health])
	car.rpc_id(1, "request_exit")
	await get_tree().create_timer(1.0).timeout
	me.auto_drive = null
	car.queue_free()
