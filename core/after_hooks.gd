extends Node
## Runs one thing each physics step, where this node stands in the tree. The traffic's stands last under Hooks
## (mods/base/scripts/ambient.gd, _think_ahead): after every script mod's step, before the city's, the cars' and the people's.

var then := Callable()


func _physics_process(delta: float) -> void:
	if then.is_valid():
		then.call(delta)
