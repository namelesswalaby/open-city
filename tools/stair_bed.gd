extends Node
## Check: item 337 (walaby, 2026-12-08, in Windows 181's house: "characters legs clip thru the staricase
## while walking up it, when prompted to lie down character just stands there and the day is reset").
## Both copies run it, the host and one guest:
##     host:  -- --host --stairbed [--stairbed-break=feet|bed]
##     guest: -- --join=127.0.0.1 --stairbed --player-secret=stairbed-guest
## The host stands a house (base:house) of its own 40 m over the ground near the spawn, away from the
## city, and two stairs of its own beside it. The host's body walks with the move key, as a player does,
## and its figure is animated by the check each step (a headless machine draws no limbs:
## core/figure.gd animate). A foot's gap is its sole's height over what a ray straight down from over
## it meets, the check's own ray, not the figure's.
##   F1  up the house's stairs (its Route, R2 to R3): it climbs 2.5 m or more, and no sole is ever more
##       than 4 cm below what is under it
##   F2  up a stair of real steps (10 steps, 0.18 m by 0.28 m, the check's own boxes): the same
##   F3  up a slope of 25 degrees: the same
##   B1  the rule base:beds at "host": the host presses Use at the house's bed; when the night passes,
##       its body is drawn lying, on the host and on the guest's machine
##   B2  two seconds later it stands again within reach of the bed, upright, on both machines
##   B3  the rule at "everyone": the guest lies down in the same bed, then the host: when the night
##       passes both are drawn lying, on both machines
## Breaks, on the host: `--stairbed-break=feet` (the figures' feet left as the walk has them: F1 to F3
## must FAIL), `--stairbed-break=bed` (nobody drawn lying: B1 and B3 must FAIL).

const BedMark := preload("res://core/homes/bed.gd")
const HomeBed := preload("res://core/home_bed.gd")
const CHECKS := 6
const PID := "_test_house"
const SINK := 0.04               # metres a sole may sit below what is under it

var main: Node
var homes: Node
var bed: Node
var failed := 0
var checks := 0
var break_feet := false


func _physics_process(_delta: float) -> void:
	if main != null and multiplayer.multiplayer_peer != null and multiplayer.is_server():
		main.combat._fall_of.clear()            # (the check's teleports are not falls)


