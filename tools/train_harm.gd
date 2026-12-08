extends Node
## Check: a train hits a person in the real city (item 209; walaby, playing, 2026-12-07 17:50:
## "when they are hit nothing happens"). On the region, the Ditch Line, both copies:
##     -- --host --trainharm --map=base:region --port=24611
##     -- --join=127.0.0.1 --trainharm --map=base:region --port=24611
## Verdicts (the host's):
##   fast      a pedestrian on the rails where a train will pass at speed (15 m/s or more, on an
##             open stretch), made 1.6 s before its front gets there: struck, dead, limp (a
##             ragdoll), thrown 8 m or more, inside 4 s
##   crawl     a pedestrian on the rails just ahead of a train coming into a station at about
##             1 m/s: struck, alive, hurt a little (less than a quarter of their health), and
##             moved off where they stood
##   guest     the guest, standing beside the fast spot, sees that person limp and thrown too
##             (within 1.5 m of where the host has them)
##   stranded  the same at the next train at speed, but the person is a rider left on the rails:
##             their "aboard" names a train car that is not there, and they are frozen, as a car's
##             riders were (core/npc.gd, _ride). Struck, dead, limp, thrown 8 m, aboard no longer.
##             Until item 209 the train's sweep passed anyone naming a car as theirs, so such a
##             person (walaby's groups on the track, item 208) was never hit
## Made fault: --trainharm-break=aboard (core/trains.gd passes riders through, car or no car, as
## before item 209: stranded FAILs).
## Ends with TRAINHARM: PASS or TRAINHARM: FAIL.

const RIDE := "ditch_line"
const VERDICTS := 4

var main: Node
var trains: Node
var failed: Array = []
var said := 0
var guest_info: Dictionary = {}
var _watch_path := ""
var _stand_at := Vector3.INF


func _ready() -> void:
	name = "TrainHarmCheck"       # (the same path on both machines)


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	await _until(func(): return trains.circuits.has(RIDE), 60.0)
	if not trains.circuits.has(RIDE):
		print("TRAINHARM: FAIL (no %s came up)" % RIDE)
		get_tree().quit()
		return
	if OS.get_cmdline_user_args().has("--trainharm-break=aboard"):
		trains.break_aboard = true
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


# --- the host ---

func _host() -> void:
	await _until(func(): return not multiplayer.get_peers().is_empty(), 60.0)
	print("TRAINHARM: the guest %s" % ("is in" if not multiplayer.get_peers().is_empty() else "never came"))
	await _fast("fast")
	await _crawl()
	await _fast("stranded")
	_finish()


## The first moment, from `after` seconds on, that some train's front passes a place at speed on
## an open stretch: [n, the time, the front's metres along, dir, leg, speed], or [].
func _find(after: float, test: Callable) -> Array:
	var c: Dictionary = trains.circuits[RIDE]
	var t0: float = trains.now() + after
	var best: Array = []
	for n in int(c["n"]):
		var t := t0
		while t < t0 + float(c["period"]):
			var at: Dictionary = trains.train_at(RIDE, n, t)
			var dir := signf(float(at["v"]))
			if dir != 0.0:
				var front := float(at["x"]) + dir * float(c["h"])
				if test.call(at, front, t):
					if best.is_empty() or t < float(best[1]):
						best = [n, t, front, dir, str(at["leg"]), absf(float(at["v"]))]
					break
			t += 0.05
	return best


func _right_of(leg: String, x: float) -> Vector3:
	var a: Vector3 = trains.track_point(RIDE, leg, x)
	var b: Vector3 = trains.track_point(RIDE, leg, x + 1.0)
	return (b - a).normalized().cross(Vector3.UP).normalized()


