extends Node3D

const Proof = preload("res://playground/proof.gd")
const Prop = preload("res://playground/part.gd")
var stock: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://playground/stock.json"))
var players := Node3D.new()
var eye := Camera3D.new()
var pieces: Array[Prop] = []
var links: Array = []
var mark := -1
var socket := Vector3.ZERO
var held := -1
var reach := 0.0
var hoop := TorusMesh.new()
var hud := Label.new()
var note := "Pick up a beam and park it overhead."
var args := OS.get_cmdline_user_args()
var rigs := preload("res://playground/rigs.gd").new()
var steps := preload("res://playground/steps.gd").new()
var testing := "--steps" in args or "--models" in args or rigs.demo or "--swing" in args or "--stock" in args or "--ride" in args or "--burst" in args or "--motion" in args
var scraps := {}
var spares := {}
var pending: Array[int] = []
var riders := {} # peer -> part
var badges := {}
var driving := {}
var last_drive := {}
var follow := -1
var saved_eye := Transform3D.IDENTITY

func vec(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])

var replica := false
var guest
var markers: Array = []

func _ready():
	if not replica and not Engine.has_meta("yard_offline"):
		Net.host_offline()
		if "--serve" in args or testing:
			if testing:
				# The guest subtree has only a yard, no second set of autoloads.
				multiplayer.peer_connected.disconnect(Mods._on_peer_connected)
				multiplayer.peer_connected.disconnect(Rules._on_peer_connected)
			if Net.host(int(stock.port)) != OK:
				print("PORT BUSY: FAIL")
				get_tree().quit(1)
				return
			multiplayer.peer_connected.connect(arrive)
			multiplayer.peer_disconnected.connect(depart)
		for arg in args:
			if arg.begins_with("--visit="):
				multiplayer.server_disconnected.connect(lost)
				multiplayer.connection_failed.connect(lost)
				if Net.join(arg.trim_prefix("--visit="), int(stock.port)) != OK:
					lost()
					return
	hoop.rings = 20
	hoop.ring_segments = 6
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(stock.flash)
	hoop.material = mat
	# A flat apron has no occluders.
	get_viewport().use_occlusion_culling = false
	get_viewport().msaa_3d = int(stock.msaa) as Viewport.MSAA
	if not replica:
		RenderingServer.directional_shadow_atlas_set_size(int(stock.shadow_size),true)
	steps.setup(self)
	rigs.name = "Tools"
	add_child(rigs)
	add_child(players)
	eye.name = str(multiplayer.get_unique_id())
	players.add_child(eye)
	eye.position = vec(stock.eye)
	eye.rotation.x = -0.12
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -33, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = stock.return_radius
	add_child(sun)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(stock.sky)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_energy = 0.4
	env.ambient_light_color = Color.WHITE
	eye.environment = env
	var floor_body := StaticBody3D.new()
	var box := BoxShape3D.new()
	box.size = vec(stock.ground)
	var col := CollisionShape3D.new()
	col.shape = box
	floor_body.add_child(col)
	add_child(floor_body)
	floor_body.position.y = -box.size.y / 2
	block(floor_body, box.size, Color(stock.floor))
	for pile in (stock.demo if "--swing" in args else stock.piles):
		var size := vec(stock.parts[pile[0]].size)
		var count := int(pile[3])
		var cols := int(pile[4])
		var rows := ceili(float(count) / cols / pile[5])
		for n in count:
			var p := Prop.new()
			var column := n % cols
			var row := (n / cols) % rows
			var layer := n / (cols * rows)
			var x: float = pile[1] + (column - (cols-1)*0.5) * (size.x + stock.gap)
			var z: float = pile[2] + (row - (rows-1)*0.5) * (size.z + stock.gap)
			var pos := Vector3(x, (layer+0.5) * (size.y + stock.clearance), z)
			p.make(stock, pile[0], pieces.size(), Transform3D(Basis.IDENTITY, pos))
			# The stock roster is stable. Fragments keep their own dynamic Sync.
			p.get_node("Sync").free()
			add_child(p)
			pieces.append(p)
			if p.spec.has("crush"):
				prepare_half(p)
	share_stock()
	if "--wake" in args and multiplayer.is_server():
		for p in pieces:
			PhysicsServer3D.body_set_state(p.get_rid(),PhysicsServer3D.BODY_STATE_SLEEPING,false)
	add_child(hud)
	hud.position = Vector2(20, 18)
	hud.add_theme_constant_override("outline_size", 6)
	hud.add_theme_color_override("font_outline_color", Color("#11202c"))
	var aim := Label.new()
	add_child(aim)
	aim.text = "" if "--models" in args else "+"
	aim.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	if replica:
		set_process(false)
		set_physics_process(false)
		set_process_unhandled_input(false)
	elif testing:
		# A hidden window can stop drawing while physics keeps running.
		# Release the test slot without manufacturing a timing verdict.
		get_tree().create_timer(30.0).timeout.connect(func():
			print("PLAYGROUND TIMEOUT: FAIL")
			get_tree().quit(1))
		if "--steps" in args:
			steps.check.call_deferred()
		elif "--models" in args:
			model_check.call_deferred()
		elif rigs.demo:
			rigs.run.call_deferred()
		elif "--motion" in args:
			motion_check.call_deferred()
		elif "--burst" in args:
			burst_check.call_deferred()
		elif "--ride" in args:
			ride_check.call_deferred()
		elif "--stock" in args:
			stock_check.call_deferred()
		else:
			swing.call_deferred()
	else:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

