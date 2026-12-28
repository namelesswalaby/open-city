extends Node
## Player homes, step H7, the berth (Ada's design, DEVLOG Iteration 216, S7 rule 6, Part 4 H7). One
## node, "HomeBerth" under main, the same path on every machine for its RPCs.
##
## The berth keeps a kind of vehicle, not a hostage. A home's scene may have berth markers
## (core/homes/berth.gd): a place outside for one vehicle, with a name unique in the home and `takes`
## ("car", "boat", "air"; a bike, a van or a tank is a "car"). The home's file gives the numbers:
## "berth": {"reach": metres from the marker that count as in it, "every": seconds between two
## askings back}.
##   Keep: the owner gets out of a vehicle standing in their own berth, with nobody else aboard: the
##     host (the hook "vehicle_exited", so it is the host's own view, never a request's word) writes
##     its kind and colour into the owner's record of the world file, `"berths": {"bay": {"id":
##     "base:sedan", "color": "#2a6fdb"}}`. The record belongs to the player, as the chest does.
##     A request (request_keep) does the same for a script or a check, with the same checks.
##   Stand: when the owner joins, the host stands one of each kept kind in its berth, in its colour.
##   Ask back: the owner on foot at an empty berth presses Use (nothing is near enough to get into,
##     so the key is free): the host stands one again, at most once in "every" seconds (60). An empty
##     vehicle or a wreck in the berth is cleared away first; one with somebody in it is not.
##   In between it is an ordinary vehicle of the toybox: taken, blown up or sunk, nothing lasting is
##   lost, and the record still names the kind.
## Refused: a stranger (who asks is the network's word and their mark), a vehicle somebody else is in,
## a wreck, a kind the berth does not take, a vehicle not in the berth, a second asking within the
## minute, and more than a few requests a second (the homes' own limit).

const Controls := preload("res://core/controls.gd")
const BerthMark := preload("res://core/homes/berth.gd")
const REACH := 4.0                   # metres from the marker that are in the berth (the home's file may say)
const EVERY := 60.0                  # seconds between two askings back (the home's file may say)

var main: Node
var anyone := false                  # tools/home_berth.gd --berth-break=anyone: anyone may keep (the check must fail)
var kept_count := 0                  # host: vehicles kept (for the checks)
var stood_count := 0                 # host: vehicles stood in a berth (for the checks)
var last_answer: Dictionary = {}     # host: peer -> what it said to their last request ("" = done)
var stood: Dictionary = {}           # host: "place/berth" -> the vehicle it last stood there
var kept_here: Dictionary = {}       # this machine: place id -> {berth name: vehicle id}, its own (told by the host)
var _called: Dictionary = {}         # host: "key/place/berth" -> msec of the last asking back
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
	Hooks.on("vehicle_exited", _on_exited)
	if main.world_save != null:
		main.world_save.joined.connect(_on_joined)


## What a vehicle's file makes it, for a berth's `takes`.
static func kind_of(def: Dictionary) -> String:
	if def.get("boat") is Dictionary:
		return "boat"
	if def.get("flight") is Dictionary:
		return "air"
	return "car"


## A record's berths, each entry checked: {name: {"id", "color"}}. Anything else is dropped.
static func berths_of(rec: Dictionary) -> Dictionary:
	var out := {}
	var raw = rec.get("berths", {})
	if not raw is Dictionary:
		return out
	for k in raw:
		var e = raw[k]
		if k is String and k != "" and e is Dictionary and e.get("id") is String and str(e["id"]) != "":
			out[k] = {"id": str(e["id"]), "color": str(e.get("color", ""))}
	return out


## A place's berth markers.
func marks_of(pid: String) -> Array:
	var out: Array = []
	var p: Dictionary = main.homes.places.get(pid, {})
	if not p.has("node") or not is_instance_valid(p["node"]):
		return out
	for n in main.homes._all(p["node"]):
		if n.get_script() == BerthMark:
			out.append(n)
	return out


