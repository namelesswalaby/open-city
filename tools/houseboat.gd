extends Node
## Check: player homes, step H10, the houseboat that moves (DEVLOG Iteration 216, Part 3, S5 and
## Part 4 H10; core/home.gd "a home that moves", core/home_hull.gd, core/aboard.gd). Both copies:
##     host:  -- --host --houseboat --lag=150 [--port=N]
##     guest: -- --join=127.0.0.1 --houseboat --lag=150 --player-secret=houseboat-guest [--port=N]
## The host stands a place of its own on deep open water: a houseboat (mods/base/vehicles/houseboat.json)
## whose berth is that place, and takes it as its home (its door open). Its hull carries the home's
## scene: the cabin, its door, the bed and the chest, and a fore deck with the helm.
##   V1 it stands at its berth afloat and level, walkable, its place known with a bed and a chest, on
##      the host and on the guest's machine (the hull by the same name).
##   V2 only the owner takes the wheel: the guest's request refused, the host's taken.
##   L1 the host's lap on foot at full pace (sprinting four lengths, deck to cabin's end and back,
##      twice) with the hull at rest: it never leaves the hull (its inside) and stays aboard.
##   L2 the same lap with the hull at full throttle and full lock: within 0.2 m of L1 at every
##      moment, in the hull's space, facing within 2 degrees; never out of its inside, never let go.
##   G1 the guest stands in the cabin, then crouch-walks up and down it, while the hull runs at full
##      lock: the host sees it within 0.3 m in the hull's space (with --lag=150; the walk judged after
##      the delay that fits best is taken out, as tools/aboard.gd does).
##   H1 the home goes with it: at full lock the host is inside the cabin (the truce holds between it
##      and the guest), at its bed (it may lie down) and at its chest.
##   D1 the door locked while it moves: the guest is put out of the cabin onto the fore deck, still
##      aboard the hull.
##   R1 asked back: the guest's asking refused (not its home); the host's, from aboard, puts the hull
##      at its berth (on both machines, within 1 m) with the host still aboard; asked again at once,
##      refused.
##   R2 its owner not in the game (the home given up): the hull, pushed away, is back at its berth.
## Break, on the host: `--houseboat-break=aboard` (aboard off on both machines: the host hands it to
## the guest): L2 and G1 must FAIL (the guest is seen left behind).

const Aboard := preload("res://core/aboard.gd")
const WorldSave := preload("res://core/world_save.gd")
const BedMark := preload("res://core/homes/bed.gd")
const ChestMark := preload("res://core/homes/chest.gd")
const PID := "_test_hb"
const HULL := "Hull__test_hb"
const VEHICLE := "base:houseboat"
const CHECKS := 9
const START := Vector3(0.0, -0.35, 5.4)       # the lap's start, on the fore deck, in the hull's space
const LEG := 1.15                             # seconds a length at full pace (8.5 m/s: about 9.8 m)
const GUEST_AT := Vector3(0.7, -0.35, -2.0)   # the guest's place in the cabin
const BED_AT := Vector3(-0.1, -0.35, -5.6)     # the host at the bed and the chest (both within reach)

var main: Node
var me: Node3D
var homes: Node
var hull: Node3D
var failed := 0
var checks := 0
var phase := ""
var breaking := false
var report := {}                              # (the host: what the guest sent last)
var seen: Array = []                          # (the host: [clock, local] of the guest as drawn here)
var mine: Array = []                          # (the guest: [clock, local] of its own player)
var gp: Node3D                                # (the host: the guest's player)
var _watch := false


func _ready() -> void:
	process_priority = 1000                   # what is drawn is measured after everything has moved


func run(m: Node) -> void:
	main = m
	homes = main.homes
	breaking = "--houseboat-break=aboard" in OS.get_cmdline_user_args()
	Aboard.lag_world = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	Net.shared_changed.connect(_shared)
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _shared(key, value) -> void:
	if key == "hb_phase":
		phase = str(value)
	elif key == "hb_place" and not multiplayer.is_server() and not homes.moving.has(PID):
		homes.place(value)
	elif key == "hb_break" and not multiplayer.is_server():
		Aboard.off = bool(value)


