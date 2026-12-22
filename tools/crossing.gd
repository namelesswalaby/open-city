extends Node
## Check: cars and people wait at a railroad crossing (item 789; mods/base/scripts/crossings.gd).
##     host:  -- --host --crossing [--crossing-shuts=N] [--crossing-solo]   (needs no window; about 17 minutes for 20)
##     guest: -- --join=127.0.0.1 --crossing=guest
## It runs on a place of its own, made here and in no file: the ways tool's land (tools/ways.gd) with
## its ways taken away and one closed country road in their place, a ring 160 m across about
## (0, 1000), and a crossing on its west side, the track running east to west, placed by the map's
## own "crossings" list as Oxgate's will be, on a timer (open 31 s, shut 14 s) in place of a train.
## Ambient traffic drives round the ring; two people walk to and fro over the track beside the road.
## It asks:
##   placed   the map's crossing is built, on the road (its height found by looking down);
##   line     over SHUTS shuttings in a row, no car's nose is on the track while its gates are down
##            (its half-length and half-width projected on the track's normal, as stop_for measures);
##   van      at the first shutting, the gates down, four vans put 40 and 55 m from the track on both
##            sides at 15 m/s, as the traffic's own: none reaches the track;
##   spawn    with the gates down, crossings.gd's spawn_clear refuses a new car on the track or too
##            near to stop, and lets one on far off or going away;
##   clear    30 s after each opening, no car is held for the crossing and none stands at its line,
##            and nobody on foot is held;
##   waited   cars stood at the line (at least 5 times all told) and people on foot waited (once);
##   break    a sedan sent into a lowered gate at 16 m/s snaps its arm; the arm is back when the
##            crossing next opens, and the traffic still stops (the line and clear verdicts run on);
##   guest    a guest is told the same: the same shuttings, the arm broken and mended (its own line,
##            "CROSSING guest: PASS").
## Ends "CROSSING: PASS" or "CROSSING: FAIL". --crossing-break=ignore (traffic and people are never
## told to stop) must FAIL "line"; --crossing-break=nosync (no guest is told) must FAIL "guest";
## --crossing-break=spawn (spawn_clear lets a car on anywhere) must FAIL "spawn". The sedan of "break"
## is sent only down a lane cleared of traffic: sent into a car standing at the line, it shoved that
## car onto the track (run 2 of item 789).

const WaysTool := preload("res://tools/ways.gd")

const OWN_NAME := "Crossing (the crossing check's own map)"
const MID := Vector2(0.0, 1000.0)
const R := 160.0
const ID := "test"
const AT := Vector2(-160.0, 1000.0)
const WIDTH := 9.0
const TIMER := [31.0, 14.0]

var main: Node
var city: Node
var xs: Node
var failures := 0
var shuts_wanted := 20
var _guest_log: Array = []
var _guest_got := false


static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = WaysTool.made_map(base)
	m["name"] = OWN_NAME
	var ring: Array = []
	for n in 32:
		var a := PI + TAU * n / 32.0       # (place 0 on the west side: the crossing is between two places, not on one)
		a += TAU / 64.0
		ring.append([snappedf(MID.x + R * cos(a), 0.01), snappedf(MID.y + R * sin(a), 0.01)])
	m["ways"] = [{"name": "loop", "kind": "country", "run": ring, "closed": true, "lanes": 2, "speed": 14}]
	m["spawn"] = [AT.x + 40.0, 1, AT.y + 20.0]
	m["crossings"] = [{"id": ID, "at": [AT.x, AT.y], "track": 0.0, "width": WIDTH, "kind": "base:gated", "timer": TIMER}]
	return m


func _check(ok: bool, label: String) -> void:
	print("CROSSING ", "ok " if ok else "FAIL ", label)
	if not ok:
		failures += 1


## How far a vehicle reaches from its middle along `n` (the track's normal): its half-length and
## half-width projected, as crossings.gd's stop_for measures a nose (Codex, Crucible row 643).
static func reach_along(v: Node3D, n: Vector3) -> float:
	var size = v.get("body_size")
	var hl: float = size.z * 0.5 if size is Vector3 else 2.2
	var hw: float = size.x * 0.5 if size is Vector3 else 0.9
	var f: Vector3 = (v.global_basis.z * Vector3(1, 0, 1)).normalized()
	var side: Vector3 = (v.global_basis.x * Vector3(1, 0, 1)).normalized()
	return hl * absf(f.dot(n)) + hw * absf(side.dot(n))


