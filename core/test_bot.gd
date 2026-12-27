extends Node
## A scripted second player used by tools/test.ps1 (start a client with --bot).
## It does what a real player's mouse and keyboard would do, by sending the same
## requests to the host: grab, freeze, spawn, drive, delete.
## It finds things by what they are and where they are, never by name, because
## names depend on the order the city's blocks happened to load in.

var main: Node
var _crashes: Array = []          # every crash heard on this machine ("vehicle_crash_heard")


func run(m: Node) -> void:
	main = m
	Hooks.on("vehicle_crash_heard", func(info): _crashes.append(info))
	Hooks.on("hurt_felt", _on_hurt_felt)
	Hooks.on("hit_seen", func(info): _hits.append(info))
	_watch_own_hand()
	_watch_car_marks()
	_watch_car_fire()
	_watch_window()
	_watch_own_death()
	_watch_wounds()
	var me := multiplayer.get_unique_id()
	# The host's script says when it has seen this copy come ("test_met", core/main.gd _autotest). A host that
	# stood still as it joined, 9 s on a busy machine, has not, and hears nothing yet: every step below
	# then failed for that alone. (--bot-break=hurry: not waited for.)
	var began := Time.get_ticks_msec()
	while not Net.shared.has("test_met") and Time.get_ticks_msec() - began < 240000 and not OS.get_cmdline_user_args().has("--bot-break=hurry"):
		await get_tree().physics_frame
	print("BOT the host had seen it come %.1f s after it began (%s)" % [(Time.get_ticks_msec() - began) / 1000.0, "yes" if Net.shared.has("test_met") else "NO"])
	await _wait(2.0)           # let everything the host already has arrive first

	# Pick up a traffic cone, carry it into the air, freeze it there.
	var cone: Node = main.find_entity("base:cone", main.ground(Vector3(3, 0.35, 2)), 1.0)
	if cone:
		var up: Vector3 = main.ground(Vector3(3, 3, 4))
		cone.pick_up()
		var here_at_once: bool = cone.carried_here
		await _each_frame(1.5, func(): cone.carry(up))
		var got_there: float = cone.position.distance_to(up)
		cone.let_go(true)
		# (While waiting: a stance, for the host to see. The climb itself is tested by tools/onfoot.gd.)
		var own_body: Node = main.local_player()
		var stance_times: Array = [Time.get_ticks_msec()]      # (for reading a failure: when each was set here)
		if own_body != null:
			own_body.stance = "climb"
		await _wait(0.35)
		stance_times.append(Time.get_ticks_msec())
		if own_body != null:
			own_body.stance = ""
		# (The guard, put up the way the right mouse button does it, so the stance is the
		# player's own code's doing. It may turn the body to face someone: that is put back.
		# The guard itself is tested by tools/fight.gd.)
		await _wait(0.15)
		var faced_before: float = own_body.rotation.y if own_body != null else 0.0
		stance_times.append(Time.get_ticks_msec())
		if own_body != null:
			own_body.guard(true)
		await _wait(0.35)
		print("BOT stances set here at (ms since this copy started): climb %d, none %d, guard %d; frames a second here %d" % [stance_times[0], stance_times[1], stance_times[2], Engine.get_frames_per_second()])
		if own_body != null:
			own_body.guard(false)
			own_body.rotation.y = faced_before
		# (And a swimmer's stance, on dry land, with a claim to be drowning that the host must
		# refuse. Swimming itself is tested by tools/swim.gd.)
		await _wait(0.15)
		if own_body != null:
			own_body.stance = "swim"
			main.combat.request_drown.rpc_id(1)
		await _wait(0.7)
		if own_body != null:
			own_body.stance = ""
		_crouch_and_fall(own_body)       # (not waited for: it goes on while the crate below is thrown, and the body stands idle)
		if cone.carried_here:                  # (a host that is standing still has not answered yet: its word is waited for, then judged as ever)
			var silent := Time.get_ticks_msec()
			while cone.carried_here and Time.get_ticks_msec() - silent < 8000:
				await get_tree().physics_frame
			await _wait(0.5)
		var c: Dictionary = cone.carry_stats
		var carry_fine: bool = here_at_once and not cone.carried_here and int(c["steps"]) > 60 and got_there < 0.1 			and int(c["host_knew_better"]) == 0 and int(c["refused"]) == 0 and cone.position.distance_to(up) < 0.15
		print("CHECK ", "ok" if carry_fine else "FAIL", ": a guest moves the thing it carries on its own machine and ends where the host has it (moved here at once ",
			here_at_once, ", ", c["steps"], " steps, ", snappedf(got_there, 0.001), " m from where it was wanted, host's copy never further than ", snappedf(float(c["worst"]), 0.001),
			" m from where ours had been, host knew better ", c["host_knew_better"], " times, gave it up ", c["refused"], " times, handed back ", c["handed_back_after"], " ms after letting go, now ",
			snappedf(cone.position.distance_to(up), 0.001), " m off)")
	print("BOT cone: ", cone != null)

	# (The body stands idle here while _crouch_and_fall, above, has it crouch and fall.)
	var stood: Vector3 = main.local_player().global_position if main.local_player() != null else main.ground(Vector3.ZERO)
	await _wait(1.8)

	# Spawn something that only exists because of the example mod.
	main.rpc_id(1, "request_spawn", "example:beach_ball", Transform3D(Basis(), main.ground(Vector3(-9, 1.3, 16))))

	# Take a car the game is driving, standing at its driver's door as a player would: the
	# driver must land on the road here as on the host, the same person, and get up and run.
	_watch_radio_clock()               # (not waited for: until the radio is judged, below)
	var driven: Node3D = null
	var put_out := {}                  # what was seen of it, judged at the end (the driver needs a few seconds to get up and run)
	var looked := 0.0
	while driven == null and looked < 8.0:
		var maybe: Node3D = main.find_entity("base:sedan", main.ground(Vector3(46, 0.3, 48)), 3.0)
		if maybe and maybe.autopilot and maybe.driver_seen()["who"] == 0:
			driven = maybe
		else:
			await _wait(0.25)
			looked += 0.25
	if driven:
		var body: Node3D = main.local_player()
		var was_at_wheel: Dictionary = driven.driver_seen()["colors"]
		var people_before: Array = get_tree().get_nodes_in_group("npcs")
		var door: Vector3 = driven.global_position + driven.global_basis.x * 2.3
		body.global_position = main.ground(Vector3(door.x, 1.0, door.z))
		await _wait(0.4)                   # (long enough for the host to have our body there)
		body.pending_vehicle = driven      # as pressing E does: the player's own code gets in when the host says yes
		driven.rpc_id(1, "request_enter")
		var took := 0.0
		while driven.driver_id != me and took < 2.0:
			await get_tree().physics_frame
			took += 1.0 / 60.0
		await _wait(0.5)
		var person: Node3D = null
		for n in get_tree().get_nodes_in_group("npcs"):
			if not people_before.has(n) and (person == null or n.global_position.distance_to(driven.global_position) < person.global_position.distance_to(driven.global_position)):
				person = n
		var wears: Dictionary = main._person_colours(person)
		var lay_limp: bool = person != null and person.limp
		var landed: float = person.global_position.distance_to(driven.global_position) if person else -1.0
		put_out = {"person": person, "car_at": driven.global_position, "took": took, "wears": wears, "wore": was_at_wheel, "limp": lay_limp, "landed": landed,
			"at_wheel": driven.driver_id == me and body.in_car and driven.driver_seen()["who"] == me}
		# Who was that? Asked of the host now, while the driver lies beside the car: the
		# host answers only for somebody within 60 m of the one asking, and by the end of
		# this script the driver has run (a run of the two-copy test had them farther off
		# than that when the question was asked late, and no answer came). Read at the end.
		if person != null and Hooks.has_node("base_people"):
			Hooks.get_node("base_people").ask_about.rpc_id(1, person.get_path())
		body._use()                        # out again, beside the car
		await _wait(0.4)

	# Get in the parked car, drive, brake, get out.
	var car: Node = main.find_entity("base:sedan", main.ground(Vector3(8, 0.3, 4)), 3.0)
	if car:
		# Walk up to it first, as a player must: the host refuses a request from more than 20 m
		# off (core/vehicle.gd, _may_board). Out of the first car the bot stands about 57 m away.
		var me_body: Node3D = main.local_player()
		var side: Vector3 = car.global_position + car.global_basis.x * 2.3
		me_body.global_position = main.ground(Vector3(side.x, 1.0, side.z))
		await _wait(0.4)                   # (long enough for the host to have our body there)
		print("BOT walked up to the parked car: %.1f m from its middle" % me_body.global_position.distance_to(car.global_position))
		me_body.set("pending_vehicle", car)
		car.rpc_id(1, "request_enter")
		var waited := 0.0
		while car.driver_id != me and waited < 2.0:
			await get_tree().physics_frame
			waited += 1.0 / 60.0
		print("BOT in driver's seat: ", car.driver_id == me, ", car at ", car.position, ", own body at ", main.local_player().position)
		# The radio: it came on when we got in; turn it to another station; try to turn someone else's.
		var radio: Node = main.radio
		await _wait(0.4)
		var came_on: String = car.radio
		var other: String = ""
		for id: String in radio.dial:
			if id != came_on:
				other = id
		radio.ask(car, other)
		var at_once: bool = radio.station_of(car) == other
		var not_mine: Node = null
		for v in get_tree().get_nodes_in_group("vehicles"):
			if v != car and v.driver_id == 0 and not v.autopilot and v.radio == "?":
				not_mine = v
		if not_mine:
			radio.request_tune.rpc_id(1, main.get_path_to(not_mine), other)
		await _each_frame(2.0, func(): _wheel(1.0, 0.0, 0.0, 0.0))
		var sounds: Node = main.car_sound
		var going: Dictionary = sounds.voice_of(car)
		await _each_frame(1.5, func(): _wheel(0.0, 0.0, 1.0, 0.0))
		var stopped: Dictionary = sounds.voice_of(car)
		var ps: Dictionary = car.predict_stats
		print("BOT its own car: simulated here %s, %s" % [car.predicting, ps])
		print("CHECK %s: a guest's own car is simulated on the guest's machine and stays with the host's (%d steps here, %d of the host's %d answers matched, %.3f m apart at worst, %d jumps)" % [
			"ok" if car.predicting and ps["steps"] >= 150 and ps["matched"] >= 60 and ps["snaps"] == 0 and ps["worst"] < 0.5 else "FAIL", ps["steps"], ps["matched"], ps["replies"], ps["worst"], ps["snaps"]])
		# A station's files are read on another thread the first time anything asks for it, and
		# it is silent until they are in: give that a moment (asking is what starts it).
		var radio_wait := Time.get_ticks_msec()
		while not radio.ready_to_play(other) and Time.get_ticks_msec() - radio_wait < 4000:
			await get_tree().process_frame
		var on: Dictionary = radio.what_is_on(other)
		_radio_judged = true
		var radio_fine: bool = radio.stations.has(came_on) and other != "" and at_once and car.radio == other and not_mine != null and not_mine.radio == "?" \
			and radio.clock_known() and int(radio.stats["clock_words"]) >= 3 and _clock_looks > 100 and _clock_out < 0.1 and not on.is_empty()
		print("CHECK ", "ok" if radio_fine else "FAIL", ": a guest's car radio came on when it got in (", came_on, "), retuned at once on its own machine and then by the host (", car.radio,
			"), a car it was not driving stayed as it was (", not_mine.radio if not_mine else "none found", "), and its clock keeps with the host's (told ", radio.stats["clock_words"],
			" times, the latest word ", snappedf(float(radio.stats["clock_late_worst"]) * 1000.0, 0.1), " ms late; held against the host's by this machine's own clock, it was never more than ", snappedf(_clock_out * 1000.0, 0.1), " ms out in ", _clock_looks, " looks; on now: track ", on.get("index", -1), " at ", snappedf(float(on.get("at", -1.0)), 0.1), " s)")
		# Steering, with the car standing. Our own driver's steering wheel turns at once, here;
		# the host's word of it follows. A car the host is steering shows its steering here too.
		car.honk(true)                         # the horn, held through the first of this: heard here at once, then the host says so
		var horn_own_word: bool = car.horn_heard() and not car.horn      # (asked now: on a slow frame the host's word can be back within two frames)
		await get_tree().process_frame
		await get_tree().process_frame
		var horn_at_once: bool = horn_own_word and car.horn_heard() and sounds.voice_of(car).get("horn", false)
		await _each_frame(0.7, func(): _wheel(0.0, 1.0, 1.0, 0.0))
		var horn_told: bool = car.horn
		car.honk(false)
		var own: Dictionary = car.wheel_seen()
		await _each_frame(0.5, func(): _wheel(0.0, 1.0, 1.0, 0.0))
		var horn_off: bool = not car.horn and not car.horn_heard() and not sounds.voice_of(car).get("horn", true)
		var told: int = car.steer_seen
		var theirs: Node = null
		for v in get_tree().get_nodes_in_group("vehicles"):
			# (The one turning hardest: a car only just beginning or ending a turn is shown part way there.)
			if v != car and v.autopilot and v.steer_seen != 0 and (theirs == null or absi(v.steer_seen) > absi(theirs.steer_seen)):
				theirs = v
		var their_wheel: Dictionary = theirs.wheel_seen() if theirs else {}
		var road_wheel: float = theirs.front_wheel_heading() if theirs else 0.0
		var steer_fine: bool = own.get("angle", 0.0) > 1.2 and own["top"].x > 0.1 and own["off_hand"] < 0.002 and told == 8 and theirs != null \
			and absf(float(their_wheel["angle"]) - theirs.steer_seen / 8.0 * deg_to_rad(75.0)) < 0.05 and absf(road_wheel) > 0.05 and absf(road_wheel - theirs.steering) < 0.01
		print("CHECK ", "ok" if steer_fine else "FAIL", ": a guest sees steering: its own driver's wheel turned at once with its own steering (", snappedf(rad_to_deg(float(own.get("angle", 0.0))), 0.1),
			" degrees, hands ", snappedf(float(own.get("off_hand", 9.0)), 0.0001), " m off the rim) and the host then said the same (", told, " of 8 steps); a car the host steers (",
			theirs.steer_seen if theirs else "none found", " of 8) shows its driver's wheel at ", snappedf(rad_to_deg(float(their_wheel.get("angle", 0.0))), 0.1), " degrees and its front wheels at ",
			snappedf(rad_to_deg(road_wheel), 0.1), " degrees")
		var their_voice: Dictionary = sounds.voice_of(theirs) if theirs else {}
		var crash: Dictionary = {}
		for c in _crashes:
			if c.vehicle == car:
				crash = {"strength": c.strength, "sound": c.sound}
		var idle: float = sounds.set_of(car).get("idle_rpm", 0.0)
		var sound_fine: bool = going.get("engine", false) and float(going["rpm"]) > idle + 300.0 and float(going["load"]) > 0.8 and float(stopped["rpm"]) < float(going["rpm"]) - 200.0 \
			and horn_at_once and horn_told and horn_off and int(crash.get("sound", -1)) == 1 \
			and theirs != null and their_voice.get("engine", false)
		print("CHECK ", "ok" if sound_fine else "FAIL", ": a guest hears cars: its own engine at ", int(going.get("rpm", 0.0)), " rpm with its foot down and ", int(stopped.get("rpm", 0.0)),
			" stopped (idle ", int(idle), "); its horn here at once (", horn_at_once, "), then from the host (", horn_told, "), and off (", horn_off, "); its car's crash, sent by the host (", crash,
			"); and the engine of a car the host is driving (", their_voice.get("engine", "not heard"), ", ", int(their_voice.get("rpm", 0.0)), " rpm, worked out from how it moves here)")
		await _each_frame(0.6, func(): _wheel(0.0, 0.0, 1.0, 0.0))
		# The handbrake: the guest's own simulation of its car lets the back tyres go at once,
		# and the control goes to the host (tools/handbrake.gd tests what it does to the car).
		await _each_frame(0.5, func(): _wheel(0.0, 0.0, 0.0, 1.0))
		var back: VehicleWheel3D = car._rear[0] if not car._rear.is_empty() else null
		var hand_fine: bool = car.has_handbrake() and car.predicting and car.hand_seen == 1.0 and car._want_hand == 1.0 \
			and back != null and back.wheel_friction_slip < float(back.get_meta("grip", 0.0)) * 0.99
		print("CHECK ", "ok" if hand_fine else "FAIL", ": a guest's handbrake: its own car let the back tyres go at once (", snappedf(back.wheel_friction_slip if back else -1.0, 0.01), " of ",
			snappedf(float(back.get_meta("grip", 0.0)) if back else -1.0, 0.01), " grip, handbrake ", car.hand_seen, ", simulated here ", car.predicting, ")")
		car.rpc_id(1, "request_exit")
		print("BOT drove the car to ", car.position, ", own body at ", main.local_player().position, ", health ", main.combat.health_of(me))

	# Commit a crime: throw a crate through the garage's side window. After the drive, not before it: a
	# patrol car was then on its way while this guest drove, and in one run of three it took the guest out of
	# the car before the handbrake was judged. The host lets the police out when it sees this crate picked up.
	await _wait(0.6)                   # (out of the car, on the host's word)
	if main.local_player() != null:
		main.local_player().global_position = stood
	main.rpc_id(1, "request_spawn", "base:crate", Transform3D(Basis(), main.ground(Vector3(18, 1.7, -8))))
	await _wait(0.4)
	var thrown: Node = main.find_entity("base:crate", main.ground(Vector3(18, 1.7, -8)), 2.0)
	if thrown:
		thrown.pick_up()
		await _each_frame(0.6, func(): thrown.carry(main.ground(Vector3(18, 1.7, -8))))
		await _each_frame(0.8, func(): thrown.carry(main.ground(Vector3(13, 1.7, -8))))
		thrown.let_go(false)
	print("BOT threw a crate: ", thrown != null)

	# Spawn two crates, weld them, lift one: the other must come with it.
	main.rpc_id(1, "request_spawn", "base:crate", Transform3D(Basis(), main.ground(Vector3(20, 0.5, 30))))
	main.rpc_id(1, "request_spawn", "base:crate", Transform3D(Basis(), main.ground(Vector3(21.2, 0.5, 30))))
	await _wait(0.4)
	var one: Node = main.find_entity("base:crate", main.ground(Vector3(20, 0.5, 30)), 0.5)
	var two: Node = main.find_entity("base:crate", main.ground(Vector3(21.2, 0.5, 30)), 0.5)
	if one and two and one != two:
		print("BOT welding ", one.name, " + ", two.name)
		main.rpc_id(1, "request_weld", one.name, two.name)
		one.pick_up()
		await _each_frame(1.5, func(): one.carry(main.ground(Vector3(20, 4, 30))))
		one.let_go(true)

	# Spawn a barrel, then undo it.
	main.rpc_id(1, "request_spawn", "base:barrel", Transform3D(Basis(), main.ground(Vector3(26, 0.5, 30))))
	await _wait(0.3)
	main.rpc_id(1, "request_undo")

	# Delete something.
	var bin: Node = main.find_entity("base:trash_can", main.ground(Vector3(-9.2, 0.4, -1.5)), 1.5)
	if bin:
		main.rpc_id(1, "request_remove", bin.name)
	# Shooting. Stand near the host's parked player, shove a crate with one shot, then hit the host twice.
	# First let the police finish with us: walking off now would lose them, and the host checks for a bust.
	var waited := 0.0
	while not Net.shared.get("heat", {}).has(me) and waited < 3.0:      # (the host's word that we are wanted may still be on its way)
		await _wait(0.2)
		waited += 0.2
	while Net.shared.get("heat", {}).has(me) and waited < 30.0:
		await _wait(0.2)
		waited += 0.2
	print("BOT free of the police after waiting ", waited, " s, at ", Time.get_ticks_msec() / 1000, " s")
	await _wait(0.5)
	var body: Node3D = main.local_player()
	body.global_position = main.ground(Vector3(30, 1, 30))
	main.rpc_id(1, "request_spawn", "base:crate", Transform3D(Basis(), main.ground(Vector3(34, 0.5, 30))))
	# The launcher, into the sky, where its burst hurts nobody: this machine shows its own shell
	# at once, and sees the host's burst when the fuse runs out.
	await _wait(0.4)           # (so the host has seen this body arrive: it fires the shell from where it sees it)
	var sky: Vector3 = body.global_position + Vector3(0.3, 80.0, 0.0)
	main.combat.pull_trigger("base:grenade_launcher", sky)
	_watch_blast(main.combat.shells.size(), body.global_position.y)
	await _wait(1.2)
	var barrel: Node3D = main.find_entity("base:crate", main.ground(Vector3(34, 0.5, 30)), 1.5)
	if barrel:
		main.combat.pull_trigger("base:pistol", barrel.global_position)
		await _wait(0.6)
	var folk: Node = Hooks.get_node_or_null("base_people")
	var asked_of: Variant = put_out.get("person")
	var other: Node3D = main.players.get_node_or_null("1")
	for i in 2:
		main.combat.pull_trigger("base:pistol", other.global_position + Vector3.UP * 1.0)
		await _wait(0.5)
	print("BOT fired: crate ", barrel != null, ", health seen for host ", main.combat.health_of(1), ", at ", Time.get_ticks_msec() / 1000, " s")
	var shot: Dictionary = main.combat.stats
	var shots_fine: bool = int(shot["own_at_once"]) == 4 and int(shot["own_echoes"]) == 4 and int(shot["own_late"]) == 0      # (three with the pistol, and the launcher before them)
	print("CHECK ", "ok" if shots_fine else "FAIL", ": a guest shows its own shots without waiting, and the host's word of each is not shown a second time (",
		shot["own_at_once"], " shown at once, ", shot["own_echoes"], " answered by the host, ", shot["own_late"], " shown late, ", shot["seen"], " shots shown in all)")
	# The car taken from its driver, earlier: by now the driver has had time to get up and run.
	if put_out.is_empty():
		print("CHECK FAIL: a guest takes a car the game is driving (no driven car found at 46, 48)")
	else:
		var person = put_out["person"]
		var got_up: bool = person != null and is_instance_valid(person) and not person.limp
		var ran: float = person.global_position.distance_to(put_out["car_at"]) if person != null and is_instance_valid(person) else -1.0
		var wears: Dictionary = put_out["wears"]
		var same: bool = wears.size() == 3 and ["shirt", "skin", "hair"].all(func(r): return wears[r] == put_out["wore"].get(r))
		var taken_fine: bool = put_out["at_wheel"] and person != null and same and put_out["limp"] and put_out["landed"] < 4.0 and got_up and ran > 6.0
		print("CHECK ", "ok" if taken_fine else "FAIL", ": a guest takes a car the game is driving (at the wheel after ", snappedf(put_out["took"], 0.01), " s, seen there ", put_out["at_wheel"],
			") and sees its driver on the road: wearing ", wears, " where the driver wore ", put_out["wore"], ", limp ", put_out["limp"], " ", snappedf(put_out["landed"], 0.1),
			" m from the car, and later up (", got_up, ") and ", snappedf(ran, 0.1), " m away")
	# The card the host sent back: the name is the one this machine works out for itself
	# from the driver's number, and what this guest did to them is on it as its own doing.
	if folk == null or asked_of == null or not is_instance_valid(asked_of):
		print("CHECK FAIL: a guest asks who somebody is (nobody to ask about)")
	else:
		var card: Dictionary = folk.answers.get(str(asked_of.get_path()), {})
		var own_name: String = folk.name_of(int(asked_of.person))
		var mine: String = str(folk.words["deeds"]["put_out"]).replace("{by}", str(folk.words["you"]))
		var card_fine: bool = own_name.contains(" ") and card.get("name") == own_name and card.get("lines", []).has(mine)
		print("CHECK ", "ok" if card_fine else "FAIL", ": a guest asks the host who somebody is: the driver it threw out is ", card.get("name", "(no answer)"),
			", the name this machine works out from their number (", own_name, "), and the card says what this guest did as its own doing (", card.get("lines", []), ")")
	print("BOT done")


