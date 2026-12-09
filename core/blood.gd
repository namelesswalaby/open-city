extends Node
## Blood on the ground. The host decides where it goes; every machine draws it.
##
##   - a pool under someone lying hurt or dead, which grows for a while (under a body that
##     is bleeding: a lost limb, a cut, a laid-open trunk; and under every body that died);
##   - drips along the way of someone who walks on while bleeding, one every few metres;
##   - a splash where a part that came off lands (a severed limb or a chunk).
##
## Every number is in mods/base/gore/blood.json (a mod's own gore/blood.json is laid over
## it, key by key). The rule base:blood switches it (and nothing is spilt with base:gore
## off: "people are hurt and die in one piece"). At most "most" stand at once: the oldest
## goes first. Each lasts "lasts" seconds.
##
## Shared with every machine as "blood": a list of [number, x, y, z, size, grow, kind, age]
## (kind 0 a pool, 1 a drip, 2 a splash; age: seconds since it was spilt, when it was sent),
## so a guest and a late joiner see the same pools, at the same size.
##
## The look is a plain stand-in for now: a flat disc of the file's "look" colour, a little
## above the ground. (For whoever draws it better: `shown` maps each number to its node.)
##
## For script mods (host): get_tree().current_scene.blood.spill(at, size, grow, kind)

const Look := preload("res://core/look.gd")

const POOL := 0
const DRIP := 1
const SPLASH := 2

var main: Node
var conf: Dictionary = {}
var pools: Array = []              # host: the list as shared (see above), oldest first; its "age" is "born" on the host (seconds)
var shown: Dictionary = {}         # every machine: number -> {node, size, grow, born (this machine's clock)}
var stats := {"pool": 0, "drip": 0, "splash": 0, "dropped": 0, "expired": 0}    # host: what was spilt, and what the cap took away
var guest_seen: Dictionary = {}    # host: peer -> [pools that guest shows, the newest number it has] (only while a test asks)
var _seq := 0
var _wait := 0.0
var _dirty := false
var _under: Dictionary = {}        # host: a body's instance id -> [the pool's number, where it was spilt]
var _walked: Dictionary = {}       # host: a body's instance id -> where it last dripped
var _pieces: Dictionary = {}       # host: a loose piece's instance id -> when it was first seen
var _mesh: CylinderMesh
var _mat: ShaderMaterial


func setup(m: Node) -> void:
	main = m
	name = "Blood"
	for id in Mods.data("gore"):
		if str(id).get_slice(":", 1) == "blood":
			var more: Dictionary = Mods.data("gore")[id]
			for k in more:
				conf[k] = more[k]
	_mesh = CylinderMesh.new()
	_mesh.top_radius = 1.0
	_mesh.bottom_radius = 1.0
	_mesh.height = 0.004
	_mesh.radial_segments = 14
	_mesh.rings = 1
	_mat = Look.mat(str(_look().get("colour", "#5a0606")), {"rough": float(_look().get("roughness", 0.25))})      # (the game's own look, as every object has)
	Net.shared_changed.connect(func(key, value):
		if key == "blood":
			_show(value))
	Rules.changed.connect(func(id, _value):
		if (id == "base:blood" or id == "base:gore") and multiplayer.is_server() and not on():
			clear())


func _look() -> Dictionary:
	return conf["look"] if conf.get("look") is Dictionary else {}


func _part(key: String) -> Dictionary:
	return conf[key] if conf.get(key) is Dictionary else {}


## Is blood spilt at all?
func on() -> bool:
	return bool(Rules.get_value("base:blood", true)) and bool(Rules.get_value("base:gore", true))


func most() -> int:
	return int(conf.get("most", 64))


## Host: spill blood at a point on the ground. Returns its number, or -1.
func spill(at: Vector3, size: float, grow: float, kind: int) -> int:
	if not multiplayer.is_server() or not on() or size <= 0.0:
		return -1
	_seq += 1
	pools.append([_seq, at.x, at.y, at.z, size, maxf(grow, 0.0), kind, _now()])
	stats[["pool", "drip", "splash"][clampi(kind, 0, 2)]] += 1
	while pools.size() > most():
		pools.pop_front()
		stats["dropped"] += 1
	_dirty = true
	return _seq


