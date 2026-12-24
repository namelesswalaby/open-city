extends "res://tools/oxgate_field_gate.gd"
## Check: a yard sale's tables, a bike rack and the compost bins stop a person, and can be got up on (card Q20). In the
## real game, both halves, for the painted and the plain model of each:
##   Y1 the thing stands on its square;
##   Y2 a person who walks at it (the walk key held) stops 0.35 m (the body's half width) from each face, to 0.06 m: both
##      tables, a hoop of the rack, the bins' back board from behind and the four side walls, each walked at on its own;
##   Y3 the open bay of the compost bins is walked into, as far as the back board;
##   Y4 a person climbs onto the table from its end with the jump key and stands on its top; set down on the rack they
##      stand on a hoop;
##   Y6 between two hoops of the rack a person walks through, and in and back out, and the ground is what is underfoot
##      there: nothing holds them in the air at the hoops' height;
##   Y7 a sedan and a motorcycle thrown at the rack at 10 m/s, front and end, stop at it: a hoop's solid is 5 cm thin;
##   Y5 a guest does Y2 to Y4 and Y6 on its own machine (all six, painted and plain), and the host sees it stand where it says.
##     godot --headless --path . tools/oxgate_yard_things.tscn -- --host --map=base:region --port=N
##     godot --headless --path . tools/oxgate_yard_things.tscn -- --join=127.0.0.1 --map=base:region --port=N   (beside it, for Y5)
##     ... --yard-things-alone         no guest: Y5 is said to be not run, and is not a pass of it
##     ... --yard-things-thrown        Y7 alone, to try a change of the rack's
## Ends YARD_THINGS: PASS or FAIL (the guest's own log: YARD_THINGS guest: PASS or FAIL).
## Made faults on the models' solids (--yard-things-break=fault=NAME): back (the bins' back board gone), wall1 to wall4 (one of the
## bins' walls gone, left to right), table2 (the west table gone), far (all solids 0.20 m out), low (the tables' tops 0.13 m low): each fails.
## --yard-things-break=guestplain on the guest: its plain models are not solid (Y5).
## To see it fail: --yard-things-break=soft (all three drawn and not solid, as they were until 2026-12-23: Y2, Y4, Y7),
## --yard-things-break=onebox (one solid round the whole rack, as it was until 2026-12-23: Y6), --yard-things-break=shut (a box across the open bay: Y3), --yard-things-break=guestsoft on the guest (Y5).

# what, square, its name there, painted
const THINGS := [
	["sale", Vector2i(-67, 77), "Sale*", true], ["sale", Vector2i(-70, 86), "Sale*", false],
	["rack", Vector2i(-70, 81), "Bikes*", true], ["rack", Vector2i(-66, 80), "*bike_rack", false],
	["bins", Vector2i(-70, 84), "Compost*", true], ["bins", Vector2i(-67, 79), "*compost_bins", false]]
# In the thing's own metres, each walk: its name, walked at from, towards, where the face it should stop at is, along which axis.
# The five solids of the compost bins and both tables are each walked at (Codex, 6e71011ca): taking any one of them away fails its walk.
const FACES := {
	"sale": [["Y2 east table", Vector3(1.0, 0, 2.2), Vector3(1.0, 0, -0.9), 0.12, "z"],
		["Y2 west table", Vector3(-1.1, 0, 2.2), Vector3(-1.1, 0, -0.9), 0.02, "z"]],
	"rack": [["Y2 hoop", Vector3(0.0, 0, 2.2), Vector3(0.0, 0, -1.5), 0.366, "z"]],
	"bins": [["Y3 open bay to its back board", Vector3(1.185, 0, 2.4), Vector3(1.185, 0, -1.6), -0.44, "z"],
		["Y2 back board from behind, at a bay's middle", Vector3(0.0, 0, -2.4), Vector3(0.0, 0, 1.6), -0.56, "z"],
		["Y2 left end wall", Vector3(-3.4, 0, 0.1), Vector3(0.0, 0, 0.1), -1.825, "x"],
		["Y2 left divider, from the middle bay", Vector3(0.0, 0, 0.1), Vector3(-1.2, 0, 0.1), -0.545, "x"],
		["Y2 right divider, from the middle bay", Vector3(0.0, 0, 0.1), Vector3(1.2, 0, 0.1), 0.545, "x"],
		["Y2 right end wall", Vector3(3.4, 0, 0.1), Vector3(0.0, 0, 0.1), 1.825, "x"]]}