## This guest has just fired the launcher into the sky. `at_once`: how many shells this
## machine had in the air the moment it fired (one: its own, without waiting for the host).
## The host's word of the shot must not make a second, and the host's burst must be seen
## here when the fuse runs out, high up.
func _watch_blast(at_once: int, ground_y: float) -> void:
	var combat: Node = main.combat
	var most := at_once
	var began := Time.get_ticks_msec()
	while int(combat.blasts["seen"]) == 0 and Time.get_ticks_msec() - began < 9000:
		most = maxi(most, combat.shells.size())
		await get_tree().physics_frame
	var took := (Time.get_ticks_msec() - began) / 1000.0
	var up: float = combat.blasts["last"].y - ground_y
	var fuse := float(combat.weapons["base:grenade_launcher"].get("fuse", 5.0))
	await _wait(0.3)
	var ok: bool = at_once == 1 and most == 1 and int(combat.blasts["seen"]) == 1 and absf(took - fuse) < 0.6 and up > 30.0 and combat.shells.is_empty()
	print("CHECK ", "ok" if ok else "FAIL", ": a guest fires the launcher: its own shell is in the air at once (", at_once, "), the host's word of the shot does not make a second (most at one time ", most,
		"), and it sees the host's burst when the fuse runs out (", snappedf(took, 0.01), " s later, ", snappedf(up, 0.1), " m up, ", combat.blasts["seen"], " seen; ", combat.shells.size(), " shells left)")


