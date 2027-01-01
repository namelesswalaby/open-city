extends Node
## -- --host --tumble                 falls on foot, ending in TUMBLE: PASS or FAIL (n)
## -- --host --tumble=guest           T2 both ways, with --join=127.0.0.1 --tumble beside it
## In a window the host alone takes six side views of T2 in .test/tumble/.

const FLOOR := Vector3(300, 60, 300)
const Movement := preload("res://core/movement.gd")

var main: Node
var me: Node3D
var combat: Node
var failed := 0
var guest := 0
var seen: Dictionary = {}
var landed := 0
var camera: Camera3D
var shots := 0
var previous := {}
var lowest := INF
var knee := 0.0
var buried := 0.0
var jump := 0.0
var raised := 0.0
var alike := 0.0
var rising := 0.0
var measure := false
var measuring := false
var deep_at := ""
var jump_at := ""
var resting := {}
var drift := 0.0


func run(m: Node, which: String) -> void:
	process_priority = 3
	measure = OS.get_cmdline_user_args().has("--draw-bodies")
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	combat = main.combat
	Hooks.on("player_landed", func(_info): landed += 1)
	_box(FLOOR - Vector3.UP * 0.5, Vector3(140, 1, 140))
	me.global_position = FLOOR + Vector3(10, 0.1, 10)
	me.velocity = Vector3.ZERO
	if not multiplayer.is_server():
		await _wait(1.0)
		_ready_here.rpc_id(1)
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:respawn_time", 1.0)
	Rules.set_value("base:time_of_day", 13.0)
	if which == "guest":
		await _until(func(): return guest != 0 and main.players.has_node(str(guest)), 90.0)
		_say(guest != 0 and main.players.has_node(str(guest)), "a guest joined")
		if guest != 0 and main.players.has_node(str(guest)):
			await _ten(1)
			await _ten(guest)
			_end.rpc_id(guest, failed)
			await _wait(0.5)
	else:
		await _other_drops()
	_finish(failed)


func _other_drops() -> void:
	await _wait(1.0)
	_drop(FLOOR, 6.0)
	await _until(func(): return me.stance == "land", 3.0)
	await get_tree().physics_frame       # the legs take the pose on the step after landing
	var bent: bool = me.stance == "land" and me.figure.under == Movement.conf()["fall"]["land_pose"]
	await _wait(1.2)
	_say(bent and not seen.down and me.stance == "", "T1 6 m: bent=%s down=%s stance='%s'" % [bent, seen.down, me.stance])
	if DisplayServer.get_name() != "headless":
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/tumble"))
		camera = Camera3D.new()
		main.add_child(camera)
		camera.make_current()
	await _ten(1)
	if camera:
		me.cam.make_current()
		camera = null
	var city: Node = main.city
	var water := Vector3.ZERO
	for ring in range(1, 1400):
		for way in 16:
			var at := Vector3(sin(way * PI / 8.0), 0, cos(way * PI / 8.0)) * ring * 12.0
			var level: float = city.water_at(at.x, at.z)
			if level - city.height(at.x, at.z) >= 6.0:
				water = Vector3(at.x, level, at.z)
				break
		if water != Vector3.ZERO:
			break
	_drop(water, 10.0)
	await _wait(3.0)
	_say(water != Vector3.ZERO and me.stance in ["swim", "dive"] and not seen.down,
		"T3 10 m into deep water: at %s stance='%s' down=%s" % [water, me.stance, seen.down])
	Rules.set_value("base:fall_harm", 0)
	await _stand(FLOOR)
	var before: int = combat.falls["taken"]
	_drop(FLOOR, 10.0)
	await _wait(3.0)
	_say(me.is_on_floor() and not seen.down and landed == 0 and combat.falls["taken"] == before,
		"T4 10 m with the rule off: floor=%s down=%s landings=%d" % [me.is_on_floor(), seen.down, landed])
	Rules.set_value("base:fall_harm", 1)
	_drop(FLOOR, 35.0)
	await _until(func(): return me.dead, 5.0)
	var died: bool = me.dead
	await _until(func(): return not me.dead, 6.0)
	await _wait(0.5)
	_say(died and not me.dead and me.stance == "" and not me._limp.active and combat.health_of(1) == combat.max_health(),
		"T5 35 m: died=%s back=%s stance='%s' health=%.0f" % [died, not me.dead, me.stance, combat.health_of(1)])
	await _edge()


