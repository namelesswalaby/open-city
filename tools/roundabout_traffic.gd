extends Node
## Traffic round one single-lane roundabout, judged (item 774; the spec is
## staging/claude_pc/spec_west_roundabouts.md, section 6). The player is held 25 m over the ring's
## middle (nobody on foot, no police, 13:00, clear), base:traffic 16, for RUN seconds of game time.
## Every traffic car (mods/base/scripts/ambient.gd) that comes onto the ring from one of its arms is
## followed: where it came on, the exit it chose then (ambient's rb_exit), where it left.
##   RT1 in the lane: on a stretch of the ring, a car's middle stays within LANE_OFF m of the lane's
##       middle radius, from IN_AFTER m of arc after its middle is first over the ring's lane.
##   RT2 no standing: no car stands more than STAND s within 25 m of the lane, unless held at its
##       give-way line (ambient's "held": ring traffic within GAP); and none is held there more than
##       GIVE_WAY_LIMIT s. A car queued behind one held at its line is standing like any other: 8 s is the
##       limit for it too (spec line 127; item 774's third pass took out Iteration 756's 50 s excuse for
##       cars ambient counts as waiting, which Gemini rejected). Whether ambient counted it as waiting
##       (_at_lights) and for how long is a diagnostic only, in the why lines and the RT2 summary.
##   RT3 the chosen exit: every car leaves by the exit it chose coming on, the first time it reaches
##       it, within EXIT_IN s of coming on.
##   RT4 no harm: no car loses health on the ring (on a stretch of it, or within ON_RING of its lane's
##       middle radius; a bump in a queue out on an arm is the arm's, not the ring's).
##   RT5 every through movement: each (entry place -> exit place) by the ring's key index is seen at
##       least once (the east end pair as the spec lists them; the lake rings every pair the map
##       allows), and at least MIN_IN cars come on.
## Run:  godot --headless --path . tools/roundabout_traffic.tscn -- --solo --map=base:region --no-capture --weather=clear --rbt=roundabout_east_end_south
## --rbt-trace=<file.csv> (item 774, run 9) writes every traffic car each 0.1 s, and on any step it loses health, with
## the header t_s,tick,id,x_m,z_m,speed_mps,yaw_rad,place,lead_id,q_by_id,held,hp,order (see _trace_row).
## Ends "RBTRAFFIC: PASS" or "FAIL". Controls: --rbt-break=aim (the rings driven as before item 774:
## RT1 must FAIL), --rbt-break=lap (each car passes its exit once: RT3 must FAIL), --rbt-break=hold
## (the first car on is held still for 61 s: RT3 must FAIL on its time), --rbt-break=stand (the first car
## on, or the next one if hold has the first (each fault has a car of its own), is held still for 9 s, not at a give-way line: RT2 must FAIL on its 8 s). Each switch may be given
## more than once, one fault each: every one given is applied. Two more are ambient's own (item 774's
## third pass): --rbt-break=look (the look ahead from the stretch's height alone, as before: on the link
## bridge from the south ring the front car met the land under the deck and stood) and --rbt-break=mouth
## (a car comes on from an arm with one leaving by it in the mouth). And --rbt-break=heldstand (item 774's fourth
## pass): a car at its own give-way line with no ring traffic near, marked held and kept still 9 s: RT2 must
## FAIL, for a held car is excused only at its line with ring traffic within GAP (_excused). And (item 774, run 5)
## --rbt-break=heldpast (a held car 5 to 9 m past its line, with ring traffic near): RT2 must FAIL. And (item 774,
## run 6; Codex row 195) --rbt-break=helddepart, a run of its own, staged not found: the first car at its line (the
## entrant, picked without the predicate under test) is held, a ring car is put DEPART_OUT m past that place going
## away, and only the entrant is scored, its excuse read against the staged car alone: it must FAIL (stood more than
## STAND s not excused). With --rbt-break=departcount as well (the old predicate, which counted a departing ring
## car) that failure must disappear: PASS. A run whose case never comes ends "RBTRAFFIC: UNKNOWN", and so does one
## whose staged pair was not in the case, was lost, or had less than the whole hold scored (item 774, run 7: a hold
## staged near the end is run whole); --rbt-break=depshort (the run cut 5 s into the hold) and --rbt-break=depnone (cut
## at the staging) are that gate's controls, each with helddepart: UNKNOWN, never PASS. Each why line follows the queue to its
## front ("CHAIN") and says what the front car's look meets.

const RUN := 180.0
const LANE_OFF := 1.0
const IN_AFTER := 5.0
const STAND := 8.0
const EXIT_IN := 60.0
const MIN_IN := 10
const NEAR := 25.0
const HOLD_FOR := 61.0
const STAND_FOR := 9.0          # the "stand" control: an unheld stop longer than STAND
const DEPART_OUT := 12.0        # metres of arc past the place the helddepart control's ring car is put (inside the old excuse's reach, 3.6 m/s for GAP s past the box)
const PAST_LINE := 1.5          # metres past its give-way line a held car may stand and still be excused (ambient's heaviest car stood 1.0 to 1.2 m past, item 389)
const ON_RING := 1.75 + 2.0     # metres from the lane's middle radius that count as on the ring, for RT4 (the lane is 3.5 m; a car's half width)
const MOVES := {
	"roundabout_east_end_north": [[0, 4], [0, 8], [8, 0], [8, 4]],
	"roundabout_east_end_south": [[0, 8], [4, 0], [4, 8], [8, 0]],
}

var main: Node
var city: Node
var ambient: Node
var me: Node3D
var ring: Dictionary
var way: Dictionary
var index_of: Dictionary = {}    # key -> its index in the way's keys
var clock := 0.0
var cars: Dictionary = {}        # node instance id -> what was seen of it
var fails := {"RT1": [], "RT2": [], "RT3": [], "RT4": [], "RT5": []}
var lane_worst := 0.0
var lane_samples := 0
var lane_worst_who := ""
var stand_worst := 0.0
var held_worst := 0.0
var queue_worst := 0.0
var turned_most := 0.0
var moves_seen: Dictionary = {}
var arrivals: Dictionary = {}    # RT5 (item 774, run 9): cars come on, by entry place
var assigned: Dictionary = {}    # "in>out" -> exits the check gave (each car its entry's least-tried, as tools/junction_traffic.gd does)
var completed: Dictionary = {}   # "in>out" -> cars seen to leave by that exit (only these are credited)
var came_on := 0
var left_by_exit := 0
var gone := 0
var brk: Array = []             # the --rbt-break faults given, every one of them
var holds: Array = []           # the hold and stand controls' cars: {"what", "for", "car", "pose", "until"}, each a car of its own
var rt5_unknown: Array = []    # RT5 movements given but not seen, and not blocked: pending or lost (item 774, run 10)
var blockexit_mk := ""          # --rbt-break=blockexit: the first movement given, whose cars are held shut at their exit
var dep: Dictionary = {}        # the helddepart control's case: its entrant, staged car and score (item 774, run 6)
var _stand := Vector3.INF
var _whys := 0
var _rt1_whys := 0
var _bridge_lines := 0
var _bridge_moving := 0
var out_worst := 0.0            # leaving by an arm: the worst distance from its lane's middle (a diagnostic)
var out_worst_who := ""
var out_crossed: Array = []     # leavers whose middle was over the crown, in the entering lane
var trace: FileAccess = null    # --rbt-trace=<file.csv>: every traffic car at 10 Hz, and on the step of any damage (item 774, run 9)
var trace_ids: Dictionary = {}  # node instance id -> the trace's own id (1, 2, ... in the order first seen: stable for the run)
var trace_tick := 0
var trace_rows := 0
var _wa_seen := -1              # the physics frame of the last "went anyway" printed
const TRACE_HEADER := "t_s,tick,id,x_m,z_m,speed_mps,yaw_rad,place,lead_id,q_by_id,held,hp,order"
const TRACE_EVERY := 0.1


