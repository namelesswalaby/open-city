extends Node
## Check: gore and ragdolls in the places a fight happens (pool P69, 2026-12-07). Both halves:
##     -- --host --goreplaces --port=N               the host (waits up to 60 s for a guest)
##     -- --join=127.0.0.1 --goreplaces --port=N     the guest, beside it
##     -- --host --goreplaces --goreplaces-solo      the host alone (the guest's verdict is skipped)
##     -- --host --goreplaces --goreplaces-break     gore off (rules/gore.json): goes red
## tools/gorebar.gd (P27) has each weapon on someone standing, a car into them, a grenade among a
## crowd and the ten-minute soak. This one puts the shotgun (which takes parts) where gorebar does not:
##   standing  someone on their feet (not held still): a part comes off, they fall loose (limp), and
##             eight seconds later the body is still (under STILL m/s) and on the floor.
##   running   someone running away (scared) at over 2.5 m/s: the same, and the body slides no more
##             than SLIDE_MOST metres past where it was hit.
##   stairs    someone on a flight of twelve steps between a stairwell's walls: killed, the body comes to rest on the steps (still,
##             not under the step it lies on, not tumbled to the bottom and away).
##   water     someone standing in the map's own water (on a floor laid at its bed): killed; where the
##             body ends up is reported (people have no swimming: it lies on the bed), and it must be
##             still and not flown off.
##   car       the host's own player in a sedan's passenger seat, a shotgun through the door: hurt;
##             whether a part comes off is reported (combat.gd keeps a seated player whole).
##   guest     the guest sees every body the host made: the same parts off, those parts gone from the
##             figure there (set_lost), and the body loose.
##   cleared   bodies are taken away by the rule (corpse_time, 20 s) and the loose parts by theirs
##             (debris_time, 25 s): none of this check's is left 4 s after.
## Each check prints a GOREPLACES line; the last line is GOREPLACES: PASS or GOREPLACES: FAIL (n).

const NetBody := preload("res://core/net_body.gd")
const STILL := 0.5              # m/s
const SLIDE_MOST := 8.0          # metres a running body goes on after the hit
const STEP_RISE := 0.18
const STEP_RUN := 0.3
const STEPS := 12

var main: Node
var combat: Node
var failed := 0
var spot := Vector3.ZERO
var solo := false
var _victims: Array = []         # [node, what] of every body made here
var _guest_report = null
var _stair_base := Vector3.ZERO
var _made_after := 0             # ms: loose pieces made after this are this check's


