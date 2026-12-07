extends Node
## Check K8, the middle level (the kept city, step 6; Ada's design, the DEVLOG's Iteration 175,
## sections 7 and 9; core/middle.gd).
##   godot --headless --path . -- --host --middle --map=base:region --bake-dir=<name> [--port=N]
##                                [--middle-fault=height|paint|mask]
## Needs a whole cache first (python3 tools/bake.py --dir <name>), whose tiles it makes.
## The loader is held: nothing near is built but what this check builds.
##   MAKE      every tile holding a kept square made from the files and saved; a second pass makes
##             none (each is fresh by its stamp). Says the count, time, size and triangles.
##   HEIGHT    300 places on the ways' paving of squares between the reach (STREAM.least_reach) and
##             middle_far from the start: the near paving as the game puts it from the square's file
##             (core/baked.gd put_street, under a root at the square's place) against the middle
##             tile's paving straight under it: within 0.2 m. (--middle-fault=height lifts it 0.5 m.)
##   PAINT     each of those tiles has as many marking points (a ways colour brighter than 0.75) as
##             its squares' near paving. (--middle-fault=paint paints them over.)
##   MASK      with the tiles round the start read in (on worker threads, as the game does): a held
##             square is green in the mask, its far stand-in and far ways hidden; its near square in,
##             it is red too (the middle tile's shader leaves red out); the tile dropped, it is neither,
##             and the far stand-in and far ways are back. (--middle-fault=mask: never red.)
##   COST      a mover flown straight across the map at 30, 60 and 95 m/s for 16 s each: tiles read a
##             second, the main thread's ms to put a tile in (mean, most), tiles in the tree, and how
##             many tiles inside middle_far with a file were still not in (late).
##   JET       an aircraft 300 m over the middle of the map: what is drawn at each distance.
## Ends MIDDLE: PASS or MIDDLE: FAIL (...). Measured headless: nothing is drawn, so what the PC's
## pictures judge (the look, the seams, the swap) is not judged here.

const Baked := preload("res://core/baked.gd")
const Middle := preload("res://core/middle.gd")
const FarView := preload("res://core/far_view.gd")

var main: Node
var city: Node
var failed: Array = []


