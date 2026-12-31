extends Node
## Elm Street Center only: a meal at Gully's (item 778; The Conversation Rule: the room answers the order).
## Walk in, order at the counter ("Order a Gully Basket", one offer in core/offers.gd's choice), and the
## counter answers: a booth is held for you, the basket comes out to its table, you sit there and eat it
## bite by bite, and what is left (the tray, the paper, the napkin where you sat, the counter's last word)
## stays as it is. Walk off and come back while the room is still standing: it is as you left it, and the
## counter says so. The tray is cleared "clear_after" seconds after you left, as a shift would.
## Everything it uses is in mods/base/diners/gullys.json.
##
## The host decides: an order is asked for (request), the host checks the asker is at the counter and
## keeps the meal in Net.shared["gullys_meal"], which every machine draws from. The record lives here
## and in Net.shared, never under the block: the block is freed when its square is (and nothing scripted
## goes into the square's cache), so what is drawn hangs under this node, made on cell_loaded and freed
## on cell_unloaded, and drawn again from the record.
##
## The booths are seats (core/seats.gd, "fixed_seats"): two places on each bench, keys
## "fixed:gullys:<booth>,<side>,<half>", while the square is shown.
##
## For the check (tools/gullys_meal.gd): meal() is the record, holder what is drawn, seat_places the
## booths. --gullys-meal-forget is its made fault: the record is cleared when the square goes;
## --gullys-meal-overbook another: a full room still promises booth 1; --gullys-meal-ownseat a third:
## the host asks the eater's body for its seat, which a guest's body does not tell it, so a guest never eats.

const Seats := preload("res://core/seats.gd")
const SHARED := "gullys_meal"
const EVERY := 0.25

var conf: Dictionary = {}
var holder: Node3D
var seat_places := {}
var cell := Vector2i(1 << 30, 0)
var cafe_xf := Transform3D()       # where Gully's stands (it never moves); known once it has been shown
var known := false
var forget := false                # the check's made fault
var overbook := false              # its second: a full room still promises booth 1 (as before run 2)
var ownseat := false               # its third: the seat read off the body (as before 2026-12-28)
var _drawn := ""
var _look := 0.0
var _cook := 0.0                   # host: seconds until the basket is out
var _bite := 0.0                   # host: seconds until the next bite
var _voice: Label3D


func _ready() -> void:
	conf = Mods.data_by_id("diners").get("gullys", {})
	forget = "--gullys-meal-forget" in OS.get_cmdline_user_args()
	overbook = "--gullys-meal-overbook" in OS.get_cmdline_user_args()
	ownseat = "--gullys-meal-ownseat" in OS.get_cmdline_user_args()
	if conf.is_empty():
		return
	add_to_group("offer_providers")
	Hooks.on("cell_loaded", _on_loaded)
	Hooks.on("cell_unloaded", _on_unloaded)


## The meal's record ({} for none): by (the orderer's peer id), booth (-1: the room was full), stage
## ("ordered", "served", "eating", "eaten", or "full": asked when every booth had someone in it), bites (left), seat (where they sat, "" before), out (they have walked off), line
## (what the counter said last), left_at (host: msec they walked off).
static func meal() -> Dictionary:
	return Net.shared.get(SHARED, {})


