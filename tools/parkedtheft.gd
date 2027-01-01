extends Node
## Development tool (item 640): taking a parked car is a crime if somebody sees it.
##     -- --host --parkedtheft
## A parked sedan with nobody near: no heat. The same with a pedestrian or an officer watching: two stars
## at once (walaby, 2026-12-19: "it should not start at one if they see you steal a car, a cop car
## moreso"). A police car, watched: three, whether it is parked, a patrol's among the traffic, or a
## unit's with its crew aboard or out on foot. A car the player spawned: none. Stars are read where the screen reads them (Net.shared "heat").
## With --parkedtheft-guest on the host and a guest beside it (-- --join=127.0.0.1 --parkedtheft), the
## guest then steals a sedan and a police car, watched, and says how many stars its own screen has. Then the guest
## sits in a parked car and the host takes it, nobody else about: the guest saw it (two stars, a police car three),
## and not when they only stand by it, nor when the two swap seats in it; and the other way about, the guest taking one
## with the host in it. Last, a third player, a copy this check starts itself, rides in a bus the other two take in turn. --parkedtheft-break=rider (on the host): must FAIL.
## Prints PARKEDTHEFT: PASS or FAIL.
var main: Node
var failed := 0
var thief := 1                   # the peer who steals
var _guest_stars := -1           # what the guest's screen showed, by its own word


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if not multiplayer.is_server():
		_guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:police", 0 if OS.get_cmdline_user_args().has("--parkedtheft-break=police") else 1)   # (the break: police off, the check must FAIL)
	var cops: Node = Hooks.get_node("base_police")
	var me: Node3D = main.local_player()
	await _wait(1.0)
	var res := {}
	res["alone"] = await _take(cops, me, "base:sedan", false, false)
	res["seen"] = await _take(cops, me, "base:sedan", true, false)
	res["seen_cop"] = await _take(cops, me, "base:sedan", true, false, "base:officer")
	res["cop"] = await _take(cops, me, "base:police_car", true, false)
	res["cop_cop"] = await _take(cops, me, "base:police_car", true, false, "base:officer")
	res["patrol"] = await _take(cops, me, "base:police_car", false, false, "", "patrol")
	res["crewed"] = await _take(cops, me, "base:police_car", false, false, "", "crewed")
	res["on_foot"] = await _take(cops, me, "base:police_car", true, false, "base:officer", "on foot")
	res["own"] = await _take(cops, me, "base:sedan", true, true)
	_say(res["alone"][0] == 0.0 and res["alone"][1] == 0, "nobody near: no heat, no star (%s)" % str(res["alone"]))
	_say(res["seen"][1] == 2, "a pedestrian watching a parked car taken: two stars at once (heat, stars: %s)" % str(res["seen"]))
	_say(res["seen_cop"][1] == 2, "an officer watching the same: two stars at once (%s)" % str(res["seen_cop"]))
	for one: Array in [["cop", "parked, a pedestrian watching"], ["cop_cop", "parked, an officer watching"], ["patrol", "a patrol's, taken from its driver in the traffic"],
			["crewed", "a unit's, its crew still aboard"], ["on_foot", "a unit's, its crew out on foot"]]:
		_say(res[one[0]][1] == 3, "a police car (%s): three stars at once (%s)" % [one[1], str(res[one[0]])])
	_say(res["own"][0] == 0.0 and res["own"][1] == 0, "a car the player spawned: no heat, no star (%s)" % str(res["own"]))
	if OS.get_cmdline_user_args().has("--parkedtheft-guest"):
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
		_say(not multiplayer.get_peers().is_empty(), "a guest joined")
		if not multiplayer.get_peers().is_empty():
			await _wait(3.0)
			var gid := multiplayer.get_peers()[0]
			thief = gid
			var pid := _start_third()        # (some 20 s to come in: it is wanted at the end)
			var them: Node3D = main.players.get_node(str(thief))
			var car := await _take(cops, them, "base:sedan", true, false)
			_say(car[1] == 2, "a guest seen taking a car: two stars on the guest's own screen (heat, stars: %s)" % str(car))
			car = await _take(cops, them, "base:police_car", true, false)
			_say(car[1] == 3, "a guest seen taking a police car: three stars on the guest's own screen (%s)" % str(car))
			thief = 1
			var one := await _parked(cops, me, "base:sedan")
			var got := await _ridden(cops, one, gid, 1, true)
			_say(got == [true, true, 2.0, 2], "a parked car with the guest sitting in it taken by the host, nobody else near: the guest saw it, two stars (in the seat, at the wheel, heat, stars: %s)" % str(got))
			got = await _ridden(cops, one, 1, gid, true)
			_say(got == [true, true, 0.0, 0], "the two swap seats in it: no new theft (%s)" % str(got))
			got = await _ridden(cops, one, gid, 1, true)
			_say(got == [true, true, 0.0, 0], "and back again: none (%s)" % str(got))
			await _put_away(one)
			one = await _parked(cops, me, "base:sedan")
			got = await _ridden(cops, one, 1, gid, true)
			_say(got == [true, true, 2.0, 2], "the guest takes one with the host sitting in it: two stars on the guest's own screen (%s)" % str(got))
			await _put_away(one)
			one = await _parked(cops, me, "base:police_car")
			got = await _ridden(cops, one, gid, 1, true)
			_say(got == [true, true, 6.0, 3], "a police car with the guest sitting in it: three stars (%s)" % str(got))
			await _put_away(one)
			one = await _parked(cops, me, "base:sedan")
			got = await _ridden(cops, one, gid, 1, false)
			_say(got == [false, true, 0.0, 0], "the guest standing by, not in it: no star (%s)" % str(got))
			await _put_away(one)
			await _three(cops, me, gid, pid)
			_end.rpc_id(gid)
			await _wait(0.5)
	print("PARKEDTHEFT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## The guest's half: takes the car it is told to, as its own key does, and says what its screen shows.
func _guest_half() -> void:
	print("PARKEDTHEFT guest: in")
	await _wait(290.0)
	get_tree().quit(1)


@rpc("authority", "reliable")
func _steal(car_name: String) -> void:
	var car: Node = null
	for i in 30:
		car = main.entities.get_node_or_null(car_name)
		if car != null:
			break
		await _wait(0.1)
	if car != null:
		main.local_player().pending_vehicle = car
		car.rpc_id(1, "request_enter")
	var stars := 0
	for i in 15:
		await _wait(0.1)
		stars = maxi(stars, int((Net.shared.get("heat", {}) as Dictionary).get(multiplayer.get_unique_id(), 0)))
	_saw.rpc_id(1, stars)


@rpc("authority", "reliable")
func _get_out() -> void:
	var me: Node = main.local_player()
	if me.vehicle != null:
		me._use()


@rpc("any_peer", "reliable")
func _saw(stars: int) -> void:
	_guest_stars = stars


@rpc("authority", "reliable")
func _end() -> void:
	print("PARKEDTHEFT guest: done")
	get_tree().quit(0)


## The third player's own copy of the game. Returns its process id.
func _start_third() -> int:
	var port := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--port="):
			port = a
	return OS.create_process(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "--",
		"--join=127.0.0.1", "--parkedtheft", "--player-secret=parkedtheft-third", "--bake=off"] + ([port] if port != "" else []))


