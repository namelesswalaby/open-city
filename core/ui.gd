extends RefCounted
## How everything drawn over the game looks, in one place, so it is one thing and not a
## scatter of loose text: quiet dark panels with rounded corners, one family of sizes, one
## margin from the screen's edges, colour only where it means something (low health,
## wanted, a button's own colour).
##
##     Ui.panel()                a panel to put things in (it takes no clicks)
##     Ui.label("text")          a line of text in the common style (Ui.SMALL, Ui.SIZE, Ui.BIG)
##     Ui.line("{a}  jump")      a line with buttons drawn in it (below)
##     Ui.Bar.new()              a level shown as a bar (health, stamina, breath)
##     Ui.place(node, h, v)      where in the HUD's frame a thing sits (Ui.BEGIN, MID, END)
##     Ui.theme()                given to the HUD's root: any label a mod adds there is
##                               outlined and legible without doing anything
##
## A line's markup: {token} is a pad's button (a b x y lb rb lt rt ls rs l3 r3 start back
## up down left right dpad), drawn as the pad in use shows it; [Text] is a keyboard key,
## drawn as a keycap. Everything else is words. core/controls.gd knows the pads.

const Controls := preload("res://core/controls.gd")
const Glyph := preload("res://core/pad_glyph.gd")

const BACK := Color(0.05, 0.06, 0.08, 0.6)       # a panel
const LIFT := Color(1, 1, 1, 0.14)               # the chosen thing in a row of things
const TEXT := Color(0.93, 0.93, 0.9)
const DIM := Color(0.93, 0.93, 0.9, 0.55)
const WARN := Color(1.0, 0.45, 0.38)
const GOLD := Color(1.0, 0.86, 0.5)
const SMALL := 12
const SIZE := 15
const BIG := 20
const MARGIN := 12                               # from the edges of the screen
const RADIUS := 7

static var _theme: Theme


static func box(pad_x: int = 10, pad_y: int = 6, colour: Color = BACK) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = colour
	sb.set_corner_radius_all(RADIUS)
	sb.content_margin_left = pad_x
	sb.content_margin_right = pad_x
	sb.content_margin_top = pad_y
	sb.content_margin_bottom = pad_y
	sb.anti_aliasing = true
	return sb


static func panel(pad_x: int = 10, pad_y: int = 6, colour: Color = BACK) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box(pad_x, pad_y, colour))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


