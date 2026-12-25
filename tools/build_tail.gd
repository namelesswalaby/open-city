extends Node
## Check (Piece 7 B): no far model read on the main thread as a square's buildings are made, and the worst
## single step of the "buildings" stage on Oxgate's heaviest squares under CEILING_MS.
## In a window, or headless with --models=thread (a headless run otherwise reads every model on the main thread).
##     -- --host --buildtail --bake-dir=buildtail [--map=base:region] [--stream=old] [--farload-break] [--buildtail-cold]
## For each of the SQUARES squares of base:oxgate_* with the most pieces (and base:oxgate_main_8s): built through
## the loader's own _build_step, one call at a time, waiting for its models as the loader does, each call of the
## "buildings" stage timed. The first visit is said by itself (it depends on what the disk has ready). Then PASSES
## times live and PASSES times from the kept file; a figure is the middle one of the passes' worst steps. Then the
## same square's parts timed by hand (BUILDTAIL: parts ...). A square with no file of this run's is built live and
## kept, so a second run on the same --bake-dir reads them back.
## BUILDTAIL: PASS when every square's figure is under CEILING_MS and BlockScene.stats["far_main"] has not risen, and
## every build finished with a "buildings" step to time.
## Fault: --farload-break (core/block_scene.gd: far models not asked of the loading threads, as before).
## --buildtail-cold (measures only): every oxgate square's first visit, by part.

const SQUARES := 6
const PASSES := 3
const CEILING_MS := 12.0

var main: Node
var city: Node
var broke := ""        # why a square's build could not be timed: it fails the run
var Baked = load("res://core/baked.gd")
var MapBuilder = load("res://core/map_builder.gd")
var BlockScene = load("res://core/block_scene.gd")


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	city = main.city
	if Mods.models_on_main:
		_end("models are read on the main thread in this run: headless needs --models=thread")
		return
	for i in 120:
		await get_tree().process_frame
	var ranked: Array = []
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cells[k]
		var id := str(cell.get("block_id", ""))
		if id.begins_with("base:oxgate_") and cell["root"] == null and not cell.has("building"):
			ranked.append([cell["block"].get("pieces", []).size() + cell["block"].get("buildings", []).size(), k, id])
	ranked.sort_custom(func(a, b): return a[0] > b[0])
	var chosen: Array = ranked.slice(0, SQUARES)
	for r: Array in ranked.slice(SQUARES):
		if r[2] == "base:oxgate_main_8s":
			chosen.append(r)
	if chosen.is_empty():
		_end("no oxgate square not yet built (map %s)" % main.map_id)
		return
	print("BUILDTAIL: map %s, ahead_old %s, buildings_slice_ms %s, %d squares" % [main.map_id, city.ahead_old, city.stream.get("buildings_slice_ms", 4.0), chosen.size()])
	city.bake_ahead = null              # (the idle bake builds far squares of its own, with the same files)
	if OS.get_cmdline_user_args().has("--buildtail-cold"):
		await _cold(ranked)
		return
	var far_before: int = BlockScene.stats["far_main"]
	var first_worst := 0.0
	var worst := 0.0
	var worst_at := ""
	var from_file := 0
	for r: Array in chosen:
		var k: Vector2i = r[1]
		var name := "%s %s (%d)" % [r[2], k, r[0]]
		var first: Dictionary = await _build(k)     # (on a second run on one --bake-dir: read back from the first run's file)
		first_worst = maxf(first_worst, first["worst"])
		if first["file"]:
			from_file += 1
		await _frames()
		for way: String in ["live", "file"]:
			var got: Array = []
			var last: Dictionary = {}
			for i in PASSES:
				if way == "live":
					DirAccess.remove_absolute(ProjectSettings.globalize_path(Baked.path_of(city, k)))
				last = await _build(k)
				got.append(last["worst"])
				await _frames()
			got.sort()
			var mid: float = got[PASSES / 2]
			print("BUILDTAIL: %s asked %s, was %s: buildings steps %d, worst %.1f ms (passes %s; first ever %.1f %s), all %.1f ms" % [name, way, "from the file" if last["file"] else "live", last["steps"], mid, got.map(func(v): return snappedf(v, 0.1)), first["worst"], "from the file" if first["file"] else "live", last["all"]])
			if mid > worst:
				worst = mid
				worst_at = "%s %s" % [name, way]
			if way == "live":
				DirAccess.remove_absolute(ProjectSettings.globalize_path(Baked.path_of(city, k)))
			_parts(k, name)
			await _frames()
	var refused := 0
	for why in city.bake_stats["refused"]:
		refused += int(city.bake_stats["refused"][why])
	print("BUILDTAIL: %d of %d squares' first build read from its file; stale %d, refused %d %s, files refused %s" % [from_file, chosen.size(), city.bake_stats["stale"], refused, city.bake_stats["refused"], Baked.refused])
	var far: int = BlockScene.stats["far_main"] - far_before
	print("BUILDTAIL: worst buildings step %.1f ms at %s, first visits' worst %.1f ms; far models read on the main thread %d (%.1f ms)" % [worst, worst_at, first_worst, far, BlockScene.stats["far_main_ms"]])
	var why := broke
	if far > 0:
		why = "%d far models were read on the main thread as squares were built" % far
	elif why == "" and worst >= CEILING_MS:
		why = "worst buildings step %.1f ms at %s (ceiling %.0f)" % [worst, worst_at, CEILING_MS]
	_end(why)


