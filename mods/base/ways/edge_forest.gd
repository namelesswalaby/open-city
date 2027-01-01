extends Node3D
## A05. The rest of the belt around base:region. Tile (0,0) starts at the
## north-west ground corner. A tile owns four squares, also at a map corner.
## Near players the trees are solid. Distant tiles have no physics at all.

const West := preload("res://mods/base/ways/west_forest.gd")
const Batch := preload("res://core/batch.gd")
const MAP := Rect2(-10050, -10450, 20000, 20800)
const TILE := 200.0
const CORNERS := [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]
const BAYS := [
	[[-9200, 1350, 975], [-3300, 810, 610], [5500, 1170, 880]],
	[[-5240, 890, 985], [4210, 1090, 955]],
	[[-3400, 1170, 620], [2480, 850, 690], [8040, 980, 1450]],
	[[-2000, 1480, 735], [4940, 1140, 770]],
]
var city: Node
var hill := FastNoiseLite.new()
var profile: Array[PackedFloat32Array] = []
var banks := {}      # square -> centreline segments with a protected width
var street_room := 0.0 if "--streets-break" in OS.get_cmdline_user_args() else 18.0    # (the flag: tools/forest_streets.gd's fault) no trunk nearer a town street's middle line: its half width (7 m) and the 11 m kept from a way's edge
var live := {}       # tile -> node (null for an empty tile)
var detail := {}     # tile -> 0 distant, 1 middle, 2 close
var queue: Array[Vector2i] = []
var wanted := {}
var last: Array[Vector2i] = []
var rng := RandomNumberGenerator.new()
var canopy: Array[Mesh] = []
var kinds: Array
var refresh := 0
var mouths := []
var bark: StandardMaterial3D
var hillside: ShaderMaterial


# Same survey as staging/chatgpt/forest_edge/plan.py, sampled every 25 m.
static func reach(t: float, side: int) -> float:
	var q: float = t + [0, 2701, -2917, 4072][side]
	var d := 585 + 222*sin(q/731) + 128*sin(q/238) + 91*sin(q/97) + 51*sin(q/41) + 30*sin(q/16)
	for bay in BAYS[side]:
		d += bay[1] * pow(maxf(0, 1 - pow((t - bay[0]) / bay[2], 2)), 2)
	var corner := minf(t - MAP.position.y, MAP.end.y - t) if side % 2 == 0 else minf(t - MAP.position.x, MAP.end.x - t)
	d += 1650 * pow(maxf(0, 1 - corner / 2400), 2)
	if side == 0 and t > -750 and t < 2250:
		d = lerpf(d, West.depth(t), minf(1, minf((t + 750)/700, (2250 - t)/700)))
	return maxf(200, d)


func begin(region: Node) -> void:
	city = region
	name = "EdgeForest"
	hill.seed = 563
	hill.frequency = 0.0014
	for side in 4:
		var values := PackedFloat32Array()
		var low := MAP.position.y if side % 2 == 0 else MAP.position.x
		var length := MAP.size.y if side % 2 == 0 else MAP.size.x
		for i in int(length / 25) + 1:
			values.append(reach(low + i * 25, side))
		profile.append(values)
	for river in city.map.get("rivers", []):
		_reserve(river.run, river.width * 0.5 + 9)
		for ends in [[0, 1], [-1, -2]]:
			var a := Vector2(river.run[ends[0]][0], river.run[ends[0]][1])
			var b := Vector2(river.run[ends[1]][0], river.run[ends[1]][1])
			if not MAP.grow(-110).has_point(a):
				mouths.append([a, (a - b).normalized(), river.width * 0.5])
	for line in city.map.get("lines", []):
		_reserve(line.run, 14)
	kinds = city.tree_kinds(Vector2i(-100, 0), West.TREES)
	_prepare_meshes()


func _reserve(run: Array, radius: float) -> void:
	for i in range(1, run.size()):
		var a := Vector2(run[i-1][0], run[i-1][1])
		var b := Vector2(run[i][0], run[i][1])
		var box := Rect2(a, Vector2.ZERO).expand(b).grow(radius + 50)
		if MAP.grow(-3200).encloses(box):
			continue
		for z in range(ceili(box.position.y / 100), floori(box.end.y / 100) + 1):
			for x in range(ceili(box.position.x / 100), floori(box.end.x / 100) + 1):
				var k := Vector2i(x, z)
				if not banks.has(k):
					banks[k] = []
				banks[k].append([a, b, radius * radius])


