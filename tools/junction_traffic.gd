extends Node
## Development tool: traffic through the junctions of the city inside the ring (the PC's
## region.json, Windows 15 to 17), driven by mods/base/scripts/ambient.gd.
##     -- --host --junctions --map=base:region      (no window; about 160 s a junction, 10 junctions: half an hour)
##     ... --junctions-all                           (every six-armed corner, not one an avenue)
##     ... --junctions-only=six (avenue, highway, slip, "slip end", "slip start")   one kind
##     ... --junctions-pick=0,2                      only these of each kind's junctions, by place
##     ... --junctions-why                           print each car that backs up near the middle (what it saw and touched) and each meeting
##     ... --things-in-roads                         a way's lamps stand in the streets' lanes again (core/ways.gd): "six arms" must FAIL
##     ... --lights-no-stranded                      a car let go by a green no longer waits for one the last phase left in the junction (ambient.gd)
## Keep a run short: one junction a run, several runs side by side, each with its own --port.
## The kinds of junction the city has and the old town did not:
##   six arms:    a street corner an avenue passes through (four streets and the avenue's
##                two arms; the streets give way to it by rank);
##   avenue end:  an avenue ending on a corner of the edge road (a main road);
##   highway:     the old highway leaving from the north-west avenue's end, on the edge road;
##   slip end:    the one-way slip off the north-south motorway ending on a corner of the
##                edge road, with a street going on west;
##   slip start:  the one-way slip onto the motorway starting from a corner of the edge road.
## At each junction tried, the player is put beside it (off the roads, and held still) and
## the traffic turned up. Every car that comes up to the junction from far enough out is
## given the way out that its road has been tried least (straight on, left or right, each
## only where the game itself would choose it), and followed until it is 30 m along that
## road. A car fails if it takes another road, stands still for STUCK seconds, or is taken
## out of the traffic. Watched over every car near the junction, every step:
##   - meeting: two cars touching while either moves (from the bodies' own contacts);
##   - lanes: away from the junction, a car's distance from the middle of its lane;
##   - the road: inside the junction, a car's middle more than 0.5 m off every road's surface;
##   - for ever: a car near the junction not moving for STUCK seconds.
##   - phases at once: at a junction with lights, two cars let in on different phases both moving
##     within BOX_CLASH m of its middle (a car the last phase left there, and one let go across it);
## And once at each junction, before the traffic: no lamp of a way stands in the lanes of a street
## that comes into it, or in the square where the streets meet.
## One verdict for each kind of junction, and one for the whole run. Ends with
## JUNCTIONS: PASS or JUNCTIONS: FAIL.

const STUCK := 40.0              # seconds standing still that count as stopped for ever...
var _stuck := STUCK              # ...or, at a junction with lights, its red, its green and 10 s (a six-arm corner's red is two other phases long: 34.5 s)
const LOOK := 90.0               # seconds of traffic at a junction at least...
const LOOK_MOST := 150.0         # ...and at most, while a way through it has not been tried
const FOLLOW_LIMIT := 75.0       # seconds a car given a way out may take to be 30 m along it
const ONWARD := 30.0             # metres along the way out that count as through
const NEAR := 30.0               # metres from a junction's middle that count as near it
const LANE_FROM := 24.0          # lanes are measured this far from both ends of a stretch
const LANE_OFF := 1.6            # metres from the middle of a lane that count as out of it
const ROAD_OFF := 1.5            # metres a car's middle may be past the edge of every road's strip in a junction (the strips
                                 # leave out the paved corner between two arms, which a turning car cuts across)
const TRAFFIC := 16

