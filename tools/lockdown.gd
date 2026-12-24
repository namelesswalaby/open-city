extends Node
## Check: rung seven's force, the clear-out and then the android squad (item 485;
## mods/base/scripts/police.gd `_contain`, the Stewardship's "clear_out" and "squad" in
## mods/base/police/response.json; ambient.gd `_cleared`).
##     host:  -- --host --lockdown --port=N
##     guest: -- --join=127.0.0.1 --lockdown --port=N      (started within 30 s of the host)
## With a guest, first: the host stands 400 m off and the guest is put at rung seven.
##   G1 (guest) the lock-on cue was shown on the guest's machine, its line WANTED 7;            (=cue must FAIL)
##   H1 (host)  the clear-out is round the guest only: the guest's place is cleared, the host's is not,
##              and people are still put down round the host.
## Then the host, alone (it takes no harm: the debug menu's god mode):
##   L0 people stand round the player before (the control: there is somebody to clear);
##   L1 the clear-out: the player's place is cleared, nobody is put down within it, those near bolt,
##      and people and traffic there are taken off unseen;                                    (=clear)
##   L2 a place 400 m off is not cleared;
##   L3 no android is put down during the clear-out's seconds;
##   L4 the squad: least to most androids, each put down from..to metres off and seen by no player; (=seen)
##   L5 no road vehicle is sent at rung seven;
##   L6 an android that spots the player gives the cue;                                        (=cue)
##   L7 outrun (the player 250 m away): the androids are put down again near them;
##   L8 they are the hardest to kill and the most accurate of the ladder's people;
##   L9 the player's death ends it: the squad holds fire and is left to be cleared unseen.
## Made faults: --lockdown-break=clear, =seen, =cue. Ends with LOCKDOWN: PASS or FAIL (host), LOCKDOWN guest: PASS or FAIL.

var main: Node
var cops: Node
var amb: Node
var me: Node3D
var failed := 0


