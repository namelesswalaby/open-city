extends Node
## Check: a railway over water stands on a bridge (item 364; walaby, 2026-12-09 13:00, riding the
## Quarry Branch at night: the line ran across a wide water "as a thin dark strip lying on it, with no
## deck, piers or rails standing up from the water"). The branch's deck over the east river was drawn
## as a bare slab: core/ways.gd gave a rail deck no piers and no sides.
##     -- --host --railbridge --map=base:region --port=24601       (no window; well under a minute)
##     ... --railbridge-break=bare     a rail deck the bare slab again: "piers" and "parapet" must FAIL
## Every rail piece of the map's lines that lies over water (the land under it below the water there)
## has its squares built as the game builds them (core/ways.gd build(), into a node of this tool's own,
## freed again), and:
##   over      every line's stretch over water is a deck (an open stretch laid on the water is the
##             fault the item names; none today)
##   piers     every run of deck over water longer than twice its look's "every" has a bent standing
##             in the water (a column's foot on the river's bed, below the water's surface), and no
##             gap between bents (or a bent and the bank) over the water is longer than 2.5 "every"
##   stands    each rail column's foot is in the land or the bed, its top at the deck's underside (to
##             5 cm), and it stands at least the look's min_height
##   parapet   each deck piece over water has its two parapets in the deck's body, their inner faces
##             clear of the trains (half the track spacing plus 1.6 m from the line's middle)
##   solid     a ray across each rail column at half its height meets the square's WayDecks
## Then it lists every place a line or a way crosses water ("RAILBRIDGE crossing ..."): whether it is
## on a deck, how long, and how many columns stand in the water, for later items one at a time.
## Ends RAILBRIDGE: PASS or RAILBRIDGE: FAIL (n).

