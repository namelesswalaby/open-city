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
##      (item 262: led by where play was slow longest, the player's square first, with the start of the
##      game on its own line holding a hitch forced 2 s after the grace, kept out of the worst moments)
##   L6 a made file (walaby's case: 20 slow seconds in one square, two 600 ms hitches in another, five
##      600 ms freezes at the start with 185 squares waiting, under an older header): Copy lag report
##      leads with the slow square, puts the freezes on the start line only, the hitches first among
##      the worst moments
##   L7 this run (headless, test switches) writes nothing to the player's user://logs/
##   L8 a row written on a guest whose link has closed asks nothing of the closed peer (item 275)
##   L9 under a 30 cap (each frame paced to 34 ms, the recorder told the cap is 30), a second the check
##      times at 28.5 fps or more writes no slow row (a warm-up skipped; hitches allowed, item 338), and the copy's first line names the cap (item 334: walaby's capped evening)
##   L10 a full day's file goes on in the day's next part, and the oldest file goes instead (item 334:
##      the morning's rows filled the day's file and the evening's play was dropped)
##   L11 a player's switches (none, --host, --solo, --join=, --name=) count as playing, a test's do not
##   L12 (item 346) a made file of an older version's slow square and this version's earlier session: with
##      this session smooth the report's second line is "This session: no slow places", and with this
##      session slow it lists only this session's square first; the older square is in no ranked list,
##      only the "Older versions" line
##   L18 a row written while the player's vehicle has already been put away is made, "on foot" (until 2026-12-23
##      it was a script error and the row was lost)
##   L19 a "heights" piece held 40 ms as it opens its kept file says so by part, and the city's work held 40 ms with no
##      piece done is named (until 2026-12-23 the one said only "heights 46" and the other nothing).
##      `--lagrec-break=parts` (neither named, as before): L19 FAILS.
##   L20 a frame held 90 ms by a script and one held 90 ms as it is drawn say which it was, with the pipelines made and
##      the walkers' map joined. `--lagrec-break=rest` (not said, as before): L20 FAILS.
## Ends LAGREC: PASS or FAIL (n). Made faults: `--lagrec-break` (nothing recorded: L2, L3, L5 FAIL),
## `--lagrec-break=tight` (every frame a hitch: L1 FAILS), `--lagrec-break=cost` (L4 FAILS),
## `--lagrec-break=places` (places ranked by their worst moment: L6 FAILS), `--lagrec-break=file`
## (a test run writes to the player's folder: L7 FAILS), `--lagrec-break=role` (the row asks
## is_server() anyway: L8 prints the ERROR the sweep fails it on), `--lagrec-break=cap` (a slow second
## is under low_fps, as before item 334: L9 FAILS), `--lagrec-break=roll` (a full file drops the rest of
## the day: L10 FAILS), `--lagrec-break=session` (every session and version ranked together, as before
## item 346: L12 FAILS), `--lagrec-break=steps` (the physics step is not split: L15 FAILS), `--lagrec-break=awake` ("bodies awake" off Godot's monitor, as before item 361: L13 FAILS).
##   L14 (item 397; its own run, `-- --host --lagrecaboard`, on the lines tool's map: the test city has no line) a row taken aboard a running train's car names the line ("aboard the <line> train") and a
##      speed within 1 km/h of the train's; one standing on a platform beside it says "on foot".
##      `--lagrec-break=aboard` (a rider is "on foot, 0 km/h", walaby's 28-minute ride): L14 FAILS.
##   L13 (item 361) the hitch row's "bodies awake" is the bodies moving (four fifths to all of the RigidBody3D awake
##      the check counts in the tree that frame, and more than none, the hitch row too), not Godot's monitor, which reads 0 under Jolt
##   L15 (the review of 2026-12-10) what a physics step is made of. Over the calm minute the recorder counts the
##      physics steps the check counts itself, at under 20 us a step of its own. The forced slow stretch
##      (L3, about 20 fps) is the game catching up: its row has 30 to 70 steps in the second and 2 or more
##      in one frame, up to Godot's limit. (One long frame alone is not caught up: the L2 hitch's frame runs
##      0 or 1 steps, Godot dropping the time, and which of the two is chance at a high frame rate; so its
##      row is asked only to say its steps, 0 to the limit, the most in a frame the same number.)
##      One physics step held 80 ms by this check's own _physics_process is a hitch row whose worst single
##      step is 78 ms or more, 75 or more of it scripts. Copy lag report says that step on the moment's
##      line. A made file (three hitches in one square with their steps, and one in another under the header
##      of before, with none) is said exactly: the place's medians, its worst step and its most steps in a
##      frame; the moment's own; nothing for the older row. `--lagrec-break=steps` (the step is not split,
##      as before): L15 FAILS.
##   L16 (item 422, walaby's 0.564 report, four hours on the train) the three lines that misled: a moment with no
##      square waiting or read and the block work's flag up (it is up every frame) does not blame the city
##      building squares, and one with squares waiting does; a "doing" said 10 s before a row is not in it, and
##      one said just now is; a square of the map's grid in no district is "the city", and after the calm
##      minute standing there the header's districts are not "no district seen". `--lagrec-break=said` (the
##      three as before): L16 FAILS.

const Vehicle := preload("res://core/vehicle.gd")
const CHECKS := 20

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
var _pace_usec := 0              # each frame is paced to this long while above 0 (a frame-rate cap, L9)
var _pace_next := 0
var _paced_frames := 0           # the frames paced, and the frame times between them (L9)
var _paced_usec := 0
var _paced_worst := 0
var _pace_sec_usec := 0          # the check's own seconds while paced (L9): their frame rates
var _pace_sec_frames := 0
var _pace_secs := []
var _own_steps := 0              # physics steps the check counted itself (L15)
var _step_hold := 0              # the next physics step is held this long, once, by this check's script (L15)


