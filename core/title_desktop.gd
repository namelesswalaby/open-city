extends Control
## The title desktop owns its windows. Only the selected task is visible.
const Radio := preload("res://core/radio.gd")
const MT := preload("res://core/menu_theme.gd")
const Ui := preload("res://core/ui.gd")
const Options := preload("res://core/options.gd")
var main: Node
var config: Dictionary
var game_name: String
var save_dir_before: String
var save_dir_after: String
var shortcuts := {}
var _captions := {}
var windows := {}
var tasks := {}
var active := ""
var gives_back := true            # false: a closed window gives the focus to nothing (tools/title.gd --title-break=focus)
var _openers := {}                # window -> [the window, the button] it was opened from; B goes back there
var area := Control.new()
var column := VBoxContainer.new()
var bar := PanelContainer.new()
var tabs := HBoxContainer.new()
var menu := PanelContainer.new()       # the Start menu: over the windows, and never a task on the bar
var _start_click := false
var _skip_release := false
var _shut_down := func(): get_tree().quit()
var clock := Label.new()
var background := TextureRect.new()
var _elapsed := 0.0
var camera: Camera3D
var _centre := Vector3.ZERO
var _camera_data: Dictionary
var _views: Array = []
var _view_index := 0
var _view_time := 0.0
var _next_view := -1
var _fade := ColorRect.new()
var _fading_in := false
const Figure := preload("res://core/figure.gd")
var _cast: Array = []
var _tour_anchors: Array = []
var _music_load: Thread
var _music: AudioStreamPlayer


# Read just the selected recording. The music mod is optional, and its live
# station clock and cached tracks must stay independent of the desktop loop.
func _start_music() -> void:
	var choices = config.get("title_music", [])
	if choices is Dictionary:
		choices = [choices]
	var paths: Array = []
	for song: Dictionary in choices:
		var station: Dictionary = main.radio.stations.get(song.get("station", ""), {})
		for track: Dictionary in station.get("tracks", []):
			if track["file"] == song.get("file"):
				paths.append(track["path"])
	if paths.is_empty():
		return
	_music_load = Thread.new()
	if _music_load.start(func():
		for path: String in paths:
			var stream: AudioStream = Radio._read([path])[0][0]
			if stream != null:
				return stream
		return null) != OK:
		_music_load = null


func _finish_music_load() -> void:
	var stream: AudioStream = _music_load.wait_to_finish()
	_music_load = null
	if stream == null or main.in_game or not is_visible_in_tree():
		return
	stream.set("loop", true)
	_music = AudioStreamPlayer.new()
	_music.bus = "RadioMusic"
	_music.stream = stream
	add_child(_music)
	_trim_music()
	_music.play()


# The title plays a mastered recording. RadioMusic feeds Radio, then Master.
# Keep their attenuation, but don't amplify the recording above its own peak.
func _trim_music() -> void:
	var boost := Options.value("music") + Options.value("radio") + Options.value("master")
	var trim := -maxf(0.0, boost)
	if not is_equal_approx(_music.volume_db, trim):
		_music.volume_db = trim


func _exit_tree() -> void:
	if _music_load != null:
		_music_load.wait_to_finish()


# Keep the spawn loaded while the desktop visits other parts of the region.
func _start_view() -> void:
	if main.in_game or not visible or camera != null:
		return
	_start_music()
	_camera_data = config.get("wallpaper_camera", {})
	if _camera_data.get("mode") not in ["spawn_orbit", "dolly"] or not main.map.has("spawn"):
		background.texture = _picture(Mods.dir_of("base").path_join("ui/desktop_wallpaper.png"))
		return
	var at: Array = main.map.spawn
	_centre = main.city.ground(Vector3(at[0], 0, at[2]))
	camera = Camera3D.new()
	camera.name = "DesktopCamera"
	if main.map_id == "base:region":
		_views = _camera_data.get("views", [])
		_view_index = 0
		_view_time = 0.0
		_next_view = -1
		_fading_in = _views.size() > 1
		_fade.color.a = 1.0 if _fading_in else 0.0
		_stage_view()
	var reach := minf(main.city.shell_within, float(_camera_data.get("view_limit_m", main.city.shell_within)))
	main.city.set_view_distance(reach)
	if main.haze:
		main.haze.set_view(main.city.shell_within)
	camera.fov = clampf(_camera_data.get("fov", 62.0), 1.0, 179.0)
	main.add_child(camera)
	_dolly()
	camera.make_current()
	_tick()
	background.hide()


