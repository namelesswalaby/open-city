extends Node
## Check: Oxgate's gorge can be driven and swum out of (tools/oxgate_gorge.py; walaby, 2026-12-21: "do the gorge").
##     godot --headless --path . res://tools/gorge_drive.tscn -- --host --map=base:region --port=N --gorge-leg=main|river|swim
##   main   a car crosses Main's bridge from the town to the far side: it never drops under the deck, and there is water under it
##   river  a car leaves Water Street, goes down the river road, along the landing under the bridge and back up, never in the water
##   swim   the player swims from mid-channel to the landing and walks up the river road's edge, dry
## Each leg is a run of its own, so that they can go at once. Traffic, walkers and police are off.
##     --earth-break=flat   the gorge is not dug: every leg must FAIL
##     --gorge-break=wall   a wall across both roads: main and river must FAIL
## Ends GORGE: PASS or FAIL.

const CAR := "base:sedan"
const Z := 7950.0

var main: Node
var me: Node3D
var city: Node
var v: Node3D
var failed := 0


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	var leg := "main"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--gorge-leg="):
			leg = a.get_slice("=", 1)
	_say(city.height(-8200.0, 7800.0) < -3.5 and city.water_at(-8200.0, 7800.0) == 0.0, "the gorge is dug: its bed at %.1f m, the water at %.1f" % [city.height(-8200.0, 7800.0), city.water_at(-8200.0, 7800.0)])
	_say(absf(city.height(-8118.0, Z) - 1.0) < 0.15, "the landing under the bridge is at %.2f m" % city.height(-8118.0, Z))
	if "--gorge-break=wall" in OS.get_cmdline_user_args():
		for at in [Vector3(-8200, 29, Z), Vector3(-8118, 2, 7970)]:
			var body := StaticBody3D.new()
			var shape := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = Vector3(2, 6, 30) if at.y > 10.0 else Vector3(60, 6, 2)
			shape.shape = box
			body.add_child(shape)
			main.add_child(body)
			body.global_position = at
	if leg == "swim":
		await _swim()
	else:
		var route: Array = []
		if leg == "main":
			for x in range(-8000, -8421, -20):
				route.append(Vector2(x, Z + (-1.75 if x < 0 else 0.0)))
		else:
			route = _river_road()
		await _drive(leg, route)
	print("GORGE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


## The river road's own line from the map, in its right-hand lane, every 6 m, with some of Water Street before it.
func _river_road() -> Array:
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))
	var run: Array = [[-8050.0, 7560.0]]
	for w: Dictionary in map["ways"]:
		if w["name"] == "oxgate_river_road":
			run += w["run"]
	run.append([-8050.0, 8340.0])
	var out: Array = []
	for i in run.size() - 1:
		var a := Vector2(run[i][0], run[i][1])
		var b := Vector2(run[i + 1][0], run[i + 1][1])
		var u := (b - a).normalized()
		var n := maxi(1, int(a.distance_to(b) / 6.0))
		for k in n:
			out.append(a.lerp(b, float(k) / n) + Vector2(-u.y, u.x) * 1.75)
	return out


func _drive(leg: String, route: Array) -> void:
	var a := Vector3(route[0].x, 0, route[0].y)
	a.y = city.height(a.x, a.z)
	var b := Vector3(route[3].x, a.y, route[3].y)
	_stand(a + Vector3(4, 0.5, 0) if leg == "river" else a + Vector3(0, 0.5, 4))
	await _wait(5.0)
	v = main.spawn_entity({"id": CAR, "xform": Transform3D(Basis.looking_at(b - a, Vector3.UP), a + Vector3.UP * 0.8), "transient": true})
	await _wait(2.0)
	_stand(v.to_global(Vector3(-1.9, 0.2, 0.0)))
	await _wait(1.0)
	me._use()
	await _wait(3.0)
	_say(me.vehicle == v, "the player is at the wheel")
	if me.vehicle != v:
		return
	var health: float = v.health
	var pace := 14.0 if leg == "main" else 10.0
	var at := 0
	var t := 0.0
	var stuck := 0.0
	var off := 0.0
	var low := INF
	var high := -INF
	var lean := 1.0
	var over_water := false
	var air := 0.0                     # how far the car's middle got from the road under it
	while at < route.size() - 1 and t < 150.0 and stuck < 6.0:
		var p := v.global_position
		var here := Vector2(p.x, p.z)
		while at < route.size() - 1 and here.distance_to(route[at]) > here.distance_to(route[at + 1]):
			at += 1
		var aim: Vector2 = route[mini(at + (1 if leg == "main" else 2), route.size() - 1)]
		var to: Vector3 = v.to_local(Vector3(aim.x, p.y, aim.y))
		var speed: float = v.linear_velocity.length()
		me.auto_drive = Vector3(clampf((pace - speed) * 0.5, 0.0, 1.0), clampf(atan2(-to.x, -to.z) * 1.8, -1.0, 1.0), clampf((speed - pace - 1.0) * 0.4, 0.0, 1.0))
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		stuck = stuck + dt if speed < 0.5 else 0.0
		off = maxf(off, here.distance_to(Geometry2D.get_closest_point_to_segment(here, route[at], route[mini(at + 1, route.size() - 1)])))
		low = minf(low, p.y)
		high = maxf(high, p.y)
		lean = minf(lean, v.global_basis.y.y)
		over_water = over_water or (city.water_at(p.x, p.z) > city.height(p.x, p.z) + 3.0)
		if leg == "river":
			air = maxf(air, absf(p.y - city.height(p.x, p.z)))
	me.auto_drive = null
	var end: Vector2 = route[route.size() - 1]
	_say(at >= route.size() - 1, "%s: it got to the end in %.0f s (stopped at %s)" % [leg, t, v.global_position.round()])
	_say(off < 3.0, "%s: never more than %.1f m off its lane" % [leg, off])
	_say(lean > 0.9 and v.health >= health - 1.0, "%s: upright (leaning %.0f degrees at most) and unhurt (%.0f of %.0f)" % [leg, rad_to_deg(acos(clampf(lean, -1.0, 1.0))), v.health, health])
	if leg == "main":
		_say(low > 27.5 and over_water, "main: on the deck all the way, %.1f to %.1f m up, with deep water under it" % [low, high])
	else:
		_say(low < 3.0 and low > 0.9 and high > 28.0 and air < 2.0, "river: from %.1f m down to %.1f and back, never over %.1f m from the ground" % [high, low, air])


func _swim() -> void:
	_stand(Vector3(-8190, 0.3, 7920))
	await _wait(5.0)
	_say(me._swim, "the player is swimming in mid-channel")
	var t := 0.0
	me.rotation.y = -PI / 2.0                 # east, to the town's bank
	Input.action_press("move_fwd")
	while me.global_position.x < -8119.0 and t < 60.0:
		me.rotation.y = -PI / 2.0
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	Input.action_release("move_fwd")
	await _wait(1.0)
	_say(me.global_position.x >= -8119.5 and me.global_position.y > 0.8 and not me._swim, "swum to the landing and walked out, no climb, in %.0f s: at %s" % [t, me.global_position.snapped(Vector3.ONE * 0.1)])


func _stand(at: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = at


func _say(ok: bool, what: String) -> void:
	print("GORGE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
