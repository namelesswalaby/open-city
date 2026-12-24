extends RefCounted
## Foley (card S01): the small sounds of things meeting things, which walaby will record himself.
## Each is a stand-in under a fixed name in mods/base/sounds/ (tools/make_foley_sounds.py makes
## them); a recording of the same name replaces it, and mods/base/sounds/foley.json says which
## takes play, how loud, how far and the numbers that decide when (its "_about" says each). A mod's
## sounds/foley.json is laid over the base's key by key.
##
## Every machine plays these from what it already knows (a shot's ends, a door it sees move), so
## nothing is sent. All play on the "Foley" bus. At most "most" sound at once: a new one past it
## drops the oldest (an automatic weapon does not stack).
##
## No sound with no screen (headless), but every event is counted all the same (`counts`), for the
## checks (tools/foley.gd).

const Footsteps := preload("res://core/footsteps.gd")
const Kinds := preload("res://core/kinds.gd")

static var _conf: Dictionary = {}
static var counts := {}            # what -> how many ("impact", "ricochet", "impact:<surface>", ...)
static var last := ""              # the last event counted ("impact:wood", "ricochet", ...)
static var dropped := 0            # voices cut short to keep under "most"
static var _voices: Array = []
static var _rng := RandomNumberGenerator.new()
static var off := OS.get_cmdline_user_args().has("--foley-break=impact")   # the check's own fault: rounds meet surfaces in silence, uncounted (tools/foley.gd must FAIL)
static var off_car := OS.get_cmdline_user_args().has("--foley-break=car")  # (the same for a car's doors and its engine)
static var off_door := OS.get_cmdline_user_args().has("--foley-break=door")  # (and for a building's doors)
static var off_weapon := OS.get_cmdline_user_args().has("--foley-break=weapon")  # (and for a weapon in the hand)
static var off_fall := OS.get_cmdline_user_args().has("--foley-break=fall")  # (and for a body meeting the ground)
static var _watching := {}         # instance id -> what is known of a body being watched for its fall
static var _tried := {}            # "door:body" -> when that body was last found at that locked door (msec)


## foley.json, every mod's laid over the base's, key by key; each file named from its own mod's folder.
static func conf() -> Dictionary:
	if _conf.is_empty():
		var out := {}
		var found: Dictionary = Mods.data("sounds")
		var ids: Array = found.keys()
		ids.sort_custom(func(a, b): return str(a).begins_with("base:") and not str(b).begins_with("base:"))
		for id: String in ids:
			if id.get_slice(":", 1) != "foley":
				continue
			var d: Dictionary = (found[id] as Dictionary).duplicate(true)
			_paths(d, Mods.dir_of(id.get_slice(":", 0)))
			Footsteps._lay(out, d)
		_conf = out
	return _conf


static func reload() -> void:
	_conf = {}


## Every list of files in `d` ("files", "ricochet", ...) made into paths from the mod's folder ("_paths", "_<key>").
static func _paths(d: Dictionary, dir: String) -> void:
	for key in d.keys():
		var v = d[key]
		if v is Dictionary:
			_paths(v, dir)
		elif v is Array and not v.is_empty() and str(v[0]).get_extension().to_lower() in ["wav", "ogg", "mp3"]:
			var files: Array = []
			for f in v:
				files.append(dir.path_join(str(f)))
			d["_" + str(key)] = files


## The streams of a list of takes ([] if none loads).
static func streams(paths: Array) -> Array:
	var out: Array = []
	for p in paths:
		var s: AudioStream = Mods.sound(str(p))
		if s != null:
			out.append(s)
	return out


static func count(what: String) -> void:
	counts[what] = int(counts.get(what, 0)) + 1
	last = what


## One take of `paths` at `at`, on the Foley bus, `gain_db` and `pitch` [low, high] from the data.
## Nothing with no screen. Keeps no more than "most" sounding.
static func play(main: Node, paths: Array, at: Vector3, gain_db: float, s: Dictionary) -> void:
	if main == null or not main.is_inside_tree() or DisplayServer.get_name() == "headless":
		return
	var takes := streams(paths)
	if takes.is_empty():
		return
	var most := maxi(1, int(conf().get("most", 12)))
	var live: Array = []
	for v in _voices:
		if is_instance_valid(v):
			live.append(v)
	_voices = live
	while _voices.size() >= most:
		var old: Node = _voices.pop_front()
		dropped += 1
		old.queue_free()
	var pitch: Array = s.get("pitch", [0.95, 1.05])
	var voice := AudioStreamPlayer3D.new()
	voice.stream = takes[_rng.randi() % takes.size()]
	voice.volume_db = gain_db
	voice.pitch_scale = _rng.randf_range(float(pitch[0]), float(pitch[1]))
	voice.bus = "Foley"
	voice.unit_size = float(s.get("unit_size", 3.0))
	voice.max_distance = float(s.get("reach", 40.0))
	main.add_child(voice)
	voice.global_position = at
	voice.finished.connect(voice.queue_free)
	voice.play()
	_voices.append(voice)


