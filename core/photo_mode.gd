extends Node
## Photo mode (pool P51; walaby: the mill is a landmark people photograph).
##
## The "photo" key (P as shipped, mods/base/controls/default.json) puts this machine into
## photo mode: the HUD is hidden, the player stands still (their keys and mouse move the
## camera instead), and a camera of photo mode's own is put where the player's was. The same
## key again saves the picture and leaves; Esc (or Start) leaves without one.
##
## In photo mode:
##   the mouse          turns the camera where it stands (as the player's own look does)
##   move keys          slide the camera; jump and crouch raise and lower it. It never goes
##                      further than "leash" metres from the player's head
##   the wheel, - and = narrow and widen the field of view (between fov_min and fov_max)
##   [ and ]            the hour, earlier and later, on the HOST only (a guest's view follows
##                      the host's clock: on a guest the hour slider is not shown)
##   Tab                the next filter
## A small panel shows the two sliders, the filter and the keys; it is hidden for the picture.
##
## The picture is this game's own frame and nothing else (the viewport's image: never a
## window, a desktop or another program): user://photos/photo_<date>_<time>.png, the game's
## own folder. Nothing is sent anywhere.
##
## The settings are a data file, photo/settings.json in a mod (a later mod's replaces an
## earlier one's):
##     { "leash": 8.0, "fov_min": 20.0, "fov_max": 100.0, "fov_step": 4.0,
##       "hour_step": 0.25, "move_speed": 4.0, "folder": "user://photos/" }
## and every other file in photo/ is a filter, drawn over the frame while it is chosen (so
## what is seen is what is saved). A mod adds a filter by adding a file:
##     { "name": "Warm", "order": 20, "tint": "#ffe2c0", "saturation": 1.1,
##       "contrast": 1.05, "brightness": 0.0, "vignette": 0.25 }
##   tint        multiplies the colour ("#ffffff" leaves it)
##   saturation  0 grey, 1 as it is, above 1 more
##   contrast    1 as it is
##   brightness  added, -1 to 1
##   vignette    how dark the corners go, 0 to 1
##
## For script mods and tests, through get_tree().current_scene.photo:
##     photo.active            in photo mode now
##     photo.enter() / photo.leave()
##     photo.shoot() -> path   (awaitable) save the picture and leave; "" if none could be made
##     photo.set_fov(f), photo.set_hour(h), photo.move_by(v), photo.choose_filter(id)
##     photo.cam               photo mode's camera while active
##     photo.last_path         the last picture's path
##     photo.note              the note taken as photo mode was entered (below)
##     photo.save_note(png) -> path  write the note beside a picture's path ("" if not written)
## `-- --photo-break` leaves the HUD up in photo mode (tools/photo.gd must FAIL).
## `-- --photo-note-break` writes no note (tools/photo.gd's N checks must FAIL).
##
## The note (item 264; walaby: photo mode hides the HUD, so a picture of a graphical fault said
## nowhere where it was): beside each photo_<date>_<time>.png, photo_<date>_<time>.json with
##   version, map, x, z, h, area, heading, hour, weather, riding ("foot" or the vehicle's id),
##   fps, worst_ms, cpu_ms, gpu_ms (null when the F3 line was not measuring it), people, cars
##   (within NOTE_NEAR metres), all as the HUD had them when P was first pressed; and camera:
##   x, z, h, heading, fov and filter as the picture was taken. Numbers and the game's own
##   words only: no file or folder of the machine, no name.

const Ui := preload("res://core/ui.gd")
const Options := preload("res://core/options.gd")
const Controls := preload("res://core/controls.gd")
const Weather := preload("res://core/weather.gd")

const SHADER := """
shader_type canvas_item;
uniform sampler2D screen_texture : hint_screen_texture, filter_linear;
uniform vec4 tint = vec4(1.0);
uniform float saturation = 1.0;
uniform float contrast = 1.0;
uniform float brightness = 0.0;
uniform float vignette = 0.0;
void fragment() {
	vec3 c = texture(screen_texture, SCREEN_UV).rgb;
	float grey = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(grey), c, saturation);
	c = (c - 0.5) * contrast + 0.5 + brightness;
	c *= tint.rgb;
	vec2 d = SCREEN_UV - vec2(0.5);
	c *= 1.0 - vignette * smoothstep(0.2, 0.75, length(d) * 1.2);
	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}
"""

const DEFAULTS := {"leash": 8.0, "fov_min": 20.0, "fov_max": 100.0, "fov_step": 4.0,
	"hour_step": 0.25, "move_speed": 4.0, "folder": "user://photos/"}
