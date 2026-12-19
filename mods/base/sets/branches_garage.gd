extends "res://core/blocks/glow.gd"
## East 1. All positions use the same (u, height, v) frame as branches_parking.py.
## Build once when the block streams in. No polling and no shadow maps.

const STOP := preload("res://mods/base/models/kit_wheel_stop.glb")
const AISLES := [72.0, 90.0, 108.0]
const FLOORS := [17.5, 21.0]


func _ready() -> void:
	roles = {"lamp": Color("ffdfab")}
	power = 1.35
	super._ready()
	# The upper frame casts shadows. Paint and light fittings under
	# the decks do not need another pass through each shadow cascade.
	for part: MeshInstance3D in find_children("Fittings", "MeshInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_stops()
	# The ramps and footway use authored sockets on their narrow raceways.
	for socket: Node3D in find_children("Walk_*", "Node3D", true, false):
		var p := socket.position
		_down(p, 7.2 if p.y > 21 else 5.54, 3.7 if p.y > 21 else 2.4)
	for socket: Node3D in find_children("Incline_*", "Node3D", true, false):
		_down(socket.position, 10.0, 4.6)
	_pool(Vector3(3.31, 29.1, 110.85), 6.2, 2.45, 43.0)
	for v: float in AISLES:
		for i in 10:
			var u := 8.125 + 8.25 * i
			_down(Vector3(u, 20.19, v), 6.8, 3.0)
			_down(Vector3(u, 25.30, v), 7.45, 4.9)
	for y: float in [10.5, 17.5, 21.0, 34.35]:
		_pool(Vector3(0.25, y + 2.39, 109.38), 3.65, 1.55)
		if y > 10.5:
			_pool(Vector3(2.80, y + 2.06, 110.62), 4.1, 1.8, 39.0)
	_pool(Vector3(-4.54, 12.85, 110.62), 4.5, 1.83)
	_pool(Vector3(-8.32, 12.39, 110.62), 4.65, 1.95)
	# Existing lights at the returns of the seven switchbacks.
	for y: float in [10.5, 14.0, 17.5, 21.0, 24.3375, 27.675, 31.0125]:
		_pool(Vector3(-6.30, y + 3.91, 113.20), 4.35, 1.57)
		_pool(Vector3(-0.77, y + 2.32, 113.84), 3.8, 1.39)


func _mount(fixture: Light3D, p: Vector3, energy: float, fade: float) -> void:
	fixture.position = p
	fixture.light_color = Color("ffe2b7")
	fixture.light_energy = energy
	fixture.distance_fade_enabled = true
	fixture.distance_fade_begin = fade
	fixture.distance_fade_length = 10.0
	add_child(fixture)


func _down(p: Vector3, reach: float, energy: float) -> void:
	var fixture := SpotLight3D.new()
	fixture.rotation.x = -PI / 2.0
	fixture.spot_angle = 74.0
	fixture.spot_range = reach
	fixture.spot_attenuation = 0.76
	fixture.spot_angle_attenuation = 0.54
	_mount(fixture, p, energy, 19.0)


func _pool(p: Vector3, reach: float, energy: float, fade := 12.0) -> void:
	var fixture := OmniLight3D.new()
	fixture.omni_range = reach
	fixture.omni_attenuation = 0.88
	_mount(fixture, p, energy, fade)


func _stops() -> void:
	# The kit's bevelled concrete stop is a visual marker, never a physics
	# obstacle on the walking route. One batch per aisle per deck.
	var kit := STOP.instantiate()
	var part: MeshInstance3D = kit.find_children("*", "MeshInstance3D", true, false)[0]
	var source := part.mesh
	kit.free()
	for y: float in FLOORS:
		for v: float in AISLES:
			var places := PackedVector3Array()
			for direction in [-1.0, 1.0]:
				for i in 29:
					var edge := 6.0 + 2.75 * i
					# Same missing bays as stalls() around the P1-P2 ramp.
					if v == AISLES[0] and direction < 0 and edge >= 38.0 and edge <= 71.0:
						continue
					places.append(Vector3(edge + 1.375, y, v + direction * 8.20))
			var batch := MultiMesh.new()
			batch.transform_format = MultiMesh.TRANSFORM_3D
			batch.mesh = source
			batch.instance_count = places.size()
			for i in places.size():
				batch.set_instance_transform(i, Transform3D(Basis.IDENTITY, places[i]))
			var row := MultiMeshInstance3D.new()
			row.multimesh = batch
			row.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			row.visibility_range_end = 83.0
			add_child(row)