func run(m: Node) -> void:
	main = m
	if multiplayer.is_server():
		Rules.set_value("base:pedestrians", 40)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node("base_police")
	amb = Hooks.get_node_or_null("base_ambient")
	if "--roofcheck" in OS.get_cmdline_user_args():
		await _roof_check()
		return
	if "--dropcheck" in OS.get_cmdline_user_args():
		await _oxgate()
		return
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _host() -> void:
	var row: Dictionary = cops.row_of(7)
	var sq: Dictionary = row.get("squad", {})
	var co: Dictionary = row.get("clear_out", {})
	_say(not sq.is_empty() and not co.is_empty() and not row.has("vehicle"), "rung seven's row has a clear_out and a squad, and no vehicle (%s)" % [row.keys()])
	var within := float(co.get("within", 150.0))
	var after := float(sq.get("after", 12.0))
	var seven := float(cops.response["level_at"][6]) + 1.0
	if main.debug_menu != null:
		main.debug_menu.god[1] = true

	# --- a guest, if one comes ---
	var guest: Node3D = null
	var waited := 0.0
	while waited < 30.0 and guest == null:
		for p in main.players.get_children():
			if int(p.peer_id) != 1:
				guest = p
		await _wait(0.5)
		waited += 0.5
	if guest != null:
		var gid := int(guest.peer_id)
		if main.debug_menu != null:
			main.debug_menu.god[gid] = true
		await _wait(4.0)
		_move(me, guest.global_position + Vector3(400, 0, 0))
		await _wait(6.0)
		cops.heat[gid] = seven
		cops._last_crime[gid] = cops._now()
		var near_host := 0
		var t0 := _now()
		var ok_zone := true
		while _now() - t0 < 50.0 and cops.cues_seen == 0:
			await _wait(0.5)
			if _now() - t0 > 2.0:
				ok_zone = ok_zone and cops.cleared(guest.global_position) and not cops.cleared(me.global_position)
		near_host = _near(me.global_position, within)
		_say(ok_zone and near_host > 0, "H1 the clear-out is round the guest only: zone right throughout %s, people within %d m of the host (400 m off) %d, cues %d" % [ok_zone, int(within), near_host, cops.cues_seen])
		await _wait(6.0)       # (the guest sees its cue and says so)
		cops._forget(gid)
		_clear_squad()
		await _wait(2.0)
	else:
		print("LOCKDOWN no guest came (the guest's verdicts are not run)")

	# --- the host alone ---
	var t_fill := _now()
	while _now() - t_fill < 20.0 and _near(me.global_position, 60.0) < 3:
		await _wait(0.5)
	var n0 := _near(me.global_position, within)
	var n60 := _near(me.global_position, 60.0)
	looking = true          # (headless has no camera: the player is given one, looking along +x, so "seen" means something)
	_say(n0 > 0, "L0 the control: %d people within %d m before (%d within 60 m)" % [n0, int(within), n60])
	var known: Dictionary = {}
	for w in amb.walkers:
		known[w["node"].get_instance_id()] = true
	var sent0 := int(cops.stats["units_spawned"])
	var put0 := int(cops.stats.get("squad_put", 0))
	var cleared0 := int(cops.stats.get("cleared_people", 0)) + int(cops.stats.get("cleared_cars", 0))
	var bolted0 := int(cops.stats.get("bolted", 0))
	cops.heat[1] = seven
	cops._last_crime[1] = cops._now()
	var began := _now()
	var put_inside := 0
	var zone_ok := true
	var early_put := 0
	while _now() - began < after - 1.0:
		await _wait(0.25)
		if _now() - began > 1.0:
			zone_ok = zone_ok and cops.cleared(me.global_position)
		for w in amb.walkers:
			var id: int = w["node"].get_instance_id()
			if not known.has(id):
				known[id] = true
				if (w["from"] as Vector3).distance_to(me.global_position) < within - 5.0:
					put_inside += 1
		early_put = int(cops.stats.get("squad_put", 0)) - put0
	var bolted := int(cops.stats.get("bolted", 0)) - bolted0
	var taken := int(cops.stats.get("cleared_people", 0)) + int(cops.stats.get("cleared_cars", 0)) - cleared0
	_say(zone_ok and put_inside == 0 and (bolted > 0 or n60 == 0) and taken > 0,
		"L1 the clear-out: place cleared throughout %s, people put down within it %d, bolted %d (%d were within 60 m), taken off unseen %d (people %s, cars %s), within %d m now %d" % [zone_ok, put_inside, bolted, n60, taken, cops.stats.get("cleared_people", 0), cops.stats.get("cleared_cars", 0), int(within), _near(me.global_position, within)])
	_say(not cops.cleared(me.global_position + Vector3(400, 0, 0)), "L2 a place 400 m off is not cleared")
	_say(early_put == 0, "L3 no android during the clear-out's %.0f s (%d put)" % [after, early_put])

	var cues0: int = cops.cues_seen
	var t_sq := _now()
	var least := int(sq.get("least", 4))
	var most := int(sq.get("most", 6))
	while _now() - t_sq < 15.0 and _members() < int(cops.stats.get("squad_want", most)):
		await _wait(0.25)
	var puts: Array = (cops.stats.get("squad_puts", []) as Array).slice(-_members())
	var bad: Array = puts.filter(func(x): return x["seen"] or x["d"] < float(sq.get("from", 40.0)) - 1.0 or x["d"] > float(sq.get("to", 60.0)) + 1.0)
	_say(_members() >= least and _members() <= most and bad.is_empty() and puts.size() == _members(),
		"L4 the squad: %d androids (%d to %d), put at %s m, seen %s, height %s m; wrong %d; view known %s" % [_members(), least, most, puts.map(func(x): return snappedf(x["d"], 0.1)), puts.map(func(x): return x["seen"]), puts.map(func(x): return snappedf(x["rise"], 0.1)), bad.size(), me.get("view_lens")])
	_say(int(cops.stats["units_spawned"]) == sent0 and cops.units.filter(func(u): return u["target"] == 1).is_empty(), "L5 no road vehicle sent at rung seven (sent %d)" % [int(cops.stats["units_spawned"]) - sent0])
	var t_cue := _now()
	while _now() - t_cue < 40.0 and cops.cues_seen == cues0:
		await _wait(0.25)
	await _wait(0.5)
	_say(int(cops.stats.get("spotted", 0)) > 0 and cops.cues_seen > cues0, "L6 an android spotted the player and the cue was shown (spotted %d, cues %d)" % [int(cops.stats.get("spotted", 0)), cops.cues_seen - cues0])

	print("LOCKDOWN where: player %s; androids %s" % [me.global_position.snappedf(0.1), cops._squad.get(1, {}).get("members", []).map(func(o): return (o as Node3D).global_position.snappedf(0.1) if is_instance_valid(o) else null)])
	# (An android left far behind is put down again by the outrun rule, or, if the game has already
	# cleared it away for being far from every player, its place is filled near them: either way the
	# squad is back round the player, each new one put down unseen.)
	var put_before := int(cops.stats.get("squad_put", 0))
	var again0 := int(cops.stats.get("squad_again", 0))
	var from: Vector3 = me.global_position
	var away: Vector3 = me.global_position + Vector3(0, 0, 250)
	_move(me, away)
	var t_run := _now()
	var reach := float(sq.get("to", 60.0)) + 1.0
	while _now() - t_run < 15.0 and not (_members() >= least and _dists().all(func(d): return d <= reach)):
		await _wait(0.25)
	var fresh := int(cops.stats.get("squad_put", 0)) - put_before
	var latest: Array = (cops.stats.get("squad_puts", []) as Array).slice(-maxi(fresh, 1))
	_say(fresh > 0 and _members() >= least and latest.all(func(x): return x["d"] <= reach and not x["seen"]),
		"L7 outrun by %.0f m: %d put down again (%d by the outrun rule), at %s m, unseen %s; the squad now %s m off" % [from.distance_to(me.global_position), fresh, int(cops.stats.get("squad_again", 0)) - again0,
		latest.map(func(x): return snappedf(x["d"], 0.1)), latest.map(func(x): return not x["seen"]), _dists().map(func(d): return snappedf(d, 1.0))])

	var ref: Dictionary = Mods.defs.get(str(row.get("npc", "")), {})
	var hardest := true
	for r in cops.response["ladder"].slice(0, 6):
		for id in [str(r.get("npc", "")), str(r.get("androids", {}).get("npc", "")) if r.get("androids") is Dictionary else ""]:
			if id == "" or not Mods.defs.has(id):
				continue
			var d: Dictionary = Mods.defs[id]
			hardest = hardest and float(ref.get("health", 0)) > float(d.get("health", 100)) and float(ref.get("aim_spread", 4.0)) < float(d.get("aim_spread", 4.0))
	_say(hardest, "L8 the squad's kind is harder to kill and surer of aim than any lower rung's (health %s, spread %s)" % [ref.get("health"), ref.get("aim_spread")])

	var squad_nodes: Array = cops._squad.get(1, {}).get("members", []).duplicate()
	if main.debug_menu != null:
		main.debug_menu.god.erase(1)
	looking = false
	Hooks.emit("player_killed", {"id": 1, "by": 0, "weapon": ""})
	await _wait(0.6)
	var held := squad_nodes.all(func(o): return not is_instance_valid(o) or o.dead or o.hold_fire)
	_say(not cops.heat.has(1) and not cops._squad.has(1) and held and cops.clear_zones.is_empty(), "L9 death ends it: heat %s, squad kept %s, all hold fire %s, zones %d" % [cops.heat.get(1), cops._squad.has(1), held, cops.clear_zones.size()])

	print("LOCKDOWN: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


var looking := false


var full := -1.0


func _physics_process(_delta: float) -> void:
	if looking and is_instance_valid(me):
		_look()
		# (God mode alone has let the squad kill the player here: their health is kept up instead, so
		# the squad's rules are what is tested, not how long a player lasts against them.)
		if main.get("combat") != null and main.combat.health.has(1) and not main.combat.is_dead(1):
			if full < 0.0:
				full = float(main.combat.health[1])
			main.combat.health[1] = maxf(float(main.combat.health[1]), full)


## The host's player looks along +x from head height, a 70 degree lens at 16:9.
func _look() -> void:
	me.view_at = me.global_position + Vector3.UP * 1.6
	me.view_dir = Vector3(1, 0, 0)
	me.view_lens = Vector2(70.0, 16.0 / 9.0)


func _dists() -> Array:
	return (cops._squad.get(1, {}).get("members", []) as Array).filter(func(o): return is_instance_valid(o) and not o.dead).map(func(o): return (o as Node3D).global_position.distance_to(me.global_position))


func _members() -> int:
	return (cops._squad.get(1, {}).get("members", []) as Array).filter(func(o): return is_instance_valid(o) and not o.dead).size()


func _near(at: Vector3, r: float) -> int:
	return (amb.walkers as Array).filter(func(w): return is_instance_valid(w["node"]) and (w["node"] as Node3D).global_position.distance_to(at) < r).size()


func _move(p: Node3D, to: Vector3) -> void:
	p.global_position = main.ground(Vector3(to.x, 0.5, to.z)) + Vector3.UP * 1.0
	if p.get("velocity") != null:
		p.velocity = Vector3.ZERO


func _clear_squad() -> void:
	for s in cops.strays:
		if is_instance_valid(s[0]):
			s[0].queue_free()
	cops.strays.clear()


# ---------------------------------------------------------------- the guest

func _guest() -> void:
	var began := _now()
	var delivered := false
	while _now() - began < 90.0 and (cops.cues_seen == 0 or not delivered):
		var ship: Dictionary = cops.ships.get(multiplayer.get_unique_id(), {})
		if ship.get("phase") == "hover" and main.find_entity(cops.row_of(7).npc, ship.at, 12) != null:
			delivered = true
		await _wait(0.25)
		if not multiplayer.has_multiplayer_peer() or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
	_say(cops.cues_seen > 0 and cops._own_level == 7, "G1 guest: the lock-on cue shown here (%d), its line at WANTED %d" % [cops.cues_seen, cops._own_level])
	await _wait(3.0)
	_say(delivered and is_instance_valid(cops.carrier) and cops.stats.get("approach", 0) > 0 and cops.stats.get("exit", 0) > 0,
		"G2 guest saw carrier, teleport and beam fade")
	print("LOCKDOWN guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


# ---------------------------------------------------------------- helpers

func _say(ok: bool, what: String) -> void:
	print("LOCKDOWN %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


# A known flat roof above the loaded street. Exercise the real host pursuit,
# including the switch from beaming officers to dropping heavy units.
func _roof_check() -> void:
	main.debug_menu.god[1] = true
	await _wait(2)
	var street: Vector3 = me.global_position
	var here := street + Vector3.UP * 42
	var roof := StaticBody3D.new()
	var collision := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(42, 1, 42)
	collision.shape = box
	roof.add_child(collision)
	main.world.add_child(roof)
	roof.global_position = here - Vector3.UP * .5
	me.global_position = here + Vector3.UP * .2
	me.velocity = Vector3.ZERO
	await _wait(.8)
	var spec: Dictionary = cops.row_of(7).squad
	_say(cops._landing(main, here, spec, here + Vector3.RIGHT * 20.8, true) == null, "roof edge rejected")
	cops.raise_rungs(1, 0, 7, "")
	var end := _now() + 30
	var fired := false
	while _now() < end and not fired:
		await _wait(.25)
		for o in cops._squad.get(1, {}).get("members", []):
			if is_instance_valid(o) and o.shots > 0 and absf(o.global_position.y - here.y - .95) < .6:
				fired = true
	_say(fired and cops.level_of(1) == 7, "android on roof found player and fired")
	if fired:
		cops._squad[1].since = _now() - spec.carrier.heavy_after
		end = _now() + 18
		var armed := false
		while _now() < end and not armed:
			await _wait(.25)
			for o in cops._squad.get(1, {}).get("mechs", []):
				if is_instance_valid(o) and o.shots > 0 and absf(o.global_position.y - here.y - 1.6) < .6:
					armed = true
		_say(armed, "heavy touched down on roof and fired")
	cops.heat.erase(1)
	await _wait(2)
	_say(not cops._squad.has(1) and not is_instance_valid(cops.carrier), "roof pursuit cleared")
	print("ROOFCHECK: ", "PASS" if failed == 0 else "FAIL")
	get_tree().quit(0 if failed == 0 else 1)


# --solo --map=base:region --at=-6724,7950 --seed=587 --lockdown --dropcheck
# Restore the old double elevation with --lockdown-break=height.
func _oxgate() -> void:
	main.debug_menu.god[1] = true
	await _wait(2.0)
	var spec: Dictionary = cops.row_of(7).squad
	var here: Vector3 = me.global_position
	var site = cops._squad_spot(main, here, spec)
	_say(here.y > 25 and here.distance_to(Vector3(-6724, 31.4, 7950)) < 10 and site != null, "Oxgate elevated ground %s, site %s" % [here, site])
	if failed == 0:
		cops.raise_rungs(1, 0, 7, "")
		var peak := 0
		var last_ship := 0
		var taken := {}
		var car: Node3D
		var vessel: Node3D
		await _wait(2.5)
		vessel = cops.carrier
		_say(is_instance_valid(vessel) and vessel.global_position.y > here.y + spec.carrier.height + 100, "high approach before the clear-out")
		if not is_instance_valid(vessel):
			get_tree().quit(1)
			return
		for wave in range(1, 5):
			var limit := _now() + 46
			var fired := 0
			var landed := 0
			var beamed := false
			while _now() < limit and cops.level_of(1) == 7:
				await _wait(0.1)
				var ship: Dictionary = cops.ships.get(1, {})
				if not ship.is_empty() and "--frames587" in OS.get_cmdline_user_args() and not taken.has(ship.phase) and ship.elapsed >= (0.2 if ship.phase == "hover" else 0.9):
					taken[ship.phase] = true
					await _frame(ship)
				peak = maxi(peak, _members())
				fired = 0
				landed = 0
				for o in cops._squad.get(1, {}).get("members", []):
					if not is_instance_valid(o) or o.dead:
						continue
					fired += o.shots
					var h: float = o.global_position.y - main.city.height(o.global_position.x, o.global_position.z)
					if h < 2 and ship.get("phase") == "hover" and ship.get("points", []).any(func(q): return o.global_position.distance_to(q) < 3):
						beamed = true
					if absf(h - 0.95) < 0.6:
						landed += 1
				if fired > 0 and landed >= spec.least and ship.is_empty():
					break
			_say(beamed and landed >= spec.least and fired > 0 and cops.stats.get("approach", 0) > last_ship and cops.level_of(1) == 7 and main.debug_menu.god[1] and peak <= spec.most and cops.stats.units_spawned == 0,
				"wave %d beamed %s landed %d shots %d peak %d cycles %s at %s level %d" % [wave, beamed, landed, fired, peak, cops.stats.get("approach"), me.global_position, cops.level_of(1)])
			_say(cops.carrier == vessel and absf(vessel.global_position.y - me.global_position.y - spec.carrier.height) < 3, "one persistent carrier")
			last_ship = int(cops.stats.get("approach", 0))
			if failed:
				break
			if wave == 4:
				# Leave a living officer unable to fight past the grace period.
				var squad: Dictionary = cops._squad[1]
				var stuck: Node = squad.members[0]
				stuck.knocked = 60.0
				squad.progress[stuck.get_instance_id()].time -= spec.stalled
				var count: int = cops.stats.squad_put
				await _wait(7)
				_say((not is_instance_valid(stuck) or stuck.hold_fire) and cops.stats.squad_put > count and _members() <= spec.most, "stalled survivor replaced by ship")
				await _check_heavy(vessel, spec, squad)
				last_ship = int(cops.stats.get("approach", 0))
				car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), me.global_position + Vector3.RIGHT * 2), "transient": true})
				await _wait(0.6)
				me.pending_vehicle = car
				car.request_enter()
				await _wait(0.6)
				var away: Vector3 = me.global_position + Vector3(0, 0, 220)
				car.global_position = main.ground(Vector3(away.x, 1, away.z))
				var until := _now() + 16
				while _now() < until:
					await _wait(0.25)
					if cops.stats.get("approach", 0) > last_ship and _members() >= spec.least and _dists().all(func(d): return d < spec.outrun):
						break
				_say(car.driver_id == 1 and cops.stats.get("approach", 0) > last_ship and me.global_position.distance_to(away) < 20 and _members() >= spec.least and _dists().all(func(d): return d < spec.outrun), "sedan getaway, new flights %s, distances %s" % [int(cops.stats.get("approach", 0)) - last_ship, _dists()])
				break
			for o in cops._squad[1].members.duplicate():
				if is_instance_valid(o) and not o.dead:
					o.hurt(100000, 1, {})
			_say(_members() == 0, "wipe %d leaves %d" % [wave, _members()])
			if wave == 1:
				# No legal ground for a dispatch interval. It must keep trying.
				var rise: float = spec.rise
				spec.rise = -1.0
				await _wait(spec.every + 1)
				_say(_members() == 0 and not cops.ships.has(1), "no release without a site")
				spec.rise = rise
			if wave == 2:
				for i in 20:
					_move(me, me.global_position + Vector3.RIGHT * 0.6)
					await _wait(0.1)
		cops.heat.erase(1)
		await _wait(2)
		_say(not cops._squad.has(1) and cops.ships.is_empty() and cops.clear_zones.is_empty() and not is_instance_valid(vessel), "wanted loss clears carrier, beams, squad and zone")
	print("DROPCHECK: ", "PASS" if failed == 0 else "FAIL")
	get_tree().quit(0 if failed == 0 else 1)


