extends Node
## Development tool: the control hints (core/hints.gd, mods/base/hints/).
##     -- --host --hints
## Every hint file names a situation the game knows; nothing is shown for the first
## seconds, then one hint at a time, lowest order first, each only while its situation
## holds and only as many times as its file says; standing by a car, sitting in one,
## holding a gun and being wanted each bring their own; the list of every control is
## hidden until F1; the options can switch hints off and start them again. Empty hands at the start are
## "free_hands" (a click picks up), not "bare_hands" (a click punches) until the fists are up (item 613;
## made fault --hints-break=fists: FAIL).
## With a window it saves pictures in .test/hints/. Ends with HINTS: PASS or FAIL.

const Options := preload("res://core/options.gd")
const Hints := preload("res://core/hints.gd")
const KNOWN := ["always", "on_foot", "near_car", "in_car", "has_siren", "in_aircraft", "in_helicopter", "in_aeroplane", "in_water", "near_loose", "carrying", "armed", "winds_up", "bare_hands", "free_hands", "wanted", "wanted_high", "looking_at_person", "fog", "near_hold"]

var main: Node
var hints: Control                # main.hints (core/hints.gd)
var failed := 0
var dir := ""


func run(m: Node) -> void:
	main = m
	hints = main.hints
	if OS.get_cmdline_user_args().has("--hints-pair"):
		await _pair()
		_finish()
		return
	if DisplayServer.get_name() != "headless":
		dir = ProjectSettings.globalize_path("res://.test/hints")
		DirAccess.make_dir_recursive_absolute(dir)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	var all: Dictionary = Mods.data("hints")
	var odd: Array = []
	var longest := 0
	for id in all:
		if not KNOWN.has(str(all[id].get("when", ""))) or str(all[id].get("text", "")) == "" or int(all[id].get("times", 0)) < 1:
			odd.append(id)
		longest = maxi(longest, maxi(Hints.keyed(str(all[id]["text"]), false).length(), Hints.keyed(str(all[id].get("pad", "")), true).length()))      # (a pad's line too; as shown, each <action> as its key: item 231)
	_say(all.size() >= 12 and odd.is_empty() and longest <= 120, "%d hints in the files, each for a situation the game knows, each with words and a number of times (odd ones: %s); the longest is %d letters, one line" % [all.size(), odd, longest])
	_say(not main.help.visible and not Options.keep and Options.hints_seen.is_empty(), "the list of every control is not on the screen, and a test run starts with no hint seen and writes nothing")

	# --- nothing at first, then the first one ---
	hints.begin()
	var me: Node3D = main.local_player()
	for body in get_tree().get_nodes_in_group("vehicles") + get_tree().get_nodes_in_group("grabbable"):      # nothing in reach, to start with
		if body.global_position.distance_to(me.global_position) < 12.0:
			body.queue_free()
	await _wait(1.5)
	var early: String = hints.showing
	await _until_showing(4.0)
	var holds: Dictionary = hints.situations()
	_say(early == "" and hints.showing == "base:move" and holds.has("on_foot") and holds.has("free_hands") and not holds.has("near_car") and not holds.has("in_car"),
		"nothing for the first seconds, then the first hint is how to move ('%s'; the situation: %s)" % [hints.text, holds.keys()])
	await _wait(0.6)
	await _picture("1_move")

	# --- (item 613) free hands are not told to punch: the hands key puts the fists up, and then they are ---
	var free_def: Dictionary = all.get("base:free_hands", {})
	var fists_def: Dictionary = all.get("base:fists", {})
	var free_ok: bool = holds.has("free_hands") and not holds.has("bare_hands") and str(free_def.get("when", "")) == "free_hands" and str(free_def.get("text", "")).contains("<hands>") and str(fists_def.get("when", "")) == "bare_hands" and str(fists_def.get("text", "")).contains("punch")
	me.set_hands(true)
	await _wait(0.4)
	var up: Dictionary = hints.situations()
	me.set_hands(false)
	await _wait(0.4)
	var down: Dictionary = hints.situations()
	_say(free_ok and up.has("bare_hands") and not up.has("free_hands") and down.has("free_hands") and not down.has("bare_hands"),
		"empty hands at the start are free hands, whose hint names the hands key ('%s'); the fists up, the punch hint's situation holds (%s); down again, free (%s)" % [Hints.keyed(str(free_def.get("text", "")), false), up.keys(), down.keys()])

	# --- a car in reach brings its own hint, ahead of what was next in line ---
	var car: Node = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), main.ground(me.global_position + Vector3(2.6, 0.6, 0))), "transient": true})
	await _wait(0.5)
	hints._until = 0.0
	await _wait(0.4)
	var gap: bool = hints.showing == "" and hints.modulate.a < 1.0
	await _until_showing(5.0)
	await _wait(1.0)
	var offer_text: String = main.offers.prompt_text()
	var both: bool = hints.showing == "base:get_in" and offer_text.contains("Get in")
	_say(gap and hints.situations().has("near_car") and offer_text.contains("Get in") and not both, "(item 718) beside a car with the offer up ('%s') the get-in hint stays down (showing '%s'): one prompt, not two" % [offer_text, hints.showing])
	await _wait(0.5)
	await _picture("2_by_a_car")

	# --- (item 718, run 2) the handoff, frame by frame: the car comes into reach at 12 phases of the hint's
	# 0.2 s tick, and every drawn frame after it is looked at, not one sample a second later ---
	var twice := 0
	var worst := 0
	var seen_before: Dictionary = Options.hints_seen.duplicate()
	for id in all:                       # only the get-in hint may come: the rest keep their counts for the checks below
		Options.hints_seen[id] = 99
	for phase in 12:
		me.global_position = car.global_position + Vector3(-9, 0.5, 0)
		await _wait(0.6)                 # out of reach: the offer and the hint's situation end
		Options.hints_seen.erase("base:get_in")
		hints._quiet_until = 0.0
		for f in phase:
			await get_tree().process_frame
		me.global_position = car.global_position + Vector3(-2.2, 0.5, 0)
		var run := 0
		for f in 90:
			await get_tree().process_frame
			if hints.visible and hints.modulate.a > 0.01 and hints.text.to_lower().contains("get in") and main.offers.prompt_text().contains("Get in"):
				twice += 1
				run += 1
		worst = maxi(worst, run)
	_say(twice == 0, "(item 718) the car brought into reach at 12 phases, 90 frames each: frames with both get-in prompts drawn: %d (most in one handoff: %d)" % [twice, worst])

	# --- (item 718, run 3) the hint expires while Ride wins (a passenger door), and Get in wins 1, 7 and 13
	# frames later, while its row is still fading: the row goes that frame. The offer's choice is held by hand
	# (its look paused) so the handoff lands on those frames; the car's prompt must be up for it to count ---
	var fade_twice: Array = []
	var car_frames := 0
	var hint_up := 0
	me.global_position = car.global_position + Vector3(-2.2, 0.5, 0)
	for late in [1, 7, 13]:
		main.offers._look_in = 999.0
		main.offers.winner = {"verb": "ride", "label": "Ride", "action": "use", "at": car.global_position, "d": 1.0, "thing": car}
		await _wait(0.5)
		Options.hints_seen.erase("base:get_in")
		hints._spent.erase("base:get_in")
		hints._quiet_until = 0.0
		await _until_showing(2.0)
		if hints.showing == "base:get_in":
			hint_up += 1
		await _wait(0.4)                 # up at full strength
		hints._until = 0.0
		for f in 60:
			if hints.showing == "":
				break
			await get_tree().process_frame
		for f in late:
			await get_tree().process_frame
		main.offers.winner = {"verb": "car", "label": "Get in", "action": "use", "at": car.global_position, "d": 1.0, "thing": car}
		var n := 0
		for f in 30:
			await get_tree().process_frame
			var offer_up: bool = main.offers.prompt_text().contains("Get in")
			if offer_up:
				car_frames += 1
			if offer_up and hints.visible and hints.modulate.a > 0.01 and hints.text.to_lower().contains("get in"):
				n += 1
		fade_twice.append(n)
	main.offers._look_in = 0.0
	_say(hint_up == 3 and car_frames > 0 and fade_twice == [0, 0, 0], "(item 718, run 3) the get-in hint up under Ride (%d of 3), expired, then Get in winning 1, 7 and 13 frames later (car prompt drawn %d frames): frames with both drawn %s" % [hint_up, car_frames, fade_twice])
	Options.hints_seen = seen_before

	# --- a hint goes when its situation does ---
	me.global_position += Vector3(-20, 0, 0)
	await _wait(0.5)
	_say(hints.showing != "base:get_in" and not hints.situations().has("near_car"), "walk away from the car and its hint goes at once")
	me.global_position += Vector3(20, 0, 0)

	# --- in the driver's seat ---
	me.global_position = car.global_position + Vector3(-2.2, 0.5, 0)
	await _wait(0.3)
	await _key("use")
	var waited := 0.0
	while not me.in_car and waited < 4.0:
		await _wait(0.1)
		waited += 0.1
	holds = hints.situations()
	hints._quiet_until = 0.0
	await _until_showing(4.0)
	var first_in_car: String = hints.showing
	await _wait(0.5)
	await _picture("3_driving")
	hints._until = 0.0
	await _wait(0.4)
	hints._quiet_until = 0.0
	await _until_showing(4.0)
	var second_in_car: String = hints.showing
	hints._until = 0.0
	await _wait(0.4)
	hints._quiet_until = 0.0
	await _until_showing(4.0)
	if not me.in_car and dir == "":
		print("HINTS note: with no window a key press does not reach the player, so nobody got into the car: the three hints of the driver's seat are checked only in a window")
	else:
		_say(me.in_car and holds.has("in_car") and holds.has("has_siren") and not holds.has("on_foot") and first_in_car == "base:get_out" and second_in_car == "base:brake" and hints.showing == "base:drive",
			"in the driver's seat of a police car (in after %.1f s) come getting out, then the brakes, then driving (item 231) (%s, %s, %s)" % [waited, first_in_car, second_in_car, hints.showing])
	await _key("use")
	waited = 0.0
	while me.in_car and waited < 4.0:
		await _wait(0.1)
		waited += 0.1
	car.queue_free()
	await _wait(0.3)

	# --- a weapon in hand, and being wanted ---
	me.weapon = "base:pistol"
	holds = hints.situations()
	var armed: bool = holds.has("armed") and not holds.has("bare_hands")
	Hints.flags["wanted"] = true
	hints._until = 0.0
	await _wait(0.4)
	hints._quiet_until = 0.0
	await _until_showing(4.0)
	var wanted_first: String = hints.showing
	Hints.flags["wanted"] = false
	await _wait(0.5)
	var gone: bool = hints.showing == ""
	me.weapon = ""
	_say(armed and wanted_first == "base:wanted" and gone, "a pistol in hand is its own situation (%s); wanted, the hint about the police goes ahead of the rest ('%s') and goes when the police lose interest (%s)" % [armed, wanted_first, gone])

	# --- only as many times as its file says ---
	var seen_move: int = int(Options.hints_seen.get("base:move", 0))
	var log_move: int = hints.shown_log.count("base:move")
	for id in all:
		if id != "base:more":
			Options.hints_seen[id] = 99
	hints._until = 0.0
	await _wait(0.4)
	hints._quiet_until = 0.0
	await _until_showing(4.0)
	var only_left: String = hints.showing
	Options.hints_seen["base:more"] = 99
	hints._until = 0.0
	await _wait(0.4)
	hints._quiet_until = 0.0
	await _wait(1.5)
	_say(seen_move >= 1 and seen_move == log_move and only_left == "base:more" and hints.showing == "", "each showing is counted (moving: %d); with the rest used up the one left is '%s', and with all used up nothing shows" % [seen_move, only_left])

	# --- the options: off, and again ---
	Options.set_hints(true, true)
	hints.begin()
	hints._quiet_until = 0.0
	await _until_showing(4.0)
	var again: String = hints.showing
	Options.set_hints(false)
	await _wait(0.5)
	var off: bool = hints.showing == ""
	hints._quiet_until = 0.0
	await _wait(1.5)
	off = off and hints.showing == ""
	Options.set_hints(true, true)
	var box: CheckBox = main.options_panel._hints_box
	_say(again == "base:move" and off and box != null, "'show them all again' starts from the first ('%s'); switched off, the one on the screen goes and no other comes" % again)
	hints._quiet_until = 0.0
	await _until_showing(4.0)
	main._set_ui_open(true)
	await _wait(0.5)
	var hidden: bool = hints.showing == ""
	main._set_ui_open(false)
	_say(hidden, "no hint over an open menu")

	# --- F1 ---
	await _f1()
	var listed: bool = main.help.visible
	await _wait(0.3)
	await _picture("4_f1")
	await _f1()
	_say(listed and not main.help.visible and main.help.text.contains("F1"), "F1 shows every control, F1 again puts the list away")
	await _wanted()
	_finish()


