@tool
extends Node3D
## In a block or station scene (item 352, South Ditch's lift): a lift car that goes up and down a shaft between two
## landings, with a sliding glass door at each landing that is shut (and solid) unless the car stands there. Put the
## node at the bottom landing's floor, in the shaft's middle; the top landing is `travel` metres above it. The shaft,
## its walls and the box at the top are the scene's own models (art/metro_station.py station_lift); this node stands
## the car's model (`car_model`, its zero on its floor's top in its middle) on a moving body it makes solid with
## boxes, and a door's model (`door_model`, its zero at its foot's middle, its width across z) at each landing.
##
## The car keeps a timetable read from the clock, as core/blocks/turn.gd's wheels do, so every copy of the game has it
## at the same height without a word over the network: the trains' clock (core/trains.gd now(), the host's, which a
## guest learns), or this machine's own until that is known. It waits `dwell` seconds at the bottom with its door
## open, rises, waits at the top, comes down. No call buttons yet: you wait for it, as for a train.

## How far the top landing is above the bottom one, metres.
@export var travel := 6.4
## Its speed at the middle of a run is 1.5 times this (it eases in and out), metres a second.
@export var speed := 1.0
## How long it stands at each landing, seconds (its door opens and shuts within this).
@export var dwell := 8.0
## How long a door takes to slide open or shut, seconds.
@export var door_seconds := 1.0
## The car's outside: across (x), high (y), along (z), metres. It is open on its -x side.
@export var car_size := Vector3(2.4, 2.5, 2.6)
## Where the landing doors stand across (x) from the shaft's middle, and how wide and high they are.
@export var door_x := -1.58
@export var door_width := 1.2
@export var door_height := 2.3
@export var car_model: PackedScene
@export var door_model: PackedScene

var car: AnimatableBody3D
## Each landing door: {body, shape, leaf, level (0 bottom, 1 top)}.
var doors: Array = []
## tools/station.gd --station-break=liftdoor: the doors stay open whatever the car does (a walker falls down the shaft).
var doors_stuck_open := false


func _ready() -> void:
	car = AnimatableBody3D.new()
	car.name = "Car"
	add_child(car)
	if car_model != null:
		car.add_child(car_model.instantiate())
	var w := car_size.x
	var h := car_size.y
	var l := car_size.z
	_box(car, Vector3(0, -0.06, 0), Vector3(w, 0.12, l))                        # the floor
	_box(car, Vector3(w * 0.5 - 0.03, h * 0.5, 0), Vector3(0.06, h, l))         # the back (+x)
	_box(car, Vector3(0, h * 0.5, -l * 0.5 + 0.03), Vector3(w, h, 0.06))        # the sides
	_box(car, Vector3(0, h * 0.5, l * 0.5 - 0.03), Vector3(w, h, 0.06))
	_box(car, Vector3(0, h - 0.04, 0), Vector3(w, 0.08, l))                     # the roof
	for level in 2:
		var body := StaticBody3D.new()
		body.name = "Door%d" % level
		body.position = Vector3(door_x, travel * level, 0)
		add_child(body)
		var shape := _box(body, Vector3(0, door_height * 0.5, 0), Vector3(0.1, door_height, door_width))
		var leaf: Node3D = door_model.instantiate() if door_model != null else Node3D.new()
		body.add_child(leaf)
		doors.append({"body": body, "shape": shape, "leaf": leaf, "level": level})
	_place(now())


func _box(parent: Node3D, at: Vector3, size: Vector3) -> CollisionShape3D:
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = size
	cs.shape = bx
	cs.position = at
	parent.add_child(cs)
	return cs


## The clock the timetable is read from: the trains' (the host's, shared) once known, else this machine's.
func now() -> float:
	if not Engine.is_editor_hint() and is_inside_tree():
		var main: Node = get_tree().root.get_node_or_null("Main")
		var trains: Node = main.get("trains") if main != null else null
		if trains != null and trains.has_method("clock_known") and trains.clock_known():
			return float(trains.now())
	return Time.get_ticks_usec() / 1000000.0


func move_seconds() -> float:
	return travel / maxf(speed, 0.01)


func cycle() -> float:
	return 2.0 * (dwell + move_seconds())


## The car's floor over the bottom landing at clock time t, metres.
func height_at(t: float) -> float:
	var p := fposmod(t, cycle())
	var mv := move_seconds()
	if p < dwell:
		return 0.0
	p -= dwell
	if p < mv:
		return travel * smoothstep(0.0, 1.0, p / mv)
	p -= mv
	if p < dwell:
		return travel
	p -= dwell
	return travel * (1.0 - smoothstep(0.0, 1.0, p / mv))


## How open the door at a landing (0 bottom, 1 top) is at clock time t: 0 shut to 1 open.
func open_at(t: float, level: int) -> float:
	var p := fposmod(t, cycle()) - (0.0 if level == 0 else dwell + move_seconds())
	if p < 0.0 or p > dwell:
		return 0.0
	return clampf(minf(p, dwell - p) / maxf(door_seconds, 0.01), 0.0, 1.0)


## Seconds from clock time t until the door at a landing is next fully open (0 if it is now).
func until_open(t: float, level: int) -> float:
	var step := 0.1
	var waited := 0.0
	while waited < cycle() + 1.0:
		if open_at(t + waited, level) >= 1.0:
			return waited
		waited += step
	return INF


func _physics_process(_delta: float) -> void:
	_place(now())


func _place(t: float) -> void:
	if car == null:
		return
	car.position = Vector3(0, height_at(t), 0)
	for d: Dictionary in doors:
		var open := 1.0 if doors_stuck_open else open_at(t, int(d["level"]))
		(d["leaf"] as Node3D).position = Vector3(0, 0, door_width * 1.05 * open)
		(d["shape"] as CollisionShape3D).disabled = open > 0.5
