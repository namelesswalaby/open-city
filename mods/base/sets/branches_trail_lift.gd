@tool
extends "res://mods/base/sets/branches_lift.gd"
## East 1. The four public landings have unequal spacing. Keep calls, late
## joins and the visit panel on the same clock as the other Branches cars.
const STOPS := [0.0, 7.0, 10.5, 23.85]
const LABELS := ["Riverwalk", "P1   Public", "P2   Residents", "East 1   Tower deck"]
var left: Node3D
var right: Node3D


func _ready() -> void:
	await super._ready()
	var shell := car.get_child(0) as Node3D
	shell.rotation.y = -PI/2
	shell.position.y = -.08
	left = shell.get_node("DoorL")
	right = shell.get_node("DoorR")
	for d: Dictionary in doors:
		d.leaf.scale.z = door_width / 1.2
	_sync_leaves()


func landing_label(i: int) -> String:
	return LABELS[i]


func _height(i: int) -> float:
	return STOPS[i]


func cycle() -> float:
	return 2.0 * ((floors-1)*dwell + _height(floors-1)/speed)


func _step(t: float) -> Vector2:
	var p := fposmod(t,cycle())
	for step in 2*(floors-1):
		var span := dwell + absf(_height(_floor_at(step+1))-_height(_floor_at(step)))/speed
		if p < span:
			return Vector2(step,p)
		p -= span
	return Vector2.ZERO


func dispatch(level: int, t: float, old: float) -> Dictionary:
	var plan := super.dispatch(level,t,old)
	plan.shift = level*dwell + _height(level)/speed - plan.arrival
	return plan


func _place(t: float) -> void:
	super._place(t)
	_sync_leaves()


func dock(level: int, opening: float) -> void:
	super.dock(level,opening)
	_sync_leaves()


func _sync_leaves() -> void:
	if left == null:
		return
	var open := 0.0
	for d: Dictionary in doors:
		# A call can change phase before the animatable body's next physics
		# sync. Interlock both sets of leaves with the actual sill position.
		if absf(car.global_position.y-d.body.global_position.y)>.025:
			d.leaf.position.z = 0.0
		var gap: float = d.leaf.position.z/(door_width*1.05)
		d.shape.disabled = gap > .9
		open = maxf(open,gap)
	left.position.x = -.47*(1+open)
	right.position.x = .47*(1+open)
