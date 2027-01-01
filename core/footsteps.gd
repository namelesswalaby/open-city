extends RefCounted
## Footsteps (pool P91): a step for each surface a body walks, runs or lands on. Every player
## body has one of these (core/player.gd, `feet`), ticked on every machine from the body's own
## motion: the host, the guest that moves it and every other machine each hear the same steps
## from the position they already share, so nothing is sent.
##
## What it sounds like and how the surface is found are data: mods/base/movement/steps.json
## (its "_about" says the order). A surface is a name ("asphalt", "wood", ...) with any number
## of takes; one is picked at random each step and played at the feet on the "Foley" bus (the
## options' "Footsteps"). A block scene marks a floor by giving the node a meta
## "step" (the editor's Node > Metadata), so a modder never touches this file. What is stood on is
## the shape the ray hit (its CollisionShape3D), then the body and the nodes above it.
##
## No sound with no screen (headless), but the steps are counted all the same (`counts`, `last`),
## for tools/footsteps.gd.

const Kinds := preload("res://core/kinds.gd")

const QUIET := ["swim", "dive", "climb", "vault", "sit", "bail", "skate", "skate_push", "skate_air", "skate_grind", "fall"]

static var _conf: Dictionary = {}
static var by_body := OS.get_cmdline_user_args().has("--pavementbell-break=lamps")   # (item 289: the surface from the body hit, never its shape: kerbs in "WayLamps" step as metal again, and tools/pavement_bell.gd must FAIL)

var counts := {}                  # surface -> steps taken on it (the tests)
var last := ""                    # the surface of the last step
var landings := 0                 # landing steps
var _was := Vector3.INF
var _gone := 0.0                  # metres since the last step
var _air := 0.0                   # seconds with nothing under the feet
var _rng := RandomNumberGenerator.new()


## steps.json, every mod's laid over the base's, key by key.
static func conf() -> Dictionary:
	if _conf.is_empty():
		var out := {}
		var found: Dictionary = Mods.data("movement")
		for id: String in found:
			if id.get_slice(":", 1) != "steps":
				continue
			var d: Dictionary = (found[id] as Dictionary).duplicate(true)
			var dir := Mods.dir_of(id.get_slice(":", 0))
			for s: String in d.get("surfaces", {}):
				var files: Array = []
				for f in d["surfaces"][s].get("files", []):
					files.append(dir.path_join(str(f)))
				d["surfaces"][s]["_paths"] = files
			_lay(out, d)
		_conf = out
	return _conf


## Item 298: how many dB a step of `body` is softened: steps.json "masked" "sneak_db" while it sneaks
## with its face covered (core/player.gd masked_sneak), else 0.
static func masked_db(body: Node) -> float:
	if body == null or not body.has_method("masked_sneak") or not body.masked_sneak():
		return 0.0
	return float(conf().get("masked", {}).get("sneak_db", 0.0))


## Item 298: the share of the police's sight a body is seen from (steps.json "masked" "seen" while it
## sneaks masked, else 1).
static func masked_seen(body: Node) -> float:
	if body == null or not body.has_method("masked_sneak") or not body.masked_sneak():
		return 1.0
	return clampf(float(conf().get("masked", {}).get("seen", 1.0)), 0.0, 1.0)


## Does a look ({"pieces": {group: piece}}) cover the face (a piece named in steps.json "masked" "pieces")?
static func covers_face(look) -> bool:
	if not (look is Dictionary) or not (look.get("pieces") is Dictionary):
		return false
	var covering: Array = conf().get("masked", {}).get("pieces", [])
	for g in look["pieces"]:
		if str(look["pieces"][g]) in covering:
			return true
	return false


static func reload() -> void:
	_conf = {}


static func _lay(under: Dictionary, over: Dictionary) -> void:
	for key in over:
		if under.get(key) is Dictionary and over[key] is Dictionary:
			_lay(under[key], over[key])
		else:
			under[key] = over[key]


## The streams of a surface's takes ([] if it has none, or none of its files is there).
static func streams(surface: String) -> Array:
	var out: Array = []
	for p in conf().get("surfaces", {}).get(surface, {}).get("_paths", []):
		var s: AudioStream = Mods.sound(str(p))
		if s != null:
			out.append(s)
	return out


## Every surface the data can give (its rules' answers), for the check: each needs a step.
static func named_surfaces() -> Array:
	var c := conf()
	var out := {}
	for pair in c.get("names", []):
		out[str(pair[1])] = true
	for v in c.get("made_of", {}).values():
		out[str(v)] = true
	for kind: String in c.get("ways", {}):
		for v in c["ways"][kind].values():
			out[str(v)] = true
	for v in c.get("paint", {}).values():
		out[str(v)] = true
	for key in ["vehicle", "country", "lot", "fallback"]:
		out[str(c.get(key, ""))] = true
	out.erase("@ground")
	out.erase("")
	return out.keys()


