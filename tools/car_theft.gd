extends Node
## A real walker, a real street and the traffic driver's own controls.
const People := preload("res://core/people.gd")
const Square := preload("res://core/square.gd")
const Made := preload("res://core/made_clock.gd")

var main: Node
var amb: Node
var cops: Node
var chases: Node
var theft: Node
var me: Node3D
var failed := 0
var args := OS.get_cmdline_user_args()
var clip := args.has("--carthief-clip")
var camera: Camera3D
var car: Node3D
var cruiser: Node3D
var walker: Node3D
var start := Vector3.ZERO
var forward := Vector3.ZERO
var calls := 0
var distance := 0.0
var heat := {}
var charges := {}
var clean := true
var stolen := 0
var gone := 0
var watching := false
var entry := Vector3.ZERO
var noticed := false
var chase_tick := 0
var gap := INF
var police_start := Vector3.ZERO
var clip_start := -1
var clip_end := -1
var both_in_frame := 0
var chase_frames := 0


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, line: String) -> void:
	print("CARTHIEF %s %s" % ["ok" if ok else "FAIL", line])
	if not ok:
		failed += 1


func _finish() -> void:
	print("CARTHIEF: PASS" if failed == 0 else "CARTHIEF: FAIL")
	main.quit_quietly(int(failed > 0))


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	amb = Hooks.get_node("base_ambient")
	cops = Hooks.get_node("base_police")
	chases = Hooks.get_node("base_chases")
	theft = Hooks.get_node_or_null("base_car_theft")
	if theft == null:
		_say(false, "T1 no theft script to send a walker to the door")
		_finish()
		return
	if not multiplayer.is_server():
		await _guest()
		return
	if args.has("--carthief-rate"):
		await _rate()
		_finish()
		return
	seed(157)
	Made.on = true
	Rules.set_value("base:time_of_day", 13.0)
	main.debug_menu.god[1] = true
	chases._next = 1e9
	chases.conf["lasts"] = [25, 25]
	chases.conf["arrest_share"] = 0.0
	theft.conf["chance"] = 1.0
	theft.wait = 1e9
	amb._timer = 1e9
	amb._owed = 0
	amb.stats["cars_wanted"] = 1
	amb._warmup = 0.0
	Hooks.get_node("base_buses").set_physics_process(false)
	if args.has("--carthief-guest"):
		while multiplayer.get_peers().is_empty():
			await get_tree().physics_frame
	await get_tree().create_timer(4.0).timeout
	for n in get_tree().get_nodes_in_group("npcs") + get_tree().get_nodes_in_group("vehicles"):
		if n.get_meta("data", {}).get("transient", false):
			n.queue_free()
	amb.walkers.clear()
	amb.cars.clear()
	amb.stats["cars_wanted"] = 16
	await get_tree().physics_frame
	watching = true
	heat = cops.heat.duplicate(true)
	charges = cops.ledger.duplicate(true)
	Hooks.on("police_chase", _chase)
	Hooks.on("vehicle_stolen", func(_info): stolen += 1)
	if not _street():
		_say(false, "T1 no clear street")
		_finish()
		return
	for test in ([2] if clip else [1, 2, 3, 4, 5, 6, 7]):
		await _case(test)
	_say(clean and stolen == (0 if clip else 1), "T5 heat and charges steady, player theft reports %d" % stolen)
	print("CARTHIEF worst_ms=%.3f" % (theft.worst_us / 1000.0))
	for made in Made.made:
		if made[0] == "base:sedan":
			print("SEDAN us=", made[1], " ", made[2])
	_finish()


func _physics_process(_delta: float) -> void:
	if not multiplayer.is_server() or not is_instance_valid(cops) or args.has("--carthief-rate"):
		return
	if is_instance_valid(cruiser) and is_instance_valid(car):
		var separation := cruiser.global_position.distance_to(car.global_position)
		gap = minf(gap, separation)
		if chase_tick % 60 == 0:
			print("CHASE s=%d gap=%.1f police=%s sedan=%s drove=%.1f siren=%s" % [chase_tick / 60, separation,
				cruiser.global_position, car.global_position, cruiser.global_position.distance_to(police_start), cruiser.siren])
		chase_tick += 1
	if watching and (cops.heat != heat or cops.ledger != charges):
		clean = false


func _chase(info: Dictionary) -> void:
	if info.quarry == car:
		calls += 1
		cruiser = info.vehicle
		police_start = cruiser.global_position
		chase_tick = 0
		gap = INF
		distance = car.global_position.distance_to(entry)


