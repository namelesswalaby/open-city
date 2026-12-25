extends Node
## The lag recorder, always on (item 245; walaby, 2026-12-07: "there are pockets of lag that are hard
## to replicate"). Beside the stall watchdog (core/watchdog.gd, frames over 10 s), and as cheap.
##
## Each frame is timed from this node's _process to its next (first in the frame, as the watchdog).
##   - a frame over `frame_ms` (60) is a **hitch**: one row;
##   - a second whose average frame rate is under `low_fps` (30), over at least `min_frames` frames
##     (fewer is one long frame, which is a hitch), is a **slow** second: one row.
## A row goes to `user://logs/lag_<date>.csv`: the time, the version, host or guest, the map, where
## the player was and in what (on foot, the vehicle's kind, or "aboard the <line> train": item 397), its speed (of what carries them) and height, and what the
## game was doing: Godot's monitors (process and physics times, draw calls, objects, nodes, bodies
## awake, memory), the game's (people and cars near, squares waiting, block work and squares read
## from the bake that frame, lights), the network's bytes a second, and the watchdog's `doing`.
## "usual" holds the same numbers as they stood in calm play (sampled once a second while nothing
## lags), so a row says what rose. The newest `keep_files` files are kept, each at most `file_bytes`.
## The numbers are in mods/base/ui/lag.json.
##
## A full day's file is not the end of the day's rows (item 334: walaby's morning of capped-30 "slow"
## seconds filled 2026-12-08's file by 07:27, and his whole evening's play was dropped): the rows go on
## in the day's next part, lag_<date>_02.csv and on, and the oldest files go instead.
## A slow second is judged against the frame-rate cap when there is one (item 334): under
## min(low_fps, cap) times (1 - cap_slack), the cap being Engine.max_fps or the display's rate with
## vsync on, the lower. A cap Godot cannot see (vsync at half rate, a driver's limit) is why the slack
## is there too: a steady 29.5 to 30 fps under a 30 cap is not slow play. Copy lag report names the
## cap in its first line, and leaves out slow rows an older version wrote at the cap.
##
## "Copy lag report" on the pause card: copy_text(), cleaned as a bug report is (core/bug_report.gd).
## It leads with the places play was slow longest (item 262: the slow time summed by square of
## `cell_m`, as tools/lag_report.py does, with each place's minutes, frames a second and what rose),
## then the start of a game on its own line (the first `start_secs` after entering: freezes there are
## the city being built, and must not drown the rest), then the worst single moments after the start.
## tools/lag_report.py reads the files.
##
## The report leads with this session (item 346; walaby, 2026-12-09: "we need to fix that lag report",
## after three reports led by the same mended morning of 2026-12-08). Each row carries `session`, an id
## made when this game started, and `district`, where the player was. The header says how long this
## session has played, its version and its districts (counted once a second whether or not it lagged);
## then this session's slow places, its start and its worst moments, or one line "this session: no slow
## places, the worst frame N ms" when it was smooth; then this version's earlier sessions; then older
## versions (and rows from before item 346, which carry no session) as one summary line only, never in a
## ranked list, since what they show may be mended. No length limit: every place is listed.
##
## What a physics step is made of (the review of 2026-12-10: walaby's reports showed single steps of 21
## to 128 ms standing still, and the engine's monitor could not say of what). This node's
## _physics_process runs first in each step and its child "StepEnd" last, as tools/frame_marks.gd does,
## so a step is split into its **scripts** (every _physics_process, between the two) and its **engine**
## (the rest, up to the next step or to this node's _process: the physics engine moving bodies,
## navigation, calls put off to the end of the step, and code waiting on a timer or on physics_frame).
## What the engine hands back before the frame's first step is in neither. Each row carries, at the end:
## `steps` (physics steps run in the hitch's frame, or in the slow second), `steps_most` (the most in one
## frame of the moment: 2 and up is the game catching up, 4 is the limit, project.godot's since item 483), `step_scripts_ms` and
## `step_engine_ms` (the mean over the moment's steps), `step_worst_ms` (the longest single step) and
## `step_worst_scripts_ms` (the scripts' part of that step). The report says them at the end of a
## place's line and of a moment's line. A row from before this has none, and its lines say nothing.
##
## Where the rest of a long frame went (2026-12-23: 404 ms and 2,438 ms at Oxgate's mall on Windows, with short
## steps and 3 to 62 ms of block work, and nothing to say what the rest was). `frame_parts`, on a hitch: the
## frame's own scripts and what they put off (from this node's _process to the drawing), the drawing
## (RenderingServer's frame_pre_draw to frame_post_draw), the steps, and what is left (waiting for the display,
## the system). With them the pipelines the renderer made in the frame, those it drew with at once
## apart from those made ahead (Godot's PIPELINE_COMPILATIONS counters), and how often the
## walkers' map was joined up again (NavigationServer3D's count for the map, read once a frame: a function of ours handed
## to its map_changed outlived the scripts and stopped the program as it quit). A game with no window draws nothing:
## its scripts and drawing read 0 and their time is in what is left.
##
## Only a player's game writes to user://logs/ (item 262: the night's test runs most likely filled
## walaby's file): a run started headless, or with any switch besides those a player's game has
## (main.plays_only()), keeps its rows in memory, unless a check gives it a folder of its own.

const BugReport := preload("res://core/bug_report.gd")
const StepSystems := preload("res://tools/step_systems.gd")
const Baked := preload("res://core/baked.gd")
const SHIPPED := {"frame_ms": 60.0, "low_fps": 30.0, "min_frames": 5, "grace_secs": 5.0, "near_m": 80.0,
	"keep_files": 5, "file_bytes": 1000000, "hitch_rows_a_second": 4, "worst": 8, "rose": 1.5,
	"start_secs": 60.0, "cell_m": 100.0, "places": 0, "cap_slack": 0.1, "doing_secs": 5.0,
	"top_secs": 4.0, "top_every": 60.0, "top_keep": 90.0, "top_most": 6, "top_look_steps": 120}
const COLUMNS := ["time", "kind", "frame_ms", "fps", "version", "role", "map", "x", "y", "z", "in", "speed_kmh",
	"process_ms", "physics_ms", "draw_calls", "objects", "nodes", "bodies_awake", "people_near", "cars_near",
	"squares_waiting", "block_work", "squares_read", "lights", "memory_mb", "net_in_bps", "net_out_bps", "doing", "usual", "since_s", "session", "district", "kept_city",
	"steps", "steps_most", "step_scripts_ms", "step_engine_ms", "step_worst_ms", "step_worst_scripts_ms", "step_top", "frame_parts"]
## The last of them, what a physics step was made of: new columns go after these, never between.
const STEP_COLUMNS := ["steps", "steps_most", "step_scripts_ms", "step_engine_ms", "step_worst_ms", "step_worst_scripts_ms"]
## The groups whose bodies "bodies awake" counts (bodies_awake): every RigidBody3D the game moves is in one.
const AWAKE_GROUPS := ["vehicles", "npcs", "grabbable", "debris"]
## The numbers compared with their usual (calm-play) values.
const USUAL := ["process_ms", "physics_ms", "draw_calls", "objects", "nodes", "bodies_awake", "people_near", "cars_near", "squares_waiting", "lights", "memory_mb"]

