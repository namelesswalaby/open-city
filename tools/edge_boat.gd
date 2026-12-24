extends Node
## A player in a boat at the map's edge (mods/base/scripts/perimeter.gd, the beam at sea): turned back along the water, never
## lifted out of it, and told why. Started by tools/perimeter.gd. A host and a guest, on the city's map and on the region:
##     host:  -- --host --perimeter --edge-boats [--map=base:region] [--port=24733]
##     guest: -- --join=127.0.0.1 --perimeter --edge-boats [--map=base:region] [--port=24733]
##
## At the south edge, a motorboat and a houseboat, each driven straight out at it by the host and by the guest (full throttle and
## 0.3), with the other one aboard (in the second seat; on the houseboat's deck), and left empty past the edge and 14 m inside it.
##   E1 to E14  each boat is taken hold of before the edge; it is never lifted (LIFT) nor drawn where the water is too shallow to
##        float it; it is turned with no jerk (JERK in one step); it ends afloat, inside the line, and goes and turns at once
##        when it is asked to; nobody aboard is hurt, thrown or left behind, and the boat is whole; whoever is aboard is told
##        why, once, on their own screen; and a swimmer in an empty boat's way is not hurt.
##   E15, E16  the host's and the guest's motorboat, let go and turned straight back at the edge, meet the same three times running.
##   E17  (the city) an empty boat at (0, 760), 10 m past the edge, where the beam lifted one 5.7 m (Iteration 1175).
## Made faults, put into the running rule's numbers: --edge-break=ashore (it is drawn on where there is no water, as before),
## =jerk (its way is reversed in one step, as before), =fast (an empty boat at 14 m/s, as before), =mute (nobody is told); E1, E3 and E5 alone are driven then.
## Ends with EDGEBOAT: PASS or FAIL.

const Buoyancy := preload("res://core/buoyancy.gd")
const MOTORBOAT := "base:motorboat"
const HOUSEBOAT := "base:houseboat"
const DECK := Vector3(-0.9, -0.35, 4.6)
const PLACE := "_test_edge"
const LIFT := 0.5           # metres over the height it floats at
const JERK := 1.0           # m/s, the most its speed may change in one physics step
const LEAN := 20.0          # degrees

var main: Node
var me: Node3D
var per: Node
var guest := 0
var told: Array = []
var fails := 0
var _n := 0
var _rec := {}
var _says := {}
var _watch: Node3D = null
var _level := 0.0
var _out := Vector3.BACK
var _pilot := false
var _rest := {}
var _log := false
var _swims := false          # this drive: the host is in the water in an empty boat's way
var _short := false          # a made fault: three drives are enough to show it


func run(m: Node, p: Node) -> void:
	main = m
	per = p
	me = main.local_player()
	_log = OS.get_cmdline_user_args().has("--edge-log")
	Hooks.on("player_told", func(i): told.append(str(i.get("text", ""))))
	for a: String in OS.get_cmdline_user_args():
		_short = _short or a.begins_with("--edge-break=")
		if a == "--edge-break=ashore":
			per.beam["sea"]["water_under"] = -INF
		elif a == "--edge-break=jerk":
			per.beam["sea"]["turn"] = 1.0e6
		elif a == "--edge-break=fast":
			per.beam["sea"]["empty_speed"] = 14.0
		elif a == "--edge-break=mute":
			per.beam["sea"]["line"] = ""
	if not multiplayer.is_server():
		await _wait(1500.0)
		get_tree().quit(1)
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:teleport", true)
	await _until(func(): return not multiplayer.get_peers().is_empty(), 90.0)
	_say(not multiplayer.get_peers().is_empty(), "E0 a guest joined")
	var spot := _spot()
	_say(not spot.is_empty(), "E0 open water meets the south edge")
	if multiplayer.get_peers().is_empty() or spot.is_empty():
		_end()
		return
	guest = multiplayer.get_peers()[0]
	await _until(func(): return main.players.get_node_or_null(str(guest)) != null, 20.0)
	await _wait(4.0)
	_level = spot["level"]
	var edge_at: Vector3 = spot["at"]
	var shore := 0
	while shore < 260 and _deep(edge_at - _out * shore) > 0.3:
		shore += 1
	print("EDGEBOAT the south edge at %s, %.1f m of water there, the shore %s m in" % [edge_at.snapped(Vector3.ONE), _deep(edge_at), shore if shore < 260 else "over 260"])
	var from: float = minf(70.0, shore - 12.0)
	me.teleport(edge_at - _out * from + Vector3.UP * (_level + 1.0))
	_come.rpc_id(guest, edge_at - _out * (from + 4.0) + Vector3.UP * (_level + 1.0))
	await _wait(8.0)
	for id: String in [MOTORBOAT, HOUSEBOAT]:
		var start: float = from if id == MOTORBOAT else minf(from, 28.0)
		await _drive(edge_at, start, id, 1, 1.0, "")
		await _drive(edge_at, start, id, 1, 0.3, "")
		await _drive(edge_at, -10.0, id, 0, 0.0, "")
		await _drive(edge_at, 14.0, id, 0, 0.0, "")
		await _drive(edge_at, start, id, guest, 1.0, "")
		await _drive(edge_at, start, id, guest, 0.3, "")
		await _drive(edge_at, start, id, 1, 1.0, "seat" if id == MOTORBOAT else "deck")
	await _drive(edge_at, from, MOTORBOAT, 1, 1.0, "", 3)
	await _drive(edge_at, from, MOTORBOAT, guest, 1.0, "", 3)
	if per.edge.size.x < 5000.0:
		await _drive(Vector3(0.0, 0.0, per.edge.end.y), -10.0, MOTORBOAT, 0, 0.0, "")
	_leave.rpc_id(guest)
	_end()


