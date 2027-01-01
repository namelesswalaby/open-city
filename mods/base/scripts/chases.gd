extends Node
## The police chase other people too (item 303, part 2; walaby, 2026-12-08, from a video on what an
## older game cut from its city: a city where the police only ever chase you feels like a stage).
## Now and then, near a player but not on top of them, a police car comes up behind somebody else, a
## car among the traffic or a person on foot, siren going, and chases them through the streets; at
## the end the quarry is stopped and arrested (an officer gets out and takes them down), or gets
## away (the car gives up, its siren off). Nobody's heat changes: it is the city's, not the player's.
## A player who gets into the police car has it from then on: the chase lets go of it, never takes it away.
## The same for the car they chase. A car pulling over when the chase ends any other way than by an arrest drives on.
## An ordinary script mod; everything is the host's, and a guest sees it through the cars and people
## the host puts on (their places, the siren and the stop come with them).
##
## How often and how it goes is data: the "chases" record of a file in a mod's police/ folder
## (base's is mods/base/police/chases.json, which says what every key does). Rule base:police = 0
## turns these off with the rest of the police; so does "on": false.
##
## For tools: chases (the ones going), stats, start_on(node, kind) to begin one on that car or
## person now, conf. Made faults (tools/chases.gd): --chases-break=still (the police car never moves:
## the check's "follows" must FAIL), --chases-break=take (a car a player is driving is taken away, as
## it was until 2026-12-24: "take" and "guest" must FAIL).

const DEF := {"on": true, "every": [120.0, 300.0], "first_after": 60.0, "most": 1, "near": [60.0, 150.0],
	"runner_share": 0.35, "flee_speed": 1.6, "behind": 26.0, "lasts": [25.0, 55.0], "arrest_share": 0.55,
	"gives_up": 160.0, "held_for": 12.0, "stop_for": 25.0, "stays": 25.0, "gone": 180.0, "vehicle": "base:police_car", "npc": "base:officer",
	"car_speed": 24.0, "foot_speed": 9.0}

var conf: Dictionary = DEF.duplicate(true)
var chases: Array = []
var stats := {"started": 0, "cars": 0, "runners": 0, "arrests": 0, "escapes": 0, "lost": 0, "no_place": 0}
var _next := -1.0
var break_still := OS.get_cmdline_user_args().has("--chases-break=still")
var break_take := OS.get_cmdline_user_args().has("--chases-break=take")


func _ready() -> void:
	var files: Dictionary = Mods.data("police")
	for id in files:
		if files[id].get("chases") is Dictionary:
			conf.merge(files[id]["chases"], true)


func _main() -> Node:
	return get_tree().current_scene


func _on() -> bool:
	return bool(conf.get("on", true)) and float(Rules.get_value("base:police", 1.0)) > 0.0


func _physics_process(delta: float) -> void:
	if not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	var main := _main()
	if main == null or main.get("in_game") != true or main.players == null:
		return
	if _next < 0.0:
		_next = float(conf["first_after"])
	if _on():
		_next -= delta
		if _next <= 0.0:
			var every: Array = conf["every"]
			_next = randf_range(float(every[0]), float(every[1]))
			if chases.size() < int(conf["most"]):
				_start_somewhere(main)
	for ch in chases.duplicate():
		_step(main, ch, delta)


## A quarry near a player but not too near: a traffic car, or somebody walking.
func _start_somewhere(main: Node) -> bool:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	if amb == null:
		return false
	var near: Array = conf["near"]
	var picks: Array = []
	var runner := randf() < float(conf["runner_share"])
	if runner:
		for w in amb.walkers:
			var n = w.get("node")
			if is_instance_valid(n) and not n.dead and n.scared <= 0.0 and n.aboard == "" and n.seat == "" and n.angry <= 0.0:
				picks.append(n)
	else:
		for c in amb.cars:
			var v = c.get("node")
			if is_instance_valid(v) and not c.has("bus") and float(c.get("rage", 0.0)) <= 0.0 and v.driver_id == 0 \
					and not v.wrecked and not v.is_in_group("patrols") and not str(v.def_id).contains("police"):
				picks.append(v)
	picks.shuffle()
	for q in picks:
		var d := _nearest_player(main, q.global_position)
		if d >= float(near[0]) and d <= float(near[1]) and start_on(q, "runner" if runner else "car"):
			return true
	return false


