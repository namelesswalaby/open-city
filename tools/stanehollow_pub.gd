extends Node
## Development tool: Stanehollow's pub block, the Plug and Feather (mods/base/blocks/stanehollow_pub.tscn,
## written by tools/make_stanehollow_pub.py from art/stanehollow_pub.py's models and the
## dry-stone wall's sets; DEVLOG Windows 84, Part 3, the PC's item 52).
##     -- --host --stanehollowpub --port=24611
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks that:
##   P1 the scene is read: called The Plug and Feather; the pub (a walk-in building) and three
##      cottages as buildings, and none of the 5 m wall pieces counted as one; no pavement ring;
##      one lamp (at the cross); its things there as data, each installed; and the base map's
##      square [71, 54] holds it (mods/base/maps/region.json "cells");
##   P2 solids: the pub's front (all but its open door), back (the back door shut) and gables;
##      the bar counter; its roof; each cottage's front, its door shut; every piece of the
##      yard's and gardens' dry-stone walls, and the gateway in the east wall open;
##      a car driven in from Chapel Street goes through the gateway and stops at the yard's far
##      wall, not before;
##   P3 a person (a capsule 0.35 m round, 1.8 m tall, walked by move_and_slide) walks in from
##      Quarry Road through the pub's door to the bar; walks in from Chapel Street through the
##      gateway into the yard; and cannot walk into a cottage through its shut door.
## Ends with PUB: PASS or FAIL. To see it fail: --pub-fat walks a person too wide for the door
## (P3), --pub-nowalls leaves the dry-stone walls out (P1, P2).
## --pub-shots (with a window) saves pictures to .test/stanehollow_pub/.

