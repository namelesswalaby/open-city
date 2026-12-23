extends Node
## Development tool: cars popping in and out of view on the motorway (walaby, 2026-12-06,
## testing multiplayer with friends: "cars still pop in and out of view on the highway").
##     host:   -- --host --popin [--port=N]                 (needs no window; about a minute and a half)
##     guest:  -- --host --popin --popin-guest  and  -- --join=127.0.0.1 --popin   (the guest drives; the host waits)
##     add --reach-old to the host: the traffic as before item 64 (fixed radii, no fading): must FAIL
##     --seed=N: the weather's seed and the engine's random numbers (item 342; else one is picked and printed)
## A player is carried along the east-west motorway of region.json: at 30 m/s on the road (a
## car), then at 70 m/s 40 m over it (the jet, low). Every car that comes into being near
## them or goes out of it is noted: how far it was, whether the player could see it (facing
## it within 65 degrees, nothing solid in between, within the view distance) and how far it
## had faded (core/vehicle.gd `fade`, 1 = not drawn). On the host the traffic script's radii
## at that speed are printed too. Verdicts, for each run:
##   no car comes into being in sight drawn whole (it fades in);
##   no car goes out of being in sight drawn whole (it fades out first);
##   none comes into being in sight nearer than APPEAR_NEAR, faded or not;
##   enough traffic was met to judge (MEET_LEAST cars).
## Ends with POPIN: PASS or FAIL (the guest's own: POPIN_GUEST: PASS or FAIL).

const RUNS := [["car", 30.0, 1.0, 32.0], ["jet", 70.0, 40.0, 24.0]]     # name, metres a second, metres over the road, seconds
const START_X := -6500.0     # where on the east-west motorway the runs begin (west of the city, heading east into it)
const SETTLE := 4.0          # seconds at the start of a run that are not judged (the traffic has not seen the speed yet)
const APPEAR_NEAR := 90.0
const MEET_LEAST := 6
const VIEW_HALF := 65.0
const ViewCone := preload("res://core/view_cone.gd")
const CAM_FOV := 70.0
const CAM_ASPECT := 21.0 / 9.0       # (a wide screen: the case a port got wrong)
const SWAP_OFF := 6.0        # item 291: metres a real car handed a far car's place may stand from it (a tenth of a second's driving, and the lane)

var main: Node
var city: Node
var ambient: Node
var me: Node3D
var failed := 0
var guest := false
var tag := "POPIN"
var line: PackedVector3Array = PackedVector3Array()   # the motorway's middle, on the ground
var _along := 0.0
var _seg := 0
var _speed := 0.0
var _up := 1.0
var _moving := false
var _clock := 0.0
var _tracked: Dictionary = {}     # instance id -> {node, d, seen, fade, traffic, born}
var _notes: Array = []            # {what: "in"/"out", d, seen, fade, traffic, t}


func run(m: Node) -> void:
	main = m
	guest = not multiplayer.is_server()
	tag = "POPIN_GUEST" if guest else "POPIN"
	# Item 342: the engine's random numbers (where the traffic puts its cars, which kind) from --seed=N,
	# the world's weather seed too, or from one picked now and printed, so a failing run can be run again
	# (frame timing still differs from run to run, so it is replayed closely, not exactly).
	var n := randi() % 100000
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--seed="):
			n = int(a.get_slice("=", 1))
	seed(n)
	print("%s seed %d (run again with --seed=%d)" % [tag, n, n])
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	if not guest:
		Rules.set_value("base:pedestrians", 0)
		Rules.set_value("base:police", 0)
		Rules.set_value("base:traffic", 20)
		ambient = _ambient()
		if ambient:
			print("%s traffic radii from %s: %s" % [tag, "the old constants (--reach-old)" if ambient.reach_old else "mods/base/traffic/reach.json", ambient.reach])
		if OS.get_cmdline_user_args().has("--popin-guest"):
			await _host_for_guest()
			return
	line = _motorway()
	if line.size() < 2:
		print("%s: FAIL (no east_west motorway on this map %s: run with the game's own map; ways: %s)" % [tag, city.map.get("name", "?"), city.ways.list.map(func(w): return "%s %d" % [w["name"], w["keys"].size()]).slice(0, 12)])
		get_tree().quit()
		return
	me.set_physics_process(false)
	for r: Array in RUNS:
		await _run(str(r[0]), float(r[1]), float(r[2]), float(r[3]))
	if not guest and main.get("far_crowd") != null and ambient != null:
		await _staged()
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	await get_tree().create_timer(0.5).timeout
	get_tree().quit()


