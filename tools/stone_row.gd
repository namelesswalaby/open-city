extends Node
## Development tool: Stanehollow's terraced rows (DEVLOG Windows 84, Part 3 and Part 5 item 3; the
## PC's item 51), mods/base/blocks/stone_row.tscn, written by tools/make_stone_row.py from
## art/stone_row.py's models, the pub's cottage and the dry-stone wall's sets.
##     -- --host --stonerow --port=24601
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the
## city on a patch of ground of its own, and checks:
##   R1 the scene is read, called Stone Row; its buildings are the twelve cottages (the third
##      walked into), not the sheds, the washing lines or a wall piece; no pavement ring, no streets
##      of its own, no lamp; its things installed; the base map holds it on all seven squares, each
##      turned so that the side the cottages front (the block's north) lies on one of the town's
##      two streets; and the city as loaded has those seven squares so;
##   R2 the shut cottages' fronts solid, their doors shut; the open cottage's door open, its front
##      either side solid, its ceiling, its range and table, its back door shut; every shed's front;
##      every wall piece solid, both gateways open;
##   R3 a person walks from the street through the open cottage's door to its table, and is
##      stopped at a shut cottage's door; a person walks down the ginnel, round the back wall and in
##      through the west row's gateway to the washing line in that yard.
## Ends with ROW: PASS or FAIL. To see it fail: --row-fat walks a person too wide for the doors and
## gateway (R3), --row-nowalls leaves the dry-stone walls out (R1, R2), --row-turn reads the map's
## turns as if every square had none (R1). --row-shots (with a window) saves pictures to
## .test/stone_row/.

const BlockScene := preload("res://core/block_scene.gd")
const WallWalk := preload("res://tools/wall_walk.gd")
const MAP := "res://mods/base/maps/region.json"
const O := Vector3(0, 600, 0)
# From tools/make_stone_row.py and art/stone_row.py. Every cottage is turned to face north: a point
# (x, y, z) in a model's own metres is (at.x - x, y, at.z - z) in the block.
const FRONT_Z := -34.0
const COTTAGE_X := [-34.0, -28.0, -22.0, -16.0, -10.0, -4.0, 4.0, 10.0, 16.0, 22.0, 28.0, 34.0]
const OPEN := 2                          # Cottage3
const DOOR_X := -1.4                     # a cottage's door, in its own metres
const COT_UP := 2.6
const RANGE := Vector3(2.15, 0, -3.25)   # in the cottage's own metres; 0.7 deep, 1.0 high
const TABLE := Vector3(-0.6, 0, -3.6)    # 1.4 long, 0.8 high, 0.9 deep
const BACK_DOOR_X := 0.8
const GATES := [-19.5, 19.5]
const BACK_WALL_Z := -17.5
const PRIVY_Z := -19.9
const SHEDS := 12
const WALLS := 26
const SQUARES := {Vector2i(70, 54): 2, Vector2i(73, 54): 2, Vector2i(73, 55): 0, Vector2i(71, 53): 1,
	Vector2i(72, 53): 3, Vector2i(71, 56): 1, Vector2i(72, 56): 3}
