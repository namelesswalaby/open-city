extends Node
## A car knocks a street thing loose (docs/objects.md section 4; card B02). Which kinds: "kinds" in
## mods/base/knocked/loose.json. How fast: the thing's own "loose_at" (core/kinds.gd). Under it the
## thing stops the car, as ever. The host decides; it goes the broken fence's way (core/city.gd
## break_thing: one table everyone is told, left out of a square built later), and one loose prop of the
## same model and mass is made where it stood, with the car's speed. It does not come back by itself.
##
## A street thing has no node of its own: a square's still body "Street" holds a box for each. Which one a
## car touched is read from where the box stands, against the square's own list (city.street_things),
## so nothing new is kept in a square's file and no kept square goes stale.

const Kinds := preload("res://core/kinds.gd")
const LOOSE := "_knocked"            # the loose twin's id: "base:sign_knocked"
const NEAR := 0.06                   # m: a box is a thing's when it stands this close to where the list puts it

static var broke := ""               # --knock-break=rule|back|guest|box|made|deaf (tools/knock.gd: must FAIL)
var city: Node
var main: Node
var told := {"asked": 0, "stopped": 0, "loose": 0, "list_ms_most": 0.0, "swap_ms_most": 0.0}      # for the check
var _lists: Dictionary = {}          # square -> its street things
var _boxes: Dictionary = {}          # kind -> where its boxes' middles are, in its own metres


func setup(m: Node, c: Node) -> void:
	main = m
	city = c
	main.entities.child_entered_tree.connect(_hear)


## Host: hear every touch of every car, shape by shape (a car's own body_entered names only the body, and a
## square's signs, bins and benches share one).
func _hear(e: Node) -> void:
	if str(e.get("def_id")).ends_with(LOOSE) and is_instance_valid(_own) and not _own._excepted.has(e):
		_own.add_collision_exception_with(e)     # (a guest's own car passes light loose things, but looks for new ones every 15 steps only: core/vehicle.gd _step_aside. This one lies right before its nose)
		_own._excepted.append(e)
	if e is RigidBody3D and e.has_method("_on_touched"):
		(func():
			if is_instance_valid(e) and multiplayer.is_server():
				e.body_shape_entered.connect(func(_rid, other, theirs, _ours): _met(e, other, theirs))).call_deferred()


## A guest at the wheel: its own machine moves its car, and the host's word that a post is down comes a
## moment after the touch. Without this the car stood still against it for that moment (6.7 to 0.4 m/s).
## Its touch is heard here too; the box lets it through at once, and stands again if the host does not agree.
const AGREE := 1.5                 # s the host has to say so
var _own: RigidBody3D = null
var _own_vel := Vector3.ZERO       # the car's speed the step before
var _let := {}                     # "x,z,n" -> [its box, until when (ms)]

func _physics_process(_delta: float) -> void:
	if not multiplayer.has_multiplayer_peer():
		return
	if multiplayer.is_server():
		var began := Time.get_ticks_usec()
		var cars := get_tree().get_nodes_in_group("vehicles")
		for car in cars:
			if car is RigidBody3D and _full(car):
				var vel := _came_at(car)
				for it: Array in _against(car, vel):
					told["looked_up"] = int(told.get("looked_up", 0)) + 1
					car._last_vel = vel
					if it[0].has_method("rammed"):
						if it[0].health > 0.0 and vel.length() >= float(Mods.data("street").get(it[0].thing_id, {}).get("breaks", {}).get("rammed", INF)):
							car._on_touched(it[0])
					else:
						_met(car, it[0], it[1])
		told["ask_us"] = float(told.get("ask_us", 0.0)) * 0.99 + (Time.get_ticks_usec() - began) * 0.01      # (for the check: what asking every car costs a step, a running mean)
		told["ask_cars"] = cars.size()
		return
	for key: String in _let.keys():
		if Time.get_ticks_msec() > int(_let[key][1]):
			if is_instance_valid(_let[key][0]) and not city.broken_things.has(key):
				_let[key][0].disabled = false
			_let.erase(key)
	var me = main.local_player()
	var car = me.vehicle if me != null else null
	if not is_instance_valid(car) or not car is RigidBody3D or not car.get("predicting") or broke == "guest":
		car = null
	if car != _own:
		if is_instance_valid(_own):
			_own.body_shape_entered.disconnect(_own_met)
			_own.contact_monitor = false
		_own = car
		if car != null:
			car.contact_monitor = true
			car.max_contacts_reported = 16
			car.body_shape_entered.connect(_own_met)
	if car != null:
		if _full(car):
			var vel: Vector3 = _own_vel if _own_vel.length() > car.linear_velocity.length() else car.linear_velocity
			for it: Array in _against(car, vel):
				if not it[0].has_method("rammed"):
					_let_through(thing_of(it[0], it[1]), it[0].shape_owner_get_owner(it[0].shape_find_owner(it[1])), vel)
		_own_vel = car.linear_velocity


