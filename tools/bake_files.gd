extends Node
## Check: a bad kept-city file never crashes the game (item 84, Iteration 230).
##   godot --headless --path . -- --solo --bakefiles [--map=base:region] [--bakefiles-poison=<file>] [--bakefiles-fault=part]
## The game once died (FATAL, signal 5, in Godot's resource loader, under core/baked.gd's
## load_file) reading a square's file that two copies, host and guest, had written at once into
## the shared cache. A square near the start is built live and kept in a cache of this check's
## own; then its file is spoiled, one way at a time, and the square built again. Each must end
## with the file refused and deleted, the square built live and kept again (a good file there
## after), and nothing reaching Godot's loader (no engine error while building):
##   cut       the file cut to half its length
##   middle    one byte changed half way through
##   form      a whole file headed with the form before this one
##   old       the resource as builds before Iteration 230 wrote it, with no head
##   garbage   bytes that are no file at all
##   poison    (with --bakefiles-poison=<file>) a file copied in: the bad file found in the
##             shared cache, for one (.test/oc84/, not in the repository)
## and a good file is still read (not refused). Then two writers: this copy and a second
## (tools/bake_writer.gd), and a thread of this one, save the same file over and over for 2 s
## while this copy reads it: every read must be whole (none refused, none failed).
## A square read back with the ways' material not yet made (a start from kept files) must draw its
## ways with their vertex colours (item 441); --bakefiles-fault=waysmat hands them the material as
## it stands, as before, and that verdict must FAIL.
## --bakefiles-fault=part saves through one part name for all, as before: the two writers'
## verdict must FAIL, and so it must with --bakefiles-fault=oneread (an empty read, met while a new
## file was being moved into place, believed at once, as before). A refusal is also said, not only done: the lag report's kept-city line names the
## reason and how many, and a square built at once over a refused file is tallied "file refused" (it
## was "no file": the refusal had already deleted it). --bakefiles-fault=unsaid leaves the reason out of
## the line and --bakefiles-fault=tally asks for the file only after it is read, both as before: that
## verdict must FAIL. --bakefiles-block=<block id> spoils the first square of that block instead of one
## near the start, and leaves the two writers out. Ends
## BAKEFILES: PASS or BAKEFILES: FAIL (...).

const Baked := preload("res://core/baked.gd")

var main: Node
var city: Node
var said := 0
var failed: Array = []
var _logger = null
var block := ""        # --bakefiles-block=: the block whose square is spoiled ("": one near the start)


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


func _verdict(name: String, ok: bool, detail: String) -> void:
	said += 1
	print("BAKEFILES %s: %s (%s)" % [name, "PASS" if ok else "FAILED", detail])
	if not ok:
		failed.append(name)


func run(m: Node) -> void:
	main = m
	var poison := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bakefiles-poison="):
			poison = a.get_slice("=", 1)
		elif a.begins_with("--bakefiles-block="):
			block = a.get_slice("=", 1)
		elif a == "--bakefiles-fault=part":
			Baked.fault_shared_part = true
		elif a == "--bakefiles-fault=oneread":
			Baked.fault_one_read = true
		elif a == "--bakefiles-fault=waysmat":
			Baked.fault_ways_mat = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	var args := OS.get_cmdline_user_args()
	main.lag_recorder.fault_reasons_unsaid = "--bakefiles-fault=unsaid" in args
	city.fault_refused_unasked = "--bakefiles-fault=tally" in args
	for r in ["base:police", "base:traffic", "base:pedestrians"]:
		Rules.set_value(r, 0)
	for i in 20:
		await get_tree().physics_frame
	_logger = Counter.new()
	OS.add_logger(_logger)
	city.set_physics_process(false)      # the loader held: nothing builds or takes down a square but this check
	var old_tag := Baked.tag
	var old_bake: bool = city.bake
	Baked.tag = "files_%d" % OS.get_process_id()
	Baked.forget()
	city.bake = true
	var k = _square()
	if k == null:
		_verdict("a square to spoil", false, "no free square with a way near the start")
	else:
		_spoiled(k, poison)
	if block == "":                      # (the writers have nothing to do with which block was asked for)
		await _two_writers()
	# Tidy: this check's own cache taken away.
	var dir := ProjectSettings.globalize_path(Baked.dir_of(city))
	for f in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(f))
	DirAccess.remove_absolute(dir)
	Baked.tag = old_tag
	Baked.forget()
	city.bake = old_bake
	city.set_physics_process(true)
	OS.remove_logger(_logger)
	print("BAKEFILES: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL (%d of %d): %s" % [failed.size(), said, "; ".join(failed)]))
	get_tree().quit()


