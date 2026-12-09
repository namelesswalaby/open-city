extends Node
## P94 (Windows 144): where the squares meet. Every edge two named squares share (the city's blocks,
## Stanehollow, the quarry, the mill, and the open country round them), looked at where the two
## squares' drawn ground meets.
##     godot --headless --path . -- --port=24611 --host --map=base:region --squarejoins
##     ... --squarejoins-area=X0,Z0,X1,Z1   only squares from [X0, Z0] to [X1, Z1] (square numbers)
##     ... --squarejoins-break              one square's drawn things lifted 0.3 m once built: it must FAIL
##     ... --squarejoins-list=N             the worst N joins printed (default LIST)
## For each shared edge, both squares are built by the loader's own steps (core/city.gd, _load) and
## every mesh of each copied into a solid on a layer of its own (as tools/land_solid.gd does), and
## every metre along the edge a ray finds the drawn top just inside each square (GAP_IN from the
## edge) and a little further in (SLOPE_IN), so a slope is told from a step:
##   step    the two tops differ by more than the land's own slope explains (STEP_SHOW shown, STEP_MAX fails);
##   gap     one square draws ground at the edge and the other draws nothing (or nothing within HOLE);
##   colour  where neither side is road or way (the open ground), the colour each square's ground
##           draws at its edge (its verge colour, or its lot colour with "paint_reach" 50; open country
##           its land's colour) differs by more than COLOUR_SHOW in a channel (shown, never failed: a
##           field beside a yard may differ on purpose);
##   kerb    a road runs along one square's side but its pavement stops at the edge: one square has a
##           pavement ring and the next, on the same road, none (shown, never failed).
## Each point is named by what lies there: "road" (a road on the shared edge, half drawn by each
## square), "street" (the ends of the edge, where a road crosses it), "way" (a way's strip,
## core/square.gd on_way_strip) or "ground". Bad points next to each other along one edge make one
## join; the joins are printed worst first: SQJOIN lines with the kind, the size, the place (x, z),
## the two squares and their blocks and the meshes hit. A thing standing on the ground (a wall, a
## hedge: a top more than STAND over the map's ground) is not ground and is left out.
## Ends SQJOINS: PASS, or FAIL (n) with n the steps over STEP_MAX on road, street or way and the gaps,
## leaving out the KNOWN joins (each printed, seen or not).
## With a window it also saves a picture of each of the worst PICS joins to .test/square_joins/.

const GAP_IN := 0.15        # metres inside each square the edge's tops are taken
const SLOPE_IN := 0.65      # ...and a second top this far in, for the land's own slope
const STEP_SHOW := 0.05     # a step bigger than this is listed
const STEP_MAX := 0.12      # ...and one bigger than this on a road, street or way fails
const HOLE := 3.0           # a top this much lower than the other side's is a gap
const STAND := 0.6          # a top this far over the map's ground is a thing standing, not ground
const COLOUR_SHOW := 0.08   # a colour channel differing by more than this (0..1) is listed
const ABOVE := 60.0
const BELOW := 60.0
const TRIES := 32           # faces of things standing a ray goes through to find the ground under them
const LIST := 25
const PICS := 10
## Joins found by P94 (Windows 144) and not mended there, each with who owes the mend: listed as KNOWN
## and not failed, so the check guards against new ones. A join within KNOWN_NEAR metres of one of
## these places is it. Take a line out when its join is mended (the check then shows it is gone).
const KNOWN := [
	[Vector2(-213.0, 50.0), "the Ditch Line's portal under the terrace's south street: its box stands 2.1 m out of the road and the trough beside it is open (core/lines.gd: the Mac)"],
	[Vector2(7450.0, 5440.0), "the haul road's east end 0.4 m over the land at the rim: the game's land there is 0.3 m under tools/check_earth.py's (tools/make_quarry_works.py, haul_road: the PC)"],
	[Vector2(7746.0, 5350.0), "the crane's square 0.4 m over the pit's next square at its south edge, on the bench's face (owed: a picture)"],
	[Vector2(7750.0, 5284.0), "a metre of edge the open square east of the crane draws nothing on (owed: a picture)"],
	[Vector2(7791.0, 5650.0), "a metre of edge the Leap's square draws nothing on (owed: a picture)"],
	[Vector2(-6350.0, -6731.0), "a metre of the mill falls' east edge with nothing drawn beyond (owed: a picture)"],
	[Vector2(-6350.0, -6689.0), "a metre of the mill falls' east edge with nothing drawn on its own side (owed: a picture)"],
]
const KNOWN_NEAR := 10.0
const DRAWN := 1 << 29
const SHOTS := ".test/square_joins"

