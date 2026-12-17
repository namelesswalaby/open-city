extends Node
## The one menu (item 357; walaby, 2026-12-09: "we need to combine the spawn and rule menu into one
## menu"). Spawning, the rules and the testers' tools in one list on one key (the action "menu",
## Q or the pad's d-pad up), laid out like the trainers players know from other open-world games.
##
## What is in it is data: every JSON file in each mod's menu/ folder (mods/base/menu/base.json
## says how a file is made). Categories at the top, each opening its rows. A row is one of four
## kinds: an action (Enter does it), a switch (Enter ticks it), a number (left and right step it,
## a slider shows it and takes the mouse) and a choice (left and right cycle it). The rows of a
## mod's rules and spawnables show up by themselves (all_rules, spawn_group), and a spawn group no
## row names gets a category of its own.
##
## Keys (a pad the same): up and down move; Enter, Space, right or A go in or do it; Esc,
## Backspace, left on a row that is not a number or a choice, or B go back; Q or Start close it;
## Tab or the pad's Y star the row (a starred row is listed under Favourites at the top; the last
## used are under Recent); any other letter types into the search, which looks through every row.
## The mouse clicks a row, drags a slider, and its wheel scrolls.
##
## The host decides, as before: a rule changed on a guest is refused (Rules.set_value), the
## testers' helpers are asked of the host (core/debug_menu.gd), a spawn is request_spawn.
## Favourites, recent and the classic-menus switch are kept in user://menu.cfg.
## The old spawn menu, rules panel and F7 panel stay behind the switch "Classic menus"
## (Settings), or -- --classic-menus. tools/trainer.gd checks this menu.

const FOLDER := "menu"
const SAVE := "user://menu.cfg"
const SHOWN := 14                 # rows the list shows at once (it scrolls; its size never changes)
const ROW_H := 24
const WIDTH := 470
const HELP_LINES := 3
const RECENT_MOST := 10
const SLOW := [1.0, 0.5, 0.25, 0.1]
const FASTER := [1, 10, 60, 240]
const WEATHER := ["turns by itself", "clear", "overcast", "drizzle", "rain", "storm", "fog"]
const MenuTheme := preload("res://core/menu_theme.gd")
const Controls := preload("res://core/controls.gd")

var main: Node
var cats: Array = []              # [{id, name, help, order}], in order
var rows: Dictionary = {}         # cat id -> [row]
var cat := ""                     # "" is the top level; "@fav", "@recent" the two lists of it
var sel := 0
var search := ""
var shown: Array = []             # the rows listed now
var favs: Array = []              # row keys
var recent: Array = []
var classic := false              # the three old menus instead (Settings)
var _back_sel: Array = []         # the top level's selection to come back to
var _layer: CanvasLayer
var _panel: PanelContainer
var _title: Label
var _scroll: ScrollContainer
var _list: VBoxContainer
var _help_label: Label
var _buttons: Array = []
var break_keys := OS.get_cmdline_user_args().has("--trainer-break=keys")    # (made fault: up and down do nothing)
var break_mods := OS.get_cmdline_user_args().has("--trainer-break=mods")    # (made fault: only the base game's file is read)


func setup(m: Node) -> void:
	main = m
	var cfg := ConfigFile.new()
	if cfg.load(SAVE) == OK:
		favs = cfg.get_value("menu", "favourites", [])
		recent = cfg.get_value("menu", "recent", [])
		classic = bool(cfg.get_value("menu", "classic", false))
	if OS.get_cmdline_user_args().has("--classic-menus"):
		classic = true
	elif OS.get_cmdline_user_args().has("--one-menu"):
		classic = false
	gather()


func _save() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("menu", "favourites", favs)
	cfg.set_value("menu", "recent", recent)
	cfg.set_value("menu", "classic", classic)
	cfg.save(SAVE)


# --- what is in it ---