# Keep the same on-change NetBody fields and 30 Hz cadence, but share
# a synchronizer per small group instead of 161 separate network objects.
func share_stock():
	const WIDTH := 12 # 48 fields, below the 64-bit delta mask
	for start in range(0,pieces.size(),WIDTH):
		var root := pieces[start]
		var cfg := SceneReplicationConfig.new()
		for i in range(start,mini(start+WIDTH,pieces.size())):
			var path := str(root.get_path_to(pieces[i]))
			for key in ["/NetBody:net_pos","/NetBody:net_rot",":holder",":rider"]:
				var field := NodePath(path+key)
				cfg.add_property(field)
				cfg.property_set_spawn(field,true)
				cfg.property_set_replication_mode(field,SceneReplicationConfig.REPLICATION_MODE_ON_CHANGE)
		var sync := MultiplayerSynchronizer.new()
		sync.name = "StockSync"
		sync.replication_config = cfg
		sync.delta_interval = 1.0/30.0
		root.add_child(sync)

func block(parent: Node3D, size: Vector3, color: Color) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mesh.material = mat
	var model := MeshInstance3D.new()
	model.mesh = mesh
	parent.add_child(model)
	return model

func target() -> Dictionary:
	var ray := PhysicsRayQueryParameters3D.create(eye.position, eye.position - eye.basis.z * float(stock.reach))
	return get_world_3d().direct_space_state.intersect_ray(ray)

var fresh := 2

func _physics_process(dt):
	# Jolt wakes bodies as the colliders enter the space. Set sleep after insertion.
	if fresh and multiplayer.is_server():
		fresh -= 1
		for p in pieces:
			if not p.holder and not p.freeze:
				# Entering the space can wake bodies whose nodes have
				# cached the sleep flag. Set Jolt as well as the node.
				PhysicsServer3D.body_set_state(p.get_rid(), PhysicsServer3D.BODY_STATE_SLEEPING, true)
				p.sleeping = true
	if multiplayer.is_server():
		for id in riders.keys():
			var mount := pieces[riders[id]]
			if mount.holder or (mount.freeze and not rigs.latch(mount.index)) or mount.broken:
				unseat(id)
				continue
			steps.update(id,mount)
			if Time.get_ticks_msec() - last_drive.get(id, 0) < stock.drive_timeout:
				var input: Vector2 = driving.get(id, Vector2.ZERO)
				if input != Vector2.ZERO:
					mount.apply_central_force(-mount.basis.z * input.y * float(stock.motor))
					mount.apply_torque(Vector3.UP * input.x * float(stock.steer))
	if testing:
		return
	if follow >= 0:
		chase()
		drive.rpc_id(1, Vector2(int(Input.is_key_pressed(KEY_A))-int(Input.is_key_pressed(KEY_D)), int(Input.is_key_pressed(KEY_W))-int(Input.is_key_pressed(KEY_S))))
		hud.text = "ON BOARD   /   W S drive   A D turn   E exit   F launch   L release   C drop   Space hop\n" + note
		return
	if multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
		hud.text = "Connecting…"
		return
	if not multiplayer.is_server():
		locate.rpc_id(1, eye.position)
	var dir := Vector3(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),
		int(Input.is_key_pressed(KEY_SPACE))-int(Input.is_key_pressed(KEY_CTRL)),
		int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
	eye.position += eye.basis * dir.normalized() * dt * float(stock.walk)
	if held >= 0 and pieces[held].holder != multiplayer.get_unique_id() and not pieces[held].carried_here:
		held = -1
		note = "Grip lost • try again"
	if held >= 0:
		pieces[held].carry(eye.position - eye.basis.z * reach)
	var hit := target()
	var p = hit.get("collider")
	var hint := "%s  ·  %d kg" % [p.def_id, p.mass] if p is Prop else "Aim at loose stock"
	hud.text = "OXGATE    /    SALVAGE     •     " + hint + "\n" + note + "\nLMB lift / drop    RMB park    Wheel reach    J pin    K weld    X cut    F shove\nWASD fly    Space / Ctrl rise / dive    Esc cursor    B blast    R return    Shift R reset\nG launch all    Q T Z turn parked    Shift reverses    E ride    W S drive    A D steer\n7 cradle   6 relay   5 bowl    4 chain    3 track    2 swing    1 catapult   Shift tyre   Alt seat    L release    P pack"