func _street() -> bool:
	var city: Node = main.city
	for seg in city.road_segments_near([me.global_position], 120.0):
		var a: Vector2i = seg[0]
		var b: Vector2i = seg[1]
		if city.is_way(a, b) or city.road_broken(a, b) or city.traffic_closed(a, b):
			continue
		var from: Vector3 = city.corner_pos(a)
		var to: Vector3 = city.corner_pos(b)
		if absf(from.y - to.y) > 0.5:
			continue
		forward = ((to - from) * Vector3(1, 0, 1)).normalized()
		var side := forward.cross(Vector3.UP)
		start = from.lerp(to, 0.3) + side * (Square.ROAD_HALF + 1.5)
		start.y = city.height(start.x, start.z)
		if not city.is_live(city.cell_of(start)) or not city.ground_ready(start):
			continue
		if not amb._space_is_clear(start, 10.0) or amb._in_view(main, start + forward * 5.0 - side * 2.6) != INF:
			continue
		var q := PhysicsRayQueryParameters3D.create(start + Vector3.UP, start + Vector3.UP + forward * 40.0)
		if not main.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
			continue
		print("CARTHIEF street ", start, " ", forward)
		return true
	return false


func _person(at: Vector3, pick: int) -> Node3D:
	var place: Vector3 = main.ground(Vector3(at.x, 0.95, at.z))
	var path := [place - forward * 12.0, place + forward * 20.0]
	return main.spawn_entity({"id": "base:pedestrian", "transient": true, "pick": pick, "nerve": 0.9,
		"xform": Transform3D(Basis.looking_at(-forward), place), "path": path, "path_i": 1})


func _wall(at: Vector3) -> StaticBody3D:
	var wall := StaticBody3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(4, 3, 0.4)
	var shape := CollisionShape3D.new()
	shape.shape = box
	wall.add_child(shape)
	add_child(wall)
	wall.global_transform = Transform3D(Basis.looking_at(-forward), at + Vector3.UP)
	return wall


func _case(test: int) -> void:
	var pick := 1
	while not People.traits(pick, 0.9, 0.5).has("opportunist") or Hooks.get_node("base_people").cast.has(pick):
		pick += 1
	walker = _person(start, pick)
	walker.mood_base = -15.0
	walker.mood = -15.0
	amb.walkers.append({"node": walker, "from": start, "age": 0.0, "who": 0})
	var witness: Node3D
	var wall: StaticBody3D
	if test in [2, 3]:
		witness = _person(start - forward * 8.0, pick + 1)
		witness.path = []
		if test == 3:
			wall = _wall(start - forward * 3.0)
	noticed = false
	calls = 0
	cruiser = null
	distance = 0.0
	theft.wait = 0.0
	await get_tree().physics_frame
	await get_tree().physics_frame
	car = theft.car
	if not is_instance_valid(car):
		_say(false, "T%d no sedan" % test)
	else:
		if test == 4:
			wall = _wall(start + forward * 2.0)
			await get_tree().physics_frame
		if test >= 5:
			await _cleanup(test)
		else:
			await _watch(test)
		if test == 2:
			_say(noticed, "T2 witness noticed=%s" % noticed)
			_say(gap < 20.0, "T2 closest police=%.1f m" % gap)
			for chase in chases.chases.duplicate():
				if chase.quarry == car:
					chases._forget(chase)
	var clear: bool = theft.car == null and theft.walker == null and amb.walkers.size() == (1 if test in [4, 5, 7] else 0)
	for n in get_tree().get_nodes_in_group("npcs"):
		clear = clear and n.breaking != "go_to"
	if test == 4 and me.vehicle == car:
		me._use(true)
		me.global_position = start - forward * 25.0 + Vector3.UP
		me.rotation.y = atan2(forward.x, forward.z)
	for n in [walker, witness, wall, car, cruiser]:
		if is_instance_valid(n):
			n.queue_free()
	amb.walkers.clear()
	await get_tree().physics_frame
	await get_tree().physics_frame
	_say(clear and amb.cars.is_empty() and chases.chases.is_empty(),
		"T6 case %d cleared" % test)


