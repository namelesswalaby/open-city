extends Node
## Check (item 289, walaby 2026-12-08: "sidewalks downtown make a bell sound when you walk on them"):
## walks downtown's pavements, round the Circle's avenues and past its shopfronts, and fails if a
## shop's bell rings or a ringing step (metal, the plate's clang, or tiles) is found on a footway.
##     -- --host --pavementbell --map=base:region --port=N
##     ... --pavementbell-break=lamps   a step's surface read from the body hit, not its shape, as
##                                      before item 289 (core/footsteps.gd by_body): the kerbs and
##                                      footways in an avenue's "WayLamps" are metal, and this must FAIL
##     ... --pavementbell-scan          development: every square within 4 of the Circle, its
##                                      surfaces on a 2 m grid, the first node of each said
##   B1  at least ten shopfronts walked past (doors the hours' keeper keeps; the Circle's fronts);
##   B2  every point walked whose ground is a footway (core/footsteps.gd ground_at: "pavement")
##       steps on something that does not ring: no metal, no tiles, unless what is stood on is a
##       loose thing or a car (Entities); at least 1,000 such points;
##   B3  no shop bell started: no lock broken, no player of sounds/shop_bell.wav made, the
##       hours' keeper ringing nothing.
## The first node each surface came from is said, so a wrong one is found by name.
## Ends PAVEMENTBELL: PASS or PAVEMENTBELL: FAIL (n).

const Footsteps := preload("res://core/footsteps.gd")

const FRONTS := "base:circle_fronts"
const SQUARES := ["base:avenue_square", "base:circle_green", "base:circle_monument"]   # the Circle's avenues
const SHOPS := ["base:shops", "base:circle_fronts"]
const AVENUES := 2               # avenue squares walked all over, nearest the Circle first
const SHOP_BLOCKS := 3           # shop blocks walked round
const RING := 38.5               # metres from a block's middle: its footway
const STEP := 0.25               # metres a physics frame round a block (15 m/s, under the 3 m a frame steps stop at)
const GRID := 2.5                # metres between the rows, and a frame's step, walking a square all over
const RINGING := ["metal", "tiles"]

