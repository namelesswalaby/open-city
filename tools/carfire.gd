extends Node
## Development tool: a wrecked vehicle burns and bursts (core/vehicle.gd "burn", `fire`).
##     -- --host --carfire            (--carfire=street: only the traffic driver, half a minute)
## On the street: a traffic car that is wrecked catches fire, its driver is out and running
## before it bursts. Then on a floor of its own: a car out of health is alight at once and
## bursts when its "time" is up, not before; the burst throws the car up, strips panels and
## glass, hurts and throws someone lying near and not someone far; someone who runs has run, and
## someone who does not run from gunfire has backed off all the same;
## the car parked beside it catches fire from the burst and bursts in its turn, the one
## further off does not; with the rule off nothing burns; a fire put out never bursts;
## whoever is at the wheel when it bursts is killed; a car left on its roof catches fire after its
## roof seconds, one on its wheels does not (item 606; --carfire=roof does only that; --roof-break: FAIL); a fire
## engine with its siren on puts out a car alight ahead of it (item 616; --carfire=hose; --hose-break: FAIL).
## With a window it saves pictures in .test/carfire/. Ends with CARFIRE: PASS or FAIL.

const AT := Vector3(0, 0, 0)       # the stage: a floor of its own, high over the map, with nothing else on it
const FLOOR := 300.0

var main: Node
var combat: Node
var me: Node3D
var failed := 0
var dir := ""
var shot: Camera3D
var only := ""
var break_pick := OS.get_cmdline_user_args().has("--carfire-break=pick")     # made fault: the old pick (item 672)
var break_guard := OS.get_cmdline_user_args().has("--carfire-break=guard")   # made fault: the driverless guard reversed (item 672)
var put_out: Array = []          # every driver_put_out heard: {vehicle, driver, by}