func run(m: Node) -> void:
	main = m
	process_priority = 1000
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var rec: Node = main.lag_recorder
	if OS.get_cmdline_user_args().has("--lagrecaboard"):     # (L14 alone: the test city has no line; this run has the lines tool's)
		await _wait(float(rec.conf["grace_secs"]) + 1.0)
		await _aboard(rec)
		# (quitting with the train beside the player still sounding left its train_roar and train_brake in use:
		# Godot's "resources still in use" ERROR line; they are stopped first)
		for a in get_tree().root.find_children("*", "AudioStreamPlayer3D", true, false):
			a.stop()
			a.stream = null
		await get_tree().create_timer(0.5).timeout
		_end(1)
		return
	var player_folder: bool = rec.folder != ""
	_check(not player_folder and not rec.player_run, "L7 a headless run with a test switch writes no file (folder '%s', a player's run %s)" % [rec.folder, rec.player_run])
	rec.folder = "user://lag_check_%d/" % int(main._port_arg)      # (its own files, outside the player's user://logs/: a run never fills his, nor reads another run's)
	var old := DirAccess.open(rec.folder)
	if old != null:
		for f in old.get_files():
			old.remove(f)
	await _wait(float(rec.conf["grace_secs"]) + 2.0)
	var rows_start: int = rec.rows
	_hold_once = 150                  # (a freeze at the start of the game: the start line's, not the worst moments')
	await _wait(0.5)
	var start_hitch: Dictionary = {}
	for r in rec.recent.slice(maxi(0, rec.recent.size() - (rec.rows - rows_start))):
		if r.get("kind") == "hitch" and float(r.get("frame_ms", 0)) > 140.0:
			start_hitch = r
	await _wait(5.5)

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
	var steps0: int = rec.steps_seen
	_own_steps = 0
	rec.step_usec = 0
	rec.step_timed = true
	_counting = true
	await _wait(60.0)
	_counting = false
	rec.step_timed = false
	var calm := [rec.steps_seen - steps0, _own_steps, rec.step_usec]      # (L15: the recorder's steps, the check's, the recorder's own time in them)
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
	# L13 (item 361): "bodies awake" is the bodies moving, not Godot's monitor, which reads 0 under Jolt.
	var moving := 0
	for b in get_tree().root.find_children("*", "RigidBody3D", true, false):
		if not (b as RigidBody3D).sleeping and not (b as RigidBody3D).freeze:
			moving += 1
	var said: int = int(rec._numbers()["bodies_awake"])      # (the same frame as the check's own count)
	var in_row := int(hitch.get("bodies_awake", -1))
	_check(moving > 0 and in_row > 0 and said >= moving * 4 / 5 and said <= moving, "L13 the recorder says %d bodies awake (the hitch row %d); the check counts %d RigidBody3D awake in the tree, the same frame (Godot's monitor reads %d)" % [said, in_row, moving, int(Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS))])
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
	var lines := copied.split("\n")
	var start_at := -1
	var worst_at := -1
	for i in lines.size():
		if lines[i].begins_with("Start of a game") and start_at < 0:
			start_at = i
		if lines[i].begins_with("The worst single moments") and worst_at < 0:
			worst_at = i
	var square: String = rec.square_of(slow) if not slow.is_empty() else "?"
	var led: bool = lines.size() > 2 and lines[1].begins_with("This session, where play was slow longest") and lines[2].contains(square)
	var start_ok: bool = not start_hitch.is_empty() and float(start_hitch.get("since_s", 99)) < float(rec.conf["start_secs"]) and float(hitch.get("since_s", 0)) >= float(rec.conf["start_secs"]) \
		and start_at > 1 and worst_at > start_at and copied.contains("freezes")
	_check(led and start_ok, "L5b the copy leads with the player's square %s (%s), the start line holds the hitch forced at %s s (%s; the later one at %s s)" % [square, led, start_hitch.get("since_s", "-"), start_ok, hitch.get("since_s", "-")])
	_check(in_file and btn is Button and copied.begins_with("Open City ") and copied.contains("moments kept") and copied.split("\n").size() >= 3 and copied.contains("Likely:") and not copied.contains("/Users/") and not body.contains("/Users/"),
		"L5 both rows in %s (%s), Copy lag report (%s; a moment %s, Likely %s, no folder %s %s): %s" % [path.get_file(), in_file, btn is Button, copied.split("\n").size() >= 3, copied.contains("Likely:"), not copied.contains("/Users/"), not body.contains("/Users/"), copied.substr(0, 1500)])

	# L8 (item 275): a row written on a guest whose host has gone. The recorder keeps running while the tree is
	# paused, so a hitch in a guest's quit_quietly wrote one, and asking is_server() of the closed peer printed
	# "ERROR: The multiplayer instance isn't currently active" (the sweep's `fail` pattern holds that line).
	# The recorder is given its own multiplayer with a guest's peer, closed, for the one frame of this.
	var api := SceneMultiplayer.new()
	var peer := ENetMultiplayerPeer.new()
	var made := peer.create_client("127.0.0.1", 9)      # (nothing answers: it stays a guest still connecting)
	api.multiplayer_peer = peer
	get_tree().set_multiplayer(api, rec.get_path())
	peer.close()
	var closed: bool = rec.multiplayer == api and peer.get_connection_status() == MultiplayerPeer.CONNECTION_DISCONNECTED
	var row: Dictionary = rec._row("hitch", 100.0, 10.0)
	get_tree().set_multiplayer(null, rec.get_path())
	_check(made == OK and closed and row.get("role") == "guest" and rec.multiplayer == multiplayer,
		"L8 a row on a guest whose link has closed (made %s, closed %s): role %s, and is_server() not asked of it (the sweep fails the run on the engine's error line)" % [error_string(made), closed, row.get("role")])
	# L18: the player's vehicle was put away with them in it. The row is still made, on foot.
	var me: Node3D = main.local_player()
	var was = me.vehicle
	me.vehicle = Vehicle.new()
	me.vehicle.free()
	var gone_row = rec._row("hitch", 100.0, 10.0)
	me.vehicle = was
	_check(gone_row is Dictionary and gone_row.get("in") == "on foot" and str(gone_row.get("net_in_bps", "")) != "",
		"L18 a row while the player's vehicle is one already put away: %s" % ("on '%s'" % gone_row.get("in") if gone_row is Dictionary else "no row"))
	await _steps(rec, hitch, slow, calm)
	await _capped(rec)
	_roll(rec)
	var players := [[], ["--host"], ["--solo"], ["--join=10.0.0.2"], ["--host", "--name=walaby"]]
	var tests := [["--host", "--lagrec"], ["--host", "--map=base:town"], ["--solo", "--autotest"]]
	var play_ok: bool = players.all(func(a): return main.plays_only(a)) and not tests.any(func(a): return main.plays_only(a))
	_check(play_ok, "L11 a player's switches %s count as playing, a test's %s do not (%s); the launcher's and the updater's --path are Godot's own, before --" % [players, tests, play_ok])
	_made_file(rec)
	_sessions(rec)
	_said(rec)
	_late(rec)
	_parts(rec)
	await _rest(rec)
	_end()