func run(m: Node) -> void:
	main = m
	combat = m.combat
	if not multiplayer.is_server():
		_guest_half()
		return
	for a in OS.get_cmdline_user_args():
		if a == "--goreplaces-solo":
			solo = true
		elif a == "--goreplaces-break":
			Rules.set_value("base:gore", false)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if not solo:
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
		print("GOREPLACES a guest %s after %.1f s" % ["joined" if not multiplayer.get_peers().is_empty() else "did not join", waited])
	await _wait(2.0)
	spot = main.ground(Vector3(40, 1, 44))
	spot = Vector3(spot.x, spot.y + 60.0, spot.z)
	_box(spot + Vector3.DOWN * 0.5, Vector3(160, 1, 160))
	await _wait(0.3)
	_made_after = Time.get_ticks_msec()
	await _standing()
	await _ask_guest()
	await _running()
	await _ask_guest()
	await _stairs()
	await _ask_guest()
	await _water()
	await _ask_guest()
	var before_car: Array = get_tree().get_nodes_in_group("debris")
	await _car()
	for piece in get_tree().get_nodes_in_group("debris"):
		if not before_car.has(piece):
			piece.set_meta("goreplaces_seen", true)     # (the car's own bits: a vehicle's debris_time is 40 s, not a body's)
	await _guest_look()
	await _cleared()
	print("GOREPLACES: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if not solo:
		_end.rpc()
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


# ------------------------------------------------------------------ the places
func _standing() -> void:
	var someone: Node = await _person(spot + Vector3(-30, 0, -30))
	var lost := await _shotgun_until_off(someone)
	await _wait(8.0)
	_settled(someone, "standing", lost)


func _running() -> void:
	var at := spot + Vector3(-50, 0, 0)
	var someone: Node = await _person(at)
	someone.path = [at + Vector3(100, 0, 0)]
	someone.path_i = 0
	someone.hear_shot(at + Vector3(-6, 0, 0), 40.0, 0)
	someone.scared = 10.0
	var speed := 0.0
	for i in 60:
		await get_tree().physics_frame
	for i in 30:
		await get_tree().physics_frame
		speed = maxf(speed, Vector2(someone.linear_velocity.x, someone.linear_velocity.z).length())
	_say(speed > 2.5, "running: they run (%.1f m/s) before the shot" % speed)
	var hit_at: Vector3 = someone.global_position
	var lost := await _shotgun_until_off(someone)
	await _wait(8.0)
	_settled(someone, "running", lost)
	if is_instance_valid(someone):
		var slid := Vector2(someone.global_position.x - hit_at.x, someone.global_position.z - hit_at.z).length()
		_say(slid < SLIDE_MOST, "running: the body goes on %.1f m past the hit (under %.0f)" % [slid, SLIDE_MOST])


func _stairs() -> void:
	# Twelve steps going up along +z, 3 m wide, from spot + (30, 0, 20).
	_stair_base = spot + Vector3(30, 0, 20)
	for i in STEPS:
		var h := STEP_RISE * (i + 1)
		_box(_stair_base + Vector3(0, h / 2.0, STEP_RUN * (i + 0.5)), Vector3(3.0, h, STEP_RUN))
	var top := _stair_base + Vector3(0, STEP_RISE * STEPS, STEP_RUN * STEPS)
	_box(top + Vector3(0, -0.25, 2.0), Vector3(3.0, 0.5, 4.0))            # a landing at the top
	for side in [-1.0, 1.0]:                                               # a stairwell's walls, either side
		_box(_stair_base + Vector3(side * 1.65, 1.6, STEP_RUN * STEPS / 2.0), Vector3(0.3, 3.2 + STEP_RISE * STEPS, STEP_RUN * STEPS + 4.0))
	await _wait(0.2)
	var mid := 7
	var on := _stair_base + Vector3(0, STEP_RISE * (mid + 1), STEP_RUN * (mid + 0.5))
	var someone: Node = await _person(on)
	var blows := 0
	var lost := ""
	while blows < 8 and is_instance_valid(someone) and not someone.dead:
		combat.shoot("base:shotgun", _mid(someone, "torso") + Vector3(0, 0, -2.0), _mid(someone, "torso"), 0)
		blows += 1
		await _frames(2)
	lost = someone.lost if is_instance_valid(someone) else "?"
	print("GOREPLACES stairs: %d blows, %s, lost [%s]" % [blows, "dead" if someone.dead else "alive", lost])
	_victims.append([someone, "stairs"])
	await _wait(8.0)
	if not is_instance_valid(someone):
		_say(false, "stairs: the body is still there 8 s on")
		return
	var p: Vector3 = someone.global_position
	var v: float = someone.linear_velocity.length()
	var k := clampi(int(floor((p.z - _stair_base.z) / STEP_RUN)), -1, STEPS)
	var under := spot.y if k < 0 else (top.y if k >= STEPS else _stair_base.y + STEP_RISE * (k + 1))
	var on_flight: bool = absf(p.x - _stair_base.x) < 1.5 and p.z > _stair_base.z - 2.5 and p.z < top.z + 4.0
	print("GOREPLACES stairs: the body at step %d, %.2f m over its tread, %.2f m/s, %.1f m off the flight's middle line" % [k, p.y - under, v, absf(p.x - _stair_base.x)])
	_say(someone.dead and someone.limp, "stairs: dead and loose (dead %s, limp %s)" % [someone.dead, someone.limp])
	_say(v < STILL, "stairs: the body comes to rest (%.2f m/s)" % v)
	_say(p.y - under > -0.3, "stairs: not into the step it lies on (%.2f m over it)" % (p.y - under))
	_say(on_flight, "stairs: it stays on the flight or at its foot (%.1f m from the bottom step along it, %.1f across)" % [p.z - _stair_base.z, p.x - _stair_base.x])


func _water() -> void:
	var city = main.city
	var level := float(city.water_level)
	var deep := Vector3.INF
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 4.0
			if float(city.water_at(p.x, p.z)) - float(city.height(p.x, p.z)) > 1.5 and float(city.water_at(p.x, p.z)) - float(city.height(p.x, p.z)) < 3.5:
				deep = p
				break
		if deep != Vector3.INF:
			break
	if deep == Vector3.INF:
		print("GOREPLACES water: no water 1.5 to 3.5 m deep on this map; skipped")
		return
	# The deep water is far from the guest (it was 696 m on the map that turned this red), and a guest is sent
	# a person only within net_body.gd's NEAR_ON of them (item 471): the body would be left where it was
	# spawned on the guest. This check is of the body's state, not of that interest (NETINTEREST is), so the
	# host sends this one everywhere.
	NetBody.filter_off = true
	var surface := float(city.water_at(deep.x, deep.z))
	var bed := float(city.height(deep.x, deep.z))
	_box(Vector3(deep.x, bed - 0.5, deep.z), Vector3(30, 1, 30))       # (the map's own ground may not be built this far from the player)
	await _wait(0.2)
	var someone: Node = await _person(Vector3(deep.x, bed, deep.z))
	var start: Vector3 = someone.global_position
	var blows := 0
	while blows < 8 and is_instance_valid(someone) and not someone.dead:
		combat.shoot("base:shotgun", _mid(someone, "torso") + Vector3(0, 0, -2.0), _mid(someone, "torso"), 0)
		blows += 1
		await _frames(2)
	var lost: String = someone.lost if is_instance_valid(someone) else "?"
	_victims.append([someone, "water"])
	await _wait(8.0)
	if not is_instance_valid(someone):
		_say(false, "water: the body is still there 8 s on")
		return
	var p: Vector3 = someone.global_position
	var v: float = someone.linear_velocity.length()
	print("GOREPLACES water: %.1f m deep (surface %.1f, bed %.1f, sea level %.1f); %d blows, lost [%s]; the body's middle %.2f m under the surface, %.2f m over the bed, %.2f m/s (people do not swim or float: short of the bar)" % [surface - bed, surface, bed, level, blows, lost, surface - p.y, p.y - bed, v])
	_say(someone.dead and someone.limp, "water: dead and loose (dead %s, limp %s)" % [someone.dead, someone.limp])
	_say(v < STILL and p.distance_to(start) < 10.0, "water: the body is still and stays put (%.2f m/s, %.1f m from where they stood)" % [v, p.distance_to(start)])
	_say(p.y > bed - 0.3, "water: not through the bed (%.2f m over it)" % (p.y - bed))


func _car() -> void:
	var me: Node = main.local_player()
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), spot + Vector3(30, 0.6, -30)), "transient": true})
	await _wait(1.5)
	car.freeze = true
	me.velocity = Vector3.ZERO
	me.global_position = car.global_position + car.global_basis.x * -2.2 + Vector3.UP * 0.2
	await _wait(0.3)
	me._ride()
	await _wait(0.5)
	combat.heal(1)
	await _wait(0.2)
	if not (me.in_car and car.riders.size() > 0 and car.riders[0] == 1):
		_say(false, "car: the stage: the host's player sits in a sedan's passenger seat (in a car %s, riders %s)" % [me.in_car, car.riders])
		return
	var seat: Vector3 = car.seats[0]
	var out_side: Vector3 = car.global_basis.x * signf(seat.x)
	var chest: Vector3 = car.to_global(seat + Vector3(0, 0.4, 0))
	var thigh: Vector3 = car.to_global(seat + Vector3(0, 0.15, 0))
	var stats: Dictionary = combat.door_stats.duplicate()
	var before: float = combat.health_of(1)
	combat.shoot("base:shotgun", thigh + out_side * 2.0, thigh, 0)
	await _frames(3)
	var shot_took: float = before - combat.health_of(1)
	var stopped: int = int(combat.door_stats["stopped"]) - int(stats["stopped"])
	print("GOREPLACES car: a shotgun through the passenger's door at the thigh from 2 m: %.0f health; %d pellets stopped in the door (each under its \"least\"): short of the bar" % [shot_took, stopped])
	combat.heal(1)
	await _frames(2)
	before = combat.health_of(1)
	combat.shoot("base:pistol", chest + out_side * 2.0, chest, 0)
	await _frames(3)
	var took: float = before - combat.health_of(1)
	var parts: Array = combat.lost.get(1, [])
	print("GOREPLACES car: a pistol through the door at the chest: %.0f health, parts off %s, wounds none (a seated player's body is not struck: combat.gd _hurt_player, not p.in_car)" % [took, parts])
	_say(took > 0.0, "car: a player seated in a car is hurt by a pistol through the door (%.0f)" % took)
	combat.heal(1)
	me._use()                    # out again
	await _wait(0.8)
	_say(not me.in_car, "car: the player is out again before the car goes")
	car.queue_free()