## Near its end the host's test hurts this guest: a scratch from four metres to one side,
## two hits on the hand (in one tick), perhaps a drop of blood, then a shot through a car
## and a killing blow (in one tick). Each should be felt here, on the guest's own machine.
var _felt: Array = []
var _felt_said := false
var _hits: Array = []          # every hit this machine was shown (see _struck in core/combat.gd)

func _on_hurt_felt(info: Dictionary) -> void:
	var view: Node = main.hurt_view
	var me: Node3D = main.local_player()
	_felt.append({"amount": info.amount, "known": info.known, "quiet": info.quiet, "heard": view.last.get("heard", false), "ms": Time.get_ticks_msec(),
		"away": snappedf(info.from.distance_to(me.global_position), 0.1) if info.known and me != null else -1.0, "flash": view.strength})
	if _felt_said or float(info.amount) < 90.0:
		return
	_felt_said = true              # that was the last of them: the blow that kills
	var loud: Array = _felt.filter(func(f): return not f["quiet"])
	var from_side: Array = _felt.filter(func(f): return f["known"] and is_equal_approx(f["amount"], 1.0) and f["away"] > 2.5 and f["away"] < 5.5)
	# A sound for each, but not two within the gap the settings ask for (the hits on the hand come two ticks after the scratch).
	var gap := int(float(view.conf["sound_gap"]) * 1000.0)
	var sounds_due := 0
	var sounds_right := true
	var last_sound := -100000
	for f in loud:
		var due: bool = f["ms"] - last_sound >= gap
		if due:
			sounds_due += 1
			last_sound = f["ms"]
		sounds_right = sounds_right and f["heard"] == due
	# The same hits, as everyone is shown them: this guest's own body flinches (the sound is the hurt view's),
	# and whoever else was hit is seen to flinch and is heard.
	var own_id := multiplayer.get_unique_id()
	var on_me: Array = _hits.filter(func(h): return h["id"] == own_id)
	var on_others: Array = _hits.filter(func(h): return h["id"] != own_id)
	var told: Dictionary = main.combat.struck
	print("CHECK ", "ok" if on_me.size() >= 2 and on_me.all(func(h): return h["flinched"] and not h["voiced"])
			and not on_others.is_empty() and on_others.any(func(h): return h["flinched"] and h["voiced"]) and int(told["found"]) >= on_me.size() + 1 else "FAIL",
		": a guest sees and hears who is hit: its own body flinched (", on_me.size(), " hits shown, ", on_me.filter(func(h): return h["flinched"]).size(), " flinches, heard here ",
		on_me.filter(func(h): return h["voiced"]).size(), " times: the hurt view has that sound); others hit were shown ", on_others.size(), " times, flinching ",
		on_others.filter(func(h): return h["flinched"]).size(), " and heard ", on_others.filter(func(h): return h["voiced"]).size(), "; of ", told["told"], " hits told of, the body was found for ", told["found"])
	var fine: bool = (from_side.size() == 1 and loud.size() >= 3 and loud.all(func(f): return f["flash"] == 1.0) and sounds_right and sounds_due >= 2
		and _felt.all(func(f): return not f["quiet"] or not f["heard"]) and int(view.stats["sounds"]) == sounds_due
		and main.combat.health_of(multiplayer.get_unique_id()) <= 100.0)
	print("CHECK ", "ok" if fine else "FAIL", ": a guest is told on its own machine when it is hurt: ", _felt.size(), " times (",
		" ".join(_felt.map(func(f): return "%s%s" % [snappedf(f["amount"], 0.1), "q" if f["quiet"] else ("@%s m" % f["away"] if f["known"] else "")])),
		"), the scratch from one side as coming from ", from_side[0]["away"] if not from_side.is_empty() else "?", " m away, ",
		loud.size(), " with a full flash, bleeding (q) a soft pulse with no sound; sounds played ", view.stats["sounds"], " (", sounds_due, " due: never two within ", gap, " ms)")