func _own_met(_rid: RID, other: Node, shape: int, _ours: int) -> void:
	if other == null or not other is StaticBody3D or not String(other.name).begins_with("Street"):
		return
	var t := thing_of(other, shape)
	if not t.is_empty():
		_let_through(t, (other as StaticBody3D).shape_owner_get_owner((other as StaticBody3D).shape_find_owner(shape)), _own_vel)


func _let_through(t: Array, box: Node, vel: Vector3) -> void:
	if box == null or _let.has(t[0]) or not comes_loose(t[1]) or vel.length() < float(Kinds.of("street/" + t[1]).get("loose_at", INF)):
		return
	box.set_deferred("disabled", true)
	_let[t[0]] = [box, Time.get_ticks_msec() + int(AGREE * 1000.0)]
	_own.linear_velocity = keeps(_own, t[1], vel)
	told["let"] = int(told.get("let", 0)) + 1


## A car is told of 16 touches at the most. With its belly on a kerb or a rise the ground takes all 16, and the post it
## runs into is not among them: it stood still against a sign it should have taken down (measured: 22 touches at that sign,
## 36 at 9 m/s). So while a car's list is full, the physics is asked what its body rests against. Nothing is asked of any other car.
static func _full(car: RigidBody3D) -> bool:
	if broke == "deaf" or car.freeze or car.sleeping or not car.contact_monitor:
		return false
	var on := PhysicsServer3D.body_get_direct_state(car.get_rid())
	return on != null and on.get_contact_count() >= car.max_contacts_reported


## The speed it came with: the post may have stopped it in the last step.
static func _came_at(car: RigidBody3D) -> Vector3:
	var out := car.linear_velocity
	for v: Vector3 in car._vel_ring.slice(-3):
		if v.length() > out.length():
			out = v
	return out


## What this car's body rests against, from the physics itself: [[body, shape], ...], only what may give way: a square's
## still things, and a wooden fence (core/street_piece.gd).
func _against(car: RigidBody3D, vel: Vector3) -> Array:
	var box := BoxShape3D.new()
	box.size = (car.body_size as Vector3) + Vector3.ONE * 0.12
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.transform = car.global_transform * Transform3D(Basis(), Vector3(0, float(Mods.defs.get(str(car.def_id), {}).get("body_at", 0.25)) + car.body_size.y * 0.5, 0))
	q.collision_mask = car.collision_mask
	q.exclude = [car.get_rid()]
	var out: Array = []
	for hit in car.get_world_3d().direct_space_state.intersect_shape(q, 48):
		var other = hit["collider"]
		if not other is StaticBody3D:
			continue
		if other.has_method("rammed"):
			out.append([other, int(hit["shape"])])
		elif String(other.name).begins_with("Street"):
			var t := thing_of(other, int(hit["shape"]))
			if not t.is_empty() and vel.dot((t[2] as Transform3D).origin - car.global_position) > 0.0:      # (not what it leaves behind)
				out.append([other, int(hit["shape"])])
	return out


