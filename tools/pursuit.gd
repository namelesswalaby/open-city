extends Node
## Development tool: a pursuit at each wanted level, against the bar (P26, Iteration 291).
##     -- --host --pursuit            (break: add --pursuit-old, the response without
##                                     "lose_seconds", "sight" and "roadblock"; must FAIL)
## For each level 1 to 5, the player stands still and is wanted there for a while: what comes
## (units, kinds, officers out, shots, an arrest) is printed as a table. Then, against
## mods/base/police/response.json:
##   - shaking them off takes longer the higher the level (lose_seconds), measured live;
##   - a unit 55 m off with a clear line keeps the heat up; the same unit behind a building
##     does not (sight);
##   - wanted at three and moving fast along a road, a roadblock is put up across the road
##     ahead: two vehicles side by side, broadside to the road, crews out beside them and
##     staying there; once the player has come by, they give chase.
##   - item 603: a unit drives at its level's "chase" speed, and close to a car on the move it
##     keeps pace with it rather than crawling; an officer can hold someone walking (5.0 m/s)
##     but not someone sprinting. (--pursuit-old also takes "chase" away and puts the arrest
##     speed back to 3.5, so these fail too.)
##   - item 697: the helicopter sees inside its camera's cone, and cover hides you from it: in the
##     open it keeps you; under a deck it loses you and the stars drain; into a deck in car A and
##     out in car B beyond "near", not found; under a tree's crown, not seen; at night, 10 m
##     outside the beam's rim, not seen; the beam is the camera. (--air-break=sight, its sight
##     as before item 697, must FAIL these.)
##   - item 599: wanted at seven, the player flies off at their helicopter's top speed for 60 s with
##     nobody on the ground: a police helicopter is sent, and is within 180 m for at least 45 of the last
##     50 s; the same with none beside them when the flight begins. (--air-break=off must FAIL.)
##     Then, straight up: how near it comes to the ship overhead, printed only.
##     --pursuit-seven: this part alone. With --pursuit-guest too, and a guest beside it
##     (-- --join=127.0.0.1 --pursuit), it is the guest who flies off, and says what its own screen showed.
##     --pursuit-height: this part alone. At four stars, standing on a road on low ground, at about 25 m and on the highest road of
##     the map: the helicopter hangs its "height" (90 m) over them, however high the land is, and sees them. With --pursuit-guest too, a guest stands there.
##     --pursuit-line: this part alone, in its own run: ten runs of the player's own body along the helicopter's line of sight
##     (five straight away, five straight at it), with no ground unit in the city; fails if any is out of its sight more than 5 s (a missing helicopter
##     counts as out of sight), is not seen again at the end, is not a real sprint, or it gives up. --line-break=slow (a searchlight turning at one degree a
##     second), blind (lost from second 11), gone (the helicopter vanishes), ground (the ground units left in) and wall (stands against a wall) must each FAIL.
## Ends with PURSUIT: PASS or FAIL.

const Daylight := preload("res://core/daylight.gd")
var main: Node
var cops: Node
var me: Node3D
var failed := 0
var shots := 0
var busts := 0
var blocks: Array = []
var _driving := false
var _speed := 0.0
var _dir := Vector3.ZERO
var _at := Vector3.ZERO
var _line: Array = []


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		await _guest_half()
		return
	cops = Hooks.get_node("base_police")
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if OS.get_cmdline_user_args().has("--pursuit-old"):
		cops.response["lose_seconds"] = []
		cops.response["sight"] = 0.0
		cops.response["roadblock"] = {}
		cops.response.erase("chase")
		cops.response["arrest_speed"] = 3.5
		print("PURSUIT the old response: no lose_seconds, no sight, no roadblock, no chase speeds, arrest below 3.5 m/s")
	if OS.get_cmdline_user_args().has("--pursuit-height"):
		await _wait(2.0)
		await _heights()
		_done()
		return
	if OS.get_cmdline_user_args().has("--pursuit-line"):
		await _wait(2.0)
		await _sight_line()
		_done()
		return
	if OS.get_cmdline_user_args().has("--pursuit-seven"):
		await _wait(2.0)
		if OS.get_cmdline_user_args().has("--pursuit-guest"):
			await _guest_flies()
		else:
			await _seven(me.global_position)
		_done()
		return
	Hooks.on("npc_fired", func(info):
		if info.get("entity") != null and info["entity"].has_meta("police_unit"):
			shots += 1)
	Hooks.on("player_busted", func(_i): busts += 1)
	Hooks.on("police_roadblock", func(info): blocks.append(info))
	await _wait(2.0)
	var home: Vector3 = me.global_position

	# --- a pursuit at each level, standing still ---
	var steps: Array = cops.response["level_at"]
	var table: Array = []
	for level in range(1, 7):      # (rungs 1 to 6: seven, the Stewardship, is tools/lockdown.gd's; item 479)
		_clear()
		cops._last_unit.clear()
		var shots_was := int(cops.stats["shots"])      # (police.gd counts an officer's shot on foot there too: P66 found them counted twice)
		var busts_was := busts
		var dism_was := int(cops.stats["dismounts"])
		var began := _now()
		var first := INF
		var most := 0
		var kinds := {}
		while _now() - began < 12.0:
			cops.heat[1] = float(steps[level - 1]) + 0.5
			cops._last_crime[1] = cops._now()
			main.combat.heal(1)
			await _wait(0.1)
			var mine: Array = cops.units.filter(func(u): return u["target"] == 1)
			if first == INF and not mine.is_empty():
				first = _now() - began
			most = maxi(most, mine.size())
			for u in mine:
				if is_instance_valid(u["node"]):
					kinds[str(u["node"].def_id)] = true
			if busts > busts_was and level == 1:
				break             # (higher up the count goes on: an arrest does not stop the rest coming)
		table.append({"level": level, "first": first, "most": most, "kinds": kinds.keys(), "out": int(cops.stats["dismounts"]) - dism_was,
			"shots": int(cops.stats["shots"]) - shots_was, "caught": busts > busts_was, "after": _now() - began})
		me.global_position = home + Vector3.UP
	for r in table:
		print("PURSUIT level %d: first unit after %.1f s, %d units at most (%s), %d crews out, %d police shots, %s after %.1f s" % [r["level"], r["first"], r["most"], ", ".join(r["kinds"]), r["out"], r["shots"], "CAUGHT" if r["caught"] else "not caught", r["after"]])
	_say(table[0]["caught"] and table[0]["shots"] == 0, "at level one an officer on foot arrests the player, nobody fires")
	_say(table[5]["most"] > table[1]["most"] and table[5]["most"] >= 4 and table[5]["kinds"].has("base:army_truck") and table[2]["shots"] > 0, "the scale rises: %d units at two, %d at six and the army there; shots from three (%d)" % [table[1]["most"], table[5]["most"], table[2]["shots"]])

	# --- shaking them off: longer the higher the level ---
	_clear()
	var every_was = cops.response["reinforce_every"]
	cops.response["reinforce_every"] = 100000.0          # (nobody new comes: the drain alone is measured)
	var air_was: bool = cops.air_off
	cops.air_off = true                                  # (nor a helicopter, item 623: it would keep them seen at five)
	_clear()
	var took: Dictionary = {}
	for level in [1, 3, 5]:
		var top := float(steps[level]) - 0.01 if level < steps.size() else float(cops.response["heat_most"])
		cops.heat[1] = top
		cops._last_crime[1] = cops._now() - 100.0
		var began := _now()
		while cops.level_of(1) >= level and _now() - began < 60.0:
			cops._last_unit[1] = cops._now() + 100000.0     # (a ladder line's own "every" too)
			await get_tree().physics_frame
			cops._last_crime[1] = cops._now() - 100.0
		took[level] = _now() - began
	cops.heat.erase(1)
	cops.response["reinforce_every"] = every_was
	cops.air_off = air_was
	var close := true
	for level in took:
		close = close and absf(float(took[level]) - cops.lose_time(level)) <= maxf(1.0, cops.lose_time(level) * 0.2)
	_say(close and float(took[5]) > float(took[3]) and float(took[3]) > float(took[1]) and float(took[5]) >= 2.0 * float(took[1]),
		"out of sight, a level's worth of heat takes %.1f s to go at one, %.1f s at three, %.1f s at five (the file: %s)" % [took[1], took[3], took[5], cops.response.get("lose_seconds", [])])

	# --- seen from 55 m with a clear line; not from behind a building ---
	await _sight(home)

	# --- a roadblock ahead of a fast quarry ---
	await _roadblock()

	# --- item 603: units keep up, and walking is no escape ---
	await _keep_up()

	# --- item 623: the police in the air ---
	await _air()

	# --- item 697: the helicopter's own sight, and how it is escaped ---
	await _air_sight(home)

	# --- item 599: at seven, flying away does not end the chase ---
	await _seven(home)

	_done()


