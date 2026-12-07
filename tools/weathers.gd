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
##
## =people, WS5: the weather on foot, in tools/weathers_people.gd (its header lists P1 to P6).
##
## =sums (or --weathers alone), WS2 (rules W1, W4, W6): core/weather.gd's sums against the numbers
## tools/weather.py makes from the files' own text (python3, run from here; never the game's reader).
## The host (--seed=1) waits for the guest, then:
##   S0 the pin: a test stands under a clear sky (the rule base:weather off, the hold 0) and the
##      record now is clear's
##   S1 the worked day of Iteration 287, Part 3 (seed 1, born on day 0 at 16:30): weather days 0
##      and 1, spell for spell, and the first draw of each, 0.927811 and 0.630815
##   S2 thirty days of spells (seed 7, born on day 0 at 13:00), the same as the Python's
##   S3 the blend at the middle of a turn: the whole record
##   S4 the wet after rain, and after a dry spell that followed rain
##   S5 every record at 390 moments over three days, two seeds (every number within 1e-9)
##   S6 the long run, 20 seeds of 500 days: each state's share of the spells the same as the
##      Python's, every state met, none ever entered outside its "hours"; the shares printed
##   S7 clear changes nothing (W6): the record with the rule off is every number's identity (light,
##      sun, people, cars, seen 1; rain, sight, wind, thunder, umbrellas, wet 0; lamps off; the
##      cloud looks/sky.json's), the same as the Python's
##   S8 a mod's chain.json naming only "start" replaces that key and nothing else
##   S9 the rule "Weather: hold" at 5 holds a storm, the same record as the Python's; the names
##      --weather= takes count the same way
##   G1 the guest, the rule on at 06:15 (seed 1: the middle of the turn from drizzle into rain): its record and its SYNC weather line the same as the host's
##   G2 the guest, the hold set to 4 by the host: its record says rain, as the host's
## `--weathers-break=random` on the host draws with Godot's random numbers in place of the hash
## (Weather.godot_random): S1 to S6, S8, G1 and G2 must FAIL (S0, S7 and S9 make no draw).
##
## =light, WS3 (Part 4, Part 5, rules W5 to W7): core/weather_keeper.gd, the light's one place
## (core/main.gd apply_light), core/haze.gd. The host waits for the guest and for the city, then,
## at 13:00, holds each state for SETTLE seconds (the keeper's easing done):
##   L0 clear is today's game (W6): nothing hidden, the haze its old self (begins at R / 4, ends at
##      R - 5, 0.8 thick, the sky untouched), the light the hour's alone, the lamps off; squares counted
##   L1 a storm: the ambient light, the sun and the lamps (on) against states.json read as text
##   L2 rain: the haze ends at its sight (450 m); squares counted
##   L3 fog: the haze ends at 140 m, 1.0 thick, the sky takes it; squares counted, some hidden
##   L4 nothing within S is hidden, in rain and in fog (every hidden piece's nearest edge past S)
##   L5 a ray still meets a hidden square's solid (the world is whole, W7)
##   L6 the keeper's step: under 0.3 ms a frame on average, in fog (the worst printed)
##   L7 back to clear: everything the keeper hid is seen again, the haze and light as at L0
##   G1 the guest, in the storm: the same light and lamps against the file
##   G2 the guest, in rain and then in fog: its haze ends at S and nothing within S is hidden
## `--weathers-break=hide` (on both) hides from S - 50 in place of S + 60: L4 and G2 must FAIL.
##
## `--weathers=sound` (WS6), the host's alone, on a map with a line under the land (base:region):
## tools/weathers_sound.gd, its verdicts N0 to N6 written there; `--weathers-break=delay` (thunder at
## its flash) must FAIL at N5.
##
## =grip, WS4: a car's grip in the wet, host and guest; tools/weathers_grip.gd says its verdicts
## (R0 to R4, G1, G2) and its break (--weathers-break=host on the host, which tells the guest).
## =people, WS5: tools/weathers_people.gd says what it checks. =car, WS8: tools/weathers_car.gd
## (wipers, spray, the roof's question W10 and the umbrella under a roof).
##
## =bolt, WS7: lightning, host and guest; tools/weathers_bolt.gd says its verdicts (B0 to B4, G1)
## and its break (--weathers-break=clock on the host, which tells the guest: its clock a second out).

