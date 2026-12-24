extends Node
## Check: Oxgate's Main Street, the blocks built west of the highway (tools/make_oxgate_main.py), in the real game on
## the squares the city builds:
##   M1 every shop is walked into from Main: a person's own capsule goes from the pavement through its door to 3 m
##      inside with nothing in the way, and under it, every 5 cm, there is a floor and no step up or down over STEP (one to let is locked);
##   M2 every building of homes, on Main or behind it, and every big one (the bank, the theatre, the courthouse) the same way;
##   M3 a pickup's box goes the length of each alley, Eleventh to Twelfth, and hits nothing that stays put;
##   M4 the road along the block wears the town street's look, and the country road's either side of it (west of it the bridge's, once the bridge is there).
##     godot --headless --path . tools/oxgate_main.tscn -- --solo --map=base:region
## Which squares: every one of Main's the map has. --blocks=2,3 for those blocks only.
## Ends with OXGATE_MAIN_WALK: PASS or FAIL. To see it fail: --break=shut (a pane across one shop's door, M1), --break=halls
## (one across an apartment building's front, M2), --break=post (a post in an alley, M3), --break=country (no town look, M4),
## --break=hole and --break=drop (the floor read as gone, or as 0.5 m lower, 1.2 to 2.8 m inside one shop and one apartment
## building's door, M1 and M2: the building's own floor cannot be cut in a run, so these change what the sweep reads),
## --break=gone (one square's homes read as missing, M0), --break=path (the paths 3 m along from the doors, M2), --break=outer and --break=inner (20 cm of floor read as gone outside the south apartment building's door, or 2.75 m inside it, M2).

const STEP := 0.3
const FIXED := 1            # walls and ground, and cars too: so traffic and walkers are off (a Borg passing on Eleventh stood in the alley's mouth), and what is parked counts

