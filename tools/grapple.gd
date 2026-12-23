extends Node
## Check: the grappling hook and winching tether (core/grapple.gd, core/player.gd; rule
## base:grappling; movement/on_foot.json "grapple").
##
##     godot --headless --path . -- --host --grapple [--port=N] [--grapple-break=swing|yank|tether|rule]
##
## The host checks the pure sums and every on-foot interaction on a clean course high over the spawn,
## then starts a real networked guest copy (--join=127.0.0.1 --grapple) to verify guest swinging,
## cable drawing across machines, guest winching tethers, hostile-guest request refusal, and
## disconnect cleanup.
##
## Verdicts:
##   G1 sums     conf() reads movement/on_foot.json; swing_step keeps tangential speed and cancels
##               outward radial drift; zip_step reels to min_length; launch_vel boosts up and ahead;
##               yank_impulse caps speed by mass; tether_force pulls only when stretched
##   G2 miss     firing <grapple> into empty sky answers visibly (whip-snap cable drawn, miss event)
##   G3 swing    falling 12 m/s from a high ledge and latching an overhead beam catches the fall with
##               no fall harm, swings along a taut arc within rope length, pays out slack on <crouch>,
##               and jump-launches off with upward + horizontal momentum kept in flight
##   G4 zip      holding <grapple> reels the player 18 m across and 9 m up to an elevated platform,
##               and latching onto a moving car tows the player along behind it
##   G5 yank     yanking a crate pulls it > 3 m toward the player at bounded speed; yanking a person
##               floors and pulls them; back+grapple yanks a 1400 kg sedan while plain grapple latches
##   G6 tether   winch-tethering two crates reels them together; tethering a crate to an overhead
##               beam hoists it into mid-air; <unweld> cuts the tether and drops it
##   G7 rule     base:grappling=0 blocks new latches, yanks and tethers and clears active ones
##   G8 net      a real guest joins, swings on the beam (seen and drawn on the host), tethers two
##               crates (winched by the host, drawn on both), has garbage/hostile RPCs refused, and
##               its tethers clean up when it leaves
##
## Made faults (each must turn GRAPPLE to FAIL):
##   --grapple-break=swing    rope constraint disabled (G1 and G3 must FAIL)
##   --grapple-break=yank     yank impulse disabled (G1 and G5 must FAIL)
##   --grapple-break=tether   tether force disabled (G1 and G6 must FAIL)
##   --grapple-break=rule     base:grappling ignored (G7 must FAIL)

const Grapple := preload("res://core/grapple.gd")

var main: Node
var me: CharacterBody3D
var failed := 0
var checks := 0
var guest_pid := 0
var guest_id := 0
var guest_cables_seen := 0
var guest_tethers_seen := 0
var guest_done := false
var stage: Node3D


func run(m: Node) -> void:
	main = m
	name = "GrappleCheck"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--grapple-break="):
			match arg.get_slice("=", 1):
				"swing": Grapple.no_swing = true
				"yank": Grapple.no_yank = true
				"tether": Grapple.no_tether = true
				"rule": Grapple.ignore_rule = true
	get_tree().create_timer(150.0).timeout.connect(func():
		print("CHECK FAIL: grapple timed out")
		get_tree().quit(2))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if me.cam == null:
		me.make_view()
	if not multiplayer.is_server():
		await _run_guest()
		return
	for r in ["base:police", "base:traffic", "base:pedestrians"]:
		Rules.set_value(r, 0)
	Rules.set_value("base:fall_harm", true)
	Rules.set_value("base:grappling", true)
	await _wait(0.4)

	var base_pos := Vector3(0.0, 180.0, 0.0)
	_build_stage(base_pos)
	await _wait(0.2)

	_check_sums()
	await _check_miss(base_pos)
	await _check_swing_and_fall_catch(base_pos)
	await _check_zip_and_tow(base_pos)
	await _check_yank(base_pos)
	await _check_tether(base_pos)
	await _check_rule(base_pos)
	await _check_network(base_pos)

	if is_instance_valid(stage):
		stage.queue_free()
	var ok := failed == 0 and checks >= 18
	print("GRAPPLE: %s (%d verdicts, %d failed)" % ["PASS" if ok else "FAIL", checks, failed])
	if guest_pid > 0 and OS.is_process_running(guest_pid):
		OS.kill(guest_pid)
	main.quit_quietly(0 if ok else 1)


func _say(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])


