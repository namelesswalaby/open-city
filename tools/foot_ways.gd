extends Node
## Development tool: people keep off motorways and ramps (city.no_foot, core/npc.gd's
## _keep_off, pavement_loops()), on the PC's region.json.
##     -- --host --footways --map=base:region              (no window; about three minutes)
##     ... --footways-unguarded                            the guard switched off: must FAIL
## No block with a pavement lies within 110 m of a motorway on region.json yet, so the
## town's own walkers never come near one. The tool brings people there itself, beside
## the ring at three places where it lies on the land, and at one where it is a deck:
##   walkers:  two people whose walk goes from one side of the motorway to the other and back;
##   running:  three people a few metres from its edge, frightened by a shot behind them,
##             so that they run straight at it;
##   stranded: one person stood on the motorway itself (put out of a car there), whose
##             walk runs along it, who must walk off it within OFF_WITHIN seconds and not
##             go back;
##   bridge:   at the deck, a walker whose walk passes under it: under a bridge people
##             cross, so that walker must get to the far side.
## "On the motorway" is measured here, not asked of city.no_foot: a person's feet within
## half the lanes' width plus VERGE of the way's middle line, and within 3 m of the road's
## height there. Every person, every step. Also: no pavement loop the game hands out
## crosses a motorway or a ramp, on any built square near each place.
## Verdicts: walkers, running, stranded, bridge, loops; ends FOOTWAYS: PASS or FAIL.

const VERGE := 1.0               # past the lanes' edge that still counts as on the road (core/ways.gd's plain strip)
const HEIGHT := 3.0
const WATCH := 40.0              # seconds at each place
const OFF_WITHIN := 15.0
const BESIDE := 15.0             # the walkers' turning places, this far past the edge on each side

var main: Node
var me: Node3D
var city: Node
var failed: Array = []
var _stand := Vector3.INF
var _bands: Array = []           # [a, b, half width, height a, height b, deck] of every motorway and ramp near the place
var _watch: Array = []           # [{node, role, on, first_off, back_on}]


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	if main.map_id != "base:region":
		print("FOOTWAYS: FAIL: this tool is for region.json; run it with --map=base:region (it is on %s)" % main.map_id)
		get_tree().quit(1)
		return
	var unguarded := OS.get_cmdline_user_args().has("--footways-unguarded")
	city.foot_guard = not unguarded
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	var kinds: Array = []
	for id in Mods.defs:
		if Mods.defs[id]["kind"] == "npc" and not Mods.defs[id].get("no_ambient", false):
			kinds.append(id)
	kinds.sort()

	# The places: the ring's stretches on the land at an eighth, three eighths and five
	# eighths of the way round, long and clear of every other way; and its first deck that
	# stands 5 m or more over the land.
	var ring: Dictionary = {}
	for w: Dictionary in city.ways.list:
		if w["name"] == "ring":
			ring = w
	var keys: Array = ring["keys"]
	var places: Array = []
	for frac in [0.125, 0.375, 0.625]:
		for step in keys.size():
			var i := (int(keys.size() * frac) + step) % keys.size()
			var a: Vector2i = keys[i]
			var b: Vector2i = keys[(i + 1) % keys.size()]
			if not city.ways.is_deck(a, b) and city.ways.length(a, b) > 40.0 and _alone(a, b, ring["index"]):
				places.append([a, b, false])
				break
	for i in keys.size():
		var a: Vector2i = keys[i]
		var b: Vector2i = keys[(i + 1) % keys.size()]
		if city.ways.is_deck(a, b) and city.ways.length(a, b) > 20.0:
			var mid: Vector3 = (city.ways.pos(a) + city.ways.pos(b)) * 0.5
			if mid.y - city.height(mid.x, mid.z) > 5.0:
				places.append([a, b, true])
				break
	var stats := {"walkers": [0, 0], "running": [0, 0], "stranded": [0, 0], "bridge": [0, 0], "loops": [0, 0]}      # [people (or loops) tried, of them failed]
	for pl: Array in places:
		await _at(pl[0], pl[1], pl[2], float(ring["width"]) * 0.5, kinds, stats)

	_verdict("places", places.size() == 4, "%d places on the ring (three on the land, one a deck): %s" % [places.size(), str(places)])
	_verdict("walkers", stats["walkers"][0] >= 6 and stats["walkers"][1] == 0, "%d walkers whose walk crosses the motorway, %d set foot on it" % stats["walkers"])
	_verdict("running", stats["running"][0] >= 9 and stats["running"][1] == 0, "%d people frightened towards it, %d ran onto it" % stats["running"])
	_verdict("stranded", stats["stranded"][0] >= 3 and stats["stranded"][1] == 0, "%d people stood on it, %d did not walk off within %d s or went back" % [stats["stranded"][0], stats["stranded"][1], OFF_WITHIN])
	_verdict("bridge", stats["bridge"][0] >= 1 and stats["bridge"][1] == 0, "%d walkers under the deck, %d did not get to the far side" % stats["bridge"])
	_verdict("loops", stats["loops"][1] == 0, "%d pavement loops near the places, %d cross a motorway or ramp" % stats["loops"])
	print("FOOTWAYS: %s%s" % ["PASS" if failed.is_empty() else "FAIL", "" if failed.is_empty() else " (" + ", ".join(failed) + ")"])
	get_tree().quit(0 if failed.is_empty() else 1)


