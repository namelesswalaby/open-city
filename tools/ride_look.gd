extends Node
## Pictures: inside the metro, the train and the bus, by day and at night (pool P84, the PC's look pass).
## On the region, with a window (the pictures are what it is for):
##     -- --map=base:region --host --ridelook --port=24611 [--out=ride_look] [--ridelook-only=bus]
## A real car of the line's kind (core/trains.gd's _make_car, its model and glass) is stood on the
## track where named in PLACES (the Ditch Line in its tunnel and in the open, the Quarry Branch on
## its deck), and a bus (base:bus) at the spawn; a camera inside each, down the aisle and out of a
## side window, at 13:00 and 22:00. The player comes along hidden, so the blocks round it load.
## Saves .test/<out>/<place>_<view>_<hour>.png and prints RIDESHOT lines. No verdicts: the checks
## for what the pictures showed are in --ridecheck (tools/ride_check.gd).

const RideLights := preload("res://core/ride_lights.gd")
const PLACES := [
	{"name": "metro_tunnel", "line": "ditch_line", "at": 82},    # (run points: the box is 54 to 98, South Ditch at 65)
	{"name": "metro_open", "line": "ditch_line", "at": 30},
	{"name": "train_deck", "line": "quarry_line", "at": 120},
	{"name": "train_open", "line": "quarry_line", "at": 90},
]
const HOURS := [13.0, 22.0]

var main: Node
var cam: Camera3D
var dir := ""
var lit_bus: Node = null
var night := false


func _ready() -> void:
	process_physics_priority = 100     # (after the vehicles' own step, which turns a parked bus's lights off)


func _physics_process(_delta: float) -> void:
	if is_instance_valid(lit_bus):
		lit_bus.set("lights_on", night)


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:day_length", 0.0)
	var only := ""
	var folder := "ride_look"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--ridelook-only="):
			only = arg.get_slice("=", 1)
		if arg.begins_with("--out="):
			folder = arg.get_slice("=", 1)
	dir = ProjectSettings.globalize_path("res://.test/" + folder)
	DirAccess.make_dir_recursive_absolute(dir)
	get_window().size = Vector2i(1280, 720)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	while main.trains.lines == null:
		await get_tree().physics_frame
	Net.ui_open = false
	cam = Camera3D.new()
	cam.far = 2500.0
	cam.fov = 70.0
	main.add_child(cam)
	var me: Node3D = main.local_player()
	me.visible = false
	var trains: Node = main.trains
	for p: Dictionary in PLACES:
		if only != "" and not str(p["name"]).begins_with(only):
			continue
		var pt: Vector3 = trains.lines.list[str(p["line"])]["run"][int(p["at"])]
		var ride: String = trains.lines.ride_of[str(p["line"])]       # (the Quarry Branch rides on from the Ditch Line)
		var along: float = trains.lines.nearest(ride, pt.x, pt.z)["along"]
		p = p.duplicate()
		p["line"] = ride
		var car: Dictionary = trains.circuits[ride]["car"]
		var body: AnimatableBody3D = trains._make_car(car, false, false)
		body.name = "RideLookCar"
		main.add_child(body)
		var pf: Vector3 = trains.track_point(str(p["line"]), "out", along + 6.0)
		var pb: Vector3 = trains.track_point(str(p["line"]), "out", along - 6.0)
		body.global_transform = Transform3D(Basis.looking_at((pf - pb).normalized(), Vector3.UP), (pf + pb) / 2.0)
		var fl := float(car["floor"])
		var hw := float(car["width"]) / 2.0
		var views := [
			["aisle", Vector3(0.0, fl + 1.6, 8.0), Vector3(0.0, fl + 1.3, -8.0)],
			["window", Vector3(-hw + 0.7, fl + 1.35, 1.0), Vector3(hw + 4.0, fl + 1.1, -1.5)],
		]
		await _shots(str(p["name"]), body, views, me)
		me.position += Vector3(0, 0, 40)              # (off the car before it goes: the hidden player may stand on its roof)
		await _wait(0.5)
		body.queue_free()
		await get_tree().physics_frame
	if only == "" or only == "bus":
		var s: Array = main.map.get("spawn", [0, 1, 6])
		var at: Vector3 = main.ground(Vector3(float(s[0]) + 8.0, 1.0, float(s[2])))
		var bus: Node3D = main.spawn_entity({"id": "base:bus", "xform": Transform3D(Basis(), at + Vector3(0, 0.8, 0)), "transient": true})
		await _wait(1.5)
		(bus as RigidBody3D).freeze = true
		var box := _local_box(bus)
		print("RIDELOOK bus box ", box)
		var floor_y := box.position.y + 0.45
		var front := box.end.z                 # (+z is a vehicle's front: core/vehicle.gd's headlights)
		var back := box.position.z
		var hx := box.size.x / 2.0 + box.position.x
		var views := [
			["aisle", Vector3(0.0, floor_y + 1.6, back + 1.5), Vector3(0.0, floor_y + 1.2, front - 1.0)],
			["window", Vector3(-hx + 0.6, floor_y + 1.2, 0.0), Vector3(hx + 4.0, floor_y + 1.0, -1.0)],
			["front", Vector3(-0.3, floor_y + 1.7, front - 3.0), Vector3(-0.3, floor_y + 1.0, front + 6.0)],
		]
		await _shots("bus", bus, views, me)
	get_tree().quit()


func _shots(place: String, body: Node3D, views: Array, me: Node3D) -> void:
	for hour: float in HOURS:
		Rules.set_value("base:time_of_day", hour)
		lit_bus = body if "lights_on" in body else null
		night = hour >= 19.0 or hour < 6.0      # (a bus in service has its lights on at night; a parked one is dark: held on here, after its own step)
		# (item 217: a train's car at night dims while it runs and comes up while it stands at a station,
		# core/ride_lights.gd; stood still here, it is shown both ways)
		var modes: Array = [["", -1]]
		if night and body.get_node_or_null("RideLights") != null:
			modes = [["_station", 1], ["_running", 0]]
		for mode: Array in modes:
			RideLights.standing_test = int(mode[1])
			for v: Array in views:
				var from: Vector3 = body.global_transform * (v[1] as Vector3)
				var to: Vector3 = body.global_transform * (v[2] as Vector3)
				me.position = main.ground(Vector3(from.x, 1.0, from.z))
				me.velocity = Vector3.ZERO
				main.city.refresh()
				cam.look_at_from_position(from, to, Vector3.UP)
				cam.current = true
				await _wait(2.5 if mode[1] < 0 else 4.0)
				await RenderingServer.frame_post_draw
				var file := "%s_%s_%02d%s" % [place, v[0], int(hour), mode[0]]
				get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))
				print("RIDESHOT ", file)
		RideLights.standing_test = -1


## The vehicle's meshes' box in its own space.
func _local_box(v: Node3D) -> AABB:
	var box := AABB()
	var first := true
	var inv := v.global_transform.affine_inverse()
	for mi: Node in v.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.mesh == null or not m.is_visible_in_tree():
			continue
		var b: AABB = (inv * m.global_transform) * m.mesh.get_aabb()
		if first:
			box = b
			first = false
		else:
			box = box.merge(b)
	return box


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