## Reads every mod's menu files into categories and rows.
func gather() -> void:
	cats = []
	rows = {}
	var at := {}
	var named_groups := {}
	var files: Dictionary = Mods.data(FOLDER)
	for key in files:
		if break_mods and not str(key).begins_with("base:"):
			continue
		var f: Dictionary = files[key]
		for c in f.get("categories", []):
			if not (c is Dictionary) or str(c.get("id", "")) == "":
				continue
			var id := str(c["id"])
			if at.has(id):
				var old: Dictionary = cats[at[id]]
				for k in ["name", "order", "help"]:
					if c.has(k):
						old[k] = c[k]
			else:
				at[id] = cats.size()
				cats.append({"id": id, "name": str(c.get("name", id.capitalize())), "order": float(c.get("order", 100)), "help": str(c.get("help", ""))})
				rows[id] = []
		for r in f.get("rows", []):
			if r is Dictionary and r.has("spawn_group"):
				named_groups[str(r["spawn_group"])] = true
	for key in files:
		if break_mods and not str(key).begins_with("base:"):
			continue
		for r in (files[key] as Dictionary).get("rows", []):
			if not (r is Dictionary) or not rows.has(str(r.get("cat", ""))):
				continue
			var c := str(r["cat"])
			for row in _expand(r):
				row["cat"] = c
				row["key"] = c + "/" + str(row["key"])
				rows[c].append(row)
	# A spawn group no row names (a mod's new kind of thing) gets a category of its own.
	for def in Mods.menu_entries():
		var g: String = Mods.menu_group(def)
		if named_groups.has(g):
			continue
		named_groups[g] = true
		var id := "spawn_" + g
		cats.append({"id": id, "name": g.capitalize() + "s", "order": 95.0, "help": "Things of the kind %s, spawned in front of you." % g})
		rows[id] = []
		for row in _expand({"spawn_group": g}):
			row["cat"] = id
			row["key"] = id + "/" + str(row["key"])
			rows[id].append(row)
	cats.sort_custom(func(a, b): return a["order"] < b["order"] if a["order"] != b["order"] else a["name"] < b["name"])


## One row of a file, as the rows it stands for.
func _expand(r: Dictionary) -> Array:
	var out: Array = []
	if r.has("rule"):
		if Mods.rules.has(str(r["rule"])):
			out.append(_rule_row(str(r["rule"])))
	elif r.get("all_rules", false):
		var ids: Array = Mods.rules.keys()
		ids.sort_custom(func(a, b): return str(Mods.rules[a].get("name", a)) < str(Mods.rules[b].get("name", b)))
		for id in ids:
			out.append(_rule_row(id))
	elif r.has("spawn_group"):
		for def in Mods.menu_entries():
			if Mods.menu_group(def) == str(r["spawn_group"]) and (not r.has("only_mod") or str(def.get("mod", "")) == str(r["only_mod"])):
				out.append(_spawn_row(def))
	elif r.has("helper"):
		var h := _helper_row(str(r["helper"]))
		if not h.is_empty():
			out.append(h)
	elif r.has("do"):
		var d := _do_row(str(r["do"]))
		if not d.is_empty():
			out.append(d)
	elif r.get("overlays", false) and main.debug_menu:
		for e: Dictionary in main.debug_menu.found:
			var oid: String = e["id"]
			out.append({"key": "overlay:" + oid, "kind": "switch", "name": str(e["title"]),
				"help": "A testers' overlay (core/debug/%s.gd), on or off. Needs the cheat on." % oid,
				"get": func(): return main.debug_menu.on.has(oid),
				"set": func(v):
					if not main.debug_menu.turn(oid, bool(v)) and bool(v):
						main.toast("The testers' tools are a cheat: the host turns them on first")})
	elif r.get("mode", false):
		var ids: Array = Modes.available.keys()
		ids.sort()
		var names: Array = ids.map(func(m): return Modes.display_name(m))
		out.append({"key": "mode", "kind": "choice", "name": "Game mode", "choices": names,
			"help": "The game mode. Left and right choose; it starts at once.",
			"get": func(): return maxi(0, ids.find(Modes.current_id)),
			"set": func(i): Modes.start(ids[int(i)])})
	for row in out:
		if r.has("name"):
			row["name"] = str(r["name"])
		if r.has("help"):
			row["help"] = str(r["help"])
	return out


func _rule_row(id: String) -> Dictionary:
	var def: Dictionary = Mods.rules[id]
	var row := {"key": "rule:" + id, "rule": id, "name": str(def.get("name", id)),
		"help": str(def.get("help", "")),
		"get": func(): return Rules.get_value(id, def.get("default", 0.0)),
		"set": func(v):
			if not multiplayer.is_server():
				main.toast("Only the host can change the rules")
			Rules.set_value(id, v)}
	if str(def.get("type", "float")) == "bool":
		row["kind"] = "switch"
	else:
		row["kind"] = "number"
		row["min"] = float(def.get("min", 0.0))
		row["max"] = float(def.get("max", 100.0))
		row["step"] = float(def.get("step", 1.0 if str(def.get("type", "")) == "int" else 0.1))
	return row


