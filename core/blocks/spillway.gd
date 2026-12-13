extends Node3D
## An outlet set shares the lifetime and origin of one raised water cell.
## Each intake profile point is (radius, height above lake). Chute stations
## give the centre of the surface and its half-width along X.

@export var intake: Vector2
@export var profile: PackedVector2Array
@export var chute: Array[Vector4]
@export var flow: Material

const SIDES := 40


func _ring(i: int, point: Vector2) -> Vector3:
	var angle := TAU * (i % SIDES) / SIDES - 3.0 * PI / 4.0
	return Vector3(intake.x + cos(angle) * point.x, point.y, intake.y + sin(angle) * point.x)


## Keep the lake's material and winding, including its underside. Each side
## of the square fans inward to one quadrant of the intake mouth.
func sheet(verts: PackedVector3Array, half: float) -> void:
	var corners: Array[Vector3] = [Vector3(-half, 0, -half), Vector3(half, 0, -half), Vector3(half, 0, half), Vector3(-half, 0, half)]
	var lip := Vector2(profile[0].x, 0)
	var down := Vector3.DOWN * 0.01
	for i in SIDES:
		var side := floori(i * 4.0 / SIDES)
		var t := i * 4.0 / SIDES - side
		var a := position + corners[side].lerp(corners[(side + 1) % 4], t)
		var b := position + corners[side].lerp(corners[(side + 1) % 4], t + 4.0 / SIDES)
		var c := position + _ring(i + 1, lip)
		var d := position + _ring(i, lip)
		verts.append_array([a,b,c,a,c,d, a+down,c+down,b+down,a+down,d+down,c+down])


func _strip(mesh: ImmediateMesh, a: Vector3, b: Vector3, c: Vector3, d: Vector3, uv: Rect2) -> void:
	var start := uv.position
	var end := uv.end
	for pair: Array in [[a,start], [b,Vector2(end.x,start.y)], [c,end], [a,start], [c,end], [d,Vector2(start.x,end.y)]]:
		mesh.surface_set_uv(pair[1])
		mesh.surface_add_vertex(pair[0])


func _ready() -> void:
	var mesh := ImmediateMesh.new()
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES, flow)
	for j in range(1, profile.size()):
		var p := profile[j - 1]
		var q := profile[j]
		for i in SIDES:
			_strip(mesh, _ring(i,p), _ring(i+1,p), _ring(i+1,q), _ring(i,q),
				Rect2(float(i)/SIDES, float(j-1)/(profile.size()-1), 1.0/SIDES, 1.0/(profile.size()-1)))
	for j in range(1, chute.size()):
		var a := chute[j - 1]
		var b := chute[j]
		_strip(mesh, Vector3(a.x-a.w,a.y,a.z), Vector3(a.x+a.w,a.y,a.z),
			Vector3(b.x+b.w,b.y,b.z), Vector3(b.x-b.w,b.y,b.z),
			Rect2(0, float(j-1)/(chute.size()-1), 1, 1.0/(chute.size()-1)))
	mesh.surface_end()
	var water := MeshInstance3D.new()
	water.name = "Flow"
	water.mesh = mesh
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)
