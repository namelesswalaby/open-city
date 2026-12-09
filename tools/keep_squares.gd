extends Node
## Check (item 381): squares taken down behind a driver are kept in memory, up to STREAM.keep_mb,
## and coming back shows them from memory: nothing built, nothing read from the kept city.
## walaby, 2026-12-09: "I thought we learned from the ps2 era gta games that reloading sections over
## and over was a waste" (docs/lessons/what_we_missed.md row 10).
##     -- --keepsquares --host [--map=...] [--port=N]       (no window; two minutes or so)
## The drive: along the cost tour's line (tools/cost_tour.gd), from the map's spawn to its hover
## place (HOVER_AT), at SPEED m/s, the player moved by the script so it is the same every run; then
## held there until every square up at the spawn is taken down; then back along the same line.
## Prints KEEPSQUARES lines: what a square took in memory as it was built (megabytes, the mean and the
## most), what is kept, and on the way back how many squares were put back from memory, built and read.
## PASS when the way back built 0 and read 0 of the squares up on the way out, put back at least 10 from
## memory, and the kept squares' measure never passed the budget.
## Break: --stream-keep_mb=0 (nothing kept, as before item 381): the way back builds them again; FAIL.

const HOVER_AT := Vector2(-120.0, -1050.0)   # tools/cost_tour.gd's hover place
const SPEED := 25.0
const WAIT_CAP_MS := 120000

var main: Node
var city: Node
var me: Node3D
var _built := {}         # square -> how many times it was finished by building or reading (cell_loaded, not from memory)
var _memory := {}        # square -> how many times it was put back from memory


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	Net.ui_open = false
	city = main.city
	me = main.local_player()
	Hooks.on("cell_loaded", func(d: Dictionary) -> void:
		var bag: Dictionary = _memory if d.get("from_memory", false) else _built
		bag[d["cell"]] = int(bag.get(d["cell"], 0)) + 1)
	var budget := float(city.stream["keep_mb"])
	var home: Vector3 = me.global_position
	var away: Vector3 = main.ground(Vector3(HOVER_AT.x, 0, HOVER_AT.y)) + Vector3.UP
	print("KEEPSQUARES: map %s, version %s, budget %.0f MB, from (%.0f, %.0f) to (%.0f, %.0f), %.0f m at %.0f m/s" % [main.map_id, ProjectSettings.get_setting("application/config/version"), budget, home.x, home.z, away.x, away.z, home.distance_to(away), SPEED])
	await _settle(home)
	var first: Array = []
	for k in city.cells:
		if city.cells[k].get("root") != null:
			first.append(k)
	var mbs: Array = first.map(func(k): return float(city.mb_of.get(k, 0.0))).filter(func(x): return x > 0.0)
	mbs.sort()
	var mean := 0.0
	for x in mbs:
		mean += x
	mean /= maxf(1.0, mbs.size())
	print("KEEPSQUARES: what one square took in memory as it was built: mean %.2f MB, median %.2f, most %.2f, over %d squares measured (of %d up at the spawn); over every square built so far %.2f MB each; the process holds %.0f MB, the card %.0f MB" % [mean, mbs[mbs.size() / 2] if not mbs.is_empty() else 0.0, mbs.back() if not mbs.is_empty() else 0.0, mbs.size(), first.size(), float(city.stats.get("built_mb", 0.0)) / maxi(1, int(city.stats.get("built_n", 0))), OS.get_static_memory_usage() / 1048576.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0])
	await _drive(home, away)
	await _settle(away)
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < WAIT_CAP_MS and (first.any(func(k): return city.cells[k].get("root") != null or city.cells[k].has("building")) or not city._to_free.is_empty()):
		await get_tree().process_frame
		_put(away)
	var still: int = first.filter(func(k): return city.cells[k].get("root") != null).size()
	var kept_n: int = first.filter(func(k): return city._kept.has(k)).size()
	print("KEEPSQUARES: away: %d of the %d squares up at the spawn still up, %d of them kept in memory; %d squares kept, %.1f MB by their measure (the most %.1f), %d freed, the process holds %.0f MB" % [still, first.size(), kept_n, city._kept.size(), city.kept_mb, float(city.stats.get("kept_mb_most", 0.0)), int(city.stats.get("freed", 0)), OS.get_static_memory_usage() / 1048576.0])
	var before := {}
	for k in first:
		before[k] = [int(_built.get(k, 0)), int(_memory.get(k, 0))]
	var loads0 := int(city.stats["loads"])
	var read0 := int(city.bake_stats.get("squares_read", 0))
	await _drive(away, home)
	await _settle(home)
	var built: Array = first.filter(func(k): return int(_built.get(k, 0)) > int(before[k][0]))
	var shown: Array = first.filter(func(k): return int(_memory.get(k, 0)) > int(before[k][1]))
	var read := int(city.bake_stats.get("squares_read", 0)) - read0
	var most := float(city.stats.get("kept_mb_most", 0.0))
	print("KEEPSQUARES: back: of the %d squares up at the spawn, %d put back from memory, %d built again; the whole way back built %d squares (%d of them read from the kept city); kept now %d squares, %.1f MB, the most %.1f of %.0f MB" % [first.size(), shown.size(), built.size(), int(city.stats["loads"]) - loads0, read, city._kept.size(), city.kept_mb, most, budget])
	for piece in ["keeping", "putting back"]:
		var p: Array = (city.stats.get("pieces", {}) as Dictionary).get(piece, [0, 0.0, 0.0, ""])
		print("KEEPSQUARES: %s a square: %d times, %.2f ms each, the most %.2f ms (%s)" % [piece, int(p[0]), float(p[1]) / maxi(1, int(p[0])), float(p[2]), p[3]])
	if not built.is_empty():
		_end(false, "%d of the %d squares up at the spawn were built again on coming back (%d put back from memory), e.g. %s" % [built.size(), first.size(), shown.size(), built.slice(0, 4)])
	elif shown.size() < 10:
		_end(false, "only %d squares were put back from memory on coming back (%d up at the spawn)" % [shown.size(), first.size()])
	elif most > budget:
		_end(false, "the kept squares came to %.1f MB, past the budget of %.0f" % [most, budget])
	else:
		_end(true, "")