func run(m: Node) -> void:
	main = m
	homes = main.homes
	bed = main.home_bed
	if not multiplayer.is_server():
		await _guest()
		return
	var args := OS.get_cmdline_user_args()
	break_feet = args.has("--stairbed-break=feet")
	HomeBed.no_lie = args.has("--stairbed-break=bed")
	get_tree().create_timer(170.0).timeout.connect(func():
		print("CHECK FAIL: stairbed, the check finished in 170 s")
		failed += 1
		_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:real_clock", false)
	var me: CharacterBody3D = main.local_player()
	if break_feet and me.figure != null:
		me.figure.feet_off = true

	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var g: float = main.ground(Vector3(spawn.x, spawn.y + 30.0, spawn.z)).y
	var entry := {"id": PID, "home": "base:house", "at": [spawn.x, spawn.z], "yaw": 0, "height": g + 40.0}
	var stood: bool = homes.place(entry) == ""
	Net.share("stairbedcheck_places", [entry])
	var base := Vector3(spawn.x + 30.0, g + 40.0, spawn.z)
	_build_stairs(base)

	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	var guest: Node3D = null
	for p in main.players.get_children():
		if not p.is_local:
			guest = p
	if guest == null or not stood or me.figure == null:
		print("CHECK FAIL: stairbed, the house stood (%s), the host has a figure (%s) and a guest joined (%s)" % [stood, me.figure != null, guest != null])
		failed += 1
		_end()
		return
	var gid: int = guest.peer_id
	await _wait(1.0)

	# F1: the house's stairs.
	var route := _route()
	var r: Dictionary = {}
	var up := 1                  # (item 336: the stairs are the Route's two points with the most rise between them, not R2 to R3)
	for k in range(1, route.size() - 1):
		if route[k + 1].y - route[k].y > route[up + 1].y - route[up].y:
			up = k
	if route.size() >= 3:
		r = await _climb(me, route[up] + Vector3(0, 0.2, 0), route[up + 1])
	_check(r.get("rise", 0.0) >= 2.5 and r.get("worst", -9.0) >= -SINK and r.get("frames", 0) > 30, "F1 up the house's stairs: climbed %.2f m (2.5 wanted) in %d steps planted; the lowest sole %.3f m against what is under it (%.2f allowed)%s" % [r.get("rise", 0.0), r.get("frames", 0), r.get("worst", -9.0), -SINK, r.get("at", "")])

	# F2: real steps.
	r = await _climb(me, base + Vector3(0, 0.1, 1.5), base + Vector3(0, 1.8, -3.6))
	_check(r.get("rise", 0.0) >= 1.6 and r.get("worst", -9.0) >= -SINK and r.get("frames", 0) > 30, "F2 up 10 real steps (0.18 m by 0.28 m): climbed %.2f m (1.6 wanted) in %d steps planted; the lowest sole %.3f m (%.2f allowed)%s" % [r.get("rise", 0.0), r.get("frames", 0), r.get("worst", -9.0), -SINK, r.get("at", "")])

	# F3: a slope.
	r = await _climb(me, base + Vector3(6, 0.1, 1.5), base + Vector3(6, 1.9, -3.6))
	_check(r.get("rise", 0.0) >= 1.5 and r.get("worst", -9.0) >= -SINK and r.get("frames", 0) > 30, "F3 up a slope of 25 degrees: climbed %.2f m (1.5 wanted) in %d steps planted; the lowest sole %.3f m (%.2f allowed)%s" % [r.get("rise", 0.0), r.get("frames", 0), r.get("worst", -9.0), -SINK, r.get("at", "")])

	# B1, B2: the host alone lies down (the rule at "host").
	Rules.set_value("base:beds", 1)
	Rules.set_value("base:time_of_day", 22.0)
	var fades0: int = bed.fades
	await _go(me, _bed_spot())
	_step("watch")
	await _press()
	await _until(func(): return bed.fades > fades0, 6.0)
	var host_saw: bool = bed.lying_at_fade.get(1, false)
	var told = await _step("seen")
	_check(bed.fades > fades0 and host_saw and told is Dictionary and told.get("host_lying", false), "B1 the host lay down and the night passed (%s): its body drawn lying on the host (%s) and on the guest's machine (%s)" % [bed.fades > fades0, host_saw, _said(told, "host_lying")])
	await _wait(2.0)
	var mark: Node3D = homes.mark_of(PID, BedMark)
	var near: bool = mark != null and mark.global_position.distance_to(me.global_position) <= bed.REACH
	told = await _step("up")
	_check(not me.lying_shown() and me._bed_t <= 0.0 and near and told is Dictionary and told.get("host_up", false), "B2 two seconds on, up again beside the bed: upright on the host (%s), %.2f m from the bed's mark (%.1f allowed), upright on the guest's machine (%s)" % [not me.lying_shown() and me._bed_t <= 0.0, mark.global_position.distance_to(me.global_position) if mark else -1.0, bed.REACH, _said(told, "host_up")])

	# B3: both lie down (the rule at "everyone").
	Rules.set_value("base:beds", 2)
	Rules.set_value("base:time_of_day", 22.0)
	fades0 = bed.fades
	told = await _step("lie")
	await _go(me, _bed_spot() + Vector3(0.3, 0, 0))
	await _press()
	await _until(func(): return bed.fades > fades0, 6.0)
	var saw_both: bool = bed.lying_at_fade.get(1, false) and bed.lying_at_fade.get(gid, false)
	told = await _step("seen")
	_check(bed.fades > fades0 and saw_both and told is Dictionary and told.get("host_lying", false) and told.get("me_lying", false), "B3 both lay down and the night passed (%s): both drawn lying on the host (%s), and on the guest's machine the host (%s) and itself (%s)" % [bed.fades > fades0, saw_both, _said(told, "host_lying"), _said(told, "me_lying")])
	_step("done")
	await _wait(0.5)
	_end()


## Walk the host's body from `from` towards `to` with the move key, animating its figure each step,
## and measure each sole against what is under it. {"rise", "worst", "frames", "at"}.
func _climb(me: CharacterBody3D, from: Vector3, to: Vector3) -> Dictionary:
	me.global_position = from
	me.velocity = Vector3.ZERO
	for i in 20:
		await get_tree().physics_frame
		me.figure.animate(1.0 / Engine.physics_ticks_per_second)
	var y0 := me.global_position.y
	var worst := INF
	var at := ""
	var frames := 0
	var legs: Dictionary = (me.figure.def.get("feet", {}) as Dictionary).get("legs", {"shin_l": "thigh_l", "shin_r": "thigh_r"})
	var sole_at: Vector3 = me.figure._v3((me.figure.def.get("feet", {}) as Dictionary).get("sole", [0, -0.48, 0.04]))
	var space := me.get_world_3d().direct_space_state
	Input.action_press("move_fwd")
	for i in int(Engine.physics_ticks_per_second * 8.0):
		var way := to - me.global_position
		way.y = 0.0
		if way.length() < 0.4:
			break
		me.rotation.y = atan2(-way.x, -way.z)
		await get_tree().physics_frame
		me.figure.animate(1.0 / Engine.physics_ticks_per_second)
		if not me.is_on_floor():
			continue
		frames += 1
		for shin in legs:
			var sole: Vector3 = me.figure.parts[shin].global_transform * sole_at
			var q := PhysicsRayQueryParameters3D.create(sole + Vector3.UP * 0.6, sole + Vector3.DOWN * 0.6)
			q.exclude = [me.get_rid()]
			var hit := space.intersect_ray(q)
			if hit.is_empty():
				continue
			var gap: float = sole.y - hit.position.y
			if gap < worst:
				worst = gap
				at = ", at %s (%s, the body %.2f m up)" % [str(sole.snapped(Vector3.ONE * 0.01)), shin, me.global_position.y - y0]
	Input.action_release("move_fwd")
	for i in 10:
		await get_tree().physics_frame
	return {"rise": me.global_position.y - y0, "worst": worst if worst != INF else -9.0, "frames": frames, "at": at}


## Two stairs beside the house: 10 real steps at x 0, and a slope of 25 degrees at x 6 (both going -z).
func _build_stairs(base: Vector3) -> void:
	var holder := StaticBody3D.new()
	holder.name = "StairBedStairs"
	main.add_child(holder)
	holder.global_position = base
	var floor_shape := CollisionShape3D.new()
	var fb := BoxShape3D.new()
	fb.size = Vector3(14, 0.2, 14)
	floor_shape.shape = fb
	floor_shape.position = Vector3(3, -0.1, 0)
	holder.add_child(floor_shape)
	for i in 10:
		var c := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = Vector3(1.4, 0.18 * (i + 1), 0.28)
		c.shape = b
		c.position = Vector3(0, 0.09 * (i + 1), -0.28 * i)
		holder.add_child(c)
	var top := CollisionShape3D.new()
	var tb := BoxShape3D.new()
	tb.size = Vector3(1.4, 1.8, 3.0)
	top.shape = tb
	top.position = Vector3(0, 0.9, -2.8 - 1.5 + 0.14)
	holder.add_child(top)
	var ramp := CollisionShape3D.new()
	var rb := BoxShape3D.new()
	var length := 1.9 / sin(deg_to_rad(25.0))
	rb.size = Vector3(1.4, 0.2, length)
	ramp.shape = rb
	ramp.rotation.x = deg_to_rad(25.0)
	ramp.position = Vector3(6, 0.95 - 0.1 * cos(deg_to_rad(25.0)), -cos(deg_to_rad(25.0)) * length * 0.5)
	holder.add_child(ramp)
	var landing := CollisionShape3D.new()
	var lb := BoxShape3D.new()
	lb.size = Vector3(1.4, 1.9, 3.0)
	landing.shape = lb
	landing.position = Vector3(6, 0.95, -cos(deg_to_rad(25.0)) * length - 1.5)
	holder.add_child(landing)


func _route() -> Array:
	var out: Array = []
	var node = homes.places.get(PID, {}).get("node")
	var route: Node = (node as Node).get_node_or_null("Route") if node != null and is_instance_valid(node) else null
	if route != null:
		for c in route.get_children():
			if c is Node3D:
				out.append((c as Node3D).global_position)
	return out


func _bed_spot() -> Vector3:
	return homes.mark_of(PID, BedMark).global_position + Vector3(0, 0.05, 0)


func _said(d, key: String) -> String:
	return "no answer" if not d is Dictionary else str(d.get(key, "?"))


# --- talking to the guest ---

var _from_guest: Dictionary = {}
var _n := 0


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_from_guest[step] = report


func _step(step: String) -> Variant:
	_n += 1
	_from_guest.erase(step)
	Net.share("stairbedcheck", {"step": step, "n": _n})
	if step == "done" or step == "watch":
		return null
	await _until(func(): return _from_guest.has(step), 10.0)
	return _from_guest.get(step)


# --- the guest ---

func _guest() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	while not Net.shared.has("stairbedcheck_places"):
		await get_tree().physics_frame
	for e in Net.shared["stairbedcheck_places"]:
		homes.place(e)
	var me: CharacterBody3D = main.local_player()
	var done := 0
	var fades0 := 0
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("stairbedcheck", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done":
			break
		var report := {}
		match step:
			"watch":
				fades0 = bed.fades
				continue
			"seen":
				await _until(func(): return bed.fades > fades0, 4.0)
				report = {"host_lying": bed.lying_at_fade.get(1, false), "me_lying": bed.lying_at_fade.get(me.peer_id, false)}
			"up":
				var host: Node = main.players.get_node_or_null("1")
				report = {"host_up": host != null and not host.lying_shown() and host._bed_t <= 0.0}
			"lie":
				fades0 = bed.fades
				await _go(me, _bed_spot() + Vector3(-0.3, 0, 0))
				await _press()
				await _wait(0.3)
		guest_says.rpc_id(1, step, report)
	get_tree().quit()


func _go(me: CharacterBody3D, at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO
	await _wait(0.4)


func _press() -> void:
	Input.action_press("use")
	await _wait(0.15)
	Input.action_release("use")
	await _wait(0.2)


# --- both ---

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
	print("CHECK ", "ok" if ok else "FAIL", ": stairbed, ", what)


var _ended := false

func _end() -> void:
	if _ended:
		return
	_ended = true
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: stairbed, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("STAIRBED: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
