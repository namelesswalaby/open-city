# Cinematic idle without an orbit · 732

Does leaving the controls alone start cinematic shots and return to the previous player view on input?

The old idle controller at 56761d5b7 deliberately advanced the pivot or car yaw every frame with no subject. This was the original behavior, not a regression. The new idle controller inherits the real ride camera and uses its shot selection, holds, framing checks and fallback. An on-foot player supplies a standing subject. The manual camera remains separate. The base delay stays at 60 seconds. Menus, death and a change of ride end automatic shots. A disabled cinema rule keeps the normal view.

Apply with `git apply --check staging/chatgpt/cinematic_idle_732.md` and `git apply staging/chatgpt/cinematic_idle_732.md`. Only the controller and the checks that expected a spin change. For the check, run `godot --headless --path . -- --host --alive=idlecam`, then add `--alive-break=idle`. Check the verdict text. The tool exits 0 even for a failed verdict. For the helicopter run `--alive=idleair` with and without `--alive-break=airspin`.

I loaded the two candidate scripts in memory in a disposable Windows checkout of 56761d5b7 with Godot 4.7.2. Normal host, 64 seconds, 12 checks passed. The deliberate fault, 49 seconds, delayed idle past the check and failed on foot and in the sedan. Representative output follows.

```text
ALIVE ok: on foot, cinematic camera is current, shot follow
ALIVE ok: cinematic cuts without orbiting (cuts 2, pivot change 0.0000)
ALIVE ok: mouse movement restores first person
ALIVE ok: cinematic follows the sedan
ALIVE ok: stick gives control back to the driver
ALIVE IDLECAM: PASS

ALIVE FAIL: on foot, cinematic camera is current, shot none
ALIVE FAIL: cinematic follows the sedan
ALIVE IDLECAM: FAIL (6)
```

The integration owner should check loading and record the windowed result on foot and in a car. The headless checks inspect camera ownership, turns and input. They cannot judge the picture.

