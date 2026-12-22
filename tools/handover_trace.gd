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
## Run 3 (Gemini rows 456 and 488, from Codex row 446). Codex found that a control car assigned a turn and then lost
## before 9 m out, or stopped short of it, counted as a turn with no fast entry, so three lost or stopped control cars gave
## LATE with exit 0. Now a turn counts only when it is completed: the car was seen to switch from the handed stretch onto
## the stretch leaving the junction (a right or a left), and its speed was read 9 m out. Each placement needs at least
## MIN_TURNS completed turns, or the verdict is UNKNOWN. A self-test of the verdict runs first, on Codex's lost and stopped
## cases (each must give UNKNOWN) and two good ones. The control's camera now follows the car it has handed over from the
## window to the junction (the player stays at z 7820, so the handover window does not move; a car in view is not
## retired), looks at the window itself between cars, and runs CONTROL_SECS. Every handed car that leaves the traffic
## says why (ambient's gone_log, a wreck, a driver, or nothing noted), and every far car of the lane offered for
## handover is tested as ambient tests it (in view, road, ground, room) and counted.
##
##   --ht-break=old-count  a made fault: turns counted as run 2 did (the first choice), so the self-test's lost and
##                         stopped cases give LATE and the trace prints HANDOVER_TRACE: FAIL (self-test)
##   --ht-only=near|control  one placement only, for looking (always UNKNOWN, exit 3)
##
## Run 4 (Gemini rows 507 and 511, from Codex rows 505 and 508). A turn was counted at the route switch plus the 9 m
## read, and ambient switches about 9 m before the junction, so a car lost or stopped right after the switch still
## counted. Now a completed turn also needs ARM_MIN of progress observed along the outgoing arm, measured from the
## junction's node along the arm's direction; the self-test adds both post-switch cases (lost 8.9 m after the switch,
## stopped after it with no lateral exit), each must give UNKNOWN. The control moves to (-6525, 7950), 75 m west of the
## junction on Main's open corridor, where its window (74.99 to 90.55 m east, Codex row 508) is in plain view.
##
##   --ht-break=no-arm     a made fault: the arm's progress not required (run 3's count), so the self-test's two
##                         post-switch cases give LATE and the trace prints HANDOVER_TRACE: FAIL (self-test)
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
# Run 3's limits, written before its first run (2026-12-22, item 783 run 3) and not moved after it:
const MIN_TURNS := 1           # completed turns a placement at least, or UNKNOWN
const CONTROL_SECS := 420.0    # the control's run: its handovers are few (run 2: 2 in 150 s)
# Run 4's limits, written before its first run (2026-12-22, item 783 run 4) and not moved after it:
const ARM_MIN := 6.0           # metres of progress along the chosen outgoing arm before a turn counts
const PLACES := [["near", Vector2(-6462.0, 7800.0)], ["control", Vector2(-6525.0, 7950.0)]]
const CODEX := {"near": [10.85, 26.40], "control": [74.99, 90.55]}

const ViewCone := preload("res://core/view_cone.gd")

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
	if not _self_test():
		print("HANDOVER_TRACE: FAIL (self-test: the verdict counts a turn that was not completed)")
		get_tree().quit(1)
		return
	var only := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--ht-only="):
			only = arg.get_slice("=", 1)
	var res: Dictionary = {}
	for pl: Array in PLACES:
		var where: String = pl[0]
		var at: Vector2 = pl[1]
		if only != "" and only != where:      # (--ht-only=near|control: one placement, for looking; never a verdict)
			continue
		if where == "control" and brk.has("same"):
			at = PLACES[0][1]
		res[where] = await _place(where, at)
	if only != "":
		print("HANDOVER_TRACE: UNKNOWN (--ht-only=%s: one placement only, no verdict)" % only)
		get_tree().quit(3)
		return
	# The verdict, from completed turns only.
	var v: Array = _verdict(_tally(res["near"]["cars"]), _tally(res["control"]["cars"]))
	print("HANDOVER_TRACE: %s (%s)" % [v[0], v[2]])
	get_tree().quit(v[1])


