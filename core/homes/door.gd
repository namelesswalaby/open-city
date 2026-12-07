extends Node3D
## In a home's scene (mods/<mod>/homes/<name>.tscn): the doorway. Required. A player takes a free
## home by standing within the home file's door "reach" of this node and holding the use key for
## its "hold" seconds (core/home.gd). Later (H4) the doorway is what locks.

## The doorway's box, width, height and depth, round this node's place.
@export var size := Vector3(1.0, 2.0, 0.4)
## A point outside, in the scene's own space, where a player put out of a locked home stands (H4).
@export var out := Vector3(0, 0, 2)
