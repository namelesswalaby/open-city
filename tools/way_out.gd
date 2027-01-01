extends Node
## Check: getting out of a vehicle that is boxed in (core/player.gd exit_spot, _no_way_out).
##     host:  -- --host --airseat=room [--port=N]                (--wayout-solo: no guest is waited for; --wayout-only=ring: W13 alone; =over: W10, W16, W17, W19 and W20)
##     guest: -- --join=127.0.0.1 --airseat=roomride [--port=N]
## A bus in a gap put its driver 3.2 m ahead of its own middle, inside the bus, and the bus's solid killed
## them (3 times of 3, Iteration 1150's bus lines looked into). On a floor high over the map, with walls 0.3 m
## off the vehicle's sides (none, one, both), off both its ends, and a ceiling half a metre over its roof:
##   W1 the bus, open: out by its own door
##   W2 both sides blocked, standing: the bus, the tank, the 5.85 m cruiser, the longest vehicle made up here
##      (a file nobody gave the script a line for) and the sedan, which was never wrong
##   W3 the bus with one side blocked, and with both, rolling at 3 m/s
##   W4 every place blocked, bus and sedan: still in the seat, told so in one line, nobody hurt; with the
##      walls gone the same key gets them out
##   W5 every place blocked and the host puts the player elsewhere: they go, whatever the room
##   W6 the guest at the wheel of a boxed-in bus, W7 the guest as a passenger in one, W8 the guest with every
##      place blocked
##   W10, W11 every place blocked, the guest and the host as a passenger with nobody at the wheel: told so, and moved
##      over to the wheel; with one end open they drive it clear, and then they can get out
##   W16 the guest the same, and the host refuses them the wheel: still in the seat they had, never put out
##   W17 the same, and the host's yes comes 1.6 s late: they have the wheel, and never left the car
##   W19, W20 the guest moves over with the host in another seat: a theft the host saw when nobody has driven the car yet, no
##      crime when the host has
##   W12, W14 the same in a wreck, which nobody can drive clear, and in one in a low garage in solid ground: out all the
##      same, never into a wall or a ceiling
##   W18 the same as W12 in a flooded car
##   W21 a wreck in solid ground further than is looked, all round and over it: still in the seat, and told so
##   W15 the guest a passenger in a flooded car hard against a wall under a bridge's deck, nobody at the wheel: out, and
##      somewhere they can walk off from
##   W13 put out by the host's word with room only further off, and a wall before some of it: never past the wall
##   W9 a helicopter and a plane on the floor, and a motorboat on deep water: out, unhurt
## Out is judged step by step for two seconds: no part of the body inside any solid, no harm, not run over,
## and the vehicle not thrown up.
## Then the way out of every vehicle in the open, one line each (WAYOUT SPOT; not judged).
## Made faults, put into the running script from here: --wayout-break=inside (the vehicle is left out of the
## look for room and the ends are 3.2 m, as before): W2, W3, W6 and W7 must FAIL; --wayout-break=mute (a
## refusal says nothing): W4 and W8 must FAIL; =stay (a passenger with nobody at the wheel is only refused, as in
## Iteration 1172): W10 and W11; on the guest,
## =twoasks (the seat is given up before the wheel is got): W16; =onfoot (on foot while they wait): W16 and W17;
## =late (a yes after the first second is not heard): W17; =past (further off, a wall is not looked for, as there): W13;
## =roof (out onto the roof, whatever is there, as in Windows 839): W21.
## Ends with WAYOUT: PASS or FAIL.

const O := Vector3(0, 300, -600)
const LONG := "_test:long"
const Buoyancy := preload("res://core/buoyancy.gd")
const FAULTS := {
	"inside": {"query.exclude = [get_rid()]\n": "query.exclude = [get_rid(), v.get_rid()]\n", "Vector2(box.end.z + clear, -box.position.z + clear)": "Vector2(3.2, 3.2)"},
	"roof": {"(tall + 0.05) if at_last": "(tall + 0.05) if must"},
	"mute": {"_main.tell(\"No room to get out\")": "pass"},
	"onfoot": {"		elif riding >= 0 and vehicle.seat_of(peer_id) != riding and _over <= 0.0:\n": "		elif riding >= 0 and _over > 0.0:\n			pass\n		elif riding >= 0 and vehicle.seat_of(peer_id) != riding:\n"},
	"late": {"if vehicle.driver_id == peer_id:          # moved": "if vehicle.driver_id == peer_id and _over > 4.0:          # moved"},
	"stay": {"var over: bool = riding >= 0 and": "var over: bool = false and"},
	"twoasks": {"vehicle.rpc_id(1, \"request_move_over\")": "vehicle.rpc_id(1, \"request_leave_seat\"); vehicle.rpc_id(1, \"request_enter\")"},
	"past": {"if i < offs.size():               # not": "if k < near:               # not"},
}

