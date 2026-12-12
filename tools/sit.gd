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
## Objects job 3 (item 187): seated, and something happens. Run between S5 and S6, and S7 grown:
##   S8  the host, seated on A, is shot: hurt as on foot (the same health lost), still seated, the guest
##       seeing it on A within 5 cm with the same health; a blow that floors stands it up, A freed.
##   S9  the guest sits on D (a loose bench the check spawns on an open lane it finds, carrying the
##       street bench's loose_at: it stands for a street bench until job 8 lets those come loose); a
##       car at two thirds of loose_at drives into it: D held still and not moved, the car stopped
##       short, the guest still seated and unhurt, within 5 cm of its seat on both machines.
##   S10 a car at or over loose_at: D knocked loose (moved, no longer held), the guest thrown off with
##       the run-down harm, on the ground and clear of every solid, the host's picture of the guest
##       within 5 cm of the guest's own; the table empty.
##   S11 the guest sits on C (the loose bench): C is held still; the host's grab of it is refused; C
##       moved 2 m by the check (standing for a mod or a blast carrying it off): the guest is stood up
##       on the ground, C let go as it was (not frozen); the table empty.
##   S7  (grown) the host dies seated: A freed, the body limp, no limb starting in the ground or the
##       bench (the lowest point of every limb's box over the ground as they go limp), the body clear of
##       every solid and on the ground,
##       within 1.6 m of A; the guest sees the body within 5 cm of the host's own, not seated.
##   S12 (S7's old half) the guest leaves: B freed, the table empty.
## Break, on the host: `--sit-break=table` (no table kept: S1, S2, S4, S6 must FAIL); and job 3's,
## each failing its case: `shield` (S9: a sitter run over as if standing), `loose` (S10: the car never
## knocks the bench loose), `freeze` (S11: a sat-on thing not held still, and picked up), `moved` (S11:
## the sitter left on a seat that was carried off), `ragdoll` (S7: the body left where the seat put it).

const Seats := preload("res://core/seats.gd")
const Kinds := preload("res://core/kinds.gd")
const CHECKS := 14     # S1 to S12 and the two bench edges
const NEAR := 0.05
const BENCH := "base:sitcheck_bench"      # the loose bench with the street bench's loose_at (S9, S10)

