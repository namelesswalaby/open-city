extends Node
## Autoload "Rules". The world's settings, as toys.
##
## A rule is a small data file in a mod's rules/ folder:
##     { "name": "Gravity", "type": "float", "default": 9.8, "min": 0, "max": 30, "step": 0.1 }
## Types: "float", "int", "bool". The rule's id is "mod:filename".
##
## The host changes rules; every player receives the new value at once, and a
## player who joins later receives all of them. Any script can read a rule with
## Rules.get_value("base:gravity") and react to changes with Rules.changed.

signal changed(id: String, value)

var values: Dictionary = {}


func _ready() -> void:
	for id in Mods.rules:
		values[id] = _clean(id, Mods.rules[id].get("default"))
	multiplayer.peer_connected.connect(_on_peer_connected)


func get_value(id: String, fallback = null):
	return values.get(id, fallback)


## Host only. Returns true if the value changed.
func set_value(id: String, value) -> bool:
	if not multiplayer.is_server() or not Mods.rules.has(id):
		return false
	value = _clean(id, value)
	if values.get(id) == value:
		return false
	values[id] = value
	changed.emit(id, value)
	Hooks.emit("rule_changed", {"id": id, "value": value})
	if multiplayer.get_peers().size() > 0:
		_receive.rpc({id: value})
	return true


func _on_peer_connected(peer: int) -> void:
	if multiplayer.is_server():
		_receive.rpc_id(peer, values)


@rpc("authority", "call_remote", "reliable")
func _receive(new_values: Dictionary) -> void:
	for id in new_values:
		if Mods.rules.has(id):
			values[id] = _clean(id, new_values[id])
			changed.emit(id, values[id])


func _clean(id: String, value):
	var def: Dictionary = Mods.rules.get(id, {})
	match str(def.get("type", "float")):
		"bool":
			return bool(value)
		"int":
			return clampi(int(value), int(def.get("min", 0)), int(def.get("max", 1000000)))
		_:
			return clampf(float(value), float(def.get("min", 0.0)), float(def.get("max", 1000000.0)))


## Every rule back to its default (main.leave_to_title).
func reset() -> void:
	for id in Mods.rules:
		values[id] = _clean(id, Mods.rules[id].get("default"))
