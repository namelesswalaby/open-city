extends Node
## Check (item 380): a square built in play, left and come back to, is read from the kept city
## (core/baked.gd), not built again. walaby's lag report (0.526, 2026-12-09) had the squares round
## (-75, 33) built at 12:48 and again at 13:05 in one session, "0 read from the bake" each time.
##     -- --keptback --bake-dir=keptback --host [--map=...] [--port=N]      (no window; two minutes or so)
## --keptback before --host: the cache is emptied before the host builds the spawn's squares.
## --keptback-again: the next session (the cache kept): the spawn's squares must be read, not built.
## On a cache of its own (--bake-dir=keptback), emptied when it starts, so what it finds is this run's:
##   1. at the spawn until nothing waits: the squares built there, live, and kept;
##   2. LEAVE_M metres east until nothing waits and every square of step 1 is taken down;
##   3. back at the spawn until nothing waits: of the step-1 squares built again, how many were read.
## Prints COMEBACK lines: kept, stale, refused, built again, read, and how many built again had no
## file written this run; then KEPTBACK: PASS when every step-1 square built again (at least 10) was
## read, or KEPTBACK: FAIL and why.
## --keptback-stale (item 420; its own cache, --bake-dir=keptback_stale): before coming back, the
## spawn's files are made an earlier version's and one pass away and back finds them stale (built
## live and kept anew); the checked pass must then read them. Then the lag report's tally: standing
## still while the idle bake builds far off, its "built live" must not rise; and with squares kept in
## memory, away and back, it must say how many came back from memory (_tally_checks).
## Break (with --keptback-stale): --keptback-break=idle (city.fault_idle_tally): the idle bake's
## squares tallied with the player's, as in 0.564; the check must FAIL.
## Break: --keptback-break (city.fault_keptback): a square's file is never asked for in play, so every
## square is built live again; the check must FAIL.

const LEAVE_M := 1600.0
const WAIT_CAP_MS := 120000
const MORE_RINGS := 12.0        # the rings the idle bake gets on top of its own for the count (--keptback-stale)
const IDLE_S := 40       # (item 420: seconds standing still for the idle bake's tally)

var main: Node
var city: Node
var me: Node3D
var _built_at := {}      # square -> how many times it was finished (cell_loaded)
var _watching := false   # squares being built are watched (steps 1 and 3)
var _had := {}           # square -> "file" or "none (stage)": whether its building had its kept file at its first piece
var stale_run := false   # --keptback-stale (item 420)
var _began := 0          # unix time this run began (a file older than it is an earlier run's)


