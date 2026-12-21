extends Node
## Elm Street Center only: Gully's front door. Two glass leaves (art/oxgate_gullys_doors.py) swing out as a player on
## foot or any person comes within REACH of the doorway, from either side, sooner for one coming fast (LEAD), so they
## are open by the time anybody is in it; and swing shut when nobody is (walaby, 2026-12-21: "the front door has no collision"; Windows 623 made it solid, item 687a's mend made it swing).
## What stops a body is a door box (core/door_box.gd, as a shut shop's) filling the kit's 1.80 x 2.30 m opening. It is
## solid only while the leaves are quite shut: gone as they start to open, back when they have closed. The leaves are
## drawn only, so an open one never pins anybody.
## Every machine runs it from what it sees, as a home's front door does (core/homes/front_door.gd).
## All of it hangs under this node, not the block: nothing scripted goes into the square's cache, and a body
## kept there would come back shut with nothing to open it. It is made on each cell_loaded, freed on unload.
const DoorBox := preload("res://core/door_box.gd")
const Finish := preload("res://mods/base/scripts/gullys_finish.gd")
const LEAVES := preload("res://mods/base/models/oxgate_gullys_doors.glb")
const BLOCK := "base:oxgate_strip_3e"
## In Gully's own metres (art/oxgate_gullys.py, front_door): the opening x -0.90 .. 0.90, the floor at 0.08,
## 2.30 high, the leaves at z 8.86.
const MIDDLE := Vector3(0.0, 1.23, 8.86)
const SIZE := Vector3(1.80, 2.30, 0.10)
const REACH := 1.8          # metres, across the ground, from the doorway's middle
const LEAD := 0.5           # seconds ahead: a body that will be within REACH by then, at the speed it is closing
const EVERY := 0.1          # seconds between looks
const SWING := 90.0         # degrees, out over the path
const OPENS := 0.45         # seconds to swing open
const CLOSES := 1.3         # seconds the closer takes to bring them back

var holder: Node3D          # all of it hangs here
var door := {}              # DoorBox's record, empty while the square is not shown
var leaves: Array[Node3D] = []      # west, east
var open := 0.0             # 0 shut, 1 open (read by the check)
var cell := Vector2i(1 << 30, 0)
var _look := 0.0
var _want := false
var _was := {}              # how far each body near the door was at the last look, by its id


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
	holder = Node3D.new()
	holder.name = "GullysDoor"
	add_child(holder)
	holder.global_transform = gullys.global_transform
	door = DoorBox.make(holder, SIZE, null, "FrontDoor")
	(door["body"] as Node3D).position = MIDDLE
	(door["mesh"] as MeshInstance3D).mesh = null      # the leaves are what is seen; the box is only felt
	var pair := LEAVES.instantiate()
	holder.add_child(pair)
	Finish.finish(pair)
	leaves = [pair.get_node("leaf_w"), pair.get_node("leaf_e")]
	_want = _wanted()
	_swing(1.0 if _want else 0.0)


func _on_unloaded(info: Dictionary) -> void:
	if info["cell"] == cell:
		_drop()


func _drop() -> void:
	if is_instance_valid(holder):
		holder.queue_free()
	holder = null
	door = {}
	leaves = []
	_was = {}


## Whether anybody on foot is near the doorway's middle, or soon will be. Speed is taken from where they were at the
## last look, so it holds for a body moved by another machine as well.
func _wanted() -> bool:
	var here := (door["body"] as Node3D).global_position
	var main := get_tree().current_scene
	var now := {}
	var found := false
	var near := func(n: Node) -> bool:
		if not n is Node3D:
			return false
		var d := (n as Node3D).global_position - here
		var far := Vector2(d.x, d.z).length()
		if absf(d.y) >= 2.5 or far > 12.0:
			return false
		now[n.get_instance_id()] = far
		var closing := maxf(float(_was.get(n.get_instance_id(), far)) - far, 0.0) / EVERY
		return far - minf(closing, 9.0) * LEAD < REACH
	if main != null and main.get("players") != null:
		for p in main.players.get_children():
			if p.get("vehicle") == null and near.call(p):
				found = true
	for n in get_tree().get_nodes_in_group("npcs"):
		if near.call(n):
			found = true
	_was = now
	return found


## Puts the leaves at `t` (0 shut, 1 open), and the box in the doorway only while they are shut.
func _swing(t: float) -> void:
	open = t
	var angle := deg_to_rad(SWING) * smoothstep(0.0, 1.0, t)
	leaves[0].rotation.y = -angle
	leaves[1].rotation.y = angle
	DoorBox.set_shut(door, t <= 0.0)


func _physics_process(delta: float) -> void:
	if door.is_empty():
		return
	if not is_instance_valid(door["body"]):
		_drop()
		return
	_look -= delta
	if _look <= 0.0:
		_look = EVERY
		_want = _wanted()
	var goal := 1.0 if _want else 0.0
	if open != goal:
		_swing(move_toward(open, goal, delta / (OPENS if _want else CLOSES)))