func _verdict(name: String, ok: bool, detail: String) -> void:
	print("MIDDLE %s: %s (%s)" % [name, "PASS" if ok else "FAILED", detail])
	if not ok:
		failed.append(name)


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	for r in ["base:police", "base:traffic", "base:pedestrians"]:
		Rules.set_value(r, 0)
	for i in 10:
		await get_tree().physics_frame
	city.set_physics_process(false)
	var st: Dictionary = city.middle
	if st.is_empty() or not st.get("on", false):
		_verdict("on", false, "no middle level on this map (no extent, or middle_far 0)")
		_end()
		return
	var start: Vector3 = main.local_player().global_position
	# MAKE
	var a: Array = Middle.make_all(city)
	var files := 0
	for f in DirAccess.get_files_at(Baked.dir_of(city)):
		if RegEx.create_from_string("^(-?\\d+)_(-?\\d+)\\.res$").search(f) != null:
			files += 1
	print("MIDDLE MAKE: %d tiles made, %d fresh, in %d ms (%.1f ms a tile); %.1f MB on disk; paving %d triangles, ground %d, %d boxes; %d of %d kept squares held by a tile (the rest: a file whose stamp is not this machine's); %d tile files refused (an old form)" % [a[0], a[1], a[2], float(a[2]) / maxi(1, a[0]), a[3] / 1048576.0, a[4], a[5], a[6], a[7], files, Middle.refused])
	var b: Array = Middle.make_all(city)
	_verdict("MAKE", a[0] + a[1] > 0 and b[0] == 0 and b[1] == a[0] + a[1], "%d tiles; made again: %d made, %d fresh" % [a[0] + a[1], b[0], b[1]])
	var total_tiles: int = a[0] + a[1]
	# HEIGHT and PAINT
	var reach: float = float(city.stream.get("least_reach", 350.0))
	var far: float = float(st["far"])
	var places: Array = []           # [k, Vector3 on the near paving]
	var tiles_seen := {}
	var keys: Array = []
	var dir := DirAccess.open(Baked.dir_of(city))
	for f in dir.get_files():
		var mt := RegEx.create_from_string("^(-?\\d+)_(-?\\d+)\\.res$").search(f)
		if mt == null:
			continue
		var k := Vector2i(int(mt.get_string(1)), int(mt.get_string(2)))
		var d := Vector2(k.x * city.cell_size, k.y * city.cell_size).distance_to(Vector2(start.x, start.z))
		if d >= reach and d <= far:
			keys.append(k)
	var rng := RandomNumberGenerator.new()
	rng.seed = 90
	var tried := 0
	var height_bad := 0
	var height_most := 0.0
	var paint_bad: Array = []
	var near_paint := {}             # tile -> marking points in its squares' near paving
	var holder := Node3D.new()
	main.world.add_child(holder)
	var tile_meshes := {}            # tile -> [TriangleMesh of its paving, its data]
	while places.size() < 300 and tried < 4000 and not keys.is_empty():
		tried += 1
		var k: Vector2i = keys[rng.randi() % keys.size()]
		var t := Middle.tile_of(k)
		if not tile_meshes.has(t):
			var plain = Middle.load_tile(Middle.path_of(city, t))
			var data = Middle.from_plain(plain) if plain != null else null
			if data == null or data.paving == null or data.paving.get_surface_count() == 0:
				tile_meshes[t] = null
			else:
				tile_meshes[t] = [data.paving.generate_triangle_mesh(), data]
		if tile_meshes[t] == null or not k in tile_meshes[t][1].squares:
			continue
		var file = Baked.load_file(Baked.path_of(city, k))
		if file == null:
			continue
		var root := Node3D.new()
		root.position = city.origin(k)
		holder.add_child(root)
		var made: Array = Baked.put_street(city, k, file, root)
		var pts: Array = []          # near paving triangles' middles (global)
		var bright := 0
		for n: Node in _all(made):
			if n is MeshInstance3D and n.material_override == city.ways._material:
				var mi := n as MeshInstance3D
				var x := mi.global_transform
				for s in mi.mesh.get_surface_count():
					var arr: Array = mi.mesh.surface_get_arrays(s)
					var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
					var c = arr[Mesh.ARRAY_COLOR]
					if c is PackedColorArray:
						for col: Color in c:
							if col.v > 0.75:
								bright += 1
					var idx = arr[Mesh.ARRAY_INDEX]
					if not (idx is PackedInt32Array) or idx.is_empty():
						idx = PackedInt32Array(range(v.size()))     # (the ways' mesh has no index)
					if idx.size() >= 3:
						for q in range(0, idx.size() - 2, 3):
							var p: Vector3 = x * ((v[idx[q]] + v[idx[q + 1]] + v[idx[q + 2]]) / 3.0)
							var nrm := (v[idx[q + 1]] - v[idx[q]]).cross(v[idx[q + 2]] - v[idx[q]])
							if nrm.length() > 0.01 and absf(nrm.normalized().y) > 0.9:
								pts.append(p)        # (a face that lies flat: paving, not a kerb's face)
		if not tiles_seen.has([t, k]):
			tiles_seen[[t, k]] = true
			near_paint[t] = int(near_paint.get(t, 0)) + bright
		root.queue_free()
		if pts.is_empty():
			continue
		var p: Vector3 = pts[rng.randi() % pts.size()]
		var hit: Dictionary = (tile_meshes[t][0] as TriangleMesh).intersect_ray(p + Vector3.UP * 0.05, Vector3.DOWN)
		var hit_up: Dictionary = (tile_meshes[t][0] as TriangleMesh).intersect_ray(p - Vector3.UP * 0.05, Vector3.UP)
		var off := INF
		if not hit.is_empty():
			off = minf(off, absf(hit["position"].y - p.y))
		if not hit_up.is_empty():
			off = minf(off, absf(hit_up["position"].y - p.y))
		if not hit.is_empty() or not hit_up.is_empty():
			# The nearest paving above or below, from well clear (a deck over a road: the closer one).
			pass
		else:
			var far_hit: Dictionary = (tile_meshes[t][0] as TriangleMesh).intersect_ray(p + Vector3.UP * 50.0, Vector3.DOWN)
			if not far_hit.is_empty():
				off = absf(far_hit["position"].y - p.y)
		places.append([k, p])
		if off > 0.2:
			height_bad += 1
			if height_bad <= 3:
				print("MIDDLE HEIGHT off: %s at %s: %.2f m" % [k, p, off])
		elif off < INF:
			height_most = maxf(height_most, off)
	holder.queue_free()
	_verdict("HEIGHT", places.size() >= 300 and height_bad == 0, "%d places on the paving of %d tiles between %.0f and %.0f m: %d more than 0.2 m off (the most within it %.3f m)" % [places.size(), tile_meshes.size(), reach, far, height_bad, height_most])
	var paint_tiles := 0
	for t: Vector2i in near_paint:
		if tile_meshes.get(t) == null:
			continue
		# Only tiles all of whose held squares were looked at can be counted whole.
		var looked := 0
		for kk: Vector2i in tile_meshes[t][1].squares:
			if tiles_seen.has([t, kk]):
				looked += 1
		if looked != tile_meshes[t][1].squares.size():
			continue
		paint_tiles += 1
		var mid := 0
		var arr: Array = (tile_meshes[t][1].paving as ArrayMesh).surface_get_arrays(0)
		for col: Color in arr[Mesh.ARRAY_COLOR]:
			if col.v > 0.75:
				mid += 1
		if mid != int(near_paint[t]):
			paint_bad.append("%s: %d against %d" % [t, mid, near_paint[t]])
	var with_paint := 0
	for t in near_paint:
		if int(near_paint[t]) > 0:
			with_paint += 1
	_verdict("PAINT", paint_tiles > 0 and with_paint > 0 and paint_bad.is_empty(), "%d tiles counted whole (%d with markings): %s" % [paint_tiles, with_paint, "every marking point there" if paint_bad.is_empty() else ", ".join(paint_bad.slice(0, 3))])
	# MASK
	await _mask(st, start)
	# COST
	for v in [30.0, 60.0, 95.0]:
		await _cost(st, v, start)
	# JET
	await _jet(st, total_tiles)
	_end()