func _nearest_player(main: Node, at: Vector3) -> float:
	var best := INF
	for p in main.players.get_children():
		if p is Node3D:
			best = minf(best, (p as Node3D).global_position.distance_to(at))
	return best


## Begins a chase of this car ("car") or person ("runner") now; false if there is nowhere behind
## them on open ground to put the police car.
func start_on(q: Node3D, kind: String) -> bool:
	var main := _main()
	var spot = _behind(q)
	if spot == null:
		stats["no_place"] += 1
		return false
	var face: Vector3 = (q.global_position - spot) * Vector3(1, 0, 1)
	var basis := Basis(Vector3.UP, atan2(face.x, face.z))
	var car: Node3D = main.spawn_entity({"id": str(conf["vehicle"]), "xform": Transform3D(basis, spot + Vector3.UP * 0.6), "transient": true})
	if car == null:
		return false
	car.autopilot = true
	car.siren = true
	car.set_meta("chase", true)
	var lasts: Array = conf["lasts"]
	var ch := {"quarry": q, "car": car, "kind": kind, "t": 0.0, "lasts": randf_range(float(lasts[0]), float(lasts[1])),
		"state": "chase", "crumbs": [q.global_position], "crumb_t": 0.0, "officer": null, "ended": 0.0, "how": "",
		"stuck": 0.0, "reverse": 0.0}
	if kind == "car":
		ch["was_driven"] = q.autopilot
		var c = _traffic_of(q)
		if c != null:
			c["flee"] = true
			ch["was_speed"] = float(c["speed"])
			c["speed"] = float(c["speed"]) * float(conf["flee_speed"])
		stats["cars"] += 1
	else:
		_frighten(q, car.global_position, ch["lasts"])
		stats["runners"] += 1
	chases.append(ch)
	stats["started"] += 1
	Hooks.emit("police_chase", {"kind": kind, "quarry": q, "vehicle": car})
	return true


func _traffic_of(v: Node) -> Variant:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	if amb != null:
		for c in amb.cars:
			if c["node"] == v:
				return c
	return null


func _frighten(n: Node, from: Vector3, secs: float) -> void:
	n.scared = maxf(float(n.scared), secs)
	n._danger = from
	n._haven = null
	n._why = "police"


## Open ground some way behind the quarry (or round them), with nothing solid between it and them.
func _behind(q: Node3D) -> Variant:
	var space := q.get_world_3d().direct_space_state
	var back: Vector3 = -q.global_basis.z if q.is_in_group("vehicles") else q.global_basis.z     # (a car's nose is +z, a person faces -z)
	back.y = 0.0
	back = back.normalized() if back.length() > 0.01 else Vector3.BACK
	var dist := float(conf["behind"])
	for turn in [0.0, 0.35, -0.35, 0.8, -0.8, 1.57, -1.57, 3.14]:
		for k in [1.0, 0.7, 0.45]:
			var at: Vector3 = q.global_position + back.rotated(Vector3.UP, turn) * dist * k
			var down := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 30.0, at + Vector3.DOWN * 30.0, 1)
			var hit := space.intersect_ray(down)
			if hit.is_empty() or absf(hit.position.y - q.global_position.y) > 1.6:
				continue
			var ground: Vector3 = hit.position
			var room := PhysicsShapeQueryParameters3D.new()
			var box := BoxShape3D.new()
			box.size = Vector3(2.4, 1.4, 5.2)
			room.shape = box
			room.transform = Transform3D(Basis(Vector3.UP, atan2(back.x, back.z)), ground + Vector3.UP * 1.2)
			room.collision_mask = 1
			if not space.intersect_shape(room, 1).is_empty():
				continue
			var line := PhysicsRayQueryParameters3D.create(ground + Vector3.UP * 1.0, q.global_position + Vector3.UP * 1.0, 1, [q.get_rid()] if q is CollisionObject3D else [])
			var seen := space.intersect_ray(line)
			if not seen.is_empty() and seen.collider is StaticBody3D:
				continue
			return ground
	return null


