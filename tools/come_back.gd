extends Node
## Check: where a player comes back (player homes, DEVLOG Iteration 216, S6 and H2). Both
## copies run it, the host and one guest:
##     host:  -- --host --comeback
##     guest: -- --join=127.0.0.1 --comeback
## main.come_back_at(peer, why) decides it for joining, dying and an arrest: the hook
## "player_comes_back" first, then the player's home (none yet), then the map's spawn. The host
## listens to the hook from the start, so it answers for the guest's joining too, and ends with
## COMEBACK: PASS or FAIL.
##   C1 the guest joins where the hook said: its body (moved by the guest's own machine, as the
##      host sees it) within 1 m of the hook's place, and the guest's machine says the same.
##   C2 the guest dies and comes back where the hook said, whole.
##   C3 the hook says nothing: the guest dies and comes back at the map's spawn (as before).
##   C4 an arrest asks the same question ("busted"), and gets the hook's answer.
##   C5 an answer given as [x, y, z] is taken; one that is not a place (a word, NaN) is not, and
##      the map's spawn is used.
##   C6 with no hook at all, come_back_at gives the map's spawn on the ground, for every reason.
## `--comeback-blind` on the host: come_back_at does not ask the hook (main._come_back_blind):
## C1, C2, C4 and C5 must FAIL.

const JOIN_OFF := Vector3(14.0, 0.0, -9.0)      # from the map's spawn: where the guest is to join
const DIED_OFF := Vector3(-11.0, 0.0, 13.0)     # ...and to come back after dying
const BUST_OFF := Vector3(6.0, 0.0, 17.0)       # ...and after an arrest (asked directly)

