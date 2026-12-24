extends Node
## Check (card S01): the foley's hooks fire, counted with no screen as the footsteps are.
##     -- --host --foley                                  the host alone
##     -- --host --foley --foley-guest --port=N           the host, then waits for a guest and shoots for it
##     -- --join=127.0.0.1 --foley --port=N               the guest, beside it a few seconds later
##     ... --foley-break=impact    the hook taken out (core/foley.gd `off`): must FAIL
## Group 1, a round meets a surface (FOLEY_IMPACT):
##   I1  every surface foley.json's "impact" names, and every one the card names, has a take that loads;
##       so does the ricochet;
##   I2  a pistol round into walls in the air, each marked as one surface (wood, metal by a "step" meta;
##       glass by its name; a vehicle's body), counts one impact of that surface and no other;
##   I3  a round that glances off a hard floor (6 degrees) is a ricochet; one straight down into the same
##       floor an impact of its surface; one into the empty sky, nothing;
##   I4  (guest) the guest counts the impacts of the host's shots at the same walls within one; and for the
##       host's bat swung at nothing and at the wood wall, the same swings and hits as the host (2 and 1),
##       so the bat's own sound plays on both or neither. (A guest's own blow is shown from its own guess
##       of the ends and never from the host's: that case is not covered here.)
## Group 2, a car's door and its engine (FOLEY_CAR), host:
##   C1  the door's two takes and the engine's start load;
##   C2  getting in to drive a sedan (whose file has "doors"): its door opens, then shuts, then the engine
##       starts, once each;
##   C3  getting out: the door opens and shuts once each, and no engine start.
## Group 3, a building's door (FOLEY_DOOR), host:
##   D1  the door's takes load (open, close, locked);
##   D2  a home's front door (core/homes/front_door.gd) put up in the air with nobody near: pushed a third
##       open it counts one opening; left alone it swings shut and counts one shutting;
##   D3  the same for a garage door (core/homes/garage_door.gd, "garage");
##   D4  core/foley.gd `locked`: a body found at a locked door twice in a row rattles once; after
##       "locked_gap" away, once more. (The call in front_door.gd's `wanted` is not driven here.)
## Group 4, a weapon in the hand (FOLEY_WEAPON), host:
##   W1  the takes load (draw, holster, swing, casing);
##   W2  the player takes the pistol out (its number key): one draw; back to bare hands: one put away;
##   W3  a pistol round into the sky: one casing, a little after the shot;
##   W4  a bat swung at nothing: one swing and no hit; at a wall: one swing, and a hit (only then does the
##       bat's own sound play, with a screen; that is not counted here).
## Group 5, a body meeting the ground (FOLEY_FALL), host:
##   F1  the takes of hard, soft and metal load;
##   F2  a box watched as a body (core/foley.gd `watch`, as core/limp.gd does) dropped 6 m onto the asphalt
##       floor: one hard fall, though it bounces; onto a metal floor, one metal; onto grass, one soft;
##   F3  dropped 0.4 m (under the speed): nothing; watched as a limb (core/figure.gd `sever`) dropped 6 m:
##       one hard fall, counted as a limb.
##   (The calls in core/limp.gd and core/figure.gd are not driven here: no person is made to go limp.)
## Each group ends with its own line, NAME: PASS or FAIL (n); a guest's say "guest".

const Foley := preload("res://core/foley.gd")

const CARD := ["asphalt", "pavement", "stone", "tiles", "wood", "metal", "gravel", "grass", "water", "glass", "car", "body"]
const FLOOR := 80.0
const AT := Vector3(-340.0, 0.0, 340.0)
const WATCH := 90.0