## The host when a guest drives: park far from the motorway, wait for the guest, and stay
## until it has gone.
func _host_for_guest() -> void:
	me.set_physics_process(false)
	me.global_position = main.ground(Vector3(3000.0, 0.0, -6000.0)) + Vector3.UP
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
	print("%s host: a guest %s" % [tag, "joined" if main.players.get_child_count() >= 2 else "never came"])
	while main.players.get_child_count() >= 2 and waited < 200.0:
		await get_tree().create_timer(0.5).timeout
		waited += 0.5
		me.global_position = main.ground(Vector3(3000.0, 0.0, -6000.0)) + Vector3.UP
	print("%s host: done (cars faded out %d)" % [tag, int(ambient.stats.get("faded_out", 0)) if ambient else -1])
	get_tree().quit()


var census_last := ""


func _run(name: String, speed: float, up: float, secs: float) -> void:
	_along = 0.0
	_seg = 0
	_speed = 0.0
	_up = up
	_place(0.0)
	_tracked.clear()
	await get_tree().create_timer(5.0).timeout        # (the squares round the start, and the first traffic)
	_notes = []
	_speed = speed
	_clock = 0.0
	_moving = true
	var radii := ""
	var far: Node = main.get("far_crowd")
	var far_prev: Dictionary = {}       # far car -> [metres from the player, in sight] at the last look
	var far_gone: Array = []            # each far car that went through the inner edge in sight: how much of it was drawn at its last look
	var far_next := 0.0
	var far_looks := 0
	var far_merged := 0
	var far_swaps: Array = []           # item 291: metres between a far car's last place and the real car it was handed to
	while _clock < secs:
		await get_tree().physics_frame
		if far != null and _clock >= far_next:
			far_next = _clock + 0.1
			far_looks += 1
			var now_far: Dictionary = {}
			var eye: Vector3 = me.global_position + Vector3.UP * 1.6
			if me.get("view_lens") != null and me.view_lens.x > 0.0:
				far.view = [me.view_at, me.view_dir, me.view_lens.x, me.view_lens.y]      # (as the game gives it its camera each frame)
			var said: Dictionary = far.census(eye, main.radio.now(), [me.global_position])
			census_last = "%d people, %d cars, %d lines" % [said["people"], said["cars"], said["lines"].size()]      # (item 676: a census cut short looks like cars gone)
			var faded: Dictionary = {}        # item 676: far car -> fifteenths faded (a closed stretch ahead, a ring), as the shader draws it
			for sl: Array in far.sky_lines:
				faded[str(sl[0])] = int(sl[1])
			for l: String in said["lines"]:
				if not l.begins_with("c "):
					continue
				var parts := l.split(" ")
				var p := Vector3(float(parts[3]), 0.0, float(parts[4]))
				var to := p - eye
				var facing: Vector3 = -me.global_basis.z
				var lens: Vector2 = me.get("view_lens") if me.get("view_lens") != null else Vector2.ZERO
				var in_sight := ViewCone.sees(me.view_at, me.view_dir, lens.x, lens.y, p + Vector3.UP * 0.8, 0.0) if lens.x > 0.0 else absf(rad_to_deg(Vector2(facing.x, facing.z).angle_to(Vector2(to.x, to.z)))) <= VIEW_HALF
				var fid := "%s %s" % [parts[1], parts[2]]
				now_far[fid] = [Vector2(to.x, to.z).length(), in_sight, p, p - far_prev[fid][2] if far_prev.has(fid) else Vector3.ZERO, int(faded.get(fid, 0))]
			# Item 291: a far car whose id a real vehicle now carries was handed over, not lost; that
			# vehicle should stand where the far car was (a swap at the same place, in one step).
			var twins: Dictionary = {}
			for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
				if str(v.get("far_id")) != "" and not v.is_queued_for_deletion():
					twins[str(v.get("far_id"))] = v
			if _clock >= SETTLE:
				for id in far_prev:
					if now_far.has(id):
						continue
					if twins.has(id):
						var off := Vector2((twins[id] as Node3D).global_position.x - far_prev[id][2].x, (twins[id] as Node3D).global_position.z - far_prev[id][2].z).length()
						far_swaps.append(off)
					elif get_tree().get_nodes_in_group("vehicles").any(func(v): return _flat_near(v.global_position, far_prev[id][2], far.MERGE + 1.0) or _flat_near(v.global_position, far_prev[id][2] + far_prev[id][3], far.MERGE + 1.0)):
						far_merged += 1             # (item 291: let go into a real car standing in its place)
					elif far_prev[id][1] and float(far_prev[id][0]) < far.CAR_FROM + 40.0:
						var key := Vector2i(int(str(id).get_slice(" ", 0)), int(str(id).get_slice(" ", 1)))
						far_gone.append([float(far_prev[id][0]), far.car_drawn(float(far_prev[id][0])) * (1.0 - float(far_prev[id][4]) / 15.0), str(far.drops.get(key, "?")), id, ambient.cars.size() if ambient else -1, census_last, _clock])
			far_prev = now_far
		if ambient and radii == "" and _clock > SETTLE:
			radii = "at %.0f m/s the traffic is put on %.0f to %.0f m out (%.0f where seen), taken off past %.0f (past %.0f if seen)" % [ambient.anchor_speed,
				ambient._r("near"), ambient._r("far"), ambient._r("seen_near"), ambient._r("gone"), maxf(ambient._r("gone"), float(ambient.reach["gone_seen"]))]
	_moving = false
	var judged := _notes.filter(func(n): return n["t"] >= SETTLE)
	var ins := judged.filter(func(n): return n["what"] == "in")
	var outs := judged.filter(func(n): return n["what"] == "out")
	var pop_in := ins.filter(func(n): return n["seen"] and n["fade"] < 0.5 and not n.get("twin", false))      # (item 291: a far car's twin is a swap)
	var pop_out := outs.filter(func(n): return n["seen"] and n["fade"] < 0.5)
	var seen_in := ins.filter(func(n): return n["seen"])
	var nearest := INF
	for n in seen_in:
		nearest = minf(nearest, n["d"])
	print("%s %s run, %.0f m/s %.0f m up for %.0f s: %s" % [tag, name, speed, up, secs, radii if radii != "" else "(the radii are the host's)"])
	print("%s %s every car in (metres, s = in sight, f = faded): %s" % [tag, name, " ".join(ins.map(_say_note))])
	print("%s %s every car out: %s" % [tag, name, " ".join(outs.map(_say_note))])
	_verdict(pop_in.is_empty(), "%s: of %d cars that came into being, %d in sight, %d of those drawn whole (popped in)%s" % [name, ins.size(), seen_in.size(), pop_in.size(), _range(pop_in)])
	_verdict(pop_out.is_empty(), "%s: of %d cars that went, %d went in sight drawn whole (popped out)%s" % [name, outs.size(), pop_out.size(), _range(pop_out)])
	_verdict(nearest >= APPEAR_NEAR, "%s: the nearest car to come into being in sight was %.0f m away (at least %.0f)" % [name, nearest, APPEAR_NEAR])
	if far != null:
		var whole := far_gone.filter(func(g): return g[1] >= 0.5)
		print("%s %s far crowd, every stand-in car that went through its inner edge (%.0f m) in sight (metres at its last look / share drawn): %s" % [tag, name, far.CAR_FROM, " ".join(far_gone.map(func(g): return "%.0f/%.1f(%s, id %s, %d real, census %s, at %.1f s)" % [g[0], g[1], g[2], g[3], g[4], g[5], g[6]]))])
		_verdict(whole.is_empty() and far_looks > 10, "%s: of %d far stand-in cars that went in sight at the inner edge, %d were drawn half or more at their last look (popped out), in %d looks" % [name, far_gone.size(), whole.size(), far_looks])
		if not far.view_old:
			var worst: float = far_swaps.max() if not far_swaps.is_empty() else 0.0
			_verdict(worst <= SWAP_OFF, "%s: %d far cars handed over to real ones; the real car at most %.1f m from the far car's last place (at most %.1f)" % [name, far_swaps.size(), worst, SWAP_OFF])
			if ambient:
				print("%s %s hand-overs by the traffic so far: %d made, %d skipped (%d no road, %d no room), %d far cars let go into a real one beside them, %d over its most; popped in: %s" % [tag, name, int(ambient.stats.get("handed_over", 0)),
					int(ambient.stats.get("hand_skipped", 0)), int(ambient.stats.get("hand_no_road", 0)), int(ambient.stats.get("hand_no_room", 0)), far_merged, int(ambient.stats.get("hand_full", 0)), " ".join(pop_in.map(func(n): return "%.0f %s (the game's view test: %.0f now, %s when put on; %s)" % [n["d"], n.get("kind", "?"), n.get("game", -1.0), n.get("put", "?"), n.get("ray", "")]))])
	_verdict(ins.size() + outs.size() >= MEET_LEAST, "%s: %d cars came and went near the player (at least %d to judge by)" % [name, ins.size() + outs.size(), MEET_LEAST])


