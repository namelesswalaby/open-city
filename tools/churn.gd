extends Node
## Check (pool P46): guests joining and leaving, twenty times in ten minutes. The host starts its own
## guests, one after another and up to AT_ONCE at a time, each a headless copy of this project:
##     -- --host --churn --map=base:region [--port=N] [--churn-joins=20] [--churn-secs=600] [--churn-break=NAME]
## Between joins the host changes the world (the clock on, a midnight now and then, a train made late,
## the cottage's door opened and shut, a shop's lock broken), never while a guest is joining. Each
## guest, once in, sends what it was given and the host compares it with what it holds then:
##   J  the join: the day, the weather's seed, the hour, the trains (who is late, and their clock),
##      the homes and their doors, the broken locks, and the host's body there (the trains' numbers
##      within TRAIN_SLACK: a held train's lateness grows as it waits). On a difference the
##      guest is asked again, up to three times half a second apart: the host holds and lets go its
##      trains on its own, and one view crossed one such change in the first full run.
## Then the guest makes a mess through the requests a guest has (a car and a crate spawned; the car
## driven or the crate carried; every third one stood in a train's doorway with the train held by it)
## and leaves: by closing its link ("clean"), by being killed ("kill": the host only finds out when
## the link times out), or clean from the doorway ("door"). The host then asks:
##   L  the leaver left nothing behind: no body, no car still driven by it, no seat, no crate held,
##      no train held by its doorway, no mark (world_save), no list of its spawned things.
## and at the end, over every leaver:
##   M  memory flat: the nodes outside the city's squares (World), and how many squares are built (the
##      rest, nodes in all, objects, resources and static memory, said: the city's own world changes and
##      core/baked.gd's caches of every place seen move them, guests or none; item 207), read whenever the host is alone again
##      (every guest gone for SETTLE s; each leaver's car and crate put away by the check), fitted to a
##      line against the number of leavers from half the guests gone on (the warm-up before); the growth a leaver under M_NODES nodes
##      and M_SQUARES squares. At least three such readings, or it fails (so ten guests or more:
##      six give two) (before every second
##      guest the host waits to be alone and read, so that even a short run has them).
##   S  no stall: the host's longest frame within NEAR_S of meeting or losing a guest under STALL_MS
##      (the other long frames are printed: a guest's own copy loading on the same machine is not the game).
##   K  no value keyed by a gone guest's peer id left in any script's dictionary under the game (a scan
##      of every node's script variables, and Net's and Hooks' own).
## Breaks (each must FAIL): --churn-break=left (the host's leaver cleanup skipped: L fails),
## --churn-break=share (a joiner is sent nothing shared: J fails), --churn-break=keep (the leaver's body
## kept: L and M fail).
## --churn-control: the same host, world changes and memory readings with no guest (what time alone adds).
## Prints CHURN JOIN/LEFT/MEM lines, then CHURN: PASS or FAIL.

const HoursKeeper := preload("res://core/hours_keeper.gd")
const Vehicle := preload("res://core/vehicle.gd")
const Prop := preload("res://core/prop.gd")
const DoorMark := preload("res://core/homes/door.gd")
const PID := "cottage_spawn"
const CAR := "base:sedan"
const CRATE := "base:crate"
const SHARED_KEYS := ["day", "seed", "trains", "homes", "home_doors", HoursKeeper.BROKEN]
const LEAVES := ["clean", "kill", "door"]
const AT_ONCE := 3
const STALL_MS := 250.0
const M_NODES := 10.0                 # nodes outside the city's squares (World) (half a body: a leaked player is about 19 nodes; one stray body between readings is 19 over four or five)
const M_SQUARES := 0.5                # built squares when alone (a guest's blocks never taken down would add one or more a leaver)
const NEAR_S := 1.0                   # S judges the frames within this of the host meeting or losing a guest

var main: Node
var joins := 20
var secs := 600.0
var brk := ""
var control := false                  # --churn-control: the same host, world changes and readings, and no guest (what time alone adds)
var port := 0
var failed := 0
var checks := 0
var t0 := 0
var started := 0
var finished := 0
var joining := 0                      # guests started that have not yet said what they were given
var changing := false                 # the host is changing the world (no guest is let in meanwhile)
var by_n: Dictionary = {}             # n -> {pid, peer, slot}
var peer_n: Dictionary = {}           # peer -> n
var said: Dictionary = {}             # "n/step" -> report
var left_at: Dictionary = {}          # peer -> ticks ms when the host saw it go
var gone: Array = []
var slots: Array = []                 # bake slots in use
var _last_keys := {}
var samples: Array = []               # [leavers, nodes, objects, resources, static MB, nodes outside the built squares, built squares]
var joined_secs: Array = []
var gone_secs: Dictionary = {"clean": [], "kill": [], "door": []}
var line := ""
var lock_key := ""
var _frame_max := 0.0
var _frames: Array = []               # the longest frames: [ms, s since t0]
var _events: Array = []               # s since t0 when the host met or lost a guest
var _last_us := 0
var _counting := false


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	if _last_us > 0 and _counting:
		var ms := float(now - _last_us) / 1000.0
		if ms > 100.0:
			_frames.append([snappedf(ms, 1.0), snappedf((Time.get_ticks_msec() - t0) / 1000.0, 0.1)])
		_frame_max = maxf(_frame_max, ms)
	_last_us = now


