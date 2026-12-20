extends Node
## Development tool: the top of Stanehollow's pit (DEVLOG Windows 84, Part 2 and Part 3; Part 5,
## item 10; the PC's item 58), three block scenes written by tools/make_quarry_works.py from
## art/quarry_works.py's models.
##     -- --host --quarrygate --port=24611      mods/base/blocks/quarry_gate.tscn, [74, 54]
##     -- --host --quarrycrusher --port=24611   mods/base/blocks/quarry_crusher.tscn, [74, 53]
##     -- --host --quarryyard --port=24611      mods/base/blocks/quarry_yard.tscn, [74, 55]
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks:
##   P1 (all) the scene is read under its name; its buildings are the ones listed (and not the road,
##      the deck, the gateway, the wagons, the lorries or a fence piece); no streets and no
##      pavement ring; its things installed; the base map's square holds it;
##   P2 the gate: every fence piece solid; the gateway open between its posts; the hut's front
##      solid, its door shut; the weighbridge's deck at 0.3 m; a car driven along the haul road from
##      Pit Lane goes through the gateway and past the deck, and one driven at the fence beside it
##      is stopped there;
##      the crusher: its four legs solid, the floor over the track at 5 m, the box's four walls, the
##      roof and the hopper, the conveyor's belt at its height where the trestle carries it, the
##      loading bank's top at 1.1 m, the three wagons; a car driven up the track from the south is
##      stopped by the wagon under the chute; the fence;
##      the yard: the lorry shed's back and sides solid and its end open, a car driven in from the
##      haul road stops at its back wall; the fitting shop's front solid (both doors shut) and its
##      roof; the two lorries; the west and south fences;
##   P3 the gate: a person walks in from Pit Lane through the gateway and up onto the weighbridge,
##      and cannot walk into the hut through its shut door;
##      the crusher: a person walks in under the tower between its legs, and climbs the stair to
##      the gantry at 5 m;
##      the yard: a person walks from the haul road into the lorry shed, and cannot walk into the
##      fitting shop through its side door.
## Ends with QUARRY: PASS or FAIL. To see it fail: --quarry-fat walks a person too wide for the
## gateway, the legs and the shed (P3), --quarry-nofence leaves the fence out (P1, P2).
## --quarry-shots (with a window) saves pictures to .test/quarry_works/.

