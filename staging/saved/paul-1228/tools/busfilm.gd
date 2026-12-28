extends Node
## LOCAL, never committed: a film camera for the 0.718 bus fault (the buses thrown by their dead).
## Run beside --diag0718 (which sets the scene: the roof, level seven) and Godot's movie writer:
##   --write-movie <file>.avi --fixed-fps 30 ... -- --solo --map=base:region --diag0718 ... --busfilm
## No HUD. The camera follows the "bus" with the most people aboard; when it is thrown it keeps
## the bus in frame from where it is, and holds on the place for a few seconds after it goes.
## Prints FILM lines with the frame number, so the take can be cut by time (frame / 30).

const Aboard := preload("res://core/aboard.gd")
var main: Node
var cam: Camera3D
var target: Node3D = null
var last_at := Vector3.ZERO
var lost_t := 10.0
var fire_seen := {}
var fast_seen := {}
var cam_at := Vector3.ZERO
var cam_look := Vector3.ZERO
var side := 1.0
var born := {}
var done := {}
var shot_t := 0.0
var burst_t := 0.0
var mode_t := 0.0
var last_mode := ""


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	cam = Camera3D.new()
	cam.name = "FilmCam"
	cam.fov = 60.0
	cam.far = 1500.0
	main.add_child(cam)
	cam.top_level = true
	cam_at = main.local_player().global_position + Vector3(0, 6, 12)
	cam_look = cam_at + Vector3(0, -2, -10)
	print("FILM start frame=%d" % Engine.get_frames_drawn())