const Weather := preload("res://core/weather.gd")

var main: Node
var mode := "sums"
var _guest_reports: Array = []        # host: what the guest said, in order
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
	if mode == "people" or mode == "car":     # WS5: the weather on foot (tools/weathers_people.gd); WS8: on a car (tools/weathers_car.gd)
		var part: Node = load("res://tools/weathers_%s.gd" % mode).new()
		part.name = "People" if mode == "people" else "Car"     # (the same path on both, for the guest's report)
		add_child(part)
		part.run(m)
		return
	if mode == "bolt":                       # WS7, its own file: tools/weathers_bolt.gd says what it checks
		var bolt: Node = load("res://tools/weathers_bolt.gd").new()
		bolt.name = "Bolt"                   # (the same path on both, for the two machines' calls)
		add_child(bolt)
		bolt.run(main, brk)
		return
	if mode == "grip":                       # WS4, its own file: tools/weathers_grip.gd says what it checks
		var grip: Node = load("res://tools/weathers_grip.gd").new()
		grip.name = "Grip"                   # (the same path on both, for the two machines' calls)
		add_child(grip)
		grip.run(main, brk)
		return
	if mode != "day" and mode != "sums" and mode != "light" and mode != "sound":
		print("WEATHERS: FAIL (no part called '%s' yet; =day is WS1, =sums WS2, =light WS3, =sound WS6, =grip WS4, =people WS5, =bolt WS7)" % mode)
		get_tree().quit(1)
		return
	if not multiplayer.is_server():
		Net.shared_changed.connect(func(key, v):
			if key == "day":
				_seen.append(int(v)))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if mode == "sums":
		if multiplayer.is_server():
			await _host_sums()
		else:
			await _guest_sums()
		return
	if mode == "sound":                  # WS6: the host's alone (tools/weathers_sound.gd)
		var part: Node = load("res://tools/weathers_sound.gd").new()
		add_child(part)
		await part.run(main, self)
		return
	if mode == "light":
		if brk == "hide":
			main.weather_keeper.hide_shift = -110.0
		if multiplayer.is_server():
			await _host_light()
		else:
			await _guest_light()
		return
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
		_guest_reports.append([ok, text])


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


# --- =sums, WS2 ---

## Two records the same: every key, strings and flags equal, numbers within 1e-9 (of 1, or of the number).
func _same(a: Dictionary, b: Dictionary) -> bool:
	if a.size() != b.size():
		return false
	for k in a:
		if not b.has(k):
			return false
		var x = a[k]
		var y = b[k]
		if x is String or y is String or x is bool or y is bool:
			if str(x) != str(y):
				return false
		elif absf(float(x) - float(y)) > 1e-9 * maxf(1.0, absf(float(y))):
			return false
	return true


func _brief(r: Dictionary) -> String:
	return "%s from %s at %.2f, rain %.3f, sight %.1f, wet %.4f, light %.3f, lamps %s" % [r.get("state"), r.get("last"), float(r.get("blend", -1)),
		float(r.get("rain", -1)), float(r.get("sight", -1)), float(r.get("wet", -1)), float(r.get("light", -1)), str(r.get("lamps"))]


## tools/weather.py's numbers (one JSON object on its output), or {} if it could not be run.
func _python() -> Dictionary:
	var said: Array = []
	var code := -1
	for python in ["python3", "python"]:
		said = []
		code = OS.execute(python, [ProjectSettings.globalize_path("res://tools/weather.py")], said, true)
		if code != -1 and code != 127:
			break
	var parsed = JSON.parse_string("\n".join(said)) if code == 0 else null
	return parsed if parsed is Dictionary else {}


