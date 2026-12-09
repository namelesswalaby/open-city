extends Node
## Check: Open City Bank is walked into (the PC's item 324; mods/base/blocks/bank.tscn, written by
## tools/make_bank.py from art/bank.py's models).
##     -- --host --bankwalk --port=24601
## Stands the whole block scene high over the city on a patch of ground of its own, and checks that:
##   W1 the nodes the Mac's bank drives are there: VaultDoor and VaultGate (each with metadata shut and
##      open_deg), six tills, four cash trolleys, the van's bay, four cash machines;
##   W2 solids: the plinth's front, the hall's front glass, the counter and its glass screen, the
##      vault's walls, the podium's roof over 11 m;
##   W3 openings: the revolving door's passage, both side doors, the staff door, the manager's door,
##      the loading bay's shutter, and the vault's doorway with its door and gate open; with the door
##      put to its "shut" transform the doorway is closed;
##   W4 the climbs: the front steps and the stairs down to the vault rise in steps no higher than
##      0.25 m all the way from the ground to the hall's floor (4 m), with 2 m of headroom over each;
##   W5 a person (a capsule 0.35 m round, 1.8 m tall) walks from the landing through the revolving
##      door, across the hall to the counter; and from the foot of the stairs across the dock,
##      through the vault's door and gate, to the trolleys.
## Ends with BANKWALK: PASS or FAIL. To see it fail: --bankwalk-break=shut leaves the vault's door
## shut (W3 and W5 must fail); --bankwalk-break=fat walks a person too wide for the doors (W5).

const SCENE := "res://mods/base/blocks/bank.tscn"
const O := Vector3(0, 600, 0)
const HALL := 4.0

