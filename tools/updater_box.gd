extends SceneTree
## The updater's box: every line fits it, and the box fits the screen (item 219: a playtester
## "can't read the bottom window because it's covered up", and its title said no number).
##   godot --headless --path . -s tools/updater_box.gd            -> UPDATERBOX: PASS
##   ... -s tools/updater_box.gd -- --box-break                   -> FAIL (lines are no longer trimmed)
## It measures what core/updater.gd would draw, with the font it draws with; no window is opened.

const Updater := preload("res://core/updater.gd")

var fails: Array = []


func _ok(what: String, good: bool, said: String = "") -> void:
	print("  %s %s%s" % ["ok  " if good else "FAIL", what, (": " + said) if said != "" else ""])
	if not good:
		fails.append(what)


func _init() -> void:
	var u = Updater.new()
	var have := str(ProjectSettings.get_setting("application/config/version", "?"))
	var font := ThemeDB.fallback_font
	var wide := func(t: String, sz: int) -> float: return font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x

	# The title says both numbers, and fits short of the close button.
	u.set("_newest_version", "0.999")
	var title: String = u.box_title()
	_ok("the title names the version it has and the one it fetches", title.contains(have) and title.contains("0.999"), title)
	u.set("_newest_version", "")
	_ok("with the newer number unknown, the title still names this one", u.box_title().contains(have), u.box_title())

	# Every line it can show, and the longest file path a player's copy carries, in the room it is drawn in.
	var room := Updater.BOX.x - 16.0 - 12.0
	var lines := [
		["the title", "Open City: version 0.1234 to 0.12345 (a long mod name in front of it all)", Updater.BOX.x - 36.0, false],
		["a line", "the newer version was not fetched (cancelled): this is still the one you had", room, false],
		["a line", "the newer version could not be fetched: this is still the one you had", room, false],
		["a line", "Saving file 1234 of 5678 from github.com", room, false],
		["a file", "mods/a_players_own_mod_with_a_long_name/blocks/a_very_long_folder_name/and_a_longer_file_name_still_for_the_check.tscn", room, true],
		["the versions", "Version 0.1234  ->  0.12345", Updater.BOX.x - 96.0 - 24.0, false],
	]
	for row in lines:
		var got: Array = Updater.fit_line(row[1], row[2], 13, row[3])
		var w: float = wide.call(got[0], got[1])
		_ok("%s fits its %d px (%d px at size %d)" % [row[0], int(row[2]), int(w), got[1]], w <= row[2] + 0.5, got[0])
		if row[3]:
			_ok("a trimmed path keeps its end", str(got[0]).ends_with(".tscn"), got[0])
	var short: Array = Updater.fit_line("Cancel", 80.0, 13)
	_ok("a short line is left as it is", short[0] == "Cancel" and short[1] == 13)

	# The box on the screen: the logical size a window gives under project.godot's stretch
	# (canvas items, expand) and each text size, from a small window to a TV, and smaller still.
	var base := Vector2(1152, 648)
	var screens := []
	for win: Vector2 in [Vector2(1280, 720), Vector2(1366, 768), Vector2(1920, 1080), Vector2(3840, 2160), Vector2(800, 600), Vector2(640, 360)]:
		for t: float in [0.92, 1.0, 1.3, 1.6]:
			var k := minf(win.x / base.x, win.y / base.y)
			screens.append(win / k / t)
	screens.append(Vector2(300, 160))
	screens.append(Vector2(200, 400))
	var worst := 1.0
	var all_in := true
	for screen: Vector2 in screens:
		var s: float = Updater.box_scale(screen)
		worst = minf(worst, s)
		var size: Vector2 = Updater.BOX * s
		if size.x > screen.x - 2.0 * Updater.BOX_MARGIN + 0.5 or size.y > screen.y - 2.0 * Updater.BOX_MARGIN + 0.5:
			all_in = false
			print("    the box (%s) does not fit %s" % [size, screen])
	_ok("the box fits all %d screens inside its margin (the least scale %.2f)" % [screens.size(), worst], all_in)
	_ok("on a TV at the largest text size the box is drawn whole", is_equal_approx(Updater.box_scale(Vector2(3840, 2160) / (3840.0 / 1152.0) / 1.6), 1.0))
	u.free()

	print("UPDATERBOX: %s%s" % ["PASS" if fails.is_empty() else "FAIL", "" if fails.is_empty() else " (%s)" % ", ".join(fails)])
	var shots := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--pictures="):
			shots = a.get_slice("=", 1)
	if shots != "" and DisplayServer.get_name() != "headless":
		_pictures.call_deferred(shots)        # (with a window: the box itself, drawn at a few sizes, for a person to look at)
	else:
		quit(0 if fails.is_empty() else 1)


## `-- --pictures=<folder>` with a window: the box half way through a fetch, saved as
## box_<window>_<text size>.png, a long file name and both version numbers in it.
func _pictures(folder: String) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	var u = Updater.new()
	root.add_child(u)
	u.set("_newest_version", "0.999")
	u.set("to_fetch", 40)
	u.set("fetched", 17)
	u.set("_doing", "mods/a_players_own_mod_with_a_long_name/blocks/a_very_long_folder_name/and_a_longer_file_name.tscn")
	u._show_panel()
	u._tell("fetching", "Saving file 18 of 40 from github.com")
	for shot in [[Vector2i(1366, 768), 1.0], [Vector2i(1366, 768), 1.6], [Vector2i(640, 360), 1.6], [Vector2i(1920, 1080), 1.3]]:
		DisplayServer.window_set_size(shot[0])
		root.content_scale_factor = shot[1]
		for i in 8:
			await process_frame
		await RenderingServer.frame_post_draw
		var path: String = folder.path_join("box_%dx%d_%s.png" % [shot[0].x, shot[0].y, str(shot[1])])
		root.get_texture().get_image().save_png(path)
		print("UPDATERBOX picture: %s (the box at scale %.2f)" % [path.get_file(), (u.get("_panel") as Control).scale.x])
	quit(0 if fails.is_empty() else 1)
