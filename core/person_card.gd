extends Control
## Who is that? Tap to follow the person under the crosshair. A hold locks that
## person until another tap, Esc, loss, distance, entering a vehicle or death.
## Only the host supplies health, activity and personally witnessed history.
## The client measures distance and rejects an answer for a previous occupant.
## Scripts may set hold to inspect temporarily without changing the input mode.

const Ui := preload("res://core/ui.gd")
const Hints := preload("res://core/hints.gd")

const FAR := 30.0                # nobody farther than this is looked at
const NARROW := 7.0              # degrees from the middle of the view...
const WIDE := 14.0               # ...and this many for somebody within NEAR
const NEAR := 6.0
const ASK_EVERY := 1.0           # seconds between questions about the same person (their card can change)
const OFFSET := Vector2(36, 26)  # from the middle of the screen to the card's corner
const LOOK_EVERY := 0.25         # seconds between looks for the hint while the control is not held
const PIN_FAR := 45.0            # a pinned card lets go of somebody this far away
const TAP := 0.35                # seconds down to lock the person in view
const TRACK_EVERY := 0.075      # limit crowd and line-of-sight scans while following
const FEET := 3.28084            # feet in a metre: the card speaks American (item 601)
const MPH := 2.23694             # miles an hour in a metre a second
const UNSEEN := "You have not seen them do anything."      # (if the people script's words have no "unseen")

var main: Node
var target: Node3D
var card: Dictionary = {}
var hold := false
var fault := ""                  # tools/card.gd --card-break only: "key" hears no key or button, "wide" looks 40 degrees aside
var following := false
var pinned: Node3D
var _locked_press := false
var _state: Label
var _distance: Label
var _activity: Label
const MIND := ["mood", "traits", "company"]      # the card's lines of character, words from the host (item 657)
var _mind: Dictionary = {}       # those keys -> their labels
var _numbers: Label
var _health: Ui.Bar
var _empty: PanelContainer
var _range_at := -INF
var unpinned_why := ""           # why the last pin let go: tap, esc, far, vehicle, dead, gone (for tools)
var _down_at := -1.0             # when the control went down, seconds; -1 while it is up
var _look_left := 0.0
var _panel: PanelContainer
var _name: Label
var _job: Label
var _lines: VBoxContainer
var _asked_at := -INF
var _asked: Node3D


func setup(m: Node) -> void:
	main = m
	name = "PersonCard"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	main.hud.add_child(self)
	_panel = Ui.panel(14, 10, Color(0.045, 0.06, 0.085, 0.88))
	_panel.name = "Card"
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_panel)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 1)
	rows.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(rows)
	var title := HBoxContainer.new()
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rows.add_child(title)
	_state = Ui.label("", Ui.SMALL, Ui.GOLD)
	_state.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.add_child(_state)
	_distance = Ui.label("", Ui.SMALL, Ui.TEXT)
	title.add_child(_distance)
	_name = Ui.label("", Ui.BIG, Ui.TEXT)
	rows.add_child(_name)
	_job = Ui.label("", Ui.SMALL, Ui.DIM)
	rows.add_child(_job)
	_activity = Ui.label("", Ui.SIZE, Ui.TEXT)
	rows.add_child(_activity)
	for key in MIND:                 # how they feel, their traits, who they are with (item 657)
		var label := Ui.label("", Ui.SMALL, Ui.GOLD if key == "mood" else (Ui.DIM if key == "traits" else Ui.TEXT))
		label.name = key.capitalize()
		label.hide()
		rows.add_child(label)
		_mind[key] = label
	_health = Ui.Bar.new().setup(222, 5, Color(0.48, 0.85, 0.68))
	rows.add_child(_health)
	_numbers = Ui.label("", Ui.SMALL, Ui.TEXT)
	rows.add_child(_numbers)
	_empty = Ui.panel(10, 6)
	_empty.add_child(Ui.label("Inspecting · Look at a person", Ui.SMALL, Ui.TEXT))
	add_child(_empty)
	_empty.hide()
	_lines = VBoxContainer.new()
	_lines.add_theme_constant_override("separation", 0)
	_lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rows.add_child(_lines)
	_panel.hide()