const NOTE_NEAR := 80.0       # people and cars counted within this many metres, for the note
const LOOK := 0.003            # radians a pixel of mouse movement (as core/player.gd)

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var filters: Dictionary = {}           # id -> the filter's file
var filter_ids: Array = []             # in "order", "none" first
var filter_id := "none"
var active := false
var filming := false
var clean_frame := false
var cam: Camera3D
var last_path := ""
var fov := 70.0
var note: Dictionary = {}               # taken as photo mode was entered (see the top)
var _note_broken := false

var _offset := Vector3(0.5, 0.4, 3.5)  # the camera from the player's head, in the world's axes
var _yaw := 0.0
var _pitch := 0.0
var _was_ui_open := false
var _was_mouse := Input.MOUSE_MODE_VISIBLE
var _was_cam: Camera3D
var _broken := false
var _shooting := false

var _layer: CanvasLayer                # the filter, under the panel
var _shade: ColorRect
var _panel: PanelContainer
var _fov_slider: HSlider
var _hour_slider: HSlider
var _hour_row: Control
var _filter_label: Label
var _keys_label: Label


func setup(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	filming = "--solo" in args and ("--visit" in args or "--trailer" in args) and not Net.been_to_title
	name = "Photo"
	var found: Dictionary = Mods.data("photo")
	var ids := found.keys()
	ids.sort()
	filters = {"none": {"name": "None", "order": 0}}
	for id in ids:
		if str(id).get_slice(":", 1) == "settings":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
		elif found[id] is Dictionary:
			filters[str(id).get_slice(":", 1)] = found[id]      # (a later mod's file of the same name replaces it)
	filter_ids = filters.keys()
	filter_ids.sort_custom(func(a, b):
		var oa := float(filters[a].get("order", 50))
		var ob := float(filters[b].get("order", 50))
		return oa < ob if oa != ob else str(a) < str(b))
	_broken = "--photo-break" in OS.get_cmdline_user_args()
	_note_broken = "--photo-note-break" in OS.get_cmdline_user_args()
	main.add_child(self)
	_build()


func _build() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 90
	_layer.visible = false
	add_child(_layer)
	_shade = ColorRect.new()
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = SHADER
	mat.shader = sh
	_shade.material = mat
	_shade.visible = false
	_layer.add_child(_shade)
	_panel = Ui.panel(12, 8)
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 20)
	_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_layer.add_child(_panel)
	var box := VBoxContainer.new()
	_panel.add_child(box)
	box.add_child(Ui.label("Photo mode", Ui.SIZE, Ui.TEXT))
	_fov_slider = _slider(box, "Field of view", float(conf["fov_min"]), float(conf["fov_max"]), 1.0)
	_fov_slider.value_changed.connect(func(v): set_fov(v))
	_hour_slider = _slider(box, "Hour", 0.0, 24.0, 0.25)
	_hour_row = _hour_slider.get_parent()
	_hour_slider.value_changed.connect(func(v): set_hour(v))
	_filter_label = Ui.label("", Ui.SMALL, Ui.TEXT)
	box.add_child(_filter_label)
	_keys_label = Ui.label("", Ui.SMALL, Ui.TEXT)
	box.add_child(_keys_label)


func _slider(box: Control, what: String, lo: float, hi: float, step: float) -> HSlider:
	var row := HBoxContainer.new()
	box.add_child(row)
	var l := Ui.label(what, Ui.SMALL, Ui.TEXT)
	l.custom_minimum_size.x = 120
	row.add_child(l)
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = step
	s.custom_minimum_size.x = 220
	s.focus_mode = Control.FOCUS_NONE
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE    # (the mouse turns the camera; the keys move the sliders)
	row.add_child(s)
	return s


## The keys as they are bound now (the player may have moved them: core/remap.gd).
func _keys_text() -> String:
	var k := func(a: String) -> String: return Controls.bound_text(a, "keys")
	return "%s: take the picture   Esc: leave   wheel, %s, %s: field of view   %s %s: hour   %s: filter" % [
		k.call("photo"), k.call("photo_zoom_in"), k.call("photo_zoom_out"), k.call("photo_earlier"), k.call("photo_later"), k.call("photo_filter")]


## May photo mode start now? In a game, with no menu open, and a player to stand round.
func can_enter() -> bool:
	return main.get("in_game") == true and main.local_player() != null and not Net.ui_open


