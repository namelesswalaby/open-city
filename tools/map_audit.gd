extends Node
## Development tool: goes over every cell of the map looking for mistakes in its details.
##     -- --host --mapaudit        (needs no window: it reads the map, it does not build it)
## For each cell, as it really is on the map (turned, stood on its ground, its trees where
## its seed puts them), it looks for:
##   - a building or a fence run into a room you can walk into (buildings are otherwise
##     free to share space: a tower on a hall, a door on a shed, rocks in a heap);
##   - a car, a prop, a lot lamp, a tree or a piece of street furniture inside a building,
##     or two of them in the same space;
##   - something standing in front of a door you can walk through;
##   - a thing placed at the wrong height for what it is;
##   - anything under water (a thing on a steep bank is not looked for: the game moves
##     those to gentler ground when the block wakes, see city.off_the_bank);
##   - a tree growing out of a car park, a path or anything else painted on the ground;
##   - anything a block places out on the road;
##   - a telegraph wire that ends where no pole stands, a jetty that does not run from the
##     land out over deep water, a boat in the water or on a bank, reeds out of the shallows.
## One line per kind of mistake per block, with how many cells have it and the worst case.
## Ends with MAPAUDIT: PASS or FAIL (n). `--mapaudit=block_name` prints every case in one block.

const MapBuilder := preload("res://core/map_builder.gd")

const CAR_SIZES := {"base:sedan": Vector2(1.8, 4.2), "base:pickup": Vector2(1.9, 4.9), "base:van": Vector2(1.9, 4.9)}
const DEEP := 0.3                # two things share space if they are this far into each other
const TREE_R := 0.5              # a trunk, with a little room
const POST_R := 0.25
const DOOR_ROOM := 1.3           # this much clear ground is wanted outside a door
const POST_TALL := 5.0           # a post or a trunk reaches this high (a canopy above that clears it)

var main: Node
var city: Node
var found := {}                  # "block|what" -> {cells, worst, text}
var only := ""
var kinds := {}                  # kind of street furniture -> how many on the map
var poles := {}                  # where telegraph poles stand on the map, to the metre
var wires: Array = []            # [cell, from, to] of every wire
var rare := {}                   # "jetty", "boat" -> where the first few are, to go and look at
var counts := {"cells": 0, "buildings": 0, "things": 0, "lamps": 0, "trees": 0, "street": 0, "doors": 0}


func run(m: Node, block := "") -> void:
	main = m
	only = block
	while not main.in_game:
		await get_tree().physics_frame
	city = main.city
	var keys: Array = city.cells.keys()
	keys.sort()
	for k: Vector2i in keys:
		_cell(k)
	for wire in wires:                   # (a wire may end in the next cell, so this waits until every cell is seen)
		var to: Vector3 = wire[2]
		if not poles.has(Vector2i(roundi(to.x), roundi(to.z))):
			_note(wire[0], "a wire that ends where no pole stands", 1.0, "from (%.0f, %.0f) to (%.0f, %.0f) on the map" % [wire[1].x, wire[1].z, to.x, to.z])
	var lines: Array = found.keys()
	lines.sort()
	for key: String in lines:
		var f: Dictionary = found[key]
		print("MAPAUDIT FAIL: %s: %s (%d cell%s; worst at %s: %s)" % [key.get_slice("|", 0), key.get_slice("|", 1), f["cells"].size(), "" if f["cells"].size() == 1 else "s", f["at"], f["text"]])
	print("MAPAUDIT looked at %d cells: %d buildings, %d things, %d lot lamps, %d trees, %d pieces of street furniture, %d doors" % [counts["cells"], counts["buildings"], counts["things"], counts["lamps"], counts["trees"], counts["street"], counts["doors"]])
	var names: Array = kinds.keys()
	names.sort()
	print("MAPAUDIT street furniture by kind: ", ", ".join(names.map(func(n): return "%s %d" % [n, kinds[n]])))
	for kind: String in rare:
		print("MAPAUDIT the first %ss are at %s" % [kind, ", ".join(rare[kind])])
	print("MAPAUDIT: %s" % ("PASS" if found.is_empty() else "FAIL (%d)" % found.size()))
	await get_tree().create_timer(1.5).timeout      # (let the blocks round the spawn finish building: quitting under them crashes on the way out)
	get_tree().quit()


