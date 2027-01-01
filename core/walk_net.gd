extends RefCounted
## The walkers' network (item 292): every pavement loop the city hands out (city.pavement_loops,
## or _foot_loops for the whole map in the check), joined to its neighbours where a person can
## cross: two points of different loops within `join` metres, with no motorway between them and
## no more than the lane rule's metres of road lanes on the way (a junction is free to cross).
## People given an errand (mods/base/scripts/ambient.gd) walk a route found on it, across blocks,
## instead of round their own block for good: walaby, 2026-12-08, "if you watch them long enough
## they just walk in circles on the same block".
## tools/walk_net.gd counts its connected groups over the whole map and lists the small ones.

var points := PackedVector3Array()
var loop_of := PackedInt32Array()      # point -> the loop it came from
var loop_first := PackedInt32Array()   # loop -> its first point (and one more: the end)
var adj: Array = []                    # point -> PackedInt32Array of neighbours
var loops_n := 0
var crossings := 0                     # joins made between loops (for the check)
var _ends := {}                        # ends of open sidewalks, where a crossing can start
var way_crossings: Array = []          # [crossing ends, junction, original sidewalk ends] for the check
var follow_paint := not OS.get_cmdline_user_args().has("--walknet-off-stripes")
var way_crossings_on := not OS.get_cmdline_user_args().has("--walknet-no-ways")
var _grid := {}                        # Vector2i -> PackedInt32Array, buckets of `join` metres
var _bucket := 26.0
var done := false                      # the build finished (a spread build is not, until its last slice)
var slices := 1                        # the physics steps a spread build took (item 653, run 2)
var _budget := 0                       # µs a physics step may spend building, 0: all at once
var _slice := 0                        # when this step's slice began
var _city_gone := false


## Settings, read once: mods/*/people/errands.json's "errands".
static var _conf = null
static func conf() -> Dictionary:
	if _conf == null:
		_conf = {"join": 26.0, "lane_most": 6.0}
		for file in Mods.data("people").values():
			if file is Dictionary and file.get("errands") is Dictionary:
				_conf.merge(file["errands"], true)
	return _conf


## `loops`: Arrays of Vector3 (a loop of two points is a line walked out and back). Long sides are
## cut every `step` metres, so a join can reach the middle of one. Joins are made between each pair
## of loops: the closest pair of points that passes (no motorway between, not through lanes), and a
## second at least `second_apart` from the first; then any group of fewer than three loops is tried
## again out to `reach_alone` (a park's own path, 30 m in from its edge, crosses the grass).
## `budget_usec` (item 653, run 2): over 0, the build is spread over physics steps, at most that long in
## each (await it; the walkers' network built again over Oxgate was one step of 79 to 107 ms). 0: at once.
func build(city: Node, loops: Array, budget_usec: int = 0) -> void:
	_budget = budget_usec
	_slice = Time.get_ticks_usec()
	var c := conf()
	var join := float(c["join"])
	var step := float(c.get("step", 10.0))
	_bucket = maxf(join, 1.0)
	loops_n = loops.size()
	for li in loops.size():
		if _budget > 0:
			await _pause(city)
		var loop: Array = loops[li]
		var n := loop.size()
		var first := points.size()
		loop_first.append(first)
		for i in n:
			var p: Vector3 = loop[i]
			_add(p, li)
			var last := n == 2 and i == 1
			if n < 2 or last:
				continue
			var q: Vector3 = loop[(i + 1) % n]
			var cuts := floori(p.distance_to(q) / step)
			for k in range(1, cuts):
				_add(p.lerp(q, float(k) / cuts), li)
		var made := points.size() - first
		if n == 2:
			_ends[first] = true
			_ends[first + made - 1] = true
		for i in made:
			if made == 1:
				break
			if i == made - 1 and n == 2:
				break
			_link(first + i, first + (i + 1) % made)
	loop_first.append(points.size())
	for i in points.size():
		var key := _key(points[i])
		if not _grid.has(key):
			_grid[key] = PackedInt32Array()
		_grid[key].append(i)
	await _join(city, join, {})
	# A crossing between sidewalk ends belongs to the junction. Which other
	# blocks are awake must not decide whether the crossing is there.
	if city != null and way_crossings_on:
		await _join_ends(city, join, float(c["lane_most"]), float(c.get("sidewalk_crossing_speed", 11.0)))
	# A second, longer reach for loops still nearly alone.
	var reach := float(c.get("reach_alone", 50.0))
	if reach > join:
		var only := {}
		for g: PackedInt32Array in groups():
			var ls := {}
			for i: int in g:
				ls[loop_of[i]] = true
			if ls.size() < 3:
				for l in ls:
					only[l] = true
		if not only.is_empty():
			_bucket = reach
			_grid.clear()
			for i in loop_first[-1]:
				var key := _key(points[i])
				if not _grid.has(key):
					_grid[key] = PackedInt32Array()
				_grid[key].append(i)
			await _join(city, reach, only)
	done = not _city_gone


