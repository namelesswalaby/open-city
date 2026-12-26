extends Node3D
## In a block scene: a fairground ride with a part that goes round (a big wheel, a spinner). Put the model
## under this node. The angle is read from the clock, as core/blocks/turn.gd's is: nothing is sent.
## Its many plain colors are painted into its corners, one material for each part of it, so a ride costs
## a draw a part and not a draw a color.

@export var part := "wheel"             # the node of the model that goes round
@export var axis := Vector3.BACK        # about this, in its own frame
@export var rpm := 1.5
@export var upright := "gondola_"       # what hangs from it and stays level: nodes whose names begin so ("" for none)

var _turning: Node3D
var _rest := Basis()
var _hang: Array = []


func _ready() -> void:
	for mi: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		_one_color_each(mi)
	_turning = find_child(part, true, false) as Node3D
	if _turning == null:
		set_process(false)
		return
	_rest = _turning.basis
	if upright != "":
		for n in _turning.get_children():
			if n is Node3D and str(n.name).begins_with(upright):
				_hang.append(n)


func _process(_delta: float) -> void:
	var a := fposmod(Time.get_ticks_msec() / 1000.0 * rpm / 60.0 * TAU, TAU)
	_turning.basis = _rest * Basis(axis.normalized(), a)
	for n: Node3D in _hang:
		n.basis = Basis(axis.normalized(), -a)


static func _one_color_each(mi: MeshInstance3D) -> void:
	if mi.mesh == null or mi.mesh.get_surface_count() < 2:
		return
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var ix := PackedInt32Array()
	for s in mi.mesh.get_surface_count():
		var arrays := mi.mesh.surface_get_arrays(s)
		var mat := mi.get_active_material(s)
		var color: Color = (mat as BaseMaterial3D).albedo_color if mat is BaseMaterial3D else Color.GRAY
		var from := v.size()
		v.append_array(arrays[Mesh.ARRAY_VERTEX])
		n.append_array(arrays[Mesh.ARRAY_NORMAL])
		for i in (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size():
			c.append(color)
		if arrays[Mesh.ARRAY_INDEX] != null and not (arrays[Mesh.ARRAY_INDEX] as PackedInt32Array).is_empty():
			for i: int in arrays[Mesh.ARRAY_INDEX]:
				ix.append(from + i)
		else:
			for i in range(from, v.size()):
				ix.append(i)
	var made := []
	made.resize(Mesh.ARRAY_MAX)
	made[Mesh.ARRAY_VERTEX] = v
	made[Mesh.ARRAY_NORMAL] = n
	made[Mesh.ARRAY_COLOR] = c
	made[Mesh.ARRAY_INDEX] = ix
	var one := ArrayMesh.new()
	one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, made)
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 0.7
	one.surface_set_material(0, paint)
	mi.mesh = one
