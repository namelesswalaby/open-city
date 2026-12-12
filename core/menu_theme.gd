extends RefCounted
## The menus dressed as a desktop of the late nineties: grey bevelled panels (light at the
## top left, dark at the bottom right), a title bar with a blue gradient and small square
## buttons, sunken boxes for text, square buttons that press in, a teal backdrop, and a
## pixel font drawn for the game. Ours: no logo, name, start button or font of any real
## system.
##
## Everything is built from data: mods/base/ui/desktop.json (colours, sizes) and the font
## file it names (mods/base/ui/pixel_font.json). A mod reskins every menu with its own
## ui/desktop.json; the keys it gives win over base's, colours one by one.
##
##     MenuTheme.apply(control)          the theme on a menu's root, drawn pixel-sharp
##     MenuTheme.window(title, body)     a window: title bar over the body, in a raised frame
##     MenuTheme.title_bar(title, close) the bar alone (Options puts it in its own panel)
##     MenuTheme.backdrop(control)       the teal desk behind a full-screen menu
##     MenuTheme.colour("face")          one colour from the file

const FILE := "ui/desktop.json"

static var _data: Dictionary = {}
static var _font_path := ""
static var _theme: Theme
static var _font: FontFile


## The merged data: base's file, then each other mod's over it.
static func data() -> Dictionary:
	if not _data.is_empty():
		return _data
	var merged := {}
	var colours := {}
	for dir in _mod_dirs():
		var path: String = dir.path_join(FILE)
		if not FileAccess.file_exists(path):
			continue
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if not d is Dictionary:
			push_warning("MenuTheme: %s is not a JSON object" % path)
			continue
		for k in d:
			if k == "colours" and d[k] is Dictionary:
				colours.merge(d[k], true)
			else:
				merged[k] = d[k]
		if d.has("font"):
			_font_path = dir.path_join("ui").path_join(str(d["font"]))
	merged["colours"] = colours
	_data = merged
	return _data


## base first, then the other mods in their load order (the mod loader's list, when it has run).
static func _mod_dirs() -> Array:
	# Where base is: in the project when run from the editor, loose beside the program in a
	# build (as the mod loader looks: core/mod_loader.gd, mod_roots). Not through the loader
	# itself, so the updater's box, which comes up before it, is dressed the same.
	var base := "res://mods/base" if OS.has_feature("editor") else OS.get_executable_path().get_base_dir().path_join("mods/base")
	var dirs := [base]
	var loop := Engine.get_main_loop()
	var mods: Node = (loop as SceneTree).root.get_node_or_null("Mods") if loop is SceneTree else null
	if mods != null:
		for m in mods.mods:
			var dir := str(m.get("dir", ""))
			if dir != "" and not dirs.has(dir) and m.get("id", "") != "base":
				dirs.append(dir)
	return dirs


## One colour from the file; `fallback` only if the file lacks it (the updater passes its own,
## so the box that brings fixes is drawn even with a broken file).
static func colour(key: String, fallback: Variant = null) -> Color:
	var v: Variant = data()["colours"].get(key, null)
	if v is Array and v.size() >= 3:
		return Color8(int(v[0]), int(v[1]), int(v[2]), int(v[3]) if v.size() > 3 else 255)
	if v is String:
		return Color.html(v)
	if fallback is Color:
		return fallback
	push_warning("MenuTheme: no colour \"%s\" in %s" % [key, FILE])
	return Color.MAGENTA


static func number(key: String, fallback: int) -> int:
	return int(data().get(key, fallback))


static func pair(key: String, fallback: Vector2i) -> Vector2i:
	var v: Variant = data().get(key, null)
	return Vector2i(int(v[0]), int(v[1])) if v is Array and v.size() >= 2 else fallback