func run(m: Node) -> void:
	main = m
	name = "ChurnCheck"                  # (the same path on every machine: the guests answer to it)
	port = Net.PORT
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--churn-joins="):
			joins = maxi(1, int(arg.get_slice("=", 1)))
		elif arg.begins_with("--churn-secs="):
			secs = maxf(30.0, float(arg.get_slice("=", 1)))
		elif arg == "--churn-control":
			control = true
		elif arg.begins_with("--churn-break="):
			brk = arg.get_slice("=", 1)
		elif arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
	if not multiplayer.is_server():
		await _guest()
		return
	var limit := secs + 300.0
	get_tree().create_timer(limit + 20.0).timeout.connect(get_tree().quit.bind(2))
	get_tree().create_timer(limit).timeout.connect(func():
		print("CHECK FAIL: churn, out of time (%d of %d guests done)" % [finished, joins])
		failed += 1
		_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:fall_harm", false)
	if brk in ["left", "share", "keep"]:
		Net.troll_hole = brk
	multiplayer.peer_disconnected.connect(_on_left)
	multiplayer.peer_connected.connect(func(_id): _events.append(_elapsed()))
	await _set_world()
	await _quiet()
	_sample(0)
	t0 = Time.get_ticks_msec()
	_counting = true
	var gap := secs / float(joins)
	_world_changer()
	_sampler()
	while control and finished < joins:      # (no guests: a reading every gap, as though one had left)
		await _wait(gap)
		gone.append(-1 - finished)
		finished += 1
	while finished < joins:
		var due := t0 + int(started * gap * 1000.0)
		# Before every second guest a lull: every guest gone and memory read alone (M needs at least three
		# such readings, and a short run full of overlapping guests would give it none).
		var lull: bool = started > 0 and started % 2 == 0 and not (by_n.is_empty() and int(samples[-1][0]) == gone.size())
		if started < joins and Time.get_ticks_msec() >= due and by_n.size() < AT_ONCE and not changing and not lull:
			_one_guest(started)
			started += 1
		await _wait(0.25)
	_end()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": churn, ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


static func _same(x, y) -> bool:
	return JSON.stringify(JSON.parse_string(JSON.stringify(x))) == JSON.stringify(JSON.parse_string(JSON.stringify(y)))


func _elapsed() -> float:
	return (Time.get_ticks_msec() - t0) / 1000.0


# --- the host's world ---

func _set_world() -> void:
	main.begin_clock()
	var homes: Node = main.homes
	var me: Node3D = main.local_player()
	if homes != null and homes.places.has(PID):
		var door: Node3D = homes.mark_of(PID, DoorMark)
		if door != null:
			me.global_position = door.global_position + Vector3(0, 0.3, 0)
			for i in 5:
				await get_tree().physics_frame
			print("CHURN the host takes the cottage: '%s'" % homes.try_take(1, PID))
	var hk: Node = main.hours_keeper
	var shops: Array = []
	var cs: float = main.city.cell_size
	var ks: Array = main.city.cells.keys()
	ks.sort()
	for k: Vector2i in ks:
		var cell = main.city.cells[k]
		var block_id := str(cell.get("block_id", ""))
		if hk.places.has(block_id):
			for b in cell["block"].get("buildings", []):
				var p: Array = b.get("pos", [0, 0, 0])
				shops.append(Vector3(k.x * cs + float(p[0]), 0.0, k.y * cs + float(p[2])))
				break
		if shops.size() >= 3:
			break
	if not shops.is_empty():
		hk._stand(shops)
	for key in hk.doors:
		lock_key = key
		break
	var names: Array = main.trains.circuits.keys()
	names.sort()
	line = names[0] if not names.is_empty() else ""
	print("CHURN world: line '%s', a lock '%s', homes %s" % [line, lock_key, homes != null and homes.places.has(PID)])


## The host's own start (the streets' bake written, blocks built) is not the guests' doing: two seconds
## with no frame past 100 ms, or 40 s at most.
func _quiet() -> void:
	var t := 0.0
	var calm := 0.0
	while calm < 2.0 and t < 40.0:
		_frame_max = 0.0
		_last_us = 0
		_counting = true
		await _wait(0.25)
		t += 0.25
		calm = calm + 0.25 if _frame_max < 100.0 else 0.0
	_counting = false
	_frame_max = 0.0
	print("CHURN quiet after %.1f s" % t)


## Every 12 s or so, while no guest is joining: the world moves on in a way a joiner must be told.
func _world_changer() -> void:
	var step := 0
	while finished < joins:
		await _wait(randf_range(9.0, 15.0))
		while joining > 0 and finished < joins:
			await _wait(0.25)
		if finished >= joins:
			return
		changing = true
		print("CHURN world change %d (%s) at %.1f s" % [step, ["the clock on", "a train late", "the cottage's door", "a lock broken" if lock_key != "" and not main.hours_keeper.is_broken(lock_key) else "the clock on 10 to 20 h"][step % 4], _elapsed()])
		var stalls := main.get_node_or_null("Stalls")
		if stalls != null:
			stalls.note("churn world change %d" % (step % 4))
		match step % 4:
			0:
				main.clock_on(randf_range(2.0, 9.0))     # (a midnight now and then: the day moves on)
			1:
				if line != "":
					main.trains.set_late(line, randi() % int(main.trains.circuits[line]["n"]), snappedf(randf_range(1.0, 30.0), 0.5))
			2:
				if main.homes != null and main.homes.places.has(PID):
					var why: String = main.homes.try_door(1, PID, (step / 4) % 2 == 0)
					if why != "":
						print("CHURN the cottage's door: '%s'" % why)
			3:
				if lock_key != "" and not main.hours_keeper.is_broken(lock_key):
					main.hours_keeper.break_lock(lock_key, 1)
				else:
					main.clock_on(randf_range(10.0, 20.0))
		step += 1
		await _wait(0.5)
		changing = false


func _world_now() -> Dictionary:
	var w := {}
	for k in SHARED_KEYS:
		w[k] = Net.shared.get(k)
	w["hour"] = float(Rules.get_value("base:time_of_day", -1.0))
	w["trains_now"] = main.trains.now()
	return w


# --- one guest, from start to gone ---

func _free_slot() -> int:
	var s := 0
	while s in slots:
		s += 1
	slots.append(s)
	return s


func _one_guest(n: int) -> void:
	joining += 1
	var leave: String = LEAVES[n % LEAVES.size()]
	var slot := _free_slot()
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), "--"])
	args.append_array(["--join=127.0.0.1", "--port=%d" % port, "--churn", "--churn-n=%d" % n,
		"--player-secret=churn-%d-%d" % [port, n], "--bake=off"])
	var pid := OS.create_process(OS.get_executable_path(), args)
	by_n[n] = {"pid": pid, "peer": 0, "slot": slot}
	var asked := Time.get_ticks_msec()
	print("CHURN guest %d started (process %d, leaves %s) at %.1f s" % [n, pid, leave, _elapsed()])
	var view: Dictionary = await _await_said(n, "view", 180.0)
	joining -= 1
	var peer := int(by_n[n]["peer"])
	if view.is_empty() or peer == 0:
		_check(false, "J%d guest %d never said what it was given (peer %d)" % [n, n, peer])
		_kill(n)
		await _finish(n, slot)
		return
	_note("churn: guest %d in" % n)
	var secs_in := (Time.get_ticks_msec() - asked) / 1000.0
	joined_secs.append(secs_in)
	var tries := 1
	while not _join_off(view).is_empty() and tries < 3:
		said.erase("%d/view" % n)
		await _wait(0.5)
		guest_step.rpc_id(peer, "view", {})
		var again: Dictionary = await _await_said(n, "view", 5.0)
		if again.is_empty():
			break
		view = again
		tries += 1
	_judge_join(n, peer, view, secs_in, tries)
	await _wait(randf_range(1.0, 4.0))
	var staged := await _mess(n, peer, leave)
	if leave != "door":
		await _wait(randf_range(2.0, 10.0))
	var bye := Time.get_ticks_msec()
	if leave == "kill":
		_kill(n)
	else:
		guest_step.rpc_id(peer, "leave", {})
	var waited := 0.0
	while not left_at.has(peer) and waited < 90.0:
		await _wait(0.1)
		waited += 0.1
	var took := (int(left_at.get(peer, Time.get_ticks_msec())) - bye) / 1000.0
	if left_at.has(peer):
		gone_secs[leave].append(snappedf(took, 0.1))
	await _wait(1.5)
	await _judge_left(n, peer, leave, staged, took)
	_put_away(peer)
	await _wait(1.0)
	await _finish(n, slot)


