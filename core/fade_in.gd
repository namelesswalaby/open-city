extends Node
## A thing comes in see-through and is drawn whole over a few frames, instead of snapping into
## sight (item 162: pop-in while driving). main.gd gives one to every person and thing whose spawn
## data carries "fade_in" (seconds); a car fades itself (core/vehicle.gd). The data goes to every
## machine with the thing, so a guest sees it come in alike. Every drawn piece of the thing (its
## GeometryInstance3D) has its transparency taken from 1 to 0, eased; pieces made while it fades
## (a figure's clothes, a held thing) are found each frame. Then this frees itself.

var secs := 0.6
var _t := 0.0


func _ready() -> void:
	_apply(1.0)


func _process(delta: float) -> void:
	_t += delta
	var k := clampf(_t / maxf(0.01, secs), 0.0, 1.0)
	_apply(1.0 - k * k * (3.0 - 2.0 * k))
	if k >= 1.0:
		queue_free()


func _apply(fade: float) -> void:
	var body := get_parent()
	if body == null:
		return
	for g: GeometryInstance3D in body.find_children("*", "GeometryInstance3D", true, false):
		g.transparency = fade
