extends Node
## Test: the on-foot weapons row fits the screen (item 701).
##     -- --host --weaponsfit [--port=N]          (needs no window)
## On foot, fight mode, every bar up (health, stamina, breath), the widest hint showing, the row
## filled for keys, then an Xbox and a PlayStation pad, at 1280x720, 1920x1080 and 2560x1080:
##   W1 the weapons panel's right edge and the whole bottom stack lie inside the screen,
##      and every weapon's chip (the last one too) lies inside the weapons panel
##   W2 the vitals and the weapons together ask for no more width than the screen has
## The window and the options are put back as they were. Ends WEAPONSFIT: PASS or FAIL.
## `-- --weaponsfit-break` makes the row 400 px wider (a long extra weapon name): W1 must FAIL.

const Ui := preload("res://core/ui.gd")
const Controls := preload("res://core/controls.gd")
const SIZES := [Vector2i(1152, 648), Vector2i(1280, 720), Vector2i(1920, 1080), Vector2i(2560, 1080)]
const KINDS := ["keys", "xbox", "playstation"]

var main: Node
var fails := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var was_size: Vector2i = get_window().size
	var was_pad: bool = Controls.pad
	var was_forced: String = Controls.kind_forced
	var me: Node = main.local_player()
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	await get_tree().create_timer(2.0).timeout
	main.combat.build_hud()
	var added: Array = []
	for pair in [["HEALTH", 100.0], ["STAMINA", 80.0], ["BREATH", 80.0]]:      # (a bar a view has not made yet is made here, the sizes the files give)
		var has := false
		for g in main.vitals.get_children():
			for c in g.get_children():
				if c is Label and (c as Label).text == pair[0]:
					has = true
		if not has:
			var bar: Node = main.vital(pair[0], pair[1], 8.0, Ui.TEXT)
			added.append(bar.get_parent())
	main.stamina_view.process_mode = Node.PROCESS_MODE_DISABLED      # (their own _process hides a full bar: the row is judged with every bar up)
	main.water_view.process_mode = Node.PROCESS_MODE_DISABLED
	_bars_up()
	_widest_hint()
	main.flight_view._words.text = "Airspeed 121 knots    Height  787 ft    Climb  +689 ft/min    Throttle 100%    STALL: let the nose down"      # (the full UI check's overlay: the flying line and a message up as well, item 722)
	main.flight_view._panel.show()
	main.toast("Caught by the police: back to the start, patched up, your slate clean")
	for s in SIZES:
		get_window().size = s
		for k in KINDS:
			Controls.pad = k != "keys"
			Controls.kind_forced = k if k != "keys" else ""
			main.combat._hud_text = ""
			main.combat.refresh_weapon_row(me)
			for i in 6:
				_bars_up()
				_fault()
				await get_tree().process_frame
			_bars_up()
			_fault()
			await get_tree().process_frame
			_judge(s, k)
	main.flight_view._panel.hide()
	main.stamina_view.process_mode = Node.PROCESS_MODE_INHERIT
	main.water_view.process_mode = Node.PROCESS_MODE_INHERIT
	get_window().size = was_size
	for g in added:
		g.queue_free()
	Controls.pad = was_pad
	Controls.kind_forced = was_forced
	print("WEAPONSFIT: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


## Every bar and the weapons row up (the views that hide them are let be: it is the room they take that is judged).
func _bars_up() -> void:
	for v in main.vitals.get_children():
		v.show()
	main.vitals_panel.show()
	main.vitals_panel.modulate.a = 1.0
	main.weapons_panel.show()
	main.weapons_panel.modulate.a = 1.0
	main.flight_view._panel.show()
	main.toast("Caught by the police: back to the start, patched up, your slate clean")


## The made fault, put back every frame: HudFocus rebuilds the row when it goes tight, which would erase it.
func _fault() -> void:
	if "--weaponsfit-break" in OS.get_cmdline_user_args() and main.combat._weapon_row.get_child_count() > 0 and main.combat._weapon_row.get_node_or_null("Fault") == null:
		var l: Label = Ui.label("An extra weapon with a very long name indeed to push it out of the screen edge and beyond", 40, Ui.TEXT)
		l.name = "Fault"
		main.combat._weapon_row.add_child(l)


func _widest_hint() -> void:
	var best: Dictionary = {}
	var best_len := 0
	for pair in main.hints._hints:
		var n := Controls.plain(main.hints.line_of(pair[1])).length()
		if n > best_len:
			best_len = n
			best = pair[1]
	if best_len > 0:
		main.hints._write(best)
	main.hints.show()
	main.hints.modulate.a = 1.0


func _judge(s: Vector2i, kind: String) -> void:
	var screen: Rect2 = get_viewport().get_visible_rect()      # (the layout's own units: the window is scaled to them)
	var wp: Rect2 = main.weapons_panel.get_global_rect()
	var stack: Rect2 = main.bottom.get_global_rect()
	var chips: Array = main.combat._weapon_row.get_children()
	var last: Rect2 = (chips[chips.size() - 1] as Control).get_global_rect() if chips.size() > 0 else Rect2()
	var inside := screen.grow(0.5)
	var ok: bool = inside.encloses(wp) and inside.encloses(stack) and inside.encloses(last) and wp.grow(0.5).encloses(last) and chips.size() >= 9
	_verdict(ok, "W1 %s at %dx%d: weapons %s, last chip right %.0f, stack %s, %d chips in the row" % [kind, s.x, s.y, wp, last.end.x, stack, chips.size()])
	_bars_up()          # (what each part asks for, with every bar shown: the views that hide a bar do not matter to that)
	var need: float = main.vitals_panel.get_combined_minimum_size().x + main.weapons_panel.get_combined_minimum_size().x
	_verdict(need <= screen.size.x - 24.0, "W2 %s at %dx%d: vitals %.0f + weapons %.0f = %.0f wide asked, room %.0f" % [kind, s.x, s.y, main.vitals_panel.get_combined_minimum_size().x, main.weapons_panel.get_combined_minimum_size().x, need, screen.size.x - 24.0])


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("CHECK ", "ok" if ok else "FAIL", ": ", what)