## Three friends: the third stays in the back while the other two take the wheel in turn. In a bus, since a car has one
## seat beside the driver's.
func _three(cops: Node, me: Node3D, gid: int, pid: int) -> void:
	var third := 0
	for i in 360:
		await _wait(0.25)
		for p in main.players.get_children():
			if int(p.peer_id) != 1 and int(p.peer_id) != gid:
				third = int(p.peer_id)
		if third != 0:
			break
	if third == 0:
		_say(false, "a third player joined")
		OS.kill(pid)
		return
	await _wait(4.0)
	var car := await _parked(cops, me, "base:bus")
	_come(third, car, Vector3(-2.5, 0.5, -1.0), true)
	for i in 50:
		await _wait(0.1)
		if car.seat_of(third) >= 0:
			break
	var got := [await _ridden(cops, car, gid, 1, true), await _ridden(cops, car, 1, gid, true), await _ridden(cops, car, gid, 1, true)]
	_say(car.seat_of(third) >= 0 and got == [[true, true, 2.0, 2], [true, true, 0.0, 0], [true, true, 0.0, 0]],
		"three friends, the third in the back all along (%s): two stars when it is first taken, none when the other two swap seats, there and back (%s)" % [car.seat_of(third) >= 0, str(got)])
	await _put_away(car)
	_end.rpc_id(third)
	await _wait(1.0)
	if OS.is_process_running(pid):
		OS.kill(pid)


## A parked car with nobody else about.
func _parked(cops: Node, me: Node3D, id: String) -> Node3D:
	for n in get_tree().get_nodes_in_group("npcs"):
		n.queue_free()
	var at: Vector3 = main.ground(me.global_position + Vector3(0, 0, 8))
	var car: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at), "transient": true})
	await _wait(1.5)
	return car


## Both get out if they are in it. One gets into its passenger seat by their own key's way (or stands by it), then the
## other takes the wheel. Returns [whether the rider was in a seat, whether the other got the wheel, the heat it gave
## them, the most stars their own screen showed].
func _ridden(cops: Node, car: Node3D, rider: int, driver: int, rides: bool) -> Array:
	for who in [rider, driver]:
		if who == 1:
			_get_out()
		else:
			_get_out.rpc_id(who)
	for i in 30:
		await _wait(0.1)
		if car.driver_id == 0 and car.seat_of(rider) < 0 and car.seat_of(driver) < 0:
			break
	await _wait(0.5)
	_come(rider, car, Vector3(-2.5, 0.5, 0.0), rides)
	_come(driver, car, Vector3(2.5, 0.5, 0.0), false)
	for i in 50:
		await _wait(0.1)
		if car.seat_of(rider) >= 0:
			break
	await _wait(0.5)
	var sat: bool = car.seat_of(rider) >= 0
	cops.heat.erase(driver)
	cops._crime_at.clear()
	cops._last_unit[driver] = cops._now() + 5.0      # (no unit is sent for the moment the stars are read)
	_guest_stars = -1
	if driver == 1:
		main.local_player()._get_in(car, false)
	else:
		_steal.rpc_id(driver, str(car.name))
	var stars := 0
	var heat := 0.0
	for i in (12 if driver == 1 else 40):
		await _wait(0.1)
		heat = maxf(heat, float(cops.heat.get(driver, 0.0)))
		if driver == 1:
			stars = maxi(stars, int((Net.shared.get("heat", {}) as Dictionary).get(1, 0)))
		elif _guest_stars >= 0:
			stars = _guest_stars
			break
	var wheel: bool = car.driver_id == driver
	cops.heat.erase(driver)
	await _wait(1.0)                     # (their stars off the screen before the next)
	return [sat, wheel, heat, stars]