func _done() -> void:
	_clear()
	cops.heat.clear()
	print("PURSUIT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _sight(home: Vector3) -> void:
	_clear()
	me.global_position = home + Vector3.UP
	await _wait(0.5)          # (cars freed by _clear leave the physics only at the frame's end)
	home = me.global_position - Vector3.UP
	var space := me.get_world_3d().direct_space_state
	var eye: Vector3 = me.global_position + Vector3.UP
	var clear_at = null
	var hidden_at = null
	for r in [55.0, 50.0, 60.0, 45.0, 65.0]:
		for i in 48:
			var a := TAU * float(i) / 48.0
			var spot: Vector3 = main.ground(home + Vector3(sin(a), 0, cos(a)) * r)
			if absf(spot.y - home.y) > 6.0:
				continue
			# (from where the car's eyes will be: its middle half a metre up, 1.4 m above that)
			var q := PhysicsRayQueryParameters3D.create(spot + Vector3.UP * 1.9, eye, 0xFFFFFFFF, [me.get_rid()])
			var hit := space.intersect_ray(q)
			if hit.is_empty() and clear_at == null:
				clear_at = spot
			elif not hit.is_empty() and hidden_at == null and not (hit.collider as Node).is_in_group("vehicles") and not (hit.collider as Node).is_in_group("npcs"):
				hidden_at = spot
	if clear_at == null or hidden_at == null:
		_say(false, "a clear place and a hidden place 55 m from the player (%s, %s)" % [clear_at, hidden_at])
		return
	var car: Node = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), clear_at + Vector3.UP * 0.5), "transient": true})
	car.freeze = true
	cops.units.append({"node": car, "target": 1, "row": cops.row_of(2), "crew_in": 2, "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": cops._now() - 100.0, "met": true})
	var every_was = cops.response["reinforce_every"]
	cops.response["reinforce_every"] = 100000.0
	cops.heat[1] = 3.0
	cops._last_crime[1] = cops._now() - 100.0
	cops._last_unit[1] = cops._now() + 100000.0
	await _wait(1.0)          # (sight is judged each half second: one judgement first)
	cops.heat[1] = 3.0
	await _wait(3.0)
	var kept := float(cops.heat.get(1, 0.0))
	car.global_position = hidden_at + Vector3.UP * 0.5
	cops.heat[1] = 3.0
	await _wait(3.0)
	var drained := float(cops.heat.get(1, 0.0))
	cops.response["reinforce_every"] = every_was
	_say(kept >= 2.99 and drained < 2.5, "a unit 55 m off with a clear line keeps the heat up (3.0 to %.2f in 3 s); behind a building it drains (to %.2f)" % [kept, drained])
	cops.heat.erase(1)
	_clear()

	# Item 725: a cruiser on a deck above a hidden player, 10 m off, does not keep them seen.
	var deck := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(60, 1, 60)
	cs.shape = bx
	deck.add_child(cs)
	main.add_child(deck)
	deck.global_position = home + Vector3(0, 8.0, 0)
	var car2: Node = main.spawn_entity({"id": "base:police_car", "xform": Transform3D(Basis(), home + Vector3(10, 9.6, 0)), "transient": true})
	car2.freeze = true
	cops.units.append({"node": car2, "target": 1, "row": cops.row_of(2), "crew_in": 0, "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": cops._now() - 100.0, "met": true})
	var every2 = cops.response["reinforce_every"]
	cops.response["reinforce_every"] = 100000.0
	cops.heat[1] = 3.0
	cops._last_crime[1] = cops._now() - 100.0
	cops._last_unit[1] = cops._now() + 100000.0
	await _wait(1.0)
	cops.heat[1] = 3.0
	await _wait(3.0)
	var deck_heat := float(cops.heat.get(1, 0.0))
	cops.response["reinforce_every"] = every2
	_say(deck_heat < 2.5, "a cruiser on a deck 9 m above, with the slab between, does not keep them seen (3.0 to %.2f in 3 s)" % deck_heat)
	cops.heat.erase(1)
	deck.queue_free()
	_clear()


func _roadblock() -> void:
	_line = _long_road()
	if _line.size() < 2 or _line[0].distance_to(_line[1]) < 250.0:
		_say(false, "a straight road of 250 m for the roadblock (%s)" % [_line])
		return
	_clear()
	cops._last_unit.clear()
	cops._last_block.clear()
	blocks.clear()
	_dir = (_line[1] - _line[0])
	_dir.y = 0.0
	_dir = _dir.normalized()
	_at = _line[0]
	_speed = 25.0
	_place()
	await _wait(0.5)
	_driving = true
	var began := _now()
	var player_then := Vector3.ZERO
	while blocks.is_empty() and _now() - began < 9.0:
		cops.heat[1] = 7.0
		cops._last_crime[1] = cops._now()
		main.combat.heal(1)
		await get_tree().physics_frame
		player_then = me.global_position
	_driving = false
	var ours: Array = cops.units.filter(func(u): return u.get("roadblock", false))
	if blocks.is_empty() or ours.is_empty():
		_say(false, "wanted at three at 25 m/s along a road, a roadblock went up within 9 s (%d; nowhere: %d)" % [blocks.size(), int(cops.stats.get("roadblock_nowhere", 0))])
		return
	var off: Vector3 = (blocks[0]["at"] as Vector3) - player_then
	var along := Vector2(off.x, off.z).dot(Vector2(_dir.x, _dir.z))
	var side := absf(Vector2(off.x, off.z).cross(Vector2(_dir.x, _dir.z)))
	var broadside := ours.all(func(u): return is_instance_valid(u["node"]) and absf((u["node"].global_transform.basis.z as Vector3).dot(_dir)) < 0.3)
	var crews_out := ours.all(func(u): return int(u["crew_in"]) == 0 and not u["crew"].is_empty())
	var counted: int = cops.units.filter(func(u): return u["target"] == 1 and not u.get("roadblock", false)).size()
	_say(ours.size() == 2 and along >= 55.0 and along <= 155.0 and side <= 12.0 and broadside and crews_out,
		"a roadblock went up %.1f s in: %d vehicles %.0f m ahead and %.0f m off the line, broadside %s, crews out %s (and %d ordinary units beside it, not counted with it)" % [_now() - began, ours.size(), along, side, broadside, crews_out, counted])
	# Standing well short of it: they stay with their vehicles.
	await _wait(4.0)
	var stayed := true
	var where: Array = []
	for u in ours:
		for o in u["crew"]:
			if is_instance_valid(o) and is_instance_valid(u["node"]):
				var d: float = o.global_position.distance_to(u["node"].global_position)
				where.append("%.1f m (angry %.1f, scared %.1f, dead %s)" % [d, o.angry, o.scared, o.dead])
				stayed = stayed and d <= 12.0      # (they step off the road a little: 8 m seen; chasing, 4 s would take them 20 m)
	print("PURSUIT the roadblock's crews from their vehicles: %s" % [where])
	var parked := ours.all(func(u): return int(u["crew_in"]) == 0)
	_say(stayed and parked, "with the player %.0f m short of it, the roadblock stays put, its crews beside it (stayed %s, nobody back in %s)" % [me.global_position.distance_to(blocks[0]["at"]), stayed, parked])
	# Come by it, then away: now they give chase.
	var at: Vector3 = blocks[0]["at"]
	_at = at + _dir * 20.0
	_place()
	await _wait(1.5)
	_at = at + _dir * 80.0
	_place()
	var chase := false
	var waited := 0.0
	while not chase and waited < 8.0:
		await _wait(0.25)
		waited += 0.25
		cops.heat[1] = 7.0
		cops._last_crime[1] = cops._now()
		main.combat.heal(1)
		chase = ours.any(func(u): return u["met"] and (int(u["crew_in"]) > 0 or u["crew"].any(func(o): return is_instance_valid(o) and o.angry > 0.0)))
	_say(chase, "once the player has come by it, the roadblock gives chase (after %.1f s)" % waited)


