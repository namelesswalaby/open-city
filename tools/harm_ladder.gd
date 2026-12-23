extends Node
## Development tool: the harm ladder (item 621, core/harm_recorder.gd). A god-mode player stands
## in the open at each wanted level in turn, the police doing what they do, and the harm
## recorder writes down every hit god mode turns away. Printed: for each level, the first hit
## after reaching it, the damage a second, how often the player would have died and how long
## from full health each time, and what did most of it. This is the curve walaby sets each
## level's targets from (item 622).
##     -- --host --harmladder                 (break: add --harm-break=off: nothing is recorded; must FAIL)
##     --harmladder-secs=40                    seconds at each level below seven (default 40)
##     --harmladder-seven=140                  seconds at seven (default 140: past the heavies at 120)
## Verdicts: the player took no real harm at any level; hits were recorded from level three
## (where the police shoot anyone); at seven the shadow health ran out at least once; the
## file user://logs/harm_<date>.csv has the rows; "Copy harm report" names level seven.
## Ends with HARMLADDER: PASS or FAIL.

var main: Node
var cops: Node
var me: Node3D
const TARGETS := {3: 12.0, 4: 8.0, 5: 5.0, 6: 3.0, 7: 1.5}      # item 622, walaby: "Steady level-7 ramp"
var failed := 0
var secs := 40.0
var seven := 140.0


func run(m: Node) -> void:
	main = m
	cops = Hooks.get_node("base_police")
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--harmladder-secs="):
			secs = float(a.get_slice("=", 1))
		elif a.begins_with("--harmladder-seven="):
			seven = float(a.get_slice("=", 1))
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	await _wait(1.5)
	Rules.set_value("base:debug_menu", 1)
	main.debug_menu.god[1] = true          # god mode, as F7's switch sets it on the host
	var rec: Node = main.harm_recorder
	var home: Vector3 = me.global_position
	var level_at: Array = cops.response.get("level_at", [1, 2, 6, 12, 20, 30, 40])
	var health_low := INF
	for level in range(1, 8):
		_clear()
		cops.heat.clear()
		await _wait(1.0)
		me.global_position = main.ground(Vector3(home.x, 0, home.z)) + Vector3.UP      # (the ground is added to the height given: from home itself they were dropped some 7 m and hurt)
		me.velocity = Vector3.ZERO
		var began := _now()
		var steps := Engine.get_physics_frames()
		var stay := seven if level == 7 else secs
		while _now() - began < stay:
			cops.heat[1] = float(level_at[level - 1]) + 0.5
			cops._last_crime[1] = cops._now()
			health_low = minf(health_low, float(main.combat.health_of(1)))
			await get_tree().physics_frame
		print("HARMLADDER level %d stood for %.0f s, the game at %d%% of its full speed" % [level, _now() - began, roundi((Engine.get_physics_frames() - steps) / (_now() - began) / Engine.physics_ticks_per_second * 100.0)])
	cops.heat.clear()
	_clear()
	var table: Array = rec.summary(rec.rows)
	for s in table:
		print("HARMLADDER level %d: %d hits, the first %.1f s in, %.1f damage a second while hit, %d deaths (%d whole lives)%s; worst %s (%d%%)" % [
			int(s["level"]), int(s["hits"]), float(s["first"]), float(s["per_second"]), int(s["deaths"]), int(s["lives"]),
			(", %.1f s from full to dead" % float(s["to_dead"])) if float(s["to_dead"]) >= 0.0 else "",
			str(s["worst"]), roundi(float(s["worst_share"]) * 100.0)])
	var levels := {}
	var deaths_at_seven := 0
	for s in table:
		levels[int(s["level"])] = s
		if int(s["level"]) == 7:
			deaths_at_seven = int(s["deaths"])
	_say(health_low >= float(main.combat.max_health()) - 0.01, "god mode held: the player's own health never fell (lowest %.1f)" % health_low)
	_say(levels.has(3) and int(levels[3]["hits"]) > 0, "hits were recorded from level three, where the police shoot anyone (%s)" % [levels.keys()])
	_say(deaths_at_seven >= 1, "at seven the shadow health ran out (%d times)" % deaths_at_seven)
	# Item 622: a steady ramp. Each level's time from full health to dead lands within 20% of its
	# target, and the times fall level by level.
	var last_t := INF
	for lv in TARGETS:
		var got: float = float(levels[lv]["to_dead"]) if levels.has(lv) else -1.0
		var want: float = TARGETS[lv]
		_say(got >= want * 0.8 and got <= want * 1.2, "level %d takes %.1f s from full to dead (target %.1f s, within 20%%)" % [lv, got, want])
		_say(got >= 0.0 and got < last_t, "level %d is quicker than the level below (%.1f s < %.1f s)" % [lv, got, last_t])
		last_t = got if got >= 0.0 else last_t
	var path := "user://logs/harm_%s.csv" % Time.get_date_string_from_system()
	var lines: int = FileAccess.get_file_as_string(path).split("\n", false).size() if FileAccess.file_exists(path) else 0
	_say(lines > 1, "the file has the rows (%d lines in %s)" % [lines, path.get_file()])
	var text: String = rec.copy_text()
	_say(text.contains("level 7"), "Copy harm report names level seven (%d characters)" % text.length())
	print("HARMLADDER: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _clear() -> void:
	for u in cops.units:
		if is_instance_valid(u["node"]):
			u["node"].queue_free()
		for o in u["crew"]:
			if is_instance_valid(o):
				o.queue_free()
	cops.units.clear()
	for s in cops.strays:
		if is_instance_valid(s[0]):
			s[0].queue_free()
	cops.strays.clear()


func _say(ok: bool, what: String) -> void:
	print("HARMLADDER %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
