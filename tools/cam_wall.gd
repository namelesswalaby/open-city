extends Node
## Test (item 715): the third-person camera never starts inside a wall.
##     -- --host --camwall          (--camwall-break: today's arm, which looks for no wall)
## The player stands on the airport's runway (flat, nothing near) and walls are made round them:
## in the open, with a shoulder to a wall, in a doorway and in a tight corner. Each time the
## camera and the arm's start must be outside every wall. Ends CAMWALL: PASS or FAIL.

const AT := Vector3(1262.0, 0.0, -400.0)
var main: Node
var me: Node
var walls: Array = []       # AABBs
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
	var ground: Vector3 = me.global_position
	await _case("open", [], ground, true)
	# a shoulder to a wall: its face 0.5 m to the right
	await _case("shoulder", [AABB(ground + Vector3(0.5, -1, -3), Vector3(1, 6, 8))], ground, false)
	# a doorway: a wall across with a 1 m gap about the player (the wall is 0.3 m thick)
	await _case("doorway", [AABB(ground + Vector3(0.5, -1, -0.15), Vector3(3, 6, 0.3)), AABB(ground + Vector3(-3.5, -1, -0.15), Vector3(3, 6, 0.3))], ground, false)
	# a tight corner: a wall to the right and one close behind
	await _case("corner", [AABB(ground + Vector3(0.5, -1, -3), Vector3(1, 6, 8)), AABB(ground + Vector3(-3, -1, 1.2), Vector3(6, 6, 1))], ground, false)
	print("CAMWALL: %s (%d failed)" % ["PASS" if fails == 0 else "FAIL", fails])
	main.quit_quietly()


func _case(label: String, boxes: Array, at: Vector3, open: bool) -> void:
	for b: Node in bodies:
		b.queue_free()
	bodies.clear()
	for box: AABB in boxes:
		var body := StaticBody3D.new()
		var col := CollisionShape3D.new()
		var shape := BoxShape3D.new()
		shape.size = box.size
		col.shape = shape
		body.add_child(col)
		add_child(body)
		body.global_position = box.get_center()
		bodies.append(body)
	me.global_position = at
	me.velocity = Vector3.ZERO
	for i in 6:
		me._update_camera()
		await get_tree().physics_frame
	var cam_at: Vector3 = me.cam.global_position
	var arm_at: Vector3 = me.arm.global_position
	var bad := ""
	for box: AABB in boxes:
		if box.has_point(cam_at):
			bad += " camera inside a wall;"
		if box.has_point(arm_at):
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


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
