extends Node
## East 1. Drive two regular sedans from the service ramp into marked stalls.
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


## Steer the player's car through the points (world x, z), with auto_drive; true if it got to the last.
func steer_through(car: Node3D, points: Array, speed: float) -> bool:
	for i in points.size():
		var target: Vector3 = points[i]
		for tick in 60 * 40:
			await get_tree().physics_frame
			var local := car.to_local(Vector3(target.x, car.global_position.y, target.z))
			var angle := atan2(local.x, local.z)
			var dist := Vector2(local.x, local.z).length()
			var v: float = car.linear_velocity.length()
			var want := speed if i < points.size() - 1 else minf(speed, dist * 0.5)
			me.auto_drive = Vector3(clampf((want - v) * 0.5, 0, 0.7), clampf(angle * 1.6, -1, 1), clampf((v - want) * 0.6, 0, 1))
			if dist < (4.0 if i < points.size() - 1 else 2.0):
				break
			if tick == 60 * 40 - 1:
				print("BRPARK stuck going to ", target, " at ", car.global_position,
						" driver ",me.vehicle==car," health ", car.health, " speed ",v)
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


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	var city: Node = main.city
	for i in 80:
		me.global_position = Vector3(6760, 35, -5440)
		await get_tree().create_timer(0.5).timeout
		if city.idle() and city.ground_ready(Vector3(6788, 18, -5250)) and city.ground_ready(w(40, 90)):
			break
	await get_tree().create_timer(1.5).timeout
	var down := (Vector3(6767.4, 0, -5384.2) - Vector3(6760.9, 0, -5410.0)).normalized()
	# Follow the bends sampled in region.json (branches_lake_ramp).
	# Heading south, keep 1.5 m west of centre, clear of oncoming drivers.
	var ramp := [Vector3(6765.9, 0, -5384.2), Vector3(6769.9, 0, -5357.6),
			Vector3(6773.6, 0, -5331.0), Vector3(6776.8, 0, -5304.3),
			Vector3(6781.7, 0, -5278.0), Vector3(6785.9, 0, -5262)]
	var car := await new_car(Vector3(6759.4, 0, -5410.0), down)
	var p1 := ramp + [Vector3(6789, 0, -5245), w(70, 88.25), w(45.5, 88.10)]
	var ok1 := car != null and await steer_through(car, p1, 8.0) and await park(car, 37.625, 96.25, 17.5)
	print("BRPARK P1 ", ok1)
	var car2 := await new_car(Vector3(6759.4, 0, -5410.0), down)
	var p2 := ramp + [w(95, 72), w(80, 72), w(72, 72), w(70, 65.5), w(42, 65.5), w(32.5, 70.1), w(26.25, 70.3)]
	var ok2 := car2 != null and await steer_through(car2, p2, 6.0) and await park(car2, 18.375, 78.25, 21.0)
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
		me.auto_drive = Vector3(clampf((want-speed)*.63, 0, .65), steer, clampf((speed-want)*.63, 0, 1.0))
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
	var across := absf(delta.dot(X)) + 1.02*c + 2.19*s
	var along := absf(delta.dot(Z)) + 2.19*c + 1.02*s
	print("BRPARK bay ", u, ", ", v, " offset ", Vector3(delta.dot(X), delta.y, delta.dot(Z)),
			" extents ", Vector2(across, along), " health ", car.health, " speed ", car.linear_velocity.length())
	return me.vehicle == car and across < 1.325 and along < 2.70 and absf(delta.y) < .18 \
			and car.health == 300 and car.linear_velocity.length() < .15
