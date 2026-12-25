extends Node
## Check: the world file and the player's mark (core/world_save.gd; player homes H1, Ada's design,
## Iteration 216, S1 to S3), both halves:
##     host:  -- --host --world --port=P
##     guest: -- --join=127.0.0.1 --world --player-secret=guest-one --port=P   (a few seconds after the host)
## The host checks W1 to W8 on its own world and on made-up players (marks made here from made-up
## secrets, handed to world_save.take() as if they had come over the network), then G1 on the real
## guest, tells it to finish (Net.share "world") and ends with WORLD: PASS or FAIL. The guest checks
## its own half (G2, G3). Everything is written under user://worlds/_test_<port>/ and taken away.
## `--world-break=unchecked` on the host uses the file as it was read, to show W2 fails.
##   W1 a record written and read back the same
##   W2 a broken file (not JSON; a later form) is moved aside, a new world begun, the host told
##   W3 two players, two records
##   W4 the same player joining again (a new network id, the same secret): the same record, no new one
##   W5 a second copy with the same secret, while the first is in: a visitor with no record
##   W6 a record's parts this step does not know (an id from a mod taken out, a home, a later part)
##      and a part of the file beside "players" are written back untouched
##   W7 no mark and no secret in any line this machine logged
##   W8 a write that comes out half (a full disk) leaves the good file as it was; --world-break=unguarded
##      renames it over the file all the same, and W8 must FAIL
##   G1 the real guest's mark came over the game's connection: its record is the key of the mark its
##      secret makes for this world
##   G2 (guest) its machine wrote no world file and began no world
##   G3 (guest) no mark and no secret in any line it logged

const WorldSave := preload("res://core/world_save.gd")
const GUEST_WORD := "guest-one"          # (the guest's --player-secret=, as in CONTRIBUTING.md and tools/sweep.json)

var TEST := "user://worlds/_test/"
var main: Node
var ws: Node
var failed := 0
var checks := 0
var brk := ""
var go := false
var catch: Catch


## Every line this machine logs, kept to be searched (W7, G3).
class Catch extends Logger:
	var lines: PackedStringArray = []
	var _lock := Mutex.new()

	func _log_message(message: String, _error: bool) -> void:
		_lock.lock()
		lines.append(message)
		_lock.unlock()

	func _log_error(function: String, _file: String, _line: int, code: String, rationale: String, _editor_notify: bool, _error_type: int, _script_backtraces: Array[ScriptBacktrace]) -> void:
		_lock.lock()
		lines.append("%s %s %s" % [code, rationale, function])
		_lock.unlock()

	func holds(words: Array) -> Array:
		var found: Array = []
		_lock.lock()
		for line in lines:
			var low := line.to_lower()
			for w in words:
				if w != "" and low.contains(str(w).to_lower()) and not found.has(w):
					found.append(w)
		_lock.unlock()
		return found