## The middle of the longest run of water along the south edge, 1.5 m deep and more from the edge to 40 m in from it.
func _spot() -> Dictionary:
	var e: Rect2 = per.edge
	var best := {}
	var most := 0
	var run_: Array = []
	var m := e.position.x + 200.0
	while m <= e.end.x - 200.0:
		var at := Vector3(m, 0, e.end.y)
		var ok := true
		var level := INF
		for d: float in [3.0, 20.0, 40.0]:
			var w: Vector2 = Buoyancy.water(main.city, at.x, at.z - d)
			ok = ok and w.x != -INF and w.x - w.y >= 1.5
			level = w.x
		if ok:
			run_.append({"at": at, "level": level})
			if run_.size() > most:
				most = run_.size()
				best = run_[run_.size() / 2]
		else:
			run_ = []
		m += 25.0
	return best


func _deep(p: Vector3) -> float:
	return _level - float(main.city.height(p.x, p.z))


## One boat at the edge, `inside` metres in from it (below 0: past it), its bow out: `who` at the wheel (0: nobody), the guest
## `aboard` ("seat", "deck" or ""), held `times` times running.
func _drive(edge_at: Vector3, inside: float, id: String, who: int, throttle: float, aboard: String, times := 1) -> void:
	_n += 1
	if _short and _n not in [1, 3, 5]:
		return
	for p in [1, guest]:
		if main.combat._dead.has(p):
			main.combat._dead[p] = 0.0
			main.combat._asked[p] = true
			await _until(func(): return not main.combat._dead.has(p), 6.0)
		main.combat.heal(p)
	var draft := float(Mods.defs[id]["boat"].get("draft", 0.3))
	var side := _out.cross(Vector3.UP)
	var at := edge_at - _out * inside + Vector3.UP * (_level + float(_rest.get(id, 0.1)))
	# (nobody is where the boat is put: one made over a player is thrown hundreds of metres up)
	me.teleport(at + side * 14.0 + Vector3.UP)
	_come.rpc_id(guest, at + side * 18.0 + Vector3.UP)
	await _wait(3.0)
	var v: Node3D
	if aboard == "deck":                  # (only a houseboat that is somebody's home has its deck and cabin on it)
		var key := str(main.world_save.keys.get(1, ""))
		main.world_save.data["players"][key]["home"] = PLACE
		main.world_save.data["players"][key]["door"] = "open"
		main.world_save.changed()
		var entry := {"id": PLACE, "vehicle": id, "at": [at.x, at.z], "yaw": rad_to_deg(Basis.looking_at(-_out, Vector3.UP).get_euler().y), "height": _level}
		main.homes.place(entry)
		_stand_place.rpc_id(guest, entry)
		await _until(func(): return main.homes.moving.get(PLACE, {}).get("hull") != null, 8.0)
		v = main.homes.moving.get(PLACE, {}).get("hull")
	else:
		v = main.spawn_entity({"id": id, "xform": Transform3D(Basis.looking_at(-_out, Vector3.UP), at), "transient": true})
	if v == null:
		_say(false, "E%d the boat stands" % _n)
		return
	await get_tree().physics_frame
	var near := at + side * 3.0 + Vector3.UP
	var swimmer := who == 0
	_swims = swimmer
	if swimmer:
		me.teleport(edge_at - _out * 32.0 + Vector3.UP * (_level - 0.6))
	elif who == 1:
		me.teleport(near)
		await _wait(0.3)
		me.pending_vehicle = v
		v.rpc_id(1, "request_enter")
		await _until(func(): return me.vehicle == v, 5.0)
	else:
		_get_in.rpc_id(who, String(v.name), near, "wheel")
		await _until(func(): return v.driver_id == who, 10.0)
	var gp: Node = main.players.get_node(str(guest))
	if aboard != "":
		_get_in.rpc_id(guest, String(v.name), near, aboard)
		await _until(func(): return v.seat_of(guest) >= 0 or gp.aboard == String(v.name), 12.0)
	var on := func() -> bool:
		return (who == 0 or v.driver_id == who) and (aboard == "" or v.seat_of(guest) >= 0 or gp.aboard == String(v.name))
	await _wait(0.6)
	var began: bool = on.call()
	if who != 0 and not _rest.has(id):
		_rest[id] = v.global_position.y - _level
	var people: Array = [1] if who != guest else []
	if who == guest or aboard != "":
		people.append(guest)
	var had := {}
	var least := {}
	for p in people:
		had[p] = float(main.combat.health_of(p))
		least[p] = had[p]
	var had_v: float = v.health
	_says.clear()
	_begin(v)
	if who == guest or aboard != "":
		_begin_yours.rpc_id(guest, String(v.name), _level, _rec["rest"])
	_steer(who, throttle, 0.0, false)
	var path := str(v.get_path())
	var holds: Array = []                 # one a time it was taken hold of: metres from the edge
	var t := 0.0
	var limit := 70.0 * times
	var was := false
	var shallow := 0
	var goes := 0.0
	var turns := 0.0
	var yaw := 0.0
	var since := -1.0                     # seconds since the last hold was let go of
	var need: float = draft + 0.15
	var close := INF
	while t < limit:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if not is_instance_valid(v):
			break
		for p in people:
			least[p] = minf(least[p], main.combat.health_of(p))
		if swimmer:
			close = minf(close, Vector2(me.global_position.x - v.global_position.x, me.global_position.z - v.global_position.z).length())
		if _deep(v.global_position) < need:
			shallow += 1
		var now: bool = per.held.has(path)
		if now and not was:
			holds.append(per.edge_dist(v.global_position))
			since = -1.0
			_steer(who, throttle, 1.0, false)              # (the wheel hard over while it is held)
		elif was and not now:
			since = 0.0
			yaw = v.global_rotation.y
			if holds.size() < times:
				_steer(who, throttle, 0.0, true)           # (straight back at the edge)
			else:
				_steer(who, 1.0, 1.0, false)
		was = now
		if since >= 0.0:
			since += 1.0 / 60.0
			if holds.size() >= times:
				turns += absf(wrapf(v.global_rotation.y - yaw, -PI, PI))
				yaw = v.global_rotation.y
				goes = maxf(goes, (v.linear_velocity * Vector3(1, 0, 1)).length() if since > 1.5 else 0.0)
				if since > 6.0:
					break
	_steer(who, 0.0, 0.0, false)
	var what := "%s, %s%s" % [id.get_slice(":", 1), {0: "empty, put %.0f m %s the edge" % [absf(inside), "inside" if inside > 0.0 else "past"], 1: "the host driving, throttle %.1f" % throttle}.get(who, "the guest driving, throttle %.1f" % throttle),
		{"": "", "seat": ", the guest in the other seat", "deck": ", the guest standing on the deck"}[aboard]]
	if not is_instance_valid(v):
		_say(false, "E%d %s: the boat is there to the end (gone after %.1f s)" % [_n, what, t])
		return
	if who == guest or aboard != "":
		_end_yours.rpc_id(guest)
		await _until(func(): return _says.has("rise"), 5.0)
	_watch = null
	var ended: float = per.edge_dist(v.global_position)
	var deep: float = _deep(v.global_position)
	var r := _rec
	var guest_line := ""
	var ok: bool = began and on.call() and holds.size() == times and holds.all(func(h): return inside < 15.0 or (h > 12.0 and h <= 15.5)) and since >= 0.0
	ok = ok and r["rise"] <= LIFT and r["clear"] == 0 and shallow == 0 and r["lean"] <= LEAN and r["jolt"] <= JERK
	ok = ok and ended > float(per.beam["lock_at"]) and deep >= need and v.health >= had_v
	ok = ok and (inside < 0.0 or r["far"] > 0.0)
	for p in people:
		ok = ok and least[p] >= had[p]
	if who != 0:
		ok = ok and goes > (3.0 if id == MOTORBOAT else 0.8) and turns > deg_to_rad(20.0 if id == MOTORBOAT else 4.0)
	else:
		ok = ok and close < v.body_size.z * 0.5 + 1.0
	var line := str(per.beam.get("sea", {}).get("line", ""))
	var mine: int = told.filter(func(s): return line != "" and s == line).size()
	ok = ok and mine == (times if who == 1 else 0) and (who == 0 or line != "")
	if who == guest or aboard != "":
		var theirs: int = (_says.get("told", []) as Array).filter(func(s): return line != "" and s == line).size()
		guest_line = "; on the guest's screen: rose %.2f m, leaned %.0f degrees%s, told why %d times" % [_says.get("rise", INF), _says.get("lean", INF), ", its speed changed by %.2f m/s at most in one step" % _says.get("jolt", INF) if who == guest else "", theirs]
		ok = ok and theirs == times and _says.get("rise", INF) <= LIFT and _says.get("lean", INF) <= LEAN and (who != guest or _says.get("jolt", INF) <= JERK)
	_say(ok, "E%d %s: held %s m from the edge (%.1f m from it at the nearest), let go %s; rose %.2f m over its waterline at most (%.1f), clear of the water %.1f s, over ground too shallow to float it %.1f s, leaned %.0f degrees at most, its speed changed by %.2f m/s at most in one step (%.1f); it ends %.0f m in, %.1f m of water under it, and %s; health %s of %s at the least, the boat's %.0f of %.0f; aboard before %s, at the end %s; the host told why %d times%s" % [
		_n, what, ", ".join(holds.map(func(h): return "%.1f" % h)) if not holds.is_empty() else "never", r["far"], "after %.1f s" % (t - since) if since >= 0.0 else "NEVER",
		r["rise"], LIFT, r["clear"] / 60.0, shallow / 60.0, r["lean"], r["jolt"], JERK, ended, deep,
		"goes %.1f m/s and turns %.0f degrees when asked to" % [goes, rad_to_deg(turns)] if who != 0 else "came to a swimmer in its way (%.1f m from its middle)" % close,
		least.values(), had.values(), v.health, had_v, began, on.call(), mine, guest_line])
	if _log:
		print("\n".join(r["log"]))
	if me.vehicle == v:
		me._use()
	_ashore.rpc_id(guest)
	me.teleport(edge_at - _out * 40.0 + side * 30.0 + Vector3.UP * (_level + 0.5))
	await _wait(0.6)
	if is_instance_valid(v) and aboard != "deck":
		v.queue_free()
	elif is_instance_valid(v):
		v.global_position -= _out * 60.0 + side * 60.0
	await _wait(0.3)


