extends Node
## Check: the corners of Oxgate's Main Street, for someone on wheels (walaby, 2026-12-22: "the sidewalk curbs ... dont
## have any kind of ramp for a bike or wheelchair"). In the real game, at every corner of Main where a side street comes in:
##   C0 it has a painted crossing over each of its four roads (three where the highway shops begin, two at Water Street, Main and its bridge:
##      Main meets country roads there);
##   C1 the way from the pavement down to each crossing, over it and up the other side has no step over STEP and nothing
##      steeper than 1 in 12 (the land's own slope apart): the floor under it, every 5 cm;
##   C2 a loose wheel, 0.3 m in radius, pushed at a walk with 25 N, goes from the middle of one pavement over the road to the
##      middle of the other;
##   C3 the stripes lie on top of the road: none is under it.
##   C4 the streets that cross Main are the squares' own: every square of the town's edge district asks for the painted pad at its
##      crossings, and no square anywhere else does (nothing about the other towns' look may change).
##     godot --headless --path . tools/oxgate_corners.tscn -- --solo --map=base:region
## On a guest: the same with --join and --port of a host on that map. It ends with OXGATE_CORNERS: PASS or FAIL.
## To see it fail: --tighten-make=noramps (the curbs run on at full height: C1 and C2), --break=buried (the stripes read as 5 cm lower: C3),
## --break=undrawn (one crossing planned and not drawn), --break=missing (one corner's crossings read as three: C0),
## --break=bare (a square's pad read as unset), --break=spread (another town's read as set: C4).
## Not the highway: country roads with no pavement meet there.

const STEP := 0.025
const STEEP := 1.0 / 12.0 + 0.012         # (and a little for the land's own steps)
const FIXED := 1

