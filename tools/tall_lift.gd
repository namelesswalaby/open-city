extends Node
## Check (item 797): the tall outdoor lift that comes when called (core/blocks/lift.gd, kind base:bridge_park, 26 m,
## out in the air: its car's open side shut while it is away), proved in a small test place of this tool's own beside the spawn (no map file names it),
## host and one guest:
##     host:  -- --host --tall-lift --port=N          (ends TALL_LIFT: PASS or FAIL)
##     guest: -- --join=127.0.0.1 --tall-lift --port=N
## The place: the lift, a slab at its foot and a deck at its top landing (a bridge's pavement, 26 m up).
##   trips   20 trips in a row, called from both ends: the top landing's button, the bottom's, the use key inside
##           (offers, as a player presses it) and the guest's press, in turn. Riding all 20: the host's player, a
##           person on foot and a body. After each the car's real height is the called landing's, that door slid open
##           with its collider off, the other shut and solid; all three riders inside the car, nobody hurt, the
##           player never put back on the ground (`lifted`), the person not dead.
##   guest   at each of the 20 stops the guest's own machine has the same car height and doors; its presses answered.
##   doors   the host's player stands in the doorway at the bottom when the top calls: the car does not leave, the
##           door never turns solid on them; stepped in, the kept call is answered and the car goes up. Then the body
##           lies in the top doorway when the bottom calls: the same for 4 s; moved into the car (as a player would
##           drag it), the kept call is answered and down it comes with it inside.
##   queued  (item 797, run 3) the host's player rides up from the bottom; 5 s into the run the guest calls from the
##           bottom. At the top the car stands open for its `alight` before it answers, so the player walks out onto
##           the bridge's pavement half a second after the door opens (the door open at least `alight` s), and stays there while the car goes down for the guest's call; the guest sees it.
##   mixed   (item 836) twenty calls from a fixed seed at both landings, the host's and the guest's, at any moment of a
##           run: every stay, on both machines, has its door slide all the way and stand open `alight` s before the car goes.
## PASS needs all the verdicts and no FAIL; a FAIL quits with code 1.
## Made fault: --tall-lift-break=blind (the host never looks in the doorway: the door shuts and the car leaves with
## the player in it; doors fails); --tall-lift-break=hasty (a kept call is answered the moment the car stops: the
## rider is carried back down; queued fails); --tall-lift-break=third (the car leaves once its door is a third open, the
## play fault of item 836; mixed fails).

const LiftScript := preload("res://core/blocks/lift.gd")
const Reactions := preload("res://core/reactions.gd")
const Controls := preload("res://core/controls.gd")
const KIND := "base:bridge_park"
const TRIPS := 20
const VERDICTS := 7

var main: Node
var fails := 0
var verdicts := 0
var brk: Array = []
var lift: Node3D
var _n := 0
var _said: Dictionary = {}


