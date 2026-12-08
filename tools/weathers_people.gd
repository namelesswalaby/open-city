extends Node
## Check: the weather on foot (Ada's design, Iteration 287, Part 8, rules W5 and W9; WS5), both halves.
##     host:  -- --host --weathers=people --port=P
##     guest: -- --join=127.0.0.1 --weathers=people --port=P   (a few seconds after the host)
## Started by tools/weathers.gd for =people. The host finds the shop nearest the spawn (as
## tools/shop_hours.gd does), stands beside its door with the guest, and then:
##   P1 the number on foot wanted at 13:00 in clear, rain and storm: the rule's number times the
##      hour's share (core/hours.gd) times weather/states.json's on_foot, read from the file's own
##      text, never over the rule; and the far crowd's wanted number thins the same way
##   P2 the rain comes (clear to storm, 30 % on foot): walkers are taken off, and none of those
##      who leave the world is in a player's view as it goes (ambient.gd's own look, _in_view)
##   P2b a bus opens its doors with a dozen walkers at them: those it calls aboard are counted once,
##      not among the walkers as well as boarding (item 259: the double count made the trim for a rule
##      turned down by hand take a walker off in a player's view)
##   P3 a walker with no umbrella, put on the pavement 3 m out from the open shop's door, stands in
##      its doorway within 15 s of the rain passing 0.5, and is still there 3 s on; one beside them
##      with an umbrella carries it, hurries (walks faster than their dry pace) and does not go in
##   P4 the rain eases (back to clear): the one in the doorway goes on, 1.5 m or more out of it
##      within 8 s, and the umbrella is down
##   P5 the guest, in rain: the same people carry umbrellas as on the host, name for name, and
##      some do and some do not
##   P6 the window at 20 m (at 03:00, the shop and its keeper gone): a witness about 18 m off (put
##      there; 14 to 23.75 m when judged) with a clear line sees a broken thing (police.gd,
##      not_a_crime: heat) in clear, and not in fog (seen 0.5: 12.5 m); the police's sight halves
## `--weathers-break=seen` on the host (police.gd ignores the record's seen): P6 must FAIL.

const Weather := preload("res://core/weather.gd")
const Hours := preload("res://core/hours.gd")
const Figure := preload("res://core/figure.gd")
const RULE_PEOPLE := 20

var main: Node
var keeper: Node
var failed := 0
var checks := 0
var place: Dictionary = {}
var _guest_reports: Array = []
var _watched: Dictionary = {}
var _freed := 0
var _freed_seen := 0
var _watching := false
var states: Dictionary = {}


func run(m: Node) -> void:
	main = m
	keeper = main.hours_keeper
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("WEATHERS %s %s" % [what, "PASS" if ok else "FAILED"])


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _hold(name: String) -> void:
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number(name))


## A state's number from the file's own text (clear's when it names none).
func _num(state: String, key: String, fallback: float) -> float:
	return float((states.get(state, {}) as Dictionary).get(key, fallback))


func _end() -> void:
	print("WEATHERS: ", "PASS (%d verdicts)" % checks if failed == 0 else "FAIL (%d of %d)" % [failed, checks])
	Net.share("wxpeople_end", true)
	await _wait(2.0)                     # (the guest leaves first: a host gone under it is a link lost)
	get_tree().quit(0 if failed == 0 else 1)


@rpc("any_peer", "reliable")
func _report(ok: bool, text: String) -> void:
	if multiplayer.is_server():
		_guest_reports.append([ok, text])


