extends "res://tools/aboard.gd"
## Check: a teleport or a respawn leaves nobody aboard (item 463; walaby's lag report of 0.614 had
## a player back at the spawn "aboard the ditch_line train, 144.0 km/h"). Both copies run it:
##     host:   -- --host --aboardleave [--port=N] [--aboardleave-break]
##     guest:  -- --join=127.0.0.1 --aboardleave [--port=N]
## On tools/aboard.gd's test car, running round its bend at 22 m/s (79 km/h). It ends with
## ABOARDLEAVE: PASS or FAIL.
##   B0 both players ride the running car: each aboard it, the lag recorder's row "aboard ...".
##   B1 the host teleports itself somewhere whose ground is not built yet (so it waits for it, as
##      a respawn far off does): seen the step it lands and half a second on, it is aboard
##      nothing, the row is not "aboard ...", and the row's speed and the speed kept from the car
##      are a standing one's.
##   B2 the same for the guest, teleported by the host: on its own machine, and on the host (the
##      shared `aboard`).
##   B3 both are put back in the car, aboard again.
##   B4 the host is killed and comes back (base:respawn_on_click off): as B1.
##   B5 the guest is killed and comes back: as B2.
## Made fault: --aboardleave-break (on the host, handed to the guest) leaves core/aboard.gd's
## leave() doing nothing, as before item 463: B1, B2, B4 and B5 must FAIL.

const STANDING_KMH := 7.0

var snaps: Array = []          # (each machine: what its own player was the step it was put far off)
var _was := Vector3.INF
var _gid := 0


func run(m: Node) -> void:
	main = m
	var broken := OS.get_cmdline_user_args().has("--aboardleave-break")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	_course()
	Net.shared_changed.connect(func(key, value):
		if key == "aboard":
			phase = str(value)
		elif key == "aboard_t0":
			t0 = float(value)
		elif key == "aboardleave_break":
			Aboard.break_leave = bool(value))
	if broken and multiplayer.is_server():
		Net.share("aboardleave_break", true)
	if broken or bool(Net.shared.get("aboardleave_break", false)):
		Aboard.break_leave = true
	print("ABOARDLEAVE%s" % (": leave() does nothing on this machine (made fault)" if Aboard.break_leave else ""))
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


## Before the players move, each step: the step its own player is found far from where it was
## (a teleport, a respawn), what it is then.
func _physics_process(delta: float) -> void:
	super(delta)
	if me == null or not is_instance_valid(me):
		return
	if _was != Vector3.INF and me.global_position.distance_to(_was) > 50.0:
		snaps.append(_state("landed"))
	_was = me.global_position


func _process(_delta: float) -> void:
	pass                         # (tools/aboard.gd's lap samples are not wanted here)


## This machine's own player now: aboard what, the recorder's words and speed, the speed kept.
func _state(when: String) -> Dictionary:
	var row: Dictionary = main.lag_recorder._row("slow", 40.0, 25.0)
	return {"when": when, "aboard": str(me.aboard), "in": str(row.get("in")), "kmh": float(row.get("speed_kmh", 0.0)) if str(row.get("speed_kmh")) != "" else 0.0, "side_kmh": Vector3(me.velocity.x, 0, me.velocity.z).length() * 3.6 if me.get("velocity") != null else -1.0,
		"ride_v": Vector3(me._ride_v.x, 0, me._ride_v.z).length(), "held": int(me._held_for_ground)}


func _still(s: Dictionary) -> bool:
	return str(s.get("aboard", "?")) == "" and not str(s.get("in", "aboard")).begins_with("aboard") and float(s.get("side_kmh", -1.0)) >= 0.0 and float(s.get("side_kmh", -1.0)) < STANDING_KMH and float(s.get("ride_v", 99.0)) < 0.5


func _say(list: Array) -> String:
	var out: Array = []
	for s in list:
		out.append("%s: aboard '%s', '%s', %.1f km/h, kept %.1f m/s, held %d" % [s["when"], s["aboard"], s["in"], s["kmh"], s["ride_v"], s["held"]])
	return "; ".join(out) if not out.is_empty() else "none taken"


## Somewhere on the map whose ground is not built yet (as a respawn a long way off), else the spawn.
func _far_spot(peer: int, n: int) -> Vector3:
	var city = main.city
	var home: Vector3 = main.come_back_at(peer, "died")
	for r in range(6, 40, 2):
		for i in 16:
			var a := TAU * (float(i) + 0.37 * float(n)) / 16.0
			var at := home + Vector3(cos(a), 0, sin(a)) * float(r) * 100.0
			if city.in_map(city.cell_of(at)) and not city.solid_at(at):
				var to: Vector3 = main.ground(Vector3(at.x, 0.0, at.z))
				to.y = maxf(to.y, float(city.water_at(at.x, at.z))) + 1.0
				return to
	return home