func _sample(side: int, t: float) -> float:
	var i := mini(floori(t), profile[side].size() - 2)
	return lerpf(profile[side][i], profile[side][i + 1], t - i)


func shelter(p: Vector2) -> float:
	var a := p - MAP.position
	var b := MAP.end - p
	return maxf(maxf(_sample(0, a.y / 25) - a.x, _sample(2, a.y / 25) - b.x),
		maxf(_sample(1, a.x / 25) - a.y, _sample(3, a.x / 25) - b.y))


func centre(tile: Vector2i) -> Vector2:
	return MAP.position + Vector2(tile) * TILE + Vector2(100, 100)


# Keep one union for all players. Moving between viewpoints never changes the
# seed. Reuse a tile until its replacement is ready, including on an LOD change.
func follow(players: Node) -> void:
	refresh -= 1
	if refresh > 0:
		return
	refresh = 12
	var eyes: Array[Vector2i] = []
	for player: Node3D in players.get_children():
		var p := Vector2(player.global_position.x, player.global_position.z)
		if not MAP.grow(-5700).has_point(p):
			eyes.append(Vector2i(p.snapped(Vector2(80, 80))))
	if last == eyes:
		return
	last = eyes
	var distances := {}
	for eye in eyes:
		var p := Vector2(eye)
		var tile := Vector2i(((p - MAP.position) / TILE).floor())
		for z in range(tile.y - 14, tile.y + 15):
			for x in range(tile.x - 14, tile.x + 15):
				var k := Vector2i(x, z)
				var c := centre(k)
				var dist := p.distance_squared_to(c)
				if dist > 2750 * 2750 or MAP.grow(-3200).has_point(c) or not MAP.grow(2800).has_point(c):
					continue
				distances[k] = minf(dist, distances.get(k, INF))
	for k in live.keys():
		if not distances.has(k):
			_drop(k)
	queue.clear()
	wanted.clear()
	for k in distances:
		var old: int = detail.get(k, -1)
		var close := 650 if old == 2 else 520
		var middle := 1300 if old >= 1 else 1150
		var level := 2 if distances[k] < close * close else (1 if distances[k] < middle * middle else 0)
		if not MAP.grow(400).has_point(centre(k)):
			level = 0
		if old != level:
			wanted[k] = level
			queue.append(k)
	queue.sort_custom(func(a, b): return distances[a] > distances[b])
	set_physics_process(not queue.is_empty())


func _drop(k: Vector2i) -> void:
	if is_instance_valid(live.get(k)):
		live[k].queue_free()
	live.erase(k)
	detail.erase(k)


func _physics_process(_delta: float) -> void:
	var start := Time.get_ticks_usec()
	while not queue.is_empty():
		var k: Vector2i = queue.pop_back()
		_drop(k)
		detail[k] = wanted[k]
		live[k] = _tile(k, detail[k])
		if Time.get_ticks_usec() - start > 3000:
			return
	set_physics_process(false)


# No alteration of the ground or the road graph. Keep the authored lots,
# exposed earthworks and laid-out farms. Other open fields meet a ragged
# line of younger trees on the inland side of the forest.
func eligible(k: Vector2i) -> bool:
	if not city.is_open_country(k) or West.SITE.has_point(Vector2(k) * 100):
		return false
	if city.earth != null:
		var pad: Dictionary = city.earth.bare_square(k)
		if not pad.is_empty() and pad.name != "north_arrivals":
			return false
	for entry in city.country.get("scatter", []):
		for area in entry.get("fields_within", []):
			for box in area.squares:
				if k.x >= box[0] and k.y >= box[1] and k.x <= box[2] and k.y <= box[3]:
					return false
	return true


func clear_at(k: Vector2i, p: Vector2) -> bool:
	# North Arrivals. Keep the visitor loop's island wooded.
	if p.y < -10070 and p.x > 731 and p.x < 881:
		var z := p.y + 10450
		if (z > 36 and z < 104) or (z >= 104 and z < 228 and (p.x > 801 or p.x < 763 or z < 114)):
			return false
		if (z >= 228 and z < 270 and p.x < 826) or (z >= 225 and z < 301 and p.x > 855):
			return false
		if (z >= 264 and z < 348 and absf(p.x-806) < 7) or (z >= 299 and z < 342 and p.x > 775):
			return false
	for band in banks.get(k, []):
		if p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, band[0], band[1])) < band[2]:
			return false
	if city.earth != null and city.earth.bare_at(p.x, p.y):
		return false             # rule 6 (core/earthworks.gd): nothing planted inside a bare earthwork's first line (a trunk stood in Oxgate's launch ramp)
	if street_distance(k, p) < street_room:
		return false             # a town's own streets run on the squares' lines and are no ways: trees stood in Oxgate's southernmost street
	var local := p - Vector2(k) * 100
	return city.way_edge_distance(k, local.x, local.y) >= 11


