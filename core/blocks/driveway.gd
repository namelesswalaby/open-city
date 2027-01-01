@tool
extends Node3D
## In a block scene: a way in for cars. Put it on the kerb, 43 m from the block's middle, on the side
## the street is: the ground runs the lot's colour out through the pavement there, leaves the kerb
## stone out and opens the corners to the road (core/square.gd, GROUND_SHADER), and no lamp post of the
## pavement's or street thing stands in it. What the block itself places is the block's to keep clear.
## A block can have 8, on any of its sides with a street. A data file's form of it is
## "driveways": [{"pos": [x, 0, z], "width": 8}, ...].

## How wide it is through the pavement, in metres, before its corners open out.
@export var width := 8.0:
	set(value):
		width = value
		_show()


func block_item(at: Transform3D) -> Dictionary:
	return {"list": "driveways", "data": {"pos": [at.origin.x, 0, at.origin.z], "width": width}}


func _ready() -> void:
	_show()


func _show() -> void:
	if not Engine.is_editor_hint() or not is_inside_tree():
		return
	for old in get_children(true):
		if old.has_meta("oc_preview"):
			old.free()
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(4.0, width) if absf(position.x) > absf(position.z) else Vector2(width, 4.0)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("3a3a3d")
	mesh.material = mat
	var shown := MeshInstance3D.new()
	shown.mesh = mesh
	shown.position = Vector3(-2.0 * signf(position.x), 0.01, 0) if absf(position.x) > absf(position.z) else Vector3(0, 0.01, -2.0 * signf(position.z))
	shown.set_meta("oc_preview", true)
	add_child(shown, false, Node.INTERNAL_MODE_BACK)
