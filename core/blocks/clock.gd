extends Node3D
## In a block scene: a working clock face with two hands, read from the hour of the game's day
## (rule base:time_of_day), so every machine shows the same time. Put the node at the face's middle,
## its +z out of the face. `ahead` is how many minutes it runs fast: Tolvermill's church is 4.

@export var radius := 0.5
@export var ahead := 4.0

var _hour_hand: Node3D
var _minute_hand: Node3D
var _look := 0.0


func _ready() -> void:
	var face := MeshInstance3D.new()
	face.name = "Face"
	var disc := CylinderMesh.new()
	disc.top_radius = radius
	disc.bottom_radius = radius
	disc.height = 0.04
	disc.material = _paint(Color("#f4f0e0"))
	face.mesh = disc
	face.rotation.x = PI * 0.5
	add_child(face)
	_hour_hand = _hand("HourHand", radius * 0.55, 0.07, 0.035)
	_minute_hand = _hand("MinuteHand", radius * 0.85, 0.045, 0.05)
	show_time()


func _paint(colour: Color) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = colour
	mat.roughness = 0.8
	return mat


func _hand(called: String, length: float, width: float, out: float) -> Node3D:
	var pivot := Node3D.new()
	pivot.name = called
	pivot.position.z = out
	var mi := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(width, length, 0.015)
	box.material = _paint(Color("#1d1a18"))
	mi.mesh = box
	mi.position.y = length * 0.45
	pivot.add_child(mi)
	add_child(pivot)
	return pivot


## Minutes past twelve that the hands show.
func shown_minutes() -> float:
	return fposmod(float(Rules.get_value("base:time_of_day", 13.0)) * 60.0 + ahead, 720.0)


func show_time() -> void:
	var m := shown_minutes()
	_minute_hand.rotation.z = -TAU * fposmod(m, 60.0) / 60.0
	_hour_hand.rotation.z = -TAU * m / 720.0


func _process(delta: float) -> void:
	_look -= delta
	if _look <= 0.0:
		_look = 1.0
		show_time()
