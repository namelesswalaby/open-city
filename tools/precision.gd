extends Node
## Measure: does the game shake or drift far from the map's middle? (Godot keeps a place as three
## 32-bit numbers. Their smallest step grows with the distance: 0.06 mm at 0.5 km, 1 mm past 8 km.)
##     -- --host --precision --map=base:region                      the short run (SHORT below)
##     ... --precision-all                                          every place, for the table
##     ... --precision-places=made_spawn,made_corner                only these (with their spawn: it is what the rest are judged against)
##     with --fixed-fps 60 before the `--` when no guest is there: the same steps, faster than the clock
##     host with --precision-guest, and a guest  -- --join=127.0.0.1 --precision --map=base:region
## At each place, on a made level floor (the same floor, turned 30 degrees off the map's axes, 240 m up) or on
## the map's own ground, each machine measures its OWN person and car:
##   parked   60 s: an empty sedan as the game leaves it (it is put to sleep) and one kept awake: the spread
##            of the body's place and of the worst wheel's (mm). The second creeps, on a slope most, wherever it stands:
##            only its shake is judged
##   walk     50 m straight at a walk, seen from behind; 50 m back in first person with a pistol. The body off its
##            own straight line (wobble) and off the way it was pointed (drift), the feet off where the
##            limbs put them, the camera off a smooth path beside the body (mm)
##   drive    at the wheel, standing 6 s (hands off; the handbrake on a road, which slopes); then 30 m/s, the view from behind 4 s and from the seat 3 s: the height and
##            the heading off a smooth line (a mean of 15 steps; mm, degrees)
##   step     the numbers' spacing at that place, computed, and the smallest change seen
##   screen   what single precision does to the picture. A headless run draws nothing, so the sums the graphics card
##            would do are done here in the same 32-bit numbers (the camera's inverse as render_scene_data_rd.cpp makes
##            it, times each thing's own matrix) and compared with the same view worked out without a large
##            number in it (from each node's place in its parent). The difference, in pixels at 1080 lines, is how
##            far a thing is drawn from where it should be, and its change from frame to frame is the shake.
##            It is worked out twice: each sum rounded at every step (this is judged), and as a card does it that
##            multiplies and adds in one rounding. NOT in it: shaders that use world places, shadows, MSAA, an eye.
## The verdict, (E): no thing near the camera shakes more than SHAKE_PX from one frame to the next (99 frames of
## 100), beyond what it does at the spawn; and height, heading and the parked car stay inside MOVE_MM and TURN_DEG beyond it.
## Made faults: --precision-break=far  every made floor but the spawn's stands eight times farther out (the 4 km one at 32): with
## --precision-places=made_spawn,made_4km, which passes as it is, it must FAIL, the walker seen from behind too
## Ends PRECISION: PASS or PRECISION: FAIL (n).

const HIGH := 240.0               # the made floor's top
const YAW := PI / 6.0             # its heading
const SPEED := 30.0
const PARK_S := 60.0
const SHAKE_PX := 1.0             # (E)
const MOVE_MM := 5.0              # (E)
const TURN_DEG := 0.1             # (E)
const LINES := 1080.0
const SHORT := ["made_spawn", "made_oxgate", "made_corner"]
const RUN := 280.0                # metres of clear ground a place needs

## made: a floor at x, z. real: a straight road from a to b (the ground clear for RUN from 30 m past a).
const PLACES := {
	"made_spawn": {"at": [-200.0, -559.0]},
	"made_2km": {"at": [-1414.0, 1414.0]},
	"made_4km": {"at": [-2828.0, 2828.0]},
	"made_5km": {"at": [-3900.0, 3900.0]},
	"made_6km": {"at": [-4400.0, 4400.0]},
	"made_8km": {"at": [-5657.0, 5657.0]},
	"made_oxgate": {"at": [-6850.0, 6750.0]},
	"made_10km_x": {"at": [9900.0, 1500.0]},
	"made_12km": {"at": [8500.0, 8500.0]},
	"made_corner": {"at": [9850.0, 10200.0]},
	"real_spawn": {"a": [-150.0, -550.0], "b": [250.0, -950.0]},
	"real_oxgate": {"a": [-6650.0, 6750.0], "b": [-7050.0, 6750.0]},
	"real_link": {"a": [-7100.0, 6810.0], "b": [-7600.0, 7410.0]},
	"real_corner": {"a": [-9720.0, -9905.0], "b": [-9240.0, -9549.0]},   # (the old highway's far end; the fields there step 0.6 m and more every few metres)
}

