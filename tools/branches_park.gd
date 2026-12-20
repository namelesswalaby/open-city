extends Node
## East 1. Drive two sedans from the access ramp, or one from the ring into a marked stall.
## For the full route add --from-ring=P1 or --from-ring=P2. Use --rule=base:traffic=0
## to isolate the road geometry. Add --fixed-fps 60 before the scene for a faster headless run.
## godot --headless --path . tools/branches_park.tscn -- --solo --map=base:region --no-capture --weather=clear --seed=544
const O := Vector3(6679.303, 0.0, -5310.527)
const X := Vector3(0.985528318, 0.0, -0.169510871)
const Z := Vector3(0.169510871, 0.0, 0.985528318)
var main: Node
var me: Node


func _ready() -> void:
	Net.no_capture = true
	call_deferred("run")


func w(u: float, v: float, y := 0.0) -> Vector3:
	return O + X * u + Z * v + Vector3.UP * y


# The last stretch of the access road can have traffic turning across
# the entrance. Brake for a vehicle in the path, even at parking speeds.
# This probe only controls the test driver. A blocked lane still times out.
func vehicle_ahead(car: Node3D, speed: float) -> Node3D:
	var space := car.get_world_3d().direct_space_state
	var reach := 3.6 + speed * .35 + speed * speed / 8.0
	for side in [-.9, 0.0, .9]:
		var start := car.to_global(Vector3(side, .68, 1.8))
		var end := car.to_global(Vector3(side, .68, reach))
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(start, end,
				car.collision_mask, [car.get_rid()]))
		if not hit.is_empty() and hit.collider is VehicleBody3D:
			return hit.collider
	return null


## Drive through the world points, braking at the last one.
func steer_through(car: Node3D, points: Array, speed: float) -> bool:
	var last_lead := 0
	for i in points.size():
		var target: Vector3 = points[i]
		for tick in 60 * 40:
			await get_tree().physics_frame
			if me.vehicle != car or car.health < 300:
				print("BRPARK interrupted heading to ", target, " at ", car.global_position,
						" driver ", me.vehicle == car, " health ", car.health, " speed ", car.linear_velocity.length())
				for other in car.get_colliding_bodies():
					print("BRPARK contact ", other.get_path())
				for other in main.entities.get_children():
					if other is VehicleBody3D and other != car and car.global_position.distance_to(other.global_position) < 9:
						print("BRPARK nearby ", other.get_path(), " relative ", car.to_local(other.global_position))
				me.auto_drive = Vector3(0, 0, 1)
				return false
			var local := car.to_local(Vector3(target.x, car.global_position.y, target.z))
			var angle := atan2(local.x, local.z)
			var dist := Vector2(local.x, local.z).length()
			var v: float = car.linear_velocity.length()
			var want := speed if i < points.size() - 1 else minf(speed, dist * 0.5)
			var ahead := vehicle_ahead(car, v)
			if ahead != null:
				if ahead.get_instance_id() != last_lead:
					print("BRPARK yielding to ", ahead.get_path(), " at ", car.global_position)
					last_lead = ahead.get_instance_id()
				want = 0.0
			me.auto_drive = Vector3(clampf((want - v) * 0.5, 0, 0.7), clampf(angle * 1.6, -1, 1), clampf((v - want) * 0.6, 0, 1))
			if dist < (4.0 if i < points.size() - 1 else 2.0):
				break
			if tick == 60 * 40 - 1:
				print("BRPARK stuck going to ", target, " at ", car.global_position,
						" driver ", me.vehicle == car, " health ", car.health, " speed ", v)
				for other in car.get_colliding_bodies():
					print("BRPARK contact ", other.get_path())
				me.auto_drive = Vector3(0, 0, 1)
				return false
	me.auto_drive = Vector3(0, 0, 1)
	for t in 90:
		await get_tree().physics_frame
	return true


