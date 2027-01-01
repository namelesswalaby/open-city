extends Node
## The testers' debug menu (item 293, part one): overlays that show why.
##
## Off unless the host turns on the rule "Testers' debug menu (cheat)" (base:debug_menu), as the
## map's teleport is (core/map_view.gd). Then the action "debug_menu" (F7) opens a small panel of
## toggles at the top right; F7 again, or Esc, puts it away. The overlays that are on stay on.
##
## Each overlay is a script of its own: every .gd file in core/debug/, then in each mod's debug/
## folder (a mod adds one by dropping a file there; a file of the same name as one before it takes
## its place). An overlay script:
##     extends Node3D (or Node)
##     const TITLE := "What it shows"         the menu's words
##     const ORDER := 10                      where it stands in the menu, smallest first
##     func start(main: Node) -> void         called once it is in the tree, turned on
##     func panel() -> Control                (optional) more controls, shown under its toggle while on
##     func report() -> Dictionary            (optional) what it shows, as numbers, for the checks
## Turning one off frees it, so an overlay that is off costs nothing: with all off, nothing of
## this menu runs a frame (the menu itself has no _process).
##
## Headless and for the checks: -- --debug=labels,networks turns those on at once (the cheat
## is set on first, on the host), and tools/debug_menu.gd checks each.
##
## Helpers for playing a test (item 294, part two; the overlay core/debug/helpers.gd is their panel):
## freeze, step one physics frame, slow motion; god mode; traffic off and on; a vehicle of any kind
## in data spawned in front of you; the weather held and the hour set or sped up; and "save this
## place" with a note (core/play_info.gd save_place, a line in places_<date>.txt beside the play log).
## The host decides: every helper but the last is ask(what, value), an RPC to the host, which does
## nothing while the cheat is off. The pace (scale and steps) and who has god mode are shared
## (Net.shared "debug_time", "debug_god"), so every machine runs at the host's pace. With the cheat
## turned off the host puts all back: the pace to 1, god mode off, the traffic, the day's length
## and the weather's hold to what they were before a helper changed them.
## -- --at=x,z starts this machine's player there (a saved place: tools/playlog.py --places lists
## them, each with the line that starts at it). tools/debug_helpers.gd checks them, host and guest.

const DIR := "res://core/debug/"
const RULE := "base:debug_menu"

var main: Node
var found: Array = []            # [{id, path, title, order}], in menu order
var on: Dictionary = {}          # id -> the overlay's node
var _layer: CanvasLayer
var _panel: PanelContainer
var _list: VBoxContainer
var _boxes: Dictionary = {}      # id -> CheckBox
var _extras: Dictionary = {}     # id -> the overlay's own panel, while on
var _mouse_was := Input.MOUSE_MODE_VISIBLE

# Helpers (item 294), on the host: what a helper changed, to put back with the cheat off (null: untouched)
var god: Dictionary = {}         # peer id -> true: takes no harm (core/combat.gd _hurt_player)
var was_traffic = null
var was_day_length = null
var was_hold = null
var was_weather = null
var _steps_seen := 0             # (every machine) the shared step count already stepped
var _step_left := 0
var break_gate := OS.get_cmdline_user_args().has("--debughelp-break=gate")    # (made fault: the host does not ask whether the cheat is on)
var break_slow := OS.get_cmdline_user_args().has("--debughelp-break=slow")    # (made fault: slow motion starting scales the cars' speeds, flinging them)


func setup(m: Node) -> void:
	main = m
	name = "DebugMenu"
	process_mode = Node.PROCESS_MODE_ALWAYS      # (it works while a helper has frozen the game)
	m.add_child(self)
	found = scan()
	Rules.changed.connect(_on_rule)
	Net.shared_changed.connect(_on_shared)
	_from_args.call_deferred()


