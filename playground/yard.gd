extends Node3D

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
var hud := Label.new()
var note := "Pick up a beam and park it overhead."
var args := OS.get_cmdline_user_args()
var testing := "--swing" in args or "--stock" in args
var scraps := {}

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
	add_child(players)
	eye.name = str(multiplayer.get_unique_id())
	players.add_child(eye)
	eye.position = vec(stock.eye)
	eye.rotation.x = -0.12
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -33, 0)
	sun.shadow_enabled = true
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
			add_child(p)
			pieces.append(p)
	add_child(hud)
	hud.position = Vector2(20, 18)
	hud.add_theme_constant_override("outline_size", 6)
	hud.add_theme_color_override("font_outline_color", Color("#11202c"))
	var aim := Label.new()
	add_child(aim)
	aim.text = "+"
	aim.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	if replica:
		set_physics_process(false)
		set_process_unhandled_input(false)
	elif testing:
		if "--stock" in args:
			stock_check.call_deferred()
		else:
			swing.call_deferred()
	else:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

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

var fresh := 1

func _physics_process(dt):
	# Jolt wakes bodies as the colliders enter the space. Set sleep after insertion.
	if fresh and multiplayer.is_server():
		fresh -= 1
		for p in pieces:
			if not p.holder:
				p.sleeping = true
	if testing:
		return
	if not multiplayer.is_server() and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		locate.rpc_id(1, eye.position)
	var dir := Vector3(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),
		int(Input.is_key_pressed(KEY_SPACE))-int(Input.is_key_pressed(KEY_CTRL)),
		int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
	eye.position += eye.basis * dir.normalized() * dt * float(stock.walk)
	if held >= 0:
		pieces[held].carry(eye.position - eye.basis.z * reach)
	var hit := target()
	var p = hit.get("collider")
	var hint := "%s  ·  %d kg" % [p.def_id, p.mass] if p is Prop else "Aim at loose stock"
	hud.text = "OXGATE    /    SALVAGE     •     " + hint + "\n" + note + "\nLMB lift / drop    RMB park    Wheel reach    J pin two points    X cut    F shove\nWASD fly    Space / Ctrl rise / dive    Esc cursor    B blast    R return    Shift R reset"

func _unhandled_input(event):
	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		eye.rotation.y -= event.relative.x * stock.sensitivity
		eye.rotation.x = clampf(eye.rotation.x - event.relative.y * stock.sensitivity, -1.55, 1.55)
	if not event.is_pressed() or event.is_echo():
		return
	var hit := target()
	var i := pieces.find(hit.get("collider"))
	if event is InputEventMouseButton:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			return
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
	var hoop := TorusMesh.new()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(stock.flash)
	hoop.material = mat
	m.mesh = hoop
	add_child(m)
	m.position = pos
	var tween := m.create_tween()
	tween.tween_property(m, "scale", Vector3.ONE * radius, stock.flash_time)
	tween.tween_callback(m.queue_free)

func fracture(i: int):
	var p := pieces[i]
	if not p.queued or p.broken:
		return
	sever(i)
	p.drop()
	split.rpc(i, true, p.transform)
	flash.rpc(p.position, p.size().x / 2)
	p.queued = false

@rpc("authority", "call_local", "reliable")
func split(i: int, cracked: bool, pose: Transform3D):
	var p := pieces[i]
	if p.broken == cracked:
		return
	p.broken = cracked
	var dim := p.size()
	if cracked:
		dim.x *= 0.5
		var other := Prop.new()
		other.make(stock, p.kind, i, pose.translated_local(Vector3.RIGHT * dim.x / 2))
		other.name = "Scrap%d" % i
		other.broken = true
		other.remove_from_group("grabbable")
		other.mass = p.spec.mass / 2
		p.mass = other.mass
		for c in other.get_children():
			if c is CollisionShape3D:
				c.shape.size = dim
			if c is MeshInstance3D:
				c.mesh.size = dim
		add_child(other)
		scraps[i] = other
		if multiplayer.is_server():
			p.position -= pose.basis.x * dim.x / 2
			other.linear_velocity = p.linear_velocity
			other.angular_velocity = p.angular_velocity
			other.sleeping = false
	else:
		scraps[i].free()
		scraps.erase(i)
		p.mass = p.spec.mass
	for c in p.get_children():
		if c is CollisionShape3D:
			c.shape.size = dim
		if c is MeshInstance3D and c.mesh is BoxMesh:
			c.mesh.size = dim

func recover(i: int):
	var p := pieces[i]
	if not links.is_empty():
		sever(i)
	if p.broken:
		split.rpc(i, false, p.home)
	p.drop()
	p.freeze = false
	p.transform = p.home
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
	for p in pieces:
		if p.broken:
			split.rpc_id(id, p.index, true, p.transform)

func depart(id: int):
	for p in pieces:
		if p.holder == id:
			p.drop()
	var body := players.get_node_or_null(str(id))
	if body:
		body.queue_free()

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

func select_pin(i: int, point: Vector3):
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
		command.rpc_id(1, "pin", i, pieces[i].to_local(point), mark, socket)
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
	return p.holder == 0 and over[over.max_axis_index()] < 0.1 and body.position.distance_to(p.to_global(point)) <= stock.reach * 1.5

@rpc("any_peer", "call_local", "reliable")
func command(action: String, i: int, point: Vector3, a := -1, at := Vector3.ZERO):
	if not multiplayer.is_server():
		return
	var id := Net.sender()
	var msg := "Aim at an available piece"
	if point.is_finite() and allowed(id, i, point if action == "pin" else Vector3.ZERO):
		var b := pieces[i]
		match action:
			"pin":
				msg = "Choose two free points"
				if a != i and allowed(id, a, at):
					msg = pin(a, i, at, point)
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

func pin(a: int, i: int, at: Vector3, end: Vector3) -> String:
	for link in links:
		if i == link[0] or i == link[1]:
			return "Pin the loose end second"
	var b := pieces[i]
	var pivot := pieces[a].to_global(at)
	b.freeze = false
	b.sleeping = false
	b.position += pivot - b.to_global(end)
	b.linear_velocity = Vector3.ZERO
	b.angular_velocity = Vector3.ZERO
	var joint := PinJoint3D.new()
	joint.position = pivot
	add_child(joint)
	joint.node_a = joint.get_path_to(pieces[a])
	joint.node_b = joint.get_path_to(b)
	links.append([a, i, joint, at])
	sync_links()
	return "Pinned   •   shove to swing"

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
		data.append([link[0], link[3]])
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
	cut(1)
	await ticks(75)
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
	await ticks(20)
	for p in pieces:
		if p.position.distance_to(p.home.origin) >= 0.02:
			print("offset ", p.kind, p.index, " ", p.home.origin, " ", p.position)
	var restored := pieces.filter(func(p): return p.sleeping and p.position.distance_to(p.home.origin) < 0.02).size()
	print("restored ", restored, " asleep ", pieces.filter(func(p): return p.sleeping).size(), " first ", pieces[0].position, " expected ", pieces[0].home.origin)
	ok = ok and restored == 161 and guest.scraps.is_empty() and scraps.is_empty()
	print("STOCK: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)
