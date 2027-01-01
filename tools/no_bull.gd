extends Node
## The Python driver gives each run a fresh folder and compares the raw bytes.
const MODE := "base:no_bull"
const Arrivals := preload("res://mods/base/scripts/north_arrivals.gd")
var main: Node
var stage: String
var save: Node
var guest_back := false
var guest_card := false
var told: Array = []


func run(game: Node, step: String) -> void:
	main = game
	stage = step
	save = main.world_save
	var test_name := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--world-folder="):
			test_name = arg.get_slice("=", 1)
	if not test_name.begins_with("_nobull_") or test_name.length() != 40 \
			or not test_name.trim_prefix("_nobull_").is_valid_hex_number():
		_fail("The check needs its own test folder. Run tools/no_bull.py.")
		return
	var sandbox_path: String = save.WORLDS + test_name + "/"
	if not Modes.available.has(MODE) and stage not in ["sandbox", "compare"]:
		_fail("N1 missing base:no_bull")
		return
	if stage == "compare":
		# Read without opening a game that could rewrite the file.
		save.folder = sandbox_path
		_snapshot()
		return
	if stage == "guest":
		if Net.been_to_title:
			if main.status.text != "The city ended on day 6. Join again for the next one.":
				_fail("N4 wrong guest title note")
				return
			print("CHECK ok N4 guest returned to title with the day")
			_done()
			return
		main._join("127.0.0.1")
		await _guest()
		return
	if stage == "sandbox":
		if DirAccess.dir_exists_absolute(sandbox_path) or DirAccess.dir_exists_absolute(save.WORLDS + "no_bull/" + test_name + "_no_bull/"):
			_fail("N2 test folder already exists")
			return
		main._host_solo()
		if not main.in_game or Modes.current_id != "base:sandbox" or not save.finish_for_title():
			_fail("N2 Sandbox save failed")
			return
		_snapshot()
		return
	if main.in_game:
		if stage != "click" or not Net.been_to_title or Net.solo or main.start_menu.visible:
			_fail("N6 expected a hosted restart past the title")
			return
		_check_restart()
		return
	if stage in ["death", "click"]:
		var tick: CheckBox = main.start_menu.find_child("NoBullHost", true, false)
		tick.button_pressed = true
		main.start_menu.find_child("HostButton", true, false).pressed.emit()
	else:
		main.start_menu.find_child("NoBullButton", true, false).pressed.emit()
	if not main.in_game or Modes.current_id != MODE or Modes.current == null or not save.keep:
		_fail("N1 could not start No bull from the title")
		return
	if stage == "isolation":
		if not Net.solo or not save.own_world or main.local_player().global_position.distance_to(Arrivals.RELEASE) >= 10.0:
			_fail("N1 single player did not select No bull")
			return
		main.add_days(1)
		if not save.finish_for_title() or not FileAccess.file_exists(save.folder + "world.json"):
			_fail("N2 No bull save failed")
			return
		_done()
		return
	if stage == "death":
		await _death()
	elif stage == "click":
		await _click()
	elif stage == "alive":
		if Net.shared.get("day") != 6 or float(Rules.get_value("base:time_of_day")) != 21.0:
			_fail("N7 day or hour lost")
			return
		_world()
		_done()
	else:
		_fail("Unknown stage")


func _snapshot() -> void:
	print("SANDBOX " + FileAccess.get_file_as_bytes(save.folder + "world.json").hex_encode())
	_done()


func _world() -> void:
	print("WORLD_ID " + str(save.data.world))


