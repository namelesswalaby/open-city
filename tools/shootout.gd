extends Node
## Check (item 483): a police shootout downtown, staged headless, and what it leaves round one player.
## walaby's play of 0.631 (2026-12-11): at WANTED 3 downtown the game ran at 6 fps for over half a minute,
## and went on so while he lay dead on "Click to come back".
##     -- --host --shootout [--shootout-steps=MS]
## A  Alive, at three stars, 30 s (kept alive: their health is put back each second): every second it
##    counts the units and their officers, the officers left behind (strays), wrecked vehicles, loose
##    parts, people within 80 m and bodies awake, and times the step's scripts (tools/step_systems.gd).
##    It prints the counts and the dearest scripts. A step's median scripts under --shootout-steps (ms).
## B  Dead, still at three stars, 20 s, the units forgotten after the first second (room for more): no unit
##    is sent, no roadblock put down, and no officer set on the player again (the hook npc_angry).
## C  The lag recorder's look (a slow second starts one): it finishes, its words name scripts, and every
##    node has its own physics priority back after it.
##    Item 488: as heavy as walaby's: from the seventh second a blast every two seconds at a unit's vehicle
##    (combat.explode, by the player): vehicles wrecked, officers killed and cut up, parts blown off. It
##    counts bodies too, and holds: no loose part older than pileup.parts_fight_secs (and 1.5 s) in the fight,
##    nor more than parts_most.
## W  Wrecks (item 488), still wanted: a wreck behind the player goes once wreck_unseen_after is past; one in
##    front stays until wreck_seen_secs (12 s for the check) and then goes; with nobody wanted one behind stays.
## S  Strays (item 488): twelve officers left behind near the player, the units forgotten: no more than
##    strays_most stay, and those who can fight count towards the rung's headcount (fewer units sent).
##    Item 673: the peak of loose parts is the live pieces not yet queued for freeing, counted on every frame of
##    Part A after the police's clean-up (this node is processed after it), and in the third second 5 pieces over
##    parts_most are put down at once just after a half-second tick, with no hook fired (as a part from a cause no
##    hook names): only the clean-up kept each frame holds them to parts_most.
## Made faults: --police-break=dead (B must FAIL), --lagrec-break=top (C must FAIL), --police-break=parts (A),
##   --police-break=frametrim (A: the cap kept only each half second; the injected 5 over must show),
## --police-break=wrecks (W), --police-break=pileup (S),
##   --shootout-break=noparts (A: no blast, so no real part; only the made ones are there: must FAIL).
## Ends with SHOOTOUT: PASS or FAIL (n).

const StepSystems := preload("res://tools/step_systems.gd")

var main: Node
var cops: Node
var me: Node3D
var failed := 0
var steps_ceiling := 16.0
var _sampling := false                 # (item 673: Part A's every-frame count of live loose parts)
var _peak := 0
var _inject := 0                       # (pieces over parts_most still to put down, once just after a tick)
var _injected := 0
var _injected_ids := {}                # (the made pieces' ids: counted in the peak, never as blown off)
var _no_parts := false                 # (--shootout-break=noparts: no blast, so no real part comes loose)


## Item 673: run after the police's _process (a higher priority goes later), so the count is what the
## clean-up left on this frame; then, if asked, the burst for the next frame's clean-up to meet.
func _process(_delta: float) -> void:
	if not _sampling:
		return
	var live := 0
	for piece in get_tree().get_nodes_in_group("debris"):
		if is_instance_valid(piece) and not piece.is_queued_for_deletion():
			live += 1
	_peak = maxi(_peak, live)
	if _inject > 0 and bool(cops.get("fight_on")) and float(cops.get("_parts_tick")) > 0.4:
		var most := int(cops.response.get("pileup", {}).get("parts_most", 24))
		var n := maxi(most + _inject - live, _inject)
		for i in n:
			var piece := RigidBody3D.new()
			piece.freeze = true
			piece.add_to_group("debris")
			add_child(piece)
			_injected_ids[piece.get_instance_id()] = true
			piece.global_position = me.global_position + Vector3(i * 0.3, -40.0, 0)
		_injected = n
		_inject = 0


func run(m: Node) -> void:
	main = m
	process_priority = 100000              # (after the police script's _process: item 673)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shootout-steps="):
			steps_ceiling = float(a.get_slice("=", 1))
		if a == "--shootout-break=noparts":
			_no_parts = true
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:respawn_on_click", 1)      # (lying dead until a click, as walaby did)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node_or_null("base_police")
	_say(cops != null, "the police script is running")
	if cops == null:
		_end()
		return
	await _wait(8.0)                       # (the street fills)
	await _part_a()
	await _part_w()
	await _part_s()
	await _part_b()
	await _part_c()
	await _come_back()
	_end()


