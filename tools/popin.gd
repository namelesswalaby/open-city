extends Node
## Development tool: cars popping in and out of view on the motorway (walaby, 2026-12-06,
## testing multiplayer with friends: "cars still pop in and out of view on the highway").
##     host:   -- --host --popin [--port=N]                 (needs no window; about a minute and a half)
##     guest:  -- --host --popin --popin-guest  and  -- --join=127.0.0.1 --popin   (the guest drives; the host waits)
##     add --reach-old to the host: the traffic as before item 64 (fixed radii, no fading): must FAIL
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
	while _clock < secs:
		await get_tree().physics_frame
		if far != null and _clock >= far_next:
			far_next = _clock + 0.1
			far_looks += 1
			var now_far: Dictionary = {}
			var eye: Vector3 = me.global_position + Vector3.UP * 1.6
			for l: String in far.census(eye, main.radio.now(), [me.global_position])["lines"]:
				if not l.begins_with("c "):
					continue
				var parts := l.split(" ")
				var p := Vector3(float(parts[3]), 0.0, float(parts[4]))
				var to := p - eye
				var facing: Vector3 = -me.global_basis.z
				now_far["%s %s" % [parts[1], parts[2]]] = [Vector2(to.x, to.z).length(), absf(rad_to_deg(Vector2(facing.x, facing.z).angle_to(Vector2(to.x, to.z)))) <= VIEW_HALF]
			if _clock >= SETTLE:
				for id in far_prev:
					if not now_far.has(id) and far_prev[id][1] and float(far_prev[id][0]) < far.CAR_FROM + 40.0:
						far_gone.append([float(far_prev[id][0]), far.car_drawn(float(far_prev[id][0]))])
			far_prev = now_far
		if ambient and radii == "" and _clock > SETTLE:
			radii = "at %.0f m/s the traffic is put on %.0f to %.0f m out (%.0f where seen), taken off past %.0f (past %.0f if seen)" % [ambient.anchor_speed,
				ambient._r("near"), ambient._r("far"), ambient._r("seen_near"), ambient._r("gone"), maxf(ambient._r("gone"), float(ambient.reach["gone_seen"]))]
	_moving = false
	var judged := _notes.filter(func(n): return n["t"] >= SETTLE)
	var ins := judged.filter(func(n): return n["what"] == "in")
	var outs := judged.filter(func(n): return n["what"] == "out")
	var pop_in := ins.filter(func(n): return n["seen"] and n["fade"] < 0.5)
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
		print("%s %s far crowd, every stand-in car that went through its inner edge (%.0f m) in sight (metres at its last look / share drawn): %s" % [tag, name, far.CAR_FROM, " ".join(far_gone.map(func(g): return "%.0f/%.1f" % [g[0], g[1]]))])
		_verdict(whole.is_empty() and far_looks > 10, "%s: of %d far stand-in cars that went in sight at the inner edge, %d were drawn half or more at their last look (popped out), in %d looks" % [name, far_gone.size(), whole.size(), far_looks])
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
			_notes.append({"what": "in", "d": d, "seen": info["seen"], "fade": info["fade"], "traffic": info["traffic"], "t": _clock})
		_tracked[id] = info


## Can the player see this car: facing it, within the view distance, nothing solid between?
func _sees(v: Node3D, d: float) -> bool:
	if d > float(city.shell_within) or d < 0.5:
		return false
	var eye: Vector3 = me.global_position + Vector3.UP * 1.6
	var to: Vector3 = v.global_position + Vector3.UP * 0.8 - eye
	var facing: Vector3 = -me.global_basis.z
	if absf(rad_to_deg(Vector2(facing.x, facing.z).angle_to(Vector2(to.x, to.z)))) > VIEW_HALF:
		return false
	var q := PhysicsRayQueryParameters3D.create(eye, eye + to)
	q.exclude = [me.get_rid(), (v as CollisionObject3D).get_rid()]
	var hit: Dictionary = me.get_world_3d().direct_space_state.intersect_ray(q)
	return hit.is_empty() or not (hit.collider is StaticBody3D)


func _say_note(n: Dictionary) -> String:
	return "%.0f%s%s%s" % [n["d"], "s" if n["seen"] else "", "f%.1f" % n["fade"] if n["fade"] > 0.0 else "", "" if n["traffic"] else "(not traffic)"]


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
