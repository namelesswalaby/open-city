extends Node
## Development tool: two of Stanehollow's centre blocks (DEVLOG Windows 84, Part 3 and Part 5
## items 6 and 7; the PC's item 54), written by tools/make_stanehollow_works_shops.py from
## art/stanehollow_works_shops.py's models, the pub's cottage and the dry-stone wall's sets.
##     -- --host --stanehollowworks --port=24611     mods/base/blocks/stanehollow_works.tscn, [71, 55]
##     -- --host --stanehollowshops --port=24611     mods/base/blocks/stanehollow_shops.tscn, [72, 55]
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks:
## The works (WORKS):
##   P1 the scene is read, called The Quarry Company's Office; its buildings are the office, the
##      hall and the mason's shed (not his stones, under 3 m deep, nor any wall piece); no pavement ring; one
##      lamp; its things installed; the base map's square [71, 55] holds it;
##   P2 the office's front solid (its door shut), the clock's raised stone front over the door;
##      the hall's front (double door shut) and long sides solid, its roof's ridge; every piece of
##      the mason's yard's walls solid, the gateway open; a car driven in from Quarry Road goes
##      through the gateway and stops at the yard's south wall, not before;
##   P3 a person walks from Quarry Road through the gateway into the mason's shed, and cannot
##      walk into the office through its shut door.
## The shops (SHOPS):
##   P1 called The Co-op; its buildings the co-op (walk-in), the post office and two cottages;
##      no ring; one lamp; its things installed (shelves among them); the map's [72, 55] holds it;
##   P2 the co-op's front (glass, its door open), back and gables solid, its counter, its ceiling
##      and roof; the post office's front (its door shut) and its post box; the cottages' fronts;
##      the gardens' walls;
##   P3 a person walks from Pit Lane through the co-op's door to its counter, and cannot walk
##      into the post office through its shut door.
## Ends with WORKS: PASS / SHOPS: PASS or FAIL. To see it fail: --works-fat walks a person too
## wide for the doors and gateway (P3), --works-nowalls leaves the dry-stone walls out (P1, P2).
## --works-shots (with a window) saves pictures to .test/stanehollow_works/.