var main: Node
var failed := 0
var checks := 0
var answer_mode := "place"      # what the hook answers: "place", "array", "word", "nan", "none"
var asked: Array = []           # [id, why] for each time the hook was asked


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--return-check="):
			await _return_check(arg.get_slice("=", 1))
			return
	if not multiplayer.is_server():
		await _guest()
		return
	# Listen before anybody joins: the guest's joining asks the hook too.
	Hooks.on("player_comes_back", _answer)
	main._come_back_blind = OS.get_cmdline_user_args().has("--comeback-blind")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 200.0:
		await _wait(0.25)
		waited += 0.25
	var guest: Node = null
	for p in main.players.get_children():
		if not p.is_local:
			guest = p
	if guest == null:
		_check(false, "a guest joined (none in 200 s)")
		_end()
		return
	var gid: int = guest.peer_id
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:wake_places", 0)    # item 703: the wake places stay quiet; only this check answers

	# C1: the guest joined at the hook's place. Give its machine a moment to send its body.
	var join_at := _place(JOIN_OFF)
	Net.share("comeback", {"step": "join", "at": [join_at.x, join_at.y, join_at.z]})
	await _wait(2.0)
	var d1: float = _flat(guest.global_position, join_at)
	_check(asked.has([gid, "join"]) and d1 < 1.0, "C1 the guest joined where the hook said (asked: %s; %.2f m from it, as the host sees the guest's own body)" % [asked.has([gid, "join"]), d1])
	var told = await _guest_says("join")
	_check(told is Dictionary and float(told.get("off", 99.0)) < 1.0, "C1 on the guest's machine: it started %s m from the hook's place" % ("?" if not told is Dictionary else "%.2f" % float(told.get("off", 99.0))))

	# C2: dies, comes back at the hook's place, whole.
	var died_at := _place(DIED_OFF)
	main.combat.damage(guest, 1000.0)
	var dead: bool = main.combat.is_dead(gid)
	await _until(func(): return not main.combat.is_dead(gid), float(Rules.get_value("base:respawn_time", 3.0)) + 4.0)
	await _wait(1.0)
	var d2: float = _flat(guest.global_position, died_at)
	_check(dead and asked.has([gid, "died"]) and d2 < 1.0 and is_equal_approx(main.combat.health_of(gid), main.combat.max_health()), "C2 died (%s) and came back where the hook said (%.2f m from it), whole" % [dead, d2])

	# C3: the hook says nothing: the map's spawn, as before homes.
	answer_mode = "none"
	var spawn := _place(Vector3.ZERO)
	main.combat.damage(guest, 1000.0)
	await _wait(0.2)
	await _until(func(): return not main.combat.is_dead(gid), float(Rules.get_value("base:respawn_time", 3.0)) + 4.0)
	await _wait(1.0)
	var d3: float = _flat(guest.global_position, spawn)
	_check(d3 < 4.0 and main.last_come_back.get("by", "") == "map", "C3 with no answer the guest came back at the map's spawn (%.2f m from it; answered by %s)" % [d3, main.last_come_back.get("by", "?")])

	# C4: an arrest asks the same question.
	answer_mode = "place"
	var b: Vector3 = main.come_back_at(gid, "busted")
	_check(asked.has([gid, "busted"]) and b.distance_to(_place(BUST_OFF)) < 0.01, "C4 an arrest gets the hook's answer (%.2f m from it)" % b.distance_to(_place(BUST_OFF)))

	# C5: an answer as [x, y, z] is taken; a word or NaN is not.
	answer_mode = "array"
	var a: Vector3 = main.come_back_at(gid, "died")
	answer_mode = "word"
	var w: Vector3 = main.come_back_at(gid, "died")
	answer_mode = "nan"
	var n: Vector3 = main.come_back_at(gid, "died")
	_check(a.distance_to(_place(DIED_OFF)) < 0.01 and w.distance_to(spawn) < 0.01 and n.distance_to(spawn) < 0.01, "C5 [x, y, z] taken (%.2f m off); a word (%.2f m from the spawn) and NaN (%.2f m) not" % [a.distance_to(_place(DIED_OFF)), w.distance_to(spawn), n.distance_to(spawn)])

	# C6: nobody answers: the map's spawn on the ground, for every reason; joining a step or two from it.
	answer_mode = "none"
	var all_map := true
	var worst := 0.0
	var raw_y := float(main.map.get("spawn", [0, 1, 6])[1])
	for why in ["died", "busted", "join"]:
		var at: Vector3 = main.come_back_at(gid, why)
		var d := _flat(at, spawn)
		worst = maxf(worst, d)
		var on_ground: bool = absf(at.y - main.ground(Vector3(at.x, raw_y, at.z)).y) < 0.01
		all_map = all_map and main.last_come_back.get("by", "") == "map" and on_ground and d < (3.0 if why == "join" else 0.01)
	_check(all_map, "C6 no answer: the map's spawn on the ground for dying, an arrest and joining (worst %.2f m from it, joining may be 2.8)" % worst)

	Net.share("comeback", {"step": "done"})
	await _wait(0.5)
	_end()


## The hook's listener (host).
func _answer(info: Dictionary) -> void:
	asked.append([int(info.id), str(info.why)])
	var off: Vector3 = {"join": JOIN_OFF, "died": DIED_OFF, "busted": BUST_OFF}.get(str(info.why), Vector3.ZERO)
	match answer_mode:
		"place":
			info["at"] = _place(off)
		"array":
			var p := _place(off)
			info["at"] = [p.x, p.y, p.z]
		"word":
			info["at"] = "the pub"
		"nan":
			info["at"] = Vector3(NAN, 0, 0)


## The map's spawn moved by off, on the ground: the hook's places (a real place to stand, so
## nothing falls and the distance says where the player was put).
func _place(off: Vector3) -> Vector3:
	var s: Array = main.map.get("spawn", [0, 1, 6])
	return main.ground(Vector3(float(s[0]), float(s[1]), float(s[2])) + off)


## What the guest's machine said about a step: it sends it to the host with guest_says (this node
## is "ComeBack" under main on both machines, so the call finds it).
var _from_guest: Dictionary = {}


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_from_guest[step] = report


