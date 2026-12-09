extends Node
## Development tool: plays the game with scripted hands. It feeds real keyboard and
## mouse events into a normal (windowed) copy and checks that the player actually
## walks, looks, jumps, drives, grabs, spawns, welds and deletes. Start it with
##     -- --host --playtest
## It prints one PLAY line per check and "PLAYTEST: PASS" or "PLAYTEST: FAIL",
## saves a few pictures to .test/shots/, then quits.

const Movement := preload("res://core/movement.gd")

var main: Node
var me: CharacterBody3D
var failed := 0
var shot_dir := ""
var _put_out: Array = []       # drivers put out of their cars while this ran


func run(m: Node) -> void:
	main = m
	main.trainer.classic = true       # (this checks the classic menus, kept behind Settings > Classic menus; the one menu is tools/trainer.gd, item 357)
	get_window().size = Vector2i(1280, 720)
	shot_dir = ProjectSettings.globalize_path("res://.test/shots")
	DirAccess.make_dir_recursive_absolute(shot_dir)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await _wait(1.0)
	me = main.local_player()
	# One part alone, when that is all that is being looked at (the whole run is three minutes).
	if "--only=police" in OS.get_cmdline_user_args():
		for rule in ["base:pedestrians", "base:traffic"]:
			Rules.set_value(rule, 0)
		await _wait(1.0)
		await _police()
		print("PLAYTEST (police only): ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
		get_tree().quit()
		return
	if "--only=fists" in OS.get_cmdline_user_args():
		await _fists(36.0)
		print("PLAYTEST (fists only): ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
		get_tree().quit()
		return

	# --- on foot ---
	_place(Vector3(0, 0.1, 9), 0.0)
	await _wait(0.5)
	var from := me.position
	await _hold([KEY_W], 1.0)
	_check("W walks forward", from.z - me.position.z > 3.5 and absf(me.position.x - from.x) < 0.5, me.position - from)
	from = me.position
	await _hold([KEY_D], 0.5)
	_check("D steps right", me.position.x - from.x > 1.5, me.position - from)
	from = me.position
	await _hold([KEY_A], 0.5)
	_check("A steps left", from.x - me.position.x > 1.5, me.position - from)
	from = me.position
	await _hold([KEY_S], 0.5)
	var walked := me.position.z - from.z
	from = me.position
	await _hold([KEY_S, KEY_SHIFT], 0.5)
	var ran := me.position.z - from.z
	_check("S walks back, Shift runs faster", walked > 1.5 and ran > walked * 1.3, [walked, ran])
	_key(KEY_SPACE, true)
	var top := me.position.y
	for i in 30:
		await get_tree().physics_frame
		top = maxf(top, me.position.y)
	_key(KEY_SPACE, false)
	_check("Space jumps", top - from.y > 0.5, top - from.y)
	await _wait(0.6)

	# --- looking ---
	var yaw := me.rotation.y
	var pitch: float = me.pitch
	_mouse_move(Vector2(200, -80))
	await _wait(0.1)
	_check("mouse right turns right", is_equal_approx(me.rotation.y, yaw - 200 * me.LOOK), me.rotation.y - yaw)
	_check("mouse up looks up", is_equal_approx(me.pitch, pitch + 80 * me.LOOK), me.pitch - pitch)
	_key_tap(KEY_V)
	await _wait(0.3)
	_check("V switches to first person", me.first_person and not me.body_mesh.visible and me.arm.get_hit_length() < 0.1)
	await _shot("play_first_person")
	_key_tap(KEY_V)
	await _wait(0.2)
	_check("V switches back", not me.first_person and me.body_mesh.visible)

	# --- driving ---
	var car: Node3D = main.find_entity("base:sedan", main.ground(Vector3(8, 0.3, 4)), 3.0)
	_place(Vector3(8, 0.1, 7), 0.0)
	await _wait(0.3)
	_key_tap(KEY_E)
	await _wait(0.5)
	_check("E gets in the nearest car", car != null and me.in_car and me.vehicle == car and car.driver_id == 1)
	if car and me.vehicle == car:
		# The radio: on when you get in, in step with the broadcast; . and , turn the dial.
		var radio: Node = main.radio
		await _wait(0.8)            # (its files are read on another thread the first time)
		var h: Dictionary = radio.heard()
		var bus := AudioServer.get_bus_index("Radio")
		var level: float = maxf(AudioServer.get_bus_peak_volume_left_db(bus, 0), AudioServer.get_bus_peak_volume_right_db(bus, 0))
		_check("the car's radio comes on when you get in, in the middle of what is being broadcast, and sound reaches the Radio bus",
			car.radio == radio.own_station(car) and h["playing"] and absf(h["at"] - h["should_be_at"]) < 0.35 and level > -60.0, [h, level])
		# The car's own sounds: the engine as soon as we are in, and H for the horn.
		var cars_bus := AudioServer.get_bus_index("Cars")
		var idling: Dictionary = main.car_sound.voice_of(car)
		var idle_level: float = maxf(AudioServer.get_bus_peak_volume_left_db(cars_bus, 0), AudioServer.get_bus_peak_volume_right_db(cars_bus, 0))
		_key(KEY_H, true)
		await _wait(0.5)
		var horn_on: bool = car.horn and main.car_sound.voice_of(car).get("horn", false)
		var horn_level: float = maxf(AudioServer.get_bus_peak_volume_left_db(cars_bus, 0), AudioServer.get_bus_peak_volume_right_db(cars_bus, 0))
		_key(KEY_H, false)
		await _wait(0.4)
		_check("in the car its engine is heard idling, and H sounds the horn for as long as it is held",
			idling.get("engine", false) and idle_level > -60.0 and horn_on and horn_level > idle_level + 3.0 and not car.horn and not main.car_sound.voice_of(car).get("horn", true),
			[idling.get("rpm", 0.0), idle_level, horn_level])
		var stops: Array = [car.radio]
		var each_fine := true
		for i in radio.dial.size():
			_key_tap(KEY_PERIOD)
			await _wait(0.8)
			h = radio.heard()
			stops.append(car.radio)
			if car.radio != h["station"] or (h["playing"] and absf(h["at"] - h["should_be_at"]) < 0.35) != (car.radio != ""):
				each_fine = false
		var distinct: Dictionary = {}
		for s in stops:
			distinct[s] = true
		_check(". steps the dial through every station and off, each in step with its broadcast", each_fine and distinct.size() == radio.dial.size() + 1 and distinct.has(""), stops)
		_key_tap(KEY_COMMA)
		await _wait(0.8)
		_check(", steps back", car.radio == stops[stops.size() - 2], [car.radio, stops])
		if car.radio == "":         # drive with it on
			_key_tap(KEY_COMMA)
			await _wait(0.5)
		var start := car.position
		var heading := car.global_basis.z
		await _hold([KEY_W], 2.0)
		var driven := (car.position - start).dot(heading)
		_check("W drives the car forward", driven > 5.0, driven)
		_check("camera sits behind the car", (-me.cam.global_basis.z).dot(car.global_basis.z) > 0.9, (-me.cam.global_basis.z).dot(car.global_basis.z))
		await _shot("play_in_car")
		await _hold([KEY_SPACE], 1.5)
		_check("Space brakes to a stop", car.linear_velocity.length() < 1.0, car.linear_velocity.length())
		var facing := car.rotation.y
		await _hold([KEY_W, KEY_A], 1.5)
		_check("A steers left", wrapf(car.rotation.y - facing, -PI, PI) > 0.15, wrapf(car.rotation.y - facing, -PI, PI))
		await _wait(1.0)
		_check("camera turned with the car", (-me.cam.global_basis.z).dot(car.global_basis.z) > 0.9, (-me.cam.global_basis.z).dot(car.global_basis.z))
		_mouse_move(Vector2(300, 0))
		await _wait(0.4)
		var aside: float = (-me.cam.global_basis.z).dot(car.global_basis.z)
		await _wait(3.0)
		_check("mouse looks around in the car, then the view drifts back", aside < 0.85 and (-me.cam.global_basis.z).dot(car.global_basis.z) > 0.95, aside)
		# V: the view from the driver's seat.
		_key_tap(KEY_V)
		await _wait(0.4)
		var seat := {"off": me.cam.global_position.distance_to(car.to_global(car.eye_point())), "ahead": (-me.cam.global_basis.z).dot(car.global_basis.z),
			"head": car._head_part != null and car._head_part.visible, "driver": car._driver.visible, "arms": car._arms.size()}
		_check("V in a car looks out from the driver's seat: the view is from the driver's eyes, the way the car faces; your head is not drawn, your arms are",
			seat["off"] < 0.02 and seat["ahead"] > 0.95 and not seat["head"] and seat["driver"] and seat["arms"] == 2, seat)
		await _shot("play_seat_view")
		await _hold([KEY_W, KEY_D], 1.2)
		await get_tree().process_frame        # (measure where a picture would be taken: after the step's own code has run)
		var turned: Dictionary = car.wheel_seen()
		turned["off"] = me.cam.global_position.distance_to(car.to_global(car.eye_point()))
		_check("D turns the steering wheel to the right in front of you, hands on it, and the view stays with the car as it moves",
			turned["angle"] < -1.0 and turned["top"].x < -0.1 and turned["off_hand"] < 0.002 and turned["off"] < 0.02 and car.linear_velocity.length() > 1.0, turned)
		await _shot("play_seat_view_turning")
		await _hold([KEY_SPACE], 1.5)
		_mouse_move(Vector2(-400, 0))
		await _wait(0.3)
		var glance: float = (-me.cam.global_basis.z).dot(car.global_basis.z)
		var glance_off: float = me.cam.global_position.distance_to(car.to_global(car.eye_point()))
		await _shot("play_seat_view_glance")
		await _wait(3.0)
		_check("from the seat the mouse looks round the cabin, then the view comes back to the road", glance < 0.9 and glance_off < 0.02 and (-me.cam.global_basis.z).dot(car.global_basis.z) > 0.95, [glance, glance_off])
		_key_tap(KEY_V)
		await _wait(0.4)
		_check("V again goes back behind the car, and your head is drawn again", me.cam.global_position.distance_to(car.global_position) > 4.0 and car._head_part.visible and (-me.cam.global_basis.z).dot(car.global_basis.z) > 0.9,
			me.cam.global_position.distance_to(car.global_position))
		Rules.set_value("base:time_of_day", 22.0)
		await _wait(0.3)
		_check("headlights come on when driving at night", car.lights_on and car._beam.visible)
		await _shot("play_night_drive")
		Rules.set_value("base:time_of_day", 13.0)
		await _wait(0.3)
		_check("and go off by day", not car.lights_on)
		await _hold([KEY_SPACE], 1.5)
		start = car.position
		heading = car.global_basis.z
		await _hold([KEY_S], 1.5)
		_check("S reverses", (car.position - start).dot(heading) < -1.0, (car.position - start).dot(heading))
		await _hold([KEY_SPACE], 1.0)
		_key_tap(KEY_E)
		var jolt: float = car.linear_velocity.length()
		for i in 6:
			await get_tree().physics_frame
			jolt = maxf(jolt, car.linear_velocity.length())
		await _wait(0.4)
		_check("getting out does not kick the car or hurt you", jolt < 1.0 and is_equal_approx(main.combat.health_of(1), 100.0), [jolt, main.combat.health_of(1)])
		_check("E gets out beside the car", not me.in_car and me.vehicle == null and car.driver_id == 0 and me.position.distance_to(car.position) < 4.0 and me.body_mesh.visible, [me.in_car, car.driver_id, me.position.distance_to(car.position), me.body_mesh.visible, main.combat.health_of(1), car.linear_velocity.length()])
		await _wait(0.4)
		_check("the radio stops when you get out, and the car keeps its station", not main.radio._inside.playing and main.radio.stations.has(car.radio), car.radio)
		# Getting out while looking from the seat leaves you looking through your own eyes, on foot.
		_key_tap(KEY_E)
		await _wait(0.8)
		_key_tap(KEY_V)
		await _wait(0.3)
		var was_in: bool = me.in_car and me.cam.global_position.distance_to(car.to_global(car.eye_point())) < 0.02
		_key_tap(KEY_E)
		await _wait(0.6)
		_check("getting out from the seat view leaves the view at your own eyes, on foot", was_in and not me.in_car and me.first_person and me.cam.global_position.distance_to(me.global_position + Vector3.UP * 1.6) < 0.05,
			[was_in, me.in_car, me.cam.global_position.distance_to(me.global_position + Vector3.UP * 1.6)])
		# (walaby's playtest, 2026-12-05: "when you exit the car, the players face remains superimposed over the view")
		_check("out of the car and still in first person, your own body is not drawn over the view", me.first_person and not me.body_mesh.visible, [me.first_person, me.body_mesh.visible])
		await _shot("play_out_of_car_first_person")
		_key_tap(KEY_V)
		await _wait(0.3)

	# --- the grab tool ---
	_place(Vector3(0, 0.1, 32), 0.0)
	var crate: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), main.ground(Vector3(0, 0.5, 27))), "asleep": false})
	await _wait(0.8)
	await _aim_at(crate.position)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await _wait(0.3)
	_check("left mouse grabs what the crosshair is on", me.held == crate and crate.holder == 1)
	_mouse_move(Vector2(0, -160))          # look up: the crate should come up with the view
	await _wait(1.2)
	_check("held object follows the view", crate.position.y > 1.8, crate.position.y)
	var before: float = me.hold_dist
	_mouse_button(MOUSE_BUTTON_WHEEL_UP, true)
	_mouse_button(MOUSE_BUTTON_WHEEL_UP, false)
	await _wait(0.2)
	_check("wheel pushes it further away", me.hold_dist > before)
	await _shot("play_holding")
	_mouse_button(MOUSE_BUTTON_RIGHT, true)
	_mouse_button(MOUSE_BUTTON_RIGHT, false)
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.5)
	var hung := crate.position
	await _wait(0.5)
	_check("right mouse freezes it in the air", me.held == null and crate.freeze and crate.position.distance_to(hung) < 0.01 and hung.y > 1.5, hung)

	# --- menus ---
	_key_tap(KEY_Q)
	await _wait(0.3)
	_check("Q opens the spawn menu", main.spawn_menu.visible and Net.ui_open)
	var count: int = main.entities.get_child_count()
	# (The menu comes in screens since Iteration 146: the first lists the kinds. Click the
	# props, then the first prop, as a player would. tools/spawnmenu.gd checks the number pad.)
	var clicked: Array = []
	for pick in [1, 0]:
		var buttons: Array = main._spawn_list.get_children().filter(func(c): return c is Button and not c.is_queued_for_deletion())
		if buttons.size() <= pick:
			break
		var button: Button = buttons[pick]
		clicked.append(button.text)
		var holder: Node = button.get_parent()
		while holder != null and not holder is ScrollContainer:
			holder = holder.get_parent()
		if holder != null:
			holder.ensure_control_visible(button)
			await _wait(0.2)
		var at: Vector2 = button.get_global_rect().get_center()
		_mouse_move(Vector2.ZERO, at)
		_mouse_button(MOUSE_BUTTON_LEFT, true, at)
		_mouse_button(MOUSE_BUTTON_LEFT, false, at)
		await _wait(0.4)
	_check("clicking a kind, then a thing in it, makes that thing", clicked.size() == 2 and main.entities.get_child_count() == count + 1, clicked)
	if main.spawn_menu.visible:
		_key_tap(KEY_Q)
	await _wait(0.2)
	_check("spawn menu closes again", not main.spawn_menu.visible and not Net.ui_open)
	_key_tap(KEY_Z)
	await _wait(0.3)
	_check("Z undoes the last spawn", main.entities.get_child_count() == count)
	_key_tap(KEY_R)
	await _wait(0.2)
	_check("R opens the rules panel", main.rules_panel.visible and Net.ui_open)
	_key_tap(KEY_R)
	await _wait(0.2)
	_check("R closes it", not main.rules_panel.visible and not Net.ui_open)

	# --- weld and delete ---
	var one: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), main.ground(Vector3(-3, 0.5, 27))), "asleep": false})
	var two: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), main.ground(Vector3(-4.2, 0.5, 27))), "asleep": false})
	await _wait(0.5)
	await _aim_at(one.position)
	_key_tap(KEY_F)
	await _wait(0.2)
	await _aim_at(two.position)
	_key_tap(KEY_F)
	await _wait(0.4)
	_check("F on two things welds them", main.welds.get_child_count() == 1)
	_key_tap(KEY_G)
	await _wait(0.3)
	_check("G unwelds", main.welds.get_child_count() == 0)
	_key_tap(KEY_X)
	await _wait(0.3)
	_check("X deletes what the crosshair is on", not is_instance_valid(two) or two.is_queued_for_deletion())

	# --- weapons ---
	var combat: Node = main.combat
	_place(Vector3(12, 0.1, 35), 0.0)
	var target: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), main.ground(Vector3(12, 0.5, 28))), "asleep": false})
	await _wait(0.8)
	_key_tap(KEY_2)
	await _wait(0.3)
	_check("2 takes out the pistol", me.weapon == "base:pistol" and me._gun != null, me.weapon)
	var out_front: Vector3 = me.global_transform.affine_inverse() * me.muzzle()
	var gun_way: Vector3 = me.global_basis.inverse() * me._gun.global_basis.z       # the gun's front, as the player sees it
	var gun_rise := asin(clampf(gun_way.y, -1.0, 1.0))
	_check("the pistol is in the hand, pointing ahead and as far up or down as the player looks, its muzzle out in front",
		me.figure != null and is_same(me.figure.held, me._gun) and absf(gun_rise - me.pitch) < 0.08 and absf(gun_way.x) < 0.05 and gun_way.z < 0.0
		and out_front.z < -0.4 and out_front.z > -1.2 and out_front.y > 0.9 and out_front.y < 1.9 and absf(out_front.x) < 0.4, [out_front, gun_rise, me.pitch])
	await _shot("play_armed")
	var crate_at := target.position
	await _aim_at(target.position)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	await get_tree().physics_frame
	await _shot("play_firing")
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.5)
	_check("left mouse fires and the shot shoves the crate", combat.stats["hits"] >= 1 and target.position.distance_to(crate_at) > 0.2, [combat.stats, target.position.distance_to(crate_at)])
	_check("the grab tool is put away while armed", me.held == null)
	for i in 4:
		if not is_instance_valid(target):
			break
		await _aim_at(target.position)
		_mouse_button(MOUSE_BUTTON_LEFT, true)
		await get_tree().physics_frame
		_mouse_button(MOUSE_BUTTON_LEFT, false)
		await _wait(0.35)
	await _wait(0.2)
	_check("enough shots break a wooden crate", not is_instance_valid(target) or target.is_queued_for_deletion())

	var walker_at: Vector3 = main.ground(Vector3(12, 1.0, 28))
	var walker: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), walker_at), "path": [walker_at], "transient": true})
	await _wait(1.0)
	for i in 8:           # four through the body; more if some land on an arm or a leg, which count for less
		if walker.dead:
			break
		await _aim_at(walker.position)
		_mouse_button(MOUSE_BUTTON_LEFT, true)
		await get_tree().physics_frame
		_mouse_button(MOUSE_BUTTON_LEFT, false)
		await _wait(0.35)
	_check("shooting a pedestrian kills them", walker.dead and int(Hooks.counts.get("npc_killed", 0)) >= 1, walker.health)
	await _shot("play_shot_pedestrian")

	_key_tap(KEY_3)
	await _wait(0.3)
	var shots: int = combat.stats["shots"]
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await _wait(1.0)
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.2)
	_check("3 takes out the SMG, which keeps firing while held", me.weapon == "base:smg" and combat.stats["shots"] - shots >= 7, combat.stats["shots"] - shots)
	shots = combat.stats["shots"]
	await _wait(0.4)
	_check("and stops when the button is released", combat.stats["shots"] == shots)

	var banger: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, 0.6), main.ground(Vector3(13, 0.5, 27)))})
	await _wait(0.8)
	_key_tap(KEY_4)
	await _wait(0.3)
	for i in 6:
		if banger.wrecked:
			break
		await _aim_at(banger.position + Vector3.UP * 0.6)
		_mouse_button(MOUSE_BUTTON_LEFT, true)
		await get_tree().physics_frame
		_mouse_button(MOUSE_BUTTON_LEFT, false)
		await _wait(0.9)
	_check("4 takes out the shotgun; a few blasts wreck a car", me.weapon == "base:shotgun" and banger.wrecked, banger.health)
	await _wait(1.5)
	await _shot("play_wreck")
	_check("the wreck is alight", banger.fire == 1, banger.fire)
	banger.douse()          # (put out here: its burst would land in the middle of the checks that follow; tools/carfire.gd is where it bursts)

	_place(Vector3(20, 0.1, 36), 0.0)
	var bag: Node3D = main.spawn_entity({"id": "base:barrel", "xform": Transform3D(Basis(), main.ground(Vector3(20, 0.5, 34.4))), "asleep": false})
	var far_one: Node3D = main.spawn_entity({"id": "base:barrel", "xform": Transform3D(Basis(), main.ground(Vector3(20, 0.5, 30))), "asleep": false})
	await _wait(0.8)
	# Fists and hands are one choice, key 1 (walaby, 2026-12-05: "we still have hand and fists in
	# the weapon selector"). Since item 178 the mode decides: with free hands (K) a click on a loose
	# thing picks it up; in combat (K again) the fists are up and a click punches whatever is there.
	_key_tap(KEY_1)
	await _wait(0.3)
	await _hands(false)
	await _aim_at(bag.position)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await _wait(0.2)
	var grabbed_bag: bool = me.held == bag
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(1.0)
	await _hands(true)                                              # combat: the fists come up
	await _aim_at(me.global_position + Vector3(0, 6, -1))          # (a punch at nothing)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.6)
	var up_after: float = me.fists_up
	var bag_at: Vector3 = bag.position
	var far_at: Vector3 = far_one.position
	await _aim_at(bag.position)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.6)
	_check("1 is hands and fists in one: with free hands a click on a loose thing picks it up (%s); in combat the fists are up (%.1f s), and a click punches it instead, shoving it %.2f m; no Fists among the weapons" % [grabbed_bag, up_after, bag.position.distance_to(bag_at)],
		grabbed_bag and up_after > 0.0 and me.weapon == "" and me.held == null and bag.position.distance_to(bag_at) > 0.2 and not combat.order.has(combat.bare), [grabbed_bag, up_after, me.held])
	await _aim_at(far_one.position)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.6)
	_check("but not something out of reach", far_one.position.distance_to(far_at) < 0.05, far_one.position.distance_to(far_at))

	# --- the punch as it is seen: the arm takes a moment to go out, the hands take turns ---
	await _wait(1.1)               # (past the combination's window: the two blows above would make the next one the kick)
	var swings: Array = []         # for each of two blows: [the other hand?, how far out the arm was when first seen, and at its furthest]
	for blow in 2:
		_mouse_button(MOUSE_BUTTON_LEFT, true)
		await get_tree().physics_frame
		_mouse_button(MOUSE_BUTTON_LEFT, false)
		var first_seen := -1.0
		var furthest := 0.0
		var other := false
		var seen_for := 0.0            # watched by the game's own time, not by frames: 30 frames was 0.5 s at 60 a second but 0.2 s at 144, less than the fists' 0.4 s between blows, so on a fast screen the next click was refused (item 13)
		while seen_for < 0.5:
			await get_tree().process_frame
			seen_for += get_process_delta_time()
			if me.figure.pose == "punch":
				var reach: float = me.figure.pose_reached("upper_arm_l" if me.figure.flip else "upper_arm_r")
				if first_seen < 0.0:
					first_seen = reach
					other = me.figure.flip
				furthest = maxf(furthest, reach)
		swings.append([other, snappedf(first_seen, 0.01), snappedf(furthest, 0.01)])
	_check("a punch is a swing, not a jump: the arm is part of the way out when first seen and all the way a moment later, and the next blow is with the other hand; then the fists are back up",
		swings[0][0] != swings[1][0] and swings.all(func(s): return s[1] >= 0.0 and s[1] < 0.8 and s[2] > 0.9) and me.figure.pose == "guard" and not me.figure.flip, swings)
	await _wait(0.6)               # (and again, so the first-person blows below start a combination of their own)

	# --- and in the first-person view: two fists, one jabbing at a time; with empty hands one comes up to punch and goes ---
	var screen: Vector2 = get_viewport().get_visible_rect().size
	_key_tap(KEY_V)
	await _wait(0.5)
	var hands: Array = me.hands_seen()
	var up_ok: bool = (me.first_person and hands.size() == 2 and hands.all(func(h): return h["shown"] and h["ahead"] > 0.25 and Rect2(Vector2.ZERO, screen).has_point(h["at"]) and h["at"].y > screen.y * 0.5)
		and hands[0]["at"].x > screen.x * 0.5 and hands[1]["at"].x < screen.x * 0.5)
	await _shot("play_fists_view")
	var jabs: Array = []           # for each of two blows: [which fist went furthest out (0 right, 1 left), how far ahead, how near the middle of the screen, how far the other one moved]
	for blow in 2:
		var rest_at: Array = me.hands_seen().map(func(h): return h["ahead"])
		_mouse_button(MOUSE_BUTTON_LEFT, true)
		await get_tree().physics_frame
		_mouse_button(MOUSE_BUTTON_LEFT, false)
		var most_ahead := [0.0, 0.0]
		var nearest := [9999.0, 9999.0]
		var seen_for := 0.0            # by time, not frames (36 frames was 0.6 s at 60 a second, 0.25 s at 144: see the swings above)
		var shot_taken := false
		while seen_for < 0.6:
			await get_tree().process_frame
			seen_for += get_process_delta_time()
			var now: Array = me.hands_seen()
			for i in 2:
				most_ahead[i] = maxf(most_ahead[i], now[i]["ahead"])
				nearest[i] = minf(nearest[i], now[i]["at"].distance_to(screen * 0.5))
			if blow == 0 and not shot_taken and seen_for >= 0.08:
				shot_taken = true
				await _shot("play_fists_jab")
		var which := 0 if most_ahead[0] - rest_at[0] > most_ahead[1] - rest_at[1] else 1
		jabs.append([which, snappedf(most_ahead[which], 0.01), snappedf(nearest[which], 1.0), snappedf(most_ahead[1 - which] - rest_at[1 - which], 0.01)])
	var back: Array = me.hands_seen()
	_check("in the first-person view with the fists up there are two fists low in the view, right and left; each blow sends one out toward the middle and back, first one and then the other",
		up_ok and jabs[0][0] != jabs[1][0] and jabs.all(func(j): return j[1] > 0.65 and j[2] < screen.y * 0.25 and absf(j[3]) < 0.02) and back.all(func(h): return h["shown"] and h["ahead"] < 0.5),
		[up_ok, hands.map(func(h): return [h["shown"], Vector2i(h["at"]), snappedf(h["ahead"], 0.01)]), jabs])
	var stays := float(combat.weapons[combat.bare].get("stays_up", 0.0))
	await _hands(false)                        # free hands: the fists go down
	await _wait(0.6)
	var hidden: bool = me.weapon == "" and me.fists_up <= 0.0 and me.hands_seen().all(func(h): return not h["shown"])
	await _hands(true)                         # combat: they come up...
	var came_up := 0.0
	var up_for := 0.0                          # by time, not frames (20 frames was a third of a second at 60 a second)
	while up_for < 0.4:
		await get_tree().process_frame
		up_for += get_process_delta_time()
		for h in me.hands_seen():
			if h["shown"] and Rect2(Vector2.ZERO, screen).has_point(h["at"]):
				came_up = maxf(came_up, h["ahead"])
	await _wait(stays + 0.6)
	var still_up: bool = me.hands_seen().all(func(h): return h["shown"])     # ...and stay up in combat, past the old "stays_up"
	await _hands(false)
	await _wait(0.6)
	var fist_gone: bool = me.hands_seen().all(func(h): return not h["shown"])
	_check("with free hands nothing is in the first-person view; in combat both fists come up and stay up (past %.0f s), and with free hands again they are gone" % stays,
		hidden and came_up > 0.25 and still_up and fist_gone, [hidden, snappedf(came_up, 0.01), still_up, fist_gone])
	_key_tap(KEY_V)
	await _wait(0.3)
	_key_tap(KEY_1)
	await _wait(0.3)

	# --- the walk: arms swing, and elbows fold forward only (they once folded back, which looked like a throw) ---
	_place(Vector3(0, 0.1, 40), 0.0)
	var stroll_from: Vector3 = main.ground(Vector3(-6, 1.0, 34))
	var stroller: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), stroll_from), "path": [stroll_from, main.ground(Vector3(8, 1.0, 34))], "transient": true, "fighter": false})
	await _wait(1.5)
	var sf: Node3D = stroller.figure
	var elbow_back := 0.0          # the furthest either elbow folded backwards (should be none)
	var elbow_most := 0.0          # the furthest either folded forward
	var bend_arm_forward := 0.0    # the left elbow's fold when its arm was furthest forward, and furthest back
	var bend_arm_back := 0.0
	var arm_front := 0.0
	var arm_rear := 0.0
	var strolled := 0.0
	var stroll_at: Vector3 = stroller.position
	for f in 150:
		await get_tree().process_frame
		if f == 40 or f == 60 or f == 80:
			await _aim_at(stroller.position + Vector3.UP * 0.2)
			await _shot("play_walk_%d" % f)
		for side in ["l", "r"]:
			var fold: float = sf.parts["forearm_" + side].rotation.x - sf.rest_of("forearm_" + side).basis.get_euler().x
			elbow_back = maxf(elbow_back, fold)
			elbow_most = maxf(elbow_most, -fold)
		var arm: float = sf.parts["upper_arm_l"].rotation.x - sf.rest_of("upper_arm_l").basis.get_euler().x
		var fold_l: float = -(sf.parts["forearm_l"].rotation.x - sf.rest_of("forearm_l").basis.get_euler().x)
		if arm < arm_front:
			arm_front = arm
			bend_arm_forward = fold_l
		if arm > arm_rear:
			arm_rear = arm
			bend_arm_back = fold_l
	strolled = stroller.position.distance_to(stroll_at)
	_check("someone walking swings their arms, and their elbows fold forward only: most when the arm is forward, least when it is back",
		strolled > 1.5 and arm_front < -0.25 and arm_rear > 0.25 and elbow_back < 0.01 and elbow_most > 0.3 and bend_arm_forward > bend_arm_back + 0.2 and bend_arm_back > 0.05,
		["strolled %.1f m" % strolled, "arm swings %.2f forward, %.2f back" % [-arm_front, arm_rear], "elbow back %.2f, forward %.2f at most" % [elbow_back, elbow_most],
			"left elbow %.2f with the arm forward, %.2f with it back" % [bend_arm_forward, bend_arm_back]])
	stroller.queue_free()

	# --- empty hands in combat: left mouse punches ---
	_key_tap(KEY_1)
	await _wait(0.3)
	await _hands(true)
	_place(Vector3(-6, 0.1, 36), 0.0)
	var sparring_at: Vector3 = main.ground(Vector3(-6, 1.0, 34.3))
	var sparring: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), sparring_at), "path": [sparring_at], "transient": true, "fighter": false})
	await _wait(1.0)
	sparring.freeze = true         # (held where they stand, to be hit again: one who does not hit back would run)
	var fit: float = sparring.health
	var thrown: int = combat.stats["shots"]
	await _aim_at(sparring.position + Vector3.UP * 0.3)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var swung: bool = me.figure != null and me.figure.pose == "punch"
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _shot("play_punch")
	await _wait(0.5)
	_check("with empty hands (1) left mouse on a person is a punch: one blow, it hurts them but leaves them on their feet, the arm swings, and nothing is picked up",
		me.weapon == "" and me.held == null and combat.stats["shots"] == thrown + 1 and sparring.health < fit and not sparring.limp and swung, [combat.stats["shots"] - thrown, fit, sparring.health, sparring.limp, swung])
	# More blows, one after the other: the third of a combination is the kick, which puts them down.
	await _wait(0.6)
	var floored_by: Array = []
	for more in 4:
		if sparring.limp:
			break
		await _aim_at(sparring.position + Vector3.UP * 0.3)
		_mouse_button(MOUSE_BUTTON_LEFT, true)
		await get_tree().physics_frame
		_mouse_button(MOUSE_BUTTON_LEFT, false)
		await _wait(0.5)
		floored_by.append(me.last_strike)
	var floored: bool = sparring.limp
	sparring.freeze = false
	await _wait(0.4)
	var up_then: float = me.fists_up
	await _hands(false)          # in combat a click fights (a stamp); with free hands it picks up
	thrown = combat.stats["shots"]
	await _aim_at(sparring.position)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await _wait(0.3)
	var lifted: bool = me.held == sparring
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.3)
	_check("more blows with empty hands end in a kick that puts them down; and with free hands (K) someone who is down can be picked up",
		floored and not floored_by.is_empty() and floored_by[-1] == "kick" and up_then > 0.0 and lifted and combat.stats["shots"] == thrown, [floored_by, floored, snappedf(up_then, 0.1), lifted, sparring.limp, combat.stats["shots"] - thrown])
	var loose: Node3D = main.spawn_entity({"id": "base:crate", "xform": Transform3D(Basis(), main.ground(Vector3(-12, 0.5, 31))), "asleep": false})
	_place(Vector3(-12, 0.1, 36), 0.0)
	await _wait(0.8)
	thrown = combat.stats["shots"]
	await _aim_at(loose.position)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await _wait(0.3)
	var picked: bool = me.held == loose
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.3)
	_check("and on a loose thing it still picks it up, with no punch thrown", picked and combat.stats["shots"] == thrown, [picked, combat.stats["shots"] - thrown])
	if is_instance_valid(sparring):
		sparring.queue_free()

	# --- a punch is answered: one who hits back comes after you, one who does not runs ---
	_place(Vector3(-6, 0.1, 36), 0.0)
	var tough_at: Vector3 = main.ground(Vector3(-6, 1.0, 34.3))
	var tough: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), tough_at), "path": [tough_at], "transient": true, "fighter": true})
	await _wait(1.0)
	await _hands(true)
	await _aim_at(tough.position + Vector3.UP * 0.3)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.3)
	var roused: bool = tough.angry > 0.0 and tough.foe == 1 and not tough.limp      # (one punch no longer puts them down)
	var blows_seen := 0
	var guard_seen := false
	var swing_seen := false
	var t := 0.0
	var hv: Node = main.hurt_view
	var felt_before: int = hv.stats["felt"]
	var heard_before: int = hv.stats["sounds"]
	var felt_count: int = felt_before
	var felt_ok := true            # every blow felt came from where they stand, and lit the top of the screen most (they are in front)
	var felt_notes: Array = []
	var flash_picture: Image = null
	var own_lean_most := 0.0
	var own_lean_away := 0.0
	var own_flinches_before: int = me.figure.flinches
	var own_voiced_before: int = me.figure.voiced
	while t < 12.0 and (combat.health_of(1) > 80.0 or not swing_seen):       # up again, across to us, and two blows landed
		await get_tree().physics_frame
		t += 1.0 / 60.0
		guard_seen = guard_seen or (tough.guard and tough.figure.pose == "guard")
		swing_seen = swing_seen or tough.figure.pose == "punch"
		blows_seen = tough.strikes
		# Our own body, as the blows land: how far the chest tips, and whether it tips away from them.
		var own_tip: Vector3 = me.figure.parts["torso"].global_basis.y
		if own_tip.angle_to(Vector3.UP) > own_lean_most:
			own_lean_most = own_tip.angle_to(Vector3.UP)
			own_lean_away = Vector3(own_tip.x, 0.0, own_tip.z).normalized().dot(Vector3(me.position.x - tough.position.x, 0.0, me.position.z - tough.position.z).normalized())
		if int(hv.stats["felt"]) > felt_count:
			felt_count = hv.stats["felt"]
			var e: Array = hv.last["edges"]
			var off: float = hv.last["from"].distance_to(tough.global_position)
			felt_notes.append([snappedf(hv.last["amount"], 0.1), snappedf(off, 0.1), hv.last["side"].snapped(Vector2(0.01, 0.01)), e.map(func(v): return snappedf(v, 0.01))])
			felt_ok = felt_ok and hv.last["known"] and off < 2.5 and hv.last["side"].y > 0.7 and e[2] > e[0] and e[2] > e[1] and e[2] > e[3] + 0.2 and hv.last["heard"]
			if flash_picture == null:
				await RenderingServer.frame_post_draw
				flash_picture = get_viewport().get_texture().get_image()
				flash_picture.save_png(shot_dir.path_join("play_hurt.png"))
	await _shot("play_fight")
	# The flash on the screen itself: the top edge is redder while it shows than once it has gone.
	var cleared := 0.0
	while cleared < 3.0 and hv.strength > 0.0:
		await get_tree().process_frame
		cleared += get_process_delta_time()
	var gone: bool = hv.strength <= 0.0
	await RenderingServer.frame_post_draw
	var calm_picture: Image = get_viewport().get_texture().get_image()
	var red_then := _redness(flash_picture, 0.0, 0.02) if flash_picture != null else 0.0
	var red_now := _redness(calm_picture, 0.0, 0.02)
	var mid_then := _redness(flash_picture, 0.45, 0.55) if flash_picture != null else 0.0
	var mid_now := _redness(calm_picture, 0.45, 0.55)
	_check("each blow that lands is felt: a red flash from the side it came from (in front: the top of the screen), a sound, and it fades away",
		felt_count - felt_before >= 2 and felt_ok and int(hv.stats["sounds"]) - heard_before == felt_count - felt_before and gone
			and red_then - red_now > 0.06 and absf(mid_then - mid_now) < 0.03,
		[felt_count - felt_before, felt_notes, "top redder by %.3f, middle by %.3f" % [red_then - red_now, mid_then - mid_now], "gone after %.2f s" % cleared])
	var hurt_to: float = combat.health_of(1)
	_check("someone who hits back, punched, stays on their feet, puts their fists up, comes at you and hits you: your health goes down",
		roused and guard_seen and swing_seen and blows_seen >= 2 and hurt_to <= 80.0 and tough.position.distance_to(me.position) < 2.2, [roused, guard_seen, swing_seen, blows_seen, hurt_to, t])
	var their_health: float = tough.health
	var their_flinches: int = tough.figure.flinches
	var their_voiced: int = tough.figure.voiced
	await _aim_at(tough.position + Vector3.UP * 0.3)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	# The one we hit: their chest tips away from us for a moment, and they are heard.
	var lean_most := 0.0
	var lean_away := 0.0
	var lean_pictured := false
	var lean_at_picture := 0.0
	var lean_t := 0.0
	while lean_t < 0.25:
		await get_tree().process_frame
		lean_t += get_process_delta_time()
		var their_tip: Vector3 = tough.figure.parts["torso"].global_basis.y
		if their_tip.angle_to(Vector3.UP) > lean_most:
			lean_most = their_tip.angle_to(Vector3.UP)
			lean_away = Vector3(their_tip.x, 0.0, their_tip.z).normalized().dot(Vector3(tough.position.x - me.position.x, 0.0, tough.position.z - me.position.z).normalized())
		if not lean_pictured and tough.figure.flinch_now() > 0.6:
			lean_pictured = true
			# (From the side, where a lean away from us can be seen. The view goes back to our own afterwards.)
			var between: Vector3 = (tough.global_position + me.global_position) * 0.5
			var across: Vector3 = (tough.global_position - me.global_position).cross(Vector3.UP).normalized()
			var side_view := Camera3D.new()
			main.add_child(side_view)
			side_view.look_at_from_position(between + across * 3.2 + Vector3.UP * 0.5, between + Vector3.UP * 0.3)
			var own_view: Camera3D = get_viewport().get_camera_3d()
			side_view.make_current()
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(shot_dir.path_join("play_flinch.png"))
			lean_at_picture = tough.figure.parts["torso"].global_basis.y.angle_to(Vector3.UP)
			if own_view != null:
				own_view.make_current()
			side_view.queue_free()
	_check("in the fight a punch hurts them but no longer puts them down", tough.health < their_health and not tough.limp and tough.angry > 0.0, [their_health, tough.health, tough.limp])
	Rules.set_value("base:fight_back", 0)
	await _wait(0.4)
	var upright_again: float = tough.figure.parts["torso"].global_basis.y.angle_to(Vector3.UP)
	_check("a blow is seen and heard on the one it lands on: their chest tips away from it and comes back, and they make a sound; ours does the same when they hit us, and that sound is left to the hurt view",
		tough.figure.flinches == their_flinches + 1 and tough.figure.voiced == their_voiced + 1 and lean_most > 0.2 and lean_most < 0.5 and lean_away > 0.8 and lean_pictured and upright_again < 0.02 and tough.figure.flinch_now() == 0.0
			and me.figure.flinches - own_flinches_before >= 2 and me.figure.voiced == own_voiced_before and own_lean_most > 0.12 and own_lean_away > 0.8,       # (a blow on the arm does less harm than one on the chest, and tips us less)
		["theirs: %d flinch, %d sound, chest tipped %.2f at most (%.2f of it away from us), %.3f a moment later" % [tough.figure.flinches - their_flinches, tough.figure.voiced - their_voiced, lean_most, lean_away, upright_again],
		"ours: %d flinches, %d sounds, chest tipped %.2f at most (%.2f of it away from them)" % [me.figure.flinches - own_flinches_before, me.figure.voiced - own_voiced_before, own_lean_most, own_lean_away],
		"their voice at pitch %.2f, ours %.2f" % [tough.figure.voice_pitch(), me.figure.voice_pitch()], "in the picture their chest is tipped %.2f" % lean_at_picture])
	var blows_then: int = tough.strikes
	await _wait(1.5)
	_check("with the rule People hit back off they stop at once", tough.angry <= 0.0 and not tough.guard and tough.strikes == blows_then and tough.figure.pose == "", [tough.angry, tough.guard, tough.strikes - blows_then])
	Rules.set_value("base:fight_back", 1)
	tough.queue_free()
	combat.heal(1)
	_place(Vector3(-6, 0.1, 36), 0.0)
	var meek_at: Vector3 = main.ground(Vector3(-6, 1.0, 34.3))
	var meek: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), meek_at), "path": [meek_at], "transient": true, "fighter": false})
	await _wait(1.0)
	await _aim_at(meek.position + Vector3.UP * 0.3)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(7.0)
	_check("someone who does not, punched, gets up and runs from you", meek.angry <= 0.0 and not meek.limp and meek.position.distance_to(me.position) > 8.0 and combat.health_of(1) >= 100.0, [meek.position.distance_to(me.position), meek.scared, meek.limp])
	meek.queue_free()

	# --- the map ---
	var mv: Node = main.map_view
	_check("the corner map is on the screen while playing", mv.mini.is_visible_in_tree() and mv.mini.size.x > 100.0 and mv.texture != null, mv.mini.size)
	_key_tap(KEY_M)
	await _wait(0.4)
	_check("M opens the map of the whole town and frees the mouse", mv.is_open() and Net.ui_open)
	var place := Vector2(150.0, -250.0)
	# (Mouse events are in the window's own pixels; the screen is drawn to a fixed size and stretched to the window.)
	var stretch: Vector2 = Vector2(get_window().size) / get_viewport().get_visible_rect().size
	var click_at: Vector2 = (mv.sheet.get_global_rect().position + mv.to_sheet(place.x, place.y)) * stretch
	_mouse_move(Vector2.ZERO, click_at)
	_mouse_button(MOUSE_BUTTON_LEFT, true, click_at)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false, click_at)
	await _wait(0.3)
	var marked = mv.waypoint
	_check("a click on it sets a waypoint at that place in the town", marked != null and Vector2(marked.x - place.x, marked.z - place.y).length() < 4.0, marked)
	var crow_flies: float = Vector2(me.position.x - place.x, me.position.z - place.y).length()
	_check("and the way there by road is drawn: from the player, along the roads, to the waypoint, longer than a straight line",
		mv.route.size() >= 4 and mv.route[0].distance_to(me.position) < 1.0 and mv.route[-1].distance_to(marked) < 0.01 and mv.route_length > crow_flies and mv.route_length < crow_flies * 2.0,
		[mv.route.size(), mv.route_length, crow_flies, mv.stats["route_usec"]])
	await _shot("play_map")
	_mouse_button(MOUSE_BUTTON_WHEEL_UP, true, click_at)
	_mouse_button(MOUSE_BUTTON_WHEEL_UP, false, click_at)
	_mouse_button(MOUSE_BUTTON_WHEEL_UP, true, click_at)
	_mouse_button(MOUSE_BUTTON_WHEEL_UP, false, click_at)
	await _wait(0.3)
	var still_under: float = ((mv.sheet.get_global_rect().position + mv.to_sheet(place.x, place.y)) * stretch).distance_to(click_at)
	_check("the wheel brings the map closer, the place under the mouse staying under it", mv._zoom > 1.4 and still_under < 2.0, [mv._zoom, still_under])
	await _shot("play_map_close")
	# Dragging moves the map and is not a click: the waypoint stays where it was.
	var middle_was: Vector2 = mv._middle
	var grab_at: Vector2 = click_at + Vector2(-80, 60)
	var pull := Vector2(60, 30)
	_mouse_button(MOUSE_BUTTON_LEFT, true, grab_at)
	await get_tree().physics_frame
	for i in 6:
		_mouse_move(pull / 6.0, grab_at + pull * (i + 1) / 6.0)
		await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false, grab_at + pull)
	await _wait(0.2)
	var moved: Vector2 = mv._middle - middle_was
	var should_move: Vector2 = -pull / stretch / mv._scale()
	_check("dragging moves the map with the mouse and sets no waypoint", moved.distance_to(should_move) < 2.0 and mv.waypoint != null and mv.waypoint.distance_to(marked) < 0.01, [moved, should_move])
	click_at = (mv.sheet.get_global_rect().position + mv.to_sheet(place.x, place.y)) * stretch
	_mouse_button(MOUSE_BUTTON_RIGHT, true, click_at)
	_mouse_button(MOUSE_BUTTON_RIGHT, false, click_at)
	await _wait(0.2)
	_check("right mouse clears the waypoint", mv.waypoint == null)
	_mouse_button(MOUSE_BUTTON_LEFT, true, click_at)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false, click_at)
	await _wait(0.2)
	_key_tap(KEY_M)
	await _wait(0.4)
	_check("M again goes back to the game, the waypoint kept and shown on the corner map", not mv.is_open() and not Net.ui_open and mv.waypoint != null)
	await _shot("play_corner_map")
	mv.clear_waypoint()
	# Arriving: a waypoint this close is reached at once.
	var reached: Array = []
	Hooks.on("waypoint_cleared", func(info): reached.append(info.get("reached", false)))
	mv.set_waypoint(me.position + Vector3(9.0, 0.0, 0.0))
	await _wait(0.3)
	_check("arriving at the waypoint clears it and says so", mv.waypoint == null and reached == [true] and main.toast_label.text == "You have arrived", [reached, main.toast_label.text])
	# The rule "Map" off: no corner map, and M says why.
	Rules.set_value("base:map", 0)
	await _wait(0.3)
	var corner_gone: bool = not mv.mini.visible
	_key_tap(KEY_M)
	await _wait(0.4)
	_check("with the rule Map off there is no corner map and M opens nothing", corner_gone and not mv.is_open() and not Net.ui_open and main.toast_label.text.contains("switched off"), [corner_gone, mv.is_open(), main.toast_label.text])
	Rules.set_value("base:map", 1)
	await _wait(0.3)
	mv.set_waypoint(me.position + Vector3(200.0, 0.0, 150.0))
	var had_route: bool = mv.route.size() >= 4
	Rules.set_value("base:map_route", 0)
	await _wait(0.8)
	var no_route: bool = mv.route.is_empty() and mv.waypoint != null
	Rules.set_value("base:map_route", 1)
	await _wait(0.8)
	_check("the rule Route on the map off: the waypoint stays, the line goes, and comes back with the rule", had_route and no_route and mv.route.size() >= 4, [had_route, no_route, mv.route.size()])
	await _shot("play_route")
	# The column of light at the waypoint, seen from here (250 m off): look at it, then switch it off and on.
	var light: MeshInstance3D = mv.beam
	var light_up: bool = is_instance_valid(light) and light.is_visible_in_tree() and Vector2(light.global_position.x - mv.waypoint.x, light.global_position.z - mv.waypoint.z).length() < 0.01
	if light_up:
		await _aim_at(Vector3(light.global_position.x, me.position.y + 12.0, light.global_position.z))
	await _wait(0.3)
	await _shot("play_beam")
	var with_light: Image = get_viewport().get_texture().get_image()
	Rules.set_value("base:map_beam", 0)
	await _wait(0.4)
	await RenderingServer.frame_post_draw
	var without_light: Image = get_viewport().get_texture().get_image()
	var light_off: bool = mv.beam == null
	Rules.set_value("base:map_beam", 1)
	await _wait(0.4)
	# Around the crosshair the picture is pinker with the column than without it.
	var pink := 0.0
	for y in range(int(with_light.get_height() * 0.3), int(with_light.get_height() * 0.5), 3):
		for x in range(int(with_light.get_width() * 0.5) - 6, int(with_light.get_width() * 0.5) + 7, 3):
			var a := with_light.get_pixel(x, y)
			var b := without_light.get_pixel(x, y)
			pink += (a.r - a.g) - (b.r - b.g)
	_check("a column of light stands in the world at the waypoint, is seen from far off, and goes and comes back with the rule Waypoint beam",
		light_up and light_off and is_instance_valid(mv.beam) and pink > 0.5, [light_up, light_off, is_instance_valid(mv.beam), snappedf(pink, 0.01)])
	mv.clear_waypoint()
	await _wait(0.2)
	_check("and it goes when the waypoint does", mv.beam == null)
	_check("and it is back when the rule is on again", mv.mini.visible)
	var silent: Array = []
	for id in combat.weapons:
		var w: Dictionary = combat.weapons[id]
		if Mods.sound(str(w["mod_dir"]).path_join(str(w.get("sound", "")))) == null:
			silent.append(id)
	_check("every weapon's sound file loads from the mod folder", silent.is_empty(), silent)

	_key_tap(KEY_1)
	await _wait(0.3)
	_check("1 goes back to bare hands", me.weapon == "" and me._gun == null)

	# --- dying ---
	combat.damage(me, 40.0)
	await _wait(0.2)
	_check("damage lowers health", is_equal_approx(combat.health_of(1), 60.0) and not me.dead, combat.health_of(1))
	combat.damage(me, 1000.0)
	await _wait(0.3)
	from = me.position
	await _hold([KEY_W], 0.5)
	_check("out of health: dead, lying down, cannot walk", me.dead and combat.is_dead(1) and Vector2(me.position.x - from.x, me.position.z - from.z).length() < 0.1)
	await _shot("play_dead")
	await _wait(float(Rules.get_value("base:respawn_time", 3.0)) + 0.5)
	var home: Array = main.map.get("spawn", [0, 1, 6])
	_check("back at the start with full health", not me.dead and is_equal_approx(combat.health_of(1), 100.0) and me.position.distance_to(main.ground(Vector3(home[0], home[1], home[2]))) < 4.0, [combat.health_of(1), me.position])

	# --- the city pushes back ---
	await _police()
	Rules.set_value("base:police", 0)

	# --- the look ---
	main.combat.heal(1)
	await _wait(0.3)
	_place(Vector3(-4, 0.1, 16), -0.4)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:retro_look", true)
	await _wait(0.8)
	await RenderingServer.frame_post_draw
	var retro := get_viewport().get_texture().get_image()
	await _shot("play_look_retro")
	Rules.set_value("base:retro_look", false)
	await _wait(0.8)
	await RenderingServer.frame_post_draw
	var plain := get_viewport().get_texture().get_image()
	await _shot("play_look_plain")
	Rules.set_value("base:retro_look", true)
	var lines := float(Rules.get_value("base:retro_lines"))
	_check("old-console look draws the picture in big dots", _dots(retro, lines) > 0.995 and _dots(plain, lines) < 0.9, [_dots(retro, lines), _dots(plain, lines)])
	_check("and in fewer colours", _colours(retro) < _colours(plain), [_colours(retro), _colours(plain)])
	# The dot pattern that mixes two shades (the "screen door"): the rule Retro dither sets how much of it there is.
	var speckle: Array = []
	for strength in [1.0, 0.4, 0.0]:
		Rules.set_value("base:retro_dither", strength)
		await _wait(0.4)
		await RenderingServer.frame_post_draw
		speckle.append(snappedf(_speckle(get_viewport().get_texture().get_image(), lines), 0.001))
		if strength == 1.0:
			await _shot("play_look_dither_full")
	await _shot("play_look_dither_none")
	Rules.set_value("base:retro_dither", 0.4)
	Rules.set_value("base:retro_look", false)        # back to how the game ships: the clean picture
	_check("the dot pattern between shades follows the rule Retro dither: much of the top of the picture is patterned at 1, less as the game ships, least at 0 (what is left there is things, not sky)",
		speckle[0] > speckle[1] + 0.05 and speckle[1] > speckle[2] + 0.05 and speckle[2] < 0.15, speckle)

	# --- taking a car someone is driving ---
	Hooks.on("driver_put_out", func(info): _put_out.append(info.driver))
	var driven: Node3D = main.spawn_entity({"id": "base:pickup", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(Vector3(30, 0.5, 48))), "transient": true})
	driven.autopilot = true                # the game "drives" it: it stands in the road with someone at the wheel
	await _wait(1.2)
	var at_wheel: Dictionary = driven.driver_seen()["colors"]
	var door: Vector3 = driven.global_position + driven.global_basis.x * 2.3       # standing at the driver's door
	_place(Vector3(door.x, 0.1, door.z), atan2(driven.global_basis.x.x, driven.global_basis.x.z))
	await _wait(0.5)
	_key_tap(KEY_E)
	await _wait(0.6)
	var person: Node3D = _put_out[0] if _put_out.size() == 1 else null
	var on_road: Dictionary = main._person_colours(person)
	var beside := {"in_car": me.in_car, "driver": driven.driver_id, "people": _put_out.size(), "at_wheel": at_wheel, "on_road": on_road}
	if person:
		beside["from_car"] = ((person.global_position - driven.global_position) * Vector3(1, 0, 1)).length()
		beside["limp"] = person.limp
	_check("E on a car the game is driving takes it, and its driver lands on the road beside it: the same person, down and limp",
		me.in_car and driven.driver_id == 1 and person != null and on_road.size() == 3 and ["shirt", "skin", "hair"].all(func(r): return on_road[r] == at_wheel.get(r))
		and beside["from_car"] < 3.5 and beside["limp"], beside)
	await _shot("play_driver_put_out")
	await _wait(5.5)
	var ran_off: float = person.global_position.distance_to(driven.global_position) if is_instance_valid(person) else -1.0
	_check("the driver gets up and runs from the car", is_instance_valid(person) and not person.limp and person.knocked <= 0.0 and not person.dead and ran_off > 6.0, ran_off)
	await _shot("play_driver_ran")
	_key_tap(KEY_E)
	await _wait(0.6)
	# The rule switched off: the driver just vanishes, as before.
	Rules.set_value("base:drivers_put_out", 0)
	var second: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), main.ground(Vector3(40, 0.5, 48))), "transient": true})
	second.autopilot = true
	await _wait(1.0)
	door = second.global_position + second.global_basis.x * 2.3
	_place(Vector3(door.x, 0.1, door.z), 0.0)
	await _wait(0.5)
	_key_tap(KEY_E)
	await _wait(0.6)
	_check("with the rule \"Drivers put out\" off, taking a driven car puts nobody on the road", me.in_car and second.driver_id == 1 and _put_out.size() == 1, [me.in_car, second.driver_id, _put_out.size()])
	Rules.set_value("base:drivers_put_out", 1)
	var at_car := func() -> Array: return mv._marks_now(1).filter(func(m): return m["pos"].distance_to(second.global_position) < 0.5)
	var marked_inside: int = at_car.call().size()
	_key_tap(KEY_E)
	await _wait(0.6)
	var marked_out: Array = at_car.call()
	_check("the car you last drove is marked on the map once you are out of it",
		marked_inside == 0 and not me.in_car and marked_out.size() == 1 and marked_out[0]["edge"] and marked_out[0]["shape"] == "square" and mv.last_car == second, [marked_inside, marked_out.size(), mv.last_car == second])
	# A car of your own (one the game keeps): leave it and go far off. Its block is put away and the car with it,
	# but it stays marked where it stood, on the corner map's rim; come back and it is the same mark on the car again.
	var own_at: Vector3 = main.ground(Vector3(me.position.x + 4.0, 0.5, me.position.z))
	var own_car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), own_at)})
	await _wait(1.0)
	door = own_car.global_position + own_car.global_basis.x * 2.3
	_place(Vector3(door.x, 0.1, door.z), 0.0)
	await _wait(0.5)
	_key_tap(KEY_E)
	await _wait(0.6)
	var took_own: bool = me.in_car and mv._marks_now(1).filter(func(m): return m["shape"] == "square").is_empty()
	_key_tap(KEY_E)
	await _wait(0.6)
	var parked_at: Vector3 = own_car.global_position
	var squares := func() -> Array: return mv._marks_now(1).filter(func(m): return m["shape"] == "square" and m["pos"].distance_to(parked_at) < 1.0)
	var near_mark: int = squares.call().size()
	_place(Vector3(parked_at.x + 70.0, 0.1, parked_at.z + 190.0), 0.0)      # far enough that it is off the corner map and its block is put away
	await _wait(2.5)
	var put_away: bool = not is_instance_valid(own_car)
	var far_mark: int = squares.call().size()
	await _shot("play_last_car")
	_place(Vector3(parked_at.x + 3.0, 0.1, parked_at.z + 3.0), 0.0)
	await _wait(2.5)
	var car_back: bool = is_instance_valid(mv.last_car) and mv.last_car.is_inside_tree() and mv.last_car.global_position.distance_to(parked_at) < 3.0
	_check("a car of your own stays marked when you go far off and it is put away with its block (on the corner map's rim), and is the same mark on the car when you come back",
		took_own and near_mark == 1 and put_away and far_mark == 1 and car_back and squares.call().size() == 1, [took_own, near_mark, put_away, far_mark, car_back, squares.call().size()])

	# Climbing, with the real keys: Space at a low barrier vaults it, Space at a dumpster climbs onto it,
	# and Space with nothing ahead is still a jump.
	var course_z := 36.0
	_place(Vector3(-6, 0.1, course_z - 0.5), 0.0)
	var vault_wall: Node3D = main.spawn_entity({"id": "base:barrier", "xform": Transform3D(Basis(), main.ground(Vector3(-6, 0.5, course_z - 1.4)))})
	var climb_box: Node3D = main.spawn_entity({"id": "base:dumpster", "xform": Transform3D(Basis(), main.ground(Vector3(-6, 0.75, course_z - 4.4)))})
	await _wait(1.2)
	var climbs_before: int = me.climbs
	var wall_far_side: float = vault_wall.global_position.z - 0.25
	var seen_ahead: Dictionary = me.find_ledge()
	_key_tap(KEY_SPACE)
	await _wait(0.2)
	var vault_stance: String = me.stance
	var vault_pose: String = me.figure.pose
	await _shot("play_vault")
	var vault_t := 0.0
	while vault_t < 2.0 and me.stance != "":
		await get_tree().physics_frame
		vault_t += 1.0 / 60.0
	await _wait(0.6)
	var vaulted: bool = me.climbs == climbs_before + 1 and me.position.z < wall_far_side - 0.3 and me.is_on_floor()
	var vault_note := "barrier: found %s, stance '%s', pose '%s', now %.2f m beyond its far side, on the ground %s" % [seen_ahead.get("vault", "nothing"), vault_stance, vault_pose, wall_far_side - me.position.z, me.is_on_floor()]
	# On to the dumpster.
	var box_face: float = climb_box.global_position.z + 0.6
	var box_top: float = climb_box.global_position.y + 0.7
	_place(Vector3(-6, 0.1, box_face + 0.65), 0.0)
	await _wait(0.4)
	_key_tap(KEY_SPACE)
	await _wait(0.4)
	var climb_stance: String = me.stance
	var climb_pose: String = me.figure.pose
	await _shot("play_climb")
	vault_t = 0.0
	while vault_t < 3.0 and me.stance != "":
		await get_tree().physics_frame
		vault_t += 1.0 / 60.0
	await _wait(0.5)
	var climbed_up: bool = me.climbs == climbs_before + 2 and absf(me.position.y - box_top) < 0.15 and me.is_on_floor()
	var climb_note := "dumpster: stance '%s', pose '%s', now %.2f m above its top, on it %s" % [climb_stance, climb_pose, me.position.y - box_top, me.is_on_floor()]
	await _shot("play_climbed")
	# A plain jump, off the top of it: up, and no climb.
	var jump_from: float = me.position.y
	_key_tap(KEY_SPACE)
	var jump_top := 0.0
	vault_t = 0.0
	while vault_t < 0.7:
		await get_tree().physics_frame
		vault_t += 1.0 / 60.0
		jump_top = maxf(jump_top, me.position.y - jump_from)
	_check("Space at a low barrier vaults it, at a dumpster climbs onto it, and with nothing ahead is still a jump",
		vaulted and vault_stance == "vault" and vault_pose == "vault" and climbed_up and climb_stance == "climb" and climb_pose == "climb" and jump_top > 0.8 and me.climbs == climbs_before + 2,
		[vault_note, climb_note, "jump: %.2f m up, climbs %d" % [jump_top, me.climbs - climbs_before]])
	vault_wall.queue_free()
	climb_box.queue_free()

	# Crouching, a hard fall and stamina, with the real keys. A short run takes some stamina
	# and its bar shows. C crouches with the pistol still up and the camera lower, W creeps,
	# C again stands. Then lifted 8 m and let go: the fall shows, the landing staggers and
	# the host takes health for it.
	var puff_conf: Dictionary = Movement.conf()["stamina"]
	var puff_store: float = float(puff_conf["sprint"])
	puff_conf["sprint"] = 1.5
	_place(Vector3(-6, 0.1, course_z), 0.0)
	main.combat.heal(1)
	await _wait(0.6)
	_key_tap(KEY_2)
	await _wait(0.4)
	await _hold([KEY_SHIFT, KEY_W], 0.6)
	var puff_left: float = me.stamina
	_place(Vector3(-6, 0.1, course_z), 0.0)
	await _wait(0.3)
	var duck_eye_up: float = me.pivot.position.y
	_key_tap(KEY_C)
	await _wait(0.6)
	var duck_stance: String = me.stance
	var duck_tall: float = me.col.shape.height
	var duck_eye: float = me.pivot.position.y
	var duck_legs: String = me.figure.under
	var duck_arms: String = me.figure.pose
	var duck_from: Vector3 = me.global_position
	await _hold([KEY_W], 1.0)
	var duck_crept: float = me.global_position.distance_to(duck_from)
	var puff_bar: float = main.stamina_view.shown
	await _wait(0.2)
	await _shot("play_crouch")
	_key_tap(KEY_C)
	await _wait(0.5)
	var duck_after: String = me.stance
	var plunge_health: float = main.combat.health_of(1)
	var plunge_landings: int = me.landings
	me.global_position.y += 8.0
	me.velocity = Vector3.ZERO
	await _wait(0.95)
	var plunge_stance: String = me.stance
	var plunge_pose: String = me.figure.pose
	await _shot("play_fall")
	var plunge_t := 0.0
	while plunge_t < 3.0 and me.stance != "land":
		await get_tree().physics_frame
		plunge_t += 1.0 / 60.0
	var plunge_landed: String = me.stance
	await _wait(0.12)
	await _shot("play_land")
	await _wait(1.2)
	var plunge_lost: float = plunge_health - main.combat.health_of(1)
	puff_conf["sprint"] = puff_store
	main.combat.heal(1)
	_key_tap(KEY_1)
	await _wait(0.3)
	_check("a short run spends stamina and its bar shows; C crouches (lower camera, legs folded under the aiming arms), W creeps, C stands; a fall of 8 m shows, staggers and costs health",
		puff_left < 0.75 and puff_bar < 0.999 and duck_stance == "crouch" and duck_tall < 1.3 and duck_eye < duck_eye_up - 0.4 and duck_legs == "crouch" and duck_arms != "" and duck_arms != "crouch"
			and duck_crept > 1.5 and duck_crept < 2.3 and duck_after == "" and plunge_stance == "fall" and plunge_pose == "fall" and plunge_landed == "land" and me.landings == plunge_landings + 1
			and plunge_lost > 15.0 and plunge_lost < 30.0 and me.stance == "",
		["after a 0.6 s run stamina %.2f, the bar shows %.2f" % [puff_left, puff_bar], "crouched: stance '%s', %.2f m tall, camera %.2f m up (was %.2f), legs '%s' under arms '%s', crept %.2f m in a second, then '%s'" % [
			duck_stance, duck_tall, duck_eye, duck_eye_up, duck_legs, duck_arms, duck_crept, duck_after],
			"fall: stance '%s', pose '%s', then '%s', health lost %.1f" % [plunge_stance, plunge_pose, plunge_landed, plunge_lost]])

	await _fists(course_z)

	# The things to hit with, by the real keys and mouse: 5 is the bat (it is in the hand and
	# swings with the arm; a click hurts the one ahead); 6 is the knife (one click in the back
	# of someone who does not know, and they are dead).
	_place(Vector3(-6, 0.1, course_z), 0.0)
	var club_at: Vector3 = main.ground(Vector3(-6, 0.9, course_z - 1.7))
	var club_one: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), club_at), "path": [club_at], "transient": true, "fighter": false})
	await _wait(0.6)
	club_one.freeze = true
	_key_tap(KEY_5)
	await _wait(0.5)
	var club_weapon: String = me.weapon
	var club_held: bool = me.figure.held != null and me.figure.held_follows
	var club_rest: String = me.figure.pose
	var club_health: float = club_one.health
	await _aim_at(club_one.global_position + Vector3.UP * 0.3)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	for club_f in 4:
		await get_tree().physics_frame
	var club_pose: String = me.figure.pose
	await _shot("play_bat")
	await _wait(0.8)
	var club_lost: float = club_health - club_one.health
	club_one.queue_free()
	var blade_one: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), club_at), "path": [club_at], "transient": true, "fighter": false})
	await _wait(0.6)
	blade_one.freeze = true
	blade_one.rotation.y = PI          # (their back to us)
	_key_tap(KEY_6)
	await _wait(0.5)
	var blade_weapon: String = me.weapon
	var blade_rest: String = me.figure.pose
	await _aim_at(blade_one.global_position + Vector3.UP * 0.3)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	for blade_f in 4:
		await get_tree().physics_frame
	var blade_strike: String = me.last_strike
	await _shot("play_knife")
	await _wait(0.5)
	var blade_dead: bool = blade_one.dead
	_check("5 takes out the bat, held so that it swings with the arm, and a click hurts the one ahead; 6 is the knife, and one click in the back of someone who does not know kills them",
		club_weapon == "base:bat" and club_held and club_rest == "bat" and club_pose == "bat_swing" and club_lost > 15.0 and blade_weapon == "base:knife" and blade_rest == "knife" and blade_strike == "knife_stab" and blade_dead,
		["bat: weapon '%s', follows the arm %s, pose '%s' then '%s', the blow cost them %.1f" % [club_weapon, club_held, club_rest, club_pose, club_lost],
			"knife: weapon '%s', pose '%s', the blow was '%s', dead %s" % [blade_weapon, blade_rest, blade_strike, blade_dead]])
	blade_one.queue_free()
	_key_tap(KEY_1)
	await _wait(0.3)

	# Swimming, with the real keys, in the map's own sea: in with a splash, W swims, C dives
	# (the view goes the colour of the water and the breath bar shows), Space comes up.
	var sea_level: float = main.city.water_level
	var sea_at := Vector3.ZERO
	var sea_way := Vector3.ZERO
	for sea_ring in range(1, 400):
		for sea_turn in 8:
			var sea_d := Vector3(sin(sea_turn * PI / 4.0), 0.0, cos(sea_turn * PI / 4.0))
			if sea_way == Vector3.ZERO and main.city.height(sea_d.x * sea_ring * 4.0, sea_d.z * sea_ring * 4.0) < sea_level - 4.0:
				sea_at = sea_d * sea_ring * 4.0
				sea_way = sea_d
		if sea_way != Vector3.ZERO:
			break
	var swims_before: int = me.swims
	var went_under_before: int = main.water_view.stats["went_under"]
	me.rotation.y = atan2(-sea_way.x, -sea_way.z)          # facing out to sea
	me.pitch = -0.2
	me.pivot.rotation.x = -0.2
	var sea_hold := 0.0
	while sea_hold < 8.0 and (sea_hold < 0.5 or not main.city.ground_ready(sea_at)):
		me.global_position = Vector3(sea_at.x, sea_level + 1.2, sea_at.z)
		me.velocity = Vector3.ZERO
		main.city.refresh()
		await get_tree().physics_frame
		sea_hold += 1.0 / 60.0
	await _wait(3.0)
	var afloat_stance: String = me.stance
	var afloat_depth: float = me.water_depth()
	var afloat_from: Vector3 = me.global_position
	# (The arms pull in turn, so twice a stroke they pass each other: the widest gap seen is what counts.)
	var arm_r := 0.0
	var arm_l := 0.0
	var sea_stroke_t := 0.0
	while sea_stroke_t < 1.6:
		_key(KEY_W, true)
		await get_tree().physics_frame
		sea_stroke_t += 1.0 / 60.0
		var sea_r: float = me.figure.parts["upper_arm_r"].rotation.x if me.figure.parts.has("upper_arm_r") else 0.0
		var sea_l: float = me.figure.parts["upper_arm_l"].rotation.x if me.figure.parts.has("upper_arm_l") else 0.0
		if absf(sea_r - sea_l) > absf(arm_r - arm_l):
			arm_r = sea_r
			arm_l = sea_l
	var stroke_pose: String = me.figure.pose
	_key(KEY_W, true)
	await _shot("play_swim")
	await _hold([KEY_W], 1.0)
	var swam: float = Vector2(me.global_position.x - afloat_from.x, me.global_position.z - afloat_from.z).length()
	var lying_now: float = -me.body_mesh.rotation.x
	await _hold([KEY_C], 2.0)
	_key(KEY_C, true)
	await _wait(0.1)
	var dive_stance: String = me.stance
	var dive_depth: float = me.water_depth()
	var dive_view: bool = main.water_view.under
	var dive_wash: bool = main.water_view._wash.visible
	var dive_bar: float = main.water_view.breath
	await _shot("play_dive")
	_key(KEY_C, false)
	await _hold([KEY_SPACE], 3.0)
	await _wait(0.5)
	_check("in the sea: in with a splash and afloat, W swims with the arms pulling in turn, C dives and the view goes under, Space comes back up",
		afloat_stance == "swim" and absf(afloat_depth - float(Movement.conf()["swim"]["float"])) < 0.1 and me.swims == swims_before + 1 and stroke_pose == "swim" and swam > 4.0
			and absf(arm_r - arm_l) > 0.3 and absf(lying_now - float(Movement.conf()["swim"]["tilt"])) < 0.05
			and dive_stance == "dive" and dive_depth > 3.0 and dive_view and dive_wash and dive_bar < 0.99 and main.water_view.stats["went_under"] > went_under_before
			and me.stance == "swim" and not main.water_view.under,
		["afloat: stance '%s', feet %.2f m under" % [afloat_stance, afloat_depth], "swam %.1f m in 2.6 s, pose '%s', arms furthest apart at %.2f and %.2f, lying %.2f rad" % [swam, stroke_pose, arm_r, arm_l, lying_now],
			"dived: stance '%s', %.1f m down, view under %s, wash %s, breath bar %.2f" % [dive_stance, dive_depth, dive_view, dive_wash, dive_bar], "up again: stance '%s', view under %s" % [me.stance, main.water_view.under]])

	print("PLAYTEST: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


# --- hands ---

## Fighting by hand. A part of its own so that it can be run alone:
##     -- --host --playtest --only=fists
func _fists(course_z: float) -> void:
	# Fighting by hand, with the real mouse: fists out, the right button puts the guard up and
	# turns to the one standing ahead and to one side; three clicks are two punches and a kick
	# that floors them; a click at them lying there is a stamp.
	_place(Vector3(-6, 0.1, course_z), 0.0)
	main.combat.heal(1)
	_key_tap(KEY_1)
	var spar_at: Vector3 = main.ground(Vector3(-6 + 0.9, 0.9, course_z - 1.7))
	var spar: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spar_at), "path": [spar_at], "transient": true, "fighter": false})
	await _wait(0.6)
	spar.freeze = true
	spar.health = 1000.0
	_mouse_button(MOUSE_BUTTON_RIGHT, true)
	await _wait(0.7)
	var spar_stance: String = me.stance
	var spar_pose: String = me.figure.pose
	var spar_locked: bool = me.locked == spar
	var spar_to: Vector3 = spar.global_position - me.global_position
	spar_to.y = 0.0
	var spar_off: float = rad_to_deg((-me.global_basis.z).angle_to(spar_to))
	var spar_mark: bool = is_instance_valid(me._lock_mark)
	await _shot("play_guard")
	var spar_blows: Array = []
	var spar_down: Array = []
	var spar_when: Array = []
	var spar_began := Time.get_ticks_msec()
	for spar_i in 3:
		_mouse_button(MOUSE_BUTTON_LEFT, true)
		await get_tree().physics_frame
		await get_tree().physics_frame
		_mouse_button(MOUSE_BUTTON_LEFT, false)
		await _wait(0.1)
		spar_blows.append(me.last_strike)
		spar_when.append("%s at %d ms (may strike again from %d ms)" % [main.combat.last_move.get(1, "?"), Time.get_ticks_msec() - spar_began, int(float(main.combat._next_shot.get(1, 0.0)) * 1000.0) - spar_began])      # when a run fails: which step of the combination, and how long after the first click
		if spar_i == 2:
			await _shot("play_kick")
		await _wait(0.45)
		spar_down.append(spar.knocked > 0.0)
	await _wait(0.5)
	_mouse_button(MOUSE_BUTTON_LEFT, true)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_mouse_button(MOUSE_BUTTON_LEFT, false)
	await _wait(0.1)
	spar_blows.append(me.last_strike)
	var spar_health: float = spar.health
	_mouse_button(MOUSE_BUTTON_RIGHT, false)
	await _wait(0.4)
	_check("fists out, the right button puts the guard up at the one ahead; three clicks are two punches and a kick that floors them; a click at them down is a stamp",
		spar_stance == "block" and spar_pose == "block" and spar_locked and spar_off < 4.0 and spar_mark and spar_blows == ["punch", "punch", "kick", "stomp"] and spar_down == [false, false, true]
			and spar_health < 1000.0 - 40.0 and me.stance == "" and me.locked == null and not is_instance_valid(me._lock_mark),
		["guard: stance '%s', pose '%s', facing the one ahead %s (%.1f degrees off), marked %s" % [spar_stance, spar_pose, spar_locked, spar_off, spar_mark], "moves: %s" % str(spar_when),
			"blows: %s, down after each of the first three: %s, their health %.1f of 1000" % [spar_blows, spar_down, spar_health], "let go: stance '%s'" % me.stance])
	spar.queue_free()