var main: Node
var me: Node3D
var guest := 0
var failed := 0
var told: Array = []
var _hits := 0
var _walls: Array = []
var _says := {}


func run(m: Node, which: String) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	var long: Dictionary = Mods.defs["base:bus"].duplicate(true)
	long.merge({"id": LONG, "name": "Test bendy", "body": [2.6, 1.1, 21.0], "cabin": [2.6, 1.9, 20.0], "entrances": [], "service": null}, true)
	Mods.defs[LONG] = long
	Hooks.on("player_told", func(i): told.append(str(i.get("text", ""))))
	_fault()
	if which == "roomride":
		await _wait(400.0)
		get_tree().quit(1)
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	Hooks.on("player_run_over", func(_i): _hits += 1)
	if OS.get_cmdline_user_args().has("--wayout-only=ring"):
		await _ring()
		print("WAYOUT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		main.quit_quietly()
		return
	if not OS.get_cmdline_user_args().has("--wayout-solo"):
		await _until(func(): return not multiplayer.get_peers().is_empty(), 90.0)
		_say(not multiplayer.get_peers().is_empty(), "W0 a guest joined")
		if not multiplayer.get_peers().is_empty():
			guest = multiplayer.get_peers()[0]
			await _until(func(): return main.players.get_node_or_null(str(guest)) != null, 20.0)
			await _wait(4.0)
	if OS.get_cmdline_user_args().has("--wayout-only=over"):
		await _over("W10", "base:sedan", guest)
		await _refused("W16", false)
		await _refused("W17", true)
		await _swapped("W19", false)
		await _swapped("W20", true)
		await _finish()
		return
	if OS.get_cmdline_user_args().has("--wayout-only=ends"):
		for id in ["base:county_cruiser", LONG, "base:sedan"]:
			await _case("W2", id, 1, false, 2)
		await _finish()
		return
	await _case("W1", "base:bus", 1, false, 0)
	for id in ["base:bus", "base:tank", "base:county_cruiser", LONG, "base:sedan"]:
		await _case("W2", id, 1, false, 2)
	await _case("W3", "base:bus", 1, false, 1, 3.0)
	await _case("W3", "base:bus", 1, false, 2, 3.0)
	await _case("W4", "base:bus", 1, false, 9)
	await _case("W4", "base:sedan", 1, false, 9)          # (low: the ceiling half a metre over it, and room over that)
	await _case("W5", "base:bus", 1, false, 10)
	if guest != 0:
		await _case("W6", "base:bus", guest, false, 2)
		await _case("W6", LONG, guest, false, 2)
		await _case("W7", "base:bus", guest, true, 2)
		await _case("W8", "base:bus", guest, false, 9)
		await _over("W10", "base:sedan", guest)
		await _refused("W16", false)
		await _refused("W17", true)
		await _swapped("W19", false)
		await _swapped("W20", true)
		await _under()
	await _over("W11", "base:sedan", 1)
	await _wreck("W12", false)
	await _wreck("W14", true)
	await _wreck("W18", false, true)
	await _wreck("W21", true, false, true)
	await _ring()
	await _case("W9", "base:helicopter", 1, false, 0)
	await _case("W9", "base:plane", 1, false, 0)
	await _case("W9", "base:motorboat", 1, false, -1)
	await _spots()
	await _finish()


func _finish() -> void:
	print("WAYOUT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if guest != 0:
		_leave.rpc_id(guest)
		await _wait(0.5)
	main.quit_quietly()


func _fault() -> void:
	for a in OS.get_cmdline_user_args():
		var fault: Dictionary = FAULTS.get(a.trim_prefix("--wayout-break="), {}) if a.begins_with("--wayout-break=") else {}
		if fault.is_empty():
			continue
		var script: GDScript = me.get_script()
		for was: String in fault:
			_say(script.source_code.contains(was), "the made fault finds its place: %s" % was.strip_edges())
			script.source_code = script.source_code.replace(was, fault[was])
		_say(script.reload(true) == OK, "the made fault is in")


## Everything of it that can be bumped into, in its own space, from its shapes (the check's own reading).
func _box(v: Node3D) -> AABB:
	var all := AABB()
	for c in v.get_children():
		if c is CollisionShape3D and c.shape != null:
			var one: AABB = c.transform * c.shape.get_debug_mesh().get_aabb()
			all = one if not all.has_volume() else all.merge(one)
	return all


## Walls round a vehicle standing at O: sides 0, 1 or 2; 9 and 10: the ends and the roof too. On every machine.
@rpc("authority", "call_local", "reliable")
func _build(box: AABB, sides: int) -> void:
	for w in _walls:
		w.queue_free()
	_walls.clear()
	if sides < 0:
		return
	_slab(Vector3(80, 1, 300), O + Vector3(0, -0.5, 60))
	if sides >= 1:
		_slab(Vector3(1, 8, 200), O + Vector3(box.end.x + 0.8, 4, 60))
	if sides >= 2:
		_slab(Vector3(1, 8, 200), O + Vector3(box.position.x - 0.8, 4, 60))
	if sides >= 9:
		_slab(Vector3(8, 8, 1), O + Vector3(0, 4, box.end.z + 0.8))
		_slab(Vector3(8, 8, 1), O + Vector3(0, 4, box.position.z - 0.8))
		_slab(Vector3(8, 1, 40), O + Vector3(0, box.end.y + 1.0, 0))


func _slab(size: Vector3, at: Vector3) -> void:
	var b := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = size
	cs.shape = bx
	b.add_child(cs)
	add_child(b)
	b.global_position = at
	_walls.append(b)


func _case(tag: String, id: String, who: int, rides: bool, sides: int, speed := 0.0) -> void:
	var p: Node3D = main.players.get_node_or_null(str(who))
	main.combat.heal(who)
	_build.rpc(AABB(), 0 if sides >= 0 else -1)
	await _wait(0.3)
	var at := O + Vector3.UP * 0.4
	if sides < 0:
		var wet := Buoyancy.find_water(main.city, Vector3(0, 0, 1400), 3.0, 900.0)
		at = wet + Vector3.UP * 0.3
	var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at), "transient": true})
	await get_tree().physics_frame
	var box := _box(v)
	me.teleport(at + Vector3(0, 0.3, box.end.z + 3.0))
	await _wait(1.5)
	if who == 1:
		me.pending_vehicle = v
		v.rpc_id(1, "request_enter")
	else:
		_get_in.rpc_id(who, String(v.name), at + Vector3(2.0, 0.3, box.end.z + 3.0), rides)
	await _until(func(): return (v.seat_of(who) >= 0) if rides else v.driver_id == who, 12.0)
	var seated: bool = (v.seat_of(who) >= 0) if rides else v.driver_id == who
	await _wait(1.5)
	var rest: float = v.global_position.y
	if sides > 0:
		_build.rpc(Transform3D(v.global_basis, v.global_position - O) * box, sides)
	await _wait(0.6)
	_hits = 0
	told.clear()
	for i in 40:
		if speed > 0.0:
			v.linear_velocity = Vector3(0, v.linear_velocity.y, speed)
		await get_tree().physics_frame
	var had: float = main.combat.health_of(who)
	_says.clear()
	if sides == 10:
		me.teleport(O + Vector3(20, 0.3, 0))
	elif who == 1:
		_press(v)
	else:
		_press_yours.rpc_id(who, String(v.name))
	var least := had
	var up := 0.0
	for i in 130:
		if speed > 0.0:
			v.linear_velocity = Vector3(0, v.linear_velocity.y, speed)
		await get_tree().physics_frame
		if not is_instance_valid(v):
			break
		least = minf(least, main.combat.health_of(who))
		up = maxf(up, v.global_position.y - rest)
	await _until(func(): return _says.has("in"), 5.0)
	if not is_instance_valid(v):
		_say(false, "%s %s, sides %d, player %d: the vehicle is gone; health at the least %.0f" % [tag, id, sides, who, least])
		_build.rpc(AABB(), -1)
		return
	var still: bool = (v.seat_of(who) >= 0) if rides else v.driver_id == who
	var name_is := "%s %s%s, %s, the %s%s" % [tag, id.get_slice(":", 1), " rolling at %.0f m/s" % speed if speed > 0.0 else "", {-1: "on deep water", 0: "in the open", 1: "one side blocked", 2: "both sides blocked", 9: "every place blocked", 10: "every place blocked and the host puts the player elsewhere"}[sides],
		"host" if who == 1 else "guest", " as a passenger" if rides else " at the wheel"]
	var how := "seated %s; the way out %s in its own space; inside a solid in %d of 120 steps%s; health %.0f, at the least %.0f; run over %d times; the vehicle up %.2f m; told %s" % [
		seated, _says.get("spot"), _says.get("in", -1), " (%s)" % _says.get("what") if int(_says.get("in", 0)) > 0 else "", had, least, _hits, up, _says.get("told")]
	var unhurt := seated and least >= had and _hits == 0 and up < 0.3
	if sides == 9:
		_say(unhurt and still and bool(_says.get("seat", false)) and _says.get("told", []) == ["No room to get out"], "%s: still in the seat %s; %s" % [name_is, still, how])
		_build.rpc(AABB(), 0)
		await _wait(0.5)
		_says.clear()
		if who == 1:
			_press(v)
		else:
			_press_yours.rpc_id(who, String(v.name))
		await _until(func(): return _says.has("in"), 8.0)
		await _wait(0.3)
		if not is_instance_valid(v):
			_say(false, "%s: the walls gone, the vehicle is gone too" % name_is)
			return
		_say(v.driver_id == 0 and _says.get("in", -1) == 0 and main.combat.health_of(who) >= had, "%s: the walls gone, the same key gets them out (at the wheel now: %d), inside a solid in %d steps, health %.0f" % [name_is, v.driver_id, _says.get("in", -1), main.combat.health_of(who)])
	elif sides == 10:
		_say(unhurt and not still and me.vehicle == null and me.global_position.distance_to(O + Vector3(20, 0, 0)) < 1.0, "%s: out %s, %.1f m from where they were put; health at the least %.0f" % [name_is, not still, me.global_position.distance_to(O + Vector3(20, 0, 0)), least])
	else:
		_say(unhurt and not still and not bool(_says.get("seat", true)) and _says.get("in", -1) == 0, "%s: out %s; %s" % [name_is, not still, how])
	_yard_empty(tag, v)
	if is_instance_valid(v):      # (a police car somebody has driven is kept when its square is put away, and came back under the next one)
		v.set_meta("data", {"id": id, "xform": v.transform, "transient": true})
	me.teleport(main.ground(Vector3(0, 0, 150)) + Vector3.UP * 0.1)
	if who != 1:
		_ashore.rpc_id(who)
	await _wait(0.6)
	if is_instance_valid(v):
		v.queue_free()
	_build.rpc(AABB(), -1)
	await _wait(0.4)
	if sides == 10:
		_says.clear()


