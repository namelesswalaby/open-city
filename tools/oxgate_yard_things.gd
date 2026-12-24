extends "res://tools/oxgate_field_gate.gd"
## Check: a yard sale's tables, a bike rack and the compost bins stop a person, and can be got up on (card Q20). In the
## real game, both halves, for the painted and the plain model of each:
##   Y1 the thing stands on its square;
##   Y2 a person who walks at it (the walk key held) stops at its face: a table, a hoop of the rack, the bins' back board;
##   Y3 the open bay of the compost bins is walked into, as far as the back board;
##   Y4 a person climbs onto the table from its end with the jump key and stands on its top; set down on the rack they
##      stand on a hoop;
##   Y6 between two hoops of the rack a person walks through, and in and back out, and the ground is what is underfoot
##      there: nothing holds them in the air at the hoops' height;
##   Y7 a sedan and a motorcycle driven at the rack by their own engines, front and end, stop at its face: a hoop's solid is
##      5 cm thin, so the nearest point of the vehicle is judged and not its middle;
##   Y5 a guest does Y2 to Y4, Y6 and Y7 on its own machine (the painted ones), and the host sees it stand where it says.
##     godot --headless --path . tools/oxgate_yard_things.tscn -- --host --map=base:region --port=N
##     godot --headless --path . tools/oxgate_yard_things.tscn -- --join=127.0.0.1 --map=base:region --port=N   (beside it, for Y5)
##     ... --yard-things-alone         no guest: Y5 is said to be not run, and is not a pass of it
##     ... --yard-things-thrown        Y7 alone, to try a change of the rack's
## Ends YARD_THINGS: PASS or FAIL (the guest's own log: YARD_THINGS guest: PASS or FAIL).
## To see it fail: --yard-things-break=soft (all three drawn and not solid, as they were until 2026-12-23: Y2, Y4, Y7),
## --yard-things-break=onebox (one solid round the whole rack, as it was until 2026-12-23: Y6),
## --yard-things-break=deep (the rack's solid 1.2 m further in than what is drawn: Y7), --yard-things-break=shut (a box across the open bay: Y3), --yard-things-break=guestsoft on the guest (Y5).

# what, square, its name there, painted
const THINGS := [
	["sale", Vector2i(-67, 77), "Sale*", true], ["sale", Vector2i(-70, 86), "Sale*", false],
	["rack", Vector2i(-70, 81), "Bikes*", true], ["rack", Vector2i(-66, 80), "*bike_rack", false],
	["bins", Vector2i(-70, 84), "Compost*", true], ["bins", Vector2i(-67, 79), "*compost_bins", false]]
# In the thing's own metres: walked at from, towards, and where its face is along the way.
const PUSH := {
	"sale": [Vector3(1.0, 0, 2.2), Vector3(1.0, 0, -0.9), 0.12],
	"rack": [Vector3(0.0, 0, 2.2), Vector3(0.0, 0, -1.5), 0.366],
	"bins": [Vector3(1.185, 0, 2.4), Vector3(1.185, 0, -1.6), -0.44]}
const TABLE_END := [Vector3(3.2, 0, -0.25), Vector3(1.0, 0, -0.25)]
const GAP_X := 0.4               # the middle between two of the rack's hoops
const STREET := Vector3(-6000, 0, 8447)     # Maple Street, straight and level: the rack stands in the road about here for Y7...
const STREET_ON := Vector2i(-60, 84)         # ...on this square's edge
const FRONT := 0.366             # m: the rack's near face before its middle, from the front (half a hoop's depth)
const END := 1.626               # ...and from the end (the end hoop's far side along it)
const DEEP_MOST := 0.25          # m a nose may get past the face in the blow (measured: 0.03 to 0.12)
const DEEP_BY := 1.2             # the made fault "deep"
var their_rack: Node3D           # on the host, the rack a guest is driving at
const BODY_MOST := 0.75          # m: a person who is stopped has their middle this close to the face, and not past it


func _ready() -> void:
	tag = "YARD_THINGS"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--yard-things-break="):
			broke.append(a.get_slice("=", 1))
	call_deferred("run")


func _set_at(thing: Node3D, local: Vector3) -> void:
	var at := thing.to_global(local)
	_hold(main.ground(Vector3(at.x, 0, at.z)) + Vector3.UP * 0.3)
	await _wait(0.8)


