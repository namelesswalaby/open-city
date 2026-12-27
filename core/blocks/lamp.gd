@tool
extends Node3D
## In a block scene: a lamp post in the lot (the ones along the street stand by themselves).
## The game draws all of a block's posts in one go and lights them at night, which is why
## this is a marker and not the model dragged in. Its turn about the upright is the way
## its arm points.

const MODEL := "res://mods/base/models/lamp_lot.glb"

## Off: no post, only the light, for one a building's own front already carries (a lit sign's
## or canopy's spill on the ground). It hangs at this node's height and is nothing by day.
@export var post := true
## The postless light's energy (a post's is 7).
@export var energy := 3.5


func block_item(at: Transform3D) -> Dictionary:
	var data := [at.origin.x, at.origin.z, rad_to_deg(at.basis.get_euler().y)]
	if not post:
		data += [at.origin.y, energy]
	return {"list": "lamps", "data": data}


func _ready() -> void:
	if post and Engine.is_editor_hint() and ResourceLoader.exists(MODEL):
		var shown := (load(MODEL) as PackedScene).instantiate() as Node3D
		add_child(shown, false, Node.INTERNAL_MODE_BACK)
