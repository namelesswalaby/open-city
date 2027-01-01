extends Node
## The kept city, step 1 (Ada's design, the DEVLOG's Iteration 175): the measure K0, and
## the street's part of a square kept in a file (core/baked.gd) checked by K1 and K2.
##
##   godot --headless --path . -- --host --bake --map=base:region [--port=N]
##   switches: --bake-fault   one point of one kept street is moved in its file (K1 must FAIL)
##             --bake-only=k0 the measure alone; --bake-only=k1 the kept street alone
##             --bake-part=i/N  no checks: share i of N of the whole kept set baked into the
##                            game's own cache, and quit (the kept city, step 5; tools/bake.py runs
##                            the shares side by side, then --bake-part=1/1, the warm pass, which
##                            writes the index and says the cache's size). --bake-fault=part: each
##                            share leaves out its last square (tools/bake.py must FAIL).
##             --bake-only=title  omit --host, this check hosts after the title bake (core/bake_ahead.gd;
##                            T1 to T4, on a cache of its own); --bake-fault=title must FAIL T1.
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
## K1 ground (F5, the kept city step 4). Each of those squares, once kept, is taken down and
##    built again by the loader itself with the kept city on and its heights forgotten: its
##    heights must come from the file (not a job), and its heights, its ground's points, normals
##    and solid, and its ground's look must be the same, number for number, as built live.
##    Faults: --bake-fault=heights (one height moved 5 cm in one file), --bake-fault=ground (one
##    colour of one file's look changed); either must FAIL it.
## K1 same street things (the kept city step 4, the rows). The same squares' street things
##    piece (lamps, street furniture, wires, lights, the breakable ones' bodies) as the loader
##    puts it back from the file, against the same built live. Fault: --bake-fault=things (one
##    box solid of one file's street things grown 5 cm).
## K1 same trees (Iteration 201). The same squares' trees' pieces (each scatter's "Trees" body:
##    trunks' solids, a batch a kind) put back by the loader from the file, against the same built
##    live. Fault: --bake-fault=trees (one trunk's solid of one file grown 5 cm).
## K1 names (Iteration 201). Every material and batch model the pieces hold that the kept city
##    can name, named and got back, is the very same object (the buildings' one material and the
##    room lamps' fittings among them, ahead of the buildings being kept). Fault:
##    --bake-fault=names (the buildings' material got back as a copy).
## K1 same scene pieces (Iteration 205). A block scene's pieces in a square's buildings piece (the
##    police station's models, the monument's parts) read off, written to a file, read back and put
##    back, against the live ones: their meshes and solids named "res:<file>::<part>", each surface's
##    shared Look material "look" (K1 names holds both). Fault: --bake-fault=pieces ("look" got back
##    as a copy: fails this and K1 names). It also prints every node a refused buildings piece holds
##    that could not be read, and why.
## K1 same buildings (Iteration 213). The same squares' buildings pieces (every share of them: the
##    stand-ins, the block's one solid, the one "Buildings" mesh, the room lamps, a scene's pieces
##    stood), kept by the loader, the square taken down and the piece put back from the file by the
##    loader, against the same built live; at least 30 squares. A refused buildings piece counts
##    against K2. Fault: --bake-fault=buildings (one box solid of one file's buildings grown 5 cm).
## Ends BAKE: PASS (n verdicts) or BAKE: FAIL (n of m): <which>.

const Baked := preload("res://core/baked.gd")

