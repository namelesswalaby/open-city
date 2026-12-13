extends Node3D
## An outlet set shares the lifetime and origin of one raised water cell.
## Keep the water cutout aligned to the outside of the dry concrete rim.
@export var intake: Vector2
@export var radius: float = 16.0

const SIDES := 40


func _ring(i: int, point: Vector2) -> Vector3:
	var angle := TAU * (i % SIDES) / SIDES - 3.0 * PI / 4.0
	return Vector3(intake.x + cos(angle) * point.x, point.y, intake.y + sin(angle) * point.x)


## Keep the lake's material and winding, including its underside. Each side
## of the square fans inward to one quadrant of the intake mouth.
func sheet(verts: PackedVector3Array, half: float) -> void:
	var corners: Array[Vector3] = [Vector3(-half, 0, -half), Vector3(half, 0, -half), Vector3(half, 0, half), Vector3(-half, 0, half)]
	var lip := Vector2(radius, 0)
	var down := Vector3.DOWN * 0.01
	for i in SIDES:
		var side := floori(i * 4.0 / SIDES)
		var t := i * 4.0 / SIDES - side
		var a := position + corners[side].lerp(corners[(side + 1) % 4], t)
		var b := position + corners[side].lerp(corners[(side + 1) % 4], t + 4.0 / SIDES)
		var c := position + _ring(i + 1, lip)
		var d := position + _ring(i, lip)
		verts.append_array([a,b,c,a,c,d, a+down,c+down,b+down,a+down,d+down,c+down])
