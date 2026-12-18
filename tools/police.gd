extends Node
## Development tool: the police (mods/base/scripts/police.gd), from a crime to the army.
##     -- --host --police
## The wanted ladder is read and checked; a player wanted a little is arrested by an
## officer on foot, not shot and not touched by a car; units arrive from different
## places and never beside a wreck; wanted more, the officers fire; a crew leaves a
## vehicle that is shot up or wrecked; killing an officer makes it worse; at five it is
## soldiers in a truck; the siren goes while they chase; and some ordinary people carry
## a gun and use it. Ends with POLICE: PASS or FAIL.

const Figure := preload("res://core/figure.gd")

var main: Node
var cops: Node
var failed := 0
var held_most := 0
var fired := 0
var busted := 0
var officer_killed := 0
var out_events: Array = []
var ran_down: Array = []
var stirred: Array = []          # every vehicle that is not a unit and began to move, and what was about (for the run-over)
var _stirring: Dictionary = {}
var _wreck_name := ""
var dir := ""                  # pictures go here (windowed runs only)
var _held_pictured := false
var _broken := 0                 # things broken or wrecked (the breaking cases)


func run(m: Node) -> void:
	main = m
	cops = Hooks.get_node("base_police")
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	if DisplayServer.get_name() != "headless":
		get_window().size = Vector2i(1280, 720)
		dir = ProjectSettings.globalize_path("res://.test/police")
		DirAccess.make_dir_recursive_absolute(dir)
	Net.shared_changed.connect(func(key, value):
		if key == "arrest":
			held_most = maxi(held_most, int(value.get(1, 0)))
			if int(value.get(1, 0)) >= 2 and not _held_pictured:
				_held_pictured = true
				_picture("1_held"))
	Hooks.on("npc_fired", func(_info): fired += 1)
	Hooks.on("player_busted", func(_info): busted += 1)
	Hooks.on("officer_killed", func(_info): officer_killed += 1)
	Hooks.on("police_dismounted", func(info): out_events.append(info))
	# (Whatever runs the player down says what it was: a count alone explains nothing.)
	Hooks.on("player_run_over", func(info):
		var v: Node = info.get("vehicle")
		# ...and what was next to it: a parked car does not move by itself.
		var near: Array = []
		for other in get_tree().get_nodes_in_group("vehicles"):
			if other != v and other.global_position.distance_to(v.global_position) < 9.0:
				near.append("%s %.1f m off at %.1f m/s%s%s" % [other.def_id, other.global_position.distance_to(v.global_position), other.linear_velocity.length(),
					", a unit" if cops.units.any(func(u): return u["node"] == other) else "", ", wrecked" if other.wrecked else ""])
		near.append("what stirred before: %s" % [stirred])
		ran_down.append("%s (%s) at %.1f m/s, %.1f s into the run: the game driving %s, wrecked %s, fire %d, crew aboard %s, its driver %d, turning %.1f rad/s; next to it: %s" % [v.def_id, v.name, float(info.get("speed", 0.0)), Time.get_ticks_msec() / 1000.0, v.autopilot, v.wrecked, v.fire,
			cops.units.filter(func(u): return u["node"] == v).map(func(u): return u["crew_in"]), v.driver_id, v.angular_velocity.length(), near]))
	await _wait(1.5)
	var me: Node3D = main.local_player()
	var combat: Node = main.combat
	var home := me.global_position

	# --- the ladder, as data ---
	var ladder: Array = cops.response["ladder"]
	# (A row with a "squad" comes on foot, with no vehicle: rung seven since item 485. Its "vehicle" must
	# then be absent, not a wrong name.)
	var known := ladder.all(func(row): return (Mods.defs.has(str(row.get("vehicle"))) or (row.get("squad") is Dictionary and not row.has("vehicle"))) and Mods.defs.has(str(row.get("npc"))))
	var levels: Array = []
	for h in [0.9, 1.0, 2.0, 5.9, 6.0, 12.0, 19.9, 20.0, 30.0, 39.9, 40.0, 48.0]:
		cops.heat[99] = h
		levels.append(cops.level_of(99))
	cops.heat.erase(99)
	_say(ladder.size() == 7 and known and levels == [0, 1, 2, 2, 3, 4, 4, 5, 6, 6, 7, 7], "the ladder has a line for each of seven levels (item 479), every vehicle and person on it is known (%s), and heat becomes levels as the file says (%s)" % [known, levels])

	# --- breaking things: a crime only if it is somebody's and somebody saw (iteration 122) ---
	await _breaking(me)

	# --- wanted a little: arrested by an officer on foot ---
	var health_before: float = combat.health_of(1)
	cops.heat[1] = 1.2
	cops._last_crime[1] = cops._now()
	var waited := 0.0
	var first_car: Node = null
	var first_from := -1.0
	var siren_on := false
	var nearest_car := INF
	while busted == 0 and waited < 40.0:
		await _wait(0.1)
		waited += 0.1
		if first_car == null and not cops.units.is_empty():
			first_car = cops.units[0]["node"]
			first_from = first_car.global_position.distance_to(me.global_position)
		if first_car != null and is_instance_valid(first_car):
			siren_on = siren_on or first_car.siren
			nearest_car = minf(nearest_car, first_car.global_position.distance_to(me.global_position))
	var officer_shots := 0
	for o in get_tree().get_nodes_in_group("npcs"):
		officer_shots += int(o.shots)
	await _picture("2_busted")
	_say(first_car != null and first_from >= float(cops.response["arrive_from"]) - 1.0, "a unit turned up a drive away, not beside the player (%.0f m off)" % first_from)
	_say(busted == 1 and int(cops.stats["dismounts"]) >= 1 and held_most >= 1, "its officers got out and one caught the player on foot after %.1f s (dismounts %d; the hold was shown growing, to %d quarters)" % [waited, int(cops.stats["dismounts"]), held_most])
	_say(nearest_car > 4.0, "the car stopped short: it was never nearer than %.1f m, so it is the officer who makes the arrest" % nearest_car)
	_say(officer_shots == 0 and fired == 0 and is_equal_approx(combat.health_of(1), health_before), "wanted that little, nobody fired (%d shots) and the player was not hurt" % officer_shots)
	_say(siren_on, "its siren was going on the way")
	await _wait(3.5)
	_say(cops.units.is_empty() and cops.heat.is_empty(), "with the player caught, the unit went home (%d units left)" % cops.units.size())

	# --- arrivals: from different places, never beside a wreck ---
	cops.stats["arrivals"] = []
	cops._last_unit.clear()
	var wreck: Node = null
	var unseen_after: float = float(cops.response["pileup"]["wreck_unseen_after"])
	cops.response["pileup"]["wreck_unseen_after"] = 600.0     # (item 488 clears a wreck out of sight near a wanted player; this one is to stay)
	cops.heat[1] = 6.5             # level 3: three units
	waited = 0.0
	while cops.stats["arrivals"].size() < 3 and waited < 30.0:
		await _wait(0.1)
		waited += 0.1
		cops.heat[1] = 6.5
		cops._last_crime[1] = cops._now()
		combat.heal(1)
		if wreck == null and cops.stats["arrivals"].size() == 1:
			# A wreck where the first one came from: the best place by the old reckoning.
			var spot: Vector3 = cops.stats["arrivals"][0]
			await _wait(1.5)        # (the unit has driven off it)
			wreck = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), main.ground(Vector3(spot.x, 0.6, spot.z))), "transient": true})
			wreck.hurt(100000.0, 0, {})
			_wreck_name = str(wreck.name)
	var came: Array = cops.stats["arrivals"]
	var closest_pair := INF
	var from_wreck := INF
	for i in came.size():
		for j in range(i + 1, came.size()):
			closest_pair = minf(closest_pair, came[i].distance_to(came[j]))
		if i > 0 and wreck != null:
			from_wreck = minf(from_wreck, came[i].distance_to(wreck.global_position))
	_say(came.size() == 3 and closest_pair >= float(cops.response["clear_of"]) and wreck != null and wreck.wrecked and from_wreck >= float(cops.response["clear_of"]),
		"three units came from three places (the nearest two %.0f m apart), none within %.0f m of the wreck left where the first came from (%.0f m)" % [closest_pair, float(cops.response["clear_of"]), from_wreck])
	cops.response["pileup"]["wreck_unseen_after"] = unseen_after
	var kinds: Array = cops.units.map(func(u): return str(u["node"].def_id) if is_instance_valid(u["node"]) else "?")
	_say(kinds.has("base:police_van"), "at level three it is vans that are sent (%s)" % [kinds])

	# --- wanted more: they fire ---
	fired = 0
	waited = 0.0
	var hurt_most := 0.0
	while fired < 3 and waited < 25.0:
		await _wait(0.1)
		waited += 0.1
		cops.heat[1] = 6.5
		cops._last_crime[1] = cops._now()
		hurt_most = maxf(hurt_most, combat.max_health() - combat.health_of(1))
		combat.heal(1)
	await _picture("3_firing")
	var armed_shown := 0
	for u in cops.units:
		for o in u["crew"]:
			if is_instance_valid(o) and o.drawn != "" and o._gun != null:
				armed_shown += 1
	_say(fired >= 3 and armed_shown >= 1, "wanted at level three, officers on foot fire (%d shots in %.1f s, the worst of it %.0f health) with a gun in the hand (%d seen)" % [fired, waited, hurt_most, armed_shown])

	# --- killing an officer ---
	var victim: Node = null
	for u in cops.units:
		for o in u["crew"]:
			if victim == null and is_instance_valid(o) and not o.dead:
				victim = o
	cops.heat[1] = 6.5
	var heat_was := float(cops.heat[1])
	if victim != null:
		victim.hurt(100000.0, 1, {})
	await _wait(0.2)
	_say(victim != null and officer_killed == 1 and float(cops.heat.get(1, 0.0)) >= heat_was + 2.9, "killing an officer is a crime on top of the killing (heat %.1f to %.1f)" % [heat_was, float(cops.heat.get(1, 0.0))])

	# --- everyone home, then a vehicle shot up, and one wrecked, with the crew aboard ---
	cops.heat.clear()
	await _wait(3.5)
	_say(cops.units.is_empty(), "nobody wanted: every unit went home (%d left)" % cops.units.size())
	for way in ["shot up", "wrecked"]:
		cops._last_unit.clear()
		out_events.clear()
		cops.heat[1] = 2.5
		waited = 0.0
		while cops.units.is_empty() and waited < 5.0:
			await _wait(0.1)
			waited += 0.1
			cops._last_crime[1] = cops._now()
		if cops.units.is_empty():
			_say(false, "a unit came to be %s" % way)
			continue
		var unit: Dictionary = cops.units[0]
		var car: Node = unit["node"]
		var far_off: float = car.global_position.distance_to(me.global_position)
		if way == "shot up":
			car.health = cops._full_health(car) * 0.3
		else:
			car.hurt(100000.0, 0, {})
		await _wait(2.5)
		var crew: Array = unit["crew"]
		_say(int(unit["crew_in"]) == 0 and crew.size() == 2 and out_events.size() == 1 and far_off > 30.0 and (way == "shot up" or (car.wrecked and not car.siren)),
			"a patrol car %s %.0f m away: its two officers got out there (%d out, %d still aboard)" % [way, far_off, crew.size(), int(unit["crew_in"])])
		cops.heat.clear()
		await _wait(3.5)
		combat.heal(1)

	# --- six: the army (five until item 479 put county and SPI below it) ---
	cops._last_unit.clear()
	out_events.clear()
	cops.heat[1] = 31.0
	waited = 0.0
	while out_events.is_empty() and waited < 30.0:
		await _wait(0.1)
		waited += 0.1
		cops.heat[1] = 31.0
		cops._last_crime[1] = cops._now()
		combat.heal(1)
	var level_then: int = cops.level_of(1)
	var run_down := int(Hooks.counts.get("player_run_over", 0))
	await _wait(1.5)
	await _picture("4_army")
	if dir != "":
		main.map_view.open()
		await _wait(0.3)
		await _picture("5_map")
		main.map_view.close()
	var truck: String = str(out_events[0]["vehicle"].def_id) if not out_events.is_empty() else "?"
	var troops: Array = out_events[0]["crew"].map(func(o): return str(o.def_id)) if not out_events.is_empty() else []
	_say(level_then == 6 and truck == "base:army_truck" and troops.size() == 4 and troops.count("base:soldier") == 2 and troops.count("base:android_officer") == 2, "at six it is the army and Megacorp's androids (item 321): a %s, and out of it %s" % [truck, troops])
	_say(run_down == 0, "and in all of this no unit ran the player down on its way in (player_run_over: %d) %s" % [run_down, ran_down])
	cops.heat.clear()
	Rules.set_value("base:police", 0)
	await _wait(3.5)
	combat.heal(1)

	# --- the siren, as heard ---
	_say(int(main.car_sound.stats.get("sirens", 0)) >= 1, "sirens were given a voice on this machine (%d times)" % int(main.car_sound.stats.get("sirens", 0)))

	# --- ordinary people with a gun ---
	var share := 0
	for pick in 2000:
		if Figure.number_for(pick, "armed") % 1000 < int(float(Mods.defs["base:pedestrian"].get("armed", 0.0)) * 1000.0):
			share += 1
	fired = 0
	# (Back where the check began: since Windows 492 the arrest above leaves the player outside the
	# police station, not at the spawn, and the gunman is made beside home.)
	me.global_position = main.ground(home) + Vector3.UP
	me.velocity = Vector3.ZERO
	await _wait(0.5)
	var at: Vector3 = main.ground(Vector3(home.x + 7.0, 0.95, home.z))
	var gunman: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "transient": true, "armed": true})
	var plain: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at + Vector3(0, 0, 4)), "transient": true, "armed": false, "fighter": false})
	await _wait(1.0)
	var quiet: bool = gunman.drawn == "" and gunman.carries == "base:pistol" and plain.carries == ""
	gunman.hurt(5.0, 1, {"weapon": "base:pistol"})
	plain.hurt(5.0, 1, {"weapon": "base:pistol"})
	waited = 0.0
	while fired < 1 and waited < 12.0:
		await _wait(0.1)
		waited += 0.1
		combat.heal(1)
	_say(share > 40 and share < 220 and quiet and fired >= 1 and gunman.drawn == "base:pistol" and plain.angry <= 0.0 and plain.drawn == "",
		"%d in 2000 ordinary people carry a pistol; one who does keeps it out of sight (%s), and shot at, draws it and fires back (%d shots after %.1f s); one who does not, does not" % [share, quiet, fired, waited])

	# (What ran the player down in this tool, iterations 101 to 104, was a parked car pushed along by
	# an officer on foot. People going round cars has a tool of its own: tools/shove.gd, -- --host --shove.)
	gunman.queue_free()
	plain.queue_free()
	print("POLICE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Break a thing near the player and say whether it raised their heat. `whose` is "player"
## (spawned from the menu, as a player does) or "town" (put there by the game).
func _break_one(me: Node3D, id: String, whose: String, off: Vector3) -> Dictionary:
	var at: Vector3 = main.ground(me.global_position + off) + Vector3.UP * 0.6
	var thing: Node3D = null
	if whose == "player":
		main.request_spawn(id, Transform3D(Basis(), at))     # the host asking for itself, as the menu does
		thing = main.spawned_by.get(1, [null]).back()
	else:
		thing = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at)})
	var made := thing != null
	await _wait(0.3)
	var broke_was := _broken
	var heat_was := float(cops.heat.get(1, 0.0))
	if thing != null and is_instance_valid(thing):
		thing.hurt(100000.0, 1, {})
	await _wait(0.3)
	var out := {"made": made, "broke": _broken - broke_was, "heat": float(cops.heat.get(1, 0.0)) - heat_was, "why": str(cops.stats.get("last_unseen", ""))}
	if thing != null and is_instance_valid(thing):
		thing.queue_free()
	cops.heat.erase(1)
	cops._crime_at.clear()
	cops.stats["last_unseen"] = ""
	return out