func run(m: Node) -> void:
	main = m
	combat = m.combat
	if DisplayServer.get_name() != "headless":
		dir = ProjectSettings.globalize_path("res://.test/carfire")
		DirAccess.make_dir_recursive_absolute(dir)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	Hooks.on("driver_put_out", func(info): put_out.append(info))
	await _wait(1.5)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var sedan: Dictionary = Mods.defs.get("base:sedan", {})
	var truck: Dictionary = Mods.defs.get("base:army_truck", {})
	_say(Rules.get_value("base:vehicle_fire", null) == true and Mods.sound(Mods.dir_of("base").path_join("sounds/fire.wav")) != null and not sedan.has("burn") and truck.get("burn") is Dictionary,
		"the rule 'Cars burn' is on, the fire's sound loads, a saloon burns as any car does and the army truck's file says how it burns (%s)" % [truck.get("burn")])

	if only == "hose":
		await _make_stage()
		await _hose_part()
		print("CARFIRE (hose only): %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit()
		return
	if only == "twiceguest":
		await _twice_guest()
		print("CARFIRE guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit()
		return
	if only == "twice":
		await _make_stage()
		if OS.get_cmdline_user_args().has("--carfire-guest"):
			var waited := 0.0
			while main.players.get_child_count() < 2 and waited < 120.0:
				await _wait(0.5)
				waited += 0.5
			_say(main.players.get_child_count() >= 2, "a guest joined after %.0f s" % waited)
			await _wait(6.0)                  # (the guest builds its own floor and walks onto it)
		await _twice_part()
		if OS.get_cmdline_user_args().has("--carfire-guest"):
			await _wait(8.0)                  # (the guest counts, and says its own verdict, before the host goes)
		print("CARFIRE (twice only): %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit()
		return
	if only == "flame":
		await _make_stage()
		await _flame_part()
		print("CARFIRE (flame only): %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit()
		return
	if only == "roof":
		await _make_stage()
		await _roof_part()
		print("CARFIRE (roof only): %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit()
		return

	# --- on the street: a traffic car's driver gets out and runs ---
	Rules.set_value("base:traffic", 2)
	if break_pick:          # the old pick: a driverless car on autopilot is the first one on the street
		var ghost: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), me.global_position + Vector3(0, 1.0, -30)), "transient": true, "driverless": true})
		ghost.autopilot = true
	var taxi: Node3D = null
	var waited := 0.0
	while taxi == null and waited < 25.0:
		await _wait(0.25)
		waited += 0.25
		for v in get_tree().get_nodes_in_group("vehicles"):
			var gap: float = v.global_position.distance_to(me.global_position)
			if v.autopilot and v.driver_id == 0 and (break_pick or (not v.driverless and v.driver_seen()["who"] == 0)) and not v.wrecked and gap > 14.0 and gap < 90.0 and v.linear_velocity.length() > 3.0:
				taxi = v
				break
	if taxi == null:
		_say(false, "no traffic car came by in %.0f s to set alight" % waited)
	else:
		print("CARFIRE picked ", taxi.def_id)
		var out_before := int(Hooks.counts.get("driver_put_out", 0))
		var people_before: Array = get_tree().get_nodes_in_group("npcs")
		var lit_at: Vector3 = taxi.global_position
		taxi.hurt(taxi.health + 1.0, 0, {})
		await _wait(0.5)
		# The exact entrant: the driver the hook named for this very vehicle, not whoever is new nearby.
		var driver: Node3D = null
		var mine: Array = put_out.filter(func(i): return i.vehicle == taxi)
		if mine.size() == 1:
			driver = mine[0].driver
		var near_new: Array = []
		for n in get_tree().get_nodes_in_group("npcs"):
			if not people_before.has(n) and n.global_position.distance_to(taxi.global_position) < 8.0:
				near_new.append(n)
		var last_new = near_new.back() if not near_new.is_empty() else null
		var first_new = near_new.front() if not near_new.is_empty() else null
		_say(driver != null and driver == last_new and driver == first_new,
			"the person put out of the picked car is the one hook driver_put_out named for it, whichever way round the new people near it are read (%d hooks for it, %d new near)" % [mine.size(), near_new.size()])
		var bailed: bool = int(Hooks.counts.get("driver_put_out", 0)) == out_before + 1 and driver != null and not taxi.autopilot and taxi.fire == 1 and taxi.driver_seen()["who"] == -1
		var trail: Array = []
		var took := 0.5
		while taxi.fire != 2 and took < 12.0:
			await _wait(0.5)
			took += 0.5
			if driver != null and is_instance_valid(driver):
				trail.append("%.1f s: %.1f m from the car (car %.1f m/s), limp %s, scared %.1f, runs from shots %s, angry %.1f, speed %.1f, health %.0f" % [took, driver.global_position.distance_to(taxi.global_position), taxi.linear_velocity.length(), driver.limp, driver.scared, driver.flees, driver.angry, driver.linear_velocity.length(), driver.health])
		if ran_short(driver, taxi):
			for line in trail:
				print("CARFIRE   driver ", line)
		var ran: float = driver.global_position.distance_to(taxi.global_position) if driver != null and is_instance_valid(driver) else -1.0
		_say(bailed and taxi.fire == 2 and ran > 9.0 and not driver.dead,
			"a traffic car set alight %.0f m off: its driver is out on the road at once (%s; nobody at the wheel), and is %.1f m away and alive when it bursts %.1f s later" % [lit_at.distance_to(me.global_position), bailed, ran, took])
	Rules.set_value("base:traffic", 0)
	await _wait(1.0)
	await _bus_entry_part()
	if only == "street":
		print("CARFIRE (street only): %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
		get_tree().quit()
		return

	# --- the stage ---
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
	me.global_position = _on(Vector3(0, 0, 30), 0.05)
	combat.heal(1)
	await _wait(0.5)
	if dir != "":
		shot = Camera3D.new()
		add_child(shot)
		shot.look_at_from_position(_on(Vector3(7, 0, 9), 3.2), _on(Vector3.ZERO, 0.8))
		shot.make_current()

	# --- one car: alight at once, bursts on time, and what the burst does ---
	var car: Node3D = await _car(Vector3.ZERO)
	var burn_time := float(car.burn.get("time", 6.0))
	var near: Node3D = await _someone(_on(Vector3(3.6, 0, 0), 0.95), false)
	near.thrown(near.global_position, Vector3.ZERO, 60.0, 0.0)          # (knocked down, so it stays where it is: anyone on their feet backs off, see below)
	await _wait(1.0)
	var near_at: Vector3 = near.global_position
	var stander: Node3D = await _someone(_on(Vector3(-3.0, 0, -3.0), 0.95), false)
	var far: Node3D = await _someone(_on(Vector3(17.0, 0, 0), 0.95), false)
	var runner: Node3D = await _someone(_on(Vector3(-5.0, 0, 1.0), 0.95), true)
	var bursts: int = combat.blasts["count"]
	var seen: int = combat.blasts["seen"]
	var events := int(Hooks.counts.get("vehicle_exploded", 0))
	var parts_before: int = car.figure.parts.size()
	var rest_y: float = car.global_position.y
	car.hurt(car.health + 1.0, 1, {})
	await get_tree().physics_frame
	await get_tree().process_frame
	await get_tree().process_frame
	_say(car.wrecked and car.fire == 1 and int(combat.blasts["count"]) == bursts and car.fire_stats["lit"] == 1 and (dir == "" or (is_instance_valid(car._fire_node) and not car._wreck_shown)),
		"a car out of health is a wreck and alight at once (fire %d), still in its paint, and has not burst" % car.fire)
	if dir != "":
		await _wait(1.6)
		await _picture("1_alight")
	var early: int = combat.blasts["count"]
	var took: float = (1.6 if dir != "" else 0.0) + await _until_burnt(car, 12.0, near)
	near_at = _before                     # (where it lay just before the burst, not when the car was lit)
	_say(early == bursts and absf(took - burn_time) < 0.3 and int(combat.blasts["count"]) == bursts + 1 and int(combat.blasts["seen"]) == seen + 1 and int(Hooks.counts.get("vehicle_exploded", 0)) == events + 1 and car.fire == 2,
		"it bursts when its %.0f s are up and not before: after %.2f s, one burst, shown here, event vehicle_exploded" % [burn_time, took])
	if dir != "":
		await _wait(0.06)
		await _picture("2_burst")
	var peak := rest_y
	for i in 70:
		await get_tree().physics_frame
		peak = maxf(peak, car.global_position.y)
	await _wait(0.6)
	var gone: Array = car.lost.split(",", false)
	var glass_left: Array = car.figure.parts.keys().filter(func(part): return car.figure.is_glass(part))
	_say(peak - rest_y > 0.25 and peak - rest_y < 3.0 and gone.size() >= 4 and glass_left.is_empty() and gone.has("windscreen") and car.figure.parts.size() < parts_before - 3 and car.marks != "" and (dir == "" or car._wreck_shown),
		"the burst throws the car %.2f m up, takes %d of its %d parts off (%s), leaves no glass, marks the rest ('%s'), and it is burnt out" % [peak - rest_y, gone.size(), parts_before, car.lost, car.marks])
	_say(near.health < 900.0 and _outward(near, car, near_at) > 1.0 and is_equal_approx(far.health, 1000.0) and not far.limp,
		"someone lying 3.6 m from it is hurt (%.0f) and thrown %.1f m; someone 17 m off is untouched (%.0f)" % [1000.0 - near.health, _outward(near, car, near_at), 1000.0 - far.health])
	var ran: float = runner.global_position.distance_to(car.global_position)
	_say(ran > 9.0 and 1000.0 - runner.health < 30.0, "someone 5 m off who can run ran when it caught: %.1f m away when it burst, harm %.0f" % [ran, 1000.0 - runner.health])
	var stood_off: float = stander.global_position.distance_to(car.global_position)
	_say(not stander.flees and stood_off > 9.0 and 1000.0 - stander.health < 30.0, "someone 4 m off who does not run from gunfire still backs off from a car alight: %.1f m away when it burst, harm %.0f" % [stood_off, 1000.0 - stander.health])
	if dir != "":
		await _wait(0.8)
		await _picture("3_burnt_out")
	for thing in [car, near, far, runner, stander]:
		thing.queue_free()
	await _wait(0.4)

	# --- the car beside it goes too; the one across the road does not ---
	var first: Node3D = await _car(Vector3.ZERO)
	var beside: Node3D = await _car(Vector3(2.8, 0, 0))
	var across: Node3D = await _car(Vector3(-15.0, 0, 0))      # (on the far side: the burst throws the second car the other way, and it bursts where it lands)
	bursts = combat.blasts["count"]
	first.hurt(first.health + 1.0, 1, {})
	await _until_burnt(first, 12.0)
	await _wait(0.25)          # (a knock is judged over six steps from the touch: core/vehicle.gd, pool P28)
	var caught: int = beside.fire
	var beside_health: float = beside.health
	if dir != "":
		await _wait(1.5)
		await _picture("4_the_next_one_alight")
	var second: float = (1.5 if dir != "" else 0.0) + await _until_burnt(beside, 12.0)
	await _wait(0.5)
	var thrown: float = beside.global_position.distance_to(_on(Vector3(2.8, 0, 0), 0.0))
	_say(caught == 1 and absf(second - burn_time) < 0.4 and int(combat.blasts["count"]) == bursts + 2 and across.fire == 0 and not across.wrecked and is_equal_approx(across.health, across.full_health),
		"a car parked 2.8 m beside it is set alight by the burst (health %.0f, thrown %.1f m) and bursts %.2f s after it; one 15 m off on the other side is untouched (%.0f of %.0f); %d bursts in all" % [beside_health, thrown, second, across.health, across.full_health, int(combat.blasts["count"]) - bursts])
	for thing in [first, beside, across]:
		thing.queue_free()
	await _wait(0.4)

	await _roof_part()
	await _hose_part()

	# --- the rule off; and a fire put out ---
	Rules.set_value("base:vehicle_fire", false)
	car = await _car(Vector3.ZERO)
	bursts = combat.blasts["count"]
	car.hurt(car.health + 1.0, 1, {})
	await _wait(burn_time + 1.0)
	_say(car.wrecked and car.fire == 0 and int(combat.blasts["count"]) == bursts and (dir == "" or car._wreck_shown), "with the rule 'Cars burn' off a wreck just dies: fire %d, no burst in %.0f s" % [car.fire, burn_time + 1.0])
	car.queue_free()
	Rules.set_value("base:vehicle_fire", true)
	car = await _car(Vector3.ZERO)
	car.hurt(car.health + 1.0, 1, {})
	await _wait(1.0)
	var was: int = car.fire
	car.douse()
	await _wait(burn_time)
	_say(was == 1 and car.fire == 2 and int(combat.blasts["count"]) == bursts and car.fire_stats["doused"] == 1 and car.lost == "", "a fire that is put out (as water does) never bursts: fire %d then %d, no burst in %.0f s, nothing lost" % [was, car.fire, burn_time])
	car.queue_free()
	await _wait(0.4)

	# --- still at the wheel ---
	car = await _car(Vector3(0, 0, 20))
	me.pending_vehicle = car
	car.request_enter()
	await _wait(0.8)
	var seated: bool = me.in_car and car.driver_id == 1
	car.hurt(car.health + 1.0, 0, {})
	await _until_burnt(car, 12.0)
	await _wait(0.3)
	_say(seated and combat.is_dead(1), "whoever is still at the wheel when it bursts is killed (at the wheel %s, health %.0f)" % [seated, combat.health_of(1)])

	print("CARFIRE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Item 606: a car left on its roof catches fire after its "roof" seconds (rules/vehicle_fire.json
## roof_secs, a file's burn.roof); one on its wheels beside it does not. Made fault --roof-break: FAIL.
## Item 641: the flamethrower held on a car for its "ignite" seconds sets it alight (wrecked, fire 1);
## one short pulse does not, and the flame's sound is one held voice, not a layer a pulse. --flame-break: FAIL.
func _flame_part() -> void:
	const ID := "example_weapon:rivet_gun"
	var def: Dictionary = combat.weapons.get(ID, {})
	var secs := float(def.get("ignite", 0.0))
	var held: Node3D = await _car(Vector3(-40, 0, 30))
	var brief: Node3D = await _car(Vector3(40, 0, 30))
	var rate := float(def.get("rate", 8.0))
	for pair in [[brief, 0.3], [held, secs + 0.8]]:
		var car: Node3D = pair[0]
		var at: Vector3 = car.global_position + Vector3(0, 0.7, 0)
		var from: Vector3 = at + Vector3(0, 0, 5)
		var t := 0.0
		while t < float(pair[1]) and car.fire == 0:
			combat.shoot(ID, from, at, 0, [])
			await _wait(1.0 / rate)
			t += 1.0 / rate
	_say(secs > 0.0 and held.fire == 1 and held.wrecked and brief.fire == 0 and not brief.wrecked,
		"a flame held on a sedan for up to %.1f s (ignite %.1f s) sets it alight (fire %d, wrecked %s); a 0.3 s burst does not (fire %d)" % [secs + 0.8, secs, held.fire, held.wrecked, brief.fire])
	var voices := 0
	for n in combat._fx.get_children():
		if n is AudioStreamPlayer3D:
			voices += 1
	_say(voices <= 1, "the flame sounds as one voice, not one a pulse (%d players now)" % voices)
	for c in [held, brief]:
		if is_instance_valid(c):
			c.queue_free()
	await _wait(0.4)


func _roof_part() -> void:
	var secs := float(Mods.rules.get("base:vehicle_fire", {}).get("roof_secs", 5.0))
	var flipped: Node3D = await _car(Vector3(-40, 0, -30))
	var upright: Node3D = await _car(Vector3(40, 0, -30))
	flipped.global_transform = Transform3D(Basis(Vector3.FORWARD, PI), _on(Vector3(-40, 0, -30), 1.2))
	flipped.linear_velocity = Vector3.ZERO
	flipped.angular_velocity = Vector3.ZERO
	flipped.sleeping = false
	var took := 0.0
	while flipped.fire == 0 and took < secs + 2.0:
		await get_tree().physics_frame
		took += 1.0 / Engine.physics_ticks_per_second
	_say(flipped.fire == 1 and flipped.wrecked and took >= secs - 0.3 and took <= secs + 1.0 and upright.fire == 0 and not upright.wrecked,
		"a sedan on its roof (up %.2f) catches fire %.1f s later (roof_secs %.0f), wrecked %s; one on its wheels does not (fire %d)" % [flipped.global_basis.y.y, took, secs, flipped.wrecked, upright.fire])
	await _until_burnt(flipped, 12.0)
	for c in [flipped, upright]:
		if is_instance_valid(c):
			c.queue_free()
	await _wait(0.4)


## Item 616: a fire engine with its siren on puts out a car alight 5 m ahead of it, and not one 8 m to its
## side; with the siren off, a car alight ahead burns on. Made fault --hose-break: FAIL.
func _hose_part() -> void:
	var engine: Node3D = main.spawn_entity({"id": "base:fire_engine", "xform": Transform3D(Basis(), _on(Vector3(-20, 0, -40), 0.8)), "transient": true})
	var quiet: Node3D = main.spawn_entity({"id": "base:fire_engine", "xform": Transform3D(Basis(), _on(Vector3(20, 0, -40), 0.8)), "transient": true})
	await _wait(1.2)
	var reach := float(engine.hose.get("reach", 0.0))
	var half: float = engine.body_size.z * 0.5
	var ahead: Node3D = await _car(Vector3(-20, 0, -40 + half + 5.0))
	var aside: Node3D = await _car(Vector3(-20 + 8.0, 0, -40))
	var ahead_quiet: Node3D = await _car(Vector3(20, 0, -40 + half + 5.0))
	me.pending_vehicle = engine          # (a siren goes only with somebody at the wheel)
	engine.request_enter()
	await _wait(0.8)
	engine.siren = true
	quiet.siren = false
	for c in [ahead, aside, ahead_quiet]:
		c.hurt(c.health + 1.0, 0, {})
	await _wait(1.0)
	_say(reach > 5.0 and ahead.fire == 2 and ahead.fire_stats["doused"] == 1 and aside.fire == 1 and ahead_quiet.fire == 1,
		"a fire engine with its siren on (at the wheel %s) puts out a car alight 5 m ahead (fire %d, doused %d; the hose's reach %.0f m), not one 8 m to its side (fire %d); with the siren off one ahead burns on (fire %d)" % [engine.driver_id == 1, ahead.fire, ahead.fire_stats["doused"], reach, aside.fire, ahead_quiet.fire])
	for c in [aside, ahead_quiet]:
		c.douse()
	ahead.queue_free()
	await _wait(0.2)
	await _hose_geometry(engine, half)
	engine.request_exit()
	await _wait(0.8)
	me.global_position = _on(Vector3(0, 0, 30), 0.05)
	for c in [engine, quiet, aside, ahead_quiet]:
		c.queue_free()
	await _wait(0.4)


func _hose_geometry(engine: Node3D, half: float) -> void:
	var wall := _hose_solid(Vector3(1.8, 4.0, 0.3), _on(Vector3(-20, 0, -40 + half + 2.4), 1.5))
	var behind: Node3D = await _car(Vector3(-20, 0, -40 + half + 6.0))
	var high_at: Vector3 = behind.global_position + Vector3.UP * 12.0
	var bridge := _hose_solid(Vector3(7.0, 0.4, 4.0), high_at - Vector3.UP * 0.55)
	var high: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), high_at), "transient": true})
	high.freeze = true
	var incline: Node3D = await _car(Vector3(-17.2, 0, -40 + half + 6.3))
	incline.freeze = true
	incline.global_position.y += 1.0
	var ramp := _hose_solid(Vector3(2.2, 0.3, 4.0), incline.global_position - Vector3.UP * 0.45, -0.18)
	incline.global_basis = Basis(Vector3.RIGHT, ramp.rotation.x)
	for c in [behind, high, incline]:
		c.hurt(c.health + 1.0, 0, {})
	await _wait(0.55)
	_say(behind.fire == 1 and high.fire == 1 and incline.fire == 2,
		"wall %d, on a bridge 12 m above %d, reachable incline %d (1 burning, 2 out)" % [behind.fire, high.fire, incline.fire])
	engine.global_position += Vector3(4.2, 0.0, 2.5)
	var toward: Vector3 = behind.global_position - engine.global_position
	toward.y = 0.0
	engine.global_basis = Basis.looking_at(toward.normalized(), Vector3.UP, true)
	engine.linear_velocity = Vector3.ZERO
	engine.angular_velocity = Vector3.ZERO
	await _wait(0.55)
	_say(behind.fire == 2 and behind.fire_stats["doused"] == 1,
		"after driving around the wall the hose reaches the car: fire %d, doused %d" % [behind.fire, behind.fire_stats["doused"]])
	for c in [behind, high, incline]:
		c.douse()
		c.queue_free()
	for solid in [wall, bridge, ramp]:
		solid.queue_free()


