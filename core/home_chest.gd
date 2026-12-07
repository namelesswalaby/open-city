extends Node
## Player homes, step H8, the chest (Ada's design, DEVLOG Iteration 216, S3 and S7 rule 5, Part 4
## H8). One node, "HomeChest" under main, the same path on every machine for its RPCs.
##
## The chest is the owner's alone, and it is a list in their record of the world file, not a room
## of loose things: `"chest": [{"id": "base:crate", "n": 3}]`. It belongs to the player, not to the
## place, so moving home loses nothing. The home's file gives its size: "chest": {"slots": kinds,
## "stack": most of one kind}.
##   Put: inside your own home, at its chest (core/homes/chest.gd), holding a prop, the use key. The
##     request names the prop; the host puts it in only if it itself sees that prop in the asker's
##     hands (`holder`), the prop's file does not say "stash": false, and it is a prop (vehicles,
##     people and bodies never). The prop leaves the world: one fewer.
##   Take: the same place with empty hands: the host makes one of the first kind in front of the
##     owner, under the object limit (rule base:prop_limit, counted as the spawn menu counts). A
##     request can only take what the list holds: no request can name an id to add.
##   A stranger is refused (who asks is the network's word and their mark, never the request), as is
##   anybody not inside and at the chest, a full chest, and more than a few requests a second.
## An id in the list the game does not know (a mod taken out) is not shown and not taken, but kept
## and written back as it was, and still takes its slot. Counts the file holds over the stack are
## held to it when used.
## The owner is told what is in their chest (only they are): `_shown` to their machine.

const Controls := preload("res://core/controls.gd")
const BedMark := preload("res://core/homes/bed.gd")
const ChestMark := preload("res://core/homes/chest.gd")
const WardrobeMark := preload("res://core/homes/wardrobe.gd")
const REACH := 1.3

var main: Node
var no_hands := false                # tools/bed_chest.gd --bedchest-break=hands: the hands check off (the check must fail)
var put_count := 0                   # host: props put in (for the checks)
var taken_count := 0                 # host: props taken out (for the checks)
var last_answer: Dictionary = {}     # host: peer -> what it said to their last request ("" = done)
var seen: Dictionary = {}            # this machine: place id -> the list it was last shown (its own chest)
var _tap := false
var _prompt: Label


func setup(m: Node) -> void:
	main = m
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


## The chest's list from a record, each entry checked: a Dictionary with an id and a whole count of
## at least one; anything else is dropped. Unknown ids stay (written back as they were).
static func list_of(rec: Dictionary) -> Array:
	var out: Array = []
	var raw = rec.get("chest", [])
	if not raw is Array:
		return out
	for e in raw:
		if e is Dictionary and e.get("id") is String and str(e["id"]) != "" and (e.get("n") is int or e.get("n") is float) and int(e["n"]) >= 1:
			out.append({"id": str(e["id"]), "n": int(e["n"])})
	return out


## What may be shown and taken: known ids only, each held to the stack.
func shown_of(list: Array, stack: int) -> Array:
	var out: Array = []
	for e in list:
		if Mods.defs.has(e["id"]):
			out.append({"id": e["id"], "n": mini(int(e["n"]), stack)})
	return out


func _size(pid: String) -> Dictionary:
	var c = (main.homes.places[pid]["def"] as Dictionary).get("chest", {})
	if not c is Dictionary:
		c = {}
	return {"slots": maxi(1, int(c.get("slots", 12))), "stack": maxi(1, int(c.get("stack", 20)))}