func _add(p: Vector3, li: int) -> void:
	points.append(p)
	loop_of.append(li)
	adj.append(PackedInt32Array())


## Every pair of loops within `reach` of each other (one of them in `only`, when given): its two best joins.
func _join(city: Node, reach: float, only: Dictionary) -> void:
	var c := conf()
	var lane_most := float(c["lane_most"])
	var apart := float(c.get("second_apart", 40.0))
	var pairs := {}                         # Vector2i(loop, loop) -> [[distance, i, j], ...]
	# The two points on a painted crossing belong only to its sidewalk
	# approaches. Don't offer them as new starts for the longer joins.
	for i in loop_first[-1]:
		if _budget > 0 and i % 64 == 0:
			await _pause(city)
		var li := loop_of[i]
		if not only.is_empty() and not only.has(li):
			continue
		for j in _near(points[i]):
			var lj := loop_of[j]
			if lj == li or (only.is_empty() and j < i):
				continue
			var d := points[i].distance_to(points[j])
			if d > reach:
				continue
			var key := Vector2i(mini(li, lj), maxi(li, lj))
			if not pairs.has(key):
				pairs[key] = []
			pairs[key].append([d, i, j])
	for key in pairs:
		if _budget > 0:
			await _pause(city)
		if _city_gone:
			return
		var cands: Array = pairs[key]
		cands.sort_custom(func(x, y): return x[0] < y[0])
		var made: Array = []
		var tries := 0
		for cand: Array in cands:
			if made.size() >= 2 or tries >= 12:
				break
			var a: Vector3 = points[cand[1]]
			var b: Vector3 = points[cand[2]]
			if not made.is_empty() and (made[0] as Vector3).distance_to(a) < apart:
				continue
			tries += 1
			if city != null and not _can_cross(city, a, b, lane_most):
				continue
			_link(cand[1], cand[2])
			made.append(a)
			crossings += 1


func _join_ends(city: Node, join: float, lane_most: float, speed_limit: float) -> void:
	for i: int in _ends:
		if _budget > 0:
			await _pause(city)
		if _city_gone:
			return
		var a := points[i]
		for j in _near(a):
			if j <= i or not _ends.has(j) or loop_of[i] == loop_of[j] or adj[i].has(j):
				continue
			var b := points[j]
			if a.distance_to(b) > join or _can_cross(city, a, b, lane_most):
				continue
			var line: Array = []
			var junction = city.sidewalk_crossing(a, b, speed_limit, line)
			if junction == null:
				continue
			var first := i
			var last := j
			if follow_paint and not line.is_empty():
				if not _wall_clear(city, a, line[0]) or not _wall_clear(city, line[0], line[1]) or not _wall_clear(city, line[1], b):
					continue
				# Keep the existing sidewalk ends and their other joins. Only
				# the stretch across the street changes loops on an errand.
				first = points.size()
				_add(line[0], loop_of[i])
				last = points.size()
				_add(line[1], loop_of[j])
				_link(i, first)
				_link(last, j)
			elif not _wall_clear(city, a, b):
				continue
			_link(first, last)
			if walls:
				city.mark_sidewalk_crossing(points[first], points[last])
			way_crossings.append([first, last, junction, i, j])
			crossings += 1


## A spread build's slice is over when it has spent its budget: the rest waits for the next physics step.
func _pause(city: Node) -> void:
	if Time.get_ticks_usec() - _slice < _budget:
		return
	await Engine.get_main_loop().physics_frame
	slices += 1
	_slice = Time.get_ticks_usec()
	if not is_instance_valid(city) or not city.is_inside_tree():
		_city_gone = true


## Whether a person may walk straight from a to b: no motorway, not through lanes. Remembered
## between builds (the network is built again whenever the blocks loaded change, and these looks
## along the line, a metre apart, were most of its cost).
static var _crossable := {}
static var walls := true             # the wall ray (off for the whole-map count, tools/walk_net.gd: it would see only the blocks built)
static func _can_cross(city: Node, a: Vector3, b: Vector3, lane_most: float) -> bool:
	var ka := Vector2i(roundi(a.x * 4.0), roundi(a.z * 4.0))
	var kb := Vector2i(roundi(b.x * 4.0), roundi(b.z * 4.0))
	var key := Vector4i(ka.x, ka.y, kb.x, kb.y) if (ka.x < kb.x or (ka.x == kb.x and ka.y <= kb.y)) else Vector4i(kb.x, kb.y, ka.x, ka.y)
	var got = _crossable.get(key)
	if got == null:
		got = not city.no_foot_between(a, b) and not city.lanes_between(a, b, lane_most)
		# (and no wall or fence across it, where the blocks are built: a join through a building had
		# people pressed against it, the walkabout's "stuck". The whole-map check has no blocks built.)
		if got:
			got = _wall_clear(city, a, b)
		if _crossable.size() > 200000:
			_crossable.clear()
		_crossable[key] = got
	return got