func _finish(n: int, slot: int) -> void:
	var pid := int(by_n[n]["pid"])
	var t := 0.0
	while pid > 0 and not by_n[n].get("killed", false) and OS.is_process_running(pid) and t < 20.0:
		await _wait(0.25)
		t += 0.25
	_kill(n)
	slots.erase(slot)
	by_n.erase(n)
	finished += 1


func _kill(n: int) -> void:
	var pid := int(by_n.get(n, {}).get("pid", 0))
	if pid > 0 and not by_n[n].get("killed", false) and OS.is_process_running(pid):
		by_n[n]["killed"] = true
		OS.kill(pid)


func _await_said(n: int, step: String, limit: float) -> Dictionary:
	var key := "%d/%s" % [n, step]
	var t := 0.0
	while not said.has(key) and t < limit:
		await _wait(0.1)
		t += 0.1
	return said.get(key, {})


## What differs between a guest's view and the host's world now ([] when nothing).
func _join_off(v: Dictionary) -> Array:
	var w := _world_now()
	var off: Array = []
	for k in SHARED_KEYS:
		var same: bool = _same_trains(v.get(k), w[k]) if k == "trains" else _same(v.get(k), w[k])
		if not same:
			off.append("%s: %s" % [k, _diff(v.get(k), w[k])])
	if absf(float(v.get("hour", -9.0)) - float(w["hour"])) > 0.01:
		off.append("hour %.3f, the host's %.3f" % [float(v.get("hour", -9.0)), float(w["hour"])])
	var dt := absf(float(v.get("trains_now", -1.0e6)) - float(w["trains_now"]))
	if dt > 1.0:
		off.append("trains' clock %.1f s off" % dt)
	if not bool(v.get("host_seen", false)):
		off.append("no host's body")
	return off


