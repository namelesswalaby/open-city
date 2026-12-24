extends Node
## Check: a tool started by its name (core/main.gd, _run_tool), with no switch of its own in main.gd.
##     -- --host --map=base:region --autotest=tool_switch [--port=N]           (no window; under two minutes)
##     guest: -- --join=127.0.0.1 --map=base:region --autotest=tool_switch [--port=N]
## Prints TOOL_SWITCH: PASS (a guest: TOOL_SWITCH guest: PASS) and quits with 0 when the switch is not in the kept
## squares' stamp (core/baked.gd, args_part). With a guest, the host leaves when the guest has left.
## A kept square stays kept: two runs with one --bake-dir=pair_<anything> (--solo), the first writing the squares and
## the second reading them: the second must find none stale (a folder so named is judged by it; --bake-dir= is in the
## stamp, the same in both, and is let by).
## A name with no tool must fail: --autotest=no_such_tool prints AUTOTEST_TOOL: FAIL and exits 1.
## Break: --tool-break=stamp (a switch that is in the stamp): the check must FAIL, and on a folder whose squares
## were written without it they are stale.

const Baked := preload("res://core/baked.gd")

const WAIT_S := 60.0         # the longest wait for a first square, and for a guest to come
const SETTLE_S := 8.0        # and then for the rest of the squares round the spawn


func run(main: Node) -> void:
	var server: bool = multiplayer.is_server()
	var since := Time.get_ticks_msec()
	while Time.get_ticks_msec() - since < WAIT_S * 1000.0:
		if main.city != null and int(main.city.bake_stats["read"]) + int(main.city.bake_stats["kept"]) > 0:
			break
		await get_tree().create_timer(0.5).timeout
	await get_tree().create_timer(SETTLE_S).timeout
	server = multiplayer.is_server()      # (a guest is a server of its own until it has joined)
	var who := "TOOL_SWITCH" if server else "TOOL_SWITCH guest"
	var stats: Dictionary = main.city.bake_stats
	var in_stamp: Array = Baked.args_part().filter(func(a): return not a.begins_with("--bake-dir="))
	var pair := Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--bake-dir=pair_"))
	print("  kept squares: %d read, %d stale, %d written; switches in the stamp: %s" % [stats["read"], stats["stale"], stats["kept"], in_stamp])
	var bad: Array = []
	if not in_stamp.is_empty():
		bad.append("in the stamp: %s" % [in_stamp])
	if pair and int(stats["stale"]) > 0:
		bad.append("%d kept squares stale" % stats["stale"])
	if int(stats["read"]) + int(stats["kept"]) == 0:
		bad.append("no square was read or written, so nothing was looked at")
	print("%s: %s" % [who, "PASS" if bad.is_empty() else "FAIL (%s)" % "; ".join(bad)])
	if server and not "--solo" in OS.get_cmdline_user_args():     # (the guest's run is still going)
		since = Time.get_ticks_msec()
		while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - since < WAIT_S * 1000.0:
			await get_tree().create_timer(0.5).timeout
		since = Time.get_ticks_msec()
		while not multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - since < WAIT_S * 1000.0:
			await get_tree().create_timer(0.5).timeout
	get_tree().quit(0 if bad.is_empty() else 1)
