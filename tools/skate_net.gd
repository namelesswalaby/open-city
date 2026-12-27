extends Node
## Development tool: what a guest sees of a board (DEVLOG Iteration 147, "What a guest sees", G1 to G5).
## Both copies run it, the host and one guest:
##     host:  -- --host --skatenet
##     guest: -- --join=127.0.0.1 --skatenet [--lag=150] [--skate-netbody]
## tools/test.ps1 runs it as its third scenario. The host leads, step by step, with a shared
## value ("skatenet"); each copy prints CHECK lines of its own, and the host ends with
## SKATENET: PASS or FAIL. `--skate-nogrind` on the guest catches no edge there: G6 must FAIL;
## `--skatenet-trace` on the guest prints its G6 run step by step. `--skate-netbody` on the guest leaves a ridden board to NetBody's
## gliding there (the fault the design exists to prevent): with --lag=150, G1 must FAIL.
##   G1 the guest rides a board the host spawned, 5 s, turning: on the host the board is
##      always within 0.2 m of where the host has the guest's feet; on the guest, of its own.
##   G2 the guest rides into a wall: on the host a bail, limp, the board free and moving, the
##      harm the host's own; on the guest its health down by that harm.
##   G3 the host rides and bails: the guest sees the same of the host.
##   G4 both ask for one board at once: exactly one is riding.
##   G5 the guest leaves while riding: the board is free where it was.
##   G6 the guest grinds the Grind Rail prop (an ollie onto it, along it, off the end): on the
##      host its stance is the grind's, its feet on the rail's line, the board under them.

const Skate := preload("res://core/skate.gd")

const AT := Vector3(-300.0, 150.0, 300.0)     # the course: a floor high in the air, out of the city's way
const WALL_Z := -40.0                          # the wall's face (the floor's middle is 0)
const G0 := Vector3(-10.0, 0.05, 20.0)         # where the guest stands
const H0 := Vector3(10.0, 0.05, 20.0)          # where the host stands
const RAIL := Vector3(30.0, 0.2, 0.0)          # the Grind Rail prop's middle (G6): 6 m along Z, its top 0.4 up

var main: Node
var me: Node3D
var failed := 0
var checks := 0
var phase := ""
var sample_board: Node3D = null    # while set, each drawn frame (after everything else has moved) measures it against...
var sample_feet: Node3D = null     # ...these feet
var sample_worst := 0.0
var sample_n := 0


func _ready() -> void:
	process_priority = 1000           # (after the players and the board: what is drawn)


func _process(_delta: float) -> void:
	if sample_board != null and sample_feet != null and is_instance_valid(sample_board) and is_instance_valid(sample_feet) and sample_board.rider != 0:
		sample_worst = maxf(sample_worst, _flat(sample_board.global_position, sample_feet.global_position))
		sample_n += 1


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_course()
	Skate.no_grind = OS.get_cmdline_user_args().has("--skate-nogrind")      # (on the guest: no edge caught there, so G6 must FAIL on both)
	if OS.get_cmdline_user_args().has("--skate-netbody"):
		Net.board_glides = true
	Net.shared_changed.connect(func(key, value):
		if key == "skatenet":
			phase = str(value))
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


# --- the host ---

