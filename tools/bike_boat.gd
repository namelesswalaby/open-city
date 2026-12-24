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
## Then who is aboard is not run over by what carries them (core/combat.gd, _run_over):
##   B7 the perimeter's beam on again, the host standing on the deck: the boat is drawn back over the
##      edge at 14 m/s. The host is still on the deck, unhurt, not thrown down, and the boat stays
##      within 0.3 m of the height it floats at. The height is watched while it is afloat, until 2 m of
##      water: the beam's 150 m reach past the shore here, and a boat on a beach floats at no height. The host
##      is watched until the beam lets go, the beach included.
##   B8 the same with the guest on the deck.
##   B9, B10 the host on the deck is still run over by another boat, and by a car.
##   B11 a car on land still runs over somebody on foot.
##   B12 the houseboat itself at speed still runs over somebody who is not aboard it.
##   B13 the host standing on the roof of a bus that gathers speed to 12 m/s, and B14 the guest on the roof
##       of one the host has the wheel of: still on it, unhurt, not thrown down. The roof, since a bus is
##       solid right through (counted at B13): in Iteration 1150 they stood inside that solid, where no
##       player can walk, and what the check then saw was the solid throwing them out.
## Made faults, on the host: --bikeboat-break (a hull is no ground, as before): B1, B2, B4 and B6 must
## FAIL. --bikeboat-break=deck (a boat runs over who stands on it, as before): B7 and B8 must FAIL.
## --bikeboat-break=roof (a bus hits who is on its roof, too): B13 and B14 must FAIL. These two are put into
## the running script from here (FAULTS): the game's own code has no switch for them.
## --bikeboat-break=thrown (the check itself throws the boat up and over once a bike stands on it): B1 and B2 must FAIL.
## Ends with BIKEBOAT: PASS or FAIL.

const PID := "_test_bb"
const VEHICLE := "base:houseboat"
const MOTORCYCLE := "base:motorcycle"
const ASKER := Vector3(-0.9, -0.35, 4.6)       # on the fore deck, in the hull's space
const SHALLOW := 2.0                           # metres of water under the boat at which B7 and B8 have seen enough
const ON_BUS := Vector3(0.0, 3.08, 2.5)         # just over a bus's roof (3.03), near its front
const FAULTS := {
	"deck": {"if p.aboard != \"\" and p.aboard == String(v.name)": "if false and p.aboard == String(v.name)"},
	"roof": {"if p.aboard != \"\" and p.aboard == String(v.name)": "if false and p.aboard == String(v.name)", "or at.y > 2.2:": "or at.y > 9.0:"},
}
const SPOT := Vector3(0.75, 0.6, 5.6)          # 1 m over the deck beside them

var main: Node
var me: Node3D
var hull: Node3D
var told: Array = []
var failed := 0
var checks := 0
var _said := {}
var _hits: Array = []           # the vehicle of each time a player was run over (B7 on)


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
	# from there at 14 m/s: on again for B7 and B8. --keep-perimeter leaves it on from the start: FAIL.
	if not OS.get_cmdline_user_args().has("--keep-perimeter"):
		Rules.set_value("base:perimeter", false)
	_fault()
	Hooks.on("player_told", func(i): told.append(str(i.get("text", ""))))
	Hooks.on("player_run_over", func(i): _hits.append(i["vehicle"]))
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
		if OS.get_cmdline_user_args().has("--bikeboat-break=thrown"):
			hull.linear_velocity = Vector3.UP * 8.0
			hull.angular_velocity = hull.global_basis.z * 3.0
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
	await _clear(_aboard_vehicles())
	if guest != 0:                              # (not left on the deck, or in the water under it)
		_ashore.rpc_id(guest)
	await _edge("B7", 1, spot, level)
	if guest != 0:
		await _edge("B8", guest, spot, level)
		_ashore.rpc_id(guest)
	await _others(spot, level)
	await _bus("B13", 1)
	if guest != 0:
		await _bus("B14", guest)
		_leave.rpc_id(guest)
	_end()