var main: Node
var failed := 0
var holder: Node3D
var space: PhysicsDirectSpaceState3D
var brk := ""


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bankwalk-break="):
			brk = a.get_slice("=", 1)
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "BankWalk"
	main.add_child(holder)
	var bank: Node3D = (load(SCENE) as PackedScene).instantiate()
	for folder in ["Things", "Lamps"]:          # the game's things and lamps want the city; not walked here
		var n := bank.get_node_or_null(folder)
		if n:
			bank.remove_child(n)
			n.free()
	holder.add_child(bank)
	bank.global_position = O
	_ground(O + Vector3(0, -0.5, 0), Vector3(110, 1, 110))

	# --- W1: the named nodes.
	var need := ["VaultDoor", "VaultGate", "VanBay", "VanBay/Van", "GuardPost", "Manager", "Counter"]
	for i in 6:
		need.append("Tills/Till%d" % (i + 1))
	for i in 4:
		need.append("Cash/CashTrolley%d" % (i + 1))
		need.append("CashMachines/CashMachine%d" % (i + 1))
	var missing := []
	for p in need:
		if bank.get_node_or_null(p) == null:
			missing.append(p)
	var door: Node3D = bank.get_node_or_null("VaultDoor")
	var gate: Node3D = bank.get_node_or_null("VaultGate")
	var metas := door != null and gate != null and door.has_meta("shut") and door.has_meta("open_deg") and gate.has_meta("shut") and gate.has_meta("open_deg")
	_say(missing.is_empty() and metas, "W1 the nodes item 325 drives are there (%d looked for, missing %s), the vault's hinges carry shut and open_deg (%s)" % [need.size(), missing, metas])
	if brk == "shut" and door != null:
		door.transform = door.get_meta("shut")
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- W2: solids.
	var hits := 0
	var looked := 0
	for pair in [
			[Vector3(-22, 1.3, 19), Vector3(-22, 1.3, 13)], [Vector3(22, 1.3, 19), Vector3(22, 1.3, 13)],            # the plinth's front
			[Vector3(-18, HALL + 2, 19), Vector3(-18, HALL + 2, 13)], [Vector3(18, HALL + 2, 19), Vector3(18, HALL + 2, 13)],   # the hall's front glass
			[Vector3(-10, HALL + 0.6, 6), Vector3(-10, HALL + 0.6, 2)], [Vector3(-14, HALL + 2.0, 6), Vector3(-14, HALL + 2.0, 2)],   # the counter, its screen
			[Vector3(9, 1.3, -2), Vector3(9, 1.3, -6)], [Vector3(-3, 1.3, -9), Vector3(3, 1.3, -9)],                 # the vault's south and west walls
			[Vector3(22, 1.3, -12), Vector3(14, 1.3, -12)]]:                                                     # its east wall, off the doorway
		looked += 1
		hits += 1 if _hit(pair[0], pair[1]) else 0
	var roof := _down(Vector3(26, 0, 12), 40.0)
	_say(hits == looked and roof > 11.0 and roof < 12.5, "W2 the plinth, the hall's glass, the counter and screen, the vault's walls are solid: %d of %d; the podium's roof at %.2f m" % [hits, looked, roof])

	# --- W3: openings.
	var open := {
		"the revolving door": not _hit(Vector3(0, HALL + 1.2, 19.5), Vector3(0, HALL + 1.2, 12)),
		"the west side door": not _hit(Vector3(-6, HALL + 1.2, 19.5), Vector3(-6, HALL + 1.2, 12)),
		"the east side door": not _hit(Vector3(6, HALL + 1.2, 19.5), Vector3(6, HALL + 1.2, 12)),
		"the staff door": not _hit(Vector3(22, HALL + 1.2, 6), Vector3(22, HALL + 1.2, 1)),
		"the manager's door": not _hit(Vector3(-24, HALL + 1.2, 6), Vector3(-24, HALL + 1.2, 1)),
		"the shutter": not _hit(Vector3(36, 1.5, -3.6), Vector3(26, 1.5, -3.6)),
		"the vault's doorway": not _hit(Vector3(23, 1.3, -9), Vector3(14, 1.3, -9)),
	}
	var shut_closes := false
	if door != null:
		var was := door.transform
		door.transform = door.get_meta("shut")
		for i in 3:
			await get_tree().physics_frame
		shut_closes = _hit(Vector3(23, 1.3, -9), Vector3(14, 1.3, -9))
		door.transform = was
		for i in 3:
			await get_tree().physics_frame
	var closed := []
	for k in open:
		if not open[k]:
			closed.append(k)
	_say(closed.is_empty() and shut_closes, "W3 open: %s (closed: %s); the vault's door put shut closes its doorway (%s)" % [", ".join(open.keys()), closed, shut_closes])

	# --- W4: the climbs.
	_say(_climb(0.0, 24.5, 15.0, "the front steps"), "W4 the front steps climb from the street to the hall's floor (%s)" % _last)
	_say(_climb(27.2, -12.3, -5.0, "the stairs down"), "W4 the stairs climb from the dock to the hall's floor (%s)" % _last)

	# --- W5: a person.
	var p := _person(Vector3(0, HALL, 17.2))
	var reached := (await _walk(p, Vector3(0, 0, 13.0), 8.0)) and (await _walk(p, Vector3(-5, 0, 5.3), 10.0))
	var at := p.global_position - O
	_say(reached and at.y > HALL - 0.2 and at.z < 6.0, "W5 a person walks from the landing through the revolving door to the counter: at (%.2f, %.2f, %.2f)%s" % [at.x, at.y, at.z, "" if reached else " (blocked)"])
	p.queue_free()
	var q := _person(Vector3(27.2, 0, -13.0))
	reached = (await _walk(q, Vector3(24.5, 0, -13.0), 6.0)) and (await _walk(q, Vector3(22.5, 0, -9.0), 6.0)) and (await _walk(q, Vector3(15.5, 0, -9.0), 8.0)) and (await _walk(q, Vector3(8.0, 0, -11.0), 8.0))
	at = q.global_position - O
	_say(reached and at.x < 10.0, "W5 a person walks from the stairs' foot across the dock, through the vault's door and gate, to the trolleys: at (%.2f, %.2f)%s" % [at.x, at.z, "" if reached else " (blocked)"])
	q.queue_free()

	print("BANKWALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


var _last := ""


## Heights of what is underfoot every 0.1 m along z at x, from z0 to z1: true if no rise is over
## 0.25 m, the climb runs from under 0.3 m to the hall's floor, and 2 m over each is clear.
func _climb(x: float, z0: float, z1: float, what: String) -> bool:
	var prev := -1.0
	var worst := 0.0
	var low := 99.0
	var high := -1.0
	var tight := 0
	var n := int(absf(z1 - z0) / 0.1)
	for i in n + 1:
		var z := z0 + (z1 - z0) * float(i) / float(n)
		var h := _down(Vector3(x, 0, z), HALL + 0.6)
		if h < 0.0:
			h = 0.0
		if prev >= 0.0:
			worst = maxf(worst, absf(h - prev))
		prev = h
		low = minf(low, h)
		high = maxf(high, h)
		if _hit(Vector3(x, h + 0.1, z), Vector3(x, h + 2.0, z)):
			tight += 1
	_last = "%s: from %.2f to %.2f m, the highest step %.2f m, %d places under 2 m of headroom" % [what, low, high, worst, tight]
	return worst <= 0.25 and low < 0.3 and absf(high - HALL) < 0.1 and tight == 0


func _hit(a: Vector3, b: Vector3) -> bool:
	return not space.intersect_ray(PhysicsRayQueryParameters3D.create(O + a, O + b)).is_empty()


func _down(at: Vector3, top: float) -> float:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + Vector3(at.x, top, at.z), O + Vector3(at.x, -0.4, at.z)))
	return hit["position"].y - O.y if not hit.is_empty() else -1.0


func _person(at: Vector3) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	var fat := brk == "fat"
	capsule.radius = 1.3 if fat else 0.35
	capsule.height = 3.0 if fat else 1.8
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = O + at + Vector3(0, capsule.height / 2 + 0.05, 0)
	return body


## Walks the body towards a point (its height ignored) at 3 m/s; true if it gets within 0.3 m.
func _walk(body: CharacterBody3D, to: Vector3, seconds: float) -> bool:
	var left := seconds
	var goal := O + to
	while left > 0.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		left -= dt
		var flat := Vector3(goal.x - body.global_position.x, 0, goal.z - body.global_position.z)
		if flat.length() < 0.3:
			return true
		var v := flat.normalized() * 3.0
		body.velocity = Vector3(v.x, body.velocity.y - 9.8 * dt if not body.is_on_floor() else 0.0, v.z)
		body.move_and_slide()
	return false


func _ground(centre: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	holder.add_child(body)
	body.position = centre


func _say(ok: bool, what: String) -> void:
	failed += 0 if ok else 1
	print("BANKWALK %s %s" % ["PASS" if ok else "FAIL", what])
