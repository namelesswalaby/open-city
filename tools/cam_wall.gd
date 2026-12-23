extends Node
## Test (item 715): the third-person camera never starts inside a wall.
##     -- --host --camwall          (--camwall-break: today's arm, which looks for no wall)
## The player stands on the airport's runway (flat, nothing near) and walls are made round them:
## in the open, with a shoulder to a wall, in a doorway, in a tight corner and with a wall turned
## 45 degrees across the shoulder. Each time the camera's own ball (CAM_R, less the arm's 1 cm margin)
## and the arm's start must touch no wall: a ball, not a point, so a wall at an angle is caught (run 2).
## Ends CAMWALL: PASS or FAIL.

const AT := Vector3(1262.0, 0.0, -400.0)
const SLACK := 0.01          # the spring arm's own margin
var main: Node
var me: Node
var bodies: Array = []
var fails := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	if me.cam == null:
		me.make_view()
	me.shoulder_unchecked = "--camwall-break" in OS.get_cmdline_user_args()
	me.first_person = false
	me.global_position = AT + Vector3(0, 1.0, 0)
	me.rotation.y = 0.0
	await _wait(1.0)
	var g: Vector3 = me.global_position
	await _case("open", [], g, true)
	# a shoulder to a wall: its face 0.5 m to the right
	await _case("shoulder", [_box(g + Vector3(1.0, 2, 1), Vector3(1, 6, 8))], g, false)
	# a doorway: a wall across with a 1 m gap about the player (the wall is 0.3 m thick)
	await _case("doorway", [_box(g + Vector3(2.0, 2, 0), Vector3(3, 6, 0.3)), _box(g + Vector3(-2.0, 2, 0), Vector3(3, 6, 0.3))], g, false)
	# a tight corner: a wall to the right and one close behind
	await _case("corner", [_box(g + Vector3(1.0, 2, 1), Vector3(1, 6, 8)), _box(g + Vector3(0, 2, 1.7), Vector3(6, 6, 1))], g, false)
	# a wall turned 45 degrees, its face crossing the shoulder line 0.6 m out (Codex, Crucible row 860:
	# a ray hit there left the camera 0.156 m off the face, its ball 0.064 m into it)
	var n := Vector3(1, 0, -1).normalized()
	await _case("angled", [_box(g + Vector3(0.6, 2, 0) + n * 0.15, Vector3(0.3, 6, 8), PI / 4)], g, false)
	print("CAMWALL: %s (%d failed)" % ["PASS" if fails == 0 else "FAIL", fails])
	main.quit_quietly()


func _box(center: Vector3, size: Vector3, yaw := 0.0) -> Dictionary:
	return {"at": center, "size": size, "yaw": yaw}


func _case(label: String, boxes: Array, at: Vector3, open: bool) -> void:
	for b: Node in bodies:
		b.queue_free()
	bodies.clear()
	for box: Dictionary in boxes:
		var body := StaticBody3D.new()
		var col := CollisionShape3D.new()
		var shape := BoxShape3D.new()
		shape.size = box.size
		col.shape = shape
		body.add_child(col)
		add_child(body)
		body.global_transform = Transform3D(Basis(Vector3.UP, box.yaw), box.at)
		bodies.append(body)
	me.global_position = at
	me.velocity = Vector3.ZERO
	for i in 6:
		me._update_camera()
		await get_tree().physics_frame
	var cam_at: Vector3 = me.cam.global_position
	var arm_at: Vector3 = me.arm.global_position
	var bad := ""
	if _touches(cam_at):
		bad += " camera's ball inside a wall;"
	if _touches(arm_at):
		bad += " arm starts inside a wall;"
	if open:
		var want: Vector3 = me.pivot.global_position + Vector3(0.5, 0, 3.5)
		if me.pivot.global_basis.z.distance_to(Vector3.BACK) < 0.2 and cam_at.distance_to(want) > 0.8:
			bad += " open view changed (%s, wanted near %s);" % [cam_at, want]
		if absf(me.arm.position.x - 0.5) > 0.01:
			bad += " open shoulder %.2f;" % me.arm.position.x
	print("CAMWALL %s: shoulder %.2f, camera %s%s" % [label, me.arm.position.x, cam_at, " FAIL" + bad if bad != "" else " ok"])
	if bad != "":
		fails += 1


## Does a ball the camera's size (less the arm's margin) at `p` overlap one of this case's walls?
func _touches(p: Vector3) -> bool:
	if bodies.is_empty():
		return false
	var q := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	ball.radius = me.CAM_R - SLACK
	q.shape = ball
	q.transform = Transform3D(Basis.IDENTITY, p)
	q.margin = 0.0
	for hit: Dictionary in me.get_world_3d().direct_space_state.intersect_shape(q, 8):
		if hit.collider in bodies:
			return true
	return false


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