func _hose_solid(size: Vector3, at: Vector3, pitch := 0.0) -> StaticBody3D:
	var solid := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	solid.add_child(shape)
	main.add_child(solid)
	solid.global_position = at
	solid.rotation.x = pitch
	return solid


func _make_stage() -> void:
	var stage := StaticBody3D.new()
	var stage_shape := CollisionShape3D.new()
	var stage_box := BoxShape3D.new()
	stage_box.size = Vector3(200, 1, 200)
	stage_shape.shape = stage_box
	stage.add_child(stage_shape)
	main.add_child(stage)
	stage.global_position = AT + Vector3(0, FLOOR - 0.5, 0)
	await _wait(0.3)
	me.velocity = Vector3.ZERO
	me.global_position = _on(Vector3(0, 0, 30), 0.05)
	await _wait(0.5)


func ran_short(driver, car) -> bool:
	return driver == null or not is_instance_valid(driver) or driver.global_position.distance_to(car.global_position) <= 9.0


## Wait for a burning car to be burnt out. Returns the seconds it took (`most` if it never was).
var _before := Vector3.ZERO           # where `beside` was in the last step before the burst

func _until_burnt(car: Node3D, most: float, beside: Node3D = null) -> float:
	var took := 0.0
	while is_instance_valid(car) and car.fire != 2 and took < most:
		if beside != null:
			_before = beside.global_position
		await get_tree().physics_frame
		took += 1.0 / Engine.physics_ticks_per_second
	return took