func _unhandled_input(event):
	if multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
		note = "Connecting…"
		return
	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		return
	if Input.mouse_mode == Input.MOUSE_MODE_VISIBLE and event is InputEventMouseButton and event.is_pressed():
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		return
	if follow < 0 and event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		eye.rotation.y -= event.relative.x * stock.sensitivity
		eye.rotation.x = clampf(eye.rotation.x - event.relative.y * stock.sensitivity, -1.55, 1.55)
	if not event.is_pressed() or event.is_echo():
		return
	if event is InputEventKey and rigs.input(event,target()):
		return
	if follow >= 0:
		if event is InputEventKey and event.keycode == KEY_E:
			dismount.rpc_id(1)
		elif event is InputEventKey and event.keycode == KEY_SPACE:
			hop.rpc_id(1)
		elif event is InputEventKey and event.keycode == KEY_G:
			if multiplayer.is_server():
				burst()
			else:
				note = "Only the host can launch the whole yard"
		elif event is InputEventKey and event.keycode == KEY_F:
			launch.rpc_id(1)
		elif event is InputEventKey:
			note = "E to dismount before building"
		return
	var hit := target()
	var i := pieces.find(hit.get("collider"))
	if event is InputEventMouseButton:
		match event.button_index:
			MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT:
				if held >= 0:
					release(event.button_index == MOUSE_BUTTON_RIGHT)
				else:
					lift(i)
			MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
				reach = clampf(reach + (0.5 if event.button_index == MOUSE_BUTTON_WHEEL_UP else -0.5), 1, stock.reach)
				note = "Reach %.1f m" % reach if held >= 0 else "Lift a piece first"
	if event is InputEventKey:
		match event.keycode:
			KEY_E: command.rpc_id(1, "ride", i, Vector3.ZERO)
			KEY_K: select_pin(i, hit.get("position", Vector3.ZERO), "weld")
			KEY_Q, KEY_T, KEY_Z:
				var axis := Vector3.UP if event.keycode == KEY_Q else (Vector3.RIGHT if event.keycode == KEY_T else Vector3.BACK)
				command.rpc_id(1, "rotate", i, -axis if event.shift_pressed else axis)
			KEY_G:
				if multiplayer.is_server():
					burst()
				else:
					note = "Only the host can launch the whole yard"
			KEY_B: command.rpc_id(1, "blast", i, Vector3.ZERO)
			KEY_R:
				if held >= 0:
					release(false)
				mark = -1
				if event.shift_pressed:
					reset_all.rpc_id(1)
				elif i >= 0:
					command.rpc_id(1, "recover", i, Vector3.ZERO)
				else:
					eye.position = vec(stock.eye)
					note = "Back at the entrance"
			KEY_J: select_pin(i, hit.get("position", Vector3.ZERO))
			KEY_X: cut(i)
			KEY_F: shove(i, -eye.basis.z)

func lift(i: int):
	if i < 0:
		note = "Nothing within reach"
		return
	if riders.values().has(i) or pieces[i].holder != 0:
		note = "Already in use"
		return
	pieces[i].pick_up()
	held = i
	reach = eye.position.distance_to(pieces[i].position)
	note = "Carrying   •   right click to lock here"

func release(park: bool):
	pieces[held].let_go(park)
	held = -1
	note = "Locked in place" if park else "Released"

func blast(origin: Vector3):
	flash.rpc(origin, float(stock.blast_radius))
	for p in pieces:
		var offset := p.position - origin
		var strength := 1.0 - offset.length() / float(stock.blast_radius)
		if strength <= 0 or p.freeze or p.holder:
			continue
		var dir := (offset.normalized() + Vector3.UP).normalized()
		p.apply_impulse(dir * strength * float(stock.blast_impulse), p.basis.x * p.size().x / 4)

@rpc("authority", "call_local", "reliable")
func flash(pos: Vector3, radius: float):
	var m := MeshInstance3D.new()
	m.mesh = hoop
	add_child(m)
	m.position = pos
	var tween := m.create_tween()
	tween.tween_property(m, "scale", Vector3.ONE * radius, stock.flash_time)
	tween.tween_callback(m.queue_free)

# Build spare halves outside the tree. No body, synchronizer or draw in
# the world until impact. Reuse the same names and resources after reset.
func prepare_half(p: Prop):
	var other := Prop.new()
	other.make(stock, p.kind, p.index, p.home)
	other.name = "Scrap%d" % p.index
	other.broken = true
	other.remove_from_group("grabbable")
	other.mass = p.mass / 2
	other.max_contacts_reported = 0
	var dim := p.size()
	dim.x *= 0.5
	other.resize_box(dim)
	spares[p.index] = other

func _exit_tree():
	for other in spares.values():
		if is_instance_valid(other) and not other.get_parent():
			other.free()

func _process(_dt):
	# A heap can crush several planks on one physics tick. Amortize the
	# scene-tree insertions, never the impulses or the launch itself.
	for k in mini(pending.size(), int(stock.splits_per_frame)):
		fracture(pending.pop_front())

func fracture(i: int):
	var p := pieces[i]
	if not p.queued or p.broken:
		return
	if not links.is_empty():
		sever(i)
	if i in riders.values():
		unseat(riders.find_key(i))
	p.drop()
	split.rpc(i, true, p.transform)
	p.queued = false

@rpc("authority", "call_local", "reliable")
func split(i: int, cracked: bool, pose: Transform3D):
	var p := pieces[i]
	if p.broken == cracked:
		return
	released(i)
	p.broken = cracked
	var dim := p.size()
	if cracked:
		flash(pose.origin, dim.x / 2)
		dim.x *= 0.5
		var other: Prop = spares[i]
		other.transform = pose.translated_local(Vector3.RIGHT * dim.x / 2)
		other.queued = false
		other.get_node("NetBody").prime()
		p.mass = other.mass
		add_child(other)
		scraps[i] = other
		if multiplayer.is_server():
			p.position -= pose.basis.x * dim.x / 2
			other.linear_velocity = p.linear_velocity
			other.angular_velocity = p.angular_velocity
			other.sleeping = false
	else:
		remove_child(scraps[i])
		scraps.erase(i)
		p.mass = p.spec.mass
	p.resize_box(dim)

