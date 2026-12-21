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
##       GIVE_WAY_LIMIT s. A car ambient counts as waiting (its _at_lights: standing at a line or a light, or
##       queued behind a car that is) is not standing either, up to QUEUE_LIMIT s (item 774's second pass:
##       a queue back from a give-way line down an arm reached within 25 m of the lane).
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
## on is held still for 9 s, not at a give-way line: RT2 must FAIL on its 8 s). Each switch may be given
## more than once, one fault each: every one given is applied.

const RUN := 180.0
const LANE_OFF := 1.0
const IN_AFTER := 5.0
const STAND := 8.0
const QUEUE_LIMIT := 50.0       # seconds a car may wait in a queue behind a line (two give-way limits)
const EXIT_IN := 60.0
const MIN_IN := 10
const NEAR := 25.0
const HOLD_FOR := 61.0
const STAND_FOR := 9.0          # the "stand" control: an unheld stop longer than STAND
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
var held_car = null
var held_pose: Transform3D
var held_until := 0.0
var _stand := Vector3.INF
var _whys := 0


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
	_say("RT2", "no standing: longest stand %.1f s (%.0f allowed), longest held at the line %.1f s (%.0f allowed), longest in a queue behind one %.1f s (%.0f allowed)" % [stand_worst, STAND, held_worst, ambient.GIVE_WAY_LIMIT, queue_worst, QUEUE_LIMIT])
	_say("RT3", "the chosen exit: %d of %d cars on left by it, at most %.0f degrees round" % [left_by_exit, came_on, turned_most])
	_say("RT4", "no harm on the ring")
	_say("RT5", "movements seen %s; %d cars came on (%d taken out of the traffic while on)" % [moves_seen.keys(), came_on, gone])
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
	if held_car != null:
		if is_instance_valid(held_car) and clock < held_until:
			held_car.global_transform = held_pose
			held_car.linear_velocity = Vector3.ZERO
			held_car.angular_velocity = Vector3.ZERO
		else:
			held_car = null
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
			if (brk.has("hold") or brk.has("stand")) and held_car == null and held_until == 0.0:
				var hold_for := HOLD_FOR if brk.has("hold") else STAND_FOR
				held_car = v
				held_pose = v.global_transform
				held_until = clock + hold_for
				print("RBTRAFFIC break: a %s held still on the ring for %.0f s" % [v.def_id, hold_for])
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
		# Standing near the ring.
		if near and v.linear_velocity.length() < 0.5:
			if c.get("line", "") == "held":
				held_worst = maxf(held_worst, float(c.get("held", 0.0)))
				if float(c.get("held", 0.0)) > ambient.GIVE_WAY_LIMIT and fails["RT2"].size() < 40:
					fails["RT2"].append("a %s held at its line %.0f s at %.0f s" % [v.def_id, c["held"], clock])
				s["still"] = 0.0
			elif ambient._at_lights.has(v):
				s["still"] = 0.0
				s["queued"] = float(s.get("queued", 0.0)) + dt
				queue_worst = maxf(queue_worst, s["queued"])
				if s["queued"] > QUEUE_LIMIT and not s.get("said_queued", false):
					s["said_queued"] = true
					fails["RT2"].append("a %s waited %.0f s in a queue at radius %.1f at %.0f s" % [v.def_id, QUEUE_LIMIT, r, clock])
			else:
				s["queued"] = 0.0
				s["still"] = float(s["still"]) + dt
				stand_worst = maxf(stand_worst, s["still"])
				if s["still"] > STAND and not s.get("said_still", false):
					s["said_still"] = true
					fails["RT2"].append("a %s stood %.0f s at radius %.1f at %.0f s (%s)" % [v.def_id, STAND, r, clock, "on the ring" if on else "off it"])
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
	print("RBTRAFFIC why %.1f s: a %s %s at r %.1f, %.0f deg, heading %.0f deg, %.1f m/s, stretch %s>%s (%d>%d) next %s, line '%s', back %.1f, dodge %.1f, still %.1f, round %s, waiting %s; steer %.2f throttle %.2f brake %.2f; near: %s" % [
		clock, v.def_id, what, p.length(), rad_to_deg(p.angle()), rad_to_deg(Vector2(-v.global_basis.z.x, -v.global_basis.z.z).angle()), v.linear_velocity.length(),
		c["a"], c["b"], index_of.get(c["a"], -1), index_of.get(c["b"], -1), c["next"], c.get("line", ""), c["back"], c["dodge"], c["still"], c.get("round") != null, ambient._at_lights.has(v),
		v.in_steer, v.in_throttle, v.in_brake, near])
