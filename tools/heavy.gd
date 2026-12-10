extends Node
## Development tool: the heavy weapons (core/combat.gd: "throw", "launcher", explode).
##     -- --host --heavy
## The power fist throws a car, a dumpster and a ball at much the same speed (its "throw"),
## and a person off their feet. The launcher's shell flies an arc that comes down on the
## point aimed at and bursts there; the burst hurts and throws what is near, less further
## out, nothing beyond its radius and nothing behind a wall; it hurts and throws the player
## who stands too close; a shell that hits nothing bursts when its fuse runs out.
## With a window it saves pictures in .test/heavy/. Ends with HEAVY: PASS or FAIL.

const FIST := "base:power_fist"
const LAUNCHER := "base:grenade_launcher"
const AT := Vector3(0, 0, 0)       # the stage: a floor of its own, high over the map, with nothing else on it
const FLOOR := 300.0

var main: Node
var combat: Node
var me: Node3D
var failed := 0
var dir := ""


func run(m: Node) -> void:
	main = m
	combat = m.combat
	if DisplayServer.get_name() != "headless":
		dir = ProjectSettings.globalize_path("res://.test/heavy")
		DirAccess.make_dir_recursive_absolute(dir)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var stage := StaticBody3D.new()
	var stage_shape := CollisionShape3D.new()
	var stage_box := BoxShape3D.new()
	stage_box.size = Vector3(200, 1, 200)
	stage_shape.shape = stage_box
	stage.add_child(stage_shape)
	var stage_looks := MeshInstance3D.new()
	var stage_mesh := BoxMesh.new()
	stage_mesh.size = stage_box.size
	stage_looks.mesh = stage_mesh
	stage_looks.material_override = preload("res://core/look.gd").mat("#5d6b55")
	stage.add_child(stage_looks)
	main.add_child(stage)
	stage.global_position = AT + Vector3(0, FLOOR - 0.5, 0)
	await _wait(0.3)
	me.velocity = Vector3.ZERO
	me.global_position = _on(Vector3.ZERO, 0.05)
	await _wait(0.5)
	var home := me.global_position
	var fist: Dictionary = combat.weapons.get(FIST, {})
	var gun: Dictionary = combat.weapons.get(LAUNCHER, {})
	var base: Array = combat.order.filter(func(id): return str(id).begins_with("base:"))   # (a mod's weapon, the example's rivet gun on slot 3, moves the keys after it: item 409)
	_say(str(fist.get("kind", "")) == "melee" and fist.has("throw") and str(gun.get("kind", "")) == "launcher" and gun.get("blast") is Dictionary
		and base.find(FIST) == 5 and base.find(LAUNCHER) == 6,
		"both load from their files: the fist on key %d, the launcher on key %d of the base game's (%d with the mods loaded)" % [base.find(FIST) + 2, base.find(LAUNCHER) + 2, combat.order.find(FIST) + 2])
	var top := float(fist.get("throw", 0.0))

	# --- the power fist: things of very different weight leave at much the same speed ---
	var speeds: Array = []
	var car: Node3D = null
	for id in ["base:sedan", "base:dumpster", "base:ball"]:
		var at: Vector3 = _on(Vector3(9, 0, 0), 0.8)
		var thing: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(), at), "transient": true})
		await _wait(1.5)
		var whole: float = float(thing.get("health")) if thing.get("health") != null else 0.0
		var middle: Vector3 = thing.global_position + Vector3.UP * (0.7 if thing.get("body_size") is Vector3 else 0.0)      # (a car's zero is on the road under it)
		var from: Vector3 = middle + Vector3(-3.2, 0.3, 0)
		var q := PhysicsRayQueryParameters3D.create(from, middle)
		var side: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
		if not side.is_empty():
			from = side.position + Vector3(-1.2, 0.1, 0)
		combat.shoot(FIST, from, middle, 1, [me.get_rid()])
		await get_tree().physics_frame
		await get_tree().physics_frame
		var v: float = thing.linear_velocity.length() if is_instance_valid(thing) else -1.0
		speeds.append([id, snappedf(thing.mass, 1.0), snappedf(v, 0.1)])
		if id == "base:sedan":
			car = thing
			await _wait(0.3)
			_say(thing.health < whole and (thing.marks != "" or thing.lost != ""), "the fist harms a car as well as moving it: health %.0f of %.0f, marks '%s', lost '%s'" % [thing.health, whole, thing.marks, thing.lost])
			if dir != "":
				await _held_pictures(car)
		if is_instance_valid(thing):
			thing.queue_free()
		await _wait(0.2)
	_say(speeds.all(func(s): return s[2] > top * 0.5 and s[2] <= top * 1.05), "one blow of the fist throws each of these at no more than its 'throw' of %.0f m/s and at least half of it: %s (id, kg, m/s)" % [top, speeds])

	# --- the power fist against a person, and bare fists for comparison ---
	var flown: Array = []
	for weapon_id in [FIST, "base:fists"]:
		var who: Node3D = await _someone(_on(Vector3(-9, 0, 0), 0.95))
		var stood := who.global_position
		combat.shoot(weapon_id, stood + Vector3(1.8, 0.2, 0), stood + Vector3(0, 0.2, 0), 1, [me.get_rid()])
		await _wait(0.12)
		var limp: bool = who.limp
		var v: float = who.linear_velocity.length()
		await _wait(1.3)
		flown.append([weapon_id, limp, snappedf(v, 0.1), snappedf(who.global_position.distance_to(stood), 0.1), snappedf(1000.0 - who.health, 1.0)])
		who.queue_free()
		await _wait(0.2)
	_say(flown[0][1] and flown[0][2] > top * 0.5 and flown[0][3] > 4.0 and flown[0][3] > flown[1][3] * 2.0,
		"the fist takes a person off their feet and throws them: %s; a bare fist: %s (weapon, limp, m/s just after, metres away 1.4 s on, harm)" % [flown[0], flown[1]])

	# --- the launcher: the shell comes down where it was aimed ---
	var from := home + Vector3.UP * 1.3
	var way := Vector3.FORWARD
	var across := way.cross(Vector3.UP).normalized()
	var mark := _on(way * 26.0, 0.0)
	var before: int = combat.blasts["count"]
	combat.shoot(LAUNCHER, from, mark, 1, [me.get_rid()])
	var at_once: int = combat.shells.size()
	var peak := -INF
	var took := 0.0
	while int(combat.blasts["count"]) == before and took < 6.0:
		for s in combat.shells:
			peak = maxf(peak, s["at"].y)
		await get_tree().physics_frame
		took += 1.0 / Engine.physics_ticks_per_second
	var landed: Vector3 = combat.blasts["last"]
	_say(at_once == 1 and combat.shells.is_empty() and int(combat.blasts["count"]) == before + 1 and landed.distance_to(mark) < 1.0 and peak > from.y + 0.15 and took > 0.3 and took < 1.5,
		"a shell aimed at a point %.0f m off flies an arc (%.1f m above the muzzle at its top) and bursts %.2f m from the point, %.2f s later" % [from.distance_to(mark), peak - from.y, landed.distance_to(mark), took])
	_say(int(combat.blasts["seen"]) == int(combat.blasts["count"]) and is_equal_approx(combat.health_of(1), 100.0), "the burst was shown here, and 26 m off it did the shooter no harm (health %.0f)" % combat.health_of(1))

	# --- what a burst does: near, further, out of reach, behind a wall ---
	var radius := float(gun["blast"]["radius"])
	car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis().looking_at(across, Vector3.UP), _on(mark + across * 3.6, 0.6)), "transient": true})
	var near: Node3D = await _someone(_on(mark - across * 2.0, 0.95))
	var further: Node3D = await _someone(_on(mark - across * 5.5, 0.95))
	var beyond: Node3D = await _someone(_on(mark - across * (radius + 4.0), 0.95))
	var hidden: Node3D = await _someone(_on(mark + way * 4.5, 0.95))
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(4.0, 3.0, 0.4)
	shape.shape = box
	wall.add_child(shape)
	var looks := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = box.size
	looks.mesh = bm
	looks.material_override = preload("res://core/look.gd").mat("#8d8f94")
	wall.add_child(looks)
	main.add_child(wall)
	wall.look_at_from_position(_on(mark + way * 3.0, 1.5), _on(mark, 1.5))
	await _wait(1.5)
	var car_health: float = car.health
	var car_at := car.global_position
	var near_at := near.global_position
	var shot: Camera3D = null
	if dir != "":
		shot = Camera3D.new()
		add_child(shot)
		shot.look_at_from_position(mark - way * 15.0 + across * 3.0 + Vector3.UP * 5.0, mark + Vector3.UP * 1.0)
		shot.make_current()
		await _picture("4_before")
	before = combat.blasts["count"]
	var hurt_before: int = combat.blasts["hurt"]
	combat.shoot(LAUNCHER, from, mark, 1, [me.get_rid()])
	took = 0.0
	var pictured := false
	while int(combat.blasts["count"]) == before and took < 6.0:
		if dir != "" and not pictured and took > 0.62:
			pictured = true
			await _picture("5_shell_in_the_air")
		await get_tree().physics_frame
		took += 1.0 / Engine.physics_ticks_per_second
	if dir != "":
		await _wait(0.06)
		await _picture("6_burst")
	await get_tree().physics_frame
	await get_tree().physics_frame
	var car_speed: float = car.linear_velocity.length()
	var near_speed: float = near.linear_velocity.length()
	var further_speed: float = further.linear_velocity.length()
	await _wait(0.5)
	if dir != "":
		await _picture("7_half_a_second_on")
	await _wait(1.0)
	var harm_near: float = 1000.0 - near.health
	var harm_further: float = 1000.0 - further.health
	_say(harm_near > harm_further and harm_further > 5.0 and near.limp and further.limp and near_speed > further_speed and near.global_position.distance_to(near_at) > 3.0,
		"a burst hurts and throws people, less further out: at 2 m harm %.0f and %.1f m/s (thrown %.1f m), at 5.5 m harm %.0f and %.1f m/s" % [harm_near, near_speed, near.global_position.distance_to(near_at), harm_further, further_speed])
	_say(car.health < car_health - 20.0 and car_speed > 1.5 and (car.marks != "" or car.lost != ""),
		"it harms and moves a car beside it: health %.0f to %.0f, %.1f m/s just after, moved %.1f m, marks '%s', lost '%s'" % [car_health, car.health, car_speed, car.global_position.distance_to(car_at), car.marks, car.lost])
	_say(is_equal_approx(beyond.health, 1000.0) and not beyond.limp, "someone %.0f m off, outside its radius of %.0f, is untouched (harm %.0f)" % [radius + 4.0, radius, 1000.0 - beyond.health])
	_say(is_equal_approx(hidden.health, 1000.0) and not hidden.limp, "someone 4.5 m off behind a wall is sheltered (harm %.0f)" % (1000.0 - hidden.health))
	_say(int(combat.blasts["hurt"]) - hurt_before >= 3, "the burst hurt %d things" % (int(combat.blasts["hurt"]) - hurt_before))
	if dir != "":
		await _picture("8_after")
	for thing in [car, near, further, beyond, hidden, wall]:
		thing.queue_free()
	if shot != null:
		shot.queue_free()
	await _wait(0.3)

	# --- too close to your own ---
	var stood := me.global_position
	combat.explode(_on(stood + way * 4.0, 0.1), {}, 1, LAUNCHER)
	await _wait(0.6)
	var left: float = combat.health_of(1)
	var moved: float = me.global_position.distance_to(stood)
	_say(left < 100.0 and left > 0.0 and moved > 0.7, "a burst 4 m from the player costs them health (%.0f left) and throws them %.1f m" % [left, moved])
	combat.heal(1)
	await _wait(1.0)

	# --- nothing hit: the fuse ---
	before = combat.blasts["count"]
	from = me.global_position + Vector3.UP * 1.3
	combat.shoot(LAUNCHER, from, from + Vector3(0.2, 60.0, 0.0), 1, [me.get_rid()])
	took = 0.0
	while int(combat.blasts["count"]) == before and took < 8.0:
		await get_tree().physics_frame
		took += 1.0 / Engine.physics_ticks_per_second
	var fuse := float(gun.get("fuse", 5.0))
	_say(absf(took - fuse) < 0.3 and combat.blasts["last"].y > from.y + 20.0, "a shell fired into the sky bursts when its fuse of %.0f s runs out: after %.2f s, %.0f m up" % [fuse, took, combat.blasts["last"].y - from.y])

	await _every_angle(gun)

	print("HEAVY: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## The launcher aimed the way a player aims it (the view's line from the shoulder, the
## point under the crosshair or, under nothing, the point its range away: combat.aim_along)
## from every compass angle, and from looking at the feet to looking up as far as the
## player can, a degree at a time. walaby, 2026-12-05: "there are some angles that are
## greatly exaggerated and others are not". Up to iteration 132 a level aim at open sky
## was thrown up 30-odd degrees (the made-up point 100 m off was just in reach, so the
## shell was lobbed to it) while three degrees higher it flew straight (out of reach).
## The shell may be lifted above the line to the point, to come down on it, by no more
## than the weapon's "loft"; it never goes lower than the line; looking higher never
## throws it lower; and every compass angle is thrown alike.
func _every_angle(gun: Dictionary) -> void:
	var loft := float(gun.get("loft", 90.0))
	var low := -1.4         # how far down and up a player can look (core/player.gd, pitch)
	var high := 1.2
	var worst_lift := [-INF, 0.0, 0.0]          # degrees above the line, at compass, pitch
	var worst_under := [INF, 0.0, 0.0]
	var worst_drop := [0.0, 0.0, 0.0]           # how much one degree up threw the shell lower
	var worst_turn := [0.0, 0.0, 0.0]           # the shell's compass against the line's
	var by_pitch := {}                          # pitch (whole degrees) -> [least, most] launch pitch over the compass
	var table := []
	for yaw_deg in range(0, 360, 15):
		var last := NAN
		var pitch_deg := rad_to_deg(low)
		while pitch_deg <= rad_to_deg(high) + 0.001:
			var basis := Basis(Vector3.UP, deg_to_rad(yaw_deg)) * Basis(Vector3.RIGHT, deg_to_rad(pitch_deg))
			var start: Vector3 = me.global_position + Vector3.UP * 1.6 + basis * Vector3(0.5, 0.0, 0.0)      # the camera arm's root, as in core/player.gd
			var aim: Vector3 = combat.aim_along(gun, start, -basis.z, [me.get_rid()])["at"]
			var from: Vector3 = me.global_position + Vector3.UP * me.shot_height()
			var line: Vector3 = (aim - from).normalized()
			var way: Vector3 = combat._launch_way(gun, from, aim)
			var up: float = rad_to_deg(asin(clampf(way.y, -1.0, 1.0)))
			var lift: float = up - rad_to_deg(asin(clampf(line.y, -1.0, 1.0)))
			if lift > worst_lift[0]:
				worst_lift = [lift, yaw_deg, pitch_deg]
			if lift < worst_under[0]:
				worst_under = [lift, yaw_deg, pitch_deg]
			if not is_nan(last) and last - up > worst_drop[0]:
				worst_drop = [last - up, yaw_deg, pitch_deg]
			last = up
			var flat_line := Vector2(line.x, line.z)
			var flat_way := Vector2(way.x, way.z)
			if flat_line.length() > 0.05 and flat_way.length() > 0.05:
				var turn := absf(rad_to_deg(flat_line.angle_to(flat_way)))
				if turn > worst_turn[0]:
					worst_turn = [turn, yaw_deg, pitch_deg]
			var key := int(roundf(pitch_deg))
			var seen: Array = by_pitch.get(key, [INF, -INF])
			by_pitch[key] = [minf(seen[0], up), maxf(seen[1], up)]
			if yaw_deg == 0 and key in [-30, -10, -5, -2, 0, 2, 3, 5, 10, 30, 60]:
				table.append("%d->%.1f" % [key, up])
			pitch_deg += 1.0
	var spread := [0.0, 0]
	for key in by_pitch:
		if by_pitch[key][1] - by_pitch[key][0] > spread[0]:
			spread = [by_pitch[key][1] - by_pitch[key][0], key]
	print("HEAVY launcher, looking north, aim pitch -> shell pitch (degrees): ", ", ".join(table))
	_say(worst_lift[0] <= loft + 0.1, "the shell is lifted above the line to the point by no more than its loft of %.0f degrees: at most %.1f (compass %d, pitch %.0f)" % [loft, worst_lift[0], worst_lift[1], worst_lift[2]])
	_say(worst_under[0] >= -0.1, "it never leaves below the line to the point: least lift %.1f degrees (compass %d, pitch %.0f)" % worst_under)
	_say(worst_drop[0] <= 0.1, "looking a degree higher never throws it lower: the worst drop is %.1f degrees (compass %d, at pitch %.0f)" % worst_drop)
	_say(spread[0] <= 0.5 and worst_turn[0] <= 0.1, "every compass angle is thrown alike: the shell's pitch differs by at most %.2f degrees over the compass (at pitch %d), and it turns %.2f degrees off the line's bearing at worst" % [spread[0], spread[1], worst_turn[0]])

	# Real shells, from eight compass points, at the floor 11, 18 and 26 m off: each comes down on the point.
	var misses := []
	var worst := 0.0
	for yaw_deg in range(0, 360, 45):
		for pitch_deg in [-8.0, -5.0, -3.5]:
			var basis := Basis(Vector3.UP, deg_to_rad(yaw_deg)) * Basis(Vector3.RIGHT, deg_to_rad(pitch_deg))
			var start: Vector3 = me.global_position + Vector3.UP * 1.6 + basis * Vector3(0.5, 0.0, 0.0)
			var aimed: Dictionary = combat.aim_along(gun, start, -basis.z, [me.get_rid()])
			var from: Vector3 = me.global_position + Vector3.UP * me.shot_height()
			var before: int = combat.blasts["count"]
			combat.shoot(LAUNCHER, from, aimed["at"], 1, [me.get_rid()])
			var took := 0.0
			while int(combat.blasts["count"]) == before and took < 6.0:
				await get_tree().physics_frame
				took += 1.0 / Engine.physics_ticks_per_second
			var off: float = combat.blasts["last"].distance_to(aimed["at"]) if int(combat.blasts["count"]) > before else INF
			worst = maxf(worst, off)
			if not aimed.has("collider") or off > 1.5:
				misses.append("%d/%.1f: %.1f m" % [yaw_deg, pitch_deg, off])
			combat.heal(1)
	_say(misses.is_empty(), "24 shells from eight compass points at the floor 11 to 26 m off each burst within 1.5 m of the crosshair's point: worst %.2f m%s" % [worst, "" if misses.is_empty() else "; off: " + ", ".join(misses)])


## Pictures of both weapons in the hand, from the side and through the player's eyes.
func _held_pictures(car: Node3D) -> void:
	var shot := Camera3D.new()
	add_child(shot)
	for pair in [[FIST, "1_fist"], [LAUNCHER, "2_launcher"]]:
		me.weapon = pair[0]
		await _wait(0.5)
		shot.look_at_from_position(me.global_position + me.global_basis * Vector3(1.6, 1.3, -2.0), me.global_position + Vector3.UP * 1.0)
		shot.make_current()
		await _picture(pair[1] + "_held")
		shot.clear_current()
		me.first_person = true
		me._update_camera()
		await _wait(0.4)
		await _picture(pair[1] + "_own_eyes")
		if pair[0] == FIST:
			combat.shoot(FIST, me.global_position + Vector3.UP * 1.3, me.global_position + Vector3.UP * 1.3 - me.global_basis.z * 5.0, 1, [me.get_rid()])
			await _wait(0.12)
			await _picture(pair[1] + "_own_eyes_striking")
		me.first_person = false
		me._update_camera()
	# The fist landing on the car.
	me.weapon = FIST
	await _wait(0.3)
	shot.look_at_from_position(car.global_position + Vector3(-4.0, 2.2, 4.5), car.global_position + Vector3(0, 0.6, 0))
	shot.make_current()
	combat.shoot(FIST, car.global_position + Vector3(-2.2, 0.9, 0), car.global_position + Vector3.UP * 0.7, 1, [me.get_rid()])
	await _wait(0.1)
	await _picture("3_fist_on_a_car")
	me.weapon = ""
	shot.queue_free()


## A point on the stage: over (or under) `v`, `up` metres above the floor.
func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(AT.x + v.x, AT.y + FLOOR + up, AT.z + v.z)


## Someone standing still to be hit, with health to spare.
func _someone(at: Vector3) -> Node3D:
	var who: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true})
	await _wait(0.4)
	who.health = 1000.0
	who.flees = false          # (or the bang of the launcher sends them running before the shell lands)
	return who


func _say(ok: bool, what: String) -> void:
	print("HEAVY %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _picture(file: String) -> void:
	if dir == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
