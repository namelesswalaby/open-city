extends Node
## Check: a bike can be asked for on a boat's deck (core/vehicle.gd find_spot, _loose), and stands there.
##     host:  -- --host --bikeboat [--port=N]             (--bikeboat-solo: no guest is waited for)
##     guest: -- --join=127.0.0.1 --bikeboat [--port=N]
## The houseboat stands on deep open water; the asker is on its fore deck and asks, by the spawn
## menu's own request, for a bike 1 m over the deck beside them.
##   B1, B2 a motorcycle, then a dirt bike: made once, nobody told "No room"; 3 s later it stands on the
##          deck, upright, and the boat floats as it did.
##   B3 a sedan asked for at the same place: refused, told once, nothing made (a car is not for a deck).
##   B4 the boat driven on 20 m with the motorcycle on it: still on the deck, upright.
##   B5 a crate and a pedestrian asked for there stand on the deck too (no rule ever stopped them).
##   B6 the guest, on the deck, asks for a motorcycle: made, and on the guest's own machine too it
##      stands on the deck, upright.
## Made fault, on the host: --bikeboat-break (a hull is no ground, as before): B1, B2, B4 and B6 must FAIL.
## Ends with BIKEBOAT: PASS or FAIL.

const PID := "_test_bb"
const VEHICLE := "base:houseboat"
const MOTORCYCLE := "base:motorcycle"
const ASKER := Vector3(-0.9, -0.35, 4.6)       # on the fore deck, in the hull's space
const SPOT := Vector3(0.75, 0.6, 5.6)          # 1 m over the deck beside them