# Metres from p, in square k, to the middle of the nearest street that runs along k's sides or ends or turns
# at its corners. INF with none.
func street_distance(k: Vector2i, p: Vector2) -> float:
	var best := INF
	for corner in CORNERS:
		var j: Vector2i = k + corner
		for n: Vector2i in city.roads.get(j, []):
			if city.is_way(j, n) or absi(n.x - j.x) + absi(n.y - j.y) != 1:
				continue         # (a way's stretch: way_edge_distance has it)
			var a: Vector2 = city.corner_flat(j)
			best = minf(best, p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, city.corner_flat(n))))
	return best


func _tile(k: Vector2i, level: int) -> Node3D:
	var c := centre(k)
	var outside := not MAP.has_point(c)
	if not MAP.grow(400).has_point(c) and not _by_river(c):
		return _distant(k, c)
	var root := Node3D.new()
	add_child(root)
	if outside:
		_floor(root, c)
	var spots := []
	for j in 2:
		for i in 2:
			var cell := k * 2 + Vector2i(i - 100, j - 104)
			if outside or eligible(cell):
				_stand(cell, outside, level, spots)
	if spots.is_empty() and not outside:
		root.queue_free()
		return null
	if level == 2 and not outside:
		city._plant_trees(k * 2 + Vector2i(-100, -104), root, spots, West.TREES)
	else:
		_draw_stand(root, spots, level)
	return root


func _stand(k: Vector2i, outside: bool, level: int, spots: Array) -> void:
	var c := Vector2(k) * 100
	if not outside and shelter(c) < -340:
		return
	rng.seed = 830001 + (k.x + 104) * 239 + k.y
	# Retain alternate trees, then alternate rows too. Draw all random
	# numbers before thinning so every retained stem has the exact same foot.
	const N := 12
	for j in N:
		for i in N:
			var p := c + (Vector2(i, j) + Vector2(rng.randf_range(0.08, 0.92), rng.randf_range(0.08, 0.92))) * (100.0 / N) - Vector2(50, 50)
			var jitter := rng.randf_range(-16, 16)
			var choice := rng.randf()
			var size := rng.randf_range(11, 20)
			var turn := rng.randf() * TAU
			if (level < 2 and (i + j) % 2 != 0) or (level == 0 and j % 2 != 0):
				continue
			var cover := 1.0
			var y: float
			if outside:
				y = _rise(p) - 1.5
				if y < 0.5:
					continue
			else:
				var depth := shelter(p) + jitter
				if depth < 0 or not clear_at(k, p):
					continue
				y = city.height(p.x, p.y) - 0.12
				if y < city.water_of(k) + 0.65:
					continue
				cover = smoothstep(0, 65, depth)
			var stand := hill.get_noise_2d(p.x * 9, p.y * 9)
			if choice > 0.6 + 0.38 * cover + 0.19 * stand:
				continue
			var h := (size + stand * 5) * lerpf(0.55, 1, cover)
			spots.append([Vector3(p.x, y, p.y), h, turn])


# No collision or shadow casters beyond the near playable tiles.
func _draw_stand(root: Node3D, spots: Array, level: int) -> void:
	var batches := [[], [], [], []]
	var colors := [[], [], [], []]
	var width: float = [1.65, 1.23, 1.0][level]
	for i in spots.size():
		var m := i % 4
		var at: Vector3 = spots[i][0]
		var h: float = spots[i][1]
		var mesh: Mesh = city.flat_model(kinds[m].path, city.TREE_FLAT)
		var w: float = h * kinds[m].width * width
		var scale_by := Vector3(w, h, w) / mesh.get_aabb().end.y
		batches[m].append(Transform3D(Basis(Vector3.UP, spots[i][2]).scaled(scale_by), at))
		colors[m].append(city.tree_tint(kinds, i))
	for i in batches.size():
		if batches[i].is_empty():
			continue
		var model: Mesh = city.flat_model(kinds[i].path, city.TREE_FLAT)
		var trees := Batch.many(model, batches[i], colors[i])
		trees.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(trees)


