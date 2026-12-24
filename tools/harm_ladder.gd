extends Node
## Development tool: the harm ladder (item 621, core/harm_recorder.gd). A god-mode player stands
## in the open at each wanted level in turn, the police doing what they do, and the harm
## recorder writes down every hit god mode turns away. Printed: for each level, the first hit
## after reaching it, the damage a second, how often the player would have died and how long
## from full health each time, and what did most of it. This is the curve walaby sets each
## level's targets from (item 622).
##     -- --host --harmladder                 (breaks, must FAIL: --harm-break=off: nothing is recorded;
##                                             --harm-break=clock: a life timed from the death before, as it was)
##     --harmladder-secs=40                    seconds at each level below seven (default: STAY, about eight lives each)
##     --harmladder-seven=140                  seconds at seven (default 140: past the heavies at 120)
##     --harmladder-only=7                     that level alone, and every 5 s who is there: how far, moving, what is in their way
##     --harmladder-times=3                    that many ladders one after another, each level judged by the middle one of its
##                                             medians (the sweep's night run: one ladder swings by chance, HARMLADDER TIMES)
##     --turns-break=off                       made fault: no limit to how many fire at once (police.gd "fire_at_once"), must FAIL
## Every life's line (HARMLADDER LIFE) ends with how many fired during it, how many had a turn to fire, and the most at once.
## A level's time is the median of its lives, each from the first hit on full health to the last; at least
## LIVES_LEAST of them, or the level is not judged (and fails). The fastest and slowest are printed.
## Verdicts: the player took no real harm at any level; hits were recorded from level three
## (where the police shoot anyone); at seven the shadow health ran out at least once; the
## file user://logs/harm_<date>.csv has the rows; "Copy harm report" names level seven.
## Ends with HARMLADDER: PASS or FAIL.

var main: Node
var cops: Node
var me: Node3D
const TARGETS := {3: 12.0, 4: 8.0, 5: 5.0, 6: 3.0, 7: 1.5}      # item 622, walaby: "Steady level-7 ramp"
var failed := 0
const STAY := {1: 15.0, 2: 15.0, 3: 220.0, 4: 150.0, 5: 120.0, 6: 100.0}      # seconds: the police's way and their building up (some 30 s), then 15 lives or more at the target; shorter, and the median was of the few lives while they were still arriving
const LIVES_LEAST := 5
var secs := 0.0                  # (0: STAY)
var seven := 140.0
var only := 0
var times := 1
var _ladder := 1                 # which of them is running
var _by_ladder := {}             # level -> its median and its lives in each ladder
var _fired := {}                 # instance id of everyone who fired during this life -> shots (the killing shot comes after the life's line)
var _turned := {}                # instance id of everyone who had a turn during this life
var _held := [0, 0, 0]           # turns held: summed over physics frames, the frames, the most at once
var _fresh := true               # this tool's own stopwatch, beside the recorder's: the next hit is on full health
var _hit_at := 0.0
var _timed := 0
var _listening := true
var _level_now := 0
var _life := {}                  # what arrived during this life: sums over samples, and when it began
var _empty_since := 0.0          # when the last life ended, or the level began
var _wrong: Array = []           # lives the recorder timed otherwise than the stopwatch


