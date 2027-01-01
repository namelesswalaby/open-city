extends RefCounted
## Turns a map data file into ground, buildings, and a list of things to spawn.
## Buildings marked "enterable" get real walls, door and window gaps, and a room inside.

const Look := preload("res://core/look.gd")
const BuildingDetail := preload("res://core/building_detail.gd")
const Batch := preload("res://core/batch.gd")
const WALL := 0.25
const MAX_ROOM_LIGHTS := 12      # however big the room


## Builds everything that never moves. Runs on every player's machine.
## All the buildings become one mesh with one material, "Buildings" (see building_detail.gd);
## What you bump into: a building you walk into is its own body, named after it; the rest of
## a block's buildings share one body, "BuildingSolid" (see _fold).
static func build_static(map: Dictionary, world: Node3D) -> void:
	var job := build_begin(map, world)
	while not build_more(job, 1 << 40):
		pass


## build_static over several frames (item 60: a block of bungalows was 12 to 13 ms in one, past
## the frame's 12): build_begin makes the ground and the list; each build_more makes buildings
## one after another until `usec` has gone (at least one; 0 or less: just one), and the last
## call joins them into the one mesh. True once that is done. job["part_ms"] / job["part"] say
## the slowest single part (a building, or the joining), job["longest_ms"] the longest call.
static func build_begin(map: Dictionary, world: Node3D) -> Dictionary:
	var job := {"world": world, "list": [], "next": 0, "all": BuildingDetail.sink(), "done": false,
		"part_ms": 0.0, "part": "", "longest_ms": 0.0, "steps": 0}
	if map.has("ground"):
		var ground: Dictionary = map["ground"]
		var g_size := _v3(ground.get("size"), Vector3(160, 1, 160))
		var g_body := StaticBody3D.new()
		g_body.name = "Ground"
		world.add_child(g_body)
		_box(g_body, Vector3(0, -0.5, 0), Vector3(g_size.x, 1.0, g_size.z), _mat(ground.get("color", "#3a3a3d")), true)

	# A block's "paint" (pavements, parking lines) is drawn by the ground itself; see core/city.gd.
	job["all"]["offered"] = map.get("facades", [])      # the facades this block's buildings choose among
	for b in map.get("buildings", []):
		if not b.get("piece", false):      # (a piece of a block scene is its own building: see block_scene.gd)
			job["list"].append(b)
	return job


static func build_more(job: Dictionary, usec: int) -> bool:
	var began := Time.get_ticks_usec()
	while not job["done"]:
		var t := Time.get_ticks_usec()
		var name := "joining"
		var list: Array = job["list"]
		if int(job["next"]) < list.size():
			var b: Dictionary = list[int(job["next"])]
			name = str(b.get("id", "building"))
			_building(b, job["world"], job["all"])
			job["next"] = int(job["next"]) + 1
		else:
			BuildingDetail.finish(job["all"], job["world"])
			job["done"] = true
		var ms := (Time.get_ticks_usec() - t) / 1000.0
		if ms > float(job["part_ms"]):
			job["part_ms"] = ms
			job["part"] = name
		if usec <= 0 or Time.get_ticks_usec() - began >= usec:
			break
	job["steps"] = int(job["steps"]) + 1
	job["longest_ms"] = maxf(float(job["longest_ms"]), (Time.get_ticks_usec() - began) / 1000.0)
	return job["done"]