## Near its end the host's test takes this guest's hand off three times, and it should come
## back three times: after a full heal, after dying, and after being caught by the police.
## What is counted here is the guest's own body on the guest's own machine.
func _watch_own_hand() -> void:
	var gone := 0
	var back := 0
	var had := true
	var first_gone := 0
	while first_gone == 0 or Time.get_ticks_msec() - first_gone < 7000:
		await get_tree().physics_frame
		var body: Node = main.local_player()
		if body == null or body.figure == null:
			continue
		var has: bool = body.figure.parts.has("forearm_r")
		if has != had:
			had = has
			if has:
				back += 1
			else:
				gone += 1
				if first_gone == 0:
					first_gone = Time.get_ticks_msec()
	print("CHECK ", "ok" if gone == 3 and back == 3 and had else "FAIL", ": a guest sees its own hand come back after a heal, a death and an arrest (gone ", gone, " times, back ", back, ", whole at the end ", had, ")")


## Dead, with base:respawn_on_click on: click at once (too soon: the host must not hear it),
## then 1.5 s after the respawn time by this machine's clock. The host times the coming back.
func _watch_own_death() -> void:
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 240000:
		await get_tree().physics_frame
		var body: Node = main.local_player()
		if body == null or not body.dead or not bool(Rules.get_value("base:respawn_on_click", true)):
			continue
		body.ask_back()
		await _wait(float(Rules.get_value("base:respawn_time", 3.0)) + 1.5)
		var still: bool = body.dead
		body.ask_back()
		await _wait(1.5)
		print("CHECK ", "ok" if still and not body.dead else "FAIL", ": a guest that clicked too soon is still lying there (", still, "), and its click after the respawn time brings it back (back ", not body.dead, ")")
		return