func _ready() -> void:
	Net.no_capture = true
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--rbt-break="):
			brk.append(arg.get_slice("=", 1))
		if arg.begins_with("--rbt-trace="):
			trace = FileAccess.open(arg.get_slice("=", 1), FileAccess.WRITE)
			if trace == null:
				print("RBTRAFFIC trace: cannot write %s" % arg.get_slice("=", 1))
			else:
				trace.store_line(TRACE_HEADER)
	call_deferred("_run")


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	var name := "roundabout_east_end_south"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--rbt="):
			name = arg.get_slice("=", 1)
	for w: Dictionary in city.ways.list:
		if w["name"] == name:
			way = w
	if way.is_empty():
		print("RBTRAFFIC FAIL: the map has no way %s" % name)
		print("RBTRAFFIC: FAIL")
		get_tree().quit(2)
		return
	for i in way["keys"].size():
		if not index_of.has(way["keys"][i]):
			index_of[way["keys"][i]] = i
	var saved: Array = ambient.rbt_break
	ambient.rbt_break = []
	ring = ambient._ring(city, way)
	ambient.rbt_break = saved
	print("RBTRAFFIC %s: middle %s, lane radius %.2f m, %d places; break %s" % [name, ring["c"].round(), ring["r"], index_of.size(), brk])
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	var mid: Vector2 = ring["c"]
	_stand = Vector3(mid.x, city.height(mid.x, mid.y) + 25.0, mid.y)
	_hold_me()
	var t := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - t < 60000:
		_hold_me()
		await get_tree().create_timer(0.25).timeout
	Rules.set_value("base:traffic", 16)
	if OS.get_cmdline_user_args().has("--rbt-abreast"):
		await _abreast()
		return
	if OS.get_cmdline_user_args().has("--rbt-rt5self"):
		# RT5's labels on made-up cars alone (item 774, run 11), without the 180 s run they are checked in every time.
		var rt5_got := _rt5_selftest()
		print("RBTRAFFIC RT5 labels: %s" % ("PASS" if rt5_got == "" else "FAIL, " + rt5_got))
		get_tree().quit(0 if rt5_got == "" else 2)
		return
	if OS.get_cmdline_user_args().has("--rbt-reverse"):
		await _reverse()
		return
	var moves: Array = MOVES.get(name, _moves_allowed())
	print("RBTRAFFIC through movements to see: %s" % [moves])
	while clock < RUN or (not dep.is_empty() and clock <= float(dep["until"]) + 0.5):     # (a hold staged near the end is run whole: item 774, run 7)
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		clock += dt
		_hold_me()
		_watch(dt)
		if not dep.is_empty() and (brk.has("depnone") or (brk.has("depshort") and clock > float(dep["from"]) + 5.0)):
			break     # the gate's own controls (item 774, run 7): the run cut 5 s into the hold, or at its staging: UNKNOWN, never PASS
		if not dep.is_empty() and clock > float(dep["until"]) + 0.5:
			break    # the helddepart control is scored on its entrant alone: nothing after its hold counts
	if trace != null:
		trace.close()
		print("RBTRAFFIC trace: %d rows of %d cars, %d steps" % [trace_rows, trace_ids.size(), trace_tick])
		trace = null
	# Cars still on the ring at the end: judged on time only if they came on long enough ago.
	for id in cars:
		var s: Dictionary = cars[id]
		if s["entered"] >= 0.0 and s["left"] < 0.0 and not s["gone"] and clock - s["entered"] > EXIT_IN:
			fails["RT3"].append("a %s came on at place %d at %.0f s and is still on the ring at %.0f s (chose place %d)" % [s["kind"], s["in"], s["entered"], clock, s["exit"]])
	# RT5 (item 774, run 9): an arm never fed is its own fault; a movement given to cars but never completed is a
	# blocked exit, named; only exits seen are credited.
	var unfed: Dictionary = {}
	var rt5_self := _rt5_selftest()
	if rt5_self != "":
		fails["RT5"].append(rt5_self)
	for m: Array in moves:
		var mk := "%d>%d" % m
		if moves_seen.has(mk):
			continue
		if int(arrivals.get(m[0], 0)) == 0:
			if not unfed.has(m[0]):
				unfed[m[0]] = true
				fails["RT5"].append("the arm at place %d was never fed: no car came on there in %.0f s" % [m[0], clock])
		elif int(assigned.get(mk, 0)) == 0:
			fails["RT5"].append("no car was given %s (%d came on at place %d)" % [mk, arrivals[m[0]], m[0]])
		else:
			var lab := _rt5_label(mk, cars, clock)
			if lab[0] == "blocked":
				fails["RT5"].append("blocked exit %s: given to %d cars, none left by it (%s)" % [mk, assigned[mk], lab[1]])
			else:
				rt5_unknown.append("%s exit %s: given to %d cars, none left by it yet (%s)" % [lab[0], mk, assigned[mk], lab[1]])
	if brk.has("blockexit"):
		var named: bool = blockexit_mk != "" and fails["RT5"].any(func(f): return String(f).begins_with("blocked exit %s:" % blockexit_mk))
		print("RBTRAFFIC blockexit: %s (the exit %s held shut%s)" % ["named" if named else "not named", blockexit_mk if blockexit_mk != "" else "never chosen", "; RT5 %s" % [fails["RT5"].slice(0, 4)]])
	if came_on < MIN_IN:
		fails["RT5"].append("only %d cars came on, %d needed" % [came_on, MIN_IN])
	_say("RT1", "in the lane: worst %.2f m off its middle (%s) over %d samples (%.1f m allowed)" % [lane_worst, lane_worst_who, lane_samples, LANE_OFF])
	_say("RT2", "no standing: longest stand %.1f s (%.0f allowed), longest held at the line %.1f s (%.0f allowed), of that standing counted as waiting by ambient %.1f s (a diagnostic, not excused)" % [stand_worst, STAND, held_worst, ambient.GIVE_WAY_LIMIT, queue_worst])
	_say("RT3", "the chosen exit: %d of %d cars on left by it, at most %.0f degrees round" % [left_by_exit, came_on, turned_most])
	_say("RT4", "no harm on the ring")
	_say("RT5", "movements seen %s; %d cars came on (%d taken out of the traffic while on); arrivals by place %s, exits given %s, exits completed %s" % [moves_seen.keys(), came_on, gone, arrivals, assigned, completed])
	print("RBTRAFFIC out (a diagnostic): leaving by an arm, worst %.2f m off its lane (%s); %d over the crown into the entering lane %s" % [out_worst, out_worst_who, out_crossed.size(), out_crossed.slice(0, 8)])
	for what in ["hold", "stand", "heldstand", "heldpast"]:
		if brk.has(what) and not holds.any(func(h): return h["what"] == what):
			print("RBTRAFFIC break %s: never applied, no car found in its case (this run says nothing of it)" % what)
	if brk.has("helddepart"):
		# The control is scored on its entrant alone (item 774, run 6): every other line above is a diagnostic.
		if dep.is_empty():
			print("RBTRAFFIC break helddepart: never applied, no car found at its line (this run says nothing of it)")
			print("RBTRAFFIC: UNKNOWN (never applied)")     # (each UNKNOWN names its reason: depnone and deplose want their own, item 774, run 9)
			get_tree().quit(3)
			return
		# A verdict needs a valid staged pair and the whole hold scored (item 774, run 7; Codex row 205): before it a hold
		# staged near the run's end passed on 5 s of it, and one staged at 180 s passed with no samples at all.
		var scored: float = float(dep["stood"]) + float(dep["excused"])
		var bad_case := ""
		var tag := ""
		if not bool(dep["in_case"]):
			bad_case = "the staged car was not in the case"
			tag = "not in the case"
		elif bool(dep["lost"]):
			bad_case = "the staged pair was lost during the hold (%s)" % dep["lost_why"]
			tag = "lost: %s" % dep["lost_tag"]
		elif scored < STAND_FOR - 0.25:
			bad_case = "only %.1f s of the %.0f s hold scored" % [scored, STAND_FOR]
			tag = "short"
		if bad_case != "" and not brk.has("nogate"):     # (nogate: the gate taken out, as before run 7: rbtraffic_depnone's and _deplose's break)
			print("RBTRAFFIC break helddepart: no verdict, %s (stood %.1f s, excused %.1f s; %s)" % [bad_case, dep["stood"], dep["excused"], dep["case"]])
			print("RBTRAFFIC: UNKNOWN (%s)" % tag)
			get_tree().quit(3)
			return
		var dfail: bool = float(dep["stood"]) > STAND
		print("RBTRAFFIC helddepart %s: the entrant stood %.1f s not excused (%s), %.1f s excused (%s); %s%s" % ["FAIL" if dfail else "ok", dep["stood"], dep["why"], dep["excused"], dep["why_ok"], dep["case"], "; predicate reversed (departcount)" if brk.has("departcount") else ""])
		print("RBTRAFFIC: ", "FAIL (helddepart)" if dfail else "PASS")     # (the control's final verdict, its own words: rbtraffic_heldcontrol wants it and exit 2, item 774, run 8)
		get_tree().quit(2 if dfail else 0)
		return
	var bad := 0
	for k in fails:
		bad += fails[k].size()
	# A movement given but still in flight at the end, or whose cars were all taken out of the traffic, was not seen:
	# not a pass and not a blocked exit (item 774, run 10, RT5): UNKNOWN, named, unless something else failed.
	if bad == 0 and not rt5_unknown.is_empty():
		print("RBTRAFFIC RT5: unknown, %s" % [rt5_unknown])
		print("RBTRAFFIC: UNKNOWN (RT5 %s)" % rt5_unknown[0].get_slice(" ", 0))
		get_tree().quit(3)
		return
	if not rt5_unknown.is_empty():
		print("RBTRAFFIC RT5: also unknown, %s" % [rt5_unknown])
	print("RBTRAFFIC: ", "PASS" if bad == 0 else "FAIL")
	get_tree().quit(0 if bad == 0 else 2)


## RT5 (item 774, run 10; Codex row 248): why a movement given to cars was never seen. "blocked" when at least one car
## given it had its whole EXIT_IN s on the ring and did not leave by it (it left by another exit, or is still on);
## "pending" when every such car was still on the ring within its EXIT_IN s at the end (an assignment made at 179 s
## and in flight at 180 s); "lost" when the rest were taken out of the traffic while on. Returns [label, counts].
## --rbt-break=allpending calls every one pending (the opposite mistake: rbtraffic_blockexit must then turn red).
func _rt5_label(mk: String, recs: Dictionary, now: float) -> Array:
	var failed := 0
	var pending := 0
	var lost := 0
	for id in recs:
		var s: Dictionary = recs[id]
		if s["entered"] < 0.0 or "%d>%d" % [s["in"], s["exit"]] != mk:
			continue
		if s["left"] >= 0.0 and not brk.has("leftlost"):
			failed += 1     # (it left by another exit: a wrong exit stays blocked when the car is taken out later, item 774, run 11; --rbt-break=leftlost puts run 10's order back)
		elif s["gone"] and s["left"] < 0.0 and float(s.get("gone_at", now)) - s["entered"] > EXIT_IN:
			failed += 1     # (its whole EXIT_IN on the ring without leaving by it, then taken out of the traffic: ambient's stuck rule)
		elif s["gone"]:
			lost += 1
		elif s["left"] < 0.0 and now - s["entered"] <= EXIT_IN:
			pending += 1
		else:
			failed += 1
	var counts := "%d failed, %d pending, %d lost" % [failed, pending, lost]
	if failed > 0 and not brk.has("allpending"):
		return ["blocked", counts]
	return ["pending" if pending > 0 or brk.has("allpending") else "lost", counts]


