extends Node
## Development tool: the spawn menu worked from the number pad (core/main.gd, spawn_screen;
## the keys are menu_1 to menu_9 and menu_back in mods/base/controls/default.json).
##     -- --host --spawnmenu --port=...
## Keys are made up and fed in as a real keyboard's would be (Input.parse_input_event), so
## they go through the same actions and the same _unhandled_input as a player's. Checks:
## the keys are bound and the list of controls names only those; Q opens the menu on the
## kinds; number pad 1 to 9 open a kind, every screen holds at most nine, "More" (9) turns
## the page, and the pages of all the kinds hold every thing in the menu exactly once;
## a number spawns that very thing and the menu stays; 0 goes back a page, then to the
## kinds, then closes the menu and frees the game; the top row's 1 to 9 and 0 work the open
## menu as the number pad does (a laptop has no number pad: pool P4), and with the menu shut
## neither the number pad nor the top row spawns anything (the top row is the weapons then).
##     --spawnmenu-break=pad-only   binds the menu to the number pad alone again: must FAIL
## Runs headless. Ends with SPAWNMENU: PASS or FAIL.

const Controls := preload("res://core/controls.gd")
const EXPECT := 10                # checks: a script error stops one part way, and that must not pass

var main: Node
var failed := 0
var said := 0
var spawned: Array = []          # ids, as the host makes them


