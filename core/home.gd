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
##
## Step H4, the door, the inside and the truce (S7 rules 3 and 4). A taken home's door is locked or
## open: the owner's choice, kept in their record ("door"), locked to begin with and locked whenever
## the owner is not in the game; a free home's is open. Tap the use key at your own door to lock or
## open it (holding it still gives the home up). Locked, the doorway (door.gd's box) is solid on every
## machine to everyone but the owner (their body is excepted), and the host puts out at the door's
## `out` anybody else it finds inside, ten times a second: that covers a changed game that ignores the
## door, a teleport, a body thrown in, and a visitor still inside when it locks. Every machine is told
## which doors are locked in Net.shared["home_doors"]. The truce (the home's "truce", rule
## base:home_truce): no harm from one player to another while either is inside such a home
## (core/combat.gd asks truce()); the town's people, the police, falls and a player's own blasts hurt
## as before.

const Controls := preload("res://core/controls.gd")
const Hints := preload("res://core/hints.gd")
const DoorMark := preload("res://core/homes/door.gd")
const DoorBox := preload("res://core/door_box.gd")
const FrontDoor := preload("res://core/homes/front_door.gd")
const WakeMark := preload("res://core/homes/wake.gd")
const InsideMark := preload("res://core/homes/inside.gd")

const ASKS_A_SECOND := 4              # requests from one player in one second; the rest dropped
const FREE := -1
const AWAY := 0

var main: Node
var defs: Dictionary = {}            # "mod:name" -> the home's data file
var places: Dictionary = {}          # place id -> {id, home, def, node, door, wake, insides}
var unchecked := false               # tools/home.gd --home-break=unchecked: a claim is not checked (the check must fail)
var no_put_out := false              # tools/home_door.gd --homedoor-break=putout: nobody is put out (the check must fail)
var no_truce := false                # tools/home_door.gd --homedoor-break=truce: the truce is not kept (the check must fail)
var put_out_count := 0               # host: bodies put out of a locked home (for the checks)
var truce_kept := 0                  # host: blows the truce took away (for the checks)
const PUT_OUT_EVERY := 0.1           # seconds between the host's looks inside the locked homes
var _put_out_in := 0.0
var _doors_published := {}
var _tap := false                    # the use key went down at your own door (a tap locks or opens it)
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
	if moving.has(id) or (places.has(id) and not (entry.has("vehicle") and places[id].has("hull"))):
		return "the place %s is there twice" % id      # (a guest's hull may arrive before its place's entry)
	var home_id := str(entry.get("home", ""))
	if entry.has("vehicle") and home_id == "":      # (a moving place may leave its home to the vehicle's file)
		home_id = str(Mods.defs.get(str(entry["vehicle"]), {}).get("home", ""))
	var def: Dictionary = defs.get(home_id, {})
	if def.is_empty():
		return "the place %s names a home nobody has (%s)" % [id, home_id]
	var at = entry.get("at")
	if not at is Array or at.size() < 2:
		return "the place %s has no [x, z]" % id
	if entry.has("vehicle"):                  # a home that moves (H10): the place is the vehicle's berth
		return _place_moving(id, home_id, entry)
	var node := _scene_of(home_id, def)
	if node == null:
		return "the home %s has no scene" % home_id
	node.name = "Home_" + id.validate_node_name()
	var where := Vector3(float(at[0]), 0.0, float(at[1]))
	if entry.has("height"):
		where.y = float(entry["height"])          # afloat (or at a height of its own), metres above the sea
	else:
		where.y = main.ground(Vector3(where.x, 0.0, where.z)).y     # (ground() lifts the y it is given by the height there)
	node.rotation.y = deg_to_rad(float(entry.get("yaw", 0.0)))
	node.position = where
	var p := _build(id, home_id, def, node, null)
	if p.is_empty():
		return "the home %s lacks a door, a wake point or an inside" % home_id
	places[id] = p
	main.add_child(node)
	return ""


func _scene_of(home_id: String, def: Dictionary) -> Node3D:
	var mod_dir := Mods.dir_of(home_id.get_slice(":", 0))
	var packed = load(mod_dir.path_join(str(def.get("scene", "")))) if mod_dir != "" else null
	if not packed is PackedScene:
		return null
	return packed.instantiate() as Node3D


