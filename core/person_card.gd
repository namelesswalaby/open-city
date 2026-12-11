extends Control
## Who is that? While this machine's player, on foot, holds the "who" control, the person
## in the middle of the view has a card beside the crosshair: their name, what they do,
## and what this player has been there to see them do or have done to them. Nothing of
## their character: that is for the player to make out. With the control let go there is
## nothing on the screen at all.
##
## The card is the host's answer (mods/base/scripts/people.gd, ask_about and told): this
## only picks who is being looked at, asks, and draws what comes back.
##
## For script mods and tools, through get_tree().current_scene.person_card:
##     person_card.target    who is being looked at (their body), or null
##     person_card.card      the card that is up ({} when none is): {name, job, dead, lines, medical}
##     person_card.hold      true: as if the control were held (a tool has no fingers)
## With the control not held, somebody in the middle of the view raises the hint flag
## "looking_at_person" (core/hints.gd; mods/base/hints/who.json says which control shows who
## they are). A card with nothing seen says so, in people's "unseen" words. Their medical history
## (item 434: wounds, scars, parts lost, times downed, in body.json's "history" words) is under their
## job, in the warning colour, and absent when nothing has happened to them.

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
const TAP := 0.3                 # a press let go within this many seconds is a tap
const UNSEEN := "You have not seen them do anything."      # (if the people script's words have no "unseen")

var main: Node
var target: Node3D
var card: Dictionary = {}
var hold := false
var fault := ""                  # tools/card.gd --card-break only: "key" hears no key or button, "wide" looks 40 degrees aside
var pinned: Node3D               # a tap on the control pins the card to the person looked at (item 440)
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
	_panel = Ui.panel(12, 8)
	_panel.name = "Card"
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_panel)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 1)
	rows.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(rows)
	_name = Ui.label("", Ui.SIZE, Ui.TEXT)
	rows.add_child(_name)
	_job = Ui.label("", Ui.SMALL, Ui.DIM)
	rows.add_child(_job)
	_lines = VBoxContainer.new()
	_lines.add_theme_constant_override("separation", 0)
	_lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rows.add_child(_lines)
	_panel.hide()


func _input(event: InputEvent) -> void:
	if fault == "key" or main == null or main.get("in_game") != true:
		return
	if pinned != null and event.is_action_pressed("ui_cancel") and not event.is_echo():
		unpin("esc")                 # the card closes before the options open
		get_viewport().set_input_as_handled()
		return
	if not InputMap.has_action("who") or event.is_echo():
		return
	if event.is_action_pressed("who"):
		_down_at = Time.get_ticks_msec() / 1000.0
	elif event.is_action_released("who") and _down_at >= 0.0:
		var was := Time.get_ticks_msec() / 1000.0 - _down_at
		_down_at = -1.0
		if was <= TAP:
			tap()


## A tap: pin the card to the person looked at (switching from another), or let go when it is nobody.
func tap() -> void:
	var me: Node3D = main.local_player()
	if me == null or me.get("vehicle") != null or bool(me.get("dead")):
		return
	var hit: Node3D = _looked_at(me)
	if hit == null or is_same(hit, pinned):
		unpin("tap")
		return
	pinned = hit
	unpinned_why = ""
	_look_left = 0.0


func unpin(why: String) -> void:
	if pinned != null:
		unpinned_why = why
	pinned = null


func _physics_process(delta: float) -> void:
	var me: Node3D = main.local_player() if main != null and main.get("in_game") == true else null
	var held: bool = hold or pinned != null or (fault != "key" and InputMap.has_action("who") and Input.is_action_pressed("who"))
	if pinned != null:
		if not is_instance_valid(pinned):
			unpin("gone")
		elif me != null and me.global_position.distance_to(pinned.global_position) > PIN_FAR:
			unpin("far")
	if me == null or me.get("vehicle") != null or bool(me.get("dead")):
		if pinned != null:
			unpin("vehicle" if me != null and me.get("vehicle") != null else "dead")
		Hints.flags["looking_at_person"] = false
		_put_away()
		return
	if not held:
		_put_away()
		# Somebody in the middle of the view: the hint that says how to see who they are.
		_look_left -= delta
		if _look_left <= 0.0:
			_look_left = LOOK_EVERY
			Hints.flags["looking_at_person"] = _looked_at(me) != null
		return
	target = pinned if pinned != null else _looked_at(me)
	if target == null:
		_put_away()
		return
	var people: Node = Hooks.get_node_or_null("base_people")
	if people == null:
		_put_away()
		return
	var now := Time.get_ticks_msec() / 1000.0
	if not is_same(target, _asked) or now - _asked_at >= ASK_EVERY:
		_asked = target
		_asked_at = now
		people.ask_about.rpc_id(1, target.get_path())
	var answer: Dictionary = people.answers.get(str(target.get_path()), {})
	if answer.is_empty():
		_panel.hide()
		card = {}
		return
	if answer != card:
		card = answer
		_show()
	_panel.show()
	_panel.reset_size()
	# Beside the crosshair; pulled back onto the screen if it would run off it.
	var room: Vector2 = size - _panel.size - Vector2(Ui.MARGIN, Ui.MARGIN)
	var at: Vector2 = size * 0.5 + OFFSET
	_panel.position = Vector2(minf(at.x, room.x), minf(at.y, room.y))


func _put_away() -> void:
	target = null
	_asked = null
	if _panel.visible:
		_panel.hide()
	card = {}


func _show() -> void:
	_name.text = str(card.get("name", ""))
	var job := str(card.get("job", ""))
	_job.text = job
	_job.visible = job != ""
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