# ------------------------------------------------------------------ the guest's view
var _guest_seen := 0
var _guest_asked := 0
var _guest_checked := 0          # how many of _victims the guest has been asked about


## After each place, while its bodies are still there (corpse_time is 20 s): ask the guest how it
## sees the bodies made since the last ask.
func _ask_guest() -> void:
	if solo or multiplayer.get_peers().is_empty():
		_guest_checked = _victims.size()
		return
	var list: Array = []
	for i in range(_guest_checked, _victims.size()):
		var v: Array = _victims[i]
		if is_instance_valid(v[0]):
			list.append([str(v[0].name), str(v[0].lost), v[1], v[0].global_position])
	_guest_checked = _victims.size()
	if list.is_empty():
		return
	_guest_report = null
	_look.rpc_id(multiplayer.get_peers()[0], list)
	var t := 0.0
	while _guest_report == null and t < 10.0:
		await _wait(0.25)
		t += 0.25
	_guest_asked += list.size()
	if _guest_report == null:
		print("GOREPLACES guest: no answer about %d bodies" % list.size())
		return
	for r in _guest_report:
		print("GOREPLACES guest saw %s: %s" % [r[0], r[1]])
		if r[2]:
			_guest_seen += 1


func _guest_look() -> void:
	if solo:
		print("GOREPLACES guest: skipped (--goreplaces-solo)")
		return
	if multiplayer.get_peers().is_empty():
		_say(false, "guest: a guest joined to look")
		return
	_say(_guest_asked >= 4 and _guest_seen == _guest_asked, "guest: sees each body as the host has it, parts off and loose (%d of %d)" % [_guest_seen, _guest_asked])