func _watch(test: int) -> void:
	var origin := car.global_position
	var reached := false
	gone = 0
	var driven := false
	var travel := 0.0
	var walked: float = walker.walked
	walker.tree_exited.connect(func(): gone += 1)
	if test == 4:
		me.global_position = car.global_position + forward * 2.5 + Vector3.UP
		me._get_in(car, false)
	for tick in (2100 if clip else 1200):
		await get_tree().physics_frame
		if not is_instance_valid(car):
			break
		if test == 2:
			for n in get_tree().get_nodes_in_group("npcs"):
				if n != walker and n.watching > 0.0 and n._watch_at.distance_to(theft.door) < 1.0:
					noticed = true
		if is_instance_valid(walker):
			reached = reached or walker.global_position.distance_to(theft.door) < 1.0
		elif not driven:
			entry = car.global_position
		driven = driven or (car.autopilot and chases._traffic_of(car) != null)
		travel = maxf(travel, car.global_position.distance_to(origin))
		if test == 4 and tick >= 180:
			break
		if clip:
			_frame(tick)
			if clip_end >= 0:
				break
		elif travel >= 30 and tick >= 540:
			break
	var left := reached and gone == 1 and driven and travel >= 30.0
	if clip:
		_say(clip_end - clip_start == 1499 and chase_frames > 0 and both_in_frame * 2 > chase_frames,
			"clip both cars in frame %d/%d" % [both_in_frame, chase_frames])
	var line := "door=%s gone=%d traffic=%s travel=%.1f chases=%d start=%.1f" % [reached, gone, driven, travel, calls, distance]
	match test:
		1: _say(left and calls == 0, "T1 " + line)
		2: _say(left and calls == 1 and distance >= 6 and is_instance_valid(cruiser) and cruiser.siren, "T2 " + line)
		3: _say(left and calls == 0, "T3 " + line)
		4: _say(is_instance_valid(car) and me.vehicle == car and car.driver_id == 1 and not car.autopilot and is_instance_valid(walker)
			and walker.breaking == "" and walker.walked > walked, "T4 player kept the car and the walker resumed, walked %.1f m" % [
				walker.walked - walked if is_instance_valid(walker) else 0.0])


func _cleanup(test: int) -> void:
	var origin := car.global_position
	var old := me.global_position
	if test == 5:
		walker.end_break()
		await get_tree().create_timer(59.0, false, true).timeout
		var parked: bool = is_instance_valid(car) and theft.car == car and not car.autopilot
		await get_tree().create_timer(2.0, false, true).timeout
		_say(parked and not is_instance_valid(car), "unused sedan through 59 s=%s gone by 61 s=%s" % [
			parked, not is_instance_valid(car)])
	elif test == 6:
		var drove := false
		for tick in 3600:
			await get_tree().physics_frame
			if not is_instance_valid(car):
				break
			if car.autopilot and chases._traffic_of(car) != null and car.global_position.distance_to(origin) >= 30.0:
				drove = true
				me.global_position = start - forward * 160.0 + Vector3.UP
				me.rotation.y = atan2(forward.x, forward.z)
		_say(drove and not is_instance_valid(car) and amb.cars.is_empty(), "traffic drove=%s gone=%s last=%s" % [
			drove, not is_instance_valid(car), amb.gone_log[-1] if not amb.gone_log.is_empty() else "none"])
		me.global_position = old
	else:
		var spot := origin - forward * 7.0
		var hitter: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(car.global_basis, spot), "transient": true})
		hitter.set_meta("spawned_by", 1)
		me.global_position = spot + Vector3.UP
		me._get_in(hitter, false)
		await get_tree().physics_frame
		hitter.linear_velocity = forward * 9.0
		var hit := false
		for tick in 120:
			await get_tree().physics_frame
			hit = hit or car._bumped_by == 1
		_say(hit and theft.car == null and not car.autopilot and is_instance_valid(walker) and walker.breaking == "",
			"player hit=%s released=%s" % [hit, theft.car == null])
		me._use(true)
		hitter.queue_free()
		me.global_position = old


func _guest() -> void:
	var saw_walk := false
	var saw_drive := false
	var saw_siren := false
	while main.in_game:
		for n in get_tree().get_nodes_in_group("npcs"):
			saw_walk = saw_walk or n.breaking == "go_to"
		for v in get_tree().get_nodes_in_group("vehicles"):
			saw_drive = saw_drive or (v.def_id == "base:sedan" and v.autopilot and v.linear_velocity.length() > 1.0)
			saw_siren = saw_siren or v.siren
		if saw_walk and saw_drive and saw_siren:
			break
		await get_tree().physics_frame
	_say(saw_walk and saw_drive and saw_siren, "guest walk=%s drive=%s siren=%s" % [saw_walk, saw_drive, saw_siren])
	_finish()


