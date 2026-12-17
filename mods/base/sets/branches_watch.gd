extends "res://mods/base/sets/branches_sofas.gd"
## The south bank's existing loggia is drawn in branches_exterior.loggia.
## At the rail the bench faces +Z. Keep both ends of the aisle open.


func _ready() -> void:
	for i in 4:
		places.append([-1.21+.72*i,.528,-3.60,PI])
	super()
	var kit := Mods.model(Mods.dir_of("base").path_join("models/branches_watch.glb"))
	if kit!=null:
		add_child(kit)
	var body := StaticBody3D.new()
	add_child(body)
	for x in [-1.76,1.76]:
		_case(body,Vector3(x,.52,-1.04),Vector3(.98,1.04,.6))
	_case(body,Vector3(2.24,.264,-3.65),Vector3(.69,.53,.5))


func _case(body: StaticBody3D, at: Vector3, size: Vector3) -> void:
	var shape := CollisionShape3D.new()
	shape.position = at
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