func _input(event: InputEvent) -> void:
	if fault == "key" or main == null or main.get("in_game") != true or event.is_echo():
		return
	if (following or pinned != null or _down_at >= 0.0) and not Net.ui_open and event.is_action_pressed("ui_cancel"):
		unpin("esc")
		get_viewport().set_input_as_handled()
		return
	if not InputMap.has_action("who"):
		return
	if event.is_action_pressed("who") and _down_at < 0.0 and not Net.ui_open:
		_down_at = Time.get_ticks_msec() * 0.001
		_locked_press = false
	elif event.is_action_released("who") and _down_at >= 0.0:
		if not _locked_press:
			if Time.get_ticks_msec() * 0.001 - _down_at >= TAP:
				_lock()
			else:
				tap()
		_down_at = -1.0


func tap() -> void:
	if following or pinned != null:
		unpin("tap")
	else:
		following = true
		_look_left = 0.0
		unpinned_why = ""


func _lock() -> void:
	_locked_press = true
	var me: Node3D = main.local_player()
	if me == null or me.get("vehicle") != null or bool(me.get("dead")):
		return
	following = true
	if pinned == null:
		pinned = _looked_at(me)
	_look_left = 0.0
	unpinned_why = ""


func unpin(why: String) -> void:
	unpinned_why = why
	pinned = null
	following = false
	_down_at = -1.0
	_look_left = 0.0
	_put_away()
	_empty.hide()


func _physics_process(delta: float) -> void:
	var me: Node3D = main.local_player() if main != null and main.get("in_game") == true else null
	if me == null or me.get("vehicle") != null or bool(me.get("dead")):
		if following or _down_at >= 0.0:
			unpin("vehicle" if me != null and me.get("vehicle") != null else "dead")
		Hints.flags["looking_at_person"] = false
		_put_away()
		return
	if pinned != null:
		if not is_instance_valid(pinned) or pinned.is_queued_for_deletion():
			unpin("gone")
		elif me.global_position.distance_to(pinned.global_position) > PIN_FAR:
			unpin("far")
	var now := Time.get_ticks_msec() * 0.001
	if _down_at >= 0.0 and not _locked_press and now - _down_at >= TAP:
		_lock()
	_look_left -= delta
	if not following and not hold:
		_put_away()
		_empty.hide()
		if _look_left <= 0.0:
			_look_left = LOOK_EVERY
			Hints.flags["looking_at_person"] = _looked_at(me) != null
		return
	Hints.flags["looking_at_person"] = false
	if pinned != null:
		target = pinned
	elif _look_left <= 0.0 or (target != null and not is_instance_valid(target)):
		_look_left = TRACK_EVERY
		target = _looked_at(me)
	if not is_instance_valid(target) or target.is_queued_for_deletion():
		_put_away()
		_empty.visible = following
		_place(_empty)
		return
	_empty.hide()
	var people: Node = Hooks.get_node_or_null("base_people")
	if people == null:
		_put_away()
		return
	if not is_same(target, _asked) or now - _asked_at >= ASK_EVERY:
		_asked = target
		_asked_at = now
		people.ask_about.rpc_id(1, target.get_path())
	var answer: Dictionary = people.answers.get(str(target.get_path()), {})
	if answer.is_empty() or int(answer.get("who", -1)) != int(target.get("person")):
		_panel.hide()
		card = {}
		return
	if answer != card:
		var history_changed: bool = card.is_empty() or card.get("dead") != answer.get("dead") or card.get("lines") != answer.get("lines") or card.get("medical") != answer.get("medical")
		card = answer
		_show(history_changed)
		_range_at = -INF
	if now - _range_at >= 0.1:
		_distance.text = "%d ft" % roundi(me.global_position.distance_to(target.global_position) * FEET)
		_range_at = now
	_state.text = "LOCKED" if pinned != null else "FOLLOWING"
	_panel.show()
	# The offer and home prompts finish choosing their labels later in this physics step.
	_place.call_deferred(_panel)


