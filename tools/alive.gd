extends Node
## Checks for the small things that made the older crime games feel alive, where ours lacked them
## (item 298; walaby, 2026-12-08, sent the words of three more videos: what a port lost when its
## controls were cut down for touch screens, what a game's makers cut, how a later one was made; the
## lessons only, nothing of theirs). One part a run:
##     -- --host --alive=wanted      a wanted level is never wiped by another event starting: a mode
##                                   that switches the police off pauses it, and it comes back after
##     -- --host --alive=siren       the horn in an emergency vehicle with its siren going swaps to the
##                                   second tone, and it stays there; off with the siren
##     -- --host --alive=searchlight a helicopter's beam: lit at night while flown, follows what it is
##                                   given, switched by the siren key; dark by day
##     -- --host --alive=idlecam     left alone, the view drifts round to something moving near you;
##                                   any input brings it back at once
##     -- --host --alive=idleair     idle in a hovering helicopter, the view spins round it no faster than
##                                   the controls' "idle_turn_air", and turns to a car passing below no
##                                   faster either (item 425)
##     -- --host --alive=mask       a covered face while crouched: steps softer, seen from nearer;
##                                   upright, no difference
##     -- --host --alive=temper      a traffic driver of temper hit by a player turns on them, horn
##                                   going, and drives at them; a calm one does not
##     -- --host --alive=traffic     the districts' mix of cars: towns' pickups, the city's vans, many
##                                   old (faded) cars in the towns, and only kinds that exist named
##     -- --host --alive=crowd       walkers and cars by the district (item 399): in a downtown square the
##                                   cars near outnumber the walkers near by CROWD_MARGIN; in a quiet
##                                   residential one both stay under their ceilings
##     ... --alive-break=<what>      the fault a verdict guards against (CONTRIBUTING.md): wipe (wanted),
##                                   tone (siren), beam (searchlight), idle (idlecam), airspin (idleair:
##                                   an aircraft spun at the ground's rate, as before item 425), mask (mask),
##                                   meek (temper), mix (traffic), crowd (crowd: the districts' shares unread)
## Each prints one ALIVE line per verdict and ends with ALIVE <PART>: PASS or FAIL.
##
## Lines not said again by the same person soon are tools/talk.gd's "again". Not built yet (DEVLOG,
## Iteration 524): a hit body's brace and stagger, the city's service vehicles on their rounds.

const Controls := preload("res://core/controls.gd")
const Footsteps := preload("res://core/footsteps.gd")
const Daylight := preload("res://core/daylight.gd")
const Ambient := preload("res://mods/base/scripts/ambient.gd")

const ROAD_Z := -400.0      # the airport's runway (tools/handbrake.gd)
const RUNWAY_WEST := 1262.0

var main: Node
var me: Node3D
var part := ""
var broken: Array = []
var failed := 0


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--alive="):
			part = arg.get_slice("=", 1)
		elif arg.begins_with("--alive-break="):
			broken.append(arg.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	me.make_view()
	for rule in ["base:pedestrians", "base:traffic"]:
		Rules.set_value(rule, 0)
	if part != "wanted":
		Rules.set_value("base:police", 0)
	match part:
		"wanted":
			await _wanted()
		"siren":
			await _siren()
		"searchlight":
			await _searchlight()
		"idlecam":
			await _idlecam()
		"idleair":
			await _idleair()
		"mask":
			_mask()
		"traffic":
			_traffic()
		"temper":
			await _temper()
		"crowd":
			await _crowd()
		_:
			_say(false, "a part this tool knows (wanted, siren, searchlight, idlecam, idleair, mask, temper, traffic, crowd), not '%s'" % part)
	print("ALIVE %s: %s" % [part.to_upper(), "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("ALIVE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _press(action: String, down: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = down
	ev.strength = 1.0 if down else 0.0
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _get_in(id: String, up: float = 0.6) -> Node3D:
	me.position = main.ground(Vector3(RUNWAY_WEST + 56.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)                    # the airport is built round the player
	var where: Vector3 = main.ground(Vector3(RUNWAY_WEST + 60.0, up, ROAD_Z))
	var car: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), where), "transient": true})
	await _wait(1.0)
	if car == null:
		return null
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)
	return car if me.vehicle == car else null


# --- (1) a wanted level is paused by a mode that switches the police off, never wiped ---