## Holds the walk key from one place towards another for `secs`; jump too, pressed again and again. Where they end, in the thing's metres.
func _push(thing: Node3D, from: Vector3, to: Vector3, secs: float, jump := false) -> Vector3:
	await _set_at(thing, from)
	var goal := _flat(thing.to_global(to))
	Input.action_press("move_fwd")
	var t := 0.0
	var tick := 0
	while t < secs:
		var d := goal - _flat(me.global_position)
		if d.length() < 0.35:
			break
		me.rotation.y = atan2(-d.x, -d.y)
		if jump:
			var up: bool = me.global_position.y - thing.global_position.y > 0.6
			if up and me.is_on_floor():
				break
			tick += 1
			if tick % 20 == 0:
				Input.action_press("jump")
			elif tick % 20 == 3:
				Input.action_release("jump")
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	Input.action_release("move_fwd")
	Input.action_release("jump")
	await _wait(0.8)
	t = 0.0
	while not me.is_on_floor() and t < 3.0:                    # (a jump still in the air passes a table's height too)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	return thing.to_local(me.global_position)


## Y2 to Y4 on one thing: how many failed. what: which it is, for the words.
func _one(kind: String, thing: Node3D, what: String) -> void:
	var push: Array = PUSH[kind]
	var end: Vector3 = await _push(thing, push[0], push[1], 3.0)
	var short: float = end.z - float(push[2])
	_say(short > 0.1 and short < BODY_MOST and absf(end.x - push[0].x) < 0.5, "%s %s: walked at from %.1f m off, stopped %.2f m from its face (at %s)" % [
		"Y3" if kind == "bins" else "Y2", what, push[0].z - float(push[2]), short, end.snapped(Vector3.ONE * 0.01)])
	if kind == "bins":                                         # the back board from behind
		end = await _push(thing, Vector3(0.6, 0, -2.4), Vector3(0.6, 0, 1.6), 3.0)
		short = -0.56 - end.z
		_say(short > 0.1 and short < BODY_MOST, "Y2 %s: walked at from behind, stopped %.2f m from its back board" % [what, short])
		return
	var top := 0.73 if kind == "sale" else 0.86
	if kind == "sale":
		end = await _push(thing, TABLE_END[0], TABLE_END[1], 4.0, true)
	else:
		_hold(thing.to_global(Vector3(0, top + 0.3, 0)))
		await _wait(1.2)
		end = thing.to_local(me.global_position)
	var on: bool = absf(end.y - top) < NEAR and absf(end.x - (1.0 if kind == "sale" else 0.0)) < 1.0 and absf(end.z - (-0.25 if kind == "sale" else 0.0)) < 0.5
	_say(on and me.is_on_floor(), "Y4 %s: %s, feet %.2f m up on a top of %.2f m (at %s)" % [what, "climbed onto from its end" if kind == "sale" else "set down on", end.y, top, end.snapped(Vector3.ONE * 0.01)])
	if kind == "rack":
		await _gap(thing, what)


## Y6: between two hoops.
func _gap(thing: Node3D, what: String) -> void:
	await _set_at(thing, Vector3(GAP_X, 0, 3.0))               # (off the hoop, or the ray down meets their head)
	var hoop := _top(_flat(thing.to_global(Vector3.ZERO))) - thing.global_position.y
	var under := _top(_flat(thing.to_global(Vector3(GAP_X, 0, 0)))) - thing.global_position.y
	_say(absf(hoop - 0.86) < 0.03 and absf(under) < 0.15, "Y6 %s: the solid under a place on a hoop is %.2f m up, between two hoops %.2f m" % [what, hoop, under])
	var end: Vector3 = await _push(thing, Vector3(GAP_X, 0, 2.2), Vector3(GAP_X, 0, -1.8), 4.0)
	_say(end.z < -1.0, "Y6 %s: walked at a gap between two hoops, ends at %s (through is past -1.00)" % [what, end.snapped(Vector3.ONE * 0.01)])
	end = await _push(thing, Vector3(GAP_X, 0, 2.2), Vector3(GAP_X, 0, -0.3), 4.0)
	var out: String = await _walk(_flat(thing.to_global(Vector3(GAP_X, 0, 2.2))))
	_say(absf(end.z) < 0.25 and out == "", "Y6 %s: walked into the gap as far as %s, and out again: %s" % [what, end.snapped(Vector3.ONE * 0.01), "out" if out == "" else out])


func _one_box(thing: Node3D) -> void:
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	(shape.shape as BoxShape3D).size = Vector3(3.26, 0.86, 0.56)
	wall.add_child(shape)
	thing.add_child(wall)
	wall.position = Vector3(0, 0.43, 0)