const BlockScene := preload("res://core/block_scene.gd")
const WallWalk := preload("res://tools/wall_walk.gd")
const SCENE := "res://mods/base/blocks/stanehollow_pub.tscn"
const MAP := "res://mods/base/maps/region.json"
const O := Vector3(0, 600, 0)
# From tools/make_stanehollow_pub.py and art/stanehollow_pub.py.
const PUB := Vector3(22.5, 0, 34.0)
const PUB_W := 15.0
const PUB_D := 8.0
const DOOR_X := -2.5             # the pub's front door, in its own x
const BACK_DOOR_X := 4.5
const BAR := Vector3(3.0, 0, -6.6)   # the bar counter's middle, in the pub's own metres (0.7 deep)
const COTTAGES := [Vector3(-15, 0, 36), Vector3(-9, 0, 36), Vector3(-3, 0, 36)]
const COT_DOOR_X := -1.4
const GATE_Z := 18.5
const YARD := [10.0, 35.0, 1.0, 26.0]

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--pub-fat" in args
	var no_walls := "--pub-nowalls" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "PubTest"
	main.add_child(holder)
	holder.global_position = O

	# --- P1: the scene, read the city's way.
	var block: Dictionary = BlockScene.read(SCENE)
	_say(not block.is_empty() and str(block.get("name", "")) == "The Plug and Feather", "P1 the block scene %s is read, its name %s" % [SCENE, block.get("name", "?")])
	var builds := {}
	for b in block.get("buildings", []):
		builds[str(b.get("id", ""))] = b
	_say(builds.has("Pub") and builds.has("Cottage1") and builds.has("Cottage2") and builds.has("Cottage3") and builds.size() == 4,
		"P1 the buildings (level ground and a far box each) are the pub and three cottages: %s" % ", ".join(builds.keys()))
	_say(builds.has("Pub") and bool(builds["Pub"].get("walk_in", false)), "P1 the pub is a walk-in building")
	_say(block.get("pavement_ring", true) == false, "P1 no pavement ring (stone flags: Windows 86)")
	_say(block.get("lamps", []).size() == 2, "P1 two lamps, one at the cross and one along its street (item 217): %d" % block.get("lamps", []).size())
	var things := {}
	for e in block.get("entities", []):
		things[str(e.get("id", ""))] = int(things.get(str(e.get("id", "")), 0)) + 1
		if not ResourceLoader.exists("res://mods/base/props/%s.json" % str(e["id"]).get_slice(":", 1)):
			_say(false, "P1 the thing %s is installed" % e["id"])
	_say(things.has("base:table") and things.has("base:barrel") and things.has("base:bench") and int(things.get("base:chair", 0)) >= 4,
		"P1 as data: things %s" % things)
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var on_square := false
	for c in map.get("cells", []):
		var sq: Array = c.get("at", [])
		if sq.size() == 2 and int(sq[0]) == 71 and int(sq[1]) == 54:
			on_square = str(c.get("block", "")) == "base:stanehollow_pub"
	_say(on_square, "P1 the base map's square [71, 54] holds base:stanehollow_pub")

	var wall_pieces: Array = []      # [position, along (unit), set name]
	for pair in BlockScene.pieces(block):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		var walled := str(entry["path"]).begins_with("Walls/")
		if walled and no_walls:
			node.free()
			continue
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
		if walled:
			var id := str(entry["id"])
			wall_pieces.append([node.position, (entry["basis"] as Basis).x.normalized(), "dry_wall_gateposts" if id == "YardGate" else ("dry_wall_stile" if id == "YardStile" else "dry_wall")])
	_say(no_walls or wall_pieces.size() >= 25, "P1 the dry-stone wall pieces: %d (each a set, pad false)" % wall_pieces.size())
	_ground(Vector3(0, -0.5, 0), Vector3(110, 1, 110))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- P2: solids.
	var hits := 0
	var looked := 0
	var pw := PUB_W / 2
	for x in [-7.2, -5.0, -1.0, 1.0, 2.5, 4.6, 6.8]:                 # the front, away from the door
		looked += 1
		hits += 1 if _hit(PUB + Vector3(x, 1.3, 2.0), PUB + Vector3(x, 1.3, -1.0)) else 0
		looked += 1
		hits += 1 if _hit(PUB + Vector3(x, 4.6, 2.0), PUB + Vector3(x, 4.6, -1.0)) else 0
	for x in [-6.0, -3.0, 0.0, BACK_DOOR_X, 6.5]:                   # the back, the back door among them
		looked += 1
		hits += 1 if _hit(PUB + Vector3(x, 1.3, -PUB_D - 2.0), PUB + Vector3(x, 1.3, -PUB_D + 1.0)) else 0
	for side in [-1.0, 1.0]:                                        # the gables
		for z in [-1.5, -4.0, -6.5]:
			looked += 1
			hits += 1 if _hit(PUB + Vector3(side * (pw + 2.0), 1.3, z), PUB + Vector3(side * (pw - 1.0), 1.3, z)) else 0
	_say(hits == looked, "P2 the pub's front, back and gables are solid (glass, the back door): %d of %d places" % [hits, looked])
	_say(not _hit(PUB + Vector3(DOOR_X, 1.3, 3.0), PUB + Vector3(DOOR_X, 1.3, -2.0)), "P2 the pub's front door is open")
	var bar_face := _hit_at(PUB + Vector3(BAR.x, 0.6, -3.0), PUB + Vector3(BAR.x, 0.6, BAR.z - 1.0))
	_say(absf(bar_face.z - (PUB.z + BAR.z + 0.35)) < 0.1, "P2 the bar counter is solid: its face at z %.2f (%.2f wanted)" % [bar_face.z, PUB.z + BAR.z + 0.35])
	var ceiling := _up(PUB + Vector3(-3.0, 0.5, -4.0), 10.0)
	var roof := _down(PUB + Vector3(0, 0, -PUB_D / 2), 30.0)
	_say(absf(ceiling - 3.2) < 0.1 and roof > 8.0, "P2 the bar room's ceiling is solid at %.2f m (3.2 wanted), the roof's ridge at %.2f m" % [ceiling, roof])
	hits = 0
	looked = 0
	for c: Vector3 in COTTAGES:
		for x in [COT_DOOR_X, 0.0, 1.3, 2.5]:
			looked += 1
			hits += 1 if _hit(c + Vector3(x, 1.3, 2.0), c + Vector3(x, 1.3, -1.0)) else 0
	_say(hits == looked, "P2 the cottages' fronts are solid, their doors shut: %d of %d places" % [hits, looked])
	hits = 0
	looked = 0
	var gate_open := false
	for w in wall_pieces:
		var at: Vector3 = w[0]
		var along: Vector3 = w[1]
		var across := along.cross(Vector3.UP).normalized()
		for f in ([-2.2, 2.2] if w[2] == "dry_wall_gateposts" else [-1.5, 0.0, 1.5]):
			looked += 1
			hits += 1 if _hit(at + along * f + across * 1.5 + Vector3(0, 0.8, 0), at + along * f - across * 1.5 + Vector3(0, 0.8, 0)) else 0
		if w[2] == "dry_wall_gateposts":
			gate_open = not _hit(at + across * 1.5 + Vector3(0, 0.8, 0), at - across * 1.5 + Vector3(0, 0.8, 0))
	_say(looked >= 75 and hits == looked, "P2 every piece of the dry-stone walls is solid: %d of %d places" % [hits, looked])
	_say(gate_open, "P2 the gateway in the yard's east wall is open")
	var stop := _drive(Vector3(46, 0, GATE_Z), Vector3(-1, 0, 0), 40.0, Vector3(4.6, 1.5, 2.0))
	_say(stop > YARD[0] + 2.3 and stop < YARD[0] + 3.2, "P2 a car driven in from Chapel Street goes through the gateway and stops at the yard's west wall: its middle at x %.2f (the wall at %.1f)" % [stop, YARD[0]])

	# --- P3: a person.
	var person := _person(PUB + Vector3(DOOR_X, 0, 5.0))
	var route := [PUB + Vector3(DOOR_X, 0, 1.0), PUB + Vector3(DOOR_X, 0, -1.5), PUB + Vector3(BAR.x, 0, BAR.z + 1.2)]
	var reached := true
	var through := false
	for p in route:
		reached = (await _walk(person, p, 8.0)) and reached
		var local := person.global_position - O - PUB
		if local.z < -0.6 and absf(local.x - DOOR_X) < 1.0:
			through = true
	var at := person.global_position - O - PUB
	_say(reached and through and absf(at.y - 0.9) < 0.15, "P3 a person walks in from Quarry Road through the pub's door to the bar: at (%.2f, %.2f) in the pub, feet at %.2f m%s" % [at.x, at.z, at.y - 0.9, "" if reached else " (blocked)"])
	person.queue_free()
	var walker := _person(Vector3(46, 0, GATE_Z))
	reached = true
	for p in [Vector3(37, 0, GATE_Z), Vector3(33, 0, GATE_Z), Vector3(22, 0, 14)]:
		reached = (await _walk(walker, p, 8.0)) and reached
	var wat := walker.global_position - O
	_say(reached and wat.x > YARD[0] and wat.x < YARD[1] and wat.z > YARD[2] and wat.z < YARD[3], "P3 a person walks in from Chapel Street through the gateway into the yard: at (%.2f, %.2f)%s" % [wat.x, wat.z, "" if reached else " (blocked)"])
	walker.queue_free()
	var c1: Vector3 = COTTAGES[1]
	var knocker := _person(c1 + Vector3(COT_DOOR_X, 0, 3.0))
	await _walk(knocker, c1 + Vector3(COT_DOOR_X, 0, -3.0), 4.0)
	var kat := knocker.global_position - O
	_say(kat.z > c1.z - 0.1 and kat.z < c1.z + 0.6, "P3 nobody walks into a cottage through its shut door: stopped at z %.2f (the cottage's front at %.1f)" % [kat.z, c1.z])
	knocker.queue_free()
	# Not judged, said: whether this capsule gets over the stile (a player's body is not this one).
	var stile := Vector3.ZERO
	for w in wall_pieces:
		if w[2] == "dry_wall_stile":
			stile = w[0]
	if stile != Vector3.ZERO:
		var climber := _person(stile + Vector3(-2.5, 0, 0))
		var over := await _walk(climber, stile + Vector3(2.5, 0, 0), 6.0)
		print("PUB said: a capsule walked at the stile from the west %s (at x %.2f, the wall at %.1f)" % ["got over" if over else "did not get over", climber.global_position.x - O.x, stile.x])
		climber.queue_free()

	# --- P4: the player's own body against every wall of the pub, inside and out (item 218).
	var me: Node3D = main.local_player()
	if me == null:
		_say(false, "P4 there is a local player to walk the walls with")
	else:
		for rule in ["base:pedestrians", "base:traffic", "base:police"]:
			Rules.set_value(rule, 0)
		var walk = WallWalk.new()
		walk.verbose = "--pub-wallsonly" in args
		var r: Dictionary = await walk.run(self, me, Transform3D(Basis(), O + PUB), {"w": -PUB_W / 2, "e": PUB_W / 2, "n": -PUB_D, "s": 0.0, "t": 0.5,
			"doors": [["front", DOOR_X, 1.3]], "drop": 1.25,
			"keep_out": [Rect2(BAR.x - 3.5, -PUB_D + 0.5, 7.0, 1.25), Rect2(-PUB_W / 2 + 0.5, -PUB_D / 2 - 1.2, 0.6, 2.4)]})
		_say(r["stuck"].is_empty() and r["pushes"] > 80, "P4 the player walks into each of the pub's walls, inside and out, and away again: %d of %d places stuck%s" % [r["stuck"].size(), r["pushes"], (": " + "; ".join(r["stuck"].slice(0, 6))) if not r["stuck"].is_empty() else ""])
		_say(r["risen"].is_empty(), "P4 walking into a wall never lifts the player off the floor: %d places%s" % [r["risen"].size(), (": " + "; ".join(r["risen"].slice(0, 6))) if not r["risen"].is_empty() else ""])
		_say(r["wedged"].is_empty() and r["drops"] > 20, "P4 let fall by every wall inside (over the bar, by the fireplace), the player comes to rest standing, never held up in a gap narrower than itself: %d of %d held%s" % [r["wedged"].size(), r["drops"], (": " + "; ".join(r["wedged"].slice(0, 6))) if not r["wedged"].is_empty() else ""])
		_say(r["stalls"].is_empty() and r["hugs"] >= 8, "P4 the player walks along each wall's face, inside and out, leaning into it, without being held: %d of %d stalled%s" % [r["stalls"].size(), r["hugs"], (": " + "; ".join(r["stalls"])) if not r["stalls"].is_empty() else ""])

	if "--pub-shots" in args:
		await _shots(block)
	print("PUB: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Where a box of the given size, 0.1 m over the ground, moving from `from` along `dir`, first
## touches something: its middle's coordinate along the way (x or z). 99 if never.
func _drive(from: Vector3, dir: Vector3, most: float, size: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = size
	q.shape = box
	for i in int(most / 0.1):
		var p := from + dir * (0.1 * i) + Vector3(0, 0.1 + size.y / 2, 0)
		q.transform = Transform3D(Basis.IDENTITY, O + p)
		if not space.intersect_shape(q, 1).is_empty():
			return p.z if absf(dir.z) > 0.5 else p.x
	return 99.0


func _hit(a: Vector3, b: Vector3) -> bool:
	return not space.intersect_ray(PhysicsRayQueryParameters3D.create(O + a, O + b)).is_empty()


func _hit_at(a: Vector3, b: Vector3) -> Vector3:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + a, O + b))
	return (hit["position"] - O) if not hit.is_empty() else Vector3(99, 99, 99)


