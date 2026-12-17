@tool
extends Node3D
## Banks shaped finer than the map's corners, for one place in a block scene: earth either
## side of a creek, a steep stone face at the water, a level top, falling away to sink under
## the land further out (DEVLOG, Windows 74). The map draws a river from corner heights 100 m
## apart, so where a set needs a 60 m creek with banks at its street (the mill falls), the
## ground alone gives a trough 150 m wide. This draws the banks over it, solid, from the
## numbers below; change them in the inspector and the editor redraws them.
##
## Measured in this node's own frame: x across the creek, z along it (the water flows to +z),
## y up from wherever the node stands. The creek runs between the two toe lines; each side's
## ground is drawn outward from its toe to `reach`.

## The west (-x) bank's toe, as points (z, x), joined in straight lines; held flat past the ends.
@export var toe_west := PackedVector2Array([Vector2(-200, -33), Vector2(200, -33)])
## The east (+x) bank's toe, the same way.
@export var toe_east := PackedVector2Array([Vector2(-200, 44), Vector2(200, 44)])
## How far out from the middle each side's ground is drawn (x of the outer edges).
@export var reach := Vector2(-125, 125)
## Where along the creek the banks stand at full height (z from, z to).
@export var run := Vector2(-125, 45)
## Past the run's ends the banks sink to `deep` over this many metres, so they meet the
## river's wider trough as a point running into the water, not a wall.
@export var taper := 40.0
## The top of the banks, and how deep their foot goes (below the river bed, out of sight).
@export var top := 4.3
@export var deep := -4.5
## The stone face at the water: how far it runs across, from its foot to the top's edge.
@export var face := 3.0
## How far from the toe the top stays level before it falls away to `fall_to` at `reach`.
@export var shoulder := 40.0
@export var fall_to := 1.0
## Embankments: each seven numbers, x0, x1, z0, z1, h0, h1, slope: a rectangle whose top runs
## from h0 at x0 to h1 at x1 (a bridge's approach coming down to the street), its edges
## sloping down to the banks' top over `slope` metres. Inside the rectangle it stands over the
## water's side of the toe too (under an abutment that stands in the water).
@export var rises := PackedFloat32Array()
## Cuts: each five numbers, x0, x1, z0, z1, floor: the ground inside held at or below the
## floor (a wheel pit, a tailrace, a race's channel).
@export var cuts := PackedFloat32Array()
## The grid's spacing in metres.
@export var step := 2.5
@export var grass := Color(0.372549, 0.431373, 0.282353)
@export var stone := Color(0.62, 0.55, 0.43)
@export var mud := Color(0.33, 0.28, 0.21)

const MESH := "BanksMesh"
const BODY := "BanksBody"


func _ready() -> void:
	build()


## The banks' height at (x, z) in this node's frame, before anything else stands on them.
func height_at(x: float, z: float) -> float:
	var west := x < (_toe(toe_west, z) + _toe(toe_east, z)) * 0.5
	var toe := _toe(toe_west if west else toe_east, z)
	var d := (toe - x) if west else (x - toe)
	var h := deep
	if d > 0.0:
		if d < face:
			h = lerpf(deep, top, smoothstep(0.0, 1.0, d / face))
		elif d < shoulder:
			h = top
		else:
			var span := maxf(1.0, (absf(reach.x if west else reach.y) - absf(toe)) - shoulder)
			h = lerpf(top, fall_to, clampf((d - shoulder) / span, 0.0, 1.0))
	# A rise stands over the water's side of the toe too, inside its own rectangle only (its
	# sloped edges stay on the bank): the ground is drawn on a grid, and a grid point left at
	# `deep` just inside the toe draws the land past a bridge's abutment down into the creek
	# (item 595: a slot 1.7 m deep at the mill's covered bridge, where the abutment stands in the pool).
	for i in range(0, rises.size() - 6, 7):
		var xl := minf(rises[i], rises[i + 1])
		var r := Rect2(xl, rises[i + 2], absf(rises[i + 1] - rises[i]), rises[i + 3] - rises[i + 2])
		var off := _outside(r, x, z)
		if off <= (rises[i + 6] if d > 0.0 else 0.0):
			var t := clampf((x - rises[i]) / (rises[i + 1] - rises[i]) if rises[i + 1] != rises[i] else 0.0, 0.0, 1.0)
			h = maxf(h, lerpf(lerpf(rises[i + 4], rises[i + 5], t), top, off / maxf(0.01, rises[i + 6])))
	for i in range(0, cuts.size() - 4, 5):
		if x >= cuts[i] and x <= cuts[i + 1] and z >= cuts[i + 2] and z <= cuts[i + 3]:
			h = minf(h, cuts[i + 4])
	var past := maxf(run.x - z, z - run.y)
	if past > 0.0:
		h = lerpf(h, deep, clampf(past / maxf(0.01, taper), 0.0, 1.0))
	return h