func _host_sums() -> void:
	# S0: the pin, before anything here changes a rule
	var pinned_rule := float(Rules.get_value(Weather.RULE, -1.0))
	var pinned_hold := int(Rules.get_value(Weather.HOLD, -1))
	var now0 := Weather.now()
	if brk == "random":
		Weather.godot_random = true
	var started := Time.get_ticks_msec()
	while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - started < 60000:
		await get_tree().physics_frame
	if multiplayer.get_peers().is_empty():
		_check(false, "G0 no guest came in 60 s")
		_end()
		return
	await _wait(3.0)
	var py := _python()
	if py.is_empty():
		_check(false, "P0 tools/weather.py gave no numbers (is python3 on the path?)")
		_end()
		return
	var f := Weather.files()
	_check(pinned_rule == 0.0 and pinned_hold == 0 and now0["state"] == "clear" and _same(now0, Weather.clear_record(f)),
		"S0 the pin: the rule %s (0), the hold %d (0), now %s" % [pinned_rule, pinned_hold, now0["state"]])

	# S1: the worked day
	var born := [0, 16.5]
	var d0: Dictionary = Weather.day_states(f, 1, born, 0)
	var d1: Dictionary = Weather.day_states(f, 1, born, 1)
	var draws := [snappedf(d0["draws"][0], 0.000001), snappedf(d1["draws"][0], 0.000001)]
	var want_draws: Array = py["first_draws"]
	var draws_ok: bool = absf(draws[0] - 0.927811) < 1e-6 and absf(draws[1] - 0.630815) < 1e-6 \
		and absf(draws[0] - float(want_draws[0])) < 1e-6 and absf(draws[1] - float(want_draws[1])) < 1e-6
	_check(d0["states"] == py["worked"][0] and d1["states"] == py["worked"][1] and draws_ok,
		"S1 the worked day: day 0 %s; day 1 %s; first draws %.6f, %.6f (0.927811, 0.630815)" % [", ".join(d0["states"]), ", ".join(d1["states"]), draws[0], draws[1]])

	# S2: thirty days
	var thirty_bad := 0
	for d in 30:
		if Weather.day_states(f, 7, [0, 13.0], d)["states"] != py["thirty"][d]:
			thirty_bad += 1
	_check(thirty_bad == 0, "S2 thirty days of spells, seed 7: %d of 30 days differ from the Python's" % thirty_bad)

	# S3, S4: the blend, the wet
	for part in [["S3 the blend at the middle of a turn", "mid"], ["S4 the wet after rain", "wet_rain"], ["S4 the wet after a dry spell", "wet_dry"]]:
		var e: Dictionary = py[part[1]]
		var seed := 1 if part[1] == "mid" else 7
		var b: Array = born if part[1] == "mid" else [0, 13.0]
		var got := Weather.record(f, seed, b, int(e["day"]), float(e["hour"]))
		_check(_same(got, e["record"]), "%s (day %d, %.2f): %s; the Python's %s" % [part[0], int(e["day"]), float(e["hour"]), _brief(got), _brief(e["record"])])

	# S5: every record at many moments
	var bad := 0
	var first_bad := ""
	for e: Dictionary in py["samples"]:
		var got := Weather.record(f, int(e["seed"]), e["born"], int(e["day"]), float(e["hour"]))
		if not _same(got, e["record"]):
			bad += 1
			if first_bad == "":
				first_bad = "; first at seed %d day %d %.2f: %s, the Python's %s" % [int(e["seed"]), int(e["day"]), float(e["hour"]), _brief(got), _brief(e["record"])]
	_check(bad == 0, "S5 every record at %d moments: %d differ%s" % [py["samples"].size(), bad, first_bad])

	# S6: the long run
	var t0 := Time.get_ticks_msec()
	var counts := {}
	var outside := 0
	var hours: Dictionary = f["chain"].get("hours", {})
	var anchor := float(f["chain"].get("anchor", 4.0))
	var spell := float(f["chain"].get("spell", 2.0))
	var lf := Weather.make_files(f["states"], f["chain"], f["clouds"])
	for seed in range(1, 21):
		for d in 500:
			var sts: Array = Weather.day_states(lf, seed, [0, 16.5], d)["states"]
			for k in sts.size():
				counts[sts[k]] = int(counts.get(sts[k], 0)) + 1
				if hours.has(sts[k]) and not Weather.inside(hours[sts[k]], fposmod(anchor + k * spell, 24.0)):
					outside += 1
	var total := 0
	for k in counts:
		total += counts[k]
	var shares_ok := outside == 0 and int(py["outside"]) == 0
	var listed: Array = []
	for name in (f["states"]["states"] as Dictionary).keys():
		var share := float(counts.get(name, 0)) / maxf(total, 1)
		listed.append("%s %.1f %%" % [name, share * 100.0])
		if share <= 0.0 or absf(share - float(py["shares"].get(name, -1.0))) > 1e-12:
			shares_ok = false
	_check(shares_ok, "S6 the long run, 20 seeds of 500 days (%d ms): %s; outside their hours %d (0); days with rain %.1f %%, a storm %.1f %% (the Python's)" % [
		Time.get_ticks_msec() - t0, ", ".join(listed), outside, float(py["days"]["rain"]) * 100.0, float(py["days"]["storm"]) * 100.0])

	# S7: clear changes nothing
	var cr := Weather.clear_record(f)
	var ident: bool = cr["light"] == 1.0 and cr["sun"] == 1.0 and cr["on_foot"] == 1.0 and cr["cars"] == 1.0 and cr["seen"] == 1.0 \
		and cr["rain"] == 0.0 and cr["sight"] == 0.0 and cr["wind"] == 0.0 and cr["thunder"] == 0.0 and cr["umbrellas"] == 0.0 \
		and cr["wet"] == 0.0 and cr["lamps"] == false and cr["wipers"] == 0 and is_equal_approx(float(cr["cloud"]), float(py["clouds"]))
	Rules.set_value(Weather.RULE, false)
	var off := Weather.at(1, born, 0, 6.25)              # (drizzle into rain, with the rule on)
	_check(ident and _same(off, cr) and _same(off, py["off"]) and _same(cr, py["clear"]),
		"S7 clear changes nothing: the rule off at 06:15 gives %s; every number its identity %s; cloud %.2f (looks/sky.json's)" % [_brief(off), ident, float(cr["cloud"])])

	# S8: a mod's file replacing one key
	var mod_chain: Dictionary = py["mod_chain"]
	var mf := Weather.make_files(f["states"], Weather.merged([f["chain"], mod_chain]), f["clouds"])
	var md: Array = Weather.day_states(mf, 1, [0, 0.0], 0)["states"]
	var kept: bool = mf["chain"]["then"] == f["chain"]["then"] and mf["chain"]["hours"] == f["chain"]["hours"] and float(mf["chain"]["spell"]) == float(f["chain"]["spell"])
	_check(md == py["modded"]["day0"] and kept and md[0] == "fog",
		"S8 a mod's chain.json naming only start (%s): day 0 %s, the other keys the base's %s" % [str(mod_chain["start"]), ", ".join(md), kept])

	# S9: held
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, 5)
	var h := Weather.at(1, born, 0, 13.0)
	_check(Weather.held() == "storm" and Weather.hold_number("storm") == 5 and Weather.hold_number("fog") == 6 and h["state"] == "storm" and _same(h, py["held"]),
		"S9 held at 5: %s; storm is %d, fog %d (5, 6)" % [_brief(h), Weather.hold_number("storm"), Weather.hold_number("fog")])

	# G1, G2: the guest
	Rules.set_value(Weather.HOLD, 0)
	Rules.set_value("base:time_of_day", 6.25)
	await _wait(2.0)
	Net.share("weathers", {"phase": 1, "sync": Weather.sync_text(), "record": Weather.now()})
	started = Time.get_ticks_msec()
	while _guest_reports.size() < 1 and Time.get_ticks_msec() - started < 15000:
		await get_tree().physics_frame
	_check(_guest_reports.size() >= 1 and _guest_reports[0][0], "G1 the guest at 06:15: %s" % (_guest_reports[0][1] if _guest_reports.size() >= 1 else "no report in 15 s"))
	Rules.set_value(Weather.HOLD, 4)
	await _wait(2.0)
	Net.share("weathers", {"phase": 2, "sync": Weather.sync_text(), "record": Weather.now()})
	started = Time.get_ticks_msec()
	while _guest_reports.size() < 2 and Time.get_ticks_msec() - started < 15000:
		await get_tree().physics_frame
	_check(_guest_reports.size() >= 2 and _guest_reports[1][0], "G2 the guest, held at 4: %s" % (_guest_reports[1][1] if _guest_reports.size() >= 2 else "no report in 15 s"))
	Rules.set_value(Weather.RULE, false)
	Rules.set_value(Weather.HOLD, 0)
	Rules.set_value("base:time_of_day", 13.0)
	_end()


