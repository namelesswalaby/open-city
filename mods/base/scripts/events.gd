extends Node
## What comes round every week (core/events.gd; mods/base/events/README.md): the host opens and closes
## each event of the events/ folders by the game's calendar, says so to every machine, holds back the
## pieces of scenery somebody is standing in (core/blocks/event.gd), and moors, parks or puts out the
## event's "things" (visiting boats) while it is on and a player is near.
## Hooks: event_opened {event}, event_closed {event} (host).

const Events := preload("res://core/events.gd")
const EVERY := 0.5
const NEAR := 220.0              # a thing is put out when a player is this near its place...
const GONE := 420.0              # ...and put away, if it is still there, when nobody is this near
const UNSEEN := 60.0             # when the event is over: taken away once nobody is this near

var out: Dictionary = {}         # "event id:n" -> the thing put out (null: a player had it away; not again till the event comes round)
var _left := 0.0


func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	if main == null or main.get("in_game") != true or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	_left -= delta
	if _left > 0.0:
		return
	_left = EVERY
	look(main)


## The host's look at the clock (tools call it after setting the hour, not to wait for the next).
func look(main: Node) -> void:
	var day := int(Net.shared.get("day", 0))
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var all := Events.all()
	var on := {}
	for id in all:
		if Events.due(all[id], day, hour):
			on[id] = true
	var was: Dictionary = Net.shared.get(Events.KEY, {})
	var held := {}
	for piece in get_tree().get_nodes_in_group("event_pieces"):
		if piece.up != (on.has(piece.event) == piece.shown_when) and piece.occupied():
			held[piece.key] = true
	if was.get("on", {}) != on or was.get("held", {}) != held or was.is_empty():
		Net.share(Events.KEY, {"on": on, "held": held})
		for id in all:
			if on.has(id) != (was.get("on", {}) as Dictionary).has(id):
				Hooks.emit("event_opened" if on.has(id) else "event_closed", {"event": id})
	for id in all:
		var things: Array = all[id].get("things", [])
		for i in things.size():
			_thing(main, "%s:%d" % [id, i], things[i], on.has(id))


func _thing(main: Node, key: String, t: Dictionary, on: bool) -> void:
	var at := Vector3(float(t["at"][0]), 0.0, float(t["at"][1]))
	var near := INF
	for p in main.players.get_children():
		near = minf(near, Vector2(p.global_position.x - at.x, p.global_position.z - at.z).length())
	if not out.has(key):
		if on and near < NEAR and main.city.is_live(main.city.cell_of(at)):
			at.y = maxf(main.city.surface(at.x, at.z), main.city.water_at(at.x, at.z)) + float(t.get("over", 0.3))
			var data := {"id": str(t["id"]), "xform": Transform3D(Basis(Vector3.UP, deg_to_rad(float(t.get("yaw", 0.0)))), at), "transient": true}
			if t.has("color"):
				data["color"] = str(t["color"])
			out[key] = main.spawn_entity(data)
		return
	var node: Variant = out[key]
	if typeof(node) == TYPE_OBJECT and not is_instance_valid(node):
		out.erase(key)                # its square was put away with it: out again when somebody is near
		return
	var there: bool = node != null and (node as Node3D).global_position.distance_to(at) < 25.0
	if there and (int(node.get("driver_id")) != 0 or (node.get("riders") as Array).any(func(r): return int(r) != 0)):
		return                        # somebody is in it: theirs while they are
	if not there:
		out[key] = null               # taken, or sunk: the player's now, as any boat left lying about is
		if not on:
			out.erase(key)
	elif near > (GONE if on else UNSEEN):
		(node as Node).queue_free()
		out.erase(key)
