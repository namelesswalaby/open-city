extends Node
## Development tool: who the police can take hold of (mods/base/scripts/police.gd,
## "arrest_from_vehicle"; walaby, 2026-12-05: "Cops are able to arrest a player driving
## a tank by touching the tank").
##     -- --host --arrest
## First the rule, case by case, with real vehicles and a real officer beside them
## (`hold_refused`): on foot within reach, yes; at a stopped car's door, yes; at its
## bonnet, no; at the door of one that is moving, no; at a tank's door, never; a vehicle
## far heavier than the officer, never. Then the whole thing, as play has it: two
## officers on the player who sits in a tank get nowhere in six seconds and call for
## more (the heat goes up to "call_level"); the same two at a stopped saloon's door
## make the arrest; and the same at a saloon that keeps rolling do not. Last, a hold
## that was running when the player died, or when the police were turned off, is gone
## with the heat, from the host and from what it shares (item 313).
## And a car on the move is left alone (item 584; walaby's player, 2026-12-17: officers on foot still try to
## seize the car while it is driven): on a floor of its own high over the map, two officers near its way
## as it is driven past at 8 m/s (with fists, then with guns), as it slows from 8 to a stop, standing
## (met from its sides, and from behind, where they must walk round it and not push it along), and pulling away
## from under their hands. Nobody touches it at "stopped_below" (1.0 m/s) or more; stopped, the arrest is made.
## With --arrest-guest on the host and a guest beside it (-- --join=127.0.0.1 --arrest), a guest then drives
## past them, stops and is arrested at the wheel; pulls away; and is arrested in the passenger's seat of a stopped
## car the host drives. It says what its own screen showed. (These alone: the cases above are run without it.)
## With --arrest-steps as well: only a van, for the host's own player and then for a guest: getting in and out of it beside an
## officer, step by step, and whether the police 7 m and 45 m off, and the helicopter, see who sits in it.
## Made fault: --arrest-break=owncar (police.gd asks the player's own "vehicle", which a guest's is not known by
## on the host: no guest is arrested in a car, as before) must FAIL. So must --arrest-break=grab
## (core/npc.gd: they go straight at the car, moving or not), and with --arrest-steps --arrest-break=between.
## Ends with ARREST: PASS or FAIL.