func _death() -> void:
	main.trainer.gather()
	var listed := main.game_modes().has(MODE) or main.mode_picker.visible
	for row in main.trainer.all_rows():
		if row.get("choices", []).has("No bull"):
			listed = true
	for i in main.mode_picker.item_count:
		if main.mode_picker.get_item_metadata(i) == MODE:
			listed = true
	if listed or Net.solo or not _fresh():
		_fail("N1 title, mode list or new clock")
		return
	print("CHECK ok N1 title and both in-game lists")
	_world()
	var host: Node = main.local_player()
	Hooks.on("player_told", func(info): told.append(info.text))
	var at: Vector3 = host.global_position
	main.request_spawn(Arrivals.CAR, Transform3D(Basis.IDENTITY, at))
	main.request_teleport(at.x + 50, at.z)
	if not main.spawned_by.get(1, []).is_empty() or host.global_position != at \
			or told.size() != 2 or not told[0].contains("spawn") or not told[1].contains("teleport") \
			or Rules.get_value("base:teleport") or Rules.get_value("base:debug_menu"):
		_fail("N8 spawn or teleport")
		return
	print("CHECK ok N8 both refused with a message")
	Rules.set_value("base:respawn_time", 0)
	print("NO_BULL READY")
	if not await _until(func(): return main.players.get_child_count() == 2):
		_fail("N3 no guest")
		return
	var guest: Node = main.players.get_child(1)
	var peer: int = guest.peer_id
	if guest.global_position.distance_to(Arrivals.RELEASE) > 10.0 or at.distance_to(Arrivals.RELEASE) > 10.0:
		_fail("N3 missing North Arrivals start")
		return
	var world: String = save.data.world
	var away := Arrivals.RELEASE + Vector3(0, 0, 450)
	host.teleport(away)
	guest.teleport.rpc_id(peer, away)
	if not await _until(func(): return Modes.current.counted.size() == 2 \
			and guest.global_position.distance_to(Arrivals.RELEASE) > 400.0):
		_fail("N3 both players must count")
		return
	var record: Dictionary = save.record(peer)
	record.merge({"home": "test_home", "door": "locked", "chest": {"test": 1}, "come_back": {"at": [1, 2, 3]}})
	if not main.homes.locked_on_host("test_home"):
		_fail("N3 test home was never locked")
		return
	main.combat.damage(guest, 100000.0, 0, {"fall": true})
	if not await _until(func(): return guest_back and not main.combat.is_dead(peer)):
		_fail("N3 guest did not come back")
		return
	if save.data.world != world or record != {"arrival": "pending"} or main.homes.locked_on_host("test_home") \
			or guest.global_position.distance_to(Arrivals.RELEASE) > 10.0:
		_fail("N3 guest record, place or count")
		return
	if Modes.current.counted.has(peer):
		print("CHECK FAIL N3 guest still counts at the desk")
	else:
		print("CHECK ok N3 guest back at the desk with a fresh record")
	main.add_days(6)
	var began := Time.get_ticks_msec()
	main.combat.damage(host, 100000.0, 0, {"fall": true})
	if not Modes.state.has("ended") or not Modes.state.ended.text.contains("DAY 6") \
			or not Modes.state.ended.text.contains("fell"):
		_fail("N4 last death did not end the city")
		return
	print("CHECK ok N4 city ended with the guest at the station")
	var file := _read("world.json")
	var elapsed := Time.get_ticks_msec() - began
	if not file.has("ended") or file.get("world") != world or elapsed > 1000:
		print("CHECK FAIL N5 ended missing or late at %d ms" % elapsed)
	else:
		print("CHECK ok N5 ended in %d ms, before any click" % elapsed)
	if not await _until(func(): return guest_card and host.dead):
		_fail("N4 guest did not see the card and note")
		return
	main.combat._back_prompt(host, Time.get_ticks_msec())
	if not main.combat._back_label.text.contains("Click to take the next train"):
		_fail("N4 missing restart prompt")
		return
	_done()


func _guest() -> void:
	if not await _until(func(): return main.in_game and main.local_player() != null and Modes.current_id == MODE):
		_fail("N3 guest could not join")
		return
	var me: Node = main.local_player()
	if not await _until(func(): return me.dead):
		_fail("N3 guest did not die")
		return
	me.ask_back()
	if not await _until(func(): return not me.dead and me.global_position.distance_to(Arrivals.RELEASE) < 10.0):
		_fail("N3 guest did not reach the desk")
		return
	_report.rpc_id(1, "back")
	if not await _until(func(): return Modes.state.has("ended") and main._ending_note != ""):
		_fail("N4 guest did not receive the ending")
		return
	_report.rpc_id(1, "card")


@rpc("any_peer", "call_remote", "reliable")
func _report(what: String) -> void:
	if multiplayer.is_server() and multiplayer.get_peers().has(Net.sender()):
		if what == "back":
			guest_back = true
		elif what == "card":
			guest_card = true


func _read(name_part: String) -> Dictionary:
	var value = JSON.parse_string(FileAccess.get_file_as_string(save.folder + name_part))
	return value if value is Dictionary else {}


func _fresh() -> bool:
	return Net.shared.get("day") == 0 and float(Rules.get_value("base:time_of_day")) == 17.0 \
		and not save.data.has("ended") and main.local_player().global_position.distance_to(Arrivals.RELEASE) < 10.0


func _click() -> void:
	if not FileAccess.file_exists(save.folder + "world.ended.json"):
		_fail("N6 no ended file after closing at the card")
		return
	var archive := _read("world.ended.json")
	if not _fresh() or not archive.has("ended") or archive.world == save.data.world:
		_fail("N6 reopening did not start a new city and set aside the old one")
		return
	print("ARCHIVE_ID " + str(archive.world))
	_world()
	Rules.set_value("base:respawn_time", 0)
	var host: Node = main.local_player()
	host.teleport(Arrivals.RELEASE + Vector3(0, 0, 450))
	main.combat.damage(host, 100000.0, 0, {"fall": true})
	if not await _until(func(): return host.dead and Modes.state.has("ended")):
		_fail("N6 no death card")
		return
	host.ask_back()


func _check_restart() -> void:
	if not _fresh() or Modes.current_id != MODE:
		_fail("N6 click did not start a fresh city")
		return
	for file in DirAccess.get_files_at(save.folder):
		if file.begins_with("world.ended.") and file != "world.ended.json":
			var archive := _read(file)
			if archive.has("ended"):
				print("CLICK_ID " + str(archive.world))
	_world()
	main.add_days(6)
	Rules.set_value("base:time_of_day", 21.0)
	if not save.finish_for_title():
		_fail("N7 alive save failed")
		return
	_done()


func _until(condition: Callable) -> bool:
	var limit := Time.get_ticks_msec() + 60000
	while not condition.call() and Time.get_ticks_msec() < limit:
		await get_tree().physics_frame
	return condition.call()


func _done() -> void:
	print("NO_BULL " + stage + " OK")
	main.quit_quietly()


func _fail(why: String) -> void:
	print("CHECK FAIL " + why)
	main.quit_quietly(1)
