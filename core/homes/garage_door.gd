extends Node3D
## In a home's scene: a garage's wide door, a roller that rolls up as a car comes to it (the PC's
## item 316: "its wide door opening as you drive up"). Optional. Shut, its box (`size`, round this
## node) is solid and drawn; it rolls up into a drum at its head when a vehicle is within `reach` of
## this node, or a body on foot within `foot`, and rolls down again `stay` seconds after the last one
## has gone. Every machine runs it from what it sees (the cars and the bodies are the host's, sent to
## all), so a guest's own car meets the same door as the host's view of it.
##
## A home's lock holds it too (core/home.gd): while the home's door is locked it opens only for the
## owner (driving, or on foot), so a locked home cannot be come into through its garage.

## The door's box: width, height and depth, round this node's place.
@export var size := Vector3(6.0, 2.5, 0.12)
## Metres from the leaf (across its width, either side) at which a vehicle opens it.
@export var reach := 9.0
## Metres from the leaf (across its width, either side) at which a body on foot opens it.
@export var foot := 2.5
## Seconds it stays up after the last one has gone.
@export var stay := 3.0
## Seconds it takes to roll up (or down).
@export var roll := 1.6
## Its colour.
@export var color := Color(0.86, 0.85, 0.8)

var open := 0.0                  # 0 shut, 1 rolled up (read by the checks)
var _want_until := 0.0
var _body: StaticBody3D
var _shape: CollisionShape3D
var _box: BoxShape3D
var _mesh: MeshInstance3D
var _bm: BoxMesh
var _main: Node
var _home: Node3D
var _look_in := 0.0
const LOOK_EVERY := 0.2
const DRUM := 0.3                # the rolled-up drum's height


func _ready() -> void:
	_body = StaticBody3D.new()
	_body.name = "GarageLeaf"
	_shape = CollisionShape3D.new()
	_box = BoxShape3D.new()
	_shape.shape = _box
	_body.add_child(_shape)
	_mesh = MeshInstance3D.new()
	_bm = BoxMesh.new()
	_mesh.mesh = _bm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.6
	_mesh.material_override = mat
	_body.add_child(_mesh)
	add_child(_body)
	_roll_to(0.0)
	var n: Node = self
	while n != null and n.get_parent() != null:
		if n.get_parent().get("homes") != null:
			_main = n.get_parent()
			_home = n as Node3D
			break
		n = n.get_parent()


func _roll_to(t: float) -> void:
	preload("res://core/foley.gd").door(self, open, t, "garage")      # its sound as it starts to roll up and as it comes down shut (card S01)
	open = t
	var h := lerpf(size.y, DRUM, t)
	_box.size = Vector3(size.x, h, size.z)
	_bm.size = Vector3(size.x, h, size.z + 0.04 * t)
	_body.position = Vector3(0, size.y * 0.5 - h * 0.5, 0)


## Who may open it: anybody while the home is free or open; only its owner while it is locked.
func _allowed(peer: int) -> bool:
	if _main == null or _main.homes == null:
		return true
	var homes: Node = _main.homes
	for pid in homes.places:
		if homes.places[pid].get("node") == _home:
			if not homes.is_locked(pid):
				return true
			return peer > 0 and homes.state_of(pid) == peer
	return true


## Whether a point is within `d` metres of the door's leaf, level, on either side: measured to the
## nearest point across its width, not to its middle (item 345: "won't open for player on foot while
## inside"; standing at one side of the 6.6 m door, or with a kept car between, was over 2.5 m from
## the middle). A point well above or below the opening does not count.
func near_leaf(p: Vector3, d: float) -> bool:
	var l := to_local(p)
	if l.y < -size.y * 0.5 - 1.0 or l.y > size.y * 0.5 + 1.0:
		return false
	var dx := maxf(absf(l.x) - size.x * 0.5, 0.0)
	return dx * dx + l.z * l.z < d * d


func wanted() -> bool:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v is Node3D and near_leaf((v as Node3D).global_position, reach):
			var d := int(v.get("driver_id")) if v.get("driver_id") != null else 0
			if d > 0 and _allowed(d):
				return true          # (only a driven car: a car kept in the garage, empty, must not hold it up)
	if _main != null and _main.get("players") != null:
		for b in _main.players.get_children():
			if b is Node3D and b.get("vehicle") == null and near_leaf((b as Node3D).global_position, foot):
				if _allowed(int(b.get("peer_id")) if b.get("peer_id") != null else 0):
					return true
	return false


func _physics_process(delta: float) -> void:
	_look_in -= delta
	var now := Time.get_ticks_msec() / 1000.0
	if _look_in <= 0.0:
		_look_in = LOOK_EVERY
		if wanted():
			_want_until = now + stay
	var target := 1.0 if now < _want_until else 0.0
	if open != target:
		_roll_to(move_toward(open, target, delta / maxf(roll, 0.05)))
