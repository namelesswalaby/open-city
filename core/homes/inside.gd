extends Node3D
## In a home's scene: a box that counts as inside the home (more than one may be used). Required.
## core/home.gd asks it whether a place is inside (the checks; later the door and the truce, H4).

## Width, height and depth of the box, round this node's place, in the node's own turn.
@export var size := Vector3(2.0, 2.2, 2.0)


func has_point(world: Vector3) -> bool:
	var p := global_transform.affine_inverse() * world
	return absf(p.x) <= size.x * 0.5 and absf(p.y) <= size.y * 0.5 and absf(p.z) <= size.z * 0.5
