extends Node
## A05. Run --host --map=base:region --west-cut-check --whole-forest
## (the original --west-cut-check still drives and walks the west site).
const Belt := preload("res://mods/base/ways/edge_forest.gd")
const West := preload("res://mods/base/ways/west_forest.gd")
const STOPS := {
	"SW corner": Vector2(-9900, 10150), "Wend outlet": Vector2(-1930, 10150),
	"NW corner": Vector2(-9880, -10250), "upper Wend": Vector2(-9790, -9060),
	"north": Vector2(719, -10100), "NE corner": Vector2(9760, -10280),
	"Sedge": Vector2(9720, -3350), "east": Vector2(9610, -381),
	"SE corner": Vector2(9760, 10160), "south": Vector2(386, 10030),
}
var errors := 0
var belt: Belt
var player: Node3D


func _check(ok: bool, message: String) -> void:
	if not ok:
		errors += 1
		if errors < 12:
			print("FOREST FAIL ", message)


func run(main: Node, me: Node3D, per: Node) -> void:
	player = me
	for tick in 600:
		await get_tree().physics_frame
		if is_instance_valid(per.belt):
			break
	if not is_instance_valid(per.belt):
		print("FOREST: FAIL missing regional forest")
		get_tree().quit(1)
		return
	belt = per.belt
	_check(belt.mouths.size() == 3, "three river openings")
	var seen := 0
	var openings := []
	var counts := [0, 0, 0, 0]
	for z in range(-104, 104):
		for x in range(-100, 100):
			if x != -100 and x != 99 and z != -104 and z != 103:
				continue
			var k := Vector2i(x, z)
			seen += 1
			if West.SITE.has_point(Vector2(k)*100):
				continue # the driving check counts these sixteen rows
			var stands := []
			if belt.eligible(k):
				belt._stand(k, false, 2, stands)
			if stands.is_empty():
				openings.append(k)
				_check(belt.banks.has(k) or not main.city.is_open_country(k), "bare edge %s" % k)
			else:
				counts[(0 if x < 5 else 2) + (1 if z < 0 else 0)] += 1
			for tree in stands:
				var pos: Vector3 = tree[0]
				var local := Vector2(pos.x, pos.z) - Vector2(k)*100
				_check(pos.y > main.city.water_of(k) + 0.6 and not main.city.on_way_strip(k, local.x, local.y), "road or water %s" % pos)
			if seen % 24 == 0:
				await get_tree().physics_frame
	print("FOREST edge squares ", seen, " SW/NW/SE/NE ", counts, " plus 16 west stack, openings ", openings)
	_check(seen == 812, "missing edge squares")
	_check(openings == [Vector2i(-100, -92), Vector2i(99, -34)], "unexpected gap at a river")
	for bar in belt.mouths:
		var tip: Vector2 = bar[0] + bar[1] * 150
		_check(belt._rise(tip) < 0, "river blocked outside %s" % tip)
		_check(not belt._by_river(bar[0] - bar[1] * 20000), "river projected backwards")
	var first := 0
	for stop in STOPS:
		var signature := await _visit(stop, STOPS[stop])
		if first == 0:
			first = signature
	await _move(Vector2(-200, -559))
	_check(belt.live.is_empty() and belt.get_child_count() == 0, "trees still resident in city")
	Rules.set_value("base:perimeter", false)
	var again := await _visit("SW return", STOPS["SW corner"])
	_check(first != 0 and first == again, "different on return with the rule off")
	print("FOREST: ", "PASS" if errors == 0 else "FAIL", " errors=", errors)
	get_tree().quit(0 if errors == 0 else 1)


func _move(p: Vector2) -> void:
	for i in 600:
		player.global_position = Vector3(p.x, 200, p.y)
		player.velocity = Vector3.ZERO
		await get_tree().physics_frame
		if i >= 15 and belt.queue.is_empty():
			await get_tree().physics_frame
			return
	_check(false, "loading timed out at %s" % p)


func _visit(label: String, eye: Vector2) -> int:
	await _move(eye)
	var solids := 0
	var horizon := 0
	var signatures := []
	for tile in belt.live:
		var root: Node = belt.live[tile]
		if root == null:
			continue
		var c := belt.centre(tile)
		_check(eye.distance_to(c) < 2830, "old tile %s retained" % tile)
		var outside := not Belt.MAP.has_point(c)
		if root is MeshInstance3D:
			_check(outside and root.mesh != null, "missing distant model")
			horizon += 1
		var spots := PackedVector3Array()
		for shape in root.find_children("*", "CollisionShape3D", true, false):
			var pos: Vector3 = shape.global_position
			var p := Vector2(pos.x, pos.z)
			var k := Vector2i((p / 100).round())
			_check(not outside and belt.detail[tile] == 2 and belt.eligible(k) and belt.clear_at(k, p), "trunk outside reserve %s" % p)
			solids += 1
			spots.append(pos)
		if not spots.is_empty():
			signatures.append(hash(spots))
	signatures.sort()
	print("FOREST ", label, " trunks=", solids, " distant=", horizon, " tiles=", belt.live.size())
	_check(horizon > 0 and solids > 500 and belt.live.size() < 630, "coverage or streaming at " + label)
	return hash(signatures)
