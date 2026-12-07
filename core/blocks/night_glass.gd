extends Node3D
## In a block scene: a model's window glass lit from inside at night, some panes and not
## others, as the frame houses' windows are (core/building_detail.gd). Windows 111 (P37): the
## mill went black at dusk while every house beside it lit up, and the mill is the picture.
## Name the model with `target` (a path from this node) and the glass's role (the material's
## name in the model, art/): each separate pane (a piece of the surface that shares no corner
## with another) is lit or dark by a hash of where it is, so the same panes are lit on every
## machine, and its glow follows the game's night (the global `oc_night`, 0 by day).

## The model whose glass to light.
@export var target: NodePath
## The glass's role: the material's name in the model.
@export var role := "glass"
## Share of the panes lit at night.
@export_range(0.0, 1.0) var share := 0.45
## The pane's own colour by day, and the lamplight behind a lit one.
@export var glass := Color("#262e34")
@export var lamp := Color(1.0, 0.82, 0.52)
## How bright a lit pane is at full night.
@export var power := 1.0
## Which panes are lit is hashed from where each stands in the world, not in the model's own
## frame: for a model used many times (Stanehollow's cottages, P38), so that twelve cottages in
## a row do not light the same windows. Put the node inside the model (target "..").
@export var by_world := false
var _was := {}               # each changed MeshInstance3D -> its mesh as the model had it
var panes := 0               # how many panes were found (the checks read these)
var lit := 0                 # how many of them are lit at night

const SHADER := """
shader_type spatial;
global uniform float oc_night;
uniform vec3 glass : source_color;
uniform vec3 lamp : source_color;
uniform float power;
void fragment() {
	ALBEDO = glass;
	ROUGHNESS = 0.25;
	// COLOR.r: 1 for a lit pane; COLOR.g: how bright, 0 to 1.
	EMISSION = lamp * power * oc_night * COLOR.r * (0.6 + 0.8 * COLOR.g);
}
"""


func _ready() -> void:
	_light.call_deferred()


## Testing only (`--millplace-noglass`, tools/mill_place.gd): the glass back as the model has it.
func undo() -> void:
	for mi in _was:
		if is_instance_valid(mi):
			mi.mesh = _was[mi]
			for i in mi.mesh.get_surface_count():
				if mi.get_surface_override_material(i) is ShaderMaterial:
					mi.set_surface_override_material(i, null)
	_was.clear()


func _light() -> void:
	var model := get_node_or_null(target)
	if model == null:
		push_warning("night_glass: no model at %s" % target)
		return
	var shader := Shader.new()
	shader.code = SHADER
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("glass", glass)
	mat.set_shader_parameter("lamp", lamp)
	mat.set_shader_parameter("power", power)
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if not (mi.mesh is ArrayMesh):
			continue
		var src: ArrayMesh = mi.mesh
		var out := ArrayMesh.new()
		var changed := false
		for i in src.get_surface_count():
			var m: Material = src.surface_get_material(i)
			var arrays := src.surface_get_arrays(i)
			if m != null and str(m.resource_name) == role:
				arrays[Mesh.ARRAY_COLOR] = _pane_colours(arrays, mi)
				changed = true
			out.add_surface_from_arrays(src.surface_get_primitive_type(i), arrays)
			out.surface_set_material(out.get_surface_count() - 1, mat if m != null and str(m.resource_name) == role else m)
		if changed:
			_was[mi] = src
			mi.mesh = out
			# The game's look (core/look.gd) draws a model's surfaces through overrides of its own,
			# which win over the mesh's material: the glass's override is the night glass too.
			for i in out.get_surface_count():
				if out.surface_get_material(i) == mat:
					mi.set_surface_override_material(i, mat)


## Per corner: (1, brightness) on a lit pane's corners, (0, 0) on a dark one's. A pane is a set
## of corners joined by triangles (union-find over the index list); where it stands in the
## model's frame decides whether it is lit.
func _pane_colours(arrays: Array, mi: MeshInstance3D) -> PackedColorArray:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	var n := verts.size()
	var up := PackedInt32Array()
	up.resize(n)
	for v in n:
		up[v] = v
	var find := func(a: int) -> int:
		while up[a] != a:
			up[a] = up[up[a]]
			a = up[a]
		return a
	if index.is_empty():
		for t in range(0, n - 2, 3):
			for k in [1, 2]:
				var a: int = find.call(t)
				var b: int = find.call(t + k)
				up[a] = b
	else:
		for t in range(0, index.size() - 2, 3):
			for k in [1, 2]:
				var a: int = find.call(index[t])
				var b: int = find.call(index[t + k])
				up[a] = b
	# Corners at the same place (a pane's split normals) are one pane too.
	var at_place := {}
	for v in n:
		var key := Vector3i((verts[v] * 1000.0).round())
		if at_place.has(key):
			var a: int = find.call(v)
			var b: int = find.call(at_place[key])
			up[a] = b
		else:
			at_place[key] = v
	var sums := {}
	for v in n:
		var r: int = find.call(v)
		if not sums.has(r):
			sums[r] = [Vector3.ZERO, 0]
		sums[r][0] += verts[v]
		sums[r][1] += 1
	var on := {}
	for r in sums:
		var mid: Vector3 = (mi.global_transform if by_world and mi.is_inside_tree() else mi.transform) * (sums[r][0] / float(sums[r][1]))
		var h := _hash(mid)
		on[r] = Color(1.0 if h < share else 0.0, _hash(mid + Vector3(3.1, 7.7, 1.3)), 0.0, 1.0)
		panes += 1
		if h < share:
			lit += 1
	var colours := PackedColorArray()
	colours.resize(n)
	for v in n:
		colours[v] = on[find.call(v)]
	return colours


static func _hash(p: Vector3) -> float:
	var q := (p * 10.0).round()
	return fposmod(sin(q.x * 12.9898 + q.y * 78.233 + q.z * 37.719) * 43758.5453, 1.0)
