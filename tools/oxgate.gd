extends Node
## Check: Oxgate, the market town (the PC's item 274), mods/base/blocks/oxgate_*.tscn, written by
## tools/make_oxgate.py from art/oxgate.py's kit, each building's wear chosen in
## mods/base/districts/farm_town.json ("buildings").
##     -- --host --oxgate --map=base:region --port=24601
## Reads each block scene the city's way (core/block_scene.gd), stands oxgate_row_b's pieces high
## over the city on a patch of ground of its own, and checks:
##   O1 the five scenes are read; each row's buildings are its four houses, and a house is walked
##      into exactly when the town's data makes it derelict; no pavement ring, no streets of its
##      own; one lamp on a row; every thing installed (a prop or a vehicle);
##   O2 the map holds each planned block on its square (tools/make_region.py's TOWN_PLANS, as the
##      map's "cells"), the town's letter on all sixteen, and each row turned so the side its houses
##      front (the block's north) lies on one of the town's two streets;
##   O3 solids on oxgate_row_b: a shut house's front and door solid; the derelict's doorway open,
##      the front either side solid, its ceiling over the front of the room, sky through the hole
##      at the back, and the roof that fell in solid where it lies; a yard gate's piers solid and
##      its gateway open;
##   O4 a person walks from the street through the derelict's doorway into its room, is stopped
##      at a shut house's door, and walks through a yard gate to the cart shed;
##   O5 Steve's Food n Stuff (item 377, oxgate_steves): the shop is walked into, its two houses wear what
##      the town's data says, its windows either side of the door are solid and the doorway open, a roof
##      is over the shop floor, and a person walks from the street through the door to the till.
## Ends with OXGATE: PASS or FAIL. To see it fail: --oxgate-turn reads the map's turns as if every
## square had none (O2), --oxgate-steves-shut sets a pane across Steve's doorway (O5), --oxgate-fat walks a person too wide for the doorway and the gate (O4).