## The bot's pistol shots hit the host's player, and the host's hit this guest: each makes a
## wound (a hole in, out or lodged: core/combat.gd, _wound) that every machine is told of
## and keeps on that person's figure, for the art to draw. Item 18 (Iteration 154).
func _watch_wounds() -> void:
	var began := Time.get_ticks_msec()
	while int(main.combat.wounds_seen) == 0 and Time.get_ticks_msec() - began < 150000:
		await _wait(0.25)
	await _wait(1.0)
	var holes := 0
	var kinds: Array = []
	for p in main.players.get_children():
		var fig = p.get("figure")
		if fig != null and is_instance_valid(fig):
			holes += fig.wounds.size()
			for w in fig.wounds:
				if not kinds.has(w["kind"]):
					kinds.append(w["kind"])
	# (Kept as they came: the host heals its player soon after the bot's shots, and a heal
	# clears the holes, so how many are on the figures a second later is only told.)
	print("CHECK ", "ok" if int(main.combat.wounds_seen) >= 1 and main.combat.wounds_kept == main.combat.wounds_seen else "FAIL",
		": a guest is told of the wounds shots make and keeps them on the bodies: told of ", main.combat.wounds_seen, ", kept ", main.combat.wounds_kept,
		"; a second later ", holes, " holes on the players' figures here (", ", ".join(kinds), ")")
	# And drawn here (core/wound_look.gd, the PC's Windows 61): holes, a part opened, a body blown apart.
	var look := preload("res://core/wound_look.gd")
	# (Not "one drawn for each kept": a body already opened or blown apart is told again and has
	# nothing new to draw. It fails on holes on a figure here with none drawn, or one it could not draw.)
	print("CHECK ", "ok" if (look.drawn >= 1 or holes == 0) and look.holes_missed == 0 else "FAIL",
		": the guest draws the wounds it is told of: ", look.drawn, " drawn (", main.combat.wounds_kept, " kept), ", look.holes_missed, " holes it could not draw")


