@tool
extends Node3D
## In a station scene (the metro; DEVLOG, Iteration 228, Part 5): a platform, where a train's
## doors stop. Put the node on the platform's edge (the side the train is on), on its top, in the
## middle of its length, turned so that its +x points away from the track, onto the platform.
## `size` is its length along and its width away from the edge; its top is the node's height over
## the rail's floor (1.0 m: a car's floor, Part 5's P4). core/lines.gd reads it, and the trains
## (step L5) stop with their doors along it.

## Length along the track, width away from the edge, metres.
@export var size := Vector2(72.0, 3.0)


func marker(at: Transform3D) -> Dictionary:
	return {"kind": "platform", "at": at, "size": size}