## A passenger, nobody at the wheel, boxed in on every side: the use key; the end ahead of it opened, full throttle; the use key.
func _over(tag: String, id: String, who: int) -> void:
	main.combat.heal(who)
	_build.rpc(AABB(), 0)
	await _wait(0.3)
	var at := O + Vector3.UP * 0.4
	var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at), "transient": true})
	await get_tree().physics_frame
	var box := _box(v)
	me.teleport(at + (Vector3(0, 0.3, box.end.z + 3.0) if who == 1 else Vector3(15.0, 0.3, -20.0)))      # (not where the guest will drive)
	await _wait(1.5)
	if who == 1:
		me.pending_ride = v
		v.rpc_id(1, "request_ride")
	else:
		_get_in.rpc_id(who, String(v.name), at + Vector3(2.0, 0.3, box.end.z + 3.0), true)
	await _until(func(): return v.seat_of(who) >= 0, 12.0)
	var seated: bool = v.seat_of(who) >= 0 and v.driver_id == 0
	await _wait(1.0)
	var hull := Transform3D(v.global_basis, v.global_position - O) * box
	_build.rpc(hull, 9)
	await _wait(0.6)
	var had: float = main.combat.health_of(who)
	_hits = 0
	_says.clear()
	if who == 1:
		_press(v)
	else:
		_press_yours.rpc_id(who, String(v.name))
	await _until(func(): return _says.has("in"), 8.0)
	var first := _says.duplicate(true)
	var over: bool = v.driver_id == who and v.seat_of(who) < 0
	_build.rpc(hull, 2)
	await _wait(0.3)
	var from := v.global_position
	_gas.rpc_id(who, 1.0)
	await _until(func(): return v.global_position.distance_to(from) > 12.0, 8.0)
	var drove := v.global_position.distance_to(from)
	_gas.rpc_id(who, 0.0)
	_build.rpc(hull, 0)
	await _until(func(): return v.linear_velocity.length() < 0.5, 8.0)
	_says.clear()
	if who == 1:
		_press(v)
	else:
		_press_yours.rpc_id(who, String(v.name))
	await _until(func(): return _says.has("in"), 8.0)
	await _wait(0.3)
	var out: bool = v.driver_id == 0 and v.seat_of(who) < 0 and not bool(_says.get("seat", true)) and _says.get("in", -1) == 0
	var well: float = main.combat.health_of(who)
	_say(seated and over and bool(first.get("seat", false)) and first.get("told", []) == ["No room to get out", "You move over to the wheel."] and float(first.get("off", INF)) < 2.0 and drove > 12.0 and out and well >= had and _hits == 0,
		"%s %s, every place blocked, the %s a passenger and nobody at the wheel (%s): told %s, never more than %.1f m from its middle, at the wheel %s; an end opened, drove %.1f m; out %s; health %.0f of %.0f, run over %d times" % [
			tag, id.get_slice(":", 1), "host" if who == 1 else "guest", seated, first.get("told"), first.get("off", INF), over, drove, out, well, had, _hits])
	_yard_empty(tag, v)
	if is_instance_valid(v):      # (a police car somebody has driven is kept when its square is put away, and came back under the next one)
		v.set_meta("data", {"id": id, "xform": v.transform, "transient": true})
	me.teleport(main.ground(Vector3(0, 0, 150)) + Vector3.UP * 0.1)
	if who != 1:
		_ashore.rpc_id(who)
	await _wait(0.6)
	if is_instance_valid(v):
		v.queue_free()
	_build.rpc(AABB(), -1)
	await _wait(0.4)