func run(m: Node) -> void:
	main = m
	_began = int(Time.get_unix_time_from_system() - Time.get_ticks_msec() / 1000.0) - 1   # (when this process began: the spawn's squares may be written before run() is called)
	var Baked = load("res://core/baked.gd")
	var dir := "user://baked"
	var emptied := 0
	var my_dir := "keptback"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bake-dir="):
			my_dir = arg.get_slice("=", 1)
	var again_run := OS.get_cmdline_user_args().has("--keptback-again")
	stale_run = OS.get_cmdline_user_args().has("--keptback-stale")   # (item 420: the spawn's files an earlier version's first)   # (the next session: the files the last run wrote are kept; core/baked.gd leaves the switch out of the stamp)
	for sub in DirAccess.get_directories_at(dir):
		if sub.ends_with("_" + my_dir) and my_dir.begins_with("keptback") and not again_run:
			for f in DirAccess.get_files_at(dir.path_join(sub)):
				var p := dir.path_join(sub).path_join(f)
				if FileAccess.get_modified_time(p) < _began:     # (an earlier run's; not one this run has written already)
					DirAccess.remove_absolute(ProjectSettings.globalize_path(p))
					emptied += 1
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	Net.ui_open = false
	city = main.city
	me = main.local_player()
	if not str(Baked.tag).begins_with("keptback") or not city.bake:
		_end(false, "run with --bake-dir=keptback and the kept city on (tools/sweep.json has it)")
		return
	_watching = true
	Hooks.on("cell_loaded", func(d: Dictionary) -> void: _built_at[d["cell"]] = int(_built_at.get(d["cell"], 0)) + 1)
	var home: Vector3 = me.global_position
	print("KEPTBACK: map %s, version %s, fault %s, spawn (%.0f, %.0f), %d old files emptied" % [main.map_id, ProjectSettings.get_setting("application/config/version"), city.fault_keptback, home.x, home.z, emptied])
	await _settle(home)
	_watching = false
	var first: Array = []    # the squares up at the spawn that this run built live and kept (not read: some of the spawn's are built, from an earlier run's files, before this check begins)
	var up := 0
	for k in city.cells:
		if city.cells[k].get("root") != null:
			up += 1
			if str(_had.get(k, "")).begins_with("none"):
				first.append(k)
	_had.clear()
	var s1: Dictionary = city.bake_stats.duplicate(true)
	print("KEPTBACK: step 1: %d squares up at the spawn, %d of them built live by this run; %d kept, %d read, %d stale" % [up, first.size(), s1["kept"], s1["read"], s1["stale"]])
	if again_run:
		print("KEPTBACK: next session: index trusted %s, refused %s, files refused %s" % [Baked.index_trusted(), city.bake_stats["refused"], Baked.refused])
		if first.size() > 0:
			_end(false, "the next session built %d of the %d squares at the spawn live, read %d (%d stale, %d kept anew)" % [first.size(), up, s1["read"], s1["stale"], s1["kept"]])
		else:
			_end(true, "")
		return
	var away: Vector3 = main.ground(home + Vector3(LEAVE_M, 0, 0)) + Vector3.UP
	if stale_run:
		# Item 420: the files at the spawn made an earlier version's (their stamp changed), then one
		# pass away and back, which finds them stale and builds them live (and must keep them anew),
		# before the pass that is checked below.
		var marked := 0
		for k in first:
			var p: String = Baked.path_of(city, k)
			var data = Baked.load_file(p)
			if data != null:
				data.stamp = "an earlier version's"
				if Baked.save(data, p) == OK:
					marked += 1
		await _away_until_down(away, first)
		var st0 := int(city.bake_stats["stale"])
		var kept0 := int(city.bake_stats["kept"])
		var rd0 := int(city.bake_stats["read"])
		_watching = true
		await _settle(home)
		_watching = false
		_had.clear()
		print("KEPTBACK: stale pass: %d files made an earlier version's; on coming back %d stale, %d kept anew, %d read" % [marked, int(city.bake_stats["stale"]) - st0, int(city.bake_stats["kept"]) - kept0, int(city.bake_stats["read"]) - rd0])
		if marked < 10:
			_end(false, "only %d of the spawn's files could be made stale" % marked)
			return
	await _away_until_down(away, first)
	var still: int = first.filter(func(k): return city.cells[k].get("root") != null).size()
	print("KEPTBACK: step 2: %.0f m away, %d of the step-1 squares still up" % [LEAVE_M, still])
	var before := {}
	var no_file := 0         # (step-1 squares with no file of this run's when the player comes back)
	for k in first:
		before[k] = int(_built_at.get(k, 0))
		var p: String = Baked.path_of(city, k)
		if not FileAccess.file_exists(p) or FileAccess.get_modified_time(p) < _began:
			no_file += 1
	var s2: Dictionary = city.bake_stats.duplicate(true)
	_watching = true
	await _settle(home)
	_watching = false
	var again: Array = first.filter(func(k): return int(_built_at.get(k, 0)) > int(before[k]))
	var read: int = int(city.bake_stats["read"]) - int(s2["read"])
	var tallied: int = int(city.bake_stats.get("squares_read", 0)) - int(s2.get("squares_read", 0))   # (the lag report's kept_city tally: it must agree)
	var stale: int = int(city.bake_stats["stale"]) - int(s2["stale"])
	var refused := 0
	for why in city.bake_stats["refused"]:
		refused += int(city.bake_stats["refused"][why])
	print("KEPTBACK: kept=%d stale=%d refused=%d built_again=%d read=%d no_file=%d" % [s1["kept"], stale, refused, again.size(), read, no_file])
	print("KEPTBACK: the lag report's tally: %s" % main.lag_recorder.kept_city())
	var shown := 0
	for k in again:
		if _had.get(k) != "file" and shown < 8:
			shown += 1
			var p: String = Baked.path_of(city, k)
			print("KEPTBACK: built live again: %s %s, its file at its first piece: %s, on disk %d bytes" % [city.cells[k].get("block_id", "?"), k, _had.get(k, "never seen building"), FileAccess.get_file_as_bytes(p).size() if FileAccess.file_exists(p) else -1])
	if not city.bake_stats["refused"].is_empty():
		print("KEPTBACK: pieces refused: %s" % city.bake_stats["refused"])
	if not Baked.refused.is_empty():
		print("KEPTBACK: files refused: %s" % Baked.refused)
	if again.size() < 10:
		_end(false, "only %d of %d squares were built again on coming back (%d still up when it came back)" % [again.size(), first.size(), still])
	elif tallied < read:
		_end(false, "the tally of squares finished from their kept file (the lag report's kept_city) counted %d of the %d read" % [tallied, read])
	elif read < again.size():
		_end(false, "%d of %d squares built again on coming back were read from the kept city (%d of the step-1 squares had no file of this run's when it came back, %d stale)" % [read, again.size(), no_file, stale])
	elif stale_run:
		await _tally_checks(home, away)
	else:
		_end(true, "")