## The labels on made-up cars, every run (item 774, run 10): given 0>3 at 179 s and on the ring at 180 s is pending;
## given at 100 s and still on at 180 s is blocked; one that left by another exit is blocked; one taken out is lost.
## Returns "" or the fault.
func _rt5_selftest() -> String:
	var rec := func(entered: float, left: float, gone: bool, ex: int) -> Dictionary:
		return {"entered": entered, "left": left, "gone": gone, "in": 0, "exit": ex}
	var cases := [["pending", {1: rec.call(179.0, -1.0, false, 3)}], ["blocked", {1: rec.call(100.0, -1.0, false, 3)}],
		["blocked", {1: rec.call(100.0, 130.0, false, 3), 2: rec.call(179.0, -1.0, false, 3)}], ["lost", {1: rec.call(50.0, -1.0, true, 3).merged({"gone_at": 80.0})}],["blocked", {1: rec.call(50.0, -1.0, true, 3).merged({"gone_at": 120.0})}],
		["blocked", {1: rec.call(100.0, 130.0, true, 3).merged({"gone_at": 150.0})}]]     # (a wrong exit at 130 s, taken out at 150 s: still blocked, item 774, run 11)
	for k: Array in cases:
		var got: String = _rt5_label("0>3", k[1], 180.0)[0]
		if got != k[0]:
			return "the RT5 label's self-test: %s wanted, %s given (%s)" % [k[0], got, k[1]]
	return ""


## RT5's exit for a car just come on at place `inp` (item 774, run 9; the check only, the game stays random): of the
## ways off its ring that ambient would choose from (ambient's _ring_ways_off), the one this entry has been given
## least, as tools/junction_traffic.gd's _least_tried; ambient's own pick is overwritten and its next road worked out
## again from it.
func _least_tried_exit(c: Dictionary, inp: int) -> Array:
	var offs: Array = ambient._ring_ways_off(city, ring, c)
	if offs.is_empty():
		return c.get("rb_exit", [])
	var best: Array = []
	var least := 1 << 30
	for o: Array in offs:
		var n: int = int(assigned.get("%d>%d" % [inp, int(index_of.get(o[0], -1))], 0))
		if n < least:
			least = n
			best = o
	c["rb_exit"] = best
	c["next"] = ambient._next_for(city, c)
	return best


func _trace_id(u) -> String:
	if u == null or not is_instance_valid(u):
		return ""
	var iid: int = u.get_instance_id()
	if not trace_ids.has(iid):
		trace_ids[iid] = trace_ids.size() + 1
	return str(trace_ids[iid])


## One row of the trace (item 774, run 9; the PC's replay page reads it): world metres (+Z as the world's), yaw 0
## toward +X and rising toward +Z, the ring place of the stretch the car is on (blank off the ring's places), the
## car it follows and the thing it queues behind by the trace's ids (blank when none, or not traffic), held 0 or 1,
## health, and its index in ambient's cars that step (the order ambient steps them in).
func _trace_row(c: Dictionary, v: Node3D, order: int) -> void:
	var fw: Vector3 = v.global_basis.z
	var place = index_of.get(c["a"], null)
	var qb = c.get("q_by")
	var q_id := ""
	if qb != null and is_instance_valid(qb) and ambient.cars.any(func(o): return o["node"] == qb):
		q_id = _trace_id(qb)
	trace.store_line("%.3f,%d,%s,%.3f,%.3f,%.3f,%.4f,%s,%s,%s,%d,%.2f,%d" % [clock, trace_tick, _trace_id(v), v.global_position.x, v.global_position.z,
		v.linear_velocity.length(), atan2(fw.z, fw.x), "" if place == null else str(place), _trace_id(c.get("lead")), q_id,
		1 if c.get("line", "") == "held" else 0, float(v.health), order])
	trace_rows += 1


func _say(rt: String, what: String) -> void:
	var f: Array = fails[rt]
	print("RBTRAFFIC %s %s: %s%s" % [rt, "ok" if f.is_empty() else "FAIL", what, "" if f.is_empty() else (" -- " + "; ".join(f.slice(0, 5)) + (" (and %d more)" % (f.size() - 5) if f.size() > 5 else ""))])


func _hold_me() -> void:
	if _stand != Vector3.INF and me.global_position.distance_to(_stand) > 1.0:
		me.global_position = _stand
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


## The movements the map allows: from each place a road comes onto the ring to each other place a
## road leaves it.
func _moves_allowed() -> Array:
	var ins: Array = []
	var outs: Array = []
	for k: Vector2i in index_of:
		for n: Vector2i in city.roads.get(k, []):
			var w = city.way_of(k, n)
			if w == null or int(w["index"]) != int(way["index"]):
				if not city.traffic_closed(k, n) and not outs.has(index_of[k]):
					outs.append(index_of[k])
				if city.roads.get(n, []).has(k) and not city.traffic_closed(n, k) and not ins.has(index_of[k]):
					ins.append(index_of[k])
	var out: Array = []
	for i in ins:
		for o in outs:
			if i != o:
				out.append([i, o])
	return out


func _on_ring(c: Dictionary) -> bool:
	var w = city.way_of(c["a"], c["b"])
	return w != null and int(w["index"]) == int(way["index"])