## A passer-by spawned 4 m from the player and killed by them; the heat it brought and why not.
func _kill_one(me: Node3D) -> Dictionary:
	var at: Vector3 = main.ground(me.global_position + Vector3(4, 0, 0))
	var victim: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "armed": false})
	await _wait(0.4)
	var heat_was := float(cops.heat.get(1, 0.0))
	cops.stats["last_unseen"] = ""
	if victim != null and is_instance_valid(victim):
		victim.hurt(100000.0, 1, {})
	await _wait(0.4)
	var out := {"dead": victim != null and is_instance_valid(victim) and victim.dead, "heat": float(cops.heat.get(1, 0.0)) - heat_was, "why": str(cops.stats.get("last_unseen", ""))}
	if victim != null and is_instance_valid(victim):
		victim.queue_free()
	cops.heat.erase(1)
	cops._crime_at.clear()
	cops.stats["last_unseen"] = ""
	return out


func _breaking(me: Node3D) -> void:
	Hooks.on("prop_broken", func(_info): _broken += 1)
	Hooks.on("vehicle_wrecked", func(_info): _broken += 1)
	var fire_was = Rules.get_value("base:vehicle_fire", true)
	Rules.set_value("base:vehicle_fire", false)
	var a := await _break_one(me, "base:crate", "player", Vector3(4, 0, 0))
	_say(a["made"] and a["broke"] >= 1 and a["heat"] == 0.0 and str(a["why"]).begins_with("nobody's"), "a crate the player spawned, broken with nobody about, is no crime (%s)" % [a])
	var b := await _break_one(me, "base:crate", "town", Vector3(4, 0, 0))
	_say(b["made"] and b["broke"] >= 1 and b["heat"] == 0.0 and str(b["why"]).begins_with("unseen"), "the town's crate, broken with nobody about, is no crime (%s)" % [b])
	var c := await _break_one(me, "base:sedan", "player", Vector3(0, 0, 12))
	_say(c["made"] and c["broke"] >= 1 and c["heat"] == 0.0 and str(c["why"]).begins_with("nobody's"), "a car the player spawned, wrecked, is no crime (%s)" % [c])
	var d := await _break_one(me, "base:sedan", "town", Vector3(0, 0, 12))
	_say(d["made"] and d["broke"] >= 1 and d["heat"] == 0.0 and str(d["why"]).begins_with("unseen"), "the town's empty parked car, wrecked unseen, is no crime (%s)" % [d])
	# Somebody standing there with a clear sight of it: the same town crate is vandalism.
	var spot: Vector3 = main.ground(me.global_position + Vector3(-6, 0, 0))
	var who: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot), "path": [spot], "transient": true, "armed": false})
	await _wait(0.5)
	var e := await _break_one(me, "base:crate", "town", Vector3(4, 0, 0))
	_say(who != null and e["broke"] >= 1 and e["heat"] >= 1.0, "the town's crate, broken in front of somebody 6 m off, is vandalism (%s)" % [e])
	var f := await _break_one(me, "base:crate", "player", Vector3(4, 0, 0))
	_say(f["broke"] >= 1 and f["heat"] == 0.0, "the player's own crate, broken in front of them, is still no crime (%s)" % [f])
	# The same person 40 m away (seen_within is 25): too far to have seen it.
	if who != null and is_instance_valid(who):
		who.global_position = main.ground(me.global_position + Vector3(-40, 0, 0))
		await _wait(0.4)
	var g := await _break_one(me, "base:crate", "town", Vector3(4, 0, 0))
	_say(g["broke"] >= 1 and g["heat"] == 0.0 and str(g["why"]).begins_with("unseen"), "with that person 40 m off it is unseen again, no crime (%s)" % [g])
	# Item 604 (walaby, 2026-12-18, "yes"): a killing nobody saw waits for the body to be found.
	# With the witness still 40 m off, killing somebody 4 m away brings no heat; 6 m off with a
	# clear sight of it, the same killing is murder at once (crimes/murder.json, "heat": 2).
	var h := await _kill_one(me)
	_say(h["dead"] and h["heat"] == 0.0 and str(h["why"]).begins_with("unseen"), "a killing with nobody within sight is no crime yet (%s)" % [h])
	if who != null and is_instance_valid(who):
		who.global_position = main.ground(me.global_position + Vector3(-6, 0, 0))
		await _wait(0.4)
	var k := await _kill_one(me)
	_say(k["dead"] and k["heat"] >= 2.0, "the same killing in front of somebody 6 m off is murder (%s)" % [k])
	if who != null and is_instance_valid(who):
		who.queue_free()
	Rules.set_value("base:vehicle_fire", fire_was)
	cops.heat.clear()
	await _wait(0.5)


