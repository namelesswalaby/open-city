@tool
extends Node3D
## In a station scene (the metro; DEVLOG, Iteration 228, Part 5): the board that counts down to
## the next train. Put the node where the board's face is, its middle, turned so that its -z
## looks out at whoever reads it. `size` is the face's width and height. The trains (step L5)
## write on it; until then it is a dark panel.

## Width and height of the face, metres.
@export var size := Vector2(2.0, 0.6)


func marker(at: Transform3D) -> Dictionary:
	return {"kind": "board", "at": at, "size": size}
