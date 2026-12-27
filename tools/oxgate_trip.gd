extends Node
## Check: Oxgate's filmed trip, driven and walked by a player from end to end (walaby, 2026-12-21: "full steam ahead on
## oxgate"; New Crucible row 278). Every step goes through what a player has: the use key, the walk key, the pedals and
## the wheel (player.gd auto_drive). Nothing is teleported after the first stand at Oxgate Motors.
##   T1  at Motors, the use key gets the player into a sedan of the front row that faces the highway;
##   T2  out of the lot, south, round at the Main Street junction (z 7950), north, into Gully's and a marked bay;
##   T3  out of the car, on foot round the building, in by the front doors, a meal ordered at the counter and served;
##   T4  back outside, the car is where it was left, and the use key gets back in;
##   T5  away by the other way: the north mouth, round at the Station Street junction (z 7650), and Motors again;
##   T6  round by Main a second time and in: the tray is on its table where it was, and the counter knows them.
## A drive fails if the car stops getting along (STUCK_S), is hurt, gets further than OFF_MOST from its line, or touches
## a lamp post of Motors' square (a scrape too slow to hurt it counts).
##     godot --headless --path . tools/oxgate_trip.tscn -- --solo --map=base:region
## Ends OXGATE_TRIP: PASS or FAIL. To see it fail: --oxgate-trip-break=wall (Gully's south mouth walled: T2),
## tow (the car taken away while they are inside: T4), tray (the meal's record lost on the drive: T6),
## lamp (one more post in Motors' driveway, where the car's side clips it: T2).
## --oxgate-trip-main: only out of Motors, then the whole of Main Street to Water Street and back (2026-12-22).
## --oxgate-trip-market: the car is put on Market Road out in the country, and driven in by it to Water and Main, round, and
## out again (Windows 720). --oxgate-trip-break=wall stands across it by the point building.
## --oxgate-trip-show, without --headless: fullscreen, through the player's own camera, to watch.
## No traffic, walkers or police, so it is the same every run; it does not say how the trip goes among them, and it
## looks at no red light.

const Q_MOTORS := Vector2i(-65, 78)
const Q_GULLYS := Vector2i(-64, 78)
const STUCK_S := 5.0
const OFF_MOST := 4.0
const HURT_MOST := 1.0
const AHEAD := 4.5              # metres along the line that the wheel is turned towards
# The world's metres, x east and z south, and the speed on the way to each, m/s. Right-hand traffic: south on x -6453.5.
const OUT := [[-6462, 7789.2, 4], [-6456.5, 7792, 4], [-6453.5, 7799, 5]]
const BY_MAIN := [[-6453.5, 7815, 9], [-6452.4, 7840, 9], [-6452.4, 7925, 12], [-6452.4, 7942, 5], [-6454.4, 7950, 4], [-6452.9, 7954.4, 3.5], [-6449.2, 7956.2, 3.5],
	[-6445.5, 7954.4, 3.5], [-6444.3, 7950, 4], [-6445.6, 7942, 4], [-6446.5, 7932, 6], [-6446.5, 7862, 11], [-6446.5, 7845, 5],
	[-6444.5, 7838, 4], [-6438, 7835, 4], [-6412, 7835, 5], [-6405.5, 7832.5, 4], [-6402.8, 7826, 4], [-6402.8, 7805, 4],
	[-6401.2, 7800.6, 3], [-6397.6, 7798.65, 2.5]]
const BACK_OUT := [[-6399.5, 7798.9, 2], [-6402.2, 7801, 2], [-6403, 7806, 2]]
const BY_STATION := [[-6402.8, 7795, 4], [-6402.8, 7772, 5], [-6405, 7767, 4], [-6410, 7765, 4], [-6436, 7765, 5],
	[-6443.5, 7762.5, 4], [-6446.5, 7756, 4], [-6446.5, 7740, 9], [-6446.5, 7675, 10], [-6445.6, 7660, 5], [-6445.6, 7650, 4], [-6447.1, 7645.6, 3.5],
	[-6450.8, 7643.8, 3.5], [-6454.5, 7645.6, 3.5], [-6455.7, 7650, 4], [-6454.4, 7658, 4], [-6453.5, 7668, 6], [-6453.5, 7765, 11], [-6454.5, 7777, 5],
	[-6459, 7784, 4], [-6466, 7789, 4], [-6468.8, 7795, 4], [-6469, 7801, 3]]
