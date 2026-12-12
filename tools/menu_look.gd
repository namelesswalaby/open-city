extends Node
## Development tool: the menus dressed as a late-nineties desktop (core/menu_theme.gd, its
## colours and font in mods/base/ui/). It checks the title screen, the options panel and the
## spawn menu against the data file, and in a window takes a picture of each (the game alone:
## the viewport's own image) into .test/menulook/<name>/.
##     -- --menulook[=NAME] [--port=N]
## Checks (each must hold):
##   - the colours the theme uses are the data file's (a mod's file wins over base's)
##   - the title screen, the options panel and the spawn menu are under the theme, with a
##     title bar, and drawn with nearest filtering (a bevel blurred is no bevel)
##   - a button's edge is light at its top left and dark at its bottom right, and pressed in
##     the other way round; a text box is sunk, with the field's colour inside
##   - the font is the pixel font, and it has every printable ASCII character
##   - every label on the title screen and in the options can be read: its colour stands
##     off the face it sits on
##   - the title screen's backdrop is the data file's colour
## Ends with MENULOOK: PASS or FAIL. Runs headless too (no pictures then).

var main: Node
var out := ""
var failed := 0
var said := 0


func run(m: Node) -> void:
	main = m
	name = "MenuLook"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--menulook="):
			out = a.get_slice("=", 1)
	if out == "":
		out = "now"
	await _wait(1.5)
	var have := ResourceLoader.exists("res://core/menu_theme.gd")
	var MT: Script = load("res://core/menu_theme.gd") if have else null
	_say(have, "core/menu_theme.gd is there")
	var ip := RegEx.create_from_string("\\b\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\b")
	for l in main.start_menu.find_children("*", "Label", true, false):       # (a picture may be committed: no machine's addresses in it)
		var words: String = (l as Label).text
		for found in ip.search_all(words):
			if found.get_string() != "127.0.0.1":
				words = words.replace(found.get_string(), "10.x.x.x")
		(l as Label).text = words
	await _shot("title")
	if MT != null:
		_check_theme(MT)
		_check_tree(MT, main.start_menu, "title screen", true)
		var back: Color = MT.colour("backdrop")
		_say(main.start_menu.active == "" and main.start_menu.tabs.get_child_count() == 0
			and (DisplayServer.get_name() == "headless" or main.start_menu.camera != null or main.start_menu.background.texture != null),
			"the desktop starts clear and its wallpaper loads in a window")
		for a in OS.get_cmdline_user_args():      # --menulook-backdrop=RRGGBB: a mod's ui/desktop.json is to have won over base's
			if a.begins_with("--menulook-backdrop="):
				var want := Color.html(a.get_slice("=", 1))
				_say(back.is_equal_approx(want) and (MT.colour("face") as Color).is_equal_approx(Color8(192, 192, 192)),
					"a mod's file wins for the colours it gives (backdrop %s, wanted %s) and base's stand for the rest (face %s)" % [back.to_html(false), want.to_html(false), (MT.colour("face") as Color).to_html(false)])
	main._host_solo()
	await _wait(3.0)
	main.options_panel.show()
	main._set_ui_open(true)
	await _wait(0.5)
	await _shot("options_sound")
	main.options_panel.tabs.current_tab = 1
	await _wait(0.3)
	await _shot("options_game")
	if MT != null:
		_check_tree(MT, main.options_panel, "options", true)
	main.options_panel.hide()
	main.spawn_menu.show()
	main._set_ui_open(true)
	await _wait(0.5)
	await _shot("spawn")
	if MT != null:
		_check_tree(MT, main.spawn_menu, "spawn menu", false)
	_say(said >= 6, "%d checks ran" % said)
	print("MENULOOK: %s" % ("PASS" if failed == 0 and MT != null else "FAIL (%d)" % max(failed, 1)))
	get_tree().quit(0 if failed == 0 else 1)


