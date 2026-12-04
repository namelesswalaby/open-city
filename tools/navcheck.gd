extends Node
## Development tool: which blocks give the route-finder trouble.
##     -- --host --navcheck            one cell of every kind of block, each woken alone
##     -- --host --navcheck=all        every cell of the map, each woken alone (about two minutes)
##     -- --host --navcheck=-4,-15     the nine cells round this one: each alone, each pair of
##                                     neighbours, then all nine together
## Godot warns "Navigation region synchronization had N edge error(s)" when the walkable
## mesh of a block, or of two blocks side by side, has edges lying on top of each other,
## and does not say where; the edges past the second are left unjoined, so a walker may
## find no way across there. This wakes blocks a few at a time, with the city's own
## streaming switched off, makes the same count Godot makes on each block's mesh and says
## where the edges are. It also writes a line to the error stream before each try, so that
## a warning of Godot's own lands under the line for the blocks that caused it (that is
## the only way to see trouble between two blocks, which the count here does not look for).
## Needs no window. Ends with NAVCHECK: PASS or FAIL.

var main: Node
var city: Node
var bad_blocks: Array = []
var quick := false
var polygons := 0


func run(m: Node, around: String) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await get_tree().create_timer(2.0).timeout
	city.set_physics_process(false)      # nothing is built, woken or put away but what this asks for
	var home: Vector3 = main.local_player().global_position
	var tried := 0
	if around == "" or around == "all":
		quick = around == "all"
		var seen: Dictionary = {}
		for k: Vector2i in city.cells:
			var id: String = city.cells[k]["block_id"]
			if city.is_loaded(k) or not city.cells[k]["block"].get("nav", true) or (not quick and (seen.has(id) or city.origin(k).distance_to(home) < 400.0)):
				continue
			seen[id] = true
			await _try([k])
			tried += 1
	else:
		var mid := Vector2i(int(around.get_slice(",", 0)), int(around.get_slice(",", 1)))
		var nine: Array = []
		for dz in range(-1, 2):
			for dx in range(-1, 2):
				var k := mid + Vector2i(dx, dz)
				if city.cells.has(k) and not city.is_loaded(k):
					nine.append(k)
		for k: Vector2i in nine:
			await _try([k])
			tried += 1
		for a: Vector2i in nine:
			for b: Vector2i in nine:
				if (b.x == a.x + 1 and b.y == a.y) or (b.y == a.y + 1 and b.x == a.x):
					await _try([a, b])
					tried += 1
		await _try(nine)
		tried += 1
	printerr("NAVCHECK %d tries. A WARNING of Godot's own above belongs to the NAVCHECK line before it." % tried)
	print("NAVCHECK the meshes had %d polygons in all, %d a block" % [polygons, polygons / maxi(1, tried)])
	print("NAVCHECK: %s (%d blocks with edges on top of each other in their own mesh%s)" % ["PASS" if bad_blocks.is_empty() else "FAIL", bad_blocks.size(), "" if bad_blocks.is_empty() else ": " + ", ".join(bad_blocks.slice(0, 40))])
	get_tree().quit()


## Builds these cells, wakes them, gives the route-finder time to take them in, and puts them away.
func _try(cells: Array) -> void:
	if not quick:
		printerr("NAVCHECK waking %s" % ", ".join(cells.map(func(k): return "%s %s" % [str(city.cells[k]["block_id"]).get_slice(":", 1), k])))
	for k: Vector2i in cells:
		city._load(k)
	for k: Vector2i in cells:
		city._activate(k)
	for i in (1 if quick else 10):
		await get_tree().physics_frame
	for k: Vector2i in cells:
		_edges_on_top(k)
	for k: Vector2i in cells:
		city._sleep(k)
		city._unload(k)
	for i in (1 if quick else 4):
		await get_tree().physics_frame


## The check Godot makes, made here so that it can say where: every edge of the block's
## walkable mesh is put on the route-finder's grid (half a metre across, a quarter up), and
## an edge that lands where two others already are is one too many.
func _edges_on_top(k: Vector2i) -> void:
	var root: Node3D = city.cells[k]["root"]
	var region := root.get_node_or_null("Navigation") as NavigationRegion3D
	if region == null or region.navigation_mesh == null:
		return
	var mesh: NavigationMesh = region.navigation_mesh
	polygons += mesh.get_polygon_count()
	var grid := Vector3(0.5, 0.25, 0.5)
	var verts := mesh.get_vertices()
	var seen: Dictionary = {}
	for p in mesh.get_polygon_count():
		var poly := mesh.get_polygon(p)
		for i in poly.size():
			var a: Vector3 = verts[poly[i]]
			var b: Vector3 = verts[poly[(i + 1) % poly.size()]]
			var ka := ((root.global_position + a) / grid).floor()
			var kb := ((root.global_position + b) / grid).floor()
			var key := [ka, kb] if ka < kb else [kb, ka]
			if not seen.has(key):
				seen[key] = []
			seen[key].append([p, a, b])
	var bad := 0
	for key in seen:
		if (seen[key] as Array).size() > 2:
			bad += 1
			var lines: Array = []
			for e in seen[key]:
				lines.append("polygon %d from %s to %s" % [e[0], (e[1] as Vector3).snappedf(0.01), (e[2] as Vector3).snappedf(0.01)])
			printerr("NAVCHECK   %s %s: %d edges in one place (measured from the middle of the block): %s" % [str(city.cells[k]["block_id"]).get_slice(":", 1), k, (seen[key] as Array).size(), "; ".join(lines)])
	if bad > 0:
		var name := "%s %s" % [str(city.cells[k]["block_id"]).get_slice(":", 1), k]
		if not bad_blocks.has(name):
			bad_blocks.append(name)
		printerr("NAVCHECK   %s %s: %d places with too many edges, in a mesh of %d polygons" % [str(city.cells[k]["block_id"]).get_slice(":", 1), k, bad, mesh.get_polygon_count()])
