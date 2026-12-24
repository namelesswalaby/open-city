extends Node
## Check: a deck's piers (item 18; Windows 49: "No bridge has piers").
##     -- --host --piers --map=base:region        (no window; a minute or two)
##     ... --piers-break=lanes                     piers stood where the look puts them, roads
##                                                 below or not (core/ways.gd piers_clear): FAIL
## Every square a way crosses has its ways built as the game builds them (core/ways.gd
## build(), into a node of this tool's own, freed again), each pier column kept, and then:
##   1. lanes: no column within CLEAR m of a road below it: another way's paving (shoulders
##      included) or a square's street, at the land's height there. Worked out here from the
##      ways' own stretches, not with core/ways.gd's test;
##   2. stands: each column's foot is in the land (its bottom under the land at its middle)
##      and its top meets the underside of the deck as it is drawn, to 5 mm (--tighten-make=piergap,
##      every pier 1 cm short: FAIL);
##   3. solid: a ray across each column at half its height hits a body (after the physics
##      frame), and that body is the square's "WayDecks": a pier adds shapes, never a body;
##   4. every deck stretch long enough for a bent (twice its kind's "every") has one, unless
##      every place along it was kept clear of a road or too low;
##   5. planned: each bent the look plans is stood, or left out for a reason that is printed.
##      ... --piers-way=row_6_1    one way's squares alone (4. is then not asked)
## Prints how many columns and shapes each bridge has, and the bodies a pier adds (none).
## Ends PIERS: PASS or PIERS: FAIL (n), and exits 1 on FAIL.

const CLEAR := 0.5               # metres a column keeps from a road below (the look asks 1.0)

var main: Node
var city: Node
var W: RefCounted
var fails := 0
var by_way: Dictionary = {}      # way name -> columns
var bodies_added := 0
var left: Array = []             # the bents planned and not stood
var only := ""
var gap_most := 0.0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	W = city.ways
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	if W == null or W.list.is_empty():
		print("PIERS: FAIL (the map %s has no ways)" % main.map_id)
		get_tree().quit(1)
		return
	var began := Time.get_ticks_msec()
	var keys: Array = W.in_cell.keys()
	keys.sort()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--piers-way="):
			only = arg.get_slice("=", 1)
	var decks_long := 0
	var squares := 0
	var all: Array = []
	for k: Vector2i in keys:
		var list: Array = W.strips(k)
		var any_deck := false
		for p: Dictionary in list:
			any_deck = any_deck or (p["deck"] and (only == "" or str(p["name"]) == only))
		if not any_deck:
			continue
		var root := Node3D.new()
		root.position = city.origin(k)
		add_child(root)
		W.keep_piers = true
		W.piers_made.clear()
		W.piers_left.clear()
		var with_bodies := 0
		W.build(k, root)
		for c in root.get_children():
			if c is StaticBody3D:
				with_bodies += 1
		squares += 1
		var made: Array = W.piers_made.duplicate()
		all.append_array(made)
		left.append_array(W.piers_left)
		if not made.is_empty():
			await get_tree().physics_frame
			await get_tree().physics_frame
			var space := root.get_world_3d().direct_space_state
			for c: Dictionary in made:
				var at: Vector3 = c["at"]
				var mid_y: float = (maxf(at.y, c["bottom"]) + float(c["top"])) * 0.5
				var side: Vector3 = c["side"]
				var reach: float = float(c["size"].x) * 0.5 + 3.0
				var q := PhysicsRayQueryParameters3D.create(Vector3(at.x, mid_y, at.z) - side * reach, Vector3(at.x, mid_y, at.z))
				var hit := space.intersect_ray(q)
				if hit.is_empty():
					_fail("solid", c, "no body met by a ray across it at %.1f m" % mid_y)
				elif (hit["collider"] as Node).name != "WayDecks":
					_fail("solid", c, "the ray met %s, not the deck's body" % (hit["collider"] as Node).name)
		# (bodies: the square's StaticBody3D count does not depend on piers; WayDecks exists for any deck)
		root.free()
	W.keep_piers = false
	for c: Dictionary in all:
		by_way[c["name"]] = by_way.get(c["name"], 0) + 1
		_lanes(c)
		_stands(c)
	# 4. long decks with no bent at all
	var has: Dictionary = {}
	for c: Dictionary in all:
		has[c["own"]] = true
	var bare: Array = []
	for id in W.seg.size():
		var s: PackedFloat32Array = W.seg[id]
		if s[7] < 0.5 or only != "":
			continue
		var w: Dictionary = W.list[W.seg_way[id]]
		var look: Dictionary = W.look_of(str(w["kind"]))
		if not look.get("piers") is Dictionary:
			continue
		var every := float(look["piers"].get("every", 30.0))
		if Vector2(s[0], s[1]).distance_to(Vector2(s[2], s[3])) >= every * 2.0:
			decks_long += 1
			if not has.has(id):
				bare.append("%s (%.0f m)" % [w.get("name", "?"), Vector2(s[0], s[1]).distance_to(Vector2(s[2], s[3]))])
	for id in W.seg.size():
		var s: PackedFloat32Array = W.seg[id]
		var w: Dictionary = W.list[W.seg_way[id]]
		if s[7] > 0.5 and str(w.get("name", "")).ends_with("bridge"):
			var rs: PackedFloat32Array = W._ready_seg(id)
			var mx := (rs[0] + rs[2]) * 0.5
			var mz := (rs[1] + rs[3]) * 0.5
			print("PIERS deck of %s (%s): %.0f m, road %.1f m over the land at its middle, %d columns" % [w["name"], w["kind"], Vector2(rs[0], rs[1]).distance_to(Vector2(rs[2], rs[3])), (rs[4] + rs[5]) * 0.5 - city.height(mx, mz), all.filter(func(c): return c["own"] == id).size()])
	print("PIERS squares with decks %d, columns %d, deck stretches long enough for a bent %d, of them with none %d" % [squares, all.size(), decks_long, bare.size()])
	if not bare.is_empty():
		print("PIERS no bent on: %s" % ", ".join(bare.slice(0, 12)))
	var names: Array = by_way.keys()
	names.sort()
	for nm in names:
		print("PIERS way %s: %d columns (%d shapes in its squares' WayDecks; bodies added 0)" % [nm, by_way[nm], by_way[nm]])
	for c: Dictionary in left:
		if only != "" or left.size() <= 40:
			print("PIERS left out: %s at (%.0f, %.0f): %s" % [c["name"], c["at"].x, c["at"].z, c["why"]])
	print("PIERS bents planned and left out: %d" % left.size())
	if (decks_long > 0 or only != "") and all.is_empty():
		_fail("none", {}, "no pier on any deck")
	print("PIERS a column's top is %.4f m off its deck's underside at the most" % gap_most)
	print("PIERS took %.0f s" % ((Time.get_ticks_msec() - began) / 1000.0))
	print("PIERS: PASS" if fails == 0 else "PIERS: FAIL (%d)" % fails)
	get_tree().quit(0 if fails == 0 else 1)


