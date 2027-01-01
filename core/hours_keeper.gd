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
## - **A keeper** (T8b): while a shop is open and stood near a player, the host puts one town person
##   (the file's "keeper": "npc", stood "back" metres off the wall across from the door) behind the
##   counter: an ordinary spawned person, so every guest sees them and they are a witness like any
##   other. When the shop shuts they are gone. One a shop; one killed or run off is not replaced
##   until the shop has shut and opened again.
## - **Breaking in** (T8b): the shutter is a lock (core/shop_lock.gd). On the host a shot or a hard
##   hit (the file's "lock": "least" harm or more a hit, "health" in all) or a car at "rammed" m/s
##   breaks it: the door is no longer solid on any machine (the broken doors are shared, Net.shared
##   "hours_broken", the one thing this sends), the shutter is not drawn, and the bell rings for
##   "bell" seconds: the host raises "break_in" {by, place, trade, at} at once and every 2 s while it
##   rings, and mods/base/crimes/break_in.json makes it a crime only when somebody is within hearing
##   of the bell (a person, an officer, a cruiser: police.gd, "heard"). Every machine rings it too,
##   from the shared list: the lock's "sound" (sounds/shop_bell.wav, a swappable file) over and over
##   at the door for "bell" seconds. The lock is whole again when the shop next opens.
## - The rule base:town_hours at 0 opens every door (R9). Doors are stood within the file's "near"
##   metres of a player and taken away past "far".
##
## The file and its spans are read by core/hours.gd (T1), the one reader of everything by the hour.

const Hours := preload("res://core/hours.gd")
const DoorBox := preload("res://core/door_box.gd")
const ShopLock := preload("res://core/shop_lock.gd")
const BROKEN := "hours_broken"   # Net.shared: door key -> trade, the locks broken and not yet mended
const RING_EVERY := 2.0          # the host raises "break_in" this often while a bell rings
const MapBuilder := preload("res://core/map_builder.gd")

const EVERY := 0.25              # seconds between looks
const TRESPASS_EVERY := 1.0      # the host raises "trespass" this often for one player inside a shut place
const LET_OUT_PAST := 1.2        # a body let through is held so until it is this far outside the floor

var main: Node
var staffed_cells: Dictionary = {}
var staffed: Dictionary = {}     # building key -> named shop and its scene placement
var trades: Dictionary = {}      # trade -> {"open": [from, until], ...}
var places: Dictionary = {}      # block id -> {building id or "*" -> trade}
var near := 110.0
var far := 160.0
var doors: Dictionary = {}       # key -> {key, cell, building, trade, rect, floor, top, box, sign, at}
var shut_on_host_only := false   # tools/shop_hours.gd --shophours-break=hostonly: a guest never shuts (the check must fail)
var no_let_out := false          # tools/shop_hours.gd --shophours-break=trap: nobody inside is let through (the check must fail)
var trespass_raised := 0         # host: "trespass" events raised (for the checks)
var keeper_def: Dictionary = {}  # the file's "keeper": {"npc", "back"} (none: no keepers)
var lock_def: Dictionary = {"health": 50.0, "least": 20.0, "rammed": 5.0, "bell": 60.0}
var keepers: Dictionary = {}     # host: building key -> the keeper's node (a freed one is not replaced till shut)
var always_keeper := false       # tools/hours.gd --hours=keeper --hours-keeper-always: the keeper stays at night (the check must fail)
var stats := {"keepers_in": 0, "keepers_out": 0, "break_ins": 0, "bells": 0}
var _harm: Dictionary = {}       # host: door key -> the lock's harm so far
var _bells: Dictionary = {}      # host: door key -> {until, by, at, building, trade, next}
var _ringing: Dictionary = {}    # every machine: door key -> {until, player}: the bell heard here
var _rung: Dictionary = {}       # every machine: door keys whose bell has rung for this break (till it is mended)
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
	if not Net.shared_changed.is_connected(_on_shared):
		Net.shared_changed.connect(_on_shared)
	keeper_def = f.get("keeper", {})
	if f.get("lock") is Dictionary:
		lock_def.merge(f["lock"], true)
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
	var broken: Dictionary = Net.shared.get(BROKEN, {})
	for key in doors:
		var d: Dictionary = doors[key]
		var shut := keep and not open_at(d["trade"], hour)
		if shut_on_host_only and not host:
			shut = false
		d["closed"] = shut
		DoorBox.set_shut(d["box"], shut and not broken.has(key))
		_light_sign(d, not shut)
		for p in main.players.get_children():
			var at: Vector3 = (p as Node3D).global_position
			if _inside(d, at, 0.0) and not no_let_out:
				DoorBox.let_through(d["box"], p, true)
			elif not _inside(d, at, LET_OUT_PAST):
				DoorBox.let_through(d["box"], p, false)
	if host:
		_keepers()             # (first: a keeper is gone before the trespass is looked at, so the closing tick's keeper never sees a shopper at closing)
		_trespass()
		_mend(broken, hour, keep)
		_ring()