func run(m: Node) -> void:
	main = m
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--tall-lift-break="):
			brk.append(arg.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		await _host()
	else:
		await _guest()


func _verdict(name: String, ok: bool, said: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("TALL_LIFT %s: %s (%s)" % [name, "ok" if ok else "FAIL", said])


func _pause(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _slab(parent: Node3D, at: Vector3, size: Vector3) -> void:
	var b := StaticBody3D.new()
	b.position = at
	parent.add_child(b)
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = size
	cs.shape = bx
	b.add_child(cs)
	var m := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	m.mesh = mesh
	b.add_child(m)


## Both machines: the test place at `at`.
var _place_node: Node3D
var _at := Vector3.ZERO


## Both machines: the first place gives way to a second at the same spot whose shaft is walked through (item 808; the
## trips and doors above ride a lift with no back door, as every lift is by default, so they are as they were).
func _rebuild(at: Vector3, back: bool) -> void:
	remove_child(_place_node)
	_place_node.free()
	_build(at, back)


func _build(at: Vector3, back := false) -> void:
	var place := Node3D.new()
	_place_node = place
	place.name = "Place"
	add_child(place)
	place.global_position = at
	lift = Node3D.new()
	lift.set_script(LiftScript)
	lift.name = "Lift"
	lift.set("kind", KIND)
	lift.set("back_door", back)
	place.add_child(lift)
	var dx: float = lift.get("door_x")
	var travel: float = lift.get("travel")
	# (each landing reaches the car's open side, as a map's pavement must: no gap at the sill to drop a body through)
	var edge: float = -float((lift.get("car_size") as Vector3).x) * 0.5 - 0.01
	var far := dx - 4.8
	_slab(place, Vector3((far + edge) * 0.5, -0.15, 0), Vector3(edge - far, 0.3, 4.0))             # the park's paving at the foot
	_slab(place, Vector3((far + edge) * 0.5, travel - 0.15, 0), Vector3(edge - far, 0.3, 4.0))      # the bridge's pavement at the top
	_slab(place, Vector3(-(far + edge) * 0.5, travel - 0.15, 0), Vector3(edge - far, 0.3, 4.0))     # and the landing on the far side


func _car() -> Node3D:
	return lift.get("car")


## Where a point is in the car (its floor's middle the zero).
func _in_car(p: Vector3) -> Vector3:
	return lift.to_local(p) - _car().position


func _inside(p: Vector3) -> bool:
	var l := _in_car(p)
	var size: Vector3 = lift.get("car_size")
	return absf(l.x) < size.x * 0.5 and absf(l.z) < size.z * 0.5 and l.y > -0.4 and l.y < size.y


func _see() -> Dictionary:
	var out := {"car_y": snappedf(_car().position.y, 0.01), "answered": int(lift.get("answered"))}
	for d: Dictionary in lift.get("doors"):
		var lv := int(d["level"])
		out["leaf%d" % lv] = snappedf((d["leaf"] as Node3D).position.z, 0.01)
		out["solid%d" % lv] = not (d["shape"] as CollisionShape3D).disabled
	var bk: Dictionary = lift.get("back")
	if not bk.is_empty():
		out["back_solid"] = not (bk["shape"] as CollisionShape3D).disabled
		out["back_leaf"] = snappedf((bk["leaf"] as Node3D).position.z, 0.01)
	return out


func _stands_at(s: Dictionary, level: int) -> bool:
	var travel: float = lift.get("travel")
	var slide: float = float(lift.get("door_width")) * 1.05
	var other := 1 - level
	return absf(float(s.get("car_y", -99.0)) - travel * level) < 0.05 \
		and absf(float(s.get("leaf%d" % level, 0.0)) - slide) < 0.05 and s.get("solid%d" % level, true) == false \
		and absf(float(s.get("leaf%d" % other, 99.0))) < 0.05 and s.get("solid%d" % other, false) == true


func _body(s: Dictionary) -> String:
	return "car %s m, leaves %s/%s, solid %s/%s" % [str(s.get("car_y", "none")), str(s.get("leaf0", "none")), str(s.get("leaf1", "none")),
		str(s.get("solid0", "none")), str(s.get("solid1", "none"))]


@rpc("any_peer", "call_remote", "reliable")
func tall_lift_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		_said[step] = report


func _step(step: String, extra: Dictionary = {}) -> Dictionary:
	_n += 1
	_said.erase(step)
	var st := {"step": step, "n": _n}
	st.merge(extra)
	Net.share("talllift_step", st)
	var t := 0.0
	while not _said.has(step) and t < 15.0:
		await _pause(0.05)
		t += 0.05
	return _said.get(step, {})


## Host: wait until the car stands at `level` with that door fully open (up to `limit` s); true if it did.
func _arrive(level: int, limit: float) -> bool:
	var t := 0.0
	while t < limit:
		if _stands_at(_see(), level):
			return true
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	return false


func _hold_still(me: Node3D, at: Vector3, frames: int) -> void:
	for i in frames:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame


func _put(body: RigidBody3D, at: Vector3) -> void:
	for i in 3:
		body.global_position = at
		body.linear_velocity = Vector3.ZERO
		body.angular_velocity = Vector3.ZERO
		await get_tree().physics_frame


func _host() -> void:
	var me: Node3D = main.local_player()
	Rules.set_value("base:respawn_on_click", false)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 12.0)
	# (the person riding beside the body would find it and make for the doorway, and the lift rightly waits for a
	# living person there: this check is of the lift, so nobody finds the body; core/reactions.gd's own break)
	Reactions.break_body = true
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 60.0:
		await _pause(0.5)
		waited += 0.5
	print("TALL_LIFT: a guest %s after %.1f s" % ["joined" if not multiplayer.get_peers().is_empty() else "did not join", waited])
	var at: Vector3 = main.ground(me.global_position + Vector3(6, 1, 16)) + Vector3(0, 0.3, 0)
	_at = at
	_build(at)
	if brk.has("blind"):
		print("TALL_LIFT: the break: blind (the host never looks in the doorway)")
		lift.set("blind", true)
	Net.share("talllift_place", [at.x, at.y, at.z])
	await _pause(0.5)
	await _step("built")
	var travel: float = lift.get("travel")
	var dx: float = lift.get("door_x")
	var from_file: bool = absf(travel - 26.0) < 0.01 and bool(lift.get("on_call")) and bool(lift.get("car_gate"))
	print("TALL_LIFT: %s, %.1f m, %.1f m/s, from its file %s" % [KIND, travel, float(lift.get("speed")), str(from_file)])

	# the riders: the host's player, a person on foot and a body, in the car at the bottom
	lift.call("press", 0)
	var ok_start := await _arrive(0, 10.0)
	await _hold_still(me, lift.to_global(Vector3(0.5, 0.1, -0.6)), 20)
	var walker: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis.IDENTITY, lift.to_global(Vector3(0.4, 1.0, 0.6))), "path": [], "pick": 7971})
	var dead: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis.IDENTITY, lift.to_global(Vector3(-0.3, 1.0, 0.1))), "path": [], "pick": 7972})
	if walker != null:
		walker.set("arrived", true)            # (riding: stands where they are, as at the end of an errand)
	await _pause(0.5)
	if dead != null:
		dead.set("corpse_time", 3600.0)     # (a body the check needs all the way: not cleared mid-ride)
		dead.call("hurt", 100000.0, 0, {})
		dead.set("_keep_until", Time.get_ticks_msec() / 1000.0 + 3600.0)     # (kept, as with people round it: not cleared mid-ride)
	await _pause(1.0)
	if walker != null:
		await _put(walker, lift.to_global(Vector3(0.5, 1.0, 0.7)))
	if dead != null:
		await _put(dead, lift.to_global(Vector3(0.75, 0.4, 0.3)))
	var riders := {"player": me, "person": walker, "body": dead}
	var hp0: float = float(main.combat.health_of(1))
	var lifted0: int = me.get("lifted")
	var w_hp0: float = float(walker.get("health")) if walker != null else 0.0
	print("TALL_LIFT: riders in at the bottom (%s): person %s, body %s (dead %s)" % [str(ok_start), walker != null, dead != null, str(dead.get("dead")) if dead != null else "none"])

	# 20 trips
	var cur := 0
	var bad: Array = []
	var differ: Array = []
	var guest_presses := 0
	var guest_seen := 0
	var ways := {"top": 0, "bottom": 0, "inside": 0, "guest": 0}
	for i in TRIPS:
		var to := 1 - cur
		var how: String = ["call", "call", "inside", "guest"][i % 4]
		var answered0 := int(lift.get("answered"))
		if how == "call":
			lift.call("press", to)                  # the button at the far landing
			ways["top" if to == 1 else "bottom"] += 1
		elif how == "inside":
			var o: Dictionary = main.offers.press(me, "use")
			if str(o.get("verb", "")) != "lift":
				bad.append("trip %d: the use key inside took '%s'" % [i + 1, str(o.get("verb", "nothing"))])
			ways["inside"] += 1
		else:
			var g := await _step("press%d" % i, {"level": to})
			if not g.is_empty():
				guest_presses += 1
			ways["guest"] += 1
		var arrived := await _arrive(to, float(lift.call("trip_seconds")) + 15.0)
		var s := _see()
		var g_s := await _step("see%d" % i)
		if not g_s.is_empty():
			guest_seen += 1
		if not _stands_at(g_s, to):
			differ.append("trip %d: %s" % [i + 1, _body(g_s)])
		var out: Array = []
		for who: String in riders:
			var n = riders[who]
			if n == null or not is_instance_valid(n) or not _inside(n.global_position):
				out.append("%s %s" % [who, "gone" if n == null or not is_instance_valid(n) else str(_in_car(n.global_position).snapped(Vector3.ONE * 0.01))])
		var hurt: Array = []
		if float(main.combat.health_of(1)) < hp0 or int(me.get("lifted")) != lifted0:
			hurt.append("player hp %.0f lifted %d" % [float(main.combat.health_of(1)), int(me.get("lifted")) - lifted0])
		if walker != null and is_instance_valid(walker) and (bool(walker.get("dead")) or float(walker.get("health")) < w_hp0):
			hurt.append("person hp %.0f dead %s" % [float(walker.get("health")), str(walker.get("dead"))])
		if not arrived or not out.is_empty() or not hurt.is_empty() or int(lift.get("answered")) != answered0 + 1:
			bad.append("trip %d (%s to %d): %s%s%s answered %d" % [i + 1, how, to, "" if arrived else "not there (%s); " % _body(s),
				"" if out.is_empty() else "out of the car: %s; " % ", ".join(out), "" if hurt.is_empty() else "hurt: %s; " % ", ".join(hurt), int(lift.get("answered")) - answered0]
				+ (", held by %s" % str(lift.get("held_by")) if str(lift.get("held_by")) != "" else ""))
		cur = to
		if not arrived:
			break
		await _pause(1.0)
	_verdict("trips", bad.is_empty() and ok_start and walker != null and dead != null and from_file,
		"%d trips (%s), riders: player, person, body; %s" % [TRIPS, str(ways), "all arrived, all inside, nobody hurt" if bad.is_empty() else "; ".join(bad.slice(0, 5))])
	_verdict("guest", guest_seen == TRIPS and guest_presses == TRIPS / 4 and differ.is_empty(),
		"%d of %d stops reported, %d of %d presses; different from the host: %s" % [guest_seen, TRIPS, guest_presses, TRIPS / 4, "none" if differ.is_empty() else "; ".join(differ.slice(0, 4))])

	# doors: the player in the bottom doorway, the body in the top one
	var said: Array = []
	var ok := true
	if not _stands_at(_see(), 0):
		lift.call("press", 0)
		await _arrive(0, float(lift.call("trip_seconds")) * 2.0 + 15.0)
	await _pause(0.5)
	var sill := lift.to_global(Vector3(dx + 0.05, 0.1, 0))
	await _hold_still(me, sill, 10)
	var holds0 := int(lift.get("holds"))
	lift.call("press", 1)
	var top_y := 0.0
	var solid := 0
	var moved := 0.0
	var t := 0.0
	while t < float(lift.call("trip_seconds")) + 3.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var s := _see()
		top_y = maxf(top_y, float(s["car_y"]))
		if bool(s["solid0"]):
			solid += 1
		moved = maxf(moved, Vector2(me.global_position.x - sill.x, me.global_position.z - sill.z).length())
		me.velocity = Vector3.ZERO
	var held_p: bool = top_y < 0.05 and solid == 0 and moved < 0.3 and int(lift.get("holds")) > holds0
	said.append("player in the bottom doorway, the top calls: the car rose %.2f m, the door solid %d frames, the player pushed %.2f m, held %d times (by %s)" % [top_y, solid, moved, int(lift.get("holds")) - holds0, str(lift.get("held_by"))])
	await _hold_still(me, lift.to_global(Vector3(0.5, 0.1, -0.6)), 5)
	var went := await _arrive(1, float(lift.call("trip_seconds")) + 6.0)
	var with_p := _inside(me.global_position)
	said.append("stepped in: %s, the player %s" % ["up it went" if went else "it did NOT go (%s)" % _body(_see()), "inside" if with_p else "NOT inside"])
	ok = ok and held_p and went and with_p
	if dead != null and is_instance_valid(dead) and went:
		await _put(dead, lift.to_global(Vector3(dx + 0.05, travel + 0.3, 0)))
		await _pause(0.3)
		var holds1 := int(lift.get("holds"))
		lift.call("press", 0)
		var low_y := travel
		solid = 0
		t = 0.0
		while t < 4.0:
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
			var s := _see()
			low_y = minf(low_y, float(s["car_y"]))
			if bool(s["solid1"]):
				solid += 1
		var held_b: bool = low_y > travel - 0.05 and solid == 0 and int(lift.get("holds")) > holds1
		said.append("the body in the top doorway, the bottom calls: the car fell %.2f m, the door solid %d frames, held %d times (by %s); the body at %s in the car" % [travel - low_y, solid, int(lift.get("holds")) - holds1, str(lift.get("held_by")), str(_in_car(dead.global_position).snapped(Vector3.ONE * 0.01))])
		await _put(dead, lift.to_global(Vector3(0.6, travel + 0.4, 0.3)))
		var down := await _arrive(0, float(lift.call("trip_seconds")) + 15.0)
		var with_b: bool = is_instance_valid(dead) and _inside(dead.global_position)
		said.append("moved into the car, the kept call is answered: %s, the body %s" % ["down it came" if down else "it did NOT come (%s)" % _body(_see()), "inside" if with_b else "NOT inside"])
		ok = ok and held_b and down and with_b
	else:
		ok = false
		said.append("no body to try")
	_verdict("doors", ok, "; ".join(said))

	await _queued_pair(me)
	await _mixed(me)

	# through: in at the bottom, up, and out on the far side; the far door shut and solid while the car is away
	if brk.has("oneside"):
		print("TALL_LIFT: the break: oneside (the shaft is made with no back door: the rider is shut in)")
	_rebuild(_at, not brk.has("oneside"))
	await _step("rebuild")
	var tsaid: Array = []
	if not _stands_at(_see(), 0):
		lift.call("press", 0)
		await _arrive(0, float(lift.call("trip_seconds")) * 2.0 + 15.0)
	var bk0: Dictionary = lift.get("back")
	var shut_away: bool = not bk0.is_empty() and not (bk0["shape"] as CollisionShape3D).disabled
	tsaid.append("back door shut and solid with the car away: %s" % str(shut_away))
	await _hold_still(me, lift.to_global(Vector3(0.0, 0.1, 0.0)), 10)
	lift.call("press", 1)
	var up := await _arrive(1, float(lift.call("trip_seconds")) + 6.0)
	var bs := _see()
	var back_open: bool = bs.get("back_solid", true) == false
	var g_b := await _step("seeback")
	var guest_back: bool = g_b.get("back_solid", true) == false
	tsaid.append("at the top: car up %s, back door open %s, guest sees it open %s" % [str(up), str(back_open), str(guest_back)])
	var want: float = float((lift.get("car_size") as Vector3).x) * 0.5 + 1.6
	var ax: Vector3 = (lift.global_transform.basis * Vector3.RIGHT).normalized()
	var tt := 0.0
	var out_x: float = lift.to_local(me.global_position).x
	while tt < 5.0 and out_x < want:
		Input.action_press("move_fwd")
		me.rotation.y = atan2(-ax.x, -ax.z)
		me.stamina = 1.0
		await get_tree().physics_frame
		tt += get_physics_process_delta_time()
		out_x = lift.to_local(me.global_position).x
	Input.action_release("move_fwd")
	var out_y: float = lift.to_local(me.global_position).y - travel
	var walked_out: bool = out_x >= want and absf(out_y) < 0.8
	tsaid.append("walked on out the back: reached x %.2f (wanted %.2f), %.2f m from the top landing's floor, in %.1f s" % [out_x, want, out_y, tt])
	_verdict("through", shut_away and up and back_open and guest_back and walked_out, "; ".join(tsaid))

	# backhold (item 808, run 2): the host's player stops in the back doorway at the top while the bottom calls: the
	# door opens again and the car stays; stepped out onto the far landing, the kept call is answered.
	if brk.has("backblind"):
		print("TALL_LIFT: the break: backblind (the top's back doorway is not looked in)")
		lift.set("no_back_hold", true)
	var dx2: float = lift.get("door_x")
	if not _stands_at(_see(), 1):
		lift.call("press", 1)
		await _arrive(1, float(lift.call("trip_seconds")) * 2.0 + 15.0)
	await _pause(0.5)
	var bsill := lift.to_global(Vector3(-dx2 + 0.05, travel + 0.1, 0))
	await _hold_still(me, bsill, 10)
	var bh0 := int(lift.get("holds"))
	lift.call("press", 0)
	var low := travel
	var bsolid := 0
	var bmoved := 0.0
	var shut_to := 99.0          # how far the back door's leaf came in while it shut (0 is shut)
	var reopened := false
	var t2 := 0.0
	while t2 < float(lift.call("trip_seconds")) + 3.0:
		await get_tree().physics_frame
		t2 += get_physics_process_delta_time()
		var s2 := _see()
		low = minf(low, float(s2["car_y"]))
		if s2.get("back_solid", true):
			bsolid += 1
		var leaf := absf(float(s2.get("back_leaf", 0.0)))
		shut_to = minf(shut_to, leaf)
		if shut_to < float(lift.get("door_width")) * 1.05 - 0.005 and leaf > float(lift.get("door_width")) * 1.05 - 0.005:
			reopened = true
		bmoved = maxf(bmoved, Vector2(me.global_position.x - bsill.x, me.global_position.z - bsill.z).length())
		me.velocity = Vector3.ZERO
	var held_back: bool = low > travel - 0.05 and bsolid == 0 and bmoved < 0.3 and int(lift.get("holds")) > bh0
	var hsaid: Array = ["player in the top's back doorway, the bottom calls: the car fell %.2f m, the back door solid %d frames, came in to %.2f and reopened %s, the player pushed %.2f m, held %d times (by %s)" % [
		travel - low, bsolid, shut_to, str(reopened), bmoved, int(lift.get("holds")) - bh0, str(lift.get("held_by"))]]
	await _hold_still(me, lift.to_global(Vector3(want + 0.5, travel + 0.1, 0)), 5)
	var bh1 := int(lift.get("holds"))
	var bdown := await _arrive(0, float(lift.call("trip_seconds")) + 6.0)
	if not bdown:
		hsaid.append("after the step out: held %d more times (by %s), the run %s, the calls %s" % [int(lift.get("holds")) - bh1, str(lift.get("held_by")), str(lift.get("run")), str(lift.get("_waiting"))])
	var host_stays: bool = lift.to_local(me.global_position).x > want - 0.1 and absf(lift.to_local(me.global_position).y - travel) < 0.8
	hsaid.append("stepped out onto the far landing: %s, the player %s" % ["down it went" if bdown else "it did NOT go (%s)" % _body(_see()), "still on the far landing" if host_stays else "NOT on the far landing"])
	_verdict("backhold", held_back and bdown and host_stays, "; ".join(hsaid))

	# guestthrough (item 808, run 2): the guest's player rides up from the bottom and walks out the back, as the host's did.
	# Only with --tall-lift-guest-walk until it passes: in its one clean run the guest rode up but did not walk.
	if "--tall-lift-guest-walk" in OS.get_cmdline_user_args():
		await _guest_through(me, want)
	Net.share("talllift_step", {"step": "done", "n": _n + 1})
	await _pause(0.5)
	var need := VERDICTS + (1 if "--tall-lift-guest-walk" in OS.get_cmdline_user_args() else 0)
	if fails == 0 and verdicts == need:
		print("TALL_LIFT: PASS (%d verdicts)" % verdicts)
		main.quit_quietly()
	else:
		print("TALL_LIFT: FAIL (%d of %d verdicts failed, %d of %d given)" % [fails, verdicts, verdicts, need])
		main.quit_quietly(1)


