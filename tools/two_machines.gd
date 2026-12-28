extends Node
## Check: a host and a guest, on two machines or one, at the stops no other check takes a guest to: Gully's, Tag and
## the Plat Run (the January 1st checklist, item 5). The host leads; each copy prints what its own screen has.
##     host:  godot --headless --path . tools/two_machines.tscn -- --host --map=base:region --port=N
##     guest: godot --headless --path . tools/two_machines.tscn -- --join=<the host's address> --map=base:region --port=N
##   gullys  the guest orders at the counter, is served, sits at the booth held for them and eats it to the paper;
##           both screens show the same meal at each step;
##   tag     the mode is begun; both name the same player as IT; the two stand together and IT passes; it is ended;
##   plat    the guest drives a car up to the flags, enters by the horn and drives the course round; the host has the
##           time as the session's best.
## Ends TWO_MACHINES: PASS or FAIL on the host, TWO_MACHINES guest: PASS or FAIL on the guest.
const COUNTER_WAIT := 40.0
var main: Node
var me: Node3D
var failed := 0
var said := 0
var asked := []                 # guest: the steps the host has asked for
var told := {}                  # host: step -> what the guest answered
var over := false


func _ready() -> void:
	run.call_deferred()


func _say(ok: bool, what: String) -> void:
	said += 1
	failed += int(not ok)
	print("TWO_MACHINES%s %s: %s" % ["" if multiplayer.is_server() else " guest", "ok" if ok else "FAIL", what])


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


## Waits until `f` is true, `most` seconds at most; whether it came.
func _until(f: Callable, most: float) -> bool:
	var t := 0.0
	while t < most:
		if f.call():
			return true
		await _wait(0.1)
		t += 0.1
	return f.call()


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	me = main.local_player()
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


@rpc("authority", "call_remote", "reliable")
func _do(step: String, with: Dictionary) -> void:
	asked.append([step, with])


@rpc("any_peer", "call_remote", "reliable")
func _done(step: String, what: Dictionary) -> void:
	told[step] = what


## A guest's place is the host's to change (core/player.gd teleport): asked of the host, and waited for.
@rpc("any_peer", "call_remote", "reliable")
func _put_guest(at: Vector3) -> void:
	var p: Node = main.players.get_node_or_null(str(multiplayer.get_remote_sender_id()))
	if multiplayer.is_server() and p != null:
		p.teleport.rpc_id(multiplayer.get_remote_sender_id(), at)


func _put(at: Vector3) -> void:
	_put_guest.rpc_id(1, at)
	await _until(func(): return me.global_position.distance_to(at) < 3.0, 5.0)


func _ask(step: String, with: Dictionary, most: float) -> Dictionary:
	_do.rpc(step, with)
	if not await _until(func(): return told.has(step), most):
		_say(false, "%s: the guest gave no answer in %.0f s" % [step, most])
		return {}
	return told[step]


func _meal() -> Dictionary:
	return Net.shared.get("gullys_meal", {})


func _keeper() -> Node:
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n != self and n.get_script() != null and str(n.get_script().resource_path) == "res://mods/base/scripts/gullys_meal.gd":
			return n
	return null


