extends Node
## LOCAL DIAGNOSTIC, never committed: the 0.718 level-seven roof slowdown census.
##   -- --solo --map=base:region --diag0718 [--d-mode=roof|street|noheat] [--d-hold=240] [--d-back=300]
##        [--d-look=street|sky] [--d-fire=0] [--d-turn=0]
## Once a second: every NPC by owner (squad, mechs, strays, unit crews, ambient walkers, on_foot,
## other), alive or dead, rings at 80 m and 120 m (3D), physics monitors and frame times.

var main: Node
var cops: Node
var amb: Node
var me: Node3D
var mode := "roof"
var hold := 240.0
var back := 300.0
var look := "street"
var fire_every := 0.0
var turn_at := 0.0
var t0 := 0.0
var frames: Array = []        # frame ms this phase
var phase := "setup"
var phase_frames := {}
var first_seen := {}          # id -> [t, owner, def]
var exits := 0
var prev_ids := {}
var peak := {"awake": 0, "pairs": 0, "total": 0, "alive": 0}
var worst_frame := 0.0
var _last_us := 0

const ROOF := Vector3(-77.3, 20.2, -209.7)
const SQUARE := Vector3(-36.8, 8.0, -221.2)


func run(m: Node) -> void:
	main = m
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--d-mode="): mode = a.get_slice("=", 1)
		elif a.begins_with("--d-hold="): hold = float(a.get_slice("=", 1))
		elif a.begins_with("--d-back="): back = float(a.get_slice("=", 1))
		elif a.begins_with("--d-look="): look = a.get_slice("=", 1)
		elif a.begins_with("--d-fire="): fire_every = float(a.get_slice("=", 1))
		elif a.begins_with("--d-turn="): turn_at = float(a.get_slice("=", 1))
		elif a == "--d-nobus": Rules.set_value("base:buses", 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node("base_police")
	amb = Hooks.get_node_or_null("base_ambient")
	if main.debug_menu != null:
		main.debug_menu.god[1] = true
	Hooks.on("npc_killed", _killed)
	var bsvc: Node = Hooks.get_node_or_null("base_buses")
	if bsvc != null:
		for r in bsvc.routes:
			var pts := []
			for st in r.get("stops", []):
				pts.append("(%.0f,%.0f)" % [st["at"].x, st["at"].z])
			var lo := Vector2(INF, INF)
			var hi := Vector2(-INF, -INF)
			for c in r.get("path", []):
				var q: Vector3 = main.city.corner_pos(c)
				lo = Vector2(minf(lo.x, q.x), minf(lo.y, q.z))
				hi = Vector2(maxf(hi.x, q.x), maxf(hi.y, q.z))
			print("ROUTE %s stops %s corners x %.0f..%.0f z %.0f..%.0f" % [str(r.get("id", "?")), " ".join(pts), lo.x, hi.x, lo.y, hi.y])
	print("DIAG start mode=%s hold=%.0f back=%.0f look=%s fire=%.1f rev=%s" % [mode, hold, back, look, fire_every, _rev()])
	await _wait(8.0)
	var spot := ROOF if mode != "street" else SQUARE
	_place(spot)
	await _wait(2.0)
	if mode != "noheat":
		cops.heat[1] = float(cops.response["level_at"][6]) + 1.0
		cops._last_crime[1] = cops._now()
	t0 = _now()
	_last_us = Time.get_ticks_usec()
	phase = "hold"
	var next := 0.0
	var next_fire := 0.0
	while _now() - t0 < hold:
		if _now() - t0 >= next:
			next += 1.0
			_keep_at(spot)
			_sample()
		if fire_every > 0.0 and _now() - t0 >= next_fire:
			next_fire += fire_every
			_blast()
		await get_tree().physics_frame
	_summary_phase()
	phase = "back"
	_place(SQUARE)
	var t1 := _now()
	next = _now() - t0
	while _now() - t1 < back:
		if _now() - t0 >= next:
			next += 1.0
			_keep_at(SQUARE)
			_sample()
		await get_tree().physics_frame
	_summary_phase()
	print("DIAG peak awake=%d pairs=%d total=%d alive=%d worst_frame=%.1f exits=%d unique=%d" % [peak.awake, peak.pairs, peak.total, peak.alive, worst_frame, exits, first_seen.size()])
	print("DIAG done")
	get_tree().quit(0)


func _process(_dt: float) -> void:
	if phase == "setup" or _last_us == 0:
		return
	var now := Time.get_ticks_usec()
	var ms := (now - _last_us) / 1000.0
	_last_us = now
	frames.append(ms)
	worst_frame = maxf(worst_frame, ms)
	# Face the chosen way: down at the street, or the open sky (nobody "watched" by the cone).
	if turn_at > 0.0 and phase == "hold" and _now() - t0 > turn_at:
		_face(Vector3(0.05, 1, 0))
	elif look == "street":
		_face(Vector3(40.0, -14.0, -12.0))
	elif look == "sky":
		_face(Vector3(0.05, 1, 0))


func _face(dir: Vector3) -> void:
	# Body yaw toward the flat part of dir; pitch from its height. The camera follows both.
	var flat := Vector2(dir.x, dir.z)
	if flat.length() > 0.01:
		me.rotation.y = atan2(-dir.x, -dir.z)
	me.pitch = clampf(asin(clampf(dir.normalized().y, -1.0, 1.0)), -1.3, 1.3)


func _place(at: Vector3) -> void:
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(at.x, at.y + 30.0, at.z), Vector3(at.x, at.y - 30.0, at.z)))
	var y: float = (hit.position.y if not hit.is_empty() else at.y) + 1.0
	me.global_position = Vector3(at.x, y, at.z)
	if me is CharacterBody3D:
		(me as CharacterBody3D).velocity = Vector3.ZERO
	print("DIAG placed %s at %.1f,%.1f,%.1f (ray %s)" % [phase, at.x, y, at.z, "hit" if not hit.is_empty() else "miss"])


