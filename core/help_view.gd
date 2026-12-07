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
##     help.covers      the parts of the overlay it hides while it is up (main.gd sets it), so the
##                      whole screen is the list's; each comes back as it was when it is put away.
##                      (The corner map is kept off by core/map_view.gd, the hints by core/hints.gd.)
##
## It lays itself out in COLUMNS columns, or more when the rows would not fit the screen's
## height in that many: a row's height is reckoned from its words (a long one wraps onto two
## lines), so the columns come out even, and a mod's added rows widen the list, not lengthen it.

const Controls := preload("res://core/controls.gd")
const Ui := preload("res://core/ui.gd")
const HowTo := preload("res://core/howto.gd")
const MOUSE_CAPS := ["Left mouse", "Right mouse", "Middle mouse", "Wheel"]   # read by the code, not rebound (tools/helpmap.py MOUSE)
const COLUMNS := 3               # at the least
const COLUMNS_MAX := 4
const ROW_PX := 23.0             # a row's height on one line, with the gap under it (keycaps are the tallest thing)
const LINE_PX := 16.0            # each line a long description wraps onto past its first
const HEAD_PX := 40.0            # the list's own heading and the panel's padding, top and bottom
const WHAT_MIN := 132.0          # a row's description is at least this wide, in pixels
const WHAT_MAX := 190.0          # and wraps onto a second line past this

var text := ""
var columns := 0
var _shown := ""                 # what the list was last built for: "keys", or a kind of pad
var _body: VBoxContainer
var covers: Array = []
var _covered: Dictionary = {}    # what was hidden for the list -> whether it was showing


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
	visibility_changed.connect(_cover)
	build()
	return self


func _cover() -> void:
	if visible:
		build()                   # (the screen may have changed size since it was last up)
		_covered = {}
		for c in covers:
			if is_instance_valid(c):
				_covered[c] = (c as CanvasItem).visible
				(c as CanvasItem).hide()
	else:
		for c in _covered:
			if is_instance_valid(c):
				(c as CanvasItem).visible = _covered[c]
		_covered = {}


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


## Every action in the game's input map that no row of the list names: what a player could
## press and never be told of. Godot's own "ui_" actions count only when a controls file binds
## them (the base game binds ui_accept and ui_cancel to a pad's buttons). Empty when all are told.
static func unlisted() -> Array:
	var named := {}
	for pair in sections():
		for row in pair[1].get("rows", []):
			for a in row.get("actions", []):
				named[str(a)] = true
	var out: Array = []
	for action in InputMap.get_actions():
		var a := str(action)
		if (a.begins_with("ui_") or a.contains("/")) and not Controls.bound.has(a):
			continue
		if not named.has(a):
			out.append(a)
	out.sort()
	return out


## Has the player moved one of the row's actions on the keyboard (`on_pad` false) or the pad?
static func moved(row: Dictionary, on_pad: bool) -> bool:
	for a in row.get("actions", []):
		var own: Dictionary = Controls.user.get(str(a), {})
		if (on_pad and (own.has("buttons") or own.has("axes"))) or (not on_pad and own.has("keys")):
			return true
	return false


## A row's line for the device in use. The file's line is written by hand (tools/helpmap.py holds it
## to the files' bindings); when the player has moved one of the row's actions on this device (the
## Keys tab, core/remap.gd), the line is drawn from what they are bound to now instead, keeping the
## mouse's buttons the file's line shows, so the list never names a key that no longer does it.
static func line_of(row: Dictionary, on_pad: bool) -> String:
	if moved(row, on_pad):
		var also: Array = []
		for piece in Controls.pieces(str(row.get("keys", ""))):
			if piece[0] == "key" and MOUSE_CAPS.has(str(piece[1])):
				also.append("[%s]" % piece[1])
		var now := HowTo.row_line({"actions": row.get("actions", []), "also": " ".join(also)}, on_pad)
		if now != "":
			return now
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
	# How tall each section stands, in pixels, and so how many columns the screen's height needs.
	var probe := Ui.label("", Ui.SMALL, Ui.TEXT)
	var font: Font = probe.get_theme_font("font")
	probe.free()
	var tall: Array = []
	for pair in all:
		var h := ROW_PX
		for row in pair[1].get("rows", []):
			h += _row_px(row, font)
		tall.append(h)
	var room := maxf(200.0, _room_y() - HEAD_PX)
	var want := COLUMNS
	var starts := _split(tall, want)      # the sections that begin a column
	while want < COLUMNS_MAX and _tallest(tall, starts) > room:
		want += 1
		starts = _split(tall, want)
	var across := HBoxContainer.new()
	across.add_theme_constant_override("separation", 16 if want > COLUMNS else 28)
	_body.add_child(across)
	var words: Array = ["CONTROLS"]
	var column: VBoxContainer = null
	columns = 0
	for i in all.size():
		var pair: Array = all[i]
		var rows: Array = pair[1].get("rows", [])
		if column == null or starts.has(i):
			column = VBoxContainer.new()
			column.add_theme_constant_override("separation", 3)
			across.add_child(column)
			columns += 1
		elif column.get_child_count() > 0:
			var gap := Control.new()
			gap.custom_minimum_size.y = 6
			column.add_child(gap)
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


## Where each column begins (indices of sections, in order), so that the tallest of `n`
## columns is as short as it can be with the sections kept whole and in order.
static func _split(tall: Array, n: int) -> Array:
	var best: Array = []
	var best_h := INF
	var count := tall.size()
	n = mini(n, count)
	# Every way of choosing n - 1 places to cut, of count - 1 (a handful of sections: few ways).
	var cuts: Array = []
	for i in n - 1:
		cuts.append(i + 1)
	while true:
		var h := _tallest(tall, cuts)
		if h < best_h:
			best_h = h
			best = cuts.duplicate()
		# The next choice of cuts, in order; none left: done.
		var j := cuts.size() - 1
		while j >= 0 and cuts[j] == count - (cuts.size() - j):
			j -= 1
		if j < 0:
			break
		cuts[j] += 1
		for k in range(j + 1, cuts.size()):
			cuts[k] = cuts[k - 1] + 1
	return best


## The height of the tallest column, cut where `starts` says.
static func _tallest(tall: Array, starts: Array) -> float:
	var h := 0.0
	var from := 0
	for c in starts + [tall.size()]:
		var sum := 0.0
		for k in range(from, c):
			sum += float(tall[k]) + 6.0
		h = maxf(h, sum)
		from = c
	return h


## A row's height in pixels: one line, and more for a description that wraps.
static func _row_px(row: Dictionary, font: Font) -> float:
	var wide := font.get_string_size(str(row.get("what", "")), HORIZONTAL_ALIGNMENT_LEFT, -1, Ui.SMALL).x if font != null else 0.0
	if wide <= WHAT_MAX:
		return ROW_PX
	return ROW_PX + LINE_PX * (ceilf(wide / (WHAT_MAX * 0.92)) - 1.0)


## The height the list may take: the screen's, less the overlay's margins.
func _room_y() -> float:
	var r := get_viewport_rect() if is_inside_tree() else Rect2(0, 0, 1152, 648)
	return r.size.y - 2.0 * Ui.MARGIN