var main: Node
var cops: Node
var me: Node3D
var failed := 0
var busted := 0
var spawned: Array = []
const FLOOR := 300.0              # the floor of its own is this high over the map
const SETTLE := 0.35              # s: on a guest's screen the officers are shown a little late, its own car is not
var _seen_by_guest: Dictionary = {}   # the guest's own word on what its screen showed


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		await _guest_half()
		return
	cops = Hooks.get_node("base_police")
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	Hooks.on("player_busted", func(_info): busted += 1)
	await _wait(1.5)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	await _wait(0.5)
	var home: Vector3 = me.global_position
	var rule: Dictionary = cops.response.get("arrest_from_vehicle", {})
	_say(not rule.is_empty() and cops.has_method("hold_refused"), "the police file says when someone in a vehicle can be taken: %s" % [rule])
	if not cops.has_method("hold_refused"):
		print("ARREST: FAIL (%d)" % failed)
		get_tree().quit(1)
		return

	if OS.get_cmdline_user_args().has("--arrest-guest"):
		_floor()
		await _guest_drives()
		print("ARREST: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit(0 if failed == 0 else 1)
		return

	# --- the rule, case by case ---
	var o: Node3D = _officer(home + Vector3(1.0, 0, 0))
	await _wait(0.6)
	o.freeze = true
	o.global_position = me.global_position + Vector3(1.2, 0, 0)
	_say(cops.hold_refused(o, me, 0.0) == "", "on foot, an officer 1.2 m away has hold (%s)" % cops.hold_refused(o, me, 0.0))
	_say(cops.hold_refused(o, me, 6.0) == "too fast", "on foot, running at 6 m/s, nobody has hold (%s)" % cops.hold_refused(o, me, 6.0))

	var sedan: Node3D = await _get_in("base:sedan", home + Vector3(0, 0, 10))
	_say(me.in_car and me.vehicle == sedan, "the player is at the wheel of a saloon")
	_put(o, sedan, true)
	_say(cops.hold_refused(o, me, 0.0) == "", "at a stopped saloon's door, the officer has hold (%s; %s)" % [cops.hold_refused(o, me, 0.0), _where(o, sedan)])
	_put(o, sedan, false)
	_say(cops.hold_refused(o, me, 0.0) == "not at the door", "at its bonnet, not (%s; %s)" % [cops.hold_refused(o, me, 0.0), _where(o, sedan)])
	_put(o, sedan, true)
	sedan.linear_velocity = sedan.global_basis.z * 4.0
	var rolling: String = cops.hold_refused(o, me, 4.0)
	_say(rolling == "moving", "at the door of a saloon rolling at 4 m/s, not (%s)" % rolling)
	await _get_out(sedan)

	var tank: Node3D = await _get_in("base:tank", home + Vector3(0, 0, 14))
	_say(me.in_car and me.vehicle == tank, "the player is in a tank")
	_put(o, tank, true)
	_say(cops.hold_refused(o, me, 0.0) == "armoured", "at a stopped tank's hatch side, never (%s; %s)" % [cops.hold_refused(o, me, 0.0), _where(o, tank)])
	await _get_out(tank)

	var heavy: Dictionary = {}
	for id in ["base:army_truck", "base:airliner"]:
		var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), main.ground(home + Vector3(30, 0, 30)) + Vector3.UP * 0.5), "transient": true})
		await _wait(0.3)
		heavy[id] = cops.armoured(v, o)
		v.queue_free()
	_say(heavy.get("base:army_truck") == false and heavy.get("base:airliner") == true, "an army truck (2,600 kg) is not too heavy to take someone out of, an airliner (30,000 kg) is (%s)" % [heavy])
	o.queue_free()
	await _wait(0.3)

	# --- the whole thing: two officers on someone in a tank, then in a saloon ---
	var at_tank: Dictionary = await _siege("base:tank", home + Vector3(0, 0, 14), false)
	_say(at_tank["busts"] == 0 and at_tank["calls"] >= 1 and at_tank["level"] >= int(rule.get("call_level", 2)),
		"two officers on the player in a tank for 6 s: no arrest (%d), they call for more (%d calls, level %d), the hold never starts (most %.2f s); refused: %s" % [at_tank["busts"], at_tank["calls"], at_tank["level"], at_tank["held"], at_tank["refused"]])
	var at_car: Dictionary = await _siege("base:sedan", home + Vector3(0, 0, 10), false)
	_say(at_car["busts"] == 1, "two officers at a stopped saloon's door: the arrest is made (%d, in %.1f s)" % [at_car["busts"], at_car["took"]])
	var at_roll: Dictionary = await _siege("base:sedan", home + Vector3(0, 0, 10), true)
	_say(at_roll["busts"] == 0, "two officers beside a saloon kept rolling: no arrest (%d; most hold %.2f s; refused: %s)" % [at_roll["busts"], at_roll["held"], at_roll["refused"]])

	await _stale_hold()
	await _on_the_move(me)

	print("ARREST: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## The player in a vehicle of this kind, wanted at level 1, two officers put at its door
## and left to it for six seconds (or until an arrest). `roll`: the vehicle is kept moving.
func _siege(id: String, at: Vector3, roll: bool) -> Dictionary:
	var v: Node3D = await _get_in(id, at)
	var start := busted
	var calls_were: int = cops.stats["armour_calls"]
	cops.stats["refused"] = {}
	cops.heat[1] = 1.0
	cops._last_crime[1] = cops._now()
	var crew: Array = []
	for side in [1.0, -1.0]:
		var o: Node3D = _officer(v.global_transform * Vector3(side * (v.body_size.x * 0.5 + 0.5), 0.3, 0.3))
		if o != null:
			crew.append(o)
	cops.units.append({"node": null, "target": 1, "row": cops.row_of(1), "crew_in": 0, "crew": crew, "stuck": 0.0, "reverse": 0.0, "idle": 0.0,
		"path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": true})
	var held := 0.0
	var waited := 0.0
	while waited < 6.0 and busted == start:
		if roll and is_instance_valid(v):
			v.linear_velocity = v.global_basis.z * 2.0 + Vector3.UP * minf(0.0, v.linear_velocity.y)
			for o in crew:           # and the officers keep up with it, at its door
				if is_instance_valid(o) and not o.dead:
					o.global_position = v.global_transform * Vector3(signf((v.global_transform.affine_inverse() * o.global_position).x) * (v.body_size.x * 0.5 + 0.5), 0.3, 0.3)
		await get_tree().physics_frame
		waited += get_physics_process_delta_time()
		held = maxf(held, float(cops.arrest.get(1, 0.0)))
	var out := {"busts": busted - start, "took": waited, "held": held, "calls": int(cops.stats["armour_calls"]) - calls_were, "level": cops.level_of(1), "refused": cops.stats["refused"].duplicate()}
	for u in cops.units.duplicate():
		if u["target"] == 1:
			for o in u["crew"]:
				if is_instance_valid(o):
					o.queue_free()
			if is_instance_valid(u["node"]):
				u["node"].queue_free()
			cops.units.erase(u)
	cops.heat.erase(1)
	cops.arrest.erase(1)
	await _wait(0.3)
	if me.in_car:
		await _get_out(v)
	elif is_instance_valid(v):
		v.queue_free()
	await _wait(0.6)
	return out


func _officer(at: Vector3) -> Node3D:
	var o: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), main.ground(at)), "transient": true, "fighter": true, "armed": true, "pick": 7})
	if o != null:
		o.set_meta("police_unit", true)
		o.hold_fire = true
		o.go_after(1, 30.0)
	return o