var main: Node
const PLAYER_FOLDER := "user://logs/"
var folder := PLAYER_FOLDER      # where the files go; "" writes none (a test run; tools/lag_recorder.gd gives its runs a folder of their own)
var player_run := true           # a player's game (not headless, no test switch): only it writes to PLAYER_FOLDER
var break_places := false        # --lagrec-break=places: places ranked by their single worst moment (L6 must FAIL)
var fault_reasons_unsaid := false   # --bakefiles-fault=unsaid: kept_city names no refusal's reason (tools/bake_files.gd must FAIL)
var conf := SHIPPED.duplicate(true)
var off := false                 # --lagrec-break: nothing is recorded (tools/lag_recorder.gd must FAIL)
var rows := 0                    # rows written this run (tests)
var last_row: Dictionary = {}    # the newest row written (tests)
var counted_hitch := 0           # hitch rows written this run (tests)
var counted_slow := 0            # slow rows written this run (tests)
var recent: Array = []           # the newest 64 rows written (tests)
var row_usec := 0                # time spent making and writing rows, summed (tests: the cost a row)
var quiet_usec := 0              # this node's time in frames that wrote no row (tests: the cost of being on)
var quiet_frames := 0
var last_file := ""              # the file it went to
var last_copied := ""            # what copy_text() last gave (a headless clipboard keeps nothing)
var cost_usec := 0               # this node's own time, summed (tests: the cost a frame)
var cost_frames := 0
var cost_waste := false
var break_awake := false        # --lagrec-break=awake: "bodies awake" read off Godot's monitor, as before item 361 (L13 must FAIL)
var break_cap := false           # --lagrec-break=cap: a slow second is under low_fps, as before item 334 (L9 must FAIL)
var break_roll := false          # --lagrec-break=roll: a full day's file drops the rest of the day's rows (L10 must FAIL)
var cap_override := -1.0         # a check's cap (fps; 0 none); below 0 the real one is read
var break_aboard := false        # --lagrec-break=aboard: a rider is "on foot, 0 km/h", as before item 397 (L14 must FAIL)
var break_session := false       # --lagrec-break=session: the report mixes every session and version, as before item 346 (L12 must FAIL)
var break_steps := false         # --lagrec-break=steps: the physics step is not split, as before (L15 must FAIL)
var break_said := false          # --lagrec-break=said: the three misleading lines of walaby's 0.564 report, as before item 422 (L16 must FAIL)
var _city_squares: Dictionary = {}   # Vector2i -> true: the squares of the map's "grid", the city itself (item 422; made at the first ask)
var _city_map = null             # ...for this map
var steps_seen := 0              # physics steps counted this run (tests)
var step_usec := 0               # the physics half's own time, when a check asks for it (step_timed; tests)
var step_timed := false
var _st_open := false            # a physics step is in hand: begun, not yet closed by the next step or by _process
var _st_t0 := 0                  # usec it began
var _st_scripts := 0             # usec its scripts took (StepEnd writes it)
var _f := [0, 0, 0, 0, 0]        # the frame in hand: steps, usec of their scripts, usec of the whole steps, the longest step, that step's scripts
var _m := [0, 0, 0, 0, 0]        # the same, of the frame just measured (a hitch row's)
var _s := [0, 0, 0, 0, 0, 0]     # the same over the second being measured (a slow row's), and the most steps in one frame of it
var break_rest := false          # --lagrec-break=rest: what is outside the steps is not said, as before (L20 must FAIL)
var _draw_from := 0              # usec the drawing of the frame in hand began
var _r := [0, 0]                 # the frame in hand: usec of its scripts, usec of its drawing
var _pipes := [0, 0, 0]          # so far: pipelines made at once for a draw, made ahead, and the walkers' map joined
var _rest := [0, 0, 0, 0, 0, 0]  # the frame just measured: usec scripts, usec drawing, usec left over, maps joined, pipelines at once, ahead
var session := ""                # this game's id, on every row it writes (item 346)
var _played_usec := 0            # this session's time in a game
var _worst_play_ms := 0.0        # its worst frame after the start (start_secs)
var _districts: Dictionary = {}  # district -> seconds this session was in it
var _part := 1                   # the part of today's file being written (item 334)
var role_raw := false
var _last := 0                   # usec at the last frame's _process
var _since := 0                  # usec the game was entered (grace)
var _sec_usec := 0               # the second being measured: its time...
var _sec_frames := 0             # ...and its frames
var _sec_hitches := 0            # hitch rows written in it
var _usual: Dictionary = {}      # field -> its calm value (a slow average)
var _bake_seen := 0              # the bake's count of squares read, at the last frame
var _bake_step := 0              # ...how many were read in the frame just measured
var _net_in := 0                 # bytes a second, over the last whole second
var _net_out := 0
var _words: Array = []
var _version := ""
var _wrote_today := 0            # bytes in today's file
var _today := ""
## Item 483: what a step's scripts are made of, by script (item 464's tools/step_systems.gd). A slow second
## puts it in the tree for top_secs (no more than once in top_every); the words of the last such look go
## on every row written within top_keep seconds of it (`step_top`), and the report says them.
var step_top := ""               # the last look's words
var _top_at := 0                 # usec it ended
var _top_next := 0               # usec: no new look before this
var _top_until := 0
var _top_sys: Node = null
var looks := 0                   # looks finished this run (tests)
var break_top := false           # --lagrec-break=top: no look, as before item 483 (the shootout check must FAIL)


# Keep just the latest connection in memory, separate from the ranked play rows.
var _join_start := 0
var _join_last := 0
var _join_frames := 0
var _join_worst := 0
var _join_sample := 0
var _join_peak := -200.0
var _join_muted := false


func _begin_join() -> void:
	_join_start = Time.get_ticks_usec()
	_join_last = _join_start
	_join_frames = 0
	_join_worst = 0
	_join_sample = 0
	_join_peak = -200.0
	_join_muted = false


func _join_frame(now: int) -> void:
	_join_frames += 1
	_join_worst = maxi(_join_worst, now - _join_last)
	_join_last = now
	if now >= _join_sample:
		_join_sample = now + 100000
		_join_muted = _join_muted or AudioServer.is_bus_mute(0)
		_join_peak = maxf(_join_peak, maxf(AudioServer.get_bus_peak_volume_left_db(0, 0),
			AudioServer.get_bus_peak_volume_right_db(0, 0)))