var main: Node
var seats: Node
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	seats = main.seats
	# D's bench (S9, S10), on every copy before anything is spawned: a loose bench ("like": the bench
	# kind, so its seats) with the street bench's loose_at.
	if Mods.defs.has("base:bench") and not Mods.defs.has(BENCH):
		var def: Dictionary = (Mods.defs["base:bench"] as Dictionary).duplicate(true)
		def["like"] = "bench"
		def["id"] = BENCH
		def["loose_at"] = float(Kinds.of("street/base:bench").get("loose_at", 0.0))
		Mods.defs[BENCH] = def
	if not multiplayer.is_server():
		await _guest()
		return
	var args := OS.get_cmdline_user_args()
	seats.no_table = args.has("--sit-break=table")
	for arg in args:
		if str(arg).begins_with("--sit-break="):
			seats.breaks[str(arg).substr(12)] = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	_bench_loose_at()
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:bleeding", 0)     # (S8 reads health 0.6 s after a pistol hit: since Iteration 506 the wound bleeds meanwhile)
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

	# A street bench and a loose park bench: the prompt reaches the front edge.
	for key in [a, c]:
		var point = seats.place(key)
		var edge_ok := false
		if point != null:
			var origin: Vector3 = point.origin - Vector3.UP * 0.45
			var forward: Vector3 = -point.basis.z
			var reach := float(Seats.conf()["reach"])
			var close: Array = seats.near(origin + forward * (reach + 0.15), reach, true)
			var far: Array = seats.near(origin + forward * (reach + 0.45), reach, true)
			edge_ok = close.any(func(row): return row[0] == key) and not far.any(func(row): return row[0] == key)
		_check(edge_ok, "Sit reaches the edge of %s and stops beyond it" % key)

	# S1: the host sits on A.
	await _go_before(me, a)
	await _wait(0.4)
	var offered: String = seats.offered
	var prompt: String = main.offers.prompt_text() if main.offers.prompt_text() != "" else "(none)"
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

	_trace_c(loose, "after S4")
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

	_trace_c(loose, "after S5")
	# S8: shot while seated. A plain shot hurts as on foot and leaves the sitter seated; a blow that
	# floors stands them up (docs/objects.md, section 5, "Shot").
	await _go_before(me, a)
	await _use(me)
	await _wait(0.6)
	var hp0 := float(main.combat.health.get(1, 0.0))
	main.combat.damage(me, 20.0, gid, {"weapon": "base:pistol"})
	await _wait(0.6)
	var hp1 := float(main.combat.health.get(1, 0.0))
	var want_hp := hp0 - 20.0 * float(Rules.get_value("base:damage", 1.0))
	var kept: bool = me.seat == a and me.stance == "sit" and Seats.sitter(a) == 1
	told = await _step("see_host", {"seat": a})
	var seen_ok: bool = told is Dictionary and float(told.get("off", 9.0)) < NEAR and absf(float(told.get("hp", -1.0)) - hp1) < 0.01 and str(told.get("stance", "")) == "sit"
	_trace_c(loose, "after the shot")
	main.combat.damage(me, 1.0, gid, {"floors": true, "dir": ax.basis.z})     # (from in front: thrown back, away from C, 4 m in front of A)
	await _wait(0.8)
	var floored: bool = me.seat == "" and me.stance != "sit" and Seats.sitter(a) == 0
	var told2 = await _step("see_host", {"seat": a})
	_check(kept and absf(hp1 - want_hp) < 0.01 and seen_ok and floored and told2 is Dictionary and str(told2.get("stance", "sit")) != "sit" and _empty(), "S8 shot seated: health %.1f -> %.1f (%.1f, as on foot), still seated (%s); the guest sees the host %s m from A (under %.2f), its health %s, stance %s; a blow that floors stood it up (%s; the guest sees stance \"%s\"); the table %s (empty)" % [hp0, hp1, want_hp, kept, _said(told, "off"), NEAR, _said(told, "hp"), _said(told, "stance"), floored, _said(told2, "stance"), Net.shared.get("seats", {})])

	_trace_c(loose, "after S8")
	# S9, S10: a car into a sat-on bench, under and at or over its loose_at. The bench is a loose one
	# with the street bench's loose_at (it stands for a street bench until objects job 8 lets those
	# come loose), on an open lane the check finds, facing the car; the guest sits on it.
	var lane: Array = _open_lane(ax.origin)
	var d_node: Node3D = null
	var d := ""
	if lane.is_empty():
		_check(false, "S9 an open lane for the car near the spawn")
		_check(false, "S10 (no lane)")
	else:
		var toward: Vector3 = lane[1]
		var d_at: Vector3 = lane[0]
		d_at.y = main.city.stand_on(d_at) + 0.5
		_bench_loose_at()
		d_node = main.spawn_entity({"id": BENCH, "xform": Transform3D(Basis.looking_at(toward, Vector3.UP), d_at)})
		await _wait(1.5)
		d = "p:%s:1" % d_node.name
		var dp = seats.place(d)
		if dp != null and (-(dp as Transform3D).basis.z).dot(toward) < 0.0:      # its sitter must face the car
			d_node.global_basis = Basis.looking_at(-toward, Vector3.UP)
			await _wait(1.0)
		var la: float = seats.loose_at(d)
		print("SIT bench D %s, loose_at %.2f m/s (the street bench's %.2f)" % [d, la, float(Kinds.of("street/base:bench").get("loose_at", 0.0))])
		var r9 := await _car_case(d, d_node, toward, la * 0.66, gid)
		_check(r9["seat"] == d and r9["kept"] and r9["hp_lost"] < 0.01 and r9["d_moved"] < NEAR and r9["frozen"] and r9["least"] > 0.5 and r9["off"] < NEAR and r9["guest_off"] < NEAR, "S9 a car at %.1f m/s (under loose_at %.2f) into D: the guest still on it (its seat \"%s\", the table %s), unhurt (lost %.1f), D moved %.3f m and held still (%s), the car stopped short (its middle came within %.2f m of D, %.2f m/s after); the host sees the guest %.3f m from D's seat, the guest itself %.3f (under %.2f)" % [r9["speed"], la, r9["seat"], r9["kept"], r9["hp_lost"], r9["d_moved"], r9["frozen"], r9["least"], r9["car_after"], r9["off"], r9["guest_off"], NEAR])
		var knocked0: int = seats.knocked
		var r10 := await _car_case(d, d_node, toward, maxf(la * 1.35, la + 3.0), gid)
		var want_lost: float = (float(r10["hit_speed"]) - 4.0 + 1.0) * 6.0 * float(Rules.get_value("base:damage", 1.0))
		_check(r10["seat"] == "" and r10["stance"] != "sit" and not r10["kept"] and float(r10["hit_speed"]) >= la and absf(float(r10["hp_lost"]) - want_lost) < 0.5 and r10["d_moved"] > 0.5 and not r10["frozen"] and seats.knocked > knocked0 and r10["grounded"] and r10["clear"] and r10["seen_off"] < NEAR and _empty(), "S10 a car at %.1f m/s (loose_at %.2f) into D: D knocked loose (moved %.2f m, held still %s, knocked %d -> %d); the guest thrown off (its seat \"%s\", stance \"%s\"), hit at %.1f m/s, hurt %.1f (%.1f, the run-down harm for it), on the ground (%s) and clear (%s); the host's picture of the guest %.3f m from the guest's own (under %.2f); the table %s (empty)" % [r10["speed"], la, r10["d_moved"], r10["frozen"], knocked0, seats.knocked, r10["seat"], r10["stance"], r10["hit_speed"], r10["hp_lost"], want_lost, r10["grounded"], r10["clear"], r10["seen_off"], NEAR, Net.shared.get("seats", {})])

	_trace_c(loose, "after S10")
	# S11: a sat-on loose seat is held still and cannot be picked up; carried off (moved by the check,
	# standing for a mod or a blast), its sitter is stood up and the seat let go as it was.
	await _step("stand", {})
	await _wait(0.5)
	if not Seats.upright(loose) or seats.place(c) == null:
		print("SIT C was knocked over before S11 (at %s): S11 cannot be played on it" % str(loose.global_position))
	var c_free_before: bool = not (loose as RigidBody3D).freeze
	print("SIT C on the host at %s, its up %s, its seat's place %s" % [loose.global_position, loose.global_basis.y, seats.place(c)])
	told = await _step("sit", {"seat": c})
	await _wait(0.6)
	var c_held: bool = (loose as RigidBody3D).freeze
	var grabs0: int = seats.grabs_refused
	loose.pick_up()
	await _wait(0.5)
	var not_grabbed: bool = int(loose.holder) == 0 and seats.grabs_refused > grabs0
	told = await _step("report", {"seat": c})
	var still: bool = told is Dictionary and told.get("seat", "") == c and float(told.get("off", 9.0)) < NEAR
	if int(loose.holder) != 0:
		loose.let_go(false)
		await _wait(0.3)
	var put0: int = seats.put_off_count
	loose.global_position += ax.basis.x * 2.0
	await _wait(1.2)
	var told3 = await _step("report", {"seat": c})
	await _wait(0.4)
	_check(c_free_before and told is Dictionary and c_held and not_grabbed and still and seats.put_off_count > put0 and told3 is Dictionary and told3.get("seat", "x") == "" and str(told3.get("stance", "sit")) != "sit" and bool(told3.get("grounded", false)) and not (loose as RigidBody3D).freeze and _empty(), "S11 C free before (%s); the guest sat on it: held still (%s), the host's grab refused (%s; holder %d, refused %d -> %d), the guest still on it %s m from its seat; C moved 2 m: the guest stood up (put off %d -> %d; its seat \"%s\", stance \"%s\", on the ground %s), C let go (frozen %s); the table %s (empty)" % [c_free_before, c_held, not_grabbed, int(loose.holder), grabs0, seats.grabs_refused, _said(told, "off"), put0, seats.put_off_count, _said(told3, "seat"), _said(told3, "stance"), _said(told3, "grounded"), (loose as RigidBody3D).freeze, Net.shared.get("seats", {})])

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

	# S7: the host dies seated: A is freed, and it falls as a ragdoll from where getting up would
	# stand it, never inside the bench or the ground; the guest sees the same.
	var a_kept: bool = Seats.sitter(a) == 1 and me.seat == a
	main.combat.damage(me, 10000.0)
	for i in 3:
		await get_tree().physics_frame
	var limbs_at_once := _limbs_over_ground(me)     # (as the limbs go limp: none starts in the ground or the bench)
	await _wait(0.4)
	var dead_clear := _clear(me)
	var limp_on: bool = me._limp != null and bool(me._limp.active)
	var dead_ground: float = me.global_position.y - main.city.stand_on(me.global_position)
	await _wait(2.0)
	var lie_ground: float = me.global_position.y - main.city.stand_on(me.global_position)
	var lie_near: float = Vector2(me.global_position.x - ax.origin.x, me.global_position.z - ax.origin.z).length()
	told = await _step("see_host", {"seat": a})
	var seen_off: float = (told["pos"] as Vector3).distance_to(me.global_position) if told is Dictionary and told.get("pos") is Vector3 else 9.0
	_check(a_kept and Seats.sitter(a) == 0 and me.seat == "" and dead_clear and limp_on and limbs_at_once > -0.1 and limbs_at_once < 5.0 and absf(dead_ground) < 0.3 and absf(lie_ground) < 0.3 and lie_near < 1.6 and seen_off < NEAR and told is Dictionary and str(told.get("stance", "sit")) != "sit" and Seats.sitter(b) == gid, "S7 the host died seated on A (%s): A freed (%d), its seat \"%s\", limp (%s), its limbs' lowest point %.2f m over the ground as they went limp (over -0.10), its body clear of every solid (%s) %.2f m over the ground at once and %.2f after 2 s, %.2f m from A; the guest sees the host's body %.3f m from the host's own (under %.2f), stance \"%s\"; B still the guest's (%d)" % [a_kept, Seats.sitter(a), me.seat, limp_on, limbs_at_once, dead_clear, dead_ground, lie_ground, lie_near, seen_off, NEAR, _said(told, "stance"), Seats.sitter(b)])

	# S12: the guest leaves: B is freed, the table is empty.
	_n += 1
	Net.share("sitcheck", {"step": "leave", "n": _n})
	await _until(func(): return main.players.get_node_or_null(str(gid)) == null, 10.0)
	await _wait(0.6)
	var b_freed: bool = Seats.sitter(b) == 0
	_check(b_freed and _empty(), "S12 the guest left: B freed (%s); the table %s (empty)" % [b_freed, Net.shared.get("seats", {})])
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