func _physics_process(delta: float) -> void:
	if me == null or line.size() < 2:
		return
	if _moving:
		_clock += delta
		_place(_speed * delta)
	_watch()


## Moves the player `step` metres on along the motorway.
func _place(step: float) -> void:
	_along += step
	while _seg < line.size() - 2 and _along > line[_seg].distance_to(line[_seg + 1]):
		_along -= line[_seg].distance_to(line[_seg + 1])
		_seg += 1
	var a: Vector3 = line[_seg]
	var b: Vector3 = line[_seg + 1]
	var t := clampf(_along / maxf(0.01, a.distance_to(b)), 0.0, 1.0)
	var flat := a.lerp(b, t)
	var dir := (b - a) * Vector3(1, 0, 1)
	me.global_position = main.ground(flat) + Vector3.UP * _up
	me.rotation.y = atan2(-dir.x, -dir.z)
	me.velocity = Vector3.ZERO
	# Item 291: a camera as the game's chase camera has it, shared as a player shares theirs (headless
	# there is none, and the traffic would judge by the body's facing): behind, above, a little down.
	if me.get("view_lens") != null:
		var ahead := dir.normalized()
		me.view_at = me.global_position + Vector3.UP * 2.5 - ahead * 6.0
		me.view_dir = (ahead + Vector3.DOWN * 0.08).normalized()
		me.view_lens = Vector2(CAM_FOV, CAM_ASPECT)