func _frames() -> void:
	for i in 10:
		await get_tree().process_frame


## Measuring only (--buildtail-cold): every oxgate square's first visit, its models waited for as the
## loader waits (_models_waiting), and the buildings work timed a part at a time.
func _cold(ranked: Array) -> void:
	for r: Array in ranked:
		var k: Vector2i = r[1]
		while not city.cell_at(k).has("building") or city.BUILD_PIECES[int(city.cell_at(k)["building"]["stage"])] != "buildings":
			while city._models_waiting(k) or city._ground_waiting(k) or city._heights_waiting(k):
				await get_tree().process_frame
			city._build_step(k, true)
		while city._models_waiting(k):
			await get_tree().process_frame
		_parts(k, "%s %s (%d)" % [r[2], k, r[0]])
		await get_tree().process_frame
	print("BUILDTAIL: cold: %d squares; block scenes %s" % [ranked.size(), BlockScene.stats])
	print("BUILDTAIL: measured only")     # (no verdict: nothing here is judged)
	main.quit_quietly()


## Square k built one _build_step at a time, then dropped before it is shown done.
func _build(k: Vector2i) -> Dictionary:
	var out := {"worst": 0.0, "steps": 0, "all": 0.0, "file": false}
	var cell: Dictionary = city.cell_at(k)
	var done := false
	var tries := 0
	while not done and tries < 4000:
		tries += 1
		while city._models_waiting(k):     # (the loader may drop a half-built far square in these frames: what stage it is at is asked after)
			await get_tree().process_frame
		var piece := "heights"
		if cell.has("building"):
			piece = city.BUILD_PIECES[int(cell["building"]["stage"])]
			out["file"] = cell["building"].get("file") != null
		var t := Time.get_ticks_usec()
		done = city._build_step(k, true)
		var ms := (Time.get_ticks_usec() - t) / 1000.0
		if piece == "buildings":
			out["worst"] = maxf(out["worst"], ms)
			out["steps"] += 1
			out["all"] += ms
	if not done:
		broke = "square %s not built after %d tries" % [k, tries]
	elif out["steps"] == 0:
		broke = "square %s was built with no \"buildings\" step timed" % k
	city._unload(k, false)
	return out


## The same square's buildings work by hand, a part at a time.
func _parts(k: Vector2i, name: String) -> void:
	var cell: Dictionary = city.cell_at(k)
	while not cell.has("building") or city.BUILD_PIECES[int(cell["building"]["stage"])] != "buildings":
		city._build_step(k, true)
	var b: Dictionary = cell["building"]
	var root: Node3D = b["root"]
	var had := root.get_child_count()
	var f = b.get("file")
	if f != null and f.buildings_kept:
		var job: Dictionary = Baked.put_begin(f.buildings, root)
		var t := Time.get_ticks_usec()
		while not Baked.put_more(city, job, 0):
			pass
		var put := _since(t)
		t = Time.get_ticks_usec()
		city._light_rooms(root, false)
		print("BUILDTAIL: parts %s: kept put %.1f ms in all (longest part %.1f), lights %.1f ms" % [name, put, job["longest_ms"], _since(t)])
	else:
		var t := Time.get_ticks_usec()
		var bj: Dictionary = MapBuilder.build_begin(city._on_land(k), root)
		var begin := _since(t)
		t = Time.get_ticks_usec()
		while not MapBuilder.build_more(bj, 0):
			pass
		var built := _since(t)
		t = Time.get_ticks_usec()
		var pj: Dictionary = BlockScene.pieces_begin(cell["block"])
		var piece_most := 0.0
		var scene := -1.0
		var done := false
		while not done:
			var one := Time.get_ticks_usec()
			done = pj["done"] or BlockScene.pieces_more(pj, 0)
			piece_most = maxf(piece_most, _since(one))
			if scene < 0.0:
				scene = _since(one)
		var made := _since(t)
		t = Time.get_ticks_usec()
		city._stand_pieces(k, root, pj["out"])
		var stood := _since(t)
		t = Time.get_ticks_usec()
		city._light_rooms(root, false)
		var lit := _since(t)
		var read := 0.0
		var why := "not kept"
		if b.has("keep"):
			t = Time.get_ticks_usec()
			why = Baked.read_buildings(city, k, root, root.get_children().slice(had), b["keep"])
			read = _since(t)
		print("BUILDTAIL: parts %s: begin %.1f, build_more %.1f in all (longest part %.1f %s), pieces made %.1f in all (longest %.1f, the scene %.1f), stand %.1f, lights %.1f, read_buildings %.1f ms (%s), nodes %d" % [name, begin, built, bj["part_ms"], bj["part"], made, piece_most, scene, stood, lit, read, why if why != "" else "ok", root.find_children("*", "", true, false).size()])
	city._drop_build(k)


func _since(t: int) -> float:
	return (Time.get_ticks_usec() - t) / 1000.0


func _end(why: String) -> void:
	print("BUILDTAIL: PASS" if why == "" else "BUILDTAIL: FAIL: " + why)
	main.quit_quietly()
