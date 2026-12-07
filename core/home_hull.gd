extends Node
## Player homes, step H10: the houseboat that moves (Ada's design, DEVLOG Iteration 216, Part 3 and S5;
## Part 4, H10). One node, "HomeHull" under main, the same path on every machine for its RPCs.
##
## A place in a map's homes list that names a vehicle is a home on a hull (core/home.gd, "a home that
## moves"): the hull carries the home's scene, its door, truce, bed and chest go with it, and the
## players in it are carried in its own space (core/aboard.gd). Its place is its berth, and this keeps
## it there when it should be:
##   - the host stands a hull at the berth whenever the place has none (at the start, or after one
##     was taken away);
##   - **asked back**: the owner, on foot within the vehicle file's "berth_return" "reach" of the
##     mooring with the hull away from it, presses Use; the host puts it back at its berth, at most
##     once in "every" seconds, and not while somebody else is at its wheel. Whoever is aboard comes
##     with it (they are carried in its space);
##   - **when its owner is not in the game** (or nobody owns it) and nobody is at its wheel, it is
##     back at its berth, so the world file never holds where it is.
## Only its owner takes the wheel (core/vehicle.gd, _home_wheel).
## The sound of it being brought back is a stand-in, a swappable file: sounds/home_hull_return.wav
## in the mod (made by tools/make_home_hull_sound.py).

const Controls := preload("res://core/controls.gd")
const ASKS_A_SECOND := 4
const AWAY_FROM := 3.0               # metres from its berth that count as away
const SOUND := "sounds/home_hull_return.wav"

var main: Node
var no_return := false               # tools/houseboat.gd --houseboat-break=return: asking back does nothing (the check must fail)
var returned_count := 0              # host: hulls put back at their berths (for the checks)
var last_answer: Dictionary = {}     # host: peer -> what it said to their last request ("" = done)
var _called: Dictionary = {}         # host: place id -> msec of the last asking back
var _asks: Dictionary = {}
var _look_in := 0.0
var _was_down := false
var _prompt: Label


func setup(m: Node) -> void:
	main = m
	var layer := CanvasLayer.new()
	layer.layer = 3
	add_child(layer)
	_prompt = Label.new()
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt.position.y -= 180
	_prompt.add_theme_font_size_override("font_size", 20)
	_prompt.add_theme_color_override("font_outline_color", Color.BLACK)
	_prompt.add_theme_constant_override("outline_size", 6)
	_prompt.hide()
	layer.add_child(_prompt)


func _ret(pid: String) -> Dictionary:
	var m: Dictionary = main.homes.moving.get(pid, {})
	var r = Mods.defs.get(str(m.get("vehicle", "")), {}).get("berth_return", {})
	return r if r is Dictionary else {}


## Where a moving place's hull rests at its berth: the berth's place, at the height it floats at.
func berth_xform(pid: String, hull: Node) -> Transform3D:
	var t: Transform3D = main.homes.moving[pid]["berth"]
	if hull != null and not (hull.get("boat") as Dictionary).is_empty():
		var b: Dictionary = hull.boat
		t.origin.y = t.origin.y - float(b["draft"]) - float(b["hull"][0].y)
	return t


## Metres the hull is from its berth (INF with no hull).
func away(pid: String) -> float:
	var m: Dictionary = main.homes.moving.get(pid, {})
	var hull = m.get("hull")
	if not is_instance_valid(hull):
		hull = _hull_seen(pid)
	if not is_instance_valid(hull):
		return INF
	var t: Transform3D = m["berth"] if m.has("berth") else Transform3D()
	if not m.has("berth"):
		return INF
	return Vector2(hull.global_position.x, hull.global_position.z).distance_to(Vector2(t.origin.x, t.origin.z))


func _hull_seen(pid: String) -> Node:
	var p: Dictionary = main.homes.places.get(pid, {})
	return p.get("hull") if is_instance_valid(p.get("hull")) else null


## Host: the hull put back at its berth, still. Whoever is aboard is carried with it.
func put_back(pid: String) -> void:
	var hull: RigidBody3D = main.homes.moving[pid]["hull"]
	if not is_instance_valid(hull):
		main.homes.stand_hull(pid)
		return
	var t := berth_xform(pid, hull)
	hull.global_transform = t
	PhysicsServer3D.body_set_state(hull.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, t)
	hull.linear_velocity = Vector3.ZERO
	hull.angular_velocity = Vector3.ZERO
	returned_count += 1
	_sound.rpc(t.origin)


