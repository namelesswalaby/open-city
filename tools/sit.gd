extends Node
## Check: sitting, for a player (objects job 2; docs/objects.md, section 5; core/seats.gd). Two
## copies, the host and a guest; at S6 the host starts a third itself, the late joiner (headless, on
## the same port, stopped by its process id if it has not quit by itself):
##     host:  -- --host --sit --port=N
##     guest: -- --join=127.0.0.1 --sit --player-secret=sit-guest --port=N
##     late:  -- --join=127.0.0.1 --sit --sit-late --player-secret=sit-late --port=N   (by the host)
## The use key is pressed on the machine whose
## player it is. The seats are a street bench's near the spawn (A and B, two of its seats) and a loose
## bench the check spawns (C, its first seat).
##   S1  the host, standing before A and facing it, is offered "[key] Sit"; Use sits it: on the host's
##       own machine at once, in the host's table, its body within 5 cm of A's place.
##   S2  the guest sits on B by its own Use: the table says so; the host sees the guest within 5 cm of
##       B's place, and the guest sees the host within 5 cm of A's.
##   S3  getting up: the host by jump, with a crate in front of A (room is found beside it: the body
##       stands clear of every solid); the guest by holding a direction. Both stand, the table is empty.
##   S4  both ask for C at once: one wins, on both machines; the other stands where it was.
##   S5  a raw ask from the guest for A from 30 m away is refused; a raw ask for B, the guest not
##       seated, is given and then freed by the host (the sitter is not there): no seat is left taken.
##   S6  the host sits on A and the guest on B; the late joiner sees both on the table and each within
##       5 cm of its seat.
##   S7  the guest leaves: B is freed. The host dies seated: A is freed. The table is empty.
## Break, on the host: `--sit-break=table` (no table kept: S1, S2, S4, S6 must FAIL).

const Seats := preload("res://core/seats.gd")
const Kinds := preload("res://core/kinds.gd")
const CHECKS := 7
const NEAR := 0.05