func mark_named(pid: String, berth: String) -> Node3D:
	for m in marks_of(pid):
		if str(m.berth_name) == berth:
			return m
	return null


func _num(pid: String, key: String, fallback: float) -> float:
	var b = (main.homes.places[pid]["def"] as Dictionary).get("berth", {})
	return float(b.get(key, fallback)) if b is Dictionary else fallback


func _in_berth(pid: String, mark: Node3D, at: Vector3) -> bool:
	var d: Vector3 = at - mark.global_position
	return Vector2(d.x, d.z).length() <= _num(pid, "reach", REACH) and absf(d.y) < 4.0


func _vehicle(vname: String) -> Node:
	if vname == "":
		return null
	var v: Node = main.entities.get_node_or_null(NodePath(vname.validate_node_name()))
	if v == null or v.is_queued_for_deletion() or not v.is_in_group("vehicles"):
		return null
	return v


static func _aboard_but(v: Node, peer: int) -> bool:
	if int(v.driver_id) != 0 and int(v.driver_id) != peer:
		return true
	for r in v.riders:
		if int(r) != 0 and int(r) != peer:
			return true
	return false


## Host: keep the vehicle named in the place's berth for the asker. "" when done; otherwise why not.
func try_keep(peer: int, pid: String, berth: String, vname: String) -> String:
	var homes: Node = main.homes
	if homes == null or not homes.places.has(pid):
		return "There is no such home."
	var mark := mark_named(pid, berth)
	if mark == null:
		return "This home has no such berth."
	var key: String = main.world_save.keys.get(peer, "")
	var holder: String = homes.owner_key(pid)
	if key == "" or (holder != key and not anyone):
		return "It is not your berth."
	if anyone and holder != "":
		key = holder                          # (the break: a stranger's word is taken, written to the owner's record)
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null or main.combat.is_dead(peer):
		return "You are not there."
	var v := _vehicle(vname)
	if v == null:
		return "There is nothing to keep."
	if bool(v.wrecked):
		return "It is a wreck."
	if str(v.get("home_place")) != "":         # a home that moves (H10) is kept at its own berth, not in one
		return "It is a home: it has a mooring of its own."
	if _aboard_but(v, peer):
		return "Somebody is in it."
	if not _in_berth(pid, mark, v.global_position):
		return "It is not in the berth."
	if not _in_berth(pid, mark, body.global_position) and body.get("vehicle") != v:
		return "Stand at the berth."
	var def: Dictionary = Mods.defs.get(str(v.def_id), {})
	if not Array(mark.takes).has(kind_of(def)):
		return "This berth does not take a %s." % kind_of(def)
	var rec: Dictionary = main.world_save.data["players"][key]
	var list := berths_of(rec)
	list[berth] = {"id": str(v.def_id), "color": _color_of(v, def)}
	rec["berths"] = list
	main.world_save.changed()
	stood[pid + "/" + berth] = v
	kept_count += 1
	_tell_kept(peer, pid, list)
	return ""


func _color_of(v: Node, def: Dictionary) -> String:
	var data = v.get_meta("data", {}) if v.has_meta("data") else {}
	var c := str(data.get("color", def.get("color", "#a02c2c"))) if data is Dictionary else str(def.get("color", "#a02c2c"))
	return Color.from_string(c, Color.RED).to_html(false)


