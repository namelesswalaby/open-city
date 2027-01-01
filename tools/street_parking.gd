extends SceneTree
## Run with -s res://tools/street_parking.gd -- --host --map=base:region --seed=187 --time=12
## --parking-guest on both copies, with --join=127.0.0.1 on the guest.
## --parking-measure counts crossings and times scripts for two minutes of game time.

const CENTER := Vector3(-250, 0, -450)
const STEPS := preload("res://tools/step_systems.gd")
var args := OS.get_cmdline_user_args()
var main: Node
var city: Node
var me: Node3D
var net: Node
var way: Dictionary
var cells := {}
var expected := 0


func _initialize() -> void:
	change_scene_to_file("res://core/main.tscn")
	_run()


func _finish(reason := "") -> void:
	if reason.is_empty():
		print("STREET_PARKING: PASS")
	else:
		print("STREET_PARKING: FAIL ", reason)
	main.quit_quietly(int(not reason.is_empty()))


func _run() -> void:
	while current_scene == null or not current_scene.get("in_game") or current_scene.local_player() == null:
		await physics_frame
	main = current_scene
	city = main.city
	me = main.local_player()
	net = root.get_node("Net")
	for road in main.map.ways:
		if road.name == "circle":
			way = road
			break
	for bay in way.bays:
		cells[city.cell_of(Vector3(bay[0], 0, bay[1]))] = true
	expected = roundi(way.bays.size() * 0.6)
	if not main.multiplayer.is_server():
		await _guest()
		return
	if "--parking-guest" in args:
		while main.multiplayer.get_peers().is_empty():
			await physics_frame
		var peer: int = main.multiplayer.get_peers()[0]
		var player: Node = main.players.get_node(str(peer))
		player.teleport.rpc_id(peer, main.ground(CENTER + Vector3(1000, 1, 0)))
	var rules := root.get_node("Rules")
	rules.set_value("base:police", 0)
	if "--parking-measure" not in args:
		rules.set_value("base:traffic", 0)
		rules.set_value("base:pedestrians", 0)
	elif "--parking-empty" in args:
		var parking := root.get_node("Hooks/base_street_parking")
		parking.parking = parking.parking.duplicate()
		parking.parking.share = 0.0
		parking.by_cell.clear()
		parking.pending.clear()
	await _visit(CENTER, true)
	if "--parking-measure" in args:
		await _measure()
		return
	var first := _cars()
	var problem := _check(first)
	if problem.is_empty():
		problem = _check_clearance(first)
	if not problem.is_empty():
		_finish(problem)
		return
	var saved := _snapshot(first)
	await _visit(CENTER + Vector3(1000, 0, 0), false)
	if not _cars().is_empty():
		_finish("cars left after the squares slept")
		return
	await _visit(CENTER, true)
	var second := _cars()
	if _snapshot(second) != saved or not _check(second).is_empty():
		_finish("the cars changed on return")
		return
	if "--parking-guest" in args:
		var guest: Node = main.players.get_node(str(main.multiplayer.get_peers()[0]))
		var target: Node3D = second[0]
		var guest_bay: int = target.get_meta("data").bay
		guest.teleport.rpc_id(guest.name.to_int(), target.to_global(Vector3(1.3, 0.2, 0)))
		net.share("parking_target", guest_bay)
		net.share("parking_check", saved)
		while not main.multiplayer.get_peers().is_empty():
			await physics_frame
		if target.get_meta("data").get("transient", false):
			_finish("guest did not take bay %d" % guest_bay)
			return
		saved.erase(guest_bay)
		second.erase(target)
	await _drive(second, saved)


func _visit(place: Vector3, awake: bool) -> void:
	me.teleport.rpc_id(1, main.ground(place + Vector3.UP))
	await physics_frame
	city.refresh()
	for step in 1800:
		await physics_frame
		if cells.keys().all(func(k): return city.is_live(k) == awake):
			break
	if not cells.keys().all(func(k): return city.is_live(k) == awake):
		_finish("squares did not change state")
		return
	for step in 180:
		await physics_frame
	print("PARKING visit live=", cells.keys().filter(func(k): return city.is_live(k)), " cars=", _cars().size())


func _cars() -> Array:
	var cars := []
	for car in main.entities.get_children():
		if car.get_meta("data", {}).get("street_parking") == "circle" and not car.is_queued_for_deletion():
			cars.append(car)
	return cars


func _snapshot(cars: Array) -> Dictionary:
	var out := {}
	for car in cars:
		var data: Dictionary = car.get_meta("data")
		out[data.bay] = [car.def_id, data.color, data.xform]
	return out


