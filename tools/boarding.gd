extends Node
## Development tool, both halves: getting into a vehicle from where a player stands beside it,
## the airliner above all (walaby, 2026-12-06: "players cannot enter the airliner").
##     -- --host --boarding --port=24611                  and, beside it,
##     -- --join=127.0.0.1 --boarding --port=24611        (the guest does what the host tells it)
##     -- --host --boarding --boarding-alone              (the host's checks only)
##     -- --host --boarding --boarding-no-doors           the airliner's entrances taken away: must FAIL
## On the airport's runway: a car, the light aircraft and the airliner, each walked up to at its
## door (the airliner's front door, 8 m ahead of its middle), and E pressed (Player._use, what
## the key calls). The player must end up at the wheel, and E again must put them on the
## ground outside the body. Then a guest gets into the airliner at the wheel, the host takes
## its passenger seat beside them, and both get out. Ends with BOARDING: PASS or FAIL.

const AT := Vector3(2000, 0, -400)     # on the runway (tools/vehicles.gd), far from its buildings

var main: Node
var me: Node3D
var failed := 0
var _seat_reports: Dictionary = {}
var _seat_guest := 0
var _seat_passenger := false
var _seat_cars: Array[Node3D] = []
var guest_seen: Dictionary = {}       # what the guest last reported: {in_car, riding, pos}


func run(m: Node) -> void:
	main = m
	name = "BoardingTool"             # (the same path on both copies, for the rpcs)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if not multiplayer.is_server():
		me.velocity = Vector3.ZERO
		me.global_position = _on(Vector3(-20, 0, 30))
		await _wait(120.0)            # the host ends it; this is only a time limit
		_end()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	await _wait(0.5)
	me.velocity = Vector3.ZERO
	me.global_position = _on(Vector3(0, 0, 40))
	await _wait(3.0)                  # the airport is built round the player

	var no_doors := "--boarding-no-doors" in OS.get_cmdline_user_args()
	var airliner: Node3D = null
	# [id, where it stands, where the player walks up to it (its own space)]
	for test in [["base:sedan", Vector3(-40, 0, 0), Vector3(1.6, 0, 0.3)],
			["base:plane", Vector3(40, 0, 0), Vector3(1.4, 0, 0.6)],
			["base:airliner", Vector3(0, 0, 0), Vector3(2.4, 0, 8.0)]]:
		var v: Node3D = main.spawn_entity({"id": test[0], "xform": Transform3D(Basis(), _on(test[1]) + Vector3(0, 0.8, 0)), "transient": true})
		await _wait(2.5)
		if v == null:
			_say(false, "%s can be spawned" % test[0])
			continue
		if no_doors:
			v.entrances = []
		var spot: Vector3 = _on(v.to_global(test[2]) - AT)
		var ok := await _in_and_out(v, spot, str(test[0]))
		if test[0] == "base:airliner":
			airliner = v
			print("BOARDING the airliner's middle is %.1f m from its front door's spot; it has %d entrances, %d passenger seats" % [
				spot.distance_to(v.global_position), v.entrances.size(), v.seats.size()])
		if not ok and test[0] != "base:airliner":
			v.queue_free()

	await _guest_part(airliner)
	_end()


## Walk up to `spot`, press E: at the wheel. E again: out, standing on the ground outside it.
func _in_and_out(v: Node3D, spot: Vector3, what: String) -> bool:
	me.velocity = Vector3.ZERO
	me.global_position = spot
	await _wait(0.6)
	me._use()
	await _wait(0.8)
	var seated: bool = me.vehicle == v and me.in_car and me.riding < 0 and v.driver_id == multiplayer.get_unique_id()
	_say(seated, "%s: E at its door (%.1f m from its middle, reach %.1f m) puts the host at the wheel (in %s, driver %d)" % [
		what, spot.distance_to(v.global_position), v.reach_from(spot), str(me.vehicle.name) if me.vehicle else "nothing", v.driver_id])
	if not seated:
		return false
	me._use()
	await _wait(1.5)
	var out_ok := _outside(v, me.global_position)
	_say(me.vehicle == null and not me.in_car and v.driver_id == 0 and out_ok[0],
		"%s: E again puts the host out on the ground beside it (%s)" % [what, out_ok[1]])
	return true


## Is `p` a body standing on the ground, outside the vehicle's body box?
func _outside(v: Node3D, p: Vector3) -> Array:
	var local: Vector3 = v.to_local(p)
	var half: Vector3 = v.body_size * 0.5
	var inside: bool = absf(local.x) < half.x + 0.2 and absf(local.z) < half.z + 0.2
	var over: float = p.y - float(main.city.surface(p.x, p.z))
	var on_floor: bool = absf(over) < 0.6
	return [not inside and on_floor, "at %s in its own space, %.2f m over the ground" % [local.snapped(Vector3.ONE * 0.1), over]]


