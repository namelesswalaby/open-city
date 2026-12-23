extends "res://tools/oxgate_field_gate.gd"
## Check: a yard sale's tables, a bike rack and the compost bins stop a person, and can be got up on (card Q20). In the
## real game, both halves, for the painted and the plain model of each:
##   Y1 the thing stands on its square;
##   Y2 a person who walks at it (the walk key held) stops at its face: a table, the row of hoops, the bins' back board;
##   Y3 the open bay of the compost bins is walked into, as far as the back board;
##   Y4 a person climbs onto the table from its end with the jump key and stands on its top; set down on the rack they
##      stand on the hoops;
##   Y5 a guest does Y2 to Y4 on its own machine (the painted ones), and the host sees it stand where it says.
##     godot --headless --path . tools/oxgate_yard_things.tscn -- --host --map=base:region --port=N
##     godot --headless --path . tools/oxgate_yard_things.tscn -- --join=127.0.0.1 --map=base:region --port=N   (beside it, for Y5)
##     ... --yard-things-alone         no guest: Y5 is said to be not run, and is not a pass of it
## Ends YARD_THINGS: PASS or FAIL (the guest's own log: YARD_THINGS guest: PASS or FAIL).
## To see it fail: --yard-things-break=soft (all three drawn and not solid, as they were until 2026-12-23: Y2, Y4),
## --yard-things-break=shut (a box across the open bay: Y3), --yard-things-break=guestsoft on the guest (Y5).

# what, square, its name there, painted
const THINGS := [
	["sale", Vector2i(-67, 77), "Sale*", true], ["sale", Vector2i(-70, 86), "Sale*", false],
	["rack", Vector2i(-70, 81), "Bikes*", true], ["rack", Vector2i(-66, 80), "*bike_rack", false],
	["bins", Vector2i(-70, 84), "Compost*", true], ["bins", Vector2i(-67, 79), "*compost_bins", false]]
# In the thing's own metres: walked at from, towards, and where its face is along the way.
const PUSH := {
	"sale": [Vector3(1.0, 0, 2.2), Vector3(1.0, 0, -0.9), 0.12],
	"rack": [Vector3(0.4, 0, 2.2), Vector3(0.4, 0, -1.5), 0.28],
	"bins": [Vector3(1.185, 0, 2.4), Vector3(1.185, 0, -1.6), -0.44]}
const TABLE_END := [Vector3(3.2, 0, -0.25), Vector3(1.0, 0, -0.25)]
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
	get_tree().create_timer(420.0).timeout.connect(func():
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
	await _all()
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
	while t < 200.0 and not guest_seen.has("end"):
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
	guest_state.rpc_id(1, {"end": failed})
	guest_seen["told"] = true
	await _wait(1.0)
	_done()
