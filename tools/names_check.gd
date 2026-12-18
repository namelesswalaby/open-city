extends Node
## Check (item 620): tag and the races name players by a short number, never a peer id.
##     -- --host --namescheck            with     -- --join=127.0.0.1 --namescheck     beside it
## The host starts Tag and is made IT; three seconds on, the guest is put beside it and IT passes. Then:
## the host is Player 1 and the guest Player 2 (core/modes.gd player_label, by join order); the HUD line
## says "Player 2 is IT" and the two longest IT times, the host's about three seconds; no peer id shows.
## Races (mods/base/scripts/races.gd): the guest tells the host a finish of 60 s on PLAT RUN, the host one
## of 75 s and then 50 s; the course's record is the host's 50 s ("Player 1"), after the guest's 60 s
## held it as "Player 2". The guest's half reads the shared HUD line and the record:
## NAMES guest: PASS. Made faults --names-break=ids (peer ids, as before) and --race-break=local (a
## finish is not told to the host): NAMES: FAIL. Ends with NAMES: PASS or FAIL.

var main: Node
var failed := 0
var tag := "NAMES"


func run(m: Node) -> void:
	main = m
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


func _guest() -> void:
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
	while t < 40.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		await _wait(0.25)
		t += 0.25
		var hud := str(Modes.state.get("hud", ""))
		if hud.contains("Longest IT"):
			hud_seen = hud
		if races != null and races.record_line("PLAT RUN") != "":
			record_seen = races.record_line("PLAT RUN")
		me_label = Modes.player_label(my_id)        # (read while joined: the shared numbers go with the link)
	_say(me_label == "Player 2" and hud_seen.contains("Player 2") and not hud_seen.contains(str(my_id)) and record_seen != "",
		"the guest is '%s'; it saw the HUD line \"%s\" and the record '%s'" % [me_label, hud_seen, record_seen])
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
