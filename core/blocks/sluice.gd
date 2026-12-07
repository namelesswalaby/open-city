extends Node3D
## In a block scene: a sluice lever (item 107, "the mill's sluice lever"; the mill's in
## mods/base/blocks/mill.tscn, named "SluiceLever"). A player within `reach` of this node,
## on foot, presses the use key and the host lets the water on to the wheel or shuts it off
## (core/sluice.gd decides and tells every machine).
##
## What follows the lever is marked, not listed: any node in the block scene with the metadata
## "sluice" = this lever's `id` (the mill's wheel and runner stone, their two sounds, the meal at
## the spout). A turning node (core/blocks/turn.gd) slows to a stop and comes up to speed again
## over `ease_seconds`; a sound fades with it and is paused once still; particles stop and start.
##
## The lever itself: a child named "Model" is the PC's to make; without one a stand-in is drawn
## here (a post and a handle), the handle thrown back while the water is on and forward while
## it is shut off.

## The name every machine knows this sluice by. Two levers with one id work one sluice.
@export var id := "mill"
## How near a player must stand (metres, from their feet to this node) to work it.
@export var reach := 2.0
## Seconds the wheel takes to stop, or to come up to speed.
@export var ease_seconds := 2.5
## What this lever says (P55, the quarry's; all empty: the mill's sluice words). `prompt_on` and
## `prompt_off` are shown near it while on and off; `told_on` and `told_off` when it is thrown;
## `told_waiting` is added to `told_on` outside its drive's working hours (core/sluice.gd).
@export var prompt_on := ""
@export var prompt_off := ""
@export var told_on := ""
@export var told_off := ""
@export var told_waiting := ""

var _handle: Node3D
var _tilt := 1.0


func _ready() -> void:
	add_to_group("sluice_levers")
	if get_node_or_null("Model") == null:
		_stand_in()


func _stand_in() -> void:
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.36, 0.27, 0.18)
	wood.roughness = 1.0
	var iron := StandardMaterial3D.new()
	iron.albedo_color = Color(0.2, 0.2, 0.21)
	iron.metallic = 0.6
	iron.roughness = 0.6
	var post := MeshInstance3D.new()
	post.name = "StandInPost"
	var pm := BoxMesh.new()
	pm.size = Vector3(0.2, 0.9, 0.2)
	pm.material = wood
	post.mesh = pm
	post.position.y = 0.45
	add_child(post)
	_handle = Node3D.new()
	_handle.name = "StandInHandle"
	_handle.position.y = 0.85
	add_child(_handle)
	var bar := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.06, 0.8, 0.06)
	bm.material = iron
	bar.mesh = bm
	bar.position.y = 0.4
	_handle.add_child(bar)
	var grip := MeshInstance3D.new()
	var gm := BoxMesh.new()
	gm.size = Vector3(0.22, 0.08, 0.08)
	gm.material = wood
	grip.mesh = gm
	grip.position.y = 0.8
	_handle.add_child(grip)


func _process(delta: float) -> void:
	if _handle == null:
		return
	var main := get_tree().current_scene
	var on := true
	if main != null and main.get("sluice") != null:
		on = main.sluice.running(id)
	_tilt = move_toward(_tilt, 1.0 if on else -1.0, delta * 4.0)
	_handle.rotation.x = -0.6 * _tilt
