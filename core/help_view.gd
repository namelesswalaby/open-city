extends PanelContainer
## Every control at once (F1, or the options menu's button): what the hints teach a few at
## a time, as one list in columns. The list is data, the "help" part of a controls file
## (core/controls.gd): sections of rows, each row what it does, its keys, its pad buttons.
##
## It shows one device at a time, the one last touched: keys drawn as keycaps, or the
## pad's buttons drawn as that kind of pad shows them. Touch the other and it changes.
## A row with no pad button keeps its key, since the keyboard is still there.
##
##     help.visible     is the list up?
##     help.text        everything on it, as plain words (for tests)
##     help.columns     how many columns it was laid out in

const Controls := preload("res://core/controls.gd")
const Ui := preload("res://core/ui.gd")
const COLUMNS := 3
const WHAT_MIN := 132.0          # a row's description is at least this wide, in pixels
const WHAT_MAX := 190.0          # and wraps onto a second line past this

var text := ""
var columns := 0
var _shown := ""                 # what the list was last built for: "keys", or a kind of pad
var _body: VBoxContainer


func setup() -> Control:
	name = "Help"
	add_theme_stylebox_override("panel", Ui.box(16, 12, Color(Ui.BACK, 0.82)))
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 8)
	_body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_body)
	hide()
	build()
	return self


func _process(_delta: float) -> void:
	if visible and _device() != _shown:
		build()


func _device() -> String:
	return Controls.kind_now() if Controls.pad else "keys"


## Sections in order, each [id, definition].
static func sections() -> Array:
	var out: Array = []
	for id in Controls.help:
		out.append([id, Controls.help[id]])
	out.sort_custom(func(a, b): return float(a[1].get("order", 50)) < float(b[1].get("order", 50)) or (float(a[1].get("order", 50)) == float(b[1].get("order", 50)) and str(a[0]) < str(b[0])))
	return out


## A row's line for the device in use.
static func line_of(row: Dictionary, on_pad: bool) -> String:
	if on_pad and str(row.get("pad", "")) != "":
		return str(row["pad"])
	return str(row.get("keys", ""))


func build() -> void:
	_shown = _device()
	var on_pad := _shown != "keys"
	for old in _body.get_children():
		_body.remove_child(old)
		old.queue_free()
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	_body.add_child(head)
	head.add_child(Ui.label("CONTROLS", Ui.SIZE, Ui.GOLD))
	var pad_name := str((Controls.pads.get(_shown, {}) as Dictionary).get("name", _shown))
	var which := Ui.label("%s        the other shows when you touch it" % (("%s pad" % pad_name) if on_pad else "keyboard and mouse"), Ui.SMALL, Ui.DIM)
	which.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(which)
	var all := sections()
	var total := 0
	for pair in all:
		total += (pair[1].get("rows", []) as Array).size() + 1
	var across := HBoxContainer.new()
	across.add_theme_constant_override("separation", 28)
	_body.add_child(across)
	var words: Array = ["CONTROLS"]
	var column: VBoxContainer = null
	var filled := 0.0
	columns = 0
	for pair in all:
		var rows: Array = pair[1].get("rows", [])
		# A new column when this section would mostly fall past a third of the list.
		if column == null or (columns < COLUMNS and filled + (rows.size() + 1) * 0.5 > float(total) / COLUMNS):
			column = VBoxContainer.new()
			column.add_theme_constant_override("separation", 3)
			across.add_child(column)
			columns += 1
			filled = 0.0
		elif column.get_child_count() > 0:
			var gap := Control.new()
			gap.custom_minimum_size.y = 6
			column.add_child(gap)
		filled += rows.size() + 1
		column.add_child(Ui.label(str(pair[1].get("title", pair[0])).to_upper(), Ui.SMALL, Ui.GOLD))
		words.append(str(pair[1].get("title", pair[0])))
		for row in rows:
			var line := HBoxContainer.new()
			line.add_theme_constant_override("separation", 10)
			var what := Ui.label(str(row.get("what", "")), Ui.SMALL, Ui.TEXT)
			what.custom_minimum_size.x = WHAT_MIN
			# A long description wraps at WHAT_MAX instead of widening its column: a
			# controls file's words must not push the list over the corner map.
			if what.get_theme_font("font").get_string_size(what.text, HORIZONTAL_ALIGNMENT_LEFT, -1, Ui.SMALL).x > WHAT_MAX:
				what.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				what.custom_minimum_size.x = WHAT_MAX
			line.add_child(what)
			var markup := line_of(row, on_pad)
			line.add_child(Ui.line(markup, Ui.SMALL, _shown if on_pad else ""))
			column.add_child(line)
			words.append("%s  %s" % [str(row.get("what", "")), Controls.plain(markup, _shown if on_pad else "")])
	text = "\n".join(words)
	Ui.hush(self)