var main: Node
var city: Node
var said := 0
var failed: Array = []
var only := ""
var fault := false
var part_fault := ""               # --bake-fault=heights / ground: one kept square's heights or ground's look changed in its file (K1 heights / ground must FAIL)
var part := ""                     # --bake-part=i/N: bake share i of N of the whole kept set and quit (tools/bake.py); --bake-part=1/1 also writes the index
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
		elif a == "--bake-fault=k3":
			Baked.fault_k3 = true
		elif a == "--bake-fault=map":
			Baked.fault_map = true
		elif a == "--bake-fault=dig":
			Baked.fault_dig = true
		elif a == "--bake-fault=names":
			Baked.fault_names = true
		elif a == "--bake-fault=pieces":
			Baked.fault_pieces = true
		elif a == "--bake-fault=heights" or a == "--bake-fault=ground" or a == "--bake-fault=things" or a == "--bake-fault=trees" or a == "--bake-fault=buildings":
			part_fault = a.get_slice("=", 1)
		elif a.begins_with("--bake-part="):
			part = a.get_slice("=", 1)
	# T1 and T2 need the real title. In play the index is deliberately deferred until exit.
	if only != "title":
		while not main.in_game or main.local_player() == null:
			await get_tree().physics_frame
	city = main.city
	# _unload(..., false) also prevents immediate reuse from the free queue while the loader is paused.
	city.stream["keep_mb"] = 0.0         # (item 381: these checks take squares down to build them again from their files; kept in memory, they would come back without either)
	if part != "":
		await _bake_part()
		get_tree().quit()
		return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	if only == "title":
		if main.in_game:
			push_error("Run --bake-only=title without --host. It starts its own host after T2.")
			get_tree().quit(1)
			return
		if city.bake_ahead != null:
			city.bake_ahead.set_process(false)  # _title advances the same work in measured steps
		await get_tree().process_frame
	else:
		for i in 30:
			await get_tree().physics_frame
	_logger = Counter.new()
	OS.add_logger(_logger)
	city.bake = false                     # (every square this tool builds is built live: K1 compares a file with the live build, never a file with a file; the batches still keep their places)
	city.set_physics_process(false)       # the loader held: nothing builds or takes down a square but this tool
	if only == "" or only == "k0":
		await _k0()
	if only == "" or only == "k1":
		await _k1()
	if only == "" or only == "k3":
		_k3()
	if only == "" or only == "k5":
		_k5()
	if only == "title":
		city.set_physics_process(true)
		await _title()
	if only == "k7":
		_k7()
	if only == "k9":
		await _k9()
	city.set_physics_process(true)
	OS.remove_logger(_logger)
	if only == "k0":
		print("BAKE: K0 only, nothing judged")
	else:
		print("BAKE: %s" % ("FAIL (0 of 0): nothing was judged" if said == 0 else "PASS (%d verdicts)" % said if failed.is_empty() else "FAIL (%d of %d): %s" % [failed.size(), said, "; ".join(failed)]))
	get_tree().quit(0 if only == "k0" or (said > 0 and failed.is_empty()) else 1)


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
		city._unload(k, false)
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
	Baked.disk_finish()                   # (its file is finished off on another thread: here and whole before it is looked at)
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
		city._unload(k, false)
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
	var part_faulted := false
	var live_ms: Array = [0.0, 0.0, 0.0, 0.0]    # built live: the ground piece, the two heights pieces, the solid, the street things (ms in all)
	var builds := 0
	var grounds: Array = [0]
	var things_n := 0
	var things_differ: Array = []
	var things_ms: Array = [0.0, 0.0]      # the street things put back by the loader from a file: ms in all, most
	var trees_n := 0
	var names: Dictionary = {}             # name -> [times named, times got back as another object]
	var buildings_why: Dictionary = {}     # why a square's buildings piece would be refused -> squares (not a verdict yet)
	var every_why: Dictionary = {}         # in the refused buildings pieces: every node's reason ("<class> <name>: why") -> times
	var scene_n := 0                       # squares with a block scene's pieces (their round trip through a file: _scene_round)
	var scene_differ: Array = []
	var scene_ms: Array = [0.0, 0.0]       # the pieces put back from the file: ms in all, most
	var bld_n := 0                         # squares whose buildings piece was kept and put back by the loader (K1 same buildings)
	var bld_differ: Array = []
	var bld_ms: Array = [0.0, 0.0, 0.0, 0.0]   # put back from the file: ms in all, most; built live: ms in all (every share), the most in one share
	var trees_differ: Array = []
	var trees_ms: Array = [0.0, 0.0, 0.0]  # the trees put back by the loader from a file: ms in all, most; built live, ms in all
	var ground_differ: Array = []
	var ground_unread: Array = []
	var ground_ms: Array = [0.0, 0.0, 0.0]  # the ground piece built from a file: ms in all, most; the heights pieces in all
	for k: Vector2i in squares:
		if not _make_free(k):
			continue
		var built := _build(k)
		builds += 1
		var root: Node3D = city.cell_at(k)["root"]
		var street: Array = []
		var things: Array = []
		var trees: Array = []
		var buildings: Array = []
		for b: Array in built:
			_names_back(b[2], names)
			if b[0] == "buildings":       # (every share's: since Iteration 207 a square's buildings are made over several frames)
				buildings.append_array(b[2])
				bld_ms[2] += float(b[1])
				bld_ms[3] = maxf(float(bld_ms[3]), float(b[1]))
			if b[0] == "trees":
				trees.append_array(b[2])
				trees_ms[2] += float(b[1]) if not b[2].is_empty() else 0.0
			if b[0] == "street things":
				things.append_array(b[2])
				live_ms[3] += float(b[1]) if not b[2].is_empty() else 0.0
			if b[0] == "ground":
				live_ms[0] += float(b[1])
			elif b[0].begins_with("heights"):
				live_ms[1] += float(b[1])
			elif b[0] == "solid":
				live_ms[2] += float(b[1])
			if b[0] == "street":
				street.append_array(b[2])      # (every step's: a street built over several frames adds nodes on more than its last; until Iteration 198 only the last was kept here)
		# Why each square's buildings piece is kept or refused, counted (and every node of a refused one).
		var why_b = Baked._read_nodes(city, k, root, buildings) if not buildings.is_empty() else "none"
		var wb: String = why_b if why_b is String else "kept"
		buildings_why[wb] = int(buildings_why.get(wb, 0)) + 1
		if why_b is String and not buildings.is_empty():
			_every_why(buildings, every_why)
		var sp := _scene_round(k, root, buildings)
		if sp[0] != "none":
			scene_n += 1
			scene_ms[0] += float(sp[1])
			scene_ms[1] = maxf(float(scene_ms[1]), float(sp[1]))
			if sp[0] != "":
				scene_differ.append("%s: %s" % [k, sp[0]])
		var data = city._read_square(k, root, street, things, trees)
		if data is String:
			refused[data] = int(refused.get(data, 0)) + 1
			city._unload(k, false)
			continue
		if not buildings.is_empty():      # (as the loader: a refused buildings piece leaves the rest kept, and is counted against K2)
			var why_k := Baked.read_buildings(city, k, root, buildings, data)
			if why_k != "":
				refused["buildings: " + why_k] = int(refused.get("buildings: " + why_k, 0)) + 1
		data.stamp = Baked.expected(city, k)
		var path := Baked.path_of(city, k)
		var err := Baked.save(data, path)
		if err != OK:
			var why := "could not be written (error %d)" % err
			refused[why] = int(refused.get(why, 0)) + 1
			city._unload(k, false)
			continue
		if fault and not faulted and not street.is_empty():
			faulted = Baked.make_fault(path)
		if part_fault != "" and not part_faulted:
			part_faulted = Baked.make_part_fault(path, part_fault)
		var back = Baked.load_file(path)
		if back == null:
			refused["could not be read"] = int(refused.get("could not be read", 0)) + 1
			city._unload(k, false)
			continue
		kept += 1
		var live_sig := Baked.signature(street) if not street.is_empty() else []
		var g := _ground_again(k, root, things, trees, buildings if data.buildings_kept else [])
		grounds[0] += 1
		if g[0] != "":
			ground_differ.append("%s: %s" % [k, g[0]])
		if not g[1]:
			ground_unread.append(k)
		ground_ms[0] += float(g[2])
		ground_ms[1] = maxf(float(ground_ms[1]), float(g[2]))
		ground_ms[2] += float(g[3])
		things_ms[0] += float(g[5])
		things_ms[1] = maxf(float(things_ms[1]), float(g[5]))
		if not things.is_empty():
			things_n += 1
		if g[6] != "":
			things_differ.append("%s: %s" % [k, g[6]])
		if not trees.is_empty():
			trees_n += 1
			trees_ms[0] += float(g[7])
			trees_ms[1] = maxf(float(trees_ms[1]), float(g[7]))
		if g[8] != "":
			trees_differ.append("%s: %s" % [k, g[8]])
		if data.buildings_kept:
			bld_n += 1
			bld_ms[0] += float(g[9])
			bld_ms[1] = maxf(float(bld_ms[1]), float(g[9]))
			if g[10] != "":
				bld_differ.append("%s: %s" % [k, g[10]])
		root = city.cell_at(k)["root"]
		if street.is_empty():
			empty += 1
			city._unload(k, false)
			continue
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
		city._unload(k, false)
		if compared % 20 == 0:
			await get_tree().process_frame
	print("BAKE K1 squares: %d tried, %d compared, %d with no street piece; roundabouts' streets put back in %.2f ms on average (most %.2f, %d)" % [squares.size(), compared, empty, float(round_ms[1]) / maxi(1, round_ms[0]), round_ms[2], round_ms[0]])
	print("BAKE K1 batches: %d batches of %d copies compared place by place" % [Baked.batches_seen[0], Baked.batches_seen[1]])
	print("BAKE K1 ground: %d squares built again from their files; the main thread's ground piece %.2f ms on average (most %.2f), the two heights pieces %.2f ms; built live (%d): the ground piece %.2f ms, the heights pieces %.2f ms, the solid %.2f ms" % [grounds[0], ground_ms[0] / maxi(1, grounds[0]), ground_ms[1], ground_ms[2] / maxi(1, grounds[0]), builds, live_ms[0] / maxi(1, builds), live_ms[1] / maxi(1, builds), live_ms[2] / maxi(1, builds)])
	_verdict("K1 same ground", grounds[0] >= 100 and ground_differ.is_empty() and ground_unread.is_empty(),
		"%d squares' heights, ground points, normals, solid and look put back from their files the same as built live, %d differ%s; %d did not take their heights from the file%s" % [grounds[0] - ground_differ.size(), ground_differ.size(), (": " + "; ".join(ground_differ.slice(0, 4))) if not ground_differ.is_empty() else "", ground_unread.size(), (" " + str(ground_unread.slice(0, 4))) if not ground_unread.is_empty() else ""])
	print("BAKE K1 street things: %d squares with street things; the main thread's piece from the file %.2f ms on average for those (most %.2f), built live %.2f ms" % [things_n, things_ms[0] / maxi(1, things_n), things_ms[1], live_ms[3] / maxi(1, things_n)])
	_verdict("K1 same street things", things_n >= 50 and things_differ.is_empty(),
		"%d squares' lamps, street furniture, wires, lights and breakable pieces put back from their files the same as built live, %d differ%s" % [things_n - things_differ.size(), things_differ.size(), (": " + "; ".join(things_differ.slice(0, 4))) if not things_differ.is_empty() else ""])
	var named := 0
	var wrong: Array = []
	for n in names:
		named += int(names[n][0])
		if int(names[n][1]) > 0:
			wrong.append("%s (%d of %d)" % [n, names[n][1], names[n][0]])
	print("BAKE K1 names: %s" % str(names.keys()))
	_verdict("K1 names", names.has("buildings") and names.has("ways") and wrong.is_empty(),
		"%d materials and models named across %d names, every one got back as the same object%s" % [named, names.size(), (": not so for " + ", ".join(wrong.slice(0, 4))) if not wrong.is_empty() else ""])
	print("BAKE K1 buildings (kept, or what refused them): %s" % str(buildings_why))
	print("BAKE K1 buildings: %d squares' buildings kept; the main thread's piece from the file %.2f ms on average (most %.2f); built live %.2f ms in all shares on average, the most in one share %.2f" % [bld_n, bld_ms[0] / maxi(1, bld_n), bld_ms[1], bld_ms[2] / maxi(1, bld_n), bld_ms[3]])
	_verdict("K1 same buildings", bld_n >= 30 and bld_differ.is_empty(),
		"%d squares' buildings (stand-ins, solids, the one mesh, room lamps, scene pieces) put back by the loader from their files the same as built live, %d differ%s" % [bld_n - bld_differ.size(), bld_differ.size(), (": " + "; ".join(bld_differ.slice(0, 4))) if not bld_differ.is_empty() else ""])
	print("BAKE K1 buildings, every node refused: %s" % str(every_why))
	_verdict("K1 same scene pieces", scene_n >= 1 and scene_differ.is_empty(),
		"%d squares' block scene pieces read, written, read back and put back the same as built live, %d differ%s; put back in %.2f ms on average (most %.2f)" % [scene_n - scene_differ.size(), scene_differ.size(), (": " + "; ".join(scene_differ.slice(0, 4))) if not scene_differ.is_empty() else "", float(scene_ms[0]) / maxi(1, scene_n), scene_ms[1]])
	print("BAKE K1 trees: %d squares with trees; the main thread's piece from the file %.2f ms on average for those (most %.2f), built live %.2f ms" % [trees_n, trees_ms[0] / maxi(1, trees_n), trees_ms[1], trees_ms[2] / maxi(1, trees_n)])
	_verdict("K1 same trees", trees_n >= 10 and trees_differ.is_empty(),
		"%d squares' trees (trunks' solids and batches) put back from their files the same as built live, %d differ%s" % [trees_n - trees_differ.size(), trees_differ.size(), (": " + "; ".join(trees_differ.slice(0, 4))) if not trees_differ.is_empty() else ""])
	_verdict("K1 same street", compared >= 100 and differ.is_empty(),
		"%d squares' street pieces put back from their files the same as built live, %d differ%s" % [compared - differ.size(), differ.size(), (": " + "; ".join(differ.slice(0, 4))) if not differ.is_empty() else ""])
	var why: Array = []
	for r in refused:
		why.append("%s: %d" % [r, refused[r]])
	_verdict("K2 how much is kept", refused.is_empty() and kept >= 100,
		"squares kept %d (street, heights, the ground's look, street things, buildings and trees), refused %d%s" % [kept, _sum(refused), (" (" + ", ".join(why) + ")") if not why.is_empty() else ""])