## Y7: the rack stood in a straight street, and a sedan and a motorcycle driven at it by their own engines. Judged by the
## nearest point of their solid, not their middle: how far the nose gets past the rack's near face, at the deepest and at the end.
func _thrown(model: PackedScene, what: String, lead: String) -> void:
	await _go(STREET_ON, Vector2(0, 40))
	var waited := 0.0                                          # (a square is shown before its ground bears: wait for a solid)
	while waited < 60.0 and (_top(_flat(STREET)) == -INF or _top(_flat(STREET) + Vector2(-14, 0)) == -INF or _top(_flat(STREET) + Vector2(-14, -5)) == -INF):
		_hold(main.ground(STREET + Vector3(-14, 0, -5)) + Vector3.UP * 0.5)
		await _wait(0.25)
		waited += 0.25
	if not _say(waited < 60.0, "%s the street on square %s bears, after %.1f s" % [lead, STREET_ON, waited]):
		return
	# what, the rack turned, how far its near face is before its middle, where across it, is it judged
	for one: Array in [["base:sedan", 0.0, FRONT, 0.0, "at its front", true], ["base:sedan", 90.0, END, 0.0, "at its end", true],
			["base:motorcycle", 0.0, FRONT, 0.0, "at a hoop", true], ["base:motorcycle", 0.0, FRONT, GAP_X, "at a gap", false]]:
		var at := Vector3.ZERO
		var ride: RigidBody3D = null
		for along: float in [0.0, 12.0, -12.0, 24.0, -24.0, 36.0]:          # (a parked car or a tree may have the place)
			var on := STREET + Vector3(along, 0, 0)                                  # (main.ground adds the land's height to the y it is given: ask from 0)
			at = main.ground(on)
			var from: Vector3 = main.ground(on + Vector3(-14.0, 0, float(one[3]))) + Vector3.UP * 0.6
			_hold(main.ground(on + Vector3(-14.0, 0, -5.0)) + Vector3.UP * 0.3)      # (a spawn is refused more than 12 m off)
			await _wait(1.0)
			main.rpc_id(1, "request_spawn", one[0], Transform3D(Basis(Vector3.UP, PI / 2.0), from))
			await _wait(1.5)
			ride = main.find_entity(one[0], from, 2.0)
			if ride != null:
				break
			print("%s note: %s no %s could be put down at %s" % [tag, lead, one[0], str(from.snapped(Vector3.ONE * 0.1))])
		var turned := Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0 + float(one[1]))), at)
		var rack := _stand(model, turned, float(one[2]))
		if not multiplayer.is_server():
			rack_here.rpc_id(1, model.resource_path, turned, float(one[2]))     # (the host decides: it needs the rack too)
		await _wait(0.5)
		if _say(ride != null, "%s a %s stands in the street before the %s" % [lead, one[0], what]):
			me.pending_vehicle = ride
			ride.rpc_id(1, "request_enter")
			await _wait(1.0)
			var shapes := ride.find_children("*", "CollisionShape3D", true, false).filter(func(c): return c.shape != null and c.get_parent() == ride and not c.disabled)
			var face: float = at.x - float(one[2])
			var deep := -INF
			var past := -INF
			var came := 0.0
			var t := 0.0
			while t < 5.0 and me.vehicle == ride:
				me.auto_drive = Vector3(1.0, 0, 0)
				await get_tree().physics_frame
				t += get_physics_process_delta_time()
				past = -INF
				for c: CollisionShape3D in shapes:
					var box: AABB = c.shape.get_debug_mesh().get_aabb()
					for i in 8:
						past = maxf(past, (c.global_transform * box.get_endpoint(i)).x - face)
				if past < -0.05:
					came = maxf(came, ride.linear_velocity.x)
				deep = maxf(deep, past)
			var told := "a %s driven %s by its own engine: it came on at %.1f m/s, its nose got %.3f m past the rack's near face at the deepest and ends %.3f m past it (under 0: short of it); its middle ends %.2f m before the rack's" % [one[0], one[4], came, deep, past, at.x - ride.global_position.x]
			if one[5]:
				_say(came > 5.0 and deep > -0.1 and deep <= DEEP_MOST and past <= 0.1, "%s %s" % [lead, told])
			else:                                              # (a narrow thing may fit between two hoops, as a person does)
				print("%s note: %s %s" % [tag, lead, told])
			me.auto_drive = null
			me._use()
			await _wait(1.0)
		if is_instance_valid(ride):
			if multiplayer.is_server():
				ride.queue_free()
			else:
				ride_gone.rpc_id(1, ride.get_path())
		rack.queue_free()
		if not multiplayer.is_server():
			rack_gone.rpc_id(1)
		await _wait(0.6)


func _stand(model: PackedScene, where: Transform3D, near: float) -> Node3D:
	var rack: Node3D = model.instantiate()
	main.city.add_child(rack)
	rack.global_transform = where
	if "soft" in broke:
		_soften(rack)
	if "deep" in broke:                                    # (the solid 1.2 m further in than what is drawn, and still short of the middle)
		_soften(rack)
		var wall := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		(shape.shape as BoxShape3D).size = Vector3(0.1, 1.0, 3.3)
		wall.add_child(shape)
		rack.add_child(wall)
		wall.global_position = where.origin + Vector3(-near + DEEP_BY + 0.05, 0.5, 0)
	return rack


@rpc("any_peer", "call_remote", "reliable")
func rack_here(path: String, where: Transform3D, near: float) -> void:
	their_rack = _stand(load(path), where, near)


