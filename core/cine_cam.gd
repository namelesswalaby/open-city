extends Node3D
## The cinematic camera while riding (item 323; walaby, 2026-12-08: "can we get a cinematic camera
## option in the train?"). Node "CineCam", a child of the local player (core/player.gd makes it on
## the first press). Aboard a train (core/aboard.gd), a ferry or any hull one stands in, or in a
## vehicle's passenger seat, the view key goes third person, first person, then this, then back
## (rule base:cinema_camera; off, only the first two). It cuts every hold_min to hold_max seconds
## between shots, every number in mods/base/rules/cinema_camera.json:
##   trackside  still, low by the rails ahead of the train, which passes it
##   high       still, high and wide off to one side, the train crossing the city under it
##   alongside  moving with the car, level with its windows, a few metres out
##   front      moving, at the lead car's front looking down the line (inside the car: always safe,
##              the shot taken when no other may be)
##   platform   still, at the far end of the platform the train is coming into (station_within s)
##   portal     still, outside a tunnel's mouth (core/lines.gd, portals) within portal_within m
## On a train, which shots may be is the line's data: the lie where the camera would stand ("under"
## takes no trackside, high or alongside), the next stop (core/trains.gd, next_stop), the portals.
## A shot is never taken (and a moving one is cut) where it would sit under the land or in a box's
## wall (safe_at: city.height, city.under_at), inside a solid or with the train hidden from it
## (physics, where the ground is built), or (item 315) where the city is still loading.
## Off a train the same shots are made from the vehicle or hull itself (no platform or portal).
## Looking and getting up go on as they do; any key but walking, driving or flying ("keep_keys";
## core/player.gd) leaves it.
##
## Made fault (tools/cine_cam.gd, --cinecam): --cinecam-break=wall (safe_at passes everything:
## a trackside shot in a tunnel stands in the land).

const Aboard := preload("res://core/aboard.gd")
const RULE := "base:cinema_camera"
const KINDS := ["trackside", "high", "alongside", "front", "platform", "portal"]
const DEFAULT := {"hold_min": 6.0, "hold_max": 10.0, "fov": 62.0, "trackside_ahead_s": 3.5, "trackside_side": 4.6,
	"trackside_up": 0.7, "high_up": 42.0, "high_side": 55.0, "high_back": 25.0, "alongside_side": 6.5, "alongside_up": 2.2,
	"front_up": 2.1, "platform_ahead": 38.0, "platform_side": 3.9, "platform_up": 1.7, "portal_back": 9.0, "portal_side": 2.5,
	"portal_up": 3.2, "station_within": 14.0, "portal_within": 140.0,
	"weights": {"trackside": 3.0, "high": 2.0, "alongside": 2.0, "front": 1.0, "platform": 5.0, "portal": 5.0},
	"keep_keys": ["move_fwd", "move_back", "move_left", "move_right"]}

var player: Node
var main: Node
var cam: Camera3D
var on := false
var shot := {}                  # {kind, pos (still) or local (moving, in the car's space), look ("train" or "ahead")}
var left := 0.0
var rng := RandomNumberGenerator.new()
var break_wall := false
var stats := {"cuts": 0, "kinds": {}, "refused": {}}


func _ready() -> void:
	name = "CineCam"
	top_level = true
	break_wall = OS.get_cmdline_user_args().has("--cinecam-break=wall")
	cam = Camera3D.new()
	cam.name = "Camera"
	add_child(cam)
	rng.randomize()


func setup(p: Node, m: Node) -> void:
	player = p
	main = m


static func conf() -> Dictionary:
	var c := DEFAULT.duplicate(true)
	var r = Mods.rules.get(RULE, {})
	if r is Dictionary:
		for k: String in r:
			if c.has(k):
				c[k] = r[k]
	return c


## Does this key leave the cinematic camera on (item 362): one bound to an action in "keep_keys" (walking,
## driving, flying, the horn and the radio in the base game). Any other key leaves it.
## --cinecam-break=keys (tools/cine_idle.gd): only walking keeps it, as before item 362.
static func keeps(event: InputEvent) -> bool:
	var keep: Array = conf()["keep_keys"]
	if OS.get_cmdline_user_args().has("--cinecam-break=keys"):
		keep = DEFAULT["keep_keys"]
	for a in keep:
		if InputMap.has_action(str(a)) and event.is_action(str(a)):
			return true
	return false


static func allowed() -> bool:
	return bool(Rules.get_value(RULE, true))


## Can this player have the cinematic camera now: aboard something, or in a vehicle (driver or passenger).
static func can(p: Node) -> bool:
	if p == null or not is_instance_valid(p) or bool(p.get("dead")):
		return false
	if str(p.get("aboard")) != "":
		return true
	return p.get("vehicle") != null      # a passenger, and since item 297 a driver too: one of the vehicle views


