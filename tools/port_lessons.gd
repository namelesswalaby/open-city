extends Node
## Checks for what ports and remasters of older games got wrong, so that Open City never ships it
## (item 295; walaby, 2026-12-08, sent three videos on such ports: we take the lessons, nothing of
## theirs). One part a run:
##     -- --host --portlessons=framerate    speeds do not hang on the frame rate
##     -- --host --portlessons=wreckpaint   a wreck's loose parts keep their own car's colour
##     -- --host --portlessons=camera       a held view always gives the normal camera back
##     -- --host --portlessons=sound        sounds pan, an engine never drops out, the radio never jumps
##     ... --portlessons-break=<part>       the fault each part guards against, made by the tool, so
##                                          the part is shown to fail (CONTRIBUTING.md)
## Each prints one PORTLESSONS line per verdict and ends with PORTLESSONS <PART>: PASS or FAIL.
##
## framerate: the frame rate is held at 20, then at 60 (Engine.max_fps; physics stays at its own
##   rate), and at each the same things are timed by the clock: walking and running on a deck of the
##   tool's own, swimming and swimming fast in the sea, and a sedan's speed after 8 s of full
##   throttle on the airport's runway. Each pair must agree within 3%. (A port made swimming slower
##   and a dance's timing late: movement or timing worked out per drawn frame, not per second.) The
##   game's timed inputs (an engine asked for twice, the hands' own_wait) are timed by the clock
##   (Time.get_ticks_msec), so they cannot drift with the frame rate; that is said, not measured.
##   Break: the tool nudges the player forward a fixed step every drawn frame, as a port's per-frame
##   movement would.
## wreckpaint: a red sedan is made, then a blue one beside it; a door is knocked off the red one
##   while it is whole, and another once it is a wreck. Each loose door must be painted as its own
##   car is now (red, or burnt red), never as the blue car. (A port painted loose parts with the
##   colour of the last car drawn.) Break: the tool paints the loose door with the blue car's paint.
## camera: the cinematic camera is taken as a passenger, then ended three ways (getting out, the
##   car taken away, dying); photo mode is opened over the cinematic camera, the ride ends under it,
##   then photo mode is closed. Each time the player's own camera must be the one in use within one
##   second. Break: the tool makes the cinematic camera current again after each ending.
## sound: (a port lost its right channel; its engines and radio cut out.) P1 the project's 3D
##   panning is on and no bus has a panner that pushes everything to one side; P2 every positional
##   player in the world (AudioStreamPlayer3D) after a drive pans (panning_strength above 0), and the
##   plain players (no position) are listed by their parent, so a world sound made without a place
##   shows up; E1 the engine of the car the player drives is heard (its voice playing, not silent)
##   on every physics step of 10 s of driving and braking; R1 the car's radio, on for 20 s, plays
##   straight on: never moved back onto the broadcast (radio stats "seeks") once started, and its
##   place in the track keeps step with the clock (within 0.3 s, or a new track begun). Train
##   brakes are tools/metro_sound.gd's "stops" verdict; clipping is tools/sounds.py's S4; low sample
##   rates are tools/sound_rates.py. Breaks: pan (a panner hard left on Master), engine (the engine
##   voice stopped for a moment), radio (the radio's player moved 5 s on, once), radio_stuck (it does not follow
##   the broadcast to the next track), radio_silent (it stops where the next track should begin).

const CineCam := preload("res://core/cine_cam.gd")
const Look := preload("res://core/look.gd")

const FLOOR := 300.0
const AT := Vector3(-300.0, 0.0, -300.0)
const ROAD_Z := -400.0      # the airport's runway (tools/handbrake.gd)
const RUNWAY_WEST := 1262.0

const TURN_SECS := 1.0         # how long after the broadcast the radio's player may come to a new track