func _check(cars: Array) -> String:
	if cars.size() != expected:
		return "expected %d parked cars, got %d" % [expected, cars.size()]
	var sides := {}
	var footprints := []
	var used := {}
	for car in cars:
		var index: int = car.get_meta("data").bay
		if index < 0 or index >= way.bays.size() or used.has(index):
			return "bad or repeated bay %d" % index
		used[index] = true
		var bay: Array = way.bays[index]
		sides[bay[3]] = sides.get(bay[3], 0) + 1
		var heading := deg_to_rad(bay[2])
		var forward := Vector2(sin(heading), cos(heading))
		var nose := Vector2(car.basis.z.x, car.basis.z.z).normalized()
		if absf(nose.angle_to(forward)) > deg_to_rad(2.1):
			return "wrong heading at bay %d" % index
		if not car.sleeping or car.freeze or car.driver_id != 0:
			return "bay %d is not asleep and available" % index
		if car.get_meta("data").get("fade_in", 0.0) != city.stream.get("things_fade", 0.0) or car.fade != 0.0:
			return "bay %d did not fade in with the square's things" % index
		var half: Vector3 = car.body_size * 0.5
		var shape := PackedVector2Array()
		for sign_pair in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var corner: Vector3 = car.to_global(Vector3(sign_pair.x * half.x, 0, sign_pair.y * half.z))
			var point := Vector2(corner.x, corner.z)
			var delta := point - Vector2(bay[0], bay[1])
			if absf(delta.dot(forward)) > 2.94 or absf(delta.cross(forward)) > way.parking / 2.0 - 0.06:
				return "over the paint at bay %d" % index
			if _lane_distance(point) < city.ways.lane_width(way) * way.lanes / 2.0:
				return "in a driving lane at bay %d" % index
			shape.append(point)
		for other in footprints:
			if not Geometry2D.intersect_polygons(shape, other).is_empty():
				return "overlap at bay %d" % index
		footprints.append(shape)
	print("PARKING sides=", sides, " bays=", used.keys())
	if sides.size() != 2:
		return "only one side occupied"
	return ""


func _check_clearance(cars: Array) -> String:
	var ambient := root.get_node("Hooks/base_ambient")
	var vehicles := get_nodes_in_group("vehicles")
	for car in cars:
		var pose: Transform3D = car.global_transform
		var side := pose.basis.x
		if way.bays[car.get_meta("data").bay][3] == "park":
			side = -side
		var lane := pose.origin + side * 3.0
		var at := lane - pose.basis.z * 10.0
		if vehicles.any(func(v): return v != car and v.global_position.distance_to(at) < 22.0):
			continue
		var beside := pose.origin + side * 10.0
		if vehicles.any(func(v): return v != car and v.global_position.distance_to(beside) < 22.0):
			continue
		if not ambient._space_is_clear(beside, 22.0):
			return "10 m blocked beside a car in its bay"
		car.global_position = lane
		var pushed: bool = ambient._space_is_clear(at, 22.0)
		car.global_transform = pose
		if pushed:
			return "10 m clear after a parked car was pushed into the lane"
		at = beside
		car.wrecked = true
		var wreck: bool = ambient._space_is_clear(at, 22.0)
		car.wrecked = false
		if wreck:
			return "10 m clear beside a wreck in its bay"
		car.riders[0] = 1
		var passenger: bool = ambient._space_is_clear(at, 22.0)
		car.riders[0] = 0
		if passenger:
			return "10 m clear beside a car with a passenger"
		car.driver_id = 1
		var taken: bool = ambient._space_is_clear(at, 22.0)
		car.driver_id = 0
		if taken:
			return "10 m clear beside a car with a driver"
		if ambient._space_is_clear(pose.origin + pose.basis.z * 6.0, 22.0):
			return "a bus could start 6 m from a parked car"
		print("PARKING 10 m clear in bay, blocked after a push, wreck, passenger or driver")
		return ""
	return "no isolated bay for the 10 m check"


func _lane_distance(point: Vector2) -> float:
	var best := INF
	for i in way.run.size():
		var a: Array = way.run[i - 1]
		var b: Array = way.run[i]
		var near := Geometry2D.get_closest_point_to_segment(point, Vector2(a[0], a[1]), Vector2(b[0], b[1]))
		best = minf(best, near.distance_to(point))
	return best


func _guest() -> void:
	while not net.shared.has("parking_check"):
		await physics_frame
	var saved: Dictionary = net.shared.parking_check
	for step in 600:
		await physics_frame
		var cars := _cars()
		if cars.size() != expected or _snapshot(cars) != saved:
			continue
		var matched := true
		for car in cars:
			var at: Transform3D = saved[car.get_meta("data").bay][2]
			if car.global_position.distance_to(at.origin) > 0.2 or car.basis.z.dot(at.basis.z) < 0.99:
				matched = false
		if matched:
			print("PARKING guest matched ", cars.size(), " cars")
			await _guest_take(cars)
			return
	_finish("guest saw different cars")