## Puts the (frozen) officer beside the player's seat (`door`), or in front of the bonnet.
func _put(o: Node3D, v: Node3D, door: bool) -> void:
	var seat: Vector3 = v.global_transform.affine_inverse() * me.global_position
	var spot := Vector3(v.body_size.x * 0.5 + 0.5, 0.0, seat.z) if door else Vector3(0.0, 0.0, v.body_size.z * 0.5 + 0.6)
	var flat: Vector3 = v.global_transform * spot
	o.global_position = Vector3(flat.x, me.global_position.y, flat.z)


func _where(o: Node3D, v: Node3D) -> String:
	return "officer at %s in the vehicle's own space, the player at %s" % [(v.global_transform.affine_inverse() * o.global_position).snappedf(0.1), (v.global_transform.affine_inverse() * me.global_position).snappedf(0.1)]


func _get_in(id: String, at: Vector3) -> Node3D:
	var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), main.ground(at) + Vector3.UP * 0.6), "transient": true})
	spawned.append(v)
	await _wait(1.0)
	me.pending_vehicle = v
	v.request_enter()
	await _wait(0.8)
	v.linear_velocity = Vector3.ZERO
	await _wait(0.3)
	return v


func _get_out(v: Node3D) -> void:
	if me.in_car:
		me._use()
	await _wait(0.8)
	if is_instance_valid(v):
		v.queue_free()
	await _wait(0.3)