## Item 603. The speed a unit wants, from the police's own function: on the straight at three
## it is faster than a car fleeing at 25 m/s; 8 m behind that car it keeps pace a little over
## it (before item 603 it fell to 4 m/s there and was left behind); 8 m from someone on foot it
## still crawls; in a corner it slows. Then a real officer beside the player: walking pace
## (5.0 m/s, movement/on_foot.json) can be held, a sprint cannot.
func _keep_up() -> void:
	var straight: float = cops.want_speed(3, 0.0, 60.0, 25.0, true)
	var beside: float = cops.want_speed(3, 0.0, 8.0, 25.0, true)
	var on_foot: float = cops.want_speed(3, 0.0, 8.0, 0.0, false)
	var corner: float = cops.want_speed(3, 1.0, 60.0, 25.0, true)
	print("PURSUIT a unit's wanted speed at three: %.1f on the straight, %.1f 8 m behind a car at 25 m/s, %.1f 8 m from someone on foot, %.1f in a corner" % [straight, beside, on_foot, corner])
	_say(straight > 25.0, "on the straight at level three a unit drives faster than a car fleeing at 25 m/s (%.1f m/s)" % straight)
	_say(beside > 25.0 and beside < 30.0, "8 m behind a car at 25 m/s it keeps pace a little over it (%.1f m/s), not a crawl" % beside)
	_say(on_foot <= 4.0, "8 m from someone on foot it still crawls (%.1f m/s)" % on_foot)
	_say(corner < straight, "it slows for a corner (%.1f m/s)" % corner)
	var feet = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/movement/on_foot.json"))
	var walk := float(feet.get("walk", 5.0)) if feet is Dictionary else 5.0
	_driving = false
	cops.heat.clear()
	_clear()
	me.global_position = main.ground(me.global_position) + Vector3.UP
	me.velocity = Vector3.ZERO
	await _wait(0.5)
	var officer = _an_officer(me.global_position + Vector3(1.2, 0.0, 0.0))
	if officer == null:
		_say(false, "an officer to stand beside the player")
		return
	officer.global_position = me.global_position + Vector3(1.2, 0.0, 0.0)
	officer.freeze = true
	print("PURSUIT the officer stands %.2f m off, %.2f m higher" % [Vector2(officer.global_position.x - me.global_position.x, officer.global_position.z - me.global_position.z).length(), officer.global_position.y - me.global_position.y])
	var walking: String = cops.hold_refused(officer, me, walk)
	var sprinting: String = cops.hold_refused(officer, me, 8.5)
	_say(walking == "" and sprinting == "too fast", "an officer at arm's length can hold a player walking at %.1f m/s (%s) but not one sprinting at 8.5 (%s)" % [walk, "yes" if walking == "" else walking, "no" if sprinting != "" else "yes"])
	officer.queue_free()


## The helicopter over a player standing on a low, a middling and the highest road: its "height" over the higher of their
## ground and its own, never with the land's height counted twice.
func _heights() -> void:
	var who: Node3D = me
	if OS.get_cmdline_user_args().has("--pursuit-guest"):
		var waited := 0.0
		while (multiplayer.get_peers().is_empty() or main.players.get_node_or_null(str(multiplayer.get_peers()[0])) == null) and waited < 120.0:
			await _wait(0.5)
			waited += 0.5
		_say(not multiplayer.get_peers().is_empty(), "a guest joined")
		if multiplayer.get_peers().is_empty():
			return
		await _wait(4.0)
		who = main.players.get_node(str(multiplayer.get_peers()[0]))
	var id := int(who.peer_id)
	var spots: Array = []
	for seg in main.city.road_segments():
		for t in [0.3, 0.5, 0.7]:
			var f: Vector2 = main.city.corner_flat(seg[0]).lerp(main.city.corner_flat(seg[1]), t)
			var h: float = main.city.height(f.x, f.y)
			var rough := 0.0
			for i in 8:
				var a := TAU * i / 8.0
				rough = maxf(rough, absf(main.city.height(f.x + cos(a) * 50.0, f.y + sin(a) * 50.0) - h))
			spots.append([f, h, rough])
	for want: Array in [["low ground", 3.0, 2.0], ["ground at about 25 m", 25.0, 6.0], ["the highest road", INF, INF]]:
		var best = null
		for x in spots:
			if x[1] < 1.0 or x[2] > want[2]:
				continue
			if best == null or (x[1] > best[1] if want[1] == INF else absf(x[1] - want[1]) < absf(best[1] - want[1])):
				best = x
		if best == null:
			_say(false, "%s: a road to stand on" % want[0])
			continue
		await _height_at(who, id, str(want[0]), best)
	if who != me:
		_end.rpc_id(id)
		await _wait(0.5)


func _height_at(who: Node3D, id: int, called: String, spot: Array) -> void:
	_clear()
	for a in cops.air.values():
		if is_instance_valid(a["node"]):
			a["node"].queue_free()
	cops.air.clear()
	cops._air_next.clear()
	cops.heat.clear()
	var at := Vector3(spot[0].x, float(spot[1]) + 1.0, spot[0].y)
	for i in 2:                                  # (once to have the place built, once more on the built ground)
		if who == me:
			me.global_position = at
			me.velocity = Vector3.ZERO
		else:
			who.teleport.rpc_id(id, at)
		await _wait(4.0)
	var four := float(cops.response["level_at"][3]) + 0.5
	var conf: Dictionary = cops.response["air"]
	var t := 0.0
	var over := 0.0
	var off := 0.0
	var wants := 0.0
	var looks := 0
	var seen := 0
	var line := 0
	while t < 22.0:
		cops.heat[id] = four
		cops._last_crime[id] = cops._now()
		main.combat.heal(id)
		_clear()
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var a = cops.air.get(id)
		if t < 17.0 or a == null or not is_instance_valid(a["node"]):
			continue
		var h: Vector3 = a["node"].global_position
		looks += 1
		over += h.y - who.global_position.y
		off += cops._air_cam(a["node"]).distance_to(who.global_position + Vector3.UP)
		wants += maxf(who.global_position.y, _land(h).y) + float(conf.get("height", 90.0)) - who.global_position.y
		seen += 1 if cops._air_sees(id) else 0
		line += 1 if cops._air_line(a["node"], who, 1000.0, false) else 0
	var n := maxf(1.0, looks)
	_say(looks > 0 and absf(over - wants) / n < 5.0 and seen >= 0.9 * n,
		"on %s (the land %.1f m up, changing by %.0f m within 50 m; the player at %.1f): the helicopter hangs %.0f m over them where %.0f is wanted, its camera %.0f m off (it sees to %.0f), sees them in %.0f%% of looks, nothing built between in %.0f%%" % [called, spot[1], spot[2],
		who.global_position.y, over / n, wants / n, off / n, float(conf.get("range", 180.0)) * cops._seen_share(), 100.0 * seen / n, 100.0 * line / n])