func _check_heavy(vessel: Node3D, spec: Dictionary, squad: Dictionary) -> void:
	var cfg: Dictionary = spec.carrier
	_say(squad.mechs.is_empty() and not vessel.heavy, "ordinary androids first")
	if "--full-siege" not in OS.get_cmdline_user_args():
		squad.since = _now() - cfg.heavy_after + 1.0
	var deadline: float = squad.since + cfg.heavy_after + 62.0
	var airborne := false
	var shots := 0
	var peak := 0
	var replaced := false
	var removed := false
	var pictured := false
	var landed_at := -1.0
	var captured_bay := false
	var struck: Node
	var shots_before := 0
	var frames := "--frames587" in OS.get_cmdline_user_args()
	while _now() < deadline and not failed:
		await _wait(.1)
		if cops.carrier != vessel or cops.level_of(1) != 7 or squad.mechs.size() > int(cfg.limit):
			_say(false, "carrier, heat or heavy cap lost")
			break
		peak = maxi(peak, squad.mechs.size())
		for o in squad.mechs:
			if not is_instance_valid(o) or o.dead:
				continue
			var height: float = o.global_position.y - main.city.height(o.global_position.x, o.global_position.z)
			if height > 70:
				airborne = true
				if frames and not captured_bay and height > 125 and height < 150:
					captured_bay = true
					await _picture(o.global_position + Vector3(6, -5, 7), o.global_position + Vector3.UP * 2, "launch")
				if o.shots > 0 or _now() - squad.since < cfg.heavy_after:
					_say(false, "early drop or airborne fire")
			elif height < 2.5 and o.figure != null:
				if landed_at < 0:
					landed_at = _now()
					_say(absf(1.735 * o.figure.size.y - 3.2) < .05, "mech figure fits 3.2 m capsule")
				shots = maxi(shots, o.shots)
				if not pictured and o.shots > 0 and o.drawn != "" and _now() - landed_at > 1.0:
					pictured = true
					var head: Node3D = o.figure.parts.get("head")
					_say(o.knocked <= 0 and not o.limp and is_instance_valid(head) and head.global_position.y > o.global_position.y + .8,
						"mech upright and armed after touchdown")
					var front: Vector3 = ((me.global_position - o.global_position) * Vector3(1, 0, 1)).normalized()
					struck = o
					shots_before = o.shots
					var before: float = o.health
					main.combat.explode(o.global_position + Vector3.UP * .45 + front * .78, {}, 1, "base:grenade_launcher")
					_say(not o.dead and o.health < before and o.health > before * .97 and o.lost == "",
						"launcher to the chest, health %.0f to %.0f" % [before, o.health])
					if not frames or failed:
						continue
					await _picture(o.global_position + front * 3.6 + front.cross(Vector3.UP) * 1.6, o.global_position, "mech")
					await _wait(.75)
					if is_instance_valid(o):
						await _picture(o.global_position + front * 4.5 - front.cross(Vector3.UP) * 3, o.global_position, "mech_side")
		if not removed and peak == cfg.limit and is_instance_valid(struck) and struck.shots > shots_before and cops.stats.get("heavy_landed", 0) >= 2:
			_say(not struck.dead and struck.knocked <= 0, "same mech still firing after direct hit")
			_check_armor(struck)
			removed = true
		if removed and cops.stats.get("heavy_landed", 0) >= 3:
			replaced = true
			break
	_say(airborne and pictured and shots > 0 and peak == cfg.limit and replaced and vessel.opening > .99,
		"heavy drop airborne %s, shots %d, peak %d, landed %d, replacement %s" % [airborne, shots, peak, cops.stats.get("heavy_landed", 0), replaced])