func _guest_sums() -> void:
	for phase in [1, 2]:
		var started := Time.get_ticks_msec()
		while not (Net.shared.get("weathers") is Dictionary and int(Net.shared["weathers"].get("phase", 0)) == phase) and Time.get_ticks_msec() - started < 120000:
			await get_tree().physics_frame
		await _wait(0.5)                     # (the rules sent with it, in order)
		var want = Net.shared.get("weathers", {})
		var mine := Weather.now()
		var sync := Weather.sync_text()
		var ok: bool = want is Dictionary and _same(mine, want.get("record", {})) and sync == str(want.get("sync", "")) \
			and (phase != 1 or (mine["state"] == "rain" and mine["last"] == "drizzle" and is_equal_approx(float(mine["blend"]), 0.5))) \
			and (phase != 2 or mine["state"] == "rain")
		var text := "%s, SYNC weather %s; the host's %s, %s" % [_brief(mine), sync, _brief(want.get("record", {})) if want is Dictionary else "?", str(want.get("sync", "?")) if want is Dictionary else "?"]
		print("WEATHERS guest %d %s %s" % [phase, text, "PASS" if ok else "FAILED"])
		_report.rpc_id(1, ok, text)
	await _wait(0.3)
	get_tree().quit(0)


# --- =light, WS3 ---

