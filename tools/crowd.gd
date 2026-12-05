extends Node
## Development tool: how many people and cars can the streets hold?
##     -- --host --crowd
## The host's player stands on a corner in the middle of town while the pedestrian and
## traffic rules are stepped up to their maximums. At each step it waits for the streets
## to fill, then measures for ten seconds: did the numbers reach the rule, how fast does
## the game run, how many walkers and cars are standing still when they should be moving,
## and did anyone appear right beside the player. With a window it reports frames per
## second and saves a picture of each step (.test/crowd/). Ends with CROWD: PASS or FAIL.

const STEPS := [[8, 3], [40, 12], [80, 25], [150, 40]]      # [pedestrians, traffic]
const FILL_WAIT := 40.0        # seconds allowed for the streets to fill
const MEASURE := 10.0

var main: Node
var city: Node
var failed := 0
var dir := ""


func run(m: Node) -> void:
	main = m
	city = main.city
	var windowed := DisplayServer.get_name() != "headless"
	if windowed:
		get_window().size = Vector2i(1280, 720)
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)      # measure what the game can do, not what the screen shows
		dir = ProjectSettings.globalize_path("res://.test/crowd")
		DirAccess.make_dir_recursive_absolute(dir)
	Rules.set_value("base:police", 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(38, 1.0, 38))       # on the pavement at a corner, looking down two streets
	me.rotation.y = PI * 0.25
	city.refresh()
	var ambient: Node = Hooks.get_node("base_ambient")
	var steps: Array = [] if "--far-only" in OS.get_cmdline_user_args() else STEPS
	for step in steps:
		Rules.set_value("base:pedestrians", step[0])
		Rules.set_value("base:traffic", step[1])
		ambient.stats.erase("nearest_walker_spawn")
		# Wait for the streets to fill (or to stop filling).
		var waited := 0.0
		while waited < FILL_WAIT:
			await _wait(1.0)
			waited += 1.0
			if ambient.walkers.size() >= int(step[0]) and ambient.cars.size() >= int(ambient.stats.get("cars_wanted", step[1])):
				break
		await _wait(3.0)
		# Measure.
		var walker_from: Dictionary = {}
		for w in ambient.walkers:
			walker_from[w["node"]] = w["node"].walked
		var car_from: Dictionary = {}
		for c in ambient.cars:
			car_from[c["node"]] = c["node"].global_position
		var frames: Array = []
		var physics_ms := 0.0
		var samples := 0
		var began := Time.get_ticks_msec()
		var last := Time.get_ticks_usec()
		while Time.get_ticks_msec() - began < MEASURE * 1000.0:
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			frames.append((now - last) / 1000.0)
			last = now
			physics_ms += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
			samples += 1
		frames.sort()
		var total := 0.0
		for f in frames:
			total += f
		var fps: float = frames.size() / maxf(0.001, total / 1000.0)
		var worst: float = frames[int(frames.size() * 0.99)]
		var still_walkers := 0
		var counted_walkers := 0
		for node in walker_from:
			if is_instance_valid(node) and not node.dead and node.knocked <= 0.0:
				counted_walkers += 1
				if node.walked - walker_from[node] < 2.0:      # under 0.2 m/s over the ten seconds
					still_walkers += 1
		var still_cars := 0
		var counted_cars := 0
		for node in car_from:
			if is_instance_valid(node):
				counted_cars += 1
				if node.global_position.distance_to(car_from[node]) < 3.0:
					still_cars += 1
		var have_w: int = ambient.walkers.size()
		var have_c: int = ambient.cars.size()
		var want_c: int = int(ambient.stats.get("cars_wanted", step[1]))
		var nearest: float = float(ambient.stats.get("nearest_walker_spawn", INF))
		print("CROWD rule %d people, %d cars: %d people and %d cars about (the roads nearby have room for %d) after %.0f s; %.0f frames a second, worst 1 in 100 takes %.1f ms, physics %.1f ms a step; standing still: %d of %d people, %d of %d cars; nearest anyone appeared: %s; things in the world: %d" % [
			step[0], step[1], have_w, have_c, want_c, waited, fps, worst, physics_ms / maxf(1.0, samples),
			still_walkers, counted_walkers, still_cars, counted_cars, ("%.0f m" % nearest) if nearest < INF else "nobody new", main.entities.get_child_count()])
		_say(have_w >= int(step[0] * 0.9), "the streets hold %d of the %d people the rule asks for" % [have_w, step[0]])
		_say(have_c >= int(want_c * 0.8), "and %d of the %d cars the roads have room for" % [have_c, want_c])
		_say(still_walkers <= maxi(2, int(counted_walkers * 0.15)), "people keep walking (%d of %d stood still)" % [still_walkers, counted_walkers])
		_say(still_cars <= maxi(2, int(counted_cars * 0.4)), "traffic keeps moving (%d of %d cars stood still)" % [still_cars, counted_cars])
		_say(nearest >= 25.0, "nobody appears beside the player")
		if windowed:
			_say(fps >= 60.0 and worst < 34.0, "the game keeps up (%.0f frames a second, worst 1 in 100 %.1f ms)" % [fps, worst])
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(dir.path_join("crowd_%d_people_%d_cars.png" % [step[0], step[1]]))
		else:
			_say(physics_ms / maxf(1.0, samples) < 12.0, "the simulation keeps up (physics %.1f ms a step)" % (physics_ms / maxf(1.0, samples)))
	if windowed:
		await _from_above()
	print("CROWD ambient: ", ambient.stats)
	print("CROWD: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## The distant crowd (core/far_crowd.gd), seen from a camera high over the corner: how
## many there are, what drawing them costs (the same view with them and without), that
## none of them is on ground that belongs to the real ones, and pictures by day and night.
func _from_above() -> void:
	var far: Node = main.far_crowd
	Rules.set_value("base:pedestrians", 30)      # the numbers the game ships with
	Rules.set_value("base:traffic", 10)
	await _wait(8.0)                             # the town round the corner has finished being built
	var me: Node3D = main.local_player()
	var cam := Camera3D.new()
	cam.far = 2000.0
	main.add_child(cam)
	cam.global_position = me.global_position + Vector3(-30, 55, -30)
	cam.look_at(me.global_position + Vector3(260, 0, 200), Vector3.UP)
	cam.make_current()
	var rates: Dictionary = {}
	for on in [true, false, true]:
		Rules.set_value("base:far_crowd", on)
		await _wait(2.0)
		var frames := 0
		var began := Time.get_ticks_usec()
		far.stats["usec"] = 0
		far.stats["frames"] = 0
		while Time.get_ticks_usec() - began < 5000000:
			await get_tree().process_frame
			frames += 1
		rates[on] = frames / 5.0
	var each: float = far.stats["usec"] / 1000.0 / maxf(1.0, far.stats["frames"])
	var seen: Dictionary = far.census(cam.global_position, main.radio.now(), [me.global_position])
	print("CROWD far: %d people on %d rings of pavement and %d cars on %d stretches of road, with the rules at %d people and %d cars; working them out takes %.2f ms a frame; %.0f frames a second with them, %.0f without; the nearest is %.0f m (person) and %.0f m (car) from the player" % [
		far.stats["people"], far.stats["rings"], far.stats["cars"], far.stats["roads"], int(Rules.get_value("base:pedestrians", 0)), int(Rules.get_value("base:traffic", 0)),
		each, rates[true], rates[false], seen["nearest_person"], seen["nearest_car"]])
	_say(int(far.stats["people"]) >= 40 and int(far.stats["cars"]) >= 10, "there are people and cars in the distance (%d and %d)" % [far.stats["people"], far.stats["cars"]])
	_say(seen["nearest_person"] >= far.WALK_FROM and seen["nearest_car"] >= far.CAR_FROM, "none of them is on the real ones' ground")
	_say(each < 1.5 and rates[true] > rates[false] * 0.8, "they are cheap (%.2f ms a frame; %.0f frames a second against %.0f)" % [each, rates[true], rates[false]])
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join("far_day.png"))
	Rules.set_value("base:far_crowd", false)
	await _wait(0.8)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join("far_day_without.png"))
	Rules.set_value("base:far_crowd", true)
	await _wait(0.8)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join("far_day_again.png"))
	Rules.set_value("base:time_of_day", 22.0)
	await _wait(1.5)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join("far_night.png"))
	cam.global_position = me.global_position + Vector3(0, 1.7, 0)
	cam.look_at(me.global_position + Vector3(300, 1.7, 0), Vector3.UP)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join("far_street.png"))
	cam.queue_free()


func _say(ok: bool, what: String) -> void:
	print("CROWD %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