## L16 (item 422): the cause, the doing and the district, as walaby's four-hour report had them wrong.
func _said(rec: Node) -> void:
	var calm := {"frame_ms": 100.0, "physics_ms": 50.0, "process_ms": 5.0, "squares_waiting": 0, "squares_read": 0, "block_work": 1, "bodies_awake": 3, "usual": ""}
	var busy := calm.duplicate()
	busy["squares_waiting"] = 3
	var calm_says: String = rec.cause(calm)
	var busy_says: String = rec.cause(busy)
	var cause_ok := not calm_says.contains("building squares") and calm_says.contains("physics") and busy_says.contains("building squares")
	var dog = main.watchdog
	dog.doing = "the player put at (-63.0, 9.0, 30.0) by the host"
	dog.doing_usec -= 10000000
	var stale: Dictionary = rec._row("hitch", 100.0, 10.0)
	dog.doing = "the lag check's fresh doing"
	var fresh: Dictionary = rec._row("hitch", 100.0, 10.0)
	dog.doing = ""
	var doing_ok := str(stale.get("doing")) == "" and str(fresh.get("doing")).contains("fresh doing")
	var city = main.city
	var m: Dictionary = city.map
	var grid: Dictionary = m.get("grid", {})
	var legend: Dictionary = m.get("legend", {})
	var g0: Array = grid.get("origin", [0, 0])
	var rows: Array = grid.get("rows", [])
	var at := Vector3.INF
	for j in rows.size():
		var row := str(rows[j])
		for i in row.length():
			if at == Vector3.INF and legend.has(row[i]):
				at = Vector3((int(g0[0]) + i) * city.cell_size, 0.0, (int(g0[1]) + j) * city.cell_size)
	var named: String = rec.district_at(city, at) if at != Vector3.INF else "(the map has no grid)"
	var p: Node3D = main.local_player()
	var here: String = rec.district_at(city, p.global_position)
	var header: String = rec._district_words()
	var district_ok := at != Vector3.INF and named != "" and (here == "" or not header.begins_with("no district"))
	_check(cause_ok and doing_ok and district_ok, "L16 no square waiting: '%s'; 3 waiting: '%s' (%s); a doing 10 s old '%s', one just said '%s' (%s); a grid square at %s is '%s', the player at %s is '%s', the header says '%s' (%s)" % [calm_says, busy_says, cause_ok, stale.get("doing"), fresh.get("doing"), doing_ok, at, named, p.global_position.snapped(Vector3.ONE), here, header, district_ok])


## L17 (item 437): walaby's 0.593 hitch, a 614 ms step that was all scripts, was blamed on draw calls: the
## monitor's physics_ms is the frame before's, so the cause reads the row's own steps instead; and a hitch
## with nothing said names the city's block work of that frame.
func _late(rec: Node) -> void:
	var hitch := {"frame_ms": 631.0, "physics_ms": 8.0, "process_ms": 12.0, "draw_calls": 1227, "bodies_awake": 4, "squares_waiting": 0, "squares_read": 0,
		"steps": 2, "step_scripts_ms": 307.0, "step_engine_ms": 1.0, "step_worst_ms": 614.0, "step_worst_scripts_ms": 613.0, "usual": "draw_calls=600"}
	var says: String = rec.cause(hitch)
	var eng := hitch.duplicate()
	eng["step_scripts_ms"] = 1.0
	eng["step_engine_ms"] = 300.0
	var says_eng: String = rec.cause(eng)
	var city = main.city
	city.frame_log = ["house 30"]
	city.frame_logged = Engine.get_process_frames()
	main.watchdog.doing = ""
	var row: Dictionary = rec._row("hitch", 100.0, 10.0)
	var named := str(row.get("doing")).contains("house 30")
	city.frame_log = []
	city.frame_logged = -1
	_check(says.contains("physics scripts") and says_eng.contains("physics engine") and named,
		"L17 a 631 ms hitch whose steps were scripts: '%s'; engine: '%s'; an empty doing names the block work: '%s' (%s)" % [says, says_eng, row.get("doing"), named])


