extends Node
## Development tool: how each vehicle stops.
##     -- --host --brakes        (needs no window)
## Every vehicle in turn is driven up to 10 m/s along a straight road and then braked as
## hard as it will go. Prints how long and how far the stop took, the slowing over the
## whole stop, and the last of it on its own: from half a metre a second to standing
## still (where the traffic script calls a car "stopped" and the car is in fact still
## rolling). Then the same with the brake half on. Ends with BRAKES: done.

const ROAD_Z := 53.5

var main: Node


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	var me: Node3D = main.local_player()
	var ids: Array = []
	for id: String in Mods.defs:
		if Mods.defs[id].has("engine_force"):
			ids.append(id)
	ids.sort()
	for id: String in ids:
		for pedal in [1.0, 0.5]:
			me.position = main.ground(Vector3(-40, 1.0, ROAD_Z - 7.0))
			await _wait(1.0)
			var where: Vector3 = main.ground(Vector3(-36, 0.6, ROAD_Z))
			main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
			await _wait(1.0)
			var car: Node3D = main.find_entity(id, where, 3.0)
			if car == null:
				print("BRAKES ", id, ": could not be spawned")
				continue
			me.pending_vehicle = car
			car.rpc_id(1, "request_enter")
			await _wait(0.8)
			var t := 0.0
			while car.linear_velocity.length() < 10.0 and t < 12.0:
				me.auto_drive = Vector3(1, _straight(car), 0)
				await get_tree().physics_frame
				t += get_physics_process_delta_time()
			var from: Vector3 = car.global_position
			var v0: float = car.linear_velocity.length()
			var took := 0.0
			var tail_from: Vector3 = from
			var tail_took := -1.0
			var tail_v := 0.0
			while took < 8.0:
				me.auto_drive = Vector3(0, _straight(car), pedal)
				await get_tree().physics_frame
				took += get_physics_process_delta_time()
				var v: float = (car.linear_velocity * Vector3(1, 0, 1)).length()
				if tail_took < 0.0 and v < 0.5:
					tail_took = took
					tail_from = car.global_position
					tail_v = v
				if v < 0.02:
					break
			var far: float = (car.global_position - from).length()
			print("BRAKES %s (%d kg, brake %s), pedal %.1f: from %.1f m/s stopped in %.2f s and %.2f m (%.1f m/s slower each second); the last of it, from %.2f m/s, took %.2f s and %.2f m" % [
				id, int(car.mass), Mods.defs[id].get("brake", "?"), pedal, v0, took, far, v0 / maxf(0.01, took), tail_v, took - tail_took, (car.global_position - tail_from).length()])
			me.auto_drive = null
			me._use()
			await _wait(0.6)
			main.rpc_id(1, "request_remove", str(car.name))
			await _wait(0.4)
	print("BRAKES: done")
	main.quit_quietly()


func _straight(car: Node3D) -> float:
	return clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
