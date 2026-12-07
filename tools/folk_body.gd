extends Node3D
## A stand-in for somebody's body, for tools/folk.gd: the few things a record of a deed
## reads from one (mods/base/scripts/people.gd, _note), with none of the cost of a person.

var lost := ""
var legless := false
var def_id := "base:pedestrian"
var person := 0                 # (the number people.gd's _who_is reads, once the body is in the "npcs" group)
