extends Node
## Check: the weather (Ada's design, Iteration 287), both halves. Each step of Part 12 adds a part:
##     host:  -- --host --weathers=day --seed=1 --port=P
##     guest: -- --join=127.0.0.1 --weathers=day --port=P   (a few seconds after the host)
##
## =day, WS1 (rule W2): the day's number and the seed (core/main.gd: clock_on, add_days, begin_clock;
## core/home_bed.gd: wake). The host waits for the guest, then:
##   D1 a world begun: Net.shared["day"] is 0, and the seed is shared with when the world was born
##      (--seed=1: seed 1, born on day 0 at the tests' 13:00)
##   D2 the moving clock run fast across midnight (23:30, a day in 1.2 s) adds one day, and only one
##   D3 a bed's jump from 23:00 to 07:00 adds one; a bed's jump from 03:00 to 07:00 adds none
##   D4 the hour dragged back in the rules (20:00, then 03:00, as the rules panel sets it) adds none
##   D5 the real clock: a change of date adds one (the date last read made a day old), and the next
##      reading, the same date, adds none
##   D6 kept with a saved world: written to the world file (under user://worlds/_test_weathers_<port>/,
##      taken away after), the day and seed in it; read back (the day in memory spoiled first) by a new
##      begin, the same day and seed shared again
##   G1 the guest saw the day go 0, 1, 2, 3 in that order, ending at the host's number, and the same
##      seed and birth (it reports to the host, which prints it)
## `--weathers-break=bed` on the host leaves the bed's count out (home_bed.no_count): D3 must FAIL,
## and with it G1.

var main: Node
var mode := "day"
var brk := ""
var port := 0
var failed := 0
var checks := 0
var _guest_said := ""
var _guest_ok := false
var _seen: Array = []                    # guest: every day number shared, in order


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--weathers="):
			mode = arg.get_slice("=", 1)
		elif arg.begins_with("--weathers-break="):
			brk = arg.get_slice("=", 1)
		elif arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
	if mode != "day":
		print("WEATHERS: FAIL (no part called '%s' yet; =day is WS1)" % mode)
		get_tree().quit(1)
		return
	if not multiplayer.is_server():
		Net.shared_changed.connect(func(key, v):
			if key == "day":
				_seen.append(int(v)))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("WEATHERS %s %s" % [what, "PASS" if ok else "FAILED"])


func _day() -> int:
	return int(Net.shared.get("day", -1))


