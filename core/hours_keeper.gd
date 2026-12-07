extends Node
## The hours' keeper, step T5 of the people's day (DEVLOG Iteration 266, Part 4): shops and the pub,
## open and shut. Every machine runs it the same way from the same three things, so nothing new is
## sent (R3): the host's hour (the rule base:time_of_day), the hours file (mods/base/hours/shops.json)
## and the blocks' records.
##
## - **Which buildings.** A building with a way in ("enterable", or a scene's piece marked "walk_in")
##   whose block and id are named in the file's "places" ("*" for any) keeps that trade. Its doors are
##   its "openings" at floor level with no glass, read from the block's record, so a kept square shuts
##   the same as a built one, and nothing is stood inside a kept piece (R7): the boxes hang under this
##   node, beside the square. A block made as a scene has no openings until it carries the doorway
##   marker (core/blocks/trade.gd, the PC's to place): until then it is not shut.
## - **Shut** is a box in the doorway, solid on every machine (core/door_box.gd, the home door's code),
##   drawn as a plain shutter, and the sign over the door dark. Open, the sign is lit.
## - **Nobody is trapped and nobody is moved.** Whoever is inside the building's floor is let through
##   the box (both ways, until they are well outside), so a body inside at closing walks out.
## - **Trespass.** The host raises the event "trespass" {by} for a player inside a shut one, once a
##   second; mods/base/crimes/trespass.json makes it a crime only when somebody sees (R8: at 03:00
##   nobody does).
## - The rule base:town_hours at 0 opens every door (R9). Doors are stood within the file's "near"
##   metres of a player and taken away past "far".
##
## The file and its spans are read by core/hours.gd (T1), the one reader of everything by the hour.

const Hours := preload("res://core/hours.gd")
const DoorBox := preload("res://core/door_box.gd")
const MapBuilder := preload("res://core/map_builder.gd")

const EVERY := 0.25              # seconds between looks
const TRESPASS_EVERY := 1.0      # the host raises "trespass" this often for one player inside a shut place
const LET_OUT_PAST := 1.2        # a body let through is held so until it is this far outside the floor

var main: Node
var trades: Dictionary = {}      # trade -> {"open": [from, until], ...}
var places: Dictionary = {}      # block id -> {building id or "*" -> trade}
var near := 110.0
var far := 160.0
var doors: Dictionary = {}       # key -> {key, cell, building, trade, rect, floor, top, box, sign, at}
var shut_on_host_only := false   # tools/shop_hours.gd --shophours-break=hostonly: a guest never shuts (the check must fail)
var no_let_out := false          # tools/shop_hours.gd --shophours-break=trap: nobody inside is let through (the check must fail)
var trespass_raised := 0         # host: "trespass" events raised (for the checks)
var _look := 0.0
var _trespass_at: Dictionary = {}
var _shutter: StandardMaterial3D
var _signs: Dictionary = {}      # colour -> [lit material, dark material]
var _doorless: Dictionary = {}   # buildings that keep a trade but have no door in their record


func setup(m: Node) -> void:
	main = m
	var f := Hours.file("shops")            # (every mod's shops.json laid over base's: core/hours.gd)
	trades = f.get("trades", {})
	places = f.get("places", {})
	near = float(f.get("near", near))
	far = float(f.get("far", far))
	if f.has("shutter"):
		_shutter_look().albedo_color = Color.from_string(str(f["shutter"]), Color(0.35, 0.36, 0.38))


## The hour every machine reads: the host's (a rule, sent to every guest).
static func hour_now() -> float:
	return float(Rules.get_value("base:time_of_day", 13.0))


## Does the town keep hours? (base:town_hours; off, every door is open.)
static func keeping() -> bool:
	return Hours.keeps()


## Is this trade open at this hour, by the file? (An unknown trade is always open.)
func open_at(trade: String, hour: float) -> bool:
	var t = trades.get(trade)
	if not t is Dictionary or not (t as Dictionary).has("open"):
		return true
	return Hours.inside(t["open"], hour)


## The trade a building keeps ("" for none): its block's line in "places", its id or "*".
func trade_of(block_id: String, b: Dictionary) -> String:
	if not (b.get("enterable", false) or b.get("walk_in", false)):
		return ""
	var line = places.get(block_id)
	if not line is Dictionary:
		return ""
	return str(line.get(str(b.get("id", "")), line.get("*", "")))


