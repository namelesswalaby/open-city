extends SceneTree
## godot --headless --path . --script tools/ramp_curves.gd -- --bake=off
## --break=straight restores the original chords. Measure the same stretches used by traffic and paving.

var failed := false


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var city: Node = load("res://core/city.gd").new()
	city.map = root.get_node("Mods").maps["base:region"]
	city._shape()
	var ways: RefCounted = city.ways
	var count := 0
	var gap := INF
	for crossing: Dictionary in ways.crossings():
		if "downtown_south_to_west" in crossing.ways:
			gap = minf(gap, crossing.gap)
	print("RAMP_CURVES: downtown clearance %.3f m" % gap)
	failed = gap < 6.7 or not is_finite(gap) or not ways.faults.is_empty()
	var joints := 0
	for w: Dictionary in ways.list:
		if w.kind != "ramp":
			continue
		count += 1
		if w.segs.size() != w.keys.size() - 1:
			failed = true
		for end in [0, -1]:
			var source: Array = city.map.ways[w.index].run[end]
			var point: Vector2 = ways.flat(w.keys[end])
			if point.distance_to(Vector2(source[0], source[1])) > ways.JOIN:
				failed = true
		var longest := 0.0
		var shortest := INF
		var turn := 0.0
		var step := 0.0
		var previous := Vector2.ZERO
		var grade := 0.0
		var straight := 0.0
		var turning := 0.0
		var steepest := 0.0
		for id in w.segs:
			var keys: Array = ways.seg_keys[id]
			if not city.roads[keys[0]].has(keys[1]) or ways.way_of(keys[0], keys[1]) != w:
				failed = true
			var s: PackedFloat32Array = ways._ready_seg(id)
			var span := Vector2(s[2] - s[0], s[3] - s[1])
			var length := span.length()
			if length <= 0.0 or not is_finite(s[4]) or not is_finite(s[5]):
				failed = true
				continue
			longest = maxf(longest, length)
			shortest = minf(shortest, length)
			var slope := 100.0 * (s[5] - s[4]) / length
			if previous != Vector2.ZERO:
				joints += 1
				var bend := absf(rad_to_deg(previous.angle_to(span)))
				turn = maxf(turn, bend)
				# Count a straight across sample boundaries. A nose before
				# the first bend or beyond the last bend is a lead, not a turn.
				if bend > 0.02:
					if turning > 0.15 and bend > 0.15 and straight > 40.0:
						print("RAMP_CURVES: %s straight %.2f m inside turn" % [w.name, straight])
						failed = true
					turning = bend
					straight = 0.0
				step = maxf(step, absf(slope - grade))
			straight += length
			steepest = maxf(steepest, absf(slope))
			previous = span
			grade = slope
		print("RAMP %s %d %.2f %.2f %.4f %.4f" % [w.name, w.keys.size(), shortest, longest, turn, step])
		if turn > 1.5 or step > 0.5 or steepest > 5.0:
			print("RAMP_CURVES: %s max grade %.4f%%" % [w.name, steepest])
			failed = true
	city.free()
	print("RAMP_CURVES: %d ramps, %d joints" % [count, joints])
	failed = failed or count != 61 or joints == 0
	print("RAMP_CURVES: ", "FAIL" if failed else "PASS")
	quit(1 if failed else 0)