func _finish() -> void:
	print("HINTS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _wanted() -> void:
	# After the options reset, four stars use the first ordinary showing, one star the second.
	await _stars(4)
	_say(not hints.situations().has("wanted_high") and hints.showing == "base:wanted", "four stars: only the ordinary wanted hint")
	await _stars(5)
	var holds: Dictionary = hints.situations()
	_say(holds.has("wanted_high") and not holds.has("wanted") and hints.showing == "base:wanted_high" and hints.text == Mods.data("hints").get("base:wanted_high", {}).get("text", ""),
		"five stars: the high warning alone ('%s')" % hints.showing)
	await _stars(7)
	holds = hints.situations()
	_say(not holds.has("wanted_high") and not holds.has("wanted") and hints.showing not in ["base:wanted", "base:wanted_high"], "seven stars: neither wanted hint")
	await _stars(0)
	await _stars(1)
	_say(hints.showing == "base:wanted" and Options.hints_seen.get("base:wanted") == 2, "after losing the stars the ordinary hint comes again at one")
	await _stars(3)
	await _stars(6)
	_say(hints.showing == "base:wanted_high" and not hints.situations().has("wanted") and Options.hints_seen.get("base:wanted_high") == 2, "straight from three to six: the second high warning")
	await _stars(0)
	await _stars(5)
	_say(hints.showing != "base:wanted_high" and Options.hints_seen.get("base:wanted_high") == 2, "the high warning stops after two showings")
	await _stars(0)


func _stars(level: int) -> void:
	Net.share("heat", {multiplayer.get_unique_id(): level} if level else {})
	hints._until = 0.0
	await _wait(0.4)
	if level:
		hints._quiet_until = 0.0
		await _wait(0.5)


# Both machines read the same heat table. Only the guest has five stars.
func _pair() -> void:
	var host := multiplayer.is_server()
	for step in 60:
		if main.in_game and main.local_player() != null and main.players.get_child_count() == 2:
			break
		await _wait(0.5)
	if main.players.get_child_count() != 2 or main.local_player() == null:
		_say(false, "the host and guest joined")
		return
	var guest: int = multiplayer.get_peers()[0] if host else multiplayer.get_unique_id()
	if host:
		Net.share("heat", {guest: 5})
	for step in 20:
		if Net.shared.get("heat", {}).get(guest) == 5:
			break
		await _wait(0.5)
	hints._until = 0.0
	await _wait(0.5)
	hints._quiet_until = 0.0
	await _until_showing(3.0)
	var high: bool = hints.situations().has("wanted_high")
	_say(Net.shared.get("heat", {}).get(guest) == 5 and high == (not host) and (hints.showing == "base:wanted_high") == (not host) and not hints.situations().has("wanted"),
		"guest at five stars, %s showing '%s'" % ["host" if host else "guest", hints.showing])
	if host:
		await _wait(5.0)


func _until_showing(most: float) -> void:
	var waited := 0.0
	while hints.showing == "" and waited < most:
		await _wait(0.1)
		waited += 0.1


func _key(action: String) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = (InputMap.action_get_events(action)[0] as InputEventKey).physical_keycode
		e.keycode = e.physical_keycode
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(0.12)


func _f1() -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = KEY_F1
		e.keycode = KEY_F1
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(0.12)


func _say(ok: bool, what: String) -> void:
	print("HINTS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _picture(file: String) -> void:
	if dir == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
