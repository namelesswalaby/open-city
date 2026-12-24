extends SceneTree
## Measurement, no verdict: which physics steps on the host take 12 ms or more of script, what is in them, and which frames are slow.
##   LONG_STEPS=stand|drive|swap|frames|warm [LONG_SECS=240] [LONG_BEAMS=own] [LONG_HAND=all] godot --path . -s res://tools/long_steps.gd -- --host --map=base:region
## It is asked by the environment, not by a switch, because an unknown switch makes every kept square stale. In a window: a headless run
## does not draw, and some of the dearest work is only there with a graphics card.
## stand: at Main and Sixth in Oxgate. drive: carried through the town at 14 m/s, not in a car (the streets and the loader see the same).
## swap: at the corner, three people taken away every second, as tools/body_shapes.gd does. warm: only until the kept squares are made.
## frames: stands there too, but reads only the clock once a frame: no timers, no look through the tree. It is the check on the others.
## LONG_BEAMS=own: every headlight beam with its own mesh, read back from the card, as before 2026-12-24.
## LONG_HAND=all: the look for far cars to hand over goes through all of them, as before 2026-12-24 (core/far_crowd.gd).
## Prints LONG lines. "a car made in this step": core/made_clock.gd, on only here, times each Main.spawn_entity; what was made since the
## step before is that step's. A long step is 12 ms or more of all scripts' _physics_process together; a slow frame is 25 ms or more
## from one frame to the next, with the screen's rhythm (vsync) off.
const Clock := preload("res://core/made_clock.gd")
const CORNER := Vector2(-7262, 7962)
const ROUND := [Vector2(-7262, 7962), Vector2(-6600, 7920), Vector2(-6200, 7700), Vector2(-7000, 7750)]
const LONG := 12.0

class Split extends "res://tools/step_systems.gd":
	var looked := false           # its own look through the whole tree for new nodes took place in this step: 17 ms, not the game's
	var look_ms: Array = []
	func _look() -> void:
		var t := Time.get_ticks_usec()
		super()
		looked = true
		look_ms.append((Time.get_ticks_usec() - t) / 1000.0)
	var ended := 0
	var deferred := 0
	func _mark(i: int, now: int) -> void:
		super(i, now)
		if i < 0:
			ended = Time.get_ticks_usec()
			_late.call_deferred()
	func _late() -> void:
		deferred = Time.get_ticks_usec()
	func _key(n: Node) -> String:
		var k: String = super(n)
		if k != "vehicle.gd":
			return k
		return "vehicle.gd traffic" if n.autopilot else "vehicle.gd others"

var main: Node
var lights: GDScript           # core/car_lights.gd (loaded once the game stands: this script is read before the autoloads are there)
var sys: Node
var amb: Node
var me: Node3D
var how := "stand"
var secs := 240.0
var steps: Array = []          # one a step: {ms, parts, made, keep, drive, whole, city}
var keep_was := 0.0
var drive_was := 0.0
var going := false
var leg := 0
var gone := 0.0
var step_from := 0
var in_frame := 0
var frames: Array = []


func _initialize() -> void:
	how = OS.get_environment("LONG_STEPS") if OS.has_environment("LONG_STEPS") else "stand"
	secs = float(OS.get_environment("LONG_SECS")) if OS.has_environment("LONG_SECS") else 240.0
	change_scene_to_file("res://core/main.tscn")
	_go()


func _wait(s: float) -> void:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < s * 1000.0:
		await process_frame


func _waiting() -> int:
	var c: Node = main.city
	return c._to_build.size() + c._to_wake.size() + c._stamp_out.size() + c._heights_jobs.size()


