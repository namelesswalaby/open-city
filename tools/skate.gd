extends Node
## Development tool: riding a board (core/skate.gd; DEVLOG Iteration 147, "skateboarding: the design").
##     -- --host --skate              (needs no window)
##     -- --host --skate --skate-flat (the slope's term taken out of the sums: S1 to S3 must FAIL)
## The course is a floor high in the air with a ramp of 10 in 100 on it, so nothing in the
## city gets in the way. The host's own player gets on a skateboard and rides it by
## `auto_ride`. Prints one SKATE line per check, a count of the verdicts (a check that did
## not run fails the tool), and ends with SKATE: PASS or FAIL.
## Built so far: S1 (the sums), S2 to S6 (riding on the host), S7 to S9 (the ollie and the
## kerb), S10 to S12 (the bail), S13 (on and off, and the host's say). The guest's half
## G1 to G6 here are grinding (Iteration 160): `--skate-nogrind` catches no edge, so
## G1 to G5 must FAIL; `--skate-markall` marks the edge G6 leaves unmarked, so G6 must FAIL.
## The guest's half of riding (G1 to G5 there) is in the two-copy test (core/test_bot.gd and _autotest() in core/main.gd).

const Skate := preload("res://core/skate.gd")
const Controls := preload("res://core/controls.gd")

const FLOOR := 120.0           # how high the course floor is
const AT := Vector3(300.0, 0.0, -300.0)
const SLOPE := 0.1             # the ramp: 10 in 100
const RAMP := 44.0             # ...and this long, along its face
const RAMP_X := 20.0
const KERB_X := 40.0
const WALL_X := 80.0
const EXPECTED := 40         # verdicts this run should give