func _keep_at(at: Vector3) -> void:
	if Vector2(me.global_position.x - at.x, me.global_position.z - at.z).length() > 4.0:
		print("DIAG drifted to %s, put back" % [me.global_position])
		_place(at)


func _blast() -> void:
	# A launcher-sized blast on the street below, as the combat system makes one, if it has a hook.
	var c = main.get("combat")
	var at := SQUARE + Vector3(randf_range(-15, 15), 0.5, randf_range(-15, 15))
	if c != null and c.has_method("explode"):
		c.explode(at, {}, 1, "base:grenade_launcher")
		print("DIAG blast at %s" % [at])


func _sample() -> void:
	var owner := {}
	for peer in cops._squad:
		for o in cops._squad[peer].get("members", []):
			if is_instance_valid(o): owner[o.get_instance_id()] = "squad"
		for o in cops._squad[peer].get("mechs", []):
			if is_instance_valid(o): owner[o.get_instance_id()] = "mech"
	var strays_watched := 0
	for s in cops.strays:
		if is_instance_valid(s[0]):
			owner[s[0].get_instance_id()] = "stray"
			if not s[0].dead and cops.watched(main, s[0]):
				strays_watched += 1
	for u in cops.units:
		for o in u.get("crew", []):
			if is_instance_valid(o): owner[o.get_instance_id()] = "crew"
	if amb != null:
		for w in amb.walkers:
			if is_instance_valid(w["node"]): owner[w["node"].get_instance_id()] = "walker"
		for n in amb.on_foot:
			if is_instance_valid(n): owner[n.get_instance_id()] = "onfoot"
	var bus: Node = Hooks.get_node_or_null("base_buses")
	if bus != null and bus.get("buses") != null:
		for c in bus.buses:
			for rd in c.get("riders", []):
				if is_instance_valid(rd["node"]): owner[rd["node"].get_instance_id()] = "bus_rider"
			for n in c.get("boarding", []):
				if is_instance_valid(n): owner[n.get_instance_id()] = "bus_boarding"
		for r in bus.routes:
			for st in r.get("stops", []):
				for n in st.get("waiting", []):
					if is_instance_valid(n): owner[n.get_instance_id()] = "bus_waiting"
	var here := me.global_position
	var counts := {}
	var dead := 0
	var r80 := 0
	var r120 := 0
	var r120h := 0
	var orphan_police := 0
	var below := 0
	var other_defs := {}
	var cells := {}
	var ids := {}
	var falling := 0
	var bad := 0
	var npcs := get_tree().get_nodes_in_group("npcs")
	for n in npcs:
		if not (n is Node3D) or n.is_queued_for_deletion():
			continue
		var id: int = n.get_instance_id()
		ids[id] = true
		var p: Vector3 = (n as Node3D).global_position
		if not p.is_finite():
			bad += 1
			continue
		var who: String = owner.get(id, "")
		if who == "":
			who = "orphan_police" if n.has_meta("police_unit") else "other"
		if bool(n.get("dead")):
			dead += 1
			who += "_dead"
		counts[who] = int(counts.get(who, 0)) + 1
		if who == "other" or who == "orphan_police":
			var d := str(n.get("def_id"))
			other_defs[d] = int(other_defs.get(d, 0)) + 1
		if not first_seen.has(id):
			first_seen[id] = [_now() - t0, who, str(n.get("def_id"))]
		var dist := p.distance_to(here)
		if dist < 80.0: r80 += 1
		if dist < 120.0: r120 += 1
		if Vector2(p.x - here.x, p.z - here.z).length() < 120.0: r120h += 1
		if p.y < here.y - 6.0 and dist < 120.0: below += 1
		if n is RigidBody3D and (n as RigidBody3D).linear_velocity.y < -8.0: falling += 1
		var cell := Vector2i(floori(p.x / 4.0), floori(p.z / 4.0))
		cells[cell] = int(cells.get(cell, 0)) + 1
	for id in prev_ids:
		if not ids.has(id):
			exits += 1
	prev_ids = ids
	var top := Vector2i.ZERO
	var top_n := 0
	for c in cells:
		if cells[c] > top_n:
			top_n = cells[c]
			top = c
	if top_n >= 10 and int(_now() - t0) % 10 == 0:
		var shown := 0
		for n in npcs:
			if shown >= 4 or not (n is Node3D) or n.is_queued_for_deletion():
				continue
			var q: Vector3 = (n as Node3D).global_position
			if Vector2i(floori(q.x / 4.0), floori(q.z / 4.0)) != top:
				continue
			shown += 1
			var lv = n.get("linear_velocity")
			print("CELL npc id=%d def=%s owner=%s aboard='%s' freeze=%s parent=%s y=%.1f vel=%s path=%d pick=%s dead=%s age=%.0f meta=%s" % [n.get_instance_id(), n.get("def_id"), owner.get(n.get_instance_id(), "-"), str(n.get("aboard")), str(n.get("freeze")), n.get_parent().name, q.y, str(lv), (n.get("path") as Array).size() if n.get("path") is Array else -1, str(n.get("pick")), str(n.get("dead")), _now() - t0 - float(first_seen.get(n.get_instance_id(), [_now() - t0])[0]), str(n.get_meta_list())])
	var awake := int(Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS))
	var pairs := int(Performance.get_monitor(Performance.PHYSICS_3D_COLLISION_PAIRS))
	var islands := int(Performance.get_monitor(Performance.PHYSICS_3D_ISLAND_COUNT))
	peak.awake = maxi(peak.awake, awake)
	peak.pairs = maxi(peak.pairs, pairs)
	peak.total = maxi(peak.total, npcs.size())
	peak.alive = maxi(peak.alive, npcs.size() - dead)
	var st: Dictionary = cops.stats
	var keys := counts.keys()
	keys.sort()
	var parts := []
	for k in keys:
		parts.append("%s=%d" % [k, counts[k]])
	print("CENSUS t=%.0f %s pos=%.1f,%.1f,%.1f lvl=%d npcs=%d dead=%d r80=%d r120=%d r120h=%d below=%d falling=%d bad=%d | %s | strays=%d watched=%d | awake=%d pairs=%d islands=%d fps=%.0f phys=%.1f proc=%.1f nodes=%d | put=%d again=%d capped=%d cleared=%d heavy=%d spotted=%d | cell=%d,%d:%d exits=%d unique=%d | lens=%s" % [
		_now() - t0, phase, here.x, here.y, here.z, cops.level_of(1), npcs.size(), dead, r80, r120, r120h, below, falling, bad,
		" ".join(parts), cops.strays.size(), strays_watched, awake, pairs, islands,
		Performance.get_monitor(Performance.TIME_FPS), Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0,
		Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		int(st.get("squad_put", 0)), int(st.get("squad_again", 0)), int(st.get("strays_capped", 0)), int(st.get("cleared_people", 0)),
		int(st.get("heavy_launched", 0)), int(st.get("spotted", 0)), top.x * 4, top.y * 4, top_n, exits, first_seen.size(), str(me.get("view_lens"))])
	var aboard_orphans := 0
	var aboard_names := {}
	for n in npcs:
		if is_instance_valid(n) and str(n.get("aboard")) != "" and not owner.has(n.get_instance_id()):
			aboard_orphans += 1
			aboard_names[str(n.aboard)] = int(aboard_names.get(str(n.aboard), 0)) + 1
	var bst: Dictionary = bus.stats if bus != null else {}
	var walk_bus := 0
	for b in get_tree().get_nodes_in_group("walkable"):
		if str(b.name).begins_with("bus"): walk_bus += 1
	var tr: Node = main.get("trains")
	if tr != null and tr.get("meet_stats") != null and int(_now() - t0) % 5 == 0:
		print("TRAINS t=%.0f meet=%s" % [_now() - t0, tr.meet_stats])
	print("BUS t=%.0f sent=%d gone=%d alive_buses=%d walkable_bus=%d orphans_aboard=%d by_name=%s cleared_cars=%d" % [_now() - t0, int(bst.get("buses_sent", 0)), int(bst.get("buses_gone", 0)), bus.buses.size() if bus != null else -1, walk_bus, aboard_orphans, aboard_names, int(st.get("cleared_cars", 0))])
	if int(_now() - t0) % 15 == 0 and not other_defs.is_empty():
		print("CENSUS other_defs %s" % [other_defs])


