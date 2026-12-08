extends RefCounted
## Many copies of one model, drawn in one go.
##
## A street has hundreds of trees and lamp posts. Drawn one by one, each part of each copy
## is a draw of its own; drawn as a batch, a whole block's worth costs one. To do that the
## model is first flattened: all its parts become one mesh, and its colours are painted
## onto the corners instead of being separate materials.
##
##     const Batch := preload("res://core/batch.gd")
##     var mesh := Batch.flatten(Mods.model(path), {"tinted": ["leaves", "leaves_dark"]})
##     parent.add_child(Batch.many(mesh, transforms, tints))
##
## Options for flatten():
##   "tinted": roles (material names in the model file) that each copy colours its own way.
##             The first is painted exactly the copy's tint; the others keep their
##             difference from the first (a darker underside stays darker).
##   "separate": roles kept apart as surfaces of their own, in this order after the main
##             one, so the caller can give them a material (a lamp's lens that glows).
##             Set it with mesh.surface_set_material(1, material). The middle of each is
##             in mesh.get_meta("centres")[role] (where to hang a lamp's light).
##
## A flattened model has no moving parts, so this is for things that stand still.

const Look := preload("res://core/look.gd")

const SHADER := """
shader_type spatial;
// Thin parts (item 296: a remaster's poles and pylons crawled as the camera moved): a corner within
// thin_radius metres of the model's own upright axis (a pole's shaft, a lamp post, a trunk) is pushed
// out from that axis so the shaft is never narrower than thin_pixels either side of it on the
// screen. Near, nothing moves; far, a pole stays a steady line a pixel wide instead of breaking up
// between pixels. sky.json "thin_parts" sets both (core/night_look.gd); thin_pixels 0 turns it off.
uniform float thin_radius = 0.2;
uniform float thin_pixels = 0.0;
void vertex() {
	// Corners marked for tinting (alpha 1) take this copy's colour.
	COLOR.rgb *= mix(vec3(1.0), INSTANCE_CUSTOM.rgb, COLOR.a);
	float oc_r = length(VERTEX.xz);
	if (thin_pixels > 0.0 && !IN_SHADOW_PASS && oc_r > 0.0001 && oc_r < thin_radius) {
		float oc_z = max(-(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z, 0.05);
		float oc_px = 2.0 * oc_z / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y) / max(length(MODEL_MATRIX[0].xyz), 0.0001);
		VERTEX.xz *= max(1.0, thin_pixels * oc_px / oc_r);
	}
	//@snap
}
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.95;
}
"""

static var _material: ShaderMaterial


## The thin parts' rule (see SHADER): from sky.json "thin_parts" {"radius", "pixels"}.
static func set_thin(radius: float, pixels: float) -> void:
	material().set_shader_parameter("thin_radius", radius)
	material().set_shader_parameter("thin_pixels", pixels)


## How wide (in pixels, both sides together) a shaft `r` metres from its axis is drawn at `dist`
## metres, on a screen `lines` high with a lens whose PROJECTION[1][1] is `focal`: the shader's sum.
static func thin_drawn(r: float, dist: float, lines: float, focal: float) -> float:
	var px := 2.0 * dist / (focal * lines)
	var pixels := float(material().get_shader_parameter("thin_pixels"))
	var radius := float(material().get_shader_parameter("thin_radius"))
	var drawn := r
	if pixels > 0.0 and r < radius:
		drawn = maxf(r, pixels * px)
	return 2.0 * drawn / px


## The material every flattened model's main surface uses.
static func material() -> ShaderMaterial:
	if _material == null:
		var shader := Shader.new()
		shader.code = Look.with_snap(SHADER)
		_material = ShaderMaterial.new()
		_material.shader = shader
	return _material