func run(m: Node) -> void:
	main = m
	main.trainer.classic = true       # (this checks the classic menus, kept behind Settings > Classic menus; the one menu is tools/trainer.gd, item 357)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Hooks.on("entity_spawned", func(info: Dictionary): spawned.append(str(info["def"].get("id", ""))))
	await _wait(1.5)

	# --- the keys ---
	if "--spawnmenu-break=pad-only" in OS.get_cmdline_user_args():
		for n in range(0, 10):
			var act := "menu_back" if n == 0 else "menu_%d" % n
			for ev in InputMap.action_get_events(act):
				if ev is InputEventKey and (ev as InputEventKey).physical_keycode == KEY_0 + n:
					InputMap.action_erase_event(act, ev)
	var unbound: Array = []
	for n in range(1, 10):
		if not _bound("menu_%d" % n, KEY_KP_0 + n) or not _bound("menu_%d" % n, KEY_0 + n):
			unbound.append("menu_%d" % n)
	if not _bound("menu_back", KEY_KP_0) or not _bound("menu_back", KEY_0):
		unbound.append("menu_back")
	var row := {}
	for part in Controls.help.values():
		for r in part.get("rows", []):
			if r is Dictionary and "menu_back" in r.get("actions", []):
				row = r
	var named_ok := not row.is_empty()
	for piece in Controls.pieces(str(row.get("keys", ""))):
		if piece[0] == "key":
			var code := OS.find_keycode_from_string(str(piece[1]))
			named_ok = named_ok and ((code >= KEY_KP_0 and code <= KEY_KP_9) or (code >= KEY_0 and code <= KEY_9))
	_say(unbound.is_empty() and named_ok, "1 to 9 are menu_1 to menu_9 and 0 is menu_back, on the number pad and the top row both (unbound: %s); the list of controls has a line for them ('%s') naming only number keys" % [unbound, row.get("keys", "none")])

	# --- opening on the kinds ---
	_tap(KEY_Q)
	await _wait(0.2)
	var kinds: Array = main._spawn_kinds()
	_say(main.spawn_menu.visible and Net.ui_open and main.spawn_kind == "" and main.spawn_slots.size() == kinds.size() and kinds.size() >= 1 and kinds.size() <= 9
			and _buttons() == kinds.size() + 1,
		"Q opens the menu on the kinds: %d of them (%s), a button each and one for 0" % [kinds.size(), _texts()])

	# --- the things you ride: their own group, second after the vehicles, the board in it ---
	# (walaby, 2026-12-06: he could not find the skateboard among the props.)
	var ride_at := -1
	for k in kinds.size():
		if kinds[k]["kind"] == "ride":
			ride_at = k
	var ride_text: String = main.spawn_slots[ride_at]["text"] if ride_at >= 0 else ""
	var board_in_ride := false
	var board_in_props := false
	if ride_at >= 0:
		_tap(KEY_KP_1 + ride_at)
		await _wait(0.1)
		for sl in main.spawn_slots:
			board_in_ride = board_in_ride or (sl.get("id", "") == "base:skateboard" and sl["text"] == "Skateboard")
		_tap(KEY_KP_0)
		await _wait(0.1)
	for k in kinds:
		if k["kind"] == "prop":
			for d in k["entries"]:
				board_in_props = board_in_props or d["id"] == "base:skateboard"
	_say(ride_at == 1 and kinds[0]["kind"] == "vehicle" and ride_text.begins_with("Rides") and board_in_ride and not board_in_props and main.spawn_kind == "",
		"the things you ride have their own group, 2 on the first screen after the vehicles (at %d: '%s'), the Skateboard in it %s, not among the props %s" % [ride_at + 1, ride_text, board_in_ride, not board_in_props])

	# --- every thing, exactly once, nine to a screen at most ---
	var seen := {}
	var twice: Array = []
	var too_long: Array = []
	var pages_of := {}
	var walked_ok := true
	for k in kinds.size():
		_tap(KEY_KP_1 + k)
		await _wait(0.1)
		walked_ok = walked_ok and main.spawn_kind == kinds[k]["kind"] and main.spawn_page == 0
		var pages := 0
		while pages < 50:
			pages += 1
			if main.spawn_slots.size() > 9 or _buttons() != main.spawn_slots.size() + 1:
				too_long.append("%s page %d" % [main.spawn_kind, pages])
			var more := false
			for s in main.spawn_slots:
				if s.has("id"):
					if seen.has(s["id"]):
						twice.append(s["id"])
					seen[s["id"]] = true
				more = more or s.has("more")
			if not more:
				break
			walked_ok = walked_ok and main.spawn_slots.size() == 9 and main.spawn_slots[8].has("more")
			_tap(KEY_KP_9)
			await _wait(0.1)
		pages_of[kinds[k]["kind"]] = pages
		for i in pages:              # back down the pages, then to the kinds
			_tap(KEY_KP_0)
			await _wait(0.1)
		walked_ok = walked_ok and main.spawn_kind == "" and main.spawn_menu.visible
	var missing: Array = []
	for def in Mods.menu_entries():
		if not seen.has(def["id"]):
			missing.append(def["id"])
	_say(walked_ok and missing.is_empty() and twice.is_empty() and too_long.is_empty() and seen.size() == Mods.menu_entries().size(),
		"the pages hold all %d things in the menu, each once (missing %s, twice %s), at most nine to a screen (over: %s), 9 turning the page when there are more; pages by kind %s; 0 walks back to the kinds" % [Mods.menu_entries().size(), missing, twice, too_long, pages_of])

	# --- the long kind: page two, and back a page ---
	var longest := 0
	for k in kinds.size():
		if kinds[k]["entries"].size() > kinds[longest]["entries"].size():
			longest = k
	_tap(KEY_KP_1 + longest)
	await _wait(0.1)
	var first_page: Array = main.spawn_slots.duplicate()
	var paged: bool = first_page.size() == 9 and first_page[8].has("more")
	if paged:
		_tap(KEY_KP_9)
		await _wait(0.1)
		paged = main.spawn_page == 1 and main.spawn_slots[0]["id"] == kinds[longest]["entries"][8]["id"] and main._spawn_heading.text.contains("2/")
		_tap(KEY_KP_0)
		await _wait(0.1)
		paged = paged and main.spawn_page == 1 - 1 and main.spawn_kind == kinds[longest]["kind"] and main.spawn_slots == first_page
	_say(paged, "%s (%d) comes in pages: 9 turns to page 2, which starts with the ninth ('%s'), its heading says so ('%s'); 0 goes back to page 1, not to the kinds" % [kinds[longest]["kind"], kinds[longest]["entries"].size(), _texts(), main._spawn_heading.text])

	# --- choosing spawns that very thing ---
	spawned.clear()
	var want: String = main.spawn_slots[1]["id"] if main.spawn_slots.size() > 1 and main.spawn_slots[1].has("id") else ""
	_tap(KEY_KP_2)
	await _wait(0.4)
	_say(want != "" and spawned == [want] and main.spawn_menu.visible and main.spawn_kind == kinds[longest]["kind"],
		"number pad 2 spawns the second thing on the screen (%s; made %s), and the menu stays on that screen to spawn another" % [want, spawned])

	# --- the top row works the open menu too (a laptop has no number pad) ---
	spawned.clear()
	var want3: String = main.spawn_slots[2]["id"] if main.spawn_slots.size() > 2 and main.spawn_slots[2].has("id") else ""
	_tap(KEY_3)
	await _wait(0.4)
	_say(want3 != "" and spawned == [want3] and main.spawn_menu.visible,
		"the top row's 3 spawns the third thing on the screen as number pad 3 does (%s; made %s), for a keyboard with no number pad" % [want3, spawned])

	# --- 0 to the kinds (the top row's 0), 0 again closes ---
	_tap(KEY_0)
	await _wait(0.1)
	var at_kinds: bool = main.spawn_kind == "" and main.spawn_menu.visible and _texts().contains("0   Close")
	_tap(KEY_KP_0)
	await _wait(0.2)
	_say(at_kinds and not main.spawn_menu.visible and not Net.ui_open,
		"0 goes back to the kinds (its 0 reads Close: %s), and 0 there closes the menu and gives the game back (open %s, mouse free %s)" % [at_kinds, main.spawn_menu.visible, Net.ui_open])

	# --- shut, the number pad does nothing ---
	spawned.clear()
	_tap(KEY_KP_1)
	_tap(KEY_KP_2)
	_tap(KEY_2)
	await _wait(0.3)
	_tap(KEY_1)
	await _wait(0.1)
	_say(spawned.is_empty() and not main.spawn_menu.visible, "with the menu shut, number pad 1 and 2 and the top row's 2 and 1 (the weapons then) spawn nothing and open nothing (made %s)" % [spawned])

	# --- it opens again on the kinds, wherever it was left ---
	_tap(KEY_Q)
	await _wait(0.1)
	_tap(KEY_KP_1)
	await _wait(0.1)
	_tap(KEY_Q)
	await _wait(0.1)
	_tap(KEY_Q)
	await _wait(0.1)
	_say(main.spawn_menu.visible and main.spawn_kind == "", "shut on a kind's screen with Q, it opens again on the kinds (on '%s')" % main.spawn_kind)
	_tap(KEY_Q)
	await _wait(0.1)

	var ok := failed == 0 and said == EXPECT
	print("SPAWNMENU: %s" % ("PASS" if ok else "FAIL (%d failed, %d of %d checks said)" % [failed, said, EXPECT]))
	get_tree().quit(0 if ok else 1)


func _bound(action: String, code: int) -> bool:
	if not InputMap.has_action(action):
		return false
	for ev in InputMap.action_get_events(action):
		if ev is InputEventKey and (ev as InputEventKey).physical_keycode == code:
			return true
	return false


func _buttons() -> int:
	var n := 0
	for c in main._spawn_list.get_children():
		if c is Button and not c.is_queued_for_deletion():
			n += 1
	return n


func _texts() -> String:
	var out: Array = []
	for c in main._spawn_list.get_children():
		if c is Button and not c.is_queued_for_deletion():
			out.append(c.text)
	return ", ".join(out)


func _tap(code: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = code
		e.keycode = code
		e.pressed = down
		Input.parse_input_event(e)


func _say(ok: bool, what: String) -> void:
	said += 1
	print("SPAWNMENU %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
