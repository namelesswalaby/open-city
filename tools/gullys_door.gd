extends Node
## Check: Gully's front door is solid and drawn shut while nobody is at it, and swings out for whoever walks up, both
## ways (walaby, 2026-12-21: "the front door has no collision"; mods/base/scripts/gullys_door.gd). In the real game,
## on the region map, at Elm Street Center (square [-64, 78]):
##   G1 with nobody within reach, nine rays across the doorway each hit the door's own body (by identity, not by
##      name), and the drawn door is shut: glass at x -0.5 and 0.5, the seam empty at 0, the frame at -0.87 and 0.87;
##   G2 a person walks from the street through the door to the counter and back out (item 555's walk), unblocked;
##      as they cross, both glass columns are clear, no drawn leaf touches them and the frame has not moved; the door
##      stays open for a second person who comes as the first goes, and is shut again, felt and drawn, behind them;
##   G3 the player walks in and out again by the walk key, the door swinging and clearing them the same way;
##   G6 the player stands still 2 m and 3 m outside, the door shut, then walks or runs straight at it: cleared the same way;
##   G4 the square unloaded leaves no door behind; loaded again it has one, shut as in G1;
##   G5 the unchanged kit cafe of oxgate_strip_1e (square [-64, 76]) has no such body: its doorway is open.
##     godot --headless --path . tools/gullys_door.tscn -- --solo --map=base:region
## --gullys-door-only=walk stops after G6, =short does G1 and G6, =reload does G1, G5 and G4 (each about a minute, side by side).
## Ends with GULLYS_DOOR: PASS or FAIL. Faults that must each fail it: --break (the door's body taken away),
## --gullys-door-decoy (another body stands in front of it), --gullys-door-stuck (one leaf never moves),
## --gullys-door-slow (it takes its usual time whoever is coming), --gullys-door-stranger (the walker is in no list, so the door never opens for it), --gullys-door-shuts (the door
## shuts on the second person).

const GULLYS := Vector2i(-64, 78)
const PLAIN := Vector2i(-64, 76)
const DOOR_Z := 8.86           # the leaves, in the cafe's own metres (art/oxgate_gullys_doors.py)
const HEIGHTS := [0.6, 1.2, 1.9]

