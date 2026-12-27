extends Node
## Toys start here: the one throw (core/toss.gd) and the first toy it is proved with, skipping stones.
## Everything about them is in mods/base/toys/*.json.
##
## At a shore with nothing in hand the use key offers a stone (core/offers.gd). Flat shale is offered
## instead at the places the data names. With one in hand and nothing else offered, the use key puts it
## down at the feet; a drawn weapon, a car, a fall or death lets go of it too. A thrown or dropped stone lies where it lands and can be picked up
## again; at most "max_loose" of a player's lie about, the oldest goes first. They are "transient":
## put away with the block they are in, not kept.

const Toss := preload("res://core/toss.gd")
const Look := preload("res://core/look.gd")

var conf: Dictionary = {}
var toss: Node
var loose: Dictionary = {}           # host: peer -> the stones they threw that still lie, oldest first
var _hands: Dictionary = {}          # peer -> [the stone drawn in their hand, the toy]
var _stood: Dictionary = {}          # host: peer -> where they last were on foot with it


func _ready() -> void:
	process_priority = 100      # (after the player has put the camera where it goes)
	for d: Dictionary in Mods.data_by_id("toys").values():
		var toys_so_far: Dictionary = conf.get("toys", {})      # (a file of another toy adds its toys and places to these)
		var places_so_far: Array = conf.get("places", [])
		conf.merge(d, true)
		conf["toys"] = toys_so_far.merged(d.get("toys", {}), true)
		conf["places"] = places_so_far + d.get("places", [])
	if (conf.get("toys", {}) as Dictionary).is_empty():
		return
	toss = Toss.new()
	toss.name = "Toss"
	toss.toys = conf["toys"]
	toss.dir = Mods.dir_of("base")
	add_child(toss)
	toss.thrown.connect(_thrown)
	add_to_group("offer_providers")
	Hooks.on("player_left", func(info): toss.give(int(info["id"]), ""))


## Which toy of ours a thing on the ground is, or "".
func _toy_of(e: Node) -> String:
	return str(Mods.defs.get(str(e.get("def_id")), {}).get("toy", "")) if e != null else ""


## The toy a shore gives at p: a named place's own, else the default.
func kind_at(p: Vector3) -> String:
	for place: Dictionary in conf["places"]:
		if Vector2(p.x - float(place["at"][0]), p.z - float(place["at"][1])).length() <= float(place["radius"]):
			return str(place["stone"])
	return str(conf["default"])


## Is there water to throw into within a few steps, not far below the feet?
func at_shore(p: Vector3) -> bool:
	var here: float = toss.surface(p)
	if here > p.y + 0.6:
		return false                      # (in over one's knees: no stone to be had)
	for i in 8:
		for step in [1.0, float(conf["shore_reach"])]:
			var q := p + Vector3(sin(i * PI / 4.0), 0.0, cos(i * PI / 4.0)) * float(step)
			var top: float = toss.surface(q)
			if top > -INF and p.y - top > -0.6 and p.y - top < float(conf["shore_drop"]):
				return true
	return false


func offers_for(player: Node3D) -> Array:
	var main := get_tree().current_scene
	if main == null or main.get("entities") == null:
		return []
	if toss.holding(player.peer_id) != "":
		# (counted very far and not faced: it wins only when there is nothing else at all)
		return [{"verb": "stone", "label": "Put the stone down", "at": player.global_position, "d": 1000.0, "faced": false,
			"thing": self, "do": request_drop.rpc_id.bind(1)}]
	if player.weapon != "" or player.held != null:
		return []
	var pos := player.global_position
	var near: Node3D = null
	var best := float(conf["pick_reach"])
	for e in main.entities.get_children():
		if _toy_of(e) != "" and e.holder == 0 and pos.distance_to(e.global_position) < best:
			near = e
			best = pos.distance_to(e.global_position)
	if near != null:
		return [{"verb": "stone", "label": toss.toys[_toy_of(near)]["loose"], "at": near.global_position, "d": best,
			"thing": near, "do": _ask.bind(str(near.name))}]
	if not at_shore(pos):
		return []
	# (not faced and counted far: a car, a seat or somebody to talk to wins over a stone)
	return [{"verb": "stone", "label": toss.toys[kind_at(pos)]["offer"], "at": pos, "d": 3.0, "faced": false,
		"thing": self, "do": _ask.bind("")}]


func _ask(named: String) -> void:
	request_pick.rpc_id(1, named)


