extends Node3D
## Local cushion centres and yaw from art/branches_{lounge,estate} and the
## flat couch plans. The east estate reflects the west about x=24.
@export var places: Array = []
@export var east := false
var _world := {}
var _room := ""

var seat_places: Dictionary:
	get:
		if _world.is_empty():
			for i in places.size():
				var c: Array = places[i]
				var x: float = 48.0-c[0] if east else c[0]
				var yaw: float = -c[3] if east else c[3]
				var local := Transform3D(Basis(Vector3.UP,yaw),Vector3(x,c[1],c[2]))
				_world["fixed:room:%s:%d" % [_room,i]] = global_transform*local
		return _world


func _ready() -> void:
	# A block's elevation is final only after the parent enters the tree.
	_register.call_deferred()


func _register() -> void:
	if not is_inside_tree():
		return
	var p := global_position*10
	_room = "%d,%d,%d,%d" % [roundi(p.x),roundi(p.y),roundi(p.z),roundi(global_basis.z.x*100)+1000*roundi(global_basis.z.z*100)]
	add_to_group("seat_floor_%d" % roundi(global_position.y))
	add_to_group("seat_room_"+_room)