func _now() -> float:
	return Time.get_unix_time_from_system()


# --- the host ---

func _host() -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	if breaking:
		Aboard.off = true
		Net.share("hb_break", true)
		print("HOUSEBOAT --houseboat-break=aboard: aboard is off on both machines")
	var level := float(main.city.water_level)
	var spot := _deep_water(level)
	if spot == Vector3.INF:
		_check(false, "V1 deep open water in the map")
		_end()
		return
	await _until(func(): return str(main.world_save.keys.get(1, "")) != "", 10.0)
	var key := str(main.world_save.keys.get(1, ""))
	main.world_save.data["players"][key]["home"] = PID
	main.world_save.data["players"][key]["door"] = "open"
	main.world_save.changed()
	var entry := {"id": PID, "vehicle": VEHICLE, "at": [spot.x, spot.z], "yaw": 30.0, "height": level}
	var why: String = homes.place(entry)
	Net.share("hb_place", entry)
	await _until(func(): return homes.places.has(PID), 5.0)
	hull = homes.moving.get(PID, {}).get("hull")
	if why != "" or not is_instance_valid(hull):
		_check(false, "V1 the houseboat stands at its place (%s)" % why)
		_end()
		return
	print("HOUSEBOAT its berth: %.1f m deep water at %s" % [level - main.city.height(spot.x, spot.z), spot.snapped(Vector3.ONE)])
	_place(me, Vector3(0, -0.35, 6.0), 0.0)        # (on its fore deck, out of the water, as it settles)
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		_check(false, "V1 a guest joins (none after %.0f s)" % waited)
		_end()
		return
	var guest: int = multiplayer.get_peers()[0]
	await _until(func(): return main.players.get_node_or_null(str(guest)) != null, 10.0)
	gp = main.players.get_node_or_null(str(guest))
	await _wait(5.0)                               # it settles; the guest sees it
	Net.share("hb_phase", "report")
	await _until(func(): return report.get("phase", "") == "report", 10.0)

	# V1
	var rest := level - float(hull.boat["draft"]) - float(hull.boat["hull"][0].y)
	var tilt := rad_to_deg(acos(clampf(hull.global_basis.y.dot(Vector3.UP), -1.0, 1.0)))
	var off: float = main.home_hull.away(PID)
	_check(hull.is_in_group("walkable") and homes.places.has(PID) and homes.mark_of(PID, BedMark) != null and homes.mark_of(PID, ChestMark) != null
		and absf(hull.global_position.y - rest) < 0.15 and tilt < 3.0 and off < 2.0 and bool(report.get("stood", false)),
		"V1 it stands at its berth (%.2f m off) afloat (its zero %.2f m from where it floats at its draft) and level (%.1f degrees), walkable, its place known with a bed and a chest; the guest's machine: %s" % [off, hull.global_position.y - rest, tilt, report.get("stood_said", "?")])

	# V2
	Net.share("hb_phase", "wheel")
	await _wait(1.5)
	var guest_refused: bool = int(hull.driver_id) == 0
	me.set("pending_vehicle", hull)      # as E does (item 802)
	hull.rpc_id(1, "request_enter")
	await _wait(0.3)
	var host_took: bool = int(hull.driver_id) == 1
	hull.rpc_id(1, "request_exit")
	await _wait(0.3)
	_check(guest_refused and host_took and int(hull.driver_id) == 0, "V2 only its owner takes the wheel: the guest's request refused (%s), the host's taken (%s), and let go" % [guest_refused, host_took])

	# L1: the lap at rest.
	var at_rest := await _lap()
	# The hull at full throttle and full lock, settled into its turn.
	hull.autopilot = true
	hull.in_throttle = 1.0
	hull.in_steer = 1.0
	_place(me, Vector3(-0.7, -0.35, 6.2), 0.0)
	var t := 0.0
	var yaw_was := Aboard.yaw_of(hull.global_basis)
	while t < 14.0:
		await _wait(0.5)
		t += 0.5
	var spin := absf(wrapf(Aboard.yaw_of(hull.global_basis) - yaw_was, -PI, PI))
	var speed: float = (hull as RigidBody3D).linear_velocity.length()
	var rate := rad_to_deg((hull as RigidBody3D).angular_velocity.y)
	print("HOUSEBOAT under way: %.2f m/s (top_speed %.1f), turning %.1f degrees a second" % [speed, hull.boat["top_speed"], rate])
	var under_way := await _lap()
	var w := _lap_worst(at_rest, under_way)
	print("HOUSEBOAT the lap's worst: %s" % w["at"])
	_check(w["n"] > 100 and w["out_rest"] == 0 and w["off_rest"] == 0, "L1 the lap at rest, full pace (%d frames, %.1f m covered): out of its inside %d, not aboard %d" % [at_rest.size(), w["walked"], w["out_rest"], w["off_rest"]])
	_check(speed > 0.5 * float(hull.boat["top_speed"]) and absf(rate) > 2.0 and w["n"] > 100 and w["most"] <= 0.2 and w["turn"] <= 2.0 and w["out"] == 0 and w["off"] == 0,
		"L2 the same lap at full throttle and full lock (%.2f m/s, %.1f degrees a second): at most %.3f m from the lap at rest in the hull's space (0.2), facing %.2f degrees (2), out of its inside %d, not aboard %d, over %d frames" % [speed, rate, w["most"], w["turn"], w["out"], w["off"], w["n"]])

	# G1: the guest aboard, seen from here.
	_place(me, Vector3(-0.7, -0.35, 6.2), 0.0)
	Net.share("hb_phase", "board")
	await _wait(2.0)
	seen.clear()
	_watch = true
	Net.share("hb_phase", "walk")
	await _until(func(): return report.get("phase", "") == "walked", 30.0)
	_watch = false
	var g := _compare(report.get("track", []))
	_check(g["n"] > 100 and g["stand"] <= 0.3 and g["walk"] <= 0.3 and str(gp.aboard) == HULL,
		"G1 the host sees the guest in the hull's space (lag %d ms) at full lock: standing at most %.3f m from where the guest is (0.3); crouch-walking, drawn %d ms late and then at most %.3f m (0.3; %.3f m before the delay is taken out); over %d frames; aboard '%s', claims refused %d" % [int(Net.lag * 1000.0), g["stand"], g["late"], g["walk"], g["walk_raw"], g["n"], gp.aboard, gp.aboard_refused])

	# H1: the home goes with it.
	_place(me, BED_AT, PI)
	await _wait(0.8)
	var inside: bool = homes.is_inside(PID, me.global_position)
	var truce: bool = homes.truce(guest, 1)
	var lie: String = main.home_bed.try_lie(1, PID)
	main.home_bed.in_bed.erase(1)
	var chest: Array = main.home_chest._owner_at_chest(1, PID)
	_check(inside and truce and lie == "" and str(chest[0]) == "", "H1 at full lock the host is inside the cabin (%s), the truce holds between it and the guest (%s), it may lie in the bed ('%s') and is at the chest ('%s')" % [inside, truce, lie, chest[0]])

	# D1: the door locked while it moves.
	Net.share("hb_phase", "cabin")
	await _wait(1.5)
	var was_in: bool = homes.is_inside(PID, gp.global_position)
	var put_was: int = homes.put_out_count
	main.world_save.data["players"][key]["door"] = "locked"
	main.world_save.changed()
	await _wait(1.5)
	var gl: Vector3 = hull.global_transform.affine_inverse() * gp.global_position
	_check(was_in and homes.put_out_count > put_was and not homes.is_inside(PID, gp.global_position) and gl.z > 4.2 and Aboard.reach_local(hull, gl) < 0.2 and str(gp.aboard) == HULL,
		"D1 the door locked while it moves: the guest, in the cabin (%s), is put out (%d times) onto the fore deck (z %.2f in the hull's space, %.2f m from its inside), aboard '%s'" % [was_in, homes.put_out_count - put_was, gl.z, Aboard.reach_local(hull, gl), gp.aboard])
	main.world_save.data["players"][key]["door"] = "open"
	main.world_save.changed()

	# R1: asked back.
	hull.autopilot = false
	hull.in_throttle = 0.0
	hull.in_steer = 0.0
	await _wait(1.0)
	var away_before: float = main.home_hull.away(PID)
	Net.share("hb_phase", "ask")
	await _wait(1.5)
	var guest_said := str(main.home_hull.last_answer.get(guest, "?"))
	var back_before: int = main.home_hull.returned_count
	_place(me, Vector3(0.0, -0.35, 0.0), 0.0)
	await _wait(0.6)
	main.home_hull.request_return(PID)
	await _wait(2.0)
	var host_said := str(main.home_hull.last_answer.get(1, "?"))
	var off_host: float = main.home_hull.away(PID)
	var still_aboard: bool = me.aboard == HULL and Aboard.reach(hull, me.global_position) < 0.2
	Net.share("hb_phase", "where")
	await _until(func(): return report.get("phase", "") == "where", 10.0)
	main.home_hull.request_return(PID)
	await _wait(0.3)
	var again := str(main.home_hull.last_answer.get(1, "?"))
	_check(away_before > 3.0 and guest_said != "" and host_said == "" and main.home_hull.returned_count > back_before and off_host < 1.0 and float(report.get("away", INF)) < 1.0 and still_aboard and again.begins_with("Once"),
		"R1 asked back from %.1f m away: the guest refused ('%s'); the host, aboard, answered ('%s'): %.2f m from its berth on the host, %.2f m on the guest's machine, the host still aboard (%s); asked again at once: '%s'" % [away_before, guest_said, host_said, off_host, float(report.get("away", INF)), still_aboard, again])

	# R2: its owner not in the game.
	_place(me, Vector3(0, 0, 0), 0.0, true)
	await _wait(0.5)
	var t2: Transform3D = hull.global_transform
	t2.origin += Vector3(25, 0, 0)
	hull.global_transform = t2
	PhysicsServer3D.body_set_state(hull.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, t2)
	await _wait(0.2)
	var pushed: float = main.home_hull.away(PID)
	main.world_save.data["players"][key]["home"] = ""
	main.world_save.changed()
	await _wait(1.5)
	_check(pushed > 20.0 and main.home_hull.away(PID) < 1.0, "R2 nobody's home in the game: pushed %.1f m off, it is back at its berth (%.2f m) within 1.5 s" % [pushed, main.home_hull.away(PID)])
	Net.share("hb_phase", "end")
	await _wait(1.0)
	_end()