var main: Node
var failed := 0
var broke := ""
var squares: Dictionary = {}         # "oxgate_main_1n" -> its square, from the map
var only: Array = []
var faulty: Array = []      # the buildings whose floor --break=hole or drop spoils


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
		if a.begins_with("--blocks="):
			only = Array(a.get_slice("=", 1).split(","))
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("OXGATE_MAIN_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## How far a shape goes from a to b before it meets something solid, 0 to 1.
func _goes(shape: Shape3D, basis: Basis, a: Vector3, b: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = FIXED
	q.transform = Transform3D(basis, a)
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	if not space.intersect_shape(q, 1).is_empty():
		return 0.0
	q.motion = b - a
	return space.cast_motion(q)[0]


## What a shape meets where it stands, in words.
func _met(shape: Shape3D, at: Vector3) -> String:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = FIXED
	q.transform = Transform3D(Basis.IDENTITY, at)
	var out: Array = []
	for hit: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(q, 4):
		var n: Node = hit["collider"]
		out.append("%s %s at (%.1f, %.1f), layer %d" % [n.get_class(), n.get_path(), (n as Node3D).global_position.x, (n as Node3D).global_position.z, (n as CollisionObject3D).collision_layer])
	return ", ".join(out) if not out.is_empty() else "nothing at (%.1f, %.1f)" % [at.x, at.z]


func _floor(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.5, p + Vector3.DOWN * 1.5, FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


## The way in through a building's front (+Z in its own metres): [its middle, its width]. The widest that has no step over
## STEP under it (a low window is no way in), or the widest of all if none has.
func _way_in(node: Node3D, half: float, front: float, deep := 3.0) -> Array:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.7
	var best := [0.0, 0.0]
	var good := false
	var from := INF
	var x := -half + 0.4
	while x <= half - 0.4 + 0.1:
		var t := node.global_transform
		var a := t * Vector3(x, 0.0, front + 1.2)
		var b := t * Vector3(x, 0.0, front - deep)
		var out := _floor(a)
		var inside := _floor(b)
		var y := maxf(out, inside) + 1.15          # (its feet 0.3 m up: a person steps over that much)
		var through: bool = x <= half - 0.4 and out > -INF and inside > -INF and _goes(body, Basis.IDENTITY, Vector3(a.x, y, a.z), Vector3(b.x, y, b.z)) >= 1.0
		if through and from == INF:
			from = x
		elif not through and from != INF:
			var mid := (from + x - 0.1) * 0.5
			var level: bool = _underfoot(node, mid, front + 1.2, front - deep, front)[0] <= STEP
			if (level and not good) or (level == good and x - from + 0.5 > best[1]):
				best = [mid, x - from + 0.5]
				good = good or level
			from = INF
		x += 0.1
	return best


## The floor under a person going in at x, every 5 cm from z `from` in to z `to`: [the highest step up or down, the
## metres of it with no floor].
func _underfoot(node: Node3D, x: float, from: float, to: float, front: float) -> Array:
	var most := 0.0
	var gone := 0.0
	var last := -INF
	for i in roundi((from - to) / 0.05) + 1:
		var z := from - i * 0.05
		var y := _floor(node.global_transform * Vector3(x, 0.0, z))
		if node in faulty and broke in ["hole", "drop"] and z < front - 1.2 and z > front - 2.8:
			y = -INF if broke == "hole" else y - 0.5
		if node in faulty and absf(z - front - (1.9 if broke == "outer" else -2.75)) < 0.1 and broke in ["outer", "inner"]:
			y = -INF
		if y == -INF:
			gone += 0.05
			continue
		if last > -INF:
			most = maxf(most, absf(y - last))
		last = y
	return [most, gone]


func _block(at: Transform3D, size: Vector3) -> RID:
	var b := StaticBody3D.new()
	b.collision_layer = FIXED
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = size
	b.add_child(c)
	main.add_child(b)
	b.global_transform = at
	return b.get_rid()


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		if nm.begins_with("oxgate_main_") and (only.is_empty() or nm.trim_prefix("oxgate_main_").left(-1) in only):
			squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(squares.size() == 30 if only.is_empty() else squares.size() == only.size() * 2, "M0 %d of Main's squares are on the map" % squares.size())
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		for again in 3:                                      # (a car still about when the traffic is turned off can run them over: they come back elsewhere, and the square goes)
			me.global_position = main.ground(Vector3(k.x * 100.0, 0, 7944)) + Vector3.UP * 0.5
			var t := 0.0
			while t < 90.0 and not city.is_loaded(k):
				await get_tree().create_timer(0.5).timeout
				t += 0.5
			await get_tree().create_timer(1.0).timeout
			if city.is_loaded(k):
				break
			await get_tree().create_timer(8.0).timeout
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "%s was not built" % nm)
			continue
		var shops: Array = (root as Node).find_children("Shop*", "Node3D", true, false).filter(func(n): return n.has_meta("front"))
		if broke == "shut" and nm == "oxgate_main_1n":
			_block(shops[2].global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, 15.0)), Vector3(14, 3, 0.2))
		var homes: Array = (root as Node).find_children("Flats", "Node3D", true, false) + (root as Node).find_children("Home?", "Node3D", true, false) + (root as Node).find_children("Front?", "Node3D", true, false)
		homes += (root as Node).find_children("*", "Node3D", true, false).filter(func(n): return n.has_meta("wide"))      # Main's big buildings, and the courthouse
		if broke == "halls" and nm == "oxgate_main_1s":
			_block(homes[0].global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, 7.3)), Vector3(74, 3, 0.2))
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		var lane: Array = scene.get_meta("alley", [-43.0, 43.0, 3.8 if nm.ends_with("n") else -3.8])      # (from one mouth to the other, and how far from the middle; none where the courthouse stands)
		var holds: Array = scene.get_meta("holds", [-1, -1])
		var paths: Array = scene.find_children("Path*", "Node3D", true, false).map(func(n): return (n as Node3D).position)      # (from the scene: the game paints them and lets the nodes go)
		scene.free()
		if broke == "gone" and nm == "oxgate_main_1n":
			homes.clear()
		if holds != [shops.size(), homes.size()]:
			_say(false, "M0 %s: %d shops and %d homes and big buildings stand, and it was written with %s" % [nm, shops.size(), homes.size(), holds])
		var side := -1.0 if nm.ends_with("n") else 1.0
		var alley := Vector3(k.x * 100.0, 0, k.y * 100.0 - side * 3.8)
		if broke == "post" and nm == "oxgate_main_1s":
			_block(Transform3D(Basis.IDENTITY, main.ground(alley + Vector3(20, 0, 0)) + Vector3.UP), Vector3(0.3, 2, 0.3))
		if broke in ["hole", "drop"]:
			faulty = [shops[2], homes[0]] if nm == "oxgate_main_1n" else []
		if broke in ["outer", "inner"]:
			faulty = [homes[0]] if nm == "oxgate_main_1s" else []
		await get_tree().physics_frame
		await get_tree().physics_frame
		var shut: Array = []
		var least := INF
		var step := 0.0
		for s: Node3D in shops:
			var front: float = s.get_meta("front", 0.0)           # (how far its front is from its middle: the shops are not all as deep)
			var w := _way_in(s, _half(s), front)
			var u := _underfoot(s, w[0], front + 1.2, front - 3.0, front)
			if not s.get_meta("walk_in", true):                   # (to let: locked, and it has to be)
				if w[1] >= 0.8:
					shut.append("%s is to let, and open" % s.name)
				continue
			if w[1] < 0.8 or u[0] > STEP or u[1] > 0.0:
				shut.append("%s (%.1f m wide, a step of %.2f m, %.2f m with no floor)" % [s.name, w[1], u[0], u[1]])
			else:
				least = minf(least, w[1])
				step = maxf(step, u[0])
		if not shops.is_empty():
			_say(shut.is_empty(), "M1 %s: %d of %d shops walked into, the narrowest way in %.1f m, the highest step %.2f m%s" % [nm, shops.size() - shut.size(), shops.size(), least, step, "" if shut.is_empty() else "; shut: %s" % ", ".join(shut)])
		var dark: Array = []
		var most := 0.0
		for home: Node3D in homes:
			var front: float = home.get_meta("front", 0.0)
			var deep: float = 3.0 if home.name == "Flats" else home.get_meta("deep", 4.5)      # (a house's porch is before its door)
			var h := _way_in(home, 36.0 if home.name == "Flats" else float(home.get_meta("wide", 11.0)) * 0.5, front, deep)
			var v := _underfoot(home, h[0], front + 2.5, front - deep, front)
			most = maxf(most, v[0])
			if h[1] < 0.8 or v[0] > STEP or v[1] > 0.0:
				dark.append("%s (at x %.1f, %.1f m wide, a step of %.2f m, %.2f m with no floor)" % [home.name, h[0], h[1], v[0], v[1]])
		var astray: Array = []                                   # each front path of an apartment building ends at a way in
		for home: Node3D in homes:
			if home.name != "Flats":
				continue
			if paths.is_empty():
				astray.append("one: it has none")
			for path: Vector3 in paths:
				var x: float = (home.global_transform.affine_inverse() * ((root as Node3D).global_transform * path)).x + (3.0 if broke == "path" else 0.0)
				var body := CapsuleShape3D.new()
				body.radius = 0.3
				body.height = 1.7
				var front: float = home.get_meta("front", 0.0)
				var a: Vector3 = home.global_transform * Vector3(x, 0.0, front + 1.2)
				var b: Vector3 = home.global_transform * Vector3(x, 0.0, front - 3.0)
				var y := maxf(_floor(a), _floor(b)) + 1.15
				if y < -1000.0 or _goes(body, Basis.IDENTITY, Vector3(a.x, y, a.z), Vector3(b.x, y, b.z)) < 1.0:
					astray.append("the one %.0f m along" % x)
		if homes.any(func(h): return h.name == "Flats"):
			_say(astray.is_empty(), "M2 %s: every front path ends at a door%s" % [nm, "" if astray.is_empty() else "; not %s" % ", ".join(astray)])
		if not homes.is_empty():
			_say(dark.is_empty(), "M2 %s: %d of %d homes and big buildings walked into, the highest single step %.2f m%s" % [nm, homes.size() - dark.size(), homes.size(), most, "" if dark.is_empty() else "; shut: %s" % ", ".join(dark)])
		if lane.is_empty():
			continue
		alley.z = k.y * 100.0 + float(lane[2])
		var truck := BoxShape3D.new()
		truck.size = Vector3(5.2, 1.4, 2.1)
		var got := 1.0
		var met: Array = []
		var from := float(lane[0]) - 2.0
		var parts := int(ceil((float(lane[1]) + (2.0 if lane[1] >= 43.0 else -3.0) - from) / 10.0))
		var each := (float(lane[1]) + (2.0 if lane[1] >= 43.0 else -3.0) - from) / parts
		for n in parts:                                  # ten metres at a time, so the box follows the ground
			var a: Vector3 = main.ground(alley + Vector3(from + n * each, 0, 0))
			var b: Vector3 = main.ground(alley + Vector3(from + (n + 1) * each, 0, 0))
			var y := maxf(a.y, b.y) + 1.1
			var part := _goes(truck, Basis.IDENTITY, Vector3(a.x, y, a.z), Vector3(b.x, y, b.z))
			if part < 1.0:
				met.append(_met(truck, Vector3(a.x, y, a.z).lerp(Vector3(b.x, y, b.z), minf(part + 0.03, 1.0))))
			got = minf(got, part)
		_say(got >= 1.0, "M3 %s: a pickup goes the length of the alley%s" % [nm, "" if got >= 1.0 else ": in it, %s" % "; ".join(met)])
	var looks: Dictionary = {}
	var west := 0
	var east := -1000
	for k: Vector2i in squares.values():
		west = mini(west, k.x)
		east = maxi(east, k.x)
	for x in range(west - 2, east + 2):                      # (z 7950 is the edge of two rows: its pieces are the southern one's)
		for p: Dictionary in city.ways.strips(Vector2i(x, 80)):
			var line = p.get("line", [])
			if line.size() < 2 or absf(line[0].z - line[line.size() - 1].z) > 1.0 or absf(line[0].z - 7950.0) > 1.0:
				continue
			if broke == "country":
				p["look"] = ""
			looks[x] = city.districts.look_name(p)
	var plain: Array = looks.keys().filter(func(x): return x >= west and x <= east and looks[x] != "main_street")
	# (west of Water Street, Main's bridge over the gorge wears its own look once its block is on the map: Windows 723)
	var bridged: bool = city.cells.has(Vector2i(-82, 80)) and str(city.cells[Vector2i(-82, 80)].get("block_id", "")) == "base:oxgate_gorge_bridge"
	if only.is_empty():
		_say(plain.is_empty() and looks.get(east + 1, "") == "country" and looks.get(west - 2, "") == ("main_street_bridge" if bridged else "country"), "M4 the road's look: main_street along %d squares%s, %s east of them, %s west" % [east - west + 1 - plain.size(), "" if plain.is_empty() else " but not at %s" % [plain], looks.get(east + 1, "none"), looks.get(west - 2, "none")])
	print("OXGATE_MAIN_WALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0                       # (a square still being built as the program ends is reported as leaked)
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)


## Half a shop's width, less its walls' overhang: 3.75, 6 or 7.5 m.
func _half(s: Node3D) -> float:
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		if m.mesh != null:
			var w := m.get_aabb().size.x
			return 3.75 if w < 9.0 else 6.0 if w < 14.0 else 7.5
	return 6.0
