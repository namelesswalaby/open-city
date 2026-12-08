extends Node
## Check: the lag recorder (core/lag_recorder.gd; item 245). The host alone:
##     godot --headless --path . -- --host --lagrec --port=N
##   L1 a minute of calm play (the player standing in the city) writes nothing
##   L2 a forced hitch (one frame held 150 ms) is a row: kind hitch, frame_ms over 140, with its
##      fields (version, host, map, place, on foot, speed, process and physics times, nodes,
##      objects, the usual values) and the `doing` cleaned of a folder
##   L3 a forced slow stretch (each frame held 45 ms for 2.5 s, about 20 fps, no frame a hitch) is a
##      row: kind slow, fps under 30
##   L4 the recorder's own cost over the calm minute is under 0.1 ms a frame
##   L5 both rows are in today's file under its header, and "Copy lag report" on the pause card gives
##      a cleaned summary naming the hitch, with no folder in it
## Ends LAGREC: PASS or FAIL (n). Made faults: `--lagrec-break` (nothing recorded: L2, L3, L5 FAIL),
## `--lagrec-break=tight` (every frame a hitch: L1 FAILS), `--lagrec-break=cost` (L4 FAILS).

const CHECKS := 5

var main: Node
var failed := 0
var checks := 0
var _hold_ms := 0                # each frame is held this long while above 0 (the slow stretch)
var _hold_once := 0              # the next frame is held this long, once (the hitch)
var _counting := false           # the check times frames itself (L1)
var _bound_ms := 60.0
var _low_fps := 30.0
var _min_frames := 5
var _last := 0
var _frames := 0
var _sure := 0                   # frames over 1.15 times the bound (each must be a row)
var _maybe := 0                  # frames over 0.85 times it (no more rows than these)
var _sec_usec := 0
var _sec_frames := 0
var _sure_slow := 0              # seconds under 0.8 times low_fps
var _maybe_slow := 0             # seconds under 1.2 times it