## Is a point on this place's floor (its building's rectangle grown by `grow`, between floor and roof)?
func _inside(d: Dictionary, at: Vector3, grow: float) -> bool:
	return (d["rect"] as Rect2).grow(grow).has_point(Vector2(at.x, at.z)) and at.y > float(d["floor"]) - 1.0 and at.y < float(d["top"])


## The place (a door's record) a point is inside, or {}.
func place_at(at: Vector3) -> Dictionary:
	for key in doors:
		if _inside(doors[key], at, 0.0):
			return doors[key]
	return {}


## Cover from the rain (the weather's WS5; Iteration 287, Part 8): the doorway of the open place
## nearest `at` within `within` metres on the flat, as a point on its floor in the opening, or null.
## Only doors stood near a player are known (`near`), which is where anybody's walking is watched.
func cover_near(at: Vector3, within: float):
	var best = null
	var best_d := within
	for key in doors:
		var d: Dictionary = doors[key]
		if is_shut(d) and not is_broken(key):
			continue
		var door: Vector3 = d["door_at"]
		var dist := Vector2(door.x - at.x, door.z - at.z).length()
		if dist < best_d:
			best_d = dist
			best = Vector3(door.x, float(d["floor"]), door.z)
	return best


## Is this place shut now, on this machine? (Shut by the hour, its lock broken or not.)
func is_shut(d: Dictionary) -> bool:
	return bool(d.get("closed", (d["box"] as Dictionary)["shut"]))


## Is this door's lock broken (on this machine, from what the host shared)?
func is_broken(key: String) -> bool:
	return (Net.shared.get(BROKEN, {}) as Dictionary).has(key)


## The building's key ("cx,cz:i") of a door's key ("cx,cz:i:j").
static func building_key(key: String) -> String:
	return key.substr(0, key.rfind(":"))


## Host: a keeper behind the counter of every open shop stood near a player; gone when it shuts.
func _keepers() -> void:
	var npc := str(keeper_def.get("npc", ""))
	var open_now: Dictionary = {}       # building key -> its first door's record
	for key in doors:
		var d: Dictionary = doors[key]
		if (not bool(d.get("closed", false)) or always_keeper) and not open_now.has(building_key(key)):
			open_now[building_key(key)] = d
	for bk in keepers.keys():
		if not open_now.has(bk):
			var n = keepers[bk]
			if is_instance_valid(n) and not bool(n.get("dead")):
				(n as Node).remove_from_group("npcs")      # (no longer a witness this frame: queue_free waits for its end)
				(n as Node).queue_free()
				stats["keepers_out"] += 1
			keepers.erase(bk)
	if npc == "" or not Mods.defs.has(npc):
		return
	var bakers: Node = Hooks.get_node_or_null("base_bakers")
	for bk in open_now:
		if keepers.has(bk):
			continue
		var d: Dictionary = open_now[bk]
		var shop: Dictionary = staffed.get(bk, {})
		if not shop.is_empty() and not main.city.is_loaded(d["cell"]):
			continue
		var at: Vector3 = shop["post"] if not shop.is_empty() else behind_counter(d)
		var baker: bool = bakers != null and bakers.serves(d)
		if baker:
			if not bakers.on_shift(bk):
				continue
			at = bakers.post(d)
		var face := Vector3(d["door_at"].x, at.y, d["door_at"].z)
		if not shop.is_empty():
			face = shop["face"]
		var xf := Transform3D(Basis(), at)
		if face.distance_to(at) > 0.1:
			xf = xf.looking_at(face, Vector3.UP, true)
		var spawn := {"id": npc, "xform": xf, "path": [at], "transient": true, "armed": false}
		if not shop.is_empty():
			spawn.merge({"pick": shop["pick"], "sits": 0.0, "shopkeeper": shop["row"]})
		var n: Node = main.spawn_entity(spawn)
		keepers[bk] = n
		if n != null:
			n.set_meta("keeper", bk)
			n.set_meta("role", "keeper")
			if baker:
				bakers.staff(n, d)
			stats["keepers_in"] += 1