func _go() -> void:
	while main == null or not main.get("in_game") or main.local_player() == null:
		await physics_frame
		main = current_scene
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	lights = load("res://core/car_lights.gd")
	lights.break_own = OS.get_environment("LONG_BEAMS") == "own"
	main.far_crowd.hand_all = OS.get_environment("LONG_HAND") == "all"
	main.lag_recorder.folder = ""
	main.lag_recorder.break_top = true
	amb = root.get_node("Hooks").get_node("base_ambient")
	me = main.local_player()
	var city: Node = main.city
	me.teleport.rpc_id(1, Vector3(CORNER.x, maxf(city.height(CORNER.x, CORNER.y), 0.0) + 1.0, CORNER.y))
	var t0 := Time.get_ticks_msec()
	var calm := 0
	var idle_was := -1
	while (calm < 10 or Time.get_ticks_msec() - t0 < 45000) and Time.get_ticks_msec() - t0 < 700000:
		await _wait(1.0)
		var idle: int = int(city.bake_ahead.stats.get("idle_done", 0)) if city.bake_ahead != null else 0
		calm = calm + 1 if _waiting() == 0 and idle == idle_was else 0
		idle_was = idle
	print("LONG %s settled after %.0f s, calm %d; version %s, %s, guests %d" % [how, (Time.get_ticks_msec() - t0) / 1000.0, calm, ProjectSettings.get_setting("application/config/version"), DisplayServer.get_name(), main.multiplayer.get_peers().size()])
	if how == "warm":
		main.quit_quietly()
		return
	if how == "frames":
		await _bare()
		main.quit_quietly()
		return
	sys = Split.new()
	sys.look_steps = 300           # (every 5 s; at its usual 30 the look itself was nearly every slow frame there was)
	sys.slow_ms = 0.001            # every step is read, and let go here
	main.add_child(sys)
	await _wait(1.0)
	sys.reset()
	Clock.made.clear()
	main.far_crowd.stats["hand_usec"] = 0
	main.far_crowd.stats["hand_looks"] = 0
	keep_was = float(amb.stats.get("keep_ms", 0.0))
	drive_was = float(amb.stats.get("drive_ms", 0.0))
	Clock.on = true
	going = true
	physics_frame.connect(_step)
	process_frame.connect(_frame)
	var start := Time.get_ticks_msec()
	var last_swap := start
	while Time.get_ticks_msec() - start < secs * 1000.0:
		await process_frame
		if how == "swap" and Time.get_ticks_msec() - last_swap > 1000:
			last_swap = Time.get_ticks_msec()
			_take_away()
	going = false
	physics_frame.disconnect(_step)
	process_frame.disconnect(_frame)
	_tell()
	main.quit_quietly()


func _bare() -> void:
	await _wait(1.0)
	var start := Time.get_ticks_usec()
	var was := start
	while was - start < secs * 1000000.0:
		await process_frame
		var now := Time.get_ticks_usec()
		frames.append((now - was) / 1000.0)
		was = now
	print("LONG frames FRAMES %d in %.0f s, nothing timed but the frames: middle %.2f, p99 %.1f, longest %.1f ms; 25 ms or more: %d" % [frames.size(), secs, _mid(frames), _mid(frames, 0.99), _mid(frames, 1.0), frames.filter(func(f): return f >= 25.0).size()])


func _take_away() -> void:
	var n := 0
	for w: Dictionary in amb.walkers:
		if n < 3 and is_instance_valid(w["node"]) and not w["node"].is_queued_for_deletion():
			w["node"].queue_free()
			n += 1


