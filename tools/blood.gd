extends Node
## Development tool: blood on the ground, and a round through a car door (core/blood.gd,
## core/combat.gd _through_door). Both copies run it, the host and one guest:
##     host:  godot --headless --path . -- --host --blood --port=24611
##     guest: godot --headless --path . -- --join=127.0.0.1 --blood --port=24611
## The guest only reports what it shows (blood.report_seen); the host leads and checks:
##   doors   a pistol round into a car's door hurts the one sitting behind it, by the car
##           file's "keeps"; a round into the back of the car (nobody on its line) hurts
##           nobody; one that does less than "least" stops in the door; a wall between the
##           gun and the door stops it;
##   pool    someone shot dead has one pool under them, and it grows, and stays one;
##   drips   someone bleeding who walks leaves drips along the way, one every "every"
##           metres at most; someone walking beside them who is not bleeding leaves none;
##   splash  an arm taken off by a shotgun leaves a splash where it lands;
##   guest   the guest shows the same pools as the host (count and newest number);
##   cap     no more than "most" stand at once, the oldest going first; the guest too;
##   rule    base:blood off takes them all away and spills no more.
## Each check prints one BLOOD line; the last line is BLOOD: PASS or BLOOD: FAIL (n).

var main: Node
var combat: Node
var blood: Node
var failed := 0
var spot := Vector3.ZERO
var guest := 0