@rpc("any_peer", "call_local", "reliable")
func request_pick(named: String) -> void:
	if not multiplayer.is_server():
		return
	var main := get_tree().current_scene
	var id: int = Net.sender()
	var p := main.players.get_node_or_null(str(id)) as Node3D
	if p == null or _cannot_hold(p) or toss.holding(id) != "":
		return
	if named != "":
		var e: Node = Net.child_named(main.entities, named)
		if e == null or e.is_queued_for_deletion() or _toy_of(e) == "" or e.holder != 0 or toss.flying.has(named) \
				or p.global_position.distance_to(e.global_position) > float(conf["pick_reach"]) + 1.5:
			return
		toss.give(id, _toy_of(e))
		e.queue_free()
	elif at_shore(p.global_position):
		toss.give(id, kind_at(p.global_position))


## Can this player have a stone in hand just now? (Not with a weapon drawn, in a car, down or dead.)
func _cannot_hold(p: Node3D) -> bool:
	return p.weapon != "" or p.in_car or p.dead or p.downed_now() or p.stance == "bail"


@rpc("any_peer", "call_local", "reliable")
func request_drop() -> void:
	if not multiplayer.is_server():
		return
	var main := get_tree().current_scene
	var id: int = Net.sender()
	var p := main.players.get_node_or_null(str(id)) as Node3D
	if p != null and toss.holding(id) != "":
		_let_go(id, p.global_position - p.global_basis.z * 0.5)


## Host: the stone leaves the hand unthrown and lies at `feet`.
func _let_go(id: int, feet: Vector3) -> void:
	var toy: Dictionary = toss.toys.get(toss.holding(id), {})
	toss.give(id, "")
	if toy.is_empty():
		return
	var stone: Node3D = get_tree().current_scene.spawn_entity({"id": toy["prop"], "xform": Transform3D(Basis(), feet + Vector3.UP * 0.15), "transient": true})
	if stone != null:
		_thrown(stone, id)


func _physics_process(_delta: float) -> void:
	if toss == null or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	var main := get_tree().current_scene
	if main == null or main.get("players") == null:
		return
	for id: int in (Net.shared.get("toss", {}) as Dictionary).keys():
		var p := main.players.get_node_or_null(str(id)) as Node3D
		if p == null:
			continue
		if _cannot_hold(p):
			_let_go(id, _stood.get(id, p.global_position))      # (in a car: where they stood, not inside it)
		else:
			_stood[id] = p.global_position


## Host: one more lies about.
func _thrown(stone: Node3D, by: int) -> void:
	var list: Array = (loose.get(by, []) as Array).filter(func(s): return is_instance_valid(s) and not s.is_queued_for_deletion())
	list.append(stone)
	while list.size() > int(conf["max_loose"]):
		(list.pop_front() as Node).queue_free()
	loose[by] = list


func clear_loose() -> void:
	for list: Array in loose.values():
		for s in list:
			if is_instance_valid(s):
				s.queue_free()
	loose.clear()


## The stone drawn in this player's hand on this machine, or null.
func drawn(peer: int) -> Node3D:
	return _hands[peer][0] if _hands.has(peer) and is_instance_valid(_hands[peer][0]) else null


## Every machine: the stone seen in the hand of whoever holds one. Its own player in first person
## sees it before the eye (the body is not drawn then), everybody else in the body's hand.
func _process(_delta: float) -> void:
	var main := get_tree().current_scene
	if toss == null or main == null or main.get("players") == null:
		return
	var held: Dictionary = Net.shared.get("toss", {})
	for id in _hands.keys():
		if not is_instance_valid(_hands[id][0]) or str(held.get(id, "")) != _hands[id][1]:
			if is_instance_valid(_hands[id][0]):
				_hands[id][0].queue_free()
			_hands.erase(id)
	for id in held:
		var p := main.players.get_node_or_null(str(id)) as Node3D
		if p == null or _hands.has(id) or not toss.toys.has(held[id]):
			continue
		var def: Dictionary = Mods.defs.get(str(toss.toys[held[id]]["prop"]), {})
		var model: Node3D = Mods.model(str(def.get("mod_dir", "")).path_join(str(def.get("model", ""))))
		if model == null:
			continue
		Look.convert(model, {}, true)
		p.add_child(model)
		_hands[id] = [model, str(held[id])]
	for id in _hands:
		var p := main.players.get_node_or_null(str(id)) as Node3D
		if p == null:
			continue
		var eye: bool = id == multiplayer.get_unique_id() and p.first_person and p.cam != null
		var on: Node3D = p.cam if eye else p
		var model: Node3D = _hands[id][0]
		if model.get_parent() != on:
			model.reparent(on, false)
		model.position = _v(conf["hand_eye" if eye else "hand"])
		model.visible = not p.in_car


static func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])
