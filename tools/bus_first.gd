extends Node
## Check (NAM-180): the bus routes are found a little a step when play begins, not all in one.
##     -- --port=24645 --host --map=base:region --busfirst          (headless; ends BUSFIRST: PASS or FAIL)
## It was one step of 300 to 450 ms, 1.5 s after every start of play. It needs the machine to itself.
## BF1: no step of it takes MOST ms, and it is done within LATEST seconds.
##      --busfirst-break=whole (mods/base/scripts/buses.gd, all in one step, as before): BF1 must FAIL.
## BF2: the routes found are the ones found in one go: the same streets, stops and length, and the same on the big map.
##      --busfirst-break=route (this tool: a stop moved): BF2 must FAIL.
## BF3: with no time at all to spend, a machine as slow as can be, each step still finds out one thing more, and the
##      routes come out the same. --busfirst-break=stuck (mods/base/scripts/buses.gd, a shelter's look round counted as
##      that one thing): BF3 must FAIL, for the routes never come.

const SLOW_STEPS := 2000
const MOST := 40.0
const LATEST := 12.0

var failed: Array = []


func run(main: Node) -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var service: Node = Hooks.get_node_or_null("base_buses")
	var began := Time.get_ticks_msec()
	while not service._built and Time.get_ticks_msec() - began < LATEST * 1000.0:
		await get_tree().physics_frame
	var worst := float(service.stats.get("first_worst_ms", INF))
	print("BUSFIRST BF1 built %s, %.1f s after play began, over %d steps, the longest %.1f ms (under %.0f)" % [service._built, (Time.get_ticks_msec() - began) / 1000.0, int(service.stats.get("first_steps", 0)), worst, MOST])
	if not service._built or worst >= MOST:
		failed.append("BF1")
	var found: Array = _said(service.routes)
	var drawn: Array = service.map_routes(main.city)
	if "--busfirst-break=route" in OS.get_cmdline_user_args():
		found[0][1][0][0] += 1
	service._shelters.clear()
	service._legs.clear()
	main.city._broken.clear()
	service.build(main.city, null)
	var whole: Array = _said(service.routes)
	var same: bool = found == whole and drawn == service.map_routes(main.city) and not whole.is_empty()
	print("BUSFIRST BF2 %d routes, the same as found in one go: %s" % [whole.size(), same])
	if not same:
		failed.append("BF2")
	service._shelters.clear()
	service._legs.clear()
	main.city._broken.clear()
	service.learn_usec = 0
	var steps := 1
	while not service._learned(main.city) and steps < SLOW_STEPS:
		steps += 1
		if steps % 20 == 0:
			await get_tree().physics_frame
	var got_there: bool = steps < SLOW_STEPS
	if got_there:
		service.build(main.city, null)
	same = got_there and _said(service.routes) == whole
	print("BUSFIRST BF3 with no time to spend: %s, the same routes: %s" % ["found in %d steps" % steps if got_there else "not found in %d steps" % SLOW_STEPS, same])
	if not same:
		failed.append("BF3")
	print("BUSFIRST: %s" % ("PASS" if failed.is_empty() else "FAIL " + " ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


func _said(routes: Array) -> Array:
	return routes.map(func(r: Dictionary) -> Array: return [r["id"], (r["stops"] as Array).map(func(s: Dictionary) -> Array: return [s["leg"], s["along"], s["at"]]), (r["path"] as Array).duplicate(), r["length"]])