func recover(i: int):
	rigs.cancel(i)
	pending.erase(i)
	var p := pieces[i]
	if i in riders.values():
		unseat(riders.find_key(i))
	if not links.is_empty():
		sever(i)
	if p.broken:
		split.rpc(i, false, p.home)
	p.drop()
	p.freeze = false
	# Input and a rendered reset can arrive between physics ticks. Send
	# the teleport to Jolt before the previous pose can be read back.
	p.transform = p.home
	PhysicsServer3D.body_set_state(p.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, p.home)
	p.get_node("NetBody").prime()
	p.linear_velocity = Vector3.ZERO
	p.angular_velocity = Vector3.ZERO
	p.sleeping = true
	p.queued = false
	released.rpc(i)

@rpc("authority", "call_local", "reliable")
func released(i: int):
	if held == i:
		held = -1
		pieces[i].carried_here = false
	if mark == i:
		mark = -1

@rpc("any_peer", "call_local", "reliable")
func reset_all():
	if not multiplayer.is_server():
		return
	if Net.sender() != 1:
		answer.rpc_id(Net.sender(), "Host resets the yard   •   R returns one piece")
		return
	rigs.relay.dismiss()
	for link in links:
		link[2].free()
	links.clear()
	sync_links()
	for i in pieces.size():
		recover(i)
	fresh = 2
	note = "Piles restored"

func arrive(id: int):
	var body := Node3D.new()
	body.name = str(id)
	players.add_child(body)
	body.position = vec(stock.eye)
	sync_links(id)
	show_riders.rpc_id(id, riders)
	for p in pieces:
		if p.broken:
			split.rpc_id(id, p.index, true, p.transform)

func depart(id: int):
	rigs.clear(id)
	unseat(id)
	for p in pieces:
		if p.holder == id:
			p.drop()
	var body := players.get_node_or_null(str(id))
	if body:
		body.queue_free()

@rpc("authority","call_local","reliable")
func overview():
	if follow < 0:
		eye.position = vec(stock.relay.view)
		eye.look_at(vec(stock.relay.focus))

func lost():
	Engine.set_meta("yard_offline", true)
	Net.host_offline()
	get_tree().reload_current_scene.call_deferred()

@rpc("any_peer", "unreliable_ordered")
func locate(pos: Vector3):
	if multiplayer.is_server() and pos.is_finite() and pos.length() < vec(stock.ground).length():
		var body := players.get_node_or_null(str(multiplayer.get_remote_sender_id()))
		if body:
			body.position = pos

func select_pin(i: int, point: Vector3, mode := "pin"):
	if i < 0 or mark == i:
		mark = -1
		note = "Pin cancelled"
	elif mark < 0:
		mark = i
		socket = pieces[i].to_local(point)
		note = "Pick a point on the moving piece"
	else:
		if held >= 0:
			release(false)
		command.rpc_id(1, mode, i, pieces[i].to_local(point), mark, socket)
		mark = -1

func cut(i: int):
	command.rpc_id(1, "cut", i, Vector3.ZERO)

func shove(i: int, dir: Vector3):
	command.rpc_id(1, "shove", i, dir)

@rpc("authority", "call_local", "reliable")
func answer(message: String):
	note = message

func allowed(id: int, i: int, point: Vector3) -> bool:
	var body := players.get_node_or_null(str(id)) as Node3D
	if body == null or i < 0 or i >= pieces.size() or not point.is_finite():
		return false
	var p := pieces[i]
	var half := vec(stock.parts[p.def_id.get_slice(":", 1)].size) / 2
	var over := point.abs() - half
	return p.holder == 0 and i not in riders.values() and over[over.max_axis_index()] < 0.1 and body.position.distance_to(p.to_global(point)) <= stock.reach * 1.5

@rpc("any_peer", "call_local", "reliable")
func command(action: String, i: int, point: Vector3, a := -1, at := Vector3.ZERO):
	if not multiplayer.is_server():
		return
	var id := Net.sender()
	var msg := "Aim at an available piece"
	if point.is_finite() and allowed(id, i, point if action in ["pin","weld"] else Vector3.ZERO):
		var b := pieces[i]
		match action:
			"ride":
				msg = "Pick a loose, intact piece"
				if (not b.freeze or rigs.latch(i)) and not b.broken and not riders.has(id) and not pieces.any(func(p): return p.holder == id):
					riders[id] = i
					show_riders.rpc(riders)
					msg = "On board!"
			"rotate":
				msg = "Park a loose piece first"
				if b.freeze and point.is_normalized() and not links.any(func(link): return i in [link[0],link[1]]):
					b.rotate(point, deg_to_rad(stock.turn_step))
					msg = "Turned %d degrees" % stock.turn_step
			"pin", "weld":
				msg = "Choose two free points"
				if a != i and allowed(id, a, at):
					msg = pin(a, i, at, point, action == "weld")
			"blast":
				blast(b.position)
				msg = "Blast!"
			"recover":
				recover(i)
				msg = "Returned to pile"
			"cut":
				msg = sever(i)
			"shove":
				msg = "Lift first to unlock"
				if not b.freeze and point.is_normalized():
					b.apply_central_impulse(point * float(stock.kick))
					msg = "Shove!"
	answer.rpc_id(id, msg)