func _wanted() -> void:
	var police: Node = Hooks.get_node_or_null("base_police")
	if police == null:
		_say(false, "the police script is loaded")
		return
	me.position = main.ground(Vector3(-300.0, 1.0, -300.0))
	await _wait(1.0)
	var peer := int(str(me.name))
	var steps: Array = police.response["level_at"]
	police.heat[peer] = float(steps[1]) + 0.5
	police._last_crime[peer] = police._now()
	await _wait(1.0)
	var before := float(police.heat.get(peer, 0.0))
	_say(police.level_of(peer) == 2, "the player is wanted at level 2 to begin with (%d)" % police.level_of(peer))
	# A mode starts that switches the police off (as a mod's race or game might).
	Modes.available["test:quiet"] = {"name": "Quiet", "rules": {"base:police": 0}, "dir": ""}
	Modes.start("test:quiet")
	await _wait(2.0)
	var held := float(police.heat.get(peer, -1.0))
	_say(police.heat.has(peer) and absf(held - before) < 0.3, "a mode that switches the police off keeps the heat (%.2f before, %.2f during)" % [before, held])
	_say(police.level_of(peer) == 0 and not (Net.shared.get("heat", {}) as Dictionary).has(peer), "while it runs the level is paused: none shown, nobody sent (%d)" % police.level_of(peer))
	Modes.start("base:sandbox")
	Rules.set_value("base:police", 1.0)
	await _wait(1.5)
	_say(police.level_of(peer) == 2, "the police back, the level is back where it was (%d)" % police.level_of(peer))
	# The other starts the game has: a mode that leaves the police be, a job taken.
	Modes.start("base:tag")
	Hooks.emit("offer_taken", {"by": peer})
	await _wait(1.0)
	_say(police.level_of(peer) == 2, "a mode that leaves the police on, and a job taken, wipe nothing (%d)" % police.level_of(peer))
	Modes.start("base:sandbox")
	police.heat.erase(peer)


# --- (2) sirens: the horn swaps to the second tone, which stays ---

func _siren() -> void:
	var car := await _get_in("base:police_car")
	if car == null:
		_say(false, "the player got into a patrol car")
		return
	_say(str(car.siren_second) != "", "the patrol car has a second tone (%s)" % car.siren_second)
	car.rpc_id(1, "set_siren", true)
	await _wait(0.5)
	_say(car.siren and car.siren_tone == 0, "the siren goes, on its first tone")
	_press("horn", true)
	await _wait(0.4)
	_say(car.siren_tone == 1 and not car.horn, "the horn held with the siren going swaps to the second tone, and does not honk (tone %d, horn %s)" % [car.siren_tone, car.horn])
	_press("horn", false)
	await _wait(1.0)
	_say(car.siren_tone == 1, "let go, it stays on the second tone (%d)" % car.siren_tone)
	var cs: Node = main.car_sound
	if cs.sirens.has(car):
		var want: String = cs.siren_now(car.siren_file, car.siren_second, 1)
		_say(cs.sirens[car].stream == cs._siren_streams.get(Mods.dir_of("base").path_join(want)), "what is heard is the second tone's file (%s)" % want)
	else:
		print("ALIVE: (the siren's voice is not made on this copy; its tone is checked above)")
	_press("horn", true)
	await _wait(0.4)
	_press("horn", false)
	await _wait(0.3)
	_say(car.siren_tone == 0, "pressed again, back to the first (%d)" % car.siren_tone)
	_press("horn", true)
	await _wait(0.4)
	_press("horn", false)
	car.rpc_id(1, "set_siren", false)
	await _wait(0.4)
	_say(not car.siren and car.siren_tone == 0, "the siren off, the tone is the first again for next time")
	_press("horn", true)
	await _wait(0.4)
	_say(car.horn, "with the siren off the horn is a horn")
	_press("horn", false)


# --- (2) a helicopter's searchlight ---