var main: Node
var me: Node3D
var part := ""
var broken := ""
var failed := 0
var _nudge := false


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--portlessons="):
			part = arg.get_slice("=", 1)
		elif arg.begins_with("--portlessons-break="):
			broken = arg.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	match part:
		"framerate":
			await _framerate()
		"wreckpaint":
			await _wreckpaint()
		"camera":
			await _camera()
		"sound":
			await _sound()
		_:
			_say(false, "a part this tool knows (framerate, wreckpaint, camera, sound), not '%s'" % part)
	print("PORTLESSONS %s: %s" % [part.to_upper(), "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("PORTLESSONS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _process(_delta: float) -> void:
	if _nudge and is_instance_valid(me):
		me.global_position += -me.global_basis.z * 0.02


# --- framerate -----------------------------------------------------------------------------------

func _framerate() -> void:
	_box(AT + Vector3(0, FLOOR - 0.5, 0), Vector3(40, 1, 400))
	var sea := _find_sea()
	var got := {}
	for fps in [20, 60]:
		Engine.max_fps = fps
		await _wait(1.0)
		var r := {}
		r["walk"] = await _on_foot(AT + Vector3(-8, FLOOR + 0.2, 180), false)
		r["run"] = await _on_foot(AT + Vector3(8, FLOOR + 0.2, 180), true)
		if sea[1] != Vector3.ZERO:
			r["swim"] = await _swim(sea[0], sea[1], false)
			r["swim fast"] = await _swim(sea[0], sea[1], true)
		r["car after 8 s"] = await _car()
		r["drawn fps"] = Engine.get_frames_per_second()
		print("PORTLESSONS at %d fps: %s" % [fps, r])
		got[fps] = r
	Engine.max_fps = 0
	_say(sea[1] != Vector3.ZERO, "deep water found for the swimming")
	_say(float(got[20]["drawn fps"]) < 26.0 and float(got[60]["drawn fps"]) > 40.0,
		"the frame rate was held where asked (%.0f and %.0f frames a second drawn)" % [got[20]["drawn fps"], got[60]["drawn fps"]])
	for k: String in got[20]:
		if k == "drawn fps":
			continue
		var a := float(got[20][k])
		var b := float(got[60].get(k, 0.0))
		var off := absf(a - b) / maxf(0.01, maxf(a, b))
		_say(a > 0.5 and b > 0.5 and off <= 0.03, "%s: %.2f m/s at 20 fps, %.2f at 60, %.1f%% apart (at most 3%%)" % [k, a, b, off * 100.0])
	print("PORTLESSONS (not measured: a timed input window; the game's are timed by the clock, Time.get_ticks_msec, not by frames)")


## Speed held on foot, by the clock: one second to get going, then two measured.
func _on_foot(start: Vector3, fast: bool) -> float:
	_release()
	me.rotation.y = 0.0                 # facing -Z, down the deck
	me.global_position = start
	me.velocity = Vector3.ZERO
	await _wait(0.6)
	Input.action_press("move_fwd")
	if fast:
		Input.action_press("sprint")
	_nudge = broken == "framerate"
	await _wait(1.0)
	var t0 := Time.get_ticks_usec()
	var p0: Vector3 = me.global_position
	await _wait(2.0)
	var dt := float(Time.get_ticks_usec() - t0) / 1e6
	var went := Vector2(me.global_position.x - p0.x, me.global_position.z - p0.z).length()
	_nudge = false
	_release()
	return went / dt


func _swim(at: Vector3, out_dir: Vector3, fast: bool) -> float:
	_release()
	var city: Node = main.city
	me.rotation.y = atan2(-out_dir.x, -out_dir.z)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 10.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	await _wait(2.5)                    # under, up, and floating
	Input.action_press("move_fwd")
	if fast:
		Input.action_press("sprint")
	_nudge = broken == "framerate"
	await _wait(1.0)
	var t0 := Time.get_ticks_usec()
	var p0: Vector3 = me.global_position
	await _wait(2.0)
	var dt := float(Time.get_ticks_usec() - t0) / 1e6
	var went := Vector2(me.global_position.x - p0.x, me.global_position.z - p0.z).length()
	_nudge = false
	_release()
	return went / dt if me.stance == "swim" else 0.0


func _car() -> float:
	_release()
	me.position = main.ground(Vector3(RUNWAY_WEST + 56.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)                    # the airport is built round the player
	var where: Vector3 = main.ground(Vector3(RUNWAY_WEST + 60.0, 0.6, ROAD_Z))
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), where), "transient": true})
	await _wait(1.0)
	if car == null:
		return 0.0
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)
	if me.vehicle != car:
		print("PORTLESSONS could not get into the sedan")
		car.queue_free()
		return 0.0
	var t0 := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t0 < 8000000:
		me.auto_drive = Vector3(1, clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4), 0)
		await get_tree().physics_frame
	var v: float = car.linear_velocity.length()
	me.auto_drive = null
	car.request_exit()
	await _wait(0.6)
	car.queue_free()
	await _wait(0.3)
	return v


func _find_sea() -> Array:
	var city: Node = main.city
	var level := float(city.water_level)
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 4.0
			if city.height(p.x, p.z) < level - 4.0:
				return [Vector3(p.x, level + 1.5, p.z), d]
	return [Vector3.ZERO, Vector3.ZERO]


