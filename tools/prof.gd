extends RefCounted
## Development tool (perf/overnight): named sections' time, added up; tools/step_split.gd prints and clears it every
## 5 s. Temporary marks in a script: var _p := Time.get_ticks_usec() ... Prof.add("name", _p).
static var total := {}
static var count := {}


static func add(key: String, began: int) -> int:
	var now := Time.get_ticks_usec()
	total[key] = int(total.get(key, 0)) + now - began
	count[key] = int(count.get(key, 0)) + 1
	return now


static func dump(steps: int) -> void:
	var keys := total.keys()
	keys.sort_custom(func(a, b): return total[a] > total[b])
	for k in keys:
		print("PROF: %-40s us_a_step=%7.1f calls_a_step=%6.1f" % [k, float(total[k]) / maxi(1, steps), float(count[k]) / maxi(1, steps)])
	total.clear()
	count.clear()