func _watch(dt: float) -> void:
	# A car at one of this ring's places that went without its turn (its line's patience ran out): what held it
	# (item 774, run 11: south's entrants held 25 to 26 s after run 10's merge gate). A diagnostic line.
	var wa = ambient.stats.get("went_anyway_last")
	if wa is Array and int(wa[6]) != _wa_seen:
		_wa_seen = int(wa[6])
		if is_instance_valid(wa[0]) and index_of.has(wa[1]):
			print("RBTRAFFIC went anyway %.1f s: a %s at place %d, held %.1f s (%.1f s first), mouth %s, held for: %s" % [clock, wa[0].def_id, index_of[wa[1]], wa[2], wa[3], wa[4], wa[5]])
	for h: Dictionary in holds:
		var hv = h["car"]
		if is_instance_valid(hv) and clock < float(h["until"]):
			hv.global_transform = h["pose"]
			hv.linear_velocity = Vector3.ZERO
			hv.angular_velocity = Vector3.ZERO
			if h.has("ab"):
				for f in h["ab"]:
					h["cd"][f] = h["ab"][f]      # the staged departing car: its stretch kept at the place and the one after
			if h.has("c"):
				h["c"]["line"] = "held"       # the heldstand control: marked held as at a line, whatever ambient says
	# The deplose control (item 774, run 9; Codex row 222): the entrant is taken out of ambient's cars 2 s into the
	# hold, still a node, BEFORE the membership check below, and nothing here marks it lost: the real check must find
	# it. --rbt-break=nomember deletes that check, and deplose must then turn red (it ends UNKNOWN (short), not lost).
	if brk.has("deplose") and not dep.is_empty() and not bool(dep.get("taken", false)) and clock > float(dep["from"]) + 2.0:
		dep["taken"] = true
		ambient.cars = ambient.cars.filter(func(o): return o["node"] != dep["entrant"])
		print("RBTRAFFIC break deplose: the entrant taken out of ambient's cars at %.1f s, 2 s into its hold" % clock)
	if not dep.is_empty() and clock < float(dep["until"]) and not bool(dep["lost"]):
		if not is_instance_valid(dep["entrant"]) or not is_instance_valid(dep["staged"]):
			dep["lost"] = true
			dep["lost_tag"] = "freed"
			dep["lost_why"] = "a car of it freed at %.1f s" % clock
		elif not ambient.cars.any(func(o): return o["node"] == dep["staged"]):
			dep["lost"] = true
			dep["lost_tag"] = "the staged car"
			dep["lost_why"] = "the staged car left ambient's cars at %.1f s" % clock
		elif not brk.has("nomember") and not ambient.cars.any(func(o): return o["node"] == dep["entrant"]):
			dep["lost"] = true     # (item 774, run 8; Codex row 213: an entrant taken out of the traffic but still a node was scored on nothing)
			dep["lost_tag"] = "the entrant"
			dep["lost_why"] = "the entrant left ambient's cars at %.1f s" % clock
	var mid: Vector2 = ring["c"]
	var r0: float = ring["r"]
	var alive: Dictionary = {}
	trace_tick += 1
	var sample: bool = trace != null and int(clock / TRACE_EVERY) != int((clock - dt) / TRACE_EVERY)
	var order := -1
	for c: Dictionary in ambient.cars:
		order += 1
		var v = c["node"]
		if not is_instance_valid(v):
			continue
		var id: int = v.get_instance_id()
		alive[id] = true
		var rel := Vector2(v.global_position.x, v.global_position.z) - mid
		var r := rel.length()
		var near := absf(r - r0) < NEAR
		var on := _on_ring(c)
		if not cars.has(id):
			cars[id] = {"kind": v.def_id, "entered": -1.0, "left": -1.0, "in": -1, "exit": -1, "exit_key": null, "arm": null, "over": false, "arc": 0.0,
					"ang": rel.angle(), "turned": 0.0, "still": 0.0, "hp": float(v.health), "gone": false, "spawned_on": on, "passed": false}
		var s: Dictionary = cars[id]
		var ang := rel.angle()
		var d_ang := wrapf(ang - float(s["ang"]), -PI, PI)
		s["ang"] = ang
		if on and s["entered"] < 0.0 and not s["spawned_on"] and s["left"] < 0.0:
			s["entered"] = clock
			s["in"] = int(index_of.get(c["a"], -1))
			var ex: Array = c.get("rb_exit", [])
			arrivals[s["in"]] = int(arrivals.get(s["in"], 0)) + 1
			if not brk.has("random"):     # (--rbt-break=random: the game's own random pick, as before run 9)
				ex = _least_tried_exit(c, s["in"])
			s["exit"] = int(index_of.get(ex[0], -1)) if not ex.is_empty() else -1
			if s["exit"] >= 0:
				var mk := "%d>%d" % [s["in"], s["exit"]]
				assigned[mk] = int(assigned.get(mk, 0)) + 1
				if brk.has("blockexit") and blockexit_mk == "":
					blockexit_mk = mk
			s["exit_key"] = ex[0] if not ex.is_empty() else null
			s["arm"] = ex[1] if not ex.is_empty() else null
			came_on += 1
			print("RBTRAFFIC on %.0f s: a %s from place %d (came from %s), chose place %d" % [clock, v.def_id, s["in"], c.get("came", "?"), s["exit"]])
			# The hold and stand controls each take a car of their own (the first and the next one on), so
			# given together neither masks the other (Codex row 117: one held car served both before).
			for what in ["hold", "stand"]:
				if brk.has(what) and not holds.any(func(h): return h["what"] == what or h["car"] == v):
					var hold_for := HOLD_FOR if what == "hold" else STAND_FOR
					holds.append({"what": what, "car": v, "pose": v.global_transform, "until": clock + hold_for})
					print("RBTRAFFIC break %s: a %s held still on the ring for %.0f s" % [what, v.def_id, hold_for])
		if on and s["left"] < 0.0:
			s["turned"] = float(s["turned"]) + absf(d_ang)
			turned_most = maxf(turned_most, rad_to_deg(s["turned"]))
			if not s["over"] and absf(r - r0) < 1.75 + 1.0:
				s["over"] = true
			elif s["over"]:
				s["arc"] = float(s["arc"]) + absf(d_ang) * r0
				if s["arc"] >= IN_AFTER:
					var off := absf(r - r0)
					lane_samples += 1
					if off > lane_worst:
						lane_worst = off
						lane_worst_who = "a %s at %.0f s, radius %.1f, stretch %d>%d, back %.1f, dodge %.1f, still %.1f" % [v.def_id, clock, r, index_of.get(c["a"], -1), index_of.get(c["b"], -1), c["back"], c["dodge"], c["still"]]
					if off > LANE_OFF and fails["RT1"].size() < 40:
						fails["RT1"].append("a %s %.2f m off at %.0f s (radius %.1f)" % [v.def_id, off, clock, r])
					# Why lines for RT1, on a cap of their own (item 774's fourth pass: north's runaway at 168 s came
					# after the general cap of 40 was spent): when a car first leaves the lane, and each 5 s it stays out.
					if off > LANE_OFF and _rt1_whys < 30:
						var first_out: bool = float(s.get("out_since", -1.0)) < 0.0
						if first_out:
							s["out_since"] = clock
						if first_out or int((clock - float(s["out_since"])) / 5.0) != int((clock - dt - float(s["out_since"])) / 5.0):
							_rt1_whys += 1
							_why(c, v, "RT1 %.2f m off the lane, out %.1f s" % [off, clock - float(s["out_since"])])
					elif off <= LANE_OFF:
						s["out_since"] = -1.0
			# --rbt-break=blockexit (item 774, run 10): every car given the first movement given is held still on the ring
			# from the step it comes on to the run's end, so none can leave by it: a blocked exit, which RT5 must name.
			# (Held 5 m short of the exit's place instead, a car was caught already turning off, and both cars given it left.)
			if brk.has("blockexit") and s["exit_key"] != null and "%d>%d" % [s["in"], s["exit"]] == blockexit_mk and not holds.any(func(h): return h["car"] == v):
				holds.append({"what": "blockexit", "car": v, "pose": v.global_transform, "until": INF})
				print("RBTRAFFIC break blockexit: a %s held still at %.0f s on the ring, given %s" % [v.def_id, clock, blockexit_mk])
			# Past its exit's place still on the ring: it missed it.
			if s["exit_key"] != null and c["a"] == s["exit_key"] and not s["passed"]:
				s["passed"] = true
				fails["RT3"].append("a %s came on at place %d and passed its exit at place %d (%.0f degrees round)" % [s["kind"], s["in"], s["exit"], rad_to_deg(s["turned"])])
		if not on and s["entered"] >= 0.0 and s["left"] < 0.0:
			s["left"] = clock
			var by: int = int(index_of.get(c["a"], -1))
			if by == s["exit"] and c["b"] == s["arm"]:
				if not s["passed"]:
					left_by_exit += 1
				moves_seen["%d>%d" % [s["in"], by]] = true
				completed["%d>%d" % [s["in"], by]] = int(completed.get("%d>%d" % [s["in"], by], 0)) + 1
			else:
				fails["RT3"].append("a %s chose place %d and left at %s" % [s["kind"], s["exit"], c["a"]])
			if clock - s["entered"] > EXIT_IN:
				fails["RT3"].append("a %s took %.0f s from place %d to leave at place %d (%.0f allowed)" % [s["kind"], clock - s["entered"], s["in"], by, EXIT_IN])
		# Leaving by an arm (a diagnostic, item 774's fourth pass): how far the car's middle is from its own lane's
		# middle 2 to 12 m down the arm, and whether it is over the crown into the entering lane.
		if not on and s["left"] >= 0.0 and c["a"] == s["exit_key"]:
			var fa: Vector3 = city.corner_pos(c["a"])
			var dv: Vector3 = ((city.corner_pos(c["b"]) - fa) * Vector3(1, 0, 1)).normalized()
			var along: float = ((v.global_position - fa) * Vector3(1, 0, 1)).dot(dv)
			if along > 2.0 and along < 12.0:
				var side: float = ((v.global_position - fa) * Vector3(1, 0, 1)).dot(ambient._right(dv))
				var want: float = ambient._lane_off(city, c["a"], c["b"], c["lane"])
				var err := absf(side - want)
				if err > out_worst:
					out_worst = err
					out_worst_who = "a %s (%.1f m long) leaving at place %d, %.1f m down the arm, %.2f m right of the crown for %.2f" % [v.def_id, float(c["half"]) * 2.0, index_of.get(c["a"], -1), along, side, want]
				if want != 0.0 and signf(side) != signf(want) and not s.get("crossed", false):     # (a one-way arm, its lane on the crown, has no entering lane)
					s["crossed"] = true
					out_crossed.append("%s at %.0f s, place %d" % [v.def_id, clock, index_of.get(c["a"], -1)])
		# The link bridge's look (part c): its own cap, before and apart from the why lines'.
		var slow: bool = v.linear_velocity.length() < 1.0      # (a standing car on a cap of 24, a moving one, for comparison, on one of 6)
		if (_bridge_lines < 24 if slow else _bridge_moving < 6) and clock - float(s.get("bridge_at", -9.0)) >= 3.0:
			var bw = city.way_of(c["a"], c["b"])
			var bn = city.way_of(c["b"], c["next"]) if c["next"] != c["b"] else null
			if (bw != null and bw["name"] == "col_6_2_bridge") or (bn != null and bn["name"] == "col_6_2_bridge"):
				s["bridge_at"] = clock
				if slow:
					_bridge_lines += 1
				else:
					_bridge_moving += 1
				_bridge_look(c, v)
		# The heldstand control (item 774's fourth pass): a car at its own give-way line on an arm, at a moment
		# with no ring traffic within GAP of the place, marked held and kept still STAND_FOR s: RT2 must FAIL,
		# for "held" alone excuses nothing.
		if brk.has("heldstand") and clock > 10.0 and not on and index_of.has(c["b"]) and not holds.any(func(h): return h["what"] == "heldstand" or h["car"] == v) \
				and city.line_at(c["a"], c["b"]) == "give_way" and v.linear_velocity.length() < 1.0:
			var hs: Vector2 = ambient._sizes(city, c["b"], c["a"])
			var hm: Vector3 = city.corner_pos(c["b"])
			if Vector2(v.global_position.x - hm.x, v.global_position.z - hm.z).length() - hs.x - float(c.get("half", 2.0)) < 3.0 and _ring_traffic(c["b"], v, hs, c["a"]) == "":
				holds.append({"what": "heldstand", "car": v, "c": c, "pose": v.global_transform, "until": clock + STAND_FOR})
				print("RBTRAFFIC break heldstand: a %s marked held at its line at place %d, no ring traffic, held still %.0f s from %.0f s" % [v.def_id, index_of[c["b"]], STAND_FOR, clock])
		# The heldpast control (item 774, run 5; Codex row 177), a car of its own, marked held and kept still
		# STAND_FOR s: RT2 must FAIL. A car on an arm coming to a place of the ring, 5 to 9 m past its line, with
		# ring traffic near (the old excuse let it off).
		if brk.has("heldpast") and clock > 10.0 and not on and index_of.has(c["b"]) and not holds.any(func(h): return h["what"] == "heldpast" or h["car"] == v) \
				and city.line_at(c["a"], c["b"]) == "give_way":
			var cs: Vector2 = ambient._sizes(city, c["b"], c["a"])
			var cm: Vector3 = city.corner_pos(c["b"])
			var tl: float = Vector2(v.global_position.x - cm.x, v.global_position.z - cm.z).length() - cs.x - float(c.get("half", 2.0))
			if tl < -5.0 and tl > -9.0 and _ring_traffic(c["b"], v, cs, c["a"]) != "":
				holds.append({"what": "heldpast", "car": v, "c": c, "pose": v.global_transform, "until": clock + STAND_FOR})
				print("RBTRAFFIC break heldpast: a %s marked held at place %d, %.1f m from its line (%s), held still %.0f s from %.0f s" % [v.def_id, index_of[c["b"]], tl, _ring_traffic(c["b"], v, cs, c["a"]), STAND_FOR, clock])
		# The helddepart control (item 774, run 6; Codex row 195): staged, not found. The entrant is the first car at
		# its own give-way line (within 3 m short of it and PAST_LINE past), picked without the predicate under test;
		# a ring car of its own is put DEPART_OUT m past the entrant's place round the ring, going away, inside the
		# old excuse's reach; both are kept still. Only the entrant is scored, over STAND s, and its excuse is read
		# against the staged car alone, so other traffic neither excuses it nor trips RT2 for it.
		if brk.has("helddepart") and dep.is_empty() and clock > 10.0 and not on and index_of.has(c["b"]) \
				and city.line_at(c["a"], c["b"]) == "give_way" and not holds.any(func(h): return h["car"] == v):
			var ds: Vector2 = ambient._sizes(city, c["b"], c["a"])
			var dm: Vector3 = city.corner_pos(c["b"])
			var dl: float = Vector2(v.global_position.x - dm.x, v.global_position.z - dm.z).length() - ds.x - float(c.get("half", 2.0))
			if dl < 3.0 and dl > -PAST_LINE:
				_stage_departing(c, v, c["b"])
		# Standing near the ring.
		if near and v.linear_velocity.length() < 0.5:
			# Held is excused only at its own give-way line, with real ring traffic within GAP (spec line 127;
			# item 774's fourth pass: before it, any car ambient marked "held" was excused, wherever it stood).
			var excuse := _excused(c, v) if c.get("line", "") == "held" else "not held"
			if not dep.is_empty() and dep["entrant"] == v and clock > float(dep["from"]) and clock < float(dep["until"]):     # (from the step after staging: the staged car's stretch is set at the top of each step)
				_dep_score(c, v, excuse, dt)
			if excuse == "":
				held_worst = maxf(held_worst, float(c.get("held", 0.0)))
				if float(c.get("held", 0.0)) > ambient.GIVE_WAY_LIMIT and fails["RT2"].size() < 40:
					fails["RT2"].append("a %s held at its line %.0f s at %.0f s" % [v.def_id, c["held"], clock])
				s["still"] = 0.0
			else:
				if ambient._at_lights.has(v):     # (a diagnostic only: how much of the stand ambient called waiting)
					s["queued"] = float(s.get("queued", 0.0)) + dt
					queue_worst = maxf(queue_worst, s["queued"])
				s["still"] = float(s["still"]) + dt
				stand_worst = maxf(stand_worst, s["still"])
				if s["still"] > STAND and not s.get("said_still", false):
					s["said_still"] = true
					fails["RT2"].append("a %s stood %.0f s at radius %.1f at %.0f s (%s, %.0f s of it waiting by ambient; line '%s', not excused: %s)%s" % [v.def_id, STAND, r, clock, "on the ring" if on else "off it", float(s.get("queued", 0.0)), c.get("line", ""), excuse," [break " + ",".join(holds.filter(func(h): return h["car"] == v).map(func(h): return h["what"])) + "]" if holds.any(func(h): return h["car"] == v) else ""])
					if _whys < 40:
						_why(c, v, "stood")
				if int(s["still"] / 5.0) != int((s["still"] - dt) / 5.0) and _whys < 40:
					_why(c, v, "still %.0f s" % s["still"])
		else:
			s["still"] = 0.0
			s["queued"] = 0.0     # moving, or away from the ring: its stand is over (before item 774's second pass the 5 s line's else reset it every step, so RT2 never counted past one)
		if (on or absf(r - r0) < ON_RING) and float(v.health) < float(s["hp"]) - 0.01:
			fails["RT4"].append("a %s lost %.0f health at radius %.1f at %.0f s" % [v.def_id, float(s["hp"]) - float(v.health), r, clock])
			if _whys < 40:
				_why(c, v, "hurt")
		if trace != null and (sample or float(v.health) < float(s["hp"]) - 0.01):     # (a damage step gets its row between samples)
			_trace_row(c, v, order)
		s["hp"] = float(v.health)
	for id in cars:
		if not alive.has(id) and not cars[id]["gone"]:
			cars[id]["gone"] = true
			cars[id]["gone_at"] = clock     # (RT5: taken out after its whole EXIT_IN on the ring, it had already failed its exit)
			if cars[id]["entered"] >= 0.0 and cars[id]["left"] < 0.0:
				gone += 1