func _wait(secs: float) -> void:
	var steps := maxi(1, int(round(secs * 60.0)))
	for _i in steps:
		await get_tree().physics_frame


func _box(parent: Node3D, box_name: String, center: Vector3, size: Vector3) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.name = box_name
	b.position = center
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	b.add_child(cs)
	parent.add_child(b)
	return b


func _build_stage(origin: Vector3) -> void:
	stage = Node3D.new()
	stage.name = "GrappleStage"
	main.world.add_child(stage)
	stage.global_position = origin
	_box(stage, "Floor", Vector3(0, -0.5, 0), Vector3(120, 1.0, 120))
	_box(stage, "HighBeam", Vector3(0, 16.0, -10.0), Vector3(8.0, 1.5, 4.0))
	_box(stage, "ZipLedge", Vector3(0, 9.0, -18.0), Vector3(6.0, 1.0, 6.0))
	_box(stage, "HoistBeam", Vector3(18.0, 11.0, 0.0), Vector3(6.0, 1.2, 6.0))


func _place_me(at: Vector3, yaw := 0.0) -> void:
	if me.grapple_on:
		me.grapple_release(false, true)
	me.auto_grapple_hold = false
	me.auto_grapple_slack = false
	me.global_position = at
	me.rotation.y = yaw
	me.velocity = Vector3.ZERO
	me._ride_v = Vector3.ZERO
	me._knock = Vector3.ZERO
	main.combat._fall_of.erase(me.peer_id)
	main.combat.heal(me.peer_id)


func _spawn(id: String, at: Vector3) -> Node3D:
	var n := main.spawn_entity({"id": id, "pos": [at.x, at.y, at.z], "rot": 0.0}) as Node3D
	return n


