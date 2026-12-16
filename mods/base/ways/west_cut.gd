extends Node3D
## Item 557, A04. The three squares containing just the end of the Cutting keep
## their original terrain, way graph and saved resources. Swap only their road
## dressing while the perimeter is on, including when a kept square comes back.

const U := Vector3.UP
const SEAM := -9750.0
const SQUARES := [Vector2i(-100, 6), Vector2i(-99, 6), Vector2i(-98, 6)]
var city: Node
var origin: Vector3
var east: Vector3
var north: Vector3
var bar: float
var gap: Vector2
var roots := {}
var rng := RandomNumberGenerator.new()
var surface := SurfaceTool.new()
var joints: Array = []


# The last westbound exit and the on-ramp beyond it bound a dead end.
# Keep the original driver graph for the sandbox. No ambient car starts in
# the trees, and cars leaving the turnaround can still travel east.
static func detour(ways: Array, plan: Dictionary) -> Dictionary:
	var road: Array = []
	var exit_ramp: Array = []
	var entry: Array = []
	for way in ways:
		if way.name == plan.way:
			road = way["keys"]
		elif way.name == plan.last_exit:
			exit_ramp = way["keys"]
		elif way.name == plan.westbound_entry:
			entry = way["keys"]
	if exit_ramp.is_empty() or road.find(exit_ramp.front()) < 2:
		return {}
	var closed := {}
	for i in range(1, road.find(exit_ramp.front()) + 1):
		_close(closed, road[i], road[i - 1])
	for i in range(1, entry.size()):
		_close(closed, entry[i - 1], entry[i])
	# Only the last two stretches overlap the gap or the torn road.
	_close(closed, road[0], road[1])
	_close(closed, road[1], road[2])
	return closed


static func _close(closed: Dictionary, a: Vector2i, b: Vector2i) -> void:
	closed[Vector4i(a.x, a.y, b.x, b.y)] = true


func build(region: Node, plan: Dictionary, site: Dictionary) -> void:
	name = "WestCut"
	city = region
	origin = Vector3(plan.start[0], 0, plan.start[1])
	east = -site.out
	north = U.cross(east)
	bar = (site.bar_at.x - origin.x) / east.x
	gap = Vector2(plan.gap[0], plan.gap[1])
	rng.seed = 557
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	_deck(plan.lower, plan.deck_width * 0.5, true)
	_deck(plan.upper, plan.deck_width * 0.5, false)
	_finish(self, "Flyovers", true)
	# Expansion joints and rain streaks are paint only, no lips in the walk.
	for joint in joints:
		var side: Vector3 = joint[1]
		var p: Vector3 = joint[0] + U * 0.017
		var along := U.cross(side)
		var half: float = plan.deck_width * 0.5
		_box(p, side, 2 * half - 0.82, 0.008, 0.12, Color("55534b"))
		for s: float in [-1, 1]:
			var edge := p + side * s * (half + 0.02)
			_box(edge + U * 0.26, along, 0.08, 1.5, 0.01, Color("645f53"))
			for j in 4:
				var h := rng.randf_range(0.23, 1.18)
				_box(edge + U * (0.99 - h * 0.5) + along * rng.randf_range(-0.8, 0.8), along,
					rng.randf_range(0.05, 0.18), h, 0.008, Color("938f82"))
	joints.clear()
	_finish(self, "Joints", false)
	_highway()
	_sign(_point(plan.turn_sign, 0), "TURN AROUND", 14.6, 3.0, true)
	_sign(Vector3(plan.warning[0], 0, plan.warning[1]), "FREEWAY ENDS\n1 MILE", 11.0, 5.0, false)


func sync_road() -> void:
	for k: Vector2i in SQUARES:
		var root: Node3D = city.cell_at(k).root
		if root == null or root == roots.get(k):
			continue
		roots[k] = root
		_set_standard_road(root, false)


func _set_standard_road(root: Node3D, show_original: bool) -> void:
	for part in root.get_children():
		if part.name in [&"Ways", &"WayThings", &"WayLamps"] or str(part.name).begins_with("WayRails"):
			part.visible = show_original
			# StaticBody3D's REMOVE mode takes the original shapes out of physics too.
			part.process_mode = Node.PROCESS_MODE_INHERIT if show_original else Node.PROCESS_MODE_DISABLED


func restore_road() -> void:
	for root in roots.values():
		if is_instance_valid(root):
			_set_standard_road(root, true)
	roots.clear()