## The pixel font, built from its file: each glyph's rows into one atlas, at the font's
## fixed size, scaled by whole numbers only (so a pixel stays square at every size).
static func font() -> FontFile:
	if _font != null:
		return _font
	data()
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(_font_path)) if _font_path != "" and FileAccess.file_exists(_font_path) else null
	if not d is Dictionary:
		push_warning("MenuTheme: no font file at %s" % _font_path)
		return null
	var glyphs: Dictionary = d.get("glyphs", {})
	var ascent := int(d.get("ascent", 8))
	var descent := int(d.get("descent", 2))
	var fixed := int(d.get("fixed_size", 6))
	var cell := Vector2i(8, ascent + descent)
	for g in glyphs.values():
		cell.x = maxi(cell.x, str(g).get_slice("/", 0).length() + 1)
	var across := 16
	var img := Image.create(across * cell.x, int(ceil(glyphs.size() / float(across))) * cell.y, false, Image.FORMAT_RGBA8)
	img.fill(Color(1, 1, 1, 0))
	var f := FontFile.new()
	f.fixed_size = fixed
	f.fixed_size_scale_mode = TextServer.FIXED_SIZE_SCALE_INTEGER_ONLY
	f.antialiasing = TextServer.FONT_ANTIALIASING_NONE
	f.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
	var size := Vector2i(fixed, 0)
	f.set_cache_ascent(0, fixed, ascent)
	f.set_cache_descent(0, fixed, descent)
	var i := 0
	var placed := []
	for ch in glyphs:
		var rows: PackedStringArray = str(glyphs[ch]).split("/")
		var w := rows[0].length()
		var at := Vector2i((i % across) * cell.x, (i / across) * cell.y)
		for y in rows.size():
			for x in rows[y].length():
				if rows[y][x] == "#":
					img.set_pixel(at.x + x, at.y + y, Color.WHITE)
		placed.append([str(ch).unicode_at(0), at, w, rows.size()])
		i += 1
	f.set_texture_image(0, size, 0, img)
	for p in placed:
		var code: int = p[0]
		f.set_glyph_advance(0, fixed, code, Vector2(p[2] + 1, 0))
		f.set_glyph_offset(0, size, code, Vector2(0, -(ascent - 1)))
		f.set_glyph_size(0, size, code, Vector2(p[2], p[3]))
		f.set_glyph_uv_rect(0, size, code, Rect2(p[1], Vector2(p[2], p[3])))
		f.set_glyph_texture_idx(0, size, code, 0)
	f.fallbacks = [ThemeDB.fallback_font]          # (a character the file lacks, é or a dash, comes from Godot's own)
	_font = f
	return _font


## A bevel `bevel` pixels deep round a middle colour, as a stretchable box.
## outer and inner rings: [top-left colour, bottom-right colour].
static func _bevel(outer: Array, inner: Array, middle: Color, pad: Vector2i) -> StyleBoxTexture:
	var b := maxi(1, number("bevel", 2))
	var n := 2 * b + 2
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	for y in n:
		for x in n:
			var r := mini(mini(x, y), mini(n - 1 - x, n - 1 - y))
			if r >= b:
				img.set_pixel(x, y, middle)
				continue
			var ring: Array = outer if r == 0 else inner
			var top_left := (y == r and x < n - 1 - r) or (x == r and y < n - 1 - r)
			img.set_pixel(x, y, ring[0] if top_left else ring[1])
	var sb := StyleBoxTexture.new()
	sb.texture = ImageTexture.create_from_image(img)
	sb.set_texture_margin_all(b)
	sb.content_margin_left = pad.x
	sb.content_margin_right = pad.x
	sb.content_margin_top = pad.y
	sb.content_margin_bottom = pad.y
	return sb


static func raised(pad: Vector2i = Vector2i(3, 3)) -> StyleBoxTexture:
	return _bevel([colour("light"), colour("dark")], [colour("hilite"), colour("shade")], colour("face"), pad)


static func sunken(middle: Color, pad: Vector2i = Vector2i(4, 3)) -> StyleBoxTexture:
	return _bevel([colour("shade"), colour("light")], [colour("dark"), colour("hilite")], middle, pad)


static func _flat(c: Color, pad: Vector2i = Vector2i(4, 2), border: Color = Color(0, 0, 0, 0)) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = c
	sb.content_margin_left = pad.x
	sb.content_margin_right = pad.x
	sb.content_margin_top = pad.y
	sb.content_margin_bottom = pad.y
	if border.a > 0.0:
		sb.border_color = border
		sb.set_border_width_all(1)
	return sb


