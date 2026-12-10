extends Node
## The stall watchdog, and the game's last lines kept in memory (item 190: a guest's game hung after
## dying and coming back at the cottage, and they could not switch away from it).
##
## The last KEEP lines this machine prints (and its errors and warnings) are kept in memory as they
## come (Godot's Logger), whatever else is running. A thread of its own looks every quarter second
## at when the game last finished a frame. When one frame has taken over STALL_MS (10 s):
##   1. the mouse is let go (on Windows only, where it is safe from another thread: the game
##      captures the mouse to steer, and a captured mouse stays clipped to a window that has
##      stopped answering, which is how a stalled game "cannot be switched away from");
##   2. the kept lines are written to `user://logs/stall_<date>_<time>.txt`, with the version, the
##      map, host or guest, how long the frame had taken and what the game said it was doing
##      (`doing`, set at the few places worth naming, such as a respawn), every line cleaned as a
##      bug report's log is (core/bug_report.gd): no folders, no user or machine names, no mail;
##      the newest MAX_FILES are kept;
##   3. once the frame ends, the game prints `WATCHDOG: a frame took N s` and the file's name, and
##      plays on; the mouse is captured again by the next click in the game, as always.
## Nothing here can end a frame that never ends: that would need the game's own code to stop, and
## only the operating system can stop it. So a stall leaves a file to send, and a mouse to use.
##
## "Copy log" on the pause card (core/options.gd) puts the same text, as it is now, on the clipboard
## for the player to paste into a message: copy_text(). The same cleaning; nothing leaves the
## machine unless the player pastes it somewhere.

const BugReport := preload("res://core/bug_report.gd")
const KEEP := 200
const STALL_MS := 10000
const FOLDER := "user://logs/"
const MAX_FILES := 5
const LINE_CHARS := 300

## The last lines printed, kept as they come (any thread).
class Ring extends Logger:
	var lines: PackedStringArray = []
	var most := 200
	var _lock := Mutex.new()

	func _log_message(message: String, _error: bool) -> void:
		_add(message)

	func _log_error(function: String, _file: String, _line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _script_backtraces: Array[ScriptBacktrace]) -> void:
		_add("%s: %s %s (%s)" % ["WARNING" if error_type == 1 else "ERROR", code, rationale, function])

	func _add(message: String) -> void:
		_lock.lock()
		for line in message.strip_edges().split("\n"):
			lines.append(line.substr(0, 400))
		if lines.size() > most:
			lines = lines.slice(lines.size() - most)
		_lock.unlock()

	func last() -> PackedStringArray:
		_lock.lock()
		var out := lines.duplicate()
		_lock.unlock()
		return out


var main: Node
var ring: Ring
var doing := "":                 # what the game says it is doing now (a respawn...): written with a stall
	set(v):
		doing = v
		doing_usec = Time.get_ticks_usec()
var doing_usec := 0              # when doing was last said (item 422: the lag recorder names a doing only while it is fresh)
var stalls := 0                  # stalls the thread has seen (tests)
var last_file := ""              # user://logs/... of the newest stall's file ("" while none)
var last_copied := ""            # the newest text copy_text() gave (tests: a headless clipboard keeps nothing)
var off := false                 # tools/watchdog.gd --watchdog-break: no thread (the check must fail)
var _thread: Thread
var _beat := 0                   # msec when the last frame ended (written on the main thread, read on the watcher's)
var _stop := false
var _stalled_at := 0             # msec the thread saw the stall begin (0: none in hand)
var _said := 0                   # stalls already reported by the main thread
var _words: Array = []
var _role := ""
var _map := ""
var _version := ""


func setup(m: Node) -> void:
	main = m
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = -1000         # (first in each frame: the gap is the frame, not this node's place in it)
	ring = Ring.new()
	ring.most = KEEP
	OS.add_logger(ring)
	_words = BugReport.own_words()
	_version = str(ProjectSettings.get_setting("application/config/version", ""))
	off = OS.get_cmdline_user_args().has("--watchdog-break")
	_beat = Time.get_ticks_msec()
	if not off:
		_thread = Thread.new()
		_thread.start(_watch)


func _process(_delta: float) -> void:
	var now := Time.get_ticks_msec()
	var took := now - _beat
	_beat = now
	if main != null and main.get("in_game"):
		_map = str(main.get("map_id")) if main.get("map_id") != null else ""
		# Item 205: is_server() on a peer still connecting, or one the host has closed, prints an ERROR
		var peer := multiplayer.multiplayer_peer
		var live := peer != null and peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED
		_role = "host" if live and multiplayer.is_server() else "guest"
	if stalls > _said:
		_said = stalls
		print("WATCHDOG: a frame took %.1f s (doing: %s); the last %d lines are in %s" % [took / 1000.0, doing if doing != "" else "nothing named", KEEP, last_file.get_file()])
		_stalled_at = 0


func _exit_tree() -> void:
	_stop = true
	if _thread != null and _thread.is_started():
		_thread.wait_to_finish()
	_thread = null
	if ring != null:
		OS.remove_logger(ring)
		ring = null


## The watcher's thread.
func _watch() -> void:
	while not _stop:
		OS.delay_msec(250)
		var now := Time.get_ticks_msec()
		var gap := now - _beat
		if gap > STALL_MS and _stalled_at == 0:
			_stalled_at = now
			if OS.get_name() == "Windows" and DisplayServer.get_name() != "headless":
				DisplayServer.mouse_set_mode(DisplayServer.MOUSE_MODE_VISIBLE)
			last_file = _write(gap)
			stalls += 1


## The kept lines, cleaned, under a header: what Copy log copies and a stall writes.
func text(gap_ms: int = -1) -> String:
	var out := PackedStringArray()
	out.append("Open City %s, %s, map %s, %s" % [_version, _role if _role != "" else "not in a game", _map if _map != "" else "-", Time.get_datetime_string_from_system(true, true) + " UTC"])
	if gap_ms >= 0:
		out.append("A frame had taken %.1f s when this was written (doing: %s)." % [gap_ms / 1000.0, doing if doing != "" else "nothing named"])
	out.append("The last %d lines:" % KEEP)
	if ring != null:
		for line in ring.last():
			out.append(BugReport.clean_text(line, LINE_CHARS, _words, false)[0])
	return "\n".join(out) + "\n"


## Copy log: the text, for the clipboard.
func copy_text() -> String:
	last_copied = text()
	if DisplayServer.get_name() != "headless":
		DisplayServer.clipboard_set(last_copied)
	return last_copied


func _write(gap_ms: int) -> String:
	DirAccess.make_dir_recursive_absolute(FOLDER)
	var name := "stall_%s.txt" % Time.get_datetime_string_from_system(false, false).replace(":", "-").replace("T", "_")
	var path := FOLDER + name
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return ""
	f.store_string(text(gap_ms))
	f.close()
	var dir := DirAccess.open(FOLDER)
	if dir != null:
		var olds: Array = Array(dir.get_files()).filter(func(n): return str(n).begins_with("stall_") and str(n).ends_with(".txt"))
		olds.sort()
		while olds.size() > MAX_FILES:
			dir.remove(str(olds.pop_front()))
	return path