func new_car(at: Vector3, fwd: Vector3) -> Node3D:
	var g: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 80, at + Vector3.DOWN * 30))
	if g.is_empty():
		return null
	at.y = g.position.y + 0.9
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(fwd.x, fwd.z)), at), "transient": true})
	car.contact_monitor = true
	car.max_contacts_reported = maxi(car.max_contacts_reported, 10)
	await get_tree().create_timer(0.75).timeout
	if me.vehicle != null:
		me._use()
		await get_tree().create_timer(0.6).timeout
	me.global_position = car.global_position + fwd.cross(Vector3.UP) * 2.3
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.6).timeout
	return car if me.vehicle == car else null


## Keep one player and one physics body from the outside lane of the ring
## to a complete stop between the stripes. No moving either after boarding.
## Add --from-ring=P1 or --from-ring=P2 to the user arguments.
const FLAT := Vector3(1, 0, 1)


func road(n: String) -> Dictionary:
	for way: Dictionary in main.city.ways.list:
		if way.name == n:
			return way
	return {}


# A closed way repeats its first key at the end. Always travel in the
# posted direction, including a crossing of that seam at the town turn.
func round_legs(circle: Dictionary, entry: Vector2i, destination: Vector2i) -> Array:
	var start: int = circle.keys.find(entry)
	var end: int = circle.keys.find(destination)
	if not circle.closed or not circle.one_way or start < 0 or end < 0 or start == end:
		return []
	if start < end:
		return [[circle, start, end]]
	return [[circle, start, circle.keys.size() - 1], [circle, 0, end]]


func ring_route() -> Array:
	var path := []
	var ring := road("ring")
	var slip := road("ring_to_lake_road_1")
	var lake := road("lake_road")
	var fields := road("roundabout_lake_fields")
	var east := road("lake_road_east")
	var town := road("roundabout_lake_town")
	var link := road("lake_town_link")
	var service := road("damhead_service")
	var ramp := road("branches_lake_ramp")
	if [ring, slip, lake, fields, east, town, link, service, ramp].has({}):
		return []
	var exit_at: int = ring.keys.find(slip.keys[0])
	var lake_at: int = lake.keys.find(slip.keys[-1])
	var turn_at: int = service.keys.find(ramp.keys[0])
	var through := round_legs(fields, lake.keys[-1], east.keys[0])
	var left := round_legs(town, east.keys[-1], link.keys[-1])
	if exit_at < 0 or exit_at + 6 >= ring.keys.size() or lake_at < 0 or turn_at < 0 \
			or ramp.keys.size() < 4 or through.is_empty() or left.is_empty() or link.keys[0] != service.keys[-1]:
		return []
	var legs := [[ring, exit_at + 6, exit_at], [slip, 0, slip.keys.size() - 1],
			[lake, lake_at, lake.keys.size() - 1]]
	legs += through
	legs.append([east, 0, east.keys.size() - 1])
	legs += left
	legs += [[link, link.keys.size() - 1, 0], [service, service.keys.size() - 1, turn_at],
			[ramp, 0, ramp.keys.size() - 2]]
	for leg in legs:
		var way: Dictionary = leg[0]
		var direction := 1 if leg[1] < leg[2] else -1
		var offset: float = main.city.ways.lane_offset(way, 0)
		for i in range(leg[1], leg[2], direction):
			var a: Vector3 = main.city.corner_pos(way.keys[i])
			var b: Vector3 = main.city.corner_pos(way.keys[i + direction])
			var forward := ((b - a) * FLAT).normalized()
			var edge := forward.cross(Vector3.UP) * offset
			var start := a * FLAT + edge
			var end := b * FLAT + edge
			if path.is_empty():
				path.append([start, way.speed, way.name])
			else:
				# The slip starts outside the through lane and merges
				# into the near lane. Keep that offset at the fork.
				if way == slip and i == 0:
					# The drawn exit opens 32 m past the graph junction.
					# Follow the kerb lane to the end of its guardrail.
					var lane: Vector3 = (path[-1][0] - path[-2][0]).normalized()
					path.append([path[-1][0] + lane * 32, 14.0, way.name])
				else:
					path[-1][0] = path[-1][0].lerp(start, .5)
			path.append([end, way.speed, way.name])
	return path