func _say(ok: bool, what: String) -> void:
	print("ARREST %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## Item 313 (walaby, 2026-12-08: "An officer has hold of you" stayed up after dying): a
## hold three quarters done, then the player dies; the hold must go with the heat, from
## the host and from the shared "arrest", and the next one start from nothing. The same
## when the police strength is set to 0 mid-hold.
func _stale_hold() -> void:
	var full := float(cops.response["arrest_time"])
	for how in ["the player dies", "the police are turned off"]:
		cops.heat[1] = 1.0
		cops._last_crime[1] = cops._now()
		cops.arrest[1] = full * 0.7
		cops._share_levels()
		var shared_before := int(cops._arrest_sent.get(1, 0))
		if how == "the player dies":
			Hooks.emit("player_killed", {"id": 1, "by": 0, "weapon": ""})
		else:
			Rules.set_value("base:police", 0)
		await _wait(0.7)            # (more than one share tick, 0.5 s)
		var shared_after := int(cops._arrest_sent.get(1, 0))
		var left := float(cops.arrest.get(1, 0.0))
		Rules.set_value("base:police", 1.0)
		cops.heat[1] = 1.0           # wanted again: the next hold starts from nothing
		var next := float(cops.arrest.get(1, 0.0))
		_say(shared_before == 3 and shared_after == 0 and left == 0.0 and next == 0.0,
			"a hold 3/4 done, then %s: shared %d quarters before, %d after (want 0), the host's hold %.2f s (want 0), the next one starts at %.2f s (want 0)" % [how, shared_before, shared_after, left, next])
		cops.heat.erase(1)
		cops.arrest.erase(1)
		cops.lost.erase(1)
		await _wait(0.6)


# ---------------------------------------------------------------- a car on the move (item 584)

## Two officers and a car driven by the host's player, case by case.
func _on_the_move(who: Node3D) -> void:
	_floor()
	for kind in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(kind, 0)
	var past := await _case(who, "driven past at 8 m/s", [Vector3(3.5, 0, 0), Vector3(-3.5, 0, 4)], -25.0, func(_z: float, _t: float) -> float: return 8.0, 6.0, false)
	_say(past["touches"] == 0 and past["busts"] == 0 and past["near"] < 6.0, "driven past two officers at 8 m/s: nobody touches it (%s)" % _tale(past))
	var guns := await _case(who, "driven past at 8 m/s, guns out", [Vector3(3.5, 0, 0), Vector3(-3.5, 0, 4)], -25.0, func(_z: float, _t: float) -> float: return 8.0, 6.0, true)
	_say(guns["touches"] == 0 and guns["near"] < 6.0, "the same with officers who come on with guns: nobody touches it (%s)" % _tale(guns))
	var aimed := await _case(who, "driven straight at", [Vector3(0.1, 0, 0), Vector3(-0.1, 0, 4)], -25.0, func(_z: float, _t: float) -> float: return 12.0, 4.0, false)
	_say(aimed["down"] > 0, "driven straight at them at 12 m/s, they can still be run down (%d of 2)" % aimed["down"])
	var slow := await _case(who, "slowing from 8 to a stop", [Vector3(3.5, 0, 3), Vector3(-3.5, 0, 7)], -25.0,
		func(z: float, _t: float) -> float: return 8.0 if z < -4.0 else (sqrt(maxf(0.0, 8.0 * (4.0 - z))) if z < 3.9 else 0.0), 16.0, false)
	_say(slow["touches"] == 0 and slow["busts"] == 1, "slowing from 8 m/s to a stop: nobody touches it until it has stopped, then the arrest is made (%s)" % _tale(slow))
	var still := await _case(who, "stopped", [Vector3(5.0, 0, 0), Vector3(-5.0, 0, 3)], 0.0, func(_z: float, _t: float) -> float: return 0.0, 12.0, false)
	_say(still["busts"] == 1, "stopped, officers 5 m off walk up to it and make the arrest (%s)" % _tale(still))
	me.auto_drive = Vector3(0, 0, 1)      # (on the brake: a car that is pushed all the same goes)
	var rear := await _case(who, "stopped, from behind", [Vector3(0.3, 0, -8), Vector3(-0.3, 0, -10)], 0.0, Callable(), 12.0, false)
	me.auto_drive = null
	_say(rear["busts"] == 1 and absf(rear["far"]) < 0.3, "stopped, officers coming from behind walk round to its doors and make the arrest, and it is not pushed along (%s)" % _tale(rear))
	var full := float(cops.response["arrest_time"])
	var off := await _case(who, "pulling away", [Vector3(1.6, 0, 0.3), Vector3(-1.6, 0, 0.3)], 0.0,
		func(_z: float, t: float) -> float: return clampf((t - full * 0.5) * 4.0, 0.0, 8.0), 6.0, false)
	_say(off["touches"] == 0 and off["busts"] == 0 and off["held"] > 0.0, "pulling away with an officer at each door: they step back from it, and no arrest (%s)" % _tale(off))


## One case: a saloon at `from` on the floor, its driver wanted at one, officers at `spots`, its speed
## `pace` of (how far along it is, seconds). What came of it: steps in which an officer touched it at
## "stopped_below" or more ("touches"), the nearest an officer's middle came to its side ("near"), the longest hold, arrests.
func _case(who: Node3D, called: String, spots: Array, from: float, pace: Callable, secs: float, guns: bool) -> Dictionary:
	var id := int(who.peer_id)
	var v := await _wheel(who, from)
	var crew := _crew(id, spots, guns)
	var out := {"touches": 0, "near": INF, "held": 0.0, "busts": 0, "each": [], "in": bool(who.in_car), "far": 0.0}
	for o in crew:
		out["each"].append({"near": INF, "touches": 0})
	var start := busted
	var t := 0.0
	while t < secs and busted == start and is_instance_valid(v):
		if pace.is_valid():
			v.linear_velocity = Vector3(0.0, minf(0.0, v.linear_velocity.y), float(pace.call(v.global_position.z, t)))
			v.angular_velocity = Vector3.ZERO
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		_look(v, crew, out, id)
		if busted == start and is_instance_valid(v):      # (the last step before the arrest: after it a guest may be shown where it wakes)
			out["at_door"] = crew.filter(func(o): return is_instance_valid(o) and cops.at_door(o, who, v)).size()
	out["down"] = crew.filter(func(o): return not is_instance_valid(o) or o.dead or o.knocked > 0.0).size()
	out["busts"] = busted - start
	out["far"] = v.global_position.z - from if is_instance_valid(v) else 0.0
	print("ARREST trace: %s, %.1f s, the car went %.1f m: %s" % [called, t, out["far"], out["each"]])
	await _clear_case(who, v, crew)
	return out


func _look(v: Node3D, crew: Array, out: Dictionary, id: int) -> void:
	var stopped := float(cops.response["arrest_from_vehicle"].get("stopped_below", 1.0))
	var speed: float = (v.linear_velocity as Vector3).length()
	out["held"] = maxf(out["held"], float(cops.arrest.get(id, 0.0)))
	for i in crew.size():
		var o = crew[i]
		if not is_instance_valid(o):
			continue
		var gap := _gap(v, o)
		if speed >= stopped:
			out["each"][i]["near"] = minf(out["each"][i]["near"], snappedf(gap, 0.01))
			out["near"] = minf(out["near"], gap)
			if o.get_colliding_bodies().has(v):
				out["each"][i]["touches"] += 1
				out["touches"] += 1


func _tale(c: Dictionary) -> String:
	return "steps touching it on the move %d; nearest %.2f m from its side; hold at most %.2f s; arrests %d; the car went %.1f m" % [c["touches"], c["near"], c["held"], c["busts"], c["far"]]


## How far `o`'s middle is from the vehicle's side or end, on the flat.
func _gap(v: Node3D, o: Node3D) -> float:
	var at: Vector3 = v.global_transform.affine_inverse() * o.global_position
	var half: Vector3 = v.body_size * 0.5
	return Vector2(maxf(absf(at.x) - half.x, 0.0), maxf(absf(at.z) - half.z, 0.0)).length()


func _crew(id: int, spots: Array, guns: bool) -> Array:
	var crew: Array = []
	cops.response["reinforce_every"] = 100000.0       # (no car of theirs comes: these two only)
	cops._last_unit[id] = cops._now() + 100000.0
	cops.heat[id] = 1.0
	cops._last_crime[id] = cops._now()
	for s: Vector3 in spots:
		var o: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), Vector3(s.x, FLOOR + 0.95, s.z)), "transient": true, "fighter": true, "armed": true, "pick": 7})
		o.set_meta("police_unit", true)
		o.hold_fire = not guns
		o.contact_monitor = true
		o.max_contacts_reported = 8
		if guns:                     # (they come right up, as with no clear view, and their shots do nothing)
			o.shoots_from = 1.0
			o.aim_damage = 0.0
		o.go_after(id, 60.0)
		crew.append(o)
	if not guns:                     # (the police's own round has those with guns hold their fire at one star)
		cops.units.append({"node": null, "target": id, "row": cops.row_of(1), "crew_in": 0, "crew": crew.duplicate(), "stuck": 0.0, "reverse": 0.0, "idle": 0.0,
			"path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": true})
	return crew