func _step(main: Node, ch: Dictionary, delta: float) -> void:
	var q = ch["quarry"]
	var car = ch["car"]
	if ch["kind"] == "car" and is_instance_valid(q) and _taken(ch, q):
		_leave_quarry(ch, q)
		q = null
	if ch.has("left_at"):       # a player has the police car: the officer and the one arrested are still here
		ch["ended"] = float(ch["ended"]) + delta
		_clear_away(main, ch, ch["left_at"])
		return
	# Its driver now, or has had it: getting in is the only thing that takes a chase car's autopilot off.
	if not break_take and is_instance_valid(car) and (car.driver_id != 0 or not car.autopilot):
		_release(ch, car)
		return
	if not is_instance_valid(car) or car.wrecked or (break_take and car.driver_id != 0):
		_end(ch, "lost")
		_forget(ch)
		return
	ch["t"] = float(ch["t"]) + delta
	if ch["state"] == "done":
		ch["ended"] = float(ch["ended"]) + delta
		car.in_throttle = 0.0
		car.in_steer = 0.0
		car.in_brake = 1.0
		if float(ch["ended"]) > 3.0:
			car.siren = false
		_clear_away(main, ch, car.global_position)
		return
	if not is_instance_valid(q) or q.get("dead") == true or q.get("wrecked") == true:
		_end(ch, "lost")
		return
	var here: Vector3 = car.global_position
	var there: Vector3 = q.global_position
	var dist := Vector2(there.x - here.x, there.z - here.z).length()
	ch["crumb_t"] = float(ch["crumb_t"]) + delta
	var crumbs: Array = ch["crumbs"]
	if float(ch["crumb_t"]) > 0.4:
		ch["crumb_t"] = 0.0
		if crumbs.is_empty() or (crumbs[-1] as Vector3).distance_to(there) > 2.0:
			crumbs.append(there)
			if crumbs.size() > 80:
				crumbs.pop_front()
	while crumbs.size() > 1 and Vector2(crumbs[0].x - here.x, crumbs[0].z - here.z).length() < 6.0:
		crumbs.pop_front()
	if dist > float(conf["gives_up"]):
		_end(ch, "escape")
		return
	if ch["kind"] == "runner" and ch["state"] == "chase":
		_frighten(q, here, 2.0)
	if ch["state"] == "chase" and float(ch["t"]) >= float(ch["lasts"]):
		if randf() < float(conf["arrest_share"]):
			ch["state"] = "stop"
			var c = _traffic_of(q)
			if c != null:
				ch["driver"] = c          # its place among the traffic, to give back if it is not arrested after all
				Hooks.get_node_or_null("base_ambient").let_go(q)
		else:
			_end(ch, "escape")
			return
	var q_speed: float = q.linear_velocity.length() if q is RigidBody3D else 0.0
	if ch["state"] == "stop":
		ch["stopping"] = float(ch.get("stopping", 0.0)) + delta
	# Stuck in a queue, or never able to get to somebody who has pulled over: it is given up, and they drive on.
	if float(ch.get("held", 0.0)) > float(conf["held_for"]) or float(ch.get("stopping", 0.0)) > float(conf["stop_for"]):
		_end(ch, "escape")
		return
	if ch["state"] == "stop":
		if ch["kind"] == "car":         # pulls over: the driver brakes
			q.in_throttle = 0.0
			q.in_steer = 0.0
			q.in_brake = 1.0
		elif q.knocked <= 0.0 and dist < 14.0:
			q.scared = 0.0
		if dist < 13.0 and q_speed < 1.5 and car.linear_velocity.length() < 2.0:
			var at: Vector3 = there + (here - there).normalized() * 1.6
			if ch["kind"] == "car":       # at the driver's door, not in the car
				at = there + (q.global_basis.x * Vector3(1, 0, 1)).normalized() * 2.3
			var o: Node = main.spawn_entity({"id": str(conf["npc"]), "xform": Transform3D(Basis(Vector3.UP, atan2(there.x - at.x, there.z - at.z)), main.ground(at) + Vector3.UP * 0.1), "transient": true})
			if o != null:
				o.hold_fire = true
				o.set_meta("chase", true)
				ch["officer"] = o
				car.seat_left = true          # out on foot: nobody at the wheel to see, or to throw out
			if ch["kind"] == "runner":
				q.thrown(at, Vector3.ZERO, 8.0, 0.0)      # taken down and held
			else:
				q.autopilot = true
			_end(ch, "arrest")
			return
	_drive(ch, car, q, dist, q_speed, delta)