const SETTLE := 7.0

## states.json as text (never through the game's reader): a state's key, or clear's.
func _file_state(state: String) -> Dictionary:
	var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/weather/states.json"))
	return parsed.get("states", {}).get(state, {}) if parsed is Dictionary else {}


## The light at 13:00 against the file, for a state: [ok, text].
func _light_says(state: String) -> Array:
	const Daylight := preload("res://core/daylight.gd")
	var st := _file_state(state)
	var curve := Daylight.curve(Mods.rules.get("base:time_of_day", {}))
	var hour := _hour()
	var day := Daylight.light(hour, curve) * float(st.get("light", 1.0))
	var want_amb: Color = main.NIGHT_AMBIENT.lerp(main.DAY_AMBIENT, day)
	var want_sun := Daylight.sun_height(hour, curve) * float(st.get("sun", 1.0))
	var want_lamps: bool = Daylight.lamps_on(hour, curve) or day < float(curve["lamps_below"]) or bool(st.get("lamps", false))
	var amb: Color = main.env.ambient_light_color
	var ok: bool = amb.is_equal_approx(want_amb) and absf(main.sun.light_energy - want_sun) < 1e-4 \
		and Daylight.lamps == want_lamps and absf(main.env.background_energy_multiplier - (0.05 + 0.95 * day)) < 1e-4
	return [ok, "%s at %.2f: ambient %s (want %s), sun %.3f (want %.3f), lamps %s (want %s)" % [state, hour,
		_col(amb), _col(want_amb), main.sun.light_energy, want_sun, str(Daylight.lamps), str(want_lamps)]]


func _col(c: Color) -> String:
	return "(%.3f, %.3f, %.3f)" % [c.r, c.g, c.b]