## The cars of one placement counted. A turn counts only when completed (rec["done"]); under --ht-break=old-count
## the first choice counts, as in run 2 (Codex row 446's fault).
func _tally(cars: Array) -> Dictionary:
	var out := {"cars": cars.size(), "late": 0, "turns": 0, "fast_turns": 0, "chosen": 0, "lo": INF, "hi": -INF}
	for rec: Dictionary in cars:
		var d: float = rec["dist"]
		out["lo"] = minf(out["lo"], d)
		out["hi"] = maxf(out["hi"], d)
		if d < LATE and float(rec["speed"]) > TURN_SPEED:
			out["late"] += 1
		if rec["turn"] in ["right", "left"]:
			out["chosen"] += 1
		var counted: bool = rec["turn"] in ["right", "left"] if brk.has("old-count") else _completed(rec)
		if counted:
			out["turns"] += 1
			if not is_nan(float(rec["entry"])) and float(rec["entry"]) > TURN_SPEED:
				out["fast_turns"] += 1
	return out


## [word, exit code, why] from the two placements' tallies.
func _verdict(n: Dictionary, c: Dictionary) -> Array:
	var why := "near: %d of %d handed over late (%.1f to %.1f m out), %d completed turns of %d chosen, %d fast; control: %d of %d late (%.1f to %.1f m out), %d completed turns of %d chosen, %d fast" % [
			n["late"], n["cars"], n["lo"], n["hi"], n["turns"], n["chosen"], n["fast_turns"], c["late"], c["cars"], c["lo"], c["hi"], c["turns"], c["chosen"], c["fast_turns"]]
	if n["cars"] < MIN_HANDED or c["cars"] < MIN_HANDED:
		return ["UNKNOWN", 3, "lane handovers fewer than %d. %s" % [MIN_HANDED, why]]
	if n["turns"] < MIN_TURNS or c["turns"] < MIN_TURNS:
		return ["UNKNOWN", 3, "completed turns fewer than %d at a placement. %s" % [MIN_TURNS, why]]
	if n["late"] == n["cars"] and c["late"] == 0 and n["fast_turns"] > 0 and c["fast_turns"] == 0:
		return ["LATE", 0, "the fast entries come from a late handover: every near handover is under %.0f m out at full speed and its turns come in fast; the control's are handed over far enough out and turn at the turn's speed. %s" % [LATE, why]]
	return ["NOT_LATE", 2, "the late handover does not explain the fast entries here. %s" % why]


## A completed turn: switched onto the junction's exit (a right or a left), its speed read 9 m out, and seen at least
## ARM_MIN along the outgoing arm from the junction's node (under --ht-break=no-arm, run 3's count, without the arm).
func _completed(rec: Dictionary) -> bool:
	if not bool(rec.get("onto_exit", false)) or is_nan(float(rec.get("entry", NAN))):
		return false
	return brk.has("no-arm") or float(rec.get("arm", -INF)) >= ARM_MIN


## The verdict tried on made records before the game runs: Codex row 446's lost and stopped control cars must give
## UNKNOWN; a control with a completed slow turn LATE; one with a completed fast turn NOT_LATE.
func _self_test() -> bool:
	var near := []
	for i in 3:
		near.append(_made(20.0, true, 12.0))
	var lost := []
	var stopped := []
	var slow := []
	var fast := []
	for i in 3:
		lost.append(_made(70.0, false, NAN))       # chose a right, left the traffic 14 m out: no switch, no speed 9 m out
		stopped.append(_made(70.0, false, NAN))    # chose a right, stood 30 m out until the follow ended
		slow.append(_made(70.0, i == 0, 4.4 if i == 0 else NAN))
		fast.append(_made(70.0, i == 0, 9.0 if i == 0 else NAN))
	var lost_after := []
	var stopped_after := []
	for i in 3:
		# (run 4: switched onto the exit about 9 m out and read there, then lost 8.9 m after the switch: still 0.1 m short
		# of the junction's node, no progress on the arm; and stopped after the switch, never moving out along the arm)
		lost_after.append(_made(70.0, false, 4.4, true, -0.1))
		stopped_after.append(_made(70.0, false, 4.4, true, 0.0))
	var cases := [["lost", lost, "UNKNOWN"], ["stopped", stopped, "UNKNOWN"], ["lost after the switch", lost_after, "UNKNOWN"],
			["stopped after the switch", stopped_after, "UNKNOWN"], ["slow", slow, "LATE"], ["fast", fast, "NOT_LATE"]]
	var ok := true
	for k: Array in cases:
		var v: Array = _verdict(_tally(near), _tally(k[1]))
		var good: bool = v[0] == k[2]
		ok = ok and good
		print("HANDOVER_TRACE self-test %s control: %s (want %s) %s" % [k[0], v[0], k[2], "ok" if good else "WRONG"])
	return ok