@rpc("any_peer", "reliable")
func _look(list: Array) -> void:
	var out: Array = []
	for item in list:
		var name_s: String = item[0]
		var lost_s: String = item[1]
		var n: Node = null
		for e in get_tree().get_nodes_in_group("npcs"):
			if str(e.name) == name_s:
				n = e
		if n == null:                     # (by place, should the names differ)
			for e in get_tree().get_nodes_in_group("npcs"):
				if (e as Node3D).global_position.distance_to(item[3]) < 1.5:
					n = e
		if n == null:
			out.append([item[2], "not found (host: [%s])" % lost_s, false])
			continue
		var hidden := true
		for part_name in lost_s.split(",", false):
			if n.figure and n.figure.parts.has(part_name) and (n.figure.parts[part_name] as Node3D).visible:
				hidden = false
		var ok: bool = n.lost == lost_s and n._lost_shown == lost_s and hidden and n.limp and n._limp_shown
		out.append([item[2], "lost [%s] (host [%s]), shown [%s], parts hidden %s, limp %s, ragdoll shown %s, %.2f m from the host's place" % [n.lost, lost_s, n._lost_shown, hidden, n.limp, n._limp_shown, (n as Node3D).global_position.distance_to(item[3])], ok])
	print("GOREPLACES guest: looked at %d bodies" % out.size())
	_report.rpc_id(1, out)


