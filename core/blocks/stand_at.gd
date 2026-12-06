extends Node3D
## Something in a block scene that stands at a height of its own, not on the land: a dam
## and its falls must meet the river's water wherever the river bed happens to lie
## (mods/base/blocks/mill_falls.tscn). Put what it holds under a Node3D with this script;
## the city stands the node where the block puts it, as it does any piece, and the node
## then lifts or lowers itself to `height` metres above the sea. Its place across the
## ground and how it is turned stay as the block and the map give them.

## Metres above the sea (the map's "water_level" is 0 in every installed map).
@export var height := 0.0


func _ready() -> void:
	global_position.y = height