func _guest_through(me: Node3D, want: float) -> void:
	var travel: float = lift.get("travel")
	var gsaid: Array = []
	var gid: int = multiplayer.get_peers()[0] if not multiplayer.get_peers().is_empty() else 0
	var gp: Node3D = main.players.get_node_or_null(str(gid)) as Node3D
	if gp != null:
		gp.teleport.rpc_id(gid, lift.to_global(Vector3(0.0, 0.1, 0.3)))
	var g_in := await _step("gin")
	await _pause(0.5)
	var g_inside: bool = gp != null and _inside(gp.global_position)
	lift.call("press", 1)
	var gup := await _arrive(1, float(lift.call("trip_seconds")) + 6.0)
	var g_out := await _step("gout")
	await _pause(0.5)
	var gx: float = float(g_out.get("x", -99.0))
	var gy: float = float(g_out.get("y", -99.0))
	var g_walked: bool = gx >= want and absf(gy - travel) < 0.8
	var hx: float = lift.to_local(gp.global_position).x if gp != null else -99.0
	var hy: float = lift.to_local(gp.global_position).y - travel if gp != null else -99.0
	var host_sees: bool = hx >= want - 0.3 and absf(hy) < 0.8
	gsaid.append("guest in the car at the bottom: by itself %s, the host sees it inside %s; car up %s; walked out the back: the guest at x %.2f, %.2f m from the top floor (wanted x >= %.2f); the host sees it at x %.2f, %.2f m; the guest's state %s" % [
		str(not g_in.is_empty()), str(g_inside), str(gup), gx, gy - travel, want, hx, hy, str(g_out.get("why", {}))])
	_verdict("guestthrough", not g_in.is_empty() and g_inside and gup and g_walked and host_sees, "; ".join(gsaid))