func _host() -> void:
	var text := FileAccess.get_file_as_string("res://mods/base/weather/states.json")
	var parsed = JSON.parse_string(text)
	states = parsed.get("states", {}) if parsed is Dictionary else {}
	var hurry := float(parsed.get("hurry", 1.0)) if parsed is Dictionary else 1.0
	if OS.get_cmdline_user_args().has("--weathers-break=seen"):
		print("WEATHERS: the break: seen ignored")
	var ambient: Node = Hooks.get_node("base_ambient")
	var police: Node = Hooks.get_node("base_police")
	var me: Node3D = main.local_player()
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:pedestrians", RULE_PEOPLE)
	_hold("clear")
	place = _find_place()
	if place.is_empty():
		_check(false, "P0 a shop with a door near the spawn")
		await _end()
		return
	me.teleport(_aside(1.0))
	Net.share("wxpeople_place", place)
	var started := Time.get_ticks_msec()
	while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - started < 60000:
		await get_tree().physics_frame
	if multiplayer.get_peers().is_empty():
		_check(false, "P0 no guest came in 60 s")
		await _end()
		return
	await _wait(4.0)                     # (the guest beside the door, the street filling)

	# P1: the number wanted
	var hshare := Hours.share("people", "on_foot", 13.0)
	var lines: Array = []
	var p1_ok := true
	for st in ["clear", "rain", "storm"]:
		_hold(st)
		await _wait(1.3)
		var want := mini(roundi(RULE_PEOPLE * hshare * _num(st, "on_foot", 1.0)), RULE_PEOPLE)
		var got := int(ambient.stats.get("people_wanted", -1))      # (the whole number: walkers_wanted has the bus service's people taken off, item 259)
		var far_want := minf(roundf(minf(roundf(RULE_PEOPLE * hshare), RULE_PEOPLE) * _num(st, "on_foot", 1.0)), RULE_PEOPLE)
		var far_got := _far_people()
		lines.append("%s %d (%d), far %d (%d)" % [st, got, want, int(far_got), int(far_want)])
		if got != want or int(far_got) != int(far_want):
			p1_ok = false
	_check(p1_ok, "P1 wanted on foot at 13:00, the rule's %d times the hour's %.2f times the file's on_foot: %s" % [RULE_PEOPLE, hshare, "; ".join(lines)])

	# P2: the rain comes; nobody freed in view
	_hold("clear")
	var waited := 0.0
	while ambient.walkers.size() < RULE_PEOPLE - 1 and waited < 25.0:
		await _wait(0.5)
		waited += 0.5
	var before: int = ambient.walkers.size()
	var taken0 := int(ambient.stats.get("walkers_taken_off", 0))
	_watching = true
	_hold("storm")
	for i in 150:
		await _wait(0.1)
		_watch(ambient)
	_watching = false
	var taken := int(ambient.stats.get("walkers_taken_off", 0)) - taken0
	_check(taken > 0 and _freed_seen == 0 and ambient.walkers.size() < before,
		"P2 the rain comes: %d on foot before, %d after 15 s of storm (wanted %d); %d taken off, %d watched leave the world, %d of them in a player's view" % [
			before, ambient.walkers.size(), int(ambient.stats.get("people_wanted", -1)), taken, _freed, _freed_seen])

	# P2b: a bus at its doors calls walkers aboard; each is counted once (item 259: they were left among
	# the walkers as well as in the bus's boarding, the service's people_out() rose with no walker gone,
	# and the trim for a rule turned down by hand, ambient.gd's "gone at once", took one off in view)
	await _bus_counts(main, ambient)

	# P3: a doorway out of the rain (the street emptied first, so that the walkers of the script do
	# not stand in the same doorway: those over the rule's number are gone at once)
	_hold("clear")
	Rules.set_value("base:pedestrians", 0)
	await _wait(2.0)
	var door := _v(place["door"])
	var way := _v(place["way"])
	var side := Vector3(way.z, 0, -way.x)
	var foot := door + way * 3.0
	var rain_umb := _num("rain", "umbrellas", 0.0)
	var dry_pick := _pick(func(s): return s >= rain_umb + 0.05)
	var wet_pick := _pick(func(s): return s < rain_umb - 0.05)
	var bare: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), foot + side * 1.5 + Vector3.UP), "path": [foot + side * 6.0, foot - side * 6.0], "pick": dry_pick, "armed": false})
	var umb: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), foot - side * 1.5 + Vector3.UP), "path": [foot - side * 6.0, foot + side * 6.0], "pick": wet_pick, "armed": false})
	await _wait(3.0)
	var rec := _record()
	var open_now: bool = not rec.is_empty() and not keeper.is_shut(rec)
	_hold("rain")
	var t0 := Time.get_ticks_msec()
	var reached := -1.0
	var fastest := 0.0
	while Time.get_ticks_msec() - t0 < 15000:
		await get_tree().physics_frame
		if is_instance_valid(umb) and umb.cover == null:
			fastest = maxf(fastest, Vector2(umb.linear_velocity.x, umb.linear_velocity.z).length())
		if is_instance_valid(bare) and _flat(bare.global_position, door) < 0.6 and Vector2(bare.linear_velocity.x, bare.linear_velocity.z).length() < 0.3:
			reached = (Time.get_ticks_msec() - t0) / 1000.0
			break
	await _wait(3.0)
	var still: bool = is_instance_valid(bare) and _flat(bare.global_position, door) < 0.6
	var umb_ok: bool = is_instance_valid(umb) and umb.umbrella and umb.cover == null and _flat(umb.global_position, door) > 1.5 and fastest > umb.walk_speed * (1.0 + (hurry - 1.0) * 0.5)
	_check(open_now and reached >= 0.0 and still and is_instance_valid(bare) and not bare.umbrella and umb_ok,
		"P3 the rain (%.2f) passes 0.5: the shop open %s; the walker with no umbrella (number %d) in its doorway after %s s (15), still there 3 s on %s; the one with an umbrella (number %d) carries it %s, %.1f m from the door, fastest %.2f m/s (dry %.2f, hurry %.2f)" % [
			_num("rain", "rain", 0.0), open_now, dry_pick, ("%.1f" % reached) if reached >= 0.0 else "never", still, wet_pick,
			umb.umbrella if is_instance_valid(umb) else false, _flat(umb.global_position, door) if is_instance_valid(umb) else -1.0, fastest,
			umb.walk_speed if is_instance_valid(umb) else 0.0, hurry])

	# P4: it eases; on again
	var stood: float = bare.sheltered if is_instance_valid(bare) else 0.0
	_hold("clear")
	t0 = Time.get_ticks_msec()
	var left := -1.0
	while Time.get_ticks_msec() - t0 < 8000:
		await get_tree().physics_frame
		if is_instance_valid(bare) and _flat(bare.global_position, door) > 1.5:
			left = (Time.get_ticks_msec() - t0) / 1000.0
			break
	await _wait(0.6)
	_check(left >= 0.0 and is_instance_valid(umb) and not umb.umbrella and is_instance_valid(bare) and bare.cover == null,
		"P4 clear again: the walker stood %.1f s in the doorway and is 1.5 m out of it after %s s (8); the other's umbrella down %s" % [
			stood, ("%.1f" % left) if left >= 0.0 else "never", is_instance_valid(umb) and not umb.umbrella])

	# P5: the guest's umbrellas, the street full again and raining
	Rules.set_value("base:pedestrians", RULE_PEOPLE)
	waited = 0.0
	while ambient.walkers.size() < RULE_PEOPLE - 1 and waited < 25.0:
		await _wait(0.5)
		waited += 0.5
	_hold("rain")
	await _wait(2.5)
	var who: Dictionary = {}
	var carrying := 0
	for n in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(n) and n.minds_rain and not n.dead:
			who[str(n.name)] = n.umbrella
			carrying += 1 if n.umbrella else 0
	Net.share("wxpeople_who", who)
	started = Time.get_ticks_msec()
	while _guest_reports.size() < 1 and Time.get_ticks_msec() - started < 15000:
		await get_tree().physics_frame
	_check(_guest_reports.size() >= 1 and _guest_reports[0][0] and carrying > 0 and carrying < who.size(),
		"P5 in rain the host has %d minding it, %d with an umbrella; the guest: %s" % [who.size(), carrying, _guest_reports[0][1] if _guest_reports.size() >= 1 else "no report in 15 s"])

	# P6: the window at 20 m
	Rules.set_value("base:pedestrians", 0)
	_hold("clear")
	for n in [bare, umb]:
		if is_instance_valid(n):
			n.queue_free()
	Rules.set_value("base:time_of_day", 3.0)       # (the shop shut, so its keeper, a witness, is gone; the weather is held whatever the hour)
	me.teleport(_aside(1.0))
	await _wait(2.0)
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var w_at := Vector3.INF
	var why_not: Array = []
	for k in 16:
		var dir := Vector3.FORWARD.rotated(Vector3.UP, k * TAU / 16.0)
		var cand: Vector3 = me.global_position + dir * 18.0       # (at the player's height: the ground below within a metre of theirs)
		var down := space.intersect_ray(PhysicsRayQueryParameters3D.create(cand + Vector3.UP * 1.0, cand + Vector3.DOWN * 2.0, 0xFFFFFFFF, [me.get_rid()]))
		if down.is_empty() or absf((down["position"] as Vector3).y + 0.95 - me.global_position.y) > 1.0:
			why_not.append("%d: no ground level with theirs" % k)
			continue
		cand.y = (down["position"] as Vector3).y + 0.95
		var q := PhysicsRayQueryParameters3D.create(cand + Vector3.UP * 1.5, me.global_position + Vector3.UP * 0.9, 0xFFFFFFFF, [me.get_rid()])      # (police.gd's own line)
		var hit := space.intersect_ray(q)
		if hit.is_empty():
			w_at = cand
			break
		why_not.append("%d: %s" % [k, str(hit.get("collider"))])
	var crime: Dictionary = {}
	var crimes: Dictionary = Mods.data("crimes")
	for id in crimes:
		if str(id).ends_with("vandalism"):
			crime = crimes[id]
	if w_at == Vector3.INF or crime.is_empty():
		_check(false, "P6 a clear line 20 m from the player (%s; the player at %s; %s) and the vandalism crime (%s)" % [w_at, me.global_position, ", ".join(why_not.slice(0, 6)), not crime.is_empty()])
		await _end()
		return
	var witness: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), w_at), "path": [w_at], "armed": false})
	await _wait(1.5)
	var others := 0
	for n in get_tree().get_nodes_in_group("npcs"):
		if n != witness and is_instance_valid(n) and not n.dead and n.global_position.distance_to(me.global_position) < 30.0:
			others += 1
			print("WEATHERS P6 near the player: %s %.1f m off, aboard '%s', %s" % [n.name, n.global_position.distance_to(me.global_position), n.get("aboard"), _whose(n)])
	var line_hit := "nothing"
	if is_instance_valid(witness):
		var lq := PhysicsRayQueryParameters3D.create(witness.global_position + Vector3.UP * 1.5, me.global_position + Vector3.UP * 0.9, 0xFFFFFFFF, [me.get_rid(), witness.get_rid()])
		var lh := space.intersect_ray(lq)
		if not lh.is_empty():
			line_hit = "%s at %s" % [str(lh.get("collider")), str(lh.get("position"))]
	var info := {"by": multiplayer.get_unique_id()}
	_hold("clear")
	await _wait(0.7)
	var clear_why: String = police.not_a_crime(info, crime)
	var clear_sight: float = float(police.response.get("sight", 0.0)) * police._seen_share()
	_hold("fog")
	await _wait(0.7)
	var fog_why: String = police.not_a_crime(info, crime)
	var fog_sight: float = float(police.response.get("sight", 0.0)) * police._seen_share()
	var dist: float = witness.global_position.distance_to(me.global_position) if is_instance_valid(witness) else -1.0
	_check(clear_why == "" and fog_why.begins_with("unseen") and others == 0 and dist > 12.5 * 1.1 and dist < 25.0 * 0.95 and absf(fog_sight - clear_sight * _num("fog", "seen", 1.0)) < 0.01,
		"P6 the window at %.1f m from a witness (put at %s, now at %s; the player at %s; the line meets %s; nobody else within 30 m: %d): clear '%s' (heat), fog '%s' (none); the police's sight %.1f m in clear, %.1f in fog" % [
			dist, w_at, witness.global_position if is_instance_valid(witness) else Vector3.INF, me.global_position, line_hit, others, clear_why, fog_why, clear_sight, fog_sight])
	Rules.set_value(Weather.RULE, false)
	Rules.set_value(Weather.HOLD, 0)
	await _end()