var main: Node
var me: Node3D
var board: Node3D
var failed := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Skate.no_slope = OS.get_cmdline_user_args().has("--skate-flat")
	Skate.no_grind = OS.get_cmdline_user_args().has("--skate-nogrind")
	var c: Dictionary = Skate.conf(Mods.defs.get("base:skateboard", {}))
	_say(not c.is_empty(), "the skateboard's file has a \"ride\" section (%d keys after the defaults)" % c.size())
	if c.is_empty():
		return _end()
	# The poses the board names are on the players' figure, and the help has a page for it
	# whose keys are real actions.
	var fig_poses: Dictionary = me.figure.def.get("poses", {}) if me.figure != null else {}
	var missing: Array = []
	for k in ["ride", "push", "air"]:
		if not fig_poses.has(str(c["poses"][k])):
			missing.append(str(c["poses"][k]))
	var page: Dictionary = Controls.help.get("board", {})
	var no_action: Array = []
	for row in page.get("rows", []):
		for a in row.get("actions", []):
			if not InputMap.has_action(a):
				no_action.append(a)
	_say(missing.is_empty() and page.get("rows", []).size() >= 5 and no_action.is_empty(),
		"the poses %s on the figure (missing %s); the help's \"%s\" page, %d rows, actions it names that do not exist %s" % [c["poses"].values(), missing, page.get("title", "(none)"), page.get("rows", []).size(), no_action])

	# S1: the sums alone, stepped at 60 a second.
	var g := 9.8
	var ty := SLOPE / sqrt(1.0 + SLOPE * SLOPE)
	var v := 0.0
	var s := 0.0
	var steps := 0
	while s < 30.0 and steps < 6000:           # (a hundred seconds: with the slope's term gone it never gets there)
		v = Skate.step(c, v, -ty, g, 1.0 / 60.0, 0.0, false)
		s += v / 60.0
		steps += 1
	_say(absf(v - 6.22) <= 6.22 * 0.02, "S1 the sums: down 10 in 100 from rest, at 30 m: %.2f m/s (6.22, within 2 in 100)" % v)
	var down_30 := v
	v = 7.0
	s = 0.0
	steps = 0
	while v > 0.0 and steps < 6000:
		v = Skate.step(c, v, ty, g, 1.0 / 60.0, 0.0, false)
		s += maxf(v, 0.0) / 60.0
		steps += 1
	_say(absf(s - 18.5) <= 18.5 * 0.02, "S1 the sums: up 10 in 100 from 7 m/s, stops after %.1f m (18.5)" % s)
	v = 7.0
	s = 0.0
	steps = 0
	while v > 0.0 and steps < 6000:
		v = Skate.step(c, v, 0.0, g, 1.0 / 60.0, 0.0, false)
		s += v / 60.0
		steps += 1
	_say(absf(s - 72.0) <= 72.0 * 0.02, "S1 the sums: the flat from 7 m/s, stops after %.1f m (72)" % s)

	# The course.
	_box(Vector3(0, -0.5, 0), Vector3(200, 1, 200), Basis.IDENTITY)
	var a := atan(SLOPE)
	var up := Vector3(0, sin(a), -cos(a))          # up the ramp's face (it rises to the north, -Z)
	var n := Vector3(0, cos(a), sin(a))
	_box(Vector3(RAMP_X, 0, 0) + up * RAMP * 0.5 - n * 0.5, Vector3(4, 1, RAMP), Basis(Vector3.RIGHT, a))
	board = main.spawn_entity({"id": "base:skateboard", "xform": Transform3D(Basis.IDENTITY, AT + Vector3(-20, FLOOR + 0.1, 95))})
	if OS.get_cmdline_user_args().has("--skate-soft"):
		board.ride["bail"]["hit"] = 99.0         # (to show S10 can fail: nothing is hard enough to bail)
	me.global_position = AT + Vector3(-20, FLOOR + 0.05, 96.0)
	await _wait(0.6)
	var asked: bool = me.mount(board)
	await _until(func(): return me.board != null, 1.0)
	if me.board == null:
		_say(false, "getting on: asked %s, riding %s (the host's board_stats %s)" % [asked, me.board != null, board.board_stats])
		return _end()

	# S2: a rider keeps up with a slope: the real body down the ramp from rest.
	await _place(RAMP_X, 42.0, PI, 0.0)
	var from: Vector3 = me.global_position
	var went := 0.0
	var last := from
	var speed := 0.0
	var t := 0.0
	while went < 30.0 and t < 15.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var now: Vector3 = me.global_position
		went += now.distance_to(last)
		speed = now.distance_to(last) * 60.0
		last = now
	_say(absf(speed - 6.22) <= 6.22 * 0.08, "S2 a rider keeps up with a slope: down the ramp from rest, at %.1f m the body moves at %.2f m/s (the sums %.2f; 6.22, within 8 in 100), after %.1f s, stance '%s'" % [went, speed, down_30, t, me.stance])

	# S3: ...and up it at 7 m/s, no push: stops in the sums' distance, then rolls back.
	await _place(RAMP_X, 0.5, 0.0, 7.0)
	var start_s := _ramp_s()
	var top := start_s
	t = 0.0
	while t < 8.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		top = maxf(top, _ramp_s())
		if _ramp_s() < top - 0.3:
			break
	var at_top := top
	await _wait(3.0)
	_say(top - start_s >= 16.5 and top - start_s <= 20.5 and _ramp_s() < at_top - 1.0,
		"S3 up the ramp at 7 m/s, no push: stopped after %.1f m (16.5 to 20.5), 3 s later %.1f m lower down" % [top - start_s, at_top - _ramp_s()])

	# S4: the flat: from 7 m/s it stops in 65 to 80 m; at rest it stays put.
	await _place(-40.0, -90.0, 0.0, 7.0)
	from = me.global_position
	t = 0.0
	while t < 40.0 and (me.skate_v > 0.0 or t < 0.5):
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var rolled: float = from.distance_to(me.global_position)
	_say(rolled >= 65.0 and rolled <= 80.0, "S4 the flat from 7 m/s: stopped after %.1f m (65 to 80) in %.1f s" % [rolled, t])
	from = me.global_position
	await _wait(5.0)
	_say(from.distance_to(me.global_position) <= 0.01 and me.board != null, "S4 at rest on the flat it stays: moved %.3f m in 5 s (1 cm at most), still riding %s" % [from.distance_to(me.global_position), me.board != null])

	# S5: pushing from rest; with the run key.
	await _place(-60.0, -90.0, 0.0, 0.0)
	me.auto_ride = Vector3(1, 0, 0)
	var fastest := 0.0
	var reached := -1.0
	var pushing := false
	t = 0.0
	while t < 5.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		fastest = maxf(fastest, me.skate_v)
		pushing = pushing or me.stance == "skate_push"
		if reached < 0.0 and me.skate_v >= 6.5:
			reached = t
	_say(reached >= 0.0 and reached <= 3.5 and fastest <= 7.02 and pushing, "S5 pushing from rest: 6.5 m/s after %.2f s (3.5 at most), never over %.2f (7.0), stance skate_push seen %s" % [reached, fastest, pushing])
	await _place(-80.0, -90.0, 0.0, 0.0)
	me.auto_ride = Vector3(1, 0, 0)
	me.auto_fast = true
	var stamina_was: float = me.stamina
	fastest = 0.0
	t = 0.0
	while t < 8.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		fastest = maxf(fastest, me.skate_v)
	_say(fastest > 9.0 and fastest <= 9.52 and me.stamina < stamina_was, "S5 with the run key: up to %.2f m/s (over 9, no more than 9.5), stamina %.2f to %.2f" % [fastest, stamina_was, me.stamina])
	me.auto_fast = false

	# S6: full lean at 5 m/s, a whole circle: 1.8 radians a second.
	await _place(60.0, 0.0, 0.0, 5.0)
	me.auto_ride = Vector3(0, 1, 0)
	var yaw0: float = me.rotation.y
	var turned := 0.0
	var prev: float = yaw0
	from = me.global_position
	var widest := 0.0
	t = 0.0
	while turned < TAU and t < 8.0:
		me.skate_v = 5.0                         # (held: the turn at 5 m/s, not at what coasting leaves)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		turned += absf(wrapf(me.rotation.y - prev, -PI, PI))
		prev = me.rotation.y
		widest = maxf(widest, from.distance_to(me.global_position))
	me.auto_ride = Vector3.ZERO
	var rate := turned / t
	var want := Skate.turn_rate(c, 5.0)
	_say(absf(rate - 1.8) <= 0.18 and absf(widest * 0.5 - 5.0 / want) <= 0.3,
		"S6 full lean at 5 m/s: a whole circle in %.2f s, %.2f rad/s (1.8, within 10 in 100); the circle %.2f m across (%.2f)" % [t, rate, widest, 2.0 * 5.0 / want])
	me.auto_ride = Vector3.ZERO
	await _ollie_and_kerb()
	await _bails(c)
	await _on_off()
	await _look_and_sound()
	await _grinds(c)
	me.auto_ride = null
	_end()


