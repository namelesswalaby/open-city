extends Node3D
## In a home's scene: the front door's leaf, which swings open as somebody who may come in walks up to
## it (the PC's item 336; walaby, 2026-12-08: "the front door doesnt work"). Optional. Drawn only: what
## stops a body is the home's lock, door.gd's box (core/home.gd), and while a home has a leaf that box is
## not drawn, the leaf shows the door shut. This node is the hinge; the leaf runs along its +x, `size`
## long, and turns `swing` degrees about its y to open (positive: in, towards -z of this node).
##
## Who opens it: anybody on foot within `reach` of the doorway's middle while the home is free or open;
## only its owner while it is locked (as core/homes/garage_door.gd). Every machine runs it from what it
## sees, so a guest sees the door open for the host's body and for its own.

## The leaf: width, height, thickness.
@export var size := Vector3(1.26, 2.18, 0.06)
## Degrees it turns to open.
@export var swing := 95.0
## Metres from the doorway's middle at which a body opens it.
@export var reach := 1.8
## Seconds it stays open after the last one has gone.
@export var stay := 2.0
## Seconds it takes to swing open (or shut).
@export var turn := 0.5
## Its colour.
@export var color := Color(0.18, 0.35, 0.26)

var open := 0.0                  # 0 shut, 1 open (read by the checks)
var _want_until := 0.0
var _leaf: MeshInstance3D
var _main: Node
var _home: Node3D
var _look_in := 0.0
var _base := Transform3D.IDENTITY   # the hinge's place, shut
const LOOK_EVERY := 0.15


func _ready() -> void:
	_base = transform
	_leaf = MeshInstance3D.new()
	_leaf.name = "Leaf"
	var bm := BoxMesh.new()
	bm.size = size
	_leaf.mesh = bm
	_leaf.position = Vector3(size.x * 0.5, size.y * 0.5, 0)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.55
	_leaf.material_override = mat
	var knob := MeshInstance3D.new()
	var km := BoxMesh.new()
	km.size = Vector3(0.06, 0.06, size.z + 0.12)
	knob.mesh = km
	knob.position = Vector3(size.x * 0.4, -0.1, 0)
	var brass := StandardMaterial3D.new()
	brass.albedo_color = Color(0.78, 0.62, 0.3)
	brass.metallic = 0.8
	brass.roughness = 0.35
	knob.material_override = brass
	_leaf.add_child(knob)
	add_child(_leaf)
	var n: Node = self
	while n != null and n.get_parent() != null:
		if n.get_parent().get("homes") != null:
			_main = n.get_parent()
			_home = n as Node3D
			break
		n = n.get_parent()


## The doorway's middle, where a body is measured from.
func middle() -> Vector3:
	var p := get_parent() as Node3D
	var at := _base * Vector3(size.x * 0.5, 1.0, 0)
	return p.global_transform * at if p != null else at


## Who may open it: anybody while the home is free or open; only its owner while it is locked.
func _allowed(peer: int) -> bool:
	if _main == null or _main.get("homes") == null:
		return true
	var homes: Node = _main.homes
	for pid in homes.places:
		if homes.places[pid].get("node") == _home:
			if not homes.is_locked(pid):
				return true
			return peer > 0 and homes.state_of(pid) == peer
	return true


func wanted() -> bool:
	if _main == null or _main.get("players") == null:
		return false
	var here := middle()
	for b in _main.players.get_children():
		if b is Node3D and b.get("vehicle") == null and (b as Node3D).global_position.distance_to(here) < reach:
			if _allowed(int(b.get("peer_id")) if b.get("peer_id") != null else 0):
				return true
			preload("res://core/foley.gd").locked(self, b)      # locked to them: they try it, and the handle rattles (card S01)
	return false


func set_open(t: float) -> void:
	preload("res://core/foley.gd").door(self, open, clampf(t, 0.0, 1.0), "front")      # its sound as it starts to open and as it shuts (card S01)
	open = clampf(t, 0.0, 1.0)
	transform = _base * Transform3D(Basis(Vector3.UP, deg_to_rad(swing * open)), Vector3.ZERO)


func _physics_process(delta: float) -> void:
	_look_in -= delta
	var now := Time.get_ticks_msec() / 1000.0
	if _look_in <= 0.0:
		_look_in = LOOK_EVERY
		if wanted():
			_want_until = now + stay
	var target := 1.0 if now < _want_until else 0.0
	if open != target:
		set_open(move_toward(open, target, delta / maxf(turn, 0.05)))
