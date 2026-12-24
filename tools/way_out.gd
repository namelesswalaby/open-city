extends Node
## Check: getting out of a vehicle that is boxed in (core/player.gd exit_spot, _no_way_out).
##     host:  -- --host --airseat=room [--port=N]                (--wayout-solo: no guest is waited for)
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
##   W9 a helicopter and a plane on the floor, and a motorboat on deep water: out, unhurt
## Out is judged step by step for two seconds: no part of the body inside any solid, no harm, not run over,
## and the vehicle not thrown up.
## Then the way out of every vehicle in the open, one line each (WAYOUT SPOT; not judged).
## Made faults, put into the running script from here: --wayout-break=inside (the vehicle is left out of the
## look for room and the ends are 3.2 m, as before): W2, W3, W6 and W7 must FAIL; --wayout-break=mute (a
## refusal says nothing): W4 and W8 must FAIL.
## Ends with WAYOUT: PASS or FAIL.

const O := Vector3(0, 300, -600)
const LONG := "_test:long"
const Buoyancy := preload("res://core/buoyancy.gd")
const FAULTS := {
	"inside": {"query.exclude = [get_rid()]\n": "query.exclude = [get_rid(), v.get_rid()]\n", "Vector2(box.end.z + clear, -box.position.z + clear)": "Vector2(3.2, 3.2)"},
	"mute": {"_main.tell(\"No room to get out\")": "pass"},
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
	if not OS.get_cmdline_user_args().has("--wayout-solo"):
		await _until(func(): return not multiplayer.get_peers().is_empty(), 90.0)
		_say(not multiplayer.get_peers().is_empty(), "W0 a guest joined")
		if not multiplayer.get_peers().is_empty():
			guest = multiplayer.get_peers()[0]
			await _until(func(): return main.players.get_node_or_null(str(guest)) != null, 20.0)
			await _wait(4.0)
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
	await _case("W9", "base:helicopter", 1, false, 0)
	await _case("W9", "base:plane", 1, false, 0)
	await _case("W9", "base:motorboat", 1, false, -1)
	await _spots()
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


## This machine's own player presses the use key; then, 120 steps long, is any of their body inside a solid?
func _press(v: Node3D) -> void:
	told.clear()
	me._use()
	var spot: Vector3 = v.global_transform.affine_inverse() * me.global_position
	var inside := 0
	var what := ""
	var body := CapsuleShape3D.new()
	body.radius = 0.28
	body.height = 1.5
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = body
	q.exclude = [me.get_rid()]
	for i in 120:
		await get_tree().physics_frame
		if me.vehicle != null or me.stance == "swim":
			continue
		q.transform = Transform3D(Basis(), me.global_position + Vector3.UP * 0.9)
		var hit := me.get_world_3d().direct_space_state.intersect_shape(q, 1)
		if not hit.is_empty():
			inside += 1
			if what == "":
				what = "first at step %d, in %s, %s in the vehicle's space" % [i, hit[0]["collider"].name, (v.global_transform.affine_inverse() * me.global_position).snapped(Vector3.ONE * 0.01) if is_instance_valid(v) else Vector3.INF]
	var word := {"in": inside, "what": what, "spot": spot.snapped(Vector3.ONE * 0.01), "seat": me.vehicle != null, "told": told.duplicate()}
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
