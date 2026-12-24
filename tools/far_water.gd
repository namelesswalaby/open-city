extends Node
## Check: an earthwork's water seen from far off (core/city.gd _build_far_country, core/far_view.gd). Where an earthwork
## cuts the land under the water (Oxgate's big river, its lake, its arm, the gorge), the far view must show water there
## too: what was built for far off is read, triangle by triangle, at every place 10 m apart inside each square an
## earthwork reaches into, and where the true ground is under the water the far ground drawn there must be under it as
## well, or the water's sheet (the sea at 0, a lake's own) is hidden under dry land. The host only, under a minute.
##     -- --host --farwater --map=base:region --port=N
## Open water: the ground at a place and at the eight round it 10 m away at least 0.5 m under the water (_open_water).
##     ... --farwater-why            prints every square where the far view is dry over water
## Made fault: --far-cut-off (core/city.gd draws no earthwork's square finely, as before) must FAIL FW1.

var main: Node
var city: Node3D
var said := 0
var failed := 0


func run(m: Node) -> void:
	main = m
	name = "FarWaterTool"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	var why := "--farwater-why" in OS.get_cmdline_user_args()
	var cs: float = city.cell_size
	# What is drawn far off, at each place (x, z) in metres on the 10 m lattice offset by 5 (never on a square's edge):
	# the highest top drawn there by the far country's pieces and by each listed square's own far land.
	var drawn := {}
	var holder: Node = city.get_node_or_null("FarCountry")
	if holder != null:
		for piece in holder.get_children():
			if piece is MeshInstance3D and str(piece.name).begins_with("Far_"):
				var arrays: Array = (piece.mesh as ArrayMesh).surface_get_arrays(0)
				_lay(drawn, arrays[Mesh.ARRAY_VERTEX], arrays[Mesh.ARRAY_INDEX], (piece as Node3D).global_transform)
	var squares := 0
	var country := 0
	var wet := 0
	var dry_far := 0
	var unseen := 0
	var worst := {}
	for k: Vector2i in city.earth.touch:
		if not (city.is_open_country(k) or city.cells.has(k)):
			continue
		if city.cells.has(k):
			var land: Array = load("res://core/far_view.gd")._land_arrays(city, k)
			_lay(drawn, land[0], land[3], Transform3D.IDENTITY)
		else:
			country += 1
		squares += 1
		var level: float = city.water_of(k)
		var here := 0
		for j in 10:
			for i in 10:
				var x := (k.x - 0.5) * cs + 5.0 + i * 10.0
				var z := (k.y - 0.5) * cs + 5.0 + j * 10.0
				if not _open_water(x, z, level):
					continue
				wet += 1
				var at := Vector2i(roundi(x), roundi(z))
				if not drawn.has(at):
					unseen += 1
					continue
				if float(drawn[at]) > level + 0.05:
					dry_far += 1
					here += 1
					if why and here <= 3:
						print("FARWATER   at (%.0f, %.0f): the ground %.2f, drawn from afar %.2f, the water %.2f%s" % [x, z, city.height(x, z), drawn[at], level,
							" (drawn from the real ground)" if city.far_cut.has(k) else ""])
		if here > 0:
			worst[k] = here
	var off := 0.0
	var off_at := Vector2.ZERO
	for k: Vector2i in city.far_cut:
		for j in 10:
			for i in 10:
				var x := (k.x - 0.5) * cs + 5.0 + i * 10.0
				var z := (k.y - 0.5) * cs + 5.0 + j * 10.0
				var d := absf(float(drawn.get(Vector2i(roundi(x), roundi(z)), INF)) - city.height(x, z))
				if d > off:
					off = d
					off_at = Vector2(x, z)
				if d > 1.0 and "--farwater-why" in OS.get_cmdline_user_args():
					print("FARWATER off: (%.0f, %.0f) drawn %.2f, the ground now %.2f" % [x, z, drawn.get(Vector2i(roundi(x), roundi(z)), INF), city.height(x, z)])
	print("FARWATER the squares drawn from the real ground: at most %.2f m off it, at (%.0f, %.0f)" % [off, off_at.x, off_at.y])
	var keys := worst.keys()
	keys.sort_custom(func(a, b): return worst[a] > worst[b])
	var top: Array = []
	for n in mini(6, keys.size()):
		top.append("(%d, %d) %d" % [keys[n].x * cs, keys[n].y * cs, worst[keys[n]]])
	print("FARWATER %d squares an earthwork reaches into (%d of open country, %d of those drawn from the real ground; the far country built in %d ms, %d squares' ground looked at in %d ms of it), %d places 10 m apart in open water there" % [
		squares, country, city.far_cut.size(), int(city.stats.get("far_country_ms", -1)), int(city.stats.get("far_cut_looked", 0)), int(city.stats.get("far_cut_ms", 0)), wet])
	if why:
		for k in keys:
			print("FARWATER dry from afar: the square at (%d, %d)%s, %d places" % [k.x * cs, k.y * cs, " (a listed block)" if city.cells.has(k) else "", worst[k]])
	_say(wet > 0 and dry_far == 0 and unseen == 0,
		"FW1 the far view shows the water where an earthwork cuts under it: %d of %d places in open water are dry from afar, %d not drawn at all%s" % [
			dry_far, wet, unseen, "" if top.is_empty() else "; the most in the squares at " + ", ".join(top)])
	var want := 1
	print("FAR_WATER: %s" % ("PASS" if failed == 0 and said >= want else "FAIL (%d failed, %d of %d verdicts)" % [failed, said, want]))
	await get_tree().physics_frame
	get_tree().quit(1 if failed > 0 or said < want else 0)