func enter() -> bool:
	if active or not can_enter():
		return false
	var me: Node3D = main.local_player()
	note = _take_note()                 # (before anything of photo mode's own is drawn or counted)
	active = true
	_was_ui_open = Net.ui_open
	_was_mouse = Input.mouse_mode
	Net.ui_open = true                  # (the player's own keys and mouse stand still: core/player.gd reads it)
	_was_cam = get_viewport().get_camera_3d()
	cam = Camera3D.new()
	cam.name = "PhotoCamera"
	cam.far = 2500.0
	add_child(cam)
	var head := _head()
	if _was_cam != null:
		cam.global_transform = _was_cam.global_transform
		fov = _was_cam.fov
		_offset = cam.global_position - head
	else:                               # (no camera of the player's: a run with no window)
		var back := me.global_transform.basis.z
		_offset = back * 3.5 + Vector3(0, 0.4, 0) + me.global_transform.basis.x * 0.5
		fov = 70.0
	_offset = _offset.limit_length(float(conf["leash"]))
	var look := -_offset.normalized()
	_yaw = atan2(-look.x, -look.z)
	_pitch = asin(clampf(look.y, -1.0, 1.0))
	cam.make_current()
	set_fov(fov)
	_hour_row.visible = multiplayer.is_server()
	_hour_slider.set_value_no_signal(float(Rules.get_value("base:time_of_day", 13.0)))
	_show_filter()
	_keys_label.text = _keys_text()
	_layer.visible = true
	_panel.visible = not clean_frame
	if filming and Net.solo:
		_film_readout()
	_hide_hud()
	if DisplayServer.get_name() != "headless" and not Net.no_capture:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	Net.look_from = Time.get_ticks_msec() + 200
	Hooks.emit("photo_mode", {"active": true})
	return true


func leave() -> void:
	if not active:
		return
	active = false
	_layer.visible = false
	if cam != null:
		cam.queue_free()
		cam = null
	# Back to the camera that was in use, unless the view it belonged to ended meanwhile (a ride's
	# cinematic camera, core/cine_cam.gd, whose "on" went false): then the player's own (item 295).
	var back: Camera3D = _was_cam if _was_cam != null and is_instance_valid(_was_cam) else null
	if back != null and back.get_parent() != null and back.get_parent().get("on") == false:
		back = null
	var me: Node = main.local_player()
	if back == null and me != null and is_instance_valid(me) and me.get("cam") != null:
		back = me.cam
	if back != null:
		back.make_current()
	main.hud.visible = main.get("in_game") == true and not clean_frame
	Net.ui_open = _was_ui_open
	Net.look_from = Time.get_ticks_msec() + 200
	if DisplayServer.get_name() != "headless" and not Net.no_capture:
		Input.mouse_mode = _was_mouse
	Hooks.emit("photo_mode", {"active": false})


func _hide_hud() -> void:
	if not _broken:
		main.hud.visible = false


func _head() -> Vector3:
	var me: Node3D = main.local_player()
	return me.global_position + Vector3(0, 1.6, 0) if me != null else Vector3.ZERO


## Slide the camera by v metres (world axes), kept within the leash round the player's head.
func move_by(v: Vector3) -> void:
	_offset = (_offset + v).limit_length(float(conf["leash"]))


func set_fov(f: float) -> void:
	fov = clampf(f, float(conf["fov_min"]), float(conf["fov_max"]))
	if cam != null:
		cam.fov = fov
	_fov_slider.set_value_no_signal(fov)


## The hour, on the host only (it is the game's clock, for everyone). False on a guest.
func set_hour(h: float) -> bool:
	if not multiplayer.is_server():
		return false
	var hour := fposmod(h, 24.0)
	Rules.set_value("base:time_of_day", hour)
	_hour_slider.set_value_no_signal(hour)
	return true


func choose_filter(id: String) -> bool:
	if not filters.has(id):
		return false
	filter_id = id
	_show_filter()
	return true


func _show_filter() -> void:
	var f: Dictionary = filters.get(filter_id, {})
	_filter_label.text = "Filter: %s" % str(f.get("name", filter_id))
	_shade.visible = filter_id != "none"
	var mat := _shade.material as ShaderMaterial
	mat.set_shader_parameter("tint", Color.html(str(f.get("tint", "#ffffff"))) if Color.html_is_valid(str(f.get("tint", "#ffffff"))) else Color.WHITE)
	mat.set_shader_parameter("saturation", float(f.get("saturation", 1.0)))
	mat.set_shader_parameter("contrast", float(f.get("contrast", 1.0)))
	mat.set_shader_parameter("brightness", float(f.get("brightness", 0.0)))
	mat.set_shader_parameter("vignette", clampf(float(f.get("vignette", 0.0)), 0.0, 1.0))