func _point(d: float, lateral: float) -> Vector3:
	return origin + east * d + north * lateral


func _land(p: Vector3) -> Vector3:
	return Vector3(p.x, city.height(p.x, p.z), p.z)


# Match the normal motorway's draped surface. Wheels stay on the original terrain.
func _road(d: float) -> Vector3:
	var p := _land(_point(d, 0))
	p.y = maxf(p.y, maxf(_land(_point(d, 15.5)).y, _land(_point(d, -15.5)).y)) + 0.08
	return p


func _highway() -> void:
	var seam := (SEAM - origin.x) / east.x
	var d := bar
	var a := _road(d)
	while d < seam:
		var end := minf(floorf(d / 2.0) * 2.0 + 2.0, seam)
		var b := _road(end)
		_strip(a, b, -15.5, 15.5, 0.0, Color("38393b"))
		var open := d >= gap.x and d < gap.y
		var width := 2.6 if open else 2.0
		_strip(a, b, -width, width, 0.01, Color("292a2c" if open else "55574f"))
		for side: float in [-1.0, 1.0]:
			_paint(a, b, 12.2 * side, 0.2)
			if not open:
				_paint(a, b, 2.275 * side, 0.15)
		d = end
		a = b
	for i in range(96, int(seam), 12):
		for lane in [5.5, 9.0, -5.5, -9.0]:
			_paint(_road(i), _road(i + 3), lane, 0.15)
	_break()
	_finish(self, "Paving", false)
	for side: float in [-1.0, 1.0]:
		for i in range(89, int(seam), 4):
			var p := _road(i) + north * (15.9 * side)
			_box(p + U * 0.24, east, 0.16, 0.96, 0.13, Color("808485"))
		_rail(bar, seam, 15.9 * side, false)
	_rail(bar, gap.x, 0, true)
	_rail(gap.y, seam, 0, true)
	_finish(self, "RoadRails", true)


func _rail(start: float, end: float, offset: float, divider: bool) -> void:
	var d := start
	var a := _road(d) + north * offset
	while d < end:
		d = minf(d + 4.0, end)
		var b := _road(d) + north * offset
		if divider:
			_prism(a, b, north, 0.29, 0.10, -0.12, 0.82, Color("b1aea4"))
		else:
			_prism(a, b, north, 0.08, 0.08, 0.37, 0.69, Color("9ea3a6"))
		a = b


func _paint(a: Vector3, b: Vector3, pos: float, width: float) -> void:
	_strip(a, b, pos - width * 0.5, pos + width * 0.5, 0.023, Color("e8e6df"))


func _strip(a: Vector3, b: Vector3, lo: float, hi: float, h: float, color: Color) -> void:
	var l := north * lo + U * h
	var r := north * hi + U * h
	_quad(a + l, b + l, b + r, a + r, color)


# A torn lip, fractured blacktop and two younger swaths on the old travel lanes.
func _break() -> void:
	var end := _road(bar)
	var prev := _land(_point(bar - 5, -15.5))
	for i in 62:
		var x := -15.5 + 0.5 * i
		var next := _land(_point(bar - rng.randf_range(1.0, 7.5), x + 0.5)) + U * rng.randf_range(0.06, 0.32)
		_quad(end + north * x, prev, next, end + north * (x + 0.5), Color("38393b"))
		_quad(prev, prev - U * 0.48, next - U * 0.48, next, Color("564b41"))
		prev = next
	for x in [-12.2, -2.27, 2.27, 12.2]:
		_paint(_road(bar - rng.randf_range(0.5, 3.5)), end, x, 0.19)
	for i in 126:
		var p := _land(_point(bar - rng.randf_range(2, 11), rng.randf_range(-15.8, 15.8)))
		var size := rng.randf_range(0.11, 1.0)
		_box(p, east.rotated(U, rng.randf_range(-1, 1)), size, size * 0.55, size * 0.69,
			Color("534f47").lightened(rng.randf() * 0.25))
	var trees := []
	for i in 225:
		var d := rng.randf_range(-41, bar - 6.5)
		var x := rng.randf_range(-19, 19)
		var young := absf(absf(x) - 7.4) < 5.6
		var h := rng.randf_range(2, 6) if young else rng.randf_range(8, 16)
		if d > bar - 12:
			h *= 0.45
		trees.append([_land(_point(d, x)) - U * 0.15, h, rng.randf() * TAU])
	city._plant_trees(SQUARES[0], self, trees, {})


