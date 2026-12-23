extends Node
## Test: the F3 line and the play log (core/play_info.gd; item 168).
##     -- --host --port=24611 --playinfo                  (needs no window; about 75 s)
##     -- --join=127.0.0.1 --port=24611 --playinfo         (the same on a guest: its own place)
##     -- --host --playinfo-break=off                      (the log left off: must FAIL)
##     -- --host --playinfo-break=teleport              (a teleport not noted: must FAIL)
##     -- --host --playinfo-break=nodraw                (noted, but the line not read and drawn again: must FAIL)
##     -- --host --playinfo-keep                           (a copy of the log left as .test/playinfo_last.txt)
##     -- --host --playinfo-break=pos                      (the line's place 1.5 m off: must FAIL)
##     -- --host --playinfo-break=slow                     (1.5 ms of a line's own work hidden behind an open or rotation: must FAIL)
## F3 is pressed (as an input event, the key the controls file binds), the player is put at
## six places, and each time the line is drawn its x, z and h are read back off the label and
## held against where the player is: within 1 m. The log is written to a folder of user:// of
## this run's own for 62 s; then it must hold a line for every second (the widest gap at most
## 2 s unless the line after a gap shows the game stood still that long, the span at least 60 s), the F8 press (an input event too) a line with mark=1, and no
## line a folder of the machine or the user's name. Costs: the overlay under 0.1 ms a frame on
## average; the file rotated at a made small size; then, last, no line of the log over 1 ms
## beyond opening and rotating, which are timed on their own (under 5 ms; item 674).
## Ends PLAYINFO: PASS or FAIL.

const SPOTS := [Vector2(0, 0), Vector2(30, 10), Vector2(-25, 40), Vector2(60, -30), Vector2(-50, -50), Vector2(15, 70)]
const LOG_SECONDS := 62.0

