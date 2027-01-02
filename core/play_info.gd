extends Node
## The play overlay and the play log (item 168; walaby, 2026-12-07: "would it help you to
## record fps and location on the map cuz id like to see that on the display if it doesnt
## take too many frames").
##
## The overlay [F3, the action "overlay"]: one line in the status panel at the top left
## (core/main.gd status_line "play", under the version), refreshed four times a second:
##     60 fps  worst 21 ms  cpu 4.1  gpu 6.0 | x 312 z -604 h 12 | Old Town · Corner shop | NE 045 | 4 m/s on foot | 17:40 rain
## Frames a second over the last whole second, the longest frame in it, the CPU's time for a
## frame and the GPU's (the GPU's measured only while the line is shown); where you are (x and z
## on the map, h the height), the district and the block under you, the way the camera faces,
## your speed and what you are in, the date, the hour and the weather. On a guest it is the guest's own.
## Hidden, it draws nothing and works nothing out but the frame count.
##
## The play log: one line a second to user://playlog_<date>.txt (the game's own folder; the
## date is the day the line was written), started each run with a "# session" line. Each line:
##     12:01:05  fps=60 worst=21.3 x=312.4 z=-604.1 h=12.0 district=old_town place=Corner shop
##               speed=4.1 in=foot weather=rain hour=17.67 people=14 cars=6
## (tab-separated, key=value, so tools/playlog.py reads it and a column can be added). F8 (the
## action "mark") writes the same line with "mark=N" at its end, N counting from 1 each run, and
## says "Marked N" on the screen, so a tester can say "the lag at the F8 I pressed". At 5 MB a
## file is moved to playlog_<date>.old.txt (one kept) and begun again. Nothing in a line names a
## folder of the machine or a person.
## On when the option "Play log" is on (Esc, options, Game tab; on by default in a debug build,
## off in an exported one) and the game is played (core/options.gd keep: a test or a tool
## writes no log), or with the switch --playlog (tools/playlog.gd). --playlog-dir=user://x puts
## it in a folder of user:// of its own (tests, so two copies never write one file).
## `tools/playlog.py <file>` prints the worst stretches with where they were and what was going on.

const Options := preload("res://core/options.gd")
const Weather := preload("res://core/weather.gd")
const Calendar := preload("res://core/calendar.gd")
const REFRESH := 0.25            # the overlay's refresh, seconds
const NEAR := 120.0              # people and cars counted within this many metres
const COMPASS := ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

var main: Node
var label: Label                 # the overlay's line (in main's status panel)
var shown := false               # the overlay is up
var forced_log := false          # --playlog: the log on whatever the option says
var log_dir := "user://"
var marks := 0                   # F8 presses this run
var lines_written := 0
var log_path := ""               # user://... of the file being written ("" while none)
var rotate_bytes := 5 * 1024 * 1024   # a file this long is moved to .old.txt and begun again
var refreshes := 0               # times the overlay was drawn (tests)
var fault_offset := Vector3.ZERO  # tools/playinfo.gd --playinfo-break=pos: a made fault, the place shown this far off

# What the overlay and the log show (filled by _sample; also read by tools/playlog.gd)
var fps := 0.0
var worst_ms := 0.0
var pos := Vector3.ZERO
var speed := 0.0
var heading := 0.0               # degrees, 0 north (-z), 90 east (+x)
var riding := "foot"
var district := ""
var district_name := ""
var place := ""
var weather := ""
var hour := 0.0
var date := ""                   # the game's date (core/calendar.gd, item 426), shown before the hour
var people_near := 0
var cars_near := 0

# Costs (tests; tools/playlog.gd)
var overlay_usec := 0            # time spent on the overlay since the run began
var overlay_most_usec := 0       # the longest one refresh took
var log_most_usec := 0           # the longest one line (gathering and writing, its events too) took
var log_most_line := 0           # which line that was (1 the first, which opens the file), and of it
var log_most_write_usec := 0     # the writing alone (item 408)
# Item 674, run 2: the events (opening the file, rotating it) are timed on their own, and every
# line, F8's and the ones that opened or rotated included, is held to the rest: its own work.
var log_open_usec := 0           # the first file open and its header line (once a run)
var log_rotate_usec := 0         # the longest rotation (close, rename, reopen)
var log_steady_most_usec := 0    # the longest any line took less its events (sampling and writing)
var log_steady_line := 0         # which line that was
var log_steady_write_usec := 0   # its writing, less its events
var log_steady_sample_usec := 0  # its sampling
var log_steady_flush_usec := 0   # its flush (kept on its own: the flush is what survives a crash)
var log_lines_timed := 0         # lines held to the rest (tests: a line missed is a line not counted)
var fault_slow_usec := 0         # tools/playinfo.gd --playinfo-break=slow: a made fault, this much ordinary work on a line that opens or rotates
var _event_usec := 0             # this line's open and rotation, set by _write
var _flush_usec := 0             # this line's flush, set by _write
var frames := 0