var main: Node
var failed := 0
var me: Node3D
var still := PackedVector3Array()       # the drawn triangles round the doorway that never move, in the cafe's metres


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("GULLYS_DOOR %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _cafe(k: Vector2i, name: String) -> Node3D:
	var root = main.city.cells.get(k, {}).get("root")
	if root == null:
		return null
	return (root as Node).find_child(name, true, false) as Node3D


func _go(k: Vector2i, name: String) -> Node3D:
	var p := Vector3(k.x * 100.0, 0.0, k.y * 100.0)
	p.y = main.city.stand_on(p) + 2.0
	me.teleport(p)
	var t := 0.0
	var c: Node3D = null
	while t < 90.0:
		c = _cafe(k, name)
		if c != null and main.city.is_loaded(k):
			break
		await _wait(0.5)
		t += 0.5
	await _wait(1.0)
	return c


## The node that keeps the door (mods/base/scripts/gullys_door.gd), or null.
func _keeper() -> Node:
	var held := get_tree().root.find_child("GullysDoor", true, false)
	return held.get_parent() if held != null else null


## Rays across a doorway (from 0.7 m outside to 0.7 m inside), the player left out: [hit `body` itself, hit anything, looked].
func _across(c: Node3D, body: Object) -> Array:
	var space := c.get_world_3d().direct_space_state
	var own := 0
	var any := 0
	var looked := 0
	for x in [-0.5, 0.0, 0.5]:
		for y in HEIGHTS:
			var q := PhysicsRayQueryParameters3D.create(c.global_transform * Vector3(x, y, DOOR_Z + 0.7), c.global_transform * Vector3(x, y, DOOR_Z - 0.7))
			q.exclude = [(me as CollisionObject3D).get_rid()]
			var hit := space.intersect_ray(q)
			looked += 1
			if not hit.is_empty():
				any += 1
				if body != null and hit["collider"] == body:
					own += 1
	return [own, any, looked]


func _own(c: Node3D) -> Array:
	var k := _keeper()
	var body: Object = k.door.get("body") if k != null and not k.door.is_empty() and is_instance_valid(k.door["body"]) else null
	return _across(c, body)


## The triangles of everything drawn under `n`, in the cafe's metres; `near`: only those round the doorway.
func _triangles(c: Node3D, n: Node, near: bool) -> PackedVector3Array:
	var out := PackedVector3Array()
	var to := c.global_transform.affine_inverse()
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if not mi.is_visible_in_tree() or mi.mesh == null:
			continue
		var x := to * mi.global_transform
		var f := mi.mesh.get_faces()
		for i in range(0, f.size(), 3):
			var tri := [x * f[i], x * f[i + 1], x * f[i + 2]]
			if near:
				var box := AABB(tri[0], Vector3.ZERO).expand(tri[1]).expand(tri[2])
				if not box.grow(0.001).intersects(AABB(Vector3(-1.0, 0.0, DOOR_Z - 0.4), Vector3(2.0, 2.4, 0.8))):
					continue
			out.append_array(tri)
	return out


## What is drawn across the doorway, 0.3 m either side of the leaves: how many of the three heights are covered at each
## x, as "glass west, seam, glass east, frame west, frame east".
func _drawn(c: Node3D) -> Array:
	var k := _keeper()
	var all := still.duplicate()
	if k != null:
		for leaf in k.leaves:
			if is_instance_valid(leaf):
				all.append_array(_triangles(c, leaf.get_parent(), false))
				break
	var out := []
	for x in [-0.5, 0.0, 0.5, -0.87, 0.87]:
		var n := 0
		for y in HEIGHTS:
			for i in range(0, all.size(), 3):
				if Geometry3D.segment_intersects_triangle(Vector3(x, y, DOOR_Z + 0.3), Vector3(x, y, DOOR_Z - 0.3), all[i], all[i + 1], all[i + 2]) != null:
					n += 1
					break
		out.append(n)
	return out


## Shut as it should be: every ray on the door's own body, and drawn shut.
func _shut(c: Node3D, what: String) -> void:
	var r: Array = _own(c)
	var d: Array = _drawn(c)
	_say(r[0] == r[2] and r[2] == 9, "%s: %d of %d rays hit the door's own body (%d hit anything)" % [what, r[0], r[2], r[1]])
	_say(d == [3, 0, 3, 3, 3], "%s, drawn: glass west %d/3, seam %d/3, glass east %d/3, frame %d/3 and %d/3 (3, 0, 3, 3, 3 wanted)" % ([what] + d))


## How far the drawn leaves are from a body's own column, in the cafe's metres, across the ground.
func _clear_of(c: Node3D, body: Node3D) -> float:
	var k := _keeper()
	if k == null or k.leaves.is_empty():
		return INF
	var at := c.global_transform.affine_inverse() * body.global_position
	var f := _triangles(c, k.leaves[0].get_parent(), false)
	var best := INF
	for i in range(0, f.size(), 3):
		for j in 3:
			var a := Vector2(f[i + j].x, f[i + j].z)
			var b := Vector2(f[i + (j + 1) % 3].x, f[i + (j + 1) % 3].z)
			best = minf(best, Geometry2D.get_closest_point_to_segment(Vector2(at.x, at.z), a, b).distance_to(Vector2(at.x, at.z)))
	return best


## Watches a crossing: called each physics frame while `body` walks. Keeps the least room to a leaf within a metre of the
## doorway, and what is drawn at the moment it crosses.
func _watch(c: Node3D, body: Node3D, seen: Dictionary) -> void:
	var z := (c.global_transform.affine_inverse() * body.global_position).z
	if absf(z - DOOR_Z) < 3.0:
		seen["speed"] = maxf(seen.get("speed", 0.0), Vector2(body.velocity.x, body.velocity.z).length())
	if absf(z - DOOR_Z) < 1.0:
		seen["room"] = minf(seen.get("room", INF), _clear_of(c, body))
	if absf(z - DOOR_Z) < 0.12 and not seen.has("drawn"):
		seen["drawn"] = _drawn(c)


func _crossed(seen: Dictionary, what: String, radius: float) -> void:
	_say(seen.get("drawn", []) == [0, 0, 0, 3, 3], "%s, in the doorway: drawn %s (both glass columns and the seam clear, the frame still there: [0, 0, 0, 3, 3])" % [what, seen.get("drawn", "never there")])
	_say(seen.get("room", 0.0) > radius and seen.has("room") and seen["room"] < INF, "%s: the nearest leaf came to %.2f m of their middle (they are %.2f m round)" % [what, seen.get("room", -1.0), radius])


## Waits until the door is shut, at most `most` seconds; how long it took.
func _until_shut(most: float) -> float:
	var t := 0.0
	while t < most:
		var k := _keeper()
		if k == null or k.door.is_empty() or (k.open <= 0.0 and bool(k.door["shut"])):
			break
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	await get_tree().physics_frame
	await get_tree().physics_frame
	return t


func _nobody_near(c: Node3D) -> bool:
	var at := c.global_transform * Vector3(0, 0, DOOR_Z)
	for n in get_tree().get_nodes_in_group("npcs"):
		if n is Node3D and Vector2((n as Node3D).global_position.x - at.x, (n as Node3D).global_position.z - at.z).length() < 4.0:
			return false
	return true


func _person(c: Node3D, local: Vector3, known: bool) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	body.name = "DoorWalker"
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 1.8
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	body.set_script(_walker_script())
	if known:
		body.add_to_group("npcs")
	main.add_child(body)
	var w := c.global_transform * local
	w.y = main.city.stand_on(w) + 0.95
	body.global_position = w
	return body


## The fields the city's other readers of "npcs" look at (mods/base/scripts/talk.gd, core/blood.gd), so the
## stand-in walker reads as a well person to them.
func _walker_script() -> GDScript:
	var s := GDScript.new()
	s.source_code = "extends CharacterBody3D\nvar dead := false\nvar limp := false\nvar bleed := 0.0\nvar cut := 0.0\nvar cut_left := 0.0\nvar figure = null\nvar robot := {}\n"
	s.reload()
	return s


func _walk(c: Node3D, body: CharacterBody3D, to: Vector3, seconds: float, seen := {}) -> bool:
	var left := seconds
	var goal := c.global_transform * to
	while left > 0.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		left -= dt
		var flat := Vector3(goal.x - body.global_position.x, 0, goal.z - body.global_position.z)
		if flat.length() < 0.3:
			return true
		var v := flat.normalized() * 1.4
		body.velocity = Vector3(v.x, body.velocity.y - 9.8 * dt if not body.is_on_floor() else 0.0, v.z)
		body.move_and_slide()
		_watch(c, body, seen)
	return false


## The player walks to a place in the cafe's metres by the walk key, turned towards it.
func _player_to(c: Node3D, to: Vector3, seconds: float, seen: Dictionary) -> bool:
	var goal := c.global_transform * to
	var left := seconds
	var there := false
	Input.action_press("move_fwd")
	while left > 0.0:
		var d := goal - me.global_position
		if Vector2(d.x, d.z).length() < 0.4:
			there = true
			break
		me.rotation.y = atan2(-d.x, -d.z)
		await get_tree().physics_frame
		left -= get_physics_process_delta_time()
		_watch(c, me, seen)
	Input.action_release("move_fwd")
	return there


func _stand_player(c: Node3D, local: Vector3) -> void:
	var at := c.global_transform * local
	at.y = main.city.stand_on(at) + 1.0
	me.teleport(at)


func run() -> void:
	main = get_parent()
	get_tree().create_timer(240.0).timeout.connect(func():
		print("GULLYS_DOOR: FAIL (timed out)")
		get_tree().quit(1))
	var args := OS.get_cmdline_user_args()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	var c := await _go(GULLYS, "OutFastFoodGullys")
	if c == null:
		_say(false, "Gully's square %s did not load" % GULLYS)
		_done()
		return
	var away := Vector3(-6.0, 0, 34.0)      # 25 m out on the lot, well out of reach
	_stand_player(c, away)
	var t := 0.0
	while not _nobody_near(c) and t < 20.0:
		await _wait(0.5)
		t += 0.5
	still = _triangles(c, c, true)
	var keeper := _keeper()
	if keeper == null:
		_say(false, "Gully's has no door")
		_done()
		return
	if "--break" in args:
		(keeper.door["body"] as Node).free()
		print("GULLYS_DOOR --break: the door's body taken away")
	if "--gullys-door-decoy" in args:
		var decoy := StaticBody3D.new()
		decoy.name = "FrontDoor"
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = Vector3(1.8, 2.3, 0.1)
		decoy.add_child(shape)
		main.add_child(decoy)
		decoy.global_transform = c.global_transform * Transform3D(Basis(), Vector3(0, 1.23, DOOR_Z + 0.2))
	if "--gullys-door-stuck" in args:
		var spare := Node3D.new()
		keeper.leaves[1].get_parent().add_child(spare)
		keeper.leaves[1] = spare
	if "--gullys-door-slow" in args:
		keeper.set("hurries", false)
	await _until_shut(5.0)

	# --- G1: shut while nobody is near.
	_shut(c, "G1 nobody within reach (player %.1f m off, people near: %s)" % [me.global_position.distance_to(c.global_transform * Vector3(0, 0, DOOR_Z)), "no" if _nobody_near(c) else "yes"])

	if "--gullys-door-only=short" in args:
		await _shorts(c, away)
		_done()
		return
	if not "--gullys-door-only=reload" in args:
		await _walks(c, args, away)
	if not "--gullys-door-only=walk" in args:
		await _reload(away)
	_done()


func _walks(c: Node3D, args: PackedStringArray, away: Vector3) -> void:
	# --- G2: a person walks in from the street to the counter and back out (item 555's walk).
	var walker := _person(c, Vector3(0.0, 0, 14.0), not "--gullys-door-stranger" in args)
	await _wait(0.3)
	var seen_in := {}
	var ok := true
	for p in [Vector3(0.0, 0, 10.6), Vector3(0.0, 0, 7.2), Vector3(0.6, 0, 1.0)]:
		ok = (await _walk(c, walker, p, 6.0, seen_in)) and ok
	var at := c.global_transform.affine_inverse() * walker.global_position
	_say(ok and at.z < 2.0 and absf(at.x) < 5.8, "G2 in: a person walks from the street through the door to the counter: at (%.2f, %.2f) in Gully's%s" % [at.x, at.z, "" if ok else " (blocked)"])
	_crossed(seen_in, "G2 in", 0.35)
	# The second person waits outside, and comes as the first leaves.
	var second := _person(c, Vector3(-3.5, 0, 12.0), true)
	var seen_out := {}
	ok = true
	for p in [Vector3(0.0, 0, 7.2), Vector3(0.0, 0, 10.6)]:
		ok = (await _walk(c, walker, p, 6.0, seen_out)) and ok
	_crossed(seen_out, "G2 out", 0.35)
	second.global_position = c.global_transform * Vector3(0.0, 0, 8.0) + Vector3(0, 0.95 + 0.1, 0)
	if "--gullys-door-shuts" in args:
		second.remove_from_group("npcs")
	ok = (await _walk(c, walker, Vector3(0.0, 0, 14.0), 6.0)) and ok
	at = c.global_transform.affine_inverse() * walker.global_position
	_say(ok and at.z > 13.0, "G2 out: and back out to the street: at (%.2f, %.2f)%s" % [at.x, at.z, "" if ok else " (blocked)"])
	walker.queue_free()
	await _wait(2.2)          # longer than the closer takes
	var r: Array = _own(c)
	_say(_drawn(c) == [0, 0, 0, 3, 3] and r[0] == 0, "G2 a second person stands 0.9 m inside after the first has gone: the door is still open (drawn %s, %d of 9 rays on its body)" % [_drawn(c), r[0]])
	second.queue_free()
	var took := await _until_shut(5.0)
	_shut(c, "G2 shut again %.1f s after they have gone" % took)

	# --- G3: the player, by the walk key.
	_stand_player(c, Vector3(0.0, 0, 13.0))
	await _wait(0.6)
	seen_in = {}
	ok = await _player_to(c, Vector3(0.0, 0, 5.5), 8.0, seen_in)
	_say(ok, "G3 the player walks in from the street by the walk key: at z %.2f, up to %.1f m/s" % [(c.global_transform.affine_inverse() * me.global_position).z, seen_in.get("speed", 0.0)])
	_crossed(seen_in, "G3 in", 0.35)
	await _until_shut(5.0)
	_shut(c, "G3 shut behind the player, inside")
	seen_out = {}
	ok = await _player_to(c, Vector3(0.0, 0, 13.0), 8.0, seen_out)
	_say(ok, "G3 and out again: at z %.2f" % (c.global_transform.affine_inverse() * me.global_position).z)
	_crossed(seen_out, "G3 out", 0.35)
	_stand_player(c, away)
	await _wait(0.3)
	_stand_player(c, Vector3(0.0, 0, 13.5))
	await _wait(0.6)
	seen_in = {}
	Input.action_press("sprint")
	ok = await _player_to(c, Vector3(0.0, 0, 5.5), 8.0, seen_in)
	Input.action_release("sprint")
	_say(ok, "G3 the player runs in: at z %.2f, up to %.1f m/s" % [(c.global_transform.affine_inverse() * me.global_position).z, seen_in.get("speed", 0.0)])
	_crossed(seen_in, "G3 running in", 0.35)
	await _shorts(c, away)


## The player standing still just outside the shut door, then straight at it (Codex, New Crucible row 256): the door has
## only their first strides to open in.
func _shorts(c: Node3D, away: Vector3) -> void:
	for case in [["walks from 2 m", 2.0, false], ["runs from 3 m", 3.0, true], ["runs from 2 m", 2.0, true]]:
		_stand_player(c, away)
		await _until_shut(5.0)
		_stand_player(c, Vector3(0.0, 0, DOOR_Z + float(case[1])))
		await _wait(1.8)
		var what := "G6 the player %s, from standing" % case[0]
		_shut(c, what + ", before")
		var seen := {}
		if case[2]:
			Input.action_press("sprint")
		var ok := await _player_to(c, Vector3(0.0, 0, 5.5), 8.0, seen)
		Input.action_release("sprint")
		_say(ok, "%s: at z %.2f, up to %.1f m/s" % [what, (c.global_transform.affine_inverse() * me.global_position).z, seen.get("speed", 0.0)])
		_crossed(seen, what, 0.35)


func _reload(away: Vector3) -> void:
	# --- G5, then G4: over to the unchanged cafe, far enough off that Gully's square goes.
	var plain := await _go(PLAIN, "OutFastFood")
	if plain == null:
		_say(false, "G5 the plain cafe's square %s did not load" % PLAIN)
	else:
		_stand_player(plain, away)
		await _wait(1.0)
		var r: Array = _across(plain, null)
		_say(r[1] == 0, "G5 the unchanged cafe of oxgate_strip_1e: %d of %d rays across its doorway hit a body" % [r[1], r[2]])
	me.teleport(Vector3(0, main.city.stand_on(Vector3.ZERO) + 2.0, 0))
	var t := 0.0
	while _cafe(GULLYS, "OutFastFoodGullys") != null and t < 30.0:
		await _wait(0.25)
		t += 0.25
	await _wait(0.3)
	var left := get_tree().root.find_children("GullysDoor*", "Node3D", true, false).size()
	_say(_cafe(GULLYS, "OutFastFoodGullys") == null and left == 0, "G4 the square is gone after %.1f s, and %d doors are left" % [t, left])
	var c := await _go(GULLYS, "OutFastFoodGullys")
	if c == null:
		_say(false, "G4 Gully's did not load again")
	else:
		_stand_player(c, away)
		t = 0.0
		while not _nobody_near(c) and t < 20.0:
			await _wait(0.5)
			t += 0.5
		await _until_shut(5.0)
		still = _triangles(c, c, true)
		var doors := get_tree().root.find_children("GullysDoor*", "Node3D", true, false).size()
		_say(doors == 1, "G4 loaded again: %d door" % doors)
		_shut(c, "G4 loaded again")


func _done() -> void:
	print("GULLYS_DOOR: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)