# A bowed track, with a fixed heading. Keep travelling right through both fades.
func _dolly() -> void:
	var view: Dictionary = _views[_view_index] if not _views.is_empty() else {}
	var duration := maxf(1.0, _camera_data.get("hold_s", 20.0))
	var progress := clampf(_view_time / duration, 0.0, 1.0)
	if _views.size() < 2:
		progress = pingpong(_view_time / duration, 1.0)
	var offset: Array = view.get("eye", [28, 14, 28])
	var eye := Vector3(offset[0], offset[1], offset[2])
	var lateral := Vector3(eye.z, 0, -eye.x).normalized()
	var travel := float(view.get("travel_m", 32.0))
	var u := progress * 2.0 - 1.0
	var bow := float(view.get("curve_m", 0.0)) * u * u
	var radial := Vector3(eye.x, 0, eye.z).normalized()
	camera.position = _centre + eye + lateral * (travel * u * 0.5) + radial * bow
	camera.look_at(camera.position - eye + Vector3.UP * float(view.get("look_height_m", 4.5)))
	_move_cast()


# Only visual figures. No gameplay bodies, audio, networking or AI in the menu.
func _clear_cast() -> void:
	for actor in _cast:
		actor.body.hide()
		actor.body.queue_free()
	_cast.clear()


func _stage_view() -> void:
	_clear_cast()
	if _views.is_empty():
		return
	for path: Dictionary in _views[_view_index].get("cast", []):
		var body := Figure.new()
		var kind: String = path.get("kind", "person")
		var tint := Color.from_string(path.color, Color.WHITE)
		var colors := {"shirt": tint, "trousers": Color("33445a"), "hair": Color("372723"),
				"paint": tint, "roof": tint.darkened(0.12), "glass": Color("8fb4c878")}
		if not body.build("base:" + kind, colors, {"pick": 11 + _cast.size() * 37}):
			body.free()
			continue
		var velocity := Vector3(path.velocity[0], 0, path.velocity[1])
		body.rotation.y = atan2(velocity.x, velocity.z)
		main.add_child(body)
		var radius := float(Mods.data("vehicles").get("base:" + kind, {}).get("wheel_radius", 0.0))
		if radius > 0:
			body.set_process(false)
		_cast.append({"body": body, "path": path, "velocity": velocity, "radius": radius})


func _move_cast() -> void:
	for actor in _cast:
		var body: Node3D = actor.body
		var path: Dictionary = actor.path
		var dt := _view_time - float(path.get("at", 10.0))
		var velocity: Vector3 = actor.velocity
		var pos := Vector3(path.xz[0], 0, path.xz[1]) + velocity * dt
		body.position = main.city.ground(pos)
		if actor.radius > 0:
			var figure = actor.body
			for wheel in figure.def.get("wheels", {}):
				if figure.parts.has(wheel):
					figure.parts[wheel].rotation.x = velocity.length() * dt / actor.radius


func _view_target(index: int) -> Vector3:
	var point: Array = _views[index].get("xz", [main.map.spawn[0], main.map.spawn[2]])
	return main.city.ground(Vector3(point[0], 0, point[1]))


func _clear_tour_anchors() -> void:
	for point in _tour_anchors:
		main.city.extra_anchors.erase(point)
	_tour_anchors.clear()


func _stream_views(indices: Array) -> void:
	_clear_tour_anchors()
	for index in indices:
		var point := _view_target(index)
		if not main.city.extra_anchors.has(point):
			main.city.extra_anchors.append(point)
			_tour_anchors.append(point)


func _tour(delta: float) -> void:
	_view_time += delta
	if _views.size() < 2:
		return
	var interval := float(_camera_data.get("hold_s", 20.0))
	if _fading_in:
		_fade.color.a = move_toward(_fade.color.a, 0.0, delta / 0.8)
		_fading_in = _fade.color.a > 0.0
		return
	if _next_view < 0 and _view_time >= interval - 6.0:
		_next_view = (_view_index + 1) % _views.size()
		_stream_views([0, _view_index, _next_view])
	if _next_view < 0 or _view_time < interval - 0.8:
		return
	_fade.color.a = clampf(1.0 - (interval - _view_time) / 0.8, 0.0, 1.0)
	if _fade.color.a < 1.0:
		return
	var target := _view_target(_next_view)
	for offset in [Vector3.ZERO, Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]:
		if not main.city.ground_ready(target + offset * 85.0):
			return
	_view_index = _next_view
	_next_view = -1
	_centre = target
	_stage_view()
	_view_time = 0.0
	_fading_in = true
	_stream_views([0, _view_index] if _view_index != 0 else [])


