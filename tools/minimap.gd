extends Node
## Development tool: the corner map widens with speed (core/map_view.gd, hud/minimap.json).
##     -- --host --minimap          (add --port=N beside another copy)
##     -- --host --minimap-break=jump   the easing taken away (ease 0): must FAIL "no jumps"
##     -- --host --minimap-break=stuck  the speed never read (always 0): must FAIL "in a car"
## First by hand, frame by frame at 60 a second, with speeds the tool chooses: at rest the
## view is the base; held at "zoom_full" it reaches the widest; on the way out and back it
## moves one way only and never more in a frame than the easing allows; at rest again it
## comes back to the base. Then for real: the player drives a sedan up to speed and the
## view widens; out of it and standing still, it narrows again. Ends with MINIMAP: PASS or FAIL.

const ROAD_Z := 53.5
const DT := 1.0 / 60.0

var main: Node
var failed := 0
var verdicts := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	var mv: Node = main.map_view
	var brk := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--minimap-break="):
			brk = arg.get_slice("=", 1)
	if brk == "jump":
		mv.mini_conf["ease"] = 0.0
	var conf: Dictionary = mv.mini_conf
	var base: float = mv.mini_base
	var widest: float = maxf(base, float(conf["widest"]))
	var full_at: float = float(conf["zoom_full"])
	var from_at: float = float(conf["zoom_from"])
	var ease_s: float = float(mv.MINI_DEFAULTS["ease"]) if brk == "jump" else float(conf["ease"])
	# The most a frame may move: what the easing allows across the whole range, and never
	# more than 3% of the range (so a mod that sets ease near 0 is told it jumps).
	var most: float = minf((widest - base) * (1.0 - exp(-DT / maxf(0.001, ease_s))), (widest - base) * 0.03) + 0.001
	print("MINIMAP settings: base %.0f m, widest %.0f m, from %.1f m/s, full at %.1f m/s, ease %.2f s; at most %.2f m a frame" % [base, widest, from_at, full_at, ease_s, most])
	_say(widest > base * 1.5, "the widest view is well wider than the base (%.0f m against %.0f m)" % [widest, base])

	# --- by hand ---
	mv.frozen_view = true
	mv.mini_shows = base
	for i in 180:
		mv.mini_step(0.0, DT)
	_say(absf(mv.mini_shows - base) < 0.5, "at rest the view is the base (%.1f m)" % mv.mini_shows)
	for i in 180:
		mv.mini_step(from_at * 0.9, DT)
	_say(absf(mv.mini_shows - base) < 0.5, "walking pace, below where it starts (%.1f m/s): still the base (%.1f m)" % [from_at * 0.9, mv.mini_shows])
	# What a speed asks for: never less as the speed rises, and with no step between close speeds.
	var worst_jump := 0.0
	var falls := false
	var last: float = mv.mini_wanted(0.0)
	for k in range(1, 1001):
		var w: float = mv.mini_wanted(full_at * 1.2 * k / 1000.0)
		worst_jump = maxf(worst_jump, absf(w - last))
		falls = falls or w < last - 0.001
		last = w
	_say(not falls and worst_jump < (widest - base) * 0.01, "what a speed asks for grows with it and has no step (biggest %.2f m between speeds %.3f m/s apart)" % [worst_jump, full_at * 1.2 / 1000.0])
	# Away from a standstill to flat out at once, and held there.
	var out := _ease(mv, full_at + 10.0, maxf(6.0 * ease_s, 1.0), true)
	_say(absf(mv.mini_shows - widest) < (widest - base) * 0.01, "held at %.0f m/s it reaches the widest (%.1f m, of %.0f)" % [full_at + 10.0, mv.mini_shows, widest])
	_say(out["step"] <= most and out["one_way"], "on the way out no jumps: it only grows, %.2f m a frame at most (allowed %.2f)" % [out["step"], most])
	# Back to a standstill.
	var back := _ease(mv, 0.0, maxf(6.0 * ease_s, 1.0), false)
	_say(absf(mv.mini_shows - base) < (widest - base) * 0.01, "standing again, it comes back to the base (%.1f m)" % mv.mini_shows)
	_say(back["step"] <= most and back["one_way"], "on the way back no jumps: it only narrows, %.2f m a frame at most (allowed %.2f)" % [back["step"], most])
	# A speed that rises steadily: the view follows it smoothly.
	mv.mini_shows = base
	var ramp_step := 0.0
	var ramp_down := false
	var before: float = mv.mini_shows
	for i in 240:
		mv.mini_step(full_at * 1.1 * i / 240.0, DT)
		ramp_step = maxf(ramp_step, mv.mini_shows - before)
		ramp_down = ramp_down or mv.mini_shows < before - 0.001
		before = mv.mini_shows
	_say(not ramp_down and ramp_step <= most and mv.mini_shows > base + (widest - base) * 0.5, "speeding up over 4 s it widens smoothly (%.0f m at the end, %.2f m a frame at most)" % [mv.mini_shows, ramp_step])
	mv.mini_shows = base
	mv.frozen_view = false

	# --- for real: a sedan driven up to speed ---
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(-40, 1.0, ROAD_Z - 7.0))
	await _wait(1.0)
	_say(absf(mv.mini_shows - base) < 1.0, "standing in the street, the view is the base (%.1f m)" % mv.mini_shows)
	var where: Vector3 = main.ground(Vector3(-36, 0.6, ROAD_Z))
	main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(Basis(Vector3.UP, PI * 0.5), where))
	await _wait(1.0)
	var car: Node3D = main.find_entity("base:sedan", where, 3.0)
	if car == null:
		_say(false, "a sedan could be spawned")
		_end()
		return
	mv.frozen_view = brk == "stuck"       # (broken: the view is never told the speed)
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(0.8)
	var t := 0.0
	var read_off := 0.0
	while t < 8.0 and (car.linear_velocity * Vector3(1, 0, 1)).length() < 18.0:
		me.auto_drive = Vector3(1, _straight(car), 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var said: float = 0.0 if brk == "stuck" else mv.my_speed()
		read_off = maxf(read_off, absf(said - (car.linear_velocity * Vector3(1, 0, 1)).length()))
	var fast: float = (car.linear_velocity * Vector3(1, 0, 1)).length()
	for i in 30:
		me.auto_drive = Vector3(0.6, _straight(car), 0)
		await get_tree().physics_frame
	var wide_then: float = mv.mini_shows
	var asked: float = mv.mini_wanted(fast)
	_say(read_off < 0.5, "in a car the speed read is the car's (off by %.2f m/s at most)" % read_off)
	_say(wide_then > base + (asked - base) * 0.3 and wide_then > base + 5.0, "in a car at %.1f m/s the view has widened (%.0f m; that speed asks for %.0f)" % [fast, wide_then, asked])
	me.auto_drive = Vector3(0, _straight(car), 1)
	await _wait(3.0)
	me.auto_drive = null
	me._use()
	await _wait(maxf(6.0 * ease_s, 2.0))
	_say(absf(mv.mini_shows - base) < (widest - base) * 0.02 + 1.0, "out of the car and standing, it is back to the base (%.1f m)" % mv.mini_shows)
	main.rpc_id(1, "request_remove", str(car.name))
	await _pad_map(mv)
	_end()


# The whole map on a pad (pool P16, tools/padmap.py): the left stick moves it, the triggers zoom,
# A puts the waypoint under the cross in the middle, A on it takes it away.
func _pad_map(mv: Node) -> void:
	mv.clear_waypoint()
	mv.open()
	await _wait(0.2)
	_say(mv.is_open() and mv.sheet.size.x > 10.0, "the whole map opens (its sheet %s)" % [mv.sheet.size])
	var zoom0: float = mv._zoom
	mv.pad_step(Vector2.ZERO, 1.0, 0.5)
	_say(mv._zoom > zoom0 * 1.5, "RT held half a second zooms in (%.2f to %.2f)" % [zoom0, mv._zoom])
	var mid0: Vector2 = mv._middle
	mv.pad_step(Vector2(1.0, 0.0), 0.0, 0.25)
	mv.pad_step(Vector2(0.0, 1.0), 0.0, 0.25)
	_say(mv._middle.x > mid0.x + 1.0 and mv._middle.y > mid0.y + 1.0, "the left stick moves the map right and down (%s to %s)" % [mid0, mv._middle])
	var zoom1: float = mv._zoom
	mv.pad_step(Vector2.ZERO, -1.0, 0.25)
	_say(mv._zoom < zoom1, "LT zooms out (%.2f to %.2f)" % [zoom1, mv._zoom])
	var under: Vector2 = mv.from_sheet(mv.sheet.size * 0.5)
	_pad_press(JOY_BUTTON_A)
	await _wait(0.2)
	var put: bool = mv.waypoint != null and Vector2(mv.waypoint.x, mv.waypoint.z).distance_to(under) < 1.0
	_say(put, "A puts the waypoint under the cross (%s, the cross at %s)" % [mv.waypoint, under])
	_pad_press(JOY_BUTTON_A)
	await _wait(0.2)
	_say(mv.waypoint == null, "A again, on it, takes the waypoint away (%s)" % [mv.waypoint])
	mv.close()
	_say(not mv.is_open(), "the map closes")


func _pad_press(button: JoyButton) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = button
		e.pressed = down
		e.device = 0
		Input.parse_input_event(e)
		Input.flush_buffered_events()


# Hold a speed for this long, a frame at a time; the biggest move in a frame, and whether it went one way only.
func _ease(mv: Node, speed: float, seconds: float, growing: bool) -> Dictionary:
	var step := 0.0
	var one_way := true
	var before: float = mv.mini_shows
	for i in int(seconds / DT):
		mv.mini_step(speed, DT)
		step = maxf(step, absf(mv.mini_shows - before))
		if (growing and mv.mini_shows < before - 0.001) or (not growing and mv.mini_shows > before + 0.001):
			one_way = false
		before = mv.mini_shows
	return {"step": step, "one_way": one_way}


func _straight(car: Node3D) -> float:
	return clampf((car.global_position.z - ROAD_Z) * 0.08 + car.global_basis.z.z * 1.5, -0.4, 0.4)


func _say(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		failed += 1
	print("MINIMAP %s: %s" % ["ok" if ok else "FAIL", what])


func _end() -> void:
	print("MINIMAP: %s (%d verdicts, %d failed)" % ["PASS" if failed == 0 else "FAIL", verdicts, failed])
	main.quit_quietly()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