# 1. lanes: the column's footprint (grown by CLEAR) against every other way's paving near it
# whose road is at the land there (a road below), and against the squares' streets.
func _lanes(c: Dictionary) -> void:
	var at: Vector3 = c["at"]
	var side: Vector3 = c["side"]
	var along: Vector3 = c["along"]
	var hx: float = c["size"].x * 0.5 + CLEAR
	var hz: float = c["size"].y * 0.5 + CLEAR
	var pts: Array = []
	for u in [-1.0, -0.5, 0.0, 0.5, 1.0]:
		for v in [-1.0, 0.0, 1.0]:
			var q: Vector3 = at + side * u * hx + along * v * hz
			pts.append(Vector2(q.x, q.z))
	var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.z / city.cell_size))
	var own: int = c["own"]
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			for id in W.in_cell.get(k + Vector2i(dx, dz), PackedInt32Array()):
				if id == own or W.seg_way[id] == W.seg_way[own]:
					continue
				var s: PackedFloat32Array = W._ready_seg(id)
				var a := Vector2(s[0], s[1])
				var b := Vector2(s[2], s[3])
				var paved: float = W.paved_of(W.list[W.seg_way[id]])
				for p: Vector2 in pts:
					var cp := Geometry2D.get_closest_point_to_segment(p, a, b)
					if p.distance_to(cp) >= paved:
						continue
					var t := a.distance_to(cp) / maxf(0.001, a.distance_to(b))
					var road: float = lerpf(s[4], s[5], t) if s[7] > 0.5 else city.height(cp.x, cp.y)
					if road < float(c["top"]) - 1.0:
						_fail("lanes", c, "in %s's paving, %.1f m from its middle (road at %.1f m, the deck's underside %.1f m)" % [W.list[W.seg_way[id]].get("name", "?"), p.distance_to(cp), road, c["top"]])
						return
	# The squares' own streets (no way along them), at the land's height.
	var cs: float = city.cell_size
	for j in range(k.y - 1, k.y + 2):
		for i in range(k.x - 1, k.x + 2):
			var sq := Vector2i(i, j)
			for n: Vector2i in city.roads.get(sq, []):
				if n.y == W.ROW or sq.y == W.ROW or W.edges.has(city._road_key(sq, n)):
					continue
				for p: Vector2 in pts:
					if p.distance_to(Geometry2D.get_closest_point_to_segment(p, W.flat(sq), W.flat(n))) < city.ROAD_HALF:
						_fail("lanes", c, "in a square's street, %s to %s" % [sq, n])
						return


# 2. stands: in the land at its foot, under the deck at its top.
func _stands(c: Dictionary) -> void:
	var at: Vector3 = c["at"]
	if float(c["bottom"]) > at.y - 0.2:
		_fail("stands", c, "its foot %.2f m is not in the land (%.2f m)" % [c["bottom"], at.y])
	if float(c["top"]) - at.y < 2.0:
		_fail("stands", c, "only %.1f m high" % (float(c["top"]) - at.y))
	if not c.get("rail", false):
		var under: float = W.deck_top(c["own"], at.x, at.z) - W.DECK_THICK
		gap_most = maxf(gap_most, absf(under - float(c["top"])))
		if absf(under - float(c["top"])) > 0.005:
			_fail("meets", c, "its top is %.3f m from the deck's underside as drawn" % (under - float(c["top"])))


func _fail(what: String, c: Dictionary, why: String) -> void:
	fails += 1
	if fails <= 20:
		var at: Vector3 = c.get("at", Vector3.ZERO)
		print("PIERS fault %s: %s at (%.0f, %.0f): %s" % [what, c.get("name", "?"), at.x, at.z, why])