var _file: FileAccess
var _file_day := ""
var _last_tick := 0
var _sec_frames := 0
var _sec_start := 0
var _sec_worst := 0
var _refresh_left := 0.0
var _log_left := 1.0
var _last_pos := Vector3.INF
var _last_pos_t := 0
var skip_teleport_note := false   # tools/playinfo.gd --playinfo-break=teleport: a made fault, the jump not noted
var teleport_nodraw := false      # tools/playinfo.gd --playinfo-break=nodraw: a made fault, the last place forgotten but not read again
var _gpu_on := false


func setup(m: Node) -> void:
	main = m
	name = "PlayInfo"
	for arg in OS.get_cmdline_user_args():
		if arg == "--playlog":
			forced_log = true
		elif arg.begins_with("--playlog-dir="):
			log_dir = arg.get_slice("=", 1)
			if not log_dir.begins_with("user://"):
				log_dir = "user://"     # only ever the game's own folder
			if not log_dir.ends_with("/"):
				log_dir += "/"
	_last_tick = Time.get_ticks_usec()
	_sec_start = _last_tick


## Is the log being written now?
func log_on() -> bool:
	return forced_log or (Options.play_log and Options.keep)


func toggle() -> void:
	shown = not shown
	if shown:
		_refresh_left = 0.0
	if label == null:
		label = main.status_line("play", " ", Color(0.85, 1.0, 0.85), 12)
	if label != null:
		label.visible = shown
	_measure_gpu(shown)


func _measure_gpu(on: bool) -> void:
	if on == _gpu_on or DisplayServer.get_name() == "headless":
		return
	_gpu_on = on
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), on)


func _unhandled_input(event: InputEvent) -> void:
	if not main.in_game or event.is_echo():
		return
	if InputMap.has_action("overlay") and event.is_action_pressed("overlay"):
		toggle()
		get_viewport().set_input_as_handled()
	elif InputMap.has_action("mark") and event.is_action_pressed("mark"):
		mark()
		get_viewport().set_input_as_handled()


## "Save this place" (the testers' debug menu, core/debug/helpers.gd; item 294): one line in
## places_<date>.txt beside the play log, the play log's own line (where, the district and the
## block, the hour, the weather) with the way faced and the tester's note at its end:
##     ...  heading=45  note=the car sinks into the kerb here
## whether the play log is on or not (a tester asked for it). tools/playlog.py --places <file>
## lists them, each with the line that starts the game there (-- --at=x,z). Returns the line.
var places_saved := 0
func save_place(note: String) -> String:
	_sample(true)
	places_saved += 1
	var row := line() + "\theading=%d\tnote=%s" % [roundi(heading), _clean(note.strip_edges())]
	if log_dir != "user://" and not DirAccess.dir_exists_absolute(log_dir):
		DirAccess.make_dir_recursive_absolute(log_dir)
	var path := log_dir + "places_%s.txt" % Time.get_date_string_from_system()
	var f := FileAccess.open(path, FileAccess.READ_WRITE) if FileAccess.file_exists(path) else FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		main.toast("The place could not be saved")
		return ""
	f.seek_end()
	f.store_line(row)
	f.close()
	main.toast("Place %d saved (x %d z %d)" % [places_saved, roundi(pos.x), roundi(pos.z)])
	return row


func places_path() -> String:
	return log_dir + "places_%s.txt" % Time.get_date_string_from_system()


## F8: a marked line in the log, now.
func mark() -> void:
	marks += 1
	if log_on():
		write_line(marks)
		main.toast("Marked %d in the play log" % marks)
	else:
		main.toast("The play log is off (Esc, options, Game tab: Play log)")


