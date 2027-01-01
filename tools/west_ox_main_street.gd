extends "res://tools/oxgate_freight_row.gd"
## Walk the actual sidewalks and shop floors on both peers. The host also drives a pickup.
## Run with --bake=off so the road builder records its paint and the pieces
## retain their scene_file_path. A kept square restores geometry from its cache.
## --west-ox-faults repeats the sweeps with each obstruction in turn.
## --break=post, door, room and lot put a solid in the way of the same sweeps.
## --break=dark hides the window masks. --break=paint removes a crossing from the check.
## --west-ox-frames times two stationary views after the loader settles.

const Daylight := preload("res://core/daylight.gd")
@export var corner: Vector2
@export var block: Vector2
@export var east: Vector2
@export var east_doors: Dictionary
@export var east_turn: Vector2
@export var east_radius: float
@export var doors: Dictionary
@export var approaches: Dictionary
@export var lanes: Array[float]
@export var walks: Dictionary
@export var turn_center: Vector2
@export var turn_radius: float
@export var garage: Vector2
@export var garage_start: Vector2


func _say(ok: bool, what: String) -> void:
	print("WEST_OX_MAIN %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _visit(at: Vector2) -> bool:
	var me: Node3D = main.local_player()
	var city: Node = main.city
	me.global_position = main.ground(Vector3(at.x, 1, at.y))
	me.velocity = Vector3.ZERO
	city.refresh(true)
	var k := Vector2i(roundi(at.x / 100), floori(at.y / 100))
	for i in 180:
		await get_tree().create_timer(0.5).timeout
		if range(9).all(func(n): return city.is_loaded(k + Vector2i(n % 3 - 1, n / 3 - 1))):
			await get_tree().create_timer(1.0).timeout
			return true
	return false


func _corner() -> void:
	var ways: RefCounted = main.city.ways
	if not await _visit(corner):
		_say(false, "bridge did not load")
		return
	var lines := {}
	for piece: Dictionary in ways.drawn:
		if piece.what != "line" or piece.name not in ["west_ox_bridge", "west_ox_main"]:
			continue
		for point: Vector3 in piece.points:
			if absf(point.x - corner.x) < 0.02:
				var offset := snappedf(point.z - corner.y, 0.01)
				if not lines.has(offset):
					lines[offset] = {}
				lines[offset][piece.name] = true
	for offset in [-0.2, 0.2]:
		_say(lines.get(offset, {}).size() == 2, "yellow line %.2f at bridge: %s" % [offset, lines])
	for side in [-1, 1]:
		var mid := corner + Vector2(0, side * 9)
		_walk("bridge sidewalk", mid - Vector2(12, 0), mid + Vector2(12, 0), true)


func _walk(label: String, start: Vector2, end: Vector2, sidewalk := false) -> void:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.4
	var steps := ceili(start.distance_to(end) / 0.2)
	var previous := Vector3.ZERO
	for i in steps + 1:
		var at := start.lerp(end, float(i) / steps)
		var ground := _land(at.x, at.y)
		var y := _floor(ground)
		if not is_finite(y) or (i > 0 and absf(y - previous.y) > STEP) or (sidewalk and y < ground.y + 0.08):
			_say(false, "%s floor at %s (%.3f above land)" % [label, at, y - ground.y])
			return
		var foot := Vector3(at.x, y, at.y)
		var from := previous if i > 0 else foot
		var lift := Vector3.UP * (1.01 + maxf(0.0, y - from.y))
		if _goes(body, Basis.IDENTITY, from + lift, foot + Vector3.UP * 1.01) < 1.0:
			_say(false, "%s blocked at %s" % [label, at])
			return
		previous = foot
	_say(true, label)


func _obstruction(at: Transform3D, size: Vector3) -> void:
	_block(at, size)
	main.get_child(-1).set_meta("west_ox_fault", true)


func _shops() -> void:
	var entries := east_doors if block == east else doors
	var found := {}
	for node: Node3D in get_tree().get_nodes_in_group("scene_pieces"):
		var model := node.scene_file_path.get_file().get_basename()
		if not model.begins_with("west_ox_") or model.ends_with("_far"):
			continue
		var at: Vector3 = node.global_position
		if absf(at.x - block.x) > 50 or absf(at.z - block.y) > 50:
			continue
		found[model] = int(found.get(model, 0)) + 1
		for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
			var bounds: AABB = mesh.global_transform * mesh.get_aabb()
			_say(bounds.end.z < block.y - 11 or bounds.position.z > block.y + 11, model + " clear of road and sidewalk")
		if entries.has(model) and model != "west_ox_homes_laundromat":
			var lit := false
			for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
				var mat := mesh.get_surface_override_material(0) as ShaderMaterial
				if mat != null and mat.get_shader_parameter("lit_mask") != null:
					lit = true
			if broke == "dark":
				lit = false
			_say(lit and NightGlass.painted(model + "_far").has("lit"), model + " painted windows")
		if not entries.has(model):
			continue
		var entry: Vector2 = entries[model]
		var door: Vector3 = node.to_global(Vector3(entry.x, 0, entry.y))
		if broke == "door" and model in ["west_ox_shops_diner", "west_ox_strip_hall"]:
			_obstruction(Transform3D(Basis.IDENTITY, door + Vector3.UP), Vector3(2, 2, 0.2))
			await get_tree().physics_frame
		var inside: Vector3 = node.to_global(Vector3(entry.x, 0, entry.y - 1.6))
		var outside := Vector2(door.x, block.y + signf(door.z - block.y) * 9)
		if model in ["west_ox_shotgun_house", "west_ox_doublewide"]:
			_walk(model + " in", outside, Vector2(inside.x, inside.z))
			_walk(model + " out", Vector2(inside.x, inside.z), outside)
			continue
		var path: Vector2 = block + walks[model]
		var corner_at := Vector2(path.x, outside.y)
		var distance := path.distance_to(corner_at) + corner_at.distance_to(outside) + outside.distance_to(Vector2(door.x, door.z))
		_say(distance <= 40, "%s parking %.1f m away" % [model, distance])
		_walk(model + " from parking", path, corner_at)
		_walk(model + " along sidewalk", corner_at, outside)
		var landing := BoxShape3D.new()
		landing.size = Vector3(1.2, 1.6, 1.6)
		var front: Vector3 = node.to_global(Vector3(entry.x, 1.05, entry.y + 1.0))
		if broke == "room" and model in ["west_ox_strip_market", "west_ox_strip_hall"]:
			_obstruction(Transform3D(Basis.IDENTITY, front), Vector3(1.4, 2, 1.4))
			await get_tree().physics_frame
		_say(_goes(landing, Basis.IDENTITY, front, front) == 1.0, model + " door clear")
		_walk(model + " in", outside, Vector2(inside.x, inside.z))
		_walk(model + " out", Vector2(inside.x, inside.z), outside)
		if model in ["west_ox_strip_market", "west_ox_strip_hall"] and broke.is_empty():
			await _walk_player(model, outside, Vector2(inside.x, inside.z))
		if model == "west_ox_strip_market":
			var outside_floor := _floor(door + node.basis.z * 0.3)
			var inside_floor := _floor(door - node.basis.z * 0.3)
			var step := inside_floor - outside_floor
			print("WEST_OX_MAIN market floor: outside %.3f, inside %.3f, model %.3f" % [outside_floor, inside_floor, door.y])
			_say(absf(step - 0.025) < 0.015, "market step %.3f m" % step)
			_light(node)
	var required := {}
	for name in entries:
		required[name] = 1
	if block == east:
		required["west_ox_corrugated_leanto"] = 1
	else:
		required["west_ox_strip_boarded"] = 1
		required["west_ox_street_pole_a"] = 2
		required["west_ox_street_sodium"] = 1
	_say(required.keys().all(func(name): return found.get(name) == required[name]), "block models %s" % found)
	for x in range(-45, 46, 5):
		for z in range(-45, 46, 5):
			var p := block + Vector2(x, z)
			if not is_finite(_floor(_land(p.x, p.y))):
				_say(false, "ground hole at %s" % p)



# Use the player's own step and movement, starting on the sidewalk.
func _walk_player(label: String, outside: Vector2, inside: Vector2) -> void:
	var me: Node3D = main.local_player()
	me.global_position = _land(outside.x, outside.y) + Vector3.UP * 0.3
	me.velocity = Vector3.ZERO
	me.set_physics_process(true)
	await get_tree().create_timer(0.7).timeout
	for destination: Vector2 in [inside, outside]:
		var direction := destination - Vector2(me.global_position.x, me.global_position.z)
		me.global_basis = Basis.looking_at(Vector3(direction.x, 0, direction.y).normalized())
		Input.action_press("move_fwd")
		var reached := false
		for frame in 360:
			await get_tree().physics_frame
			if Vector2(me.global_position.x, me.global_position.z).distance_to(destination) < 0.35:
				reached = true
				break
		Input.action_release("move_fwd")
		_say(reached, "%s player %s at %s" % [label, "in" if destination == inside else "out", me.global_position])
		if not reached:
			break
		await get_tree().create_timer(0.3).timeout
	me.set_physics_process(false)


func _light(shop: Node3D) -> void:
	var inside: MeshInstance3D = shop.find_child("inside", true, false)
	if inside == null:
		_say(false, "market has no inside")
		return
	var mat := inside.get_surface_override_material(0) as ShaderMaterial
	var night := 1.0 - Daylight.light(float(Rules.get_value("base:time_of_day", 13.0)), Daylight.curve(Mods.rules.get("base:time_of_day", {})))
	var lit := false
	if mat != null and mat.get_shader_parameter("lit_mask") != null:
		var share := float(mat.get_shader_parameter("lit_share"))
		var rooms: Array = NightGlass.painted("west_ox_strip_market").get("lit", {}).get("rooms", [])
		for i in rooms.size():
			lit = lit or NightGlass.window_lit(i + 1, inside.global_position, share, night)
	_say(night > 0.9 and lit, "market room at 23:00, night %.2f" % night)


func _pickup(label: String, start: Vector2, finish: Vector2, back: bool, turn := false) -> void:
	var me: Node3D = main.local_player()
	var direction := (finish - start).normalized()
	var at := _land(start.x, start.y) + Vector3.UP * 0.9
	var side := Vector3(direction.y, 0, -direction.x)
	me.global_position = at + side * 2.6
	var car: Node3D = main.spawn_entity({"id": "base:pickup", "xform": Transform3D(Basis(Vector3.UP, atan2(direction.x, direction.y)), at), "transient": true})
	await get_tree().create_timer(1.5).timeout
	me.global_position = car.global_position + side * 2.6
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(0.5).timeout
	if me.vehicle != car:
		_say(false, label + " could not enter pickup")
		car.queue_free()
		return
	var health: float = car.health
	var route := PackedVector2Array()
	if turn:
		var center := block + (east_turn if block == east else turn_center)
		var radius := east_radius if block == east else turn_radius
		var direction_x := signf(start.x - center.x)
		var entry := center - Vector2(0, radius)
		var lead := ceili(start.distance_to(entry))
		for i in lead:
			route.append(start.move_toward(entry, i))
		for i in 33:
			route.append(center + Vector2(-direction_x * sin(PI * i / 32), -cos(PI * i / 32)) * radius)
		for i in range(1, lead):
			route.append(center + Vector2(direction_x * i, radius))
		route.append(Vector2(start.x, center.y + radius))
	var near := 0
	var worst := 0.0
	var arrived := false
	for leg in (2 if back else 1):
		var sign := 1.0 if leg == 0 else -1.0
		var target := finish if leg == 0 else start
		arrived = false
		for frame in 60 * 45:
			var here := Vector2(car.global_position.x, car.global_position.z)
			if turn:
				while near + 1 < route.size() and here.distance_to(route[near + 1]) < here.distance_to(route[near]):
					near += 1
				var before := route[maxi(0, near - 1)]
				var after := route[mini(route.size() - 1, near + 1)]
				var closest := Geometry2D.get_closest_point_to_segment(here, before, after)
				worst = maxf(worst, here.distance_to(closest))
				if near >= route.size() - 2:
					arrived = car.global_basis.z.x * direction.x < -0.8 and car.linear_velocity.x * direction.x < 0
					break
				if worst > 2.0 or car.health < health:
					print("WEST_OX_MAIN turn at ", here - block, " aiming along ", route[near] - block, " heading ", car.global_basis.z)
					break
				var look := _on(route, near, 4.0)
				var aim_local := car.to_local(Vector3(look.x, car.global_position.y, look.y))
				var steer_to := clampf(atan2(aim_local.x, aim_local.z) * 3.0, -1.0, 1.0)
				var moving: float = car.linear_velocity.length()
				me.auto_drive = Vector3(clampf((2.8 - moving) * 0.8, 0.0, 1.0), steer_to, clampf(moving - 3.3, 0.0, 1.0))
				await get_tree().physics_frame
				continue
			var error := (here - start).cross(direction)
			worst = maxf(worst, absf(error))
			if (target - here).dot(direction) * sign < 0.8:
				arrived = true
				break
			if worst > 1.2 or car.health < health:
				break
			var speed: float = car.linear_velocity.dot(Vector3(direction.x, 0, direction.y)) * sign
			var aim := here + direction * (sign * 5.0) + Vector2(-direction.y, direction.x) * error
			var local := car.to_local(Vector3(aim.x, car.global_position.y, aim.y))
			var steer := atan2(local.x, absf(local.z)) * 1.65
			me.auto_drive = Vector3(sign * clampf((4.0 - speed) * 0.8, 0.0, 1.0), clampf(steer, -1.0, 1.0), clampf(speed - 4.5, 0.0, 1.0))
			await get_tree().physics_frame
		me.auto_drive = Vector3(0, 0, 1)
		await get_tree().create_timer(1.0).timeout
		if not arrived:
			break
	_say(arrived and worst <= (2.0 if turn else 1.2) and car.health >= health, "pickup %s at %s, departure %.2f m" % [label, car.global_position, worst])
	car.rpc_id(1, "request_exit")
	await get_tree().create_timer(1.0).timeout
	me.auto_drive = null
	car.queue_free()


func _street_lights() -> void:
	var counts := [0, 0]
	for lamp: OmniLight3D in get_tree().get_nodes_in_group("street_lights"):
		var pos := lamp.global_position
		if lamp.visible and lamp.light_energy > 0 and absf(pos.x - block.x) < 40 and absf(pos.z - block.y) < 15:
			counts[0 if pos.z < block.y else 1] += 1
	_say(counts[0] >= 3 and counts[1] >= 3, "street lamps lit north %d south %d" % counts)


func _parking() -> void:
	var routes := approaches
	if block == east:
		routes = {"hall": [Vector2(-50, east_turn.y - east_radius), east_turn - Vector2(0, east_radius)]}
	for name: String in routes:
		var route: Array = routes[name]
		var start: Vector2 = block + route[0]
		var finish: Vector2 = block + route[1]
		if broke == "lot" and name in ["market", "hall"]:
			_obstruction(Transform3D(Basis.IDENTITY, _land(start.x + signf(finish.x - start.x) * 10, start.y) + Vector3.UP), Vector3(1, 2, 5))
			await get_tree().physics_frame
		var box := BoxShape3D.new()
		box.size = Vector3(2, 1.6, 4.9)
		var basis := Basis(Vector3.UP, PI / 2)
		var a := _land(start.x, start.y) + Vector3.UP * 1.15
		var b := _land(finish.x, finish.y) + Vector3.UP * 1.15
		_say(_goes(box, basis, a, b) == 1.0, name + " access clear")
		if multiplayer.is_server() and broke.is_empty():
			if name in ["market", "hall"]:
				await _pickup(name + " turn and forward exit", start, finish, false, true)
			else:
				await _pickup(name + " in and out", start, finish, true)
	if multiplayer.is_server() and broke.is_empty():
		if block != east:
			await _pickup("garage bay in and out", block + garage_start, block + garage, true)
		for offset in lanes:
			var mid := block + Vector2(0, offset)
			var along := Vector2(signf(offset) * 32, 0)
			await _pickup("lane %.2f" % offset, mid - along, mid + along, false)


# Run each obstruction against the same live block. Remove it before the next one.
func _faults() -> void:
	var old := failed
	var faults := ["post", "door", "room", "lot", "dark"]
	if block == east:
		faults.append("paint")
	for fault in faults:
		broke = fault
		failed = 0
		var before := main.get_children()
		if fault == "post":
			_obstruction(Transform3D(Basis.IDENTITY, _land(block.x, block.y - 9) + Vector3.UP), Vector3(0.4, 2, 0.4))
			await get_tree().physics_frame
			_walk("sidewalk", block + Vector2(-32, -9), block + Vector2(32, -9), true)
		elif fault == "lot":
			await _parking()
		elif fault == "paint":
			_join()
		else:
			await _shops()
		print("WEST_OX_MAIN: %s (%s)" % ["FAIL" if failed else "PASS", fault])
		if not failed:
			old += 1
		for node in main.get_children():
			if node is StaticBody3D and node not in before and node.has_meta("west_ox_fault"):
				node.queue_free()
		await get_tree().physics_frame
		await get_tree().physics_frame
	failed = old
	broke = ""


func _join() -> void:
	var seam := east - Vector2(50, 0)
	for side in [-1, 1]:
		var mid := seam + Vector2(0, side * 9)
		_walk("crossing %d" % side, mid - Vector2(18, 0), mid + Vector2(18, 0))
	var ways: RefCounted = main.city.ways
	var stripes := {}
	var yellow := {}
	var kerbs := {}
	for piece: Dictionary in ways.drawn:
		if piece.what == "crossing" and ways.flat(piece.key).distance_to(seam) < 1:
			if broke != "paint" or piece.arm != 0:
				stripes[piece.arm] = true
		if piece.what == "kerb" and piece.name == "west_ox_main" and piece.has("points"):
			for point: Vector3 in piece.points:
				if absf(point.x - seam.x) < 25 and absf(point.z - seam.y) > 6:
					kerbs[Vector2(signf(point.x - seam.x), signf(point.z - seam.y))] = true
		if piece.what == "line" and piece.name == "west_ox_main" and piece.has("points"):
			for point: Vector3 in piece.points:
				if absf(point.x - seam.x) < 25 and absf(absf(point.z - seam.y) - 0.2) < 0.02:
					yellow[signf(point.x - seam.x)] = true
	_say(stripes.size() == 4 and yellow.size() == 2 and kerbs.size() == 4,
		"join crossings %d yellow approaches %d kerbs %d" % [stripes.size(), yellow.size(), kerbs.size()])


func _frames(pos: Vector2) -> void:
	var samples: Array[float] = []
	for i in 150:
		var start := Time.get_ticks_usec()
		await get_tree().process_frame
		if i >= 30:
			samples.append((Time.get_ticks_usec() - start) / 1000.0)
	print("WEST_OX_MAIN frames %s: 120 mean %.2f ms worst %.2f ms" % [pos, samples.reduce(func(a, b): return a + b) / 120.0, samples.max()])


var guest_result := ""
var acknowledged := false


@rpc("any_peer", "call_remote", "reliable")
func guest_finished(result: String) -> void:
	if multiplayer.is_server() and multiplayer.get_remote_sender_id() != 0:
		guest_result = result
		acknowledge.rpc_id(multiplayer.get_remote_sender_id())


@rpc("authority", "call_remote", "reliable")
func acknowledge() -> void:
	acknowledged = true


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	var guest := OS.get_cmdline_user_args().has("--west-ox-guest")
	if not guest:
		for r in ["base:police", "base:pedestrians", "base:traffic"]:
			Rules.set_value(r, 0)
		Rules.set_value("base:time_of_day", 23.0)
	# A guest can bring the bridge into range before the host visits it.
	main.city.ways.keep_drawn = true
	if "--west-ox-pair" in OS.get_cmdline_user_args():
		for i in 180:
			if not multiplayer.get_peers().is_empty():
				break
			await get_tree().create_timer(0.5).timeout
		_say(not multiplayer.get_peers().is_empty(), "guest joined")
		# The two bodies and the pickup count in the sweeps. Give the guest
		# the street first, then drive once the guest has left it.
		for i in 360:
			if not guest_result.is_empty() and multiplayer.get_peers().is_empty():
				break
			await get_tree().create_timer(0.5).timeout
		_say(guest_result == "PASS" and multiplayer.get_peers().is_empty(),
			"guest finished both blocks: " + guest_result)
	main.local_player().set_physics_process(false)
	if "--west-ox-frames" in OS.get_cmdline_user_args():
		for pos: Vector2 in [block, east - Vector2(50, 0)]:
			if await _visit(pos):
				await _frames(pos)
			else:
				_say(false, "frame site did not load")
		print("WEST_OX_MAIN frames: %s" % ("PASS" if failed == 0 else "FAIL"))
		main.quit_quietly(0 if failed == 0 else 1)
		return
	await _corner()
	var west := block
	for center: Vector2 in [west, east]:
		block = center
		if not await _visit(block):
			_say(false, "block did not load")
			continue
		if block == east:
			_join()
		if broke == "post":
			_obstruction(Transform3D(Basis.IDENTITY, main.ground(Vector3(block.x, 0, block.y - 9)) + Vector3.UP), Vector3(0.4, 2, 0.4))
			await get_tree().physics_frame
		for side in [-1, 1]:
			var mid := block + Vector2(0, side * 9)
			_walk("sidewalk %d" % side, mid - Vector2(32, 0), mid + Vector2(32, 0), true)
		await get_tree().physics_frame
		await _shops()
		_street_lights()
		main.local_player().set_physics_process(true)
		await _parking()
		if "--west-ox-faults" in OS.get_cmdline_user_args():
			await _faults()
		main.local_player().set_physics_process(false)
	main.city.ways.keep_drawn = false
	var result := "PASS" if failed == 0 else "FAIL (%d)" % failed
	if guest:
		guest_finished.rpc_id(1, result)
		for i in 120:
			if acknowledged:
				break
			await get_tree().create_timer(0.5).timeout
		_say(acknowledged, "host received guest result")
		if not acknowledged:
			result = "FAIL (%d)" % failed
	print("WEST_OX_MAIN%s: %s" % [" guest" if guest else "", result])
	main.quit_quietly(0 if failed == 0 else 1)
