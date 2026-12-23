extends Node
## Development tool: the day moves, and a guest who joins at night sees the host's night
## (DEVLOG Iteration 217). Both copies run it, the host and one guest:
##     host:  -- --host --nightjoin [--nightjoin-break]
##     guest: -- --join=127.0.0.1 --nightjoin
## The sweep runs it (tools/sweep.json, "nightjoin"). The host ends NIGHTJOIN: PASS or FAIL.
##   N1 the game's own rule files: a day of 60 real minutes (Windows 721), starting at 16:30 (Iteration 222).
##   N2 a test run's clock stands at 13:00 until the test sets it (core/main.gd pins it, so
##      no other check depends on how long it took).
##   N3 the host at 23:00 with the clock going: no sun, the moon up, the street lamps lit.
##   N4 the guest, joined at night: the host's hour (within 0.1 h, 6 s of the day), not its
##      own; night on its screen (no sun, the moon, lamps lit).
##   N5 the guest's clock moves on with the host's: 0.02 to 0.2 h in 3 s (0.05 h expected).
##   N6 the lamps follow the light: off and on a tenth of an hour either side of the hours the
##      day's curve puts them (core/daylight.gd, its data in time_of_day.json; tools/dusk.gd).
##   N7 the clock at the rule file's own day length: 0.4 game hours a real minute, timed by the
##      machine's clock for ten seconds (24 put back in day_length.json: N1 and N7 must FAIL).
## N3 to N5 set a 24-minute day of their own, so that three seconds are enough to see it move.
## --nightjoin-break on the host puts 23:00 on the host's own machine only, after the guest
## has come, with the clock standing: N4 must FAIL (the guest still shows 13:00).

const Daylight := preload("res://core/daylight.gd")

var main: Node
var failed := 0
var report: Dictionary = {}
var host_hour_at_report := -1.0


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		await _guest_half()
		return
	var broken := "--nightjoin-break" in OS.get_cmdline_user_args()
	var def_len := float(Mods.rules.get("base:day_length", {}).get("default", -1.0))
	var def_hour := float(Mods.rules.get("base:time_of_day", {}).get("default", -1.0))
	_check("N1 the rule files: a day of 60 real minutes from 16:30 (day_length %s, time_of_day %s)" % [def_len, def_hour],
		is_equal_approx(def_len, 60.0) and is_equal_approx(def_hour, 16.5))
	var len0 := float(Rules.get_value("base:day_length", -1.0))
	var hour0 := float(Rules.get_value("base:time_of_day", -1.0))
	_check("N2 a test run's clock stands at 13:00 until the test sets it (day_length %s, time_of_day %s)" % [len0, hour0],
		len0 == 0.0 and is_equal_approx(hour0, 13.0))
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	if not broken:
		Rules.set_value("base:time_of_day", 23.0)
		Rules.set_value("base:day_length", 24.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 40.0:
		await _wait(0.5)
		waited += 0.5
	print("NIGHTJOIN a guest %s after %.1f s" % ["joined" if main.players.get_child_count() >= 2 else "did not join", waited])
	if broken:      # the fault the check exists for: the night is the host's alone
		Rules.values["base:time_of_day"] = 23.0
		main._apply_rule("base:time_of_day", 23.0)
	await _wait(0.5)
	var h_hour := float(Rules.get_value("base:time_of_day"))
	_check("N3 the host at %.2f: no sun (%s), the moon up (%s), the street lamps lit (%s)" % [h_hour, main.sun.visible, main.moon.visible, main.city.lamps_lit],
		h_hour >= 22.9 and not main.sun.visible and main.moon.visible and main.city.lamps_lit)
	var t := 0.0
	while report.is_empty() and t < 20.0:
		await _wait(0.25)
		t += 0.25
	if report.is_empty():
		_check("N4 the guest reported what it sees (no report in 20 s)", false)
		_check("N5 the guest's clock moves with the host's (no report)", false)
	else:
		var g1 := float(report["hour1"])
		var g2 := float(report["hour2"])
		_check("N4 the guest shows the host's hour, %.3f against the host's %.3f, and night: no sun (%s), the moon (%s), lamps lit (%s)" % [g2, host_hour_at_report, report["sun"], report["moon"], report["lamps"]],
			absf(g2 - host_hour_at_report) < 0.1 and not bool(report["sun"]) and bool(report["moon"]) and bool(report["lamps"]))
		_check("N5 the guest's clock moved %.3f h in 3 s with the host's (0.05 expected)" % (g2 - g1), g2 - g1 > 0.02 and g2 - g1 < 0.2)
	var lamp_hours: Array = Daylight.lamp_hours(Daylight.curve(Mods.rules.get("base:time_of_day", {})))
	var at := [lamp_hours[1] - 0.1, lamp_hours[1] + 0.1, lamp_hours[0] - 0.1, lamp_hours[0] + 0.1]
	var lamps := []
	for hour in at:
		Rules.set_value("base:day_length", 0.0)
		Rules.set_value("base:time_of_day", hour)
		lamps.append(main.city.lamps_lit)
	_check("N6 the lamps follow the light: %.2f %s, %.2f %s, %.2f %s, %.2f %s" % [at[0], lamps[0], at[1], lamps[1], at[2], lamps[2], at[3], lamps[3]], lamps == [false, true, true, false])
	var pace := await _pace(def_len)
	_check("N7 the clock at the file's own day length runs %.3f game hours a real minute (0.4 expected)" % pace, absf(pace - 0.4) < 0.04)
	print("NIGHTJOIN: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.5)
	get_tree().quit(1 if failed else 0)


## Game hours a real minute with a day of `day_mins`, from one tick of the clock to a tick ten seconds or more after it.
func _pace(day_mins: float) -> float:
	Rules.set_value("base:time_of_day", 12.0)
	Rules.set_value("base:day_length", day_mins)
	var from := 0
	var hour_from := 0.0
	var last := 12.0
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 20000:
		await get_tree().process_frame
		var hour := float(Rules.get_value("base:time_of_day"))
		if hour == last:
			continue
		last = hour
		var now := Time.get_ticks_msec()
		if from == 0:
			from = now
			hour_from = hour
		elif now - from >= 10000:
			Rules.set_value("base:day_length", 0.0)
			return (hour - hour_from) / (float(now - from) / 60000.0)
	Rules.set_value("base:day_length", 0.0)
	return 0.0


@rpc("any_peer", "call_remote", "reliable")
func tell_host(seen: Dictionary) -> void:
	if multiplayer.is_server():
		host_hour_at_report = float(Rules.get_value("base:time_of_day"))
		report = seen


func _guest_half() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(2.0)
	var hour1 := float(Rules.get_value("base:time_of_day"))
	await _wait(3.0)
	var seen := {"hour1": hour1, "hour2": float(Rules.get_value("base:time_of_day")),
		"sun": main.sun.visible, "moon": main.moon.visible, "lamps": main.city.lamps_lit}
	print("NIGHTJOIN guest sees ", seen)
	tell_host.rpc_id(1, seen)
	await _wait(3.0)
	get_tree().quit(0)


func _check(label: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