func _release() -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)


func _box(center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = center


# --- wreckpaint ----------------------------------------------------------------------------------

func _wreckpaint() -> void:
	_box(AT + Vector3(0, FLOOR - 0.5, 0), Vector3(60, 1, 60))
	me.global_position = AT + Vector3(0, FLOOR + 0.2, 20)
	var red: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), AT + Vector3(-4, FLOOR + 0.6, 0)), "transient": true, "color": "#ff0000"})
	await _wait(0.5)
	var blue: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), AT + Vector3(4, FLOOR + 0.6, 0)), "transient": true, "color": "#0000ff"})
	await _wait(1.0)
	if red == null or blue == null or red.figure == null:
		_say(false, "two sedans made, with figures")
		return
	for when in ["whole", "wrecked"]:
		if when == "wrecked":
			main.combat.damage(red, 100000.0, 0, {})
			await _wait(0.5)
			if not red.wrecked:
				_say(false, "the red sedan is a wreck")
				continue
		var door := "door_fl" if when == "whole" else "door_fr"
		var before := get_tree().get_nodes_in_group("debris")
		red.hurt(1000.0, 0, {"part": door})
		await _wait(0.2)
		var piece: Node = null
		for d in get_tree().get_nodes_in_group("debris"):
			if not before.has(d):
				piece = d
		if piece == null:
			_say(false, "%s: knocking %s off the red sedan left a loose piece" % [when, door])
			continue
		if broken == "wreckpaint":
			for mi: MeshInstance3D in piece.find_children("*", "MeshInstance3D", true, false):
				for i in mi.mesh.get_surface_count():
					mi.set_surface_override_material(i, blue.figure.roles["paint"])
		var own: Color = Look.color_of(red.figure.roles["paint"])
		var other: Color = Look.color_of(blue.figure.roles["paint"])
		var seen := _colours(piece)
		var has_own := false
		var has_other := false
		for c: Color in seen:
			has_own = has_own or _near(c, own)
			has_other = has_other or _near(c, other)
		_say(has_own and not has_other, "%s: the loose %s is painted as its own car is now (%s), not as the blue car made after it (%s): its colours %s" % [
			when, door, own.to_html(false), other.to_html(false), seen.map(func(c): return c.to_html(false))])
	_say(Look.color_of(blue.figure.roles["paint"]).b > 0.9, "the blue sedan is still blue")


func _colours(piece: Node) -> Array:
	var out: Array = []
	for mi: MeshInstance3D in piece.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		for i in mi.mesh.get_surface_count():
			var mat := mi.get_active_material(i)
			if mat is ShaderMaterial and Look.color_of(mat) is Color:
				out.append(Look.color_of(mat))
			elif mat is StandardMaterial3D:
				out.append((mat as StandardMaterial3D).albedo_color)
	return out


func _near(a: Color, b: Color) -> bool:
	return absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b) < 0.03


# --- camera --------------------------------------------------------------------------------------

func _camera() -> void:
	_box(AT + Vector3(0, FLOOR - 0.5, 0), Vector3(60, 1, 60))
	me.make_view()
	var ends := ["gets out", "the car is taken away", "dies", "photo mode over it"]
	for how: String in ends:
		var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), AT + Vector3(0, FLOOR + 0.6, 0)), "transient": true})
		await _wait(1.0)
		me.global_position = car.global_position + car.global_basis.x * -2.2 + Vector3.UP * 0.2
		await _wait(0.3)
		me._ride()
		await _wait(0.6)
		if not CineCam.can(me):
			_say(false, "%s: sat as a passenger, where the cinematic camera may be had (riding %s)" % [how, me.riding])
			car.queue_free()
			continue
		var cine: Node = me.get_node_or_null("CineCam")
		if cine == null:
			cine = CineCam.new()
			me.add_child(cine)
			cine.setup(me, main)
			me._cine = cine
		cine.start()
		await _wait(0.4)
		var took: bool = get_viewport().get_camera_3d() == cine.cam
		var photo: Node = main.get("photo")
		if how == "photo mode over it":
			if photo == null:
				_say(false, "photo mode is there to open")
				car.queue_free()
				continue
			photo.enter()
			await _wait(0.3)
		match how:
			"gets out", "photo mode over it":
				me._use()
			"the car is taken away":
				car.queue_free()
			"dies":
				main.combat.damage(me, 100000.0, 0, {})
		if how == "photo mode over it":
			await _wait(0.5)
			photo.leave()
		var t := 0.0
		var back := false
		while t < 1.0:
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
			if broken == "camera" and is_instance_valid(cine):
				cine.cam.current = true
			if get_viewport().get_camera_3d() == me.cam:
				back = true
				break
		var now := get_viewport().get_camera_3d()
		_say(took and back, "%s: the cinematic camera took the view (%s), and the player's own was given back within a second (%s; in use now: %s)" % [
			how, took, "after %.2f s" % t if back else "not", now.name if now else "none"])
		if is_instance_valid(car):
			if me.vehicle == car:
				me._use()
				await _wait(0.4)
			car.queue_free()
		if how == "dies":
			var waited := 0.0
			while main.combat.is_dead(1) and waited < 12.0:
				await _wait(0.25)
				waited += 0.25
			main.combat.heal(1)
			me = main.local_player()
			me.make_view()
		await _wait(0.5)