## The trains' table, {line: [[late, held since], ...]}: the same lines and trains, each number within
## TRAIN_SLACK. A held train's lateness grows while it is held, so the guest's copy can be a step behind
## the host's (full run 2: 14.645 s against 14.693 s, at each of three asks); a hold's start or end is
## not within it.
const TRAIN_SLACK := 0.5

static func _same_trains(g, h) -> bool:
	if not (g is Dictionary and h is Dictionary) or g.size() != h.size():
		return _same(g, h)
	for line in h:
		var a = g.get(line)
		var b = h[line]
		if not (a is Array and b is Array) or a.size() != b.size():
			return false
		for i in b.size():
			if not (a[i] is Array and b[i] is Array) or a[i].size() != b[i].size():
				return false
			for j in b[i].size():
				if absf(float(a[i][j]) - float(b[i][j])) > TRAIN_SLACK:
					return false
	return true


## Where two values differ, as short as it can be said: the keys or places that differ, guest's then host's.
func _diff(g, h) -> String:
	if g is Dictionary and h is Dictionary:
		var parts: Array = []
		for k in h:
			if not _same(g.get(k), h[k]):
				parts.append("%s %s" % [k, _diff(g.get(k), h[k])])
		for k in g:
			if not h.has(k):
				parts.append("%s only on the guest" % k)
		return "{" + ", ".join(parts.slice(0, 4)) + "}"
	if g is Array and h is Array and g.size() == h.size():
		var parts: Array = []
		for i in h.size():
			if not _same(g[i], h[i]):
				parts.append("[%d] %s" % [i, _diff(g[i], h[i])])
		return ", ".join(parts.slice(0, 4))
	return "%s, the host's %s" % [str(g).left(60), str(h).left(60)]


func _judge_join(n: int, peer: int, v: Dictionary, secs_in: float, tries: int) -> void:
	var w := _world_now()
	var off := _join_off(v)
	var dt := absf(float(v.get("trains_now", -1.0e6)) - float(w["trains_now"]))
	print("CHURN JOIN %d peer %d in %.1f s: day %s, hour %.2f, trains' clock %.2f s off, %d keys compared, asked %d time(s)" % [n, peer, secs_in, w["day"], float(w["hour"]), dt, SHARED_KEYS.size(), tries])
	_check(off.is_empty(), "J%d guest %d was given the world as it is: %s" % [n, n, "all the same" if off.is_empty() else "; ".join(off)])