func _fast(what: String) -> void:
	var lines = trains.lines
	var r := _find(12.0, func(at, front, _t): return absf(float(at["v"])) >= 15.0 and lines.lie_at(RIDE, front) == "open" and lines.under_at(trains.track_point(RIDE, at["leg"], front) + Vector3.UP * 1.5).is_empty())
	if r.is_empty():
		_verdict(what, false, "no train passes an open stretch at 15 m/s in a circuit")
		if what == "fast":
			_verdict("guest", false, "nothing to watch")
		return
	var spot_x: float = r[2]
	var spot: Vector3 = trains.track_point(RIDE, r[4], spot_x) + Vector3.UP * 1.0
	var side: Vector3 = spot + _right_of(r[4], spot_x) * 25.0
	var aside: Vector3 = main.ground(Vector3(side.x, 0.0, side.z))
	_stand(main.local_player(), aside + Vector3.UP * 0.5)
	_tell_stand.rpc(aside + _right_of(r[4], spot_x) * 3.0 + Vector3.UP * 0.5)
	await _until(func(): return main.city.ground_ready(spot), 30.0)
	if main.city.ground_ready(aside):
		_stand(main.local_player(), Vector3(aside.x, main.city.stand_on(aside) + 0.3, aside.z))
	await _until(func(): return trains.now() >= float(r[1]) - 1.6, 300.0)
	var me: Node3D = main.local_player()
	print("TRAINHARM: the host stands %.1f m from the spot, at %s; the ground at the spot ready %s" % [me.global_position.distance_to(spot), me.global_position, main.city.ground_ready(spot)])
	var before: Dictionary = trains.meet_stats.duplicate()
	var data := {"id": "base:pedestrian", "xform": Transform3D(Basis(), spot), "path": [spot, spot]}
	if what == "stranded":
		trains.keep_stranded = true        # (item 208: the host takes such a rider away at once; this checks the strike behind that)
		data.merge({"path": [], "aboard": "Train_%s_gone_0" % RIDE, "aboard_at": Vector3.ZERO, "aboard_yaw": 0.0}, true)
	var p: Node3D = main.spawn_entity(data)
	if p == null:
		_verdict(what, false, "no pedestrian could be made")
		if what == "fast":
			_verdict("guest", false, "nothing to watch")
		return
	if what == "stranded":
		p.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		p.freeze = true
	await get_tree().physics_frame
	_watch.rpc(str(p.get_path()))
	var t := 0.0
	var limp_seen := false
	while t < 4.0 and is_instance_valid(p):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		limp_seen = limp_seen or bool(p.get("limp"))
	var ok := is_instance_valid(p)
	var dead: bool = ok and bool(p.get("dead"))
	var limp: bool = ok and bool(p.get("limp"))
	var moved: float = p.global_position.distance_to(spot) if ok else -1.0
	var struck: int = int(trains.meet_stats["struck"]) - int(before["struck"])
	var lost: String = str(p.get("lost")) if ok else ""
	var still_aboard: String = str(p.get("aboard")) if ok else ""
	_verdict(what, dead and limp and moved >= 8.0 and struck >= 1 and still_aboard == "", "train %d at %.1f m/s at %.0f m along (%s), %s made on its rails 1.6 s before its front: struck %d, dead %s, limp %s (seen %s), thrown %.1f m (8), parts lost [%s], health %.0f, aboard \"%s\"" % [
		r[0], r[5], spot_x, r[4], "a rider left there, frozen, their car gone," if what == "stranded" else "a pedestrian", struck, dead, limp, limp_seen, moved, lost, float(p.get("health")) if ok else -1.0, still_aboard])
	if what != "fast":
		if is_instance_valid(p):
			p.queue_free()
		return
	guest_info = {}
	_tell_send.rpc()
	await _until(func(): return not guest_info.is_empty(), 20.0)
	var host_at: Vector3 = p.global_position if ok else Vector3.INF
	if guest_info.is_empty():
		_verdict("guest", false, "the guest sent nothing in time")
	else:
		var gat: Vector3 = guest_info.get("at", Vector3.INF)
		var off := gat.distance_to(host_at) if is_finite(gat.x) and is_finite(host_at.x) else INF
		_verdict("guest", bool(guest_info.get("found")) and bool(guest_info.get("limp")) and off <= 1.5, "the guest found the person %s, limp there %s, %.2f m from where the host has them (1.5)" % [
			guest_info.get("found"), guest_info.get("limp"), off])
	if is_instance_valid(p):
		p.queue_free()