var main: Node
var me: Node3D
var fault := ""
var rows: Array = []
var _their: Dictionary = {}        # host: the guest's row for the place under way
var _go: Dictionary = {}           # guest: the place to measure next
var _names: Array = []             # the cars made for this machine
var _ready_peer := false
var _over := false
var judged := false
var ended_by := ""
var _met := ""
var longest := 0.0                 # the longest clear stretch met in a search

var mode := ""                     # what is being sampled
var parked: Array = []             # [car, wheels, lo, hi (one per point, body first)]
var walk: Array = []
var drive: Array = []
var view: Dictionary = {}          # name -> [[x, y pixels off, mm off], ...]
var _tick := 0
var _tick_seen := -1


func _ready() -> void:
	name = "Precision"
	process_priority = 1000
	process_physics_priority = 1000


func run(m: Node) -> void:
	main = m
	var want: Array = SHORT.duplicate()
	for arg in OS.get_cmdline_user_args():
		if arg == "--precision-all":
			want = PLACES.keys()
		elif arg.begins_with("--precision-places="):
			want = Array(arg.get_slice("=", 1).split(","))
		elif arg.begins_with("--precision-break="):
			fault = arg.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	Net.no_capture = true
	me.make_view()
	me.idle_cam.set_process(false)          # (nobody touches a key here: after a minute it would take the view)
	if not multiplayer.is_server():
		await _guest()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging", "base:fall_harm"]:
		Rules.set_value(rule, 0)
	var guest := 0
	if OS.get_cmdline_user_args().has("--precision-guest"):
		for i in 180:
			if _ready_peer and not multiplayer.get_peers().is_empty():
				guest = multiplayer.get_peers()[0]
				break
			await _wait(0.5)
		if guest == 0:
			print("PRECISION FAIL: no guest came")
			print("PRECISION: FAIL (1)")
			main.quit_quietly(1)
			return
	for id: String in want:
		var p: Dictionary = await _place(id)
		if p.is_empty():
			print("PRECISION %s: no clear level ground found, not measured" % id)
			rows.append({"id": id, "who": "host", "bad": "no ground"})
			continue
		_their = {}
		var cars: Array = [_make_cars(p, 0)]
		if guest != 0:
			cars.append(_make_cars(p, 1))
			_do.rpc_id(guest, p, cars[1].map(func(c: Node) -> String: return String(c.name)))
		var row: Dictionary = await _measure(p, cars[0], 0)
		row["id"] = id
		row["who"] = "host"
		_tell(row)
		if guest != 0:
			for i in 240:
				if not _their.is_empty():
					break
				await _wait(0.5)
			if _their.is_empty():
				_their = {"id": id, "bad": "nothing came back"}
			_their["who"] = "guest"
			_tell(_their)
		for list: Array in cars:
			for c in list:                       # (one may be gone already)
				if is_instance_valid(c):
					c.queue_free()
		await _wait(0.5)
	if guest != 0:
		_stop.rpc_id(guest)
		await _wait(0.5)
	var bad := _judge()
	if not judged:                       # (a script error in there ends it early, and is no pass)
		bad = 1
	print("PRECISION: %s" % ("PASS" if bad == 0 else "FAIL (%d)" % bad))
	main.quit_quietly(0 if bad == 0 else 1)


# ---- the two halves

func _guest() -> void:
	await _wait(2.0)
	_here.rpc_id(1)
	while not _over:
		if _go.is_empty():
			await _wait(0.1)
			continue
		var p := _go
		_go = {}
		if p.get("made", false):
			_floor(p)
		var cars: Array = []
		for i in 100:
			cars = _names.map(func(n: String) -> Node: return main.entities.get_node_or_null(n))
			if not cars.has(null):
				break
			await _wait(0.1)
		if cars.has(null):
			_row.rpc_id(1, {"id": p["id"], "bad": "its cars never came"})
			continue
		_row.rpc_id(1, await _measure(p, cars, 1))
	get_tree().quit(0)


@rpc("any_peer", "reliable")
func _here() -> void:
	_ready_peer = true


@rpc("authority", "reliable")
func _do(p: Dictionary, names: Array) -> void:
	_names = names
	_go = p


@rpc("any_peer", "reliable")
func _row(r: Dictionary) -> void:
	_their = r


@rpc("authority", "reliable")
func _stop() -> void:
	_over = true


## The guest's car set going: on the host too, so that neither pulls the other back from a standing start.
@rpc("any_peer", "reliable")
func _launch(car_name: String, v: Vector3) -> void:
	_push(main.entities.get_node_or_null(car_name), v)