func _watch() -> void:
	var now: Dictionary = {}
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		if v.is_queued_for_deletion() or v.get("driver_id") == me.name.to_int():
			continue
		now[v.get_instance_id()] = v
	for id in _tracked.keys():
		var t: Dictionary = _tracked[id]
		if not now.has(id):
			_notes.append({"what": "out", "d": t["d"], "seen": t["seen"], "fade": t["fade"], "traffic": t["traffic"], "t": _clock})
			_tracked.erase(id)
	for id in now:
		var v: Node3D = now[id]
		var d := Vector2(v.global_position.x - me.global_position.x, v.global_position.z - me.global_position.z).length()
		var info := {"node": v, "d": d, "seen": _sees(v, d), "fade": float(v.get("fade") if v.get("fade") != null else 0.0),
			"traffic": v.get("autopilot") == true or (_tracked.has(id) and _tracked[id]["traffic"])}
		if not _tracked.has(id):
			_notes.append({"what": "in", "d": d, "seen": info["seen"], "fade": info["fade"], "traffic": info["traffic"], "t": _clock, "twin": str(v.get("far_id")) != "", "kind": str(v.get("def_id")),
				"game": (ambient._in_view(main, v.global_position) if ambient and info["seen"] else -1.0), "put": _put_said(v.global_position), "ray": _ray_said(v) if info["seen"] else ""})
		_tracked[id] = info


## Item 342: two cases set up by hand, the same on every run, for what the runs above catch only now
## and then (a far car kept in sight inside the ring was dropped at KEEP_FROM; a car seen under a deck's
## edge, or behind a lamp post, counted as hidden). --hand-once and --low-old each make one FAIL every time.
# [name, camera, which way it looked, the car, what is in the way]: seed 3's and seed 12's jet runs
const STAGED_SEEN := [
	["B", Vector3(-5289.9, 56.1, 423.8), Vector3(1.0, -0.08, -0.04), Vector3(-4777.6, 13.4, 414.8), "a car whose wheels show under a deck's edge"],
	["C", Vector3(-5328.4, 55.6, 425.2), Vector3(1.0, -0.08, -0.04), Vector3(-4907.6, 12.8, 537.7), "a car behind a lamp post 8 m in front of it"],
]