## The guest's mess, through the requests a guest has. Returns what was staged.
func _mess(n: int, peer: int, leave: String) -> Dictionary:
	var body: Node3D = main.players.get_node_or_null(str(peer))
	var s: Array = main.map.get("spawn", [0, 1, 6])
	if body != null:            # (each to a place of its own, so that two guests' cars are not spawned in one another)
		body.teleport.rpc_id(peer, main.ground(Vector3(float(s[0]) + 10.0 * (n % 5) - 20.0, float(s[1]), float(s[2]) - 14.0)) + Vector3.UP)
		await _wait(1.0)
	var before: Array = main.spawned_by.get(peer, []).duplicate()
	guest_step.rpc_id(peer, "spawn", {})
	var t := 0.0
	var car: Node = null
	var crate: Node = null
	while (car == null or crate == null) and t < 10.0:
		await _wait(0.2)
		t += 0.2
		for e in main.spawned_by.get(peer, []):
			if is_instance_valid(e) and not e in before:
				if e is Vehicle:
					car = e
				elif e is Prop:
					crate = e
	var staged := {"car": car, "crate": crate, "drive": n % 2 == 0, "train": "", "made": car != null and crate != null,
		"names": [str(car.name) if car != null else "", str(crate.name) if crate != null else ""]}
	if car == null or crate == null:
		print("CHURN guest %d: spawned car %s, crate %s" % [n, car != null, crate != null])
		return staged
	guest_step.rpc_id(peer, "take", {"car": str(car.name), "crate": str(crate.name), "drive": staged["drive"]})
	t = 0.0
	while t < 5.0 and not (int(car.driver_id) == peer if staged["drive"] else int(crate.holder) == peer):
		await _wait(0.1)
		t += 0.1
	var took_it: bool = int(car.driver_id) == peer if staged["drive"] else int(crate.holder) == peer
	staged["made"] = took_it
	print("CHURN guest %d: %s (car driver %d, crate holder %d)" % [n, "drives its car" if staged["drive"] else "carries its crate", int(car.driver_id), int(crate.holder)])
	if leave == "door":
		staged["train"] = await _stand_in_door(n, peer)
	return staged


## A train stopped at a station; the guest's body put in its first doorway and the train held by it.
func _stand_in_door(n: int, peer: int) -> String:
	if line == "":
		return ""
	var tr: Node = main.trains
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null:
		return ""
	var c: Dictionary = tr.circuits[line]
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var home := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var t := 0.0
	while t < 60.0:
		var ks: Array = range(int(c["n"]))       # (the nearest to the spawn first: the far ones' blocks built for one guest are noise in M)
		ks.sort_custom(func(a, b): return tr.car_transform(line, tr.train_at(line, a), 0).origin.distance_to(home) < tr.car_transform(line, tr.train_at(line, b), 0).origin.distance_to(home))
		for k in ks:
			var at: Dictionary = tr.train_at(line, k)
			if at.has("u") and str(at["station"]) != "" and float(at["dur"]) - float(at["u"]) > 8.0 and not tr.meets.has("%s/%d" % [line, k]):
				var car: Dictionary = c["car"]
				var side := 1.0 if at["leg"] == "out" else -1.0
				var z := float(car["length"]) * 0.5 / int(car["doors"]) - float(car["length"]) / 2.0
				var tf: Transform3D = tr.car_transform(line, at, 0)
				var spot: Vector3 = tf * Vector3(side * float(car["width"]) / 2.0, float(car["floor"]) + 0.05, z)
				body.teleport.rpc_id(peer, spot)
				await _wait(0.8)
				at = tr.train_at(line, k)
				var inside: Array = tr._in_doorways(line, at, c).map(func(w): return w[0])
				if body in inside:
					tr._stop(line, k, "door", tr.now(), 0.0)
					print("CHURN guest %d stands in a doorway of %s/%d (%.1f m from the spot)" % [n, line, k, body.global_position.distance_to(spot)])
					return "%s/%d" % [line, k]
				print("CHURN guest %d: not in the doorway of %s/%d (%.1f m from the spot)" % [n, line, k, body.global_position.distance_to(spot)])
		await _wait(1.0)
		t += 1.0
	return ""


func _judge_left(n: int, peer: int, leave: String, staged: Dictionary, took: float) -> void:
	var bad: Array = []
	if not left_at.has(peer):
		bad.append("the host never saw it go")
	if main.players.get_node_or_null(str(peer)) != null:
		bad.append("its body is still there")
	for e in main.entities.get_children():
		if e is Vehicle:
			if int(e.driver_id) == peer:
				bad.append("%s still driven by it" % e.name)
			if peer in Array(e.riders):
				bad.append("%s still has it in a seat" % e.name)
		elif e is Prop and int(e.holder) == peer:
			bad.append("%s still held by it" % e.name)
	var held := str(staged.get("train", ""))
	if held != "":
		var t := 0.0
		while main.trains.meets.has(held) and t < 6.0:
			await _wait(0.25)
			t += 0.25
		if main.trains.meets.has(held):
			bad.append("train %s still held (%s)" % [held, main.trains.meets[held].get("why")])
	if main.world_save.keys.has(peer):
		bad.append("its mark is still kept")
	if main.spawned_by.has(peer):
		bad.append("its list of spawned things is still kept (%d)" % (main.spawned_by[peer] as Array).size())
	var still: Array = staged.get("names", []).filter(func(nm): return nm != "" and main.entities.get_node_or_null(nm) != null)
	var made := "%s%s; of its car and crate %d still in the world" % ["driving" if staged.get("drive") else "carrying",
		", held a train" if held != "" else "", still.size()]
	if leave == "door" and held == "":
		bad.append("never stood in a doorway")
	if not bool(staged.get("made", false)):
		bad.append("its mess was not made")
	print("CHURN LEFT %d peer %d (%s): seen gone after %.1f s; made: %s" % [n, peer, leave, took, made])
	_check(bad.is_empty(), "L%d guest %d (%s) left nothing behind: %s" % [n, n, leave, "nothing" if bad.is_empty() else "; ".join(bad)])


