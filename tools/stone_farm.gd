extends Node
## Development tool: Stanehollow's farm (mods/base/blocks/stone_farm.tscn) and walled fields
## (mods/base/blocks/walled_field.tscn), written by tools/make_stone_farm.py from art/stone_farm.py's
## models and the dry-stone wall's sets (DEVLOG Windows 84, Part 3 and Part 5 item 8; the PC's item 55).
##     -- --host --stonefarm --port=24601
## Reads each block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks that:
##   F1 the farm is read: called Stanehollow Farm; the farmhouse and the barn (walk-in) its two
##      buildings, no 5 m wall piece counted as one; no pavement ring, no lamp; its things there as
##      data, each installed; the base map's square [70, 55] holds it, unturned (Quarry Road runs
##      past its north side);
##   F2 solids: the farmhouse's front with its door shut; the barn's front (all but the cart
##      doorway), back and ends; the hay and the loft; every piece of the garden's and yard's
##      walls, both gateways open; a car turned in off Quarry Road through the yard's gateway
##      drives straight into the barn and stops at its back wall, not before;
##   F3 a person walks from the road through the yard's gateway into the barn; another walks up
##      the garden path to the porch and is stopped at the shut door;
##   W1 the field is read: called Walled Field; the field barn (walk-in) its only building; no
##      ring, no lamp; the map's four corner squares hold it, the south two turned half round so
##      every gateway faces the town;
##   W2 solids: the field barn's front (all but its doorway) and back; every wall piece, the
##      gateway open; a car driven in through the gateway crosses the field and stops at the far
##      wall;
##   W3 a person walks in through the gateway, across the field and into the field barn.
## Ends with FARM: PASS or FAIL. To see it fail: --farm-fat walks a person too wide for the field
## barn's doorway (W3), --farm-nowalls leaves the dry-stone walls out (F1, F2, W2).
## --farm-shots (with a window) saves pictures to .test/stone_farm/.

const BlockScene := preload("res://core/block_scene.gd")
const FARM := "res://mods/base/blocks/stone_farm.tscn"
const FIELD_SCENE := "res://mods/base/blocks/walled_field.tscn"
const MAP := "res://mods/base/maps/region.json"
const O_FARM := Vector3(0, 600, 0)
const O_FIELD := Vector3(0, 600, 300)
# From tools/make_stone_farm.py and art/stone_farm.py.
const HOUSE := Vector3(-22, 0, -32)            # the farmhouse's front middle; it faces north, the house to the south
const FH_W := 12.0
const YARD := [-10.0, 30.0, -40.0, 0.0]
const YARD_GATE_X := 12.5
const BARN := Vector3(12.5, 0, -10)            # the barn's front middle; it faces north and runs south to z -1
const BA_W := 16.0
const BA_D := 9.0
const BT := 0.6
const CART_W := 4.0
const HAY := [5.1, 7.5]                        # the hay's world x (the model's east end, turned round)
const LOFT_TOP := 2.6
const FIELD := 42.5
const FIELD_BARN := Vector3(22, 0, -15)        # the field barn's front middle; its doorway south, the barn to z -20
const FB_W := 8.0
const FB_D := 5.0
const FB_DOOR_W := 2.0