var main: Node
var me: Node3D
var failed := 0
var sounds: Array = []           # every sound player made on the way: [node name, stream path]
var first_of: Dictionary = {}    # surface -> "where: node path"
var footway := 0                 # points walked whose ground is a footway
var rang: Array = []             # those that rang: "surface at (x, z) node"


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	get_tree().node_added.connect(_on_added)
	var city = main.city
	var cs: float = city.cell_size
	var circle := Vector2.ZERO          # the middle of the Circle's fronts
	var n_fronts := 0
	for k: Vector2i in city.cells:
		if str(city.cells[k].get("block_id", "")) == FRONTS:
			circle += Vector2(k) * cs
			n_fronts += 1
	if n_fronts == 0:
		_say(false, "B0 no %s on this map (run with --map=base:region)" % FRONTS)
		print("PAVEMENTBELL: FAIL (%d)" % failed)
		get_tree().quit()
		return
	circle /= n_fronts
	if OS.get_cmdline_user_args().has("--pavementbell-scan"):
		await _scan(circle)
		get_tree().quit()
		return
	var near := func(a, b): return (Vector2(a) * cs).distance_to(circle) < (Vector2(b) * cs).distance_to(circle)
	var avenues: Array = city.cells.keys().filter(func(k): return str(city.cells[k].get("block_id", "")) in SQUARES)
	avenues.sort_custom(near)
	avenues = avenues.slice(0, AVENUES)
	var shops: Array = city.cells.keys().filter(func(k): return str(city.cells[k].get("block_id", "")) in SHOPS)
	shops.sort_custom(near)
	# the nearest of the Circle's fronts, and the nearest shops blocks
	var walk: Array = shops.filter(func(k): return str(city.cells[k]["block_id"]) == FRONTS).slice(0, 1)
	walk += shops.filter(func(k): return str(city.cells[k]["block_id"]) != FRONTS).slice(0, SHOP_BLOCKS - 1)
	print("PAVEMENTBELL avenues walked all over: %s; blocks walked round: %s" % [
		avenues.map(func(k): return "%s %s" % [k, city.cells[k]["block_id"]]), walk.map(func(k): return "%s %s" % [k, city.cells[k]["block_id"]])])
	var was: Dictionary = me.footsteps.counts.duplicate()
	var bells_before: int = int(main.hours_keeper.stats.get("break_ins", 0))
	var fronts := {}
	for k: Vector2i in avenues:
		await _arrive(k)
		var rows := int(cs / GRID)
		for r in rows:
			var z := k.y * cs - cs * 0.5 + (r + 0.5) * GRID
			var x0 := k.x * cs - cs * 0.5 + GRID * 0.5
			var x1 := k.x * cs + cs * 0.5 - GRID * 0.5
			if r % 2 == 1:
				var t := x0
				x0 = x1
				x1 = t
			await _leg(Vector3(x0, 0, z), Vector3(x1, 0, z), GRID)
	for k: Vector2i in walk:
		await _arrive(k)
		var mid := Vector3(k.x * cs, 0.0, k.y * cs)
		var corners := [Vector3(RING, 0, -RING), Vector3(RING, 0, RING), Vector3(-RING, 0, RING), Vector3(-RING, 0, -RING), Vector3(RING, 0, -RING)]
		for i in 4:
			await _leg(mid + corners[i], mid + corners[i + 1], STEP)
		for key in main.hours_keeper.doors:
			fronts[key] = true
		if str(city.cells[k]["block_id"]) == FRONTS:
			var root = city.cells[k].get("root")
			var b: Node = (root as Node).find_child("Buildings", true, false) if root is Node else null
			if b != null:
				for n in b.get_children():
					fronts["%s %s" % [k, n.name]] = true
	var steps := {}
	for s: String in me.footsteps.counts:
		var n: int = int(me.footsteps.counts[s]) - int(was.get(s, 0))
		if n > 0:
			steps[s] = n
	for s: String in first_of:
		print("PAVEMENTBELL surface %s first at %s" % [s, first_of[s]])
	_say(fronts.size() >= 10, "B1 %d shopfronts walked past (doors the hours' keeper keeps, and the Circle's fronts)" % fronts.size())
	_say(footway >= 1000 and rang.is_empty(), "B2 %d points walked on footways, %d of them ringing%s (the body's own steps on the way, footways or not: %s)" % [
		footway, rang.size(), "" if rang.is_empty() else ": " + ", ".join(rang.slice(0, 6)), steps])
	var bell_players := sounds.filter(func(s): return str(s[1]).contains("shop_bell"))
	var break_ins: int = int(main.hours_keeper.stats.get("break_ins", 0)) - bells_before
	var ringing: int = main.hours_keeper._ringing.size()
	_say(bell_players.is_empty() and break_ins == 0 and ringing == 0, "B3 shop bells: %d players of the bell made, %d locks broken, %d ringing; %d other sounds made" % [bell_players.size(), break_ins, ringing, sounds.size()])
	print("PAVEMENTBELL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Stand in square k and wait until it is built.
func _arrive(k: Vector2i) -> void:
	var cs: float = main.city.cell_size
	me.velocity = Vector3.ZERO
	me.global_position = _floor(Vector3(k.x * cs, 0, k.y * cs)) + Vector3.UP * 0.5
	var t := 0.0
	while not bool(main.city.cells[k].get("live", false)) and t < 20.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	await _wait(1.0)


## Walk from a to b along the ground, `step` metres each physics frame, the body's own footsteps
## counting the steps (core/footsteps.gd, ticked by core/player.gd). Each point whose ground is a
## footway is judged as a step there finds its surface (Footsteps.surface_at).
func _leg(a: Vector3, b: Vector3, step: float) -> void:
	var far := Vector2(b.x - a.x, b.z - a.z).length()
	var n := maxi(int(far / step), 1)
	me.rotation.y = atan2(-(b.x - a.x), -(b.z - a.z))
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	for i in n + 1:
		var p := _floor(a.lerp(b, float(i) / n))
		me.velocity = Vector3.ZERO
		me.global_position = p + Vector3.UP * 0.02
		await get_tree().physics_frame
		var feet: Vector3 = me.global_position
		var s := Footsteps.surface_at(main, space, feet, me)
		if s != "" and not first_of.has(s):
			first_of[s] = "(%.1f, %.1f, %.1f) %s" % [p.x, p.y, p.z, _what(space, feet)]
		if Footsteps.ground_at(main, feet.x, feet.z) != "pavement":
			continue
		var what := _what(space, feet)
		if what.contains("/Entities/"):
			continue                       # a loose thing or a car stood on the footway
		footway += 1
		if s in RINGING:
			rang.append("%s at (%.0f, %.0f) %s" % [s, feet.x, feet.z, what])


## Development: every square within 4 of the Circle, its surfaces on a 2 m grid, as a step there would find them.
func _scan(circle: Vector2) -> void:
	var city = main.city
	var cs: float = city.cell_size
	var c := Vector2i(roundi(circle.x / cs), roundi(circle.y / cs))
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	for dz in range(-4, 5):
		for dx in range(-4, 5):
			var k := c + Vector2i(dx, dz)
			me.velocity = Vector3.ZERO
			me.global_position = _floor(Vector3(k.x * cs, 0, k.y * cs)) + Vector3.UP * 0.5
			var t := 0.0
			while city.cells.has(k) and not bool(city.cells[k].get("live", false)) and t < 10.0:
				await get_tree().physics_frame
				t += 1.0 / 60.0
			await _wait(0.3)
			var seen := {}
			var where := {}
			for iz in 50:
				for ix in 50:
					var p := _floor(Vector3(k.x * cs - 49.0 + ix * 2.0, 0, k.y * cs - 49.0 + iz * 2.0)) + Vector3.UP * 0.02
					var s := Footsteps.surface_at(main, space, p, me)
					seen[s] = int(seen.get(s, 0)) + 1
					if not where.has(s):
						where[s] = "(%.0f,%.1f,%.0f) %s" % [p.x, p.y, p.z, _what(space, p)]
			var bid := str(city.cells[k].get("block_id", "")) if city.cells.has(k) else "-"
			print("PAVEMENTBELL scan %s %s %s" % [k, bid, seen])
			for s in where:
				if s in RINGING or s == "stone":
					print("PAVEMENTBELL scan   %s at %s" % [s, where[s]])


## The floor at a point: the highest upward face no more than 2.5 m over the block's pad (so not
## a roof, an arcade's ceiling or a balcony; not a tunnel's floor either), the player left out.
func _floor(p: Vector3) -> Vector3:
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var k := Vector2i(roundi(p.x / main.city.cell_size), roundi(p.z / main.city.cell_size))
	var pad := float(main.city.cells.get(k, {}).get("pad", 0.0))
	var from := Vector3(p.x, pad + 2.5, p.z)
	var q := PhysicsRayQueryParameters3D.create(from, Vector3(p.x, pad - 6.0, p.z))
	q.exclude = [me.get_rid()]
	q.hit_from_inside = false
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return Vector3(p.x, pad, p.z)
	return hit["position"]


## What is under the feet, by its node's path from the block (for saying where a surface came from).
func _what(space: PhysicsDirectSpaceState3D, feet: Vector3) -> String:
	var q := PhysicsRayQueryParameters3D.create(feet + Vector3.UP * 0.3, feet + Vector3.DOWN * 0.35)
	q.exclude = [me.get_rid()]
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return "(nothing)"
	var n: Node = hit["collider"]
	var names: Array = []
	var d := 0
	while n != null and d < 6:
		names.push_front(str(n.name) + ("{step=%s}" % n.get_meta("step") if n.has_meta("step") else ""))
		n = n.get_parent()
		d += 1
	return "/".join(names)


func _on_added(n: Node) -> void:
	if n is AudioStreamPlayer or n is AudioStreamPlayer2D or n is AudioStreamPlayer3D:
		var st = n.get("stream")
		sounds.append([str(n.name), st.resource_path if st != null else "?"])


func _wait(secs: float) -> void:
	var t := 0.0
	while t < secs:
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _say(ok: bool, text: String) -> void:
	if not ok:
		failed += 1
	print("PAVEMENTBELL %s %s" % ["ok  " if ok else "FAIL", text])
