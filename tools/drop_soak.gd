extends "res://tools/lockdown.gd"
## Rendered level-seven endurance check. See the testing catalog.
## Count live officers separately from corpses and the police's retiring units.
var rounds := 12
var per_phase := {}
var last_frame := 0
var high := 0
var releases := 0
var deployed := 0
var loaded_flights := 0
var shots := 0
var blasts := 0
var arrivals := 0
var lost_frames := 0
var peak_gap := 0.0
var worst_shot := 0.0
var began := 0.0
var previous := ""
var root_ref: WeakRef
var roots_left := []
var recording := false
var max_mechs := 0
var carrier_ref: WeakRef


func _ready() -> void:
	Net.no_capture = true
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--drop-rounds="):
			rounds = clampi(int(arg.get_slice("=", 1)), 1, 500)
	call_deferred("_play")


func _process(_dt: float) -> void:
	if not recording:
		return
	var now := Time.get_ticks_usec()
	var ship: Dictionary = cops.ships.get(1, {})
	var phase: String = ship.get("phase", "street")
	if is_instance_valid(cops.carrier):
		if carrier_ref == null:
			carrier_ref = weakref(cops.carrier)
		elif carrier_ref.get_ref() != cops.carrier:
			_say(false, "carrier replaced during a continuous pursuit")
	if last_frame > 0:
		var ms := (now - last_frame) / 1000.0
		if not per_phase.has(phase):
			per_phase[phase] = []
		per_phase[phase].append(ms)
		if ms > 250:
			lost_frames += 1
			if lost_frames <= 10:
				print("SOAK slow ", phase, " ", snappedf(ms, 0.1), " ms at ", snappedf(_now() - began, .1), " s")
	last_frame = now
	# A hover may find no legal ground. Count only deployments, including
	# top-ups, and reject any officers put down outside a ship's hover.
	var put := int(cops.stats.get("squad_put", 0))
	if put > deployed:
		if phase != "hover":
			_say(false, "officers deployed without a hovering ship")
		loaded_flights += 1
		deployed = put
	if phase == previous:
		return
	if phase == "approach":
		arrivals += 1
		root_ref = weakref(ship.root)
		roots_left.append(root_ref)
	elif phase == "hover":
		releases += 1
		if previous != "approach" or not root_ref or root_ref.get_ref() != ship.root:
			_say(false, "release without its approach")
	elif phase == "exit" and (not root_ref or root_ref.get_ref() != ship.root):
		_say(false, "ship changed during exit")
	previous = phase


func _play() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	cops = Hooks.get_node("base_police")
	main.debug_menu.god[1] = true
	await _wait(3)
	var spec: Dictionary = cops.row_of(7).squad
	print("SOAK start ", me.global_position, " rounds ", rounds, " window ", get_window().size)
	began = _now()
	recording = true
	var done := 0
	cops.raise_rungs(1, 0, 7, "")
	for i in rounds:
		var start := _now()
		var first := -1.0
		var first_shot := -1.0
		var first_landing := -1.0
		var last_drop := loaded_flights
		var landed := false
		var fired := 0
		var alive := []
		while _now() - start < 75.0 and not failed:
			await _wait(0.1)
			if cops.level_of(1) != 7 or main.combat.is_dead(1):
				_say(false, "lost level seven or died")
				break
			alive.clear()
			max_mechs = maxi(max_mechs, cops._squad.get(1, {}).get("mechs", []).size())
			if max_mechs > int(spec.carrier.limit):
				_say(false, "heavy cap exceeded")
				break
			var on_ground := 0
			fired = 0
			for o in cops._squad.get(1, {}).get("members", []):
				if not is_instance_valid(o) or o.dead:
					continue
				if o in alive:
					_say(false, "duplicate squad member")
				alive.append(o)
				fired += o.shots
				var h: float = o.global_position.y - main.city.height(o.global_position.x, o.global_position.z)
				if absf(h - .95) < .65:
					on_ground += 1
			high = maxi(high, alive.size())
			if high > int(spec.most) or cops.ships.size() > 1:
				_say(false, "exceeded squad or flight cap")
				break
			if not alive.is_empty() and first < 0:
				first = _now() - start
			landed = on_ground >= int(spec.least)
			if landed and first_landing < 0:
				first_landing = _now() - start
			if fired > 0 and first_shot < 0:
				first_shot = _now() - start
			if landed and fired > 0 and cops.ships.is_empty() and loaded_flights > last_drop:
				break
		if failed or not landed or fired == 0 or loaded_flights <= last_drop or not cops.ships.is_empty():
			_say(false, "wave %d after %.1f s, alive %d, landed %s, shots %d, phase %s" % [
				i + 1, _now() - start, alive.size(), landed, fired, previous])
			break
		shots += fired
		if i > 0:
			peak_gap = maxf(peak_gap, first)
			worst_shot = maxf(worst_shot, first_shot)
		if i == 0 or _now() - start > 15.0:
			print("SOAK timing wave=%d first=%.1f landed=%.1f shot=%.1f complete=%.1f drops=%d" % [
				i + 1, first, first_landing, first_shot, _now() - start, loaded_flights - last_drop])
		if i % 2 == 0:
			main.combat.explode(alive[0].global_position, {}, 1, "base:grenade_launcher")
			blasts += 1
			await _wait(.6)
		for o in alive:
			if is_instance_valid(o) and not o.dead:
				o.hurt(100000, 1, {})
		if _members() != 0:
			_say(false, "survivor after wipe")
			break
		done += 1
		if i < 3 or done % 10 == 0 or done == rounds:
			print("SOAK wave ", done, " first_s ", snappedf(first, .1), " elapsed_s ", snappedf(_now() - began, .1),
				" shots ", fired, " nodes ", get_tree().get_node_count(),
				" MiB ", roundi(Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576))
	# Cancel the next flight while it is still inbound.
	var until := _now() + 12.0
	while not failed and _now() < until and cops.ships.get(1, {}).get("phase", "") != "approach":
		await _wait(.05)
	var inbound: bool = cops.ships.get(1, {}).get("phase", "") == "approach"
	cops.heat.erase(1)
	await _wait(4)
	recording = false
	var leaked := roots_left.filter(func(w): return w.get_ref() != null).size()
	print("SOAK longest wait for a replacement shot %.1f s" % worst_shot)
	_say(carrier_ref != null and carrier_ref.get_ref() == null, "carrier cleared")
	print("SOAK heavy peak %d landed %d" % [max_mechs, cops.stats.get("heavy_landed", 0)])
	_say(inbound and leaked == 0 and cops.ships.is_empty() and not cops._squad.has(1)
		and cops.clear_zones.is_empty(), "cancel inbound, ship roots left %d" % leaked)
	print("SOAK deployments %d from %d loaded flights, %d hovers" % [deployed, loaded_flights, releases])
	for phase in per_phase:
		var ms: Array = per_phase[phase]
		ms.sort()
		var n := ms.size()
		print("SOAK frames %s n=%d p50=%.2f p95=%.2f p99=%.2f max=%.2f ms" % [
			phase, n, ms[int(n * .5)], ms[int(n * .95)], ms[int(n * .99)], ms[-1]])
	print("SOAK %s waves=%d flights=%d hovers=%d peak=%d longest_refill=%.1fs shots=%d blasts=%d frames_over_250ms=%d seconds=%.1f" % [
		"PASS" if failed == 0 else "FAIL", done, arrivals, releases, high, peak_gap, shots, blasts, lost_frames, _now() - began])
	get_tree().quit(0 if failed == 0 else 1)