## The board's look and sound (part 7): the wheels spin at the speed over their radius, the
## deck leans into a turn, the roll is heard at a pitch that follows the speed and not in the
## air, the landing once.
func _look_and_sound() -> void:
	await _remount()
	await _place(-60.0, 90.0, 0.0, 6.0)
	await _wait(0.5)
	var spin0: float = board.look_stats["spin"]
	var from: Vector3 = me.global_position
	await _wait(1.0)
	var went: float = from.distance_to(me.global_position)
	var spun: float = float(board.look_stats["spin"]) - spin0
	var r := 0.027
	var rs := 4.0
	var want_pitch := clampf(me.skate_v / rs, 0.5, 2.0)
	var pitch: float = board.look_stats["pitch"]
	var rolling: bool = board.look_stats["rolling"] and board._roll != null and board._roll.playing
	me.auto_ride = Vector3(0, 1, 0)
	await _wait(0.6)
	var lean: float = rad_to_deg(float(board.look_stats["lean"]))
	me.auto_ride = Vector3.ZERO
	_say(int(board.look_stats["wheels"]) == 4 and int(board.look_stats["trucks"]) == 2 and absf(spun - went / r) <= went / r * 0.1 and rolling and absf(pitch - want_pitch) < 0.1 and absf(lean) > 5.0,
		"the board's look: %d wheels and %d trucks found, the wheels turned %.0f rad over %.2f m (%.0f, within 1 in 10), the roll heard %s at pitch %.2f (%.2f), leaning %.1f degrees in a full turn (over 5)" % [board.look_stats["wheels"], board.look_stats["trucks"], spun, went, went / r, rolling, pitch, want_pitch, lean])
	await _place(-60.0, 60.0, 0.0, 5.0)
	await _wait(0.3)
	var lands: int = board.look_stats["lands"]
	me.auto_ollie = true
	var silent_in_air := true
	var aired := false
	var t := 0.0
	while t < 2.0 and not (aired and me.stance == "skate"):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if me.stance == "skate_air":
			aired = true
			await get_tree().process_frame
			silent_in_air = silent_in_air and not board._roll.playing
	await _wait(0.2)
	_say(aired and silent_in_air and int(board.look_stats["lands"]) == lands + 1 and board._roll.playing,
		"the board's sound in an ollie: in the air %s, the roll silent there %s, the landing heard once (%d), rolling again after %s" % [aired, silent_in_air, int(board.look_stats["lands"]) - lands, board._roll.playing])