# Climbed onto, from the end of each table, with the jump key.
const TABLES := [["east table", Vector3(3.2, 0, -0.25), Vector3(1.0, 0, -0.25)], ["west table", Vector3(-3.2, 0, -0.35), Vector3(-1.1, 0, -0.35)]]
const STOP := 0.35               # m: a person who is stopped has their middle this far from the face (the body is 0.70 m across)...
const STOP_TOL := 0.06           # ...to within this: a solid 0.20 m out, or 0.10 m, is a fault, not a pass
const TOP_TOL := 0.03            # m: feet this close to the drawn top (the gate check's 0.15 would let a table 13 cm low pass)
const GAP_X := 0.4               # the middle between two of the rack's hoops
const STREET := Vector3(-6000, 0, 8447)     # Maple Street, straight and level: the rack stands in the road about here for Y7...
const STREET_ON := Vector2i(-60, 84)         # ...on this square's edge


func _ready() -> void:
	tag = "YARD_THINGS"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--yard-things-break="):
			broke.append(a.split("=", true, 1)[1])
	call_deferred("run")


## A made fault on the solids of one thing, for the checks to be seen failing. `what` is one of: "back" (the bins' back
## board gone), "wall1" to "wall4" (a side wall of the bins gone, left to right), "table2" (the yard sale's west table
## gone), "far" (every solid 0.20 m further out along +Z), "low" (every solid squashed to 0.82 of its height: a
## 0.73 m top is at 0.60 m). Returns false if the thing is not the kind it hurts.
func _fault(thing: Node3D, kind: String, what: String) -> bool:
	if (what == "back" or what.begins_with("wall")) and kind != "bins":
		return false
	if what == "table2" and kind != "sale":
		return false
	if what == "low" and kind != "sale":
		return false
	var changed := 0
	for body: CollisionObject3D in thing.find_children("*", "CollisionObject3D", true, false):
		for node in body.get_children():
			var cs := node as CollisionShape3D
			if cs == null or not cs.shape is ConcavePolygonShape3D:
				continue
			var faces: PackedVector3Array = (cs.shape as ConcavePolygonShape3D).get_faces()
			var out := PackedVector3Array()
			var to_thing := thing.global_transform.affine_inverse() * cs.global_transform
			for i in range(0, faces.size(), 3):
				var tri := [to_thing * faces[i], to_thing * faces[i + 1], to_thing * faces[i + 2]]
				var drop := false
				match what:
					"back":
						drop = tri.any(func(v: Vector3): return v.z < -0.45 or v.y > 0.91)
					"wall1", "wall2", "wall3", "wall4":
						var px: float = [-1.78, -0.59, 0.59, 1.78][int(what.right(1)) - 1]
						drop = tri.all(func(v: Vector3): return absf(v.x - px) < 0.05)
					"table2":
						drop = tri.all(func(v: Vector3): return v.x < -0.2)
				if drop:
					changed += 1
					continue
				for v: Vector3 in tri:
					if what == "far":
						v.z += 0.2
					elif what == "low":
						v.y *= 0.82
					out.append(to_thing.affine_inverse() * v)
			if out.size() != faces.size():
				changed += 1
			var shape := ConcavePolygonShape3D.new()
			shape.set_faces(out)
			cs.shape = shape
			if what == "far" or what == "low":
				changed += 1
	print("YARD_THINGS note: made fault '%s' on a %s: %d solid shape(s) changed" % [what, kind, changed])
	return changed > 0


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
	for w: Array in FACES[kind]:
		var axis: int = 0 if w[4] == "x" else 2
		var end: Vector3 = await _push(thing, w[1], w[2], 3.0)
		var face: float = w[3]
		var short := absf(end[axis] - face)
		var same_side: bool = signf(end[axis] - face) == signf(w[1][axis] - face)       # (not through it and out the far side)
		var drift := absf(end[2 - axis] - float(w[1][2 - axis]))
		_say(same_side and absf(short - STOP) < STOP_TOL and drift < 0.5, "%s, %s: walked at from %.1f m off, stopped %.2f m from its face (wanted %.2f, at %s)" % [
			w[0], what, absf(w[1][axis] - face), short, STOP, end.snapped(Vector3.ONE * 0.01)])
	if kind == "bins":
		return
	if kind == "sale":
		for table: Array in TABLES:
			var end: Vector3 = await _push(thing, table[1], table[2], 4.0, true)
			var on: bool = absf(end.y - 0.73) < TOP_TOL and absf(end.x - table[2].x) < 1.0 and absf(end.z - table[2].z) < 0.5
			_say(on and me.is_on_floor(), "Y4 %s, %s: climbed onto from its end, feet %.2f m up on a top of 0.73 m (at %s)" % [table[0], what, end.y, end.snapped(Vector3.ONE * 0.01)])
		return
	_hold(thing.to_global(Vector3(0, 0.86 + 0.3, 0)))
	await _wait(1.2)
	var end := thing.to_local(me.global_position)
	var on: bool = absf(end.y - 0.86) < TOP_TOL and absf(end.x) < 1.0 and absf(end.z) < 0.5
	_say(on and me.is_on_floor(), "Y4 %s: set down on, feet %.2f m up on a top of 0.86 m (at %s)" % [what, end.y, end.snapped(Vector3.ONE * 0.01)])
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