func _guest() -> void:
	var started := Time.get_ticks_msec()
	while not Net.shared.has("wxpeople_place") and Time.get_ticks_msec() - started < 120000:
		await get_tree().physics_frame
	place = Net.shared.get("wxpeople_place", {})
	if not place.is_empty():
		main.local_player().teleport(_aside(-1.0))
	while not Net.shared.has("wxpeople_who") and not Net.shared.has("wxpeople_end") and Time.get_ticks_msec() - started < 240000:
		await get_tree().physics_frame
	await _wait(0.6)
	var who: Dictionary = Net.shared.get("wxpeople_who", {})
	var same := 0
	var differ: Array = []
	var missing := 0
	var mine := 0
	for n in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(n) and n.minds_rain and n.umbrella:
			mine += 1
	for key in who:
		var n: Node = null
		for c in get_tree().get_nodes_in_group("npcs"):
			if str(c.name) == key:
				n = c
				break
		if n == null:
			missing += 1
		elif bool(n.umbrella) == bool(who[key]):
			same += 1
		else:
			differ.append(key)
	var ok := not who.is_empty() and differ.is_empty() and same >= who.size() - missing and same >= 5
	var text := "%d the same, %d differ%s, %d not here; %d carrying here" % [same, differ.size(), "" if differ.is_empty() else " (" + ", ".join(differ.slice(0, 4)) + ")", missing, mine]
	print("WEATHERS guest umbrellas %s %s" % [text, "PASS" if ok else "FAILED"])
	_report.rpc_id(1, ok, text)
	while not Net.shared.has("wxpeople_end") and Time.get_ticks_msec() - started < 300000:
		await get_tree().physics_frame
	await _wait(0.3)
	# (the guest's own summary: the sweep reads the guest's log since Iteration 447, and a guest that began
	# its WEATHERS lines with none was red on every run, item 259)
	print("WEATHERS guest: %s" % ("PASS" if ok else "FAIL (umbrellas: %s)" % text))
	get_tree().quit(0)