## S13: on and off by the use key, and the host's say: a held board, a ridden one grabbed,
## the board removed under the rider, the rule off; and a rider can use the selected ranged action but cannot grab.
func _on_off() -> void:
	# The use key by a board: riding inside 0.5 s.
	await _place(-40.0, 60.0, 0.0, 0.0)
	await _wait(0.3)                           # (the host's measure of speed is a sixth of a second of steps: let the move by _place leave it)
	me._use()                                  # off (slowly) first: S12 left us riding
	await _until(func(): return me.board == null and me.stance == "", 1.0)
	await _wait(0.3)
	board.linear_velocity = Vector3.ZERO
	board.angular_velocity = Vector3.ZERO
	board.global_transform = Transform3D(Basis.IDENTITY, me.global_position + Vector3(0, 0.1, -0.8))
	await _wait(0.2)
	var t0 := Time.get_ticks_msec()
	me._use()
	await _until(func(): return me.board != null, 1.0)
	var took := (Time.get_ticks_msec() - t0) / 1000.0
	_say(me.board != null and me.on_board() and took <= 0.5, "S13 the use key by a board: riding %s after %.2f s (0.5 at most)" % [me.board != null, took])
	# The use key again, standing still: on foot, the board free within 1 m.
	me.skate_v = 0.0
	me.velocity = Vector3.ZERO
	await _wait(0.3)
	me._use()
	await _wait(0.3)
	var off_d: float = Vector2(board.global_position.x - me.global_position.x, board.global_position.z - me.global_position.z).length()
	_say(me.board == null and me.stance == "" and board.rider == 0 and off_d <= 1.0, "S13 the use key again: on foot (stance '%s'), the board free (rider %d), %.2f m away (1 at most)" % [me.stance, board.rider, off_d])
	# Off at 8 m/s: a bail.
	await _remount()
	var bails: int = me.skate_stats.get("bails", 0)
	await _place(-60.0, 60.0, 0.0, 8.5)
	await _wait(0.5)
	me._use()
	await get_tree().physics_frame
	_say(me.skate_stats.get("bails", 0) == bails + 1 and me.skate_stats.get("last_bail", "") == "stepped_off" and me.stance == "bail",
		"S13 off at 8 m/s: a bail of kind '%s', stance '%s'" % [me.skate_stats.get("last_bail", ""), me.stance])
	await _until(func(): return me.stance == "", 4.0)
	# A held board: refused.
	board.linear_velocity = Vector3.ZERO
	board.global_transform = Transform3D(Basis.IDENTITY, me.global_position + Vector3(0, 0.1, -0.6))
	await _wait(0.2)
	board.holder = 77
	var refused: int = board.board_stats["refused"]
	me.mount(board)
	await _wait(0.4)
	_say(me.board == null and board.rider == 0 and board.board_stats["refused"] == refused + 1, "S13 a board someone holds: refused (%d), riding %s" % [board.board_stats["refused"] - refused, me.board != null])
	board.holder = 0
	me.pending_board = null
	# A ridden board grabbed: refused, still riding. Also check the rider's action and release.
	await _remount()
	refused = board.board_stats["refused"]
	board.grab_begin()
	await get_tree().physics_frame
	_say(board.holder == 0 and me.board == board and board.board_stats["refused"] == refused + 1, "S13 a ridden board grabbed: refused (%d), holder %d, still riding %s" % [board.board_stats["refused"] - refused, board.holder, me.board == board])
	var order: Array = main.combat.order
	var weapon_was: String = me.weapon
	var gun: String = order[0] if not order.is_empty() else ""
	me.weapon = gun
	me._primary(true)
	var fired: bool = me._trigger
	me._primary(false)
	var released: bool = not me._trigger
	me.weapon = ""
	me._primary(true)
	var grabbed: bool = me.held != null
	me._primary(false)
	me.weapon = weapon_was
	_say(gun != "" and fired and released and not grabbed and me.board == board, "S13 a rider can fire and release ('%s' in hand: trigger %s) but cannot grab (holding %s)" % [gun, fired, grabbed])
	# The board removed under the rider: on foot.
	board.queue_free()
	await _wait(0.2)
	_say(me.board == null and me.stance == "", "S13 the board removed under the rider: on foot (riding %s, stance '%s')" % [me.board != null, me.stance])
	board = main.spawn_entity({"id": "base:skateboard", "xform": Transform3D(Basis.IDENTITY, me.global_position + Vector3(0, 0.1, -0.6))})
	await _wait(0.4)
	await _remount()
	# The rule off: the rider is put on foot, and asking again is refused.
	Rules.set_value("base:skating", false)
	await _wait(0.3)
	var put_off: bool = me.board == null and board.rider == 0
	refused = board.board_stats["refused"]
	me.mount(board)
	await _wait(0.4)
	_say(put_off and me.board == null and board.board_stats["refused"] == refused + 1, "S13 the rule off: put on foot %s; asking again refused (%d)" % [put_off, board.board_stats["refused"] - refused])
	Rules.set_value("base:skating", true)
	me.pending_board = null


## S7 to S9: an ollie clears a kerb, and without it the kerb is not cleared; down off a kerb rides on.
func _ollie_and_kerb() -> void:
	# A kerb with the real one's numbers (0.15 m up over 0.3 m), on a body marked "kerbs" as
	# core/ways.gd's are: its face at z = 0, rising to the north, the pavement beyond it.
	var kerb := StaticBody3D.new()
	kerb.set_meta("kerbs", true)
	var shape := CollisionShape3D.new()
	var prism := ConvexPolygonShape3D.new()
	var pts := PackedVector3Array()
	for x in [-2.0, 2.0]:
		pts.append_array([Vector3(x, 0, 0), Vector3(x, 0, -20), Vector3(x, Skate.KERB_HIGH, -0.3), Vector3(x, Skate.KERB_HIGH, -20)])
	prism.points = pts
	shape.shape = prism
	kerb.add_child(shape)
	main.add_child(kerb)
	kerb.global_position = AT + Vector3(KERB_X, FLOOR, 0)

	# S7: 6 m/s at the kerb, popped 1.5 m before it.
	await _place(KERB_X, -4.0, 0.0, 6.4)
	var popped := false
	var high := 0.0
	var t := 0.0
	while t < 3.0 and _z() > -3.0:
		if not popped and _z() <= 1.5:
			me.auto_ollie = true
			popped = true
			_note("S7 at the pop: %.2f m/s" % me.skate_v)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		high = maxf(high, me.global_position.y - FLOOR)
	await _wait(0.2)
	var up: float = me.global_position.y - FLOOR
	_say(_z() <= -3.0 and absf(up - Skate.KERB_HIGH) < 0.04 and me.stance == "skate" and me.skate_v >= 5.6 and me.board != null,
		"S7 an ollie clears a kerb: %.1f m beyond it, %.2f m up (0.15), stance '%s', %.2f m/s (5.6 or more), %.2f m at the highest, bails %d" % [-_z(), up, me.stance, me.skate_v, high, me.skate_stats.get("bails", 0)])

	# S8: the same without the ollie: at 6 m/s a bail, never riding on the pavement; at 3, stopped.
	var bails: int = me.skate_stats.get("bails", 0)
	await _place(KERB_X, -4.0, 0.0, 6.4)
	var riding_high := 0.0
	t = 0.0
	while t < 2.0 and me.on_board():
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if me.on_board():
			riding_high = maxf(riding_high, me.global_position.y - FLOOR)
	_say(me.skate_stats.get("bails", 0) == bails + 1 and me.skate_stats.get("last_bail", "") == "kerb" and riding_high < 0.08,
		"S8 no ollie at 6 m/s: a bail of kind '%s' (kerb), %.2f m up at the most while riding (under 0.08)" % [me.skate_stats.get("last_bail", ""), riding_high])
	await _remount()
	await _place(KERB_X, -1.5, 0.0, 3.0)
	await _wait(1.5)
	_say(me.board != null and me.on_board() and absf(me.skate_v) < 0.3 and _z() > -0.05 and me.global_position.y - FLOOR < 0.08 and me.skate_stats.get("bails", 0) == bails + 1,
		"S8 no ollie at 3 m/s: no bail, stopped at the kerb (%.2f m/s, %.2f m before its face, %.2f m up), still riding %s" % [me.skate_v, _z(), me.global_position.y - FLOOR, me.on_board()])

	# S9: down off the kerb at 6 m/s: rides on, speed kept.
	await _place(KERB_X, 1.5, PI, 6.0, Skate.KERB_HIGH)
	t = 0.0
	while t < 2.0 and _z() < 1.5:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	_say(me.board != null and me.skate_stats.get("bails", 0) == bails + 1 and me.skate_v >= 6.0 * 0.95,
		"S9 down off the kerb at 6 m/s: rides on (bails %d), %.2f m/s 3 m on (5.7 or more)" % [int(me.skate_stats.get("bails", 0)) - bails - 1, me.skate_v])