func _place(panel: PanelContainer) -> void:
	panel.reset_size()
	var room := size - panel.size - Vector2.ONE * Ui.MARGIN
	var at := (size * 0.5 + OFFSET).min(room).max(Vector2.ZERO)
	if panel == _panel and panel.visible:
		# Keep the full label, its outline and a HUD margin. All these layers share the HUD canvas.
		var prompts := Rect2()
		for source in [main.offers, main.homes, main.home_bed, main.home_chest, main.home_berth, main.home_hull, main.sluice, main.wardrobe]:
			var label: Label = source._prompt if source != null else null
			if label != null and label.is_visible_in_tree() and not label.text.is_empty():
				var box := label.get_global_rect().grow(label.get_theme_constant("outline_size") + Ui.MARGIN)
				prompts = prompts.merge(box) if prompts.has_area() else box
		if prompts.intersects(Rect2(at, panel.size)):
			var mini: Control = main.map_view.mini
			var map_box := mini.get_global_rect().grow(Ui.MARGIN) if mini.is_visible_in_tree() else Rect2()
			var limit := room.y
			if main.bottom.is_visible_in_tree() and main.bottom.size.y > 0:
				limit = minf(limit, main.bottom.global_position.y - Ui.MARGIN - panel.size.y)
			# Move up within the existing column. On short canvases try beside the prompt instead.
			var above := Vector2(at.x, minf(limit, prompts.position.y - panel.size.y))
			var beside := Vector2(prompts.end.x, minf(at.y, limit))
			for pos: Vector2 in [above, beside]:
				if pos.x >= at.x and pos.x >= size.x * 0.5 + OFFSET.x and pos.x <= room.x and pos.y >= Ui.MARGIN and not map_box.intersects(Rect2(pos, panel.size)):
					at = pos
					break
	panel.position = at


func _put_away() -> void:
	target = null
	_asked = null
	if _panel.visible:
		_panel.hide()
	card = {}


func _show(history_changed: bool = true) -> void:
	_name.text = str(card.get("name", ""))
	var job := str(card.get("job", ""))
	_job.text = job
	_job.visible = job != ""
	_activity.text = str(card.get("activity", ""))
	_activity.visible = _activity.text != ""
	for key in MIND:
		var label: Label = _mind[key]
		label.text = str(card.get(key, ""))
		label.visible = label.text != ""
	var hp := int(card.get("health", 0))
	var full := int(card.get("full_health", 0))
	_health.visible = full > 0
	_health.value = clampf(float(hp) / maxf(1.0, full), 0.0, 1.0)
	_health.colour = Ui.WARN if _health.value < 0.3 else Color(0.48, 0.85, 0.68)
	_numbers.text = ("Health %d / %d     " % [hp, full] if full > 0 else "") + "Speed %d mph" % roundi(float(card.get("speed", 0.0)) * MPH)
	if not history_changed:
		return
	for old in _lines.get_children():
		_lines.remove_child(old)
		old.queue_free()
	if bool(card.get("dead", false)):
		var people: Node = Hooks.get_node_or_null("base_people")
		_lines.add_child(Ui.label(str(people.words.get("dead", "Dead.")) if people != null else "Dead.", Ui.SMALL, Ui.WARN))
	for text in card.get("medical", []):
		_lines.add_child(Ui.label(str(text), Ui.SMALL, Ui.WARN))
	for text in card.get("lines", []):
		_lines.add_child(Ui.label(str(text), Ui.SMALL, Ui.TEXT))
	if card.get("lines", []).is_empty() and not bool(card.get("dead", false)):
		# Nothing seen: said, so a card with only a name does not look like a card that failed.
		var people: Node = Hooks.get_node_or_null("base_people")
		var words: String = str(people.words.get("unseen", UNSEEN)) if people != null and people.get("words") is Dictionary else UNSEEN
		_lines.add_child(Ui.label(words, Ui.SMALL, Ui.DIM))


## The person nearest the middle of the view, near enough and with nothing in the way.
func _looked_at(me: Node3D) -> Node3D:
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null:
		return null
	var from: Vector3 = cam.global_position
	var ahead: Vector3 = -cam.global_transform.basis.z
	var best: Node3D = null
	var best_off := INF
	for body in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(body) or body.is_queued_for_deletion() or not body.get("person"):
			continue
		var to: Vector3 = body.global_position - from
		var d := to.length()
		if d > FAR or d < 0.2:
			continue
		var off := rad_to_deg(ahead.angle_to(to))
		if off > (40.0 if fault == "wide" else (WIDE if d < NEAR else NARROW)) or off >= best_off:
			continue
		var not_these: Array = [body.get_rid()]
		if me is CollisionObject3D:
			not_these.append(me.get_rid())
		if not me.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, body.global_position, 0xFFFFFFFF, not_these)).is_empty():
			continue
		best = body
		best_off = off
	return best