static func label(text: String = "", size: int = SIZE, colour: Color = TEXT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", colour)
	l.add_theme_constant_override("outline_size", 0)       # (it sits in a panel: no outline wanted)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## For the HUD's root: loose text put there by anything (a mod's script, say) gets the
## common size and a soft dark outline, so it reads over a bright sky.
static func theme() -> Theme:
	if _theme == null:
		_theme = Theme.new()
		_theme.set_font_size("font_size", "Label", SIZE)
		_theme.set_color("font_color", "Label", TEXT)
		_theme.set_color("font_outline_color", "Label", Color(0.03, 0.03, 0.05, 0.75))
		_theme.set_constant("outline_size", "Label", 4)
	return _theme


## A line of words with buttons drawn in it. `kind` is a pad kind ("" = the one in use).
static func line(markup: String, size: int = SIZE, kind: String = "", colour: Color = TEXT) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for piece in Controls.pieces(markup):
		match str(piece[0]):
			"pad":
				row.add_child(Glyph.new().setup(Controls.glyph(str(piece[1]), kind), size))
			"key":
				row.add_child(Glyph.new().setup({"draw": "key", "text": str(piece[1])}, size))
			_:
				row.add_child(label(str(piece[1]), size, colour))
	return row


const BEGIN := Control.SIZE_SHRINK_BEGIN
const MID := Control.SIZE_SHRINK_CENTER
const END := Control.SIZE_SHRINK_END


## Say where a thing sits in the container it is put in: left, middle or right, and top,
## middle or bottom. (The HUD's frame, main.frame, lays each child over the whole screen
## less the margin, so this is all the placing a thing on the HUD needs.)
static func place(node: Control, h: int, v: int) -> Control:
	node.size_flags_horizontal = h
	node.size_flags_vertical = v
	return node


## A level, 0 to 1, drawn as a bar with round ends.
class Bar extends Control:
	var value := 1.0:
		set(v):
			if not is_equal_approx(v, value):
				value = v
				queue_redraw()
	var colour := Color(0.93, 0.93, 0.9):
		set(c):
			if c != colour:
				colour = c
				queue_redraw()
	var back := Color(1, 1, 1, 0.14)

	func setup(wide: float, tall: float, fill: Color) -> Bar:
		custom_minimum_size = Vector2(wide, tall)
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		colour = fill
		return self

	func _draw() -> void:
		var under := StyleBoxFlat.new()
		under.bg_color = back
		under.set_corner_radius_all(int(size.y * 0.5))
		under.anti_aliasing = true
		under.draw(get_canvas_item(), Rect2(Vector2.ZERO, size))
		var wide := size.x * clampf(value, 0.0, 1.0)
		if wide >= 1.0:
			var over := StyleBoxFlat.new()
			over.bg_color = colour
			over.set_corner_radius_all(int(size.y * 0.5))
			over.anti_aliasing = true
			over.draw(get_canvas_item(), Rect2(Vector2.ZERO, Vector2(maxf(wide, size.y), size.y)))


## A card kept whole on the screen (item 170: the how-to card ran off the bottom of a 720p
## screen). `card` sits in a full-screen Control that is not a container (a container would
## size it, and grow past the screen with it); it is centred there at its own size, scaled
## down when the screen is too small for it. With `scroll` (a ScrollContainer in the card,
## its one child the rows), the card is scaled no smaller than FIT_LEAST: past that the
## scroll box is cut to the screen and the rest is scrolled to. Without one, it is scaled
## as far as it must be. It follows the screen's size, the card's rows, and being shown.
const FIT_LEAST := 0.75
static func keep_fitted(card: Control, scroll: ScrollContainer = null) -> void:
	var refit := func(): fit(card, scroll)
	card.minimum_size_changed.connect(refit)
	card.visibility_changed.connect(refit)
	if card.get_parent() is Control:
		(card.get_parent() as Control).resized.connect(refit)
	refit.call()


## Fit `card` now (keep_fitted calls it when anything changes); returns the scale it took.
## `-- --fit-break` leaves every card as it was before (tools/fit.gd must then FAIL).
static var _fit_break := -1
static func fit(card: Control, scroll: ScrollContainer = null) -> float:
	if _fit_break < 0:
		_fit_break = 1 if OS.get_cmdline_user_args().has("--fit-break") else 0
	if not card.is_inside_tree() or not card.visible or _fit_break == 1:
		return card.scale.x
	var screen: Vector2 = (card.get_parent() as Control).size if card.get_parent() is Control else card.get_viewport_rect().size
	var room := screen - Vector2(MARGIN, MARGIN) * 2.0
	var want := card.get_combined_minimum_size()
	var s := 1.0
	if scroll != null and scroll.get_child_count() > 0:
		var rows := (scroll.get_child(0) as Control).get_combined_minimum_size()
		scroll.custom_minimum_size = rows          # (the card's size with every row showing: measured, then cut if it must be)
		var whole := card.get_combined_minimum_size()
		var rest := whole.y - rows.y               # the card without its rows
		s = minf(1.0, minf(room.x / whole.x, room.y / whole.y))
		if s < FIT_LEAST:                          # too tall even shrunk: shrink only so far, and scroll the rest
			s = minf(FIT_LEAST, room.x / whole.x)
			var bar := scroll.get_v_scroll_bar().get_combined_minimum_size().x + 4.0
			scroll.custom_minimum_size = Vector2(rows.x + bar, maxf(48.0, floorf(room.y / s - rest)))
		want = card.get_combined_minimum_size()
	else:
		s = minf(1.0, minf(room.x / want.x, room.y / want.y))
	card.scale = Vector2(s, s)
	card.size = want
	card.position = ((screen - want * s) * 0.5).floor()
	return s


## Nothing drawn over the game takes a click from it: say so for a thing and all inside it.
static func hush(node: Node) -> void:
	if node is Control:
		(node as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c in node.get_children():
		hush(c)


## The look of a menu's own panel (the options, the spawn menu, the rules): the same
## rounded panel as the rest, but slate and nearly solid, since it is read and not looked
## through, and Godot's own buttons and tick boxes (dark) have to show against it.
static func menu_box() -> StyleBoxFlat:
	return box(12, 10, Color(0.17, 0.18, 0.22, 0.94))