## The host's test shoots out one window of a building near the cars. The guest is sent
## where, and must show that pane broken on its own machine, with the sound of it.
func _watch_window() -> void:
	var began := Time.get_ticks_msec()
	var panes: Node = main.windows
	while panes.broken.is_empty() and Time.get_ticks_msec() - began < 120000:
		await _wait(0.25)
	await _wait(1.0)
	var at: Vector3 = panes.broken[0] if not panes.broken.is_empty() else Vector3.INF
	var me: Node3D = main.local_player()
	print("CHECK ", "ok" if panes.broken.size() == 1 and panes.shown() == 1 and panes.counts["bursts"] == 1 else "FAIL",
		": a guest sees a building's window the host's bullet broke: told of ", panes.broken.size(), ", shows ", panes.shown(), " on its own machine, heard ", panes.counts["bursts"],
		" break (the pane is ", snappedf(at.distance_to(me.global_position), 1.0) if me != null and at != Vector3.INF else -1.0, " m from this guest)")


## The host's test dents a parked car's bonnet, breaks the pane in one of its doors and
## cracks its windscreen, none of which takes a part off. The guest is sent one short
## string for all of it and must end up with the same car.
func _watch_car_marks() -> void:
	var began := Time.get_ticks_msec()
	var car: Node = null
	while car == null and Time.get_ticks_msec() - began < 120000:
		await _wait(0.25)
		for body in get_tree().current_scene.find_children("*", "VehicleBody3D", true, false):
			if str(body.get("marks")).contains("bonnet:2"):
				car = body
	if car != null:
		await _wait(0.5)
	var fig: Node = car.figure if car != null else null
	var moved := 0.0
	if fig != null and fig.parts.has("bonnet") and fig.parts["bonnet"].has_meta("whole"):
		var a: PackedVector3Array = fig.parts["bonnet"].get_meta("whole").surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var b: PackedVector3Array = fig.parts["bonnet"].mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for k in a.size():
			moved = maxf(moved, a[k].distance_to(b[k]))
	var ok: bool = fig != null and int(fig.dented.get("bonnet", 0)) == 2 and moved > 0.03 and fig.paneless.has("door_fr") and fig.parts.has("door_fr") and fig.cracked.has("windscreen") and fig.parts.has("windscreen") and not fig.parts.has("door_fl")
	print("CHECK ", "ok" if ok else "FAIL", ": a guest sees the harm that stays on a car: its bonnet crumpled (corners moved up to ", snappedf(moved, 0.001), " m), a door's pane gone with the door still on, the windscreen cracked (marks '", car.marks if car != null else "no such car", "', ", fig.shattered if fig != null else -1, " panes seen to burst)")


