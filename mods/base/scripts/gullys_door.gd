extends Node
## Elm Street Center only: Gully's front door is solid while nobody is at it (walaby, 2026-12-21: "the front
## door has no collision"). The art draws the leaves shut (art/oxgate_gullys.py, front_door, Windows 513) and
## the finish hides the kit's open ones (gullys_finish.gd), so until now a body walked through drawn glass.
## A door box (core/door_box.gd, as a shut shop's) fills the kit's 1.80 x 2.30 m opening; it opens while any
## player on foot or any person is within REACH of the doorway, both ways, and shuts again when nobody is.
## Every machine runs it from what it sees, as a home's front door does (core/homes/front_door.gd).
## The box hangs under this node, not the block: nothing scripted goes into the square's cache, and a body
## kept there would come back shut with nothing to open it. It is made on each cell_loaded, freed on unload.
const DoorBox := preload("res://core/door_box.gd")
const BLOCK := "base:oxgate_strip_3e"
## In Gully's own metres (art/oxgate_gullys.py, front_door): the opening x -0.90 .. 0.90, the floor at 0.08,
## 2.30 high, the leaves at z 8.86.
const MIDDLE := Vector3(0.0, 1.23, 8.86)
const SIZE := Vector3(1.80, 2.30, 0.10)
const REACH := 1.8          # metres, across the ground, from the doorway's middle
const EVERY := 0.15         # seconds between looks

var door := {}              # DoorBox's record, empty while the square is not shown
var cell := Vector2i(1 << 30, 0)
var _look := 0.0


func _ready() -> void:
	Hooks.on("cell_loaded", _on_loaded)
	Hooks.on("cell_unloaded", _on_unloaded)


func _on_loaded(info: Dictionary) -> void:
	var main := get_tree().current_scene
	if main == null or main.get("city") == null:
		return
	var c: Dictionary = main.city.cells.get(info["cell"], {})
	if c.get("block_id") != BLOCK:
		return
	var block := c.get("root") as Node3D
	var gullys := block.get_node_or_null("OutFastFoodGullys") as Node3D if block != null else null
	if gullys == null:
		return
	_drop()
	cell = info["cell"]
	var holder := Node3D.new()
	holder.name = "GullysDoor"
	add_child(holder)
	holder.global_transform = gullys.global_transform * Transform3D(Basis(), MIDDLE)
	door = DoorBox.make(holder, SIZE, null, "FrontDoor")
	(door["mesh"] as MeshInstance3D).mesh = null      # the art draws the leaves; the box is only felt
	DoorBox.set_shut(door, not _wanted())


func _on_unloaded(info: Dictionary) -> void:
	if info["cell"] == cell:
		_drop()


func _drop() -> void:
	if not door.is_empty() and is_instance_valid(door["body"]):
		(door["body"] as Node).get_parent().queue_free()
	door = {}


## The doorway's middle in the world, and whether anybody on foot is near it.
func _wanted() -> bool:
	var body := door["body"] as Node3D
	var here := body.global_position
	var main := get_tree().current_scene
	var near := func(n: Node) -> bool:
		if not n is Node3D:
			return false
		var d := (n as Node3D).global_position - here
		return absf(d.y) < 2.5 and Vector2(d.x, d.z).length() < REACH
	if main != null and main.get("players") != null:
		for p in main.players.get_children():
			if p.get("vehicle") == null and near.call(p):
				return true
	for n in get_tree().get_nodes_in_group("npcs"):
		if near.call(n):
			return true
	return false


func _physics_process(delta: float) -> void:
	if door.is_empty():
		return
	if not is_instance_valid(door["body"]):
		door = {}
		return
	_look -= delta
	if _look > 0.0:
		return
	_look = EVERY
	DoorBox.set_shut(door, not _wanted())