## Alive and looking one way (a headless host has no camera, so the view cone it shares is set here, as a
## player's screen would: core/player.gd _share_view).
func _keep_alive() -> void:
	main.combat._dead.erase(1)
	main.combat.health[1] = main.combat.max_health()
	me.view_dir = Vector3(0, -0.2, -1).normalized()
	me.view_at = me.global_position + Vector3(0, 2.5, 4.0)
	me.view_lens = Vector2(70.0, 16.0 / 9.0)


func _heat() -> void:
	cops.heat[1] = 6.5                     # three stars
	cops._last_crime[1] = cops._now()


func counts() -> Dictionary:
	var at := me.global_position
	var c := {"units": 0, "officers": 0, "strays": cops.strays.size(), "wrecks": 0, "parts": 0, "people_near": 0, "bodies": 0, "awake": 0, "after_me": 0}
	for u in cops.units:
		c["units"] += 1
		c["officers"] += u["crew"].size()
	for v in get_tree().get_nodes_in_group("vehicles"):
		if is_instance_valid(v) and bool(v.get("wrecked")):
			c["wrecks"] += 1
	c["parts"] = get_tree().get_nodes_in_group("debris").size()
	for n in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(n) and bool(n.get("dead")):
			c["bodies"] += 1
		if not is_instance_valid(n) or bool(n.get("dead")):
			continue
		if (n as Node3D).global_position.distance_to(at) < 80.0:
			c["people_near"] += 1
		if float(n.get("angry")) > 0.0 and int(n.get("foe")) == 1:
			c["after_me"] += 1
	for g in ["vehicles", "npcs", "grabbable", "debris"]:
		for b in get_tree().get_nodes_in_group(g):
			if b is RigidBody3D and not (b as RigidBody3D).sleeping and not (b as RigidBody3D).freeze:
				c["awake"] += 1
	return c


func _part_a() -> void:
	var sys: Node = StepSystems.new()
	add_child(sys)
	var most := {}
	var blasts := 0
	var wrecked := [0]
	Hooks.on("vehicle_wrecked", func(_info): wrecked[0] += 1)
	var part_seen := {}
	var part_oldest := 0.0
	_peak = 0
	_sampling = true
	for s in 30:
		_heat()
		_keep_alive()
		if s == 2:
			_inject = 5
		if s >= 6 and s % 2 == 0 and not _no_parts and _blast():
			blasts += 1
		for t in 4:
			await _wait(0.25)
			var now := Time.get_ticks_msec() / 1000.0
			var pieces := get_tree().get_nodes_in_group("debris")
			for piece in pieces:
				if _injected_ids.has(piece.get_instance_id()):
					continue
				var first := float(part_seen.get_or_add(piece.get_instance_id(), now))
				part_oldest = maxf(part_oldest, now - first)
		if s == 4:
			sys.reset()                    # (the first seconds: the units still on their way)
		var c := counts()
		for k in c:
			most[k] = maxi(int(most.get(k, 0)), int(c[k]))
		if s % 5 == 4:
			print("SHOOTOUT A %2d s: %s" % [s + 1, c])
	_sampling = false
	var part_most := _peak
	print("SHOOTOUT A put down %d loose pieces at once, no hook fired, just after a tick" % _injected)
	_say(_injected >= 5, "the burst over parts_most was put down (%d)" % _injected)
	var median: float = sys.median_ms()
	print("SHOOTOUT A most: %s; units sent %d" % [most, int(cops.stats["units_spawned"])])
	print("SHOOTOUT A step scripts: median %.2f ms, worst %.1f ms; %s" % [median, float(sys.worst["ms"]), sys.top_words(8)])
	remove_child(sys)
	sys.free()
	_say(int(most["officers"]) + int(most["units"]) > 0, "the police came (most units %d, officers %d)" % [int(most["units"]), int(most["officers"])])
	_say(median < steps_ceiling, "a step's scripts in the shootout: median %.2f ms < %.1f" % [median, steps_ceiling])
	var pile: Dictionary = cops.response.get("pileup", {})
	print("SHOOTOUT A blasts %d; loose parts seen %d, at most %d at once, the oldest %.1f s; police %s" % [blasts, part_seen.size(), part_most, part_oldest, str({"wrecks_cleared": cops.stats.get("wrecks_cleared", 0), "wrecks_faded": cops.stats.get("wrecks_faded", 0), "parts_cleared": cops.stats.get("parts_cleared", 0), "strays_capped": cops.stats.get("strays_capped", 0)})])
	_say(blasts >= 8 and wrecked[0] >= 3, "the shootout is heavy: %d blasts, %d vehicles wrecked (most %d at once, %d cleared)" % [blasts, wrecked[0], int(most["wrecks"]), int(cops.stats.get("wrecks_cleared", 0))])
	_say(part_seen.size() >= 1, "parts were blown off (%d)" % part_seen.size())
	_say(part_oldest <= float(pile.get("parts_fight_secs", 8.0)) + 1.5 and part_most <= int(pile.get("parts_most", 24)), "loose parts go sooner in a fight: the oldest %.1f s (<= %.1f), at most %d at once (<= %d)" % [part_oldest, float(pile.get("parts_fight_secs", 8.0)) + 1.5, part_most, int(pile.get("parts_most", 24))])


