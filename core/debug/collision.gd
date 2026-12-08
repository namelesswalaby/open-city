extends Node3D
## Debug overlay 3 (core/debug_menu.gd): collision drawn near the eye, as wire, coloured by the
## surface footsteps and tyres read there (core/footsteps.gd surface_of: the same answer a step
## gets). So a wall you walk through (no wire), an invisible solid (wire round nothing), or a
## pavement that sounds like metal (the wrong colour) shows (items 289 and the playtester's walk
## through a wall). The panel lists the colours with how many shapes of each are drawn.
## Every shape of every body within NEAR metres of the player is drawn (up to MOST bodies), the land
## and other very large shapes too; a body's small shapes more than 3 x NEAR off are left out. Refreshed every EVERY seconds.

const TITLE := "Collision, coloured by surface"
const ORDER := 30
const NEAR := 30.0
const MOST := 400               # bodies, at most
const ROUNDS := 12
const EVERY := 1.0
const Footsteps := preload("res://core/footsteps.gd")

var main: Node
var surfaces: Dictionary = {}    # surface -> shapes drawn of it
var drawn := 0
var _parts: Dictionary = {}      # "body id:shape" -> MeshInstance3D
var _mats: Dictionary = {}       # surface -> material
var _legend: Label
var _t := 0.0


func start(m: Node) -> void:
	main = m
	refresh()


func _process(delta: float) -> void:
	_t -= delta
	if _t <= 0.0:
		_t = EVERY
		refresh()


## A colour for a surface: fixed for the common ones, a hash of the name for the rest.
static func colour_of(surface: String) -> Color:
	match surface:
		"": return Color(1, 0, 1)
		"asphalt": return Color(0.35, 0.35, 0.4)
		"pavement", "concrete", "stone": return Color(0.85, 0.85, 0.8)
		"metal": return Color(0.2, 0.9, 1.0)
		"wood": return Color(0.75, 0.45, 0.15)
		"grass": return Color(0.2, 0.85, 0.2)
		"water": return Color(0.2, 0.4, 1.0)
		"tiles": return Color(0.95, 0.6, 0.8)
	return Color.from_hsv(float(hash(surface) % 1000) / 1000.0, 0.8, 1.0)


func _mat(surface: String) -> StandardMaterial3D:
	if not _mats.has(surface):
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = colour_of(surface)
		mat.render_priority = 9
		_mats[surface] = mat
	return _mats[surface]


func _eye() -> Vector3:
	var p = main.local_player() if main.has_method("local_player") else null
	if p:
		return (p as Node3D).global_position
	var cam := get_viewport().get_camera_3d()
	return cam.global_position if cam else Vector3.ZERO


func refresh() -> void:
	var space := get_world_3d().direct_space_state
	var eye := _eye()
	var q := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	ball.radius = NEAR
	q.shape = ball
	q.transform = Transform3D(Basis(), eye)
	q.collide_with_areas = false
	# One hit a face for the land: so the bodies are gathered in rounds, each round leaving out the
	# bodies already found, and every shape of each body found is drawn.
	var bodies: Array = []
	var skip: Array[RID] = []
	for _pass in ROUNDS:
		q.exclude = skip
		var hits := space.intersect_shape(q, 64)
		var fresh := 0
		for h: Dictionary in hits:
			var co := h.get("collider") as CollisionObject3D
			if co != null and not bodies.has(co):
				bodies.append(co)
				skip.append(co.get_rid())
				fresh += 1
		if fresh == 0 or bodies.size() >= MOST:
			break
	var keep: Dictionary = {}
	surfaces = {}
	for co: CollisionObject3D in bodies:
		for owner in co.get_shape_owners():
			if co.is_shape_owner_disabled(owner):
				continue
			var xf := co.global_transform * co.shape_owner_get_transform(owner)
			var node = co.shape_owner_get_owner(owner)
			var thing: Node = node if node is Node and (node as Node).get_parent() == co else co
			for i in co.shape_owner_get_shape_count(owner):
				var shape := co.shape_owner_get_shape(owner, i)
				if shape == null:
					continue
				var broad := shape is ConcavePolygonShape3D or shape is HeightMapShape3D or shape is WorldBoundaryShape3D
				if not broad and xf.origin.distance_to(eye) > NEAR * 3.0:
					continue          # (one body may hold an avenue's lamps from end to end)
				var key := "%d:%d:%d" % [co.get_instance_id(), owner, i]
				var surface := Footsteps.surface_of(main, thing, eye if broad else xf.origin)
				surfaces[surface] = int(surfaces.get(surface, 0)) + 1
				keep[key] = true
				var mi: MeshInstance3D = _parts.get(key)
				if mi == null or not is_instance_valid(mi):
					mi = MeshInstance3D.new()
					mi.mesh = shape.get_debug_mesh()
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					add_child(mi)
					_parts[key] = mi
				mi.global_transform = xf
				mi.material_override = _mat(surface)
	for key in _parts.keys():
		if not keep.has(key):
			if is_instance_valid(_parts[key]):
				(_parts[key] as Node).queue_free()
			_parts.erase(key)
	drawn = keep.size()
	if _legend and is_instance_valid(_legend):
		_legend.text = legend()


func legend() -> String:
	var lines: Array = []
	for s in surfaces:
		lines.append("%s: %d" % ["(none)" if s == "" else s, surfaces[s]])
	return "Shapes within %d m: %d\n%s" % [roundi(NEAR), drawn, "  ".join(lines)]


func panel() -> Control:
	_legend = Label.new()
	_legend.autowrap_mode = TextServer.AUTOWRAP_WORD
	_legend.custom_minimum_size.x = 300
	_legend.text = legend()
	return _legend


func report() -> Dictionary:
	return {"drawn": drawn, "surfaces": surfaces.duplicate(), "parts": _parts.size()}