func _push(car: Node3D, v: Vector3) -> void:
	if car != null:
		car.sleeping = false
		PhysicsServer3D.body_set_state(car.get_rid(), PhysicsServer3D.BODY_STATE_LINEAR_VELOCITY, v)


# ---- the places

## {id, made, at (the start, on the ground), dir, across, lanes (metres to the side for each machine)}
func _place(id: String) -> Dictionary:
	var c: Dictionary = PLACES[id]
	var p := {"id": id, "made": c.has("at")}
	if p["made"]:
		var far: float = 8.0 if fault == "far" and id != "made_spawn" else 1.0
		var at := Vector3(float(c["at"][0]) * far, HIGH, float(c["at"][1]) * far)
		p["at"] = at
		p["dir"] = Vector3(-sin(YAW), 0, -cos(YAW))
		p["lanes"] = [-10.0, 10.0]
		_floor(p)
		await _stand(at + Vector3.UP, at)
		return p
	var lines: Array = []
	var a: Vector3
	a = Vector3(c["a"][0], 0, c["a"][1])
	var b := Vector3(c["b"][0], 0, c["b"][1])
	var way := (b - a).normalized()
	for off: float in [-1.8, 1.8, -2.5, 2.5, -4.0, 4.0]:
		lines.append([a + way * 30.0 + Vector3(-way.z, 0, way.x) * off, way, off])
	await _stand(main.ground(a) + Vector3.UP, a)
	var clear: Array = []
	longest = 0.0
	for l: Array in lines:
		await _built(l[0], l[1])
		if _is_clear(l[0], l[1]):
			clear.append(l)
			if clear.size() == 2:
				break
	if clear.is_empty():
		print("PRECISION %s: %d lines tried, the longest clear stretch %.0f m, ended by %s" % [id, lines.size(), longest, ended_by])
		return {}
	p["at"] = main.ground(clear[0][0])
	p["dir"] = clear[0][1]
	p["lanes"] = [0.0, 6.0]
	if clear.size() == 2:
		var across := Vector3(-p["dir"].z, 0, p["dir"].x)
		p["lanes"] = [0.0, (clear[1][0] - clear[0][0]).dot(across)]
	print("PRECISION %s: from (%.0f, %.0f) heading %.0f degrees, the ground there %.1f m up, off a straight slope by %.2f m at most" % [
		id, p["at"].x, p["at"].z, rad_to_deg(atan2(p["dir"].x, p["dir"].z)), p["at"].y, _rough(clear[0][0], p["dir"])])
	return p


func _floor(p: Dictionary) -> void:
	var body := StaticBody3D.new()
	body.name = "PrecisionFloor_%s" % p["id"]
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(80, 2, 900)
	shape.shape = box
	body.add_child(shape)
	main.world.add_child(body)
	body.global_transform = Transform3D(Basis(Vector3.UP, YAW), (p["at"] as Vector3) + Vector3(0, -1, 0) + (p["dir"] as Vector3) * 200.0)


## The most the ground is off a straight line from one end of the run to the other.
func _rough(s: Vector3, d: Vector3) -> float:
	var h0: float = main.ground(s).y
	var h1: float = main.ground(s + d * RUN).y
	var worst := 0.0
	for i in range(1, 33):
		worst = maxf(worst, absf(main.ground(s + d * RUN * i / 33.0).y - lerpf(h0, h1, i / 33.0)))
	return worst + absf(h1 - h0) * 0.1


func _is_clear(s: Vector3, d: Vector3) -> bool:
	var far := _clear_for(s, d)
	if far > longest:
		longest = far
		ended_by = _met
	return far >= RUN


func _clear_for(s: Vector3, d: Vector3) -> float:
	var space := main.world.get_world_3d().direct_space_state as PhysicsDirectSpaceState3D
	var across := Vector3(-d.z, 0, d.x)
	var far := RUN
	for side: float in [-1.0, 0.0, 1.0]:
		var was := Vector3.INF
		var i := -20.0
		while i <= RUN:
			var g: Vector3 = main.ground(s + d * i + across * side)
			var down := space.intersect_ray(PhysicsRayQueryParameters3D.create(g + Vector3.UP * 3.0, g + Vector3.DOWN * 1.5))
			if down.is_empty() or not (down["collider"] is StaticBody3D):
				_met = "no ground at %s" % str(g) if down.is_empty() else str(down["collider"])
				far = minf(far, i)
				break
			var at: Vector3 = (down["position"] as Vector3) + Vector3.UP * 0.6
			var hit := {} if was == Vector3.INF else space.intersect_ray(PhysicsRayQueryParameters3D.create(was, at))
			if was != Vector3.INF and (absf(at.y - was.y) > 0.6 or not hit.is_empty()):
				_met = "a step of %.2f m at %s" % [at.y - was.y, str(at)] if hit.is_empty() else "%s at %s" % [str(hit["collider"].get_path()), str(hit["position"])]
				far = minf(far, i)
				break
			was = at
			i += 4.0
	return far