# The first burst above includes the real blast, impulse and body-part lookup.
# Count more full-power hits without setting off dozens of explosions in one frame.
func _check_armor(o: Node) -> void:
	var power: float = main.combat.weapons["base:grenade_launcher"].blast.damage
	var hits := 0
	for part in ["head", "forearm_r", "shin_l", "torso"]:
		var mesh: MeshInstance3D = o.figure.parts[part]
		var at := mesh.to_global(mesh.mesh.get_aabb().get_center())
		var count := 70 if part == "torso" else 4
		for i in count:
			main.combat.damage(o, power, 1, {"weapon": "base:grenade_launcher", "at": at, "blast": true, "pulp": at})
			hits += 1
			if o.dead:
				break
			if o.legless or o.lost != "" or o._stun > 0:
				_say(false, "disarmed, disabled or stunned at hit %d" % hits)
				return
		if o.dead:
			break
	_say(hits >= 50 and o.dead, "armor held through sustained fire then failed after %d more launcher hits" % hits)


func _frame(ship: Dictionary) -> void:
	if ship.phase == "approach":
		await _picture(me.global_position + Vector3(165, 3, -220), cops.carrier.global_position - Vector3.UP * 17, "carrier")
	else:
		await _picture(ship.at + Vector3(12, 3, 15), ship.at + Vector3.UP * 1.8, "beam_" + str(ship.phase))


func _picture(from: Vector3, target: Vector3, file: String) -> void:
	var old := get_viewport().get_camera_3d()
	var camera := Camera3D.new()
	add_child(camera)
	camera.global_position = from
	camera.look_at(target)
	camera.make_current()
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://orbit596_%s.png" % file)
	old.make_current()
	camera.queue_free()
