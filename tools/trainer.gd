extends Node
## Check: the one menu (core/trainer.gd; item 357), worked by keys alone.
##     -- --host --trainer
##     -- --host --trainer --trainer-break=keys   up and down do nothing: must FAIL
##     -- --host --trainer --trainer-break=mods   only the base game's menu file is read: must FAIL
## Every key goes in as an event pushed to the viewport, as a keyboard's would: Q opens it, the
## arrows, Enter, Esc, Tab and typed letters work it. Walks every category from top to bottom by
## the down arrow and reads the row under the selection at each step: every rule of the old rules
## panel and every spawnable of the old spawn menu must be reached so. Then a switch ticked, a
## number stepped, a choice cycled, a thing spawned by Enter, a search typed, a row starred (and
## found under Favourites at the top), the example mod's own category and row, the panel's size
## the same at every row, Esc back and Q closes. Runs headless. Ends with TRAINER: PASS or FAIL.

var main: Node
var t: Node
var failed := 0
var _cfg_was := ""


func run(m: Node) -> void:
	main = m
	if FileAccess.file_exists(t_save()):
		_cfg_was = FileAccess.get_file_as_string(t_save())
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await _frames(20)
	t = main.trainer
	t.classic = false
	t.favs = []
	t.recent = []
	_key(KEY_Q)
	await _frames(2)
	_say(t.is_open() and Net.ui_open and t.cat == "", "Q opens the one menu on its categories (open %s, the mouse free %s)" % [t.is_open(), Net.ui_open])
	# Walk every category by keys alone.
	var reached := {}
	var size_was: Vector2 = t._panel.size
	var resized: Array = []
	var top: Array = t.listing()
	for ci in top.size():
		_go_top()
		for i in ci:
			_key(KEY_DOWN)
		var want: String = str(top[ci]["key"])
		_say_quiet(str(t.selected().get("key", "")) == want, "the down arrow reaches the category %s" % want)
		_key(KEY_ENTER)
		var seen := 0
		var n: int = t.shown.size()
		while seen < n:
			var r: Dictionary = t.selected()
			reached[str(r.get("rule", ""))] = true
			reached["spawn:" + str(r.get("spawn", ""))] = true
			reached[str(r.get("key", ""))] = true
			if t._panel.size != size_was and resized.size() < 4:
				resized.append("%s (%s)" % [r.get("key", "?"), t._panel.size])
			_key(KEY_DOWN)
			seen += 1
			if t.sel == 0:
				break
		await _frames(1)
	var rules_missed: Array = Mods.rules.keys().filter(func(id): return not reached.has(id))
	_say(rules_missed.is_empty(), "every rule of the old rules panel reached by the arrows (%d of %d; missed %s)" % [Mods.rules.size() - rules_missed.size(), Mods.rules.size(), str(rules_missed.slice(0, 5))])
	var spawn_missed: Array = []
	for def in Mods.menu_entries():
		if not reached.has("spawn:" + str(def["id"])):
			spawn_missed.append(str(def["id"]))
	_say(spawn_missed.is_empty() and Mods.menu_entries().size() > 0, "every spawnable of the old spawn menu reached by the arrows (%d of %d; missed %s)" % [Mods.menu_entries().size() - spawn_missed.size(), Mods.menu_entries().size(), str(spawn_missed.slice(0, 5))])
	var overlays_missed: Array = main.debug_menu.found.filter(func(e): return not reached.has("testers/overlay:" + str(e["id"])))
	_say(overlays_missed.is_empty(), "every overlay of the testers' menu reached (%d; missed %s)" % [main.debug_menu.found.size(), str(overlays_missed)])
	_say(resized.is_empty(), "the panel keeps its size at every row, its help line too (changed at %s)" % str(resized))
	_say(reached.has("example/rule:example:greeting") and reached.has("example/spawn:example:beach_ball"), "the example mod's category and its rows (its rule, its beach ball) come from its own menu file")

	# A switch, a number, a choice, by keys.
	_open_on("rules", "rule:base:blood")
	var was = Rules.get_value("base:blood")
	_key(KEY_ENTER)
	_say(Rules.get_value("base:blood") == (not was) and t.value_text(t.selected()) == ("[x]" if not was else "[ ]"), "Enter ticks a switch (Blood on the ground: %s to %s, shown %s)" % [was, Rules.get_value("base:blood"), t.value_text(t.selected())])
	_key(KEY_ENTER)
	_open_on("rules", "rule:base:gravity")
	var g := float(Rules.get_value("base:gravity"))
	_key(KEY_RIGHT)
	var g2 := float(Rules.get_value("base:gravity"))
	_key(KEY_LEFT)
	_say(g2 > g and is_equal_approx(float(Rules.get_value("base:gravity")), g), "right and left step a number (gravity %s, %s, back to %s)" % [g, g2, Rules.get_value("base:gravity")])
	_open_on("rules", "mode")
	var picks: Array = t.selected().get("choices", [])
	_say(picks.size() == Modes.available.size() and picks.size() > 0, "the game mode is a choice of every mode (%d)" % picks.size())

	# A spawn by Enter.
	var before: int = (main.spawned_by.get(multiplayer.get_unique_id(), []) as Array).size()
	var car := ""
	for def in Mods.menu_entries():
		if Mods.menu_group(def) == "vehicle" and car == "":
			car = str(def["id"])
	_open_on("vehicles", "spawn:" + car)
	_key(KEY_ENTER)
	await _frames(10)
	var after: int = (main.spawned_by.get(multiplayer.get_unique_id(), []) as Array).size()
	_say(after == before + 1 and t.is_open(), "Enter on a vehicle spawns it (%s: %d to %d) and the menu stays open" % [car, before, after])
	_say(t.recent.size() > 0 and str(t.recent[0]).ends_with("spawn:" + car), "it is first under Recent (%s)" % str(t.recent.slice(0, 1)))

	# Search by typing.
	_go_top()
	for ch in "horns":
		_key(OS.find_keycode_from_string(ch.to_upper()), ch.unicode_at(0))
	var hits: Array = t.listing().map(func(r): return str(r.get("rule", "")))
	_say(t.search == "horns" and hits.has("base:traffic_horns"), "typing searches every row (\"%s\": %s)" % [t.search, str(hits.slice(0, 4))])
	_key(KEY_ESCAPE)
	_say(t.search == "" and t.cat == "" and t.is_open(), "Esc clears the search")

	# Favourites.
	_open_on("world", "rule:base:traffic")
	var starred: String = str(t.selected().get("key", ""))
	_key(KEY_TAB)
	_key(KEY_ESCAPE)
	var first: Dictionary = t.listing()[0] if not t.listing().is_empty() else {}
	_say(t.cat == "" and str(first.get("key", "")) == "@fav" and str(t.selected().get("key", "")) == "world", "Tab stars a row, Favourites is first at the top (%s), and Esc came back onto World (%s)" % [first.get("name", "?"), t.selected().get("name", "?")])
	_go_top()
	_key(KEY_ENTER)
	_say(t.cat == "@fav" and str(t.selected().get("rule", "")) == "base:traffic", "the starred row is in it (%s; starred %s, favourites %s)" % [t.selected().get("name", "?"), starred, str(t.favs)])

	# Back and close.
	_key(KEY_ESCAPE)
	_key(KEY_ESCAPE)
	_say(not t.is_open() and not Net.ui_open, "Esc from the top closes it, the mouse taken back")
	_key(KEY_R)
	await _frames(2)
	_say(t.is_open() and t.cat == "rules", "R opens it on the rules")
	_key(KEY_Q)
	await _frames(2)
	_say(not t.is_open() and not Net.ui_open, "Q closes it")
	_say(not main.spawn_menu.visible and not main.rules_panel.visible, "the old spawn menu and rules panel stay shut")

	# -- --trainer-shots=<folder>: pictures of it open on two categories (a run with a window).
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trainer-shots=") and DisplayServer.get_name() != "headless":
			var dir := arg.get_slice("=", 1)
			DirAccess.make_dir_recursive_absolute(dir)
			for shot in [["vehicles", "spawn:" + car, "menu_vehicles"], ["rules", "rule:base:gravity", "menu_rules"]]:
				_open_on(shot[0], shot[1])
				for i in 3:
					_key(KEY_DOWN)
				await _frames(20)
				get_viewport().get_texture().get_image().save_png(dir.path_join(shot[2] + ".png"))
				print("TRAINER picture: %s" % shot[2])
			_key(KEY_Q)
	if _cfg_was != "":
		var f := FileAccess.open(t_save(), FileAccess.WRITE)
		f.store_string(_cfg_was)
	elif FileAccess.file_exists(t_save()):
		DirAccess.remove_absolute(t_save())
	print("TRAINER: %s (%d failed)" % ["PASS" if failed == 0 else "FAIL", failed])
	main.get_tree().quit(1 if failed else 0)


func t_save() -> String:
	return "user://menu.cfg"


func _key(code: int, uni: int = 0) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.unicode = uni if down else 0
		e.pressed = down
		get_viewport().push_input(e)


func _go_top() -> void:
	if not t.is_open():
		_key(KEY_Q)
	var guard := 0
	while (t.cat != "" or t.search != "") and guard < 6:
		_key(KEY_ESCAPE)
		guard += 1
	if not t.is_open():
		_key(KEY_Q)
	while t.sel != 0 and guard < 400:
		_key(KEY_UP)
		guard += 1


## Opens category `cat` by keys and moves down to the row whose key ends in `row`.
func _open_on(cat: String, row: String) -> void:
	_go_top()
	var guard := 0
	while str(t.selected().get("key", "")) != cat and guard < 40:
		_key(KEY_DOWN)
		guard += 1
	_key(KEY_ENTER)
	guard = 0
	while not str(t.selected().get("key", "")).ends_with("/" + row) and guard < 400:
		_key(KEY_DOWN)
		guard += 1


func _say(ok: bool, what: String) -> void:
	print("TRAINER %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _say_quiet(ok: bool, what: String) -> void:
	if not ok:
		_say(false, what)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame
