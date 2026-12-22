extends Node
## How the fast cars came onto Oxgate's junction (item 783, run 2; Gemini rows 411 and 413, from Codex rows 403 and
## 406). Read-only: no change to core/ or mods/. Run 1 (tools/turn_brake.gd, Iteration 792) showed a car on its
## approach slows in time, and one put on the junction's own stretch 25 m out at 20 m/s comes in at the recording's
## 12 m/s. Codex found both fast east-to-north Borg 220s first logged 23.23 and 25.24 m out at 19.14 and 19.26 m/s,
## and worked out that with the player at (-6462, 7800) the far crowd's handover (core/far_crowd.gd _hand_check: a far
## car whose place HAND_LOOK = 0.8 s ahead is inside a player's 150 m ring) on region way 32's lane -2049 (z 7948.25,
## heading west, 19.448 m/s) falls 10.85 to 26.40 m before the junction's middle; with the player at z 7820 (the
## control) it falls 65.79 to 81.35 m out.
##
## What it does. In the game itself (core/main.tscn, the region map, clear weather, 13:00, no police, nobody on foot,
## the traffic as the game has it), the player is held standing at each placement, looking north at the junction,
## for RUN_SECS. Every car ambient hands over from that lane (its far_id begins "-2049 ") is followed: its far_id, the
## exact handover place (ambient's own c["from"]), speed and distance to the junction's middle, the stretch it was
## given and its first turn choice (c["next"] at the handover), where it switched from the straight onto the turn
## (ambient.gd near 1205 switches at dist < 9 m), and its speed 9 m out.
##
##   --handover          both placements and the verdict (HANDOVER_TRACE: LATE, NOT_LATE or UNKNOWN; exit 0, 2, 3)
##   --ht-break=same     a made fault: the control is placed where the near placement is (z 7800), so the control
##                       no longer differs and the verdict must change to NOT_LATE
##
## The limits, written before the first run (2026-12-21 23:17) and not moved after it:
const JUDGE_AT := 9.0          # metres out where the entry speed is read (as tools/turn_brake.gd)
const TURN_SPEED := 5.0        # m/s 9 m out: over it is a fast entry (ambient.gd CORNER 4.5 + turn_brake's 0.5 slack)
const LATE := 40.0             # handed over nearer than this at full speed is late (turn_brake run 1: from 40 m it slowed to 4.6)
const MIN_HANDED := 3          # fewer lane handovers than this at a placement: UNKNOWN
const RUN_SECS := 150.0        # per placement
const FOLLOW_SECS := 12.0      # a handed car is followed this long, or until it is 30 m past the junction
const JUNCTION := Vector2(-6450.0, 7950.0)
const LANE := "-2049 "         # far_id prefix: region way 32, lane 0, the way's backward direction (westbound)
const PLACES := [["near", Vector2(-6462.0, 7800.0)], ["control", Vector2(-6462.0, 7820.0)]]
const CODEX := {"near": [10.85, 26.40], "control": [65.79, 81.35]}

var main: Node
var city: Node
var ambient: Node
var far: Node
var me: Node3D
var brk: Array = []
var _stand := Vector3.INF
var _yaw := 0.0


func _ready() -> void:
	Net.no_capture = true
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--ht-break="):
			brk.append(arg.get_slice("=", 1))
	call_deferred("_run")


func _hold_me() -> void:
	if _stand != Vector3.INF and me.global_position.distance_to(_stand) > 0.5:
		me.global_position = _stand
	me.rotation.y = _yaw
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	far = main.get("far_crowd")
	if far == null:
		print("HANDOVER_TRACE: UNKNOWN (no far crowd)")
		get_tree().quit(3)
		return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	print("HANDOVER_TRACE limits: a fast entry is over %.1f m/s %.0f m out; a handover nearer than %.0f m is late; %d lane handovers a placement at least; %.0f s a placement" % [TURN_SPEED, JUDGE_AT, LATE, MIN_HANDED, RUN_SECS])
	print("HANDOVER_TRACE far crowd: CAR_FROM %.0f m, HAND_LOOK %.1f s" % [far.CAR_FROM, far.HAND_LOOK])
	var res: Dictionary = {}
	for pl: Array in PLACES:
		var where: String = pl[0]
		var at: Vector2 = pl[1]
		if where == "control" and brk.has("same"):
			at = PLACES[0][1]
		res[where] = await _place(where, at)
	# The verdict.
	var n: Dictionary = res["near"]
	var c: Dictionary = res["control"]
	if n["cars"].size() < MIN_HANDED or c["cars"].size() < MIN_HANDED:
		print("HANDOVER_TRACE: UNKNOWN (lane handovers: near %d, control %d, fewer than %d)" % [n["cars"].size(), c["cars"].size(), MIN_HANDED])
		get_tree().quit(3)
		return
	var near_late: bool = n["late"] == n["cars"].size()
	var ctrl_clear: bool = c["late"] == 0
	var near_fast: int = n["fast_turns"]
	var ctrl_fast: int = c["fast_turns"]
	var ctrl_turned_ok: bool = c["turns"] > 0 and ctrl_fast == 0
	var why := "near: %d of %d handed over late (%.1f to %.1f m out), %d of %d turns fast; control: %d of %d late (%.1f to %.1f m out), %d of %d turns fast" % [
			n["late"], n["cars"].size(), n["lo"], n["hi"], near_fast, n["turns"], c["late"], c["cars"].size(), c["lo"], c["hi"], ctrl_fast, c["turns"]]
	if near_late and ctrl_clear and near_fast > 0 and ctrl_turned_ok:
		print("HANDOVER_TRACE: LATE (the fast entries come from a late handover: every near handover is under %.0f m out at full speed and its turns come in fast; the control's are handed over far enough out and turn at the turn's speed. %s)" % [LATE, why])
		get_tree().quit(0)
	elif near_fast > 0 and n["turns"] > 0 and c["turns"] == 0:
		print("HANDOVER_TRACE: UNKNOWN (the control had no turn to compare. %s)" % why)
		get_tree().quit(3)
	elif n["turns"] == 0:
		print("HANDOVER_TRACE: UNKNOWN (no near handover turned. %s)" % why)
		get_tree().quit(3)
	else:
		print("HANDOVER_TRACE: NOT_LATE (the late handover does not explain the fast entries here. %s)" % why)
		get_tree().quit(2)