func _ride() -> bool:
	Net.share("aboard", "place")
	_place(me, HOST_AT, 0.0)
	await _wait(2.5)
	Net.share("aboard", "riding")
	await _wait(0.3)
	return me.aboard == "AboardCar" and gp.aboard == "AboardCar"


func _host() -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:respawn_time", 1.0)
	var waited := 0.0
	while _gid == 0 and waited < 60.0:
		for p in main.players.get_children():
			if p.get("peer_id") != null and int(p.peer_id) != multiplayer.get_unique_id():
				_gid = p.peer_id
		await _wait(0.25)
		waited += 0.25
	if _gid == 0:
		_check(false, "B0 a guest joined (waited %.0f s)" % waited)
		return _end()
	gp = main.players.get_node(str(_gid))
	await _wait(2.0)
	Net.share("aboard_t0", _now() + 2.0)
	var both := await _ride()
	await _wait(RAMP + 1.5)
	var riding := _state("riding")
	_check(both and me.aboard == "AboardCar" and gp.aboard == "AboardCar" and riding["in"].begins_with("aboard") and riding["kmh"] > 60.0,
		"B0 both ride the running car: the host aboard '%s', the guest '%s'; the host's row %s" % [me.aboard, gp.aboard, _say([riding])])

	# Teleported.
	snaps.clear()
	me.teleport.rpc_id(1, _far_spot(1, 0))
	gp.teleport.rpc_id(_gid, _far_spot(_gid, 1))
	await _wait(0.5)
	snaps.append(_state("0.5 s on"))
	_verdict_host("B1 teleported", snaps)
	Net.share("aboard", "report_tp")
	await _guest_verdict("B2 teleported")

	# Back in the car.
	Net.share("aboard", "")
	await _wait(1.0)
	both = await _ride()
	_check(both, "B3 both back in the running car: the host aboard '%s', the guest '%s'" % [me.aboard, gp.aboard])

	# Killed and brought back.
	snaps.clear()
	Net.share("aboard", "die")
	main.combat.damage(me, 1000.0, 0, {"fire": true})
	main.combat.damage(gp, 1000.0, 0, {"fire": true})
	await _until(func(): return main.combat.is_dead(1) and main.combat.is_dead(_gid), 5.0)
	var died: bool = main.combat.is_dead(1) and main.combat.is_dead(_gid)
	await _until(func(): return not main.combat.is_dead(1) and not main.combat.is_dead(_gid) and not me.dead, 10.0)
	await _wait(0.5)
	snaps.append(_state("back 0.5 s"))
	_verdict_host("B4 killed (%s) and back" % ("died" if died else "did not die"), snaps if died else [])
	Net.share("aboard", "report_die")
	await _guest_verdict("B5 killed and back")
	Net.share("aboard", "done")
	await _wait(1.0)
	_end()


func _verdict_host(what: String, list: Array) -> void:
	var ok := list.size() >= 2
	for s in list:
		ok = ok and _still(s)
	_check(ok, "%s, the host on its own machine: %s" % [what, _say(list)])


## The guest's own snapshots, and how the host sees it (the shared `aboard`).
func _guest_verdict(what: String) -> void:
	report = {}
	await _until(func(): return not report.is_empty(), 10.0)
	var list: Array = report.get("snaps", [])
	var ok: bool = list.size() >= 2 and gp.aboard == ""
	for s in list:
		ok = ok and _still(s)
	_check(ok, "%s, the guest on its own machine: %s; on the host it is aboard '%s'" % [what, _say(list), gp.aboard])


func _guest() -> void:
	while phase != "done":
		await _phase("place")
		if phase != "place":
			break
		_place(me, GUEST_AT, 0.0)
		while phase == "place":
			await get_tree().physics_frame
		snaps.clear()             # (being put in the car is a jump too)
		await _until(func(): return phase == "die" or phase == "report_tp", 30.0)
		if phase == "die":
			await _until(func(): return me.dead, 5.0)
			await _until(func(): return not me.dead, 10.0)
			await _phase("report_die")
		else:
			await _phase("report_tp")
		snaps.append(_state("reported"))
		print("ABOARDLEAVE guest: %s" % _say(snaps))
		_report.rpc_id(1, {"snaps": snaps.duplicate(true)})
		await _wait(0.5)
	await _wait(1.0)
	get_tree().quit()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": aboardleave, ", what)


func _end() -> void:
	if checks != 6:
		failed += 1
		print("CHECK FAIL: aboardleave, the host gave %d verdicts, 6 expected (a step did not run)" % checks)
	print("ABOARDLEAVE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit(0 if failed == 0 else 1)