func _guest_says(step: String) -> Variant:
	await _until(func(): return _from_guest.has(step), 5.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var started: Vector3 = me.global_position        # where this machine put its own body
	var step := {}
	while true:
		step = Net.shared.get("comeback", {})
		if step is Dictionary and step.get("step", "") != "":
			break
		await get_tree().physics_frame
	if step.get("step", "") == "join":
		var at: Array = step["at"]
		var off := Vector2(started.x - float(at[0]), started.z - float(at[2])).length()
		print("COMEBACK guest: started %.2f m from the hook's place" % off)
		guest_says.rpc_id(1, "join", {"off": off})
	while str(Net.shared.get("comeback", {}).get("step", "")) != "done":
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		await _wait(0.25)
	get_tree().quit()


# NAM-140. The two starts share only the world and the check's own measurements.
const ROAD := Vector3(0, 0, 48)
const GUN := "base:pistol"
const CAR := "base:sedan"
const PAINT := "#276fb1"
const HeldWater := preload("res://core/held_water.gd")


func _return_check(step: String) -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var save: Node = main.world_save
	var folder: String = save.folder
	if multiplayer.is_server() and (not save.keep or not folder.begins_with("user://worlds/_return_")):
		_finish_return(step, false, "use a scratch world")
		return
	var me: Node = main.local_player()
	if multiplayer.is_server():
		Rules.set_value("base:traffic", 0)
		Rules.set_value("base:police", 0)
		Rules.set_value("base:vehicle_fire", false)
	var path := folder + "expect.json"
	match step:
		"save":
			me.teleport(main.ground(ROAD + Vector3.UP))
			me.weapon = GUN
			await _wait(2.0)
			var car: Node = main.spawn_entity({"id": CAR, "color": PAINT,
				"xform": Transform3D(Basis(), me.global_position + Vector3.UP)})
			car.set_meta("spawned_by", 1)
			me._get_in(car, false)
			await _wait(2.0)
			var at: Vector3 = car.global_position
			var ok: bool = me.vehicle == car and car.driver_id == 1 and me.weapon == GUN
			ok = ok and save.finish_for_title()
			var saved_car: Dictionary = save.record(1).get("come_back", {}).get("car", {})
			print("RETURN saved sedan ", saved_car)
			var file := FileAccess.open(path, FileAccess.WRITE)
			if file != null:
				file.store_string(JSON.stringify([at.x, at.y, at.z, saved_car.get("own")]))
				file.close()
			_finish_return(step, ok and file != null, "at the wheel at %s" % at)
		"load":
			var coords = JSON.parse_string(FileAccess.get_file_as_string(path))
			if not coords is Array or coords.size() != 4:
				_finish_return(step, false, "missing the first start's measurements")
				return
			var at := Vector3(coords[0], coords[1], coords[2])
			await _wait(5.0)
			var distance := _flat(me.global_position, at)
			var cars := _return_cars(me)
			var ok: bool = distance < 1.0 and me.is_on_floor() and me.weapon == GUN
			ok = ok and cars.size() == 1 and cars[0].get_meta("data").get("color") == PAINT
			if ok:
				ok = await _car_checks(me, cars[0], at, coords[3] == true)
				ok = await _fallback_checks(me) and ok
				ok = await _home_check(me) and ok
				ok = await _late_check(me) and ok
				ok = await _stolen_check(me) and ok
				ok = await _edge_check(me) and ok
				ok = await _dead_check(me) and ok
			save.keep = false
			_finish_return(step, ok, "%.2f m from the car's place, floor %s, hand %s, nearby sedans %d" %
				[distance, me.is_on_floor(), me.weapon, cars.size()])
		"host":
			await _return_host()
		"leave", "rejoin":
			await _return_guest(step, me)
		_:
			_finish_return(step, false, "unknown step")


func _result(label: String, ok: bool) -> bool:
	print("RETURN ", label, ": ", "PASS" if ok else "FAIL")
	return ok


func _car_checks(me: Node, car: Node, at: Vector3, saved_own: bool) -> bool:
	var rec: Dictionary = main.world_save.record(1)
	var existing := get_tree().get_nodes_in_group("vehicles")
	# A save on foot clears both the record and the host's link to the car.
	# The regular save may already have recorded the player standing beside the car.
	var restored_own: bool = car.get_meta("spawned_by", 0) == 1
	var rule: Node = Hooks.get_node("base_come_back")
	rule.cars[main.world_save.keys[1]] = weakref(car)
	var original := {"at": [at.x, me.global_position.y, at.z], "car": {"id": CAR, "color": PAINT, "own": true}, "weapon": GUN}
	rec["come_back"] = original
	main.come_back_at(1, "join")
	await _wait(0.5)
	var ok := _result("repeat", _return_cars(me) == [car])
	await _clear_extra_sedans(existing)
	var stolen: int = Hooks.counts.get("vehicle_stolen", 0)
	me._get_in(car, false)
	await _wait(1.0)
	print("RETURN ownership saved ", saved_own, " restored ", restored_own, " driver ", car.driver_id,
		" owner ", car.get_meta("spawned_by", 0), " thefts ", Hooks.counts.get("vehicle_stolen", 0) - stolen)
	ok = _result("own car", saved_own and restored_own and car.driver_id == 1 and car.get_meta("spawned_by", 0) == 1
		and Hooks.counts.get("vehicle_stolen", 0) == stolen) and ok
	# Move the car while driving, then replay the earlier record.
	car.global_position += Vector3.FORWARD * 12.0
	car.linear_velocity = Vector3.ZERO
	await _wait(0.5)
	var far: bool = _flat(car.global_position, at) > 7.0
	rec["come_back"] = original
	me.teleport(main.come_back_at(1, "join"))
	await _wait(1.0)
	ok = _result("moved car", far and _return_cars(me) == [car]) and ok
	await _clear_extra_sedans(existing)
	me.teleport(car.global_position + Vector3.RIGHT * 2.0)
	me._get_in(car, false)
	await _wait(1.0)
	var saved: bool = main.world_save.save() and rec.get("come_back", {}).get("car", {}).get("id") == CAR
	car.hurt(99999.0, 1, {})
	var cleared: bool = main.world_save.save() and rec.has("come_back") and rec.come_back.car.is_empty()
	ok = _result("wreck", saved and car.wrecked and cleared) and ok
	existing.erase(car)
	await _clear_extra_sedans(existing)
	# A parked vehicle can make find_near try another direction. Cover the
	# whole parking radius, leaving a dry metre square for the player's feet.
	at.y = original.at[1]
	var sheets: Array[MeshInstance3D] = []
	for side in [Vector3.FORWARD, Vector3.BACK, Vector3.LEFT, Vector3.RIGHT]:
		var sheet := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(14, 0.1, 6.5) if side.x == 0 else Vector3(6.5, 0.1, 1)
		sheet.mesh = box
		add_child(sheet)
		sheet.global_position = at + side * 3.75 + Vector3.UP * 0.15
		HeldWater.hold(sheet)
		sheets.append(sheet)
	rec["come_back"] = original
	me.teleport(main.come_back_at(1, "join"))
	await _wait(1.0)
	var nearby := _return_cars(me)
	var depth: float = main.city.water_depth_at(at + Vector3.FORWARD * 3.5)
	print("RETURN shallow target ", at, " player ", me.global_position, " depth ", depth,
		" nearby ", nearby.size(), " answer ", main.last_come_back.by)
	ok = _result("shallow water", depth > 0.0 and depth < 0.3 and _flat(me.global_position, at) < 1.0
		and nearby.is_empty()) and ok
	for sheet in sheets:
		sheet.queue_free()
	await _clear_extra_sedans(existing)
	return ok


func _fallback_checks(me: Node) -> bool:
	var rec: Dictionary = main.world_save.record(1)
	var original: Dictionary = rec.get("come_back", {})
	var ok := true
	for bad in [[1000000, 0, 0], ["bad", 0, 0]]:
		rec["come_back"] = {"at": bad}
		main.come_back_at(1, "join")
		var fallback: bool = main.last_come_back.by == "map"
		print("RETURN fallback ", bad, ": ", main.last_come_back.by)
		ok = ok and fallback
	# A point high above the region is inside its bounds. The landing search
	# must reject it once the square is ready, just as it rejects a blocked floor.
	var high := Vector3(1200, 50, -3000)
	rec["come_back"] = {"at": [high.x, high.y, high.z]}
	me.teleport(main.come_back_at(1, "join"))
	await _until(func(): return main.last_come_back.by == "map", 15.0)
	var rejected: bool = main.last_come_back.by == "map" and _flat(me.global_position, _place(Vector3.ZERO)) < 4.0
	ok = _result("high place", rejected) and ok
	me.teleport(main.ground(ROAD))
	await _until(func(): return main.city.ground_ready(ROAD) and me.is_on_floor(), 15.0)
	rec["come_back"] = original
	Rules.set_value("base:come_back", false)
	main.come_back_at(1, "join")
	ok = ok and main.last_come_back.by == "map"
	print("RETURN disabled: ", main.last_come_back.by)
	var usual := {}
	for why in ["busted", "died"]:
		usual[why] = main.come_back_at(1, why)
	Rules.set_value("base:come_back", true)
	for why in ["busted", "died"]:
		var same: bool = main.come_back_at(1, why) == usual[why]
		ok = ok and same
		print("RETURN ", why, ": usual place ", same)
	# Block all the nearby choices, too.
	var blocked: Vector3 = main.ground(ROAD)
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(6, 3, 6)
	shape.shape = box
	wall.add_child(shape)
	add_child(wall)
	wall.global_position = blocked + Vector3.UP
	rec["come_back"] = {"at": [blocked.x, blocked.y, blocked.z]}
	await get_tree().physics_frame
	me.teleport(main.come_back_at(1, "join"))
	await _wait(1.0)
	print("RETURN blocked: ", main.last_come_back.by)
	ok = ok and main.last_come_back.by == "map" and _flat(me.global_position, _place(Vector3.ZERO)) < 4.0
	wall.queue_free()
	return ok


func _return_cars(me: Node) -> Array:
	var cars := []
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.def_id == CAR and _flat(v.global_position, me.global_position) < 7.0:
			cars.append(v)
	return cars


func _clear_extra_sedans(existing: Array) -> void:
	for vehicle in get_tree().get_nodes_in_group("vehicles"):
		if vehicle.def_id == CAR and not existing.has(vehicle):
			vehicle.queue_free()
	await _wait(0.5)


func _home_check(me: Node) -> bool:
	var existing := get_tree().get_nodes_in_group("vehicles")
	var save: Node = main.world_save
	var rec: Dictionary = save.record(1)
	var home := "_return_home"
	# The region's works occupy (18, 6). Keep the berth on the loaded street.
	var site: Vector3 = main.ground(ROAD + Vector3.BACK * 18.0 + Vector3.RIGHT * 5.5)
	var place := {"id": home, "home": "base:houseboat", "at": [site.x, site.z], "height": site.y + 0.65}
	if main.homes.place(place) != "":
		return _result("home", false)
	rec.home = home
	rec.berths = {"bay": {"id": CAR, "color": PAINT.trim_prefix("#")}}
	main.home_berth._on_joined(1, save.keys[1])
	var car: Node = main.home_berth.stood.get(home + "/bay")
	var at: Vector3 = main.ground(ROAD)
	# An older file can also name this car at the last driving spot.
	rec["come_back"] = {"at": [at.x, at.y, at.z], "car": {"id": CAR, "color": PAINT}}
	me.teleport(main.come_back_at(1, "join"))
	await _wait(1.0)
	print("RETURN home site ", site, " berth ", car.global_position if is_instance_valid(car) else "missing",
		" wake ", main.homes.wake_of(1), " target ", at, " player ", me.global_position,
		" nearby ", _return_cars(me).size(), " answer ", main.last_come_back.by)
	var ok: bool = is_instance_valid(car) and main.homes.wake_of(1) != null
	ok = ok and _flat(car.global_position, at) > 7.0
	ok = ok and _flat(me.global_position, at) < 1.0 and _return_cars(me).is_empty()
	await _clear_extra_sedans(existing)
	return _result("home", ok)


func _late_check(me: Node) -> bool:
	var city: Node = main.city
	var at: Vector3 = me.global_position
	var k: Vector2i = city.cell_of(at)
	var rec: Dictionary = main.world_save.record(1)
	var place := {"at": [at.x, at.y, at.z], "weapon": GUN, "car": {}}
	if not city.ground_ready(at):
		return _result("late ground", false)
	# Take down the actual square and hold the loader past both old limits.
	city.set_physics_process(false)
	city._unload(k, false)
	while not city._to_free.is_empty():
		city._free_one()
	await get_tree().physics_frame
	rec["come_back"] = place
	me.teleport(main.come_back_at(1, "join"))
	await _wait(5.5)
	var kept: bool = not city.ground_ready(at) and rec.get("come_back") == place
	city.set_physics_process(true)
	await _until(func(): return city.ground_ready(at), 10.0)
	await _wait(1.0)
	var ok: bool = kept and city.ground_ready(at) and me.is_on_floor() and me.global_position.distance_to(at) < 1.0
	# Start the death check on the road even if the old script sent us home.
	me.teleport(at)
	await _wait(0.5)
	return _result("late ground", ok)


func _stolen_check(me: Node) -> bool:
	var save: Node = main.world_save
	var rec: Dictionary = save.record(1)
	var patrol := "base:police_car"
	var car: Node = main.spawn_entity({"id": patrol, "xform": Transform3D(Basis(), me.global_position + Vector3.UP)})
	var thefts: int = Hooks.counts.get("police_car_stolen", 0)
	me._get_in(car, false)
	await _wait(1.0)
	var saved: bool = car.driver_id == 1 and save.save()
	var place: Dictionary = rec.get("come_back", {}).duplicate(true)
	var entry: Dictionary = place.get("car", {})
	var stolen: bool = saved and entry.get("id") == patrol and entry.get("own") == false
	stolen = stolen and Hooks.counts.get("police_car_stolen", 0) == thefts + 1
	car.queue_free()
	await _wait(0.5)
	rec["come_back"] = place
	me.teleport(main.come_back_at(1, "join"))
	await _wait(1.0)
	var returned: Node = main.find_entity(patrol, me.global_position, 7.0)
	if returned == null:
		return _result("stolen car", false)
	me._get_in(returned, false)
	await _wait(1.0)
	print("RETURN patrol record ", entry, " owner ", returned.get_meta("spawned_by", 0),
		" taken by ", returned.get_meta("taken_by", 0))
	stolen = stolen and returned.driver_id == 1 and not returned.has_meta("spawned_by")
	stolen = stolen and returned.get_meta("taken_by", 0) == 1 and Hooks.counts.get("police_car_stolen", 0) == thefts + 1
	_result("stolen car", stolen)
	# Drown the engine between looks. The flood signal must clear the saved car.
	var sheet := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(8, 0.1, 8)
	sheet.mesh = box
	add_child(sheet)
	sheet.global_position = returned.global_position + Vector3.UP * (returned.wade + 0.5)
	HeldWater.hold(sheet)
	await _until(func(): return returned.flooded, 2.0)
	var flooded: bool = returned.flooded and rec.get("come_back", {}).get("car", {}).is_empty()
	sheet.queue_free()
	returned.queue_free()
	await _wait(0.5)
	return _result("flooding", flooded) and stolen


func _edge_check(me: Node) -> bool:
	var city: Node = main.city
	var rec: Dictionary = main.world_save.record(1)
	var road: Vector3 = main.ground(ROAD)
	# One metre inside the last eastern square, with two search corners outside.
	var at: Vector3 = main.ground(Vector3((city.hi.x + 0.5) * city.cell_size - 1.0, 0, 0))
	rec["come_back"] = {"at": [at.x, at.y, at.z], "weapon": GUN, "car": {}}
	me.weapon = ""
	me.teleport(main.come_back_at(1, "join"))
	await _until(func(): return me.is_on_floor() and me.weapon == GUN, 15.0)
	var ok: bool = city.in_map(city.cell_of(at)) and not city.in_map(city.cell_of(at + Vector3.RIGHT * 2.0))
	ok = ok and not city.ground_ready(at) and me.is_on_floor() and me.weapon == GUN
	ok = ok and me.global_position.distance_to(at) < 1.0
	print("RETURN edge target ", at, " player ", me.global_position, " hand ", me.weapon)
	me.teleport(road)
	await _until(func(): return city.ground_ready(road) and me.is_on_floor(), 15.0)
	await _wait(0.5)
	return _result("map edge", ok)


func _dead_check(me: Node) -> bool:
	var save: Node = main.world_save
	var rec: Dictionary = save.record(1)
	var car: Node = main.spawn_entity({"id": CAR, "xform": Transform3D(Basis(), me.global_position + Vector3.UP)})
	me._get_in(car, false)
	await _wait(1.0)
	var driving: bool = car.driver_id == 1 and save.save() and rec.get("come_back", {}).get("car", {}).get("id") == CAR
	main.combat.damage(me, 1000.0)
	var dead: bool = main.combat.is_dead(1)
	var usual: bool = main.come_back_at(1, "join") == main.homes.wake_of(1)
	var saved: bool = save.finish_for_title()
	var file = JSON.parse_string(FileAccess.get_file_as_string(save.folder + "world.json"))
	var gone: bool = file is Dictionary and not file.players[save.keys[1]].has("come_back")
	return _result("dead", driving and dead and usual and saved and gone)


func _return_host() -> void:
	var save: Node = main.world_save
	# The mark can arrive before the guest has finished loading the region.
	await _until(func(): return save.keys.size() == 2 and _from_guest.has("leave"), 200.0)
	var first: Array = save.keys.keys()
	first.erase(1)
	if first.size() != 1 or not _from_guest.has("leave"):
		_finish_return("host", false, "guest did not finish loading in 200 s")
		return
	var id: int = first[0]
	var key: String = save.keys[id]
	var visitor: Node = main.players.get_node(str(id))
	var me: Node = main.local_player()
	var at: Vector3 = main.ground(ROAD)
	visitor.teleport.rpc_id(id, at)
	me.teleport(at + Vector3.RIGHT * 2.0)
	var car: Node = main.spawn_entity({"id": CAR, "color": PAINT, "xform": Transform3D(Basis(), at + Vector3.UP)})
	car.set_meta("spawned_by", 1)
	Net.share("return_car", str(car.name))
	me._get_in(car, true)
	await _until(func(): return car.driver_id == id and visitor.in_car and visitor.weapon == GUN, 10.0)
	if car.driver_id != id or not visitor.in_car or visitor.weapon != GUN:
		_finish_return("host", false, "waiting for the guest at the wheel, driver %s, seated %s, hand %s" %
			[car.driver_id == id, visitor.in_car, visitor.weapon])
		return
	await _wait(1.0)
	var saved: bool = save.save()
	var passenger: Dictionary = save.record(1).get("come_back", {}).duplicate(true)
	var driver: Dictionary = save.record(id).get("come_back", {}).duplicate(true)
	var driver_at: Array = driver.get("at", [])
	var passenger_at: Array = passenger.get("at", [])
	var together: bool = saved and car.seat_of(1) >= 0 and car.driver_id == id
	together = together and driver_at.size() == 3 and passenger_at.size() == 3
	if together:
		var a := Vector3(driver_at[0], driver_at[1], driver_at[2])
		var b := Vector3(passenger_at[0], passenger_at[1], passenger_at[2])
		together = a.distance_to(b) < 0.1
	print("RETURN passenger ", passenger, " driver ", driver, " together ", together)
	together = together and passenger.get("car", {}).is_empty() and driver.get("car", {}).get("id") == CAR
	Net.share("return_leave", true)
	await _until(func(): return not save.keys.has(id), 15.0)
	var record: Dictionary = save.data.players.get(key, {})
	var kept: bool = record.get("come_back", {}).get("car", {}).get("id") == CAR
	# Simulate the passenger returning first, with the old car gone.
	car.queue_free()
	await _wait(0.5)
	save.record(1)["come_back"] = passenger
	me.teleport(main.come_back_at(1, "join"))
	await _wait(1.0)
	Net.share("return_at", passenger.get("at", []))
	print("RETURN guest left")
	await _until(func(): return save.keys.size() == 2 and _from_guest.has("rejoin"), 200.0)
	var peer = save.keys.find_key(key)
	if peer == null or not _from_guest.has("rejoin"):
		_finish_return("host", false, "guest did not finish rejoining in 200 s")
		return
	await _wait(4.0)
	var p: Node = main.players.get_node_or_null(str(peer))
	var cars := _return_cars(me)
	var ok := _result("guest car", kept and peer != id and cars.size() == 1
		and not cars[0].has_meta("spawned_by") and cars[0].get_meta("taken_by", 0) == peer
		and cars[0].get_meta("data").color == PAINT)
	var gap := _flat(p.global_position, me.global_position) if p != null else 0.0
	print("RETURN shared passenger ", me.global_position, " driver ", p.global_position if p != null else "missing",
		" hand ", p.weapon if p != null else "missing")
	ok = _result("shared spot", together and gap >= 0.9 and gap <= 2.1
		and p != null and p.weapon == GUN and record.has("come_back")) and ok
	Net.share("return_checked", true)
	await _wait(0.5)
	save.keep = false
	_finish_return("host", ok, "guest record kept %s, gap %.2f m" % [kept, gap])


func _return_guest(step: String, me: Node) -> void:
	guest_says.rpc_id(1, step, {})
	if step == "leave":
		await _until(func(): return Net.shared.has("return_car"), 10.0)
		var name: String = Net.shared.get("return_car", "")
		await _until(func(): return main.entities.has_node(name), 5.0)
		var car: Node = main.entities.get_node_or_null(name)
		if car == null:
			_finish_return(step, false, "missing car")
			return
		me.weapon = GUN
		me._get_in(car, false)
		await _until(func(): return Net.shared.get("return_leave", false), 15.0)
		_finish_return(step, Net.shared.get("return_leave", false) and me.vehicle == car and me.weapon == GUN, "at the wheel")
		return
	await _until(func(): return Net.shared.get("return_checked", false), 15.0)
	var coords: Array = Net.shared.get("return_at", [])
	var gap := _flat(me.global_position, Vector3(coords[0], coords[1], coords[2])) if coords.size() == 3 else 0.0
	var cars := _return_cars(me)
	var ok: bool = Net.shared.get("return_checked", false) and gap >= 0.9 and gap <= 2.1
	ok = ok and me.is_on_floor() and me.weapon == GUN
	ok = ok and cars.size() == 1 and cars[0].get_meta("data").get("color") == PAINT
	_finish_return(step, ok, "%.2f m from the saved spot, floor %s, hand %s, sedans %d" %
		[gap, me.is_on_floor(), me.weapon, cars.size()])


func _finish_return(step: String, ok: bool, detail: String) -> void:
	print("RETURN ", step, ": ", "PASS" if ok else "FAIL", " (", detail, ")")
	get_tree().quit(0 if ok else 1)


# --- both ---

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": come back, ", what)


func _end() -> void:
	if checks != 7:
		failed += 1
		print("CHECK FAIL: come back, %d verdicts, 7 expected (a step did not run)" % checks)
	print("COMEBACK: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