## Run along the bank, so the slope crosses the line of the run.
func _edge() -> void:
	var bank := _box(FLOOR + Vector3(0, 9, -20), Vector3(20, 1, 24))
	bank.rotation.z = deg_to_rad(40.0)
	_box(FLOOR + Vector3(0, 19.5, 6), Vector3(6, 1, 12))
	await _stand(FLOOR + Vector3(0, 20, 8))
	me.rotation.y = 0.0
	_watch(1)
	Input.action_press("sprint")
	Input.action_press("move_fwd")
	await _until(func(): return me.stance == "bail", 4.0)
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	var at: Vector3 = me.global_position
	var speed: float = -me.velocity.z
	var slope: float = me.get_floor_angle()
	await _wait(4.0)
	var slide: float = at.z - me.global_position.z
	_say(seen.down and seen.up and slope > 0.6 and speed > 1.0 and slide > 0.5 and me.is_on_floor(),
		"T6 off the edge: bank=%.0f degrees speed=%.2f slide=%.2f m up=%s" % [rad_to_deg(slope), speed, slide, seen.up])


func _ten(who: int) -> void:
	combat.heal(who)
	var before: int = combat.falls["taken"]
	if guest:
		var aside := FLOOR + Vector3(10, 0.1, 10)
		var start := FLOOR + Vector3.UP * 0.1
		_place(start if who == 1 else aside)
		_place.rpc_id(guest, aside if who == 1 else start)
	await _wait(1.0)
	_watch(who)
	if guest:
		_watch.rpc_id(guest, who)
		if who == guest:
			_drop.rpc_id(guest, FLOOR, 10.0)
	if who == 1:
		measuring = true
		_drop(FLOOR, 10.0)
	await _wait(5.7)
	if measure and not guest:
		measuring = false
		_judge_pose()
	var lost: float = combat.max_health() - combat.health_of(who)
	var hits: int = combat.falls["taken"] - before
	var name_is := "host" if who == 1 else "guest"
	_say(seen.down and seen.up and seen.time <= 4.0 and hits == 1 and lost > 0.0 and (who != 1 or landed == 1),
		"T2 %s 10 m, host saw: down=%s up=%s time=%.2f hits=%d lost=%.1f" % [name_is, seen.down, seen.up, seen.time, hits, lost])
	if guest:
		_read.rpc_id(guest)
		await _until(func(): return seen.has("guest"), 5.0)
		var report: Dictionary = seen.get("guest", {})
		if measure and report.has("pose"):
			var off: float = report.at.distance_to(seen.at)
			_say(off < 0.3 and report.pose < 0.2, "T2 %s guest place %.3f m, largest move %.3f m" % [name_is, off, report.pose])
		_say(report.get("down", false) and report.get("up", false) and report.time <= 4.0 and (who != guest or report.landed == 1),
			"T2 %s 10 m, guest saw: %s" % [name_is, report])


## Read the skin's bones after the figure has drawn them, in world space.
func _process(delta: float) -> void:
	if measure and not multiplayer.is_server() and not seen.is_empty() and seen.down and not seen.up:
		var actor: Node3D = main.players.get_node_or_null(str(seen.who))
		if actor and actor.figure and actor.figure.human:
			var drawn: Node3D = actor.figure.human
			if OS.get_cmdline_user_args().has("--tumble-break=jump") and actor._limp.active:
				var head: int = drawn.find_bone("head")
				drawn.frames[head].origin.y += 0.6
				drawn.apply_pose(drawn.frames)
			for key in drawn.design.bounds:
				var point: Vector3 = drawn.global_transform * drawn.frames[drawn.find_bone(key)].origin
				if previous.has(key):
					seen.pose = maxf(seen.pose, point.distance_to(previous[key]))
				previous[key] = point
	if not measure or not measuring or guest or not multiplayer.is_server() or seen.is_empty() or not seen.down:
		return
	var rig: Node3D = me.figure.human
	if rig == null or (seen.up and not rig.was_down and rig.rise_from.is_empty()):
		return
	var points := {}
	for key in rig.design.bounds:
		var frame: Transform3D = rig.global_transform * rig.frames[rig.find_bone(key)]
		var box: AABB = rig.design.bounds[key]
		var at := frame * box.get_center()
		points[key] = at
		if previous.has(key):
			var step := at.distance_to(previous[key])
			if step > jump:
				jump_at = "%s %.3f s" % [key, seen.time]
				jump = step
		for corner in 8:
			var depth := FLOOR.y - (frame * box.get_endpoint(corner)).y
			if depth > buried:
				deep_at = "%s %.3f s" % [key, seen.time]
				buried = depth
	previous = points
	if seen.time >= 1.65 and me.stance == "bail":
		if resting.is_empty():
			resting = points
		for key in points:
			drift = maxf(drift, (points[key] as Vector3).distance_to(resting[key]))
	if seen.time <= 0.2:
		lowest = minf(lowest, points.hips.y - FLOOR.y)
		var thigh: Basis = rig.frames[rig.find_bone("thigh_l")].basis
		var shin: Basis = rig.frames[rig.find_bone("shin_l")].basis
		knee = maxf(knee, rad_to_deg(thigh.y.angle_to(shin.y)))
	if seen.time > 0.5 and me.stance == "bail":
		if points.hand_l.y > points.upper_l.y and points.hand_r.y > points.upper_r.y:
			raised += delta
		var left: Vector3 = points.shoe_l - points.thigh_l
		var right: Vector3 = points.shoe_r - points.thigh_r
		if absf(left.length() - right.length()) < 0.02 and absf(left.y - right.y) < 0.02:
			alike += delta
	if me.stance != "bail":
		rising += delta


