extends Node
## How wounds look on a body: what core/figure.gd keeps, drawn. One of these hangs from each
## figure that bleeds ("WoundLook"), made the first time it has something to draw.
##
##   - a bullet hole (figure.wounds): a dark hole flat on the part's skin where the round
##     landed, with a ring round it: a thin red one where a round went in, a wider bruise
##     where one lodged, and torn flaps of flesh round a wider hole where one came out;
##   - a part laid open (figure.opened): a dark gash across the front of it, raw edges, ribs
##     across the torso's, lumps of gut and strands hanging out;
##   - a trunk blown apart (figure.break_part, figure.pulp): every chunk gets raw torn ends,
##     lumps and a stub of bone, and small bits of paste are flung out with them.
##
## Every mark is a child of the part it is on, so it moves with it, comes off with it when the
## part is cut, and goes when the part does. Seen on every machine (the figure's lists are);
## nothing here is sent. Every size and colour is in mods/base/gore/wounds.json (a mod's own
## gore/wounds.json is laid over it, key by key). The rule base:gore off means nothing is
## opened, blown apart or holed in the first place (core/combat.gd; holes too, from item 184).
##
## The shapes are plain low-poly boxes, discs and lumps in the game's own look (core/look.gd),
## built here at run time: no model to load, nothing to swap but the numbers. For a modder who
## wants real models: `holes`, `opened_marks` and the "Meat"/"Paste" nodes are what to replace.

const Look := preload("res://core/look.gd")
const Wreckage := preload("res://core/wreckage.gd")      # (a loose piece stays while a player is near: card B01)

static var _conf: Dictionary = {}
static var _mats: Dictionary = {}       # colour -> material (shared by every body)
static var drawn := 0                   # every wound drawn on this machine since it started: holes, parts opened, bodies blown apart (for core/test_bot.gd)
static var holes_missed := 0            # holes that could not be drawn (no such part, no mesh, a kind with no look)

var fig                                 # the figure (core/figure.gd)
var holes: Array = []                   # one Node3D per entry of fig.wounds, in the same order
var opened_marks: Dictionary = {}       # part -> its gash node
var stats := {"holes": 0, "opened": 0, "chunks": 0, "paste": 0, "cleared": 0}
var _wait := 0.0


static func conf() -> Dictionary:
	if _conf.is_empty():
		for id in Mods.data("gore"):
			if str(id).get_slice(":", 1) == "wounds":
				var more: Dictionary = Mods.data("gore")[id]
				for k in more:
					_conf[k] = more[k]
		if _conf.is_empty():
			_conf = {"_none": true}
	return _conf


## The figure's look, made on first use (null for a figure that does not bleed).
static func of(figure, make: bool = true) -> Node:
	var found: Node = figure.get_node_or_null("WoundLook")
	if found != null or not make:
		return found
	if str(figure.def.get("blood", "#8a0a0a")) == "" or conf().has("_none"):
		return null
	var w: Node = load("res://core/wound_look.gd").new()
	w.name = "WoundLook"
	w.fig = figure
	figure.add_child(w)
	return w


static func _mat(name_or_hex: String) -> Material:
	var hex := str(conf().get("colours", {}).get(name_or_hex, name_or_hex))
	if not _mats.has(hex):
		_mats[hex] = Look.mat(hex, {"snap": false, "rough": 0.35})      # (small marks: no vertex snap, it would crush them)
	return _mats[hex]


func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0:
		return
	_wait = 0.5
	# Made whole (core/combat.gd clears the lists): the marks go too.
	while holes.size() > fig.wounds.size():
		_drop(holes.pop_front())
	for part_name in opened_marks.keys():
		if not fig.opened.has(part_name):
			_drop(opened_marks[part_name])
			opened_marks.erase(part_name)
	if holes.is_empty() and opened_marks.is_empty():
		set_process(false)