## The guest a passenger, every place blocked, nobody at the wheel, and the host keeps the wheel for somebody else: the seat stays theirs.
## `late`: refused the same, and 1.6 s on the host has them at the wheel after all, as a yes that took that long: they keep it.
func _refused(tag: String, late: bool) -> void:
	main.combat.heal(guest)
	_build.rpc(AABB(), 0)
	await _wait(0.3)
	var v: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), O + Vector3.UP * 0.4), "transient": true})
	await get_tree().physics_frame
	var box := _box(v)
	me.teleport(O + Vector3(15.0, 0.7, -20.0))
	await _wait(1.5)
	_get_in.rpc_id(guest, String(v.name), O + Vector3(2.0, 0.7, box.end.z + 3.0), true)
	await _until(func(): return v.seat_of(guest) >= 0, 12.0)
	var seat: int = v.seat_of(guest)
	await _wait(1.0)
	_build.rpc(Transform3D(v.global_basis, v.global_position - O) * box, 9)
	await _wait(0.6)
	v.reserved_for = 1
	_says.clear()
	_press_yours.rpc_id(guest, String(v.name))
	if late:
		await _wait(1.6)
		v.drop_rider(guest)
		v.driver_id = guest
		await _wait(1.0)
		await _until(func(): return _says.has("in"), 8.0)
		_say(seat >= 0 and v.driver_id == guest and bool(_says.get("seat", false)) and float(_says.get("off", INF)) < 2.0 and (_says.get("told", []) as Array).has("You move over to the wheel."),
			"%s the guest a passenger (seat %d), every place blocked, the host's yes 1.6 s late: at the wheel %s, in the car on their own machine %s, never more than %.1f m from its middle, told %s" % [
				tag, seat, v.driver_id == guest, _says.get("seat"), _says.get("off", INF), _says.get("told")])
	else:
		await _until(func(): return _says.has("in"), 8.0)
		_say(seat >= 0 and v.seat_of(guest) == seat and v.driver_id == 0 and bool(_says.get("seat", false)) and float(_says.get("off", INF)) < 2.0 and _says.get("told", []) == ["No room to get out"],
			"%s the guest a passenger (seat %d), every place blocked, the host refuses them the wheel: two seconds on in seat %d, in the car on their own machine %s, never more than %.1f m from its middle, at the wheel %d, told %s" % [
				tag, seat, v.seat_of(guest), _says.get("seat"), _says.get("off", INF), v.driver_id, _says.get("told")])
	_build.rpc(AABB(), 0)                 # (the walls gone first, or they are still in the car as it is taken away)
	await _wait(0.3)
	_ashore.rpc_id(guest)
	await _wait(0.6)
	if is_instance_valid(v):
		v.queue_free()
	_build.rpc(AABB(), -1)
	await _wait(0.4)