## L19 (walaby's 0.1.899 at Oxgate, 2102 ms in one "heights" piece and 509 ms with nothing named): a long heights
## piece says which part of it was long, and city work that is no piece is named too.
func _parts(rec: Node) -> void:
	var city = main.city
	var had_bake = city.bake
	var k := Vector2i.MAX
	for c: Vector2i in city.cells:
		if city.cell_at(c)["root"] == null and not city.cell_at(c).has("building") and not city._kept.has(c):
			k = c
			break
	main.watchdog.doing = ""
	city.bake = true
	city.fault_stall_ms = 40
	city.frame_logged = -1
	city._build_step(k, true)
	var heights := str(rec._row("hitch", 100.0, 10.0).get("doing"))
	city.frame_logged = -1
	city._worked_frame = -1
	city._rest_until = 0
	city._physics_process(0.0)
	var other := str(rec._row("hitch", 100.0, 10.0).get("doing"))
	city.fault_stall_ms = 0
	city.bake = had_bake
	city._drop_build(k)
	var got := RegEx.create_from_string("kept file opened (\\d+)").search(heights)
	var rest := RegEx.create_from_string("the city's other work (\\d+)").search(other)
	_check(got != null and int(got.get_string(1)) >= 40 and rest != null and int(rest.get_string(1)) >= 40,
		"L19 a kept file 40 ms slow to open: '%s'; the city's work 40 ms slow with no piece: '%s'" % [heights, other])


## L20 (2026-12-23, the mall on Windows: 404 and 2,438 ms with short steps): a long frame says where the time outside
## its steps went. A frame held 90 ms in a script, then one held 90 ms as it is drawn; the walkers' map joined again.
func _rest(rec: Node) -> void:
	var said: Array = []
	for held: String in ["scripts", "drawing"]:
		var slow := SlowFrame.new()
		slow.held = held
		slow.process_priority = 1000000                   # (after every other script of the frame)
		var region := NavigationServer3D.region_create()  # (a piece put on the walkers' map: it is joined up at the next step)
		add_child(slow)
		NavigationServer3D.region_set_map(region, main.get_world_3d().navigation_map)
		while not slow.done:
			await get_tree().process_frame
		slow.free()
		# (process_frame comes before any node's _process: the held frame is closed at the recorder's next one)
		rec._process(0.0)
		said.append(str(rec._row("hitch", 100.0, 10.0).get("frame_parts")))
		NavigationServer3D.free_rid(region)
	var ms := RegEx.create_from_string("put off (\\d+) ms, drawing (\\d+) ms \\(pipelines made: (\\d+) at once, (\\d+) ahead\\)")
	var a := ms.search(said[0])
	var b := ms.search(said[1])
	var line := str(rec.steps_words({"kind": "hitch", "steps": 0, "frame_parts": said[1]}))
	_check(a != null and int(a.get_string(1)) >= 85 and int(a.get_string(2)) < 60 and b != null and int(b.get_string(2)) >= 85 and int(b.get_string(1)) < 60 and line.contains(said[1]),
		"L20 a frame held 90 ms by a script: '%s'; as it is drawn: '%s'; the report's line: '%s'" % [said[0], said[1], line])


## One frame held 90 ms, by the last script in it or as it is drawn (L20). A run with no window draws nothing, so the
## renderer's two signals are given here by hand; with a window they come by themselves.
class SlowFrame extends Node:
	var held := ""
	var done := false

	func _process(_delta: float) -> void:
		if done:
			return
		done = true
		if held == "scripts":
			OS.delay_msec(90)
		if DisplayServer.get_name() != "headless":
			if held == "drawing":
				RenderingServer.frame_pre_draw.connect(func() -> void: OS.delay_msec(90), CONNECT_ONE_SHOT)
			return
		RenderingServer.frame_pre_draw.emit()
		if held == "drawing":
			OS.delay_msec(90)
		RenderingServer.frame_post_draw.emit()