func run(m: Node) -> void:
	main = m
	combat = m.combat
	blood = m.blood
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:bleeding", 0)          # (only harm the checks give; the people's own "bleed" still drips)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	# The guest: wait for one to join (up to 40 s); the guest checks fail without one.
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 40.0:
		await _wait(0.5)
		waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != 1:
			guest = int(p.peer_id)
	print("BLOOD a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])
	await _wait(1.5)
	spot = main.ground(Vector3(40, 1, 44))
	spot = Vector3(spot.x, spot.y + 60.0, spot.z)       # a floor of our own, high above the town
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(120, 1, 120)
	shape.shape = box
	floor_body.add_child(shape)
	main.add_child(floor_body)
	floor_body.global_position = spot + Vector3.DOWN * 0.5
	await _wait(0.3)

	await _doors()
	await _pool()
	await _drips()
	await _splash()
	await _same_on_guest("the pools above")
	await _cap()
	await _rule()
	print("BLOOD stats %s; doors %s" % [blood.stats, combat.door_stats])
	print("BLOOD: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.5)
	get_tree().quit(1 if failed else 0)


# --- a round through a car door ---

func _doors() -> void:
	var me: Node = main.local_player()
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), spot + Vector3(30, 0.6, -30)), "transient": true})
	await _wait(1.5)
	car.freeze = true
	me.velocity = Vector3.ZERO
	me.global_position = car.global_position + car.global_basis.x * -2.2 + Vector3.UP * 0.2
	await _wait(0.3)
	me._ride()                                   # B: into the passenger seat (nobody at the wheel)
	await _wait(0.5)
	combat.heal(1)
	await _wait(0.2)
	var doors: Dictionary = car.doors
	var keeps := float(doors.get("keeps", 0.0))
	var dmg := float(combat.weapons["base:pistol"].get("damage", 25.0)) * float(Rules.get_value("base:damage", 1.0))
	if not (me.in_car and car.riders.size() > 0 and car.riders[0] == 1) or doors.is_empty():
		_say(false, "the stage: this player sits in a sedan's passenger seat and the sedan has \"doors\" (in a car %s, riders %s, doors %s)" % [me.in_car, car.riders, doors])
		return
	var seat: Vector3 = car.seats[0]
	var out_side: Vector3 = car.global_basis.x * signf(seat.x)            # the passenger's side, outwards
	var chest: Vector3 = car.to_global(seat + Vector3(0, 0.4, 0))
	# A pistol round into the passenger's door, level, at their chest.
	var before: float = combat.health_of(1)
	var through_before: int = combat.door_stats["through"]
	combat.shoot("base:pistol", chest + out_side * 4.0, chest - out_side * 1.0, 0, [], 0.0, 1.0, 7001)
	await _wait(0.2)
	var lost: float = before - combat.health_of(1)
	_say(combat.door_stats["through"] == through_before + 1 and absf(lost - dmg * keeps) <= 1.0,
		"a pistol round through the passenger's door hurts the passenger by the car's \"keeps\": lost %.0f of %.0f (%.0f due, keeps %.2f), into someone %d" % [lost, before, dmg * keeps, keeps, combat.door_stats["through"] - through_before])
	# A round into the back of the car, behind the seats: nobody on its line.
	combat.heal(1)
	await _wait(0.2)
	before = combat.health_of(1)
	var back: Vector3 = car.to_global(Vector3(seat.x, seat.y - 0.25, -car.body_size.z * 0.38))
	var inside_before: int = combat.door_stats["inside"]
	combat.shoot("base:pistol", back + out_side * 4.0, back - out_side * 1.0, 0, [], 0.0, 1.0, 7002)
	await _wait(0.2)
	_say(is_equal_approx(combat.health_of(1), before) and combat.door_stats["inside"] == inside_before + 1,
		"a round into the back of the car meets nobody: health %.0f then %.0f, stopped inside %d" % [before, combat.health_of(1), combat.door_stats["inside"] - inside_before])
	# A weak round (less than "least") stops in the door.
	var stopped_before: int = combat.door_stats["stopped"]
	combat.shoot("base:pistol", chest + out_side * 4.0, chest - out_side * 1.0, 0, [], 0.0, (float(doors.get("least", 15.0)) - 2.0) / dmg, 7003)
	await _wait(0.2)
	_say(is_equal_approx(combat.health_of(1), before) and combat.door_stats["stopped"] == stopped_before + 1,
		"a round weaker than the door's \"least\" (%.0f) stops in it: health %.0f then %.0f" % [float(doors.get("least", 15.0)), before, combat.health_of(1)])
	# A wall between the gun and the door stops the round there.
	var wall := StaticBody3D.new()
	var ws := CollisionShape3D.new()
	var wb := BoxShape3D.new()
	wb.size = Vector3(0.3, 3.0, 3.0)
	ws.shape = wb
	wall.add_child(ws)
	main.add_child(wall)
	wall.global_position = chest + out_side * 2.0
	wall.global_basis = car.global_basis
	await _wait(0.2)
	var counted: int = combat.door_stats["through"] + combat.door_stats["inside"] + combat.door_stats["stopped"]
	combat.shoot("base:pistol", chest + out_side * 4.0, chest - out_side * 1.0, 0, [], 0.0, 1.0, 7004)
	await _wait(0.2)
	_say(is_equal_approx(combat.health_of(1), before) and combat.door_stats["through"] + combat.door_stats["inside"] + combat.door_stats["stopped"] == counted,
		"a wall between the gun and the door stops the round: health %.0f then %.0f, rounds into the car %d" % [before, combat.health_of(1), combat.door_stats["through"] + combat.door_stats["inside"] + combat.door_stats["stopped"] - counted])
	wall.queue_free()
	me._use()                                    # out again
	await _wait(0.4)
	me.global_position = spot + Vector3(-40, 0.2, -40)
	car.queue_free()
	combat.heal(1)


# --- a pool under someone lying dead ---

func _pool() -> void:
	var one := await _person(Vector3(0, 0, 0), false)
	var chest: Vector3 = _mid(one, "torso")
	combat.shoot("base:shotgun", chest + Vector3(0, 0, -2.5), chest, 0, [], 0.0, 1.0, 7101)
	for i in 6:
		if one.dead:
			break
		combat.damage(one, 200.0, 0, {"weapon": "base:pistol"})
		await get_tree().physics_frame
	var at: Vector3 = one.global_position
	var took := 0.0                              # (it falls first: the pool comes when the body lies still)
	while blood.count_near(one.global_position, 1.2, blood.POOL) == 0 and took < 6.0:
		await _wait(0.25)
		took += 0.25
	await _wait(0.5)
	print("BLOOD the pool came %.2f s after the death" % took)
	at = one.global_position
	var n1: int = blood.count_near(at, 1.2, blood.POOL)
	var r1 := _pool_radius(at)
	await _wait(3.0)
	at = one.global_position
	var n2: int = blood.count_near(at, 1.2, blood.POOL)
	var r2 := _pool_radius(at)
	var size := float(blood.conf.get("pool", {}).get("size_opened", 0.0))
	_say(one.dead and n1 == 1 and n2 == 1 and r2 > r1 + 0.01 and r2 <= size * 0.5 + 0.001,
		"someone shot dead (the torso laid open) lies in one pool, and it grows: %d then %d pools under them, %.2f m then %.2f m across (it grows to %.2f m)" % [n1, n2, r1 * 2.0, r2 * 2.0, size])