func _drop(n) -> void:
	if n != null and is_instance_valid(n):
		n.get_parent().remove_child(n)
		n.queue_free()
		stats["cleared"] += 1


# --- bullet holes ---

## Draw the newest entry of fig.wounds. Called by figure.add_wound, after it is listed.
func hole(entry: Dictionary) -> Node3D:
	var part := fig.parts.get(str(entry["part"])) as MeshInstance3D
	var spec: Dictionary = conf().get("holes", {}).get(str(entry["kind"]), {})
	var mark: Node3D = null
	if part != null and part.mesh != null and not spec.is_empty():
		mark = Node3D.new()
		mark.name = "Hole"
		mark.set_meta("kind", str(entry["kind"]))
		var on := surface_at(part.mesh.get_aabb(), entry["at"])
		if str(entry["kind"]) == "out":
			on = _exit_of(part, entry, on)
		mark.transform = Transform3D(_basis_up(on[1]), on[0] + on[1] * float(conf().get("lift", 0.003)))
		var rim := float(spec.get("rim", 0.0))
		if rim > 0.0:
			mark.add_child(_disc(rim, _mat(str(spec.get("rim_colour", "rim"))), 0.0))
		mark.add_child(_disc(float(spec.get("core", 0.01)), _mat("hole"), 0.0015))
		var flaps := int(spec.get("flaps", 0))
		var turn := randf() * TAU
		for i in flaps:
			var f := MeshInstance3D.new()
			var b := BoxMesh.new()
			var length := float(spec.get("flap_size", 0.02)) * randf_range(0.7, 1.2)
			b.size = Vector3(length * 0.55, 0.004, length)
			f.mesh = b
			f.material_override = _mat("flesh" if i % 2 == 0 else "meat")
			var a := turn + TAU * float(i) / float(flaps) + randf_range(-0.3, 0.3)
			var out := Vector3(sin(a), 0, cos(a))
			f.basis = Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, -randf_range(0.15, 0.5))       # (peeled back out of the hole)
			f.position = out * (rim * 0.75 + length * 0.4) + Vector3.UP * 0.003
			mark.add_child(f)
		part.add_child(mark)
		stats["holes"] += 1
		drawn += 1
		set_process(true)
	if mark == null:
		holes_missed += 1
	holes.append(mark)                  # (null too: the list stays in step with fig.wounds)
	while holes.size() > fig.wounds.size():
		_drop(holes.pop_front())
	return mark


## Where a point in a part's own space lands on its box: [the point on the face it is
## nearest, that face's outward normal]. A point outside the box (where a round met the body's
## rounder collision shape) goes on the face it lies furthest out past.
static func surface_at(box: AABB, at: Vector3) -> Array:
	var axis := 0
	var high := true
	var out_most := 0.0
	for i in 3:
		var below := box.position[i] - at[i]
		var above := at[i] - box.end[i]
		if maxf(below, above) > out_most:
			out_most = maxf(below, above)
			axis = i
			high = above > below
	if out_most <= 0.0:                 # inside: the nearest face
		var best := INF
		for i in 3:
			for top in [false, true]:
				var face: float = box.end[i] if top else box.position[i]
				var d := absf(at[i] - face)
				if d < best:
					best = d
					axis = i
					high = top
	var p := at.clamp(box.position, box.end)
	p[axis] = box.end[axis] if high else box.position[axis]
	var n := Vector3.ZERO
	n[axis] = 1.0 if high else -1.0
	return [p, n]