func run(m: Node) -> void:
	main = m
	catch = Catch.new()
	OS.add_logger(catch)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--world-break="):
			brk = arg.get_slice("=", 1)
		elif arg.begins_with("--port="):
			TEST = "user://worlds/_test_%d/" % int(arg.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	ws = main.world_save
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _exit_tree() -> void:
	if catch != null:
		OS.remove_logger(catch)
		catch = null


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": world file, ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _files() -> PackedStringArray:
	var d := DirAccess.open(TEST)
	return d.get_files() if d != null else PackedStringArray()


func _clear() -> void:
	DirAccess.make_dir_recursive_absolute(TEST)
	for f in _files():
		DirAccess.remove_absolute(TEST + f)


func _file() -> Dictionary:
	var d = JSON.parse_string(FileAccess.get_file_as_string(TEST + "world.json"))
	return d if d is Dictionary else {}


func _write(text: String) -> void:
	var f := FileAccess.open(TEST + "world.json", FileAccess.WRITE)
	f.store_string(text)
	f.close()


## The same, as JSON means it: 3 and 3.0 are one number (Godot reads every JSON number as a float).
func _same(x, y) -> bool:
	return JSON.stringify(JSON.parse_string(JSON.stringify(x))) == JSON.stringify(JSON.parse_string(JSON.stringify(y)))


func _mark(word: String) -> PackedByteArray:
	return WorldSave.mark_for(word.sha256_buffer(), str(ws.data["world"]))


func _restart() -> void:
	ws.folder = TEST
	ws.keep = true
	ws.unchecked = brk == "unchecked"
	ws.said = ""
	ws.restart(main.map_id)


func _host() -> void:
	_clear()
	var map: String = main.map_id
	var secrets: Array = [ws.secret_hex()]      # (looked for in the log at W7)
	var marks: Array = []

	# W1: a new world, the host's own record, written and read back
	_restart()
	var wid := str(ws.data["world"])
	marks.append(ws.mark_hex_for(wid))
	if brk == "print":
		print("world: a mark printed on purpose, to show W7 sees it: ", ws.mark_hex_for(wid))
	var saved: bool = ws.save()
	var back := _file()
	var host_key: String = ws.keys.get(1, "")
	_check(saved and not back.is_empty() and _same(back, ws.data) and host_key.length() == 64 \
		and back.get("players", {}).has(host_key) and int(back.get("form", 0)) == 1 and str(back.get("map")) == map \
		and not FileAccess.file_exists(TEST + "world.json.new"),
		"W1 written and read back the same (saved %s, the same %s, the host's record %s, form %s, map %s)" % [saved, _same(back, ws.data), back.get("players", {}).has(host_key), back.get("form"), back.get("map")])
	_restart()
	_check(str(ws.data.get("world")) == wid and ws.keys.get(1, "") == host_key and ws.data["players"].size() == 1,
		"W1 begun again from the file: the same world %s, the host the same record %s, %d record(s)" % [str(ws.data.get("world")) == wid, ws.keys.get(1, "") == host_key, ws.data["players"].size()])

	# W2: broken files
	_write("{ this is not json")
	_restart()
	var aside1 := Array(_files()).filter(func(f): return f.begins_with("world.bad."))
	var new1 := str(ws.data.get("world", ""))
	_check(aside1.size() == 1 and new1 != wid and new1.length() == 32 and ws.said.contains("put aside") and ws.data["players"].size() == 1,
		"W2 a file that does not parse: put aside %s, a new world %s, the host told '%s'" % [aside1, new1 != wid, ws.said])
	for f in aside1:
		DirAccess.remove_absolute(TEST + f)
	_write(JSON.stringify({"form": 99, "id_form": 3, "world": "a-world-from-the-future", "map": map, "players": {"x": 1}}))
	_restart()
	var aside2 := Array(_files()).filter(func(f): return f.begins_with("world.bad."))
	_check(aside2.size() == 1 and int(ws.data.get("form", 0)) == 1 and ws.data.get("players") is Dictionary and ws.said.contains("later form"),
		"W2 a file of a later form: put aside %s, the world of form %s, the host told '%s'" % [aside2, ws.data.get("form"), ws.said])
	for f in aside2:
		DirAccess.remove_absolute(TEST + f)
	ws.unchecked = false
	if not ws.data.get("players") is Dictionary:      # (the break let the bad file in: begin a clean one, so the rest can run)
		DirAccess.remove_absolute(TEST + "world.json")
		_restart()
	ws.save()

	# W3: two players, two records
	var n0: int = ws.data["players"].size()
	var a := _mark("made-up-a")
	var b := _mark("made-up-b")
	marks.append_array([a.hex_encode(), b.hex_encode()])
	var ka: String = ws.take(901, a)
	var kb: String = ws.take(902, b)
	_check(ka.length() == 64 and kb.length() == 64 and ka != kb and ws.data["players"].size() == n0 + 2 and not ws.record(901).is_empty() \
		and ka == WorldSave.key_for(a) and not JSON.stringify(ws.data).contains(a.hex_encode()),
		"W3 two players, two records (%d new, different %s, keyed by the mark's hash %s, the mark itself in the world %s)" % [ws.data["players"].size() - n0, ka != kb, ka == WorldSave.key_for(a), JSON.stringify(ws.data).contains(a.hex_encode())])

	# W4: the same player again, with a new network id
	ws.left(901)
	ws.save()
	_restart()
	ws.take(902, b)
	var ka2: String = ws.take(903, _mark("made-up-a"))
	_check(ka2 == ka and ws.data["players"].size() == n0 + 2 and ws.record(901).is_empty(),
		"W4 the same player joining again: the same record %s, %d records (was %d)" % [ka2 == ka, ws.data["players"].size(), n0 + 2])

	# W5: a second copy with the same secret, while the first is in
	var kv: String = ws.take(904, _mark("made-up-b"))
	_check(kv == "" and ws.is_visitor(904) and ws.record(904).is_empty() and ws.data["players"].size() == n0 + 2 and ws.keys.get(902) == kb,
		"W5 the same secret twice at once: the second a visitor %s, with no record %s, %d records" % [ws.is_visitor(904), ws.record(904).is_empty(), ws.data["players"].size()])

	# W6: parts this step does not know, written back untouched
	var c := _mark("made-up-c")
	marks.append(c.hex_encode())
	var kc := WorldSave.key_for(c)
	var d: Dictionary = _file()
	var theirs := {"seen": "2026-01-01", "home": "canal_9", "door": "locked",
		"chest": [{"id": "gone:a_thing_from_a_mod_taken_out", "n": 3}], "kept": {"mooring": {"id": "gone:boat", "color": "#56606b"}},
		"a_later_part": {"x": [1, 2, 3]}}
	d["players"][kc] = theirs.duplicate(true)
	d["a_later_part_of_the_file"] = "left alone"
	_write(JSON.stringify(d, "  "))
	_restart()
	ws.take(905, c)
	ws.save()
	var after: Dictionary = _file().get("players", {}).get(kc, {})
	var same := true
	for k in theirs:
		if k != "seen" and not _same(after.get(k), theirs[k]):
			same = false
	_check(same and str(after.get("seen")) == Time.get_date_string_from_system() and _file().get("a_later_part_of_the_file") == "left alone",
		"W6 unknown ids and parts written back untouched (%s; seen now %s; the file's own later part %s)" % [same, after.get("seen"), _file().get("a_later_part_of_the_file")])

	# W8: a write that fails leaves the good file as it was
	_restart()
	ws.save()
	var good := FileAccess.get_file_as_string(TEST + "world.json")
	ws.data["a_change_not_to_be_written"] = true
	ws.fault_short = true
	ws.unguarded = brk == "unguarded"
	var said_saved: bool = ws.save()
	ws.fault_short = false
	ws.unguarded = false
	var kept := FileAccess.get_file_as_string(TEST + "world.json")
	_check(not good.is_empty() and kept == good and not said_saved,
		"W8 a write that comes out half: save says %s, the file %s (%d characters, was %d)" % [said_saved, "as it was" if kept == good else "REPLACED", kept.length(), good.length()])
	if kept != good:
		_write(good)
	ws.data.erase("a_change_not_to_be_written")
	DirAccess.remove_absolute(TEST + "world.json.new")

	# G1: the real guest
	_restart()
	var started := Time.get_ticks_msec()
	while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - started < 60000:
		await _wait(0.2)
	var gid: int = multiplayer.get_peers()[0] if not multiplayer.get_peers().is_empty() else 0
	while gid != 0 and str(ws.keys.get(gid, "")) == "" and Time.get_ticks_msec() - started < 60000:
		await _wait(0.2)
	var want := WorldSave.key_for(WorldSave.mark_for(GUEST_WORD.sha256_buffer(), str(ws.data["world"])))
	marks.append(WorldSave.mark_for(GUEST_WORD.sha256_buffer(), str(ws.data["world"])).hex_encode())
	secrets.append(GUEST_WORD.sha256_buffer().hex_encode())
	await _wait(EVERY_WAIT)        # (the file is written at most every few seconds: wait for it)
	var on_file: bool = _file().get("players", {}).has(want)
	_check(gid != 0 and ws.keys.get(gid, "") == want and on_file,
		"G1 the guest's mark came over the connection: guest %d, its record the key of its mark %s, in the file %s" % [gid, ws.keys.get(gid, "") == want, on_file])

	# W7
	var leaked := catch.holds(marks + secrets)
	_check(leaked.is_empty(), "W7 no mark or secret in this machine's log (%d lines searched for %d words; found %d)" % [catch.lines.size(), marks.size() + secrets.size(), leaked.size()])
	Net.share("world", "done")
	await _wait(3.0)
	_end()


const EVERY_WAIT := WorldSave.EVERY + 1.0


func _end() -> void:
	ws.keep = false                # (a kept world is written on every quit since P32: nothing left behind)
	_clear()
	DirAccess.remove_absolute(TEST)
	if checks != 11:
		failed += 1
		print("CHECK FAIL: world file, %d verdicts, 11 expected (a step did not run)" % checks)
	print("WORLD: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


func _guest() -> void:
	Net.shared_changed.connect(func(key, _v):
		if key == "world":
			go = true)
	var started := Time.get_ticks_msec()
	while not go and Net.shared.get("world", "") != "done" and Time.get_ticks_msec() - started < 120000:
		await _wait(0.2)
	var world: String = ws.world_seen
	_check(ws.written == 0 and ws.data.is_empty() and world != "", "G2 the guest wrote no world file (%d writes), began no world (%s), was sent the world id (%s)" % [ws.written, ws.data.is_empty(), world != ""])
	var leaked := catch.holds([ws.mark_hex_for(world), ws.secret_hex()])
	_check(leaked.is_empty(), "G3 no mark or secret in the guest's log (%d lines; found %d)" % [catch.lines.size(), leaked.size()])
	print("WORLD guest: %d checks, %d failed" % [checks, failed])
	multiplayer.multiplayer_peer.close()
	get_tree().quit()