## The check's own leftovers put away (the car and crate a guest spawned stay in the world in a real
## game, which is the toybox; here they would hide what the game itself keeps).
func _put_away(peer: int) -> void:
	for e in main.entities.get_children():
		if int(e.get_meta("spawned_by", 0)) == peer:
			e.queue_free()


func _note(what: String) -> void:
	var stalls := main.get_node_or_null("Stalls")
	if stalls != null:
		stalls.note(what)


func _on_left(peer: int) -> void:
	_note("churn: a guest left")
	_events.append(_elapsed())
	left_at[peer] = Time.get_ticks_msec()
	gone.append(peer)


## Memory is read only when the host is alone again (every guest it started has gone) and has
## been for SETTLE seconds: with a guest in, the blocks built round it come and go by thousands of nodes.
## The city too must have had nothing to build, wake or free for SETTLE s (city.idle()): the blocks
## built round the host go on filling in after a guest has gone, by a hundred or two nodes and some MB
## between readings, and read half-built they made M a matter of luck (red in five sweeps of six from
## Windows 139 to Iteration 478; item 207). If it never settles, read after SETTLE_MAX s alone, and say so.
const SETTLE := 3.0
const SETTLE_MAX := 30.0

func _sampler() -> void:
	var alone_since := -1
	var quiet_since := -1
	while finished < joins:
		await _wait(0.5)
		var alone: bool = by_n.is_empty()     # (each guest is waited for until the host has seen it go; a body left behind is for M to find, not to wait on)
		if not alone:
			alone_since = -1
			quiet_since = -1
			continue
		if alone_since < 0:
			alone_since = Time.get_ticks_msec()
		if not main.city.idle():
			quiet_since = -1
		elif quiet_since < 0:
			quiet_since = Time.get_ticks_msec()
		var now := Time.get_ticks_msec()
		var quiet: bool = quiet_since >= 0 and now - quiet_since >= int(SETTLE * 1000.0)
		if (quiet or now - alone_since >= int(SETTLE_MAX * 1000.0)) and int(samples[-1][0]) != gone.size():
			if not quiet:
				print("CHURN MEM the city was still building after %.0f s alone: read anyway" % SETTLE_MAX)
			_sample(gone.size())


func _sample(leavers: int) -> void:
	var row := [leavers, int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_COUNT)), int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)),
		snappedf(OS.get_static_memory_usage() / 1048576.0, 0.1)]
	var built := 0
	for k in main.city.cells:
		var root = main.city.cells[k].get("root")
		if root != null and is_instance_valid(root):
			built += 1
	row.append(row[1] - _count(main.world))     # (World holds the built squares and nothing else: its children are all Cell*; the squares' roots alone leave out some of their nodes)
	row.append(built)
	samples.append(row)
	var keys_now := {}
	for k in main.city.cells:
		var rt = main.city.cells[k].get("root")
		if rt != null and is_instance_valid(rt):
			keys_now[k] = true
	var added: Array = []
	for k in keys_now:
		if not _last_keys.has(k):
			added.append(k)
	var removed: Array = []
	for k in _last_keys:
		if not keys_now.has(k):
			removed.append(k)
	if not _last_keys.is_empty():
		print("CHURN MEM squares since the last reading: +%d %s, -%d %s; anchors %s" % [added.size(), added.slice(0, 12), removed.size(), removed.slice(0, 12), main.city._anchor_list().map(func(a): return a[0])])
	_last_keys = keys_now
	var parts := _parts()
	var grew: Array = []
	for k in parts:
		var d: int = parts[k] - int(_last_parts.get(k, 0))
		if d != 0 and not _last_parts.is_empty():
			grew.append("%s %+d" % [k, d])
	_last_parts = parts
	if not grew.is_empty():
		print("CHURN MEM where, since the last reading: ", ", ".join(grew))
	print("CHURN MEM leavers %d: nodes %d (%d outside World; %d squares built), objects %d, resources %d, static %.1f MB, orphans %d, entities %d, players %d" % [row[0], row[1], row[5], row[6], row[2], row[3], row[4],
		int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)), main.entities.get_child_count(), main.players.get_child_count()])


var _last_parts: Dictionary = {}


## Nodes under each child of main, and under each child of the city (where most of them are).
func _parts() -> Dictionary:
	var out := {}
	for c in main.get_children():
		if c.get_child_count() > 20 and c.get_child_count() < 4000:     # (big parts by their children's kinds)
			for cc in c.get_children():
				var key := String(c.name) + "/" + String(cc.name).rstrip("0123456789_-@").left(24)
				out[key] = int(out.get(key, 0)) + _count(cc)
		else:
			out[String(c.name).rstrip("0123456789_-@")] = int(out.get(String(c.name).rstrip("0123456789_-@"), 0)) + _count(c)
	out["(root's others)"] = get_tree().root.get_child_count()
	return out