static func _building(b: Dictionary, world: Node3D, all: Dictionary) -> void:
	var size := _v3(b.get("size"), Vector3(10, 4, 10))   # width, height, depth
	var body := StaticBody3D.new()
	body.name = str(b.get("id", "building"))
	body.position = _v3(b.get("pos"), Vector3.ZERO)
	if b.get("enterable", false):
		world.add_child(body)
	# (one you cannot walk into is built off the tree and folded into the block's one body: _fold)
	all["at"] = body.position
	all["body"] = body
	var wall := Color.from_string(str(b.get("color", "#9a8f7d")), Color.GRAY)
	all["style"] = BuildingDetail.facade_place(b, size, all.get("offered", []))
	body.set_meta("facade", all["style"])

	if not b.get("enterable", false):
		# A solid block. Unless told otherwise it gets rows of painted-on windows.
		if b.get("windows", true) or all["style"] > 0:
			BuildingDetail.window_box(all, b, size, wall, b.get("windows", true))
		else:
			BuildingDetail.box(all, Vector3(0, size.y * 0.5, 0), size, wall, true)
		# Footings, so a building at the edge of a bank never shows a gap underneath.
		if b.get("footing", true):
			BuildingDetail.box(all, Vector3(0, -1.0, 0), Vector3(size.x, 2.0, size.z), wall.darkened(0.35), true)
		BuildingDetail.add(b, body, size, all)      # roof, door, trim: see building_detail.gd
		_fold(body, world, all)
		return

	all["outer"] = Vector3(size.x * 0.5, 0.0, size.z * 0.5)
	for w in _walls(size):
		var openings: Array = []
		for o in b.get("openings", []):
			if str(o.get("wall", "south")) == w["name"]:
				openings.append(o)
		openings.sort_custom(func(x, y): return float(x.get("center", 0)) < float(y.get("center", 0)))
		var cursor: float = -w["length"] * 0.5
		for o in openings:
			var half := float(o.get("width", 1.4)) * 0.5
			var left := float(o.get("center", 0)) - half
			var right := float(o.get("center", 0)) + half
			var sill := float(o.get("sill", 0.0))
			var top := sill + float(o.get("height", 2.2))
			if left > cursor:
				_wall_piece(all, w, cursor, left, 0.0, size.y, wall)
			if top < size.y:
				_wall_piece(all, w, left, right, top, size.y, wall)
			if sill > 0.0:
				_wall_piece(all, w, left, right, 0.0, sill, wall)
			cursor = right
		if cursor < w["length"] * 0.5:
			_wall_piece(all, w, cursor, w["length"] * 0.5, 0.0, size.y, wall)

	_inner_walls(b, size, all, wall)
	# Roof, a ceiling under it, floor paint, and lamps on the ceiling.
	BuildingDetail.box(all, Vector3(0, size.y + 0.1, 0), Vector3(size.x, 0.2, size.z), Color.from_string("#4b4b4b", Color.GRAY), true)
	BuildingDetail.box(all, Vector3(0, size.y - 0.03, 0), Vector3(size.x - WALL * 2, 0.02, size.z - WALL * 2), Color.from_string(str(b.get("ceiling_color", "#cdc8ba")), Color.GRAY), false)
	BuildingDetail.box(all, Vector3(0, 0.02, 0), Vector3(size.x - WALL * 2, 0.01, size.z - WALL * 2), Color.from_string(str(b.get("floor_color", "#6f6a60")), Color.GRAY), false)
	_room_lights(b, body, size)
	BuildingDetail.add(b, body, size, all)


## Fewer bodies (Iteration 182): every building of a block that nobody walks into (a house,
## a garage, each piece of a hedge or a washing line) puts its solid boxes into one body of
## the block's, "BuildingSolid", instead of being a body of its own. The physics engine holds
## a fixed number of bodies (tools/bodies.gd), and a block of houses had come to 30 of them;
## shapes in one body cost nothing of that. The boxes keep their places exactly, so a car or a
## person meets the same walls. The building stays in the tree as a plain Node3D with its own
## name, place and metadata (what it draws, the "facade" it wears, and "shapes": how many
## boxes it gave the block's body), so whatever finds a building by its id still finds it.
static func _fold(body: StaticBody3D, world: Node3D, all: Dictionary) -> void:
	var solid: StaticBody3D = all.get("solid")
	if solid == null or solid.get_parent() != world:
		solid = StaticBody3D.new()
		solid.name = "BuildingSolid"
		world.add_child(solid)
		all["solid"] = solid
	var stand := Node3D.new()
	stand.name = body.name
	stand.transform = body.transform
	for key in body.get_meta_list():
		stand.set_meta(key, body.get_meta(key))
	var shapes := 0
	for c in body.get_children():
		body.remove_child(c)
		if c is CollisionShape3D:
			c.transform = body.transform * c.transform
			solid.add_child(c)
			shapes += 1
		else:
			stand.add_child(c)
	stand.set_meta("shapes", shapes)
	body.free()
	world.add_child(stand)


