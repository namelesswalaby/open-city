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
## Ends with PURSUIT: PASS or FAIL.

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
		print("PURSUIT the old response: no lose_seconds, no sight, no roadblock")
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
	for level in range(1, 7):      # (rungs 1 to 6: seven, the Planetary Directorate, is tools/lockdown.gd's; item 479)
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
	var close := true
	for level in took:
		close = close and absf(float(took[level]) - cops.lose_time(level)) <= maxf(1.0, cops.lose_time(level) * 0.2)
	_say(close and float(took[5]) > float(took[3]) and float(took[3]) > float(took[1]) and float(took[5]) >= 2.0 * float(took[1]),
		"out of sight, a level's worth of heat takes %.1f s to go at one, %.1f s at three, %.1f s at five (the file: %s)" % [took[1], took[3], took[5], cops.response.get("lose_seconds", [])])

	# --- seen from 55 m with a clear line; not from behind a building ---
	await _sight(home)

	# --- a roadblock ahead of a fast quarry ---
	await _roadblock()

	_clear()
	cops.heat.clear()
	print("PURSUIT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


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