func _frame(tick: int) -> void:
	if camera == null:
		camera = Camera3D.new()
		add_child(camera)
		camera.make_current()
		main.hud.hide()
	var frame := Engine.get_process_frames()
	if clip_start < 0 and theft.looking > 0:
		clip_start = frame - 180
		print("CLIP START ", clip_start)
	if clip_start >= 0 and frame >= clip_start + 1499:
		clip_end = frame
		print("CLIP END ", clip_end)
	var target := car.global_position
	var side := forward.cross(Vector3.UP)
	if not is_instance_valid(cruiser):
		camera.global_position = target + side * 6.0 - forward * 4.0 + Vector3.UP * 2.5
		camera.look_at(target + side + Vector3.UP)
	else:
		var back := cruiser.global_position - target
		back.y = 0.0
		var span := back.length()
		var along := back.normalized()
		var center := target + back * 0.5
		camera.global_position = center - along * (span * 0.5 + 7.0) - along.cross(Vector3.UP) * 6.0 + Vector3.UP * (6.0 + span * 0.3)
		camera.look_at(center + Vector3.UP)
	if is_instance_valid(cruiser):
		chase_frames += 1
		if camera.is_position_in_frustum(target) and camera.is_position_in_frustum(cruiser.global_position):
			both_in_frame += 1


func _rate() -> void:
	var mode := "stand"
	var number := 157
	for arg in args:
		if arg.begins_with("--route="):
			mode = arg.get_slice("=", 1)
		if arg.begins_with("--seed="):
			number = int(arg.get_slice("=", 1))
	seed(number)
	var began := Time.get_ticks_msec()
	var route := _route(mode)
	var index := 0
	var traveled := 0.0
	var last := me.global_position
	var laps := 0
	for tick in 36000:
		await get_tree().physics_frame
		var at := me.global_position
		traveled += at.distance_to(last)
		last = at
		if mode == "stand":
			continue
		var goal: Vector3 = route[index]
		var to := (goal - at) * Vector3(1, 0, 1)
		if to.length() < (6.0 if mode == "drive" else 1.5):
			index = (index + 1) % route.size()
			if index == 0:
				laps += 1
			to = (route[index] - at) * Vector3(1, 0, 1)
		if mode == "walk":
			me.rotation.y = atan2(-to.x, -to.z)
			me.auto_move = true
		elif is_instance_valid(me.vehicle):
			var local: Vector3 = me.vehicle.global_basis.inverse() * to
			var turn := atan2(local.x, local.z)
			var speed: float = me.vehicle.linear_velocity.length()
			var want := 7.0 if absf(turn) < 0.35 else 4.0
			me.auto_drive = Vector3(clampf((want - speed) * 0.5, 0.0, 1.0), clampf(turn * 2.0, -1.0, 1.0),
				clampf((speed - want) * 0.5, 0.0, 1.0))
		if tick % 3600 == 3599:
			print("RATE minute=%d at=%s m=%.0f laps=%d %s" % [(tick + 1) / 3600, at, traveled, laps, theft.counts])
	print("CARTHIEF rate %s %d game_s=600 wall_s=%.1f m=%.0f laps=%d attempts=%d entries=%d chases=%d worst_ms=%.3f spawn_ms=%.3f %s" % [
		mode, number, (Time.get_ticks_msec() - began) / 1000.0, traveled, laps, theft.attempts, theft.entries,
		theft.sent, theft.worst_us / 1000.0, theft.spawn_us / 1000.0, theft.counts])
	print("RATE scans=%d missed polls %s" % [theft.scans, theft.samples])
	_say(mode == "stand" or laps > 0, "rate route " + mode)


func _route(mode: String) -> Array:
	var city: Node = main.city
	var cell: Vector2i = city.cell_of(me.global_position)
	var corners := [cell, cell + Vector2i.RIGHT, cell + Vector2i.ONE, cell + Vector2i.DOWN]
	var route := []
	var a: Vector3 = city.corner_pos(corners[0])
	var b: Vector3 = city.corner_pos(corners[1])
	var along := (b - a).normalized()
	var side := along.cross(Vector3.UP)
	if mode == "walk":
		var edge := side * (Square.ROAD_HALF + 2.0)
		route = [b - along * 12.0 + edge, a + along * 12.0 + edge]
		me.global_position = main.ground(route[1] + Vector3.UP)
	elif mode == "drive":
		for i in 4:
			var pt: Vector3 = city.corner_pos(corners[i])
			var dir: Vector3 = (city.corner_pos(corners[(i + 1) % 4]) - pt).normalized()
			var lane := dir.cross(Vector3.UP) * 2.5
			route.append(pt + dir * 8.0 + lane)
			route.append(city.corner_pos(corners[(i + 1) % 4]) - dir * 8.0 + lane)
		var spot := a.lerp(b, 0.3) + side * 2.5
		spot.y = city.height(spot.x, spot.z) + 0.1
		car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(-along), spot), "transient": true})
		me.global_position = spot + side * 2.0 + Vector3.UP
		car.set_meta("spawned_by", 1)
		me._get_in(car, false)
		route = route.slice(1) + [route[0]]
	print("RATE route ", mode, " ", me.global_position, " ", route)
	return route
