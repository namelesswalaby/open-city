extends Node
## Check A6 of Ada's design (iteration 135): the far view has the ways.
##     -- --host --farways --map=base:region            (no window; under a minute)
##     ... --farways-break=mesh     the far ways' mesh taken away: must FAIL (1)
##     ... --farways-break=lift     the mesh moved 3 m up: must FAIL (1)
##     ... --farways-break=cutlift  the ribbon 3 m up in the squares drawn from the real ground: must FAIL (5)
##     ... --farways-break=mask     the built squares not left out: must FAIL (2)
##     ... --farways-break=strips   the mesh made again without its strips' widths: must FAIL (3)
##     ... --farways-break=lines    the mesh made again with no strip keeping a floor: must FAIL (4)
## Once the squares round the player are built:
##   1. heights: for PLACES places along the map's ways, every one further than the view
##      distance (and its margin) from the player, the far ways' mesh has a triangle over
##      the place (on the map) within NEAR m of the way's height there; or, where the
##      coarse far land stands above the road (a cutting it does not show), the ribbon lies
##      WAYS_LIFT above that land, as the design's rule says, for at most CUTTINGS of them;
##   2. the mask: every square with a way in it whose real square is built has its part
##      left out, and every one beyond the view distance and its margin is shown; and at
##      least MIN_BUILT such built squares were looked at (or the verdict says nothing).
##   3. strips (item 348): the paint, wear and barrier strips carry what the shader widens them by
##      (UV2: side and width; CUSTOM0: the surface under them, four numbers a point), so far off
##      they thin into the asphalt and do not sparkle; and the shader does not lean on
##      VIEWPORT_SIZE alone in vertex() (it read 0 there on this PC, and every strip went to infinity).
##   4. lines (item 386): the motorway's paint and barrier strips keep a floor far off (CUSTOM0.a, from
##      the look's far_paint_floor), its ribbon has a hard shoulder strip, and the shader fades the floor by
##      a lane's width on the screen, so far lane and edge lines read and never run into a pale band.
## Ends with FARWAYS: PASS or FARWAYS: FAIL.

const FarView := preload("res://core/far_view.gd")

const PLACES := 300
const NEAR := 1.5                # metres between the ribbon and the way's height
const BUCKET := 20.0             # metres a side of the lookup grid for triangles
const MIN_BUILT := 3
const CUT_OFF := 1.0            # metres the ribbon may stand off the real ground in a square drawn from it (verdict 5)
const MIN_CUT := 5              # places that verdict must have looked at
const CUTTINGS := 0.05           # at most this share of the places may be in a cutting the far land does not show (each listed)
const SETTLE := 30.0             # seconds at most for the squares round the player to be built

