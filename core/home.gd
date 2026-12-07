extends Node
## Player homes, step H3: the home's form, taken and kept (Ada's design, DEVLOG Iteration 216, S4
## and S7 rules 1 and 2). One node, "Homes" under main, the same path on every machine for its RPCs.
##
## A home is two files in a mod: `homes/<name>.json` (its name, its scene, its numbers) and the scene
## it names, `homes/<name>.tscn`, drawn round its own zero with its front along +Z and, for one that
## floats, its waterline at y = 0. In the scene:
##   - "Solids": a node holding CollisionShape3D nodes (boxes and convex shapes). They are moved
##     onto one still body here. A scene with no "Model" node is a stand-in: its solid boxes are drawn.
##   - markers (scripts in core/homes/): door.gd, wake.gd and inside.gd, required; bed.gd, chest.gd,
##     wardrobe.gd and berth.gd, optional and read by later steps.
## A place is where one home stands, with an id that is written down (never made from its position):
## the map's list, `"homes": [{"id": "canal_1", "home": "base:houseboat", "at": [x, z], "yaw": 90,
## "height": 0.0}]`. `height` is metres above the sea (afloat); left out, the home stands on the land.
## A check stands its own with place() (on every machine, the same entries).
##
## Who holds which place is the host's, kept in the world file (core/world_save.gd): a player's record
## has "home" (the place they come back to, the newest taken) and, under a rule of more than one,
## "more" (the older ones). Taking: stand within the door's reach and hold the use key; the host checks
## who asks (their mark, never anything in the request), where their body is (its own view), that the
## place is free, and how often they ask. Holding it at your own door gives the home up. One each
## (rule base:homes_each, 0 turns homes off): taking another gives up the oldest. Every machine is
## told each place's state in Net.shared["homes"]: -1 free, 0 taken by a player who is away, or the
## network id of its owner. main.come_back_at asks wake_of() (rule base:home_respawn).

const DoorMark := preload("res://core/homes/door.gd")
const WakeMark := preload("res://core/homes/wake.gd")
const InsideMark := preload("res://core/homes/inside.gd")

const ASKS_A_SECOND := 4              # requests from one player in one second; the rest dropped
const FREE := -1
const AWAY := 0

var main: Node
var defs: Dictionary = {}            # "mod:name" -> the home's data file
var places: Dictionary = {}          # place id -> {id, home, def, node, door, wake, insides}
var unchecked := false               # tools/home.gd --home-break=unchecked: a claim is not checked (the check must fail)
var last_answer: Dictionary = {}     # peer -> what the host said to their last request ("" = done)
var _asks: Dictionary = {}           # peer -> [msec of each request in the last second]
var _published := {}
var _publish_in := 0.0
var _held := 0.0
var _sent := false
var _prompt: Label


func setup(m: Node) -> void:
	main = m
	defs = Mods.data_by_id("homes")
	var layer := CanvasLayer.new()
	layer.layer = 3
	add_child(layer)
	_prompt = Label.new()
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt.position.y -= 150
	_prompt.add_theme_font_size_override("font_size", 20)
	_prompt.add_theme_color_override("font_outline_color", Color.BLACK)
	_prompt.add_theme_constant_override("outline_size", 6)
	_prompt.hide()
	layer.add_child(_prompt)
	for entry in main.map.get("homes", []):
		var why := place(entry)
		if why != "":
			push_warning("map home: %s" % why)
	if main.world_save != null:
		main.world_save.joined.connect(_on_joined)


