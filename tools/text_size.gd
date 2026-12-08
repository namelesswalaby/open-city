extends Node
## Check: text big enough to read (item 216, a playtester on a TV-sized screen: "this is hard
## to read"; walaby: "it spawns small, but you can maximize it").
##     -- --host --textsize                 (headless is fine)
##     -- --host --textsize-break=scale     the text size kept but never drawn, as before item 216: must FAIL
##     -- --host --textsize-break=small     a 9-pixel line put on the HUD: must FAIL
## Every text over the game (the title menu, the how-to-play card, the options menu, the HUD,
## its hints and the person's card: every Label, Button, field and tab under main) has its
## font size read, and its height in screen pixels worked out with core/options.gd's
## text_px() at 1280x720, 1920x1080 and 3840x2160 at each text size. Floors:
##     every size, every setting           FLOOR px (the smallest that reads at a desk)
##     "normal" and up                     FLOOR_NORMAL px
##     "large" and up, 1080p and up        SOFA px (read from a sofa: a TV's 1080p at 3 m)
## And what draws it: set_text_size() moves the root's content scale by TEXT_SIZES (so a
## setting that is kept but not drawn fails), a text's real drawn height (its global
## transform's scale times the root's) at "large" is the setting's times "normal"'s, and the
## options keep the text size and the window ("maximized" when nothing is kept) through a file
## and back. Ends with TEXTSIZE: PASS or FAIL.

const Options := preload("res://core/options.gd")
const Ui := preload("res://core/ui.gd")
const SCREENS := [Vector2(1280, 720), Vector2(1920, 1080), Vector2(3840, 2160)]
const FLOOR := 12.0
const FLOOR_NORMAL := 13.0
const SOFA := 24.0
const EXPECT := 7                # checks said: a script error stops one part way, and that must not pass

var main: Node
var failed := 0
var said := 0