func _staged() -> void:
	var far: Node = main.get("far_crowd")
	# A: a far car inside the ring, between KEEP_FROM and CAR_FROM, in sight and drawn on the last
	# placing (as when its hand-over could not be made as it crossed): the host asks for it again.
	_along = 0.0
	_seg = 0
	_up = 1.0                  # (on the road: from the air the ring's far cars are kept by item 266's rule)
	_place(0.0)
	await get_tree().create_timer(5.0).timeout
	far.view = [me.view_at, me.view_dir, me.view_lens.x, me.view_lens.y]
	var t: float = main.radio.now()
	var eye: Vector3 = me.global_position + Vector3.UP * 1.6
	var pick := ""
	for k in 240:              # (the far cars' places follow the clock: on half a second at a time until one is in the band)
		for l: String in far.census(eye, t, [])["lines"]:      # (no anchors: every far car, the ring's too)
			if not l.begins_with("c "):
				continue
			var parts := l.split(" ")
			var p := Vector3(float(parts[3]), me.global_position.y, float(parts[4]))
			var d := Vector2(p.x - me.global_position.x, p.z - me.global_position.z).length()
			if d > far.KEEP_FROM + 10.0 and d < far.CAR_FROM - 10.0 and ViewCone.sees(me.view_at, me.view_dir, me.view_lens.x, me.view_lens.y, p + Vector3.UP * 0.8, 0.0) \
					and not get_tree().get_nodes_in_group("vehicles").any(func(v): return _flat_near(v.global_position, p, far.MERGE + 3.0)):
				pick = "%s %s" % [parts[1], parts[2]]
				break
		if pick != "":
			break
		t += 0.5
	if pick == "":
		_verdict(false, "staged A: no far car in sight inside the ring here in two minutes of the clock (the case could not be set up)")
	else:
		far._shown = {Vector2i(int(pick.get_slice(" ", 0)), int(pick.get_slice(" ", 1))): true}
		far._shown_ready = true
		var asked: Array = far.hand_overs([me.global_position], t, [Vector3.ZERO])
		var again := asked.any(func(h): return str(h[0]) == pick)
		_verdict(again, "staged A: a far car (%s) kept in sight inside the ring is asked for again by the host's hand-over (of %d asked for)" % [pick, asked.size()])
	# B and C: the car seen under a way deck's edge from the jet (lines to 1.0 and 2.4 m up meet the deck,
	# to its wheels not), and the one behind a lamp post 8 m in front of it (a line to its middle meets
	# the post, to its side not): the traffic's view test counts each as seen.
	for c: Array in STAGED_SEEN:
		var ahead: Vector3 = (c[2] as Vector3).normalized()
		var cam: Vector3 = c[1]
		var car: Vector3 = c[3]
		me.global_position = cam - Vector3.UP * 2.5 + Vector3(ahead.x, 0.0, ahead.z).normalized() * 6.0
		await get_tree().create_timer(5.0).timeout          # (the squares round it built)
		me.view_at = cam
		me.view_dir = ahead
		me.view_lens = Vector2(CAM_FOV, CAM_ASPECT)
		var space := me.get_world_3d().direct_space_state
		var side := ((car - cam) * Vector3(1, 0, 1)).cross(Vector3.UP).normalized()
		var blocked := func(up: float, out: float) -> bool:
			var q := PhysicsRayQueryParameters3D.create(cam, car + Vector3.UP * up + side * out)
			q.exclude = [me.get_rid()]
			return not space.intersect_ray(q).is_empty()
		var stands: bool = blocked.call(1.0, 0.0) and blocked.call(2.4, 0.0) and (not blocked.call(0.3, 0.0) or not blocked.call(1.0, 1.0) or not blocked.call(1.0, -1.0))
		if not stands:
			_verdict(false, "staged %s: the case no longer stands (the map moved: find it again and change STAGED_SEEN)" % c[0])
			continue
		var said: float = ambient._in_view(main, car)
		_verdict(said < INF, "staged %s: %s %.0f m off counts as seen by the traffic's view test (%s)" % [c[0], c[4], cam.distance_to(car), "seen" if said < INF else "hidden"])