func _process(delta: float) -> void:
	if cam == null:
		return
	if Engine.get_frames_drawn() % 30 == 0:
		for l in main.find_children("*", "CanvasLayer", true, false):
			(l as CanvasLayer).visible = false
	if main.get("hud") != null:
		main.hud.visible = false
	if not cam.current:
		cam.make_current()
	var police: Node = Hooks.get_node_or_null("base_police")
	if police != null and is_instance_valid(police.get("carrier")) and police.carrier.visible:
		police.carrier.visible = false      # (drawing only: the dropship and its beam are out of shot; the squad still drops)
	_pick()
	var f := Engine.get_frames_drawn()
	if is_instance_valid(target):
		var v: Vector3 = target.linear_velocity if target is RigidBody3D else Vector3.ZERO
		var at: Vector3 = target.global_position
		var id := target.get_instance_id()
		last_at = at
		lost_t = 0.0
		shot_t += delta
		var fire := int(target.get("fire")) if target.get("fire") != null else 0
		var burn_left := float(target.get("_burn_left")) if target.get("_burn_left") != null else 99.0
		if fire > 0 and fire_seen.get(id, 0) != fire:
			fire_seen[id] = fire
			print("FILM frame=%d bus=%d fire=%d aboard=%d at=%s" % [f, id, fire, _aboard(), str(at.round())])
			if fire == 2:
				burst_t = shot_t
		if v.length() > 25.0 and not fast_seen.has(id):
			fast_seen[id] = true
			print("FILM frame=%d bus=%d thrown %.0f m/s aboard=%d at=%s" % [f, id, v.length(), _aboard(), str(at.round())])
		# slow motion: the first two seconds of the throw, and from just before the burst to three seconds after
		# the timeline of one bus: the throw wide and slow, then inside among them (slow), then close
		# alongside, then wide and slow for the burst
		var mode := "wide"
		if fire != 2 and shot_t >= 2.0 and shot_t < 5.0:
			mode = "inside"
		elif fire != 2 and shot_t >= 5.0 and burn_left >= 0.8:
			mode = "window"
		var slow := shot_t < 2.0 or (fire == 1 and burn_left < 0.8) or (fire == 2 and shot_t - burst_t < 3.0)
		Engine.time_scale = 0.4 if mode == "inside" else (0.3 if slow else 1.0)
		if mode != last_mode:
			print("FILM frame=%d shot %s bus=%d" % [f, mode, id])
			last_mode = mode
			mode_t = 0.0
		mode_t += delta
		var b := target.global_basis
		var box: AABB = target.get_meta("inside", AABB(Vector3(-0.9, 0.45, -4.0), Vector3(1.8, 2.0, 8.0)))
		if mode == "inside":
			# down the aisle among them, at a slow walk, the bus's own up for up (on its side, the shot is too)
			var z0 := box.end.z - 0.5
			var zl := clampf(z0 - mode_t * 1.2, box.position.z + 1.5, z0)
			cam_at = target.global_transform * Vector3(box.get_center().x, box.position.y + 1.45, zl)
			cam_look = target.global_transform * Vector3(box.get_center().x, box.position.y + 1.1, box.position.z)
			cam.fov = 70.0
			cam.global_position = cam_at
			cam.look_at(cam_look, b.y)
			return
		if mode == "window":
			# close outside the windows, drifting along them
			# close beside it, in the world's frame (so the city stays level while the bus tumbles)
			var want := at + Vector3(7.0 * side, 2.0, 3.0)
			cam_at = cam_at.lerp(want, clampf(delta * 4.0, 0.0, 1.0)) if cam_at.distance_to(want) < 25.0 else want
			cam_look = at
			cam.fov = 55.0
		elif fire == 2:
			# after the burst: draw back slowly from where it was
			var off := cam_at - at
			cam_at = at + off.normalized() * minf(off.length() + delta * 4.0, 45.0)
			cam_look = cam_look.lerp(at + Vector3.UP * 1.5, clampf(delta * 3.0, 0.0, 1.0))
			cam.fov = 60.0
			if shot_t - burst_t > 7.0:
				done[id] = true
				target = null
				Engine.time_scale = 1.0
		elif v.length() < 25.0:
			# a chase shot: off the bus's side and a little above, eased
			var want := at + b.x * 13.0 * side + Vector3.UP * 5.0 - b.z * 4.0
			if cam_at.distance_to(want) > 80.0:
				cam_at = want
			cam_at = cam_at.lerp(want, clampf(delta * 2.0, 0.0, 1.0))
			cam_look = cam_look.lerp(at + Vector3.UP * 1.5, clampf(delta * 6.0, 0.0, 1.0))
			cam.fov = 60.0
		else:
			# thrown: the camera stays where it is and backs off if the bus comes too near, so it stays in frame
			var off := cam_at - at
			if off.length() < 18.0:
				cam_at = at + off.normalized() * 18.0
			if off.length() > 120.0:
				cam_at = at + off.normalized() * 120.0
			cam_look = cam_look.lerp(at + Vector3.UP * 1.5, clampf(delta * 6.0, 0.0, 1.0))
			cam.fov = 60.0
	else:
		lost_t += delta
		Engine.time_scale = 1.0
		if lost_t > 4.0:
			# no bus worth following: the player's own view of the street, a little wider, eased in
			var pc: Camera3D = main.local_player().get("cam")
			if pc != null:
				cam.fov = pc.fov
				cam_at = cam_at.lerp(pc.global_position, clampf(delta * 3.0, 0.0, 1.0))
				cam_look = cam_look.lerp(pc.global_position - pc.global_basis.z * 40.0, clampf(delta * 3.0, 0.0, 1.0))
	var ground: float = -INF if not is_instance_valid(target) else main.ground(Vector3(cam_at.x, 0.0, cam_at.z)).y
	cam_at.y = maxf(cam_at.y, ground + 2.0)
	cam.global_position = cam_at
	if cam_at.distance_to(cam_look) > 0.5:
		cam.look_at(cam_look, Vector3.UP)


func _pick() -> void:
	if is_instance_valid(target) and target.is_inside_tree() and not target.is_queued_for_deletion() and String(target.name) == "bus":
		return
	target = null
	var b := Aboard.find(get_tree(), "bus")
	if b == null:
		return
	var id := b.get_instance_id()
	if done.has(id):
		return
	var now := Engine.get_physics_frames() / float(Engine.physics_ticks_per_second)
	if not born.has(id):
		born[id] = now
	# only a bus with a real load that has stayed a moment: the rest are cleared within half a second
	if _aboard() >= 15 and now - float(born[id]) >= 1.0:
		target = b
		side = -side
		shot_t = 0.0
		burst_t = 0.0
		last_mode = ""
		print("FILM frame=%d chase bus=%d aboard=%d" % [Engine.get_frames_drawn(), id, _aboard()])


func _aboard() -> int:
	var n := 0
	for o in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(o) and str(o.get("aboard")) == "bus":
			n += 1
	return n