## The asker owns the place, and their body (the host's view) is alive, on foot, inside it and at its
## chest. Returns [why, key, record].
func _owner_at_chest(peer: int, pid: String) -> Array:
	var homes: Node = main.homes
	if homes == null or not homes.places.has(pid):
		return ["There is no such home.", "", {}]
	if homes.mark_of(pid, ChestMark) == null:
		return ["This home has no chest.", "", {}]
	var key: String = main.world_save.keys.get(peer, "")
	if key == "" or homes.owner_key(pid) != key:
		return ["It is not yours.", "", {}]
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null or main.combat.is_dead(peer) or body.get("vehicle") != null:
		return ["You are not there.", "", {}]
	var mark: Node3D = homes.mark_of(pid, ChestMark)
	if not homes.is_inside(pid, body.global_position) or mark.global_position.distance_to(body.global_position) > REACH:
		return ["Stand at the chest.", "", {}]
	return ["", key, main.world_save.data["players"][key]]


## Host: put the prop named into the place's chest. "" when done; otherwise why not.
func try_put(peer: int, pid: String, entity_name: String) -> String:
	var at := _owner_at_chest(peer, pid)
	if at[0] != "":
		return at[0]
	var e: Node = main.entities.get_node_or_null(NodePath(entity_name.validate_node_name())) if entity_name != "" else null
	if e == null or e.is_queued_for_deletion() or not "def_id" in e or not "holder" in e:
		return "You are holding nothing to put in."
	if not no_hands and int(e.get("holder")) != peer:
		return "You are holding nothing to put in."
	var id := str(e.get("def_id"))
	var def: Dictionary = Mods.defs.get(id, {})
	if def.is_empty() or str(def.get("kind", "")) in ["vehicle", "npc"] or def.get("hidden", false) or not bool(def.get("stash", true)):
		return "That does not go in a chest."
	var size := _size(pid)
	var rec: Dictionary = at[2]
	var list := list_of(rec)
	var found := -1
	for i in list.size():
		if list[i]["id"] == id:
			found = i
	if found >= 0:
		if int(list[found]["n"]) >= size["stack"]:
			return "The chest is full."
		list[found]["n"] = int(list[found]["n"]) + 1
	else:
		if list.size() >= size["slots"]:
			return "The chest is full."
		list.append({"id": id, "n": 1})
	rec["chest"] = list
	main.world_save.changed()
	e.set("holder", 0)
	Hooks.emit("entity_removed", {"entity": e, "by": peer})
	e.queue_free()
	put_count += 1
	_show_to(peer, pid, list)
	return ""


## Host: take one of a kind out of the place's chest, in front of the owner.
func try_take(peer: int, pid: String, id: String) -> String:
	var at := _owner_at_chest(peer, pid)
	if at[0] != "":
		return at[0]
	var size := _size(pid)
	var rec: Dictionary = at[2]
	var list := list_of(rec)
	var found := -1
	for i in list.size():
		if list[i]["id"] == id and Mods.defs.has(id):
			found = i
	if found < 0:
		return "That is not in your chest."
	var made := 0
	for l in main.spawned_by.values():
		for n in l:
			if is_instance_valid(n) and not n.is_queued_for_deletion():
				made += 1
	if made >= int(Rules.get_value("base:prop_limit", 400)):
		return "Too many things in the world: the object limit is reached."
	var body: Node3D = main.players.get_node_or_null(str(peer))
	var fwd: Vector3 = -body.global_basis.z
	fwd.y = 0.0
	fwd = fwd.normalized() if fwd.length() > 0.01 else Vector3.FORWARD
	var where: Vector3 = body.global_position + fwd * 1.0 + Vector3(0, 0.8, 0)
	for way in [fwd, -fwd, fwd.cross(Vector3.UP), -fwd.cross(Vector3.UP)]:     # in front, or the first side that is still inside the home
		var spot: Vector3 = body.global_position + way * 1.0 + Vector3(0, 0.8, 0)
		if main.homes.is_inside(pid, spot):
			where = spot
			break
	var node: Node = main._server_spawn({"id": id, "xform": Transform3D(Basis(), where)}, peer)
	if node == null:
		return "It could not be made."
	node.set_meta("spawned_by", peer)
	if not main.spawned_by.has(peer):
		main.spawned_by[peer] = []
	main.spawned_by[peer].append(node)
	var n := mini(int(list[found]["n"]), size["stack"]) - 1
	if n <= 0:
		list.remove_at(found)
	else:
		list[found]["n"] = n
	rec["chest"] = list
	main.world_save.changed()
	taken_count += 1
	_show_to(peer, pid, list)
	return ""


