extends "res://core/blocks/glow.gd"
## East 1. All positions use the same (u, height, v) frame as branches_parking.py.
## Build once when the block streams in. No polling and no shadow maps.

const STOP := preload("res://mods/base/models/kit_wheel_stop.glb")
const CLEARANCE := preload("res://mods/base/models/kit_clearance_bar.glb")
const PLATE := preload("res://mods/base/models/kit_level_sign.glb")
const LEVELS := [preload("res://mods/base/sets/branches_signs/level_p1.svg"),
		preload("res://mods/base/sets/branches_signs/level_p2.svg")]
const LIMIT := preload("res://mods/base/sets/branches_signs/clearance.svg")
const ACCESS := preload("res://mods/base/sets/branches_signs/van_accessible.svg")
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
	_markers()
	# Sign posts stand on end caps and walls outside the apron, so
	# drivers have both approach lanes and walkers the whole tread.
	var signs := preload("res://mods/base/sets/branches_route.gd")
	signs.apron(self)
	_pool(Vector3(96,20.94,63.5),6.6,2.7,37.0)
	_pool(Vector3(102,20.94,63.5),5.9,2.0,37.0)
	signs.panel(self,"reservoir_l",Vector3(104.52,18.55,115.65),Vector3.LEFT,.60)
	signs.panel(self,"reservoir_l",Vector3(2.85,17.5,117.82),Vector3.FORWARD,1.68)
	signs.panel(self,"riverwalk_return",Vector3(83,17.5,116.48),Vector3.RIGHT,2.75,true)
	signs.panel(self,"residents_turn_r",Vector3(74,17.5,70.55),Vector3.RIGHT,2.75,true)
	signs.panel(self,"reservoir_r",Vector3(4.65,17.5,110.625),Vector3.LEFT,2.75,true)
	for socket: Node3D in find_children("Verge_*", "Node3D", true, false):
		_pool(socket.position, 3.9, 1.3, 25.0)
	for socket: Node3D in find_children("Entry_*", "Node3D", true, false):
		_pool(socket.position, 6.0, 2.4, 42.0)
	for socket: Node3D in find_children("AccessLight_*", "Node3D", true, false):
		var upper := socket.position.y > 21
		_down(socket.position, 6.9 if upper else 4.6, 3.15 if upper else 1.85)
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


func _batch(label: String, source: Mesh, poses: Array[Transform3D], reach: float) -> void:
	if poses.is_empty():
		return
	var b := MultiMesh.new()
	b.transform_format = MultiMesh.TRANSFORM_3D
	b.mesh = source
	b.instance_count = poses.size()
	for i in poses.size():
		b.set_instance_transform(i, poses[i])
	var row := MultiMeshInstance3D.new()
	row.name = label
	row.multimesh = b
	row.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	row.visibility_range_end = reach
	add_child(row)


func _stops() -> void:
	# Each socket marks the first stop in an uninterrupted painted run.
	# The Blender model supplies the count, so ramp turns and transfer
	# aisles remain empty. One visual batch per aisle on each deck.
	var kit := STOP.instantiate()
	var part: MeshInstance3D = kit.find_children("*", "MeshInstance3D", true, false)[0]
	var source := part.mesh
	kit.free()
	var runs := find_children("Stops_*", "Node3D", true, false)
	for y: float in FLOORS:
		for aisle in AISLES.size():
			var places: Array[Transform3D] = []
			for start: Node3D in runs:
				var fields := String(start.name).split("_")
				if not is_equal_approx(start.position.y, y) or (fields[2].to_int() >> 1) != aisle:
					continue
				for i in fields[-1].to_int():
					places.append(Transform3D(Basis.IDENTITY, start.position + Vector3.RIGHT * i * 2.75))
			_batch("Stops%d_%d" % [int(y), aisle], source, places, 83.0)


func _ink(label: String, ink: Texture2D, size: Vector2, poses: Array[Transform3D]) -> void:
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_texture = ink
	paint.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var quad := QuadMesh.new()
	quad.size = size
	quad.material = paint
	_batch(label, quad, poses, 70.0)


func _markers() -> void:
	# Column plates stay above the sleeves. Use only the wall part of
	# the kit. Its hanging twin would be in headroom below the slab.
	var model := PLATE.instantiate()
	var plate: MeshInstance3D = model.find_child("Plate", true, false)
	for level in FLOORS.size():
		var plates: Array[Transform3D] = []
		var labels: Array[Transform3D] = []
		for u in [28.75, 78.25]:
			for aisle in AISLES:
				var d := -1 if aisle == 72.0 else 1
				var mount := Transform3D(Basis(Vector3.UP, PI if d < 0 else 0.0),
						Vector3(u, FLOORS[level]+1.84, aisle-d*8.68))
				plates.append(mount)
				labels.append(mount.translated_local(Vector3(0,.37,.031)))
		var mesh: Mesh = plate.mesh.duplicate()
		for j in mesh.get_surface_count():
			if mesh.surface_get_material(j).resource_name == "level_colour":
				mesh.surface_set_material(j, Look.mat(Color("598378") if level == 0 else Color("aa6848")))
		_batch("Plates%d" % level, mesh, plates, 74.0)
		_ink("Level%d" % level, LEVELS[level], Vector2(.54,.40), labels)
	model.free()

	# The east edge is open across all three aisles, including the
	# north route to P2. Mark the inbound halves only. No gate.
	var bars: Array[Transform3D] = []
	var fronts: Array[Transform3D] = []
	for v: float in AISLES:
		var mount := Transform3D(Basis(Vector3.UP, PI*.5), Vector3(91.66,17.5,v-1.65 if v != 108.0 else 105.95))
		bars.append(mount)
		fronts.append(mount.translated_local(Vector3(0,2.615,.075)))
	var bar := CLEARANCE.instantiate()
	for part: MeshInstance3D in bar.find_children("*", "MeshInstance3D", true, false):
		var poses: Array[Transform3D] = []
		for root in bars:
			poses.append(root * part.transform)
		_batch("Limit_" + part.name, part.mesh, poses, 88.0)
	bar.free()
	_ink("Height", LIMIT, Vector2(1.2,.25), fronts)
	var signs: Array[Transform3D] = []
	for socket: Node3D in find_children("Access_*", "Node3D", true, false):
		signs.append(Transform3D(Basis(Vector3.UP, PI), socket.position))
	_ink("Van", ACCESS, Vector2(.48,.58), signs)