func _stop_view() -> void:
	_clear_cast()
	_clear_tour_anchors()
	_fade.color.a = 0.0
	if _music != null:
		_music.stop()
		_music.queue_free()
		_music = null
	if camera != null:
		if camera.current:
			camera.clear_current()
		camera.queue_free()
		camera = null
		main.title_hour = -1.0
		main.apply_light(float(Rules.get_value("base:time_of_day", 13.0)))
		# A joining player may already have received a different host rule.
		main._apply_rule("base:view_distance", Rules.get_value("base:view_distance", 800.0))



func setup(m: Node) -> void:
	main = m
	name = "Desktop"
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	MT.apply(self)
	var dir := Mods.dir_of("base")
	for mod in Mods.mods:
		var path: String = mod.dir.path_join("ui/desktop_icons.json")
		if FileAccess.file_exists(path):
			var data = JSON.parse_string(FileAccess.get_file_as_string(path))
			if data is Dictionary:
				config.merge(data, true)
	# The project name still selects the save folder. Only change the running window.
	game_name = str(ProjectSettings.get_setting("application/config/name"))
	for entry in config.get("start_menu", []):
		if entry is Dictionary and entry.get("id") == "game":
			game_name = str(entry.get("label", game_name))
			break
	save_dir_before = OS.get_user_data_dir()
	get_window().title = game_name
	save_dir_after = OS.get_user_data_dir()
	if DisplayServer.get_name() != "headless":
		main.ready.connect(_start_view)
	hidden.connect(_stop_view)
	background.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	background.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	background.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(background)
	background.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_fade.color = Color(0, 0, 0, 0)
	_fade.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_fade)
	_fade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(area)
	area.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	area.add_child(column)
	column.position = Vector2(8, 6)
	column.add_theme_constant_override("separation", 4)
	_add_shortcuts(dir)
	_taskbar(dir)
	_applications()
	if "--title-break" in OS.get_cmdline_user_args():
		open_app("game")
	resized.connect(_layout)
	bar.minimum_size_changed.connect(_layout)
	_layout.call_deferred()
	shortcuts.start.call_deferred("grab_focus")


func _add_shortcuts(dir: String) -> void:
	var entries: Array = config.get("icons", []).duplicate()
	entries.sort_custom(func(a, b): return a.get("order", 0) < b.get("order", 0))
	for entry in entries:
		var id := str(entry.id)
		if id in ["game", "servers", "mods", "court", "radio"] and not shortcuts.has(id):
			_shortcut(id, str(entry.label), _picture(dir.path_join(entry.icon)))


func _picture(path: String) -> Texture2D:
	var image := Image.load_from_file(ProjectSettings.globalize_path(path))
	return ImageTexture.create_from_image(image) if image != null else null


func _shortcut(id: String, caption: String, icon: Texture2D) -> void:
	var b := Button.new()
	b.name = id.capitalize() + "Shortcut"
	b.flat = true
	b.custom_minimum_size = Vector2(190, 96)
	b.tooltip_text = caption
	column.add_child(b)
	shortcuts[id] = b
	var art := TextureRect.new()
	art.texture = icon
	art.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	art.mouse_filter = MOUSE_FILTER_IGNORE
	art.position = Vector2(63, 2)
	art.size = Vector2(64, 64)
	b.add_child(art)
	var label := Label.new()
	label.name = "ShortcutLabel"
	label.text = caption
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_color_override("font_color", Color.WHITE)
	label.add_theme_color_override("font_outline_color", Color("152030"))
	label.add_theme_constant_override("outline_size", 4)
	# The bitmap font has no outline on some renderers.
	label.add_theme_color_override("font_shadow_color", Color("101726"))
	label.add_theme_constant_override("shadow_offset_x", 2)
	label.add_theme_constant_override("shadow_offset_y", 2)
	label.add_theme_font_size_override("font_size", 12)
	label.mouse_filter = MOUSE_FILTER_IGNORE
	b.add_child(label)
	label.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	label.grow_horizontal = GROW_DIRECTION_BOTH
	label.offset_top -= 6
	label.offset_bottom -= 6
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var selection := StyleBoxFlat.new()
	selection.bg_color = Color("173c8d")
	selection.content_margin_left = 4
	selection.content_margin_right = 4
	b.focus_entered.connect(func(): label.add_theme_stylebox_override("normal", selection))
	b.focus_exited.connect(func(): label.remove_theme_stylebox_override("normal"))
	_bind_shortcut(b, id)