## Stand this machine's player there and wait for the squares round them.
func _stand(at: Vector3, near: Vector3) -> void:
	if me.vehicle != null:
		me._use()
		await _wait(0.3)
	_hold(at)
	for i in 240:
		await _wait(0.25)
		if main.city.solid_at(near) and main.city.solid_at(at) and i >= 4:
			break
	me.set_physics_process(false)


## Kept from falling while the squares under them are built (a fall from there would be a real one).
func _hold(at: Vector3) -> void:
	me.set_physics_process(false)
	me.global_position = at
	me.velocity = Vector3.ZERO
	me.stance = ""
	main.city.refresh(false, false)


func _built(s: Vector3, d: Vector3) -> void:
	_hold(main.ground(s + d * RUN * 0.4) + Vector3.UP * 1.5)
	for i in 160:
		await _wait(0.25)
		var all := true
		for j in range(-1, 9):
			all = all and main.city.solid_at(s + d * RUN * j / 8.0)
		if all:
			break


## Three sedans in one machine's lane: the one to drive at the start, behind it one parked and one kept awake.
func _make_cars(p: Dictionary, lane: int) -> Array:
	var out: Array = []
	for back: float in [0.0, 9.0, 16.0]:
		var at := _on(p, lane, -back)
		var car: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(-(p["dir"] as Vector3), Vector3.UP), at + Vector3.UP * 0.5)})
		out.append(car)
	out[2].rest_off = true
	return out


func _on(p: Dictionary, lane: int, along: float) -> Vector3:
	var d: Vector3 = p["dir"]
	var v: Vector3 = (p["at"] as Vector3) + d * along + Vector3(-d.z, 0, d.x) * float(p["lanes"][lane])
	return v if p["made"] else main.ground(Vector3(v.x, 0, v.z))


# ---- one machine at one place

func _measure(p: Dictionary, cars: Array, lane: int) -> Dictionary:
	var row := {"id": p["id"], "at": p["at"], "out": Vector2(p["at"].x, p["at"].z).length() / 1000.0}
	var d: Vector3 = p["dir"]
	row["ulp"] = _spacing(maxf(absf(p["at"].x), absf(p["at"].z))) * 1000.0
	await _stand(_on(p, lane, 8.0) + Vector3.UP * 0.3, p["at"])
	me.set_physics_process(true)
	me.rotation.y = atan2(-d.x, -d.z)
	me.pitch = -0.15
	me.first_person = false
	me.weapon = ""
	me._update_camera()
	me.pivot.rotation.x = me.pitch
	await _wait(5.0)
	parked = [_watch(cars[1]), _watch(cars[2])]
	walk = []
	drive = []
	view = {}
	var began := _tick

	# on foot, seen from behind
	me.auto_move = true
	await _wait(0.5)
	mode = "walk"
	await _until_along(p, 8.0 + 2.5 + 50.0, d, 15.0)
	mode = ""
	me.auto_move = false
	row["walk"] = _walk_sum(d)
	# back, in first person, a pistol in the hand
	me.rotation.y = atan2(d.x, d.z)
	me.first_person = true
	me.weapon = "base:pistol"
	me.set_hands(true)
	me._update_camera()
	await _wait(0.8)
	me.auto_move = true
	await _wait(0.5)
	mode = "hand"
	await _until_along(p, 10.5, -d, 15.0)
	mode = ""
	me.auto_move = false
	me.weapon = ""
	me.set_hands(false)
	me.first_person = false
	await _wait(0.3)

	# at the wheel, standing
	var car: Node3D = cars[0] if is_instance_valid(cars[0]) else null
	if car == null or me.dead:
		row["bad"] = "the car or the player was lost"
		parked = []
		return row
	me.global_position = car.global_position + Vector3(-d.z, 0, d.x) * 1.8 + Vector3.UP * 0.3
	await _wait(0.3)
	me.auto_drive = Vector3.ZERO
	me.auto_hand = 0.0 if p["made"] else 1.0      # (on the level, hands and feet off everything; on a road's slope the handbrake, or it coasts back into the parked one)
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	for i in 80:
		await _wait(0.05)
		if me.vehicle == car:
			break
	if me.vehicle != car:
		row["bad"] = "never got the wheel"
		me.auto_drive = null
		return row
	me._update_camera()
	await _wait(2.0)
	parked.append(_watch(car))
	mode = "idle"
	await _wait(6.0)
	mode = ""
	var idle: Array = parked.pop_back()
	while _tick - began < int(PARK_S * 60.0):
		await get_tree().physics_frame
	row["asleep"] = _spread(parked[0])
	row["awake"] = _spread(parked[1])
	row["idle"] = _spread(idle)
	row["parked_s"] = (_tick - began) / 60.0
	parked = []
	var left: Vector3 = cars[1].global_position
	# driven straight
	me.auto_hand = 0.0
	_push(car, d * SPEED)
	if not multiplayer.is_server():
		_launch.rpc_id(1, String(car.name), d * SPEED)
	mode = "speed"
	await _wait(1.0)
	mode = "chase"
	await _wait(4.0)
	me.first_person = true
	me._update_camera()
	mode = "speed"
	await _wait(0.3)
	mode = "seat"
	await _wait(3.0)
	mode = ""
	me.first_person = false
	me.auto_drive = Vector3(0, 0, 1)
	row["drive"] = _drive_sum()
	await _wait(3.0)
	me.auto_drive = null
	if me.dead or not is_instance_valid(car):
		row["bad"] = "the car or the player was lost"
	if me.vehicle != null:
		me._use()
	if is_instance_valid(cars[1]):       # (the parked car, once its driver is 250 m off: for the log)
		row["left"] = str(cars[1].global_position - left)
	row["view"] = {}
	for k: String in view:
		row["view"][k] = _shake(view[k])
	return row


