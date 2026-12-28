extends "res://tools/oxgate_trip.gd"
## Check (the town walk of 2026-12-23, card T01): the streets that came with the university quad (Windows 734) and the porch
## houses (Windows 738), driven as tools/oxgate_trip.gd drives (player.gd auto_drive, the pedals and the wheel):
##   D1 from Motors' front row (T1) out, round onto Main at the highway, west along Main to Sixth Street, right up Sixth to Station
##      Street, right along Station Street its whole length to Eleventh;
##   D2 the car is set down at the west mouth of the porch square (-71, 85)'s alley (a teleport: no street joins them yet in this
##      tool) and driven through it to the east mouth.
## A drive fails as the trip's do: stuck STUCK_S, hurt, or OFF_MOST from its line.
##     godot --headless --path . tools/oxgate_drive_quad.tscn -- --solo --map=base:region
## Ends OXGATE_TRIP: PASS or FAIL. --oxgate-trip-break=wall stands a wall across Station Street and must FAIL.

const QUAD_LINE := [[-6453.5, 7815, 9], [-6452, 7840, 9], [-6452, 7932, 9], [-6452, 7942.5, 3.5], [-6453.4, 7946.4, 3], [-6457.5, 7948, 3.5],
	[-6464, 7948, 5], [-6500, 7948, 10], [-7222, 7948, 12], [-7236, 7946.5, 4], [-7244, 7941, 3.5], [-7248, 7932, 4], [-7248, 7860, 9],
	[-7248, 7672, 10], [-7246.5, 7662, 4], [-7241, 7655, 3.5], [-7232, 7652, 4], [-7190, 7652, 9], [-6680, 7652, 11], [-6668, 7652, 4]]
const ALLEY := Vector2(-7100, 8500)
const ALLEY_LINE := [[-7137, 8503.8, 3], [-7131, 8500, 3], [-7069, 8500, 4], [-7063, 8503.8, 3], [-7052, 8503.8, 3]]


func _trip() -> void:
	var motors := _mid(Q_MOTORS)
	var at := motors + Vector3(31, 0, -4)
	at.y = main.city.stand_on(at) + 1.5
	me.teleport(at)
	var t := 0.0
	while t < 90.0 and (not main.city.is_loaded(Q_MOTORS) or _pick_car() == null):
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
	if fault == "wall":
		var wall := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		cs.shape = BoxShape3D.new()
		cs.shape.size = Vector3(1.0, 6.0, 12.0)
		wall.add_child(cs)
		main.add_child(wall)
		wall.global_position = Vector3(-6900, main.city.stand_on(Vector3(-6900, 0, 7650)), 7650)
	var why := await _drive(OUT + QUAD_LINE)
	if not _say(why == "", "D1 Motors, Main Street west to Sixth, up Sixth, and Station Street to Eleventh: %s" % ("driven" if why == "" else why)):
		return
	var start := Vector3(ALLEY.x - 49.0, 0, ALLEY.y + 3.8)
	car.freeze = true                                   # (held in the air over the alley until its square is built)
	car.global_transform = Transform3D(Basis(Vector3.UP, PI * 0.5), start + Vector3.UP * (car.global_position.y + 30.0))
	t = 0.0
	while t < 60.0 and not main.city.is_loaded(Vector2i(-71, 85)):
		await _wait(0.5)
		t += 0.5
	await _wait(1.0)
	car.global_transform = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(start.x, main.city.stand_on(start) + 0.8, start.z))
	car.linear_velocity = Vector3.ZERO
	car.angular_velocity = Vector3.ZERO
	car.freeze = false
	await _wait(2.0)
	if not _say(me.vehicle == car, "D2 still at the wheel after the car is set down at the alley's west mouth"):
		return
	why = await _drive(ALLEY_LINE)
	_say(why == "", "D2 through the porch square (-71, 85)'s alley, mouth to mouth: %s" % ("driven" if why == "" else why))
