extends Node
## Check (item 398; walaby's 0.546 lag report, 2026-12-09 19:48: on foot at x 218 z -2341 with nothing
## loading, 19 to 27 fps, physics 21 to 128 ms with 104 to 113 bodies awake). The player stands still at a
## busy place for 30 s once its squares are built, and every half second the bodies awake are counted by
## kind (lag_recorder's own count, the one his reports show), with how many of them are not moving at all
## (awake for nothing: a body nobody touches that the engine still steps), and the frame's physics time.
##     -- --host --still --map=base:region                 (no window needed)
##     ... --still-at=X,Z     another place (218,-2341 by default)
##     ... --still-break=cars parked cars never put to sleep (core/vehicle.gd, _rest_or_not), as before item 398: ST1 and ST2 must FAIL
## The verdicts:
##   ST1 awake   the bodies awake, the most seen in the last 20 s, at most AWAKE
##   ST2 idle    of them, not moving (under 0.05 m/s and 0.05 rad/s), at most IDLE
##   ST3 physics the physics engine's and physics scripts' time, the mean of a physics step over the 30 s, at most PHYSICS_MS
##               (a step, not a frame: headless runs unthrottled, a frame with no step in it is most frames)
## Measured 2026-12-10 on the Mac, headless, at (218, -2341) before item 398: 110 awake, 39 of them parked cars
## (39 not moving), 58 walkers, 10 traffic; some 11 ms a physics step.
## Ends STILL: PASS or STILL: FAIL (n).

const AWAKE := 85              # after item 398: 71 to 75 (some 58 walkers, 10 traffic); before it 110
const IDLE := 12               # after item 398: 4 to 9 (people stopped, the houseboat); before it 41 to 47
const PHYSICS_MS := 25.0       # 11.4 ms both before item 398 and after: the parked cars were not the step's cost
const LagRecorder := preload("res://core/lag_recorder.gd")

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	var at := Vector2(218.0, -2341.0)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--still-at="):
			var xz: PackedStringArray = arg.get_slice("=", 1).split(",")
			at = Vector2(float(xz[0]), float(xz[1]))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var me: Node3D = main.local_player()
	me.global_position = main.ground(Vector3(at.x, 1.0, at.y))
	me.set("velocity", Vector3.ZERO)
	var t0 := Time.get_ticks_msec()
	await get_tree().create_timer(2.0).timeout
	while (Time.get_ticks_msec() - t0) < 90000 and (city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()) > 0:
		await get_tree().create_timer(0.5).timeout
	print("STILL at (%.0f, %.0f), squares built after %.1f s" % [at.x, at.y, (Time.get_ticks_msec() - t0) / 1000.0])
	await get_tree().create_timer(10.0).timeout       # the people and the traffic made for the place come
	var marks: Node = load("res://tools/frame_marks.gd").new()
	add_child(marks)
	var began := Time.get_ticks_msec()
	var worst_awake := 0
	var worst_idle := 0
	var sum_phys := 0.0
	var sum_steps := 0.0
	var frames := 0
	var worst_frame_phys := 0.0
	var next_sample := 0.0
	var last_kinds := {}
	while (Time.get_ticks_msec() - began) < 30000:
		await get_tree().process_frame
		if marks.frames.size() > 0:
			var f: Dictionary = marks.frames[-1]
			var p := float(f.get("physics_engine", 0.0)) + float(f.get("physics_scripts", 0.0))
			sum_phys += p
			sum_steps += float(f.get("steps", 0.0))
			worst_frame_phys = maxf(worst_frame_phys, p)
			frames += 1
		var t := (Time.get_ticks_msec() - began) / 1000.0
		if t < next_sample:
			continue
		next_sample += 0.5
		var kinds := _kinds()
		var awake := LagRecorder.bodies_awake(get_tree())
		var idle := 0
		for k in kinds:
			idle += int(kinds[k][1])
		if t >= 10.0:
			worst_awake = maxi(worst_awake, awake)
			worst_idle = maxi(worst_idle, idle)
		last_kinds = kinds
		if int(t * 2.0) % 10 == 0:
			print("STILL %4.1f s: %d awake (%d not moving): %s; people near %d" % [t, awake, idle, _told(kinds), _near("npcs", me.global_position)])
	var mean_phys := sum_phys / maxf(1.0, sum_steps)
	print("STILL %d frames, physics %.1f ms a step (worst frame %.1f), %.2f physics steps a frame; Godot's physics time %.1f ms" % [
		frames, mean_phys, worst_frame_phys, sum_steps / maxi(1, frames), Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0])
	print("STILL last count: %s" % _told(last_kinds))
	_check("ST1 bodies awake, the most in the last 20 s: %d (at most %d)" % [worst_awake, AWAKE], worst_awake <= AWAKE)
	_check("ST2 awake and not moving, the most in the last 20 s: %d (at most %d)" % [worst_idle, IDLE], worst_idle <= IDLE)
	_check("ST3 physics a step: %.1f ms (at most %.0f)" % [mean_phys, PHYSICS_MS], mean_phys <= PHYSICS_MS)
	print("STILL: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	main.quit_quietly()


## The bodies awake by kind: {kind: [awake, of them not moving]}.
func _kinds() -> Dictionary:
	var seen := {}
	var out := {}
	for g in LagRecorder.AWAKE_GROUPS:
		for b in get_tree().get_nodes_in_group(g):
			if not (b is RigidBody3D) or b.sleeping or b.freeze or seen.has(b.get_instance_id()):
				continue
			seen[b.get_instance_id()] = true
			var rb := b as RigidBody3D
			var kind := "props"
			if rb.is_in_group("vehicles"):
				if rb.get("autopilot"):
					kind = "traffic"
				elif int(rb.get("driver_id") if rb.get("driver_id") != null else 0) != 0:
					kind = "driven"
				else:
					kind = "parked cars"
			elif rb.is_in_group("npcs"):
				kind = "walkers" if rb.linear_velocity.length() > 0.3 else "people standing"
			elif rb.is_in_group("debris"):
				kind = "debris"
			if not out.has(kind):
				out[kind] = [0, 0]
			out[kind][0] += 1
			if rb.linear_velocity.length() < 0.05 and rb.angular_velocity.length() < 0.05:
				out[kind][1] += 1
	return out


func _told(kinds: Dictionary) -> String:
	var bits: Array = []
	for k in kinds:
		bits.append("%s %d (%d still)" % [k, kinds[k][0], kinds[k][1]])
	return ", ".join(bits) if not bits.is_empty() else "none"


func _near(group: String, at: Vector3) -> int:
	var n := 0
	for node in get_tree().get_nodes_in_group(group):
		if node is Node3D and (node as Node3D).global_position.distance_to(at) < 60.0:
			n += 1
	return n


func _check(what: String, ok: bool) -> void:
	print("STILL %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
