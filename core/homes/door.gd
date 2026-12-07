extends Node3D
## In a home's scene (mods/<mod>/homes/<name>.tscn): the doorway. Required. A player takes a free
## home by standing within the home file's door "reach" of this node and holding the use key for
## its "hold" seconds (core/home.gd). The doorway is what locks (H4): locked, its box is solid to
## everyone but the owner, and the host puts anybody else found inside out at `out`.

## The doorway's box, width, height and depth, round this node's place.
@export var size := Vector3(1.0, 2.0, 0.4)
## A point outside, in the home scene's own space (not this node's), where a player put out of a
## locked home stands (H4).
@export var out := Vector3(0, 0, 2)