func _drive(ch: Dictionary, car: Node, q: Node3D, dist: float, q_speed: float, delta: float) -> void:
	if break_still:
		car.in_throttle = 0.0
		car.in_brake = 1.0
		return
	var here: Vector3 = car.global_position
	var aim: Vector3 = q.global_position
	var far := 25.0 if ch.has("round") else 6.0      # (going round somebody, it does not cut back in to the next of them)
	for pt in ch["crumbs"]:
		if Vector2(pt.x - here.x, pt.z - here.z).length() > far:
			aim = pt
			break
	var local: Vector3 = car.global_transform.affine_inverse() * Vector3(aim.x, here.y, aim.z)
	var angle := atan2(local.x, local.z)
	var speed: float = car.linear_velocity.length()
	var cops: Node = Hooks.get_node_or_null("base_police")
	if float(ch["reverse"]) > 0.0:
		ch["reverse"] = float(ch["reverse"]) - delta
		car.in_throttle = -0.8
		car.in_steer = -signf(angle)
		car.in_brake = 0.0
		if cops != null:
			cops.back_out(ch, car)
		return
	var top := float(conf["car_speed"]) if ch["kind"] == "car" else float(conf["foot_speed"])
	var want := top if absf(angle) < 0.45 else 6.0
	var keep := 9.0 if ch["kind"] == "car" else 8.0          # stays this far back, on the quarry's tail
	if dist < keep + 8.0:
		want = minf(want, q_speed + (dist - keep) * 0.6)
	if dist < keep:
		want = 0.0
	# Nobody is driven into (NAM-134), the one it is after least of all: it can always stop behind them, and goes round
	# or brakes for everybody else, as the units after a player do (police.gd make_way; --spare-break=ram: as before).
	var most := INF
	if cops != null and not cops.ram_all:
		var room: Array = cops.make_way(ch, car, aim, angle, speed, delta)
		angle += float(room[0])
		ch["held"] = float(ch.get("held", 0.0)) + delta if room[2] and speed < 1.0 and dist > keep + 1.0 else 0.0
		most = minf(float(room[1]), sqrt(q_speed * q_speed + 2.0 * float(cops.BRAKING) * maxf(0.0, dist - keep - q_speed * 0.8)))
		want = minf(want, most)
	car.in_steer = clampf(angle * 1.6, -1.0, 1.0)
	car.in_throttle = clampf((want - speed) * 0.6, 0.0, 1.0)
	car.in_brake = 1.0 if speed > want + (0.3 if dist < keep or want == most else 2.0) else 0.0
	ch["stuck"] = float(ch["stuck"]) + delta if speed < 0.5 and want > 1.0 else 0.0
	if float(ch["stuck"]) > 1.5:
		ch["stuck"] = 0.0
		ch["reverse"] = 1.2
		if cops != null and float(ch.get("held", 0.0)) <= 0.0:
			cops.count_try(ch, car)