## A block scene's pieces in square k's buildings piece (`added`; the nodes in "scene_pieces")
## read off, written to a file of their own, read back and put back beside the live ones:
## [where the two differ, "" if nowhere, or "none" if the square has none; ms putting back].
## (The buildings piece is not kept by the loader yet: this holds the reader to its pieces now.)
func _scene_round(k: Vector2i, root: Node3D, added: Array) -> Array:
	var tops: Array = []
	for n: Node in added:
		if n.is_in_group("scene_pieces"):
			tops.append(n)
	if tops.is_empty():
		return ["none", 0.0]
	var got = Baked._read_nodes(city, k, root, tops)
	if got is String:
		return ["refused: " + got, 0.0]
	var data = Baked.new()
	data.form = Baked.FORM
	data.square = k
	data.trees = got[0]                    # (a file's trees list carries any piece's records)
	var path := Baked.dir_of(city).path_join("scene_%d_%d.res" % [k.x, k.y])
	if Baked.save(data, path) != OK:
		return ["could not be written", 0.0]
	var back = Baked.load_file(path)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	if back == null:
		return ["could not be read", 0.0]
	var holder := Node3D.new()
	var a := Time.get_ticks_usec()
	var put: Array = Baked._put_nodes(city, back.trees, {}, holder)
	var ms := _ms(a)
	var d := Baked.differ(Baked.signature(tops), Baked.signature(put))
	holder.free()
	return [d, ms]


## Every node of a refused piece that the kept city could not record, and why (the first refusal
## hides the rest: this lists them all), counted by "<class> <name>: why" (a name's digits dropped).
func _every_why(top: Array, out: Dictionary) -> void:
	for t in top:
		for n in [t] + (t as Node).find_children("*", "", true, false):
			var rec = Baked._record(city, n)
			if rec is String:
				var key := "%s %s: %s" % [n.get_class(), str(n.name).rstrip("0123456789"), rec]
				out[key] = int(out.get(key, 0)) + 1


## Every material and batch model in a piece's nodes that the kept city can name: the name
## given back (Baked._mat_of / _mesh_of) must be the very object it was read off (F1: a file
## holds names, and a name that came back as a copy would be a material of its own a square).
func _names_back(top: Array, names: Dictionary) -> void:
	for t in top:
		for n in [t] + (t as Node).find_children("*", "", true, false):
			var got = null
			var name := ""
			if n is MeshInstance3D and Baked._res_name(n.mesh) != "":
				# A block scene's piece: its mesh by its file's name, and each surface's Look material.
				for s in n.mesh.get_surface_count():
					var o: Material = n.get_surface_override_material(s)
					if o != null:
						_named(names, "look", Baked._look_of(n.mesh.surface_get_material(s), true) == o)
				name = Baked._res_name(n.mesh)
				got = Baked._res_of(name) == n.mesh
			elif n is CollisionShape3D and Baked._res_name(n.shape) != "":
				name = Baked._res_name(n.shape)
				got = Baked._res_of(name) == n.shape
			elif n is MeshInstance3D and n.material_override != null:
				name = Baked._mat_name(city, n.material_override)
				if name != "":
					got = Baked._mat_of(city, name) == n.material_override
			elif n is MultiMeshInstance3D and n.multimesh.mesh != null:
				name = Baked._mesh_name(city, n.multimesh.mesh)
				if name != "":
					got = Baked._mesh_of(city, name) == n.multimesh.mesh
			if got == null:
				continue
			_named(names, name.get_slice(":", 0), got)


func _named(names: Dictionary, kind: String, same: bool) -> void:
	var e: Array = names.get(kind, [0, 0])
	e[0] += 1
	e[1] += 0 if same else 1
	names[kind] = e


## Square k (just built live, under `root`) taken down and built again by the loader with the
## kept city on and its heights forgotten. Returns [where it differs or "", heights taken from
## the file, the ground piece's ms, the heights pieces' ms, the street's top nodes as put back,
## the street things piece's ms, where the street things differ or "", the trees piece's ms,
## where the trees differ or ""].
func _ground_again(k: Vector2i, root: Node3D, things: Array, trees: Array, buildings: Array = []) -> Array:
	var live := _ground_sig(k, root)
	var live_bld := Baked.signature(buildings)
	var live_things := Baked.signature(things)
	var live_trees := Baked.signature(trees)
	var had := root.get_child_count()
	var had_names := _names(root)
	city._unload(k, false)
	var cell: Dictionary = city.cell_at(k)
	cell.erase("heights")
	cell.erase("heights_half")
	var before := int(city.bake_stats.get("heights", 0))
	var bld_before := int(city.bake_stats.get("buildings_read", 0))
	city.bake = true
	var built := _build(k)
	city.bake = false
	var took := int(city.bake_stats.get("heights", 0)) - before == 1
	var ground_ms := 0.0
	var heights_ms := 0.0
	var street: Array = []
	var back_things: Array = []
	var things_ms := 0.0
	var back_trees: Array = []
	var trees_ms := 0.0
	var back_bld: Array = []
	var bld_ms := 0.0
	for b: Array in built:
		if b[0] == "ground":
			ground_ms += float(b[1])
		elif b[0].begins_with("heights"):
			heights_ms += float(b[1])
		elif b[0] == "street":
			street.append_array(b[2])
		elif b[0] == "street things":
			things_ms += float(b[1])
			back_things.append_array(b[2])
		elif b[0] == "trees":
			trees_ms += float(b[1])
			back_trees.append_array(b[2])
		elif b[0] == "buildings":
			bld_ms += float(b[1])
			back_bld.append_array(b[2])
	var back := _ground_sig(k, city.cell_at(k)["root"])
	var td := Baked.differ(live_things, Baked.signature(back_things))
	var trd := Baked.differ(live_trees, Baked.signature(back_trees))
	var d := ""
	var names := ["heights", "the ground's points and normals", "the ground's solid", "the ground's look"]
	for i in live.size():
		if live[i] != back[i]:
			d = names[i]
			break
	if d == "" and city.cell_at(k)["root"].get_child_count() != had:
		var now := _names(city.cell_at(k)["root"])
		var gone: Array = []
		for n in had_names:
			if not now.has(n):
				gone.append(n)
			else:
				now.erase(n)
		d = "%d nodes built live, %d put back (only live: %s; only put back: %s)" % [had, city.cell_at(k)["root"].get_child_count(), str(gone.slice(0, 3)), str(now.slice(0, 3))]
	var bd := Baked.differ(live_bld, Baked.signature(back_bld)) if not buildings.is_empty() else ""
	if bd == "" and not buildings.is_empty() and int(city.bake_stats.get("buildings_read", 0)) - bld_before != 1:
		bd = "built live again, not put back from the file"
	return [d, took, ground_ms, heights_ms, street, things_ms, td, trees_ms, trd, bld_ms, bd]


func _names(root: Node) -> Array:
	var out: Array = []
	for ch in root.get_children():
		out.append("%s:%s" % [ch.get_class(), str(ch.name).left(24)])
	return out