## Save the picture (this game's frame alone, the panel hidden, the filter kept) and leave.
## Its path, or "" if none could be made (no picture is drawn in a run with no window).
func shoot() -> String:
	if not active or _shooting:
		return ""
	_shooting = true
	_panel.visible = false
	var path := ""
	var img: Image = null
	if DisplayServer.get_name() == "headless":
		await get_tree().process_frame          # (nothing is drawn with no window: no picture to save)
	else:
		await RenderingServer.frame_post_draw   # (a frame drawn with the panel gone)
		await RenderingServer.frame_post_draw
		var tex := get_viewport().get_texture()
		img = tex.get_image() if tex != null else null
	if img != null and not img.is_empty():
		var folder := str(conf["folder"])
		if not folder.begins_with("user://"):
			folder = DEFAULTS["folder"]            # (the game's own folder, and nowhere else)
		DirAccess.make_dir_recursive_absolute(folder)
		var stamp := Time.get_datetime_string_from_system().replace(":", "").replace("-", "").replace("T", "_")
		path = folder.path_join("photo_%s.png" % stamp)
		var n := 1
		while FileAccess.file_exists(path):
			n += 1
			path = folder.path_join("photo_%s_%d.png" % [stamp, n])
		if img.save_png(path) != OK:
			path = ""
		else:
			save_note(path)
	_shooting = false
	last_path = path
	if path != "":
		main.toast("Picture saved: %s" % path.get_file())
	else:
		main.toast("No picture could be made")
	leave()
	return path


## What the HUD's line had as P was first pressed, and where (see the top).
func _take_note() -> Dictionary:
	var info: Node = main.get("play_info")
	var me: Node3D = main.local_player()
	var n := {"version": str(ProjectSettings.get_setting("application/config/version", "")),
		"map": str(main.get("map_id"))}
	if info != null:
		info._sample(true)
		var where := " · ".join([str(info.district_name), str(info.place)].filter(func(w: String) -> bool: return w != ""))
		n.merge({"x": snappedf(info.pos.x, 0.1), "z": snappedf(info.pos.z, 0.1), "h": snappedf(info.pos.y, 0.1),
			"area": where if where != "" else "open country", "heading": roundi(info.heading),
			"hour": snappedf(float(info.hour), 0.01), "weather": str(info.weather), "riding": str(info.riding),
			"fps": roundi(info.fps), "worst_ms": snappedf(info.worst_ms, 0.1)})
		var gpu = null
		if info.get("_gpu_on") == true:
			gpu = snappedf(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()), 0.1)
		n["gpu_ms"] = gpu
	n["cpu_ms"] = snappedf(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, 0.1)
	var at: Vector3 = me.global_position if me != null else Vector3.ZERO
	var own = me.get("vehicle") if me != null else null
	var r2 := NOTE_NEAR * NOTE_NEAR
	var counts := {"npcs": 0, "vehicles": 0}
	for group in counts:
		for t in get_tree().get_nodes_in_group(group):
			if t is Node3D and t != own and (t as Node3D).global_position.distance_squared_to(at) < r2:
				counts[group] += 1
	n["people"] = counts["npcs"]
	n["cars"] = counts["vehicles"]
	return n


## Write the note beside the picture at `png` (its .json); its path, or "" if not written.
func save_note(png: String) -> String:
	if _note_broken or not png.begins_with("user://"):
		return ""
	var n := note.duplicate()
	if cam != null:
		var fwd := -cam.global_basis.z
		n["camera"] = {"x": snappedf(cam.global_position.x, 0.1), "z": snappedf(cam.global_position.z, 0.1),
			"h": snappedf(cam.global_position.y, 0.1), "heading": roundi(fposmod(rad_to_deg(atan2(fwd.x, -fwd.z)), 360.0)),
			"fov": snappedf(fov, 0.1), "filter": filter_id}
	var path := png.get_basename() + ".json"
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return ""
	f.store_string(JSON.stringify(n, "\t", false))
	f.close()
	return path