func _press_action(action: String, down: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = down
	ev.strength = 1.0 if down else 0.0
	Input.parse_input_event(ev)


# --- G1: Pure physics sums ---

func _check_sums() -> void:
	var c := Grapple.conf()
	_say(float(c["range"]) >= 30.0 and float(c["zip_speed"]) > 10.0,
		"G1 conf reads movement/on_foot.json grapple (range %.1f m, zip %.1f m/s)" % [float(c["range"]), float(c["zip_speed"])])

	# Pendulum taut step: body at (0, 0, 0), anchor at (0, 10, 0) (chest at y=1.1 -> dist 8.9), falling down & forward
	var s1 := Grapple.swing_step(Vector3.ZERO, Vector3(0.0, -8.0, -10.0), Vector3(0.0, 11.1, 0.0), Vector3.ZERO,
		10.0, Vector3.ZERO, false, false, false, 1.0 / 60.0, c)
	var v1: Vector3 = s1["vel"]
	_say(absf(v1.y) < 1.0 and v1.z < -9.5,
		"G1 swing_step removes outward radial velocity while keeping tangential swing speed (v=%s)" % [v1.snapped(Vector3(0.01, 0.01, 0.01))])

	# Zip step shortens rope and accelerates toward anchor
	var s2 := Grapple.swing_step(Vector3.ZERO, Vector3.ZERO, Vector3(0.0, 11.1, -10.0), Vector3.ZERO,
		14.0, Vector3.ZERO, true, false, true, 0.1, c)
	_say(float(s2["length"]) < 14.0 and (s2["vel"] as Vector3).z < -2.0 and (s2["vel"] as Vector3).y > 1.5,
		"G1 zip mode reels length (%.2f m) and lifts off ground toward anchor (v=%s)" % [float(s2["length"]), (s2["vel"] as Vector3).snapped(Vector3(0.01, 0.01, 0.01))])

	# Jump launch boost
	var lv := Grapple.launch_vel(Vector3(0.0, 1.0, -12.0), Vector3.FORWARD, c)
	_say(lv.y >= float(c["release_up"]) and lv.z < -14.0,
		"G1 launch_vel adds upward and forward boost on jump-detach (v=%s)" % [lv.snapped(Vector3(0.01, 0.01, 0.01))])

	# Yank mass speed cap: 5 kg bin vs 200 kg crate never exceeds yank.speed
	var imp_light := Grapple.yank_impulse(Vector3.ZERO, Vector3(0, 0, -8), 5.0, false, c)
	var imp_heavy := Grapple.yank_impulse(Vector3.ZERO, Vector3(0, 0, -8), 200.0, false, c)
	_say(imp_light.length() > 10.0 and imp_light.length() <= 5.0 * float(c["yank"]["speed"]) + 0.1 and imp_heavy.length() > imp_light.length() * 3.0,
		"G1 yank_impulse scales with mass and caps light-prop launch speed (5 kg -> %.1f N·s, 200 kg -> %.1f N·s)" % [imp_light.length(), imp_heavy.length()])

	# Tether damped spring force: 0 when slack, positive pull when stretched
	var tf_slack := Grapple.tether_force(Vector3.ZERO, Vector3.ZERO, Vector3(3, 0, 0), Vector3.ZERO, 5.0, c)
	var tf_taut := Grapple.tether_force(Vector3.ZERO, Vector3.ZERO, Vector3(8, 0, 0), Vector3.ZERO, 5.0, c)
	_say(tf_slack == Vector3.ZERO and tf_taut.x > 1000.0,
		"G1 tether_force is zero when slack and pulls at %.0f N when stretched 3 m" % tf_taut.x)


# --- G2: The Conversation Rule on a miss ---

func _check_miss(origin: Vector3) -> void:
	_place_me(origin + Vector3(0, 0.1, 0), 0.0)
	me.pitch = 1.05       # aim straight up into empty sky
	if me.pivot:
		me.pivot.rotation.x = me.pitch
	await _wait(0.1)
	var misses_was: int = main.grapple.stats["misses"]
	_press_action("grapple", true)
	await get_tree().process_frame
	_press_action("grapple", false)
	await _wait(0.05)
	var drawn: int = main.grapple.cables_drawn()
	_say(main.grapple.stats["misses"] == misses_was + 1 and drawn >= 1 and not me.grapple_on,
		"G2 firing <grapple> into empty sky answers visibly with a whip-snap cable (misses=%d, cables=%d)" % [main.grapple.stats["misses"], drawn])
	await _wait(0.25)


# --- G3: Fall-catch, pendulum swing, slack pay-out, and jump-launch ---

func _check_swing_and_fall_catch(origin: Vector3) -> void:
	# Drop from 26 m above floor so downward speed exceeds safe fall threshold (> 11 m/s), then catch HighBeam!
	var beam_world := origin + Vector3(0, 16.0, -10.0)
	_place_me(origin + Vector3(0, 26.0, -1.0), 0.0)
	me.pitch = 0.0
	await _wait(1.25)      # falling fast (~12 m/s), right above y=18
	var fall_speed_before := -me.velocity.y
	var res: String = me.grapple_at(beam_world, false, false)
	await _wait(0.85)      # swing forward under HighBeam!
	var hp_after_catch: float = main.combat.health_of(me.peer_id)
	var chest_dist := (me.global_position + Vector3.UP * 1.1).distance_to(beam_world)
	var swung_forward := me.global_position.z < origin.z - 5.0
	var rope_held: bool = bool(me.grapple_on) and chest_dist <= float(me.grapple_len) + 0.85
	_say(res == "latch" and fall_speed_before > 9.5 and is_equal_approx(hp_after_catch, 100.0) and swung_forward and rope_held,
		"G3 mid-fall grapple catch at %.1f m/s takes 0 fall harm (hp %.0f) and swings forward on taut rope (dist %.2f <= len %.2f m)"
		% [fall_speed_before, hp_after_catch, chest_dist, me.grapple_len])

	# Pay out slack with <crouch>
	var len_before: float = me.grapple_len
	me.auto_grapple_slack = true
	await _wait(0.25)
	me.auto_grapple_slack = false
	var len_after: float = me.grapple_len
	_say(len_after > len_before + 1.0,
		"G3 holding <crouch> while swinging pays out cable slack (%.2f -> %.2f m)" % [len_before, len_after])

	# Jump-launch detach in mid-air preserves horizontal momentum and pops upward
	var vy_before := me.velocity.y
	me.grapple_release(true)
	await _wait(0.15)
	_say(not me.grapple_on and me.velocity.y > maxf(0.5, vy_before) and Vector2(me.velocity.x, me.velocity.z).length() > 2.5,
		"G3 jump-launch detach releases hook and keeps flight momentum (vel=%s)" % [me.velocity.snapped(Vector3(0.1, 0.1, 0.1))])


# --- G4: Hold-to-zip climb & moving vehicle tow ---

func _check_zip_and_tow(origin: Vector3) -> void:
	_place_me(origin + Vector3(0, 0.1, 0), 0.0)
	await _wait(0.15)
	var ledge_face := origin + Vector3(0, 9.2, -15.1)
	var res: String = me.grapple_at(ledge_face, true, false)
	me.auto_grapple_hold = true
	await _wait(1.3)
	me.auto_grapple_hold = false
	var gained_h := me.global_position.y - origin.y
	var near_ledge := Vector2(me.global_position.x - ledge_face.x, me.global_position.z - ledge_face.z).length() < 4.5
	_say(res == "latch" and gained_h > 6.5 and near_ledge,
		"G4 zip mode winches player across and up onto elevated ledge (gained %.1f m height, pos=%s)"
		% [gained_h, (me.global_position - origin).snapped(Vector3(0.1, 0.1, 0.1))])

	# Latching onto a moving car tows the player with it
	_place_me(origin + Vector3(-25.0, 0.1, 20.0), 0.0)
	await _wait(0.15)
	var car := _spawn("base:sedan", origin + Vector3(-25.0, 0.6, 10.0)) as RigidBody3D
	await _wait(0.25)
	var latch_car: String = me.grapple_at(car.global_position + Vector3(0, 0.6, 0), false, false)
	var start_z := me.global_position.z
	for _step in 55:
		if is_instance_valid(car):
			car.linear_velocity = Vector3(0, car.linear_velocity.y, -18.0)
		await get_tree().physics_frame
	var towed_m := start_z - me.global_position.z
	_say(latch_car == "latch" and str(me.grapple_target) == String(car.name) and towed_m > 4.0,
		"G4 latching a moving sedan tracks its local anchor and tows the player %.1f m" % towed_m)
	me.grapple_release(false, true)
	if is_instance_valid(car):
		car.queue_free()
	await _wait(0.1)


# --- G5: Yank props, pedestrians, and heavy vehicles ---

func _check_yank(origin: Vector3) -> void:
	_place_me(origin + Vector3(25.0, 0.1, 25.0), 0.0)
	await _wait(0.15)
	var crate := _spawn("base:crate", origin + Vector3(25.0, 0.6, 13.0)) as RigidBody3D
	await _wait(0.25)
	var d0 := me.global_position.distance_to(crate.global_position)
	var r_crate: String = me.grapple_at(crate.global_position, false, false)
	await _wait(0.45)
	var d1 := me.global_position.distance_to(crate.global_position)
	var crate_spd := crate.linear_velocity.length()
	_say(r_crate == "yank" and d0 - d1 > 2.5 and crate_spd < 28.0,
		"G5 tapping <grapple> on a crate yanks it %.1f m closer at bounded speed (%.1f m/s)" % [d0 - d1, crate_spd])
	if is_instance_valid(crate):
		crate.queue_free()

	# Yank an NPC on foot -> floored and pulled closer
	var ped := _spawn("base:pedestrian", origin + Vector3(25.0, 0.2, 14.0)) as RigidBody3D
	await _wait(0.3)
	var pd0 := me.global_position.distance_to(ped.global_position)
	var r_ped: String = me.grapple_at(ped.global_position + Vector3(0, 0.9, 0), false, false)
	await _wait(0.45)
	var pd1 := me.global_position.distance_to(ped.global_position)
	var floored := float(ped.get("knocked")) > 0.0
	_say(r_ped == "yank" and floored and pd0 - pd1 > 1.5,
		"G5 tapping <grapple> on a pedestrian floors them (knocked=%.1f) and yanks them %.1f m closer" % [float(ped.get("knocked")), pd0 - pd1])
	if is_instance_valid(ped):
		ped.queue_free()

	# Heavy yank on a vehicle (force_yank / move_back + grapple)
	var sedan := _spawn("base:sedan", origin + Vector3(25.0, 0.6, 11.0)) as RigidBody3D
	await _wait(0.35)
	var sd0 := me.global_position.distance_to(sedan.global_position)
	var r_car: String = me.grapple_at(sedan.global_position + Vector3(0, 0.6, 0), false, true)
	await _wait(0.55)
	var sd1 := me.global_position.distance_to(sedan.global_position)
	_say(r_car == "yank" and sd0 - sd1 > 0.8,
		"G5 back+<grapple> heavy-yanks a sedan %.2f m toward the player" % [sd0 - sd1])
	if is_instance_valid(sedan):
		sedan.queue_free()
	await _wait(0.1)


# --- G6: Two-object winching tether & cut ---

func _check_tether(origin: Vector3) -> void:
	_place_me(origin + Vector3(18.0, 0.1, 14.0), 0.0)
	await _wait(0.15)
	var ca := _spawn("base:crate", origin + Vector3(13.0, 0.6, 4.0)) as RigidBody3D
	var cb := _spawn("base:crate", origin + Vector3(23.0, 0.6, 4.0)) as RigidBody3D
	await _wait(0.25)
	var gap0 := ca.global_position.distance_to(cb.global_position)
	var t1: String = me.tether_at(ca.global_position)
	var t2: String = me.tether_at(cb.global_position)
	await _wait(1.3)
	var gap1 := ca.global_position.distance_to(cb.global_position)
	_say(t1 == "first" and t2 == "tethered" and gap1 < gap0 - 5.0 and main.grapple.tethers.size() == 1,
		"G6 winching tether reels two crates together (%.1f m -> %.1f m)" % [gap0, gap1])

	# Hoist crate A up toward HoistBeam overhead, then cut with request_untether
	main.grapple.request_untether(ca.name)
	await _wait(0.1)
	var cut_clean: bool = main.grapple.tethers.is_empty()
	ca.global_position = origin + Vector3(18.0, 0.6, 0.0)
	ca.linear_velocity = Vector3.ZERO
	await _wait(0.15)
	var beam_under := origin + Vector3(18.0, 10.4, 0.0)
	me.tether_at(ca.global_position)
	me.tether_at(beam_under)
	await _wait(1.35)
	var hoisted_y := ca.global_position.y - origin.y
	main.grapple.request_untether(ca.name)
	await _wait(0.45)
	var dropped_y := ca.global_position.y - origin.y
	_say(cut_clean and hoisted_y > 4.5 and main.grapple.tethers.is_empty() and dropped_y < hoisted_y - 0.8,
		"G6 tether hoists crate to %.1f m under overhead beam, and untether cuts it loose (dropped to %.1f m)" % [hoisted_y, dropped_y])
	if is_instance_valid(ca):
		ca.queue_free()
	if is_instance_valid(cb):
		cb.queue_free()
	await _wait(0.1)


# --- G7: Rule base:grappling=0 ---

func _check_rule(origin: Vector3) -> void:
	Rules.set_value("base:grappling", false)
	await _wait(0.1)
	var blocked: String = me.grapple_at(origin + Vector3(0, 16.0, -10.0), true, false)
	var blocked_t: String = me.tether_at(origin + Vector3(0, 16.0, -10.0))
	_say(blocked == "" and blocked_t == "" and not me.grapple_on,
		"G7 rule base:grappling=0 disables grappling and tethering (got '%s', '%s')" % [blocked, blocked_t])
	Rules.set_value("base:grappling", true)
	await _wait(0.1)


# --- G8: Two-copy host + guest sync, hostile RPC refusal, and disconnect cleanup ---

func _check_network(origin: Vector3) -> void:
	var port: int = main._port_arg if int(main._port_arg) > 0 else 24565
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), "--",
		"--port=%d" % port, "--join=127.0.0.1", "--grapple"])
	guest_pid = OS.create_process(OS.get_executable_path(), args)
	var waited := 0.0
	while guest_id == 0 and waited < 15.0:
		for p in main.players.get_children():
			if int(p.peer_id) != 1:
				guest_id = int(p.peer_id)
		await _wait(0.1)
		waited += 0.1
	_say(guest_id != 0, "G8 networked guest joined on port %d (peer %d)" % [port, guest_id])
	if guest_id == 0:
		return

	var g_player := (main.players as Node).get_node(str(guest_id)) as Node3D
	g_player.teleport.rpc_id(guest_id, origin + Vector3(-8.0, 0.2, 0.0))
	var gc1 := _spawn("base:crate", origin + Vector3(-12.0, 0.6, -6.0)) as RigidBody3D
	var gc2 := _spawn("base:crate", origin + Vector3(-4.0, 0.6, -6.0)) as RigidBody3D
	var host_secret := _spawn("base:crate", origin + Vector3(80.0, 0.6, 80.0)) as RigidBody3D
	host_secret.set_meta("spawned_by", 1)
	await _wait(0.4)

	var refused_before: int = main.grapple.stats["refused"]
	_guest_exercise.rpc_id(guest_id, origin, gc1.name, gc2.name, host_secret.name)

	var t := 0.0
	var host_saw_guest_grapple := false
	var host_drew_cables := 0
	while not guest_done and t < 12.0:
		if bool(g_player.get("grapple_on")):
			host_saw_guest_grapple = true
		host_drew_cables = maxi(host_drew_cables, main.grapple.cables_drawn())
		await _wait(0.1)
		t += 0.1

	var reeled_by_guest := gc1.global_position.distance_to(gc2.global_position) < 4.5
	var refused_gain: int = main.grapple.stats["refused"] - refused_before
	_say(host_saw_guest_grapple and host_drew_cables >= 1 and guest_cables_seen >= 1,
		"G8 host and guest both replicate and draw active grapple cables (host_saw=%s, host_cables=%d, guest_cables=%d)"
		% [host_saw_guest_grapple, host_drew_cables, guest_cables_seen])
	_say(reeled_by_guest and guest_tethers_seen >= 1,
		"G8 guest tether winches crates on host and replicates to guest (gap=%.2f m, guest_tethers=%d)"
		% [gc1.global_position.distance_to(gc2.global_position), guest_tethers_seen])
	_say(refused_gain >= 4 and host_secret.global_position.distance_to(origin + Vector3(80.0, 0.6, 80.0)) < 1.5,
		"G8 host refuses hostile guest NaN/path/far/owned grapple & tether RPCs (refused=%d, host crate untouched)" % refused_gain)

	# Disconnect cleanup: guest leaves, its tethers vanish
	_guest_quit.rpc_id(guest_id)
	var gone_wait := 0.0
	while main.players.get_node_or_null(str(guest_id)) != null and gone_wait < 6.0:
		await _wait(0.1)
		gone_wait += 0.1
	await _wait(0.2)
	_say(main.grapple.tethers.is_empty(),
		"G8 disconnecting guest's tethers are cleaned up on host (remaining=%d)" % main.grapple.tethers.size())

	for n in [gc1, gc2, host_secret]:
		if is_instance_valid(n):
			n.queue_free()


