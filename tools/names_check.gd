extends Node
## Check (item 620): tag and the races name players by a short number, never a peer id.
##     -- --host --namescheck            with     -- --join=127.0.0.1 --namescheck     beside it
## The host starts Tag and is made IT; three seconds on, the guest is put beside it and IT passes. Then:
## the host is Player 1 and the guest Player 2 (core/modes.gd player_label, by join order); the HUD line
## says "Player 2 is IT" and the two longest IT times, the host's about three seconds; no peer id shows.
## Races (mods/base/scripts/races.gd): the guest tells the host a finish of 60 s on PLAT RUN, the host one
## of 75 s and then 50 s; the course's record is the host's 50 s ("Player 1"), after the guest's 60 s
## held it as "Player 2". The guest's half reads the shared HUD line and the record:
## NAMES guest: PASS. Walking speed (core/modes.gd): Tag's 1.2 is put back on leaving it, to 1.0 or to the
## host's own 1.5 (also after Tag twice over), and a hand change made in Tag stays; the guest sees the same. Made faults
## --names-break=speed (nothing is put back, as before), --names-break=ids (peer ids, as before) and --race-break=local (a
## finish is not told to the host): NAMES: FAIL. Ends with NAMES: PASS or FAIL.
##     -- --host --namescheck --names-seat --map=base:region     and a guest with the same three
## A car removed under a seated guest at PLAT RUN's flags, six times: for one step the guest is still "in" a car
## that is gone. The race lets go in that same step, with no script error, and stays shut for a guest on foot.
## Made fault --race-break=seat (the car is not looked at first, as before): NAMES guest: FAIL.

var main: Node
var failed := 0
var tag := "NAMES"


