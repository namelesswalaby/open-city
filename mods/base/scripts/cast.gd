extends Node
## Named people with a week of their own, from data: mods/base/cast/ (its README says how a file is
## written). The host puts each of them where their routine has them at this hour of this day, when a
## player is near enough to meet them; when the hour changes they walk there, or, too far to walk, are
## gone once nobody is looking and are met at the next place. They are ordinary people (core/npc.gd):
## they can be talked to (talk lines with the role "cast:<id>"), frightened, hurt and killed, and
## somebody killed does not come back. A file's "crowds" are people with no name, there for an event.
## None at all while the rule base:pedestrians is 0.

const People := preload("res://core/people.gd")
const Events := preload("res://core/events.gd")
const EVERY := 0.5
const NEAR := 130.0              # metres from a player at which somebody is put out...
const GONE := 190.0              # ...and taken away
const CLOSE := 45.0              # nobody appears in sight nearer than this
const WALKS := 160.0             # a next place no further than this is walked to

var out: Dictionary = {}         # key -> {"body", "n" (the entry of the routine they are at), "since"}
var _left := 0.0
var _day := -1
static var fault := ""           # tools/nw_festival.gd --break=home: everybody keeps to the first entry of their routine


func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	if main == null or main.get("in_game") != true or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	_left -= delta
	if _left <= 0.0:
		_left = EVERY
		look(main)


## What somebody's routine has them doing now: [its number, the entry], or [-1, {}] (at home).
static func now_at(routine: Array, day: int, hour: float) -> Array:
	for i in routine.size():
		var e: Dictionary = routine[i]
		if (not e.has("hours") or People.in_hours(e["hours"], hour)) and Events.holds(e, day):
			return [i, e]
	return [-1, {}]


func look(main: Node) -> void:
	var day := int(Net.shared.get("day", 0))
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	var wanted := {}
	if float(Rules.get_value("base:pedestrians", 1.0)) > 0.0:
		for who in People.named:
			var at := now_at(People.named[who].get("routine", []), day, hour)
			if fault == "home" and at[0] >= 0:
				at = [0, People.named[who]["routine"][0]]
			if at[0] >= 0 and _alive(who):
				wanted["who:%d" % who] = [who, at[0], at[1], "cast:" + str(People.named[who]["id"]), People.named[who]]
		for file in Mods.data("cast"):
			var crowds: Dictionary = Mods.data("cast")[file].get("crowds", {})
			for c in crowds:
				if now_at([crowds[c]], day, hour)[0] < 0:
					continue
				var places: Array = crowds[c].get("places", [])
				for i in places.size():
					var who := 800_000_000 + absi(hash("%s:%s:%d" % [file, c, i])) % 90_000_000
					if _alive(who):
						wanted["%s:%s:%d" % [file, c, i]] = [who, 0, places[i], str(crowds[c].get("role", "person")), {}]
	for key in out.keys():
		_keep(main, key, wanted.get(key, []))
	for key in wanted:
		if not out.has(key):
			_put_out(main, key, wanted[key])


func _alive(who: int) -> bool:
	var people: Node = Hooks.get_node_or_null("base_people")
	return people == null or people.alive(who)


## Somebody who is out: still wanted there, walking on to the next place, or taken away.
func _keep(main: Node, key: String, want: Array) -> void:
	var rec: Dictionary = out[key]
	var body: Variant = rec["body"]
	if body == null or not is_instance_valid(body) or bool(body.get("dead")):
		out.erase(key)               # (the dead are the street's: they lie where they fell, and are remembered)
		return
	var at: Vector3 = body.global_position
	if _nearest(main, at) > GONE:
		_away(key, body)
		return
	if want.is_empty() or int(want[1]) != int(rec["n"]):
		if not want.is_empty() and _send(main, body, want[2]):
			rec["n"] = want[1]
			_say_what(body, want[2])
		elif not _seen(main, at):
			_away(key, body)
		return
	if bool(body.get("one_way")) and bool(body.get("arrived")):      # there: at it now
		body.set("one_way", false)
		body.set("arrived", false)
		body.set("path", _points(main, want[2]))
		body.set("path_i", 0)