func _key(code: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.keycode = code
	e.pressed = down
	Input.parse_input_event(e)


## Combat (true) or free hands (false), by the real key, K as shipped (item 178).
func _hands(on: bool) -> void:
	if me.armed() != on:
		_key_tap(KEY_K)
		await _wait(0.3)


func _key_tap(code: Key) -> void:
	_key(code, true)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_key(code, false)


func _hold(codes: Array, seconds: float) -> void:
	# Pressed again every frame: the engine lets go of all keys if the window loses focus.
	var t := 0.0
	while t < seconds:
		for c in codes:
			_key(c, true)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	for c in codes:
		_key(c, false)
	await get_tree().physics_frame
	await get_tree().physics_frame


func _mouse_move(by: Vector2, at: Vector2 = Vector2(640, 360)) -> void:
	var e := InputEventMouseMotion.new()
	e.relative = by
	e.screen_relative = by
	e.position = at
	e.global_position = at
	Input.parse_input_event(e)


func _mouse_button(button: MouseButton, down: bool, at: Vector2 = Vector2(640, 360)) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = button
	e.pressed = down
	e.position = at
	e.global_position = at
	Input.parse_input_event(e)


## Turn the view, with mouse movements only, until the crosshair is on a point.
func _aim_at(target: Vector3) -> void:
	for i in 8:
		var cam: Camera3D = me.cam
		var want := (target - cam.global_position).normalized()
		var have := -cam.global_basis.z
		var yaw := wrapf(atan2(-want.x, -want.z) - atan2(-have.x, -have.z), -PI, PI)
		var pitch := asin(want.y) - asin(have.y)
		_mouse_move(Vector2(-yaw / me.LOOK, -pitch / me.LOOK))
		await get_tree().physics_frame
		await get_tree().physics_frame


func _place(at: Vector3, yaw: float) -> void:
	me.position = main.ground(at)
	me.velocity = Vector3.ZERO
	me.rotation.y = yaw
	me.pitch = -0.2
	me.pivot.rotation.x = -0.2
	main.city.refresh()


func _check(label: String, ok: bool, detail = null) -> void:
	if not ok:
		failed += 1
	print("PLAY %s: %s%s" % ["ok" if ok else "FAIL", label, "" if detail == null else "  [%s]" % str(detail)])


## How much of the picture (its middle, clear of the HUD) is made of square dots
## `lines` to the screen height: 1.0 means every dot is one flat colour.
func _dots(image: Image, lines: float) -> float:
	var s := maxf(1.0, roundf(image.get_height() / lines))
	var same := 0
	var total := 0
	for cy in range(int(image.get_height() / s * 0.25), int(image.get_height() / s * 0.6)):
		for cx in range(int(image.get_width() / s * 0.2), int(image.get_width() / s * 0.8)):
			total += 1
			if image.get_pixel(int(cx * s + s * 0.25), int(cy * s + s * 0.25)) == image.get_pixel(int(cx * s + s * 0.75), int(cy * s + s * 0.75)):
				same += 1
	return float(same) / maxf(1.0, total)


## How much of the sky (the top fifth of the picture, clear of the corner map) is a dot
## pattern: the share of dots there that differ from both the dot to the left and the dot
## to the right while those two are the same.
func _speckle(image: Image, lines: float) -> float:
	var s := maxf(1.0, roundf(image.get_height() / lines))
	var odd := 0
	var total := 0
	for cy in range(int(image.get_height() / s * 0.04), int(image.get_height() / s * 0.2)):
		for cx in range(int(image.get_width() / s * 0.15) + 1, int(image.get_width() / s * 0.8) - 1):
			var here := image.get_pixel(int(cx * s + s * 0.5), int(cy * s + s * 0.5))
			var left := image.get_pixel(int((cx - 1) * s + s * 0.5), int(cy * s + s * 0.5))
			var right := image.get_pixel(int((cx + 1) * s + s * 0.5), int(cy * s + s * 0.5))
			total += 1
			if left == right and here != left:
				odd += 1
	return float(odd) / maxf(1.0, total)


## How many different colours the middle of the picture uses.
func _colours(image: Image) -> int:
	var seen := {}
	for y in range(int(image.get_height() * 0.25), int(image.get_height() * 0.6), 2):
		for x in range(int(image.get_width() * 0.2), int(image.get_width() * 0.8), 2):
			seen[image.get_pixel(x, y).to_rgba32()] = true
	return seen.size()


## How red a band across the picture is (red above the mean of green and blue), from
## `top` to `bottom` as shares of its height.
func _redness(picture: Image, top: float, bottom: float) -> float:
	var sum := 0.0
	var n := 0
	var y0 := int(top * picture.get_height())
	var y1 := maxi(y0 + 1, int(bottom * picture.get_height()))
	for y in range(y0, y1, 2):
		for x in range(0, picture.get_width(), 8):
			var c := picture.get_pixel(x, y)
			sum += c.r - (c.g + c.b) * 0.5
			n += 1
	return sum / maxf(1.0, n)


func _shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(shot_dir.path_join(file + ".png"))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## The city pushes back: kill someone in front of a bystander, be wanted for it, and be
## shot at by the officers who come. On its own (a minute):
##     -- --host --playtest --only=police
func _police() -> void:
	var combat: Node = main.combat
	Rules.set_value("base:police", 1)
	var cops: Node = Hooks.get_node("base_police")
	_place(Vector3(12, 0.1, 35), 0.0)
	var mark_at: Vector3 = main.ground(Vector3(12, 1.0, 28))
	var watcher_at: Vector3 = main.ground(Vector3(19, 1.0, 27))
	var mark: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), mark_at), "path": [mark_at], "transient": true})
	var watcher: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), watcher_at), "path": [watcher_at], "transient": true})
	await _wait(1.0)
	_key_tap(KEY_2)
	await _wait(0.3)
	for i in 10:                   # a shot that lands on a limb counts for less, so allow a few more
		if mark.dead:
			break
		await _aim_at(mark.position)
		_mouse_button(MOUSE_BUTTON_LEFT, true)
		await get_tree().physics_frame
		_mouse_button(MOUSE_BUTTON_LEFT, false)
		await _wait(0.35)
	await _wait(0.5)
	_check("a bystander runs from the gunfire", watcher.scared > 0.0 and watcher.position.distance_to(watcher_at) > 2.0, watcher.position.distance_to(watcher_at))
	_check("killing someone makes you wanted enough to be shot at", cops.may_shoot(1), cops.heat)
	var health_before: float = combat.health_of(1)
	var waited := 0.0
	while cops.stats["shots"] < 1 and waited < 30.0:
		await _wait(0.25)
		waited += 0.25
	_check("a patrol car arrives and opens fire", cops.stats["shots"] >= 1, [waited, cops.stats])
	await _shot("play_police_fire")
	waited = 0.0
	while combat.health_of(1) >= health_before and not me.dead and waited < 15.0:
		await _wait(0.25)
		waited += 0.25
	var crew_now: Array = []          # what each officer is doing, for when this fails
	for u in cops.units:
		for o in u["crew"]:
			if is_instance_valid(o):
				crew_now.append("%s %.0f m off, drawn '%s', holding fire %s, fired %d, angry %.0f, knocked %.1f" % [o.def_id, o.global_position.distance_to(me.global_position), o.drawn, o.hold_fire, o.shots, o.angry, o.knocked])
	_check("and its shots hurt", combat.health_of(1) < health_before or me.dead, [combat.health_of(1), cops.stats, crew_now])