## D's bench takes the street bench's loose_at once the game is in (the street files are read by then).
func _bench_loose_at() -> void:
	if Mods.defs.has(BENCH):
		print("SIT the street bench's loose_at now %s" % str(Kinds.of("street/base:bench").get("loose_at", "(no record)")))
		Mods.defs[BENCH]["loose_at"] = float(Kinds.of("street/base:bench").get("loose_at", 0.0))
		Kinds._memo.erase("props/" + BENCH)      # (worked out before the street files were read)


## The lowest point of any limp limb's box over the ground under it (m; INF when nothing is limp).
func _limbs_over_ground(body: Node) -> float:
	var low := INF
	var limp = body.get("_limp")
	if limp == null:
		return low
	for part in (limp.bodies as Dictionary).values():
		for sh in (part as Node).get_children():
			if sh is CollisionShape3D and (sh as CollisionShape3D).shape is BoxShape3D:
				var half: Vector3 = ((sh as CollisionShape3D).shape as BoxShape3D).size * 0.5
				var xf: Transform3D = (sh as CollisionShape3D).global_transform
				for c in 8:
					var corner: Vector3 = xf * Vector3(half.x * (1 if c & 1 else -1), half.y * (1 if c & 2 else -1), half.z * (1 if c & 4 else -1))
					low = minf(low, corner.y - float(main.city.stand_on(corner)))
	return low