const BlockScene := preload("res://core/block_scene.gd")
const MAP := "res://mods/base/maps/region.json"
const O := Vector3(0, 600, 0)
# From tools/make_stanehollow_works_shops.py and art/stanehollow_works_shops.py. Every building is
# turned to face north: a point (x, y, z) in a model's own metres is (at.x - x, y, at.z - z) in the block.
const OFFICE := Vector3(24, 0, -34)
const HALL := Vector3(4, 0, -34)
const MASON_YARD := [-35.0, -10.0, -36.0, -11.0]
const MASON_GATE_X := -17.5
const SHED := Vector3(-24, 0, -16)
const COOP := Vector3(-24, 0, -34)
const COOP_W := 14.0
const COOP_D := 10.0
const COUNTER := Vector3(0, 0, -7.6)     # in the co-op's own metres, 0.8 deep
const POST_OFFICE := Vector3(-8, 0, -34)
const POST_BOX := Vector3(3.4, 0, 0.6)
const SHOP_COTTAGES := [Vector3(4, 0, -34), Vector3(10, 0, -34)]

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D
var tag := "WORKS"


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--works-fat" in args
	var no_walls := "--works-nowalls" in args
	var shops := "--stanehollowshops" in args
	tag = "SHOPS" if shops else "WORKS"
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "WorksTest"
	main.add_child(holder)
	holder.global_position = O

	# --- P1: the scene, read the city's way.
	var scene := "res://mods/base/blocks/%s.tscn" % ("stanehollow_shops" if shops else "stanehollow_works")
	var title := "The Co-op" if shops else "The Quarry Company's Office"
	var block: Dictionary = BlockScene.read(scene)
	_say(not block.is_empty() and str(block.get("name", "")) == title, "P1 the block scene %s is read, its name %s" % [scene, block.get("name", "?")])
	var builds := {}
	for b in block.get("buildings", []):
		builds[str(b.get("id", ""))] = b
	var wanted := ["Coop", "PostOffice", "Cottage1", "Cottage2"] if shops else ["Office", "Hall", "MasonShed"]
	var all_there := builds.size() == wanted.size()
	for w in wanted:
		all_there = all_there and builds.has(w)
	_say(all_there, "P1 the buildings (level ground and a far box each) are %s: %s" % [", ".join(wanted), ", ".join(builds.keys())])
	if shops:
		_say(builds.has("Coop") and bool(builds["Coop"].get("walk_in", false)), "P1 the co-op is a walk-in building")
	_say(block.get("pavement_ring", true) == false, "P1 no pavement ring (stone flags: Windows 86)")
	_say(block.get("lamps", []).size() == 2, "P1 two lamps, one at the cross and one along its street (item 217): %d" % block.get("lamps", []).size())
	var things := {}
	for e in block.get("entities", []):
		things[str(e.get("id", ""))] = int(things.get(str(e.get("id", "")), 0)) + 1
		if not ResourceLoader.exists("res://mods/base/props/%s.json" % str(e["id"]).get_slice(":", 1)):
			_say(false, "P1 the thing %s is installed" % e["id"])
	_say(int(things.get("base:shelf", 0)) >= 2 if shops else (things.has("base:crate") and things.has("base:bench")), "P1 as data: things %s" % things)
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var sq_want := [72, 55] if shops else [71, 55]
	var on_square := false
	for c in map.get("cells", []):
		var sq: Array = c.get("at", [])
		if sq.size() == 2 and int(sq[0]) == sq_want[0] and int(sq[1]) == sq_want[1]:
			on_square = str(c.get("block", "")) == "base:" + scene.get_file().get_basename()
	_say(on_square, "P1 the base map's square %s holds base:%s" % [sq_want, scene.get_file().get_basename()])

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
			wall_pieces.append([node.position, (entry["basis"] as Basis).x.normalized(), "dry_wall_gateposts" if str(entry["id"]) == "YardGate" else "dry_wall"])
	var walls_wanted := 5 if shops else 20
	_say(no_walls or wall_pieces.size() == walls_wanted, "P1 the dry-stone wall pieces: %d (%d wanted)" % [wall_pieces.size(), walls_wanted])
	_ground(Vector3(0, -0.5, 0), Vector3(110, 1, 110))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- P2: solids.
	var hits := 0
	var looked := 0
	if not shops:
		for x in [-4.6, -3.6, -1.5, 0.0, 1.5, 3.6, 4.6]:              # the office's front, the door (x 0) shut
			for y in [1.3, 4.4]:
				looked += 1
				hits += 1 if _hit_in(OFFICE, Vector3(x, y, 2.0), Vector3(x, y, -1.0)) else 0
		_say(hits == looked, "P2 the office's front is solid, its door shut: %d of %d places" % [hits, looked])
		var clock := _hit_at(_in(OFFICE, Vector3(0, 7.25, 3.0)), _in(OFFICE, Vector3(0, 7.25, -2.0)))
		var clock_front := OFFICE.z - 0.0
		_say(absf(clock.z - clock_front) < 0.15, "P2 the clock's stone front stands over the door: hit at 7.25 m, z %.2f (%.2f wanted)" % [clock.z, clock_front])
		hits = 0
		looked = 0
		for x in [-5.0, -3.6, -1.5, -0.5, 0.5, 1.5, 3.6, 5.0]:        # the hall's front, the double door (x -1..1) shut
			looked += 1
			hits += 1 if _hit_in(HALL, Vector3(x, 1.5, 2.0), Vector3(x, 1.5, -1.0)) else 0
		for side in [-1.0, 1.0]:                                        # its long sides, the windows among the places
			for z in [-2.0, -3.5, -7.5, -11.5, -15.0, -17.0]:
				looked += 1
				hits += 1 if _hit_in(HALL, Vector3(side * 8.0, 2.5, z), Vector3(side * 5.0, 2.5, z)) else 0
		_say(hits == looked, "P2 the hall's front (its door shut) and long sides are solid: %d of %d places" % [hits, looked])
		var ridge := _down(_in(HALL, Vector3(0, 0, -9.0)), 30.0)
		_say(ridge > 8.8, "P2 the hall's roof: its ridge at %.2f m (9.2 wanted)" % ridge)
	else:
		for x in [-6.4, -5.5, -4.2, -2.6, -1.3, 1.3, 2.6, 4.2, 5.5, 6.4]:   # the co-op's front, away from the door
			looked += 1
			hits += 1 if _hit_in(COOP, Vector3(x, 1.3, 2.0), Vector3(x, 1.3, -1.0)) else 0
		for x in [-5.0, -4.5, 0.0, 4.5, 6.0]:                             # its back, the back door (x 4.5) among them
			looked += 1
			hits += 1 if _hit_in(COOP, Vector3(x, 1.3, -COOP_D - 2.0), Vector3(x, 1.3, -COOP_D + 1.0)) else 0
		for side in [-1.0, 1.0]:
			for z in [-2.0, -5.0, -8.0]:
				looked += 1
				hits += 1 if _hit_in(COOP, Vector3(side * (COOP_W / 2 + 2.0), 1.3, z), Vector3(side * (COOP_W / 2 - 1.0), 1.3, z)) else 0
		_say(hits == looked, "P2 the co-op's front (its shop windows), back and gables are solid: %d of %d places" % [hits, looked])
		_say(not _hit_in(COOP, Vector3(0, 1.3, 3.0), Vector3(0, 1.3, -2.0)), "P2 the co-op's door is open")
		var face := _hit_at(_in(COOP, Vector3(-2.0, 0.6, -3.0)), _in(COOP, Vector3(-2.0, 0.6, COUNTER.z - 1.0)))
		var face_want := COOP.z - (COUNTER.z + 0.4)
		_say(absf(face.z - face_want) < 0.1, "P2 the co-op's counter is solid: its face at z %.2f (%.2f wanted)" % [face.z, face_want])
		var ceiling := _up(_in(COOP, Vector3(-3.0, 0.5, -3.0)), 10.0)
		var roof := _down(_in(COOP, Vector3(0, 0, -COOP_D / 2)), 30.0)
		_say(absf(ceiling - 3.6) < 0.1 and roof > 7.0, "P2 the co-op's ceiling is solid at %.2f m (3.6 wanted), the roof's ridge at %.2f m" % [ceiling, roof])
		hits = 0
		looked = 0
		for x in [-2.6, -1.2, 0.3, 2.0, 3.1]:                             # the post office's front, the door (x 2) shut
			looked += 1
			hits += 1 if _hit_in(POST_OFFICE, Vector3(x, 1.3, 2.0), Vector3(x, 1.3, -1.0)) else 0
		var box := _hit_at(_in(POST_OFFICE, POST_BOX + Vector3(0, 1.0, 2.0)), _in(POST_OFFICE, POST_BOX + Vector3(0, 1.0, -0.5)))
		_say(hits == looked and absf(box.z - (POST_OFFICE.z - POST_BOX.z - 0.25)) < 0.1,
			"P2 the post office's front is solid, its door shut (%d of %d places), and its post box: face at z %.2f" % [hits, looked, box.z])
		hits = 0
		looked = 0
		for c: Vector3 in SHOP_COTTAGES:
			for x in [-1.4, 0.0, 1.3, 2.5]:
				looked += 1
				hits += 1 if _hit_in(c, Vector3(x, 1.3, 2.0), Vector3(x, 1.3, -1.0)) else 0
		_say(hits == looked, "P2 the cottages' fronts are solid, their doors shut: %d of %d places" % [hits, looked])
	hits = 0
	looked = 0
	var gate_open := shops
	for w in wall_pieces:
		var at: Vector3 = w[0]
		var along: Vector3 = w[1]
		var across := along.cross(Vector3.UP).normalized()
		for f in ([-2.2, 2.2] if w[2] == "dry_wall_gateposts" else [-1.5, 0.0, 1.5]):
			looked += 1
			hits += 1 if _hit(at + along * f + across * 1.5 + Vector3(0, 0.8, 0), at + along * f - across * 1.5 + Vector3(0, 0.8, 0)) else 0
		if w[2] == "dry_wall_gateposts":
			gate_open = not _hit(at + across * 1.5 + Vector3(0, 0.8, 0), at - across * 1.5 + Vector3(0, 0.8, 0))
	_say(looked >= walls_wanted * 3 - 2 and hits == looked, "P2 every piece of the dry-stone walls is solid: %d of %d places" % [hits, looked])
	if not shops:
		_say(gate_open, "P2 the gateway in the mason's yard's north wall is open")
		var sz: float = MASON_YARD[3]
		var stop := _drive(Vector3(MASON_GATE_X, 0, -50), Vector3(0, 0, 1), 45.0, Vector3(2.0, 1.5, 4.6))
		_say(stop > sz - 3.2 and stop < sz - 2.3, "P2 a car driven in from Quarry Road goes through the gateway and stops at the yard's south wall: its middle at z %.2f (the wall at %.1f)" % [stop, sz])

	# --- P3: a person.
	if not shops:
		var walker := _person(Vector3(MASON_GATE_X, 0, -46))
		var reached := true
		for p in [Vector3(MASON_GATE_X, 0, -38), Vector3(MASON_GATE_X, 0, -33), Vector3(MASON_GATE_X, 0, -19), Vector3(-21.3, 0, -18), Vector3(-21.3, 0, -13.5)]:
			reached = (await _walk(walker, p, 8.0)) and reached
		var wat := walker.global_position - O
		var in_shed := wat.z > SHED.z and wat.z < SHED.z + 5.0 and wat.x < SHED.x + 4.0 and wat.x > SHED.x - 4.0
		_say(reached and in_shed, "P3 a person walks in from Quarry Road through the gateway into the mason's shed: at (%.2f, %.2f)%s" % [wat.x, wat.z, "" if reached else " (blocked)"])
		walker.queue_free()
		var knocker := _person(_in(OFFICE, Vector3(0, 0, 3.0)))
		await _walk(knocker, _in(OFFICE, Vector3(0, 0, -3.0)), 4.0)
		var kat := knocker.global_position - O
		_say(kat.z < OFFICE.z + 0.1 and kat.z > OFFICE.z - 0.6, "P3 nobody walks into the office through its shut door: stopped at z %.2f (its front at %.1f)" % [kat.z, OFFICE.z])
		knocker.queue_free()
	else:
		var person := _person(_in(COOP, Vector3(0, 0, 5.0)))
		var route := [_in(COOP, Vector3(0, 0, 1.0)), _in(COOP, Vector3(0, 0, -1.5)), _in(COOP, Vector3(-2.0, 0, COUNTER.z + 1.2))]
		var reached := true
		var through := false
		for p in route:
			reached = (await _walk(person, p, 8.0)) and reached
			var local := COOP - (person.global_position - O)          # back into the co-op's own metres (turned)
			if local.z < -0.6 and absf(local.x) < 1.0:
				through = true
		var at := person.global_position - O
		_say(reached and through and absf(at.y - 0.9) < 0.15, "P3 a person walks in from Pit Lane through the co-op's door to its counter: at (%.2f, %.2f), feet at %.2f m%s" % [at.x, at.z, at.y - 0.9, "" if reached else " (blocked)"])
		person.queue_free()
		var knocker := _person(_in(POST_OFFICE, Vector3(2.0, 0, 3.0)))
		await _walk(knocker, _in(POST_OFFICE, Vector3(2.0, 0, -3.0)), 4.0)
		var kat := knocker.global_position - O
		_say(kat.z < POST_OFFICE.z + 0.1 and kat.z > POST_OFFICE.z - 0.6, "P3 nobody walks into the post office through its shut door: stopped at z %.2f (its front at %.1f)" % [kat.z, POST_OFFICE.z])
		knocker.queue_free()

	if "--works-shots" in args:
		await _shots(block, shops)
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	get_tree().quit()


