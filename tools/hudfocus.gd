extends Node
## Test: the bottom row of the HUD only while it is relevant (core/hud_focus.gd,
## mods/base/hud/focus.json).
##     -- --host --hudfocus [--port=N]          (needs no window)
##     a guest: -- --host --hudfocus-host --port=N   and   -- --join=127.0.0.1 --port=N --hudfocus
##     (the host half prints the guest's lines as the guest sends them, and quits once it has gone)
## Alone, on the airport's runway (nothing to hit), the player:
##   H1 on foot with the hands free: the weapons row is not seen, the crosshair is
##   F1 fight mode by the hands key (set_hands): the row fades in and is seen
##   F2 a menu opened (options) in fight mode: the row is gone; closed, it is back
##   F3 the hands put away: the row fades out (part-way at one moment, then gone)
##   F4 a blow taken (the host's force_combat): the row is seen; hands away again, gone
##   F5 a weapon changed by script: the row is seen (fight mode, and the linger)
##   H2 in a sedan: the weapons row is not (visible false), nor the crosshair, and the whole bottom row is gone,
##      so the driving HUD's bottom edge is within EDGE px of the screen's
##   H3 at a helicopter's controls: no weapons row, and the flying instruments' bottom edge
##      is within EDGE px of the screen's bottom, at 1280x720, 1920x1080 and 2560x1080; no
##      two parts of the HUD seen (status, toast, hint, corner map, flight, driving HUD,
##      vitals, weapons) lie over each other at any of the three
##   H4 out on foot again: the row fades back (part-way at one moment, full after)
##   H5 in the tank: its gun is the one thing the row shows (armed, and the row is seen), and the crosshair is up
## Ends HUDFOCUS: PASS or FAIL.
## (H2 and H3 with the hands free, as before; H4 and H5 in fight mode, so the tank's gun and
## the row coming back on foot are judged in it. G4 judges a car in fight mode.)
## As a guest (G1 to G4): on foot free, not seen; fight mode asked for, seen (the host's word,
## past own_wait); hands away, gone; in a sedan in fight mode, not seen.
## `-- --hudfocus-break` (core/hud_focus.gd) leaves the weapons row on in a vehicle: H2 and H3 must FAIL.
## `-- --hudfocus-break=fight` leaves it on out of fight mode (as before item 239): H1, F2, F3 and G1 must FAIL.

const ROAD_Z := -400.0      # the airport's runway (see tools/flight.gd)
const RUNWAY_WEST := 1262.0
const EDGE := 40.0
const SIZES := [Vector2i(1280, 720), Vector2i(1920, 1080), Vector2i(2560, 1080)]