## The beam draws the boat back over the edge with `peer` standing on its fore deck.
func _edge(tag: String, peer: int, spot: Vector3, level: float) -> void:
	await _back_at(spot, level)
	await _well(peer)
	var p: Node3D = main.players.get_node_or_null(str(peer))
	if peer == 1:
		_put(me, ASKER)
	else:                                       # (the host off the boat and to one side: in its way they lift it as it goes over them)
		me.teleport(Vector3(spot.x + 60.0, level + 1.0, spot.z))
		_stand_aboard.rpc_id(peer, hull.global_position)
	await _until(func(): return p.aboard == String(hull.name), 15.0)
	await _wait(1.0)
	var on: bool = p.aboard == String(hull.name)
	var had: float = main.combat.health_of(peer)
	var began: Vector3 = hull.global_transform.affine_inverse() * p.global_position
	_hits.clear()
	Rules.set_value("base:perimeter", true)
	var fast := 0.0
	var off := 0.0
	var least := had
	var down := false
	var near := 1000.0
	var t := 0.0
	var slid := 0.0
	var ashore := false
	var afloat := 0.0                           # seconds until the water under it was SHALLOW
	var beam: Node = Hooks.get_node("base_perimeter")
	while t < 1.0 or (t < 15.0 and not beam._holds.is_empty()):
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		fast = maxf(fast, Vector2(hull.linear_velocity.x, hull.linear_velocity.z).length())
		if peer != 1:
			near = minf(near, me.global_position.distance_to(hull.global_position))
		ashore = ashore or main.city.height(hull.global_position.x, hull.global_position.z) >= level - SHALLOW
		if not ashore:
			afloat = t
			slid = maxf(slid, began.distance_to(hull.global_transform.affine_inverse() * p.global_position))
			if absf(hull.global_position.y - _rest(level)) > absf(off):
				off = hull.global_position.y - _rest(level)
		least = minf(least, main.combat.health_of(peer))
		down = down or str(p.stance) == "bail"
	var now: Vector3 = hull.global_transform.affine_inverse() * p.global_position
	Rules.set_value("base:perimeter", false)
	_check(on and afloat > 5.0 and fast > 10.0 and _hits.is_empty() and least >= had and not down and p.aboard == String(hull.name) and slid < 1.0 and absf(off) <= 0.3,
		"%s the beam draws the boat back (up to %.1f m/s, for %.1f s, afloat for %.1f) with the %s standing on its deck: aboard before %s, at the end %s, moved %.2f m on it afloat and %.2f by the end, run over %d times, thrown down %s, health %.0f, at the least %.0f; the boat, afloat, at most %+.2f m off the height it floats at (0.3)%s" % [
		tag, fast, t, afloat, "host" if peer == 1 else "guest", on, p.aboard == String(hull.name), slid, now.distance_to(began), _hits.size(), down, had, least, off, "" if peer == 1 else "; the host never nearer than %.0f m" % near])


