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
	var ambient: Node = null
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n.get_script() and str(n.get_script().resource_path).ends_with("scripts/ambient.gd"):
			ambient = n
	var out := ProjectSettings.globalize_path("res://.test/highway_drive")
	DirAccess.make_dir_recursive_absolute(out)
	moving = true
	var t := 0.0
	var next_still := 0.0
	var next_look := 0.0
	var seen := {}
	var looks := 0
	var near_mid := 0
	var over_mid := 0
	var over_edge := 0
	var sum := 0.0
	var told := 0
	var clock := Time.get_ticks_usec()
	while along < length - 60.0 and t < secs:
		await get_tree().process_frame
		t = along / SPEED
		if t >= next_still:
			next_still += 3.0
			var img := get_viewport().get_texture().get_image()
			var to := out.path_join("drive_%03d_x%d_z%d.png" % [int(t), int(at(along).x), int(at(along).z)])
			WorkerThreadPool.add_task(func(): img.save_png(to))
		if t >= next_look:
			next_look += 0.5
			for c in ambient.cars:
				if not is_instance_valid(c["node"]):
					continue
				var w = city.way_of(c["a"], c["b"])
				if w == null or str(w["name"]) != "old_highway":
					continue
				var a: Vector3 = city.ways.pos(c["a"])
				var b: Vector3 = city.ways.pos(c["b"])
				var dir := Vector2(b.x - a.x, b.z - a.z).normalized()
				var p: Vector3 = c["node"].global_position
				var rel := Vector2(p.x - a.x, p.z - a.z)
				var off := rel.dot(Vector2(-dir.y, dir.x))
				var fr := rel.dot(dir) / maxf(0.1, Vector2(b.x - a.x, b.z - a.z).length())
				if fr < 0.0 or fr > 1.0:
					continue
				looks += 1
				seen[c["node"].get_instance_id()] = true
				sum += off
				near_mid += int(absf(off - 2.125) < 0.6)
				over_mid += int(off < 0.9)
				over_edge += int(off > 3.35)
				if (off < 0.4 or off > 4.2) and told < 40:
					told += 1
					print("HIGHWAYDRIVE far off its lane: %.2f m right of the middle line at x %.0f z %.0f, %.0f s, its dodge %.2f, its wait %.1f" % [off, p.x, p.z, t, float(c.get("dodge", 0.0)), float(c.get("wait", 0.0))])
	moving = false
	print("HIGHWAYDRIVE: %d cars seen on the highway, %d looks, on average %.2f m right of the middle line (lane middle 2.13); within 0.6 m of it %.1f%%, side over the middle line %.1f%%, side over the edge line %.1f%%" % [
		seen.size(), looks, sum / maxf(1, looks), 100.0 * near_mid / maxf(1, looks), 100.0 * over_mid / maxf(1, looks), 100.0 * over_edge / maxf(1, looks)])
	print("HIGHWAYDRIVE: %.0f m driven in %.0f s of real time" % [along, (Time.get_ticks_usec() - clock) / 1000000.0])
	print("HIGHWAYDRIVE: DONE")
	await get_tree().create_timer(1.5).timeout
	get_tree().quit()