func pin(a: int, i: int, at: Vector3, end: Vector3, rigid := false) -> String:
	for link in links:
		if i == link[0] or i == link[1]:
			return "Pin the loose end second"
	var b := pieces[i]
	var base := pieces[a]
	if rigid and base.spec.has("turn") and b.spec.has("turn"):
		# Snap the nearest two ends, matching tangents even around a bend.
		var src := base.station(0.5 if at.z >= 0 else -0.5)
		var dst := b.station(0.5 if end.z >= 0 else -0.5)
		var flip := Basis(Vector3.UP, PI) if (at.z >= 0) == (end.z >= 0) else Basis.IDENTITY
		b.basis = (base.basis * src.basis * flip * dst.basis.inverse()).orthonormalized()
		at = src.origin
		end = dst.origin
	var pivot := base.to_global(at)
	b.freeze = false
	b.sleeping = false
	b.position += pivot - b.to_global(end)
	b.linear_velocity = Vector3.ZERO
	b.angular_velocity = Vector3.ZERO
	var joint: Joint3D
	if rigid:
		var weld := Generic6DOFJoint3D.new()
		for axis in ["x","y","z"]:
			for mode in ["linear_limit_", "angular_limit_"]:
				weld.set(mode + axis + "/enabled", true)
				weld.set(mode + axis + "/lower_angle" if mode == "angular_limit_" else mode + axis + "/lower_distance", 0.0)
				weld.set(mode + axis + "/upper_angle" if mode == "angular_limit_" else mode + axis + "/upper_distance", 0.0)
		joint = weld
	else:
		joint = PinJoint3D.new()
	joint.position = pivot
	add_child(joint)
	joint.node_a = joint.get_path_to(pieces[a])
	joint.node_b = joint.get_path_to(b)
	links.append([a, i, joint, at])
	sync_links()
	return "Welded" if rigid else "Pinned   •   shove to swing"

func sever(i: int) -> String:
	var msg := "No joints here"
	for link in links.duplicate():
		if i == link[0] or i == link[1]:
			link[2].free()
			links.erase(link)
			pieces[link[1]].sleeping = false
			msg = "Joints released"
	sync_links()
	return msg

func sync_links(peer := 0):
	var data := []
	for link in links:
		data.append([link[0], link[3], link[1] if link.size() > 4 and link[4] == "sling" else -1])
	draw_links.rpc_id(peer, data)

@rpc("authority", "call_local", "reliable")
func draw_links(data: Array):
	for bolt in markers:
		bolt.free()
	markers.clear()
	for item in data:
		var bolt := block(pieces[item[0]], Vector3(0.24, 0.24, 0.6), Color(stock.pin))
		bolt.position = item[1]
		markers.append(bolt)
		if item[2] >= 0:
			rigs.cables(pieces[item[2]])

# A second SceneMultiplayer and independent physics world in the same process.
func loopback():
	var view := SubViewport.new()
	view.own_world_3d = true
	view.size = get_viewport().get_visible_rect().size
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(view)
	var api := SceneMultiplayer.new()
	get_tree().set_multiplayer(api, view.get_path())
	var client := ENetMultiplayerPeer.new()
	if client.create_client("127.0.0.1", int(stock.port)) != OK:
		return false
	api.multiplayer_peer = client
	guest = get_script().new()
	guest.replica = true
	guest.name = name
	view.add_child(guest)
	for t in 150:
		await get_tree().physics_frame
		if multiplayer.get_peers().size() and api.get_peers().size():
			return true
	return false

func ticks(n: int):
	for k in n:
		await get_tree().physics_frame