func barricades(body: StaticBody3D, size: Vector3) -> void:
	var step := size.x / 10.0
	var right := Vector3.RIGHT
	for i in 10:
		var mid := right * ((i - 4.5) * step)
		var along := right * (step * 0.5 - 0.015)
		_prism(mid - along, mid + along, Vector3.BACK, size.z * 0.5, 0.22, -size.y * 0.5 - 0.2, size.y * 0.5,
			Color("9b978e").lightened(rng.randf_range(0, 0.16)))
		var plate := mid + Vector3(0, 0.29, 0.30)
		_box(plate, right, step - 0.15, 0.46, 0.065, Color("f2ede1"))
		for j in 4:
			var p := plate + Vector3((j - 1.5) * 0.7, 0, 0.04)
			var slope := Vector3(0.15 if i < 5 else -0.15, 0.23, 0)
			_quad(p - slope, p - slope + right * 0.31, p + slope + right * 0.31, p + slope, Color("d83519"))
	_finish(body, "Concrete", false)


func _sign(center: Vector3, words: String, width: float, high: float, overhead: bool) -> void:
	var deck := _land(center)
	var post := _land(center + north * 17.4)
	var height := 6.5 if overhead else 2.7
	var mid := deck + U * (height + high * 0.5) + north * (8.5 if overhead else 17.4 + width * 0.5)
	var col := Color("777d7a")
	for shift: float in [0.0, width - 0.4]:
		if overhead and shift > 0:
			break
		var base := post + north * shift
		var h := mid.y - base.y
		_box(base + U * (h * 0.5 - 0.35), east, 0.38, h + 0.7, 0.38, col)
	if overhead:
		_box(deck + north * 9.6 + U * (height + high * 0.5), north, 16.0, 0.63, 0.48, col)
		for i in 4:
			_box(mid + north * ((i - 1.5) * 3.7), north, 0.19, high + 0.3, 0.27, col)
	_box(mid + east * 0.32, north, width, high, 0.14, Color("181e1d"))
	_box(mid + east * 0.404, north, width - 0.22, high - 0.22, 0.04, Color("ffc238"))
	_finish(self, "Warning", true)
	var label := Label3D.new()
	label.name = "TurnAround" if overhead else "OneMile"
	label.text = words
	label.font_size = 128
	label.outline_size = 4
	label.modulate = Color("161912")
	label.outline_modulate = label.modulate
	label.pixel_size = 0.014 if overhead else 0.0105
	label.position = mid + east * 0.45
	label.basis = Basis(north, U, east)
	label.double_sided = false
	add_child(label)


# Sample both cubics by distance. Ease the walking grade into the level span
# before the crossing. No pier in either right of way or on the other deck.
func _deck(spec: Dictionary, half: float, walk: bool) -> void:
	var curve := Curve3D.new()
	curve.bake_interval = 1.0
	var points: Array[Vector3] = []
	for q in spec.path:
		points.append(Vector3(q[0], 0, q[1]))
	curve.add_point(points[0], Vector3.ZERO, points[1] - points[0])
	curve.add_point(points[3], points[2] - points[3], points[4] - points[3])
	var cross_d := curve.get_baked_length()
	curve.add_point(points[6], points[5] - points[6])
	var length := curve.get_baked_length()
	var base := _land(points[0]).y - 0.06
	var top: float = spec.height
	var count := ceili(length / 3.0)
	var prev := Vector3.ZERO
	var last_right := Vector3.ZERO
	var next_bent := cross_d - 40.0 - floorf((cross_d - 40.0) / 34.0) * 34.0
	for i in count + 1:
		var d := length * i / count
		var p := curve.sample_baked(d)
		var forward := (curve.sample_baked(minf(d + 1, length)) - curve.sample_baked(maxf(d - 1, 0))).normalized()
		var right := forward.cross(U)
		p.y = top
		if walk and d < cross_d:
			var remain := cross_d - d
			var grade := (top - base) / (cross_d - 14.0)
			p.y -= grade * (remain - 14.0 if remain > 28.0 else remain * remain / 56.0)
		if i > 0:
			_span(prev, p, last_right, right, half, i == 1, i == count)
		if d >= next_bent:
			next_bent += 34.0
			if next_bent > cross_d - 20 and next_bent < cross_d + 30:
				next_bent = cross_d + 40.0
			if absf(p.x - points[3].x) > 11 and absf((p - origin).dot(north)) > 21 and p.y - _land(p).y > 3.5:
				_bent(p, right, half)
				joints.append([p, right])
		prev = p
		last_right = right