## Host: stand the owner's kept vehicle again in a berth they ask for. "" when done.
func try_call(peer: int, pid: String, berth: String) -> String:
	var homes: Node = main.homes
	if homes == null or not homes.places.has(pid):
		return "There is no such home."
	var mark := mark_named(pid, berth)
	if mark == null:
		return "This home has no such berth."
	var key: String = main.world_save.keys.get(peer, "")
	if key == "" or homes.owner_key(pid) != key:
		return "It is not your berth."
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null or main.combat.is_dead(peer) or body.get("vehicle") != null:
		return "You are not there."
	if not _in_berth(pid, mark, body.global_position):
		return "Stand at the berth."
	var entry: Dictionary = berths_of(main.world_save.data["players"][key]).get(berth, {})
	if entry.is_empty() or not Mods.defs.has(entry["id"]):
		return "Nothing is kept here."
	var ck := key + "/" + pid + "/" + berth
	var now := Time.get_ticks_msec()
	if _called.has(ck) and now - int(_called[ck]) < int(_num(pid, "every", EVERY) * 1000.0):
		return "Once a minute: it was brought %d s ago." % int((now - int(_called[ck])) / 1000)
	var why := _stand(pid, mark, entry, peer)
	if why == "":
		_called[ck] = now
	return why


## Host: clear the berth of empty vehicles and wrecks, and stand one of the kept kind in it.
func _stand(pid: String, mark: Node3D, entry: Dictionary, owner_peer: int) -> String:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v == main.homes.places[pid].get("hull") or v.is_queued_for_deletion() or not _in_berth(pid, mark, v.global_position):
			continue
		if _aboard_but(v, 0) or (bool(v.autopilot) and not bool(v.wrecked)):
			return "Something is in the way."
		Hooks.emit("entity_removed", {"entity": v, "by": owner_peer})
		v.queue_free()
	var def: Dictionary = Mods.defs.get(entry["id"], {})
	var at: Vector3 = mark.global_position
	if kind_of(def) != "boat":
		at.y = main.ground(Vector3(at.x, 0.0, at.z)).y + 0.6
	var data := {"id": entry["id"], "xform": Transform3D(mark.global_basis.orthonormalized(), at)}
	if str(entry.get("color", "")) != "":
		data["color"] = "#" + str(entry["color"]).trim_prefix("#")
	var node: Node = main._server_spawn(data, owner_peer)
	if node == null:
		return "It could not be made."
	node.set_meta("spawned_by", owner_peer)          # a player's, not the town's (police.gd)
	stood[pid + "/" + str(mark.berth_name)] = node
	stood_count += 1
	return ""


## Host: a driver got out. Their own berth, with the vehicle in it: kept.
func _on_exited(info: Dictionary) -> void:
	if not multiplayer.is_server():
		return
	var v: Node = info.get("vehicle")
	var peer := int(info.get("driver", 0))
	if v == null or peer <= 0:
		return
	var key: String = main.world_save.keys.get(peer, "")
	if key == "":
		return
	for pid in main.homes.owned(main.world_save.data["players"].get(key, {})):
		for mark in marks_of(pid):
			if _in_berth(pid, mark, v.global_position):
				var why := try_keep(peer, pid, str(mark.berth_name), str(v.name))
				_answer(peer, why, "Kept: it will be here when you come back.")
				return


## Host: a player's mark is taken: one of each kind they keep is stood in its berth.
var _waiting := {}


func attached(pid: String) -> void:
	for peer in _waiting.keys():
		var missing: Array = _waiting[peer]
		if not missing.has(pid):
			continue
		missing.erase(pid)
		var key := str(main.world_save.keys.get(peer, ""))
		if key != "" and main.homes.owner_key(pid) == key:
			_restore(peer, key, pid)


func _on_joined(peer: int, key: String) -> void:
	_waiting[peer] = []
	_restore(peer, key)


func _restore(peer: int, key: String, only: String = "") -> void:
	if key == "":
		return
	var rec: Dictionary = main.world_save.data["players"].get(key, {})
	var list := berths_of(rec)
	for pid in main.homes.owned(rec):
		if only != "" and only != pid:
			continue
		if not main.homes.places.has(pid):
			if main.homes.moving.has(pid):
				_waiting[peer].append(pid)
			continue
		var mine := {}
		for mark in marks_of(pid):
			var b := str(mark.berth_name)
			if list.has(b) and Mods.defs.has(list[b]["id"]):
				mine[b] = list[b]["id"]
				var old: Node = stood.get(pid + "/" + b)
				if is_instance_valid(old) and not old.is_queued_for_deletion() and not bool(old.wrecked) and _in_berth(pid, mark, old.global_position):
					continue                      # (still standing there from before)
				_stand(pid, mark, list[b], peer)
		_tell_kept(peer, pid, list)