var main: Node
var me: Node3D
var hull: Node3D
var told: Array = []
var failed := 0
var checks := 0
var _said := {}


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if not multiplayer.is_server():
		print("BIKEBOAT guest: in")
		await _wait(280.0)
		get_tree().quit(1)
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	# The deep water it finds is past the city's edge, and since Iteration 1079 the perimeter's beam draws a boat back
	# from there at 14 m/s. The beam has a check of its own (tools/perimeter.gd). --keep-perimeter leaves it on: FAIL.
	if not OS.get_cmdline_user_args().has("--keep-perimeter"):
		Rules.set_value("base:perimeter", false)
	Hooks.on("player_told", func(i): told.append(str(i.get("text", ""))))
	var level := float(main.city.water_level)
	var spot := _deep_water(level)
	if spot == Vector3.INF:
		_check(false, "B0 deep open water in the map")
		_end()
		return
	var guest := 0
	if not OS.get_cmdline_user_args().has("--bikeboat-solo"):
		await _until(func(): return not multiplayer.get_peers().is_empty(), 90.0)
		_check(not multiplayer.get_peers().is_empty(), "B0 a guest joined")
		if not multiplayer.get_peers().is_empty():
			guest = multiplayer.get_peers()[0]
			await _until(func(): return main.players.get_node_or_null(str(guest)) != null, 20.0)
	await _until(func(): return str(main.world_save.keys.get(1, "")) != "", 10.0)
	var key := str(main.world_save.keys.get(1, ""))
	main.world_save.data["players"][key]["home"] = PID
	main.world_save.data["players"][key]["door"] = "open"
	main.world_save.changed()
	var entry := {"id": PID, "vehicle": VEHICLE, "at": [spot.x, spot.z], "yaw": 30.0, "height": level}
	var why: String = main.homes.place(entry)
	if guest != 0:
		_stand_place.rpc_id(guest, entry)
	await _until(func(): return main.homes.places.has(PID), 5.0)
	hull = main.homes.moving.get(PID, {}).get("hull")
	if why != "" or not is_instance_valid(hull):
		_check(false, "B0 the houseboat stands (%s)" % why)
		_end()
		return
	_put(me, ASKER)
	await _wait(5.0)

	for one: Array in [["B1", "base:dirtbike"], ["B2", MOTORCYCLE]]:
		var got := await _ask(one[1])
		await _wait(3.0)
		_check(got.size() == 1 and _told_none() and _stands(got[0]) and _floats(level), "%s a %s asked for on the deck: %d made, told %s, %s; the boat %s" % [
			one[0], one[1], got.size(), told, _where(got[0]) if got.size() == 1 else "none", _boat(level)])
		if one[0] == "B1":
			await _clear(got)
	var bike: Node3D = null
	for v in _aboard_vehicles():
		if v.def_id == MOTORCYCLE:
			bike = v

	var start: Vector3 = hull.global_position
	hull.autopilot = true
	hull.in_throttle = 1.0
	hull.in_steer = 0.5
	await _until(func(): return hull.global_position.distance_to(start) >= 20.0, 100.0)
	var moved := hull.global_position.distance_to(start)
	hull.in_throttle = 0.0
	hull.in_steer = 0.0
	await _wait(0.3)
	_check(bike != null and moved >= 20.0 and _stands(bike), "B4 the boat gone %.1f m with it: %s" % [moved, _where(bike) if bike != null else "no bike aboard"])
	if bike != null:
		await _clear([bike])
	hull.autopilot = false
	await _wait(6.0)                               # (it drifts to a stand)

	_put(me, ASKER)
	await _wait(0.5)
	var car := await _ask("base:sedan")
	_check(car.is_empty() and told.size() == 1 and str(told[0]).begins_with("No room"), "B3 a sedan at the same place: refused, told once, nothing made (%d made, %s)" % [car.size(), told])
	await _clear(car)

	for id in ["base:crate", "base:pedestrian"]:
		var before := {}
		for n in main.entities.get_children():
			before[n.get_instance_id()] = true
		told.clear()
		main.request_spawn(id, hull.global_transform * Transform3D(Basis(), SPOT))
		await _wait(0.6)
		var new: Array = main.entities.get_children().filter(func(n): return not before.has(n.get_instance_id()) and str(n.get("def_id")) == id)
		_check(new.size() == 1 and _inside(new[0]) and told.is_empty(), "B5 a %s asked for there is aboard, not through the deck (%d made, %s)" % [id, new.size(), _where(new[0]) if new.size() == 1 else "none"])
		for i in 5:                                 # (where they go next is their own business: said, not judged)
			await _wait(0.4)
			if new.size() == 1:
				print("BIKEBOAT %s %.1f s after: %s" % [id, 1.0 + 0.4 * i, _where(new[0])])
		await _clear(new)

	if guest != 0:
		_put(me, Vector3(-0.9, -0.35, -2.0))         # (the host out of the way, in the cabin)
		_come_aboard.rpc_id(guest)
		await _wait(3.0)
		var before2 := _ids()
		told.clear()
		_ask_yourself.rpc_id(guest, MOTORCYCLE)
		await _until(func(): return not _said.is_empty(), 15.0)
		var new2: Array = _aboard_vehicles().filter(func(v): return not before2.has(v.get_instance_id()))
		_check(new2.size() == 1 and _stands(new2[0]) and _told_none() and bool(_said.get("stands", false)),
			"B6 the guest asks for one: %d made, told %s, here %s; on the guest's machine %s" % [new2.size(), told, _where(new2[0]) if new2.size() == 1 else "none", _said])
		_leave.rpc_id(guest)
	_end()


# --- the guest's half ---

@rpc("authority", "reliable")
func _stand_place(entry: Dictionary) -> void:
	if not main.homes.moving.has(PID):
		main.homes.place(entry)


@rpc("authority", "reliable")
func _come_aboard() -> void:
	await _until(func(): return main.homes.moving.get(PID, {}).get("hull") != null, 5.0)
	hull = main.homes.moving.get(PID, {}).get("hull")
	if hull != null:
		_put(me, ASKER)


@rpc("authority", "reliable")
func _ask_yourself(id: String) -> void:
	if hull == null:
		_i_saw.rpc_id(1, {"stands": false, "said": "no hull on this machine"})
		return
	var before := _ids()
	main.rpc_id(1, "request_spawn", id, hull.global_transform * Transform3D(Basis(), SPOT))
	await _wait(3.0)
	var new: Array = _aboard_vehicles().filter(func(v): return not before.has(v.get_instance_id()))
	_i_saw.rpc_id(1, {"stands": new.size() == 1 and _stands(new[0]), "said": _where(new[0]) if new.size() == 1 else "%d new aboard" % new.size()})


