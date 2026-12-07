extends Node
## Check: the quarry's machines (P55; core/blocks/quarry_drive.gd, "QuarryDrive" in
## mods/base/blocks/quarry_crusher.tscn, quarry_crane.tscn and quarry_bench.tscn, the lever
## "QuarryLever" in the crusher's, the hours in mods/base/hours/works.json, the clock and the
## record in core/sluice.gd). One command, on the game's own map:
##     -- --host --quarrydrive [--port=N] [--quarrydrive-break=link|clock]
## The host starts one guest itself and stops it. The PC's models may not have the parts yet, so
## on each machine the check puts bare ones by the drives, named as the PC's will be
## (`quarry_flywheel`, `quarry_jaw`, a box `quarry_belt_001` by the crusher's; `quarry_jib`,
## `quarry_hook` by the crane's), and leaves `quarry_roller` to whatever the models hold.
##   Q1  the crusher's and the crane's squares are built: the crusher's, the crane's and the
##       bench's drives stand, the lever stands, the drives find the check's parts by name,
##       and each block's sounds are the ones its drive names.
##   Q2  the hour set to 03:00 (outside "quarry" [7, 17]): the host writes a record by the hours
##       within 1 s, the flywheel comes to rest within 25 s, and no drive's sound is playing.
##   Q3  the hour set to 10:00: 7 s on, the flywheel turns above half its full speed, the jib and
##       the hook have moved from their rest, and the crusher's, belt's and winch's sounds play.
##   Q4  the host's player throws the lever off at 10:00: the flywheel at rest within 25 s, the
##       host told the lever's own words; thrown on again, above half speed 7 s on.
##   Q5  the rule base:town_hours off at 03:00: the machines run (the hours read as any hour).
##   Q6  the guest's flywheel and jib, turning steadily, stand where the host's do at the same
##       instant (the same machine's wall clock, read by both): the jib within 10 degrees, the
##       flywheel (540 degrees a second) within 0.056 s of its turning, the mill check's 10
##       degrees of a 30 rpm shaft (Iteration 316), printed in those degrees.
##   (Q3's jib is judged by its travel, read every half second: two readings 7 s apart stood
##    either side of a swing's end in the first run, 0.3 degrees apart.)
##   Q7  the hour set to 18:00 by the host: 3 s into the coast down, the same.
## Ends QUARRYDRIVE: PASS or FAIL. --quarrydrive-break=link (the drives follow neither the lever
## nor the hours): Q2 and Q4 must FAIL. --quarrydrive-break=clock (each machine by its own
## clock): Q6 and Q7 must FAIL, unless the two clocks happen to stand within 10 degrees apart.

const CRUSHER_CELL := Vector2i(74, 53)
const CRANE_CELL := Vector2i(77, 53)
const ID := "quarry"
const CHECKS := 7
const TIME_RULE := "base:time_of_day"
const HOURS_RULE := "base:town_hours"