## A small picture drawn from rows of '#', in `ink`.
static func _icon(rows: Array, ink: Color) -> ImageTexture:
	var img := Image.create(str(rows[0]).length(), rows.size(), false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for y in rows.size():
		for x in str(rows[y]).length():
			if str(rows[y])[x] == "#":
				img.set_pixel(x, y, ink)
			elif str(rows[y])[x] == "o":
				img.set_pixel(x, y, colour("field"))
	return ImageTexture.create_from_image(img)


static func theme() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	var text := colour("text")
	var dark := colour("dark")
	var face := colour("face")
	var bpad := pair("button_padding", Vector2i(10, 4))
	t.default_font = font()
	t.default_font_size = number("font_size", 12)

	t.set_stylebox("panel", "Panel", raised())
	t.set_stylebox("panel", "PanelContainer", raised())
	t.set_color("font_color", "Label", text)
	t.set_constant("outline_size", "Label", 0)
	t.set_color("font_shadow_color", "Label", Color(0, 0, 0, 0))

	var focus := StyleBoxFlat.new()                 # the dotted box of the period, as a thin dark line inside the edge
	focus.draw_center = false
	focus.border_color = dark
	focus.set_border_width_all(1)
	focus.set_expand_margin_all(-4)
	for kind in ["Button", "OptionButton", "MenuButton"]:
		t.set_stylebox("normal", kind, raised(bpad))
		t.set_stylebox("hover", kind, raised(bpad))
		t.set_stylebox("pressed", kind, sunken(face, bpad))
		t.set_stylebox("hover_pressed", kind, sunken(face, bpad))
		t.set_stylebox("disabled", kind, raised(bpad))
		t.set_stylebox("focus", kind, focus)
		for c in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
			t.set_color(c, kind, text)
		t.set_color("font_disabled_color", kind, colour("disabled_text"))
		t.set_constant("outline_size", kind, 0)
	t.set_icon("arrow", "OptionButton", _icon(["#######", ".#####.", "..###..", "...#..."], dark))

	for kind in ["CheckBox", "CheckButton"]:
		for s in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
			t.set_stylebox(s, kind, StyleBoxEmpty.new())
		t.set_stylebox("focus", kind, focus)
		for c in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
			t.set_color(c, kind, text)
		t.set_color("font_disabled_color", kind, colour("disabled_text"))
	var box_off := ["#############", "#ooooooooooo#", "#ooooooooooo#", "#ooooooooooo#", "#ooooooooooo#", "#ooooooooooo#",
		"#ooooooooooo#", "#ooooooooooo#", "#ooooooooooo#", "#ooooooooooo#", "#ooooooooooo#", "#ooooooooooo#", "#############"]
	var box_on := box_off.duplicate()
	var tick := ["", "", "", "#ooooooooo#oo", "#oooooooo##oo", "#oo#oooo###oo", "#oo##oo###ooo", "#oo#####ooooo", "#ooo###oooooo", "#oooo#ooooooo"]
	for y in range(3, tick.size()):
		var row: String = box_off[y]
		var ticked := ""
		for x in row.length():
			ticked += "#" if (x > 0 and x < 12 and tick[y][x] == "#") else row[x]
		box_on[y] = ticked
	t.set_icon("unchecked", "CheckBox", _icon(box_off, dark))
	t.set_icon("checked", "CheckBox", _icon(box_on, dark))
	t.set_icon("unchecked_disabled", "CheckBox", _icon(box_off, colour("shade")))
	t.set_icon("checked_disabled", "CheckBox", _icon(box_on, colour("shade")))

	var field := sunken(colour("field"), Vector2i(5, 3))
	t.set_stylebox("normal", "LineEdit", field)
	t.set_stylebox("read_only", "LineEdit", sunken(face, Vector2i(5, 3)))
	t.set_stylebox("focus", "LineEdit", StyleBoxEmpty.new())
	t.set_color("font_color", "LineEdit", colour("field_text"))
	t.set_color("font_placeholder_color", "LineEdit", colour("shade"))
	t.set_color("caret_color", "LineEdit", colour("field_text"))
	t.set_color("selection_color", "LineEdit", colour("select"))
	t.set_color("font_selected_color", "LineEdit", colour("select_text"))
	t.set_constant("outline_size", "LineEdit", 0)
	var updown := _icon(["...........", ".....#.....", "....###....", "...#####...", "...........", "...........", "...........",
		"...#####...", "....###....", ".....#.....", "..........."], dark)
	t.set_icon("updown", "SpinBox", updown)
	t.set_icon("up", "SpinBox", _icon(["..#..", ".###.", "#####"], dark))
	t.set_icon("down", "SpinBox", _icon(["#####", ".###.", "..#.."], dark))
	for s in ["up_background", "up_background_hovered", "down_background", "down_background_hovered", "up_background_disabled", "down_background_disabled"]:
		t.set_stylebox(s, "SpinBox", raised(Vector2i(3, 1)))
	t.set_stylebox("up_background_pressed", "SpinBox", sunken(face, Vector2i(3, 1)))
	t.set_stylebox("down_background_pressed", "SpinBox", sunken(face, Vector2i(3, 1)))

	t.set_stylebox("panel", "TabContainer", raised(Vector2i(8, 8)))
	t.set_stylebox("tab_selected", "TabContainer", raised(Vector2i(10, 4)))
	t.set_stylebox("tab_unselected", "TabContainer", _bevel([colour("light"), colour("dark")], [colour("hilite"), colour("shade")], colour("hilite"), Vector2i(10, 3)))
	t.set_stylebox("tab_hovered", "TabContainer", raised(Vector2i(10, 3)))
	t.set_stylebox("tab_focus", "TabContainer", focus)
	t.set_stylebox("tabbar_background", "TabContainer", StyleBoxEmpty.new())
	for c in ["font_selected_color", "font_unselected_color", "font_hovered_color"]:
		t.set_color(c, "TabContainer", text)
	t.set_constant("outline_size", "TabContainer", 0)

	var groove := sunken(colour("field"), Vector2i(0, 2))
	var grab := _icon(["#########", "#ooooooo#", "#o.....##", "#o.....##", "#o.....##", "#o.....##", "#o.....##", "#o.....##",
		"#o.....##", "#o.....##", "#o.....##", "#o.....##", "#o.....##", "#o.....##", "#o.....##", "#o.....##", "#########"], dark)
	for kind in ["HSlider", "VSlider"]:
		t.set_stylebox("slider", kind, groove)
		t.set_stylebox("grabber_area", kind, StyleBoxEmpty.new())
		t.set_stylebox("grabber_area_highlight", kind, StyleBoxEmpty.new())
		t.set_icon("grabber", kind, grab)
		t.set_icon("grabber_highlight", kind, grab)
		t.set_icon("grabber_disabled", kind, grab)
	var line := StyleBoxLine.new()
	line.color = colour("shade")
	line.thickness = 1
	t.set_stylebox("separator", "HSeparator", line)

	t.set_stylebox("panel", "PopupMenu", raised(Vector2i(3, 3)))
	t.set_stylebox("hover", "PopupMenu", _flat(colour("select")))
	t.set_color("font_color", "PopupMenu", text)
	t.set_color("font_hover_color", "PopupMenu", colour("select_text"))
	t.set_stylebox("panel", "TooltipPanel", _flat(colour("tooltip"), Vector2i(4, 2), dark))
	t.set_color("font_color", "TooltipLabel", text)
	for kind in ["VScrollBar", "HScrollBar"]:
		t.set_stylebox("scroll", kind, _flat(colour("hilite"), Vector2i(8, 8)))
		for s in ["grabber", "grabber_highlight", "grabber_pressed"]:
			t.set_stylebox(s, kind, raised(Vector2i(6, 6)))

	# The title bar and what is in it (theme type variations: TitleBar, TitleLabel, TitleButton).
	var gradient := Gradient.new()
	gradient.set_color(0, colour("title_from"))
	gradient.set_color(1, colour("title_to"))
	var tex := GradientTexture2D.new()
	tex.gradient = gradient
	tex.width = 128
	tex.height = 1
	var bar := StyleBoxTexture.new()
	bar.texture = tex
	var tpad := pair("title_bar_padding", Vector2i(4, 2))
	bar.content_margin_left = tpad.x
	bar.content_margin_right = tpad.x
	bar.content_margin_top = tpad.y
	bar.content_margin_bottom = tpad.y
	t.set_type_variation("TitleBar", "PanelContainer")
	t.set_stylebox("panel", "TitleBar", bar)
	t.set_type_variation("TitleLabel", "Label")
	t.set_color("font_color", "TitleLabel", colour("title_text"))
	t.set_font_size("font_size", "TitleLabel", number("title_size", 12))
	t.set_type_variation("TitleButton", "Button")
	for s in ["normal", "hover", "disabled"]:
		t.set_stylebox(s, "TitleButton", raised(Vector2i(3, 2)))
	t.set_stylebox("pressed", "TitleButton", sunken(face, Vector2i(3, 2)))
	t.set_stylebox("hover_pressed", "TitleButton", sunken(face, Vector2i(3, 2)))
	_theme = t
	return _theme


## The theme on a menu's root, drawn with nearest filtering (a bevel blurred is no bevel).
static func apply(c: Control) -> void:
	c.theme = theme()
	c.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


## The bar along a window's top: its title on the gradient, and three small square buttons.
## Desktop windows also supply a minimize action.
static func title_bar(title: String, on_close: Callable = Callable(), minimize: Callable = Callable()) -> PanelContainer:
	var bar := PanelContainer.new()
	bar.name = "TitleBar"
	bar.theme_type_variation = "TitleBar"
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 2)
	bar.add_child(row)
	var label := Label.new()
	label.text = title
	label.theme_type_variation = "TitleLabel"
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(label)
	var ink := colour("text")
	var icons := [
		["........", "........", "........", "........", "........", "######..", "######.."],
		["#########", "#########", "#.......#", "#.......#", "#.......#", "#.......#", "#########"],
		["##....##.", ".##..##..", "..####...", "...##....", "..####...", ".##..##..", "##....##."],
	]
	for i in icons.size():
		var b := Button.new()
		b.theme_type_variation = "TitleButton"
		b.icon = _icon(icons[i], ink)
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(18, 16)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		if i == 0 and minimize.is_valid():
			b.name = "Minimize"
			b.tooltip_text = "Minimize"
			b.pressed.connect(minimize)
		elif i == 1 and minimize.is_valid():
			b.free()
			continue
		elif i == 2:
			b.name = "Close"
			if on_close.is_valid():
				b.pressed.connect(on_close)
				b.tooltip_text = "Close"
			else:
				b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		else:
			b.mouse_filter = Control.MOUSE_FILTER_IGNORE      # (how a window looked; this one does not shrink or grow)
		if i == 2:
			row.add_child(_gap(2))
		row.add_child(b)
	return bar


static func _gap(w: int) -> Control:
	var c := Control.new()
	c.custom_minimum_size.x = w
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


## A window: the title bar over `body`, in a raised frame, with the theme on it.
static func window(title: String, body: Control, on_close: Callable = Callable(), minimize: Callable = Callable()) -> PanelContainer:
	var win := PanelContainer.new()
	win.name = "Window"
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 0)
	win.add_child(col)
	col.add_child(title_bar(title, on_close, minimize))
	var m := MarginContainer.new()
	var pad := number("padding", 8)
	for side in ["left", "right", "top", "bottom"]:
		m.add_theme_constant_override("margin_" + side, pad)
	col.add_child(m)
	m.add_child(body)
	apply(win)
	return win


## The desk behind a full-screen menu, drawn on `c` itself (so it hides when the menu does).
static func backdrop(c: Control) -> void:
	c.draw.connect(func(): c.draw_rect(Rect2(Vector2.ZERO, c.size), colour("backdrop")))
	c.queue_redraw()