## S10 to S12: a crash bails; slow or glancing it does not; landings.
func _bails(c: Dictionary) -> void:
	_box(Vector3(WALL_X, 1.5, -10.5), Vector3(40, 3, 1), Basis.IDENTITY)       # a wall: its face at z = -10
	_box(Vector3(-80, 2.5, -50), Vector3(10, 5, 20), Basis.IDENTITY)           # a ledge 5 m high: its edge at z = -40

	# S10: 8 m/s square into the wall.
	var health_was: float = float(main.combat.health.get(1, 0.0))
	var bails: int = me.skate_stats.get("bails", 0)
	await _place(WALL_X, 4.0, 0.0, 8.2)          # (6 m out: the host judges a bail by the fastest it saw in the last third of a second, and the move here is not riding)
	var t := 0.0
	while t < 2.0 and me.stance != "bail":
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var at_face: float = -10.0 - _z() + 0.35
	await get_tree().physics_frame
	var limp_now: bool = me.limp and me._bail_limp
	var board_free: bool = board.rider == 0
	await _wait(0.1)
	var board_moving: float = board.linear_velocity.length()
	var harm: float = health_was - float(main.combat.health.get(1, 0.0))
	var host_harm: float = float(board.board_stats.get("bail_harm", -1.0))
	t = 0.0
	while t < 4.0 and me.stance == "bail":
		await get_tree().physics_frame
		t += 1.0 / 60.0
	_say(me.skate_stats.get("bails", 0) == bails + 1 and me.skate_stats.get("last_bail", "") == "hit" and absf(at_face) < 0.3 and limp_now and board_free
			and board_moving > 1.0 and absf(harm - 6.0) <= 1.5 and absf(harm - host_harm) < 0.01 and me.stance == "" and t < 4.0,
		"S10 a crash bails: 8 m/s into the wall: a bail '%s' %.2f m from its face, limp %s, the board free %s and moving at %.1f m/s, harm %.1f (6, give or take 1.5; the host took %.1f from %.1f m/s seen), on foot again after %.1f s more" % [
			me.skate_stats.get("last_bail", ""), at_face, limp_now, board_free, board_moving, harm, host_harm, float(board.board_stats.get("bail_speed", -1.0)), t])

	# S11: 3 m/s square into it: stopped. 8 m/s at 20 degrees to it: running along it.
	await _remount()
	bails = me.skate_stats.get("bails", 0)
	await _place(WALL_X, 8.5, 0.0, 3.0)
	await _wait(1.0)
	_say(me.skate_stats.get("bails", 0) == bails and me.on_board() and absf(me.skate_v) < 0.3,
		"S11 3 m/s square into the wall: no bail (%d), stopped (%.2f m/s), still riding %s" % [int(me.skate_stats.get("bails", 0)) - bails, me.skate_v, me.on_board()])
	var a := deg_to_rad(20.0)
	await _place(WALL_X - 15.0, 8.0, atan2(-cos(a), sin(a)), 8.0)      # the nose (cos 20, 0, -sin 20): mostly east, a little into the wall
	var met: int = me.skate_stats["met"]
	t = 0.0
	while t < 1.5 and me.skate_stats["met"] == met:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	await _wait(0.2)
	var along: float = me.velocity.x
	_say(me.skate_stats.get("bails", 0) == bails and me.on_board() and me.skate_v >= 7.0 and along >= 7.0,
		"S11 8 m/s at 20 degrees to the wall: no bail (%d), running along it at %.2f m/s (%.2f along; 7 or more)" % [int(me.skate_stats.get("bails", 0)) - bails, me.skate_v, along])

	# S12: landings. Off the 5 m ledge; an ollie landed 60 degrees round; a flat ollie at full steer.
	await _place(-80.0, 50.0, PI, 6.0, 5.0)
	t = 0.0
	while t < 3.0 and me.on_board():
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var kind: String = me.skate_stats.get("last_bail", "")
	_say(me.skate_stats.get("bails", 0) == bails + 1 and (kind == "fall" or kind == "landing"), "S12 off the 5 m ledge at 6 m/s: a bail of kind '%s'" % kind)
	await _until(func(): return me.stance == "", 4.0)
	await _remount()
	bails = me.skate_stats.get("bails", 0)
	await _place(-20.0, -60.0, 0.0, 5.0)
	me.auto_ollie = true
	await get_tree().physics_frame
	await get_tree().physics_frame
	me.rotation.y += deg_to_rad(60.0)
	await _until(func(): return not me.on_board() or me.stance == "skate", 2.0)
	_say(me.skate_stats.get("bails", 0) == bails + 1 and me.skate_stats.get("last_bail", "") == "landing", "S12 an ollie landed 60 degrees round: a bail of kind '%s'" % me.skate_stats.get("last_bail", ""))
	await _until(func(): return me.stance == "", 4.0)
	await _remount()
	bails = me.skate_stats.get("bails", 0)
	await _place(-20.0, -60.0, 0.0, 5.0)
	var yaw0: float = me.rotation.y
	me.auto_ride = Vector3(0, 1, 0)
	me.auto_ollie = true
	await get_tree().physics_frame
	await get_tree().physics_frame
	await _until(func(): return me.is_on_floor(), 2.0)
	me.auto_ride = Vector3.ZERO
	var turned := rad_to_deg(absf(wrapf(me.rotation.y - yaw0, -PI, PI)))
	await _wait(0.3)
	_say(me.skate_stats.get("bails", 0) == bails and me.on_board(), "S12 a flat ollie at full steer: turned %.1f degrees from just before the pop (the pop's own step turns on the ground; 40 in the air is a bail), no bail (%d), riding %s" % [turned, int(me.skate_stats.get("bails", 0)) - bails, me.on_board()])