func _process(delta: float) -> void:
	var now := Time.get_ticks_usec()
	var took := now - _last_tick
	_last_tick = now
	frames += 1
	_sec_frames += 1
	_sec_worst = maxi(_sec_worst, took)
	if now - _sec_start >= 1000000:
		fps = _sec_frames * 1000000.0 / float(now - _sec_start)
		worst_ms = _sec_worst / 1000.0
		_sec_frames = 0
		_sec_worst = 0
		_sec_start = now
	if not main.in_game:
		return
	var writing := log_on()
	if writing:
		_log_left -= delta
		if _log_left <= 0.0:
			_log_left += 1.0
			if _log_left < 0.0:
				_log_left = 1.0
			write_line(0)
	if shown:
		_refresh_left -= delta
		if _refresh_left <= 0.0:
			_refresh_left = REFRESH
			var t1 := Time.get_ticks_usec()
			_sample(not writing)          # (the slow parts once a second: the log's sample has them when it is on)
			_draw()
			var spent := Time.get_ticks_usec() - t1
			overlay_usec += spent
			overlay_most_usec = maxi(overlay_most_usec, spent)


## The player was put somewhere (respawn, arrest, mode jump; item 661): the jump is not a speed,
## and the place under them is read and drawn at once, not up to a second later.
func note_teleport() -> void:
	if skip_teleport_note:
		return
	_last_pos = Vector3.INF
	speed = 0.0
	if teleport_nodraw:
		return
	_sample(true)
	if shown:
		_draw()


## Read the world. `slow`: also the district, the block, the weather and the counts (once a second).
func _sample(slow: bool) -> void:
	var me: Node3D = main.local_player()
	if me == null:
		return
	var car = me.get("vehicle")
	var body: Node3D = car if car is Node3D and is_instance_valid(car) else me
	pos = body.global_position + fault_offset
	var now := Time.get_ticks_usec()
	if _last_pos != Vector3.INF and now > _last_pos_t:
		var flat := Vector2(pos.x - _last_pos.x, pos.z - _last_pos.z).length()
		speed = flat / ((now - _last_pos_t) / 1000000.0)
	_last_pos = pos
	_last_pos_t = now
	var cam := get_viewport().get_camera_3d()
	var fwd: Vector3 = cam.global_basis.z * -1.0 if cam != null else me.global_basis.z * -1.0
	heading = fposmod(rad_to_deg(atan2(fwd.x, -fwd.z)), 360.0)
	riding = "foot"
	if car is Node3D and is_instance_valid(car):
		riding = str(car.get("def_id")).trim_prefix("base:")
	elif str(me.get("aboard")) != "":
		riding = "aboard"
	if not slow:
		return
	hour = float(Rules.get_value("base:time_of_day", 13.0))
	date = Calendar.today()
	weather = str(Weather.now().get("state", ""))
	_sample_location(pos)
	people_near = _count_near("npcs")
	cars_near = _count_near("vehicles")


func _sample_location(at: Vector3) -> void:
	var city = main.get("city")
	district = ""
	district_name = ""
	place = ""
	if city != null:
		var d = city.get("districts")
		if d != null:
			district = d.at(at)
			district_name = str((d.defs.get(district, {}) as Dictionary).get("name", district.trim_prefix("base:").replace("_", " ").capitalize())) if district != "" else ""
		var k: Vector2i = city.cell_of(at)
		var cells = city.get("cells")
		if cells is Dictionary and cells.has(k):
			var c: Dictionary = cells[k]
			place = str((c.get("block", {}) as Dictionary).get("name", str(c.get("block_id", "")).trim_prefix("base:")))


func _count_near(group: String) -> int:
	var n := 0
	var r2 := NEAR * NEAR
	for t in get_tree().get_nodes_in_group(group):
		if t is Node3D and (t as Node3D).global_position.distance_squared_to(pos) < r2:
			n += 1
	return n


func _clock(h: float) -> String:
	var mins := int(round(fposmod(h, 24.0) * 60.0)) % 1440
	return "%02d:%02d" % [mins / 60, mins % 60]


func driving_location(at: Vector3) -> String:
	if not shown and not log_on():
		_sample_location(at)
	return location_text()


func location_text() -> String:
	var where := " · ".join([district_name, place].filter(func(w: String) -> bool: return w != ""))
	return where if where != "" else "open country"


func _draw() -> void:
	if label == null:
		return
	refreshes += 1
	var cpu := Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
	var gpu := RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()) if _gpu_on else 0.0
	var where := location_text()
	label.text = "%d fps  worst %d ms  cpu %.1f  gpu %s | x %d z %d h %d | %s | %s %03d | %d m/s %s | %s %s %s" % [
		roundi(fps), roundi(worst_ms), cpu, ("%.1f" % gpu) if _gpu_on else "-",
		roundi(pos.x), roundi(pos.z), roundi(pos.y), where,
		COMPASS[int(round(heading / 45.0)) % 8], roundi(heading),
		roundi(speed), "on foot" if riding == "foot" else riding, date, _clock(hour), weather]