## Where a round that came out leaves the part: along the line from the hole it went in by (the
## newest "in" before it) through the point it was said to come out at, to where that line
## leaves the part's box. (core/combat.gd's out point is the in point plus the depth of the body
## it went through, and the in point is on the body's rounder collision shape, so it can fall
## short of the far side.) With no such hole to go by, where it was said to be.
func _exit_of(part: MeshInstance3D, entry: Dictionary, fallback: Array) -> Array:
	var i: int = fig.wounds.find(entry)
	while i > 0:
		i -= 1
		var w: Dictionary = fig.wounds[i]
		if str(w["kind"]) != "in":
			continue
		var in_part := fig.parts.get(str(w["part"])) as Node3D
		if in_part == null:
			return fallback
		var from: Vector3 = part.global_transform.affine_inverse() * (in_part.global_transform * (w["at"] as Vector3))
		var way: Vector3 = (entry["at"] as Vector3) - from
		if way.length() < 0.001:
			return fallback
		var box: AABB = part.mesh.get_aabb()
		var t1 := INF
		var axis := -1
		for k in 3:
			if absf(way[k]) < 0.000001:
				continue
			var t: float = ((box.end[k] if way[k] > 0.0 else box.position[k]) - from[k]) / way[k]
			if t < t1:
				t1 = t
				axis = k
		if axis < 0 or t1 <= 0.0 or t1 == INF:
			return fallback
		var p: Vector3 = (from + way * t1).clamp(box.position, box.end)
		var n := Vector3.ZERO
		n[axis] = signf(way[axis])
		return [p, n]
	return fallback


static func _basis_up(n: Vector3) -> Basis:
	var side := Vector3.RIGHT if absf(n.dot(Vector3.RIGHT)) < 0.9 else Vector3.FORWARD
	var z := side.cross(n).normalized()
	var x := n.cross(z).normalized()
	return Basis(x, n, z)


static func _disc(radius: float, mat: Material, up: float) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = radius
	c.bottom_radius = radius
	c.height = 0.002
	c.radial_segments = 7               # (low-poly, ragged enough)
	c.rings = 0
	mi.mesh = c
	mi.material_override = mat
	mi.position = Vector3.UP * up
	mi.rotation.y = randf() * TAU
	return mi


# --- a part laid open ---