## Y7: the rack stood in a straight street, and things thrown at it. Where each one's middle ends, in metres before the rack's.
func _thrown(model: PackedScene, what: String) -> void:
	await _go(STREET_ON, Vector2(0, 40))
	var waited := 0.0                                          # (a square is shown before its ground bears: wait for a solid)
	while waited < 60.0 and (_top(_flat(STREET)) == -INF or _top(_flat(STREET) + Vector2(-9, 0)) == -INF or _top(_flat(STREET) + Vector2(-9, -5)) == -INF):
		_hold(main.ground(STREET + Vector3(-9, 0, -5)) + Vector3.UP * 0.5)
		await _wait(0.25)
		waited += 0.25
	if not _say(waited < 60.0, "Y7 the street on square %s bears, after %.1f s" % [STREET_ON, waited]):
		return
	for one: Array in [["base:sedan", 0.0, 0.0, "at its front"], ["base:sedan", 90.0, 0.0, "at its end"], ["base:motorcycle", 0.0, 0.0, "at a hoop"], ["base:motorcycle", 0.0, GAP_X, "at a gap"]]:
		var at := Vector3.ZERO
		var ride: RigidBody3D = null
		for along: float in [0.0, 12.0, -12.0, 24.0, -24.0, 36.0]:          # (a parked car or a tree may have the place)
			var on := STREET + Vector3(along, 0, 0)                                  # (main.ground adds the land's height to the y it is given: ask from 0)
			at = main.ground(on)
			var from: Vector3 = main.ground(on + Vector3(-9.0, 0, float(one[2]))) + Vector3.UP * 0.6
			_hold(main.ground(on + Vector3(-9.0, 0, -5.0)) + Vector3.UP * 0.3)      # (a spawn is refused more than 12 m off)
			await _wait(0.5)
			main.rpc_id(1, "request_spawn", one[0], Transform3D(Basis(Vector3.UP, PI / 2.0), from))
			await _wait(1.0)
			ride = main.find_entity(one[0], from, 2.0)
			if ride != null:
				break
			print("YARD_THINGS note: Y7 no %s could be put down at %s" % [one[0], str(from.snapped(Vector3.ONE * 0.1))])
		var rack: Node3D = model.instantiate()
		main.city.add_child(rack)
		rack.global_transform = Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0 + float(one[1]))), at)
		if "soft" in broke:
			_soften(rack)
		await _wait(0.3)
		if _say(ride != null, "Y7 a %s stands in the street before the %s" % [one[0], what]):
			ride.contact_monitor = true
			ride.max_contacts_reported = 16
			var t := 0.0
			var told_at := -1                                  # the step the engine first says it touches the rack (late, and by how much differs run to run)
			var speeds: Array[float] = []
			var xs: Array[float] = []
			var was := ride.global_position.x
			while t < 4.0:
				if told_at < 0 and t < 1.6:                    # held at 10 m/s until it touches the rack itself
					ride.sleeping = false
					ride.linear_velocity = Vector3(10.0, ride.linear_velocity.y, 0)
				await get_tree().physics_frame
				var dt := get_physics_process_delta_time()
				t += dt
				speeds.append((ride.global_position.x - was) / dt)
				was = ride.global_position.x
				xs.append(was)
				if told_at < 0:
					for body in ride.get_colliding_bodies():
						if rack.is_ancestor_of(body):
							told_at = speeds.size() - 1
			var short := at.x - ride.global_position.x
			var last := -1                                     # the last step at full speed before the touch is told: where it ran into something
			for i in mini(told_at + 1, speeds.size()):
				if speeds[i] > 9.0:
					last = i
			var came := speeds[last] if last >= 0 else 0.0
			var by := at.x - xs[last] if last >= 0 else INF    # how far before the rack's middle it was then
			var here: bool = told_at >= 0 and came > 9.0 and by <= short + 1.0
			var told := "a %s thrown %s: %s, at %.1f m/s until %.2f m before the rack's middle (the touch was told %d steps later), and it came to rest %.2f m before it" % [one[0], one[3], "it never touched the rack" if told_at < 0 else "it touched the rack", came, by, told_at - last if told_at >= 0 else 0, short]
			if one[2] == 0.0:
				_say(here and short > 0.0, "Y7 " + told)
			else:                                              # (a narrow thing may fit between two hoops, as a person does)
				print("YARD_THINGS note: Y7 " + told)
			ride.queue_free()
		rack.queue_free()
		await _wait(0.4)


