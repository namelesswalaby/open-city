extends Node
## Development tool: a kerb at town speed costs nothing, a post at 50 km/h dents but does not burn
## (item 228; a playtester, clip 13:09: "different things should have different weights of damage
## ... hitting a pole at a certain speed should be damage, but gently going over a curb should not
## be enough to make my car explode"). On decks of its own, 400 m over the start:
##   - each class drives itself (its own throttle, a driver's steering holding the line) at 30 km/h
##     over rows of raised kerbs 0.15 and 0.22 m high, met at 90, 60, 40 and 20 degrees: up each kerb
##     and off it again, 112 kerb edges a car, and every touch is the game's own;
##   - each class is run into a lamp post (0.22 m, 5.2 m tall, as core/square.gd stands them) at
##     50 km/h, let go just before it, and looked at four seconds later.
##     -- --host --kerbknocks [--port=N]
##     ... --kerbknocks-only=van,sedan     only those vehicles (their file names)
##     ... --kerbknocks-why                every blow of the kerb runs (its ground and side parts, m/s)
##     ... --kerbknocks-break=worn         each post car worn to 8% of its health first: the post finishes
##                                         it, it burns, and P2 must FAIL (fire comes after harm built up)
##     ... --crash-any-contact             the measure before item 176: the kerbs cost harm, D1 must FAIL
## Verdicts:
##   K1 every kerb run crossed all its kerbs at 30 km/h (within 25%) and every post run struck its
##      post at 50 km/h (within 15%);
##   D1 112 kerb edges at 30 km/h, two heights and four angles, cost nothing at all;
##   P1 a post at 50 km/h does harm and leaves a mark (a dent or a part gone);
##   P2 ...and the vehicle is not alight, not burnt and not a wreck.
## Ends with KERBKNOCKS: PASS or FAIL. Before item 228 the van took harm from the kerbs met at a slant.

const CLASSES := ["sedan", "police_car", "pickup", "van", "ambulance", "police_van", "army_truck", "fire_engine", "bus"]
const ANGLES := [90.0, 60.0, 40.0, 20.0]
const KERBS := 7               # raised kerbs in a row: up and off each, two edges
const HEIGHTS := [0.15, 0.22]   # a common kerb, and the tallest in mods/base (ways/ways_look.json)
const KERB_W := 9.0            # each raised strip's width across its edges (m)
const PITCH := 20.0            # from one strip to the next, along the lane (m)
const TOWN := 30.0 / 3.6       # m/s
const POST := 50.0 / 3.6
const LANE_GAP := 70.0
const UP := 400.0
const ACCEL := 10.0

var main: Node
var failed := 0
var rows: Array = []
var _made: Array = []
var why := false


