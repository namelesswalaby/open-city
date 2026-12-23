extends Node
## Check: a shot wall keeps the mark (item 632, core/bullet_marks.gd).
##     -- --host --bulletmarks
## A bullet fired at the ground leaves one mark, drawn here and sent to everyone; with the rule
## base:bullet_marks off it leaves none; a shot at nothing leaves none; never more than the file's
## "most" stand, the oldest going first. Ends with BULLETMARKS: PASS or FAIL.

const PISTOL := "base:pistol"

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await get_tree().create_timer(1.5).timeout
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	await get_tree().create_timer(1.0).timeout
	var marks: Node = main.bullet_marks
	var combat: Node = main.combat
	var base: Vector3 = me.global_position + Vector3(3, 0, 3)

	# a shot at the ground
	var aimed := _ground(base)
	combat.shoot(PISTOL, aimed + Vector3.UP * 3.0, aimed - Vector3.UP * 3.0, 1, [me.get_rid()])
	await get_tree().create_timer(0.6).timeout
	var sent = Net.shared.get("bullet_marks", PackedVector3Array())
	_say(marks.marks.size() == 2 and marks.shown() == 1 and sent.size() == 2,
		"a bullet on the ground leaves one mark, drawn here and sent to everyone (%d kept, %d drawn, %d sent)" % [marks.marks.size() / 2, marks.shown(), sent.size() / 2])

	# a shot at the sky
	combat.shoot(PISTOL, me.global_position + Vector3.UP * 30.0, me.global_position + Vector3.UP * 90.0, 1, [me.get_rid()])
	await get_tree().create_timer(0.1).timeout
	_say(marks.shown() == 1, "a shot at nothing leaves no mark (%d drawn)" % marks.shown())

	# the rule off
	Rules.set_value("base:bullet_marks", false)
	combat.shoot(PISTOL, aimed + Vector3.UP * 3.0 + Vector3(1, 0, 0), aimed - Vector3.UP * 3.0 + Vector3(1, 0, 0), 1, [me.get_rid()])
	Rules.set_value("base:bullet_marks", true)
	_say(marks.shown() == 1, "with the rule off a bullet leaves no mark (%d drawn)" % marks.shown())

	# the cap
	var most: int = marks.most()
	for i in most + 12:
		var p := aimed + Vector3((i % 20) * 0.4, 0, (i / 20) * 0.4)
		combat.shoot(PISTOL, p + Vector3.UP * 3.0, p - Vector3.UP * 3.0, 1, [me.get_rid()])
	await get_tree().create_timer(0.6).timeout
	_say(marks.marks.size() / 2 == most and marks.shown() == most and marks.stats["dropped"] > 0,
		"never more than the most (%d) stand, the oldest going first (%d kept, %d drawn, %d dropped)" % [most, marks.marks.size() / 2, marks.shown(), marks.stats["dropped"]])
	print("BULLETMARKS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _ground(near: Vector3) -> Vector3:
	var q := PhysicsRayQueryParameters3D.create(near + Vector3.UP * 20.0, near - Vector3.UP * 20.0)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit.position if not hit.is_empty() else near


func _say(ok: bool, what: String) -> void:
	print("BULLETMARKS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