## Item 342: whether `v` is within `metres` of `at` on the ground; a far car let go into a real one is
## judged where it was at its last look and where it had got to at this one (it drove on a look's way).
func _flat_near(v: Vector3, at: Vector3, metres: float) -> bool:
	return Vector2(v.x - at.x, v.z - at.z).length() < metres


## Item 342: where a car that came in sight stands, and what a line from the camera to it meets.
func _ray_said(v: Node3D) -> String:
	var out := "car at %s, camera at %s" % [v.global_position.snapped(Vector3.ONE * 0.1), me.view_at.snapped(Vector3.ONE * 0.1)]
	for up in [0.3, 0.8, 1.0, 1.6]:
		var q := PhysicsRayQueryParameters3D.create(me.view_at, v.global_position + Vector3.UP * up)
		q.exclude = [me.get_rid(), (v as CollisionObject3D).get_rid()]
		var hit: Dictionary = me.get_world_3d().direct_space_state.intersect_ray(q)
		out += "; %.1f up: %s" % [up, "clear" if hit.is_empty() else "%s %s at %s" % [hit.collider.name, hit.collider.get_class(), (hit.position as Vector3).snapped(Vector3.ONE * 0.1)]]
	return out


## Item 291: what the traffic's view test said when a car near `at` was put on (ambient.gd put_log).
func _put_said(at: Vector3) -> String:
	if ambient == null or ambient.get("put_log") == null:
		return "?"
	for e: Array in ambient.put_log:
		if (e[0] as Vector3).distance_to(at) < 6.0:
			return "%.0f, %d ms ago, %.1f m from here, %s" % [float(e[1]), Time.get_ticks_msec() - int(e[2]), (e[0] as Vector3).distance_to(at), str(e[3]) if e.size() > 3 else ""]
	return "not in its log"


## Can the player see this car: facing it, within the view distance, nothing solid between?
func _sees(v: Node3D, d: float) -> bool:
	if d > float(city.shell_within) or d < 0.5:
		return false
	var eye: Vector3 = me.global_position + Vector3.UP * 1.6
	var to: Vector3 = v.global_position + Vector3.UP * 0.8 - eye
	var facing: Vector3 = -me.global_basis.z
	var lens: Vector2 = me.get("view_lens") if me.get("view_lens") != null else Vector2.ZERO
	if lens.x > 0.0:
		# Item 291: the player's own camera, its field of view and the screen's shape (core/view_cone.gd).
		eye = me.view_at
		to = v.global_position + Vector3.UP * 0.8 - eye
		if not ViewCone.sees(eye, me.view_dir, lens.x, lens.y, v.global_position + Vector3.UP * 0.8, 0.0):
			return false
	elif absf(rad_to_deg(Vector2(facing.x, facing.z).angle_to(Vector2(to.x, to.z)))) > VIEW_HALF:
		return false
	var q := PhysicsRayQueryParameters3D.create(eye, eye + to)
	q.exclude = [me.get_rid(), (v as CollisionObject3D).get_rid()]
	var hit: Dictionary = me.get_world_3d().direct_space_state.intersect_ray(q)
	return hit.is_empty() or not (hit.collider is StaticBody3D)


func _say_note(n: Dictionary) -> String:
	return "%.0f%s%s%s%s" % [n["d"], "s" if n["seen"] else "", "t" if n.get("twin", false) else "", "f%.1f" % n["fade"] if n["fade"] > 0.0 else "", "" if n["traffic"] else "(not traffic)"]


func _range(list: Array) -> String:
	if list.is_empty():
		return ""
	var ds: Array = list.map(func(n): return n["d"])
	ds.sort()
	return ", %.0f to %.0f m away (median %.0f)" % [ds[0], ds[-1], ds[ds.size() / 2]]


func _motorway() -> PackedVector3Array:
	var out := PackedVector3Array()
	for w in city.ways.list:
		if str(w["name"]) == "east_west":
			for k in w["keys"]:
				var p: Vector3 = city.ways.pos(k)
				if p.x >= START_X:
					out.append(Vector3(p.x, 0.0, p.z))
	return out


func _ambient() -> Node:
	for n in Hooks.get_children():
		if n.get_script() and str(n.get_script().resource_path).ends_with("ambient.gd"):
			return n
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n.get_script() and str(n.get_script().resource_path).ends_with("scripts/ambient.gd"):
			return n
	return null


func _verdict(ok: bool, what: String) -> void:
	print("%s %s: %s" % [tag, "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