func run(m: Node) -> void:
	main = m
	why = OS.get_cmdline_user_args().has("--kerbknocks-why")
	while main.city == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	var me: Node3D = main.local_player()
	var base: Vector3 = me.global_position
	base.y = main.city.height(base.x, base.z) + UP
	var classes: Array = CLASSES.duplicate()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--kerbknocks-only="):
			classes = Array(a.get_slice("=", 1).split(",", false))
	var slow: Array = []
	var d1: Array = []
	var p1: Array = []
	var p2: Array = []
	for cls in classes:
		var r: Dictionary = await _course(cls, base)
		var line := "%-11s kerbs: %d edges, harm %.0f of %.0f, blows %d" % [cls, r["edges"], r["kerb_harm"], r["full"], r["blows"]]
		line += "; post at %.1f m/s: harm %.0f, marks '%s', lost '%s', smoke %d, fire %d, wreck %s" % [r["post_speed"], r["post_harm"], r["marks"], r["lost"], r["smoke"], r["fire"], r["wreck"]]
		print("KERBKNOCKS " + line)
		for s in r["slow"]:
			slow.append("%s %s" % [cls, s])
		if r["kerb_harm"] > 0.0 or r["edges"] < KERBS * 2 * ANGLES.size() * HEIGHTS.size():
			d1.append("%s: %.0f harm over %d edges (%s)" % [cls, r["kerb_harm"], r["edges"], r["where"]])
		if r["post_harm"] <= 0.0 or (r["marks"] == "" and r["lost"] == ""):
			p1.append("%s: harm %.0f, marks '%s', lost '%s'" % [cls, r["post_harm"], r["marks"], r["lost"]])
		if r["fire"] != 0 or r["wreck"]:
			p2.append("%s: fire %d, wreck %s, harm %.0f of %.0f" % [cls, r["fire"], r["wreck"], r["post_harm"], r["full"]])
	_say(slow.is_empty(), "K1 every run met its kerbs at 30 km/h and its post at 50 km/h%s" % _list(slow))
	_say(d1.is_empty(), "D1 %d kerb edges at 30 km/h of 0.15 and 0.22 m from four angles cost nothing%s" % [KERBS * 2 * ANGLES.size() * HEIGHTS.size(), _list(d1)])
	_say(p1.is_empty(), "P1 a post at 50 km/h does harm and leaves a mark%s" % _list(p1))
	_say(p2.is_empty(), "P2 a post at 50 km/h does not set the vehicle alight or wreck it%s" % _list(p2))
	print("KERBKNOCKS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _course(cls: String, base: Vector3) -> Dictionary:
	var tps := float(Engine.physics_ticks_per_second)
	var runs: Array = []
	for i in ANGLES.size() * HEIGHTS.size():
		var z: float = base.z + i * LANE_GAP
		var a: float = deg_to_rad(ANGLES[i % ANGLES.size()])
		var kh: float = HEIGHTS[i / ANGLES.size()]
		var run_up := 40.0
		var length := run_up + KERBS * PITCH + 30.0
		_slab(Vector3(base.x + length * 0.5 - 10.0, base.y - 0.5, z), Vector3(length + 20.0, 1.0, LANE_GAP - 6.0), 0.0)
		for k in KERBS:
			var cx: float = base.x + run_up + k * PITCH
			# a strip whose edges cross the lane at angle a: its width along the lane is KERB_W
			_slab(Vector3(cx, base.y + kh * 0.5, z), Vector3(KERB_W * sin(a), kh, minf(40.0 / maxf(sin(a), 0.2), LANE_GAP - 8.0) / 1.0), PI * 0.5 - a)
		var car: Node3D = main.spawn_entity({"id": "base:" + cls, "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(base.x, base.y + 0.6, z)), "transient": true})
		_made.append(car)
		runs.append({"car": car, "z": z, "end": base.x + run_up + KERBS * PITCH + 8.0, "first": base.x + run_up - KERB_W * 0.5, "angle": ANGLES[i % ANGLES.size()], "kh": kh, "speeds": [], "blows": []})
	var pz: float = base.z + ANGLES.size() * HEIGHTS.size() * LANE_GAP + 20.0
	var plen := POST * POST / (2.0 * ACCEL) + 30.0
	_slab(Vector3(base.x + plen * 0.5, base.y - 0.5, pz), Vector3(plen + 40.0, 1.0, 30.0), 0.0)
	var post_x: float = base.x + plen
	_slab(Vector3(post_x + 0.11, base.y + 2.6, pz), Vector3(0.22, 5.2, 0.22), 0.0)
	var pcar: Node3D = main.spawn_entity({"id": "base:" + cls, "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(base.x, base.y + 0.6, pz)), "transient": true})
	_made.append(pcar)
	var me: Node3D = main.local_player()
	var t := 0.0
	while t < 1.4:
		await get_tree().physics_frame
		t += 1.0 / tps
		_hold(me, base)
	var full: float = pcar.health
	if OS.get_cmdline_user_args().has("--kerbknocks-break=worn"):
		pcar.health = full * 0.08          # (worn down before it: the post must finish it, and P2 FAIL)
	var kfull: Dictionary = {}
	for r in runs:
		kfull[r["car"]] = r["car"].health
		r["car"].autopilot = true
	var pv := 0.0
	var pgo := false
	var pt := 0.0
	var pspeed := 0.0
	var held := 0.0
	var done := false
	while not done and held < 90.0:
		await get_tree().physics_frame
		held += 1.0 / tps
		_hold(me, base)
		done = true
		for r in runs:
			var car: Node3D = r["car"]
			if not is_instance_valid(car) or r.has("over"):
				continue
			done = false
			var fwd: Vector3 = car.global_basis.z
			var err: float = Vector3(fwd.x, 0, fwd.z).signed_angle_to(Vector3.RIGHT, Vector3.UP) + clampf((car.global_position.z - r["z"]) * 0.05, -0.3, 0.3)
			car.in_steer = clampf(err * 2.0, -1.0, 1.0)
			var v: float = car.linear_velocity.dot(fwd)
			car.in_throttle = clampf((TOWN - v) * 0.8, 0.0, 1.0)
			car.in_brake = clampf((v - TOWN) * 0.5, 0.0, 1.0)
			var x: float = car.global_position.x
			if x > r["first"] and x < r["end"]:
				r["speeds"].append(v)
			if why and car.last_blow != r.get("lb", {}):
				r["lb"] = car.last_blow
				r["blows"].append("x%.1f g%.1f s%.1f hp%.0f" % [x - r["first"], car.last_blow["ground"], car.last_blow["side"], car.health])
			if car.last_blow != r.get("lb2", {}):
				r["lb2"] = car.last_blow
				r["count"] = r.get("count", 0) + 1
			if x >= r["end"] or held > 80.0:
				r["over"] = true
				car.in_throttle = 0.0
				car.in_brake = 1.0
		if is_instance_valid(pcar):
			if pgo:
				pt += 1.0 / tps
				done = done and pt >= 4.0
			else:
				done = false
				var front: float = pcar.global_position.x + pcar.body_size.z * 0.5
				if front + pv / tps > post_x - 0.05:
					pgo = true
					pspeed = pcar.linear_velocity.x
				else:
					pv = minf(POST, pv + ACCEL / tps)
					pcar.linear_velocity = Vector3(pv, pcar.linear_velocity.y, 0)
	var out := {"full": full, "kerb_harm": 0.0, "edges": 0, "blows": 0, "where": "", "slow": []}
	var where: Array = []
	for r in runs:
		var car: Node3D = r["car"]
		var harm: float = (kfull[car] - car.health) if is_instance_valid(car) else INF
		out["kerb_harm"] += harm
		out["blows"] += r.get("count", 0)
		var crossed: bool = is_instance_valid(car) and car.global_position.x >= r["end"] - 0.5 and absf(car.global_position.z - r["z"]) < 15.0
		if crossed:
			out["edges"] += KERBS * 2
		var mean := 0.0
		for s in r["speeds"]:
			mean += s
		mean /= maxf(1.0, r["speeds"].size())
		if not crossed or absf(mean - TOWN) > 0.25 * TOWN:
			out["slow"].append("%.2f m kerbs at %d deg: %s, mean %.1f m/s" % [r["kh"], int(r["angle"]), "crossed" if crossed else "did not cross", mean])
		if harm > 0.0:
			where.append("%.2f m at %d deg: %.0f" % [r["kh"], int(r["angle"]), harm])
		if why:
			print("KERBKNOCKS why %s %.2f m %d deg: harm %.0f, blows %s" % [cls, r["kh"], int(r["angle"]), harm, r["blows"]])
	out["where"] = ", ".join(where)
	out["post_speed"] = pspeed
	out["post_harm"] = (full - pcar.health) if is_instance_valid(pcar) else INF
	out["marks"] = str(pcar.marks) if is_instance_valid(pcar) else ""
	out["lost"] = str(pcar.lost) if is_instance_valid(pcar) else "all"
	out["smoke"] = int(pcar.smoke) if is_instance_valid(pcar) else 0
	out["fire"] = int(pcar.fire) if is_instance_valid(pcar) else 2
	out["wreck"] = bool(pcar.wrecked) if is_instance_valid(pcar) else true
	if not pgo or absf(pspeed - POST) > 0.15 * POST:
		out["slow"].append("post: %s" % ("never let go" if not pgo else "%.1f m/s" % pspeed))
	for car in _made:
		if is_instance_valid(car):
			car.queue_free()
	_made.clear()
	for n in get_children():
		n.queue_free()
	await _wait(0.5)
	return out


func _hold(me: Node3D, base: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(base.x, base.y + 3.0, base.z - 20.0)


func _list(a: Array) -> String:
	return "" if a.is_empty() else ": " + "; ".join(a.slice(0, 12)) + (" (and %d more)" % (a.size() - 12) if a.size() > 12 else "")


func _slab(center: Vector3, size: Vector3, yaw: float) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var looks := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	looks.mesh = mesh
	looks.material_override = preload("res://core/look.gd").mat("#6b6b60")
	body.add_child(looks)
	add_child(body)
	body.global_position = center
	body.rotation.y = yaw
	return body


func _say(ok: bool, what: String) -> void:
	print("KERBKNOCKS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