func run(m: Node, fault: String) -> void:
	main = m
	if fault == "scale":
		Options.fault_text_scale = true
	if fault == "small":
		var tiny := Label.new()
		tiny.text = "small print"
		tiny.add_theme_font_size_override("font_size", 9)
		main.hud.add_child(tiny)
	for i in 30:
		await get_tree().process_frame
	if main.howto != null:
		main.howto.show_card("menu")             # (its rows are built when it comes up)
		await get_tree().process_frame

	# Every text, and the smallest of them.
	var texts: Array = []
	_texts(main, texts)
	var least := 1000
	var least_at := ""
	for t: Control in texts:
		var fs := _size_of(t)
		if fs < least:
			least = fs
			least_at = str(main.get_path_to(t))
	var parts := {"title": main.start_menu, "how-to card": main.howto, "options": main.options_panel, "hud": main.hud, "person's card": main.person_card}
	var missing: Array = []
	for name in parts:
		var found: Array = []
		if parts[name] != null:
			_texts(parts[name], found)
		if found.is_empty():
			missing.append(name)
	_say(texts.size() > 40 and missing.is_empty(), "%d texts read, from every part (%s)%s" % [texts.size(), ", ".join(parts.keys()), "" if missing.is_empty() else "; none found in " + ", ".join(missing)])

	# The floors, at each screen and setting.
	var worst := ""
	var low := 0
	for screen: Vector2 in SCREENS:
		var row := PackedStringArray()
		for setting: String in Options.TEXT_NAMES:
			var px := _drawn_px(least, screen, setting)
			var floor_px := FLOOR
			if setting != "small":
				floor_px = FLOOR_NORMAL
			if (setting == "large" or setting == "larger") and screen.y >= 1080:
				floor_px = SOFA
			row.append("%s %.1f" % [setting, px])
			if px < floor_px - 0.01:
				low += 1
				if worst == "":
					worst = "%dx%d at %s: %.1f px, under %.0f" % [screen.x, screen.y, setting, px, floor_px]
		print("TEXTSIZE %dx%d smallest text (%d) drawn at: %s" % [screen.x, screen.y, least, ", ".join(row)])
	_say(low == 0, "the smallest text (font size %d, %s) at every screen and text size is over its floor (%.0f px; %.0f at normal and up; %.0f from a sofa at large and up, 1080p and up)%s" % [least, least_at, FLOOR, FLOOR_NORMAL, SOFA, "" if low == 0 else "; %d under, first %s" % [low, worst]])
	var sofa := Options.text_px(15, Vector2(1920, 1080), "large")
	_say(sofa >= SOFA, "the HUD's common size (%d) at large on a 1080p screen is %.1f px (at least %.0f)" % [Ui.SIZE, sofa, SOFA])

	# What draws it: the root's scale follows the setting, and a real text grows by it.
	var probe: Control = main.person_card._name if main.person_card != null else texts[0]
	var drawn: Dictionary = {}
	var scales: Dictionary = {}
	for setting: String in Options.TEXT_NAMES:
		Options.set_text_size(setting, false)
		await get_tree().process_frame
		scales[setting] = get_tree().root.content_scale_factor
		var root := get_tree().root      # (the stretch: the window's pixels over the canvas it lays out in)
		drawn[setting] = probe.get_global_transform_with_canvas().get_scale().y * float(root.size.y) / root.get_visible_rect().size.y * _size_of(probe)
	var follow := true
	for setting: String in Options.TEXT_NAMES:
		if absf(float(scales[setting]) - Options.text_scale(setting)) > 0.001:
			follow = false
	_say(follow, "the root's content scale follows the text size (%s)" % ", ".join(Options.TEXT_NAMES.map(func(s): return "%s %.2f" % [s, scales[s]])))
	var grew := float(drawn["large"]) / maxf(float(drawn["normal"]), 0.001)
	_say(absf(grew - Options.text_scale("large")) < 0.02, "a text on the person's card is drawn %.2f times as tall at large as at normal (the setting says %.2f)" % [grew, Options.text_scale("large")])
	Options.set_text_size("normal", false)

	# Kept: the text size and the window, through the file and back.
	var was_path := Options.path
	var was_keep := Options.keep
	var file := "user://textsize_check.cfg"
	DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	Options.path = file
	Options.start(true)
	var fresh := Options.window == "maximized" and Options.text_size == "normal"
	Options.set_text_size("larger")
	Options.set_window("fullscreen")
	Options.start(true)
	var back := Options.text_size == "larger" and Options.window == "fullscreen"
	var cfg := ConfigFile.new()
	cfg.load(file)
	cfg.set_value("look", "text_size", "enormous")
	cfg.set_value("look", "window", "sideways")
	cfg.save(file)
	Options.start(true)
	var odd := Options.text_size == "normal" and Options.window == "maximized"
	_say(fresh and back and odd, "with no file the window opens maximized at normal text (%s); larger and full screen are kept and read back (%s); a word it does not know is the shipped one (%s)" % [fresh, back, odd])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	Options.path = was_path
	Options.start(was_keep)
	_say(get_tree().root.content_scale_factor == 1.0 or Options.fault_text_scale, "back to normal once done")

	if said != EXPECT:
		_say(false, "%d checks said, %d expected (something stopped part way)" % [said, EXPECT])
	print("TEXTSIZE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## The height a font size is drawn at, as the game draws it now: text_px() with the setting the
## root's content scale says (so a setting kept but not drawn is caught here too).
func _drawn_px(font_size: int, screen: Vector2, setting: String) -> float:
	Options.set_text_size(setting, false)
	return Options.text_px(font_size, screen, "normal") * get_tree().root.content_scale_factor


func _texts(node: Node, out: Array) -> void:
	if node is SubViewport:
		return                           # (a picture drawn into the world or a map, not text over the game)
	if node is Label or node is Button or node is LineEdit or node is TextEdit or node is RichTextLabel or node is TabBar:
		out.append(node)
	for c in node.get_children():
		_texts(c, out)


func _size_of(c: Control) -> int:
	if c is RichTextLabel:
		return c.get_theme_font_size("normal_font_size")
	return c.get_theme_font_size("font_size")


func _say(ok: bool, what: String) -> void:
	said += 1
	if not ok:
		failed += 1
	print("TEXTSIZE %s: %s" % ["ok" if ok else "FAIL", what])