## Being aboard one is no shield from anything else.
func _others(spot: Vector3, level: float) -> void:
	for one: Array in [["B9", "base:motorboat", "another boat"], ["B10", "base:sedan", "a car"]]:
		await _back_at(spot, level)
		await _well(1)
		_put(me, ASKER)
		await _until(func(): return me.aboard == String(hull.name), 5.0)
		await _wait(0.5)
		var on: bool = me.aboard == String(hull.name)
		_hits.clear()
		var from: Vector3 = ASKER + Vector3(0.0, 0.5, float(Mods.defs[one[1]]["body"][2]) * 0.5 + 1.2)
		var other: Node3D = main.spawn_entity({"id": one[1], "xform": hull.global_transform * Transform3D(Basis(Vector3.UP, PI), from), "transient": true})
		other.linear_velocity = hull.global_basis * Vector3(0.0, 0.0, -12.0)
		await _wait(1.0)
		_check(on and _hits.any(func(h): return h == other), "%s the host aboard the houseboat (%s) and %s comes over its deck at 12 m/s: run over by it %d times, health %.0f" % [one[0], on, one[2], _hits.count(other), main.combat.health_of(1)])
		await _clear([other])
	await _well(1)
	me.teleport(main.ground(Vector3(0, 0, 150)) + Vector3.UP * 0.1)
	await _wait(1.0)
	_hits.clear()
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), me.global_position + Vector3(0, 0.3, -6)), "transient": true})
	car.linear_velocity = Vector3(0, 0, 9)
	await _wait(1.0)
	_check(_hits.any(func(h): return h == car), "B11 a car on land at 9 m/s and the host on foot: run over by it %d times, health %.0f" % [_hits.count(car), main.combat.health_of(1)])
	await _clear([car])
	await _back_at(spot, level)
	await _well(1)
	_put(me, Vector3(0.0, 0.0, float(hull.body_size.z) * 0.5 + 1.5))
	for i in 3:
		await get_tree().physics_frame
	var off: bool = me.aboard == ""
	_hits.clear()
	hull.linear_velocity = hull.global_basis * Vector3(0.0, 0.0, 9.0)
	await _wait(1.0)
	_check(off and _hits.any(func(h): return h == hull), "B12 the houseboat at 9 m/s and the host in the water before it (not aboard: %s): run over by it %d times, health %.0f" % [off, _hits.count(hull), main.combat.health_of(1)])


func _fault() -> void:
	for a in OS.get_cmdline_user_args():
		var fault: Dictionary = FAULTS.get(a.trim_prefix("--bikeboat-break="), {}) if a.begins_with("--bikeboat-break=") else {}
		if fault.is_empty():
			continue
		var script: GDScript = main.combat.get_script()
		for was: String in fault:
			if not script.source_code.contains(was):
				failed += 100                         # (not one of the counted lines)
				print("BIKEBOAT FAIL: the made fault does not find its place: %s" % was)
			script.source_code = script.source_code.replace(was, fault[was])
		print("BIKEBOAT the made fault is in: %s" % (script.reload(true) == OK))


## `peer` stands on a bus's roof while it gathers speed. High over the map and with no weight, on a straight
## line: nothing but the bus itself is there to meet them. The guest's has the host at its wheel.
func _bus(tag: String, peer: int) -> void:
	await _well(peer)
	await _well(1)
	var bus: Node3D = main.spawn_entity({"id": "base:bus", "xform": Transform3D(Basis(), Vector3(0, 300, -600)), "transient": true})
	bus.gravity_scale = 0.0
	await get_tree().physics_frame
	await get_tree().physics_frame
	if peer == 1:
		me.teleport(bus.global_transform * ON_BUS)
		var space := bus.get_world_3d().direct_space_state
		var box: AABB = bus.get_meta("inside")
		var free := 0
		for ix in 7:
			for iy in 9:
				for iz in 17:
					var q := PhysicsPointQueryParameters3D.new()
					q.position = bus.global_transform * (box.position + box.size * Vector3(ix / 6.0, iy / 8.0, iz / 16.0))
					free += int(not space.intersect_point(q).any(func(h): return h["collider"] == bus))
		_check(free == 0, "B13 a bus is solid where its riders are drawn: %d of 1071 points there are free (any: somebody may be able to stand in it, and that wants a line here)" % free)
	else:
		me.teleport(bus.global_transform * Vector3(-3.0, 1.0, 4.0))
		me.pending_vehicle = bus
		bus.rpc_id(1, "request_enter")
		_stand_on.rpc_id(peer, String(bus.name))
	var p: Node3D = main.players.get_node_or_null(str(peer))
	var there := func() -> bool:
		var at: Vector3 = bus.global_transform.affine_inverse() * p.global_position
		return absf(at.x) < 1.25 and absf(at.z) < 5.4 and at.y > 2.9 and at.y < 3.4
	await _until(there, 15.0)
	await _wait(1.0)
	var on: bool = there.call()
	var wheel := int(bus.driver_id)
	var had: float = main.combat.health_of(peer)
	var least := had
	var down := false
	_hits.clear()
	for i in 240:
		await get_tree().physics_frame
		bus.linear_velocity = Vector3(0, 0, minf(12.0, i * 0.1))
		bus.angular_velocity = Vector3.ZERO
		least = minf(least, main.combat.health_of(peer))
		down = down or str(p.stance) == "bail"
	var end: Vector3 = bus.global_transform.affine_inverse() * p.global_position
	_check(on and there.call() and wheel == (0 if peer == 1 else 1) and _hits.is_empty() and least >= had and not down,
		"%s the %s on the roof of a bus (%s at its wheel) that gathers speed to %.1f m/s: on it before %s, after it at %s in the bus's space, run over %d times, thrown down %s, health %.0f, at the least %.0f" % [
		tag, "host" if peer == 1 else "guest", "nobody" if wheel == 0 else "the host" if wheel == 1 else "the guest", bus.linear_velocity.length(), on, end.snapped(Vector3.ONE * 0.01), _hits.size(), down, had, least])
	if me.vehicle == bus:
		me._use()
		await _wait(0.5)
	me.teleport(main.ground(Vector3(0, 0, 150)) + Vector3.UP * 0.1)
	if peer != 1:
		_ashore.rpc_id(peer)
	await _wait(0.5)
	await _clear([bus])


