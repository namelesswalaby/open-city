extends Node
## Check: only so many of the police fire at a player at once (mods/base/police/response.json "fire_at_once",
## mods/base/scripts/police.gd fire_turn), and a turn passes on. How many fire at once is counted from the shots
## themselves: a shooter is firing from the first shot of their turn to the last, a stretch broken by GAP_S without
## one. On a pad 60 m over the ground, nobody else about, a god-mode player wanted at level three (two at once) with
## nine officers in a half ring 10 m off (so that a miss hits none of the others), all of whom can see them:
## F1 never more than two fire at once, and nobody fires without a turn;
## F2 the others stand where they were: nobody has come nearer than NEAR_M;
## F3 turns pass on by themselves: at least eight of the nine have fired in 18 s;
## F4 one who has a turn and dies, is floored, is told to hold fire, is put out of range, is after somebody else, or has a
##    wall put before them has lost it within LOST_S, and somebody else has it;
## F5 a level whose line gives no number has no limit (level three, its number taken out);
## F7 five police vans with their crews aboard, the player in a car: two of the five at once, and the turns pass on;
## F6 with a guest (two copies, --fire-turns-guest on the host): both wanted, four officers each: two of each four at once.
## S  --fire-turns-street=N: the real thing. Nothing is put down by the check: the player stands in the street, wanted at
##    level N (at two with a pistol out), and the police come and do what they do for STREET_S seconds after the first shot.
##    Never more at once than that level's number, and from level three at least two at once were seen.
##     godot --headless --path . tools/fire_turns.tscn -- --host
##     in the street: ... -- --host --fire-turns-street=3
##     and with a guest: ... -- --host --port=N --fire-turns-guest   and   ... -- --join=127.0.0.1 --port=N
## Ends with FIRE_TURNS: PASS or FAIL. Made faults: --turns-break=off (no limit), --turns-break=keep (never given up).

const RING := 10.0
const NEAR_M := 9.0
const LOST_S := 0.5
const MOST := 2
const GAP_S := 1.8               # (an officer's longest wait between two shots is 1.0 x 1.25 x 1.3)
const STREET_S := 40.0

var main: Node
var cops: Node
var me: Node3D
var base := Vector3.ZERO
var failed := 0
var wanted := [1]
var fired := {}                  # peer -> [[who, their turn's beginning, first shot, last shot], ...]
var shots := {}                  # officer -> shots
var bare := 0                    # shots by somebody without a turn
var level := 3                   # what everybody in `wanted` is held at
var hold_units := true           # no unit is sent: those the check puts down are all there are
var watching := false
var guest := OS.get_cmdline_user_args().has("--fire-turns-guest")


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("FIRE_TURNS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _block(at: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at
	return body


func _ring(peer: int, middle: Vector3, n: int) -> Array:
	var out := []
	for i in n:
		var o: Node = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), middle + Vector3(RING, 1.0, 0).rotated(Vector3.UP, i * deg_to_rad(160.0) / n)),
			"transient": true, "fighter": true, "armed": true, "pick": 100 + i, "nerve": 1.0})
		o.set_meta("police_unit", true)
		o.hold_fire = false
		o.go_after(peer, 300.0)
		out.append(o)
	return out


func _physics_process(_delta: float) -> void:
	if cops == null or not watching:
		return
	for peer in wanted:
		cops.heat[peer] = float(cops.response["level_at"][level - 1]) + 0.5
		cops._last_crime[peer] = cops._now()
		if hold_units:
			cops._last_unit[peer] = cops._now()
		cops.arrest[peer] = 0.0


## The turns as the police script has them ({} in a game that has none).
func _turns(peer: int) -> Dictionary:
	return cops.turns.get(peer, {}) if cops.get("turns") is Dictionary else {}


func _note(who: Node, peer: int) -> void:
	shots[who] = int(shots.get(who, 0)) + 1
	var mine: float = float(_turns(peer).get(who.get_instance_id(), -1.0))
	if mine < 0.0:
		bare += 1
	var log: Array = fired.get_or_add(peer, [])
	var now := _now()
	for i in range(log.size() - 1, -1, -1):
		if log[i][0] == who.get_instance_id():
			if log[i][1] == mine and now - float(log[i][3]) <= GAP_S:
				log[i][3] = now
				return
			break
	log.append([who.get_instance_id(), mine, now, now])


## The most who were firing at this player at once, by their shots.
func _at_once(peer: int) -> int:
	var most := 0
	for one in fired.get(peer, []):
		var n := 0
		for other in fired[peer]:
			if _over(other, one):
				n += 1
		most = maxi(most, n)
	return most