func _host() -> void:
	for rule in ["base:traffic", "base:police", "base:pedestrians"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	if not await _until(func(): return main.players.get_child_count() >= 2, 150.0):
		_say(false, "no guest came")
		return _end()
	var id: int = multiplayer.get_peers()[0]
	await _wait(5.0)
	# --- Gully's
	var keeper := _keeper()
	me.teleport(Vector3(-6400, main.city.height(-6400, 7850) + 1.5, 7850))
	var up := await _until(func(): return keeper != null and is_instance_valid(keeper.holder), 90.0)
	_say(up, "gullys: the cafe is here")
	if up:
		var got := await _ask("gullys", {}, 200.0)
		var m := _meal()
		_say(got.get("stage") == "eaten" and str(m.get("stage")) == "eaten" and int(m.get("by", 0)) == id, "gullys: the guest's meal, on the host %s; as the guest left it %s" % [m, got])
	# --- Tag
	var began: bool = Modes.start("base:tag")
	await _until(func(): return int(Modes.state.get("it", 0)) != 0, 5.0)
	var it := int(Modes.state.get("it", 0))
	var seen := await _ask("tag", {"it": it, "at": me.global_position}, 60.0)
	_say(began and seen.get("it") == it, "tag: IT is %d here and %s on the guest" % [it, seen.get("it")])
	var changed := await _until(func(): return int(Modes.state.get("it", 0)) != it, 15.0)
	var next := int(Modes.state.get("it", 0))
	await _wait(1.0)
	seen = await _ask("tagged", {}, 20.0)
	_say(changed and seen.has("it"), "tag: touched, IT passed from %d to %d; the guest saw it at %s" % [it, next, seen])
	Modes.start("base:sandbox")
	await _wait(1.0)
	# --- the Plat Run
	var start := Vector3(222, 0, -850)
	me.teleport(Vector3(212, main.city.height(212, -835) + 1.5, -835))
	await _until(func(): return main.city.ground_ready(start), 60.0)
	await _wait(6.0)
	var spec := {"id": "example_car:kestrel", "xform": Transform3D(Basis.looking_at(Vector3(1, 0, 0), Vector3.UP), Vector3(start.x, main.city.surface(start.x, start.z) + 1.0, start.z))}
	var car: Node = main.spawn_entity(spec)
	_say(car != null, "plat: a car before the flags")
	if car != null:
		var ran := await _ask("plat", {"car": str(car.name)}, 420.0)
		await _wait(1.0)
		var races := _races()
		_say(ran.get("ok", false) and races.course_best.has("PLAT RUN") and int(races.course_best["PLAT RUN"][1]) == Modes.number_of(id), "plat: the guest finished (%s); the host's best %s" % [ran, races.course_best])
	_do.rpc("end", {})
	await _wait(2.0)
	_end()


func _races() -> Node:
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n.get_script() != null and str(n.get_script().resource_path) == "res://mods/base/scripts/races.gd":
			return n
	return null


func _guest() -> void:
	var began := Time.get_ticks_msec()
	while not over:
		if Time.get_ticks_msec() - began > 1200000:
			_say(false, "the host never ended it")
			break
		if multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			_say(false, "the link to the host is gone")
			break
		if asked.is_empty():
			await _wait(0.1)
			continue
		var step: Array = asked.pop_front()
		match step[0]:
			"gullys": _done.rpc_id(1, "gullys", await _eat())
			"tag":
				await _until(func(): return int(Modes.state.get("it", 0)) == int(step[1]["it"]), 5.0)
				_say(int(Modes.state.get("it", 0)) == int(step[1]["it"]) and str(Modes.state.get("hud", "")) != "", "tag: IT is %s; the line says '%s'" % [Modes.state.get("it"), Modes.state.get("hud", "")])
				_done.rpc_id(1, "tag", {"it": int(Modes.state.get("it", 0))})
				await _wait(3.5)
				await _put((step[1]["at"] as Vector3) + Vector3(1.0, 0.2, 0))
			"tagged": _done.rpc_id(1, "tagged", {"it": int(Modes.state.get("it", 0)), "line": str(Modes.state.get("hud", ""))})
			"plat": _done.rpc_id(1, "plat", await _race(str(step[1]["car"])))
			"end": over = true
	_end()


func _eat() -> Dictionary:
	var keeper := _keeper()
	await _put(Vector3(-6400, main.city.height(-6400, 7850) + 1.5, 7850))
	if not await _until(func(): return keeper != null and is_instance_valid(keeper.holder), 90.0):
		_say(false, "gullys: the cafe never came")
		return {"stage": "no cafe"}
	await _wait(3.0)
	var conf: Dictionary = keeper.conf
	var xf: Transform3D = keeper.cafe_xf
	var counter: Array = conf["counter"]
	await _put(xf * Vector3(float(counter[0]), 1.0, float(counter[2]) + 0.3))
	await _wait(1.5)
	var offer: Dictionary = main.offers.look(me)
	_say(str(offer.get("verb", "")) == "order", "gullys: at the counter the offer is '%s'" % offer.get("label", ""))
	main.offers.press(me, "use")
	var served := await _until(func(): return str(_meal().get("stage", "")) == "served", COUNTER_WAIT)
	_say(served and int(_meal().get("by", 0)) == me.peer_id, "gullys: ordered and served: %s" % _meal())
	if not served:
		return {"stage": _meal().get("stage", "")}
	var booth := int(_meal()["booth"])
	var table: Array = conf["booths"][booth]
	var side := -signf(float(table[0]))
	await _put(xf * Vector3(float(table[0]) + side * 0.8, 1.0, float(table[1]) + 0.56))
	await _wait(1.5)
	me.sit("fixed:gullys:%d,1,%d" % [booth, int(side)])
	await _wait(1.0)
	_say(str(me.seat).begins_with("fixed:gullys:%d," % booth), "gullys: sat at booth %d ('%s')" % [booth + 1, me.seat])
	var most := float(conf["bites"]) * float(conf["bite_every"]) + 10.0
	var eaten := await _until(func(): return str(_meal().get("stage", "")) == "eaten", most)
	await _wait(0.5)             # (drawn on the keeper's next look, up to a quarter of a second on)
	_say(eaten and keeper.holder.get_node_or_null("Tray/Paper") != null, "gullys: %s within %.0f s: %s" % ["eaten" if eaten else "NOT eaten", most, _meal()])
	var stage := str(_meal().get("stage", ""))
	me.unseat()
	await _wait(1.0)
	return {"stage": stage}


## The course driven round on the guest's own wheel: the horn held at the flags, then place to place.
func _race(car_name: String) -> Dictionary:
	var races := _races()
	await _put(Vector3(222, main.city.height(222, -847) + 1.5, -847))
	if not await _until(func(): return main.entities.get_node_or_null(car_name) != null and main.city.ground_ready(Vector3(222, 0, -850)), 60.0):
		_say(false, "plat: the car never came")
		return {"ok": false, "why": "no car"}
	await _wait(2.0)
	var car: Node3D = main.entities.get_node(car_name)
	await _put(car.global_position + Vector3(0, 0.3, 1.7))
	await _wait(1.0)
	me._get_in(car, false)
	await _wait(1.5)
	if not me.in_car or not await _until(func(): return races.state == "near", 5.0):
		_say(false, "plat: in the car %s, the race says '%s'" % [me.in_car, races.state])
		return {"ok": false, "why": "no flags"}
	Input.action_press("horn")
	var entered := await _until(func(): return races.state in ["grid", "launch"], 6.0)
	Input.action_release("horn")
	_say(entered, "plat: entered by the horn (%s) at %s facing %s" % [races.state, car.global_position.round(), car.global_basis.z.snappedf(0.01)])
	if not entered:
		return {"ok": false, "why": "not entered"}
	await _until(func(): return races.state == "launch", 5.0)
	var t := 0.0
	while races.state in ["launch", "run"] and t < 330.0 and me.in_car:
		# (a point some metres on along the course from the gate before to the one after, so the corner is cut as a driver cuts it)
		var path: PackedVector2Array = races.course.path
		var n := path.size()
		var here := Vector2(car.global_position.x, car.global_position.z)
		var speed: float = car.linear_velocity.dot(car.global_basis.z)
		var from: Vector2 = path[posmod(races.next - 1, n)]
		var gate: Vector2 = path[races.next % n]
		var on := Geometry2D.get_closest_point_to_segment(here, from, gate)
		var ahead := 9.0 + maxf(speed, 0.0) * 0.4
		var left := on.distance_to(gate)
		var aim_at := on.move_toward(gate, ahead) if left >= ahead else gate.move_toward(path[(races.next + 1) % n], ahead - left)
		var aim := aim_at - here
		var face := Vector2(car.global_basis.z.x, car.global_basis.z.z)
		var angle := wrapf(atan2(aim.x, aim.y) - atan2(face.x, face.y), -PI, PI)
		var corner := absf((gate - from).angle_to(path[(races.next + 1) % n] - gate)) > 0.6 and left < 35.0
		var target := 5.0 if corner or absf(angle) > 0.35 else 13.0
		me.auto_drive = Vector3(clampf((target - speed) * 0.6, 0, 1), clampf(atan2(5.2 * sin(angle), aim.length()) / car.max_steer, -1, 1), clampf((speed - target) * 0.6, 0, 1))
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	me.auto_drive = Vector3(0, 0, 1)
	var line: String = races.result
	_say(races.best.has("PLAT RUN"), "plat: %s after %.0f s, at %s" % [line, t, car.global_position.round()])
	await _wait(2.0)
	me.auto_drive = null
	return {"ok": races.best.has("PLAT RUN"), "secs": races.best.get("PLAT RUN", 0.0), "said": line}


func _end() -> void:
	print("TWO_MACHINES%s: %s (%d verdicts, %d failed)" % ["" if multiplayer.is_server() else " guest", "PASS" if failed == 0 and said > 0 else "FAIL", said, failed])
	get_tree().quit(0 if failed == 0 and said > 0 else 1)