## The ground's K1 measure: its heights, its mesh's arrays, its solid's faces, its look.
func _ground_sig(k: Vector2i, root: Node3D) -> Array:
	var g: Node = root.get_node("Ground")
	var mi: MeshInstance3D = g.get_child(0)
	var faces := PackedVector3Array()
	for ch in g.get_children():
		if ch is CollisionShape3D:
			faces = (ch.shape as ConcavePolygonShape3D).get_faces()
	return [hash(var_to_bytes(city.cell_at(k)["heights"])), hash(var_to_bytes(mi.mesh.surface_get_arrays(0))), hash(var_to_bytes(faces)), var_to_str(Baked.read_ground(city, root))]


## Square k's street built straight from the ways (no square built), and its K1 measure.
func _street_sig(k: Vector2i) -> Array:
	var holder := Node3D.new()
	holder.position = city.origin(k)
	holder.visible = false
	main.world.add_child(holder)
	city.ways.build(k, holder)
	var sig := Baked.signature(holder.get_children())
	holder.free()
	return sig


## Every square of `squares`: [stamp, street measure].
func _stamps_and_streets(squares: Array) -> Dictionary:
	var out := {}
	for k: Vector2i in squares:
		out[k] = [Baked.stamp_of(city, k), _street_sig(k)]
	return out


## Square k's land with no way on it, every 5 m to 15 m past its edge (its ground's grid goes 6 m past).
func _land_sig(k: Vector2i) -> int:
	var out := PackedFloat64Array()
	var o := Vector2(k) * float(city.cell_size)
	for j in range(-13, 14):
		for i in range(-13, 14):
			out.append(city.base_height(o.x + i * 5.0, o.y + j * 5.0))
	return hash(out)


## One change judged: every square whose street changed has a new stamp (no stale square);
## `want` (if given) is the set the stamps must move in, exactly. Returns [stale, moved, changed].
func _judge(before: Dictionary, after: Dictionary) -> Array:
	var stale: Array = []
	var moved: Array = []
	var changed: Array = []
	for k: Vector2i in before:
		var s_moved: bool = before[k][0] != after[k][0]
		var s_changed: bool = Baked.differ(before[k][1], after[k][1]) != ""
		if s_moved:
			moved.append(k)
		if s_changed:
			changed.append(k)
			if not s_moved:
				stale.append(k)
	return [stale, moved, changed]