var main: Node
var failed := 0
var group := "FOLEY_IMPACT"
var fails := {}                  # group -> faults
var guest := false
var pistol := ""


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	guest = not args.has("--host")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:traffic", "base:police"]:
			Rules.set_value(rule, 0)
	for id: String in main.combat.weapons:
		if id.get_slice(":", 1) == "pistol" or id == "pistol":
			pistol = id
	_build()
	for i in 4:
		await get_tree().physics_frame

	# I1: a take for every surface.
	var c: Dictionary = Foley.conf().get("impact", {})
	var none: Array = []
	var names: Dictionary = {}
	for s in CARD + (c.get("surfaces", {}) as Dictionary).keys():
		names[s] = true
	for s: String in names:
		if Foley.streams(c.get("surfaces", {}).get(s, {}).get("_files", [])).is_empty():
			none.append(s)
	_say(none.is_empty(), "I1 a take that loads for each of %d surfaces%s" % [names.size(), "" if none.is_empty() else "; none for " + ", ".join(none)])
	_say(not Foley.streams(c.get("_ricochet", [])).is_empty(), "I1 a ricochet take loads")

	if guest:
		await _guest()
		return
	_say(pistol != "", "a pistol to shoot with (%s)" % pistol)
	if pistol == "":
		_end()
		return

	# I2: each wall its own surface.
	for wall in _walls():
		var before := Foley.counts.duplicate()
		main.combat.shoot(pistol, wall["at"] + Vector3(0, 0, -8), wall["at"])
		var got := _diff(before)
		_say(got == {"impact": 1, "impact:" + str(wall["surface"]): 1}, "I2 a round into the %s wall: %s" % [wall["surface"], got])

	# I3: a glance, a hit straight on, the sky.
	var ground: Vector3 = _base() + Vector3(-30, FLOOR, 0)
	var before := Foley.counts.duplicate()
	main.combat.shoot(pistol, ground + Vector3(0, 1.0, -9.5), ground)
	var got := _diff(before)
	_say(got == {"ricochet": 1, "ricochet:asphalt": 1}, "I3 a round glancing off an asphalt floor (6 degrees) is a ricochet: %s" % got)
	before = Foley.counts.duplicate()
	main.combat.shoot(pistol, ground + Vector3(0, 3.0, 0), ground)
	got = _diff(before)
	_say(got == {"impact": 1, "impact:asphalt": 1}, "I3 a round straight down into it is an impact: %s" % got)
	before = Foley.counts.duplicate()
	main.combat.shoot(pistol, _base() + Vector3(0, FLOOR + 40.0, 0), _base() + Vector3(0, FLOOR + 140.0, 0))
	got = _diff(before)
	_say(got.is_empty(), "I3 a round into the empty sky sounds nothing: %s" % got)

	await _car()
	await _door()
	await _weapon()
	await _fall()
	group = "FOLEY_IMPACT"

	if args.has("--foley-guest"):
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < WATCH:
			await get_tree().create_timer(0.5).timeout
			waited += 0.5
		_say(not multiplayer.get_peers().is_empty(), "I4 a guest came")
		await get_tree().create_timer(8.0).timeout       # the guest builds its walls
		var sent := 0
		for i in 3:
			for wall in _walls():
				main.combat.shoot(pistol, wall["at"] + Vector3(0, 0, -8), wall["at"])
				sent += 1
				await get_tree().create_timer(0.15).timeout
		print("FOLEY_IMPACT I4 the host shot %d rounds at the walls for the guest" % sent)
		var bat := ""
		for id: String in main.combat.weapons:
			if id.get_slice(":", 1) == "bat":
				bat = id
		var swung := Foley.counts.duplicate()
		main.combat.shoot(bat, _base() + Vector3(0, FLOOR + 40.0, 0), _base() + Vector3(0, FLOOR + 42.0, 0))
		await get_tree().create_timer(0.3).timeout
		main.combat.shoot(bat, _walls()[0]["at"] + Vector3(0, 0, -1.5), _walls()[0]["at"])
		var host_saw := _diff(swung)
		print("FOLEY_IMPACT I4 the host swung the bat twice for the guest: swings %d, hits %d" % [int(host_saw.get("swing", 0)), int(host_saw.get("swing_hit", 0))])
		await get_tree().create_timer(4.0).timeout
	_end()