func _guest_take(cars: Array) -> void:
	for car in cars:
		if car.get_meta("data").bay != net.shared.parking_target:
			continue
		me._get_in(car, false)
		for step in 180:
			await physics_frame
			if car.driver_id == main.multiplayer.get_unique_id():
				car.request_exit.rpc_id(1)
				for tick in 180:
					await physics_frame
					if car.driver_id == 0:
						print("PARKING guest took bay ", net.shared.parking_target)
						_finish()
						return
				break
	_finish("guest could not get in and out")


func _drive(cars: Array, saved: Dictionary) -> void:
	# Take a car with open road ahead, clear of the next parked car.
	var car: Node3D = cars[0]
	for candidate in cars:
		var ahead: Vector3 = candidate.global_position + candidate.basis.z * 6.0
		if cars.all(func(other): return other == candidate or other.global_position.distance_to(ahead) > 6.0):
			car = candidate
			break
	var start: Vector3 = car.global_position
	var index: int = car.get_meta("data").bay
	me.global_position = car.to_global(Vector3(1.3, 0.2, 0))
	me._get_in(car, false)
	await physics_frame
	me.auto_drive = Vector3(1, 0, 0)
	for step in 300:
		await physics_frame
		if car.global_position.distance_to(start) > 6.0:
			break
	if car.driver_id != 1 or car.global_position.distance_to(start) <= 6.0:
		_finish("could not drive away from bay %d" % index)
		return
	me.auto_drive = Vector3(0, 0, 1)
	for step in 90:
		await physics_frame
	car.request_exit()
	me.auto_drive = null
	for step in 120:
		await physics_frame
	saved.erase(index)
	if _snapshot(_cars()) != saved or car.get_meta("data").get("transient", false):
		_finish("taken car lost or bay refilled")
		return
	print("PARKING drove from bay ", index, " distance=", car.global_position.distance_to(start))
	var stayed: Node3D = _cars()[0]
	var still: int = stayed.get_meta("data").bay
	var height := stayed.global_position.y
	me.global_position = stayed.to_global(Vector3(1.3, 0.2, 0))
	me._get_in(stayed, false)
	for step in 30:
		await physics_frame
	if stayed.driver_id != 1:
		_finish("could not get in at bay %d" % still)
		return
	stayed.request_exit()
	for step in 120:
		await physics_frame
	if stayed.driver_id != 0:
		_finish("could not get out at bay %d" % still)
		return
	await _visit(CENTER + Vector3(1000, 0, 0), false)
	await _visit(CENTER, true)
	var problem := _one_at(still, height)
	if not problem.is_empty():
		_finish(problem)
		return
	if "--parking-guest" in args:
		var guest_bay: int = net.shared.parking_target
		var guest_at: Array = way.bays[guest_bay]
		problem = _one_at(guest_bay, city.surface(guest_at[0], guest_at[1]))
		if not problem.is_empty():
			_finish(problem)
			return
	if not _at_bay(index).is_empty():
		_finish("driven-off bay %d filled on return" % index)
		return
	print("PARKING bay ", still, " kept one car at ", height, " m, bay ", index, " empty")
	await _new_day()


func _at_bay(index: int) -> Array:
	var bay: Array = way.bays[index]
	var center := Vector2(bay[0], bay[1])
	var forward := Vector2(sin(deg_to_rad(bay[2])), cos(deg_to_rad(bay[2])))
	var side := forward.orthogonal() * float(way.parking) * 0.5
	var end := forward * 3.0
	var marks := PackedVector2Array([center - end - side, center + end - side,
		center + end + side, center - end + side])
	var found := []
	for car in get_nodes_in_group("vehicles"):
		if not car.is_queued_for_deletion() and _gap(marks, _footprint(car)) == 0.0:
			found.append(car)
	return found


func _one_at(index: int, height: float) -> String:
	var found := _at_bay(index)
	var heights := found.map(func(car): return car.global_position.y)
	if found.size() != 1 or absf(heights[0] - height) > 0.1 or found[0].get_meta("data").get("transient", false):
		return "bay %d expected one kept car at %.2f m, got %d at %s" % [index, height, found.size(), heights]
	return ""