func run(m: Node) -> void:
	main = m
	cops = Hooks.get_node("base_police")
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--harmladder-secs="):
			secs = float(a.get_slice("=", 1))
		elif a.begins_with("--harmladder-seven="):
			seven = float(a.get_slice("=", 1))
		elif a.begins_with("--harmladder-only="):
			only = int(a.get_slice("=", 1))
		elif a.begins_with("--harmladder-times="):
			times = maxi(1, int(a.get_slice("=", 1)))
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
	await _crossing(rec, level_at)
	Hooks.on("harm_recorded", _stopwatch)
	Hooks.on("npc_fired", func(info):
		if not _fresh and int(info.get("at", 0)) == 1:
			var id: int = info["entity"].get_instance_id()
			_fired[id] = int(_fired.get(id, 0)) + 1)
	var busts := int(cops.stats.get("busts", 0))
	for step in times * 7:
		var level := step % 7 + 1
		if step % 7 == 0:
			if _ladder != step / 7 + 1:
				_ladder = step / 7 + 1
				_keep_ladder(rec)
			if times > 1:
				print("HARMLADDER ladder %d of %d" % [_ladder, times])
		if only > 0 and level != only:
			continue
		_clear()
		cops.heat.clear()
		await _wait(1.0)
		rec.shadow.clear()               # (each level begins on full health, whatever the level below left)
		_fresh = true
		me.global_position = main.ground(Vector3(home.x, 0, home.z)) + Vector3.UP      # (the ground is added to the height given: from home itself they were dropped some 7 m and hurt)
		me.velocity = Vector3.ZERO
		var began := _now()
		_level_now = level
		_empty_since = began
		_life = {}
		_fired = {}
		_turned = {}
		_held = [0, 0, 0]
		var next_life := began
		var steps := Engine.get_physics_frames()
		var next_who := began + 5.0
		var next_force := began + 30.0       # (once they have had time to get there)
		var force := [0.0, 0.0, 0.0, 0]      # after the player, of those with a clear line, of those within 5 m; samples
		var stay: float = seven if level == 7 else (secs if secs > 0.0 else float(STAY[level]))
		while _now() - began < stay:
			cops.heat[1] = float(level_at[level - 1]) + 0.5
			cops._last_crime[1] = cops._now()
			cops.arrest[1] = 0.0         # (nobody is arrested here: an arrest puts the player at the police station, and the rest of the level was measured there)
			health_low = minf(health_low, float(main.combat.health_of(1)))
			await get_tree().physics_frame
			_count_turns()
			if _now() >= next_life:
				next_life += 0.5
				_arrived()
			if _now() >= next_force:
				next_force += 2.0
				_count_force(force)
			if only > 0 and _now() >= next_who:
				next_who += 5.0
				_who(_now() - began)
		if int(force[3]) > 0:
			print("HARMLADDER level %d force, on average from 30 s on: %.1f after the player within 150 m, %.1f with a clear line, %.1f within 5 m" % [level, force[0] / force[3], force[1] / force[3], force[2] / force[3]])
		print("HARMLADDER level %d stood for %.0f s, the game at %d%% of its full speed" % [level, _now() - began, roundi((Engine.get_physics_frames() - steps) / (_now() - began) / Engine.physics_ticks_per_second * 100.0)])
	cops.heat.clear()
	_clear()
	_listening = false
	_say(int(cops.stats.get("busts", 0)) == busts, "nobody was arrested: the player stood in one place at every level (%d arrests)" % (int(cops.stats.get("busts", 0)) - busts))
	_say(_timed >= LIVES_LEAST and _wrong.is_empty(), "the recorder's time from full to dead is this check's own stopwatch's, first hit to last (%d lives, %d timed otherwise%s)" % [_timed, _wrong.size(), "" if _wrong.is_empty() else ": " + ", ".join(_wrong.slice(0, 4))])
	_keep_ladder(rec)
	var table: Array = rec.summary(_all_rows)
	for s in table:
		print("HARMLADDER level %d: %d hits, the first %.1f s in, %.1f damage a second while hit, %d deaths (%d whole lives)%s; worst %s (%d%%)" % [
			int(s["level"]), int(s["hits"]), float(s["first"]), float(s["per_second"]), int(s["deaths"]), int(s["lives"]),
			(", %.1f s from full to dead (the median; %.1f to %.1f)" % [float(s["to_dead"]), float(s["fastest"]), float(s["slowest"])]) if float(s["to_dead"]) >= 0.0 else "",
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
	# Item 622: a steady ramp. Each level's time from full health to dead (the median life) lands within 20% of its
	# target, and the times fall level by level.
	var last_t := INF
	for lv in TARGETS:
		var runs: Array = _by_ladder.get(lv, [])            # [median, lives] of each ladder that had enough lives at it
		runs = runs.filter(func(r): return int(r[1]) >= LIVES_LEAST)
		runs.sort_custom(func(a, b): return float(a[0]) < float(b[0]))
		var got: float = float(runs[runs.size() / 2][0]) if runs.size() == times else -1.0      # (a ladder short of lives at a level: the level is not judged, and fails)
		var want: float = TARGETS[lv]
		if times > 1:
			print("HARMLADDER TIMES level %d: %s; the middle %.2f s, highest less lowest %.2f s" % [lv, ", ".join(_by_ladder.get(lv, []).map(func(r): return "%.2f s (%d lives)" % r)), got, float(runs[-1][0]) - float(runs[0][0]) if not runs.is_empty() else -1.0])
		_say(got >= want * 0.8 and got <= want * 1.2, "level %d takes %.2f s from full to dead (target %.1f s, within 20%%; the middle of %d ladders, each the median of at least %d lives: %d had them)" % [lv, got, want, times, LIVES_LEAST, runs.size()])
		_say(got >= 0.0 and got < last_t, "level %d is quicker than the level below (%.1f s < %.1f s)" % [lv, got, last_t])
		last_t = got if got >= 0.0 else last_t
	var path := "user://logs/harm_%s.csv" % Time.get_date_string_from_system()
	var lines: int = FileAccess.get_file_as_string(path).split("\n", false).size() if FileAccess.file_exists(path) else 0
	_say(lines > 1, "the file has the rows (%d lines in %s)" % [lines, path.get_file()])
	rec.rows.assign(_all_rows)
	var text: String = rec.copy_text()
	_say(text.contains("level 7"), "Copy harm report names level seven (%d characters)" % text.length())
	print("HARMLADDER: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## A ladder is over: its rows are kept, and each level's median put by.
var _all_rows: Array = []
func _keep_ladder(rec: Node) -> void:
	for s in rec.summary(rec.rows):
		_by_ladder.get_or_add(int(s["level"]), []).append([snappedf(float(s["to_dead"]), 0.01), int(s["lives"])])
	_all_rows.append_array(rec.rows)
	rec.rows.clear()


## Each physics frame of a life: who has a turn to fire (police.gd "fire_at_once"; none while there is no limit).
func _count_turns() -> void:
	if _fresh:
		return
	var have: Dictionary = cops.turns.get(1, {}) if cops.get("turns") is Dictionary else {}
	for id in have:
		_turned[id] = true
	_held[0] += have.size()
	_held[1] += 1
	_held[2] = maxi(_held[2], have.size())


## One sample of who is after the player, added into `sum`: [all, with a clear line, within 5 m, samples].
func _count_force(sum: Array) -> void:
	var here: Vector3 = me.global_position
	for n in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(n) or n.dead or int(n.get("foe")) != 1 or n.global_position.distance_to(here) > 150.0:
			continue
		sum[0] += 1.0
		if n.global_position.distance_to(here) <= 5.0:
			sum[2] += 1.0
		var q := PhysicsRayQueryParameters3D.create(n.global_position + Vector3.UP * 0.5, here + Vector3.UP * 0.4)
		q.exclude = [n.get_rid()]
		var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
		if hit.is_empty() or hit.collider == me:
			sum[1] += 1.0
	sum[3] += 1


## What has arrived, sampled twice a second while a life runs (the recorder's shadow below full): officers within their
## own firing range of the player, with a clear line, how far off, police vehicles within the range they shoot from, and
## the shots fired. Added into _life until the life ends (_say_life).
func _arrived() -> void:
	if _fresh:
		return                    # (nobody has hit them since the last death)
	var here: Vector3 = me.global_position
	if _life.is_empty():
		_life = {"n": 0, "of": 0.0, "in": 0.0, "clear": 0.0, "off": 0.0, "cars": 0.0, "units": 0.0, "shots": {}, "from": _now(), "steps": Engine.get_physics_frames()}
	_life["n"] += 1
	for o in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(o) or o.dead or int(o.get("foe")) != 1:
			continue
		var d: float = o.global_position.distance_to(here)
		if d > 150.0:
			continue
		var id: int = o.get_instance_id()
		var seen: Array = _life["shots"].get(id, [int(o.shots), int(o.shots)])
		seen[1] = int(o.shots)
		_life["shots"][id] = seen
		_life["of"] += 1.0
		if d > float(o.shoots_from) or o.hold_fire:
			continue
		_life["in"] += 1.0
		_life["off"] += d
		var q := PhysicsRayQueryParameters3D.create(o.global_position + Vector3.UP * 0.5, here + Vector3.UP * 0.4)
		q.exclude = [o.get_rid()]
		var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
		if hit.is_empty() or hit.collider == me:
			_life["clear"] += 1.0
	for u in cops.units:
		if is_instance_valid(u["node"]):
			_life["units"] += 1.0
			if u["node"].global_position.distance_to(here) <= float(cops.response["fire_range"]):
				_life["cars"] += 1.0


## A life's line: what arrived while it ran, how long nobody hit before it, and the machine.
func _say_life(ended: float) -> void:
	var began := _hit_at
	var line := "HARMLADDER LIFE level %d: %.2f s, the first hit %.1f s after the last death" % [_level_now, ended - began, began - _empty_since]
	_empty_since = ended
	if not _life.is_empty():
		var n := float(_life["n"])
		var shots := 0
		for seen in _life["shots"].values():
			shots += int(seen[1]) - int(seen[0])
		var span := maxf(_now() - float(_life["from"]), 0.001)
		line += ", %.1f of %.1f officers in range (%.1f with a clear line, %.1f m off), %.1f of %.1f vehicles within %.0f m, %.1f shots/s" % [
			_life["in"] / n, _life["of"] / n, _life["clear"] / n, _life["off"] / maxf(_life["in"], 1.0), _life["cars"] / n, _life["units"] / n, float(cops.response["fire_range"]), shots / maxf(span, 0.5)]
		line += ", %.0f steps/s" % ((Engine.get_physics_frames() - int(_life["steps"])) / maxf(span, 0.5))
	var out: Array = []
	if OS.get_name() == "macOS" and OS.execute("/usr/sbin/sysctl", ["-n", "vm.loadavg"], out) == 0 and not out.is_empty():
		line += ", load " + str(out[0]).strip_edges().get_slice(" ", 1)
	line += "; %d fired, %d had a turn, %.1f at once and at most %d" % [_fired.size(), _turned.size(), float(_held[0]) / maxf(_held[1], 1.0), _held[2]]
	print(line)
	_life = {}
	_fired = {}
	_turned = {}
	_held = [0, 0, 0]


## Everybody of the police within 150 m who is after the player: where, how fast, and what a line from them meets.
func _who(at: float) -> void:
	var here: Vector3 = me.global_position
	print("HARMLADDER WHO at %.0f s, the player at %s:" % [at, here.snapped(Vector3.ONE * 0.1)])
	for n in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(n) or int(n.get("foe")) != 1 or n.global_position.distance_to(here) > 150.0:
			continue
		var from: Vector3 = n.global_position + Vector3.UP * 0.5
		var q := PhysicsRayQueryParameters3D.create(from, here + Vector3.UP * 0.4)
		q.exclude = [n.get_rid()]
		var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
		var what := "nothing"
		if not hit.is_empty():
			what = "the player" if hit.collider == me else "%s %s at %.1f m" % [hit.collider.get_class(), str(hit.collider.get_path()).right(70), from.distance_to(hit.position)]
		print("HARMLADDER WHO   %s %s %.1f m off at %s, %.1f m/s, %d shots, no view for %.1f s, stuck %.1f, dead %s; their line meets %s" % [n.name, n.get("def_id"),
			n.global_position.distance_to(here), n.global_position.snapped(Vector3.ONE * 0.1), n.linear_velocity.length(), int(n.shots), float(n._no_view), float(n._stuck), n.dead, what])


## This check's own time for each life, from the rows as they come: the first hit on full health to the last.
func _stopwatch(row: Dictionary) -> void:
	if not _listening:
		return
	if _fresh:
		_hit_at = float(row["time"])
	_fresh = bool(row["died"])
	if _fresh:
		_say_life(float(row["time"]))
		_timed += 1
		var mine: float = float(row["time"]) - _hit_at
		if absf(mine - float(row["from_full_s"])) > 0.05:
			_wrong.append("level %d %.2f s, the recorder %.2f" % [int(row["level"]), mine, float(row["from_full_s"])])


## A life begun at one level and ended at another is a death, and neither level's time.
func _crossing(rec: Node, level_at: Array) -> void:
	rec.rows.clear()
	rec.shadow.clear()
	for level in [3, 4]:
		cops.heat[1] = float(level_at[level - 1]) + 0.5
		cops._last_crime[1] = cops._now()
		await get_tree().physics_frame
		await get_tree().physics_frame
		rec.record(1, float(main.combat.max_health()) * 0.6, 0, {})
	var deaths := 0
	var lives := 0
	for s in rec.summary(rec.rows):
		deaths += int(s["deaths"])
		lives += int(s["lives"])
	_say(deaths == 1 and lives == 0, "a life begun at level three and ended at four is a death and no level's time (%d deaths, %d timed)" % [deaths, lives])
	rec.rows.clear()
	rec.shadow.clear()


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