## Host, item 797 run 3: up from the bottom, called from the bottom again by the guest 5 s into the run: the rider
## steps out at the top before the car answers.
func _queued_pair(me: Node3D) -> void:
	var travel: float = lift.get("travel")
	var dx: float = lift.get("door_x")
	if brk.has("hasty"):
		print("TALL_LIFT: the break: hasty (a kept call is answered the moment the car stops)")
		lift.set("hasty", true)
	if not _stands_at(_see(), 0):
		lift.call("press", 0)
		await _arrive(0, float(lift.call("trip_seconds")) * 2.0 + float(lift.get("alight")) + 15.0)
	await _hold_still(me, lift.to_global(Vector3(0.0, 0.1, 0.0)), 10)
	var answered0 := int(lift.get("answered"))
	lift.call("press", 1)
	await _pause(5.0)
	var g := await _step("pressq", {"level": 0})
	var t := 0.0
	var limit := float(lift.call("trip_seconds")) + 10.0
	while t < limit and _car().position.y < travel - 0.01:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var reached := _car().position.y >= travel - 0.01
	# walk out of the car's open side (-x) onto the bridge's pavement, and count how long the top door stands open
	var ax: Vector3 = (lift.global_transform.basis * Vector3.RIGHT).normalized()
	var want: float = dx - 1.0
	var open_s := 0.0
	var tt := 0.0
	var out_x: float = lift.to_local(me.global_position).x
	while tt < 8.0 and _car().position.y > travel - 0.05:
		if out_x > want and open_s >= 0.5:          # (a rider steps off half a second after the door is open, not leaning on it)
			Input.action_press("move_fwd")
			me.rotation.y = atan2(ax.x, ax.z)
			me.stamina = 1.0
		else:
			Input.action_release("move_fwd")
		await get_tree().physics_frame
		tt += get_physics_process_delta_time()
		if not bool(_see()["solid1"]):
			open_s += get_physics_process_delta_time()
		out_x = lift.to_local(me.global_position).x
	Input.action_release("move_fwd")
	var down := await _arrive(0, float(lift.call("trip_seconds")) + float(lift.get("alight")) + 15.0)
	var out_y: float = lift.to_local(me.global_position).y - travel
	var stayed: bool = out_x <= want and absf(out_y) < 0.8 and not _inside(me.global_position)
	var g_s := await _step("seeq")
	var guest_ok: bool = not g.is_empty() and _stands_at(g_s, 0)
	var both: bool = int(lift.get("answered")) == answered0 + 2
	var alight: float = lift.get("alight")
	_verdict("queued", reached and open_s >= alight and stayed and down and guest_ok and both,
		"up from the bottom, the guest called from the bottom at 5 s: reached the top %s, the top door open %.1f s before it left (wanted >= %.1f), the player at x %.2f (wanted <= %.2f), %.2f m from the top floor, %s; the car came back down %s; the guest pressed %s and sees it at the bottom %s; answered %d of 2" % [
		str(reached), open_s, alight, out_x, want, out_y, "out on the pavement" if stayed else "NOT out (carried back)", str(down), str(not g.is_empty()),
		str(_stands_at(g_s, 0)), int(lift.get("answered")) - answered0])