## The guest and the host both passengers, every place blocked, and the guest moves over. Nobody has driven it yet: that is a theft the
## host saw. The host has driven it: two friends swapping seats, and no crime (police.gd not_a_crime, the car's "drove"). In a bus:
## a car has one seat beside the driver's.
func _swapped(tag: String, driven: bool) -> void:
	var cops: Node = Hooks.get_node("base_police")
	main.combat.heal(guest)
	_build.rpc(AABB(), 0)
	await _wait(0.3)
	var v: Node3D = main.spawn_entity({"id": "base:bus", "xform": Transform3D(Basis(), O + Vector3.UP * 0.4), "transient": true})
	await get_tree().physics_frame
	var box := _box(v)
	var beside := O + Vector3(0, 0.7, box.end.z + 3.0)
	me.teleport(beside)
	await _wait(1.0)
	if driven:
		me.pending_vehicle = v
		v.rpc_id(1, "request_enter")
		await _until(func(): return me.vehicle == v, 5.0)
		await _wait(0.5)
		me._use()
		await _until(func(): return v.driver_id == 0, 5.0)
		me.teleport(beside)
		await _wait(0.5)
	me.pending_ride = v
	v.rpc_id(1, "request_ride")
	await _until(func(): return v.seat_of(1) >= 0, 5.0)
	_get_in.rpc_id(guest, String(v.name), O + Vector3(2.0, 0.7, box.end.z + 3.0), true)
	await _until(func(): return v.seat_of(guest) >= 0, 12.0)
	var seated: bool = v.seat_of(1) >= 0 and v.seat_of(guest) >= 0 and v.driver_id == 0
	await _wait(1.0)
	_build.rpc(Transform3D(v.global_basis, v.global_position - O) * box, 9)
	await _wait(0.6)
	Rules.set_value("base:police", 1)
	cops.heat.erase(guest)
	cops._crime_at.clear()
	cops._last_unit[guest] = cops._now() + 30.0      # (no unit is sent)
	_says.clear()
	_press_yours.rpc_id(guest, String(v.name))
	var heat := 0.0
	var t := 0.0
	while t < 8.0 and not _says.has("in"):
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		heat = maxf(heat, float(cops.heat.get(guest, 0.0)))
	Rules.set_value("base:police", 0)
	cops.heat.erase(guest)
	_say(seated and v.driver_id == guest and v.seat_of(1) >= 0 and (heat == 0.0 if driven else heat == 2.0),
		"%s a bus, the guest and the host both passengers (%s), every place blocked, %s: the guest at the wheel %s, heat %.1f" % [
			tag, seated, "the host had driven it before" if driven else "nobody has driven it yet", v.driver_id == guest, heat])
	_build.rpc(AABB(), 0)
	await _wait(0.3)
	me._use()
	_ashore.rpc_id(guest)
	await _wait(0.6)
	if is_instance_valid(v):
		v.queue_free()
	_build.rpc(AABB(), -1)
	await _wait(0.4)


