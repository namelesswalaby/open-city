extends "res://tools/edge_boat.gd"
## Check: a boat the map edge's beam draws home (mods/base/scripts/perimeter.gd) that meets something solid on the way is leant
## on, not pushed through it or up it. In the real game, a host and a guest, at the city's south edge:
##     host:  godot --headless --path . tools/edge_dock.tscn -- --host [--port=N]
##     guest: godot --headless --path . tools/edge_dock.tscn -- --join=127.0.0.1 [--port=N]
## A motorboat and a houseboat, left empty 10 m inside the edge, driven at it by the host, and driven at it by the guest:
##   D1 to D6   a solid dock right across the way home, 30 m inside the edge (the beam cannot know of it: it is no ground of the
##        map's), 0.6 m over the water and 4 m deep, with somebody standing in the middle of it: the boat never gets more than
##        THROUGH into it nor rises more than UP, whoever stands there is where they were, on their feet and unhurt, whoever is
##        aboard is unhurt and still aboard, and it is let go and not taken hold of again.
##   D7 to D12  a bank there instead, 1 in 5, that comes out of the water 37 m in: the boat's middle never passes the water's
##        line on it, and the rest as above.
##   D13 to D18 the real quay of the city's docks, 100 m inside the edge: never within 3 m of it, and the rest.
## Two known gaps, printed as such and never as passed, and nothing else about those drives is let off. The day one of them
## is right the check FAILS and says so: then its line goes out of GAPS.
##   D2, D3     whoever stands 2 m behind the dock's face is hit by the motorboat, which the dock has stopped: core/combat.gd
##        _run_over looks ahead of a vehicle's front and does not ask what stands between (any vehicle, no matter who drives it).
##   D7, D8, D9, D11, D12   this bank is a solid of the check's own and no ground of the map's, so the beam cannot see it, and
##        draws the boat up it. No such slope stands within an edge's pull today; whoever sets a ramp there meets this.
## Made fault, put into the running script on both machines: --dock-break=lean (the beam's lean has no limit): it must FAIL.
## --dock-only=1,2 drives those alone (and is no pass of the check). --edge-log prints four lines a second of every drive.
## Ends with EDGEDOCK: PASS or FAIL.

const THROUGH := 0.5        # metres
const UP := 0.8             # metres over the height it floats at
const DOCK_IN := 30.0       # metres from the edge to the dock's near face
const LINE_IN := 37.0       # metres from the edge to where the bank comes out of the water

const GAPS := {2: "hit", 3: "hit", 7: "bank", 8: "bank", 9: "bank", 11: "bank", 12: "bank"}

var _gaps: Array = []
var _solids: Array = []
var _only: Array = []


func _ready() -> void:
	call_deferred("_go")


func _go() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	per = Hooks.get_node("base_perimeter")
	Net.ui_open = false
	for a: String in OS.get_cmdline_user_args():
		_log = _log or a == "--edge-log"
		if a.begins_with("--dock-only="):
			_only = Array(a.get_slice("=", 1).split(",")).map(func(s): return int(s))
		if a == "--dock-break=lean":
			var script: GDScript = per.get_script()
			var was := ".limit_length(LEAN_ON)"
			_say(script.source_code.count(was) == 1, "the made fault finds its place")
			script.source_code = script.source_code.replace(was, "")
			_say(script.reload(true) == OK, "the made fault is in")
	if not multiplayer.is_server():
		await _wait(1500.0)
		get_tree().quit(1)
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:teleport", true)
	await _until(func(): return not multiplayer.get_peers().is_empty(), 90.0)
	var spot := _spot()
	_say(not multiplayer.get_peers().is_empty() and not spot.is_empty(), "D0 a guest joined, and open water meets the south edge")
	if multiplayer.get_peers().is_empty() or spot.is_empty():
		_end()
		return
	guest = multiplayer.get_peers()[0]
	await _until(func(): return main.players.get_node_or_null(str(guest)) != null, 20.0)
	await _wait(4.0)                      # (its own half is up)
	_level = spot["level"]
	for kind: String in ["dock", "bank", "quay"]:
		var edge_at: Vector3 = spot["at"] if kind != "quay" else Vector3(0.0, 0.0, per.edge.end.y)
		me.teleport(edge_at - _out * 24.0 + Vector3.UP * (_level + 1.0))
		_come.rpc_id(guest, edge_at - _out * 20.0 + Vector3.UP * (_level + 1.0))
		await _wait(8.0)
		_put_there.rpc(kind, edge_at)
		if kind == "quay":
			var line: Array = []
			for d in [15, 60, 80, 90, 95, 99, 101, 105]:
				line.append("%d m in: %.1f deep" % [d, _deep(edge_at - _out * d)])
			print("EDGEDOCK the docks' quay at x 0: %s" % ", ".join(line))
		await _wait(0.5)
		for id: String in [MOTORBOAT, HOUSEBOAT]:
			for who: int in [0, 1, guest]:
				await _meet(kind, edge_at, id, who)
	_leave.rpc_id(guest)
	_end()