func _judge_pose() -> void:
	print("TUMBLE deepest %s, fastest %s" % [deep_at, jump_at])
	_say(lowest < 0.58 and knee > 55.0, "T2 fold in 0.2 s: hips %.3f m knee %.1f degrees" % [lowest, knee])
	if OS.get_cmdline_user_args().has("--tumble-stage=1"):
		return
	_say(raised < 0.1, "T2 both arms up: %.3f s" % raised)
	_say(alike < 0.3, "T2 legs alike: %.3f s" % alike)
	if OS.get_cmdline_user_args().has("--tumble-stage=2"):
		return
	_say(not resting.is_empty() and drift < 0.04, "T2 lying still: %.3f m" % drift)
	_say(buried < 0.04, "T2 under ground: %.3f m" % buried)
	_say(jump < 0.2, "T2 largest move: %.3f m" % jump)
	_say(rising >= 0.9 and rising < 1.8, "T2 getting up: %.3f s" % rising)


func _physics_process(delta: float) -> void:
	if seen.is_empty() or seen.up:
		return
	var p: Node3D = main.players.get_node_or_null(str(seen.who))
	if not p:
		return
	if p.stance == "bail" and p._limp.active and not p._limp.bodies.is_empty():
		seen.down = true
	if seen.down:
		seen.at = p.global_position
		seen.time += delta
		seen.up = p.stance == "" and not p._limp.active and not p.dead and p._bail_tip == 0.0
	if camera and shots < 6:
		camera.look_at_from_position(p.global_position + Vector3(4, 1.4, 0), p.global_position + Vector3.UP * 0.9)
		if (shots == 0 and p.stance == "fall") or (shots > 0 and seen.down and seen.time >= [0.0, 0.05, 0.32, 1.2, 2.1, 2.45][shots]):
			shots += 1
			_picture(shots)


func _picture(number: int) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://.test/tumble/%d.png" % number)


@rpc("authority", "call_remote", "reliable")
func _watch(who: int) -> void:
	seen = {"who": who, "down": false, "up": false, "time": 0.0, "pose": 0.0, "at": Vector3.ZERO}
	previous.clear()
	landed = 0


@rpc("authority", "call_remote", "reliable")
func _drop(at: Vector3, height: float) -> void:
	_watch(me.peer_id)
	me.global_position = at + Vector3.UP * height
	me.velocity = Vector3.ZERO


@rpc("authority", "call_remote", "reliable")
func _place(at: Vector3) -> void:
	me.global_position = at
	me.velocity = Vector3.ZERO


@rpc("any_peer", "call_remote", "reliable")
func _ready_here() -> void:
	guest = multiplayer.get_remote_sender_id()


@rpc("authority", "call_remote", "reliable")
func _read() -> void:
	seen["landed"] = landed
	_report.rpc_id(1, seen)


@rpc("any_peer", "call_remote", "reliable")
func _report(report: Dictionary) -> void:
	seen["guest"] = report


@rpc("authority", "call_remote", "reliable")
func _end(count: int) -> void:
	_finish(count)


func _stand(at: Vector3) -> void:
	_place(at + Vector3.UP * 0.03)
	await _wait(0.5)


func _box(at: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var block := BoxMesh.new()
	block.size = size
	mesh.mesh = block
	body.add_child(mesh)
	main.add_child(body)
	body.global_position = at
	return body


func _until(done: Callable, limit: float) -> void:
	var time := 0.0
	while time < limit and not done.call():
		await get_tree().physics_frame
		time += 1.0 / Engine.physics_ticks_per_second


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _say(ok: bool, what: String) -> void:
	print("TUMBLE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _finish(count: int) -> void:
	print("TUMBLE: %s" % ("PASS" if count == 0 else "FAIL (%d)" % count))
	get_tree().quit(0 if count == 0 else 1)
