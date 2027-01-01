extends Node
## Player homes, step H5: the wardrobe (Ada's design, DEVLOG Iteration 216, S1, S7 rule 9, Part 4 H5).
## One node, "Wardrobe" under main, the same path on every machine for its RPCs.
##
## A look is how a player chooses to appear:
##     { "pieces": { "hair": "hair_long", "beard": "" }, "colours": { "shirt": "#a5463b", "skin": "#c68e62" } }
## Pieces are names from the figure's "variants" (mods/<mod>/figures/person.json), colours are from the
## wardrobe's lists in data (mods/<mod>/wardrobe/<name>.json: "figure", "pieces" (which variant groups
## may be chosen) and "colours" (role -> the colours that may be chosen)). A part left out is the
## player's default (the piece their number picks, the shirt colour their id gives).
##
## - **Kept on the player's own machine**: `user://player.cfg`, section [look] (beside the secret of
##   core/world_save.gd). It goes with the player into every game; the host keeps nothing of it.
##   A test or tool keeps none, unless it says `--look-file=<word>` (user://looks_test/<word>.cfg).
## - **Sent on joining** (and again when it is changed at a wardrobe), to the host only.
## - **Checked by the host** (rule 9): only pieces in the figure's variants for a group the wardrobe
##   lists, only colours in the wardrobe's list for that role; anything else (an unknown piece, a
##   colour not listed, a part nobody has, a text too long) is left out, so that part is the default.
##   Who sent it is the network's word, never the message's. Two looks a second at most from one player.
## - **Shared**: the host puts every player's checked look in Net.shared["looks"] (peer -> look), and
##   every machine's bodies are dressed from that, its own included (core/player.gd, _build_body).
## - **The screen**: inside a home, within reach of its wardrobe marker (core/homes/wardrobe.gd), the
##   use key opens a plain screen: each piece and colour stepped through with < and >, Keep (saved and
##   sent) or Default (everything back to the default). Anyone inside may use it; it changes only them.
## - **In a shop** (item 792): a marker with a `shop` (a fitting room, a hairdresser's chair; its list and
##   prices in mods/<mod>/fittings/<name>.json) opens the same screen anywhere, stepping only through the
##   shop's parts. What is tried on is worn at once, and every machine sees it (the host takes it: only a
##   part the shop sells may differ from what the player owns). Pay: the host charges the purse the sum
##   of the changed parts' prices, and it is kept. Put it back, walk off (LEAVE metres from the marker)
##   or be short of money: the host puts back the look they own.

const Controls := preload("res://core/controls.gd")
const WardrobeMark := preload("res://core/homes/wardrobe.gd")
const PLAYER_CFG := "user://player.cfg"
const TEST_DIR := "user://looks_test/"
const ASKS_A_SECOND := 2
const REACH := 2.0                         # metres from the wardrobe marker the screen can be opened
const LEAVE := 5.0                         # metres from a shop's marker a player may walk while trying things on (item 792)
const LONGEST := 32                       # characters in a piece's name or a colour

var main: Node
var cfg_path := ""                         # where this machine keeps its look ("" = nowhere: a test or tool)
var mine: Dictionary = {}                  # this machine's chosen look, as kept
var unchecked := false                     # tools/wardrobe.gd --wardrobe-break=unchecked: the host takes a look as sent (the check must fail)
var looks: Dictionary = {}                 # host: peer -> the look it took for them
var dropped := 0                           # host: parts of looks its check left out (for the checks)
var rebuilt := 0                           # this machine: bodies dressed again because a look changed (for the checks)
var _sent_on := 0                          # the network id this machine last sent its look under
var _asks: Dictionary = {}                 # peer -> [msec of each look in the last second]
var _shown: Dictionary = {}                # peer -> the look their body was last dressed in
var _dress_in := 0.0
var _marks: Dictionary = {}                # place id -> its wardrobe marker (or null)
var _prompt: Label
var _screen: PanelContainer
var _draft: Dictionary = {}                # the look on the screen, not yet kept
var _rows: VBoxContainer
var _tap := false
var shop := ""                             # the shop whose screen is open here ("" = a home's wardrobe)
var _screen_mark: Node3D                   # the staffed chair that opened this screen
var _shop_mark: Node3D                     # the shop marker the prompt is at
var _try_dirty := false                    # the draft changed and is not yet sent to the host
var _try_in := 0.0
var paid: Dictionary = {}                  # host: peer -> the look they own (as taken from their wardrobe or paid for)
var trying: Dictionary = {}                # host: peer -> {"shop": id, "at": the marker's place}
var _tries: Dictionary = {}                # host: peer -> [msec of each try in the last second]
var free_break := false                    # tools/fitting.gd --fitting-break=free: the host never puts back (F2, F5, F6 must FAIL)


