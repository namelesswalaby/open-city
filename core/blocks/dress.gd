@tool
extends Node3D
## What grows and lies on a block's stand-in banks (core/blocks/banks.gd), for one place: trees
## along the banks, reeds at the water's edge, boulders and flat stone ledges in the creek below
## a dam (DEVLOG, Windows 75). It reads the banks' own shape, not the city's ground, because the
## city does not know the banks (Windows 73's ask), so everything stands on what is drawn.
## Every place comes from the numbers below and `seed_no`, the same on every machine; change
## them in the inspector and the editor puts everything again.
##
## Measured in the banks' frame (this node is their sibling, untransformed): x across the
## creek, z along it (the water flows to +z), y up.

## The banks this dresses.
@export var banks_path := NodePath("../Banks")
@export var seed_no := 75
## The water's level: `pool` upstream of `dam_z`, `creek` below it.
@export var pool := 2.62
@export var creek := 0.3
@export var dam_z := -1.0
## Rectangles (x0, x1, z0, z1, four numbers each) where nothing is put: a bridge, a mill and
## its street, the falls' foam, the open channel.
@export var clear := PackedFloat32Array()
## What is put, each a Dictionary:
##   "name":   the group's node name ("Trees", "Reeds", ...), read by the checks.
##   "on":     "bank"  on the banks' top, "band" metres in from the toe: [d0, d1];
##             "edge"  at the water's edge, "band" from the toe (below 0 is in the water),
##                     standing at the water's level or the bank, whichever is higher;
##             "bed"   in the creek, x between "x" [x0, x1], its top at "top" [t0, t1].
##   "z":      [z0, z1] along the creek; "side": "west", "east" or "both"; "count"; "gap"
##             (no two closer, metres; they also keep `gap` off everything put before them).
##   "models": paths of models (each a copy batched as core/batch.gd does), or "street": the
##             names of street files (mods/base/street/<name>.json: its model, tints and solid).
##   "tinted": material roles that take "tints" (picked per copy).
##   "height": [h0, h1] metres tall (trees, reeds); "scale": [s0, s1] (models as built).
##   "sink":   how much of a model's height goes down under its foot (a boulder in the water).
##   "lean":   degrees toward the water for those within "lean_band" metres of the toe.
##   "trunk":  true for a solid trunk as the city's trees have (core/square.gd).
##   "slab":   true for a flat stone slab instead of a model: "size" [w0, w1, l0, l1] metres,
##             "colour" (sRGB) and "colours" to vary it; solid, its foot at "foot".
@export var kinds: Array = []

const Batch := preload("res://core/batch.gd")
const BODY := "DressBody"

static var _meshes := {}

## A slab is put only where its whole turned footprint is clear, not its middle alone (item 36:
## a ledge up to 8 x 5 m reached 4.7 m from its middle into the open channel and the falls' foam).
## False brings the old fault back, for `--millplace-ledgecentre` to show its check can fail.
var footprint_check := true


func _ready() -> void:
	build()


func build() -> void:
	for c in get_children():
		remove_child(c)
		c.free()
	var banks := get_node_or_null(banks_path)
	if banks == null or not banks.has_method("height_at"):
		return
	var body := StaticBody3D.new()
	body.name = BODY
	add_child(body)
	var taken: Array = []                    # [x, z, gap] of everything put so far
	for ki in kinds.size():
		var k: Dictionary = kinds[ki]
		var rng := RandomNumberGenerator.new()
		rng.seed = hash([seed_no, ki, str(k.get("name", ""))])
		var spots := _spots(k, banks, rng, taken)
		var group := Node3D.new()
		group.name = str(k.get("name", "Kind%d" % ki))
		add_child(group)
		group.set_meta("count", spots.size())
		group.set_meta("on", str(k.get("on", "bank")))
		var feet := PackedVector3Array()
		var tops := PackedFloat32Array()
		for s in spots:
			feet.append(s["foot"])
			tops.append(s.get("top", s["foot"].y))
		group.set_meta("feet", feet)
		group.set_meta("tops", tops)
		if bool(k.get("slab", false)):
			_slabs(group, body, spots, k, rng)
		else:
			_models(group, body, spots, k, rng)