## Does a player running straight along the helicopter's line of sight lose it? The real body (Input's move_fwd and sprint, the
## player's own speed and turn), ten runs on the airport's runway at four stars, five straight away from the helicopter and five straight
## at it (alternating), 15 s each. A helicopter "loses" them when its own look (police.gd `_air_look`) says it no longer sees them: its
## searchlight turns at 12 degrees a second and sees them inside a 15 degree cone. Prints how many of the ten lose it.
func _sight_line() -> void:
	_clear()
	cops.heat.clear()
	await _wait(1.0)
	me.global_position = Vector3(2000.0, 0.0, -400.0)       # the airport's runway (tools/boarding.gd): open ground to run 130 m on, whichever way the helicopter lies
	await _wait(3.0)                                        # (the city is built round the player)
	me.global_position = main.ground(me.global_position) + Vector3.UP
	me.velocity = Vector3.ZERO
	var home: Vector3 = me.global_position
	var four := float(cops.response.get("level_at", [1, 2, 6, 12])[3]) + 0.5
	var break_by := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--line-break="):
			break_by = arg.substr(13)
	var lost_runs := 0
	var counted := 0
	var worst := 0.0
	var gave_was := int(cops.stats.get("air_gave_up", 0))
	var by_way := {"away": 0, "towards": 0}
	var ok_way := {"away": 0, "towards": 0}         # (runs accepted, by way)
	var unfinished := 0                             # accepted runs the helicopter did not see at the end of
	var helped := 0                                 # frames a ground unit stood in the city during a run
	if break_by == "slow":
		cops.response["air"]["turn"] = 1.0      # made fault: a searchlight that turns at one degree a second cannot follow a runner
	for run in 10:
		var way := "away" if run % 2 == 0 else "towards"
		# Back to the start; wait for it to be in its place again, seeing them.
		me.global_position = home
		me.velocity = Vector3.ZERO
		var heli: Node3D = null
		var began := _now()
		var ready := false
		var put := false
		while _now() - began < 40.0 and not ready:
			cops.heat[1] = four
			cops._last_crime[1] = cops._now()
			var a0 = cops.air.get(1)
			if not put and a0 != null and is_instance_valid(a0["node"]):
				# With no ground unit to tell it, a helicopter that lost them last run does not find them again in time: it is put in its
				# place for the run (50 m off, 40 m up, a different side each run) and told they are seen. What follows is its own.
				var side := run * 0.9
				a0["node"].global_position = me.global_position + Vector3(cos(side) * 50.0, 40.0, sin(side) * 50.0)
				a0["sees"] = true
				a0["last_at"] = me.global_position
				put = true
			if break_by != "ground":
				cops._last_unit[1] = cops._now() + 100000.0     # (none of the ground units sent at four stars: they could tell it where the runner is)
				_clear()
			main.combat.heal(1)
			var a = cops.air.get(1)
			if a != null and is_instance_valid(a["node"]):
				heli = a["node"]
				var flat := Vector2(heli.global_position.x - me.global_position.x, heli.global_position.z - me.global_position.z).length()
				ready = flat < 80.0 and heli.global_position.y - me.global_position.y > 20.0 and a["sees"] and (_now() - began) > 4.0
			await get_tree().physics_frame
		if not ready:
			print("PURSUIT line: run %d (%s): the helicopter was not in its place after 40 s, not counted" % [run + 1, way])
			continue
		var to_me := me.global_position - heli.global_position
		to_me.y = 0.0
		var d := to_me.normalized()
		var face := d if way == "away" else -d
		me.rotation.y = atan2(-face.x, -face.z)
		var lost_was := int(cops.stats.get("air_lost", 0))
		var unseen := 0.0
		var nearest := 1.0e9
		var from: Vector3 = me.global_position
		var t0 := _now()
		var last := t0
		var along: Array = []                       # how far along their line they have got, each frame: [seconds, metres]
		var stuck_at := Vector3.ZERO
		Input.action_press("move_fwd")
		Input.action_press("sprint")
		while _now() - t0 < 15.0:
			cops.heat[1] = four
			cops._last_crime[1] = cops._now()
			if break_by != "ground":
				cops._last_unit[1] = cops._now() + 100000.0
				_clear()
			elif not cops.units.is_empty():
				helped += 1
			main.combat.heal(1)
			me.rotation.y = atan2(-face.x, -face.z)
			var t := _now()
			if break_by == "wall" and t - t0 > 4.5:         # made fault: they run into a wall and stand against it
				if stuck_at == Vector3.ZERO:
					stuck_at = me.global_position
				me.global_position = stuck_at
				me.velocity = Vector3.ZERO
			var a2 = cops.air.get(1)
			if break_by == "gone" and t - t0 > 1.0 and a2 != null and is_instance_valid(a2["node"]):
				a2["node"].queue_free()                     # made fault: the helicopter is gone a second in
			if break_by == "blind" and t - t0 > 11.0 and a2 != null:
				a2["sees"] = false                          # made fault: lost from second 11 and never found again
				a2["lost_at"] = cops._now()
			# the game's own question (a wrecked, departing or missing helicopter does not see), not the stored flag
			if not cops._air_sees(1):
				unseen += t - last
			if a2 != null and is_instance_valid(a2["node"]):
				nearest = minf(nearest, Vector2(a2["node"].global_position.x - me.global_position.x, a2["node"].global_position.z - me.global_position.z).length())
			along.append([t - t0, (me.global_position - from).dot(face)])
			last = t
			await get_tree().physics_frame
		Input.action_release("move_fwd")
		Input.action_release("sprint")
		var ran := Vector2(me.global_position.x - from.x, me.global_position.z - from.z).length()
		var lost := int(cops.stats.get("air_lost", 0)) - lost_was
		# a sprint along their line: 30 m or more, and still going at 6 m/s or better (a walk is 5) in the last five seconds
		var at10 := 0.0
		for q in along:
			if q[0] <= 10.0:
				at10 = q[1]
		var late: float = (along.back()[1] - at10) if not along.is_empty() else 0.0
		var sprinted: bool = ran >= 30.0 and late >= 30.0
		var end_sees: bool = cops._air_sees(1)
		if sprinted:
			counted += 1
			ok_way[way] += 1
			worst = maxf(worst, unseen)
			if lost > 0:
				lost_runs += 1
				by_way[way] += 1
			if not end_sees:
				unfinished += 1
		print("PURSUIT line: run %d, %s: ran %.0f m (%.0f of them in the last five seconds%s), the helicopter lost them %d times (%.1f s unseen), came within %.0f m flat, sees them at the end %s" % [run + 1, way, ran, late, "" if sprinted else ": not a sprint, not counted", lost, unseen, nearest, end_sees])
		await _wait(0.5)
	print("PURSUIT line: of %d accepted runs (%d straight away, %d straight at it) %d lost it for an instant (%d, %d); the longest out of sight in any run %.1f s; %d ended out of its sight" % [counted, ok_way["away"], ok_way["towards"], lost_runs, by_way["away"], by_way["towards"], worst, unfinished])
	# The guard: a straight runner is never lost for good (the most is a swing as they pass under it), it never gives up, and it has them in sight again at the end of every run.
	_say(counted >= 7 and ok_way["away"] >= 3 and ok_way["towards"] >= 3, "at least 7 of the 10 runs were sprints of 30 m or more (still 30 m in the last five seconds) with the helicopter in its place, 3 or more each way (%d did: %d away, %d at it)" % [counted, ok_way["away"], ok_way["towards"]])
	_say(worst <= 5.0 and int(cops.stats.get("air_gave_up", 0)) == gave_was, "a player running straight along its line of sight is out of its sight %.1f s at the most in 15 s (a missing, wrecked or leaving helicopter counts as out of sight; 5.0 allowed: the runs at it pass under it and the camera swings, 1 to 3.3 s here; a searchlight at 1 degree a second, 8.2), and it does not give up" % worst)
	_say(unfinished == 0, "the helicopter sees them at the end of every accepted run (%d did not)" % unfinished)
	_say(helped == 0, "no ground unit stood in the city during the runs, to radio where they are (%d frames)" % helped)


