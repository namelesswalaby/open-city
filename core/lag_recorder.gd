extends Node
## The lag recorder, always on (item 245; walaby, 2026-12-07: "there are pockets of lag that are hard
## to replicate"). Beside the stall watchdog (core/watchdog.gd, frames over 10 s), and as cheap.
##
## Each frame is timed from this node's _process to its next (first in the frame, as the watchdog).
##   - a frame over `frame_ms` (60) is a **hitch**: one row;
##   - a second whose average frame rate is under `low_fps` (30), over at least `min_frames` frames
##     (fewer is one long frame, which is a hitch), is a **slow** second: one row.
## A row goes to `user://logs/lag_<date>.csv`: the time, the version, host or guest, the map, where
## the player was and in what (on foot or the vehicle's kind), its speed and height, and what the
## game was doing: Godot's monitors (process and physics times, draw calls, objects, nodes, bodies
## awake, memory), the game's (people and cars near, squares waiting, block work and squares read
## from the bake that frame, lights), the network's bytes a second, and the watchdog's `doing`.
## "usual" holds the same numbers as they stood in calm play (sampled once a second while nothing
## lags), so a row says what rose. The newest `keep_files` files are kept, each at most `file_bytes`.
## The numbers are in mods/base/ui/lag.json.
##
## "Copy lag report" on the pause card: copy_text(), the worst moments with their likely cause,
## cleaned as a bug report is (core/bug_report.gd). tools/lag_report.py reads the files.

const BugReport := preload("res://core/bug_report.gd")
const SHIPPED := {"frame_ms": 60.0, "low_fps": 30.0, "min_frames": 5, "grace_secs": 5.0, "near_m": 80.0,
	"keep_files": 5, "file_bytes": 1000000, "hitch_rows_a_second": 4, "worst": 8, "rose": 1.5}
const COLUMNS := ["time", "kind", "frame_ms", "fps", "version", "role", "map", "x", "y", "z", "in", "speed_kmh",
	"process_ms", "physics_ms", "draw_calls", "objects", "nodes", "bodies_awake", "people_near", "cars_near",
	"squares_waiting", "block_work", "squares_read", "lights", "memory_mb", "net_in_bps", "net_out_bps", "doing", "usual"]
## The numbers compared with their usual (calm-play) values.
const USUAL := ["process_ms", "physics_ms", "draw_calls", "objects", "nodes", "bodies_awake", "people_near", "cars_near", "squares_waiting", "lights", "memory_mb"]

var main: Node
var folder := "user://logs/"     # where the files go (tools/lag_recorder.gd gives its runs a folder of their own)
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


func setup(m: Node) -> void:
	main = m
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
	_words = BugReport.own_words()
	_version = str(ProjectSettings.get_setting("application/config/version", ""))
	_last = Time.get_ticks_usec()
	_prune()


func _process(_delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	var gap := t0 - _last
	_last = t0
	if cost_waste:
		while Time.get_ticks_usec() - t0 < 300:
			pass
	if off or main == null or not main.get("in_game"):
		_since = 0
		return
	if _since == 0:
		_since = t0
		_sec_usec = 0
		_sec_frames = 0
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
	_sec_usec += gap
	_sec_frames += 1
	if ms > float(conf["frame_ms"]) and _sec_hitches < int(conf["hitch_rows_a_second"]):
		_sec_hitches += 1
		_write(_row("hitch", ms, 1000.0 / ms))
	if _sec_usec >= 1000000:
		var fps := _sec_frames * 1000000.0 / _sec_usec
		var slow := fps < float(conf["low_fps"]) and _sec_frames >= int(conf["min_frames"])
		_net_second()
		if slow:
			_write(_row("slow", _sec_usec / 1000.0 / _sec_frames, fps))
		elif _sec_hitches == 0:
			_sample_usual()
		_sec_usec = 0
		_sec_frames = 0
		_sec_hitches = 0
	if rows == rows_before:
		quiet_usec += Time.get_ticks_usec() - t0
		quiet_frames += 1
	else:
		row_usec += Time.get_ticks_usec() - t0
	_after(t0)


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
	r["role"] = "host" if multiplayer.multiplayer_peer != null and multiplayer.is_server() else "guest"
	r["map"] = str(main.get("map_id")) if main.get("map_id") != null else ""
	var p: Node3D = main.local_player() if main.has_method("local_player") else null
	r["x"] = ""; r["y"] = ""; r["z"] = ""; r["in"] = ""; r["speed_kmh"] = ""
	if p != null:
		var at := p.global_position
		r["x"] = snappedf(at.x, 0.1); r["y"] = snappedf(at.y, 0.1); r["z"] = snappedf(at.z, 0.1)
		var v = p.get("vehicle")
		var vel := Vector3.ZERO
		if v is RigidBody3D and is_instance_valid(v):
			r["in"] = str(v.get("def_id")) if str(v.get("def_id")) != "" else "a vehicle"
			vel = (v as RigidBody3D).linear_velocity
		else:
			r["in"] = "on foot"
			if p is CharacterBody3D:
				vel = (p as CharacterBody3D).velocity
		r["speed_kmh"] = snappedf(vel.length() * 3.6, 0.1)
	r["net_in_bps"] = _net_in
	r["net_out_bps"] = _net_out
	var dog = main.get("watchdog")
	r["doing"] = str(dog.doing) if dog != null else ""
	var usual := PackedStringArray()
	for key in USUAL:
		if _usual.has(key):
			usual.append("%s=%s" % [key, snappedf(float(_usual[key]), 0.01)])
	r["usual"] = ";".join(usual)
	return r


## Godot's monitors and the game's counts, now (or as they stood for the frame just ended).
func _numbers() -> Dictionary:
	var r := {}
	r["process_ms"] = snappedf(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, 0.01)
	r["physics_ms"] = snappedf(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, 0.01)
	r["draw_calls"] = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	r["objects"] = int(Performance.get_monitor(Performance.OBJECT_COUNT))
	r["nodes"] = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	r["bodies_awake"] = int(Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS))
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
	var day := Time.get_date_string_from_system()
	if day != _today:
		_today = day
		_prune()
		_wrote_today = 0
	var path := folder + "lag_%s.csv" % day
	DirAccess.make_dir_recursive_absolute(folder)
	var fresh := not FileAccess.file_exists(path)
	if not fresh and _wrote_today == 0:
		var r0 := FileAccess.open(path, FileAccess.READ)
		_wrote_today = int(r0.get_length()) if r0 != null else 0
	if _wrote_today >= int(conf["file_bytes"]):
		return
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


