extends SceneTree
## godot --path . -s res://tools/race_feedback.gd -- --host --map=base:region
## A real driver at the flags, then controlled gate crossings on both courses.
## --race-feedback-break substitutes a generic gate failure and must fail.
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


func _grid(start: Vector2) -> void:
	race._clear()
	_at(start)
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
			if spot.x == 6014:
				var gap: Vector2 = (mv.to_sheet(6000, 4565) - mv.to_sheet(6014, 4630)).abs()
				var pit: bool = mv.map_places().any(func(p): return p.name == "The old pit")
				_check(pit == (maxf(gap.x, gap.y) >= 16), "quarry and race have separate marks only when both fit")
	var places: Array = mv.map_places()
	_check(places.filter(func(p): return p.kind == "race").size() == 2 and places.any(func(p): return p.name == "The Old Hole" and p.kind == "pit"), "two starts and ordinary quarry")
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
		_check(race.state == "result" and race.detail.text.contains("01") and race.footer.text.contains("retry"), race.detail.text + " / " + race.footer.text)
		if course.laps == 1:
			await _picture("miss")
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
		if course.laps == 1:
			await _picture("finish")
	car.queue_free()
	await physics_frame
	await physics_frame
	race._physics_process(0.1)
	_check(race.state == "" and not race.panel.visible, "removed car clears feedback")
	print("RACE: ", "FAIL" if failed else "PASS")
	main.quit_quietly(int(failed))