## Draw a part laid open (figure.open_part, after it is listed). Returns the gash, or null.
func open(part_name: String) -> Node3D:
	var part := fig.parts.get(part_name) as MeshInstance3D
	var o: Dictionary = conf().get("opened", {})
	var spec = o.get(part_name)
	if part == null or part.mesh == null or not (spec is Dictionary) or opened_marks.has(part_name):
		return null
	var box: AABB = part.mesh.get_aabb()
	var f: Array = o.get("front", [0, 0, 1])
	var front := Vector3(float(f[0]), float(f[1]), float(f[2])).normalized()
	# The side the blow came from, when its holes say: the newest hole in this part (a blast's
	# pellets are told before the part opens), unless that is its top or bottom.
	for i in range(fig.wounds.size() - 1, -1, -1):
		if str(fig.wounds[i]["part"]) == part_name and str(fig.wounds[i]["kind"]) != "out":
			var side: Vector3 = surface_at(box, fig.wounds[i]["at"])[1]
			if absf(side.y) < 0.5:
				front = side
			break
	var axis := 0
	for i in 3:
		if absf(front[i]) > absf(front[axis]):
			axis = i
	# The face's two other sides: "across" and "tall" (tall is up the body: y, unless the front is up).
	var tall_axis := 1 if axis != 1 else 2
	var across_axis := 3 - axis - tall_axis
	var gash := Node3D.new()
	gash.name = "Opened"
	var face_at := box.end[axis] if front[axis] > 0.0 else box.position[axis]
	var mid := box.get_center()
	mid[axis] = face_at
	mid[tall_axis] = box.position[tall_axis] + box.size[tall_axis] * (0.5 - float(spec.get("low", 0.0)))      # ("low": how far below the middle, as a share of the part)
	gash.transform = Transform3D(Basis(), mid)
	var w := box.size[across_axis] * float(spec.get("across", 0.6))
	var h := box.size[tall_axis] * float(spec.get("tall", 0.6))
	var lift := float(conf().get("lift", 0.003))
	var out := _at(axis, signf(front[axis]))       # (out of the body, on whichever side the gash is)
	# The dark inside, a little proud of the skin.
	gash.add_child(_slab("Cavity", _v(axis, across_axis, tall_axis, 0.008, w, h), out * lift * 2.0, _mat("cavity")))
	# Raw edges round it.
	var edge := 0.018
	for side in [-1.0, 1.0]:
		gash.add_child(_slab("Edge", _v(axis, across_axis, tall_axis, 0.014, w + edge, edge), out * lift * 3.0 + _at(tall_axis, side * h * 0.5), _mat("flesh")))
		gash.add_child(_slab("Edge", _v(axis, across_axis, tall_axis, 0.014, edge, h), out * lift * 3.0 + _at(across_axis, side * w * 0.5), _mat("flesh")))
	# Ribs across the upper part.
	var ribs := int(spec.get("ribs", 0))
	for i in ribs:
		var y := h * (0.34 - 0.13 * float(i))
		gash.add_child(_slab("Rib", _v(axis, across_axis, tall_axis, 0.016, w * randf_range(0.82, 0.95), 0.022), out * 0.014 + _at(tall_axis, y), _mat("bone")))
	# Lumps of gut, lower down and poking out.
	var size: Array = o.get("lump_size", [0.03, 0.05])
	for i in int(spec.get("lumps", 0)):
		var r := randf_range(float(size[0]), float(size[1]))
		var lump := _lump("Lump", r, _mat(["meat", "fat", "flesh"][i % 3]))
		lump.position = out * r * 0.45 + _at(across_axis, randf_range(-0.32, 0.32) * w) + _at(tall_axis, randf_range(-0.42, 0.05) * h)
		gash.add_child(lump)
	# Strands hanging out of the bottom.
	var hang: Array = o.get("hang_length", [0.12, 0.22])
	for i in int(spec.get("hangs", 0)):
		var length := randf_range(float(hang[0]), float(hang[1]))
		var strand := _slab("Hangs", _v(axis, across_axis, tall_axis, 0.022, 0.022, length), out * 0.02 + _at(across_axis, randf_range(-0.3, 0.3) * w) + _at(tall_axis, -h * 0.5 - length * 0.4), _mat("meat" if i % 2 == 0 else "fat"))
		strand.rotation = out * randf_range(-0.25, 0.25)
		gash.add_child(strand)
	part.add_child(gash)
	opened_marks[part_name] = gash
	stats["opened"] += 1
	drawn += 1
	set_process(true)
	return gash


static func _v(axis: int, across_axis: int, tall_axis: int, deep: float, across: float, tall: float) -> Vector3:
	var v := Vector3.ZERO
	v[axis] = deep
	v[across_axis] = across
	v[tall_axis] = tall
	return v


static func _at(axis: int, by: float) -> Vector3:
	var v := Vector3.ZERO
	v[axis] = by
	return v


