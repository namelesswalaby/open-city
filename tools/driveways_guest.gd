extends "res://tools/driveways.gd"
## Check, both halves: the Mega Mart's stoplight entrance on a guest's screen, and a guest's own drive in and out of it.
##     godot --headless --path . tools/driveways_guest.tscn -- --host --map=base:region --bake=off --port=N
##     godot --headless --path . tools/driveways_guest.tscn -- --join=127.0.0.1 --map=base:region --bake=off --port=N   beside it
##   G1 the guest's map says what the host's does: the side street is no street, and the same ground lies at 9 places along the road;
##   G2 the guest drives a sedan in from the street across, and out to the left, with its own hands on its own machine: all the way, no
##      wheel on a sidewalk or the grass and nothing solid touched, on the guest's machine and on the host's, and at the end the host has
##      the car within 3 m of where the guest has it.
## Made faults, each must FAIL: --driveway-break=street on the guest (its street is a street still: G1); =wall on the host (something
## solid in the way in: G2). Ends DRIVEWAYS_GUEST: PASS or FAIL.

const PLACES := [[46.0, 30.0], [53.0, 30.0], [41.0, 30.0], [41.0, 13.0], [41.0, -20.0], [53.0, -41.0], [45.0, -41.0], [57.0, 20.0], [50.0, -30.0]]