func setup(m: Node) -> void:
	main = m
	cfg_path = _cfg_path()
	mine = load_look()
	unchecked = OS.get_cmdline_user_args().has("--wardrobe-break=unchecked")
	free_break = OS.get_cmdline_user_args().has("--fitting-break=free")
	multiplayer.peer_disconnected.connect(_on_left, CONNECT_DEFERRED)     # (after the network poll, as main's: core/main.gd, Iteration 258)
	var layer := CanvasLayer.new()
	layer.layer = 4
	add_child(layer)
	_prompt = Label.new()
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt.position.y -= 120
	_prompt.add_theme_font_size_override("font_size", 20)
	_prompt.add_theme_color_override("font_outline_color", Color.BLACK)
	_prompt.add_theme_constant_override("outline_size", 6)
	_prompt.hide()
	layer.add_child(_prompt)
	_screen = PanelContainer.new()
	_screen.set_anchors_preset(Control.PRESET_CENTER)
	_screen.hide()
	layer.add_child(_screen)
	_rows = VBoxContainer.new()
	_screen.add_child(_rows)


# --- the data, and the host's check ---

## The wardrobe file for the players' figure (the last mod's wins whole).
static func def() -> Dictionary:
	var out: Dictionary = {}
	var files: Dictionary = Mods.data("wardrobe")
	for key in files:
		if str(files[key].get("figure", "")) == "base:person":
			out = files[key]
	return out


## The choices: group -> its pieces (each once, in the figure's order), role -> its colours.
static func choices() -> Dictionary:
	var d := def()
	var variants: Dictionary = Mods.data("figures").get(str(d.get("figure", "")), {}).get("variants", {})
	var pieces: Dictionary = {}
	for group in d.get("pieces", []):
		var names: Array = []
		for n in variants.get(str(group), []):
			if not names.has(str(n)):
				names.append(str(n))
		if not names.is_empty():
			pieces[str(group)] = names
	var colours: Dictionary = {}
	var listed: Dictionary = d.get("colours", {})
	for role in listed:
		var list: Array = []
		for c in listed[role]:
			list.append(str(c).to_lower())
		if not list.is_empty():
			colours[str(role)] = list
	return {"pieces": pieces, "colours": colours}


## The host's check (rule 9): only what the data allows; anything else is left out (the default).
static func check(look) -> Dictionary:
	var out := {"pieces": {}, "colours": {}}
	if not look is Dictionary:
		return out
	var allowed := choices()
	for part in ["pieces", "colours"]:
		var given = look.get(part)
		if not given is Dictionary:
			continue
		for key in given:
			var v = given[key]
			if not key is String or not v is String or v.length() > LONGEST:
				continue
			var list: Array = allowed[part].get(key, [])
			var val: String = v.to_lower() if part == "colours" else v
			if list.has(val):
				out[part][key] = val
	return out


## How many parts of a look the check would leave out (for the host's count).
static func parts_in(look) -> int:
	var n := 0
	if look is Dictionary:
		for part in ["pieces", "colours"]:
			if look.get(part) is Dictionary:
				n += (look[part] as Dictionary).size()
	return n


## The look the host took for a player, as every machine is told it ({} until it is told).
static func look_of(peer: int) -> Dictionary:
	var all = Net.shared.get("looks", {})
	if not all is Dictionary:
		return {}
	var l = all.get(peer, {})
	return l if l is Dictionary else {}


## A look's colours as role -> Color (a colour that does not read is left out).
static func colours_of(look: Dictionary) -> Dictionary:
	var out: Dictionary = {}
	var given = look.get("colours", {})
	if given is Dictionary:
		for role in given:
			if given[role] is String and Color.html_is_valid(given[role]):
				out[role] = Color.html(given[role])
	return out


# --- kept on this machine ---