func _show_to(peer: int, pid: String, list: Array) -> void:
	var shown := shown_of(list, _size(pid)["stack"])
	if peer == multiplayer.get_unique_id():
		_shown(pid, shown)
	else:
		_shown.rpc_id(peer, pid, shown)


@rpc("authority", "call_remote", "reliable")
func _shown(pid: String, list: Array) -> void:
	seen[pid] = list


func _answer(who: int, why: String, done: String) -> void:
	last_answer[who] = why
	var text := why if why != "" else done
	if who == multiplayer.get_unique_id():
		if main.has_method("toast"):
			main.toast(text)
	elif main.homes != null:
		main.homes._told.rpc_id(who, text)


@rpc("any_peer", "call_local", "reliable")
func request_put(pid: String, entity_name: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if main.homes._too_often(who):
		return
	_answer(who, try_put(who, str(pid).left(64), str(entity_name).left(64)), "In the chest.")


@rpc("any_peer", "call_local", "reliable")
func request_take(pid: String, id: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if main.homes._too_often(who):
		return
	_answer(who, try_take(who, str(pid).left(64), str(id).left(64)), "Out of the chest.")


## The owner asks what is in their chest (when they first come to it).
@rpc("any_peer", "call_local", "reliable")
func request_look(pid: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if main.homes._too_often(who):
		return
	pid = str(pid).left(64)
	var at := _owner_at_chest(who, pid)
	if at[0] == "":
		_show_to(who, pid, list_of(at[2]))


## This machine: the prop its own player is holding, or null.
func held_by_me() -> Node:
	var me := multiplayer.get_unique_id()
	for e in main.entities.get_children():
		if "holder" in e and int(e.get("holder")) == me and not e.is_queued_for_deletion():
			return e
	return null


var _looked := ""

func _process(_delta: float) -> void:
	if main == null:
		return
	var me: Node3D = main.local_player() if main.in_game else null
	var pid := ""
	if me != null and me.get("vehicle") == null and main.homes != null and not Net.ui_open:
		pid = main.homes.inside_which(me.global_position)
		if pid != "" and main.homes.nearest_mark(pid, me.global_position, [BedMark, ChestMark, WardrobeMark], REACH) != ChestMark:
			pid = ""
	if pid == "":
		_prompt.hide()
		_tap = false
		_looked = ""
		return
	var mine: bool = main.homes.state_of(pid) == multiplayer.get_unique_id()
	if not mine:
		_prompt.text = "Somebody's chest."
		_prompt.show()
		_tap = false
		return
	if _looked != pid:
		_looked = pid
		request_look.rpc_id(1, pid)
	var held := held_by_me()
	var list: Array = seen.get(pid, [])
	if held != null:
		var def: Dictionary = Mods.defs.get(str(held.get("def_id")), {})
		_prompt.text = Controls.say_keys("Your chest. Press <use> to put the %s in.") % str(def.get("name", "thing")).to_lower()
	elif not list.is_empty():
		var parts: Array = []
		for e in list:
			parts.append("%d %s" % [int(e["n"]), str(Mods.defs.get(e["id"], {}).get("name", e["id"]))])
		_prompt.text = Controls.say_keys("Your chest: %s. Press <use> to take one out.") % ", ".join(parts)
	else:
		_prompt.text = Controls.say_keys("Your chest is empty. Hold something and press <use> to put it in.")
	_prompt.show()
	var down := InputMap.has_action("use") and Input.is_action_pressed("use")
	if down and not _tap:
		if held != null:
			request_put.rpc_id(1, pid, str(held.name))
		elif not list.is_empty():
			request_take.rpc_id(1, pid, str(list[0]["id"]))
	_tap = down
