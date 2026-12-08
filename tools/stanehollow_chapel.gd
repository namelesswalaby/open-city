extends Node
## Development tool: Stanehollow's chapel block (mods/base/blocks/stanehollow_chapel.tscn, written
## by tools/make_stanehollow_chapel.py from art/stanehollow_chapel.py's models and the dry-stone
## wall's sets; DEVLOG Windows 84, Part 3, the PC's item 53).
##     -- --host --stanehollowchapel --port=24601
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks that:
##   P1 the scene is read: called Stanehollow Chapel; the chapel (a walk-in building) and the
##      manse as buildings, and neither the headstones nor any 5 m wall piece counted as one; no
##      pavement ring; one lamp (at the cross); its things there as data, each installed; and
##      the base map's square [72, 54] holds it (mods/base/maps/region.json "cells");
##   P2 solids: the chapel's front gable (all but its open doorway), back (the back door shut)
##      and long sides with their tall windows; the pews (a seat hit at the height of a seat);
##      the platform; its ceiling and roof; the manse's front, its door shut; the headstones;
##      every piece of the graveyard's and garden's dry-stone walls, and the gateway open;
##      a car driven in from Chapel Street goes through the gateway along the path and stops at
##      the graveyard's east wall, not before (no stone stands on the path);
##   P3 a person (a capsule 0.35 m round, 1.8 m tall, walked by move_and_slide) walks in from
##      Pit Lane through the chapel's doorway up the aisle to the table; walks in from Chapel
##      Street through the gateway along the path between the graves; and cannot walk into the
##      manse through its shut door.
## Ends with CHAPEL: PASS or FAIL. To see it fail: --chapel-fat walks a person too wide for the
## aisle (P3), --chapel-nowalls leaves the dry-stone walls out (P1, P2).
## --chapel-shots (with a window) saves pictures to .test/stanehollow_chapel/.

