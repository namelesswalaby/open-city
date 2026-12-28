extends SceneTree
## godot --path . -s res://tools/race_feedback.gd -- --host --map=base:region
## A real driver at the flags, then controlled gate crossings on both courses.
## Made faults, each must fail: --race-feedback-break substitutes a generic gate failure;
## --race-feedback-break=marker takes the pit's start flag off the map; --race-break=mark
## (races.gd) does not give it back to a map view; --race-break=local keeps no host record.
var failed := false
var race: Node
var car: Node3D
var main: Node
var folder := "res://.test/race_feedback/"


func _initialize() -> void:
	change_scene_to_file("res://core/main.tscn")
	_run()


func _check(ok: bool, what: String) -> void:
	print("RACE: ", "ok " if ok else "FAIL ", what)
	failed = failed or not ok


func _picture(title: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await process_frame
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(folder))
	_check(root.get_texture().get_image().save_png(folder + title + ".png") == OK, title)


func _at(point: Vector2, dt := 0.1) -> void:
	car.global_position = Vector3(point.x, main.city.surface(point.x, point.y) + 0.5, point.y)
	race._physics_process(dt)


## Each course has its own flag on M, at its start.
func _starts_marked(mv: Node, when: String) -> void:
	var flags: Array = mv.map_places().filter(func(p): return p.kind == "race")
	var each: bool = race.courses.all(func(c): return flags.any(func(p): return Vector2(p.x, p.z).distance_to(c.path[0]) <= 20.0))
	_check(flags.size() == 2 and each, "a flag at each start " + when)


## The quarry's own mark shows only when it and the pit's start flag are 16 px apart or more.
func _pit_marked(mv: Node, quarry: Vector2, flag: Vector2, when: String) -> void:
	var gap: Vector2 = (mv.to_sheet(quarry.x, quarry.y) - mv.to_sheet(flag.x, flag.y)).abs()
	var shown: bool = mv.map_places().any(func(p): return p.kind == "pit" and Vector2(p.x, p.z).distance_to(quarry) < 1.0)
	_check(shown == (maxf(gap.x, gap.y) >= 16), "quarry and race have separate marks only when both fit " + when)


func _grid(start: Vector2) -> void:
	race._clear()
	_at(start)
	_hold_horn(start)


func _hold_horn(start: Vector2) -> void:
	Input.action_press("horn")
	for i in 30:
		_at(start, 1.0 / 60.0)
	Input.action_release("horn")
	_check(race.state == "grid", "hold horn behind flags")