## One placement: the player held at `at` looking north at the junction; every lane handover followed.
func _place(where: String, at: Vector2) -> Dictionary:
	var out := {"cars": [], "late": 0, "turns": 0, "fast_turns": 0, "lo": INF, "hi": -INF}
	_stand = Vector3(at.x, city.height(at.x, at.y) + 1.0, at.y)
	var dz := absf(JUNCTION.y - 1.75 - at.y)
	var cross_x: float = at.x + sqrt(maxf(0.0, far.CAR_FROM * far.CAR_FROM - dz * dz))
	# Looking halfway between the junction and the lane 8 m inside the ring (the middle of the 0.8 s window): a far car is handed over
	# only where the player sees it (ambient.gd _in_view). Run 2's first pass looked at the junction, and from z 7820
	# the window, 66 to 81 m east of it, was outside the camera: no handover at all; looking at the window itself, the 2 handed cars left the traffic before the junction.
	var to_j := Vector3((cross_x + 8.0 + JUNCTION.x) * 0.5 - at.x, 0.0, JUNCTION.y - 1.75 - at.y)
	_yaw = atan2(-to_j.x, -to_j.z)          # (forward is -Z)
	_hold_me()
	print("HANDOVER_TRACE %s: player held at (%.0f, %.0f) looking %.0f deg; the lane meets the %.0f m ring %.2f m east of the junction; Codex's window %.2f to %.2f m out" % [
			where, at.x, at.y, rad_to_deg(_yaw), far.CAR_FROM, cross_x - JUNCTION.x, CODEX[where][0], CODEX[where][1]] if not (where == "control" and brk.has("same")) else
			"HANDOVER_TRACE %s: MADE FAULT, the control is held at (%.0f, %.0f), the near placement" % [where, at.x, at.y])
	# The ground loaded, and the traffic that was handed over for the last placement gone.
	var t0 := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty() or not city.is_loaded(city.cell_of(Vector3(JUNCTION.x + 60.0, 0.0, JUNCTION.y)))) and Time.get_ticks_msec() - t0 < 90000:
		_hold_me()
		await get_tree().create_timer(0.25).timeout
	var seen: Dictionary = {}
	for c: Dictionary in ambient.cars:
		if is_instance_valid(c["node"]):
			seen[c["node"].get_instance_id()] = true      # (cars here before the clock starts are not this placement's)
	var follow: Array = []                  # [car dict, record]
	var clock := 0.0
	var j3 := Vector3(JUNCTION.x, 0.0, JUNCTION.y)
	while clock < RUN_SECS or not follow.is_empty():
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		clock += dt
		_hold_me()
		if clock < RUN_SECS:
			for c: Dictionary in ambient.cars:
				var node = c["node"]
				if not is_instance_valid(node) or seen.has(node.get_instance_id()):
					continue
				seen[node.get_instance_id()] = true
				if not str(node.get("far_id")).begins_with(LANE):
					continue
				var from: Vector3 = c["from"]
				var v: Vector3 = node.linear_velocity * Vector3(1, 0, 1)
				var rec := {"far_id": str(node.far_id), "at": from, "speed": v.length(), "dist": (from - j3).dot(Vector3(1, 0, 0)), "t": clock,
						"a": c["a"], "b": c["b"], "next": c["next"], "turn": _turn_of(c["a"], c["b"], c["next"]), "switch": NAN, "switched_to": "",
						"entry": NAN, "entry_brake": NAN, "line": "", "kind": str(node.get("kind_id") if node.get("kind_id") != null else node.name), "end": ""}
				print("HANDOVER_TRACE %s handover %s at t %.2f s: at (%.2f, %.2f), %.3f m/s, %.2f m out; stretch %s>%s, first choice %s (%s)" % [
						where, rec["far_id"], clock, from.x, from.z, rec["speed"], rec["dist"], rec["a"], rec["b"], rec["next"], rec["turn"]])
				follow.append([c, rec, 0.0])
		for f: Array in follow.duplicate():
			var c: Dictionary = f[0]
			var rec: Dictionary = f[1]
			f[2] = float(f[2]) + dt
			var node = c["node"]
			var gone: bool = not is_instance_valid(node) or not ambient.cars.has(c)
			if not gone:
				var p: Vector3 = node.global_position
				var d: float = (p - j3).dot(Vector3(1, 0, 0))
				var sp: float = (node.linear_velocity * Vector3(1, 0, 1)).length()
				rec["last"] = "last seen %.1f m out at %.1f m/s on %s>%s" % [d, sp, c["a"], c["b"]]
				if is_nan(float(rec["switch"])) and c["a"] != rec["a"]:
					rec["switch"] = d
					rec["switched_to"] = "%s>%s (%s), then %s" % [c["a"], c["b"], _turn_of(rec["a"], c["a"], c["b"]) if c["a"] == rec["b"] else "?", c["next"]]
					if c["a"] == rec["b"]:
						rec["turn"] = _turn_of(rec["a"], c["a"], c["b"])     # (what it took at the junction, if it changed)
				if is_nan(float(rec["entry"])) and d <= JUDGE_AT and float(rec["dist"]) > JUDGE_AT:
					rec["entry"] = sp
					rec["entry_brake"] = node.in_brake
					rec["line"] = "%s, stopping %s, q_by %s" % [c.get("line", ""), c.get("stopping", false), c.get("q_by") != null]
				if d < -30.0 or (absf(p.z - JUNCTION.y) > 30.0 and absf(p.x - JUNCTION.x) < 30.0):
					rec["end"] = "past"
			else:
				rec["end"] = "left the traffic (%s)" % rec.get("last", "never seen after")
			if rec["end"] == "" and float(f[2]) > FOLLOW_SECS:
				rec["end"] = "followed %.0f s" % FOLLOW_SECS
			if rec["end"] != "":
				follow.erase(f)
				_report(where, rec, out)
	print("HANDOVER_TRACE %s: %d lane handovers, %d late (under %.0f m out), from %.2f to %.2f m out; %d turned, %d of them fast; ambient stats hand_full %d, hand_skipped %d" % [
			where, out["cars"].size(), out["late"], LATE, out["lo"], out["hi"], out["turns"], out["fast_turns"], int(ambient.stats.get("hand_full", 0)), int(ambient.stats.get("hand_skipped", 0))])
	# The handed cars taken out before the next placement.
	for c: Dictionary in ambient.cars.duplicate():
		if is_instance_valid(c["node"]) and str(c["node"].get("far_id")).begins_with(LANE):
			ambient.cars.erase(c)
			c["node"].queue_free()
	return out