func setup(m: Node) -> void:
	main = m
	multiplayer.connected_to_server.connect(_begin_join)
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = -999
	var data: Dictionary = Mods.data("ui").get("base:lag", {})
	for key in data:
		if conf.has(key):
			conf[key] = data[key]
	var args := OS.get_cmdline_user_args()
	off = args.has("--lagrec-break")
	if args.has("--lagrec-break=tight"):      # (a made fault: every frame a hitch, so calm play writes rows and L1 must FAIL)
		conf["frame_ms"] = 0.5
	cost_waste = args.has("--lagrec-break=cost")   # (a made fault: 0.3 ms wasted a frame, so L4 must FAIL)
	break_places = args.has("--lagrec-break=places")
	break_cap = args.has("--lagrec-break=cap")
	break_awake = args.has("--lagrec-break=awake")
	break_roll = args.has("--lagrec-break=roll")
	break_session = args.has("--lagrec-break=session")
	break_aboard = args.has("--lagrec-break=aboard")
	break_steps = args.has("--lagrec-break=steps")
	break_said = args.has("--lagrec-break=said")
	break_top = args.has("--lagrec-break=top")
	break_rest = args.has("--lagrec-break=rest")
	RenderingServer.frame_pre_draw.connect(_draw_begins)
	RenderingServer.frame_post_draw.connect(_draw_ends)
	process_physics_priority = -1000000      # (first in the step; StepEnd is last)
	var tail := StepEnd.new()
	tail.name = "StepEnd"
	tail.head = self
	tail.process_physics_priority = 1000000
	add_child(tail)
	set_physics_process(not break_steps)
	tail.set_physics_process(not break_steps)
	session = "%x-%04x" % [int(Time.get_unix_time_from_system()), randi() % 65536]
	player_run = DisplayServer.get_name() != "headless" and main.plays_only()
	if not player_run and not args.has("--lagrec-break=file"):    # (a made fault: a test run writes to the player's folder, so L7 must FAIL)
		folder = ""
	role_raw = args.has("--lagrec-break=role")     # (a made fault: a row asks is_server() of a closed peer, so L8 prints an ERROR)
	_words = BugReport.own_words()
	_version = str(ProjectSettings.get_setting("application/config/version", ""))
	_last = Time.get_ticks_usec()
	_prune()


## The last node of a physics step: the scripts' part of the step ends here.
class StepEnd extends Node:
	var head: Node

	func _physics_process(_delta: float) -> void:
		head._st_scripts = Time.get_ticks_usec() - head._st_t0


## First in a physics step: the step before is closed, this one begun.
func _physics_process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	_close_step(now)
	_st_t0 = now
	_st_scripts = 0
	_st_open = true
	if step_timed:
		step_usec += Time.get_ticks_usec() - now


## The step in hand ends (at the next step's start, or at the frame's _process): into the frame's sums.
func _close_step(now: int) -> void:
	if not _st_open:
		return
	_st_open = false
	var whole := now - _st_t0
	steps_seen += 1
	_f[0] += 1
	_f[1] += _st_scripts
	_f[2] += whole
	if whole > _f[3]:
		_f[3] = whole
		_f[4] = _st_scripts


func _draw_begins() -> void:
	_draw_from = Time.get_ticks_usec()
	_r[0] = _draw_from - _last


func _draw_ends() -> void:
	_r[1] = Time.get_ticks_usec() - _draw_from


func _exit_tree() -> void:
	if RenderingServer.frame_pre_draw.is_connected(_draw_begins):
		RenderingServer.frame_pre_draw.disconnect(_draw_begins)
		RenderingServer.frame_post_draw.disconnect(_draw_ends)


## The frame just ended, outside its steps (`gap` its whole length, `steps` its steps' time, usec).
func _close_rest(gap: int, steps: int) -> void:
	var at_once := int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW)) + int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_CANVAS))
	var ahead := int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH)) + int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE)) \
		+ int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION))
	_rest[0] = _r[0]; _rest[1] = _r[1]; _rest[2] = maxi(0, gap - steps - _r[0] - _r[1])
	var joined := 0
	if main is Node3D and (main as Node3D).is_inside_tree():
		joined = NavigationServer3D.map_get_iteration_id((main as Node3D).get_world_3d().navigation_map)
	_rest[3] = maxi(0, joined - _pipes[2])
	_rest[4] = at_once - _pipes[0]; _rest[5] = ahead - _pipes[1]
	_pipes[0] = at_once; _pipes[1] = ahead; _pipes[2] = joined
	_r[0] = 0; _r[1] = 0


## A long frame's parts in words, for its row and the report.
func rest_words(steps: int) -> String:
	if break_rest:
		return ""
	return "its scripts and what they put off %d ms, drawing %d ms (pipelines made: %d at once, %d ahead), physics steps %d ms, the rest (the display, the system) %d ms%s" % [
		roundi(_rest[0] / 1000.0), roundi(_rest[1] / 1000.0), _rest[4], _rest[5], roundi(steps / 1000.0), roundi(_rest[2] / 1000.0),
		"" if _rest[3] == 0 else "; the walkers' map was joined up again (%d)" % _rest[3]]