var main: Node
var failed := 0
var checks := 0
var said: Dictionary = {}
var pids: Array = []


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		await _guest()
		return
	get_tree().create_timer(330.0).timeout.connect(func():
		_check(false, "the check finished in 330 s")
		_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value(TIME_RULE, 13.0)
	Rules.set_value(HOURS_RULE, 1)
	var city = main.city
	city.extra_anchors = [city.origin(CRUSHER_CELL), city.origin(CRANE_CELL)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	await _until(func(): return _crusher() != null and _crane() != null and not main.sluice.levers(ID).is_empty(), 120.0)
	var cr: Node3D = _crusher()
	var crane: Node3D = _crane()
	if cr == null or crane == null:
		for i in CHECKS:
			_check(false, "the quarry's drives stand (crusher %s, crane %s in 120 s)" % [cr != null, crane != null])
		_end()
		return
	_add_parts(cr, crane)
	await _wait(1.2)
	var found: Array = cr.parts.keys() + crane.parts.keys()
	found.sort()
	var drives: Array = main.sluice.drives_of(ID)
	var sounds_ok: bool = cr.crusher != null and cr.belt != null and cr.winch == null and crane.winch != null and crane.crusher == null and crane.belt == null \
		and cr.crusher.bus == &"Foley" and crane.winch.bus == &"Foley" and cr.crusher.stream != null and crane.winch.stream != null
	_check(found.has("quarry_flywheel") and found.has("quarry_jaw") and found.has("quarry_belt") and found.has("quarry_jib") and found.has("quarry_hook") and drives.size() >= 3 and sounds_ok,
		"Q1 the squares built in %.1f s; %d drives of id quarry (3 wanted: crusher, crane, bench); parts found %s; sounds as named (crusher: rumble and belt; crane: winch; on Foley) %s" % [
			(Time.get_ticks_msec() - began) / 1000.0, drives.size(), found, sounds_ok])
	var full: float = float(cr.flywheel_rpm) / 60.0 * TAU

	# Q2: 03:00, out of hours.
	var flips0: int = main.sluice.hour_flips
	Rules.set_value(TIME_RULE, 3.0)
	await _wait(1.0)
	var rec_off: bool = _record_open() == false and int(main.sluice.hour_flips) > flips0
	var rest2 := await _rest_within(cr, 25.0)
	var playing2 := _any_playing([cr, crane])
	_check(rec_off and rest2 >= 0.0 and not playing2,
		"Q2 the hour 03:00: the record says off within 1 s %s (hour flips %d to %d); the flywheel at rest after %.1f s (25 allowed, -1 never); any sound playing %s" % [
			rec_off, flips0, main.sluice.hour_flips, rest2, playing2])

	# Q3: 10:00, in hours.
	var jib_at := func() -> float: return _node_angle(crane.parts["quarry_jib"][0], Vector3.UP) if crane.parts.has("quarry_jib") else 0.0
	var jib_was: float = jib_at.call()
	var swung := 0.0                    # (the jib's travel, summed every half second: two readings alone may stand either side of a swing's end)
	Rules.set_value(TIME_RULE, 10.0)
	for i in 14:
		await _wait(0.5)
		var j: float = jib_at.call()
		swung += absf(angle_difference(jib_was, j))
		jib_was = j
	var sp3 := await _speed(cr)
	var hook := _offset(crane, "quarry_hook")
	var all3: bool = cr.crusher.playing and cr.belt.playing and crane.winch.playing
	_check(sp3 > 0.5 * full and rad_to_deg(swung) > 2.0 and hook > 0.01 and all3,
		"Q3 the hour 10:00: 7 s on the flywheel turns %.2f rad/s (full %.2f, half wanted); the jib travelled %.1f degrees in the 7 s (2 wanted), the hook down %.2f m; rumble, belt and winch playing %s" % [
			sp3, full, rad_to_deg(swung), hook, all3])

	# Q4: the lever.
	var lever: Node3D = main.sluice.levers(ID)[0]
	var me: Node3D = main.local_player()
	me.teleport(lever.global_position + lever.global_basis.x.normalized() * 1.0 + Vector3(0, 0.1, 0))
	await _wait(2.0)
	main.sluice.press(ID)
	await _wait(0.5)
	var told: String = str(main.sluice.last_answer.get(multiplayer.get_unique_id(), "?"))
	var rest4 := await _rest_within(cr, 25.0)
	var off4: bool = not main.sluice.running(ID)
	await _wait(1.1)
	main.sluice.press(ID)
	await _wait(7.0)
	var sp4 := await _speed(cr)
	_check(off4 and told == "" and rest4 >= 0.0 and main.sluice.running(ID) and sp4 > 0.5 * full,
		"Q4 the lever off at 10:00 (ruling '%s'): at rest after %.1f s (25 allowed); on again: 7 s on %.2f rad/s (half of %.2f wanted)" % [told, rest4, sp4, full])

	# Q5: the rule off at 03:00.
	Rules.set_value(HOURS_RULE, 0)
	Rules.set_value(TIME_RULE, 3.0)
	await _wait(2.0)
	var sp5 := await _speed(cr)
	var rec5 = _record_open()
	_check(rec5 != false and sp5 > 0.5 * full,
		"Q5 the rule base:town_hours off at 03:00: the record says on %s, the flywheel %.2f rad/s (half of %.2f wanted)" % [rec5, sp5, full])
	Rules.set_value(HOURS_RULE, 1)
	Rules.set_value(TIME_RULE, 10.0)
	await _wait(1.0)

	# Q6 and Q7: the guest.
	var a := await _start_guest()
	if a == 0:
		for i in CHECKS - checks:
			_check(false, "a guest joined (none in 120 s)")
		_end()
		return
	var a_body: Node3D = main.players.get_node_or_null(str(a))
	a_body.teleport.rpc_id(a, lever.global_position + lever.global_basis.z.normalized() * 4.0 + Vector3(0, 0.5, 0))
	var r: Dictionary = await _ask(a, "ready", 100.0)
	print("QUARRYDRIVE guest ready: %s" % [r])
	var worst := await _compare(a, cr, crane, 5)
	_check(worst <= 10.0, "Q6 turning steadily, the guest's flywheel and jib stand within %.1f degrees of the host's at the same instant (worst of 5 each; 10 allowed; the guest's clock known %s)" % [worst, r.get("clock", "?")])

	Rules.set_value(TIME_RULE, 18.0)
	await _wait(3.0)
	var sp7 := await _speed(cr)
	worst = await _compare(a, cr, crane, 3)
	_check(worst <= 10.0 and sp7 > 0.0 and sp7 < full * 0.95,
		"Q7 the hour 18:00, 3 s into the coast down (the host's flywheel at %.2f rad/s of %.2f), the guest's within %.1f degrees of the host's (worst of 3 each; 10 allowed)" % [sp7, full, worst])
	_end()


## The record's open (true, false), or null with none.
func _record_open() -> Variant:
	var rec = (Net.shared.get("sluice_drive", {}) as Dictionary).get(ID)
	return bool(rec[0]) if rec is Array else null


func _rest_within(drive: Node3D, limit: float) -> float:
	var t0 := Time.get_ticks_msec()
	while (Time.get_ticks_msec() - t0) / 1000.0 < limit:
		var sp := await _speed(drive)
		if sp >= 0.0 and sp < 0.001:
			return (Time.get_ticks_msec() - t0) / 1000.0
	return -1.0


func _any_playing(list: Array) -> bool:
	for d in list:
		for p in [d.crusher, d.belt, d.winch]:
			if p != null and p.playing:
				return true
	return false


## The host's flywheel and jib at the guest's wall-clock instant, against the guest's: the worst gap, degrees.
func _compare(peer: int, cr: Node3D, crane: Node3D, times: int) -> float:
	var worst := -1.0
	for i in times:
		var r: Dictionary = await _ask(peer, "angle", 5.0)
		if not r.has("fly") or not r.has("jib"):
			return INF
		var ago := Time.get_unix_time_from_system() - float(r["unix"])
		var st: Dictionary = main.sluice.drive_at(ID, main.sluice.drive_params(ID), main.sluice.clock() - ago)
		var run := float(st["run"])
		var fly := fposmod(run * float(cr.flywheel_rpm) / 60.0 * TAU, TAU)
		var jib := fposmod(deg_to_rad(float(crane.jib_swing)) * sin(run * TAU / float(crane.jib_period)), TAU)
		# The flywheel turns 540 degrees a second, so its gap is read as time: seconds of its turning at
		# full speed, then as the degrees a 30 rpm shaft would turn in that time (the mill check's
		# measure, 10 allowed = 0.056 s). The jib's gap is in its own degrees.
		var fly_gap := rad_to_deg(absf(angle_difference(fly, float(r["fly"])))) / (float(cr.flywheel_rpm) * 6.0) * 180.0
		var jib_gap := rad_to_deg(absf(angle_difference(jib, float(r["jib"]))))
		var gap := maxf(fly_gap, jib_gap)
		print("QUARRYDRIVE compare %d: flywheel host %.1f guest %.1f (%.0f ms of its turning), jib host %.1f guest %.1f (%.3f s ago), gap %.1f" % [
			i, rad_to_deg(fly), rad_to_deg(float(r["fly"])), fly_gap / 0.18, rad_to_deg(jib), rad_to_deg(float(r["jib"])), ago, gap])
		worst = maxf(worst, gap)
		await _wait(0.3)
	return worst


func _start_guest() -> int:
	var had: Array = main.players.get_children().map(func(p): return int(p.peer_id))
	var port := Net.PORT
	var extra: Array = []
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
		elif arg.begins_with("--quarrydrive-break="):
			extra.append(arg)
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), "--"])
	args.append_array(["--join=127.0.0.1", "--port=%d" % port, "--quarrydrive", "--bake-dir=quarrydrive_%d" % port])
	args.append_array(extra)
	var pid := OS.create_process(OS.get_executable_path(), args)
	print("QUARRYDRIVE guest started (process %d)" % pid)
	if pid > 0:
		pids.append(pid)
	var found := 0
	var t := 0.0
	while found == 0 and t < 120.0:
		for p in main.players.get_children():
			if not int(p.peer_id) in had:
				found = int(p.peer_id)
		await _wait(0.25)
		t += 0.25
	print("QUARRYDRIVE guest is peer %d after %.1f s" % [found, t])
	return found