func _from_args() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--debug="):
			if multiplayer.is_server():
				Rules.set_value(RULE, true)
			for id in arg.get_slice("=", 1).split(",", false):
				turn(id, true)
		elif arg.begins_with("--at="):
			var xz := arg.get_slice("=", 1).split(",")
			if xz.size() >= 2 and xz[0].is_valid_float() and xz[1].is_valid_float():
				_start_at(float(xz[0]), float(xz[1]))


## -- --at=x,z: once in the game, this machine's player is put there (on the ground, or the water).
func _start_at(x: float, z: float) -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	await get_tree().create_timer(0.5, true, false, true).timeout
	var to: Vector3 = main.ground(Vector3(x, 0.0, z))
	to.y = maxf(to.y, float(main.city.water_at(x, z))) + 1.0
	var p: Node3D = main.local_player()
	p.global_position = to
	if p is CharacterBody3D:
		(p as CharacterBody3D).velocity = Vector3.ZERO
	print("DEBUG at %.1f %.1f" % [to.x, to.z])


## Every overlay script there is: core/debug/ first, then each mod's debug/ folder.
static func scan() -> Array:
	var by_id: Dictionary = {}
	var dirs: Array = [DIR]
	for root in Mods.mod_roots():
		var r := str(root)
		var da := DirAccess.open(r)
		if da == null:
			continue
		for mod_dir in da.get_directories():
			dirs.append(r.path_join(mod_dir).path_join("debug") + "/")
	for d: String in dirs:
		var da := DirAccess.open(d)
		if da == null:
			continue
		for file in da.get_files():
			var f := file.trim_suffix(".remap") if d == DIR else file
			if f.ends_with(".gd"):
				var path := d.path_join(f)
				var script = load(path)
				if script == null:
					continue
				var consts: Dictionary = script.get_script_constant_map()
				by_id[f.get_basename()] = {"id": f.get_basename(), "path": path,
						"title": str(consts.get("TITLE", f.get_basename())), "order": int(consts.get("ORDER", 100))}
	var out := by_id.values()
	out.sort_custom(func(a, b): return [a["order"], a["id"]] < [b["order"], b["id"]])
	return out


func allowed() -> bool:
	return bool(Rules.get_value(RULE, false))


## Turn an overlay on or off. Returns true if it is on afterwards.
func turn(id: String, want: bool) -> bool:
	if want and not allowed():
		return false
	if not want:
		if on.has(id):
			var n: Node = on[id]
			on.erase(id)
			if _extras.has(id):
				(_extras[id] as Control).queue_free()
				_extras.erase(id)
			n.queue_free()
		_tick_box(id, false)
		return false
	if on.has(id):
		return true
	for e: Dictionary in found:
		if e["id"] == id:
			var n: Node = load(e["path"]).new()
			n.name = "Debug_" + id
			main.add_child(n)
			on[id] = n
			if n.has_method("start"):
				n.start(main)
			if _list and n.has_method("panel"):
				_add_extra(id, n.panel())
			_tick_box(id, true)
			return true
	return false


func _on_rule(id: String, value) -> void:
	if id == RULE and not bool(value):
		for o in on.keys():
			turn(o, false)
		close()
		put_back()


# --- helpers for playing a test (item 294) ---

## Q personal controls. A local host does not have to open the shared
## testers' menu to everyone. Guest requests still pass through ask().
func personal(what: String, value) -> void:
	if what not in ["god", "restore"]:
		return
	if multiplayer.is_server():
		_personal(multiplayer.get_unique_id(), what, value)
	elif allowed():
		help(what, value)
	else:
		main.toast("Ask the host to enable Testers in Rules")


func _personal(who: int, what: String, value) -> void:
	if not multiplayer.is_server():
		return
	if what == "restore":
		if main.combat != null and not main.combat.is_dead(who):
			main.combat.heal(who)
	elif what == "god":
		if bool(value):
			god[who] = true
		else:
			god.erase(who)
		Net.share("debug_god", god.keys())


