extends Node
## Item 602. Route panels outside the garage, on the region only. The same
## landmarks serve the host and a joining client. No replicated entities.
const Signs := preload("res://mods/base/sets/branches_route.gd")


func _ready() -> void:
	get_tree().scene_changed.connect(_place)
	_place.call_deferred()


func _place() -> void:
	if not is_inside_tree():
		return
	var main := get_tree().current_scene
	if main == null or main.get("map_id") != "base:region" or main.get("world") == null:
		return
	if main.world.has_node("BranchesDirections"):
		return
	var route := Node3D.new()
	route.name = "BranchesDirections"
	main.world.add_child(route)
	# Road centre at the sign, tangent in the direction of travel,
	# offset to the driver's right. At each circle show the actual exit.
	for row in [
		["service_turn_r", 2419.1,-1759.0, -.20,-.98, 17.5],
		["approach_ahead", 2639.6,-2350.2, .84,-.54, 8.5],
		["fields_second", 3954.2,-3188.3, .84,-.54, 8.5],
		["approach_ahead", 4120.8,-3294.5, .84,-.54, 8.5],
		["town_fourth", 7890.8,-4776.9, .63,-.78, 8.5],
		["lake_turn_l", 7710.0,-5170.0, -.6,-.8, 8.0],
		["service_turn_l", 6809.6,-5425.5, -.988,-.157, 8.0],
		["service_turn_r", 6692.4,-5440.8, .995,.1, 8.0],
	]:
		var forward := Vector3(row[3],0,row[4]).normalized()
		var p := Vector3(row[1],0,row[2]) + forward.cross(Vector3.UP) * float(row[5])
		p.y = main.city.height(p.x,p.z)
		Signs.panel(route,row[0],p,-forward,2.25)
	# Opposite the uphill walker, then on the dry verge, just off the
	# path rather than in the water or in the service road.
	for row in [
		["crossing",6760.35,-5428.53, .27,.963],
		["reservoir_ahead",6763.2,-5445.0, -.05,1],
		["parking_return",6758.55,-5441.4, .05,-1],
		["parking_return",6763.8,-5548.0, .05,-1],
		["water_arrival",6770.4,-5576.8, -.05,1],
	]:
		var p := Vector3(row[1],main.city.height(row[1],row[2]),row[2])
		Signs.panel(route,row[0],p,Vector3(row[3],0,row[4]),1.48)
	# Pools at the crossing and shore, then at bends along the footway.
	# Low hoods stay off the stone. Light fades with viewing distance.
	for point in [Vector2(6760.35,-5428.53),Vector2(6758.55,-5441.4),Vector2(6770.4,-5576.8)]:
		_pool(route,point,1.18,7.5)
	for i in 7:
		var z := -5455.0 - i*18
		var point := Vector2(6760.7 + (-5440-z)*.05 + (1.46 if i%2==0 else -1.46),z)
		_pool(route,point,.64,5.1)


func _pool(route: Node3D, point: Vector2, height: float, reach: float) -> void:
	var p := Vector3(point.x,get_tree().current_scene.city.height(point.x,point.y),point.y)
	var lamp := OmniLight3D.new()
	lamp.position = p + Vector3.UP*height
	lamp.omni_range = reach
	lamp.omni_attenuation = .7
	lamp.light_color = Color("ffe0a9")
	lamp.light_energy = 2.2
	lamp.distance_fade_enabled = true
	lamp.distance_fade_begin = 26
	lamp.distance_fade_length = 9
	route.add_child(lamp)
	var hood := StandardMaterial3D.new()
	hood.albedo_color = Color("254a43")
	var lens := StandardMaterial3D.new()
	lens.albedo_color = Color("ffdfab")
	lens.emission_enabled = true
	lens.emission = Color("ffcb85")
	lens.emission_energy_multiplier = 2.5
	for spec in [[.16,height+.06,.16,height*.5-.13,hood],[.17,.085,.17,height-.065,lens],[.22,.07,.22,height+.01,hood]]:
		var mesh := BoxMesh.new()
		mesh.size = Vector3(spec[0],spec[1],spec[2])
		mesh.material = spec[4]
		Signs.mount(route,mesh,p+Vector3.UP*spec[3],72)
