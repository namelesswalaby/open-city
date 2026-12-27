extends Node
## One throw for every toy (docs/ideas/post_jan1_specs.md, section 5). Hold the button to charge, let
## go to throw, with spin. The host decides: a guest asks (request_throw) and sees the host's thing fly.
##
## `toys` (name -> data, given by whoever starts it: mods/base/scripts/toys.gd) says what a toy is:
##     prop, speed [least, most m/s], charge (s to full), loft (degrees), spin [least, most rad/s],
##     deep (m: a thing that sinks deeper is taken away), splash, knock, and, if it skips on water,
##     skip {min_speed, max_angle, min_spin, keep, lift, lift_least, lift_most, spin_keep, most}.
## Who holds what is shared with every machine (Net "toss": peer -> toy).

const Player := preload("res://core/player.gd")

signal thrown(thing: Node3D, by: int)

var toys: Dictionary = {}
var dir := ""                        # the mod folder the toys' sounds are in
var flying: Dictionary = {}          # host: thing's name -> its flight
var results: Array = []              # every machine: {"stone", "by", "skips", "how"}, newest last
var shown := ""                      # what this machine's thrower was last told
var fault := ""                      # tools/toss.gd --toss-break=steep|guest|late|limit
var _charge := -1.0                  # s the button has been held; -1: not held
var _label: Label
var _told := 0.0
var _own: Dictionary = {}            # fault "guest": thing -> [skips seen here, was it over the water]


func _ready() -> void:
	add_to_group("toss")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--toss-break="):
			fault = arg.get_slice("=", 1)
	var layer := CanvasLayer.new()
	layer.layer = 4
	add_child(layer)
	_label = Label.new()
	_label.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_label.position.y -= 200
	_label.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_label.add_theme_font_size_override("font_size", 22)
	_label.add_theme_color_override("font_outline_color", Color.BLACK)
	_label.add_theme_constant_override("outline_size", 6)
	layer.add_child(_label)


func holding(peer: int) -> String:
	return str((Net.shared.get("toss", {}) as Dictionary).get(peer, ""))


## Host: put a toy in a player's hand, or "" to empty it.
func give(peer: int, toy: String) -> void:
	var hands: Dictionary = (Net.shared.get("toss", {}) as Dictionary).duplicate()
	if toy == "":
		hands.erase(peer)
	else:
		hands[peer] = toy
	Net.share("toss", hands)


## The player's own button (core/player.gd _primary). True when a toy in hand took it.
func primary(p: Node3D, pressed: bool) -> bool:
	if pressed:
		if not toys.has(holding(p.peer_id)) or p.weapon != "" or p.vehicle != null or p.board != null or p.held != null or p.dead:
			return false
		_charge = 0.0
		return true
	if _charge < 0.0:
		return false
	var toy: Dictionary = toys.get(holding(p.peer_id), {})
	if not toy.is_empty() and p.vehicle == null and not p.dead:
		var aim: Vector3 = Basis(Vector3.UP, p.rotation.y) * Basis(Vector3.RIGHT, p.pitch) * Vector3.FORWARD
		request_throw.rpc_id(1, aim, clampf(_charge / float(toy["charge"]), 0.0, 1.0))
	_charge = -1.0
	_label.text = ""
	return true


func _process(delta: float) -> void:
	if _charge >= 0.0 and (Net.ui_open or holding(multiplayer.get_unique_id()) == ""):      # (a menu came up, or it left the hand)
		_charge = -1.0
		_label.text = ""
	if _charge >= 0.0:
		_charge += delta
		var toy: Dictionary = toys.get(holding(multiplayer.get_unique_id()), {})
		var share := clampf(_charge / float(toy.get("charge", 1.0)), 0.0, 1.0)
		_label.text = "Throw " + "|".repeat(1 + int(share * 19.0))
	elif _told > 0.0:
		_told -= delta
		if _told <= 0.0:
			_label.text = ""