## The surface under the feet at `feet` ("" when nothing is under them: in the air). `body` is
## left out of the ray (the walker itself); `space` is the world's.
static func surface_at(main: Node, space: PhysicsDirectSpaceState3D, feet: Vector3, body: CollisionObject3D = null) -> String:
	var c := conf()
	var city = main.get("city") if main else null
	if city != null:
		if not city.under_at(feet + Vector3.UP * 0.1).is_empty():
			return "tiles"                  # (first: a tunnel may run under a river)
		if float(city.water_depth_at(feet)) > float(c.get("wade", 0.05)):
			return "water"
	if space == null:
		return ""
	var q := PhysicsRayQueryParameters3D.create(feet + Vector3.UP * 0.3, feet + Vector3.DOWN * 0.35)
	if body != null:
		q.exclude = [body.get_rid()]
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return ""
	return surface_of(main, shape_node(hit.get("collider") as Node, int(hit.get("shape", -1))), hit["position"])


## The node of the shape a ray hit (its CollisionShape3D), else the body: one body can hold things of
## more than one surface (item 289: an avenue's kerbs and footways sit in its lamps' body "WayLamps",
## core/ways.gd _finish_kerbs, and every step on them was the lamps' metal: a bell under walaby's feet
## downtown). The shape's own name is looked at first (steps.json "names": "Kerb"), then the body's.
static func shape_node(body: Node, shape: int) -> Node:
	if by_body or shape < 0 or not body is CollisionObject3D:
		return body
	var co := body as CollisionObject3D
	var owner := co.shape_find_owner(shape)
	if owner == 0xFFFFFFFF:
		return body
	var n = co.shape_owner_get_owner(owner)
	return n if n is Node and (n as Node).get_parent() == body else body


## What the thing stood on says it is (see steps.json's "_about" for the order).
static func surface_of(main: Node, thing: Node, at: Vector3) -> String:
	var c := conf()
	var n := thing
	var depth := 0
	while n != null and depth < 8:
		if n.has_meta("step"):
			return _ground_or(main, str(n.get_meta("step")), at)
		var nm := str(n.name)
		for pair in c.get("names", []):
			if nm.contains(str(pair[0])):
				return _ground_or(main, str(pair[1]), at)
		var def_id = n.get("def_id")
		if def_id is String and def_id != "":
			if n is VehicleBody3D:
				return str(c.get("vehicle", "metal"))
			var made := str(Kinds.of("props/" + def_id).get("made_of", ""))
			if c.get("made_of", {}).has(made):
				return str(c["made_of"][made])
		n = n.get_parent()
		depth += 1
	return str(c.get("fallback", "stone"))


static func _ground_or(main: Node, s: String, at: Vector3) -> String:
	return ground_at(main, at.x, at.z) if s == "@ground" else s


## The city's ground at a point: a way's part, a block's paint, open country or the lot.
static func ground_at(main: Node, x: float, z: float) -> String:
	var c := conf()
	var city = main.get("city") if main else null
	if city == null:
		return str(c.get("fallback", "stone"))
	var ways = city.get("ways")
	if ways != null:
		var w: Dictionary = ways.paved_at(x, z)
		if not w.is_empty():
			var by: Dictionary = c.get("ways", {})
			var own: Dictionary = by.get(str(w["kind"]), {})
			var part := str(w["part"])
			return str(own.get(part, by.get("default", {}).get(part, c.get("fallback", "stone"))))
	var k := Vector2i(roundi(x / city.cell_size), roundi(z / city.cell_size))
	if city.is_open_country(k):
		return str(c.get("country", "grass"))
	var cell = city.cell_at(k)
	if cell == null:
		return str(c.get("country", "grass"))
	# The grid's own streets, as the ground's shader draws them (core/square.gd, GROUND_SHADER).
	var block: Dictionary = cell.get("block", {})
	var store: String = city.store_road_under(k, x - k.x * city.cell_size, z - k.y * city.cell_size)
	if store == "road" or store == "pavement":
		return str(c.get("ways", {}).get("default", {}).get(store, "asphalt" if store == "road" else "pavement"))
	if store == "grass":
		return colour_surface(Color.from_string(str(block.get("verge_color", city.map.get("verge_color", "#5f6e48"))), Color.GRAY))
	var half: float = city.cell_size * 0.5
	var road_half: float = city.ROAD_HALF
	var lx: float = x - k.x * city.cell_size
	var lz: float = z - k.y * city.cell_size
	var west := lx + half
	var east := half - lx
	var north := lz + half
	var south := half - lz
	var on_x: bool = (west < road_half and city._side_has_road(k, 0)) or (east < road_half and city._side_has_road(k, 1))
	var on_z: bool = (north < road_half and city._side_has_road(k, 2)) or (south < road_half and city._side_has_road(k, 3))
	var corner: bool = minf(west, east) < road_half and minf(north, south) < road_half
	if corner:
		var at_corner := k + Vector2i(0 if lx < 0.0 else 1, 0 if lz < 0.0 else 1)
		# (but not the quarter of a drawn junction with no street on either side of this square: it is not painted)
		var bare: bool = ways != null and ways.junctions != null and ways.junction_paint \
			and bool(ways.junctions.records.get(at_corner, {}).get("drawn", false)) \
			and not city._side_has_road(k, 0 if lx < 0.0 else 1) and not city._side_has_road(k, 2 if lz < 0.0 else 3)
		if city.roads.has(at_corner) and not bare:
			return str(c.get("ways", {}).get("default", {}).get("road", "asphalt"))
	elif on_x or on_z:
		return str(c.get("ways", {}).get("default", {}).get("road", "asphalt"))
	var m := maxf(absf(lx), absf(lz))
	if m < float(block.get("paint_reach", city.LOT)):
		var paint: Array = block.get("paint", [])
		for i in range(paint.size() - 1, -1, -1):          # later ones on top, as they are drawn
			var slab: Dictionary = paint[i]
			if slab.has("stripes"): continue   # (stripes are lines on the ground: a step there is on what is under them)
			var p: Array = slab.get("pos", [0, 0, 0])
			var size: Array = slab.get("size", [1, 0, 1])
			if absf(lx - float(p[0])) <= float(size[0]) * 0.5 and absf(lz - float(p[2])) <= float(size[2]) * 0.5:
				return str(slab["step"]) if slab.has("step") else colour_surface(Color.from_string(str(slab.get("color", "#8d8d88")), Color.GRAY))
		if block.has("ground_step"):
			return str(block["ground_step"])
		var lot = block.get("ground_color", city.map.get("lot_color", null))
		return colour_surface(Color.from_string(str(lot), Color.GRAY)) if lot != null else str(c.get("lot", "pavement"))
	if block.get("pavement_ring", true) and m < half - road_half:
		return str(c.get("ways", {}).get("default", {}).get("pavement", "pavement"))
	return colour_surface(Color.from_string(str(block.get("verge_color", city.map.get("verge_color", "#5f6e48"))), Color.GRAY))