# --- G1 to G6: grinding, on a pad of its own (300 m south of the course's middle) ---

const PAD := Vector3(0.0, 0.0, 300.0)


## A rail on the pad: boxes along `pts` (pad space, each point the rail's top), marked as an
## edge to grind if `marked` (the meta core/skate.gd reads), or not.
func _rail(pts: Array, marked: bool) -> StaticBody3D:
	var body := StaticBody3D.new()
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(0.06, a.y, a.distance_to(b))
		cs.shape = box
		var mid := (a + b) * 0.5
		cs.transform = Transform3D(Basis.looking_at(b - a, Vector3.UP), Vector3(mid.x, a.y * 0.5, mid.z))
		body.add_child(cs)
	if marked:
		body.set_meta("grind", [PackedVector3Array(pts)])
		body.add_to_group("grinds")
	main.add_child(body)
	body.global_position = AT + Vector3(PAD.x, FLOOR, PAD.z)
	return body


## Ride at an edge that runs along -Z at pad x `ex`: from `lat` metres to its +X side at pad z
## `z0`, nose 25 degrees across it, at `v` m/s; pop at `pop_at` metres across it; then, on the
## edge, lean against the tip (`lean`) or not. Watches until riding on the ground again, or a
## bail, or `most` seconds. What it saw: caught, metres ground, how it ended, the most it was
## off the edge's line on the first straight, the highest after leaving it, landed, bailed,
## the grind heard and posed.
func _grind_run(ex: float, z0: float, lat: float, pop_at: float, v: float, lean: bool, most: float = 6.0) -> Dictionary:
	var yaw := deg_to_rad(25.0)
	me.auto_ride = Vector3.ZERO
	me.auto_ollie = false
	me.global_position = AT + Vector3(PAD.x + ex + lat, FLOOR + 0.03, PAD.z + z0)
	me.rotation.y = yaw
	me.skate_v = v
	me.velocity = -me.global_basis.z * v
	await get_tree().physics_frame
	var out := {"caught": false, "m": 0.0, "end": "", "off_line": 0.0, "high": -1.0, "landed": false, "bailed": false, "heard": false, "posed": false, "edge_y": 0.0, "kind": ""}
	var grinds: int = me.skate_stats.get("grinds", 0)
	var bails: int = me.skate_stats.get("bails", 0)
	var landed: int = me.skate_stats["landed"]
	var popped := false
	var left := false
	var t := 0.0
	while t < most:
		var across: float = me.global_position.x - (AT.x + PAD.x + ex)
		if not popped and across <= pop_at and me.is_on_floor():
			me.auto_ollie = true
			popped = true
		if me.stance == "skate_grind":
			me.auto_ride = Vector3(0.0, -clampf(me.grind_balance * 5.0, -1.0, 1.0) if lean else 0.0, 0.0)
		else:
			me.auto_ride = Vector3.ZERO
		await get_tree().physics_frame
		await get_tree().process_frame
		t += 1.0 / 60.0
		if me.stance == "skate_grind":
			if not out["caught"]:
				out["edge_y"] = me.global_position.y - FLOOR
			out["caught"] = true
			if me.global_position.z > AT.z + PAD.z - 1.0:      # (the first straight: every rail here runs along x = ex down to z = -1)
				out["off_line"] = maxf(out["off_line"], absf(me.global_position.x - (AT.x + PAD.x + ex)))
			out["heard"] = out["heard"] or (board.look_stats.get("grinding", false) and board._grind != null and board._grind.playing)
			out["posed"] = out["posed"] or (me.figure != null and me.figure.def.get("poses", {}).has(str(board.ride["poses"]["grind"])))
		elif out["caught"]:
			left = true
			out["high"] = maxf(out["high"], me.global_position.y - FLOOR)
		if int(me.skate_stats.get("bails", 0)) > bails:
			out["bailed"] = true
			break
		if left and me.stance == "skate" and int(me.skate_stats["landed"]) > landed:
			out["landed"] = true
			break
	me.auto_ride = Vector3.ZERO
	out["caught"] = out["caught"] and int(me.skate_stats.get("grinds", 0)) > grinds
	out["m"] = float(me.skate_stats.get("grind_m", 0.0)) if out["caught"] else 0.0
	out["end"] = str(me.skate_stats.get("last_grind_end", "")) if out["caught"] else ""
	out["kind"] = str(me.skate_stats.get("last_bail", ""))
	_note("grind run at x %.0f: %s" % [ex, out])
	return out


