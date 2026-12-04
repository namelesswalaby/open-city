@tool
extends Node3D
## In a block scene: a lamp post in the lot (the ones along the street stand by themselves).
## The game draws all of a block's posts in one go and lights them at night, which is why
## this is a marker and not the model dragged in. Its turn about the upright is the way
## its arm points.

const MODEL := "res://mods/base/models/lamp_lot.glb"


func block_item(at: Transform3D) -> Dictionary:
	return {"list": "lamps", "data": [at.origin.x, at.origin.z, rad_to_deg(at.basis.get_euler().y)]}


func _ready() -> void:
	if Engine.is_editor_hint() and ResourceLoader.exists(MODEL):
		var shown := (load(MODEL) as PackedScene).instantiate() as Node3D
		add_child(shown, false, Node.INTERNAL_MODE_BACK)
