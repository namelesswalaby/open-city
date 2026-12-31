extends Node
## Check: Tag ends when another mode is picked. The host picks Tag and then the sandbox on the rules menu's own list,
## with key presses, TRIES times over, as a player does. A key press is taken in before the frame's physics step, and the
## mode it ends is only taken off at that step's end: Tag had one more step, found the new mode's state empty, picked
## somebody as IT in it, said so, and left "Player 1 is IT" on every player's screen for good.
##     host:  godot --headless --path . tools/tag_switch.tscn -- --host
##     guest: godot --headless --path . tools/tag_switch.tscn -- --join=127.0.0.1
##   T1 each time Tag runs: somebody is IT, and the line on the screen says who;
##   T2 each time it is left for the sandbox: nobody is IT, there is no line, and nobody is called IT after it.
## The guest judges the same two from what its own copy has. Ends TAG_SWITCH: PASS or FAIL (TAG_SWITCH guest: for the guest).
## Made fault: --tag-break=awake (host) leaves the ended Tag its last step, as before: T2 must FAIL on both.
const TRIES := 8
const DONE := "tag_switch_done"
var main: Node
var failed := 0
var said_it := 0                  # "... is IT!" said since the last change of mode
var ran := 0
var left := 0
var bad: Array = []


func _ready() -> void:
	run.call_deferred()


func _who() -> String:
	return "TAG_SWITCH" if multiplayer.is_server() else "TAG_SWITCH guest"


func _say(ok: bool, what: String) -> void:
	failed += int(not ok)
	print("%s %s: %s" % [_who(), "ok" if ok else "FAIL", what])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Modes.announced.connect(func(text: String): said_it += int(text.ends_with(" is IT!")))
	Modes.mode_changed.connect(_changed)
	if multiplayer.is_server():
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
		_say(not multiplayer.get_peers().is_empty(), "a guest came")
		await _wait(3.0)
		var by_key := 0
		for i in TRIES:
			by_key += int(await _pick("base:tag"))
			await _wait(1.0 + 0.07 * i)
			by_key += int(await _pick("base:sandbox"))
			await _wait(1.0)
		_say(by_key == TRIES * 2, "the modes were picked on the menu by key press (%d of %d)" % [by_key, TRIES * 2])
		Net.share(DONE, true)
		await _wait(1.0)
	else:
		var t := 0.0
		while not Net.shared.get(DONE, false) and t < 150.0:
			await _wait(0.1)
			t += 0.1
	_say(ran == TRIES, "T1 Tag ran with somebody IT and a line saying so, %d of %d times" % [ran, TRIES])
	_say(left == TRIES and bad.is_empty(), "T2 Tag left for the sandbox %d times: %d times somebody was still IT in it%s" % [left, bad.size(), "" if bad.is_empty() else ", the first: " + str(bad[0])])
	print("%s: %s" % [_who(), "PASS" if failed == 0 else "FAIL (%d)" % failed])
	get_tree().quit(1 if failed > 0 else 0)


## Every change of mode, on this machine: what it has 0.7 s later.
func _changed(id: String) -> void:
	said_it = 0
	await _wait(0.7)
	if Modes.current_id != id:
		return
	if id == "base:tag":
		ran += int(int(Modes.state.get("it", 0)) != 0 and " is IT" in str(Modes.state.get("hud", "")))
	elif id == "base:sandbox":
		left += 1
		if Modes.state.has("it") or Modes.state.has("hud") or said_it > 0:
			bad.append("the line '%s', IT %s, said %d times" % [Modes.state.get("hud", ""), Modes.state.get("it", "nobody"), said_it])


## Picks a mode on the rules menu's list as a player with a keyboard does. Whether it took.
func _pick(id: String) -> bool:
	var list: OptionButton = main.mode_picker
	var popup := list.get_popup()
	list.show_popup()
	await get_tree().process_frame
	for i in list.item_count:
		if list.get_item_metadata(i) == id:
			popup.set_focused_item(i)
	for down in [true, false]:
		var key := InputEventKey.new()
		key.keycode = KEY_ENTER
		key.physical_keycode = KEY_ENTER
		key.pressed = down
		Input.parse_input_event(key)
		await get_tree().process_frame
		await get_tree().process_frame
	popup.hide()
	return Modes.current_id == id