func _car(at: Vector3) -> Node3D:
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), _on(at, 0.6)), "transient": true})
	await _wait(1.2)
	return car


## How far somebody has gone from `at`, away from a car, over the ground.
func _outward(who: Node3D, car: Node3D, at: Vector3) -> float:
	var out := at - car.global_position
	out.y = 0.0
	return (who.global_position - at).dot(out.normalized())


## A car's burst 3.6 m from somebody it floors, and from somebody a blow had already put down for 2 seconds: both are
## thrown. Their speed away from the car in the steps just after it, and how far they have gone a second later, from
## where they were the step before. --carfire-break=once (core/npc.gd: only the blast that floors them holds the crawl
## off) and --carfire-break=nothrow (the harm of it without the push): FAIL.
func _twice_part() -> void:
	for secs in [0.0, 2.0]:
		for go in 3:
			var car: Node3D = await _car(Vector3(0, 0, -40))
			var who: Node3D = await _someone(_on(Vector3(3.6, 0, -40), 0.95), false)
			if secs > 0.0:
				who._go_down(0)
				await _wait(secs)
				who.global_position = _on(Vector3(3.6, 0, -40), who.global_position.y - _on(Vector3.ZERO, 0.0).y)
				who.linear_velocity = Vector3.ZERO
				await get_tree().physics_frame
			var was_down: bool = who.downed
			var at: Vector3 = who.global_position
			var out := at - car.global_position
			out.y = 0.0
			out = out.normalized()
			car._burst()
			if OS.get_cmdline_user_args().has("--carfire-break=nothrow"):
				who.linear_velocity = Vector3.ZERO
			var speeds: Array = []
			for i in 12:
				await get_tree().physics_frame
				speeds.append(snappedf(who.linear_velocity.dot(out), 0.1))
			await _wait(0.8)
			var gone := _outward(who, car, at)
			_say(was_down == (secs > 0.0) and who.downed and who.health < 1000.0 and float(speeds.max()) > 3.0 and float(speeds[6]) > 2.0 and gone > 1.5,
				"a car bursts 3.6 m from somebody %s: away from it at %s m/s in the steps after, %.1f m gone in a second (harm %.0f, down %s)" % ["down for 2 s" if secs > 0.0 else "on their feet", speeds, gone, 1000.0 - who.health, who.downed])
			for thing in [car, who]:
				thing.queue_free()
			await _wait(0.3)


