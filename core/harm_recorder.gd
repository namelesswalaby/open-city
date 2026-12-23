extends Node
## The harm recorder (item 621; walaby, 2026-12-18: "make like a debug god mode that records the
## damage so we can create better escalation stages on that data, so youre not just invincible
## but we can track how fast your life drains when under the full android force and gauge it
## from there").
##
## In god mode (the testers' helper, core/debug_menu.gd, behind the cheat base:debug_menu) a
## player takes no harm. With this recorder every hit that god mode turns away is still worked
## out (the guard's share of a blow from in front, as core/combat.gd takes it; not the body part's
## extra, which would cut and mark the body) and taken off a **shadow health** that only the
## recorder keeps. When the shadow runs out a "would have died" row is written and it fills
## again, so the player plays on untouched and the file says how often they would have died.
##
## A row per hit (host) to user://logs/harm_<date>.csv: when, the player, the wanted level and
## the seconds at that level, the source (who or what hit them: a person's kind, "a unit's
## gun", a vehicle, a fall, bleeding), the police agency at that level, the weapon, the
## distance, where the player was (on foot, in a vehicle's kind, indoors), the damage, the
## shadow health after it, and "died" when the shadow ran out.
##
## "Copy harm report" on the pause card: copy_text(), for each level reached, the time to the
## first hit after reaching it, the damage a second while being hit, each death's time from full,
## and the worst source. tools/harm_ladder.gd (--harmladder) stands a god-mode player at each
## level and prints the curve. The numbers are in mods/base/ui/harm.json.

const FILE := "user://logs/harm_%s.csv"
const HEAD := "time,player,level,at_level_s,source,agency,weapon,distance_m,where,damage,shadow,died"

var main: Node
var conf := {"full": 100.0, "keep_rows": 20000, "near_source": 4.0}
var rows: Array = []                 # every row this session, newest last (dictionaries)
var shadow: Dictionary = {}          # peer -> shadow health
var since_full: Dictionary = {}      # peer -> when the first hit on a full shadow landed: a life is timed from there
var _clock_old := OS.get_cmdline_user_args().has("--harm-break=clock")     # made fault: a life timed from the death before, at whatever level (as it was; tools/harm_ladder.gd must FAIL)
var _whole: Dictionary = {}          # peer -> this life has been at one wanted level since its first hit
var _level: Dictionary = {}          # peer -> [level, since]
var last_copied := ""
var _file_day := ""


func setup(m: Node) -> void:
	main = m
	for f in Mods.data("ui"):
		if str(f).ends_with(":harm") and Mods.data("ui")[f] is Dictionary:
			conf.merge(Mods.data("ui")[f], true)


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


## Host: notes when each god-mode player's wanted level changes, so a row's "at_level_s" counts
## from reaching the level, not from the first hit at it.
func _physics_process(_delta: float) -> void:
	if not multiplayer.is_server() or main == null or main.get("debug_menu") == null or main.debug_menu.god.is_empty():
		return
	var cops: Node = Hooks.get_node_or_null("base_police")
	if cops == null or not cops.has_method("level_of"):
		return
	for peer in main.debug_menu.god:
		var level := int(cops.level_of(int(peer)))
		var lv: Array = _level.get(int(peer), [-1, 0.0])
		if int(lv[0]) != level:
			_level[int(peer)] = [level, _now()]
			_whole[int(peer)] = _clock_old


## Called by core/combat.gd for a hit god mode turned away (host).
func record(peer: int, amount: float, by: int, info: Dictionary) -> void:
	if amount <= 0.0:
		return
	var p: Node3D = main.players.get_node_or_null(str(peer)) if main.get("players") != null else null
	var level := 0
	var agency := ""
	var cops: Node = Hooks.get_node_or_null("base_police")
	if cops != null and cops.has_method("level_of"):
		level = int(cops.level_of(peer))
		if level > 0 and cops.has_method("row_of"):
			agency = str(cops.row_of(level).get("name", ""))
	var lv: Array = _level.get(peer, [-1, _now()])
	if int(lv[0]) != level:
		lv = [level, _now()]
		_level[peer] = lv
		_whole[peer] = _clock_old
	var full := float(conf["full"])
	if main.get("combat") != null and main.combat.has_method("max_health"):
		full = float(main.combat.max_health())
	# A life runs from the first hit on full health to the last. (It ran from the death before, whenever that
	# was: the first death at a level then had the police's drive there in it, and the levels before.)
	if not shadow.has(peer) or float(shadow[peer]) >= full:
		shadow[peer] = full
		if not (_clock_old and since_full.has(peer)):
			since_full[peer] = _now()
		_whole[peer] = true
	var src := _source(p, by, info)
	shadow[peer] = float(shadow[peer]) - amount
	var died := float(shadow[peer]) <= 0.0
	var row := {
		"time": _now(), "player": peer, "level": level, "at_level_s": snappedf(_now() - float(lv[1]), 0.1),
		"source": src[0], "agency": agency, "weapon": str(info.get("weapon", "")), "distance_m": src[1],
		"where": _where(p), "damage": snappedf(amount, 0.01), "shadow": snappedf(maxf(0.0, float(shadow[peer])), 0.01),
		"died": died, "from_full_s": snappedf(_now() - float(since_full.get(peer, _now())), 0.01),
		"whole": bool(_whole.get(peer, true)),
	}
	rows.append(row)
	if rows.size() > int(conf["keep_rows"]):
		rows.pop_front()
	_write(row)
	Hooks.emit("harm_recorded", row)
	if died:
		shadow[peer] = full
		if _clock_old:
			since_full[peer] = _now()