## A building's doors, from its record alone (no node of the square): for each opening at floor level
## with no glass, its box in the world {at, size, yaw}. `origin` is the building's centre on the floor.
static func doors_of(b: Dictionary, origin: Vector3) -> Array:
	var out: Array = []
	var size: Array = b.get("size", [10, 4, 10])
	var s := Vector3(float(size[0]), float(size[1]), float(size[2]))
	for w in MapBuilder._walls(s):
		for o in b.get("openings", []):
			if str(o.get("wall", "south")) != w["name"] or float(o.get("sill", 0.0)) > 0.05 or o.has("glass"):
				continue
			var width := float(o.get("width", 1.4))
			var height := float(o.get("height", 2.2))
			var mid: Vector3 = w["at"] + (w["along"] as Vector3) * float(o.get("center", 0.0))
			var box := Vector3(width, height, MapBuilder.WALL) if (w["along"] as Vector3).x != 0.0 else Vector3(MapBuilder.WALL, height, width)
			out.append({"at": origin + mid + Vector3.UP * (height * 0.5), "size": box})
	return out


## Every machine: the places near a player stood or taken away, each shut or open by the hour, and
## whoever is inside let through.
func _physics_process(delta: float) -> void:
	if main == null or main.city == null or not main.in_game:
		return
	_look -= delta
	if _look > 0.0:
		return
	_look = EVERY
	var anchors: Array = []
	for p in main.players.get_children():
		anchors.append((p as Node3D).global_position)
	_stand(anchors)
	var hour := hour_now()
	var keep := keeping()
	var host := multiplayer.is_server()
	for key in doors:
		var d: Dictionary = doors[key]
		var shut := keep and not open_at(d["trade"], hour)
		if shut_on_host_only and not host:
			shut = false
		DoorBox.set_shut(d["box"], shut)
		_light_sign(d, not shut)
		for p in main.players.get_children():
			var at: Vector3 = (p as Node3D).global_position
			if _inside(d, at, 0.0) and not no_let_out:
				DoorBox.let_through(d["box"], p, true)
			elif not _inside(d, at, LET_OUT_PAST):
				DoorBox.let_through(d["box"], p, false)
	if host:
		_trespass()


## Is a point on this place's floor (its building's rectangle grown by `grow`, between floor and roof)?
func _inside(d: Dictionary, at: Vector3, grow: float) -> bool:
	return (d["rect"] as Rect2).grow(grow).has_point(Vector2(at.x, at.z)) and at.y > float(d["floor"]) - 1.0 and at.y < float(d["top"])


## The place (a door's record) a point is inside, or {}.
func place_at(at: Vector3) -> Dictionary:
	for key in doors:
		if _inside(doors[key], at, 0.0):
			return doors[key]
	return {}


## Is this place shut now, on this machine?
func is_shut(d: Dictionary) -> bool:
	return bool((d["box"] as Dictionary)["shut"])


## Host: a player inside a shut place is trespassing; the crime file says whether anybody saw.
func _trespass() -> void:
	var now := Time.get_ticks_msec() / 1000.0
	for p in main.players.get_children():
		var peer := int(p.peer_id)
		var d := place_at((p as Node3D).global_position)
		if d.is_empty() or not is_shut(d):
			continue
		if now - float(_trespass_at.get(peer, -1000.0)) < TRESPASS_EVERY:
			continue
		_trespass_at[peer] = now
		trespass_raised += 1
		Hooks.emit("trespass", {"by": peer, "place": d["building"], "trade": d["trade"]})