## L15: what a physics step is made of, in the rows and in the report.
func _steps(rec: Node, hitch: Dictionary, slow: Dictionary, calm: Array) -> void:
	var counted: bool = int(calm[0]) > 600 and absi(int(calm[0]) - int(calm[1])) <= 1
	var own_us := float(calm[2]) / maxf(1.0, float(calm[0]))
	var most := Engine.max_physics_steps_per_frame
	var caught: bool = str(hitch.get("steps", "")) != "" and int(hitch.get("steps")) >= 0 and int(hitch.get("steps")) <= most and int(hitch.get("steps_most")) == int(hitch.get("steps")) \
		and str(slow.get("steps", "")) != "" and int(slow.get("steps")) >= 30 and int(slow.get("steps")) <= 70 and int(slow.get("steps_most")) >= 2 and int(slow.get("steps_most")) <= most
	# The recorder keeps hitch_rows_a_second rows of one second. On a busy machine the slow stretch just before had used them
	# up, and the held step got none (red on main, 2026-12-23): its second is let go by first.
	await _wait(1.2)
	var rows0: int = rec.rows
	_step_hold = 80
	await _wait(0.5)
	var held: Dictionary = {}
	for r in rec.recent.slice(maxi(0, rec.recent.size() - (rec.rows - rows0))):
		if r.get("kind") == "hitch" and float(r.get("step_worst_ms") if str(r.get("step_worst_ms", "")) != "" else 0.0) >= 78.0:
			held = r
	var split: bool = not held.is_empty() and float(held.get("step_worst_scripts_ms")) >= 75.0 and float(held.get("step_worst_scripts_ms")) <= float(held.get("step_worst_ms")) \
		and int(held.get("steps")) >= 1 and float(held.get("step_scripts_ms")) * int(held.get("steps")) >= 75.0 and float(held.get("step_engine_ms")) >= 0.0
	var said: String = rec.get_script().steps_words(held) if not held.is_empty() else ""
	var copied: String = rec.copy_text()
	var in_copy := false
	for l in copied.split("\n"):
		if not held.is_empty() and l.begins_with(str(held.get("time"))) and said.begins_with("Physics steps: %d in the frame" % int(held.get("steps"))) and l.ends_with(said):
			in_copy = true
	# The made file: exact words for known numbers, and none for a row of before.
	var cols: Array = rec.get_script().COLUMNS
	var folder := "user://lag_check_%d_steps/" % int(main._port_arg)
	DirAccess.make_dir_recursive_absolute(folder)
	for name in DirAccess.open(folder).get_files():
		DirAccess.open(folder).remove(name)
	var now_rows: Array = []
	var parts := [[2, 3.0, 1.0, 9.5, 8.0], [8, 9.0, 2.0, 97.5, 90.0], [5, 12.0, 4.0, 30.0, 21.0]]      # steps, scripts, engine, the worst step, its scripts
	for i in 3:
		now_rows.append({"time": "2026-12-10 06:0%d:00" % i, "kind": "hitch", "frame_ms": 100 + i * 50, "fps": 8, "x": 550, "z": 750, "since_s": 300 + i, "version": rec._version, "session": "fixture-steps",
			"steps": parts[i][0], "steps_most": parts[i][0], "step_scripts_ms": parts[i][1], "step_engine_ms": parts[i][2], "step_worst_ms": parts[i][3], "step_worst_scripts_ms": parts[i][4]})
	_lines_to(folder + "lag_2026-12-10.csv", cols, now_rows)
	_lines_to(folder + "lag_2026-12-09.csv", cols.slice(0, cols.find("steps")),      # (the header of before: no step columns)
		[{"time": "2026-12-09 23:00:00", "kind": "hitch", "frame_ms": 90, "fps": 11, "x": 2250, "z": 2250, "since_s": 400, "version": rec._version, "session": "fixture-steps"}])
	var was := [rec.folder, rec.session]
	rec.folder = folder
	rec.session = "fixture-steps"
	var text: PackedStringArray = rec.copy_text().split("\n")
	rec.folder = was[0]
	rec.session = was[1]
	for name in DirAccess.open(folder).get_files():
		DirAccess.open(folder).remove(name)
	var place_ok := false
	var moment_ok := false
	var before_ok := true
	for l in text:
		if l.contains("(500, 700)") and l.ends_with("Physics steps (3 moments): a step 9.0 ms scripts + 2.0 ms engine (medians), the worst single step 97.5 ms (90.0 scripts + 7.5 engine), the most in one frame 8."):
			place_ok = true
		if l.begins_with("2026-12-10 06:01:00") and l.ends_with("Physics steps: 8 in the frame, a step 9.0 ms scripts + 2.0 ms engine on average, the worst single step 97.5 ms (90.0 scripts + 7.5 engine)."):
			moment_ok = true
		if (l.contains("(2200, 2200)") or l.begins_with("2026-12-09 23:00:00")) and l.contains("Physics steps"):
			before_ok = false
	_check(counted and own_us < 20.0 and caught and split and in_copy and place_ok and moment_ok and before_ok,
		"L15 physics steps: over the calm minute the recorder counted %d, the check %d (%s; %.1f a second), at %.2f us a step of its own (under 20); the frame after the 150 ms hitch ran %s steps and the slow second %s, the most in one frame %s (30 to 70, and 2 to %d in a frame: %s); a step held 80 ms is a row whose worst step is %s ms, %s of it scripts, a step %s + %s ms on average over %s steps (%s); the copy says it on the moment's line %s ('%s'); the made file: the place's line %s, the moment's %s, nothing for the row of before %s:\n%s" % [
		calm[0], calm[1], counted, float(calm[0]) / 60.0, own_us, hitch.get("steps", "-"), slow.get("steps", "-"), slow.get("steps_most", "-"), most, caught, held.get("step_worst_ms", "-"), held.get("step_worst_scripts_ms", "-"),
		held.get("step_scripts_ms", "-"), held.get("step_engine_ms", "-"), held.get("steps", "-"), split, in_copy, said, place_ok, moment_ok, before_ok, "\n".join(text).substr(0, 1500)])