## What a car keeps of its speed when it takes the thing along (both go on together).
static func keeps(car: RigidBody3D, id: String, vel: Vector3) -> Vector3:
	return vel * (car.mass / (car.mass + float(Kinds.of("street/" + id)["mass"])))


func _met(car: Node, other: Node, shape: int) -> void:
	if other == null or not other is StaticBody3D or not String(other.name).begins_with("Street"):
		return
	var kept = touched(car, other, shape, car._last_vel, int(car.driver_id))
	if kept == null:
		return
	# As a broken fence leaves it (core/vehicle.gd, _on_touched): it drives on, and this was no crash.
	car.linear_velocity = kept
	car._last_vel = kept
	car._vel_ring.clear()
	car.stats_rammed += 1
	if car._touch_from == null:
		car._bumped = 0


## Every machine, once the mods are read: a hidden prop for each kind that comes loose. A street kind's file
## does not say which mod it is from; its id does. (Asked of the file, the folder was "" and the model was
## not found: from 0.1.963 a knocked sign was a grey box, 1 m each way.) A kind whose model is not there gets
## none, is said once, and stays standing: never a stand-in box in the road.
static func add_props() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--knock-break="):
			broke = a.get_slice("=", 1)
	for id: String in kinds():
		var from: Dictionary = Mods.data("street").get(id, {})
		if from.is_empty() or Mods.defs.has(id + LOOSE):
			continue
		var rec: Dictionary = Kinds.of("street/" + id)
		var mod := id.get_slice(":", 0)
		var dir: String = Mods.dir_of(mod)
		var model := str(from.get("model", ""))
		if model.contains(":"):               # (another mod's, as the street draws it: core/square.gd, model_path)
			dir = Mods.dir_of(model.get_slice(":", 0))
			model = model.get_slice(":", 1)
		if broke == "box":
			dir = ""
		elif model == "" or dir == "" or not FileAccess.file_exists(dir.path_join(model)):
			_cannot(id, "its model %s is not there" % str(from.get("model", "(none named)")))
			continue
		var def := {"id": id + LOOSE, "kind": "prop", "hidden": true, "mod": mod, "mod_dir": dir,
			"name": from.get("name", id), "model": model, "mass": rec.get("mass", 10.0), "made_of": rec.get("made_of", ""),
			"seen_to": from.get("seen_to", 0.0), "grabbable": float(rec.get("mass", 10.0)) <= 30.0}
		Mods.defs[id + LOOSE] = def


static var cannot := {}              # kind -> why it does not come loose though it is on the list

static func _cannot(id: String, why: String) -> void:
	if not cannot.has(id):
		cannot[id] = why
		push_error("%s cannot be knocked loose: %s. It stays standing." % [id, why])


## Is this kind on the list, and can its loose one be made?
func comes_loose(id: String) -> bool:
	if not kinds().has(id) or not Mods.defs.has(id + LOOSE):
		return false
	if city.street_mesh(id) == null:       # (the file is there and cannot be read: nothing of it is drawn standing either)
		_cannot(id, "its model cannot be read")
		return false
	return true


static func kinds() -> Array:
	var out: Array = []
	for key: String in Mods.data("knocked"):
		for id in Mods.data("knocked")[key].get("kinds", []):
			if not out.has(str(id)):
				out.append(str(id))
	return out


## A square's street things in their order: "xform" in the square's own metres, as its boxes are, and "world".
func things(k: Vector2i) -> Array:
	if not _lists.has(k):
		var a := Time.get_ticks_usec()
		if _lists.size() > 80:
			_lists.clear()
		var o: Vector3 = city.origin(k)
		var list: Array = city.street_things(k)
		for t: Dictionary in list:
			t["world"] = (t["xform"] as Transform3D).translated(o)
		_lists[k] = list
		told["list_ms_most"] = maxf(told["list_ms_most"], (Time.get_ticks_usec() - a) / 1000.0)
	return _lists[k]


