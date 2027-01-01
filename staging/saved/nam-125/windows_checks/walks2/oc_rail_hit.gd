extends Node
## Scratch, not for the repository: a sedan driven straight along the road into the end of the west bridge's kerb rail.
var main: Node
var b: Node
var cam := Camera3D.new()


func _ready() -> void:
	Net.no_capture = true
	call_deferred("run")


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	b = load("res://tools/bridges.gd").new()
	add_child(b)
	b.main = main
	b.me = main.local_player()
	b.city = main.city
	b.me.visible = false
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	Rules.set_value("base:time_of_day", 13.0)
	var city: Node = main.city
	var way: Dictionary = {}
	for w: Dictionary in city.ways.list:
		if w["name"] == "west_bridge":
			way = w
	var keys: Array = way["keys"]
	var decks: Array = b._deck_run(keys)
	var p0: Vector2 = city.ways.flat(keys[decks[0]])
	var p1: Vector2 = city.ways.flat(keys[decks[-1] + 1])
	var tip := p0 if p0.x > p1.x else p1              # the east end
	var inner: Vector2 = city.ways.flat(keys[decks[0] + 1]) if p0.x > p1.x else city.ways.flat(keys[decks[-1]])
	var go := (inner - tip).normalized()              # from the land on to the deck
	var right := Vector2(-go.y, go.x)
	var kind := str(way["kind"])
	var half: float = float(way["width"]) * 0.5 + city.ways.outside(kind) - b._guard_in(kind)
	print("RAILHIT deck end at %s, rail line %.2f m from the middle, kind %s" % [tip, half, kind])
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/rail_hit2"))
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	main.add_child(cam)
	cam.fov = 55.0
	for side: float in [-1.0, 1.0]:
		var line := half if side < 0.0 else half - 0.75      # (left: the rail under the car's middle; right: under its outer wheels)
		var start := tip - go * 24.0 + right * side * line
		b._hold_at(Vector3(tip.x, 0, tip.y) + Vector3(right.x, 0, right.y) * -side * 30.0)
		await b._settled(40.0)
		cam.current = true
		var near := tip - go * 6.0 - right * side * 5.0
		var y: float = city.stand_on(Vector3(start.x, 0, start.y))
		var eye := Vector3(near.x, city.stand_on(Vector3(near.x, 0, near.y)) + 3.0, near.y)
		var aim := tip + go * 5.0 + right * side * half
		cam.look_at_from_position(eye, Vector3(aim.x, eye.y - 2.2, aim.y))
		var dir := Vector3(go.x, 0, go.y)
		var car: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), Vector3(start.x, y + 0.7, start.y)), "color": "#a03020"})
		car.autopilot = true
		for i in 60:
			await get_tree().physics_frame
		car.linear_velocity = dir * 20.0
		var tag := "left" if side < 0.0 else "right"
		for i in 480:
			await get_tree().physics_frame
			if not is_instance_valid(car):
				print("RAILHIT %s: the car was taken away" % tag)
				break
			var p := Vector2(car.global_position.x, car.global_position.z)
			var along := (p - tip).dot(go)
			car.in_steer = 0.0
			car.in_brake = 0.0
			car.in_throttle = 0.6 if along < -3.0 else 0.0
			if along < -2.6:             # (held on its line and at its speed up to just before the rail, then let go)
				var gap := line * side - (p - tip).dot(right)
				car.linear_velocity = dir * 20.0 + Vector3(right.x, 0, right.y) * gap * 8.0 + Vector3.UP * minf(car.linear_velocity.y, 0.5)
				car.angular_velocity = Vector3.ZERO
			if i % 6 == 0:
				var up: Vector3 = car.global_basis.y
				print("RAILHIT %s t %.1f along %.2f off %.2f y %.2f speed %.1f tilt %.0f health %s" % [tag, i / 60.0, along, (p - tip).dot(right) * side - half, car.global_position.y, car.linear_velocity.length(), rad_to_deg(up.angle_to(Vector3.UP)), car.get("health")])
			if i in [55, 66, 72, 78, 84, 96, 120, 180, 470]:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("res://.test/rail_hit2/%s_%03d.png" % [tag, i])
		if is_instance_valid(car):
			car.queue_free()
	print("RAILHIT: DONE")
	get_tree().quit()