## Wait until the body has gone past `along` metres of the run, the way `way` goes, or `secs` have passed.
func _until_along(p: Dictionary, along: float, way: Vector3, secs: float) -> void:
	var d: Vector3 = p["dir"]
	var end := _tick + int(secs * 60.0)
	while _tick < end and (me.global_position - ((p["at"] as Vector3) + d * along)).dot(way) < 0.0:
		await get_tree().physics_frame


func _watch(car: Node3D) -> Array:
	var points: Array = [car]
	for w in car.get_children():
		if w is VehicleWheel3D:
			points.append(w)
	return [points, [], [], []]


# ---- sampling

func _physics_process(_delta: float) -> void:
	_tick += 1
	for w: Array in parked:
		var now := PackedVector3Array()
		for i in w[0].size():
			if not is_instance_valid(w[0][i]):
				continue
			var at: Vector3 = w[0][i].global_position
			now.append(at)
			if w[1].size() <= i:
				w[1].append(at)
				w[2].append(at)
			else:
				w[1][i] = (w[1][i] as Vector3).min(at)
				w[2][i] = (w[2][i] as Vector3).max(at)
		w[3].append(now)
	if (mode == "speed" or mode == "chase" or mode == "seat") and me.vehicle != null:
		var car: Node3D = me.vehicle
		me.auto_drive = Vector3(clampf(0.3 + (SPEED - car.linear_velocity.length()) * 0.3, 0.0, 1.0), 0, 0)
		if mode != "speed" or not drive.is_empty():
			drive.append([car.global_position, atan2(car.global_basis.z.x, car.global_basis.z.z), car.linear_velocity.length()])