## L9 (item 334; its test remade by item 338): a second at 28.5 fps or more under a 30 cap writes no slow row.
## The check paces frames to 34 ms (29.4 fps), skips a warm-up, and times each second itself. A hitch of the machine
## (a loaded test machine has one now and then) is allowed: it is a hitch row, which is right. Only slow rows
## are asserted on: none may be written unless the check itself timed a second under the recorder's slow
## line (then one more, as the recorder's seconds do not start where the check's do).
func _capped(rec: Node) -> void:
	rec.cap_override = 30.0
	await _wait(0.3)
	_pace_next = 0
	_pace_secs = []
	_pace_usec = 34000                  # (29.4 fps: at 28.5 or more, and under a broken recorder's line of 30 every second)
	await _wait(1.5)                    # (warm-up: the recorder's second in hand began before the cap)
	var slow0: int = _kinds(rec, "slow")
	var hitch0: int = _kinds(rec, "hitch")
	_paced_frames = 0
	_paced_usec = 0
	_paced_worst = 0
	_pace_sec_usec = 0
	_pace_sec_frames = 0
	_pace_secs = []
	await _wait(5.0)
	_pace_usec = 0
	var fps := _paced_frames * 1000000.0 / maxf(1.0, _paced_usec)
	var slows: int = _kinds(rec, "slow") - slow0
	var hitches: int = _kinds(rec, "hitch") - hitch0
	var line: float = minf(float(rec.conf["low_fps"]), 30.0) * (1.0 - float(rec.conf["cap_slack"]))      # (the line under a 30 cap from the data, not rec.slow_below(): a broken recorder must not excuse itself)
	var steady := 0
	var under := 0
	for f in _pace_secs:
		if f >= 28.5:
			steady += 1
		if f < line:
			under += 1
	var allowed := 0 if under == 0 else under + 1
	var copied: String = rec.copy_text()
	var first := copied.split("\n")[0]
	rec.cap_override = -1.0
	var secs := ", ".join(_pace_secs.map(func(f): return "%.1f" % f))
	_check(_pace_secs.size() >= 4 and slows <= allowed and first.contains("cap 30 fps"),
		"L9 %d frames paced to a 30 cap after a warm-up: %.2f fps, seconds the check timed [%s] (%d at 28.5 or more; %d under the slow line %.1f); %d slow rows written (%d allowed); %d hitch rows (allowed), the worst frame %.1f ms; the copy's first line: %s" % [_paced_frames, fps, secs, steady, under, line, slows, allowed, hitches, _paced_worst / 1000.0, first])


## L10 (item 334): a full day's file goes on in the next part; the oldest files go.
func _roll(rec: Node) -> void:
	var folder := "user://lag_check_%d_roll/" % int(main._port_arg)
	var dir := DirAccess.open("user://")
	DirAccess.make_dir_recursive_absolute(folder)
	dir = DirAccess.open(folder)
	for name in dir.get_files():
		dir.remove(name)
	for d in ["2026-11-01", "2026-11-02", "2026-11-03"]:      # three older days, the oldest to go
		var f := FileAccess.open(folder + "lag_%s.csv" % d, FileAccess.WRITE)
		f.store_line("time,kind")
		f.close()
	var was := [rec.folder, rec.conf["file_bytes"], rec.conf["keep_files"], rec._today]
	rec.folder = folder
	rec.conf["file_bytes"] = 12000     # (a row is some 900 bytes with where its frame went: 30 rows make 2 or 3 parts, all kept)
	rec.conf["keep_files"] = 4
	rec._today = ""
	var rows0: int = rec.rows
	for i in 30:
		rec._write(rec._row("hitch", 70.0 + i, 14.0))
	var day := Time.get_date_string_from_system()
	var names: Array = Array(DirAccess.open(folder).get_files())
	names.sort()
	var lines := 0
	for name in names:
		if str(name).begins_with("lag_" + day):
			var f := FileAccess.open(folder + str(name), FileAccess.READ)
			lines += f.get_as_text().strip_edges().split("\n").size() - 1
	var newest_kept := false
	for r in rec.read_rows():
		if str(r.get("frame_ms")) == "99" or str(r.get("frame_ms")) == "99.0":
			newest_kept = true
	rec.folder = was[0]
	rec.conf["file_bytes"] = was[1]
	rec.conf["keep_files"] = was[2]
	rec._today = was[3]
	rec._part = 1
	var parts := names.filter(func(n): return str(n).begins_with("lag_" + day))
	var ok: bool = lines == 30 and parts.size() >= 2 and names.size() == 4 and not names.has("lag_2026-11-01.csv") and newest_kept and rec.rows - rows0 == 30
	_check(ok, "L10 30 rows into files of at most 12000 bytes: %d of them in today's %d parts, the kept files %s (4 kept, the oldest gone), the newest row read back %s" % [lines, parts.size(), names, newest_kept])
	dir = DirAccess.open(folder)
	for name in dir.get_files():
		dir.remove(name)


