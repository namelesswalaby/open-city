extends Node
## Check (Windows 856; NAM-126): the first rain of a session builds nothing in the middle of play.
## walaby's lag report of 0.1.1084: 1.9 s with nothing moving as the first drizzle began. The ground's and the
## buildings' shaders were rewritten, the wet passes laid and the rain made at that moment, and the
## graphics card's driver had to build all of it before the next frame.
##     -- --host --map=base:region --firstrain --port=N          in a window
## The player stands at the start with nobody else about. Twenty seconds after play began: a dry spell, the
## first drizzle, a dry spell, a second drizzle, each SPELL seconds. Printed for each: the longest frame, the middle
## one, and the pipelines the renderer built (at once, for a draw that waited; ahead, on other threads).
##   S1 dry, before any rain, the ground's and the buildings' shaders already carry the wet
##   S2 no step of the weather's keeper over STEP_MS while the first drizzle begins (the walk over the scene is done in parts)
##   P1 the first drizzle builds at most MOST pipelines
##   P2 its longest frame is at most OVER ms longer than the dry spell's (on a real graphics card; told, not judged, on a software one)
## With a window: FIRSTRAIN: PASS or FAIL. Headless nothing is drawn, so P1 and P2 say nothing: it then
## ends FIRSTRAIN_READY: PASS or FAIL, S1 and S2 alone.
## --firstrain-break=unready readies nothing, as before Windows 856: must FAIL.

const WetLook := preload("res://core/wet_look.gd")
const Weather := preload("res://core/weather.gd")
const SPELL := 6.0
const STEP_MS := 35.0      # (some 16 ms of it is the street lamps coming on under the cloud, as at any dusk)
const MOST := 2
const OVER := 50.0

var main: Node
var failed: Array = []


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:weather", true)
	Rules.set_value("base:weather_hold", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	var drawn := DisplayServer.get_name() != "headless"
	await _wait(20.0 if drawn else 6.0)
	print("FIRSTRAIN %s, %s, %s" % [RenderingServer.get_video_adapter_name() if drawn else "nothing drawn", RenderingServer.get_current_rendering_driver_name(), "as before Windows 856" if WetLook.break_unready else "readied"])
	_verdict("S1", WetLook.wet == 0.0 and WetLook.ground_done and WetLook.buildings_done and WetLook._wetted.is_empty(),
		"dry (oc_wet %.2f, %d materials with a wet pass): the ground's shader carries the wet %s, the buildings' %s" % [WetLook.wet, WetLook._wetted.size(), WetLook.ground_done, WetLook.buildings_done])
	var dry: Dictionary = await _spell("dry", 1)
	var first: Dictionary = await _spell("the first drizzle", 3)
	_verdict("S2", first["step"] <= STEP_MS and WetLook.wet > 0.0 and WetLook._wetted.size() > 0,
		"the keeper's longest step as it began %.1f ms (at most %.0f); %d materials wear the wet pass, oc_wet %.2f" % [first["step"], STEP_MS, WetLook._wetted.size(), WetLook.wet])
	if drawn:
		await _spell("dry again", 1)
		var second: Dictionary = await _spell("the second drizzle", 3)
		_verdict("P1", first["built"] <= MOST, "pipelines built in the first drizzle %d (at most %d), in the second %d" % [first["built"], MOST, second["built"]])
		var real := not (RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_CPU)
		if real:
			_verdict("P2", first["longest"] <= dry["longest"] + OVER, "the first drizzle's longest frame %.1f ms, the dry spell's %.1f (at most %.0f more)" % [first["longest"], dry["longest"], OVER])
		else:
			print("FIRSTRAIN P2 told (a software card): the first drizzle's longest frame %.1f ms, the dry spell's %.1f" % [first["longest"], dry["longest"]])
	print("%s: %s" % ["FIRSTRAIN" if drawn else "FIRSTRAIN_READY", "PASS" if failed.is_empty() else "FAIL %s" % ", ".join(failed)])
	await _wait(0.3)
	get_tree().quit(0 if failed.is_empty() else 1)


func _built() -> Array:
	return [int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW)),
		int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH)) + int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE)) + int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION))]


func _spell(what: String, hold: int) -> Dictionary:
	var before := _built()
	main.weather_keeper.reset_cost()
	Rules.set_value("base:weather_hold", hold)
	var ms: Array = []
	var until := Time.get_ticks_usec() + int(SPELL * 1000000.0)
	while Time.get_ticks_usec() < until or ms.size() < 20:
		var t := Time.get_ticks_usec()
		await get_tree().process_frame
		ms.append((Time.get_ticks_usec() - t) / 1000.0)
	ms.sort()
	var after := _built()
	var now: Dictionary = Weather.now()
	var out := {"longest": ms[-1], "step": main.weather_keeper.worst_usec / 1000.0, "built": after[0] - before[0] + after[1] - before[1]}
	print("FIRSTRAIN %s (rain %.2f, wet %.2f): %d frames, longest %.1f ms, middle %.1f; pipelines built: %d at once, %d ahead; the keeper's longest step %.1f ms" % [
		what, float(now.get("rain", 0.0)), float(now.get("wet", 0.0)), ms.size(), ms[-1], ms[ms.size() / 2], after[0] - before[0], after[1] - before[1], out["step"]])
	return out


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _verdict(what: String, ok: bool, words: String) -> void:
	print("FIRSTRAIN %s %s: %s" % [what, "ok" if ok else "FAILED", words])
	if not ok:
		failed.append(what)
