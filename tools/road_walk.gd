extends Node
## Check: people on foot keep out of the driving lanes, and traffic that finds one in its way
## slows or sounds its horn (item 213; walaby, playing, 2026-12-07: "people need to stop walking
## in the road ... that car just kind of drove past people in the road. It should honk").
##     -- --host --roadwalk --map=base:region          (no window; about four minutes)
##     ... --roadwalk-unguarded                        the guards off (city.lane_guard false: walkers
##                                                     may walk the lanes, cars neither slow nor honk
##                                                     for them): must FAIL
## On region.json, at the town's streets (the spawn) and at PLACES squares of the country's
## blocks walked along their roads (mods/base/people/footways.json: Stanehollow, the quarry), the player stands WATCH seconds with the town's own walkers and
## traffic out (the rules as they are, the clock at 13:00). Every step, every walker who is up:
##   lanes:  their feet in a road's driving lanes away from its junctions (city.in_lanes), as a
##           share of all the walkers' time: at most LANE_SHARE, and none of it walking a pavement
##           loop whose side runs along the lanes (before item 213: 102 s of 12,336 in the town);
##   cars:   a traffic car moving at MEET_FROM m/s or more with a walker on its line ahead (within
##           MEET_AHEAD m, its half width and MEET_WIDE either side) is a meeting; within MEET_SECS
##           it must sound its horn or slow to MEET_SLOW of its speed (or under PASS_SPEED m/s). Every
##           meeting that came abreast of the walker within PASSED_NEAR m of its side (one that
##           turned off at a junction, or whose walker was out of its way first, is not counted);
##   hits:   walkers knocked down by a traffic car in a meeting, at most HITS_MOST.
## Ends ROADWALK: PASS or FAIL.

const WATCH := 70.0
const PLACES := 3
const LANE_SHARE := 0.01
const MEET_FROM := 3.0
const MEET_AHEAD := 24.0
const MEET_WIDE := 0.8
const MEET_SECS := 4.0
const MEET_SLOW := 0.75
const PASS_SPEED := 5.0          # m/s: a car this slow beside somebody is passing at a walking pace (counted as slowed)
const HITS_MOST := 1
const SPACED := 180.0
const PASSED_NEAR := 1.5          # metres from its side within which a car that came abreast of somebody passed them close