## Walls inside a building, which make its one room into several. In a building's data:
##   "walls": [ {"from": [x, z], "to": [x, z],                      (metres from the building's middle; straight along x or z)
##               "doors": [{"at": 3.0, "width": 1.1, "height": 2.2}],   (gaps: "at" is the middle of the gap, in metres from "from")
##               "height": 3.0, "color": "#d8d2c4"} ]               (optional: to the ceiling, and a lighter shade of the outer wall)
const INNER_WALL := 0.16
const MAX_SMALL_LIGHTS := 6
static func _inner_walls(b: Dictionary, size: Vector3, all: Dictionary, wall: Color) -> void:
	for w in b.get("walls", []):
		var from := Vector2(float(w["from"][0]), float(w["from"][1]))
		var run := Vector2(float(w["to"][0]), float(w["to"][1])) - from
		var length := run.length()
		if length < 0.2 or (absf(run.x) > 0.01 and absf(run.y) > 0.01):
			push_warning("MapBuilder: an inner wall of '%s' is not straight along x or z; skipped." % b.get("id", "?"))
			continue
		var along := run / length
		var top := minf(float(w.get("height", size.y)), size.y - 0.04)
		var colour := Color.from_string(str(w.get("color", b.get("inner_color", ""))), wall.lightened(0.25))
		var doors: Array = w.get("doors", []).duplicate()
		doors.sort_custom(func(x, y): return float(x.get("at", 0)) < float(y.get("at", 0)))
		var pieces: Array = []      # [from, to, bottom, top] along the wall
		var cursor := 0.0
		for d in doors:
			var half := float(d.get("width", 1.1)) * 0.5
			var left := clampf(float(d.get("at", 0.0)) - half, 0.0, length)
			var right := clampf(float(d.get("at", 0.0)) + half, 0.0, length)
			if left > cursor:
				pieces.append([cursor, left, 0.0, top])
			var lintel := float(d.get("height", 2.2))
			if lintel < top:
				pieces.append([left, right, lintel, top])
			cursor = maxf(cursor, right)
		if cursor < length:
			pieces.append([cursor, length, 0.0, top])
		for p in pieces:
			var mid: Vector2 = from + along * ((p[0] + p[1]) * 0.5)
			var long: float = p[1] - p[0]
			var box_size := Vector3(long if along.x != 0.0 else INNER_WALL, p[3] - p[2], INNER_WALL if along.x != 0.0 else long)
			BuildingDetail.box(all, Vector3(mid.x, (p[2] + p[3]) * 0.5, mid.y), box_size, colour, true)