func _spawn_row(def: Dictionary) -> Dictionary:
	var id := str(def["id"])
	var said := str(def.get("description", def.get("blurb", "")))
	return {"key": "spawn:" + id, "spawn": id, "kind": "action", "name": str(def.get("name", id)),
		"help": (said + "  " if said != "" else "") + "Enter: spawn it in front of you (%s)." % id,
		"do": func(): main._spawn_from_menu(id)}


func _helper_row(h: String) -> Dictionary:
	var dm: Node = main.debug_menu
	var personal_need := "" if multiplayer.is_server() else " The host must enable Testers for guests."
	var need := " Needs the testers' cheat on (Testers)."
	match h:
		"god":
			return {"key": "helper:god", "kind": "switch", "name": "God mode", "help": "You take no harm." + personal_need,
				"get": func(): return dm.has_god(multiplayer.get_unique_id()), "set": func(v): dm.personal("god", bool(v))}
		"restore":
			return {"key": "helper:restore", "kind": "action", "name": "Restore limbs",
				"help": "Restore lost limbs, stop bleeding and return to full health while alive." + personal_need,
				"do": func(): dm.personal("restore", true)}
		"freeze":
			return {"key": "helper:freeze", "kind": "switch", "name": "Freeze", "help": "Everything stands still (Testers has Step a frame)." + need,
				"get": func(): return dm.time_scale() == 0.0, "set": func(v): _help("time", 0.0 if v else 1.0)}
		"step":
			return {"key": "helper:step", "kind": "action", "name": "Step a frame", "help": "While frozen, one physics frame." + need,
				"do": func(): _help("step", 1)}
		"slow":
			return {"key": "helper:slow", "kind": "choice", "name": "Slow motion", "choices": SLOW.map(func(s): return "x%s" % str(s)),
				"help": "The pace of the whole game." + need,
				"get": func(): return maxi(0, SLOW.find(dm.time_scale())), "set": func(i): _help("time", SLOW[int(i)])}
		"traffic":
			return {"key": "helper:traffic", "kind": "switch", "name": "Traffic", "help": "The traffic off and back as it was." + need,
				"get": func(): return int(Rules.get_value("base:traffic", 16)) > 0, "set": func(v): _help("traffic", bool(v))}
		"hour":
			return {"key": "helper:hour", "kind": "number", "name": "Hour", "min": 0.0, "max": 23.0, "step": 1.0,
				"help": "The hour of the day, set." + need,
				"get": func(): return floorf(float(Rules.get_value("base:time_of_day", 12.0))), "set": func(v): _help("hour", float(v))}
		"clock":
			return {"key": "helper:clock", "kind": "choice", "name": "Clock faster", "choices": FASTER.map(func(s): return "x%d" % s),
				"help": "The day goes by this many times faster." + need, "get": func(): return _remembered("clock"),
				"set": func(i):
					_remember("clock", int(i))
					_help("clock", FASTER[int(i)])}
		"weather":
			return {"key": "helper:weather", "kind": "choice", "name": "Weather", "choices": WEATHER,
				"help": "The weather held, or left to turn by itself." + need,
				"get": func(): return clampi(int(Rules.get_value("base:weather_hold", 0)), 0, WEATHER.size() - 1), "set": func(i): _help("weather", int(i))}
		"save_place":
			return {"key": "helper:save_place", "kind": "action", "name": "Save this place",
				"help": "A line in the play log's places file, to start at again (-- --at=x,z).",
				"do": func():
					if main.play_info:
						main.play_info.save_place("from the menu")
						main.toast("Place saved")}
	return {}