func _middles(id: String) -> Array:
	if not _boxes.has(id):
		var out: Array = []
		for s in Mods.data("street").get(id, {}).get("solid", []):
			var size: Array = s.get("size", [0.4, 1.0, 0.4])
			var pos: Array = s.get("pos", [0, float(size[1]) * 0.5, 0])
			out.append(Vector3(pos[0], pos[1], pos[2]))
		_boxes[id] = out
	return _boxes[id]


## The square whose own still body this is, or null.
func _square_of(body: Node):
	if body == null or not body is StaticBody3D or not String(body.name).begins_with("Street"):
		return null
	var root := body.get_parent()
	var near: Vector2i = root.get_meta("square", Vector2i(1 << 20, 0))
	if near.x != 1 << 20:
		return near
	for k: Vector2i in city.cells:
		if city.cells[k].get("root") == root:
			root.set_meta("square", k)
			return k
	return null


## The thing one of the body's shapes belongs to: [key, kind, where in the world], or [].
func thing_of(body: Node, shape: int) -> Array:
	var k = _square_of(body)
	if k == null or shape < 0:
		return []
	var cs = (body as StaticBody3D).shape_owner_get_owner((body as StaticBody3D).shape_find_owner(shape))
	if not cs is CollisionShape3D:
		return []
	var at: Vector3 = (cs as CollisionShape3D).transform.origin
	var list := things(k)
	for n in list.size():
		var xf: Transform3D = list[n]["xform"]
		if absf(xf.origin.x - at.x) > 6.0 or absf(xf.origin.z - at.z) > 6.0:
			continue
		for m: Vector3 in _middles(list[n]["id"]):
			if (xf.orthonormalized() * m).distance_to(at) < NEAR:
				return ["%d,%d,%d" % [k.x, k.y, n], str(list[n]["id"]), list[n]["world"]]
	return []


## Host: `car`, going `vel` the step before, touched shape `shape` of `body`. The speed it keeps, or null
## if the thing stands (and the touch is an ordinary one).
func touched(car: RigidBody3D, body: Node, shape: int, vel: Vector3, by: int):
	if not multiplayer.is_server() or broke == "rule":
		return null
	var t := thing_of(body, shape)
	if t.is_empty() or city.broken_things.has(t[0]) or not comes_loose(t[1]):
		return null
	told["asked"] += 1
	var rec: Dictionary = Kinds.of("street/" + t[1])
	if vel.length() < float(rec.get("loose_at", INF)):
		told["stopped"] += 1
		return null
	var a := Time.get_ticks_usec()
	var on := keeps(car, t[1], vel)
	city.break_thing(t[0], by, t[1], (t[2] as Transform3D).origin)
	var half := float(rec["box"][1]) * 0.5
	var xf: Transform3D = (t[2] as Transform3D).orthonormalized()
	xf.origin += xf.basis.y * (half + 0.03)
	var twin: Node = main._server_spawn({"id": t[1] + LOOSE, "xform": xf, "knocked": t[0]}, by)
	if twin is RigidBody3D:
		twin.linear_velocity = on + Vector3.UP * minf(on.length() * 0.12, 2.5)
		twin.angular_velocity = Vector3.UP.cross(on.normalized()) * minf(on.length() * 0.35, 6.0)      # (its top falls the way the car goes)
		twin.add_collision_exception_with(car)
		_clear_of(twin, car)
	told["loose"] += 1
	told["log"] = told.get("log", []) + ["%s at %s by %s at %.1f m/s (driver %d, traffic %s)" % [t[0], (t[2] as Transform3D).origin.round(), car.name, vel.length(), int(car.driver_id), car.autopilot]]
	_tell_people((t[2] as Transform3D).origin, by, car)
	told["swap_ms_most"] = maxf(told["swap_ms_most"], (Time.get_ticks_usec() - a) / 1000.0)
	return on