func _process(_delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	var gap := t0 - _last
	_last = t0
	_close_step(t0)
	_close_rest(gap, _f[2])
	var was := _m          # (the frame's steps are measured in every frame, in a game or not; the lists are swapped, none made)
	_m = _f
	_f = was
	_f[0] = 0; _f[1] = 0; _f[2] = 0; _f[3] = 0; _f[4] = 0
	if cost_waste:
		while Time.get_ticks_usec() - t0 < 300:
			pass
	if off or main == null or not main.get("in_game"):
		_since = 0
		return
	if _join_start > 0 and _join_last - _join_start < 5000000:
		_join_frame(t0)
	if _since == 0:
		_since = t0
		_sec_usec = 0
		_sec_frames = 0
		_s = [0, 0, 0, 0, 0, 0]
	var city = main.get("city")
	if city != null:
		var read: int = int(city.bake_stats.get("read", 0))
		_bake_step = read - _bake_seen
		_bake_seen = read
	if t0 - _since < int(float(conf["grace_secs"]) * 1000000.0):
		_after(t0)
		return
	var ms := gap / 1000.0
	var rows_before := rows
	_played_usec += gap
	if t0 - _since >= int(float(conf["start_secs"]) * 1000000.0):
		_worst_play_ms = maxf(_worst_play_ms, ms)
	_sec_usec += gap
	_sec_frames += 1
	_s[0] += _m[0]; _s[1] += _m[1]; _s[2] += _m[2]
	if _m[3] > _s[3]:
		_s[3] = _m[3]
		_s[4] = _m[4]
	_s[5] = maxi(_s[5], _m[0])
	if ms > float(conf["frame_ms"]) and _sec_hitches < int(conf["hitch_rows_a_second"]):
		_sec_hitches += 1
		_write(_row("hitch", ms, 1000.0 / ms))
	if _sec_usec >= 1000000:
		var fps := _sec_frames * 1000000.0 / _sec_usec
		var slow := fps < slow_below() and _sec_frames >= int(conf["min_frames"])
		_net_second()
		var where := district_now()
		if where != "":
			_districts[where] = int(_districts.get(where, 0)) + 1
		if slow:
			_write(_row("slow", _sec_usec / 1000.0 / _sec_frames, fps))
			_look_start(t0)
		elif _sec_hitches == 0:
			_sample_usual()
		_sec_usec = 0
		_sec_frames = 0
		_sec_hitches = 0
		_s = [0, 0, 0, 0, 0, 0]
	if _top_sys != null and t0 >= _top_until:
		_look_end(t0)
	if rows == rows_before:
		quiet_usec += Time.get_ticks_usec() - t0
		quiet_frames += 1
	else:
		row_usec += Time.get_ticks_usec() - t0
	_after(t0)


## Item 483: a slow second starts a look at what each script costs a step (none while one is on, or too soon after one).
func _look_start(now: int) -> void:
	if break_top or _top_sys != null or now < _top_next:
		return
	_top_sys = StepSystems.new()
	_top_sys.name = "StepSystems"
	_top_sys.look_steps = int(conf["top_look_steps"])
	add_child(_top_sys)
	_top_until = now + int(float(conf["top_secs"]) * 1000000.0)
	_top_next = now + int(float(conf["top_every"]) * 1000000.0)


func _look_end(now: int) -> void:
	if _top_sys.steps > 0:
		step_top = "%s (a mean step over %d steps; the number of each one's nodes in brackets)" % [_top_sys.top_words(int(conf["top_most"])), _top_sys.steps]
		_top_at = now
		looks += 1
	remove_child(_top_sys)
	_top_sys.free()
	_top_sys = null


## The frame-rate cap Godot knows of: Engine.max_fps, and the display's rate when vsync is on; the
## lower, or 0 when there is none.
func cap_fps() -> float:
	if cap_override >= 0.0:
		return cap_override
	var cap := float(Engine.max_fps) if Engine.max_fps > 0 else 0.0
	if DisplayServer.get_name() != "headless" and DisplayServer.window_get_vsync_mode() in [DisplayServer.VSYNC_ENABLED, DisplayServer.VSYNC_ADAPTIVE]:
		var hz := DisplayServer.screen_get_refresh_rate()
		if hz > 0.0:
			cap = hz if cap <= 0.0 else minf(cap, hz)
	return cap


## A second under this many frames a second is slow: low_fps, or the cap when it is lower, less the slack.
func slow_below() -> float:
	if break_cap:
		return float(conf["low_fps"])
	var cap := cap_fps()
	var top := float(conf["low_fps"]) if cap <= 0.0 else minf(float(conf["low_fps"]), cap)
	return top * (1.0 - float(conf["cap_slack"]))


func cap_words() -> String:
	var cap := cap_fps()
	var hz := DisplayServer.screen_get_refresh_rate() if DisplayServer.get_name() != "headless" else -1.0
	var vsync := DisplayServer.window_get_vsync_mode() != DisplayServer.VSYNC_DISABLED if DisplayServer.get_name() != "headless" else false
	return "cap %s (display %s, vsync %s, max_fps %d); a slow second is under %.1f fps" % [
		("%.0f fps" % cap) if cap > 0.0 else "none seen", ("%.0f Hz" % hz) if hz > 0.0 else "rate unknown", "on" if vsync else "off", Engine.max_fps, slow_below()]


func _part_path(day: String, part: int) -> String:
	return folder + ("lag_%s.csv" % day if part <= 1 else "lag_%s_%02d.csv" % [day, part])


func _after(t0: int) -> void:
	var now := Time.get_ticks_usec()
	cost_usec += now - t0
	cost_frames += 1


## The numbers of the moment, as one row.
func _row(kind: String, frame_ms: float, fps: float) -> Dictionary:
	var r := _numbers()
	r["time"] = Time.get_datetime_string_from_system(false, true)
	r["kind"] = kind
	r["frame_ms"] = snappedf(frame_ms, 0.1)
	r["fps"] = snappedf(fps, 0.1)
	r["version"] = _version
	# Item 275: this runs while the tree is paused, so on a guest quitting after its host left (main.quit_quietly)
	# a hitch wrote a row and is_server() on the closed peer printed "The multiplayer instance isn't currently active".
	var peer := multiplayer.multiplayer_peer
	var live := peer != null and (role_raw or peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED)
	r["role"] = "host" if live and multiplayer.is_server() else "guest"
	r["map"] = str(main.get("map_id")) if main.get("map_id") != null else ""
	var p: Node3D = main.local_player() if main.has_method("local_player") else null
	r["x"] = ""; r["y"] = ""; r["z"] = ""; r["in"] = ""; r["speed_kmh"] = ""
	if p != null:
		var at := p.global_position
		r["x"] = snappedf(at.x, 0.1); r["y"] = snappedf(at.y, 0.1); r["z"] = snappedf(at.z, 0.1)
		var v = p.get("vehicle")
		var vel := Vector3.ZERO
		if is_instance_valid(v) and v is RigidBody3D:      # (in this order: "is" of a vehicle put away with the player in it is a script error, and the row was lost)
			r["in"] = str(v.get("def_id")) if str(v.get("def_id")) != "" else "a vehicle"
			vel = (v as RigidBody3D).linear_velocity
		elif str(p.get("aboard")) != "" and not break_aboard:
			# Item 397: walaby's 28-minute ride was "on foot, 0.0 km/h" all the way: the player stands
			# still in the car while the car carries them. Name what carries them, and its speed.
			var ride := ride_of(str(p.get("aboard")), p)
			r["in"] = ride[0]
			r["speed_kmh"] = snappedf(float(ride[1]) * 3.6, 0.1)
		else:
			r["in"] = "on foot"
			if p is CharacterBody3D:
				vel = (p as CharacterBody3D).velocity
		if str(r["speed_kmh"]) == "":
			r["speed_kmh"] = snappedf(vel.length() * 3.6, 0.1)
	r["net_in_bps"] = _net_in
	r["net_out_bps"] = _net_out
	var dog = main.get("watchdog")
	r["doing"] = ""
	if dog != null and (break_said or Time.get_ticks_usec() - int(dog.get("doing_usec")) <= int(float(conf["doing_secs"]) * 1000000.0)):
		r["doing"] = str(dog.doing)      # (item 422: only what was said within doing_secs; the last thing said hours ago is not what the game was doing)
	# Nothing said: the city's block work of this frame or the last (this runs first in the frame), so a slow piece names itself.
	var city = main.get("city")
	if str(r["doing"]) == "" and city != null and city.get("frame_log") != null and int(city.frame_logged) >= Engine.get_process_frames() - 1 and not city.frame_log.is_empty():
		r["doing"] = "block work: " + ", ".join(city.frame_log)
	var usual := PackedStringArray()
	for key in USUAL:
		if _usual.has(key):
			usual.append("%s=%s" % [key, snappedf(float(_usual[key]), 0.01)])
	r["usual"] = ";".join(usual)
	r["since_s"] = snappedf((Time.get_ticks_usec() - _since) / 1000000.0, 0.1)
	r["session"] = session
	r["district"] = district_now()
	r["kept_city"] = kept_city()
	# What the physics steps were made of: the hitch's frame, or the slow second.
	var st: Array = _s if kind == "slow" else _m
	for key in STEP_COLUMNS:
		r[key] = ""
	if not break_steps:
		var n := maxi(1, int(st[0]))
		r["steps"] = int(st[0])
		r["steps_most"] = int(st[5]) if kind == "slow" else int(st[0])
		r["step_scripts_ms"] = snappedf(st[1] / 1000.0 / n, 0.01)
		r["step_engine_ms"] = snappedf((st[2] - st[1]) / 1000.0 / n, 0.01)
		r["step_worst_ms"] = snappedf(st[3] / 1000.0, 0.01)
		r["step_worst_scripts_ms"] = snappedf(st[4] / 1000.0, 0.01)
	r["step_top"] = step_top if step_top != "" and Time.get_ticks_usec() - _top_at <= int(float(conf["top_keep"]) * 1000000.0) else ""
	r["frame_parts"] = rest_words(int(_m[2])) if kind == "hitch" else ""
	return r


## What a row says of its physics steps, as a sentence; "" for a row written before they were split.
static func steps_words(r: Dictionary) -> String:
	if str(r.get("steps", "")) == "":
		return ""
	var hitch := str(r.get("kind")) == "hitch"
	var n := int(r.get("steps"))
	var parts := str(r.get("frame_parts", ""))
	parts = "" if parts == "" else " Where the frame went: %s." % parts
	if n <= 0:
		return "Physics steps: none in the %s.%s" % ["frame" if hitch else "second", parts]
	var worst := float(r.get("step_worst_ms", 0))
	var worst_scripts := float(r.get("step_worst_scripts_ms", 0))
	var top := str(r.get("step_top", ""))
	return "Physics steps: %d in the %s, a step %.1f ms scripts + %.1f ms engine on average, the worst single step %.1f ms (%.1f scripts + %.1f engine).%s%s" % [
		n, "frame" if hitch else "second (the most in one frame %d)" % int(r.get("steps_most", 0)),
		float(r.get("step_scripts_ms", 0)), float(r.get("step_engine_ms", 0)), worst, worst_scripts, worst - worst_scripts,
		"" if top == "" else " The scripts of a step, the dearest first: %s." % top, parts]


## The same over a place's rows: the medians of a step's two parts, the worst single step, the most steps in one frame.
static func steps_summary(rs: Array) -> String:
	var scripts: Array = []
	var engine: Array = []
	var worst := {}
	var most := 0
	for r in rs:
		if str(r.get("steps", "")) == "" or int(r.get("steps")) <= 0:
			continue
		scripts.append(float(r.get("step_scripts_ms", 0)))
		engine.append(float(r.get("step_engine_ms", 0)))
		most = maxi(most, int(r.get("steps_most", 0)))
		if worst.is_empty() or float(r.get("step_worst_ms", 0)) > float(worst.get("step_worst_ms", 0)):
			worst = r
	if scripts.is_empty():
		return ""
	var w := float(worst.get("step_worst_ms", 0))
	var ws := float(worst.get("step_worst_scripts_ms", 0))
	return "Physics steps (%d moments): a step %.1f ms scripts + %.1f ms engine (medians), the worst single step %.1f ms (%.1f scripts + %.1f engine), the most in one frame %d." % [
		scripts.size(), _median(scripts), _median(engine), w, ws, w - ws, most]


## Item 397: what a player aboard a walkable thing rides, and its speed in m/s: [words, speed].
## A train's car (core/trains.gd names it Train_<line>_<n>_<k>) is "aboard the <line> train" at its
## train's speed by the clock; anything else walkable (a houseboat) is "aboard <name>" at the speed
## core/aboard.gd last carried the player with.
func ride_of(body_name: String, p: Node) -> Array:
	var tr = main.get("trains")
	if tr != null and tr.has_method("car_state"):
		var cs: Dictionary = tr.car_state(body_name)
		if not cs.is_empty():
			return ["aboard the %s train" % cs["line"], absf(float(cs["v"]))]
	var st = p.get("_aboard_state")
	var v: Vector3 = st.get("v", Vector3.ZERO) if st is Dictionary else Vector3.ZERO
	return ["aboard %s" % body_name, v.length()]


## The district the player is in now, or "" (open country, or no city).
func district_now() -> String:
	var city = main.get("city") if main != null else null
	var p: Node3D = main.local_player() if main != null and main.has_method("local_player") else null
	if city == null or p == null:
		return ""
	return district_at(city, p.global_position)


## The district at a place, or "the city" on a square of the map's "grid" in no district (item 422: the
## region map's districts are the outlying towns alone, so four hours in town read "in no district seen"),
## or "" (open country).
func district_at(city, at: Vector3) -> String:
	var d := str(city.districts.at(at)) if city.get("districts") != null else ""
	if d != "" or break_said:
		return d
	var m = city.get("map")
	if not (m is Dictionary):
		return ""
	if not is_same(m, _city_map):
		_city_map = m
		_city_squares.clear()
		var grid: Dictionary = m.get("grid", {})
		var legend: Dictionary = m.get("legend", {})
		var g0: Array = grid.get("origin", [0, 0])
		var rows: Array = grid.get("rows", [])
		for j in rows.size():
			var row := str(rows[j])
			for i in row.length():
				if legend.has(row[i]):
					_city_squares[Vector2i(int(g0[0]) + i, int(g0[1]) + j)] = true
	var cell := float(city.get("cell_size")) if city.get("cell_size") != null else 100.0
	return "the city" if _city_squares.has(Vector2i(roundi(at.x / cell), roundi(at.z / cell))) else ""


## Godot's monitors and the game's counts, now (or as they stood for the frame just ended).
func _numbers() -> Dictionary:
	var r := {}
	r["process_ms"] = snappedf(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, 0.01)
	r["physics_ms"] = snappedf(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, 0.01)
	r["draw_calls"] = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	r["objects"] = int(Performance.get_monitor(Performance.OBJECT_COUNT))
	r["nodes"] = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	r["bodies_awake"] = int(Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS)) if break_awake else bodies_awake(get_tree())
	r["memory_mb"] = snappedf(Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0, 0.1)
	var p: Node3D = main.local_player() if main.has_method("local_player") else null
	var at: Vector3 = p.global_position if p != null else Vector3.INF
	r["people_near"] = _near("npcs", at)
	r["cars_near"] = _near("vehicles", at)
	r["lights"] = get_tree().get_node_count_in_group("street_lights") + get_tree().get_node_count_in_group("room_lights")
	var city = main.get("city")
	r["squares_waiting"] = 0
	r["block_work"] = 0
	r["squares_read"] = _bake_step
	if city != null:
		r["squares_waiting"] = city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()
		r["block_work"] = 1 if int(city._worked_frame) >= Engine.get_process_frames() - 1 else 0
	return r