func _searchlight() -> void:
	Rules.set_value("base:time_of_day", 23.0)
	var heli := await _get_in("base:helicopter", 1.5)
	if heli == null:
		_say(false, "the player got into the helicopter")
		return
	_say(not heli.searchlight.is_empty(), "the helicopter has a searchlight in its file")
	Daylight.lamps = true
	await _wait(0.5)
	_say(heli.searchlight_lit(), "at night, flown, it is lit")
	var mark := Node3D.new()
	main.add_child(mark)
	mark.global_position = heli.global_position + Vector3(25.0, -2.0, 10.0)
	heli.searchlight_follow = mark
	await _wait(3.0)
	var spot: Node3D = heli._spot
	var off: float = rad_to_deg(heli.searchlight_dir().angle_to(mark.global_position - spot.global_position)) if spot != null else 180.0
	_say(off < 10.0, "it turns to follow what it is given (%.1f degrees off)" % off)
	mark.global_position = heli.global_position + Vector3(-20.0, -6.0, -15.0)
	await _wait(0.1)
	var moved: float = rad_to_deg(heli.searchlight_dir().angle_to(mark.global_position - spot.global_position)) if spot != null else 0.0
	_say(moved > 15.0, "it swings at its own pace, not in one jump (%.1f degrees off a moment after)" % moved)
	await _wait(3.0)
	off = rad_to_deg(heli.searchlight_dir().angle_to(mark.global_position - spot.global_position)) if spot != null else 180.0
	_say(off < 10.0, "and it catches up (%.1f degrees off)" % off)
	await get_tree().process_frame      # (pressed before the frame's _process, as a real key is: just_pressed holds for this frame)
	_press("siren", true)
	await _wait(0.3)
	_press("siren", false)
	await _wait(0.3)
	_say(not heli.searchlight_on and not heli.searchlight_lit(), "the siren key switches it off (on: %s)" % heli.searchlight_on)
	await get_tree().process_frame      # (pressed before the frame's _process, as a real key is: just_pressed holds for this frame)
	_press("siren", true)
	await _wait(0.3)
	_press("siren", false)
	await _wait(0.3)
	_say(heli.searchlight_lit(), "and on again")
	Daylight.lamps = false
	await _wait(0.3)
	_say(not heli.searchlight_lit() and (spot == null or not spot.visible), "by day it is dark")


# --- (3) the idle camera ---