func _bind_shortcut(b: Button, id: String) -> void:
	b.gui_input.connect(func(event: InputEvent):
		if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			b.grab_focus()
			if event.double_click or config.get("single_click", false):
				open_app(id)
			b.accept_event()
		elif event.is_action_pressed("ui_accept"):
			open_app(id)
			b.accept_event())


func _taskbar(dir: String) -> void:
	add_child(bar)
	bar.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
	bar.grow_vertical = GROW_DIRECTION_BEGIN
	bar.add_theme_stylebox_override("panel", MT.raised(Vector2i(4, 3)))
	var row := HBoxContainer.new()
	bar.add_child(row)
	var start := Button.new()
	start.name = "Start"
	start.text = str(config.get("start_label", "Start"))
	start.icon = _picture(dir.path_join("ui/icons/shut_down.png"))
	start.expand_icon = true
	start.custom_minimum_size = Vector2(94, 32)
	row.add_child(start)
	shortcuts.start = start
	_link_tasks()
	start.toggle_mode = true               # (held down for as long as its menu is up)
	start.action_mode = BaseButton.ACTION_MODE_BUTTON_PRESS
	start.toggled.connect(func(on: bool):
		if on:
			open_start()
		else:
			close_start())
	tabs.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(tabs)
	main.status = Label.new()
	main.status.text = Net.title_note
	Net.title_note = ""
	main.edition_label = Label.new()
	main.edition_label.text = main.version_text()
	for label: Label in [main.status, main.edition_label, clock]:
		label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		label.add_theme_font_size_override("font_size", 14)
		label.add_theme_stylebox_override("normal", MT.sunken(MT.colour("face")))
		row.add_child(label)
	for label: Label in [main.status, main.edition_label]:
		label.clip_text = true
		label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		label.size_flags_horizontal = SIZE_EXPAND_FILL
	main.status.size_flags_stretch_ratio = 1.6
	_tick()


func _layout() -> void:
	area.offset_bottom = -bar.size.y
	if menu.visible:
		_place_start()
	var factor := minf(1.0, (area.size.y - 12.0) / maxf(1.0, column.get_combined_minimum_size().y))
	column.scale = Vector2.ONE * maxf(0.1, factor)


func _process(delta: float) -> void:
	if _music_load != null and not _music_load.is_alive():
		_finish_music_load()
	if main.in_game or not visible:
		return
	if _music != null:
		_trim_music()
	if camera != null:
		_tour(delta)
		_dolly()
	_elapsed += delta
	if _elapsed > 0.5:
		_elapsed = 0.0
		_tick()


func _tick() -> void:
	var time := Time.get_time_dict_from_system()
	clock.text = "%02d:%02d" % [time.hour, time.minute]
	if camera != null and not main.in_game:
		var hour := float(time.hour) + float(time.minute) / 60.0
		if main.title_hour != hour:
			main.title_hour = hour
			main.apply_light(hour, false)
	if main.status.text.is_empty() or main.status.text.begins_with("City squares"):
		var built: int = main.city._up.size()
		var waiting: int = main.city._to_build.size()
		main.status.text = "City squares  %d built  /  %d waiting" % [built, waiting]
	for label: Label in [main.status, main.edition_label]:
		label.tooltip_text = label.text


func _window(id: String, caption: String, width: int) -> VBoxContainer:
	var body := VBoxContainer.new()
	body.custom_minimum_size.x = width
	body.add_theme_constant_override("separation", 6)
	var win := MT.window(caption, body, close_app.bind(id), minimize.bind(id))
	win.name = id.capitalize() + "Window"
	win.hide()
	area.add_child(win)
	Ui.keep_fitted(win)
	windows[id] = win
	return body


func _button(body: Control, caption: String, action: Callable, key := "") -> Button:
	var b := Button.new()
	b.text = caption
	if key != "":
		b.name = key
	b.pressed.connect(action)
	body.add_child(b)
	return b


func _line(body: Control, text: String) -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_child(l)
	return l