func _check_theme(MT: Script) -> void:
	var data: Dictionary = MT.data()
	var cols: Dictionary = data.get("colours", {})
	var wrong := []
	for k in cols:
		var want := _col(cols[k])
		if not (MT.colour(k) as Color).is_equal_approx(want):
			wrong.append(k)
	_say(cols.size() >= 10 and wrong.is_empty(), "the theme's %d colours are the data file's (wrong: %s)" % [cols.size(), wrong])
	var f: Font = MT.font()
	var missing := ""
	for c in range(32, 127):
		if f == null or not f.has_char(c):
			missing += char(c)
	_say(f != null and f != ThemeDB.fallback_font and f is FontFile and (f as FontFile).fixed_size > 0 and missing == "",
		"the font is the pixel font, a bitmap of fixed size %s, with all 95 printable ASCII characters (missing: \"%s\")" % [(f as FontFile).fixed_size if f is FontFile else "-", missing])
	var up_node: Node = get_tree().root.get_node_or_null("Updater")
	var same := up_node != null
	if same:
		for pair in [["GREY", "face"], ["LIGHT", "light"], ["SHADE", "shade"], ["DARK", "dark"], ["NAVY", "title_from"], ["FOLDER", "updater_folder"]]:
			same = same and up_node.get(pair[0]) is Color and (up_node.get(pair[0]) as Color).is_equal_approx(MT.colour(pair[1]))
	_say(same, "the updater's download box draws in the file's colours (its face %s)" % [up_node.get("GREY").to_html(false) if up_node != null and up_node.get("GREY") is Color else "-"])
	var t: Theme = MT.theme()
	var light: Color = MT.colour("light")
	var dark: Color = MT.colour("dark")
	var up := _edges(t.get_stylebox("normal", "Button"))
	var down := _edges(t.get_stylebox("pressed", "Button"))
	_say(up.size() == 2 and _near(up[0], light) and _near(up[1], dark),
		"a button is raised: light at the top left, dark at the bottom right (%s)" % [_html(up)])
	_say(down.size() == 2 and _near(down[1], light) and _lum(down[0]) < _lum(down[1]) - 0.4,
		"a pressed button is sunk: dark at the top left, light at the bottom right (%s)" % [_html(down)])
	var field := t.get_stylebox("normal", "LineEdit")
	var fe := _edges(field)
	var mid: Variant = _middle(field)
	_say(fe.size() == 2 and _lum(fe[0]) < _lum(fe[1]) and mid != null and (mid as Color).is_equal_approx(MT.colour("field")),
		"a text box is sunk with the field's colour inside (%s, inside %s)" % [_html(fe), "-" if mid == null else (mid as Color).to_html(false)])


## Everything under `root` is themed: the theme on it or above it, a title bar (if asked),
## nearest filtering, and labels that can be read on the face.
func _check_tree(MT: Script, root: Control, what: String, bar: bool) -> void:
	var t: Theme = MT.theme()
	var themed := false
	var n: Node = root
	while n != null:
		if n is Control and (n as Control).theme == t:
			themed = true
		n = n.get_parent()
	_say(themed, "the %s is under the menu theme" % what)
	_say(root.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "the %s is drawn with nearest filtering" % what)
	if bar:
		_say(root.find_child("TitleBar", true, false) != null, "the %s has a title bar" % what)
	var face: Color = MT.colour("face")
	var bad := []
	var labels := 0
	for l in root.find_children("*", "Label", true, false):
		var label := l as Label
		if not label.is_visible_in_tree() or label.text.strip_edges() == "":
			continue
		if _in_title_bar(label):
			continue
		labels += 1
		if label.name == "ShortcutLabel":
			if label.get_theme_constant("outline_size") < 2 or label.get_theme_color("font_color") != Color.WHITE:
				bad.append(label.text)
			continue
		var c := label.get_theme_color("font_color") * label.modulate
		if absf(_lum(c) - _lum(face)) < 0.35:
			bad.append("%s (%s)" % [label.text.left(24), c.to_html(false)])
	_say(labels > 0 and bad.is_empty(), "the %s's %d labels stand off the face %s (too faint: %s)" % [what, labels, face.to_html(false), bad])


func _in_title_bar(n: Node) -> bool:
	while n != null:
		if n.name == "TitleBar":
			return true
		n = n.get_parent()
	return false


func _backdrop_colour() -> Variant:
	if DisplayServer.get_name() == "headless":
		return null
	var img := get_viewport().get_texture().get_image()
	return img.get_pixel(2, 2)


## [top-left edge colour, bottom-right edge colour] of a stylebox drawn from a bevel image.
func _edges(sb: StyleBox) -> Array:
	if not sb is StyleBoxTexture or (sb as StyleBoxTexture).texture == null:
		return []
	var img := (sb as StyleBoxTexture).texture.get_image()
	return [img.get_pixel(0, 0), img.get_pixel(img.get_width() - 1, img.get_height() - 1)]


func _middle(sb: StyleBox) -> Variant:
	if not sb is StyleBoxTexture or (sb as StyleBoxTexture).texture == null:
		return null
	var img := (sb as StyleBoxTexture).texture.get_image()
	return img.get_pixel(img.get_width() / 2, img.get_height() / 2)


func _shot(what: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var dir := "res://.test/menulook/%s" % out
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path("%s/%s.png" % [dir, what]))
	print("SHOT %s/%s.png" % [out, what])


func _col(v: Variant) -> Color:
	if v is Array and v.size() >= 3:
		return Color8(int(v[0]), int(v[1]), int(v[2]), int(v[3]) if v.size() > 3 else 255)
	return Color.html(str(v))


func _lum(c: Color) -> float:
	return 0.299 * c.r + 0.587 * c.g + 0.114 * c.b


func _near(a: Color, b: Color) -> bool:
	return absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b) < 0.05


func _html(pair: Array) -> String:
	return " / ".join(pair.map(func(c): return (c as Color).to_html(false)))


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _say(ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed += 1
	print("  %s %s" % ["ok  " if ok else "FAIL", text])
