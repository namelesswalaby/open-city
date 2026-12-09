extends Node
## Player homes, step H6, the bed (Ada's design, DEVLOG Iteration 216, S7 rule 10, Part 4 H6). One
## node, "HomeBed" under main, the same path on every machine for its RPCs.
##
## Inside a home, at its bed (core/homes/bed.gd), the use key lies you down or gets you up. Anyone
## inside may use a bed (rule 9); it is never needed for anything. The host decides who is in bed
## (each lying-down is a request it checks from its own view: the body alive, on foot, inside that
## home, within REACH of the bed) and moves the hour only when the rule `base:beds` says so:
##   2 everyone (the default): every living player in the game is in a bed. One player alone is
##     always "everyone"; with two, one in bed changes nothing. One player cannot flip day and
##     night on the rest.
##   1 host: the host's own lying-down is enough (a host who plays with friends who ask it to).
##   0 off: the beds do nothing.
## With the real clock on (`base:real_clock`) the bed says so and does nothing. When it passes: after
## everyone has lain for the bed's "settle" seconds, the hour goes to the bed's "wake" hour (the
## home's file, "bed": {"wake": 7.0, "settle": 1.5}; the lowest player id's bed when beds differ),
## every machine fades out and in, and everyone in bed is up again. Getting up: the use key again, or
## walking away from the bed (the host lets go anybody who is no longer at it, or is dead, or gone).
## Every machine is told who is in bed in Net.shared["beds"] (peer -> place id).
##
## Lying down is seen (item 337; walaby, 2026-12-08: "when prompted to lie down character just stands
## there and the day is reset"): on every machine, a player in bed lies flat on the bed (bed_pose(),
## drawn by core/player.gd), from the home's file "bed": {"lie": {"at": [x, y, z], "head": [x, y, z]}}
## (where the hips go and which way the head points, in the home scene's own space; without it, on the
## marker, 0.55 m up). The night passes only once the body has lain down (LIE_TIME); when it passes,
## everyone who was in bed stays lying until the screen is dark (RISE_AFTER), then gets up beside it.

const LIE_TIME := 0.8                # seconds to lie down (core/player.gd eases over it); the night waits for it
const RISE_AFTER := 1.0              # seconds after the night passes before the sleepers get up (the screen is dark by then)
static var no_lie := false           # tools/stair_bed.gd --stairbed-break=bed: nobody is drawn lying (the check must fail)
var _rising: Dictionary = {}         # every machine: peer -> {"pid", "until": msec}: still drawn lying (the night just passed)

const Controls := preload("res://core/controls.gd")
const BedMark := preload("res://core/homes/bed.gd")
const ChestMark := preload("res://core/homes/chest.gd")
const WardrobeMark := preload("res://core/homes/wardrobe.gd")
const REACH := 1.3                   # metres from the bed marker to lie down (and to stay lying)
const LOOK_EVERY := 0.2              # seconds between the host's looks at who is in bed

var main: Node
var in_bed: Dictionary = {}          # host: peer -> place id
var slept := 0                       # host: times the hour was moved by the beds (for the checks)
var real_clock_said := 0             # host: times a bed said the real clock is on (for the checks)
var last_hour_to := -1.0             # host: the hour the beds last moved it to (for the checks)
var one_enough := false              # tools/bed_chest.gd --bedchest-break=one: one sleeper is enough (the check must fail)
var no_count := false               # tools/weathers.gd --weathers-break=bed: the jump adds no day (the check must fail)
var _since := 0                      # host: msec when everyone needed was first in bed (0 = not)
var _told_clock: Dictionary = {}     # host: peers told "the real clock" while lying this time
var _look_in := 0.0
var _published := {}
var _tap := false
var _prompt: Label
var _fade: ColorRect


func setup(m: Node) -> void:
	main = m
	var layer := CanvasLayer.new()
	layer.layer = 4
	add_child(layer)
	_fade = ColorRect.new()
	_fade.color = Color(0, 0, 0, 0)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(_fade)
	_prompt = Label.new()
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt.position.y -= 150
	_prompt.add_theme_font_size_override("font_size", 20)
	_prompt.add_theme_color_override("font_outline_color", Color.BLACK)
	_prompt.add_theme_constant_override("outline_size", 6)
	_prompt.hide()
	layer.add_child(_prompt)


## The rule, 0 off, 1 host, 2 everyone.
static func mode() -> int:
	return clampi(int(Rules.get_value("base:beds", 2)), 0, 2)