## K3, never stale (section 4 and 9): a way's line, a block (and so its neighbours), a model and
## a way's look changed in turn, in memory; every square of a patch round the change and some
## far ones: each whose street the change altered must have a new stamp (stale: 0), and the
## squares whose stamp moved are said. With --bake-fault=k3 the stamp leaves the neighbours out
## and K3 must FAIL.
func _k3() -> void:
	var w = city.ways
	if w == null:
		_verdict("K3 never stale", false, "the map has no ways")
		return
	Baked.forget()
	w.junction_records()
	# A place inside a way (two stretches of one way meet there, no junction), on the land, with a listed square near.
	var uses := {}
	for id in w.seg_keys.size():
		for key: Vector2i in w.seg_keys[id]:
			if not uses.has(key):
				uses[key] = []
			uses[key].append(id)
	var pick = null
	var keys: Array = uses.keys()
	keys.sort()
	for key: Vector2i in keys:
		var ids: Array = uses[key]
		if not w.place.has(key) or ids.size() != 2 or w.junctions.records.has(key) or w.seg_way[ids[0]] != w.seg_way[ids[1]]:   # (a made place: one on a square's corner is not in w.place, and moving it below hit a script error)
			continue
		if w.seg[ids[0]][7] > 0.5 or w.seg[ids[1]][7] > 0.5:
			continue
		var at: Vector2 = w.flat(key)
		var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.y / city.cell_size))
		if city.cells.has(k) and w.in_cell.has(k):
			pick = key
			break
	if pick == null:
		_verdict("K3 never stale", false, "no place inside a way in a listed square")
		return
	var at0: Vector2 = w.flat(pick)
	var centre := Vector2i(roundi(at0.x / city.cell_size), roundi(at0.y / city.cell_size))
	var squares: Array = []
	for j in range(-3, 4):
		for i in range(-3, 4):
			if city.cell_at(centre + Vector2i(i, j)) != null:
				squares.append(centre + Vector2i(i, j))
	var far: Array = w.in_cell.keys()
	far.sort()
	for i in range(0, far.size(), maxi(1, far.size() / 12)):
		if (far[i] - centre).length() > 8 and not squares.has(far[i]):
			squares.append(far[i])
	print("BAKE K3: %d squares, round %s (a place inside %s) and %d far ones" % [squares.size(), centre, str(w.list[w.seg_way[uses[pick][0]]]["name"]), squares.size() - 49])
	var lines: Array = []
	var stale_all := 0
	# 1. A way's line: the place moved 4 m across.
	var before := _stamps_and_streets(squares)
	var ids: Array = uses[pick]
	var old_place = w.place[pick]
	var old_segs: Array = []
	for id: int in ids:
		old_segs.append(w.seg[id])
		var s: PackedFloat32Array = w.seg[id]
		var end := 0 if w.seg_keys[id][0] == pick else 2
		s[end] += 4.0
		s[end + 1] += 3.0
		w.seg[id] = s
	w.place[pick] = old_place + Vector3(4.0, 0.0, 3.0)
	w._grid.clear()
	w._approaches.clear()
	w._spans.clear()
	Baked.drop_cache()
	var after := _stamps_and_streets(squares)
	var r := _judge(before, after)
	lines.append("a way's line: %d streets changed, %d stamps moved, %d stale%s" % [r[2].size(), r[1].size(), r[0].size(), (" " + str(r[0].slice(0, 4))) if not r[0].is_empty() else ""])
	stale_all += r[0].size()
	var line_ok: bool = r[0].is_empty() and r[2].size() > 0
	for n in ids.size():
		w.seg[ids[n]] = old_segs[n]
	w.place[pick] = old_place
	w._grid.clear()
	w._approaches.clear()
	w._spans.clear()
	Baked.drop_cache()
	# 2. A block: one listed square's block given a new value; its stamp and its eight neighbours' move, no other.
	before = _stamps_and_streets(squares)
	var bk := centre
	var cell: Dictionary = city.cell_at(bk)
	var old_block: Dictionary = cell["block"]
	var nb: Dictionary = old_block.duplicate()
	nb["k3_mark"] = 1
	cell["block"] = nb
	Baked.drop_cache()
	after = _stamps_and_streets(squares)
	cell["block"] = old_block
	Baked.drop_cache()
	r = _judge(before, after)
	var want_block: Array = []
	for k: Vector2i in squares:
		if absi(k.x - bk.x) <= 1 and absi(k.y - bk.y) <= 1:
			want_block.append(k)
	var block_exact: bool = r[1].size() == want_block.size()
	for k in r[1]:
		if not want_block.has(k):
			block_exact = false
	lines.append("a block and its neighbours: %d stamps moved of the %d it stands by (%s), %d streets changed, %d stale" % [r[1].size(), want_block.size(), "exactly those" if block_exact else "NOT those", r[2].size(), r[0].size()])
	stale_all += r[0].size()
	# 2c. A block placed in the map file (item 811): the map's "cells" gains a row for that square and
	# its "legend" a letter, as a map edit that puts one new block there does; the square is given the
	# new block. Its stamp and its eight neighbours' move, no other: before item 811 the map's
	# "cells" and "legend" were in the world part, and every square of the city went stale.
	var had_cells: bool = city.map.has("cells")
	var old_cells = city.map.get("cells")
	var had_legend: bool = city.map.has("legend")
	var old_legend = city.map.get("legend")
	before = _stamps_and_streets(squares)
	var placed: Array = (old_cells as Array).duplicate() if old_cells is Array else []
	placed.append({"at": [bk.x, bk.y], "block": "base:k3_placed"})
	city.map["cells"] = placed
	var legend: Dictionary = (old_legend as Dictionary).duplicate() if old_legend is Dictionary else {}
	legend["Z9"] = "base:k3_placed"
	city.map["legend"] = legend
	var old_id = cell["block_id"]
	var pb: Dictionary = old_block.duplicate()
	pb["k3_placed"] = 1
	cell["block"] = pb
	cell["block_id"] = "base:k3_placed"
	Baked.forget()
	after = _stamps_and_streets(squares)
	cell["block"] = old_block
	cell["block_id"] = old_id
	if had_cells:
		city.map["cells"] = old_cells
	else:
		city.map.erase("cells")
	if had_legend:
		city.map["legend"] = old_legend
	else:
		city.map.erase("legend")
	Baked.forget()
	r = _judge(before, after)
	var placed_exact: bool = r[1].size() == want_block.size()
	for k in r[1]:
		if not want_block.has(k):
			placed_exact = false
	lines.append("a block placed in the map file: %d stamps moved of the %d it stands by (%s), %d stale" % [r[1].size(), want_block.size(), "exactly those" if placed_exact else "NOT those", r[0].size()])
	stale_all += r[0].size()
	block_exact = block_exact and placed_exact
	# 2d. A dig, and a district (card H03): the map's "earthworks" gains a cut inside one square, as a new
	# stretch of water does; then one square goes to another district. Each must move the stamps of the
	# squares within two of it, whose ground or street can read it, and of no other: before, both were in
	# the world part, and every square of the map went stale.
	var dig_ok := true
	for what: String in ["a dig", "a line drawn further at its far end", "a district"]:
		var old_works = city.map.get("earthworks", [])
		var old_part = city.map.get("districts", {})
		var had_of: Dictionary = city.districts._of.duplicate()
		var mid := Vector2(bk) * float(city.cell_size)
		var line: Array = [[mid.x - 30, mid.y - 30], [mid.x + 30, mid.y - 30], [mid.x + 30, mid.y + 30], [mid.x - 30, mid.y + 30]]
		var dug := {"name": "k3_dig", "levels": [{"y": city.base_height(mid.x, mid.y) + 6.0, "how": "set", "line": line}]}
		var near_by: Array = [bk]
		if what == "a line drawn further at its far end":     # a long canal, 60 m wide, from ten squares west: it is already dug, and its west end goes on by one square
			var west := mid.x - 1000.0
			var there: Array = []               # (its places 100 m apart, as a dug river's are: an edge whose end moves is another edge all along it)
			var back: Array = []
			for n in 11:
				there.append([west + n * 100.0, mid.y - 30])
				back.append([west + (10 - n) * 100.0, mid.y + 30])
			dug["levels"][0]["line"] = there + back
			city.map["earthworks"] = (old_works as Array) + [dug]
			city.earth.setup(city.map["earthworks"], city.cell_size)
			Baked.forget()
			near_by = [bk + Vector2i(-10, 0), bk + Vector2i(-11, 0)]
		before = _stamps_and_streets(squares)
		var land_before := {}
		for k: Vector2i in squares:
			land_before[k] = _land_sig(k)
		if what == "a district":
			var other := ""
			for id: String in city.districts.defs:
				if id != city.districts.of_square(bk):
					other = id
					break
			city.districts._of[bk] = other
			var np: Dictionary = (old_part as Dictionary).duplicate()
			np["k3_mark"] = other
			city.map["districts"] = np
		else:
			if near_by.size() > 1:
				dug = dug.duplicate(true)
				for n in [0, 21]:
					dug["levels"][0]["line"][n][0] -= 100.0
			city.map["earthworks"] = (old_works as Array) + [dug]
			city.earth.setup(city.map["earthworks"], city.cell_size)
		Baked.forget()
		after = _stamps_and_streets(squares)
		var unseen: Array = []
		var ground := 0
		for k: Vector2i in squares:
			if _land_sig(k) != land_before[k]:
				ground += 1
				if before[k][0] == after[k][0]:
					unseen.append(k)
		city.map["earthworks"] = old_works
		city.map["districts"] = old_part
		city.earth.setup(old_works, city.cell_size)
		city.districts._of = had_of
		Baked.forget()
		r = _judge(before, after)
		var want: Array = []
		for k: Vector2i in squares:
			for q: Vector2i in near_by:
				if maxi(absi(k.x - q.x), absi(k.y - q.y)) <= 2 and not want.has(k):
					want.append(k)
		var exact: bool = r[1].size() == want.size()
		for k in r[1]:
			exact = exact and want.has(k)
		dig_ok = dig_ok and exact and (what != "a dig" or ground > 0)
		stale_all += r[0].size() + unseen.size()
		lines.append("%s: %d stamps moved of the %d within two squares of it (%s) and %d looked at, %d grounds and %d streets changed, %d stale" % [what, r[1].size(), want.size(), "exactly those" if exact else "NOT those", squares.size(), ground, r[2].size(), r[0].size() + unseen.size()])
	# 2b. A neighbour's land: for each square of the patch with a street, the square next to it that
	# one of its ways runs on into is raised 2 m, and only the first square is judged (its street
	# meets the neighbour's land where the way crosses between them, so its stamp must move).
	var land_tried := 0
	var land_changed := 0
	var land_stale: Array = []
	for k: Vector2i in squares.slice(0, 49):
		if land_tried >= 16 or w.strips(k).is_empty():
			continue
		var n = null
		for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			for id in w.in_cell.get(k, PackedInt32Array()):
				if (w.in_cell.get(k + d, PackedInt32Array()) as PackedInt32Array).has(id) and city.cell_at(k + d) != null:
					n = k + d
			if n != null:
				break
		if n == null:
			continue
		land_tried += 1
		var one := _stamps_and_streets([k])
		var c: Dictionary = city.cell_at(n)
		var pad := float(c["pad"])
		var lvl: bool = c["level"]
		c["pad"] = pad + 2.0
		c["level"] = true
		Baked.drop_cache()
		var two := _stamps_and_streets([k])
		c["pad"] = pad
		c["level"] = lvl
		Baked.drop_cache()
		var rr := _judge(one, two)
		land_changed += rr[2].size()
		land_stale.append_array(rr[0])
	lines.append("a neighbour's land: %d squares tried, %d streets changed, %d stale%s" % [land_tried, land_changed, land_stale.size(), (" " + str(land_stale.slice(0, 4))) if not land_stale.is_empty() else ""])
	stale_all += land_stale.size()
	var land_ok: bool = land_changed > 0
	# 3. A model: a lamp's file the way's look names, changed; the squares whose ways name it move.
	var kind := str(w.list[w.seg_way[ids[0]]]["kind"])
	var models := {}
	Baked._models_in(city, w.look_of(kind), str(city.map.get("mod_dir", Mods.dir_of("base"))), models)
	var model_ok := true
	if models.is_empty():
		lines.append("a model: the look of %s names none (not judged)" % kind)
	else:
		var mpath: String = models.keys()[0]
		before = _stamps_and_streets(squares)
		Baked._md5[mpath] = "changed"
		after = _stamps_and_streets(squares)
		Baked._md5.erase(mpath)
		r = _judge(before, after)
		var naming := 0
		for k: Vector2i in squares:
			var has := false
			for row in Baked.inputs_of(city, k)[4]:
				if row[0] == mpath:
					has = true
			if has:
				naming += 1
				if not r[1].has(k):
					model_ok = false
		model_ok = model_ok and r[1].size() == naming and naming > 0
		lines.append("a model (%s): %d stamps moved, %d squares name it%s" % [mpath.get_file(), r[1].size(), naming, "" if model_ok else " (NOT the same)"])
	# 4. A way's look: its paving's colour.
	var look: Dictionary = w.look_of(kind)
	var surf: Dictionary = look.get("surface", {}) if look.get("surface") is Dictionary else {}
	var had_surface: bool = look.has("surface")
	var old_col = surf.get("color")
	before = _stamps_and_streets(squares)
	surf["color"] = "#ff00ff"
	look["surface"] = surf
	Baked.drop_cache()
	after = _stamps_and_streets(squares)
	if old_col == null:
		surf.erase("color")
	else:
		surf["color"] = old_col
	if not had_surface:
		look.erase("surface")
	Baked.drop_cache()
	r = _judge(before, after)
	lines.append("%s's look: %d streets changed, %d stamps moved, %d stale" % [kind, r[2].size(), r[1].size(), r[0].size()])
	stale_all += r[0].size()
	var look_ok: bool = r[2].size() > 0
	Baked.forget()
	var st: Array = Baked.stamp_stats()
	print("BAKE K3 stamps: %d worked out, %.2f ms each, most %.2f" % [st[0], float(st[1]) / maxi(1, st[0]), st[2]])
	_verdict("K3 never stale", stale_all == 0 and line_ok and land_ok and block_exact and dig_ok and model_ok and look_ok, "; ".join(lines))