## The places within `near` of an anchor stood; those past `far` of every anchor taken away.
func _stand(anchors: Array) -> void:
	var cs: float = main.city.cell_size
	var reach := int(ceil(near / cs)) + 1
	var wanted: Dictionary = {}
	for a: Vector3 in anchors:
		var k0: Vector2i = main.city.cell_of(a)
		for dx in range(-reach, reach + 1):
			for dz in range(-reach, reach + 1):
				wanted[k0 + Vector2i(dx, dz)] = true
	for k: Vector2i in wanted:
		var cell = main.city.cells.get(k)
		if cell == null:
			continue
		var block_id := str(cell.get("block_id", ""))
		if not places.has(block_id):
			continue
		var bs: Array = cell["block"].get("buildings", [])
		for i in bs.size():
			var b: Dictionary = bs[i]
			var trade := trade_of(block_id, b)
			if trade == "":
				continue
			var p: Array = b.get("pos", [0, 0, 0])
			var c := Vector2(k.x * cs + float(p[0]), k.y * cs + float(p[2]))
			if _nearest(anchors, c) > near:
				continue
			var key := "%d,%d:%d" % [k.x, k.y, i]
			if doors.has(key + ":0") or _doorless.has(key):
				continue
			_make(key, k, b, trade, c)
	for key in doors.keys():
		var d: Dictionary = doors[key]
		if _nearest(anchors, d["at"]) > far:
			if d["box"] != null and is_instance_valid((d["box"] as Dictionary)["body"]):
				for n in (d["box"] as Dictionary)["excepted"]:
					DoorBox.let_through(d["box"], n, false)
				((d["box"] as Dictionary)["body"] as Node).queue_free()
			if is_instance_valid(d.get("sign")):
				(d["sign"] as Node).queue_free()
			doors.erase(key)


func _nearest(anchors: Array, c: Vector2) -> float:
	var best := INF
	for a: Vector3 in anchors:
		best = minf(best, Vector2(a.x, a.z).distance_to(c))
	return best


## One building's doors stood (open to begin with), each a record of its own.
func _make(key: String, k: Vector2i, b: Dictionary, trade: String, c: Vector2) -> void:
	var size: Array = b.get("size", [10, 4, 10])
	var floor_y: float = main.city.surface(c.x, c.y)
	var origin := Vector3(c.x, floor_y + float(b.get("pos", [0, 0, 0])[1]), c.y)
	var rect := Rect2(c.x - float(size[0]) * 0.5, c.y - float(size[2]) * 0.5, float(size[0]), float(size[2]))
	var list := doors_of(b, origin)
	if list.is_empty():
		_doorless[key] = true          # (looked at once: a block's record does not change)
		return
	for j in list.size():
		var holder := Node3D.new()
		holder.name = "Shop_%s_%d" % [key.replace(",", "_").replace(":", "_").replace("-", "m"), j]
		add_child(holder)
		holder.global_position = list[j]["at"]
		var box := DoorBox.make(holder, list[j]["size"], _shutter_look(), "Shutter")
		var sign := _make_sign(holder, list[j]["size"], trade)
		doors["%s:%d" % [key, j]] = {"key": "%s:%d" % [key, j], "cell": k, "building": str(b.get("id", "")), "trade": trade, "rect": rect,
			"floor": origin.y, "top": origin.y + float(size[1]), "box": box, "sign": sign, "at": Vector2(list[j]["at"].x, list[j]["at"].z),
			"door_at": list[j]["at"], "lit": null}


## A board over the door: lit while open, dark while shut. (A plain box until the PC draws one.)
func _make_sign(holder: Node3D, gap: Vector3, trade: String) -> MeshInstance3D:
	var sign := MeshInstance3D.new()
	sign.name = "Sign"
	var mesh := BoxMesh.new()
	var along_x := gap.x > gap.z
	mesh.size = Vector3(maxf(gap.x, 0.1) if along_x else 0.08, 0.35, 0.08 if along_x else maxf(gap.z, 0.1))
	sign.mesh = mesh
	sign.position = Vector3(0, gap.y * 0.5 + 0.35, 0)
	sign.set_meta("trade", trade)
	holder.add_child(sign)
	return sign


func _light_sign(d: Dictionary, lit: bool) -> void:
	if d["lit"] == lit or not is_instance_valid(d["sign"]):
		return
	d["lit"] = lit
	var colour := str((trades.get(d["trade"], {}) as Dictionary).get("sign", "#ffe6a0"))
	if not _signs.has(colour):
		var on := StandardMaterial3D.new()
		on.albedo_color = Color.from_string(colour, Color.WHITE)
		on.emission_enabled = true
		on.emission = on.albedo_color
		on.emission_energy_multiplier = 1.5
		var off := StandardMaterial3D.new()
		off.albedo_color = Color.from_string(colour, Color.WHITE).darkened(0.7)
		_signs[colour] = [on, off]
	(d["sign"] as MeshInstance3D).material_override = _signs[colour][0 if lit else 1]


func _shutter_look() -> StandardMaterial3D:
	if _shutter == null:
		_shutter = StandardMaterial3D.new()
		_shutter.albedo_color = Color(0.35, 0.36, 0.38)
	return _shutter
