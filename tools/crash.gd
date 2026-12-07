extends Node
## Development tool: crashes against the bar (pool P28). A saloon is run at 10, 20 and 40 m/s
## into a wall, into a parked saloon and into someone standing, on a floor of its own high
## over the map. Each crash is measured: the car's health, the parts it lost, its smoke, whether
## it is a wreck and alight; the parked car's harm; the person's harm, and whether they died.
##     -- --host --crash
##     ... --crash-why              also prints the rammed car's speed and touch, step by step
## Verdicts: the car's harm grows with speed into a wall and into a car; at 10 m/s into a wall
## it is dented, not wrecked, and loses at most three parts, all from the nose; at 20 m/s it
## smokes and loses only nose parts; at 40 m/s it is a wreck and alight; the car rammed side on
## is harmed more the faster it is hit, and loses parts at 40 m/s (core/vehicle.gd measures a
## blow over six steps: before, a car T-boned at 40 m/s took less than at 20, or nothing);
## someone hit at 10 m/s is hurt and lives, at 20 m/s worse, at 40 m/s is killed, and hardly
## dents the car (rules/run_down.json, Iteration 297).
## Ends with CRASH: PASS or FAIL, after a table of what was measured.

const FLOOR := 600.0
const SPEEDS := [10.0, 20.0, 40.0]