## The step before this one is read (its clocks are closed now); then the player is carried on.
func _step() -> void:
	if not sys.slow.is_empty():
		var s: Dictionary = sys.slow[-1]
		sys.slow.clear()
		var keep := float(amb.stats.get("keep_ms", 0.0)) - keep_was
		steps.append({"ms": s["ms"], "parts": s["parts"], "made": Clock.made.duplicate(), "keep": keep, "keep_parts": amb.stats.get("keep_parts", {}).duplicate() if keep > 0.0 else {},
				"drive": float(amb.stats.get("drive_ms", 0.0)) - drive_was, "whole": 0.0,
				"city": ", ".join(main.city.frame_log) if Engine.get_process_frames() - main.city.frame_logged <= 1 else ""})
	else:
		steps.append({"ms": 0.0, "odd": true})
	Clock.made.clear()
	keep_was = float(amb.stats.get("keep_ms", 0.0))
	drive_was = float(amb.stats.get("drive_ms", 0.0))
	if how == "drive":
		var a: Vector2 = ROUND[leg]
		var b: Vector2 = ROUND[(leg + 1) % ROUND.size()]
		gone += 14.0 / Engine.physics_ticks_per_second
		var p := a.lerp(b, minf(1.0, gone / a.distance_to(b)))
		me.global_position = Vector3(p.x, main.city.height(p.x, p.y) + 1.0, p.y)
		me.velocity = Vector3.ZERO
		me.rotation.y = atan2(-(b - a).x, -(b - a).y)
		if gone >= a.distance_to(b):
			leg = (leg + 1) % ROUND.size()
			gone = 0.0
	in_frame += 1
	step_from = Time.get_ticks_usec()


## After the frame's steps: one step in the frame gives that step whole, the engine's own solid work with it.
var frame_from := 0
var own_frames := 0
var wholes: Array = []
var tails: Array = []
var nodes_was := 0
func _frame() -> void:
	var now := Time.get_ticks_usec()
	if in_frame == 1 and sys.ended > step_from:
		var after: float = (now - sys.ended) / 1000.0
		var nodes := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
		if after >= 8.0:
			tails.append([after, (sys.deferred - sys.ended) / 1000.0, (now - sys.deferred) / 1000.0, nodes - nodes_was, ", ".join(main.city.frame_log) if Engine.get_process_frames() - main.city.frame_logged <= 1 else "", (now - frame_from) / 1000.0, steps.size() / 60.0])
		nodes_was = nodes
	if in_frame == 1 and not sys.looked:
		wholes.append([(now - step_from) / 1000.0, steps.size()])      # (the step that is read next)
	if sys.looked:
		own_frames += 1
	elif frame_from > 0:
		frames.append((now - frame_from) / 1000.0)
	sys.looked = false
	frame_from = now
	in_frame = 0


func _sum(d: Dictionary) -> float:
	var t := 0.0
	for k in d:
		t += d[k]
	return t


func _car(what: String) -> bool:
	return _mods().defs.get(what, {}).get("kind", "") == "vehicle"


func _mods() -> Node:
	return root.get_node("Mods")


func _mid(a: Array, at := 0.5) -> float:
	if a.is_empty():
		return 0.0
	a.sort()
	return a[mini(a.size() - 1, int(a.size() * at))]


