extends Node3D
## West 1. The floor under this station's trolleys is flat, even at the
## painted borders. Let a walker roll one out by walking into the handle.
## The host reads the same on-foot motion used for pedestrian contact.

var carts: Dictionary[RigidBody3D,PhysicsMaterial] = {}
var wheels := PhysicsMaterial.new()


func _ready() -> void:
	if not multiplayer.is_server():
		set_physics_process(false)
		return
	# The stock box has full sliding friction and pitches onto its nose.
	# The casters roll until they leave the station floor.
	wheels.friction = .29
	var lane := Area3D.new()
	lane.collision_layer = 0
	lane.collision_mask = 1
	lane.position = Vector3(44.5,1,0)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(36,2.2,166)
	shape.shape = box
	lane.add_child(shape)
	lane.body_entered.connect(_enter)
	lane.body_exited.connect(_leave)
	add_child(lane)


func _enter(body: Node3D) -> void:
	if body is RigidBody3D and body.get("def_id")=="base:shopping_trolley":
		carts[body as RigidBody3D] = body.physics_material_override
		body.physics_material_override = wheels


func _leave(body: Node3D) -> void:
	if body is RigidBody3D and carts.has(body):
		body.physics_material_override = carts[body as RigidBody3D]
		carts.erase(body)


func _exit_tree() -> void:
	for cart in carts.keys():
		if is_instance_valid(cart):
			_leave(cart)


func _physics_process(delta: float) -> void:
	if carts.is_empty():
		return
	var main := get_tree().current_scene
	if main.get("players")==null:
		return
	for player in main.players.get_children():
		var walk: Vector3 = player.foot_v
		if player.in_car or player.dead or walk.length_squared()<.04:
			continue
		for cart in carts:
			if cart.freeze or cart.holder!=0 or cart.global_basis.y.y<.87:
				continue
			# Nearest point on the basket. Only horizontal pressure rolls it.
			var p := cart.to_local(player.global_position)
			if absf(p.y+.505)>.17 or absf(p.x)>.80 or absf(p.z)>1.0:
				continue
			var edge := Vector3(clampf(p.x,-.28,.28),p.y,clampf(p.z,-.48,.48))
			var normal := cart.global_basis*(edge-p)
			normal.y = 0
			# A remote body trails the person pushing it by a few frames.
			var reach := .40 if player.is_local else .51
			if normal.length_squared()>reach*reach:
				continue
			normal = normal.normalized()
			var pressure := walk.dot(normal)
			if pressure<.16:
				continue
			# Remote foot motion is sampled after contact has slowed the walker.
			# Keep the cart rolling while a guest is still walking into it.
			var speed := clampf(pressure,1.75,1.92)
			var change := clampf(speed-cart.linear_velocity.dot(normal),0,28*delta)
			if change>0:
				cart.apply_central_impulse(normal*change*cart.mass)
