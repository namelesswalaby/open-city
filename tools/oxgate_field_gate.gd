extends Node
## Check: the field gate south of Maple Street (oxgate_edge_s5) can be driven to, and nobody sinks into the ditch
## beside it nor into a raised garden bed (card Q20, items 826 and 827). In the real game, both halves:
##   G0 the ditch, its drive, the gate and a raised bed are on the squares the city builds;
##   G1 from the street over the culvert's drive to the gate there is no step over STEP and nothing steeper than STEEP,
##      along the drive's middle and both wheel tracks;
##   G2 a sedan drives from the street over the drive to the gate, and backs out to the street again, unhurt;
##   G3 a person walks the same way with the walk key alone;
##   G4 a person set down on the ditch's bottom, its banks and its drive stands on what is drawn; one set down on a raised
##      bed stands on the bed; and the rim of a back yard's pool is solid to its outer edge, all the way round;
##   G5 a guest does G3 and G4 (not the rim) on its own machine, and the host sees it stand as high as it says.
##     godot --headless --path . tools/oxgate_field_gate.tscn -- --host --map=base:region --port=N
##     godot --headless --path . tools/oxgate_field_gate.tscn -- --join=127.0.0.1 --map=base:region --port=N   (beside it, for G5)
##     ... --field-gate-alone         no guest: G5 is said to be not run, and is not a pass of it
## Ends FIELD_GATE: PASS or FAIL (the guest's own log: FIELD_GATE guest: PASS or FAIL).
## To see it fail: --field-gate-break=step (the drive 0.74 m high with no slope: G1, G2, G3), --field-gate-break=soft (the
## ditch and the beds drawn and not solid, as they were until 2026-12-23: G4), --field-gate-break=rim (the pool solid to its
## wall and not under the rim, as it was until 2026-12-23: G4), --field-gate-break=guestsoft on the guest (G5).

const DITCH := Vector2i(-60, 85)
const BEDS := Vector2i(-71, 84)
const POOL := Vector2i(-71, 79)
const POOL_AT := Vector3(1.35, 0, 0.35)      # the pool's middle in its yard's own metres (art/kit_backyard_b.py)...
const RIM := 2.335                            # ...and a circle on the rim, whose twelve corners reach 2.38
const STEP := 0.06               # m between two places 5 cm apart (the drive's 1 in 6 makes 0.01)
const STEEP := 1.0 / 5.0         # over any half metre (1 in 6, and the ground's own fall)
const NEAR := 0.15               # m: feet this close to the drawn surface stand on it
const HURT_MOST := 1.0

var main: Node
var me: Node3D
var car: Node3D
var failed := 0
var broke: Array = []
var guest_seen := {}
var tag := "FIELD_GATE"


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--field-gate-break="):
			broke.append(a.get_slice("=", 1))
	call_deferred("run")


