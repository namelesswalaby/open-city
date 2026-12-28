extends Node
## --host --map=base:region --roadstop. Add --stop-pair to wait for a guest with the same flags.
## --roadstop-break=motion lets a rolling vehicle use a pump. The rolling check must fail.

var main: Node
var stop: Node
var n := 0
var bad := 0
var guest_ready := 0
var guest_done := false
var guest_ok := false


func check(ok: bool, title: String) -> void:
	n += 1
	if not ok:
		bad += 1
	print("STOPCHECK ", "ok " if ok else "FAIL ", title)


func run(m: Node) -> void:
	main = m
	stop = m.road_stop
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if not multiplayer.is_server():
		_guest()
		return
	var p: Node = main.local_player()
	if stop.pumps.size() != 80:
		check(false, "expected --map=base:region and 80 pumps")
		_end()
		return
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:police", 0)
	var broken := OS.get_cmdline_user_args().has("--roadstop-break=motion")
	if broken:
		stop.cfg.standstill = 20
	print("STOPCHECK host started")
	if OS.get_cmdline_user_args().has("--stop-pair"):
		await _pair()
		_end()
		return
	var v: Node3D = _truck()
	var e = main.economy
	var peer := multiplayer.get_unique_id()
	e.force = 1
	var key: String = stop._account(peer)
	var cash: int = e.purse(key)
	var kept: int = e.sum_kept()
	var vname := str(v.name)
	p.set_physics_process(false)
	v.set_physics_process(false)
	var start := Vector3(800, 16.05, 5297.6)
	var unique := {}
	var found := {}
	for i in stop.pumps.size():
		var pt: Vector3 = stop.pumps[i]
		unique[pt] = true
		# Put the car just to the right of each dispenser. The closer dispenser must win.
		v.global_position = pt + Vector3(2.35, 0.05, 0)
		if stop.bay(v) == i:
			found[i] = true
	check(unique.size() == 80 and found.size() == 80, "all %d nozzle positions have a reachable selection" % found.size())
	v.global_position = start
	var index: int = stop.bay(v)
	check(index >= 0 and v.fuel_gallons == 12 and v.fuel_capacity == 24, "Borg starts at 12/24")
	stop.request(1, index, vname, 1)
	check(stop.jobs.is_empty(), "no driver")
	v.driver_id = peer
	p.vehicle = v
	p.riding = -1
	p.in_car = true
	p.global_position = start
	stop.request(1, index, "not this car", 2)
	stop.request(1, index + 2, vname, 3)
	check(stop.jobs.is_empty(), "wrong car or pump refused")
	v.linear_velocity = Vector3(0,0,4)
	check(stop.bay(v) == -1, "rolling past a pump")
	v.linear_velocity = Vector3.ZERO
	stop._physics_process(0.11)
	check(stop._board.visible and not stop.press(p), "pump prompt leaves ordinary exit alone")
	stop._choice = 1
	stop._serial = 3
	Input.action_press("handbrake")
	var used: bool = stop.press(p)
	Input.action_release("handbrake")
	check(used and stop.jobs.has(peer), "handbrake with use begins a short fill")
	stop._tick_orders(0.25)
	check(v.fuel_gallons == 12 and e.purse(key) == cash, "no advance charge")
	v.global_position.z += 6
	stop._tick_orders(6.0)
	check(stop.jobs.is_empty() and e.purse(key) == cash and v.fuel_gallons == 12, "driving off cancels")
	v.global_position = start
	stop.request(1, index, vname, 5)
	stop.request(-1, 0, "", 6)
	check(stop.jobs.is_empty() and e.purse(key) == cash, "manual cancellation")
	stop.request(1, index, vname, 7)
	stop.request(1, index, vname, 8)
	stop._tick_orders(5)
	stop.request(1, index, vname, 7)
	stop._tick_orders(5)
	check(v.fuel_gallons == 17 and e.purse(key) == cash - 15 and e.balance(stop.TILL) == 15, "one fill and one transfer despite duplicate press and replay")
	stop.request(0, index, vname, 9)
	v.driver_id = 0
	stop._tick_orders(6)
	check(v.fuel_gallons == 17 and stop.jobs.is_empty(), "driver change cancels the pending full tank")
	v.driver_id = peer
	var keep: float = v.health
	v.tyres = 0.35
	stop.request(2, index, vname, 10)
	stop._tick_orders(4)
	stop.request(2, index, vname, 11)
	check(is_equal_approx(v.tyres, 1.0) and v.health == keep and e.purse(key) == cash - 23 and stop.jobs.is_empty(), "only tyres repaired, healthy tyres cost nothing")
	e.move("purse:" + key, "town", e.purse(key), "test")
	stop.request(0, index, vname, 12)
	check(stop.jobs.is_empty() and v.fuel_gallons == 17 and e.purse(key) == 0, "insufficient cash")
	e.force = 0
	stop.request(0, index, vname, 13)
	stop._tick_orders(5)
	stop.request(0, index, vname, 14)
	check(v.fuel_gallons == 24 and e.balance(stop.TILL) == 23 and stop.jobs.is_empty(), "money off, full tank, no second charge")
	v.driver_id = 0
	p.vehicle = null
	p.in_car = false
	var full: float = main.combat.max_health()
	main.combat.health[peer] = full - 10
	p.global_position = Vector3(776, 16.1, 5497.5)
	stop.request(3, 0, "", 15)
	check(main.combat.health_of(peer) == full - 10, "staff side refused")
	p.global_position = Vector3(776, 16.1, 5493)
	p.rotation.y = PI
	stop._serial = 15
	var offer: Dictionary = main.offers.press(p, "use")
	check(offer.get("verb") == "meal" and main.combat.health_of(peer) == full and p.weight_gain_lb == 0, "tacos use the normal offer and heal to the cap")
	e.force = 1
	e.move("town", "purse:" + key, 10, "test")
	main.offers.press(p, "use")
	check(p.weight_gain_lb == 1 and e.purse(key) == 4 and p.body_mesh.scale.x > 1.0, "full health adds a pound and changes the visible body")
	p.global_position = Vector3(803, 16.1, 5492)
	main.offers.press(p, "use")
	check(p.weight_gain_lb == 1.5 and e.purse(key) == 1, "jerky at its own counter")
	main.offers.press(p, "use")
	check(p.weight_gain_lb == 1.5 and e.purse(key) == 1, "no unpaid weight")
	check(e.sum_kept() == kept and e.balance(stop.TILL) == 32, "till and all balances reconcile")
	var saved: float = main.world_save.record(peer).get("weight_gain_lb", -1)
	stop._size(peer, 0)
	stop._joined(peer, key)
	check(saved == 1.5 and p.weight_gain_lb == 1.5, "weight restores from the host's player record")
	_end()


