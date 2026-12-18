extends Node3D
## Puts parts of The Branches' sign set (mods/base/models/branches_signs.glb, art/branches_signs.py) on
## their walls. Each part's origin is the middle of its back face and it faces +Z; `places` maps a part's
## name to where its back face sits, in this node's space (West 1's court metres): position, and the
## turn about Y in degrees that points its face into the room. Item 577.
@export var model := "res://mods/base/models/branches_signs.glb"
@export var places: Array[Dictionary] = []
## Decoration along the way, in the sign set's colours. Each entry has a "kind":
## "planter" (at, a potted tree), "inlay" (points, a brass line set in the floor),
## "banner" (at, turn: a cloth hung from the ceiling, its top at `at`).
@export var decor: Array[Dictionary] = []
const GREEN := Color("254a43")
const IVORY := Color("ffebbd")
const BRASS := Color("bd944c")
const LEAF := Color("3f6b3a")
const LEAF_LIGHT := Color("5b8a4c")


func _material(c: Color, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.metallic = metal
	m.roughness = 0.6 if metal > 0.0 else 0.9
	return m


func _piece(mesh: Mesh, c: Color, at: Vector3, metal := 0.0) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = _material(c, metal)
	m.position = at
	return m


func _planter(at: Vector3) -> Node3D:
	# A square brass-rimmed box, about 1 m, and a low-poly tree 2.5 m tall.
	var n := Node3D.new()
	n.position = at
	var box := BoxMesh.new()
	box.size = Vector3(1.0, 0.7, 1.0)
	n.add_child(_piece(box, GREEN, Vector3(0, 0.35, 0)))
	var rim := BoxMesh.new()
	rim.size = Vector3(1.06, 0.06, 1.06)
	n.add_child(_piece(rim, BRASS, Vector3(0, 0.71, 0), 0.6))
	var trunk := CylinderMesh.new()
	trunk.top_radius = 0.05
	trunk.bottom_radius = 0.07
	trunk.height = 1.0
	trunk.radial_segments = 6
	n.add_child(_piece(trunk, Color("5a3b26"), Vector3(0, 1.2, 0)))
	for i in 5:
		var crown := SphereMesh.new()
		var r := 0.45 - i * 0.05
		crown.radius = r
		crown.height = r * 1.6
		crown.radial_segments = 6
		crown.rings = 3
		var a := i * 2.4
		var off := Vector3(cos(a), 0, sin(a)) * (0.0 if i == 0 else 0.28)
		n.add_child(_piece(crown, LEAF if i % 2 == 0 else LEAF_LIGHT, Vector3(0, 1.85 + i * 0.12, 0) + off))
	return n


func _inlay(points: Array) -> Node3D:
	# A 10 cm brass strip, 4 mm proud of the floor, through each corner.
	var n := Node3D.new()
	for i in points.size() - 1:
		var a: Vector3 = points[i]
		var b: Vector3 = points[i + 1]
		var strip := BoxMesh.new()
		strip.size = Vector3(0.1, 0.008, a.distance_to(b) + 0.1)
		var piece := _piece(strip, BRASS, (a + b) * 0.5 + Vector3.UP * 0.004, 0.6)
		piece.basis = Basis(Vector3.UP, atan2(b.x - a.x, b.z - a.z))
		n.add_child(piece)
	return n


func _banner(at: Vector3, turn: float) -> Node3D:
	# A green cloth 0.9 m wide and 1.4 m long on a brass rod, a leaf in ivory.
	var n := Node3D.new()
	n.position = at
	n.basis = Basis(Vector3.UP, deg_to_rad(turn))
	var rod := BoxMesh.new()
	rod.size = Vector3(1.05, 0.04, 0.04)
	n.add_child(_piece(rod, BRASS, Vector3(0, -0.06, 0), 0.6))
	var cloth := BoxMesh.new()
	cloth.size = Vector3(0.9, 1.4, 0.02)
	n.add_child(_piece(cloth, GREEN, Vector3(0, -0.78, 0)))
	var band := BoxMesh.new()
	band.size = Vector3(0.9, 0.06, 0.024)
	n.add_child(_piece(band, BRASS, Vector3(0, -1.42, 0), 0.6))
	var leaf := PrismMesh.new()
	leaf.size = Vector3(0.36, 0.5, 0.026)
	n.add_child(_piece(leaf, IVORY, Vector3(0, -0.72, 0)))
	var stem := BoxMesh.new()
	stem.size = Vector3(0.03, 0.22, 0.026)
	n.add_child(_piece(stem, IVORY, Vector3(0, -1.05, 0)))
	for k in [-1, 1]:
		var wire := BoxMesh.new()
		wire.size = Vector3(0.008, 0.3, 0.008)
		n.add_child(_piece(wire, BRASS, Vector3(0.45 * k, 0.1, 0), 0.6))
	return n


func _ready() -> void:
	for item in decor:
		match str(item.get("kind", "")):
			"planter":
				add_child(_planter(item.get("at", Vector3.ZERO)))
			"inlay":
				add_child(_inlay(item.get("points", [])))
			"banner":
				add_child(_banner(item.get("at", Vector3.ZERO), float(item.get("turn", 0.0))))
	var scene: PackedScene = load(model)
	if scene == null:
		return
	var source := scene.instantiate()
	for place in places:
		var part := source.find_child(str(place.get("part", "")), true, false)
		if part == null:
			push_warning("branches_signage: no part %s" % place.get("part", ""))
			continue
		var copy: Node3D = part.duplicate()
		copy.name = str(place.get("name", place.part))
		copy.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(float(place.get("turn", 0.0)))), place.get("at", Vector3.ZERO))
		add_child(copy)
	source.free()