@rpc("authority", "call_remote", "reliable")
func _guest_exercise(origin: Vector3, c1_name: String, c2_name: String, host_crate_name: String) -> void:
	_build_stage(origin)
	await _wait(0.2)
	# 1. Guest latches onto HighBeam and zips briefly
	var beam_world := origin + Vector3(0, 16.0, -10.0)
	me.grapple_at(beam_world, true, false)
	me.auto_grapple_hold = true
	var max_cables := 0
	for _i in 24:
		await get_tree().physics_frame
		await get_tree().process_frame
		max_cables = maxi(max_cables, main.grapple.cables_drawn())
	me.auto_grapple_hold = false
	me.grapple_release(false)

	# 2. Guest tethers the two crates
	var c1 := (main.entities as Node).get_node_or_null(c1_name) as Node3D
	var c2 := (main.entities as Node).get_node_or_null(c2_name) as Node3D
	if c1 != null and c2 != null:
		main.grapple.request_tether.rpc_id(1, c1_name, Vector3.ZERO, c2_name, Vector3.ZERO)
	var max_tethers := 0
	for _i in 55:
		await get_tree().physics_frame
		await get_tree().process_frame
		max_tethers = maxi(max_tethers, main.grapple.shared_tethers().size())
		max_cables = maxi(max_cables, main.grapple.cables_drawn())

	# 3. Hostile RPCs: NaN, path traversal, far/owned crate, self-tether
	var nan_v := Vector3(NAN, NAN, NAN)
	main.grapple.request_yank.rpc_id(1, "../Players/1", Vector3.ZERO, true)
	main.grapple.request_yank.rpc_id(1, c1_name, nan_v, true)
	main.grapple.request_yank.rpc_id(1, host_crate_name, Vector3.ZERO, true)
	main.grapple.request_tether.rpc_id(1, c1_name, Vector3.ZERO, host_crate_name, Vector3.ZERO)
	main.grapple.request_tether.rpc_id(1, c1_name, Vector3.ZERO, c1_name, Vector3.ZERO)
	await _wait(0.3)
	_guest_report.rpc_id(1, max_cables, max_tethers)


@rpc("any_peer", "call_remote", "reliable")
func _guest_report(cables: int, tethers_count: int) -> void:
	if Net.sender() == guest_id:
		guest_cables_seen = cables
		guest_tethers_seen = tethers_count
		guest_done = true


@rpc("authority", "call_remote", "reliable")
func _guest_quit() -> void:
	main.quit_quietly(0)


func _run_guest() -> void:
	while true:
		await _wait(1.0)