func _v(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


func _on_loaded(info: Dictionary) -> void:
	var main := get_tree().current_scene
	if main == null or main.get("city") == null:
		return
	var c: Dictionary = main.city.cells.get(info["cell"], {})
	if c.get("block_id") != str(conf["block"]):
		return
	var block := c.get("root") as Node3D
	var gullys := block.get_node_or_null(str(conf["cafe"])) as Node3D if block != null else null
	if gullys == null:
		return
	_drop()
	cell = info["cell"]
	cafe_xf = gullys.global_transform
	known = true
	holder = Node3D.new()
	holder.name = "GullysMeal"
	add_child(holder)
	holder.global_transform = cafe_xf
	_voice = Label3D.new()
	_voice.name = "Counter"
	_voice.position = _v(conf["voice"])
	_voice.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_voice.font_size = 30
	_voice.pixel_size = 0.004
	_voice.outline_size = 8
	_voice.modulate = Color(1.0, 0.93, 0.75)
	holder.add_child(_voice)
	var b: Dictionary = conf["bench"]
	for i in (conf["booths"] as Array).size():
		var t: Array = conf["booths"][i]
		for side in [-1, 1]:
			for half in [-1, 1]:
				var at := Vector3(float(t[0]) + float(b["x"]) * half, float(b["y"]), float(t[1]) + float(b["z"]) * side)
				seat_places["fixed:gullys:%d,%d,%d" % [i, side, half]] = cafe_xf * Transform3D(Basis(Vector3.UP, 0.0 if side > 0 else PI), at)
	add_to_group("fixed_seats")
	_drawn = ""
	_draw()


func _on_unloaded(info: Dictionary) -> void:
	if info["cell"] != cell:
		return
	_drop()
	if forget and multiplayer.is_server():
		Net.share(SHARED, {})
		print("GULLYS_MEAL --gullys-meal-forget: the meal cleared as the square went")


func _drop() -> void:
	if is_instance_valid(holder):
		holder.queue_free()
	holder = null
	_voice = null
	seat_places = {}
	cell = Vector2i(1 << 30, 0)
	if is_in_group("fixed_seats"):
		remove_from_group("fixed_seats")


# --- ordering ---

func at_counter(p: Node3D) -> bool:
	if not is_instance_valid(holder) or p == null:
		return false
	var at: Vector3 = cafe_xf * _v(conf["counter"])
	return Vector2(p.global_position.x - at.x, p.global_position.z - at.z).length() <= float(conf["order_reach"]) \
		and absf(p.global_position.y - at.y) < 2.0


func offers_for(player: Node3D) -> Array:
	if not at_counter(player):
		return []
	return [{"verb": "order", "label": "Order a %s" % str(conf["meal"]), "at": cafe_xf * _v(conf["counter"]),
		"thing": self, "do": _ask}]


func _ask() -> void:
	request.rpc_id(1)


@rpc("any_peer", "call_local", "reliable")
func request() -> void:
	if not multiplayer.is_server():
		return
	var id := Net.sender()
	var main := get_tree().current_scene
	var p := main.players.get_node_or_null(str(id)) as Node3D if main != null else null
	if p == null or bool(p.get("dead")) or not at_counter(p):
		return
	var m := meal()
	var lines: Dictionary = conf["lines"]
	if not m.is_empty() and str(m["stage"]) in ["ordered", "served", "eating"] and not bool(m.get("out", false)):
		_say(m, str(lines["busy"]) % (int(m["booth"]) + 1))      # the counter answers a second order too
		return
	var booth := _free_booth()
	if booth < 0:
		# Every booth has someone in it: the counter says so, and no booth is promised. A meal left
		# on a table stays as it is; only the counter's word changes.
		m = m.duplicate() if not m.is_empty() else {"by": id, "booth": -1, "stage": "full"}
		_say(m, str(lines["full"]))
		return
	m = {"by": id, "booth": booth, "stage": "ordered", "bites": int(conf["bites"]), "seat": "", "out": false, "left_at": 0}
	_cook = float(conf["cook"])
	_say(m, str(lines["ordered"]) % (int(m["booth"]) + 1))


## The booth nearest the counter that nobody sits at, or -1 when every booth has someone in it.
func _free_booth() -> int:
	var taken: Dictionary = Net.shared.get("seats", {})
	for i in (conf["booths"] as Array).size():
		var busy := false
		for s in taken:
			if str(s).begins_with("fixed:gullys:%d," % i):
				busy = true
		if not busy:
			return i
	return 0 if overbook else -1


func _say(m: Dictionary, line: String) -> void:
	m["line"] = line
	Net.share(SHARED, m.duplicate())


# --- the host's clock ---

func _process(delta: float) -> void:
	_look -= delta
	if _look > 0.0:
		return
	var step := EVERY - _look
	_look = EVERY
	if multiplayer.is_server():
		_host(step)
	_draw()


func _host(step: float) -> void:
	var m := meal()
	if m.is_empty() or not known or int(m.get("booth", -1)) < 0:
		return
	var lines: Dictionary = conf["lines"]
	var booth := int(m["booth"]) + 1
	var main := get_tree().current_scene
	var p := main.players.get_node_or_null(str(m["by"])) as Node3D if main != null and main.get("players") != null else null
	var middle: Vector3 = cafe_xf.origin
	var away := p == null or Vector2(p.global_position.x - middle.x, p.global_position.z - middle.z).length() > float(conf["away"])
	if away != bool(m.get("out", false)):
		m = m.duplicate()
		m["out"] = away
		if away:
			m["left_at"] = Time.get_ticks_msec()
		_say(m, str(lines["left" if away else "back"]) % booth)
		return
	if away:
		if Time.get_ticks_msec() - int(m.get("left_at", 0)) > float(conf["clear_after"]) * 1000.0:
			Net.share(SHARED, {})           # the shift has cleared the table
		return
	match str(m["stage"]):
		"ordered":
			_cook -= step
			if _cook <= 0.0:
				m = m.duplicate()
				m["stage"] = "served"
				_say(m, str(lines["served"]) % booth)
		"served", "eating":
			# Who sits where is the host's own table: a guest's seat name is on the guest's machine only.
			var seat := str(p.get("seat")) if ownseat else Seats.seat_of(int(m["by"]))
			if not seat.begins_with("fixed:gullys:%d," % int(m["booth"])):
				_bite = float(conf["bite_every"])
				return
			m = m.duplicate()
			if str(m["seat"]) != seat or str(m["stage"]) == "served":
				m["seat"] = seat
				if str(m["stage"]) == "served":
					m["stage"] = "eating"
					_bite = float(conf["bite_every"])
					_say(m, str(lines["eating"]))
					return
			_bite -= step
			if _bite > 0.0:
				if m != meal():
					Net.share(SHARED, m)
				return
			_bite = float(conf["bite_every"])
			m["bites"] = maxi(0, int(m["bites"]) - 1)
			if int(m["bites"]) == 0:
				m["stage"] = "eaten"
				_say(m, str(lines["eaten"]))
			else:
				Net.share(SHARED, m)


# --- what is drawn, on every machine ---

func _draw() -> void:
	if not is_instance_valid(holder):
		return
	var m := meal()
	var key := JSON.stringify(m)
	if key == _drawn:
		return
	_drawn = key
	for n in holder.get_children():
		if n != _voice:
			holder.remove_child(n)          # (out of the way first: the new ones keep their names)
			n.queue_free()
	_voice.text = str(m.get("line", ""))
	if m.is_empty() or int(m.get("booth", -1)) < 0:
		return
	var t: Array = conf["booths"][int(m["booth"])]
	var top := Vector3(float(t[0]), float(conf["table_y"]), float(t[1]))
	var tray := Node3D.new()
	tray.name = "Tray"
	tray.position = top
	holder.add_child(tray)
	var stage := str(m["stage"])
	# The booth's number card, from the order until the table is cleared.
	_box(tray, "Card", Vector3(0.38, 0.06, 0.0), Vector3(0.10, 0.12, 0.01), "card")
	if stage == "ordered":
		return
	_box(tray, "Board", Vector3(0, 0.01, 0), Vector3(0.46, 0.02, 0.34), "tray")
	var left := float(m["bites"]) / maxf(float(conf["bites"]), 1.0)
	if left > 0.0:
		var burger := Node3D.new()
		burger.name = "Burger"
		burger.position = Vector3(-0.09, 0.02, 0.0)
		burger.scale = Vector3(left, 1.0, left).max(Vector3(0.3, 0.3, 0.3))
		tray.add_child(burger)
		_disc(burger, "Bun", 0.016, 0.06, 0.032, "bun")
		_disc(burger, "Patty", 0.042, 0.065, 0.02, "patty")
		_disc(burger, "Top", 0.07, 0.06, 0.04, "bun")
		_box(tray, "Fries", Vector3(0.12, 0.08, -0.06), Vector3(0.07, 0.09 * left, 0.04), "fries")
	else:
		_box(tray, "Paper", Vector3(-0.06, 0.03, 0.02), Vector3(0.16, 0.02, 0.12), "paper")
	_box(tray, "FriesBox", Vector3(0.12, 0.05, -0.06), Vector3(0.09, 0.07, 0.05), "fries_box")
	_disc(tray, "Cup", 0.02, 0.04, 0.16, "cup").position = Vector3(0.14, 0.02, 0.09)
	if str(m["seat"]) != "" and seat_places.has(str(m["seat"])) and stage != "eating":
		# The napkin left where they sat.
		var napkin := _box(holder, "Napkin", Vector3.ZERO, Vector3(0.14, 0.01, 0.14), "paper")
		napkin.global_transform = (seat_places[str(m["seat"])] as Transform3D).translated(Vector3.UP * 0.01)


func _paint(role: String) -> StandardMaterial3D:
	var c: Array = conf["colours"][role]
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(float(c[0]), float(c[1]), float(c[2]))
	mat.roughness = 0.6
	return mat


func _box(parent: Node3D, name: String, at: Vector3, size: Vector3, role: String) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = _paint(role)
	var mi := MeshInstance3D.new()
	mi.name = name
	mi.mesh = mesh
	mi.position = at + Vector3.UP * size.y * 0.5
	parent.add_child(mi)
	return mi


func _disc(parent: Node3D, name: String, y: float, r: float, h: float, role: String) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = r
	mesh.bottom_radius = r
	mesh.height = h
	mesh.radial_segments = 10
	mesh.rings = 1
	mesh.material = _paint(role)
	var mi := MeshInstance3D.new()
	mi.name = name
	mi.mesh = mesh
	mi.position = Vector3(0, y + h * 0.5, 0)
	parent.add_child(mi)
	return mi
