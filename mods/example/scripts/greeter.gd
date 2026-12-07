extends Node
## Example script mod: reacts to things happening in the game.
## Drop any .gd file like this into a mod's scripts/ folder and it runs.
## It reads this mod's own rule, rules/greeting.json, as "example:greeting".

var breaks := 0
var greeted := 0


func _ready() -> void:
	Hooks.on("player_joined", _on_joined)
	Hooks.on("prop_broken", _on_broken)


func _on_joined(info: Dictionary) -> void:
	if Rules.get_value("example:greeting", true):
		greeted += 1
		print("[example] player %d joined" % info.id)


func _on_broken(info: Dictionary) -> void:
	breaks += 1
	print("[example] something broke: %s (total %d)" % [info.entity.name, breaks])