func _do_row(d: String) -> Dictionary:
	match d:
		"undo":
			return {"key": "do:undo", "kind": "action", "name": "Delete the last spawned", "help": "Takes away the last thing you spawned (Z does it too).",
				"do": func(): main.rpc_id(1, "request_undo")}
		"waypoint":
			return {"key": "do:waypoint", "kind": "action", "name": "Go to the waypoint", "help": "Puts you at the map's waypoint (M sets one). Needs the rule Teleport from map (cheat) on.",
				"do": func():
					var w = main.map_view.waypoint if main.map_view else null
					if not (w is Vector3):
						main.toast("No waypoint: set one on the map (M)")
					elif not bool(Rules.get_value("base:teleport", false)):
						main.toast("Teleport is a cheat: the host turns it on (Player)")
					else:
						main.rpc_id(1, "request_teleport", w.x, w.z)}
		"options":
			return {"key": "do:options", "kind": "action", "name": "Options", "help": "The display, sound, keys and the rest (Esc opens them too).",
				"do": func():
					close()
					main.options_panel.set_title(false)
					main.options_panel.show()
					main._set_ui_open(true)
					main._focus_first(main.options_panel)}
		"classic_menus":
			return {"key": "do:classic", "kind": "switch", "name": "Classic menus", "help": "The three old menus instead of this one: Q the spawn menu (1 to 9), R the rules, F7 the testers'.",
				"get": func(): return classic,
				"set": func(v):
					classic = bool(v)
					_save()}
		"keys":
			return {"key": "do:keys", "kind": "action", "name": "This menu's keys", "help": "Up, down: move. Enter, right: in, do. Esc, left: back. Q: close. Tab: star. Letters: search. A pad: d-pad, A, B, Y.",
				"do": func(): main.toast("Up, down move; Enter in; Esc back; Q closes; Tab stars; type to search")}
	return {}


var _memory := {}
func _remembered(k: String) -> int:
	return int(_memory.get(k, 0))
func _remember(k: String, v: int) -> void:
	_memory[k] = v


func _help(what: String, value) -> void:
	if not main.debug_menu.allowed():
		main.toast("The testers' tools are a cheat: the host turns it on (Testers)")
		return
	main.debug_menu.help(what, value)


## Every row of every category (a row listed in two categories, twice).
func all_rows() -> Array:
	var out: Array = []
	for c in cats:
		out.append_array(rows[c["id"]])
	return out


func find_row(key: String) -> Dictionary:
	for r in all_rows():
		if r["key"] == key:
			return r
	return {}


# --- the list as it is now ---

## The rows listed: the categories (with Favourites and Recent) at the top, a category's rows in
## it, and with a search the rows of every category whose name holds it.
func listing() -> Array:
	var out: Array = []
	if search != "":
		var s := search.to_lower()
		var seen := {}
		for r in all_rows():
			var k := str(r["key"]).get_slice("/", 1)
			if not seen.has(k) and (str(r["name"]).to_lower().contains(s) or str(r.get("rule", r.get("spawn", ""))).to_lower().contains(s)):
				seen[k] = true
				out.append(r)
		return out
	if cat == "":
		if not favs.is_empty():
			out.append({"key": "@fav", "kind": "category", "name": "Favourites", "help": "The rows you starred (Tab or Y on a row)."})
		if not recent.is_empty():
			out.append({"key": "@recent", "kind": "category", "name": "Recent", "help": "The rows you used last."})
		for c in cats:
			if not rows[c["id"]].is_empty():
				out.append({"key": c["id"], "kind": "category", "name": c["name"], "help": c["help"]})
		return out
	if cat == "@fav" or cat == "@recent":
		for k in (favs if cat == "@fav" else recent):
			var r := find_row(k)
			if not r.is_empty():
				out.append(r)
		return out
	return rows.get(cat, [])


func title() -> String:
	if search != "":
		return "MENU · search: %s_" % search
	if cat == "":
		return "MENU"
	if cat == "@fav":
		return "MENU · Favourites"
	if cat == "@recent":
		return "MENU · Recent"
	for c in cats:
		if c["id"] == cat:
			return "MENU · " + str(c["name"])
	return "MENU"


func value_text(r: Dictionary) -> String:
	match str(r["kind"]):
		"switch":
			return "[x]" if bool(r["get"].call()) else "[ ]"
		"number":
			var v := float(r["get"].call())
			return ("%.2f" % v).trim_suffix("0").trim_suffix("0").trim_suffix(".")
		"choice":
			var ch: Array = r["choices"]
			return "< %s >" % str(ch[clampi(int(r["get"].call()), 0, ch.size() - 1)]) if not ch.is_empty() else ""
		"category":
			return ">"
	return ""


func selected() -> Dictionary:
	return shown[sel] if sel >= 0 and sel < shown.size() else {}


# --- what the keys do (each a function, so the check drives them as the keys do) ---

func move(d: int) -> void:
	if break_keys or shown.is_empty():
		return
	sel = posmod(sel + d, shown.size())
	_show_selection()


## Enter: into a category, or the row done (an action), ticked (a switch), stepped on (a choice).
func enter() -> void:
	var r := selected()
	if r.is_empty():
		return
	match str(r["kind"]):
		"category":
			_back_sel.append(str(r["key"]))
			cat = str(r["key"])
			search = ""
			_refresh(0)
		"action":
			_used(r)
			r["do"].call()
		"switch":
			_used(r)
			r["set"].call(not bool(r["get"].call()))
		"choice":
			step(1)
		"number":
			step(1)
	_draw_values()