func _trace_c(e: Node3D, when: String) -> void:
	if is_instance_valid(e):
		print("SIT C %s: at %s, its up %s, frozen %s, asleep %s" % [when, str(e.global_position.snapped(Vector3.ONE * 0.01)), str(e.global_basis.y.snapped(Vector3.ONE * 0.01)), (e as RigidBody3D).freeze, (e as RigidBody3D).sleeping])


func _empty() -> bool:
	return (Net.shared.get("seats", {}) as Dictionary).is_empty()


## S9, S10: the guest on seat `d` of bench `bench`; an empty car driven at it along -`toward` at
## `speed`, its nose starting 1.5 m from the bench; what came of it, once things have settled.
func _car_case(d: String, bench: Node3D, toward: Vector3, speed: float, gid: int) -> Dictionary:
	if Seats.sitter(d) != gid:
		await _step("sit", {"seat": d})
		await _wait(0.8)
	var guest: Node3D = main.players.get_node_or_null(str(gid))
	var hp0 := float(main.combat.health.get(gid, 0.0))
	var held_at: Vector3 = bench.global_position
	var way := -toward
	var start := held_at + toward * 6.0
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), main.ground(Vector3(start.x, 0.6, start.z))), "transient": true})
	var half: float = car.body_size.z * 0.5
	start = held_at + toward * (half + 1.5 + 0.3)
	car.global_position = main.ground(Vector3(start.x, 0.6, start.z))
	await _wait(0.6)
	car.linear_velocity = way * speed
	car.set("_last_vel", way * speed)
	var least := INF                     # how near the car's middle came to the bench, along the way (> 0: short of it)
	var knocked0: int = seats.knocked
	var braked := -1
	for i in 150:
		await get_tree().physics_frame
		least = minf(least, (car.global_position - held_at).dot(toward))
		if braked < 0 and seats.knocked > knocked0:
			braked = i                       # the driver stands on the brakes once the bench is hit (else the empty car runs the thrown sitter down again)
		if braked >= 0 and i == braked + 6:
			car.linear_velocity = Vector3.ZERO
			car.set("_last_vel", Vector3.ZERO)
		if i % 15 == 0:
			print("SIT car trace %d: %.2f m/s, %.2f m short of the bench, the guest %s, the bench at %s" % [i, car.linear_velocity.length(), (car.global_position - held_at).dot(toward), str(guest.global_position.snapped(Vector3.ONE * 0.01)) if guest != null else "-", str(bench.global_position.snapped(Vector3.ONE * 0.01))])
	await _wait(1.5)
	var r := {"speed": speed, "car_after": car.linear_velocity.length(), "least": least}
	r["d_moved"] = bench.global_position.distance_to(held_at)
	r["frozen"] = (bench as RigidBody3D).freeze
	r["kept"] = Seats.sitter(d) == gid
	r["hp_lost"] = hp0 - float(main.combat.health.get(gid, 0.0))
	r["hit_speed"] = seats.knock_speed if braked >= 0 else 0.0
	var told = await _step("report", {"seat": d})
	r["seat"] = str(told.get("seat", "?")) if told is Dictionary else "no answer"
	r["stance"] = str(told.get("stance", "?")) if told is Dictionary else "no answer"
	r["guest_off"] = float(told.get("off", 9.0)) if told is Dictionary else 9.0
	r["grounded"] = told is Dictionary and bool(told.get("grounded", false))
	r["clear"] = told is Dictionary and bool(told.get("clear", false))
	r["above"] = told.get("above", "?") if told is Dictionary else "?"
	r["floor"] = told.get("floor", "?") if told is Dictionary else "?"
	r["off"] = _off(guest, d) if guest != null else 9.0
	r["seen_off"] = (told["pos"] as Vector3).distance_to(guest.global_position) if told is Dictionary and told.get("pos") is Vector3 and guest != null else 9.0
	print("SIT car case at %.1f m/s: %s" % [speed, r])
	car.queue_free()
	await _wait(0.3)
	return r