func _hour() -> float:
	return float(Rules.get_value("base:time_of_day", 13.0))


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _host() -> void:
	if brk == "bed":
		main.home_bed.no_count = true
	var started := Time.get_ticks_msec()
	while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - started < 60000:
		await get_tree().physics_frame
	if multiplayer.get_peers().is_empty():
		_check(false, "G0 no guest came in 60 s")
		_end()
		return
	await _wait(3.0)                     # (the guest's body in, and everything shared reached it)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:real_clock", false)

	# D1: a world begun
	var sd = Net.shared.get("seed")
	var seed_ok: bool = sd is Dictionary and int(sd.get("seed", -1)) == (main.seed_arg if main.seed_arg >= 0 else int(sd.get("seed", -1))) \
		and sd.get("born") is Array and int(sd["born"][0]) == 0 and is_equal_approx(float(sd["born"][1]), 13.0)
	_check(_day() == 0 and seed_ok, "D1 a world begun: day %d (0), seed %s" % [_day(), str(sd)])

	# D2: the moving clock across midnight
	Rules.set_value("base:time_of_day", 23.5)
	Rules.set_value("base:day_length", 0.02)       # (minutes a day: 1.2 s, so one tick of the clock is 20 hours)
	started = Time.get_ticks_msec()
	while _day() < 1 and Time.get_ticks_msec() - started < 5000:
		await get_tree().process_frame
	Rules.set_value("base:day_length", 0.0)
	var after := _hour()
	await _wait(1.5)
	_check(_day() == 1 and after < 23.5, "D2 the moving clock across midnight: day %d (1), the hour %.2f" % [_day(), after])

	# D3: a bed's jump
	Rules.set_value("base:time_of_day", 23.0)
	var woke: float = main.home_bed.wake({"wake": 7.0})
	var d_night := _day()
	Rules.set_value("base:time_of_day", 3.0)
	main.home_bed.wake({"wake": 7.0})
	_check(d_night == 2 and _day() == 2 and is_equal_approx(woke, 7.0) and is_equal_approx(_hour(), 7.0),
		"D3 a bed's jump: 23:00 to 07:00 day %d (2), 03:00 to 07:00 day %d (2)" % [d_night, _day()])

	# D4: the hour dragged back in the rules
	Rules.set_value("base:time_of_day", 20.0)
	await _wait(1.2)
	Rules.set_value("base:time_of_day", 3.0)
	await _wait(2.5)
	_check(_day() == 2, "D4 the hour dragged back in the rules: day %d (2)" % _day())

	# D5: the real clock's change of date
	Rules.set_value("base:real_clock", true)
	main.real_date = "2000-01-01"
	started = Time.get_ticks_msec()
	while _day() < 3 and Time.get_ticks_msec() - started < 4000:
		await get_tree().process_frame
	var d_date := _day()
	await _wait(2.5)
	Rules.set_value("base:real_clock", false)
	Rules.set_value("base:time_of_day", 13.0)
	_check(d_date == 3 and _day() == 3, "D5 the real clock: a new date day %d (3), the same date after day %d (3)" % [d_date, _day()])

	# D6: kept with a saved world, and read back
	var ws: Node = main.world_save
	var folder := "user://worlds/_test_weathers_%d/" % port
	ws.folder = folder
	ws.keep = true
	var wrote: bool = ws.save()
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(folder + "world.json")) if wrote else null
	var in_file: bool = parsed is Dictionary and parsed.get("clock") is Dictionary and int(parsed["clock"].get("day", -1)) == 3 \
		and int(parsed["clock"].get("seed", -1)) == int(Net.shared["seed"]["seed"])
	ws.data["clock"]["day"] = 99           # (spoiled in memory: what comes back must be the file's)
	ws.restart(main.map_id)
	main.begin_clock()
	var back := _day()
	var seed_back := int(Net.shared["seed"]["seed"])
	_check(wrote and in_file and back == 3 and seed_back == int(sd["seed"]),
		"D6 kept with a saved world: written %s, in the file %s, read back day %d (3), seed %d" % [wrote, in_file, back, seed_back])
	ws.keep = false
	for f in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(folder + f)
	DirAccess.remove_absolute(folder)

	# G1: what the guest saw
	await _wait(1.0)
	Net.share("weathers", {"day": _day(), "seed": sd})
	started = Time.get_ticks_msec()
	while _guest_said == "" and Time.get_ticks_msec() - started < 15000:
		await get_tree().physics_frame
	_check(_guest_ok, "G1 the guest: %s" % (_guest_said if _guest_said != "" else "no report in 15 s"))
	_end()


func _end() -> void:
	print("WEATHERS: ", "PASS (%d verdicts)" % checks if failed == 0 else "FAIL (%d of %d)" % [failed, checks])
	await _wait(2.0)                     # (the guest leaves first: a host gone under it is a link lost)
	get_tree().quit(0 if failed == 0 else 1)


@rpc("any_peer", "reliable")
func _report(ok: bool, text: String) -> void:
	if multiplayer.is_server():
		_guest_ok = ok
		_guest_said = text


func _guest() -> void:
	var started := Time.get_ticks_msec()
	while not Net.shared.has("weathers") and Time.get_ticks_msec() - started < 120000:
		await get_tree().physics_frame
	var want = Net.shared.get("weathers", {})
	var steps: Array = []
	for d in _seen:
		if steps.is_empty() or steps[-1] != d:
			steps.append(d)
	var ok: bool = want is Dictionary and steps == [0, 1, 2, 3] and _day() == int(want.get("day", -2)) \
		and str(Net.shared.get("seed")) == str(want.get("seed"))
	var text := "saw the days %s (0, 1, 2, 3), now %d, the host's %s; seed %s" % [str(steps), _day(), str(want.get("day", "?")), str(Net.shared.get("seed"))]
	print("WEATHERS guest %s %s" % [text, "PASS" if ok else "FAILED"])
	_report.rpc_id(1, ok, text)
	await _wait(0.3)
	get_tree().quit(0 if ok else 1)