## K5, kept as built, and the index: a line of squares built with no cache (each street kept as
## built), taken down and built again: every street of the way back is read, none built, and
## the index read again is trusted, so no stamp is worked out. Then a file cut in half (a write
## stopped part way, had it not been written under another name) and a half-written .part file
## beside another: the cut one is built live and kept again, the other is read.
func _k5() -> void:
	var w = city.ways
	if w == null:
		_verdict("K5 kept as built", false, "the map has no ways")
		return
	var old_tag := Baked.tag
	Baked.tag = "k5_%d" % Time.get_ticks_usec()
	Baked.forget()
	city.bake = true
	var line: Array = []
	var pool: Array = w.in_cell.keys()
	pool.sort()
	for k: Vector2i in pool:
		if line.size() >= 16:
			break
		if _free_square(k) and not w.strips(k).is_empty():
			line.append(k)
	var s0: Dictionary = city.bake_stats.duplicate(true)
	for k: Vector2i in line:
		_build(k)
	var s1: Dictionary = city.bake_stats.duplicate(true)
	var kept_out := int(s1["kept"]) - int(s0["kept"])
	for k: Vector2i in line:
		city._unload(k, false)
	Baked.write_index(city)
	Baked.forget()
	var st0: int = Baked.stamp_stats()[0]
	for k: Vector2i in line:
		_build(k)
	var s2: Dictionary = city.bake_stats.duplicate(true)
	var read_back := int(s2["read"]) - int(s1["read"])
	var kept_back := int(s2["kept"]) - int(s1["kept"])
	var worked := int(Baked.stamp_stats()[0]) - st0
	var trusted := Baked.index_trusted()
	for k: Vector2i in line:
		city._unload(k, false)
	_verdict("K5 kept as built", kept_out >= 10 and read_back == kept_out and kept_back == 0 and int(s2["stale"]) == int(s0["stale"]),
		"%d squares with streets flown cold: %d kept as built; the way back: %d read from their files, %d built" % [line.size(), kept_out, read_back, kept_back])
	_verdict("K5 the index", trusted and worked == 0, "read again %s, %d stamps worked out on the way back" % ["trusted" if trusted else "NOT trusted", worked])
	# The index is not trusted when a switch that shapes a square differs (a check's made fault).
	Baked.forget()
	w.kerb_gap = not w.kerb_gap
	Baked.expected(city, line[0])
	var untrusted := not Baked.index_trusted()
	w.kerb_gap = not w.kerb_gap
	Baked.forget()
	_verdict("K5 the index refused", untrusted, "with one of the ways' switches turned, the index is %s" % ["not trusted" if untrusted else "STILL trusted"])
	# A cut file and a .part beside another.
	var cut_k: Vector2i = line[0]
	var part_k: Vector2i = line[1]
	var path := Baked.path_of(city, cut_k)
	var bytes := FileAccess.get_file_as_bytes(path)
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_buffer(bytes.slice(0, bytes.size() / 2))
	f.close()
	var part := Baked.path_of(city, part_k).get_basename() + ".part.res"
	f = FileAccess.open(part, FileAccess.WRITE)
	f.store_buffer(bytes.slice(0, bytes.size() / 3))
	f.close()
	var e0: int = _logger.n
	var s3: Dictionary = city.bake_stats.duplicate(true)
	_build(cut_k)
	_build(part_k)
	var s4: Dictionary = city.bake_stats.duplicate(true)
	city._unload(cut_k, false)
	city._unload(part_k, false)
	var cut_ok: bool = int(s4["kept"]) - int(s3["kept"]) == 1 and int(s4["read"]) - int(s3["read"]) == 1 and Baked.load_file(path) != null
	_verdict("K5 a file cut short", cut_ok, "the cut file built live and kept again, the one beside a half .part read from its file (%d kept, %d read; %d errors the engine logged reading the cut one)" % [int(s4["kept"]) - int(s3["kept"]), int(s4["read"]) - int(s3["read"]), _logger.n - e0])
	# Tidy: this check's own cache taken away.
	var dir := ProjectSettings.globalize_path(Baked.dir_of(city))
	for fname in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(fname))
	DirAccess.remove_absolute(dir)
	Baked.tag = old_tag
	Baked.forget()
	city.bake = false


## The kept city, step 5, second half (core/bake_ahead.gd), on a cache of its own, empty:
## T1 the title's work: every dear square the loader did not have is built and kept, fresh.
##    Fault: --bake-fault=title (the dear squares skipped) must FAIL it.
## T2 the index the title wrote is trusted when read again, and holds every square of the kept set.
## T3 the idle bake, the player standing: in 15 s it bakes squares, each one fresh, each outside the
##    player's disc, the first nearer than the last; and the loader is never kept waiting by it.
func _title() -> void:
	var ahead = city.bake_ahead
	if ahead == null:
		_verdict("T1 the title's bake", false, "no bake_ahead (is --bake=off on?)")
		return
	var old_tag := Baked.tag
	Baked.tag = "title_%d" % Time.get_ticks_usec()
	Baked.forget()
	city.bake = true
	ahead.stage = "world"
	ahead.at = 0
	ahead.done.clear()
	ahead.mine = Vector2i.MAX
	ahead.idle_list.clear()
	ahead._again.clear()
	for key in ["dear_baked", "dear_fresh", "dear_loader", "dear_refused", "stamped", "idle_baked", "idle_fresh", "idle_pieces"]:
		ahead.stats[key] = 0
	var a := Time.get_ticks_usec()
	var frames := 0
	while ahead.stage != "idle":
		ahead.title_step(25000)
		frames += 1
		while not city._to_free.is_empty():
			city._free_one()
		if frames % 20 == 0:
			await get_tree().process_frame
	var secs := _ms(a) / 1000.0
	var bad: Array = []
	var checked := 0
	for k: Vector2i in ahead.dear:
		var cell = city.cell_at(k)
		if cell["root"] != null or cell.has("building"):
			continue                          # (the loader's: it keeps it itself)
		checked += 1
		var data = Baked.load_file(Baked.path_of(city, k))
		if data == null or str(data.stamp) != Baked.expected(city, k):
			bad.append(k)
	_verdict("T1 the title's bake", checked > 0 and bad.is_empty() and int(ahead.stats["dear_refused"]) == 0,
		"%d dear squares (a junction drawn in each), %d built and kept, %d fresh, %d the loader's, %d refused; %d checked, %d with no fresh file%s, %d let go half built; %.1f s in %d steps of 25 ms, world part %.1f ms" % [ahead.dear.size(), ahead.stats["dear_baked"], ahead.stats["dear_fresh"], ahead.stats["dear_loader"], ahead.stats["dear_refused"], checked, bad.size(), (" (%s)" % str(bad.slice(0, 6))) if not bad.is_empty() else "", int(ahead.stats.get("idle_dropped", 0)), secs, frames, ahead.stats["world_ms"]])
	var kept: Dictionary = ahead.kept_set
	Baked.forget()
	Baked._open_index(city)
	var missing := 0
	for k: Vector2i in kept:
		if not Baked._index.stamps.has(k):
			missing += 1
	_verdict("T2 the title's index", Baked.index_trusted() and missing == 0 and int(ahead.stats["stamped"]) == kept.size(),
		"read again: %s; %d squares in the kept set, %d stamps worked out on the title, %d missing from the index" % ["trusted" if Baked.index_trusted() else "NOT trusted", kept.size(), ahead.stats["stamped"], missing])
	# T3: the player standing; the loader runs as in play.
	ahead.set_process(true)
	main._host()
	var me: Node3D = main.local_player()
	if me == null:
		_verdict("T3 the idle bake", false, "host did not start")
		return
	var cap := 8                              # (item 442: the disc reaches ring 6 here; the default, 10, is reached in about 15 s, so the check's own cap is nearer)
	var old_rings = city.stream.get("idle_rings", 0.0)
	city.stream["idle_rings"] = cap
	# A fixed number of physics ticks can expire while the spawn is still streaming.
	var start := Time.get_ticks_msec()
	while not city.idle() and Time.get_ticks_msec() - start < 90000:
		await get_tree().physics_frame
	print("BAKE spawn: idle=", city.idle(), " after ", Time.get_ticks_msec() - start,
		" ms, queued ", city._to_build.size(), " waking ", city._to_wake.size(), " freeing ", city._to_free.size())
	var settled: bool = city.idle()
	var reads0: int = Baked.reads
	var dropped := int(ahead.stats.get("idle_dropped", 0))
	var before: int = int(ahead.stats["idle_baked"])
	var waits := 0
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 15000:
		await get_tree().physics_frame
		if ahead.mine != Vector2i.MAX and not city._to_build.is_empty() and city.cell_at(city._to_build[0])["root"] == null and city._missing > 0:
			waits += 1                        # (somebody's missing ground waiting while the idle bake holds a square)
	var reads: int = Baked.reads - reads0     # (the cache is new: no square out here has a file but those the idle bake writes; item 442: each was read back whole as it was written)
	var got: Array = ahead.idle_list.slice(0)
	var inside: Array = []
	var stale: Array = []
	var centre: Vector2i = city.cell_of(me.global_position)
	for k: Vector2i in got:
		if ahead._wanted(k):
			inside.append(k)
		var data = Baked.load_file(Baked.path_of(city, k))
		if data == null or str(data.stamp) != Baked.expected(city, k):
			stale.append(k)
	var ring := func(k: Vector2i) -> int: return maxi(absi(k.x - centre.x), absi(k.y - centre.y))   # (the rings are squares round the player)
	var outward: bool = got.size() >= 2 and ring.call(got[0]) <= ring.call(got.back())
	var furthest := 0
	for k: Vector2i in got:
		furthest = maxi(furthest, ring.call(k))
	dropped = int(ahead.stats.get("idle_dropped", 0)) - dropped
	print("BAKE idle: dropped ", dropped, " while standing, ring ", ahead._ring, ", in progress ", ahead.mine)
	_verdict("T3 the idle bake", settled and dropped == 0 and int(ahead.stats["idle_baked"]) > before and inside.is_empty() and stale.is_empty() and outward and waits == 0,
		"in 15 s standing: %d squares baked (%d pieces, %d checked fresh; the slowest piece %.2f ms, %s), %d inside the disc, %d not fresh, the first on ring %d and the last on ring %d, %d frames the loader's missing ground waited" % [got.size(), ahead.stats["idle_pieces"], ahead.stats["idle_fresh"], ahead.stats["idle_most"], ahead.stats["idle_most_at"], inside.size(), stale.size(), ring.call(got[0]) if not got.is_empty() else -1, ring.call(got.back()) if not got.is_empty() else -1, waits])
	# T4 (item 442; walaby's play of 0.593: 541 far squares built standing still): standing, the idle
	# bake stays inside STREAM.idle_rings of the player, and reads no file back off the disk.
	_verdict("T4 the idle bake stays near", not got.is_empty() and furthest <= cap and reads == 0,
		"%d squares baked standing, the furthest on ring %d (at most %d); %d files read off the disk meanwhile (none wanted)" % [got.size(), furthest, cap, reads])
	city.stream["idle_rings"] = old_rings
	var dir := ProjectSettings.globalize_path(Baked.dir_of(city))
	for fname in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(fname))
	DirAccess.remove_absolute(dir)
	Baked.tag = old_tag
	Baked.forget()