## The van case (item 789, run 2): with the gates already down, a van is put on the ring coming at
## the track at 15 m/s, `back` metres along the ring from it, on the side `side` (+1 south, -1 north),
## as the traffic's own (a car of its list, on its stretch and lane).
func _van(side: float, back: float) -> Node:
	var amb: Node = Hooks.get_node("base_ambient")
	var ang: float = PI - side * back / R          # (on the ring about MID, the angle below PI is +z of the crossing: south)
	var p := Vector3(MID.x + R * cos(ang), 0.0, MID.y + R * sin(ang))
	var toward := Vector3(MID.x + R * cos(ang + side * 0.05), 0.0, MID.y + R * sin(ang + side * 0.05)) - p
	var road: Array = amb._road_at(city, p, toward.normalized())
	if road.is_empty():
		print("CROSSING van: no road at %s" % p.round())
		return null
	var a: Vector2i = road[0]
	var b: Vector2i = road[1]
	var flat: Vector3 = (city.corner_pos(b) - city.corner_pos(a)) * Vector3(1, 0, 1)
	var spot: Vector3 = p + amb._right(flat.normalized()) * amb._lane_off(city, a, b, int(road[2]))
	var at := Vector3(spot.x, city.road_height(a, b, spot.x, spot.z) + 0.08, spot.z)
	var node: Node = main.spawn_entity({"id": "base:van" if Mods.defs.has("base:van") else "base:sedan", "xform": Transform3D(Basis.looking_at(-flat.normalized(), Vector3.UP), at), "color": "#d0d0c0", "transient": true})
	if node == null:
		return null
	node.autopilot = true
	node.linear_velocity = flat.normalized() * 15.0
	var car := {"node": node, "a": a, "b": b, "next": amb._pick_next(city, a, b), "from": at, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": int(road[2])}
	car["next"] = amb._next_for(city, car)
	car.merge(amb._new_driver(node))
	amb.cars.insert(0, car)
	print("CROSSING van: put %.0f m from the track on the %s side, on %s>%s lane %d, at %s" % [back, "south" if side > 0.0 else "north", a, b, int(road[2]), at.round()])
	return node


func _wait(secs: float) -> void:
	var t := 0.0
	while t < secs:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func run(m: Node, mode: String = "") -> void:
	main = m
	name = "CrossingTest"          # (the same path on both copies, for the guest's report)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--crossing-shuts="):
			shuts_wanted = int(a.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	xs = Hooks.get_node("base_crossings")
	if mode == "guest":
		await _guest_half()
		return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 8)
	var me: Node = main.local_player()
	var t := 0.0
	while t < 90.0 and not xs.list.has(ID):
		me.global_position = Vector3(AT.x + 40.0, city.height(AT.x + 40.0, AT.y + 20.0) + 1.5, AT.y + 20.0)
		await _wait(0.5)
		t += 0.5
	var rec: Dictionary = xs.list.get(ID, {})
	var road_y: float = city.height(AT.x, AT.y)
	_check(not rec.is_empty() and absf(float(rec.get("at", Vector3.ZERO).y) - road_y) < 3.0,
		"placed: the map's crossing %s, at height %.2f (the land there %.2f), after %.0f s" % ["built" if not rec.is_empty() else "NOT built", float(rec.get("at", Vector3.ZERO).y), road_y, t])
	if rec.is_empty():
		_end()
		return
	var solo: bool = "--crossing-solo" in OS.get_cmdline_user_args()
	t = 0.0
	while not solo and t < 60.0 and multiplayer.get_peers().is_empty():
		await _wait(0.5)
		t += 0.5
	if not solo:
		_check(not multiplayer.get_peers().is_empty(), "guest: a guest joined (%.0f s waited)" % t)
	var walkers: Array = []
	for side in [-1.0, 1.0]:
		var x: float = AT.x + side * (WIDTH * 0.5 + 1.6)
		var a := Vector3(x, city.height(x, AT.y - 14.0) + 0.1, AT.y - 14.0)
		var b := Vector3(x, city.height(x, AT.y + 14.0) + 0.1, AT.y + 14.0)
		var w: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), a + Vector3.UP * 1.0), "path": [a, b] if side < 0.0 else [b, a], "transient": true, "armed": false})
		if w != null:
			walkers.append(w)
	var k: Dictionary = xs.kind_of(rec)
	var zone: float = float(k.get("zone_half", 2.6))
	var line: float = zone + float(k.get("stop_back", 3.0))
	var n: Vector3 = rec["n"]
	var tr: Vector3 = rec["t"]
	var at: Vector3 = rec["at"]
	var on_line := 0
	var on_worst := ""
	var stood_total := 0
	var stood_seen: Dictionary = {}
	var clear_bad: Array = []
	var last_state := ""
	var open_from := -1.0
	var opened := 0
	var clock := 0.0
	var breaker: Node = null
	var broke_at := -1.0
	var break_ok := false
	var mend_ok := false
	var break_shut := mini(2, shuts_wanted)
	var van_shut := 1
	var vans: Array = []
	var van_on := 0
	var van_near := INF
	var trail: Dictionary = {}
	var spawn_said: Array = []
	var spawn_bad := 0
	var changes: Array = []
	var crossed := {}
	var told_of := {}
	var walk_side := {}
	while clock < shuts_wanted * 50.0 + 120.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		clock += dt
		me.global_position = Vector3(AT.x + 40.0, city.height(AT.x + 40.0, AT.y + 20.0) + 1.5, AT.y + 20.0)
		var st: String = xs.state_of(ID)
		var nshut: int = int(xs.shuts.get(ID, 0))
		if int(clock / 0.25) != int((clock - dt) / 0.25):        # (each car near the crossing, every quarter second: printed if it reaches the track)
			for c: Dictionary in Hooks.get_node("base_ambient").cars:
				var cv = c["node"]
				if is_instance_valid(cv):
					var crel: Vector3 = (cv.global_position - at) * Vector3(1, 0, 1)
					if crel.length() < 80.0:
						var tl: Array = trail.get(cv, [])
						tl.append("%.2f %s s%.1f al%.1f v%.1f to%.1f br%.2f th%.2f %s>%s" % [clock, st, crel.dot(n), crel.dot(tr), cv.linear_velocity.length(), float(c.get("x_to", -1.0)), float(cv.in_brake), float(cv.in_throttle), c["a"], c["b"]])
						if tl.size() > 40:
							tl.pop_front()
						trail[cv] = tl
		if st != last_state:
			changes.append("%d:%s" % [nshut, st])
			if st == "open" and last_state != "":
				open_from = clock
				opened += 1
				if opened == break_shut:
					mend_ok = not xs.broken_of(ID)[0] and not xs.broken_of(ID)[1]
			last_state = st
		# line: nothing on the track with the gates down.
		if st == "down":
			if nshut == van_shut and spawn_said.is_empty():
				# spawn: where the traffic may put a new car, the gates down (south is +n, coming north is -n).
				for q in [[0.0, -1.0, 6.0, false, "on the track"], [10.0, -1.0, 6.0, false, "10 m south, coming at it at 6 m/s"],
						[30.0, -1.0, 15.0, false, "30 m south, coming at it at 15 m/s"], [-30.0, 1.0, 15.0, false, "30 m north, coming at it at 15 m/s"],
						[100.0, -1.0, 6.0, true, "100 m south, coming at it at 6 m/s"], [15.0, 1.0, 6.0, true, "15 m south, going away"]]:
					var ok_now: bool = xs.spawn_clear(at + n * float(q[0]), n * float(q[1]), float(q[2]))
					spawn_said.append("%s: %s%s" % [q[4], "let on" if ok_now else "refused", "" if ok_now == q[3] else " (WRONG)"])
					if ok_now != q[3]:
						spawn_bad += 1
			if nshut == van_shut and vans.is_empty():
				for side in [1.0, -1.0]:
					for back in [40.0, 55.0]:
						var vn: Node = _van(side, back)
						if vn != null:
							vans.append(vn)
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v == breaker or not (v is Node3D):
					continue
				var rel: Vector3 = (v.global_position - at) * Vector3(1, 0, 1)
				if v in vans and absf(rel.dot(tr)) < WIDTH * 0.5 + 2.0:
					van_near = minf(van_near, absf(rel.dot(n)) - reach_along(v, n))
				if absf(rel.dot(tr)) < WIDTH * 0.5 and absf(rel.dot(n)) - reach_along(v, n) < zone:      # (its nose, not its middle: Codex row 643)
					on_line += 1
					if v in vans:
						van_on += 1
					var tag := "%s:%d" % [v.name, nshut]
					if not told_of.has(tag):
						told_of[tag] = true
						for row in trail.get(v, []):
							print("CROSSING   trail ", row)
						var rec_c: Dictionary = {}
						for c: Dictionary in Hooks.get_node("base_ambient").cars:
							if c["node"] == v:
								rec_c = c
						print("CROSSING on the track with the gates down: %s at %.1f m, %.1f m/s, shutting %d; its traffic record: %s" % [v.name, rel.dot(n), v.linear_velocity.length(), nshut,
							"none" if rec_c.is_empty() else "decision %s, ghost %s, flee %s, back %.1f, dodge %.1f, x_wait %s, a %s b %s, born %d ms ago" % [rec_c.get("x_" + ID, "-"), rec_c.has("ghost_s"), rec_c.get("flee", false), float(rec_c.get("back", 0.0)), float(rec_c.get("dodge", 0.0)), rec_c.get("x_wait", false), rec_c.get("a"), rec_c.get("b"), Time.get_ticks_msec() - int(rec_c.get("born", 0))]])
					if on_worst == "":
						on_worst = "%s at %.1f m from the track's middle, %.1f m/s, shutting %d" % [v.name, rel.dot(n), v.linear_velocity.length(), nshut]
		# waited: cars standing at the line.
		for c: Dictionary in Hooks.get_node("base_ambient").cars:
			if c.get("x_wait", false) and is_instance_valid(c["node"]) and not stood_seen.has(c["node"]):
				stood_seen[c["node"]] = true
				stood_total += 1
		if st == "open":
			stood_seen.clear()
		for w in walkers:
			if is_instance_valid(w):
				var sd := signf(((w.global_position - at) * Vector3(1, 0, 1)).dot(n))
				if walk_side.has(w) and walk_side[w] != sd:
					crossed[w] = int(crossed.get(w, 0)) + 1
					if st in ["lower", "down"]:
						on_line += 1
						if on_worst == "":
							on_worst = "a person on foot crossed with the gates down, shutting %d" % nshut
				walk_side[w] = sd
		# clear: 30 s after each opening.
		if open_from >= 0.0 and clock - open_from >= 30.0:
			open_from = -1.0
			var bad: Array = []
			for c: Dictionary in Hooks.get_node("base_ambient").cars:
				if c.get("x_wait", false):
					bad.append("a car held for it")
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v == breaker or not (v is Node3D):
					continue
				var rel: Vector3 = (v.global_position - at) * Vector3(1, 0, 1)
				if absf(rel.dot(tr)) < WIDTH * 0.5 and absf(rel.dot(n)) < line + 15.0 and v.linear_velocity.length() < 0.5:
					bad.append("%s standing %.1f m from the track" % [v.name, rel.dot(n)])
			for w in walkers:
				if is_instance_valid(w) and w.rail_waiting:
					bad.append("a person on foot held")
			if not bad.is_empty():
				clear_bad.append("after opening %d: %s" % [opened, bad])
			if opened >= shuts_wanted:
				break
		# break: a sedan into the lowered gate on the south side, at the second shutting.
		if nshut == break_shut and st == "down" and breaker == null and broke_at < 0.0:
			var d: Vector3 = -n                              # coming north from the south side (s > 0)
			var right: Vector3 = d.cross(Vector3.UP)
			var from: Vector3 = at + n * 30.0 + right * (WIDTH * 0.25)
			from.y = city.height(from.x, from.z) + 0.8
			# Its lane cleared first: sent into a car standing at the line it shoved that car onto the track at
			# 13.5 m/s (item 789, run 2: the "line" verdict's one shutting in 20 was this, at shutting 2).
			var lane_along: float = (right * (WIDTH * 0.25)).dot(tr)
			var cleared := 0
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v is Node3D and v.get("autopilot") == true:
					var rel: Vector3 = (v.global_position - at) * Vector3(1, 0, 1)
					if absf(rel.dot(tr) - lane_along) < 3.0 and rel.dot(n) > 0.0 and rel.dot(n) < 36.0:
						v.queue_free()
						cleared += 1
			print("CROSSING the sedan's lane: %d cars taken out of its way" % cleared)
			breaker = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(-d, Vector3.UP), from), "color": "#3050c0", "transient": true})
			if breaker != null:
				breaker.linear_velocity = d * 16.0
			broke_at = clock
		if broke_at >= 0.0 and breaker != null:
			if is_instance_valid(breaker) and clock - broke_at < 1.6:
				breaker.linear_velocity = Vector3(-n.x * 16.0, breaker.linear_velocity.y, -n.z * 16.0)
			if not break_ok and (xs.broken_of(ID)[0] or xs.broken_of(ID)[1]):
				break_ok = true
			if is_instance_valid(breaker) and int((clock - broke_at) / 0.5) != int((clock - dt - broke_at) / 0.5) and clock - broke_at < 4.0:
				var bp: Vector3 = breaker.global_position - at
				print("CROSSING the sedan at %.1f s: %.1f m along, %.1f m from the track, %.1f m up, %.1f m/s; arms broken %s" % [clock - broke_at, bp.dot(tr), bp.dot(n), bp.y, breaker.linear_velocity.length(), xs.broken_of(ID)])
			if clock - broke_at > 7.0:
				if is_instance_valid(breaker):
					breaker.queue_free()
				breaker = null
	_check(opened >= shuts_wanted, "line: %d shuttings watched of %d" % [opened, shuts_wanted])
	_check(on_line == 0, "line: nothing on the track with its gates down, over %d shuttings: %d frames%s" % [opened, on_line, (" (first: " + on_worst + ")") if on_worst != "" else ""])
	_check(clear_bad.is_empty(), "clear: 30 s after each of %d openings nobody held and nothing standing at the line%s" % [opened, (": " + str(clear_bad)) if not clear_bad.is_empty() else ""])
	_check(vans.size() == 4 and van_on == 0, "van: %d vans put 40 and 55 m from the track at 15 m/s with the gates already down; %d frames with one's nose on the track; the nearest nose %.1f m from the track's middle (the danger strip %.1f)" % [vans.size(), van_on, van_near, zone])
	_check(spawn_said.size() == 6 and spawn_bad == 0, "spawn: with the gates down, a new car is put on only where it can stop (%s); the traffic skipped %d places for a crossing" % [spawn_said, int(Hooks.get_node("base_ambient").stats.get("crossing_skipped", 0))])
	var walk_crossed := 0
	for w in crossed:
		walk_crossed += int(crossed[w])
	_check(stood_total >= maxi(2, shuts_wanted / 4) and int(xs.stats["walk_held"]) >= 1 and walk_crossed >= 4,
		"waited: cars stood at the line %d times (%d told to stop, %d let through as too near); people on foot waited %d times and crossed %d times" % [
			stood_total, int(xs.stats["held"]), int(xs.stats["ran"]), int(xs.stats["walk_held"]), walk_crossed])
	_check(break_ok and mend_ok, "break: a sedan into the lowered gate at shutting %d %s its arm; the arm %s when it next opened (broken %d, mended %d)" % [
		break_shut, "snapped" if break_ok else "did NOT snap", "was back" if mend_ok else "was NOT back", int(xs.stats["broken"]), int(xs.stats["mended"])])
	if not solo:
		t = 0.0
		while t < 30.0 and not _guest_got:
			await _wait(0.5)
			t += 0.5
		var from: int = changes.find(_guest_log[0]) if _guest_got and not _guest_log.is_empty() else -1
		var same: bool = _guest_got and _guest_log.size() >= 6 and from >= 0 and changes.slice(from, from + _guest_log.size()) == _guest_log
		_check(same, "guest: the guest was told the same %d changes as the host (%s against the host's %s)" % [_guest_log.size(), _guest_log, changes.slice(maxi(from, 0), maxi(from, 0) + maxi(_guest_log.size(), 6))])
	_end()