var main: Node
var seats: Node
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	seats = main.seats
	if not multiplayer.is_server():
		await _guest()
		return
	var args := OS.get_cmdline_user_args()
	seats.no_table = args.has("--sit-break=table")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	var me: CharacterBody3D = main.local_player()

	# A street bench with two seats near the spawn.
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector3(float(s[0]), float(s[1]), float(s[2]))
	var a := ""
	var b := ""
	var best := INF
	var k0: Vector2i = main.city.cell_of(spawn)
	for dx in range(-3, 4):
		for dz in range(-3, 4):
			var k := k0 + Vector2i(dx, dz)
			if not main.city.in_map(k):
				continue
			var things: Array = main.city.street_things(k)
			for n in things.size():
				var count: int = (Kinds.of("street/" + str(things[n]["id"])).get("seats", []) as Array).size()
				if count < 2 or str(things[n]["id"]) != "base:bench":
					continue
				var at: Vector3 = main.city.origin(k) + (things[n]["xform"] as Transform3D).origin
				if at.distance_to(spawn) < best:
					best = at.distance_to(spawn)
					a = "s:%d,%d,%d:0" % [k.x, k.y, n]
					b = "s:%d,%d,%d:1" % [k.x, k.y, n]
	print("SIT seats A %s, B %s, %.0f m from the spawn" % [a, b, best])
	if a == "":
		_check(false, "a street bench with two seats within three squares of the spawn")
		_end()
		return
	me.global_position = _before(a) + Vector3.UP * 0.3
	await _wait(3.0)                                   # (the squares there are built)
	# C: a loose bench, spawned 4 m beside the street bench, in the open.
	var ax: Transform3D = seats.place(a)
	var c_at: Vector3 = ax.origin - ax.basis.z * 4.0
	c_at.y = main.city.stand_on(c_at) + 0.6
	var loose: Node3D = main.spawn_entity({"id": "base:bench", "xform": Transform3D(ax.basis, c_at)})
	var c := "p:%s:0" % loose.name if loose != null else ""
	Net.share("sitcheck_seats", {"a": a, "b": b, "c": c})

	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 150.0:
		await _wait(0.25)
		waited += 0.25
	var guest: Node3D = null
	for p in main.players.get_children():
		if not p.is_local:
			guest = p
	if guest == null or loose == null:
		_check(false, "a guest joined (%s) and the loose bench stood (%s)" % [guest != null, loose != null])
		_end()
		return
	var gid: int = guest.peer_id
	await _wait(2.0)

	# S1: the host sits on A.
	await _go_before(me, a)
	await _wait(0.4)
	var offered: String = seats.offered
	var prompt: String = seats._prompt.text if seats._prompt.visible else "(none)"
	await _use(me)
	await _wait(0.6)
	var d1 := _off(me, a)
	var top: float = ax.origin.y - main.city.surface(ax.origin.x, ax.origin.z)
	_check(me.seat == a and me.stance == "sit" and Seats.sitter(a) == 1 and d1 < NEAR and offered == a and prompt.ends_with("] Sit") and top > 0.3 and top < 0.6, "S1 the host was offered %s (A, its top %.2f m over the ground: 0.30 to 0.60) with \"%s\"; Use sat it: its seat %s, stance %s, the table says %d (1), %.3f m from A's place (under %.2f)" % [offered, top, prompt, me.seat, me.stance, Seats.sitter(a), d1, NEAR])

	# S2: the guest sits on B.
	var told = await _step("sit", {"seat": b})
	await _wait(0.6)
	var d2 := _off(guest, b)
	_check(told is Dictionary and told.get("seat", "") == b and Seats.sitter(b) == gid and d2 < NEAR and float(told.get("host_off", 9.0)) < NEAR, "S2 the guest sat on B by Use (its seat \"%s\"); the table says %d (%d); the host sees it %.3f m from B's place, the guest sees the host %s m from A's (under %.2f)" % [_said(told, "seat"), Seats.sitter(b), gid, d2, _said(told, "host_off"), NEAR])

	# S3: getting up. A crate in front of A first.
	var front: Vector3 = ax.origin - ax.basis.z * 0.55
	front.y = main.city.stand_on(front) + 0.35
	var crate: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(ax.basis, front)})
	if crate is RigidBody3D:
		(crate as RigidBody3D).freeze = true
	await _wait(0.5)
	await _press("jump")
	await _wait(0.5)
	var host_clear := _clear(me)
	var host_near: float = Vector2(me.global_position.x - ax.origin.x, me.global_position.z - ax.origin.z).length()
	var host_ground: float = me.global_position.y - main.city.stand_on(me.global_position)
	told = await _step("walk_up", {})
	await _wait(0.6)
	_check(me.seat == "" and me.stance == "" and host_clear and host_near < 1.6 and absf(host_ground) < 0.6 and told is Dictionary and told.get("seat", "x") == "" and told.get("stance", "x") == "" and bool(told.get("clear", false)) and (Net.shared.get("seats", {}) as Dictionary).is_empty(), "S3 the host got up by jump with a crate in front: seat \"%s\", stance \"%s\", clear of every solid (%s), %.2f m from A, %.2f m over the ground; the guest got up by walking: seat %s, stance %s, clear (%s); the table %s (empty)" % [me.seat, me.stance, host_clear, host_near, host_ground, _said(told, "seat"), _said(told, "stance"), _said(told, "clear"), Net.shared.get("seats", {})])
	if is_instance_valid(crate):
		crate.queue_free()

	# S4: both ask for C at once.
	await _go_before(me, c)
	told = await _step("go", {"seat": c})
	_n += 1
	_from_guest.erase("contest")
	Net.share("sitcheck", {"step": "contest", "n": _n, "seat": c})
	me.sit(c)
	await _until(func(): return _from_guest.has("contest"), 10.0)
	await _wait(1.5)
	told = await _step("see", {})
	var host_has: bool = me.seat == c
	var guest_has: bool = told is Dictionary and told.get("seat", "") == c
	var keeper := Seats.sitter(c)
	_check(host_has != guest_has and keeper == (1 if host_has else gid) and told is Dictionary and int(told.get("keeper", -1)) == keeper, "S4 both asked for C: the host holds it (%s), the guest holds it (%s): one only; the table says %d on the host and %s on the guest's machine; asks given %d, refused %d" % [host_has, guest_has, keeper, _said(told, "keeper"), seats.granted, seats.refused])
	if me.seat != "":
		me.unseat()
	await _step("stand", {})
	await _wait(0.5)

	# S5: raw asks.
	var refused_before: int = seats.refused
	told = await _step("raw_far", {"seat": a})
	await _wait(0.4)
	var far_refused: bool = seats.refused > refused_before and Seats.sitter(a) == 0
	told = await _step("raw_near", {"seat": b})
	await _wait(0.3)
	var given: bool = Seats.sitter(b) == gid
	await _wait(Seats.GRACE + 0.8)
	var freed: bool = Seats.sitter(b) == 0
	_check(far_refused and given and freed and (Net.shared.get("seats", {}) as Dictionary).is_empty(), "S5 the guest's raw ask for A from 30 m was refused (%s); its raw ask for B, not seated, was given (%s) and then freed by the host (%s); the table %s (empty)" % [far_refused, given, freed, Net.shared.get("seats", {})])

	# S6: both seated, the late joiner arrives.
	await _go_before(me, a)
	await _use(me)
	told = await _step("sit", {"seat": b})
	var late_pid := _start_late()
	print("SIT waiting for the late joiner (process %d)" % late_pid)
	waited = 0.0
	while main.players.get_child_count() < 3 and waited < 150.0:
		await _wait(0.5)
		waited += 0.5
	await _wait(3.0)
	told = await _step("late_see", {"a": a, "b": b, "gid": gid})
	_check(told is Dictionary and int(told.get("a_by", 0)) == 1 and int(told.get("b_by", 0)) == gid and float(told.get("a_off", 9.0)) < NEAR and float(told.get("b_off", 9.0)) < NEAR, "S6 the late joiner (%d players) sees A held by %s (1) and B by %s (%d); the host %s m and the guest %s m from their seats' places (under %.2f)" % [main.players.get_child_count(), _said(told, "a_by"), _said(told, "b_by"), gid, _said(told, "a_off"), _said(told, "b_off"), NEAR])
	_n += 1
	Net.share("sitcheck", {"step": "late_done", "n": _n})

	# S7: the guest leaves, the host dies.
	_n += 1
	Net.share("sitcheck", {"step": "leave", "n": _n})
	await _until(func(): return main.players.get_node_or_null(str(gid)) == null, 10.0)
	await _wait(0.6)
	var b_freed: bool = Seats.sitter(b) == 0
	var a_kept: bool = Seats.sitter(a) == 1
	main.combat.damage(me, 10000.0)
	await _wait(0.8)
	_check(b_freed and a_kept and Seats.sitter(a) == 0 and me.seat == "" and (Net.shared.get("seats", {}) as Dictionary).is_empty(), "S7 the guest left: B freed (%s), A still the host's (%s); the host died seated: A freed (%d), its seat \"%s\"; the table %s (empty)" % [b_freed, a_kept, Seats.sitter(a), me.seat, Net.shared.get("seats", {})])
	if late_pid > 0 and OS.is_process_running(late_pid):
		OS.kill(late_pid)                          # (our own copy, by its id: it has quit by itself by now)
	_end()


