extends Node
## Any diner or bar, from data alone (item 791; The Conversation Rule: the counter answers the order).
## Gully's keeps its own keeper (mods/base/scripts/gullys_meal.gd): this one serves every other place.
##
## A place is a Node3D anywhere in the world (in practice in a block's scene, mods/base/blocks/*.tscn) that
## is in the group "diner_places" and carries the metadata "diner", the id of a file in mods/base/diners/
## that has a "menu". In a block scene:
##
##     [node name="Diner" type="Node3D" parent="." groups=["diner_places"]]
##     transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 12, 0, -4)
##     metadata/diner = "oxgate_test_diner"
##
## Everything else is the file's, in the place's own metres (-Z the way the place faces, as the node is
## turned): the counter, the menu (each dish or drink: its price, where along the counter it is asked for,
## how long it takes, how many bites or sips, and what is drawn), the seats and the table top in front of
## each, the counter's words ("gone", said as a finished eater leaves, falls back on "left"). tools/meals_place.tscn is the test place: a diner and a bar, nothing else.
##
## Walk up to the counter where a dish is asked for, Use: the price is taken from the purse (the economy's
## one gate; with money off nothing moves), a free seat is held, the counter says so and puts the ticket
## on that seat's table. It is brought out after "cook" seconds; sit at that seat and it is eaten (or drunk)
## bite by bite; what is left stays on the table. Walk off ("away" metres) and it stays until "clear_after".
## Every seat full, or the purse short: the counter says so, and nothing is promised or taken.
##
## The host decides: an order is asked for (request), the host checks the asker stands at that counter, and
## keeps every place's orders in Net.shared["meals"], which every machine draws from:
##     {place key: {"line": the counter's last word, "at": [x, z] its middle, "orders": {peer: order}}}
##     order: {"item", "seat" (index), "stage" ("ordered", "served", "eating", "eaten"), "bites" (left),
##             "sat" (the seat key sat at), "out", "left_at" (host msec)}
## A place's key is its diner id and where it stands ("oxgate_test_diner@1204,-388"), so two places of one
## chain are two places. Its seats are fixed seats (core/seats.gd): "fixed:meal:<place key>:<n>".
##
## An eaten order is cleared as its eater walks off, so a finished plate never holds its seat (Codex, row 591:
## three finished drinks closed an empty bar for ten minutes); an unfinished one waits for "clear_after".
##
## Made faults (tools/meals.gd): --meals-gullys-only serves no place but Gully's (as before item 791);
## --meals-free takes no money; --meals-keep-eaten keeps an eaten order after its eater leaves (as on cec9dc92e).

const SHARED := "meals"
const EVERY := 0.25
const GROUP := "diner_places"

var diners: Dictionary = {}       # id -> its file
var places: Dictionary = {}       # place key -> {"node", "conf", "xf", "holder", "voice", "drawn"}
var seat_places := {}             # every shown place's seats, for core/seats.gd
var gullys_only := false
var free := false
var keep_eaten := false
var _look := 0.0
var _clock: Dictionary = {}       # host: "<place>|<peer>" -> seconds until the next step (cooking, a bite)


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	gullys_only = "--meals-gullys-only" in args
	free = "--meals-free" in args
	keep_eaten = "--meals-keep-eaten" in args
	for id in Mods.data_by_id("diners"):
		var d: Dictionary = Mods.data_by_id("diners")[id]
		if d.has("menu"):
			diners[str(id)] = d
	if diners.is_empty():
		return
	add_to_group("offer_providers")
	add_to_group("fixed_seats")


## Every place's record ({} for none).
static func record() -> Dictionary:
	return Net.shared.get(SHARED, {})


static func key_of(id: String, at: Vector3) -> String:
	return "%s@%d,%d" % [id, roundi(at.x), roundi(at.z)]