func _end() -> void:
	print("CROSSING: ", "PASS" if failures == 0 else "FAIL", " (%d failed)" % failures)
	main.quit_quietly()


@rpc("any_peer", "reliable")
func guest_said(seen: Array) -> void:
	_guest_log = seen
	_guest_got = true


func _guest_half() -> void:
	var seen: Array = []
	var last := ""
	var broke := false
	var mended := false
	var drawn := false
	var t := 0.0
	while t < 400.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if not xs.list.has(ID):
			continue
		var st: String = xs.state_of(ID)
		if st != last:
			seen.append("%d:%s" % [int(xs.shuts.get(ID, 0)), st])
			last = st
		var b: Array = xs.broken_of(ID)
		if b[0] or b[1]:
			broke = true
			var nd: Dictionary = xs._nodes.get(ID, {})
			if not nd.is_empty():
				drawn = drawn or not (nd["arms"][0].visible and nd["arms"][1].visible)
		elif broke:
			mended = true
		if int(xs.shuts.get(ID, 0)) >= 3 and mended:
			break
	var ok: bool = broke and mended and drawn and seen.size() >= 6
	print("CROSSING guest: saw %s; an arm broken %s, drawn snapped %s, mended %s" % [seen, broke, drawn, mended])
	rpc_id(1, "guest_said", seen)
	print("CROSSING guest: ", "PASS" if ok else "FAIL")
	await _wait(1.5)
	main.quit_quietly()