func _process(delta: float) -> void:
	if me == null or not is_instance_valid(me) or me.cam == null:
		return
	if me.figure != null and DisplayServer.get_name() == "headless" and not me.in_car:
		me.figure.animate(delta)            # (a headless copy moves no limbs by itself)
	if _tick == _tick_seen:                 # (a frame with no physics step in it: nothing has moved)
		return
	_tick_seen = _tick
	if mode == "walk":
		var foot: Node3D = me.figure.parts.get("shin_l")
		var sole: Vector3 = me.figure._v3(me.figure.def.get("feet", {}).get("sole", [0, -0.48, 0]))
		var cam_in: Transform3D = _rel(me.cam, me)
		_see("body", me.figure, Vector3.UP, Transform3D.IDENTITY, me, cam_in)
		_see("foot", foot, sole, Transform3D.IDENTITY, me, cam_in)
		var root: Vector3 = me.global_position
		walk.append([root, foot.global_transform * sole, me.global_basis * (_rel(foot, me) * sole), me.cam.global_position, _tick])
	elif mode == "hand" and is_instance_valid(me._gun_view):
		_see("gun", me._gun_view, Vector3.ZERO, Transform3D.IDENTITY, me, _rel(me.cam, me))
	elif (mode == "idle" or mode == "chase" or mode == "seat") and me.vehicle != null:
		var car: Node3D = me.vehicle
		var shell: Node3D = car.figure if car.get("figure") is Node3D else car
		# the car in the player's own space: the two places' difference is exact in 64 bits, and small
		var a: Vector3 = car.global_position
		var b: Vector3 = me.global_position
		var apart := Vector3(float(a.x) - float(b.x), float(a.y) - float(b.y), float(a.z) - float(b.z))
		var inv: Basis = me.global_basis.inverse()
		if mode != "seat":
			_see("car_still" if mode == "idle" else "car", shell, Vector3(0, 0.6, -2.0), Transform3D(inv * car.global_basis, inv * apart), car, _rel(me.cam, me))
		else:
			# from the seat the camera's place is worked out in the world and put back: where it should be is the eye, in the car
			var look := Basis(Vector3.UP, PI + clampf(me.car_look, -2.5, 2.5)) * Basis(Vector3.RIGHT, me.pitch)
			var eye: Vector3 = car.eye_point()
			_see("dash", shell, eye + Vector3(0, -0.25, 0.6), Transform3D.IDENTITY, car, Transform3D(car.global_basis.inverse() * car.global_basis.orthonormalized() * look, eye) * _rel(me.cam, me.pivot))