var main: Node
var fails := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if "--hudfocus-host" in OS.get_cmdline_user_args():
		await _host_half()
		return
	if not multiplayer.is_server():
		await _guest()
		_say("HUDFOCUS: %s (%d verdicts, %d failed, guest)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
		await _wait(0.5)
		main.quit_quietly()
		return
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	# The base game shows health always (Iteration 422), which keeps the bottom row up for
	# good; H2 and H3 judge the row going when nothing in it is relevant, so health is set to
	# "relevant" here (in _alone, after the row is built), as a mod's hud/health.json may.
	await _alone()
	print("HUDFOCUS: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	_say("CHECK %s: %s" % ["ok" if ok else "FAIL", what])


## Printed here, and on a guest sent to the host's log too (core/hud_focus.gd, said).
func _say(line: String) -> void:
	print(line)
	if not multiplayer.is_server():
		main.hud_focus.said.rpc_id(1, line)


## The host half: wait for a guest to come and go (its lines arrive through hud_focus.said).
func _host_half() -> void:
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	var had := false
	var t := 0.0
	while t < 150.0:
		await _wait(0.5)
		t += 0.5
		var peers: Array = multiplayer.get_peers()
		if not had and not peers.is_empty() and "--hudfocus-break=fight" in OS.get_cmdline_user_args():
			main.hud_focus.break_fight.rpc()
		had = had or not peers.is_empty()
		if had and peers.is_empty():
			break
	if not had:
		print("HUDFOCUS: FAIL (no guest came)")
	print("HUDFOCUS-HOST: DONE")
	main.quit_quietly()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _rested() -> void:
	var me: Node = main.local_player()
	me.stamina = 1.0          # (a stamina bar up is relevant, and would keep the row)


## The names of the vitals panel's parts seen now (why the row is up, when it should not be).
func _vitals_up() -> Array:
	var out: Array = []
	for g in main.vitals.get_children():
		if (g as Control).visible:
			out.append(" ".join(g.get_children().map(func(k): return str(k.get("text")) if k is Label else "")).strip_edges())
	return out


func _row() -> Control:
	return main.weapons_panel.get_parent()


## The screen's own size, as the HUD lays itself out in it.
func _screen() -> Vector2:
	return main.hud.get_global_rect().size


func _bottom_gap(part: Control) -> float:
	return _screen().y - part.get_global_rect().end.y


## Every part of the HUD seen now, by name.
func _parts() -> Dictionary:
	var out := {}
	var named := {"status": main.status_panel, "toast": main.toast_panel, "hint": main.hints,
		"corner map": main.map_view.mini if main.map_view != null else null,
		"flight": main.flight_view._panel, "driving": main.drive_hud.panel,
		"vitals": main.vitals_panel, "weapons": main.weapons_panel}
	for k in named:
		var c: Control = named[k]
		if c != null and is_instance_valid(c) and c.is_visible_in_tree() and c.get_global_rect().size.x > 0.5:
			out[k] = c.get_global_rect()
	return out


func _overlaps() -> Array:
	var parts := _parts()
	var keys: Array = parts.keys()
	var out: Array = []
	for i in keys.size():
		for j in range(i + 1, keys.size()):
			if (parts[keys[i]] as Rect2).grow(-0.5).intersects((parts[keys[j]] as Rect2).grow(-0.5)):
				out.append("%s/%s" % [keys[i], keys[j]])
	return out


func _size(s: Vector2i) -> void:
	get_window().size = s
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame


func _alone() -> void:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(RUNWAY_WEST + 56.0, 1.0, ROAD_Z - 12.0))
	if main.weapons_panel.get_child_count() == 0:
		main.combat.build_hud()          # (the row is filled only with a window; its panel is what is judged)
	await _wait(2.5)
	main.combat.health_mode = "relevant"          # (after core/combat.gd has read its file, on the first frames)
	_rested()
	await _wait(0.5)
	var mark: Control = main.crosshair
	var offset: Vector2 = mark.get_global_transform() * (mark.size * 0.5) - main.hud.get_global_rect().get_center()
	_verdict(offset.length() <= 0.75, "crosshair centred within pixel rounding, offset %s" % offset)
	_verdict(not me.armed() and not main.weapons_panel.visible and main.crosshair.visible,
		"H1 on foot with the hands free (armed %s) the weapons row is not seen (visible %s, alpha %.2f), the crosshair is (%s)" % [me.armed(), main.weapons_panel.visible, main.weapons_panel.modulate.a, main.crosshair.visible])
	await _fight_mode(me)

	var car: Node3D = await _spawn("base:sedan", Vector3(RUNWAY_WEST + 60.0, 0.6, ROAD_Z))
	if car == null:
		_verdict(false, "H2 a sedan could be spawned and got into")
		return
	_rested()
	await _wait(0.6)
	var dh: Control = main.drive_hud.panel
	var gap: float = _bottom_gap(dh) if dh != null else 9999.0
	_verdict(not main.weapons_panel.visible and not _row().visible and gap <= EDGE and not main.crosshair.visible,
		"H2 in a sedan the weapons row is not seen (visible %s), nor the crosshair (%s), the bottom row is gone (%s), the driving HUD %.0f px from the bottom (at most %d); vitals up: %s" % [main.weapons_panel.visible, main.crosshair.visible, _row().visible, gap, EDGE, _vitals_up()])
	await _leave()

	var heli: Node3D = await _spawn("base:helicopter", Vector3(RUNWAY_WEST + 90.0, 0.6, ROAD_Z))
	if heli == null:
		_verdict(false, "H3 a helicopter could be spawned and got into")
		return
	_rested()
	main.toast("A message across the top")          # (so the toast is among the parts judged)
	await _wait(0.6)
	var notes: Array = []
	var ok: bool = not main.weapons_panel.visible and main.flight_view.showing
	for s in SIZES:
		await _size(s)
		var fp: Control = main.flight_view._panel
		var g: float = _bottom_gap(fp)
		var over: Array = _overlaps()
		ok = ok and g <= EDGE and g >= 0.0 and over.is_empty()
		notes.append("%dx%d: %.0f px, screen %.0fx%.0f, parts %s, over %s" % [s.x, s.y, g, _screen().x, _screen().y, _parts().keys(), over])
	_verdict(ok, "H3 at a helicopter's controls the weapons row is not seen (visible %s) and the flying instruments sit within %d px of the bottom, nothing lying over anything: %s" % [main.weapons_panel.visible, EDGE, "; ".join(notes)])
	await _size(SIZES[0])

	# H4: back on foot, in fight mode, the row fades in
	me.set_hands(true)
	me.auto_drive = null
	me._use()
	var t := 0.0
	var mid := -1.0
	while t < 2.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		var a: float = main.weapons_panel.modulate.a if main.weapons_panel.visible else 0.0
		if a > 0.05 and a < 0.95 and mid < 0.0:
			mid = a
	_verdict(mid > 0.0 and main.weapons_panel.visible and main.weapons_panel.modulate.a > 0.99 and _row().visible,
		"H4 out on foot again the weapons row fades back (part-way at %.2f, then %.2f, seen %s)" % [mid, main.weapons_panel.modulate.a, main.weapons_panel.visible])

	var tank: Node3D = await _spawn("base:tank", Vector3(RUNWAY_WEST + 130.0, 0.6, ROAD_Z))
	if tank == null:
		_verdict(false, "H5 a tank could be spawned and got into")
		return
	await _wait(0.6)
	_verdict(main.hud_focus.armed(tank) and main.weapons_panel.visible and _row().visible and main.crosshair.visible,
		"H5 in the tank its gun is relevant (armed %s), the row is seen (%s) and the crosshair (%s), named \"%s\"" % [main.hud_focus.armed(tank), main.weapons_panel.visible, main.crosshair.visible, tank.tank.get("name", "")])
	await _leave()


## F1 to F5, on the host: fight mode brings the row, a menu and the hands put away take it.
func _fight_mode(me: Node) -> void:
	me.set_hands(true)
	await _wait(0.6)
	_verdict(me.armed() and main.weapons_panel.visible and main.weapons_panel.modulate.a > 0.99 and _row().visible,
		"F1 fight mode by the hands key (armed %s): the row is seen (visible %s, alpha %.2f)" % [me.armed(), main.weapons_panel.visible, main.weapons_panel.modulate.a])
	main.options_panel.visible = true
	await _wait(0.5)
	var in_menu: bool = main.weapons_panel.visible
	main.options_panel.visible = false
	await _wait(0.6)
	_verdict(not in_menu and main.weapons_panel.visible,
		"F2 a menu open in fight mode: the row is gone (seen %s); closed, it is back (%s)" % [in_menu, main.weapons_panel.visible])
	me.set_hands(false)
	var mid := await _fade_seen(1.2)
	_verdict(not me.armed() and mid > 0.0 and not main.weapons_panel.visible,
		"F3 the hands put away (armed %s): the row fades out (part-way at %.2f) and is gone (seen %s)" % [me.armed(), mid, main.weapons_panel.visible])
	main.combat.force_combat(multiplayer.get_unique_id(), 3.0, "test")
	await _wait(0.6)
	var hit_seen: bool = main.weapons_panel.visible and me.armed()
	me.set_hands(false)
	await _wait(0.8)
	_verdict(hit_seen and not main.weapons_panel.visible,
		"F4 a blow taken brings fight mode and the row (%s); hands away again, gone (seen %s)" % [hit_seen, main.weapons_panel.visible])
	var order: Array = main.combat.get("order") if main.combat.get("order") is Array else []
	me.weapon = str(order[0]) if not order.is_empty() else "base:pistol"
	await _wait(0.5)
	_verdict(main.weapons_panel.visible and me.armed(),
		"F5 a weapon taken out (%s): fight mode (%s) and the row is seen (%s)" % [me.weapon, me.armed(), main.weapons_panel.visible])
	me.set_hands(false)
	await _wait(4.5)          # (the health bar stays up for its linger after a fight: core/combat.gd)


## The highest part-way alpha of the weapons row seen while it fades, over `secs`.
func _fade_seen(secs: float) -> float:
	var t := 0.0
	var mid := -1.0
	while t < secs:
		await get_tree().process_frame
		t += get_process_delta_time()
		var a: float = main.weapons_panel.modulate.a if main.weapons_panel.visible else 0.0
		if a > 0.05 and a < 0.95 and mid < 0.0:
			mid = a
	return mid


## The guest's half: what a guest sees of its own weapons row.
func _guest() -> void:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(RUNWAY_WEST + 20.0, 1.0, ROAD_Z - 12.0))
	if main.weapons_panel.get_child_count() == 0:
		main.combat.build_hud()
	await _wait(3.0)
	me.stamina = 1.0
	_verdict(not me.armed() and not main.weapons_panel.visible,
		"G1 a guest on foot with the hands free (armed %s): its weapons row is not seen (%s)" % [me.armed(), main.weapons_panel.visible])
	me.set_hands(true)
	await _wait(2.5)          # (past own_wait: the host's word now)
	_verdict(me.armed() and main.weapons_panel.visible,
		"G2 the guest in fight mode, by the host's word (armed %s): the row is seen (%s)" % [me.armed(), main.weapons_panel.visible])
	me.set_hands(false)
	await _wait(2.5)
	_verdict(not me.armed() and not main.weapons_panel.visible,
		"G3 the guest's hands put away (armed %s): the row is gone (%s)" % [me.armed(), main.weapons_panel.visible])
	me.set_hands(true)
	var car: Node3D = await _spawn("base:sedan", Vector3(RUNWAY_WEST + 24.0, 0.6, ROAD_Z))
	await _wait(0.6)
	_verdict(car != null and me.armed() and not main.weapons_panel.visible,
		"G4 the guest in a sedan in fight mode (in %s, armed %s): the row is not seen (%s)" % [car != null, me.armed(), main.weapons_panel.visible])


func _spawn(id: String, at: Vector3) -> Node3D:
	var me: Node3D = main.local_player()
	var where: Vector3 = main.ground(at)
	main.rpc_id(1, "request_spawn", id, Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.2)
	var car: Node3D = main.find_entity(id, where, 3.0)
	if car == null:
		print("HUDFOCUS ", id, ": could not be spawned")
		return null
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(1.0)
	if me.vehicle != car:
		print("HUDFOCUS ", id, ": could not get in")
		return null
	return car


func _leave() -> void:
	var me: Node3D = main.local_player()
	me.auto_drive = null
	me._use()
	await _wait(0.8)