var main: Node
var city: Node
var failed: Array = []
var said := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	var broken := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--farways-break="):
			broken = arg.get_slice("=", 1)
	var ways = city.ways
	if ways == null or ways.seg.is_empty():
		print("FARWAYS: FAIL: the map %s has no ways; run it with --map=base:region" % main.map_id)
		get_tree().quit(1)
		return
	# Let the squares round the player be built.
	var began := Time.get_ticks_msec()
	while (Time.get_ticks_msec() - began) / 1000.0 < SETTLE and not city._to_build.is_empty():
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	print("FARWAYS: settled in %.1f s, %d squares still waiting; far ways made in %s ms, %s triangles" % [(Time.get_ticks_msec() - began) / 1000.0, city._to_build.size(), city.stats.get("far_ways_ms", "?"), city.stats.get("far_ways_triangles", "?")])
	var fw: Dictionary = city.far_ways
	if broken == "mesh" and not fw.is_empty():
		fw["node"].mesh = null
	elif broken == "lift" and not fw.is_empty():
		fw["node"].position.y += 3.0
	elif broken == "cutlift" and not fw.is_empty():
		var ca: Array = (fw["node"].mesh as ArrayMesh).surface_get_arrays(0)
		var cv: PackedVector3Array = ca[Mesh.ARRAY_VERTEX]
		var cxf: Transform3D = fw["node"].global_transform
		for i in cv.size():
			var w3: Vector3 = cxf * cv[i]
			if city.far_cut.has(Vector2i(roundi(w3.x / city.cell_size), roundi(w3.z / city.cell_size))):
				cv[i].y += 3.0
		ca[Mesh.ARRAY_VERTEX] = cv
		var raised := ArrayMesh.new()
		raised.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ca)
		fw["node"].mesh = raised
	elif broken == "mask" and not fw.is_empty():
		fw["mask"].fill(Color.BLACK)
	elif broken == "strips" and not fw.is_empty():
		var a: Array = (fw["node"].mesh as ArrayMesh).surface_get_arrays(0)
		a[Mesh.ARRAY_TEX_UV2] = null
		a[Mesh.ARRAY_CUSTOM0] = null
		var bare := ArrayMesh.new()
		bare.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		fw["node"].mesh = bare
	elif broken == "lines" and not fw.is_empty():
		var a: Array = (fw["node"].mesh as ArrayMesh).surface_get_arrays(0)
		var cu: PackedFloat32Array = a[Mesh.ARRAY_CUSTOM0]
		for n in range(3, cu.size(), 4):
			cu[n] = 0.0
		a[Mesh.ARRAY_CUSTOM0] = cu
		var flat := ArrayMesh.new()
		flat.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		fw["node"].mesh = flat
	_heights(fw, ways)
	_cut(fw, ways)
	await _mask(fw, ways)
	_strips(fw)
	_lines(fw)
	print("FARWAYS: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


## 5. (Iteration 1192) in the squares drawn from the real ground for an earthwork's water (city.far_cut), a far road on the
## ground stands on that ground: within CUT_OFF of the ground plus the ribbon's lift, as far off as the ribbon is seen. Bridge
## decks are left out (they stand at their own height). Made fault --farways-break=cutlift: the ribbon in those squares 3 m up.
func _cut(fw: Dictionary, ways) -> void:
	if fw.is_empty() or fw["node"].mesh == null:
		_verdict("cut", false, "no far ways' mesh")
		return
	var lk := _lookup(fw)
	var tris: Array = lk[0]
	var grid: Dictionary = lk[1]
	var cs: float = city.cell_size
	var looked := 0
	var worst := 0.0
	var worst_at := ""
	var stretches := {}
	for n in ways.seg.size():
		var s: PackedFloat32Array = ways._ready_seg(n)
		if s[7] > 0.5:
			continue
		var a := Vector2(s[0], s[1])
		var b := Vector2(s[2], s[3])
		var steps := maxi(1, ceili(a.distance_to(b) / 10.0))
		for q in steps + 1:
			var p := a.lerp(b, float(q) / steps)
			if not city.far_cut.has(Vector2i(roundi(p.x / cs), roundi(p.y / cs))):
				continue
			var best := INF
			var ground: float = city.height(p.x, p.y)
			for tn: int in grid.get(Vector2i(floori(p.x / BUCKET), floori(p.y / BUCKET)), []):
				var y := _over(tris[tn], p.x, p.y)
				if not is_nan(y) and absf(y - ground - FarView.WAYS_LIFT) < absf(best):
					best = y - ground - FarView.WAYS_LIFT
			if is_inf(best):
				continue                 # no ribbon over it (built squares are masked out of the ribbon; the heights verdict counts those)
			looked += 1
			stretches[n] = true
			if absf(best) > worst:
				worst = absf(best)
				worst_at = "(%.0f, %.0f)" % [p.x, p.y]
	_verdict("cut", looked >= MIN_CUT and worst <= CUT_OFF,
		"%d places on %d ground stretches in the %d far squares drawn from the real ground: the ribbon at most %.2f m off the ground plus its lift (limit %.1f m, at least %d places looked at)%s" % [
			looked, stretches.size(), city.far_cut.size(), worst, CUT_OFF, MIN_CUT, "" if worst_at.is_empty() else ", the worst at " + worst_at])


## 3. (item 348) the strips carry their widths and the surface under them.
func _strips(fw: Dictionary) -> void:
	if fw.is_empty() or fw["node"].mesh == null:
		_verdict("strips", false, "no far ways' mesh")
		return
	var a: Array = (fw["node"].mesh as ArrayMesh).surface_get_arrays(0)
	var verts: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uv2 = a[Mesh.ARRAY_TEX_UV2]
	var surf = a[Mesh.ARRAY_CUSTOM0]
	var wide := 0
	var thin := 0
	if uv2 is PackedVector2Array:
		for q: Vector2 in uv2:
			if q.y > 0.0:
				wide += 1
				if q.y < 0.5:
					thin += 1
	var surf_n: int = (surf as PackedFloat32Array).size() if surf is PackedFloat32Array else 0
	var code: String = (fw["node"].material_override as ShaderMaterial).shader.code
	var guarded := code.contains("screen_h")
	_verdict("strips", wide > 1000 and thin > 0 and surf_n == verts.size() * 4 and guarded,
		"%d points, %d of them on strips with a width (%d thinner than 0.5 m: paint), the surface under them for %d points; the shader's stand-in for VIEWPORT_SIZE: %s" % [
			verts.size(), wide, thin, surf_n / 4, guarded])


## 4. (item 386) far lane and edge lines keep a floor, the shoulder is laid, the shader fades the floor.
func _lines(fw: Dictionary) -> void:
	if fw.is_empty() or fw["node"].mesh == null:
		_verdict("lines", false, "no far ways' mesh")
		return
	var a: Array = (fw["node"].mesh as ArrayMesh).surface_get_arrays(0)
	var surf = a[Mesh.ARRAY_CUSTOM0]
	var uv2 = a[Mesh.ARRAY_TEX_UV2]
	var floored := 0
	var paint_floored := 0
	var wide_strips := 0
	if surf is PackedFloat32Array and uv2 is PackedVector2Array:
		for n in (uv2 as PackedVector2Array).size():
			var q: Vector2 = uv2[n]
			var fl: float = surf[n * 4 + 3]
			if q.y > 0.0 and fl > 0.0:
				floored += 1
				if q.y < 0.25:
					paint_floored += 1          # a paint line (0.15 to 0.2 m), not the barrier's 0.45
			if q.y > 1.4:
				wide_strips += 1                # the shoulders (1.5 and 3 m)
	var look: Dictionary = city.ways.look_of("motorway")
	var want := float(look.get("far_paint_floor", 0.0))
	var code: String = (fw["node"].material_override as ShaderMaterial).shader.code
	var fades := code.contains("lane_px") and code.contains("CUSTOM0.a")
	_verdict("lines", want > 0.0 and paint_floored > 1000 and wide_strips > 1000 and fades,
		"the motorway's far_paint_floor %.2f; %d strip points keep a floor (%d of them paint lines); %d points on strips 1.4 m or wider (the shoulders); the shader fades the floor by a lane's pixels: %s" % [
			want, floored, paint_floored, wide_strips, fades])


func _verdict(name: String, ok: bool, detail: String) -> void:
	said += 1
	print("FARWAYS %s: %s: %s" % ["ok" if ok else "FAIL", name, detail])
	if not ok:
		failed.append(name)


# 1. Every place far from the player has the ribbon over it, at its height.
## The ribbon's triangles [a, b, c] and a lookup grid of them (bucket -> triangle numbers).
func _lookup(fw: Dictionary) -> Array:
	var tris: Array = []             # [a, b, c] in the map's own coordinates
	if not fw.is_empty() and fw["node"].mesh != null and fw["node"].mesh.get_surface_count() > 0:
		var arrays: Array = fw["node"].mesh.surface_get_arrays(0)
		var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var xf: Transform3D = fw["node"].global_transform
		for n in range(0, idx.size(), 3):
			tris.append([xf * v[idx[n]], xf * v[idx[n + 1]], xf * v[idx[n + 2]]])
	var grid: Dictionary = {}        # bucket -> [triangle numbers]
	for n in tris.size():
		var t: Array = tris[n]
		var lo := Vector2i(floori(minf(t[0].x, minf(t[1].x, t[2].x)) / BUCKET), floori(minf(t[0].z, minf(t[1].z, t[2].z)) / BUCKET))
		var hi := Vector2i(floori(maxf(t[0].x, maxf(t[1].x, t[2].x)) / BUCKET), floori(maxf(t[0].z, maxf(t[1].z, t[2].z)) / BUCKET))
		for j in range(lo.y, hi.y + 1):
			for i in range(lo.x, hi.x + 1):
				var key := Vector2i(i, j)
				if not grid.has(key):
					grid[key] = []
				grid[key].append(n)
	return [tris, grid]


func _heights(fw: Dictionary, ways) -> void:
	var lk := _lookup(fw)
	var tris: Array = lk[0]
	var grid: Dictionary = lk[1]
	var me: Vector3 = main.local_player().global_position
	var far: float = city.shell_beyond + city.cell_size
	var count: int = ways.seg.size()
	var looked := 0
	var misses: Array = []
	var cuttings: Array = []         # places where the far land stands above the road: the ribbon lies on the land (the design's rule)
	var worst := 0.0
	var total := 0.0
	var n := 0
	var step := maxi(1, count / PLACES)
	var start := 0
	while looked < PLACES and start < step:
		n = start
		while n < count and looked < PLACES:
			var s: PackedFloat32Array = ways._ready_seg(n)
			var t := 0.2 + 0.6 * fmod(n * 0.618034, 1.0)
			var x := lerpf(s[0], s[2], t)
			var z := lerpf(s[1], s[3], t)
			n += step
			if Vector2(x - me.x, z - me.z).length() < far:
				continue
			looked += 1
			var keys: Array = ways.seg_keys[n - step]
			var h: float = ways.height_on(keys[0], keys[1], x, z)
			var best := INF
			for tn: int in grid.get(Vector2i(floori(x / BUCKET), floori(z / BUCKET)), []):
				var y := _over(tris[tn], x, z)
				if not is_nan(y) and absf(y - h) < absf(best):
					best = y - h
			var land := FarView.far_land(city, x, z)
			if absf(best) > NEAR and not is_inf(best) and land - h > NEAR - FarView.WAYS_LIFT and absf(h + best - land - FarView.WAYS_LIFT) < 0.1:
				cuttings.append("%s at (%.0f, %.0f): the far land %.1f m above the road" % [ways.list[ways.seg_way[n - step]]["name"], x, z, land - h])
			elif absf(best) > NEAR:
				misses.append("%s at (%.0f, %.0f): %s" % [ways.list[ways.seg_way[n - step]]["name"], x, z, "no ribbon over it" if is_inf(best) else "%+.1f m" % best])
			else:
				worst = maxf(worst, absf(best))
				total += absf(best)
		start += 1
	var fine := looked - misses.size() - cuttings.size()
	_verdict("heights", looked >= PLACES and misses.is_empty() and cuttings.size() <= int(PLACES * CUTTINGS),
		"%d places further than %.0f m from the player, %d with the ribbon within %.1f m of the way (on average %.2f m off, at most %.2f)%s%s" % [
			looked, far, fine, NEAR, total / maxf(1, fine), worst,
			"" if cuttings.is_empty() else "; %d in a cutting the coarse far land does not show, the ribbon on that land (at most %d allowed): %s" % [cuttings.size(), int(PLACES * CUTTINGS), ", ".join(cuttings)],
			"" if misses.is_empty() else "; %d not, e.g. %s" % [misses.size(), ", ".join(misses.slice(0, 5))]])


# The height of a triangle over a place on the map, or NAN if it is not over it.
func _over(t: Array, x: float, z: float) -> float:
	var a: Vector3 = t[0]
	var b: Vector3 = t[1]
	var c: Vector3 = t[2]
	var d := (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z)
	if absf(d) < 0.000001:
		return NAN
	var u := ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / d
	var v := ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / d
	var w := 1.0 - u - v
	if u < -0.001 or v < -0.001 or w < -0.001:
		return NAN
	return a.y * u + b.y * v + c.y * w


# 2. The mask follows what is built.
func _mask(fw: Dictionary, ways) -> void:
	if fw.is_empty():
		_verdict("mask", false, "no far ways were made")
		return
	var me: Vector3 = main.local_player().global_position
	var far: float = city.shell_beyond + city.cell_size
	var built := 0
	var shown := 0
	var wrong: Array = []
	for k: Vector2i in ways.in_cell:
		var cell = city.cells.get(k, city._open.get(k))
		# (item 315: a square still fading in over its far level, core/square_fade.gd, keeps it until whole)
		var up: bool = cell != null and cell.get("root") != null and city._up.has(k) and not cell.has("building") and (cell["root"] as Node).get_node_or_null("SquareFade") == null
		var hidden := FarView.ways_hidden(fw, k)
		if up:
			built += 1
			if not hidden:
				wrong.append("%s built but its far ways shown" % k)
		elif Vector2(k.x * city.cell_size - me.x, k.y * city.cell_size - me.z).length() > far:
			shown += 1
			if hidden:
				wrong.append("%s far off but its far ways left out" % k)
	var material: ShaderMaterial = fw["node"].material_override
	# (item 348) a square that ends its fade-in (core/square_fade.gd, in _process) marks the mask to be sent
	# between two physics frames, and city.gd sends it in the next one: 2 of 4 runs caught it waiting.
	# Waiting is not a fault; give it a few frames to go.
	var waits := 0
	while fw["stale"] and waits < 10:
		await get_tree().physics_frame
		waits += 1
	var param_ok: bool = material != null and material.get_shader_parameter("built") == fw["tex"]
	var tied: bool = param_ok and not fw["stale"]
	var why := "" if tied else " (material %s, its \"built\" the mask's texture %s, the mask waiting to be sent %s)" % [material != null, param_ok, fw["stale"]]      # (item 348: say which)
	_verdict("mask", wrong.is_empty() and built >= MIN_BUILT and tied,
		"%d built squares with ways (their far ways should be left out)%s; %d far squares with ways (should be shown); the shader reads the mask: %s%s%s" % [
			built, "" if built >= MIN_BUILT else " (fewer than %d: nothing proven)" % MIN_BUILT, shown, tied, why, "" if wrong.is_empty() else "; %d wrong, e.g. %s" % [wrong.size(), ", ".join(wrong.slice(0, 5))]])