func _all(top: Array) -> Array:
	var out: Array = []
	var stack: Array = top.duplicate()
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		out.append(n)
		stack.append_array(n.get_children())
	return out


func _settle(st: Dictionary, anchors: Array, secs: float) -> void:
	var until := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < until:
		Middle.update(city, st, anchors)
		for i in 15:
			await get_tree().process_frame
			Middle.update(city, st, anchors, false)
		if st["loading"].is_empty() and _late(st, anchors) == 0:
			break


func _mask_px(k: Vector2i) -> Color:
	return city._built_mask.get_pixel(k.x - city._ext_lo.x, k.y - city._ext_lo.y)


func _mask(st: Dictionary, start: Vector3) -> void:
	await _settle(st, [start], 20.0)
	var k = null
	for t: Vector2i in st["tiles"]:
		for kk: Vector2i in st["tiles"][t][1]:
			if city.far.has(kk) and not city._near_in.has(kk):
				k = kk
				break
		if k != null:
			break
	if k == null:
		_verdict("MASK", false, "no tile with a listed square read in round the start (%d tiles in)" % st["tiles"].size())
		return
	var tk := Middle.tile_of(k)
	var px := _mask_px(k)
	var held_ok: bool = px.g > 0.5 and px.r < 0.5 and not city.far[k].visible and (city.far_ways.is_empty() or FarView.ways_hidden(city.far_ways, k))
	city._far_show(k, false)                     # its near square's last piece in
	var px2 := _mask_px(k)
	var near_ok: bool = px2.r > 0.5 and px2.g > 0.5 and not city.far[k].visible
	city._far_show(k, true)                      # taken down again
	Middle.drop(city, st, tk)
	var px3 := _mask_px(k)
	var out_ok: bool = px3.r < 0.5 and px3.g < 0.5 and city.far[k].visible and (city.far_ways.is_empty() or not FarView.ways_hidden(city.far_ways, k))
	_verdict("MASK", held_ok and near_ok and out_ok, "square %s of tile %s (%d tiles in round the start): held %s (mask %.0f/%.0f, far stand-in %s); near in %s (mask %.0f/%.0f); tile out %s (mask %.0f/%.0f, far stand-in %s)" % [k, tk, st["tiles"].size(), held_ok, px.r, px.g, "hidden" if not city.far[k].visible else "shown", near_ok, px2.r, px2.g, out_ok, px3.r, px3.g, "shown" if city.far[k].visible else "hidden"])