## An open, flat lane 14 to 46 m from `from` (A) for S9 and S10, the car driving away from it: [the bench's place, the way from the bench to the
## car], or [] if none is found. Nothing solid 1.5 m behind the bench to 10 m in front of it, 3.4 m
## wide, from 0.25 m to 2.2 m over the ground, which is within 0.12 m of level along it.
func _open_lane(from: Vector3) -> Array:
	var space: PhysicsDirectSpaceState3D = (main as Node3D).get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	box.size = Vector3(3.4, 1.95, 11.5)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	var skip: Array = []
	for p in main.players.get_children():
		skip.append((p as CollisionObject3D).get_rid())
	q.exclude = skip
	for r in [14.0, 20.0, 28.0, 36.0, 46.0]:
		for i in 12:
			var ang := TAU * i / 12.0
			var at: Vector3 = from + Vector3(cos(ang), 0, sin(ang)) * float(r)
			if not main.city.in_map(main.city.cell_of(at)):
				continue
			for way: Vector3 in [Vector3.RIGHT, Vector3.BACK, Vector3.LEFT, Vector3.FORWARD]:
				if (at - from).dot(way) > 0.0:
					continue                # (the car drives away from A and C, so what it throws flies away from them)
				var g0: float = main.city.stand_on(at)
				var g1: float = main.city.stand_on(at + way * 5.0)
				var g2: float = main.city.stand_on(at + way * 10.0)
				var g3: float = main.city.stand_on(at - way * 1.5)
				if absf(g0 - main.city.surface(at.x, at.z)) > 0.2 or absf(g2 - main.city.surface(at.x + way.x * 10.0, at.z + way.z * 10.0)) > 0.2:
					continue                # (on the land, not on a line's deck over it)
				if maxf(maxf(g0, g1), maxf(g2, g3)) - minf(minf(g0, g1), minf(g2, g3)) > 0.12:
					continue
				var mid: Vector3 = at + way * 4.25
				q.transform = Transform3D(Basis.looking_at(way, Vector3.UP), Vector3(mid.x, g0 + 0.25 + 0.975, mid.z))
				if space.intersect_shape(q, 1).is_empty():
					print("SIT lane at %s, the car from %s" % [str(at.snapped(Vector3.ONE * 0.1)), str(way)])
					return [at, way]
	return []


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
	_bench_loose_at()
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
				await _until(func(): return seats.place(str(st["seat"])) != null, 5.0)     # (this copy's puppet of a loose seat may still be settling)
				await _go_before(me, str(st["seat"]))
				await _use(me)
				await _wait(0.6)
				var host: Node3D = main.players.get_node_or_null("1")
				report = {"seat": me.seat, "host_off": _off(host, str(all.get("a", ""))) if host != null else 9.0}
				if me.seat != str(st["seat"]):
					print("SIT guest could not sit on %s: stance \"%s\", on the floor %s, dead %s, held %s, weapon \"%s\"" % [st["seat"], me.stance, me.is_on_floor(), me.dead, me.held, me.weapon])
					print("SIT guest: can sit %s, offered %s, the pick %s, the seat's place %s, me at %s, climbing %s, swimming %s, board %s" % [me.can_sit(), seats.offer_for(me), me.use_pick(), seats.place(str(st["seat"])), me.global_position, me._climb, me._swim, me.board])
					var th = seats._thing(str(st["seat"]))
					print("SIT guest: the thing %s, at %s, its up %s, def %s" % [th, th.global_position if th != null else "-", th.global_basis.y if th != null else "-", th.get("def_id") if th != null else "-"])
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
			"see_host":
				var host: Node3D = main.players.get_node_or_null("1")
				if host != null:
					report = {"off": _off(host, str(st["seat"])), "hp": float(main.combat.health.get(1, -1.0)), "stance": str(host.stance), "pos": host.global_position}
			"report":
				report = {"seat": me.seat, "stance": me.stance, "off": _off(me, str(st["seat"])), "pos": me.global_position,
					"grounded": absf(me.global_position.y - float(main.city.stand_on(me.global_position))) < 0.6, "clear": _clear(me),
					"above": me.global_position.y - float(main.city.stand_on(me.global_position)), "floor": me.is_on_floor()}
			"late_see":
				var host: Node3D = main.players.get_node_or_null("1")
				var g: Node3D = main.players.get_node_or_null(str(st["gid"]))
				report = {"a_by": Seats.sitter(str(st["a"])), "b_by": Seats.sitter(str(st["b"])),
					"a_off": _off(host, str(st["a"])) if host != null else 9.0, "b_off": _off(g, str(st["b"])) if g != null else 9.0}
		guest_says.rpc_id(1, step, report)
	print("SIT guest: done")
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