## The host's own lap on foot: [[clock since start, local - start, facing in the hull's space, metres out of its inside, aboard]].
func _lap() -> Array:
	_place(me, START, 0.0)
	await _wait(0.8)
	var from: Vector3 = hull.global_transform.affine_inverse() * me.global_position
	var yaw0: float = me.rotation.y - Aboard.yaw_of(hull.global_basis)
	var out: Array = []
	Input.action_press("sprint")
	me.stamina = 1.0
	me.auto_move = true
	var steps := 0                            # (the lap's clock is the physics steps, not the wall's: a stall of the
	var turned := 0                           # process would move a turn, and two laps would differ for that alone)
	var per := 1.0 / Engine.physics_ticks_per_second
	while steps * per < LEG * 4.0:
		await get_tree().physics_frame
		steps += 1
		var lt := steps * per
		if lt >= LEG * (turned + 1) and turned < 3:
			turned += 1
			me.rotation.y += PI
		var local: Vector3 = hull.global_transform.affine_inverse() * me.global_position
		out.append([lt, local - from, wrapf(me.rotation.y - Aboard.yaw_of(hull.global_basis) - yaw0 - PI * turned, -PI, PI), Aboard.reach_local(hull, local), me.aboard == HULL])
	me.auto_move = false
	Input.action_release("sprint")
	await _wait(0.5)
	return out