## A footprint: {x0, x1, z0, z1, y0, y1, name, kind}. Things at an odd angle get the square that holds them.
func _foot(name: String, kind: String, at: Vector3, half: Vector2, y0: float, y1: float) -> Dictionary:
	return {"name": name, "kind": kind, "x0": at.x - half.x, "x1": at.x + half.x, "z0": at.z - half.y, "z1": at.z + half.y, "y0": y0, "y1": y1, "at": at}


## How far two footprints are into each other (the lesser of the two ways across), 0 if apart.
func _into(a: Dictionary, b: Dictionary) -> float:
	var x := minf(a["x1"], b["x1"]) - maxf(a["x0"], b["x0"])
	var z := minf(a["z1"], b["z1"]) - maxf(a["z0"], b["z0"])
	var y := minf(a["y1"], b["y1"]) - maxf(a["y0"], b["y0"])
	if x <= 0.0 or z <= 0.0 or y <= 0.05:
		return 0.0
	return minf(x, z)


func _note(k: Vector2i, what: String, worst: float, text: String) -> void:
	var id := str(city.cells[k]["block_id"]).get_slice(":", 1)
	if only != "" and id == only:
		print("MAPAUDIT   %s %s: %s: %s" % [id, k, what, text])
	var key := "%s|%s" % [id, what]
	if not found.has(key):
		found[key] = {"cells": {}, "worst": -1.0, "at": k, "text": text}
	var f: Dictionary = found[key]
	f["cells"][k] = true
	if worst > f["worst"]:
		f["worst"] = worst
		f["at"] = k
		f["text"] = text


func _thing_foot(e: Dictionary, defs: Dictionary) -> Dictionary:
	var id := str(e.get("id", ""))
	var p: Array = e.get("pos", [0, 0, 0])
	var at := Vector3(p[0], p[1], p[2])
	var def: Dictionary = defs.get(id, {})
	var half := Vector2(0.4, 0.4)
	var tall := 1.0
	var middle := true               # its zero is its middle (props); a vehicle's is on the road under it
	if def.has("body"):
		var body: Array = def["body"]
		half = Vector2(float(body[0]), float(body[2])) * 0.5
		tall = 1.5
		middle = false
	elif str(def.get("shape", "")) == "box":
		var s: Array = def["size"]
		half = Vector2(float(s[0]), float(s[2])) * 0.5
		tall = float(s[1])
	elif def.has("radius"):
		half = Vector2.ONE * float(def["radius"])
		tall = float(def.get("height", float(def["radius"]) * 2.0))
	var yaw := fposmod(float(e.get("yaw", 0.0)), 180.0)
	if absf(yaw - 90.0) < 1.0:
		half = Vector2(half.y, half.x)
	elif yaw > 1.0 and yaw < 179.0:
		half = Vector2.ONE * half.length()
	var f := _foot(id.get_slice(":", 1), "thing", at, half, at.y - (tall * 0.5 if middle else 0.3), at.y + (tall * 0.5 if middle else tall - 0.3))
	f["tall"] = tall
	f["middle"] = middle
	f["vehicle"] = not middle
	return f


