extends Node
## Check: Gully's front door is solid while nobody is at it, and opens both ways for whoever walks up
## (walaby, 2026-12-21: "the front door has no collision"; mods/base/scripts/gullys_door.gd). In the
## real game, on the region map, at Elm Street Center (square [-64, 78]):
##   G1 with nobody within reach, rays across the doorway (three heights, three places across) hit a body;
##   G2 a person walks from the street through the door to the counter and back out to the street
##      (item 555's walk), unblocked, and the door is shut again behind them;
##   G3 the unchanged kit cafe of oxgate_strip_1e (square [-64, 76]) has no such body: its doorway is open.
##     godot --path . tools/gullys_door.tscn -- --solo --map=base:region
## Ends with GULLYS_DOOR: PASS or FAIL. To see it fail: --break takes the door's box away before G1, as
## the code stood before (G1 fails: the drawn leaves stop nothing); --gullys-door-stranger makes the
## walker someone in no list (no player, no person), so the door never opens for it (G2 fails).

const GULLYS := Vector2i(-64, 78)
const PLAIN := Vector2i(-64, 76)
const DOOR_Z := 8.86           # the leaves, in the cafe's own metres (art/oxgate_gullys.py, front_door)

var main: Node
var failed := 0
var me: Node3D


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


## Rays across a doorway (from 0.7 m outside to 0.7 m inside), the player left out: how many hit a body.
func _across(c: Node3D) -> Array:
	var space := c.get_world_3d().direct_space_state
	var hits := 0
	var looked := 0
	var what := ""
	for x in [-0.5, 0.0, 0.5]:
		for y in [0.6, 1.2, 1.9]:
			var q := PhysicsRayQueryParameters3D.create(c.global_transform * Vector3(x, y, DOOR_Z + 0.7), c.global_transform * Vector3(x, y, DOOR_Z - 0.7))
			q.exclude = [(me as CollisionObject3D).get_rid()]
			var hit := space.intersect_ray(q)
			looked += 1
			if not hit.is_empty():
				hits += 1
				what = str(hit["collider"].name)
	return [hits, looked, what]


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


func _walk(c: Node3D, body: CharacterBody3D, to: Vector3, seconds: float) -> bool:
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
	return false


func run() -> void:
	main = get_parent()
	get_tree().create_timer(240.0).timeout.connect(func():
		print("GULLYS_DOOR: FAIL (timed out)")
		get_tree().quit(1))
	var args := OS.get_cmdline_user_args()
	var stranger := "--gullys-door-stranger" in args
	var broken := "--break" in args
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	var c := await _go(GULLYS, "OutFastFoodGullys")
	if c == null:
		_say(false, "Gully's square %s did not load" % GULLYS)
		print("GULLYS_DOOR: FAIL (%d)" % failed)
		get_tree().quit(1)
		return
	# The player stands 25 m out on the lot, well out of reach.
	var away := c.global_transform * Vector3(-6.0, 0, 34.0)
	away.y = main.city.stand_on(away) + 1.0
	me.teleport(away)
	var t := 0.0
	while not _nobody_near(c) and t < 20.0:
		await _wait(0.5)
		t += 0.5
	if broken:
		var box := get_tree().root.find_child("GullysDoor", true, false)
		print("GULLYS_DOOR --break: the door's box %s" % ("taken away" if box != null else "not found"))
		if box != null:
			box.free()
	await _wait(0.6)

	# --- G1: shut while nobody is near.
	var r: Array = _across(c)
	_say(r[0] == r[1], "G1 nobody within reach (player %.1f m off, people near: %s): %d of %d rays across Gully's doorway hit a body (%s)" % [me.global_position.distance_to(c.global_transform * Vector3(0, 0, DOOR_Z)), "no" if _nobody_near(c) else "yes", r[0], r[1], r[2]])

	# --- G2: a person walks in from the street to the counter and back out (item 555's walk).
	var walker := _person(c, Vector3(0.0, 0, 14.0), not stranger)
	await _wait(0.3)
	var legs := [Vector3(0.0, 0, 10.6), Vector3(0.0, 0, 7.2), Vector3(0.6, 0, 1.0)]
	var back := [Vector3(0.0, 0, 7.2), Vector3(0.0, 0, 10.6), Vector3(0.0, 0, 14.0)]
	var reached_in := true
	for p in legs:
		reached_in = (await _walk(c, walker, p, 8.0)) and reached_in
	var at_counter := c.global_transform.affine_inverse() * walker.global_position
	var reached_out := true
	for p in back:
		reached_out = (await _walk(c, walker, p, 8.0)) and reached_out
	var out_at := c.global_transform.affine_inverse() * walker.global_position
	_say(reached_in and at_counter.z < 2.0 and absf(at_counter.x) < 5.8,
		"G2 in: a person walks from the street through the door to the counter: at (%.2f, %.2f) in Gully's%s" % [at_counter.x, at_counter.z, "" if reached_in else " (blocked)"])
	_say(reached_out and out_at.z > 13.0,
		"G2 out: and back out to the street: at (%.2f, %.2f)%s" % [out_at.x, out_at.z, "" if reached_out else " (blocked)"])
	walker.queue_free()
	await _wait(0.6)
	if not broken:
		r = _across(c)
		_say(r[0] == r[1], "G2 the door is shut again once they have gone: %d of %d rays hit" % [r[0], r[1]])

	# --- G3: the unchanged cafe has no such body.
	var plain := await _go(PLAIN, "OutFastFood")
	if plain == null:
		_say(false, "G3 the plain cafe's square %s did not load" % PLAIN)
	else:
		var away2 := plain.global_transform * Vector3(-6.0, 0, 34.0)
		away2.y = main.city.stand_on(away2) + 1.0
		me.teleport(away2)
		await _wait(1.0)
		r = _across(plain)
		_say(r[0] == 0, "G3 the unchanged cafe of oxgate_strip_1e: %d of %d rays across its doorway hit a body (%s)" % [r[0], r[1], r[2]])
	print("GULLYS_DOOR: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)