## Ask the host for a helper. what: "time" scale (0 stands, 1 full), "step" n frames (while
## standing), "god" bool, "traffic" bool, "spawn" [id, xform], "hour" h, "clock" times faster
## (1: the rule's own), "weather" 0..6 (0: turns by itself; mods/base/rules/weather_hold.json).
func help(what: String, value) -> void:
	ask.rpc_id(1, what, value)


@rpc("any_peer", "call_local", "reliable")
func ask(what: String, value) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if not allowed() and not break_gate:
		print("DEBUG refused %s from %d: the cheat is off" % [what, who])
		return
	var t: Dictionary = Net.shared.get("debug_time", {"scale": 1.0, "steps": 0})
	match what:
		"time":
			Net.share("debug_time", {"scale": clampf(float(value), 0.0, 1.0), "steps": int(t.get("steps", 0))})
		"step":
			if float(t.get("scale", 1.0)) == 0.0:
				Net.share("debug_time", {"scale": 0.0, "steps": int(t.get("steps", 0)) + clampi(int(value), 1, 600)})
		"god", "restore":
			_personal(who, what, value)
		"traffic":
			if not bool(value) and was_traffic == null:
				was_traffic = Rules.get_value("base:traffic", 16)
				Rules.set_value("base:traffic", 0)
			elif bool(value) and was_traffic != null:
				Rules.set_value("base:traffic", was_traffic)
				was_traffic = null
		"spawn":
			if value is Array and value.size() == 2 and value[1] is Transform3D \
					and str(Mods.defs.get(str(value[0]), {}).get("kind", "")) == "vehicle":
				main.request_spawn(str(value[0]), value[1])
		"hour":
			Rules.set_value("base:time_of_day", fposmod(float(value), 24.0))
		"clock":
			if was_day_length == null:
				was_day_length = Rules.get_value("base:day_length", 60.0)
			if float(value) <= 1.0:
				Rules.set_value("base:day_length", was_day_length)
				was_day_length = null
			else:
				var own := float(was_day_length) if float(was_day_length) > 0.0 else float(Mods.rules.get("base:day_length", {}).get("default", 60.0))      # (the clock standing: the file's own day)
				Rules.set_value("base:day_length", own / float(value))
		"weather":
			if was_hold == null:
				was_hold = Rules.get_value("base:weather_hold", 0)
				was_weather = Rules.get_value("base:weather", true)
			Rules.set_value("base:weather", true)
			Rules.set_value("base:weather_hold", clampi(int(value), 0, 6))
	print("DEBUG %s %s from %d" % [what, str(value).left(60), who])


## The host, the cheat turned off: every helper's change put back.
func put_back() -> void:
	if not multiplayer.is_server():
		return
	if time_scale() != 1.0:
		Net.share("debug_time", {"scale": 1.0, "steps": int(Net.shared["debug_time"].get("steps", 0))})
	if not god.is_empty():
		god.clear()
		Net.share("debug_god", [])
	if was_traffic != null:
		Rules.set_value("base:traffic", was_traffic)
		was_traffic = null
	if was_day_length != null:
		Rules.set_value("base:day_length", was_day_length)
		was_day_length = null
	if was_hold != null:
		Rules.set_value("base:weather_hold", was_hold)
		Rules.set_value("base:weather", was_weather)
		was_hold = null


