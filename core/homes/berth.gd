extends Node3D
## In a home's scene: a place outside for one kept vehicle (optional). Read by core/home_berth.gd
## (player homes H7): the owner leaves a vehicle here to keep it, and has it brought back here. The
## home's file gives "berth": {"reach", "every"}.

## Its name, unique in the home.
@export var berth_name := "mooring"
## What it takes: "boat", "car" (a bike, a van, a tank), "air".
@export var takes: Array[String] = ["boat"]