func _pool_radius(at: Vector3) -> float:
	var best := 0.0
	for k in blood.shown:
		var s: Dictionary = blood.shown[k]
		var p: Vector3 = (s["node"] as Node3D).global_position
		if int(s["kind"]) == blood.POOL and Vector2(p.x - at.x, p.z - at.z).length() <= 1.2:
			best = maxf(best, blood.radius_of(s))
	return best


# --- drips along the way of someone bleeding ---

func _drips() -> void:
	var hurt := await _person(Vector3(-20, 0, 10), true)
	var fine := await _person(Vector3(-17, 0, 10), true)
	hurt.health = 1000.0
	hurt.bleed = 1.0
	var start_h: Vector3 = hurt.global_position
	var start_f: Vector3 = fine.global_position
	var walk := 8.0
	var steps := int(walk / 1.4 * 60.0)          # 1.4 m/s, a walk
	for i in steps + 1:
		var d := walk * float(i) / float(steps)
		hurt.global_position = start_h + Vector3(0, 0, -d)
		fine.global_position = start_f + Vector3(0, 0, -d)
		await get_tree().physics_frame
	await _wait(0.8)
	var on_line := 0
	var off_line := 0
	var by_fine := 0
	var zs: Array = []
	for k in blood.shown:
		var s: Dictionary = blood.shown[k]
		if int(s["kind"]) != blood.DRIP:
			continue
		var p: Vector3 = (s["node"] as Node3D).global_position
		if absf(p.x - start_h.x) < 0.3 and p.z <= start_h.z + 0.3 and p.z >= start_h.z - walk - 0.3:
			on_line += 1
			zs.append(p.z)
		elif absf(p.x - start_f.x) < 0.3:
			by_fine += 1
		else:
			off_line += 1
	var every := float(blood.conf.get("drip", {}).get("every", 0.8))
	zs.sort()
	var gap := 99.0                              # the closest two drips along the way
	for i in range(1, zs.size()):
		gap = minf(gap, float(zs[i]) - float(zs[i - 1]))
	_say(on_line >= 3 and on_line <= int(walk / every) + 1 and gap >= every - 0.05 and by_fine == 0 and off_line == 0,
		"someone bleeding who walks %.0f m leaves %d drips along the way (at most %d), never closer than %.2f m (the file's every %.2f), the one beside them not bleeding %d, elsewhere %d" % [walk, on_line, int(walk / every) + 1, gap, every, by_fine, off_line])
	hurt.bleed = 0.0
	hurt.queue_free()
	fine.queue_free()


# --- a splash where a limb lands ---

func _splash() -> void:
	var one := await _person(Vector3(20, 0, 0), true)
	var pieces_before: Array = get_tree().get_nodes_in_group("debris")
	var splashes_before: int = blood.stats["splash"]
	for i in 3:
		if one.lost != "":
			break
		one.health = 100.0
		var arm: Vector3 = _mid(one, "upper_arm_r")
		var side := Vector3(1, 0, 0) if arm.x > one.global_position.x else Vector3(-1, 0, 0)
		combat.shoot("base:shotgun", arm + side * 2.5, arm, 0, [], 0.0, 1.0, 7301 + i)
		await get_tree().physics_frame
	one.bleed = 0.0
	await _wait(4.5)
	var pieces: Array = []
	for p in get_tree().get_nodes_in_group("debris"):
		if not pieces_before.has(p) and p.has_meta("blood"):
			pieces.append(p)
	var near := 0
	var far := 99.0
	for p in pieces:
		var at: Vector3 = (p as Node3D).global_position
		var best := 99.0
		for k in blood.shown:
			var s: Dictionary = blood.shown[k]
			if int(s["kind"]) == blood.SPLASH:
				var q: Vector3 = (s["node"] as Node3D).global_position
				best = minf(best, Vector2(q.x - at.x, q.z - at.z).length())
		far = minf(far, best)
		if best < 0.6:
			near += 1
	_say(one.lost != "" and pieces.size() >= 1 and blood.stats["splash"] - splashes_before == pieces.size() and near == pieces.size(),
		"an arm a shotgun takes off leaves a splash where it lands: lost '%s', %d loose pieces, %d splashes, %d of them within 0.6 m of a piece (nearest %.2f m)" % [one.lost, pieces.size(), blood.stats["splash"] - splashes_before, near, far])
	one.queue_free()


