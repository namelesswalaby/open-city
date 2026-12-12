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

const Controls := preload("res://core/controls.gd")
const WardrobeMark := preload("res://core/homes/wardrobe.gd")
const PLAYER_CFG := "user://player.cfg"
const TEST_DIR := "user://looks_test/"
const ASKS_A_SECOND := 2
const REACH := 2.0                         # metres from the wardrobe marker the screen can be opened
const LONGEST := 32                        # characters in a piece's name or a colour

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


func setup(m: Node) -> void:
	main = m
	cfg_path = _cfg_path()
	mine = load_look()
	unchecked = OS.get_cmdline_user_args().has("--wardrobe-break=unchecked")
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
	Net.share("looks", looks.duplicate(true))


func _on_left(peer: int) -> void:
	if is_inside_tree() and Net.link_up() and multiplayer.is_server() and looks.has(peer):
		looks.erase(peer)
		_asks.erase(peer)
		Net.share("looks", looks.duplicate(true))


# --- every machine ---

func _process(delta: float) -> void:
	if main == null or not main.in_game:
		return
	var linked: bool = multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED
	if linked and _sent_on != multiplayer.get_unique_id():
		_send()                                  # sent on joining (and on hosting: the host takes its own)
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

func open_screen() -> void:
	_draft = check(mine)                        # (what this game's data allows of what is kept)
	_fill()
	_screen.show()
	_screen.position = (_screen.get_viewport_rect().size - _screen.size) / 2.0
	if main.has_method("_set_ui_open"):
		main._set_ui_open(true)


func close_screen(keep: bool) -> void:
	_screen.hide()
	if keep:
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
	title.text = "Wardrobe"
	title.add_theme_font_size_override("font_size", 22)
	_rows.add_child(title)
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