## What stands in the way, on every machine.
@rpc("authority", "call_local", "reliable")
func _put_there(kind: String, edge_at: Vector3) -> void:
	for s in _solids:
		s.queue_free()
	_solids.clear()
	var level := float(main.city.water_level)
	if kind == "dock":
		_solid(Vector3(80, 2.6, 4), Transform3D(Basis(), edge_at - _out * (DOCK_IN + 2.0) + Vector3.UP * (level + 0.6 - 1.3)))
	elif kind == "bank":
		var slope := Basis(Vector3.RIGHT, atan(0.2))         # (up towards the shore, which is -z of the south edge)
		_solid(Vector3(80, 0.6, 24), Transform3D(slope, edge_at - _out * LINE_IN + Vector3.UP * level - slope.y * 0.3))


func _solid(size: Vector3, at: Transform3D) -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var x := BoxShape3D.new()
	x.size = size
	c.shape = x
	b.add_child(c)
	main.world.add_child(b)
	b.global_transform = at
	_solids.append(b)


func _meet(kind: String, edge_at: Vector3, id: String, who: int) -> void:
	_n += 1
	if not _only.is_empty() and not _only.has(_n):
		return
	for p in [1, guest]:
		if main.combat._dead.has(p):
			main.combat._dead[p] = 0.0
			main.combat._asked[p] = true
			await _until(func(): return not main.combat._dead.has(p), 6.0)
		main.combat.heal(p)
	var side := _out.cross(Vector3.UP)
	var inside := 10.0 if who == 0 else 21.0
	var at := edge_at - _out * inside + Vector3.UP * (_level + float(_rest.get(id, 0.1)))
	me.teleport(at + side * 14.0 + Vector3.UP)
	_come.rpc_id(guest, at + side * 18.0 + Vector3.UP)
	await _wait(2.0)
	# Somebody on the dock, in the middle of it: the guest, unless they have the wheel. The other one, if idle, off to the side in the water.
	var stander := 0
	var post := edge_at - _out * (DOCK_IN + 2.0) + Vector3.UP * (_level + 0.65)
	if kind == "dock":
		stander = 1 if who != 1 else guest
		if stander == 1:
			me.teleport(post)
		else:
			_come.rpc_id(guest, post)
	var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis.looking_at(-_out, Vector3.UP), at), "transient": true})
	await get_tree().physics_frame
	var near := at + side * 3.0 + Vector3.UP
	if who == 1:
		me.teleport(near)
		await _wait(0.3)
		me.pending_vehicle = v
		v.rpc_id(1, "request_enter")
		await _until(func(): return me.vehicle == v, 5.0)
	elif who != 0:
		_get_in.rpc_id(who, String(v.name), near, "wheel")
		await _until(func(): return v.driver_id == who, 10.0)
	await _wait(0.8)
	var began: bool = who == 0 or v.driver_id == who
	var people: Array = [who] if who != 0 else []
	if stander != 0:
		people.append(stander)
	var had := {}
	var least := {}
	for p in people:
		had[p] = float(main.combat.health_of(p))
		least[p] = had[p]
	var sp: Node3D = main.players.get_node(str(stander)) if stander != 0 else null
	var stood: Vector3 = sp.global_position if sp != null else Vector3.ZERO
	var on_it: bool = sp == null or stood.distance_to(post) < 0.5
	var slid := 0.0
	var fell := false
	var had_v: float = v.health
	_begin(v)
	_steer(who, 1.0, 0.0, false)
	var path := str(v.get_path())
	var half: float = v.body_size.z * 0.5
	var t := 0.0
	var holds := 0
	var was := false
	var since := -1.0
	var held_for := 0.0
	var deepest := -INF           # how far its nearer end has gone past the dock's face
	var middle := -INF            # how far in its middle has been
	var last := 0.0
	while t < 60.0 and is_instance_valid(v):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if not is_instance_valid(v):
			break
		var now: bool = per.held.has(path)
		if now and not was:
			holds += 1
			since = -1.0
			_steer(who, 0.0, 0.0, false)               # (hands off: what it does now is the beam's)
		elif was and not now:
			since = 0.0
		was = now
		held_for += 1.0 / 60.0 if now else 0.0
		var ahead: float = absf(v.global_basis.z.dot(_out)) * half + absf(v.global_basis.x.dot(_out)) * v.body_size.x * 0.5
		var in_now: float = per.edge_dist(v.global_position)
		deepest = maxf(deepest, in_now + ahead - DOCK_IN)
		middle = maxf(middle, in_now)
		if now:
			last = (v.linear_velocity * Vector3(1, 0, 1)).length()
		for p in people:
			least[p] = minf(least[p], main.combat.health_of(p))
		if sp != null:
			slid = maxf(slid, sp.global_position.distance_to(stood))
			fell = fell or str(sp.stance) == "bail"
		if since >= 0.0:
			since += 1.0 / 60.0
			if since > 6.0:
				break
	_steer(who, 0.0, 0.0, false)
	var what := "%s, %s, %s" % [{"dock": "a dock across the way home", "bank": "a bank across the way home", "quay": "the real quay of the docks"}[kind], id.get_slice(":", 1),
		{0: "empty", 1: "the host at the wheel"}.get(who, "the guest at the wheel")]
	if not is_instance_valid(v):
		_say(false, "D%d %s: the boat is there to the end (gone after %.1f s)" % [_n, what, t])
		return
	var r := _rec
	_watch = null
	var gap := str(GAPS.get(_n, ""))
	var ok: bool = began and on_it and holds == 1 and since >= 0.0 and r["lean"] <= LEAN and (who == 0 or v.driver_id == who)
	var known: bool = r["rise"] <= UP             # what the gap is about, and nothing but that
	if gap != "bank":
		ok = ok and known
		known = true
	for p in people:
		if gap == "hit" and p == stander:
			known = known and least[p] >= had[p]
		else:
			ok = ok and least[p] >= had[p]
	if gap == "hit":
		known = known and slid < 0.5 and not fell
	else:
		ok = ok and slid < 0.5 and not fell
	var how := ""
	if kind == "dock":
		ok = ok and deepest <= THROUGH and deepest > -3.0
		how = "its end got %.2f m past the dock's face (%.1f)" % [deepest, THROUGH]
	elif kind == "bank":
		if gap == "bank":
			known = known and middle <= LINE_IN
		else:
			ok = ok and middle <= LINE_IN
		how = "its middle came %.1f m short of the water's line on the bank" % (LINE_IN - middle)
	else:
		ok = ok and middle + half < 97.0
		how = "it kept %.1f m from the quay" % (100.0 - middle - half)
	var line := "D%d %s: held %d times, for %.1f s, let go %s; %s; rose %.2f m at most (%.1f), leaned %.0f degrees at most, %.2f m/s when let go; health %s of %s at the least, the boat's %.0f of %.0f%s" % [
		_n, what, holds, held_for, "and left alone" if since >= 0.0 else "NEVER", how, r["rise"], UP, r["lean"], last, least.values(), had.values(), v.health, had_v,
		"" if sp == null else "; the %s on the dock (%s) moved %.2f m, thrown down %s" % ["host" if stander == 1 else "guest", on_it, slid, fell]]
	if gap == "" or not ok:
		_say(ok, line)
	elif known:
		_say(false, line + "; THE KNOWN GAP IS CLOSED: take D%d out of GAPS" % _n)
	else:
		_gaps.append("D%d" % _n)
		print("EDGEDOCK KNOWN GAP, not passed: ", line)
	if _log:
		print("\n".join(r["log"]))
	if me.vehicle == v:
		me._use()
	_ashore.rpc_id(guest)
	me.teleport(at + side * 20.0 + Vector3.UP)
	await _wait(0.6)
	if is_instance_valid(v):
		v.queue_free()
	await _wait(0.3)


func _say(ok: bool, what: String) -> void:
	print("EDGEDOCK %s%s" % ["ok: " if ok else "FAIL: ", what])
	if not ok:
		fails += 1


func _end() -> void:
	print("EDGEDOCK: %s%s%s" % ["PASS" if fails == 0 else "FAIL (%d)" % fails, "" if _gaps.is_empty() else "; KNOWN GAP, not passed: " + ", ".join(_gaps),
		"" if _only.is_empty() else "; only the drives asked for"])
	await _wait(0.5)
	main.quit_quietly(0 if fails == 0 else 1)
