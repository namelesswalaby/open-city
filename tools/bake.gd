extends Node
## The kept city, step 1 (Ada's design, the DEVLOG's Iteration 175): the measure K0, and
## the street's part of a square kept in a file (core/baked.gd) checked by K1 and K2.
##
##   godot --headless --path . -- --host --bake --map=base:region [--port=N]
##   switches: --bake-fault   one point of one kept street is moved in its file (K1 must FAIL)
##             --bake-only=k0 the measure alone; --bake-only=k1 the kept street alone
##
## K0, the measure (section 2 and 9). Sixty squares of every kind (the roundabouts, avenue
##    squares, motorway squares, scene blocks, bare country), built here with the loader held,
##    piece by piece. Each piece's nodes are packed and saved (user://bake_k0/, compressed),
##    then read back with ResourceLoader's threads, 1, 2 and 4 files out at once; then made
##    (instantiate) and added to the tree on the main thread. It prints, by piece and kind:
##    the size on disk, the time the files were out, the main thread's ms to make and to add,
##    against the ms the same piece took built live; and the errors the engine logged while
##    files were out. Measured, not judged: the numbers go in the DEVLOG against section 8
##    (3 ms a square in all, no slice over 2 ms). Its last line is K0: DONE.
## K1, the same street. For every listed square with ways and 300 squares with ways, the
##    street piece is built live, kept in a file (core/baked.gd: read off the built nodes),
##    read back and put in the tree in place of the live one; every node's name, kind, place,
##    groups, layers and metadata, every mesh's points, normals and colours and material,
##    every shape and every row are the same.
## K2, how much is kept: of those squares, how many street pieces were kept and how many
##    refused, and why, by kind. It fails if any square with ways refused its street.
## Ends BAKE: PASS (n verdicts) or BAKE: FAIL (n of m): <which>.

const Baked := preload("res://core/baked.gd")

var main: Node
var city: Node
var said := 0
var failed: Array = []
var only := ""
var fault := false
var errors := 0                    # what the engine logged as errors (the logger below)
var _logger = null


class Counter extends Logger:
	var n := 0
	var last := ""
	func _log_error(_function: String, _file: String, _line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _script_backtrace: Array) -> void:
		if error_type == ERROR_TYPE_WARNING:
			return
		n += 1
		last = rationale if rationale != "" else code
	func _log_message(_message: String, _error: bool) -> void:
		pass


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bake-only="):
			only = a.get_slice("=", 1)
		elif a == "--bake-fault":
			fault = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	for i in 30:
		await get_tree().physics_frame
	_logger = Counter.new()
	OS.add_logger(_logger)
	city.bake = false                     # (every square this tool builds is built live: K1 compares a file with the live build, never a file with a file; the batches still keep their places)
	city.set_physics_process(false)       # the loader held: nothing builds or takes down a square but this tool
	if only != "k1":
		await _k0()
	if only != "k0":
		await _k1()
	city.set_physics_process(true)
	OS.remove_logger(_logger)
	if only == "k0":
		print("BAKE: K0 only, nothing judged")
	else:
		print("BAKE: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL (%d of %d): %s" % [failed.size(), said, "; ".join(failed)]))
	get_tree().quit()


func _verdict(name: String, ok: bool, detail: String) -> void:
	said += 1
	print("BAKE %s: %s (%s)" % [name, "PASS" if ok else "FAILED", detail])
	if not ok:
		failed.append(name)


func _ms(a: int) -> float:
	return float(Time.get_ticks_usec() - a) / 1000.0


## What kind of square k is, for the measure: roundabout, avenue, motorway, scene, country, other.
func _kind(k: Vector2i) -> String:
	var cell = city.cell_at(k)
	if cell == null:
		return ""
	var id := str(cell["block_id"])
	if id.begins_with("base:circle"):
		return "roundabout"
	if cell["block"].has("scene"):
		return "scene"
	var kinds: Dictionary = {}
	for p: Dictionary in city.way_strips(k):
		kinds[str(p["kind"])] = true
	if kinds.has("motorway"):
		return "motorway"
	if kinds.has("avenue"):
		return "avenue"
	if cell.get("open", false) and kinds.is_empty():
		return "country"
	return "ways" if not kinds.is_empty() else "other"


## A square nobody has built and is not building, far enough from the player that the
## (held) loader would not want it.
func _free_square(k: Vector2i) -> bool:
	var cell = city.cell_at(k)
	return cell != null and cell["root"] == null and not cell.has("building") and not cell.has("waking")