var deaths := {}      # cause chain -> count
var deaths_aboard := 0
var deaths_n := 0
func _killed(info: Dictionary) -> void:
	var n = info.get("entity")
	deaths_n += 1
	if n != null and str(n.get("aboard")) != "":
		deaths_aboard += 1
	var chain := []
	for f in get_stack().slice(2, 7):
		chain.append("%s:%d" % [str(f.get("source", "")).get_file(), int(f.get("line", 0))])
	var key := "by=%d %s" % [int(info.get("by", 0)), " < ".join(chain)]
	deaths[key] = int(deaths.get(key, 0)) + 1
	if deaths[key] == 1:
		print("DEATH first of its kind t=%.1f aboard='%s' at=%s %s" % [_now() - t0, str(n.get("aboard")) if n != null else "?", str((n as Node3D).global_position) if n is Node3D else "?", key])


func _summary_phase() -> void:
	print("DIAG deaths=%d aboard=%d by cause %s" % [deaths_n, deaths_aboard, deaths])
	if frames.is_empty():
		return
	var s := frames.duplicate()
	s.sort()
	var n := s.size()
	print("DIAG phase=%s frames=%d p50=%.1f p95=%.1f p99=%.1f max=%.1f" % [phase, n, s[n / 2], s[int(n * 0.95)], s[mini(n - 1, int(n * 0.99))], s[n - 1]])
	frames.clear()


func _rev() -> String:
	var f := FileAccess.open("res://.git", FileAccess.READ)
	return "2d2a3f71(worktree)" if f != null else "?"


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _now() -> float:
	if OS.get_cmdline_user_args().has("--busfilm"):      # LOCAL (never committed): game time under the movie writer
		return Engine.get_physics_frames() / float(Engine.physics_ticks_per_second)
	return Time.get_ticks_msec() / 1000.0
