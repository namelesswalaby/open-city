extends Node3D
## Debug overlay 2 (core/debug_menu.gd): the walkers' and the traffic's networks drawn, each
## connected group in its own colour, so a patch that joins nothing stands out.
##   traffic:  the city's roads (city.roads: junction -> the junctions you may drive to), taken
##             both ways for grouping. The biggest group is drawn grey-blue; every other group gets
##             a bright colour of its own: a road a car can never reach, or never leave, is one.
##   walkers:  the pavement loops of the blocks built now (city.pavement_loops()). Two loops are one
##             group when a point of one comes within WALK_JOIN metres of a point of the other (a
##             street's crossing). The biggest group is drawn pale green, the rest bright.
## Drawn a little above the ground, through walls, out to DRAW metres from the eye; the groups are
## counted over the whole network. Redrawn every EVERY seconds (loops come and go as blocks load).

const TITLE := "Networks: walkers' and traffic's, a colour per connected group"
const ORDER := 20
const WALK_JOIN := 16.0
const DRAW := 900.0
const LIFT := 1.2
const EVERY := 2.0
const MAIN_ROAD := Color(0.45, 0.55, 0.75)
const MAIN_WALK := Color(0.6, 0.85, 0.6)

var main: Node
var traffic := {"groups": 0, "biggest": 0, "junctions": 0, "alone": 0}
var walkers := {"groups": 0, "biggest": 0, "loops": 0, "alone": 0}
var _mesh := ImmediateMesh.new()
var _t := 0.0


func start(m: Node) -> void:
	main = m
	var mi := MeshInstance3D.new()
	mi.mesh = _mesh
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	mat.no_depth_test = true
	mat.render_priority = 10
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	redraw()


func _process(delta: float) -> void:
	_t -= delta
	if _t <= 0.0:
		_t = EVERY
		redraw()


## A colour for group n (0 the biggest): the golden angle round the wheel, bright.
static func colour(n: int, first: Color) -> Color:
	if n == 0:
		return first
	return Color.from_hsv(fmod(0.07 + n * 0.618034, 1.0), 0.9, 1.0)


## Union-find over keys: returns key -> group number, numbered biggest first.
static func groups_of(keys: Array, links: Array) -> Dictionary:
	var up: Dictionary = {}
	for k in keys:
		up[k] = k
	var find := func(x):
		var r = x
		while up[r] != r:
			r = up[r]
		while up[x] != r:
			var nx = up[x]
			up[x] = r
			x = nx
		return r
	for l: Array in links:
		if up.has(l[0]) and up.has(l[1]):
			var a = find.call(l[0])
			var b = find.call(l[1])
			if a != b:
				up[a] = b
	var size: Dictionary = {}
	for k in keys:
		var r = find.call(k)
		size[r] = int(size.get(r, 0)) + 1
	var roots := size.keys()
	roots.sort_custom(func(a, b): return size[a] > size[b] or (size[a] == size[b] and str(a) < str(b)))
	var num: Dictionary = {}
	for i in roots.size():
		num[roots[i]] = i
	var out: Dictionary = {}
	for k in keys:
		out[k] = num[find.call(k)]
	out["_sizes"] = roots.map(func(r): return size[r])
	return out


func road_groups() -> Dictionary:
	var city = main.get("city")
	if city == null:
		return {"_sizes": []}
	var links: Array = []
	var keys: Dictionary = {}
	for a in city.roads:
		keys[a] = true
		for b in city.roads[a]:
			keys[b] = true
			links.append([a, b])
	return groups_of(keys.keys(), links)


func walk_groups(loops: Array) -> Dictionary:
	# Bucket every point on a WALK_JOIN grid; two loops with points in neighbouring buckets
	# within WALK_JOIN are joined.
	var buckets: Dictionary = {}
	var keys: Array = []
	for i in loops.size():
		keys.append(i)
		for p: Vector3 in loops[i]:
			var b := Vector2i(floori(p.x / WALK_JOIN), floori(p.z / WALK_JOIN))
			if not buckets.has(b):
				buckets[b] = []
			buckets[b].append([i, p])
	var links: Array = []
	var seen: Dictionary = {}
	for b: Vector2i in buckets:
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				var o: Array = buckets.get(b + Vector2i(dx, dz), [])
				for e: Array in buckets[b]:
					for f: Array in o:
						if e[0] < f[0] and not seen.has(Vector2i(e[0], f[0])) and (e[1] as Vector3).distance_to(f[1]) <= WALK_JOIN:
							seen[Vector2i(e[0], f[0])] = true
							links.append([e[0], f[0]])
	return groups_of(keys, links)


func redraw() -> void:
	var city = main.get("city")
	_mesh.clear_surfaces()
	if city == null:
		return
	var cam := get_viewport().get_camera_3d()
	var eye: Vector3 = cam.global_position if cam else Vector3.ZERO
	var rg := road_groups()
	var rs: Array = rg["_sizes"]
	traffic = {"groups": rs.size(), "biggest": rs[0] if not rs.is_empty() else 0, "junctions": rg.size() - 1,
			"alone": rs.filter(func(s): return s == 1).size()}
	var loops: Array = city.pavement_loops()
	var wg := walk_groups(loops)
	var ws: Array = wg["_sizes"]
	walkers = {"groups": ws.size(), "biggest": ws[0] if not ws.is_empty() else 0, "loops": loops.size(),
			"alone": ws.filter(func(s): return s == 1).size()}
	var drew := false
	_mesh.surface_begin(Mesh.PRIMITIVE_LINES)
	for a in city.roads:
		var pa: Vector3 = city.corner_pos(a)
		for b in city.roads[a]:
			var pb: Vector3 = city.corner_pos(b)
			if pa.distance_to(eye) > DRAW and pb.distance_to(eye) > DRAW:
				continue
			_mesh.surface_set_color(colour(int(rg[a]), MAIN_ROAD))
			_mesh.surface_add_vertex(pa + Vector3.UP * LIFT)
			_mesh.surface_add_vertex(pb + Vector3.UP * LIFT)
			drew = true
	for i in loops.size():
		var loop: Array = loops[i]
		var c := colour(int(wg[i]), MAIN_WALK)
		for j in loop.size():
			var p: Vector3 = loop[j]
			var q: Vector3 = loop[(j + 1) % loop.size()]
			if p.distance_to(eye) > DRAW:
				continue
			_mesh.surface_set_color(c)
			_mesh.surface_add_vertex(p + Vector3.UP * LIFT * 0.5)
			_mesh.surface_add_vertex(q + Vector3.UP * LIFT * 0.5)
			drew = true
	if not drew:          # (a surface needs a vertex)
		_mesh.surface_add_vertex(Vector3.ZERO)
		_mesh.surface_add_vertex(Vector3.ZERO)
	_mesh.surface_end()


func panel() -> Control:
	var l := Label.new()
	l.text = "Traffic: %d groups (biggest %d junctions, %d alone)\nWalkers: %d groups of %d loops (biggest %d)" % [
			traffic["groups"], traffic["biggest"], traffic["alone"], walkers["groups"], walkers["loops"], walkers["biggest"]]
	return l


func report() -> Dictionary:
	return {"traffic": traffic, "walkers": walkers, "lines": _mesh.get_surface_count()}