var main: Node
var failed := 0
var holder: Node3D
var org := O_FARM
var fat := false
var no_walls := false
var space: PhysicsDirectSpaceState3D


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--farm-fat" in args
	no_walls = "--farm-nowalls" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "FarmTest"
	main.add_child(holder)
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var cells := {}
	for c in map.get("cells", []):
		var sq: Array = c.get("at", [])
		if sq.size() == 2:
			cells["%d,%d" % [int(sq[0]), int(sq[1])]] = c

	# --- F1: the farm, read the city's way.
	org = O_FARM
	var farm: Dictionary = BlockScene.read(FARM)
	_say(not farm.is_empty() and str(farm.get("name", "")) == "Stanehollow Farm", "F1 the block scene %s is read, its name %s" % [FARM, farm.get("name", "?")])
	var builds := _buildings(farm)
	_say(builds.has("Farmhouse") and builds.has("Barn") and builds.size() == 2, "F1 the buildings (level ground and a far box each) are the farmhouse and the barn: %s" % ", ".join(builds.keys()))
	_say(builds.has("Barn") and bool(builds["Barn"].get("walk_in", false)), "F1 the barn is a walk-in building")
	_say(farm.get("pavement_ring", true) == false and farm.get("lamps", []).size() == 1, "F1 no pavement ring and one lamp, by the gateway onto the road (item 217): %d lamps" % farm.get("lamps", []).size())
	_things(farm, "F1", 5)
	var fc: Dictionary = cells.get("70,55", {})
	_say(str(fc.get("block", "")) == "base:stone_farm" and int(fc.get("turn", 0)) == 0, "F1 the base map's square [70, 55] holds base:stone_farm, unturned: %s" % fc)
	var farm_walls := _place(farm)
	_say(no_walls or farm_walls.size() >= 35, "F1 the dry-stone wall pieces: %d" % farm_walls.size())
	_ground(Vector3(0, -0.5, 0), Vector3(120, 1, 120))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- F2: the farm's solids.
	var hits := 0
	var looked := 0
	for x in [-5.0, -4.0, -2.0, -0.95, 0.0, 0.95, 2.0, 4.0, 5.0]:    # the farmhouse's front, the door at x 0 and the porch's cheeks
		looked += 1
		hits += 1 if _hit(HOUSE + Vector3(x, 1.3, -3.0), HOUSE + Vector3(x, 1.3, 1.0)) else 0
	_say(hits == looked, "F2 the farmhouse's front is solid, its door shut: %d of %d places" % [hits, looked])
	hits = 0
	looked = 0
	var hw := BA_W / 2
	for x in [-7.0, -5.0, -3.0, 3.0, 5.0, 7.0]:                       # the barn's front, away from the cart doorway
		for y in [1.3, 3.5]:
			looked += 1
			hits += 1 if _hit(BARN + Vector3(x, y, -2.0), BARN + Vector3(x, y, 1.0)) else 0
	for x in [-6.0, -2.0, 0.0, 2.0, 6.0]:                             # the back
		looked += 1
		hits += 1 if _hit(BARN + Vector3(x, 1.3, BA_D + 2.0), BARN + Vector3(x, 1.3, BA_D - 1.0)) else 0
	for side in [-1.0, 1.0]:                                          # the two ends
		for z in [1.5, 4.5, 7.5]:
			looked += 1
			hits += 1 if _hit(BARN + Vector3(side * (hw + 2.0), 1.3, z), BARN + Vector3(side * (hw - 1.0), 1.3, z)) else 0
	_say(hits == looked, "F2 the barn's front, back and ends are solid: %d of %d places" % [hits, looked])
	_say(not _hit(BARN + Vector3(0, 1.3, -2.0), BARN + Vector3(0, 1.3, 2.0)) and not _hit(BARN + Vector3(0, 3.5, -2.0), BARN + Vector3(0, 3.5, 2.0)), "F2 the barn's cart doorway is open, 4 m high")
	var hay := _down(Vector3((HAY[0] + HAY[1]) / 2, 0, BARN.z + 4.5), 4.5)
	var loft := _down(BARN + Vector3(5.7, 0, 4.5), 3.5)      # the loft is at the model's west end: east here, turned round
	_say(absf(hay - 2.4) < 0.1 and absf(loft - LOFT_TOP) < 0.1, "F2 the hay is solid at %.2f m (2.4 wanted), the loft's floor at %.2f m (%.1f wanted)" % [hay, loft, LOFT_TOP])
	var walls_ok := _walls(farm_walls, 2)
	_say(no_walls == false and walls_ok[0] >= 100 and walls_ok[0] == walls_ok[1], "F2 every piece of the garden's and yard's walls is solid: %d of %d places" % [walls_ok[1], walls_ok[0]])
	_say(walls_ok[2] == 2, "F2 both gateways (the garden's and the yard's) are open: %d of 2" % walls_ok[2])
	var back_in := BARN.z + BA_D - BT
	var stop := _drive(Vector3(YARD_GATE_X, 0, -56), Vector3(0, 0, 1), 60.0, Vector3(2.0, 1.5, 4.6))
	_say(stop > back_in - 3.2 and stop < back_in - 2.0, "F2 a car turned in off Quarry Road through the yard's gateway drives into the barn and stops at its back wall: its middle at z %.2f (the wall's inside at %.1f)" % [stop, back_in])

	# --- F3: people at the farm.
	var person := _person(Vector3(YARD_GATE_X, 0, -48))
	var reached := true
	for p in [Vector3(YARD_GATE_X, 0, -42), Vector3(YARD_GATE_X, 0, -30), Vector3(YARD_GATE_X, 0, -6)]:
		reached = (await _walk(person, p, 12.0)) and reached
	var at := person.global_position - org
	_say(reached and at.z > BARN.z + 1.0 and at.z < back_in and absf(at.y - 0.9) < 0.15, "F3 a person walks from Quarry Road through the yard's gateway into the barn: at (%.2f, %.2f), feet at %.2f m%s" % [at.x, at.z, at.y - 0.9, "" if reached else " (blocked)"])
	person.queue_free()
	var caller := _person(Vector3(-22.5, 0, -47))
	await _walk(caller, Vector3(-22.5, 0, -42), 4.0)
	await _walk(caller, Vector3(-22.0, 0, -36), 4.0)
	await _walk(caller, Vector3(-22.0, 0, -28), 4.0)
	var cat := caller.global_position - org
	_say(cat.z < HOUSE.z and cat.z > HOUSE.z - 0.8, "F3 a person walks up the garden path into the porch and is stopped at the shut door: at z %.2f (the front at %.1f)" % [cat.z, HOUSE.z])
	caller.queue_free()
	if "--farm-shots" in args:
		await _shots_farm()
	holder.queue_free()
	await get_tree().physics_frame

	# --- W1: the field.
	holder = Node3D.new()
	holder.name = "FieldTest"
	main.add_child(holder)
	org = O_FIELD
	var field: Dictionary = BlockScene.read(FIELD_SCENE)
	_say(not field.is_empty() and str(field.get("name", "")) == "Walled Field", "W1 the block scene %s is read, its name %s" % [FIELD_SCENE, field.get("name", "?")])
	builds = _buildings(field)
	_say(builds.has("FieldBarn") and builds.size() == 1 and bool(builds["FieldBarn"].get("walk_in", false)), "W1 the one building is the field barn, walk-in: %s" % ", ".join(builds.keys()))
	_say(field.get("pavement_ring", true) == false and field.get("lamps", []).size() == 0, "W1 no pavement ring and no lamp")
	_things(field, "W1", 2)
	var squares := []
	for key in ["70,53", "73,53", "70,56", "73,56"]:
		var c: Dictionary = cells.get(key, {})
		var want := 2 if key.ends_with(",56") else 0
		if str(c.get("block", "")) == "base:walled_field" and int(c.get("turn", 0)) == want:
			squares.append(key)
	_say(squares.size() == 4, "W1 the map's four corner squares hold base:walled_field, the south two turned half round (gateways to the town): %s" % ", ".join(squares))
	var field_walls := _place(field)
	_say(no_walls or field_walls.size() == 68, "W1 the dry-stone wall pieces: %d (68 wanted: 17 a side)" % field_walls.size())
	_ground(Vector3(0, -0.5, 0), Vector3(110, 1, 110))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- W2: the field's solids.
	hits = 0
	looked = 0
	for x in [-3.5, -2.5, -1.5, 1.5, 2.5, 3.5]:                       # the field barn's front, away from its doorway
		looked += 1
		hits += 1 if _hit(FIELD_BARN + Vector3(x, 1.3, 2.0), FIELD_BARN + Vector3(x, 1.3, -1.0)) else 0
	for x in [-3.0, 0.0, 3.0]:                                        # its back
		looked += 1
		hits += 1 if _hit(FIELD_BARN + Vector3(x, 1.3, -FB_D - 2.0), FIELD_BARN + Vector3(x, 1.3, -FB_D + 1.0)) else 0
	_say(hits == looked, "W2 the field barn's front and back are solid: %d of %d places" % [hits, looked])
	_say(not _hit(FIELD_BARN + Vector3(0, 1.3, 2.0), FIELD_BARN + Vector3(0, 1.3, -1.5)), "W2 the field barn's doorway is open")
	walls_ok = _walls(field_walls, 1)
	_say(no_walls == false and walls_ok[0] >= 200 and walls_ok[0] == walls_ok[1], "W2 every piece of the field's walls is solid: %d of %d places" % [walls_ok[1], walls_ok[0]])
	_say(walls_ok[2] == 1, "W2 the field's gateway is open")
	stop = _drive(Vector3(0, 0, 52), Vector3(0, 0, -1), 100.0, Vector3(2.0, 1.5, 4.6))
	_say(stop > -FIELD + 2.3 and stop < -FIELD + 3.2, "W2 a car driven in through the gateway crosses the field and stops at the far wall: its middle at z %.2f (the wall at %.1f)" % [stop, -FIELD])

	# --- W3: a person into the field barn.
	var walker := _person(Vector3(0, 0, 48))
	reached = true
	for p in [Vector3(0, 0, 44), Vector3(0, 0, 38), Vector3(FIELD_BARN.x, 0, FIELD_BARN.z + 4.0), FIELD_BARN + Vector3(0, 0, -1.5)]:
		reached = (await _walk(walker, p, 20.0)) and reached
	var wat := walker.global_position - org
	_say(reached and wat.z < FIELD_BARN.z and wat.z > FIELD_BARN.z - FB_D, "W3 a person walks in through the gateway, across the field and into the field barn: at (%.2f, %.2f)%s" % [wat.x, wat.z, "" if reached else " (blocked)"])
	walker.queue_free()
	if "--farm-shots" in args:
		await _shots_field()

	print("FARM: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _buildings(block: Dictionary) -> Dictionary:
	var out := {}
	for b in block.get("buildings", []):
		out[str(b.get("id", ""))] = b
	return out


func _things(block: Dictionary, part: String, least: int) -> void:
	var n := 0
	for e in block.get("entities", []):
		n += 1
		if not ResourceLoader.exists("res://mods/base/props/%s.json" % str(e["id"]).get_slice(":", 1)):
			_say(false, "%s the thing %s is installed" % [part, e["id"]])
	_say(n >= least, "%s as data: %d things" % [part, n])


## Puts the block's pieces into the holder; returns [position, along, set name] for each wall piece.
func _place(block: Dictionary) -> Array:
	holder.global_position = org
	var out: Array = []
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
			out.append([node.position, (entry["basis"] as Basis).x.normalized(), "dry_wall_gateposts" if id.ends_with("Gate") else ("dry_wall_stile" if id.ends_with("Stile") else "dry_wall")])
	return out


## [places looked, places solid, gateways open] along every wall piece.
func _walls(pieces: Array, _gates: int) -> Array:
	var looked := 0
	var hits := 0
	var open := 0
	for w in pieces:
		var at: Vector3 = w[0]
		var along: Vector3 = w[1]
		var across := along.cross(Vector3.UP).normalized()
		for f in ([-2.2, 2.2] if w[2] == "dry_wall_gateposts" else [-1.5, 0.0, 1.5]):
			looked += 1
			hits += 1 if _hit(at + along * f + across * 1.5 + Vector3(0, 0.8, 0), at + along * f - across * 1.5 + Vector3(0, 0.8, 0)) else 0
		if w[2] == "dry_wall_gateposts" and not _hit(at + across * 1.5 + Vector3(0, 0.8, 0), at - across * 1.5 + Vector3(0, 0.8, 0)):
			open += 1
	return [looked, hits, open]


## Where a box of the given size, 0.1 m over the ground, moving from `from` along `dir`, first
## touches something: its middle's coordinate along the way (x or z). 99 if never.
func _drive(from: Vector3, dir: Vector3, most: float, size: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = size
	q.shape = box
	for i in int(most / 0.1):
		var p := from + dir * (0.1 * i) + Vector3(0, 0.1 + size.y / 2, 0)
		q.transform = Transform3D(Basis.IDENTITY, org + p)
		if not space.intersect_shape(q, 1).is_empty():
			return p.z if absf(dir.z) > 0.5 else p.x
	return 99.0


func _hit(a: Vector3, b: Vector3) -> bool:
	return not space.intersect_ray(PhysicsRayQueryParameters3D.create(org + a, org + b)).is_empty()


## The height of the first solid thing straight down from `top` over (x, z); -1 if none.
func _down(at: Vector3, top: float) -> float:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(org + Vector3(at.x, top, at.z), org + Vector3(at.x, -1.0, at.z)))
	return hit["position"].y - org.y if not hit.is_empty() else -1.0


func _person(at: Vector3) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 1.1 if fat else 0.35
	capsule.height = 1.8 if not fat else 2.2
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = org + at + Vector3(0, 0.95, 0)
	return body


## Walks the body towards a point (its height ignored) at 3 m/s; true if it gets within 0.3 m.
func _walk(body: CharacterBody3D, to: Vector3, seconds: float) -> bool:
	var left := seconds
	var goal := org + to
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


## Pictures of the farm: from Quarry Road (a plain grey strip here), through the yard's gateway,
## inside the barn, from the air. Of the field: from its gateway, inside the field barn, from the air.
func _shots_farm() -> void:
	var road := MeshInstance3D.new()
	var rm := BoxMesh.new()
	rm.size = Vector3(120, 0.1, 12)
	var rmat := StandardMaterial3D.new()
	rmat.albedo_color = Color(0.37, 0.36, 0.34)
	rm.material = rmat
	road.mesh = rm
	holder.add_child(road)
	road.position = Vector3(0, 0.02, -56)
	await _shots([
		["farm_01_from_quarry_road", Vector3(-40, 1.7, -58), Vector3(-5, 3.0, -28)],
		["farm_02_through_the_gateway", Vector3(YARD_GATE_X, 1.7, -50), Vector3(YARD_GATE_X, 2.5, -10)],
		["farm_03_in_the_barn", Vector3(YARD_GATE_X, 1.7, -8.5), Vector3(YARD_GATE_X - 4.0, 1.4, -2.0)],
		["farm_04_from_the_air", Vector3(40, 45, -75), Vector3(0, 0, -20)],
	])


func _shots_field() -> void:
	await _shots([
		["field_01_from_the_gateway", Vector3(0, 1.7, 49), Vector3(15, 2.0, -10)],
		["field_02_the_field_barn", Vector3(16, 1.7, -4), Vector3(22, 2.0, -16)],
		["field_03_from_the_air", Vector3(-30, 60, 80), Vector3(0, 0, 0)],
	])


func _shots(views: Array) -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var dir := ProjectSettings.globalize_path("res://.test/stone_farm")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	Rules.set_value("base:time_of_day", 13.0)
	for v in views:
		cam.look_at_from_position(org + v[1], org + v[2], Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/stone_farm/" % v[0])
	cam.queue_free()


func _say(ok: bool, what: String) -> void:
	print("FARM %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