## Group 2: get in a sedan to drive it, then out.
func _car() -> void:
	group = "FOLEY_CAR"
	var c: Dictionary = Foley.conf().get("car", {})
	for key in ["_open", "_close", "_engine_start"]:
		_say(not Foley.streams(c.get(key, [])).is_empty(), "C1 a take for %s loads" % key.substr(1))
	var me: Node3D = main.local_player()
	var where: Vector3 = main.ground(me.global_position + Vector3(5.0, 0.6, 0.0))
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), where), "transient": true})
	await get_tree().create_timer(1.0).timeout
	_say(car != null and not (car.get("doors") as Dictionary).is_empty(), "C2 a sedan to get into, with doors in its file")
	if car == null:
		return
	var before := Foley.counts.duplicate()
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await get_tree().create_timer(1.5).timeout
	var got := _diff(before)
	_say(me.get("vehicle") == car, "C2 the player is in it, driving")
	_say(got == {"car_door_open": 1, "car_door_close": 1, "engine_start": 1}, "C2 getting in: the door opens, shuts, the engine starts: %s" % got)
	before = Foley.counts.duplicate()
	car.rpc_id(1, "request_exit")
	await get_tree().create_timer(1.5).timeout
	got = _diff(before)
	_say(me.get("vehicle") == null, "C3 the player is out")
	_say(got == {"car_door_open": 1, "car_door_close": 1}, "C3 getting out: the door opens and shuts, no engine start: %s" % got)


## Group 3: a front door and a garage door, alone in the air.
func _door() -> void:
	group = "FOLEY_DOOR"
	var c: Dictionary = Foley.conf().get("door", {})
	for key in ["_open", "_close", "_locked"]:
		_say(not Foley.streams(c.get(key, [])).is_empty(), "D1 a take for %s loads" % key.substr(1))
	var at := _base() + Vector3(40.0, FLOOR, 40.0)
	for kind in ["front", "garage"]:
		var d: Node3D = load("res://core/homes/%s_door.gd" % kind).new()
		d.name = "FoleyTest_%s_door" % kind
		d.position = at                   # (before it is added: the front door keeps the place it had when ready as its hinge)
		main.add_child(d)
		at += Vector3(15.0, 0, 0)
		await get_tree().physics_frame
		var before := Foley.counts.duplicate()
		if kind == "front":
			d.set_open(0.33)
		else:
			d._roll_to(0.33)
		var got := _diff(before)
		_say(got == {"door_open": 1, "door_open:" + kind: 1}, "D%d the %s door pushed a third open: %s" % [2 if kind == "front" else 3, kind, got])
		before = Foley.counts.duplicate()
		await get_tree().create_timer(2.5).timeout
		got = _diff(before)
		_say(d.open == 0.0 and got == {"door_close": 1, "door_close:" + kind: 1}, "D%d left alone it shuts (open %.2f): %s" % [2 if kind == "front" else 3, d.open, got])
		d.queue_free()
	var me: Node3D = main.local_player()
	var marker := Node3D.new()
	main.add_child(marker)
	var before := Foley.counts.duplicate()
	Foley.locked(marker, me)
	await get_tree().create_timer(0.2).timeout
	Foley.locked(marker, me)
	var got := _diff(before)
	_say(got == {"door_locked": 1}, "D4 a body at a locked door, looked at twice: one rattle: %s" % got)
	await get_tree().create_timer(float(c.get("locked_gap", 1.5)) + 0.3).timeout
	before = Foley.counts.duplicate()
	Foley.locked(marker, me)
	got = _diff(before)
	_say(got == {"door_locked": 1}, "D4 come back after the gap: one more: %s" % got)
	marker.queue_free()