func _clear_case(who: Node3D, v: Node3D, crew: Array) -> void:
	var id := int(who.peer_id)
	cops.units.clear()
	for o in crew:
		if is_instance_valid(o):
			o.queue_free()
	cops._forget(id)
	if bool(who.in_car):
		if who == me:
			me._use()
		else:
			_leave.rpc_id(id)
		await _wait(0.8)
	if is_instance_valid(v):
		v.queue_free()
	await _wait(0.5)


## A `kind` (a saloon) on the floor at `z`, facing along it, with `who` at its wheel.
func _wheel(who: Node3D, z: float, kind := "base:sedan") -> Node3D:
	var v: Node3D = main.spawn_entity({"id": kind, "xform": Transform3D(Basis(), Vector3(0, FLOOR + 0.6, z)), "transient": true})
	if who == me:
		me.velocity = Vector3.ZERO
		me.global_position = Vector3(2.5, FLOOR + 1.0, z)
	else:
		who.teleport.rpc_id(int(who.peer_id), Vector3(2.5, FLOOR + 1.0, z))
	await _wait(1.0)
	if who == me:
		me.pending_vehicle = v
		v.request_enter()
	else:
		_take_wheel.rpc_id(int(who.peer_id), str(v.name))
	await _wait(1.0)
	v.linear_velocity = Vector3.ZERO
	return v


func _floor() -> void:
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = Vector3(0, FLOOR - 0.5, 0)