func _begin(v: Node3D) -> void:
	_rec = {"rise": -INF, "clear": 0, "lean": 0.0, "jolt": 0.0, "far": INF, "log": [], "n": 0, "rest": _level + float(_rest.get(v.def_id, v.global_position.y - _level)), "last": v.linear_velocity}
	told.clear()
	_watch = v


func _physics_process(_d: float) -> void:
	if _watch == null or not is_instance_valid(_watch):
		return
	var v := _watch
	if _pilot:
		var want := Basis.looking_at(-_out, Vector3.UP).get_euler().y
		me.auto_drive = Vector3(1.0, clampf(wrapf(want - v.global_rotation.y, -PI, PI) * 2.0, -1.0, 1.0), 0.0)
	var r := _rec
	var p := v.global_position
	r["rise"] = maxf(r["rise"], p.y - float(r["rest"]))
	r["far"] = minf(r["far"], per.edge_dist(p))
	if multiplayer.is_server() and r["n"] > 0 and float(v.afloat_stats.get("wet", 1.0)) <= 0.0:
		r["clear"] += 1
	var lean := rad_to_deg(acos(clampf(v.global_basis.y.y, -1.0, 1.0)))
	r["lean"] = maxf(r["lean"], lean)
	# (an empty boat's bump against the swimmer in its way is no jerk of the beam's)
	if not _swims or Vector2(me.global_position.x - p.x, me.global_position.z - p.z).length() > v.body_size.z * 0.5 + 1.0:
		r["jolt"] = maxf(r["jolt"], ((v.linear_velocity - r["last"]) * Vector3(1, 0, 1)).length())
	r["last"] = v.linear_velocity
	if _log and r["n"] % 15 == 0:
		r["log"].append("   %5.2f s %6.1f m from the edge, up %.2f, deep %.1f, %s m/s, lean %.0f, wet %.0f%%, held %s" % [r["n"] / 60.0, per.edge_dist(p), p.y - float(r["rest"]), _deep(p), v.linear_velocity.snapped(Vector3.ONE * 0.1), lean, 100.0 * float(v.afloat_stats.get("wet", 0.0)), per.held.has(str(v.get_path()))])
	r["n"] += 1