## A node's place in one of the nodes over it, from the small numbers each keeps: no world place in it.
func _rel(n: Node3D, root: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var at: Node = n
	while at != root and at != null:
		if at is Node3D:
			t = (at as Node3D).transform * t
		at = at.get_parent()
	return t


## Where a point of a thing is drawn, by the renderer's sums in 32-bit numbers, against where it should be.
func _see(what: String, n: Node3D, point: Vector3, root_in: Transform3D, root: Node3D, cam_in: Transform3D) -> void:
	var v: Transform3D = me.cam.get_camera_transform().affine_inverse()
	var m: Transform3D = n.global_transform
	var o: Vector3 = v.basis.x * m.origin.x + v.basis.y * m.origin.y + v.basis.z * m.origin.z + v.origin
	var drawn: Vector3 = (v.basis * m.basis) * point + o
	var right: Vector3 = cam_in.affine_inverse() * (root_in * _rel(n, root)) * point
	var f := LINES * 0.5 / tan(deg_to_rad(me.cam.fov) * 0.5)
	if not view.has(what):
		view[what] = []
	# the same sum as a card does it that multiplies and adds in one rounding (most do): each step in 64 bits, then cut to 32
	var fused := Vector3.ZERO
	for k in 3:
		var sum := _f32(float(v.basis.x[k]) * float(m.origin.x))
		sum = _f32(float(v.basis.y[k]) * float(m.origin.y) + sum)
		sum = _f32(float(v.basis.z[k]) * float(m.origin.z) + sum)
		fused[k] = _f32(sum + float(v.origin[k]))
	fused += (v.basis * m.basis) * point
	view[what].append([_px(drawn, right, f), (drawn - right).length() * 1000.0, -right.z, f / -right.z / 1000.0, _px(fused, right, f)])


static func _f32(x: float) -> float:
	return Vector2(x, 0.0).x


static func _px(drawn: Vector3, right: Vector3, f: float) -> Vector2:
	return Vector2(drawn.x / -drawn.z - right.x / -right.z, drawn.y / -drawn.z - right.y / -right.z) * f


# ---- sums

static func _spacing(x: float) -> float:
	return pow(2.0, floorf(log(absf(x)) / log(2.0)) - 23.0)


## [the body's spread, the worst wheel's, the worst of them off a smooth line (99 steps of 100: a shake, not a creep)] mm
func _spread(w: Array) -> Array:
	var shake := 0.0
	for i in w[1].size():
		for k in 3:
			shake = maxf(shake, _p99(_off_smooth(w[3].filter(func(s: PackedVector3Array) -> bool: return s.size() > i).map(func(s: PackedVector3Array) -> float: return float(s[i][k]) * 1000.0))))
	var wheel := 0.0
	for i in range(1, w[1].size()):
		wheel = maxf(wheel, (w[2][i] - w[1][i]).length() * 1000.0)
	return [(w[2][0] - w[1][0]).length() * 1000.0, wheel, shake]


static func _p99(a: Array) -> float:
	if a.is_empty():
		return -1.0
	var s := a.map(func(v: float) -> float: return absf(v))
	s.sort()
	return s[mini(s.size() - 1, int(s.size() * 0.99))]


## Each value less the mean of the 15 about it (the ends left out).
static func _off_smooth(a: Array) -> Array:
	var out: Array = []
	for i in range(7, a.size() - 7):
		var sum := 0.0
		for j in range(-7, 8):
			sum += a[i + j] - a[i]
		out.append(-sum / 15.0)
	return out


## The grid a list of numbers was seen to lie on: the largest power of two that divides all of them.
static func _grid(a: Array) -> float:
	var g := 1.0
	for v: float in a:
		while g > 1.0e-9 and v / g != floorf(v / g):
			g *= 0.5
	return g


## ...of the places in a list, along the axis with the larger number (or the other, if it never moved on that one).
static func _seen(a: Array) -> float:
	var far := 0 if absf(a[0][0].x) > absf(a[0][0].z) else 2
	for k: int in [far, 2 - far]:
		var on := a.map(func(s: Array) -> float: return s[0][k])
		if on.max() > on.min():
			return _grid(on)
	return 0.0


func _walk_sum(d: Vector3) -> Dictionary:
	if walk.size() < 100:
		return {"bad": walk.size()}
	var yaw := atan2(-d.x, -d.z)
	var fx := -sin(yaw)                  # (64 bits)
	var fz := -cos(yaw)
	var p0: Vector3 = walk[0][0]
	var side: Array = []
	var along: Array = []
	var foot: Array = []
	var cams: Array = [[], [], []]
	for s: Array in walk:
		var dx := float(s[0].x) - float(p0.x)
		var dz := float(s[0].z) - float(p0.z)
		along.append(dx * fx + dz * fz)
		side.append(dx * -fz + dz * fx)
		var hx := (float(s[1].x) - float(s[0].x)) - float(s[2].x)
		var hz := (float(s[1].z) - float(s[0].z)) - float(s[2].z)
		foot.append((hx * -fz + hz * fx) * 1000.0)
		for k in 3:
			cams[k].append((float(s[3][k]) - float(s[0][k])) * 1000.0)
	# the straight line that fits best
	var n := float(side.size())
	var sx := 0.0
	var sy := 0.0
	var sxx := 0.0
	var sxy := 0.0
	for i in side.size():
		sx += along[i]
		sy += side[i]
		sxx += along[i] * along[i]
		sxy += along[i] * side[i]
	var slope := (n * sxy - sx * sy) / (n * sxx - sx * sx)
	var base := (sy - slope * sx) / n
	var wobble: Array = []
	for i in side.size():
		wobble.append((side[i] - base - slope * along[i]) * 1000.0)
	var steps: Array = []
	for i in range(1, along.size()):
		if walk[i][4] - walk[i - 1][4] == 1:
			steps.append(along[i] - along[i - 1])
	var mean: float = steps.reduce(func(a: float, b: float) -> float: return a + b, 0.0) / maxi(1, steps.size())
	var cam_step: Array = []
	var smooth: Array = cams.map(func(a: Array) -> Array: return _off_smooth(a))
	for i in range(1, smooth[0].size()):
		cam_step.append(Vector3(smooth[0][i] - smooth[0][i - 1], smooth[1][i] - smooth[1][i - 1], smooth[2][i] - smooth[2][i - 1]).length())
	return {"m": along[-1], "wobble": _p99(wobble), "drift": side[-1] * 1000.0, "foot": _p99(foot), "cam": _p99(cam_step),
		"step": _p99(steps.map(func(v: float) -> float: return (v - mean) * 1000.0)), "speed": mean * 60.0,
		"grid": _seen(walk) * 1000.0}


func _drive_sum() -> Dictionary:
	if drive.size() < 100:
		return {"bad": drive.size()}
	var y := drive.map(func(s: Array) -> float: return float(s[0].y) * 1000.0)
	var h: Array = [rad_to_deg(drive[0][1])]
	for i in range(1, drive.size()):
		h.append(h[-1] + rad_to_deg(angle_difference(drive[i - 1][1], drive[i][1])))
	return {"height": _p99(_off_smooth(y)), "heading": _p99(_off_smooth(h)), "speed": drive[-1][2],
		"grid": _seen(drive) * 1000.0}


## [the shake: the change of the pixels off from frame to frame, 99 of 100; the most; mm off, 99 of 100; metres from the eye; pixels a mm; frames; the middle one of the shake; the shake if the card fuses its sums]
func _shake(a: Array) -> Array:
	var step: Array = []
	for i in range(1, a.size()):
		step.append((a[i][0] - a[i - 1][0]).length())
	step.sort()
	var other: Array = []
	for i in range(1, a.size()):
		other.append((a[i][4] - a[i - 1][4]).length())
	return [_p99(step), step.max() if not step.is_empty() else -1.0, _p99(a.map(func(s: Array) -> float: return s[1])), a[-1][2], a[-1][3], a.size(), step[step.size() / 2] if not step.is_empty() else -1.0, _p99(other)]


func _tell(r: Dictionary) -> void:
	rows.append(r)
	print("PRECISION raw %s" % JSON.stringify(r))


# ---- the verdict

func _judge() -> int:
	var bad := 0
	judged = false
	print("PRECISION | place | km out | seen by | step: computed, seen mm | parked, awake: body, wheel mm | walk: body, foot, camera mm; drift in 50 m | 30 m/s: height mm, heading deg | shake on screen px, and if the card fuses its sums: body, foot, gun, car, dash |")
	for r: Dictionary in rows:
		if r.has("bad") or not r.has("drive") or r["walk"].has("bad") or r["drive"].has("bad"):
			bad += 1
			print("PRECISION FAIL %s %s: not measured (%s)" % [r["id"], r["who"], str(r.get("bad", "too few samples"))])
			continue
		var v: Dictionary = r["view"]
		print("PRECISION | %s | %.2f | %s | %.3f, %.3f | %.2f, %.2f (asleep %.2f, at the wheel %.2f) | %.2f, %.2f, %.2f; %.0f | %.2f, %.4f | %.2f %.2f, %.2f %.2f, %.2f %.2f, %.2f %.2f, %.2f %.2f |" % [
			r["id"], r["out"], r["who"], r["ulp"], minf(r["walk"]["grid"], r["drive"]["grid"]), r["awake"][0], r["awake"][1], r["asleep"][0], r["idle"][0],
			r["walk"]["wobble"], r["walk"]["foot"], r["walk"]["cam"], r["walk"]["drift"], r["drive"]["height"], r["drive"]["heading"],
			v["body"][0], v["body"][7], v["foot"][0], v["foot"][7], v["gun"][0], v["gun"][7], v["car"][0], v["car"][7], v["dash"][0], v["dash"][7]])
	for who: String in ["host", "guest"]:
		for kind: String in ["made", "real"]:
			var mine := rows.filter(func(r: Dictionary) -> bool: return r["who"] == who and String(r["id"]).begins_with(kind) and r.has("drive"))
			var base := mine.filter(func(r: Dictionary) -> bool: return r["id"] == kind + "_spawn")
			if mine.is_empty():
				continue
			if base.is_empty() or base[0]["drive"].has("bad"):
				bad += 1
				print("PRECISION FAIL %s, %s: no spawn to judge them against, so nothing is judged" % [kind, who])
				continue
			for r: Dictionary in mine:
				if r["id"] == base[0]["id"] or r["drive"].has("bad"):
					continue
				var why: Array = []
				for k: String in r["view"]:
					var more: float = r["view"][k][0] - base[0]["view"].get(k, [0.0])[0]
					if more > SHAKE_PX:
						why.append("%s shakes %.2f px more than at the spawn" % [k, more])
				if kind == "made":           # (the map's own ground has its own bumps: only the picture is judged there)
					if r["asleep"][1] > MOVE_MM or r["idle"][1] - base[0]["idle"][1] > MOVE_MM or r["awake"][2] - base[0]["awake"][2] > MOVE_MM:
						why.append("a standing car moves (asleep %.1f mm, at the wheel %.1f, one kept awake jitters %.1f)" % [r["asleep"][1], r["idle"][1], r["awake"][2]])
					if r["drive"]["height"] - base[0]["drive"]["height"] > MOVE_MM:
						why.append("the height at speed jitters %.1f mm" % r["drive"]["height"])
					if r["drive"]["heading"] - base[0]["drive"]["heading"] > TURN_DEG:
						why.append("the heading jitters %.3f degrees" % r["drive"]["heading"])
				if not why.is_empty():
					bad += 1
				print("PRECISION %s %s, %s, %.1f km out: %s" % ["ok" if why.is_empty() else "FAIL", r["id"], who, r["out"], "; ".join(why) if not why.is_empty() else "nothing over the bar"])
	judged = true
	return bad


func _wait(secs: float) -> void:       # (by physics steps, so --fixed-fps and a slow machine wait the same)
	var end := _tick + ceili(secs * 60.0)
	while _tick < end:
		await get_tree().physics_frame