## Left and right: a number stepped, a choice cycled; on other rows right is enter, left back.
func step(d: int) -> void:
	var r := selected()
	if r.is_empty():
		return
	match str(r["kind"]):
		"number":
			_used(r)
			var v := clampf(float(r["get"].call()) + d * float(r["step"]), float(r["min"]), float(r["max"]))
			r["set"].call(v)
		"choice":
			_used(r)
			var n: int = (r["choices"] as Array).size()
			r["set"].call(posmod(int(r["get"].call()) + d, n))
		_:
			if d > 0:
				enter()
			else:
				back()
			return
	_draw_values()


func back() -> void:
	if search != "":
		search = ""
		_refresh(0)
	elif cat != "":
		var came_from := cat
		cat = ""
		_refresh(0)
		for i in shown.size():            # back on the category it came from (Favourites may have come above it)
			if str(shown[i]["key"]) == came_from:
				sel = i
				_show_selection()
	else:
		close()


func star() -> void:
	var r := selected()
	if r.is_empty() or str(r["kind"]) == "category":
		return
	var k := str(r["key"])
	if favs.has(k):
		favs.erase(k)
		main.toast("Taken out of Favourites")
	else:
		favs.append(k)
		main.toast("Starred: in Favourites")
	_save()
	_refresh(sel)


func type_text(t: String) -> void:
	search += t
	_refresh(0)


func _used(r: Dictionary) -> void:
	var k := str(r["key"])
	recent.erase(k)
	recent.push_front(k)
	if recent.size() > RECENT_MOST:
		recent.resize(RECENT_MOST)
	_save()


# --- opening and closing ---

func is_open() -> bool:
	return _layer != null and _layer.visible


func open(at: String = "") -> void:
	if _layer == null:
		_build()
	gather()                       # (a rule or a mod may have come since)
	search = ""
	_back_sel = []
	cat = at if rows.has(at) else ""
	_layer.visible = true
	main._set_ui_open(true)
	_refresh(0)


func close() -> void:
	if is_open():
		_layer.visible = false
		main._set_ui_open(false)


func toggle(at: String = "") -> void:
	if is_open():
		close()
	else:
		open(at)


func _input(event: InputEvent) -> void:
	if not is_open() or Controls.listening:
		return
	var vp := get_viewport()
	if event is InputEventMouse:
		return
	if event is InputEventKey:
		var k := event as InputEventKey
		if not k.pressed:
			vp.set_input_as_handled()
			return
		# Godot's own ui_ actions, not key codes (tools/remap.gd R2, tools/padmap.py): a space
		# typed into the search is told from Enter by its character.
		if search != "" and k.unicode == 32:
			type_text(" ")
		elif event.is_action_pressed("ui_up", true):
			move(-1)
		elif event.is_action_pressed("ui_down", true):
			move(1)
		elif event.is_action_pressed("ui_left", true):
			step(-1)
		elif event.is_action_pressed("ui_right", true):
			step(1)
		elif event.is_action_pressed("ui_accept", true):     # (an echo is caught here and does nothing, not typed)
			if not k.echo:
				enter()
		elif event.is_action_pressed("ui_cancel", true):
			if not k.echo:
				back()
		elif event.is_action_pressed("ui_text_backspace", true):
			if search != "":
				search = search.left(-1)
				_refresh(0)
			elif not k.echo:
				back()
		elif event.is_action_pressed("ui_focus_next", true):
			if not k.echo:
				star()
		elif InputMap.has_action("menu") and event.is_action_pressed("menu") and search == "":
			close()
		elif k.unicode >= 32 and not k.ctrl_pressed and not k.meta_pressed:
			type_text(char(k.unicode))
		vp.set_input_as_handled()
		return
	if event is InputEventJoypadButton:
		var b := event as InputEventJoypadButton
		if b.pressed:
			match b.button_index:
				JOY_BUTTON_DPAD_UP: move(-1)
				JOY_BUTTON_DPAD_DOWN: move(1)
				JOY_BUTTON_DPAD_LEFT: step(-1)
				JOY_BUTTON_DPAD_RIGHT: step(1)
				JOY_BUTTON_A: enter()
				JOY_BUTTON_B: back()
				JOY_BUTTON_Y: star()
				JOY_BUTTON_START: close()
		vp.set_input_as_handled()
	elif event is InputEventJoypadMotion:
		vp.set_input_as_handled()