func _put_away(car: Node3D) -> void:
	_get_out.rpc()
	_get_out()
	await _wait(1.0)
	if is_instance_valid(car):
		car.queue_free()
	await _wait(0.5)


func _come(who: int, car: Node3D, off: Vector3, rides: bool) -> void:
	if who == 1:
		_come_and_ride(str(car.name), car.global_position + off, rides)
	else:
		_come_and_ride.rpc_id(who, str(car.name), car.global_position + off, rides)


@rpc("authority", "reliable")
func _come_and_ride(car_name: String, at: Vector3, rides: bool) -> void:
	var me: Node = main.local_player()
	me.teleport(at)
	await _wait(0.8)
	var car: Node = main.entities.get_node_or_null(car_name)
	if rides and car != null:
		me._get_in(car, true)


## Take one. Returns [the heat it gave, the most stars shown in the second after].
func _take(cops: Node, me: Node3D, id: String, witness: bool, own: bool, who: String = "base:pedestrian", driven: String = "") -> Array:
	for n in get_tree().get_nodes_in_group("npcs"):
		n.queue_free()
	cops.heat.erase(thief)
	cops._crime_at.clear()
	var gone := 0.0
	while (Net.shared.get("heat", {}) as Dictionary).has(thief) and gone < 3.0:      # (the last one's stars off the screen first)
		await _wait(0.1)
		gone += 0.1
	var at: Vector3 = main.ground(me.global_position + Vector3(0, 0, 8))
	var car: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at), "transient": true})
	if own:
		car.set_meta("spawned_by", 1)
	var w: Node3D = null
	if witness:
		w = main.spawn_entity({"id": who, "xform": Transform3D(Basis(), main.ground(at + Vector3(5, 0, 0))), "transient": true, "fighter": false})
	await _wait(1.5)
	if thief == 1:
		me.global_position = at + Vector3(0, 1.5, -2.5)
	else:
		me.teleport.rpc_id(thief, at + Vector3(0, 1.0, -2.5))
		await _wait(0.7)
	await _wait(0.3)
	var ambient: Node = Hooks.get_node("base_ambient")
	if driven == "patrol":             # handed to the traffic, as its own patrols are
		car.autopilot = true
		car.add_to_group("patrols")
		var off := Vector2i(-9999, -9999)      # (on no road of the map: only the traffic's own look at who sits in it is wanted)
		ambient.cars.append({"node": car, "a": off, "b": off, "next": off, "from": Vector3.ZERO, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0,
			"dodge": 0.0, "side": 1.0, "lane": -1, "half": 2.5})
	elif driven != "":                 # one the police sent after somebody
		car.autopilot = true
		cops.units.append({"node": car, "target": 1, "row": cops.row_of(1), "crew_in": 2 if driven == "crewed" else 0, "crew": [w] if w != null else [], "stuck": 0.0, "reverse": 0.0,
			"idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": false})
	var heat := 0.0
	var stars := 0
	if thief == 1:
		car.request_enter()
		await get_tree().physics_frame
		heat = float(cops.heat.get(1, 0.0))
		for i in 10:
			await _wait(0.1)
			stars = maxi(stars, int((Net.shared.get("heat", {}) as Dictionary).get(1, 0)))
	else:
		_guest_stars = -1
		_steal.rpc_id(thief, str(car.name))
		for i in 60:
			await _wait(0.1)
			heat = maxf(heat, float(cops.heat.get(thief, 0.0)))
			if _guest_stars >= 0:
				break
		stars = _guest_stars
	cops.heat.erase(thief)
	for u in cops.units.duplicate():     # whoever was sent goes, so each theft is seen by its own witness alone
		for o in u["crew"]:
			if is_instance_valid(o):
				o.queue_free()
		if is_instance_valid(u["node"]) and u["node"] != car:
			u["node"].queue_free()
		cops.units.erase(u)
	if thief != 1:                       # the guest gets out by their own key before the car goes
		_get_out.rpc_id(thief)
		for i in 30:
			await _wait(0.1)
			if car.driver_id == 0:
				break
		await _wait(0.5)
	if is_instance_valid(car):
		car.driver_id = 0
		car.queue_free()
	if w != null and is_instance_valid(w):
		w.queue_free()
	return [heat, stars]


func _say(ok: bool, what: String) -> void:
	print("PARKEDTHEFT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