## Tiles inside middle_far of an anchor with a file, not in the tree.
func _late(st: Dictionary, anchors: Array) -> int:
	var n := 0
	var size: float = city.cell_size * Middle.TILE
	for a in anchors:
		var p := Vector2(a.x, a.z)
		var r: float = float(st["far"])
		var lo := Middle.tile_of(Vector2i(floori((p.x - r) / city.cell_size), floori((p.y - r) / city.cell_size)))
		var hi := Middle.tile_of(Vector2i(ceili((p.x + r) / city.cell_size), ceili((p.y + r) / city.cell_size)))
		for tz in range(lo.y, hi.y + 1):
			for tx in range(lo.x, hi.x + 1):
				var t := Vector2i(tx, tz)
				if Middle.centre(city, t).distance_to(p) > r - size * 0.71:
					continue
				if st["tiles"].has(t) or st["checked"].get(t, true) == false:
					continue
				if FileAccess.file_exists(Middle.path_of(city, t)):      # (not st.exists: a tile not asked for yet is late too)
					n += 1
	return n


func _clear(st: Dictionary) -> void:
	Middle.finish(st)
	st["results"].clear()
	for t in st["tiles"].keys():
		Middle.drop(city, st, t)


func _cost(st: Dictionary, speed: float, start: Vector3) -> void:
	_clear(st)
	var lo: Vector2i = city._ext_lo
	var hi: Vector2i = city._ext_hi
	var from: Vector2 = Vector2(lo.x, lo.y) * float(city.cell_size)
	var to: Vector2 = Vector2(hi.x, hi.y) * float(city.cell_size)
	var dir: Vector2 = (to - from).normalized()
	from = Vector2(start.x, start.z) - dir * speed * 8.0      # (through the start, the middle of the city: 16 s, half each side)
	st["put_ms"] = 0.0
	st["put_most"] = 0.0
	st["puts"] = 0
	await _settle(st, [Vector3(from.x, 300.0, from.y)], 30.0)     # (the disc filled first: what is late is the flight's, not the start's)
	st["put_ms"] = 0.0
	st["put_most"] = 0.0
	st["puts"] = 0
	var drops0: int = st["drops"]
	var secs := 16.0
	var began := Time.get_ticks_msec()
	var late_most := 0
	var late_sum := 0
	var ticks := 0
	var in_most := 0
	var upd_most := 0.0
	var frame_most := 0.0
	var tick_at := 0.0
	while true:
		var t := (Time.get_ticks_msec() - began) / 1000.0
		if t >= secs:
			break
		var at2: Vector2 = from + dir * speed * t
		var at := Vector3(at2.x, 300.0, at2.y)
		if t >= tick_at:                          # as city.gd does: every 0.25 s
			tick_at += 0.25
			var u0 := Time.get_ticks_usec()
			Middle.update(city, st, [at])
			upd_most = maxf(upd_most, (Time.get_ticks_usec() - u0) / 1000.0)
			if t > 2.0:                           # (the first two seconds fill the disc from nothing)
				var late := _late(st, [at])
				late_most = maxi(late_most, late)
				late_sum += late
				ticks += 1
			in_most = maxi(in_most, st["tiles"].size())
		else:
			var f0 := Time.get_ticks_usec()
			Middle.update(city, st, [at], false)
			frame_most = maxf(frame_most, (Time.get_ticks_usec() - f0) / 1000.0)
		await get_tree().process_frame
	var puts: int = st["puts"]
	print("MIDDLE COST %.0f m/s: %d tiles read in %.0f s (%.2f a second), %d dropped; put in the tree %.2f ms a tile on the main thread (most %.2f); update most %.2f ms (a frame's most %.2f); tiles in the tree at most %d; late after 2 s: %.2f on average, at most %d" % [speed, puts, secs, puts / secs, int(st["drops"]) - drops0, float(st["put_ms"]) / maxi(1, puts), float(st["put_most"]), upd_most, frame_most, in_most, float(late_sum) / maxi(1, ticks), late_most])
	if float(st["put_most"]) > 12.0:
		_verdict("COST %.0f" % speed, false, "a tile put in the tree took %.2f ms, past the 12 ms ceiling" % float(st["put_most"]))