const BlockScene := preload("res://core/block_scene.gd")
const SCENE := "res://mods/base/blocks/stanehollow_chapel.tscn"
const MAP := "res://mods/base/maps/region.json"
const O := Vector3(0, 600, 0)
# From tools/make_stanehollow_chapel.py and art/stanehollow_chapel.py.
const CHAPEL := Vector3(-30, 0, 35)
const CH_W := 11.0
const CH_D := 17.0
const DOOR_W := 1.8
const BACK_DOOR_X := 3.6
const SIDE_WINDOWS := [-4.0, -8.5, -13.0]
const PEW_X := 2.75
const PEW_ROW := -5.7             # a pew row's seat middle, in the chapel's own z (PEW_ROWS[2])
const PLATFORM_Z := -15.1
const TABLE_Z := -13.0
const CEILING := 6.4
const MANSE := Vector3(-8, 0, 34)
const GRAVES := [-40.0, -15.0, -10.0, 20.0]
const GATE_Z := 2.5
const STONES := Vector3(-27.5, 0, 2.5)

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--chapel-fat" in args
	var no_walls := "--chapel-nowalls" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "ChapelTest"
	main.add_child(holder)
	holder.global_position = O

	# --- P1: the scene, read the city's way.
	var block: Dictionary = BlockScene.read(SCENE)
	_say(not block.is_empty() and str(block.get("name", "")) == "Stanehollow Chapel", "P1 the block scene %s is read, its name %s" % [SCENE, block.get("name", "?")])
	var builds := {}
	for b in block.get("buildings", []):
		builds[str(b.get("id", ""))] = b
	_say(builds.has("Chapel") and builds.has("Manse") and builds.size() == 2,
		"P1 the buildings (level ground and a far box each) are the chapel and the manse, not the headstones: %s" % ", ".join(builds.keys()))
	_say(builds.has("Chapel") and bool(builds["Chapel"].get("walk_in", false)), "P1 the chapel is a walk-in building")
	_say(block.get("pavement_ring", true) == false, "P1 no pavement ring (stone flags: Windows 86)")
	_say(block.get("lamps", []).size() == 2, "P1 two lamps, one at the cross and one along its street (item 217): %d" % block.get("lamps", []).size())
	var things := {}
	for e in block.get("entities", []):
		things[str(e.get("id", ""))] = int(things.get(str(e.get("id", "")), 0)) + 1
		if not ResourceLoader.exists("res://mods/base/props/%s.json" % str(e["id"]).get_slice(":", 1)):
			_say(false, "P1 the thing %s is installed" % e["id"])
	_say(int(things.get("base:bench", 0)) >= 3 and things.has("base:table"), "P1 as data: things %s" % things)
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var on_square := false
	for c in map.get("cells", []):
		var sq: Array = c.get("at", [])
		if sq.size() == 2 and int(sq[0]) == 72 and int(sq[1]) == 54:
			on_square = str(c.get("block", "")) == "base:stanehollow_chapel"
	_say(on_square, "P1 the base map's square [72, 54] holds base:stanehollow_chapel")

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
			wall_pieces.append([node.position, (entry["basis"] as Basis).x.normalized(), "dry_wall_gateposts" if id == "GravesGate" else ("dry_wall_stile" if id == "GravesStile" else "dry_wall")])
	_say(no_walls or wall_pieces.size() >= 25, "P1 the dry-stone wall pieces: %d (each a set, pad false)" % wall_pieces.size())
	_ground(Vector3(0, -0.5, 0), Vector3(110, 1, 110))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- P2: solids.
	var hits := 0
	var looked := 0
	var cw := CH_W / 2
	for x in [-4.8, -3.2, -2.0, 2.0, 3.2, 4.8]:                     # the front gable, away from the doorway
		for y in [1.3, 3.5, 5.8]:
			looked += 1
			hits += 1 if _hit(CHAPEL + Vector3(x, y, 2.0), CHAPEL + Vector3(x, y, -1.0)) else 0
	for x in [-4.0, -1.5, 1.0, BACK_DOOR_X, 4.8]:                   # the back, its door among them
		looked += 1
		hits += 1 if _hit(CHAPEL + Vector3(x, 1.3, -CH_D - 2.0), CHAPEL + Vector3(x, 1.3, -CH_D + 1.0)) else 0
	for side in [-1.0, 1.0]:                                        # the long sides, through the windows too
		for z in [-2.0, SIDE_WINDOWS[0], -6.2, SIDE_WINDOWS[1], -10.8, SIDE_WINDOWS[2], -15.5]:
			looked += 1
			hits += 1 if _hit(CHAPEL + Vector3(side * (cw + 2.0), 2.5, z), CHAPEL + Vector3(side * (cw - 1.0), 2.5, z)) else 0
	_say(hits == looked, "P2 the chapel's front, back and long sides are solid (glass, the back door): %d of %d places" % [hits, looked])
	_say(not _hit(CHAPEL + Vector3(0, 1.3, 3.0), CHAPEL + Vector3(0, 1.3, -2.0)), "P2 the chapel's doorway is open")
	var aisle_clear := not _hit(CHAPEL + Vector3(0, 0.6, -1.0), CHAPEL + Vector3(0, 0.6, TABLE_Z + 0.6))
	_say(aisle_clear, "P2 the aisle is clear from the door to the table")
	var pew := _down(CHAPEL + Vector3(-PEW_X, 0, PEW_ROW), 2.0)
	var pew_r := _down(CHAPEL + Vector3(PEW_X, 0, PEW_ROW), 2.0)
	_say(absf(pew - 0.46) < 0.06 and absf(pew_r - 0.46) < 0.06, "P2 the pews are solid: a seat either side of the aisle at %.2f and %.2f m (0.46 wanted)" % [pew, pew_r])
	var platform := _down(CHAPEL + Vector3(-2.2, 0, PLATFORM_Z), 2.0)
	var table := _hit_at(CHAPEL + Vector3(0, 0.5, -2.0), CHAPEL + Vector3(0, 0.5, TABLE_Z - 1.0))
	_say(absf(platform - 0.5) < 0.06 and absf(table.z - (CHAPEL.z + TABLE_Z + 0.4)) < 0.1, "P2 the platform at %.2f m (0.5 wanted); the table's face at z %.2f (%.2f wanted)" % [platform, table.z, CHAPEL.z + TABLE_Z + 0.4])
	var ceiling := _up(CHAPEL + Vector3(0, 1.0, -8.5), 15.0)
	var roof := _down(CHAPEL + Vector3(0, 0, -CH_D / 2), 30.0)
	_say(absf(ceiling - CEILING) < 0.1 and roof > 9.5, "P2 the chapel's ceiling is solid at %.2f m (%.1f wanted), the roof's ridge at %.2f m" % [ceiling, CEILING, roof])
	hits = 0
	looked = 0
	for x in [-3.6, -2.6, -1.4, 0.0, 1.4, 2.6, 3.6]:                # the manse's front, its door at x 0
		looked += 1
		hits += 1 if _hit(MANSE + Vector3(x, 1.3, 2.0), MANSE + Vector3(x, 1.3, -1.0)) else 0
	_say(hits == looked, "P2 the manse's front is solid, its door shut: %d of %d places" % [hits, looked])
	hits = 0
	looked = 0
	for row in [-9.0, -6.5, -4.0, 3.5, 6.0]:                        # the headstones: a ray along each row
		looked += 1
		hits += 1 if _hit(STONES + Vector3(-12.0, 0.4, row), STONES + Vector3(12.0, 0.4, row)) else 0
	var path_clear := not _hit(STONES + Vector3(-12.0, 0.5, 0.0), STONES + Vector3(12.0, 0.5, 0.0))
	_say(hits == looked and path_clear, "P2 the headstones are solid, %d of %d rows; the path between them is clear: %s" % [hits, looked, path_clear])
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
	_say(gate_open, "P2 the gateway in the graveyard's west wall is open")
	var stop := _drive(Vector3(-50, 0, GATE_Z), Vector3(1, 0, 0), 40.0, Vector3(4.6, 1.5, 2.0))
	_say(stop < GRAVES[1] - 2.3 and stop > GRAVES[1] - 3.2, "P2 a car driven in from Chapel Street goes through the gateway along the path and stops at the graveyard's east wall: its middle at x %.2f (the wall at %.1f)" % [stop, GRAVES[1]])

	# --- P3: a person.
	var person := _person(CHAPEL + Vector3(0, 0, 5.0))
	var route := [CHAPEL + Vector3(0, 0, 1.0), CHAPEL + Vector3(0, 0, -1.5), CHAPEL + Vector3(0, 0, TABLE_Z + 1.2)]
	var reached := true
	var through := false
	for p in route:
		reached = (await _walk(person, p, 10.0)) and reached
		var local := person.global_position - O - CHAPEL
		if local.z < -0.8 and absf(local.x) < 1.0:
			through = true
	var at := person.global_position - O - CHAPEL
	_say(reached and through and absf(at.y - 0.9) < 0.15, "P3 a person walks in from Pit Lane through the chapel's doorway up the aisle to the table: at (%.2f, %.2f) in the chapel, feet at %.2f m%s" % [at.x, at.z, at.y - 0.9, "" if reached else " (blocked)"])
	person.queue_free()
	var walker := _person(Vector3(-46, 0, GATE_Z))
	reached = true
	for p in [Vector3(-42, 0, GATE_Z), Vector3(-37, 0, GATE_Z), Vector3(-19, 0, GATE_Z)]:
		reached = (await _walk(walker, p, 10.0)) and reached
	var wat := walker.global_position - O
	_say(reached and wat.x > GRAVES[0] and wat.x < GRAVES[1] and wat.z > GRAVES[2] and wat.z < GRAVES[3], "P3 a person walks in from Chapel Street through the gateway along the path between the graves: at (%.2f, %.2f)%s" % [wat.x, wat.z, "" if reached else " (blocked)"])
	walker.queue_free()
	var knocker := _person(MANSE + Vector3(0, 0, 3.0))
	await _walk(knocker, MANSE + Vector3(0, 0, -3.0), 4.0)
	var kat := knocker.global_position - O
	_say(kat.z > MANSE.z - 0.1 and kat.z < MANSE.z + 0.7, "P3 nobody walks into the manse through its shut door: stopped at z %.2f (its front at %.1f)" % [kat.z, MANSE.z])
	knocker.queue_free()
	# Not judged, said: whether this capsule gets over the stile (a player's body is not this one).
	var stile := Vector3.ZERO
	for w in wall_pieces:
		if w[2] == "dry_wall_stile":
			stile = w[0]
	if stile != Vector3.ZERO:
		var climber := _person(stile + Vector3(0, 0, 2.5))
		var over := await _walk(climber, stile + Vector3(0, 0, -2.5), 6.0)
		print("CHAPEL said: a capsule walked at the stile from the south %s (at z %.2f, the wall at %.1f)" % ["got over" if over else "did not get over", climber.global_position.z - O.z, stile.z])
		climber.queue_free()

	if "--chapel-shots" in args:
		await _shots(block)
	print("CHAPEL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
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


## Pictures: from Pit Lane and from the cross, inside the chapel, the graveyard, from the air,
## and the corner at night. The two streets are laid as plain grey strips (the town's chips are
## the ways' to draw, not this tool's).
func _shots(block: Dictionary) -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	for strip in [[Vector3(0, 0.02, 50), Vector3(130, 0.1, 14)], [Vector3(-50, 0.02, 0), Vector3(14, 0.1, 130)]]:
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
	var dir := ProjectSettings.globalize_path("res://.test/stanehollow_chapel")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	var views := [
		["01_from_pit_lane", Vector3(-12, 1.7, 52), Vector3(-26, 4.5, 28), 13.0],
		["02_from_the_cross", Vector3(-48, 1.7, 49), Vector3(-24, 4.5, 26), 13.0],
		["03_in_the_chapel", Vector3(-30, 1.7, 33.5), Vector3(-30, 1.6, 20.0), 13.0],
		["04_the_graveyard", Vector3(-47, 2.2, 0), Vector3(-24, 0.8, 4), 13.0],
		["05_from_the_air", Vector3(15, 45, 70), Vector3(-20, 0, 15), 13.0],
		["06_the_corner_at_night", Vector3(-48, 1.7, 49), Vector3(-24, 4.5, 26), 22.5],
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
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/stanehollow_chapel/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("CHAPEL %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