## Solo takes use the game's existing hold and clock. Nothing pauses the action,
## changes the camera or sends an override to a multiplayer session.
func _film_key(key: InputEventKey) -> bool:
	if not key.pressed or key.alt_pressed or key.ctrl_pressed or key.meta_pressed or Controls.listening:
		return false
	if not Net.solo or not multiplayer.is_server() or (Net.ui_open and not active):
		return false
	if key.is_action_pressed("photo_clean"):
		if key.echo:
			return true
		clean_frame = not clean_frame
		main.hud.visible = not active and not clean_frame
		_panel.visible = active and not clean_frame
	elif key.is_action_pressed("photo_weather"):
		if key.echo:
			return true
		var count := (Weather.files()["states"].get("states", {}) as Dictionary).size()
		if count == 0:
			return false
		var current := Weather.hold_number(str(Weather.now().get("state", "clear")))
		var step := -1 if key.shift_pressed else 1
		Rules.set_value(Weather.RULE, true)
		Rules.set_value(Weather.HOLD, 1 + posmod(current - 1 + step, count))
	else:
		var earlier := key.is_action_pressed("photo_earlier", true)
		if not earlier and not key.is_action_pressed("photo_later", true):
			return false
		var hours := 1.0 if key.shift_pressed else float(conf["hour_step"])
		Rules.set_value("base:day_length", 0.0)
		set_hour(float(Rules.get_value("base:time_of_day", 13.0)) + (-hours if earlier else hours))
	_film_readout()
	return true


func _film_readout() -> void:
	var state := str(Weather.now().get("state", "clear"))
	var states: Dictionary = Weather.files()["states"].get("states", {})
	var title := str(states.get(state, {}).get("name", state))
	var minutes := posmod(roundi(float(Rules.get_value("base:time_of_day", 13.0)) * 60.0), 1440)
	var line := "F2  %s    [ ]  %02d:%02d    F4  Clean frame" % [title, floori(minutes / 60.0), minutes % 60]
	main.status_line("filming", line, Ui.TEXT, Ui.SMALL)
	if active:
		_keys_label.text = line + "\n" + _keys_text()


func _input(event: InputEvent) -> void:
	if main == null or main.get("in_game") != true:
		return
	if filming and not _shooting and event is InputEventKey and _film_key(event):
		get_viewport().set_input_as_handled()
		return
	if not active:
		if InputMap.has_action("photo") and event.is_action_pressed("photo") and not event.is_echo() and can_enter():
			enter()
			get_viewport().set_input_as_handled()
		return
	if _shooting:
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("photo") and not event.is_echo():
		shoot()
	elif event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel"):
		leave()
	elif event is InputEventMouseMotion:
		if Time.get_ticks_msec() >= Net.look_from:
			_yaw -= event.screen_relative.x * LOOK * Options.mouse_look
			_pitch = clampf(_pitch - event.screen_relative.y * LOOK * Options.mouse_look, -1.4, 1.4)
	elif event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		set_fov(fov + (-1.0 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0) * float(conf["fov_step"]))
	elif event.is_action_pressed("photo_zoom_in", true):
		set_fov(fov - float(conf["fov_step"]))
	elif event.is_action_pressed("photo_zoom_out", true):
		set_fov(fov + float(conf["fov_step"]))
	elif event.is_action_pressed("photo_earlier", true):
		set_hour(float(Rules.get_value("base:time_of_day", 13.0)) - float(conf["hour_step"]))
	elif event.is_action_pressed("photo_later", true):
		set_hour(float(Rules.get_value("base:time_of_day", 13.0)) + float(conf["hour_step"]))
	elif event.is_action_pressed("photo_filter") and not event.is_echo():
		choose_filter(filter_ids[(filter_ids.find(filter_id) + 1) % filter_ids.size()])
	get_viewport().set_input_as_handled()     # (nothing else hears a key in photo mode)


func _process(delta: float) -> void:
	if not active:
		return
	var me: Node3D = main.local_player()
	if me == null or not is_instance_valid(me) or main.get("in_game") != true:
		leave()
		return
	_hide_hud()                           # (anything that shows it again is overruled)
	var fwd := Vector3(-sin(_yaw), 0, -cos(_yaw))
	var right := Vector3(cos(_yaw), 0, -sin(_yaw))
	var v := Vector3.ZERO
	if not _shooting:
		v += fwd * (Input.get_action_strength("move_fwd") - Input.get_action_strength("move_back"))
		v += right * (Input.get_action_strength("move_right") - Input.get_action_strength("move_left"))
		v.y += Input.get_action_strength("jump") - Input.get_action_strength("crouch")
	if v != Vector3.ZERO:
		move_by(v.limit_length(1.0) * float(conf["move_speed"]) * delta)
	cam.global_position = _head() + _offset
	cam.global_rotation = Vector3(_pitch, _yaw, 0)