# --- A round meets a surface -------------------------------------------------------------------

## Every machine, as a shot is shown (core/combat.gd _show_shot): each round of a gun that ends short
## of its range met something there. One impact for each (a ricochet when it glanced off a hard
## surface), no more than "per_shot" heard; every one counted.
static func shot(main: Node, def: Dictionary, from: Vector3, ends: PackedVector3Array) -> void:
	if main == null or not main.is_inside_tree():
		return
	var kind := str(def.get("kind", "hitscan"))
	if kind == "melee":
		_swing(main, def, from, ends)
		return
	if kind in ["launcher", "flame"]:
		return
	_casing(main, def, from)
	if off:
		return
	var c: Dictionary = conf().get("impact", {})
	var reach := float(def.get("range", 60.0)) - 0.01
	var heard := 0
	for end in ends:
		if end.distance_to(from) >= reach:
			continue                          # flew its whole range: met nothing
		var met := meets(main, from, end)
		if met.is_empty():
			continue
		var surface: String = met["surface"]
		var glance := bool(met["glance"])
		count("ricochet" if glance else "impact")
		count(("ricochet:" if glance else "impact:") + surface)
		if heard >= int(c.get("per_shot", 3)):
			continue
		heard += 1
		if glance:
			play(main, c.get("_ricochet", []), end, float(c.get("gain_db", -6.0)) + float(c.get("ricochet_gain_db", 0.0)), c)
		else:
			var s: Dictionary = c.get("surfaces", {}).get(surface, {})
			play(main, s.get("_files", []), end, float(c.get("gain_db", -6.0)) + float(s.get("gain_db", 0.0)), c)


## What a round from `from` met at `end`: {surface, glance} ({} when nothing is there).
static func meets(main: Node, from: Vector3, end: Vector3) -> Dictionary:
	var c: Dictionary = conf().get("impact", {})
	var way := end - from
	if way.length() < 0.01:
		return {}
	way = way.normalized()
	var probe := float(c.get("probe", 0.3))
	var space: PhysicsDirectSpaceState3D = main.get_viewport().find_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(end - way * probe, end + way * probe)
	q.collide_with_areas = false
	var hit := space.intersect_ray(q)
	var city = main.get("city")
	if hit.is_empty():
		if city != null and float(city.water_depth_at(end)) > 0.0:
			return {"surface": "water", "glance": false}
		return {}
	var thing: Node = Footsteps.shape_node(hit.get("collider") as Node, int(hit.get("shape", -1)))
	var surface := surface_of(main, thing, hit["position"])
	var normal: Vector3 = hit.get("normal", Vector3.ZERO)
	var glance := false
	if not normal.is_zero_approx() and surface in c.get("hard", []):
		var from_surface := rad_to_deg(asin(clampf(absf(way.dot(normal)), 0.0, 1.0)))
		glance = from_surface < float(c.get("ricochet_deg", 20.0))
	return {"surface": surface, "glance": glance}


## The surface of what was met: a person, a vehicle, glass, else what a foot standing there would find.
static func surface_of(main: Node, thing: Node, at: Vector3) -> String:
	var c: Dictionary = conf().get("impact", {})
	var n := thing
	var depth := 0
	while n != null and depth < 8:
		if n.get("figure") != null or (n is CharacterBody3D and n.get("peer_id") != null):
			return "body"
		if n is VehicleBody3D:
			return "car"
		var nm := str(n.name)
		for g in c.get("glass_names", []):
			if nm.contains(str(g)):
				return "glass"
		var def_id = n.get("def_id")
		if def_id is String and def_id != "" and str(Kinds.of("props/" + def_id).get("made_of", "")) == "glass":
			return "glass"
		n = n.get_parent()
		depth += 1
	if thing is StaticBody3D and main.get("windows") != null and main.windows.has_method("nearest") \
			and main.windows.nearest(at, float(c.get("probe", 0.3))) != Vector3.INF:
		return "glass"                          # a building's painted pane (core/windows.gd)
	var s := Footsteps.surface_of(main, thing, at)
	return s