func _away(key: String, body: Node) -> void:
	body.remove_from_group("npcs")
	body.queue_free()
	out.erase(key)


func _put_out(main: Node, key: String, want: Array) -> void:
	var e: Dictionary = want[2]
	var spot := _flat(e)
	if _nearest(main, spot) > NEAR or not main.city.is_live(main.city.cell_of(spot)):
		return
	var points := _points(main, e)
	var at: Vector3 = points[0]
	if _nearest(main, at) < CLOSE and _seen(main, at):
		return
	var xf := Transform3D(Basis(), at + Vector3.UP * 0.05)
	var face := Vector3(sin(deg_to_rad(float(e.get("face", 0.0)))), 0.0, cos(deg_to_rad(float(e.get("face", 0.0)))))
	if points.size() > 1:
		face = ((points[1] - at) * Vector3(1, 0, 1)).normalized()
	xf = xf.looking_at(xf.origin + face, Vector3.UP, true)
	var data := {"id": str(want[4].get("npc", "base:pedestrian")), "xform": xf, "path": points, "transient": true, "armed": false}
	var people: Node = Hooks.get_node_or_null("base_people")
	if people != null:
		data.merge(people.spawn_data(int(want[0]), at))
	data["pick"] = int(want[0])
	data.erase("manner")
	for quality in ["nerve", "temper", "colors"]:
		if want[4].has(quality):
			data[quality] = want[4][quality]
	var body: Node = main.spawn_entity(data)
	if body == null:
		return
	body.set_meta("role", str(want[3]))
	body.set_meta("cast", key)
	_say_what(body, e)
	out[key] = {"body": body, "n": want[1]}


func _say_what(body: Node, e: Dictionary) -> void:
	if e.has("doing"):
		body.set_meta("doing", str(e["doing"]))
	else:
		body.remove_meta("doing")


## On foot to the next place, if it is near and there is a way.
func _send(main: Node, body: Node3D, e: Dictionary) -> bool:
	var to: Vector3 = _points(main, e)[0]
	if body.global_position.distance_to(to) > WALKS or not main.city.is_live(main.city.cell_of(to)):
		return false
	var route: PackedVector3Array = main.find_path(body.global_position, to)
	if route.size() < 2 or Vector2(route[-1].x - to.x, route[-1].z - to.z).length() > 4.0:
		return false
	var way: Array = Array(route)
	way.append(to)
	body.set("path", way)
	body.set("path_i", 1)
	body.set("one_way", true)
	body.set("arrived", false)
	return true


func _flat(e: Dictionary) -> Vector3:
	var p: Array = e["at"][0]
	return Vector3(float(p[0]), 0.0, float(p[1]))


## The entry's points, each on the floor there: a deck or a porch as well as the land. "under" is how
## far over the land the look down starts (below a roof).
func _points(main: Node, e: Dictionary) -> Array:
	var made: Array = []
	for p: Array in e["at"]:
		var at := Vector3(float(p[0]), 0.0, float(p[1]))
		var land: float = maxf(main.city.surface(at.x, at.z), main.city.water_at(at.x, at.z))
		var q := PhysicsRayQueryParameters3D.create(Vector3(at.x, land + float(e.get("under", 2.2)), at.z), Vector3(at.x, land - 1.0, at.z), 1)
		var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
		at.y = (hit["position"].y if hit.has("position") else land) + 0.9
		made.append(at)
	return made


func _nearest(main: Node, at: Vector3) -> float:
	var best := INF
	for p in main.players.get_children():
		best = minf(best, Vector2(p.global_position.x - at.x, p.global_position.z - at.z).length())
	return best


func _seen(main: Node, at: Vector3) -> bool:
	var ambient: Node = Hooks.get_node_or_null("base_ambient")
	return ambient != null and ambient._in_view(main, at) < INF
