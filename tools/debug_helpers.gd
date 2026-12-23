extends Node
## Check (item 294, part two): the testers' debug menu's helpers for playing a test
## (core/debug_menu.gd ask, core/debug/helpers.gd), the host and one guest.
##     host:   -- --host --debughelp [--port=N]
##     guest:  -- --join=127.0.0.1 --debughelp --at=40,40 [--port=N]
##     ... --debughelp-break=gate   the host does not ask whether the cheat is on: H0 and G0 must FAIL
##     ... --debughelp-break=slow   slow motion starting multiplies the cars' speeds: H2 must FAIL
##   H0  off: with the cheat off, the host's own asks (stand, god, traffic off, weather) change nothing;
##   G0  a guest's ask with the cheat off changes nothing (it asks for god mode as it joins);
##   G1  with the cheat on, the guest's asks are done by the host: god mode for the guest, the pace
##       at a half (and the guest's own machine at a half too: the guest prints it), traffic off;
##       and the guest started with --at=40,40 stands there;
##   H1  freeze: the game paused, none of its physics frames runs in half a second and moving cars
##       stand; a step runs one, five steps five; let go, no car has gained speed;
##   H2  slow motion: a quarter second of the game's takes a second, and cars moving when it
##       starts keep their speed (none flung);
##   H3  god mode: 500 harm leaves the player whole; off again, 10 harm takes 10;
##   H4  traffic off: the rule goes to 0 and the town's cars go; on again, the rule comes back;
##   H5  spawn: three vehicles of different kinds, each made in front of the player (an aircraft on the
##       runway); and the aircraft asked for where it cannot go, inside a wall and 4 m ahead of the asker, is
##       not made and the asker is told why: --spawn-unclear and --spawn-break=anyway must FAIL;
##   H6  weather and hour: held at rain, the weather is rain; the hour set to 22; the clock 60 times
##       faster moves the hour on; at x1 the day's length comes back;
##   H7  save this place: a line in places_<date>.txt with where, the way faced and the note;
##   H8  the cheat off puts all back: pace 1, no god mode, traffic, day length and weather hold.
## Ends DEBUGHELP: PASS or DEBUGHELP: FAIL (n) on the host; the guest ends "DEBUGHELP guest: done".

const Helpers := preload("res://core/debug/helpers.gd")
const Weather := preload("res://core/weather.gd")
const Vehicle := preload("res://core/vehicle.gd")

var failed := 0
var main: Node
var menu: Node