## The height of the first solid thing straight down from `top` over (x, z); -1 if none.
func _down(at: Vector3, top: float) -> float:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + Vector3(at.x, top, at.z), O + Vector3(at.x, -1.0, at.z)))
	return hit["position"].y - O.y if not hit.is_empty() else -1.0


## The height of the first solid thing straight up from `at`; -1 if none under `top`.
func _up(at: Vector3, top: float) -> float:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + at, O + Vector3(at.x, top, at.z)))
	return hit["position"].y - O.y if not hit.is_empty() else -1.0


func _person(at: Vector3) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 1.0 if fat else 0.35
	capsule.height = 1.8 if not fat else 2.0
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = O + at + Vector3(0, 0.95, 0)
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
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.36, 0.38, 0.32)
	bm.material = mat
	mesh.mesh = bm
	body.add_child(mesh)
	holder.add_child(body)
	body.position = centre


## Pictures: from Quarry Road and from the cross, the bar room, the yard, from the air, and the
## corner at night. The two streets are laid as plain grey strips (the town's chips are the
## ways' to draw, not this tool's).
func _shots(block: Dictionary) -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	for strip in [[Vector3(0, 0.02, 50), Vector3(130, 0.1, 14)], [Vector3(50, 0.02, 0), Vector3(14, 0.1, 130)]]:
		var road := MeshInstance3D.new()
		var rm := BoxMesh.new()
		rm.size = strip[1]
		var rmat := StandardMaterial3D.new()
		rmat.albedo_color = Color(0.37, 0.36, 0.34)
		rm.material = rmat
		road.mesh = rm
		holder.add_child(road)
		road.position = strip[0]
	var lights: Array = []
	for l in block.get("lamps", []):
		var light := OmniLight3D.new()
		light.light_color = Color(1.0, 0.85, 0.6)
		light.light_energy = 5.0
		light.omni_range = 14.0
		holder.add_child(light)
		light.position = Vector3(l[0], 5.5, l[1])
		lights.append(light)
	var dir := ProjectSettings.globalize_path("res://.test/stanehollow_pub")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	var views := [
		["01_from_quarry_road", Vector3(8, 1.7, 52), Vector3(16, 3.5, 30), 13.0],
		["02_from_the_cross", Vector3(48, 1.7, 49), Vector3(18, 4.0, 28), 13.0],
		["03_the_bar_room", Vector3(17.0, 1.6, 32.8), Vector3(25.5, 1.1, 27.4), 13.0],
		["04_the_yard", Vector3(44, 2.2, 14), Vector3(20, 1.0, 16), 13.0],
		["05_from_the_air", Vector3(55, 45, 70), Vector3(8, 0, 18), 13.0],
		["06_the_corner_at_night", Vector3(48, 1.7, 49), Vector3(18, 4.0, 28), 22.5],
	]
	for v in views:
		Rules.set_value("base:time_of_day", float(v[3]))
		for l in lights:
			l.visible = float(v[3]) > 20.0
		cam.look_at_from_position(O + v[1], O + v[2], Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/stanehollow_pub/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("PUB %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
