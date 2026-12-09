extends Node
## Check: Megacorp's line, employees only (item 355; core/staff_line.gd). The host alone, on the
## region (where Megacorp's lines are):
##     -- --host --staffline --map=base:region --port=24611
## Verdicts:
##   uniform   for each staff line, a train's worth of cars made and peopled as in play
##             (core/trains.gd _make_car, _make_riders) at a shift hour (08:30): everyone aboard is
##             of the line's uniform kind, and there are some; at 13:00 (no shift) the line's
##             off_shift_each_car a car; a line anyone rides keeps its aboard.kind at 08:30
##   pass      a player with a pass stood on a staff station's platform for the warning and 3 s
##             more: never warned, nothing reported
##   no pass   the same player, the pass taken away, on the same platform: warned once, the line's
##             security sent, and the trespass reported (the event raised, the player wanted)
##   getting   one of the uniform kind knocked down beside a player with no pass gives theirs up;
##             a crooked one talked to sells one; one who is not crooked refuses
## Made faults: --staffline-break=kind (uniform FAILS), =pass ("pass" FAILS), =line ("no pass"
## FAILS). Ends with STAFFLINE: PASS or STAFFLINE: FAIL.

const AT := Vector3(-600.0, 520.0, -600.0)     # where the cars are made: high over the region, away from its rides
const N := 901

var main: Node
var trains: Node
var staff: Node
var me: Node3D
var home: Vector3              # where the player began: in the street, out of every station
var failed: Array = []


func run(m: Node) -> void:
	main = m
	trains = main.trains
	staff = main.staff_line
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	me = main.local_player()
	home = me.global_position
	await _until(func(): return not trains.circuits.is_empty(), 60.0)
	await get_tree().create_timer(3.0).timeout
	var staff_lines: Array = []
	for line: String in trains.lines.list:
		if not staff.conf_of(trains.lines.list[line]["form"]).is_empty():
			staff_lines.append(line)
	print("STAFFLINE: staff lines %s, running %s" % [staff_lines, trains.circuits.keys()])
	if staff_lines.is_empty():
		_check("uniform", false, "no staff line on this map")
		_end()
		return
	await _uniform(staff_lines)
	await _line(staff_lines)
	await _getting(staff_lines)
	_end()


# --- uniform ---

func _uniform(staff_lines: Array) -> void:
	var li := 0
	var plain := ""
	for line: String in trains.circuits:
		if not staff_lines.has(line) and plain == "":
			plain = line
	for line: String in staff_lines + ([plain] if plain != "" else []):
		if not trains.circuits.has(line):
			_check("uniform", false, "%s does not run" % line)
			continue
		var form: Dictionary = trains.lines.list[line]["form"]
		var cfg: Dictionary = staff.conf_of(form)
		var ab: Dictionary = form.get("aboard", {})
		for hour in ([8.5, 13.0] if not cfg.is_empty() else [8.5]):
			li += 1
			var riders := await _people(line, hour, li)
			var kinds := {}
			for r in riders:
				kinds[str(r.get("def_id"))] = int(kinds.get(str(r.get("def_id")), 0)) + 1
			if cfg.is_empty():
				var want := str(ab.get("kind", "base:pedestrian"))
				_check("uniform", riders.size() > 0 and kinds.keys() == [want], "%s (anyone rides) at %.1f: %d aboard, kinds %s (want %s)" % [line, hour, riders.size(), kinds, want])
			elif hour == 8.5:
				var want := str(cfg["uniform"])
				_check("uniform", riders.size() > 0 and kinds.keys() == [want], "%s at %.1f (a shift): %d aboard, kinds %s (want only %s)" % [line, hour, riders.size(), kinds, want])
			else:
				var cars := int(trains.circuits[line]["cars"])
				var want_n := int(cfg.get("off_shift_each_car", 0)) * cars
				var only := kinds.is_empty() or kinds.keys() == [str(cfg["uniform"])]
				_check("uniform", riders.size() <= want_n and only, "%s at %.1f (no shift): %d aboard (at most %d), kinds %s" % [line, hour, riders.size(), want_n, kinds])
	staff.hour_override = -1.0


func _people(line: String, hour: float, li: int) -> Array:
	staff.hour_override = hour
	var c: Dictionary = trains.circuits[line]
	var car: Dictionary = c["car"]
	var bodies: Array = []
	for k in int(c["cars"]):
		var body: AnimatableBody3D = trains._make_car(car, false, false)
		body.name = "Train_%s_%d_%d" % [line, N + li, k]
		trains.add_child(body)
		body.global_transform = Transform3D(Basis(), AT + Vector3(li * 40.0, 0.0, k * (float(car["length"]) + 4.0)))
		bodies.append(body)
	var riders: Array = trains._make_riders(line, N + li, bodies)
	await get_tree().physics_frame
	var out: Array = riders.filter(func(r): return is_instance_valid(r))
	var kinds: Array = out.map(func(r): return str(r.get("def_id")))
	for r in out:
		r.queue_free()
	for b in bodies:
		b.queue_free()
	await get_tree().physics_frame
	return kinds.map(func(k): return {"def_id": k})


# --- pass / no pass ---