var main: Node
var city: Node
var W: RefCounted
var fails := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	W = city.ways
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	if W == null or W.lines == null or W.lines.list.is_empty():
		print("RAILBRIDGE: FAIL (the map %s has no lines)" % main.map_id)
		get_tree().quit()
		return
	var began := Time.get_ticks_msec()
	# The rail pieces over water, and the runs of them.
	var wet_cells: Dictionary = {}
	var runs: Array = []                 # {name, from, to (metres along), deck (all of it), pieces}
	for r in W.rail.size():
		var e: Dictionary = W.rail[r]
		var a: Vector3 = e["a"]
		var b: Vector3 = e["b"]
		var wet := false
		for t: float in [0.0, 0.25, 0.5, 0.75, 1.0]:
			var q := a.lerp(b, t)
			if _wet(q.x, q.z):
				wet = true
		if not wet:
			continue
		var line: Dictionary = W.lines.list[e["line"]]
		var d0: float = line["dist"][int(e["at"])]
		var d1: float = line["dist"][int(e["at"]) + 1]
		if not e["deck"]:
			_fail("over", "%s is laid on the water, not on a deck, from %.0f m to %.0f m (%.0f, %.0f)" % [e["line"], d0, d1, a.x, a.z])
		if not runs.is_empty() and runs[-1]["name"] == e["line"] and absf(float(runs[-1]["to"]) - d0) < 0.01:
			runs[-1]["to"] = d1
			runs[-1]["deck"] = runs[-1]["deck"] and e["deck"]
		else:
			runs.append({"name": e["line"], "from": d0, "to": d1, "deck": e["deck"], "at": a})
		for k: Vector2i in W.rail_cell.keys():
			if W.rail_cell[k].has(r):
				wet_cells[k] = true
	# Build those squares, keeping the piers.
	var made: Array = []
	var parapets: Array = []             # [line, inner distance from the middle]
	var rail_pieces := 0
	var keys: Array = wet_cells.keys()
	keys.sort()
	for k: Vector2i in keys:
		var root := Node3D.new()
		root.position = city.origin(k)
		add_child(root)
		W.keep_piers = true
		W.piers_made.clear()
		W.build(k, root)
		var here: Array = W.piers_made.filter(func(c): return c.get("rail", false))
		made.append_array(here)
		for p: Dictionary in W.rail_strips(k):
			if p["deck"]:
				rail_pieces += 1
		for c in root.get_children():
			if c is StaticBody3D and c.name == "WayDecks":
				for s in c.get_children():
					if s is CollisionShape3D and s.has_meta("parapet"):
						var pts: PackedVector3Array = (s.shape as ConvexPolygonShape3D).points
						var mid := Vector3.ZERO
						for q in pts:
							mid += q
						mid = mid / pts.size() + root.position
						var near: Dictionary = W.lines.nearest(str(s.get_meta("rail")), mid.x, mid.z)
						var inner := INF
						for q in pts:
							var w: Vector3 = q + root.position
							inner = minf(inner, absf(float(W.lines.nearest(str(s.get_meta("rail")), w.x, w.z).get("off", 0.0))))
						if _wet(mid.x, mid.z):
							parapets.append([str(s.get_meta("rail")), inner, near.get("along", 0.0)])
		if not here.is_empty():
			await get_tree().physics_frame
			await get_tree().physics_frame
			var space := root.get_world_3d().direct_space_state
			for c: Dictionary in here:
				var at: Vector3 = c["at"]
				var mid_y: float = (maxf(at.y, c["bottom"]) + float(c["top"])) * 0.5
				var side: Vector3 = c["side"]
				var reach: float = float(c["size"].x) * 0.5 + 0.6
				var q := PhysicsRayQueryParameters3D.create(Vector3(at.x, mid_y, at.z) - side * reach, Vector3(at.x, mid_y, at.z))
				var hit := space.intersect_ray(q)
				if hit.is_empty():
					_fail("solid", "%s's column at (%.0f, %.0f): no body met by a ray across it at %.1f m" % [c["name"], at.x, at.z, mid_y])
				elif (hit["collider"] as Node).name != "WayDecks":
					_fail("solid", "%s's column at (%.0f, %.0f): the ray met %s, not the deck's body" % [c["name"], at.x, at.z, (hit["collider"] as Node).name])
		root.free()
	W.keep_piers = false
	# stands
	for c: Dictionary in made:
		var line: Dictionary = W.lines.list[c["name"]]
		var look: Dictionary = line["form"].get("look", {})
		var min_h := float(look.get("piers", {}).get("min_height", 2.5))
		var at: Vector3 = c["at"]
		var floor_y: float = W.lines.place_at(c["name"], float(c["d"])).y
		var want: float = floor_y + W.deck_lift - float(line["form"].get("deck_depth", 1.0))
		if float(c["bottom"]) > at.y - 0.2:
			_fail("stands", "%s's column at (%.0f, %.0f): its foot %.2f m is not in the land (%.2f m)" % [c["name"], at.x, at.z, c["bottom"], at.y])
		if absf(float(c["top"]) - want) > 0.05:
			_fail("stands", "%s's column at (%.0f, %.0f): its top %.2f m, the deck's underside %.2f m" % [c["name"], at.x, at.z, c["top"], want])
		if float(c["top"]) - at.y < min_h - 0.01:
			_fail("stands", "%s's column at (%.0f, %.0f): only %.1f m high" % [c["name"], at.x, at.z, float(c["top"]) - at.y])
	# piers: bents in the water along each run
	for run: Dictionary in runs:
		var line: Dictionary = W.lines.list[run["name"]]
		var look: Dictionary = line["form"].get("look", {})
		var every := float(look.get("piers", {}).get("every", 24.0))
		var bents: Array = []
		for c: Dictionary in made:
			if c["name"] == run["name"] and float(c["d"]) >= float(run["from"]) - every and float(c["d"]) <= float(run["to"]) + every:
				if not bents.has(snappedf(float(c["d"]), 0.01)):
					bents.append(snappedf(float(c["d"]), 0.01))
		bents.sort()
		var wet_bents := 0
		for c: Dictionary in made:
			if c["name"] == run["name"] and float(c["d"]) >= float(run["from"]) and float(c["d"]) <= float(run["to"]) and float(c["at"].y) < _water(c["at"].x, c["at"].z):
				wet_bents += 1
		var length: float = float(run["to"]) - float(run["from"])
		print("RAILBRIDGE run of %s over water from %.0f m to %.0f m (%.0f m, near (%.0f, %.0f)): %s, %d columns standing in the water, bents at %s" % [
			run["name"], run["from"], run["to"], length, run["at"].x, run["at"].z, "deck" if run["deck"] else "NOT a deck", wet_bents, str(bents)])
		if not run["deck"]:
			continue
		if length > 2.0 * every and wet_bents == 0:
			_fail("piers", "%s over water for %.0f m (from %.0f m) has no column standing in the water" % [run["name"], length, run["from"]])
		var edges: Array = [float(run["from"])]
		edges.append_array(bents.filter(func(d): return d > float(run["from"]) and d < float(run["to"])))
		edges.append(float(run["to"]))
		for j in edges.size() - 1:
			if edges[j + 1] - edges[j] > 2.5 * every:
				_fail("piers", "%s over water: a span of %.0f m with no bent (from %.0f m), over 2.5 x %.0f m" % [run["name"], edges[j + 1] - edges[j], edges[j], every])
	# parapet
	var wet_names: Dictionary = {}
	for run: Dictionary in runs:
		if run["deck"]:
			wet_names[run["name"]] = true
	for nm: String in wet_names:
		var form: Dictionary = W.lines.list[nm]["form"]
		var least := float(form.get("track_apart", 3.6)) * 0.5 + 1.6
		var mine: Array = parapets.filter(func(x): return x[0] == nm)
		var lefts := 0
		if mine.size() < 2:
			_fail("parapet", "%s's deck over water has %d parapet pieces (two or more wanted: one each side)" % [nm, mine.size()])
		for x: Array in mine:
			if float(x[1]) < least - 0.05:
				_fail("parapet", "%s's parapet at %.0f m is %.2f m from the middle, inside the trains' %.2f m" % [nm, x[2], x[1], least])
		lefts = mine.size()
		print("RAILBRIDGE %s: %d parapet pieces over the water, the nearest %.2f m from the middle (the trains need %.2f)" % [nm, lefts, mine.reduce(func(acc, x): return minf(acc, x[1]), INF), least])
	print("RAILBRIDGE squares built %d, deck pieces in them %d, rail columns %d" % [keys.size(), rail_pieces, made.size()])
	_crossings()
	print("RAILBRIDGE took %.0f s" % ((Time.get_ticks_msec() - began) / 1000.0))
	print("RAILBRIDGE: PASS" if fails == 0 else "RAILBRIDGE: FAIL (%d)" % fails)
	get_tree().quit()