## Both machines, item 836: one frame of watching the car's real body and door leaves. A stay is from the car coming
## to rest at a landing to its leaving; each that began while watching must have its door slide all the way and stand
## fully open `alight` s (by this machine's clock, a tenth of a second given) before it goes; a door away from the
## car must be shut.
func _watch_frame(w: Dictionary) -> void:
	var s := _see()
	var travel: float = lift.get("travel")
	var slide: float = float(lift.get("door_width")) * 1.05
	var now_s := Time.get_ticks_usec() / 1000000.0
	var dt := now_s - float(w.get("last", now_s))
	w["last"] = now_s
	var lv := -1
	for l in 2:
		if absf(float(s["car_y"]) - travel * l) < 0.03:
			lv = l
	if lv != int(w.get("at", -2)):
		_judge(w)
		w["fresh"] = w.has("at")
		w["at"] = lv
		w["max"] = 0.0
		w["full"] = 0.0
	for l in 2:
		var leaf := float(s["leaf%d" % l])
		if l == lv:
			w["max"] = maxf(float(w["max"]), leaf)
			if absf(leaf - slide) < 0.02:
				w["full"] = float(w["full"]) + dt
				w["open_at_%d" % l] = now_s
		elif leaf > 0.02 and (w["bad"] as Array).size() < 8:
			(w["bad"] as Array).append("door %d %.2f m open with the car at %.2f m" % [l, leaf, float(s["car_y"])])