## The host's half of a guest at the wheel: the guest drives with its own pedals, the host judges the
## touches, and the guest says how near the officers came on its own screen.
func _guest_drives() -> void:
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 120.0:
		await _wait(0.5)
		waited += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined")
	if multiplayer.get_peers().is_empty():
		return
	var id: int = multiplayer.get_peers()[0]
	while main.players.get_node_or_null(str(id)) == null:
		await _wait(0.5)
	await _wait(3.0)
	var them: Node3D = main.players.get_node(str(id))
	if OS.get_cmdline_user_args().has("--arrest-steps"):
		for one: Array in [[me, "the host's own player"], [them, "a guest"]]:
			if one[0] == them:
				me.global_position = Vector3(60, FLOOR + 1.0, 60)
				await _wait(1.0)
			else:
				them.teleport.rpc_id(id, Vector3(-60, FLOOR + 1.0, 60))
				await _wait(1.0)
			await _steps(one[0], one[1])
			await _from_above(one[0], one[1])
			await _van_chase(one[0], one[1], 7.0)
			var kept: bool = await _van_chase(one[0], one[1], 45.0)
			_say(kept, "%s in a van that stands, police 45 m off with nothing between: not lost" % one[1])
		_end.rpc_id(id)
		await _wait(0.5)
		return
	me.global_position = Vector3(60, FLOOR + 1.0, 60)
	for plan: Array in [["past", "a guest drives past them, then stops", [Vector3(3.5, 0, 0), Vector3(-3.5, 0, 4)], -30.0, 25.0],
			["away", "a guest pulls away with an officer at each door", [Vector3(1.6, 0, 0.3), Vector3(-1.6, 0, 0.3)], 0.0, 6.0]]:
		_seen_by_guest = {}
		_drive.rpc_id(id, plan[0])
		var c := await _case(them, plan[1], plan[2], plan[3], Callable(), plan[4], false)
		var after := ""
		if plan[0] == "past":      # after the arrest the guest is out of the car, which has no driver, and the wanted level is gone
			await _wait(1.5)
			var still_driving := false
			for v in get_tree().get_nodes_in_group("vehicles"):
				still_driving = still_driving or int(v.driver_id) == id
			after = "after: out of the car %s, no vehicle names them its driver %s, wanted level %d" % [not bool(them.get("in_car")), not still_driving, cops.level_of(id)]
			_say(not bool(them.get("in_car")) and not still_driving and cops.level_of(id) == 0, after)
		_tell.rpc_id(id)
		for i in 40:
			if not _seen_by_guest.is_empty():
				break
			await _wait(0.1)
		var g := _seen_by_guest
		# A guest stopped beside two officers is arrested like anyone (the host decides, from what it knows of the guest's car:
		# police.gd _car_of; a guest's own "vehicle" is set on its own machine only), and one pulling away is not.
		var wants := 1 if plan[0] == "past" else 0
		var doors := 2 if plan[0] == "past" else 0
		_say(c["touches"] == 0 and int(c["busts"]) == wants and int(c.get("at_door", 0)) >= doors and not g.is_empty() and int(g.get("late", 1)) == 0 and float(g.get("fastest", 0.0)) > 4.0,
			"%s: nobody touches it on the move (%s); on the guest's own screen, steps with an officer in the car's side %d, nearest %.2f m, its top speed %.1f m/s; arrests %d (wanted %d); officers at its doors at the end %d (at least %d wanted)" % [plan[1], _tale(c), int(g.get("late", -1)), float(g.get("near", -1.0)), float(g.get("fastest", -1.0)), int(c["busts"]), wants, int(c.get("at_door", 0)), doors])
		if wants == 1:
			await _guest_was_taken(id, "at the wheel")
	await _guest_in_a_van(them, id)
	await _guest_rides(them, id)
	_end.rpc_id(id)
	await _wait(0.5)


## The guest's own word on its arrest: the line that an officer has hold of it was up, and it is out of the car
## and off the floor, at the place an arrest wakes it.
func _guest_was_taken(id: int, where: String) -> void:
	await _wait(1.0)
	_seen_by_guest = {}
	_how.rpc_id(id)
	for i in 40:
		if not _seen_by_guest.is_empty():
			break
		await _wait(0.1)
	var g := _seen_by_guest
	_say(bool(g.get("held", false)) and not bool(g.get("in_car", true)) and float(g.get("y", FLOOR)) < FLOOR - 50.0,
		"a guest arrested %s saw it on its own screen: 'an officer has hold of you' shown %s, still in the car %s, taken away from there %s" % [where, g.get("held"), g.get("in_car"), float(g.get("y", FLOOR)) < FLOOR - 50.0])