## L6: walaby's case, made: a slow stretch in one square must lead the copy, though another square's
## single hitches are worse and the start's freezes worse still.
func _made_file(rec: Node) -> void:
	var cols: Array = rec.get_script().COLUMNS
	var old_head: Array = cols.slice(0, cols.find("session"))       # (an older header, before session: the rows must still read)
	var folder := "user://lag_check_%d_made/" % int(main._port_arg)
	DirAccess.make_dir_recursive_absolute(folder)
	var f := FileAccess.open(folder + "lag_2026-12-08.csv", FileAccess.WRITE)
	f.store_line(",".join(old_head))
	var usual := "draw_calls=900;nodes=40000;lights=40;people_near=10"
	var made: Array = []
	for i in 20:      # the Green: 20 seconds at 15 fps, the lights doubled
		made.append({"time": "2026-12-08 09:%02d:%02d" % [10 + i / 6, (i % 6) * 10], "kind": "slow", "frame_ms": 66.7, "fps": 15, "x": 1210, "y": 30, "z": -410, "in": "on foot", "since_s": 300 + i, "draw_calls": 950, "nodes": 40100, "lights": 95, "people_near": 11, "squares_waiting": 0})
	for i in 2:       # elsewhere: two worse single hitches
		made.append({"time": "2026-12-08 09:30:0%d" % i, "kind": "hitch", "frame_ms": 600, "fps": 1.7, "x": 350, "y": 5, "z": 250, "in": "car_small", "since_s": 900 + i, "draw_calls": 900, "nodes": 40000, "lights": 40, "people_near": 10, "squares_waiting": 0})
	for i in 5:       # the start of a game: five freezes building the city
		made.append({"time": "2026-12-08 09:0%d:00" % i, "kind": "hitch", "frame_ms": 600 + i, "fps": 1.7, "x": 0, "y": 5, "z": 5, "in": "on foot", "since_s": 8 + i * 3, "draw_calls": 900, "nodes": 40000, "lights": 40, "people_near": 10, "squares_waiting": 185, "block_work": 1})
	for m in made:
		var line := PackedStringArray()
		for key in cols:
			var v = m.get(key, {"version": rec._version, "session": "made-earlier", "district": "", "role": "host", "map": "base:region", "usual": usual, "doing": ""}.get(key, "" if str(key).begins_with("step") or key == "frame_parts" else 0))
			line.append(str(v))
		f.store_line(",".join(line))
	f.close()
	var was: String = rec.folder
	rec.folder = folder
	var text: String = rec.copy_text()
	rec.folder = was
	var lines := text.split("\n")
	var start_at := -1
	var worst_at := -1
	for i in lines.size():
		if lines[i].begins_with("Start of a game") and start_at < 0:
			start_at = i
		if lines[i].begins_with("The worst single moments") and worst_at < 0:
			worst_at = i
	var p := -1
	for i in lines.size():
		if lines[i].begins_with("This version's earlier play") and p < 0:
			p = i
	var places_ok: bool = p > 0 and lines.size() > p + 2 and lines[p + 1].contains("base:region (1200, -500)") \
		and lines[p + 1].contains("20 slow seconds") and lines[p + 1].contains("15 fps") and lines[p + 1].contains("lights 95") and lines[p + 2].contains("(300, 200)")
	var start_ok: bool = start_at > p + 2 and lines[start_at].contains("5 freezes, the worst 604 ms") and lines[start_at].contains("185 squares waiting") and lines[start_at].contains("(0, 0)")
	var kept_apart := true
	for i in lines.size():
		if i != start_at and lines[i].contains("(0, 0)") or (i > worst_at and lines[i].contains("604")):
			kept_apart = false
	var worst_ok: bool = worst_at > start_at and worst_at + 1 < lines.size() and lines[worst_at + 1].contains("a 600 ms frame") and lines[worst_at + 1].contains("at 350, 250")
	_check(places_ok and start_ok and kept_apart and worst_ok, "L6 the made file: the slow square leads %s, the start line %s, the freezes kept apart %s, the hitches lead the worst %s: %s" % [places_ok, start_ok, kept_apart, worst_ok, text.substr(0, 1600)])
	var dir := DirAccess.open(folder)
	if dir != null:
		for name in dir.get_files():
			dir.remove(name)


## L12 (item 346): the report leads with this session, never with an older version's mended lag.
func _sessions(rec: Node) -> void:
	var cols: Array = rec.get_script().COLUMNS
	var folder := "user://lag_check_%d_sess/" % int(main._port_arg)
	DirAccess.make_dir_recursive_absolute(folder)
	var dir := DirAccess.open(folder)
	for name in dir.get_files():
		dir.remove(name)
	var old_rows: Array = []
	for i in 30:      # yesterday's bus ride, an older version (no session: written before item 346)
		old_rows.append({"time": "2026-12-08 03:%02d:00" % i, "kind": "slow", "frame_ms": 80, "fps": 12, "x": 1210, "z": -410, "since_s": 400 + i, "version": "0.300", "session": ""})
	for i in 3:       # this version's earlier session
		old_rows.append({"time": "2026-12-09 05:%02d:00" % i, "kind": "slow", "frame_ms": 70, "fps": 14, "x": 2250, "z": 2250, "since_s": 400 + i, "version": rec._version, "session": "earlier-one"})
	_lines_to(folder + "lag_2026-12-08.csv", cols, old_rows)
	var was := [rec.folder, rec.session, rec._worst_play_ms]
	rec.folder = folder
	rec.session = "fixture-now"
	rec._worst_play_ms = 41.6
	var smooth: PackedStringArray = rec.copy_text().split("\n")
	var now_rows: Array = []
	for i in 5:       # this session: slow in another square
		now_rows.append({"time": "2026-12-09 06:%02d:00" % i, "kind": "slow", "frame_ms": 60, "fps": 16, "x": 550, "z": 750, "since_s": 300 + i, "version": rec._version, "session": "fixture-now"})
	_lines_to(folder + "lag_2026-12-09.csv", cols, now_rows)
	var slow: PackedStringArray = rec.copy_text().split("\n")
	rec.folder = was[0]
	rec.session = was[1]
	rec._worst_play_ms = was[2]
	for name in DirAccess.open(folder).get_files():
		DirAccess.open(folder).remove(name)
	var ranked_old := func(lines: PackedStringArray) -> bool:      # the old square in a ranked line, or in any but the Older line
		for l in lines:
			if l.contains("(1200, -500)") and not l.begins_with("Older versions"):
				return true
		return false
	var smooth_ok: bool = smooth.size() > 2 and smooth[0].contains("this session") and smooth[1].begins_with("This session: no slow places, the worst frame 42 ms") \
		and not ranked_old.call(smooth) and "\n".join(smooth).contains("Older versions") and "\n".join(smooth).contains("(2200, 2200)")
	var slow_ok: bool = slow.size() > 3 and slow[1].begins_with("This session, where play was slow longest") and slow[2].contains("(500, 700)") \
		and slow[2].contains("5 slow seconds") and not slow[3].begins_with("  2.") and not ranked_old.call(slow)
	_check(smooth_ok and slow_ok, "L12 an older version's slow square and a smooth session: %s; then a slow session leads with its square only: %s:\n%s\n--\n%s" % [smooth_ok, slow_ok, "\n".join(smooth).substr(0, 900), "\n".join(slow).substr(0, 900)])