## Item 623. At four a helicopter comes and takes its place over the player (within 80 m, at
## least 20 m above), its searchlight following them; with every ground unit taken away it alone
## keeps them seen; at two it leaves and is gone; back at four another comes; shot down, it is
## wrecked, falls, and no other is sent at once.
func _air() -> void:
	_clear()
	cops.heat.clear()
	await _wait(1.0)
	me.global_position = main.ground(me.global_position) + Vector3.UP
	me.velocity = Vector3.ZERO
	var level_at: Array = cops.response.get("level_at", [1, 2, 6, 12])
	var four := float(level_at[3]) + 0.5
	var began := _now()
	var heli: Node3D = null
	var placed := -1.0
	while _now() - began < 25.0:
		cops.heat[1] = four
		cops._last_crime[1] = cops._now()
		main.combat.heal(1)
		var a = cops.air.get(1)
		if a != null and is_instance_valid(a["node"]):
			heli = a["node"]
			var flat := Vector2(heli.global_position.x - me.global_position.x, heli.global_position.z - me.global_position.z).length()
			if flat < 80.0 and heli.global_position.y - me.global_position.y > 20.0:
				placed = _now() - began
				break
		await get_tree().physics_frame
	_say(heli != null and placed >= 0.0, "at four a helicopter came and took its place over the player (after %.1f s; sent %d)" % [placed, int(cops.stats.get("air_sent", 0))])
	if heli == null:
		return
	# Item 699: the police's own body, not the red civilian one (the vehicle the response names, its figure a police one).
	var sent_id := str(heli.get("def_id"))
	var sent_fig := str(Mods.defs.get(sent_id, {}).get("figure", ""))
	_say(sent_id == str(cops.response.get("air", {}).get("vehicle", "")) and sent_fig.contains("police"),
		"the helicopter sent is the police's own: %s, its body %s" % [sent_id, sent_fig])
	# Item 697: its searchlight (the camera) is aimed by police.gd at the player, not by the vehicle.
	var t_aim := _now()
	var aim_off := 180.0
	while _now() - t_aim < 3.0:
		cops.heat[1] = four
		cops._last_crime[1] = cops._now()
		await get_tree().physics_frame
	if is_instance_valid(heli):
		var cam: Vector3 = cops._air_cam(heli)
		aim_off = rad_to_deg((heli.searchlight_at - cam).angle_to(me.global_position + Vector3.UP - cam))
	_say(aim_off < 6.0, "its searchlight is aimed at the player (%.1f degrees off)" % aim_off)
	# Item 705: it faces the player (its +Z, the nose, towards them), and sits behind a player on the move.
	# (Across its line of sight, not a fixed way: the helicopter came in from a side it picked at random, and a player running
	# at it, or away along it, swung the camera past its cone and it lost them: the red that came now and then, Iteration 749.)
	var to_me := me.global_position - heli.global_position
	to_me.y = 0.0
	var run_dir := Vector3(-to_me.z, 0.0, to_me.x).normalized()
	var t0 := _now()
	var face_dot := -1.0
	var behind_dot := 1.0
	var run_start := me.global_position
	while _now() - t0 < 14.0:
		cops.heat[1] = four
		cops._last_crime[1] = cops._now()
		main.combat.heal(1)
		me.global_position += run_dir * 12.0 * get_physics_process_delta_time()
		await get_tree().physics_frame
	if is_instance_valid(heli):
		var off: Vector3 = me.global_position - heli.global_position
		off.y = 0.0
		face_dot = heli.global_basis.z.dot(off.normalized())
		behind_dot = (heli.global_position - me.global_position).dot(run_dir)
	_say(face_dot > 0.8, "the helicopter faces the player, nose first (dot %.2f)" % face_dot)
	_say(behind_dot < -5.0, "it sits behind a player who is running (%.1f m along their way; ahead is positive)" % behind_dot)
	# With every ground unit taken away, the helicopter alone keeps them seen.
	var seen_all := true
	t0 = _now()
	while _now() - t0 < 3.0:
		cops.heat[1] = four
		cops._last_crime[1] = cops._now()
		_clear()
		seen_all = seen_all and cops.sees(me, 1)
		await get_tree().physics_frame
	_say(seen_all, "with no unit on the ground, the helicopter alone keeps the player seen for 3 s")
	# Down to two: it leaves, and is taken away.
	var level_two := float(level_at[1]) + 0.2
	t0 = _now()
	while _now() - t0 < 15.0 and cops.air.has(1):
		cops.heat[1] = level_two
		cops._last_crime[1] = cops._now()
		_clear()
		await get_tree().physics_frame
	_say(not cops.air.has(1) and not is_instance_valid(heli), "at two it flew off and was taken away (after %.1f s)" % (_now() - t0))
	# Back to four: another comes; shot down, it falls, and none is sent at once.
	t0 = _now()
	heli = null
	while _now() - t0 < 25.0 and heli == null:
		cops.heat[1] = four
		cops._last_crime[1] = cops._now()
		var a = cops.air.get(1)
		if a != null and is_instance_valid(a["node"]):
			var flat2 := Vector2(a["node"].global_position.x - me.global_position.x, a["node"].global_position.z - me.global_position.z).length()
			if flat2 < 80.0 and a["node"].global_position.y - me.global_position.y > 20.0:      # (in its place: shot off low over a roof on its way in, it is wrecked by the fall, not let go)
				heli = a["node"]
		await get_tree().physics_frame
	if heli == null:
		_say(false, "back at four, another helicopter came")
		return
	# Item 705: its rotor shot off (the hull whole), it is let go and falls.
	var rhigh := heli.global_position.y
	heli.lost = "rotor"
	t0 = _now()
	while _now() - t0 < 3.0:
		cops.heat[1] = four
		cops._last_crime[1] = cops._now()
		main.combat.heal(1)
		await get_tree().physics_frame
	var rfell: float = rhigh - heli.global_position.y if is_instance_valid(heli) else 0.0
	var rok := is_instance_valid(heli)
	_say(rok and not heli.wrecked and not heli.freeze and not cops.air.has(1) and rfell > 3.0,
		"its rotor shot off, the helicopter was let go and fell %.1f m in 3 s (valid %s, wrecked %s, frozen %s, still sent %s)" % [rfell, rok, rok and heli.wrecked, rok and heli.freeze, cops.air.has(1)])
	cops._air_next.erase(1)
	t0 = _now()
	heli = null
	while _now() - t0 < 25.0 and heli == null:
		cops.heat[1] = four
		cops._last_crime[1] = cops._now()
		var a2 = cops.air.get(1)
		if a2 != null and is_instance_valid(a2["node"]) and a2["node"].global_position.distance_to(me.global_position) < 120.0:
			heli = a2["node"]
		await get_tree().physics_frame
	if heli == null:
		_say(false, "after the rotor, another helicopter came")
		return
	var high := heli.global_position.y
	main.combat.damage(heli, 100000.0, 1, {})
	t0 = _now()
	while _now() - t0 < 4.0:
		cops.heat[1] = four
		cops._last_crime[1] = cops._now()
		main.combat.heal(1)
		await get_tree().physics_frame
	var fell: float = high - heli.global_position.y if is_instance_valid(heli) else 0.0
	_say(is_instance_valid(heli) and heli.wrecked and fell > 3.0 and not cops.air.has(1) and int(cops.stats.get("air_downed", 0)) >= 1,
		"shot down, it was wrecked and fell %.1f m in 4 s, and no other was sent at once (downed %d)" % [fell, int(cops.stats.get("air_downed", 0))])
	cops.heat.clear()
	_clear()