func _cell(k: Vector2i) -> void:
	counts["cells"] += 1
	var cell: Dictionary = city.cells[k]
	var level: bool = cell["level"]
	var block: Dictionary = city._on_land(k)
	var o: Vector3 = city.origin(k)
	var water: float = city.water_of(k)
	var defs: Dictionary = Mods.defs
	var half_cell: float = city.cell_size * 0.5
	var kerb: float = half_cell - city.ROAD_HALF

	# --- what stands here ---
	var buildings: Array = []
	for b in block.get("buildings", []):
		var p: Array = b.get("pos", [0, 0, 0])
		var s: Array = b.get("size", [10, 4, 10])
		var f := _foot(str(b.get("id", "building")), "building", Vector3(p[0], p[1], p[2]), Vector2(float(s[0]), float(s[2])) * 0.5, float(p[1]), float(p[1]) + float(s[1]))
		f["thin"] = minf(float(s[0]), float(s[2])) < 1.0
		f["data"] = b
		buildings.append(f)
	counts["buildings"] += buildings.size()
	var things: Array = []
	for e in block.get("entities", []):
		things.append(_thing_foot(e, defs))
	counts["things"] += things.size()
	var posts: Array = []
	for p in cell["block"].get("lamps", []):
		posts.append(_post(o, "lot lamp", "lamp", p[0], p[1], POST_R))
	counts["lamps"] += posts.size()
	if cell["block"].get("pavement_ring", true):
		var r: float = kerb - 0.4
		for q in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)]:
			posts.append(_post(o, "street lamp", "lamp", q.x * r, q.y * r, POST_R))
	for t in city.street_things(k):
		var at: Vector3 = t["xform"].origin
		posts.append(_post(o, str(t["id"]).get_slice(":", 1), "street", at.x, at.z, 0.5))
		counts["street"] += 1
		var kind := str(t["id"]).get_slice(":", 1)
		kinds[kind] = int(kinds.get(kind, 0)) + 1
		var w: Vector3 = o + at
		var wet: float = city.water_of(k)
		var land_here: float = city.height(w.x, w.z)
		match kind:
			"telegraph_pole":
				poles[Vector2i(roundi(w.x), roundi(w.z))] = true
				if t.has("wire_to"):
					var to: Vector3 = o + t["wire_to"].origin
					wires.append([k, w, to])
					if w.distance_to(to) > 45.0:
						_note(k, "a wire longer than the gap between poles", w.distance_to(to), "from (%.1f, %.1f) to (%.1f, %.1f)" % [at.x, at.z, to.x - o.x, to.z - o.z])
			"jetty":
				var out: Vector3 = t["xform"].basis.z
				var end: float = city.height(w.x + out.x * 12.0, w.z + out.z * 12.0)
				if end > wet - 0.8 or land_here < wet - 0.2 or absf(w.y - wet - 0.45) > 0.3:
					_note(k, "jetty that does not run from the land out over deep water", end - wet, "at (%.1f, %.1f): the ground is %.1f m from the water's level where it starts and %.1f m at its end; its deck is %.2f m over the water" % [at.x, at.z, land_here - wet, end - wet, w.y - wet])
			"boat":
				if land_here < wet + 0.1 or t["xform"].basis.y.y < 0.9:
					_note(k, "boat in the water or on a bank", wet - land_here, "at (%.1f, %.1f): the ground is %.1f m above the water, the boat leans %.0f degrees" % [at.x, at.z, land_here - wet, rad_to_deg(acos(clampf(t["xform"].basis.y.y, -1.0, 1.0)))])
			"reeds":
				if land_here < wet - 0.5 or land_here > wet + 0.4:
					_note(k, "reeds out of the shallows", absf(land_here - wet), "at (%.1f, %.1f): the ground is %.1f m from the water's level" % [at.x, at.z, land_here - wet])
			_:
				if t.has("placed") and land_here < wet - 1.0:
					_note(k, "%s deep under water" % kind, wet - land_here, "at (%.1f, %.1f)" % [at.x, at.z])
		if ["jetty", "boat"].has(kind) and (rare.get(kind, []) as Array).size() < 6:
			rare[kind] = rare.get(kind, []) + ["(%.0f, %.0f)" % [o.x + at.x, o.z + at.z]]
	var trees: Array = []
	for s in cell["block"].get("scatter", []):
		if str(s.get("kind", "tree")) != "tree":
			continue
		if s.get("anywhere", false):
			continue                            # the block says these stand wherever they fall
		for spot in city.scatter_spots(k, s):
			trees.append(_post(o, "tree", "tree", spot[0].x, spot[0].z, TREE_R))
	counts["trees"] += trees.size()

	# --- something built into a room you can walk into ---
	for a: Dictionary in buildings:
		if not a["data"].get("enterable", false):
			continue
		var room := _foot(a["name"], "room", a["at"], Vector2(a["x1"] - a["x0"], a["z1"] - a["z0"]) * 0.5 - Vector2.ONE * 0.4, a["y0"] + 0.3, a["y1"] - 0.6)
		for b: Dictionary in buildings:
			if b == a:
				continue
			var d := _into(room, b)
			if d > DEEP:
				_note(k, "something built into a room", d, "%s is %.1f m into the inside of %s" % [b["name"], d, a["name"]])

	# --- things in buildings, things in things ---
	for t: Dictionary in things:
		for b: Dictionary in ([] if cell["block"].has("scene") else buildings):      # (a scene's rooms are in its model, not its data)
			var d := _into(t, b)
			if b["data"].get("enterable", false) and t["x0"] > b["x0"] and t["x1"] < b["x1"] and t["z0"] > b["z0"] and t["z1"] < b["z1"]:
				continue                        # it is in the room
			if d > DEEP * 0.5:
				_note(k, "%s inside a building" % t["name"], d, "%s at (%.1f, %.1f) is %.1f m into %s" % [t["name"], t["at"].x, t["at"].z, d, b["name"]])
	for i in things.size():
		for j in range(i + 1, things.size()):
			var d := _into(things[i], things[j])
			if things[i]["name"] == "plank" or things[j]["name"] == "plank" or absf(things[i]["at"].y - things[j]["at"].y) > 0.5:
				continue                        # a heap of planks; one thing stacked on another
			if d > DEEP * 0.5:
				_note(k, "two things in the same space", d, "%s at (%.1f, %.1f) and %s at (%.1f, %.1f), %.1f m into each other" % [things[i]["name"], things[i]["at"].x, things[i]["at"].z, things[j]["name"], things[j]["at"].x, things[j]["at"].z, d])

	# --- posts and trees in buildings, on things, on each other ---
	for p: Dictionary in posts + trees:
		for b: Dictionary in buildings:
			var d := _into(p, b)
			if d > 0.1:
				_note(k, "%s inside a building" % p["name"], d, "%s at (%.1f, %.1f) is %.1f m into %s" % [p["name"], p["at"].x, p["at"].z, d, b["name"]])
		for t: Dictionary in things:
			var d := _into(p, t)
			if d > 0.1 and not Mods.data("street").get("base:" + str(p["name"]), {}).get("holds", false):      # (a trolley bay is there to have trolleys in it: its file says "holds": true)
				_note(k, "%s where a thing stands" % p["name"], d, "%s at (%.1f, %.1f) is %.1f m into the %s" % [p["name"], p["at"].x, p["at"].z, d, t["name"]])
	for i in posts.size():
		for q: Dictionary in posts.slice(i + 1) + trees:
			var d := _into(posts[i], q)
			if d > 0.1:
				_note(k, "%s and %s in the same place" % [posts[i]["name"], q["name"]], d, "at (%.1f, %.1f) and (%.1f, %.1f)" % [posts[i]["at"].x, posts[i]["at"].z, q["at"].x, q["at"].z])

	# --- doors ---
	for b: Dictionary in buildings:
		var data: Dictionary = b["data"]
		if not data.get("enterable", false):
			continue
		var p: Vector3 = b["at"]
		var size := Vector3(b["x1"] - b["x0"], 0, b["z1"] - b["z0"])
		for w in MapBuilder._walls(size):
			for op in data.get("openings", []):
				if str(op.get("wall", "south")) != w["name"] or float(op.get("sill", 0.0)) > 0.3 or op.has("glass"):
					continue
				counts["doors"] += 1
				var out: Vector3 = (w["at"] as Vector3).normalized()
				var mid: Vector3 = p + w["at"] + (w["along"] as Vector3) * float(op.get("center", 0)) + out * (DOOR_ROOM * 0.5 + 0.05)
				var wide := float(op.get("width", 1.4)) * 0.5
				var room := Vector2(wide, DOOR_ROOM * 0.5) if absf(out.z) > 0.5 else Vector2(DOOR_ROOM * 0.5, wide)
				var step := _foot("door", "door", mid, room, p.y + 0.2, p.y + 1.8)
				for other: Dictionary in buildings + things + posts + trees:
					if other == b:
						continue
					var d := _into(step, other)
					if d > 0.15:
						_note(k, "a door with something in front of it", d, "the %s door of %s has %s %.1f m into its way" % [w["name"], b["name"], other["name"], d])

	# --- heights, slopes, water, the road ---
	for t: Dictionary in things:
		var at: Vector3 = t["at"]
		var land: float = city.height(o.x + at.x, o.z + at.z) - o.y
		var on_top := false
		for b: Dictionary in buildings:
			if at.x > b["x0"] and at.x < b["x1"] and at.z > b["z0"] and at.z < b["z1"] and at.y > b["y1"] - 0.1:
				on_top = true
		for under: Dictionary in things:
			if under != t and _into(_foot("", "", at, Vector2.ONE * 0.2, under["y0"], under["y1"] + 0.3), under) > 0.0 and at.y > under["at"].y + 0.2:
				on_top = true                   # stacked on another thing
		var want: float = land + (0.3 if t["vehicle"] else t["tall"] * 0.5)
		if not on_top and absf(at.y - want) > 0.35 and not t["name"] in ["plank", "ball", "glass_pane"] and not _in_a_room(t, buildings):
			_note(k, "%s at the wrong height" % t["name"], absf(at.y - want), "%s at (%.1f, %.1f) is %.2f m %s where it would rest" % [t["name"], at.x, at.z, absf(at.y - want), "above" if at.y > want else "below"])
		if city.height(o.x + at.x, o.z + at.z) < water + 0.2:
			_note(k, "%s under water" % t["name"], water - city.height(o.x + at.x, o.z + at.z), "%s at (%.1f, %.1f)" % [t["name"], at.x, at.z])
		if maxf(absf(at.x), absf(at.z)) > kerb + 0.5 and (city._side_has_road(k, 0) or city._side_has_road(k, 1) or city._side_has_road(k, 2) or city._side_has_road(k, 3)):
			_note(k, "%s out past the kerb" % t["name"], maxf(absf(at.x), absf(at.z)), "%s at (%.1f, %.1f)" % [t["name"], at.x, at.z])
	for b: Dictionary in buildings:
		if b["at"].y > 0.5 + (city.height(o.x + b["at"].x, o.z + b["at"].z) - o.y) or b["thin"]:
			continue
		if maxf(maxf(absf(b["x0"]), absf(b["x1"])), maxf(absf(b["z0"]), absf(b["z1"]))) > kerb + 0.3:
			var side := 1 if b["x1"] > kerb + 0.3 else (0 if b["x0"] < -kerb - 0.3 else (3 if b["z1"] > kerb + 0.3 else 2))
			if city._side_has_road(k, side):
				_note(k, "a building out over the road", 1.0, "%s reaches (%.1f..%.1f, %.1f..%.1f); the kerb is at %.0f" % [b["name"], b["x0"], b["x1"], b["z0"], b["z1"], kerb])
	for p: Dictionary in trees:
		for q in cell["block"].get("paint", []):
			var qp: Array = q.get("pos", [0, 0, 0])
			var qs: Array = q.get("size", [1, 0, 1])
			if absf(p["at"].x - qp[0]) < qs[0] * 0.5 and absf(p["at"].z - qp[2]) < qs[2] * 0.5:
				var c: Color = city._rgb(q.get("color", "#808080"))
				if q.get("plant", c.g > maxf(c.r, c.b) * 1.08):
					continue                    # grass
				_note(k, "tree on painted ground", minf(qs[0], qs[2]), "tree at (%.1f, %.1f) stands on the %s paint at (%.1f, %.1f), %.1f by %.1f m" % [p["at"].x, p["at"].z, q.get("color", ""), qp[0], qp[2], qs[0], qs[2]])
	for p: Dictionary in trees + posts:
		var at: Vector3 = p["at"]
		if p["kind"] == "street" or p["name"] == "street lamp":
			continue
		var side := -1
		if at.x > kerb:
			side = 1
		elif at.x < -kerb:
			side = 0
		elif at.z > kerb:
			side = 3
		elif at.z < -kerb:
			side = 2
		if side >= 0 and city._side_has_road(k, side):
			_note(k, "%s in the road" % p["name"], maxf(absf(at.x), absf(at.z)), "%s at (%.1f, %.1f); the kerb is at %.0f" % [p["name"], at.x, at.z, kerb])


## A post, a trunk or a piece of street furniture standing on the ground at (x, z).
func _post(o: Vector3, name: String, kind: String, x: float, z: float, r: float) -> Dictionary:
	var land: float = city.height(o.x + x, o.z + z) - o.y
	return _foot(name, kind, Vector3(x, land, z), Vector2.ONE * r, land + 0.1, land + POST_TALL)


func _in_a_room(t: Dictionary, buildings: Array) -> bool:
	for b: Dictionary in buildings:
		if b["data"].get("enterable", false) and t["at"].x > b["x0"] and t["at"].x < b["x1"] and t["at"].z > b["z0"] and t["at"].z < b["z1"]:
			return true
	return false