## Is a car ambient marks "held" excused from RT2's 8 s? Only at its own give-way line, on an arm coming
## onto a place of this ring, with ring traffic within GAP of that place (spec line 127). Gives "" when it
## is, else why not (item 774's fourth pass).
func _excused(c: Dictionary, v: Node3D) -> String:
	if _on_ring(c):
		return "held on the ring, at no line"
	var j: Vector2i = c["b"]
	if not index_of.has(j):
		return "held coming to no place of this ring"
	if city.line_at(c["a"], j) != "give_way":
		return "no give-way line at %s from %s" % [j, c["a"]]
	var sizes: Vector2 = ambient._sizes(city, j, c["a"])
	var mid: Vector3 = city.corner_pos(j)
	var to_line: float = Vector2(v.global_position.x - mid.x, v.global_position.z - mid.z).length() - sizes.x - float(c.get("half", 2.0))     # (as ambient measures it)
	if to_line > 3.0:
		return "%.1f m short of its line" % to_line
	if to_line < -PAST_LINE:
		return "%.1f m past its line" % -to_line     # (item 774, run 5: before it a car 7 m past its line, in the place, was excused)
	var only = dep["staged"] if not dep.is_empty() and dep["entrant"] == v and clock < float(dep["until"]) else null
	if _ring_traffic(j, v, sizes, c["a"], only) == "":
		return "no ring traffic within GAP of place %d%s" % [index_of[j], " (read against the staged car alone)" if only != null else ""]
	return ""


## The ring traffic a car at place j's line gives way to: another car on this ring coming to j (or in it)
## within the junction's box plus GAP seconds at its pace (3.6 m/s at least, as ambient's _junction_free),
## or one leaving by the arm, still in the mouth. "" when there is none.
func _ring_traffic(j: Vector2i, me_car: Node3D, sizes: Vector2, arm: Vector2i, only = null) -> String:
	var mid: Vector3 = city.corner_pos(j)
	for o: Dictionary in ambient.cars:
		var u = o["node"]
		if not is_instance_valid(u) or u == me_car or (only != null and u != only):
			continue
		var off: float = ambient._off(u, mid)
		var pace: float = u.linear_velocity.length()
		# Coming to the place within GAP, or still in its box. One that has passed the place and is going away
		# is no traffic to give way to (item 774, run 5; Codex row 177: a departing ring car counted as one coming).
		# --rbt-break=departcount puts the old predicate back (a ring car with either end at j counted over the whole
		# reach): the helddepart control's reverse, under which its failure must disappear (item 774, run 6).
		var reach: float = sizes.y + maxf(pace, 3.6) * ambient.GAP
		if _on_ring(o) and ((o["b"] == j and off < reach) or (o["a"] == j and off < (reach if brk.has("departcount") else sizes.y))):
			return "a %s %.1f m from the place at %.1f m/s" % [u.def_id, off, pace]
		if o["a"] == j and o["b"] == arm and off < sizes.x + ambient.RING_LEAVE_CLEAR:
			return "a %s leaving by an arm, %.1f m from the place" % [u.def_id, off]
	return ""


## The helddepart control's staging (item 774, run 6): the entrant v at place j's line is marked held and kept
## still; the car farthest from the ring is put DEPART_OUT m of arc past j round the ring, facing on, its stretch
## set to j and the place after (each step, so ambient's own stepping cannot move it on), and kept still.
func _stage_departing(c: Dictionary, v: Node3D, j: Vector2i) -> void:
	var far: Dictionary = {}
	var far_d := -1.0
	for o: Dictionary in ambient.cars:
		var u = o["node"]
		if is_instance_valid(u) and u != v and not holds.any(func(h): return h["car"] == u):
			var d: float = (Vector2(u.global_position.x, u.global_position.z) - ring["c"]).length()
			if d > far_d:
				far_d = d
				far = o
	if far.is_empty():
		return
	var n: Vector2i = ambient._ring_on(city, ring, j)
	if n == j:
		return
	var mid: Vector2 = ring["c"]
	var r0: float = ring["r"]
	var aj: float = (city.corner_flat(j) - mid).angle()
	var sgn: float = signf(wrapf((city.corner_flat(n) - mid).angle() - aj, -PI, PI))
	var ang: float = aj + sgn * DEPART_OUT / r0
	var flat: Vector2 = mid + Vector2(cos(ang), sin(ang)) * r0
	var tang: Vector2 = Vector2(-sin(ang), cos(ang)) * sgn
	var u: Node3D = far["node"]
	var ride: float = u.global_position.y - city.height(u.global_position.x, u.global_position.z)
	var pose := Transform3D(Basis.looking_at(-Vector3(tang.x, 0.0, tang.y), Vector3.UP), Vector3(flat.x, city.height(flat.x, flat.y) + maxf(ride, 0.0), flat.y))
	u.global_transform = pose
	var ab := {"a": j, "b": n, "next": ambient._ring_on(city, ring, n)}
	holds.append({"what": "helddepart_entrant", "car": v, "c": c, "pose": v.global_transform, "until": clock + STAND_FOR})
	holds.append({"what": "helddepart_staged", "car": u, "ab": ab, "cd": far, "pose": pose, "until": clock + STAND_FOR})
	var sizes: Vector2 = ambient._sizes(city, j, c["a"])
	var off: float = ambient._off(u, city.corner_pos(j))
	var reach: float = sizes.y + 3.6 * ambient.GAP
	dep = {"entrant": v, "staged": u, "j": j, "until": clock + STAND_FOR, "from": clock, "stood": 0.0, "excused": 0.0, "why": "", "why_ok": "",
			"in_case": off >= sizes.y and off < reach, "lost": false, "lost_why": "", "lost_tag": "",
			"case": "staged %.1f m from the place (box %.1f, old reach %.1f): %s" % [off, sizes.y, reach, "in the case" if off >= sizes.y and off < reach else "NOT in the case"]}
	print("RBTRAFFIC break helddepart: entrant a %s at place %d's line (from %s); staged a %s going away to %s, %s; both held still %.0f s from %.0f s%s" % [v.def_id, index_of[j], c["a"], u.def_id, n, dep["case"], STAND_FOR, clock, " [departcount: the old predicate]" if brk.has("departcount") else ""])