func _host() -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var gid := 0
	var waited := 0.0
	while gid == 0 and waited < 300.0:      # (as long as a slow machine takes to load a guest: 40 s was not always enough)
		for p in main.players.get_children():
			if p.get("peer_id") != null and int(p.peer_id) != multiplayer.get_unique_id():
				gid = p.peer_id
		await _wait(0.25)
		waited += 0.25
	if gid == 0:
		_check(false, "G0 a guest joined (waited %.0f s)" % waited)
		return _end()
	var gp: Node3D = main.players.get_node(str(gid))
	await _wait(2.0)                            # (let the guest settle in: its tool builds the course)
	_place(me, H0, 0.0)
	_say("place")
	await _wait(1.5)

	# G1: the guest rides the board the host spawned, 5 s, turning.
	var board: Node3D = main.spawn_entity({"id": "base:skateboard", "xform": Transform3D(Basis.IDENTITY, AT + G0 + Vector3(0, 0.1, -0.6))})
	await _wait(0.5)
	_say("g1")
	var ridden := 0.0
	var skate_seen := false
	var t := 0.0
	await _until(func(): return board.rider == gid, 4.0)
	await _wait(0.3)                            # (the guest's body steps onto the board as it gets on: that one move is not riding)
	sample_board = board
	sample_feet = gp
	while t < 8.0 and board.rider == gid and ridden < 4.5:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		ridden += 1.0 / 60.0
		skate_seen = skate_seen or gp.stance.begins_with("skate")
	sample_board = null
	_check(ridden >= 4.5 and skate_seen and sample_n >= 100 and sample_worst <= 0.2,
		"G1 on the host: the guest rode the board %.1f s (rider the guest), stance skate seen %s, the board at most %.3f m from where the host has the guest's feet (0.2) in %d drawn frames" % [ridden, skate_seen, sample_worst, sample_n])
	await _until(func(): return gp.stance == "skate" and board.rider == gid, 2.0)

	# G2: the guest rides into the wall.
	var health_was: float = main.combat.health_of(gid)
	var bails_was: int = board.board_stats.get("freed", 0)
	_say("g2")
	var bailed := false
	var limp := false
	t = 0.0
	while t < 6.0 and not bailed:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		bailed = gp.stance == "bail"
	await _wait(0.15)
	limp = gp.stance == "bail" and gp._bail_limp
	var free: bool = board.rider == 0 and int(board.board_stats.get("freed", 0)) > bails_was
	var moving: float = board.linear_velocity.length()
	var harm: float = float(board.board_stats.get("bail_harm", -1.0))
	var lost: float = health_was - float(main.combat.health_of(gid))
	Net.share("skatenet_harm", harm)
	_check(bailed and limp and free and moving > 0.5 and harm > 0.0 and absf(lost - harm) < 0.01,
		"G2 on the host: the guest rode into the wall: bail %s, its body limp here %s, the board free %s and moving at %.1f m/s, harm %.1f (from %.1f m/s the host saw), the guest's health down %.1f" % [bailed, limp, free, moving, harm, float(board.board_stats.get("bail_speed", -1.0)), lost])
	await _until(func(): return gp.stance == "", 5.0)

	# G3: the host rides and bails.
	_say("g3")
	await _wait(0.5)
	_place(me, H0, 0.0)
	await _wait(0.4)
	_board_to(board, me)
	await _wait(0.3)
	me.mount(board)
	await _until(func(): return me.board != null, 1.0)
	var on_it: bool = me.board != null
	_place(me, Vector3(H0.x, H0.y, WALL_Z + 9.0), 0.0, 8.3)
	await _until(func(): return me.stance == "bail", 3.0)
	var host_bailed: bool = me.stance == "bail"
	_check(on_it and host_bailed, "G3 on the host: the host got on (%s) and bailed at the wall (%s); the guest says what it saw" % [on_it, host_bailed])
	await _until(func(): return me.stance == "", 5.0)
	await _wait(1.5)                            # (the guest's own report needs a moment)

	# G4: both ask for one board in the same step.
	_say("g4pre")
	_place(me, G0 + Vector3(1.6, 0, 0), PI * 0.5)
	await _wait(1.5)
	_board_to(board, null, AT + G0 + Vector3(0.8, 0.1, 0))
	await _wait(0.4)
	var refused: int = board.board_stats["refused"]
	var asked: int = board.board_stats["asked"]
	_say("g4")
	# Ask in the very step the guest's own request arrives (its trip here is the network's,
	# not ours): both are in the host's hands at once, the first heard wins.
	t = 0.0
	while t < 3.0 and int(board.board_stats["asked"]) == asked:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	me.mount(board)
	await _wait(1.5)
	var host_rides: bool = me.board != null and board.rider == multiplayer.get_unique_id()
	var guest_rides: bool = board.rider == gid and gp.on_board()
	_check(int(board.board_stats["asked"]) - asked == 2 and int(board.board_stats["refused"]) - refused == 1 and (host_rides != guest_rides),
		"G4 both asked for one board (%d asks, %d refused): the host rides %s, the guest rides %s; exactly one" % [int(board.board_stats["asked"]) - asked, int(board.board_stats["refused"]) - refused, host_rides, guest_rides])
	if me.board != null:
		me.skate_v = 0.0
		me.velocity = Vector3.ZERO
		await _wait(0.3)
		me.dismount()
	await _wait(1.0)

	# G6: the guest grinds the Grind Rail prop the host spawned (its edge is the prop file's,
	# so the guest has it too): on the host its stance is the grind's, its feet on the rail's
	# line, the board under them.
	_say("g6pre")
	_place(me, H0, 0.0)
	main.spawn_entity({"id": "base:grind_rail", "xform": Transform3D(Basis.IDENTITY, AT + RAIL)})
	await _wait(1.0)
	_board_to(board, null, AT + RAIL + Vector3(2.0, -0.1, 4.5))
	await _wait(0.5)
	_say("g6")
	var grind_frames := 0
	var off_line := 0.0
	var under := 0.0
	sample_worst = 0.0
	sample_n = 0
	t = 0.0
	var after := 0
	while t < 12.0 and after < 30:                   # (half a second once the grind is over)
		await get_tree().physics_frame
		await get_tree().process_frame
		t += 1.0 / 60.0
		if grind_frames > 0 and gp.stance != "skate_grind":
			after += 1
		if gp.stance == "skate_grind":
			grind_frames += 1
			off_line = maxf(off_line, absf(gp.global_position.x - (AT.x + RAIL.x)))
			sample_board = board              # (the board against the feet as drawn, after everything has moved: as G1)
			sample_feet = gp
		else:
			sample_board = null
	sample_board = null
	under = sample_worst
	_check(grind_frames >= 20 and off_line <= 0.05 and under <= 0.2,
		"G6 on the host: the guest's stance skate_grind seen %d steps (20 or more), its feet at most %.3f m off the rail's line there (0.05), the board at most %.3f m from them (0.2) in %d drawn frames" % [grind_frames, off_line, under, sample_n])
	await _until(func(): return gp.stance == "" or gp.stance.begins_with("skate"), 5.0)
	await _wait(1.0)

	# G5: the guest leaves while riding.
	_say("g5pre")
	_place(me, H0, 0.0)
	await _wait(1.5)
	_board_to(board, null, AT + G0 + Vector3(0, 0.1, -0.6))
	await _wait(0.4)
	_say("g5")
	var last_seen := Vector3.ZERO
	var rode := false
	t = 0.0
	while t < 12.0 and is_instance_valid(gp) and not gp.is_queued_for_deletion():
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if not is_instance_valid(gp) or gp.is_queued_for_deletion():
			break
		if board.rider == gid:
			rode = true
			last_seen = gp.global_position
	await _wait(0.5)
	var off: float = _flat(board.global_position, last_seen)
	_check(rode and board.rider == 0 and off <= 1.5,
		"G5 the guest left while riding (rode %s): the board free (rider %d), %.2f m from where the guest was last seen (1.5)" % [rode, board.rider, off])
	_end()