## The late joiner: a third copy of the game, started by the host itself (so the check needs only a
## host and a guest, as the sweep runs it), headless, on this check's port.
func _start_late() -> int:
	var port := ""
	for a in OS.get_cmdline_user_args():
		if str(a).begins_with("--port="):
			port = str(a)
	var args := ["--headless", "--path", ProjectSettings.globalize_path("res://"), "--log-file", ProjectSettings.globalize_path("user://logs/sit_late.log"), "--", "--join=127.0.0.1", "--sit", "--sit-late", "--player-secret=sit-late"]
	if port != "":
		args.append(port)
	return OS.create_process(OS.get_executable_path(), args)


func _off(body: Node3D, seat: String) -> float:
	var to = seats.body_at(seat)
	return 9.0 if to == null else body.global_position.distance_to(to)


## A spot 0.8 m in front of a seat, on the ground.
func _before(seat: String) -> Vector3:
	var xf: Transform3D = seats.place(seat)
	var p := xf.origin - xf.basis.z * 0.8
	p.y = main.city.stand_on(p) + 0.05
	return p


func _go_before(me: CharacterBody3D, seat: String) -> void:
	me.global_position = _before(seat)
	me.velocity = Vector3.ZERO
	var xf: Transform3D = seats.place(seat)
	var to := xf.origin - me.global_position
	me.rotation.y = atan2(-to.x, -to.z)
	await _wait(0.6)