## The far crowd's people wanted now (the number it fills its rings by), worked out again.
func _far_people() -> float:
	var fc: Node = main.far_crowd
	fc._look_round(main.local_player().global_position)
	return roundf(fc._walk_fill * fc.NEAR_PAVEMENT / fc.WALK_SLOT) if fc.get("_walk_fill") != null else -1.0


## A person's number whose umbrella share passes `test`.
func _pick(test: Callable) -> int:
	for p in range(4000, 9000):
		if test.call((Figure.number_for(p, "umbrella") % 1000) / 1000.0):
			return p
	return 4000


func _watch(ambient: Node) -> void:
	for w in ambient.walkers:
		var n: Node = w["node"]
		if is_instance_valid(n) and not _watched.has(n):
			_watched[n] = true
			n.tree_exiting.connect(_left.bind(n, ambient))


## Which list has `n` (item 260): the traffic's walkers, the bus service's (boarding, riding, waiting), or none.
func _whose(n: Node) -> String:
	var ambient: Node = Hooks.get_node_or_null("base_ambient")
	var said := ""
	if ambient != null and ambient.walkers.any(func(w): return is_same(w["node"], n)):
		said += " walker"
	var svc: Node = Hooks.get_node_or_null("base_buses")
	if svc != null:
		for c in svc.buses:
			if (c["boarding"] as Array).has(n):
				said += " boarding"
			if (c["riders"] as Array).any(func(rd): return is_same(rd["node"], n)):
				said += " riding"
		for r in svc.routes:
			for st in r["stops"]:
				if (st["waiting"] as Array).has(n):
					said += " waiting"
	return "in:" + (said if said != "" else " no list")