func _end(ok: bool, why: String) -> void:
	print("KEEPSQUARES: PASS" if ok else "KEEPSQUARES: FAIL: " + why)
	main.quit_quietly()


func _put(at: Vector3) -> void:
	me.global_position = at
	if "velocity" in me:
		me.velocity = Vector3.ZERO


## Moves the player from `a` to `b` at SPEED, on the ground, a physics step at a time.
func _drive(a: Vector3, b: Vector3) -> void:
	var flat := Vector3(b.x - a.x, 0, b.z - a.z)
	var t := 0.0
	var secs := flat.length() / SPEED
	while t < secs:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var at: Vector3 = a + flat * minf(t / secs, 1.0)
		me.global_position = main.ground(at) + Vector3.UP
		if "velocity" in me:
			me.velocity = flat.normalized() * SPEED


func _waiting() -> int:
	return city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()


## Stands the player at `at` until nothing waits to be built for a second (or WAIT_CAP_MS).
func _settle(at: Vector3) -> void:
	_put(at)
	var t0 := Time.get_ticks_msec()
	var calm := 0
	city.refresh(false, true)
	while Time.get_ticks_msec() - t0 < WAIT_CAP_MS and calm < 60:
		await get_tree().process_frame
		_put(at)
		calm = calm + 1 if _waiting() == 0 and Time.get_ticks_msec() - t0 > 1000 else 0
	if calm < 60:
		print("KEEPSQUARES: still %d waiting after %.0f s" % [_waiting(), (Time.get_ticks_msec() - t0) / 1000.0])