func _say(ok: bool, what: String) -> void:
	print("DEBUGHELP %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failed += 1


func _secs(s: float) -> void:        # (real seconds: the game's own may be standing)
	await get_tree().create_timer(s, true, false, true).timeout


func _wait(cond: Callable, s: float) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < s * 1000.0:
		if cond.call():
			return true
		await _secs(0.1)
	return cond.call()


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().process_frame
	menu = main.debug_menu
	process_mode = Node.PROCESS_MODE_ALWAYS
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()
	get_tree().quit()


# --- the guest ---

func _guest() -> void:
	while main.local_player() == null:
		await get_tree().process_frame
	menu.help("god", true)                      # (G0: the cheat is off)
	print("DEBUGHELP guest asked for god mode with the cheat %s" % Rules.get_value("base:debug_menu"))
	await _wait(func(): return bool(Rules.get_value("base:debug_menu", false)), 90.0)
	await _secs(0.5)
	menu.help("god", true)
	menu.help("time", 0.5)
	menu.help("traffic", false)
	var halved := await _wait(func(): return Engine.time_scale == 0.5 and menu.has_god(multiplayer.get_unique_id()), 10.0)
	var p: Node3D = main.local_player()
	print("DEBUGHELP guest %s its own pace %.2f, god mode %s, at %.1f %.1f" % ["ok  " if halved else "FAIL", Engine.time_scale, menu.has_god(multiplayer.get_unique_id()), p.global_position.x, p.global_position.z])
	await _wait(func(): return not bool(Rules.get_value("base:debug_menu", false)), 120.0)
	var back := await _wait(func(): return Engine.time_scale == 1.0 and not menu.has_god(multiplayer.get_unique_id()), 10.0)
	print("DEBUGHELP guest %s the cheat off: its own pace %.2f, god mode %s" % ["ok  " if back else "FAIL", Engine.time_scale, menu.has_god(multiplayer.get_unique_id())])
	print("DEBUGHELP guest: done")


# --- the host ---

func _guest_id() -> int:
	for c in main.players.get_children():
		if str(c.name).is_valid_int() and int(str(c.name)) != 1:
			return int(str(c.name))
	return 0


func _host() -> void:
	await _secs(3.0)
	var me: Node3D = main.local_player()
	var rules0 := {"traffic": Rules.get_value("base:traffic"), "day_length": Rules.get_value("base:day_length"),
			"hold": Rules.get_value("base:weather_hold"), "weather": Rules.get_value("base:weather")}
	print("DEBUGHELP   rules at the start: %s" % [rules0])

	# H0
	menu.ask("time", 0.0)
	menu.ask("god", true)
	menu.ask("traffic", false)
	menu.ask("weather", 4)
	var h0: bool = Engine.time_scale == 1.0 and not menu.god.has(1) and Rules.get_value("base:traffic") == rules0["traffic"] \
			and Rules.get_value("base:weather_hold") == rules0["hold"]
	_say(not bool(Rules.get_value("base:debug_menu", false)) and h0, "H0 the cheat off: the host's asks change nothing (pace %.2f, god %s, traffic %s, hold %s)" % [Engine.time_scale, menu.god.has(1), Rules.get_value("base:traffic"), Rules.get_value("base:weather_hold")])
	menu.put_back()
	menu.god.clear()

	# G0, G1
	var gid := 0
	if await _wait(func(): return _guest_id() != 0, 90.0):
		gid = _guest_id()
		await _secs(4.0)
		_say(not menu.god.has(gid), "G0 the guest (%d) asked for god mode with the cheat off: %s" % [gid, "refused" if not menu.god.has(gid) else "given"])
		Rules.set_value("base:debug_menu", true)
		var g1 := await _wait(func(): return menu.god.has(gid) and menu.time_scale() == 0.5 and int(Rules.get_value("base:traffic", -1)) == 0, 15.0)
		_say(g1, "G1 the guest's asks done by the host: god %s, pace %.2f, traffic %s" % [menu.god.has(gid), menu.time_scale(), Rules.get_value("base:traffic")])
		var gp: Node3D = main.players.get_node_or_null(str(gid))
		var gxz := Vector2(gp.global_position.x, gp.global_position.z) if gp else Vector2.INF
		_say(gxz.distance_to(Vector2(40, 40)) < 6.0, "G1 the guest started with --at=40,40 stands at %.1f %.1f (within 6 m: it is dropped a metre above the ground, and once slid 3 m; the game's own start is 50 m off)" % [gxz.x, gxz.y])
		await _secs(3.0)                       # (the guest looks at its own pace meanwhile)
		menu.ask("time", 1.0)
		menu.ask("traffic", true)
		await _secs(1.0)
	else:
		_say(false, "G0 a guest joined")
		Rules.set_value("base:debug_menu", true)

	# H1
	var counter := Node.new()                  # (a node of the game's kind: it runs only while the game does)
	var src := GDScript.new()
	src.source_code = "extends Node\nvar n := 0\nfunc _physics_process(_d: float) -> void:\n\tn += 1\n"
	src.reload()
	counter.set_script(src)
	main.add_child(counter)
	await _wait(func(): return _moving_cars(me).size() >= 1, 30.0)      # (a lambda's locals are its own: it finds, the line after takes)
	var cars1a := _moving_cars(me)
	var speed1 := {}
	for v: RigidBody3D in cars1a:
		speed1[v] = v.linear_velocity.length()
	menu.ask("time", 0.0)
	await get_tree().process_frame
	var c0: int = counter.n
	var at0 := {}
	for v: Node3D in cars1a:
		at0[v] = v.global_position
	await _secs(0.5)
	var stood: int = counter.n - c0
	var drift := 0.0
	for v in at0:                   # (untyped: a traffic car freed meanwhile is a freed instance, and a typed loop stops the script on it)
		if is_instance_valid(v):
			drift = maxf(drift, v.global_position.distance_to(at0[v]))
	menu.ask("step", 1)
	await _secs(0.4)
	var one: int = counter.n - c0 - stood
	menu.ask("step", 5)
	await _secs(0.4)
	var five: int = counter.n - c0 - stood - one
	var paused := get_tree().paused
	menu.ask("time", 1.0)
	var gained := 0.0
	for i in 6:
		await get_tree().physics_frame
		for v in speed1:
			if is_instance_valid(v):
				gained = maxf(gained, v.linear_velocity.length() - float(speed1[v]))
	counter.queue_free()
	_say(paused and stood == 0 and drift < 0.01 and one == 1 and five == 5, "H1 frozen: %d frames of the game's in half a second, %d cars moved at most %.3f m; a step ran %d, five steps %d" % [stood, at0.size(), drift, one, five])
	_say(not get_tree().paused and at0.size() >= 1 and gained < 2.0, "H1 let go, no car flung: the most any of %d gained %.1f m/s" % [at0.size(), gained])

	# H2
	await _wait(func(): return _moving_cars(me).size() >= 1, 30.0)
	var moving := _moving_cars(me)
	var before := {}
	for v: RigidBody3D in moving:
		before[v] = v.linear_velocity.length()
	menu.ask("time", 0.25)
	var worst := 0.0
	for i in 6:
		await get_tree().physics_frame
		for v in before:
			if is_instance_valid(v):
				worst = maxf(worst, v.linear_velocity.length() - float(before[v]))
	var t2 := Time.get_ticks_msec()
	await get_tree().create_timer(0.25, true, false, false).timeout      # (a quarter second of the game's)
	var took := (Time.get_ticks_msec() - t2) / 1000.0
	menu.ask("time", 1.0)
	_say(took > 0.8 and took < 1.4, "H2 slow motion x0.25: a quarter second of the game's took %.2f s" % took)
	_say(before.size() >= 1 and worst < 2.0, "H2 %d cars moving as it began (fastest %.1f m/s), none flung: the most any gained %.1f m/s" % [before.size(), before.values().max() if not before.is_empty() else 0.0, worst])

	# H3
	var hp0 := float(main.combat.health.get(1, 0.0))
	menu.ask("god", true)
	main.combat.damage(me, 500.0)
	var hp1 := float(main.combat.health.get(1, 0.0))
	menu.ask("god", false)
	main.combat.damage(me, 10.0)
	var hp2 := float(main.combat.health.get(1, 0.0))
	var dmg := float(Rules.get_value("base:damage", 1.0))
	_say(hp0 > 0.0 and hp1 == hp0 and absf(hp0 - hp2 - 10.0 * dmg) < 0.5, "H3 god mode: %.0f before, %.0f after 500 harm; off, %.0f after 10" % [hp0, hp1, hp2])

	# H4
	var cars0 := _town_cars(me)
	menu.ask("traffic", false)
	var gone := await _wait(func(): return _town_cars(me) < maxi(1, cars0 / 2), 40.0)
	var off_rule = Rules.get_value("base:traffic")
	var cars1 := _town_cars(me)
	menu.ask("traffic", true)
	_say(int(off_rule) == 0 and Rules.get_value("base:traffic") == rules0["traffic"] and (cars0 == 0 or gone),
		"H4 traffic off: the rule %s, the town's cars near %d -> %d; on again, the rule %s" % [off_rule, cars0, cars1, Rules.get_value("base:traffic")])

	# H5
	var list := Helpers.vehicles().filter(func(e): return not Mods.defs[e[0]].get("boat", false))   # (a boat is put on the water, not in front)
	var picks: Array = [list[0][0], list[list.size() / 2][0], list[list.size() - 1][0]] if list.size() >= 3 else []
	var made := 0
	# Face open ground first. The player stands where the map put them, and from some starts a street lamp
	# stood 4 m ahead: the van's boxes touched it, so it was rightly refused ("No room"), and H5 failed on
	# where it began, not on the spawn. A box 3 m wide, 2.6 m tall and 8 m long where the ask puts a
	# vehicle, the player apart, is tried every 30 degrees; the first clear heading is kept.
	var yaw0: float = me.rotation.y
	var probe := BoxShape3D.new()
	probe.size = Vector3(3.0, 2.6, 8.0)
	var pq := PhysicsShapeQueryParameters3D.new()
	pq.shape = probe
	pq.exclude = [me.get_rid()]
	var clear_at := -1
	for k in 12:
		me.rotation.y = yaw0 + k * TAU / 12.0
		var st: Transform3D = me.spawn_transform()
		pq.transform = Transform3D(st.basis, st.origin + Vector3.UP * 1.4)
		if me.get_world_3d().direct_space_state.intersect_shape(pq, 1).is_empty():
			clear_at = k
			break
	if clear_at < 0:
		me.rotation.y = yaw0
	print("DEBUGHELP   H5 faces %s" % ("open ground %d degrees round from the start" % (clear_at * 30) if clear_at >= 0 else "the start: no heading clear"))
	# An aircraft's whole sweep (wings, tail, rotor) is kept clear of the walls and of the asker (item 716,
	# core/vehicle.gd find_spot). It is asked for below on open ground, found from the map: the first
	# runway cell; and there first where it cannot go: see _blocked.
	var told: Array = []
	Hooks.on("player_told", func(i): told.append(str(i.get("text", ""))))
	var street_at: Vector3 = me.global_position
	var yaw_pick: float = me.rotation.y
	var open_at := Vector3.INF
	var runway: Array = []
	for k in main.city.cells:
		if str(main.city.cells[k].get("block_id", "")) == "base:runway":
			runway.append(k)
	runway.sort()
	if not runway.is_empty():
		var rk: Vector2i = runway[runway.size() / 2]
		open_at = Vector3(rk.x * main.city.cell_size, 0, rk.y * main.city.cell_size)
		open_at.y = main.city.surface(open_at.x, open_at.z) + 1.0
	print("DEBUGHELP   H5 open ground for the aircraft: %s" % ("the middle runway cell, %d of them" % runway.size() if open_at != Vector3.INF else "none found"))
	for id in picks:
		var def: Dictionary = Mods.defs[id]
		var flies: bool = not def.get("flight", {}).is_empty()
		if flies:
			if open_at == Vector3.INF:
				print("DEBUGHELP   %s not asked for: no open ground found" % id)
				continue
			me.velocity = Vector3.ZERO
			me.global_position = open_at
			await _secs(3.0)               # (the ground is built round the player)
			me.rotation.y = yaw_pick
			await _blocked(me, id, told)
		else:
			me.global_position = street_at
			me.velocity = Vector3.ZERO
		me.rotation.y = yaw_pick          # (the heading found clear above)
		var had := {}
		for v in get_tree().get_nodes_in_group("vehicles"):
			had[v] = true
		var ask_at: Transform3D = me.spawn_transform()
		if flies:
			# The sweep from 4 m ahead would reach the asker: ask from 14 m ahead (the game's own sweep decides).
			var sweep: AABB = Vehicle.air_reach(def).grow(0.3)
			var mine: Vector3 = ask_at.basis.inverse() * (me.global_position - ask_at.origin)
			if absf(mine.x - sweep.get_center().x) < sweep.size.x * 0.5 + 0.8 and absf(mine.z - sweep.get_center().z) < sweep.size.z * 0.5 + 0.8:
				ask_at.origin += -ask_at.basis.z * 10.0
		menu.ask("spawn", [id, ask_at])
		await _wait(func(): return _new_vehicle(had, id) != null, 3.0)
		var found: Node3D = _new_vehicle(had, id)
		if found:
			var to := found.global_position - me.global_position
			var ahead := to.dot(-me.global_basis.z)
			print("DEBUGHELP   spawned %s (%s) %.1f m off, %.1f m ahead" % [id, str(found.get("def_id")), to.length(), ahead])
			if ahead > 0.0 and to.length() < 25.0:
				made += 1
			main.request_remove(found.name)
			await _secs(0.3)
		else:
			print("DEBUGHELP   %s not made (no new vehicle of that id in 3 s)" % id)
	me.global_position = street_at
	me.velocity = Vector3.ZERO
	me.rotation.y = yaw0
	_say(list.size() >= 3 and made == 3, "H5 %d of 3 vehicles (%s) made in front of the player, of %d in data" % [made, ", ".join(picks), list.size()])

	# H6
	menu.ask("weather", 4)
	var rain := await _wait(func(): return str(Weather.now().get("state", "")) == "rain", 5.0)
	menu.ask("hour", 22.0)
	var at22 := absf(float(Rules.get_value("base:time_of_day")) - 22.0) < 0.05
	menu.ask("clock", 60)
	var dl := float(Rules.get_value("base:day_length", 0.0))
	var h_a := float(Rules.get_value("base:time_of_day"))
	await _secs(3.0)
	var moved := fposmod(float(Rules.get_value("base:time_of_day")) - h_a, 24.0)
	menu.ask("clock", 1)
	var own_back: bool = Rules.get_value("base:day_length") == rules0["day_length"]
	_say(rain, "H6 the weather held at rain: it is %s" % Weather.now().get("state", ""))
	var want_dl := (float(rules0["day_length"]) if float(rules0["day_length"]) > 0.0 else 60.0) / 60.0
	_say(at22 and absf(dl - want_dl) < 0.01 and moved > 0.5 and own_back, "H6 the hour set to 22 (%s); x60 the day %.2f min long, the hour on %.2f in 3 s; x1 gives back %s" % [at22, dl, moved, Rules.get_value("base:day_length")])

	# H7
	main.play_info.log_dir = "user://debughelp_%d/" % multiplayer.multiplayer_peer.get_instance_id()
	var path: String = main.play_info.places_path()
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)
	var row: String = main.play_info.save_place("the kerb\there, a note")
	var text := FileAccess.get_file_as_string(path)
	var px := "x=%.1f" % me.global_position.x
	_say(text.strip_edges() == row and row.contains(px) and row.contains("heading=") and row.ends_with("note=the kerb here, a note"), "H7 saved: %s" % row.replace("\t", " "))
	DirAccess.remove_absolute(path)
	DirAccess.remove_absolute(main.play_info.log_dir)

	# H8
	menu.ask("time", 0.5)
	menu.ask("god", true)
	menu.ask("traffic", false)
	menu.ask("clock", 10)
	menu.ask("weather", 5)
	Rules.set_value("base:debug_menu", false)
	await _secs(0.5)
	var now := {"traffic": Rules.get_value("base:traffic"), "day_length": Rules.get_value("base:day_length"),
			"hold": Rules.get_value("base:weather_hold"), "weather": Rules.get_value("base:weather")}
	_say(Engine.time_scale == 1.0 and menu.god.is_empty() and now == rules0, "H8 the cheat off puts all back: pace %.2f, god %s, rules %s" % [Engine.time_scale, menu.god.keys(), now])
	menu.ask("god", true)
	_say(menu.god.is_empty(), "H8 and with it off, a new ask is refused")

	if gid != 0:
		await _wait(func(): return _guest_id() == 0, 15.0)
	print("DEBUGHELP: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))


## The vehicle of `id` a player's ask made (main.gd request_spawn marks it "spawned_by") that was not there
## before: a traffic car the town put out meanwhile (H4 turns the traffic back on just before) is not the
## one asked for, even of the same kind. Before, any new vehicle passed: H5 counted a borg_220 49 m off as
## the airliner ("spawned base:airliner (base:borg_220)"), and a town van 53 m off as the van.
## The aircraft `id` asked for where it cannot go, on the open runway: refused, both ways round. No new
## aircraft may stand there, and the asker must be told why (until 2026-12-23 one made in the street
## passed, "there being room", so the rule could be switched off unseen: --spawn-unclear, Codex).
## First inside a block of wall as wide as its sweep and the 12 m find_spot steps back, the asker well
## clear of it. Then as the menu's own button asks (core/debug/helpers.gd spawn), 4 m ahead with
## nothing aimed at: refused, or made with its whole sweep clear of the asker.
func _blocked(me: Node3D, id: String, told: Array) -> void:
	var sweep: AABB = Vehicle.air_reach(Mods.defs[id]).grow(0.3)
	var wide := maxf(sweep.size.x, sweep.size.z) + 30.0
	var from: Transform3D = me.global_transform
	var at := Transform3D(from.basis.orthonormalized(), from.origin - from.basis.z * (wide * 0.5 + maxf(sweep.size.x, sweep.size.z) + 15.0) + Vector3.UP)
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(wide, 30.0, wide)
	shape.shape = box
	wall.add_child(shape)
	main.add_child(wall)
	wall.global_position = at.origin
	await _secs(0.3)
	var got: Array = await _ask_for(id, at, told)
	_say(got[0] == null and str(got[1]).begins_with("No room"), "H5 the %s asked for inside a wall is %s, and the asker was told \"%s\"" % [id, "refused" if got[0] == null else "MADE", got[1]])
	if got[0]:
		main.request_remove(got[0].name)
	wall.queue_free()
	await _secs(0.5)
	var near: Transform3D = me.global_transform
	near = Transform3D(Basis(Vector3.UP, me.rotation.y), near.origin - near.basis.z * 4.0 + Vector3.UP * 1.5)      # (core/player.gd spawn_transform, nothing aimed at)
	got = await _ask_for(id, near, told)
	var ok: bool = got[0] == null and str(got[1]).begins_with("No room")
	if got[0]:
		var mine: Vector3 = (got[0] as Node3D).global_transform.affine_inverse() * me.global_position
		ok = absf(mine.x - sweep.get_center().x) > sweep.size.x * 0.5 or absf(mine.z - sweep.get_center().z) > sweep.size.z * 0.5
		main.request_remove(got[0].name)
	_say(ok, "H5 the %s asked for 4 m ahead, as the menu does with nothing aimed at, is %s, and the asker was told \"%s\"" % [id, "refused" if got[0] == null else "made clear of the asker" if ok else "MADE ON THE ASKER", got[1]])
	await _secs(0.5)


## [the new vehicle or null, what the asker was told] of one ask, looked for until 1.5 s after the first
## answer: a refusal told and the aircraft made all the same is both.
func _ask_for(id: String, at: Transform3D, told: Array) -> Array:
	var had := {}
	for v in get_tree().get_nodes_in_group("vehicles"):
		had[v] = true
	var before := told.size()
	menu.ask("spawn", [id, at])
	await _wait(func(): return _new_vehicle(had, id) != null or told.size() > before, 3.0)
	await _secs(1.5)
	return [_new_vehicle(had, id), "" if told.size() == before else str(told[before])]


func _new_vehicle(had: Dictionary, id: String) -> Node3D:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not had.has(v) and not v.is_queued_for_deletion() and str(v.get("def_id")) == id and v.has_meta("spawned_by"):
			return v
	return null


func _moving_cars(me: Node3D) -> Array:
	return get_tree().get_nodes_in_group("vehicles").filter(func(v): return v is RigidBody3D and (v as RigidBody3D).linear_velocity.length() > 4.0 and (v as Node3D).global_position.distance_to(me.global_position) < 300.0)


func _town_cars(_me: Node3D) -> int:     # (the town's driven cars: mods/base/scripts/ambient.gd keeps them)
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	return (amb.cars as Array).filter(func(c): return is_instance_valid(c.get("node"))).size() if amb else 0