## A place's record made from its home scene's node: the markers found, the door's solid made, and
## the scene's "Solids" moved onto one still body, or (a home that moves, H10) onto the hull that
## carries it (shapes under a still body dragged by its parent have no speed of their own: S5).
## Empty, and the node freed, when the scene lacks a door, a wake point or an inside.
func _build(id: String, home_id: String, def: Dictionary, node: Node3D, hull: PhysicsBody3D) -> Dictionary:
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
		return {}
	_make_door(p)
	if hull != null:
		hull.add_collision_exception_with(p["leaf"])     # (the locked door's leaf rides in the hull: it must not push it)
	var solids := node.get_node_or_null("Solids")
	if solids != null:
		var body: Node3D = StaticBody3D.new() if hull == null else Node3D.new()     # (moving: only the drawn boxes stay here)
		body.name = "Body"
		body.transform = solids.transform
		var drawn := node.get_node_or_null("Model") == null      # a stand-in: its boxes are what is seen
		var to_hull: Transform3D = node.transform * solids.transform     # (the home's node is the hull's child)
		for s in solids.get_children():
			if s is CollisionShape3D:
				solids.remove_child(s)
				s.owner = null                 # (it leaves the scene it was saved in: no warning about its owner)
				var local: Transform3D = s.transform
				if hull == null:
					body.add_child(s)
				else:
					s.name = "Home_" + String(s.name)
					s.transform = to_hull * local
					hull.add_child(s)
				if drawn and s.shape is BoxShape3D:
					var box := MeshInstance3D.new()
					var mesh := BoxMesh.new()
					mesh.size = s.shape.size
					box.mesh = mesh
					box.transform = local
					box.material_override = _stand_in_look()
					body.add_child(box)
		node.remove_child(solids)
		solids.free()
		node.add_child(body)
	return p


# --- a home that moves (H10): its scene rides on a vehicle's hull ---
#
# A place whose entry names a vehicle, `{"id": "canal_2", "vehicle": "base:houseboat", "at": [x, z],
# "yaw": 0, "height": 0}`, is that vehicle; the vehicle's file says which home it carries ("home") and
# where ("home_at"). The entry's place is its berth: the host stands the hull there, puts it back there
# when its owner asks (core/home_hull.gd) and whenever its owner is not in the game, so the world file
# never holds where it is. Every machine builds the home on the hull when the hull arrives (the
# spawner names it the same everywhere), and the place exists while the hull does.

var moving: Dictionary = {}          # host: place id -> {entry, vehicle, berth (Transform3D), hull}


func _place_moving(id: String, home_id: String, entry: Dictionary) -> String:
	var vid := str(entry["vehicle"])
	var vdef: Dictionary = Mods.defs.get(vid, {})
	if vdef.get("kind", "") != "vehicle" or str(vdef.get("home", "")) == "":
		return "the place %s names a vehicle that carries no home (%s)" % [id, vid]
	if home_id != "" and home_id != str(vdef["home"]):
		return "the place %s says home %s, its vehicle carries %s" % [id, home_id, vdef["home"]]
	var at: Array = entry["at"]
	var berth := Transform3D(Basis(Vector3.UP, deg_to_rad(float(entry.get("yaw", 0.0)))), Vector3(float(at[0]), float(entry.get("height", 0.0)), float(at[1])))
	moving[id] = {"entry": entry, "vehicle": vid, "berth": berth, "hull": places[id]["hull"] if places.has(id) else null}
	if main.in_game:
		if multiplayer.is_server():
			stand_hull(id)
	else:
		_stand_on_entering(id)
	return ""


## A place from the map is read in main._ready, on every machine, before the game has a host: the
## offline peer says every machine is the server then, and a guest that stood its own hull met the
## host's arriving under the same name (the map's first moving place, the PC's item 65). The hull is
## stood once the game has begun, by the host alone.
func _stand_on_entering(id: String) -> void:
	while not main.in_game:
		await get_tree().process_frame
	if multiplayer.is_server() and moving.has(id) and not is_instance_valid(moving[id]["hull"]):
		stand_hull(id)


## Host: a new hull for a moving place, at its berth (the old one, if any, taken away).
func stand_hull(pid: String) -> Node3D:
	var m: Dictionary = moving.get(pid, {})
	if m.is_empty():
		return null
	if is_instance_valid(m["hull"]):
		m["hull"].queue_free()
	m["hull"] = main.spawn_entity({"id": m["vehicle"], "xform": m["berth"], "home_place": pid})
	return m["hull"]