var main: Node
var failed := 0
var rows: Array = []


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding", "base:dodging"]:      # (dodging: the car is to hit them; tools/dodge.gd checks that they would get out of its way)
		Rules.set_value(rule, 0)
	await _wait(1.5)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	_slab(Vector3(0, FLOOR - 0.5, 0), Vector3(400, 1, 400), true)
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(-150, FLOOR + 0.1, -150)          # out of the way, on the floor
	await _wait(0.5)

	var lane := 0
	var res := {}
	for v in SPEEDS:
		for what in ["wall", "car", "person"]:
			res["%s %d" % [what, int(v)]] = await _crash(what, v, Vector3(-120 + lane * 30.0, FLOOR, -60))
			lane += 1
	print("CRASH   %-12s %7s %6s %5s %5s %5s  %s" % ["crash", "harm", "health", "smoke", "wreck", "fire", "parts lost / what it hit"])
	for line in rows:
		print("CRASH   " + line)

	for what in ["wall", "car"]:
		var a: Dictionary = res["%s 10" % what]
		var b: Dictionary = res["%s 20" % what]
		var c: Dictionary = res["%s 40" % what]
		_say(a["harm"] < b["harm"] and b["harm"] < c["harm"], "into a %s the car's harm grows with speed: %.0f, %.0f, %.0f" % [what, a["harm"], b["harm"], c["harm"]])
	var w10: Dictionary = res["wall 10"]
	_say(not w10["wrecked"] and w10["lost"].size() <= 3 and w10["front_lost"] == w10["lost"].size() and w10["harm"] > 0.0 and w10["harm"] < 0.3 * 300.0, "into a wall at 10 m/s it is dented, not wrecked: harm %.0f, lost %s, all from the nose" % [w10["harm"], w10["lost"]])
	var w40: Dictionary = res["wall 40"]
	_say(w40["wrecked"] and w40["fire"] >= 1 and w40["front_lost"] >= 2, "into a wall at 40 m/s it is a wreck and alight, its nose stripped: fire %d, lost %s" % [w40["fire"], w40["lost"]])
	var w20: Dictionary = res["wall 20"]
	_say(w20["front_lost"] >= 1 and w20["front_lost"] == w20["lost"].size() and w20["smoke"] >= 1, "into a wall at 20 m/s it loses parts from the nose only (%s) and smokes (%d)" % [w20["lost"], w20["smoke"]])
	_say(res["car 10"]["other_harm"] > 0.0 and res["car 20"]["other_harm"] > res["car 10"]["other_harm"] and res["car 40"]["other_lost"] >= 1,
		"the car rammed side on is harmed too: %.0f, %.0f, %.0f, and at 40 m/s it loses parts (%d)" % [res["car 10"]["other_harm"], res["car 20"]["other_harm"], res["car 40"]["other_harm"], res["car 40"]["other_lost"]])
	var p10: Dictionary = res["person 10"]
	var p40: Dictionary = res["person 40"]
	_say(p10["other_harm"] >= 20.0 and not p10["other_dead"], "someone hit at 10 m/s is hurt and lives: harm %.0f of %.0f" % [p10["other_harm"], p10["other_full"]])
	_say(res["person 20"]["other_harm"] > p10["other_harm"] and p40["other_dead"], "someone hit at 20 m/s is hurt worse (%.0f), at 40 m/s is killed (%s)" % [res["person 20"]["other_harm"], p40["other_dead"]])
	_say(res["person 40"]["harm"] < res["wall 40"]["harm"] * 0.5, "a person barely dents the car that hits them at 40 m/s: %.0f against a wall's %.0f" % [res["person 40"]["harm"], res["wall 40"]["harm"]])
	print("CRASH: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## One crash in its own lane: the car starts 14 m back, is held at `speed` until it touches,
## then left alone for two seconds.
func _crash(what: String, speed: float, at: Vector3) -> Dictionary:
	var target: Node3D = null
	var hit_z := at.z + 16.0
	if what == "wall":
		target = _slab(Vector3(at.x, FLOOR + 1.5, hit_z + 0.5), Vector3(8, 3, 1), true)
	elif what == "car":
		target = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(at.x, FLOOR + 0.6, hit_z + 1.0)), "transient": true})
	else:
		target = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), Vector3(at.x, FLOOR + 0.95, hit_z + 0.4)), "path": [Vector3(at.x, FLOOR + 0.95, hit_z + 0.4)], "transient": true, "armed": false})
		target.flees = false
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), Vector3(at.x, FLOOR + 0.6, at.z)), "transient": true})
	await _wait(1.2)
	var full: float = car.health
	var other_full: float = float(target.get("health")) if target.get("health") != null else 0.0
	var other_parts: int = target.figure.parts.size() if what == "car" else 0
	var held := 0.0
	while held < 4.0:
		await get_tree().physics_frame
		held += 1.0 / Engine.physics_ticks_per_second
		if car.global_position.z + car.body_size.z * 0.5 > hit_z - 0.15:
			break
		car.linear_velocity = Vector3(0, car.linear_velocity.y, speed)
	if what == "car" and OS.get_cmdline_user_args().has("--crash-why"):
		for i in 14:
			print("CRASH why %d m/s step %d: hitter %.1f, struck %.1f, struck bumped %d, sleeping %s, touch_from %s" % [int(speed), i, car.linear_velocity.length(), target.linear_velocity.length(), target._bumped, target.sleeping, target._touch_from])
			await get_tree().physics_frame
	await _wait(2.0)
	var lost: Array = car.lost.split(",", false)
	var front: Array = car.figure.def.get("crash", {}).get("front", [])
	var front_lost := 0
	for part in lost:
		if front.has(part) or part.contains("windscreen") or part.contains("headlight"):
			front_lost += 1
	var r := {"harm": full - car.health, "lost": lost, "front_lost": front_lost, "wrecked": car.wrecked, "fire": car.fire, "smoke": car.smoke,
		"other_harm": 0.0, "other_dead": false, "other_lost": 0, "other_full": other_full}
	var hit := what
	if what == "car":
		r["other_harm"] = other_full - target.health
		r["other_lost"] = other_parts - target.figure.parts.size()
		hit = "car: harm %.0f, %d parts off (%s), moved %.1f m, knock %.1f" % [r["other_harm"], r["other_lost"], target.lost, target.global_position.distance_to(Vector3(at.x, FLOOR + 0.6, hit_z + 1.0)), target.last_knock]
	elif what == "person":
		r["other_harm"] = other_full - maxf(target.health, 0.0)
		r["other_dead"] = target.dead
		hit = "person: harm %.0f of %.0f, %s, thrown to %.1f m" % [r["other_harm"], other_full, "dead" if target.dead else "alive", Vector2(target.global_position.x - at.x, target.global_position.z - hit_z).length()]
	rows.append("%-12s %7.0f %6.0f %5d %5s %5d  %s / %s" % ["%s %d" % [what, int(speed)], r["harm"], car.health, car.smoke, car.wrecked, car.fire, car.lost if car.lost != "" else "-", hit])
	car.queue_free()
	target.queue_free()
	await _wait(0.3)
	return r


func _slab(center: Vector3, size: Vector3, shown: bool) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	if shown:
		var looks := MeshInstance3D.new()
		var mesh := BoxMesh.new()
		mesh.size = size
		looks.mesh = mesh
		looks.material_override = preload("res://core/look.gd").mat("#6b6b60")
		body.add_child(looks)
	main.add_child(body)
	body.global_position = center
	return body


func _say(ok: bool, what: String) -> void:
	print("CRASH %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