## Item 697: a helicopter of its own, flown to the player at `at` and seeing them (null if none
## came in 30 s). No unit on the ground: the helicopter alone is tested.
func _air_fresh(at: Vector3) -> Node3D:
	for a in cops.air.values():
		if is_instance_valid(a["node"]):
			a["node"].queue_free()
	cops.air.clear()
	cops._air_next.clear()
	if me.vehicle == null:
		me.global_position = main.ground(Vector3(at.x, 0.0, at.z)) + Vector3.UP
		me.velocity = Vector3.ZERO
	var four := float(cops.response["level_at"][3]) + 0.5
	var t0 := _now()
	while _now() - t0 < 30.0:
		cops.heat[1] = four
		cops._last_crime[1] = cops._now()
		cops._last_unit[1] = cops._now() + 100000.0
		_clear()
		main.combat.heal(1)
		var a = cops.air.get(1)
		if a != null and is_instance_valid(a["node"]) and cops._air_sees(1) and _now() - t0 > 2.0:
			return a["node"]
		await get_tree().physics_frame
	return null


## Item 697: hold for `secs` with no unit on the ground, the heat left to drain (or held at `hold`
## if over 0), the player moved by `walk` metres a second; how many looks saw them, of how many.
func _air_hold(secs: float, hold: float = 0.0, walk: Vector3 = Vector3.ZERO) -> Vector2i:
	var seen := 0
	var looks := 0
	var t0 := _now()
	while _now() - t0 < secs:
		if hold > 0.0:
			cops.heat[1] = hold
		cops._last_crime[1] = cops._now() - 100.0
		cops._last_unit[1] = cops._now() + 100000.0
		_clear()
		main.combat.heal(1)
		if walk != Vector3.ZERO:
			var to: Vector3 = me.global_position + walk * get_physics_process_delta_time()
			me.global_position = main.ground(Vector3(to.x, 0.0, to.z)) + Vector3.UP
			me.velocity = Vector3.ZERO
		looks += 1
		if cops._air_sees(1):
			seen += 1
		await get_tree().physics_frame
	return Vector2i(seen, looks)


## Item 697: a deck or a bridge (a built thing over the road): a slab `long` by 24 m, 8 m over the ground at `at`.
func _deck(at: Vector3, long: float) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "TestDeck"
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(long, 1.0, 24.0)
	cs.shape = box
	body.add_child(cs)
	main.add_child(body)
	body.global_position = main.ground(Vector3(at.x, 0.0, at.z)) + Vector3.UP * 8.5
	return body


func _air_sight(home: Vector3) -> void:
	_clear()
	cops.heat.clear()
	var every_was = cops.response["reinforce_every"]
	cops.response["reinforce_every"] = 100000.0
	var conf: Dictionary = cops.response.get("air", {})
	var four := float(cops.response["level_at"][3]) + 0.5
	var open_at: Vector3 = main.ground(Vector3(home.x, 0.0, home.z))
	# In the open, standing still: it keeps them, and the heat does not fall.
	var heli := await _air_fresh(open_at)
	_say(heli != null, "item 697: a helicopter came and found the player in the open")
	if heli == null:
		cops.response["reinforce_every"] = every_was
		return
	cops.heat[1] = four
	var r := await _air_hold(8.0)
	_say(r.x >= r.y * 0.9 and not cops.lost.get(1, false) and float(cops.heat.get(1, 0.0)) >= four - 0.3,
		"standing still in the open, the helicopter keeps them (seen %d of %d, heat %.2f of %.2f)" % [r.x, r.y, float(cops.heat.get(1, 0.0)), four])
	# Under a bridge: they walk under a deck 8 m up; it loses them and the stars drain.
	var deck := _deck(open_at + Vector3(30, 0, 0), 60.0)
	heli = await _air_fresh(open_at)
	var lost_ok := false
	var drained := 0.0
	if heli != null:
		await _air_hold(5.0, four, Vector3(6, 0, 0))
		cops.heat[1] = four
		r = await _air_hold(8.0)
		drained = four - float(cops.heat.get(1, 0.0))
		lost_ok = r.x == 0 and cops.lost.get(1, false) and drained > 0.5
	_say(lost_ok, "under a bridge it loses them and the stars drain (seen %d of %d in 8 s, %.1f heat gone, lost %s)" % [r.x, r.y, drained, cops.lost.get(1, false)])
	deck.queue_free()
	# The swap: into a deck in car A, out in car B beyond "near": not found.
	var deck_at: Vector3 = open_at + Vector3(0, 0, 40)
	deck = _deck(deck_at + Vector3(60, 0, 0), 80.0)        # (from 20 m to 100 m along: car A starts in the open)
	var swap_ok := false
	var car_a: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(deck_at) + Vector3.UP * 0.6), "transient": true})
	await _wait(0.5)
	me.global_position = car_a.global_position + Vector3(0, 0, 2.5)
	me.pending_vehicle = car_a
	car_a.rpc_id(1, "request_enter")
	await _wait(0.8)
	var in_a: bool = me.vehicle == car_a
	heli = await _air_fresh(deck_at) if in_a else null
	var a_seen: bool = heli != null and cops.air[1]["last_car"] == car_a
	var car_b: Node3D = null
	var found := -1
	if a_seen:
		for i in 60:                         # car A drives 30 m in under the deck, in a second
			car_a.global_position += Vector3(0.5, 0, 0)
			car_a.linear_velocity = Vector3.ZERO
			cops.heat[1] = four
			await get_tree().physics_frame
		await _air_hold(3.0, four)
		me._use()                            # (out, as the player gets out)
		await _wait(0.5)
		car_b = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(deck_at + Vector3(60, 0, 0)) + Vector3.UP * 0.6), "transient": true})
		await _wait(0.5)
		me.global_position = car_b.global_position + Vector3(0, 0, 2.5)
		me.pending_vehicle = car_b
		car_b.rpc_id(1, "request_enter")
		await _wait(0.8)
		var out: Vector3 = deck_at + Vector3(float(conf.get("near", 40.0)) + 100.0, 0, 0)
		car_b.global_position = main.ground(out) + Vector3.UP * 0.6
		car_b.linear_velocity = Vector3.ZERO
		r = await _air_hold(10.0, four)
		found = r.x
		swap_ok = me.vehicle == car_b and r.x == 0
	_say(swap_ok, "into a deck in car A, out in car B %.0f m on: not found (in A %s, seen in A %s, in B %s, seen %d of %d)" % [float(conf.get("near", 40.0)) + 100.0, in_a, a_seen, car_b != null and me.vehicle == car_b, found, r.y])
	if me.vehicle != null:
		me._use()
		await _wait(0.5)
	for c in [car_a, car_b, deck]:
		if is_instance_valid(c):
			c.queue_free()
	# Under a tree's crown (drawn only, no solid): not seen; the same helicopter saw them 20 m off.
	var trunk := _a_trunk(open_at, 150.0)
	var crown_ok := false
	var crown_say := "no tree within 150 m"
	if trunk != null:
		var foot: Vector3 = trunk.global_position
		var side := Vector3(1, 0, 0)
		heli = await _air_fresh(foot + side * 20.0)
		if heli != null:
			await _air_hold(3.0, four, -side * (19.4 / 3.0))
			me.global_position = main.ground(Vector3(foot.x + 0.6, 0.0, foot.z)) + Vector3.UP      # (the last step, to beside the trunk)
			r = await _air_hold(6.0, four)
			var off := Vector2(me.global_position.x - foot.x, me.global_position.z - foot.z).length()
			crown_ok = r.x == 0
			crown_say = "seen %d of %d, %.1f m from the trunk, the tree %.1f m tall" % [r.x, r.y, off, ((trunk.shape as BoxShape3D).size.y - 0.6) / 0.42]
	_say(crown_ok, "under a tree's crown, the helicopter does not see them (%s)" % crown_say)
	# At night: the beam is the cone; 10 m outside its rim, not seen.
	var hour_was = Rules.get_value("base:time_of_day", 13.0)
	Rules.set_value("base:time_of_day", 23.0)
	await _wait(1.5)
	var night_ok := false
	var night_say := "the lamps did not light"
	if Daylight.lamps:
		heli = await _air_fresh(open_at)
		if heli != null:
			await _air_hold(2.0, four)
			var cam: Vector3 = cops._air_cam(heli)
			var aim: Vector3 = cops.air[1]["aim"]
			var beam_dir: Vector3 = heli.searchlight_dir()
			var beam_off := rad_to_deg(beam_dir.angle_to(aim)) if beam_dir != Vector3.ZERO else 180.0
			var half := float(conf.get("cone_night_half", 11.0))
			var spot_half := float(heli.searchlight.get("angle", 0.0))
			# 10 m outside the rim, sideways to the beam, at the player's distance.
			var to_me: Vector3 = me.global_position + Vector3.UP - cam
			var side: Vector3 = aim.cross(Vector3.UP).normalized()
			var lateral := to_me.length() * tan(deg_to_rad(half)) + 10.0
			var put: Vector3 = me.global_position + side * lateral
			me.global_position = main.ground(Vector3(put.x, 0.0, put.z)) + Vector3.UP
			await _air_hold(0.15, four)      # (it looks ten times a second: the look before the step is not counted)
			r = await _air_hold(0.35, four)
			night_ok = r.x == 0 and beam_off < 5.0 and is_equal_approx(spot_half, half)
			night_say = "seen %d of %d, %.1f m to the side; the drawn beam %.1f degrees off the camera, its half-angle %.0f, the cone's %.0f" % [r.x, r.y, lateral, beam_off, spot_half, half]
	_say(night_ok, "at night, 10 m outside the beam's rim, not seen (%s)" % night_say)
	Rules.set_value("base:time_of_day", hour_was)
	cops.response["reinforce_every"] = every_was
	for a in cops.air.values():
		if is_instance_valid(a["node"]):
			a["node"].queue_free()
	cops.air.clear()
	cops._air_next.clear()
	cops.heat.clear()
	await _wait(1.0)