func _truck() -> Node3D:
	var v: Node3D = main.spawn_entity({"id": "base:borg_220", "transient": true,
		"xform": Transform3D(Basis.IDENTITY, Vector3(800, 16.05, 5297.6))})
	v.freeze = true
	return v


@rpc("any_peer", "call_remote", "reliable")
func ready_here() -> void:
	if multiplayer.is_server():
		guest_ready = multiplayer.get_remote_sender_id()


@rpc("any_peer", "call_remote", "reliable")
func saw_fill(ok: bool) -> void:
	if multiplayer.is_server() and multiplayer.get_remote_sender_id() == guest_ready:
		guest_ok = ok
		guest_done = true


func _pair() -> void:
	var until := Time.get_ticks_msec() + 100000
	while guest_ready == 0 and Time.get_ticks_msec() < until:
		await get_tree().process_frame
	check(guest_ready > 1, "guest joined")
	if guest_ready == 0:
		return
	var v: Node3D = _truck()
	v.set_physics_process(false)
	v.driver_id = guest_ready
	main.economy.force = 0
	_try_guest.rpc_id(guest_ready, str(v.name), stop.bay(v))
	until = Time.get_ticks_msec() + 55000
	while not guest_done and Time.get_ticks_msec() < until:
		await get_tree().process_frame
	check(guest_done and guest_ok and v.fuel_gallons == 17, "guest sees the host's five gallon fill and receipt")
	if multiplayer.get_peers().has(guest_ready):
		_end_guest.rpc_id(guest_ready, bad == 0)
		await get_tree().create_timer(0.4).timeout


func _guest() -> void:
	ready_here.rpc_id(1)


@rpc("authority", "call_remote", "reliable")
func _try_guest(car: String, index: int) -> void:
	stop._order(1, index, "wrong car")
	stop._order(1, index, car)
	var until := Time.get_ticks_msec() + 40000
	while Time.get_ticks_msec() < until:
		for v in get_tree().get_nodes_in_group("vehicles"):
			if str(v.name) == car and v.fuel_gallons == 17 and "+5 gal" in stop.receipt:
				saw_fill.rpc_id(1, true)
				return
		await get_tree().process_frame
	saw_fill.rpc_id(1, false)


@rpc("authority", "call_remote", "reliable")
func _end_guest(ok: bool) -> void:
	check(ok, "receipt and tank replicated")
	_end()


func _end() -> void:
	print("ROADSTOP: %s (%d checks, %d failed)" % ["PASS" if bad == 0 else "FAIL", n, bad])
	get_tree().quit(0 if bad == 0 else 1)