@rpc("any_peer", "reliable")
func _i_saw(what: Dictionary) -> void:
	_said = what


@rpc("authority", "reliable")
func _leave() -> void:
	print("BIKEBOAT guest: done")
	get_tree().quit(0)


# --- both ---

func _put(who: Node3D, at: Vector3) -> void:
	who.global_position = hull.global_transform * at
	if who.get("velocity") != null:
		who.velocity = Vector3.ZERO


## The spawn menu's own request, as the host. Returns what it made.
func _ask(id: String) -> Array:
	var before := {}
	for v in get_tree().get_nodes_in_group("vehicles"):
		before[v.get_instance_id()] = true
	told.clear()
	main.request_spawn(id, hull.global_transform * Transform3D(Basis(), SPOT))
	for i in 10:
		await get_tree().physics_frame
	return get_tree().get_nodes_in_group("vehicles").filter(func(v): return not before.has(v.get_instance_id()) and v.def_id == id)


func _ids() -> Dictionary:
	var out := {}
	for v in _aboard_vehicles():
		out[v.get_instance_id()] = true
	return out


func _aboard_vehicles() -> Array:
	return get_tree().get_nodes_in_group("vehicles").filter(func(v): return v != hull and is_instance_valid(v) and not v.is_queued_for_deletion() and _inside(v))


func _told_none() -> bool:
	return not told.any(func(t): return str(t).begins_with("No room"))


func _inside(v: Node3D) -> bool:
	var at: Vector3 = hull.global_transform.affine_inverse() * v.global_position
	return absf(at.x) < 1.5 and at.y > -0.7 and at.y < 1.0 and at.z > 4.0 and at.z < 7.0


## On the fore deck and upright, by the boat's own floor.
func _stands(v: Node3D) -> bool:
	return is_instance_valid(v) and _inside(v) and v.global_basis.y.normalized().dot(hull.global_basis.y.normalized()) > 0.9


func _where(v: Node3D) -> String:
	if not is_instance_valid(v):
		return "gone"
	return "at %s in the hull's space, up %.2f" % [(hull.global_transform.affine_inverse() * v.global_position).snapped(Vector3.ONE * 0.01), v.global_basis.y.normalized().dot(hull.global_basis.y.normalized())]


func _rest(level: float) -> float:
	return level - float(hull.boat["draft"]) - float(hull.boat["hull"][0].y)


func _floats(level: float) -> bool:
	return absf(hull.global_position.y - _rest(level)) < 0.25 and hull.global_basis.y.y > cos(deg_to_rad(5.0))


func _boat(level: float) -> String:
	return "%.2f m from where it floats, leaning %.1f degrees" % [hull.global_position.y - _rest(level), rad_to_deg(acos(clampf(hull.global_basis.y.y, -1.0, 1.0)))]


func _clear(list: Array) -> void:
	for n in list:
		if is_instance_valid(n):
			n.queue_free()
	await _wait(0.5)


func _deep_water(level: float) -> Vector3:
	var city = main.city
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 6.0
			var ok := true
			for k in 9:
				var q := p + (Vector3(sin(k * PI / 4.0), 0.0, cos(k * PI / 4.0)) * 80.0 if k < 8 else Vector3.ZERO)
				if city.height(q.x, q.z) > level - 4.0:
					ok = false
					break
			if ok:
				return Vector3(p.x, level, p.z)
	return Vector3.INF


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("BIKEBOAT %s: %s" % ["ok" if ok else "FAIL", what])


func _end() -> void:
	var want := 6 if OS.get_cmdline_user_args().has("--bikeboat-solo") else 8
	if checks != want:
		failed += 1
		print("BIKEBOAT FAIL: %d verdicts, %d expected (a step did not run)" % [checks, want])
	print("BIKEBOAT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)