## A square near the start with a way in it, free or freed (taken down if the loader built it).
func _square():
	var pool: Array = city.cells.keys()
	var start: Vector3 = main.local_player().global_position
	pool.sort_custom(func(a, b): return Vector2(a).distance_squared_to(Vector2(start.x, start.z) / 100.0) < Vector2(b).distance_squared_to(Vector2(start.x, start.z) / 100.0))
	for k: Vector2i in pool:
		var cell = city.cell_at(k)
		if cell == null or cell.has("building") or cell.has("waking"):
			continue
		if block != "" and str(cell.get("block_id", "")) != block:
			continue
		if block == "" and city.ways != null and not city.ways.in_cell.is_empty() and city.ways.strips(k).is_empty():
			continue                          # (on a map with ways, a square with one: its file holds the most)
		if cell["root"] != null:
			city._unload(k, false)
		return k
	return null


func _build(k: Vector2i) -> void:
	if city.cell_at(k)["root"] != null:
		city._unload(k, false)            # (not kept in memory, item 381: put back from there, nothing is kept or read; item 392)
	if city._kept.has(k):
		city._unkeep(k).free()
	var guard := 0
	while not city._build_step(k) and guard < 500:
		guard += 1
	Baked.disk_finish()                   # (its file is finished off on another thread: here and whole before it is looked at)


## Build k, spoil its file one way, build it again: refused, built live, kept again, nothing logged.
func _spoiled(k: Vector2i, poison: String) -> void:
	_build(k)
	var path := Baked.path_of(city, k)
	var good := FileAccess.get_file_as_bytes(path)
	_verdict("kept", Baked.file_fault(good) == "", "square %s built live and kept: %d bytes, %s" % [k, good.size(), Baked.file_fault(good) if Baked.file_fault(good) != "" else "a whole headed file"])
	if good.is_empty():
		return
	var end := good.find(10)
	var body := good.slice(end + 1)
	var spoils := {
		"cut": good.slice(0, good.size() / 2),
		"middle": _flipped(good, good.size() / 2),
		"form": Baked.file_head(body, Baked.FORM - 1) + body,
		"old": body,
		"garbage": "this is no kept square at all\n".repeat(40).to_ascii_buffer(),
	}
	if poison != "":
		var p := FileAccess.get_file_as_bytes(poison)
		if p.is_empty():
			_verdict("poison", false, "%s could not be read" % poison)
		else:
			spoils["poison"] = p
	for name: String in spoils:
		_build(k)                             # (a good file there first, from the build before)
		city._unload(k, false)
		var f := FileAccess.open(path, FileAccess.WRITE)
		f.store_buffer(spoils[name])
		f.close()
		var s0: Dictionary = city.bake_stats.duplicate(true)
		var r0: int = _refused()
		var e0: int = _logger.n
		_build(k)
		var kept := int(city.bake_stats["kept"]) - int(s0["kept"])
		var read := int(city.bake_stats["read"]) - int(s0["read"])
		var refused := _refused() - r0
		var after := Baked.file_fault(FileAccess.get_file_as_bytes(path))
		var errs: int = _logger.n - e0
		_verdict(name, refused == 1 and kept == 1 and read == 0 and after == "" and errs == 0,
			"%d bytes spoiled: %d refused, %d read, %d kept again, the file after %s; %d engine errors while building%s" % [(spoils[name] as PackedByteArray).size(), refused, read, kept, "whole" if after == "" else after, errs, (" (last: %s)" % _logger.last) if errs > 0 else ""])
	# Said, not only done: the lag report names the reason the "form" file went, and how many.
	var reason := "form %d, not %d" % [Baked.FORM - 1, Baked.FORM]
	var said_line: String = main.lag_recorder.kept_city()
	_verdict("the reason in the lag report", said_line.contains("%s %d" % [reason, int(Baked.refused.get(reason, 0))]),
		"'%s' wanted in: %s" % [reason, said_line])
	# A square built at once reads its file there and then (no thread): refused, it is tallied as refused.
	_build(k)
	city._unload(k, false)
	var g := FileAccess.open(path, FileAccess.WRITE)
	g.store_buffer(spoils["form"])
	g.close()
	var live0: Dictionary = city.bake_stats.get("live", {}).duplicate()
	if city._kept.has(k):
		city._unkeep(k).free()
	city._load(k)
	Baked.disk_finish()
	var live1: Dictionary = city.bake_stats.get("live", {})
	var as_refused := int(live1.get("file refused", 0)) - int(live0.get("file refused", 0))
	var as_none := int(live1.get("no file", 0)) - int(live0.get("no file", 0))
	_verdict("built at once, tallied refused", as_refused == 1 and as_none == 0, "%d tallied 'file refused', %d 'no file'" % [as_refused, as_none])
	city._unload(k, false)
	# And a good file is read, not refused.
	_build(k)
	city._unload(k, false)
	var s1: Dictionary = city.bake_stats.duplicate(true)
	var r1: int = _refused()
	_build(k)
	var read1 := int(city.bake_stats["read"]) - int(s1["read"])
	_verdict("a good file read", read1 == 1 and _refused() == r1, "%d read, %d refused" % [read1, _refused() - r1])
	city._unload(k, false)
	# And read back before any square was built live (a start from kept files: build_begin has not
	# run, so the ways' material is not made yet), its ways still draw with their vertex colours,
	# the asphalt and the lane markings, not Godot's default pale grey (item 441).
	var old_mat = city.ways._material
	city.ways._material = null
	var s2: Dictionary = city.bake_stats.duplicate(true)
	_build(k)
	var read2 := int(city.bake_stats["read"]) - int(s2["read"])
	var ways: MeshInstance3D = null
	var root = city.cell_at(k)["root"]
	if root != null:
		ways = (root as Node).find_child("Ways", true, false) as MeshInstance3D
	var mat = ways.material_override if ways != null else null
	var ok: bool = read2 == 1 and ways != null and mat is StandardMaterial3D and (mat as StandardMaterial3D).vertex_color_use_as_albedo
	if city.ways.strips(k).is_empty():
		print("BAKEFILES ways material from a file: not judged (square %s has no ways on this map: the bakefiles_ways check runs it on base:region)" % [k])
	else:
		_verdict("ways material from a file", ok, "%d read; the Ways mesh %s; its material %s" % [read2, "found" if ways != null else "NOT found", "none (Godot's default pale grey)" if mat == null else ("vertex colours" if ok else str(mat))])
	city._unload(k, false)
	if city.ways._material == null:
		city.ways._material = old_mat


