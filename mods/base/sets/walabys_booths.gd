extends Node3D
## Two places per bench on the four window tables from art/walabys_store.py.
var seat_places := {}


func _ready() -> void:
	# The city may set the block elevation after its children are ready.
	await get_tree().physics_frame
	for z in [14,7,0,-7]:
		for side in [-1,1]:
			for half in [-1,1]:
				var key := "fixed:walabys:%d,%d,%d" % [z,side,half]
				var at := Vector3(42.5+.51*half,.50,z+1.02*side)
				seat_places[key] = global_transform*Transform3D(Basis(Vector3.UP,0 if side>0 else PI),at)
	add_to_group("fixed_seats")