func _made(dist: float, done: bool, entry: float, onto_exit := false, arm := -INF) -> Dictionary:
	# (a completed made turn is on the exit, read 9 m out, and 12 m along the arm)
	return {"dist": dist, "speed": 19.415, "turn": "right", "done": done, "entry": entry, "onto_exit": onto_exit or done, "arm": 12.0 if done else arm}


## One placement: the player held at `at` looking north at the junction; every lane handover followed.
func _place(where: String, at: Vector2) -> Dictionary:
	var out := {"cars": []}
	var secs: float = CONTROL_SECS if where == "control" else RUN_SECS
	var track: bool = where == "control"        # (run 3: the control's camera follows its handed car to the junction)
	_stand = Vector3(at.x, city.height(at.x, at.y) + 1.0, at.y)
	var dz := absf(JUNCTION.y - 1.75 - at.y)
	var cross_x: float = at.x + sqrt(maxf(0.0, far.CAR_FROM * far.CAR_FROM - dz * dz))
	# Looking halfway between the junction and the lane 8 m inside the ring (the middle of the 0.8 s window): a far car is handed over
	# only where the player sees it (ambient.gd _in_view). Run 2's first pass looked at the junction, and from z 7820
	# the window, 66 to 81 m east of it, was outside the camera: no handover at all; looking at the window itself, the 2 handed cars left the traffic before the junction.
	var to_j := Vector3((cross_x + 8.0 + JUNCTION.x) * 0.5 - at.x, 0.0, JUNCTION.y - 1.75 - at.y)
	if track:      # (run 3: the control looks at the window itself, run 2's only look that got it handovers; the halfway look got none again)
		to_j = Vector3(cross_x + 8.0 - at.x, 0.0, JUNCTION.y - 1.75 - at.y)
	_yaw = atan2(-to_j.x, -to_j.z)          # (forward is -Z)
	var rest_yaw := _yaw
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
	var offers: Dictionary = {}             # far id -> [frames offered, frames in view, why refused when in view, nearest and farthest out]
	var stats0: Dictionary = ambient.stats.duplicate()
	var clock := 0.0
	var j3 := Vector3(JUNCTION.x, 0.0, JUNCTION.y)
	while clock < secs or not follow.is_empty():
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		clock += dt
		_hold_me()
		if clock < secs:
			for h: Array in far.handovers:      # (the lane's far cars offered for handover this step, and what ambient's tests say of each)
				if not str(h[0]).begins_with(LANE):
					continue
				var hp: Vector3 = h[1]
				var o: Array = offers.get(h[0], [0, 0, "", INF, -INF])
				o[0] += 1
				var hd: float = (hp - j3).dot(Vector3(1, 0, 0))
				o[3] = minf(o[3], hd)
				o[4] = maxf(o[4], hd)
				if ambient._in_view(main, hp, ViewCone.CAR_MARGIN, ViewCone.SPARE_ADD) < INF:
					o[1] += 1
					var dir: Vector3 = (h[2] as Vector3) * Vector3(1, 0, 1)
					var road: Array = ambient._road_at(city, hp, dir.normalized())
					o[2] = "no road" if road.is_empty() else ("no ground" if not city.ground_ready(hp) else ("no room" if not ambient._space_is_clear(hp, 6.0) else "clear"))
				offers[h[0]] = o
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
						"entry": NAN, "entry_brake": NAN, "line": "", "done": false, "why_gone": "", "kind": str(node.get("kind_id") if node.get("kind_id") != null else node.name), "end": ""}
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
				rec["last_at"] = p
				var sp: float = (node.linear_velocity * Vector3(1, 0, 1)).length()
				rec["last"] = "last seen %.1f m out at %.1f m/s on %s>%s" % [d, sp, c["a"], c["b"]]
				if is_nan(float(rec["switch"])) and c["a"] != rec["a"]:
					rec["switch"] = d
					rec["switched_to"] = "%s>%s (%s), then %s" % [c["a"], c["b"], _turn_of(rec["a"], c["a"], c["b"]) if c["a"] == rec["b"] else "?", c["next"]]
					if c["a"] == rec["b"]:
						rec["turn"] = _turn_of(rec["a"], c["a"], c["b"])     # (what it took at the junction, if it changed)
						rec["onto_exit"] = city.corner_flat(rec["b"]).distance_to(JUNCTION) < 15.0 and rec["turn"] in ["right", "left"]
						rec["arm_o"] = city.corner_flat(c["a"])
						rec["arm_d"] = (city.corner_flat(c["b"]) - city.corner_flat(c["a"])).normalized()
						rec["arm"] = -INF
				if rec.has("arm_o"):         # (run 4: progress along the chosen outgoing arm, from the junction's node)
					rec["arm"] = maxf(float(rec["arm"]), (Vector2(p.x, p.z) - (rec["arm_o"] as Vector2)).dot(rec["arm_d"] as Vector2))
				if is_nan(float(rec["entry"])) and d <= JUDGE_AT and float(rec["dist"]) > JUDGE_AT:
					rec["entry"] = sp
					rec["entry_brake"] = node.in_brake
					rec["line"] = "%s, stopping %s, q_by %s" % [c.get("line", ""), c.get("stopping", false), c.get("q_by") != null]
				if not bool(rec["done"]) and _completed(rec):
					rec["done"] = true                    # (a completed turn: on the junction's exit, read 9 m out, ARM_MIN along the arm)
				if d < -30.0 or (absf(p.z - JUNCTION.y) > 30.0 and absf(p.x - JUNCTION.x) < 30.0):
					rec["end"] = "past"
			else:
				rec["why_gone"] = _why_gone(node, rec)
				rec["end"] = "left the traffic: %s (%s)" % [rec["why_gone"], rec.get("last", "never seen after")]
			if rec["end"] == "" and float(f[2]) > FOLLOW_SECS:
				rec["end"] = "followed %.0f s" % FOLLOW_SECS
			if rec["end"] != "":
				follow.erase(f)
				_report(where, rec, out)
		if track:
			_yaw = rest_yaw
			for f: Array in follow:           # (the oldest followed car still in the traffic and short of the junction's far side)
				var node = f[0]["node"]
				if is_instance_valid(node) and ambient.cars.has(f[0]):
					var to: Vector3 = node.global_position - me.global_position
					_yaw = atan2(-to.x, -to.z)
					break
	var t: Dictionary = _tally(out["cars"])
	var whys: Dictionary = {}
	for rec: Dictionary in out["cars"]:
		if str(rec["why_gone"]) != "":
			whys[rec["why_gone"]] = int(whys.get(rec["why_gone"], 0)) + 1
	var seen_n := 0
	var refused: Dictionary = {}
	for k in offers:
		var o: Array = offers[k]
		if o[1] > 0:
			seen_n += 1
			refused[o[2]] = int(refused.get(o[2], 0)) + 1
	var lo_o := INF
	var hi_o := -INF
	for o: Array in offers.values():
		lo_o = minf(lo_o, o[3])
		hi_o = maxf(hi_o, o[4])
	var ds := []
	for key in ["handed_over", "hand_skipped", "hand_no_road", "hand_no_ground", "hand_no_room", "hand_full", "kept_in_view"]:
		ds.append("%s +%d" % [key, int(ambient.stats.get(key, 0)) - int(stats0.get(key, 0))])
	print("HANDOVER_TRACE %s offers: %d of the lane's far cars offered for handover (%.1f to %.1f m out), %d of them ever in view; the last test of those in view: %s; ambient over the placement: %s" % [
			where, offers.size(), lo_o, hi_o, seen_n, str(refused), ", ".join(ds)])
	print("HANDOVER_TRACE %s: %d lane handovers in %.0f s, %d late (under %.0f m out), from %.2f to %.2f m out; %d chose a turn, %d completed one, %d of them fast; left the traffic before the end: %s; ambient stats hand_full %d, hand_skipped %d" % [
			where, t["cars"], secs, t["late"], LATE, t["lo"], t["hi"], t["chosen"], t["turns"], t["fast_turns"], str(whys) if not whys.is_empty() else "none",
			int(ambient.stats.get("hand_full", 0)), int(ambient.stats.get("hand_skipped", 0))])
	# The handed cars taken out before the next placement.
	for c: Dictionary in ambient.cars.duplicate():
		if is_instance_valid(c["node"]) and str(c["node"].get("far_id")).begins_with(LANE):
			ambient.cars.erase(c)
			c["node"].queue_free()
	return out