## Every machine, when a vehicle that carries a home arrives (core/vehicle.gd setup, deferred): its
## home's scene built onto it, the hull made walkable (core/aboard.gd), the place registered.
func attach(pid: String, hull: PhysicsBody3D) -> void:
	if pid == "" or not is_instance_valid(hull):
		return
	var vdef: Dictionary = Mods.defs.get(str(hull.get("def_id")), {})
	var home_id := str(vdef.get("home", ""))
	var def: Dictionary = defs.get(home_id, {})
	var node := _scene_of(home_id, def) if not def.is_empty() else null
	if node == null:
		push_warning("vehicle %s carries a home nobody has (%s)" % [hull.name, home_id])
		return
	if places.has(pid) and is_instance_valid(places[pid]["node"]):
		places[pid]["node"].queue_free()
	node.name = "Home"
	var h = vdef.get("home_at", [0, 0, 0])
	node.position = Vector3(float(h[0]), float(h[1]), float(h[2])) if h is Array and h.size() >= 3 else Vector3.ZERO
	hull.add_child(node)
	var p := _build(pid, home_id, def, node, hull)
	if p.is_empty():
		return
	p["hull"] = hull
	places[pid] = p
	if moving.has(pid):
		moving[pid]["hull"] = hull
	var w = vdef.get("walk_inside")          # where a body may stand in it, in the hull's space: [x, y, z, width, height, length]
	if w is Array and w.size() >= 6:
		hull.set_meta("inside", AABB(Vector3(float(w[0]), float(w[1]), float(w[2])), Vector3(float(w[3]), float(w[4]), float(w[5]))))
		hull.add_to_group("walkable")
	hull.tree_exiting.connect(func():
		if places.has(pid) and places[pid].get("hull") == hull:
			places.erase(pid))
	if moving.has(pid) and multiplayer.is_server() and main.world_save != null:
		_greet_owners(pid)


## Host: a moving place has just been added, after its owners joined (the host's own join comes before
## the deferred attach): do for them what joining does. The wake, only for one still at the map's
## spawn (not one who has walked off), then the berths and the "kept here" word.
func _greet_owners(pid: String) -> void:
	var key := owner_key(pid)
	if key == "":
		return
	for peer in main.world_save.keys:
		if main.world_save.keys[peer] != key:
			continue
		var p: Node = main.players.get_node_or_null(str(peer))
		if p != null:
			var s: Array = main.map.get("spawn", [0, 1, 6])
			var near := Vector2(p.global_position.x, p.global_position.z).distance_to(Vector2(float(s[0]), float(s[2]))) < 30.0
			if near:
				var at: Vector3 = main.come_back_at(int(peer), "join")
				if main.last_come_back.get("by", "") == "home":
					if int(peer) == multiplayer.get_unique_id():
						p.teleport(at)
					else:
						p.teleport.rpc_id(int(peer), at)
		if main.home_berth != null:
			main.home_berth._on_joined(int(peer), key)


## The doorway's solid (H4): a still body with door.gd's box, on while the door is locked, with the
## owner's body excepted. Its leaf is drawn while it is locked, so a locked door is seen to be shut.
func _make_door(p: Dictionary) -> void:
	var door: Node3D = p["door"]
	var d := DoorBox.make(door, door.size, _door_look())      # (the shops' shut doors use the same box: core/door_box.gd)
	p["door_box"] = d
	for n in (p["node"] as Node).find_children("*", "Node3D", true, false):
		if n.get_script() == FrontDoor:        # (item 336: a home with a leaf that swings shows its door shut with it, not the box)
			(d["mesh"] as MeshInstance3D).mesh = null
			break
	p["leaf"] = d["body"]
	p["excepted"] = null
	p["locked"] = false


var _door_mat: StandardMaterial3D

func _door_look() -> StandardMaterial3D:
	if _door_mat == null:
		_door_mat = StandardMaterial3D.new()
		_door_mat.albedo_color = Color(0.32, 0.22, 0.14)
	return _door_mat


var _look: StandardMaterial3D

func _stand_in_look() -> StandardMaterial3D:
	if _look == null:
		_look = StandardMaterial3D.new()
		_look.albedo_color = Color(0.45, 0.42, 0.38)
	return _look