## The bodies the physics engine is moving: cars, people, things that can be picked up and pieces
## (their groups), each a RigidBody3D neither asleep nor frozen. Counted here, not read off Godot's
## PHYSICS_3D_ACTIVE_OBJECTS (item 361): under Jolt that monitor reads 0 whatever moves (67 to 88 cars and
## people moving in the city, the monitor 0: tools/square_cost.gd, --squarecost-awake), and walaby's 0.526
## reports' "physics 40 to 138 ms with 0 bodies awake" were read as static solids being added.
static func bodies_awake(tree: SceneTree) -> int:
	var seen := {}                  # (a body in two groups, a person who can be picked up, counted once)
	for group in AWAKE_GROUPS:
		for node in tree.get_nodes_in_group(group):
			if node is RigidBody3D and not (node as RigidBody3D).sleeping and not (node as RigidBody3D).freeze:
				seen[node.get_instance_id()] = true
	return seen.size()


func _near(group: String, at: Vector3) -> int:
	if at == Vector3.INF:
		return 0
	var reach := float(conf["near_m"]) * float(conf["near_m"])
	var n := 0
	for node in get_tree().get_nodes_in_group(group):
		if node is Node3D and (node as Node3D).global_position.distance_squared_to(at) < reach:
			n += 1
	return n


## Calm play's numbers, once a second, as a slow average.
func _sample_usual() -> void:
	var r := _numbers()
	for key in USUAL:
		var v := float(r[key])
		_usual[key] = v if not _usual.has(key) else lerpf(float(_usual[key]), v, 0.2)


## The network's bytes over the second just ended (ENet's counts, taken and reset here only).
func _net_second() -> void:
	var peer := multiplayer.multiplayer_peer
	# Item 205: .host on a closed peer prints an ERROR (the guest after the host has gone), so ask its status first
	if peer is ENetMultiplayerPeer and peer.get_connection_status() != MultiplayerPeer.CONNECTION_DISCONNECTED and (peer as ENetMultiplayerPeer).host != null:
		var host := (peer as ENetMultiplayerPeer).host
		_net_in = int(host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA))
		_net_out = int(host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA))
	else:
		_net_in = 0
		_net_out = 0