func start() -> void:
	on = true
	shot = {}
	left = 0.0
	cam.fov = float(conf()["fov"])
	_step(0.0)
	cam.current = true


func stop() -> void:
	on = false
	shot = {}
	# The view goes back only if this camera had it: photo mode opened over it keeps its own (item 295).
	if player != null and is_instance_valid(player) and player.cam != null and cam != null and cam.current:
		player.cam.current = true


func _process(delta: float) -> void:
	if not on:
		return
	if not can(player) or not allowed():
		stop()
		return
	_step(delta)


func _step(delta: float) -> void:
	var info := subject()
	if info.is_empty():
		return
	left -= delta
	var c := conf()
	var keep := not shot.is_empty() and left > 0.0
	if keep and shot.has("local"):
		var p: Vector3 = (info["xf"] as Transform3D) * (shot["local"] as Vector3)
		keep = safe_at(p, info, true) == ""      # a moving shot is cut where it would go into a wall or the land
	if not keep:
		shot = pick(info, true, str(shot.get("kind", "")))
		left = rng.randf_range(float(c["hold_min"]), float(c["hold_max"]))
		stats["cuts"] += 1
		stats["kinds"][shot["kind"]] = int(stats["kinds"].get(shot["kind"], 0)) + 1
	var at := where(shot, info)
	var target := look_of(shot, info)
	if at.distance_to(target) > 0.05:
		global_transform = Transform3D(Basis.looking_at((target - at).normalized(), Vector3.UP if absf((target - at).normalized().y) < 0.98 else Vector3.FORWARD), at)
	else:
		global_position = at


static func where(s: Dictionary, info: Dictionary) -> Vector3:
	return (info["xf"] as Transform3D) * (s["local"] as Vector3) if s.has("local") else s["pos"]


static func look_of(s: Dictionary, info: Dictionary) -> Vector3:
	if str(s.get("look", "train")) == "ahead":
		return where(s, info) + (info["fwd"] as Vector3) * 40.0
	return (info["mid"] as Vector3) + Vector3.UP * 1.8


## What is being ridden, now: {xf (the lead car's or the body's transform), fwd (the way it goes),
## dir (+1/-1 along its car's -z), mid (its middle), length, line, leg, x, at, train (bool), body}.
func subject() -> Dictionary:
	var trains = main.get("trains") if main != null else null
	var car := str(player.get("aboard"))
	if car != "" and trains != null:
		var st: Dictionary = trains.car_state(car)
		if not st.is_empty():
			return train_info(trains, str(st["line"]), int(st["n"]), trains.now())
	var body: Node3D = Aboard.find(get_tree(), car) if car != "" else player.get("vehicle")
	if body == null or not is_instance_valid(body):
		return {}
	var fwd := -body.global_basis.z
	if body is RigidBody3D and (body as RigidBody3D).linear_velocity.length() > 1.0:
		fwd = (body as RigidBody3D).linear_velocity.normalized() * (1.0 if (body as RigidBody3D).linear_velocity.dot(-body.global_basis.z) >= 0.0 else -1.0)
		fwd = -body.global_basis.z if fwd.dot(-body.global_basis.z) >= 0.0 else body.global_basis.z
	var aabb := Aboard.inside_of(body) if car != "" else AABB(Vector3(-1, 0, -2.5), Vector3(2, 1.6, 5))
	return {"xf": body.global_transform, "fwd": Vector3(fwd.x, 0.0, fwd.z).normalized() if Vector2(fwd.x, fwd.z).length() > 0.01 else Vector3.FORWARD,
		"dir": 1.0 if fwd.dot(-body.global_basis.z) >= 0.0 else -1.0, "mid": body.global_position, "length": maxf(aabb.size.z, 4.0),
		"half_w": maxf(aabb.size.x / 2.0, 1.0), "train": false, "body": body, "speed": (body as RigidBody3D).linear_velocity.length() if body is RigidBody3D else 8.0}


## A train at a moment, from the clock alone (so the check rides a whole round without one).
static func train_info(trains: Node, line: String, n: int, t: float) -> Dictionary:
	var c: Dictionary = trains.circuits[line]
	var at: Dictionary = trains.train_at(line, n, t)
	var leg := str(at["leg"])
	var dir := 1.0 if leg == "out" else -1.0
	var cars := int(c["cars"])
	var lead := cars - 1 if dir > 0.0 else 0
	var xf: Transform3D = trains.car_transform(line, at, lead)
	var step := float(c["car"]["length"]) + float(c["car"]["gap"])
	var mid: Vector3 = trains.track_point(line, leg, float(at["x"]))
	var fwd := -xf.basis.z * dir
	return {"xf": xf, "fwd": Vector3(fwd.x, 0.0, fwd.z).normalized(), "dir": dir, "mid": mid, "length": float(c["car"]["length"]),
		"half_w": float(c["car"].get("width", 2.8)) / 2.0, "train": true, "line": line, "leg": leg, "n": n, "x": float(at["x"]),
		"front_x": float(at["x"]) + dir * cars * step / 2.0, "speed": absf(float(at["v"])), "at": at, "t": t}