## Is (x, z) open water: the ground there and at the eight places 10 m round it at least 0.5 m under `level`? A sliver
## of water narrower than that is a pixel or less from afar, and the far view's own lattice (far_view.gd: 20 m) cannot
## draw it.
func _open_water(x: float, z: float, level: float) -> bool:
	for dz in [-10.0, 0.0, 10.0]:
		for dx in [-10.0, 0.0, 10.0]:
			if city.height(x + dx, z + dz) >= level - 0.5:
				return false
	return true


## Each upward triangle's top at every place of the 10 m lattice (offset 5) inside it, keeping the highest.
func _lay(drawn: Dictionary, verts: PackedVector3Array, idx: PackedInt32Array, xf: Transform3D) -> void:
	for t in range(0, idx.size(), 3):
		var a: Vector3 = xf * verts[idx[t]]
		var b: Vector3 = xf * verts[idx[t + 1]]
		var c: Vector3 = xf * verts[idx[t + 2]]
		var d := (b.x - a.x) * (c.z - a.z) - (c.x - a.x) * (b.z - a.z)
		if absf(d) < 0.01:
			continue                     # a skirt, standing on its edge
		var lo_x := ceili((minf(a.x, minf(b.x, c.x)) - 5.0) / 10.0)
		var hi_x := floori((maxf(a.x, maxf(b.x, c.x)) - 5.0) / 10.0)
		var lo_z := ceili((minf(a.z, minf(b.z, c.z)) - 5.0) / 10.0)
		var hi_z := floori((maxf(a.z, maxf(b.z, c.z)) - 5.0) / 10.0)
		for zi in range(lo_z, hi_z + 1):
			for xi in range(lo_x, hi_x + 1):
				var px := xi * 10.0 + 5.0
				var pz := zi * 10.0 + 5.0
				var u := ((b.x - px) * (c.z - pz) - (c.x - px) * (b.z - pz)) / d
				var v := ((c.x - px) * (a.z - pz) - (a.x - px) * (c.z - pz)) / d
				var w := 1.0 - u - v
				if u < -0.0001 or v < -0.0001 or w < -0.0001:
					continue
				var y := u * a.y + v * b.y + w * c.y
				var at := Vector2i(roundi(px), roundi(pz))
				drawn[at] = maxf(float(drawn.get(at, -INF)), y)


func _say(ok: bool, what: String) -> void:
	print("FARWATER %s: %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1
