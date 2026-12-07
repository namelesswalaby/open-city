extends Node3D
## In a block or home scene: lights that are on while the street lamps are (core/daylight.gd's
## `lamps`, set by core/main.gd from the hour and the weather), and off by day. Put Light3D nodes
## and the lamp's own mesh (MeshInstance3D) under a Node3D with this script: the lights are shown
## and the meshes glow `glow` while the lamps are on; by day the lights are hidden and the meshes
## drawn in `glow` darkened. (P72, the night pass: the cottage's door lamp is the first,
## mods/base/homes/cottage.tscn.) Lights that must be on at every hour, under the land, need no
## script: put them in the scene as they are (the metro hall's, mods/base/blocks/station_under.tscn).

const Daylight := preload("res://core/daylight.gd")
const Look := preload("res://core/look.gd")

## The colour the lamp's meshes glow while it is lit.
@export var glow := Color(1.0, 0.82, 0.55)
## How bright that glow is (Look's glow_power).
@export var power := 3.0

var lit := false             # whether it is lit now (the checks read it)
var _on: Material = null
var _off: Material = null


func _ready() -> void:
	_on = Look.mat(glow, {"rough": 0.4, "glow": glow, "glow_power": power})
	_off = Look.mat(glow.darkened(0.55), {"rough": 0.6})
	_switch(Daylight.lamps)


func _process(_delta: float) -> void:
	if Daylight.lamps != lit:
		_switch(Daylight.lamps)


func _switch(on: bool) -> void:
	lit = on
	for l: Light3D in find_children("*", "Light3D", true, false):
		l.visible = on
	for mi: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		mi.material_override = _on if on else _off
