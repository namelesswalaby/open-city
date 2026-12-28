extends Node
## Autoload "Modes". Game modes as swappable packages.
##
## A mode is a folder inside a mod:  modes/<name>/mode.json  (+ optional mode.gd)
##     { "name": "Tag", "description": "...", "rules": { "base:player_speed": 1.2 } }
## Its id is "mod:name". "rules" are rule values the mode sets when it starts; they are put back when
## the next mode starts, unless the host changed one by hand meanwhile.
##
## mode.gd extends Node and runs on every player's machine while the mode is on.
## Use multiplayer.is_server() for logic only the host should run. Optional
## functions: _mode_start() and _mode_end().
##
## Helpers for mode scripts (host only):
##   Modes.set_state(key, value)   shared with every player; "hud" is shown on screen
##   Modes.announce(text)          short message on everyone's screen
##   Modes.player_label(peer)      "Player 2": a short number by the order players joined this
##                                 session (any machine; kept by the host, item 620)

signal mode_changed(id: String)
signal state_changed(key: String, value)
signal announced(text: String)

var available: Dictionary = {}     # "mod:name" -> mode.json contents
var current_id := ""
var current: Node
var state: Dictionary = {}
var _numbers: Dictionary = {}      # host: peer -> short number, by join order (item 620; shared as Net "player_numbers")
var _next_number := 1
var _overridden: Dictionary = {}   # host: rule -> [value before the running mode, value the mode set]
static var break_numbers := OS.get_cmdline_user_args().has("--names-break=ids")      # made fault (tools/names_check.gd): labels are peer ids, as before
static var break_rules := OS.get_cmdline_user_args().has("--names-break=speed")      # made fault (tools/names_check.gd): a mode's rules are never put back, as before


func _ready() -> void:
	for mod in Mods.mods:
		var dir: String = str(mod["dir"]).path_join("modes")
		if not DirAccess.dir_exists_absolute(dir):
			continue
		var folders: Array = Array(DirAccess.get_directories_at(dir))
		folders.sort()
		for folder in folders:
			var def: Dictionary = Mods.read_json(dir.path_join(folder).path_join("mode.json"))
			if def.is_empty():
				continue
			def["dir"] = dir.path_join(folder)
			available["%s:%s" % [mod["id"], folder]] = def
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_left, CONNECT_DEFERRED)     # (after the network poll, as main's)
	Hooks.on("player_joined", func(i):
		if multiplayer.has_multiplayer_peer() and multiplayer.is_server():
			_number(int(i.get("id", 0))))


## A player's short number (1, 2, 3 by the order they joined this session; item 620): the host's, shared.
func number_of(peer: int) -> int:
	var n := int(Net.shared.get("player_numbers", {}).get(peer, _numbers.get(peer, 0)))
	if n == 0 and multiplayer.has_multiplayer_peer() and multiplayer.is_server():
		n = _number(peer)
	return n


## "Player 2" for a player's peer id (what modes and scripts show; never the peer id itself).
func player_label(peer: int) -> String:
	if break_numbers:
		return "Player %d" % peer
	var n := number_of(peer)
	return "Player %d" % n if n > 0 else "A player"


func _number(peer: int) -> int:
	if peer == 0:
		return 0
	if not _numbers.has(peer):
		_numbers[peer] = _next_number
		_next_number += 1
		Net.share("player_numbers", _numbers.duplicate())
	return int(_numbers[peer])


## A player has gone: their number is not used again, and not kept under an id nobody has.
func _on_left(peer: int) -> void:
	if Net.link_up() and multiplayer.is_server() and not Net.hole("ids") and _numbers.erase(peer):
		Net.share("player_numbers", _numbers.duplicate())


## Host only. Ends the running mode and starts another for everyone.
func start(id: String) -> bool:
	if not multiplayer.is_server() or not available.has(id):
		return false
	_put_rules_back()
	var overrides: Dictionary = available[id].get("rules", {})
	for rule in overrides:
		var before = Rules.get_value(rule)
		if before == null:
			continue        # (no such rule here: nothing to set or put back)
		Rules.set_value(rule, overrides[rule])
		_overridden[rule] = [before, Rules.get_value(rule)]      # (as stored: set_value holds it in the rule's range)
	_begin.rpc(id, {})
	return true


## The last mode's rules go back to what they were before it, except one the host has since changed by hand.
func _put_rules_back() -> void:
	for rule in _overridden:
		if not break_rules and Rules.get_value(rule) == _overridden[rule][1]:
			Rules.set_value(rule, _overridden[rule][0])
	_overridden = {}


func set_state(key: String, value) -> void:
	if multiplayer.is_server():
		_set_state.rpc(key, value)


func announce(text: String) -> void:
	if multiplayer.is_server():
		_announce.rpc(text)


func display_name(id: String = current_id) -> String:
	return str(available.get(id, {}).get("name", id))


func _on_peer_connected(peer: int) -> void:
	if multiplayer.is_server() and current_id != "":
		_begin.rpc_id(peer, current_id, state)


@rpc("authority", "call_local", "reliable")
func _begin(id: String, initial_state: Dictionary) -> void:
	if current != null:
		if current.has_method("_mode_end"):
			current._mode_end()
		current.queue_free()
		current = null
		Hooks.emit("mode_ended", {"id": current_id})
	current_id = id
	state = initial_state.duplicate()
	var def: Dictionary = available.get(id, {})
	if def.is_empty():
		push_warning("Mode '%s' is not installed on this copy." % id)
	else:
		var path: String = str(def["dir"]).path_join(str(def.get("script", "mode.gd")))
		if FileAccess.file_exists(path):
			var script = load(path)
			if script != null and script.can_instantiate():
				current = script.new()
				current.name = "Mode"
				add_child(current)
				if current.has_method("_mode_start"):
					current._mode_start()
	mode_changed.emit(id)
	Hooks.emit("mode_started", {"id": id})


@rpc("authority", "call_local", "reliable")
func _set_state(key: String, value) -> void:
	state[key] = value
	state_changed.emit(key, value)


@rpc("authority", "call_local", "reliable")
func _announce(text: String) -> void:
	announced.emit(text)


## No mode running (main.leave_to_title). The next game starts its own.
func reset() -> void:
	if current != null:
		if current.has_method("_mode_end"):
			current._mode_end()
		current.queue_free()
		current = null
	current_id = ""
	state = {}
	_numbers = {}
	_next_number = 1
	_overridden = {}        # (main.leave_to_title resets the rules themselves)