@rpc("any_peer", "call_local", "reliable")
func request_throw(aim: Vector3, share: float) -> void:
	if not multiplayer.is_server():
		return
	var main := get_tree().current_scene
	var id: int = Net.sender()
	var key := holding(id)
	var p := main.players.get_node_or_null(str(id)) as Node3D
	if not toys.has(key) or p == null or p.dead or p.in_car or not Net.finite(aim) or not is_finite(share) or aim.length() < 0.5:
		return
	var toy: Dictionary = toys[key]
	share = clampf(share, 0.0, 1.0)
	aim = aim.normalized()
	var side := aim.cross(Vector3.UP)
	if side.length() > 0.01:
		aim = aim.rotated(side.normalized(), deg_to_rad(float(toy["loft"])))
	var chest := p.global_position + Vector3.UP * 1.35
	var at := chest + aim * 0.45
	var q := PhysicsRayQueryParameters3D.create(chest, at, 1, [(p as CollisionObject3D).get_rid()])
	if not main.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
		at = chest                       # (a wall at arm's length: it leaves from the body and hits the wall)
	var s: RigidBody3D = main.spawn_entity({"id": toy["prop"], "xform": Transform3D(Basis(Vector3.UP, atan2(aim.x, aim.z)), at), "transient": true})
	if s == null:
		return
	var spin := lerpf(float(toy["spin"][0]), float(toy["spin"][1]), share)
	if toy.has("bounce") or toy.has("friction"):      # (on land: a ball bounces, a bag does not)
		var m := PhysicsMaterial.new()
		m.bounce = float(toy.get("bounce", 0.0))
		m.friction = float(toy.get("friction", 1.0))
		s.physics_material_override = m
	s.continuous_cd = true
	s.linear_velocity = aim * lerpf(float(toy["speed"][0]), float(toy["speed"][1]), share)
	s.angular_velocity = Vector3.UP * spin
	s.last_holder = id
	s.last_held_at = Time.get_ticks_msec() / 1000.0
	s.add_collision_exception_with(p)
	get_tree().create_timer(0.5).timeout.connect(func():
		if is_instance_valid(s) and is_instance_valid(p):
			s.remove_collision_exception_with(p))
	s.contact_monitor = true
	s.max_contacts_reported = 4
	var named := str(s.name)
	flying[named] = {"node": s, "by": id, "toy": key, "spin": spin, "skips": 0, "t": 0.0, "wet": 0.0, "how": ""}
	s.body_entered.connect(func(_other): _knocked(named))
	give(id, "")
	thrown.emit(s, id)


## The water's surface at p, or -INF where there is none.
func surface(p: Vector3) -> float:
	var city: Node = get_tree().current_scene.city
	var top: float = city.water_over(p)
	if top == -INF or city.water_over(Vector3(p.x, top - 0.05, p.z)) == -INF:
		return -INF
	return top


## Host: it has touched something solid that is not under water. It knocks, and skips no more.
func _knocked(named: String) -> void:
	var f: Dictionary = flying.get(named, {})
	if f.is_empty() or f["how"] != "" or not is_instance_valid(f["node"]):
		return
	var at: Vector3 = f["node"].global_position
	var top := surface(at)
	if top == -INF or at.y > top + 0.25:
		f["how"] = "landed"
		_touch.rpc(at, f["toy"], "knock")


func _physics_process(delta: float) -> void:
	if fault == "guest" and not multiplayer.is_server():
		_count_here()
	if flying.is_empty() or not multiplayer.is_server():
		return
	for named: String in flying.keys():
		var f: Dictionary = flying[named]
		var s = f["node"]
		if not is_instance_valid(s) or s.is_queued_for_deletion() or s.holder != 0:
			_finish(named)
			continue
		f["t"] += delta
		var at: Vector3 = s.global_position
		var v: Vector3 = s.linear_velocity
		var top := surface(at)
		if f["how"] == "sank":
			f["wet"] += delta
			s.linear_velocity = v * 0.92                 # (the water holds it back)
			if f["wet"] > 0.6:
				if top - get_tree().current_scene.city.height(at.x, at.z) > float(toys[f["toy"]]["deep"]):
					s.queue_free()
				_finish(named)
		elif f["how"] == "" and top > -INF and at.y <= top + 0.04 and v.y < 0.0:
			_meet_water(f, s, v, top)
		elif (f["how"] == "landed" and v.length() < 0.5) or f["t"] > 8.0:
			_finish(named)