## K7, breaking (Iteration 175, section 9). On a cache of its own: a square with a breakable street
## thing built live and kept; the thing broken (the host's list, and taken out); the square taken
## down and built again, now from its file: the thing must still be gone, on this machine as on any
## other (a guest builds from its own file with the same shared list). Then the same square built
## live with the kept city off: gone too. Fault: --bake-fault=k7 (the file's things put back
## without the list) must FAIL it.
## K9, block scenes with scripts of their own (2026-12-23). One square of every block whose pieces light their windows, glow,
## stand at a height of their own or are laid on the ground (Baked.SCRIPTS_DONE, SCRIPTS_AGAIN): built live, its file kept
## by the loader, taken down and built again. Two frames later its buildings piece must have come from the file and be the
## same as live, lit panes and all. A block with another script besides may be refused; it is named and counted.
## `--keptscripts-break=refused` (as before) must FAIL. The times are of the main thread: the piece, and the frame its glass is lit in.
func _k9() -> void:
	var old_tag := Baked.tag
	Baked.tag = "k9_%d" % Time.get_ticks_usec()
	Baked.forget()
	city.bake = true
	var seen := {}
	var keys: Array = city.cells.keys()
	keys.sort()
	for k: Vector2i in keys:
		var path := str(city.cell_at(k)["block"].get("scene", ""))
		if path == "" or seen.has(path):
			continue
		var text := FileAccess.get_file_as_string(path)
		for s: String in Baked.SCRIPTS_DONE + Baked.SCRIPTS_AGAIN:
			var at := text.find(s)
			if at >= 0:
				var id := text.substr(text.find(" id=\"", at) + 5).get_slice("\"", 0)
				if text.contains("script = ExtResource(\"%s\")" % id) and _make_free(k):
					seen[path] = k
	var good := 0
	var refused := {}
	var differ: Array = []
	var ms := [0.0, 0.0, 0.0, 0.0]      # live, its lighting, kept, its lighting
	var most := [0.0, 0.0, 0.0, 0.0]
	for path: String in seen:
		var k: Vector2i = seen[path]
		var name := path.get_file().get_basename()
		if not _make_free(k):
			refused["busy"] = refused.get("busy", []) + [name]
			continue
		var sigs: Array = []
		var held: Array = []                 # (the live pieces' meshes, so that a far version let go of and loaded again is the same one)
		var why := ""
		for turn in 2:
			var read0 := int(city.bake_stats.get("buildings_read", 0))
			var a := Time.get_ticks_usec()
			var built := _build(k)
			var tops: Array = []
			var spent := 0.0
			for b: Array in built:
				if b[0] == "buildings":
					tops.append_array(b[2])
					spent += float(b[1])
			a = Time.get_ticks_usec()
			await get_tree().process_frame
			await get_tree().process_frame
			for w: Array in [[turn * 2, spent], [turn * 2 + 1, _ms(a)]]:
				ms[w[0]] += w[1]
				most[w[0]] = maxf(most[w[0]], w[1])
			sigs.append(Baked.signature(tops))
			for t: Node in tops:
				for mi: MeshInstance3D in t.find_children("*", "MeshInstance3D", true, false):
					held.append(mi.mesh)
			if turn == 0:
				var got = Baked._read_nodes(city, k, city.cell_at(k)["root"], tops)
				why = got if got is String else ""
				if why == "a surface's material nobody can name":
					var every := {}
					_every_why(tops, every)
					print("BAKE K9 %s: %s" % [name, every])
			elif why == "" and int(city.bake_stats.get("buildings_read", 0)) == read0:
				why = "kept, and not put back from its file (%s)" % city.cell_at(k).get("building", {}).get("live_why", city.bake_stats["refused"])
			city._unload(k)
			while not city._to_free.is_empty():
				city._free_one()
		if why != "":
			refused[why] = refused.get(why, []) + [name]
			continue
		var d := Baked.differ(sigs[0], sigs[1])
		if d == "":
			good += 1
		else:
			differ.append("%s: %s" % [name, d.left(300)])
	var ours := 0
	var others := 0
	for why: String in refused:
		print("BAKE K9 refused: %s: %d (%s)" % [why, refused[why].size(), ", ".join(refused[why].slice(0, 12))])
		others += refused[why].size()
		for s: String in Baked.SCRIPTS_DONE + Baked.SCRIPTS_AGAIN:
			if why.contains(s) or why.begins_with("kept, and not"):
				ours += refused[why].size()
				break
	print("BAKE K9 the buildings piece on the main thread, ms in all (most of one square): live %.0f (%.1f), the two frames after %.0f (%.1f); from the file %.0f (%.1f), the two frames after %.0f (%.1f)" % [ms[0], most[0], ms[1], most[1], ms[2], most[2], ms[3], most[3]])
	_verdict("K9 blocks with scripts", good >= 90 and differ.is_empty() and ours == 0,
		"%d blocks light, glow, stand or lie by a script; %d kept and put back the same (at least 90), %d refused for one of those scripts, %d for something else besides, %d differ%s" % [seen.size(), good, ours, others - ours, differ.size(), (": " + "; ".join(differ.slice(0, 4))) if not differ.is_empty() else ""])
	var dir := ProjectSettings.globalize_path(Baked.dir_of(city))
	for fname in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(fname))
	DirAccess.remove_absolute(dir)
	Baked.tag = old_tag
	Baked.forget()
	city.bake = false