# --- sound ---------------------------------------------------------------------------------------

func _sound() -> void:
	if broken == "pan":
		var hard := AudioEffectPanner.new()
		hard.pan = -1.0
		AudioServer.add_bus_effect(0, hard)
	var strength := float(ProjectSettings.get_setting("audio/general/3d_panning_strength", 0.5))
	var one_sided: Array = []
	for b in AudioServer.bus_count:
		for e in AudioServer.get_bus_effect_count(b):
			var eff := AudioServer.get_bus_effect(b, e)
			if eff is AudioEffectPanner and absf((eff as AudioEffectPanner).pan) > 0.5 and AudioServer.is_bus_effect_enabled(b, e):
				one_sided.append(AudioServer.get_bus_name(b))
	_say(strength > 0.1 and one_sided.is_empty(), "P1 3D sounds pan (the project's panning strength %.2f) and no bus pans everything to one side (%s)" % [strength, one_sided])
	# A drive on the runway, with the radio on after it.
	me.position = main.ground(Vector3(RUNWAY_WEST + 56.0, 1.0, ROAD_Z - 12.0))
	await _wait(2.5)
	var where: Vector3 = main.ground(Vector3(RUNWAY_WEST + 60.0, 0.6, ROAD_Z))
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), where), "transient": true})
	await _wait(1.0)
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(1.0)
	if me.vehicle != car:
		_say(false, "got into the sedan")
		return
	var cs: Node = main.car_sound
	var steps := 0
	var heard := 0
	var gaps: Array = []
	var t := 0.0
	while t < 10.0:
		var drive := Vector3(1, clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4), 0)
		if t > 7.0:
			drive = Vector3(0, 0, 1)
		me.auto_drive = drive
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if broken == "engine" and absf(t - 4.0) < 0.02:
			for v in cs._voices:
				if v["car"] == car:
					(v["engine"] as AudioStreamPlayer3D).stop()
		if me.vehicle != car or car.wrecked:
			continue
		steps += 1
		var ok := false
		for v in cs._voices:
			if v["car"] == car:
				var ep: AudioStreamPlayer3D = v["engine"]
				ok = ep.playing and ep.stream != null and ep.volume_db > -60.0
		if ok:
			heard += 1
		elif gaps.size() < 5:
			gaps.append("%.2f s" % t)
	me.auto_drive = Vector3(0, 0, 1)
	_say(steps > 500 and heard == steps, "E1 the engine was heard on %d of the %d steps it ran in 10 s of driving and braking (first gaps at %s)" % [heard, steps, gaps])
	var flat: Array = []
	var not_panned: Array = []
	for n in get_tree().root.find_children("*", "AudioStreamPlayer3D", true, false):
		if (n as AudioStreamPlayer3D).panning_strength <= 0.0:
			not_panned.append(str(n.get_parent().name) + "/" + str(n.name))
	for n in get_tree().root.find_children("*", "AudioStreamPlayer", true, false):
		flat.append(str(n.get_parent().name))
	_say(not_panned.is_empty(), "P2 every positional player pans (%d that do not: %s)" % [not_panned.size(), not_panned.slice(0, 6)])
	print("PORTLESSONS plain (unplaced) players, by parent: %s" % [flat])
	# The radio.
	var radio: Node = main.radio
	var id := ""
	for d in radio.dial:
		if not str(d).contains("talk"):
			id = str(d)
			break
	# Tuned 10 to 18 s before a track ends, if one ends soon enough, so that a new track falls inside the 20 s.
	# (Waited for with the radio off: headless, its player loses a second in fourteen on the clock, and 2 s
	# behind the radio moves it, core/radio.gd SEEK_IF_OFF_BY.)
	# A car comes on a station of its own when it is got into, so it is turned off first, and seen to stop.
	radio.tune(car, "", 1)
	var off := 0.0
	while radio._inside != null and radio._inside.playing and off < 5.0:
		await _wait(0.1)
		off += 0.1
	var until := 0.0
	while id != "" and until < 25.0:
		var next_on: Dictionary = radio.what_is_on(id)
		var left := float(next_on.get("length", 0.0)) - float(next_on.get("at", 0.0))
		if left > 10.0 and left < 18.0 or left > 43.0:
			break
		await _wait(0.25)
		until += 0.25
	if id == "" or not radio.tune(car, id, 1):
		_say(false, "R1 the car's radio could be tuned (%s)" % id)
		return
	var waited := 0.0
	while (radio._inside == null or not radio._inside.playing) and waited < 10.0:
		await _wait(0.1)
		waited += 0.1
	await _wait(1.0)
	var seeks0: int = radio.stats["seeks"]
	var p: AudioStreamPlayer = radio._inside
	if p == null or not p.playing:
		_say(false, "R1 the radio started playing")
		return
	var worst := 0.0
	var changes := 0
	var last_pos := p.get_playback_position()
	var last_stream: AudioStream = p.stream
	var last_us := Time.get_ticks_usec()
	var bumped := false
	var span := 0.0
	var seeks := 0
	var last_on: Dictionary = radio.what_is_on(id)
	var due := INF             # when the player must have come to the broadcast's new track
	var turned := -INF         # when it last came to one
	var silent := 0            # samples with the radio not sounding, but for one at each new track
	while span < 20.0 or due < INF:
		await _wait(0.25)
		span += 0.25
		if broken in ["radio_stuck", "radio_silent"]:
			radio.set_process(false)               # it no longer follows the broadcast: the old track plays out and stops
		if broken == "radio" and not bumped and span > 5.0:
			bumped = true
			p.seek(p.get_playback_position() + 5.0)
		var now_us := Time.get_ticks_usec()
		var pos := p.get_playback_position()
		var on: Dictionary = radio.what_is_on(id)
		if is_equal_approx(fmod(span, 5.0), 0.0):
			print("PORTLESSONS radio at %.2f s: the player %.2f, the broadcast %.2f" % [span, pos, float(on.get("at", -1.0))])
		# A new track on the broadcast (its index changed, or one track looped round to its start):
		# the player is put on it, fading over, and that is no jump. It fades out before it is moved (core/radio.gd
		# FADE), so it comes to the new track a little after the clock does: TURN_SECS to do so, and until it
		# does it must play straight on.
		if int(on.get("index", -1)) != int(last_on.get("index", -1)) or float(on.get("at", 0.0)) < float(last_on.get("at", 0.0)):
			if span - turned > TURN_SECS:          # (not the one it has just come to itself)
				due = span + TURN_SECS
				silent -= 1
				if broken == "radio_silent":
					p.stop()
		if not p.playing:
			silent += 1
		var there: bool = p.playing and p.stream == on.get("stream") and absf(pos - float(on.get("at", 0.0))) < TURN_SECS
		if p.stream != last_stream or pos < last_pos - 5.0 or (due < INF and there):
			changes += int(there)
			seeks0 = radio.stats["seeks"]
			if there:
				turned = span
				due = INF
			elif due == INF:                       # not where the broadcast is, and no new track to come to
				worst = maxf(worst, absf(pos - float(on.get("at", 0.0))))
		elif due == INF:                         # (being put on the new track is a move of its own)
			seeks += int(radio.stats["seeks"]) - seeks0
			seeks0 = radio.stats["seeks"]
			worst = maxf(worst, absf((pos - last_pos) - float(now_us - last_us) / 1e6))
		elif p.playing:
			worst = maxf(worst, absf((pos - last_pos) - float(now_us - last_us) / 1e6))
		if span > due:                             # it never came to the new track
			worst = maxf(worst, maxf(TURN_SECS, absf(pos - float(on.get("at", 0.0)))))
			due = INF
		last_on = on
		last_pos = pos
		last_stream = p.stream
		last_us = now_us
	_say(seeks == 0 and worst < 0.3 and silent <= 0, "R1 the radio (%s) played %.0f s straight on: %d moves back onto the broadcast, its place in the track off the clock by at most %.2f s, %d new tracks, silent for %d samples" % [id, span, seeks, worst, changes, maxi(silent, 0)])
	me.auto_drive = null