func _idlecam() -> void:
	Controls.look["idle_after"] = 9999.0 if broken.has("idle") else 2.0
	me.position = main.ground(Vector3(-300.0, 1.0, -300.0))
	me.rotation.y = 0.0
	await _wait(1.0)
	var cam: Node = me.idle_cam
	_say(cam != null, "the player's view has an idle camera")
	if cam == null:
		return
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), me.global_position + me.global_basis * Vector3(14.0, 0.5, 0.0)), "transient": true})
	cam.touched()
	var t := 0.0
	while t < 5.5:
		if is_instance_valid(car):
			car.linear_velocity = Vector3(0.0, car.linear_velocity.y, 2.0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	_say(cam.drifting, "left alone, the view wanders (idle %.1f s)" % cam.idle)
	var off: Vector3 = me.global_transform.affine_inverse() * car.global_position if is_instance_valid(car) else Vector3.ZERO
	var want := atan2(-off.x, -off.z)
	var miss := absf(angle_difference(me.pivot.rotation.y, want))
	_say(cam.focus == car and miss < 0.5, "it turns to what is moving near (%s, %.2f rad off)" % [cam.focus, miss])
	_press("crouch", true)
	await get_tree().process_frame
	_press("crouch", false)
	_say(not cam.drifting and absf(me.pivot.rotation.y) < 0.001 and cam.idle < 0.2, "a press brings it straight back (yaw %.2f)" % me.pivot.rotation.y)
	if is_instance_valid(car):
		car.queue_free()


# --- (3b) the idle camera in the air (item 425) ---

func _idleair() -> void:
	if broken.has("airspin"):        # the fault: an aircraft spins at the ground's rate (idle_turn x 2), as before
		Controls.look["idle_turn_air"] = float(Controls.look.get("idle_turn", 0.25)) * 2.0
		Controls.look["idle_ease"] = 0.0
	var cap := float(Controls.look.get("idle_turn_air", 0.08))
	var at: Vector3 = main.ground(Vector3(-300.0, 1.0, -300.0))
	me.global_position = at + Vector3(6.0, 0.2, 6.0)
	await _wait(1.0)
	var heli: Node3D = main.spawn_entity({"id": "base:helicopter", "xform": Transform3D(Basis(), at + Vector3.UP * 0.8), "transient": true})
	await _wait(2.0)
	me.pending_vehicle = heli
	heli.request_enter()
	await _wait(1.0)
	_say(me.vehicle == heli, "at a helicopter's controls")
	if me.vehicle != heli:
		return
	Controls.look["idle_after"] = 2.0
	me.auto_drive = Vector4(1.0, 0.0, 0.0, 0.0)
	await _wait(6.0)
	me.auto_drive = Vector4.ZERO
	var cam: Node = me.idle_cam
	cam.touched()
	var car: RigidBody3D = null
	var t := 0.0
	var fastest := 0.0           # radians a second the idle camera turned the view, over 0.25 s steps
	var view_fastest := 0.0      # and the camera itself, less the helicopter's own turn
	var last: float = me.car_look
	var last_view: float = me.cam.global_rotation.y - heli.global_rotation.y
	var step := 0.0
	var turned := 0.0
	while t < 26.0:
		if t > 12.0 and car == null:          # a car passing below, to be turned to
			var below: Vector3 = main.ground(heli.global_position + heli.global_basis * Vector3(-20.0, 0.0, 10.0))
			car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), below + Vector3.UP * 0.5), "transient": true})
		if is_instance_valid(car):
			car.linear_velocity = Vector3(0.0, car.linear_velocity.y, 3.0)
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		step += dt
		if step >= 0.25:
			var now: float = me.car_look
			var view: float = me.cam.global_rotation.y - heli.global_rotation.y
			if cam.drifting:
				fastest = maxf(fastest, absf(angle_difference(last, now)) / step)
				turned += absf(angle_difference(last, now))
				view_fastest = maxf(view_fastest, absf(angle_difference(last_view, view)) / step)
			last = now
			last_view = view
			step = 0.0
	print("ALIVE idleair: fastest %.3f rad/s (%.1f deg/s), the camera %.1f deg/s, cap %.3f rad/s (a circle in %.0f s), turned %.2f rad in all, subjects %d, focus %s" % [
		fastest, rad_to_deg(fastest), rad_to_deg(view_fastest), cap, TAU / maxf(cap, 0.001), turned, int(cam.stats["focused"]), cam.focus])
	_say(cam.drifting and turned > 0.3, "left alone in the air, the view still goes round (%.2f rad in %.0f s)" % [turned, t])
	_say(fastest <= cap * 1.05 + 0.002, "it never turns faster than the air's rate (%.1f deg/s, at most %.1f)" % [rad_to_deg(fastest), rad_to_deg(cap)])
	_say(cap <= TAU / 60.0, "the air's rate is a circle in a minute or more (%.0f s)" % (TAU / maxf(cap, 0.001)))
	_say(int(cam.stats["focused"]) > 0, "it picked the car below to turn to (%d)" % int(cam.stats["focused"]))
	if is_instance_valid(car):
		car.queue_free()


# --- (5) a mask while sneaking ---

func _mask() -> void:
	if broken.has("mask"):
		Footsteps.conf()["masked"]["sneak_db"] = 0.0
		Footsteps.conf()["masked"]["seen"] = 1.0
	var m: Dictionary = Footsteps.conf().get("masked", {})
	_say(Footsteps.covers_face({"pieces": {"hair": "hood"}}) and not Footsteps.covers_face({"pieces": {"hair": "hat"}}), "a hood covers the face, a hat does not (%s)" % str(m.get("pieces", [])))
	me.mask_test = true
	me.stance = ""
	_say(Footsteps.masked_db(me) == 0.0 and Footsteps.masked_seen(me) == 1.0, "masked but upright: no quieter, seen as far")
	me.stance = "crouch"
	var db := Footsteps.masked_db(me)
	var seen := Footsteps.masked_seen(me)
	_say(db <= -3.0 and db >= -8.0, "masked and crouched: each step a few dB softer (%.1f dB)" % db)
	_say(seen < 0.9 and seen > 0.2, "and the police see them from nearer (%.2f of their sight)" % seen)
	me.mask_test = false
	_say(Footsteps.masked_db(me) == 0.0, "crouched with the face bare: no difference")
	me.stance = ""


# --- (4) drivers with a temper ---