func _say(ok: bool, what: String) -> void:
	print("POLICE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _picture(file: String) -> void:
	if dir == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## A parked car does not move by itself: note each one that starts to, and what was near it.
func _physics_process(_delta: float) -> void:
	if main == null or cops == null:
		return
	var me: Node3D = main.local_player()
	if me == null:
		return
	for v in get_tree().get_nodes_in_group("vehicles"):
		var speed: float = v.linear_velocity.length()
		if speed < 1.5 or cops.units.any(func(u): return u["node"] == v):
			if speed < 0.3:
				_stirring.erase(v.name)
			continue
		if _stirring.has(v.name):
			continue
		_stirring[v.name] = true
		var about: Array = []
		for n in get_tree().get_nodes_in_group("npcs") + get_tree().get_nodes_in_group("vehicles"):
			if n != v and n.global_position.distance_to(v.global_position) < 8.0:
				about.append("%s %.1f m" % [n.name, n.global_position.distance_to(v.global_position)])
		stirred.append("%.1f s: %s%s moving at %s (%.1f m/s), %.1f m from the player, health %.0f, wrecked %s, fire %s, asleep %s, frozen %s, driver %d, near it %s" % [
			Time.get_ticks_msec() / 1000.0, v.name, " (the tool's wreck)" if str(v.name) == _wreck_name else "", v.linear_velocity.snappedf(0.1), speed,
			v.global_position.distance_to(me.global_position), float(v.health), v.wrecked, v.fire, v.sleeping, v.freeze, v.driver_id, about])