func _tell_kept(peer: int, pid: String, list: Dictionary) -> void:
	var shown := {}
	for b in list:
		shown[b] = list[b]["id"]
	if peer == multiplayer.get_unique_id():
		_kept(pid, shown)
	else:
		_kept.rpc_id(peer, pid, shown)


@rpc("authority", "call_remote", "reliable")
func _kept(pid: String, list: Dictionary) -> void:
	kept_here[pid] = list


func _answer(who: int, why: String, done: String) -> void:
	last_answer[who] = why
	var text := why if why != "" else done
	if who == multiplayer.get_unique_id():
		if main.has_method("toast"):
			main.toast(text)
	elif main.homes != null:
		main.homes._told.rpc_id(who, text)


@rpc("any_peer", "call_local", "reliable")
func request_keep(pid: String, berth: String, vname: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if main.homes._too_often(who):
		return
	_answer(who, try_keep(who, str(pid).left(64), str(berth).left(64), str(vname).left(64)), "Kept: it will be here when you come back.")


@rpc("any_peer", "call_local", "reliable")
func request_call(pid: String, berth: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if main.homes._too_often(who):
		return
	_answer(who, try_call(who, str(pid).left(64), str(berth).left(64)), "Brought to your berth.")


# --- every machine: the prompt at your own berth, and the use key there ---

func _process(_delta: float) -> void:
	if main == null or main.homes == null:
		return
	var me: Node3D = main.local_player() if main.in_game else null
	if me == null or Net.ui_open:
		_prompt.hide()
		_tap = false
		return
	var my_id := multiplayer.get_unique_id()
	var at: Vector3 = me.global_position
	var riding = me.get("vehicle")
	if riding != null and not is_instance_valid(riding):
		riding = null              # (a vehicle freed under its rider: taking it as a Node was a script error each time)
	var found: Node3D = null
	var found_pid := ""
	for pid in main.homes.places:
		if main.homes.state_of(pid) != my_id:
			continue
		for mark in marks_of(pid):
			if _in_berth(pid, mark, riding.global_position if riding != null else at):
				found = mark
				found_pid = pid
	if found == null:
		_prompt.hide()
		_tap = false
		return
	var berth := str(found.berth_name)
	var kept_id := str(kept_here.get(found_pid, {}).get(berth, ""))
	var kept_name := str(Mods.defs.get(kept_id, {}).get("name", "vehicle")).to_lower()
	if riding != null:
		var kind := kind_of(Mods.defs.get(str(riding.def_id), {}))
		if Array(found.takes).has(kind):
			_prompt.text = "Your berth. Get out here to keep this %s." % str(Mods.defs.get(str(riding.def_id), {}).get("name", "vehicle")).to_lower()
		else:
			_prompt.text = "Your berth takes a %s." % " or a ".join(Array(found.takes))
		_prompt.show()
		_tap = false
		return
	var near_one := false                     # (Use gets into anything this near: then the key is not ours)
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not bool(v.wrecked) and v.reach_from(at) < 4.0:
			near_one = true
	if near_one or kept_id == "":
		_prompt.text = "Your berth. Leave a %s here to keep it." % " or a ".join(Array(found.takes)) if kept_id == "" else "Your berth: your %s." % kept_name
		_prompt.show()
		_tap = false
		return
	_prompt.text = Controls.say_keys("Your berth. Press <use> to have your %s brought.") % kept_name
	_prompt.show()
	var down := InputMap.has_action("use") and Input.is_action_pressed("use")
	if down and not _tap:
		request_call.rpc_id(1, found_pid, berth)
	_tap = down