func _applications() -> void:
	var game := _window("game", game_name + " " + main.version_text() + "  -  Sandbox Client", 410)
	game.name = "Menu"
	var title := _line(game, game_name)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 36)
	title.add_theme_color_override("font_color", Color("ffdd90"))
	title.add_theme_stylebox_override("normal", MT.sunken(Color("142538"), Vector2i(4, 12)))
	_button(game, "Single player", main._host_solo, "SoloButton")
	_button(game, "Multiplayer", open_app.bind("servers"))
	_button(game, "Mod Manager", open_app.bind("mods"))
	_button(game, "Options", _open_options, "OptionsButton")
	_button(game, "How to play", func(): main.howto.show_card("title"), "HowToButton")
	_button(game, "Quit", func(): get_tree().quit(), "QuitButton")
	var server := _window("servers", "Server Browser", 570)
	var port := HBoxContainer.new()
	server.add_child(port)
	var caption := Label.new()
	caption.text = "Port"
	port.add_child(caption)
	main.port_box = SpinBox.new()
	main.port_box.min_value = 1024
	main.port_box.max_value = 65535
	main.port_box.value = Net.PORT
	main.port_box.size_flags_horizontal = SIZE_EXPAND_FILL
	port.add_child(main.port_box)
	_button(server, "Host a game", main._host, "HostButton")
	main.address = LineEdit.new()
	main.address.text = "127.0.0.1"
	main.address.placeholder_text = "Host's address"
	server.add_child(main.address)
	var join := _button(server, "Join a game", func(): main._join(main.address.text.strip_edges()))
	# With no shortcuts above the port, Up needs a way out of the number box.
	var field: LineEdit = main.port_box.get_line_edit()
	field.focus_neighbor_top = field.get_path_to(join)
	var how := _line(server, main._how_to_play_together())
	how.add_theme_font_size_override("font_size", 14)
	var mods := _window("mods", "Mod Folder", 400)
	_line(mods, "%d loaded mods  /  %d things to spawn" % [Mods.mods.size(), Mods.defs.size()])
	var list := ItemList.new()
	list.custom_minimum_size.y = 172
	for mod in Mods.mods:
		list.add_item("%s   %s" % [mod.name, mod.version])
	mods.add_child(list)
	_button(mods, "Open mods folder", func():
		OS.shell_open(ProjectSettings.globalize_path(Mods.dir_of("base").get_base_dir())))
	var court := _window("court", "AI Court Records", 430)
	_line(court, "Municipal AI Court   /   Sentencing table")
	var rules: Dictionary = Mods.data("police").get("base:court", {}).get("court", {})
	var charges := GridContainer.new()
	charges.columns = 2
	court.add_child(charges)
	for charge in rules.get("months_each", {}):
		var l := Label.new()
		l.size_flags_horizontal = SIZE_EXPAND_FILL
		l.text = charge
		charges.add_child(l)
		var months := Label.new()
		months.text = "%d mo." % rules.months_each[charge]
		charges.add_child(months)
	_line(court, "Case files are shown at trial. No personal case history is stored here.")
	var guide := _window("radio", "Radio Guide", 420)
	_line(guide, "On the dial   /   Select a station to see its tracks.")
	var stations := OptionButton.new()
	guide.add_child(stations)
	var tracks := ItemList.new()
	tracks.custom_minimum_size.y = 210
	guide.add_child(tracks)
	stations.item_selected.connect(func(index: int):
		tracks.clear()
		var station: Dictionary = main.radio.stations[main.radio.dial[index]]
		for track in station.tracks:
			tracks.add_item(track.title))
	main.ready.connect(func():
		for station_id in main.radio.dial:
			var station: Dictionary = main.radio.stations[station_id]
			stations.add_item("%.1f FM   %s" % [station.dial, station.name])
		if stations.item_count > 0:
			stations.item_selected.emit(0))
	_start_menu()


func _strip_title() -> String:
	return str(config.get("taskbar_title", game_name)).replace("{game}", game_name)


