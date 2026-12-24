extends Node
## Check: only so many officers fire at a player at once (mods/base/police/response.json "fire_at_once",
## mods/base/scripts/police.gd fire_turn), and a turn passes on. On a pad 60 m over the ground, nobody else about, a
## god-mode player wanted at level three (two at once) with nine officers in a half ring 10 m off (so that a miss hits none
## of the others), all of whom can see them:
## F1 never more than two have a turn, and nobody fires without one;
## F2 the others stand where they were: nobody has come nearer than NEAR_M;
## F3 turns pass on by themselves: at least five of the nine have fired in 12 s;
## F4 one who has a turn and dies, is floored, is told to hold fire, is put out of range, is after somebody else, or has a
##    wall put before them has lost it within LOST_S, and somebody else has it;
## F5 a level whose line gives no number has no limit (level two, a line of its own in the check);
## F6 with a guest (two copies, --fire-turns-guest on the host): both wanted, four officers each: two of each four at once.
##     godot --headless --path . tools/fire_turns.tscn -- --host
##     and with a guest: ... -- --host --port=N --fire-turns-guest   and   ... -- --join=127.0.0.1 --port=N
## Ends with FIRE_TURNS: PASS or FAIL. Made faults: --turns-break=off (no limit), --turns-break=keep (never given up).

const RING := 10.0
const NEAR_M := 9.0
const LOST_S := 0.5
const MOST := 2

var main: Node
var cops: Node
var me: Node3D
var base := Vector3.ZERO
var failed := 0
var wanted := [1]
var peak := {}                   # peer -> the most turns at once
var shots := {}                  # officer -> shots
var bare := 0                    # shots by somebody without a turn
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
		cops.heat[peer] = float(cops.response["level_at"][2]) + 0.5
		cops._last_crime[peer] = cops._now()
		cops._last_unit[peer] = cops._now()        # (no unit is sent: these officers are all there are)
		cops.arrest[peer] = 0.0
		peak[peer] = maxi(int(peak.get(peer, 0)), cops.turns.get(peer, {}).size())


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
	base = me.global_position + Vector3(0, 60, 0)
	_block(base + Vector3.DOWN * 0.5, Vector3(120, 1, 60))
	me.teleport(base + Vector3.UP)
	main.debug_menu.god[1] = true
	Hooks.on("npc_fired", func(info):
		var o: Node = info["entity"]
		shots[o] = int(shots.get(o, 0)) + 1
		if not cops.turns.get(int(info["at"]), {}).has(o.get_instance_id()):
			bare += 1)
	if guest:
		await _two()
	else:
		await _one()
	print("FIRE_TURNS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _one() -> void:
	watching = true
	await _wait(1.0)
	var ring := _ring(1, base, 9)
	var nearest := INF
	var until := _now() + 12.0
	while _now() < until:
		await get_tree().physics_frame
		for o in ring:
			nearest = minf(nearest, Vector2(o.global_position.x - me.global_position.x, o.global_position.z - me.global_position.z).length())
	_say(int(peak.get(1, 0)) == MOST and bare == 0, "F1 at most %d had a turn at once (allowed %d), %d shots without one of %d" % [int(peak.get(1, 0)), MOST, bare, _total()])
	_say(nearest >= NEAR_M, "F2 nobody walked up to the player for want of a turn: the nearest %.1f m (at least %.1f)" % [nearest, NEAR_M])
	_say(shots.size() >= 5, "F3 turns pass on: %d of 9 have fired in 12 s (at least 5)" % shots.size())
	for how in ["dies", "is floored", "is told to hold fire", "is put out of range", "is after somebody else", "has a wall put before them"]:
		await _loses(how)
	for o in ring:
		if is_instance_valid(o):
			o.queue_free()
	# F5: the rung's number taken out, as in a mod that has none.
	var row: Dictionary = cops.row_of(3)
	var was: Variant = row.get("fire_at_once")
	row.erase("fire_at_once")
	shots.clear()
	ring = _ring(1, base, 6)
	await _wait(3.0)
	_say(shots.size() == 6 and cops.turns.get(1, {}).is_empty(), "F5 no number, no limit: %d of 6 fired within 3 s, %d turns kept" % [shots.size(), cops.turns.get(1, {}).size()])
	row["fire_at_once"] = was


func _loses(how: String) -> void:
	var until := _now() + 5.0
	var o: Node = null
	while o == null and _now() < until:
		await get_tree().physics_frame
		var have: Dictionary = cops.turns.get(1, {})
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
	while cops.turns.get(1, {}).has(id) and _now() - at < 2.0:
		await get_tree().physics_frame
	var lost := _now() - at
	while cops.turns.get(1, {}).size() < MOST and _now() - at < 2.0:
		await get_tree().physics_frame
	_say(lost <= LOST_S and _now() - at <= LOST_S and not cops.turns.get(1, {}).has(id), "F4 one with a turn who %s lost it in %.2f s and it was taken in %.2f s (within %.1f)" % [how, lost, _now() - at, LOST_S])
	if is_instance_valid(o):
		o.queue_free()
	if wall != null:
		wall.queue_free()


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
		if cops.turns.get(1, {}).size() == MOST and cops.turns.get(peer, {}).size() == MOST:
			both += 1
	_say(int(peak.get(1, 0)) == MOST and int(peak.get(peer, 0)) == MOST and both > 0 and bare == 0,
		"F6 two wanted, each their own count: at most %d at the host and %d at the guest (allowed %d each), all four at once in %d frames, %d shots without a turn of %d" % [int(peak.get(1, 0)), int(peak.get(peer, 0)), MOST, both, bare, _total()])


func _total() -> int:
	var n := 0
	for o in shots:
		n += int(shots[o])
	return n
