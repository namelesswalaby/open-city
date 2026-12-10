extends Node
## The idle camera (item 298; walaby, 2026-12-08, the lessons of three videos on older games): left
## alone for a while ("idle_after" seconds in the controls' "look", 60 in the base game), the view
## drifts round to show what is going on near you: the nearest moving car or person within
## "idle_reach" metres, turned to at "idle_turn" (per second), or a slow look round when nothing is
## moving. Any input at all (a key, a button, the mouse, a stick past its dead zone) brings it
## straight back. This machine's own player only; nothing is sent: the view is the player's alone.
## In an aircraft (item 425; walaby, 2026-12-10: "it moves so fast I cant look at the screen without
## getting dizzy") the look round goes at "idle_turn_air" (radians a second) instead, eased in over
## "idle_ease" seconds, and the turn to a subject is never faster than that.
## Made by core/player.gd make_view, a child of the player.

const Controls := preload("res://core/controls.gd")

var player: Node3D
var idle := 0.0              # seconds since the last input
var drifting := false        # the view is wandering
var focus: Node3D = null     # what it looks at, or null: a slow look round
var _pick := 0.0
var _drift_t := 0.0           # seconds the view has been wandering (the aircraft's spin eases in)
var stats := {"drifts": 0, "back": 0, "focused": 0}


func _input(event: InputEvent) -> void:
	if event is InputEventJoypadMotion and absf(event.axis_value) < 0.2:
		return
	if event is InputEventMouseMotion and event.relative.length() < 0.5:
		return
	touched()


## Something was pressed or moved: the view comes back at once.
func touched() -> void:
	idle = 0.0
	if drifting:
		drifting = false
		focus = null
		stats["back"] += 1
		if player.pivot != null:
			player.pivot.rotation.y = 0.0
		player.car_look = 0.0


func _process(delta: float) -> void:
	if player == null or player.pivot == null or player.dead or Net.ui_open:
		idle = 0.0
		return
	idle += delta
	if idle < float(Controls.look.get("idle_after", 60.0)):
		return
	if not drifting:
		drifting = true
		stats["drifts"] += 1
		_pick = 0.0
		_drift_t = 0.0
	_drift_t += delta
	_pick -= delta
	if _pick <= 0.0:
		_pick = 6.0
		focus = nearest_moving(player, float(Controls.look.get("idle_reach", 40.0)))
		if focus != null:
			stats["focused"] += 1
	var turn := float(Controls.look.get("idle_turn", 0.25))
	var now: float = player.car_look if player.vehicle != null else player.pivot.rotation.y
	var air := rate_cap(player)              # radians a second in an aircraft, 0 elsewhere
	var want := now + turn * delta * 2.0      # nothing moving: a slow look round
	if air > 0.0:
		want = now + air * delta
	if is_instance_valid(focus) and focus.is_inside_tree():
		var off: Vector3 = player.global_transform.affine_inverse() * focus.global_position
		want = atan2(-off.x, -off.z)          # (the view looks along the pivot's -Z)
		if air > 0.0:
			want = now + clampf(angle_difference(now, want), -air * delta, air * delta)
		else:
			want = lerp_angle(now, want, clampf(delta * turn * 4.0, 0.0, 1.0))
	if player.vehicle != null:
		player.car_look = wrapf(want, -PI, PI)
		player._look_idle = 0.0                 # (the car's view would swing back behind)
	else:
		player.pivot.rotation.y = wrapf(want, -PI, PI)


## The fastest the wandering view may turn now, in radians a second, for a player in an aircraft
## (eased in from 0 over "idle_ease" seconds of drifting); 0 when not in one (the old rates hold).
func rate_cap(who: Node3D) -> float:
	var v = who.get("vehicle")
	if v == null or not is_instance_valid(v):
		return 0.0
	var fly = v.get("fly")
	if not (fly is Dictionary) or (fly as Dictionary).is_empty():
		return 0.0
	var full := float(Controls.look.get("idle_turn_air", 0.08))
	var ease_s := float(Controls.look.get("idle_ease", 4.0))
	return full * (smoothstep(0.0, 1.0, _drift_t / ease_s) if ease_s > 0.0 else 1.0)


## The nearest moving vehicle or person (not `who` nor what `who` is in) within `reach` metres.
static func nearest_moving(who: Node3D, reach: float) -> Node3D:
	var best: Node3D = null
	var best_d := reach
	for group in ["vehicles", "npcs"]:
		for n in who.get_tree().get_nodes_in_group(group):
			if not (n is Node3D) or n == who or n == who.get("vehicle"):
				continue
			var d: float = n.global_position.distance_to(who.global_position)
			if d >= best_d or d < 2.0:
				continue
			var v = n.get("linear_velocity") if n is RigidBody3D else n.get("velocity")
			if v is Vector3 and (v as Vector3).length() > 0.8:
				best = n
				best_d = d
	return best