## The places for one kind: [{foot, turn, ...}], found by trying random points and keeping
## those that fall on the right ground, outside `clear` and clear of what is put already.
func _spots(k: Dictionary, banks: Node, rng: RandomNumberGenerator, taken: Array) -> Array:
	var on := str(k.get("on", "bank"))
	var side := str(k.get("side", "both"))
	var count := int(k.get("count", 0))
	var gap := float(k.get("gap", 3.0))
	var zr: Array = k.get("z", [-100.0, 40.0])
	var band: Array = k.get("band", [4.0, 20.0])
	var slab := bool(k.get("slab", false))
	var size: Array = k.get("size", [3.0, 8.0, 2.0, 5.0])
	var out: Array = []
	var tries := 0
	while out.size() < count and tries < count * 60:
		tries += 1
		var z := rng.randf_range(float(zr[0]), float(zr[1]))
		var tw: float = banks._toe(banks.toe_west, z)
		var te: float = banks._toe(banks.toe_east, z)
		var x: float
		var west := true
		var d := 0.0
		if on == "bed":
			var xr: Array = k.get("x", [tw, te])
			x = rng.randf_range(maxf(float(xr[0]), tw + 1.0), minf(float(xr[1]), te - 1.0))
		else:
			west = side == "west" or (side == "both" and rng.randf() < 0.5)
			d = rng.randf_range(float(band[0]), float(band[1]))
			x = (tw - d) if west else (te + d)
		var spot := {"turn": rng.randf() * TAU, "west": west, "d": d}
		var keep := gap                          # how far later kinds keep off this one's middle
		if slab:
			# A slab's size and turn are drawn here, so its whole footprint is judged.
			var wl := Vector2(rng.randf_range(float(size[0]), float(size[1])), rng.randf_range(float(size[2]), float(size[3])))
			spot["size"] = wl
			spot["corners"] = _footprint(x, z, wl, spot["turn"])
			if footprint_check:
				if _cleared_poly(spot["corners"]):
					continue
				keep = maxf(gap, wl.length())    # twice the half-diagonal: a boulder keeps off its edge
		if _cleared(x, z) or _near(taken, x, z, gap):
			continue
		var ground: float = banks.height_at(x, z)
		var water := pool if z < dam_z else creek
		match on:
			"bank":
				if ground < water + 1.0:
					continue            # not on the top: the face, a cut, a sunk end
				spot["foot"] = Vector3(x, ground, z)
			"edge":
				if ground > water + 1.2:
					continue            # up on the bank, not by the water
				spot["foot"] = Vector3(x, maxf(ground, water) - 0.05, z)
			_:
				if ground > water:
					continue            # the banks' own ground: the creek's edge
				var tr: Array = k.get("top", [0.1, 0.6])
				spot["top"] = rng.randf_range(float(tr[0]), float(tr[1]))
				spot["foot"] = Vector3(x, spot["top"], z)
		taken.append([x, z, keep])
		out.append(spot)
	return out


## The four corners (x, z) of a w x l rectangle round (x, z), turned by `turn` about y as a
## Basis(Vector3.UP, turn) turns it.
static func _footprint(x: float, z: float, wl: Vector2, turn: float) -> PackedVector2Array:
	var b := Basis(Vector3.UP, turn)
	var out := PackedVector2Array()
	for c in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var p := b * Vector3(c.x * wl.x * 0.5, 0.0, c.y * wl.y * 0.5)
		out.append(Vector2(x + p.x, z + p.z))
	return out


## True when a footprint touches any rectangle of `clear`.
func _cleared_poly(poly: PackedVector2Array) -> bool:
	for i in range(0, clear.size() - 3, 4):
		var r := PackedVector2Array([Vector2(clear[i], clear[i + 2]), Vector2(clear[i + 1], clear[i + 2]),
			Vector2(clear[i + 1], clear[i + 3]), Vector2(clear[i], clear[i + 3])])
		if not Geometry2D.intersect_polygons(poly, r).is_empty():
			return true
	return false


func _cleared(x: float, z: float) -> bool:
	for i in range(0, clear.size() - 3, 4):
		if x >= clear[i] and x <= clear[i + 1] and z >= clear[i + 2] and z <= clear[i + 3]:
			return true
	return false


func _near(taken: Array, x: float, z: float, gap: float) -> bool:
	for t in taken:
		var g := maxf(gap, float(t[2])) * 0.5 + minf(gap, float(t[2])) * 0.5
		if Vector2(x - t[0], z - t[1]).length() < g:
			return true
	return false


