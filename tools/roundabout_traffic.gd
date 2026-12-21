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
## --rbt-break=helddepart (a held car at its line whose only ring car near has passed the place, going away) and
## --rbt-break=heldpast (a held car 5 to 9 m past its line, with ring traffic near): RT2 must FAIL on each. Each why line follows the queue to its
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
var came_on := 0
var left_by_exit := 0
var gone := 0
var brk: Array = []             # the --rbt-break faults given, every one of them
var holds: Array = []           # the hold and stand controls' cars: {"what", "for", "car", "pose", "until"}, each a car of its own
var _stand := Vector3.INF
var _whys := 0
var _rt1_whys := 0
var _bridge_lines := 0
var _bridge_moving := 0
var out_worst := 0.0            # leaving by an arm: the worst distance from its lane's middle (a diagnostic)
var out_worst_who := ""
var out_crossed: Array = []     # leavers whose middle was over the crown, in the entering lane


func _ready() -> void:
	Net.no_capture = true
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--rbt-break="):
			brk.append(arg.get_slice("=", 1))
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
	var moves: Array = MOVES.get(name, _moves_allowed())
	print("RBTRAFFIC through movements to see: %s" % [moves])
	while clock < RUN:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		clock += dt
		_hold_me()
		_watch(dt)
	# Cars still on the ring at the end: judged on time only if they came on long enough ago.
	for id in cars:
		var s: Dictionary = cars[id]
		if s["entered"] >= 0.0 and s["left"] < 0.0 and not s["gone"] and clock - s["entered"] > EXIT_IN:
			fails["RT3"].append("a %s came on at place %d at %.0f s and is still on the ring at %.0f s (chose place %d)" % [s["kind"], s["in"], s["entered"], clock, s["exit"]])
	for m: Array in moves:
		if not moves_seen.has("%d>%d" % m):
			fails["RT5"].append("no car went %d>%d" % m)
	if came_on < MIN_IN:
		fails["RT5"].append("only %d cars came on, %d needed" % [came_on, MIN_IN])
	_say("RT1", "in the lane: worst %.2f m off its middle (%s) over %d samples (%.1f m allowed)" % [lane_worst, lane_worst_who, lane_samples, LANE_OFF])
	_say("RT2", "no standing: longest stand %.1f s (%.0f allowed), longest held at the line %.1f s (%.0f allowed), of that standing counted as waiting by ambient %.1f s (a diagnostic, not excused)" % [stand_worst, STAND, held_worst, ambient.GIVE_WAY_LIMIT, queue_worst])
	_say("RT3", "the chosen exit: %d of %d cars on left by it, at most %.0f degrees round" % [left_by_exit, came_on, turned_most])
	_say("RT4", "no harm on the ring")
	_say("RT5", "movements seen %s; %d cars came on (%d taken out of the traffic while on)" % [moves_seen.keys(), came_on, gone])
	print("RBTRAFFIC out (a diagnostic): leaving by an arm, worst %.2f m off its lane (%s); %d over the crown into the entering lane %s" % [out_worst, out_worst_who, out_crossed.size(), out_crossed.slice(0, 8)])
	for what in ["hold", "stand", "heldstand", "helddepart", "heldpast"]:
		if brk.has(what) and not holds.any(func(h): return h["what"] == what):
			print("RBTRAFFIC break %s: never applied, no car found in its case (this run says nothing of it)" % what)
	var bad := 0
	for k in fails:
		bad += fails[k].size()
	print("RBTRAFFIC: ", "PASS" if bad == 0 else "FAIL")
	get_tree().quit(0 if bad == 0 else 2)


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
	for h: Dictionary in holds:
		var hv = h["car"]
		if is_instance_valid(hv) and clock < float(h["until"]):
			hv.global_transform = h["pose"]
			hv.linear_velocity = Vector3.ZERO
			hv.angular_velocity = Vector3.ZERO
			if h.has("c"):
				h["c"]["line"] = "held"       # the heldstand control: marked held as at a line, whatever ambient says
	var mid: Vector2 = ring["c"]
	var r0: float = ring["r"]
	var alive: Dictionary = {}
	for c: Dictionary in ambient.cars:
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
			s["exit"] = int(index_of.get(ex[0], -1)) if not ex.is_empty() else -1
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
		# The helddepart and heldpast controls (item 774, run 5; Codex row 177), each a car of its own, marked held and
		# kept still STAND_FOR s: RT2 must FAIL. helddepart: a car at its own line when the only ring car near the
		# place has passed it and is going away (one the old excuse counted). heldpast: a car on an arm coming to a
		# place of the ring, 5 to 9 m past its line, with ring traffic near (the old excuse let it off).
		for what in ["helddepart", "heldpast"]:
			if brk.has(what) and clock > 10.0 and not on and index_of.has(c["b"]) and not holds.any(func(h): return h["what"] == what or h["car"] == v) \
					and city.line_at(c["a"], c["b"]) == "give_way":
				var cs: Vector2 = ambient._sizes(city, c["b"], c["a"])
				var cm: Vector3 = city.corner_pos(c["b"])
				var tl: float = Vector2(v.global_position.x - cm.x, v.global_position.z - cm.z).length() - cs.x - float(c.get("half", 2.0))
				var ok := false
				if what == "helddepart":
					ok = tl < 3.0 and tl > -PAST_LINE and _ring_traffic(c["b"], v, cs, c["a"]) == "" and _departing(c["b"], v, cs) != ""
				else:
					ok = tl < -5.0 and tl > -9.0 and _ring_traffic(c["b"], v, cs, c["a"]) != ""
				if ok:
					holds.append({"what": what, "car": v, "c": c, "pose": v.global_transform, "until": clock + STAND_FOR})
					print("RBTRAFFIC break %s: a %s marked held at place %d, %.1f m from its line (%s), held still %.0f s from %.0f s" % [what, v.def_id, index_of[c["b"]], tl, _departing(c["b"], v, cs) if what == "helddepart" else _ring_traffic(c["b"], v, cs, c["a"]), STAND_FOR, clock])
					if what == "helddepart":
						# Every other car near the ring is kept still too, the departing one within the old excuse's
						# reach of the place: so nothing comes to the place in the 9 s, and the departing car is all
						# the excuse there is (the old _ring_traffic counted it; RT2 then said nothing).
						for o: Dictionary in ambient.cars:
							var u = o["node"]
							if is_instance_valid(u) and u != v and absf((Vector2(u.global_position.x, u.global_position.z) - ring["c"]).length() - float(ring["r"])) < NEAR \
									and not holds.any(func(h): return h["car"] == u):
								holds.append({"what": "helddepart_still", "car": u, "pose": u.global_transform, "until": clock + STAND_FOR})
		# Standing near the ring.
		if near and v.linear_velocity.length() < 0.5:
			# Held is excused only at its own give-way line, with real ring traffic within GAP (spec line 127;
			# item 774's fourth pass: before it, any car ambient marked "held" was excused, wherever it stood).
			var excuse := _excused(c, v) if c.get("line", "") == "held" else "not held"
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
		s["hp"] = float(v.health)
	for id in cars:
		if not alive.has(id) and not cars[id]["gone"]:
			cars[id]["gone"] = true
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
	if _ring_traffic(j, v, sizes, c["a"]) == "":
		return "no ring traffic within GAP of place %d" % index_of[j]
	return ""


