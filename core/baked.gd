extends Resource
## A square kept in a file: the kept city, step 1 (Ada's design, the DEVLOG's Iteration 175,
## section 3). For now only the street's part (the piece `ways.build` makes): read off the
## nodes the piece built, written as a binary resource under user://baked/<map>/<x>_<z>.res,
## and put back in the tree in place of building it again.
##
## The rules it keeps (section 3):
## F1 named, not held: no material, model, mesh of a model, or script is inside the file.
##    The ways' material is "ways", a telegraph wire's "wire:<colour>", a batch's model
##    "street:<kind>" or "lamp:<model file>", and a breakable thing's script is a row's kind.
##    A piece with a material or model nobody can name is refused (read_street says why).
## F2 made geometry is held (the ways' mesh, the decks' and kerbs' shapes); placed things are
##    rows (a batch's places, a breakable thing's key and place).
## F6 the street is one piece, put in the tree in one slice, under the loader's own ceiling.
## F8 read on the main thread for now (--bake); threads are for a later step.
## Not yet: the stamp (F7): with --bake a file is read whatever changed since it was written.
## Nodes of a kind this file does not know are never dropped: the piece is refused.

const FORM := 2                    # (1: the ways' mesh as arrays, which drift; never read)
const StreetPiece := preload("res://core/street_piece.gd")
const Look := preload("res://core/look.gd")
const Batch := preload("res://core/batch.gd")

@export var form := 0               # (set to FORM when written: Godot does not write a value that is its default, so an old file would read as new)
@export var square := Vector2i.ZERO
## The street piece's nodes, parents first: [{kind, name, parent, xform, groups, layer, mask, meta, ...}, ...].
@export var street: Array = []
## The square root's own metadata that the piece set ("street_pieces", as rows: key -> [batch's index, copy, piece's index]).
@export var street_rows: Dictionary = {}


static var tag := ""                  # --bake-dir=<name>: a cache of its own (a cold run without emptying the usual one)


static func dir_of(city: Node) -> String:
	return "user://baked/%s%s" % [str(city.map.get("name", "map")).validate_filename().to_lower(), ("_" + tag.validate_filename()) if tag != "" else ""]


static func path_of(city: Node, k: Vector2i) -> String:
	return dir_of(city).path_join("%d_%d.res" % [k.x, k.y])


## The name of a material the game already has, or "" for one nobody can name.
static func _mat_name(city: Node, m: Material) -> String:
	if m == null:
		return "-"
	if city.ways != null and m == city.ways._material:
		return "ways"
	for c in city._wire_mats:
		if city._wire_mats[c] == m:
			return "wire:%s" % c
	return ""


static func _mat_of(city: Node, name: String) -> Material:
	if name == "-":
		return null
	if name == "ways":
		return city.ways._material
	if name.begins_with("wire:"):
		var c := name.substr(5)
		if not city._wire_mats.has(c):
			city._wire_mats[c] = Look.mat(c, {"unshaded": true})
		return city._wire_mats[c]
	return null


## The name of a batch's model: "street:<kind>" when a street kind's model is that file,
## otherwise "lamp:<file>" (a lamp post, flattened with its lamp apart); "" if not the game's.
static func _mesh_name(city: Node, mesh: Mesh) -> String:
	var path := ""
	for p in city._flat:
		if city._flat[p] == mesh:
			path = p
			break
	if path == "":
		return ""
	for id: String in Mods.data("street"):
		var def: Dictionary = Mods.data("street")[id]
		if city.model_path(str(def.get("model", "")), Mods.dir_of(id.get_slice(":", 0))) == path:
			return "street:%s" % id
	return "lamp:%s" % path


static func _mesh_of(city: Node, name: String) -> Mesh:
	if name.begins_with("street:"):
		return city.street_mesh(name.substr(7))
	if name.begins_with("lamp:"):
		city.lamp_material()
		var m: ArrayMesh = city.flat_model(name.substr(5), {"separate": ["lamp"]})
		if m != null and m.get_surface_count() > 1:
			m.surface_set_material(1, city._lamp_mat)
		return m
	return null