## The van a guest sits in does not hide them (its box stands between them and any eye, as a saloon's low one does
## not): each officer's own line to them, and what the police see.
## Getting into a van and out of it beside an officer, step by step (--arrest-steps): what the host knows of `who`
## (in_car, the van's driver_id, the vehicle the police find for them), and whether the police see them. One officer
## stands 7 m off on the side they get in from, one 7 m off beyond the van.
func _steps(who: Node3D, called: String) -> void:
	var id := int(who.peer_id)
	var v: Node3D = main.spawn_entity({"id": "base:van", "xform": Transform3D(Basis(), Vector3(0, FLOOR + 0.6, 0)), "transient": true})
	if who == me:
		me.velocity = Vector3.ZERO
		me.global_position = Vector3(2.5, FLOOR + 1.0, 0)
	else:
		who.teleport.rpc_id(id, Vector3(2.5, FLOOR + 1.0, 0))
	await _wait(1.5)
	var crew := _crew(id, [Vector3(7.0, 0, 0), Vector3(-7.0, 0, 0)], false)
	_pin(crew)
	await _wait(0.5)
	for way in ["in", "out"]:
		if who == me:
			if way == "in":
				me.pending_vehicle = v
				v.request_enter()
			else:
				me._use()
		elif way == "in":
			_take_wheel.rpc_id(id, str(v.name))
		else:
			_leave.rpc_id(id)
		var was := ""
		var since := 0
		var hidden := 0
		var between := 0
		for i in 90:
			# (--arrest-break=between: the officers are no eyes of the police for just the steps in which the two disagree: must FAIL)
			if OS.get_cmdline_user_args().has("--arrest-break=between"):
				for o in crew:
					o.freeze = bool(who.in_car) != (int(v.driver_id) == id)
			var row := "in_car %s, driver_id %s, the police's word for their vehicle %s, %.1f m from the van's middle; seen by the officer beside %s, by the one beyond the van %s, by the police %s" % [who.in_car,
				"them" if int(v.driver_id) == id else str(v.driver_id), "the van" if cops._car_of(who) == v else "none", who.global_position.distance_to(v.global_position),
				cops._line(crew[0], who), cops._line(crew[1], who), cops.sees(who, id)]
			hidden += 0 if cops._line(crew[0], who) and cops.sees(who, id) else 1
			between += 1 if bool(who.in_car) != (int(v.driver_id) == id) else 0
			if row != was:
				print("ARREST steps, %s getting %s, step %d: %s" % [called, way, i, row])
				was = row
				since = i
			await get_tree().physics_frame
		print("ARREST steps, %s getting %s: of 90 steps, in_car and driver_id disagree in %d, the officer beside or the police do not see them in %d; settled at step %d" % [called, way, between, hidden, since])
		_say(hidden == 0, "%s getting %s a van beside an officer is seen at every step" % [called, "into" if way == "in" else "out of"])
	_pinned.clear()
	await _clear_case(who, v, crew)


## Officers held on their spots, awake: a frozen one is no eye of the police (police.gd `_able`).
var _pinned: Dictionary = {}
func _pin(crew: Array) -> void:
	for o in crew:
		_pinned[o] = o.global_position


func _physics_process(_delta: float) -> void:
	for o in _pinned:
		if is_instance_valid(o):
			o.global_position = _pinned[o]
			o.linear_velocity = Vector3.ZERO


## A wanted player in a van that stands, officers `off` metres away on both sides, nothing new done: are they lost?
func _van_chase(who: Node3D, called: String, off: float) -> bool:
	var id := int(who.peer_id)
	var v := await _wheel(who, 0.0, "base:van")
	var crew := _crew(id, [Vector3(off, 0, 0), Vector3(-off, 0, 3)], false)
	_pin(crew)
	cops.heat[id] = 1.9
	cops._last_crime[id] = cops._now() - 100.0
	await _wait(1.0)
	cops.heat[id] = 1.9
	var lost := 0
	for i in 180:
		lost += 1 if bool(cops.lost.get(id, false)) else 0
		await get_tree().physics_frame
	var left := float(cops.heat.get(id, 0.0))
	print("ARREST chase, %s in a van, officers %.0f m off: seen %s, lost in %d of 180 steps, heat 1.90 to %.2f" % [called, off, cops.sees(who, id), lost, left])
	_pinned.clear()
	await _clear_case(who, v, crew)
	return bool(lost == 0)


## The helicopter's own look (`_air_line`) at a player in a van, from its place 90 m up and 50 m back; and the look it had before item 697.
func _from_above(who: Node3D, called: String) -> void:
	var v := await _wheel(who, 0.0, "base:van")
	var heli: Node3D = main.spawn_entity({"id": "base:police_helicopter", "xform": Transform3D(Basis(), Vector3(0, FLOOR + 90.0, -50.0)), "transient": true})
	heli.freeze = true
	await _wait(0.3)
	print("ARREST above, %s in a van: the helicopter has a clear line %s (its look before item 697: %s)" % [called, cops._air_line(heli, who, 180.0, false), cops._air_line(heli, who, 180.0, true)])
	heli.queue_free()
	await _clear_case(who, v, [])


func _guest_in_a_van(them: Node3D, id: int) -> void:
	var v := await _wheel(them, 0.0, "base:van")
	var crew := _crew(id, [Vector3(7.0, 0, 0), Vector3(-7.0, 0, 3)], false)
	await _wait(0.1)
	var lines := crew.filter(func(o): return cops._line(o, them)).size()
	var seen: bool = cops.sees(them, id)
	_say(bool(them.in_car) and lines == 2 and seen, "the police see a guest in a van past the van's own sides (in it %s, officers with a clear line %d of 2, seen %s)" % [them.in_car, lines, seen])
	await _clear_case(them, v, crew)
	cops._forget(id)