## Every piece the keeper hides is wholly past S: [ok, text].
func _none_within(s: float) -> Array:
	var keeper: Node = main.weather_keeper
	var eye = keeper.eye()
	if eye == null:
		return [false, "no eye (no camera, no player)"]
	var nearest := INF
	var bad := 0
	for node in keeper.hidden:
		var gap: float = keeper.rect_gap(keeper.hidden[node][2], eye)
		nearest = minf(nearest, gap)
		if gap <= s:
			bad += 1
	return [bad == 0, "%d hidden, %d of them within S %.0f m; the nearest hidden %.1f m off" % [keeper.hidden.size(), bad, s, nearest]]


func _counts_text() -> String:
	var c: Dictionary = main.weather_keeper.counts()
	return "near %d drawn / %d hidden, middle %d / %d, far groups %d / %d" % [c["near"][0], c["near"][1], c["middle"][0], c["middle"][1], c["far"][0], c["far"][1]]


func _hold(state: String) -> void:
	Rules.set_value(Weather.RULE, state != "clear")
	Rules.set_value(Weather.HOLD, Weather.hold_number(state) if state != "clear" else 0)
	await _wait(SETTLE)


func _haze_is_old(view: float) -> bool:
	var keeper: Node = main.weather_keeper
	var haze: Node = main.haze
	return keeper.hidden.is_empty() and is_inf(haze.hide_beyond) and absf(main.env.fog_depth_begin - view * 0.25) < 1e-3 \
		and absf(main.env.fog_depth_end - (view - 5.0)) < 0.5 and absf(main.env.fog_density - 0.8) < 1e-3 and main.env.fog_sky_affect == 0.0


func _haze_text() -> String:
	return "haze %.0f to %.1f m, %.2f thick, sky %.2f, hidden %d" % [main.env.fog_depth_begin, main.env.fog_depth_end,
		main.env.fog_density, main.env.fog_sky_affect, main.weather_keeper.hidden.size()]


func _ask_guest(what: Dictionary) -> void:
	_guest_said = ""
	_guest_ok = false
	Net.share("weathers", what)
	var started := Time.get_ticks_msec()
	while _guest_said == "" and Time.get_ticks_msec() - started < 15000:
		await get_tree().physics_frame


