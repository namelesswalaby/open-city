extends Node3D
## A05, item 563. Country south-west, west face of the region. The 96 squares
## end at X -10050. Everything farther west is scenery, with no ground or trunk
## colliders. The road opening is reserved whether or not the barricades exist.

const Batch := preload("res://core/batch.gd")
const SITE := Rect2(-10050, -50, 600, 1600)
const TREES := {"models": [
	{"model": "models/tree_oak.glb", "width": 1.12, "leaves": ["#456a38", "#476535", "#375a31", "#5b7539", "#365e3b"]},
	{"model": "models/tree_pine.glb", "width": 1.45, "leaves": ["#254c3b", "#234638", "#214132", "#26503b"]},
	{"model": "models/tree_oak.glb", "width": 1.03, "leaves": ["#446e41", "#315232", "#52723a", "#647f3e"]},
	{"model": "models/tree_poplar.glb", "width": 1.62, "leaves": ["#547434", "#677d3c", "#456e41"]},
]}
var city: Node
var queue: Array[Vector2i] = []
var edges: Array[PackedVector2Array] = []
var rng := RandomNumberGenerator.new()
var planted := 0
var backdrop := 0
var band := 0
var ready_to_view := false
var hill := FastNoiseLite.new()


func begin(region: Node, plan: Dictionary, eye: Vector2) -> void:
	name = "WestForest"
	city = region
	hill.seed = 563
	hill.frequency = 0.0014
	# Retain the actual two cubics of each flyover, sampled once in plan.
	for deck in [plan.lower, plan.upper]:
		var pts := PackedVector2Array()
		for q in deck.path:
			pts.append(Vector2(q[0], q[1]))
		var arc := PackedVector2Array()
		for i in [0, 3]:
			for j in 24:
				arc.append(pts[i].bezier_interpolate(pts[i+1], pts[i+2], pts[i+3], j / 24.0))
		arc.append(pts[6])
		edges.append(arc)
	for z in range(0, 16):
		for x in range(-100, -94):
			queue.append(Vector2i(x, z))
	queue.sort_custom(func(a, b): return eye.distance_squared_to(Vector2(a)*100) > eye.distance_squared_to(Vector2(b)*100))


# Build first at the approaching player. No idle processing once the wood is up.
func _physics_process(_delta: float) -> void:
	var start := Time.get_ticks_usec()
	while not queue.is_empty():
		_grove(queue.pop_back())
		if Time.get_ticks_usec() - start >= 3000:
			return
	if band < 16:
		_scenery(band)
		band += 1
		return
	ready_to_view = true
	set_physics_process(false)


# Match the approved A05 inner contour. Keep the road, both rows, the
# overgrown ends of the old lanes and the foot of the walk free of new trunks.
static func depth(z: float) -> float:
	return 358 + 92*sin(z/189) + 39*sin(z/64) + 22*sin(z/19)


func clear_of_roads(p: Vector2) -> bool:
	if absf(p.x + 9650) < 14 or (p.x > -9665 and minf(p.y + 50, 1550 - p.y) < 14):
		return false
	if absf(p.y - (560 - (p.x + 10000)*0.02)) < 27:
		return false
	if p.y < 310 or p.y > 750:
		return true
	if p.distance_squared_to(edges[0][0]) < 19*19:
		return false
	for arc in edges:
		for i in range(1, arc.size()):
			if absf(p.x - arc[i].x) <= 34 and Geometry2D.get_closest_point_to_segment(p, arc[i-1], arc[i]).distance_squared_to(p) < 16*16:
				return false
	return true


func _grove(k: Vector2i) -> void:
	if not city.is_open_country(k):
		return
	# Each square has its own seed. Loading from the other direction cannot move a trunk.
	rng.seed = 563 + (k.x + 100)*37 + k.y
	var trees := []
	var corner := Vector2(k)*100 - Vector2(50, 50)
	for j in 13:
		for i in 13:
			var p := corner + Vector2(i+rng.randf_range(0.08, 0.92), j+rng.randf_range(0.08, 0.92))*(100.0/13)
			var inward := p.x - SITE.position.x
			var shelter := depth(p.y) - inward + rng.randf_range(-15, 15)
			if shelter < 0 or not clear_of_roads(p):
				continue
			var stand := hill.get_noise_2d(p.x*9, p.y*9)
			var cover := smoothstep(0, 65, shelter)
			if rng.randf() > 0.54 + 0.44*cover + 0.22*stand:
				continue
			var h := (rng.randf_range(11.0, 19.0) + stand*6.0) * lerpf(0.52, 1.0, cover)
			if rng.randf() < 0.09:
				h *= 0.45
			trees.append([Vector3(p.x, city.height(p.x, p.y)-0.12, p.y), h, rng.randf()*TAU])
	if not trees.is_empty():
		var root := Node3D.new()
		root.name = "Grove_%d_%d" % [k.x, k.y]
		add_child(root)
		city._plant_trees(k, root, trees, TREES)
		planted += trees.size()