## Host: take every pool away (the rule was switched off).
func clear() -> void:
	pools.clear()
	_under.clear()
	_walked.clear()
	_dirty = true
	_send()


## Host: the ground under a point, or null where there is none near. `skip`: a body to see through.
func ground_under(at: Vector3, skip: Node = null) -> Variant:
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.4, at + Vector3.DOWN * float(conf.get("reach_down", 3.0)))
	q.collision_mask = 1
	var skips: Array = []
	if skip is CollisionObject3D:
		skips.append(skip.get_rid())
	for p in main.players.get_children():          # (people are not the ground)
		if p is CollisionObject3D:
			skips.append(p.get_rid())
	q.exclude = skips
	var hit: Dictionary = space.intersect_ray(q)
	if hit.is_empty() or hit.collider.is_in_group("npcs"):
		return null
	return hit.position


func _physics_process(delta: float) -> void:
	if main == null or not multiplayer.is_server() or not on():
		return
	_wait -= delta
	if _wait > 0.0:
		return
	_wait = float(conf.get("every", 0.5))
	var now := _now()
	# Old blood dries up and goes.
	var lasts := float(conf.get("lasts", 240.0))
	while not pools.is_empty() and now - float(pools[0][7]) > lasts:
		pools.pop_front()
		stats["expired"] += 1
		_dirty = true
	var seen: Dictionary = {}
	for body in get_tree().get_nodes_in_group("npcs"):
		if body is Node3D and not body.is_queued_for_deletion():
			if body.get("robot") is Dictionary and not (body.robot as Dictionary).is_empty():
				continue                 # (a robot has no blood: core/robot.gd)
			var bleeding: bool = float(body.get("bleed")) > 0.0 or (float(body.get("cut")) > 0.0 and float(body.get("cut_left")) > 0.0)
			_body(body, bool(body.get("dead")), bool(body.get("limp")), bleeding, body.get("figure"), seen)
	var combat: Node = main.get("combat")
	if combat != null:
		for p in main.players.get_children():
			if p.get("in_car") == true:
				continue
			var peer: int = int(p.get("peer_id"))
			var bleeding: bool = combat._bleed.has(peer) or combat._cuts.has(peer)
			_body(p, combat._dead.has(peer), false, bleeding, p.get("figure"), seen)
	for k in _under.keys():
		if not seen.has(k):
			_under.erase(k)
	for k in _walked.keys():
		if not seen.has(k):
			_walked.erase(k)
	_splashes(now)
	if _dirty:
		_send()


## Host: one person's blood this look: a pool under them if they lie hurt or dead, drips if
## they walk on while bleeding.
func _body(body: Node3D, dead: bool, lying: bool, bleeding: bool, fig, seen: Dictionary) -> void:
	var k := body.get_instance_id()
	seen[k] = true
	var at := body.global_position
	var pulped: bool = fig != null and is_instance_valid(fig) and bool(fig.get("pulped"))
	var opened: bool = fig != null and is_instance_valid(fig) and fig.get("opened") is Array and not fig.opened.is_empty()
	if dead or (lying and bleeding):
		var pool := _part("pool")
		var was = _under.get(k)
		var speed = body.get("linear_velocity") if body is RigidBody3D else body.get("velocity")
		var still: bool = not (speed is Vector3) or (speed as Vector3).length() <= float(pool.get("still", 0.4))      # (not while they are still falling or sliding)
		if still and (was == null or (was[1] as Vector3).distance_to(at) > float(pool.get("moved", 1.0))):
			var ground = ground_under(at, body)
			if ground != null:
				var size := float(pool.get("size", 0.9))
				if pulped:
					size = float(pool.get("size_blown_apart", 1.6))
				elif opened:
					size = float(pool.get("size_opened", 1.2))
				elif not bleeding and dead:
					size = float(pool.get("size_dead", 0.7))
				_under[k] = [spill(ground, size, float(pool.get("grow", 25.0)), POOL), at]
		_walked.erase(k)
		return
	_under.erase(k)
	if not bleeding:
		_walked.erase(k)
		return
	var drip := _part("drip")
	var last = _walked.get(k)
	if last == null:
		_walked[k] = at
	elif (last as Vector3).distance_to(at) >= float(drip.get("every", 0.8)):
		_walked[k] = at
		var ground = ground_under(at, body)
		if ground != null:
			spill(ground, float(drip.get("size", 0.08)), float(drip.get("grow", 0.3)), DRIP)


