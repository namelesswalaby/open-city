extends StaticBody3D
## A shut shop's shutter as something to break (the people's day T8b; core/hours_keeper.gd stands it
## through core/door_box.gd). A shot, a blow or a blast (core/combat.gd, damage) and a car driven into
## it (core/vehicle.gd, _on_touched calls `rammed`) are handed to the hours' keeper, which keeps the
## lock's harm and decides, on the host, when it breaks: mods/base/hours/shops.json's "lock".

var keeper: Node
var key := ""                 # the door's key in the keeper's doors
var thing_id := ""            # (core/vehicle.gd looks up how much a car slows in street/ by this: none)


## Host: a shot, a blow or a blast.
func hurt(amount: float, by: int, _info: Dictionary) -> void:
	if keeper != null and multiplayer.is_server():
		keeper.lock_hit(key, amount, by)


## Host: a car run into it at `way` (its speed the step before). True if it went through.
func rammed(way: Vector3, by: int) -> bool:
	if keeper == null or not multiplayer.is_server():
		return false
	return keeper.lock_rammed(key, way, by)
