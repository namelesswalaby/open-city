@tool
extends Node3D
## The root of a block scene: one 100 m block of town, made in the editor.
##
## A block is a scene in a mod's blocks/ folder (mods/base/blocks/police_station.tscn).
## The city reads it when the game starts (core/block_scene.gd) and stands it on the land
## wherever the map puts that block. Draw it as if the ground were flat, round the middle
## of the block: +Z is south, +X is east, and the kerb is 43 m from the middle.
##
## What can go in one:
##   - a model dragged in from a mod's models/ folder, or any other node (a mesh, a light,
##     a StaticBody3D): it stands there and never moves. Give it the metadata "pad" = a name
##     to level the ground under it (things sharing a name share one level), "walk_in" =
##     true if people walk into it, "height" for how tall its stand-in is from far away.
##   - a Node3D with the script spawn.gd: a thing of the game's (a car, a desk, a pane of
##     glass) that the host puts there when the block comes to life;
##   - lamp.gd: a lamp post in the lot;  paint.gd: a rectangle of paint on the ground;
##     driveway.gd: a way in for cars, through the pavement and the kerb;
##   - a Path3D named after what walks it ("pavement").
##   - a dry box (item 354, core/dry.gd): a node with the metadata "dry" is a sealed volume, never
##     water even below the sea or a river (a basement, a station's box, a tunnel's bore), and a body
##     in it is not lifted onto the land nor stopped by the seabed. A Node3D: "dry" = a Vector3, the
##     box's size, centred on the node and turned with it; a MeshInstance3D (hide it): its mesh's box.
## A plain Node3D with no script is a folder: use them to keep the list tidy.

@export var title := ""
## The colour of the block's own ground, inside its pavements.
@export var ground_color := Color("4d4d52"):
	set(value):
		ground_color = value
		_show()
@export_group("Street")
## How full the pavement round the block is of street things, 0 to 1.
@export_range(0.0, 1.0) var street_fill := 0.0
## Which street things, and how many shares each: { "base:bin": 1, "base:sign": 3 }.
@export var street_kinds: Dictionary = {}
@export_group("Ground")
## The whole block is one level pad (a quay, a parade ground).
@export var level := false
## Metres of rise and fall the block's own ground has.
@export var rough := 0.0
@export_group("More")
## Any other setting a block's data file can have (see the top of core/city.gd).
@export var more: Dictionary = {}


## The block's settings, as a block data file has them.
func block_data() -> Dictionary:
	var out: Dictionary = more.duplicate(true)
	out["name"] = title if title != "" else str(name)
	out["ground_color"] = "#" + ground_color.to_html(false)
	if not street_kinds.is_empty():
		out["street_mix"] = {"fill": street_fill, "kinds": street_kinds.duplicate()}
	if level:
		out["level"] = true
	if rough > 0.0:
		out["rough"] = rough
	return out


func _ready() -> void:
	_show()


## In the editor only: the block's ground, its pavement and the street round it, so there
## is something to place things on. None of it is saved or used by the game.
func _show() -> void:
	if not Engine.is_editor_hint() or not is_inside_tree():
		return
	for old in get_children(true):
		if old.has_meta("oc_preview"):
			old.free()
	for sheet in [[100.0, Color("2f2f33"), -0.06], [86.0, Color("8d8d88"), -0.04], [78.0, ground_color, -0.02]]:
		var mesh := PlaneMesh.new()
		mesh.size = Vector2(sheet[0], sheet[0])
		var mat := StandardMaterial3D.new()
		mat.albedo_color = sheet[1]
		mesh.material = mat
		var shown := MeshInstance3D.new()
		shown.mesh = mesh
		shown.position.y = sheet[2]
		shown.set_meta("oc_preview", true)
		add_child(shown, false, Node.INTERNAL_MODE_BACK)
