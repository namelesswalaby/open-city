extends Node3D
## A05, item 563. Country south-west, west face of the region. The 96 squares
## end at X -10050. EdgeForest owns the adjoining stands and all distant scenery.
## The road opening is reserved whether or not the barricades exist.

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
