extends Node
## Check: the stall watchdog and Copy log (core/watchdog.gd; item 190). The host alone:
##     godot --headless --path . -- --host --watchdog --port=N
##   W1 a frame of 3 s is not a stall: nothing written
##   W2 a frame of 11.5 s is: one stall seen by the watcher's thread, and its file written under
##      user://logs/ while the frame was still going (the file's time is before the frame ended)
##   W3 the file holds the header (version, host, map), the frame's length and what the game said it
##      was doing, and the last 200 lines: the newest line printed before the stall is in it, one
##      printed 220 lines before it is not
##   W4 no folder and no user name in it, though lines with both were printed
##   W5 when the frame ends, the game prints "WATCHDOG: a frame took N s" with N over 11
##   W6 the pause card has a "Copy log" button; pressed, it gives the same cleaned text (a header and
##      200 lines, no folder)
##   W7 only on Windows with a window (item 198): the mouse, captured before the 11.5 s frame, is
##      let go by the watcher's thread while the frame is held (read before the next frame begins)
## Ends WATCHDOG: PASS or FAIL (n). `--watchdog-break`: the watcher's thread is not started
## (core/watchdog.gd off): W2, W3 and W5 must FAIL, and W7 where it runs.

const CHECKS := 6

var main: Node
var failed := 0
var checks := 0
var want := CHECKS               # 7 on Windows with a window: W7 is run there


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(2.0)
	var dog: Node = main.watchdog
	var user := OS.get_environment("USER") if OS.get_environment("USER") != "" else OS.get_environment("USERNAME")

	# W1: three seconds in one frame.
	var before: int = dog.stalls
	OS.delay_msec(3000)
	await get_tree().process_frame
	await _wait(0.6)
	_check(dog.stalls == before, "W1 a 3 s frame is not a stall (stalls %d, before %d)" % [dog.stalls, before])

	# The lines the file must hold, and some it must not.
	for i in 250:
		if i == 100:
			print("WATCHDOG test line %d, a folder: /Users/%s/Documents/open-city/core/main.gd" % [i, user if user != "" else "someone"])
		elif i == 120 and user.length() >= 3:
			print("WATCHDOG test line %d, a user name: %s" % [i, user])
		else:
			print("WATCHDOG test line %d" % i)
	dog.doing = "the watchdog check's long frame"
	var mouse_case := OS.get_name() == "Windows" and DisplayServer.get_name() != "headless"
	var caught := false
	if mouse_case:
		DisplayServer.mouse_set_mode(DisplayServer.MOUSE_MODE_CAPTURED)
		caught = DisplayServer.mouse_get_mode() == DisplayServer.MOUSE_MODE_CAPTURED
	var began := Time.get_unix_time_from_system()
	OS.delay_msec(11500)
	var mouse_after := DisplayServer.mouse_get_mode()   # read before any frame: only the watcher's thread can have changed it
	var ended := Time.get_unix_time_from_system()
	if mouse_case:
		want = CHECKS + 1
		_check(caught and mouse_after == DisplayServer.MOUSE_MODE_VISIBLE, "W7 (Windows, a window) the mouse, captured before the frame (%s), was let go while it was held (mode %d, 0 is visible)" % [caught, mouse_after])
		DisplayServer.mouse_set_mode(DisplayServer.MOUSE_MODE_VISIBLE)
	await get_tree().process_frame
	await get_tree().process_frame
	var path: String = dog.last_file
	var made := -1.0
	if path != "" and FileAccess.file_exists(path):
		made = float(FileAccess.get_modified_time(path))
	_check(dog.stalls == before + 1 and made > 0.0 and made >= floorf(began) and made <= ended, "W2 an 11.5 s frame is a stall: seen %d, its file %s written %s s into the frame (it lasted %.1f s)" % [dog.stalls - before, path.get_file() if path != "" else "(none)", ("%.0f" % (made - began)) if made > 0.0 else "?", ended - began])
	var body := FileAccess.get_file_as_string(path) if path != "" else ""
	var lines := body.split("\n")
	_check(body.begins_with("Open City ") and body.contains("host") and body.contains("A frame had taken 1") and body.contains("the watchdog check's long frame") and body.contains("WATCHDOG test line 249") and not body.contains("WATCHDOG test line 29\n") and lines.size() >= 200 and lines.size() <= 206,
		"W3 the file: header, length, doing, the newest line in and one 220 lines older out (%d lines)" % lines.size())
	var folder_out := not body.contains("/Users/") and body.contains("a local folder")
	var user_out := user.length() < 3 or not body.to_lower().contains(user.to_lower())
	_check(body != "" and folder_out and user_out, "W4 no folder (%s) and no user name (%s) in the file" % [folder_out, user_out])
	var said := ""
	for line in dog.ring.last():
		if str(line).begins_with("WATCHDOG: a frame took"):
			said = str(line)
	var secs := float(said.get_slice("took ", 1).get_slice(" s", 0)) if said != "" else 0.0
	_check(secs > 11.0, "W5 when it ended the game said so: %s" % (said if said != "" else "(nothing)"))

	# W6: Copy log on the pause card.
	var btn: Node = main.options_panel.find_child("CopyLog", true, false)
	dog.last_copied = ""
	if btn is Button:
		(btn as Button).pressed.emit()
	var copied: String = dog.last_copied
	_check(btn is Button and copied.begins_with("Open City ") and copied.split("\n").size() >= 200 and not copied.contains("/Users/"), "W6 Copy log is on the pause card (%s) and gives the cleaned text (%d lines)" % [btn is Button, copied.split("\n").size()])
	_end()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": watchdog, ", what)


func _end() -> void:
	if checks != want:
		failed += 1
		print("CHECK FAIL: watchdog, %d verdicts, %d expected" % [checks, want])
	print("WATCHDOG: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit(1 if failed else 0)