## One mesh from every part of a model (from Mods.model). Returns null for no model.
static func flatten(root: Node3D, o: Dictionary = {}) -> ArrayMesh:
	if root == null:
		return null
	var tinted: Array = o.get("tinted", [])
	var separate: Array = o.get("separate", [])
	var parts: Array = root.find_children("*", "MeshInstance3D", true, false)
	if root is MeshInstance3D:
		parts.append(root)
	# The colour of the first tinted role: the others are painted as a difference from it.
	var base := Color.WHITE
	if not tinted.is_empty():
		for mi: MeshInstance3D in parts:
			for i in (mi.mesh.get_surface_count() if mi.mesh else 0):
				var m: Material = mi.mesh.surface_get_material(i)
				if m is BaseMaterial3D and str(m.resource_name) == str(tinted[0]):
					base = m.albedo_color.srgb_to_linear()
	var groups: Array = []                # one [verts, normals, colours, indices] per surface to be
	for n in separate.size() + 1:
		groups.append([PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedInt32Array()])
	for mi: MeshInstance3D in parts:
		if mi.mesh == null:
			continue
		var xf := mi.transform
		var up: Node = mi.get_parent()
		while up != null and up != root and up is Node3D:
			xf = (up as Node3D).transform * xf
			up = up.get_parent()
		for i in mi.mesh.get_surface_count():
			var m: Material = mi.mesh.surface_get_material(i)
			var role := str(m.resource_name) if m else ""
			var paint := (m as BaseMaterial3D).albedo_color.srgb_to_linear() if m is BaseMaterial3D else Color.GRAY
			paint.a = 0.0
			if tinted.has(role):
				paint = Color(paint.r / maxf(base.r, 0.001), paint.g / maxf(base.g, 0.001), paint.b / maxf(base.b, 0.001), 1.0)
			var g: Array = groups[separate.find(role) + 1]
			var arrays: Array = mi.mesh.surface_get_arrays(i)
			var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var normals = arrays[Mesh.ARRAY_NORMAL]
			var first: int = g[0].size()
			for v in verts.size():
				g[0].append(xf * verts[v])
				g[1].append((xf.basis * normals[v]).normalized() if normals != null else Vector3.UP)
				g[2].append(paint)
			var indices = arrays[Mesh.ARRAY_INDEX]
			if indices != null and indices.size() > 0:
				for index in indices:
					g[3].append(first + index)
			else:
				for v in verts.size():
					g[3].append(first + v)
	var mesh := ArrayMesh.new()
	var centres: Dictionary = {}          # separate role -> the middle of its surface
	for n in groups.size():
		var g: Array = groups[n]
		if n > 0 and not g[0].is_empty():
			var box := AABB(g[0][0], Vector3.ZERO)
			for v in g[0]:
				box = box.expand(v)
			centres[separate[n - 1]] = box.get_center()
		if g[0].is_empty():
			if n > 0:
				push_warning("Batch.flatten: the model has no '%s' surface." % separate[n - 1])
			# An empty surface cannot be added; a single hidden triangle keeps the numbering.
			g[0] = PackedVector3Array([Vector3.ZERO, Vector3.ZERO, Vector3.ZERO])
			g[1] = PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP])
			g[2] = PackedColorArray([Color.BLACK, Color.BLACK, Color.BLACK])
			g[3] = PackedInt32Array([0, 1, 2])
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = g[0]
		arrays[Mesh.ARRAY_NORMAL] = g[1]
		arrays[Mesh.ARRAY_COLOR] = g[2]
		arrays[Mesh.ARRAY_INDEX] = g[3]
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		if n == 0:
			mesh.surface_set_material(0, material())
	mesh.set_meta("centres", centres)
	mesh.set_meta("tint", base)
	return mesh


## How many triangles a mesh has, all surfaces together.
static func triangles(mesh: Mesh) -> int:
	var total := 0
	for i in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(i)
		var indices = arrays[Mesh.ARRAY_INDEX]
		total += (indices.size() if indices != null and indices.size() > 0 else arrays[Mesh.ARRAY_VERTEX].size()) / 3
	return total


## Copies of `mesh`, one at each Transform3D. `tints` (optional) gives each copy the colour
## its tinted corners take; without it they keep the model's own.
## With the kept city on (core/baked.gd, --bake), each batch also keeps its copies' places as
## its "places" metadata, laid out as MultiMesh.buffer is (12 numbers of the turn and place,
## then 4 of the tint): a headless copy of Godot gives back no buffer to read them from.
static var keep_places := false


static func many(mesh: Mesh, xforms: Array, tints: Array = []) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = xforms.size()
	for i in xforms.size():
		mm.set_instance_transform(i, xforms[i])
		var own: Color = mesh.get_meta("tint", Color.WHITE)
		mm.set_instance_custom_data(i, (tints[i] as Color).srgb_to_linear() if i < tints.size() else own)
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	if keep_places:
		var buf := PackedFloat32Array()
		buf.resize(xforms.size() * 16)
		for i in xforms.size():
			var t: Transform3D = xforms[i]
			var c: Color = (tints[i] as Color).srgb_to_linear() if i < tints.size() else mesh.get_meta("tint", Color.WHITE)
			var row := [t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z, c.r, c.g, c.b, c.a]
			for j in 16:
				buf[i * 16 + j] = row[j]
		mmi.set_meta("places", buf)
	return mmi