## Host: the thing has come down on the water: it skips, or goes in.
func _meet_water(f: Dictionary, s: RigidBody3D, v: Vector3, top: float) -> void:
	var skip: Dictionary = toys[f["toy"]].get("skip", {})
	var flat := Vector2(v.x, v.z).length()
	var steep := rad_to_deg(atan2(-v.y, flat))
	var at := s.global_position
	if not skip.is_empty() and int(f["skips"]) < int(skip["most"]) and flat >= float(skip["min_speed"]) \
			and f["spin"] >= float(skip["min_spin"]) and (steep <= float(skip["max_angle"]) or fault == "steep"):
		f["skips"] += 1
		f["spin"] *= float(skip["spin_keep"])
		var up := clampf(-v.y * float(skip["lift"]), float(skip["lift_least"]), float(skip["lift_most"]))
		s.global_position = Vector3(at.x, top + 0.05, at.z)
		s.linear_velocity = Vector3(v.x * float(skip["keep"]), up, v.z * float(skip["keep"]))
		s.angular_velocity = Vector3.UP * float(f["spin"])
		_touch.rpc(Vector3(at.x, top, at.z), f["toy"], "skip")
	else:
		f["how"] = "sank"
		s.linear_velocity = v * 0.25
		_touch.rpc(Vector3(at.x, top, at.z), f["toy"], "plop")


func _finish(named: String) -> void:
	var f: Dictionary = flying[named]
	flying.erase(named)
	_done.rpc(named, f["by"], f["skips"], f["how"])


## Every machine: the splash and the ring of a touch on water, or the knock on land.
@rpc("authority", "call_local", "reliable")
func _touch(at: Vector3, key: String, kind: String) -> void:
	var main := get_tree().current_scene
	if main == null or not toys.has(key):
		return
	var conf: Dictionary = toys[key]["knock" if kind == "knock" else "splash"]
	var stream: AudioStream = Mods.sound(dir.path_join(str(conf["sound"])))
	if stream != null:
		var voice := AudioStreamPlayer3D.new()
		voice.stream = stream
		voice.volume_db = float(conf["gain_db"])
		voice.bus = "Foley"
		voice.max_distance = 60.0
		main.add_child(voice)
		voice.global_position = at
		voice.finished.connect(voice.queue_free)
		voice.play()
	if kind == "knock":
		return
	var spray := Player.splash_spray()
	spray.amount = int(conf["drops"])
	spray.initial_velocity_max *= float(conf["speed"])
	spray.initial_velocity_min *= float(conf["speed"])
	spray.scale_amount_min = float(conf["size"])
	spray.scale_amount_max = float(conf["size"])
	main.add_child(spray)
	spray.global_position = at
	spray.emitting = true
	get_tree().create_timer(1.6).timeout.connect(spray.queue_free)
	for view in [main.get("water_view"), main.city.get("water_view")]:
		if view != null and view.has_method("ring"):     # (rings arrive with the new water)
			view.ring(at, float(conf["strength"]))
			break


@rpc("authority", "call_local", "reliable")
func _done(named: String, by: int, skips: int, how: String) -> void:
	if fault == "guest" and not multiplayer.is_server():
		skips = int(_own.get(named, [0])[0])
	results.append({"stone": named, "by": by, "skips": skips, "how": how})
	if results.size() > 32:
		results.pop_front()
	if by == multiplayer.get_unique_id():
		shown = "No skips" if skips == 0 else ("1 skip" if skips == 1 else "%d skips" % skips)
		_label.text = shown
		_told = 2.5


## The made fault: a guest that counts for itself, from the stone as it sees it.
func _count_here() -> void:
	var main := get_tree().current_scene
	for e in main.entities.get_children():
		if not str(e.get("def_id")).begins_with("base:stone_"):
			continue
		var over: bool = e.global_position.y > surface(e.global_position)
		var seen: Array = _own.get(str(e.name), [0, over])
		_own[str(e.name)] = [int(seen[0]) + (1 if bool(seen[1]) and not over else 0), over]