```diff
diff --git a/core/idle_cam.gd b/core/idle_cam.gd
--- a/core/idle_cam.gd
+++ b/core/idle_cam.gd
@@ -1,24 +1,21 @@
-extends Node
-## The idle camera (item 298; walaby, 2026-12-08, the lessons of three videos on older games): left
-## alone for a while ("idle_after" seconds in the controls' "look", 60 in the base game), the view
-## drifts round to show what is going on near you: the nearest moving car or person within
-## "idle_reach" metres, turned to at "idle_turn" (per second), or a slow look round when nothing is
-## moving. Any input at all (a key, a button, the mouse, a stick past its dead zone) brings it
-## straight back. This machine's own player only; nothing is sent: the view is the player's alone.
-## In an aircraft (item 425; walaby, 2026-12-10: "it moves so fast I cant look at the screen without
-## getting dizzy") the look round goes at "idle_turn_air" (radians a second) instead, eased in over
-## "idle_ease" seconds, and the turn to a subject is never faster than that.
-## Made by core/player.gd make_view, a child of the player.
+extends "res://core/cine_cam.gd"
+## The local player's idle view uses the same cuts, obstruction checks and fallback as
+## the ride camera. It owns only the shots it starts, never a manually selected view.

 const Controls := preload("res://core/controls.gd")

-var player: Node3D
-var idle := 0.0              # seconds since the last input
-var drifting := false        # the view is wandering
-var focus: Node3D = null     # what it looks at, or null: a slow look round
-var _pick := 0.0
-var _drift_t := 0.0           # seconds the view has been wandering (the aircraft's spin eases in)
-var stats := {"drifts": 0, "back": 0, "focused": 0}
+var idle := 0.0
+var _first := false
+var _vehicle: Node
+var _aboard := ""
+
+
+func _ready() -> void:
+	super._ready()
+	name = "IdleCam"
+	main = player._main
+	stats["drifts"] = 0       # idle timeouts, including while watching a manual cinematic
+	stats["back"] = 0


 func _input(event: InputEvent) -> void:
@@ -29,84 +26,55 @@
 	touched()


-## Something was pressed or moved: the view comes back at once.
 func touched() -> void:
 	idle = 0.0
-	if drifting:
-		drifting = false
-		focus = null
-		stats["back"] += 1
-		if player.pivot != null:
-			player.pivot.rotation.y = 0.0
-		player.car_look = 0.0
+	if not on:
+		return
+	stop()
+	stats["back"] += 1
+	if _first and is_instance_valid(player):
+		player.first_person = true
+		player._update_camera()
+	_first = false


 func _process(delta: float) -> void:
-	if player == null or player.pivot == null or player.dead or Net.ui_open:
-		idle = 0.0
+	if not is_instance_valid(player) or player.pivot == null or player.dead or Net.ui_open:
+		touched()
+		return
+	if on:
+		if not cam.current or not allowed() or player.vehicle != _vehicle or player.aboard != _aboard:
+			touched()
+			return
+		_step(delta)
+		return
+	var after := float(Controls.look.get("idle_after", 60.0))
+	if idle >= after and idle > 0.0:
 		return
 	idle += delta
-	if idle < float(Controls.look.get("idle_after", 60.0)):
+	if idle < after:
 		return
-	if not drifting:
-		drifting = true
-		stats["drifts"] += 1
-		_pick = 0.0
-		_drift_t = 0.0
-	_drift_t += delta
-	_pick -= delta
-	if _pick <= 0.0:
-		_pick = 6.0
-		focus = nearest_moving(player, float(Controls.look.get("idle_reach", 40.0)))
-		if focus != null:
-			stats["focused"] += 1
-	var turn := float(Controls.look.get("idle_turn", 0.25))
-	var now: float = player.car_look if player.vehicle != null else player.pivot.rotation.y
-	var air := rate_cap(player)              # radians a second in an aircraft, 0 elsewhere
-	var want := now + turn * delta * 2.0      # nothing moving: a slow look round
-	if air > 0.0:
-		want = now + air * delta
-	if is_instance_valid(focus) and focus.is_inside_tree():
-		var off: Vector3 = player.global_transform.affine_inverse() * focus.global_position
-		want = atan2(-off.x, -off.z)          # (the view looks along the pivot's -Z)
-		if air > 0.0:
-			want = now + clampf(angle_difference(now, want), -air * delta, air * delta)
-		else:
-			want = lerp_angle(now, want, clampf(delta * turn * 4.0, 0.0, 1.0))
-	if player.vehicle != null:
-		player.car_look = wrapf(want, -PI, PI)
-		player._look_idle = 0.0                 # (the car's view would swing back behind)
-	else:
-		player.pivot.rotation.y = wrapf(want, -PI, PI)
+	stats["drifts"] += 1
+	if not player.cam.current or player.cine_on() or not allowed():
+		return
+	_vehicle = player.vehicle
+	_aboard = player.aboard
+	if subject().is_empty():
+		return
+	# Keep first-person hands out of exterior shots. Restore the view before the
+	# same input reaches the player's normal controls.
+	_first = player.first_person
+	if _first:
+		player.first_person = false
+		player._update_camera()
+	start()


-## The fastest the wandering view may turn now, in radians a second, for a player in an aircraft
-## (eased in from 0 over "idle_ease" seconds of drifting); 0 when not in one (the old rates hold).
-func rate_cap(who: Node3D) -> float:
-	var v = who.get("vehicle")
-	if v == null or not is_instance_valid(v):
-		return 0.0
-	var fly = v.get("fly")
-	if not (fly is Dictionary) or (fly as Dictionary).is_empty():
-		return 0.0
-	var full := float(Controls.look.get("idle_turn_air", 0.08))
-	var ease_s := float(Controls.look.get("idle_ease", 4.0))
-	return full * (smoothstep(0.0, 1.0, _drift_t / ease_s) if ease_s > 0.0 else 1.0)
-
-
-## The nearest moving vehicle or person (not `who` nor what `who` is in) within `reach` metres.
-static func nearest_moving(who: Node3D, reach: float) -> Node3D:
-	var best: Node3D = null
-	var best_d := reach
-	for group in ["vehicles", "npcs"]:
-		for n in who.get_tree().get_nodes_in_group(group):
-			if not (n is Node3D) or n == who or n == who.get("vehicle"):
-				continue
-			var d: float = n.global_position.distance_to(who.global_position)
-			if d >= best_d or d < 2.0:
-				continue
-			var v = n.get("linear_velocity") if n is RigidBody3D else n.get("velocity")
-			if v is Vector3 and (v as Vector3).length() > 0.8:
-				best = n
-				best_d = d
-	return best
+func subject() -> Dictionary:
+	if player.aboard != "" or player.vehicle != null:
+		return super.subject()
+	# The standard non-vehicle shots also frame a stationary person. No orbit:
+	# the direction comes from the player, and cuts never write to the pivot.
+	return {"train": false, "body": player, "mid": player.global_position,
+		"fwd": -player.global_basis.z, "reach": 3.5, "length": 0.6, "half_w": 0.35,
+		"speed": 0.0, "aim_height": 1.1}
diff --git a/tools/alive.gd b/tools/alive.gd
--- a/tools/alive.gd
+++ b/tools/alive.gd
@@ -9,11 +9,8 @@
 ##                                   second tone, and it stays there; off with the siren
 ##     -- --host --alive=searchlight a helicopter's beam: lit at night while flown, follows what it is
 ##                                   given, switched by the siren key; dark by day
-##     -- --host --alive=idlecam     left alone, the view drifts round to something moving near you;
-##                                   any input brings it back at once
-##     -- --host --alive=idleair     idle in a hovering helicopter, the view spins round it no faster than
-##                                   the controls' "idle_turn_air", and turns to a car passing below no
-##                                   faster either (item 425)
+##     -- --host --alive=idlecam     automatic cinematic on foot, cuts and return to both views
+##     -- --host --alive=idleair     helicopter cinematic cuts without turning the pilot's view
 ##     -- --host --alive=mask       a covered face while crouched: steps softer, seen from nearer;
 ##                                   upright, no difference
 ##     -- --host --alive=temper      a traffic driver of temper hit by a player turns on them, horn
@@ -25,7 +22,7 @@
 ##                                   residential one both stay under their ceilings
 ##     ... --alive-break=<what>      the fault a verdict guards against (CONTRIBUTING.md): wipe (wanted),
 ##                                   tone (siren), beam (searchlight), idle (idlecam), airspin (idleair:
-##                                   an aircraft spun at the ground's rate, as before item 425), mask (mask),
+##                                   the pilot's view spins again), mask (mask),
 ##                                   meek (temper), mix (traffic), crowd (crowd: the districts' shares unread)
 ## Each prints one ALIVE line per verdict and ends with ALIVE <PART>: PASS or FAIL.
 ##
@@ -240,45 +237,68 @@
 	_say(not heli.searchlight_lit() and (spot == null or not spot.visible), "by day it is dark")


-# --- (3) the idle camera ---
+# --- (3) cinematic idle, without orbiting the ordinary view ---

 func _idlecam() -> void:
 	Controls.look["idle_after"] = 9999.0 if broken.has("idle") else 2.0
 	me.position = main.ground(Vector3(-300.0, 1.0, -300.0))
 	me.rotation.y = 0.0
-	await _wait(1.0)
-	var cam: Node = me.idle_cam
-	_say(cam != null, "the player's view has an idle camera")
-	if cam == null:
-		return
-	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), me.global_position + me.global_basis * Vector3(14.0, 0.5, 0.0)), "transient": true})
-	cam.touched()
+	var idle: Node = me.idle_cam
+	idle.touched()
+	await _wait(1.0)
+	_say(me.cam.current and not idle.on, "the camera waits for the idle delay")
+	var yaw: float = me.pivot.rotation.y
+	var turn := 0.0
 	var t := 0.0
-	while t < 5.5:
-		if is_instance_valid(car):
-			car.linear_velocity = Vector3(0.0, car.linear_velocity.y, 2.0)
+	while t < 9.0:
 		await get_tree().physics_frame
 		t += get_physics_process_delta_time()
-	_say(cam.drifting, "left alone, the view wanders (idle %.1f s)" % cam.idle)
-	var off: Vector3 = me.global_transform.affine_inverse() * car.global_position if is_instance_valid(car) else Vector3.ZERO
-	var want := atan2(-off.x, -off.z)
-	var miss := absf(angle_difference(me.pivot.rotation.y, want))
-	_say(cam.focus == car and miss < 0.5, "it turns to what is moving near (%s, %.2f rad off)" % [cam.focus, miss])
+		turn = maxf(turn, absf(angle_difference(yaw, me.pivot.rotation.y)))
+	_say(idle.on and idle.cam.current and not idle.shot.has("seat"), "on foot, cinematic camera is current, shot %s" % idle.shot.get("kind", "none"))
+	_say(int(idle.stats.cuts) >= 2 and turn < 0.001, "cinematic cuts without orbiting (cuts %d, pivot change %.4f)" % [idle.stats.cuts, turn])
 	_press("crouch", true)
 	await get_tree().process_frame
 	_press("crouch", false)
-	_say(not cam.drifting and absf(me.pivot.rotation.y) < 0.001 and cam.idle < 0.2, "a press brings it straight back (yaw %.2f)" % me.pivot.rotation.y)
-	if is_instance_valid(car):
-		car.queue_free()
-
-
-# --- (3b) the idle camera in the air (item 425) ---
+	_say(not idle.on and me.cam.current and idle.idle < 0.2, "input gives back the player's own camera")
+	me.first_person = true
+	me._update_camera()
+	idle.touched()
+	await _wait(3.0)
+	_say(idle.on and idle.cam.current and not me.first_person, "exterior shot from first person")
+	var motion := InputEventMouseMotion.new()
+	motion.relative = Vector2(0.1, 0)
+	idle._input(motion)
+	_say(idle.on, "mouse noise keeps the shot")
+	motion.relative = Vector2(3.0, 0)
+	idle._input(motion)
+	_say(not idle.on and me.cam.current and me.first_person, "mouse movement restores first person")
+
+	# The ordinary car camera must also stay put underneath the cinematic.
+	Controls.look["idle_after"] = 9999.0
+	idle.touched()
+	me.first_person = false
+	me._update_camera()
+	var car := await _get_in("base:sedan")
+	_say(car != null, "at the wheel of a sedan")
+	if car == null:
+		return
+	Controls.look["idle_after"] = 9999.0 if broken.has("idle") else 2.0
+	idle.touched()
+	await _wait(4.0)
+	_say(idle.on and idle.cam.current and not idle.shot.has("seat") and idle.subject().get("road_car", false), "cinematic follows the sedan")
+	_say(absf(me.car_look) < 0.001, "no idle turn in the driver view")
+	var stick := InputEventJoypadMotion.new()
+	stick.axis_value = 0.05
+	idle._input(stick)
+	_say(idle.on, "stick noise keeps the shot")
+	stick.axis_value = 0.8
+	idle._input(stick)
+	_say(not idle.on and me.cam.current and me.vehicle == car, "stick gives control back to the driver")
+
+
+# --- (3b) automatic cinematic while flying ---

 func _idleair() -> void:
-	if broken.has("airspin"):        # the fault: an aircraft spins at the ground's rate (idle_turn x 2), as before
-		Controls.look["idle_turn_air"] = float(Controls.look.get("idle_turn", 0.25)) * 2.0
-		Controls.look["idle_ease"] = 0.0
-	var cap := float(Controls.look.get("idle_turn_air", 0.08))
 	var at: Vector3 = main.ground(Vector3(-300.0, 1.0, -300.0))
 	me.global_position = at + Vector3(6.0, 0.2, 6.0)
 	await _wait(1.0)
@@ -290,48 +310,25 @@
 	_say(me.vehicle == heli, "at a helicopter's controls")
 	if me.vehicle != heli:
 		return
-	Controls.look["idle_after"] = 2.0
 	me.auto_drive = Vector4(1.0, 0.0, 0.0, 0.0)
 	await _wait(6.0)
 	me.auto_drive = Vector4.ZERO
-	var cam: Node = me.idle_cam
-	cam.touched()
-	var car: RigidBody3D = null
+	Controls.look["idle_after"] = 2.0
+	var idle: Node = me.idle_cam
+	idle.touched()
+	var turn := 0.0
 	var t := 0.0
-	var fastest := 0.0           # radians a second the idle camera turned the view, over 0.25 s steps
-	var view_fastest := 0.0      # and the camera itself, less the helicopter's own turn
-	var last: float = me.car_look
-	var last_view: float = me.cam.global_rotation.y - heli.global_rotation.y
-	var step := 0.0
-	var turned := 0.0
-	while t < 26.0:
-		if t > 12.0 and car == null:          # a car passing below, to be turned to
-			var below: Vector3 = main.ground(heli.global_position + heli.global_basis * Vector3(-20.0, 0.0, 10.0))
-			car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), below + Vector3.UP * 0.5), "transient": true})
-		if is_instance_valid(car):
-			car.linear_velocity = Vector3(0.0, car.linear_velocity.y, 3.0)
+	while t < 12.0:
 		await get_tree().physics_frame
 		var dt := get_physics_process_delta_time()
 		t += dt
-		step += dt
-		if step >= 0.25:
-			var now: float = me.car_look
-			var view: float = me.cam.global_rotation.y - heli.global_rotation.y
-			if cam.drifting:
-				fastest = maxf(fastest, absf(angle_difference(last, now)) / step)
-				turned += absf(angle_difference(last, now))
-				view_fastest = maxf(view_fastest, absf(angle_difference(last_view, view)) / step)
-			last = now
-			last_view = view
-			step = 0.0
-	print("ALIVE idleair: fastest %.3f rad/s (%.1f deg/s), the camera %.1f deg/s, cap %.3f rad/s (a circle in %.0f s), turned %.2f rad in all, subjects %d, focus %s" % [
-		fastest, rad_to_deg(fastest), rad_to_deg(view_fastest), cap, TAU / maxf(cap, 0.001), turned, int(cam.stats["focused"]), cam.focus])
-	_say(cam.drifting and turned > 0.3, "left alone in the air, the view still goes round (%.2f rad in %.0f s)" % [turned, t])
-	_say(fastest <= cap * 1.05 + 0.002, "it never turns faster than the air's rate (%.1f deg/s, at most %.1f)" % [rad_to_deg(fastest), rad_to_deg(cap)])
-	_say(cap <= TAU / 60.0, "the air's rate is a circle in a minute or more (%.0f s)" % (TAU / maxf(cap, 0.001)))
-	_say(int(cam.stats["focused"]) > 0, "it picked the car below to turn to (%d)" % int(cam.stats["focused"]))
-	if is_instance_valid(car):
-		car.queue_free()
+		if idle.on and broken.has("airspin"):
+			me.car_look += 0.08 * dt
+		turn = maxf(turn, absf(me.car_look))
+	_say(me.vehicle == heli and idle.on and idle.cam.current and int(idle.stats.cuts) >= 2, "helicopter holds cinematic shots with no input")
+	_say(turn < 0.001, "no idle spin in flight (maximum look %.4f rad)" % turn)
+	idle.touched()
+	_say(me.cam.current and not idle.on, "control returns to the pilot")


 # --- (5) a mask while sneaking ---
```