## Item 697: the nearest tree trunk (a solid of a square's "Trees" body) within `within` of `at`.
func _a_trunk(at: Vector3, within: float) -> CollisionShape3D:
	var best: CollisionShape3D = null
	var best_d := within
	for k in main.city.cells:
		if not main.city.is_loaded(k):
			continue
		for body in main.city.cells[k]["root"].get_children():
			if not str(body.name).begins_with("Trees"):
				continue
			for c in body.get_children():
				if c is CollisionShape3D and c.shape is BoxShape3D:
					var d := Vector2(c.global_position.x - at.x, c.global_position.z - at.z).length()
					if d < best_d:
						best_d = d
						best = c
	return best


func _an_officer(at: Vector3) -> Node3D:
	var o: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), main.ground(at)), "transient": true, "fighter": true, "armed": true, "pick": 7})
	if o != null:
		o.set_meta("police_unit", true)
		o.hold_fire = true
	return o


func _physics_process(delta: float) -> void:
	if _driving and me != null:
		_at += _dir * _speed * delta
		if _at.distance_to(_line[0]) > _line[0].distance_to(_line[1]):
			_at = _line[0]
		_place()


func _place() -> void:
	me.global_position = main.ground(Vector3(_at.x, 0.0, _at.z)) + Vector3.UP
	me.velocity = Vector3.ZERO


func _clear() -> void:
	for u in cops.units:
		if is_instance_valid(u["node"]):
			u["node"].queue_free()
		for o in u["crew"]:
			if is_instance_valid(o):
				o.queue_free()
	cops.units.clear()
	for s in cops.strays:
		if is_instance_valid(s[0]):
			s[0].queue_free()
	cops.strays.clear()
	if not cops.air_off:
		return
	for a in cops.air.values():              # (item 623: with the helicopters off, none left over either)
		if is_instance_valid(a["node"]):
			a["node"].queue_free()
	cops.air.clear()


## The longest straight run of road (as tools/police_ahead.gd finds it).
func _long_road() -> Array:
	var city: Node = main.city
	var next: Dictionary = {}
	for seg in city.road_segments():
		for k in [[seg[0], seg[1]], [seg[1], seg[0]]]:
			if not next.has(k[0]):
				next[k[0]] = []
			next[k[0]].append(k[1])
	var best: Array = []
	var best_len := 0.0
	for a in next:
		for b in next[a]:
			var d: Vector2 = (city.corner_flat(b) - city.corner_flat(a)).normalized()
			var behind := false
			for c in next[a]:
				if (city.corner_flat(a) - city.corner_flat(c)).normalized().dot(d) > 0.999:
					behind = true
			if behind:
				continue
			var end = b
			var steps := 0
			while steps < 200:
				steps += 1
				var on = null
				for c in next.get(end, []):
					if (city.corner_flat(c) - city.corner_flat(end)).normalized().dot(d) > 0.999:
						on = c
				if on == null:
					break
				end = on
			var length: float = city.corner_flat(a).distance_to(city.corner_flat(end))
			if length > best_len:
				best_len = length
				best = [city.corner_pos(a), city.corner_pos(end)]
	return best