## What hit them, and from how far: the nearest person or vehicle to the shot's "from".
func _source(p: Node3D, by: int, info: Dictionary) -> Array:
	if info.has("bleeding"):
		return ["bleeding", -1.0]
	if info.has("fall"):
		return ["a fall", -1.0]
	if info.has("drowning"):
		return ["drowning", -1.0]
	if info.get("vehicle") is Node:
		return ["run over by %s" % str(info["vehicle"].get("def_id")), 0.0]
	if by > 0:
		return ["player %d" % by, (info["from"] as Vector3).distance_to(p.global_position) if info.get("from") is Vector3 and p != null else -1.0]
	var from = info.get("from")
	if not from is Vector3:
		return ["unknown", -1.0]
	var best = null
	var best_d := float(conf["near_source"])
	for group in ["npcs", "vehicles"]:
		for n in get_tree().get_nodes_in_group(group):
			if n is Node3D and is_instance_valid(n):
				var d: float = (n as Node3D).global_position.distance_to(from)
				if d < best_d:
					best_d = d
					best = n
	var dist: float = (from as Vector3).distance_to(p.global_position) if p != null else -1.0
	if best == null:
		return ["unknown", snappedf(dist, 0.1)]
	var kind: String = str(best.get("def_id")) if best.get("def_id") != null else str(best.name)
	if best.has_meta("police_unit"):
		kind += " (police)"
	return [kind, snappedf(dist, 0.1)]


func _where(p: Node3D) -> String:
	if p == null:
		return ""
	if p.get("in_car") and is_instance_valid(p.get("vehicle")):
		return "in %s" % str(p.vehicle.get("def_id"))
	if p.get("indoors") == true:
		return "indoors"
	return "on foot"


func _write(row: Dictionary) -> void:
	var day := Time.get_date_string_from_system()
	var path := FILE % day
	DirAccess.make_dir_recursive_absolute("user://logs")
	var fresh := not FileAccess.file_exists(path)
	var f := FileAccess.open(path, FileAccess.READ_WRITE if not fresh else FileAccess.WRITE)
	if f == null:
		return
	f.seek_end()
	if fresh:
		f.store_line(HEAD)
	var cells: Array = []
	for k in HEAD.split(","):
		cells.append(str(row.get(k, "")).replace(",", ";"))
	f.store_line(",".join(cells))
	f.close()


## Per level: [level, rows, first hit after reaching it (s), damage a second while hit, deaths,
## the time from full to dead (s; the median life, and the fastest and slowest), the worst source and its share]. From `list` (rows).
## A life that was at two levels, or had an arrest in it, is a death but is no level's time ("lives" counts the rest).
static func summary(list: Array) -> Array:
	var by_level: Dictionary = {}
	for r in list:
		var lv := int(r["level"])
		var s: Dictionary = by_level.get_or_add(lv, {"rows": 0, "first": INF, "damage": 0.0, "t0": INF, "t1": -INF, "deaths": 0, "lives": [], "sources": {}})
		s["rows"] += 1
		s["first"] = minf(float(s["first"]), float(r["at_level_s"]))
		s["damage"] += float(r["damage"])
		s["t0"] = minf(float(s["t0"]), float(r["time"]))
		s["t1"] = maxf(float(s["t1"]), float(r["time"]))
		if bool(r["died"]):
			s["deaths"] += 1
			if bool(r.get("whole", true)):
				s["lives"].append(float(r["from_full_s"]))
		s["sources"][str(r["source"])] = float(s["sources"].get(str(r["source"]), 0.0)) + float(r["damage"])
	var out: Array = []
	var levels := by_level.keys()
	levels.sort()
	for lv in levels:
		var s: Dictionary = by_level[lv]
		var span := maxf(float(s["t1"]) - float(s["t0"]), 0.5)
		var worst := ""
		var worst_amount := 0.0
		for k in s["sources"]:
			if float(s["sources"][k]) > worst_amount:
				worst_amount = float(s["sources"][k])
				worst = k
		var lives: Array = s["lives"]
		lives.sort()
		var n := lives.size()
		var median: float = -1.0 if n == 0 else (float(lives[(n - 1) / 2]) + float(lives[n / 2])) * 0.5
		out.append({"level": lv, "hits": s["rows"], "first": float(s["first"]), "per_second": float(s["damage"]) / span,
			"deaths": s["deaths"], "lives": n, "to_dead": median,
			"fastest": float(lives[0]) if n > 0 else -1.0, "slowest": float(lives[-1]) if n > 0 else -1.0,
			"worst": worst, "worst_share": worst_amount / maxf(float(s["damage"]), 0.001)})
	return out


## "Copy harm report": the summary as text, copied to the clipboard.
func copy_text() -> String:
	var lines: Array = ["Open City harm report (god mode, shadow health %d): %d hits recorded this session" % [int(conf["full"]), rows.size()]]
	if rows.is_empty():
		lines.append("Nothing recorded: turn on god mode (F7, behind the cheat) and get hurt.")
	for s in summary(rows):
		lines.append("level %d: %d hits, the first %.1f s after reaching it, %.1f damage a second while hit, %d deaths%s; worst: %s (%d%%)" % [
			int(s["level"]), int(s["hits"]), float(s["first"]), float(s["per_second"]), int(s["deaths"]),
			(", %.1f s from full to dead (the median of %d)" % [float(s["to_dead"]), int(s["lives"])]) if float(s["to_dead"]) >= 0.0 else "",
			str(s["worst"]), roundi(float(s["worst_share"]) * 100.0)])
	last_copied = "\n".join(lines)
	if DisplayServer.get_name() != "headless":
		DisplayServer.clipboard_set(last_copied)
	return last_copied