## Is the stretch a to b clear of every other way by 150 m (no ramp joining, nothing over it)?
func _alone(a: Vector2i, b: Vector2i, own: int) -> bool:
	var mid: Vector2 = (city.ways.flat(a) + city.ways.flat(b)) * 0.5
	for dx in range(-2, 3):
		for dz in range(-2, 3):
			var k := Vector2i(roundi(mid.x / city.cell_size) + dx, roundi(mid.y / city.cell_size) + dz)
			for st: Dictionary in city.ways.strips(k):
				if int(st["way"]) != own:
					var line: PackedVector3Array = st["line"]
					if Geometry2D.get_closest_point_to_segment(mid, Vector2(line[0].x, line[0].z), Vector2(line[1].x, line[1].z)).distance_to(mid) < 150.0:
						return false
	return true


func _at(a: Vector2i, b: Vector2i, deck: bool, half: float, kinds: Array, stats: Dictionary) -> void:
	var fa: Vector2 = city.ways.flat(a)
	var fb: Vector2 = city.ways.flat(b)
	var mid := (fa + fb) * 0.5
	var along := (fb - fa).normalized()
	var across := along.orthogonal()
	var c3 := Vector3(mid.x, 0, mid.y)
	var n3 := Vector3(across.x, 0, across.y)
	var al3 := Vector3(along.x, 0, along.y)
	_put_me(c3 + n3 * (half + 45.0))
	city.refresh()
	for i in 30:
		await get_tree().physics_frame
	_bands = _near_bands(mid)
	print("FOOTWAYS place %s-%s%s at (%.0f, %.0f): %d motorway/ramp pieces near" % [a, b, " (deck)" if deck else "", mid.x, mid.y, _bands.size()])
	# Loops: every pavement loop of the built squares near here, walked along its sides.
	for loop: Array in city.pavement_loops():
		if Vector2(loop[0].x, loop[0].z).distance_to(mid) > 400.0:
			continue
		stats["loops"][0] += 1
		var crosses := false
		for i in loop.size():
			var p0: Vector3 = loop[i]
			var p1: Vector3 = loop[(i + 1) % loop.size()]
			for s in 41:
				var p := p0.lerp(p1, s / 40.0)
				if _on(Vector3(p.x, city.height(p.x, p.z), p.z)):
					crosses = true
		if crosses:
			stats["loops"][1] += 1
	_watch.clear()
	var far := half + BESIDE
	if deck:
		var under := [_ground(c3 + n3 * far), _ground(c3 - n3 * far)]
		_spawn(kinds, under[0], under, 1, "bridge")
	else:
		for side in [1.0, -1.0]:
			var path := [_ground(c3 + n3 * far * side + al3 * 6.0 * side), _ground(c3 - n3 * far * side + al3 * 6.0 * side)]
			_spawn(kinds, path[0], path, 1, "walkers")
		var stray := _ground(c3 + al3 * 3.0)
		_spawn(kinds, stray, [_ground(c3 + al3 * 25.0), _ground(c3 - al3 * 25.0)], 0, "stranded")      # (their walk runs along the motorway: only the guard takes them off it)
		for r in 3:
			var at := _ground(c3 + n3 * (half + VERGE + 5.0) + al3 * (r - 1) * 5.0)
			_spawn(kinds, at, [at, at + al3 * 2.0], 0, "running")
	for i in 20:
		await get_tree().physics_frame
	for w: Dictionary in _watch:
		if w["role"] == "running" and is_instance_valid(w["node"]):
			w["node"].hear_shot(w["node"].global_position + n3 * 4.0, 40.0)
	var t := 0.0
	while t < WATCH:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		_hold_me()
		for w: Dictionary in _watch:
			var npc: Node3D = w["node"]
			if not is_instance_valid(npc) or npc.dead:
				continue
			var feet := npc.global_position + Vector3.DOWN * 0.95
			var on := _on(feet)
			if w["role"] == "stranded":
				if not on and w["first_off"] < 0.0:
					w["first_off"] = t
				elif on and w["first_off"] >= 0.0:
					w["back_on"] = true
			elif on:
				w["on"] += 1
			if w["role"] == "bridge":
				var side := (feet - c3).dot(n3)
				w["crossed"] = w.get("crossed", false) or side < -half
	for w: Dictionary in _watch:
		var bad := false
		match w["role"]:
			"stranded":
				bad = w["first_off"] < 0.0 or w["first_off"] > OFF_WITHIN or w["back_on"]
				print("FOOTWAYS   stranded: off the motorway after %s s%s" % ["never" if w["first_off"] < 0.0 else "%.1f" % w["first_off"], ", and went back on" if w["back_on"] else ""])
			"bridge":
				bad = not w.get("crossed", false) or w["on"] > 0
				print("FOOTWAYS   bridge: under the deck to the far side: %s (steps judged on it: %d)" % [w.get("crossed", false), w["on"]])
			_:
				bad = w["on"] > 0
				if bad:
					print("FOOTWAYS   %s: %d steps on the motorway" % [w["role"], w["on"]])
		stats[w["role"]][0] += 1
		if bad:
			stats[w["role"]][1] += 1
		if is_instance_valid(w["node"]):
			w["node"].queue_free()
	_watch.clear()