## The ring traffic a car at place j's line gives way to: another car on this ring coming to j (or in it)
## within the junction's box plus GAP seconds at its pace (3.6 m/s at least, as ambient's _junction_free),
## or one leaving by the arm, still in the mouth. "" when there is none.
func _ring_traffic(j: Vector2i, me_car: Node3D, sizes: Vector2, arm: Vector2i) -> String:
	var mid: Vector3 = city.corner_pos(j)
	for o: Dictionary in ambient.cars:
		var u = o["node"]
		if not is_instance_valid(u) or u == me_car:
			continue
		var off: float = ambient._off(u, mid)
		var pace: float = u.linear_velocity.length()
		# Coming to the place within GAP, or still in its box. One that has passed the place and is going away
		# is no traffic to give way to (item 774, run 5; Codex row 177: a departing ring car counted as one coming).
		if _on_ring(o) and ((o["b"] == j and off < sizes.y + maxf(pace, 3.6) * ambient.GAP) or (o["a"] == j and off < sizes.y)):
			return "a %s %.1f m from the place at %.1f m/s" % [u.def_id, off, pace]
		if o["a"] == j and o["b"] == arm and off < sizes.x + ambient.RING_LEAVE_CLEAR:
			return "a %s leaving by an arm, %.1f m from the place" % [u.def_id, off]
	return ""


## A ring car that has passed place j and is going away, within what the old excuse counted (a control's pick).
func _departing(j: Vector2i, me_car: Node3D, sizes: Vector2) -> String:
	var mid: Vector3 = city.corner_pos(j)
	for o: Dictionary in ambient.cars:
		var u = o["node"]
		if is_instance_valid(u) and u != me_car and _on_ring(o) and o["a"] == j and o["b"] != j:
			var off: float = ambient._off(u, mid)
			if off >= sizes.y and off < sizes.y + maxf(u.linear_velocity.length(), 3.6) * ambient.GAP:
				return "a %s going away %.1f m from the place" % [u.def_id, off]
	return ""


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
