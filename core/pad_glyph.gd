extends Control
## One button, drawn: a keyboard key as a keycap, or a pad's button the way that pad
## shows it (an Xbox pad's coloured letters, a PlayStation pad's shapes, a bumper or
## trigger as a pill, a stick as a ring, the d-pad as a cross with one arm lit).
##
## What to draw is a small dictionary, from the pads in a controls file (core/controls.gd):
##     { "draw": "face",  "text": "A", "color": "#6cc04a" }      a round button with a letter
##     { "draw": "shape", "shape": "cross", "color": "#7aa7e8" } cross, circle, square, triangle
##     { "draw": "pill",  "text": "RT" }                         bumpers, triggers, Start, Back
##     { "draw": "stick", "text": "L" }                          a stick ("press": true, pressed in)
##     { "draw": "lines" }   { "draw": "squares" }               the small middle buttons, by the
##                                                               mark printed on them: three lines, two squares
##     { "draw": "dpad",  "arm": "up" }                          the d-pad, one arm lit ("" = none)
##     { "draw": "key",   "text": "Shift" }                      a keyboard key
## Nothing here is an image file: a mod that adds a pad adds lines of data, not pictures.

const INK := Color(0.93, 0.93, 0.9)
const DARK := Color(0.08, 0.09, 0.11, 0.92)
const RIM := Color(1, 1, 1, 0.45)

var spec: Dictionary = {}
var font_size := 15


func setup(what: Dictionary, size: int) -> Control:
	spec = what
	font_size = size
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	custom_minimum_size = _wanted()
	return self


func _tall() -> float:
	return font_size + 8.0


func _text_wide(text: String, size: int) -> float:
	var font := get_theme_default_font()
	return font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x if font else text.length() * size * 0.6


func _wanted() -> Vector2:
	var h := _tall()
	match str(spec.get("draw", "key")):
		"face", "shape", "dpad", "stick":
			return Vector2(h, h)
		"lines", "squares":
			return Vector2(h * 1.25, h)
		_:
			return Vector2(maxf(h, _text_wide(str(spec.get("text", "")), font_size - 2) + 12.0), h)


func _draw() -> void:
	var h := _tall()
	var middle := size * 0.5
	var colour := Color.from_string(str(spec.get("color", "")), INK)
	match str(spec.get("draw", "key")):
		"face":
			draw_circle(middle, h * 0.5, DARK)
			draw_arc(middle, h * 0.5 - 0.75, 0.0, TAU, 32, Color(colour, 0.9), 1.5, true)
			_write(str(spec.get("text", "")), font_size - 2, colour)
		"shape":
			draw_circle(middle, h * 0.5, DARK)
			draw_arc(middle, h * 0.5 - 0.75, 0.0, TAU, 32, RIM, 1.0, true)
			var r := h * 0.24
			match str(spec.get("shape", "")):
				"cross":
					draw_line(middle + Vector2(-r, -r), middle + Vector2(r, r), colour, 1.8, true)
					draw_line(middle + Vector2(-r, r), middle + Vector2(r, -r), colour, 1.8, true)
				"circle":
					draw_arc(middle, r * 1.1, 0.0, TAU, 24, colour, 1.8, true)
				"square":
					draw_rect(Rect2(middle - Vector2(r, r), Vector2(r, r) * 2.0), colour, false, 1.8)
				"triangle":
					var top := middle + Vector2(0, -r * 1.25)
					var left := middle + Vector2(-r * 1.2, r * 0.9)
					var right := middle + Vector2(r * 1.2, r * 0.9)
					draw_polyline(PackedVector2Array([top, right, left, top]), colour, 1.8, true)
		"stick":             # a ring (the well) with the stick's cap in it; pressed in, the cap is lit
			var pressed := bool(spec.get("press", false))
			draw_circle(middle, h * 0.5, DARK)
			draw_arc(middle, h * 0.5 - 0.75, 0.0, TAU, 32, RIM, 1.0, true)
			draw_circle(middle, h * 0.33, INK if pressed else Color(1, 1, 1, 0.16))
			_write(str(spec.get("text", "")), font_size - 4, Color(0.08, 0.09, 0.11) if pressed else INK)
		"lines":
			_plate(h * 0.5)
			for row in 3:
				var y := middle.y + (row - 1) * h * 0.17
				draw_line(Vector2(middle.x - h * 0.24, y), Vector2(middle.x + h * 0.24, y), INK, 1.4, true)
		"squares":
			_plate(h * 0.5)
			var side := h * 0.3
			draw_rect(Rect2(middle + Vector2(-side * 0.25, -side * 0.75), Vector2(side, side)), INK, false, 1.2)
			draw_rect(Rect2(middle + Vector2(-side * 0.75, -side * 0.25), Vector2(side, side)), DARK, true)
			draw_rect(Rect2(middle + Vector2(-side * 0.75, -side * 0.25), Vector2(side, side)), INK, false, 1.2)
		"dpad":              # a cross on a dark disc, the arm that is meant lit; whole pixels, so it stays sharp
			draw_circle(middle, h * 0.5, DARK)
			draw_arc(middle, h * 0.5 - 0.75, 0.0, TAU, 32, RIM, 1.0, true)
			var thick := maxf(2.0, roundf(h * 0.22))
			var arm := roundf(h * 0.32)
			var c := Vector2(roundf(middle.x - thick * 0.5), roundf(middle.y - thick * 0.5))      # the middle square's corner
			var grey := Color(1, 1, 1, 0.3)
			var reach := arm - thick * 0.5
			var arms := {
				"up": Rect2(c.x, c.y - reach, thick, reach), "down": Rect2(c.x, c.y + thick, thick, reach),
				"left": Rect2(c.x - reach, c.y, reach, thick), "right": Rect2(c.x + thick, c.y, reach, thick)}
			draw_rect(Rect2(c, Vector2(thick, thick)), grey)
			for way in arms:
				draw_rect(arms[way], INK if way == str(spec.get("arm", "")) else grey)
		"pill":
			_plate(h * 0.5)
			_write(str(spec.get("text", "")), font_size - 2, INK)
		_:
			_plate(4.0)
			_write(str(spec.get("text", "")), font_size - 2, INK)


## A rounded plate the size of this control: a keycap, or a pill when the corners are half its height.
func _plate(radius: float) -> void:
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color(1, 1, 1, 0.1)
	plate.border_color = RIM
	plate.set_border_width_all(1)
	plate.set_corner_radius_all(int(radius))
	plate.anti_aliasing = true
	plate.draw(get_canvas_item(), Rect2(Vector2.ZERO, size))


func _write(text: String, size_px: int, colour: Color) -> void:
	var font := get_theme_default_font()
	if font == null or text == "":
		return
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x
	var base := (size.y + font.get_ascent(size_px) - font.get_descent(size_px)) * 0.5
	draw_string(font, Vector2((size.x - wide) * 0.5, base), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, colour)
