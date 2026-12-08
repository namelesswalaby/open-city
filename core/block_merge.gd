extends RefCounted
## Item 280: draw calls. A scene block's houses, sheds and rails are copies of a few models, each
## model several surfaces and each surface a draw call (Oxgate's centre: some 1000 calls). Once the
## block is standing (and NightGlass has lit its glass, a frame later), the meshes of every plain
## piece are put together, one surface for each material and render setting, in one MeshInstance3D
## named "MergedStatic" under the block's root: the same picture in far fewer calls.
#XX
## light, a script of its own), one in a group or with metadata that a script reads (grinds, sluices,
## drive parts, held water), and any mesh that is hidden, has visibility ranges, a material override,
## bones or blend shapes, or a surface that is not triangles. The piece nodes stay (the square counts
## them); only their meshes go (the mesh nodes stay, empty, for the bodies under them). Doors, interiors and anything that moves are not pieces of this kind.
## OFF unless --oxgate-merge=on: measured on the Mac it saved nothing (DEVLOG, item 280).

static var off := not "--oxgate-merge=on" in OS.get_cmdline_user_args()
static var stats := [0, 0, 0]          # pieces merged, meshes taken in, surfaces made
const NIGHT_GLASS := "res://core/blocks/night_glass.gd"


static func _plain(n: Node) -> bool:
	if n is Light3D or not n.get_class() in ["Node3D", "MeshInstance3D", "StaticBody3D", "CollisionShape3D"]:
		return false
	var sc: Script = n.get_script()
	if sc != null and sc.resource_path != NIGHT_GLASS:
		return false
	for g in ["grinds", "sluice_followers", "drive_parts"]:
		if n.is_in_group(g):
			return false
	for key in ["grind", "sluice", "water_level"]:
		if n.has_meta(key):
			return false
	for c in n.get_children():
		if not _plain(c):
			return false
	return true


static func _within(n: Node3D, root: Node3D) -> Transform3D:
	var x := Transform3D.IDENTITY
	var at: Node = n
	while at != root and at is Node3D:
		x = (at as Node3D).transform * x
		at = at.get_parent()
	return x


static func _mergeable(mi: MeshInstance3D) -> bool:
	if not mi.mesh is ArrayMesh or not mi.visible or mi.skin != null:
		return false
	if mi.visibility_range_end > 0.0 or mi.visibility_range_begin > 0.0 or mi.get_blend_shape_count() > 0 or mi.material_override != null or mi.material_overlay != null:
		return false
	for i in mi.mesh.get_surface_count():
		if mi.mesh.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES:
			return false
		var a := mi.mesh.surface_get_arrays(i)
		if a[Mesh.ARRAY_BONES] != null or a[Mesh.ARRAY_VERTEX] == null:
			return false
	return true


## A callable for one block root, by its instance id (it may be gone by next frame); each one its own.
static func later(id: int) -> Callable:
	return func() -> void: merge(instance_from_id(id))