func _steer(who: int, throttle: float, wheel: float, out: bool) -> void:
	if who == 1:
		_steer_yours(throttle, wheel, out)
	elif who != 0:
		_steer_yours.rpc_id(who, throttle, wheel, out)


@rpc("authority", "reliable")
func _steer_yours(throttle: float, wheel: float, out: bool) -> void:
	_pilot = out
	me.auto_drive = Vector3(throttle, wheel, 0.0)


# --- the guest's half ---

@rpc("authority", "reliable")
func _come(at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO


@rpc("authority", "reliable")
func _stand_place(entry: Dictionary) -> void:
	if not main.homes.moving.has(PLACE):
		main.homes.place(entry)


@rpc("authority", "reliable")
func _get_in(which: String, at: Vector3, how: String) -> void:
	var v: Node3D = await _find(which)
	if v == null:
		return
	_come(at)
	await _wait(0.6)
	if how == "wheel":
		me.pending_vehicle = v
		v.rpc_id(1, "request_enter")
	elif how == "seat":
		me.pending_ride = v
		v.rpc_id(1, "request_ride")
	else:
		await _wait(2.0)
		_come(v.global_transform * DECK)


func _find(which: String) -> Node3D:
	for i in 80:
		for n in get_tree().get_nodes_in_group("vehicles"):
			if String(n.name) == which:
				return n
		await _wait(0.1)
	return null


@rpc("authority", "reliable")
func _begin_yours(which: String, level: float, rest: float) -> void:
	_level = level
	var v: Node3D = await _find(which)
	if v != null:
		_begin(v)
		_rec["rest"] = rest


@rpc("authority", "reliable")
func _end_yours() -> void:
	_watch = null
	_pilot = false
	var r := _rec.duplicate()
	r.erase("log")
	r["told"] = told.duplicate()
	_word.rpc_id(1, r)


@rpc("any_peer", "reliable")
func _word(r: Dictionary) -> void:
	_says = r


@rpc("authority", "reliable")
func _ashore() -> void:
	me.auto_drive = null
	if me.vehicle != null or me.riding >= 0:
		me._use()


@rpc("authority", "reliable")
func _leave() -> void:
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	print("EDGEBOAT %s%s" % ["ok: " if ok else "FAIL: ", what])
	if not ok:
		fails += 1


func _end() -> void:
	print("EDGEBOAT: PASS" if fails == 0 else "EDGEBOAT: FAIL (%d)" % fails)
	await _wait(0.5)
	main.quit_quietly(0 if fails == 0 else 1)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
