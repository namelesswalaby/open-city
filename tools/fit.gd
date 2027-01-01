extends Node
## Check: every card fits whole on the screen (item 170; walaby, 2026-12-07: "How to play
## seems cut off on the screen").
##     -- --host --fit --port=N            (needs no window: the layout is worked out headless)
##     -- --host --fit --fit-break         (core/ui.gd fits nothing: the cut cards must FAIL)
## For each window size in SIZES, and each card (the how-to card, the title's menu, the
## options menu, the pause menu, the rules, the spawn menu, every control on F1, the bug
## report), it shows the card and measures every visible part of it: each one's rectangle
## must lie inside the screen (the viewport the stretch makes of the window), or inside a
## scroll box that itself lies inside the screen and can be scrolled to the end of it. A
## part that pokes out of the screen is cut off; the line says which card, how far, and
## the part's words when it has any.
## Also: a how-to card with FIT_MORE more rows (as a mod might add) still fits, and its
## rows are not shrunk below MIN_SCALE (they scroll instead).
## Ends with FIT: PASS or FAIL.

const HowTo := preload("res://core/howto.gd")
const Controls := preload("res://core/controls.gd")
## Window sizes the game runs at: 720p, the commonest laptop, 1080p, 16:10, 4:3, an
## ultrawide, a wide 1440p, 4K. (The stretch, canvas_items with expand in project.godot,
## turns each into a screen 1152 wide or 648 high, whichever the aspect leaves.)
const SIZES := [Vector2i(1280, 720), Vector2i(1366, 768), Vector2i(1920, 1080), Vector2i(1280, 800),
	Vector2i(1024, 768), Vector2i(2560, 1080), Vector2i(3440, 1440), Vector2i(3840, 2160)]
const SLACK := 1.0               # px a part may touch past the edge (rounding)
const MIN_SCALE := 0.7           # the smallest the how-to card's words may be shrunk to
const FIT_MORE := 40             # rows added for the "a mod adds many rows" case

var main: Node
var failed := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	main.howto.hide_card()
	await _frames(10)
	var cards := _cards()
	for c in cards:
		var bad: Array = []
		var notes: Array = []
		for s in SIZES:
			await _size(s)
			await c[1].call()
			await _frames(3)
			var root: Control = c[2].call()
			var strict: bool = c.size() < 5 or c[4]
			var out: Array = _outside(root, strict)
			if not strict and not _scrolls_to_end(root):
				out.push_front([0.0, "a scroll list that cannot be scrolled to its end, or lies off the screen"])
			var scr := _screen()
			notes.append("%dx%d (screen %.0fx%.0f): card %.0fx%.0f%s" % [s.x, s.y, scr.x, scr.y, _shown_size(root).x, _shown_size(root).y, (", %d parts out, worst %.0f px: %s" % [out.size(), out[0][0], out[0][1]]) if not out.is_empty() else ""])
			if not out.is_empty():
				bad.append("%dx%d" % [s.x, s.y])
			await c[3].call()
			await _frames(2)
		_verdict(bad.is_empty(), "%s fits whole at every size%s: %s" % [c[0], (" (cut at %s)" % ", ".join(bad)) if not bad.is_empty() else "", "; ".join(notes)])
	await _many_rows()
	await _size(SIZES[0])
	print("FIT: %s (%d verdicts, %d failed)" % ["PASS" if failed == 0 and verdicts == cards.size() + 1 else "FAIL", verdicts, failed])
	main.quit_quietly()


## [name, show, the root to measure, hide, (false: a list made to scroll, judged by whether
## its scroll box is on the screen and reaches its end)] for each card.
func _cards() -> Array:
	var h: Node = main.howto
	var o: Control = main.options_panel
	return [
		["the how-to card", func(): h.show_card("menu"), func(): return h._panel, func(): h.hide_card()],
		["the title's menu", func(): main.start_menu.show(), func(): return main.start_menu, func(): main.start_menu.hide()],
		["the options menu (title)", func():
			o.set_title(true)
			o.show(), func(): return o, func():
			o.hide()
			o.set_title(false)],
		["the pause menu (options in a game)", func():
			o.set_title(false)
			o.show(), func(): return o, func(): o.hide()],
		["the options' Game tab", func():
			o.set_title(false)
			o.show()
			o.tabs.current_tab = 1, func(): return o, func():
			o.tabs.current_tab = 0
			o.hide()],
		["the options' Keys tab", func():
			o.set_title(false)
			o.show()
			o.tabs.current_tab = o.tabs.get_tab_count() - 1, func(): return o, func():
			o.tabs.current_tab = 0
			o.hide(), false],
		["the rules", func(): main.rules_panel.show(), func(): return main.rules_panel, func(): main.rules_panel.hide(), false],
		["the spawn menu", func(): main.spawn_menu.show(), func(): return main.spawn_menu, func(): main.spawn_menu.hide()],
		["every control (F1)", func(): main.help.show(), func(): return main.help, func(): main.help.hide()],
		["the bug report", func(): main.bug_report.open(), func(): return _bug_root(), func(): main.bug_report.close() if main.bug_report.has_method("close") else _bug_root().hide()],
	]


func _bug_root() -> Control:
	for n in ["_panel", "panel", "box", "_box"]:
		if main.bug_report.get(n) is Control:
			return main.bug_report.get(n)
	return main.bug_report as Control if main.bug_report is Control else Control.new()