## A room's lamps: rows of fittings on the ceiling, as many as the room's size asks for (one
## for a small room, MAX_ROOM_LIGHTS at most), each casting light just as far as its own
## part of the room, so little of it shows through the walls. In a building's data:
##   "lights": {"spacing": 9, "energy": 1.0, "color": "#ffe6bf"}      (each optional)
##   "lights": false                                                   (an unlit room)
## Rooms closed off by inner walls get little of that light, so each can have a lamp of its own:
##   "lights": {"rooms": [[x, z], [x, z, height]], "room_reach": 5.5}  (metres from the building's middle; a
##                                                                      height hangs the lamp lower than the ceiling)
## The lamps are named RoomLight0, RoomLight1, ... and are in the group "room_lights"; the
## city switches off those of far-off blocks.
static func _room_lights(b: Dictionary, body: Node3D, size: Vector3) -> void:
	var want = b.get("lights", {})
	if want is bool and not want:
		return
	var o: Dictionary = want if want is Dictionary else {}
	var spacing := maxf(float(o.get("spacing", 9.0)), 2.0)
	var inner := Vector2(size.x - WALL * 2, size.z - WALL * 2)
	var nx := maxi(1, roundi(inner.x / spacing))
	var nz := maxi(1, roundi(inner.y / spacing))
	while nx * nz > MAX_ROOM_LIGHTS:      # too many: thin out whichever way they stand closer
		if nz == 1 or (nx > 1 and inner.x / nx < inner.y / nz):
			nx -= 1
		else:
			nz -= 1
	var colour := Color.from_string(str(o.get("color", "#ffe6bf")), Color.WHITE)
	# A lamp lights its own part of the floor: far enough to reach that part's corners.
	var reach := Vector3(inner.x / nx * 0.5, size.y - 0.5, inner.y / nz * 0.5).length() + 1.5
	# Light thins with distance, so a lamp on a high ceiling has to be stronger to light the floor the same.
	var energy := float(o.get("energy", 1.0)) * 1.7 * clampf(size.y / 3.0, 1.0, 3.5)
	var fittings: Array = []
	for j in nz:
		for i in nx:
			var at := Vector3((i + 0.5) / nx * inner.x - inner.x * 0.5, size.y - 0.08, (j + 0.5) / nz * inner.y - inner.y * 0.5)
			_room_lamp(body, j * nx + i, at, reach, energy, colour)
			fittings.append(Transform3D(Basis(), at))
	var rooms: Array = o.get("rooms", [])
	var room_reach := float(o.get("room_reach", 5.5))
	for r in mini(rooms.size(), MAX_SMALL_LIGHTS):
		var spot: Array = rooms[r]
		var top := minf(float(spot[2]) if spot.size() > 2 else size.y, size.y) - 0.08
		var at := Vector3(float(spot[0]), top, float(spot[1]))
		_room_lamp(body, nx * nz + r, at, room_reach, float(o.get("energy", 1.0)) * 1.7 * clampf(top / 3.0, 1.0, 3.5) * 0.8, colour)
		fittings.append(Transform3D(Basis(), at))
	var shown := Batch.many(fitting_mesh(colour), fittings)
	shown.name = "RoomLamps"
	shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	body.add_child(shown)


static var _fitting_meshes: Dictionary = {}      # lamp colour ("rrggbb") -> the fitting's mesh


## The ceiling lamp's fitting in a lamp colour: one mesh (and its glowing material) for every
## room lit that colour, made once. Shared, so never tinted or switched one at a time; the kept
## city names it "fitting:<rrggbb>" (core/baked.gd).
static func fitting_mesh(colour: Color) -> Mesh:
	var key := colour.to_html(false)
	if not _fitting_meshes.has(key):
		var mesh := BoxMesh.new()
		mesh.size = Vector3(1.3, 0.07, 0.34)
		mesh.material = Look.mat(Color(0.95, 0.93, 0.88), {"glow": colour, "glow_power": 2.2})
		_fitting_meshes[key] = mesh
	return _fitting_meshes[key]


static func _room_lamp(body: Node3D, n: int, at: Vector3, reach: float, energy: float, colour: Color) -> void:
	var lamp := OmniLight3D.new()
	lamp.name = "RoomLight%d" % n
	lamp.position = at - Vector3(0, 0.42, 0)
	lamp.omni_range = reach
	lamp.light_energy = energy
	lamp.light_color = colour
	lamp.add_to_group("room_lights")
	body.add_child(lamp)