## Stand one place (every machine, the same entries). "" when it stood; otherwise why not.
func place(entry) -> String:
	if not entry is Dictionary:
		return "a place is not an object"
	var id := str(entry.get("id", ""))
	if id == "" or id.length() > 64:
		return "a place has no id"
	if places.has(id):
		return "the place %s is there twice" % id
	var home_id := str(entry.get("home", ""))
	var def: Dictionary = defs.get(home_id, {})
	if def.is_empty():
		return "the place %s names a home nobody has (%s)" % [id, home_id]
	var at = entry.get("at")
	if not at is Array or at.size() < 2:
		return "the place %s has no [x, z]" % id
	var mod_dir := Mods.dir_of(home_id.get_slice(":", 0))
	var packed = load(mod_dir.path_join(str(def.get("scene", "")))) if mod_dir != "" else null
	if not packed is PackedScene:
		return "the home %s has no scene" % home_id
	var node: Node3D = packed.instantiate()
	node.name = "Home_" + id.validate_node_name()
	var where := Vector3(float(at[0]), 0.0, float(at[1]))
	if entry.has("height"):
		where.y = float(entry["height"])          # afloat (or at a height of its own), metres above the sea
	else:
		where.y = main.ground(Vector3(where.x, 50.0, where.z)).y
	node.rotation.y = deg_to_rad(float(entry.get("yaw", 0.0)))
	node.position = where
	var p := {"id": id, "home": home_id, "def": def, "node": node, "door": null, "wake": null, "insides": []}
	for n in _all(node):
		if n.get_script() == DoorMark and p["door"] == null:
			p["door"] = n
		elif n.get_script() == WakeMark and p["wake"] == null:
			p["wake"] = n
		elif n.get_script() == InsideMark:
			p["insides"].append(n)
	if p["door"] == null or p["wake"] == null or p["insides"].is_empty():
		node.free()
		return "the home %s lacks a door, a wake point or an inside" % home_id
	var solids := node.get_node_or_null("Solids")
	if solids != null:
		var body := StaticBody3D.new()
		body.name = "Body"
		body.transform = solids.transform
		var drawn := node.get_node_or_null("Model") == null      # a stand-in: its boxes are what is seen
		for s in solids.get_children():
			if s is CollisionShape3D:
				solids.remove_child(s)
				body.add_child(s)
				if drawn and s.shape is BoxShape3D:
					var box := MeshInstance3D.new()
					var mesh := BoxMesh.new()
					mesh.size = s.shape.size
					box.mesh = mesh
					box.transform = s.transform
					box.material_override = _stand_in_look()
					body.add_child(box)
		node.remove_child(solids)
		solids.free()
		node.add_child(body)
	places[id] = p
	main.add_child(node)
	return ""


var _look: StandardMaterial3D

func _stand_in_look() -> StandardMaterial3D:
	if _look == null:
		_look = StandardMaterial3D.new()
		_look.albedo_color = Color(0.45, 0.42, 0.38)
	return _look


func _all(n: Node) -> Array:
	var out: Array = [n]
	for c in n.get_children():
		out.append_array(_all(c))
	return out


# --- who holds what (the host's) ---

## The places a record holds, oldest first.
static func owned(rec: Dictionary) -> Array:
	var out: Array = []
	var more = rec.get("more", [])
	if more is Array:
		for m in more:
			if m is String and m != "" and not out.has(m):
				out.append(m)
	var h = rec.get("home", "")
	if h is String and h != "" and not out.has(h):
		out.append(h)
	return out


static func _set_owned(rec: Dictionary, list: Array) -> void:
	rec["home"] = list.back() if not list.is_empty() else ""
	if list.size() > 1:
		rec["more"] = list.slice(0, list.size() - 1)
	else:
		rec.erase("more")


## The key of the record that holds a place, or "". (Two records naming one place, by a hand-edited
## file: the first key in order holds it.)
func owner_key(pid: String) -> String:
	var players: Dictionary = main.world_save.data.get("players", {})
	var keys := players.keys()
	keys.sort()
	for key in keys:
		if players[key] is Dictionary and owned(players[key]).has(pid):
			return key
	return ""


## What every machine is told of a place: FREE, AWAY or its owner's network id.
func state_of(pid: String) -> int:
	if multiplayer.is_server():
		var key := owner_key(pid)
		if key == "":
			return FREE
		for peer in main.world_save.keys:
			if main.world_save.keys[peer] == key:
				return int(peer)
		return AWAY
	return int(Net.shared.get("homes", {}).get(pid, FREE))


## The wake point of a player's home (host), or null: rule base:home_respawn, a home in this map.
func wake_of(peer: int) -> Variant:
	if not bool(Rules.get_value("base:home_respawn", true)) or int(Rules.get_value("base:homes_each", 1)) <= 0:
		return null
	var rec: Dictionary = main.world_save.record(peer)
	var h = rec.get("home", "")
	if h is String and places.has(h):
		return (places[h]["wake"] as Node3D).global_position
	return null


func is_inside(pid: String, at: Vector3) -> bool:
	if not places.has(pid):
		return false
	for box in places[pid]["insides"]:
		if box.has_point(at):
			return true
	return false


## The host takes a request to take a place. "" when it was taken; otherwise why not.
func try_take(peer: int, pid: String) -> String:
	if int(Rules.get_value("base:homes_each", 1)) <= 0:
		return "Homes are off in this game."
	if not places.has(pid):
		return "There is no such home."
	var key: String = main.world_save.keys.get(peer, "")
	if key == "":
		return "This game does not know you yet (a second copy on one machine is a visitor)."
	var why := _near(peer, pid)
	if why != "":
		return why
	var holder := owner_key(pid)
	if holder == key:
		return "It is yours already."
	if holder != "" and not unchecked:
		return "Somebody has this home."
	var rec: Dictionary = main.world_save.data["players"][key]
	var list := owned(rec)
	list.append(pid)
	while list.size() > int(Rules.get_value("base:homes_each", 1)):
		list.pop_front()                       # one each: taking another gives up the oldest
	_set_owned(rec, list)
	main.world_save.changed()
	_publish()
	return ""