## The same, as a guest sees it (--join=127.0.0.1 --carfire=twiceguest, the host with --carfire=twice --carfire-guest):
## how far its own copy of each of the six goes over the ground. A crawl is under half a metre in that time.
func _twice_guest() -> void:
	await _make_stage()
	me.global_position = _on(Vector3(5, 0, 30), 0.05)
	var from: Dictionary = {}
	var most: Dictionary = {}
	var quiet := 0.0
	var all := 0.0
	while all < 150.0 and not (from.size() >= 6 and quiet > 4.0):
		await get_tree().physics_frame
		var step := 1.0 / Engine.physics_ticks_per_second
		all += step
		quiet += step
		for n in get_tree().get_nodes_in_group("npcs"):
			if n.global_position.distance_to(_on(Vector3(0, 0, -40), 0.0)) > 25.0:
				continue
			quiet = 0.0
			var flat := Vector2(n.global_position.x, n.global_position.z)
			var id := n.get_instance_id()           # (each has the name of the one before)
			if not from.has(id):
				from[id] = flat
				most[id] = 0.0
			most[id] = maxf(most[id], flat.distance_to(from[id]))
	var far: Array = most.values().map(func(v): return snappedf(v, 0.1))
	_say(far.size() == 6 and far.all(func(v): return v > 1.5), "a guest sees all six thrown, the three on their feet and the three down for 2 s: %s m" % [far])