## A block given quarter turns (0-3), as a new data file would describe it. Everything
## with a position goes round the centre of the block: buildings and their doors and
## rooms, things, paint, lamps, street things, paths, scatter.
static func turned(block: Dictionary, turns: int) -> Dictionary:
	turns = posmod(turns, 4)
	if turns == 0:
		return block
	var out: Dictionary = block.duplicate(true)
	for n in turns:
		for b in out.get("buildings", []):
			_turn_pos(b)
			var size: Array = b.get("size", [10, 4, 10])
			b["size"] = [size[2], size[1], size[0]]
			var round := {"south": "west", "north": "east", "east": "south", "west": "north"}
			if b.has("door"):
				b["door"] = round.get(str(b["door"]), b["door"])
			for o in b.get("openings", []):
				var wall := str(o.get("wall", "south"))
				o["wall"] = round[wall]
				if wall == "east" or wall == "west":
					o["center"] = -float(o.get("center", 0))
			for e in b.get("interior", []):
				_turn_pos(e)
				e["yaw"] = float(e.get("yaw", 0.0)) - 90.0
			for w in b.get("walls", []):
				w["from"] = [-float(w["from"][1]), float(w["from"][0])]
				w["to"] = [-float(w["to"][1]), float(w["to"][0])]
			if b.get("lights") is Dictionary:
				var spots: Array = []
				for spot in b["lights"].get("rooms", []):
					var round_spot: Array = [-float(spot[1]), float(spot[0])]
					if spot.size() > 2:
						round_spot.append(spot[2])
					spots.append(round_spot)
				if not spots.is_empty():
					b["lights"]["rooms"] = spots
		for e in out.get("entities", []):
			_turn_pos(e)
			e["yaw"] = float(e.get("yaw", 0.0)) - 90.0
		for piece in out.get("pieces", []):
			_turn_pos(piece)
			piece["basis"] = Basis(Vector3.UP, -PI * 0.5) * piece["basis"]
		for slab in out.get("paint", []):
			_turn_pos(slab)
			var size: Array = slab.get("size", [1, 0, 1])
			slab["size"] = [size[2], size[1], size[0]]
		for d in out.get("driveways", []):
			_turn_pos(d)
		var lamps: Array = out.get("lamps", [])
		for i in lamps.size():
			lamps[i] = [-lamps[i][1], lamps[i][0]] + ([float(lamps[i][2]) - 90.0] if lamps[i].size() > 2 else [])
		var street = out.get("street_things", [])
		if street is Array:
			for i in street.size():
				street[i] = [street[i][0], -street[i][2], street[i][1], (float(street[i][3]) if street[i].size() > 3 else 0.0) - 90.0]
		if out.get("roadside") is Array:         # runs along the block's sides go round with it
			var round_side := {"south": "west", "north": "east", "east": "south", "west": "north"}
			for run in out["roadside"]:
				if run.get("sides") is Array:
					run["sides"] = (run["sides"] as Array).map(func(side): return round_side.get(str(side), side))
		for path_name in out.get("paths", {}):
			var path: Array = out["paths"][path_name]
			for i in path.size():
				path[i] = [-path[i][2], path[i][1], path[i][0]]
		for s in out.get("scatter", []):
			var a: Array = s.get("area", [-40, -40, 40, 40])
			s["area"] = [-a[3], a[0], -a[1], a[2]]
			var clear: Array = s.get("clear", [])
			for i in clear.size():
				if clear[i].size() >= 4:           # a rectangle [x0, z0, x1, z1] goes round as the area does
					clear[i] = [-clear[i][3], clear[i][0], -clear[i][1], clear[i][2]]
				else:                              # a circle [x, z, radius]
					clear[i] = [-clear[i][1], clear[i][0], clear[i][2]]
	return out


## One quarter turn of a "pos": (x, z) becomes (-z, x).
static func _turn_pos(item: Dictionary) -> void:
	var p: Array = item.get("pos", [0, 0, 0])
	item["pos"] = [-p[2], p[1], p[0]]


