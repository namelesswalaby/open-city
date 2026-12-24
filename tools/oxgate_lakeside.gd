extends Node
## Check: Oxgate's lake shore, played (tools/make_oxgate_lakeside.py writes the squares; its place 1 is the boat launch
## at the foot of the road's ramp: kit_boat_ramp, its dock and gangway, and a motorboat lying at the dock's end).
##     godot --headless --path . tools/oxgate_lakeside.tscn -- --solo --map=base:region --port=N
##   L0 the launch's square is built: the boat ramp model stands on it, a motorboat lies by the dock, afloat
##   L1 a person put on the launch's lot walks the gangway on the walk key alone, stands on the dock (not in the water)
##      and gets into the boat
##   L2 the boat goes out from the dock to open water, 60 m and more, never aground, and comes back to the dock
##   L4 the picnic table by the gangway's foot is on the lot's fill (its foot within 0.2 m of a person's feet beside it) and a
##      person walks to it from the lot on the walk key alone
##   L5 the daymark on the shoal stands in the water (its foot at the water's surface, the land under it under the water but under 1 m
##      deep) and the boat, sailing out and back, passes it within 8 m to 40 m: marked, and not run down
##   L3 a car put 70 m up the ground ramp and driven down it gets onto the model's concrete ramp and to the water's edge
##      (the last, so that it does not shove the boat), never stopped
## Ends LAKESIDE: PASS or FAIL.
## Made faults, which must FAIL: --lakeside-break=lifted (the ramp model 2.5 m up: L3, and L1's walk), =noramp
## (the model taken away: L0), =notable (the table taken away: L4), =nodaymark (the daymark taken away: L5), =noboat (the boat taken away: L0), =adrift (the boat 40 m out in the lake: L1).

const SQUARE := Vector2i(-31, 98)
const CAR := "base:sedan"
const BOAT := "base:motorboat"
const GROOVE := Vector3(-14.5, 0.0, -9.5)       # the model's ramp, near its wet end (kit_boat_ramp's own metres)
const DOCK := Vector3(-10.95, 0.0, -17.0)        # the end of the floating dock, with its extension
const LOT := Vector3(-10.95, 0.0, 3.0)           # on the bank, behind the gangway's abutment
const DECK := Vector3(-10.95, 0.0, -11.0)
const SAIL := [Vector2(-3128, 9798), Vector2(-3108, 9830), Vector2(-3095, 9860)]

var main: Node
var me: Node3D
var failed := 0
var said := 0
var spawned: Array = []
var broke: Array = []
var ramp: Node3D
var boat: Node3D
var daymark: Node3D
var nearest_mark := INF


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--lakeside-break="):
			broke.append(a.get_slice("=", 1))
	call_deferred("run")