func _ask(peer: int, step: String, limit: float) -> Dictionary:
	var key := "%d:%s" % [peer, step]
	said.erase(key)
	guest_step.rpc_id(peer, step)
	await _until(func(): return said.has(key), limit)
	if not said.has(key):
		print("QUARRYDRIVE no report from %d for '%s' in %.0f s" % [peer, step, limit])
	return said.get(key, {})


@rpc("authority", "call_remote", "reliable")
func guest_step(step: String) -> void:
	var r := {}
	match step:
		"ready":
			await _until(func(): return _crusher() != null and _crane() != null, 95.0)
			if _crusher() != null and _crane() != null:
				_add_parts(_crusher(), _crane())
				await _until(func(): return main.trains.clock_known() and _crusher().parts.has("quarry_flywheel") and _crane().parts.has("quarry_jib"), 30.0)
				await _wait(1.0)
				r = {"parts": _crusher().parts.keys() + _crane().parts.keys(), "clock": main.trains.clock_known(), "rtt": main.trains.clock_rtt}
		"angle":
			var cr := _crusher()
			var crane := _crane()
			if cr != null and crane != null and cr.parts.has("quarry_flywheel") and crane.parts.has("quarry_jib"):
				await get_tree().process_frame
				r = {"fly": _node_angle(cr.parts["quarry_flywheel"][0], Vector3.RIGHT), "jib": _node_angle(crane.parts["quarry_jib"][0], Vector3.UP),
					"unix": Time.get_unix_time_from_system()}
	guest_says.rpc_id(1, step, r)


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		said["%d:%s" % [multiplayer.get_remote_sender_id(), step]] = report