## Has a player taken the car being chased, to drive or to ride in?
func _taken(ch: Dictionary, q: Node) -> bool:
	return q.driver_id != 0 or (bool(ch.get("was_driven", false)) and not q.autopilot and not q.wrecked) \
			or Array(q.riders).any(func(r): return int(r) != 0)


## The quarry's car is a player's: the chase ends if it had not, and never stops it or takes it away.
func _leave_quarry(ch: Dictionary, q: Node) -> void:
	ch["taken"] = true
	_end(ch, "lost")
	ch["quarry"] = null
	# No longer one put on in passing: kept where it is left when its square is put away.
	q.set_meta("data", {"id": q.def_id, "xform": q.transform})


func _end(ch: Dictionary, how: String) -> void:
	if ch["state"] == "done":
		return
	var pulling: bool = ch["state"] == "stop" and ch["kind"] == "car"
	ch["state"] = "done"
	ch["how"] = how
	ch["ended"] = 0.0
	match how:
		"arrest":
			stats["arrests"] += 1
		"escape":
			stats["escapes"] += 1
		_:
			stats["lost"] += 1
	var q = ch["quarry"]
	if how != "arrest" and pulling and not ch.get("taken", false) and is_instance_valid(q) and not q.wrecked:
		q.in_brake = 0.0       # nobody is arresting them: off the brake and on their way
		var amb: Node = Hooks.get_node_or_null("base_ambient")
		if amb != null and ch.has("driver"):
			amb.cars.append(ch["driver"])
	if how != "arrest" and is_instance_valid(q) and ch["kind"] == "car":
		var c = _traffic_of(q)
		if c != null:       # got away: back to driving as traffic does, at its own pace
			c["flee"] = false
			c["speed"] = float(ch.get("was_speed", c["speed"]))
	Hooks.emit("police_chase_ended", {"kind": ch["kind"], "how": how, "quarry": q, "vehicle": ch["car"]})


## The police car is a player's: it is dropped from the chase as it is, its pedals up and wheel straight
## for them, its siren theirs to switch. An officer already out, and the one arrested, stay until nobody is near.
func _release(ch: Dictionary, car: Node) -> void:
	_end(ch, "lost")
	ch["car"] = null
	car.in_throttle = 0.0
	car.in_steer = 0.0
	car.in_brake = 0.0
	# No longer one put on in passing: kept where it is left when its square is put away, as a taken traffic car is.
	car.set_meta("data", {"id": car.def_id, "xform": car.transform})
	if ch["how"] == "arrest":
		ch["left_at"] = car.global_position
	else:
		_forget(ch)


## Once nobody is near `at` (or everybody is far), the chase is cleared away.
func _clear_away(main: Node, ch: Dictionary, at: Vector3) -> void:
	var d := _nearest_player(main, at)
	if float(ch["ended"]) > float(conf["stays"]) and d > 60.0 or d > float(conf["gone"]):
		_forget(ch)


## Takes the chase's police car (if it still has it) and officer away, and an arrested quarry with them.
## A car with a passenger aboard is left standing: nothing is taken from under a player.
func _forget(ch: Dictionary) -> void:
	chases.erase(ch)
	for key in ["car", "officer"]:
		if is_instance_valid(ch[key]) and not (key == "car" and Array(ch[key].riders).any(func(r): return int(r) != 0)):
			ch[key].queue_free()
	if ch["how"] == "arrest" and is_instance_valid(ch["quarry"]):
		var amb: Node = Hooks.get_node_or_null("base_ambient")
		if amb != null and ch["kind"] == "car":
			amb.let_go(ch["quarry"])
		ch["quarry"].queue_free()
