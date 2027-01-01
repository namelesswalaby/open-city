extends Node
## Loose, unpushed: a look along the old highway with traffic on it, a still every 3 s, and where in its lane each traffic car drives.
## The player is carried high over the road so that no car brakes for them; the camera is at a van driver's height.
const Weather := preload("res://core/weather.gd")
const SPEED := 32.0
const UP := 14.0
var main: Node
var city: Node
var me: Node3D
var cam := Camera3D.new()
var line := PackedVector3Array()
var length := 0.0
var along := 0.0
var moving := false
var secs := 330.0


func _ready() -> void:
	call_deferred("run")


func at(d: float, aside := 0.0) -> Vector3:
	var i := 0
	while i < line.size() - 2 and d > line[i].distance_to(line[i + 1]):
		d -= line[i].distance_to(line[i + 1])
		i += 1
	var a := line[i]
	var b := line[i + 1]
	var p := a.lerp(b, clampf(d / maxf(0.01, a.distance_to(b)), 0.0, 1.0))
	var dir := ((b - a) * Vector3(1, 0, 1)).normalized()
	p.y = maxf(p.y, main.ground(p).y)
	return p + Vector3(-dir.z, 0, dir.x) * aside


func place() -> void:
	me.global_position = at(along) + Vector3.UP * UP
	me.velocity = Vector3.ZERO
	var p := at(along, 2.1) + Vector3.UP * 2.6
	cam.look_at_from_position(p, at(along + 40.0, 1.2) + Vector3.UP * 1.0)


func _physics_process(delta: float) -> void:
	if moving:
		along += SPEED * delta
		place()


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	city = main.city
	me = main.local_player()
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	Rules.set_value("base:time_of_day", 13.0)
	var way: Dictionary
	for w in city.ways.list:
		if str(w["name"]) == "old_highway":
			way = w
	for k in way["keys"]:
		line.append(city.ways.pos(k))
	for i in line.size() - 1:
		length += line[i].distance_to(line[i + 1])
	print("HIGHWAYDRIVE: %.0f m long, lane %.2f m, width %.2f m, traffic rule %s" % [length, float(way["lane_width"]), float(way["width"]), Rules.get_value("base:traffic")])
	me.set_physics_process(false)
	me.visible = false
	main.add_child(cam)
	cam.fov = 70.0
	cam.far = 2500.0
	place()
	city.refresh(true)
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	for n in 600:
		await get_tree().physics_frame
	cam.current = true
	var out := ProjectSettings.globalize_path("res://.test/highway_two")
	DirAccess.make_dir_recursive_absolute(out)
	for s in [114, 132]:
		along = s * SPEED + 0.3
		place()
		city.refresh(true)
		for n in 900:
			place()
			await get_tree().physics_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out.path_join("drive_%03d_before.png" % s))
		print("HIGHWAYTWO: %d at x %.1f z %.1f, camera %s" % [s, at(along).x, at(along).z, cam.global_position])
	get_tree().quit()