func _cfg_path() -> String:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--look-file="):
			var word := arg.get_slice("=", 1)
			if word != "" and word.length() <= 32 and word.replace("-", "_").is_valid_ascii_identifier():
				return TEST_DIR + word + ".cfg"
	if main != null and main.has_method("plays_only") and main.plays_only():
		return PLAYER_CFG
	return ""


func load_look() -> Dictionary:
	var out := {"pieces": {}, "colours": {}}
	if cfg_path == "":
		return out
	var cfg := ConfigFile.new()
	if cfg.load(cfg_path) != OK:
		return out
	for part in ["pieces", "colours"]:
		var section: String = "look_" + part
		if cfg.has_section(section):
			for key in cfg.get_section_keys(section):
				out[part][key] = str(cfg.get_value(section, key, ""))
	return out


## Keep a look on this machine (other sections of the file, the secret among them, are left as they are).
func save_look(look: Dictionary) -> bool:
	if cfg_path == "":
		return false
	if cfg_path.begins_with(TEST_DIR):
		DirAccess.make_dir_recursive_absolute(TEST_DIR)
	var cfg := ConfigFile.new()
	cfg.load(cfg_path)
	for part in ["pieces", "colours"]:
		var section: String = "look_" + part
		if cfg.has_section(section):
			cfg.erase_section(section)
		var given = look.get(part, {})
		if given is Dictionary:
			for key in given:
				cfg.set_value(section, str(key), str(given[key]))
	return cfg.save(cfg_path) == OK


## The look chosen (the screen's Keep, or a check): kept here, and sent to the host.
func choose(look: Dictionary) -> void:
	mine = look.duplicate(true)
	save_look(mine)
	_send()


func _send() -> void:
	if multiplayer.multiplayer_peer == null:
		return
	_sent_on = multiplayer.get_unique_id()
	if multiplayer.is_server():
		take(1, mine)
	else:
		send_look.rpc_id(1, mine)


# --- the host ---

@rpc("any_peer", "call_remote", "reliable")
func send_look(look: Dictionary) -> void:
	if not multiplayer.is_server():
		return
	var peer := multiplayer.get_remote_sender_id()     # (who sent it is the network's word, never the message's)
	var now := Time.get_ticks_msec()
	var recent: Array = (_asks.get(peer, []) as Array).filter(func(t): return now - int(t) < 1000)
	if recent.size() >= ASKS_A_SECOND:
		_asks[peer] = recent
		return
	recent.append(now)
	_asks[peer] = recent
	take(peer, look)


func take(peer: int, look) -> void:
	var c: Dictionary = (look if look is Dictionary else {}) if unchecked else check(look)
	if not unchecked:
		dropped += parts_in(look) - parts_in(c)
	looks[peer] = c
	paid[peer] = c.duplicate(true)
	trying.erase(peer)
	Net.share("looks", looks.duplicate(true))


func _on_left(peer: int) -> void:
	if is_inside_tree() and Net.link_up() and multiplayer.is_server() and looks.has(peer):
		looks.erase(peer)
		_asks.erase(peer)
		paid.erase(peer)
		trying.erase(peer)
		_tries.erase(peer)
		Net.share("looks", looks.duplicate(true))


# --- every machine ---

func _process(delta: float) -> void:
	if main == null or not main.in_game:
		return
	var linked: bool = multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED
	if linked and _sent_on != multiplayer.get_unique_id():
		_send()                                  # sent on joining (and on hosting: the host takes its own)
	_try_in -= delta
	if _try_dirty and _try_in <= 0.0 and linked:
		_try_dirty = false
		_try_in = 0.2                            # (five tries a second at most from here)
		if multiplayer.is_server():
			_host_try(1, shop, _draft)
		else:
			try_on.rpc_id(1, shop, _draft)
	if linked and multiplayer.is_server():
		_walked_off()
	if shop != "" and is_instance_valid(_screen_mark) and _screen_mark.has_meta("staffed") and not _screen_mark.get_meta("staffed").call():
		close_screen(false)
	_dress_in -= delta
	if _dress_in <= 0.0:
		_dress_in = 0.25
		_dress()
	_wardrobe_prompt()


## Bodies whose look changed are dressed again (not while dead or lying loose: next time round).
func _dress() -> void:
	if main.players == null:
		return
	for p in main.players.get_children():
		var pid: int = int(p.get("peer_id")) if p.get("peer_id") != null else 0
		if pid == 0 or not p.has_method("_build_body"):
			continue
		var l := look_of(pid)
		if parts_in(l) == 0:
			l = {}                               # (nothing chosen is the default look: no need to dress again)
		if l == _shown.get(pid, {}):
			continue
		if p.get("dead") == true or p.get("limp") == true:
			continue
		_shown[pid] = l
		p._build_body()
		rebuilt += 1