## Host: a splash where a part that came off comes to rest (or lands, if it never quite does).
func _splashes(now: float) -> void:
	var splash := _part("splash")
	var seen: Dictionary = {}
	for piece in get_tree().get_nodes_in_group("debris"):
		if not (piece is RigidBody3D) or not piece.has_meta("blood") or piece.has_meta("splashed"):
			continue
		var k := piece.get_instance_id()
		seen[k] = true
		var first := float(_pieces.get_or_add(k, now))
		var age := now - first
		if age < float(splash.get("after", 0.3)):
			continue
		if piece.linear_velocity.length() > float(splash.get("settled", 0.8)) and age < float(splash.get("give_up", 4.0)):
			continue
		piece.set_meta("splashed", true)
		var ground = ground_under(piece.global_position)
		if ground != null:
			spill(ground, float(splash.get("size", 0.35)), float(splash.get("grow", 0.4)), SPLASH)
	for k in _pieces.keys():
		if not seen.has(k):
			_pieces.erase(k)


## Host: tell every machine (at most once a look).
func _send() -> void:
	_dirty = false
	var now := _now()
	var out: Array = []
	for p in pools:
		out.append([p[0], p[1], p[2], p[3], p[4], p[5], p[6], now - float(p[7])])
	Net.share("blood", out)


## Every machine: the host's list, drawn.
func _show(list: Array) -> void:
	var now := _now()
	var keep: Dictionary = {}
	var lift := float(_look().get("lift", 0.012))
	for p in list:
		var n := int(p[0])
		keep[n] = true
		if shown.has(n):
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = _mesh
		mi.material_override = _mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		mi.global_position = Vector3(float(p[1]), float(p[2]) + lift + float(n % 8) * 0.0008, float(p[3]))      # (a hair apart, so two that overlap do not flicker)
		shown[n] = {"node": mi, "size": float(p[4]), "grow": float(p[5]), "born": now - float(p[7]), "kind": int(p[6])}
		_size_of(shown[n], now)
	for n in shown.keys():
		if not keep.has(n):
			(shown[n]["node"] as Node).queue_free()
			shown.erase(n)


func _process(_delta: float) -> void:
	if shown.is_empty():
		return
	var now := _now()
	for n in shown:
		var s: Dictionary = shown[n]
		if now - float(s["born"]) <= float(s["grow"]) + 0.5:
			_size_of(s, now)


func _size_of(s: Dictionary, now: float) -> void:
	var r := radius_of(s, now)
	(s["node"] as Node3D).scale = Vector3(maxf(r, 0.005), 1.0, maxf(r, 0.005))


## How wide a pool is now (its radius, metres): it spreads fast at first and slows (a square root).
func radius_of(s: Dictionary, now: float = -1.0) -> float:
	if now < 0.0:
		now = _now()
	var grow := float(s["grow"])
	var f := 1.0 if grow <= 0.0 else clampf((now - float(s["born"])) / grow, 0.0, 1.0)
	return float(s["size"]) * 0.5 * sqrt(f)


## For tests: how many pools this machine shows within `within` metres (level) of a point,
## of a kind (or any kind with -1).
func count_near(at: Vector3, within: float, kind: int = -1) -> int:
	var n := 0
	for k in shown:
		var s: Dictionary = shown[k]
		var p: Vector3 = (s["node"] as Node3D).global_position
		if (kind < 0 or int(s["kind"]) == kind) and Vector2(p.x - at.x, p.z - at.z).length() <= within:
			n += 1
	return n


## For tests: the newest number this machine shows (0 for none).
func newest() -> int:
	var best := 0
	for k in shown:
		best = maxi(best, int(k))
	return best


## A guest tells the host what it shows (only the test tool asks it to).
@rpc("any_peer", "call_remote", "reliable")
func report_seen(count: int, last: int) -> void:
	if multiplayer.is_server():
		guest_seen[multiplayer.get_remote_sender_id()] = [count, last]


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