var main: Node
var me: Node3D
var city: Node
var ambient: Node
var failed: Array = []
var _stand := Vector3.INF
var _watching := false
var _t := 0.0
var _walk_t := 0.0
var _lane_t := 0.0
var _why := {}                   # why somebody was in the lanes -> seconds
var _told := {}                  # walkers whose "loop in lanes" was printed
var _meets := {}                 # "car:walker" -> {t0, v0, honked, slowed, closed, ok, hit}
var _knocked_was := {}
var place_lane := []             # per place [walker seconds, lane seconds]


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node_or_null("base_ambient")
	if main.map_id != "base:region" or ambient == null:
		print("ROADWALK: FAIL: needs --map=base:region and the ambient script (on %s)" % main.map_id)
		get_tree().quit(1)
		return
	if OS.get_cmdline_user_args().has("--roadwalk-unguarded"):
		city.lane_guard = false
	Rules.set_value("base:police", 0)
	Rules.set_value("base:time_of_day", 13.0)
	print("ROADWALK rules: pedestrians %s, traffic %s; lane guard %s" % [Rules.get_value("base:pedestrians", 0), Rules.get_value("base:traffic", 0), city.lane_guard])
	# The places: the spawn (the town), then country lanes with pavements near.
	var spawn: Vector3 = me.global_position
	await _watch_at(spawn, "town")
	# The country: the squares of the blocks walked along their roads (mods/base/people/footways.json:
	# Stanehollow, the quarry), each at least SPACED m from those already watched.
	var kinds: Array = city._footway_kinds()
	var watched: Array = [spawn]
	var done := 0
	for cell in city.map.get("cells", []):
		if done >= PLACES:
			break
		if not kinds.has(str(cell.get("block", ""))):
			continue
		var at: Vector3 = city.origin(Vector2i(int(cell["at"][0]), int(cell["at"][1])))
		var far := true
		for w: Vector3 in watched:
			if Vector2(at.x - w.x, at.z - w.z).length() < SPACED:
				far = false
		if not far:
			continue
		watched.append(at)
		if await _watch_at(at, "country %s at %s" % [cell["block"], cell["at"]]) > 60.0:
			done += 1                    # (a place with nobody out, the quarry's pit, does not count)
	# Verdicts.
	var share := _lane_t / maxf(_walk_t, 0.001)
	_verdict("lanes", _walk_t > 60.0 and share <= LANE_SHARE and float(_why.get("loop in lanes", 0.0)) == 0.0, "%.1f walker-seconds, %.1f of them in a driving lane (%.1f%%, at most %.0f%%); why: %s" % [_walk_t, _lane_t, share * 100.0, LANE_SHARE * 100.0, _rounded(_why)])
	var met := 0
	var ok := 0
	var honked := 0
	var slowed := 0
	var hits := 0
	var clear := 0
	for key in _meets:
		var e: Dictionary = _meets[key]
		if not e["ok"] and float(e.get("abreast", INF)) > PASSED_NEAR:
			clear += 1                   # (it never came abreast of them within PASSED_NEAR m: it turned off, or they were out of its way first)
			continue
		met += 1
		ok += 1 if e["ok"] else 0
		honked += 1 if e["honked"] else 0
		slowed += 1 if e["slowed"] else 0
		hits += 1 if e["hit"] else 0
		if not e["ok"]:
			print("ROADWALK drove past: %s at %.1f m/s (least %.1f), %.1f m ahead, %.1f m off its line (%.1f at the last)" % [key, e["v0"], float(e.get("vmin", e["v0"])), e["along"], e["side"], float(e.get("side_last", e["side"]))])
	_verdict("cars", met == ok, "%d meetings of a car and a walker on its line; %d honked, %d slowed, %d did neither (and %d where it turned off or they were clear before it came by)" % [met, honked, slowed, met - ok, clear])
	_verdict("hits", hits <= HITS_MOST, "%d walkers knocked down by a car that met them (at most %d)" % [hits, HITS_MOST])
	print("ROADWALK ambient: honks %s, for walkers %s, slowed for walkers %s; loops left out for the lanes %d" % [ambient.stats.get("honks", 0), ambient.stats.get("walker_honks", 0), ambient.stats.get("walker_slowed", 0), city.get("lane_loops_dropped")])
	print("ROADWALK: %s" % ("PASS" if failed.is_empty() else "FAIL: " + ", ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


func _watch_at(at: Vector3, what: String) -> float:
	_put_me(at)
	city.refresh()
	for i in 120:
		await get_tree().physics_frame
	var w0 := _walk_t
	var l0 := _lane_t
	_watching = true
	var until := _t + WATCH
	while _t < until:
		await get_tree().physics_frame
	_watching = false
	print("ROADWALK place %s at (%.0f, %.0f): %.1f walker-seconds, %.1f in a lane; %d walkers now, %d cars" % [what, at.x, at.z, _walk_t - w0, _lane_t - l0, ambient.walkers.size(), ambient.cars.size()])
	return _walk_t - w0


func _physics_process(delta: float) -> void:
	_t += delta
	_hold_me()
	if not _watching:
		return
	var people: Array = []
	for w in ambient.walkers:
		var n: Node = w["node"]
		if not is_instance_valid(n) or n.dead or n.knocked > 0.0 or n.get("aboard") not in [null, ""]:
			continue
		people.append(n)
		_walk_t += delta
		var feet: Vector3 = n.global_position + Vector3.DOWN * 0.95
		if city.in_lanes(feet):
			_lane_t += delta
			var why := "fleeing" if n.scared > 0.0 else ("watching" if n.watching > 0.0 else ("angry" if n.angry > 0.0 else "walking"))
			# (An errand's route, Iteration 511, is walked one way, not round: its first leg is from where they
			# stood onto the network and past its end there is none, so it is not wrapped round as a loop is:
			# wrapped, the route's end and its start made a leg across the town that "ran along the lanes".
			# Item 346.)
			var one_way: bool = n.get("one_way") == true
			var i: int = n.path_i
			if why == "walking" and not n.path.is_empty() and one_way and (i < 1 or i >= n.path.size()):
				why = "off its loop"
			elif why == "walking" and not n.path.is_empty():
				var a: Vector3 = n.path[(i - 1 + n.path.size()) % n.path.size()]
				var b: Vector3 = n.path[i % n.path.size()]
				why = "loop in lanes" if city.lanes_between(a, b, 0.0) else "off its loop"
				# (A join of the walkers' network crosses a road on purpose, over at most the errands' lane_most
				# metres of lanes (core/walk_net.gd), and the walker looks first (npc.crossings): a crossing,
				# counted in the share but not the side of a loop run along the lanes, which stays at none.)
				var crossings = n.get("crossings")
				if why == "loop in lanes" and one_way and crossings is PackedInt32Array and (crossings as PackedInt32Array).has(i - 1):
					why = "crossing"
				if why == "loop in lanes" and not _told.has(n.get_instance_id()) and _told.size() < 6:
					_told[n.get_instance_id()] = true
					print("ROADWALK loop in lanes: %s from %s to %s (leg %d of %d, one way %s, crossings %s)" % [n.name, a.round(), b.round(), i, n.path.size(), one_way, n.get("crossings")])
			_why[why] = float(_why.get(why, 0.0)) + delta
	for c in ambient.cars:
		var v: Node = c.get("node")
		if not is_instance_valid(v):
			continue
		var speed: float = v.linear_velocity.length()
		var fwd: Vector3 = (v.global_basis.z * Vector3(1, 0, 1)).normalized()
		var half_len: float = v.body_size.z * 0.5 if v.get("body_size") is Vector3 else 2.2
		var half_w: float = v.body_size.x * 0.5 if v.get("body_size") is Vector3 else 0.9
		for n in people:
			var key := "%d:%d" % [v.get_instance_id(), n.get_instance_id()]
			var r: Vector3 = n.global_position - v.global_position
			var along := r.dot(fwd)
			var side := (r - fwd * along) * Vector3(1, 0, 1)
			if not _meets.has(key):
				if speed >= MEET_FROM and along > half_len and along < MEET_AHEAD and side.length() < half_w + MEET_WIDE and absf(r.y) < 2.5:
					_meets[key] = {"t0": _t, "v0": speed, "honked": false, "slowed": false, "closed": false, "ok": false, "hit": false, "along": along, "side": side.length(), "car": v, "who": n}
				continue
			var e: Dictionary = _meets[key]
			if e["closed"]:
				continue
			e["vmin"] = minf(float(e.get("vmin", speed)), speed)
			e["side_last"] = side.length()
			if along > -half_len and along < half_len + 1.0:
				e["abreast"] = minf(float(e.get("abreast", INF)), side.length() - half_w)
			if v.get("horn") == true:
				e["honked"] = true
			if speed < float(e["v0"]) * MEET_SLOW or speed < PASS_SPEED:
				e["slowed"] = true
			e["ok"] = e["honked"] or e["slowed"]
			if n.knocked > 0.0 and r.length() < 6.0:
				e["hit"] = true
			if _t - float(e["t0"]) > MEET_SECS or along < -half_len:
				e["closed"] = true
	# meetings whose walker has gone (taken off, or knocked out of the list) are closed as they stand
	for key in _meets:
		var e: Dictionary = _meets[key]
		if not e["closed"] and (not is_instance_valid(e["who"]) or not is_instance_valid(e["car"])):
			e["closed"] = true
		elif not e["closed"] and is_instance_valid(e["who"]) and e["who"].knocked > 0.0 and e["who"].global_position.distance_to(e["car"].global_position) < 6.0:
			e["hit"] = true


static func _rounded(d: Dictionary) -> Dictionary:
	var out := {}
	for k in d:
		out[k] = snappedf(float(d[k]), 0.1)
	return out


func _put_me(at: Vector3) -> void:
	_stand = Vector3(at.x, city.height(at.x, at.z) + 1.0, at.z)
	me.global_position = _stand
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


func _hold_me() -> void:
	if _stand != Vector3.INF and me != null and me.global_position.distance_to(_stand) > 1.5:
		me.global_position = _stand
		if me.get("velocity") != null:
			me.velocity = Vector3.ZERO


func _verdict(name: String, ok: bool, what: String) -> void:
	print("ROADWALK %s: %s: %s" % [name, "ok" if ok else "FAIL", what])
	if not ok:
		failed.append(name)