const OLD_VILLAGE := ["base:oxgate_row", "base:oxgate_paddock", "base:oxgate_sale_yard", "base:oxgate_steves"]   # O2: the old village's blocks (TOWN_PLANS farm_town)
const BlockScene := preload("res://core/block_scene.gd")
const MAP := "res://mods/base/maps/region.json"
const DISTRICT := "res://mods/base/districts/farm_town.json"
const O := Vector3(0, 600, 0)
# From tools/make_oxgate.py and art/oxgate.py. Every house is turned to face north: a point (x, y, z)
# in a model's own metres is (at.x - x, y, at.z - z) in the block.
const FRONT_Z := -36.0
const HOUSE_X := [-27.0, -9.0, 9.0, 27.0]
const GATE_DX := 9.0
const SHED_Z := -18.0
const DOOR_X := -2.2
const GROUND := 3.0
const HOLE_MID := Vector3(2.1, 0, -5.25)      # the derelict's ceiling hole, in its own metres
const FALLEN := Vector3(2.2, 0, -5.4)         # where the roof piece lies
const STREETS := ["farm_town_street_ew", "farm_town_street_ns"]
const SCENES := ["oxgate_row_a", "oxgate_row_b", "oxgate_row_c", "oxgate_sale_yard", "oxgate_paddock", "oxgate_steves"]
# Steve's (tools/make_oxgate.py SHOP_X, SHOP_Z; art/steves.py DOOR_X, TILL, the front at its z +7), turned like the houses.
const SHOP := Vector3(-18.0, 0, -29.0)
const SHOP_DOOR_X := 0.8
const SHOP_FRONT := 7.0
const SHOP_TILL := Vector3(5.2, 0, 3.0)

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var shut_steves := false
var space: PhysicsDirectSpaceState3D


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--oxgate-fat" in args
	shut_steves = "--oxgate-steves-shut" in args
	var no_turn := "--oxgate-turn" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "OxgateTest"
	main.add_child(holder)
	holder.global_position = O
	var wears: Dictionary = (JSON.parse_string(FileAccess.get_file_as_string(DISTRICT)) as Dictionary).get("buildings", {})

	# --- O1: the scenes, read the city's way.
	var blocks := {}
	for name: String in SCENES:
		var block: Dictionary = BlockScene.read("res://mods/base/blocks/%s.tscn" % name)
		blocks[name] = block
		_say(not block.is_empty(), "O1 the block scene %s is read, its name %s" % [name, block.get("name", "?")])
		if block.is_empty():
			continue
		_say(block.get("pavement_ring", true) == false and block.get("roads", true) == false, "O1 %s: no pavement ring, no streets of its own" % name)
		var missing: Array = []
		for e in block.get("entities", []):
			var file := str(e["id"]).get_slice(":", 1)
			if not ResourceLoader.exists("res://mods/base/props/%s.json" % file) and not ResourceLoader.exists("res://mods/base/vehicles/%s.json" % file):
				missing.append(e["id"])
		_say(missing.is_empty(), "O1 %s: every thing installed (%d things)%s" % [name, block.get("entities", []).size(), (", missing " + str(missing)) if not missing.is_empty() else ""])
		if name == "oxgate_steves":
			var shop: Array = block.get("buildings", []).filter(func(b): return str(b.get("id", "")) == "Steves")
			var walk_in: bool = shop.size() == 1 and bool(shop[0].get("walk_in", false))
			var sw: Array = wears.get(name, [])
			var two: Array = block.get("buildings", []).filter(func(b): return str(b.get("id", "")) in ["House3", "House4"])
			var ok5: bool = sw.size() == 2 and two.size() == 2
			for b in two:
				var n := int(str(b["id"]).trim_prefix("House")) - 3
				ok5 = ok5 and bool(b.get("walk_in", false)) == (str(sw[n]) == "derelict")
			_say(walk_in, "O5 Steve's shop is in %s and walked into" % name)
			_say(ok5, "O5 %s: the two houses east of the shop wear %s, walked into only if derelict" % [name, str(sw)])
			_say(block.get("lamps", []).size() == 1, "O1 %s: one lamp standard by the street" % name)
			continue
		if not name.begins_with("oxgate_row"):
			continue
		var want: Array = wears.get(name, [])
		var notes: Array = []
		var houses: Array = block.get("buildings", []).filter(func(b): return str(b.get("id", "")).begins_with("House"))
		var ok: bool = want.size() == 4 and houses.size() == 4
		for b in houses:
			var id := str(b.get("id", ""))
			var n := int(id.trim_prefix("House")) - 1
			var walk := bool(b.get("walk_in", false))
			var derelict := n >= 0 and n < want.size() and str(want[n]) == "derelict"
			ok = ok and id.begins_with("House") and walk == derelict
			notes.append("%s %s%s" % [id, want[n] if n >= 0 and n < want.size() else "?", " walked into" if walk else ""])
		_say(ok, "O1 %s: four houses, walked into where the town's data makes them derelict: %s" % [name, ", ".join(notes)])
		_say(block.get("lamps", []).size() == 1, "O1 %s: one lamp standard by the street: %s" % [name, str(block.get("lamps", []))])

	# --- O2: the map.
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var runs: Array = []
	for way in map.get("ways", []):
		if str(way.get("name", "")) in STREETS:
			runs.append(way["run"])
	var cells := {}
	for c in map.get("cells", []):
		var sq: Array = c.get("at", [])
		# (the old village's own blocks only: since 2026-12-14 the new Oxgate's are base:oxgate_ too, the flats, the edge,
		# the strip, the mall and the rest, 79 squares; counting by "base:oxgate_" made O2 count 95. Windows 407.)
		if sq.size() == 2 and OLD_VILLAGE.any(func(o: String) -> bool: return str(c.get("block", "")).begins_with(o)):
			cells[Vector2i(int(sq[0]), int(sq[1]))] = [str(c["block"]), 0 if no_turn else int(c.get("turn", 0))]
	var facing_ok := runs.size() == 2 and cells.size() == 16
	var notes2: Array = []
	for k: Vector2i in cells:
		var block_id: String = cells[k][0]
		if not block_id.begins_with("base:oxgate_row") and block_id != "base:oxgate_steves":
			continue
		var turn: int = cells[k][1]
		var facing: Vector2 = [Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)][posmod(turn, 4)]
		var edge := Vector2(k.x * 100.0, k.y * 100.0) + facing * 50.0
		var on := _on_runs(edge, runs)
		facing_ok = facing_ok and on
		if not on:
			notes2.append("%s turn %d faces no street" % [[k.x, k.y], turn])
	_say(facing_ok, "O2 the map holds Oxgate's blocks on %d squares (16 wanted), every row fronting a town street%s" % [cells.size(), (": " + "; ".join(notes2)) if not notes2.is_empty() else ""])
	var d: Dictionary = map.get("districts", {})
	var letter := ""
	for l in (d.get("legend", {}) as Dictionary):
		if str(d["legend"][l]) == "base:farm_town":
			letter = str(l)
	var lettered := 0
	var origin: Array = d.get("origin", [0, 0])
	var rows: Array = d.get("rows", [])
	for k: Vector2i in cells:
		var r := k.y - int(origin[1])
		var c := k.x - int(origin[0])
		if letter != "" and r >= 0 and r < rows.size() and c >= 0 and c < str(rows[r]).length() and str(rows[r])[c] == letter:
			lettered += 1
	_say(lettered == 16, "O2 the town's letter '%s' (base:farm_town) on %d of its 16 squares" % [letter, lettered])

	# --- O3: solids on oxgate_row_b (old, derelict, old, new).
	var row: Dictionary = blocks.get("oxgate_row_b", {})
	var row_nodes: Array = []
	for pair in BlockScene.pieces(row):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		row_nodes.append(node)
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
	_ground(Vector3(0, -0.5, 0), Vector3(110, 1, 110))
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state
	var derelict := Vector3(HOUSE_X[1], 0, FRONT_Z)
	var shut := Vector3(HOUSE_X[3], 0, FRONT_Z)
	var hits := 0
	var looked := 0
	for x in [-3.2, DOOR_X, -0.6, 0.6, 2.6, 3.4]:
		looked += 1
		hits += 1 if _hit_in(shut, Vector3(x, 1.3, 2.0), Vector3(x, 1.3, -1.0)) else 0
	_say(hits == looked, "O3 a shut house's front is solid, its door shut: %d of %d places" % [hits, looked])
	_say(not _hit_in(derelict, Vector3(DOOR_X, 1.0, 2.0), Vector3(DOOR_X, 1.0, -1.5)), "O3 the derelict's doorway is open (its door lies before the step)")
	hits = 0
	looked = 0
	for x in [-3.4, -0.6, 0.6, 2.6, 3.4]:
		looked += 1
		hits += 1 if _hit_in(derelict, Vector3(x, 1.3, 2.0), Vector3(x, 1.3, -1.0)) else 0
	_say(hits == looked, "O3 the derelict's front either side of the doorway is solid (boarded windows too): %d of %d places" % [hits, looked])
	var ceiling := _up(_in(derelict, Vector3(-1.5, 0.5, -1.5)), 20.0)
	var sky := _up(_in(derelict, Vector3(HOLE_MID.x, 1.8, HOLE_MID.z)), 30.0)
	var fallen := _down(_in(derelict, Vector3(FALLEN.x, 0, FALLEN.z)), 2.9)
	_say(absf(ceiling - GROUND) < 0.15, "O3 the derelict's ceiling over the front of the room at %.2f m (%.1f wanted)" % [ceiling, GROUND])
	_say(sky < 0.0, "O3 sky through the hole at the back of the derelict's room (%s)" % ("nothing over it" if sky < 0.0 else "hit at %.2f m" % sky))
	_say(fallen > 0.3, "O3 the roof that fell in is solid where it lies: its top at %.2f m over the floor" % fallen)
	var gate := Vector3(HOUSE_X[0] + GATE_DX, 0, FRONT_Z)
	var piers := _hit(gate + Vector3(-2.6, 1.2, -1.0), gate + Vector3(-2.6, 1.2, 1.0)) and _hit(gate + Vector3(2.6, 1.2, -1.0), gate + Vector3(2.6, 1.2, 1.0))
	_say(piers and not _hit(gate + Vector3(0, 1.2, -2.0), gate + Vector3(0, 1.2, 4.0)), "O3 a yard gate's piers are solid and its gateway open")

	# --- O4: people.
	var person := _person(_in(derelict, Vector3(DOOR_X, 0, 6.0)))
	var reached := true
	for p in [_in(derelict, Vector3(DOOR_X, 0, 1.0)), _in(derelict, Vector3(DOOR_X, 0, -1.5)), _in(derelict, Vector3(-1.0, 0, -3.0))]:
		reached = (await _walk(person, p, 8.0)) and reached
	var at := person.global_position - O
	var inside := at.z > FRONT_Z + 1.0 and at.z < FRONT_Z + 6.7
	_say(reached and inside, "O4 a person walks from the street through the derelict's doorway into its room: at (%.2f, %.2f)%s" % [at.x, at.z, "" if reached else " (blocked)"])
	person.queue_free()
	var knocker := _person(_in(shut, Vector3(DOOR_X, 0, 3.0)))
	await _walk(knocker, _in(shut, Vector3(DOOR_X, 0, -3.0)), 4.0)
	var kat := knocker.global_position - O
	_say(kat.z < FRONT_Z + 0.1 and kat.z > FRONT_Z - 0.6, "O4 nobody walks into a shut house through its door: stopped at z %.2f (its front at %.1f)" % [kat.z, FRONT_Z])
	knocker.queue_free()
	var carter := _person(gate + Vector3(0, 0, -6.0))
	reached = true
	for p in [gate + Vector3(0, 0, 1.0), gate + Vector3(0, 0, 8.0), gate + Vector3(0, 0, 12.0), Vector3(HOUSE_X[0], 0, SHED_Z - 1.5)]:
		reached = (await _walk(carter, p, 10.0)) and reached
	var cat := carter.global_position - O
	_say(reached and cat.z > FRONT_Z + 7.0, "O4 a person walks through a yard gate to the first house's cart shed (old; the derelict's has a sheet down before it): at (%.2f, %.2f)%s" % [cat.x, cat.z, "" if reached else " (blocked)"])
	carter.queue_free()

	# --- O5: Steve's Food n Stuff, stood where the row was.
	for node in row_nodes:
		node.queue_free()
	for pair in BlockScene.pieces(blocks.get("oxgate_steves", {})):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		if shut_steves and str(entry.get("path", "")).ends_with("Steves"):
			var lid := StaticBody3D.new()                     # the made fault: a pane across the doorway
			var cs := CollisionShape3D.new()
			var bx := BoxShape3D.new()
			bx.size = Vector3(3.0, 3.0, 0.3)
			cs.shape = bx
			lid.add_child(cs)
			lid.position = Vector3(SHOP_DOOR_X, 1.5, SHOP_FRONT + 0.3)
			node.add_child(lid)
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
	for i in 10:
		await get_tree().physics_frame
	hits = 0
	looked = 0
	for x in [-8.0, -5.2, -2.0, 3.5, 6.2, 8.5]:
		looked += 1
		hits += 1 if _hit_in(SHOP, Vector3(x, 1.8, SHOP_FRONT + 2.0), Vector3(x, 1.8, SHOP_FRONT - 1.0)) else 0
	_say(hits == looked, "O5 Steve's front either side of the door is solid (wall and windows): %d of %d places" % [hits, looked])
	_say(not _hit_in(SHOP, Vector3(SHOP_DOOR_X, 1.2, SHOP_FRONT + 2.0), Vector3(SHOP_DOOR_X, 1.2, SHOP_FRONT - 2.0)), "O5 Steve's doorway is open")
	var roof := _up(_in(SHOP, Vector3(SHOP_DOOR_X, 1.0, 0.0)), 20.0)
	_say(roof > 3.5 and roof < 5.5, "O5 a roof over Steve's shop floor at %.2f m" % roof)
	var shopper := _person(_in(SHOP, Vector3(SHOP_DOOR_X, 0, SHOP_FRONT + 4.0)))
	reached = true
	for p in [_in(SHOP, Vector3(SHOP_DOOR_X, 0, SHOP_FRONT + 1.0)), _in(SHOP, Vector3(SHOP_DOOR_X, 0, SHOP_FRONT - 2.0)),
			_in(SHOP, Vector3(SHOP_DOOR_X, 0, 1.2)), _in(SHOP, Vector3(SHOP_TILL.x - 1.2, 0, SHOP_TILL.z - 1.5))]:
		reached = (await _walk(shopper, p, 8.0)) and reached
	var sat := shopper.global_position - O
	var sin := SHOP - sat
	_say(reached and absf(sin.x) < 9.5 and sin.z > -6.5 and sin.z < SHOP_FRONT - 0.5,
		"O5 a person walks from the street through Steve's door to the till: at (%.2f, %.2f)%s" % [sat.x, sat.z, "" if reached else " (blocked)"])
	shopper.queue_free()
	print("OXGATE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _on_runs(p: Vector2, runs: Array) -> bool:
	for run in runs:
		for i in run.size() - 1:
			var a := Vector2(float(run[i][0]), float(run[i][1]))
			var b := Vector2(float(run[i + 1][0]), float(run[i + 1][1]))
			var t := clampf((p - a).dot(b - a) / maxf((b - a).length_squared(), 0.001), 0.0, 1.0)
			if p.distance_to(a + (b - a) * t) < 1.0:
				return true
	return false


func _in(at: Vector3, local: Vector3) -> Vector3:
	return Vector3(at.x - local.x, local.y, at.z - local.z)


func _hit_in(at: Vector3, a: Vector3, b: Vector3) -> bool:
	return _hit(_in(at, a), _in(at, b))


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
	capsule.radius = 2.5 if fat else 0.35
	capsule.height = 1.8 if not fat else 5.2
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = O + at + Vector3(0, 0.95 if not fat else 2.65, 0)
	return body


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
	print("OXGATE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