func _say(ok: bool, what: String) -> bool:
	print("%s %s: %s" % [tag, "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
	return ok


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _flat(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


func _done() -> void:
	if is_instance_valid(me):
		me.auto_drive = null
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	get_tree().quit(0 if failed == 0 else 1)


## The world's solids straight under a place (not cars, people or props): a height, or -INF.
func _top(at: Vector2) -> float:
	var y: float = main.city.height(at.x, at.y)
	var ray := PhysicsRayQueryParameters3D.create(Vector3(at.x, y + 3.0, at.y), Vector3(at.x, y - 2.0, at.y), 1)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(ray)
	return hit["position"].y if hit.has("position") else -INF


## The highest drawn surface of a thing straight under a place, or -INF.
func _drawn(thing: Node3D, at: Vector2) -> float:
	var best := -INF
	for m: MeshInstance3D in thing.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not m.is_visible_in_tree():
			continue
		var from := m.global_transform.affine_inverse() * Vector3(at.x, thing.global_position.y + 6.0, at.y)
		var way := (m.global_transform.basis.inverse() * Vector3.DOWN).normalized()
		var tm := m.mesh.generate_triangle_mesh()
		var hit: Dictionary = tm.intersect_ray(from, way) if tm != null else {}
		if not hit.is_empty():
			best = maxf(best, (m.global_transform * (hit["position"] as Vector3)).y)
	return best


func _hold(at: Vector3) -> void:
	Input.action_release("move_fwd")
	me.velocity = Vector3.ZERO
	me.global_position = at


## Stands the player by a square and waits until it is built. Its root, or null.
func _go(k: Vector2i, by: Vector2) -> Node:
	var at := Vector3(k.x * 100.0 + by.x, 0, k.y * 100.0 + by.y)
	at = main.ground(at) + Vector3.UP * 0.5
	_hold(at)
	main.city.refresh()
	var t := 0.0
	while t < 120.0 and not main.city.is_loaded(k):
		await _wait(0.25)
		t += 0.25
		if _flat(me.global_position).distance_to(_flat(at)) > 3.0:
			_hold(at)
	await _wait(1.5)
	return main.city.cells.get(k, {}).get("root")


## The things of that name on a square (by name: one put back from a kept city's file does not say which model it is).
func _of(root: Node, called: String) -> Array:
	return root.find_children(called, "Node3D", true, false)


func _soften(thing: Node) -> void:
	for b: CollisionObject3D in thing.find_children("*", "CollisionObject3D", true, false):
		b.collision_layer = 0


## Walks to a place by the walk key. "" or where they were stopped.
func _walk(goal: Vector2) -> String:
	var left := _flat(me.global_position).distance_to(goal) / 1.5 + 4.0
	Input.action_press("move_fwd")
	while _flat(me.global_position).distance_to(goal) > 0.6 and left > 0.0:
		var d := goal - _flat(me.global_position)
		me.rotation.y = atan2(-d.x, -d.y)
		await get_tree().physics_frame
		left -= get_physics_process_delta_time()
	Input.action_release("move_fwd")
	return "" if left > 0.0 else "stopped at %s on the way to %s" % [_flat(me.global_position).snapped(Vector2(0.1, 0.1)), goal.snapped(Vector2(0.1, 0.1))]


## Drives the car straight to a place, forward or back, at `speed` m/s. "" or what went wrong.
func _drive(goal: Vector2, speed: float, back := false) -> String:
	var from := _flat(car.global_position)
	var dir := (goal - from).normalized()
	var began: float = car.health
	var still := 0.0
	var t := 0.0
	var why := ""
	while (goal - _flat(car.global_position)).dot(dir) > 0.15:
		var at := _flat(car.global_position)
		var aim := from + dir * ((at - from).dot(dir) + 4.0)
		var local := car.to_local(Vector3(aim.x, car.global_position.y, aim.y))
		var turn := atan(2.6 * 2.0 * local.x / maxf(local.x * local.x + local.z * local.z, 0.5))
		var rolling: float = car.linear_velocity.dot(car.global_basis.z) * (-1.0 if back else 1.0)
		var want := minf(speed, sqrt(2.0 * 1.5 * maxf(at.distance_to(goal), 0.0)) + 0.5)
		var gas := clampf((want - rolling) * 0.55, 0.0, 1.0)
		me.auto_drive = Vector3(-gas if back else gas, clampf(turn / float(car.max_steer), -1.0, 1.0), clampf((rolling - want - 0.25) * 0.6, 0.0, 1.0))
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		still = still + dt if car.linear_velocity.length() < 0.3 else 0.0
		if still > 4.0 or t > 60.0:
			why = "stuck at %s, %.1f m short" % [at.snapped(Vector2(0.1, 0.1)), at.distance_to(goal)]
			break
		if me.vehicle != car:
			why = "no longer at the wheel at %s" % at.snapped(Vector2(0.1, 0.1))
			break
	var held := 0.0
	while held < 3.0 and me.vehicle == car and car.linear_velocity.length() > 0.15:
		me.auto_drive = Vector3(0, 0, 1)
		await get_tree().physics_frame
		held += get_physics_process_delta_time()
	if why == "" and began - float(car.health) > HURT_MOST:
		why = "the car was hurt: %.0f to %.0f" % [began, car.health]
	return why


## The person's half (G3, G4), the host's or a guest's: "" or what is wrong, in plain words.
func _on_foot(ditch: Node3D, gate: Node3D) -> Dictionary:
	var drive := ditch.to_global(Vector3(4.7, 0, 0))
	var from := Vector2(drive.x, DITCH.y * 100.0 - 46.0)
	_hold(main.ground(Vector3(from.x, 0, from.y)) + Vector3.UP * 0.3)
	await _wait(1.0)
	var walked: String = await _walk(Vector2(drive.x, gate.global_position.z - 1.0))
	var bad: Array = []
	var words: Array = []
	for spot: Array in [["the bottom", Vector3(-1.8, 0, 0)], ["the street's bank", Vector3(-2.4, 0, 1.2)], ["the field's bank", Vector3(-2.4, 0, -1.2)], ["the drive", Vector3(4.7, 0, 0)]]:
		var at := _flat(ditch.to_global(spot[1]))
		var top := _drawn(ditch, at)
		_hold(Vector3(at.x, top + 0.25, at.y))
		await _wait(1.2)
		var here := _flat(me.global_position)
		var feet := me.global_position.y - _drawn(ditch, here)
		words.append("%s %+.2f" % [spot[0], feet])
		if absf(feet) > NEAR:
			bad.append("%s: feet %.2f m from what is drawn" % [spot[0], feet])
	return {"walked": walked, "bad": bad, "words": words}


func _on_bed(bed: Node3D) -> Dictionary:
	var at := bed.global_position
	_hold(at + Vector3.UP * 1.6)
	await _wait(1.5)
	var up := me.global_position.y - at.y
	return {"up": up, "ok": up > 0.55 and up < 1.4 and _flat(me.global_position).distance_to(_flat(at)) < 1.6}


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
		tag = "FIELD_GATE guest"
		await _guest()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var root: Node = await _go(DITCH, Vector2(8, -46))
	var ditches := _of(root, "Ditch") if root != null else []
	var gates := _of(root, "FieldGate") if root != null else []
	if not _say(ditches.size() == 1 and gates.size() == 1, "G0 %d ditch and %d gate on square %s" % [ditches.size(), gates.size(), DITCH]):
		return _done()
	var ditch: Node3D = ditches[0]
	var gate: Node3D = gates[0]
	var drive := ditch.to_global(Vector3(4.7, 0, 0))
	if "soft" in broke:
		_soften(ditch)
	if "step" in broke:                                    # (as the drive stood when it was first made solid: a 0.74 m block)
		_soften(ditch)
		var wall := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		(shape.shape as BoxShape3D).size = Vector3(2.6, 0.74, 3.16)
		wall.add_child(shape)
		root.add_child(wall)
		wall.global_position = drive + Vector3.UP * 0.37
	await get_tree().physics_frame
	await get_tree().physics_frame

	# G1: the way's own shape
	var step := 0.0
	var steep := 0.0
	var where := Vector2.ZERO
	var no_floor := 0
	for off in [-0.8, 0.0, 0.8]:
		var ys := PackedFloat32Array()
		var z := DITCH.y * 100.0 - 50.0
		while z < gate.global_position.z - 0.3:
			var y := _top(Vector2(drive.x + off, z))
			if y == -INF:
				no_floor += 1
			ys.append(y)
			z += 0.05
		for i in range(1, ys.size()):
			if absf(ys[i] - ys[i - 1]) > step:
				step = absf(ys[i] - ys[i - 1])
				where = Vector2(drive.x + off, DITCH.y * 100.0 - 50.0 + i * 0.05)
			if i >= 10:
				steep = maxf(steep, absf(ys[i] - ys[i - 10]) / 0.5)
	_say(step <= STEP and steep <= STEEP and no_floor == 0, "G1 the street to the gate: the highest step %.3f m (at %s), the steepest half metre 1 in %.1f, %d places with no floor; the drive's top %.2f m over the land" % [
		step, where.snapped(Vector2(0.1, 0.1)), 1.0 / maxf(steep, 0.001), no_floor, _top(_flat(drive)) - main.city.height(drive.x, drive.z)])

	# G2: a car
	var start := Vector3(drive.x, 0, DITCH.y * 100.0 - 53.0)
	_hold(main.ground(start + Vector3(5, 0, 0)) + Vector3.UP * 0.3)
	await _wait(0.5)
	start = main.ground(start) + Vector3.UP * 0.6
	main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(Basis.IDENTITY, start))
	await _wait(1.5)
	car = main.find_entity("base:sedan", start, 5.0)
	if _say(car != null, "G2 a sedan stands in the street facing the gate"):
		me.pending_vehicle = car
		car.rpc_id(1, "request_enter")
		await _wait(1.0)
		var why: String = await _drive(Vector2(drive.x, gate.global_position.z - 3.3), 3.5)
		_say(why == "", "G2 the street to the gate: %s, %.1f m from the gate" % ["driven" if why == "" else why, _flat(car.global_position).distance_to(_flat(Vector3(drive.x, 0, gate.global_position.z)))])
		if why == "":
			why = await _drive(Vector2(drive.x, start.z), 3.0, true)
			_say(why == "", "G2 backed out to the street: %s" % ("driven" if why == "" else why))
		me.auto_drive = null
		me._use()
		await _wait(0.8)
		car.queue_free()
		await _wait(0.3)

	# G3, G4
	var foot: Dictionary = await _on_foot(ditch, gate)
	_say(foot["walked"] == "", "G3 a person from the street to the gate: %s" % ("walked" if foot["walked"] == "" else foot["walked"]))
	_say((foot["bad"] as Array).is_empty(), "G4 feet over the drawn ditch, m: %s%s" % [", ".join(foot["words"]), "" if (foot["bad"] as Array).is_empty() else "; " + "; ".join(foot["bad"])])
	root = await _go(BEDS, Vector2(0, -46))
	var beds := _of(root, "Bed*") if root != null else []
	if _say(not beds.is_empty(), "G0 %d raised beds on square %s" % [beds.size(), BEDS]):
		if "soft" in broke:
			for b in beds:
				_soften(b)
		var on: Dictionary = await _on_bed(beds[0])
		_say(on["ok"], "G4 a person set down on a raised bed at %s stands %.2f m up" % [_flat((beds[0] as Node3D).global_position).snapped(Vector2(0.1, 0.1)), on["up"]])

	root = await _go(POOL, Vector2(0, -46))
	var yards := _of(root, "Yard*backyard_b") if root != null else []
	if yards.is_empty() and root != null:
		print("FIELD_GATE note: what is called a back yard there: ", root.find_children("*backyard*", "", true, false).map(func(n): return "%s %s" % [n.get_class(), root.get_path_to(n)]))
	if _say(not yards.is_empty(), "G0 %d yards with a pool on square %s" % [yards.size(), POOL]):
		var yard: Node3D = yards[0]
		if "rim" in broke:
			_soften(yard)
			var wall := StaticBody3D.new()
			var shape := CollisionShape3D.new()
			shape.shape = CylinderShape3D.new()
			(shape.shape as CylinderShape3D).radius = 2.29
			(shape.shape as CylinderShape3D).height = 1.05
			wall.add_child(shape)
			root.add_child(wall)
			wall.global_position = yard.to_global(POOL_AT) + Vector3.UP * 0.525
			await get_tree().physics_frame
			await get_tree().physics_frame
		var gap := 0.0
		var asked := 0
		for i in 12:                                          # (at its corners, where the rim reaches furthest)
			var at := _flat(yard.to_global(POOL_AT + Vector3(cos(TAU * i / 12.0), 0, sin(TAU * i / 12.0)) * RIM))
			var drawn := _drawn(yard, at)
			if drawn - yard.global_position.y < 0.9:
				continue
			asked += 1
			gap = maxf(gap, absf(drawn - _top(at)))
		_say(asked >= 8 and gap <= NEAR, "G4 the pool's rim at %s, %d places round it: the solid is at most %.2f m from what is drawn" % [_flat(yard.global_position).snapped(Vector2(0.1, 0.1)), asked, gap])

	# G5
	if "--field-gate-alone" in OS.get_cmdline_user_args():
		print("FIELD_GATE note: G5, the guest's half, NOT RUN (--field-gate-alone): unknown, not a pass")
		return _done()
	_hold(main.ground(Vector3(DITCH.x * 100.0 + 12.0, 0, DITCH.y * 100.0 - 46.0)) + Vector3.UP * 0.3)
	var t := 0.0
	while multiplayer.get_peers().is_empty() and t < 120.0:
		await _wait(0.5)
		t += 0.5
	if not _say(not multiplayer.get_peers().is_empty(), "G5 a guest joins (after %.0f s)" % t):
		return _done()
	var guest: int = multiplayer.get_peers()[0]
	t = 0.0
	while t < 60.0 and not guest_seen.has("ready"):
		await _wait(0.5)
		t += 0.5
	guest_go.rpc_id(guest)
	var worst := 0.0
	t = 0.0
	while t < 200.0 and not guest_seen.has("end"):
		await _wait(0.1)
		t += 0.1
		if guest_seen.has("stands"):                          # it stands still there: where does the host see it?
			var body: Node3D = main.players.get_node_or_null(str(guest))
			worst = maxf(worst, body.global_position.distance_to(guest_seen["stands"]) if body != null else 99.0)
			guest_seen.erase("stands")
	_say(guest_seen.get("end", 99) == 0 and worst < 0.3, "G5 the guest's own half: %s; the host sees it within %.2f m of where it says it stands" % ["never ended" if not guest_seen.has("end") else "%d failed" % guest_seen["end"], worst])
	_done()


func _guest() -> void:
	multiplayer.server_disconnected.connect(func():
		if guest_seen.has("told"):                            # (the host has our word and may go first)
			return
		print("FIELD_GATE guest: FAIL (the host left before the end)")
		get_tree().quit(1))
	guest_state.rpc_id(1, {"ready": true})
	while not guest_seen.has("go"):
		await _wait(0.1)
	var root: Node = await _go(DITCH, Vector2(8, -46))
	var ditches := _of(root, "Ditch") if root != null else []
	var gates := _of(root, "FieldGate") if root != null else []
	if _say(ditches.size() == 1 and gates.size() == 1, "G5 %d ditch and %d gate built here" % [ditches.size(), gates.size()]):
		if "guestsoft" in broke:
			_soften(ditches[0])
		var foot: Dictionary = await _on_foot(ditches[0], gates[0])
		_say(foot["walked"] == "", "G5 from the street to the gate: %s" % ("walked" if foot["walked"] == "" else foot["walked"]))
		_say((foot["bad"] as Array).is_empty(), "G5 feet over the drawn ditch, m: %s%s" % [", ".join(foot["words"]), "" if (foot["bad"] as Array).is_empty() else "; " + "; ".join(foot["bad"])])
		await _wait(1.0)
		guest_state.rpc_id(1, {"stands": me.global_position})
		await _wait(0.5)
	root = await _go(BEDS, Vector2(0, -46))
	var beds := _of(root, "Bed*") if root != null else []
	if _say(not beds.is_empty(), "G5 %d raised beds built here" % beds.size()):
		if "guestsoft" in broke:
			_soften(beds[0])
		var on: Dictionary = await _on_bed(beds[0])
		_say(on["ok"], "G5 set down on a raised bed: stands %.2f m up" % on["up"])
		await _wait(1.0)
		guest_state.rpc_id(1, {"stands": me.global_position})
		await _wait(0.5)
	guest_state.rpc_id(1, {"end": failed})
	guest_seen["told"] = true
	await _wait(1.0)
	_done()


@rpc("authority", "call_remote", "reliable")
func guest_go() -> void:
	guest_seen["go"] = true


@rpc("any_peer", "call_remote", "reliable")
func guest_state(seen: Dictionary) -> void:
	guest_seen.merge(seen, true)
