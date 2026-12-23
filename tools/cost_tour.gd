extends Node
## Check (item 367): what four fixed moments cost a frame, timed the same way on every build.
##     -- --host --costtour --map=base:region --port=N      (no window; about four minutes)
## Run by tools/cost_tour.py, which keeps each build's numbers in .test/sweep/cost.csv and says when a
## moment is slower than the build before (walaby, 2026-12-09: "So it's the development process":
## items were checked for working, not for what they cost a frame).
## The moments, in this order, each held SECS seconds once nothing waits to be built (the first: from
## the moment the game is entered, for START_SECS, whatever waits):
##   start    the first 60 s after entering, at the map's spawn, on foot
##   station  on foot on the Ditch Line's Yards platform (the warehouses' station, under the west
##            side), timed from when a train stands in it (its dwell is shorter than the hold)
##   pickup   a pickup at 6 km/h near (-220, -245) with the traffic rule at 20 cars; the pickup is
##            held in its own physics and moved by the script (as tools/heli_frames.gd's craft), so
##            the drive is the same every run
##   hover    a helicopter held at 95 m over item 348's country near (-120, -1050)
## For each, one line:
##   COSTTOUR: <moment> process_ms=P physics_ms=F cost_p50=C block_ms=B slowest_ms=S live=L baked=K frames=N waited_s=W cars=C draws=D draw_shadow=H moving=V moving_shadow=W
## process and physics: Godot's monitors, the mean over the hold's frames (ms); cost_p50 the median frame's
## process + physics (ms; steadier than the means, which a traffic crash's spike moves); block: the city's block
## work a frame (city.stats.work_usec); slowest: the longest frame; live and baked: squares built live
## and read from the bake in the hold. Headless draws nothing, so nothing here is the GPU's.
## draws and draw_shadow (item 375): tools/draws.gd's census at the hold's end, from the player's eye
## looking north, east, south and west (the worst kept; _draws): the surfaces of every mesh and multimesh
## whose box is in view (a surface a draw call), and again those that cast a shadow within the sun's shadow
## distance. A frustum count: no occlusion (it does not see Windows 210's rooms), no depth prepass, one
## shadow cascade. tools/cost_tour.py holds draws + draw_shadow against the ceiling in tools/sweep.json.
## These two are the city alone (its ground, streets and buildings), as they were until Iteration 809 counted
## the vehicles in with it. moving and moving_shadow: the same count of main.entities alone (vehicles, people
## and loose things) in its own worst direction. Printed, not judged: headless makes no far cars (item 799),
## so it is more than a window draws, and a ceiling for it waits for a windowed count from the PC.
## The frame rate is capped at 60 for the tour, so a frame is a physics step's worth of play.
## --cost-tour-break (city.cost_tour_fault): 10 ms of waiting in every frame's block work; the record
## must then go red (tools/cost_tour.py --break). --cost-tour-quick holds 5 s (a look, not a record).
## --cost-tour-only=pickup (item 373): only the pickup, held --cost-tour-hold=S seconds (default SECS), and then
##   COSTTOUR: traffic live=N awake=A frozen=F far_m=D gone=G
## (the traffic's own cars at the end: how many, how many with physics awake, how many moved without it,
## the farthest from the player, reach.json's gone), and the verdict, CARSNEAR: PASS or FAIL: cars nearer, as
## the old games had them (gone at most GONE_MOST, no car past the far crowd's CAR_FROM, some cars live);
## with --cost-tour-ghosts=M also far cars run without physics (some frozen, some woken) and none frozen
## nearer than physics_back. Breaks (tools/sweep.json "carsnear"): --reach-wide (the radii before item 373)
## and --physics-all (no car ever frozen).

const SECS := 20.0
const START_SECS := 60.0
const HOVER_AT := Vector2(-120.0, -1050.0)
const HOVER_UP := 95.0
const PICKUP_AT := Vector2(-220.0, -245.0)
## The fifth moment (Windows 370): on foot at Oxgate's crossroads, Main Street at Thirteenth, where walaby's lag report of
## 2026-12-15 put 343 cars' scripts in reach and 11 fps (the strip, Main Street and the hospital's lots packed with
## parked cars). cars= here counts every car in reach, parked ones too (vehicle.gd's), not only the traffic.
const CROSS_AT := Vector2(-6340.0, 7960.0)
const PICKUP_KMH := 6.0
const TRAFFIC := 20
const GONE_MOST := 130.0         # item 373: metres; the old games removed an unseen car at about 25 m and a seen one at 90
const REAL_MOST := 150.0         # ...and no real traffic car past where the far crowd's stand-ins begin (core/far_crowd.gd CAR_FROM)
const LINE := "ditch_line"
const STATION := "yards"
const WAIT_CAP_MS := 90000