## The helddepart control's score: the named entrant alone, each step of its hold.
func _dep_score(c: Dictionary, v: Node3D, excuse: String, dt: float) -> void:
	if excuse == "":
		dep["excused"] = float(dep["excused"]) + dt
		if dep["why_ok"] == "":
			dep["why_ok"] = _ring_traffic(c["b"], v, ambient._sizes(city, c["b"], c["a"]), c["a"], dep["staged"])
	else:
		dep["stood"] = float(dep["stood"]) + dt
		if true:     # (each step: the line says the last)
			var st := "not in ambient's cars"
			for o: Dictionary in ambient.cars:
				if o["node"] == dep["staged"]:
					st = "stretch %s>%s, on the ring %s, %.1f m from the place" % [o["a"], o["b"], _on_ring(o), ambient._off(o["node"], city.corner_pos(c["b"]))]
			dep["why"] = "%s; the staged car: %s" % [excuse, st]


## The look on the east end's link bridge (item 774's fourth pass, part c; Codex row 153): for a car on
## col_6_2_bridge or coming to it, every 3 s on a cap of its own, the look _ahead makes from the same place with
## LOOK_FALL's floor (on) and without it (off, as --rbt-break=look): for each end of the look, the stretch
## _road_y samples, whether that stretch is a deck, the road's height there, and the first thing the look meets.
func _bridge_look(c: Dictionary, v: Node3D) -> void:
	var fw: Vector3 = (v.global_basis.z * Vector3(1, 0, 1)).normalized()
	var nose := 2.4
	if v.get("body_size") is Vector3:
		nose = maxf(2.4, v.body_size.z * 0.5 - 1.0)
	var reach := maxf(4.0, v.linear_velocity.length() * 1.1)
	var fa: Vector2 = city.corner_flat(c["a"])
	var fb: Vector2 = city.corner_flat(c["b"])
	var parts: Array = []
	for floored in [true, false]:
		var floor_y: float = v.global_position.y - 0.5 if floored else -INF
		var from: Vector3 = v.global_position + fw * nose
		var said: Array = []
		var met := "nothing"
		for d in [nose, nose + reach * 0.5, nose + reach]:
			var p: Vector3 = v.global_position + fw * d
			var past: bool = (Vector2(p.x, p.z) - fa).dot(fb - fa) > (fb - fa).length_squared()
			var e: Array = [c["b"], c["next"]] if past else [c["a"], c["b"]]
			var ry: float = ambient._road_y(city, c, p)
			p.y = maxf(ry, floor_y - ambient.LOOK_FALL * d) + 0.7
			said.append("%.1f m: stretch %s>%s deck %s road %.2f look %.2f" % [d, e[0], e[1], city.ways.is_deck(e[0], e[1]), ry, p.y])
			if d == nose:
				from = p
			elif met == "nothing":
				var q := PhysicsRayQueryParameters3D.create(from, p)
				q.exclude = [v.get_rid()]
				var hit: Dictionary = v.get_world_3d().direct_space_state.intersect_ray(q)
				if not hit.is_empty():
					met = "%s at %s normal.y %.2f%s" % [hit["collider"].name, hit["position"], hit["normal"].y, " (stops it)" if hit["normal"].y <= 0.7 else ""]
				from = p
		parts.append("look %s: %s; first met: %s" % ["on" if floored else "off", ", ".join(said), met])
	print("RBTRAFFIC bridge %.1f s: a %s at %s, %.1f m/s, still %.1f; %s" % [clock, v.def_id, v.global_position, v.linear_velocity.length(), float(c["still"]), " | ".join(parts)])


## What a car near the ring had about it, when it stood or was hurt (the first 40, for the log).
func _why(c: Dictionary, v: Node3D, what: String) -> void:
	_whys += 1
	var mid: Vector2 = ring["c"]
	var p := Vector2(v.global_position.x, v.global_position.z) - mid
	var near: Array = []
	for o: Dictionary in ambient.cars:
		var u = o["node"]
		if is_instance_valid(u) and u != v and u.global_position.distance_to(v.global_position) < 12.0:
			var q := Vector2(u.global_position.x, u.global_position.z) - mid
			near.append("%s r %.1f at %.0f deg, %.1f m/s, %.1f m off, stretch %d>%d" % [u.def_id, q.length(), rad_to_deg(q.angle()), u.linear_velocity.length(), u.global_position.distance_to(v.global_position), index_of.get(o["a"], -1), index_of.get(o["b"], -1)])
	var qb = c.get("q_by")
	var behind := "nothing"
	if qb != null and is_instance_valid(qb):
		var qp: Vector3 = qb.global_position
		var qr := Vector2(qp.x, qp.z) - mid
		behind = "%s (%s) r %.1f at %.0f deg, %.1f m off, %.1f m/s, room %.1f%s" % [qb.get("def_id") if qb.get("def_id") != null else qb.name, qb.get_class(), qr.length(), rad_to_deg(qr.angle()),
			qp.distance_to(v.global_position), qb.linear_velocity.length() if qb is RigidBody3D else 0.0, float(c.get("q_room", INF)), " waiting" if ambient._at_lights.has(qb) else ""]
	near.append("BEHIND " + behind)
	# Follow the queue to its front: each car's leader, where it stands and what it stands for (item 774's third pass).
	var chain: Array = []
	var at: Dictionary = c
	for hop in 12:
		var lead = at.get("q_by")
		if lead == null or not is_instance_valid(lead):
			chain.append("front: nothing ahead")
			break
		var lc: Dictionary = {}
		for o: Dictionary in ambient.cars:
			if o["node"] == lead:
				lc = o
		var lp: Vector3 = lead.global_position
		if lc.is_empty():
			# What the front car's look meets: where, how steep, against the road's height there and the land's.
			var av = at.get("node") if at != c else v
			var look := "?"
			if av != null and is_instance_valid(av):
				var fw: Vector3 = (av.global_basis.z * Vector3(1, 0, 1)).normalized()
				var from: Vector3 = av.global_position + fw * 2.4
				from.y = ambient._road_y(city, at, from) + 0.7
				var to: Vector3 = av.global_position + fw * 6.4
				to.y = ambient._road_y(city, at, to) + 0.7
				var q := PhysicsRayQueryParameters3D.create(from, to)
				q.exclude = [av.get_rid()]
				var hit: Dictionary = av.get_world_3d().direct_space_state.intersect_ray(q)
				var w = city.way_of(at["a"], at["b"])
				look = "car at y %.2f, look from %s to %s, way %s%s, hit %s" % [av.global_position.y, from, to, w["name"] if w != null else "-", " (deck)" if w != null and w.get("deck", false) else "",
					("at %s normal %s, land there %.2f" % [hit["position"], hit["normal"], city.height(hit["position"].x, hit["position"].z)]) if not hit.is_empty() else "nothing"]
			chain.append("front: %s (not traffic) at %s; %s" % [lead.name, lp.round(), look])
			break
		chain.append("%s at %s %.1f m/s stretch %s>%s line '%s' held %.0f%s room %.1f" % [lead.def_id, lp.round(), lead.linear_velocity.length(), lc["a"], lc["b"], lc.get("line", ""), float(lc.get("held", 0.0)),
			" waiting" if ambient._at_lights.has(lead) else "", float(lc.get("q_room", INF))])
		if lead == v or is_same(lc, c):
			chain.append("a loop")
			break
		at = lc
	near.append("CHAIN " + " | ".join(chain))
	print("RBTRAFFIC why %.1f s: a %s %s at r %.1f, %.0f deg, heading %.0f deg, %.1f m/s, stretch %s>%s (%d>%d) next %s, line '%s', back %.1f, dodge %.1f, still %.1f, round %s, waiting %s; steer %.2f throttle %.2f brake %.2f; near: %s" % [
		clock, v.def_id, what, p.length(), rad_to_deg(p.angle()), rad_to_deg(Vector2(-v.global_basis.z.x, -v.global_basis.z.z).angle()), v.linear_velocity.length(),
		c["a"], c["b"], index_of.get(c["a"], -1), index_of.get(c["b"], -1), c["next"], c.get("line", ""), c["back"], c["dodge"], c["still"], c.get("round") != null, ambient._at_lights.has(v),
		v.in_steer, v.in_throttle, v.in_brake, near])


## Two cars abreast on the ring (item 774, run 8; Codex rows 213 and 215), staged before any full ring run:
## two moving cars set level in the one lane (one ABREAST_SIDE m inside its middle, one outside, at the same arc,
## turning at the same rate), then the outer 1 cm ahead and 1 cm behind, then level with their order in ambient's
## cars reversed. Each case: exactly one of the two follows the other (ambient's "lead") while they overlap, the
## same one throughout; the gap between their bumpers opens; neither loses health; each leaves the ring by the
## exit it chose. And the tie itself, exactly: at zero arc one of any two cars leads the other, never both or
## neither. Other traffic that comes within ABREAST_CLEAR m of the ring is taken off while a case runs. Ends
## "RBTRAFFIC abreast: PASS", "FAIL" or "UNKNOWN" (a case with no two cars to stage, or one lost). --rbt-break=abreast
## (ambient's old rule) must FAIL.
## Run 10 (Codex row 248, Gemini row 252): two nose-contact cases, as order and reversed. The pair is staged level with
## the inner car's q_by left on the outer (stale: its look stopped by the outer's nose last step) and the outer yielding
## to the inner (its lead, the sticky rule of run 8). On the first step exactly one must have a leader, the inner (its
## look is stopped, so the outer goes first and moves next), the same in both orders; --rbt-break=sticklook and
## --rbt-break=order must each turn that red.
const ABREAST_CASES := [["level", 0.0, false, false], ["the outer 1 cm ahead", 0.01, false, false], ["the outer 1 cm behind", -0.01, false, false], ["level, order reversed", 0.0, true, false],
		["nose contact", 0.0, false, true], ["nose contact, order reversed", 0.0, true, true]]
