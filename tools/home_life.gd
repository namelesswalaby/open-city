extends Node
## Check: homes on the map, played end to end (pool P31; Windows 102 put three cottages and the
## houseboat on the region map). One command, the host alone starts its guest:
##     godot --headless --path . -- --host --homelife --map=base:region --port=N [--homelife-break=night]
## The host's own body is the player, driven by the use key as a player would (hold at the door to
## take, tap to lock, press at the bed); the guest it starts (the same program and folder, joined on
## its port, a secret of its own) watches from its own machine and reports. For each home of the
## map's "homes", in the file's order:
##   L1 the player walks the last 16 m to its door with its own move_and_slide (the houseboat: put on
##      its deck at the door, a finding: there is no scripted swim) and stands within the door's reach;
##      the guest sees it there (its copy of the body within 1.5 m of the host's)
##   L2 it holds Use at the door: the home is its (the host's state), the home it held before is free
##      again (one each, rule base:homes_each), and the guest is told the same
##   L3 it taps Use: the door locks, on the host and on the guest
##   L4 it walks in through its own locked door: inside, as the host and the guest see it
##   L5 the guest, a stranger, walks at the locked door on its own machine: it stops outside, and the
##      host sees it outside
##   L6 it presses Use at the bed; the guest lies down in another home's bed (rule base:beds is
##      "everyone": with a guest in the game one sleeper changes nothing); the guest saw the player in
##      bed; the night passes: the day's number one more and the hour the bed's wake, on both machines
##   L7 it walks out through the door: outside, near the door's way out, on both machines
## Ends HOMELIFE: PASS or FAIL (n). --homelife-break=night (host): the bed's jump adds no day
## (core/home_bed.gd no_count): every L6 must FAIL.

const BedMark := preload("res://core/homes/bed.gd")
const LIMIT := 600.0
const PER_HOME := 7
const WALK := 4.0

var main: Node
var homes: Node
var me: CharacterBody3D
var failed := 0
var checks := 0
var want := 0
var pids: Array = []
var said: Dictionary = {}
var guest := 0
var g_body: Node3D
var findings: Array = []


func _physics_process(_delta: float) -> void:
	if main != null and multiplayer.multiplayer_peer != null and multiplayer.is_server():
		main.combat._fall_of.clear()           # (the check's teleports are not falls)


