extends Node
## Check: the game's calendar (item 426; walaby, 2026-12-10: "start the game clock at june 1st 2030").
##     host:  -- --host --calendar --port=N
##     guest: -- --join=127.0.0.1 --calendar=guest --port=N
## What it holds to (the start date read from the text of mods/base/rules/start_year.json, never asked
## of the code under test):
##   C1 data    the rule's file says 2030, month 6, day 1; the lore's "now" is 2030
##   C2 dates   core/calendar.gd: day 0 is 1 June 2030, day 30 1 July 2030, day 638 29 February 2032,
##              day 639 1 March 2032 (after a leap February), 28 Feb 2100 + 1 is 1 March 2100 (no leap)
##   C3 host    a new world's shared day is 0 and today() reads 1 June 2030; after add_days(30) it
##              reads 1 July 2030; a host setting the rule's year to 2031 reads 1 June 2031 on day 0
##   C4 guest   a guest reads the same date from the shared day: 1 July 2030 at day 30, 1 March 2032
##              at day 639
## Ends CALENDAR: PASS or CALENDAR: FAIL. --calendar-break=noleap (core/calendar.gd forgets leap
## years) must FAIL it (C2, C4).

const Calendar := preload("res://core/calendar.gd")

var main: Node
var fails := 0
var verdicts := 0
var _guest_said: Array = []           # [day, date text] the guest read


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CALENDAR ", "ok" if ok else "FAIL", ": ", what)


func run(m: Node, mode: String = "") -> void:
	main = m
	name = "CalendarTest"          # (the same path on both copies, for the guest's report)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if mode == "guest":
		await _guest_half()
		return

	# C1: the data.
	var rule: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Mods.dir_of("base").path_join("rules/start_year.json")))
	var lore: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Mods.dir_of("base").path_join("lore/city.json")))
	_verdict(int(rule.get("default", 0)) == 2030 and int(rule.get("month", 0)) == 6 and int(rule.get("day", 0)) == 1,
		"C1 the rule's file starts the calendar on %s-%s-%s" % [rule.get("default"), rule.get("month"), rule.get("day")])
	_verdict(int(lore.get("now", 0)) == 2030, "C1 the lore's year is %s" % lore.get("now"))

	# C2: the dates.
	for want: Array in [[0, "1 June 2030"], [30, "1 July 2030"], [638, "29 February 2032"], [639, "1 March 2032"], [365, "1 June 2031"], [1096, "1 June 2033"]]:
		var got := str(Calendar.date_of(int(want[0]))["text"])
		_verdict(got == want[1], "C2 day %d is %s (wanted %s)" % [want[0], got, want[1]])
	var century := str(Calendar.date_of(1, [2100, 2, 28])["text"])
	_verdict(century == "1 March 2100", "C2 the day after 28 February 2100 is %s (2100 is no leap year)" % century)

	# C3: the host's shared day.
	var day0 := int(Net.shared.get("day", -1))
	_verdict(day0 == 0 and Calendar.today() == "1 June 2030", "C3 a new world's day is %d, its date %s" % [day0, Calendar.today()])
	Rules.set_value("base:start_year", 2031)
	_verdict(Calendar.today() == "1 June 2031", "C3 with the rule's year set to 2031 it reads %s" % Calendar.today())
	Rules.set_value("base:start_year", 2030)
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	_verdict(not multiplayer.get_peers().is_empty(), "C4 a guest joined (%.0f s waited)" % waited)
	await _wait(2.0)
	main.add_days(30)
	_verdict(Calendar.today() == "1 July 2030", "C3 after 30 days the host reads %s" % Calendar.today())
	await _heard(30)
	main.add_days(609)
	_verdict(Calendar.today() == "1 March 2032", "C3 at day 639 the host reads %s" % Calendar.today())
	await _heard(639)

	# C4: what the guest read.
	for want: Array in [[30, "1 July 2030"], [639, "1 March 2032"]]:
		var got := ""
		for s: Array in _guest_said:
			if int(s[0]) == int(want[0]):
				got = str(s[1])
		_verdict(got == want[1], "C4 the guest at day %d reads '%s' (wanted %s)" % [want[0], got, want[1]])
	print("CALENDAR: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


## Waits (up to 20 s) for the guest's word on day `day`.
func _heard(day: int) -> void:
	var t := 0.0
	while t < 20.0:
		for s: Array in _guest_said:
			if int(s[0]) == day:
				return
		await _wait(0.25)
		t += 0.25


@rpc("any_peer", "reliable")
func guest_said(day: int, text: String) -> void:
	_guest_said.append([day, text])


func _guest_half() -> void:
	var told := {}
	var t := 0.0
	while t < 90.0 and told.size() < 2:
		var day := int(Net.shared.get("day", -1))
		if (day == 30 or day == 639) and not told.has(day):
			told[day] = Calendar.today()
			print("CALENDAR guest: day %d reads %s" % [day, told[day]])
			rpc_id(1, "guest_said", day, told[day])
		await _wait(0.1)
		t += 0.1
	print("CALENDAR guest: ", "PASS" if told.get(30) == "1 July 2030" and told.get(639) == "1 March 2032" else "FAIL")
	await _wait(1.5)
	get_tree().quit()


func _wait(seconds: float) -> void:
	var s := 0.0
	while s < seconds:
		await get_tree().physics_frame
		s += get_physics_process_delta_time()
