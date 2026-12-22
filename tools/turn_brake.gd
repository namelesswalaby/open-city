extends Node
## Traffic's turn braking, traced from 120 m out (item 783; Gemini row 368, from review 112 (row 352) and Codex rows
## 350 and 351). Read-only: no change to mods/base/scripts/ambient.gd, the driving or the map. The recording at
## Oxgate's Main and the highway had the Borg 220's two fast right turns coming in at 11.7 and 12.7 m/s 9 m out and
## crossing the centre line by 2.1 m; the one slow one, 4.3 m/s, by 0.82. Review 112's reading: ambient.gd plans the
## turn's braking (want, near its line 1407) only on the stretch that ends at the junction, 100 m here, and its brake
## follows that plan softly ((speed - want - 0.4) x 0.6, against 1.5 at a line).
##
## What it does. In the game itself (core/main.tscn, the region map, clear weather, 13:00, no police and nobody on
## foot), one Borg 220 is put in ambient's traffic on Main (row_5_1) 120 m west of the junction at (-6450, 7950),
## heading east in its lane, and the same from 120 m east heading west (the recording's arm), at its cruising
## speed, and its route is held to the highway (oxgate_strip): a right turn, then a left. Every other car is taken out of the traffic, so nothing ahead brakes it. The same approach is driven
## fast (the road's 20 m/s) and slow (a driver at 0.4 of it, 8 m/s). Every physics step from 120 m out it logs the
## distance to the junction's middle along the road, the speed, the plan's want (ambient.gd line 1407 worked out
## again from the car's own numbers), the want the car acted on (read back from its throttle or brake, where neither
## is at a stop), in_brake, in_throttle, and the stretch it is on.
##
##   --turnbrake                       the four runs and TURN_BRAKE: PASS or FAIL (exit 0 or 2; 3 UNKNOWN)
##   --tb-csv=FILE                     every step of every run as well
##   --tb-break=hot                    a made fault: each fast car is put on the junction's own stretch 25 m out at its
##                                     full speed, as a far car handed over there would be (it must then FAIL, and say why)
##   --tb-break=slowfast               the slow control driven at the fast speed (its verdict is then the fast one's)
##   --tb-break=late                   a made fault: the judge reads the speed 40 m out, not 9 (the fast runs must
##                                     then PASS: the verdict is read where the trace says it is)
##
## The limits, written before the first run (2026-12-21 22:15) and not moved after it:
const JUDGE_AT := 9.0         # metres from the junction's middle, along the road in: where the entry speed is read
const SPEED_SLACK := 0.5      # m/s over the turn's speed (ambient.gd CORNER x the driver's corner share) still a pass
const LAG_SLACK := 0.5        # m/s over the plan's own want at JUDGE_AT before the brake is named as lagging it
const START_SLACK := 2.0      # metres short of where braking at SLOWING must begin before the plan is named as late
const FROM := 120.0           # metres out where the trace starts
const HOT_AT := 25.0          # --tb-break=hot: where a fast car is put on (run 4: from 40 m out it still made the turn's speed)
const HANDED := [60.0, 40.0, 30.0, 25.0, 20.0]     # diagnostic, never judged: a fast car put on this far out on the junction's own stretch
const RUN_SECS := 45.0        # a run that has not passed the junction by then says nothing: UNKNOWN
const JUNCTION := Vector2(-6450.0, 7950.0)
const MAIN := "row_5_1"
const HIGHWAY := "oxgate_strip"      # (the four-lane strip, Elm to Court: tools/make_region.py HIGHWAY_STRIP; it was col_-4_2, two lanes)
const HIGHWAY_SOUTH := "col_-4_2_south"     # ...and the road it runs on into at Court Street, 100 m south of Main: the south arm's first 20 m are on it
const KIND := "base:borg_220"

var main: Node
var city: Node
var ambient: Node
var me: Node3D
var brk: Array = []
var csv: FileAccess = null
var _stand := Vector3.INF
var mine: Dictionary = {}