## A guest gets into the airliner at the wheel; the host takes the seat beside them; both out.
func _guest_part(v: Node3D) -> void:
	if "--boarding-alone" in OS.get_cmdline_user_args():
		print("BOARDING the guest's half skipped (--boarding-alone)")
		return
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty() or v == null:
		_say(false, "a guest joins to board the airliner (none after %.0f s)" % waited)
		return
	var guest: int = multiplayer.get_peers()[0]
	await _wait(3.0)                  # its player arrives and its stage is built
	var spot: Vector3 = _on(v.to_global(Vector3(-2.4, 0, 8.0)) - AT)      # the right-hand front door
	guest_do.rpc_id(guest, "stand", spot)
	await _wait(1.0)
	guest_do.rpc_id(guest, "use", Vector3.ZERO)
	await _wait(2.0)
	_say(v.driver_id == guest and bool(guest_seen.get("in_car", false)) and int(guest_seen.get("riding", 0)) < 0,
		"a guest who presses E at the airliner's door is at its wheel (driver %d, guest %d, the guest says %s)" % [v.driver_id, guest, guest_seen])
	# The host, at the other door: E beside a player at the wheel is the seat beside them.
	me.velocity = Vector3.ZERO
	me.global_position = _on(v.to_global(Vector3(2.4, 0, 8.0)) - AT)
	await _wait(0.6)
	me._use()
	await _wait(0.8)
	var me_id := multiplayer.get_unique_id()
	_say(me.vehicle == v and me.riding >= 0 and v.seat_of(me_id) == me.riding and v.driver_id == guest,
		"the host, at the other door, takes the airliner's passenger seat beside the guest (seat %d, riders %s, driver %d)" % [me.riding, v.riders, v.driver_id])
	me._use()
	await _wait(1.5)
	var host_out := _outside(v, me.global_position)
	_say(me.vehicle == null and v.seat_of(me_id) < 0 and host_out[0], "the host gets out of the passenger seat onto the ground (%s)" % host_out[1])
	guest_do.rpc_id(guest, "use", Vector3.ZERO)
	await _wait(2.0)
	var gp: Vector3 = guest_seen.get("pos", Vector3.ZERO)
	var guest_out := _outside(v, gp)
	_say(v.driver_id == 0 and not bool(guest_seen.get("in_car", true)) and guest_out[0],
		"the guest gets out of the airliner onto the ground (driver %d, the guest says %s; %s)" % [v.driver_id, guest_seen, guest_out[1]])
	var args := OS.get_cmdline_user_args()
	if "--seat-race-driver" in args or "--seat-race-passenger" in args:
		await _seat_race(guest, "--seat-race-passenger" in args)
	guest_do.rpc_id(guest, "end", Vector3.ZERO)
	await _wait(0.5)


## Opt in on the host with --seat-race-driver or --seat-race-passenger, one fresh pair per role.
## The guest issues real entry requests. The host samples its own seats, never the guest's idea of ownership.
func _seat_race(guest: int, passenger: bool) -> void:
	var mid := Vector3(-22, 0, 24)
	_seat_guest = guest
	_seat_passenger = passenger
	for x: float in [-2.4, 2.4]:
		var car: Node3D = main.spawn_entity({"id": "base:sedan", "transient": true,
			"xform": Transform3D(Basis(), _on(mid + Vector3.RIGHT * x) + Vector3.UP * 0.8)})
		if car == null or car.seats.is_empty():
			_say(false, "seat race needs two sedans with passenger seats")
			return
		_seat_cars.append(car)
	await _wait(2.5)
	var a: Node3D = _seat_cars[0]
	var b: Node3D = _seat_cars[1]
	var role := "passenger" if passenger else "driver"
	print("BOARDING seat race %s A=%s B=%s guest=%d" % [role, a.name, b.name, guest])
	for phase in ["control", "race", "retry"]:
		guest_do.rpc_id(guest, "stand", _on(mid))
		await _wait(1.2)
		_seat_reports.clear()
		_seat_ask.rpc_id(guest, phase, str(a.name), str(b.name), passenger)
		for i in 80:
			if _seat_reports.has(phase):
				break
			await _wait(0.1)
		var r: Dictionary = _seat_reports.get(phase, {})
		var free_a: bool = a.driver_id == 0 and a.seat_of(guest) < 0
		var free_b: bool = b.driver_id == 0 and b.seat_of(guest) < 0
		var target: Node3D = a if phase == "control" else b
		var held: bool = target.seat_of(guest) >= 0 if passenger else target.driver_id == guest
		var ok: bool = r.get("ok", false) and held and (free_b if phase == "control" else free_a)
		if phase == "race":
			ok = r.get("ok", false) and _seat_reports.get("grant", {}).get("ok", false) and free_a and free_b
		_say(ok, "%s %s: host A/B driver,seat %s / %s guest %s" % [role, phase,
			[a.driver_id, a.seat_of(guest)], [b.driver_id, b.seat_of(guest)], r])
		if not ok:
			return
		if phase != "race":
			guest_seen.clear()
			guest_do.rpc_id(guest, "use", Vector3.ZERO)
			await _wait(2.0)
			var exited: bool = not guest_seen.get("in_car", true) and target.driver_id == 0 and target.seat_of(guest) < 0
			_say(exited, "%s %s: guest and host agree on exit" % [role, phase])
			if not exited:
				return


