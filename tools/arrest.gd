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
## Ends with ARREST: PASS or FAIL.

var main: Node
var cops: Node
var me: Node3D
var failed := 0
var busted := 0
var spawned: Array = []


func run(m: Node) -> void:
	main = m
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
		get_tree().quit()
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

	print("ARREST: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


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