func _jet(st: Dictionary, total_tiles: int) -> void:
	_clear(st)
	var mid: Vector2 = (Vector2(city._ext_lo) + Vector2(city._ext_hi)) * 0.5 * float(city.cell_size)
	# The middle of the map may be sea: the kept square nearest it.
	var best := Vector2.INF
	var dir := DirAccess.open(Baked.dir_of(city))
	for f in dir.get_files():
		var mt := RegEx.create_from_string("^(-?\\d+)_(-?\\d+)\\.res$").search(f)
		if mt != null:
			var p: Vector2 = Vector2(int(mt.get_string(1)), int(mt.get_string(2))) * float(city.cell_size)
			if p.distance_to(mid) < best.distance_to(mid):
				best = p
	var at := Vector3(best.x, city.height(best.x, best.y) + 300.0, best.y)
	await _settle(st, [at], 30.0)
	var near_state: Array = []
	for w: Array in st["want"].slice(0, 6):
		var t: Vector2i = w[1]
		near_state.append("%s at %.0f m: %s" % [t, w[0], "in" if st["tiles"].has(t) else ("reading" if st["loading"].has(t) else ("stale" if st["checked"].get(t, true) == false else ("no file" if not st.get("exists", {}).get(t, true) else "not asked")))])
	print("MIDDLE JET nearest tiles: %s" % ", ".join(near_state))
	var bands := [[0.0, 350.0], [350.0, 1000.0], [1000.0, 2000.0], [2000.0, 3000.0]]
	var line: Array = []
	var tri := 0
	for band: Array in bands:
		var held := 0
		var kept := 0
		var r0: float = band[0]
		var r1: float = band[1]
		for f in dir.get_files():
			var mt := RegEx.create_from_string("^(-?\\d+)_(-?\\d+)\\.res$").search(f)
			if mt == null:
				continue
			var k := Vector2i(int(mt.get_string(1)), int(mt.get_string(2)))
			var d := Vector2(k.x * city.cell_size, k.y * city.cell_size).distance_to(Vector2(at.x, at.z))
			if d < r0 or d >= r1:
				continue
			kept += 1
			if city.mid_on.has(k):
				held += 1
		line.append("%.0f to %.0f m: %d of %d kept squares on the middle level" % [r0, r1, held, kept])
	for t in st["tiles"]:
		var node: Node = st["tiles"][t][0]
		for ch in node.get_children():
			if ch is MeshInstance3D:
				tri += Middle._tris(ch.mesh)
			elif ch is MultiMeshInstance3D:
				tri += ch.multimesh.instance_count * 12
	print("MIDDLE JET at %s, 300 m up: %d tiles in (of %d), %d draws, %d triangles; %s; beyond: the far view and far sheet; inside the reach (350 m) the near squares as the loader builds them (held here)" % [at, st["tiles"].size(), total_tiles, st["tiles"].size() * 3, tri, "; ".join(line)])
	_verdict("JET", st["tiles"].size() > 0 and _late(st, [at]) == 0, "%d tiles in, %d late" % [st["tiles"].size(), _late(st, [at])])


func _end() -> void:
	if not city.middle.is_empty():
		Middle.finish(city.middle)
	print("MIDDLE: PASS" if failed.is_empty() else "MIDDLE: FAIL (%s)" % ", ".join(failed))
	get_tree().quit(0 if failed.is_empty() else 1)