## A point on the stage: over (or under) `v`, `up` metres above the floor.
func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(AT.x + v.x, AT.y + FLOOR + up, AT.z + v.z)


## Someone with health to spare, who stands and takes it or (runs) is easily frightened.
func _someone(at: Vector3, runs: bool) -> Node3D:
	var who: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "armed": false})
	await _wait(0.4)
	who.health = 1000.0
	who.flees = runs
	who.nerve = 0.2
	return who


func _say(ok: bool, what: String) -> void:
	print("CARFIRE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _picture(file: String) -> void:
	if dir == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## Item 672: the town line's bus has nobody at the wheel; taking it through the real entry (request_enter)
## puts nobody out of it and no pedestrian appears. Made fault --carfire-break=pick (the old pick, in run()).
func _bus_entry_part() -> void:
	var bus: Node3D = main.spawn_entity({"id": "base:bus", "xform": Transform3D(Basis(), me.global_position + Vector3(0, 1.5, -25)), "transient": true, "driverless": true})
	if bus == null:
		_say(false, "a driverless bus could not be spawned")
		return
	bus.autopilot = true
	await _wait(0.5)
	var out_n := put_out.size()
	var folk_n: int = get_tree().get_nodes_in_group("npcs").size()
	var stale_n: int = me.get("_stale_hold")
	var was_driverless: bool = bus.driverless
	var before: int = bus.driver_id
	if break_guard:          # made fault: the driverless guard is gone, so a bus with nobody at the wheel has someone put out of it
		bus.driverless = false
	me.pending_vehicle = bus
	bus.request_enter()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var at_once: int = bus.driver_id
	await _wait(0.4)
	var later: int = bus.driver_id
	var stale_d: int = int(me.get("_stale_hold")) - stale_n
	var folk_now: int = get_tree().get_nodes_in_group("npcs").size()
	var for_bus: Array = put_out.slice(out_n).filter(func(i): return i.vehicle == bus)
	print("CARFIRE bus driver_id: before %d, at once %d, +0.4 s %d, stale holds let go %d" % [before, at_once, later, stale_d])
	_say(was_driverless and before == 0 and for_bus.is_empty() and folk_now == folk_n and at_once == me.peer_id and later == me.peer_id and stale_d == 0,
		"hijacking the driverless town-line bus through request_enter puts nobody out (put out %d, people %d to %d) and the entrant, and nobody else, holds the wheel (driver_id %d, %d, %d; seat let go %d times)" % [for_bus.size(), folk_n, folk_now, before, at_once, later, stale_d])
	bus.driver_id = 0
	bus.queue_free()
	await _wait(0.3)