## A guest in the passenger's seat, the host at the wheel of a car that stands: the guest is wanted, and arrested.
func _guest_rides(them: Node3D, id: int) -> void:
	var v := await _wheel(me, 0.0)
	them.teleport.rpc_id(id, Vector3(-2.5, FLOOR + 1.0, 0))
	await _wait(1.0)
	_take_seat.rpc_id(id, str(v.name))
	await _wait(1.5)
	var in_seat: bool = v.seat_of(id) >= 0 and bool(them.in_car)
	_drive.rpc_id(id, "ride")
	var crew := _crew(id, [Vector3(5.0, 0, 0), Vector3(-5.0, 0, 3)], false)
	var start := busted
	var t := 0.0
	var most := 0.0
	while t < 12.0 and busted == start:
		v.linear_velocity = Vector3(0, minf(0.0, v.linear_velocity.y), 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		most = maxf(most, float(cops.arrest.get(id, 0.0)))
	_say(in_seat and busted - start == 1 and bool(me.in_car), "a guest in the passenger's seat of a stopped car is arrested, the host at its wheel is not (in the seat %s, arrests %d after %.1f s, hold at most %.2f s, the host still in the car %s)" % [in_seat, busted - start, t, most, me.in_car])
	if busted > start:
		await _guest_was_taken(id, "in the passenger's seat")
	else:
		_leave.rpc_id(id)
		await _wait(0.5)
	await _clear_case(me, v, crew)
	cops._forget(id)


# --- the guest's half

var _plan := ""
var _was_held := false
var _mine: Dictionary = {}

func _guest_half() -> void:
	print("ARREST guest: in")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_floor()
	var began := Time.get_ticks_msec()
	var at_wheel := 0.0
	var since := 0.0
	while Time.get_ticks_msec() - began < 800000:
		await get_tree().physics_frame
		var line = Hooks.get_node("base_police")._held
		if _plan != "" and line != null and line.text != "":
			_mine["held"] = true
			_was_held = true
		var v = me.vehicle
		if _plan == "" or not me.in_car or v == null or not is_instance_valid(v):
			at_wheel = 0.0
			continue
		var step := get_physics_process_delta_time()
		at_wheel += step
		var speed: float = (v.linear_velocity as Vector3).length()
		# past: off at 1.5 s, on the pedal to 8 m/s, and the brake from 6 m past the officers. away: a hold begun, then off.
		if _plan == "ride":
			continue
		if _plan == "past":
			me.auto_drive = Vector3(1.0 if at_wheel > 1.5 and speed < 8.0 else 0.0, 0, 0) if v.global_position.z < 6.0 else Vector3(0, 0, 1.0)
		else:
			me.auto_drive = Vector3(1.0 if at_wheel > 0.75 else 0.0, 0, 0)      # (the host case starts at half the arrest time: before the hold can finish)
		_mine["fastest"] = maxf(float(_mine.get("fastest", 0.0)), speed)
		since = since + step if speed >= 1.0 else 0.0
		if speed < 1.0:
			continue
		for o in get_tree().get_nodes_in_group("npcs"):
			if o.dead or absf(o.global_position.y - v.global_position.y) > 3.0:
				continue
			var gap := _gap(v, o)
			_mine["near"] = minf(float(_mine.get("near", INF)), gap)
			if gap < 0.2 and since > SETTLE:      # (0.3 m is an officer's half width: this is well into its side)
				_mine["late"] = int(_mine.get("late", 0)) + 1
	get_tree().quit(1)


@rpc("authority", "reliable")
func _drive(plan: String) -> void:
	_plan = plan
	_was_held = false
	_mine = {"late": 0}


@rpc("authority", "reliable")
func _take_wheel(car_name: String) -> void:
	var car: Node = null
	for i in 30:
		car = main.entities.get_node_or_null(car_name)
		if car != null:
			break
		await _wait(0.1)
	if car != null:
		me.pending_vehicle = car
		car.rpc_id(1, "request_enter")


@rpc("authority", "reliable")
func _take_seat(car_name: String) -> void:
	var car: Node = main.entities.get_node_or_null(car_name)
	if car != null:
		me.pending_ride = car
		car.rpc_id(1, "request_ride", -1)


@rpc("authority", "reliable")
func _how() -> void:
	_told.rpc_id(1, {"held": _was_held, "in_car": bool(me.in_car), "y": me.global_position.y})


@rpc("authority", "reliable")
func _leave() -> void:
	me.auto_drive = null
	if me.vehicle != null:
		me._use()


@rpc("authority", "reliable")
func _tell() -> void:
	_plan = ""
	me.auto_drive = null
	_told.rpc_id(1, _mine)


@rpc("any_peer", "reliable")
func _told(what: Dictionary) -> void:
	_seen_by_guest = what


@rpc("authority", "reliable")
func _end() -> void:
	print("ARREST guest: done")
	get_tree().quit(0)
