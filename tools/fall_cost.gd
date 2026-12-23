extends Node
## Measure: what people falling cost a frame (item 687b-2). Ten people, then thirty, stand on the street by the spawn; a few times
## over, the active ragdoll (rule base:active_ragdoll) off and on by turns, they are timed standing for a second and a half, all knocked down in one step, and timed until they are up again. The same
## people, place and process, so the difference is the fall's.
##     godot --headless --fixed-fps 60 --path . tools/fall_cost.tscn -- --solo --map=base:region [--fall-n=10,30] [--fall-rule=off,on] [--fall-waves=4]
##     with a window: godot --disable-vsync --windowed --resolution 1920x1080 --path . tools/fall_cost.tscn -- (the same)
## Headless with --fixed-fps every frame is one physics step run as fast as it can: the time between frames is the
## game's own work on the main thread, with nobody's skin drawn. With a window it is the frame a player gets.
## A report, not a check: it ends with FALL_COST: DONE. Lines: phase, frames, middle, 99 in 100, worst (ms).

const RULE := "base:active_ragdoll"
const PHASES := ["standing", "let go", "falling 0-1 s", "lying", "getting up", "up again"]

var main: Node
var counts := [10, 30]
var rules := ["off", "on"]
var waves := 4
var key := ""                  # "people | rule | "
var them := []
var phase := ""
var times := {}
var _last := 0
var _first := -1


func _ready() -> void:
	process_priority = -1000
	call_deferred("run")


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	if phase != "" and _last > 0:
		(times.get_or_add(key + phase, []) as Array).append((now - _last) / 1000.0)
	_last = now


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func run() -> void:
	main = get_parent()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fall-n="):
			counts = Array(a.get_slice("=", 1).split(",")).map(func(x): return int(x))
		elif a.begins_with("--fall-waves="):
			waves = int(a.get_slice("=", 1))
		elif a.begins_with("--fall-rule="):
			rules = Array(a.get_slice("=", 1).split(","))
	get_tree().create_timer(280.0).timeout.connect(func():
		print("FALL_COST: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	Net.ui_open = false
	var me: Node3D = main.local_player()
	await _wait(2.0)
	for p in get_tree().get_nodes_in_group("npcs"):
		p.queue_free()
	var mid: Vector3 = me.global_position + Vector3(0, 0, 9)
	if DisplayServer.get_name() != "headless":
		var cam := Camera3D.new()
		main.add_child(cam)
		cam.look_at_from_position(main.ground(mid + Vector3(0, 0, -9)) + Vector3.UP * 3.0, main.ground(mid) + Vector3.UP * 0.6)
		cam.current = true
	for n in counts:
		for i in range(them.size(), n):
			var at: Vector3 = main.ground(mid + Vector3((i % 6) * 1.5 - 3.75, 0, (i / 6) * 1.5 - 3.0))
			them.append(main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at + Vector3.UP * 0.9), "path": [at], "pick": 500 + i,
				"nerve": 0.9, "temper": 0.1, "fighter": false, "armed": false, "transient": true}))
		await _wait(5.0)                    # (the square's last pieces built, the people settled)
		for w in waves:
			for rule in rules:
				Rules.set_value(RULE, rule == "on")
				key = "%d | %s | " % [n, rule]
				await _wave(me, w)
	print("FALL_COST %s" % ("no window" if DisplayServer.get_name() == "headless" else "window %s" % get_window().size))
	for n in counts:
		for rule in rules:
			for ph in PHASES:
				var t: Array = times.get("%d | %s | %s" % [n, rule, ph], [])
				t.sort()
				if not t.is_empty():
					print("FALL_COST | %d | %s | %s | %d frames | middle %.2f | 99%% %.2f | worst %.2f ms" % [n, rule, ph, t.size(), t[t.size() / 2], t[int(t.size() * 0.99)], t[-1]])
	print("FALL_COST: DONE")
	get_tree().quit()


func _wave(me: Node3D, w: int) -> void:
	them = them.filter(func(p): return is_instance_valid(p))
	phase = "standing"
	await _wait(1.5)
	phase = ""
	for i in them.size():
		me.foot_v = Vector3(0, 0, 7).rotated(Vector3.UP, TAU * i / 7.0)
		them[i]._bump_down(me)
		them[i]._bump_by = 0
	phase = "let go"
	for f in 3:                      # (asked, let go, first drawn)
		await get_tree().process_frame
	phase = "falling 0-1 s"
	await _wait(0.5)
	var powered := them.filter(func(p): return p.staggering).size()
	await _wait(0.5)
	phase = "lying"
	var down := them.filter(func(p): return p.global_basis.y.y < 0.5).size()
	await _wait(1.0)
	phase = "getting up"
	var left := 5.0
	while them.any(func(p): return p.knocked > 0.0) and left > 0.0:
		await get_tree().process_frame
		left -= get_process_delta_time()
	phase = "up again"
	await _wait(1.0)
	phase = ""
	print("FALL_COST wave %d, %s %d on powered legs after half a second, %d down after a second" % [w + 1, key, powered, down])
	await _wait(1.0)
