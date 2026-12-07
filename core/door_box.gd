extends RefCounted
## A doorway's solid: a still body with one box, on while the door is shut, drawn while it is shut so
## a shut door is seen to be shut. Shared by a home's locked door (core/home.gd, H4) and a shop shut
## for the night (core/hours_keeper.gd, the people's day T5), so both shut the same way: the box is
## stood on every machine, because a guest moves its own body and its own machine must have the wall.
## Some bodies are let through (excepted): a home's owner; anybody inside a shop at closing.
##
##     var d := DoorBox.make(parent, size, look)       # {body, shape, mesh, shut, excepted}
##     DoorBox.set_shut(d, true)
##     DoorBox.let_through(d, body, true)

## A new doorway box under `parent`, open (not solid, not drawn). `size` is the gap's box. `body_script`
## (a script extending StaticBody3D, or null) makes the body something more: a shop's lock that a shot
## or a ram breaks (core/shop_lock.gd).
static func make(parent: Node3D, size: Vector3, look: Material, name: String = "DoorLeaf", body_script: Script = null) -> Dictionary:
	var body: StaticBody3D = StaticBody3D.new() if body_script == null else body_script.new()
	body.name = name
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	shape.disabled = true
	body.add_child(shape)
	var leaf := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	leaf.mesh = mesh
	leaf.material_override = look
	leaf.visible = false
	body.add_child(leaf)
	parent.add_child(body)
	return {"body": body, "shape": shape, "mesh": leaf, "shut": false, "excepted": []}


## Solid and drawn while shut; neither while open. Nothing is done when it is already so.
static func set_shut(d: Dictionary, shut: bool) -> void:
	if bool(d["shut"]) == shut:
		return
	d["shut"] = shut
	var shape: CollisionShape3D = d["shape"]
	if shape.is_inside_tree():
		shape.set_deferred("disabled", not shut)
	else:
		shape.disabled = not shut
	(d["mesh"] as MeshInstance3D).visible = shut


## Let a body through the box (or no longer). Both ways: a collision exception on the pair.
static func let_through(d: Dictionary, who: Node, through: bool) -> void:
	var list: Array = d["excepted"]
	var body: StaticBody3D = d["body"]
	list.assign(list.filter(func(n): return is_instance_valid(n)))
	if through == list.has(who):
		return
	if not who is PhysicsBody3D or not is_instance_valid(body):
		return
	if through:
		(who as PhysicsBody3D).add_collision_exception_with(body)
		list.append(who)
	else:
		(who as PhysicsBody3D).remove_collision_exception_with(body)
		list.erase(who)


static func is_through(d: Dictionary, who: Node) -> bool:
	return (d["excepted"] as Array).has(who)