func _report(where: String, rec: Dictionary, out: Dictionary) -> void:
	out["cars"].append(rec)
	var d: float = rec["dist"]
	out["lo"] = minf(out["lo"], d)
	out["hi"] = maxf(out["hi"], d)
	if d < LATE and float(rec["speed"]) > TURN_SPEED:
		out["late"] += 1
	var turned: bool = rec["turn"] in ["right", "left"]
	var fast: bool = turned and not is_nan(float(rec["entry"])) and float(rec["entry"]) > TURN_SPEED
	if turned:
		out["turns"] += 1
		if fast:
			out["fast_turns"] += 1
	print("HANDOVER_TRACE %s car %s: far_id %s, handed over at (%.2f, %.2f) %.3f m/s %.2f m out; first choice %s, took %s; the straight switched %s; %s 9 m out%s; %s" % [
			where, "FAST" if fast else ("turn" if turned else "straight"), rec["far_id"], rec["at"].x, rec["at"].z, rec["speed"], d, rec["next"], rec["turn"],
			("at %.2f m out to %s" % [rec["switch"], rec["switched_to"]]) if not is_nan(float(rec["switch"])) else "not seen",
			("%.2f m/s, brake %.2f" % [rec["entry"], rec["entry_brake"]]) if not is_nan(float(rec["entry"])) else "no speed",
			(" (line %s)" % rec["line"]) if rec["line"] != "" else "", rec["end"]])


## Which way a car on a>b going on to n turns at b: right, left, straight or back.
func _turn_of(a: Vector2i, b: Vector2i, n: Vector2i) -> String:
	if n == a:
		return "back"
	var d1: Vector2 = (city.corner_flat(b) - city.corner_flat(a)).normalized()
	var d2: Vector2 = (city.corner_flat(n) - city.corner_flat(b)).normalized()
	if d1.dot(d2) > 0.7:
		return "straight"
	return "right" if ambient._right(Vector3(d1.x, 0.0, d1.y)).dot(Vector3(d2.x, 0.0, d2.y)) > 0.0 else "left"