func _guest() -> void:
	get_tree().create_timer(330.0).timeout.connect(func(): get_tree().quit())
	while true:
		await _wait(0.5)
		if main.in_game and (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
	get_tree().quit()


# --- both ---

## The drive standing in a block of this kind (the crusher's has a crusher sound named, the crane's a winch).
func _crusher() -> Node3D:
	return _drive_with("crusher_sound")


func _crane() -> Node3D:
	return _drive_with("winch_sound")


func _drive_with(prop: String) -> Node3D:
	for n in get_tree().get_nodes_in_group("quarry_drives"):
		if is_instance_valid(n) and n.is_inside_tree() and str(n.id) == ID and str(n.get(prop)) != "":
			return n
	return null


## Bare parts by the drives, named as the PC's models will name them.
func _add_parts(cr: Node3D, crane: Node3D) -> void:
	var fly := Node3D.new()
	fly.name = "quarry_flywheel"
	var jaw := Node3D.new()
	jaw.name = "quarry_jaw"
	var belt := MeshInstance3D.new()
	belt.name = "quarry_belt_001"            # (a copy's number, as Blender gives one)
	var box := BoxMesh.new()
	box.size = Vector3(0.8, 0.1, 4.0)
	box.material = StandardMaterial3D.new()
	belt.mesh = box
	for n: Node3D in [fly, jaw, belt]:
		cr.get_parent().add_child(n)
		n.global_position = cr.to_global(Vector3(0, 6, 0))
		n.add_to_group("drive_parts")       # (as core/block_scene.gd does for a model's nodes named quarry_*)
	var jib := Node3D.new()
	jib.name = "quarry_jib"
	var hook := Node3D.new()
	hook.name = "quarry_hook"
	for n: Node3D in [jib, hook]:
		crane.get_parent().add_child(n)
		n.global_position = crane.to_global(Vector3(0, 8, 0))
		n.add_to_group("drive_parts")
	cr.find_parts()
	crane.find_parts()


## How far the flywheel turns in 0.1 s, as rad/s, read from its node.
func _speed(drive: Node3D) -> float:
	var list: Array = drive.parts.get("quarry_flywheel", [])
	if list.is_empty():
		return -1.0
	var n: Node3D = list[0]
	var a0 := _node_angle(n, Vector3.RIGHT)
	var t0 := Time.get_ticks_usec()
	await _wait(0.1)
	return absf(angle_difference(a0, _node_angle(n, Vector3.RIGHT))) / maxf(0.001, (Time.get_ticks_usec() - t0) / 1000000.0)


## A part's angle about its axis from where it stood at first (the drive keeps that, drive_rest).
func _node_angle(n: Node3D, axis: Vector3) -> float:
	var rest: Transform3D = n.get_meta("drive_rest", n.transform)
	var rel: Basis = rest.basis.inverse() * n.basis
	var q := rel.get_rotation_quaternion()
	var a := q.get_angle()
	if q.get_axis().dot(axis.normalized()) < 0.0:
		a = -a
	return fposmod(a, TAU)


func _offset(drive: Node3D, key: String) -> float:
	var list: Array = drive.parts.get(key, [])
	if list.is_empty():
		return -1.0
	var n: Node3D = list[0]
	var rest: Transform3D = n.get_meta("drive_rest", n.transform)
	return n.position.distance_to(rest.origin)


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
	print("CHECK ", "ok" if ok else "FAIL", ": quarrydrive, ", what)


var _ended := false

func _end() -> void:
	if _ended:
		return
	_ended = true
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: quarrydrive, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("QUARRYDRIVE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	for pid in pids:
		OS.kill(pid)
	get_tree().quit(1 if failed else 0)