## Read the street piece of square k off the nodes it built (`made`, children of `root`).
## Returns the file to write, or a String saying why the piece is refused.
static func read_street(city: Node, k: Vector2i, root: Node3D, made: Array):
	var prefix := "%d,%d," % [k.x, k.y]
	for key: String in city.broken_things:
		if key.begins_with(prefix):
			return "a thing on it is broken"          # (kept as built would keep it gone in the next game)
	var out = load("res://core/baked.gd").new()
	out.form = FORM
	out.square = k
	var index: Dictionary = {}         # node -> its place in out.street
	var stack: Array = []
	for n: Node in made:
		stack.append([n, -1])
	var i := 0
	while i < stack.size():
		var n: Node = stack[i][0]
		var parent: int = stack[i][1]
		i += 1
		var rec = _record(city, n)
		if rec is String:
			return rec
		rec["parent"] = parent
		index[n] = out.street.size()
		out.street.append(rec)
		var kids: Array = []
		for ch in n.get_children():
			kids.append([ch, index[n]])
		stack.append_array(kids)
	# The breakable things' entries the piece left on the square ("street_pieces": key -> [batch, copy, body]).
	var pieces: Dictionary = root.get_meta("street_pieces", {})
	for key: String in pieces:
		var e: Array = pieces[key]
		if index.has(e[0]) and index.has(e[2]):
			out.street_rows[key] = [index[e[0]], int(e[1]), index[e[2]]]
	return out


## One node as a record, or a String: why it cannot be kept.
static func _record(city: Node, n: Node):
	var rec := {"kind": n.get_class(), "name": str(n.name)}
	if n is Node3D:
		rec["xform"] = (n as Node3D).transform
		rec["visible"] = (n as Node3D).visible
	var groups := PackedStringArray()
	for g in n.get_groups():
		if not str(g).begins_with("_"):
			groups.append(str(g))
	rec["groups"] = groups
	var meta := {}
	for m in n.get_meta_list():
		var v = n.get_meta(m)
		if m == &"places":
			continue                         # (a batch's: held as its buffer)
		if v is Object:
			if n.get_parent() != null and m == &"street_pieces":
				continue
			return "an object in its metadata (%s)" % m
		meta[str(m)] = v
	rec["meta"] = meta
	if n.get_script() != null:
		if n.get_script() != StreetPiece:
			return "a node with a script (%s)" % n.get_script().resource_path
		rec["piece"] = {"key": n.key, "thing_id": n.thing_id, "health": n.health, "body_size": n.body_size}
	if n is CollisionObject3D:
		rec["layer"] = n.collision_layer
		rec["mask"] = n.collision_mask
	match rec["kind"]:
		"Node3D", "StaticBody3D":
			pass
		"MeshInstance3D":
			var mi := n as MeshInstance3D
			var mat := _mat_name(city, mi.material_override)
			if mat == "":
				return "a material nobody can name (a mesh's)"
			rec["material"] = mat
			rec["shadow"] = mi.cast_shadow
			var am := mi.mesh as ArrayMesh
			if am == null:
				return "a mesh that is not made arrays"
			for s in am.get_surface_count():
				if am.surface_get_material(s) != null:
					return "a material inside a made mesh"
			rec["made"] = am                # (held whole: its arrays given back to add_surface_from_arrays pack the normals again, and they drift)
		"MultiMeshInstance3D":
			var mmi := n as MultiMeshInstance3D
			if mmi.material_override != null:
				return "a material nobody can name (a batch's)"
			var mm := mmi.multimesh
			var mesh := _mesh_name(city, mm.mesh)
			if mesh == "":
				return "a model nobody can name"
			rec["mesh"] = mesh
			rec["count"] = mm.instance_count
			rec["custom"] = mm.use_custom_data
			rec["colors"] = mm.use_colors
			var stride := 12 + (4 if mm.use_colors else 0) + (4 if mm.use_custom_data else 0)
			var buf: PackedFloat32Array = mmi.get_meta("places", mm.buffer)
			if buf.size() != mm.instance_count * stride:
				return "a batch's places not readable (%d numbers for %d copies)" % [buf.size(), mm.instance_count]
			rec["buffer"] = buf
			rec["shadow"] = mmi.cast_shadow
		"CollisionShape3D":
			var sh: Shape3D = (n as CollisionShape3D).shape
			if sh is ConvexPolygonShape3D:
				rec["shape"] = ["convex", (sh as ConvexPolygonShape3D).points]
			elif sh is BoxShape3D:
				rec["shape"] = ["box", (sh as BoxShape3D).size]
			else:
				return "a shape of a kind not kept (%s)" % (sh.get_class() if sh != null else "none")
		"OmniLight3D":
			var l := n as OmniLight3D
			rec["light"] = [l.light_color, l.light_energy, l.omni_range]
		_:
			return "a node of a kind not kept (%s)" % rec["kind"]
	return rec