# Every place a way or a line crosses water: runs of its stretches (sampled every 5 m) whose land is below
# the water there; for each, on a deck or not, how long, and its kind. A list for later items.
func _crossings() -> void:
	var out: Array = []
	for id in W.seg.size():
		var s: PackedFloat32Array = W._ready_seg(id)
		var w: Dictionary = W.list[W.seg_way[id]]
		var a := Vector2(s[0], s[1])
		var b := Vector2(s[2], s[3])
		var wet := 0.0
		var steps := maxi(1, ceili(a.distance_to(b) / 5.0))
		for i in steps + 1:
			var q := a.lerp(b, float(i) / steps)
			if _wet(q.x, q.y):
				wet += a.distance_to(b) / steps
		if wet > 0.0:
			out.append([str(w.get("name", "?")), str(w["kind"]), s[7] > 0.5, wet, (a + b) * 0.5])
	for r in W.rail.size():
		var e: Dictionary = W.rail[r]
		var a := Vector2(e["a"].x, e["a"].z)
		var b := Vector2(e["b"].x, e["b"].z)
		var wet := 0.0
		var steps := maxi(1, ceili(a.distance_to(b) / 5.0))
		for i in steps + 1:
			var q := a.lerp(b, float(i) / steps)
			if _wet(q.x, q.y):
				wet += a.distance_to(b) / steps
		if wet > 0.0:
			out.append([str(e["line"]), "line", bool(e["deck"]), wet, (a + b) * 0.5])
	# Join a name's pieces that lie within 60 m of each other into one crossing.
	var joined: Array = []
	for o: Array in out:
		var hit := false
		for j: Array in joined:
			if j[0] == o[0] and j[2] == o[2] and (j[4] as Vector2).distance_to(o[4]) < 60.0 + j[3] * 0.5:
				j[3] = float(j[3]) + float(o[3])
				hit = true
				break
		if not hit:
			joined.append(o.duplicate())
	var bare := 0
	for j: Array in joined:
		if not j[2]:
			bare += 1
		print("RAILBRIDGE crossing %s (%s) %s, %.0f m over water, near (%.0f, %.0f)" % [j[0], j[1], "on a deck" if j[2] else "ON THE WATER, no deck", j[3], j[4].x, j[4].y])
	print("RAILBRIDGE crossings %d, of them laid on the water with no deck %d" % [joined.size(), bare])


func _water(x: float, z: float) -> float:
	return city.water_over(Vector3(x, 1000.0, z))


func _wet(x: float, z: float) -> bool:
	return city.height(x, z) < _water(x, z) - 0.05


func _fail(what: String, why: String) -> void:
	fails += 1
	if fails <= 20:
		print("RAILBRIDGE fault %s: %s" % [what, why])