## The host takes a request to bring a hull back. "" when it was done; otherwise why not.
func try_return(peer: int, pid: String) -> String:
	if not main.homes.moving.has(pid):
		return "There is no such home."
	if int(main.homes.state_of(pid)) != peer:
		return "It is not yours."
	var hull = main.homes.moving[pid]["hull"]
	if is_instance_valid(hull) and int(hull.driver_id) != 0 and int(hull.driver_id) != peer:
		return "Somebody is at its wheel."
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null or main.combat.is_dead(peer):
		return "You are not there."
	var t: Transform3D = main.homes.moving[pid]["berth"]
	var aboard_it: bool = is_instance_valid(hull) and str(body.get("aboard")) == String(hull.name)
	if not aboard_it and body.global_position.distance_to(t.origin) > float(_ret(pid).get("reach", 14.0)):
		return "Stand at its mooring, or aboard it."
	var now := Time.get_ticks_msec()
	var every := float(_ret(pid).get("every", 10.0))
	if _called.has(pid) and now - int(_called[pid]) < int(every * 1000.0):
		return "Once in %d s: it was brought back %d s ago." % [int(every), (now - int(_called[pid])) / 1000]
	_called[pid] = now
	if no_return:
		return ""
	put_back(pid)
	return ""


@rpc("any_peer", "call_local", "reliable")
func request_return(pid: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	var now := Time.get_ticks_msec()
	var list: Array = _asks.get(who, []).filter(func(t): return now - int(t) < 1000)
	if list.size() >= ASKS_A_SECOND:
		return
	list.append(now)
	_asks[who] = list
	var why := try_return(who, str(pid).left(64))
	last_answer[who] = why
	var text := why if why != "" else "Your home is back at its mooring."
	if who == multiplayer.get_unique_id():
		_told(text)
	else:
		_told.rpc_id(who, text)


@rpc("authority", "call_remote", "reliable")
func _told(text: String) -> void:
	if main != null and main.has_method("toast"):
		main.toast(text)


@rpc("authority", "call_local", "reliable")
func _sound(at: Vector3) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var stream: AudioStream = Mods.sound(Mods.dir_of("base").path_join(SOUND))     # (read from the file: swap it for a recording)
	if stream == null:
		return
	var s := AudioStreamPlayer3D.new()
	s.stream = stream
	s.bus = "Foley"     # (the mooring's bell is the world's own sound: the menu's "Footsteps, city air")
	main.add_child(s)
	s.global_position = at
	s.finished.connect(s.queue_free)
	s.play()


func _process(delta: float) -> void:
	if main == null or main.homes == null:
		return
	if multiplayer.is_server() and main.in_game:
		_look_in -= delta
		if _look_in <= 0.0:
			_look_in = 0.5
			for pid in main.homes.moving:
				var hull = main.homes.moving[pid]["hull"]
				if not is_instance_valid(hull) or hull.is_queued_for_deletion():
					main.homes.stand_hull(pid)
				elif int(main.homes.state_of(pid)) <= 0 and int(hull.driver_id) == 0 and away(pid) > AWAY_FROM:
					put_back(pid)            # its owner is not in the game: it is at its berth
	# The prompt: your own home's hull away from its mooring, you on foot near the mooring.
	var me: Node3D = main.local_player() if main.in_game else null
	var down := InputMap.has_action("use") and Input.is_action_pressed("use")
	var pid := ""
	if me != null and me.get("vehicle") == null:
		for id in main.homes.moving:
			var t: Transform3D = main.homes.moving[id]["berth"]
			if int(main.homes.state_of(id)) == multiplayer.get_unique_id() and me.global_position.distance_to(t.origin) < float(_ret(id).get("reach", 14.0)) and away(id) > AWAY_FROM:
				pid = id
				break
	if pid == "":
		_prompt.hide()
	else:
		_prompt.text = Controls.say_keys("Your %s is away. Press <use> to bring it back to its mooring.") % str(main.homes.moving[pid]["vehicle"]).get_slice(":", 1)
		_prompt.show()
		if down and not _was_down and not Net.ui_open:
			request_return.rpc_id(1, pid)
	_was_down = down