var main: Node
var city: Node
var me: Node3D
var area := Rect2i()
var have_area := false
var make_break := false
var broken := Vector2i(1 << 30, 0)
var list_n := LIST
var copies := {}            # Vector2i -> [body, names]
var joins: Array = []       # each {kind, size, at: Vector2, a, b, what, meshes}
var stats := {"edges": 0, "points": 0, "nothing": 0, "standing": 0}


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--squarejoins-area="):
			var v := a.get_slice("=", 1).split(",")
			area = Rect2i(int(v[0]), int(v[1]), int(v[2]) - int(v[0]) + 1, int(v[3]) - int(v[1]) + 1)
			have_area = true
		elif a == "--squarejoins-break":
			make_break = true
		elif a.begins_with("--squarejoins-list="):
			list_n = int(a.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	for i in 30:
		await get_tree().physics_frame
	var named := {}
	for k: Vector2i in city.cells:
		if not have_area or area.has_point(k):
			named[k] = true
	# The edges: each named square with its east and south neighbours, and its west and north
	# ones when those are not named (open country, or outside the area), so every edge of a
	# named square is asked once.
	var edges: Array = []
	for k: Vector2i in named:
		for d in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]:
			var nb: Vector2i = k + d
			if city.cell_at(nb) == null:
				continue
			if (d.x < 0 or d.y < 0) and named.has(nb):
				continue
			edges.append([k, nb] if (d.x > 0 or d.y > 0) else [nb, k])
	edges.sort_custom(func(p, q): return p[0].y < q[0].y or (p[0].y == q[0].y and p[0].x < q[0].x))
	print("SQJOINS edges: %d of %d named squares (map %s)" % [edges.size(), named.size(), main.map_id])
	if edges.is_empty():
		print("SQJOINS: FAIL (no edge to ask)")
		get_tree().quit(1)
		return
	city.set_physics_process(false)          # the loader held: nothing builds or takes down a square but this tool
	me.global_position = Vector3(0, 2000, 0)
	me.set_physics_process(false)
	for k in city.cells.keys() + city._open.keys():
		_take_down(k)
	_free_pile()
	await get_tree().physics_frame
	var t0 := Time.get_ticks_msec()
	var e := 0
	while e < edges.size():
		# A row of edges at a time: their squares built, the edges asked, then everything taken
		# down that no later edge needs.
		var row: int = edges[e][0].y
		var batch: Array = []
		while e < edges.size() and edges[e][0].y == row and batch.size() < 24:
			batch.append(edges[e])
			e += 1
		for ed: Array in batch:
			for k: Vector2i in ed:
				_build(k)
		await get_tree().physics_frame
		await get_tree().physics_frame
		for ed: Array in batch:
			_ask(ed[0], ed[1])
		if e / 200 != (e - batch.size()) / 200:
			print("SQJOINS at %d of %d edges, %.0f s" % [e, edges.size(), (Time.get_ticks_msec() - t0) / 1000.0])
		var keep := {}
		for f in range(e, mini(e + 80, edges.size())):
			keep[edges[f][0]] = true
			keep[edges[f][1]] = true
		for k: Vector2i in copies.keys():
			if not keep.has(k):
				_drop(k)
		_free_pile()
	for k: Vector2i in copies.keys():
		_drop(k)
	_free_pile()
	city.set_physics_process(true)
	print("SQJOINS done in %.1f s: %s" % [(Time.get_ticks_msec() - t0) / 1000.0, str(stats)])
	joins.sort_custom(func(p, q): return _score(p) > _score(q))
	var fails := 0
	var kinds := {}
	for j: Dictionary in joins:
		kinds[j["kind"]] = int(kinds.get(j["kind"], 0)) + 1
		if _fails(j):
			fails += 1
	print("SQJOINS joins: %d (%s); failing: %d" % [joins.size(), str(kinds), fails])
	for n in mini(list_n, joins.size()):
		var j: Dictionary = joins[n]
		print("SQJOIN %2d %s%s%s %.2f%s at (%.1f, %.1f), %d m along; %s %s | %s %s; %s; hit %s" % [n + 1,
				"FAIL " if _fails(j) else "", "KNOWN " if _known(j) != "" else "", j["kind"], j["size"], " m" if j["kind"] != "colour" else "",
				j["at"].x, j["at"].y, int(j["len"]), j["a"], _block(j["a"]), j["b"], _block(j["b"]),
				j["what"], j["meshes"]])
	for k: Array in KNOWN:
		var seen := joins.any(func(j): return (k[0] as Vector2).distance_to(j["at"]) < KNOWN_NEAR)
		print("SQJOINS known %s at (%.0f, %.0f): %s" % ["seen    " if seen else "not seen", k[0].x, k[0].y, k[1]])
	if DisplayServer.get_name() != "headless" and not make_break:
		await _pictures()
	print("SQJOINS: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	get_tree().quit(0 if fails == 0 else 1)


func _score(j: Dictionary) -> float:
	match str(j["kind"]):
		"gap": return 10.0 + float(j["len"]) * 0.1
		"step": return float(j["size"]) * 10.0 * (2.0 if str(j["what"]) != "ground" else 1.0) + float(j["len"]) * 0.01
		"kerb": return 1.5
		_: return float(j["size"]) * 5.0 + float(j["len"]) * 0.002


func _known(j: Dictionary) -> String:
	for k: Array in KNOWN:
		if (k[0] as Vector2).distance_to(j["at"]) < KNOWN_NEAR:
			return str(k[1])
	return ""


func _fails(j: Dictionary) -> bool:
	if _known(j) != "":
		return false
	return str(j["kind"]) == "gap" or (str(j["kind"]) == "step" and float(j["size"]) > STEP_MAX and str(j["what"]) != "ground")


func _block(k: Vector2i) -> String:
	var cell = city.cell_at(k)
	if cell == null:
		return "?"
	return str(cell.get("block_id", "")) if city.cells.has(k) else "country"


func _build(k: Vector2i) -> void:
	if copies.has(k):
		return
	city._load(k)
	var root := _root(k)
	if make_break and broken.x == 1 << 30 and city.cells.has(k) and root != null:
		broken = k
	if k == broken and root != null:
		root.position.y += 0.3
		print("SQJOINS break: square %s lifted 0.3 m" % k)
	copies[k] = _drawn_copy(k)


func _drop(k: Vector2i) -> void:
	var c: Array = copies[k]
	if c[0] != null:
		(c[0] as Node).free()
	copies.erase(k)
	_take_down(k)


func _take_down(k: Vector2i) -> void:
	var cell = city.cell_at(k)
	if cell == null:
		return
	if cell.has("building"):
		city._drop_build(k)
	elif cell["root"] != null:
		city._unload(k)


func _free_pile() -> void:
	while not city._to_free.is_empty():
		city._free_one()


func _root(k: Vector2i) -> Node3D:
	var cell = city.cell_at(k)
	if cell == null:
		return null
	return cell["building"]["root"] if cell.has("building") else cell["root"]


## Every shown mesh of square k (not water, not leaves) in one solid on DRAWN: [body or null, names by shape].
func _drawn_copy(k: Vector2i) -> Array:
	var root := _root(k)
	if root == null:
		return [null, [], {}]
	var body := StaticBody3D.new()
	body.name = "SquareJoinsDrawn"
	body.collision_layer = DRAWN
	body.collision_mask = 0
	var names: Array = []
	var water := {}           # shape number -> true for water: a point whose top is water is not compared
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null or not _shown(mi, root) or _skip(mi):
			continue
		if _is_water(mi):
			water[names.size()] = true
		var faces: PackedVector3Array = mi.mesh.get_faces()
		if faces.is_empty():
			continue
		var xf := mi.global_transform
		for f in faces.size():
			faces[f] = xf * faces[f]
		var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(faces)
		var cs := CollisionShape3D.new()
		cs.shape = sh
		body.add_child(cs)
		names.append(_name_of(mi, root))
	main.world.add_child(body)
	return [body, names, water]


func _shown(n: Node3D, root: Node3D) -> bool:
	var p: Node = n
	while p != null and p != root:
		if p is Node3D and not (p as Node3D).visible:
			return false
		p = p.get_parent()
	return true


func _skip(mi: MeshInstance3D) -> bool:
	var s := (str(mi.name) + " " + str(mi.get_parent().name)).to_lower()
	for w in ["tree", "bush", "reed", "leaves", "canopy", "grass", "lamp", "wire"]:
		if s.contains(w):
			return true
	return false


func _is_water(mi: MeshInstance3D) -> bool:
	var s := (str(mi.name) + " " + str(mi.get_parent().name)).to_lower()
	for w in ["water", "river", "pond", "creek", "falls", "pool", "sump", "race"]:
		if s.contains(w):
			return true
	var mat := mi.material_override if mi.material_override != null else (mi.get_active_material(0) if mi.mesh.get_surface_count() > 0 else null)
	return mat != null and str(mat.resource_name + " " + mat.resource_path).to_lower().contains("water")


func _name_of(n: Node, root: Node) -> String:
	var parts: Array = []
	var p := n
	while p != null and p != root and parts.size() < 2:
		parts.push_front(str(p.name))
		p = p.get_parent()
	return "/".join(parts)


## The drawn top at (x, z) of the two squares of an edge together (a way's strip along the edge is
## drawn by one of them only), with the square it belongs to: [height, mesh name], or [] for nothing
## (or only things standing).
func _top(space: PhysicsDirectSpaceState3D, pair: Array, ex: Array, x: float, z: float) -> Array:
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = DRAWN
	q.hit_back_faces = true
	var ground: float = city.height(x, z)
	q.from = Vector3(x, ground + ABOVE, z)
	q.to = Vector3(x, ground - BELOW, z)
	q.exclude = ex
	# TRIES faces of things standing are passed on the way down: a closed model has a top and a
	# bottom face to each part (item 317: the Coldacre ferry shelter, made watertight in Windows 179,
	# took more than the 6 this was until then, and its edge read as a gap with nothing drawn).
	for tries in TRIES:
		var hit := space.intersect_ray(q)
		if hit.is_empty():
			return []
		var y: float = (hit["position"] as Vector3).y
		if y - ground <= STAND:
			var si := int(hit["shape"])
			for o: Vector2i in pair:
				if copies.has(o) and copies[o][0] != null and (copies[o][0] as StaticBody3D).get_rid() == hit["rid"]:
					var names: Array = copies[o][1]
					return [y, "%s:%s" % [_block(o).trim_prefix("base:"), str(names[si]) if si < names.size() else "?"], (copies[o][2] as Dictionary).has(si)]
			return [y, "?", false]
		stats["standing"] += 1
		q.from = Vector3(x, y - 0.02, z)          # under the thing standing: the ground below it
	return []


## What lies at a point of the edge between a and b (s from -50 to 50 along it).
func _what(a: Vector2i, b: Vector2i, x: float, z: float, s: float) -> String:
	if city.on_way_strip(a, x, z) or city.on_way_strip(b, x, z):
		return "way"
	var side_a := 1 if b.x > a.x else 3       # a's side facing b: east (1) or south (3)
	if city._side_has_road(a, side_a):
		return "road"
	var half: float = city.cell_size * 0.5
	if absf(s) > half - city.ROAD_HALF - 4.0:
		return "street"
	return "ground"


## The colour square k's ground draws at its edge, on open ground.
func _edge_colour(k: Vector2i) -> Color:
	var cell = city.cell_at(k)
	var block: Dictionary = cell["block"]
	var look: Dictionary = city._ground_look(k, block)
	if float(look["lot_half"]) >= city.cell_size * 0.5 - 0.5:
		return look["lot"]
	if not city.cells.has(k):
		return look["lot"]
	return look["verge"]


func _ask(a: Vector2i, b: Vector2i) -> void:
	stats["edges"] += 1
	var space := me.get_world_3d().direct_space_state
	var pair := [a, b]
	var ex: Array = []        # every other square's drawn copy, left out of this edge's rays
	for o: Vector2i in copies:
		if not pair.has(o) and copies[o][0] != null:
			ex.append((copies[o][0] as StaticBody3D).get_rid())
	var half: float = city.cell_size * 0.5
	var east := b.x > a.x
	var n := Vector2(1, 0) if east else Vector2(0, 1)       # across the edge, from a to b
	var t := Vector2(0, 1) if east else Vector2(1, 0)       # along it
	var mid: Vector2 = Vector2((a.x + b.x) * 0.5, (a.y + b.y) * 0.5) * city.cell_size
	var ca := _edge_colour(a)
	var cb := _edge_colour(b)
	var cdiff := maxf(absf(ca.r - cb.r), maxf(absf(ca.g - cb.g), absf(ca.b - cb.b)))
	var run := {}       # kind -> the join being gathered
	var s := -half + 0.637
	while s < half:
		var p: Vector2 = mid + t * s
		var what := _what(a, b, p.x, p.y, s)
		var pa: Vector2 = p - n * GAP_IN
		var pb: Vector2 = p + n * GAP_IN
		var ta := _top(space, pair, ex, pa.x, pa.y)
		var tb := _top(space, pair, ex, pb.x, pb.y)
		stats["points"] += 1
		var bad := {}
		if ta.is_empty() and tb.is_empty():
			stats["nothing"] += 1
		elif (not ta.is_empty() and ta[2]) or (not tb.is_empty() and tb[2]):
			stats["water"] = int(stats.get("water", 0)) + 1      # the water's edge: not a join of ground
		elif ta.is_empty() or tb.is_empty() or absf(float(ta[0]) - float(tb[0])) > HOLE:
			bad["gap"] = [HOLE if ta.is_empty() or tb.is_empty() else absf(float(ta[0]) - float(tb[0])), ta, tb]
		else:
			var pa2: Vector2 = p - n * SLOPE_IN
			var pb2: Vector2 = p + n * SLOPE_IN
			var ta2 := _top(space, pair, ex, pa2.x, pa2.y)
			var tb2 := _top(space, pair, ex, pb2.x, pb2.y)
			var pa3: Vector2 = p - n * (2.0 * SLOPE_IN - GAP_IN)
			var pb3: Vector2 = p + n * (2.0 * SLOPE_IN - GAP_IN)
			var ta3 := _top(space, pair, ex, pa3.x, pa3.y)
			var tb3 := _top(space, pair, ex, pb3.x, pb3.y)
			# The land's own slope, from each side, over two lengths (a cut's top edge may lie
			# between): a step is what the steepest does not explain (a face crossing the edge is
			# steep, not a step).
			var slope := 0.0
			var run_in := SLOPE_IN - GAP_IN
			for pr in [[ta, ta2], [ta2, ta3], [tb, tb2], [tb2, tb3]]:
				if not (pr[0] as Array).is_empty() and not (pr[1] as Array).is_empty():
					slope = maxf(slope, absf(float(pr[0][0]) - float(pr[1][0])) / run_in)
			var step := absf(float(tb[0]) - float(ta[0])) - slope * GAP_IN * 2.0 * 1.5
			if step > STEP_SHOW:
				bad["step"] = [step, ta, tb]
		if what == "ground" and cdiff > COLOUR_SHOW:
			bad["colour"] = [cdiff, ta, tb]
		for kind in ["gap", "step", "colour"]:
			if bad.has(kind):
				var v: Array = bad[kind]
				if not run.has(kind):
					run[kind] = {"kind": kind, "size": 0.0, "at": p, "len": 0.0, "a": a, "b": b, "what": what, "meshes": ""}
				var j: Dictionary = run[kind]
				j["len"] = float(j["len"]) + 1.0
				if float(v[0]) > float(j["size"]) or (what != "ground" and str(j["what"]) == "ground"):
					j["size"] = maxf(float(v[0]), float(j["size"]))
					j["at"] = p
					j["what"] = what
					j["meshes"] = "%s %s / %s %s" % [v[1][1] if not (v[1] as Array).is_empty() else "nothing", "%.2f" % v[1][0] if not (v[1] as Array).is_empty() else "",
							v[2][1] if not (v[2] as Array).is_empty() else "nothing", "%.2f" % v[2][0] if not (v[2] as Array).is_empty() else ""]
			elif run.has(kind):
				joins.append(run[kind])
				run.erase(kind)
		s += 1.0
	for kind in run:
		joins.append(run[kind])
	# A kerb that ends: a road along the side both squares share a corner on, one with a pavement
	# ring and one without (the pavement stops dead at the edge).
	if city.cells.has(a) and city.cells.has(b):
		var ra: bool = city.cells[a]["block"].get("pavement_ring", true)
		var rb: bool = city.cells[b]["block"].get("pavement_ring", true)
		if ra != rb:
			var sides := [0, 2] if east else [0, 1]       # roads along the sides crossing this edge: north/south for an east edge, west/east for a south one
			for sd in ([2, 3] if east else [0, 1]):
				if city._side_has_road(a, sd) and city._side_has_road(b, sd):
					var off: float = (-half if sd == 2 or sd == 0 else half) + (city.ROAD_HALF + 2.0) * (1.0 if sd == 2 or sd == 0 else -1.0)
					joins.append({"kind": "kerb", "size": 1.0, "at": mid + t * off, "len": 4.0, "a": a, "b": b, "what": "street",
							"meshes": "pavement ring %s / %s" % [ra, rb]})


## With a window: a picture of each of the worst PICS joins, from 7 m off and 4 m up, the HUD hidden.
func _pictures() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://" + SHOTS))
	var cam := Camera3D.new()
	cam.fov = 60.0
	main.world.add_child(cam)
	cam.make_current()
	for c in main.get_children():
		if c is CanvasLayer:
			(c as CanvasLayer).visible = false
	var shown := 0
	for j: Dictionary in joins:
		if shown >= PICS:
			break
		var p: Vector2 = j["at"]
		var a: Vector2i = j["a"]
		var b: Vector2i = j["b"]
		for k in [a, b]:
			city._load(k)
			var r := _root(k)
			if r != null:
				r.visible = true
		var along := Vector2(0, 1) if b.x > a.x else Vector2(1, 0)
		var y: float = city.height(p.x, p.y)
		var eye: Vector3 = Vector3(p.x, y, p.y) + Vector3(along.x, 0, along.y) * 7.0 + Vector3(0, 4.0, 0) + Vector3(along.y, 0, along.x) * 2.0
		cam.global_position = eye
		cam.look_at(Vector3(p.x, y, p.y))
		for f in 20:
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		shown += 1
		img.save_png(ProjectSettings.globalize_path("res://%s/join_%02d_%s.png" % [SHOTS, shown, j["kind"]]))
		for k in [a, b]:
			_take_down(k)
		_free_pile()
	cam.queue_free()