var main: Node
var me: Node3D
var city: Node
var ambient: Node
var failed: Array = []
var said := 0
var clock := 0.0
var j: Vector2i                  # the junction being watched
var watching := false
var follow: Array = []           # [{c, from, to, kind, t0, through, why}]
var given: Dictionary = {}       # car (instance id) -> true: already given a way out here
var tried: Dictionary = {}       # "from>to" -> times tried at this junction
var seen := {}                   # what was seen at this junction
var _hooked: Dictionary = {}     # car node -> true: its contacts are counted
var _still: Dictionary = {}      # car node -> seconds not moving near the junction
var _last_why: Dictionary = {}   # car node -> what stood in its way, the last step it stood near the middle
var _backing: Dictionary = {}    # car node -> true: backing up (counted once a time)
var _clashed: Dictionary = {}    # (id, id) -> true: two cars of different phases moving in the middle at once, counted once
const BOX_CLASH := 10.0          # metres from the middle of a junction with lights inside which cars let in on two phases may not both be moving
var _why := OS.get_cmdline_user_args().has("--junctions-why")      # print each time a car near the middle backs up, and what it had seen


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	if main.map_id != "base:region":
		print("JUNCTIONS: FAIL: this tool is for the city in region.json; run it with --map=base:region (it is on %s)" % main.map_id)
		get_tree().quit(1)
		return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Engine.max_fps = 60
	var began := Time.get_ticks_msec()
	_q_centre = OS.get_cmdline_user_args().has("--junctions-break=centre")
	_verdict("queue fixture", _queue_fixture(), "a car 11 m bumper to bumper behind a long one is queued; one a lane over is not")
	_verdict("hold fixture", _hold_fixture(), "a car 10 m from its line at 3 m/s on green, another phase in the box: it brakes on every busy tick and is let go once")
	if OS.get_cmdline_user_args().has("--junctions-fixture-only"):
		print("JUNCTIONS: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
		get_tree().quit(0 if failed.is_empty() else 1)
		return
	var by_name: Dictionary = {}
	for way: Dictionary in city.ways.list:
		by_name[way["name"]] = way

	# Which junctions are tried, by kind.
	var six_all: Array = []
	for k: Vector2i in city.roads:
		if city.arms(k).size() == 6:
			six_all.append(k)
	six_all.sort()
	var six: Array = []
	var all := OS.get_cmdline_user_args().has("--junctions-all")
	var only := false
	for name in ["avenue_north_east", "avenue_south_east", "avenue_south_west", "avenue_north_west"]:
		var on_it: Array = by_name[name]["keys"].filter(func(k): return six_all.has(k))
		if all:
			for k in on_it:
				if not six.has(k):
					six.append(k)
		elif not on_it.is_empty():
			six.append(on_it[0] if name.ends_with("east") == name.begins_with("avenue_north") else on_it[-1])
	var kinds := {
		"six arms": six,
		"avenue end": [by_name["avenue_north_east"]["keys"][-1], by_name["avenue_south_east"]["keys"][-1], by_name["avenue_south_west"]["keys"][-1]],
		"highway": [by_name["old_highway"]["keys"][0]],
		"slip end": [by_name["north_south_to_plat_1"]["keys"][-1]],
		"slip start": [by_name["plat_to_north_south_1"]["keys"][0]],
	}
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--junctions-only="):      # (one kind only, for a quicker look: --junctions-only=six, =avenue, =highway, =slip)
			only = true
			for kind: String in kinds.keys():
				if not kind.begins_with(arg.get_slice("=", 1)):
					kinds.erase(kind)
		elif arg.begins_with("--junctions-pick="):    # (only these of each kind's junctions, by place in its list: =0,2; about 160 s each, so a long kind is split over runs side by side)
			only = true
			var picks: Array = Array(arg.get_slice("=", 1).split(",")).map(func(s): return int(s))
			for kind: String in kinds.keys():
				var keep: Array = []
				for i in picks:
					if i >= 0 and i < kinds[kind].size():
						keep.append(kinds[kind][i])
				kinds[kind] = keep
			for kind: String in kinds.keys():
				if kinds[kind].is_empty():
					kinds.erase(kind)
	print("JUNCTIONS map %s: %d junctions of six arms; tried: %s" % [main.map_id, six_all.size(), kinds])
	if six_all.size() != 16:
		failed.append("%d junctions of six arms, 16 expected (Windows 15)" % six_all.size())

	var totals := {"meetings": 0, "lane_worst": 0.0, "lane_samples": 0, "off_road": 0, "off_worst": 0.0, "stuck": 0, "followed": 0, "through": 0}
	for kind: String in kinds:
		var got := {"followed": 0, "through": 0, "fails": [], "classes": {}, "minor": {}, "major": {}, "meetings": [], "lane_worst": 0.0, "lane_samples": 0, "lane_what": "",
			"off_road": 0, "off_worst": 0.0, "off_what": "", "stuck": [], "slowest": 0.0, "lines": {}, "held_most": 0.0, "queued_most": 0.0}
		for k: Vector2i in kinds[kind]:
			await _watch(k, got)
		var classes: Array = got["classes"].keys()
		classes.sort()
		var minor_ok: bool = got["minor"].is_empty() or (got["minor"].has("straight") or got["minor"].size() >= 2)
		var turned: bool = got["classes"].has("left") or got["classes"].has("right")
		var ok: bool = got["fails"].is_empty() and got["meetings"].is_empty() and got["stuck"].is_empty() and got["off_road"] == 0 \
			and got["lane_worst"] < LANE_OFF and got["through"] >= 4 and turned and minor_ok and (kind == "slip start" or got["classes"].has("straight") or kind == "avenue end") \
			and got.get("lamps_in", []).is_empty() and got.get("clashes", []).is_empty()
		_verdict(kind, ok, "at %s: %d cars given a way out, %d through it (%s), the slowest %.0f s from being given it to %d m along; from a road that gives way: %s; from one with the right of way: %s; lines met: %s; longest stand at a line %.1f s, in a queue behind it %.1f s; %d times two cars touched%s; %d cars stood %d s near it%s; lanes: %d looks, at most %.2f m off%s; %d steps with a car's middle off the road (at most %.2f m%s)%s" % [
			kinds[kind], got["followed"], got["through"], ", ".join(classes.map(func(n): return "%s %d" % [n, got["classes"][n]])), got["slowest"], int(ONWARD),
			_said(got["minor"]), _said(got["major"]), got["lines"].keys(), got["held_most"], got["queued_most"], got["meetings"].size(), (": " + "; ".join(got["meetings"].slice(0, 4))) if not got["meetings"].is_empty() else "",
			got["stuck"].size(), int(_stuck), (": " + "; ".join(got["stuck"].slice(0, 4))) if not got["stuck"].is_empty() else "",
			got["lane_samples"], got["lane_worst"], (" (" + got["lane_what"] + ")") if got["lane_what"] != "" else "", got["off_road"], got["off_worst"], (", " + got["off_what"]) if got["off_what"] != "" else "",
			("; FAILED: " + "; ".join(got["fails"].slice(0, 6))) if not got["fails"].is_empty() else ""]
			+ "; %d times two cars let in on different phases of the lights were moving within %d m of the middle at once%s" % [got.get("clashes", []).size(), int(BOX_CLASH),
				(": " + "; ".join(got["clashes"].slice(0, 4))) if not got.get("clashes", []).is_empty() else ""]
			+ "; lamps: %d near, %d in another road's lanes%s; %d cars backed up near the middle%s" % [int(got.get("lamps_looked", 0)), got.get("lamps_in", []).size(),
				(" (" + "; ".join(got["lamps_in"].slice(0, 4)) + ")") if not got.get("lamps_in", []).is_empty() else "", got.get("backed", []).size(),
				(": " + " | ".join(got["backed"].slice(0, 3))) if not got.get("backed", []).is_empty() else ""])
		for t in ["followed", "through", "lane_samples", "off_road"]:
			totals[t] += got[t]
		totals["meetings"] += got["meetings"].size()
		totals["stuck"] += got["stuck"].size()
		totals["lane_worst"] = maxf(totals["lane_worst"], got["lane_worst"])
		totals["off_worst"] = maxf(totals["off_worst"], got["off_worst"])

	_verdict("the whole run", (totals["followed"] >= 30 or only) and totals["through"] == totals["followed"] and totals["meetings"] == 0 and totals["stuck"] == 0,
		"%d cars followed through %d junctions, %d through; %d meetings, %d stood for ever; %d lane looks (at most %.2f m off); %d steps off the road; ambient.gd: %d went at a line without its turn, %d gave up and were removed, %d backed up to go round" % [
			totals["followed"], kinds.values().reduce(func(n, l): return n + l.size(), 0), totals["through"], totals["meetings"], totals["stuck"], totals["lane_samples"], totals["lane_worst"], totals["off_road"],
			int(ambient.stats.get("went_anyway", 0)), int(ambient.stats.get("gave_up", 0)), int(ambient.stats.get("went_round", 0))])
	print("JUNCTIONS took %.0f s (%.0f s of game time); ambient.gd sent %d cars" % [(Time.get_ticks_msec() - began) / 1000.0, clock, int(ambient.stats.get("cars_sent", 0))])
	print("JUNCTIONS: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


## Watch one junction: traffic round it, cars given their ways out and followed through.
func _watch(k: Vector2i, got: Dictionary) -> void:
	Rules.set_value("base:traffic", 0)
	watching = false
	await get_tree().create_timer(1.0).timeout
	j = k
	follow.clear()
	given.clear()
	tried.clear()
	_still.clear()
	seen = got
	var arms_said: Array = []
	for n: Vector2i in city.arms(j):
		var w = city.way_of(j, n)
		arms_said.append("%s %s%s line '%s'" % [w["name"] if w != null else ("main road" if city.road_rank(j, n) > 0 else "street"), _bearing(j, n),
			"" if city.roads.get(n, []).has(j) else " (out only)" if city.roads.get(j, []).has(n) else "", city.line_at(n, j)])
	print("JUNCTIONS at %s %s: %s" % [j, city.corner_flat(j).round(), "; ".join(arms_said)])
	_put_me(_aside(j))
	await _settled(40.0)
	_lamps_in_lanes(got)
	_stuck = STUCK
	if city.signals.has(j):
		var times: Array = city.signal_times()
		var phases := 3 if city.signal_ways.has(j) else 2
		_stuck = maxf(STUCK, (phases - 1) * (float(times[0]) + float(times[1]) + float(times[2])) + float(times[2]) + float(times[0]) + 10.0)
	watching = true
	Rules.set_value("base:traffic", TRAFFIC)
	var t0 := clock
	while clock - t0 < LOOK_MOST:
		await get_tree().physics_frame
		if clock - t0 > LOOK and _all_tried() and follow.filter(func(f): return f["why"] == "").is_empty():
			break
		if clock - t0 > LOOK_MOST - FOLLOW_LIMIT:
			given[-1] = true      # (no new cars given a way out near the end: those followed have time to finish)
	watching = false
	for f: Dictionary in follow:
		if f["why"] == "" and not f["through"]:
			f["why"] = "still not through when the watch ended, %.0f s after" % (clock - f["t0"])
			got["fails"].append(_who(f) + ": " + f["why"])
	print("JUNCTIONS at %s: %s" % [j, ", ".join(tried.keys().map(func(t): return "%s x%d" % [t, tried[t]]))])


## Every step at a junction: give cars their ways out, follow them, and look at everything near.
func _physics_process(delta: float) -> void:
	clock += delta
	if not watching:
		return
	_hold_me()
	var mid: Vector2 = city.corner_flat(j)
	var in_box: Array = []          # [phase of the lights it came in on, car] for each car moving in the middle of a junction with lights
	for c: Dictionary in ambient.cars:
		var v: Node3D = c["node"]
		if not is_instance_valid(v):
			continue
		var p := Vector2(v.global_position.x, v.global_position.z)
		if city.signals.has(j) and p.distance_to(mid) < BOX_CLASH and v.linear_velocity.length() > 1.0:
			var came_from = c["a"] if c["b"] == j else (c.get("came") if c["a"] == j else null)
			if came_from != null and came_from != j:
				in_box.append([city.signal_phase(came_from, j), v, "%s>%s" % [_bearing(j, came_from), _bearing(j, c["next"] if c["b"] == j else c["b"])]])
		var near: bool = p.distance_to(mid) < NEAR + 30.0
		if near and not _hooked.has(v):
			_hooked[v] = true
			v.body_entered.connect(_touched.bind(v))
		# A car coming up to the junction from far enough out: its way out.
		if c["b"] == j and not given.has(v.get_instance_id()) and not given.has(-1) and p.distance_to(mid) > 25.0:      # (25 m: a slip's last stretch is short; a car looks into its next road only in the last 10 m or so)
			given[v.get_instance_id()] = true
			var to := _least_tried(c["a"])
			if to != Vector2i(-99999, -99999):
				c["next"] = to
				var key := "%s>%s" % [_bearing(j, c["a"]), _bearing(j, to)]
				tried[key] = int(tried.get(key, 0)) + 1
				follow.append({"c": c, "from": c["a"], "to": to, "kind": _turn(c["a"], j, to), "t0": clock, "through": false, "why": "", "held": 0.0, "queued": 0.0})
				seen["followed"] += 1
		# Lanes, away from the junctions at both ends of its stretch.
		if c["dodge"] <= 0.0 and c["back"] <= 0.0 and v.linear_velocity.length() > 3.0 and (c["a"] == j or c["b"] == j):
			var fa: Vector2 = city.corner_flat(c["a"])
			var fb: Vector2 = city.corner_flat(c["b"])
			var dn := (fb - fa).normalized()
			var along := (p - fa).dot(dn)
			if along > LANE_FROM and along < fa.distance_to(fb) - LANE_FROM:
				var err := absf((p - fa).dot(Vector2(-dn.y, dn.x)) - ambient._lane_off(city, c["a"], c["b"], c["lane"]))
				seen["lane_samples"] += 1
				if err > seen["lane_worst"]:
					seen["lane_worst"] = err
					seen["lane_what"] = "a %s in lane %d from %s to %s at %s, %.0f m along, %.1f m/s" % [v.def_id, c["lane"], _bearing(j, c["a"]) if c["a"] != j else "here", _bearing(j, c["b"]) if c["b"] != j else "here", p.round(), along, v.linear_velocity.length()]
		# Inside the junction, on a road's surface.
		if p.distance_to(mid) < NEAR and c["back"] <= 0.0 and (c["a"] == j or c["b"] == j):      # (a car on a road that only passes near, a ramp, is not in it)
			var off := INF
			for n: Vector2i in city.arms(j):
				var fn: Vector2 = city.corner_flat(n)
				var to_n := (fn - mid)
				var end: Vector2 = mid + to_n.normalized() * minf(to_n.length(), NEAR + 15.0)
				var w = city.way_of(j, n)
				var half: float = float(w["width"]) * 0.5 if w != null else city.ROAD_HALF
				off = minf(off, _to_segment(p, mid, end) - half)
			if off > ROAD_OFF:
				seen["off_road"] += 1
				if off > seen["off_worst"]:
					seen["off_worst"] = off
					seen["off_what"] = "a %s going from %s to %s, %.2f m past the edge at %s (%s)" % [v.def_id, _bearing(j, c["a"]) if c["a"] != j else "here", _bearing(j, c["b"]) if c["b"] != j else "here", off, p.round(), _doing(v)]
		# Why a car near the middle stopped: what it saw the step before it began to back up.
		if p.distance_to(mid) < NEAR:
			if c["back"] <= 0.0 and v.linear_velocity.length() < 0.5:
				var against: Array = []
				if v is RigidBody3D and v.contact_monitor:
					for b: Node in v.get_colliding_bodies():
						against.append("%s%s at %s" % [b.name, (" (" + str(b.get_parent().name) + ")") if b.get_parent() != null else "", Vector2(b.global_position.x, b.global_position.z).round()] if b is Node3D else str(b))
				_last_why[v] = "%s at %s, %.0f m from the middle, facing %s, lights step %d; %s; touching %s" % [_doing(v), p.round(), p.distance_to(mid), Vector2(v.global_basis.z.x, v.global_basis.z.z).normalized().snapped(Vector2(0.01, 0.01)), city.signal_step, _in_its_way(c), against]
			elif c["back"] > 0.0 and not _backing.has(v):
				_backing[v] = true
				seen["backed"] = seen.get("backed", []) + [_last_why.get(v, _doing(v))]
				if _why:
					print("JUNCTIONS backed up: ", _last_why.get(v, _doing(v)))
			if c["back"] <= 0.0:
				_backing.erase(v)
		# Standing still near it.
		if p.distance_to(mid) < NEAR + 20.0 and v.linear_velocity.length() < 0.5:
			_still[v] = float(_still.get(v, 0.0)) + delta
			if _still[v] >= _stuck and _still[v] - delta < _stuck:
				seen["stuck"].append("a %s, %s, %.0f m from the middle; %s" % [v.def_id, _doing(v), p.distance_to(mid), _in_its_way(c)])
		else:
			_still.erase(v)
	# Two cars let in on different phases of the lights, both moving in the middle at once.
	for x in in_box.size():
		for y in range(x + 1, in_box.size()):
			if in_box[x][0] != in_box[y][0]:
				var key := Vector2i(mini(in_box[x][1].get_instance_id(), in_box[y][1].get_instance_id()), maxi(in_box[x][1].get_instance_id(), in_box[y][1].get_instance_id()))
				if not _clashed.has(key):
					_clashed[key] = true
					seen["clashes"] = seen.get("clashes", []) + ["%s (phase %d) and %s (phase %d) at lights step %d" % [in_box[x][2], in_box[x][0], in_box[y][2], in_box[y][0], city.signal_step]]
					if _why:
						print("JUNCTIONS phases at once: ", seen["clashes"][-1])
	# The cars followed.
	for f: Dictionary in follow:
		if f["through"] or f["why"] != "":
			continue
		var c: Dictionary = f["c"]
		if not is_instance_valid(c["node"]) or not ambient.cars.has(c):
			f["why"] = "taken out of the traffic %.0f s after (from %s to %s)" % [clock - f["t0"], c.get("a"), c.get("b")]
		elif c["b"] == j and c["a"] == f["from"]:
			if c["next"] != f["to"]:
				c["next"] = f["to"]           # (ambient.gd chooses again only at the junction before)
			if c["line"] == "held":
				f["held"] += delta
				seen["held_most"] = maxf(seen["held_most"], f["held"])
			elif c["node"].linear_velocity.length() < 0.5 and _queued_behind(c):
				f["queued"] += delta
				seen["queued_most"] = maxf(float(seen.get("queued_most", 0.0)), f["queued"])
			var line: String = city.line_at(c["a"], j)
			seen["lines"][line if line != "" else "none"] = true
		elif c["a"] == j and c["b"] == f["to"]:
			var fa: Vector2 = mid
			var dn: Vector2 = (city.corner_flat(f["to"]) - fa).normalized()
			var along := (Vector2(c["node"].global_position.x, c["node"].global_position.z) - fa).dot(dn)
			if along > minf(ONWARD, fa.distance_to(city.corner_flat(f["to"])) - 12.0):      # (on a short stretch, a car is on to the next one 9 m before its end)
				f["through"] = true
				seen["through"] += 1
				seen["slowest"] = maxf(seen["slowest"], clock - f["t0"])
				seen["classes"][f["kind"]] = int(seen["classes"].get(f["kind"], 0)) + 1
				var side: String = "minor" if city.line_at(f["from"], j) != "" else "major"
				seen[side][f["kind"]] = int(seen[side].get(f["kind"], 0)) + 1
		elif c["a"] == f["to"] and c.get("came") == j:
			f["through"] = true               # (a stretch so short it was driven between two looks)
			seen["through"] += 1
			seen["slowest"] = maxf(seen["slowest"], clock - f["t0"])
			seen["classes"][f["kind"]] = int(seen["classes"].get(f["kind"], 0)) + 1
			var side2: String = "minor" if city.line_at(f["from"], j) != "" else "major"
			seen[side2][f["kind"]] = int(seen[side2].get(f["kind"], 0)) + 1
		elif c["a"] == j or (c["a"] != f["from"] and c["b"] != j):
			f["why"] = "took another road: from %s it went to %s, not %s" % [_bearing(j, f["from"]), _bearing(j, c["b"]) if c["a"] == j else str(c["b"]), _bearing(j, f["to"])]
		# (Time standing at its line, or in the queue behind the car at it, is waiting its turn, not
		# being slow: a street's queue at a busy avenue waits up to GIVE_WAY_LIMIT a car.)
		if f["why"] == "" and not f["through"] and clock - f["t0"] > FOLLOW_LIMIT + f["held"] + f["queued"]:
			f["why"] = "not %d m along its way out %.0f s after it was given it, %.0f s of it held at its line and %.0f s queued behind (last queue: %s; now %s, at %s; %s)" % [int(ONWARD), clock - f["t0"], f["held"], f["queued"], _q_last if _q_last != "" else "none", _doing(c["node"]), Vector2(c["node"].global_position.x, c["node"].global_position.z).round(), _in_its_way(c)]
		if f["why"] != "":
			seen["fails"].append(_who(f) + ": " + f["why"])


## A way's lamps standing in the lanes of a street that comes into the junction, or in the
## square where the streets meet (core/ways.gd, things_clear): every car turning into that
## street met one, stood against it, and backed into the car behind (Iteration 162).
func _lamps_in_lanes(got: Dictionary) -> void:
	var mid: Vector2 = city.corner_flat(j)
	var lanes: Array = []                 # [from, to] of each street's middle line, out from the middle
	for n: Vector2i in city.arms(j):
		if city.way_of(j, n) == null:
			lanes.append([mid, mid + (city.corner_flat(n) - mid).normalized() * (NEAR + 20.0)])
	var way_lanes: Array = []             # [from, to, half width] of each way's arm
	for n: Vector2i in city.arms(j):
		var w = city.way_of(j, n)
		if w != null:
			way_lanes.append([mid, mid + (city.corner_flat(n) - mid).normalized() * (NEAR + 20.0), float(w["width"]) * 0.5])
	var looked := 0
	for body: Node in get_tree().root.find_children("WayLamps", "StaticBody3D", true, false) + get_tree().root.find_children("Lamps", "StaticBody3D", true, false):
		for cs: Node in body.get_children():
			if not cs is CollisionShape3D:
				continue
			var at := Vector2((cs as Node3D).global_position.x, (cs as Node3D).global_position.z)
			if at.distance_to(mid) > NEAR + 20.0:
				continue
			looked += 1
			var inside := false
			if body.name == "WayLamps":       # a way's lamp, in a street's lanes or the square where they meet
				inside = absf(at.x - mid.x) < city.ROAD_HALF and absf(at.y - mid.y) < city.ROAD_HALF and not lanes.is_empty()
				for l: Array in lanes:
					inside = inside or _to_segment(at, l[0], l[1]) < city.ROAD_HALF
			else:                             # a block's street lamp, in a way's lanes
				for l: Array in way_lanes:
					inside = inside or _to_segment(at, l[0], l[1]) < float(l[2])
			if inside:
				got["lamps_in"] = got.get("lamps_in", []) + ["%s %s, %.1f m from the middle" % ["a way's lamp" if body.name == "WayLamps" else "a block's lamp", at.round(), at.distance_to(mid)]]
	got["lamps_looked"] = int(got.get("lamps_looked", 0)) + looked
	print("JUNCTIONS at %s: %d lamps (a way's and the blocks') within %d m, %d in another road's lanes" % [j, looked, int(NEAR + 20.0), got.get("lamps_in", []).size()])


const QUEUE_GAP := 11.5          # metres of road between a car's nose and the tail of the car ahead in its lane within which it is queued
var _q_centre := false            # --junctions-break=centre: the old test, 15 m middle to middle (item 775's made fault)
var _q_last := ""                 # the last queue found: centre distance and bumper gap, logged apart (Codex row 215)

## Is a traffic car standing behind another in its lane, its nose within QUEUE_GAP of that car's tail (a queue at a
## line)? Item 775: measured middle to middle (15 m), a car standing 11 to 14 m back behind a long leader (17 m apart,
## half-lengths 4 and 2: an 11 m bumper gap) was not queued, and its wait counted as being slow. ambient.gd keeps its
## room to the car ahead bumper to bumper too. `among`, for the fixture: these cars on a line along x, not the traffic.
func _queued_behind(c: Dictionary, among = null) -> bool:
	var from: Vector2 = city.corner_flat(c["a"]) if among == null else Vector2.ZERO
	var dn: Vector2 = (city.corner_flat(c["b"]) - from).normalized() if among == null else Vector2(1, 0)
	var mine: float = (Vector2(c["node"].global_position.x, c["node"].global_position.z) - from).dot(dn)
	for o: Dictionary in (ambient.cars if among == null else among):
		if is_same(o, c) or o["a"] != c["a"] or o["b"] != c["b"] or o["lane"] != c["lane"] or not is_instance_valid(o["node"]):
			continue
		var ahead: float = (Vector2(o["node"].global_position.x, o["node"].global_position.z) - from).dot(dn) - mine
		var gap: float = ahead - float(o.get("half", 2.0)) - float(c.get("half", 2.0))
		if ahead > 0.0 and (ahead < 15.0 if _q_centre else gap < QUEUE_GAP):
			_q_last = "centre %.1f m, bumper gap %.1f m" % [ahead, gap]
			return true
	return false


## The queue test's fixture (Codex row 219, Gemini row 220): a stopped pair 17 m middle to middle, half-lengths 4 (ahead)
## and 2 m, is queued (an 11 m bumper gap); the same pair a lane apart is not. False if the test gets either wrong.
func _queue_fixture() -> bool:
	var lead := Node3D.new()
	var back := Node3D.new()
	add_child(lead)
	add_child(back)
	lead.global_position = Vector3(17.0, 0.0, 0.0)
	back.global_position = Vector3.ZERO
	var a := Vector2i(0, 0)
	var b := Vector2i(1, 0)
	var cl := {"node": lead, "a": a, "b": b, "lane": 0, "half": 4.0}
	var cb := {"node": back, "a": a, "b": b, "lane": 0, "half": 2.0}
	_q_last = ""
	var same: bool = _queued_behind(cb, [cl, cb])
	var said_same := _q_last
	cl["lane"] = 1
	_q_last = ""
	var apart: bool = _queued_behind(cb, [cl, cb])
	lead.queue_free()
	back.queue_free()
	print("JUNCTIONS queue fixture: 17 m middle to middle, half-lengths 4 and 2 m: same lane queued %s (%s), next lane queued %s (%s)" % [same, said_same, apart, _q_last if _q_last != "" else "none"])
	_q_last = ""
	return same and not apart


## The hold fixture (item 775, run 3): a car 10 m short of its line at 3 m/s, its light green, a car of another phase
## moving through the middle for BUSY ticks and then gone. Stepped as ambient.gd steps it (its "stopping" flag fed back
## from the last tick's answer), it must brake on every busy tick and go on every tick after: one release, no flicker.
## The old test (--box-hold-break) skipped itself while the car was stopping, so it braked every other tick.
func _hold_fixture() -> bool:
	const BUSY := 30
	const TICKS := 60
	var c := {}
	var nose := 10.0
	var speed := 3.0
	var dt := 1.0 / 60.0
	var braked := 0
	var flips := 0
	var went_late := 0
	var last := false
	var trace := ""
	for t in TICKS:
		var busy_now: bool = t < BUSY
		var was_stopping: bool = c.get("stopping", false)
		var brake: bool = ambient._box_hold_step(c, nose, speed, was_stopping, func() -> bool: return busy_now)
		c["stopping"] = brake
		if busy_now and brake:
			braked += 1
		if not busy_now and brake:
			went_late += 1
		if t > 0 and brake != last:
			flips += 1
		last = brake
		trace += "B" if brake else "-"
		nose -= speed * dt * (0.3 if brake else 1.0)       # (still well short of its line throughout)
	print("JUNCTIONS hold fixture: ran %d ticks, the box busy for %d: braked on %d of them, after it cleared on %d, changed %d times (%s)" % [TICKS, BUSY, braked, went_late, flips, trace])
	return braked == BUSY and went_late == 0 and flips == 1


## Two traffic cars touching near the junction, either of them moving.
func _touched(other: Node, v: Node3D) -> void:
	if not watching or not is_instance_valid(v) or not other.is_in_group("vehicles") or v.get_instance_id() > other.get_instance_id():
		return
	var mid: Vector2 = city.corner_flat(j)
	if Vector2(v.global_position.x, v.global_position.z).distance_to(mid) > NEAR + 30.0:
		return
	var closing: float = (v.linear_velocity - other.linear_velocity).length()
	if closing < 1.0:
		return      # (two cars resting against each other in a queue)
	seen["meetings"].append("a %s (%s) and a %s (%s) at %s, closing at %.1f m/s, %.0f m from the middle" % [v.def_id, _doing(v), other.def_id, _doing(other), Vector2(v.global_position.x, v.global_position.z).round(), closing, Vector2(v.global_position.x, v.global_position.z).distance_to(mid)])
	if _why:
		print("JUNCTIONS touched (lights step %d): %s" % [city.signal_step, seen["meetings"][-1]])


## What stops a car: the thing ambient.gd sees ahead of it, and whether the junction ahead is free.
func _in_its_way(c: Dictionary) -> String:
	var v: Node3D = c["node"]
	var thing: Object = ambient._ahead(v, maxf(v.linear_velocity.length(), 4.0) * c["gap"], city, c)
	var said := "nothing ahead"
	if thing != null:
		said = "ahead: %s %s at %s, %.1f m off" % [thing.get("def_id") if thing.get("def_id") != null else thing.name, _doing(thing) if thing.is_in_group("vehicles") else "", Vector2(thing.global_position.x, thing.global_position.z).round(), thing.global_position.distance_to(v.global_position)]
	var b: Vector2i = c["b"]
	# What else ambient's step reads (item 774, run 7: a car from W stood 41 m out under its light, nothing ahead): the
	# light it is shown, its nose to the line, whether it is stopping and from where, a person on foot ahead, and the
	# bus's flank hold.
	var sz: Vector2 = ambient._sizes(city, b, c["a"])
	var nose: float = Vector2(v.global_position.x, v.global_position.z).distance_to(city.corner_flat(b)) - sz.x - float(c.get("half", 2.0))
	var foot: Array = ambient._walker_ahead(v, v.linear_velocity.length()) if city.lane_guard else []
	var more := "shows '%s', nose %.1f m to the line, over %s, stopping %s (%s), q_by %s room %.1f, on foot ahead %s, flank %s, wreck %s" % [
		city.light_for(c["a"], b) if city.line_at(c["a"], b) == "light" else "-", nose, c.get("over", false), c.get("stopping", false), c.get("stop_from", ""),
		c.get("q_by"), float(c.get("q_room", INF)), "none" if foot.is_empty() else "%s %.1f m (beside %s) at %s" % [foot[0].name, foot[1], foot[2], Vector2(foot[0].global_position.x, foot[0].global_position.z).round()],
		c.has("flank_from"), c.get("wreck")] + ", box held %.1f s (by %s)" % [float(c.get("box_wait", 0.0)), c.get("box_by", "none")]
	var q = c.get("q_by")
	if q is Node3D and is_instance_valid(q):
		var qd := ""
		for o: Dictionary in ambient.cars:
			if o["node"] == q:
				qd = ", its stretch %s>%s lane %s, line '%s', over %s, stopping %s, through %s, wait %.1f s, q_by %s" % [o["a"], o["b"], o["lane"], o.get("line", ""), o.get("over", false), o.get("stopping", false), o.get("through", false), o.get("wait", 0.0), o.get("q_by")]
		more += "; the car it queues behind: a %s at %s (%.1f m off), %s%s" % [q.get("def_id"), Vector2(q.global_position.x, q.global_position.z).round(), q.global_position.distance_to(v.global_position), _doing(q), qd]
	return "%s; junction %s free: %s; queue there %d; %s" % [said, b, ambient._junction_free(b, v, get_tree().get_nodes_in_group("vehicles"), city, sz), ambient._queues.get(b, []).size(), more]


## What a traffic car near the junction is doing, for a report: where from and to, its line, its speed.
func _doing(v: Node) -> String:
	for c: Dictionary in ambient.cars:
		if c["node"] == v:
			var at := func(k): return "here" if k == j else _bearing(j, k) if city.corner_flat(k).distance_to(city.corner_flat(j)) < 200.0 else str(k)
			return "%s>%s>%s, line '%s' %s, %.1f m/s, waited %.1f s, dodging %s, backing %s" % [at.call(c.get("came", c["a"])) if c["a"] == j else at.call(c["a"]), at.call(c["b"]), at.call(c["next"]),
				city.line_at(c["a"], c["b"]), c.get("line", ""), v.linear_velocity.length(), c.get("wait", 0.0), c["dodge"] > 0.0, c["back"] > 0.0]
	return "not traffic, %.1f m/s" % v.linear_velocity.length()


## The way out of the junction least tried so far from this road, among those the game
## itself would choose (ambient.gd's _choices).
func _least_tried(from: Vector2i) -> Vector2i:
	var best := Vector2i(-99999, -99999)
	var least := 1 << 30
	for n: Vector2i in ambient._choices(city, from, j):
		var times: int = int(tried.get("%s>%s" % [_bearing(j, from), _bearing(j, n)], 0))
		if times < least:
			least = times
			best = n
	return best


func _all_tried() -> bool:
	for from: Vector2i in city.arms(j):
		if not city.roads.get(from, []).has(j):
			continue
		for n: Vector2i in ambient._choices(city, from, j):
			if not tried.has("%s>%s" % [_bearing(j, from), _bearing(j, n)]):
				return false
	return true


## Straight on, left or right (traffic keeps right; x east, y south on the flat).
func _turn(a: Vector2i, b: Vector2i, n: Vector2i) -> String:
	if ambient._straight_on(city, a, b, n):
		return "straight"
	var h1: Vector2 = ambient._heading(city, a, b)
	var h2: Vector2 = ambient._heading(city, b, n)
	return "left" if h1.x * h2.y - h1.y * h2.x <= 0 else "right"


## Which way from the junction another junction lies, as a compass point.
func _bearing(from: Vector2i, to: Vector2i) -> String:
	var d: Vector2 = city.corner_flat(to) - city.corner_flat(from)
	var names := ["E", "SE", "S", "SW", "W", "NW", "N", "NE"]
	return names[int(round(atan2(d.y, d.x) / (PI / 4.0)) + 8) % 8]


func _who(f: Dictionary) -> String:
	return "at %s a car from %s to %s (%s)" % [j, _bearing(j, f["from"]), _bearing(j, f["to"]), f["kind"]]


func _said(by: Dictionary) -> String:
	if by.is_empty():
		return "none"
	return ", ".join(by.keys().map(func(n): return "%s %d" % [n, by[n]]))


func _to_segment(p: Vector2, a: Vector2, b: Vector2) -> float:
	var d := b - a
	var t := clampf((p - a).dot(d) / maxf(d.length_squared(), 0.001), 0.0, 1.0)
	return p.distance_to(a + d * t)


## A place off the roads beside a junction: along the middle of the widest gap between its
## arms, far enough out to be 20 m from both roads' middle lines, at most 40 m out.
func _aside(k: Vector2i) -> Vector3:
	var mid: Vector2 = city.corner_flat(k)
	var angles: Array = city.arms(k).map(func(n): return (city.corner_flat(n) - mid).angle())
	angles.sort()
	var best_gap := -1.0
	var best_dir := 0.0
	for i in angles.size():
		var a: float = angles[i]
		var b: float = angles[(i + 1) % angles.size()] + (TAU if i == angles.size() - 1 else 0.0)
		if b - a > best_gap:
			best_gap = b - a
			best_dir = (a + b) * 0.5
	var out := minf(40.0, 20.0 / maxf(sin(best_gap * 0.5), 0.3))
	var p: Vector2 = mid + Vector2.from_angle(best_dir) * out
	return Vector3(p.x, 0.0, p.y)


var _stand := Vector3.INF

func _put_me(at: Vector3) -> void:
	_stand = Vector3(at.x, city.height(at.x, at.z) + 1.0, at.z)
	me.global_position = _stand
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


## Held still where it was put (in a block's yard it might be pushed by a building, or roll into the road).
func _hold_me() -> void:
	if _stand != Vector3.INF and me.global_position.distance_to(_stand) > 1.5:
		me.global_position = _stand
		if me.get("velocity") != null:
			me.velocity = Vector3.ZERO


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("JUNCTIONS %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


## Wait until nothing is waiting to be built or brought to life (or `most` seconds have gone).
func _settled(most: float) -> void:
	var t := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - t < most * 1000.0:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout
