@tool
extends Node3D
## A place in a block scene where people shelter from the rain (DEVLOG Iteration 287, Part 8
## and Part 9; Windows 100): an awning, a porch, a platform's canopy, a bus shelter, a doorway
## with a hood. Put a Node3D with this script under the cover, its origin on the ground where
## a person would stand, and set `size` to the dry floor under it (metres across x and z).
## It is a piece like any other (core/block_scene.gd copies it out with the block and stands
## it on the land); once in the world it joins the group "cover", so
##     get_tree().get_nodes_in_group("cover")
## is every cover point of every block that is built. What a walker does with one (makes for
## it when the rain passes 0.5, stands, goes on) is the Mac's (core/npc.gd, WS5).
##
## `roof` is what the rain sounds like from under it: "" (the ordinary roof's bed) or "tin"
## (rain_tin.wav, Part 9). A whole building can say the same with the metadata "roof" = "tin"
## on its piece in the block scene; roof_of() reads either, for whatever a ray up has met.

## The dry floor under the cover, metres across (x) and deep (z), round this node's origin.
@export var size := Vector2(3.0, 2.0):
	set(value):
		size = value
		_show()
## What it is, for the reader and for a check: "awning", "porch", "canopy", "shelter", "doorway".
@export var kind := "awning"
## What the rain on it sounds like: "" or "tin".
@export var roof := ""
## How many people stand under it at once.
@export var room := 4


func _ready() -> void:
	if Engine.is_editor_hint():
		_show()
		return
	add_to_group("cover")


## The dry floor as a rectangle on the ground in the world: its middle, its half sizes along
## the node's own x and z, and those two directions.
func floor_in_world() -> Dictionary:
	var b := global_transform.basis
	return {"middle": global_position, "half": size * 0.5, "x": b.x.normalized(), "z": b.z.normalized()}


## Is a place in the world on the dry floor (within `slack` metres of it)?
func covers(at: Vector3, slack: float = 0.0) -> bool:
	var d := at - global_position
	var b := global_transform.basis
	return absf(d.dot(b.x.normalized())) <= size.x * 0.5 + slack and absf(d.dot(b.z.normalized())) <= size.y * 0.5 + slack \
		and d.y > -1.0 and d.y < 4.0


## What a roof met by a ray (a collider, or any node in a piece) says it is: "tin" or "".
## Looks for the metadata "roof" on the node and those it hangs from.
static func roof_of(node: Node) -> String:
	while node != null:
		if node.has_meta("roof"):
			return str(node.get_meta("roof"))
		node = node.get_parent()
	return ""


## In the editor only: the dry floor drawn as a pale blue sheet, so it can be placed by eye.
func _show() -> void:
	if not Engine.is_editor_hint() or not is_inside_tree():
		return
	var sheet := get_node_or_null("_floor") as MeshInstance3D
	if sheet == null:
		sheet = MeshInstance3D.new()
		sheet.name = "_floor"
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.3, 0.6, 1.0, 0.35)
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var p := PlaneMesh.new()
		p.material = m
		sheet.mesh = p
		add_child(sheet)      # (not owned: never saved into the scene)
	(sheet.mesh as PlaneMesh).size = size
	sheet.position = Vector3(0, 0.03, 0)