func swing():
	if not await loopback():
		print("CONNECTION: FAIL")
		get_tree().quit(1)
		return
	eye.position = Vector3(2.4, 3, 5.3)
	eye.look_at(Vector3(0, 3.1, 0))
	guest.eye.transform = eye.transform
	hud.text = "OXGATE     /     01     •     HOST      /      Pin + timber"
	guest.hud.text = "OXGATE     /     01     •     GUEST      /      Pin + timber"
	await ticks(4)
	var ok := pieces[0].sleeping and pieces[1].sleeping
	print("asleep ", ok, pieces[0].position, pieces[1].position)
	for i in 2:
		var actor = self if "--host-lift" in args else guest
		actor.lift(i)
		var to := Vector3(-1, 4.5, 0) if i == 0 else Vector3(1, 2.7, 0)
		for k in 15:
			actor.pieces[i].carry(to)
			await ticks(1)
		await ticks(65)
		print("lift ", i, " owner ", pieces[i].holder, " at ", pieces[i].position)
		ok = ok and pieces[i].holder == actor.multiplayer.get_unique_id() and pieces[i].position.distance_to(to) < 0.1
		actor.release(i == 0)
		await ticks(10)
	guest.select_pin(0, guest.pieces[0].position + Vector3(1.7, -0.18, 0))
	guest.select_pin(1, guest.pieces[1].position + Vector3.UP * 1.5)
	await ticks(12)
	ok = ok and guest.markers.size() == 1 and links.size() == 1
	if "--fault" in args:
		cut(1)
	await ticks(4)
	shove(1, Vector3.RIGHT)
	var lo := 0.0
	var hi := 0.0
	var drift := 0.0
	var seen := Vector2.ZERO
	for t in 160:
		await ticks(1)
		var pivot := pieces[0].to_global(guest.socket)
		var x := pieces[1].position.x - pivot.x
		hi = maxf(hi, x)
		lo = minf(lo, x)
		drift = maxf(drift, pieces[1].to_global(Vector3.UP * 1.5).distance_to(pivot))
		var gx: float = guest.pieces[1].position.x - pivot.x
		seen = Vector2(minf(seen.x, gx), maxf(seen.y, gx))
		if t in [25, 108] and "--photos" in args:
			await RenderingServer.frame_post_draw
			var view: Viewport = get_viewport() if t == 25 else guest.get_viewport()
			view.get_texture().get_image().save_png("res://playground/swing%d.png" % t)
	var guest_height: float = guest.pieces[1].position.y
	cut(1)
	await ticks(75)
	ok = ok and guest.pieces[1].position.y < minf(2, guest_height - 0.6)
	print("guest ", seen, " markers after cut ", guest.markers.size())
	ok = ok and seen.x < -0.6 and seen.y > 0.6 and guest.markers.is_empty()
	ok = ok and hi > 0.6 and lo < -0.6 and drift < 0.1 and pieces[1].position.y < 2.0
	print("released ", pieces[1].position)
	print("arc ", lo, " .. ", hi, " drift ", drift)
	print("SWING: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)

func first(key: String) -> Prop:
	for p in pieces:
		if p.kind == key:
			return p
	return null

func stock_check():
	if not await loopback():
		get_tree().quit(1)
		return
	await ticks(12)
	var asleep := pieces.filter(func(p): return p.sleeping).size()
	print("sleep ", asleep, " of ", pieces.size())
	var ok: bool = asleep == 161 and stock.piles.size() == 12
	var ring := first("ring")
	var plank := first("plank")
	var tyre := first("tyre")
	var drum := first("drum")
	plank.position = Vector3(0, 0.1, 20)
	ring.position = Vector3(0, 5, 20)
	tyre.position = Vector3(5, 4, 20)
	drum.position = Vector3(-5, 0.82, 20)
	for p in [ring, plank, tyre, drum]:
		p.sleeping = false
	if "--fault" in args:
		ring.freeze = true
	drum.apply_central_impulse(Vector3.LEFT * stock.kick)
	var bounced := 0.0
	var spin := 0.0
	for t in 105:
		await ticks(1)
		bounced = maxf(bounced, tyre.linear_velocity.y)
		spin = maxf(spin, absf(drum.angular_velocity.z))
	print("rebound ", bounced, " roll ", spin, " snap ", scraps.keys(), " guest ", guest.scraps.keys())
	ok = ok and bounced > 3 and spin > 0.5 and plank.broken and guest.scraps.has(plank.index)
	blast(first("crate").position)
	await ticks(18)
	ok = ok and first("crate").position.distance_to(first("crate").home.origin) > 0.5
	reset_all()
	await ticks(45)
	var before := Proof.snapshot(guest)
	await ticks(4)
	if "--offset" in args:
		guest.first("crate").position.x += 0.1
	if "--rotate" in args:
		plank.rotate_y(PI / 2)
	var ready := Proof.layout(self) and Proof.layout(guest) and Proof.still(guest, before)
	print("both layouts at rest ", ready)
	ok = ok and ready
	print("STOCK: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)

@rpc("any_peer", "call_local", "unreliable_ordered")
func drive(input: Vector2):
	var id := Net.sender()
	if multiplayer.is_server() and riders.has(id) and input.is_finite() and input.abs().x <= 1 and input.abs().y <= 1:
		driving[id] = input
		last_drive[id] = Time.get_ticks_msec()

@rpc("any_peer", "call_local", "reliable")
func launch():
	var id := Net.sender()
	if multiplayer.is_server() and riders.has(id):
		var p := pieces[riders[id]]
		p.apply_central_impulse((Vector3.UP - p.basis.z) * float(stock.kick))
		answer.rpc_id(id, "Launched!")

@rpc("any_peer", "call_local", "reliable")
func hop():
	if multiplayer.is_server():
		var id := Net.sender()
		answer.rpc_id(id,steps.hop(id))

@rpc("any_peer", "call_local", "reliable")
func dismount():
	if multiplayer.is_server():
		unseat(Net.sender())

func unseat(id: int):
	if riders.erase(id):
		steps.runs.erase(id)
		driving.erase(id)
		last_drive.erase(id)
		show_riders.rpc(riders)

@rpc("authority", "call_local", "reliable")
func show_riders(state: Dictionary):
	for badge in badges.values():
		badge.free()
	badges.clear()
	riders = state.duplicate()
	for id in riders:
		var p := pieces[riders[id]]
		var badge := block(p, vec(stock.badge), Color(stock.pin))
		badge.position.y = (p.size().y + badge.mesh.size.y) / 2
		badges[id] = badge
	var next := int(riders.get(multiplayer.get_unique_id(), -1))
	if next >= 0 and follow < 0:
		saved_eye = eye.transform
		mark = -1
	if next < 0 and follow >= 0:
		eye.transform = saved_eye
		note = "Back on foot"
	follow = next

func chase():
	var p := pieces[follow]
	var tail := p.basis.z.slide(Vector3.UP)
	if tail.length_squared() < 0.01:
		tail = Vector3.BACK
	eye.position = p.position + tail.normalized() * float(stock.chase) + Vector3.UP * float(stock.rise)
	eye.look_at(p.position + Vector3.UP * p.size().y)

func ride_check():
	if not await loopback():
		get_tree().quit(1)
		return
	await ticks(10)
	var a := first("straight")
	var b := first("curve")
	var seat := first("seat")
	for p in [a, b, seat]:
		p.freeze = true
		p.position = Vector3(0, 1, 20 + p.index % 3)
	eye.position = Vector3(0, 4, 25)
	guest.locate.rpc_id(1, eye.position)
	await ticks(5)
	command("weld", b.index, Vector3.BACK * 2.5, a.index, Vector3.FORWARD * 2.5)
	await ticks(20)
	var seam := a.transform * a.station(-0.5)
	var end := b.transform * b.station(0.5)
	var ok: bool = links.size() == 1 and guest.markers.size() == 1 and seam.origin.distance_to(end.origin) < 0.03 and seam.basis.z.dot(end.basis.z) > 0.999
	print("seam ", seam.origin.distance_to(end.origin), " tangent ", seam.basis.z.dot(end.basis.z))
	seat.position = a.position + Vector3(0, 0.33, 1.5)
	seat.freeze = false
	seat.sleeping = false
	await ticks(10)
	guest.command.rpc_id(1, "ride", seat.index, Vector3.ZERO)
	await ticks(8)
	ok = ok and riders.size() == 1 and guest.follow == seat.index
	var start := seat.position
	var aboard := false
	var remote = guest.pieces[seat.index]
	var bend = guest.pieces[b.index]
	for t in 85:
		if "--fault" not in args:
			guest.drive.rpc_id(1, Vector2.DOWN)
		await ticks(1)
		if guest.follow >= 0:
			guest.chase()
		if Proof.on_curve(b, seat) and Proof.on_curve(bend, remote):
			aboard = true
			break
	if "--derail" in args:
		remote.position.x += 3.8
	if "--below" in args:
		remote.position.y -= 1
	ok = ok and aboard and Proof.on_curve(b, seat) and Proof.on_curve(bend, remote)
	print("bend ", aboard, " ", start, " -> ", seat.position, " guest ", remote.position)
	var y := seat.position.y
	var gy: float = remote.position.y
	guest.launch.rpc_id(1)
	await ticks(14)
	if "--ground" in args:
		remote.position.y = gy
	print("rise ", seat.position.y-y, " guest ", remote.position.y-gy)
	ok = ok and seat.position.y-y > 0.4 and remote.position.y-gy > 0.4
	guest.dismount.rpc_id(1)
	await ticks(6)
	cut(a.index)
	await ticks(6)
	ok = ok and riders.is_empty() and guest.follow == -1 and links.is_empty() and guest.markers.is_empty()
	print("RIDE: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)

func burst():
	var golden_angle := TAU / ((1.0 + sqrt(5.0)) / 2.0)
	var count := 0
	for p in pieces:
		if p.freeze or p.holder:
			continue
		var angle := p.index * golden_angle
		var out := Vector3(cos(angle), 0, sin(angle))
		p.sleeping = false
		p.apply_central_impulse((out * float(stock.burst_speed) + Vector3.UP * float(stock.burst_lift)) * p.mass)
		p.angular_velocity = out.cross(Vector3.UP) * float(stock.burst_spin)
		count += 1
	note = "%d pieces airborne" % count
	return count

func burst_check():
	if DisplayServer.get_name() == "headless" or not await loopback():
		print("BURST needs a live renderer and a guest: FAIL")
		get_tree().quit(1)
		return
	var view: SubViewport = guest.get_viewport()
	view.size = get_window().size
	view.msaa_3d = get_viewport().msaa_3d
	eye.position = Vector3(0, 23, 34)
	eye.look_at(Vector3(0, 2, 0))
	guest.eye.transform = eye.transform
	var monitor := TextureRect.new()
	monitor.texture = view.get_texture()
	monitor.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	add_child(monitor)
	monitor.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var passed := true
	for role in ["HOST", "GUEST"]:
		# Both peers run live. Render just the nominated camera per sample.
		var host_view: bool = role == "HOST"
		monitor.visible = not host_view
		get_viewport().disable_3d = not host_view
		view.render_target_update_mode = SubViewport.UPDATE_DISABLED if host_view else SubViewport.UPDATE_ALWAYS
		hud.text = "OXGATE    /    161    •    " + role
		guest.hud.text = hud.text
		# Compile the transient effect material before measuring play.
		flash.rpc(Vector3.ZERO, stock.blast_radius)
		await ticks(50)
		var settled := Proof.snapshot(guest)
		await ticks(5)
		if "--stale" in args:
			guest.first("crate").position.x += 0.1
		var ready := Proof.layout(self) and Proof.layout(guest) and Proof.still(guest, settled)
		print(role," layouts at rest ",ready," viewport primitives ",(get_viewport() if host_view else view).get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
		var local_start := Proof.snapshot(self)
		var guest_start := Proof.snapshot(guest)
		var asleep := pieces.filter(func(p): return p.sleeping).size()
		var frames: Array[float] = []
		var probed := false
		var moving := 0
		var seen := 0
		await RenderingServer.frame_post_draw
		var start := Time.get_ticks_usec()
		var prev := start
		var count: int = burst()
		while prev - start < stock.sample_seconds * 1e6:
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			frames.append((now - prev) / 1000.0)
			if frames.back() > stock.frame_limit:
				print("slow ", role, " at ", (now-start)/1000, " ms frame ", frames.back(), " fragments ", scraps.size(), " physics ", Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000)
			prev = now
			if not probed and now - start >= 400000:
				probed = true
				moving = Proof.moved(self, local_start)
				seen = Proof.moved(guest, guest_start)
		if "--frames" in args:
			DirAccess.make_dir_recursive_absolute("res://.test")
			var raw := FileAccess.open("res://.test/" + role + ".csv", FileAccess.WRITE)
			for ms in frames:
				raw.store_line(str(ms))
		frames.sort()
		var mean: float = frames.reduce(func(a, b): return a+b) / frames.size()
		var limit: float = 0 if "--fault" in args else stock.frame_limit
		var over := frames.filter(func(f): return f > limit).size()
		print(role, " ", get_window().size, " asleep ", asleep, " fired ", count, " moved ", moving, " guest ", seen,
			" frames ", frames.size(), " mean %.3f p95 %.3f max %.3f over %d" % [mean, frames[int(0.95*frames.size())], frames.back(), over])
		passed = passed and ready and asleep == 161 and count == 161 and moving == 161 and seen == 161 and over == 0
		if "--photos" in args:
			DirAccess.make_dir_recursive_absolute("res://.test")
			get_viewport().get_texture().get_image().save_png("res://.test/" + role + ".png")
		await ticks(1)
		reset_all()
	print("BURST: ", "PASS" if passed else "FAIL")
	get_tree().quit(0 if passed else 1)

# Functional proof only. Timing is always a separate rendered run.
func motion_check():
	var ok: bool = await loopback()
	for cycle in 2:
		await ticks(50)
		var old := Proof.snapshot(guest)
		await ticks(5)
		if "--stale" in args:
			guest.first("crate").position.x += 0.1
		ok = ok and Proof.layout(self) and Proof.layout(guest) and Proof.still(guest, old)
		var a := Proof.snapshot(self)
		var b := Proof.snapshot(guest)
		var fired: int = burst()
		await ticks(24)
		if "--frozen" in args:
			for p in guest.pieces:
				p.transform = b[p.index]
		var local := Proof.moved(self, a)
		var remote := Proof.moved(guest, b)
		print("launch ", cycle, " fired ", fired, " host ", local, " guest ", remote)
		ok = ok and fired == 161 and local == 161 and remote == 161
		reset_all()
	print("MOTION: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)

func valid_pair(p: Prop) -> bool:
	var near := p.shell.get_child(0) as MeshInstance3D
	var far := p.far_mesh
	if not near or not far or not near.is_visible_in_tree() or not far.is_visible_in_tree():
		return false
	if not near.mesh or not far.mesh or near.mesh.get_surface_count() != 1 or far.mesh.get_surface_count() != 1:
		return false
	var faces := far.mesh.get_faces().size()
	var paint := far.get_active_material(0) as StandardMaterial3D
	return (faces >= 3 and faces <= 360 and faces%3 == 0
		and paint != null and paint.albedo_texture != null
		and near.transform.is_finite() and far.transform.is_finite()
		and near.visibility_range_end > 0
		and is_equal_approx(near.visibility_range_end,far.visibility_range_begin)
		and is_equal_approx(near.visibility_range_end_margin,far.visibility_range_begin_margin))

func model_check():
	var ok: bool = await loopback()
	await ticks(12)
	if "--fault" in args:
		guest.first("ring").shell.get_child(0).hide()
	if "--hide-parent" in args:
		guest.first("ring").hide()
	var far: MeshInstance3D = guest.first("ring").far_mesh
	if "--gap" in args:
		far.visibility_range_begin = 80
	if "--no-paint" in args:
		far.material_override = StandardMaterial3D.new()
	if "--empty" in args:
		far.mesh = ArrayMesh.new()
	for side in [self,guest]:
		var count := 0
		var kinds := {}
		for p in side.pieces:
			if not p.shell or not p.shell.visible or p.shell.name != p.kind or not p.shell.get_child_count():
				continue
			if valid_pair(p):
				count += 1
				kinds[p.kind] = true
		print("visible ",count," models ",kinds.size())
		ok = ok and count == 161 and kinds.size() == 12 and Proof.layout(side)
	if "--photos" in args:
		eye.projection = Camera3D.PROJECTION_ORTHOGONAL
		eye.size = 12
		eye.position = Vector3(5,16,20)
		eye.look_at(Vector3(0,0.25,0))
		hud.text = "OXGATE   /   STOCK     •     12 loads"
		var i := 0
		for key in stock.parts:
			var p := first(key)
			p.freeze = true
			p.position = Vector3((i%4-1.5)*4.7, p.size().y/2, (i/4-1)*5.4)
			i += 1
		for p in pieces:
			p.visible = p == first(p.kind)
		await ticks(12)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("res://playground/distance.png")
		eye.position = Vector3(0,0.25,0) + eye.basis.z * 9
		await ticks(4)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("res://playground/stock.png")
	print("MODELS: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)