## Nothing but `v` stands in the yard, or `v` stood on it and was measured half a metre up.
func _yard_empty(tag: String, v: Node3D) -> void:
	for e: Node in main.entities.get_children():
		if e != v and e.is_in_group("vehicles") and not e.is_queued_for_deletion() and (e as Node3D).global_position.distance_to(O) < 9.0:
			_say(false, "%s: a %s was still in the yard from before" % [tag, e.get("def_id")])


@rpc("authority", "call_local", "reliable")
func _gas(throttle: float) -> void:
	me.auto_drive = Vector3(throttle, 0.0, 0.0 if throttle > 0.0 else 1.0) if throttle > 0.0 or me.vehicle != null else null


## The host at the wheel of a wreck with no way out: nobody can drive it clear, so out they go, and never into a solid.
## W12 walls and a ceiling all round, open floor past them; W14 a low garage in solid ground: nothing free within 16 m but over it.
func _wreck(tag: String, sealed: bool, wet := false, buried := false) -> void:
	me.auto_drive = null
	main.combat.heal(1)
	_build.rpc(AABB(), 0)
	await _wait(0.3)
	var v: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), O + Vector3.UP * 0.4), "transient": true})
	await get_tree().physics_frame
	var box := _box(v)
	me.teleport(O + Vector3(0, 0.7, box.end.z + 3.0))
	await _wait(1.0)
	me.pending_vehicle = v
	v.rpc_id(1, "request_enter")
	await _until(func(): return me.vehicle == v, 5.0)
	var seated: bool = me.vehicle == v
	await _wait(1.0)
	var hull := Transform3D(v.global_basis, v.global_position - O) * box
	if sealed:
		for way: float in [-1.0, 1.0]:
			var side := (hull.end.x if way > 0.0 else -hull.position.x) + 0.3
			var end := (hull.end.z if way > 0.0 else -hull.position.z) + 0.3
			_slab(Vector3(20, 6, 60), O + Vector3(way * (side + 10.0), 3, 0))
			_slab(Vector3(8, 6, 20), O + Vector3(0, 3, way * (end + 10.0)))
		_slab(Vector3(8, 45 if buried else 5, 60), O + Vector3(0, hull.end.y + (23.0 if buried else 3.0), 0))
	else:
		_build.rpc(hull, 9)
	await _wait(0.3)
	if wet:
		v.flooded = true
	else:
		v.wrecked = true
	var had: float = main.combat.health_of(1)
	_says.clear()
	_press(v)
	await _until(func(): return _says.has("in"), 8.0)
	if buried:
		_say(seated and me.vehicle == v and str(_says.get("told", "")).contains("No room to get out") and main.combat.health_of(1) >= had, "%s a wrecked sedan in solid ground, nothing free within 16 m or 45 m over it, the host at the wheel (%s): still in it %s, told %s, health %.0f of %.0f" % [
			tag, seated, me.vehicle == v, _says.get("told"), main.combat.health_of(1), had])
		_build.rpc(AABB(), 0)
		await _wait(0.3)
		_says.clear()
		_press(v)      # (dug out: now they can)
		await _until(func(): return _says.has("in"), 8.0)
		_say(me.vehicle == null and _says.get("in", -1) == 0 and main.combat.health_of(1) >= had, "%s the ground round it gone: out %s, inside a solid in %d of 120 steps, health %.0f of %.0f" % [
			tag, me.vehicle == null, _says.get("in", -1), main.combat.health_of(1), had])
	else:
		_say(seated and me.vehicle == null and _says.get("in", -1) == 0 and main.combat.health_of(1) >= had, "%s a %s sedan, %s, the host at the wheel (%s): out %s, at %s in its space, inside a solid in %d of 120 steps, health %.0f of %.0f" % [
			tag, "flooded" if wet else "wrecked", "a low garage in solid ground, nothing free within 16 m" if sealed else "every place blocked", seated, me.vehicle == null, _says.get("spot"), _says.get("in", -1), main.combat.health_of(1), had])
	me.teleport(main.ground(Vector3(0, 0, 150)) + Vector3.UP * 0.1)
	await _wait(0.3)
	if is_instance_valid(v):
		v.queue_free()
	_build.rpc(AABB(), -1)
	await _wait(0.4)