const ABREAST_FOR := 30.0       # seconds a case is watched
const ABREAST_OPEN := 12.0      # seconds by which the bumpers must be clear
const ABREAST_SPEED := 6.0      # m/s at the lane's middle
const ABREAST_SIDE := 1.2       # metres each car is set off the lane's middle
const ABREAST_CLEAR := 60.0     # metres from the ring's middle other traffic is kept out of during a case

func _abreast() -> void:
	var bad: Array = []
	var unknown: Array = []
	# The tie, exactly: of two cars at zero arc, one leads.
	var pair: Array = []
	while pair.size() < 2 and clock < 120.0:
		await get_tree().physics_frame
		clock += get_physics_process_delta_time()
		_hold_me()
		pair = ambient.cars.filter(func(o): return is_instance_valid(o["node"]) and not o.has("bus"))
	if pair.size() < 2:
		print("RBTRAFFIC abreast: no two cars came in %.0f s" % clock)
		print("RBTRAFFIC abreast: UNKNOWN")
		get_tree().quit(3)
		return
	var a0: Node = pair[0]["node"]
	var b0: Node = pair[1]["node"]
	var ties: int = int(ambient._ring_ahead(0.0, a0, b0)) + int(ambient._ring_ahead(0.0, b0, a0))
	print("RBTRAFFIC abreast tie: at zero arc %d of the two lead the other (1 wanted)" % ties)
	if ties != 1:
		bad.append("at zero arc %d of two cars lead the other" % ties)
	var mid: Vector2 = ring["c"]
	var r0: float = ring["r"]
	var j: Vector2i = way["keys"][0]
	var n: Vector2i = ambient._ring_on(city, ring, j)
	var aj: float = (city.corner_flat(j) - mid).angle()
	var sgn: float = signf(wrapf((city.corner_flat(n) - mid).angle() - aj, -PI, PI))
	for cs: Array in ABREAST_CASES:
		# Two cars, the same two for every case while they last.
		var two: Array = []
		var t_wait := clock
		while clock - t_wait < 60.0:
			two = ambient.cars.filter(func(o): return is_instance_valid(o["node"]) and not o.has("bus") and not o["node"].wrecked and o["node"].driver_id == 0)
			two.sort_custom(func(x, y): return x["node"].get_instance_id() < y["node"].get_instance_id())
			if two.size() >= 2:
				break
			await get_tree().physics_frame
			clock += get_physics_process_delta_time()
			_hold_me()
		if two.size() < 2:
			unknown.append("%s: no two cars to stage" % cs[0])
			continue
		two = two.slice(0, 2)
		var keep: Array = [two[0]["node"], two[1]["node"]]
		_clear_others(keep)
		# Inner (two[0]) and outer (two[1]) at the same angle, the outer cs[1] m of arc ahead.
		for i in 2:
			var cd: Dictionary = two[i]
			var u: Node3D = cd["node"]
			var rr: float = r0 + (-ABREAST_SIDE if i == 0 else ABREAST_SIDE)
			var ang: float = aj + sgn * (3.0 + (float(cs[1]) if i == 1 else 0.0)) / r0
			var flat: Vector2 = mid + Vector2(cos(ang), sin(ang)) * rr
			var tang: Vector2 = Vector2(-sin(ang), cos(ang)) * sgn
			var ride: float = u.global_position.y - city.height(u.global_position.x, u.global_position.z)
			u.global_transform = Transform3D(Basis.looking_at(-Vector3(tang.x, 0.0, tang.y), Vector3.UP), Vector3(flat.x, city.height(flat.x, flat.y) + clampf(ride, 0.0, 1.5), flat.y))
			u.linear_velocity = Vector3(tang.x, 0.0, tang.y) * ABREAST_SPEED * rr / r0     # (the same rate of turn: level stays level)
			u.angular_velocity = Vector3.ZERO
			var setf := {"a": j, "b": n, "rb_ring": -1, "came": Vector2i(-99999, -99999), "back": 0.0, "dodge": 0.0, "still": 0.0, "wait": 0.0, "idle": 0.0,
					"line": "", "round": null, "over": false, "held": 0.0, "lane": 0, "from": city.corner_pos(j)}
			for f in setf:
				cd[f] = setf[f]
			cd["next"] = ambient._next_for(city, cd)
		if bool(cs[2]):
			var ia: int = ambient.cars.find(two[0])
			var ib: int = ambient.cars.find(two[1])
			ambient.cars[ia] = two[1]
			ambient.cars[ib] = two[0]
		if bool(cs[3]):
			# Last step as if it had happened: the inner's look on the outer's nose, the outer yielding to the inner.
			two[0]["q_by"] = keep[1]
			two[0]["lead"] = null
			two[0]["lead_ring"] = false
			two[1]["q_by"] = null
			two[1]["lead"] = keep[0]
			two[1]["lead_ring"] = true
			for i in 2:
				two[i]["seen_at"] = -1
		var exits: Array = [two[0].get("rb_exit", []), two[1].get("rb_exit", [])]
		var hp: Array = [float(keep[0].health), float(keep[1].health)]
		print("RBTRAFFIC abreast %s: a %s inside, a %s outside, at place %d going to %d; exits chosen %s and %s; order in ambient's cars %s" % [cs[0], keep[0].def_id, keep[1].def_id, index_of[j], index_of[n], exits[0], exits[1], "reversed" if cs[2] else "as it was"])
		var t0 := clock
		var yielder := -1
		var flips := 0
		var both := 0
		var neither := 0
		var opened := -1.0
		var left: Array = [false, false]
		var left_ok: Array = [false, false]
		var lost := ""
		var first := true
		var moved: Array = [0.0, 0.0]
		var at0: Array = [keep[0].global_position, keep[1].global_position]
		while clock - t0 < ABREAST_FOR:
			await get_tree().physics_frame
			clock += get_physics_process_delta_time()
			_hold_me()
			_clear_others(keep)
			if not is_instance_valid(keep[0]) or not is_instance_valid(keep[1]) or not ambient.cars.has(two[0]) or not ambient.cars.has(two[1]):
				lost = "a car of the pair left ambient's cars at %.1f s" % (clock - t0)
				break
			if first and bool(cs[3]):
				# Step one, read before ambient's second step: who leads whom.
				first = false
				var g0: bool = two[0].get("lead") == keep[1]
				var g1: bool = two[1].get("lead") == keep[0]
				var says := "both lead" if g0 and g1 else ("neither leads" if not g0 and not g1 else ("the inner yields" if g0 else "the outer yields"))
				var qb0 = two[0].get("q_by")
				print("RBTRAFFIC abreast %s: step one, %s (the inner's q_by now %s)" % [cs[0], says, "the outer" if qb0 == keep[1] else ("none" if qb0 == null else "something else")])
				if not (g0 and not g1):
					bad.append("%s: on step one %s (the inner, whose look is on the outer's nose, must yield)" % [cs[0], says])
			if bool(cs[3]) and clock - t0 <= 2.0:
				for i in 2:
					moved[i] = (keep[i].global_position - at0[i]).length()
			for i in 2:
				if float(keep[i].health) < hp[i] - 0.01:
					bad.append("%s: the %s lost %.0f health at %.1f s" % [cs[0], keep[i].def_id, hp[i] - float(keep[i].health), clock - t0])
					hp[i] = float(keep[i].health)
				if not left[i] and not _on_ring(two[i]):
					left[i] = true
					left_ok[i] = not exits[i].is_empty() and two[i]["a"] == exits[i][0] and two[i]["b"] == exits[i][1]
			var clear := _bumpers(two[0], two[1])
			if opened < 0.0 and clear > 0.0:
				opened = clock - t0
			if opened < 0.0 and not left[0] and not left[1] and clock - t0 > 0.1:
				var f0: bool = two[0].get("lead") == keep[1]
				var f1: bool = two[1].get("lead") == keep[0]
				if f0 and f1:
					both += 1
				elif not f0 and not f1:
					neither += 1
				else:
					var y := 0 if f0 else 1
					if yielder >= 0 and y != yielder:
						flips += 1
					yielder = y
			if left[0] and left[1] and opened >= 0.0:
				break
		var who := "none" if yielder < 0 else ("the inner %s" % keep[0].def_id if yielder == 0 else "the outer %s" % keep[1].def_id)
		print("RBTRAFFIC abreast %s: yielder %s (steps both leading %d, neither %d, changes %d); bumpers clear at %s; left by the chosen exit %s; %s" % [cs[0], who, both, neither, flips,
			"%.1f s" % opened if opened >= 0.0 else "never", left_ok, lost if lost != "" else "the pair kept"])
		if lost != "":
			unknown.append("%s: %s" % [cs[0], lost])
			continue
		if bool(cs[3]):
			print("RBTRAFFIC abreast %s: in the first 2 s the inner moved %.1f m, the outer %.1f m" % [cs[0], moved[0], moved[1]])
			if yielder != 0:
				bad.append("%s: the yielder was %s, not the inner" % [cs[0], who])
			if moved[1] < 1.0:
				bad.append("%s: the outer, which goes first, moved %.1f m in 2 s" % [cs[0], moved[1]])
		if yielder < 0 or both > 0 or neither > 2 or flips > 0:
			bad.append("%s: no one consistent yielder (%s; both %d, neither %d, changes %d)" % [cs[0], who, both, neither, flips])
		if opened < 0.0 or opened > ABREAST_OPEN:
			bad.append("%s: bumpers clear %s (by %.0f s wanted)" % [cs[0], "at %.1f s" % opened if opened >= 0.0 else "never", ABREAST_OPEN])
		for i in 2:
			if not left_ok[i]:
				bad.append("%s: the %s did not leave by its chosen exit %s (left %s, at %s>%s)" % [cs[0], keep[i].def_id, exits[i], left[i], two[i]["a"], two[i]["b"]])
	print("RBTRAFFIC abreast: %d faults %s; %d unknown %s" % [bad.size(), bad.slice(0, 6), unknown.size(), unknown])
	var verdict := "FAIL" if not bad.is_empty() else ("UNKNOWN" if not unknown.is_empty() else "PASS")
	print("RBTRAFFIC abreast: %s" % verdict)
	get_tree().quit(2 if verdict == "FAIL" else (3 if verdict == "UNKNOWN" else 0))