static func _wall_clear(city: Node, a: Vector3, b: Vector3) -> bool:
	if not walls or not city.is_inside_tree():
		return true
	var q := PhysicsRayQueryParameters3D.create(a + Vector3.UP * 1.2, b + Vector3.UP * 1.2, 1)
	var hit: Dictionary = city.get_world_3d().direct_space_state.intersect_ray(q)
	return hit.is_empty() or not hit.collider is StaticBody3D


func _link(a: int, b: int) -> void:
	if a == b or adj[a].has(b):
		return
	adj[a].append(b)
	adj[b].append(a)


func _key(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / _bucket), floori(p.z / _bucket))


func _near(p: Vector3) -> PackedInt32Array:
	var out := PackedInt32Array()
	var k := _key(p)
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var b = _grid.get(k + Vector2i(dx, dz))
			if b != null:
				out.append_array(b)
	return out


## The point nearest `p` (looking out a few buckets), or -1.
func nearest(p: Vector3) -> int:
	var best := -1
	var bd := INF
	var k := _key(p)
	for ring in 4:
		for dx in range(-ring, ring + 1):
			for dz in range(-ring, ring + 1):
				if maxi(absi(dx), absi(dz)) != ring:
					continue
				var b = _grid.get(k + Vector2i(dx, dz))
				if b == null:
					continue
				for i: int in b:
					var d := points[i].distance_squared_to(p)
					if d < bd:
						bd = d
						best = i
		if best >= 0 and ring >= 1:
			break
	return best


## The connected groups, each a PackedInt32Array of points, the biggest first.
func groups() -> Array:
	var seen := PackedInt32Array()
	seen.resize(points.size())
	seen.fill(-1)
	var out: Array = []
	for s in points.size():
		if seen[s] >= 0:
			continue
		var g := PackedInt32Array([s])
		seen[s] = out.size()
		var head := 0
		while head < g.size():
			var a := g[head]
			head += 1
			for b: int in adj[a]:
				if seen[b] < 0:
					seen[b] = out.size()
					g.append(b)
		out.append(g)
	out.sort_custom(func(x, y): return x.size() > y.size())
	return out


## The points a walker goes through from point `a` to point `b` (A*, straight-line guess), both
## ends included; empty when no way joins them, or the search runs past `most` points.
func route(a: int, b: int, most: int = 4000) -> PackedInt32Array:
	if a < 0 or b < 0:
		return PackedInt32Array()
	if a == b:
		return PackedInt32Array([a])
	var came := {a: -1}
	var cost := {a: 0.0}
	var heap: Array = [[points[a].distance_to(points[b]), a]]
	var looked := 0
	while not heap.is_empty():
		var top: Array = _pop(heap)
		var cur: int = top[1]
		if cur == b:
			var out := PackedInt32Array()
			var at := b
			while at != -1:
				out.append(at)
				at = came[at]
			out.reverse()
			return out
		looked += 1
		if looked > most:
			break
		for n: int in adj[cur]:
			var g: float = cost[cur] + points[cur].distance_to(points[n])
			if not cost.has(n) or g < cost[n]:
				cost[n] = g
				came[n] = cur
				_push(heap, [g + points[n].distance_to(points[b]), n])
	return PackedInt32Array()


static func _push(heap: Array, item: Array) -> void:
	heap.append(item)
	var i := heap.size() - 1
	while i > 0:
		var up := (i - 1) >> 1
		if heap[up][0] <= item[0]:
			break
		heap[i] = heap[up]
		i = up
	heap[i] = item


static func _pop(heap: Array) -> Array:
	var top: Array = heap[0]
	var last: Array = heap.pop_back()
	if heap.is_empty():
		return top
	var i := 0
	var n := heap.size()
	while true:
		var c := 2 * i + 1
		if c >= n:
			break
		if c + 1 < n and heap[c + 1][0] < heap[c][0]:
			c += 1
		if heap[c][0] >= last[0]:
			break
		heap[i] = heap[c]
		i = c
	heap[i] = last
	return top
