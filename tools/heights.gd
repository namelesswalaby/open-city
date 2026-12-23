extends Node
## Check: a square's heights worked out on another thread are the main thread's, number for
## number (item 23; Ada's design, Iteration 135, Part 1, 8).
##
##   godot --headless --path . -- --host --heights --map=base:region
##   switches: --heights-fault   the city hands its jobs no ways (a made fault: H1 and H3 must FAIL)
##             --heights=main    the loader works heights out on the main thread, as before item 23
##                               (H3 then has no jobs to judge and must FAIL on its count)
##
## H1 the same numbers: for squares of every kind (listed blocks with level patches, rolling
##    open country, squares a way shapes), a job run on another thread gives exactly what
##    _height_rows gives on the main thread, every one of the 58 x 58 points.
## H2 the copies hold while the city changes: rounds of eight jobs at once while the main thread
##    makes new open country entries, new ways' grids and new level patches far off (writing
##    into the very dictionaries the jobs' squares came from); each answer still the same.
## H3 the loader's own: an extra anchor flown over the country at 60 m/s and through the city
##    at 31 m/s; every square it built (at least 40) keeps heights equal to a fresh working on
##    the main thread, the loader ran jobs, and none fell back to the main thread.
## Ends HEIGHTS: PASS (n verdicts) or HEIGHTS: FAIL (n of m): <which>.

var main: Node
var city: Node
var said := 0
var failed: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	for i in 30:
		await get_tree().physics_frame
	_h1()
	await _h2()
	await _h3()
	print("HEIGHTS: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL (%d of %d): %s" % [failed.size(), said, "; ".join(failed)]))
	get_tree().quit()


func _verdict(name: String, ok: bool, detail: String) -> void:
	said += 1
	print("HEIGHTS %s: %s (%s)" % [name, "PASS" if ok else "FAILED", detail])
	if not ok:
		failed.append(name)


## The main thread's working of square k's heights, fresh (nothing kept).
func _on_main(k: Vector2i) -> PackedFloat32Array:
	var wide := int(city.cell_size / 2.0) + 1 + 6       # (core/city.gd's STEP, 2 m, and three squares past each edge)
	var all := PackedFloat32Array()
	all.resize(wide * wide)
	return city._height_rows(k, all, wide, 0, wide)


## How many points of two workings differ, and by how much at most.
func _differ(a: PackedFloat32Array, b: PackedFloat32Array) -> Array:
	if a.size() != b.size():
		return [maxi(a.size(), b.size()), INF]
	var n := 0
	var most := 0.0
	for i in a.size():
		if a[i] != b[i]:
			n += 1
			most = maxf(most, absf(a[i] - b[i]))
	return [n, most]


## Squares of every kind, spread over the map.
func _sample() -> Array:
	var out: Array = []
	var listed: Array = city.cells.keys()
	for i in range(0, listed.size(), maxi(1, listed.size() / 50)):
		out.append(listed[i])
	if city.ways != null:
		var shaped: Array = city.ways.near.keys()
		for i in range(0, shaped.size(), maxi(1, shaped.size() / 50)):
			out.append(shaped[i])
	if city.has_country:
		for i in 30:
			var k := Vector2i(city._ext_lo.x + (city._ext_hi.x - city._ext_lo.x) * i / 30, city._ext_lo.y + (city._ext_hi.y - city._ext_lo.y) * ((i * 7) % 30) / 30)
			if city.in_map(k):
				out.append(k)
	return out


func _job(k: Vector2i) -> Array:
	var job: Dictionary = city._heights_snap(k)
	return [WorkerThreadPool.add_task(Callable(city, "_heights_job").bind(job)), job]


func _h1() -> void:
	var sample := _sample()
	var kinds := {"ways": 0, "pads": 0, "rough": 0, "level": 0}
	var bad: Array = []
	var points := 0
	for k: Vector2i in sample:
		var j := _job(k)
		WorkerThreadPool.wait_for_task_completion(int(j[0]))
		var d := _differ(j[1]["out"], _on_main(k))
		points += (j[1]["out"] as PackedFloat32Array).size()
		if int(d[0]) > 0:
			bad.append("%s: %d points, up to %.3f m" % [k, d[0], d[1]])
		var cell = city.cell_at(k)
		if city.ways != null and city.ways.near.has(k):
			kinds["ways"] += 1
		if cell != null and cell["level"]:
			kinds["level"] += 1
		if cell != null and not (cell.get("pads", []) as Array).is_empty():
			kinds["pads"] += 1
		if cell != null and float(cell["rough"]) > 0.0:
			kinds["rough"] += 1
	var every := true
	for kind in kinds:
		every = every and int(kinds[kind]) >= 3
	_verdict("H1 same numbers", bad.is_empty() and every and sample.size() >= 60,
		"%d squares, %d points, %d differ%s; kinds %s" % [sample.size(), points, bad.size(), (": " + ", ".join(bad.slice(0, 4))) if not bad.is_empty() else "", kinds])


