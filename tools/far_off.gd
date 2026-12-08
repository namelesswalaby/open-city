extends Node
## Check (pool P101, the game on a slow machine): the rule "Distant crowd" switched off saves what it
## says. Before P101 the far crowd, switched off, still set its two materials and drew its two
## (empty) batches every frame, and looked up the hour, the weather and the traffic files every
## half second: a longdrive in a window found it no cheaper off than on.
##     -- --host --faroff                       (needs no window; ends FAROFF: PASS or FAIL)
##     -- --host --faroff --farcrowd-fault=off  the break: off works as before P101 (must FAIL)
## The far crowd's frame (core/far_crowd.gd, step) is called here from over the middle of town,
## since headless its _process draws nothing:
##   on       the rule on: both batches shown, and people or cars placed
##   off      the rule off: both batches hidden, none placed, nothing in range kept, and a frame
##            under OFF_USEC on average over FRAMES frames
##   again    the rule on again: shown and placed again

const FRAMES := 300
const OFF_USEC := 40.0
const EYE := Vector3(38, 40, 38)

var failed: Array = []


func run(main: Node) -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for n in 30:
		await get_tree().physics_frame
	var far: Node = main.far_crowd
	var was = Rules.get_value("base:far_crowd", true)
	Rules.set_value("base:far_crowd", true)
	var on := _frames(far, 20)
	_verdict("on", on["shown"] == 2 and on["placed"] > 0, "%d of 2 batches shown, %d placed" % [on["shown"], on["placed"]])
	Rules.set_value("base:far_crowd", false)
	var off := _frames(far, FRAMES)
	var kept: int = (far.get("_walkers") as Array).size() + (far.get("_lanes") as Array).size() + (far.get("_way_lanes") as Array).size()
	_verdict("off", off["shown"] == 0 and off["placed"] == 0 and kept == 0 and off["usec"] < OFF_USEC,
		"%d of 2 batches shown, %d placed, %d rings and lanes kept, %.1f usec a frame (under %.0f)" % [off["shown"], off["placed"], kept, off["usec"], OFF_USEC])
	Rules.set_value("base:far_crowd", true)
	var again := _frames(far, 20)
	_verdict("again", again["shown"] == 2 and again["placed"] > 0, "%d of 2 batches shown, %d placed" % [again["shown"], again["placed"]])
	Rules.set_value("base:far_crowd", was)
	print("FAROFF: %s" % ("PASS (3 verdicts)" if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), ", ".join(failed)]))
	main.quit_quietly()


## `n` frames of a sixtieth, the first long enough to look round again; what the last showed.
func _frames(far: Node, n: int) -> Dictionary:
	far.step(EYE, 1.0)
	var began := Time.get_ticks_usec()
	for i in n:
		far.step(EYE, 1.0 / 60.0)
	var usec := float(Time.get_ticks_usec() - began) / n
	far.step(EYE, 0.2)                   # (a frame that places both, people and cars)
	far.step(EYE, 0.2)
	var shown := 0
	for c in far.get_children():
		if c is MultiMeshInstance3D and c.visible:
			shown += 1
	return {"shown": shown, "placed": int(far.stats["people"]) + int(far.stats["cars"]), "usec": usec}


func _verdict(name: String, ok: bool, said: String) -> void:
	print("FAROFF %s: %s (%s)" % [name, "ok" if ok else "FAILED", said])
	if not ok:
		failed.append(name)