## The prompt inside a home near its wardrobe, and the use key that opens the screen.
func _wardrobe_prompt() -> void:
	if _screen.visible:
		_prompt.hide()
		return
	var me: Node3D = main.local_player()
	var near := false
	_shop_mark = null
	if me != null and me.get("vehicle") == null:
		_shop_mark = shop_mark_near(me.global_position, "", REACH)
	if _shop_mark != null and not Net.ui_open:
		_prompt.text = Controls.say_keys(str(shop_def(_shop_mark.shop).get("prompt", "Press <use> to try things on.")))
		_prompt.show()
		var pressed := InputMap.has_action("use") and Input.is_action_pressed("use")
		if pressed and not _tap:
			open_screen(_shop_mark.shop, _shop_mark)
		_tap = pressed
		return
	if me != null and me.get("vehicle") == null and main.homes != null:
		var pid: String = main.homes.inside_which(me.global_position)
		if pid != "":
			var mark: Node3D = _mark_of(pid)
			near = mark != null and mark.global_position.distance_to(me.global_position) < REACH
	if not near or Net.ui_open:
		_prompt.hide()
		_tap = false
		return
	_prompt.text = Controls.say_keys("The wardrobe. Press <use> to change how you look.")
	_prompt.show()
	var down := InputMap.has_action("use") and Input.is_action_pressed("use")
	if down and not _tap:
		open_screen()
	_tap = down


func _mark_of(pid: String) -> Node3D:
	if not _marks.has(pid):
		_marks[pid] = null
		var p: Dictionary = main.homes.places.get(pid, {})
		if p.has("node") and is_instance_valid(p["node"]):
			for n in (p["node"] as Node).find_children("*", "Node3D", true, false):
				if n.get_script() == WardrobeMark:
					_marks[pid] = n
					break
	var m = _marks[pid]
	return m if is_instance_valid(m) else null


# --- the screen (a first plain one; how it looks is the PC's, P4) ---

func open_screen(at_shop := "", mark: Node3D = null) -> void:
	_screen_mark = mark
	shop = at_shop if not shop_def(at_shop).is_empty() else ""
	_draft = check(mine)                        # (what this game's data allows of what is kept)
	_fill()
	_screen.show()
	_screen.position = (_screen.get_viewport_rect().size - _screen.size) / 2.0
	if main.has_method("_set_ui_open"):
		main._set_ui_open(true)


func close_screen(keep: bool) -> void:
	_screen.hide()
	if shop != "":
		_try_dirty = false
		_ask_host("pay_for" if keep else "put_back", _draft, shop)      # (Pay sends what the screen shows and whose screen it is: a try still waiting, or none sent at all, is not lost, item 792 runs 2 and 3)
		shop = ""
	elif keep:
		choose(_draft)
	if main.has_method("_set_ui_open"):
		main._set_ui_open(false)


func _unhandled_input(event: InputEvent) -> void:
	if _screen != null and _screen.visible and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close_screen(false)


func _fill() -> void:
	for c in _rows.get_children():
		c.queue_free()
	var title := Label.new()
	title.text = "Wardrobe" if shop == "" else str(shop_def(shop).get("name", "Shop"))
	title.add_theme_font_size_override("font_size", 22)
	_rows.add_child(title)
	if shop != "":
		_fill_shop()
		return
	var allowed := choices()
	for part in ["pieces", "colours"]:
		for key in allowed[part]:
			var row := HBoxContainer.new()
			var name_label := Label.new()
			name_label.text = ("%s colour" % key) if part == "colours" else str(key)
			name_label.custom_minimum_size.x = 140
			row.add_child(name_label)
			var back := Button.new()
			back.text = "<"
			back.pressed.connect(_step.bind(part, key, -1))
			row.add_child(back)
			var shown := Label.new()
			shown.custom_minimum_size.x = 120
			shown.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			var v = _draft[part].get(key)
			shown.text = "default" if v == null else ("none" if str(v) == "" else str(v).replace("_", " "))
			row.add_child(shown)
			if part == "colours" and v != null:
				var swatch := ColorRect.new()
				swatch.custom_minimum_size = Vector2(24, 24)
				swatch.color = Color.html(str(v))
				row.add_child(swatch)
			var on := Button.new()
			on.text = ">"
			on.pressed.connect(_step.bind(part, key, 1))
			row.add_child(on)
			_rows.add_child(row)
	var buttons := HBoxContainer.new()
	var keep := Button.new()
	keep.text = "Keep"
	keep.pressed.connect(close_screen.bind(true))
	buttons.add_child(keep)
	var plain := Button.new()
	plain.text = "Default"
	plain.pressed.connect(func():
		_draft = {"pieces": {}, "colours": {}}
		_fill())
	buttons.add_child(plain)
	_rows.add_child(buttons)