func _h2() -> void:
	var bad: Array = []
	var rounds := 0
	var made := 0
	var sample := _sample()
	var far_i := 0
	for r in 6:
		var jobs: Array = []
		for n in 8:
			var k: Vector2i = sample[(r * 8 + n * 5) % sample.size()]
			jobs.append([k, _job(k)])
		# While they run: write into what their squares came from, far away.
		while true:
			var any_running := false
			for j: Array in jobs:
				if not WorkerThreadPool.is_task_completed(int(j[1][0])):
					any_running = true
			if not any_running:
				break
			for n in 4:
				far_i += 1
				var q := Vector2i(city._ext_lo.x + (far_i * 13) % maxi(1, city._ext_hi.x - city._ext_lo.x), city._ext_lo.y + (far_i * 29) % maxi(1, city._ext_hi.y - city._ext_lo.y))
				var cell = city.cell_at(q)
				if cell != null:
					cell["h2_mark"] = far_i                     # a new key in an entry
					if not cell["level"] and not cell.has("pads"):
						city._make_pads(q)
					if city.ways != null:
						city.ways.shape_copy(q)
					made += 1
		for j: Array in jobs:
			WorkerThreadPool.wait_for_task_completion(int(j[1][0]))
			var d := _differ(j[1][1]["out"], _on_main(j[0]))
			if int(d[0]) > 0:
				bad.append("%s: %d points" % [j[0], d[0]])
		rounds += 1
		await get_tree().physics_frame
	_verdict("H2 copies hold", bad.is_empty() and made > 0, "%d rounds of 8 jobs, %d squares written meanwhile, %d answers differ%s" % [rounds, made, bad.size(), (": " + ", ".join(bad.slice(0, 4))) if not bad.is_empty() else ""])


func _h3() -> void:
	var jobs_before := int(city.stats.get("heights_jobs", 0))
	var main_before := int(city.stats.get("heights_on_main", 0))
	var seen := {}
	var bad: Array = []
	for leg in [[Vector3(4500.0, 0.0, 6050.0), 60.0, 12.0], [Vector3(-3300.0, 0.0, -550.0), 31.0, 10.0]]:
		var at: Vector3 = leg[0]
		var t := 0.0
		while t < float(leg[2]):
			var dt := get_physics_process_delta_time()
			at.x += float(leg[1]) * dt
			city.extra_anchors = [city.ground(Vector3(at.x, 2.0, at.z))]
			t += dt
			await get_tree().physics_frame
			# Every square built since the last frame: its kept heights against a fresh working.
			for k: Vector2i in city._up.keys():
				if seen.has(k):
					continue
				var cell = city.cell_at(k)
				if cell == null or cell["root"] == null or not cell.has("heights"):
					continue
				seen[k] = true
				var d := _differ(cell["heights"], _on_main(k))
				if int(d[0]) > 0:
					bad.append("%s: %d points, up to %.3f m" % [k, d[0], d[1]])
	city.extra_anchors = []
	var jobs := int(city.stats.get("heights_jobs", 0)) - jobs_before
	var on_main := int(city.stats.get("heights_on_main", 0)) - main_before
	_verdict("H3 the loader's own", bad.is_empty() and seen.size() >= 40 and jobs >= 40 and on_main == 0,
		"%d squares built and checked, %d differ%s; %d jobs, %d fell back to the main thread; job %.2f ms a square on the other thread, %d waits for one (%.1f ms in all)" % [
			seen.size(), bad.size(), (": " + ", ".join(bad.slice(0, 4))) if not bad.is_empty() else "", jobs, on_main,
			float(city.stats.get("heights_job_ms", 0.0)) / maxf(1.0, float(city.stats.get("heights_jobs", 0))),
			int(city.stats.get("heights_waits", 0)), float(city.stats.get("heights_waited_ms", 0.0))])