func _lap_worst(a: Array, b: Array) -> Dictionary:
	var r := {"at": "", "most": 0.0, "turn": 0.0, "out": 0, "off": 0, "out_rest": 0, "off_rest": 0, "n": 0, "walked": 0.0}
	for s in a:
		if float(s[3]) > 0.05:
			r["out_rest"] += 1
		if not bool(s[4]):
			r["off_rest"] += 1
		r["walked"] = maxf(r["walked"], Vector3(s[1]).length())
	var j := 0
	for s in b:
		var t := float(s[0])
		if t > LEG * 4.0 - 0.05:
			break
		while j + 1 < a.size() and float(a[j + 1][0]) < t:
			j += 1
		if j + 1 >= a.size():
			break
		var f := clampf((t - float(a[j][0])) / maxf(float(a[j + 1][0]) - float(a[j][0]), 0.0001), 0.0, 1.0)
		var there: Vector3 = Vector3(a[j][1]).lerp(Vector3(a[j + 1][1]), f)
		var d := Vector3(s[1]).distance_to(there)
		if d > 0.1 and r.get("told", 0) < 12:
			r["told"] = r.get("told", 0) + 1
			print("HOUSEBOAT lap apart %.3f s: under way %s, at rest %s (%.3f m)" % [t, Vector3(s[1]).snapped(Vector3.ONE * 0.01), there.snapped(Vector3.ONE * 0.01), d])
		if d > r["most"]:
			r["at"] = "%.2f s in: %s under way, %s at rest" % [t, Vector3(s[1]).snapped(Vector3.ONE * 0.01), there.snapped(Vector3.ONE * 0.01)]
		r["most"] = maxf(r["most"], d)
		r["turn"] = maxf(r["turn"], absf(rad_to_deg(float(s[2]))))
		if float(s[3]) > 0.05:
			r["out"] += 1
		if not bool(s[4]):
			r["off"] += 1
		r["n"] += 1
	return r