static func _csv(value) -> String:
	var s := str(value)
	if s.contains(",") or s.contains("\"") or s.contains("\n"):
		s = "\"" + s.replace("\"", "\"\"").replace("\n", " ") + "\""
	return s


func _write(r: Dictionary) -> void:
	r["doing"] = BugReport.clean_text(str(r["doing"]), 160, _words, false)[0]
	last_row = r
	recent.append(r)
	if r["kind"] == "hitch":
		counted_hitch += 1
	else:
		counted_slow += 1
	if recent.size() > 64:
		recent.pop_front()
	rows += 1
	if folder == "":
		return
	var day := Time.get_date_string_from_system()
	if day != _today:
		_today = day
		_prune()
		_wrote_today = 0
		_part = 1
		while FileAccess.file_exists(_part_path(day, _part + 1)):      # (a later run the same day goes on in its newest part)
			_part += 1
	var path := _part_path(day, _part)
	DirAccess.make_dir_recursive_absolute(folder)
	var fresh := not FileAccess.file_exists(path)
	if not fresh and _wrote_today == 0:
		var r0 := FileAccess.open(path, FileAccess.READ)
		_wrote_today = int(r0.get_length()) if r0 != null else 0
	if _wrote_today >= int(conf["file_bytes"]):
		if break_roll:
			return
		_part += 1
		_wrote_today = 0
		path = _part_path(day, _part)
		fresh = not FileAccess.file_exists(path)
	var f := FileAccess.open(path, FileAccess.WRITE if fresh else FileAccess.READ_WRITE)
	if f == null:
		return
	f.seek_end()
	var line := PackedStringArray()
	if fresh:
		f.store_line(",".join(COLUMNS))
	for key in COLUMNS:
		line.append(_csv(r.get(key, "")))
	var text := ",".join(line)
	f.store_line(text)
	_wrote_today = int(f.get_length())
	f.close()
	last_file = path
	if fresh and _part > 1:
		_prune()


## The newest keep_files lag files are kept.
func _prune() -> void:
	if folder == "":
		return
	var dir := DirAccess.open(folder)
	if dir == null:
		return
	var olds: Array = Array(dir.get_files()).filter(func(n): return str(n).begins_with("lag_") and str(n).ends_with(".csv"))
	olds.sort()
	while olds.size() > int(conf["keep_files"]):
		dir.remove(str(olds.pop_front()))


## The rows of the kept files, newest file last (a run that writes no file: the newest rows it kept).
func read_rows() -> Array:
	var out: Array = []
	if folder == "":
		for r in recent:
			var c := {}
			for key in r:
				c[key] = str(r[key])
			out.append(c)
		return out
	var dir := DirAccess.open(folder)
	if dir == null:
		return out
	var names: Array = Array(dir.get_files()).filter(func(n): return str(n).begins_with("lag_") and str(n).ends_with(".csv"))
	names.sort()
	for name in names:
		var f := FileAccess.open(folder + str(name), FileAccess.READ)
		if f == null:
			continue
		var head := f.get_csv_line()
		while not f.eof_reached():
			var cells := f.get_csv_line()
			var keys: Array = Array(head)
			if cells.size() != head.size():
				if cells.size() <= head.size() or cells.size() > COLUMNS.size():
					continue
				keys = COLUMNS.slice(0, cells.size())      # (a row appended under an older header: before since_s, or before session)
			var r := {}
			for i in keys.size():
				r[keys[i]] = cells[i]
			out.append(r)
	return out


## The kept city this session so far (item 380): the squares finished from their kept files, and those
## built live and why ("no file", "stale", "file refused"). A row's block work and squares_read cannot
## say it: a square put back from its file does block work for several frames, and squares_read counts
## only the one frame its street was read in (walaby's 0.526 report read as "never from the bake").
func kept_city() -> String:
	# (fault_reasons_unsaid, --bakefiles-fault=unsaid: the line as before, naming no reason)
	var city = main.get("city") if main != null else null
	if city == null:
		return ""
	var live: Dictionary = city.bake_stats.get("live", {})
	var n := 0
	var whys := PackedStringArray()
	for why in live:
		n += int(live[why])
		whys.append("%s %d" % [why, live[why]])
	# Item 420: the squares put back from memory (STREAM.keep_mb), and the idle bake's apart: far off,
	# built while nobody moved, they are not the squares a player waited for.
	var idle: Dictionary = city.bake_stats.get("idle_live", {})
	var m := 0
	var idle_whys := PackedStringArray()
	for why in idle:
		m += int(idle[why])
		idle_whys.append("%s %d" % [why, idle[why]])
	var out := "%d squares from the kept file, %d from memory, %d built live%s" % [int(city.bake_stats.get("squares_read", 0)), int(city.stats.get("from_memory", 0)), n, (" (" + ", ".join(whys) + ")") if n > 0 else ""]
	if m > 0 or int(city.bake_stats.get("idle_read", 0)) > 0:
		out += "; the idle bake, far off: %d built%s, %d read" % [m, (" (" + ", ".join(idle_whys) + ")") if m > 0 else "", int(city.bake_stats.get("idle_read", 0))]
	# Why each refused file went, and why a piece was not kept: "file refused 108" alone named no cause,
	# and core/baked.gd prints only the first three of each. A file's own numbers, after " (", are left
	# off so that one reason is one entry.
	var files := {}
	for why: String in Baked.refused:
		var short := why.get_slice(" (", 0)
		files[short] = int(files.get(short, 0)) + int(Baked.refused[why])
	if not fault_reasons_unsaid:
		out += _reasons("files refused", files)
		out += _reasons("pieces not kept", city.bake_stats.get("refused", {}))
	return out


func _reasons(title: String, counts: Dictionary) -> String:
	var said := PackedStringArray()
	for why in counts:
		said.append("%s %d" % [why, int(counts[why])])
	return "" if said.is_empty() else "; %s: %s" % [title, ", ".join(said)]


## Was the city building squares in a row's moment: squares waiting, or read from the kept city (item 422).
## Not block_work alone: the block work runs every frame, with or without a square to build, so walaby's
## four-hour report blamed the city building squares "with 0 waiting" in every moment.
func city_building(r: Dictionary) -> bool:
	if break_said:
		return int(r.get("squares_read", 0)) > 0 or int(r.get("block_work", 0)) > 0
	return int(r.get("squares_waiting", 0)) > 0 or int(r.get("squares_read", 0)) > 0