## Picks the next shot: the kinds that may be here, by weight, not the one just shown; the first
## that is safe; else the front (inside the car).
func pick(info: Dictionary, need_loaded: bool, last: String) -> Dictionary:
	var c := conf()
	var w: Dictionary = c["weights"]
	var bag: Array = []
	for k: String in KINDS:
		if k != last and float(w.get(k, 0.0)) > 0.0:
			bag.append(k)
	var order: Array = []
	while not bag.is_empty():
		var total := 0.0
		for k: String in bag:
			total += float(w[k])
		var r := rng.randf() * total
		var chosen: String = bag[-1]
		for k: String in bag:
			r -= float(w[k])
			if r <= 0.0:
				chosen = k
				break
		order.append(chosen)
		bag.erase(chosen)
	for k: String in order:
		var s := shot_at(k, info, need_loaded)
		if s.has("pos") or s.has("local"):
			return s
		stats["refused"][s.get("why", "?")] = int(stats["refused"].get(s.get("why", "?"), 0)) + 1
	return shot_at("front", info, false)


## One kind of shot for this moment: {kind, pos | local, look} or {kind, why} when it may not be.
func shot_at(kind: String, info: Dictionary, need_loaded: bool) -> Dictionary:
	var c := conf()
	var trains = main.get("trains") if main != null else null
	var is_train: bool = info.get("train", false) and trains != null
	var side := 1.0 if str(info.get("leg", "out")) == "out" else -1.0        # (the out track is right of the run's middle: stand on its outer side)
	var xf: Transform3D = info["xf"]
	if kind in ["trackside", "high", "alongside"] and main != null and main.get("city") != null and not main.city.under_at((info["mid"] as Vector3) + Vector3.UP * 1.5).is_empty():
		return {"kind": kind, "why": "the train is under the land"}
	match kind:
		"front":
			var z := (float(info["length"]) / 2.0 - 0.7) * -float(info["dir"])
			return {"kind": kind, "local": Vector3(0.0, float(c["front_up"]), z), "look": "ahead"}
		"alongside":
			var s := {"kind": kind, "local": Vector3(side * (float(info["half_w"]) + float(c["alongside_side"])), float(c["alongside_up"]), 0.0), "look": "train"}
			return _vet(s, info, need_loaded)
		"trackside":
			var ahead := maxf(float(info["speed"]), 6.0) * float(c["trackside_ahead_s"])
			if is_train:
				var x: float = clampf(float(info["front_x"]) + float(info["dir"]) * ahead, 0.0, float(trains.circuits[info["line"]]["length"]))
				return _vet({"kind": kind, "pos": _beside(trains, info, x, side * float(c["trackside_side"]), float(c["trackside_up"])), "look": "train"}, info, need_loaded)
			var p: Vector3 = (info["mid"] as Vector3) + (info["fwd"] as Vector3) * (ahead + float(info["length"]) / 2.0) + (info["fwd"] as Vector3).cross(Vector3.UP) * float(c["trackside_side"])
			p.y = main.city.height(p.x, p.z) + float(c["trackside_up"]) if main.city != null else p.y
			return _vet({"kind": kind, "pos": p, "look": "train"}, info, need_loaded)
		"high":
			var right := (info["fwd"] as Vector3).cross(Vector3.UP).normalized()
			var p: Vector3 = (info["mid"] as Vector3) + right * side * float(c["high_side"]) - (info["fwd"] as Vector3) * float(c["high_back"]) + Vector3.UP * float(c["high_up"])
			return _vet({"kind": kind, "pos": p, "look": "train"}, info, need_loaded)
		"platform":
			if not is_train:
				return {"kind": kind, "why": "not a train"}
			var stop := _stop_near(trains, info, float(c["station_within"]))
			if stop.is_empty():
				return {"kind": kind, "why": "no stop near"}
			var x: float = clampf(float(stop["x"]) + float(info["dir"]) * float(c["platform_ahead"]), 0.0, float(trains.circuits[info["line"]]["length"]))
			return _vet({"kind": kind, "pos": _beside(trains, info, x, side * float(c["platform_side"]), float(c["platform_up"])), "look": "train"}, info, need_loaded)
		"portal":
			if not is_train:
				return {"kind": kind, "why": "not a train"}
			var best := {}
			var reach := float(c["portal_within"])
			var parts: Array = trains.lines._line(info["line"]).get("parts", [info["line"]])
			for p: Dictionary in trains.lines.portals:
				if not str(p["line"]) in parts and str(p["line"]) != str(info["line"]):
					continue
				var d: float = ((p["xf"] as Transform3D).origin - (info["mid"] as Vector3)).length()
				if d < reach:
					reach = d
					best = p
			if best.is_empty():
				return {"kind": kind, "why": "no portal near"}
			var pxf: Transform3D = best["xf"]
			return _vet({"kind": kind, "pos": pxf * Vector3(side * float(c["portal_side"]), float(c["portal_up"]), -float(c["portal_back"])), "look": "train"}, info, need_loaded)
	return {"kind": kind, "why": "no such shot"}