func run(m: Node) -> void:
	main = m
	process_priority = 1000
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var rec: Node = main.lag_recorder
	rec.folder = "user://logs/lag_check_%d/" % int(main._port_arg)      # (its own files: a run never fills the player's, nor reads another run's)
	var old := DirAccess.open(rec.folder)
	if old != null:
		for f in old.get_files():
			old.remove(f)
	await _wait(float(rec.conf["grace_secs"]) + 8.0)

	# L1 and L4: a calm minute. What is calm on a loaded test machine is not calm everywhere, so the
	# check also times every frame itself, and the rows must be the lag it saw: none when it saw none.
	var shipped: Dictionary = Mods.data("ui").get("base:lag", {})
	_bound_ms = float(shipped.get("frame_ms", 60))
	_low_fps = float(shipped.get("low_fps", 30))
	_min_frames = int(shipped.get("min_frames", 5))
	rec.conf["hitch_rows_a_second"] = 100000         # (every hitch a row, to be counted against the check's own)
	var rows0: int = rec.rows
	var hitch0 := _kinds(rec, "hitch")
	var slow0 := _kinds(rec, "slow")
	var cost0: int = rec.quiet_usec
	var frames0: int = rec.quiet_frames
	var row_cost0: int = rec.row_usec
	_counting = true
	await _wait(60.0)
	_counting = false
	rec.conf["hitch_rows_a_second"] = int(shipped.get("hitch_rows_a_second", 4))
	var hitches: int = rec.counted_hitch - hitch0
	var slows: int = rec.counted_slow - slow0
	var written: int = rec.rows - rows0
	var hitch_ok := hitches >= _sure and hitches <= _maybe
	var slow_ok := slows >= _sure_slow - 1 and slows <= _maybe_slow + 1
	_check(hitch_ok and slow_ok and (_maybe > 0 or _maybe_slow > 0 or written == 0),
		"L1 a minute of play: %d hitch rows for %d to %d frames the check timed over %.0f ms; %d slow rows for %d to %d slow seconds it timed (%d frames)" % [hitches, _sure, _maybe, _bound_ms, slows, _sure_slow, _maybe_slow, _frames])
	var frames: int = rec.quiet_frames - frames0
	var per_frame: float = (rec.quiet_usec - cost0) / maxf(1.0, frames)
	_check(frames > 600 and per_frame < 100.0, "L4 the recorder costs %.1f us a frame over %d frames that wrote nothing (under 100); a row costs %.1f ms" % [per_frame, frames, (rec.row_usec - row_cost0) / 1000.0 / maxf(1.0, written)])

	# L2: a forced hitch.
	main.watchdog.doing = "the lag check's hitch, near /Users/%s/Documents/x.gd" % "someone"
	var rows1: int = rec.rows
	_hold_once = 150
	await _wait(0.5)
	var hitch: Dictionary = {}
	for r in rec.recent.slice(maxi(0, rec.recent.size() - (rec.rows - rows1))):
		if r.get("kind") == "hitch" and float(r.get("frame_ms", 0)) > 140.0:
			hitch = r
	var fields: bool = not hitch.is_empty() and str(hitch.get("version")) != "" and hitch.get("role") == "host" and str(hitch.get("map")) != "" \
		and str(hitch.get("x")) != "" and hitch.get("in") == "on foot" and str(hitch.get("speed_kmh")) != "" and float(hitch.get("process_ms", -1)) >= 0.0 \
		and int(hitch.get("nodes", 0)) > 100 and int(hitch.get("objects", 0)) > 100 and str(hitch.get("usual")).contains("nodes=") \
		and str(hitch.get("doing")).contains("lag check") and not str(hitch.get("doing")).contains("/Users/")
	_check(fields, "L2 the forced hitch is a row with its fields: %s" % str(hitch).substr(0, 700))
	main.watchdog.doing = ""

	# L3: a forced slow stretch.
	var rows2: int = rec.rows
	_hold_ms = 30
	await _wait(2.5)
	_hold_ms = 0
	await _wait(0.3)
	var slow: Dictionary = {}
	for r in rec.recent.slice(maxi(0, rec.recent.size() - (rec.rows - rows2))):
		if r.get("kind") == "slow" and float(r.get("fps", 99)) < 30.0 and float(r.get("fps", 0)) > 5.0:
			slow = r
	_check(not slow.is_empty(), "L3 the forced slow stretch is a row: %s fps (%d rows)" % [slow.get("fps", "-"), rec.rows - rows2])

	# L5: the file and Copy lag report.
	var path: String = rec.last_file
	var body := FileAccess.get_file_as_string(path) if path != "" else ""
	var in_file: bool = body.begins_with("time,kind,frame_ms") and not hitch.is_empty() and body.contains(str(hitch.get("time"))) and not slow.is_empty() and body.contains(str(slow.get("time")) + ",slow")
	var btn: Node = main.options_panel.find_child("CopyLag", true, false)
	rec.last_copied = ""
	if btn is Button:
		(btn as Button).pressed.emit()
	var copied: String = rec.last_copied
	_check(in_file and btn is Button and copied.begins_with("Open City ") and copied.contains("moments kept") and copied.split("\n").size() >= 3 and copied.contains("Likely:") and not copied.contains("/Users/") and not body.contains("/Users/"),
		"L5 both rows in %s (%s), Copy lag report (%s; a moment %s, Likely %s, no folder %s %s): %s" % [path.get_file(), in_file, btn is Button, copied.split("\n").size() >= 3, copied.contains("Likely:"), not copied.contains("/Users/"), not body.contains("/Users/"), copied.substr(0, 1500)])
	_end()


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	var gap := now - _last
	_last = now
	if _counting and gap < 5000000:
		_frames += 1
		if gap > _bound_ms * 1150.0:
			_sure += 1
		if gap > _bound_ms * 850.0:
			_maybe += 1
		_sec_usec += gap
		_sec_frames += 1
		if _sec_usec >= 1000000:
			var fps := _sec_frames * 1000000.0 / _sec_usec
			if _sec_frames >= _min_frames and fps < _low_fps * 0.8:
				_sure_slow += 1
			if _sec_frames >= _min_frames - 1 and fps < _low_fps * 1.2:
				_maybe_slow += 1
			_sec_usec = 0
			_sec_frames = 0
	if _hold_once > 0:
		OS.delay_msec(_hold_once)
		_hold_once = 0
	elif _hold_ms > 0:
		OS.delay_msec(_hold_ms)


static func _kinds(rec: Node, kind: String) -> int:
	return int(rec.counted_hitch) if kind == "hitch" else int(rec.counted_slow)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": lagrec, ", what)


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: lagrec, %d verdicts, %d expected" % [checks, CHECKS])
	print("LAGREC: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit(1 if failed else 0)
