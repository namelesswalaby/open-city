extends RefCounted
## An unhurt car's body is drawn as one mesh, not part by part.
##
## A saloon is 19 parts and each surface of each part is a draw, drawn again for its shadow. While
## nothing has hurt it, its parts do not move against each other, so those that wear the same
## material are drawn together: one mesh for what is solid and one for the glass (which casts no
## shadow), a surface a material. The wheels turn, so they stay as they are. The parts themselves
## stay in the figure with their own flags; they are only taken off every render layer. The first
## time the car is hurt in any way (a dent, a mark, a lost part, a wreck, fire, smoke) the parts are
## put back and it is drawn part by part for good: its dents and lost parts are its own.
##
## Asked for by "one_body": true in the car's figure file.
##
##     const CarBody := preload("res://core/car_body.gd")
##     var body := CarBody.new(figure, figure_id, turning_parts)
##     body.step(hurt)          # every frame from the vehicle's _process
##
## --carbody-off: never merged (to compare). --carbody-break=keep: not put back when hurt
## (tools/car_body.gd must FAIL). --carbody-break=thin: the whole body of a "thin" figure casts its shadow
## from one side only (the same).

const Look := preload("res://core/look.gd")

static var break_keep := "--carbody-break=keep" in OS.get_cmdline_user_args()
static var break_thin := "--carbody-break=thin" in OS.get_cmdline_user_args()
## figure id -> [[mesh, clear, [[part name, mesh number, surface] for each of its surfaces]], ...]
## Every car of a figure shares the shapes; each puts its own materials on them. Made once, because
## asking a mesh for its corners reads them back from the graphics card (what_we_missed.md row 26).
static var _made: Dictionary = {}

var made: Array = []             # the merged MeshInstance3Ds while the car is drawn whole
var _figure: Node3D
var _taken: Array = []           # [VisualInstance3D, the layers it had]


func _init(figure: Node3D, figure_id: String, turning: Array) -> void:
	_figure = figure
	if "--carbody-off" in OS.get_cmdline_user_args():
		return
	var meshes := _meshes(turning)
	if meshes.is_empty():
		return
	if not _made.has(figure_id):
		_made[figure_id] = _merge(meshes)
	for entry: Array in _made[figure_id]:
		var mi := MeshInstance3D.new()
		mi.name = "BodyGlass" if entry[1] else "Body"
		mi.mesh = entry[0]
		var from: Array = entry[2]
		for s in from.size():
			var source: MeshInstance3D = meshes.get(from[s][0], [])[from[s][1]]
			mi.set_surface_override_material(s, source.get_active_material(from[s][2]))
		if entry[1]:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif bool(figure.def.get("thin", false)) and not break_thin:       # (core/figure.gd)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		figure.add_child(mi)
		made.append(mi)
	for part_name: String in meshes:
		for source: MeshInstance3D in meshes[part_name]:
			_taken.append([source, source.layers])
			source.layers = 0


func step(hurt: bool) -> void:
	if hurt and not made.is_empty() and not break_keep:
		for e in _taken:
			if is_instance_valid(e[0]):
				(e[0] as VisualInstance3D).layers = e[1]
		for mi: MeshInstance3D in made:
			mi.queue_free()
		made.clear()
		_taken.clear()


## Part name -> its drawn meshes, for every part that does not turn.
func _meshes(turning: Array) -> Dictionary:
	var out: Dictionary = {}
	var parts: Dictionary = _figure.get("parts")
	for part_name: String in parts:
		if part_name in turning:
			continue
		var part: Node3D = parts[part_name]
		var own: Array = []
		for n: Node in [part] + part.find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			if mi == null or mi.mesh == null or not mi.visible:
				continue
			# A mesh under another part belongs to that part.
			var walk: Node = mi
			while walk != part and not parts.has(str(walk.name)):
				walk = walk.get_parent()
			if walk == part:
				own.append(mi)
		if not own.is_empty():
			out[part_name] = own
	return out


func _merge(meshes: Dictionary) -> Array:
	var groups: Array = [{}, {}]      # solid, clear: material -> {arrays being built, "from"}
	for part_name: String in meshes:
		for k in (meshes[part_name] as Array).size():
			var mi: MeshInstance3D = meshes[part_name][k]
			var at := Transform3D.IDENTITY
			var walk: Node3D = mi
			while walk != _figure and walk != null:
				at = walk.transform * at
				walk = walk.get_parent() as Node3D
			var turn := at.basis.inverse().transposed()
			var mirrored := at.basis.determinant() < 0.0
			for s in mi.mesh.get_surface_count():
				var material: Material = mi.get_active_material(s)
				var group: Dictionary = groups[1 if Look.is_clear(material) else 0]
				if not group.has(material):
					group[material] = {"v": PackedVector3Array(), "n": PackedVector3Array(), "uv": PackedVector2Array(),
						"c": PackedColorArray(), "i": PackedInt32Array(), "from": [part_name, k, s]}
				_add(group[material], mi.mesh.surface_get_arrays(s), at, turn, mirrored)
	var out: Array = []
	for clear in 2:
		if (groups[clear] as Dictionary).is_empty():
			continue
		var mesh := ArrayMesh.new()
		var from: Array = []
		for g: Dictionary in (groups[clear] as Dictionary).values():
			var arrays: Array = []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = g["v"]
			arrays[Mesh.ARRAY_NORMAL] = g["n"]
			arrays[Mesh.ARRAY_TEX_UV] = g["uv"]
			arrays[Mesh.ARRAY_COLOR] = g["c"]
			arrays[Mesh.ARRAY_INDEX] = g["i"]
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			from.append(g["from"])
		out.append([mesh, clear == 1, from])
	return out


func _add(g: Dictionary, arrays: Array, at: Transform3D, turn: Basis, mirrored: bool) -> void:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals = arrays[Mesh.ARRAY_NORMAL]
	var uvs = arrays[Mesh.ARRAY_TEX_UV]
	var colours = arrays[Mesh.ARRAY_COLOR]
	var index = arrays[Mesh.ARRAY_INDEX]
	var first: int = (g["v"] as PackedVector3Array).size()
	for k in verts.size():
		g["v"].append(at * verts[k])
		g["n"].append((turn * normals[k]).normalized() if normals != null and k < normals.size() else Vector3.UP)
		g["uv"].append(uvs[k] if uvs != null and k < uvs.size() else Vector2.ZERO)
		g["c"].append(colours[k] if colours != null and k < colours.size() else Color.WHITE)
	var count: int = index.size() if index != null and index.size() > 0 else verts.size()
	for t in range(0, count - 2, 3):
		var tri := [t, t + 1, t + 2]
		if index != null and index.size() > 0:
			tri = [index[t], index[t + 1], index[t + 2]]
		if mirrored:
			tri = [tri[0], tri[2], tri[1]]
		for c: int in tri:
			g["i"].append(first + c)