static func _slab(what: String, size: Vector3, at: Vector3, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = what
	mi.set_meta("what", what)           # (names clash among siblings: Godot renames them)
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.material_override = mat
	mi.position = at
	return mi


static func _lump(what: String, r: float, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = what
	mi.set_meta("what", what)
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * randf_range(1.3, 2.0)
	s.radial_segments = 6
	s.rings = 3
	mi.mesh = s
	mi.material_override = mat
	mi.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	return mi


# --- chunks and paste ---

## Dress one chunk of a trunk blown apart (figure.break_part): raw plates on both torn ends
## (across `axis`, the chunk being `slice` big), lumps and a stub of bone. Returns how many
## pieces of meat it got.
func dress_chunk(piece: Node3D, axis: int, slice: Vector3) -> int:
	var c: Dictionary = conf().get("chunk", {})
	var tilt := float(c.get("tilt", 0.35))
	var n := 0
	for side in [-1.0, 1.0]:
		var plate := slice * 0.92
		plate[axis] = 0.02
		var at := Vector3.ZERO
		at[axis] = side * slice[axis] * 0.5
		var m := _slab("Meat", plate, at, _mat("flesh" if side < 0.0 else "meat"))
		m.rotation = Vector3(randf_range(-tilt, tilt), randf_range(-tilt, tilt), randf_range(-tilt, tilt)) * Vector3(0 if axis == 0 else 1, 0 if axis == 1 else 1, 0 if axis == 2 else 1)
		piece.add_child(m)
		n += 1
	var r := minf(minf(slice.x, slice.y), slice.z) * 0.35
	for i in int(c.get("lumps", 2)):
		var lump := _lump("Meat", r * randf_range(0.6, 1.1), _mat(["meat", "fat"][i % 2]))
		var at := Vector3(randf_range(-0.4, 0.4) * slice.x, randf_range(-0.4, 0.4) * slice.y, randf_range(-0.4, 0.4) * slice.z)
		at[axis] = (1.0 if i % 2 == 0 else -1.0) * slice[axis] * 0.5
		lump.position = at
		piece.add_child(lump)
		n += 1
	for i in int(c.get("bone", 1)):
		var size := Vector3(0.025, 0.025, 0.025)
		size[axis] = slice[axis] * 0.6 + 0.04
		var at := Vector3(randf_range(-0.25, 0.25) * slice.x, randf_range(-0.25, 0.25) * slice.y, randf_range(-0.25, 0.25) * slice.z)
		at[axis] = slice[axis] * 0.25
		var bone := _slab("Meat", size, at, _mat("bone"))
		piece.add_child(bone)
		n += 1
	stats["chunks"] += 1
	return n


## Small bits of paste flung out from `from` at about `speed` m/s (figure.pulp). Each is a
## loose piece like a chunk (seen on this machine only, gone after the figure's debris_time);
## "splash" of them leave a splash of blood where they land. Returns how many.
func paste(from: Vector3, speed: float) -> int:
	var p: Dictionary = conf().get("paste", {})
	var bits := int(p.get("bits", 0))
	var size: Array = p.get("size", [0.03, 0.07])
	var scene := get_tree().current_scene if is_inside_tree() else null
	if scene == null:
		return 0
	for i in bits:
		var r := randf_range(float(size[0]), float(size[1]))
		var piece := RigidBody3D.new()
		piece.name = "Paste"
		piece.mass = float(p.get("mass", 0.3))
		piece.angular_damp = float(p.get("roll_damp", 12.0))      # (a ball rolls on flat ground for good with nothing to slow its spin: pool P27)
		piece.collision_layer = 0
		piece.collision_mask = 1
		var shape := CollisionShape3D.new()
		var sphere := SphereShape3D.new()
		sphere.radius = r * 0.7
		shape.shape = sphere
		piece.add_child(shape)
		piece.add_child(_lump("Meat", r, _mat(["meat", "flesh", "fat", "meat"][i % 4])))
		piece.set_meta("paste", true)
		if i < int(p.get("splash", 0)):
			piece.set_meta("blood", true)
		scene.add_child(piece)
		fig.loose.append(piece)
		piece.global_position = from + Vector3(randf_range(-0.3, 0.3), randf_range(0.4, 1.2), randf_range(-0.3, 0.3))
		var out: Vector3 = (piece.global_position - from).normalized() + Vector3(randf_range(-0.5, 0.5), 0.5, randf_range(-0.5, 0.5))
		piece.linear_velocity = out.normalized() * speed * randf_range(0.5, 1.3)
		piece.angular_velocity = Vector3(randf_range(-10, 10), randf_range(-10, 10), randf_range(-10, 10))
		piece.add_to_group("debris")
		Wreckage.keep(piece, float(fig.def.get("debris_time", 25.0)))
	stats["paste"] += bits
	drawn += 1
	return bits