@rpc("any_peer", "reliable")
func _report(out: Array) -> void:
	_guest_report = out


@rpc("authority", "reliable")
func _end() -> void:
	print("GOREPLACES guest: done")
	get_tree().quit(0)


func _guest_half() -> void:
	var t := 0.0
	while t < 300.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("GOREPLACES guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


# ------------------------------------------------------------------ cleared by the rules
func _cleared() -> void:
	var longest := 0.0
	for v in _victims:
		if is_instance_valid(v[0]):
			longest = maxf(longest, float(v[0].corpse_time))
	var waited := 0.0
	var debris_time := 25.0
	var limit: float = maxf(longest, debris_time) + 4.0
	while waited < limit:
		var left := 0
		for v in _victims:
			if is_instance_valid(v[0]):
				left += 1
		if left == 0 and _pieces() == 0:
			break
		await _wait(1.0)
		waited += 1.0
	var bodies := 0
	for v in _victims:
		if is_instance_valid(v[0]):
			bodies += 1
	for piece in get_tree().get_nodes_in_group("debris"):
		if not piece.has_meta("goreplaces_seen"):
			print("GOREPLACES cleared: left: %s under %s" % [piece.name, piece.get_parent().name if piece.get_parent() else "-"])
	print("GOREPLACES cleared: %d bodies, %d loose pieces left %.0f s after the last (corpse_time %.0f, debris_time %.0f)" % [bodies, _pieces(), waited, longest, debris_time])
	_say(bodies == 0, "cleared: every body is taken away by its corpse_time (%d left)" % bodies)
	_say(_pieces() == 0, "cleared: every loose part is taken away by its debris_time (%d left)" % _pieces())


func _pieces() -> int:
	var n := 0
	for p in get_tree().get_nodes_in_group("debris"):
		if p.has_meta("goreplaces_seen") or not p.is_inside_tree():
			continue
		n += 1
	return n


# ------------------------------------------------------------------ helpers
func _shotgun_until_off(someone: Node) -> String:
	var blows := 0
	while blows < 6 and is_instance_valid(someone) and someone.lost == "":
		var thigh := _mid(someone, "thigh_l")
		var side: Vector3 = someone.global_basis.x
		combat.shoot("base:shotgun", thigh + side * 2.0, thigh, 0)
		blows += 1
		await _frames(2)
	return someone.lost if is_instance_valid(someone) else "?"


func _settled(someone: Node, what: String, lost: String) -> void:
	_victims.append([someone, what])
	if not is_instance_valid(someone):
		_say(false, "%s: the body is still there 8 s on" % what)
		return
	var v: float = someone.linear_velocity.length()
	var over: float = someone.global_position.y - spot.y
	print("GOREPLACES %s: lost [%s], dead %s, limp %s, legless %s; 8 s on %.2f m/s, %.2f m over the floor" % [what, lost, someone.dead, someone.limp, someone.legless, v, over])
	_say(lost != "" and lost != "?", "%s: a shotgun from 2 m takes a part ([%s])" % [what, lost])
	_say(someone.limp, "%s: they fall loose (limp)" % what)
	_say(v < STILL, "%s: the body comes to rest (%.2f m/s)" % [what, v])
	_say(over > -0.3 and over < 1.5, "%s: it lies on the floor (%.2f m over it)" % [what, over])


func _person(at: Vector3) -> Node:
	var p := at + Vector3.UP * 0.95
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), p), "path": [p], "transient": true})
	await _wait(0.4)
	return someone


func _box(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at


func _mid(someone: Node, part_name: String) -> Vector3:
	if not is_instance_valid(someone) or not someone.figure.parts.has(part_name):
		return someone.global_position if is_instance_valid(someone) else spot
	var mi := someone.figure.parts[part_name] as MeshInstance3D
	return mi.global_transform * mi.mesh.get_aabb().get_center()


func _say(ok: bool, what: String) -> void:
	print("GOREPLACES %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