# --oxgate-trip-main: from the highway's corner west down the whole of Main Street to Water Street, round there, and back.
const MAIN := [[-6453.5, 7815, 9], [-6452, 7840, 9], [-6452, 7932, 9], [-6452, 7942.5, 3.5], [-6453.4, 7946.4, 3], [-6457.5, 7948, 3.5], [-6464, 7948, 5], [-6500, 7948, 10], [-8020, 7948, 14], [-8036, 7947.6, 5],
	[-8046, 7945.2, 3.5], [-8052, 7946, 3.5], [-8055, 7950, 3.5], [-8052, 7954.4, 3.5], [-8046, 7955.4, 3.5], [-8036, 7952.6, 4], [-8020, 7952, 8], [-6500, 7952, 14], [-6480, 7952, 4]]
# --oxgate-trip-market: Market Road's own places (farm_town_link), from the country to Water and Main; 2 m to the right of its middle both ways.
const MARKET := [[-7612.5, 7425.0], [-7675.0, 7500.0], [-7712.5, 7575.0], [-7750.0, 7650.0], [-7850.0, 7750.0], [-7950.0, 7850.0], [-8005.0, 7896.0], [-8041.0, 7939.2]]
const MARKET_ROUND := [[-8050, 7946.5, 3.5], [-8053.5, 7951.5, 3.5], [-8052, 7956, 3.5], [-8047, 7956.5, 3.5], [-8043.5, 7952.5, 3.5], [-8040.5, 7944.5, 3.5]]
const OUT_AGAIN := [[-6469, 7804, 4], [-6466.8, 7810, 4], [-6460.5, 7814, 4], [-6455.8, 7818, 4], [-6453.5, 7826, 5]]      # (north of the bench at z 7824.5)
# On foot, in Gully's square's own metres from its middle.
const TO_DOOR := [[-2.6, -2.6], [-21.5, -2.6], [-24.5, -0.6], [-31.5, -0.6], [-31.5, -12.0], [-26.5, -12.0]]
const TO_COUNTER := [[-22.0, -12.0], [-17.0, -12.1]]

var main: Node
var me: Node3D
var keeper: Node
var car: Node3D
var failed := 0
var fault := ""
var show := false


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--oxgate-trip-break="):
			fault = a.get_slice("=", 1)
		elif a == "--oxgate-trip-show":
			show = true
	call_deferred("run")