## A painted colour's surface: green is grass (as the trees' rule has it: core/square.gd), dark
## is asphalt, a warm brown is gravel, the rest pavement. steps.json "paint" names each.
static func colour_surface(col: Color) -> String:
	var p: Dictionary = conf().get("paint", {})
	if col.g > maxf(col.r, col.b) * 1.08:
		return str(p.get("green", "grass"))
	if col.v < 0.3:
		return str(p.get("dark", "asphalt"))
	if col.r > col.b * 1.18 and col.s > 0.18:
		return str(p.get("brown", "gravel"))
	return str(p.get("light", "pavement"))


## One physics frame of a body on foot. `quiet` is true when it takes no steps at all (in a car,
## dead, on a board). Returns the surface of a step taken now, else "".
func tick(body: CharacterBody3D, main: Node, delta: float, quiet: bool) -> String:
	var at := body.global_position
	var moved := Vector2(at.x - _was.x, at.z - _was.z).length() if _was != Vector3.INF else 0.0
	_was = at
	if quiet or str(body.get("stance")) in QUIET or moved > 3.0 or not body.is_inside_tree():
		_gone = 0.0
		_air = 0.0 if quiet else _air + delta
		return ""
	var c := conf()
	var surface := surface_at(main, body.get_world_3d().direct_space_state, at, body)
	if surface == "":
		_air += delta
		return ""
	var landed := _air >= float(c.get("land", {}).get("after", 0.35))
	_air = 0.0
	_gone += moved
	var speed := moved / maxf(delta, 0.0001)
	var running := speed > float(c.get("run_speed", 6.5))
	if not landed and _gone < float(c.get("run_stride" if running else "stride", 1.3)):
		return ""
	_gone = 0.0
	counts[surface] = int(counts.get(surface, 0)) + 1
	last = surface
	if landed:
		landings += 1
	_play(body, main, surface, running, landed)
	return surface


func _play(body: Node3D, main: Node, surface: String, running: bool, landed: bool) -> void:
	if main == null or DisplayServer.get_name() == "headless":
		return
	var takes := streams(surface)
	if takes.is_empty():
		return
	var c := conf()
	var s: Dictionary = c.get("surfaces", {}).get(surface, {})
	var pitch: Array = c.get("pitch", [0.94, 1.06])
	var voice := AudioStreamPlayer3D.new()
	voice.stream = takes[_rng.randi() % takes.size()]
	voice.volume_db = float(c.get("run_gain_db" if running else "gain_db", -9.0)) + float(s.get("gain_db", 0.0)) + masked_db(body)
	voice.pitch_scale = _rng.randf_range(float(pitch[0]), float(pitch[1]))
	if landed:
		voice.volume_db += float(c.get("land", {}).get("gain_db", 2.0))
		voice.pitch_scale *= float(c.get("land", {}).get("pitch", 0.85))
	voice.bus = "Foley"
	voice.unit_size = float(c.get("unit_size", 3.0))
	voice.max_distance = float(c.get("reach", 30.0))
	main.add_child(voice)
	voice.global_position = body.global_position
	voice.finished.connect(voice.queue_free)
	voice.play()