# --- the cap ---

func _cap() -> void:
	var most: int = blood.most()
	var first_new: int = blood._seq + 1
	var dropped_before: int = blood.stats["dropped"]
	var had: int = blood.pools.size()
	for i in most + 10:
		blood.spill(spot + Vector3(-50 + float(i % 20) * 1.5, 0, 40 + float(i / 20) * 1.5), 0.3, 0.0, blood.SPLASH)
	await _wait(1.2)
	var oldest_kept := int(blood.pools[0][0]) if not blood.pools.is_empty() else -1
	_say(blood.pools.size() == most and blood.shown.size() == most and blood.stats["dropped"] - dropped_before == had + 10 and oldest_kept == first_new + 10,
		"no more than %d stand at once, the oldest going first: %d kept, %d shown, %d taken away, the oldest kept number %d (%d due)" % [most, blood.pools.size(), blood.shown.size(), blood.stats["dropped"] - dropped_before, oldest_kept, first_new + 10])
	await _same_on_guest("the cap")


# --- the rule ---

func _rule() -> void:
	Rules.set_value("base:blood", false)
	await _wait(0.3)
	var one := await _person(Vector3(0, 0, 30), false)
	for i in 4:
		if one.dead:
			break
		combat.damage(one, 200.0, 0, {"weapon": "base:pistol"})
		await get_tree().physics_frame
	await _wait(1.5)
	_say(blood.pools.is_empty() and blood.shown.is_empty() and one.dead, "base:blood off takes the blood away and spills no more: %d pools, %d shown, someone dead (%s) since" % [blood.pools.size(), blood.shown.size(), one.dead])
	await _same_on_guest("the rule off")
	Rules.set_value("base:blood", true)


func _same_on_guest(what: String) -> void:
	await _wait(1.5)
	var seen: Array = blood.guest_seen.get(guest, [-1, -1])
	_say(guest != 0 and int(seen[0]) == blood.shown.size() and int(seen[1]) == blood.newest(),
		"the guest shows the same blood as the host (%s): the guest %d, newest %d; the host %d, newest %d" % [what, int(seen[0]), int(seen[1]), blood.shown.size(), blood.newest()])


# --- the guest's half: say what it shows, until the host goes ---

func _guest_half() -> void:
	var waited := 0.0
	while (not main.in_game or main.local_player() == null) and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	print("BLOOD guest: in the game after %.1f s" % waited)
	var t := 0.0
	var last := -1
	while t < 240.0:
		var peer := multiplayer.multiplayer_peer
		if peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		blood.report_seen.rpc_id(1, blood.shown.size(), blood.newest())
		if blood.shown.size() != last:
			last = blood.shown.size()
			print("BLOOD guest: shows %d (newest %d)" % [last, blood.newest()])
		await _wait(0.25)
		t += 0.25
	print("BLOOD guest: done")
	get_tree().quit(0)


## A pedestrian at `offset` from the spot, facing -z. `held`: frozen where it is put.
func _person(offset: Vector3, held: bool) -> Node:
	var at := spot + offset + Vector3.UP * 0.9
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true})
	await _wait(0.3)
	if held:
		someone.freeze = true
	someone.global_transform = Transform3D(Basis(), at)
	await get_tree().physics_frame
	return someone


func _mid(someone: Node, part_name: String) -> Vector3:
	var mi := someone.figure.parts[part_name] as MeshInstance3D
	return mi.global_transform * mi.mesh.get_aabb().get_center()


func _say(ok: bool, what: String) -> void:
	print("BLOOD %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