## The newest keep_files lag files are kept.
func _prune() -> void:
	var dir := DirAccess.open(folder)
	if dir == null:
		return
	var olds: Array = Array(dir.get_files()).filter(func(n): return str(n).begins_with("lag_") and str(n).ends_with(".csv"))
	olds.sort()
	while olds.size() > int(conf["keep_files"]):
		dir.remove(str(olds.pop_front()))


## The rows of the kept files, newest file last.
func read_rows() -> Array:
	var out: Array = []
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
			if cells.size() != head.size():
				continue
			var r := {}
			for i in head.size():
				r[head[i]] = cells[i]
			out.append(r)
	return out


## The likely cause of a row, by its numbers against their usual values.
func cause(r: Dictionary) -> String:
	var frame := float(r.get("frame_ms", 0))
	var bits := PackedStringArray()
	if int(r.get("squares_read", 0)) > 0 or int(r.get("block_work", 0)) > 0:
		bits.append("the city building squares (%s read from the bake, %s waiting)" % [r.get("squares_read", 0), r.get("squares_waiting", 0)])
	var physics := float(r.get("physics_ms", 0))
	var process := float(r.get("process_ms", 0))
	if physics > frame * 0.4:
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


## Copy lag report: the worst moments, cleaned, for the clipboard.
func copy_text() -> String:
	var all := read_rows()
	var out := PackedStringArray()
	out.append("Open City %s lag report, %s UTC: %d moments kept (hitches over %d ms, seconds under %d fps)" % [_version, Time.get_datetime_string_from_system(true, true), all.size(), int(conf["frame_ms"]), int(conf["low_fps"])])
	all.sort_custom(func(a, b): return _badness(a) > _badness(b))
	for i in mini(int(conf["worst"]), all.size()):
		var r: Dictionary = all[i]
		var what := ("a %s ms frame" % r.get("frame_ms")) if r.get("kind") == "hitch" else ("a second at %s fps" % r.get("fps"))
		var place := "at %s, %s (height %s), %s, %s km/h" % [r.get("x"), r.get("z"), r.get("y"), r.get("in"), r.get("speed_kmh")] if str(r.get("x")) != "" else "not in the world"
		var line := "%s %s: %s %s, map %s. Likely: %s." % [r.get("time"), r.get("role"), what, place, r.get("map"), cause(r)]
		if str(r.get("doing", "")) != "":
			line += " Doing: %s." % r.get("doing")
		out.append(BugReport.clean_text(line, 400, _words, false)[0])
	if all.is_empty():
		out.append("No lag written down: no frame over %d ms and no second under %d fps." % [int(conf["frame_ms"]), int(conf["low_fps"])])
	last_copied = "\n".join(out) + "\n"
	if DisplayServer.get_name() != "headless":
		DisplayServer.clipboard_set(last_copied)
	return last_copied


static func _badness(r: Dictionary) -> float:
	if str(r.get("kind")) == "hitch":
		return float(r.get("frame_ms", 0))
	return 1000.0 / maxf(1.0, float(r.get("fps", 30))) * 2.0   # (a slow second weighs as a hitch of twice its frame)