func _k7() -> void:
	var old_tag := Baked.tag
	Baked.tag = "k7_%d" % Time.get_ticks_usec()
	Baked.forget()
	city.bake = true
	var found := Vector2i.MAX
	var key := ""
	var tried := 0
	var pool: Array = city.cells.keys()
	if city.ways != null:
		pool.append_array(city.ways.in_cell.keys())   # (fences stand along ways in the country)
	var s: Array = city.map.get("spawn", [0, 1, 0])
	var start: Vector2i = city.cell_of(Vector3(float(s[0]), 0.0, float(s[2])))
	pool.sort_custom(func(a: Vector2i, b: Vector2i): return (a - start).length_squared() < (b - start).length_squared())
	for k: Vector2i in pool:
		if tried >= 600:
			break
		if not _make_free(k):
			continue
		tried += 1
		_build(k)
		var root: Node = city.cell_at(k)["root"]
		var pieces: Dictionary = root.get_meta("street_pieces", {}) if root != null else {}
		for pk: String in pieces:
			var p = city._piece_of(pk)
			if p != null and Mods.data("street").get((p[2] as Node).get("thing_id"), {}).has("breaks"):
				found = k
				key = pk
				break
		if found != Vector2i.MAX:
			break
		city._unload(k)
		while not city._to_free.is_empty():
			city._free_one()
	if found == Vector2i.MAX:
		_verdict("K7 breaking", false, "no square with a breakable street thing in the first %d listed squares" % tried)
	else:
		var kept: bool = Baked.load_file(Baked.path_of(city, found)) != null
		city.broken_things[key] = true
		city._take_out(key)
		city._unload(found)
		while not city._to_free.is_empty():
			city._free_one()
		var r0 := int(city.bake_stats["read"])
		_build(found)
		var from_file := int(city.bake_stats["read"]) > r0
		var back_file = city._piece_of(key)
		city._unload(found)
		while not city._to_free.is_empty():
			city._free_one()
		city.bake = false
		_build(found)
		var back_live = city._piece_of(key)
		city._unload(found)
		while not city._to_free.is_empty():
			city._free_one()
		city.broken_things.erase(key)
		_verdict("K7 breaking", kept and from_file and back_file == null and back_live == null,
			"%s at %s (a %s): kept before the break %s; built again from its file %s, the thing there again: %s; built live: %s" % [key, found, city.cell_at(found)["block_id"], kept, from_file, back_file != null, back_live != null])
	var dir := ProjectSettings.globalize_path(Baked.dir_of(city))
	for fname in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(fname))
	DirAccess.remove_absolute(dir)
	Baked.tag = old_tag
	Baked.forget()
	city.bake = false


func _sum(d: Dictionary) -> int:
	var n := 0
	for v in d.values():
		n += int(v)
	return n


## The kept city, step 5 (Iteration 175, section 5, "On the two machines that make the game"):
## share i of N of the whole kept set (every listed square and every square with ways: the
## squares the loader keeps as built) baked here, with the loader held, by the loader's own
## steps; a square whose file is there with this machine's stamp is left alone (F7). Run by
## tools/bake.py, a copy a share, on spare cores; then once more as --bake-part=1/1, the warm
## pass, which bakes nothing on a whole cache, says the cache's size and writes the index.
## With --bake-fault=part every share leaves out its last square (the warm pass must bake it,
## and tools/bake.py must FAIL).
func _bake_part() -> void:
	var i := int(part.get_slice("/", 0))
	var n := maxi(1, int(part.get_slice("/", 1)))
	var drop_last := "--bake-fault=part" in OS.get_cmdline_user_args()
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	for f in 10:
		await get_tree().physics_frame
	city.bake = true
	city.set_physics_process(false)       # the loader held: nothing builds or takes down a square but this
	var seen: Dictionary = {}
	for k: Vector2i in city.cells.keys():
		seen[k] = true
	if city.ways != null:
		for k: Vector2i in city.ways.in_cell.keys():
			if city.cell_at(k) != null and not city.ways.strips(k).is_empty():
				seen[k] = true            # (a square the way list names with no stretch in it keeps nothing: _keep_street)
	var every: Array = seen.keys()
	every.sort()
	var mine: Array = []
	for j in every.size():
		if j % n == i - 1:
			mine.append(every[j])
	if drop_last and n > 1 and not mine.is_empty():
		mine.pop_back()
	var began := Time.get_ticks_usec()
	var fresh := 0
	var baked := 0
	var refused := 0
	var busy := 0
	var check_ms := 0.0
	var built_ms: Array = []
	var why: Dictionary = {}
	var missing := 0
	var said_stale: Array = []
	var nothing := 0
	var most_at := ""
	for k: Vector2i in mine:
		var a := Time.get_ticks_usec()
		var data = Baked.load_file(Baked.path_of(city, k))
		var ok: bool = data != null and str(data.stamp) == Baked.expected(city, k)
		check_ms += _ms(a)
		if ok:
			fresh += 1
			continue
		if data == null:
			missing += 1
		elif said_stale.size() < 200:
			said_stale.append("%s %s" % [k, city.cell_at(k)["block_id"]])
		if not _make_free(k):
			busy += 1
			continue
		var r0: Dictionary = city.bake_stats["refused"].duplicate()
		var kept0 := int(city.bake_stats["kept"])
		var ms := 0.0
		for p: Array in _build(k):
			ms += float(p[1])
		city._unload(k)
		while not city._to_free.is_empty():
			city._free_one()
		if built_ms.is_empty() or ms > built_ms.max():
			most_at = "%s %s" % [k, city.cell_at(k)["block_id"]]
		built_ms.append(ms)
		if int(city.bake_stats["kept"]) > kept0:
			baked += 1
		elif city.bake_stats["refused"] == r0:
			nothing += 1                  # (no piece refused: the square had nothing to keep)
		else:
			refused += 1
			for w in city.bake_stats["refused"]:
				if int(city.bake_stats["refused"][w]) > int(r0.get(w, 0)):
					why[w] = int(why.get(w, 0)) + 1
	var secs := _ms(began) / 1000.0
	built_ms.sort()
	var med: float = built_ms[built_ms.size() / 2] if not built_ms.is_empty() else 0.0
	var p95: float = built_ms[mini(built_ms.size() - 1, int(built_ms.size() * 0.95))] if not built_ms.is_empty() else 0.0
	var most: float = built_ms.back() if not built_ms.is_empty() else 0.0
	print("BAKE PART %d/%d: %d squares of %d in the kept set; %d fresh (checked in %.1f ms, %.2f each), %d baked (%d with no file, %d stale), %d keep nothing, %d built and refused %s, %d busy; %.1f s; a square built on the main thread: median %.1f ms, 95th %.1f, most %.1f (%s)" % [i, n, mine.size(), every.size(), fresh, check_ms, check_ms / maxi(1, mine.size() - busy), baked, missing, baked + nothing + refused - missing, nothing, refused, str(why), busy, secs, med, p95, most, most_at])
	if not said_stale.is_empty():
		print("BAKE PART stale: %s" % ", ".join(said_stale))
	if n == 1:
		Baked.write_index(city)
		var dir := ProjectSettings.globalize_path(Baked.dir_of(city))
		var files := 0
		var bytes := 0
		for fname in DirAccess.get_files_at(dir):
			if fname.ends_with(".res") and fname != "index.res" and not fname.begins_with("mid_"):
				files += 1
				var f := FileAccess.open(dir.path_join(fname), FileAccess.READ)
				if f != null:
					bytes += f.get_length()
					f.close()
		print("BAKE CACHE: %d square files, %.1f MB on disk (%.0f KB a square), the index written" % [files, bytes / 1048576.0, bytes / 1024.0 / maxi(1, files)])
		# The middle level's tiles (the kept city, step 6; core/middle.gd), from the files just checked.
		var mid: Array = load("res://core/middle.gd").make_all(city)
		print("BAKE MIDDLE: %d tiles made, %d fresh, in %d ms; %.1f MB on disk; %d of %d squares held by a tile" % [mid[0], mid[1], mid[2], mid[3] / 1048576.0, mid[7], files])
	else:
		Baked.forget()                    # (a share writes no index: the copies would race for one file; the warm pass writes it)
	city.set_physics_process(true)