## A point beside a train's track: `off` metres to the right of the run's way at x, `up` over the rail.
static func _beside(trains: Node, info: Dictionary, x: float, off: float, up: float) -> Vector3:
	var line := str(info["line"])
	var length := float(trains.circuits[line]["length"])
	var p: Vector3 = trains.track_point(line, str(info["leg"]), x)
	var q: Vector3 = trains.track_point(line, str(info["leg"]), minf(x + 1.0, length))
	var r: Vector3 = trains.track_point(line, str(info["leg"]), maxf(x - 1.0, 0.0))
	var f := Vector2(q.x - r.x, q.z - r.z).normalized()
	return p + Vector3(-f.y, 0.0, f.x) * off + Vector3.UP * up


## The stop a train is at or comes to within `within` seconds: {x, station} or {}.
static func _stop_near(trains: Node, info: Dictionary, within: float) -> Dictionary:
	var at: Dictionary = info["at"]
	if str(at.get("station", "")) != "":
		return {"x": float(at["x"]), "station": str(at["station"])}
	var c: Dictionary = trains.circuits[info["line"]]
	var segs: Array = c["segs"]
	var i := int(at["seg"])
	var tm := fposmod(float(info["t"]) - int(info["n"]) * float(c["headway"]) - float(trains._late_of(info["line"], int(info["n"]))[0]), float(c["period"]))
	var gone := tm - float(segs[i]["t"])
	var wait := float(segs[i]["dur"]) - gone
	for step in 3:
		var s: Dictionary = segs[(i + 1 + step) % segs.size()]
		if s["kind"] == "dwell":
			if str(s["station"]) != "" and wait <= within:
				return {"x": float(s["x0"]), "station": str(s["station"])}
			return {}
		wait += float(s["dur"])
	return {}


func _vet(s: Dictionary, info: Dictionary, need_loaded: bool) -> Dictionary:
	var why := safe_at(where(s, info), info, need_loaded)
	if why != "":
		return {"kind": s["kind"], "why": why}
	return s


## "" if a camera may stand here, else why not: under the land (outside a line's box), in a box
## but out of its hollow, still loading (item 315), inside a solid, or the train hidden from it.
func safe_at(p: Vector3, info: Dictionary, need_loaded: bool) -> String:
	if break_wall:
		return ""
	var city = main.get("city") if main != null else null
	if city == null:
		return "no city"
	var u: Dictionary = city.under_at(p)
	if u.is_empty():
		if p.y < float(city.height(p.x, p.z)) + 0.3 and not _opened(p):
			return "under the land"
	elif u.has("roof") and (p.y < float(u["floor"]) + 0.4 or p.y > float(u["roof"]) - 0.3):
		return "out of the box's hollow"
	if need_loaded:
		if not city.is_loaded(city.cell_of(p)):
			return "still loading"
		var space := get_world_3d().direct_space_state if is_inside_tree() else null
		if space != null:
			var ball := PhysicsShapeQueryParameters3D.new()
			var shape := SphereShape3D.new()
			shape.radius = 0.35
			ball.shape = shape
			ball.transform = Transform3D(Basis.IDENTITY, p)
			ball.collide_with_areas = false
			for hit: Dictionary in space.intersect_shape(ball, 4):
				if not _is_ride(hit.get("collider"), info):
					return "inside a solid"
			var ray := PhysicsRayQueryParameters3D.create(p, (info["mid"] as Vector3) + Vector3.UP * 1.8)
			var seen: Dictionary = space.intersect_ray(ray)
			if not seen.is_empty() and not _is_ride(seen.get("collider"), info) and not (seen["collider"] is CharacterBody3D):
				return "the train hidden"
	return ""


## Is the land opened over this point (a portal's or a station mouth's hole, core/lines.gd)?
func _opened(p: Vector3) -> bool:
	var trains = main.get("trains") if main != null else null
	return trains != null and trains.lines != null and not trains.lines.hole_at(p.x, p.z).is_empty()


static func _is_ride(o: Object, info: Dictionary) -> bool:
	if o == null or not is_instance_valid(o) or not o is Node:
		return false
	var nm := String((o as Node).name)
	if info.get("train", false):
		return nm.begins_with("Train_%s_%d_" % [info["line"], int(info["n"])])
	return o == info.get("body")
