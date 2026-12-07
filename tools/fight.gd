extends Node
## Development tool: fighting by hand, tried on a stage built for it.
##     -- --host --fight        (needs no window)
## The stage is a floor high in the air. The host's own player, fists up, is put in front
## of people who stand still to be hit (and one who fights): the combination (two punches
## and a kick that floors), the window it must be thrown inside, the blow at someone down,
## the blow thrown at a run, the guard (what it takes off a blow, from where, and when it
## is open), their guard (someone in a fight blocks a hand blow from in front: P65), and lock-on (who it picks, turning to them, blows going to them, letting go).
## Then the things to hit with: a bat (its own combination, reach and guard) and a knife
## (a cut that bleeds for a while, and one blow in the back of someone who does not know).
## Prints one FIGHT line per check and ends with FIGHT: PASS or FAIL.

const Movement := preload("res://core/movement.gd")

const FLOOR := 60.0
const AT := Vector3(300.0, 0.0, 300.0)

var main: Node
var me: Node3D
var combat: Node
var failed := 0
var _moves: Array = []           # each blow of ours the host resolved: [move, hits]
var _hurts: Array = []           # each hurt done to someone: [their name, amount]
var _blocked: Array = []
var _locks: Array = []
var _struck: Array = []          # blows thrown at us by someone: hits


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	combat = main.combat
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:stamina", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Hooks.on("weapon_fired", func(info):
		if info.by == me.peer_id:
			_moves.append([str(info.move), int(info.hits)]))
	Hooks.on("npc_hurt", func(info): _hurts.append([str(info.entity.name), float(info.amount)]))
	Hooks.on("player_blocked", func(info): _blocked.append(info))
	Hooks.on("player_locked_on", func(info): _locks.append(str(info.target.name) if info.target != null else ""))
	Hooks.on("npc_struck", func(info): _struck.append(int(info.hits)))
	var fists: String = combat.bare
	var def: Dictionary = combat.weapons[fists]
	var steps: Array = def["combo"]
	var base: float = float(def["damage"])
	var every: float = 1.0 / float(def["rate"]) + 0.05
	_box(Vector3(0, -0.5, 0), Vector3(140, 1, 140))
	await _wait(0.3)
	me.weapon = fists

	# 1. The combination: three blows inside the window are two punches and a kick; the kick floors.
	await _stand(Vector3(0, 0, 0))
	var dummy: Node3D = await _someone(Vector3(0, 0, -1.3), false)
	var down_after: Array = []
	for i in 2:
		combat.pull_trigger(fists, dummy.global_position)
		await _wait(every)
		down_after.append(dummy.knocked > 0.0)
	await _wait(float(def["combo_window"]) + 0.3)             # too long: the next blow starts again
	for i in 3:
		combat.pull_trigger(fists, dummy.global_position)
		await _wait(float(steps[i].get("wait", every)) + 0.05 if steps[i].has("wait") else every)
		down_after.append(dummy.knocked > 0.0)
	var combo_moves: Array = _moves.map(func(b): return b[0])
	var combo_cost: Array = _hurts.map(func(h): return snappedf(h[1], 0.1))
	_say(combo_moves == ["c0", "c1", "c0", "c1", "c2"] and down_after == [false, false, false, false, true] and _hurts.size() == 5
			and _hurts[0][1] > 0.0 and _hurts[0][1] <= base and is_equal_approx(_hurts[1][1], _hurts[0][1]) and absf(_hurts[4][1] / _hurts[0][1] - float(steps[2]["damage"])) < 0.01 and dummy.limp,
		"blows %.2f s apart are a combination, and a pause of %.1f s starts it again: moves %s, costing %s (a punch is %.0f before the part of the body it lands on is counted, the kick x%.1f); down after each: %s" % [
			every, float(def["combo_window"]) + 0.3, combo_moves, combo_cost, base, steps[2]["damage"], down_after])

	# 2. Someone down: the blow that lands on them is the ground move, whatever was thrown.
	await _wait(0.6)
	var seen := _moves.size()
	combat.pull_trigger(fists, dummy.global_position)
	await _wait(0.3)
	_say(_moves.size() == seen + 1 and _moves[-1] == ["ground", 1] and absf(_hurts[-1][1] / _hurts[0][1] - float(def["ground"]["damage"])) < 0.01 and dummy.limp,
		"a blow at someone lying down is the move '%s' and costs %.1f (x%.1f)" % [_moves[-1][0], _hurts[-1][1], def["ground"]["damage"]])
	dummy.queue_free()

	# 3. At a run: the blow is the running move, and it floors.
	await _stand(Vector3(20, 0, 0))
	var runner_dummy: Node3D = await _someone(Vector3(20, 0, -9.0), false)
	seen = _moves.size()
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	await _until(func(): return me.global_position.distance_to(runner_dummy.global_position) < 2.2, 4.0)
	var speed_then := Vector2(me.velocity.x, me.velocity.z).length()
	var host_saw: float = combat.speed_seen(me.peer_id)
	combat.pull_trigger(fists, runner_dummy.global_position)
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	await _wait(0.3)
	_say(_moves.size() == seen + 1 and _moves[-1] == ["running", 1] and absf(_hurts[-1][1] / _hurts[0][1] - float(def["running"]["damage"])) < 0.01 and runner_dummy.knocked > 0.0 and absf(host_saw - speed_then) < 0.5,
		"a blow thrown at %.1f m/s (the host saw %.1f; a running blow is from %.1f) is the move '%s', costs %.1f (x%.1f) and floors (%s)" % [
			speed_then, host_saw, def["running"]["speed"], _moves[-1][0], _hurts[-1][1], def["running"]["damage"], runner_dummy.knocked > 0.0])
	runner_dummy.queue_free()

	# 4. The guard, by the numbers: a 20-point blow from a hand, from different sides, guard up and down.
	await _stand(Vector3(40, 0, 0))
	var block: Dictionary = def["block"]
	var ahead := Vector3(0, 0, -1.5)
	var costs := {}
	costs["no guard"] = await _blow(fists, ahead)
	me.guard(true)
	await _wait(0.2)
	var guard_stance: String = me.stance
	var guard_pose: String = me.figure.pose if me.figure else "?"
	costs["front"] = await _blow(fists, ahead)
	costs["50 degrees off"] = await _blow(fists, ahead.rotated(Vector3.UP, deg_to_rad(50.0)))
	costs["70 degrees off"] = await _blow(fists, ahead.rotated(Vector3.UP, deg_to_rad(70.0)))
	costs["behind"] = await _blow(fists, -ahead)
	costs["a bullet"] = await _blow("base:pistol", ahead)
	combat.pull_trigger(fists, me.global_position + Vector3(0, 3, 0))          # a blow of our own: the guard is open for a moment
	await get_tree().physics_frame
	costs["just after our own blow"] = await _blow(fists, ahead)
	await _wait(float(block["open"]) + 0.1)
	costs["a moment later"] = await _blow(fists, ahead)
	Input.action_press("move_fwd")
	await _wait(0.6)
	var guard_pace := Vector2(me.velocity.x, me.velocity.z).length()
	Input.action_release("move_fwd")
	me.guard(false)
	await _wait(0.2)
	var kept: float = 20.0 * float(block["takes"])
	_say(guard_stance == "block" and guard_pose == str(block["pose"]) and me.stance == "" and is_equal_approx(costs["no guard"], 20.0) and is_equal_approx(costs["front"], kept) and is_equal_approx(costs["50 degrees off"], kept)
			and is_equal_approx(costs["70 degrees off"], 20.0) and is_equal_approx(costs["behind"], 20.0) and is_equal_approx(costs["a bullet"], 20.0)
			and is_equal_approx(costs["just after our own blow"], 20.0) and is_equal_approx(costs["a moment later"], kept) and _blocked.size() == 3
			and absf(guard_pace - float(Movement.conf()["walk"]) * float(Movement.conf()["guard"]["speed"])) < 0.15,
		"the guard (stance '%s', pose '%s'): what a 20-point blow costs: %s; it was told %d times; walking with it up is %.2f m/s; down again, stance '%s'" % [guard_stance, guard_pose, costs, _blocked.size(), guard_pace, me.stance])

	# 5. The guard needs something to block with: not with a pistol in hand.
	me.weapon = "base:pistol"
	await _wait(0.1)
	me.guard(true)
	await _wait(0.2)
	var gun_stance: String = me.stance
	me.guard(false)
	me.weapon = fists
	await _wait(0.1)
	_say(gun_stance == "", "with a pistol in hand the guard does not go up (stance '%s')" % gun_stance)

	# 6. Lock-on: the guard turns to the nearest person ahead, not to a nearer one off to the side.
	await _stand(Vector3(60, 0, 0))
	var ahead_one: Node3D = await _someone(Vector3(60 - 1.4, 0, -4.0), false)       # about 19 degrees off straight ahead
	var side_one: Node3D = await _someone(Vector3(60 + 2.5, 0, 0.4), false)        # nearer, but about 100 degrees off
	_locks.clear()
	me.guard(true)
	await _wait(0.6)
	var first_lock: String = str(me.locked.name) if me.locked != null else ""
	var off_first := _off(ahead_one)
	ahead_one.global_position += Vector3(4.0, 0, 0)                               # they move: the guard follows
	await _wait(0.6)
	var off_moved := _off(ahead_one)
	seen = _moves.size()
	me.global_position = ahead_one.global_position + Vector3(0, -0.85 + 0.03, 1.6)   # step up to them
	await _wait(0.3)
	me._fire()                                                                    # no crosshair on this machine: the blow goes where the guard faces
	await _wait(0.3)
	var lock_blow: Array = _moves[-1] if _moves.size() > seen else ["none", 0]
	combat.damage(ahead_one, 5000.0)                                              # they are down for good: the guard lets go, and finds nobody in its arc
	await _wait(0.4)
	var after_death: String = str(me.locked.name) if me.locked != null and is_instance_valid(me.locked) else ""
	me.guard(false)
	await _wait(0.2)
	_say(first_lock == str(ahead_one.name) and off_first < 3.0 and off_moved < 3.0 and lock_blow[1] == 1 and after_death == "" and me.locked == null and me.stance == ""
			and _locks.size() >= 2 and _locks[0] == str(ahead_one.name) and _locks[-1] == "",
		"lock-on: the guard went up at '%s' (the one ahead is '%s', the nearer one to the side '%s'), facing them within %.1f degrees, and %.1f after they moved 4 m; a blow with no crosshair landed on them (%s); once they were dead it let go ('%s'); said: %s" % [
			first_lock, ahead_one.name, side_one.name, off_first, off_moved, lock_blow, after_death, _locks])

	# 7. With the rule off the guard only blocks.
	Rules.set_value("base:lock_on", 0)
	me.rotation.y = 0.0
	var side_two: Node3D = await _someone(Vector3(60, 0, -3.0) + Vector3(me.global_position.x - AT.x - 60, 0, me.global_position.z - AT.z), false)
	me.guard(true)
	await _wait(0.4)
	var ruled_stance: String = me.stance
	var ruled_lock: bool = me.locked != null
	me.guard(false)
	Rules.set_value("base:lock_on", 1)
	await _wait(0.2)
	_say(ruled_stance == "block" and not ruled_lock, "with the rule Lock-on off the guard goes up (stance '%s') and faces nobody (%s)" % [ruled_stance, not ruled_lock])
	side_one.queue_free()
	side_two.queue_free()
	ahead_one.queue_free()

	# 8. A real fight: someone who hits back, first with the guard down, then with it up.
	await _stand(Vector3(-40, 0, 0))
	combat.heal(me.peer_id)
	var fighter: Node3D = await _someone(Vector3(-40, 0, -3.0), true)
	fighter.freeze = false
	fighter._provoked(me.peer_id, {"weapon": fists})
	_struck.clear()
	_blocked.clear()
	await _until(func(): return _struck.filter(func(h): return h > 0).size() >= 2, 8.0)
	var open_lost: float = combat.max_health() - combat.health_of(me.peer_id)
	var open_blows: int = _struck.filter(func(h): return h > 0).size()
	combat.heal(me.peer_id)
	me.guard(true)
	await _wait(0.3)
	var faced: bool = me.locked == fighter
	_struck.clear()
	await _until(func(): return _blocked.size() >= 2, 8.0)
	var guard_lost: float = combat.max_health() - combat.health_of(me.peer_id)
	var guard_blows: int = _blocked.size()
	me.guard(false)
	_say(open_blows >= 2 and guard_blows >= 2 and faced and open_lost > 0.0 and absf(guard_lost / guard_blows - open_lost / open_blows * float(block["takes"])) < 0.6,
		"someone who hits back: with the guard down %d blows cost %.1f; with it up (it faced them: %s) %d blows cost %.1f, a blow each of %.2f against %.2f" % [
			open_blows, open_lost, faced, guard_blows, guard_lost, guard_lost / maxf(1, guard_blows), open_lost / maxf(1, open_blows)])

	fighter.queue_free()
	me.guard(false)
	combat.heal(me.peer_id)
	await _wait(0.3)

	# 8b. Their guard (P65): someone in a fight blocks a hand blow from in front, not from behind,
	# not a bullet, not just after their own blow, not a move that floors; a real punch of ours too.
	await _stand(Vector3(-40, 0, 20))
	var blocker: Node3D = await _someone(Vector3(-40, 0, 20 - 1.4), true)
	blocker.freeze = false
	blocker.blocks = 1.0
	blocker._provoked(me.peer_id, {"weapon": fists})
	var parried: Array = []
	Hooks.on("npc_blocked", func(info): parried.append([str(info.entity.name), int(info.by), float(info.took)]))
	var pose_shown := ""
	await _wait(0.6)
	var kept_npc: float = 20.0 * float(block["takes"])
	var npc_costs := {}
	for case in [["front", Vector3(0, 0, 1.5), fists, false, false], ["behind", Vector3(0, 0, -1.5), fists, false, false],
			["a bullet", Vector3(0, 0, 1.5), "base:pistol", false, false], ["just after their blow", Vector3(0, 0, 1.5), fists, true, false],
			["ours", Vector3.ZERO, fists, false, false], ["a move that floors", Vector3(0, 0, 1.5), fists, false, true]]:
		blocker._next_strike = 1.0e9                 # (they throw no blow of their own meanwhile)
		blocker._stun = 0.0
		blocker._last_strike = Time.get_ticks_msec() / 1000.0 if case[3] else -10.0
		var h0: float = blocker.health
		var guard_then: bool = blocker.guard
		if case[0] == "ours":
			# a real punch of ours, thrown from in front of them
			me.global_position = blocker.global_position + blocker.global_basis.z * 1.3 + Vector3(0, -0.85 + 0.03, 0)
			await get_tree().physics_frame
			blocker._next_strike = 1.0e9
			blocker._stun = 0.0
			h0 = blocker.health
			guard_then = blocker.guard
			combat.pull_trigger(fists, blocker.global_position)
			await get_tree().physics_frame
			await get_tree().physics_frame
			pose_shown = blocker.figure.pose if blocker.figure else "?"
		else:
			combat.damage(blocker, 20.0, 0, {"weapon": case[2], "from": blocker.global_position + blocker.global_basis * case[1] + Vector3.UP, "floors": case[4]})
		npc_costs[case[0]] = [snappedf(h0 - blocker.health, 0.01), guard_then]
		await _wait(0.5)
	var ours_kept: float = base * float(block["takes"])
	_say(npc_costs["front"][1] and is_equal_approx(npc_costs["front"][0], kept_npc) and is_equal_approx(npc_costs["behind"][0], 20.0) and is_equal_approx(npc_costs["a bullet"][0], 20.0)
			and is_equal_approx(npc_costs["just after their blow"][0], 20.0) and is_equal_approx(npc_costs["a move that floors"][0], 20.0)
			and absf(npc_costs["ours"][0] - ours_kept) < 0.02 and blocker.parries == 2 and parried.size() == 2 and is_equal_approx(parried[0][2], kept_npc) and parried[1][1] == me.peer_id
			and pose_shown == str(block["pose"]) and blocker.knocked > 0.0,
		"their guard: what a blow costs someone in a fight [cost, fists up], 20 points but ours (a punch, %.1f): %s; %d told blocked, the last by %s; the pose shown '%s'; floored by the move that floors: %s" % [
			base, npc_costs, parried.size(), parried[-1][1] if parried.size() > 0 else "nobody", pose_shown, blocker.knocked > 0.0])
	blocker.queue_free()
	var punch_cost: float = _hurts[0][1]           # the first punch of all: the same part of the body is hit below

	# 9. A bat: a combination of its own, harder than a fist, a longer reach, and a better guard.
	var bat := "base:bat"
	var bat_def: Dictionary = combat.weapons[bat]
	var bat_steps: Array = bat_def["combo"]
	var bat_every: float = 1.0 / float(bat_def["rate"]) + 0.05
	me.weapon = bat
	await _stand(Vector3(0, 0, 40))
	var bat_dummy: Node3D = await _someone(Vector3(0, 0, 40 - 1.3), false)
	bat_dummy.stands_blows = 100000.0              # (so that only a blow that floors puts them down)
	var bat_hurts_from := _hurts.size()
	var bat_moves_from := _moves.size()
	var bat_down: Array = []
	for i in 3:
		combat.pull_trigger(bat, bat_dummy.global_position)
		await _wait(float(bat_steps[i]["wait"]) + 0.05 if bat_steps[i].has("wait") else bat_every)
		bat_down.append(bat_dummy.knocked > 0.0)
	var bat_moves: Array = _moves.slice(bat_moves_from).map(func(b): return b[0])
	var bat_costs: Array = _hurts.slice(bat_hurts_from).map(func(h): return h[1])
	var bat_ratio: float = float(bat_def["damage"]) / base
	var bat_ok: bool = bat_moves == ["c0", "c1", "c2"] and bat_down == [false, false, true] and bat_costs.size() == 3
	if bat_ok:
		for i in 3:
			bat_ok = bat_ok and absf(bat_costs[i] / punch_cost - bat_ratio * float(bat_steps[i].get("damage", 1.0))) < 0.02
	await _stand(Vector3(20, 0, 40))
	var far_dummy: Node3D = await _someone(Vector3(20, 0, 40 - 2.75), false)
	far_dummy.stands_blows = 100000.0
	await _wait(0.6)
	var reach_from := _moves.size()
	me.weapon = fists
	combat.pull_trigger(fists, far_dummy.global_position)
	await _wait(every)
	me.weapon = bat
	combat.pull_trigger(bat, far_dummy.global_position)
	await _wait(bat_every)
	var reach_hits: Array = _moves.slice(reach_from).map(func(b): return b[1])
	me.guard(true)
	await _wait(0.2)
	var bat_guard_stance: String = me.stance
	var bat_guard_pose: String = me.figure.pose if me.figure else "?"
	var bat_guard_cost: float = await _blow(fists, Vector3(0, 0, -1.5))
	me.guard(false)
	await _wait(0.2)
	_say(bat_ok and reach_hits == [0, 1] and bat_guard_stance == "block" and bat_guard_pose == str(bat_def["block"]["pose"]) and is_equal_approx(bat_guard_cost, 20.0 * float(bat_def["block"]["takes"])),
		"a bat: moves %s cost %s (a punch on the same spot cost %.1f; the bat is x%.2f, its steps x%s), down after each: %s; at 2.75 m a fist lands %d times and the bat %d; its guard (stance '%s', pose '%s') lets %.1f of a 20-point blow through" % [
			bat_moves, bat_costs.map(func(c): return snappedf(c, 0.1)), punch_cost, bat_ratio, bat_steps.map(func(st): return st.get("damage", 1.0)), bat_down,
			reach_hits[0] if reach_hits.size() > 0 else -1, reach_hits[1] if reach_hits.size() > 1 else -1, bat_guard_stance, bat_guard_pose, bat_guard_cost])
	bat_dummy.queue_free()
	far_dummy.queue_free()

	# 10. A knife cuts: the one hit goes on bleeding for a while, then stops. A player too, but not through a guard.
	var knife := "base:knife"
	var knife_def: Dictionary = combat.weapons[knife]
	var cut: Dictionary = knife_def["bleeds"]
	Rules.set_value("base:bleeding", 1)
	me.weapon = knife
	await _stand(Vector3(40, 0, 40))
	var cut_dummy: Node3D = await _someone(Vector3(40, 0, 40 - 1.3), false)
	cut_dummy.stands_blows = 100000.0
	await _wait(0.4)
	combat.pull_trigger(knife, cut_dummy.global_position)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var cut_blow: float = _hurts[-1][1]
	var cut_health: float = cut_dummy.health
	await _wait(2.0)
	var cut_two: float = cut_health - cut_dummy.health
	await _wait(float(cut["time"]) - 2.0 + 0.4)
	var cut_all: float = cut_health - cut_dummy.health
	await _wait(1.0)
	var cut_later: float = cut_health - cut_dummy.health
	combat.heal(me.peer_id)
	var dead_then: bool = combat._dead.has(me.peer_id)
	combat.damage(me, 10.0, 0, {"weapon": knife, "from": me.global_position + Vector3(0, 1, -1.5), "bleeds": {"rate": 4.0, "time": 2.0}})
	await get_tree().physics_frame
	var own_first: float = combat.max_health() - combat.health_of(me.peer_id)
	await _wait(3.2)
	var own_cut: float = combat.max_health() - combat.health_of(me.peer_id)
	combat.heal(me.peer_id)
	me.weapon = fists
	me.guard(true)
	await _wait(0.25)
	combat.damage(me, 10.0, 0, {"weapon": knife, "from": me.global_position + Vector3(0, 1, -1.5), "bleeds": {"rate": 4.0, "time": 2.0}})
	await _wait(1.3)
	var guarded_cut: float = combat.max_health() - combat.health_of(me.peer_id)
	me.guard(false)
	Rules.set_value("base:bleeding", 0)
	var cut_rate: float = float(cut["rate"])
	_say(absf(cut_blow / punch_cost - float(knife_def["damage"]) / base) < 0.02 and absf(cut_two - cut_rate * 2.0) < 0.4 and absf(cut_all - cut_rate * float(cut["time"])) < 0.6 and absf(cut_later - cut_all) < 0.01
			and own_cut > 15.9 and own_cut < 18.1 and is_equal_approx(guarded_cut, 10.0 * float(block["takes"])),
		"a knife: the cut cost %.1f (x%.2f of a punch) and then bled %.1f in 2 s, %.1f in all over its %.0f s, and no more after (%.1f); a player cut for 10 and bleeding 4 a second for 2 s lost %.1f (%.1f at once; dead before it: %s; stance '%s'); with the guard up, %.2f and no bleeding" % [
			cut_blow, cut_blow / punch_cost, cut_two, cut_all, cut["time"], cut_later, own_cut, own_first, dead_then, me.stance, guarded_cut])
	cut_dummy.queue_free()

	# 11. From behind, with a knife, on someone who does not know: one blow. Not from the front, not on someone angry, not with a bat.
	me.weapon = knife
	var back_one: Node3D = await _someone(Vector3(60, 0, 40 - 1.3), false)
	var front_one: Node3D = await _someone(Vector3(64, 0, 40 - 1.3), false)
	var angry_one: Node3D = await _someone(Vector3(68, 0, 40 - 1.3), false)
	var bat_one: Node3D = await _someone(Vector3(72, 0, 40 - 1.3), false)
	for who in [back_one, front_one, angry_one, bat_one]:
		who.health = 100.0
		who.stands_blows = 100000.0
	for who in [back_one, angry_one, bat_one]:
		who.rotation.y = PI                          # (facing away from us)
	angry_one.angry = 60.0
	var behind_from := _moves.size()
	var behind_dead: Array = []
	var behind_spots := [[60, back_one, knife], [64, front_one, knife], [68, angry_one, knife], [72, bat_one, bat]]
	for spot in behind_spots:
		me.weapon = spot[2]
		await _stand(Vector3(spot[0], 0, 40))
		await _wait(0.9)
		combat.pull_trigger(spot[2], spot[1].global_position)
		await _wait(0.3)
		behind_dead.append(spot[1].dead)
	var behind_moves: Array = _moves.slice(behind_from).map(func(b): return b[0])
	_say(behind_moves == ["behind", "c0", "c0", "c0"] and behind_dead == [true, false, false, false],
		"a knife in the back of someone who does not know is the move '%s' and kills (%s); from the front it is '%s' (dead: %s), on someone angry '%s' (%s), and a bat from behind '%s' (%s)" % [
			behind_moves[0] if behind_moves.size() > 0 else "?", behind_dead[0], behind_moves[1] if behind_moves.size() > 1 else "?", behind_dead[1],
			behind_moves[2] if behind_moves.size() > 2 else "?", behind_dead[2], behind_moves[3] if behind_moves.size() > 3 else "?", behind_dead[3]])

	print("FIGHT: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


## A 20-point blow at our player from `from` (relative to them), with this weapon: what it cost.
func _blow(weapon: String, from: Vector3) -> float:
	combat.heal(me.peer_id)
	var before: float = combat.health_of(me.peer_id)
	combat.damage(me, 20.0, 0, {"weapon": weapon, "from": me.global_position + from + Vector3.UP})
	await get_tree().physics_frame
	return snappedf(before - combat.health_of(me.peer_id), 0.01)


## How many degrees off facing this person our player is.
func _off(who: Node3D) -> float:
	var to: Vector3 = who.global_position - me.global_position
	to.y = 0.0
	return rad_to_deg((-me.global_basis.z).angle_to(to))


## Someone standing on the stage at this spot. Not a fighter: frozen where they stand, to be hit.
func _someone(spot: Vector3, fights: bool) -> Node3D:
	var at := AT + Vector3(spot.x, FLOOR + 0.85 + 0.05, spot.z)
	var who: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "fighter": fights})
	await _wait(0.3)
	who.health = 1000.0
	if not fights:
		who.freeze = true
	return who


func _stand(spot: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	me.guard(false)
	me.stance = ""
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0
	me.global_position = AT + Vector3(spot.x, FLOOR + spot.y + 0.03, spot.z)
	for i in 14:
		await get_tree().physics_frame


func _box(center: Vector3, size: Vector3) -> StaticBody3D:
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
	body.global_position = AT + Vector3(center.x, FLOOR + center.y, center.z)
	return body


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("FIGHT ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
