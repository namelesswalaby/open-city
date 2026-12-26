extends Node3D
## In a block scene: strings of small lamps hung between places, lit while the street lamps are
## (core/daylight.gd). `runs`: each a string, [[x, y, z], [x, y, z]] in the node's own frame. One draw
## for all the bulbs, one for the wires.

const Daylight := preload("res://core/daylight.gd")

@export var runs: Array = []
@export var apart := 1.0            # metres between bulbs
@export var sag := 0.45             # metres a string hangs down in its middle
@export var color := Color("#ffd98a")

var lit := false                    # (the checks read it)
var _bulbs: StandardMaterial3D
var _lamps: Array = []


func _ready() -> void:
	var at: Array = []
	var wire := PackedVector3Array()
	for r: Array in runs:
		var a := Vector3(float(r[0][0]), float(r[0][1]), float(r[0][2]))
		var b := Vector3(float(r[1][0]), float(r[1][1]), float(r[1][2]))
		var n := maxi(2, int(a.distance_to(b) / apart))
		var last := a
		for i in range(1, n + 1):
			var t := float(i) / n
			var p := a.lerp(b, t) + Vector3.DOWN * sag * 4.0 * t * (1.0 - t)
			wire.append_array([last, p])
			if i < n:
				at.append(p + Vector3.DOWN * 0.08)
			last = p
		var lamp := OmniLight3D.new()
		lamp.light_color = color
		lamp.light_energy = 1.3
		lamp.omni_range = 11.0
		lamp.distance_fade_enabled = true
		lamp.distance_fade_begin = 90.0
		lamp.position = a.lerp(b, 0.5) + Vector3.DOWN * (sag + 0.3)
		add_child(lamp)
		_lamps.append(lamp)
	if at.is_empty():
		return
	_bulbs = StandardMaterial3D.new()
	_bulbs.albedo_color = color
	_bulbs.emission = color
	_bulbs.emission_energy_multiplier = 2.5
	var bulb := BoxMesh.new()
	bulb.size = Vector3(0.1, 0.14, 0.1)
	bulb.material = _bulbs
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = bulb
	many.instance_count = at.size()
	for i in at.size():
		many.set_instance_transform(i, Transform3D(Basis(), at[i]))
	var shown := MultiMeshInstance3D.new()
	shown.name = "Bulbs"
	shown.multimesh = many
	shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shown.visibility_range_end = 260.0
	add_child(shown)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = wire
	var line := ArrayMesh.new()
	line.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, arrays)
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color("#2b2723")
	dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	line.surface_set_material(0, dark)
	var hung := MeshInstance3D.new()
	hung.name = "Wire"
	hung.mesh = line
	hung.visibility_range_end = 90.0
	add_child(hung)
	_switch(Daylight.lamps)


func _process(_delta: float) -> void:
	if Daylight.lamps != lit:
		_switch(Daylight.lamps)


func _switch(on: bool) -> void:
	lit = on
	_bulbs.emission_enabled = on
	for lamp: OmniLight3D in _lamps:
		lamp.visible = on