## A blast at a unit's vehicle that is not yet a wreck, 14 to 90 m from the player (as if they threw one).
func _blast() -> bool:
	for u in cops.units:
		var car = u["node"]
		if is_instance_valid(car) and not car.wrecked and car.global_position.distance_to(me.global_position) > 14.0 and car.global_position.distance_to(me.global_position) < 90.0:
			main.combat.explode(car.global_position + Vector3.UP * 0.5, {}, 1, "")
			return true
	for u in cops.units:                   # (no vehicle to hand: a blast among the officers on foot)
		for o in u["crew"]:
			if is_instance_valid(o) and not o.dead and o.global_position.distance_to(me.global_position) > 12.0:
				main.combat.explode(o.global_position + Vector3.UP * 0.3, {}, 1, "")
				return true
	return false


func _flat_look() -> Vector3:
	_keep_alive()
	var look: Vector3 = me.view_dir
	return Vector3(look.x, 0, look.z).normalized()


func _wreck_at(off: Vector3) -> Node3D:
	var at: Vector3 = main.ground(me.global_position + off + Vector3.UP * 0.5)
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), at), "transient": true})
	main.combat.damage(car, 100000.0, 0, {})
	return car


func _part_w() -> void:
	Rules.set_value("base:vehicle_fire", 0)          # (a burning wreck bursts first: not what is tested here)
	cops.response["pileup"]["wreck_seen_secs"] = 12.0
	_heat()
	_keep_alive()
	var look := _flat_look()
	print("SHOOTOUT W view_dir %s, view_lens %s" % [me.view_dir, me.view_lens])
	var behind := _wreck_at(-look * 50.0)
	var ahead := _wreck_at(look * 40.0)
	_say(behind.wrecked and ahead.wrecked, "two wrecks made, one behind and one in front")
	var went_behind := -1.0
	var went_ahead := -1.0
	for t in 32:
		_heat()
		_keep_alive()
		await _wait(0.5)
		if went_behind < 0.0 and (not is_instance_valid(behind) or behind.is_queued_for_deletion()):
			went_behind = (t + 1) * 0.5
		if went_ahead < 0.0 and (not is_instance_valid(ahead) or ahead.is_queued_for_deletion() or float(ahead.fade) > 0.0):
			went_ahead = (t + 1) * 0.5
	var pile: Dictionary = cops.response["pileup"]
	_say(went_behind > 0.0 and went_behind <= float(pile["wreck_unseen_after"]) + 1.5, "a wreck out of sight goes after %.0f s (went at %.1f s)" % [float(pile["wreck_unseen_after"]), went_behind])
	_say(went_ahead >= 12.0 and went_ahead <= 14.0, "a wreck in sight stays until 12 s and then goes (went at %.1f s)" % went_ahead)
	cops._forget(1)
	await _wait(0.5)
	var kept := _wreck_at(-look * 50.0)
	await _wait(8.0)
	_say(is_instance_valid(kept) and not kept.is_queued_for_deletion(), "with nobody wanted a wreck out of sight stays")
	if is_instance_valid(kept):
		kept.queue_free()