func _flipped(b: PackedByteArray, at: int) -> PackedByteArray:
	var out := b.duplicate()
	out[at] = out[at] ^ 0x5A
	return out


func _refused() -> int:
	var n := 0
	for why in Baked.refused:
		n += int(Baked.refused[why])
	return n


## Three writers of one file (this copy, a thread of it, a second copy of Godot), this copy
## reading it between its own saves: every read whole, and nothing refused or deleted. A read that
## finds no file for an instant, mid replace, is let through, at 5% of reads at the most (walaby,
## 2026-12-25: the game builds such a square live).
func _two_writers() -> void:
	var path := Baked.dir_of(city).path_join("writers.res")
	var abs := ProjectSettings.globalize_path(path)
	DirAccess.make_dir_recursive_absolute(abs.get_base_dir())
	var args := ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "res://tools/bake_writer.gd", "--", abs, "3", "6000"]
	if Baked.fault_shared_part:
		args.append("--shared-part")
	var pid := OS.create_process(OS.get_executable_path(), args)
	if pid <= 0:
		_verdict("two writers", false, "the second copy could not be started")
		return
	# The second copy takes a moment to start; wait for its first file.
	var waited := 0
	while not FileAccess.file_exists(path) and waited < 400:
		await get_tree().process_frame
		waited += 1
	var mine = Baked.new()
	mine.form = Baked.FORM
	mine.stamp = "reader"
	var h := PackedFloat32Array()
	h.resize(9000)
	mine.heights = h
	var stop := [false]
	var th := Thread.new()
	th.start(func():
		var other = Baked.new()
		other.form = Baked.FORM
		other.stamp = "thread"
		var hh := PackedFloat32Array()
		hh.resize(3000)
		other.heights = hh
		var n := 0
		while not stop[0]:
			Baked.save(other, path)
			n += 1
		return n)
	var r0: int = _refused()
	var reads := 0
	var whole := 0
	var gone := 0
	var missed := 0      # reads that found no file for an instant, mid replace: nothing refused, nothing deleted
	var saves := 0
	var end := Time.get_ticks_msec() + 2000
	while Time.get_ticks_msec() < end:
		Baked.save(mine, path)
		saves += 1
		if not FileAccess.file_exists(path):
			gone += 1
			continue
		reads += 1
		if Baked.fault_shared_part:
			# (Judged by the head alone: a writer heads the body it reads back from the part file, so
			# a body torn there is headed as whole, and Godot's loader hung on one, 2026-12-06.)
			var torn := Baked.file_fault(FileAccess.get_file_as_bytes(path))
			if torn == "":
				whole += 1
			else:
				Baked.refused[torn] = int(Baked.refused.get(torn, 0)) + 1
			continue
		var before := _refused()
		var got = Baked.load_file(path)
		if got != null and got.heights.size() in [9000, 3000, 6000]:
			whole += 1
		elif got == null and _refused() == before:      # (the game builds such a square live)
			missed += 1
	stop[0] = true
	var thread_saves = th.wait_to_finish()
	var waited2 := 0
	while OS.is_process_running(pid) and waited2 < 600:
		await get_tree().process_frame
		waited2 += 1
	var refused := _refused() - r0
	_verdict("two writers", whole > 50 and whole + missed == reads and missed * 20 <= reads and refused == 0,
		"this copy %d saves and %d reads, %d whole, %d found no file for an instant (5%% at the most), %d refused as torn; its thread %d saves; the second copy %s; %d times the file was not there before the read" % [saves, reads, whole, missed, refused, int(thread_saves), "ran" if waited2 < 600 else "did NOT finish", gone])