## Is a standing body clear of every solid (its own and the seats aside)?
func _clear(body: CharacterBody3D) -> bool:
	var cap := CapsuleShape3D.new()
	cap.radius = 0.28
	cap.height = 1.5
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = cap
	q.exclude = [body.get_rid()]
	q.transform = Transform3D(Basis(), body.global_position + Vector3.UP * 0.95)
	return body.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


func _said(d, key: String) -> String:
	return "no answer" if not d is Dictionary else str(d.get(key, "?"))


# --- talking to the guests ---

var _from_guest: Dictionary = {}
var _n := 0


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_from_guest[step] = report


func _step(step: String, extra: Dictionary) -> Variant:
	_n += 1
	_from_guest.erase(step)
	var st := {"step": step, "n": _n}
	st.merge(extra)
	Net.share("sitcheck", st)
	await _until(func(): return _from_guest.has(step), 15.0)
	return _from_guest.get(step)


# --- the guests ---

func _guest() -> void:
	var late := OS.get_cmdline_user_args().has("--sit-late")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: CharacterBody3D = main.local_player()
	var done := 0
	if late:
		done = int((Net.shared.get("sitcheck", {}) as Dictionary).get("n", 0))
	while true:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var st: Dictionary = Net.shared.get("sitcheck", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done" or (step == "leave" and not late) or (step == "late_done" and late):
			break
		if late != (step == "late_see"):
			continue
		var report := {}
		var all: Dictionary = Net.shared.get("sitcheck_seats", {})
		match step:
			"sit":
				await _go_before(me, str(st["seat"]))
				await _use(me)
				await _wait(0.6)
				var host: Node3D = main.players.get_node_or_null("1")
				report = {"seat": me.seat, "host_off": _off(host, str(all.get("a", ""))) if host != null else 9.0}
			"walk_up":
				Input.action_press("move_back")
				await _wait(0.5)
				Input.action_release("move_back")
				await _wait(0.4)
				report = {"seat": me.seat, "stance": me.stance, "clear": _clear(me)}
			"go":
				await _go_before(me, str(st["seat"]))
			"contest":
				me.sit(str(st["seat"]))
			"see":
				report = {"seat": me.seat, "keeper": Seats.sitter(str(all.get("c", "")))}
			"stand":
				if me.seat != "":
					me.unseat()
				await _wait(0.3)
			"raw_far":
				me.global_position = _before(str(st["seat"])) + Vector3(30, 0, 0)
				await _wait(0.4)
				seats.request_sit.rpc_id(1, str(st["seat"]))
				await _wait(0.3)
			"raw_near":
				await _go_before(me, str(st["seat"]))
				seats.request_sit.rpc_id(1, str(st["seat"]))
				await _wait(0.2)
			"late_see":
				var host: Node3D = main.players.get_node_or_null("1")
				var g: Node3D = main.players.get_node_or_null(str(st["gid"]))
				report = {"a_by": Seats.sitter(str(st["a"])), "b_by": Seats.sitter(str(st["b"])),
					"a_off": _off(host, str(st["a"])) if host != null else 9.0, "b_off": _off(g, str(st["b"])) if g != null else 9.0}
		guest_says.rpc_id(1, step, report)
	get_tree().quit()


## The use key: what its event calls (a headless copy has no camera, and the player reads no events
## without one), then a moment.
func _use(me: CharacterBody3D) -> void:
	me._use()
	await _wait(0.3)


func _press(action: String) -> void:
	var ev := InputEventAction.new()      # (the use key is read as an event; jump is polled)
	ev.action = action
	ev.pressed = true
	Input.parse_input_event(ev)
	Input.action_press(action)
	await _wait(0.15)
	Input.action_release(action)
	var up := InputEventAction.new()
	up.action = action
	up.pressed = false
	Input.parse_input_event(up)
	await _wait(0.3)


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
	print("CHECK ", "ok" if ok else "FAIL", ": sit, ", what)


func _end() -> void:
	_n += 1
	Net.share("sitcheck", {"step": "done", "n": _n})
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: sit, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("SIT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	get_tree().quit()