## Square k free to be built here: taken down first if the loader had built it (the
## roundabouts stand near the start). False while it is half built or waking.
func _make_free(k: Vector2i) -> bool:
	var cell = city.cell_at(k)
	if cell == null or cell.has("building") or cell.has("waking"):
		return false
	if cell["root"] != null:
		city._unload(k)
	return true


## Sixty squares: every roundabout (up to 6), 12 avenue, 12 motorway, 12 scene, 18 bare country.
func _sample() -> Array:
	var want := {"roundabout": 6, "avenue": 12, "motorway": 12, "scene": 12, "country": 18}
	var got: Dictionary = {}
	var out: Array = []
	var pool: Array = city.cells.keys()
	if city.ways != null:
		pool.append_array(city.ways.in_cell.keys())
	pool.sort()
	var seen: Dictionary = {}
	for i in range(0, pool.size(), 3):
		var k: Vector2i = pool[i]
		if seen.has(k) or not _free_square(k):
			continue
		seen[k] = true
		var kd := _kind(k)
		if want.has(kd) and int(got.get(kd, 0)) < int(want[kd]):
			got[kd] = int(got.get(kd, 0)) + 1
			out.append(k)
	for i in range(0, pool.size()):           # (a second pass for the roundabouts, which are few)
		var k: Vector2i = pool[i]
		if not seen.has(k) and _kind(k) == "roundabout" and _make_free(k) and int(got.get("roundabout", 0)) < 6:
			seen[k] = true                    # (the pool holds a listed square with ways twice)
			got["roundabout"] = int(got.get("roundabout", 0)) + 1
			out.append(k)
	var r := 0
	while int(got.get("country", 0)) < 18 and r < 4000:  # bare country: open squares spread over the map, no way in them
		r += 1
		var k := Vector2i(city._ext_lo.x + (r * 37) % maxi(1, city._ext_hi.x - city._ext_lo.x), city._ext_lo.y + (r * 53) % maxi(1, city._ext_hi.y - city._ext_lo.y))
		if not seen.has(k) and _free_square(k) and _kind(k) == "country":
			seen[k] = true
			got["country"] = int(got.get("country", 0)) + 1
			out.append(k)
	print("K0 squares: %s" % str(got))
	return out


## Build square k with the loader's own steps; return [[piece, live ms, [nodes it added]], ...].
func _build(k: Vector2i) -> Array:
	var out: Array = []
	var done := false
	while not done:
		var cell: Dictionary = city.cell_at(k)
		var root: Node3D = cell["building"]["root"] if cell.has("building") else null
		var had: Array = root.get_children() if root != null else []
		var stage: int = int(cell["building"]["stage"]) if cell.has("building") else 0
		var piece: String = city.BUILD_PIECES[stage]
		var a := Time.get_ticks_usec()
		done = city._build_step(k)
		var ms := _ms(a)
		root = cell["building"]["root"] if cell.has("building") else cell["root"]
		var added: Array = []
		for ch in root.get_children():
			if not had.has(ch):
				added.append(ch)
		out.append([piece, ms, added])
	return out


func _own(n: Node, top: Node) -> int:
	var c := 0
	for ch in n.get_children():
		ch.owner = top
		c += 1 + _own(ch, top)
	return c


