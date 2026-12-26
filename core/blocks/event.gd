extends Node3D
## In a block scene: what stands under this node is there only while an event is on (or only while it is
## not: a shutter, a tarp). `event` is a file of a mod's events/ folder (core/events.gd). Put away it is
## neither seen nor solid nor running. The host says so for everybody. A piece never appears round
## somebody, nor goes from under them: while a person or a vehicle is in its place it waits for them
## (the host looks; Net.shared["events"]["held"]).

const Events := preload("res://core/events.gd")
const ROOM := 0.35              # metres round its solids that must be clear

@export var event := ""
@export var shown_when := true

var up := true                  # whether it stands there now
var key := ""                   # the same on every machine
var _box := AABB()
static var solid_break := OS.get_cmdline_user_args().has("--event-break=solid")     # made fault: put away, it is still in the way (tools/nw_festival.gd must FAIL)
static var crush_break := OS.get_cmdline_user_args().has("--event-break=crush")     # made fault: it does not look whether somebody is there


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	key = "%s@%d,%d" % [name, roundi(global_position.x * 10.0), roundi(global_position.z * 10.0)]
	add_to_group("event_pieces")
	Net.shared_changed.connect(_told)
	_stand(wanted() != Events.held(key))


## Whether it should stand there, whoever is in the way.
func wanted() -> bool:
	return Events.on(event) == shown_when


func _told(what: String, _value) -> void:
	if what == Events.KEY:
		var now: bool = wanted() != Events.held(key)
		if now != up:
			_stand(now)


func _stand(on: bool) -> void:
	up = on
	visible = on
	for child in get_children():
		child.process_mode = Node.PROCESS_MODE_INHERIT if on or solid_break else Node.PROCESS_MODE_DISABLED
	for cs: CollisionShape3D in find_children("*", "CollisionShape3D", true, false):
		cs.set_deferred("disabled", not on and not solid_break)


## Host: is anybody, or a vehicle, where its solids are (or would be)?
func occupied() -> bool:
	if crush_break:
		return false
	if _box.size == Vector3.ZERO:
		for cs: CollisionShape3D in find_children("*", "CollisionShape3D", true, false):
			if cs.shape != null:
				var its := _within(cs) * _size_of(cs.shape)
				_box = its if _box.size == Vector3.ZERO else _box.merge(its)
	if _box.size == Vector3.ZERO:
		return false                   # nothing solid in it: lights, a banner
	# by place first: people far from every player are not solid
	var back := global_transform.affine_inverse()
	var near := _box.grow(ROOM + 0.3)
	for n in get_tree().get_nodes_in_group("npcs"):
		if near.has_point(back * (n as Node3D).global_position):
			return true
	var shape := BoxShape3D.new()
	shape.size = _box.size + Vector3.ONE * ROOM * 2.0
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.transform = global_transform * Transform3D(Basis(), _box.get_center())
	for hit in get_world_3d().direct_space_state.intersect_shape(q, 64):
		var what: Object = hit["collider"]
		if what is Node and ((what as Node).is_in_group("npcs") or (what as Node).is_in_group("vehicles") or (what as Node).is_in_group("players") or what is CharacterBody3D):
			return true
	return false


## A shape's own box (its debug mesh has none on a server with no screen).
static func _size_of(shape: Shape3D) -> AABB:
	if shape is BoxShape3D:
		return AABB(-shape.size * 0.5, shape.size)
	if shape is CylinderShape3D or shape is CapsuleShape3D:
		return AABB(Vector3(-shape.radius, -shape.height * 0.5, -shape.radius), Vector3(shape.radius * 2.0, shape.height, shape.radius * 2.0))
	if shape is SphereShape3D:
		return AABB(-Vector3.ONE * shape.radius, Vector3.ONE * shape.radius * 2.0)
	var points: PackedVector3Array = shape.get_faces() if shape is ConcavePolygonShape3D else shape.points if shape is ConvexPolygonShape3D else PackedVector3Array()
	if points.is_empty():
		return AABB()
	var box := AABB(points[0], Vector3.ZERO)
	for at in points:
		box = box.expand(at)
	return box


func _within(n: Node3D) -> Transform3D:
	var x := Transform3D.IDENTITY
	var at: Node = n
	while at != self and at is Node3D:
		x = (at as Node3D).transform * x
		at = at.get_parent()
	return x