## Group 4: the pistol drawn and put away, its casing, the bat swung.
func _weapon() -> void:
	group = "FOLEY_WEAPON"
	var c: Dictionary = Foley.conf().get("weapon", {})
	for key in ["_draw", "_holster", "_swing", "_casing"]:
		_say(not Foley.streams(c.get(key, [])).is_empty(), "W1 a take for %s loads" % key.substr(1))
	var me: Node3D = main.local_player()
	var slot: int = main.combat.order.find(pistol) + 1
	var before := Foley.counts.duplicate()
	me._select(slot)
	await get_tree().create_timer(0.5).timeout
	var got := _diff(before)
	_say(me.weapon == pistol and got == {"draw": 1}, "W2 the pistol taken out (slot %d, holding %s): %s" % [slot, me.weapon, got])
	before = Foley.counts.duplicate()
	me._select(0)
	await get_tree().create_timer(0.5).timeout
	got = _diff(before)
	_say(me.weapon == "" and got == {"holster": 1}, "W2 back to bare hands: %s" % got)
	before = Foley.counts.duplicate()
	main.combat.shoot(pistol, _base() + Vector3(0, FLOOR + 40.0, 0), _base() + Vector3(0, FLOOR + 140.0, 0))
	got = _diff(before)
	_say(got.is_empty(), "W3 at the shot, no casing yet: %s" % got)
	await get_tree().create_timer(float((c.get("casing_delay", [0.35, 0.55]) as Array)[1]) + 0.3).timeout
	got = _diff(before)
	_say(got == {"casing": 1}, "W3 a moment later, one casing: %s" % got)
	var bat := ""
	for id: String in main.combat.weapons:
		if id.get_slice(":", 1) == "bat":
			bat = id
	_say(bat != "", "W4 a bat to swing (%s)" % bat)
	if bat == "":
		return
	before = Foley.counts.duplicate()
	main.combat.shoot(bat, _base() + Vector3(0, FLOOR + 40.0, 0), _base() + Vector3(0, FLOOR + 42.0, 0))
	got = _diff(before)
	_say(got == {"swing": 1}, "W4 the bat swung at nothing: a swing and no hit: %s" % got)
	var wall: Vector3 = _walls()[0]["at"]
	before = Foley.counts.duplicate()
	main.combat.shoot(bat, wall + Vector3(0, 0, -1.5), wall)
	got = _diff(before)
	_say(got == {"swing": 1, "swing_hit": 1}, "W4 the bat swung at the wood wall: a swing and a hit: %s" % got)


## Group 5: boxes dropped onto floors of three kinds.
func _fall() -> void:
	group = "FOLEY_FALL"
	var c: Dictionary = Foley.conf().get("fall", {})
	for kind in ["hard", "soft", "metal"]:
		_say(not Foley.streams(c.get(kind, {}).get("_files", [])).is_empty(), "F1 a take for %s loads" % kind)
	var floors := {"asphalt": _base() + Vector3(-30, FLOOR, 0)}
	var i := 0
	for step in ["metal", "grass"]:
		var f := StaticBody3D.new()
		f.name = "FoleyFallFloor_%s_%s" % [step, "Guest" if guest else "Host"]
		f.set_meta("step", step)
		_box(f, Vector3(8, 1, 8))
		f.position = _base() + Vector3(-50 - 15 * i, FLOOR - 0.5, 0)
		main.add_child(f)
		floors[step] = f.position + Vector3(0, 0.5, 0)
		i += 1
	await get_tree().physics_frame
	for case in [["asphalt", 6.0, "body", {"bodyfall": 1, "bodyfall:hard": 1}, "F2"],
			["metal", 6.0, "body", {"bodyfall": 1, "bodyfall:metal": 1}, "F2"],
			["grass", 6.0, "body", {"bodyfall": 1, "bodyfall:soft": 1}, "F2"],
			["asphalt", 0.4, "body", {}, "F3"],
			["asphalt", 6.0, "limb", {"bodyfall": 1, "bodyfall:hard": 1, "bodyfall_limb": 1}, "F3"]]:
		var b := RigidBody3D.new()
		b.name = "FoleyFallBox"
		b.mass = 40.0
		var pm := PhysicsMaterial.new()
		pm.bounce = 0.5
		b.physics_material_override = pm
		_box(b, Vector3(0.5, 0.5, 0.5))
		b.position = floors[case[0]] + Vector3(randf_range(-2, 2), 0.25 + float(case[1]), randf_range(-2, 2))
		main.add_child(b)
		var before := Foley.counts.duplicate()
		Foley.watch(b, case[2])
		await get_tree().create_timer(3.5).timeout
		var got := _diff(before)
		_say(got == case[3], "%s a %s dropped %.1f m onto %s: %s" % [case[4], case[2], case[1], case[0], got])
		b.queue_free()