func _k0() -> void:
	var dir := "user://bake_k0"
	DirAccess.make_dir_recursive_absolute(dir)
	var squares := _sample()
	var files: Array = []              # [path, kind, piece, kb, live ms, origin]
	var live_sq: Dictionary = {}       # kind -> [squares, ms in all, slowest piece ms]
	for k: Vector2i in squares:
		var kd := _kind(k)
		var built := _build(k)
		var root: Node3D = city.cell_at(k)["root"]
		var sq_ms := 0.0
		var sq_most := 0.0
		for b: Array in built:
			sq_ms += float(b[1])
			sq_most = maxf(sq_most, float(b[1]))
			if (b[2] as Array).is_empty():
				continue
			var holder := Node3D.new()
			holder.name = "Piece"
			for ch: Node in b[2]:
				root.remove_child(ch)
				holder.add_child(ch)
			_own(holder, holder)
			var ps := PackedScene.new()
			var ok := ps.pack(holder) == OK
			for ch: Node in b[2]:
				holder.remove_child(ch)
				root.add_child(ch)
			holder.free()
			if not ok:
				print("K0 pack failed: %s %s" % [k, b[0]])
				continue
			var path := dir.path_join("%d_%d_%s.scn" % [k.x, k.y, str(b[0]).replace(" ", "_")])
			if ResourceSaver.save(ps, path, ResourceSaver.FLAG_COMPRESS) != OK:
				print("K0 save failed: %s" % path)
				continue
			var kb := float(FileAccess.get_file_as_bytes(path).size()) / 1024.0
			files.append([path, kd, str(b[0]), kb, float(b[1]), city.origin(k)])
		var l: Array = live_sq.get(kd, [0, 0.0, 0.0])
		l[0] += 1
		l[1] += sq_ms
		l[2] = maxf(float(l[2]), sq_most)
		live_sq[kd] = l
		city._unload(k)
		await get_tree().process_frame
	for kd in live_sq:
		var l: Array = live_sq[kd]
		print("K0 LIVE %s x%d: %.1f ms a square built live, slowest piece %.1f ms" % [kd, l[0], float(l[1]) / maxi(1, l[0]), l[2]])
	var holder := Node3D.new()
	holder.name = "K0Holder"
	main.world.add_child(holder)
	for out_at_once: int in [1, 2, 4]:
		var by: Dictionary = {}        # "kind|piece" -> [n, kb, out ms, make ms, add ms, max make, max add, live ms]
		var sq: Dictionary = {}        # origin -> [kind, make+add ms, slowest make+add]
		var errs_before: int = _logger.n
		var wall := Time.get_ticks_usec()
		var out_ms := 0.0
		for i in range(0, files.size(), out_at_once):
			var batch: Array = files.slice(i, i + out_at_once)
			var a := Time.get_ticks_usec()
			for f: Array in batch:
				ResourceLoader.load_threaded_request(f[0], "PackedScene", false, ResourceLoader.CACHE_MODE_IGNORE)
			var waiting := true
			while waiting:                       # (the frames go on drawing while the files are out, as in play)
				waiting = false
				for f: Array in batch:
					if ResourceLoader.load_threaded_get_status(f[0]) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
						waiting = true
				if waiting:
					await get_tree().process_frame
			out_ms += _ms(a)
			for f: Array in batch:
				var got := ResourceLoader.load_threaded_get(f[0]) as PackedScene
				if got == null:
					print("K0 read failed: %s" % f[0])
					continue
				a = Time.get_ticks_usec()
				var inst: Node3D = got.instantiate()
				var make_ms := _ms(a)
				inst.position = f[5]
				a = Time.get_ticks_usec()
				holder.add_child(inst)
				var add_ms := _ms(a)
				var key := "%s|%s" % [f[1], f[2]]
				var e: Array = by.get(key, [0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
				e[0] += 1
				e[1] += float(f[3])
				e[3] += make_ms
				e[4] += add_ms
				e[5] = maxf(float(e[5]), make_ms)
				e[6] = maxf(float(e[6]), add_ms)
				e[7] += float(f[4])
				by[key] = e
				var s: Array = sq.get(f[5], [f[1], 0.0, 0.0])
				s[1] += make_ms + add_ms
				s[2] = maxf(float(s[2]), make_ms + add_ms)
				sq[f[5]] = s
			await get_tree().physics_frame       # (Jolt's turn: what a solid costs once it is in)
			for ch in holder.get_children():
				ch.free()
		var wall_ms := _ms(wall)
		var keys: Array = by.keys()
		keys.sort()
		for key: String in keys:
			var e: Array = by[key]
			var n := float(e[0])
			print("K0 %d OUT %s x%d: %.1f KB on disk; make %.2f ms (most %.2f), add %.2f ms (most %.2f); built live %.2f ms" % [out_at_once, key, e[0], e[1] / n, e[3] / n, e[5], e[4] / n, e[6], e[7] / n])
		var kinds: Dictionary = {}
		for o in sq:
			var s: Array = sq[o]
			var kk: Array = kinds.get(s[0], [0, 0.0, 0.0, 0.0])
			kk[0] += 1
			kk[1] += float(s[1])
			kk[2] = maxf(float(kk[2]), float(s[1]))
			kk[3] = maxf(float(kk[3]), float(s[2]))
			kinds[s[0]] = kk
		for kd in kinds:
			var kk: Array = kinds[kd]
			print("K0 %d OUT SQUARE %s x%d: main thread %.2f ms a square (most %.2f), slowest slice %.2f ms; against 3 ms a square, 2 ms a slice" % [out_at_once, kd, kk[0], float(kk[1]) / kk[0], kk[2], kk[3]])
		var kb_all := 0.0
		for f: Array in files:
			kb_all += float(f[3])
		print("K0 %d OUT: %d files, %.0f KB in all (%.1f KB a square); files out %.0f ms in all (%.2f ms a file); %.0f ms by the clock; engine errors while out: %d%s" % [out_at_once, files.size(), kb_all, kb_all / maxi(1, squares.size()), out_ms, out_ms / maxi(1, files.size()), wall_ms, _logger.n - errs_before, (" (last: %s)" % _logger.last) if _logger.n > errs_before else ""])
	holder.free()
	print("K0: DONE")


## K1 and K2: the street piece kept and put back.
func _k1() -> void:
	var squares: Array = []
	if city.ways == null:
		_verdict("K1 same street", false, "the map has no ways (run with --map=base:region)")
		return
	var with_ways: Array = city.ways.in_cell.keys()
	with_ways.sort()
	for k: Vector2i in city.cells.keys():
		if city.ways.in_cell.has(k):
			squares.append(k)
	var step: int = maxi(1, with_ways.size() / 300)
	for i in range(0, with_ways.size(), step):
		if not squares.has(with_ways[i]):
			squares.append(with_ways[i])
	var kept := 0
	var refused: Dictionary = {}       # why -> count
	var differ: Array = []
	var compared := 0
	var faulted := false
	var empty := 0
	var round_ms: Array = [0, 0.0, 0.0]    # roundabout street read: [n, ms, most]
	for k: Vector2i in squares:
		if not _make_free(k):
			continue
		var built := _build(k)
		var root: Node3D = city.cell_at(k)["root"]
		var street: Array = []
		for b: Array in built:
			if b[0] == "street":
				street = b[2]
		if street.is_empty():
			empty += 1
			city._unload(k)
			continue
		var data = Baked.read_street(city, k, root, street)
		if data is String:
			refused[data] = int(refused.get(data, 0)) + 1
			city._unload(k)
			continue
		var path := Baked.path_of(city, k)
		var err := Baked.save(data, path)
		if err != OK:
			var why := "could not be written (error %d)" % err
			refused[why] = int(refused.get(why, 0)) + 1
			city._unload(k)
			continue
		if fault and not faulted:
			faulted = Baked.make_fault(path)
		var back = Baked.load_file(path)
		if back == null:
			refused["could not be read"] = int(refused.get("could not be read", 0)) + 1
			city._unload(k)
			continue
		kept += 1
		var live_sig := Baked.signature(street)
		var holder := Node3D.new()
		var a := Time.get_ticks_usec()
		var nodes: Array = Baked.put_street(city, k, back, holder)
		var put_ms := _ms(a)
		if _kind(k) == "roundabout":
			round_ms[0] += 1
			round_ms[1] += put_ms
			round_ms[2] = maxf(float(round_ms[2]), put_ms)
		var kept_sig := Baked.signature(nodes)
		compared += 1
		var d := Baked.differ(live_sig, kept_sig)
		if d != "":
			differ.append("%s: %s" % [k, d])
		holder.free()
		city._unload(k)
		if compared % 20 == 0:
			await get_tree().process_frame
	print("BAKE K1 squares: %d tried, %d compared, %d with no street piece; roundabouts' streets put back in %.2f ms on average (most %.2f, %d)" % [squares.size(), compared, empty, float(round_ms[1]) / maxi(1, round_ms[0]), round_ms[2], round_ms[0]])
	print("BAKE K1 batches: %d batches of %d copies compared place by place" % [Baked.batches_seen[0], Baked.batches_seen[1]])
	_verdict("K1 same street", compared >= 100 and differ.is_empty(),
		"%d squares' street pieces put back from their files the same as built live, %d differ%s" % [compared - differ.size(), differ.size(), (": " + "; ".join(differ.slice(0, 4))) if not differ.is_empty() else ""])
	var why: Array = []
	for r in refused:
		why.append("%s: %d" % [r, refused[r]])
	_verdict("K2 how much is kept", refused.is_empty() and kept >= 100,
		"street pieces kept %d, refused %d%s" % [kept, _sum(refused), (" (" + ", ".join(why) + ")") if not why.is_empty() else ""])


func _sum(d: Dictionary) -> int:
	var n := 0
	for v in d.values():
		n += int(v)
	return n