## A point in a building's own metres, in the block's (every building here is turned to face north).
func _in(at: Vector3, local: Vector3) -> Vector3:
	return Vector3(at.x - local.x, local.y, at.z - local.z)


func _hit_in(at: Vector3, a: Vector3, b: Vector3) -> bool:
	return _hit(_in(at, a), _in(at, b))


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


func _down(at: Vector3, top: float) -> float:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + Vector3(at.x, top, at.z), O + Vector3(at.x, -1.0, at.z)))
	return hit["position"].y - O.y if not hit.is_empty() else -1.0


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


## Pictures from the street, inside, and from the air. The two streets past the cross corner are
## laid as plain grey strips (the town's chips are the ways' to draw, not this tool's).
func _shots(block: Dictionary, shops: bool) -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var side := -1.0 if shops else 1.0                               # which side the cross's other street runs (x)
	for strip in [[Vector3(0, 0.02, -50), Vector3(130, 0.1, 14)], [Vector3(side * 50, 0.02, 0), Vector3(14, 0.1, 130)]]:
		var road := MeshInstance3D.new()
		var rm := BoxMesh.new()
		rm.size = strip[1]
		var rmat := StandardMaterial3D.new()
		rmat.albedo_color = Color(0.37, 0.36, 0.34)
		rm.material = rmat
		road.mesh = rm
		holder.add_child(road)
		road.position = strip[0]
	var dir := ProjectSettings.globalize_path("res://.test/stanehollow_works")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	var views := []
	if shops:
		views = [
			["shops_01_from_pit_lane", Vector3(4, 1.7, -52), Vector3(-14, 3.5, -30)],
			["shops_02_from_the_cross", Vector3(-48, 1.7, -49), Vector3(-14, 3.5, -30)],
			["shops_03_in_the_coop", Vector3(-24.0, 1.6, -33.0), Vector3(-24.0, 1.1, -25.0)],
			["shops_05_from_the_air", Vector3(-55, 45, -75), Vector3(-6, 0, -26)],
		]
	else:
		views = [
			["works_01_from_quarry_road", Vector3(-4, 1.7, -52), Vector3(16, 4.0, -30)],
			["works_02_from_the_cross", Vector3(48, 1.7, -49), Vector3(18, 5.0, -30)],
			["works_03_the_mason_yard", Vector3(-17.5, 2.0, -44), Vector3(-24, 1.0, -16)],
			["works_05_from_the_air", Vector3(55, 45, -75), Vector3(0, 0, -24)],
		]
	for v in views:
		Rules.set_value("base:time_of_day", 13.0)
		cam.look_at_from_position(O + v[1], O + v[2], Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/stanehollow_works/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("%s %s: %s" % [tag, "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
