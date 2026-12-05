extends Node
## Development tool: the fixes that came out of the first evening two people played it
## (walaby and a friend, 2026-12-04).
##     -- --host --notes
## A car in deep water drowns its engine; things asleep in the air wake when gravity
## changes; heavy gravity slows the legs; the map's teleport; the clock that moves, and the
## one that follows the real time; the radio's volume; and a player who lost a hand comes
## back with it after dying and after being caught. From walaby's first evening on the
## pad (2026-12-05): getting out of a van lying on its side, and a player under the
## ground put back on it. Ends with NOTES: PASS or FAIL.

var main: Node
var city: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.0)
	var me: Node3D = main.local_player()
	var home := me.global_position

	# --- a car in deep water ---
	var deep = null
	for x in range(-900, 901, 30):
		for z in range(-900, 901, 30):
			if deep == null and float(city.water_at(x, z)) - float(city.height(x, z)) > 3.0:
				deep = Vector3(x, float(city.water_at(x, z)), z)
	_say(deep != null, "there is water three metres deep somewhere on the map (%s)" % [deep])
	if deep != null:
		me.global_position = deep + Vector3(8, 1, 0)        # so that the block there is built
		city.refresh()
		await _wait(0.5)
		var wet: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), deep + Vector3(0, 0.3, 0)), "transient": true})
		await _wait(2.5)
		wet.driver_id = 1
		wet.in_throttle = 1.0
		await _wait(0.3)
		_say(wet.flooded and wet.engine_force == 0.0 and wet.global_position.y < deep.y - wet.wade, "a car put in deep water sinks and its engine is dead (flooded %s, %.1f m under, engine force %.0f)" % [wet.flooded, deep.y - wet.global_position.y, wet.engine_force])
		wet.driver_id = 0
		wet.queue_free()
	me.global_position = home
	city.refresh()
	await _wait(1.0)
	# (The dry one is made here, with the player back: far from the player there is no ground to stand on.)
	var dry: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), main.ground(Vector3(home.x + 6, 0.6, home.z))), "transient": true})
	await _wait(1.5)
	dry.driver_id = 1
	dry.in_throttle = 1.0
	await _wait(0.3)
	_say(not dry.flooded and dry.engine_force > 0.0, "a car on dry land is not flooded and drives (engine force %.0f, %.1f m of water over its floor)" % [dry.engine_force, dry._wet])
	_say(int(Hooks.counts.get("vehicle_flooded", 0)) == 1, "the flooding is announced once (vehicle_flooded: %d)" % int(Hooks.counts.get("vehicle_flooded", 0)))
	dry.driver_id = 0
	dry.queue_free()

	# --- gravity: things asleep in the air ---
	Rules.set_value("base:gravity", 0.0)
	var box: RigidBody3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), main.ground(Vector3(home.x + 3, 5.0, home.z + 3))), "transient": true})
	var waited := 0.0
	while not box.sleeping and waited < 6.0:
		await _wait(0.2)
		waited += 0.2
	var hung_at := box.global_position.y
	var asleep := box.sleeping
	Rules.set_value("base:gravity", 9.8)
	await _wait(1.5)
	_say(asleep and hung_at - box.global_position.y > 3.0, "a crate asleep in the air at no gravity (asleep %s after %.1f s) falls when gravity comes back (%.1f m)" % [asleep, waited, hung_at - box.global_position.y])
	box.queue_free()

	# --- gravity: heavy legs ---
	# Walk down the clearest way: whichever way the player happened to face, a wall or a kerb
	# ahead used to cut the walk short now and then (once 0.00 m, once 3.40 m against 4.9).
	var room := -1.0
	var space := me.get_world_3d().direct_space_state
	for i in 8:
		var turn := i * PI / 4.0
		var fwd := Vector3(-sin(turn), 0, -cos(turn))
		var q := PhysicsRayQueryParameters3D.create(home + Vector3.UP * 0.5, home + Vector3.UP * 0.5 + fwd * 12.0)
		q.exclude = [me.get_rid()]
		var hit := space.intersect_ray(q)
		var free_m: float = 12.0 if hit.is_empty() else home.distance_to(hit.position)
		if free_m > room:
			room = free_m
			me.rotation.y = turn
	print("NOTES walking with %.1f m clear ahead" % room)
	var paces: Array = []
	for g in [9.8, 30.0]:
		Rules.set_value("base:gravity", g)
		me.global_position = home
		await _wait(0.4)
		var settle := 0.0             # (put back at home it drops and lands first; a landing holds the legs still)
		while (not me.is_on_floor() or me.stance != "") and settle < 3.0:
			await _wait(0.1)
			settle += 0.1
		print("NOTES walking at gravity %.1f from stance '%s', on the floor %s, after %.1f s" % [g, me.stance, me.is_on_floor(), settle])
		Input.action_press("move_fwd")
		await _wait(0.5)
		var from := me.global_position
		await _wait(1.0)
		paces.append(Vector2(me.global_position.x - from.x, me.global_position.z - from.z).length())
		Input.action_release("move_fwd")
	Rules.set_value("base:gravity", 9.8)
	_say(paces[0] > 2.0 and paces[1] > paces[0] * 0.45 and paces[1] < paces[0] * 0.7, "at three times the gravity a player walks slower: %.2f m in a second, against %.2f" % [paces[1], paces[0]])

	# --- teleport from the map ---
	var there := Vector3(home.x + 150.0, 0.0, home.z - 120.0)
	main.request_teleport(there.x, there.z)
	await _wait(0.5)
	var off := Vector2(me.global_position.x - there.x, me.global_position.z - there.z).length()
	var above: float = me.global_position.y - maxf(float(city.height(there.x, there.z)), float(city.water_at(there.x, there.z)))
	_say(off < 1.0 and above > -0.5 and above < 30.0, "asking to be put somewhere 190 m off puts the player there (%.1f m off, %.1f m above the ground or water)" % [off, above])
	Rules.set_value("base:teleport", false)
	main.request_teleport(home.x, home.z)
	await _wait(0.3)
	_say(Vector2(me.global_position.x - there.x, me.global_position.z - there.z).length() < 5.0, "and does nothing when the rule is off")
	Rules.set_value("base:teleport", true)
	main.request_teleport(home.x, home.z)
	await _wait(0.5)

	# --- the clock ---
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(2.2)
	var still := float(Rules.get_value("base:time_of_day"))
	Rules.set_value("base:day_length", 1.0)          # a day a minute: 0.4 hours a second
	await _wait(3.3)
	var moved := float(Rules.get_value("base:time_of_day")) - 13.0
	Rules.set_value("base:day_length", 0.0)
	_say(is_equal_approx(still, 13.0) and moved > 0.75 and moved < 1.7, "the clock stands still by default (%.2f), and with a day a minute long moves on %.2f hours in 3.3 s" % [still, moved])
	Rules.set_value("base:real_clock", true)
	await _wait(1.3)
	var t: Dictionary = Time.get_time_dict_from_system()
	var real := float(t["hour"]) + float(t["minute"]) / 60.0
	var shown := float(Rules.get_value("base:time_of_day"))
	_say(absf(shown - real) < 0.03, "following the real clock, the hour is the machine's (%.2f, the machine says %.2f)" % [shown, real])
	Rules.set_value("base:real_clock", false)
	Rules.set_value("base:time_of_day", 13.0)

	# --- the radio's volume ---
	var radio: Node = main.radio
	var was: float = radio.volume_db
	var bus := AudioServer.get_bus_index("Radio")
	var out := AudioServer.get_bus_index("RadioOutside")
	radio.set_volume(-9.0)
	var set_ok: bool = is_equal_approx(AudioServer.get_bus_volume_db(bus), -9.0) and is_equal_approx(AudioServer.get_bus_volume_db(out), -13.0) and not AudioServer.is_bus_mute(bus)
	radio.set_volume(-100.0)
	var mute_ok: bool = AudioServer.is_bus_mute(bus) and AudioServer.is_bus_mute(out)
	radio.set_volume(100.0)
	var top_ok: bool = is_equal_approx(radio.volume_db, radio.VOLUME_MOST) and not AudioServer.is_bus_mute(bus)
	radio.set_volume(was)
	_say(set_ok and mute_ok and top_ok, "the radio's volume moves both its buses (%s), mutes at the bottom (%s) and stops at +%d dB (%s)" % [set_ok, mute_ok, int(radio.VOLUME_MOST), top_ok])

	# --- coming back whole ---
	var combat: Node = main.combat
	for way in ["caught", "killed"]:
		combat.heal(1)
		await _wait(0.3)
		var hand: Vector3 = me.figure.parts["forearm_r"].global_position + Vector3.DOWN * 0.15
		combat.damage(me, 20.0, 0, {"at": hand})
		combat.damage(me, 20.0, 0, {"at": hand})
		await _wait(0.2)
		var gone: bool = combat.lost_of(1) == ["forearm_r"] and not me.figure.parts.has("forearm_r")
		if way == "caught":
			Hooks.emit("player_busted", {"id": 1})
			await _wait(0.3)
		else:
			combat.damage(me, 1000.0)
			await _wait(float(Rules.get_value("base:respawn_time", 3.0)) + 0.8)
		_say(gone and combat.lost_of(1).is_empty() and me.figure.parts.has("forearm_r") and is_equal_approx(combat.health_of(1), combat.max_health()),
			"a player who lost a hand (%s) and was %s comes back with it, at full health (lost now %s, health %.0f)" % [gone, way, combat.lost_of(1), combat.health_of(1)])
	await _on_its_side(me)
	print("NOTES: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## A van on its side, driver's side down: getting out used to put you 1.9 m along the
## van's own left, which pointed into the ground, and you could not come back up.
func _on_its_side(me: Node3D) -> void:
	await _wait(1.0)
	var at: Vector3 = me.global_position + Vector3(4.0, 0, 0)
	at.y = city.surface(at.x, at.z) + 1.0                 # (main.ground adds the height to the y it is given)
	var lying := Basis(Vector3(0, 0, 1), -PI / 2.0)          # its +X (the left) points down
	var van: Node3D = main.spawn_entity({"id": "base:van", "xform": Transform3D(lying, at), "transient": true})
	van.freeze = true             # held on its side, side down on the ground (left alone it can roll back onto its wheels)
	await _wait(0.5)
	var left_down: bool = van.global_basis.x.y < -0.7
	print("NOTES the van lies with its middle %.2f m above the ground, its left pointing %s" % [van.global_position.y - city.surface(van.global_position.x, van.global_position.z), van.global_basis.x])
	var old_spot: Vector3 = van.global_position + van.global_basis.x * 1.9 + Vector3.UP * 0.4      # how it was done before
	var new_spot: Vector3 = me.exit_spot(van)
	var floor_old: float = city.surface(old_spot.x, old_spot.z)
	var floor_new: float = city.surface(new_spot.x, new_spot.z)
	_say(left_down and old_spot.y < floor_old - 0.1 and new_spot.y >= floor_new,
		"a van on its left side: the old way out was %.2f m under the ground, the new one is %.2f m above it" % [floor_old - old_spot.y, new_spot.y - floor_new])
	me.global_position = van.global_position + Vector3(0, 0, 3.0)
	await _wait(0.2)
	me._use()
	var waited := 0.0
	while not me.in_car and waited < 3.0:
		await _wait(0.1)
		waited += 0.1
	var got_in: bool = me.in_car
	me._use()
	await _wait(1.5)
	var ground_y: float = city.surface(me.global_position.x, me.global_position.z)
	_say(left_down and got_in and not me.in_car and me.global_position.y > ground_y - 0.3 and me.lifted == 0,
		"out of a van lying on its left side (left down: %s, got in: %s), the player stands %.2f m from the ground, not under it, and did not need lifting (%d)" % [left_down, got_in, me.global_position.y - ground_y, me.lifted])
	van.queue_free()
	await _wait(0.3)
	# --- under the ground, however it happened ---
	var spot: Vector3 = me.global_position
	spot.y = city.surface(spot.x, spot.z)                 # (main.ground adds the height to the y it is given)
	me.global_position = spot + Vector3.DOWN * 3.0
	me.velocity = Vector3.ZERO
	for i in 15:
		await _wait(0.1)
		if i % 5 == 0:
			print("NOTES under: %.1f s, %.2f m from the ground, stance '%s', on the floor %s" % [(i + 1) * 0.1, me.global_position.y - city.surface(me.global_position.x, me.global_position.z), me.stance, me.is_on_floor()])
	var now_y: float = me.global_position.y - city.surface(me.global_position.x, me.global_position.z)
	_say(me.lifted == 1 and now_y > -0.3, "a player put 3 m under the ground is back on top within 1.5 s (%.2f m from it, lifted %d)" % [now_y, me.lifted])


func _say(ok: bool, what: String) -> void:
	print("NOTES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
