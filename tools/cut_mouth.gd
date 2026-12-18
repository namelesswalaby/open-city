extends Node
## Item 602's guard: no cut wall stands in a junction's mouth (core/ways.gd MOUTH_CLEAR).
## At the Branches' lake-side ramp, where it leaves the Damhead service road, rays down across the service
## road find its ground and never a wall; then a sedan is driven along the service road over the junction,
## both ways, and must keep going unhurt.
##     godot --headless --path . tools/cut_mouth.tscn -- --solo --map=base:region --no-capture --weather=clear --rule=base:traffic=0
## Ends CUTMOUTH: PASS or FAIL. --mouth-break=walls puts the walls back in the mouth, and it must FAIL.
var failures := 0
var main: Node


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _check(ok: bool, label: String) -> void:
	print("CUTMOUTH ", "ok " if ok else "FAIL ", label)
	if not ok:
		failures += 1


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	var me: Node = main.local_player()
	var city: Node = main.city
	var junction := Vector3(6750.7, 34.1, -5434.9)
	for i in 80:
		me.global_position = junction + Vector3(0, 1.5, -20)
		await get_tree().create_timer(0.5).timeout
		if city.idle() and city.ground_ready(junction) and city.ground_ready(junction + Vector3(20, 0, 0)):
			break
	await get_tree().create_timer(1.0).timeout
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var along := Vector3(0.987, 0, 0.158)      # the service road's way here
	var across := Vector3(0.158, 0, -0.987)
	var walls := 0
	var samples := 0
	for s in range(-12, 13, 2):
		for k in range(-4, 5, 1):
			var q := junction + along * float(s) + across * float(k)
			var h: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, 60, q.z), Vector3(q.x, 0, q.z)))
			samples += 1
			if not h.is_empty() and String(h.collider.name) == "WayWalls":
				walls += 1
	if "--cutmouth-profile" in OS.get_cmdline_user_args():
		for k in [-2.0, 0.0, 2.0]:
			var row := "PROFILE across %+.0f:" % k
			for s in range(-40, 41, 1):
				var q: Vector3 = junction + along * (float(s) * 0.5) + across * float(k)
				var h: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, 60, q.z), Vector3(q.x, 0, q.z)))
				row += " %.2f%s" % [h.position.y if not h.is_empty() else NAN, "" if h.is_empty() or String(h.collider.name) == "Ground" else "[" + String(h.collider.name) + "]"]
			print(row)
	if "--cutmouth-profile" in OS.get_cmdline_user_args():
		var hc: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(junction.x, 60, junction.z), Vector3(junction.x, 0, junction.z)))
		if not hc.is_empty():
			var node: Node = hc.collider
			print("PROFILE at the junction: %.2f %s (%s), shape %s, owner chain:" % [hc.position.y, node.get_path(), node.get_class(), hc.shape])
			var up: Node = node
			for i in 5:
				if up == null:
					break
				print("PROFILE   ", up.name, " ", up.get_class(), " ", up.get_script().resource_path if up.get_script() else "", " meta ", up.get_meta_list())
				up = up.get_parent()
	_check(samples == 117 and walls == 0, "%d of %d points on the service road within 12 m of the junction under a cut's wall" % [walls, samples])
	me.global_position = junction + Vector3(0, 1.5, -20)      # (on the grass north of the road, out of the cars' way: standing in the junction, the player was what they hit)
	for dir in [1.0, -1.0]:
		var start: Vector3 = junction - along * 45.0 * dir
		var g: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(start + Vector3.UP * 30, start + Vector3.DOWN * 30))
		start.y = g.position.y + 0.9
		var fwd: Vector3 = along * dir
		var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(fwd.x, fwd.z)), start), "transient": true})
		car.autopilot = true
		await get_tree().create_timer(0.6).timeout
		var target: Vector3 = junction + along * 45.0 * dir
		var lowest := 0.0
		for tick in 60 * 20:
			await get_tree().physics_frame
			if not is_instance_valid(car):
				break
			var local := car.to_local(Vector3(target.x, car.global_position.y, target.z))
			var v: float = car.linear_velocity.length()
			car.in_throttle = clampf((9.0 - v) * 0.4, 0, 0.6)
			car.in_steer = clampf(atan2(local.x, local.z) * 1.5, -1, 1)
			car.in_brake = 0.0
			lowest = minf(lowest, car.linear_velocity.dot(fwd))
			if Vector2(local.x, local.z).length() < 5.0:
				break
		var alive := is_instance_valid(car)
		var gone: float = (car.global_position - start).dot(fwd) if alive else 0.0
		_check(alive and gone > 80.0 and car.health >= 300, "along the service road %s over the junction: %.0f m, health %d" % ["east" if dir > 0 else "west", gone, car.health if alive else -1])
		if alive:
			car.queue_free()
	print("CUTMOUTH: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 2)