## Where a place's keeper stands: across the floor from its door, "back" metres off the far wall.
func behind_counter(d: Dictionary) -> Vector3:
	var r: Rect2 = d["rect"]
	var c := r.get_center()
	var door := Vector2(d["door_at"].x, d["door_at"].z)
	var dir := (c - door).normalized() if c.distance_to(door) > 0.01 else Vector2(0, 1)
	var half := absf(dir.x) * r.size.x * 0.5 + absf(dir.y) * r.size.y * 0.5
	var back := float(keeper_def.get("back", 1.2))
	var p := c + dir * maxf(half - back, 0.0)
	# (a door off the middle of its wall makes "dir" slant, and "half" along a slant reaches the far wall
	# for the whole slant while "p" is only part way across: it stood 0.3 m off the wall in a wall's
	# thickness, and pushed at it for good; kerbstep_plot, item 550). Keep "back" off every wall.
	if r.size.x > back * 2.0 and r.size.y > back * 2.0:
		p = Vector2(clampf(p.x, r.position.x + back, r.end.x - back), clampf(p.y, r.position.y + back, r.end.y - back))
	return Vector3(p.x, float(d["floor"]) + 0.95, p.y)


## Host: a lock hit (core/shop_lock.gd). Harm under "least" a hit does nothing; "health" in all breaks it.
func lock_hit(key: String, amount: float, by: int) -> void:
	var d: Dictionary = doors.get(key, {})
	if d.is_empty() or not bool(d.get("closed", false)) or is_broken(key) or amount < float(lock_def["least"]):
		return
	_harm[key] = float(_harm.get(key, 0.0)) + amount
	if float(_harm[key]) >= float(lock_def["health"]):
		break_lock(key, by)


## Host: a car into a shut shutter: at "rammed" m/s or faster it breaks and the car goes through.
func lock_rammed(key: String, way: Vector3, by: int) -> bool:
	var d: Dictionary = doors.get(key, {})
	if d.is_empty() or not bool(d.get("closed", false)) or is_broken(key) or way.length() < float(lock_def["rammed"]):
		return false
	break_lock(key, by)
	return true


## Host: the lock broken: the door open on every machine, the bell rung.
func break_lock(key: String, by: int) -> void:
	var d: Dictionary = doors.get(key, {})
	if d.is_empty() or not multiplayer.is_server():
		return
	var broken: Dictionary = (Net.shared.get(BROKEN, {}) as Dictionary).duplicate()
	broken[key] = d["trade"]
	Net.share(BROKEN, broken)
	DoorBox.set_shut(d["box"], false)
	_harm.erase(key)
	stats["break_ins"] += 1
	_bells[key] = {"until": _now() + float(lock_def["bell"]), "by": by, "at": d["door_at"], "building": d["building"], "trade": d["trade"], "next": 0.0}
	Hooks.emit("bell_rung", {"at": d["door_at"], "place": d["building"], "seconds": float(lock_def["bell"])})


## Host: every ringing bell raises "break_in" now and then (the crime file's cooldown keeps it to one).
func _ring() -> void:
	var now := _now()
	for key in _bells.keys():
		var b: Dictionary = _bells[key]
		if now > float(b["until"]):
			_bells.erase(key)
			continue
		if now >= float(b["next"]):
			b["next"] = now + RING_EVERY
			stats["bells"] += 1
			Hooks.emit("break_in", {"by": int(b["by"]), "place": b["building"], "trade": b["trade"], "at": b["at"]})


## Host: a broken lock is whole again once its shop is open (or the town keeps no hours).
func _mend(broken: Dictionary, hour: float, keep: bool) -> void:
	var left := broken.duplicate()
	for key in broken:
		if not keep or open_at(str(broken[key]), hour):
			left.erase(key)
			_bells.erase(key)
	if left.size() != broken.size():
		Net.share(BROKEN, left)


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


## Every machine: a lock newly broken (the host's shared list) rings its bell here for "bell"
## seconds, the lock's "sound" played over and over at the door; a mended one is quiet.
func _on_shared(k: String, value) -> void:
	if k != BROKEN or not value is Dictionary:
		return
	for key in value:
		if not _rung.has(key):
			_start_bell(str(key))
	for key in _rung.keys():
		if not (value as Dictionary).has(key):
			_rung.erase(key)
			_stop_bell(key)