var main: Node
var fails := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(2.0)
	var pi: Node = main.play_info
	var off := "--playinfo-break=off" in OS.get_cmdline_user_args()
	pi.log_dir = "user://playinfo_test_%d/" % OS.get_process_id()
	pi.forced_log = not off
	pi._log_left = 1.0
	if "--playinfo-break=pos" in OS.get_cmdline_user_args():
		pi.fault_offset = Vector3(1.5, 0.0, 0.0)
	if "--playinfo-break=slow" in OS.get_cmdline_user_args():
		pi.fault_slow_usec = 1500    # ordinary work on the lines that open or rotate: the hole item 674 closed
	var began := Time.get_ticks_msec()
	# F3, as the key
	_key(KEY_F3)
	await get_tree().process_frame
	_verdict(pi.shown and pi.label != null and pi.label.visible, "F3 shows the line (shown %s)" % pi.shown)
	var frames0: int = pi.frames
	var usec0: int = pi.overlay_usec
	# The line against the player, at six places
	var me: Node3D = main.local_player()
	var start := me.global_position
	var worst := 0.0
	var seen := 0
	var named := 0          # places whose line named a district or block (item 408: one in open country names neither)
	for spot: Vector2 in SPOTS:
		var to := Vector3(start.x + spot.x, start.y, start.z + spot.y)
		if main.city != null:
			to.y = main.city.surface(to.x, to.z) + 0.05
		me.global_position = to
		me.velocity = Vector3.ZERO
		await _wait(1.2)
		var r0: int = pi.refreshes
		var asked := Time.get_ticks_msec()
		while pi.refreshes == r0 and Time.get_ticks_msec() - asked < 3000:     # (item 408: unshown, it waited for ever)
			await get_tree().process_frame
		var read := _read_label(str(pi.label.text))
		var here: Vector3 = me.global_position
		if read == Vector3.INF:
			_verdict(false, "the line can be read: '%s'" % pi.label.text)
			continue
		var gap := read.distance_to(here)
		worst = maxf(worst, gap)
		seen += 1
		if pi.place != "" or pi.district != "":
			named += 1
		print("PLAYINFO line at (%.1f, %.1f, %.1f): %s" % [here.x, here.z, here.y, pi.label.text])
	_verdict(seen == SPOTS.size() and worst <= 1.0, "the line's place is the player's within 1 m at %d of %d places (worst %.2f m)" % [seen, SPOTS.size(), worst])
	_verdict(named > 0, "the line names the district or the block at %d of %d places (open country names neither; the last: %s / %s)" % [named, seen, pi.district, pi.place])
	# Item 661: a teleport is not a speed, and the place is read and drawn at once. Read straight
	# after the jump, before any wait (Codex 902: a sample 0.25 s later reads zero anyway, and a
	# later one passes with no hook at all), and held against the target, not the player.
	var args := OS.get_cmdline_user_args()
	if "--playinfo-break=teleport" in args:
		pi.skip_teleport_note = true
	elif "--playinfo-break=nodraw" in args:
		pi.teleport_nodraw = true
	if not multiplayer.is_server():
		# player.teleport() refuses a guest's own call (only the host may move a player), so a guest
		# cannot jump itself here: left unverified, said out loud, not passed.
		print("PLAYINFO teleport: NOT VERIFIED on a guest (only the host may order the jump)")
	else:
		var far := Vector3(start.x + 940.0, start.y, start.z)
		if main.city != null:
			far.y = main.city.surface(far.x, far.z) + 0.05
		var before_text := str(pi.label.text)
		# The jump's 940 m as a speed, if the last sample is not forgotten: the overlay samples
		# every quarter second, so the next one would read some 3,700 m/s.
		me.teleport(far)
		var moved: float = Vector2(me.global_position.x - far.x, me.global_position.z - far.z).length()
		var at_gap: float = Vector2(pi.pos.x - far.x, pi.pos.z - far.z).length()
		var drawn := _read_label(str(pi.label.text))
		var drawn_gap: float = Vector2(drawn.x - far.x, drawn.z - far.z).length() if drawn != Vector3.INF else INF
		var want := _where_at(far)
		var text := str(pi.label.text)
		print("PLAYINFO teleport: before '%s'; after '%s'; the place there '%s'" % [before_text, text, want])
		_verdict(moved < 2.0, "the host's teleport moved the player to the target (%.1f m off)" % moved)
		_verdict(pi.speed == 0.0 and text.contains("| 0 m/s "), "at once after a 940 m teleport the speed is zero, kept and drawn (kept %.0f m/s)" % pi.speed)
		_verdict(at_gap < 2.0 and drawn_gap < 2.0, "at once after the teleport the kept and the drawn place are the target (kept %.1f m off, drawn %.1f m off)" % [at_gap, drawn_gap])
		_verdict(text.contains("| " + want + " |"), "at once after the teleport the line names the new place ('%s')" % want)
		# And it stays settled: every refresh over the next 1.2 s (the slow read's whole second and
		# more) shows a standing speed, not the jump.
		var most := 0.0
		var r1: int = pi.refreshes
		var t_end := Time.get_ticks_msec() + 1200
		while Time.get_ticks_msec() < t_end:
			await get_tree().process_frame
			if pi.refreshes != r1:
				r1 = pi.refreshes
				most = maxf(most, pi.speed)
		_verdict(r1 > 0 and most < 5.0, "for 1.2 s after the teleport no refresh shows the jump as a speed (the most %.1f m/s)" % most)
		pi.skip_teleport_note = false
		pi.teleport_nodraw = false
	# F8, as the key, half way through the minute
	while Time.get_ticks_msec() - began < LOG_SECONDS * 500.0:
		await get_tree().process_frame
	_key(KEY_F8)
	while Time.get_ticks_msec() - began < LOG_SECONDS * 1000.0:
		await get_tree().process_frame
	var per_frame: float = float(pi.overlay_usec - usec0) / maxf(1.0, float(pi.frames - frames0))
	_verdict(per_frame < 100.0, "the overlay costs under 0.1 ms a frame (%.1f us a frame on average over %d frames, its longest refresh %d us)" % [per_frame, pi.frames - frames0, pi.overlay_most_usec])
	# The file
	var path: String = pi.log_path
	var lines: Array = []
	if path != "" and FileAccess.file_exists(path):
		for l in FileAccess.get_file_as_string(path).split("\n", false):
			if not l.begins_with("#"):
				lines.append(l)
	_verdict(lines.size() >= 56, "the log has a line a second for a minute: %d lines in %s (56 at least: a long frame may take a few)" % [lines.size(), path.get_file() if path != "" else "(no file)"])
	var secs: Array = []
	for l: String in lines:
		var t := l.get_slice("\t", 0)
		secs.append(int(t.get_slice(":", 0)) * 3600 + int(t.get_slice(":", 1)) * 60 + int(t.get_slice(":", 2)))
	# A gap of 2 s is the clock's second turning between two lines a second apart; a wider one
	# is allowed only where the game itself stood still: the line after it shows a frame that long.
	var widest := 0
	var unexplained := 0
	for i in range(1, secs.size()):
		var gap: int = int(secs[i]) - int(secs[i - 1])
		widest = maxi(widest, gap)
		if gap > 2:
			var stood: float = float(str(lines[i]).get_slice("worst=", 1).get_slice("\t", 0))
			var why := "the game stood still (a %.0f ms frame)" % stood if stood >= (gap - 2) * 1000.0 else "UNEXPLAINED"
			if stood < (gap - 2) * 1000.0:
				unexplained += 1
			print("PLAYINFO gap of %d s before %s: %s" % [gap, str(lines[i]).get_slice("\t", 0), why])
	var span: int = (int(secs[-1]) - int(secs[0])) if secs.size() > 1 else 0
	_verdict(secs.size() > 1 and unexplained == 0 and span >= 59, "no second left out: the widest gap %d s, %d not explained by a long frame, over a span of %d s" % [widest, unexplained, span])
	var marked := lines.filter(func(l: String) -> bool: return l.ends_with("\tmark=1"))
	_verdict(marked.size() == 1, "F8 wrote one line marked mark=1 (%d)" % marked.size())
	var keys_ok := lines.size() > 0
	for key in ["fps=", "worst=", "x=", "z=", "h=", "district=", "place=", "speed=", "in=", "weather=", "hour=", "people=", "cars="]:
		if lines.is_empty() or not str(lines[0]).contains("\t" + key):
			keys_ok = false
	_verdict(keys_ok, "a line has every field (%s)" % (str(lines[0]).replace("\t", " ") if lines.size() > 0 else "none"))
	var private := 0
	var words := ["/Users/", "/Volumes/", "/home/", ":\\", OS.get_data_dir(), OS.get_user_data_dir()]
	for env in ["USER", "USERNAME", "LOGNAME"]:
		if OS.get_environment(env).length() >= 3:
			words.append(OS.get_environment(env))
	var all_text := FileAccess.get_file_as_string(path) if path != "" else ""
	for w: String in words:
		if w != "" and all_text.contains(w):
			private += 1
	_verdict(private == 0, "no folder of the machine nor the user's name in the log (%d of %d kinds found)" % [private, words.size()])
	if "--playinfo-keep" in OS.get_cmdline_user_args() and path != "":
		var copy := "res://.test/playinfo_last.txt"
		var text := all_text
		var out := FileAccess.open(copy, FileAccess.WRITE)
		if out != null:
			out.store_string(text)
			out.close()
		print("PLAYINFO kept the log as .test/playinfo_last.txt (for tools/playlog.py)")
	# Rotation, at a made small size
	if not off and path != "":
		pi.rotate_bytes = 2000
		for i in 30:
			pi.write_line(0)        # (item 674: through the timed path, so the costs below include it)
		_verdict(pi.log_rotate_usec > 0, "the forced rotation was timed (%d us)" % pi.log_rotate_usec)
		var old: String = path.trim_suffix(".txt") + ".old.txt"
		var now_len := FileAccess.get_file_as_string(path).length()
		_verdict(FileAccess.file_exists(old) and now_len <= 2000 + 400, "at the size it is moved to .old.txt and begun again (old %s, the new %d bytes)" % [FileAccess.file_exists(old), now_len])
	# Costs, judged last, after the forced rotation (item 674): the events on their own, under 5 ms;
	# every line, F8's and those that opened or rotated included, held to 1 ms for the rest of its work.
	_verdict(off or (pi.log_lines_timed == pi.lines_written and pi.lines_written > 0), "every line of the log was timed (%d of %d)" % [pi.log_lines_timed, pi.lines_written])
	_verdict(off or pi.log_steady_most_usec < 1000, "no line of the log took 1 ms beyond opening and rotating (the longest %d us, line %d of %d: sampling %d us, writing %d us of which the flush %d us)" % [pi.log_steady_most_usec, pi.log_steady_line, pi.lines_written, pi.log_steady_sample_usec, pi.log_steady_write_usec, pi.log_steady_flush_usec])
	_verdict(off or (pi.log_open_usec < 5000 and pi.log_rotate_usec < 5000), "the once-only costs stay under 5 ms (file open with its header %d us, rotation %d us; the worst line of all %d us, line %d, its writing %d us)" % [pi.log_open_usec, pi.log_rotate_usec, pi.log_most_usec, pi.log_most_line, pi.log_most_write_usec])
	# Tidy: the test's folder goes
	var dir_path: String = pi.log_dir
	pi.forced_log = false
	pi._exit_tree()
	var dir := DirAccess.open(dir_path)
	if dir != null:
		for f in dir.get_files():
			dir.remove(f)
		DirAccess.remove_absolute(dir_path)
	print("PLAYINFO: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


## x, z and h off the line ("... | x 312 z -604 h 12 | ..."), or INF.
## The words the line gives for a place, worked out here from the map (as play_info.gd does).
func _where_at(p: Vector3) -> String:
	var dn := ""
	var bn := ""
	var city = main.get("city")
	if city != null:
		var d = city.get("districts")
		if d != null:
			var id: String = d.at(p)
			if id != "":
				dn = str((d.defs.get(id, {}) as Dictionary).get("name", id.trim_prefix("base:").replace("_", " ").capitalize()))
		var k: Vector2i = city.cell_of(p)
		var cells = city.get("cells")
		if cells is Dictionary and cells.has(k):
			var c: Dictionary = cells[k]
			bn = str((c.get("block", {}) as Dictionary).get("name", str(c.get("block_id", "")).trim_prefix("base:")))
	var w := " · ".join([dn, bn].filter(func(x: String) -> bool: return x != ""))
	return w if w != "" else "open country"


func _read_label(t: String) -> Vector3:
	var parts := t.split(" | ")
	for p: String in parts:
		var w := p.strip_edges().split(" ")
		if w.size() == 6 and w[0] == "x" and w[2] == "z" and w[4] == "h":
			return Vector3(float(w[1]), float(w[5]), float(w[3]))
	return Vector3.INF


func _key(code: Key) -> void:
	for pressed in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = code
		ev.physical_keycode = code
		ev.pressed = pressed
		Input.parse_input_event(ev)


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("PLAYINFO %s: %s" % ["ok" if ok else "FAIL", what])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