func _left(n: Node, ambient: Node) -> void:
	if not _watching:
		return
	_freed += 1
	if not n.dead and ambient._in_view(main, (n as Node3D).global_position) != INF:
		_freed_seen += 1
		# Who it was (item 260): still a walker, the bus service's (and which list), how near a bus.
		var walker: bool = ambient.walkers.any(func(w): return is_same(w["node"], n))
		var svc: Node = Hooks.get_node_or_null("base_buses")
		var lists := ""
		var bus_d := INF
		if svc != null:
			for c in svc.buses:
				if is_instance_valid(c["node"]):
					bus_d = minf(bus_d, (c["node"] as Node3D).global_position.distance_to((n as Node3D).global_position))
				if (c["boarding"] as Array).has(n):
					lists += " boarding"
				if (c["riders"] as Array).any(func(rd): return is_same(rd["node"], n)):
					lists += " riding"
			for r in svc.routes:
				for st in r["stops"]:
					if (st["waiting"] as Array).has(n):
						lists += " waiting"
		print("WEATHERS left in view: %s, a walker still %s, the bus service's:%s, nearest bus %.1f m, aboard '%s', walkers %d, the service's people %d, taken off %d" % [
			n.name, walker, lists if lists != "" else " no", bus_d, n.get("aboard"), ambient.walkers.size(), svc.people_out() if svc != null else -1, int(ambient.stats.get("walkers_taken_off", 0))])