## The host's test sets a car alight far down the road (core/main.gd _fire_test_alongside).
## The guest is sent one number, `fire`, and the host's word of the burst: it must see the
## car burn in its paint, see one burst, and end with the same burnt-out wreck short of
## the parts the burst took.
func _watch_car_fire() -> void:
	var began := Time.get_ticks_msec()
	var spot: Vector3 = main.ground(Vector3(92, 0.5, 44))
	var car: Node = null
	while car == null and Time.get_ticks_msec() - began < 150000:
		await get_tree().process_frame
		for body in get_tree().get_nodes_in_group("vehicles"):
			if int(body.get("fire")) == 1 and body.global_position.distance_to(spot) < 8.0:
				car = body
	if car == null:
		print("CHECK FAIL: a guest sees a car burn and burst (it never saw one alight)")
		return
	var seen_before: int = main.combat.blasts["seen"]
	var parts_before: int = car.figure.parts.size() if car.figure else 0
	await get_tree().process_frame
	var in_paint: bool = not car._wreck_shown and car.wrecked and int(car.fire_stats["lit"]) == 1
	var lit_at := Time.get_ticks_msec()
	while car.fire == 1 and Time.get_ticks_msec() - lit_at < 12000:
		await get_tree().process_frame
	var took := (Time.get_ticks_msec() - lit_at) / 1000.0
	await _wait(0.6)
	var bursts: int = int(main.combat.blasts["seen"]) - seen_before
	var fewer: int = parts_before - (car.figure.parts.size() if car.figure else 0)
	var near: float = main.combat.blasts["last"].distance_to(car.global_position)
	var ok: bool = in_paint and car.fire == 2 and car._wreck_shown and bursts >= 1 and int(car.fire_stats["bursts"]) == 1 and fewer >= 3 and took > 4.0 and took < 7.0 and near < 6.0
	print("CHECK ", "ok" if ok else "FAIL", ": a guest sees a car burn and burst: alight and still in its paint (", in_paint, "), burnt out ", snappedf(took, 0.01), " s later (fire ", car.fire, ", blackened ", car._wreck_shown, "), its burst shown ", snappedf(near, 0.1), " m from it (", bursts, " bursts shown in those seconds, its own shell's among them), ", fewer, " parts fewer (lost '", car.lost, "')")
	# The burnt-out wreck stays put on the guest's machine: once it has landed it neither creeps
	# nor jumps about (pool P28), and it lies near where it burned.
	if not is_instance_valid(car):
		return
	await _wait(1.5)
	var lay: Vector3 = car.global_position
	var drift := 0.0
	for i in 10:
		await _wait(0.1)
		drift = maxf(drift, car.global_position.distance_to(lay))
	var put: bool = drift < 0.15 and lay.distance_to(spot) < 10.0
	print("CHECK ", "ok" if put else "FAIL", ": a guest's burnt-out wreck stays put: it lies %.1f m from where it burned and moves %.3f m in the next second" % [lay.distance_to(spot), drift])


