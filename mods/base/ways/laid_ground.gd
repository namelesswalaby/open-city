extends Node3D
## In a block scene: flat ground of any shape laid on the land. Walks that bend, a yard's gravel, a worn short cut, a
## parking bay's line: what a block's "paint" cannot do, since paint is forty rectangles square to the block.
##
## One mesh a square, one draw, no solid of its own: people and cars stand on the land under it, so it can never be a step
## or a gap. The shapes are triangles seen from above, written by the block's generator (tools/make_oxgate_college.py);
## this only gives each corner its height, read from the square's own ground (the 2 m grid it is drawn and walked on).

## Each { "color": "#rrggbb", "lift": metres over the land, "at": PackedVector2Array (x, z from the block's middle, three a
## triangle) }. A later one is laid over an earlier one by its lift.
@export var laid: Array = []

const STEP := 2.0           # the ground's grid (core/square.gd, STEP)
const EDGE := 3             # ...and how many of its steps are kept past the square's side


func _ready() -> void:
	var root := get_parent() as Node3D
	var main: Node = root
	while main != null and not main.get("city") is Node:       # (the squares stand under the game's "world")
		main = main.get_parent()
	if main == null:
		return                       # (in the editor: there is no land to lie on)
	var city: Node = main.get("city")
	var size: float = city.cell_size
	var k := Vector2i(roundi(root.position.x / size), roundi(root.position.z / size))
	var cell = city.cell_at(k)
	if cell == null:
		return
	if not cell.has("heights"):
		city._height_grid(k, EDGE)
	var heights: PackedFloat32Array = cell["heights"]
	var wide := int(size / STEP) + 1 + EDGE * 2
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	for layer: Dictionary in laid:
		var colour := Color.from_string(str(layer["color"]), Color.GRAY)
		var lift := float(layer["lift"]) - position.y
		for p: Vector2 in layer["at"]:
			verts.append(Vector3(p.x - position.x, _ground(heights, wide, (p.x + size * 0.5) / STEP + EDGE, (p.y + size * 0.5) / STEP + EDGE) + lift, p.y - position.z))
			colours.append(colour)
			normals.append(Vector3.UP)
	if verts.is_empty():
		return
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colours
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var shown := MeshInstance3D.new()
	shown.name = "Laid"
	shown.mesh = mesh
	shown.material_override = city.ways.way_material()       # the roads' own: colour at each corner
	shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shown)


## The land at a place on the grid, on the same two triangles a square of it is drawn as.
static func _ground(h: PackedFloat32Array, wide: int, u: float, v: float) -> float:
	var i := clampi(int(u), 0, wide - 2)
	var j := clampi(int(v), 0, wide - 2)
	var s := u - i
	var t := v - j
	var a := h[j * wide + i]
	var c := h[(j + 1) * wide + i + 1]
	if s >= t:
		var b := h[j * wide + i + 1]
		return a + (b - a) * s + (c - b) * t
	var d := h[(j + 1) * wide + i]
	return a + (c - d) * s + (d - a) * t