const BlockScene := preload("res://core/block_scene.gd")
const MAP := "res://mods/base/maps/region.json"
const O := Vector3(0, 600, 0)
# From tools/make_quarry_works.py and art/quarry_works.py.
const FENCE_X := -46.0
const HAUL_Z := 44.0
const GATES := Vector3(-46, 0, 44)
const GATE_GAP := 11.0
const WEIGHBRIDGE := Vector3(-24, 0, 41.5)
const WB_LEN := 16.0
const HUT := Vector3(-24, 0, 37)       # turned as it is made: the hut to the north (-z), its door at x +1.35
const HUT_DOOR_X := 1.35
const CRUSHER := Vector3(28, 0, 0)
const CR_SPAN := 8.0
const CR_FLOOR := 5.0
const CR_TOP := 14.0
const CR_BOX := 9.0
const HEAD_X0 := 4.0                   # in the crusher's metres: where the belt leaves the hopper
const HEAD_Y0 := 15.6
const HEAD_PITCH := 25.0
const TRESTLE_X := 18.0
const BANK := Vector3(-3.2, 1.1, -18.0)   # in the crusher's metres: the bank's middle x, its height, its middle z
const WAGONS := [Vector3(28, 0, 0), Vector3(28, 0, -13), Vector3(28, 0, -18.5)]
const GANTRY_Z := 5.6                  # in the crusher's metres: the stair's and gantry's line
const STAIR := [-13.5, -4.5]
const SHED := Vector3(-12, 0, -25)     # turned to face north: (at.x - x, y, at.z - z)
const SHED_W := 14.0
const SHED_D := 24.0
const WORKSHOP := Vector3(16, 0, -22)
const WS_W := 12.0
const LORRIES := [Vector3(6, 0, 6), Vector3(14, 0, 6)]
const YARD_FENCE_Z := 46.0

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D
var kind := "gate"


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--quarry-fat" in args
	var no_fence := "--quarry-nofence" in args
	kind = "crusher" if "--quarrycrusher" in args else ("yard" if "--quarryyard" in args else "gate")
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "QuarryTest"
	main.add_child(holder)
	holder.global_position = O

	# --- P1: the scene, read the city's way.
	var bname: String = {"gate": "quarry_gate", "crusher": "quarry_crusher", "yard": "quarry_yard"}[kind]
	var title: String = {"gate": "The Quarry Gate", "crusher": "The Crusher", "yard": "The Lorry Yard"}[kind]
	var square: Array = {"gate": [74, 54], "crusher": [74, 53], "yard": [74, 55]}[kind]
	var wanted: Array = {"gate": ["Hut"], "crusher": ["Crusher", "LoadingBank"], "yard": ["Shed", "Workshop"]}[kind]
	var scene := "res://mods/base/blocks/%s.tscn" % bname
	var block: Dictionary = BlockScene.read(scene)
	_say(not block.is_empty() and str(block.get("name", "")) == title, "P1 the block scene %s is read, its name %s" % [scene, block.get("name", "?")])
	var builds := {}
	for b in block.get("buildings", []):
		builds[str(b.get("id", ""))] = b
	var all_there: bool = builds.size() == wanted.size()
	for w in wanted:
		all_there = all_there and builds.has(w)
	_say(all_there, "P1 the buildings (level ground and a far box each) are %s: %s" % [", ".join(wanted), ", ".join(builds.keys())])
	_say(block.get("pavement_ring", true) == false and block.get("roads", true) == false, "P1 no streets of its own and no pavement ring")
	var things := {}
	for e in block.get("entities", []):
		things[str(e.get("id", ""))] = int(things.get(str(e.get("id", "")), 0)) + 1
		if not ResourceLoader.exists("res://mods/base/props/%s.json" % str(e["id"]).get_slice(":", 1)):
			_say(false, "P1 the thing %s is installed" % e["id"])
	_say(things.size() >= 3, "P1 as data: things %s" % things)
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var on_square := false
	for c in map.get("cells", []):
		var sq: Array = c.get("at", [])
		if sq.size() == 2 and int(sq[0]) == square[0] and int(sq[1]) == square[1]:
			on_square = str(c.get("block", "")) == "base:" + bname
	_say(on_square, "P1 the base map's square %s holds base:%s" % [square, bname])

	var fence: Array = []      # [position, along (unit)]
	for pair in BlockScene.pieces(block):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		var fenced := str(entry["path"]).begins_with("Fence/")
		if fenced and no_fence:
			node.free()
			continue
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
		if fenced:
			fence.append([node.position, (entry["basis"] as Basis).x.normalized()])
	var fence_wanted: int = {"gate": 18, "crusher": 20, "yard": 39}[kind]
	_say(no_fence or fence.size() == fence_wanted, "P1 the fence pieces: %d (%d wanted)" % [fence.size(), fence_wanted])
	_ground(Vector3(0, -0.5, 0), Vector3(130, 1, 130))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- P2: solids. The fence first (all three).
	var hits := 0
	var looked := 0
	for f in fence:
		var at: Vector3 = f[0]
		var along: Vector3 = f[1]
		var across := along.cross(Vector3.UP).normalized()
		for u in [-1.8, 0.0, 1.8]:
			looked += 1
			hits += 1 if _hit(at + along * u + across * 1.5 + Vector3(0, 1.0, 0), at + along * u - across * 1.5 + Vector3(0, 1.0, 0)) else 0
	_say(looked >= fence_wanted * 3 and hits == looked, "P2 every piece of the fence is solid: %d of %d places" % [hits, looked])

	if kind == "gate":
		var gap_open := true
		for dz in [-4.0, -2.0, 0.0, 2.0, 4.0]:
			gap_open = gap_open and not _hit(GATES + Vector3(-3, 1.2, dz), GATES + Vector3(3, 1.2, dz))
		var posts := _hit(GATES + Vector3(-3, 1.2, -GATE_GAP / 2 - 0.3), GATES + Vector3(3, 1.2, -GATE_GAP / 2 - 0.3)) and _hit(GATES + Vector3(-3, 1.2, GATE_GAP / 2 + 0.3), GATES + Vector3(3, 1.2, GATE_GAP / 2 + 0.3))
		_say(gap_open and posts, "P2 the gateway is open between its posts (both posts solid: %s)" % posts)
		hits = 0
		looked = 0
		for x in [-1.8, -1.0, -0.6, 0.2, 1.35, 1.8]:                        # the hut's front, window and door among them
			looked += 1
			hits += 1 if _hit(HUT + Vector3(x, 1.4, 2.0), HUT + Vector3(x, 1.4, -1.5)) else 0
		_say(hits == looked, "P2 the hut's front is solid, its window glazed and its door shut: %d of %d places" % [hits, looked])
		var deck := _down(WEIGHBRIDGE + Vector3(3, 0, 0), 5.0)
		_say(absf(deck - 0.3) < 0.05, "P2 the weighbridge's deck is solid at %.2f m (0.30 wanted)" % deck)
		var out := _drive(Vector3(-62, 0, HAUL_Z + 2.6), Vector3(1, 0, 0), 110.0, Vector3(2.0, 1.5, 4.6))
		_say(out > 98.0, "P2 a car driven along the haul road's outbound lane from Pit Lane goes through the gateway and past the deck (stopped at %s)" % ("nothing" if out > 98.0 else "x %.2f" % out))
		var stop := _drive(Vector3(-62, 0, 0), Vector3(1, 0, 0), 30.0, Vector3(4.6, 1.5, 2.0))
		_say(stop > FENCE_X - 2.6 and stop < FENCE_X - 2.2, "P2 a car driven at the fence beside the gateway stops there: its middle at x %.2f (the fence at %.1f)" % [stop, FENCE_X])
	elif kind == "crusher":
		var half := CR_SPAN / 2
		hits = 0
		looked = 0
		for sx in [-1.0, 1.0]:
			for sz in [-1.0, 1.0]:
				looked += 1
				hits += 1 if _hit(CRUSHER + Vector3(sx * half, 2.0, sz * half + 2.0), CRUSHER + Vector3(sx * half, 2.0, sz * half - 2.0)) else 0
		_say(hits == looked, "P2 the crusher's four legs are solid: %d of %d" % [hits, looked])
		var ceiling := _up(CRUSHER + Vector3(-2.0, 0.5, 2.0), 12.0)
		_say(absf(ceiling - CR_FLOOR) < 0.1, "P2 the floor over the track is solid at %.2f m (%.1f wanted)" % [ceiling, CR_FLOOR])
		hits = 0
		looked = 0
		var b := CR_BOX / 2
		for y in [7.0, 12.0]:
			for u in [-3.0, 0.0, 3.0]:
				for d in [[Vector3(u, y, b + 2), Vector3(u, y, b - 1)], [Vector3(u, y, -b - 2), Vector3(u, y, -b + 1)], [Vector3(b + 2, y, u), Vector3(b - 1, y, u)], [Vector3(-b - 2, y, u), Vector3(-b + 1, y, u)]]:
					looked += 1
					hits += 1 if _hit(CRUSHER + d[0], CRUSHER + d[1]) else 0
		_say(hits == looked, "P2 the tower's four corrugated walls are solid: %d of %d places" % [hits, looked])
		var roof := _down(CRUSHER + Vector3(-3.5, 0, -3.5), 30.0)
		var hopper := _down(CRUSHER + Vector3(0, 0, 1.8), 30.0)
		_say(absf(roof - (CR_TOP + 0.3)) < 0.1 and hopper > CR_TOP + 1.0, "P2 the roof at %.2f m (%.1f wanted) and the hopper on it, its side at %.2f m" % [roof, CR_TOP + 0.3, hopper])
		var belt_want := HEAD_Y0 - (TRESTLE_X - HEAD_X0) * tan(deg_to_rad(HEAD_PITCH)) + 0.06 / cos(deg_to_rad(HEAD_PITCH))
		var belt := _down(CRUSHER + Vector3(TRESTLE_X, 0, 0), 30.0)
		_say(absf(belt - belt_want) < 0.15, "P2 the conveyor's belt is solid where the trestle carries it: at %.2f m (%.2f wanted)" % [belt, belt_want])
		var bank := _down(CRUSHER + Vector3(BANK.x, 0, BANK.z), 5.0)
		_say(absf(bank - BANK.y) < 0.05, "P2 the loading bank's top is at %.2f m (%.1f wanted)" % [bank, BANK.y])
		hits = 0
		for w: Vector3 in WAGONS:
			hits += 1 if _hit(w + Vector3(-3, 1.5, 0), w + Vector3(3, 1.5, 0)) else 0
		_say(hits == WAGONS.size(), "P2 the three wagons are solid: %d of %d" % [hits, WAGONS.size()])
		var stop := _drive(CRUSHER + Vector3(0, 0, 40), Vector3(0, 0, -1), 40.0, Vector3(1.6, 1.4, 3.0))
		var want: float = WAGONS[0].z + 2.3 + 1.5
		_say(absf(stop - want) < 0.4, "P2 a car driven up the track from the south passes between the legs to the wagon under the chute: stopped at z %.2f (%.2f wanted)" % [stop, want])
	else:
		hits = 0
		looked = 0
		for x in [-5.0, 0.0, 5.0]:                                            # the back wall (in the shed's metres, z -24)
			looked += 1
			hits += 1 if _hit(_in(SHED, Vector3(x, 2.0, -SHED_D - 2.0)), _in(SHED, Vector3(x, 2.0, -SHED_D + 1.0))) else 0
		for side in [-1.0, 1.0]:
			for z in [-3.0, -12.0, -21.0]:
				looked += 1
				hits += 1 if _hit(_in(SHED, Vector3(side * (SHED_W / 2 + 2.0), 2.0, z)), _in(SHED, Vector3(side * (SHED_W / 2 - 1.0), 2.0, z))) else 0
		_say(hits == looked, "P2 the lorry shed's back and sides are solid: %d of %d places" % [hits, looked])
		var open := not _hit(_in(SHED, Vector3(-2.0, 2.0, 3.0)), _in(SHED, Vector3(-2.0, 2.0, -3.0)))
		var roof := _down(_in(SHED, Vector3(0, 0, -12.0)), 30.0)
		_say(open and roof > 8.0, "P2 the shed's end is open, its roof's ridge at %.2f m" % roof)
		var stop := _drive(Vector3(SHED.x - 2.0, 0, -60), Vector3(0, 0, 1), 60.0, Vector3(2.0, 1.5, 4.6))
		var want := SHED.z + SHED_D - 0.12 - 2.3
		_say(absf(stop - want) < 0.3, "P2 a car driven in from the haul road stops at the shed's back wall: its middle at z %.2f (%.2f wanted)" % [stop, want])
		hits = 0
		looked = 0
		for x in [-5.0, -2.0, 0.0, 2.5, 3.5, 5.0]:                            # the shop's front, the roller door (x -2) and side door (x 3.5) among them
			looked += 1
			hits += 1 if _hit(_in(WORKSHOP, Vector3(x, 1.5, 2.0)), _in(WORKSHOP, Vector3(x, 1.5, -1.0))) else 0
		var shop_roof := _down(_in(WORKSHOP, Vector3(0, 0, -4.0)), 30.0)
		_say(hits == looked and shop_roof > 5.0, "P2 the fitting shop's front is solid, both doors shut (%d of %d places), its roof's ridge at %.2f m" % [hits, looked, shop_roof])
		hits = 0
		for l: Vector3 in LORRIES:
			hits += 1 if _hit(l + Vector3(-3, 1.5, 0), l + Vector3(3, 1.5, 0)) else 0
		_say(hits == LORRIES.size(), "P2 the two lorries are solid: %d of %d" % [hits, LORRIES.size()])

	# --- P3: a person.
	if kind == "gate":
		var walker := _person(Vector3(-60, 0, HAUL_Z))
		var reached := true
		for p in [Vector3(-50, 0, HAUL_Z), Vector3(-40, 0, HAUL_Z), Vector3(-36, 0, WEIGHBRIDGE.z), Vector3(WEIGHBRIDGE.x, 0, WEIGHBRIDGE.z)]:
			reached = (await _walk(walker, p, 8.0)) and reached
		var at := walker.global_position - O
		_say(reached and absf(at.y - 0.9 - 0.3) < 0.15, "P3 a person walks in from Pit Lane through the gateway and up onto the weighbridge: at (%.2f, %.2f), feet at %.2f m%s" % [at.x, at.z, at.y - 0.9, "" if reached else " (blocked)"])
		walker.queue_free()
		var knocker := _person(HUT + Vector3(HUT_DOOR_X, 0, 2.5))
		await _walk(knocker, HUT + Vector3(HUT_DOOR_X, 0, -2.0), 4.0)
		var kat := knocker.global_position - O
		_say(kat.z > HUT.z and kat.z < HUT.z + 0.7, "P3 nobody walks into the hut through its shut door: stopped at z %.2f (its front at %.1f)" % [kat.z, HUT.z])
		knocker.queue_free()
	elif kind == "crusher":
		var walker := _person(CRUSHER + Vector3(-12, 0, 0))
		var under := await _walk(walker, CRUSHER + Vector3(-2.5, 0, 0), 8.0)
		var at := walker.global_position - O
		_say(under, "P3 a person walks in under the tower between its legs: at (%.2f, %.2f)%s" % [at.x, at.z, "" if under else " (blocked)"])
		walker.queue_free()
		var climber := _person(CRUSHER + Vector3(STAIR[0] - 2.0, 0, GANTRY_Z))
		var up := true
		for p in [CRUSHER + Vector3(STAIR[0] + 0.5, 0, GANTRY_Z), CRUSHER + Vector3(STAIR[1] + 0.3, 0, GANTRY_Z), CRUSHER + Vector3(2.0, 0, GANTRY_Z)]:
			up = (await _walk(climber, p, 10.0)) and up
		var cat := climber.global_position - O
		_say(up and absf(cat.y - 0.9 - CR_FLOOR) < 0.2, "P3 a person climbs the stair to the gantry: at (%.2f, %.2f), feet at %.2f m (%.1f wanted)%s" % [cat.x, cat.z, cat.y - 0.9, CR_FLOOR, "" if up else " (blocked)"])
		climber.queue_free()
	else:
		var walker := _person(Vector3(SHED.x - 3.0, 0, -58))
		var reached := true
		for p in [Vector3(SHED.x - 3.0, 0, -30), _in(SHED, Vector3(3.0, 0, -12.0))]:
			reached = (await _walk(walker, p, 12.0)) and reached
		var at := walker.global_position - O
		_say(reached, "P3 a person walks from the haul road into the lorry shed: at (%.2f, %.2f)%s" % [at.x, at.z, "" if reached else " (blocked)"])
		walker.queue_free()
		var knocker := _person(_in(WORKSHOP, Vector3(3.5, 0, 2.5)))
		await _walk(knocker, _in(WORKSHOP, Vector3(3.5, 0, -2.0)), 4.0)
		var kat := knocker.global_position - O
		_say(kat.z < WORKSHOP.z - 0.0 and kat.z > WORKSHOP.z - 0.7, "P3 nobody walks into the fitting shop through its side door: stopped at z %.2f (its front at %.1f)" % [kat.z, WORKSHOP.z])
		knocker.queue_free()

	if "--quarry-shots" in args:
		await _shots()
	print("QUARRY: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## A point in a building's own metres, in the block's, for one turned to face north.
func _in(at: Vector3, local: Vector3) -> Vector3:
	return Vector3(at.x - local.x, local.y, at.z - local.z)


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
	capsule.radius = 7.0 if fat else 0.35
	capsule.height = 1.8 if not fat else 14.0
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = O + at + Vector3(0, 0.95 if not fat else 7.05, 0)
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
	mat.albedo_color = Color(0.42, 0.41, 0.37)
	bm.material = mat
	mesh.mesh = bm
	body.add_child(mesh)
	holder.add_child(body)
	body.position = centre


## Pictures from the way in and from the air (the town's streets and the pit are the map's to draw).
func _shots() -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var dir := ProjectSettings.globalize_path("res://.test/quarry_works")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	var views := []
	if kind == "gate":
		views = [["gate_01_from_pit_lane", Vector3(-70, 1.7, 47), Vector3(-30, 2.0, 40)],
			["gate_02_the_weighbridge", Vector3(-8, 3.0, 50), Vector3(-26, 1.0, 38)],
			["gate_05_from_the_air", Vector3(-80, 45, 85), Vector3(-20, 0, 30)]]
	elif kind == "crusher":
		views = [["crusher_01_from_the_fence", Vector3(-20, 1.7, 30), Vector3(26, 7.0, 0)],
			["crusher_02_under_the_tower", Vector3(20, 1.7, -2), Vector3(32, 2.5, 0)],
			["crusher_03_the_bank", Vector3(12, 2.0, -34), Vector3(28, 1.5, -12)],
			["crusher_05_from_the_air", Vector3(-30, 40, 55), Vector3(30, 5, 0)],
			["crusher_06_jaw_at_rest", Vector3(29.2, 2.4, 6.0), Vector3(28, 4.0, 0.2), "rest"],     # (the PC's item 73: quarry_jaw, quarry_flywheel, by hand)
			["crusher_07_jaw_moved", Vector3(29.2, 2.4, 6.0), Vector3(28, 4.0, 0.2), "moved"],
			["crusher_08_belt_at_rest", Vector3(41, 15.5, 3.0), Vector3(43, 10.6, 0), "rest"],      # (quarry_belt and its rollers)
			["crusher_09_belt_moved", Vector3(41, 15.5, 3.0), Vector3(43, 10.6, 0), "moved"]]
	else:
		views = [["yard_01_from_the_haul_road", Vector3(-30, 1.7, -55), Vector3(0, 3.0, -20)],
			["yard_02_in_the_shed", Vector3(-12, 1.7, -27), Vector3(-12, 2.0, -2)],
			["yard_05_from_the_air", Vector3(-60, 45, -70), Vector3(0, 0, -5)]]
	for v in views:
		Rules.set_value("base:time_of_day", 13.0)
		if v.size() > 3:                     # (the PC's item 73: the moving parts at rest or moved by hand, tools/quarry_parts_pose.gd)
			var posed: int = load("res://tools/quarry_parts_pose.gd").pose(get_tree(), holder, v[3] == "moved")
			_say(posed > 0, "%d moving parts posed %s for %s" % [posed, v[3], v[0]])
		cam.look_at_from_position(O + v[1], O + v[2], Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/quarry_works/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("QUARRY %s %s: %s" % [kind.to_upper(), "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