## The guest beside an empty wheel in a flooded car, a wall 0.3 m off their own side, a deck 3 m over it all: the use key, then they walk.
func _under() -> void:
	main.combat.heal(guest)
	_build.rpc(AABB(), 0)
	await _wait(0.3)
	var v: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), O + Vector3.UP * 0.4), "transient": true})
	await get_tree().physics_frame
	var box := _box(v)
	me.teleport(O + Vector3(0, 0.7, 30.0))
	await _wait(1.0)
	_get_in.rpc_id(guest, String(v.name), O + Vector3(2.0, 0.7, box.end.z + 3.0), true)
	await _until(func(): return v.seat_of(guest) >= 0, 12.0)
	var seat: int = v.seat_of(guest)
	await _wait(1.0)
	var hull := Transform3D(v.global_basis, v.global_position - O) * box
	_bridge.rpc(hull, signf(v.seats[maxi(seat, 0)].x))
	v.flooded = true
	await _wait(0.6)
	var had: float = main.combat.health_of(guest)
	_says.clear()
	_press_yours.rpc_id(guest, String(v.name))
	await _until(func(): return _says.has("in"), 8.0)
	var out := _says.duplicate(true)
	_says.clear()
	_walk_off.rpc_id(guest, v.global_position)
	await _until(func(): return _says.has("walked"), 8.0)
	_say(seat >= 0 and v.seat_of(guest) < 0 and v.driver_id == 0 and not bool(out.get("seat", true)) and out.get("in", -1) == 0 and main.combat.health_of(guest) >= had and float(_says.get("walked", 0.0)) > 4.0 and absf(float(_says.get("up", INF))) < 0.3,
		"W15 the guest a passenger (seat %d) in a flooded sedan hard against a wall under a deck, nobody at the wheel: out at %s in its space, told %s, inside a solid in %d of 120 steps, health %.0f of %.0f; walked %.1f m off, %.2f m over the floor" % [
			seat, out.get("spot"), out.get("told"), out.get("in", -1), main.combat.health_of(guest), had, _says.get("walked", 0.0), _says.get("up", INF)])
	_ashore.rpc_id(guest)
	await _wait(0.6)
	if is_instance_valid(v):
		v.queue_free()
	_build.rpc(AABB(), -1)
	await _wait(0.4)


@rpc("authority", "call_local", "reliable")
func _bridge(hull: AABB, side: float) -> void:
	_slab(Vector3(1, 3, 60), O + Vector3(hull.end.x + 0.8 if side > 0.0 else hull.position.x - 0.8, 1.5, 0))
	_slab(Vector3(40, 1, 60), O + Vector3(0, 3.5, 0))


## The guest's own legs: 2.5 s straight away from the car.
@rpc("authority", "reliable")
func _walk_off(from: Vector3) -> void:
	var at := me.global_position
	var way := (at - from) * Vector3(1, 0, 1)
	me.rotation.y = Basis.looking_at(way, Vector3.UP).get_euler().y
	me.auto_move = true
	await _wait(2.5)
	me.auto_move = false
	_word.rpc_id(1, {"walked": me.global_position.distance_to(at), "up": me.global_position.y - O.y})


## Put out by the host's word: the near places full of crates a metre high, a wall on the left with open floor past it, open floor on the right.
func _ring() -> void:
	_build(AABB(), 0)
	me.teleport(O + Vector3(0, 0.3, 40))
	await _wait(0.3)
	var v: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), O + Vector3.UP * 0.4), "transient": true})
	await _wait(1.0)
	v.freeze = true
	var box := _box(v)
	_slab(Vector3(1.6, 0.8, 16), O + Vector3(box.end.x + 1.1, 0.4, 0))      # (the floor past the wall is nearer than the floor on the right)
	_slab(Vector3(3.4, 0.8, 16), O + Vector3(box.position.x - 2.0, 0.4, 0))
	_slab(Vector3(3, 0.8, 5), O + Vector3(0, 0.4, box.end.z + 2.8))
	_slab(Vector3(3, 0.8, 5), O + Vector3(0, 0.4, box.position.z - 2.8))
	_slab(Vector3(8, 1, 16), O + Vector3(0, box.end.y + 1.8, 0))
	_slab(Vector3(0.4, 8, 60), O + Vector3(box.end.x + 2.1, 4, 0))
	_slab(Vector3(60, 8, 0.4), O + Vector3(0, 4, 9.0))
	_slab(Vector3(60, 8, 0.4), O + Vector3(0, 4, -9.0))
	await _wait(0.4)
	var own: Vector3 = me.exit_spot(v, 1.0)
	var put: Vector3 = me.exit_spot(v, 1.0, true) - O
	_say(own == Vector3.INF and put.x < box.position.x and absf(put.z) < 9.0, "W13 no room near a sedan (its own way out: %s), a wall %.1f m to its left and open floor to its right: put out at %s" % [
		"none" if own == Vector3.INF else str(own - O), box.end.x + 1.9, put.snapped(Vector3.ONE * 0.1)])
	if is_instance_valid(v):
		v.queue_free()
	_build(AABB(), -1)
	await _wait(0.4)