static func save(data: Resource, path: String) -> int:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var part := path.get_basename() + ".part.res"           # (written under another name and moved into place: never a half file)
	var err := ResourceSaver.save(data, part, ResourceSaver.FLAG_COMPRESS)
	if err != OK:
		return err
	return DirAccess.rename_absolute(ProjectSettings.globalize_path(part), ProjectSettings.globalize_path(path))


## The file for a square, or null (missing, not this form, or not one of these).
static func load_file(path: String):
	if not FileAccess.file_exists(path):
		return null
	var got = ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_IGNORE)
	if got == null or got.get_script() == null or got.get_script().resource_path != "res://core/baked.gd" or int(got.form) != FORM:
		return null
	return got


## Put a kept street back under `root`; returns the top nodes it added (the piece's `made`).
static func put_street(city: Node, k: Vector2i, data, root: Node3D) -> Array:
	var nodes: Array = []
	var top: Array = []
	for rec: Dictionary in data.street:
		var n: Node = _make(city, rec)
		nodes.append(n)
		var parent: int = int(rec["parent"])
		if parent < 0:
			root.add_child(n)
			top.append(n)
		else:
			nodes[parent].add_child(n)
	if not data.street_rows.is_empty():
		var pieces: Dictionary = {}
		for key: String in data.street_rows:
			var e: Array = data.street_rows[key]
			pieces[key] = [nodes[int(e[0])], int(e[1]), nodes[int(e[2])]]
		root.set_meta("street_pieces", pieces)
	return top


static func _make(city: Node, rec: Dictionary) -> Node:
	var n: Node
	match str(rec["kind"]):
		"Node3D":
			n = Node3D.new()
		"StaticBody3D":
			n = StaticBody3D.new()
			if rec.has("piece"):
				n.set_script(StreetPiece)
				var p: Dictionary = rec["piece"]
				n.key = p["key"]
				n.thing_id = p["thing_id"]
				n.health = p["health"]
				n.body_size = p["body_size"]
				n.city = city
		"MeshInstance3D":
			var mi := MeshInstance3D.new()
			mi.mesh = rec["made"]
			mi.material_override = _mat_of(city, str(rec["material"]))
			mi.cast_shadow = int(rec["shadow"])
			n = mi
		"MultiMeshInstance3D":
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = bool(rec["custom"])
			mm.use_colors = bool(rec["colors"])
			mm.mesh = _mesh_of(city, str(rec["mesh"]))
			mm.instance_count = int(rec["count"])
			mm.buffer = rec["buffer"]
			var mmi := MultiMeshInstance3D.new()
			mmi.multimesh = mm
			if Batch.keep_places:
				mmi.set_meta("places", rec["buffer"])
			mmi.cast_shadow = int(rec["shadow"])
			n = mmi
		"CollisionShape3D":
			var cs := CollisionShape3D.new()
			var sh: Array = rec["shape"]
			if sh[0] == "convex":
				var c := ConvexPolygonShape3D.new()
				c.points = sh[1]
				cs.shape = c
			else:
				var b := BoxShape3D.new()
				b.size = sh[1]
				cs.shape = b
			n = cs
		"OmniLight3D":
			var l := OmniLight3D.new()
			l.light_color = rec["light"][0]
			l.light_energy = rec["light"][1]
			l.omni_range = rec["light"][2]
			n = l
	if not str(rec["name"]).begins_with("@"):
		n.name = str(rec["name"])
	if n is Node3D:
		n.transform = rec["xform"]
		n.visible = rec["visible"]
	if n is CollisionObject3D:
		n.collision_layer = int(rec["layer"])
		n.collision_mask = int(rec["mask"])
	for g in rec["groups"]:
		n.add_to_group(g)
	for m in rec["meta"]:
		n.set_meta(m, rec["meta"][m])
	return n