## A place's first marker with this script (bed.gd, chest.gd, ...), or null (H6, H8).
func mark_of(pid: String, script: Script) -> Node3D:
	var p: Dictionary = places.get(pid, {})
	if not p.has("node") or not is_instance_valid(p["node"]):
		return null
	if not p.has("marks"):
		p["marks"] = {}
	if not p["marks"].has(script):
		p["marks"][script] = null
		for n in _all(p["node"]):
			if n.get_script() == script:
				p["marks"][script] = n
				break
	var m = p["marks"][script]
	return m if is_instance_valid(m) else null


## Which of these marker scripts in a place is nearest a point, within `reach`; null when none is.
## (So a bed and a chest side by side never both answer the use key.)
func nearest_mark(pid: String, at: Vector3, scripts: Array, reach: float) -> Script:
	var best: Script = null
	var best_d := reach
	for s in scripts:
		var m := mark_of(pid, s)
		if m != null and m.global_position.distance_to(at) < best_d:
			best_d = m.global_position.distance_to(at)
			best = s
	return best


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


## The place a point is inside, or "".
func inside_which(at: Vector3) -> String:
	for pid in places:
		if is_inside(pid, at):
			return pid
	return ""


## Host: is a taken place's door locked? Free: open. Owner away: locked. Owner in: their choice.
func locked_on_host(pid: String) -> bool:
	var key := owner_key(pid)
	if key == "":
		return false
	if state_of(pid) <= 0:
		return true
	var rec = main.world_save.data.get("players", {}).get(key, {})
	return not (rec is Dictionary and str(rec.get("door", "locked")) == "open")


## Every machine: is this door locked, as it was told?
func is_locked(pid: String) -> bool:
	if multiplayer.is_server():
		return locked_on_host(pid)
	return int(Net.shared.get("home_doors", {}).get(pid, 0)) == 1


## Host: does the truce take away harm from player `by` to player `peer`? (Rule base:home_truce;
## the home's own "truce".) Only blows between two different players; either one inside such a home.
func truce(by: int, peer: int) -> bool:
	if no_truce or by <= 0 or by == peer or not bool(Rules.get_value("base:home_truce", true)):
		return false
	if main.players.get_node_or_null(str(by)) == null:
		return false
	for who in [by, peer]:
		var body: Node3D = main.players.get_node_or_null(str(who))
		if body == null:
			continue
		var pid := inside_which(body.global_position)
		if pid != "" and bool(places[pid]["def"].get("truce", true)):
			truce_kept += 1
			return true
	return false


## The host takes a request to lock or open a door: the owner, at it.
func try_door(peer: int, pid: String, lock: bool) -> String:
	if not places.has(pid):
		return "There is no such home."
	var key: String = main.world_save.keys.get(peer, "")
	if key == "" or owner_key(pid) != key:
		return "It is not yours."
	var why := _near(peer, pid)
	if why != "":
		return why
	main.world_save.data["players"][key]["door"] = "locked" if lock else "open"
	main.world_save.changed()
	_publish()
	return ""


## Host: anybody but the owner found inside a locked home is put out at its door's `out`.
func _put_out() -> void:
	if no_put_out:
		return
	for pid in places:
		if not locked_on_host(pid):
			continue
		var owner := state_of(pid)
		var out := out_of(pid)
		for body in main.players.get_children():
			var peer := int(body.peer_id)
			if peer == owner or main.combat.is_dead(peer) or not is_inside(pid, body.global_position):
				continue
			put_out_count += 1
			main.combat._fall_of.erase(peer)            # (being put out is not a fall: the watcher reads speed from heights)
			if peer == multiplayer.get_unique_id():
				body.teleport(out)
			elif is_instance_valid(places[pid].get("hull")):
				body.global_position = out             # (the host's own view at once, so it is not put out twice)
				# A home that moves (H10): the guest's copy of the hull is where the host's was a moment
				# ago, so the point is sent in the hull's space and found on the guest's own copy.
				_out_aboard.rpc_id(peer, pid, (places[pid]["hull"] as Node3D).global_transform.affine_inverse() * out)
			else:
				body.global_position = out             # (the host's own view at once, so it is not put out twice)
				body.teleport.rpc_id(peer, out)


## A guest put out of a home that moves: `local` is in the hull's space, found on this machine's copy.
@rpc("authority", "call_remote", "reliable")
func _out_aboard(pid: String, local: Vector3) -> void:
	var me: Node3D = main.local_player()
	var hull = places.get(pid, {}).get("hull")
	if me != null and is_instance_valid(hull):
		me.teleport((hull as Node3D).global_transform * local)