## One line, as the log writes it (no folder, no name: the place's and the district's own words).
func line(mark_n: int = 0) -> String:
	var parts := [
		Time.get_time_string_from_system(),
		"fps=%.0f" % fps, "worst=%.1f" % worst_ms,
		"x=%.1f" % pos.x, "z=%.1f" % pos.z, "h=%.1f" % pos.y,
		"district=" + _clean(district), "place=" + _clean(place),
		"speed=%.1f" % speed, "in=" + _clean(riding), "weather=" + _clean(weather),
		"hour=%.2f" % hour, "people=%d" % people_near, "cars=%d" % cars_near,
	]
	if mark_n > 0:
		parts.append("mark=%d" % mark_n)
	return "\t".join(parts)


func _clean(s: String) -> String:
	return s.replace("\t", " ").replace("\n", " ").replace("=", "-")


## One line of the log, sampled, written and timed: the once-a-second line, F8's and a test's
## forced ones all come here, so none is left out of the costs (item 674).
func write_line(mark_n: int) -> void:
	var t0 := Time.get_ticks_usec()
	_sample(true)
	var tw := Time.get_ticks_usec()
	var before := lines_written
	_write(mark_n)
	var t1 := Time.get_ticks_usec()
	var line_usec := t1 - t0
	var own := line_usec - _event_usec            # the line's own work: all but opening and rotating
	if lines_written > before:
		log_lines_timed += 1
	if own > log_steady_most_usec:
		log_steady_most_usec = own
		log_steady_line = lines_written
		log_steady_write_usec = t1 - tw - _event_usec
		log_steady_sample_usec = tw - t0
		log_steady_flush_usec = _flush_usec
	if line_usec > log_most_usec:
		log_most_usec = line_usec
		log_most_line = lines_written
		log_most_write_usec = t1 - tw


func _write(mark_n: int) -> void:
	_event_usec = 0
	_flush_usec = 0
	var day := Time.get_date_string_from_system()
	if _file == null or day != _file_day:
		var to := Time.get_ticks_usec()
		_open(day)
		var opened := Time.get_ticks_usec() - to
		_event_usec += opened
		if log_open_usec == 0:
			log_open_usec = opened
	if _file == null:
		return
	if _file.get_length() > rotate_bytes:
		var tr := Time.get_ticks_usec()
		_file.close()
		_file = null
		var dir := DirAccess.open(log_dir)
		if dir != null:
			var old := log_path.trim_suffix(".txt") + ".old.txt"
			if dir.file_exists(old.get_file()):
				dir.remove(old.get_file())
			dir.rename(log_path.get_file(), old.get_file())
		_open(day, true)
		var rotated := Time.get_ticks_usec() - tr
		_event_usec += rotated
		log_rotate_usec = maxi(log_rotate_usec, rotated)
		if _file == null:
			return
	if fault_slow_usec > 0 and _event_usec > 0:
		var until := Time.get_ticks_usec() + fault_slow_usec
		while Time.get_ticks_usec() < until:
			pass
	_file.store_line(line(mark_n))
	var tf := Time.get_ticks_usec()
	_file.flush()
	_flush_usec = Time.get_ticks_usec() - tf
	lines_written += 1


func _open(day: String, fresh: bool = false) -> void:
	if _file != null:
		_file.close()
	_file_day = day
	if log_dir != "user://" and not DirAccess.dir_exists_absolute(log_dir):
		DirAccess.make_dir_recursive_absolute(log_dir)
	log_path = log_dir + "playlog_%s.txt" % day
	if FileAccess.file_exists(log_path) and not fresh:
		_file = FileAccess.open(log_path, FileAccess.READ_WRITE)
		if _file != null:
			_file.seek_end()
	else:
		_file = FileAccess.open(log_path, FileAccess.WRITE)
	if _file == null:
		push_warning("PlayInfo: the play log could not be opened (%s)." % error_string(FileAccess.get_open_error()))
		log_path = ""
		return
	_file.store_line("# session %s %s, Open City %s, %s, map %s" % [
		Time.get_date_string_from_system(), Time.get_time_string_from_system(),
		str(ProjectSettings.get_setting("application/config/version", "")),
		"host" if multiplayer.is_server() else "guest", _clean(str(main.get("map_id")) if main.get("map_id") != null else "")])


func _exit_tree() -> void:
	if _file != null:
		_file.close()
		_file = null
