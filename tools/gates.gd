extends Node
## Check: a gate tells you why (item 303, part 1; mods/base/scripts/gates.gd, mods/base/gates/).
##   godot --headless --path . -- --host --gates=words    every gate's guard, stood on the runway and talked to,
##                                                        says why it is closed and what would change it, under
##                                                        the gate's title; within its hours, its in_hours
##   godot --headless --path . -- --host --gates=map      at the works' main gate and at Oxgate's police yard on the map, once its block is
##                                                        built round the player, the guard is there, by the barrier
## Made fault: --gates-break=mute (a guard says no more than anybody: "words" must FAIL).
## Prints one GATES line per verdict and ends with GATES <PART>: PASS or FAIL.

const ROAD_Z := -400.0      # the airport's runway (tools/alive.gd)
const RUNWAY_WEST := 1262.0

var main: Node
var me: Node3D
var part := ""
var failed := 0


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--gates="):
			part = arg.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var gates: Node = Hooks.get_node_or_null("base_gates")
	var talk: Node = Hooks.get_node_or_null("base_talk")
	if gates == null or talk == null:
		_say(false, "the gates and talk scripts are loaded (%s, %s)" % [gates != null, talk != null])
	elif part == "words":
		await _words(gates, talk)
	elif part == "map":
		for key: String in ["wendwater_main", "oxgate_police_yard"]:
			await _map(gates, key)
	else:
		_say(false, "a part this tool knows (words, map), not '%s'" % part)
	print("GATES %s: %s" % [part.to_upper(), "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("GATES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _words(gates: Node, talk: Node) -> void:
	me.position = main.ground(Vector3(RUNWAY_WEST, 1.0, ROAD_Z - 14.0))
	await _wait(2.5)
	gates.set_physics_process(false)      # (no block here: the gates' own round would take these guards away)
	# (six since Windows 339 took the prison's gate off with the prison: walaby, 2026-12-14, "there is no prison", NOW.md item 521)
	_say(gates.gates.size() >= 6, "the gates are read from the data (%d)" % gates.gates.size())
	var peer := int(str(me.name))
	var x := 0.0
	for key in gates.gates:
		var g: Dictionary = gates.gates[key]
		x += 30.0
		var who: Node = gates.put_guard(key, main.ground(Vector3(RUNWAY_WEST + x, 0.0, ROAD_Z)))
		await _wait(0.3)
		if who == null:
			_say(false, "%s: a guard is stood at the gate (stats %s)" % [key, gates.stats])
			continue
		var hours = g.get("hours")
		var outside := 12.0 if not (hours is Array) or not (12.0 >= float(hours[0]) and 12.0 < float(hours[1])) else 3.0
		Rules.set_value("base:time_of_day", outside)
		talk.spoken.erase(talk._key(who))
		var a: Dictionary = talk.line_for(who, peer)
		var text := str(a.get("text", ""))
		var title_ok := str(g.get("title", "")) == "" or not str(a.get("name", "")).contains("{")
		_say(text.contains(str(g["why"])) and text.contains(str(g["changes"])) and title_ok and str(a.get("line", "")) == "gate:" + key,
			"%s: %s says why and what changes it: \"%s\"" % [key, a.get("name", "?"), text.left(90)])
		if hours is Array and str(g.get("in_hours", "")) != "":
			Rules.set_value("base:time_of_day", fmod(float(hours[0]) + 0.5, 24.0))
			var b: Dictionary = talk.line_for(who, peer)
			_say(str(b.get("text", "")) == str(g["in_hours"]), "%s: within its hours (%s) it says so: \"%s\"" % [key, str(hours), str(b.get("text", "")).left(90)])
		who.queue_free()


func _map(gates: Node, key: String) -> void:
	var city: Node = main.city
	var at_k = null
	for k in city.cells:
		if str(city.cells[k].get("block_id", "")) == str(gates.gates[key]["block"]):
			at_k = k
	if at_k == null:
		_say(false, "the map has %s (%s)" % [gates.gates[key]["name"], gates.gates[key]["block"]])
		return
	var spot := Vector3(at_k.x * city.cell_size, 0.0, at_k.y * city.cell_size)
	me.position = main.ground(spot + Vector3(0, 1.0, 0))
	var t := 0.0
	while t < 40.0 and not is_instance_valid(gates.guards.get(key)):
		await _wait(0.5)
		t += 0.5
		me.position = main.ground(spot + Vector3(0, 1.0, 0))
	var g = gates.guards.get(key)
	var anchor: Node3D = null
	if is_instance_valid(city.cells[at_k].get("root")):
		anchor = gates.anchor_in(city.cells[at_k]["root"], str(gates.gates[key]["at"]))
		if anchor == city.cells[at_k]["root"]:
			anchor = null          # (the barrier itself, or nothing)
	if anchor == null and is_instance_valid(city.cells[at_k].get("root")):
		var r: Node = city.cells[at_k]["root"]
		var b := r.find_child("Barrier1", true, false)
		print("GATES note: the square's root %s, its children %s; Barrier1 at %s" % [r.name, r.get_children().map(func(c): return str(c.name)).slice(0, 12), str(r.get_path_to(b)) if b != null else "nowhere"])
	var d: float = (g as Node3D).global_position.distance_to(anchor.global_position) if is_instance_valid(g) and anchor != null else -1.0
	_say(is_instance_valid(g) and d >= 0.0 and d < 8.0 and g.get_meta("role", "") == "guard",
		"at %s on the map a guard stands %.1f m from the barrier, %.1f s after the player came (stats %s)" % [gates.gates[key]["name"], d, t, gates.stats])