## The Start menu: what ui/desktop_icons.json's "start_menu" lists, "-" being a line between two groups.
func _start_menu() -> void:
	menu.name = "StartMenu"
	menu.add_theme_stylebox_override("panel", MT.raised(Vector2i(3, 3)))
	menu.hide()
	menu.resized.connect(_place_start)
	add_child(menu)
	windows["start"] = menu
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 3)
	menu.add_child(row)
	var band := Control.new()
	band.custom_minimum_size.x = 30
	band.mouse_filter = MOUSE_FILTER_IGNORE
	band.draw.connect(func():
		var from := MT.colour("title_from")
		var to := MT.colour("title_to")
		var ends := PackedVector2Array([Vector2.ZERO, Vector2(band.size.x, 0), band.size, Vector2(0, band.size.y)])
		band.draw_polygon(ends, PackedColorArray([to, to, from, from]))
		var font: Font = MT.font()
		var said := _strip_title()
		var tall := 24                          # as large as the strip is wide and the words are long
		while tall > 8 and (font.get_height(tall) > band.size.x or font.get_string_size(said, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x > band.size.y - 16):
			tall -= 1
		band.draw_set_transform(Vector2((band.size.x + font.get_ascent(tall) - font.get_descent(tall)) / 2.0, band.size.y - 8), -PI / 2.0)
		band.draw_string(font, Vector2.ZERO, said, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, MT.colour("title_text")))
	row.add_child(band)
	var list := VBoxContainer.new()
	list.name = "List"
	list.add_theme_constant_override("separation", 0)
	row.add_child(list)
	var does := {"solo": main._host_solo, "options": _open_options, "help": func(): main.howto.show_card("title"),
			"quit": func(): _shut_down.call()}
	var picked := StyleBoxFlat.new()
	picked.bg_color = MT.colour("select")
	var plain := StyleBoxEmpty.new()
	for box: StyleBox in [picked, plain]:
		box.content_margin_left = 6
		box.content_margin_right = 18
	var items: Array[Button] = []
	for entry in config.get("start_menu", []):
		if not entry is Dictionary:
			list.add_child(HSeparator.new())
			continue
		var id := str(entry.get("id", ""))
		if not does.has(id) and not windows.has(id) or id == "start":
			push_warning("ui/desktop_icons.json: start_menu has no '%s' to open" % id)
			continue
		var b := Button.new()
		b.name = "Start" + id.capitalize()
		b.text = str(entry.get("label", id))
		_captions[id] = b.text
		b.icon = _picture(Mods.dir_of("base").path_join(str(entry.get("icon", ""))))
		b.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size = Vector2(210, 38)
		b.add_theme_constant_override("h_separation", 10)
		b.add_theme_stylebox_override("normal", plain)
		for state in ["hover", "focus", "pressed", "hover_pressed"]:
			b.add_theme_stylebox_override(state, picked)
		for state in ["font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
			b.add_theme_color_override(state, MT.colour("select_text"))
		b.mouse_entered.connect(b.grab_focus)      # (one line lit, whether by the mouse or the keys)
		b.pressed.connect(func():
			close_start()
			if does.has(id):
				does[id].call()
			else:
				open_app(id))
		list.add_child(b)
		items.append(b)
	for n in items.size():                         # up and down go round it, and nothing else leaves it: B or Escape does
		var b := items[n]
		b.focus_neighbor_top = b.get_path_to(items[n - 1])
		b.focus_neighbor_bottom = b.get_path_to(items[(n + 1) % items.size()])
		b.focus_neighbor_left = NodePath(".")
		b.focus_neighbor_right = NodePath(".")


func _open_options() -> void:
	main.options_panel.set_title(true)
	main.options_panel.show()
	main._focus_first(main.options_panel)


func open_start() -> void:
	# See the next click before the card can take it as a request to close.
	if main.howto.get_index() > get_parent().get_index():
		main.move_child(main.howto, get_parent().get_index())
	shortcuts.start.set_pressed_no_signal(true)
	menu.show()
	menu.reset_size()
	_place_start()
	var first := menu.find_children("Start*", "Button", true, false)
	if not first.is_empty():
		first[0].grab_focus()


## Standing on the taskbar. Its lines take their full height only once it has been drawn, so it is
## placed again whenever its size changes.
func _place_start() -> void:
	menu.scale = Vector2.ONE * minf(1.0, (area.size.y - 4.0) / maxf(1.0, menu.size.y))
	menu.position = Vector2(2, bar.position.y - menu.size.y * menu.scale.y)


func close_start(back := false) -> void:
	shortcuts.start.set_pressed_no_signal(false)
	menu.hide()
	if back and gives_back:
		shortcuts.start.grab_focus()


func _input(event: InputEvent) -> void:
	if main.in_game:
		return
	# A field in Multiplayer can take Escape before unhandled input sees it.
	if event.is_action_pressed("ui_cancel") and not main.options_panel.visible and not main.howto.visible_now():
		if menu.visible:
			close_start(true)
		elif active != "":
			close_app(active)
		else:
			return
		get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		# The first click may have put a different control under the pointer.
		if event.pressed:
			_skip_release = event.double_click and _start_click
			_start_click = shortcuts.start.get_global_rect().has_point(event.position) \
					or (menu.visible and menu.get_global_rect().has_point(event.position))
		if _skip_release:
			get_viewport().set_input_as_handled()
			return
	# A press outside the menu puts it away and still does what it was for.
	if menu.visible and event is InputEventMouseButton and event.pressed \
			and not menu.get_global_rect().has_point(event.position) and not shortcuts.start.get_global_rect().has_point(event.position):
		close_start()


func open_app(id: String) -> void:
	if id == "start":
		open_start()
		return
	if not windows.has(id):
		return
	_openers.erase(id)
	var from := get_viewport().gui_get_focus_owner()
	if active != "" and active != id:
		if from != null and windows[active].is_ancestor_of(from):
			_openers[id] = [active, from]
	if from != null and from == shortcuts.get(id):
		_openers[id] = ["", from]
	if active != "":
		windows[active].hide()
	if not tasks.has(id):
		var task := Button.new()
		task.text = _captions.get(id, shortcuts[id].tooltip_text if shortcuts.has(id) else id)
		task.clip_text = true
		task.tooltip_text = task.text
		task.size_flags_horizontal = SIZE_EXPAND_FILL
		task.toggle_mode = true
		task.pressed.connect(func():
			if active == id:
				minimize(id)
			else:
				open_app(id))
		tabs.add_child(task)
		tasks[id] = task
		_link_tasks()
	active = id
	for key in tasks:
		tasks[key].set_pressed_no_signal(key == id)
	var win: Control = windows[id]
	win.show()
	Ui.fit(win)
	_focus_in(id)


## Up and Down go round the bar and any shortcuts a mod put above it.
func _link_tasks() -> void:
	var start: Button = shortcuts.start
	var row := [start] + tabs.get_children() + column.get_children()
	for n in row.size():
		var button: Button = row[n]
		button.focus_neighbor_top = button.get_path_to(row[n - 1]) if row.size() > 1 else NodePath()
		button.focus_neighbor_bottom = button.get_path_to(row[(n + 1) % row.size()]) if row.size() > 1 else NodePath()


func _focus_in(id: String) -> void:
	var win: Control = windows[id]
	if id == "game":
		win.find_child("SoloButton", true, false).grab_focus()
	else:
		for child in win.find_children("*", "Control", true, false):
			if child.focus_mode == FOCUS_ALL:
				child.grab_focus()
				return
		# Nothing to choose in it (the court's table): a pad rests on the title bar's Close.
		var shut: Button = win.find_child("Close", true, false)
		shut.focus_mode = FOCUS_ALL
		shut.grab_focus()


func minimize(id: String) -> void:
	windows[id].hide()
	tasks[id].set_pressed_no_signal(false)
	active = ""
	if gives_back:
		# A Start menu line is hidden as soon as it opens a window.
		var opener: Array = _openers.get(id, [])
		if not opener.is_empty() and opener[1].is_visible_in_tree():
			opener[1].grab_focus()
		else:
			shortcuts.start.grab_focus()


func close_app(id: String) -> void:
	var opener: Array = _openers.get(id, [])
	minimize(id)
	_openers.erase(id)
	var task: Button = tasks[id]
	tabs.remove_child(task)
	task.queue_free()
	tasks.erase(id)
	_link_tasks()
	if gives_back and not opener.is_empty() and tasks.has(opener[0]):
		open_app(opener[0])
		if opener[1].is_visible_in_tree():
			opener[1].grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if main.in_game:
		return
	if get_viewport().gui_get_focus_owner() == null and _moves(event):
		# (after a mouse nothing may hold the focus, and then Godot has nowhere to move it from)
		if main.options_panel.visible:
			main._focus_first(main.options_panel)
		elif menu.visible:
			open_start()
		elif active != "":
			_focus_in(active)
		else:
			shortcuts.start.grab_focus()
		get_viewport().set_input_as_handled()


func _moves(event: InputEvent) -> bool:
	return ["ui_up", "ui_down", "ui_left", "ui_right", "ui_accept"].any(func(action): return event.is_action_pressed(action))