@rpc("authority", "call_remote", "reliable")
func _seat_ask(phase: String, first: String, second: String, passenger: bool) -> void:
	var a: Node3D = main.entities.get_node_or_null(first)
	var b: Node3D = main.entities.get_node_or_null(second)
	if a == null or b == null or a == b or me.vehicle != null or me.in_car or me.riding >= 0:
		_seat_report.rpc_id(1, phase, false, -1)
		return
	var target: Node3D = b if phase == "retry" else a
	var stale: int = me._stale_hold
	me._get_in(target, passenger)
	var pending: bool = (me.pending_ride if passenger else me.pending_vehicle) == target
	var waiting: bool = pending and me.vehicle == null and target.driver_id != me.peer_id and target.seat_of(me.peer_id) < 0
	if phase == "race":
		# No yield between requests. This marker follows both on the same reliable channel.
		me._get_in(b, passenger)
		var replaced: bool = (me.pending_ride if passenger else me.pending_vehicle) == b
		_seat_report.rpc_id(1, "grant", waiting and replaced, 0)
		await _wait(2.0)
		var pending_b: bool = (me.pending_ride if passenger else me.pending_vehicle) == b
		var on_foot: bool = me.vehicle == null and not me.in_car and me.riding < 0
		print("BOARDING race guest on_foot=%s stale_delta=%d" % [on_foot, me._stale_hold - stale])
		var held_a: bool = a.seat_of(me.peer_id) >= 0 if passenger else a.driver_id == me.peer_id
		if on_foot and pending_b and held_a and me._stale_hold == stale:
			print("BOARDING reproduced: guest on foot waiting for B, A still held, no stale release")
		_seat_report.rpc_id(1, phase, on_foot and me._stale_hold > stale, me._stale_hold - stale)
		return
	var frames := 0
	while me.vehicle == null and frames < 180:
		await get_tree().physics_frame
		frames += 1
	await _wait(0.75)
	var right_role: bool = me.riding >= 0 if passenger else me.riding < 0
	_seat_report.rpc_id(1, phase, waiting and frames > 0 and me.vehicle == target and me.in_car and right_role and me._stale_hold == stale, frames)


@rpc("any_peer", "call_remote", "reliable")
func _seat_report(phase: String, ok: bool, count: int) -> void:
	if not multiplayer.is_server() or _seat_cars.size() != 2 or multiplayer.get_remote_sender_id() != _seat_guest:
		return
	if phase == "grant":
		var a: Node3D = _seat_cars[0]
		var b: Node3D = _seat_cars[1]
		var granted: bool = a.seat_of(_seat_guest) >= 0 if _seat_passenger else a.driver_id == _seat_guest
		ok = ok and granted and b.driver_id == 0 and b.seat_of(_seat_guest) < 0
		_say(ok, "same-tick A then B: host granted A only, guest still awaiting B")
	_seat_reports[phase] = {"ok": ok, "count": count}  # stale releases for race, frames to board otherwise


## Guest: the host's word. "stand" at a spot, or "use" (E). Then it says how it is.
@rpc("authority", "call_remote", "reliable")
func guest_do(what: String, at: Vector3) -> void:
	if what == "stand":
		me.velocity = Vector3.ZERO
		me.global_position = at
	elif what == "use":
		me._use()
	elif what == "end":
		_end()
		return
	for i in 50:                      # a second, then say how it is
		await get_tree().physics_frame
	guest_state.rpc_id(1, me.in_car, me.riding, me.global_position)


@rpc("any_peer", "call_remote", "reliable")
func guest_state(in_car: bool, riding: int, pos: Vector3) -> void:
	guest_seen = {"in_car": in_car, "riding": riding, "pos": pos}


## A point `off` from the test's place, on the ground (a little over it).
func _on(off: Vector3) -> Vector3:
	return main.ground(AT + Vector3(off.x, 0.0, off.z)) + Vector3.UP * 0.2


func _say(ok: bool, what: String) -> void:
	print("BOARDING %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	if multiplayer.is_server():
		print("BOARDING: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)
