extends Node
## A near square shown where it can be seen comes in see-through and is drawn whole over a moment,
## over the far level that stood there, which is put away only then (item 315; walaby, 2026-12-08,
## in the helicopter: "still lots of pop in while flying the helicopter"). From the air the haze
## ends three view distances out (core/haze.gd), so the built disc's front edge, some 900 m ahead,
## is in plain sight, and each square used to switch in there in one frame: 480 a minute in view
## at 50 m/s (tools/heli_popin.gd). core/city.gd adds one to a square's root as it is shown, when
## the square is further than STREAM.square_fade_beyond from every player and nearer than the
## haze's end; `done` is called once it is whole (city.gd then hides the far level there).
## The pieces are those the square has when it is shown (a square is built hidden, all at once);
## each one's own transparency is kept and given back. While it fades a piece is drawn in the
## transparent pass: the cost is that, for STREAM.square_fade seconds, on the squares fading.

## A painted building's room stays unseen until the square is whole, or it would show through its own half-there walls
## (core/block_scene.gd ROOMS).

const BlockScene := preload("res://core/block_scene.gd")
var secs := 0.8
var done: Callable
var _t := 0.0
var _pieces: Array = []      # [GeometryInstance3D, its own transparency, is it a room]


func _ready() -> void:
	var body := get_parent()
	if body != null:
		for g: GeometryInstance3D in body.find_children("*", "GeometryInstance3D", true, false):
			_pieces.append([g, g.transparency, str(g.name) in BlockScene.ROOMS and not BlockScene._room_break])
	_apply(1.0)


func _process(delta: float) -> void:
	_t += delta
	var k := clampf(_t / maxf(0.01, secs), 0.0, 1.0)
	_apply(1.0 - k * k * (3.0 - 2.0 * k))
	if k >= 1.0:
		set_process(false)
		if done.is_valid():
			done.call()
		queue_free()


func _apply(fade: float) -> void:
	for p: Array in _pieces:
		var g = p[0]
		if is_instance_valid(g):
			(g as GeometryInstance3D).transparency = lerpf(float(p[1]), 1.0, ceilf(fade) if p[2] else fade)
