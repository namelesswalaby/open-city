extends Node
## Check: the platform's voice (core/metro_voice.gd; pool P56). On the game's own map (its metro
## has stations under the land and in the open). Host or guest alike (a guest's runs on the
## host's clock, which is the point):
##     -- --host --metro-voice --port=24631
##     -- --join=127.0.0.1 --metro-voice --port=24631    (beside a host)
## Verdicts:
##   files       the six sounds the line kind names are there, load and are not silent (peak over
##               -20 dBFS, RMS over -45 dBFS)
##   platforms   every station of every ride, each way it is stopped at, has its player, and the
##               station has a board; stations under the land and in the open are both found when
##               the map has both (the count is printed)
##   for a train  over WATCH seconds every announcement that sounded had a train there: an arrival
##               chime with the next train arrive_s away (within 0.6 s), a doors chime or closing
##               warning with a train standing at that platform; and each of the three sounded at
##               least once, and on every platform the file of its kind (under or open)
##   words       sampled every 0.25 s: a board's top row is its station's title when no train is
##               within arrive_s of it either way and none stands there, and the announcement's
##               words otherwise; the arrival's and the closing words were each seen on a board
##               (a board wrong at two looks running, 0.25 s apart: it is written every 0.25 s)
## Made faults: --metro-voice-break=idle (chimes with no train: "for a train" FAILS),
## --metro-voice-break=missing (a station has no player: "platforms" FAILS). Ends
## METRO_VOICE: PASS or FAIL.

const MetroSoundTool := preload("res://tools/metro_sound.gd")
const VERDICTS := 4
const WATCH := 70.0

var main: Node
var mv: Node
var failed: Array = []
var said := 0
var plays: Array = []           # [key, what, next_at, ok, file]
var _was_wrong: Dictionary = {}  # board label name -> it was wrong at the last look (a board is written every 0.25 s, so one look may read it a refresh behind)


func run(m: Node) -> void:
	main = m
	mv = main.metro_voice
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	await _until(func(): return mv.made and main.trains.clock_known(), 90.0)
	if not mv.made:
		print("CHECK FAIL: metro_voice: no line came up (core/trains.gd found no lines on the map)")
		failed.append("line")
		_finish()
		return
	_files()
	_platforms()
	Hooks.on("metro_announce", _heard)
	var words_seen := {}
	var words_bad: Array = []
	var t := 0.0
	var next_look := 0.0
	while t < WATCH:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if t >= 1.0 and t >= next_look:     # (from 1 s in: the boards are written every 0.25 s, and a first look at physics frame 10 read words written before the voice was made)
			next_look = t + 0.25
			_words(words_seen, words_bad)
	_for_a_train()
	var lack: Array = []
	for ev: String in ["arrive", "closing"]:
		if not words_seen.has(ev):
			lack.append(ev)
	_verdict("words", words_bad.is_empty() and lack.is_empty(), "boards sampled for %.0f s; announcements seen on a board: %s%s%s" % [WATCH,
		", ".join(words_seen.keys()), "" if lack.is_empty() else ". NEVER SEEN: " + ", ".join(lack),
		"" if words_bad.is_empty() else ". WRONG (%d): %s" % [words_bad.size(), "; ".join(words_bad.slice(0, 4))]])
	_finish()


func _files() -> void:
	var bad: Array = []
	var told: Array = []
	var conf: Dictionary = mv.platforms.values()[0]["conf"] if not mv.platforms.is_empty() else mv.DEFAULT
	for ev: String in ["arrive", "doors", "closing"]:
		for kind: String in ["under", "open"]:
			var key := "%s_%s" % [ev, kind]
			var path := "res://mods/base/".path_join(str(conf[key]))
			if not FileAccess.file_exists(path) or not load(path) is AudioStream:
				bad.append("%s missing or does not load (%s)" % [key, path])
				continue
			var lv := MetroSoundTool.wav_levels(path)
			told.append("%s %.1f s peak %.1f RMS %.1f" % [key, (load(path) as AudioStream).get_length(), lv.x, lv.y])
			if lv.x < -20.0 or lv.y < -45.0:
				bad.append("%s silent or nearly" % key)
	_verdict("files", bad.is_empty(), "; ".join(told) + ("" if bad.is_empty() else ". WRONG: " + ", ".join(bad)))


func _platforms() -> void:
	var trains = main.trains
	var bad: Array = []
	var under := 0
	var open := 0
	var count := 0
	for ride: String in trains.circuits:
		var c: Dictionary = trains.circuits[ride]
		for s: Dictionary in trains.lines._line(ride)["stations"]:
			var has_board := false
			for b: Array in trains.boards:
				if b[1] == ride and b[2] == s["name"] and is_instance_valid(b[0]):
					has_board = true
			if not has_board:
				bad.append("%s has no board" % s["name"])
			var p: Vector3 = trains.lines.place_at(ride, float(s["dist"]))
			if trains.lines.under_at(p + Vector3.UP * 1.5).is_empty():
				open += 1
			else:
				under += 1
			for leg: String in ["out", "back"]:
				var stops := false
				for seg: Dictionary in c["segs"]:
					if seg["kind"] == "dwell" and seg["station"] == s["name"] and seg["leg"] == leg:
						stops = true
				if not stops:
					continue
				count += 1
				var pf: Dictionary = mv.platforms.get("%s|%s|%s" % [ride, s["name"], leg], {})
				if pf.is_empty() or not is_instance_valid(pf["player"]):
					bad.append("%s (%s) has no chime" % [s["name"], leg])
	_verdict("platforms", bad.is_empty() and count > 0, "%d platforms (station and way) at %d stations under the land and %d in the open, %d players%s" % [count,
		under, open, mv.platforms.size(), "" if bad.is_empty() else ". WRONG: " + ", ".join(bad)])