@rpc("any_peer", "call_remote", "reliable")
func rack_gone() -> void:
	if is_instance_valid(their_rack):
		their_rack.queue_free()


@rpc("any_peer", "call_remote", "reliable")
func ride_gone(path: NodePath) -> void:
	var ride := get_node_or_null(path)
	if ride != null:
		ride.queue_free()


func _all(guest := false) -> void:
	for one: Array in THINGS:
		if guest and not one[3]:
			continue
		var k: Vector2i = one[1]
		var what: String = "%s %s" % ["painted" if one[3] else "plain", {"sale": "yard sale", "rack": "bike rack", "bins": "compost bins"}[one[0]]]
		var root: Node = await _go(k, Vector2(0, -46))
		var found := _of(root, one[2]) if root != null else []
		if not _say(not found.is_empty(), "Y1 %d %s on square %s" % [found.size(), what, k]):
			continue
		var thing: Node3D = found[0]
		if "soft" in broke or "guestsoft" in broke:
			_soften(thing)
		if "onebox" in broke and one[0] == "rack":
			_one_box(thing)
			await get_tree().physics_frame
		if "shut" in broke and one[0] == "bins":
			var wall := StaticBody3D.new()
			var shape := CollisionShape3D.new()
			shape.shape = BoxShape3D.new()
			(shape.shape as BoxShape3D).size = Vector3(1.2, 1.0, 0.1)
			wall.add_child(shape)
			root.add_child(wall)
			wall.global_transform = thing.global_transform * Transform3D(Basis.IDENTITY, Vector3(1.185, 0.5, 0.5))
			await get_tree().physics_frame
		await _one(one[0], thing, "%s at %s" % [what, _flat(thing.global_position).snapped(Vector2(0.1, 0.1))])
		if guest:
			await _wait(1.0)
			guest_state.rpc_id(1, {"stands": me.global_position})
			await _wait(0.5)


func run() -> void:
	main = get_parent()
	get_tree().create_timer(560.0).timeout.connect(func():
		print("%s: FAIL (timed out)" % tag)
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	if not multiplayer.is_server():
		tag = "YARD_THINGS guest"
		await _guest()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var thrown_only := "--yard-things-thrown" in OS.get_cmdline_user_args()
	if not thrown_only:
		await _all()
	for m in ["kit_bike_rack_painted", "kit_bike_rack"]:
		await _thrown(load("res://mods/base/models/%s.glb" % m), m, "Y7")
	if thrown_only:
		print("YARD_THINGS note: Y7 alone was run (--yard-things-thrown): unknown of the rest, not a pass")
		return _done()
	if "--yard-things-alone" in OS.get_cmdline_user_args():
		print("YARD_THINGS note: Y5, the guest's half, NOT RUN (--yard-things-alone): unknown, not a pass")
		return _done()
	var t := 0.0
	while multiplayer.get_peers().is_empty() and t < 120.0:
		await _wait(0.5)
		t += 0.5
	if not _say(not multiplayer.get_peers().is_empty(), "Y5 a guest joins (after %.0f s)" % t):
		return _done()
	var guest: int = multiplayer.get_peers()[0]
	t = 0.0
	while t < 60.0 and not guest_seen.has("ready"):
		await _wait(0.5)
		t += 0.5
	guest_go.rpc_id(guest)
	var worst := 0.0
	var stood := 0
	t = 0.0
	while t < 300.0 and not guest_seen.has("end"):
		await _wait(0.1)
		t += 0.1
		if guest_seen.has("stands"):                          # it stands still there: where does the host see it?
			var body: Node3D = main.players.get_node_or_null(str(guest))
			worst = maxf(worst, body.global_position.distance_to(guest_seen["stands"]) if body != null else 99.0)
			stood += 1
			guest_seen.erase("stands")
	_say(guest_seen.get("end", 99) == 0 and stood == 3 and worst < 0.3, "Y5 the guest's own half: %s; at %d things the host sees it within %.2f m of where it says it stands" % ["never ended" if not guest_seen.has("end") else "%d failed" % guest_seen["end"], stood, worst])
	_done()


func _guest() -> void:
	multiplayer.server_disconnected.connect(func():
		if guest_seen.has("told"):                            # (the host has our word and may go first)
			return
		print("YARD_THINGS guest: FAIL (the host left before the end)")
		get_tree().quit(1))
	guest_state.rpc_id(1, {"ready": true})
	while not guest_seen.has("go"):
		await _wait(0.1)
	await _all(true)
	await _thrown(load("res://mods/base/models/kit_bike_rack_painted.glb"), "kit_bike_rack_painted", "Y5 Y7")
	guest_state.rpc_id(1, {"end": failed})
	guest_seen["told"] = true
	await _wait(1.0)
	_done()