# --- A car's door and its engine -----------------------------------------------------------------

## Every machine, as a body gets into a vehicle or out of one (core/player.gd, when `in_car` changes):
## the door opens, and "close_after" seconds later it shuts. A vehicle with no doors (its file has no
## "doors": a bike, a boat, an aircraft) makes neither. Getting in to drive a car that was not running,
## its engine starts as the door shuts. Getting out plays nothing of the engine's.
static func car(main: Node, body: Node3D, getting_in: bool) -> void:
	if off_car or main == null or body == null or not body.is_inside_tree():
		return
	var c: Dictionary = conf().get("car", {})
	var v := car_near(body, float(c.get("near", 6.0)))
	if v == null:
		return
	var was_running: bool = int(v.get("driver_id")) != 0 and int(v.get("driver_id")) != int(body.get("peer_id")) or v.get("autopilot") == true
	count("car_door_open")
	play(main, c.get("_open", []), body.global_position, float(c.get("gain_db", -6.0)) + float(c.get("open_gain_db", 0.0)), c)
	var may_start: bool = getting_in and not was_running
	# (weak references: a lambda that holds a node freed before it runs errors "Lambda capture ... was freed",
	# seen with a guest in --hands; the car or the body may be gone by the time the door shuts)
	var mw: WeakRef = weakref(main)
	var vw: WeakRef = weakref(v)
	var bw: WeakRef = weakref(body)
	main.get_tree().create_timer(float(c.get("close_after", 0.55))).timeout.connect(func(): _car_shut(mw.get_ref(), vw.get_ref(), bw.get_ref(), may_start))


static func _car_shut(main: Node, v, body, may_start: bool) -> void:      # (v, body untyped: either may be gone by now)
	if main == null or not main.is_inside_tree() or not is_instance_valid(v):
		return
	var c: Dictionary = conf().get("car", {})
	var at: Vector3 = body.global_position if is_instance_valid(body) else v.global_position
	count("car_door_close")
	play(main, c.get("_close", []), at, float(c.get("gain_db", -6.0)) + float(c.get("close_gain_db", 0.0)), c)
	if not may_start or not is_instance_valid(body) or int(v.get("driver_id")) != int(body.get("peer_id")):
		return
	if v.get("wrecked") == true or v.get("flooded") == true or (v.get("fly") is Dictionary and (v.get("fly") as Dictionary).has("rotor")):
		return                # (a helicopter's engine is its own key, item 240)
	count("engine_start")
	play(main, c.get("_engine_start", []), v.global_position, float(c.get("gain_db", -6.0)) + float(c.get("engine_start_gain_db", 0.0)), c)


## The nearest vehicle with doors within `near` metres of `body` (null if none).
static func car_near(body: Node3D, near: float) -> Node3D:
	var best: Node3D = null
	var best_d := near
	for v in body.get_tree().get_nodes_in_group("vehicles"):
		if not (v is Node3D) or not (v as Node3D).is_inside_tree():
			continue
		var doors = v.get("doors")
		if not (doors is Dictionary) or (doors as Dictionary).is_empty():
			continue
		var d := (v as Node3D).global_position.distance_to(body.global_position)
		if d < best_d:
			best_d = d
			best = v
	return best


# --- A building's door ---------------------------------------------------------------------------

## Every machine, as a door's leaf moves (core/homes/front_door.gd, core/homes/garage_door.gd,
## mods/base/scripts/gullys_door.gd, each from what it sees): from shut (0) to opening, it plays the
## door opening; arriving shut, the door shutting. `kind` ("front", "garage", "glass") may have its own
## takes, gains and pitch in foley.json's "door" "kinds"; else the door's own.
static func door(node: Node3D, was: float, now: float, kind: String = "") -> void:
	if off_door or node == null or not node.is_inside_tree():
		return
	var opening := was <= 0.0 and now > 0.0
	var shut := was > 0.0 and now <= 0.0
	if not opening and not shut:
		return
	var c: Dictionary = conf().get("door", {})
	var k: Dictionary = c.get("kinds", {}).get(kind, {})
	var what := "open" if opening else "close"
	count("door_" + what)
	count("door_%s:%s" % [what, kind])
	var at: Vector3 = node.call("middle") if node.has_method("middle") else node.global_position
	var s := c.duplicate()
	s.merge(k, true)
	play(node.get_tree().current_scene, k.get("_" + what, c.get("_" + what, [])), at, float(c.get("gain_db", -6.0)) + float(k.get(what + "_gain_db", c.get(what + "_gain_db", 0.0))), s)


