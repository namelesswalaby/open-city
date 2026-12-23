extends Node
## Check: a prop frozen aboard the houseboat sails with it (item 680; core/prop.gd _pin_to_hull).
##     host:  -- --host --houseboatprop [--port=N] [--houseboatprop-break]
## A crate is put on the fore deck, frozen as a player's let-go does (grab_end with freeze), the hull is
## driven on until it has moved 20 m. Done: the crate is within 0.3 m of its place in the hull's space.
## A crate frozen on open ground stays where it is. Made fault: --houseboatprop-break (a frozen
## prop is not carried, as before item 680): P1 must FAIL. Ends with HOUSEBOATPROP: PASS or FAIL.

const PID := "_test_hbp"
const VEHICLE := "base:houseboat"
const Prop := preload("res://core/prop.gd")

var main: Node
var me: Node3D
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	Prop.break_pin = "--houseboatprop-break" in OS.get_cmdline_user_args()
	var level := float(main.city.water_level)
	var spot := _deep_water(level)
	if spot == Vector3.INF:
		_check(false, "P0 deep open water in the map")
		_end()
		return
	await _until(func(): return str(main.world_save.keys.get(1, "")) != "", 10.0)
	var key := str(main.world_save.keys.get(1, ""))
	main.world_save.data["players"][key]["home"] = PID
	main.world_save.data["players"][key]["door"] = "open"
	main.world_save.changed()
	var why: String = main.homes.place({"id": PID, "vehicle": VEHICLE, "at": [spot.x, spot.z], "yaw": 30.0, "height": level})
	await _until(func(): return main.homes.places.has(PID), 5.0)
	var hull: Node3D = main.homes.moving.get(PID, {}).get("hull")
	if why != "" or not is_instance_valid(hull):
		_check(false, "P0 the houseboat stands (%s)" % why)
		_end()
		return
	await _wait(5.0)
	var local_at := Vector3(0.0, -0.1, 6.0)
	var crate = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis.IDENTITY, hull.global_transform * local_at)})
	await _wait(1.0)
	var settled: Vector3 = hull.global_transform.affine_inverse() * crate.global_position
	crate.holder = 1                               # as the host's hand would have it
	crate.grab_end(true)
	await _wait(0.2)
	var pinned_local: Vector3 = hull.global_transform.affine_inverse() * crate.global_position
	var start: Vector3 = hull.global_position
	hull.autopilot = true
	hull.in_throttle = 1.0
	hull.in_steer = 0.5
	var t := 0.0
	while hull.global_position.distance_to(start) < 20.0 and t < 100.0:
		await _wait(0.25)
		t += 0.25
	var moved: float = hull.global_position.distance_to(start)
	await _wait(0.3)
	var now_local: Vector3 = hull.global_transform.affine_inverse() * crate.global_position
	var off := now_local.distance_to(pinned_local)
	_check(crate.freeze and moved >= 20.0 and off <= 0.3, "P1 a crate frozen on the deck (at %s, settled %s) after the hull moved %.1f m is %.3f m from its place in the hull's space (0.3)" % [pinned_local.snapped(Vector3.ONE * 0.01), settled.snapped(Vector3.ONE * 0.01), moved, off])
	var ground = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis.IDENTITY, main.ground(Vector3(0, 0, 0)) + Vector3(0, 0.6, 0))})
	await _wait(1.0)
	ground.holder = 1
	ground.grab_end(true)
	var g0: Vector3 = ground.global_position
	await _wait(1.0)
	_check(ground.freeze and ground.global_position.distance_to(g0) < 0.01, "P2 a crate frozen on open ground stays where it is")
	_end()


func _deep_water(level: float) -> Vector3:
	var city = main.city
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 6.0
			var ok := true
			for k in 9:
				var q := p + (Vector3(sin(k * PI / 4.0), 0.0, cos(k * PI / 4.0)) * 80.0 if k < 8 else Vector3.ZERO)
				if city.height(q.x, q.z) > level - 4.0:
					ok = false
					break
			if ok:
				return Vector3(p.x, level, p.z)
	return Vector3.INF


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", what])


func _end() -> void:
	if checks != 2:
		failed += 1
		print("CHECK FAIL: houseboatprop, %d verdicts, 2 expected" % checks)
	print("HOUSEBOATPROP: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()