func _heard(info: Dictionary) -> void:
	var key := "%s|%s|%s" % [info["line"], info["station"], info["leg"]]
	var pf: Dictionary = mv.platforms.get(key, {})
	if pf.is_empty():
		plays.append([key, info["what"], INF, false, ""])
		return
	var nxt: float = main.trains.next_at(info["line"], info["station"], info["leg"])
	var ok := false
	if info["what"] == "arrive":
		ok = absf(nxt - float(pf["conf"]["arrive_s"])) <= 0.6
	else:
		ok = nxt == 0.0
	var file := str((pf["player"] as AudioStreamPlayer3D).stream.resource_path) if (pf["player"] as AudioStreamPlayer3D).stream != null else ""
	var want := "_under" if pf["under"] else "_open"
	plays.append([key, info["what"], nxt, ok and file.contains(want), file.get_file()])


func _for_a_train() -> void:
	var by := {"arrive": 0, "doors": 0, "closing": 0}
	var wrong: Array = []
	var kinds := {}
	for p: Array in plays:
		by[p[1]] = int(by.get(p[1], 0)) + 1
		kinds[str(p[4]).get_slice("_", 2)] = true
		if not p[3]:
			wrong.append("%s %s with the next train %s s off (%s)" % [p[0], p[1], "%.1f" % p[2], p[4]])
	var none: Array = []
	for ev: String in by:
		if int(by[ev]) == 0:
			none.append(ev)
	_verdict("for a train", wrong.is_empty() and none.is_empty(), "%d announcements in %.0f s: %d arrivals, %d doors, %d closing; files of kinds %s%s%s" % [plays.size(), WATCH,
		by["arrive"], by["doors"], by["closing"], ", ".join(kinds.keys()), "" if none.is_empty() else ". NEVER: " + ", ".join(none),
		"" if wrong.is_empty() else ". WITH NO TRAIN (%d): %s" % [wrong.size(), "; ".join(wrong.slice(0, 4))]])


func _words(seen: Dictionary, bad: Array) -> void:
	var trains = main.trains
	for b: Array in trains.boards:
		if not is_instance_valid(b[0]):
			continue
		var top: String = (b[0] as Label3D).text.get_slice("\n", 0)
		var near := false
		var conf: Dictionary = mv.DEFAULT
		for leg: String in ["out", "back"]:
			var pf: Dictionary = mv.platforms.get("%s|%s|%s" % [b[1], b[2], leg], {})
			if pf.is_empty():
				continue
			conf = pf["conf"]
			var nxt: float = trains.next_at(b[1], b[2], leg)
			if nxt <= float(conf["arrive_s"]) - 0.3:
				near = true
		var quiet: bool = true
		for leg: String in ["out", "back"]:
			var pf: Dictionary = mv.platforms.get("%s|%s|%s" % [b[1], b[2], leg], {})
			if not pf.is_empty() and trains.next_at(b[1], b[2], leg) <= float(pf["conf"]["arrive_s"]) + 0.3:
				quiet = false
		for ev: String in ["arrive", "doors", "closing"]:
			var w: String = str(conf["words"][ev]).get_slice("{", 0).strip_edges()
			if w != "" and top.contains(w):
				seen[ev] = true
		var lname := String((b[0] as Label3D).name)
		var wrong: bool = (near and top == str(b[3])) or (quiet and top != str(b[3]))
		var again: bool = wrong and _was_wrong.get(lname, false)
		_was_wrong[lname] = wrong
		if not again:
			continue
		if near and top == str(b[3]):
			bad.append("%s showed its title with a train there or near (next out %.2f s, back %.2f s; the voice says \"%s\")" % [b[2],
				trains.next_at(b[1], b[2], "out"), trains.next_at(b[1], b[2], "back"), mv.board_words(b[1], b[2])] + " label %s \"%s\" frame %d" % [(b[0] as Label3D).name, (b[0] as Label3D).text.replace("\n", " / "), Engine.get_physics_frames()])
		elif quiet and top != str(b[3]):
			bad.append("%s showed \"%s\" with no train near (next out %.2f s, back %.2f s; the voice says \"%s\"; the clock %.2f)" % [b[2], top,
				trains.next_at(b[1], b[2], "out"), trains.next_at(b[1], b[2], "back"), mv.board_words(b[1], b[2]), trains.now()])


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CHECK %s: metro_voice %s: %s" % ["ok" if ok else "FAIL", what, text])


func _finish() -> void:
	if said != VERDICTS and not failed.has("line"):
		failed.append("count")
		print("CHECK FAIL: metro_voice: %d verdicts given, %d expected (a step did not run)" % [said, VERDICTS])
	print("METRO_VOICE: ", "PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed))
	await get_tree().create_timer(0.5).timeout
	get_tree().quit()