## Host: a request to lie down in a place's bed. "" when done; otherwise why not.
func try_lie(peer: int, pid: String) -> String:
	if mode() == 0:
		return "Beds are off in this game."
	var homes: Node = main.homes
	if homes == null or not homes.places.has(pid):
		return "There is no such home."
	var why := _at_bed(peer, pid)
	if why != "":
		return why
	in_bed[peer] = pid
	_told_clock.erase(peer)
	_publish()
	return ""


## Is this body (the host's view) alive, on foot, inside the place and at its bed? "" when it is.
func _at_bed(peer: int, pid: String) -> String:
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null or main.combat.is_dead(peer) or body.get("vehicle") != null:
		return "You are not there."
	var mark: Node3D = main.homes.mark_of(pid, BedMark)
	if mark == null:
		return "This home has no bed."
	if not main.homes.is_inside(pid, body.global_position) or mark.global_position.distance_to(body.global_position) > REACH:
		return "Stand at the bed."
	return ""


func _process(delta: float) -> void:
	if main == null:
		return
	if multiplayer.multiplayer_peer != null and multiplayer.is_server() and main.in_game:
		_look_in -= delta
		if _look_in <= 0.0:
			_look_in = LOOK_EVERY
			_look()
	_bed_prompt()


## Host: let go who is no longer at their bed; move the hour when the rule's sleepers are all in bed.
func _look() -> void:
	for peer in in_bed.keys():
		if _at_bed(int(peer), str(in_bed[peer])) != "":
			in_bed.erase(peer)
	_publish()
	var m := mode()
	var ready := false
	if m == 0 or in_bed.is_empty():
		ready = false
	elif one_enough:
		ready = true
	elif m == 1:
		ready = in_bed.has(multiplayer.get_unique_id())
	else:
		ready = true
		for body in main.players.get_children():
			var peer := int(body.peer_id)
			if not main.combat.is_dead(peer) and not in_bed.has(peer):
				ready = false
				break
	if not ready:
		_since = 0
		return
	if bool(Rules.get_value("base:real_clock", false)):
		for peer in in_bed:
			if not _told_clock.has(peer):
				_told_clock[peer] = true
				real_clock_said += 1
				_tell(int(peer), "The clock here is the real one: the bed does nothing.")
		return
	var first := int(in_bed.keys().min())
	var bed: Dictionary = (main.homes.places[in_bed[first]]["def"] as Dictionary).get("bed", {})
	if _since == 0:
		_since = Time.get_ticks_msec()
		return
	if Time.get_ticks_msec() - _since < int(maxf(float(bed.get("settle", 1.5)), LIE_TIME + 0.2) * 1000.0):
		return
	_since = 0
	var hour := wake(bed)
	var text := "You slept until %02d:%02d." % [int(hour), int(round(fmod(hour, 1.0) * 60.0)) % 60]
	var sleepers: Dictionary = {}
	for peer in in_bed:
		_tell(int(peer), text)
		sleepers[int(peer)] = str(in_bed[peer])
	fade.rpc(sleepers)                # (first: every machine keeps them lying through the dark)
	in_bed.clear()
	_publish()


## The beds' jump of the hour (host): on to the bed's `wake` hour, always forward, so sleeping from
## 23:00 to 07:00 carries the clock past midnight and adds a day (weather W2, through main.clock_on;
## from 07:00 exactly it is a whole day). Returns the hour woken at. tools/weathers.gd calls it.
func wake(bed: Dictionary) -> float:
	var hour := fposmod(float(bed.get("wake", 7.0)), 24.0)
	var ahead := fposmod(hour - float(Rules.get_value("base:time_of_day", 13.0)), 24.0)
	if no_count:
		Rules.set_value("base:time_of_day", hour)
	else:
		main.clock_on(ahead if ahead > 0.0 else 24.0)
		Rules.set_value("base:time_of_day", hour)      # (the bed's hour exactly, not a sum's last digit)
	last_hour_to = hour
	slept += 1
	return hour


func _publish() -> void:
	var st := {}
	for peer in in_bed:
		st[int(peer)] = str(in_bed[peer])
	if st != _published:
		_published = st
		Net.share("beds", st)


## Every machine: is this peer in bed, as it was told?
func is_in_bed(peer: int) -> bool:
	if multiplayer.is_server():
		return in_bed.has(peer)
	return (Net.shared.get("beds", {}) as Dictionary).has(peer)