## Step one part through its choices: default, then each in turn.
func _step(part: String, key: String, by: int) -> void:
	if shop != "":
		_step_shop(part, key, by)
		return
	var list: Array = choices()[part].get(key, [])
	var at: int = list.find(_draft[part].get(key)) if _draft[part].has(key) else -1
	at += by
	if at < -1:
		at = list.size() - 1
	elif at >= list.size():
		at = -1
	if at == -1:
		_draft[part].erase(key)
	else:
		_draft[part][key] = list[at]
	_fill()


# --- a shop's fitting room or chair (item 792) ---

## A shop's file (mods/<mod>/fittings/<name>.json), {} for none.
static func shop_def(id: String) -> Dictionary:
	if id == "":
		return {}
	var d = Mods.data("fittings").get(id, {})
	return d if d is Dictionary else {}


## The nearest shop marker within `reach` of a place (of `only` that shop, when it is named).
func shop_mark_near(at: Vector3, only: String, reach: float) -> Node3D:
	var best: Node3D = null
	var best_d := reach
	for n in get_tree().get_nodes_in_group("wardrobe_marks"):
		var m := n as Node3D
		if m == null or not m.is_inside_tree() or str(m.get("shop")) == "" or (only != "" and str(m.get("shop")) != only):
			continue
		if m.has_meta("staffed") and not m.get_meta("staffed").call():
			continue
		var d := m.global_position.distance_to(at)
		if d < best_d:
			best_d = d
			best = m
	return best


## What a shop sells: part ("pieces"/"colours") -> key -> [values in its order] (only what the
## wardrobe's own check allows too).
static func shop_list(id: String) -> Dictionary:
	var d := shop_def(id)
	var allowed := choices()
	var out := {"pieces": {}, "colours": {}}
	for part in ["pieces", "colours"]:
		var given = d.get(part, {})
		if not given is Dictionary:
			continue
		for key in given:
			if not given[key] is Dictionary:
				continue
			var list: Array = []
			for v in given[key]:
				var val: String = str(v).to_lower() if part == "colours" else str(v)
				if (allowed[part].get(key, []) as Array).has(val):
					list.append(val)
			if not list.is_empty():
				out[part][str(key)] = list
	return out


## A shop's price for one value of one part (0 when it does not sell it).
static func price_of(id: String, part: String, key: String, val: String) -> int:
	var given = shop_def(id).get(part, {}).get(key, {})
	if not given is Dictionary:
		return 0
	for v in given:
		if (str(v).to_lower() if part == "colours" else str(v)) == val:
			return int(given[v])
	return 0


## What going from the look owned to the look tried on costs at a shop.
static func bill(id: String, owned: Dictionary, tried: Dictionary) -> int:
	var total := 0
	for part in ["pieces", "colours"]:
		var t: Dictionary = tried.get(part, {})
		var o: Dictionary = owned.get(part, {})
		for key in t:
			if t[key] != o.get(key):
				total += price_of(id, part, str(key), str(t[key]))
	return total


## The look a shop lets a player try on: what they own, with only the parts the shop sells changed.
static func tried_on(id: String, owned: Dictionary, look) -> Dictionary:
	var out: Dictionary = owned.duplicate(true)
	for part in ["pieces", "colours"]:
		if not out.has(part):
			out[part] = {}
	var c := check(look)
	var sells := shop_list(id)
	for part in ["pieces", "colours"]:
		for key in sells[part]:
			if c[part].has(key) and (sells[part][key] as Array).has(c[part][key]):
				out[part][key] = c[part][key]
			elif owned.get(part, {}).has(key):
				out[part][key] = owned[part][key]
			else:
				out[part].erase(key)
	return out