func _guest() -> void:
	var want := 3 * _walls().size()
	var start := Time.get_ticks_msec()
	var first := _total()
	# The host's own groups swing its bat too (W4) before its rounds for the guest; the guest counts only the swings that
	# come after the first of those rounds (Mark's run of pc/s01-sound-2: 4 swings and 2 hits for the host's 2 and 1).
	var swing0 := -1
	var hit0 := 0
	while _total() - first < want and Time.get_ticks_msec() - start < WATCH * 1000.0:
		if swing0 < 0 and _total() > first:
			swing0 = int(Foley.counts.get("swing", 0))
			hit0 = int(Foley.counts.get("swing_hit", 0))
		await get_tree().create_timer(0.1).timeout
	if swing0 < 0:
		swing0 = int(Foley.counts.get("swing", 0))
		hit0 = int(Foley.counts.get("swing_hit", 0))
	await get_tree().create_timer(2.0).timeout
	var got := _total() - first
	_say(absi(got - want) <= 1, "I4 the guest counted %d impacts of the host's %d rounds (within one): %s" % [got, want, Foley.counts])
	var swing_start := Time.get_ticks_msec()
	while int(Foley.counts.get("swing", 0)) - swing0 < 2 and Time.get_ticks_msec() - swing_start < 15000:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(1.0).timeout
	var swings := int(Foley.counts.get("swing", 0)) - swing0
	var hits := int(Foley.counts.get("swing_hit", 0)) - hit0
	_say(swings == 2 and hits == 1,
		"I4 the host's bat, once at nothing and once at the wall: the guest saw %d swings and %d hits (the host 2 and 1)" % [swings, hits])
	_end()


func _total() -> int:
	return int(Foley.counts.get("impact", 0)) + int(Foley.counts.get("ricochet", 0))


func _diff(before: Dictionary) -> Dictionary:
	var out := {}
	for k in Foley.counts:
		var d := int(Foley.counts[k]) - int(before.get(k, 0))
		if d != 0:
			out[k] = d
	return out


func _base() -> Vector3:
	return AT


## The walls, the same on every machine: [{surface, at (the wall's middle)}].
func _walls() -> Array:
	var out: Array = []
	var i := 0
	for s in ["wood", "metal", "glass", "car"]:
		out.append({"surface": s, "at": _base() + Vector3(i * 8.0, FLOOR + 2.0, 0)})
		i += 1
	return out


func _build() -> void:
	for wall in _walls():
		var s: String = wall["surface"]
		var body: PhysicsBody3D
		if s == "car":
			var v := VehicleBody3D.new()
			v.freeze = true
			v.gravity_scale = 0.0
			body = v
		else:
			body = StaticBody3D.new()
		body.name = ("GlassWall_Foley" if s == "glass" else "FoleyWall_" + s) + ("Guest" if guest else "Host")
		if s in ["wood", "metal"]:
			body.set_meta("step", s)
		_box(body, Vector3(6, 4, 0.4))
		main.add_child(body)
		body.global_position = wall["at"]
	var ground_body := StaticBody3D.new()
	ground_body.name = "FoleyFloor_" + ("Guest" if guest else "Host")
	ground_body.set_meta("step", "asphalt")
	_box(ground_body, Vector3(8, 1, 30))
	main.add_child(ground_body)
	ground_body.global_position = _base() + Vector3(-30, FLOOR - 0.5, 0)


func _box(body: Node3D, size: Vector3) -> void:
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mesh.mesh = bm
	body.add_child(mesh)


func _say(ok: bool, text: String) -> void:
	fails[group] = int(fails.get(group, 0)) + (0 if ok else 1)
	if not ok:
		failed += 1
	print("%s%s %s %s" % [group, " guest" if guest else "", "ok  " if ok else "FAIL", text])


func _end() -> void:
	for g: String in fails:
		print("%s%s: %s" % [g, " guest" if guest else "", "PASS" if int(fails[g]) == 0 else "FAIL (%d)" % int(fails[g])])
	var bad := 0
	for g: String in fails:
		bad += int(fails[g])
	main.get_tree().quit(1 if bad > 0 else 0)     # (it quit 0 on a FAIL too: Mark's run of --foley-break=fall, 2026-12-24)