## The boat where it was put first, upright and still.
func _back_at(spot: Vector3, level: float) -> void:
	hull.autopilot = false
	hull.in_throttle = 0.0
	hull.in_steer = 0.0
	hull.global_transform = Transform3D(Basis(Vector3.UP, deg_to_rad(30.0)), Vector3(spot.x, _rest(level), spot.z))
	hull.linear_velocity = Vector3.ZERO
	hull.angular_velocity = Vector3.ZERO
	await _wait(4.0)                               # (longer than the beam's own rest after it has let one go)


## On their feet with full health, whatever was done to them.
func _well(peer: int) -> void:
	if main.combat._dead.has(peer):
		main.combat._dead[peer] = 0.0
		main.combat._asked[peer] = true
		await _until(func(): return not main.combat._dead.has(peer), 5.0)
	var p: Node3D = main.players.get_node_or_null(str(peer))
	await _until(func(): return str(p.stance) != "bail", 10.0)
	main.combat.heal(peer)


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
func _ashore() -> void:
	me.teleport(main.ground(Vector3(0, 0, 130)) + Vector3.UP * 0.1)


## Onto the fore deck once this machine has the boat where the host has put it.
@rpc("authority", "reliable")
func _stand_aboard(at: Vector3) -> void:
	for i in 10:
		if hull != null and hull.global_position.distance_to(at) < 0.5:
			me.teleport(hull.global_transform * ASKER)
		await _wait(1.0)
		if hull != null and me.aboard == String(hull.name):
			break
	print("BIKEBOAT guest: aboard '%s', the boat %.2f m from where the host has it" % [me.aboard, hull.global_position.distance_to(at) if hull != null else -1.0])


@rpc("authority", "reliable")
func _stand_on(bus: String) -> void:
	var at := Vector3.INF
	for i in 10:
		for b in get_tree().get_nodes_in_group("walkable"):
			if String(b.name) == bus:
				at = b.global_transform.affine_inverse() * me.global_position
				if absf(at.x) > 1.25 or absf(at.z) > 5.4 or absf(at.y - ON_BUS.y) > 0.3:
					me.teleport(b.global_transform * ON_BUS)
		await _wait(0.5)
	print("BIKEBOAT guest: asked onto the roof of '%s', at %s in its space" % [bus, at.snapped(Vector3.ONE * 0.01)])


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
	var want := 13 if OS.get_cmdline_user_args().has("--bikeboat-solo") else 17
	if checks != want:
		failed += 1
		print("BIKEBOAT FAIL: %d verdicts, %d expected (a step did not run)" % [checks, want])
	print("BIKEBOAT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)
