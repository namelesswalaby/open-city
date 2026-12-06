extends Node
## Test: aiming down the sights (core/player.gd "Aiming down the sights"; the numbers are
## each weapon's "sights" and "sights" in movement/on_foot.json). Both copies run it:
##     host:  godot --headless --path . -- --host --sights --port=24611
##     guest: godot --headless --path . -- --join=127.0.0.1 --sights --port=24611
## (`--sights-alone` on the host does not wait for a guest; the guest verdicts then fail.)
## On a floor of its own high above the town, with a wall 20 m ahead:
##   keys     with a gun in hand the aim key aims and is not the guard; with empty hands or
##            a hand weapon it is still the guard; every gun can be aimed, hand weapons not
##   spread   the same 60 shots (the same numbers) from the hip and aimed, at a point on the
##            wall: aimed they land closer to it, by the weapon's "sights" "spread"
##   speed    walking, the speed falls while aiming, by "speed", and comes back on letting go
##   look     `sight` eases in over "time" and back out (the camera follows it on a screen)
##   guest    the guest aims and fires: the host sees it aiming, and every ray of each shot
##            ends where the guest's own picture of it ended (the host's hit is the guest's);
##            a hip shot after letting go too, with the hip's spread on both
## `--sights-break` makes aiming change nothing about the spread (the host and the guest
## both), and the spread verdicts must FAIL. Ends SIGHTS: PASS or FAIL (n).

const Movement := preload("res://core/movement.gd")

const SHOTS := 60
const GAP := 20.0

var main: Node
var combat: Node
var me: Node3D
var failed := 0
var verdicts := 0
var spot := Vector3.ZERO
var guest := 0
var _ends: Array = []               # the host's own shots: [number, ends]
var _guest_shots: Dictionary = {}   # number -> the ends the host worked out for the guest's shot, and the guest's steadiness there
var _guest_seen: Dictionary = {}    # number -> [ends, steady] as the guest showed it
var _guest_ready := false


func run(m: Node) -> void:
	main = m
	combat = m.combat
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:stamina"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if "--sights-break" in OS.get_cmdline_user_args():
		_break()
	Hooks.on("weapon_fired", func(info):
		if int(info.by) == me.peer_id and info.has("ends"):
			_ends.append([int(info.number), info.ends])
		elif int(info.by) == guest and guest != 0 and info.has("ends"):
			var body: Node = main.players.get_node_or_null(str(guest))
			_guest_shots[int(info.number)] = [info.ends, body.steadiness() if body else -1.0, body.aiming if body else false])
	var waited := 0.0
	if not "--sights-alone" in OS.get_cmdline_user_args():
		while main.players.get_child_count() < 2 and waited < 40.0:
			await _wait(0.5)
			waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != 1:
			guest = int(p.peer_id)
	print("SIGHTS a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])
	spot = main.ground(Vector3(40, 1, 44)) + Vector3.UP * 60.0
	_stage(spot)
	await _wait(0.5)

	await _keys()
	await _spread("base:pistol")
	await _spread("base:smg")
	await _speed()
	await _guest_part()

	print("SIGHTS: %s (%d verdicts)" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, verdicts])
	await _wait(0.5)
	get_tree().quit(1 if failed else 0)


## The floor and the wall, the same on every machine (the guest builds its own from the host's word).
func _stage(at: Vector3) -> void:
	_box(at + Vector3(0, -0.5, 0), Vector3(120, 1, 120))
	_box(at + Vector3(0, 5, -GAP), Vector3(40, 10, 0.5))