func run(m: Node) -> void:
	main = m
	homes = main.homes
	if not multiplayer.is_server():
		await _guest()
		return
	get_tree().create_timer(LIMIT).timeout.connect(func():
		_check(false, "the check finished in %.0f s" % LIMIT)
		_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:respawn_on_click", false)
	if "--homelife-break=night" in OS.get_cmdline_user_args():
		main.home_bed.no_count = true
	me = main.local_player()
	var entries: Array = main.map.get("homes", [])
	var ids: Array = entries.map(func(e): return str(e.get("id", "")))
	want = PER_HOME * ids.size() + 1
	_check(ids.size() >= 4 and ids.all(func(i): return homes.places.has(i) or homes.moving.has(i)),
		"the map lists %d homes, all stood: %s" % [ids.size(), ids])
	# L0: a body standing on the floor is inside with room to spare: the point 0.1 m under each home's
	# wake point (which stands on its floor) is in its Inside box. (Both homes' boxes began exactly at
	# their floors: the houseboat's owner, on its deck, was inside on the host and outside on the guest.)
	if homes.moving.size() > 0:
		await _until(func(): return homes.moving.keys().all(func(i): return homes.places.has(i)), 20.0)
	var thin: Array = []
	for i in ids:
		if not homes.places.has(i):
			continue
		var wk: Node3D = homes.places[i]["wake"]
		if not homes.is_inside(i, wk.global_position - wk.global_basis.y.normalized() * 0.1):
			thin.append(i)
	_check(thin.is_empty(), "L0 0.1 m under every home's wake point is inside it (a body on the floor is inside with room): too thin %s" % [thin])
	want += 1
	print("HOMELIFE rules: homes each %s, beds %s, hour %.2f, day %d" % [Rules.get_value("base:homes_each", 1), Rules.get_value("base:beds", 2), float(Rules.get_value("base:time_of_day", 13.0)), int(Net.shared.get("day", 0))])
	guest = await _start_guest()
	if guest == 0:
		_check(false, "a guest joined (none in 120 s)")
		_end()
		return
	g_body = main.players.get_node_or_null(str(guest))
	var held := ""
	for i in ids.size():
		await _home(str(ids[i]), held, str(ids[(i + 1) % ids.size()]))
		held = str(ids[i])
	for f in findings:
		print("HOMELIFE finding: ", f)
	_end()


## One home played through. `held`: the home the player held before ("" for none); `other`: the
## home whose bed the guest sleeps in.
func _home(pid: String, held: String, other: String) -> void:
	var began := Time.get_ticks_msec()
	var t0 := checks
	if not homes.places.has(pid):                # (a moving home not yet stood: its hull comes in a moment)
		await _until(func(): return homes.places.has(pid), 20.0)
	if not homes.places.has(pid):
		for i in PER_HOME:
			_check(false, "%s L%d: the home is not in the game" % [pid, i + 1])
		return
	var p: Dictionary = homes.places[pid]
	var afloat := p.has("hull")
	var door: Node3D = p["door"]
	var spot := _door_spot(pid)
	var way := _inward(pid)
	# L1: walk to its door.
	var from := spot - way * 16.0
	var walked := 0.0
	if afloat:
		findings.append("%s: reached by swimming in the game; the check puts the player on its deck at the door (no scripted swim)" % pid)
		await _put(me, spot)
		await _hold_square(spot)
		await _put(me, _door_spot(pid))
	else:
		await _put(me, from)
		await _hold_square(spot)
		await _put(me, from)
		walked = await _walk_to(me, spot, 12.0)
	var reach := float((p["def"].get("door", {}) as Dictionary).get("reach", 3.0))
	var d_door := me.global_position.distance_to(door.global_position)
	g_body.teleport.rpc_id(guest, _door_spot(pid) + _side(pid) * 4.0)
	await _wait(1.5)
	var r: Dictionary = await _ask("look", {"pid": pid})
	var g_off := Vector3(r.get("host", [999, 999, 999])[0], r.get("host", [999, 999, 999])[1], r.get("host", [999, 999, 999])[2]).distance_to(me.global_position)
	_check(d_door <= reach and (afloat or walked >= 10.0) and g_off <= 1.5,
		"%s L1 the player walked %.1f m to the door and stands %.2f m from it (reach %.1f); the guest sees it %.2f m from where the host has it (1.5 allowed)" % [pid, walked, d_door, reach, g_off])
	# L2: hold Use: take it.
	await _press(float((p["def"].get("door", {}) as Dictionary).get("hold", 0.8)) + 0.4)
	await _until(func(): return homes.state_of(pid) == 1, 3.0)
	await _wait(1.0)
	r = await _ask("look", {"pid": pid, "held": held})
	var freed: bool = held == "" or homes.state_of(held) == homes.FREE
	_check(homes.state_of(pid) == 1 and freed and int(r.get("state", -9)) == 1 and (held == "" or int(r.get("held_state", -9)) == homes.FREE),
		"%s L2 held Use at the door: the host says it is player %d's (answer '%s'); the home held before (%s) free %s; the guest is told %s, the one before %s" % [
			pid, homes.state_of(pid), homes.last_answer.get(1, "?"), held if held != "" else "none", freed, r.get("state", "?"), r.get("held_state", "-")])
	if held != "":
		findings.append("%s: taking it gave up %s (one home each, base:homes_each 1): a player cannot keep two" % [pid, held])
	# L3: lock it: a tap of Use if taking it left it open (the door's setting is the player's, kept
	# in their record, so a new home starts as their last door was left).
	var was_locked: bool = homes.locked_on_host(pid)
	if not was_locked:
		await _put(me, _door_spot(pid))
		await _press(0.15)
		await _until(func(): return homes.locked_on_host(pid), 3.0)
	await _wait(1.0)
	r = await _ask("look", {"pid": pid})
	_check(homes.locked_on_host(pid) and bool(r.get("locked", false)),
		"%s L3 locked: locked as taken %s%s; locked on the host %s (answer '%s'), on the guest %s" % [pid, was_locked, "" if was_locked else ", so Use tapped", homes.locked_on_host(pid), homes.last_answer.get(1, "?"), r.get("locked", "?")])
	# L4: walk in through the locked door (the owner is let through).
	await _put(me, _door_spot(pid))
	await _walk_to(me, door.global_position + _inward(pid) * 1.5, 3.0)
	await _walk_to(me, (p["wake"] as Node3D).global_position, 3.0)     # (on to the wake point: inside, whatever the home's shape)
	var host_in: bool = homes.is_inside(pid, me.global_position)
	print("HOMELIFE %s the player after walking in stands at %s (the door at %s)" % [pid, me.global_position, door.global_position])
	if afloat:
		print("HOMELIFE %s on the host: the player in the hull's space %s, the hull at %s, aboard '%s'" % [pid,
			(p["hull"] as Node3D).global_transform.affine_inverse() * me.global_position, (p["hull"] as Node3D).global_position, me.get("aboard")])
	await _wait(1.0)
	r = await _ask("look", {"pid": pid})
	_check(host_in and bool(r.get("host_in", false)),
		"%s L4 walked in through its own locked door: inside on the host %s, as the guest sees it %s" % [pid, host_in, r.get("host_in", "?")])
	# L5: the guest walks at the locked door.
	r = await _ask("walk_in", {"pid": pid, "out": 1.0 if afloat else 3.0})     # (afloat: the deck is narrow, 3 m out is the river)
	await _wait(1.0)
	var g_in_host: bool = homes.is_inside(pid, g_body.global_position)
	_check(r.has("inside") and not bool(r.get("inside", true)) and float(r.get("moved", 0.0)) > 0.1 and not g_in_host,
		"%s L5 the guest walked at the locked door on its own machine: inside %s (moved %s m, %s m short of the doorway); the host sees it inside %s" % [
			pid, r.get("inside", "?"), r.get("moved", "?"), r.get("short", "?"), g_in_host])
	# L6: sleep.
	var day0 := int(Net.shared.get("day", 0))
	var slept0: int = main.home_bed.slept
	var bed: Dictionary = p["def"].get("bed", {})
	var wake := float(bed.get("wake", 7.0))
	# (walked there from the wake point, not put there: a body put somewhere on a moving hull can be
	# taken back to where it stood aboard)
	if not _route(pid).is_empty():           # (a home of many rooms, item 316: from inside its door along its Route)
		await _put(me, door.global_position + _inward(pid) * 1.2 + Vector3(0, -0.8, 0))
		for at in _route(pid):
			await _walk_to(me, at, 5.0)
	await _walk_to(me, _bed_spot(pid), 5.0)
	var d_bed := me.global_position.distance_to(_bed_spot(pid))
	await _press(0.15)
	await _until(func(): return main.home_bed.in_bed.has(1), 3.0)
	var host_bed: bool = main.home_bed.in_bed.has(1)
	print("HOMELIFE %s the player %.2f m from the bed (%.1f allowed), the bed's answer '%s'" % [pid, d_bed, main.home_bed.REACH, main.home_bed.last_answer.get(1, "?")])
	await _wait(0.6)
	var r_saw: Dictionary = await _ask("look", {"pid": pid})
	var lonely: bool = main.home_bed.slept == slept0            # (one sleeper of two: the night must not pass)
	var g_ok := false
	if homes.places.has(other):
		g_body.teleport.rpc_id(guest, _door_spot(other))       # (put at its door; it walks in to the bed itself)
		await _wait(1.5)
		print("HOMELIFE guest sleeps at %s: %s" % [other, await _ask("sleep_at", {"pid": other}, 35.0)])
		g_ok = await _until(func(): return main.home_bed.in_bed.has(guest) or main.home_bed.slept > slept0, 4.0)
	await _until(func(): return main.home_bed.slept > slept0, 6.0)
	await _wait(1.0)
	var day1 := int(Net.shared.get("day", 0))
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	r = await _ask("look", {"pid": pid})
	_check(host_bed and lonely and bool(r_saw.get("host_bed", false)) and g_ok and day1 == day0 + 1 and absf(hour - wake) < 0.01
			and int(r.get("day", -1)) == day1 and absf(float(r.get("hour", -1.0)) - wake) < 0.01,
		"%s L6 slept: the player in bed %s, alone it did not pass %s, the guest saw it in bed %s; the guest lay in %s's bed %s; day %d -> %d (one more wanted), hour %.2f (%.2f wanted); the guest has day %s, hour %s" % [
			pid, host_bed, lonely, r_saw.get("host_bed", "?"), other, g_ok, day0, day1, hour, wake, r.get("day", "?"), r.get("hour", "?")])
	# L7: walk out.
	await _put(me, door.global_position + _inward(pid) * 2.0 + Vector3(0, -0.8, 0))
	await _walk_to(me, _door_spot(pid) - _inward(pid) * 0.5, 4.0)
	var out: Vector3 = homes.out_of(pid)
	var host_out: bool = not homes.is_inside(pid, me.global_position)
	var d_out := me.global_position.distance_to(out)
	await _wait(1.0)
	r = await _ask("look", {"pid": pid})
	_check(host_out and d_out <= 3.0 and not bool(r.get("host_in", true)),
		"%s L7 walked out through the door: outside on the host %s, %.2f m from the door's way out (3 allowed); inside as the guest sees it %s" % [pid, host_out, d_out, r.get("host_in", "?")])
	print("HOMELIFE %s played in %.1f s, %d verdicts" % [pid, (Time.get_ticks_msec() - began) / 1000.0, checks - t0])


# --- the host's player ---

## Teleported, still, and a moment to land.
func _put(body: CharacterBody3D, at: Vector3) -> void:
	body.teleport(at)
	body.velocity = Vector3.ZERO
	await _wait(0.4)


## Waits for the square under a point to be live, so the land is there to walk on.
func _hold_square(at: Vector3) -> void:
	var k: Vector2i = main.city.cell_of(at)
	await _until(func(): return main.city.is_live(k), 30.0)
	await _wait(1.0)


## The local body walked towards a point as a player walks it: turned to face it and the forward
## key held (core/player.gd's own walking, steps and all), for at most `secs`. The metres it went.
func _walk_to(body: CharacterBody3D, at: Vector3, secs: float) -> float:
	var from := body.global_position
	Input.action_press("move_fwd")
	for i in int(Engine.physics_ticks_per_second * secs):
		var to := at - body.global_position
		to.y = 0.0
		if to.length() < 0.3:
			break
		body.rotation.y = atan2(-to.x, -to.z)
		await get_tree().physics_frame
	Input.action_release("move_fwd")
	for i in 10:
		await get_tree().physics_frame
	var moved := body.global_position - from
	moved.y = 0.0
	return moved.length()


func _press(secs: float) -> void:
	Input.action_press("use")
	await _wait(secs)
	Input.action_release("use")
	await _wait(0.4)


func _door_spot(pid: String) -> Vector3:
	var door: Node3D = homes.places[pid]["door"]
	return door.global_position + door.global_transform.basis * Vector3(0, -0.95, 1.0)


## Flat, from the door's outside towards its inside.
func _inward(pid: String) -> Vector3:
	var door: Node3D = homes.places[pid]["door"]
	var w: Vector3 = -door.global_basis.z
	w.y = 0.0
	return w.normalized()


func _side(pid: String) -> Vector3:
	return _inward(pid).cross(Vector3.UP).normalized()


## A home's Route (item 316: a house of many rooms and stairs), the points from just inside its door
## to its bed, in the world; empty for a home of one room.
func _route(pid: String) -> Array:
	var out: Array = []
	var node = homes.places.get(pid, {}).get("node")
	var route: Node = (node as Node).get_node_or_null("Route") if node != null and is_instance_valid(node) else null
	if route != null:
		for c in route.get_children():
			if c is Node3D:
				out.append((c as Node3D).global_position)
	return out


func _bed_spot(pid: String) -> Vector3:
	return homes.mark_of(pid, BedMark).global_position + Vector3(0, 0.05, 0)


# --- the guest ---

func _start_guest() -> int:
	var port := Net.PORT
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
	var map := "base:region"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--map="):
			map = arg.get_slice("=", 1)
	# (the guest's own log beside the project's test folder, .test/homelife_guest_<port>.log: a guest that
	# leaves says why there)
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"),
		"--log-file", ProjectSettings.globalize_path("res://.test/homelife_guest_%d.log" % port), "--"])
	args.append_array(["--join=127.0.0.1", "--port=%d" % port, "--homelife", "--map=%s" % map, "--player-secret=homelife-guest", "--bake-dir=homelife_%d" % port])
	var pid := OS.create_process(OS.get_executable_path(), args)
	print("HOMELIFE guest started (process %d)" % pid)
	if pid > 0:
		pids.append(pid)
	var found := 0
	var t := 0.0
	while found == 0 and t < 120.0:
		for b in main.players.get_children():
			if int(b.peer_id) != 1:
				found = int(b.peer_id)
		await _wait(0.25)
		t += 0.25
	print("HOMELIFE guest is peer %d after %.1f s" % [found, t])
	if found != 0:
		await _ask("ready", {}, 90.0)
	return found