static var batches_seen := [0, 0]      # (K1: batches and copies signature() has compared)


## K1's measure of a piece: one line a node, everything the file is meant to give back.
static func signature(top: Array) -> Array:
	var out: Array = []
	var stack: Array = []
	for n in top:
		stack.append([n, ""])
	var i := 0
	while i < stack.size():
		var n: Node = stack[i][0]
		var at: String = stack[i][1]
		i += 1
		var name := str(n.name)
		if name.begins_with("@"):
			name = "@" + n.get_class()
		var here := at + "/" + name
		var groups: Array = []
		for g in n.get_groups():
			if not str(g).begins_with("_"):
				groups.append(str(g))
		groups.sort()
		var metas: Array = []
		for m in n.get_meta_list():
			if m != &"street_pieces" and m != &"places":
				metas.append([str(m), var_to_str(n.get_meta(m))])
		metas.sort()
		var line: Array = [here, n.get_class(), groups, metas]
		if n is Node3D:
			line.append(var_to_str(n.transform))
			line.append(n.visible)
		if n is CollisionObject3D:
			line.append([n.collision_layer, n.collision_mask])
		if n.get_script() != null:
			line.append([n.get_script().resource_path, n.key, n.thing_id, n.health, n.body_size])
		if n is MeshInstance3D:
			var am: Mesh = n.mesh
			line.append([n.material_override.get_instance_id() if n.material_override else 0, n.cast_shadow])
			for s in am.get_surface_count():
				line.append([am.surface_get_primitive_type(s), hash(var_to_bytes(am.surface_get_arrays(s)))])
		elif n is MultiMeshInstance3D:
			var mm: MultiMesh = n.multimesh
			var places: Array = []
			if DisplayServer.get_name() != "headless":   # (place by place as the renderer has them; a headless renderer keeps none for a batch made copy by copy)
				for c in mm.instance_count:
					places.append([mm.get_instance_transform(c), mm.get_instance_custom_data(c) if mm.use_custom_data else Color()])
			batches_seen[0] += 1
			batches_seen[1] += mm.instance_count
			line.append([mm.mesh.get_instance_id() if mm.mesh else 0, mm.instance_count, mm.use_custom_data, mm.use_colors, var_to_str(places), var_to_str(n.get_meta("places", PackedFloat32Array())), n.cast_shadow])
		elif n is CollisionShape3D:
			var sh: Shape3D = n.shape
			line.append([sh.get_class(), var_to_str(sh.points) if sh is ConvexPolygonShape3D else var_to_str(sh.size) if sh is BoxShape3D else "?"])
		elif n is OmniLight3D:
			line.append([n.light_color, n.light_energy, n.omni_range])
		out.append(str(line))
		var kids: Array = []
		for ch in n.get_children():
			kids.append([ch, here])
		stack.append_array(kids)
	return out


## "" when two signatures are the same; otherwise where they first part.
static func differ(a: Array, b: Array) -> String:
	if a.size() != b.size():
		return "%d nodes built live, %d put back" % [a.size(), b.size()]
	for i in a.size():
		if a[i] != b[i]:
			return "node %d: %s" % [i, str(a[i]).left(120)]
	return ""


## The made fault (K1 must fail): one point of one solid shape (a deck's or a kerb's) in the
## file moved 5 cm up.
static func make_fault(path: String) -> bool:
	var got = load_file(path)
	if got == null:
		return false
	for rec: Dictionary in got.street:
		if rec.has("shape") and rec["shape"][0] == "convex":
			var v: PackedVector3Array = rec["shape"][1]
			v[0] += Vector3(0, 0.05, 0)
			rec["shape"][1] = v
			save(got, path)
			print("BAKE fault: one point moved in %s" % path.get_file())
			return true
	return false