func _new_day() -> void:
	var index := 0
	while index < way.bays.size() and not _at_bay(index).is_empty():
		index += 1
	if index == way.bays.size():
		_finish("no empty bay for my car")
		return
	var bay: Array = way.bays[index]
	var at := Vector3(bay[0], city.surface(bay[0], bay[1]), bay[1])
	var pose := Transform3D(Basis(Vector3.UP, deg_to_rad(bay[2])), at)
	var own: Node3D = main.spawn_entity({"id": "base:sedan", "xform": pose})
	own.sleeping = true
	await _visit(CENTER + Vector3(1000, 0, 0), false)
	main.add_days(1)
	await _visit(CENTER, true)
	var problem := _one_at(index, at.y)
	if not problem.is_empty():
		_finish(problem)
		return
	print("PARKING day ", net.shared.day, " kept one car at bay ", index, " at ", at.y, " m")
	# Make sure the new day's plan really calls for a car here.
	_at_bay(index)[0].queue_free()
	await _visit(CENTER + Vector3(1000, 0, 0), false)
	await _visit(CENTER, true)
	if not _snapshot(_cars()).has(index):
		_finish("day %d did not select bay %d" % [net.shared.day, index])
		return
	print("PARKING day ", net.shared.day, " filled bay ", index, " once clear")
	_finish()


func _measure() -> void:
	seed(net.shared.seed.seed)
	var sys := STEPS.new()
	main.add_child(sys)
	var ambient := root.get_node("Hooks/base_ambient")
	var a := Vector2(way.run[0][0], way.run[0][1])
	var b := Vector2(way.run[1][0], way.run[1][1])
	var gate := (a + b) * 0.5
	var direction := (b - a).normalized()
	var previous := {}
	var passes := 0
	var started := 0          # traffic put out with a parked car within 22 m
	var least_gap := INF      # the least room between its sides and a parked car's, when put out
	var touching := 0
	for row in ambient.cars:
		if is_instance_valid(row.node):
			previous[row.node.get_instance_id()] = 0.0
	var parked := _cars().size()
	var times := []
	var band: int = sys.keys.find("ambient.gd")
	if band < 0:
		_finish("ambient.gd missing from step timer")
		return
	sys.reset()
	for step in 120 * Engine.physics_ticks_per_second:
		await physics_frame
		# The marks on either side of ambient's physics process have just run.
		if sys.steps > times.size():
			times.append(sys._t[band + 1] - sys._t[band])
		for row in ambient.cars:
			var car = row.node
			if not is_instance_valid(car):
				continue
			var delta := Vector2(car.position.x, car.position.z) - gate
			var along := delta.dot(direction)
			var id: int = car.get_instance_id()
			if not previous.has(id):
				if "--parking-break=touch" in args and touching == 0 and parked > 0:
					car.global_position = _cars()[0].global_position
				var mine := _footprint(car)
				var near := _cars().filter(func(c): return c.global_position.distance_to(car.global_position) < 22.0)
				started += 0 if near.is_empty() else 1
				for other in near:
					var gap := _gap(mine, _footprint(other))
					least_gap = minf(least_gap, gap)
					touching += 1 if gap <= 0.0 else 0
			if previous.get(id, along) < 0 and along >= 0 and absf(delta.cross(direction)) < 3.5:
				passes += 1
			previous[id] = along
	print("PARKING 120s parked=%d passes=%d steps=%d median_ms=%.3f longest_ms=%.3f odd=%d" % [
		parked, passes, sys.step_ms.size(), sys.median_ms(), sys.worst.ms, sys.odd])
	print("PARKING started beside parked cars=%d least_gap=%.2f m touching=%d nearest in a player's view=%.1f m" % [
		started, least_gap, touching, float(ambient.stats.get("nearest_car_spawn_seen", INF))])
	times.sort()
	print("PARKING ambient seed=%d parked=%d steps=%d median_ms=%.3f longest_ms=%.3f" % [
		net.shared.seed.seed, parked, times.size(), times[times.size() / 2] / 1000.0, times.back() / 1000.0])
	if touching > 0:
		_finish("traffic started touching parked cars %d times" % touching)
		return
	_finish()


func _footprint(car: Node3D) -> PackedVector2Array:
	var half: Vector3 = car.body_size * 0.5
	var out := PackedVector2Array()
	for corner in [Vector3(-half.x, 0, -half.z), Vector3(half.x, 0, -half.z), Vector3(half.x, 0, half.z), Vector3(-half.x, 0, half.z)]:
		var at := car.to_global(corner)
		out.append(Vector2(at.x, at.z))
	return out


func _gap(a: PackedVector2Array, b: PackedVector2Array) -> float:
	if not Geometry2D.intersect_polygons(a, b).is_empty():
		return 0.0
	var best := INF
	for pair in [[a, b], [b, a]]:
		for point in pair[0]:
			for i in 4:
				best = minf(best, point.distance_to(Geometry2D.get_closest_point_to_segment(point, pair[1][i], pair[1][(i + 1) % 4])))
	return best