static func _lines_to(path: String, cols: Array, made: Array) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_line(",".join(cols))
	for m in made:
		var line := PackedStringArray()
		for key in cols:
			line.append(str(m.get(key, {"role": "host", "map": "base:region", "y": 5, "in": "on foot", "usual": "nodes=40000", "doing": "", "district": ""}.get(key, "" if str(key).begins_with("step") or key == "frame_parts" else 0))))
		f.store_line(",".join(line))
	f.close()


func _physics_process(_delta: float) -> void:
	_own_steps += 1
	if _step_hold > 0:
		OS.delay_msec(_step_hold)
		_step_hold = 0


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
	if _pace_usec > 0:
		if _pace_next > 0:
			_paced_frames += 1
			_paced_usec += gap
			_paced_worst = maxi(_paced_worst, gap)
			_pace_sec_usec += gap
			_pace_sec_frames += 1
			if _pace_sec_usec >= 1000000:
				_pace_secs.append(_pace_sec_frames * 1000000.0 / _pace_sec_usec)
				_pace_sec_usec = 0
				_pace_sec_frames = 0
		var t := Time.get_ticks_usec()
		_pace_next = (_pace_next if _pace_next > 0 else t) + _pace_usec
		if _pace_next < t:
			_pace_next = t + _pace_usec
		OS.delay_usec(_pace_next - t)
	elif _hold_once > 0:
		OS.delay_msec(_hold_once)
		_hold_once = 0
	elif _hold_ms > 0:
		OS.delay_msec(_hold_ms)


## L14 (item 397): a moment aboard a running train names its line and the train's speed; one on a platform is on foot.
## The player is put in the middle of a running car's inside and its shared `aboard` set (core/aboard.gd sets
## it so after "moment" standing there), still in the car's frame (velocity 0, as walaby's ride was), and a row
## taken that frame; then stood on the platform of the train's next stop, `aboard` cleared, and another taken.
func _aboard(rec: Node) -> void:
	var p: Node3D = main.local_player()
	var tr: Node = main.trains
	var car: Node3D = null
	var cs: Dictionary = {}
	var keep := p.global_position
	var t0 := Time.get_ticks_msec()
	while car == null and Time.get_ticks_msec() - t0 < 30000:
		# (a train in its tunnel is made only near the player: stand by a running one until its cars are made)
		for line: String in (tr.circuits if tr != null else {}):
			var near := false
			for n in int(tr.circuits[line]["n"]):
				var at: Dictionary = tr.train_at(line, n)
				if absf(float(at["v"])) > 8.0:
					p.global_position = tr.lines.place_at(line, at["x"]) + Vector3.UP
					near = true
					break
			if near:
				break
		for b in get_tree().get_nodes_in_group("walkable"):
			var st: Dictionary = tr.car_state(String(b.name)) if tr != null else {}
			if not st.is_empty() and absf(float(st["v"])) > 5.0:
				car = b
				cs = st
				break
		if car == null:
			await get_tree().physics_frame
	if car == null:
		var vs := []
		for line: String in (tr.circuits if tr != null else {}):
			for n in int(tr.circuits[line]["n"]):
				vs.append("%s/%d %.1f" % [line, n, float(tr.train_at(line, n)["v"])])
		_check(false, "L14 no train's car running over 18 km/h within 30 s (lines %s; trains %s; walkable %d)" % [tr.circuits.keys() if tr != null else [], vs, get_tree().get_nodes_in_group("walkable").size()])
		p.global_position = keep
		return
	var inside: AABB = car.get_meta("inside", AABB())
	p.global_position = car.global_transform * (inside.get_center() - Vector3(0, inside.size.y / 2.0 - 0.05, 0))
	p.set("velocity", Vector3.ZERO)
	p.set("aboard", String(car.name))
	var riding: Dictionary = rec._row("slow", 40.0, 25.0)
	var train_kmh := absf(float(tr.car_state(String(car.name))["v"])) * 3.6
	var stop: Dictionary = tr.next_stop(str(cs["line"]), int(cs["n"]))
	var plat: Transform3D = tr.platform_spot(str(cs["line"]), stop, 0) if not stop.is_empty() else Transform3D(Basis(), keep)
	p.set("aboard", "")
	p.global_position = plat.origin
	var standing: Dictionary = rec._row("slow", 40.0, 25.0)
	p.global_position = keep
	await _wait(5.0)               # (the squares by the train streamed in and out again before L9 times its seconds)
	var line_ok: bool = str(riding.get("in")) == "aboard the %s train" % cs["line"]
	var speed_ok: bool = absf(float(riding.get("speed_kmh", -100)) - train_kmh) <= 1.0
	var foot_ok: bool = standing.get("in") == "on foot" and not stop.is_empty()
	_check(line_ok and speed_ok and foot_ok, "L14 aboard %s (train %.1f km/h): the row says '%s, %s km/h' (line %s, speed %s); on %s's platform it says '%s' (%s)" % [car.name, train_kmh, riding.get("in"), riding.get("speed_kmh"), line_ok, speed_ok, stop.get("station", "-"), standing.get("in"), foot_ok])


static func _kinds(rec: Node, kind: String) -> int:
	return int(rec.counted_hitch) if kind == "hitch" else int(rec.counted_slow)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": lagrec, ", what)


func _end(expected := CHECKS) -> void:
	if checks != expected:
		failed += 1
		print("CHECK FAIL: lagrec, %d verdicts, %d expected" % [checks, expected])
	print("LAGREC: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit(1 if failed else 0)