func _report(where: String, rec: Dictionary, out: Dictionary) -> void:
	out["cars"].append(rec)
	var d: float = rec["dist"]
	var done: bool = rec["done"]
	var fast: bool = done and float(rec["entry"]) > TURN_SPEED
	print("HANDOVER_TRACE %s car %s: far_id %s, handed over at (%.2f, %.2f) %.3f m/s %.2f m out; first choice %s, took %s; the straight switched %s; %s 9 m out%s; %s" % [
			where, "FAST" if fast else ("turn" if done else ("unfinished" if rec["turn"] in ["right", "left"] else "straight")), rec["far_id"], rec["at"].x, rec["at"].z, rec["speed"], d, rec["next"], rec["turn"],
			("at %.2f m out to %s, %.1f m along the arm" % [rec["switch"], rec["switched_to"], float(rec.get("arm", NAN))]) if not is_nan(float(rec["switch"])) else "not seen",
			("%.2f m/s, brake %.2f" % [rec["entry"], rec["entry_brake"]]) if not is_nan(float(rec["entry"])) else "no speed",
			(" (line %s)" % rec["line"]) if rec["line"] != "" else "", rec["end"]])


## Why a followed car is no longer in ambient's traffic: ambient's own note of a car taken away (gone_log: retired,
## gave up, no ground) at the place it was last seen, a wreck (ambient.wrecks), a player at the wheel, or nothing noted.
func _why_gone(node, rec: Dictionary) -> String:
	if rec["why_gone"] != "":
		return rec["why_gone"]
	if is_instance_valid(node):
		for w: Dictionary in ambient.wrecks:
			if w["node"] == node:
				return "wrecked"
		if node.get("driver_id") != null and int(node.driver_id) != 0:
			return "a player took it"
		if bool(node.get("wrecked")):
			return "wrecked"
	var last: Vector3 = rec.get("last_at", rec["at"])
	for i in range(ambient.gone_log.size() - 1, -1, -1):
		var g: Array = ambient.gone_log[i]
		if (g[0] as Vector3).distance_to(last) < 4.0:
			return str(g[1])
	return "freed, nothing noted" if not is_instance_valid(node) else "out of the list, nothing noted"


## Which way a car on a>b going on to n turns at b: right, left, straight or back.
func _turn_of(a: Vector2i, b: Vector2i, n: Vector2i) -> String:
	if n == a:
		return "back"
	var d1: Vector2 = (city.corner_flat(b) - city.corner_flat(a)).normalized()
	var d2: Vector2 = (city.corner_flat(n) - city.corner_flat(b)).normalized()
	if d1.dot(d2) > 0.7:
		return "straight"
	return "right" if ambient._right(Vector3(d1.x, 0.0, d1.y)).dot(Vector3(d2.x, 0.0, d2.y)) > 0.0 else "left"
