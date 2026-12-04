extends RefCounted
## The far view: a rough model of the whole map, seen through the haze.
##
## Real blocks are only built near a player. Beyond them, this stands in: for every cell,
## the land as a coarse sheet, each building as a plain box in its own colour, and each
## scattered tree as one box of leaves (in the tree's own colour, and as slim as its kind). The city hides a cell's stand-in the moment the
## real block is built and shows it again when the block is taken down, so hills and the
## skyline are always there and nothing appears out of thin air.
##
## Far-off cells are drawn in groups (GROUP cells a side): one sheet of land and one batch
## of boxes for the whole group, two draws however many cells. Only a group with a real
## block built somewhere in it is drawn cell by cell (two draws a cell), so that the built
## cells can be left out. On a map of a thousand cells that is a few hundred draws, not
## two thousand. Nothing here is ever lit by lamps or given shadows.

const BuildingDetail := preload("res://core/building_detail.gd")

const SQUARE := 20.0             # size of one square of the coarse land
const SMALLEST := 2.5            # a building lower than this is not worth a box
const GROUP := 4                 # a far-off group is this many cells a side
const FAR_PAINT := 8.0           # a block with "far_paint" shows its slabs of paint at least this wide

const SHADER := """
shader_type spatial;
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 1.0;
}
"""


## Which group a cell is in.
static func group_of(k: Vector2i) -> Vector2i:
	return Vector2i(floori(k.x / float(GROUP)), floori(k.y / float(GROUP)))


## Builds the stand-in for every cell. Returns Vector2i -> Node3D (the cell's own stand-in),
## and fills `groups` with group -> [the node holding its cells' own stand-ins, the node
## holding the whole group as two draws, the cells in it]. To begin with every group is
## shown whole; the city switches a group to cell by cell when a block in it is built.
static func build(city: Node3D, parent: Node3D, groups: Dictionary = {}) -> Dictionary:
	var shader := Shader.new()
	shader.code = SHADER
	var mat := ShaderMaterial.new()
	mat.shader = shader
	var box := BoxMesh.new()
	var out: Dictionary = {}
	var gathered: Dictionary = {}        # group -> [land arrays, the list of boxes]
	for k: Vector2i in city.cells:
		var g := group_of(k)
		if not groups.has(g):
			var holder := Node3D.new()
			holder.name = "Group_%d_%d" % [g.x, g.y]
			parent.add_child(holder)
			var by_cell := Node3D.new()
			by_cell.name = "Cells"
			by_cell.visible = false
			holder.add_child(by_cell)
			var whole := Node3D.new()
			whole.name = "Whole"
			holder.add_child(whole)
			groups[g] = [by_cell, whole, []]
			gathered[g] = [[PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedInt32Array()], []]
		var node := Node3D.new()
		node.name = "Far_%d_%d" % [k.x, k.y]
		groups[g][0].add_child(node)
		groups[g][2].append(k)
		var land := _land_arrays(city, k)
		node.add_child(_land_mesh(land, mat))
		var into: Array = gathered[g][0]
		var first: int = into[0].size()
		into[0].append_array(land[0])
		into[1].append_array(land[1])
		into[2].append_array(land[2])
		for i: int in land[3]:
			into[3].append(first + i)
		var list := _box_list(city, k)
		if not list.is_empty():
			node.add_child(_box_batch(list, box, mat))
			gathered[g][1].append_array(list)
		out[k] = node
	for g: Vector2i in gathered:
		groups[g][1].add_child(_land_mesh(gathered[g][0], mat))
		if not gathered[g][1].is_empty():
			groups[g][1].add_child(_box_batch(gathered[g][1], box, mat))
	return out


