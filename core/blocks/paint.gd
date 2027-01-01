@tool
extends Node3D
## In a block scene: a rectangle of paint on the ground (a parking bay's line, a forecourt,
## a path). The ground itself draws it, so it follows the land. It lies square to the
## block: turn it a quarter turn and its two sides change places; other turns are ignored.
## A block can have 40.

## How far it reaches along x and along z, in metres.
@export var size := Vector2(4.0, 0.2):
	set(value):
		size = value
		_show()
@export var color := Color("d8d8d0"):
	set(value):
		color = value
		_show()
## Stripes instead of a solid rectangle: a line of the colour every this many metres, across the
## rectangle's longer side, the first on its first edge (a row of parking bays: 2.7). 0 is solid.
## Between the lines, what is under the rectangle shows.
@export var stripes := 0.0
## How wide each stripe's line is, in metres.
@export var stripe_width := 0.12
## Width in meters of the worn edge of a dirt or gravel lot. Zero keeps a sharp edge.
@export var feather := 0.0


func block_item(at: Transform3D) -> Dictionary:
	var quarter := absf(at.basis.x.z) > 0.7
	var data := {"pos": [at.origin.x, 0, at.origin.z], "size": [size.y if quarter else size.x, 0, size.x if quarter else size.y], "color": "#" + color.to_html(false)}
	if feather > 0.0:
		data["feather"] = feather
	if stripes > 0.0:
		data["stripes"] = [stripes, stripe_width]
	return {"list": "paint", "data": data}


func _ready() -> void:
	_show()


func _show() -> void:
	if not Engine.is_editor_hint() or not is_inside_tree():
		return
	for old in get_children(true):
		if old.has_meta("oc_preview"):
			old.free()
	var mesh := PlaneMesh.new()
	mesh.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mesh.material = mat
	var shown := MeshInstance3D.new()
	shown.mesh = mesh
	shown.position.y = 0.01
	shown.set_meta("oc_preview", true)
	add_child(shown, false, Node.INTERNAL_MODE_BACK)