## Every machine: `body` is at a locked door it may not open (core/homes/front_door.gd, as it looks for
## who wants it open). The handle rattles once as they come to it; not again while they stay, only after
## they have been away "locked_gap" seconds.
static func locked(node: Node3D, body: Node) -> void:
	if off_door or node == null or body == null or not node.is_inside_tree():
		return
	var c: Dictionary = conf().get("door", {})
	var key := "%d:%d" % [node.get_instance_id(), body.get_instance_id()]
	var now := Time.get_ticks_msec()
	var last := int(_tried.get(key, -1000000))
	_tried[key] = now
	if now - last < int(float(c.get("locked_gap", 1.5)) * 1000.0):
		return
	if _tried.size() > 256:
		_tried.clear()
		_tried[key] = now
	count("door_locked")
	var at: Vector3 = node.call("middle") if node.has_method("middle") else node.global_position
	play(node.get_tree().current_scene, c.get("_locked", []), at, float(c.get("gain_db", -6.0)) + float(c.get("locked_gain_db", 0.0)), c)


# --- A weapon in the hand ------------------------------------------------------------------------

## Every machine, as a player's weapon is shown anew (core/player.gd, when the weapon or whether they
## fight changes): a weapon coming into the hand ready is drawn; one going away, put away. Bare hands
## make neither. Changing one weapon for another is heard as the new one drawn.
static func hands(main: Node, body: Node3D, had: bool, has: bool, changed: bool) -> void:
	if off_weapon or main == null or body == null or not body.is_inside_tree():
		return
	var what := ""
	if has and (not had or changed):
		what = "draw"
	elif had and not has:
		what = "holster"
	if what == "":
		return
	var c: Dictionary = conf().get("weapon", {})
	count(what)
	play(main, c.get("_" + what, []), body.global_position + Vector3.UP, float(c.get("gain_db", -6.0)) + float(c.get(what + "_gain_db", 0.0)), c)


## Did a hand weapon's blow meet anything? (Its ends stop short of its reach where it did, as the
## puff of dust there says: core/combat.gd _show_shot.)
static func met(def: Dictionary, from: Vector3, ends: PackedVector3Array) -> bool:
	var reach := float(def.get("range", 60.0)) - 0.01
	for end in ends:
		if end.distance_to(from) < reach:
			return true
	return false


## core/combat.gd, as it would play a weapon's own sound: whether it should. A gun's always; a hand
## weapon's (the bat, a punch, the knife) only when the blow met something; a miss is the swing alone.
static func own_sound(def: Dictionary, from: Vector3, ends: PackedVector3Array) -> bool:
	if off_weapon or str(def.get("kind", "hitscan")) != "melee":
		return true
	return met(def, from, ends)


static func _swing(main: Node, def: Dictionary, from: Vector3, ends: PackedVector3Array) -> void:
	if off_weapon:
		return
	var c: Dictionary = conf().get("weapon", {})
	count("swing")
	if met(def, from, ends):
		count("swing_hit")
	play(main, c.get("_swing", []), from, float(c.get("gain_db", -6.0)) + float(c.get("swing_gain_db", 0.0)), c)


## A gun's spent case lands by the shooter's feet "casing_delay" seconds after the shot: a sound only,
## nothing in the world. A weapon file with "casing": false drops none.
static func _casing(main: Node, def: Dictionary, from: Vector3) -> void:
	if off_weapon or def.get("casing", true) == false:
		return
	var c: Dictionary = conf().get("weapon", {})
	var d: Array = c.get("casing_delay", [0.35, 0.5])
	var at := from + Vector3.DOWN * float(c.get("casing_drop", 1.3))
	var mw: WeakRef = weakref(main)              # (weak: main may be freed before the case lands, as a game quits)
	main.get_tree().create_timer(_rng.randf_range(float(d[0]), float(d[1]))).timeout.connect(func():
		var m = mw.get_ref()
		if m == null or not m.is_inside_tree():
			return
		count("casing")
		play(m, c.get("_casing", []), at, float(c.get("gain_db", -6.0)) + float(c.get("casing_gain_db", 0.0)), c))


