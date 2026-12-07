@tool
extends Node3D
## A village on a block's stand-in banks (core/blocks/banks.gd), for one place: the frame
## houses, store and church round the mill, its street and green (DEVLOG, Windows 76). It reads
## the banks' own shape, not the city's ground, because the city does not know the banks
## (Windows 73's ask): every building stands on the highest ground under its footprint, so
## none floats, and its footing (2 m) hides any fall below it.
##
## Measured in the banks' frame (this node is their sibling, untransformed): x across the
## creek, z along it (the water flows to +z), y up. The buildings are made by the city's own
## builder (core/map_builder.gd), so they look and behave as a block file's do.

## The banks this stands on.
@export var banks_path := NodePath("../Banks")
## Buildings, each as a block file has them (core/building_detail.gd says what they can carry):
## "id", "pos" [x, 0, z] (its middle, at its foot), "size" [w, h, d], "color", "facade",
## "roof", "roof_color", "front", "door". The height is found; "pos"'s y is ignored.
## A building with "model" (a scene's path) is that model instead, walked into if it has a
## solid of its own (Windows 92, the store): stood the same way, turned by "yaw" degrees, with
## a warm lamp at each of its "lights" [[x, y, z], ...] in the model's own frame.
@export var buildings: Array = []
## The facades the buildings choose among, when one names none.
@export var facades: Array = []
## Ground drawn over the banks, following their shape: each {"name", "rect" [x0, x1, z0, z1],
## "colour" (sRGB), "lift" metres over the banks}: a street, a yard, a green.
@export var grounds: Array = []
## Single things: each {"street": a street file's name, or "model": a model's path; "at" [x, z];
## "yaw" degrees; "height" metres tall (a tree) or "scale"; "trunk": true for a solid trunk}.
@export var things: Array = []

const MapBuilder := preload("res://core/map_builder.gd")
const BODY := "VillageBody"


func _ready() -> void:
	build()


func build() -> void:
	for c in get_children():
		remove_child(c)
		c.free()
	var banks := get_node_or_null(banks_path)
	if banks == null or not banks.has_method("height_at"):
		return
	# Each building stands on the highest of the banks under its footprint (corners, edges' middles
	# and middle); the spread under it is kept for the checks.
	var stood: Array = []
	var models: Array = []
	var feet: Array = []                     # [id, x, y, z, w, d, h, spread]
	for b0 in buildings:
		var b: Dictionary = (b0 as Dictionary).duplicate(true)
		var p: Array = b.get("pos", [0, 0, 0])
		var s: Array = b.get("size", [10, 4, 10])
		var hi := -INF
		var lo := INF
		for fx in [-0.5, 0.0, 0.5]:
			for fz in [-0.5, 0.0, 0.5]:
				var g: float = banks.height_at(float(p[0]) + float(s[0]) * fx, float(p[2]) + float(s[2]) * fz)
				hi = maxf(hi, g)
				lo = minf(lo, g)
		b["pos"] = [float(p[0]), hi, float(p[2])]
		if b.has("model"):
			models.append(b)
		else:
			stood.append(b)
		feet.append([str(b.get("id", "")), float(p[0]), hi, float(p[2]), float(s[0]), float(s[2]), float(s[1]), hi - lo])
	set_meta("feet", feet)
	var houses := Node3D.new()
	houses.name = "Buildings"
	add_child(houses)
	MapBuilder.build_static({"buildings": stood, "facades": facades}, houses)
	for b in models:
		_model_building(b, houses)
	for g in grounds:
		_ground(g, banks)
	var body := StaticBody3D.new()
	body.name = BODY
	add_child(body)
	var put := Node3D.new()
	put.name = "Things"
	add_child(put)
	for t in things:
		_thing(t, banks, put, body)


## A building that is a model (the store, walked into): at its found foot, turned, lit inside.
func _model_building(b: Dictionary, parent: Node3D) -> void:
	var path := str(b["model"])
	var ps = load(path) if ResourceLoader.exists(path) else null
	if not ps is PackedScene:
		if not Engine.is_editor_hint():
			push_warning("Village: no model for building %s." % str(b.get("id", "")))
		return
	var node: Node3D = ps.instantiate()
	node.name = str(b.get("id", "Building"))
	var p: Array = b["pos"]
	node.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(float(b.get("yaw", 0.0)))), Vector3(float(p[0]), float(p[1]), float(p[2])))
	node.set_meta("walk_in", true)
	parent.add_child(node)
	for l in b.get("lights", []):
		var lamp := OmniLight3D.new()
		lamp.position = Vector3(float(l[0]), float(l[1]), float(l[2]))
		lamp.light_color = Color(1.0, 0.86, 0.66)
		lamp.light_energy = 1.6
		lamp.omni_range = 7.0
		node.add_child(lamp)