## Models, batched one draw per model; trunks and rocks solid in the shared body.
func _models(group: Node3D, body: StaticBody3D, spots: Array, k: Dictionary, rng: RandomNumberGenerator) -> void:
	var sources: Array = []                  # [{path, tinted, tints, solid}]
	for p in k.get("models", []):
		sources.append({"path": str(p), "tinted": k.get("tinted", []), "tints": k.get("tints", []), "solid": []})
	for n in k.get("street", []):
		var f := "res://mods/base/street/%s.json" % n
		var j = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
		if j is Dictionary:
			sources.append({"path": "res://mods/base/" + str(j.get("model", "")), "tinted": j.get("tinted", []),
				"tints": k.get("tints", j.get("tints", [])), "solid": j.get("solid", [])})
	if sources.is_empty():
		return
	var batches: Array = []
	for s in sources:
		batches.append([[], []])
	var hr: Array = k.get("height", [])
	var sr: Array = k.get("scale", [1.0, 1.0])
	var lean := deg_to_rad(float(k.get("lean", 0.0)))
	var lean_band := float(k.get("lean_band", 0.0))
	for n in spots.size():
		var si := n % sources.size()
		var src: Dictionary = sources[si]
		var mesh := _mesh(src["path"], src["tinted"])
		if mesh == null:
			continue
		var foot: Vector3 = spots[n]["foot"]
		var grow: float
		if hr.size() == 2:
			grow = rng.randf_range(float(hr[0]), float(hr[1])) / maxf(0.1, mesh.get_aabb().end.y)
		else:
			grow = rng.randf_range(float(sr[0]), float(sr[1]))
		var basis := Basis(Vector3.UP, spots[n]["turn"]).scaled(Vector3(grow, grow, grow))
		if lean > 0.0 and spots[n]["d"] < lean_band:
			var tilt := lean * rng.randf_range(0.5, 1.0)
			basis = Basis(Vector3.BACK, -tilt if spots[n]["west"] else tilt) * basis
		foot.y -= mesh.get_aabb().end.y * grow * float(k.get("sink", 0.0))   # a rock half under the water
		var t := Transform3D(basis, foot)
		batches[si][0].append(t)
		var tints: Array = src["tints"]
		batches[si][1].append(Color.from_string(str(tints[rng.randi() % tints.size()]), Color.WHITE) if not tints.is_empty() else Color.WHITE)
		if bool(k.get("trunk", false)):
			var h: float = mesh.get_aabb().end.y * grow
			var cs := CollisionShape3D.new()
			var bs := BoxShape3D.new()
			bs.size = Vector3(0.4, h * 0.42 + 0.6, 0.4)
			cs.shape = bs
			cs.transform = Transform3D(basis.orthonormalized(), foot) * Transform3D(Basis(), Vector3.UP * (h * 0.21 - 0.3))
			body.add_child(cs)
		for box in src["solid"]:
			var cs := CollisionShape3D.new()
			var bs := BoxShape3D.new()
			bs.size = Vector3(box["size"][0], box["size"][1], box["size"][2]) * grow
			cs.shape = bs
			cs.transform = t.orthonormalized() * Transform3D(Basis(), Vector3(box["pos"][0], box["pos"][1], box["pos"][2]) * grow)
			body.add_child(cs)
	for i in sources.size():
		if batches[i][0].is_empty():
			continue
		var mmi := Batch.many(_mesh(sources[i]["path"], sources[i]["tinted"]), batches[i][0], batches[i][1])
		mmi.name = "Kind%d" % i
		group.add_child(mmi)


## Flat stone slabs (sandstone ledges): one draw, each solid, from its top down to "foot".
func _slabs(group: Node3D, body: StaticBody3D, spots: Array, k: Dictionary, rng: RandomNumberGenerator) -> void:
	var foot := float(k.get("foot", -4.0))
	var colours: Array = k.get("colours", [k.get("colour", "#b09a78")])
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var box := BoxMesh.new()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.9
	box.material = mat
	mm.mesh = box
	mm.instance_count = spots.size()
	for n in spots.size():
		var top: float = spots[n]["top"]
		var wl: Vector2 = spots[n]["size"]
		var s := Vector3(wl.x, top - foot, wl.y)
		var turn := Basis(Vector3.UP, spots[n]["turn"])
		var at := Vector3(spots[n]["foot"].x, (top + foot) * 0.5, spots[n]["foot"].z)
		mm.set_instance_transform(n, Transform3D(turn * Basis.from_scale(s), at))     # sized in its own frame, then turned, as its solid is (item 72: turn.scaled(s) sized it along the set's axes, so a turned slab was drawn skewed off its box: drawn where it was not solid, solid where not drawn)
		mm.set_instance_color(n, Color.from_string(str(colours[rng.randi() % colours.size()]), Color.TAN).srgb_to_linear())
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = s
		cs.shape = bs
		cs.name = "Ledge%d" % n                  # read by --millplace: each slab's whole footprint
		cs.transform = Transform3D(turn, at)
		body.add_child(cs)
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "Slabs"
	mmi.multimesh = mm
	group.add_child(mmi)


func _mesh(path: String, tinted: Array) -> ArrayMesh:
	var key := path + "|" + ",".join(tinted)
	if not _meshes.has(key):
		var ps = load(path) if ResourceLoader.exists(path) else null
		var root: Node3D = ps.instantiate() if ps is PackedScene else null
		_meshes[key] = Batch.flatten(root, {"tinted": tinted}) if root != null else null
		if root != null:
			root.free()
		elif not Engine.is_editor_hint():
			push_warning("Dress: model '%s' not found." % path)
	return _meshes[key]