func _line(staff_lines: Array) -> void:
	var h := {}
	for hh: Dictionary in trains.lines.halls:
		if staff_lines.has(str(hh["line"])):
			h = hh
			break
	if h.is_empty():
		_check("pass", false, "no hall of a staff line")
		_check("no pass", false, "no hall of a staff line")
		return
	var xf: Transform3D = h["xf"]
	var spot := xf * Vector3(6.0, 1.05, 0.0)
	var peer := int(me.get("peer_id"))
	var cfg: Dictionary = staff._cfg(str(h["line"]))
	var warn := float(cfg.get("security", {}).get("warn", 8.0))
	var cops: Node = Hooks.get_node_or_null("base_police")
	# with a pass
	staff.give_pass(peer)
	_put(spot)
	await _wait(3.0)
	var w0: int = staff.stats["warned"]
	var r0: int = staff.stats["reported"]
	_put(spot)
	var past0: String = staff.past_line(me)
	await _wait(warn + 3.0)
	var past1: String = staff.past_line(me)
	_check("pass", past0 != "" and past1 != "" and staff.stats["warned"] == w0 and staff.stats["reported"] == r0 and staff.passes.has(peer),
		"with a pass on %s's platform at %s for %.0f s (past the line: '%s', then '%s'): warned %d, reported %d" % [h["station"], str(spot.snapped(Vector3.ONE * 0.1)), warn + 3.0, past0, past1, staff.stats["warned"] - w0, staff.stats["reported"] - r0])
	# without one
	staff.passes.erase(peer)
	var g0: int = staff.stats["guards"]
	_put(spot)
	await _wait(warn + 3.0)
	var past2: String = staff.past_line(me)
	var level := int(cops.level_of(peer)) if cops != null else -1
	_check("no pass", past2 != "" and staff.stats["warned"] - w0 == 1 and staff.stats["reported"] - r0 >= 1 and staff.stats["guards"] - g0 >= 1 and level >= 1,
		"without a pass on the same platform for %.0f s (past the line: '%s'): warned %d, security sent %d, reported %d, wanted level %d" % [warn + 3.0, past2, staff.stats["warned"] - w0, staff.stats["guards"] - g0, staff.stats["reported"] - r0, level])
	# out again: the case closed
	_put(home)
	await _wait(2.0)
	_check("no pass", not staff._cases.has(peer), "out of the station again: the case %s" % ("closed" if not staff._cases.has(peer) else "still open"))


# --- getting one ---

func _getting(staff_lines: Array) -> void:
	var cfg: Dictionary = staff._cfg(str(staff_lines[0]))
	var peer := int(me.get("peer_id"))
	staff.passes.erase(peer)
	var at := me.global_position
	var down: Node3D = main.spawn_entity({"id": str(cfg["uniform"]), "xform": Transform3D(Basis(), at + Vector3(1.0, 0.0, 0.0)), "path": [], "transient": true})
	var t0: int = staff.stats["taken"]
	if down != null:
		down.set("knocked", 4.0)
		down.global_position = me.global_position + Vector3(1.0, 0.0, 0.0)
	await _wait(1.0)
	_check("getting", down != null and staff.passes.has(peer) and staff.stats["taken"] == t0 + 1, "one of the uniform kind knocked down 1 m off: pass %s, taken %d" % [staff.passes.has(peer), staff.stats["taken"] - t0])
	if is_instance_valid(down):
		down.queue_free()
	# crooked or not: the share of 2,000 numbers, and one of each talked to
	var share := float(cfg.get("pass", {}).get("crooked", 0.15))
	var crooked := -1
	var honest := -1
	var n := 0
	for who in 2000:
		if staff.is_crooked(who, share):
			n += 1
			if crooked < 0:
				crooked = who
		elif honest < 0:
			honest = who
	_check("getting", absf(n / 2000.0 - share) < 0.03, "crooked: %d of 2000 (%.3f, the share %.2f)" % [n, n / 2000.0, share])
	for which in [honest, crooked]:
		staff.passes.erase(peer)
		var p: Node3D = main.spawn_entity({"id": str(cfg["uniform"]), "xform": Transform3D(Basis(), me.global_position + Vector3(2.0, 0.0, 0.0)), "path": [], "pick": which, "transient": true})
		var s0: int = staff.stats["sold"]
		var f0: int = staff.stats["refused"]
		Hooks.emit("person_talked", {"entity": p, "peer": peer, "line": "", "declined": false})
		var ok: bool = staff.passes.has(peer) and staff.stats["sold"] == s0 + 1 if which == crooked else not staff.passes.has(peer) and staff.stats["refused"] == f0 + 1
		_check("getting", p != null and ok, "talked to person %d (%s): pass %s, sold %d, refused %d" % [which, "crooked" if which == crooked else "not crooked", staff.passes.has(peer), staff.stats["sold"] - s0, staff.stats["refused"] - f0])
		if is_instance_valid(p):
			p.queue_free()


# --- helpers ---

func _put(at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO
	if me.get("_aboard_state") is Dictionary:
		me._aboard_state.erase("body")


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / float(Engine.physics_ticks_per_second)


func _check(name: String, ok: bool, say: String) -> void:
	print("CHECK %s: %s %s" % ["ok" if ok else "FAIL", name, say])
	if not ok and not failed.has(name):
		failed.append(name)


func _end() -> void:
	print("STAFFLINE: %s" % ("PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed)))
	get_tree().quit()