## P2b (item 259): a bus sent to the street corner nearest the player, a dozen walkers put at its door,
## its doors opened (buses.gd's own _open). Those it calls aboard must leave the walkers' list as they
## join its boarding: the walkers and the service's people (people_out) are as many after as before.
func _bus_counts(m: Node, ambient: Node) -> void:
	var service: Node = Hooks.get_node_or_null("base_buses")
	if service == null or service.routes.is_empty():
		_check(false, "P2b a bus route to send a bus on")
		return
	_hold("clear")
	var waited := 0.0
	while ambient.walkers.size() < 16 and waited < 20.0:
		await _wait(0.5)
		waited += 0.5
	var me: Node3D = m.local_player()
	var r: Dictionary = service.routes[0]
	var path: Array = r["path"]
	var leg := 0
	var best := INF
	for i in path.size():
		var d: float = m.city.corner_pos(path[i]).distance_to(me.global_position)
		if d < best:
			best = d
			leg = i
	var c: Dictionary = service.send_for_test(m, 0, leg, 0.35)
	if c.is_empty():
		_check(false, "P2b a bus sent out on leg %d of route 0" % leg)
		return
	var door_at: Vector3 = (c["node"] as Node3D).to_global(c["door"])
	var at_door: Array = []
	# (three always left for a player's view below: item 260, with 11 walkers out all 11 went to the door, none
	# was left to put in view, and the second half failed on an empty test, not on the street)
	var door_most := mini(12, ambient.walkers.size() - 3)
	for w in ambient.walkers:
		var n = w["node"]
		if is_instance_valid(n) and not n.dead and n.aboard == "" and at_door.size() < door_most:
			at_door.append(n)
	for k in at_door.size():
		(at_door[k] as Node3D).global_position = door_at + Vector3(1.0 + 0.5 * (k % 4), 0.0, 0.5 * (k / 4))
	# The last few on the list (the trim's pop_back takes those) put where a player sees them, 12 m or more
	# from the door: the keep that follows must not take any of them off.
	var seen_put: Array = []
	var spots: Array = []
	for p in m.players.get_children():
		var fwd: Vector3 = -(p as Node3D).global_basis.z * Vector3(1, 0, 1)
		var side := Vector3(fwd.z, 0, -fwd.x)
		for d in [5.0, 7.0, 9.0, 4.0]:
			for s in [0.0, 1.5, -1.5]:
				var at: Vector3 = (p as Node3D).global_position + fwd.normalized() * d + side * s
				if _flat(at, door_at) >= 12.0 and ambient._in_view(m, at) != INF:
					spots.append(at)
	for i in range(ambient.walkers.size() - 1, -1, -1):
		var n = ambient.walkers[i]["node"]
		if seen_put.size() >= 3 or seen_put.size() >= spots.size():
			break
		if is_instance_valid(n) and not n.dead and not at_door.has(n):
			(n as Node3D).global_position = spots[seen_put.size()]
			seen_put.append(n)
	var sum0: int = ambient.walkers.size() + int(service.people_out())
	seed(259)                            # (the one in three who come: the same ones every run)
	service._open(m, ambient, c, r["stops"][int(c["stop_i"])])
	randomize()
	var called := 0
	var twice := 0
	for npc in c["boarding"]:
		if at_door.has(npc):
			called += 1
		for w in ambient.walkers:
			if is_same(w["node"], npc):
				twice += 1
	var sum1: int = ambient.walkers.size() + int(service.people_out())
	_check(called > 0 and twice == 0 and sum1 == sum0,
		"P2b a bus opens its doors with %d walkers at them: %d of them called aboard, %d counted among the walkers as well as boarding; walkers and the bus's people %d before, %d after" % [
			at_door.size(), called, twice, sum0, sum1])
	# One keep of the street at once, every walker watched: nobody it takes off is in a player's view.
	var was := [_freed, _freed_seen]
	_freed = 0
	_freed_seen = 0
	_watch(ambient)
	_watching = true
	ambient._keep_population(m)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_watching = false
	var kept_seen := seen_put.filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion()).size()
	_check(seen_put.size() > 0 and _freed_seen == 0 and kept_seen == seen_put.size(),
		"P2b and the street kept at once: %d put in a player's view (%d places seen there), %d of them still there; %d taken off in all, %d of them in a player's view" % [
			seen_put.size(), spots.size(), kept_seen, _freed, _freed_seen])
	_freed = was[0]
	_freed_seen = was[1]
	service._take_away(ambient, c)
	await _wait(1.0)


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