# Widen outside the playable edge to cover the diagonal view from the stack.
# Each strip has the same number of samples, including its two shared seams.
func _spread(d: float) -> float:
	return 1.0 + d / (355.0 + 0.20 * d)


func _ridge(d: float, z: float) -> float:
	var blend := smoothstep(0, 200, d)
	var h: float = 19.0 if d >= 200 else city.height(SITE.position.x + 0.1, clampf(z, -49.9, 1549.9))
	var rise := blend * 30 + smoothstep(0, 1650, d) * 120
	var slope := lerpf(h, 19.0, blend) + rise * (0.9 + hill.get_noise_2d(d, z) * 1.35)
	# Roll the two distant ends down into the haze.
	var side := absf(z - 750) / (800 * _spread(d)) + hill.get_noise_2d(z, d) * 0.06
	return lerpf(slope, -24, smoothstep(0.58, 0.98, side) * blend)


# Near the deck, individual trees continue over the boundary. Beyond them
# raise a single faceted canopy through the crowns instead of scaling up trunks.
func _scenery(index: int) -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var kinds: Array = city.tree_kinds(Vector2i(-100, index), TREES)
	var batches := [[], [], []]
	var colors := [[], [], []]
	var shade := Color("253e27").srgb_to_linear()
	var sun := Color("4f703d").srgb_to_linear()
	rng.seed = 97000 + index
	var d := 0.0
	var row := PackedVector3Array()
	var tints := PackedColorArray()
	const N := 12
	while d < 2650:
		var step := 8.0 + d * 0.023
		var prev := row
		var prev_tints := tints
		row = PackedVector3Array()
		tints = PackedColorArray()
		var canopy := smoothstep(170, 395, d)
		for j in N + 1:
			var along := (index - 8) * 100.0 + j * 100.0 / N
			var z := 750 + along * _spread(d)
			var leaf := hill.get_noise_2d(d * 40, z * 40)
			var y := _ridge(d, z) - 0.6 + canopy * (14 + leaf * 7)
			row.append(Vector3(SITE.position.x - d, y, z))
			tints.append(shade.lerp(sun, canopy * (0.52 + leaf * 0.4)))
			if j == 0 or prev.is_empty():
				continue
			# Clockwise when seen from above.
			for a in [j - 1, j, -j, -j, j, -j - 1]:
				# Positive indices use the previous row, negative ones the current row.
				s.set_color(prev_tints[a] if a >= 0 else tints[-a - 1])
				s.add_vertex(prev[a] if a >= 0 else row[-a - 1])
			if canopy >= 1.0:
				continue
			var reach := d - step * rng.randf_range(0.05, 0.95)
			var tz := 750 + (along - 100.0 / N * rng.randf()) * _spread(reach)
			var foot := Vector3(SITE.position.x - reach, _ridge(reach, tz) - 1.4, tz)
			var m := rng.randi_range(0, 2)
			var model: ArrayMesh = city.flat_model(kinds[m].path, city.TREE_FLAT)
			if model == null:
				continue
			var height := rng.randf_range(13.0, 23.0) - canopy * 8
			var wide: float = maxf(step * 1.4, height) * kinds[m].width
			var scale_by := Vector3(wide, height, wide) / model.get_aabb().end.y
			batches[m].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(scale_by), foot))
			colors[m].append(city.tree_tint(kinds, m + 4 * rng.randi_range(0, 7)).darkened(0.1))
			backdrop += 1
		d += step
	s.generate_normals()
	var bank := MeshInstance3D.new()
	bank.mesh = s.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 1.0
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	bank.material_override = mat
	bank.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(bank)
	for i in batches.size():
		if batches[i].is_empty():
			continue
		var crowns := Batch.many(city.flat_model(kinds[i].path, city.TREE_FLAT), batches[i], colors[i])
		crowns.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(crowns)
