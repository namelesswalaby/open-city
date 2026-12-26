extends Node3D
## In a block scene: a few small solid things built from data, for what has no model of its own
## (a boat ramp, an arch, posts, a shop counter with its sacks). Put the node where the cluster
## stands: every place below is in the node's own frame, and the node stands on the land, so keep a
## cluster small.

## Boxes: each {"size": [x, y, z], "at": [x, y, z], "color": "#rrggbb", "yaw": deg, "pitch": deg,
## "solid": true, "name": ""}. "at" is the box's middle.
@export var boxes: Array = []
## Models: each {"model": "res://...glb", "at": [x, y, z], "yaw": deg, "hide": ["Gate"],
## "solid": [x, y, z] (a box that size, standing on "at"), "name": ""}.
@export var models: Array = []
## A thing to ask, offered on the use key (core/offers.gd): {"label": "...", "at": [x, y, z],
## "answer": "..."} ({} for none). The answer is shown over the place for a few seconds.
@export var offer: Dictionary = {}

const REACH := 2.6
const SHOWN := 5.0

var _answer: Label3D
var _left := 0.0


func _ready() -> void:
	for b: Dictionary in boxes:
		_box(b)
	for m: Dictionary in models:
		_model(m)
	if not offer.is_empty() and not Engine.is_editor_hint():
		add_to_group("offer_providers")
	set_process(false)


func _v(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


func _solid(size: Vector3, at: Transform3D, called: String) -> void:
	var body := StaticBody3D.new()
	body.name = (called if called != "" else "Box") + "Body"
	var cs := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	cs.shape = shape
	body.add_child(cs)
	body.transform = at
	add_child(body, true)


func _box(b: Dictionary) -> void:
	var size := _v(b["size"])
	var turn := Basis.from_euler(Vector3(deg_to_rad(float(b.get("pitch", 0.0))), deg_to_rad(float(b.get("yaw", 0.0))), 0.0))
	var at := Transform3D(turn, _v(b["at"]))
	var mesh := BoxMesh.new()
	mesh.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color.from_string(str(b.get("color", "#888888")), Color.GRAY)
	mat.roughness = 0.9
	mesh.material = mat
	var mi := MeshInstance3D.new()
	if str(b.get("name", "")) != "":
		mi.name = str(b["name"])
	mi.mesh = mesh
	mi.transform = at
	add_child(mi, true)
	if bool(b.get("solid", true)):
		_solid(size, at, str(b.get("name", "")))


func _model(m: Dictionary) -> void:
	var path := str(m["model"])
	var scene = load(path) if ResourceLoader.exists(path) else null
	if not scene is PackedScene:
		push_warning("Bits: no model %s." % path)
		return
	var node: Node3D = scene.instantiate()
	if str(m.get("name", "")) != "":
		node.name = str(m["name"])
	var at := Transform3D(Basis(Vector3.UP, deg_to_rad(float(m.get("yaw", 0.0)))), _v(m["at"]))
	node.transform = at
	for hidden in m.get("hide", []):
		var part := node.find_child(str(hidden), true, false)
		if part != null:
			part.get_parent().remove_child(part)
			part.free()
	add_child(node, true)
	if m.has("solid"):
		var size := _v(m["solid"])
		_solid(size, at.translated(Vector3(0, size.y * 0.5, 0)), str(m.get("name", "")))


func offers_for(player: Node3D) -> Array:
	var at := to_global(_v(offer["at"]))
	if player.global_position.distance_to(at) > REACH:
		return []
	return [{"verb": "ask", "label": str(offer["label"]), "at": at, "thing": self, "do": _ask}]


## Only this player hears it: nothing changes in the world, so nothing is sent.
func _ask() -> void:
	if _answer == null:
		_answer = Label3D.new()
		_answer.name = "Answer"
		_answer.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_answer.pixel_size = 0.004
		_answer.font_size = 40
		_answer.position = _v(offer["at"]) + Vector3(0, 1.3, 0)
		add_child(_answer)
	_answer.text = str(offer["answer"])
	_answer.show()
	_left = SHOWN
	set_process(true)


func _process(delta: float) -> void:
	_left -= delta
	if _left <= 0.0:
		_answer.hide()
		set_process(false)