## The nearest shop to the spawn with a door, from the blocks' records (tools/shop_hours.gd's way).
func _find_place() -> Dictionary:
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var spawn := Vector2(float(s[0]), float(s[2]))
	var cs: float = main.city.cell_size
	var best := {}
	var best_d := INF
	for k: Vector2i in main.city.cells:
		var cell: Dictionary = main.city.cells[k]
		var block_id := str(cell.get("block_id", ""))
		if not keeper.places.has(block_id) or Vector2(k.x * cs, k.y * cs).distance_to(spawn) > 1500.0:
			continue
		var bs: Array = cell["block"].get("buildings", [])
		for i in bs.size():
			var b: Dictionary = bs[i]
			if keeper.trade_of(block_id, b) != "shop":
				continue
			var p: Array = b["pos"]
			var c := Vector2(k.x * cs + float(p[0]), k.y * cs + float(p[2]))
			var floor_y: float = main.city.surface(c.x, c.y)
			var list: Array = keeper.doors_of(b, Vector3(c.x, floor_y, c.y))
			if list.is_empty() or c.distance_to(spawn) >= best_d:
				continue
			best_d = c.distance_to(spawn)
			var door: Vector3 = list[0]["at"]
			var way := Vector3(door.x - c.x, 0, door.z - c.y)
			way = Vector3(signf(way.x), 0, 0) if absf(way.x) > absf(way.z) and (list[0]["size"] as Vector3).x < (list[0]["size"] as Vector3).z else Vector3(0, 0, signf(way.z))
			var foot := Vector3(door.x, floor_y + 0.15, door.z)
			best = {"cell": [k.x, k.y], "index": i, "door": [foot.x, foot.y, foot.z], "out": [foot.x + way.x * 1.5, foot.y, foot.z + way.z * 1.5], "way": [way.x, way.y, way.z]}
	return best


func _v(a) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


func _aside(s: float) -> Vector3:
	var way := _v(place["way"])
	return _v(place["out"]) + way * 1.0 + Vector3(way.z, 0, -way.x) * 2.5 * s


func _record() -> Dictionary:
	var k := "%d,%d:%d:0" % [int(place["cell"][0]), int(place["cell"][1]), int(place["index"])]
	return keeper.doors.get(k, {})