func _say(ok: bool, what: String) -> void:
	print("PURSUIT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


# ---------------------------------------------------------------- level seven, in the air (item 599)

const NEAR := 180.0               # m: near enough to be following (the helicopter's own "range")
const FLIGHT := 60.0
var _guest_saw: Dictionary = {}

## The host's player flies off at seven: with the helicopter beside them, then with none sent yet.
func _seven(home: Vector3) -> void:
	var a := await _fly_off(me, home, true)
	_say(a["sent"] and a["near_secs"] >= 45.0, "at seven, flying off at %.0f m/s for %.0f s, a police helicopter follows (%s)" % [a["speed"], FLIGHT, _tale(a)])
	var b := await _fly_off(me, home, false)
	_say(b["sent"] and b["near_secs"] >= 45.0, "at seven, one sent for a player already flying off catches up (%s)" % _tale(b))


func _land(at: Vector3) -> Vector3:
	return main.ground(Vector3(at.x, 0.0, at.z))


func _tale(a: Dictionary) -> String:
	return "sent %s, there after %.1f s; in the last 50 s nearest %.0f m, farthest %.0f m, within %.0f m for %.1f s; seen in %.0f%% of looks (its sight broken once: %s); %.0f m flown; straight up after it, nearest to the ship overhead %.0f m, when %.0f m over the ground" \
		% [a["sent"], a["there"], a["least"], a["most"], NEAR, a["near_secs"], 100.0 * a["seen"], a["blinked"], a["flown"], a["ship"], a["ship_high"]]


## `who` in a helicopter 60 m over `home`, wanted at seven, nobody on the ground. `beside`: they hover till
## the police's has them in sight (15 s at most); else none is sent before they are away. Then level at
## the top speed for FLIGHT seconds, then straight up at 20 m/s for 8.
func _fly_off(who: Node3D, home: Vector3, beside: bool) -> Dictionary:
	var id := int(who.peer_id)
	_clear()
	cops.heat.clear()
	for a in cops.air.values():
		if is_instance_valid(a["node"]):
			a["node"].queue_free()
	cops.air.clear()
	cops._air_next.clear()
	if main.debug_menu != null:
		main.debug_menu.god[id] = true
	var squad: Dictionary = cops.row_of(7).get("squad", {})
	var after_was = squad.get("after", 12.0)
	var edge_was = Rules.get_value("base:perimeter", true)
	Rules.set_value("base:perimeter", false)         # (the city's edge turns an aircraft back 700 m out: here they get away)
	squad["after"] = 100000.0                        # (no android on the ground tells it where they are: the helicopter alone)
	var at: Vector3 = _land(home) + Vector3.UP * 60.0
	var v: Node3D = main.spawn_entity({"id": "base:helicopter", "xform": Transform3D(Basis(), at), "transient": true})
	v.freeze = true
	if who == me:
		me.velocity = Vector3.ZERO
		me.global_position = at + Vector3(2.5, 0, 0)
		me.pending_vehicle = v
		v.request_enter()
	else:
		who.teleport.rpc_id(id, at + Vector3(2.5, 0, 0))
		await _wait(0.5)
		_board.rpc_id(id, str(v.name))
	await _wait(1.0)
	v.freeze = false
	var top := float((Mods.defs.get("base:helicopter", {}).get("flight", {}) as Dictionary).get("top_speed", 50.0))
	var out := {"sent": false, "there": -1.0, "least": INF, "most": 0.0, "near_secs": 0.0, "seen": 0.0, "speed": top, "flown": 0.0, "ship": INF, "ship_high": 0.0, "aboard": bool(who.in_car), "blinked": false}
	var seven := float(cops.response["level_at"][6]) + 1.0
	var way := Vector3(0, 0, 1)
	var t := -15.0 if beside else -1.0
	var looks := 0
	var seen_n := 0
	var from := at
	var blinked := false
	if not beside:
		cops._air_next[id] = cops._now() + 2.0       # (they are 50 m on their way when it is sent)
	while t < FLIGHT + 8.0:
		var step := get_physics_process_delta_time()
		cops.heat[id] = seven
		cops._last_crime[id] = cops._now()
		main.combat.heal(id)
		var go := Vector3.ZERO if t < 0.0 else way * top if t < FLIGHT else Vector3.UP * 20.0
		if t >= 0.0 and t < FLIGHT:                      # (level, but over whatever hill comes)
			go.y = clampf((_land(v.global_position + way * 60.0).y + 60.0 - v.global_position.y) * 0.8, -15.0, 25.0)
		v.global_basis = Basis()
		v.linear_velocity = go
		v.angular_velocity = Vector3.ZERO
		await get_tree().physics_frame
		t += step
		if OS.get_cmdline_user_args().has("--pursuit-trace") and Engine.get_physics_frames() % 180 == 0:
			var h = cops.air.get(id)
			print("PURSUIT trace %.1f s: %s going %s, asked %s; the police's %s" % [t, v.global_position.snappedf(1.0), v.linear_velocity.snappedf(1.0), go.snappedf(1.0),
				"none" if h == null else "%.0f m off, sees %s, leaving %s, lost at %.0f" % [h["node"].global_position.distance_to(v.global_position), h["sees"], h["leaving"], h["lost_at"]]])
		var a = cops.air.get(id)
		var heli = a["node"] if a != null and is_instance_valid(a["node"]) else null
		if heli != null and not a["leaving"]:
			out["sent"] = true
			if out["there"] < 0.0 and cops._air_sees(id):
				out["there"] = t + (15.0 if beside else 1.0)
				if t < 0.0:
					t = 0.0
		if t < 0.0:
			from = v.global_position
			continue
		if t >= 9.0 and not blinked and heli != null and a["sees"]:
			# (It loses them for a moment, as in a turn or behind a tower, and last had them 120 m back: it must know the
			# aircraft again. For a guest that asks the host which one they are in: --arrest-break=owncar must FAIL.)
			blinked = true
			a["sees"] = false
			a["lost_at"] = cops._now()
			a["last_at"] = v.global_position - way * 120.0
		var far: float = heli.global_position.distance_to(v.global_position) if heli != null else INF
		if t < FLIGHT:
			out["flown"] = from.distance_to(v.global_position)
			looks += 1
			seen_n += 1 if cops._air_sees(id) else 0
			if t > FLIGHT - 50.0:
				out["least"] = minf(out["least"], far)
				out["most"] = maxf(out["most"], far)
				out["near_secs"] += step if far <= NEAR else 0.0
		if heli != null and is_instance_valid(cops.carrier):
			var off: float = cops.carrier.global_position.distance_to(heli.global_position)
			if off < out["ship"]:
				out["ship"] = off
				out["ship_high"] = heli.global_position.y - _land(heli.global_position).y
	out["blinked"] = blinked
	out["seen"] = float(seen_n) / maxf(1.0, looks)
	squad["after"] = after_was
	Rules.set_value("base:perimeter", edge_was)
	cops._forget(id)
	if main.debug_menu != null:
		main.debug_menu.god.erase(id)
	if who == me:
		me._use()
		await _wait(0.5)
		me.global_position = _land(home) + Vector3.UP
		me.velocity = Vector3.ZERO
	else:
		who.teleport.rpc_id(id, _land(home) + Vector3.UP)      # (out of it, and down)
		await _wait(1.5)
	await _wait(0.5)
	if is_instance_valid(v):
		v.queue_free()
	return out


## A guest flies off at seven: the host judges as before, and the guest says how near the police's was on
## its own screen and how evenly it moved there.
func _guest_flies() -> void:
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 120.0:
		await _wait(0.5)
		waited += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined")
	if multiplayer.get_peers().is_empty():
		return
	var id: int = multiplayer.get_peers()[0]
	while main.players.get_node_or_null(str(id)) == null:
		await _wait(0.5)
	await _wait(4.0)
	var them: Node3D = main.players.get_node(str(id))
	var a := await _fly_off(them, me.global_position, true)
	_tell.rpc_id(id)
	for i in 50:
		if not _guest_saw.is_empty():
			break
		await _wait(0.1)
	var g := _guest_saw
	_say(a["aboard"] and a["sent"] and a["near_secs"] >= 45.0, "a guest flies off at seven and is followed (%s)" % _tale(a))
	_say(float(g.get("near_secs", 0.0)) >= 45.0 and float(g.get("jump", INF)) < 5.0,
		"on the guest's own screen it was within %.0f m for %.1f s, nearest %.0f m, farthest %.0f m; the most it jumped between two frames beyond its own speed %.2f m (want under 5), %d frames" % [NEAR, float(g.get("near_secs", -1.0)), float(g.get("least", -1.0)), float(g.get("most", -1.0)), float(g.get("jump", -1.0)), int(g.get("frames", 0))])
	_end.rpc_id(id)
	await _wait(0.5)


# --- the guest's half

var _mine: Dictionary = {}

func _guest_half() -> void:
	print("PURSUIT guest: in")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var began := _now()
	var was := {}
	while _now() - began < 400.0:
		await get_tree().process_frame
		var step := get_process_delta_time()
		if not me.in_car or me.vehicle == null or not is_instance_valid(me.vehicle):
			continue
		var heli: Node3D = null
		for v in get_tree().get_nodes_in_group("vehicles"):
			if str(v.def_id) == "base:police_helicopter":
				heli = v
		if heli == null:
			was = {}
			continue
		var far := heli.global_position.distance_to(me.vehicle.global_position)
		_mine["near_secs"] = float(_mine.get("near_secs", 0.0)) + (step if far <= NEAR else 0.0)
		_mine["least"] = minf(float(_mine.get("least", INF)), far)
		_mine["most"] = maxf(float(_mine.get("most", 0.0)), far)
		_mine["frames"] = int(_mine.get("frames", 0)) + 1
		if not was.is_empty() and was["id"] == heli.get_instance_id():
			var went: float = heli.global_position.distance_to(was["at"])
			_mine["jump"] = maxf(float(_mine.get("jump", 0.0)), went - 60.0 * step)
		was = {"id": heli.get_instance_id(), "at": heli.global_position}
	get_tree().quit(1)


@rpc("authority", "reliable")
func _board(car_name: String) -> void:
	for i in 50:
		var car: Node = main.entities.get_node_or_null(car_name)
		if car != null:
			me.pending_vehicle = car
			car.rpc_id(1, "request_enter")
			return
		await _wait(0.1)


@rpc("authority", "reliable")
func _tell() -> void:
	_told.rpc_id(1, _mine)


@rpc("any_peer", "reliable")
func _told(what: Dictionary) -> void:
	_guest_saw = what


@rpc("authority", "reliable")
func _end() -> void:
	print("PURSUIT guest: done")
	get_tree().quit(0)