func _box(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at


func _stand(at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0               # facing -z, the wall
	me.auto_move = false
	await _wait(0.4)


## Hold the aim key (depth 1) or let it go, and wait for the player to say so.
func _aim(on: bool) -> void:
	me.aim_test = 1.0 if on else 0.0
	for i in 30:
		await get_tree().physics_frame
		if me.aiming == on:
			return


# --- the keys ---

func _keys() -> void:
	var guns := 0
	var hands := 0
	var wrong: Array = []
	for id: String in combat.order:
		me.weapon = id
		var def: Dictionary = combat.weapons[id]
		var gun: bool = str(def.get("kind", "hitscan")) != "melee" or def.get("sights") is Dictionary
		if gun:
			guns += 1
		else:
			hands += 1
		if me.sights_def().is_empty() == gun:
			wrong.append(id)
	_say(wrong.is_empty() and guns >= 3 and hands >= 2, "every gun can be aimed (%d) and no hand weapon without sights (%d); wrong: %s" % [guns, hands, wrong])
	await _stand(spot)
	me.weapon = "base:pistol"
	me._secondary(true)
	await _wait(0.2)
	var aimed: bool = me.aiming
	var guarded: bool = me.stance == "block"
	me._secondary(false)
	await _wait(0.2)
	_say(aimed and not guarded and not me.aiming, "a pistol in hand: the aim key aims (%s) and is not the guard (%s); let go, it stops (%s)" % [aimed, guarded, me.aiming])
	me.weapon = ""
	me._secondary(true)
	await _wait(0.2)
	var bare_guard: bool = me.stance == "block"
	var bare_aim: bool = me.aiming
	me._secondary(false)
	me.weapon = "base:bat"
	me._secondary(true)
	await _wait(0.2)
	_say(bare_guard and not bare_aim and me.stance == "block" and not me.aiming, "empty hands and the bat: the key is still the guard (%s, %s) and does not aim (%s, %s)" % [bare_guard, me.stance == "block", bare_aim, me.aiming])
	me._secondary(false)
	me.weapon = "base:pistol"
	me._secondary(true)
	me._select(0)
	await _wait(0.2)
	_say(not me.aiming and not me._aim_key, "putting the gun away while aiming stops the aim (%s)" % me.aiming)
	me._secondary(false)
	await _wait(0.3)


# --- the spread ---

func _spread(id: String) -> void:
	await _stand(spot)
	me.weapon = id
	await _wait(0.2)
	var from: Vector3 = me.global_position + Vector3.UP * me.shot_height()
	var target := Vector3(from.x, from.y, spot.z - GAP + 0.25)     # the wall's face, straight ahead
	var hip: float = await _volley(id, target, false)
	var aimed: float = await _volley(id, target, true)
	await _aim(false)
	var share: float = float(me.sights_def().get("spread", 1.0))
	print("SIGHTS %s at %.0f m: %d shots each, %.3f m from the point at the hip, %.3f m aimed (%.2f of it; the file says %.2f)" % [id, GAP, SHOTS, hip, aimed, aimed / maxf(hip, 0.0001), share])
	_say(hip > 0.0 and aimed < hip * 0.85, "%s: aimed shots land closer than from the hip at %.0f m over %d shots (%.3f against %.3f m)" % [id, GAP, SHOTS, aimed, hip])
	_say(absf(aimed / maxf(hip, 0.0001) - share) < 0.05, "%s: by the share its sights say (%.2f, the file %.2f)" % [id, aimed / maxf(hip, 0.0001), share])


## SHOTS shots at the target, the same numbers each time; the mean distance of where they end from it.
func _volley(id: String, target: Vector3, aimed: bool) -> float:
	await _aim(aimed)
	_ends.clear()
	for i in SHOTS:
		combat._next_shot[me.peer_id] = 0.0
		combat.fire(me.peer_id, id, target, i * 7919 + 13)
	await get_tree().physics_frame
	var total := 0.0
	var count := 0
	for shot in _ends:
		for e: Vector3 in shot[1]:
			total += Vector2(e.x - target.x, e.y - target.y).length()
			count += 1
	return total / maxf(1, count) if count >= SHOTS else -1.0


# --- the speed ---

func _speed() -> void:
	await _stand(spot + Vector3(0, 0, 40))
	me.weapon = "base:pistol"
	me.rotation.y = PI * 0.5           # facing -x, along the floor, away from the wall
	me.auto_move = true
	var hip: float = await _pace(0.8)
	await _aim(true)
	var aimed: float = await _pace(0.8)
	var sight_in: float = me.sight
	await _aim(false)
	await _wait(0.1)
	var sight_mid: float = me.sight
	var back: float = await _pace(0.8)
	me.auto_move = false
	var share: float = float(me.sights_def().get("speed", 1.0))
	print("SIGHTS walking: %.2f m/s at the hip, %.2f aimed, %.2f after letting go (the file: %.2f of it)" % [hip, aimed, back, share])
	_say(hip > 3.0 and aimed < hip * 0.8 and absf(aimed / hip - share) < 0.08, "the speed falls while aiming (%.2f to %.2f m/s, %.2f of it; the file %.2f)" % [hip, aimed, aimed / maxf(hip, 0.01), share])
	_say(absf(back - hip) < 0.3, "and comes back on letting go (%.2f m/s)" % back)
	var t: float = float(me.sights_def().get("time", 0.2))
	_say(sight_in > 0.99 and sight_mid < 0.99 and sight_mid >= 0.0 and me.sight < 0.01, "the look eases in and out over its time (%.2f s): all the way in %.2f, 0.1 s after letting go %.2f, then %.2f" % [t, sight_in, sight_mid, me.sight])


func _pace(seconds: float) -> float:
	await _wait(0.4)                 # (settle into the new pace)
	var a: Vector3 = me.global_position
	await _wait(seconds)
	var b: Vector3 = me.global_position
	return Vector2(b.x - a.x, b.z - a.z).length() / seconds


# --- the guest ---

func _guest_part() -> void:
	if guest == 0:
		_say(false, "a guest joined, to aim and fire (start one with --join=127.0.0.1 --sights)")
		return
	var stand: Vector3 = spot + Vector3(6, 0, 0)
	_go.rpc_id(guest, spot, stand)
	var waited := 0.0
	while _guest_seen.size() < 4 and waited < 30.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(1.0)                  # (the host's word of the last shot)
	var body: Node = main.players.get_node_or_null(str(guest))
	var matched := 0
	var aimed_on_host := 0
	var hip_ok := false
	var worst := 0.0
	var detail: Array = []
	for number in _guest_seen:
		var seen: Array = _guest_seen[number]
		var host: Array = _guest_shots.get(number, [])
		if host.is_empty():
			detail.append("%d: the host has no shot" % number)
			continue
		var same: bool = host[0].size() == seen[0].size() and absf(float(host[1]) - float(seen[1])) < 0.001
		for k in mini(host[0].size(), seen[0].size()):
			var d: float = (host[0][k] as Vector3).distance_to(seen[0][k])
			worst = maxf(worst, d)
			same = same and d < 0.05
		matched += int(same)
		if bool(seen[2]):
			aimed_on_host += int(bool(host[2]))
		else:
			hip_ok = same and float(host[1]) == 1.0
		detail.append("%d: aimed %s, steady guest %.2f host %.2f" % [number, seen[2], float(seen[1]), float(host[1])])
	print("SIGHTS guest shots: %s; furthest apart %.3f m" % [detail, worst])
	_say(_guest_seen.size() == 4 and aimed_on_host == 3, "the host sees the guest aiming at each of its 3 aimed shots (%d of %d)" % [aimed_on_host, _guest_seen.size()])
	_say(_guest_seen.size() == 4 and matched == 4, "every ray of the guest's shots ends where the guest showed it (%d of 4; furthest %.3f m): the host's hit is the guest's" % [matched, worst])
	_say(hip_ok, "a hip shot after letting go has the hip's spread on both machines")
	_say(body != null and not body.aiming, "and the host sees the guest stop aiming")


@rpc("authority", "reliable")
func _go(at: Vector3, stand: Vector3) -> void:
	spot = at
	_stage(spot)
	var p: Node3D = main.local_player()
	p.global_position = stand
	p.velocity = Vector3.ZERO
	p.rotation.y = 0.0
	p.weapon = "base:pistol"
	_guest_ready = true


@rpc("any_peer", "reliable")
func _shown(number: int, ends: PackedVector3Array, steady: float, aimed: bool) -> void:
	if multiplayer.is_server():
		_guest_seen[number] = [ends, steady, aimed]


func _guest_half() -> void:
	var waited := 0.0
	while (not main.in_game or main.local_player() == null) and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	print("SIGHTS guest: in the game after %.1f s" % waited)
	if "--sights-break" in OS.get_cmdline_user_args():
		_break()
	waited = 0.0
	while not _guest_ready and waited < 120.0:
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		await _wait(0.25)
		waited += 0.25
	if _guest_ready:
		var p: Node3D = main.local_player()
		await _wait(1.5)              # (stand still, so the host has where it is)
		p.aim_test = 1.0
		await _wait(0.6)              # (the host has heard it is aiming)
		var target := Vector3(p.global_position.x, p.global_position.y + p.shot_height(), spot.z - GAP + 0.25)
		for i in 4:
			if i == 3:
				p.aim_test = 0.0
				await _wait(0.6)
			combat.pull_trigger("base:pistol", target)
			var shot: Dictionary = combat.last_own_shot
			print("SIGHTS guest: shot %d aimed %s, steady %.2f" % [int(shot.get("number", 0)), p.aiming, float(shot.get("steady", -1.0))])
			_shown.rpc_id(1, int(shot.get("number", 0)), shot.get("ends", PackedVector3Array()), float(shot.get("steady", -1.0)), p.aiming)
			await _wait(0.6)
	while multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED and waited < 200.0:
		await _wait(0.5)
		waited += 0.5
	print("SIGHTS guest: done")
	get_tree().quit(0)


## --sights-break: every weapon's sights leave the whole spread, so aiming changes nothing there.
func _break() -> void:
	for id in combat.weapons:
		var def: Dictionary = combat.weapons[id]
		if def.get("sights") is Dictionary:
			def["sights"]["spread"] = 1.0
	Movement.conf()["sights"]["spread"] = 1.0
	print("SIGHTS made fault: aiming leaves the whole spread")


func _say(ok: bool, what: String) -> void:
	verdicts += 1
	print("SIGHTS %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