## Whether `other` was firing when `one` began. Not if their last shot was in that same tick: that is the turn passing
## from one to the other (seen once in some four runs at level two).
func _over(other: Array, one: Array) -> bool:
	return float(other[2]) == float(one[2]) or (float(other[2]) < float(one[2]) and float(other[3]) > float(one[2]))


func _fresh() -> void:
	fired.clear()
	shots.clear()
	bare = 0


func run() -> void:
	main = get_parent()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--join"):
			return                       # (the guest's half: it is there to be shot at, until the host ends)
	get_tree().create_timer(170.0).timeout.connect(func():
		print("FIRE_TURNS: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	cops = Hooks.get_node("base_police")
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:debug_menu", 1)
	me = main.local_player()
	Hooks.on("npc_fired", func(info): _note(info["entity"], int(info["at"])))
	Hooks.on("weapon_fired", func(info):        # (a police vehicle's own shot: nobody's, from just over its middle)
		if int(info.get("by", 0)) == 0 and info.get("from") is Vector3:
			for u in cops.units:
				if is_instance_valid(u["node"]) and (info["from"] as Vector3).distance_to(u["node"].global_position + Vector3.UP * 1.5) < 0.05:
					_note(u["node"], int(u["target"])))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fire-turns-street="):
			level = clampi(int(a.get_slice("=", 1)), 2, 7)
			await _street()
			_end()
			return
	base = me.global_position + Vector3(0, 60, 0)
	_block(base + Vector3.DOWN * 0.5, Vector3(120, 1, 60))
	me.teleport(base + Vector3.UP)
	main.debug_menu.god[1] = true
	if guest:
		await _two()
	else:
		await _one()
	_end()


func _end() -> void:
	print("FIRE_TURNS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _street() -> void:
	main.debug_menu.god[1] = true
	Rules.set_value("base:time_of_day", 13.0)
	hold_units = false
	if level == 2:
		me.weapon = "base:pistol"
		me.set_hands(true)
	watching = true
	var until := _now() + 75.0
	while shots.is_empty() and _now() < until:
		await get_tree().physics_frame
	await _wait(STREET_S)
	var allowed := int(cops.row_of(level).get("fire_at_once", {2: 2, 3: 2, 4: 3, 5: 4, 6: 6, 7: 8}[level]))
	var n := _at_once(1)
	if n > allowed:          # which stretches lay over one another: [who, their turn's beginning, first shot, last shot]
		for one in fired[1]:
			var over: Array = fired[1].filter(func(other): return _over(other, one))
			if over.size() > allowed:
				print("FIRE_TURNS more than allowed at %.3f: %s" % [float(one[2]), over])
	_say(not shots.is_empty() and n <= allowed and bare == 0 and (level < 3 or n >= 2), "S level %d in the street: at most %d fired at once (allowed %d), %d took a part, %d shots, %d of them without a turn; %d units sent" % [level, n, allowed, shots.size(), _total(), bare, cops.units.size()])


func _one() -> void:
	watching = true
	await _wait(1.0)
	if OS.get_cmdline_user_args().has("--fire-turns-only=vans"):
		await _cars()
		return
	var ring := _ring(1, base, 9)
	var nearest := INF
	var until := _now() + 18.0
	while _now() < until:
		await get_tree().physics_frame
		for o in ring:
			nearest = minf(nearest, Vector2(o.global_position.x - me.global_position.x, o.global_position.z - me.global_position.z).length())
	_say(_at_once(1) == MOST and bare == 0, "F1 at most %d fired at once (allowed %d), %d shots without a turn of %d" % [_at_once(1), MOST, bare, _total()])
	_say(nearest >= NEAR_M, "F2 nobody walked up to the player for want of a turn: the nearest %.1f m (at least %.1f)" % [nearest, NEAR_M])
	_say(shots.size() >= 8, "F3 turns pass on: %d of 9 have fired in 18 s (at least 8)" % shots.size())
	for how in ["dies", "is floored", "is told to hold fire", "is put out of range", "is after somebody else", "has a wall put before them"]:
		await _loses(how)
	for o in ring:
		if is_instance_valid(o):
			o.queue_free()
	# F5: the rung's number taken out, as in a mod that has none.
	var row: Dictionary = cops.row_of(3)
	var was: Variant = row.get("fire_at_once")
	row.erase("fire_at_once")
	_fresh()
	ring = _ring(1, base, 6)
	await _wait(3.0)
	_say(shots.size() == 6 and _turns(1).is_empty(), "F5 no number, no limit: %d of 6 fired within 3 s, %d turns kept" % [shots.size(), _turns(1).size()])
	if was != null:
		row["fire_at_once"] = was
	for o in ring:
		o.queue_free()
	await _cars()


## F7: the vans stand still 20 m off (nearer than 9 m from a car that has stopped, the crew would get out).
func _cars() -> void:
	me.teleport(base + Vector3(3.0, 1.0, 0))       # (not where the car is put down: it was flung off the pad)
	await _wait(0.5)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), base + Vector3.UP * 0.6), "transient": true})
	car.set_meta("spawned_by", 1)
	car.freeze = true
	await _wait(1.0)
	me.pending_vehicle = car
	car.request_enter()
	await _wait(0.5)
	for i in 5:
		var at := base + Vector3(20.0, 1.0, 0).rotated(Vector3.UP, i * deg_to_rad(160.0) / 4.0)
		var v: Node3D = main.spawn_entity({"id": "base:police_van", "xform": Transform3D(Basis(), at), "transient": true})
		v.freeze = true
		v.autopilot = true
		cops.units.append({"node": v, "target": 1, "row": cops.row_of(3), "crew_in": 4, "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": cops._now(), "met": false})
	_fresh()
	var counted := int(cops.stats["shots"])
	await _wait(12.0)
	print("FIRE_TURNS F7: %d vans still after the player, %d shots by the police script's own count" % [cops.units.size(), int(cops.stats["shots"]) - counted])
	_say(me.in_car and _at_once(1) == MOST and bare == 0 and shots.size() == 5, "F7 from their vehicles: at most %d of 5 fired at once (allowed %d), %d of them in 12 s (all five), %d shots, %d without a turn; the player in a car: %s" % [_at_once(1), MOST, shots.size(), _total(), bare, me.in_car])


