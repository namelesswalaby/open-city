extends Node
## Development tool: the options menu, its mixer and the levels it keeps (core/options.gd).
##     -- --host --options
## Every mixer bus is there, under its parent, where it sits as shipped; each level moves
## its own buses and no other, and the bottom of a slider mutes them; the radio's own
## volume and the menu's "Radio" are one number; a radio track plays on the music or the
## hosts bus by its kind; the levels are written to a file and read back, a file from
## before the mixer too (a file of the test's own: the player's is not touched, and a test
## run does not read it); Esc opens the menu on its Sound tab, with a slider for every
## level, and closes it; and no sound plays outside the mixer: every sound player the code
## makes names a mixer bus (read from the scripts), and every one in the running game is
## on one; the mouse look speed changes how far a real mouse movement turns the view, by its slider too, and is
## kept (made fault: --options-break=mouse). With a window it saves .test/options/menu.png,
## game.png and game_large.png.
## Ends with OPTIONS: PASS or FAIL.

const Options := preload("res://core/options.gd")
const Radio := preload("res://core/radio.gd")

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

	# --- the buses as shipped ---
	var parents := {"Cars": "Master", "Effects": "Master", "Radio": "Master", "RadioOutside": "Master",
		"RadioMusic": "Radio", "RadioHosts": "Radio", "RadioOutsideMusic": "RadioOutside", "RadioOutsideHosts": "RadioOutside"}
	for b in Options.CAR_BUSES:
		parents[b] = "Cars"
	for b in ["Gunfire", "Explosions", "Voices", "Foley", "Ambience"]:
		parents[b] = "Effects"
	var shipped := {"Cars": cars_base, "Radio": -5.0, "RadioOutside": -9.0}
	var wrong: Array = []
	for b: String in Options.mixer_buses():
		var i := AudioServer.get_bus_index(b)
		if i == -1:
			wrong.append("%s missing" % b)
			continue
		if str(AudioServer.get_bus_send(i)) != str(parents.get(b, "?")):
			wrong.append("%s sends to %s" % [b, AudioServer.get_bus_send(i)])
		if _db(b) != float(shipped.get(b, 0.0)) or _muted(b):
			wrong.append("%s at %+.1f dB%s" % [b, _db(b), " (muted)" if _muted(b) else ""])
	_say(wrong.is_empty() and Options.mixer_buses().size() == 17 and Options.MIX.size() == 13,
		"%d buses for %d levels, each under its parent and where it sits as shipped (cars %+.0f, radio -5, from outside -9, the rest 0)%s" % [Options.mixer_buses().size(), Options.MIX.size(), cars_base, "" if wrong.is_empty() else ": " + ", ".join(wrong)])

	# --- each level moves its own buses and no other ---
	var before := _levels()
	wrong = []
	for row in Options.MIX:
		var group: String = row[0]
		Options.set_value(group, Options.value(group) - 10.0)
		var now := _levels()
		for b: String in now:
			var moved: bool = not is_equal_approx(now[b], before[b])
			var should: bool = b in row[2]
			if moved != should or (should and not is_equal_approx(now[b], before[b] - 10.0)):
				wrong.append("%s moved %s" % [group, b])
		if group == "master" and not is_equal_approx(AudioServer.get_bus_volume_db(0), -10.0):
			wrong.append("master is at %+.1f" % AudioServer.get_bus_volume_db(0))
		Options.set_value(group, Options.SHIPPED[group])
	_say(wrong.is_empty() and _levels() == before, "each of the %d levels, 10 dB down, moves its own buses by 10 and no other bus%s" % [Options.MIX.size(), "" if wrong.is_empty() else ": " + ", ".join(wrong)])

	Options.set_value("voices", -500.0)
	Options.set_value("gunfire", 500.0)
	Options.set_value("hosts", Options.LEAST)
	_say(Options.value("voices") == Options.LEAST and _muted("Voices") and not _muted("Gunfire") and Options.value("gunfire") == Options.MOST
		and _muted("RadioHosts") and _muted("RadioOutsideHosts") and not _muted("RadioMusic") and not _muted("Effects") and Options.text_of(Options.LEAST) == "off",
		"a level stops at %.0f, where it is muted and reads 'off' (voices; the radio hosts inside and out, the music still on; their parents not muted), and at %+.0f" % [Options.LEAST, Options.MOST])
	for g in ["voices", "gunfire", "hosts"]:
		Options.set_value(g, 0.0)
	_say(not _muted("Voices") and _db("Voices") == 0.0 and not _muted("RadioHosts"), "brought back up, they sound again")

	main.radio.set_volume(-12.0)
	var from_car: bool = Options.value("radio") == -12.0 and _db("Radio") == -12.0 and _db("RadioOutside") == -16.0
	Options.set_value("radio", Options.LEAST)
	_say(from_car and _muted("Radio") and _muted("RadioOutside"), "the radio's volume keys and the menu's Radio level are one number (-12 from the car: %s), and at the bottom both radio buses are muted" % from_car)
	Options.set_value("radio", Options.SHIPPED["radio"])

	# --- the radio's music and its hosts ---
	var rules: bool = Radio.kind_of({"kind": "hosts"}, {}, "S") == "hosts" and Radio.kind_of({"by": "S"}, {}, "S") == "hosts" \
		and Radio.kind_of({"by": "S", "kind": "music"}, {}, "S") == "music" and Radio.kind_of({"by": "X"}, {"kind": "hosts"}, "S") == "hosts" \
		and Radio.kind_of({"by": "X"}, {}, "S") == "music" and Radio.kind_of({}, {"kind": "nonsense"}, "S") == "music"
	var counts := {}
	for id in main.radio.stations:
		for t: Dictionary in main.radio.stations[id]["tracks"]:
			var key := "%s %s" % [id, t["kind"]]
			counts[key] = int(counts.get(key, 0)) + 1
	# (walaby, 2026-12-23: Claude Radio is off the dial, as Claudia's station was before it. The talk left is the
	# example station's notice.)
	var off_dial: bool = not main.radio.stations.has("base:claudia") and not main.radio.stations.has("base:claude_radio")
	var music := 0
	var hosts := 0
	for key: String in counts:
		if key.ends_with(" hosts"):
			hosts += int(counts[key])
		else:
			music += int(counts[key])
	var both: bool = hosts > 0 and music > 0
	var buses: bool = main.radio.bus_for(main.radio._inside, "hosts") == "RadioHosts" and main.radio.bus_for(main.radio._inside, "music") == "RadioMusic" \
		and main.radio.bus_for(main.radio._outside[0], "hosts") == "RadioOutsideHosts" and main.radio.bus_for(main.radio._outside[0], "music") == "RadioOutsideMusic"
	_say(rules and off_dial and both and buses, "a track is music or hosts by its own kind, its station's, or being by the station (%s); Claude Radio and Claudia's station are off the dial (%s); the dial has both, %d music and %d talk; each kind has its own bus, inside and outside (%s)" % [rules, off_dial, music, hosts, buses])

	# --- kept between runs: in a file of the test's own ---
	Options.path = "user://options_test.cfg"
	Options.keep = true
	var writes: int = Options.writes
	Options.set_value("radio", -8.0)
	Options.set_value("sirens", -3.0)
	Options.set_value("master", -6.0)
	var wrote: int = Options.writes - writes
	Options.values = Options.SHIPPED.duplicate()
	Options.start(true)
	_say(wrote == 3 and Options.value("radio") == -8.0 and Options.value("sirens") == -3.0 and Options.value("master") == -6.0 and _db("Radio") == -8.0 and _db("Sirens") == -3.0 and Options.value("horns") == 0.0,
		"levels are written when they change (%d writes) and read back at the start: radio %+.0f, sirens %+.0f (bus %+.0f), master %+.0f, horns untouched %+.0f" % [wrote, Options.value("radio"), Options.value("sirens"), _db("Sirens"), Options.value("master"), Options.value("horns")])
	var old := ConfigFile.new()          # a player's file from before the mixer
	old.set_value("volume", "master", -2.0)
	old.set_value("volume", "cars", -7.0)
	old.set_value("volume", "effects", -4.0)
	old.set_value("volume", "voices", -1.0)
	old.save(Options.path)
	Options.start(true)
	var carried: bool = Options.value("master") == -2.0 and Options.value("voices") == -1.0 and Options.value("music") == 0.0
	for g in Options.OLD["cars"]:
		carried = carried and Options.value(g) == -7.0
	for g in Options.OLD["effects"]:
		carried = carried and Options.value(g) == -4.0
	_say(carried and _db("Engines") == -7.0 and _db("Foley") == -4.0 and _db("Ambience") == -4.0, "a file from before the mixer is read into the levels that replaced its own (cars -7 into engines, sirens, horns, tyres; effects -4 into gunfire, explosions, footsteps, ambience): %s" % [Options.values])
	# (item 238: "Footsteps, city air" was one level, "foley"; a file from then has it read into both)
	var one := ConfigFile.new()
	one.set_value("volume", "foley", -6.0)
	one.set_value("volume", "voices", -1.0)
	one.save(Options.path)
	Options.start(true)
	var into_both: bool = Options.value("foley") == -6.0 and Options.value("ambience") == -6.0 and _db("Foley") == -6.0 and _db("Ambience") == -6.0
	var read_as := [Options.value("foley"), _db("Ambience")]
	one.set_value("volume", "ambience", -2.0)
	one.save(Options.path)
	Options.start(true)
	var apart: bool = Options.value("foley") == -6.0 and Options.value("ambience") == -2.0 and _db("Ambience") == -2.0
	_say(into_both and apart, "a file from before Ambience had its own level (foley -6 only) is read into both footsteps and ambience (%s: foley %+.0f, ambience %+.0f on the bus); once the file has both they stay apart (%s)" % [into_both, read_as[0], read_as[1], apart])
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
	var tab_ok: bool = panel.tabs.get_tab_count() == 3 and panel.tabs.current_tab == 0 and panel.tabs.get_tab_title(0) == "Sound" and panel.tabs.get_tab_title(2) == "Keys"      # (Keys: core/remap.gd, tools/remap.gd)
	var rows_ok: bool = panel._sliders.size() == Options.MIX.size()
	for row in Options.MIX:
		rows_ok = rows_ok and panel._sliders.has(row[0]) and panel._sliders[row[0]].is_visible_in_tree()
	panel._sliders["explosions"].value = -7.0
	var slid: bool = Options.value("explosions") == -7.0 and panel._readouts["explosions"].text == "-7 dB" and _db("Explosions") == -7.0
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
	panel.tabs.current_tab = 1
	await _wait(0.1)
	if DisplayServer.get_name() != "headless":      # (the mouse look speed is on this tab)
		await _wait(0.2)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://.test/options/game.png"))
		Options.set_text_size("large")      # (and with Large text, which leaves less room)
		await _wait(0.3)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://.test/options/game_large.png"))
		Options.set_text_size("normal")
		await _wait(0.2)
	var game_ok: bool = panel._run_box.is_visible_in_tree() and not panel._sliders["master"].is_visible_in_tree()
	panel.tabs.current_tab = 0
	await _esc()
	_say(not was_open and opened and tab_ok and rows_ok and in_view and slid and followed and game_ok and not panel.visible and not Net.ui_open,
		"Esc opens the options in the middle of the screen (at %s, the screen %s) and frees the mouse (%s), on the Sound tab (%s) with a slider for each of the %d levels (%s); a slider moves its level, its readout and its bus (%s); the radio turned down from the car shows there at once (%s); the Game tab holds the rest (%s); Esc closes it" % [panel.get_global_rect(), screen, opened, tab_ok, Options.MIX.size(), rows_ok, slid, followed, game_ok])
	main.spawn_menu.show()
	await _esc()
	_say(not panel.visible and not main.spawn_menu.visible and not Net.ui_open, "with another menu open, Esc closes that one and does not open the options")
	for group in Options.SHIPPED:
		Options.set_value(group, Options.SHIPPED[group])

	# --- no sound outside the mixer ---
	var me: Node3D = main.local_player()
	var fx_before: Array = main.combat._fx.get_children()
	main.combat.shoot("base:pistol", me.global_position + Vector3.UP * 1.4, me.global_position + Vector3(0, 1.4, -40), me.peer_id, [me.get_rid()])
	var shot_bus := "none"
	for node in main.combat._fx.get_children():
		if node is AudioStreamPlayer3D and not fx_before.has(node):
			shot_bus = str(node.bus)
	_say(shot_bus == "Gunfire" or (DisplayServer.get_name() == "headless" and shot_bus == "none"), "a pistol shot plays on the Gunfire bus (on '%s')" % shot_bus)
	var made := _scan_scripts()
	_say(made["sites"] >= 15 and made["wrong"].is_empty(), "every sound player the scripts make names a mixer bus (%d places in %d scripts)%s" % [made["sites"], made["files"], "" if made["wrong"].is_empty() else ": " + "; ".join(made["wrong"])])
	var split := _two_levels()
	_say(split["wrong"].is_empty() and split["files"] >= 12, "footsteps and ambience are two levels (item 238), each sound on its own: %d files read; Footsteps (bus Foley): %s; Ambience (bus Ambience): %s%s" % [split["files"], ", ".join(split["Foley"]), ", ".join(split["Ambience"]), "" if split["wrong"].is_empty() else "; WRONG: " + "; ".join(split["wrong"])])
	var playing := _sweep(get_tree().root)
	_say(playing["count"] >= 10 and playing["wrong"].is_empty(), "every sound player in the running game (%d of them) is on a mixer bus that exists%s" % [playing["count"], "" if playing["wrong"].is_empty() else ": " + "; ".join(playing["wrong"])])
	# --- the rules of the game, from the menu (a pad has no R: pool P16, tools/padmap.py) ---
	var rules_btn := panel.find_child("RulesButton", true, false) as Button
	_say(rules_btn != null and rules_btn.focus_mode == Control.FOCUS_ALL, "the menu has a Rules of the game button a pad can reach")
	if rules_btn != null:
		main.options_panel.show()
		rules_btn.pressed.emit()
		await _wait(0.1)
		_say(main.rules_panel.visible and not panel.visible, "pressing it closes the menu and shows the rules")
		main.rules_panel.hide()
		main._set_ui_open(false)
	# --- the mouse look speed (item 720): a real mouse movement turns the view by it, and it is kept ---
	var old_path: String = Options.path
	var old_keep: bool = Options.keep
	Options.path = "user://options_mouse_check_%d.cfg" % OS.get_process_id()
	Options.keep = true
	Options.set_pad("mouse", 1.0)
	var m1: Vector2 = await _mouse()
	_say(absf(m1.x - 0.1) < 0.002 and absf(m1.y - 0.05) < 0.002, "as shipped, 40 pixels aside turn the view %.4f and 20 down tip it %.4f (0.1 and 0.05: as it always was)" % [m1.x, m1.y])
	Options.set_pad("mouse", 2.0)
	var m2: Vector2 = await _mouse()
	_say(absf(m2.x - m1.x * 2.0) < 0.002 and absf(m2.y - m1.y * 2.0) < 0.002, "at x2 the same movement turns it twice as far (%.4f and %.4f)" % [m2.x, m2.y])
	_say(main.options_panel._pad_sliders.has("mouse"), "the options have a mouse look speed slider")
	if main.options_panel._pad_sliders.has("mouse"):
		main.options_panel._pad_sliders["mouse"][0].value = 0.5
		var m3: Vector2 = await _mouse()
		_say(absf(m3.x - m1.x * 0.5) < 0.002, "the slider moved to x0.5 turns it half as far (%.4f)" % m3.x)
	Options.start(false)
	Options.keep = true
	_say(is_equal_approx(Options.pad_value("mouse"), 1.0), "without its file it is x1")
	Options.start(true)
	_say(is_equal_approx(Options.pad_value("mouse"), 0.5), "read back from the file it is what was set (x%.2f)" % Options.pad_value("mouse"))
	DirAccess.remove_absolute(Options.path)
	Options.path = old_path
	Options.start(false)
	Options.keep = old_keep
	print("OPTIONS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Item 238: which sounds the "Footsteps" level moves and which "Ambience" does. Every file
## that plays one of them, with the bus it must name and no other: the body's sounds on Foley,
## the world's (the weather's beds and thunder, places, machines, bells) on Ambience. Then the
## two levels, each 10 dB down in turn: the other's bus stays where it was.
const BODY := ["res://core/footsteps.gd", "res://core/hurt_view.gd", "res://core/player.gd", "res://core/prop.gd"]
const WORLD := ["res://core/weather_sound.gd", "res://mods/base/weather/sound.json", "res://core/place_sound.gd",
	"res://core/blocks/mill_drive.gd", "res://core/home_hull.gd", "res://core/hours_keeper.gd",
	"res://mods/base/blocks/mill.tscn", "res://mods/base/sets/mill_falls.tscn"]
func _two_levels() -> Dictionary:
	var out := {"files": 0, "wrong": [], "Foley": [], "Ambience": []}
	var named := RegEx.create_from_string("(?:bus = &?|\"bus\"\\s*:\\s*|get\\(\"bus\", )\"(Foley|Ambience)\"")
	for pair in [[BODY, "Foley"], [WORLD, "Ambience"]]:
		for path: String in pair[0]:
			var text := FileAccess.get_file_as_string(path)
			var seen := {}
			for m in named.search_all(text):
				seen[m.get_string(1)] = int(seen.get(m.get_string(1), 0)) + 1
			out["files"] += 1
			if seen.keys() != [pair[1]]:
				out["wrong"].append("%s names %s" % [path.get_file(), seen])
			out[pair[1]].append("%s x%d" % [path.get_file(), int(seen.get(pair[1], 0))])
	var open_bus := AudioServer.get_bus_index("WeatherOpen")     # (the weather's own bus, made when the weather is: it must end on Ambience)
	if open_bus != -1 and str(AudioServer.get_bus_send(open_bus)) != "Ambience":
		out["wrong"].append("WeatherOpen sends to %s" % AudioServer.get_bus_send(open_bus))
	for pair in [["foley", "Foley", "Ambience"], ["ambience", "Ambience", "Foley"]]:
		var other_db := _db(pair[2])
		var own_db := _db(pair[1])
		Options.set_value(pair[0], -10.0, false)
		if _db(pair[2]) != other_db or _db(pair[1]) != own_db - 10.0:
			out["wrong"].append("%s at -10 left %s at %+.1f (was %+.1f) and %s at %+.1f" % [pair[0], pair[2], _db(pair[2]), other_db, pair[1], _db(pair[1])])
		Options.set_value(pair[0], 0.0, false)
	return out


## Every mixer bus's level now.
func _levels() -> Dictionary:
	var out := {}
	for b: String in Options.mixer_buses():
		out[b] = _db(b)
	return out


## Reads every script in core/ and mods/: each AudioStreamPlayer it makes must have its
## bus set within the lines after, and every bus a script names must be a mixer bus.
func _scan_scripts() -> Dictionary:
	var out := {"sites": 0, "files": 0, "wrong": []}
	var allowed: Array = Options.mixer_buses()
	var made := RegEx.create_from_string("(?:var\\s+)?([A-Za-z_][A-Za-z_0-9]*)\\s*(?::=|=|:\\s*\\w+\\s*=)\\s*AudioStreamPlayer(?:2D|3D)?\\.new\\(\\)")
	var named := RegEx.create_from_string("\"([A-Z][A-Za-z]*)\"")
	for path: String in _scripts("res://core") + _scripts("res://mods"):
		var lines := FileAccess.get_file_as_string(path).split("\n")
		var here := 0
		for n in lines.size():
			var line: String = lines[n]
			if ".bus = " in line:
				for word in named.search_all(line):
					if not word.get_string(1) in allowed:
						out["wrong"].append("%s:%d plays on '%s'" % [path.get_file(), n + 1, word.get_string(1)])
			var found := made.search(line)
			if found == null:
				continue
			here += 1
			var who := found.get_string(1)
			var set_bus := false
			for k in range(n + 1, mini(n + 30, lines.size())):
				if lines[k].begins_with("func ") or lines[k].begins_with("static func ") or made.search(lines[k]) != null:
					break                   # (the end of the function, or the next player: its bus is not this one's)
				if lines[k].strip_edges().begins_with(who + ".bus = "):
					set_bus = true
					break
			if not set_bus:
				out["wrong"].append("%s:%d makes '%s' and never sets its bus" % [path.get_file(), n + 1, who])
		if here > 0:
			out["files"] += 1
			out["sites"] += here
	return out


func _scripts(dir: String) -> Array:
	var out: Array = []
	for f: String in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"):
			out.append(dir.path_join(f))
	for d: String in DirAccess.get_directories_at(dir):
		out.append_array(_scripts(dir.path_join(d)))
	return out


## Every sound player under `node`, and any whose bus is not a mixer bus (or is not there).
func _sweep(node: Node) -> Dictionary:
	var out := {"count": 0, "wrong": []}
	var allowed: Array = Options.mixer_buses()
	var stack: Array = [node]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is AudioStreamPlayer or n is AudioStreamPlayer3D or n is AudioStreamPlayer2D:
			out["count"] += 1
			var b := str(n.bus)
			if not b in allowed or AudioServer.get_bus_index(b) == -1:
				out["wrong"].append("%s on '%s'" % [n.get_path(), b])
		stack.append_array(n.get_children())
	return out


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


## A mouse movement of 40 pixels to the side and 20 down, given to the player: how far the view turned and tipped.
func _mouse() -> Vector2:
	var me: Node3D = main.local_player()
	Net.ui_open = false
	Net.look_from = 0
	me.pitch = 0.0
	var turned: float = me.rotation.y
	var e := InputEventMouseMotion.new()
	e.relative = Vector2(40, 20)
	e.screen_relative = Vector2(40, 20)
	var eye: Camera3D = me.cam
	if eye == null:
		me.cam = Camera3D.new()      # (a run with no window has neither, and looks round with nothing)
		me.pivot = Node3D.new()
	me._unhandled_input(e)
	if eye == null:
		me.cam.free()
		me.pivot.free()
		me.cam = null
		me.pivot = null
	var got := Vector2(absf(wrapf(me.rotation.y - turned, -PI, PI)), absf(me.pitch))
	await get_tree().physics_frame
	return got


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