func follow_road(car: Node3D, path: Array) -> bool:
	var distance := 0.0
	var last := car.global_position
	var peak := 0.0
	for i in range(1, path.size()):
		var a: Vector3 = path[i - 1][0]
		var b: Vector3 = path[i][0]
		var direction := (b - a).normalized()
		var turn := i + 1 < path.size() and direction.dot((path[i + 1][0] - b).normalized()) < .85
		var limit := minf(19.0, float(path[i][1]))
		if path[i][2] != path[i - 1][2] or i == 1 or i % 12 == 0:
			print("BRPARK leg ", path[i][2], " ", i, " m ", roundi(distance), " at ", car.global_position, " health ", car.health)
		for tick in 60 * 36:
			await get_tree().physics_frame
			if me.vehicle != car or car.health < 300 or last.distance_to(car.global_position) > 2.0 or tick == 60 * 36 - 1:
				print("BRPARK interrupted ", i, " ", path[i][2], " ", car.global_position, " health ", car.health, " m ", distance)
				for other in car.get_colliding_bodies():
					print("BRPARK contact ", other.get_path())
				me.auto_drive = Vector3(0, 0, 1)
				return false
			distance += (car.global_position - last).length()
			last = car.global_position
			var p := last * FLAT
			var t := clampf((p - a).dot(direction), 0.0, a.distance_to(b))
			var here := a + direction * t
			peak = maxf(peak, here.distance_to(p))
			if here.distance_to(p) > 6.0:
				print("BRPARK left approach ", i, " ", last, " road ", here)
				return false
			var left := here.distance_to(b)
			var v: float = car.linear_velocity.length()
			var lead := clampf(v * .67, 5.5, 14.0)
			if left < 1.5 or p.distance_to(b) < 2.0:
				break
			var aim := here + direction * minf(lead, left)
			if left < lead and i + 1 < path.size():
				aim += (path[i + 1][0] - b).normalized() * (lead - left)
			var local := car.to_local(aim + Vector3.UP * last.y)
			var angle := atan2(local.x, local.z)
			var next := 5.0 if turn else (float(path[i + 1][1]) if i + 1 < path.size() else 7.0)
			var want := minf(limit, sqrt(next * next + 5.5 * maxf(0, left - 7)))
			me.auto_drive = Vector3(clampf((want - v) * .47, 0, .75), clampf(angle * 1.8, -1, 1), clampf((v - want) * .53, 0, 1))
	print("BRPARK approach m ", distance, " peak offset ", peak, " at ", car.global_position)
	return true


func from_ring(upper: bool) -> bool:
	var path := ring_route()
	if path.is_empty():
		print("BRPARK missing through route")
		return false
	var start: Vector3 = path[0][0]
	var forward: Vector3 = (path[1][0] - start).normalized()
	me.global_position = start + Vector3.UP * 12
	main.city.refresh(true)
	for frame in 2400:
		if main.city.ground_ready(start):
			break
		await get_tree().physics_frame
	await get_tree().create_timer(1.5).timeout
	var car := await new_car(start, forward)
	if car == null or not await follow_road(car, path):
		return false
	return await finish_drive(car, upper)


func finish_drive(car: Node3D, upper: bool) -> bool:
	# The public road ends level with the apron. Continue with the same
	# car through the open P1 edge. The interior aisles aren't map roads.
	var queue := [w(96.4, 65.3)]
	if upper:
		queue += [w(95, 71.1), w(80, 70.4), w(75.3, 70.4), w(71, 64.5),
				w(42, 64.5), w(32.5, 70.1), w(26.25, 70.3)]
		return await steer_through(car, queue, 6.0) and await park(car, 18.375, 78.25, 21.0)
	queue += [w(96.3, 83.4), w(90.6, 88.25), w(70, 88.25), w(45.5, 88.1)]
	return await steer_through(car, queue, 7.0) and await park(car, 37.625, 96.25, 17.5)