## Is this door's bell ringing on this machine?
func bell_ringing(key: String) -> bool:
	return _ringing.has(key)


func _start_bell(key: String) -> void:
	_rung[key] = true
	var ring := {"until": _now() + float(lock_def["bell"]), "player": null}
	_ringing[key] = ring
	var d: Dictionary = doors.get(key, {})
	if d.is_empty() or DisplayServer.get_name() == "headless" or not is_instance_valid((d["box"] as Dictionary)["body"]):
		return
	var stream: AudioStream = Mods.sound(Mods.dir_of("base").path_join(str(lock_def.get("sound", "sounds/shop_bell.wav"))))   # (read from the file: swap it for a recording)
	if stream == null:
		return
	var s := AudioStreamPlayer3D.new()
	s.name = "Bell"
	s.stream = stream
	s.bus = "Ambience"  # (a shop's bell is the world's own sound: the menu's "Ambience"; never Master, which no slider but the first turns down)
	((d["box"] as Dictionary)["body"] as Node3D).get_parent().add_child(s)
	s.finished.connect(func():
		if _ringing.has(key) and is_instance_valid(s):
			s.play())
	s.play()
	ring["player"] = s


func _stop_bell(key: String) -> void:
	var ring: Dictionary = _ringing.get(key, {})
	_ringing.erase(key)
	if is_instance_valid(ring.get("player")):
		(ring["player"] as Node).queue_free()


func _process(_delta: float) -> void:
	var now := _now()
	for key in _ringing.keys():
		if now > float(_ringing[key]["until"]):
			_stop_bell(key)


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
		if not places.has(block_id) and not staffed_cells.has(k):
			continue
		var bs: Array = cell["block"].get("buildings", [])
		for i in bs.size():
			var b: Dictionary = bs[i]
			var key := "%d,%d:%d" % [k.x, k.y, i]
			var trade := str(staffed[key]["trade"]) if staffed.has(key) else trade_of(block_id, b)
			if trade == "":
				continue
			var p: Array = b.get("pos", [0, 0, 0])
			var c := Vector2(k.x * cs + float(p[0]), k.y * cs + float(p[2]))
			if _nearest(anchors, c) > near:
				continue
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
			elif staffed.has(building_key(key)) and is_instance_valid(d["box"]["body"]):
				(d["box"]["body"] as Node).get_parent().queue_free()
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
	var list := [staffed[key]["door"]] if staffed.has(key) else doors_of(b, origin)
	if list.is_empty():
		_doorless[key] = true          # (looked at once: a block's record does not change)
		return
	for j in list.size():
		var holder := Node3D.new()
		holder.name = "Shop_%s_%d" % [key.replace(",", "_").replace(":", "_").replace("-", "m"), j]
		add_child(holder)
		holder.global_position = list[j]["at"]
		holder.rotation.y = float(list[j].get("yaw", 0.0))
		var box := DoorBox.make(holder, list[j]["size"], _shutter_look(), "Shutter", ShopLock)
		(box["body"] as Node).set("keeper", self)
		(box["body"] as Node).set("key", "%s:%d" % [key, j])
		var sign: MeshInstance3D = _make_sign(holder, list[j]["size"], trade) if not staffed.has(key) else null
		doors["%s:%d" % [key, j]] = {"key": "%s:%d" % [key, j], "cell": k, "building": str(b.get("id", "")), "trade": trade, "rect": rect,
			"floor": origin.y, "top": origin.y + float(size[1]), "box": box, "sign": sign, "at": Vector2(list[j]["at"].x, list[j]["at"].z),
			"door_at": list[j]["at"], "lit": null}


## A place stood by hand, not found on the map (item 793: a test place, or a mod's script): `b` a building
## record as a block's ("size", "pos", floor-level "openings"), its middle at `centre` on the ground, keeping
## `trade` (a key of the file's "trades"). Shut and opened by the hour like any other, and taken away when no
## player is within "far" of it. `key` must be the same on every machine. Its doors' keys.
func place(key: String, b: Dictionary, trade: String, centre: Vector2) -> Array:
	if not doors.has(key + ":0"):
		_make(key, Vector2i.ZERO, b, trade, centre)
	return doors.keys().filter(func(k: String) -> bool: return building_key(k) == key)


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