func _all(guest := false) -> void:
	for one: Array in THINGS:
		var k: Vector2i = one[1]
		var what: String = "%s %s" % ["painted" if one[3] else "plain", {"sale": "yard sale", "rack": "bike rack", "bins": "compost bins"}[one[0]]]
		var root: Node = await _go(k, Vector2(0, -46))
		var found := _of(root, one[2]) if root != null else []
		if not _say(not found.is_empty(), "Y1 %d %s on square %s" % [found.size(), what, k]):
			continue
		var thing: Node3D = found[0]
		if "soft" in broke or "guestsoft" in broke or ("guestplain" in broke and not one[3]):
			_soften(thing)
		for b: String in broke:
			if b.begins_with("fault="):
				_fault(thing, one[0], b.get_slice("=", 1))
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
	var thrown_only := "--yard-things-thrown" in OS.get_cmdline_user_args()
	if not thrown_only:
		await _all()
	for m in ["kit_bike_rack_painted", "kit_bike_rack"]:
		await _thrown(load("res://mods/base/models/%s.glb" % m), m)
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
	while t < 200.0 and not guest_seen.has("end"):
		await _wait(0.1)
		t += 0.1
		if guest_seen.has("stands"):                          # it stands still there: where does the host see it?
			var body: Node3D = main.players.get_node_or_null(str(guest))
			worst = maxf(worst, body.global_position.distance_to(guest_seen["stands"]) if body != null else 99.0)
			stood += 1
			guest_seen.erase("stands")
	_say(guest_seen.get("end", 99) == 0 and stood == THINGS.size() and worst < 0.15, "Y5 the guest's own half: %s; at %d things the host sees it within %.2f m of where it says it stands" % ["never ended" if not guest_seen.has("end") else "%d failed" % guest_seen["end"], stood, worst])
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