func _ask_host(what: String, look: Dictionary = {}, id := "") -> void:
	if multiplayer.multiplayer_peer == null:
		return
	if multiplayer.is_server():
		if what == "pay_for":
			_host_pay(1, id, look)
		else:
			_host_put_back(1, "nothing")
	elif what == "pay_for":
		pay_for.rpc_id(1, id, look)
	else:
		put_back.rpc_id(1)


@rpc("any_peer", "call_remote", "reliable")
func try_on(id: String, look: Dictionary) -> void:
	if multiplayer.is_server():
		_host_try(multiplayer.get_remote_sender_id(), id, look)


@rpc("any_peer", "call_remote", "reliable")
func pay_for(id: String, look: Dictionary) -> void:
	if multiplayer.is_server():
		_host_pay(multiplayer.get_remote_sender_id(), id, look)


@rpc("any_peer", "call_remote", "reliable")
func put_back() -> void:
	if multiplayer.is_server():
		_host_put_back(multiplayer.get_remote_sender_id(), "nothing")


func _body_of(peer: int) -> Node3D:
	return main.players.get_node_or_null(str(peer)) if main.players != null else null


## Host: a try at a shop, only within reach of one of its markers (the body's place, the host's word).
func _host_try(peer: int, id: String, look) -> void:
	if shop_def(id).is_empty() or not paid.has(peer):
		return
	var now := Time.get_ticks_msec()
	var recent: Array = (_tries.get(peer, []) as Array).filter(func(t): return now - int(t) < 1000)
	if recent.size() >= 8:
		_tries[peer] = recent
		return
	recent.append(now)
	_tries[peer] = recent
	var body := _body_of(peer)
	var mark: Node3D = shop_mark_near(body.global_position, id, LEAVE) if body != null else null
	if mark == null:
		return
	trying[peer] = {"shop": id, "at": mark.global_position}
	if mark.has_meta("staffed"):
		trying[peer]["chair"] = mark
	looks[peer] = tried_on(id, paid[peer], look)
	Net.share("looks", looks.duplicate(true))


## Host: pay for the look the buyer's screen shows when they press Pay, at the shop whose screen it is
## (both sent with it: a try still waiting to be sent, or none sent yet, is not lost, item 792 runs 2
## and 3), checked here as a try is: a marker of that shop near the body, all of it or nothing.
func _host_pay(peer: int, id: String, look: Dictionary) -> void:
	if shop_def(id).is_empty() or not paid.has(peer):
		return
	if trying.has(peer) and trying[peer]["shop"] != id:
		_host_put_back(peer, "left")             # (Pay at one shop for what was tried at another: neither)
		return
	var body := _body_of(peer)
	var mark: Node3D = shop_mark_near(body.global_position, id, LEAVE) if body != null else null
	if mark == null or (trying.has(peer) and trying[peer].get("chair", mark) != mark):
		if trying.has(peer):
			_host_put_back(peer, "left")
		else:
			_told(peer, _words(id, "left", 0))   # (nothing was worn here: only the words)
		return
	if not trying.has(peer):
		trying[peer] = {"shop": id, "at": mark.global_position}      # (paid on the first choice: no try came first)
	var now: Dictionary = tried_on(id, paid.get(peer, {}), look)     # (only what the shop sells may differ from what they own)
	if now != looks.get(peer, {}):
		looks[peer] = now.duplicate(true)
		Net.share("looks", looks.duplicate(true))
	var price := bill(id, paid.get(peer, {}), now)
	if price == 0:
		_host_put_back(peer, "nothing")
		return
	var e = main.get("economy")
	if e != null and not e.charge("peer %d" % peer, price, "town", "clothes: " + id):
		_host_put_back(peer, "too_dear", price)
		return
	paid[peer] = now.duplicate(true)
	trying.erase(peer)
	if main.get("purse_loss") != null and main.purse_loss.has_method("_share_purses"):
		main.purse_loss._share_purses()
	var words := _words(id, "paid", price)
	if peer == multiplayer.get_unique_id():
		_bought(now, words)
	else:
		_bought.rpc_id(peer, now, words)


func _words(id: String, why: String, price: int) -> String:
	return str(shop_def(id).get("words", {}).get(why, "")).replace("{price}", _shown_price(price))