func _count(n: Node) -> int:
	var k := 1
	for c in n.get_children():
		k += _count(c)
	return k


## M is judged on the readings from half the guests gone on: before that the host is still warming up
## (the first door guest builds the station's blocks, the first hours' changes load what they need: the
## full run of Iteration 324 grew 50 nodes and 5 MB a leaver for its first eight leavers, then nothing).
func _m_from() -> int:
	return maxi(1, joins / 2)


## The slope of column `col` against the leavers, over the readings taken alone after the first leaver
## (the first join loads what every later one shares: a guest's model, its sounds), by least squares.
func _slope(col: int) -> float:
	var xs: Array = []
	var ys: Array = []
	for r in samples:
		if int(r[0]) >= _m_from():
			xs.append(float(r[0]))
			ys.append(float(r[col]))
	if xs.size() < 3:
		return NAN
	var mx: float = xs.reduce(func(a, b): return a + b) / xs.size()
	var my: float = ys.reduce(func(a, b): return a + b) / ys.size()
	var num := 0.0
	var den := 0.0
	for i in xs.size():
		num += (xs[i] - mx) * (ys[i] - my)
		den += (xs[i] - mx) * (xs[i] - mx)
	return num / den if den > 0.0 else NAN


## Values keyed by a gone peer's id, anywhere in the scripts' dictionaries.
func _keyed_by_gone() -> Array:
	var found: Array = []
	var ids := {}
	for p in gone:
		ids[int(p)] = true
	var nodes: Array = [Net, Hooks, Rules]
	var stack: Array = [main]
	while not stack.is_empty():
		var nd: Node = stack.pop_back()
		if nd == self:
			continue
		nodes.append(nd)
		stack.append_array(nd.get_children())
	for nd in nodes:
		if nd.get_script() == null:
			continue
		for prop in nd.get_property_list():
			if not (int(prop["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE):
				continue
			var v = nd.get(prop["name"])
			if v is Dictionary:
				for k in v:
					var kid := 0                   # (0 is never a peer: the control's made-up ids are -1, -2 ...)
					if k is int:
						kid = k
					elif k is String and k.is_valid_int():
						kid = int(k)
					if ids.has(kid):
						found.append("%s.%s[%s]" % [main.get_path_to(nd) if main.is_ancestor_of(nd) else nd.name, prop["name"], k])
	return found


func _end() -> void:
	if not _counting and t0 == 0:
		pass
	_counting = false
	for n in by_n.keys():
		_kill(n)
	var settle := 0.0
	while main.players.get_child_count() > 1 and settle < 30.0:
		await _wait(0.5)
		settle += 0.5
	await _wait(SETTLE)
	settle = 0.0
	var quiet := 0.0
	while quiet < SETTLE and settle < SETTLE_MAX:
		await _wait(0.5)
		settle += 0.5
		quiet = quiet + 0.5 if main.city.idle() else 0.0
	if int(samples[-1][0]) != gone.size():
		_sample(gone.size())
	var mem := {"nodes": _slope(1), "objects": _slope(2), "resources": _slope(3), "MB": _slope(4), "outside": _slope(5), "squares": _slope(6)}
	var first: Array = samples.filter(func(r): return int(r[0]) >= _m_from())
	print("CHURN MEM growth a leaver, from %d readings taken alone: nodes %.2f, objects %.1f, resources %.2f, static %.3f MB (over %d leavers; first alone %s, last %s)" % [first.size(), mem["nodes"], mem["objects"], mem["resources"], mem["MB"], gone.size(), first[0] if not first.is_empty() else [], samples[-1]])
	# Judged: the nodes outside the built squares, and how many squares are built. Said, not judged: all
	# the nodes, objects, resources and MB, which take in the city itself: its world changes move its
	# squares' nodes by a couple of hundred between readings with no guest at all (--churn-control), and
	# core/baked.gd keeps every model and square a run has seen, so each new place a guest reaches adds
	# objects, resources and MB that stay, bounded by the map and not by the leavers (item 207: red in
	# five sweeps of six from Windows 139 to Iteration 478 on 2 to 4 MB, 50 to 200 objects a leaver).
	_check(not is_nan(mem["outside"]) and mem["outside"] < M_NODES and mem["squares"] < M_SQUARES,
		"M memory flat: a leaver adds %.2f nodes outside the city's squares (World) (under %.0f) and %.2f built squares (under %.1f); said, not judged: %.1f nodes in all, %.1f objects, %.2f resources, %.3f MB" % [mem["outside"], M_NODES, mem["squares"], M_SQUARES, mem["nodes"], mem["objects"], mem["resources"], mem["MB"]])
	_frames.sort_custom(func(a, b): return a[0] > b[0])
	# A frame is the guests' doing when it falls within NEAR_S of the host meeting or losing one (its frame
	# timed at its end, so up to a frame before too). Other long frames are said, not judged: on a Mac
	# running eight other copies, a guest's own copy loading, or no guest at all (--churn-control: 302 ms),
	# stalled the host.
	var near: Array = _frames.filter(func(f): return _events.any(func(e): return float(f[1]) >= e - 0.6 and float(f[1]) <= e + NEAR_S))
	var near_max: float = near[0][0] if not near.is_empty() else 0.0
	_check(near_max < STALL_MS, "S no stall as guests come and go: the longest frame within %.0f s of a join or a leave %.0f ms (under %.0f; %d joins and leaves); elsewhere %d frames over 100 ms, the longest %s" % [NEAR_S, near_max, STALL_MS, _events.size(), _frames.size() - near.size(), _frames.filter(func(f): return not f in near).slice(0, 4)])
	var keyed := _keyed_by_gone()
	_check(keyed.is_empty(), "K nothing keyed by a gone guest's id: %s" % ("none" if keyed.is_empty() else ", ".join(keyed.slice(0, 12))))
	print("CHURN TIMES joined in %s s; seen gone after: clean %s, kill %s, door %s" % [joined_secs.map(func(x): return snappedf(x, 0.1)), gone_secs["clean"], gone_secs["kill"], gone_secs["door"]])
	var expect := 3 if control else joins * 2 + 3
	if checks != expect:
		failed += 1
		print("CHECK FAIL: churn, %d verdicts, %d expected" % [checks, expect])
	print("CHURN: ", "PASS" if failed == 0 else "FAIL (%d)" % failed, " (%d guests in %.0f s)" % [finished, _elapsed()])
	await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


@rpc("any_peer", "call_remote", "reliable")
func guest_says(n: int, step: String, report: Dictionary) -> void:
	if not multiplayer.is_server() or not by_n.has(n):
		return
	var from := multiplayer.get_remote_sender_id()
	if int(by_n[n]["peer"]) == 0:
		by_n[n]["peer"] = from
		peer_n[from] = n
	if int(by_n[n]["peer"]) == from:
		said["%d/%s" % [n, step]] = report


# --- the guest ---

var my_n := -1


func _guest() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--churn-n="):
			my_n = int(arg.get_slice("=", 1))
	get_tree().create_timer(400.0).timeout.connect(func(): get_tree().quit())
	var t := 0.0
	while (not main.in_game or main.local_player() == null or not main.trains.clock_known()) and t < 200.0:
		await _wait(0.25)
		t += 0.25
	await _wait(1.0)
	guest_says.rpc_id(1, my_n, "view", _view())
	while true:
		await _wait(0.5)
		var link := multiplayer.multiplayer_peer
		if link == null or link.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
	get_tree().quit()


func _view() -> Dictionary:
	var v := {}
	for k in SHARED_KEYS:
		v[k] = Net.shared.get(k)
	v["hour"] = float(Rules.get_value("base:time_of_day", -1.0))
	v["trains_now"] = main.trains.now()
	v["host_seen"] = main.players.get_node_or_null("1") != null
	return v


@rpc("authority", "call_remote", "reliable")
func guest_step(step: String, arg: Dictionary) -> void:
	var me: Node3D = main.local_player()
	match step:
		"view":
			guest_says.rpc_id(1, my_n, "view", _view())
		"spawn":
			var at := me.global_position
			var fwd := -me.global_transform.basis.z
			fwd.y = 0.0
			fwd = fwd.normalized() if fwd.length() > 0.1 else Vector3.FORWARD
			main.request_spawn.rpc_id(1, CAR, Transform3D(Basis(), at + fwd * 3.5 + Vector3.UP))
			main.request_spawn.rpc_id(1, CRATE, Transform3D(Basis(), at + fwd.cross(Vector3.UP) * 1.5 + Vector3.UP * 0.5))
		"take":
			var car: Node = main.entities.get_node_or_null(str(arg["car"]))
			var crate: Node = main.entities.get_node_or_null(str(arg["crate"]))
			var t := 0.0
			while (car == null or crate == null) and t < 5.0:
				await _wait(0.1)
				t += 0.1
				car = main.entities.get_node_or_null(str(arg["car"]))
				crate = main.entities.get_node_or_null(str(arg["crate"]))
			if bool(arg["drive"]) and car != null:
				car.request_enter.rpc_id(1)
			elif crate != null:
				crate.grab_begin.rpc_id(1)
		"leave":
			print("CHURN guest %d leaves" % my_n)
			multiplayer.multiplayer_peer.close()
			get_tree().quit()