static func merge(top: Object) -> void:
	if off or not is_instance_valid(top):
		return
	var root := top as Node3D
	if root == null or not root.is_inside_tree():
		return
	var groups: Dictionary = {}          # key -> {"mat", "shadow", "parts": [[arrays, transform]]}
	var gone: Array = []
	var pieces := 0
	for piece in root.get_children():
		if not piece.is_in_group("scene_pieces") or not piece is Node3D or not _plain(piece):
			continue
		var list: Array = piece.find_children("*", "MeshInstance3D", true, false)
		if piece is MeshInstance3D:
			list.append(piece)
		var took := 0
		for mi: MeshInstance3D in list:
			if not _mergeable(mi):
				continue
			var at := _within(mi, root)
			for i in mi.mesh.get_surface_count():
				var mat: Material = mi.get_surface_override_material(i)
				if mat == null:
					mat = mi.mesh.surface_get_material(i)
				var arrays := mi.mesh.surface_get_arrays(i)
				var mask := ""
				for a in [Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
					mask += "1" if arrays[a] != null else "0"
				var key := "%d|%d|%d|%s" % [mat.get_instance_id() if mat else 0, mi.cast_shadow, mi.layers, mask]
				if not groups.has(key):
					groups[key] = {"mat": mat, "shadow": mi.cast_shadow, "layers": mi.layers, "parts": []}
				groups[key]["parts"].append([arrays, at])
			gone.append(mi)
			took += 1
		if took > 0:
			pieces += 1
	if gone.size() < 2:
		return
	var mesh := ArrayMesh.new()
	var shadows: Dictionary = {}
	var layers := 1
	for key in groups:
		var g: Dictionary = groups[key]
		var verts := PackedVector3Array()
		var normals := PackedVector3Array()
		var tangents := PackedFloat32Array()
		var colors := PackedColorArray()
		var uvs := PackedVector2Array()
		var uv2s := PackedVector2Array()
		var index := PackedInt32Array()
		for part in g["parts"]:
			var arrays: Array = part[0]
			var at: Transform3D = part[1]
			var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var base := verts.size()
			var nb := at.basis.inverse().transposed()
			for p in v:
				verts.append(at * p)
			if arrays[Mesh.ARRAY_NORMAL] != null:
				for nrm in (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array):
					normals.append((nb * nrm).normalized())
			if arrays[Mesh.ARRAY_TANGENT] != null:
				var tg: PackedFloat32Array = arrays[Mesh.ARRAY_TANGENT]
				for j in range(0, tg.size(), 4):
					var d := (at.basis * Vector3(tg[j], tg[j + 1], tg[j + 2])).normalized()
					tangents.append_array(PackedFloat32Array([d.x, d.y, d.z, tg[j + 3]]))
			if arrays[Mesh.ARRAY_COLOR] != null:
				colors.append_array(arrays[Mesh.ARRAY_COLOR])
			if arrays[Mesh.ARRAY_TEX_UV] != null:
				uvs.append_array(arrays[Mesh.ARRAY_TEX_UV])
			if arrays[Mesh.ARRAY_TEX_UV2] != null:
				uv2s.append_array(arrays[Mesh.ARRAY_TEX_UV2])
			var start := index.size()
			var ix = arrays[Mesh.ARRAY_INDEX]
			if ix != null:
				for j in (ix as PackedInt32Array):
					index.append(j + base)
			else:
				for j in v.size():
					index.append(base + j)
			if at.basis.determinant() < 0.0:           # a mirrored piece's triangles turn inside out: turn them back
				for j in range(start, index.size(), 3):
					var tmp := index[j + 1]
					index[j + 1] = index[j + 2]
					index[j + 2] = tmp
		var arr: Array = []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = verts
		if not normals.is_empty():
			arr[Mesh.ARRAY_NORMAL] = normals
		if not tangents.is_empty():
			arr[Mesh.ARRAY_TANGENT] = tangents
		if not colors.is_empty():
			arr[Mesh.ARRAY_COLOR] = colors
		if not uvs.is_empty():
			arr[Mesh.ARRAY_TEX_UV] = uvs
		if not uv2s.is_empty():
			arr[Mesh.ARRAY_TEX_UV2] = uv2s
		arr[Mesh.ARRAY_INDEX] = index
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		mesh.surface_set_material(mesh.get_surface_count() - 1, g["mat"])
		shadows[int(g["shadow"])] = true
		layers |= int(g["layers"])
	var out := MeshInstance3D.new()
	out.name = "MergedStatic"
	out.mesh = mesh
	out.layers = layers
	out.cast_shadow = shadows.keys()[0] if shadows.size() == 1 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	root.add_child(out)
	for mi in gone:
		mi.mesh = null          # (the node stays: a body of the piece may hang under it)
	stats[0] += pieces
	stats[1] += gone.size()
	stats[2] += mesh.get_surface_count()
