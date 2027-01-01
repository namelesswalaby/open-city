extends Node
## Check: no tree the game plants by rule stands in or beside a town's street.
##     godot --headless --path . tools/forest_streets.tscn -- --solo --map=base:region
## Every open square along a town street is planted with the game's own code: the forest round the map
## (mods/base/ways/edge_forest.gd) at its fullest, and the country's own trees (core/square.gd, scatter_spots). Each trunk is
## then measured to the nearest street by city.on_road, which is not what the forest asks. --streets-break plants both
## as they were, with no room kept for streets, and must FAIL. Ends with FOREST_STREETS: PASS or FAIL.

const LANE := 7.0        # half a street's width
const CLEAR := {"forest": 18.0, "country": 11.0}      # a trunk's least distance to its middle: what the forest promises (edge_forest.gd, street_room), and off the lanes and the pavement

var main: Node
var failed := 0


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("FOREST_STREETS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var forest: Node = null
	for i in 600:
		forest = main.find_child("EdgeForest", true, false)
		if forest != null:
			break
		await get_tree().physics_frame
	_say(forest != null, "the forest round the map is there")
	if forest != null:
		await _look(forest, main.city)
	print("FOREST_STREETS: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit(0 if failed == 0 else 1)


func _look(forest: Node, city: Node) -> void:
	var squares := {}
	for j: Vector2i in city.roads:
		if j.y == city.Ways.ROW:
			continue                         # (a highway's or a country road's own junction)
		for n: Vector2i in city.roads[j]:
			if city.is_way(j, n) or absi(n.x - j.x) + absi(n.y - j.y) != 1:
				continue
			for end: Vector2i in [j, n]:
				for off in [Vector2i(0, 0), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(-1, -1)]:
					if city.is_open_country(end + off):
						squares[end + off] = true
	var wooded := 0
	var count := {"forest": 0, "country": 0}
	var near := {"forest": INF, "country": INF}
	var bad := {"forest": {}, "country": {}}        # square -> [trunks too near, of them in a lane]
	var n_done := 0
	for k: Vector2i in squares:
		var stands := {"forest": [], "country": []}
		if forest.eligible(k):
			forest._stand(k, false, 2, stands.forest)
			if not stands.forest.is_empty():
				wooded += 1
		for s: Dictionary in city.country.get("scatter", []):
			if str(s.get("kind", "")) == "tree":
				for spot in city.scatter_spots(k, s):           # (its feet are measured from the square's own origin)
					stands.country.append([spot[0] + city.origin(k)])
		for who in stands:
			for spot in stands[who]:
				var at: Vector3 = spot[0]
				var end: Dictionary = city.on_road(at)
				var d: float = end.off
				if city.is_way(end.ends[0], end.ends[1]) or city.is_way(end.ends[1], end.ends[0]):
					continue                 # a way is nearer: tools/forest_edge.gd
				count[who] += 1
				near[who] = minf(near[who], d)
				if d < CLEAR[who] - 0.01:
					var was: Array = bad[who].get(k, [0, 0])
					bad[who][k] = [was[0] + 1, was[1] + (1 if d < LANE else 0)]
		n_done += 1
		if n_done % 20 == 0:
			await get_tree().physics_frame
	print("FOREST_STREETS: %d open squares beside a town's streets, %d of them in the forest" % [squares.size(), wooded])
	_say(wooded > 0 and count.forest > 0 and count.country > 0, "the forest and the country's trees both reach a town's street somewhere, so there is something to measure")
	for who in count:
		_say(bad[who].is_empty(), "%s: %d trees, the nearest %.1f m from a street's middle; too near in %d squares %s" % [who, count[who], near[who], bad[who].size(), str(bad[who]).left(600)])