func _host_light() -> void:
	var started := Time.get_ticks_msec()
	while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - started < 60000:
		await get_tree().physics_frame
	if multiplayer.get_peers().is_empty():
		_check(false, "G0 no guest came in 60 s")
		_end()
		return
	var city: Node = main.city
	started = Time.get_ticks_msec()
	while (city._to_build.size() > 0 or city._up.size() < 9) and Time.get_ticks_msec() - started < 40000:
		await get_tree().physics_frame
	await _wait(2.0)
	var keeper: Node = main.weather_keeper
	var view: float = main.haze.view

	# L0: clear
	var l0 := _light_says("clear")
	_check(l0[0] and _haze_is_old(view), "L0 clear: %s; %s; %s" % [l0[1], _haze_text(), _counts_text()])

	# L1: storm, and the guest's G1
	await _hold("storm")
	var l1 := _light_says("storm")
	_check(l1[0] and not main.sun.visible, "L1 storm: %s, the sun %s" % [l1[1], "out" if not main.sun.visible else "still drawn"])
	await _ask_guest({"phase": 1})
	_check(_guest_ok, "G1 the guest: %s" % (_guest_said if _guest_said != "" else "no report in 15 s"))

	# L2: rain
	await _hold("rain")
	var rs := float(_file_state("rain").get("sight", 0.0))
	var l2 := _none_within(rs)
	_check(absf(main.env.fog_depth_end - minf(view - 5.0, rs)) < 0.5, "L2 rain: the haze ends at %.1f m (want %.0f), %.2f thick; %s" % [
		main.env.fog_depth_end, minf(view - 5.0, rs), main.env.fog_density, _counts_text()])
	await _ask_guest({"phase": 2, "sight": rs})
	var g_rain := [_guest_ok, _guest_said if _guest_said != "" else "no report in 15 s"]

	# L3 to L6: fog
	var fs := float(_file_state("fog").get("sight", 0.0))
	await _hold("fog")
	keeper.reset_cost()
	await _wait(4.0)
	var mean := float(keeper.total_usec) / maxf(1.0, float(keeper.steps))
	var c3: Dictionary = keeper.counts()
	_check(absf(main.env.fog_depth_end - fs) < 0.5 and absf(main.env.fog_density - 1.0) < 1e-3 and main.env.fog_sky_affect >= 0.999 \
		and int(c3["near"][1]) + int(c3["middle"][1]) + int(c3["far"][1]) > 0,
		"L3 fog: the haze ends at %.1f m (want %.0f), %.2f thick, the sky %.2f; %s" % [main.env.fog_depth_end, fs, main.env.fog_density,
		main.env.fog_sky_affect, _counts_text()])
	var l4 := _none_within(fs)
	_check(l2[0] and l4[0], "L4 nothing within S hidden: in rain %s; in fog %s" % [l2[1], l4[1]])
	var ray_ok := false
	var ray_text := "no hidden near square to cast at"
	for node in keeper.hidden:
		if keeper.hidden[node][0] != "near":
			continue
		var r: Rect2 = keeper.hidden[node][2]
		var mid := r.get_center()
		var q := PhysicsRayQueryParameters3D.create(Vector3(mid.x, 400.0, mid.y), Vector3(mid.x, -200.0, mid.y))
		var hit := (node as Node3D).get_world_3d().direct_space_state.intersect_ray(q)
		var col = hit.get("collider")
		ray_ok = col is Node and (node as Node).is_ancestor_of(col)
		ray_text = "square %s (hidden): a ray down from 400 m met %s at %.1f m, %s" % [str(keeper.hidden[node][1]),
			str(col.name) if col is Node else "nothing", float(hit.get("position", Vector3.ZERO).y), "inside it" if ray_ok else "not inside it"]
		if ray_ok:
			break
	_check(ray_ok, "L5 the world whole: %s" % ray_text)
	_check(mean < 300.0, "L6 the keeper's step: %.1f us a frame on average over %d frames, the worst %d us" % [mean, keeper.steps, keeper.worst_usec])
	await _ask_guest({"phase": 3, "sight": fs})
	_check(g_rain[0] and _guest_ok, "G2 the guest: in rain %s; in fog %s" % [g_rain[1], _guest_said if _guest_said != "" else "no report in 15 s"])

	# L7: clear again
	await _hold("clear")
	var l7 := _light_says("clear")
	_check(l7[0] and _haze_is_old(view), "L7 clear again: %s; %s; %s" % [l7[1], _haze_text(), _counts_text()])
	Net.share("weathers", {"phase": 4})
	_end()


func _guest_light() -> void:
	for phase in [1, 2, 3]:
		var started := Time.get_ticks_msec()
		while not (Net.shared.get("weathers") is Dictionary and int(Net.shared["weathers"].get("phase", 0)) == phase) and Time.get_ticks_msec() - started < 120000:
			await get_tree().physics_frame
		var ok := false
		var text := ""
		if phase == 1:
			var said := _light_says("storm")
			ok = said[0]
			text = "storm: " + str(said[1])
		else:
			var s := float(Net.shared["weathers"].get("sight", 140.0))
			var within := _none_within(s)
			ok = absf(main.env.fog_depth_end - s) < 0.5 and within[0]
			text = "%s: its haze ends at %.1f m (want %.0f); %s; %s" % ["rain" if phase == 2 else "fog", main.env.fog_depth_end, s, within[1], _counts_text()]
		print("WEATHERS guest %d %s %s" % [phase, text, "PASS" if ok else "FAILED"])
		_report.rpc_id(1, ok, text)
	var started := Time.get_ticks_msec()
	while not (Net.shared.get("weathers") is Dictionary and int(Net.shared["weathers"].get("phase", 0)) == 4) and Time.get_ticks_msec() - started < 60000:
		await get_tree().physics_frame
	await _wait(0.3)
	get_tree().quit(0)