func _physics_process(_delta: float) -> void:
	if _watch and gp != null and is_instance_valid(hull):
		seen.append([_now(), hull.global_transform.affine_inverse() * gp.global_position, str(gp.aboard)])


func _process(_delta: float) -> void:
	if _watch and gp != null and is_instance_valid(hull):
		seen.append([_now(), hull.global_transform.affine_inverse() * gp.global_position, str(gp.aboard)])


## The guest's own track against what the host drew of it at the same clock (both copies on one
## machine read one clock): standing as it is; walking after the delay that fits best (0 to 400 ms).
func _compare(track: Array) -> Dictionary:
	var stand := _worst(track, 0.0, false)
	var walk_raw := _worst(track, 0.0, true)
	var best := INF
	var late := 0
	for ms in range(0, 401, 10):
		var w := _worst(track, ms / 1000.0, true)
		if float(w["e"]) < best:
			best = w["e"]
			late = ms
	return {"stand": stand["e"], "walk": best, "walk_raw": walk_raw["e"], "late": late, "n": int(stand["n"]) + int(walk_raw["n"])}


func _worst(track: Array, shift: float, walking: bool) -> Dictionary:
	var worst := 0.0
	var n := 0
	var j := 0
	for s in seen:
		var c: float = float(s[0]) - shift
		while j + 1 < track.size() and float(track[j + 1][0]) < c:
			j += 1
		if j + 1 >= track.size():
			break
		if float(track[j][0]) > c:
			continue
		var a: Array = track[j]
		var b: Array = track[j + 1]
		if bool(a[2]) != walking or bool(b[2]) != walking:
			continue
		var f := clampf((c - float(a[0])) / maxf(float(b[0]) - float(a[0]), 0.0001), 0.0, 1.0)
		worst = maxf(worst, Vector3(s[1]).distance_to(Vector3(a[1]).lerp(Vector3(b[1]), f)))
		n += 1
	return {"e": worst, "n": n}


@rpc("any_peer", "reliable")
func _report(data: Dictionary) -> void:
	report = data


# --- the guest ---