# --- A body meets the ground ---------------------------------------------------------------------

## Every machine: watch `body` (a limp person's body, core/limp.gd; a limb cut off, core/figure.gd
## `sever`) for "watch_for" seconds: when it comes down faster than "speed" m/s and stops, one take for
## what it met, hard, soft or metal ("kinds"). Not again for "gap" seconds, so a tumbling body does
## not rattle. Its speed is read from where it is, so a body another machine moves counts the same.
## `what` "limb" plays "limb_gain_db" quieter. Watched again, it is watched for longer.
## The game's own clock in milliseconds: physics frames, not the wall's. A fall's speeds and its "gap" are judged in it, so a
## busy machine (physics frames late) does not stretch a bounce past "gap" and hear one fall twice (Windows run, 2026-12-24).
static func _game_ms() -> int:
	return int(Engine.get_physics_frames() * 1000 / maxi(1, Engine.physics_ticks_per_second))


static func watch(body: Node3D, what: String = "body") -> void:
	if off_fall or body == null or not body.is_inside_tree():
		return
	var c: Dictionary = conf().get("fall", {})
	var id := body.get_instance_id()
	var until := _game_ms() + int(float(c.get("watch_for", 8.0)) * 1000.0)
	if _watching.has(id):
		_watching[id]["until"] = until
		return
	var now := _game_ms()
	var st := {"body": body, "what": what, "until": until, "y": body.global_position.y, "moved": now, "vy": 0.0, "last": -1000000}
	_watching[id] = st
	var step := func(): _watch_step(id)
	st["step"] = step
	body.get_tree().physics_frame.connect(step)


static func _watch_step(id: int) -> void:
	var st: Dictionary = _watching.get(id, {})
	if st.is_empty():
		return
	var body = st["body"]
	var now := _game_ms()
	if not is_instance_valid(body) or not body.is_inside_tree() or now > int(st["until"]):
		_watching.erase(id)
		var tree := Engine.get_main_loop() as SceneTree
		if tree != null and tree.physics_frame.is_connected(st["step"]):
			tree.physics_frame.disconnect(st["step"])
		return
	var c: Dictionary = conf().get("fall", {})
	var speed := float(c.get("speed", 4.0))
	var y: float = (body as Node3D).global_position.y
	var was_vy: float = st["vy"]
	var landed := false
	if not is_equal_approx(y, float(st["y"])):
		# (a body moved by another machine moves in steps: its speed over the time since it last moved)
		var vy := (y - float(st["y"])) / maxf((now - int(st["moved"])) / 1000.0, 0.001)
		landed = was_vy < -speed and vy > -speed * float(c.get("stop", 0.3))
		st["vy"] = vy
		st["y"] = y
		st["moved"] = now
	elif was_vy < -speed and now - int(st["moved"]) > int(float(c.get("still", 0.2)) * 1000.0):
		landed = true          # (it came down and has not moved since)
		st["vy"] = 0.0
	if landed and now - int(st["last"]) >= int(float(c.get("gap", 1.5)) * 1000.0):
		st["last"] = now
		_landed(body, str(st["what"]))


static func _landed(body: Node3D, what: String) -> void:
	var c: Dictionary = conf().get("fall", {})
	var main: Node = body.get_tree().current_scene
	var at := body.global_position
	var surface := ""
	var city = main.get("city") if main != null else null
	if city != null and float(city.water_depth_at(at)) > 0.0:
		surface = "water"
	else:
		var q := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.3, at + Vector3.DOWN * float(c.get("probe", 1.2)))
		if body is CollisionObject3D:
			q.exclude = [(body as CollisionObject3D).get_rid()]
		var hit := body.get_world_3d().direct_space_state.intersect_ray(q)
		if not hit.is_empty():
			surface = Footsteps.surface_of(main, Footsteps.shape_node(hit.get("collider") as Node, int(hit.get("shape", -1))), hit["position"])
	var kind := str(c.get("kinds", {}).get(surface, c.get("kind", "hard")))
	count("bodyfall")
	count("bodyfall:" + kind)
	if what == "limb":
		count("bodyfall_limb")
	var k: Dictionary = c.get(kind, {})
	play(main, k.get("_files", []), at, float(c.get("gain_db", -6.0)) + float(k.get("gain_db", 0.0)) + (float(c.get("limb_gain_db", -8.0)) if what == "limb" else 0.0), c)