func _ready() -> void:
	Net.no_capture = true
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--tb-break="):
			brk.append(arg.get_slice("=", 1))
		if arg.begins_with("--tb-csv="):
			csv = FileAccess.open(arg.get_slice("=", 1), FileAccess.WRITE)
			if csv != null:
				csv.store_line("run,t_s,to_junction_m,speed_mps,plan_want_mps,acted_want_mps,in_brake,in_throttle,a,b,next,line,lining,stopping,q_by")
	call_deferred("_run")


func _quit(code: int) -> void:
	if csv != null:
		csv.close()
		csv = null
	get_tree().quit(code)


func _hold_me() -> void:
	if _stand != Vector3.INF and me.global_position.distance_to(_stand) > 1.0:
		me.global_position = _stand
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


func _key_near(w: Dictionary, p: Vector2) -> int:
	for i in w["keys"].size():
		if city.corner_flat(w["keys"][i]).distance_to(p) < 1.0:
			return i
	return -1


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	var ways := {}
	for w: Dictionary in city.ways.list:
		if w["name"] in [MAIN, HIGHWAY, HIGHWAY_SOUTH]:
			ways[w["name"]] = w
	if ways.size() != 3:
		print("TURN_BRAKE: FAIL (the map has not all of %s, %s and %s)" % [MAIN, HIGHWAY, HIGHWAY_SOUTH])
		_quit(2)
		return
	var mi := _key_near(ways[MAIN], JUNCTION)
	var hi := _key_near(ways[HIGHWAY], JUNCTION)
	if mi < 2 or hi < 1:
		print("TURN_BRAKE: FAIL (%s and %s do not meet at %s)" % [MAIN, HIGHWAY, JUNCTION])
		_quit(2)
		return
	var mk: Array = ways[MAIN]["keys"]
	var hk: Array = ways[HIGHWAY]["keys"].duplicate()
	var sk: Array = ways[HIGHWAY_SOUTH]["keys"]
	if sk.size() < 2 or sk[0] != hk[hk.size() - 1]:
		print("TURN_BRAKE: FAIL (%s does not run on into %s)" % [HIGHWAY, HIGHWAY_SOUTH])
		_quit(2)
		return
	hk.append_array(sk.slice(1))
	var j: Vector2i = mk[mi]
	# All four arms, Main's and the highway's (the item: "vehicles approaching Main and the highway"): which keys a car
	# is on 120 m out, and which arm of the other road is its right and its left.
	var arms: Dictionary = {}
	for arm: Array in [["main_w", mk, mi, -1, hk, hi], ["main_e", mk, mi, 1, hk, hi], ["hwy_n", hk, hi, -1, mk, mi], ["hwy_s", hk, hi, 1, mk, mi]]:
		var keys: Array = arm[1]
		var at: int = arm[2]
		var side: int = arm[3]
		if at + 2 * side < 0 or at + 2 * side >= keys.size():
			print("TURN_BRAKE: FAIL (the arm %s has no two stretches)" % arm[0])
			_quit(2)
			return
		var n1: Vector2i = keys[at + side]
		var n0: Vector2i = keys[at + 2 * side]
		var d2: Vector2 = (city.corner_flat(j) - city.corner_flat(n1)).normalized()
		var exits: Dictionary = {}
		for n in [arm[4][arm[5] - 1], arm[4][arm[5] + 1]]:
			var nd: Vector2 = (city.corner_flat(n) - city.corner_flat(j)).normalized()
			exits["right" if ambient._right(Vector3(d2.x, 0.0, d2.y)).dot(Vector3(nd.x, 0.0, nd.y)) > 0.0 else "left"] = n
		var key: String = arm[0]
		key = key.replace("_w", "_from_w").replace("_e", "_from_e").replace("_n", "_from_n").replace("_s", "_from_s")
		arms[key] = {"n0": n0, "n1": n1, "exits": exits, "sizes": ambient._sizes(city, j, n1), "line": city.line_at(n1, j),
				"stretch": city.corner_flat(n1).distance_to(city.corner_flat(j)), "before": city.corner_flat(n0).distance_to(city.corner_flat(n1)),
				"drop": city.corner_pos(n1).y - city.corner_pos(j).y}
	print("TURN_BRAKE junction %s (keys %s); SLOWING %.1f, SLOW_FROM %.1f, CORNER %.1f, BOX %.1f" % [city.corner_flat(j), j, ambient.SLOWING, ambient.SLOW_FROM, ambient.CORNER, ambient.BOX])
	for arm in arms:
		var A: Dictionary = arms[arm]
		print("TURN_BRAKE arm %s: its stretch in %.1f m, the one before it %.1f m; %.2f m downhill to the middle over the stretch; line %.2f m, box %.2f m, line kind '%s'; right goes to %s, left to %s" % [
			arm, A["stretch"], A["before"], A["drop"], A["sizes"].x, A["sizes"].y, A["line"], A["exits"]["right"], A["exits"]["left"]])
	print("TURN_BRAKE limits: speed at %.0f m out <= the turn's speed + %.1f m/s; lag named past %.1f m/s over the plan there; a start named late %.0f m short of the need" % [JUDGE_AT, SPEED_SLACK, LAG_SLACK, START_SLACK])
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	var jf: Vector2 = city.corner_flat(j)
	_stand = Vector3(jf.x, city.height(jf.x, jf.y) + 25.0, jf.y)
	_hold_me()
	var t := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	# The ground under both arms' first 130 m loaded (ambient drops a car on a cell not loaded: run 2's east arm).
	var cells: Array = []
	for arm in arms:
		for k in [arms[arm]["n0"], arms[arm]["n1"]]:
			var e: Vector2 = jf + (city.corner_flat(k) - jf).normalized() * minf(130.0, (city.corner_flat(k) - jf).length())
			cells.append(Vector3(e.x, 0.0, e.y))
	while (not city._to_build.is_empty() or not city._to_wake.is_empty() or cells.any(func(q): return not city.is_loaded(city.cell_of(q)))) and Time.get_ticks_msec() - t < 90000:
		_hold_me()
		await get_tree().create_timer(0.25).timeout
	for q: Vector3 in cells:
		if not city.is_loaded(city.cell_of(q)):
			print("TURN_BRAKE: the ground at %s is not loaded after 90 s" % q)
	Rules.set_value("base:traffic", 2)
	var runs: Array = []
	for arm in arms:
		for turn in ["right", "left"]:
			for sp in [["fast", 1.0], ["slow", 0.4]]:
				runs.append(["%s_%s_%s" % [arm, sp[0], turn], sp[1], turn, arm])
	var verdicts: Array = []
	for r: Array in runs:
		var pace: float = r[1]
		if String(r[0]).contains("_slow_") and brk.has("slowfast"):
			pace = 1.0
		var A: Dictionary = arms[r[3]]
		verdicts.append(await _drive(String(r[0]), pace, j, A["n1"], A["n0"], A["exits"][r[2]], A["sizes"]))
	# Diagnostic (not judged): how near the junction a car can come onto its stretch at full speed, as a far car
	# handed over to the traffic there would (core/far_crowd.gd's cars keep their speed and never slow for a junction;
	# ambient.gd _hand_over then picks its next road, which may be a turn), and still be at the turn's speed 9 m out.
	var diag: Array = []
	if not brk.has("hot"):
		var A: Dictionary = arms["main_from_e"]
		for d: float in HANDED:
			diag.append(await _drive("handed_%d" % int(d), 1.0, j, A["n1"], A["n0"], A["exits"]["right"], A["sizes"], d))
	for v: Dictionary in diag:
		print("TURN_BRAKE diagnostic %s (main_from_e right, put on at 20 m/s): %.1f m/s at %.0f m out, %s%s" % [v["run"], v["entry"], v["at"], "over the turn's speed" if v["verdict"] == "FAIL" else ("at the turn's speed" if v["verdict"] == "PASS" else "no result"), (": " + "; ".join(v["why"])) if not v["why"].is_empty() else ""])
	var bad := 0
	var unknown := 0
	for v: Dictionary in verdicts:
		if v["verdict"] == "FAIL":
			bad += 1
		elif v["verdict"] == "UNKNOWN":
			unknown += 1
	for v: Dictionary in verdicts:
		print("TURN_BRAKE %s: %s, %.1f m/s at %.0f m out against %.1f allowed%s" % [v["run"], v["verdict"], v["entry"], v["at"], v["limit"], (": " + "; ".join(v["why"])) if not v["why"].is_empty() else ""])
	if unknown > 0:
		print("TURN_BRAKE: UNKNOWN (%d runs did not finish)" % unknown)
		_quit(3)
		return
	print("TURN_BRAKE: ", "PASS" if bad == 0 else "FAIL")
	_quit(0 if bad == 0 else 2)