func _ask(step: String, arg: Dictionary, limit: float = 15.0) -> Dictionary:
	said.erase(step)
	guest_step.rpc_id(guest, step, arg)
	await _until(func(): return said.has(step), limit)
	if not said.has(step):
		print("HOMELIFE no report from the guest for '%s' in %.0f s" % [step, limit])
	return said.get(step, {})


@rpc("authority", "call_remote", "reliable")
func guest_step(step: String, arg: Dictionary) -> void:
	var r := {}
	var mine: CharacterBody3D = main.local_player()
	var pid := str(arg.get("pid", ""))
	match step:
		"ready":
			await _until(func(): return main.in_game and main.local_player() != null, 60.0)
			r = {"homes": homes.places.keys()}
		"look":
			var host: Node3D = main.players.get_node_or_null("1")
			if host != null:
				r["host"] = [host.global_position.x, host.global_position.y, host.global_position.z]
			if homes.places.has(pid):
				r["state"] = homes.state_of(pid)
				r["locked"] = homes.is_locked(pid)
				r["host_in"] = host != null and homes.is_inside(pid, host.global_position)
				var hull = homes.places[pid].get("hull")
				if host != null and is_instance_valid(hull):
					r["host_local"] = str(((hull as Node3D).global_transform.affine_inverse() * host.global_position).snapped(Vector3.ONE * 0.01))
					r["hull"] = str((hull as Node3D).global_position.snapped(Vector3.ONE * 0.01))
					r["aboard"] = str(host.get("aboard"))
			if str(arg.get("held", "")) != "":
				r["held_state"] = homes.state_of(str(arg["held"]))
			r["host_bed"] = main.home_bed.is_in_bed(1)
			r["day"] = int(Net.shared.get("day", 0))
			r["hour"] = float(Rules.get_value("base:time_of_day", -1.0))
		"walk_in":
			if homes.places.has(pid) and mine != null:
				var door: Node3D = homes.places[pid]["door"]
				var way: Vector3 = -door.global_basis.z
				way.y = 0.0
				way = way.normalized()
				# (teleport() is the host's to call: a guest's own call is refused, so the body is put here straight)
				mine.global_position = door.global_position + door.global_transform.basis * Vector3(0, -0.95, float(arg.get("out", 3.0)))
				mine.velocity = Vector3.ZERO
				await _wait(0.8)
				var from := mine.global_position
				await _walk_to(mine, door.global_position + way * 2.0, 3.0)
				var at := mine.global_position
				var to_door: Vector3 = door.global_position - at
				to_door.y = 0.0
				r = {"inside": homes.is_inside(pid, at), "moved": snappedf(from.distance_to(at), 0.01), "short": snappedf(to_door.dot(way), 0.01)}
				mine.global_position = at - way * 3.0 + Vector3(0, 0.3, 0)     # (back out of the doorway)
		"sleep_at":          # walk in at the (open) door, on to the bed, and lie down
			if homes.places.has(pid) and mine != null:
				var door: Node3D = homes.places[pid]["door"]
				var way: Vector3 = -door.global_basis.z
				way.y = 0.0
				way = way.normalized()
				await _until(func(): return mine.is_on_floor(), 10.0)
				await _walk_to(mine, door.global_position + way * 1.5, 4.0)
				if _route(pid).is_empty():
					await _walk_to(mine, (homes.places[pid]["wake"] as Node3D).global_position, 3.0)
				for at in _route(pid):               # (a home of many rooms, item 316)
					await _walk_to(mine, at, 5.0)
				var bed_at: Vector3 = homes.mark_of(pid, BedMark).global_position
				await _walk_to(mine, bed_at, 5.0)
				r = {"inside": homes.is_inside(pid, mine.global_position), "bed_m": snappedf(mine.global_position.distance_to(bed_at), 0.01)}
				Input.action_press("use")
				await _wait(0.15)
				Input.action_release("use")
				await _wait(0.5)
				r["in_bed"] = main.home_bed.is_in_bed(multiplayer.get_unique_id())
		"press":
			Input.action_press("use")
			await _wait(0.15)
			Input.action_release("use")
	print("HOMELIFE guest step %s: %s" % [step, r])
	guest_says.rpc_id(1, step, r)


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		said[step] = report


func _guest() -> void:
	get_tree().create_timer(LIMIT).timeout.connect(func(): get_tree().quit())
	while true:
		await _wait(0.5)
		if main.in_game and (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
	get_tree().quit()


# --- both ---

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> bool:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
	return cond.call()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": homelife, ", what)


var _ended := false

func _end() -> void:
	if _ended:
		return
	_ended = true
	if want > 0 and checks != want:
		failed += 1
		print("CHECK FAIL: homelife, %d verdicts, %d expected (a step did not run)" % [checks, want])
	print("HOMELIFE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	for pid in pids:
		OS.kill(pid)
	get_tree().quit(1 if failed else 0)
