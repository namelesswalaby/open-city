extends Node
## Check (item 293, part one): the testers' debug menu (core/debug_menu.gd) and its overlays
## (core/debug/), each turned on in a headless run.
##     -- --host --debugmenu --port=N
##     ... --debugmenu-break=gate   the cheat ignored: D0 must FAIL
##     ... --debugmenu-break=late   blocks built while buildings are hidden wait for the half-second sweep: D4 must FAIL
##   D0  off by default: with the rule base:debug_menu off nothing turns on; the F7 action is bound;
##       the five overlays are found, in their order;
##   D1  labels: a label over walkers near the player, each saying what they do, their nerve and
##       temper and how long they have waited; a driver's says its kind and its junction;
##   D2  networks: the traffic's and the walkers' groups are counted and drawn, and a made island
##       (two junctions joined only to each other) is one group more, drawn in a colour of its own;
##   D3  collision: shapes near the player are drawn, each with the surface a step reads there;
##   D4  don't draw: each kind present is drawn no more once hidden and is drawn again after;
##       a block that streams in while buildings are hidden comes in hidden (item 305: the view
##       distance doubled to make some, and not one frame draws a building);
##       "measure each" gives every kind a number; turning the overlay off shows everything;
##   D5  view distance: x2 builds blocks twice as far out, and off puts the rule's distance back;
##   D6  all off: no overlay is left, and the menu runs nothing each frame.
## Ends DEBUGMENU: PASS or DEBUGMENU: FAIL (n).

const Networks := preload("res://core/debug/networks.gd")

var failed := 0