var _answer = null


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	_me = main.local_player()
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var k := _store()
	var broke := OS.get_cmdline_user_args()
	if not multiplayer.is_server():
		if broke.has("--driveway-break=street"):
			for sr: Dictionary in city.store_roads:
				city.roads[sr["from"]].append(sr["to"])
				city.roads[sr["to"]].append(sr["from"])
			city.store_roads = []
		await _secs(600.0)          # (the host's word ends it)
		get_tree().quit(1)
		return
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 120.0:
		await _secs(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		_say(false, "no guest came")
		_end(0)
		return
	var guest := int(multiplayer.get_peers()[0])
	await _secs(3.0)
	for c: Dictionary in Hooks.get_node("base_ambient").cars.duplicate():
		if is_instance_valid(c["node"]):
			c["node"].queue_free()
	Hooks.get_node("base_ambient").cars.clear()
	var there = await _ask(guest, "map", [], 60.0)
	var here := _map_says(k)
	_say(there != null and there == here and here[0] == false and here[1] == 1, "G1 the guest's map: %s; the host's: %s" % [there, here])
	var o: Vector3 = city.origin(k)
	await _stand(k, [15.0, 25.0])
	if broke.has("--driveway-break=wall"):
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		cs.shape = BoxShape3D.new()
		cs.shape.size = Vector3(4.0, 3.0, 4.0)
		body.add_child(cs)
		city.add_child(body)
		var w := _world(k, [43.0, 13.0])
		body.global_position = Vector3(o.x + w.x, city.height(o.x + w.x, o.z + w.y) + 1.0, o.z + w.y)
	for way: String in ["in from the street across", "out to the left"]:
		var path: Array = WAYS[way].map(func(q): return _world(k, q))
		var go: Vector2 = (path[1] - path[0]).normalized()
		var at := Vector3(o.x + path[0].x, 0.0, o.z + path[0].y)
		at.y = city.height(at.x, at.z) + 0.6
		var gp: Node3D = main.players.get_node(str(guest))
		gp.teleport.rpc_id(guest, at + Vector3(go.y, 0.6, -go.x) * 3.0)
		await _ask(guest, "ground", [at], 60.0)
		gp.teleport.rpc_id(guest, at + Vector3(go.y, 0.6, -go.x) * 3.0)
		var car: Node3D = main.spawn_entity({"id": SEDAN["id"], "xform": Transform3D(Basis.looking_at(Vector3(-go.x, 0, -go.y)), at)})
		await _secs(1.5)
		_answer = null
		_do.rpc_id(guest, "drive", [str(car.name), way])
		var off := 0
		var hits: Array = []
		var secs := 0.0
		while _answer == null and secs < 90.0:
			await get_tree().physics_frame
			secs += get_physics_process_delta_time()
			_look(k, car, hits)
			off += _wheels_off(k, car)
		var got = _answer
		if got == null:
			_say(false, "G2 %s: the guest gave no answer" % way)
		else:
			await _secs(0.5)
			var apart: float = car.global_position.distance_to(got["at"])
			_say(got["there"] and got["off"] == 0 and off == 0 and got["hits"].is_empty() and hits.is_empty() and apart < 3.0,
				"G2 the guest's sedan, %s: %s in %.0f s; wheels off the road %d on its machine, %d on the host's; touching %s and %s; the two %.2f m apart at the end" % [way, got["said"], got["secs"], got["off"], off, got["hits"], hits, apart])
		await _ask(guest, "out", [], 10.0)
		car.queue_free()
		await _secs(0.5)
	_end(guest)


func _end(guest: int) -> void:
	print("DRIVEWAYS_GUEST: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	if guest != 0:
		_do.rpc_id(guest, "done", [])
	await _secs(0.5)
	get_tree().quit(0 if fails == 0 else 1)


func _store() -> Vector2i:
	for c: Vector2i in city.cells:
		if str(city.cells[c]["block_id"]) == "base:mega_mart":
			return c
	return Vector2i.MAX


func _secs(n: float) -> void:
	var t := 0.0
	while t < n:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _stand(k: Vector2i, q: Array) -> void:
	var w := _world(k, q)
	var o: Vector3 = city.origin(k)
	_me.global_position = Vector3(o.x + w.x, city.height(o.x + w.x, o.z + w.y) + 1.2, o.z + w.y)
	city.refresh()
	var t := 0.0
	while not city.ground_ready(_me.global_position) and t < 40.0:
		await _secs(0.25)
		t += 0.25


## What this machine's map has: [the street is one still, how many store roads, what lies under the places].
func _map_says(k: Vector2i) -> Array:
	var ends := _ends(k)
	return [city.roads[ends[0]].has(ends[1]) or city.roads[ends[1]].has(ends[0]), city.store_roads.size(), PLACES.map(func(q: Array) -> String:
		var w := _world(k, q)
		return city.store_road_under(k, w.x, w.y))]


func _wheels_off(k: Vector2i, car: Node3D) -> int:
	var o: Vector3 = city.origin(k)
	var n := 0
	for w: Node3D in car.find_children("*", "VehicleWheel3D", true, false):
		n += 1 if _off_road(k, Vector2(w.global_position.x - o.x, w.global_position.z - o.z)) else 0
	return n


## Notes in `hits` what solid things the sedan's box meets where this machine has it.
func _look(_k: Vector2i, car: Node3D, hits: Array) -> void:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = BoxShape3D.new()
	q.shape.size = SEDAN["box"]
	q.exclude = [car.get_rid()]
	q.transform = Transform3D(car.global_basis.orthonormalized(), car.global_position + Vector3.UP * (0.2 + q.shape.size.y * 0.5))
	for h in get_viewport().world_3d.direct_space_state.intersect_shape(q, 4):
		var what := str(h["collider"].name)
		if not what.begins_with("Ground") and not h["collider"].is_in_group("players") and not hits.has(what):
			hits.append(what)


func _ask(guest: int, what: String, args: Array, secs: float):
	_answer = null
	_do.rpc_id(guest, what, args)
	var t := 0.0
	while _answer == null and t < secs:
		await _secs(0.1)
		t += 0.1
	return _answer


@rpc("any_peer", "reliable")
func _reply(r) -> void:
	_answer = r


@rpc("authority", "reliable")
func _do(what: String, a: Array) -> void:
	var k := _store()
	match what:
		"map":
			_reply.rpc_id(1, _map_says(k))
		"ground":
			city.refresh()
			var t := 0.0
			while not city.ground_ready(a[0]) and t < 50.0:
				await _secs(0.25)
				t += 0.25
			_reply.rpc_id(1, true)
		"drive":
			_reply.rpc_id(1, await _drive(k, str(a[0]), str(a[1])))
		"out":
			if _me.vehicle != null:
				_me._use()
			await _secs(0.8)
			_reply.rpc_id(1, true)
		"done":
			print("DRIVEWAYS_GUEST guest: done")
			get_tree().quit(0)


## The guest gets in and drives the way, its hands on the wheel as a player's are (core/player.gd, auto_drive).
func _drive(k: Vector2i, named: String, way: String) -> Dictionary:
	var car: Node3D = null
	var t := 0.0
	while car == null and t < 10.0:
		for v in get_tree().get_nodes_in_group("vehicles"):
			if str(v.name) == named:
				car = v
		await _secs(0.25)
		t += 0.25
	var out := {"there": false, "off": 0, "hits": [], "secs": 0.0, "said": "NO CAR HERE", "at": Vector3.INF}
	if car == null:
		return out
	for side in [1.8, -1.8, 2.4]:
		if _me.vehicle != car:
			_me.global_position = car.to_global(Vector3(side, 0.5, 0.0))
			await _secs(0.5)
			_me._use()
			await _secs(1.0)
	if _me.vehicle != car:
		out["said"] = "COULD NOT GET IN"
		return out
	var o: Vector3 = city.origin(k)
	var path: Array = WAYS[way].map(func(q): return _world(k, q))
	var next := 1
	var secs := 0.0
	while secs < 60.0 and next < path.size():
		var ahead := Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()
		var front := Vector2(car.global_position.x - o.x, car.global_position.z - o.z) + ahead * float(SEDAN["axle"])
		while next < path.size() and front.distance_to(path[next]) < 2.5:
			next += 1
		if next >= path.size():
			break
		var turn := ahead.angle_to((path[next] - front).normalized())
		var v: float = car.linear_velocity.length()
		_me.auto_drive = Vector3(0.45 if v < 4.7 else 0.0, clampf(-turn / 0.72, -1.0, 1.0), 0.15 if v > 5.3 else 0.0)
		await get_tree().physics_frame
		secs += get_physics_process_delta_time()
		out["off"] += _wheels_off(k, car)
		_look(k, car, out["hits"])
	_me.auto_drive = Vector3(0.0, 0.0, 1.0)
	await _secs(1.5)
	_me.auto_drive = null
	out["there"] = next >= path.size()
	out["secs"] = secs
	out["said"] = "all the way" if out["there"] else "STUCK at step %d" % next
	out["at"] = car.global_position
	return out