## The car that knocked it down passes it until the two are clear of each other. (Let go after 0.6 s, a
## car rolling on caught it up, wedged on it and stood still: 5.7 to 0.9 m/s on 11 kg.)
func _clear_of(twin: RigidBody3D, car: RigidBody3D) -> void:
	var reach: float = (car.body_size as Vector3).length() * 0.5 + 2.0
	while true:
		await get_tree().create_timer(0.5).timeout
		if not is_instance_valid(twin) or not is_instance_valid(car):
			return
		if twin.global_position.distance_to(car.global_position) > reach:
			twin.remove_collision_exception_with(car)
			return


## Host: whoever is near and sees it looks round, or steps back from it (reactions.json "thing_knocked").
func _tell_people(at: Vector3, by: int, car: Node3D) -> void:
	for n in get_tree().get_nodes_in_group("npcs"):
		if n.has_method("saw_knocked") and n.global_position.distance_to(at) < 40.0:
			n.saw_knocked(at, by, car)


## Every machine: the sound of what it is made of breaking off (mods/base/materials/, "break"; a file to swap).
func _sound(id: String, at: Vector3) -> void:
	var mat: Dictionary = Kinds.materials().get(str(Kinds.of("street/" + id).get("made_of", "")), {})
	var file := str(mat.get("sounds", {}).get("break", ""))
	if file == "" or DisplayServer.get_name() == "headless" and not OS.get_cmdline_user_args().has("--knock"):
		return
	var path := str(mat.get("mod_dir", Mods.dir_of("base"))).path_join(file)
	var stream: AudioStream = Mods.sound(path) if FileAccess.file_exists(path) or ResourceLoader.exists(path) else null
	if stream == null:
		return
	told["heard"] = int(told.get("heard", 0)) + 1
	var heard: Dictionary = {}
	for key: String in Mods.data("knocked"):
		heard.merge(Mods.data("knocked")[key].get("heard", {}), true)
	var p := AudioStreamPlayer3D.new()
	p.stream = stream
	p.unit_size = float(heard.get("loudness", 9.0))
	p.max_distance = float(heard.get("within", 90.0))
	p.pitch_scale = randf_range(0.94, 1.06)
	add_child(p)
	p.global_position = at
	p.finished.connect(p.queue_free)
	p.play()


## Every machine, a square just put back from its kept file: what was knocked down in it since stays down.
func take_out_of(k: Vector2i, rows: Dictionary) -> void:
	told["from_file"] = told.get("from_file", {})
	told["from_file"][k] = true
	var head := "%d,%d," % [k.x, k.y]
	for key: String in city.broken_things:
		if key.begins_with(head) and not rows.has(key):
			take_out(key, true)


## Every machine: take the thing out of its square, if the square is built here.
func take_out(key: String, _quiet := false) -> void:
	if broke == "back" and _quiet:
		return
	var p := key.split(",")
	if p.size() != 3 or int(p[2]) < 0:
		return
	var k := Vector2i(int(p[0]), int(p[1]))
	var cell: Dictionary = city.cells.get(k, {})
	var root = cell.get("root")
	if root == null:                         # (being built, or put back from its file: not in sight yet)
		root = cell.get("building", {}).get("root")
	var body: Node = root.get_node_or_null("Street") if root != null else null
	var list := things(k)
	if body == null or int(p[2]) >= list.size():
		return
	var id := str(list[int(p[2])]["id"])
	var xf: Transform3D = list[int(p[2])]["xform"]
	for cs in body.get_children():
		if cs is CollisionShape3D:
			for m: Vector3 in _middles(id):
				if (xf.orthonormalized() * m).distance_to((cs as CollisionShape3D).transform.origin) < NEAR:
					cs.queue_free()
	if not _quiet:
		_sound(id, (list[int(p[2])]["world"] as Transform3D).origin)
	var copies := body.get_node_or_null(NodePath(id.get_slice(":", 1))) as MultiMeshInstance3D
	if copies == null:
		return
	for i in copies.multimesh.instance_count:      # (headless keeps no copies' places: nothing is drawn there either)
		if copies.multimesh.get_instance_transform(i).origin.distance_to(xf.origin) < NEAR:
			copies.multimesh.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ZERO), xf.origin))
			return
