extends Node
## Example script mod: reacts to things happening in the game.
## Drop any .gd file like this into a mod's scripts/ folder and it runs.

var breaks := 0


func _ready() -> void:
	Hooks.on("player_joined", func(info): print("[example] player %d joined" % info.id))
	Hooks.on("prop_broken", _on_broken)


func _on_broken(info: Dictionary) -> void:
	breaks += 1
	print("[example] something broke: %s (total %d)" % [info.entity.name, breaks])