func _part_s() -> void:
	cops.units.clear()                     # (as if every unit had been taken out)
	_heat()
	var look := _flat_look()
	var side := look.cross(Vector3.UP)
	var made: Array = []
	for i in 12:
		var at: Vector3 = main.ground(me.global_position - look * 45.0 + side * (i - 6) * 1.5 + Vector3.UP * 0.5)
		var o: Node = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), at), "transient": true})
		if o != null:
			o.set_meta("police_unit", true)
			made.append(o)
			cops.strays.append([o, cops._now() + 600.0])
	var sent: int = int(cops.stats["units_spawned"]) + int(cops.stats.get("adopted", 0))
	var most_strays := 0
	for t in 10:
		_heat()
		_keep_alive()
		await _wait(1.0)
		if t >= 1:
			most_strays = maxi(most_strays, cops.strays.size())
	var sent_now: int = int(cops.stats["units_spawned"]) + int(cops.stats.get("adopted", 0)) - sent
	var pile: Dictionary = cops.response["pileup"]
	print("SHOOTOUT S %d strays made; most after a second %d; units sent in 10 s %d; strays counted %d" % [made.size(), most_strays, sent_now, int(cops.stats.get("strays_counted", 0))])
	_say(made.size() == 12 and most_strays <= int(pile["strays_most"]), "strays are capped: %d made, at most %d stay (<= %d)" % [made.size(), most_strays, int(pile["strays_most"])])
	_say(sent_now <= 1, "strays who can fight count towards the headcount: %d units sent with them standing by (3 without)" % sent_now)
	for o in made:
		if is_instance_valid(o):
			o.queue_free()
	cops.strays.clear()


func _part_b() -> void:
	main.combat.damage(me, 100000.0, 0, {})
	for i in 60:
		if main.combat.is_dead(1):
			break
		await get_tree().physics_frame
	_say(main.combat.is_dead(1), "the player is dead")
	await _wait(1.0)
	cops.units.clear()                     # (room for more: as if every unit had been taken out; their officers stay)
	var set_on := [0]
	Hooks.on("npc_angry", func(info): if int(info.get("at", 0)) == 1: set_on[0] += 1)
	var sent: int = int(cops.stats["units_spawned"])
	var blocks: int = cops.units.filter(func(u): return u.get("roadblock", false)).size()
	for s in 20:
		_heat()
		await _wait(1.0)
		if s % 5 == 4:
			print("SHOOTOUT B %2d s dead: %s" % [s + 1, counts()])
	var c := counts()
	var blocks_now: int = cops.units.filter(func(u): return u.get("roadblock", false)).size()
	_say(int(cops.stats["units_spawned"]) == sent, "no unit sent while they lie dead (%d sent)" % (int(cops.stats["units_spawned"]) - sent))
	_say(blocks_now <= blocks, "no roadblock put down while they lie dead (%d, then %d)" % [blocks, blocks_now])
	_say(int(c["after_me"]) == 0 and set_on[0] == 0, "nobody set on a dead player (%d still after them; set on them %d times)" % [int(c["after_me"]), set_on[0]])


func _part_c() -> void:
	var rec = main.lag_recorder
	var before: int = rec.looks
	rec._look_start(Time.get_ticks_usec())
	await _wait(float(rec.conf["top_secs"]) + 1.0)
	_say(rec.looks > before and str(rec.step_top).contains(".gd"), "the lag recorder's look names the scripts: %s" % str(rec.step_top).left(160))
	var banded := 0
	var stack: Array = [get_tree().root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		stack.append_array(n.get_children())
		if n.process_physics_priority >= StepSystems.BASE - 10 and n.process_physics_priority < StepSystems.BASE + 20000:
			banded += 1
	_say(banded == 0, "every node has its own physics priority back after the look (%d left in a band)" % banded)


func _come_back() -> void:
	# Part B kept adding heat while dead. Let a witness finish calling after the click.
	var incident := Time.get_ticks_usec()
	cops._share_levels()
	main.combat.ask_back.rpc_id(1)
	for i in 120:
		await get_tree().physics_frame
		if not main.combat.is_dead(1):
			break
	_say(not main.combat.is_dead(1), "the player has come back")
	_say(cops.level_of(1) == 0 and not Net.shared.get("heat", {}).has(1), "respawn clears both host and shared heat")
	cops._called({"by": 1, "incident_us": incident})
	_say(cops.level_of(1) == 0, "a late report from the previous life stays cleared")
	cops._called({"by": 1, "incident_us": Time.get_ticks_usec()})
	_say(cops.heat.has(1), "a new report still counts immediately")


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _say(ok: bool, what: String) -> void:
	print("SHOOTOUT %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("SHOOTOUT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()