## The room between two cars' bumpers: along the ring's arc while both are on it, else straight, less their halves.
func _bumpers(p: Dictionary, q: Dictionary) -> float:
	var pa: Vector3 = p["node"].global_position
	var qa: Vector3 = q["node"].global_position
	var halves: float = float(p.get("half", 2.0)) + float(q.get("half", 2.0))
	if _on_ring(p) and _on_ring(q):
		var mid: Vector2 = ring["c"]
		var d: float = absf(wrapf((Vector2(qa.x, qa.z) - mid).angle() - (Vector2(pa.x, pa.z) - mid).angle(), -PI, PI)) * float(ring["r"])
		return d - halves
	return Vector2(qa.x - pa.x, qa.z - pa.z).length() - halves


## Other traffic near the ring, taken off while an abreast case runs (it is not what the case is about).
func _clear_others(keep: Array) -> void:
	for o: Dictionary in ambient.cars.duplicate():
		var u = o["node"]
		if is_instance_valid(u) and not keep.has(u) and (Vector2(u.global_position.x, u.global_position.z) - ring["c"]).length() < ABREAST_CLEAR:
			ambient.cars.erase(o)
			u.queue_free()


## A car backing up with another closing on it from behind, in the one lane of the ring (item 774, run 11): in run
## 9's south trace (pictures/item774/run9_south4_t74-134.csv) car 46 had no leader for 1.6 s while car 35, 23 to
## 4.5 m of arc ahead, backed towards it at up to 6.6 m/s: both of ambient's leader searches skipped a car with
## "back" left. Staged: the leader standing REVERSE_GAP m of bumper room ahead with REVERSE_BACK s of backing up
## to do, the follower coming at ABREAST_SPEED; in both orders in ambient's cars. Each case: the follower has the
## backing car as its leader on every step it backs while it is within REVERSE_SEE m, slows under REVERSE_SLOW m/s,
## the bumpers never close under REVERSE_TOUCH m, neither loses health, and both leave by the exits they chose.
## Ends "RBTRAFFIC reverse: PASS", "FAIL" or "UNKNOWN" (no two cars, or one lost), exit 0, 2 or 3.
## --rbt-break=backlead (ambient skipping a backing car, as before run 11) must FAIL.
const REVERSE_CASES := [["as it was", false], ["order reversed", true]]
const REVERSE_GAP := 12.0
const REVERSE_BACK := 2.4
const REVERSE_SEE := 25.0
const REVERSE_SLOW := 2.0
const REVERSE_TOUCH := 0.3
const REVERSE_FOR := 40.0

func _reverse() -> void:
	var bad: Array = []
	var unknown: Array = []
	var mid: Vector2 = ring["c"]
	var r0: float = ring["r"]
	var j: Vector2i = way["keys"][0]
	var n: Vector2i = ambient._ring_on(city, ring, j)
	var aj: float = (city.corner_flat(j) - mid).angle()
	var sgn: float = signf(wrapf((city.corner_flat(n) - mid).angle() - aj, -PI, PI))
	for cs: Array in REVERSE_CASES:
		var two: Array = []
		var t_wait := clock
		while clock - t_wait < 120.0:
			two = ambient.cars.filter(func(o): return is_instance_valid(o["node"]) and not o.has("bus") and not o["node"].wrecked and o["node"].driver_id == 0)
			two.sort_custom(func(x, y): return x["node"].get_instance_id() < y["node"].get_instance_id())
			if two.size() >= 2:
				break
			await get_tree().physics_frame
			clock += get_physics_process_delta_time()
			_hold_me()
		if two.size() < 2:
			unknown.append("%s: no two cars to stage" % cs[0])
			continue
		two = two.slice(0, 2)
		var keep: Array = [two[0]["node"], two[1]["node"]]     # 0 the backing leader, 1 the follower
		_clear_others(keep)
		var halves: float = float(two[0].get("half", 2.0)) + float(two[1].get("half", 2.0))
		for i in 2:
			var cd: Dictionary = two[i]
			var u: Node3D = cd["node"]
			var arc: float = 3.0 + (REVERSE_GAP + halves if i == 0 else 0.0)
			var ang: float = aj + sgn * arc / r0
			var flat: Vector2 = mid + Vector2(cos(ang), sin(ang)) * r0
			var tang: Vector2 = Vector2(-sin(ang), cos(ang)) * sgn
			var ride: float = u.global_position.y - city.height(u.global_position.x, u.global_position.z)
			u.global_transform = Transform3D(Basis.looking_at(-Vector3(tang.x, 0.0, tang.y), Vector3.UP), Vector3(flat.x, city.height(flat.x, flat.y) + clampf(ride, 0.0, 1.5), flat.y))
			u.linear_velocity = Vector3.ZERO if i == 0 else Vector3(tang.x, 0.0, tang.y) * ABREAST_SPEED
			u.angular_velocity = Vector3.ZERO
			var setf := {"a": j, "b": n, "rb_ring": -1, "came": Vector2i(-99999, -99999), "back": REVERSE_BACK if i == 0 else 0.0, "dodge": 0.0, "still": 0.0, "wait": 0.0, "idle": 0.0,
					"line": "", "round": null, "over": false, "held": 0.0, "lane": 0, "from": city.corner_pos(j), "lead": null, "lead_ring": false, "q_by": null, "seen_at": -1}
			for f in setf:
				cd[f] = setf[f]
			cd["next"] = ambient._next_for(city, cd)
		var ia: int = ambient.cars.find(two[0])
		var ib: int = ambient.cars.find(two[1])
		if bool(cs[1]) != (ia > ib):
			ambient.cars[ia] = two[1]
			ambient.cars[ib] = two[0]
		var exits: Array = [two[0].get("rb_exit", []), two[1].get("rb_exit", [])]
		var hp: Array = [float(keep[0].health), float(keep[1].health)]
		print("RBTRAFFIC reverse %s: a %s backing %.1f s from %.1f m of bumper room ahead of a %s at %.0f m/s, at place %d; exits chosen %s and %s" % [cs[0], keep[0].def_id, REVERSE_BACK, REVERSE_GAP, keep[1].def_id, ABREAST_SPEED, index_of[j], exits[0], exits[1]])
		var t0 := clock
		var backing_steps := 0
		var led_steps := 0
		var slowest := INF
		var closest := INF
		var fastest_back := 0.0
		var left: Array = [false, false]
		var left_ok: Array = [false, false]
		var lost := ""
		while clock - t0 < REVERSE_FOR:
			await get_tree().physics_frame
			clock += get_physics_process_delta_time()
			_hold_me()
			_clear_others(keep)
			if not is_instance_valid(keep[0]) or not is_instance_valid(keep[1]) or not ambient.cars.has(two[0]) or not ambient.cars.has(two[1]):
				lost = "a car of the pair left ambient's cars at %.1f s" % (clock - t0)
				break
			var gap := _bumpers(two[0], two[1])
			if not left[0] and not left[1]:
				closest = minf(closest, gap)
			if float(two[0]["back"]) > 0.0 and gap < REVERSE_SEE:
				backing_steps += 1
				fastest_back = maxf(fastest_back, -keep[0].linear_velocity.dot(keep[0].global_basis.z))
				if two[1].get("lead") == keep[0]:
					led_steps += 1
			if clock - t0 < REVERSE_BACK + 1.0:
				slowest = minf(slowest, keep[1].linear_velocity.length())
			for i in 2:
				if float(keep[i].health) < hp[i] - 0.01:
					bad.append("%s: the %s lost %.0f health at %.1f s" % [cs[0], keep[i].def_id, hp[i] - float(keep[i].health), clock - t0])
					hp[i] = float(keep[i].health)
				if not left[i] and not _on_ring(two[i]):
					left[i] = true
					left_ok[i] = not exits[i].is_empty() and two[i]["a"] == exits[i][0] and two[i]["b"] == exits[i][1]
			if left[0] and left[1]:
				break
		print("RBTRAFFIC reverse %s: the leader backed at up to %.1f m/s; the follower had it as its leader %d of %d steps; slowest %.1f m/s; bumpers closest %.2f m; left by the chosen exit %s; %s" % [cs[0], fastest_back, led_steps, backing_steps, slowest, closest, left_ok, lost if lost != "" else "the pair kept"])
		if lost != "":
			unknown.append("%s: %s" % [cs[0], lost])
			continue
		if backing_steps == 0 or fastest_back < 0.5:
			unknown.append("%s: the leader never backed" % cs[0])
			continue
		if led_steps < backing_steps:
			bad.append("%s: no leader on %d of %d steps the car ahead backed" % [cs[0], backing_steps - led_steps, backing_steps])
		if slowest > REVERSE_SLOW:
			bad.append("%s: the follower never slowed under %.1f m/s (slowest %.1f)" % [cs[0], REVERSE_SLOW, slowest])
		if closest < REVERSE_TOUCH:
			bad.append("%s: the bumpers closed to %.2f m" % [cs[0], closest])
		for i in 2:
			if not left_ok[i]:
				bad.append("%s: the %s did not leave by its chosen exit %s (left %s, at %s>%s)" % [cs[0], keep[i].def_id, exits[i], left[i], two[i]["a"], two[i]["b"]])
	print("RBTRAFFIC reverse: %d faults %s; %d unknown %s" % [bad.size(), bad.slice(0, 6), unknown.size(), unknown])
	var verdict := "FAIL" if not bad.is_empty() else ("UNKNOWN" if not unknown.is_empty() else "PASS")
	print("RBTRAFFIC reverse: %s" % verdict)
	get_tree().quit(2 if verdict == "FAIL" else (3 if verdict == "UNKNOWN" else 0))