func _spawn(kinds: Array, at: Vector3, path: Array, path_i: int, role: String) -> void:
	var data := {"id": kinds[_watch.size() % kinds.size()], "xform": Transform3D(Basis(), at + Vector3.UP * 0.95), "path": path, "path_i": path_i, "transient": true}
	var node: Node = main.spawn_entity(data)
	if node == null:
		print("FOOTWAYS   could not put a %s person at %s" % [role, at])
		return
	node.set("flees", true)
	_watch.append({"node": node, "role": role, "on": 0, "first_off": -1.0, "back_on": false})


func _ground(p: Vector3) -> Vector3:
	return Vector3(p.x, city.height(p.x, p.z), p.z)


## The motorways' and ramps' pieces within 300 m, from the ways' own strips.
func _near_bands(mid: Vector2) -> Array:
	var out: Array = []
	var k0 := Vector2i(roundi(mid.x / city.cell_size), roundi(mid.y / city.cell_size))
	for dx in range(-3, 4):
		for dz in range(-3, 4):
			for st: Dictionary in city.ways.strips(k0 + Vector2i(dx, dz)):
				if st["kind"] == "motorway" or st["kind"] == "ramp":
					var line: PackedVector3Array = st["line"]
					out.append([Vector2(line[0].x, line[0].z), Vector2(line[1].x, line[1].z), float(st["width"]) * 0.5, line[0].y, line[1].y, bool(st["deck"])])
	return out


## Are these feet on a motorway or a ramp, at its height?
func _on(feet: Vector3) -> bool:
	var q := Vector2(feet.x, feet.z)
	for band: Array in _bands:
		var a: Vector2 = band[0]
		var b: Vector2 = band[1]
		var c := Geometry2D.get_closest_point_to_segment(q, a, b)
		if q.distance_to(c) > float(band[2]) + VERGE:
			continue
		var t := 0.0 if a.distance_to(b) < 0.01 else a.distance_to(c) / a.distance_to(b)
		var road: float = lerpf(band[3], band[4], t) if band[5] else city.height(c.x, c.y)
		if absf(feet.y - road) < HEIGHT:
			return true
	return false


func _put_me(at: Vector3) -> void:
	_stand = Vector3(at.x, city.height(at.x, at.z) + 1.0, at.z)
	me.global_position = _stand
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


func _hold_me() -> void:
	if _stand != Vector3.INF and me.global_position.distance_to(_stand) > 1.5:
		me.global_position = _stand
		if me.get("velocity") != null:
			me.velocity = Vector3.ZERO


func _verdict(name: String, ok: bool, what: String) -> void:
	print("FOOTWAYS %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)