## A sheet over the banks, following their shape on a grid, a little above them. Not solid: the
## banks under it are.
func _ground(g: Dictionary, banks: Node) -> void:
	var r: Array = g.get("rect", [0, 1, 0, 1])
	var lift := float(g.get("lift", 0.04))
	var step := 2.5
	var nx := maxi(1, ceili((float(r[1]) - float(r[0])) / step))
	var nz := maxi(1, ceili((float(r[3]) - float(r[2])) / step))
	var colour := Color.from_string(str(g.get("colour", "#777777")), Color.GRAY)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_color(colour)
	var at := func(i: int, j: int) -> Vector3:
		var x := lerpf(float(r[0]), float(r[1]), float(i) / nx)
		var z := lerpf(float(r[2]), float(r[3]), float(j) / nz)
		return Vector3(x, float(banks.height_at(x, z)) + lift, z)
	for i in nx:
		for j in nz:
			var a: Vector3 = at.call(i, j)
			var b: Vector3 = at.call(i + 1, j)
			var c: Vector3 = at.call(i + 1, j + 1)
			var d: Vector3 = at.call(i, j + 1)
			for v in [a, b, c, a, c, d]:      # facing up (Windows 92: the other way round until then, so culled and never seen)
				st.add_vertex(v)
	st.generate_normals()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.95
	mat.vertex_color_is_srgb = true                  # the files' colours are sRGB
	var mi := MeshInstance3D.new()
	mi.name = str(g.get("name", "Ground"))
	mi.mesh = st.commit()
	mi.material_override = mat
	mi.set_meta("rect", r)
	mi.set_meta("lift", lift)
	add_child(mi)


## One thing on the banks: a street file's model and solid boxes, or a model (a tree, with a
## solid trunk as the city's trees have).
func _thing(t: Dictionary, banks: Node, parent: Node3D, body: StaticBody3D) -> void:
	var path := str(t.get("model", ""))
	var solid: Array = []
	if t.has("street"):
		var f := "res://mods/base/street/%s.json" % str(t["street"])
		var j = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
		if j is Dictionary:
			path = "res://mods/base/" + str(j.get("model", ""))
			solid = j.get("solid", [])
	var ps = load(path) if path != "" and ResourceLoader.exists(path) else null
	if not ps is PackedScene:
		if not Engine.is_editor_hint():
			push_warning("Village: no model for %s." % str(t))
		return
	var node: Node3D = ps.instantiate()
	var at: Array = t.get("at", [0, 0])
	var foot := Vector3(float(at[0]), float(banks.height_at(float(at[0]), float(at[1]))), float(at[1]))
	var grow := float(t.get("scale", 1.0))
	if t.has("height"):
		var tall := 1.0
		for mi in node.find_children("*", "MeshInstance3D", true, false):
			tall = maxf(tall, (mi as MeshInstance3D).get_aabb().end.y)
		grow = float(t["height"]) / tall
	var tr := Transform3D(Basis(Vector3.UP, deg_to_rad(float(t.get("yaw", 0.0)))).scaled(Vector3.ONE * grow), foot)
	node.transform = tr
	parent.add_child(node)
	var boxes: Array = solid.duplicate()
	if bool(t.get("trunk", false)):
		var h := float(t.get("height", 6.0))
		boxes.append({"size": [0.4 / grow, (h * 0.42 + 0.6) / grow, 0.4 / grow], "pos": [0, (h * 0.21 - 0.3) / grow, 0]})
	for box in boxes:
		var size: Array = box.get("size", [0.4, 1.0, 0.4])
		var pos: Array = box.get("pos", [0, float(size[1]) * 0.5, 0])      # (left out: standing on the foot, as core/square.gd reads it)
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(size[0], size[1], size[2]) * grow
		cs.shape = bs
		cs.transform = tr.orthonormalized() * Transform3D(Basis(), Vector3(pos[0], pos[1], pos[2]) * grow)
		body.add_child(cs)