## This machine's own player presses the use key; then, 120 steps long, is any of their body inside a solid?
func _press(v: Node3D) -> void:
	told.clear()
	me._use()
	var spot: Vector3 = v.global_transform.affine_inverse() * me.global_position
	var inside := 0
	var off := 0.0                     # the furthest their body was from the vehicle's middle while they sat in it
	var what := ""
	var body := CapsuleShape3D.new()
	body.radius = 0.28
	body.height = 1.5
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = body
	q.exclude = [me.get_rid()]
	for i in 120:
		await get_tree().physics_frame
		if me.vehicle != null and is_instance_valid(v):
			off = maxf(off, me.global_position.distance_to(v.global_position))
		if me.vehicle != null or me.stance == "swim":
			continue
		q.transform = Transform3D(Basis(), me.global_position + Vector3.UP * 0.9)
		var hit := me.get_world_3d().direct_space_state.intersect_shape(q, 1)
		if not hit.is_empty():
			inside += 1
			if what == "":
				what = "first at step %d, in %s, %s in the vehicle's space" % [i, hit[0]["collider"].name, (v.global_transform.affine_inverse() * me.global_position).snapped(Vector3.ONE * 0.01) if is_instance_valid(v) else Vector3.INF]
	var word := {"in": inside, "off": off, "what": what, "spot": spot.snapped(Vector3.ONE * 0.01), "seat": me.vehicle != null, "told": told.duplicate()}
	if multiplayer.is_server():
		_says = word
	else:
		_word.rpc_id(1, word)


## The way out of every vehicle there is, in the open, to its left and to its right.
func _spots() -> void:
	_build(AABB(), 0)
	var ids: Array = Mods.defs.keys().filter(func(k): return str(Mods.defs[k].get("kind", "")) == "vehicle" and str(k) != LONG)
	ids.sort()
	me.teleport(O + Vector3(30, 0.3, 0))
	await _wait(0.5)
	for id in ids:
		var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), O + Vector3.UP * 0.4), "transient": true})
		await _wait(0.8)
		v.freeze = true
		v.global_transform = Transform3D(Basis(), O + Vector3.UP * 0.3)
		await _wait(0.2)
		var l: Vector3 = me.exit_spot(v, 1.0) - v.global_position
		var r: Vector3 = me.exit_spot(v, -1.0) - v.global_position
		print("WAYOUT SPOT %s: left %s right %s" % [id, l.snapped(Vector3.ONE * 0.01), r.snapped(Vector3.ONE * 0.01)])
		v.queue_free()
		await get_tree().physics_frame


# --- the guest's half ---

@rpc("authority", "reliable")
func _get_in(which: String, at: Vector3, rides: bool) -> void:
	var v: Node3D = null
	var t := 0.0
	while v == null and t < 5.0:
		for n in get_tree().get_nodes_in_group("vehicles"):
			if String(n.name) == which:
				v = n
		await _wait(0.1)
		t += 0.1
	if v == null:
		return
	me.teleport_here(at) if me.has_method("teleport_here") else me.set("global_position", at)
	await _wait(0.8)
	if rides:
		me.pending_ride = v
		v.rpc_id(1, "request_ride")
	else:
		me.pending_vehicle = v
		v.rpc_id(1, "request_enter")


@rpc("authority", "reliable")
func _press_yours(which: String) -> void:
	for n in get_tree().get_nodes_in_group("vehicles"):
		if String(n.name) == which:
			_press(n)


@rpc("authority", "reliable")
func _ashore() -> void:
	if me.vehicle != null:
		me._use()
	me.global_position = main.ground(Vector3(5, 0, 150)) + Vector3.UP * 0.1
	me.velocity = Vector3.ZERO


@rpc("any_peer", "reliable")
func _word(w: Dictionary) -> void:
	_says = w


@rpc("authority", "reliable")
func _leave() -> void:
	get_tree().quit(0)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("WAYOUT %s: %s" % ["ok" if ok else "FAIL", what])