var main: Node
var city: Node
var me: Node3D
var _on := false
var _last := 0
var _frames: Array = []          # [frame ms, process ms, physics ms]
var _hold := SECS
var _only := ""
var _ghosts := -1.0              # --cost-tour-ghosts=M: reach.json's physics_from set to M for the pickup (item 373's far cars without physics)
var _cross_at := CROSS_AT
var _traffic := TRAFFIC          # --cost-tour-traffic=N: the traffic rule for the pickup (item 373: 0, to see what the cars cost)
var _counter: Node = preload("res://tools/draws.gd").new()      # (never in the tree: only its _census())
var _cam: Camera3D
const EYE := 1.8                 # m above the player's origin (core/player.gd: the pivot at 1.6)
const LOOK_DOWN := -0.2          # the player camera's resting look, about 11 degrees down


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a == "--cost-tour-quick":
			_hold = 5.0
		elif a.begins_with("--cost-tour-only="):
			_only = a.get_slice("=", 1)
		elif a.begins_with("--cost-tour-ghosts="):
			_ghosts = float(a.get_slice("=", 1))
		elif a.begins_with("--cost-tour-traffic="):
			_traffic = int(a.get_slice("=", 1))
		elif a.begins_with("--cost-tour-at="):        # the crossroads moment taken elsewhere, x,z: to compare a place with it
			_cross_at = Vector2(float(a.get_slice("=", 1).get_slice(",", 0)), float(a.get_slice("=", 1).get_slice(",", 1)))
		elif a.begins_with("--cost-tour-walk="):      # the probe's walk elsewhere: x0,z0,x1,z1
			var w := a.get_slice("=", 1).split(",")
			PROBE_FROM = Vector2(float(w[0]), float(w[1]))
			PROBE_TO = Vector2(float(w[2]), float(w[3]))
		elif a.begins_with("--cost-tour-hold="):
			_hold = float(a.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	Engine.max_fps = 60
	Net.ui_open = false
	city = main.city
	me = main.local_player()
	print("COSTTOUR: map %s, version %s, fault %s, hold %.0f s" % [main.map_id, ProjectSettings.get_setting("application/config/version"), city.cost_tour_fault, _hold])
	if _only == "probe":
		await _probe()
		print("COSTTOUR: DONE")
		_counter.free()
		main.quit_quietly()
		return
	if _only == "crossroads":
		await _crossroads()
		print("COSTTOUR: DONE")
		_counter.free()
		main.quit_quietly()
		return
	if _only == "pickup":
		await _pickup()
		print("COSTTOUR: DONE")
		_counter.free()
		main.quit_quietly()
		return
	# start: from entering, whatever waits
	await _sample("start", START_SECS if _hold == SECS else _hold, 0.0)
	await _station()
	await _pickup()
	await _hover()
	await _crossroads()
	print("COSTTOUR: DONE")
	_counter.free()
	main.quit_quietly()


func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	if _on and _last > 0:
		_frames.append([(now - _last) / 1000.0, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0])
	_last = now


## Holds for `secs`, timing every frame; `hold` is called each frame (to keep a body where it is).
func _sample(moment: String, secs: float, waited: float, hold: Callable = Callable(), cars: int = -1) -> void:
	var loads0 := int(city.stats.get("loads", 0))
	var read0 := int(city.bake_stats.get("read", 0))
	var work0 := int(city.stats.get("work_usec", 0))
	_frames.clear()
	_on = true
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < secs * 1000.0:
		await get_tree().process_frame
		if hold.is_valid():
			hold.call()
	_on = false
	var n := maxi(1, _frames.size())
	var proc := 0.0
	var phys := 0.0
	var slow := 0.0
	for f in _frames:
		slow = maxf(slow, f[0])
		proc += f[1]
		phys += f[2]
	var built := int(city.stats.get("loads", 0)) - loads0
	var baked := int(city.bake_stats.get("read", 0)) - read0
	var block := (int(city.stats.get("work_usec", 0)) - work0) / 1000.0 / n
	var each: Array = _frames.map(func(f): return f[1] + f[2])
	each.sort()
	var p50: float = each[each.size() / 2] if not each.is_empty() else 0.0
	var c := _draws()
	print("COSTTOUR: %s process_ms=%.2f physics_ms=%.2f cost_p50=%.2f block_ms=%.2f slowest_ms=%.1f live=%d baked=%d frames=%d waited_s=%.1f cars=%d draws=%d draw_shadow=%d moving=%d moving_shadow=%d" % [
		moment, proc / n, phys / n, p50, block, slow, maxi(0, built - baked), baked, _frames.size(), waited, cars, c[0], c[1], c[2], c[3]])


## [draws in view, draws in the shadow pass] of the city, then the same two of what moves, each at the worst of four headings (item 375): a camera of its own
## (the player's, headless, does not exist, and in a window its idle view wanders), EYE above the player,
## the player camera's FOV, far and downward look, in a 1920 by 1080 view that is never drawn.
func _draws() -> Array:
	if _cam == null:
		var vp := SubViewport.new()
		vp.size = Vector2i(1920, 1080)
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		add_child(vp)
		_cam = Camera3D.new()
		_cam.fov = 75.0
		_cam.far = 2500.0             # core/player.gd make_view's
		vp.add_child(_cam)
	_counter.main = main
	_counter.cam = _cam
	var eye: Vector3 = me.global_position + Vector3.UP * EYE
	var best := [-1, -1]
	var most := [-1, -1]
	var moving: Array = []
	var each: Array = []
	for i in 4:
		var yaw := i * PI / 2.0
		_cam.global_position = eye
		_cam.look_at(eye + Vector3(sin(yaw), LOOK_DOWN, -cos(yaw)))
		var c: Dictionary = _counter._census([main.world, main.city])
		var v: Dictionary = _counter._census([main.entities])
		moving.append("%d+%d" % [v["draws"], v["shadow"]])
		if int(v["draws"]) + int(v["shadow"]) > most[0] + most[1]:
			most = [int(v["draws"]), int(v["shadow"])]
		each.append("%d+%d" % [c["draws"], c["shadow"]])
		if int(c["draws"]) + int(c["shadow"]) > best[0] + best[1]:
			best = [int(c["draws"]), int(c["shadow"])]
	print("COSTTOUR: draw census from %s looking north, east, south, west: %s; what moves: %s" % [str(eye.snapped(Vector3.ONE * 0.1)), ", ".join(each), ", ".join(moving)])
	return best + most


func _waiting() -> int:
	return city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()


## Waits until nothing waits to be built for a second (or WAIT_CAP_MS); returns the seconds waited.
func _settle(hold: Callable) -> float:
	var t0 := Time.get_ticks_msec()
	var calm := 0
	city.refresh(false, true)
	while Time.get_ticks_msec() - t0 < WAIT_CAP_MS and calm < 60:
		await get_tree().process_frame
		hold.call()
		calm = calm + 1 if _waiting() == 0 and Time.get_ticks_msec() - t0 > 1000 else 0
	var s := (Time.get_ticks_msec() - t0) / 1000.0
	if calm < 60:
		print("COSTTOUR: still %d waiting after %.0f s" % [_waiting(), s])
	return s


func _put(at: Vector3) -> void:
	me.global_position = at
	if "velocity" in me:
		me.velocity = Vector3.ZERO


func _station() -> void:
	var trains: Node = main.trains
	var t0 := Time.get_ticks_msec()
	while (trains == null or not trains.circuits.has(LINE)) and Time.get_ticks_msec() - t0 < 60000:
		await get_tree().process_frame
	if trains == null or not trains.circuits.has(LINE):
		print("COSTTOUR: FAIL (no %s came up)" % LINE)
		return
	var x0 := -1.0
	for s: Dictionary in trains.circuits[LINE]["segs"]:
		if s["kind"] == "dwell" and s["station"] == STATION and s["leg"] == "out":
			x0 = float(s["x0"])
	if x0 < 0.0:
		print("COSTTOUR: FAIL (%s has no stop at %s)" % [LINE, STATION])
		return
	var stop := {"station": STATION, "leg": "out", "x": x0}
	var rough: Vector3 = trains.platform_spot(LINE, stop, 0).origin
	_put(main.ground(rough) + Vector3.UP * 0.5)
	var waited := await _settle(func(): pass)
	var spot: Vector3 = trains.platform_spot(LINE, stop, 0).origin       # (the hall is built now: the platform's own floor)
	_put(spot + Vector3.UP * 0.3)
	var hold := func():
		if me.global_position.distance_to(spot) > 3.0:
			_put(spot + Vector3.UP * 0.3)
	var t1 := Time.get_ticks_msec()
	while trains.next_at(LINE, STATION, "out") > 0.0 and Time.get_ticks_msec() - t1 < 300000:
		await get_tree().process_frame
		hold.call()
	waited += (Time.get_ticks_msec() - t1) / 1000.0
	print("COSTTOUR: station at %s, %.1f m under the ground, a train in: %s" % [str(spot.snapped(Vector3.ONE * 0.1)), main.ground(spot).y - spot.y, trains.next_at(LINE, STATION, "out") == 0.0])
	await _sample("station", _hold, waited, hold)


func _crossroads() -> void:
	var at: Vector3 = main.ground(Vector3(_cross_at.x, 0.0, _cross_at.y)) + Vector3.UP * 1.0
	_put(at)
	var keep := func(): _put(at)
	var waited := await _settle(keep)
	await _sample("crossroads", _hold, waited, keep, _vehicles_near(at, 250.0))


## A probe (Windows 372, walaby's second lag report at the crossroads): walks his path up Main at 30 km/h with
## tools/step_systems.gd on and prints the worst physics step by script; then what lights are lit and how many people
## are within 150 m, by the block they belong to. --cost-tour-only=probe; nothing is judged.
var PROBE_FROM := Vector2(-6304.0, 7914.0)
var PROBE_TO := Vector2(-6230.0, 7850.0)


var _nets := 0
func _probe() -> void:
	var a: Vector3 = main.ground(Vector3(PROBE_FROM.x, 0.0, PROBE_FROM.y)) + Vector3.UP
	_put(a)
	var keep := func(): _put(a)
	await _settle(keep)
	var sys: Node = preload("res://tools/step_systems.gd").new()
	add_child(sys)
	sys.reset()
	sys.slow_ms = 40.0
	var b: Vector3 = main.ground(Vector3(PROBE_TO.x, 0.0, PROBE_TO.y)) + Vector3.UP
	var t0 := Time.get_ticks_msec()
	var secs := a.distance_to(b) / 8.5
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	var worst_keep := {}
	var worst_keep_us := 0
	while Time.get_ticks_msec() - t0 < secs * 1000.0 + 15000.0:
		var f := clampf((Time.get_ticks_msec() - t0) / 1000.0 / secs, 0.0, 1.0)
		var p := a.lerp(b, f)
		p.y = main.ground(p).y + 1.0
		_put(p)
		await get_tree().physics_frame
		if amb != null:                  # the ambient script's dearest keeping, by its own parts
			var kp: Dictionary = amb.stats.get("keep_parts", {})
			var tot := 0
			for k in kp:
				tot += int(kp[k])
			if int(amb.stats.get("walk_net_builds", 0)) != _nets:
				_nets = int(amb.stats.get("walk_net_builds", 0))
				print("COSTTOUR: probe walking network built at step %d (%d loops; slowest yet %.1f ms)" % [sys.steps, city.pavement_loops().size(), float(amb.stats.get("walk_net_ms", 0.0))])
			if tot > worst_keep_us:
				worst_keep_us = tot
				worst_keep = kp.duplicate()
	for st: Dictionary in sys.slow:
		var sp: Dictionary = st["parts"]
		var sk := sp.keys()
		sk.sort_custom(func(x, y): return sp[x] > sp[y])
		print("COSTTOUR: probe slow step %d: %.1f ms: %s" % [st["step"], st["ms"], ", ".join(sk.slice(0, 4).map(func(k): return "%s %.1f" % [str(k), sp[k] / 1000.0]))])
	var kk := worst_keep.keys()
	kk.sort_custom(func(x, y): return worst_keep[x] > worst_keep[y])
	if amb != null:
		print("COSTTOUR: probe walking network: %d pavement loops in reach; built %d times, the slowest %.1f ms; route most %.1f ms" % [
			city.pavement_loops().size(), int(amb.stats.get("walk_net_builds", 0)), float(amb.stats.get("walk_net_ms", 0.0)), int(amb.stats.get("route_us_most", 0)) / 1000.0])
	print("COSTTOUR: probe ambient's dearest keeping %.1f ms: %s" % [worst_keep_us / 1000.0, ", ".join(kk.slice(0, 6).map(func(k): return "%s %.1f ms" % [k, worst_keep[k] / 1000.0]))])
	var parts: Dictionary = sys.worst["parts"]
	var keys := parts.keys()
	keys.sort_custom(func(x, y): return parts[x] > parts[y])
	var words: Array = []
	for k in keys.slice(0, 6):
		words.append("%s %.1f ms" % [str(k).get_file(), parts[k] / 1000.0])
	print("COSTTOUR: probe worst step %.1f ms over %d steps: %s" % [sys.worst["ms"], sys.steps, ", ".join(words)])
	var table: Array = sys.table()
	print("COSTTOUR: probe mean step by script: %s" % ", ".join(table.slice(0, 8).map(func(r): return "%s (%d) %.2f ms" % [str(r[0]).get_file(), r[1], r[2] / 1000.0])))
	remove_child(sys)
	sys.free()
	var here := me.global_position
	var by: Dictionary = {}
	var lit := 0
	for l in get_tree().root.find_children("*", "Light3D", true, false):
		if not (l is OmniLight3D or l is SpotLight3D) or (l as Node3D).global_position.distance_to(here) > 150.0:
			continue
		lit += 1
		var n: Node = l
		var blk := ""
		while n != null and blk == "":
			if n.get_script() != null and str(n.get_script().resource_path).ends_with("block.gd"):
				blk = str(n.name)
			n = n.get_parent()
		var key := "%s/%s" % [blk if blk != "" else str(l.get_parent().name), str(l.name).rstrip("0123456789")]
		by[key] = int(by.get(key, 0)) + 1
	var bk := by.keys()
	bk.sort_custom(func(x, y): return by[x] > by[y])
	print("COSTTOUR: probe %d lights within 150 m, lit or not (the game lights them at night): %s" % [lit, ", ".join(bk.slice(0, 14).map(func(k): return "%s %d" % [k, by[k]]))])
	var folk := 0
	for e in main.entities.get_children():
		if e.get("person") != null and (e as Node3D).global_position.distance_to(here) < 150.0:
			folk += 1
	print("COSTTOUR: probe %d people within 150 m" % folk)
	var by_kind: Dictionary = {}
	var ids := {}
	if amb != null:
		for w in amb.walkers:
			if is_instance_valid(w["node"]):
				ids[w["node"].get_instance_id()] = "walker"
		for n in amb.on_foot:
			if is_instance_valid(n):
				ids[n.get_instance_id()] = "on foot"
	for e in main.entities.get_children():
		if e.get("person") == null or (e as Node3D).global_position.distance_to(here) >= 150.0:
			continue
		var k := str(ids.get(e.get_instance_id(), ""))
		if k == "":
			k = "other: %s" % str(e.get_meta("id", e.name))
		by_kind[k] = int(by_kind.get(k, 0)) + 1
	print("COSTTOUR: probe the people by who keeps them: %s" % str(by_kind))
	if amb != null:
		print("COSTTOUR: probe ambient wants %s walkers (crowd %s, share %s), has %d walkers, %d on foot" % [str(amb.stats.get("people_wanted")), str(amb.stats.get("crowd")), str(amb.stats.get("walkers_share")), amb.walkers.size(), amb.on_foot.size()])


## Every car within `reach`, the parked ones too (a vehicle body: core/vehicle.gd's, which runs its script each step).
func _vehicles_near(at: Vector3, reach: float) -> int:
	var n := 0
	for e in main.entities.get_children():
		if e is RigidBody3D and e.has_method("_physics_process") and e.get("autopilot") != null and (e as Node3D).global_position.distance_to(at) < reach:
			n += 1
	return n


func _cars_near(at: Vector3) -> int:
	var n := 0
	for e in main.entities.get_children():
		if e.get("autopilot") == true and (e as Node3D).global_position.distance_to(at) < 250.0:
			n += 1
	return n


## Item 373: the traffic's own cars, as they stand.
func _traffic_line(at: Vector3) -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	if amb == null:
		return
	var live := 0
	var awake := 0
	var frozen := 0
	var far := 0.0
	for c in amb.cars:
		var n = c["node"]
		if not is_instance_valid(n) or c.has("bus"):
			continue
		live += 1
		far = maxf(far, (n as Node3D).global_position.distance_to(at))
		if n is RigidBody3D and n.freeze:
			frozen += 1
		elif n is RigidBody3D and not n.sleeping:
			awake += 1
	var st: Dictionary = amb.stats
	print("COSTTOUR: traffic live=%d awake=%d frozen=%d far_m=%.0f gone=%.0f ghosts_made=%d woken=%d ghost_nearest=%.1f" % [live, awake, frozen, far, float(amb.reach["gone"]),
		int(st.get("ghosts_made", 0)), int(st.get("ghosts_woken", 0)), float(st.get("ghost_nearest", INF))])
	if _only != "pickup":
		return
	var bad: Array = []
	if float(amb.reach["gone"]) > GONE_MOST:
		bad.append("gone %.0f m, over %.0f" % [float(amb.reach["gone"]), GONE_MOST])
	if far > REAL_MOST:
		bad.append("a car %.0f m off, past %.0f" % [far, REAL_MOST])
	if live < 1:
		bad.append("no traffic")
	if _ghosts >= 0.0:
		if int(st.get("ghosts_made", 0)) < 1:
			bad.append("no car ran without physics")
		if int(st.get("ghosts_woken", 0)) < 1:
			bad.append("no car got its physics back")
		if float(st.get("ghost_nearest", INF)) < float(amb.reach["physics_back"]) - 0.5:
			bad.append("a car without physics %.1f m from the player" % float(st.get("ghost_nearest", INF)))
	print("CARSNEAR: %s%s" % ["PASS" if bad.is_empty() else "FAIL", "" if bad.is_empty() else " (" + ", ".join(bad) + ")"])


func _board(kind: String, at: Vector3, face: Vector3) -> Node:
	var v: Node = main.spawn_entity({"id": kind, "xform": Transform3D(Basis.looking_at(face), at)})
	if v == null:
		print("COSTTOUR: FAIL (no %s could be made)" % kind)
		return null
	v.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	v.freeze = true
	me.set_physics_process(true)
	me.pending_vehicle = v
	v.request_enter()
	for i in 10:
		await get_tree().physics_frame
		v.global_position = at
	return v


func _pickup() -> void:
	var was: Variant = Rules.get_value("base:traffic", 16)
	Rules.set_value("base:traffic", _traffic)
	if _ghosts >= 0.0 and Hooks.has_node("base_ambient"):
		Hooks.get_node("base_ambient").reach["physics_from"] = _ghosts
	var at: Vector3 = main.ground(Vector3(PICKUP_AT.x, 0.0, PICKUP_AT.y)) + Vector3.UP * 0.6
	_put(at + Vector3(2, 0, 0))
	var face := Vector3.FORWARD
	var car: Node3D = await _board("base:pickup", at, face)
	if car == null:
		return
	var keep := func(): car.global_position = at
	var waited := await _settle(keep)
	print("COSTTOUR: pickup at the wheel: %s" % (me.get("in_car") == true and me.get("vehicle") == car))
	var speed := PICKUP_KMH / 3.6
	var t0 := Time.get_ticks_msec()
	var drive := func():
		var p: Vector3 = at + face * speed * (Time.get_ticks_msec() - t0) / 1000.0
		p.y = main.ground(p).y + 0.6
		car.global_transform = Transform3D(Basis.looking_at(face), p)
	var amb0: Dictionary = (Hooks.get_node("base_ambient").stats as Dictionary).duplicate() if Hooks.has_node("base_ambient") else {}
	await _sample("pickup", _hold, waited, drive, _cars_near(car.global_position))
	if Hooks.has_node("base_ambient"):
		var st: Dictionary = Hooks.get_node("base_ambient").stats
		var steps := maxi(1, int(st.get("drive_steps", 0)) - int(amb0.get("drive_steps", 0)))
		print("COSTTOUR: pickup traffic script drive_ms=%.2f keep_ms=%.2f a step" % [(float(st.get("drive_ms", 0.0)) - float(amb0.get("drive_ms", 0.0))) / steps, (float(st.get("keep_ms", 0.0)) - float(amb0.get("keep_ms", 0.0))) / steps])
	_traffic_line(car.global_position)
	Rules.set_value("base:traffic", was)
	me.call("_use")                  # (out of the pickup as the use key does it, core/player.gd)
	for i in 20:
		await get_tree().physics_frame
	car.queue_free()


func _hover() -> void:
	var at: Vector3 = main.ground(Vector3(HOVER_AT.x, 0.0, HOVER_AT.y)) + Vector3.UP * HOVER_UP
	_put(at + Vector3(3, 0, 0))
	var craft: Node3D = await _board("base:helicopter", at, Vector3.FORWARD)
	if craft == null:
		return
	var keep := func(): craft.global_position = at
	var waited := await _settle(keep)
	print("COSTTOUR: hover at the controls: %s" % (me.get("in_car") == true and me.get("vehicle") == craft))
	await _sample("hover", _hold, waited, keep)