func _loses(how: String) -> void:
	var until := _now() + 5.0
	var o: Node = null
	while o == null and _now() < until:
		await get_tree().physics_frame
		var have: Dictionary = _turns(1)
		if have.size() >= MOST:
			o = instance_from_id(have.keys()[-1])         # (the newest: their time is not up)
	if o == null:
		_say(false, "F4 one with a turn who %s: nobody had one" % how)
		return
	var id := o.get_instance_id()
	var wall: Node = null
	match how:
		"dies":
			o.hurt(1000.0, 0, {})
		"is floored":
			o.thrown(o.global_position + Vector3.RIGHT, Vector3.UP * 0.5, 3.0, 0.0)
		"is told to hold fire":
			o.hold_fire = true
		"is put out of range":
			o.global_position = base + Vector3(50, 1, 20)
		"is after somebody else":
			o.go_after(99, 300.0)
		"has a wall put before them":
			wall = _block(o.global_position.lerp(me.global_position, 0.15), Vector3(1.5, 4, 1.5))
	var at := _now()
	while _turns(1).has(id) and _now() - at < 2.0:
		await get_tree().physics_frame
	var lost := _now() - at
	while _turns(1).size() < MOST and _now() - at < 2.0:
		await get_tree().physics_frame
	_say(lost <= LOST_S and _now() - at <= LOST_S and not _turns(1).has(id), "F4 one with a turn who %s lost it in %.2f s and it was taken in %.2f s (within %.1f)" % [how, lost, _now() - at, LOST_S])
	if is_instance_valid(o):
		o.queue_free()
	if wall != null:
		wall.queue_free()


@rpc("authority", "reliable")
func _floor(at: Vector3) -> void:
	_block(at, Vector3(120, 1, 60))


func _two() -> void:
	var other: Node3D = null
	while other == null:
		await get_tree().physics_frame
		for p in main.players.get_children():
			if p != me:
				other = p
	var peer := int(str(other.name))
	await _wait(3.0)
	main.debug_menu.god[peer] = true
	_floor.rpc_id(peer, base + Vector3.DOWN * 0.5)      # (the guest's own machine moves the guest: it needs the pad too)
	await _wait(0.5)
	other.teleport.rpc_id(peer, base + Vector3(40, 1, 0))
	await _wait(3.0)
	var there: float = other.global_position.distance_to(base + Vector3(40, 1, 0))
	_say(there < 3.0, "the guest stands on the pad, 40 m from the host (%.1f m from the place)" % there)
	wanted = [1, peer]
	watching = true
	await _wait(1.0)
	_ring(1, base, 4)
	_ring(peer, base + Vector3(40, 0, 0), 4)
	var both := 0
	var until := _now() + 10.0
	while _now() < until:
		await get_tree().physics_frame
		if _turns(1).size() == MOST and _turns(peer).size() == MOST:
			both += 1
	_say(_at_once(1) == MOST and _at_once(peer) == MOST and both > 0 and bare == 0,
		"F6 two wanted, each their own count: at most %d at the host and %d at the guest (allowed %d each), all four at once in %d frames, %d shots without a turn of %d" % [_at_once(1), _at_once(peer), MOST, both, bare, _total()])


func _total() -> int:
	var n := 0
	for o in shots:
		n += int(shots[o])
	return n
