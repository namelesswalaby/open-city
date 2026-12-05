extends Node
## Development tool: the options menu and the levels it keeps (core/options.gd).
##     -- --host --options
## The buses and where they sit as shipped; a level moves its buses and the bottom of the
## slider mutes them; the radio's own volume and the menu's "Radio" are one number; the
## levels are written to a file and read back (a file of the test's own: the player's is
## not touched, and a test run does not read it); Esc opens the menu and closes it; a
## gunshot plays on the "Effects" bus. With a window it saves .test/options/menu.png.
## Ends with OPTIONS: PASS or FAIL.

const Options := preload("res://core/options.gd")

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await _wait(1.0)
	var real := FileAccess.get_modified_time(Options.PATH) if FileAccess.file_exists(Options.PATH) else 0
	var cars_base: float = main.car_sound.volume_db

	_say(not Options.keep and Options.values == Options.SHIPPED, "a test run starts from the shipped levels and will not write the file (%s)" % [Options.values])
	_say(_db("Master") == 0.0 and _db("Radio") == -5.0 and _db("RadioOutside") == -9.0 and _db("Cars") == cars_base and _db("Effects") == 0.0 and _db("Voices") == 0.0,
		"as shipped: master %+.0f, radio %+.0f (heard from outside %+.0f), cars %+.0f, effects %+.0f, voices %+.0f dB" % [_db("Master"), _db("Radio"), _db("RadioOutside"), _db("Cars"), _db("Effects"), _db("Voices")])

	Options.set_value("cars", -10.0)
	Options.set_value("effects", 4.0)
	Options.set_value("voices", -20.0)
	Options.set_value("master", -6.0)
	_say(_db("Cars") == cars_base - 10.0 and _db("Effects") == 4.0 and _db("Voices") == -20.0 and _db("Master") == -6.0 and _db("Radio") == -5.0,
		"each level moves its own bus and no other: cars %+.0f (10 under its %+.0f), effects %+.0f, voices %+.0f, master %+.0f, radio still %+.0f" % [_db("Cars"), cars_base, _db("Effects"), _db("Voices"), _db("Master"), _db("Radio")])
	Options.set_value("voices", -500.0)
	Options.set_value("effects", 500.0)
	_say(Options.value("voices") == Options.LEAST and _muted("Voices") and not _muted("Effects") and Options.value("effects") == Options.MOST and Options.text_of(Options.LEAST) == "off",
		"a level stops at %.0f, where it is muted and reads 'off', and at %+.0f" % [Options.LEAST, Options.MOST])
	Options.set_value("voices", 0.0)
	_say(not _muted("Voices") and _db("Voices") == 0.0, "brought back up, it sounds again")

	main.radio.set_volume(-12.0)
	var from_car: bool = Options.value("radio") == -12.0 and _db("Radio") == -12.0 and _db("RadioOutside") == -16.0
	Options.set_value("radio", Options.LEAST)
	_say(from_car and _muted("Radio") and _muted("RadioOutside"), "the radio's volume keys and the menu's Radio level are one number (-12 from the car: %s), and at the bottom both radio buses are muted" % from_car)

	# --- kept between runs: in a file of the test's own ---
	Options.path = "user://options_test.cfg"
	Options.keep = true
	var writes: int = Options.writes
	Options.set_value("radio", -8.0)
	Options.set_value("cars", -3.0)
	var wrote: int = Options.writes - writes
	Options.values = Options.SHIPPED.duplicate()
	Options.start(true)
	_say(wrote == 2 and Options.value("radio") == -8.0 and Options.value("cars") == -3.0 and Options.value("master") == -6.0 and _db("Radio") == -8.0,
		"levels are written when they change (%d writes) and read back at the start: radio %+.0f, cars %+.0f, master %+.0f" % [wrote, Options.value("radio"), Options.value("cars"), Options.value("master")])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Options.path))
	Options.path = Options.PATH
	Options.start(false)
	var real_after := FileAccess.get_modified_time(Options.PATH) if FileAccess.file_exists(Options.PATH) else 0
	_say(real == real_after and Options.values == Options.SHIPPED, "the player's own file was not touched (changed at %d before, %d after)" % [real, real_after])

	# --- the menu ---
	var panel: Control = main.options_panel
	var was_open: bool = panel.visible or Net.ui_open
	await _esc()
	var opened: bool = panel.visible and Net.ui_open
	panel._sliders["cars"].value = -7.0
	var slid: bool = Options.value("cars") == -7.0 and panel._readouts["cars"].text == "-7 dB"
	main.radio.set_volume(-15.0)
	await _wait(0.2)
	var followed: bool = panel._sliders["radio"].value == -15.0 and panel._readouts["radio"].text == "-15 dB"
	panel._sliders["radio"].value = -11.0
	main.radio.set_volume(Options.value("radio") + main.radio.VOLUME_STEP)
	followed = followed and Options.value("radio") == -9.0 and main.radio.volume_db == -9.0
	if DisplayServer.get_name() != "headless":
		var dir := ProjectSettings.globalize_path("res://.test/options")
		DirAccess.make_dir_recursive_absolute(dir)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join("menu.png"))
	var screen: Vector2 = get_viewport().get_visible_rect().size
	var in_view: bool = Rect2(Vector2.ZERO, screen).encloses(panel.get_global_rect()) and panel.get_global_rect().get_center().distance_to(screen * 0.5) < 4.0
	await _esc()
	_say(not was_open and opened and in_view and slid and followed and not panel.visible and not Net.ui_open,
		"Esc opens the options in the middle of the screen (at %s) and frees the mouse (%s); a slider moves its level and its readout (%s); the radio turned down from the car shows there at once (%s); Esc closes it" % [panel.get_global_rect(), opened, slid, followed])
	main.spawn_menu.show()
	await _esc()
	_say(not panel.visible and not main.spawn_menu.visible and not Net.ui_open, "with another menu open, Esc closes that one and does not open the options")
	for group in Options.SHIPPED:
		Options.set_value(group, Options.SHIPPED[group])

	# --- what plays where ---
	var me: Node3D = main.local_player()
	var before: Array = main.combat._fx.get_children()
	main.combat.shoot("base:pistol", me.global_position + Vector3.UP * 1.4, me.global_position + Vector3(0, 1.4, -40), me.peer_id, [me.get_rid()])
	var shot_bus := "none"
	for node in main.combat._fx.get_children():
		if node is AudioStreamPlayer3D and not before.has(node):
			shot_bus = str(node.bus)
	_say(shot_bus == "Effects" or (DisplayServer.get_name() == "headless" and shot_bus == "none"), "a pistol shot plays on the Effects bus (on '%s')" % shot_bus)
	print("OPTIONS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _db(bus_name: String) -> float:
	return snappedf(AudioServer.get_bus_volume_db(AudioServer.get_bus_index(bus_name)), 0.01)


func _muted(bus_name: String) -> bool:
	return AudioServer.is_bus_mute(AudioServer.get_bus_index(bus_name))


func _esc() -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = "ui_cancel"
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(0.1)


func _say(ok: bool, what: String) -> void:
	print("OPTIONS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