func _run() -> void:
	await scene_changed
	main = current_scene
	while not main.in_game or main.local_player() == null:
		await physics_frame
	race = root.get_node("Hooks/base_races")
	var me: Node3D = main.local_player()
	var at: Vector3 = main.ground(Vector3(219, 0, -850))
	me.teleport(at + Vector3.UP)
	for i in 150:
		await physics_frame
	var mv: Node = main.map_view
	_check(race.courses.size() == 2, "both courses built")
	if race.courses.size() != 2:
		main.quit_quietly(1)
		return
	var pit_path: PackedVector2Array = race.courses[1].path
	var flag := pit_path[0] - pit_path[-1].direction_to(pit_path[0]) * 14.0
	# The quarry is found by its kind and place in the map's own list, which map_places() never
	# trims: a renamed or missing mark cannot pass as a hidden one.
	var quarry := Vector2.INF
	for p in mv.style.get("places", []):
		var place := Vector2(p.at[0], p.at[1])
		if p.get("kind") == "pit" and place.distance_to(flag) < 150.0 and place.distance_to(flag) < quarry.distance_to(flag):
			quarry = place
	_check(quarry != Vector2.INF, "the map names the quarry beside the pit's start")
	mv.open()
	for spot in [Vector2(219, -850), Vector2(6014, 4630)]:
		for zoom in [3.0, 8.0]:
			mv._zoom = zoom
			mv._middle = spot
			mv.sheet.queue_redraw()
			await _picture("map_%d_%d" % [spot.x, zoom])
			var boxes: Array = mv.label_boxes()
			var clashes := 0
			for i in boxes.size():
				for j in range(i + 1, boxes.size()):
					clashes += int(boxes[i].rect.intersects(boxes[j].rect))
			_check(clashes == 0, "labels clear at %s x%d" % [spot, zoom])
			if "--race-feedback-break=marker" in OS.get_cmdline_user_args():
				mv.extra_places.erase("base:old_pit_start")
			_starts_marked(mv, "at %s x%d" % [spot, zoom])
			if spot.x == 6014 and quarry != Vector2.INF:
				_pit_marked(mv, quarry, flag, "at x%d" % zoom)
	var places: Array = mv.map_places()
	_check(places.filter(func(p): return p.kind == "race").size() == 2 and places.any(func(p): return p.name == "The Old Hole" and p.kind == "pit"), "two starts and ordinary quarry")
	# Just inside and just outside the 16 px, so both answers are asked for at any window size.
	var apart: Vector2 = (quarry - flag).abs()
	var per_metre: float = mv._scale() / mv._zoom
	_check(per_metre > 0.0, "the map has a size")
	if quarry != Vector2.INF and per_metre > 0.0:
		for part in [0.9, 1.1]:
			mv._zoom = part * 16.0 / (maxf(apart.x, apart.y) * per_metre)
			_pit_marked(mv, quarry, flag, "at %d%% of the gap" % roundi(part * 100))
	# A new scene brings a new map view, with the courses already built: the flag must come back.
	mv.extra_places.erase("base:old_pit_start")
	race._physics_process(0.1)
	_starts_marked(mv, "on a map view without the pit's mark")
	mv.close()
	car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, -PI / 2), at + Vector3.UP * 0.5), "transient": true})
	me.pending_vehicle = car
	car.request_enter.rpc_id(1)
	for i in 90:
		await physics_frame
	_check(me.in_car and race.state == "near" and race.courses.size() == 2, "driver sees invitation")
	if not me.in_car or race.state != "near":
		main.quit_quietly(1)
		return
	race.set_physics_process(false)
	car.freeze = true
	car.linear_velocity = Vector3.ZERO
	await _picture("invitation")
	_check(not main.lore.card_up() or not main.lore._layer.visible, "district leaves room for horn prompt")
	_check(race.footer.text.contains("Course pace"), race.footer.text)
	for course in race.courses:
		var path: PackedVector2Array = course.path
		var start := path[0] + Vector2(14, 0)
		_grid(start)
		_at(path[0] - Vector2.RIGHT)
		_check(race.result == "False start", race.result)
		_grid(start)
		_at(start, 3.1)
		for i in range(1, 6):
			_at(start - Vector2.RIGHT * 3 * i)
		var q := path[1]
		var side := Vector2(0, 11)
		race.previous = q + side + Vector2.RIGHT
		_at(q + side - Vector2.RIGHT)
		_at(q + side)
		if "--race-feedback-break" in OS.get_cmdline_user_args():
			race.detail.text = "Missed gate"
		var missed := "Missed gate 01 of %02d" % (path.size() * course.laps)
		_check(race.state == "result" and race.detail.text == missed and race.footer.text.contains("retry"), race.detail.text + " / " + race.footer.text)
		_check(not race.marker.visible and not race.rabbit.visible, "a miss takes the gate and pace car away")
		if course.laps == 1:
			await _picture("miss")
		# Back to the flags as a driver does it: no _clear() here, the result times out by itself.
		_at(start, 7.0)
		_check(race.state == "" and race.next == 0 and not race.panel.visible and not race.marker.visible, "the result times out and leaves nothing")
		_at(start)
		var shown_at: Vector3 = race.marker.position
		_check(race.state == "near" and race.course.title == course.title and race.marker.visible == (not me.cine_on()) and Vector2(shown_at.x, shown_at.z).distance_to(path[0]) < 0.1 and race.gate_name.text.begins_with(course.title), "the flags offer %s again from its first gate" % course.title)
		_hold_horn(start)
		_grid(start)
		_at(start, 3.1)
		var last := start
		for gate in range(path.size() * course.laps + 1):
			var target := path[gate % path.size()]
			var steps := ceili(last.distance_to(target) / 4.0)
			for i in range(1, steps + 1):
				_at(last.lerp(target, float(i) / steps), 0.2)
			last = target
		_at(last)
		_check(race.state == "result" and race.best.has(course.title) and race.detail.text.contains("personal best"), course.title + " " + race.detail.text)
		var record: String = race.record_line(course.title)
		_check(record.begins_with("Record  %s  Player " % race._clock(race.elapsed)), "%s host's session record: %s" % [course.title, record])
		if course.laps == 1:
			await _picture("finish")
	car.queue_free()
	await physics_frame
	await physics_frame
	race._physics_process(0.1)
	_check(race.state == "" and not race.panel.visible, "removed car clears feedback")
	print("RACE: ", "FAIL" if failed else "PASS")
	main.quit_quietly(int(failed))
