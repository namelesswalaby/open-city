extends Node3D
## Something in a block scene that turns for ever at a steady speed: a mill's water wheel,
## its runner stone (mods/base/blocks/mill.tscn). Put the model under a Node3D with this
## script, the model's own zero on the axle; the node turns what it holds about `axis`, an
## axis of its own. Set the node's place and how it is turned in the editor; leave the model
## under it unturned.
##
## The angle is read from the clock, not added up frame by frame, so every copy of the
## game shows the wheel at the same angle without being told it: nothing goes over the
## network. A block scene keeps the node as one of its pieces (core/block_scene.gd), so it
## turns wherever the city stands the block.
##
## Given the metadata "sluice" = a sluice's id (item 107: the mill's wheel and runner stone), it
## follows that sluice instead (core/sluice.gd sets `run`, 0 stopped to 1 at speed): the angle is
## then added up frame by frame from where the clock had it, so copies agree only to within how
## long each took to hear the lever. Nothing else goes over the network for it.

## The axis it turns about, in its own space: (1, 0, 0) for a wheel on an axle along x.
@export var axis := Vector3.RIGHT
## Turns a minute. A breast wheel turns about 6; a runner stone about 120.
@export var rpm := 6.0

## 0 to 1: how much of its speed it turns at, for a node that follows a sluice (core/sluice.gd).
var run := 1.0
var _phase := -1.0


## The angle now, in radians.
func angle() -> float:
	if _phase >= 0.0:
		return _phase
	return fposmod(Time.get_ticks_msec() / 1000.0 * rpm / 60.0 * TAU, TAU)


func _process(delta: float) -> void:
	if has_meta("sluice"):
		_phase = fposmod(angle() + run * rpm / 60.0 * TAU * delta, TAU)
	var turned := Basis(axis.normalized(), angle())
	for child in get_children():
		if child is Node3D:
			(child as Node3D).basis = turned