var main: Node
var failed := 0
var broke := ""
var _drawn := {}         # (of the last corner: arm -> stripe -> faces drawn in it)
var only := 0           # (--corner=-80: that one alone)


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
		if a.begins_with("--corner="):
			only = int(a.get_slice("=", 1))
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("OXGATE_CORNERS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _floor(q: Vector2) -> float:
	var h: float = main.city.height(q.x, q.y)
	var ray := PhysicsRayQueryParameters3D.create(Vector3(q.x, h + 1.2, q.y), Vector3(q.x, h - 1.0, q.y), FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(ray)
	return hit["position"].y - h if hit.has("position") else -INF


## Along a line of places: [the highest step in 5 cm, the steepest metre, metres with no floor].
## The heights are over the road's own middle line there, so a road's slope is no step (and a bridge is not measured from the
## river bank under it).
func _along(line: Array, rec: Dictionary, arm: Dictionary) -> Array:
	var ys: Array = []
	var gone := 0.0
	for n in range(1, line.size()):
		var a: Vector2 = line[n - 1]
		var b: Vector2 = line[n]
		var parts := maxi(1, roundi(a.distance_to(b) / 0.05))
		for i in parts:
			var q := a.lerp(b, float(i) / parts)
			var y := _floor(q)
			var mid: Vector2 = rec["at"] + arm["dir"] * (q - rec["at"]).dot(arm["dir"])
			if y == -INF:
				gone += 0.05
			else:
				ys.append(y + main.city.height(q.x, q.y) - main.city.ways.height_on(rec["key"], arm["to"], mid.x, mid.y))
	var step := 0.0
	var steep := 0.0
	for i in range(1, ys.size()):
		step = maxf(step, absf(ys[i] - ys[i - 1]))
		if i >= 20:
			steep = maxf(steep, absf(ys[i] - ys[i - 20]))
	return [step, steep, gone]


## A wheel for each pair of places, all at once (they do not touch each other): how much of its way each got, 0 to 1.
func _roll(pairs: Array) -> Array:
	if pairs.is_empty():
		return []
	var wheels: Array = []
	for pr: Array in pairs:
		var from: Vector2 = pr[0]
		var way: Vector2 = (pr[1] - from).normalized()
		var wheel := RigidBody3D.new()
		var c := CollisionShape3D.new()
		c.shape = SphereShape3D.new()
		c.shape.radius = 0.3
		wheel.add_child(c)
		wheel.mass = 12.0
		wheel.collision_layer = 0
		wheel.collision_mask = FIXED
		main.add_child(wheel)
		wheel.global_position = Vector3(from.x, main.city.height(from.x, from.y) + maxf(_floor(from), 0.0) + 0.31, from.y)
		wheels.append(wheel)
	var far: Array = []
	far.resize(pairs.size())
	far.fill(0.0)
	var before: Array = []
	var off := {}
	for i in 60 * 24:
		await get_tree().physics_frame
		for n in pairs.size():
			var push: Vector2 = (pairs[n][1] - pairs[n][0]).normalized()
			var v: Vector3 = wheels[n].linear_velocity
			if Vector2(v.x, v.z).dot(push) < 1.6:           # (someone's hand: 25 N, to a walk. It takes over 100 N to lift this wheel up a curb)
				wheels[n].apply_central_force(Vector3(push.x, 0, push.y) * 25.0)
			var from: Vector2 = pairs[n][0]
			var to: Vector2 = pairs[n][1]
			var at: Vector3 = wheels[n].global_position
			var gone := Vector2(at.x, at.z) - from
			if absf(gone.cross(push)) >= 1.3 and far[n] < 1.0:
				off[n] = true                        # (off the crossing sideways is not across, and coming back on does not mend it: Codex)
			if not off.has(n):
				far[n] = clampf(gone.dot(push) / from.distance_to(to), far[n], 1.0)
		if far.min() >= 1.0:
			break
		if i % 180 == 179:                       # (none has got further in three seconds: they are stuck)
			if far == before:
				break
			before = far.duplicate()
	for w: Node in wheels:
		w.queue_free()
	return far


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if main.multiplayer.is_server():
		for r in ["base:police", "base:pedestrians", "base:traffic"]:
			Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var ways = city.ways
	var corners := 0
	for i in (range(-65, -81, -1) if only == 0 else [only]):
		if i == -73:                         # (the railroad: no street)
			continue
		var key := Vector2i(i, 80)
		var at := Vector2((i - 0.5) * 100.0 + 0.0, 7950.0)
		me.global_position = main.ground(Vector3(at.x + 2.0, 0, at.y)) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not (city.is_loaded(Vector2i(i, 79)) and city.is_loaded(Vector2i(i, 80)) and city.is_loaded(Vector2i(i - 1, 79)) and city.is_loaded(Vector2i(i - 1, 80))):
			await get_tree().create_timer(0.25).timeout
			t += 0.25
		await get_tree().create_timer(0.8).timeout
		var rec: Dictionary = ways.junctions.records.get(key, {})
		if rec.is_empty():
			_say(false, "%s: no junction there" % at)
			continue
		at = rec["at"]
		corners += 1
		var painted := {}
		var low := INF
		for one: Dictionary in ways.junction_paint_of(rec):
			if one["what"] == "crossing":
				painted[one["arm"]] = true
		if broke == "missing" and i == -70:
			painted.erase(painted.keys()[0])
		# C3: the stripes, as the mesh has them, against every other face of the ways under them
		var bad: Array = []
		var worst := [0.0, 0.0]
		var pairs: Array = []
		var want: int = {-65: 3, -80: 2}.get(i, 4)      # (a country road there: nobody is led over it)
		for n in (rec["arms"] as Array).size():
			var a: Dictionary = rec["arms"][n]
			if want < 4 and not painted.has(n):
				continue
			var u: Vector2 = a["dir"]
			var r := Vector2(-u.y, u.x)
			var mid := at + u * (float(a["mouth"]) + 2.0)
			var side := float(a["paved"]) + 2.0
			var up := at + u * (float(a["mouth"]) + 9.0)
			var s := _along([up - r * side, mid - r * side, mid + r * side, up + r * side], rec, a)
			worst = [maxf(worst[0], s[0]), maxf(worst[1], s[1])]
			if s[0] > STEP or s[1] > STEEP or s[2] > 0.0:
				bad.append("over the road to %s: a step of %.2f m, 1 in %.0f, %.2f m with no floor" % [a["to"], s[0], 1.0 / maxf(s[1], 0.001), s[2]])
			pairs.append([mid - r * side, mid + r * side, a["to"]])
			pairs.append([mid + r * side, mid - r * side, a["to"]])
		var got: Array = await _roll(pairs)
		for n in pairs.size():
			if got[n] < 1.0:
				bad.append("a wheel stopped %.0f%% of the way over the road to %s" % [got[n] * 100.0, pairs[n][2]])
		low = _buried(rec)
		var few := {}
		for n in (rec["arms"] as Array).size():
			if painted.has(n) and _drawn.get(n, {}).values().any(func(c): return c != 2):
				few[n] = _drawn[n].values()
		_say(few.is_empty() and _drawn.size() >= painted.size(), "C0 %d: every stripe of each crossing is drawn, once%s" % [at.x, "" if few.is_empty() else "; not %s (faces a stripe, by crossing)" % few])
		_say(painted.size() == want, "C0 %d: %d crossings painted of %d%s" % [at.x, painted.size(), want, ", with lights" if rec["lights"] else ""])
		_say(bad.is_empty(), "C1, C2 %d: the highest step %.3f m, the steepest 1 in %.0f, a wheel rolls over them all both ways%s" % [at.x, worst[0], 1.0 / maxf(worst[1], 0.001), "" if bad.is_empty() else "; not %s" % "; ".join(bad)])
		_say(low >= 0.0, "C3 %d: the lowest stripe lies %.3f m over the road" % [at.x, low])
	var town := 0
	var wrong: Array = []
	for k: Vector2i in city.cells:
		var ours: bool = city.districts.of_square(k).get_slice(":", 1) in ["oxgate_edge", "oxgate_town", "oxgate_university"]
		var pad: Color = city._ground_look(k, city.cell_at(k)["block"])["pads"]
		var has := pad.a > 0.5
		if (broke == "bare" and k == Vector2i(-70, 79)) or (broke == "spread" and k == Vector2i(0, 0)):
			has = not has
		town += 1 if ours else 0
		if has != ours:
			wrong.append(k)
	_say(town > 30 and wrong.is_empty(), "C4: %d squares of the town's edge have pads and %d others have none%s" % [town, city.cells.size() - town, "" if wrong.is_empty() else "; wrong at %s" % str(wrong.slice(0, 6))])
	_say(corners == (15 if only == 0 else 1), "%d corners looked at" % corners)
	print("OXGATE_CORNERS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly(0 if failed == 0 else 1)


## How far the lowest place of a stripe lies over the road's own face there, in the drawn meshes of the four squares.
func _buried(rec: Dictionary) -> float:
	var at: Vector2 = rec["at"]
	var polys: Array = main.city.ways.junction_paint_of(rec).filter(func(o): return o["what"] == "crossing").map(func(o): return o["poly"])
	var stripes := PackedVector3Array()
	var road := PackedVector3Array()
	var white := Color.from_string("#e7e7e7", Color.WHITE)
	for mi: MeshInstance3D in main.find_children("Ways*", "MeshInstance3D", true, false):      # (the town's squares' and the country's: Water Street's is drawn by the country)
		var box := mi.global_transform * mi.get_aabb() if mi.mesh != null else AABB()
		if mi.mesh == null or not mi.is_visible_in_tree() or absf(box.get_center().x - at.x) > box.size.x * 0.5 + 15.0 or absf(box.get_center().z - at.y) > box.size.z * 0.5 + 15.0:
			continue
		for sf in mi.mesh.get_surface_count():
			var ar: Array = mi.mesh.surface_get_arrays(sf)
			var v: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
			if ar[Mesh.ARRAY_COLOR] == null:
				continue
			var c: PackedColorArray = ar[Mesh.ARRAY_COLOR]
			var n: PackedVector3Array = ar[Mesh.ARRAY_NORMAL]
			for t in range(0, v.size() - 2, 3):
				var m := mi.global_transform * ((v[t] + v[t + 1] + v[t + 2]) / 3.0)
				if absf(m.x - at.x) > 60.0 or absf(m.z - at.y) > 16.0 or absf(n[t].y) < 0.9:
					continue
				if absf(c[t].r - white.r) < 0.02 and absf(c[t].b - white.b) < 0.02:
					if polys.any(func(q): return Geometry2D.is_point_in_polygon(Vector2(m.x, m.z), q)):
						stripes.append(m - Vector3.UP * (0.05 if broke == "buried" else 0.0))
				elif c[t].r < 0.3:
					for q in 3:
						road.append(mi.global_transform * v[t + q])
	_drawn = {}
	for one: Dictionary in main.city.ways.junction_paint_of(rec):
		if one["what"] == "crossing":
			var of: Dictionary = _drawn.get_or_add(one["arm"], {})
			if broke == "undrawn" and one["arm"] == 0:
				of[of.size()] = 0
			else:
				of[of.size()] = Array(stripes).reduce(func(sum, m): return sum + int(Geometry2D.is_point_in_polygon(Vector2(m.x, m.z), one["poly"])), 0)
	if stripes.is_empty():
		print("OXGATE_CORNERS no stripes drawn there (%d road corners)" % road.size())
		return -INF
	var low := INF
	for s: Vector3 in stripes:
		var over := INF
		for t in range(0, road.size(), 3):
			for by: Vector3 in [Vector3(0.0, 0.5, 0.0), Vector3(0.03, 0.5, 0.017)]:       # (twice: a ray down the very edge between two faces meets neither)
				var hit = Geometry3D.ray_intersects_triangle(s + by, Vector3.DOWN, road[t], road[t + 1], road[t + 2])
				if hit != null:
					over = minf(over, s.y - (hit as Vector3).y)
		if over == INF:
			print("OXGATE_CORNERS no road under the stripe at %s" % s)
			return -INF
		low = minf(low, over)
	return low