func _crawl() -> void:
	var r := _find(30.0, func(at, _front, t):
		var v := absf(float(at["v"]))
		return v >= 0.9 and v <= 1.1 and _stops_soon(at, t))
	if r.is_empty():
		_verdict("crawl", false, "no train comes into a station at 1 m/s in a circuit")
		return
	var n: int = r[0]
	var spot_x: float = float(r[2]) + float(r[3]) * 0.3
	var spot: Vector3 = trains.track_point(RIDE, r[4], spot_x) + Vector3.UP * 1.0
	# Stand on the platform beside the train's stop (its hall is built only near a player).
	await _until(func(): return trains.now() >= float(r[1]) - 25.0, 300.0)
	var stop: Dictionary = trains.next_stop(RIDE, n)
	if not stop.is_empty():
		var xf: Transform3D = trains.platform_spot(RIDE, stop, 0)
		_stand(main.local_player(), xf.origin + Vector3.UP * 0.3)
	await _until(func(): return trains.now() >= float(r[1]) - 0.35, 300.0)
	var before: Dictionary = trains.meet_stats.duplicate()
	var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot), "path": [spot, spot]})
	if p == null:
		_verdict("crawl", false, "no pedestrian could be made")
		return
	var health0 := float(p.get("health"))
	var t := 0.0
	var hit_v := -1.0
	while t < 3.0 and is_instance_valid(p):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if hit_v < 0.0 and int(trains.meet_stats["struck"]) > int(before["struck"]):
			hit_v = absf(float(trains.train_at(RIDE, n)["v"]))
	var ok := is_instance_valid(p)
	var dead: bool = ok and bool(p.get("dead"))
	var health: float = float(p.get("health")) if ok else -1.0
	var moved: float = p.global_position.distance_to(spot) if ok else -1.0
	var struck: int = int(trains.meet_stats["struck"]) - int(before["struck"])
	_verdict("crawl", ok and not dead and struck >= 1 and health < health0 and health0 - health < health0 * 0.25 and moved >= 0.3, "train %d coming into %s at %.2f m/s, a pedestrian on its rails 0.3 m past its front: struck %d (at %.2f m/s), dead %s, health %.0f of %.0f (it must lose some, under a quarter), moved %.2f m (0.3)" % [
		n, str(stop.get("station", "?")), r[5], struck, hit_v, dead, health, health0, moved])
	if is_instance_valid(p):
		p.queue_free()


## True when the train dwells at a station within 4 s of time t.
func _stops_soon(at: Dictionary, t: float) -> bool:
	var c: Dictionary = trains.circuits[RIDE]
	var segs: Array = c["segs"]
	var i := int(at["seg"])
	var nx: Dictionary = segs[(i + 1) % segs.size()]
	return str(nx["kind"]) == "dwell" and str(nx["station"]) != "" and float(at["v"]) != 0.0 and _braking(at)


func _braking(at: Dictionary) -> bool:
	var c: Dictionary = trains.circuits[RIDE]
	var s: Dictionary = c["segs"][int(at["seg"])]
	return absf(float(at["x"]) - float(s["x1"])) < 3.0


func _finish() -> void:
	if said != VERDICTS:
		failed.append("count")
		print("CHECK FAIL: trainharm: %d verdicts given, %d expected" % [said, VERDICTS])
	print("TRAINHARM: ", "PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed))
	_tell_quit.rpc()
	await _wait(1.0)
	get_tree().quit()


# --- the guest ---

var _send_now := false
var _quit_now := false


@rpc("authority", "call_remote", "reliable")
func _tell_stand(at: Vector3) -> void:
	_stand_at = at
	_stand(main.local_player(), at)


@rpc("authority", "call_remote", "reliable")
func _watch(path: String) -> void:
	_watch_path = path


@rpc("authority", "call_remote", "reliable")
func _tell_send() -> void:
	_send_now = true


@rpc("authority", "call_remote", "reliable")
func _tell_quit() -> void:
	_quit_now = true


func _guest() -> void:
	var t := 0.0
	while not _quit_now and t < 900.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if _send_now:
			_send_now = false
			var p: Node = get_node_or_null(_watch_path) if _watch_path != "" else null
			var info := {"found": p != null, "limp": p != null and bool(p.get("limp")), "at": (p as Node3D).global_position if p != null else Vector3.INF}
			print("TRAINHARM guest: ", info)
			_report.rpc_id(1, info)
	await _wait(0.5)
	get_tree().quit()


@rpc("any_peer", "call_remote", "reliable")
func _report(info: Dictionary) -> void:
	guest_info = info


# --- both ---

func _stand(me: Node3D, at: Vector3) -> void:
	if me == null:
		return
	me.global_position = at
	me.velocity = Vector3.ZERO


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CHECK %s: trainharm %s: %s" % ["ok" if ok else "FAIL", what, text])