## Host: the look they own put back (left the shop, put it back, or short of money).
func _host_put_back(peer: int, why: String, price := 0) -> void:
	if not trying.has(peer):
		return
	var id: String = trying[peer]["shop"]
	trying.erase(peer)
	if not free_break:
		looks[peer] = (paid.get(peer, {}) as Dictionary).duplicate(true)
		Net.share("looks", looks.duplicate(true))
	_told(peer, _words(id, why, price))


func _told(peer: int, words: String) -> void:
	if peer == multiplayer.get_unique_id():
		_put_back_told(words)
	elif multiplayer.get_peers().has(peer):
		_put_back_told.rpc_id(peer, words)


## Host: whoever has walked off from the shop they were trying things on in has it put back.
func _walked_off() -> void:
	for peer in trying.keys():
		var body := _body_of(peer)
		var chair: Variant = trying[peer].get("chair")
		var lost := trying[peer].has("chair") and (not is_instance_valid(chair) or not chair.get_meta("staffed").call())
		if lost or body == null or body.global_position.distance_to(trying[peer]["at"]) > LEAVE:
			_host_put_back(peer, "left")


## On the buyer's machine: paid for; kept here as their own look.
@rpc("authority", "call_remote", "reliable")
func _bought(look: Dictionary, words: String) -> void:
	mine = look.duplicate(true)
	save_look(mine)
	if words != "" and main.has_method("toast"):
		main.toast(words)


## On the buyer's machine: put back; the shop's screen closes if it is still open.
@rpc("authority", "call_remote", "reliable")
func _put_back_told(words: String) -> void:
	if _screen != null and _screen.visible and shop != "":
		_screen.hide()
		shop = ""
		_try_dirty = false
		if main.has_method("_set_ui_open"):
			main._set_ui_open(false)
	if words != "" and main.has_method("toast"):
		main.toast(words)


func _fill_shop() -> void:
	var sells := shop_list(shop)
	for part in ["pieces", "colours"]:
		for key in sells[part]:
			var row := HBoxContainer.new()
			var name_label := Label.new()
			name_label.text = ("%s colour" % key) if part == "colours" else str(key)
			name_label.custom_minimum_size.x = 140
			row.add_child(name_label)
			var back := Button.new()
			back.text = "<"
			back.pressed.connect(_step.bind(part, key, -1))
			row.add_child(back)
			var shown := Label.new()
			shown.custom_minimum_size.x = 160
			shown.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			var v = _draft[part].get(key)
			if v == mine.get(part, {}).get(key):
				shown.text = "your own"
			else:
				var what := "none" if str(v) == "" else ("" if part == "colours" else str(v).replace("_", " "))
				shown.text = "%s  %s" % [what, _shown_price(price_of(shop, part, key, str(v)))]
			row.add_child(shown)
			if part == "colours" and v != null and Color.html_is_valid(str(v)):
				var swatch := ColorRect.new()
				swatch.custom_minimum_size = Vector2(24, 24)
				swatch.color = Color.html(str(v))
				row.add_child(swatch)
			var on := Button.new()
			on.text = ">"
			on.pressed.connect(_step.bind(part, key, 1))
			row.add_child(on)
			_rows.add_child(row)
	var buttons := HBoxContainer.new()
	var pay := Button.new()
	pay.text = "Pay %s" % _shown_price(bill(shop, mine, _draft))
	pay.pressed.connect(close_screen.bind(true))
	buttons.add_child(pay)
	var back_all := Button.new()
	back_all.text = "Put it back"
	back_all.pressed.connect(close_screen.bind(false))
	buttons.add_child(back_all)
	_rows.add_child(buttons)


func _shown_price(n: int) -> String:
	var e = main.get("economy") if main != null else null
	return e.shown(n) if e != null else str(n)


## Step one of a shop's parts: your own, then each it sells in turn; worn at once (sent to the host).
func _step_shop(part: String, key: String, by: int) -> void:
	var list: Array = shop_list(shop)[part].get(key, [])
	var at: int = list.find(_draft[part].get(key)) if _draft[part].has(key) else -1
	at += by
	if at < -1:
		at = list.size() - 1
	elif at >= list.size():
		at = -1
	if at == -1:
		if mine.get(part, {}).has(key):
			_draft[part][key] = mine[part][key]
		else:
			_draft[part].erase(key)
	else:
		_draft[part][key] = list[at]
	_try_dirty = true
	_fill()