## Where a body put out of a place stands: the door's `out`, in the home scene's own space.
func out_of(pid: String) -> Vector3:
	var door: Node3D = places[pid]["door"]
	return (places[pid]["node"] as Node3D).global_transform * door.out


## Every machine: each door's solid on while locked, the owner's body excepted.
func _set_doors() -> void:
	for pid in places:
		var p: Dictionary = places[pid]
		if not p.has("leaf"):
			continue
		var locked := is_locked(pid)
		var st := state_of(pid)
		var owner_body: Node = main.players.get_node_or_null(str(st)) if st > 0 else null
		var d: Dictionary = p["door_box"]
		if p["excepted"] != owner_body:
			if is_instance_valid(p["excepted"]):
				DoorBox.let_through(d, p["excepted"], false)
			if owner_body != null:
				DoorBox.let_through(d, owner_body, true)
			p["excepted"] = owner_body
		if p["locked"] != locked:
			p["locked"] = locked
			DoorBox.set_shut(d, locked)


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


@rpc("any_peer", "call_local", "reliable")
func request_door(pid: String, lock: bool) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if _too_often(who):
		return
	_answer(who, try_door(who, str(pid).left(64), bool(lock)), "lock" if lock else "open")


func _answer(who: int, why: String, what: String) -> void:
	last_answer[who] = why
	var said := {"take": "This home is yours: you come back here.", "give up": "You have given this home up.", "lock": "Locked: only you can come in.", "open": "Open: anyone may come in."}
	var text := why if why != "" else str(said.get(what, ""))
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
	var doors := {}
	for pid in places:
		doors[pid] = 1 if locked_on_host(pid) else 0
	if doors != _doors_published:
		_doors_published = doors
		Net.share("home_doors", doors)


# --- every machine: the prompt at a door, and the hold ---

func _process(delta: float) -> void:
	if multiplayer.is_server():
		_publish_in -= delta
		if _publish_in <= 0.0:
			_publish_in = 0.5                   # (who is in and who is away changes as players come and go)
			_publish()
		_put_out_in -= delta
		if _put_out_in <= 0.0:
			_put_out_in = PUT_OUT_EVERY
			_put_out()
	if main != null:
		_set_doors()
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
	Hints.flags["near_hold"] = pid != "" and state_of(pid) == FREE and int(Rules.get_value("base:homes_each", 1)) > 0      # (item 231: the first time, a hint says what "hold" means)
	if pid == "":
		_prompt.hide()
		_held = 0.0
		_sent = false
		_tap = false
		return
	var st := state_of(pid)
	var mine := st == multiplayer.get_unique_id()
	var name_of := str(places[pid]["def"].get("name", "home")).to_lower()
	if int(Rules.get_value("base:homes_each", 1)) <= 0:
		_prompt.text = "Homes are off in this game."
	elif mine:
		_prompt.text = Controls.say_keys("Your %s, %s. Tap <use> to %s it, hold to give it up.") % [name_of, "locked" if is_locked(pid) else "open", "open" if is_locked(pid) else "lock"]
	elif st == FREE:
		_prompt.text = Controls.say_keys("A free %s. Hold <use> down to take it." if _held <= 0.0 else "Keep holding <use> ... %d%%") % (name_of if _held <= 0.0 else int(100.0 * clampf(_held / maxf(float((places[pid]["def"].get("door", {}) as Dictionary).get("hold", 0.8)), 0.01), 0.0, 1.0)))      # (item 231: "hold Use" was not understood: it fills while held)
	else:
		_prompt.text = "Taken (%s)." % ("away" if st == AWAY else "player %d" % st)
	_prompt.show()
	var hold := float((places[pid]["def"].get("door", {}) as Dictionary).get("hold", 0.8))
	if InputMap.has_action("use") and Input.is_action_pressed("use") and not Net.ui_open and (mine or st == FREE):
		if _held == 0.0 and mine:
			_tap = true
		_held += delta
		if _held >= hold and not _sent:
			_sent = true
			_tap = false
			if mine:
				request_give_up.rpc_id(1, pid)
			else:
				request_take.rpc_id(1, pid)
	else:
		if _tap and mine and not _sent:
			request_door.rpc_id(1, pid, not is_locked(pid))     # a tap at your own door: lock or open it
		_tap = false
		_held = 0.0
		_sent = false