func _say(ok: bool, what: String) -> void:
	print("DEBUGMENU %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failed += 1


func _secs(s: float) -> void:
	await get_tree().create_timer(s).timeout


func run(main: Node) -> void:
	while not main.in_game:
		await get_tree().physics_frame
	await _secs(3.0)
	var menu: Node = main.debug_menu
	if OS.get_cmdline_user_args().has("--debugmenu-break=gate"):
		Rules.set_value("base:debug_menu", true)       # (the made fault: the cheat on before D0 looks)

	# D0
	var off_ok: bool = not bool(Rules.get_value("base:debug_menu", false))
	var refused: bool = not menu.turn("labels", true) and menu.on.is_empty()
	var ids: Array = menu.found.map(func(e): return e["id"])
	var bound := InputMap.has_action("debug_menu") and InputMap.action_get_events("debug_menu").any(func(ev): return ev is InputEventKey and ((ev as InputEventKey).physical_keycode == KEY_F7 or (ev as InputEventKey).keycode == KEY_F7))
	_say(off_ok and refused, "D0 off by default (rule %s), and an overlay will not turn on without it (%s)" % [Rules.get_value("base:debug_menu"), "refused" if refused else "turned on"])
	_say(bound, "D0 the action debug_menu is on F7")
	_say(ids.slice(0, 5) == ["labels", "networks", "collision", "hide", "view_distance"], "D0 the overlays, in order: %s" % [ids])
	Rules.set_value("base:debug_menu", true)
	menu.turn("labels", false)

	# D1
	var lab: Node = null
	if menu.turn("labels", true):
		lab = menu.on["labels"]
	var r1 := {}
	for i in 40:
		await _secs(0.5)
		r1 = lab.report() if lab else {}
		if int(r1.get("walkers", 0)) >= 2:
			break
	var texts: Array = r1.get("texts", [])
	var walker_texts := texts.filter(func(t): return str(t).contains("nerve"))
	var good := walker_texts.filter(func(t): return str(t).contains("temper") and str(t).contains("waited") and (str(t).contains(" m ") or str(t).contains("no path")))
	_say(lab != null and walker_texts.size() >= 1 and good.size() == walker_texts.size(),
		"D1 labels over %d walkers, %d with doing, going, nerve, temper and waited; %d drivers" % [walker_texts.size(), good.size(), int(r1.get("drivers", 0))])
	if not walker_texts.is_empty():
		print("DEBUGMENU   e.g. %s" % str(walker_texts[0]).replace("\n", " / "))
	var drivers := texts.filter(func(t): return str(t).contains("junction") or str(t).contains("player driving"))
	if not drivers.is_empty():
		print("DEBUGMENU   e.g. %s" % str(drivers[0]).replace("\n", " / "))
	_say(drivers.size() == int(r1.get("drivers", 0)), "D1 every driver's label says its junction (%d of %d)" % [drivers.size(), int(r1.get("drivers", 0))])
	menu.turn("labels", false)

	# D2
	var net: Node = menu.on["networks"] if menu.turn("networks", true) else null
	var r2: Dictionary = net.report() if net else {}
	var t: Dictionary = r2.get("traffic", {})
	var w: Dictionary = r2.get("walkers", {})
	print("DEBUGMENU   traffic %s; walkers %s" % [t, w])
	_say(int(t.get("junctions", 0)) > 10 and int(t.get("groups", 0)) >= 1 and int(t.get("biggest", 0)) * 2 > int(t.get("junctions", 0)),
		"D2 traffic: %d junctions in %d groups, the biggest %d" % [int(t.get("junctions", 0)), int(t.get("groups", 0)), int(t.get("biggest", 0))])
	_say(int(w.get("loops", 0)) > 0 and int(w.get("groups", 0)) >= 1, "D2 walkers: %d loops in %d groups" % [int(w.get("loops", 0)), int(w.get("groups", 0))])
	if net:
		var city = main.city
		var a := Vector2i(-90001, 7)
		var b := Vector2i(-90002, 7)
		var before := int(t.get("groups", 0))
		city.roads[a] = [b]
		city.roads[b] = [a]
		var g: Dictionary = net.road_groups()
		var island := int(g.get(a, -1))
		city.roads.erase(a)
		city.roads.erase(b)
		_say((g["_sizes"] as Array).size() == before + 1 and island > 0 and g.get(b) == island and Networks.colour(island, Networks.MAIN_ROAD) != Networks.MAIN_ROAD,
			"D2 a made island of two junctions is one group more (%d -> %d), group %d, in a colour of its own" % [before, (g["_sizes"] as Array).size(), island])
		var wg: Dictionary = net.walk_groups([[Vector3(0, 0, 0), Vector3(10, 0, 0)], [Vector3(20, 0, 0), Vector3(30, 0, 0)], [Vector3(500, 0, 500), Vector3(510, 0, 500)]])
		_say(wg[0] == wg[1] and wg[2] != wg[0], "D2 walkers' loops 10 m apart are one group, one 500 m off another (%s %s %s)" % [wg[0], wg[1], wg[2]])
	menu.turn("networks", false)

	# D3
	var col: Node = menu.on["collision"] if menu.turn("collision", true) else null
	await _secs(0.3)
	var r3: Dictionary = col.report() if col else {}
	var named := (r3.get("surfaces", {}) as Dictionary).keys().filter(func(s): return s != "")
	print("DEBUGMENU   surfaces near the player: %s" % [r3.get("surfaces")])
	_say(int(r3.get("drawn", 0)) > 0 and int(r3.get("parts", -1)) == int(r3.get("drawn", -2)) and not named.is_empty(),
		"D3 %d shapes drawn near the player, %d surfaces named" % [int(r3.get("drawn", 0)), named.size()])
	menu.turn("collision", false)

	# D4
	var hide: Node = menu.on["hide"] if menu.turn("hide", true) else null
	if hide:
		var before := {}
		for k in hide.KINDS:
			before[k] = hide.drawn_of(k)
		print("DEBUGMENU   drawn by kind: %s" % [before])
		var present: Array = hide.KINDS.filter(func(k): return int(before[k]) > 0)
		var bad: Array = []
		for k in present:
			hide.set_hidden(k, true)
			await get_tree().process_frame
			var now: int = hide.drawn_of(k)
			hide.set_hidden(k, false)
			await get_tree().process_frame
			var back: int = hide.drawn_of(k)
			if now != 0 or back == 0:
				bad.append("%s %d hidden, %d back" % [k, now, back])
		_say(present.size() >= 4 and bad.is_empty(), "D4 %d kinds present, each drawn not at all once hidden and again after%s" % [present.size(), "" if bad.is_empty() else ": " + ", ".join(bad)])
		# Streaming in while hidden (item 305): blocks made by doubling the view distance must come in hidden.
		if OS.get_cmdline_user_args().has("--debugmenu-break=late"):
			hide.follow = false                         # (the made fault: new blocks wait for the half-second sweep)
		hide.set_hidden("buildings", true)
		var vd4: Node = menu.on["view_distance"] if menu.turn("view_distance", true) else null
		if vd4:
			vd4.set_times(2.0)
		var loads0 := int(Hooks.counts.get("cell_loaded", 0))
		var worst := 0
		var frames := 0
		var t4 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t4 < 20000 and int(Hooks.counts.get("cell_loaded", 0)) - loads0 < 6:
			await get_tree().process_frame
			frames += 1
			worst = maxi(worst, hide.drawn_of("buildings"))
		for i in 30:                                    # (and a little after the last one)
			await get_tree().process_frame
			worst = maxi(worst, hide.drawn_of("buildings"))
		var streamed := int(Hooks.counts.get("cell_loaded", 0)) - loads0
		menu.turn("view_distance", false)
		hide.set_hidden("buildings", false)
		hide.follow = true
		_say(vd4 != null and streamed > 0 and worst == 0, "D4 %d blocks streamed in while buildings were hidden, at most %d buildings drawn in any of %d frames" % [streamed, worst, frames])
		await hide.measure()
		print("DEBUGMENU   measure: %.2f ms a frame, saved by hiding each: %s" % [hide.base_ms, hide.saves])
		_say((hide.saves as Dictionary).size() == hide.KINDS.size() and hide.base_ms > 0.0, "D4 'measure each' gives all %d kinds a number" % (hide.saves as Dictionary).size())
		hide.set_hidden("vehicles", true)
		hide.set_hidden("people", true)
		menu.turn("hide", false)
		await get_tree().process_frame
		var shown_again := 0
		for n in get_tree().get_nodes_in_group("vehicles") + get_tree().get_nodes_in_group("npcs"):
			if n is Node3D and not (n as Node3D).visible:
				shown_again += 1
		_say(shown_again == 0, "D4 turned off, nothing is left hidden (%d still hidden)" % shown_again)
	else:
		_say(false, "D4 the overlay hide turned on")

	# D5
	var vd: Node = menu.on["view_distance"] if menu.turn("view_distance", true) else null
	var rule_m := maxf(float(Rules.get_value("base:view_distance", 800.0)), 160.0)
	var was: float = main.city.shell_within
	var had_vd := vd != null
	if vd:
		vd.set_times(2.0)
	var at2: float = main.city.shell_within
	menu.turn("view_distance", false)
	await get_tree().process_frame
	var after: float = main.city.shell_within
	_say(had_vd and absf(at2 - rule_m * 2.0) < 1.0 and absf(after - was) < 1.0, "D5 x2 builds out to %d m (the rule %d), off puts back %d m (was %d)" % [roundi(at2), roundi(rule_m), roundi(after), roundi(was)])

	# D6
	await get_tree().process_frame
	var left := main.get_children().filter(func(n): return str(n.name).begins_with("Debug_") and not n.is_queued_for_deletion())
	_say(menu.on.is_empty() and left.is_empty() and not menu.has_method("_process") and not menu.has_method("_physics_process"),
		"D6 all off: %d overlays on, %d left in the tree, the menu runs nothing each frame" % [menu.on.size(), left.size()])

	print("DEBUGMENU: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()
