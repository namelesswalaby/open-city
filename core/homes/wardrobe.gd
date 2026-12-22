extends Node3D
## Where a wardrobe is: in a home's scene (`shop` left empty: the home's own, free, inside that home
## only), or in a shop (item 792): `shop` names a file of mods/<mod>/fittings/ ("base:fitting_room",
## "base:hairdresser"), whose list and prices say what may be tried on there, and what it costs.
## core/wardrobe.gd reads it. A map places one as a Node3D with this script in a block's scene.

@export var shop := ""


func _ready() -> void:
	add_to_group("wardrobe_marks")