func build() -> void:
	for n in [MESH, BODY]:
		var old := get_node_or_null(n)
		if old != null:
			remove_child(old)
			old.free()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var z0 := run.x - taper
	var z1 := run.y + taper
	var nz := int(ceil((z1 - z0) / step))
	for side in 2:
		# Each side's grid runs from the outer edge to a little past its furthest toe.
		var xa: float
		var xb: float
		if side == 0:
			xa = reach.x
			xb = _toe_max(toe_west) + step
		else:
			xa = _toe_min(toe_east) - step
			xb = reach.y
		var nx := int(ceil((xb - xa) / step))
		var hs := PackedFloat32Array()
		hs.resize((nx + 1) * (nz + 1))
		for j in nz + 1:
			for i in nx + 1:
				hs[j * (nx + 1) + i] = height_at(xa + (xb - xa) * i / nx, z0 + (z1 - z0) * j / nz)
		for j in nz:
			for i in nx:
				var q := [Vector2i(i, j), Vector2i(i + 1, j), Vector2i(i + 1, j + 1), Vector2i(i, j + 1)]
				var lo := INF
				var hi := -INF
				for c in q:
					lo = minf(lo, hs[c.y * (nx + 1) + c.x])
					hi = maxf(hi, hs[c.y * (nx + 1) + c.x])
				if hi <= deep + 0.01:
					continue          # wholly sunk: nothing to draw
				for k in [0, 1, 2, 0, 2, 3]:
					var c: Vector2i = q[k]
					var h := hs[c.y * (nx + 1) + c.x]
					st.set_color(_colour(h, hi - lo))
					st.add_vertex(Vector3(xa + (xb - xa) * c.x / nx, h, z0 + (z1 - z0) * c.y / nz))
	st.generate_normals()
	var mesh := st.commit()
	var mi := MeshInstance3D.new()
	mi.name = MESH
	mi.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true         # the colours are written as the land's are, not linear
	mat.roughness = 0.95
	mi.material_override = mat
	add_child(mi)
	var body := StaticBody3D.new()
	body.name = BODY
	body.add_to_group("ground")     # land over the city's own: a player teleported under it before it was built is stood on it (core/player.gd, _restand_on_ground; item 72)
	var shape := CollisionShape3D.new()
	shape.shape = mesh.create_trimesh_shape()
	body.add_child(shape)
	add_child(body)


func _colour(h: float, rise: float) -> Color:
	if rise > step * 0.9:
		return stone            # steep: the stone face, a cut's side
	if h < top * 0.35:
		return mud              # low by the water
	return grass


func _toe(pts: PackedVector2Array, z: float) -> float:
	if pts.is_empty():
		return 0.0
	if z <= pts[0].x:
		return pts[0].y
	for i in pts.size() - 1:
		if z <= pts[i + 1].x:
			return lerpf(pts[i].y, pts[i + 1].y, (z - pts[i].x) / maxf(0.001, pts[i + 1].x - pts[i].x))
	return pts[pts.size() - 1].y


func _toe_max(pts: PackedVector2Array) -> float:
	var m := -INF
	for p in pts:
		m = maxf(m, p.y)
	return m


func _toe_min(pts: PackedVector2Array) -> float:
	var m := INF
	for p in pts:
		m = minf(m, p.y)
	return m


func _outside(r: Rect2, x: float, z: float) -> float:
	var dx := maxf(maxf(r.position.x - x, x - r.end.x), 0.0)
	var dz := maxf(maxf(r.position.y - z, z - r.end.y), 0.0)
	return sqrt(dx * dx + dz * dz)