# Extend the individual trees and sampled ground where an open channel
# would otherwise end at the first row of distant canopy meshes.
func _by_river(p: Vector2) -> bool:
	for bar in mouths:
		var offset: Vector2 = p - bar[0]
		var along: float = offset.dot(bar[1])
		if along >= -150 and along < 1150 and absf(offset.cross(bar[1])) < 360:
			return true
	return false


# Follow the last mapped tangent, then let the channel bend away behind
# the hills. This bank and the trees on it are outside the playable land.
func _rise(p: Vector2) -> float:
	var foot := p.clamp(MAP.position + Vector2.ONE, MAP.end - Vector2.ONE)
	var d := p.distance_to(foot)
	var blend := smoothstep(0, 360, d)
	var ground: float = 19 if d >= 360 else city.height(foot.x, foot.y)
	var lift := blend * 32 + smoothstep(0, 1650, d) * 130
	var h := lerpf(ground, 19, blend) + lift * (0.9 + hill.get_noise_2d(p.x, p.y) * 1.18)
	for bar in mouths:
		var along: float = (p - bar[0]).dot(bar[1])
		if along > -110 and along < 1000:
			var bend := smoothstep(0, 340, along) * (85 * sin(along / 155) + 21 * sin(along / 57))
			var dist := absf((p - bar[0]).cross(bar[1]) - bend)
			var width: float = bar[2] * (1 + 0.16 * sin(along / 55))
			var bank := smoothstep(width, width + 110, dist)
			var valley := lerpf(-4, h, maxf(bank, smoothstep(740, 1000, along)))
			h = lerpf(h, valley, smoothstep(0, 78, d))
	return h


func _floor(root: Node3D, c: Vector2) -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var points := PackedVector3Array()
	for j in 11:
		for i in 11:
			var p := c + Vector2(i - 5, j - 5) * 20
			points.append(Vector3(p.x, _rise(p) - 0.6, p.y))
			if i == 0 or j == 0:
				continue
			for a in [-13, -2, -12, -12, -2, -1]:
				s.add_vertex(points[a])
	s.generate_normals()
	var base := MeshInstance3D.new()
	base.mesh = s.commit()
	base.material_override = bark
	base.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(base)


# Warp the shared oak/hickory and pine meshes over four shared elevations.
# Calculate UVs after rotation so even a quarter turn joins its neighbours.
func _prepare_meshes() -> void:
	bark = StandardMaterial3D.new()
	bark.albedo_color = Color("293f25")
	bark.cull_mode = BaseMaterial3D.CULL_DISABLED
	for variant in ["a", "b"]:
		canopy.append(city.flat_model("res://mods/base/models/kit_far_forest_%s.glb" % variant))
	hillside = ShaderMaterial.new()
	hillside.shader = Shader.new()
	hillside.shader.code = """
shader_type spatial;
instance uniform vec4 corners;
instance uniform float shade;
void vertex() {
	vec2 uv = (mat3(MODEL_MATRIX) * VERTEX).xz / 200.0 + 0.5;
	VERTEX.y += -4.0 + mix(mix(corners.x, corners.y, uv.x), mix(corners.z, corners.w, uv.x), uv.y);
}
void fragment() { ALBEDO = COLOR.rgb * shade; ROUGHNESS = 1.0; }
"""


func _distant(k: Vector2i, c: Vector2) -> Node3D:
	var node := MeshInstance3D.new()
	var pine := hill.get_noise_2d(c.x, c.y) > 0.12
	node.mesh = canopy[1 if pine else 0]
	node.material_override = hillside
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = Vector3(c.x, 0, c.y)
	node.rotation.y = posmod(k.x * 7 + k.y * 3 + k.x * k.y, 4) * PI * 0.5
	var heights := Vector4(_rise(c + Vector2(-100, -100)), _rise(c + Vector2(100, -100)),
		_rise(c + Vector2(-100, 100)), _rise(c + Vector2(100, 100)))
	node.custom_aabb = AABB(Vector3(-102, -40, -102), Vector3(204, 480, 204))
	add_child(node)
	node.set_instance_shader_parameter("corners", heights)
	# Pine spires have steeper, darker facets than the broad crowns.
	node.set_instance_shader_parameter("shade", 0.60 if pine else 0.37)
	return node