func _tell() -> void:
	var good: Array = steps.filter(func(s): return not s.has("odd"))
	var all: Array = good.map(func(s): return s["ms"])
	var long: Array = good.filter(func(s): return s["ms"] >= LONG)
	print("LONG %s STEPS %d in %.0f s (%d not read); script mean %.2f, middle %.2f, p95 %.2f, p99 %.2f, longest %.1f ms; 12 ms or more: %d, %.1f a minute" % [how, good.size(), secs, steps.size() - good.size(),
			all.reduce(func(a, b): return a + b, 0.0) / maxi(1, all.size()), _mid(all), _mid(all, 0.95), _mid(all, 0.99), all[-1], long.size(), long.size() / (good.size() / 3600.0)])
	var w: Array = wholes.map(func(x): return x[0])
	var eng: Array = []
	for x in wholes:
		if x[1] < steps.size() and not steps[x[1]].has("odd"):
			eng.append(x[0] - steps[x[1]]["ms"])
	print("LONG %s WHOLE STEP (scripts and the engine's solids, frames of one step, %d): middle %.2f, p99 %.2f; the engine's share: middle %.2f, p99 %.2f ms" % [how, w.size(), _mid(w), _mid(w, 0.99), _mid(eng), _mid(eng, 0.99)])
	print("LONG %s FRAMES %d: middle %.2f, p99 %.1f, longest %.1f ms; 25 ms or more: %d (%d frames left out: this tool's own look for new nodes was in them, %.0f ms each)" % [how, frames.size(), _mid(frames), _mid(frames, 0.99), frames[-1], frames.filter(func(f): return f >= 25.0).size(), own_frames, _mid(sys.look_ms)])
	print("LONG %s TAILS: %d steps with 8 ms or more after the scripts, before the frame goes on" % [how, tails.size()])
	for t in tails.slice(0, 60):
		print("LONG %s TAIL %.1f ms: deferred calls %.1f, freeing and the engine's solids %.1f; nodes %+d; at %.2f s; the frame before it took %.1f; city %s" % [how, t[0], t[1], t[2], t[3], t[6], t[5], str(t[4]).left(80)])
	# the steady step, by script
	var mids := {}
	for s in good:
		for k in s["parts"]:
			if not mids.has(k):
				mids[k] = []
			mids[k].append(s["parts"][k] / 1000.0)
	var drives: Array = good.map(func(s): return s["drive"])
	var row: Array = []
	for k in mids:
		mids[k] = _mid(mids[k])
		row.append([k, mids[k]])
	row.sort_custom(func(a, b): return a[1] > b[1])
	print("LONG %s STEADY, the middle step by script: %s; of ambient.gd its driving %.2f" % [how, ", ".join(row.slice(0, 9).map(func(q): return "%s %.2f" % q)), _mid(drives)])
	# what is in the long ones
	var groups := {}
	var would := {"no cars": 0, "no people": 0, "no cars or people": 0, "no keeping besides": 0}
	for s in long:
		var car := 0.0
		var person := 0.0
		var other := 0.0
		var names: Array = []
		for m in s["made"]:
			var u: float = m[1] / 1000.0
			names.append("%s %.1f" % [m[0], u])
			if _car(m[0]):
				car += u
			elif _mods().defs.get(m[0], {}).get("kind", "") == "npc":
				person += u
			else:
				other += u
		var g := ("a car made" if car > 0.0 else "") + (" and " if car > 0.0 and person > 0.0 else "") + ("a person made" if person > 0.0 else "") + (" thing made" if other > 0.0 else "")
		if g == "":
			g = "nothing made"
		var extra: Array = []
		for k in s["parts"]:
			var x: float = s["parts"][k] / 1000.0 - float(mids.get(k, 0.0))
			extra.append([k, x])
		extra.sort_custom(func(a, b): return a[1] > b[1])
		if g == "nothing made":
			g += ", most over its middle: " + extra[0][0]
		if not groups.has(g):
			groups[g] = {"n": 0, "ms": 0.0, "car": 0.0, "person": 0.0, "other": 0.0, "keep": 0.0, "drive": 0.0, "amb": 0.0}
		var q: Dictionary = groups[g]
		q["n"] += 1
		q["ms"] += s["ms"]
		q["car"] += car
		q["person"] += person
		q["other"] += other
		q["keep"] += s["keep"]
		q["drive"] += s["drive"]
		q["amb"] += s["parts"].get("ambient.gd", 0) / 1000.0
		if s["ms"] - car < LONG:
			would["no cars"] += 1
		if s["ms"] - person < LONG:
			would["no people"] += 1
		if s["ms"] - car - person < LONG:
			would["no cars or people"] += 1
		if s["ms"] - maxf(s["keep"], 0.0) - person < LONG:
			would["no keeping besides"] += 1
		var kp: Array = []
		for k in s["keep_parts"]:
			kp.append([k, s["keep_parts"][k] / 1000.0])
		kp.sort_custom(func(a, b): return a[1] > b[1])
		print("LONG %s STEP %.1f ms: over the middle: %s | made: %s | driving %.1f, the half-second keeping %.1f (%s) | city: %s" % [how, s["ms"], ", ".join(extra.slice(0, 3).map(func(e): return "%s +%.1f" % e)),
				", ".join(names) if not names.is_empty() else "nothing", s["drive"], s["keep"], ", ".join(kp.slice(0, 3).map(func(e): return "%s %.1f" % e)), str(s["city"]).left(160)])
	for g in groups:
		var q: Dictionary = groups[g]
		print("LONG %s GROUP %s: %d steps, %.1f ms the mean; in it cars' making %.1f, people's %.1f, things' %.1f; the half-second keeping in all %.1f; driving %.1f; ambient.gd in all %.1f" % [how, g, q["n"], q["ms"] / q["n"], q["car"] / q["n"],
				q["person"] / q["n"], q["other"] / q["n"], q["keep"] / q["n"], q["drive"] / q["n"], q["amb"] / q["n"]])
	print("LONG %s UNDER 12 IF nothing of that kind had been made in the step: %s of %d" % [how, would, long.size()])
	# everything made, by kind and part, long step or not
	var kinds := {}
	for s in good:
		for m in s["made"]:
			var kind := "cars" if _car(m[0]) else ("people" if _mods().defs.get(m[0], {}).get("kind", "") == "npc" else "things")
			for key in [kind, str(m[0])]:
				if not kinds.has(key):
					kinds[key] = {"all": [], "parts": {}, "long": 0}
				kinds[key]["all"].append(m[1] / 1000.0)
				for p in m[2]:
					kinds[key]["parts"][p] = float(kinds[key]["parts"].get(p, 0.0)) + m[2][p] / 1000.0
				if s["ms"] >= LONG:
					kinds[key]["long"] += 1
	for key in kinds:
		var d: Dictionary = kinds[key]
		var c: int = d["all"].size()
		var ps: Array = []
		for p in d["parts"]:
			ps.append([p, d["parts"][p] / c])
		ps.sort_custom(func(a, b): return a[1] > b[1])
		var mean: float = d["all"].reduce(func(a, b): return a + b, 0.0) / c
		print("LONG %s MADE %s: %d, %.2f ms the mean, middle %.2f, longest %.1f; %d of them in a long step; by part: %s" % [how, key, c, mean, _mid(d["all"]), d["all"][-1], d["long"], ", ".join(ps.map(func(e): return "%s %.2f" % e))])
	var kept: Array = good.filter(func(s): return s["keep"] > 0.0)
	var kps := {}
	for s in kept:
		for k in s["keep_parts"]:
			var name: String = str(k).get_slice(" (", 0)
			kps[name] = float(kps.get(name, 0.0)) + s["keep_parts"][k] / 1000.0
	var kr: Array = []
	for k in kps:
		kr.append([k, kps[k] / maxi(1, kept.size())])
	kr.sort_custom(func(a, b): return a[1] > b[1])
	print("LONG %s KEEPING, %d times, %.2f ms the mean: %s" % [how, kept.size(), kept.map(func(s): return s["keep"]).reduce(func(a, b): return a + b, 0.0) / maxi(1, kept.size()), ", ".join(kr.map(func(e): return "%s %.2f" % e))])
	var fs: Dictionary = main.far_crowd.stats
	print("LONG %s HAND, the look for far cars to hand over: %d times, %.2f ms each; %d handed over since the game began" % [how, int(fs.get("hand_looks", 0)), int(fs.get("hand_usec", 0)) / 1000.0 / maxi(1, int(fs.get("hand_looks", 0))), int(amb.stats.get("handed_over", 0))])
	print("LONG %s STREET: %s cars wanted, %d out at the end; meshes read back from the card for beams: %d" % [how, amb.stats.get("cars_by_hour"), amb.cars.size(), lights.read_back])
	print("LONG %s DONE" % how)
