extends Node
## Scratch, not for the repository: the painted people on a real sidewalk of base:region, by day and on a rainy night.
const Figure := preload("res://core/figure.gd")
const Weather := preload("res://core/weather.gd")
const PLACE := Vector3(-213.0, 0.0, -539.5)
const WHO := [2, 3, 6, 11, 12, 14, 16, 23, 24]
const OLD := [5, 9, 22]
var main: Node
var cam := Camera3D.new()


func pick_of(style: int) -> int:
	for n in range(1, 20000):
		if 1 + Figure.number_for(n, "street body") % 45 == style:
			return n
	return 1


func stand(at: Vector3, facing: float, pick: int) -> Node3D:
	var place := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
	var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), place), "path": [place, place + Vector3.BACK],
		"pick": pick, "nerve": 0.97, "temper": 0.1, "fighter": false, "armed": false, "transient": true})
	p.set_physics_process(false)
	p.freeze = true
	p.rotation.y = facing
	return p


func _ready() -> void:
	Net.no_capture = true
	call_deferred("run")


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Rules.set_value(Weather.RULE, true)
	Rules.set_value("base:day_length", 0.0)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var o: Vector3 = main.ground(PLACE)
	var me: Node3D = main.local_player()
	me.global_position = o + Vector3(14, 1, 0)
	me.visible = false
	main.add_child(cam)
	main.city.refresh()
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	for i in 120:
		await get_tree().physics_frame
	cam.current = true
	var n := 0
	for s in WHO:
		stand(o + Vector3(-4.0 + n, 0, 0.3 * (n % 2)), deg_to_rad(165.0 + 10.0 * (n % 4)), pick_of(s))
		n += 1
	for i in OLD.size():
		stand(o + Vector3(-3.0 + 3.0 * i, 0, 1.3), PI, pick_of(OLD[i]))
	var tag := "old" if Figure.no_painted else "new"
	var out := "res://.test/people_close"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	for t in [["day", 13.0, "clear"], ["night_rain", 22.0, "rain"]]:
		var h := Weather.hold_number(t[2])
		print("CLOSE weather ", t[2], " hold ", h)
		Rules.set_value("base:time_of_day", t[1])
		Rules.set_value(Weather.HOLD, h)
		await get_tree().create_timer(8.0).timeout
		for v in [["row", Vector3(0, 1.6, -7.2), Vector3(0, 0.95, 0), 42.0], ["left", Vector3(-2.6, 1.6, -3.1), Vector3(-2.6, 1.0, 0), 48.0], ["right", Vector3(2.6, 1.6, -3.1), Vector3(2.6, 1.0, 0), 48.0], ["feet", Vector3(0.5, 0.5, -3.0), Vector3(0.5, 0.15, 0), 45.0]]:
			cam.fov = v[3]
			cam.look_at_from_position(o + v[1], o + v[2])
			for k in 20:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s_%s_%s.png" % [out, tag, v[0], t[0]])
			print("CLOSE picture %s %s %s" % [tag, v[0], t[0]])
	print("CLOSE: DONE")
	get_tree().quit()