## The likely cause of a row, by its numbers against their usual values.
func cause(r: Dictionary) -> String:
	var frame := float(r.get("frame_ms", 0))
	var bits := PackedStringArray()
	if city_building(r):
		bits.append("the city building squares (%s waiting%s)" % [r.get("squares_waiting", 0), (", this session " + str(r["kept_city"])) if str(r.get("kept_city", "")) != "" else ""])
	var physics := float(r.get("physics_ms", 0))
	var process := float(r.get("process_ms", 0))
	# A hitch's own steps, measured live in its frame: the monitor's physics_ms is the frame before's (item 437).
	if str(r.get("kind", "hitch")) == "hitch" and str(r.get("steps", "")) != "" and not break_steps:
		var n := int(r.get("steps", 0))
		var scripts_ms := n * float(r.get("step_scripts_ms", 0))
		var engine_ms := n * float(r.get("step_engine_ms", 0))
		if scripts_ms + engine_ms > frame * 0.4:
			if scripts_ms >= engine_ms:
				bits.append("physics scripts (%.0f ms over %d steps, the worst %.0f ms)" % [scripts_ms, n, float(r.get("step_worst_scripts_ms", 0))])
			else:
				bits.append("physics engine (%.0f ms over %d steps, %s bodies awake)" % [engine_ms, n, r.get("bodies_awake", 0)])
	elif physics > frame * 0.4:
		bits.append("physics (%.0f ms, %s bodies awake)" % [physics, r.get("bodies_awake", 0)])
	if process > frame * 0.4:
		bits.append("the game's scripts (%.0f ms)" % process)
	var usual := {}
	for pair in str(r.get("usual", "")).split(";", false):
		usual[pair.get_slice("=", 0)] = float(pair.get_slice("=", 1))
	var rose: Array = []
	for key in usual:
		var was: float = usual[key]
		var now := float(r.get(key, 0))
		if key != "process_ms" and key != "physics_ms" and was > 0.0 and now >= was * float(conf["rose"]) and now - was >= 2.0:
			rose.append([now / was, "%s %s (usually %s)" % [key.replace("_", " "), r.get(key), snappedf(was, 0.1)]])
	rose.sort_custom(func(a, b): return a[0] > b[0])
	for i in mini(2, rose.size()):
		bits.append(str(rose[i][1]))
	if bits.is_empty():
		return "nothing in the game's numbers rose: the machine, the disk or another program, most likely"
	return "; ".join(bits)


## Is a row from the start of a game (the first start_secs after entering)? Rows from before since_s
## was written (item 262) cannot say, and count as play.
func is_start(r: Dictionary) -> bool:
	var since := str(r.get("since_s", ""))
	return since != "" and float(since) < float(conf["start_secs"])


## The time a row stands for: a slow second is one second, a hitch its frame.
static func slow_secs(r: Dictionary) -> float:
	if str(r.get("kind")) == "hitch":
		return float(r.get("frame_ms", 0)) / 1000.0
	return 1.0


static func _median(values: Array) -> float:
	if values.is_empty():
		return 0.0
	var v := values.duplicate()
	v.sort()
	var n := v.size()
	return float(v[n / 2]) if n % 2 == 1 else (float(v[n / 2 - 1]) + float(v[n / 2])) / 2.0


## The square of cell_m a row fell in, as "(x, z)" by its south-west corner (as tools/lag_report.py).
func square_of(r: Dictionary) -> String:
	if str(r.get("x", "")) == "":
		return "not in the world"
	var cell := maxf(1.0, float(conf["cell_m"]))
	return "(%d, %d)" % [int(floorf(float(r.get("x")) / cell) * cell), int(floorf(float(r.get("z")) / cell) * cell)]


## The places play was slow longest, the longest first: each {map, square, secs, worst, hitches,
## slows, minutes, first, last, fps, ins, rose}. The rows given are play's, not the start's.
func places(rows: Array) -> Array:
	var groups := {}
	for r in rows:
		var key := "%s %s" % [r.get("map", ""), square_of(r)]
		if not groups.has(key):
			groups[key] = {"map": str(r.get("map", "")), "square": square_of(r), "rows": []}
		groups[key]["rows"].append(r)
	var out: Array = []
	for key in groups:
		var g: Dictionary = groups[key]
		var rs: Array = g["rows"]
		var secs := 0.0
		var worst := 0.0
		var minutes := {}
		var fps_sum := 0.0
		var slows := 0
		var ins := {}
		for r in rs:
			secs += slow_secs(r)
			worst = maxf(worst, _badness(r))
			minutes[str(r.get("time", "")).substr(0, 16)] = true
			if str(r.get("kind")) == "slow":
				fps_sum += float(r.get("fps", 0))
				slows += 1
			var what := str(r.get("in", ""))
			ins[what] = int(ins.get(what, 0)) + 1
		var mins: Array = minutes.keys()
		mins.sort()
		var in_list: Array = ins.keys()
		in_list.sort_custom(func(a, b): return ins[a] > ins[b])
		g["secs"] = secs
		g["worst"] = worst
		g["hitches"] = rs.size() - slows
		g["slows"] = slows
		g["minutes"] = mins.size()
		g["first"] = str(mins[0]) if not mins.is_empty() else ""
		g["last"] = str(mins[-1]) if not mins.is_empty() else ""
		g["fps"] = fps_sum / slows if slows > 0 else 0.0
		g["ins"] = in_list.slice(0, 2)
		g["rose"] = _rose(rs)
		g["steps"] = steps_summary(rs)
		g.erase("rows")
		out.append(g)
	if break_places:
		out.sort_custom(func(a, b): return a["worst"] > b["worst"])
	else:
		out.sort_custom(func(a, b): return a["secs"] > b["secs"])
	return out


## What rose over these rows: each number's median against the median of its usual, the most risen
## first (as tools/lag_report.py says it).
func _rose(rs: Array) -> String:
	var bits: Array = []
	for key in USUAL:
		var nows: Array = []
		var wases: Array = []
		for r in rs:
			for pair in str(r.get("usual", "")).split(";", false):
				if pair.get_slice("=", 0) == key:
					nows.append(float(r.get(key, 0)))
					wases.append(float(pair.get_slice("=", 1)))
		if nows.is_empty():
			continue
		var now := _median(nows)
		var was := _median(wases)
		if was > 0.0 and now >= was * float(conf["rose"]) and now - was >= 1.0:
			bits.append([now / was, "%s %s (usually %s)" % [key.replace("_", " "), snappedf(now, 0.1), snappedf(was, 0.1)]])
	bits.sort_custom(func(a, b): return a[0] > b[0])
	var out := PackedStringArray()
	for i in mini(3, bits.size()):
		out.append(str(bits[i][1]))
	return ", ".join(out) if not out.is_empty() else "nothing in the game's numbers"


## The start of a game, as one line, or "" when no row came from it.
func start_line(rows: Array) -> String:
	if rows.is_empty():
		return ""
	var freezes := 0
	var slows := 0
	var worst := 0.0
	var waiting := 0
	var building := 0
	var squares := {}
	for r in rows:
		if str(r.get("kind")) == "hitch":
			freezes += 1
			worst = maxf(worst, float(r.get("frame_ms", 0)))
		else:
			slows += 1
		waiting = maxi(waiting, int(r.get("squares_waiting", 0)))
		if city_building(r):
			building += 1
		squares["%s %s" % [r.get("map", ""), square_of(r)]] = true
	var where: Array = squares.keys()
	where.sort()
	return "Start of a game (the first %d s after entering, the first %d excluded from these totals): %d freezes, the worst %d ms; %d slow seconds; up to %d squares waiting, the city building squares in %d of %d; at %s." % [
		int(conf["start_secs"]), int(conf["grace_secs"]), freezes, int(worst), slows, waiting, building, rows.size(), ", ".join(where.slice(0, 3))]