## One cell's coarse land: [points, normals, colours, the triangles' corners].
static func _land_arrays(city: Node3D, k: Vector2i) -> Array:
	var cell: Dictionary = city.cells[k]
	var block: Dictionary = cell["block"]
	var map: Dictionary = city.map
	var size: float = city.cell_size
	var n := int(size / SQUARE) + 1
	var x0 := k.x * size - size * 0.5
	var z0 := k.y * size - size * 0.5
	var lot := Color.from_string(str(block.get("ground_color", map.get("lot_color", "#77736b"))), Color.GRAY)
	var road := Color.from_string(str(map.get("road_color", "#3a3a3d")), Color.DIM_GRAY)
	var sand := Color.from_string(str(map.get("sand_color", "#b9ad86")), Color.KHAKI)
	var streets: Array = []
	for side in 4:
		streets.append(city._side_has_road(k, side))
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	var indices := PackedInt32Array()
	for j in n:
		for i in n:
			var x := x0 + i * SQUARE
			var z := z0 + j * SQUARE
			var y: float = city.height(x, z)
			verts.append(Vector3(x, y, z))
			normals.append(Vector3(city.height(x - 4.0, z) - city.height(x + 4.0, z), 8.0, city.height(x, z - 4.0) - city.height(x, z + 4.0)).normalized())
			var c := lot
			if (i == 0 and streets[0]) or (i == n - 1 and streets[1]) or (j == 0 and streets[2]) or (j == n - 1 and streets[3]):
				c = road
			var wet: float = city.water_of(k)
			if y < wet + 1.2:
				c = sand.darkened(clampf((wet - y) / 4.0, 0.0, 1.0) * 0.5)
			colours.append(c.srgb_to_linear())      # colours stored in a mesh are read as light, not as paint
	for j in n - 1:
		for i in n - 1:
			var a := j * n + i
			indices.append_array([a, a + 1, a + n + 1, a, a + n + 1, a + n])
	return [verts, normals, colours, indices]


static func _land_mesh(land: Array, mat: Material) -> MeshInstance3D:
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = land[0]
	arrays[Mesh.ARRAY_NORMAL] = land[1]
	arrays[Mesh.ARRAY_COLOR] = land[2]
	arrays[Mesh.ARRAY_INDEX] = land[3]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mi := MeshInstance3D.new()
	mi.name = "Land"
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## One cell's buildings and trees as boxes: [[Transform3D, Color], ...].
static func _box_list(city: Node3D, k: Vector2i) -> Array:
	var o: Vector3 = city.origin(k)
	var list: Array = []                 # [Transform3D, Color]
	for b in city._on_land(k).get("buildings", []):
		var size: Array = b.get("size", [10, 4, 10])
		if float(size[1]) < SMALLEST or maxf(size[0], size[2]) < 3.0:
			continue
		var pos: Array = b.get("pos", [0, 0, 0])
		# A little taller than the walls, to stand for the roof the real building will have.
		var tall: float = float(size[1]) + BuildingDetail.roof_height(b, Vector3(size[0], size[1], size[2])) * 0.6
		var at := o + Vector3(pos[0], float(pos[1]) + tall * 0.5, pos[2])
		list.append([Transform3D(Basis().scaled(Vector3(size[0], tall, size[2])), at), Color.from_string(str(b.get("color", "#9a8f7d")), Color.GRAY).srgb_to_linear()])
	# "far_paint": true in a block file: its big slabs of paint are seen from far off too (a
	# runway, an apron), as thin sheets just above the land, later slabs above earlier ones.
	if city.cells[k]["block"].get("far_paint", false):
		var lift := 0.1
		for slab in city.cells[k]["block"].get("paint", []):
			var size: Array = slab.get("size", [1, 0, 1])
			if minf(float(size[0]), float(size[2])) < FAR_PAINT:
				continue
			var p: Array = slab.get("pos", [0, 0, 0])
			var at := o + Vector3(p[0], 0.0, p[2])
			at.y = city.height(at.x, at.z) + lift
			lift += 0.04
			list.append([Transform3D(Basis().scaled(Vector3(size[0], 0.04, size[2])), at), Color.from_string(str(slab.get("color", "#8d8d88")), Color.GRAY).srgb_to_linear()])
	for s in city.cells[k]["block"].get("scatter", []):
		var kinds: Array = city.tree_kinds(k, s)
		var slim: Array = []              # per kind: how wide its box is, as a share of the tree's height
		for kind in kinds:
			var mesh: ArrayMesh = city.flat_model(kind["path"], city.TREE_FLAT)
			slim.append(0.46 if mesh == null else mesh.get_aabb().size.x / mesh.get_aabb().end.y * 0.66 * kind["width"])
		var spots: Array = city.scatter_spots(k, s)
		for n in spots.size():
			var h: float = spots[n][1]
			var w: float = h * slim[n % kinds.size()]
			var at: Vector3 = o + spots[n][0] + Vector3.UP * h * 0.66
			list.append([Transform3D(Basis(Vector3.UP, spots[n][2]).scaled(Vector3(w, h * 0.64, w)), at), city.tree_tint(kinds, n).srgb_to_linear()])
	return list


static func _box_batch(list: Array, box: Mesh, mat: Material) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = box
	mm.instance_count = list.size()
	for i in list.size():
		mm.set_instance_transform(i, list[i][0])
		mm.set_instance_color(i, list[i][1])
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "Boxes"
	mmi.multimesh = mm
	mmi.material_override = mat
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mmi