const STREETS := ["quarry_town_street_ew", "quarry_town_street_ns"]

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--row-fat" in args
	var no_walls := "--row-nowalls" in args
	var no_turn := "--row-turn" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "StoneRowTest"
	main.add_child(holder)
	holder.global_position = O

	# --- R1: the scene, read the city's way.
	var scene := "res://mods/base/blocks/stone_row.tscn"
	var block: Dictionary = BlockScene.read(scene)
	_say(not block.is_empty() and str(block.get("name", "")) == "Stone Row", "R1 the block scene %s is read, its name %s" % [scene, block.get("name", "?")])
	var builds := {}
	for b in block.get("buildings", []):
		builds[str(b.get("id", ""))] = b
	var all_there := builds.size() == 12
	for n in 12:
		all_there = all_there and builds.has("Cottage%d" % (n + 1))
	_say(all_there, "R1 the buildings (level ground and a far box each) are the twelve cottages: %s" % ", ".join(builds.keys()))
	_say(builds.has("Cottage3") and bool(builds["Cottage3"].get("walk_in", false)), "R1 the third cottage is walked into")
	_say(block.get("pavement_ring", true) == false and block.get("roads", true) == false, "R1 no pavement ring and no streets of its own (the town is a cross and a ring)")
	_say(block.get("lamps", []).size() == 1 and float(block.get("lamps", [[0, 0]])[0][1]) < -30.0, "R1 one lamp, before the cottages by the street (item 217): %s" % str(block.get("lamps", [])))
	var things := {}
	for e in block.get("entities", []):
		things[str(e.get("id", ""))] = int(things.get(str(e.get("id", "")), 0)) + 1
		if not ResourceLoader.exists("res://mods/base/props/%s.json" % str(e["id"]).get_slice(":", 1)):
			_say(false, "R1 the thing %s is installed" % e["id"])
	_say(things.has("base:bench") and things.has("base:crate"), "R1 as data: things %s" % things)

	# The map: each square holds it, turned so its north side is on a town street.
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var street_runs: Array = []
	for way in map.get("ways", []):
		if str(way.get("name", "")) in STREETS:
			street_runs.append(way["run"])
	var notes: Array = []
	var squares_ok := street_runs.size() == 2
	var seen := 0
	for c in map.get("cells", []):
		var sq: Array = c.get("at", [])
		if sq.size() != 2 or str(c.get("block", "")) != "base:stone_row":
			continue
		var k := Vector2i(int(sq[0]), int(sq[1]))
		seen += 1
		var turn := 0 if no_turn else int(c.get("turn", 0))
		var facing: Vector2 = [Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)][posmod(turn, 4)]   # each quarter turn takes north to east
		var edge := Vector2(k.x * 100.0, k.y * 100.0) + facing * 50.0                                       # the middle of the side the cottages front
		var on := _on_runs(edge, street_runs)
		squares_ok = squares_ok and SQUARES.has(k) and on
		notes.append("%s turn %d %s" % [[k.x, k.y], turn, "on a street" if on else "faces no street (%.0f, %.0f)" % [edge.x, edge.y]])
	_say(squares_ok and seen == SQUARES.size(), "R1 the base map holds base:stone_row on %d squares (%d wanted), each fronting a town street: %s" % [seen, SQUARES.size(), "; ".join(notes)])
	var city: Node = main.get("city")
	if city != null and city.get("cells") is Dictionary and (city.cells as Dictionary).has(Vector2i(71, 53)):
		var live_ok := true
		for k: Vector2i in SQUARES:
			var cell = city.cells.get(k)
			live_ok = live_ok and cell != null and str(cell["block_id"]) == "base:stone_row" and int(cell["turn"]) == SQUARES[k]
		_say(live_ok, "R1 the city as loaded has stone_row on the seven squares with their turns")
	else:
		print("ROW note: the city loaded is not base:region; the live squares were not looked at")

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
			wall_pieces.append([node.position, (entry["basis"] as Basis).x.normalized(), "dry_wall_gateposts" if str(entry["id"]).ends_with("Gate") else "dry_wall"])
	_say(wall_pieces.size() == WALLS, "R1 the dry-stone wall pieces: %d (%d wanted)" % [wall_pieces.size(), WALLS])
	_ground(Vector3(0, -0.5, 0), Vector3(110, 1, 110))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- R2: solids.
	var hits := 0
	var looked := 0
	for n in 12:
		if n == OPEN:
			continue
		var at := Vector3(COTTAGE_X[n], 0, FRONT_Z)
		for x in [-2.5, DOOR_X, 0.0, 1.3, 2.5]:
			looked += 1
			hits += 1 if _hit_in(at, Vector3(x, 1.3, 2.0), Vector3(x, 1.3, -1.0)) else 0
	_say(hits == looked, "R2 the eleven shut cottages' fronts are solid, their doors shut: %d of %d places" % [hits, looked])
	var oc := Vector3(COTTAGE_X[OPEN], 0, FRONT_Z)
	_say(not _hit_in(oc, Vector3(DOOR_X, 1.0, 2.0), Vector3(DOOR_X, 1.0, -1.5)), "R2 the open cottage's door is open")
	hits = 0
	looked = 0
	for x in [-2.5, 0.0, 1.3, 2.5]:
		looked += 1
		hits += 1 if _hit_in(oc, Vector3(x, 1.3, 2.0), Vector3(x, 1.3, -1.0)) else 0
	for x in [BACK_DOOR_X, -2.0, 2.0]:                                  # its back, the back door shut
		looked += 1
		hits += 1 if _hit_in(oc, Vector3(x, 1.0, -8.5), Vector3(x, 1.0, -5.5)) else 0
	_say(hits == looked, "R2 the open cottage's front either side of the door and its back (the back door shut) are solid: %d of %d places" % [hits, looked])
	var ceiling := _up(_in(oc, Vector3(0.0, 0.5, -2.0)), 10.0)
	var range_face := _hit_at(_in(oc, Vector3(0.0, 0.5, RANGE.z)), _in(oc, Vector3(2.8, 0.5, RANGE.z)))
	var range_want := oc.x - (RANGE.x - 0.37)
	var table_top := _down(_in(oc, TABLE), 2.0)
	_say(absf(ceiling - COT_UP) < 0.1 and absf(range_face.x - range_want) < 0.1 and absf(table_top - 0.8) < 0.05,
		"R2 inside: the ceiling at %.2f m (%.1f wanted), the range's face at x %.2f (%.2f wanted), the table's top at %.2f m (0.8 wanted)" % [ceiling, COT_UP, range_face.x, range_want, table_top])
	hits = 0
	looked = 0
	for n in 12:
		var r := 0 if n < 6 else 1
		var p := n % 6
		var west := -37.0 + 38.0 * r + 12.0 * int(p / 2)
		var x := west + 1.6 if p % 2 == 0 else west + 12.0 - 1.6
		looked += 1
		hits += 1 if _hit(Vector3(x, 1.0, PRIVY_Z - 2.0), Vector3(x, 1.0, PRIVY_Z + 0.5)) else 0
	_say(hits == looked and looked == SHEDS, "R2 every shed's front is solid (doors shut): %d of %d" % [hits, looked])
	hits = 0
	looked = 0
	var gates_open := 0
	for w in wall_pieces:
		var at: Vector3 = w[0]
		var along: Vector3 = w[1]
		var across := along.cross(Vector3.UP).normalized()
		for f in ([-2.2, 2.2] if w[2] == "dry_wall_gateposts" else [-1.5, 0.0, 1.5]):
			looked += 1
			hits += 1 if _hit(at + along * f + across * 1.5 + Vector3(0, 0.8, 0), at + along * f - across * 1.5 + Vector3(0, 0.8, 0)) else 0
		if w[2] == "dry_wall_gateposts" and not _hit(at + across * 1.5 + Vector3(0, 0.8, 0), at - across * 1.5 + Vector3(0, 0.8, 0)):
			gates_open += 1
	_say(looked >= WALLS * 3 - 2 and hits == looked, "R2 every piece of the dry-stone walls is solid: %d of %d places" % [hits, looked])
	_say(gates_open == 2, "R2 both rows' gateways are open: %d of 2" % gates_open)

	# --- R3: people.
	var person := _person(_in(oc, Vector3(DOOR_X, 0, 6.0)))
	var reached := true
	var through := false
	for p in [_in(oc, Vector3(DOOR_X, 0, 1.0)), _in(oc, Vector3(DOOR_X, 0, -1.5)), _in(oc, Vector3(TABLE.x - 0.2, 0, TABLE.z + 1.1))]:
		reached = (await _walk(person, p, 8.0)) and reached
		var local := oc - (person.global_position - O)
		if local.z < -0.6 and absf(local.x - DOOR_X) < 1.0:
			through = true
	var at := person.global_position - O
	_say(reached and through and absf(at.y - 0.9) < 0.15, "R3 a person walks in from the street through the open cottage's door to its table: at (%.2f, %.2f), feet at %.2f m%s" % [at.x, at.z, at.y - 0.9, "" if reached else " (blocked)"])
	person.queue_free()
	var shut := Vector3(COTTAGE_X[3], 0, FRONT_Z)
	var knocker := _person(_in(shut, Vector3(DOOR_X, 0, 3.0)))
	await _walk(knocker, _in(shut, Vector3(DOOR_X, 0, -3.0)), 4.0)
	var kat := knocker.global_position - O
	_say(kat.z < FRONT_Z + 0.1 and kat.z > FRONT_Z - 0.6, "R3 nobody walks into a shut cottage through its door: stopped at z %.2f (its front at %.1f)" % [kat.z, FRONT_Z])
	knocker.queue_free()
	var rambler := _person(Vector3(0, 0, -46))
	reached = true
	for p in [Vector3(0, 0, -36), Vector3(0, 0, -26), Vector3(0, 0, -14.5), Vector3(GATES[0], 0, -14.5), Vector3(GATES[0], 0, -19.0), Vector3(-19.0, 0, -22.0)]:
		reached = (await _walk(rambler, p, 10.0)) and reached
	var rat := rambler.global_position - O
	var in_yard := rat.z < BACK_WALL_Z - 0.5 and rat.z > -27.5 and rat.x > -25.0 and rat.x < -13.0
	_say(reached and in_yard, "R3 a person walks down the ginnel, round the back wall and in through the gateway to the washing in the yard: at (%.2f, %.2f)%s" % [rat.x, rat.z, "" if reached else " (blocked)"])
	rambler.queue_free()

	# --- R4: the player's own body against every wall of the open cottage, inside and out (item 218).
	await _walls_walked(oc, "--row-wallsonly" in args)
	if "--row-live" in args:
		await _live_walls("--row-wallsonly" in args)

	if "--row-shots" in args:
		await _shots()
	print("ROW: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## R4 (item 218; walaby and a playtester, 2026-12-07: "I got stuck in the wall"): the host's own
## player against every wall of the open cottage, inside and out (tools/wall_walk.gd). Its gables
## meet its neighbours', so only the front and back are walked outside.
func _walls_walked(oc: Vector3, verbose: bool) -> void:
	var me: Node3D = main.local_player()
	if me == null:
		_say(false, "R4 there is a local player to walk the walls with")
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var walk = WallWalk.new()
	walk.verbose = verbose
	var xf := Transform3D(Basis(Vector3.UP, PI), O + oc)
	if "--row-trap" in OS.get_cmdline_user_args():          # (to see R4 fail: a solid bar across the room 0.9 m off the back wall, a trap a body walks into and cannot leave)
		var trap := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bx := BoxShape3D.new()
		bx.size = Vector3(4.0, 2.0, 0.1)
		cs.shape = bx
		trap.add_child(cs)
		holder.add_child(trap)
		trap.global_transform = xf * Transform3D(Basis(), Vector3(0, 1.0, -5.1))
	var r: Dictionary = await walk.run(self, me, xf, {"w": -3.0, "e": 3.0, "n": -6.5, "s": 0.0, "t": 0.5,
		"outside": ["front", "back"], "doors": [["front", DOOR_X, 1.0]], "drop": 0.7,
		"keep_out": [Rect2(TABLE.x - 0.7, TABLE.z - 0.45, 1.4, 0.9), Rect2(1.8, RANGE.z - 1.1, 0.7, 2.2), Rect2(2.6, -9.5, 1.0, 3.0), Rect2(-3.6, -9.5, 1.0, 3.0),
			Rect2(DOOR_X - 0.5, -1.5, 0.1, 1.0)]})
	_say(r["stuck"].is_empty() and r["pushes"] > 30, "R4 the player walks into each of the open cottage's walls, inside and out, and away again: %d of %d places stuck%s" % [r["stuck"].size(), r["pushes"], (": " + "; ".join(r["stuck"].slice(0, 6))) if not r["stuck"].is_empty() else ""])
	_say(r["risen"].is_empty(), "R4 walking into a wall never lifts the player off the floor: %d places%s" % [r["risen"].size(), (": " + "; ".join(r["risen"].slice(0, 6))) if not r["risen"].is_empty() else ""])
	_say(r["wedged"].is_empty() and r["drops"] > 10, "R4 let fall by every wall inside, the player comes to rest standing, never held up in a gap narrower than itself: %d of %d held%s" % [r["wedged"].size(), r["drops"], (": " + "; ".join(r["wedged"].slice(0, 6))) if not r["wedged"].is_empty() else ""])
	_say(r["stalls"].is_empty() and r["hugs"] >= 5, "R4 the player walks along each wall's face, inside and out, leaning into it, without being held: %d of %d stalled%s" % [r["stalls"].size(), r["hugs"], (": " + "; ".join(r["stalls"])) if not r["stalls"].is_empty() else ""])

## The same walk on the city as loaded (--row-live, base:region): the open cottage on each of the
## seven squares and the pub at [71, 54], on the town's own ground.
func _live_walls(verbose: bool) -> void:
	var me: Node3D = main.local_player()
	var city: Node = main.get("city")
	if me == null or city == null:
		_say(false, "R5 a player and a city to walk the live walls in")
		return
	var walk = WallWalk.new()
	walk.verbose = verbose
	var places: Array = []
	for k: Vector2i in SQUARES:
		places.append([k, "Cottage3"])
	places.append([Vector2i(71, 54), "Pub"])
	var all_stuck := 0
	var all_stalls := 0
	var notes: Array = []
	for pl in places:
		var k: Vector2i = pl[0]
		var centre := Vector3(k.x * 100.0, 0, k.y * 100.0)
		me.global_position = main.ground(centre) + Vector3.UP * 1.0
		var t := 0.0
		while t < 30.0 and not city.is_loaded(k):
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
		for i in 30:
			await get_tree().physics_frame
		var node: Node3D = null
		for n in get_tree().get_nodes_in_group("scene_pieces"):
			if n is Node3D and str(n.name).begins_with(pl[1]) and Vector2((n as Node3D).global_position.x - centre.x, (n as Node3D).global_position.z - centre.z).length() < 70.0:
				node = n
		if node == null:
			_say(false, "R5 the live %s on %s is found" % [pl[1], k])
			continue
		var room := {"w": -3.0, "e": 3.0, "n": -6.5, "s": 0.0, "t": 0.5, "outside": ["front", "back"], "doors": [["front", DOOR_X, 1.0]],
			"keep_out": [Rect2(TABLE.x - 0.7, TABLE.z - 0.45, 1.4, 0.9), Rect2(1.8, RANGE.z - 1.1, 0.7, 2.2), Rect2(2.6, -9.5, 1.0, 3.0), Rect2(-3.6, -9.5, 1.0, 3.0)]}
		if pl[1] == "Pub":
			room = {"w": -7.5, "e": 7.5, "n": -8.0, "s": 0.0, "t": 0.5, "doors": [["front", -2.5, 1.3]],
				"keep_out": [Rect2(-0.5, -7.5, 7.0, 1.25), Rect2(-7.0, -5.2, 0.6, 2.4)]}
		var r: Dictionary = await walk.run(self, me, node.global_transform.orthonormalized(), room)
		all_stuck += r["stuck"].size()
		all_stalls += r["stalls"].size()
		notes.append("%s %s: %d of %d stuck, %d of %d hugs stalled%s" % [pl[1], k, r["stuck"].size(), r["pushes"], r["stalls"].size(), r["hugs"],
			(" (" + "; ".join(r["stuck"].slice(0, 4) + r["stalls"].slice(0, 4)) + ")") if r["stuck"].size() + r["stalls"].size() > 0 else ""])
	_say(all_stuck == 0 and all_stalls == 0, "R5 on the town's own ground: %s" % "; ".join(notes))


## True if a point lies on one of the runs (within 1 m of a stretch).
func _on_runs(p: Vector2, runs: Array) -> bool:
	for run in runs:
		for i in run.size() - 1:
			var a := Vector2(float(run[i][0]), float(run[i][1]))
			var b := Vector2(float(run[i + 1][0]), float(run[i + 1][1]))
			var t := clampf((p - a).dot(b - a) / maxf((b - a).length_squared(), 0.001), 0.0, 1.0)
			if p.distance_to(a + (b - a) * t) < 1.0:
				return true
	return false


## A point in a building's own metres, in the block's (every cottage here is turned to face north).
func _in(at: Vector3, local: Vector3) -> Vector3:
	return Vector3(at.x - local.x, local.y, at.z - local.z)


func _hit_in(at: Vector3, a: Vector3, b: Vector3) -> bool:
	return _hit(_in(at, a), _in(at, b))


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


## Pictures from the street, in the open cottage, in a yard and from the air. The street past the
## block's north side is laid as a plain grey strip (the town's chips are the ways' to draw).
func _shots() -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var road := MeshInstance3D.new()
	var rm := BoxMesh.new()
	rm.size = Vector3(130, 0.1, 14)
	var rmat := StandardMaterial3D.new()
	rmat.albedo_color = Color(0.37, 0.36, 0.34)
	rm.material = rmat
	road.mesh = rm
	holder.add_child(road)
	road.position = Vector3(0, 0.02, -50)
	var dir := ProjectSettings.globalize_path("res://.test/stone_row")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	var oc := Vector3(COTTAGE_X[OPEN], 0, FRONT_Z)
	var views := [
		["row_01_from_the_street", Vector3(-6, 1.7, -50), Vector3(-26, 3.0, -32)],
		["row_02_along_the_row", Vector3(-44, 1.7, -42), Vector3(10, 3.0, -33)],
		["row_03_in_the_open_cottage", _in(oc, Vector3(-1.2, 1.6, -0.9)), _in(oc, Vector3(1.6, 0.9, -4.0))],
		["row_04_a_back_yard", Vector3(-19.5, 2.0, -12.0), Vector3(-19.0, 1.5, -26.0)],
		["row_05_from_the_air", Vector3(-45, 40, -80), Vector3(0, 0, -24)],
	]
	for v in views:
		Rules.set_value("base:time_of_day", 13.0)
		cam.look_at_from_position(O + v[1], O + v[2], Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/stone_row/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("ROW %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