func _v(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


# --- the places in the world, found by their group ---

func _find() -> void:
	var seen := {}
	if not gullys_only:
		for n in get_tree().get_nodes_in_group(GROUP):
			if not n is Node3D or not n.is_inside_tree() or n.is_queued_for_deletion():
				continue
			var id := str(n.get_meta("diner", ""))
			if not diners.has(id):
				continue
			var k := key_of(id, (n as Node3D).global_position)
			seen[k] = true
			if not places.has(k) or places[k]["node"] != n:
				_show(k, n, diners[id])
	for k in places.keys():
		if not seen.has(k):
			_hide(k)


func _show(k: String, n: Node3D, conf: Dictionary) -> void:
	_hide(k)
	var xf := n.global_transform.orthonormalized()
	var holder := Node3D.new()
	holder.name = "Meal_" + k.validate_node_name()
	add_child(holder)
	holder.global_transform = xf
	var voice := Label3D.new()
	voice.name = "Counter"
	voice.position = _v(conf["voice"])
	voice.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	voice.font_size = 30
	voice.pixel_size = 0.004
	voice.outline_size = 8
	voice.modulate = Color(1.0, 0.93, 0.75)
	holder.add_child(voice)
	places[k] = {"node": n, "conf": conf, "xf": xf, "holder": holder, "voice": voice, "drawn": "-"}
	var seats: Array = conf["seats"]
	for i in seats.size():
		var s: Dictionary = seats[i]
		seat_places["fixed:meal:%s:%d" % [k, i]] = xf * Transform3D(Basis(Vector3.UP, deg_to_rad(float(s.get("yaw", 0.0)))), _v(s["at"]))


func _hide(k: String) -> void:
	if not places.has(k):
		return
	var p: Dictionary = places[k]
	if is_instance_valid(p["holder"]):
		p["holder"].queue_free()
	places.erase(k)
	for s in seat_places.keys():
		if str(s).begins_with("fixed:meal:%s:" % k):
			seat_places.erase(s)


# --- ordering ---

## The dish asked for where `p` stands at place `k` (its index in the menu), or -1.
func _asked_at(k: String, p: Node3D) -> int:
	var pl: Dictionary = places[k]
	var conf: Dictionary = pl["conf"]
	var best := -1
	var best_d := INF
	for i in (conf["menu"] as Array).size():
		var at: Vector3 = pl["xf"] * _v(conf["menu"][i].get("at", conf["counter"]))
		var d := Vector2(p.global_position.x - at.x, p.global_position.z - at.z).length()
		if d <= float(conf["order_reach"]) and absf(p.global_position.y - at.y) < 2.0 and d < best_d:
			best = i
			best_d = d
	return best


func offers_for(player: Node3D) -> Array:
	var out: Array = []
	for k in places:
		var i := _asked_at(k, player)
		if i < 0:
			continue
		var conf: Dictionary = places[k]["conf"]
		var dish: Dictionary = conf["menu"][i]
		out.append({"verb": "order", "label": str(conf.get("ask", "Order %s (%s)")) % [str(dish["name"]), _price(dish)],
			"at": places[k]["xf"] * _v(dish.get("at", conf["counter"])), "thing": self, "do": _ask.bind(k, i)})
	return out


func _price(dish: Dictionary) -> String:
	var main := get_tree().current_scene
	var e = main.get("economy") if main != null else null
	return e.shown(int(dish["price"])) if e != null and e.has_method("shown") else "$%d" % int(dish["price"])


func _ask(k: String, i: int) -> void:
	request.rpc_id(1, k, i)


@rpc("any_peer", "call_local", "reliable")
func request(k: String, i: int) -> void:
	if not multiplayer.is_server() or not places.has(k):
		return
	var id := Net.sender()
	var main := get_tree().current_scene
	var p := main.players.get_node_or_null(str(id)) as Node3D if main != null else null
	if p == null or bool(p.get("dead")) or _asked_at(k, p) != i:
		return
	var conf: Dictionary = places[k]["conf"]
	var lines: Dictionary = conf["lines"]
	var dish: Dictionary = conf["menu"][i]
	var rec := _place(k)
	var orders: Dictionary = rec["orders"]
	var mine: Dictionary = orders.get(str(id), {})
	if not mine.is_empty() and str(mine["stage"]) in ["ordered", "served", "eating"] and not bool(mine.get("out", false)):
		_say(k, rec, str(lines["busy"]) % [str(conf["menu"][int(mine["item"])]["name"]), int(mine["seat"]) + 1])
		return
	var seat := _free_seat(k, rec, id)
	if seat < 0:
		_say(k, rec, str(lines["full"]))
		return
	var e = main.get("economy")
	if not free and e != null and not e.charge("peer %d" % id, int(dish["price"]), str(conf.get("till", "town")), str(dish["name"])):
		_say(k, rec, str(lines["short"]) % [str(dish["name"]), _price(dish)])
		return
	orders[str(id)] = {"item": i, "seat": seat, "stage": "ordered", "bites": int(dish["bites"]), "sat": "", "out": false, "left_at": 0}
	_clock["%s|%d" % [k, id]] = float(dish["cook"])
	_say(k, rec, str(lines["ordered"]) % [str(dish["name"]), seat + 1])


## A copy of a place's record, made if there is none.
func _place(k: String) -> Dictionary:
	var rec: Dictionary = (record().get(k, {}) as Dictionary).duplicate(true)
	if rec.is_empty():
		var at: Vector3 = places[k]["xf"].origin
		rec = {"line": "", "at": [at.x, at.z], "orders": {}}
	return rec


## The first seat nobody sits at and nobody else's order holds, or -1. An eaten order whose eater has gone
## holds nothing.
func _free_seat(k: String, rec: Dictionary, id: int) -> int:
	var taken: Dictionary = Net.shared.get("seats", {})
	var held := {}
	for who in rec["orders"]:
		var o: Dictionary = rec["orders"][who]
		if who != str(id) and (keep_eaten or not (str(o["stage"]) == "eaten" and bool(o.get("out", false)))):
			held[int(o["seat"])] = true
	for i in (places[k]["conf"]["seats"] as Array).size():
		if not held.has(i) and not taken.has("fixed:meal:%s:%d" % [k, i]):
			return i
	return -1


func _say(k: String, rec: Dictionary, line: String) -> void:
	rec["line"] = line
	_put(k, rec)


func _put(k: String, rec: Dictionary) -> void:
	var all := record().duplicate()
	if rec.is_empty():
		all.erase(k)
	else:
		all[k] = rec
	Net.share(SHARED, all)


# --- the host's clock ---

func _process(delta: float) -> void:
	if diners.is_empty():
		return
	_look -= delta
	if _look > 0.0:
		return
	var step := EVERY - _look
	_look = EVERY
	_find()
	if multiplayer.is_server():
		for k in record().keys():
			_host(str(k), step)
	for k in places:
		_draw(k)


func _host(k: String, step: float) -> void:
	var id := k.get_slice("@", 0)
	var conf: Dictionary = diners.get(id, {})
	if conf.is_empty():
		return
	var rec := _place(k)
	var before := JSON.stringify(rec)
	var lines: Dictionary = conf["lines"]
	var main := get_tree().current_scene
	var orders: Dictionary = rec["orders"]
	var middle := Vector2(float(rec["at"][0]), float(rec["at"][1]))
	for who in orders.keys():
		var o: Dictionary = orders[who]
		var dish: Dictionary = conf["menu"][int(o["item"])]
		var tick := "%s|%s" % [k, who]
		var p := main.players.get_node_or_null(str(who)) as Node3D if main != null and main.get("players") != null else null
		var away := p == null or Vector2(p.global_position.x, p.global_position.z).distance_to(middle) > float(conf["away"])
		if away != bool(o.get("out", false)):
			o["out"] = away
			if away:
				o["left_at"] = Time.get_ticks_msec()
			rec["line"] = str(lines["left" if away else "back"]) % (int(o["seat"]) + 1)
			if away and str(o["stage"]) == "eaten" and not keep_eaten:
				orders.erase(who)                 # finished and gone: the table is cleared, the seat free
				_clock.erase(tick)
				rec["line"] = str(lines.get("gone", lines["left"])) % (int(o["seat"]) + 1)
			continue
		if away:
			if Time.get_ticks_msec() - int(o.get("left_at", 0)) > float(conf["clear_after"]) * 1000.0:
				orders.erase(who)             # the shift has cleared the table
			continue
		match str(o["stage"]):
			"ordered":
				_clock[tick] = float(_clock.get(tick, 0.0)) - step
				if _clock[tick] <= 0.0:
					o["stage"] = "served"
					rec["line"] = str(lines["served"]) % [str(dish["name"]), int(o["seat"]) + 1]
			"served", "eating":
				var seat := str(p.get("seat"))
				if seat != "fixed:meal:%s:%d" % [k, int(o["seat"])]:
					_clock[tick] = float(dish["bite_every"])
					continue
				o["sat"] = seat
				if str(o["stage"]) == "served":
					o["stage"] = "eating"
					_clock[tick] = float(dish["bite_every"])
					rec["line"] = str(lines["eating"]) % str(dish["name"])
					continue
				_clock[tick] = float(_clock.get(tick, 0.0)) - step
				if _clock[tick] > 0.0:
					continue
				_clock[tick] = float(dish["bite_every"])
				o["bites"] = maxi(0, int(o["bites"]) - 1)
				if int(o["bites"]) == 0:
					o["stage"] = "eaten"
					rec["line"] = str(lines["eaten"]) % str(dish["name"])
	if JSON.stringify(rec) != before:
		_put(k, {} if orders.is_empty() and str(rec["line"]) == "" else rec)


# --- what is drawn, on every machine ---

func _draw(k: String) -> void:
	var pl: Dictionary = places[k]
	if not is_instance_valid(pl["holder"]):
		return
	var rec: Dictionary = record().get(k, {})
	var key := JSON.stringify(rec)
	if key == pl["drawn"]:
		return
	pl["drawn"] = key
	var holder: Node3D = pl["holder"]
	var conf: Dictionary = pl["conf"]
	for n in holder.get_children():
		if n != pl["voice"]:
			holder.remove_child(n)
			n.queue_free()
	(pl["voice"] as Label3D).text = str(rec.get("line", ""))
	var orders: Dictionary = rec.get("orders", {})
	for who in orders:
		var o: Dictionary = orders[who]
		var dish: Dictionary = conf["menu"][int(o["item"])]
		var s: Dictionary = conf["seats"][int(o["seat"])]
		var tray := Node3D.new()
		tray.name = "Seat%d" % (int(o["seat"]) + 1)
		tray.position = _v(s["table"])
		tray.rotation.y = deg_to_rad(float(s.get("yaw", 0.0)))
		holder.add_child(tray)
		_part(tray, "Ticket", {"shape": "box", "at": [0.2, 0.0, 0.1], "size": [0.08, 0.10, 0.01], "colour": conf.get("ticket", [0.97, 0.8, 0.25])}, 1.0)
		if str(o["stage"]) == "ordered":
			continue
		var left := float(o["bites"]) / maxf(float(dish["bites"]), 1.0)
		var parts: Array = dish["parts"]
		for j in parts.size():
			var part: Dictionary = parts[j]
			if bool(part.get("after", false)) and left > 0.0:
				continue
			if part.has("eaten") and left <= 0.0:
				continue
			_part(tray, str(part.get("name", "Part%d" % j)), part, left)


## One drawn part on a table: a box ("size" [x, y, z]) or a disc ("size" [radius, height]), standing on
## its "at"; "eaten": "xz" shrinks it across as it is eaten, "y" down (a drink), and it is gone at the last.
func _part(parent: Node3D, name: String, part: Dictionary, left: float) -> MeshInstance3D:
	var size: Array = part["size"]
	var c: Array = part["colour"]
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(float(c[0]), float(c[1]), float(c[2]), float(c[3]) if c.size() > 3 else 1.0)
	if c.size() > 3:
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.roughness = 0.6
	var mi := MeshInstance3D.new()
	mi.name = name
	var h: float
	if str(part.get("shape", "box")) == "disc":
		var cyl := CylinderMesh.new()
		cyl.top_radius = float(size[0])
		cyl.bottom_radius = float(size[0])
		cyl.height = float(size[1])
		cyl.radial_segments = 10
		cyl.rings = 1
		cyl.material = mat
		mi.mesh = cyl
		h = float(size[1])
	else:
		var box := BoxMesh.new()
		box.size = Vector3(float(size[0]), float(size[1]), float(size[2]))
		box.material = mat
		mi.mesh = box
		h = float(size[1])
	var sc := Vector3.ONE
	match str(part.get("eaten", "")):
		"xz":
			sc = Vector3(maxf(left, 0.3), 1.0, maxf(left, 0.3))
		"y":
			sc = Vector3(1.0, maxf(left, 0.05), 1.0)
	mi.scale = sc
	mi.position = _v(part["at"]) + Vector3.UP * h * sc.y * 0.5
	parent.add_child(mi)
	return mi