# --- how it looks: a panel of fixed size at the left, its list, the help line under it ---

func _build() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 40
	_layer.visible = false
	add_child(_layer)
	_panel = PanelContainer.new()
	_panel.name = "OneMenu"
	MenuTheme.apply(_panel)
	_panel.position = Vector2(20, 60)
	_layer.add_child(_panel)
	var box := VBoxContainer.new()
	_panel.add_child(box)
	_title = Label.new()
	_title.clip_text = true
	_title.custom_minimum_size = Vector2(WIDTH, 0)
	box.add_child(_title)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.custom_minimum_size = Vector2(WIDTH, SHOWN * (ROW_H + 2))
	box.add_child(_scroll)
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", 2)
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_list)
	box.add_child(HSeparator.new())
	_help_label = Label.new()
	_help_label.name = "OneMenuHelp"
	_help_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_help_label.max_lines_visible = HELP_LINES
	_help_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_help_label.clip_text = true
	_help_label.add_theme_font_size_override("font_size", 12)
	_help_label.custom_minimum_size = Vector2(WIDTH, 0)
	box.add_child(_help_label)
	_help_label.text = "x\nx\nx"
	_help_label.custom_minimum_size.y = _help_label.get_minimum_size().y      # three lines high, always
	var foot := Label.new()
	foot.add_theme_font_size_override("font_size", 11)
	foot.text = "Up/Down  Enter: in  Esc: back  Left/Right: change  Tab: star  type: search"
	foot.clip_text = true
	foot.custom_minimum_size = Vector2(WIDTH, 0)
	box.add_child(foot)


func _refresh(at: int) -> void:
	shown = listing()
	sel = clampi(at, 0, maxi(0, shown.size() - 1))
	if _layer == null:
		return
	_title.text = title()
	for b in _buttons:
		_list.remove_child(b)
		b.queue_free()
	_buttons = []
	for i in shown.size():
		var r: Dictionary = shown[i]
		var b := Button.new()
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size = Vector2(WIDTH - 16, ROW_H)
		b.focus_mode = Control.FOCUS_NONE
		b.clip_text = true
		var name_text := str(r["name"])
		if search != "" and str(r.get("cat", "")) != "":
			name_text = "%s · %s" % [_cat_name(str(r["cat"])), name_text]
		if favs.has(str(r["key"])):
			name_text = "* " + name_text
		b.text = name_text
		var idx := i
		b.pressed.connect(func():
			sel = idx
			if str(r["kind"]) != "number":
				enter()
			_show_selection())
		b.mouse_entered.connect(func():
			sel = idx
			_show_selection())
		var value := Label.new()
		value.name = "Value"
		value.mouse_filter = Control.MOUSE_FILTER_IGNORE
		value.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		value.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
		value.offset_left = -120
		value.offset_right = -6
		b.add_child(value)
		if str(r["kind"]) == "number":
			var slider := HSlider.new()
			slider.name = "Slider"
			slider.min_value = float(r["min"])
			slider.max_value = float(r["max"])
			slider.step = float(r["step"])
			slider.focus_mode = Control.FOCUS_NONE
			slider.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
			slider.offset_left = -230
			slider.offset_right = -70
			slider.value = float(r["get"].call())
			slider.value_changed.connect(func(v):
				if absf(v - float(r["get"].call())) > 0.0001:
					r["set"].call(v)
					_draw_values())
			b.add_child(slider)
			value.offset_left = -64
		_list.add_child(b)
		_buttons.append(b)
	_draw_values()
	_show_selection()


func _cat_name(id: String) -> String:
	for c in cats:
		if c["id"] == id:
			return str(c["name"])
	return id


func _draw_values() -> void:
	for i in mini(_buttons.size(), shown.size()):
		var b: Button = _buttons[i]
		(b.get_node("Value") as Label).text = value_text(shown[i])
		var s := b.get_node_or_null("Slider") as HSlider
		if s:
			s.set_value_no_signal(float(shown[i]["get"].call()))


func _show_selection() -> void:
	if _layer == null:
		return
	for i in _buttons.size():
		(_buttons[i] as Button).modulate = Color(1, 0.9, 0.35) if i == sel else Color(1, 1, 1)
	var r := selected()
	_help_label.text = str(r.get("help", "")) if not r.is_empty() else ("Nothing holds \"%s\"." % search if search != "" else "")
	if sel < _buttons.size():
		_scroll.ensure_control_visible(_buttons[sel])
