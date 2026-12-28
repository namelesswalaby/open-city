extends Node3D
## Exercise real deferred placement and real signage with a flat height provider.
## The runner must reject SCRIPT ERROR and ERROR lines even on exit 0.
const Directions := preload("res://mods/base/scripts/branches_directions.gd")
var map_id := "base:city"
var world: Node3D
var city: Node
var failed := false


class Probe:
	extends "res://mods/base/scripts/branches_directions.gd"
	var calls: Array

	func _place() -> void:
		calls.append(is_inside_tree())
		super._place()


func height(_x: float, _z: float) -> float:
	return 29.5


func _ready() -> void:
	world = Node3D.new()
	add_child(world)
	city = self
	_run.call_deferred()


func _check(ok: bool, label: String) -> void:
	print("DIRECTIONS ", "ok " if ok else "FAIL ", label)
	failed = failed or not ok


func _run() -> void:
	# Flush the autoload's initial scene_changed and deferred work on a non-region.
	await get_tree().process_frame
	await get_tree().process_frame
	var history := []
	var old := Probe.new()
	old.calls = history
	add_child(old)
	_check(get_tree().scene_changed.is_connected(old._place), "scene callback connected")
	remove_child(old)
	old.queue_free()
	map_id = "base:region"
	# Invoke the same bound callback as scene_changed, without notifying unrelated scripts.
	old._place.call()
	await get_tree().process_frame
	await get_tree().process_frame
	_check(history == [false, false], "both callbacks arrived detached: %s" % str(history))
	_check(not is_instance_valid(old), "old script freed")
	_check(world.get_child_count() == 0, "no stale placement")
	var fresh := Directions.new()
	add_child(fresh)
	await get_tree().process_frame
	await get_tree().process_frame
	var route := world.get_node_or_null("BranchesDirections")
	_check(route != null, "fresh deferred placement")
	if route != null:
		var boards := 0
		var lights := 0
		var mounts := 0
		for child in route.get_children():
			if child is OmniLight3D:
				lights += 1
			elif child is MeshInstance3D:
				mounts += 1
			elif child is Node3D and child.get_child_count() > 0:
				boards += 1
		_check(boards == 13 and lights == 10 and mounts == 30, "panels=%d lights=%d lamp meshes=%d" % [boards, lights, mounts])
		fresh._place()
		_check(world.get_child_count() == 1 and world.get_child(0) == route and route.get_child_count() == 53, "one unchanged route after repeat placement")
	print("DIRECTIONS: ", "FAIL" if failed else "PASS")
	get_tree().quit(2 if failed else 0)