func _temper() -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	var mine := await _get_in("base:sedan")
	if amb == null or mine == null:
		_say(false, "the traffic script is loaded and the player is in a car")
		return
	Rules.set_value("base:time_of_day", 13.0)
	var peer := int(str(me.name))
	var at: Vector3 = mine.global_position + mine.global_basis.z * 28.0
	var v: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(mine.global_basis, at), "transient": true})
	await _wait(0.6)
	if v == null:
		_say(false, "a traffic car was put on")
		return
	v.autopilot = true
	var c: Dictionary = {"node": v, "a": Vector2i(0, 0), "b": Vector2i(1, 0), "next": Vector2i(2, 0), "from": v.global_position, "born": Time.get_ticks_msec(),
			"wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
	c.merge(amb._new_driver(v), true)
	Rules.set_value("base:traffic", 1)
	amb.cars.append(c)
	c["temper"] = 0.0
	Hooks.emit("vehicle_crashed", {"vehicle": v, "speed": 6.0, "damage": 5.0, "side": "back", "by": peer})
	_say(float(c.get("rage", 0.0)) <= 0.0, "a calm driver hit by the player drives on (rage %.1f)" % float(c.get("rage", 0.0)))
	c["temper"] = 1.0
	c["rage_conf"] = {"chance": 1.0}      # (a driver whose file says so always answers: the check is not left to a roll)
	var d0: float = v.global_position.distance_to(mine.global_position)
	Hooks.emit("vehicle_crashed", {"vehicle": v, "speed": 6.0, "damage": 5.0, "side": "back", "by": peer})
	await _wait(0.2)
	_say(float(c.get("rage", 0.0)) > 0.0 and int(c.get("rage_at", 0)) == peer and v.horn, "a driver of temper hit by the player turns on them, horn going (rage %.1f s, horn %s; %d angered, %d shrugged, %d ended; still traffic: %s)" % [float(c.get("rage", 0.0)), v.horn, int(amb.stats.get("rages", 0)), int(amb.stats.get("shrugged", 0)), int(amb.stats.get("rage_ended", 0)), amb.cars.has(c)])
	var near := d0
	var t := 0.0
	while t < 6.0 and amb.cars.has(c):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		near = minf(near, v.global_position.distance_to(mine.global_position))
	_say(near < d0 - 12.0 or int(amb.stats.get("rage_hits", 0)) > 0, "and comes at them (%.1f m away at first, %.1f m at the nearest, %d hits back)" % [d0, near, int(amb.stats.get("rage_hits", 0))])
	amb.cars.erase(c)
	v.queue_free()
	Rules.set_value("base:traffic", 0)


# --- (6) traffic that looks like the place ---

func _traffic() -> void:
	var files: Dictionary = Mods.data_by_id("districts")
	var kinds: Array = []
	for id in Mods.defs:
		if Mods.defs[id]["kind"] == "vehicle" and not Mods.defs[id].get("no_ambient", false):
			kinds.append(id)
	kinds.sort()
	print("ALIVE: the traffic's kinds: %s" % str(kinds))
	var bad: Array = []
	var without: Array = []
	for id in files:
		var t = files[id].get("traffic")
		if not (t is Dictionary):
			without.append(id)
			continue
		for k in t.get("kinds", {}):
			if k != "*" and not Mods.defs.has(k):
				bad.append("%s names %s" % [id, k])
	_say(bad.is_empty(), "every district's traffic names kinds that exist (%s)" % str(bad))
	_say(without.size() <= 1, "every district but open country has a mix (without: %s)" % str(without))
	var share := func(district: String, kind: String) -> float:
		var f: Dictionary = files.get(district, {})
		var n := 0
		for i in 4000:
			if Ambient.pick_kind_at(kinds, f, (i + 0.5) / 4000.0) == kind:
				n += 1
		return n / 4000.0
	var town_pickups: float = share.call("base:farm_town", "base:pickup")
	var city_pickups: float = share.call("base:downtown", "base:pickup")
	var city_vans: float = share.call("base:downtown", "base:van")
	var plain_vans: float = share.call("", "base:van")
	_say(town_pickups > 0.5, "the farm town drives pickups, most of them (%d%%)" % roundi(town_pickups * 100))
	_say(city_pickups < 0.2 and city_vans > plain_vans, "downtown few pickups (%d%%), more vans than anywhere plain (%d%% against %d%%)" % [roundi(city_pickups * 100), roundi(city_vans * 100), roundi(plain_vans * 100)])
	var old := func(district: String) -> float:
		var f: Dictionary = files.get(district, {})
		var c := Color.from_hsv(0.6, 0.6, 0.5)
		var n := 0
		for i in 1000:
			if Ambient.aged_paint(c, (i + 0.5) / 1000.0, f) != c:
				n += 1
		return n / 1000.0
	var town_old: float = old.call("base:farm_town")
	var city_old: float = old.call("base:downtown")
	_say(town_old > 0.5 and city_old < town_old and city_old > 0.0, "many old cars in the town (%d%%), fewer downtown (%d%%)" % [roundi(town_old * 100), roundi(city_old * 100)])
	var faded: Color = Ambient.aged_paint(Color.from_hsv(0.0, 0.8, 0.5), 0.0, files.get("base:farm_town", {}))
	_say(faded.s < 0.6, "an old car's paint is faded (saturation %.2f from 0.80)" % faded.s)


# --- (7) walkers and cars by the district (item 399) ---
# walaby, 2026-12-09: "theres also a lot more people walking than there are cars driving which doesnt
# feel right for a city, maybe in some areas but not everywhere". With the rules at their defaults
# (60 walkers, 16 cars at 13:00), a square downtown (the Circle's east side) and one of Northcar's
# streets (the north side's axis), each counted after CROWD_SETTLE seconds, a few times over.

const CROWD_DOWNTOWN := Vector3(-165.0, 1.0, -452.0)     # tools/map_sections.json, centre's "circle" view
const CROWD_HOMES := Vector3(-240.0, 1.0, -2100.0)       # tools/map_sections.json, north's "axis" view
const CROWD_MARGIN := 4          # downtown: at least this many more cars near than walkers near
const CROWD_WALKERS_MOST := 30   # residential: at most this many walkers near (half the rule)...
const CROWD_CARS_MOST := 8       # ...and this many cars near (half the rule)
const CROWD_NEAR := 150.0        # metres from the player that counts as near
const CROWD_SETTLE := 30.0


func _crowd() -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	if amb == null:
		_say(false, "the traffic script is loaded")
		return
	if broken.has("crowd"):
		amb.crowd_old = true
	amb.hours_flat = true
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:pedestrians", 60)
	Rules.set_value("base:traffic", 16)
	var down := await _crowd_at(amb, CROWD_DOWNTOWN, "base:downtown")
	_say(down.y >= down.x + CROWD_MARGIN, "in a downtown square the cars near outnumber the walkers near by %d or more (%.1f cars, %.1f walkers)" % [CROWD_MARGIN, down.y, down.x])
	var homes := await _crowd_at(amb, CROWD_HOMES, "base:north_side")
	_say(homes.x <= CROWD_WALKERS_MOST and homes.y <= CROWD_CARS_MOST, "on a residential street few of either: walkers at most %d (%.1f), cars at most %d (%.1f)" % [CROWD_WALKERS_MOST, homes.x, CROWD_CARS_MOST, homes.y])


## Put the player at `at` in `district`, wait, and count: (walkers near, cars near), the mean of five looks.
func _crowd_at(amb: Node, at: Vector3, district: String) -> Vector2:
	var city = main.city
	var named := str(city.districts.at(at))
	if named != district:
		# The map names no district here yet (region.json's "districts" holds only the towns: the map's
		# lane, tools/make_region.py districts_record): the squares round the spot are given it for the test.
		print("ALIVE: (the map names '%s' at %s, not %s: the squares round it are given %s for this test)" % [named, str(at), district, district])
		var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.z / city.cell_size))
		for di in range(-3, 4):
			for dj in range(-3, 4):
				city.districts._of[k + Vector2i(di, dj)] = district
	me.position = main.ground(at)
	await _wait(CROWD_SETTLE)
	var sum := Vector2.ZERO
	for look in 5:
		var w := 0
		for x in amb.walkers:
			if is_instance_valid(x["node"]) and x["node"].global_position.distance_to(me.global_position) < CROWD_NEAR:
				w += 1
		var c := 0
		for x in amb.cars:
			if is_instance_valid(x["node"]) and not x.has("bus") and x["node"].global_position.distance_to(me.global_position) < CROWD_NEAR:
				c += 1
		sum += Vector2(w, c)
		await _wait(1.0)
	var mean := sum / 5.0
	print("ALIVE: at %s (%s): %.1f walkers, %.1f cars near; wanted %s walkers, %s cars" % [str(at), district, mean.x, mean.y, str(amb.stats.get("walkers_wanted")), str(amb.stats.get("cars_wanted"))])
	return mean