## G1 to G6 (the city's own kerbs marked as edges are checked by tools/kerbs.gd, where a square of them is built).
func _grinds(_c: Dictionary) -> void:
	var rail_def: Dictionary = Mods.defs.get("base:grind_rail", {})
	_box(PAD + Vector3(0, -0.5, 0), Vector3(200, 1, 200), Basis.IDENTITY)
	# G1: a kerb with the real one's numbers, its lip running along -Z, marked as core/ways.gd marks one.
	var kerb := StaticBody3D.new()
	kerb.set_meta("kerbs", true)
	var shape := CollisionShape3D.new()
	var prism := ConvexPolygonShape3D.new()
	var pts := PackedVector3Array()
	for z in [20.0, -20.0]:
		pts.append_array([Vector3(0.3, 0, z), Vector3(0, Skate.KERB_HIGH, z), Vector3(-3, Skate.KERB_HIGH, z), Vector3(-3, 0, z)])
	prism.points = pts
	shape.shape = prism
	kerb.add_child(shape)
	kerb.set_meta("grind", [PackedVector3Array([Vector3(0, Skate.KERB_HIGH, 20.0), Vector3(0, Skate.KERB_HIGH, -20.0)])])
	kerb.add_to_group("grinds")
	main.add_child(kerb)
	kerb.global_position = AT + PAD + Vector3(-60.0, FLOOR, 0)
	_rail([Vector3(-30, 0.4, 5), Vector3(-30, 0.4, -5)], true)                       # G2, G3, G4: a 10 m rail
	var sharp := Vector3(0, 0.4, -1) + Vector3(-sin(deg_to_rad(60.0)), 0, -cos(deg_to_rad(60.0))) * 6.0
	_rail([Vector3(0, 0.4, 5), Vector3(0, 0.4, -1), sharp], true)                      # G5: bent 60 degrees, 6 m in
	var gentle := Vector3(30, 0.4, -1) + Vector3(-sin(deg_to_rad(20.0)), 0, -cos(deg_to_rad(20.0))) * 6.0
	_rail([Vector3(30, 0.4, 5), Vector3(30, 0.4, -1), gentle], true)                  # G5: bent 20 degrees
	_rail([Vector3(60, 0.4, 5), Vector3(60, 0.4, -5)], OS.get_cmdline_user_args().has("--skate-markall"))   # G6: not marked
	if me.board == null:
		await _remount()
	await _wait(0.3)

	var r := await _grind_run(-60.0, 12.0, 2.5, 1.25, 5.0, true)
	_say(r["caught"] and absf(r["edge_y"] - Skate.KERB_HIGH) < 0.03 and r["m"] >= 3.0 and not r["bailed"],
		"G1 an ollie onto a kerb: caught %s, %.2f m up (0.15), ground %.1f m (3 or more), ended '%s', bailed %s" % [r["caught"], r["edge_y"], r["m"], r["end"], r["bailed"]])
	if me.board == null:
		await _remount()

	r = await _grind_run(-30.0, 6.5, 2.0, 0.9, 5.5, true)
	_say(r["caught"] and r["m"] >= 7.0 and r["off_line"] <= 0.02 and absf(r["edge_y"] - 0.4) < 0.03 and r["end"] == "end",
		"G2 along a 10 m rail: caught %s, %.2f m up (0.4), ground %.1f m (7 or more), %.3f m off its line at most (0.02), ended '%s' (end)" % [r["caught"], r["edge_y"], r["m"], r["off_line"], r["end"]])
	_say(r["end"] == "end" and r["high"] >= 0.4 + 0.1 and r["landed"] and not r["bailed"] and me.on_board(),
		"G3 off the end with a pop: %.2f m up at the highest after it (0.5 or more), landed riding %s, bailed %s" % [r["high"], r["landed"], r["bailed"]])
	_say(r["heard"] and r["posed"] and board.look_stats.get("grinding", true) == false and rail_def.get("grind") is Array and rail_def.get("menu", "") == "ride",
		"the grind heard on the board %s (and silent after %s), the pose '%s' on the figure %s; the Grind Rail prop has its edge %s" % [r["heard"], board.look_stats.get("grinding", true) == false, board.ride["poses"]["grind"], r["posed"], rail_def.get("grind") is Array])
	if me.board == null:
		await _remount()

	r = await _grind_run(30.0, 5.5, 2.0, 0.9, 5.5, true)
	_say(r["caught"] and r["m"] >= 7.0 and r["end"] == "end" and not r["bailed"],
		"G5 a bend of 20 degrees is ridden round: ground %.1f m (7 or more: past the bend at 6), ended '%s' (end), bailed %s" % [r["m"], r["end"], r["bailed"]])
	if me.board == null:
		await _remount()
	r = await _grind_run(0.0, 5.5, 2.0, 0.9, 5.5, true)
	_say(r["caught"] and r["bailed"] and r["end"] == "bend" and r["kind"] == "bend" and r["m"] <= 6.5,
		"G5 a bend of 60 degrees is too sharp: caught %s, ground %.1f m (to the bend, 6 at most), a bail %s of kind '%s' (bend)" % [r["caught"], r["m"], r["bailed"], r["kind"]])
	if me.board == null:
		await _remount()

	r = await _grind_run(-30.0, 5.5, 2.0, 0.9, 5.5, false)
	_say(r["caught"] and r["bailed"] and r["end"] == "balance" and r["kind"] == "balance" and r["m"] < 8.0 and board.rider == 0,
		"G4 no lean: the balance goes, a bail of kind '%s' (balance) after %.1f m (before the end), the board free %s" % [r["kind"], r["m"], board.rider == 0])
	if me.board == null:
		await _remount()

	var grinds: int = me.skate_stats.get("grinds", 0)
	r = await _grind_run(60.0, 5.5, 2.0, 0.9, 5.5, true, 3.0)
	_say(int(me.skate_stats.get("grinds", 0)) == grinds and not r["caught"],
		"G6 a rail not marked is not ground: grinds %d (none)" % [int(me.skate_stats.get("grinds", 0)) - grinds])


