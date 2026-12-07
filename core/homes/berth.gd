extends Node3D
## In a home's scene: a place outside for one kept vehicle (optional). Nothing reads it yet: step H7
## of the player homes design (Iteration 216) does.

## Its name, unique in the home.
@export var berth_name := "mooring"
## What it takes: "boat", "car".
@export var takes: Array[String] = ["boat"]