## A crouch, which the host must see as a shorter body. Then a real fall: lifted 6.5 m and
## let go. Only this machine knows it fell; the host must charge for it from what it saw
## of the body. (Crouching and falls themselves are tested by tools/footing.gd.)
func _crouch_and_fall(body: Node) -> void:
	if body == null:
		return
	await _wait(0.15)            # (long enough for the host to have seen the stance before this one end)
	body.stance = "crouch"
	await _wait(0.4)
	body.stance = ""
	body.global_position.y += 6.5
	body.velocity = Vector3.ZERO


## How far this copy's radio clock is from the host's, a look every step from its first car until the
## radio is judged. Not by the host's words, which come late when either copy stands still: by the
## machine's own clock, which both copies read (the host shares what its radio's zero is on it).
var _clock_out := 0.0
var _clock_looks := 0
var _radio_judged := false

func _watch_radio_clock() -> void:
	while not _radio_judged:
		var truly: float = float(Net.shared.get("test_radio_zero", INF)) + Time.get_unix_time_from_system()
		_clock_out = maxf(_clock_out, absf(main.radio.now() - truly))
		_clock_looks += 1
		await get_tree().physics_frame


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## Drive as the player does (its own code, which holds the seat since item 802, sends the controls).
func _wheel(throttle: float, steer: float, brake: float, hand: float) -> void:
	var body: Node = main.local_player()
	body.auto_drive = Vector3(throttle, steer, brake)
	body.auto_hand = hand


func _each_frame(seconds: float, fn: Callable) -> void:
	var t := 0.0
	while t < seconds:
		fn.call()
		await get_tree().physics_frame
		t += 1.0 / 60.0