func _guest() -> void:
	if Net.shared.has("hb_place") and not homes.moving.has(PID):
		homes.place(Net.shared["hb_place"])
	if Net.shared.has("hb_break"):
		Aboard.off = bool(Net.shared["hb_break"])
	await _phase("report")
	hull = main.entities.get_node_or_null(HULL)
	var stood: bool = hull != null and hull.is_in_group("walkable") and homes.places.has(PID) and homes.mark_of(PID, BedMark) != null and homes.mark_of(PID, ChestMark) != null
	_report.rpc_id(1, {"phase": "report", "stood": stood, "stood_said": "hull %s, walkable %s, place %s" % [hull != null, hull != null and hull.is_in_group("walkable"), homes.places.has(PID)]})
	await _phase("wheel")
	if hull != null:
		me.set("pending_vehicle", hull)      # as E does (item 802)
		hull.rpc_id(1, "request_enter")
	await _phase("board")
	_place(me, GUEST_AT, 0.0)
	await _phase("walk")
	mine.clear()
	var t0 := _now()
	var walking := false
	var turn_at := 0.0
	while _now() - t0 < 14.0:
		await get_tree().physics_frame
		var lt := _now() - t0
		if lt > 5.0 and lt < 11.0 and not walking:
			walking = true
			me.stance = "crouch"
			me.auto_move = true
			turn_at = _now() + 1.2
		elif lt >= 11.0 and walking:
			walking = false
			me.auto_move = false
		if walking and _now() >= turn_at:
			me.rotation.y += PI
			turn_at = _now() + 2.4
		var local: Vector3 = hull.global_transform.affine_inverse() * me.global_position if is_instance_valid(hull) else me.global_position
		mine.append([_now(), local, lt])
	me.stance = ""
	# Standing and walking are each judged only from a quarter second into them (the first steps of a
	# walk are drawn from a standing start, and are the network's delay either way).
	var clean: Array = []
	for s in mine:
		var lt: float = s[2]
		if lt > 5.25 and lt < 11.0:
			clean.append([s[0], s[1], true])
		elif (lt > 0.5 and lt < 4.75) or lt > 11.75:
			clean.append([s[0], s[1], false])
	_report.rpc_id(1, {"phase": "walked", "track": clean})
	await _phase("cabin")
	_place(me, GUEST_AT, 0.0)
	await _phase("ask")
	main.home_hull.request_return.rpc_id(1, PID)
	await _phase("where")
	await _wait(1.0)
	var off: float = main.home_hull.away(PID)
	_report.rpc_id(1, {"phase": "where", "away": off})
	await _phase("end")
	print("HOUSEBOAT guest: done")
	get_tree().quit()


func _phase(p: String) -> void:
	var t := 0.0
	while phase != p and t < 120.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
	if phase != p and phase != "end":
		print("HOUSEBOAT guest: no phase '%s' (at '%s')" % [p, phase])


# --- both ---

func _place(who: Node3D, at: Vector3, yaw: float, ground := false) -> void:
	if ground:
		var sp := Vector3(0, 0, 0)
		who.global_position = main.ground(sp) + Vector3(0, 1.0, 0)
		return
	who.global_position = hull.global_transform * at
	who.rotation.y = Aboard.yaw_of(hull.global_basis) + yaw
	if who.get("velocity") != null:
		who.velocity = Vector3.ZERO


## Deep open water: at least 4 m deep, and still that deep 80 m round it.
func _deep_water(level: float) -> Vector3:
	var city = main.city
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 6.0
			var ok := true
			for k in 9:
				var q := p + (Vector3(sin(k * PI / 4.0), 0.0, cos(k * PI / 4.0)) * 80.0 if k < 8 else Vector3.ZERO)
				if city.height(q.x, q.z) > level - 4.0:
					ok = false
					break
			if ok:
				return Vector3(p.x, level, p.z)
	return Vector3.INF


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", what])


func _end() -> void:
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: houseboat, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("HOUSEBOAT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	Net.share("hb_phase", "end")
	await _wait(0.5)
	get_tree().quit()