## The how-to card with FIT_MORE more rows (a mod's): it must fit at 1280x720 and at 4K,
## its words no smaller than MIN_SCALE of their size.
func _many_rows() -> void:
	var extra := {"order": 99, "title": "A mod's rows", "rows": []}
	for i in FIT_MORE:
		extra["rows"].append({"what": "a mod's control %d" % (i + 1), "actions": ["jump"]})
	Controls.howto["fit_test"] = extra
	var notes: Array = []
	var ok := true
	for s in [SIZES[0], SIZES[SIZES.size() - 1]]:
		await _size(s)
		main.howto.show_card("menu")
		await _frames(3)
		var root: Control = main.howto._panel
		var out: Array = _outside(root, false)
		var sc: float = _min_scale(root)
		var tall: float = _rect(main.howto._scroll).size.y
		var reach: bool = _scrolls_to_end(root) and tall >= _screen().y * 0.5
		var moved := -1
		if main.howto.scrolls():           # the card's own scrolling: down on the keys or a pad moves the rows
			var down := InputEventAction.new()
			down.action = "ui_down"
			down.pressed = true
			main.howto._input(down)
			await _frames(1)
			moved = main.howto._scroll.scroll_vertical
		reach = reach and main.howto.scrolls() and moved > 0
		ok = ok and out.is_empty() and sc >= MIN_SCALE - 0.001 and reach
		notes.append("%dx%d: card %.0fx%.0f, %d parts out%s, words at %.2f, the rows' box %.0f px high (at least half the screen), every row %s (down scrolled %d px)" % [s.x, s.y, _shown_size(root).x, _shown_size(root).y, out.size(), (" (worst %.0f px)" % out[0][0]) if not out.is_empty() else "", sc, tall, "can be scrolled to" if reach else "cannot be reached", moved])
		main.howto.hide_card()
		await _frames(2)
	Controls.howto.erase("fit_test")
	_verdict(ok, "the how-to card with %d more rows (a mod's) fits, its words at least %.0f%% of their size and every row reachable: %s" % [FIT_MORE, MIN_SCALE * 100.0, "; ".join(notes)])


## The parts of `root` (itself included) that are seen and lie outside the screen, or
## outside the scroll box they are in when that box is itself off the screen: [[px out, words]],
## worst first.
## `strict`: a part out of sight in a scroll box counts as cut too (a card that fits a
## screen must not hide rows to be scrolled to; only the many-rows case may scroll).
func _outside(root: Control, strict: bool = true) -> Array:
	var screen := Rect2(Vector2.ZERO, _screen())
	var out: Array = []
	_walk(root, screen, out, strict)
	out.sort_custom(func(a, b): return a[0] > b[0])
	return out


func _walk(n: Node, clip: Rect2, out: Array, strict: bool) -> void:
	if n is CanvasItem and not (n as CanvasItem).visible:
		return
	if n is Window:
		return
	var inner := clip
	if n is Control:
		var c := n as Control
		var r := _rect(c)
		if r.size.x > 0.5 and r.size.y > 0.5:
			var past := maxf(maxf(clip.position.x - r.position.x, clip.position.y - r.position.y), maxf(r.end.x - clip.end.x, r.end.y - clip.end.y))
			if past > SLACK:
				out.append([past, "%s %s" % [c.get_class(), _words(c)]])
		if c is ScrollContainer or c.clip_contents:
			inner = clip.intersection(r)     # what is inside is cut to the box, as meant: a scroll box shows the rest when scrolled
			if c is ScrollContainer and not strict:
				return               # its own rectangle was judged; inside, the rest is shown by scrolling (_scrolls_to_end)
	for child in n.get_children():
		_walk(child, inner, out, strict)


func _rect(c: Control) -> Rect2:
	return c.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, c.size)


func _words(c: Control) -> String:
	if c is Label:
		return "'%s'" % (c as Label).text.left(40)
	if c is Button:
		return "'%s'" % (c as Button).text.left(40)
	if c is RichTextLabel:
		return "'%s'" % (c as RichTextLabel).get_parsed_text().left(40)
	return "(%s)" % c.name


## The card's size as drawn (its scale counted).
func _shown_size(c: Control) -> Vector2:
	return c.size * c.get_global_transform_with_canvas().get_scale()


## The smallest scale any Label in `root` is drawn at.
func _min_scale(root: Control) -> float:
	var least := 9.0
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is Label and (n as Label).visible:
			least = minf(least, (n as Label).get_global_transform_with_canvas().get_scale().y)
		stack.append_array(n.get_children())
	return least


## Whether every row can be brought into view: each scroll box in the card lies in the
## screen and its range reaches the end of what is in it (with none, everything is in the
## screen already, which _outside judges).
func _scrolls_to_end(root: Control) -> bool:
	var screen := Rect2(Vector2.ZERO, _screen())
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is ScrollContainer and (n as ScrollContainer).is_visible_in_tree():
			var sc := n as ScrollContainer
			var inside: float = (sc.get_child(0) as Control).size.y if sc.get_child_count() > 0 else 0.0
			var bar := sc.get_v_scroll_bar()
			var reach: float = sc.size.y + maxf(0.0, bar.max_value - bar.page)
			if not screen.grow(SLACK).encloses(_rect(sc)) or reach < inside - 2.0:
				return false
		stack.append_array(n.get_children())
	return true


func _screen() -> Vector2:
	return get_viewport().get_visible_rect().size


func _size(s: Vector2i) -> void:
	get_window().size = s
	await _frames(3)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		failed += 1
	print("FIT %s: %s" % ["ok" if ok else "FAIL", what])