## Every machine: the host's pace. Slow motion is Godot's time scale, which shortens each physics
## step (a quarter: steps of 1/240 s, sixty a second), so bodies keep their speeds in the game's
## time and nothing is flung. Frozen is not a time scale of 0: that still runs the physics with
## steps of no length, and code that divides by the step made infinities (measured on a guest,
## Iteration 515). Frozen pauses the tree (and with it the physics server); a step lets the tree
## run that many physics frames, then pauses it again. This menu works while paused.
func _on_shared(key: String, value) -> void:
	if key != "debug_time" or not (value is Dictionary):
		return
	var steps := int(value.get("steps", 0))
	var sc := float(value.get("scale", 1.0))
	if break_slow and sc > 0.0 and sc < Engine.time_scale:
		for b in get_tree().get_nodes_in_group("vehicles"):
			if b is RigidBody3D:
				(b as RigidBody3D).linear_velocity /= sc
	if sc == 0.0:
		Engine.time_scale = 1.0                  # (a step is a whole frame, whatever the pace was)
		if steps > _steps_seen:
			_step_left += steps - _steps_seen
			if not get_tree().physics_frame.is_connected(_stepping):
				get_tree().physics_frame.connect(_stepping)
			get_tree().paused = false
		elif _step_left == 0:
			get_tree().paused = true
		_steps_seen = steps
		return
	_steps_seen = steps
	_step_left = 0
	if get_tree().physics_frame.is_connected(_stepping):
		get_tree().physics_frame.disconnect(_stepping)
	get_tree().paused = false
	Engine.time_scale = sc


## (Each physics frame while stepping, before the nodes' own: the frame after the last step is
## paused before anything in it runs, the physics server's step too.)
func _stepping() -> void:
	if _step_left <= 0:
		get_tree().physics_frame.disconnect(_stepping)
		get_tree().paused = true
		return
	_step_left -= 1


func time_scale() -> float:
	var t = Net.shared.get("debug_time")
	return float(t.get("scale", 1.0)) if t is Dictionary else 1.0


## Has this player god mode (on any machine: the host's list, shared)?
func has_god(peer: int) -> bool:
	if multiplayer.is_server():
		return god.has(peer)
	var g = Net.shared.get("debug_god", [])
	return g is Array and (g as Array).has(peer)


func _unhandled_input(event: InputEvent) -> void:
	if not InputMap.has_action("debug_menu"):
		return
	if event.is_action_pressed("debug_menu") and main.trainer and not main.trainer.classic:
		main.trainer.toggle("testers")          # the one menu, on its Testers (core/trainer.gd; item 357)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("debug_menu"):
		if is_open():
			close()
		elif allowed():
			open()
		else:
			main.toast("The debug menu is a cheat: the host turns it on in the rules (R)")
		get_viewport().set_input_as_handled()
	elif is_open() and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func is_open() -> bool:
	return _layer != null and _layer.visible


func open() -> void:
	if _layer == null:
		_build()
	_layer.visible = true
	_mouse_was = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func close() -> void:
	if is_open():
		_layer.visible = false
		Input.mouse_mode = _mouse_was


func _build() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 90
	add_child(_layer)
	_panel = PanelContainer.new()
	_panel.anchor_left = 1.0
	_panel.anchor_right = 1.0
	_panel.offset_left = -360
	_panel.offset_right = -12
	_panel.offset_top = 12
	_layer.add_child(_panel)
	_list = VBoxContainer.new()
	_panel.add_child(_list)
	var head := Label.new()
	head.text = "Debug (cheat)    F7 or Esc: put away"
	_list.add_child(head)
	for e: Dictionary in found:
		var box := CheckBox.new()
		box.text = e["title"]
		box.button_pressed = on.has(e["id"])
		var id: String = e["id"]
		box.toggled.connect(func(p: bool) -> void: turn(id, p))
		_list.add_child(box)
		_boxes[id] = box
		if on.has(id) and (on[id] as Node).has_method("panel"):
			_add_extra(id, on[id].panel())


func _add_extra(id: String, c: Control) -> void:
	if c == null or not _boxes.has(id):
		return
	var margin := MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 24)
	margin.add_child(c)
	_list.add_child(margin)
	_list.move_child(margin, (_boxes[id] as Control).get_index() + 1)
	_extras[id] = margin


func _tick_box(id: String, p: bool) -> void:
	if _boxes.has(id):
		(_boxes[id] as CheckBox).set_pressed_no_signal(p)