## The host moves a board: to a player's feet, or to a place.
func _board_to(board: Node3D, who: Node3D, at: Vector3 = Vector3.ZERO) -> void:
	board.linear_velocity = Vector3.ZERO
	board.angular_velocity = Vector3.ZERO
	var to: Vector3 = who.global_position + Vector3(0, 0.1, -0.6) if who != null else at
	board.global_transform = Transform3D(Basis.IDENTITY, to)


# --- the guest ---

func _guest() -> void:
	var host_id := 1
	await _phase("place")
	_place(me, G0, 0.0)

	# G1: ride the board the host spawned, 5 s, turning; the board at our own feet all the while.
	await _phase("g1")
	var board: Node3D = null
	var t := 0.0
	while board == null and t < 3.0:
		board = main.find_entity("base:skateboard", AT + G0 + Vector3(0, 0.1, -0.6), 1.5)
		await _wait(0.1)
		t += 0.1
	if board == null:
		_check(false, "G1 on the guest: no board came")
		return _end()
	await _wait(0.3)
	var asked_at := Time.get_ticks_msec()
	me.mount(board)
	await _until(func(): return me.board != null, 3.0)
	var took := (Time.get_ticks_msec() - asked_at) / 1000.0
	me.auto_ride = Vector3(1, 0.6, 0)
	sample_board = board
	sample_feet = me
	t = 0.0
	while t < 5.0 and me.board != null:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	sample_board = null
	me.auto_ride = Vector3.ZERO
	var worst := sample_worst
	var samples := sample_n
	_check(t >= 5.0 and samples >= 100 and worst <= 0.2,
		"G1 on the guest: on the board %.2f s after asking, rode it %.1f s turning, the board at most %.3f m from its own feet (0.2) over %d drawn frames (lag %d ms%s)" % [took, t, worst, samples, int(Net.lag * 1000.0), ", left to NetBody" if Net.board_glides else ""])

	# G2: ride into the wall at 8 m/s.
	await _phase("g2")
	var health_was: float = main.combat.health_of(multiplayer.get_unique_id())
	_place(me, Vector3(G0.x, G0.y, WALL_Z + 9.0), 0.0, 8.3)
	await _until(func(): return me.stance == "bail", 3.0)
	var bailed: bool = me.stance == "bail"
	var lowest := health_was
	t = 0.0
	while t < 3.0 and (not Net.shared.has("skatenet_harm") or t < 0.6):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		lowest = minf(lowest, main.combat.health_of(multiplayer.get_unique_id()))      # (health grows back: the lowest is the hit)
	var harm: float = float(Net.shared.get("skatenet_harm", -1.0))
	var lost: float = health_was - lowest
	_check(bailed and harm > 0.0 and absf(lost - harm) < 1.0,
		"G2 on the guest: a bail (%s, kind '%s'), its health down %.1f, the host's harm %.1f (health reaches a guest in whole points, core/combat.gd's _share: within 1)" % [bailed, me.skate_stats.get("last_bail", ""), lost, harm])
	await _until(func(): return me.stance == "", 5.0)
	me.global_position = AT + G0
	me.velocity = Vector3.ZERO

	# G3: the host rides and bails; what this machine sees of it.
	await _phase("g3")
	var hp: Node3D = main.players.get_node_or_null(str(host_id))
	var host_rode := false
	var host_bailed := false
	var host_limp := false
	var freed_moving := 0.0
	var board_was := board.global_position
	var after := 0.0
	t = 0.0
	while t < 8.0 and hp != null and after < 0.5:      # (half a second more once the bail is seen: the limbs go limp in the body's own frame)
		if host_bailed:
			after += 1.0 / 60.0
		await get_tree().physics_frame
		t += 1.0 / 60.0
		host_rode = host_rode or (board.rider == host_id and hp.on_board())
		if hp.stance == "bail":
			host_bailed = true
			host_limp = host_limp or hp._bail_limp
		if host_bailed and board.rider == 0:
			freed_moving = maxf(freed_moving, board.global_position.distance_to(board_was) * 60.0)
		board_was = board.global_position
	_check(host_rode and host_bailed and host_limp and freed_moving > 0.5 and freed_moving < 25.0,
		"G3 on the guest: the host rode (%s), bailed (%s), its body limp here (%s), the board free and moving here (%.1f m/s at the most: over 0.5, and under 25, or it jumped)" % [host_rode, host_bailed, host_limp, freed_moving])

	# G4: both ask for one board at once.
	await _phase("g4pre")
	_place(me, G0, PI * 0.5)
	await _phase("g4")
	me.mount(board)
	await _wait(2.0)
	_check(true, "G4 on the guest: riding %s (the host judges it)" % (me.board != null))
	if me.board != null:
		me.skate_v = 0.0
		me.velocity = Vector3.ZERO
		await _wait(0.3)
		me.dismount()

	# G6: get on, ride at the rail, ollie onto it and grind it, leaning against the tip.
	await _phase("g6")
	_place(me, RAIL + Vector3(2.0, -0.17, 5.2), 0.0)
	await _wait(0.5)
	if me.board == null:
		me.mount(board)
		await _until(func(): return me.board != null, 3.0)
	await _wait(0.5)                            # (settled on the board before it is moved: the board catching up under a body just put elsewhere throws it)
	var grinds: int = me.skate_stats.get("grinds", 0)
	print("SKATENET guest note: G6 riding %s, the board at %s, edges near the rail %d, stance '%s'" % [me.board != null, board.global_position - AT, Skate.edges_near(get_tree(), AT + RAIL, 4.0).size(), me.stance])
	_place(me, RAIL + Vector3(2.0, -0.17, 4.5), deg_to_rad(25.0), 5.5)
	await get_tree().physics_frame
	var popped := false
	var landed := false
	t = 0.0
	while t < 6.0 and me.board != null and not landed:
		if not popped and me.global_position.x - (AT.x + RAIL.x) <= 0.9 and me.is_on_floor():
			me.auto_ollie = true
			popped = true
		me.auto_ride = Vector3(0.0, -clampf(me.grind_balance * 5.0, -1.0, 1.0), 0.0) if me.stance == "skate_grind" else Vector3.ZERO
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if OS.get_cmdline_user_args().has("--skatenet-trace"):
			print("SKATENET trace %.2f at %s v %s stance %s popped %s floor %s" % [t, me.global_position - AT, me.velocity, me.stance, popped, me.is_on_floor()])
		landed = int(me.skate_stats.get("grinds", 0)) > grinds and me.stance == "skate"
	me.auto_ride = Vector3.ZERO
	_check(int(me.skate_stats.get("grinds", 0)) == grinds + 1 and float(me.skate_stats.get("grind_m", 0.0)) >= 3.0 and me.skate_stats.get("last_grind_end", "") == "end" and landed,
		"G6 on the guest: ground the rail %d time, %.1f m, ended '%s' (end), landed riding %s" % [int(me.skate_stats.get("grinds", 0)) - grinds, float(me.skate_stats.get("grind_m", 0.0)), me.skate_stats.get("last_grind_end", ""), landed])
	me.skate_v = 0.0
	me.velocity = Vector3.ZERO
	await _wait(0.3)
	if me.board != null:
		me.dismount()

	# G5: get on, roll, and leave the game while riding.
	await _phase("g5pre")
	_place(me, G0, 0.0)
	await _phase("g5")
	await _wait(0.3)
	me.mount(board)
	await _until(func(): return me.board != null, 3.0)
	me.auto_ride = Vector3(1, 0, 0)
	await _wait(1.0)
	_check(me.board != null, "G5 on the guest: riding (%s) when it leaves the game" % (me.board != null))
	print("SKATENET guest: %d checks, %d failed" % [checks, failed])
	multiplayer.multiplayer_peer.close()        # (leave as a player who quits does: the host hears it at once)
	get_tree().quit()


# --- both ---

func _say(p: String) -> void:
	Net.share("skatenet", p)


func _phase(p: String) -> void:
	var t := 0.0
	while phase != p and t < 60.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _place(who: Node3D, at: Vector3, yaw: float, v: float = 0.0) -> void:
	who.global_position = AT + at
	who.rotation.y = yaw
	if who.get("board") != null:
		who.skate_v = v
	who.velocity = -who.global_basis.z * v


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _course() -> void:
	_box(Vector3(0, -0.5, 0), Vector3(120, 1, 120))
	_box(Vector3(0, 1.5, WALL_Z - 0.5), Vector3(60, 3, 1))


func _box(center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = AT + center


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": skateboard, ", what)


func _end() -> void:
	if checks != 6:
		failed += 1
		print("CHECK FAIL: skateboard, the host gave %d verdicts, 6 expected (a step did not run)" % checks)
	print("SKATENET: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