## Get back on the board after a bail: it is brought to the rider's feet.
func _remount() -> void:
	await _until(func(): return me.stance == "" or me.stance == "crouch", 4.0)
	board.linear_velocity = Vector3.ZERO
	board.angular_velocity = Vector3.ZERO
	board.global_transform = Transform3D(Basis.IDENTITY, me.global_position + Vector3(0, 0.1, -0.5))
	await get_tree().physics_frame
	me.mount(board)
	await _until(func(): return me.board != null, 1.0)
	if me.board == null:
		_note("could not get back on: %s, stance '%s'" % [board.board_stats, me.stance])


func _note(what: String) -> void:
	print("SKATE note: ", what)


## How far south (+) of the course's middle the rider is.
func _z() -> float:
	return me.global_position.z - AT.z


## Put the rider on the course: `x` across, `along` metres up the ramp's face (on the ramp's
## lane) or `along` metres south of the middle (elsewhere: a negative number is north),
## facing `yaw`, at `v` m/s along the nose.
func _place(x: float, along: float, yaw: float, v: float, lift: float = 0.0) -> void:
	me.auto_ride = Vector3.ZERO
	me.auto_ollie = false
	var at := AT + Vector3(x, FLOOR + lift + 0.03, -along)
	if is_equal_approx(x, RAMP_X):
		var a := atan(SLOPE)
		at = AT + Vector3(x, FLOOR + along * sin(a) + 0.03, -along * cos(a))
	me.global_position = at
	me.rotation.y = yaw
	me.skate_v = v
	me.velocity = -me.global_basis.z * v
	await get_tree().physics_frame


## How far up the ramp's face the rider is (metres).
func _ramp_s() -> float:
	return (AT.z - me.global_position.z) / cos(atan(SLOPE))


func _box(center: Vector3, size: Vector3, basis: Basis) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mesh.mesh = bm
	body.add_child(mesh)
	main.add_child(body)
	body.global_transform = Transform3D(basis, AT + Vector3(center.x, FLOOR + center.y, center.z))


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _say(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		failed += 1
	print("SKATE ", "ok" if ok else "FAIL", ": ", what)


func _end() -> void:
	if verdicts != EXPECTED:
		failed += 1
		print("SKATE FAIL: %d verdicts, %d expected (a check did not run)" % [verdicts, EXPECTED])
	print("SKATE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