func _say(ok: bool, what: String) -> bool:
	print("OXGATE_TRIP %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
	return ok


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _flat(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


func _mid(q: Vector2i) -> Vector3:
	return Vector3(q.x * 100.0, 0.0, q.y * 100.0)


## The use key. Without a window the player has no camera and hears no keys (player.gd _unhandled_input), so there it is
## what the key calls.
func _use() -> void:
	if me.cam == null:
		me._use()
		await get_tree().physics_frame
		return
	for down in [true, false]:
		var ev := InputEventAction.new()
		ev.action = "use"
		ev.pressed = down
		ev.strength = 1.0 if down else 0.0
		Input.parse_input_event(ev)
		Input.flush_buffered_events()        # (headless nothing else hands it on in time)
		for i in 6:
			await get_tree().physics_frame


## Walks to each place by the walk key, facing it. "" or where they were stopped.
func _walk(from: Vector3, places: Array, last := 0.5) -> String:
	var why := ""
	Input.action_press("move_fwd")
	for i in places.size():
		var goal := Vector2(from.x + float(places[i][0]), from.z + float(places[i][1]))
		var left := _flat(me.global_position).distance_to(goal) / 1.5 + 4.0
		while _flat(me.global_position).distance_to(goal) > (last if i == places.size() - 1 else 0.8):
			var d := goal - _flat(me.global_position)
			me.rotation.y = atan2(-d.x, -d.y)
			await get_tree().physics_frame
			left -= get_physics_process_delta_time()
			if left < 0.0:
				var at := _flat(me.global_position) - _flat(from)
				why = "stopped at (%.1f, %.1f) on the way to (%.1f, %.1f), by %s" % [at.x, at.y, float(places[i][0]), float(places[i][1]), _near(me.global_position + Vector3.UP * 0.9, 0.9, [me])]
				break
		if why != "":
			break
	Input.action_release("move_fwd")
	return why


## What stands within `r` of a place.
func _near(at: Vector3, r: float, own: Array) -> String:
	var q := PhysicsShapeQueryParameters3D.new()
	var s := SphereShape3D.new()
	s.radius = r
	q.shape = s
	q.transform = Transform3D(Basis(), at)
	q.exclude = own.map(func(b): return (b as CollisionObject3D).get_rid())
	var out := {}
	for hit in me.get_world_3d().direct_space_state.intersect_shape(q, 8):
		out[str((hit["collider"] as Node).get_path()).right(70)] = true
	return str(out.keys())


## What the ground is like round a stuck car: its heights against the car's lowest point, and what its body touches.
func _look_round() -> void:
	var space := me.get_world_3d().direct_space_state
	var b: Vector3 = car.global_position
	print("OXGATE_TRIP   the car at %s, nose %s, tilt %.0f deg, wheels %s, touching %s" % [b.snapped(Vector3(0.01, 0.01, 0.01)), car.global_basis.z.snapped(Vector3(0.01, 0.01, 0.01)),
		rad_to_deg(car.global_basis.y.angle_to(Vector3.UP)), car.find_children("*", "VehicleWheel3D", true, false).map(func(w): return [w.is_in_contact(), snappedf(w.global_position.y - 0.34, 0.01)]), car.get_colliding_bodies()])
	for z in range(-6, 7):
		var row := ""
		for x in range(-6, 7):
			var from := b + Vector3(x, 3.0, z)
			var q := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 6.0)
			q.exclude = [car.get_rid(), me.get_rid()]
			var hit := space.intersect_ray(q)
			row += "%7s" % ("-" if hit.is_empty() else "%.2f" % (hit["position"].y - main.city.stand_on(Vector3(-6450, 0, 7950))))
		print("OXGATE_TRIP   z %.0f:%s" % [b.z + z, row])


## Drives the car along a line of [x, z, speed]. `back` drives it in reverse. "" or what went wrong.
func _drive(line: Array, back := false) -> String:
	var way := PackedVector2Array([_flat(car.global_position)])
	var want := [0.0]
	for p in line:
		way.append(Vector2(float(p[0]), float(p[1])))
		want.append(float(p[2]))
	var seg := 0
	var still := 0.0
	var began: float = car.health
	var off_most := 0.0
	var knock := 0.0
	var knock_at := Vector2.ZERO
	var before: Vector3 = car.linear_velocity
	var t := 0.0
	var top := 0.0
	var why := ""
	while true:
		var at := _flat(car.global_position)
		while seg < way.size() - 2 and (at - way[seg]).dot((way[seg + 1] - way[seg]).normalized()) >= way[seg].distance_to(way[seg + 1]):
			seg += 1
		var dir := (way[seg + 1] - way[seg]).normalized()
		var along := clampf((at - way[seg]).dot(dir), 0.0, way[seg].distance_to(way[seg + 1]))
		off_most = maxf(off_most, at.distance_to(way[seg] + dir * along))
		var to_end := at.distance_to(way[way.size() - 1])
		if seg == way.size() - 2 and (to_end < 0.7 or (at - way[seg + 1]).dot(dir) >= -0.2):
			break
		# the place on the line AHEAD metres on
		var left := AHEAD if not back else 3.0
		var s := seg
		var aim := way[seg] + dir * along
		while true:
			var room := aim.distance_to(way[s + 1])
			if room >= left or s == way.size() - 2:
				aim += (way[s + 1] - way[s]).normalized() * left       # (past the last place, on the same way, so that it ends straight)
				break
			left -= room
			s += 1
			aim = way[s]
		var local := car.to_local(Vector3(aim.x, car.global_position.y, aim.y))
		var turn := atan(2.6 * 2.0 * local.x / maxf(local.x * local.x + local.z * local.z, 0.5))
		var rolling: float = car.linear_velocity.dot(car.global_basis.z) * (-1.0 if back else 1.0)
		var speed: float = want[seg + 1]
		# slow in time for the next slower place
		var run_on := at.distance_to(way[seg + 1])
		for i in range(seg + 2, way.size()):
			speed = minf(speed, sqrt(want[i] * want[i] + 2.0 * 2.5 * run_on))
			run_on += way[i - 1].distance_to(way[i])
		speed = minf(speed, sqrt(2.0 * 2.0 * maxf(run_on, 0.0)) + 0.6)
		var gas := clampf((speed - rolling) * 0.55, 0.0, 1.0)
		me.auto_drive = Vector3(-gas if back else gas, clampf(turn / float(car.max_steer), -1.0, 1.0), clampf((rolling - speed - 0.25) * 0.6, 0.0, 1.0))
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		top = maxf(top, rolling)
		var jump: float = (car.linear_velocity - before).length()
		if jump > knock:
			knock = jump
			knock_at = at
		before = car.linear_velocity
		still = still + dt if car.linear_velocity.length() < 0.4 else 0.0
		if still > STUCK_S:
			_look_round()
			why = "stuck at (%.1f, %.1f), by %s" % [at.x, at.y, _near(car.global_position + Vector3.UP * 0.6, 2.8, [car, me])]
			break
		if off_most > OFF_MOST:
			why = "%.1f m off its line at (%.1f, %.1f)" % [off_most, at.x, at.y]
			break
		if me.vehicle != car:
			why = "no longer at the wheel, at (%.1f, %.1f)" % [at.x, at.y]
			break
		var posts := _motors_posts()
		if posts != null and car.get_colliding_bodies().has(posts):
			why = "touched a lamp post of Motors' at (%.1f, %.1f)" % [at.x, at.y]
			break
	# stop
	var held := 0.0
	while held < 4.0 and me.vehicle == car and car.linear_velocity.length() > 0.15:
		me.auto_drive = Vector3(0, 0, 1)
		await get_tree().physics_frame
		held += get_physics_process_delta_time()
	print("OXGATE_TRIP   %.0f s, up to %.1f m/s, at most %.1f m off the line, hardest knock %.2f m/s in a step at (%.1f, %.1f), health %.0f to %.0f" % [
		t, top, off_most, knock, knock_at.x, knock_at.y, began, car.health])
	if why == "" and began - float(car.health) > HURT_MOST:
		why = "the car was hurt: %.0f to %.0f" % [began, car.health]
	return why


func _cafe() -> Node3D:
	var root = main.city.cells.get(Q_GULLYS, {}).get("root")
	return (root as Node).find_child("OutFastFoodGullys", true, false) as Node3D if root != null else null


## The posts standing in Motors' square, all in one body (core/square.gd _street_lamps). null when the square is not there.
func _motors_posts() -> StaticBody3D:
	var root = main.city.cells.get(Q_MOTORS, {}).get("root")
	return (root as Node).get_node_or_null("Lamps") as StaticBody3D if is_instance_valid(root) else null


func _tray() -> Node3D:
	return keeper.holder.get_node_or_null("Tray/Board") as Node3D if is_instance_valid(keeper.holder) else null


func _meal() -> Dictionary:
	return Net.shared.get("gullys_meal", {})


func _voice() -> String:
	var v = keeper.holder.get_node_or_null("Counter") if is_instance_valid(keeper.holder) else null
	return str(v.text) if v != null else "(no counter)"


## A sedan of the lot's front row that faces the highway, as the game stood it there.
func _pick_car() -> Node3D:
	var best: Node3D = null
	for v in get_tree().get_nodes_in_group("vehicles"):
		var at: Vector3 = v.global_position - _mid(Q_MOTORS)
		if absf(at.x - 19.6) < 2.0 and absf(at.z) < 16.0 and v.global_basis.z.x > 0.9 and str(v.def_id) == "base:sedan":
			if best == null or at.z < best.global_position.z - _mid(Q_MOTORS).z:
				best = v
	return best


func _get_in(what: String) -> bool:
	var got: Dictionary = main.offers.look(me).duplicate()
	await _use()
	var t := 0.0
	while me.vehicle != car and t < 4.0:
		await _wait(0.1)
		t += 0.1
	return _say(me.vehicle == car, "%s: the offer was '%s', at the wheel after %.1f s: %s" % [what, got.get("label", ""), t, me.vehicle == car])


func _get_out() -> void:
	me.auto_drive = null
	await _use()
	var t := 0.0
	while me.vehicle != null and t < 4.0:
		await _wait(0.1)
		t += 0.1
	await _wait(0.6)


func run() -> void:
	main = get_parent()
	get_tree().create_timer(560.0).timeout.connect(func():
		print("OXGATE_TRIP: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	if show:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
		get_window().grab_focus()
	Net.ui_open = false
	me = main.local_player()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n != self and n.get_script() != null and str(n.get_script().resource_path).ends_with("scripts/gullys_meal.gd"):
			keeper = n
	if not _say(keeper != null, "Gully's meal keeper is loaded"):
		return _done()
	await _trip()
	_done()


func _trip() -> void:
	var motors := _mid(Q_MOTORS)
	var gullys := _mid(Q_GULLYS)
	var at := motors + Vector3(31, 0, -4)
	at.y = main.city.stand_on(at) + 1.5
	me.teleport(at)
	var t := 0.0
	while t < 90.0 and (not main.city.is_loaded(Q_MOTORS) or _cafe() == null or _pick_car() == null):
		await _wait(0.5)
		t += 0.5
	await _wait(2.0)
	car = _pick_car()
	if not _say(car != null, "T1 a sedan facing the highway stands in Motors' front row (after %.1f s)" % t):
		return
	at = car.global_position + Vector3(3.4, 0, -1.2)
	at.y = main.city.stand_on(at) + 1.0
	me.teleport(at)
	await _wait(1.0)
	var d := _flat(car.global_position) - _flat(me.global_position)
	me.rotation.y = atan2(-d.x, -d.y)
	await _wait(0.4)
	if not await _get_in("T1 at Motors"):
		return
	if not _say(_motors_posts() != null, "T1 Motors' lamp posts are standing, for the drives to keep clear of"):
		return

	if fault == "lamp":
		var post := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(0.22, 2.0, 0.22)      # (a lot post's own width)
		post.shape = box
		_motors_posts().add_child(post)
		var p := car.global_position + Vector3(8.4, 0, car.body_size.x * 0.5 + 0.05)      # (6 cm into the side's way, ahead on the way out)
		p.y = main.city.stand_on(p) + 1.0
		post.global_position = p

	if fault == "wall":
		var wall := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1.0, 6.0, 12.0)
		cs.shape = box
		wall.add_child(cs)
		wall.name = "TheWall"
		main.add_child(wall)
		var w := Vector3(-6430, 0, 7835)
		if "--oxgate-trip-main" in OS.get_cmdline_user_args():
			w = Vector3(-6560, 0, 7950)      # (across Main, a block in from the highway)
		if "--oxgate-trip-market" in OS.get_cmdline_user_args():
			w = Vector3(-8000, 0, 7900)
		w.y = main.city.stand_on(w)
		wall.global_position = w

	if "--oxgate-trip-market" in OS.get_cmdline_user_args():
		await _market()
		return
	if "--oxgate-trip-main" in OS.get_cmdline_user_args():
		var went := await _drive(OUT + MAIN)
		_say(went == "", "the whole of Main Street, from the highway to Water Street and back: %s" % ("driven" if went == "" else went))
		return
	var why := await _drive(OUT + BY_MAIN)
	if not _say(why == "", "T2 Motors to Gully's by Main Street: %s" % ("driven" if why == "" else why)):
		return
	await _get_out()
	if not _say(me.vehicle == null, "T3 out of the car"):
		return
	var parked := car.global_transform
	why = await _walk(gullys, TO_DOOR)
	_say(why == "", "T3 on foot from the bay to the doors: %s" % ("walked" if why == "" else why))
	if why != "":
		return
	why = await _walk(gullys, TO_COUNTER, 0.3)
	if not _say(why == "", "T3 in by the front doors to the counter: %s" % ("walked" if why == "" else why)):
		return
	me.rotation.y = -PI / 2.0
	await _wait(0.6)
	var got: Dictionary = main.offers.look(me)
	await _use()
	await _wait(0.5)
	_say(str(_meal().get("stage", "")) == "ordered", "T3 the counter's offer was '%s' and the order is taken: '%s'" % [got.get("label", ""), _voice()])
	t = 0.0
	while str(_meal().get("stage", "")) != "served" and t < 15.0:
		await _wait(0.25)
		t += 0.25
	var tray := _tray()
	if not _say(str(_meal().get("stage", "")) == "served" and tray != null, "T3 served after %.1f s, a tray on booth %d's table" % [t, int(_meal().get("booth", -1)) + 1]):
		return
	var tray_at := tray.global_position

	if fault == "tow":
		car.global_position += Vector3(0, 0.5, 40)
	var out_again := TO_COUNTER.duplicate()
	out_again.reverse()
	var home := TO_DOOR.duplicate()
	home.reverse()
	why = await _walk(gullys, out_again.slice(1) + home + [[1.0, -3.0]], 1.0)
	_say(why == "", "T4 out by the doors and back to the bay: %s" % ("walked" if why == "" else why))
	var moved := parked.origin.distance_to(car.global_position)
	if not _say(moved < 0.3, "T4 the car is %.2f m from where it was left" % moved):
		return
	d = _flat(car.global_position) - _flat(me.global_position)
	me.rotation.y = atan2(-d.x, -d.y)
	await _wait(0.4)
	if not await _get_in("T4 at the bay"):
		return

	why = await _drive(BACK_OUT, true)
	if not _say(why == "", "T5 backed out of the bay: %s" % ("done" if why == "" else why)):
		return
	why = await _drive(BY_STATION)
	if not _say(why == "", "T5 Gully's to Motors by Station Street: %s" % ("driven" if why == "" else why)):
		return
	var line: String = str(_meal().get("line", ""))
	print("OXGATE_TRIP   from Motors, Gully's square is %s; the counter's line is '%s'" % ["still there" if _cafe() != null else "gone", line])
	if fault == "tray":
		Net.shared["gullys_meal"] = {}

	why = await _drive(OUT_AGAIN + BY_MAIN.slice(1))          # (the first place is behind them there)
	if not _say(why == "", "T6 Motors to Gully's again: %s" % ("driven" if why == "" else why)):
		return
	await _get_out()
	why = await _walk(gullys, TO_DOOR + TO_COUNTER, 0.5)
	_say(why == "", "T6 on foot and in again: %s" % ("walked" if why == "" else why))
	await _wait(1.0)
	tray = _tray()
	_say(tray != null and tray.global_position.distance_to(tray_at) < 0.02, "T6 the tray is where it was left: %s" % ("%.3f m" % tray.global_position.distance_to(tray_at) if tray != null else "there is none"))
	_say(_voice() == str(keeper.conf["lines"]["back"]) % (int(_meal().get("booth", -1)) + 1), "T6 the counter: '%s'" % _voice())


## Market Road: 2 m to the right of its middle, in to Water and Main, round there, and out again.
func _market() -> void:
	var road := MARKET.map(func(p): return Vector2(p[0], p[1]))
	var side := func(k: int, to_town: bool) -> Vector2:
		var a: Vector2 = road[maxi(k - 1, 0)]
		var b: Vector2 = road[mini(k + 1, road.size() - 1)]
		var dir := (b - a).normalized() * (1.0 if to_town else -1.0)
		return road[k] + Vector2(-dir.y, dir.x) * 2.0
	var line := []
	for k in range(1, road.size()):
		var p: Vector2 = side.call(k, true)
		line.append([p.x, p.y, 5 if k == road.size() - 1 else 11])
	line += MARKET_ROUND
	for k in range(road.size() - 1, 0, -1):
		var p: Vector2 = side.call(k, false)
		line.append([p.x, p.y, 5 if k == road.size() - 1 else 11])
	var from: Vector2 = side.call(0, true)
	var to := Vector2(line[0][0], line[0][1]) - from
	var there := Vector3(from.x, 0, from.y)
	there.y = main.city.stand_on(there) + 0.8
	car.global_transform = Transform3D(Basis(Vector3.UP, atan2(to.x, to.y)), there)
	car.linear_velocity = Vector3.ZERO
	car.angular_velocity = Vector3.ZERO
	var t := 0.0
	while t < 60.0 and not main.city.is_loaded(Vector2i(-80, 79)):      # (held still until the town's end of it is there)
		car.global_transform = Transform3D(Basis(Vector3.UP, atan2(to.x, to.y)), there)
		car.linear_velocity = Vector3.ZERO
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	await _wait(1.5)
	if not _say(_flat(car.global_position).distance_to(from) < 3.0 and me.vehicle == car, "the car stands on Market Road in the country, %.1f m from its place" % _flat(car.global_position).distance_to(from)):
		return
	var went := await _drive(line)
	_say(went == "", "Market Road in to Water and Main, round, and out again: %s" % ("driven" if went == "" else went))


func _done() -> void:
	me.auto_drive = null
	if show:
		await _wait(4.0)
	print("OXGATE_TRIP: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)