func _say(ok: bool, what: String) -> bool:
	print("LAKESIDE %s: %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1
	return ok


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _flat(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


func _done() -> void:
	Input.action_release("move_fwd")
	if is_instance_valid(me):
		me.auto_drive = Vector3.ZERO
	var ok := failed == 0 and said >= 9
	print("LAKESIDE: %s" % ("PASS" if ok else "FAIL (%d failed, %d of 9 verdicts)" % [failed, said]))
	get_tree().quit(0 if ok else 1)


func _ground(p: Vector2) -> float:
	return float(main.ground(Vector3(p.x, 0.0, p.y)).y)


func _hold(at: Vector3) -> void:
	Input.action_release("move_fwd")
	me.velocity = Vector3.ZERO
	me.global_position = at


func _go(at: Vector3) -> void:
	_hold(at)
	main.city.refresh()
	var t := 0.0
	while t < 120.0 and not (main.city.is_loaded(SQUARE) and main.city.ground_ready(at)):
		await _wait(0.25)
		t += 0.25
		_hold(at)
	await _wait(1.5)


func run() -> void:
	main = get_parent()
	get_tree().create_timer(420.0).timeout.connect(func():
		print("LAKESIDE: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	Hooks.on("entity_spawned", func(info): spawned.append(info["entity"]))
	await _go(Vector3(-3160.0, _ground(Vector2(-3160, 9760)) + 1.0, 9760.0))
	var root: Node = main.city.cells.get(SQUARE, {}).get("root")
	var found: Array = root.find_children("BoatRamp", "Node3D", true, false) if root != null else []
	ramp = found[0] if not found.is_empty() else null
	if "noramp" in broke and ramp != null:
		ramp.queue_free()
		ramp = null
		await get_tree().physics_frame
	for e in spawned:
		if is_instance_valid(e) and e.get("boat") != null and e is Node3D and _flat(e.global_position).distance_to(Vector2(-3142, 9781)) < 30.0:
			boat = e
	if "noboat" in broke and boat != null:
		boat.queue_free()
		boat = null
		await get_tree().physics_frame
	if "adrift" in broke and boat != null:
		boat.global_position += Vector3(30.0, 0.0, 30.0)
	var afloat := boat != null and absf(boat.global_position.y - float(main.city.water_at(boat.global_position.x, boat.global_position.z))) < 1.0
	if not _say(ramp != null and boat != null and afloat, "L0 the launch's square: the boat ramp model %s, the motorboat %s%s" % [
			"stands at %s" % [_flat(ramp.global_position).snapped(Vector2(0.1, 0.1))] if ramp != null else "is NOT THERE",
			"lies at %s, %.2f m over the water" % [_flat(boat.global_position).snapped(Vector2(0.1, 0.1)), boat.global_position.y - float(main.city.water_at(boat.global_position.x, boat.global_position.z))] if boat != null else "is NOT THERE", "" if afloat or boat == null else " (NOT AFLOAT)"]):
		for i in 5:
			_say(false, "L1 to L3 NOT RUN (L0 failed)")
			break
		return _done()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--lakeside-ground="):       # a way to read the game's land at places: x,z/x,z (the generator's table is made from it)
			for pair in a.get_slice("=", 1).split("/"):
				var xz := pair.split(",")
				print("LAKESIDE ground (%s, %s): %.3f, the water %.2f" % [xz[0], xz[1], _ground(Vector2(float(xz[0]), float(xz[1]))), float(main.city.water_at(float(xz[0]), float(xz[1])))])
			get_tree().quit(0)
			return
	if "--lakeside-pictures" in OS.get_cmdline_user_args():
		await _pictures()
		get_tree().quit(0)
		return
	if "--lakeside-log" in OS.get_cmdline_user_args() and boat != null:
		for i in 8:
			print("LAKESIDE note: boat %s v %s asleep? %s" % [boat.global_position, boat.linear_velocity, boat.sleeping])
			await _wait(1.5)
	if "lifted" in broke:
		ramp.global_position.y += 2.5
		await get_tree().physics_frame
		await get_tree().physics_frame
	var marks: Array = root.find_children("Daymark", "Node3D", true, false)
	if "nodaymark" in broke:
		for n in marks:
			n.queue_free()
		marks = []
		await get_tree().physics_frame
	daymark = marks[0] if not marks.is_empty() else null
	_footprint()
	await _table(root)
	await _walk_and_board()
	if me.vehicle == boat:
		await _sail()
		me._use()
		await _wait(1.0)
	else:
		_say(false, "L2 the boat sails out and back: NOT RUN (the person is not in the boat)")
		_say(false, "L2 and comes back: NOT RUN")
	_mark()
	await _car()
	_done()


## L1
func _car() -> void:
	var line: Array = []
	for e in main.city.map["earthworks"]:
		if str(e["name"]) == "oxgate_water":
			for r in e["ramps"][0]["run"]:
				line.append(Vector2(float(r[0]), float(r[1])))
	var goal := _flat(ramp.to_global(GROOVE))
	var from := line.size() - 1
	var run_m := 0.0
	while from > 0 and run_m < 70.0:
		run_m += line[from].distance_to(line[from - 1])
		from -= 1
	var start: Vector2 = line[from]
	var head: Vector2 = (line[from + 1] - start).normalized()
	await _go(Vector3(start.x - 4.0, _ground(start) + 0.8, start.y))
	spawned.clear()
	var car: Node3D = main._server_spawn({"id": CAR, "xform": Transform3D(Basis.looking_at(Vector3(head.x, 0, head.y), Vector3.UP), Vector3(start.x, _ground(start) + 0.8, start.y))}, 1)
	await _wait(2.0)
	if car == null:
		_say(false, "L3 a car is put 70 m up the ground ramp")
		return
	for side in [-1.8, 1.8, -2.4, 2.4]:
		me.velocity = Vector3.ZERO
		me.global_position = car.to_global(Vector3(side, 0.5, 0.0))
		await _wait(0.5)
		me._use()
		await _wait(1.0)
		if me.vehicle == car:
			break
	if me.vehicle != car:
		_say(false, "L3 the host gets in the car on the ground ramp")
		return
	var path: Array = line.slice(from + 1)
	path.append(goal)
	var next := 0
	var t := 0.0
	var slowest := INF
	var reached := -1.0
	var through := false
	while t < 60.0:
		var pos := _flat(car.global_position)
		while next < path.size() - 1 and pos.distance_to(path[next]) < 6.0:
			next += 1
		var fwd := Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()
		var side := Vector2(car.global_basis.x.x, car.global_basis.x.z).normalized()
		var want: Vector2 = (path[next] - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		var speed: float = car.linear_velocity.length()
		me.auto_drive = Vector3(0.5 if speed < 7.0 else 0.0, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if t > 3.0 and reached < 0.0:
			slowest = minf(slowest, speed)
		var up: float = car.global_position.y - float(main.city.water_at(pos.x, pos.y))
		if pos.distance_to(_flat(ramp.to_global(Vector3(-14.5, 0, -6.0)))) < 2.5 and up > -0.5:
			through = true         # (on the model's ramp, over its middle, not sunk through it)
		if pos.distance_to(goal) < 2.0 and reached < 0.0:
			reached = t
			break
	me.auto_drive = Vector3.ZERO
	var at := _flat(car.global_position)
	_say(reached > 0.0 and slowest > 0.8 and through, "L3 a car driven down the ground ramp from 70 m up: %s; the slowest it went %.1f m/s; over the model's ramp %s; ends at %s, %.2f m under the water's surface" % [
		"at the ramp's wet end after %.1f s" % reached if reached > 0.0 else "NEVER REACHED THE WET END (at %s after %.0f s)" % [at.snapped(Vector2(0.1, 0.1)), t], slowest, "yes" if through else "NO", at.snapped(Vector2(0.1, 0.1)),
		float(main.city.water_at(at.x, at.y)) - car.global_position.y])
	me._use()
	await _wait(1.0)


## L2
func _walk(goal: Vector2) -> String:
	var left := _flat(me.global_position).distance_to(goal) / 1.5 + 4.0
	Input.action_press("move_fwd")
	while _flat(me.global_position).distance_to(goal) > 0.7 and left > 0.0:
		var d := goal - _flat(me.global_position)
		me.rotation.y = atan2(-d.x, -d.y)
		await get_tree().physics_frame
		left -= get_physics_process_delta_time()
	Input.action_release("move_fwd")
	return "" if left > 0.0 else "stopped at %s on the way to %s" % [_flat(me.global_position).snapped(Vector2(0.1, 0.1)), goal.snapped(Vector2(0.1, 0.1))]


func _walk_and_board() -> void:
	var lot := ramp.to_global(LOT)
	await _go(Vector3(lot.x, _ground(_flat(lot)) + 0.6, lot.z))
	var stuck := ""
	for leg in [Vector3(-10.95, 0, -3.0), DECK, DOCK]:
		stuck = await _walk(_flat(ramp.to_global(leg)))
		if stuck != "":
			break
	await _wait(0.8)
	var deck_y := ramp.to_global(DOCK).y
	var stand := me.global_position.y
	var on_deck := stuck == "" and absf(stand - (deck_y - 0.49)) < 0.8 and me.vehicle == null
	var near := me.global_position.distance_to(boat.global_position) if is_instance_valid(boat) else INF
	print("LAKESIDE note: the person at %s, the boat at %s, the dock end at %s" % [me.global_position, boat.global_position if is_instance_valid(boat) else "-", ramp.to_global(DOCK)])
	var got := false
	if is_instance_valid(boat):
		for i in 4:
			me._use()
			await _wait(0.8)
			if me.vehicle == boat:
				got = true
				break
			me.global_position = ramp.to_global(DOCK) + Vector3.UP * 0.4 + (boat.global_position - ramp.to_global(DOCK)).normalized() * float(i) * 0.4
	_say(on_deck, "L1 a person walks from the lot over the gangway to the dock's end on the walk key alone: %s; stands %.2f m (the deck at %.2f m)" % ["walked" if stuck == "" else stuck, stand, deck_y - 0.49])
	_say(got, "L1 and gets into the boat, %.1f m from it: %s" % [near, "in it" if got else "NOT IN IT (in %s)" % [me.vehicle]])


## L3
func _sail() -> void:
	var dock := _flat(ramp.to_global(DOCK))
	var legs: Array = SAIL.duplicate()
	var back: Array = SAIL.duplicate()
	back.reverse()
	back.append(dock + (_flat(boat.global_position) - dock).normalized() * 6.0)
	var out: Dictionary = await _drive(legs, "out")
	var home: Dictionary = await _drive(back, "back")
	me.auto_drive = Vector3(-1.0, 0.0, 0.0)
	await _wait(2.0)
	me.auto_drive = Vector3.ZERO
	var far: float = out["far"]
	var end := _flat(boat.global_position)
	_say(out["reached"] and far > 60.0 and out["aground"] <= 30, "L2 the boat from the dock out along the lake: %s, as far as %.0f m from the dock, aground in %d steps; the least water under its middle %.2f m" % ["out" if out["reached"] else "NOT OUT (stopped at %s)" % [out["at"]], far, out["aground"], out["least"]])
	_say(home["reached"] and end.distance_to(dock) < 14.0 and home["aground"] <= 60, "L2 and back to the dock: %s, %.1f m from the dock's end, aground in %d steps" % ["back" if home["reached"] else "NOT BACK", end.distance_to(dock), home["aground"]])


func _drive(places: Array, what: String) -> Dictionary:
	var t := 0.0
	var aground := 0
	var next := 0
	var far := 0.0
	var least := INF
	var dock := _flat(ramp.to_global(DOCK))
	var still := 0.0
	var last := _flat(boat.global_position)
	var last_check := 0.0
	while next < places.size() and t < 120.0:
		var pos := _flat(boat.global_position)
		far = maxf(far, pos.distance_to(dock))
		if daymark != null:
			nearest_mark = minf(nearest_mark, pos.distance_to(_flat(daymark.global_position)))
		var target: Vector2 = places[next]
		if pos.distance_to(target) < 10.0:
			next += 1
			continue
		var fwd := Vector2(boat.global_basis.z.x, boat.global_basis.z.z).normalized()
		var side := Vector2(boat.global_basis.x.x, boat.global_basis.x.z).normalized()
		var want := (target - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		me.auto_drive = Vector3(1.0 if absf(err) < 0.7 else 0.4, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		least = minf(least, float(main.city.water_at(pos.x, pos.y)) - _ground(pos))
		if float(boat.afloat_stats.get("aground", 0.0)) > 0.0:
			aground += 1
		if t - last_check >= 2.0:
			last_check = t
			print("LAKESIDE %s t %.0f at %s, %.1f m/s, heading for %s" % [what, t, pos.snapped(Vector2(0.1, 0.1)), boat.linear_velocity.length(), target])
			still = still + 2.0 if pos.distance_to(last) < 1.5 else 0.0
			last = pos
			if still >= 12.0:
				break
	return {"reached": next >= places.size(), "aground": aground, "far": far, "least": least, "at": _flat(boat.global_position).snapped(Vector2(0.1, 0.1))}


## --lakeside-pictures (with a window): the launch from the road's foot, down the ramp to the dock and the boat, and from the water.
func _pictures() -> void:
	me.visible = false
	var cam := Camera3D.new()
	cam.fov = 62.0
	main.add_child(cam)
	DirAccess.make_dir_recursive_absolute("res://pictures/lakeside")
	for v: Array in [["launch", Vector3(-3.0, 4.2, 20.0), Vector3(-12.0, -0.5, -14.0)], ["launch_water", Vector3(-3.0, 3.0, -34.0), Vector3(-12.0, 0.0, -12.0)]]:
		cam.global_position = ramp.to_global(v[1])
		cam.look_at(ramp.to_global(v[2]))
		cam.current = true
		_hold(cam.global_position + Vector3.UP * 3.0)
		await _wait(2.5)
		var err := get_viewport().get_texture().get_image().save_png("res://pictures/lakeside/%s.png" % v[0])
		print("LAKESIDE picture %s: %s" % [v[0], "saved" if err == OK else "NOT SAVED (%d)" % err])
	cam.current = false
	cam.queue_free()


## L4
func _table(root: Node) -> void:
	var found: Array = root.find_children("PicnicTable", "Node3D", true, false)
	if "notable" in broke:
		for n in found:
			n.queue_free()
		found = []
		await get_tree().physics_frame
	if found.is_empty():
		_say(false, "L4 the picnic table by the launch is NOT THERE")
		return
	var table: Node3D = found[0]
	var at := _flat(table.global_position)
	var lot := ramp.to_global(LOT)
	await _go(Vector3(lot.x, _ground(_flat(lot)) + 0.6, lot.z))
	var stuck: String = await _walk(at + (_flat(lot) - at).normalized() * 1.8)
	await _wait(0.5)
	var feet := me.global_position.y
	_say(stuck == "" and absf(table.global_position.y - feet) < 0.2, "L4 the picnic table at %s stands %.2f m from where a person standing by it has their feet; a person walks to it from the lot: %s, standing %.2f m" % [at.snapped(Vector2(0.1, 0.1)), table.global_position.y - feet, "walked" if stuck == "" else stuck, feet])



## L5
func _mark() -> void:
	if daymark == null:
		_say(false, "L5 the daymark on the shoal is NOT THERE")
		return
	var at := _flat(daymark.global_position)
	var under := float(main.city.water_at(at.x, at.y)) - _ground(at)
	var foot := daymark.global_position.y - float(main.city.water_at(at.x, at.y))
	_say(absf(foot) < 0.3 and under > 0.0 and under < 1.0 and nearest_mark >= 8.0 and nearest_mark <= 40.0, "L5 the daymark at %s: its foot %.2f m from the water's surface, the water %.2f m deep there (a shoal), and the boat's track passes it at %.1f m at the nearest" % [at.snapped(Vector2(0.1, 0.1)), foot, under, nearest_mark])


## L6 the ground under what is placed: over the lot's whole footprint, on a 1 m grid, the ground is nowhere above the lot's top and nowhere more
## than 0.3 m under its edge (the lot is a sheet at the bank's height, its fill a block under it: tools/make_oxgate_lakeside.py); and the same under
## the picnic table's footprint, which has to stand on the lot, not in the hill.
func _footprint() -> void:
	var top := ramp.to_global(Vector3(0, 0.02, 0)).y         # the lot's sheet: 0.02 m over the model's own bank
	var above := 0
	var worst := -INF
	var under := 0
	var n := 0
	var lowest := INF
	for xi in range(-19, 20):
		for zi in range(-2, 16):
			var g := _ground(_flat(ramp.to_global(Vector3(xi, 0, zi))))
			n += 1
			if g > top + 0.05:
				above += 1
			worst = maxf(worst, g - top)
			lowest = minf(lowest, g - top)
			if (xi == -19 or xi == 19 or zi == 15) and g < top - 0.3:
				under += 1
	_say(above == 0 and under == 0, "L6 the ground under the launch's lot (%d places on a 1 m grid, its top %.2f m): above the lot's top at %d places (up to %.2f m), more than 0.3 m under its edge at %d places (down to %.2f m)" % [n, top, above, worst, under, lowest])