## Item 420 (--keptback-stale): the lag report's tally of a session. walaby's four hours on a train
## (0.564) showed 144 squares read and 3,177 built live as stale: most were the idle bake's, far off,
## built while the train stood (counted with the loader's), and the line's squares came back from
## memory (counted nowhere). 1. standing still IDLE_S at the spawn, with everything near up: the
## idle bake builds far squares, and the tally of squares built live for the player must not rise;
## 2. with squares kept in memory (STREAM.keep_mb), away and back: the tally says how many came
## back from memory.
func _tally_checks(home: Vector3, away: Vector3) -> void:
	# The idle bake first works through what the title left (its stamps, a chunk a frame); the 40 s of
	# standing still are timed from when it reaches "idle", for at most 150 s, so a busy machine's slow
	# stamps are not read as the idle bake building nothing.
	var w0 := Time.get_ticks_msec()
	while city.bake_ahead != null and city.bake_ahead.stage != "idle" and Time.get_ticks_msec() - w0 < 150000:
		await get_tree().process_frame
		_put(home)
	print("KEPTBACK: the idle bake's stage %s after %d ms" % [str(city.bake_ahead.stage) if city.bake_ahead != null else "none", Time.get_ticks_msec() - w0])
	# On a quick machine the idle bake is through its last ring (STREAM.idle_rings) before the count begins, and there is
	# nothing left to count (2026-12-24, 00:00: ring 11, 122 squares done, 0 built in the 40 s). It gets MORE_RINGS further out:
	# this run emptied its folder at the start, so those squares have no file yet. --keptback-break=dry leaves it as it was.
	if city.bake_ahead != null and not OS.get_cmdline_user_args().has("--keptback-break=dry"):
		city.stream["idle_rings"] = float(city.stream.get("idle_rings", 0.0)) + MORE_RINGS if float(city.stream.get("idle_rings", 0.0)) > 0.0 else 0.0
	elif city.bake_ahead != null:
		city.stream["idle_rings"] = 1.0
	print("KEPTBACK: the count begins with the idle bake at ring %d of %d" % [city.bake_ahead._ring if city.bake_ahead != null else -1, int(city.stream.get("idle_rings", 0.0))])
	var live0 := _sum(city.bake_stats.get("live", {}))
	var idle0 := _sum(city.bake_stats.get("idle_live", {})) + int(city.bake_stats.get("idle_read", 0))
	var baked0 := int(city.bake_ahead.stats["idle_baked"]) if city.bake_ahead != null else 0
	var t1 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t1 < IDLE_S * 1000:
		await get_tree().process_frame
		_put(home)
	var live_up := _sum(city.bake_stats.get("live", {})) - live0
	var idle_up := _sum(city.bake_stats.get("idle_live", {})) + int(city.bake_stats.get("idle_read", 0)) - idle0
	var baked := (int(city.bake_ahead.stats["idle_baked"]) if city.bake_ahead != null else 0) - baked0
	if city.bake_ahead != null:
		print("KEPTBACK: the idle bake is at ring %d, square %d of it; %d done, %d being finished off, %d passed over; its own square %s" % [city.bake_ahead._ring, city.bake_ahead._ring_i, city.bake_ahead.done.size(), city.bake_ahead.saving.size(), city.bake_ahead.passed.size(), str(city.bake_ahead.mine)])
	print("KEPTBACK: standing %d s: the idle bake finished %d squares far off; the tally: built live for the player +%d, the idle bake's +%d" % [IDLE_S, baked, live_up, idle_up])
	print("KEPTBACK: the lag report's tally: %s" % main.lag_recorder.kept_city())
	if baked < 3:
		_end(false, "the idle bake finished only %d squares in %d s standing still: the tally was not tried" % [baked, IDLE_S])
		return
	if live_up > 0:
		_end(false, "standing still with everything near up, the lag report's squares built live rose by %d (the idle bake finished %d far off): its far squares are counted as the player's" % [live_up, baked])
		return
	city.stream["keep_mb"] = 2048.0
	var mem0 := int(city.stats.get("from_memory", 0))
	var near: Array = []
	for k in city.cells:
		if city.cells[k].get("root") != null and city._cell_gap(k, home) < 200.0:
			near.append(k)
	await _away_until_down(away, near)
	await _settle(home)
	var mem := int(city.stats.get("from_memory", 0)) - mem0
	var tally: String = main.lag_recorder.kept_city()
	print("KEPTBACK: memory pass: %d squares near the spawn, %d put back from memory; the tally: %s" % [near.size(), mem, tally])
	if mem < 10:
		_end(false, "with squares kept in memory, only %d of %d came back from it" % [mem, near.size()])
	elif not tally.contains("%d from memory" % int(city.stats.get("from_memory", 0))):
		_end(false, "the lag report's tally does not say the %d squares put back from memory" % int(city.stats.get("from_memory", 0)))
	else:
		_end(true, "")