func _span(a: Vector3, b: Vector3, ra: Vector3, rb: Vector3, half: float, first: bool, last: bool) -> void:
	# Closed section, with raised edges and a recessed web below the slab.
	var profile := [Vector2(-half + 0.42, 0), Vector2(half - 0.42, 0), Vector2(half - 0.42, 1.04),
		Vector2(half, 1.04), Vector2(half, -0.48), Vector2(half - 1.45, -0.48),
		Vector2(half - 2.1, -1.54), Vector2(-half + 2.1, -1.54), Vector2(-half + 1.45, -0.48),
		Vector2(-half, -0.48), Vector2(-half, 1.04), Vector2(-half + 0.42, 1.04)]
	var shades := ["88877f","afaba0","d0cabd","a9a698","777266","8c877b","746f66","8c877b","777266","a9a698","d0cabd","afaba0"]
	for i in profile.size():
		var l: Vector2 = profile[i]
		var r: Vector2 = profile[(i + 1) % profile.size()]
		_quad(a + ra * l.x + U * l.y, b + rb * l.x + U * l.y, b + rb * r.x + U * r.y,
			a + ra * r.x + U * r.y, Color(shades[i]))
	if first or last:
		var at := a if first else b
		var side := ra if first else rb
		for s: float in [-1.0, 1.0]:
			_box(at + side * ((half - 0.21) * s) + U * 0.51, side, 0.42, 1.02, 0.05, Color("9b988d"))
		_box(at - U * 0.25, side, half * 2, 0.48, 0.06, Color("9c998c"))
		_box(at - U, side, (half - 2) * 2, 1.07, 0.06, Color("69665c"))
		if at.y > _land(at).y + 2:
			for j in 7:
				_box(at + side * ((j - 3) * 1.05) - U * 0.98, side, 0.48, 0.51, 0.08, Color("363634"))


func _bent(p: Vector3, side: Vector3, half: float) -> void:
	_box(p - U * 2.05, side, (half - 0.6) * 2, 1.08, 2.2, Color("a39f91"))
	_box(p - U * 2.63, side, (half - 1) * 2, 0.16, 1.9, Color("746f66"))
	for s: float in [-1.0, 1.0]:
		var top := p + side * (3.2 * s) - U * 2.6
		var foot := _land(top) - U * 1.3
		_box(top.lerp(foot, 0.5), side, 1.7, top.y - foot.y, 1.65, Color("979385"))
		_box(foot + U * 1.1, side, 2.35, 1.1, 2.45, Color("807d72"))


# Draw each group in one surface. The parapets and beams use that same
# geometry for collision, without a body per segment or seams in the walk.
func _box(p: Vector3, axis: Vector3, length: float, high: float, width: float, color: Color) -> void:
	var half := axis * length * 0.5
	_prism(p - half, p + half, U.cross(axis), width * 0.5, width * 0.5, -high * 0.5, high * 0.5, color)


func _prism(a: Vector3, b: Vector3, side: Vector3, base: float, cap: float, low: float, high: float, color: Color) -> void:
	var profile := [-side * base + U * low, side * base + U * low, side * cap + U * high, -side * cap + U * high]
	for i in 4:
		var l: Vector3 = profile[i]
		var r: Vector3 = profile[(i + 1) % 4]
		_quad(a + l, b + l, b + r, a + r, color)
	for p in [a, b]:
		_quad(p + profile[0], p + profile[1], p + profile[2], p + profile[3], color)


func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, color: Color) -> void:
	surface.set_color(color)
	surface.set_normal((d - a).cross(b - a).normalized())
	for p in [a, b, c, a, c, d]:
		surface.add_vertex(p)


func _finish(parent: Node3D, title: String, solid: bool) -> void:
	var mi := MeshInstance3D.new()
	mi.name = title
	mi.mesh = surface.commit()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = mat
	parent.add_child(mi)
	if solid:
		var body := StaticBody3D.new()
		var collision := CollisionShape3D.new()
		var shape := mi.mesh.create_trimesh_shape()
		shape.backface_collision = true
		collision.shape = shape
		body.add_child(collision)
		mi.add_child(body)
