@tool
extends Node3D
## In a station scene (the metro; DEVLOG, Iteration 228, M1): the box that counts as "under".
## Inside it the game knows the player is meant to be below the land (city.under_at): the lift
## that puts someone buried back on the street leaves them be. Put the node on the hall's floor
## (the rail's floor), in its middle; `size` is width across, clear height and length along, in
## this node's own turn. core/lines.gd reads it.

## Width across, clear height over the floor, length along, metres.
@export var size := Vector3(14.4, 5.0, 80.0)


func marker(at: Transform3D) -> Dictionary:
	return {"kind": "hall", "at": at, "size": size}