## The four walls of a building: where each one is and which way it runs.
static func _walls(size: Vector3) -> Array:
	var hx := size.x * 0.5 - WALL * 0.5
	var hz := size.z * 0.5 - WALL * 0.5
	return [
		{"name": "south", "at": Vector3(0, 0, hz), "along": Vector3.RIGHT, "length": size.x},
		{"name": "north", "at": Vector3(0, 0, -hz), "along": Vector3.RIGHT, "length": size.x},
		{"name": "east", "at": Vector3(hx, 0, 0), "along": Vector3.BACK, "length": size.z - WALL * 2},
		{"name": "west", "at": Vector3(-hx, 0, 0), "along": Vector3.BACK, "length": size.z - WALL * 2},
	]


static func _wall_piece(all: Dictionary, w: Dictionary, from: float, to: float, bottom: float, top: float, colour: Color) -> void:
	var along: Vector3 = w["along"]
	var length := to - from
	var center: Vector3 = w["at"] + along * ((from + to) * 0.5) + Vector3.UP * ((bottom + top) * 0.5)
	var size := Vector3(length, top - bottom, WALL) if along.x != 0.0 else Vector3(WALL, top - bottom, length)
	BuildingDetail.box(all, center, size, colour, true, all.get("outer", Vector3.ZERO))


## Everything in the map that moves or breaks: cars, furniture, window glass.
## Only the host spawns these; they are then shared with everyone.
static func entities(map: Dictionary) -> Array:
	var out: Array = []
	for e in map.get("entities", []):
		out.append(_entity(e, Vector3.ZERO))
	for b in map.get("buildings", []):
		if not b.get("enterable", false):
			continue
		var origin := _v3(b.get("pos"), Vector3.ZERO)
		var size := _v3(b.get("size"), Vector3(10, 4, 10))
		for e in b.get("interior", []):
			out.append(_entity(e, origin))
		for w in _walls(size):
			for o in b.get("openings", []):
				if str(o.get("wall", "south")) != w["name"] or not o.has("glass"):
					continue
				var along: Vector3 = w["along"]
				var h := float(o.get("height", 2.2))
				var at: Vector3 = origin + w["at"] + along * float(o.get("center", 0)) + Vector3.UP * (float(o.get("sill", 0.0)) + h * 0.5)
				var basis := Basis() if along.x != 0.0 else Basis(Vector3.UP, PI * 0.5)
				out.append({
					"id": str(o["glass"]),
					"xform": Transform3D(basis, at),
					"size": Vector3(float(o.get("width", 1.4)), h, 0.06),
				})
	return out


static func _entity(e: Dictionary, origin: Vector3) -> Dictionary:
	var basis := Basis(Vector3.UP, deg_to_rad(float(e.get("yaw", 0.0))))
	var out := {
		"id": str(e.get("id", "")),
		"xform": Transform3D(basis, origin + _v3(e.get("pos"), Vector3.ZERO)),
		"frozen": e.get("frozen", false),
		"asleep": e.get("asleep", true),
	}
	if e.has("color"):
		out["color"] = e["color"]
	if e.has("size"):      # a thing whose size is set where it is used (a pane of glass)
		out["size"] = _v3(e["size"], Vector3.ONE)
	for key in ["seen_to", "seen_margin"]:      # how far it is drawn, where its block places it (core/prop.gd, item 371)
		if e.has(key):
			out[key] = float(e[key])
	return out


# --- helpers ---

static func _box(parent: Node3D, center: Vector3, size: Vector3, m: Material, solid: bool) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = center
	mi.material_override = m
	parent.add_child(mi)
	if solid:
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = size
		cs.shape = bs
		cs.position = center
		parent.add_child(cs)


static func _mat(color) -> ShaderMaterial:
	return Look.mat(color)


static func _v3(a, fallback: Vector3) -> Vector3:
	if a is Array and a.size() >= 3:
		return Vector3(a[0], a[1], a[2])
	return fallback