## Copy lag report (item 346): the header (this session's length, version, districts), then this
## session, then this version's earlier sessions, then older versions as one line; cleaned, for the clipboard.
func copy_text() -> String:
	var all := read_rows()
	var at_cap := 0
	var floor_fps := float(conf["low_fps"]) * (1.0 - float(conf["cap_slack"]))
	if not break_cap:
		var kept: Array = []
		for r in all:
			if str(r.get("kind")) == "slow" and float(r.get("fps", 0)) >= floor_fps:
				at_cap += 1     # (written by a version before item 334: a second at the cap, not slow play)
			else:
				kept.append(r)
		all = kept
	var mine: Array = []
	var earlier: Array = []
	var older: Array = []
	for r in all:
		var id := str(r.get("session", ""))
		if break_session:
			mine.append(r)      # (the made fault: every row ranked together, as before item 346)
		elif id != "" and id == session:
			mine.append(r)
		elif id != "" and str(r.get("version", "")) == _version:
			earlier.append(r)
		else:
			older.append(r)      # (another version, or written before item 346 with no session: may be mended)
	var out := PackedStringArray()
	out.append(BugReport.clean_text("Open City %s lag report, %s UTC: this session %s of play, version %s, in %s; %d moments kept (hitches over %d ms and slow seconds): %d this session, %d earlier in %s, %d older; frame-rate %s%s" % [
		_version, Time.get_datetime_string_from_system(true, true), _length_words(_played_usec / 1000000.0), _version, _district_words(),
		all.size(), int(conf["frame_ms"]), mine.size(), earlier.size(), _version, older.size(), cap_words(),
		(""  if at_cap == 0 else "; %d seconds at %.0f fps or more left out (written by an older version: a capped frame rate is not slow)" % [at_cap, floor_fps])], 1200, _words, false)[0])
	if _join_frames > 0:
		var seconds := maxf(0.000001, (_join_last - _join_start) / 1000000.0)
		out.append("Guest join (first %.2f s): %d frames, %.1f fps, longest gap %.1f ms. Master sampled peak %.1f dB, mute seen %s, muted now %s, dummy audio %s." % [
			seconds, _join_frames, _join_frames / seconds, _join_worst / 1000.0, _join_peak,
			_join_muted, AudioServer.is_bus_mute(0), AudioServer.get_driver_name() == "Dummy"])
	if break_session:
		_section(out, mine, "", "", 0)
	else:
		_section(out, mine, "This session", "of this session", 0)
		if not earlier.is_empty():
			_section(out, earlier, "This version's earlier play (%s, before this session)" % _version, "of this version's earlier play", int(conf["worst"]))
		if not older.is_empty():
			var ranked := places(older.filter(func(r): return not is_start(r)))
			var top := ("the worst place %s %s (%.1f s slow, %s to %s)" % [ranked[0]["map"], ranked[0]["square"], ranked[0]["secs"], ranked[0]["first"], ranked[0]["last"]]) if not ranked.is_empty() else "all at the start of a game"
			var versions := {}
			for r in older:
				versions[str(r.get("version", "")) if str(r.get("session", "")) != "" else "before 0.516, no session"] = true
			out.append(BugReport.clean_text("Older versions (%s; left out above, as they may be mended): %d moments, %s." % [", ".join(versions.keys()), older.size(), top], 400, _words, false)[0])
	if all.is_empty():
		out.append("No lag written down: no frame over %d ms and no second under %.1f fps." % [int(conf["frame_ms"]), slow_below()])
	last_copied = "\n".join(out) + "\n"
	if DisplayServer.get_name() != "headless":
		DisplayServer.clipboard_set(last_copied)
	return last_copied


## One part of the report: its slow places (every one when `places` is 0), its start, its worst
## moments (every one when `most` is 0). `title` "" is the report before item 346 (the made fault).
func _section(out: PackedStringArray, rows: Array, title: String, of: String, most: int) -> void:
	var start: Array = []
	var play: Array = []
	for r in rows:
		if is_start(r):
			start.append(r)
		else:
			play.append(r)
	if play.is_empty() and title == "This session":
		out.append("This session: no slow places, the worst frame %d ms after the start." % int(roundf(_worst_play_ms)))
	var ranked := places(play)
	if not ranked.is_empty():
		out.append(("%s, where play was slow longest (squares of %d m, after the start):" % [title, int(conf["cell_m"])]) if title != "" else "Where play was slow longest (squares of %d m, after the start):" % int(conf["cell_m"]))
	var n_places := ranked.size() if int(conf["places"]) <= 0 else mini(int(conf["places"]), ranked.size())
	for i in n_places:
		var g: Dictionary = ranked[i]
		var span: String = g["first"] if g["minutes"] <= 1 else "%s to %s" % [g["first"], str(g["last"]).substr(11)]
		var fps: String = ("%.0f fps in its slow seconds" % g["fps"]) if g["slows"] > 0 else "no slow second"
		var line := "  %d. %s %s: %.1f s slow (%d slow seconds, %d hitches) over %d minute%s, %s; %s; in: %s. Rose: %s." % [
			i + 1, g["map"], g["square"], g["secs"], g["slows"], g["hitches"], g["minutes"], "" if g["minutes"] == 1 else "s", span, fps, ", ".join(g["ins"]), g["rose"]]
		if str(g["steps"]) != "":
			line += " " + str(g["steps"])
		out.append(BugReport.clean_text(line, 640, _words, false)[0])
	var head := start_line(start)
	if head != "":
		if title != "" and title != "This session":
			head = head.replace("Start of a game (", "Start of a game (%s; " % of.trim_prefix("of "))
		out.append(BugReport.clean_text(head, 400, _words, false)[0])
	play.sort_custom(func(a, b): return _badness(a) > _badness(b))
	if not play.is_empty():
		out.append("The worst single moments %s (after the start):" % of if of != "" else "The worst single moments (after the start):")
	var n_worst := play.size() if most <= 0 else mini(most, play.size())
	for i in n_worst:
		var r: Dictionary = play[i]
		var what := ("a %s ms frame" % r.get("frame_ms")) if r.get("kind") == "hitch" else ("a second at %s fps" % r.get("fps"))
		var place := "at %s, %s (height %s), %s, %s km/h" % [r.get("x"), r.get("z"), r.get("y"), r.get("in"), r.get("speed_kmh")] if str(r.get("x")) != "" else "not in the world"
		if str(r.get("district", "")) != "":
			place += ", in %s" % r.get("district")
		var line := "%s %s: %s %s, map %s. Likely: %s." % [r.get("time"), r.get("role"), what, place, r.get("map"), cause(r)]
		if str(r.get("doing", "")) != "":
			line += " Doing: %s." % r.get("doing")
		if steps_words(r) != "":
			line += " " + steps_words(r)
		out.append(BugReport.clean_text(line, 1100, _words, false)[0])


static func _length_words(secs: float) -> String:
	if secs < 60.0:
		return "%d s" % int(secs)
	if secs < 3600.0:
		return "%d min" % int(secs / 60.0)
	return "%d h %02d min" % [int(secs / 3600.0), int(fmod(secs, 3600.0) / 60.0)]


## The districts this session played in, the longest first, with their minutes.
func _district_words() -> String:
	if _districts.is_empty():
		return "no district seen (open country, or not yet a second in the world)"
	var ids: Array = _districts.keys()
	ids.sort_custom(func(a, b): return _districts[a] > _districts[b])
	return ", ".join(ids.map(func(d): return "%s %s" % [str(d).trim_prefix("base:"), _length_words(float(_districts[d]))]))


static func _badness(r: Dictionary) -> float:
	if str(r.get("kind")) == "hitch":
		return float(r.get("frame_ms", 0))
	return 1000.0 / maxf(1.0, float(r.get("fps", 30))) * 2.0   # (a slow second weighs as a hitch of twice its frame)