func _judge(w: Dictionary) -> void:
	if not w.get("fresh", false) or int(w.get("at", -1)) < 0:
		return
	var slide: float = float(lift.get("door_width")) * 1.05
	var alight: float = lift.get("alight")
	w["stays"] = int(w.get("stays", 0)) + 1
	if float(w["max"]) < slide - 0.02 or float(w["full"]) < alight - 0.1:
		(w["bad"] as Array).append("stay %d at %d: door reached %.2f of %.2f m, fully open %.2f s (wanted %.1f)" % [
			int(w["stays"]), int(w["at"]), float(w["max"]), slide, float(w["full"]), alight])


## Guest: watch until told to stop, then report.
var _w: Dictionary = {}
var _watching := false


func _guest_watch() -> void:
	_w = {"bad": []}
	_watching = true
	while _watching:
		_watch_frame(_w)
		await get_tree().physics_frame


## Host, item 836: twenty calls from a fixed seed (836) at both landings, from the host's buttons and the guest's, at
## gaps that land anywhere in a run, its doors' opening and closing among them. Every stay of the car, on the host's
## machine and on the guest's own, has its door slide all the way and stand fully open `alight` s before it goes, the
## door away from the car shut; every call is answered by the car standing open at its landing after it.
## Made fault: --tall-lift-break=third (the car leaves once its door is a third open, item 836's play fault).
func _mixed(me: Node3D) -> void:
	if brk.has("third"):
		print("TALL_LIFT: the break: third (the car leaves once its door is a third open)")
		lift.set("third", true)
	lift.set("hasty", false)
	var dx: float = lift.get("door_x")
	await _hold_still(me, lift.to_global(Vector3(dx - 3.5, 0.1, -1.2)), 10)   # (at the foot, out of the doorway)
	var rng := RandomNumberGenerator.new()
	rng.seed = 836
	var calls: Array = []
	for i in 20:
		calls.append({"level": rng.randi() % 2, "guest": rng.randi() % 3 == 0, "gap": rng.randf_range(0.2, 9.0)})
	var w := {"bad": []}
	await _step("mixon")
	var pending: Array = []
	var answered0 := int(lift.get("answered"))
	var guest_calls := 0
	for c: Dictionary in calls:
		var until := Time.get_ticks_usec() / 1000000.0 + float(c["gap"])
		while Time.get_ticks_usec() / 1000000.0 < until:
			_watch_frame(w)
			await get_tree().physics_frame
		pending.append({"level": int(c["level"]), "t": Time.get_ticks_usec() / 1000000.0})
		if bool(c["guest"]):
			guest_calls += 1
			_n += 1
			Net.share("talllift_step", {"step": "pressm%d" % _n, "n": _n, "level": int(c["level"])})     # (not waited on)
		else:
			lift.call("press", int(c["level"]))
	var limit := Time.get_ticks_usec() / 1000000.0 + 2.0 * float(lift.call("trip_seconds")) + 10.0
	var unserved: Array = pending
	while Time.get_ticks_usec() / 1000000.0 < limit:
		_watch_frame(w)
		unserved = pending.filter(func(p: Dictionary) -> bool: return float(w.get("open_at_%d" % int(p["level"]), -1.0)) <= float(p["t"]) + 0.05)
		if unserved.is_empty() and float(w.get("full", 0.0)) >= float(lift.get("alight")):
			break
		await get_tree().physics_frame
	w["fresh"] = w.get("fresh", false) and int(w.get("at", -1)) >= 0
	_judge(w)
	var g := await _step("mixoff")
	var g_bad: Array = g.get("bad", ["no report"])
	var both: bool = int(lift.get("answered")) - answered0 == calls.size()
	_verdict("mixed", (w["bad"] as Array).is_empty() and int(w.get("stays", 0)) >= 4 and unserved.is_empty() and both
		and g_bad.is_empty() and int(g.get("stays", 0)) >= 4,
		"%d calls (%d the guest's): host %d stays%s; guest %d stays%s; unanswered %d; answered %d of %d" % [calls.size(), guest_calls,
		int(w.get("stays", 0)), "" if (w["bad"] as Array).is_empty() else ": " + "; ".join((w["bad"] as Array).slice(0, 4)),
		int(g.get("stays", 0)), "" if g_bad.is_empty() else ": " + "; ".join(g_bad.slice(0, 4)), unserved.size(),
		int(lift.get("answered")) - answered0, calls.size()])
	lift.set("third", false)