func run(m: Node) -> void:
	main = m
	if OS.get_cmdline_user_args().has("--names-seat"):
		if multiplayer.is_server():
			await _seat()
		else:
			tag = "NAMES guest"
			await _seat_guest()
		return
	if not multiplayer.is_server():
		tag = "NAMES guest"
		await _guest()
		return
	Rules.set_value("base:police", 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var guest: Node3D = null
	var waited := 0.0
	while guest == null and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
		for p in main.players.get_children():
			if p != me and int(p.peer_id) != 1:
				guest = p
	_say(guest != null, "a guest joined (%.0f s)" % waited)
	if guest == null:
		_end()
		return
	var gid := int(guest.peer_id)
	await _wait(2.0)
	Modes.start("base:tag")
	await _wait(0.5)
	guest.teleport.rpc_id(gid, me.global_position + Vector3(20, 0.5, 0))
	Modes.current._make_it(1)
	await _wait(3.2)
	guest.teleport.rpc_id(gid, me.global_position + Vector3(1.0, 0.3, 0))
	var t := 0.0
	while int(Modes.state.get("it", 0)) != gid and t < 4.0:
		await _wait(0.1)
		t += 0.1
	await _wait(2.2)
	var hud := str(Modes.state.get("hud", ""))
	var secs: Dictionary = Modes.state.get("it_secs", {})
	_say(Modes.player_label(1) == "Player 1" and Modes.player_label(gid) == "Player 2", "by join order: the host is '%s', the guest '%s' (peer %d)" % [Modes.player_label(1), Modes.player_label(gid), gid])
	_say(int(Modes.state.get("it", 0)) == gid and hud.begins_with("Player 2 is IT") and hud.contains("Player 1 3 s") and not hud.contains(str(gid)),
		"IT passed to the guest; the HUD line reads \"%s\" (IT seconds: %s)" % [hud, secs])
	Modes.start("base:sandbox")
	await _speeds()

	# --- races: the course's record, kept by the host ---
	var races: Node = Hooks.get_node_or_null("base_races")
	_say(races != null, "the races script runs")
	if races != null:
		t = 0.0
		while not (Net.shared.get("race_best", {}) as Dictionary).has("PLAT RUN") and t < 8.0:
			await _wait(0.25)
			t += 0.25
		var after_guest: String = races.record_line("PLAT RUN")
		races._tell_best.rpc_id(1, "PLAT RUN", 75.0)
		await _wait(0.3)
		var after_slow: String = races.record_line("PLAT RUN")
		races._tell_best.rpc_id(1, "PLAT RUN", 50.0)
		await _wait(0.3)
		var after_fast: String = races.record_line("PLAT RUN")
		_say(after_guest == "Record  1:00.00  Player 2" and after_slow == after_guest and after_fast == "Record  0:50.00  Player 1",
			"PLAT RUN's record: the guest's 60 s ('%s'); the host's 75 s changes nothing ('%s'); its 50 s takes it ('%s')" % [after_guest, after_slow, after_fast])
	await _wait(4.0)
	_end()


## The host's half of the walking speed: a mode's rule is put back when the mode is left.
func _speeds() -> void:
	await _speed(1.0, "leaving Tag, the speed from before it is back")
	Rules.set_value("base:player_speed", 1.5)
	await _speed(1.5, "the host sets his own speed")
	Modes.start("base:tag")
	await _speed(1.2, "Tag sets its speed")
	Modes.start("base:tag")
	await _speed(1.2, "Tag started again")
	Modes.start("base:sandbox")
	await _speed(1.5, "after Tag twice over, the host's own speed is back")
	Modes.start("base:tag")
	await _speed(1.2, "Tag once more")
	Rules.set_value("base:player_speed", 1.8)
	await _speed(1.8, "the host changes it by hand in Tag")
	Modes.start("base:sandbox")
	await _speed(1.8, "leaving Tag keeps the hand change")
	Rules.set_value("base:player_speed", 1.0)
	await _speed(1.0, "put back for the rest of the check")


func _speed(want: float, what: String) -> void:
	await _wait(0.8)
	var got := float(Rules.get_value("base:player_speed"))
	_say(is_equal_approx(got, want), "%s: %.2f, wanted %.2f" % [what, got, want])


## The guest's half: every walking speed it is given, frame by frame (two sent in one go are one change).
const GUEST_SPEEDS := ["1.20", "1.00", "1.50", "1.20", "1.50", "1.20", "1.80", "1.00"]
var speeds_seen: Array[String] = []
func _watch_speed() -> void:
	while is_inside_tree():
		var now := "%.2f" % float(Rules.get_value("base:player_speed"))
		if (speeds_seen.is_empty() and now != "1.00") or (not speeds_seen.is_empty() and speeds_seen.back() != now):
			speeds_seen.append(now)
		await get_tree().process_frame


func _guest() -> void:
	_watch_speed()
	var waited := 0.0
	while (main.local_player() == null or not main.in_game) and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	await _wait(3.0)
	var races: Node = Hooks.get_node_or_null("base_races")
	if races != null and not OS.get_cmdline_user_args().has("--race-break=local"):
		races._tell_best.rpc_id(1, "PLAT RUN", 60.0)
	var hud_seen := ""
	var record_seen := ""
	var me_label := ""
	var my_id := multiplayer.get_unique_id()
	var t := 0.0
	var tag_seen := false
	var tag_over := false        # (the speed rounds start Tag again: the HUD line is the first round's)
	while t < 40.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await _wait(0.25)
		t += 0.25
		var hud := str(Modes.state.get("hud", ""))
		tag_seen = tag_seen or Modes.current_id == "base:tag"
		tag_over = tag_over or (tag_seen and Modes.current_id != "base:tag")
		if not tag_over and hud.contains("Longest IT"):
			hud_seen = hud
		if races != null and races.record_line("PLAT RUN") != "":
			record_seen = races.record_line("PLAT RUN")
		me_label = Modes.player_label(my_id)        # (read while joined: the shared numbers go with the link)
	_say(me_label == "Player 2" and hud_seen.contains("Player 2") and not hud_seen.contains(str(my_id)) and record_seen != "",
		"the guest is '%s'; it saw the HUD line \"%s\" and the record '%s'" % [me_label, hud_seen, record_seen])
	_say(speeds_seen == Array(GUEST_SPEEDS, TYPE_STRING, "", null), "the guest's walking speed went %s, wanted %s" % [speeds_seen, GUEST_SPEEDS])
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	get_tree().quit()


## The host's half of --names-seat: a car beside the guest at the flags, and once they drive it, gone.
const FLAGS := Vector3(219.0, 1.0, -850.0)
const TIMES := 6
func _seat() -> void:
	for rule in ["base:police", "base:traffic", "base:pedestrians"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var guest: Node3D = null
	var waited := 0.0
	while guest == null and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
		for p in main.players.get_children():
			if p != main.local_player():
				guest = p
	_say(guest != null, "a guest joined (%.0f s)" % waited)
	if guest == null:
		_end()
		return
	var gid := int(guest.peer_id)
	var gone := 0
	await _wait(3.0)
	guest.teleport.rpc_id(gid, main.ground(FLAGS) + Vector3(3.0, 0.5, 0.0))
	await _wait(6.0)
	for i in TIMES:
		var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), main.ground(FLAGS) + Vector3.UP * 0.5), "transient": true})
		var t := 0.0
		while car.driver_id != gid and t < 15.0:
			await _wait(0.1)
			t += 0.1
		var sat: bool = car.driver_id == gid
		await _wait(2.0)
		gone += int(sat and is_instance_valid(car) and car.driver_id == gid)
		car.queue_free()
		await _wait(2.0)
	_say(gone == TIMES, "the guest was at the wheel each time the car was removed: %d of %d" % [gone, TIMES])
	await _wait(6.0)
	_end()


## The guest's half: gets in each car, and looks at the race in the first step after the game has put it on foot.
func _seat_guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var races: Node = Hooks.get_node_or_null("base_races")
	var near := 0
	var let_go := 0
	var on_foot := 0
	var opened_on_foot := 0
	var t := 0.0
	while near < TIMES and t < 150.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if me.in_car:
			var last := ""
			while me.in_car and t < 150.0:
				last = races.state
				await get_tree().physics_frame
				t += get_physics_process_delta_time()
			near += int(last == "near")
			let_go += int(last == "near" and races.state == "")
			continue
		if me.global_position.distance_to(FLAGS) < 40.0:
			on_foot += 1
			opened_on_foot += int(races.state != "")
			var car: Node3D = main.find_entity("base:sedan", FLAGS, 12.0)
			if car != null and not car.is_queued_for_deletion() and int(t * 60.0) % 30 == 0:
				me.pending_vehicle = car
				car.rpc_id(1, "request_enter")
	_say(near == TIMES, "at the flags in a car the race was open when the car was removed: %d of %d" % [near, TIMES])
	_say(let_go == TIMES, "the race let go in the same step as the guest was put on foot: %d of %d" % [let_go, TIMES])
	_say(on_foot > 60 and opened_on_foot == 0, "on foot at the flags the race stayed shut: open in %d of %d steps" % [opened_on_foot, on_foot])
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	get_tree().quit()


func _end() -> void:
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("%s %s: %s" % [tag, "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