## Every machine: where this peer's body lies (its hips; its up along the bed towards the head, its
## front to the ceiling), or null when it is not drawn lying.
func bed_pose(peer: int) -> Variant:
	if no_lie or main == null or main.homes == null:
		return null
	var pid := ""
	if multiplayer.multiplayer_peer == null or multiplayer.is_server():
		pid = str(in_bed.get(peer, ""))
	else:
		pid = str((Net.shared.get("beds", {}) as Dictionary).get(peer, ""))
	if pid == "" and _rising.has(peer):
		if Time.get_ticks_msec() < int(_rising[peer]["until"]):
			pid = str(_rising[peer]["pid"])
		else:
			_rising.erase(peer)
	if pid == "" or not main.homes.places.has(pid):
		return null
	var mark: Node3D = main.homes.mark_of(pid, BedMark)
	var node = main.homes.places[pid].get("node")
	if mark == null or node == null or not is_instance_valid(node):
		return null
	var lie: Dictionary = ((main.homes.places[pid]["def"] as Dictionary).get("bed", {}) as Dictionary).get("lie", {})
	var home_xf: Transform3D = (node as Node3D).global_transform
	var at: Vector3 = mark.global_position + Vector3.UP * 0.55
	var head: Vector3 = mark.global_basis.x
	var a = lie.get("at")
	if a is Array and a.size() == 3:
		at = home_xf * Vector3(float(a[0]), float(a[1]), float(a[2]))
	var h = lie.get("head")
	if h is Array and h.size() == 3:
		head = home_xf.basis * Vector3(float(h[0]), float(h[1]), float(h[2]))
	head.y = 0.0
	if head.length() < 0.01:
		head = Vector3.RIGHT
	head = head.normalized()
	var back := Vector3.DOWN                     # (a player's front is its -Z: so +Z down puts the face up)
	return Transform3D(Basis(head.cross(back), head, back), at)


func _tell(who: int, text: String) -> void:
	if who == multiplayer.get_unique_id():
		if main.has_method("toast"):
			main.toast(text)
	elif main.homes != null:
		main.homes._told.rpc_id(who, text)


var last_answer: Dictionary = {}     # host: peer -> what it said to their last request ("" = done)

@rpc("any_peer", "call_local", "reliable")
func request_lie(pid: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if main.homes._too_often(who):
		return
	var why := try_lie(who, str(pid).left(64))
	last_answer[who] = why
	if why == "":
		var need := 1
		if mode() == 2:
			need = 0
			for body in main.players.get_children():
				if not main.combat.is_dead(int(body.peer_id)):
					need += 1
		why = "In bed. Everyone has to be in bed for the night to pass (%d of %d)." % [in_bed.size(), need] if need > 1 else "In bed."
	_tell(who, why)


@rpc("any_peer", "call_local", "reliable")
func request_get_up() -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	in_bed.erase(who)
	_publish()


## Every machine: the screen goes dark and comes back (the night passing). `sleepers` (peer -> place
## id) stay drawn lying until the screen is dark, then get up.
var fades := 0                       # every machine: nights seen passing (for the checks)
var lying_at_fade: Dictionary = {}   # every machine: peer -> was its body drawn lying when the night passed (for the checks)

@rpc("authority", "call_local", "reliable")
func fade(sleepers: Dictionary = {}) -> void:
	fades += 1
	lying_at_fade.clear()
	for peer in sleepers:
		_rising[int(peer)] = {"pid": str(sleepers[peer]), "until": Time.get_ticks_msec() + int(RISE_AFTER * 1000.0)}
		var body: Node = main.players.get_node_or_null(str(peer)) if main != null else null
		lying_at_fade[int(peer)] = body != null and body.has_method("lying_shown") and body.lying_shown()
	if _fade == null:
		return
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", 1.0, 0.6)
	tw.tween_interval(0.4)
	tw.tween_property(_fade, "color:a", 0.0, 0.8)


## Every machine: the prompt at a bed inside a home, and the use key.
func _bed_prompt() -> void:
	var me: Node3D = main.local_player() if main.in_game else null
	var pid := ""
	if me != null and me.get("vehicle") == null and main.homes != null and not Net.ui_open:
		pid = main.homes.inside_which(me.global_position)
		if pid != "" and main.homes.nearest_mark(pid, me.global_position, [BedMark, ChestMark, WardrobeMark], REACH) != BedMark:
			pid = ""
	if pid == "" or mode() == 0:
		_prompt.hide()
		_tap = false
		return
	var lying := is_in_bed(multiplayer.get_unique_id())
	_prompt.text = Controls.say_keys("In bed. Press <use> to get up." if lying else "The bed. Press <use> to lie down.")
	_prompt.show()
	var down := InputMap.has_action("use") and Input.is_action_pressed("use")
	if down and not _tap:
		if lying:
			request_get_up.rpc_id(1)
		else:
			request_lie.rpc_id(1, pid)
	_tap = down