## One approach: the Borg 220 put FROM m out on Main, heading east, at pace x the road's speed; its route held
## through the junction to `out`. Returns the run's verdict and why.
func _drive(run: String, pace: float, j: Vector2i, n1: Vector2i, n0: Vector2i, out: Vector2i, sizes: Vector2, start: float = FROM) -> Dictionary:
	var from_d: float = start if not (brk.has("hot") and pace >= 1.0) else HOT_AT
	var res := {"run": run, "verdict": "UNKNOWN", "entry": -1.0, "at": JUDGE_AT if not brk.has("late") else 40.0, "limit": 0.0, "why": []}
	# A car of ambient's own, its node swapped for a Borg 220 (ambient keeps the count it wants).
	var c: Dictionary = {}
	var waited := 0.0
	while c.is_empty() and waited < 60.0:
		await get_tree().physics_frame
		waited += get_physics_process_delta_time()
		_hold_me()
		for o: Dictionary in ambient.cars:
			if is_instance_valid(o["node"]) and not o.has("bus") and o["node"].driver_id == 0:
				c = o
				break
	if c.is_empty():
		res["why"].append("no traffic car came in 60 s")
		return res
	var stretch: float = city.corner_flat(n1).distance_to(city.corner_flat(j))
	var sa: Vector2i = n0 if from_d > stretch else n1
	var sb: Vector2i = n1 if from_d > stretch else j
	var lane_off: float = ambient._lane_off(city, sa, sb, 0)
	var at_flat: Vector2 = city.corner_flat(j) + (city.corner_flat(n1) - city.corner_flat(j)).normalized() * from_d
	var fdir: Vector3 = Vector3(city.corner_flat(sb).x - city.corner_flat(sa).x, 0.0, city.corner_flat(sb).y - city.corner_flat(sa).y).normalized()
	var spot: Vector3 = Vector3(at_flat.x, 0.0, at_flat.y) + ambient._right(fdir) * lane_off
	var pos := Vector3(spot.x, city.road_height(sa, sb, spot.x, spot.z) + 0.3, spot.z)
	var node: Node = main.spawn_entity({"id": KIND, "xform": Transform3D(Basis.looking_at(-fdir, Vector3.UP), pos), "transient": true})
	if node == null:
		res["why"].append("the %s was not made" % KIND)
		return res
	var old: Node = c["node"]
	node.autopilot = true
	c["node"] = node
	old.queue_free()
	c.merge(ambient._new_driver(node), true)
	var cruise: float = city.road_speed(n1, j) * pace
	var setf := {"a": sa, "b": sb, "rb_ring": -1, "came": Vector2i(-99999, -99999), "back": 0.0, "dodge": 0.0, "still": 0.0, "wait": 0.0, "idle": 0.0,
			"line": "", "round": null, "over": false, "held": 0.0, "lane": 0, "from": pos, "side": 1.0, "speed": pace, "corner": 1.0, "wet_speed": 1.0, "temper": 0.0}
	for f in setf:
		c[f] = setf[f]
	c["next"] = j if sb == n1 else out
	node.linear_velocity = fdir * cruise
	mine = c
	var turn: float = ambient.CORNER * float(c["corner"])
	res["limit"] = turn + SPEED_SLACK
	var bx: float = sizes.y
	# Where braking at SLOWING must begin to be at the turn's speed by the plan's own end point (SLOW_FROM out).
	var need: float = (cruise * cruise - turn * turn) / (2.0 * ambient.SLOWING) + ambient.SLOW_FROM + (bx - ambient.BOX)
	print("TURN_BRAKE %s: a %s at %.1f m/s, %.0f m out, turning %s to %s; to be at %.1f m/s by %.1f m out braking at %.1f m/s/s it must begin %.1f m out; the junction's own stretch is %.1f m" % [
		run, KIND, cruise, from_d, "right" if run.ends_with("right") else "left", out, turn, ambient.SLOW_FROM + (bx - ambient.BOX), ambient.SLOWING, need, stretch])
	var clock := 0.0
	var started := -1.0       # to_junction where it first braked
	var plan_below := -1.0    # to_junction where the plan's want first fell below its speed
	var came_over := -1.0    # m/s over the plan on its first step on the junction's own stretch
	var came_at := -1.0
	var max_lag := 0.0
	var max_lag_at := 0.0
	var brake_sum := 0.0
	var brake_n := 0
	var at_judge: Dictionary = {}
	var printed := 1000.0
	var past := -1.0
	var confound := ""
	while clock < RUN_SECS:
		await get_tree().physics_frame
		clock += get_physics_process_delta_time()
		_hold_me()
		if not is_instance_valid(node) or not ambient.cars.has(c):
			res["why"].append("the car left ambient's traffic at %.1f s" % clock)
			return res
		for o: Dictionary in ambient.cars.duplicate():
			if o != c and is_instance_valid(o["node"]) and not o.has("bus"):
				ambient.cars.erase(o)
				o["node"].queue_free()
		if c["a"] == n1 and c["b"] == j and c["next"] != out:
			c["next"] = out
		if c["a"] == n0 and c["b"] == n1:
			c["next"] = j
		var p: Vector3 = node.global_position
		var on_in: bool = c["b"] == j or c["b"] == n1
		if not on_in:
			if past < 0.0:
				past = clock
			if clock - past > 2.0:
				break
			continue
		var from: Vector3 = city.corner_pos(c["a"])
		var span: Vector3 = (city.corner_pos(c["b"]) - from) * Vector3(1, 0, 1)
		var dist: float = span.length() - ((p - from) * Vector3(1, 0, 1)).dot(span.normalized())
		var to_j: float = dist + (stretch if c["b"] == n1 else 0.0)
		var speed: float = (node.linear_velocity * Vector3(1, 0, 1)).length()
		var plan: float = cruise
		if c["b"] == j:
			plan = minf(cruise, sqrt(turn * turn + 2.0 * ambient.SLOWING * maxf(0.0, dist - ambient.SLOW_FROM - (bx - ambient.BOX))))
		var br: float = node.in_brake
		var th: float = node.in_throttle
		var lining: bool = c["stopping"] if c.has("stopping") else false
		lining = lining or bool(c.get("lining", false))
		var acted: float = NAN
		if br > 0.001 and br < 0.999:
			acted = speed - br / 1.5 if lining else speed - 0.4 - br / 0.6
		elif th > 0.001 and th < 0.999:
			acted = speed + th / 0.6
		if c.get("q_by") != null and confound == "":
			confound = "something ahead (%s) at %.0f m out" % [c["q_by"], to_j]
		if c["b"] == j and came_at < 0.0:
			came_over = speed - plan
			came_at = to_j
		if br > 0.001 and started < 0.0:
			started = to_j
		if plan < speed - 0.05 and plan_below < 0.0:
			plan_below = to_j
		if br > 0.001:
			brake_sum += br
			brake_n += 1
		if speed - plan > max_lag:
			max_lag = speed - plan
			max_lag_at = to_j
		if at_judge.is_empty() and to_j <= float(res["at"]):
			at_judge = {"speed": speed, "plan": plan, "acted": acted, "brake": br, "to": to_j}
		if csv != null:
			csv.store_line("%s,%.3f,%.2f,%.3f,%.3f,%s,%.3f,%.3f,%s,%s,%s,%s,%s,%s,%s" % [run, clock, to_j, speed, plan, "" if is_nan(acted) else "%.3f" % acted, br, th,
					str(c["a"]).replace(",", " "), str(c["b"]).replace(",", " "), str(c["next"]).replace(",", " "), c.get("line", ""), c.get("lining", false), c.get("stopping", false), c.get("q_by") != null])
		if to_j <= printed - 10.0 or (to_j <= JUDGE_AT and printed > JUDGE_AT):
			printed = to_j
			print("TURN_BRAKE %s t %5.2f s  %6.1f m out  speed %5.2f  plan want %5.2f  acted want %s  brake %.2f  throttle %.2f  on %s>%s%s" % [run, clock, to_j, speed, plan,
					"  -  " if is_nan(acted) else "%5.2f" % acted, br, th, c["a"], c["b"], "  line '%s' lining %s stopping %s" % [c.get("line", ""), c.get("lining", false), c.get("stopping", false)] if c["b"] == j else ""])
	if past < 0.0 or at_judge.is_empty():
		res["why"].append("did not reach the junction in %.0f s (%s)" % [RUN_SECS, "never %.0f m out" % res["at"] if at_judge.is_empty() else "never past it"])
		return res
	if confound != "":
		res["why"].append("not a clean approach: " + confound)
		return res
	res["entry"] = at_judge["speed"]
	var fail: bool = float(at_judge["speed"]) > float(res["limit"])
	res["verdict"] = "FAIL" if fail else "PASS"
	var why: Array = []
	if fail:
		if float(at_judge["plan"]) > float(res["limit"]):
			why.append("the plan itself still wants %.1f m/s at %.0f m out" % [at_judge["plan"], at_judge["to"]])
		var mean_brake: float = brake_sum / maxf(1.0, brake_n)
		if came_over > LAG_SLACK:
			# Put on too near and too fast: the other two are what follows from it, not causes (run 5's lines named all three).
			why.append("came onto the junction's own stretch %.1f m out already %.1f m/s over the plan's want, and braked at %.2f from there" % [came_at, came_over, mean_brake])
		elif started >= 0.0 and started < need - START_SLACK and float(at_judge["plan"]) <= float(res["limit"]) and mean_brake >= 0.9:
			why.append("late start: first brake %.1f m out, where %.1f m were needed at %.1f m/s/s, and full brakes could not make it up" % [started, need, ambient.SLOWING])
		elif started >= 0.0 and started < need - START_SLACK:
			why.append("late start: first brake %.1f m out, the plan below its speed from %.1f m, where %.1f m were needed at %.1f m/s/s (the plan only reads the junction's own %.0f m stretch)" % [started, plan_below, need, ambient.SLOWING, stretch])
		elif started < 0.0:
			why.append("it never braked")
		if came_over <= LAG_SLACK and float(at_judge["speed"]) - float(at_judge["plan"]) > LAG_SLACK and mean_brake < 0.9:
			why.append("soft brake: %.1f m/s over the plan's %.1f at %.0f m out (worst %.1f over it, %.0f m out; mean brake %.2f while braking)" % [
					float(at_judge["speed"]) - float(at_judge["plan"]), at_judge["plan"], at_judge["to"], max_lag, max_lag_at, brake_sum / maxf(1.0, brake_n)])
		if why.is_empty():
			why.append("none of the three reasons fits: read the steps")
	else:
		why.append("first brake %s, plan below its speed from %.1f m, need %.1f m; worst %.1f m/s over the plan at %.0f m out" % ["%.1f m out" % started if started >= 0.0 else "never", plan_below, need, max_lag, max_lag_at])
	res["why"] = why
	# The car is taken out before the next run.
	ambient.cars.erase(c)
	node.queue_free()
	mine = {}
	return res