func _guest() -> void:
	while not Net.shared.has("talllift_place"):
		await get_tree().physics_frame
	var p: Array = Net.shared["talllift_place"]
	var at := Vector3(float(p[0]), float(p[1]), float(p[2]))
	_build(at)
	main.local_player().teleport(at + Vector3(-8, 0.2, -8))
	var done := 0
	while multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		var st: Dictionary = Net.shared.get("talllift_step", {})
		if st.is_empty() or int(st.get("n", 0)) <= done:
			await get_tree().physics_frame
			continue
		done = int(st["n"])
		var step := str(st["step"])
		if step == "done":
			break
		if step == "rebuild":
			_rebuild(at, true)
		elif step == "mixon":
			_guest_watch()
		elif step == "mixoff":
			_watching = false
			await get_tree().physics_frame
			tall_lift_says.rpc_id(1, step, _w)
			continue
		elif step == "gin":
			var me: Node3D = main.local_player()
			await _hold_still(me, lift.to_global(Vector3(0.0, 0.1, 0.3)), 10)
		elif step == "gout":
			var me: Node3D = main.local_player()
			var ax: Vector3 = (lift.global_transform.basis * Vector3.RIGHT).normalized()
			var want: float = float((lift.get("car_size") as Vector3).x) * 0.5 + 1.6
			var tt := 0.0
			var x_was := lift.to_local(me.global_position).x
			var why := {"ui_open": Net.ui_open, "floor": me.is_on_floor(), "held": me.get("_held_for_ground"), "land": me.get("_land_for"),
				"dead": me.get("dead"), "vehicle": me.get("vehicle") != null, "aboard": str(me.get("aboard"))}
			while tt < 8.0 and lift.to_local(me.global_position).x < want:
				Input.action_press("move_fwd")
				me.rotation.y = atan2(-ax.x, -ax.z)
				me.set("stamina", 1.0)
				await get_tree().physics_frame
				tt += get_physics_process_delta_time()
			Input.action_release("move_fwd")
			var l := lift.to_local(me.global_position)
			why["v"] = str(me.velocity.snapped(Vector3.ONE * 0.01))
			why["move"] = str(Controls.move_vector())
			why["x_was"] = snappedf(x_was, 0.01)
			why["t"] = snappedf(tt, 0.1)
			print("TALL_LIFT guest: walked out the back: %s, at x %.2f" % [str(why), l.x])
			tall_lift_says.rpc_id(1, step, {"x": l.x, "y": l.y, "why": why})
			continue
		elif step.begins_with("press"):
			lift.call("press", int(st.get("level", 0)))
		else:
			await _pause(0.3)
		tall_lift_says.rpc_id(1, step, _see())
	print("TALL_LIFT guest: done")
	get_tree().quit(0)
