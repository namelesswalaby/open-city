extends Node
## Rendered check (perf/overnight): core/figure.gd leaves a plain walker well out of the camera's view unposed, keeps the
## time, and poses it again the frame it comes into view, the time given back. Solo region, in a window:
##     godot --path . --disable-vsync --audio-driver Dummy res://tools/figure_cull.tscn -- --solo --map=base:region --no-capture
## Verdicts: FIGURECULL: PASS, or FAIL saying which. --figure-cull-off (figure.gd's own switch: everyone posed) must FAIL:
## nobody is ever left unposed.
const Weather := preload("res://core/weather.gd")
var main: Node
var cam := Camera3D.new()
var failed := false


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("FIGURECULL: a window is needed (a headless run poses nobody)")
		get_tree().quit(2)
		return
	Net.no_capture = true
	call_deferred("run")


func check(ok: bool, what: String) -> void:
	if not ok:
		print("FIGURECULL FAIL ", what)
		failed = true


func frames(n: int) -> void:
	for i in n:
		await RenderingServer.frame_post_draw


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var me: Node3D = main.local_player()
	var at := me.global_position + Vector3(6, 0, 0)
	var origin := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
	var walker: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), origin),
		"path": [origin, origin + Vector3.FORWARD * 40.0], "pick": 3, "nerve": 0.97, "temper": 0.1, "fighter": false,
		"armed": false, "transient": true})
	await frames(30)
	var f = walker.figure if walker != null else null
	check(f != null and f.human != null, "a walker with a human rig")
	if failed:
		_end()
		return
	add_child(cam)
	cam.current = true
	# In view: posed every frame, nothing kept.
	cam.look_at_from_position(f.global_position + Vector3(0, 1.6, 6), f.global_position + Vector3.UP)
	await frames(10)
	check(f._unseen == 0.0, "in view, posed every frame (kept %.3f s)" % f._unseen)
	# Looking the other way, 30 m off: left unposed, the time kept, the pose itself still.
	cam.look_at_from_position(f.global_position + Vector3(0, 1.6, 30), f.global_position + Vector3(0, 1.6, 60))
	await frames(3)
	var before: Transform3D = f.human.get_bone_pose(3)
	var dist_before: float = f.human.distance
	await frames(12)
	var kept: float = f._unseen
	check(kept > 0.05, "out of view, left unposed with its time kept (kept %.3f s)" % kept)
	check(f.human.get_bone_pose(3).is_equal_approx(before) or kept == 0.0, "out of view, the pose not worked out")
	# Back in view: posed at once, the kept time given to it.
	cam.look_at_from_position(f.global_position + Vector3(0, 1.6, 6), f.global_position + Vector3.UP)
	await frames(2)
	check(f._unseen == 0.0, "back in view, posed with the time given back (still kept %.3f s)" % f._unseen)
	print("FIGURECULL: kept %.3f s out of view; stride %.3f -> %.3f m" % [kept, dist_before, f.human.distance])
	_end()


func _end() -> void:
	print("FIGURECULL: FAIL" if failed else "FIGURECULL: PASS")
	main.quit_quietly(1 if failed else 0)