func short_trip(upper: bool) -> bool:
	var path := ring_route()
	if path.is_empty():
		return false
	var first := path.size() - 1
	while first > 0 and path[first - 1][2] == "branches_lake_ramp":
		first -= 1
	var start: Vector3 = path[first][0]
	var forward: Vector3 = (path[first + 1][0] - start).normalized()
	var car := await new_car(start, forward)
	if car == null:
		return false
	var points := []
	for n in range(first + 1, path.size()):
		points.append(path[n][0])
	if not await steer_through(car, points, 7.0):
		return false
	return await finish_drive(car, upper)


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--from-ring="):
			var deck := arg.get_slice("=", 1)
			var passed := deck in ["P1", "P2"] and await from_ring(deck == "P2")
			print("BRPARK ring to ", deck)
			print("BRPARK: ", "PASS" if passed else "FAIL")
			main.quit_quietly()
			return
	var city: Node = main.city
	for i in 80:
		me.global_position = Vector3(6760, 35, -5440)
		await get_tree().create_timer(0.5).timeout
		if city.idle() and city.ground_ready(Vector3(6788, 18, -5250)) and city.ground_ready(w(40, 90)):
			break
	await get_tree().create_timer(1.5).timeout
	var ok1 := await short_trip(false)
	print("BRPARK P1 ", ok1)
	var ok2 := await short_trip(true)
	print("BRPARK P2 ", ok2)
	print("BRPARK: ", "PASS" if ok1 and ok2 else "FAIL")
	main.quit_quietly()


func park(car: Node3D, u: float, v: float, y: float) -> bool:
	# Approach heading west. Turn south, straighten, and brake a little
	# short of the centre so the front tyres are behind the wheel stop.
	var target := w(u, v - .21, y)
	for i in 60 * 16:
		await get_tree().physics_frame
		var diff := car.global_position - target
		var du := diff.dot(X)
		var left := -diff.dot(Z)
		var yaw := atan2(car.global_basis.z.dot(X), car.global_basis.z.dot(Z))
		var steer := clampf((-yaw - atan2(du, 3.0)) * 4.2, -1.0, 1.0)
		var want := clampf(left * .97, .55, 2.35)
		var speed: float = car.linear_velocity.length()
		if du > 4.13:
			steer = clampf((-PI / 2.0 - yaw) * 3.5, -1.0, 1.0)
		me.auto_drive = Vector3(clampf((want - speed) * .63, 0, .65), steer, clampf((speed - want) * .63, 0, 1.0))
		if left < .055:
			break
	me.auto_drive = Vector3(0, 0, 1)
	for i in 90:
		await get_tree().physics_frame
	# Project the full 2.04 x 4.379 m sedan (art/data/sedan.json) into
	# the bay axes. Keep inside both 100 mm stripes, allowing for yaw.
	var delta := car.global_position - w(u, v, y)
	var c := absf(car.global_basis.z.dot(Z))
	var s := absf(car.global_basis.z.dot(X))
	var across := absf(delta.dot(X)) + 1.02 * c + 2.19 * s
	var along := absf(delta.dot(Z)) + 2.19 * c + 1.02 * s
	print("BRPARK bay ", u, ", ", v, " offset ", Vector3(delta.dot(X), delta.y, delta.dot(Z)),
			" extents ", Vector2(across, along), " health ", car.health, " speed ", car.linear_velocity.length())
	return me.vehicle == car and across < 1.325 and along < 2.70 and absf(delta.y) < .18 \
			and car.health == 300 and car.linear_velocity.length() < .15