func _sum(d: Dictionary) -> int:
	var n := 0
	for key in d:
		n += int(d[key])
	return n


## Away until nothing waits and every one of `squares` is taken down (or WAIT_CAP_MS).
func _away_until_down(away: Vector3, squares: Array) -> void:
	await _settle(away)
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < WAIT_CAP_MS and squares.any(func(k): return city.cells[k].get("root") != null or city.cells[k].has("building")):
		await get_tree().process_frame
		_put(away)


func _end(ok: bool, why: String) -> void:
	print("KEPTBACK: PASS" if ok else "KEPTBACK: FAIL: " + why)
	main.quit_quietly()


func _process(_d: float) -> void:
	if not _watching:
		return
	for k in city.cells:
		var b = city.cells[k].get("building")
		if b != null and b.has("file") and not _had.has(k):
			_had[k] = "file" if b["file"] != null else "none (stage %s)" % city.BUILD_PIECES[int(b["stage"])]


func _waiting() -> int:
	return city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()


func _put(at: Vector3) -> void:
	me.global_position = at
	if "velocity" in me:
		me.velocity = Vector3.ZERO


## Stands the player at `at` until nothing waits to be built for a second (or WAIT_CAP_MS).
func _settle(at: Vector3) -> void:
	_put(at)
	var t0 := Time.get_ticks_msec()
	var calm := 0
	city.refresh(false, true)
	while Time.get_ticks_msec() - t0 < WAIT_CAP_MS and calm < 60:
		await get_tree().process_frame
		_put(at)
		calm = calm + 1 if _waiting() == 0 and Time.get_ticks_msec() - t0 > 1000 else 0
	if calm < 60:
		print("KEPTBACK: still %d waiting after %.0f s" % [_waiting(), (Time.get_ticks_msec() - t0) / 1000.0])