## The host takes a request to give up a place.
func try_give_up(peer: int, pid: String) -> String:
	var key: String = main.world_save.keys.get(peer, "")
	if key == "" or owner_key(pid) != key:
		return "It is not yours."
	var why := _near(peer, pid)
	if why != "":
		return why
	var rec: Dictionary = main.world_save.data["players"][key]
	var list := owned(rec)
	list.erase(pid)
	_set_owned(rec, list)
	main.world_save.changed()
	_publish()
	return ""


## The asker's body, as the host sees it, alive and within the door's reach.
func _near(peer: int, pid: String) -> String:
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null or main.combat.is_dead(peer):
		return "You are not there."
	var reach := float((places[pid]["def"].get("door", {}) as Dictionary).get("reach", 3.0))
	if body.global_position.distance_to((places[pid]["door"] as Node3D).global_position) > reach:
		return "Stand at its door."
	return ""


func _too_often(peer: int) -> bool:
	var now := Time.get_ticks_msec()
	var list: Array = _asks.get(peer, []).filter(func(t): return now - int(t) < 1000)
	if list.size() >= ASKS_A_SECOND:
		_asks[peer] = list
		return true
	list.append(now)
	_asks[peer] = list
	return false


@rpc("any_peer", "call_local", "reliable")
func request_take(pid: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if _too_often(who):
		return
	_answer(who, try_take(who, str(pid).left(64)), "take")


@rpc("any_peer", "call_local", "reliable")
func request_give_up(pid: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if _too_often(who):
		return
	_answer(who, try_give_up(who, str(pid).left(64)), "give up")


func _answer(who: int, why: String, what: String) -> void:
	last_answer[who] = why
	var text := why if why != "" else ("This home is yours: you come back here." if what == "take" else "You have given this home up.")
	if who == multiplayer.get_unique_id():
		_told(text)
	else:
		_told.rpc_id(who, text)


@rpc("authority", "call_remote", "reliable")
func _told(text: String) -> void:
	if main != null and main.has_method("toast"):
		main.toast(text)


## A player's mark has been taken (host): one who holds a home starts in it (they joined before
## the host knew who they were, so they were put at the map's spawn first).
func _on_joined(peer: int, key: String) -> void:
	_publish()
	if key == "":
		return
	var p: Node = main.players.get_node_or_null(str(peer))
	if p == null:
		return                                  # (the host's own player: added after this, where come_back_at finds the home)
	var at: Vector3 = main.come_back_at(peer, "join")
	if main.last_come_back.get("by", "") != "home":
		return
	if peer == multiplayer.get_unique_id():
		p.teleport(at)
	else:
		p.teleport.rpc_id(peer, at)


func _publish() -> void:
	if not multiplayer.is_server():
		return
	var st := {}
	for pid in places:
		st[pid] = state_of(pid)
	if st != _published:
		_published = st
		Net.share("homes", st)


# --- every machine: the prompt at a door, and the hold ---

func _process(delta: float) -> void:
	if multiplayer.is_server():
		_publish_in -= delta
		if _publish_in <= 0.0:
			_publish_in = 0.5                   # (who is in and who is away changes as players come and go)
			_publish()
	var me: Node3D = main.local_player() if main != null and main.in_game else null
	var pid := ""
	if me != null and me.get("vehicle") == null:
		var best := INF
		for id in places:
			var reach := float((places[id]["def"].get("door", {}) as Dictionary).get("reach", 3.0))
			var d := me.global_position.distance_to((places[id]["door"] as Node3D).global_position)
			if d < reach and d < best:
				best = d
				pid = id
	if pid == "":
		_prompt.hide()
		_held = 0.0
		_sent = false
		return
	var st := state_of(pid)
	var mine := st == multiplayer.get_unique_id()
	var name_of := str(places[pid]["def"].get("name", "home")).to_lower()
	if int(Rules.get_value("base:homes_each", 1)) <= 0:
		_prompt.text = "Homes are off in this game."
	elif mine:
		_prompt.text = "Your %s. Hold Use to give it up." % name_of
	elif st == FREE:
		_prompt.text = "A free %s. Hold Use to take it." % name_of
	else:
		_prompt.text = "Taken (%s)." % ("away" if st == AWAY else "player %d" % st)
	_prompt.show()
	var hold := float((places[pid]["def"].get("door", {}) as Dictionary).get("hold", 0.8))
	if InputMap.has_action("use") and Input.is_action_pressed("use") and not Net.ui_open and (mine or st == FREE):
		_held += delta
		if _held >= hold and not _sent:
			_sent = true
			if mine:
				request_give_up.rpc_id(1, pid)
			else:
				request_take.rpc_id(1, pid)
	else:
		_held = 0.0
		_sent = false
