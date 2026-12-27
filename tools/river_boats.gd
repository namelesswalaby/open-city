extends "res://tools/boat.gd"
## godot --headless --path . tools/river_boats.tscn -- --host --port=24662
## Same host and guest controls as the motorboat sweep. The host starts its own local guest.
## --break=sink removes lift. --break=guest withholds the guest's throttle.
const CRAFT := {"base:jon_skiff": "oar_l", "base:wood_runabout": "windscreen"}
var peer := 0
var guest_pid := -1
var deep: Vector3
var heading: Vector3
var bank: Vector3
var flags := OS.get_cmdline_user_args()


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_trials")


func _trials() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	level = city.water_level
	if not multiplayer.is_server():
		await _wait(260)
		get_tree().quit(1)
		return
	var ids: Array = ["base:jon_skiff"] if "--skiff-only" in flags else CRAFT.keys()
	for id: String in ids:
		var spec: Dictionary = Mods.defs.get(id, {})
		_say(spec.has("boat") and spec.get("menu") == "ride" and spec.get("figure") == id
				and FileAccess.file_exists("res://mods/base/models/" + id.get_slice(":", 1) + ".glb"),
				id + " spawnable with its figure")
	if failed:
		_end()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	var site := _inside(Hooks.get_node("base_perimeter"))
	if site.is_empty():
		_say(false, "no deep water inside the perimeter")
		_end()
		return
	deep = site[0]
	heading = site[1]
	for i in 800:
		bank = deep - heading * i * 0.5
		if city.height(bank.x, bank.z) >= level - 0.3:
			break
	if not "--break=sink" in flags:
		var port := "--port=%d" % Net.PORT
		for arg in flags:
			if arg.begins_with("--port="):
				port = arg
		guest_pid = OS.create_process(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"),
				"res://tools/river_boats.tscn", "--", "--join=127.0.0.1", port])
		for i in 150:
			await _wait(0.5)
			if not multiplayer.get_peers().is_empty():
				peer = multiplayer.get_peers()[0]
				if main.players.get_node_or_null(str(peer)) != null:
					break
		if peer == 0:
			_say(false, "loopback guest did not join")
			_end()
			return
	for id: String in ids:
		await _trial(id)
		if failed:
			break
	if peer in multiplayer.get_peers():
		guest_do.rpc_id(peer, "end", Vector3.ZERO, Vector3.ZERO)
		await _wait(0.6)
	_end()


func _trial(id: String) -> void:
	var v: Node3D = main.spawn_entity({"id": id, "xform": Transform3D(Basis.looking_at(-heading, Vector3.UP),
			Vector3(deep.x, level + 0.3, deep.z)), "transient": true})
	if not is_instance_valid(v):
		_say(false, id + " spawn")
		return
	b = v.boat
	var motor: Dictionary = Mods.defs["base:motorboat"]
	var light := id == "base:jon_skiff"
	var draft := float(b.draft)
	var target := float(b.top_speed)
	_say((v.mass < motor.mass and draft < motor.boat.draft and target < motor.boat.top_speed)
			if light else (v.mass > motor.mass and draft > motor.boat.draft and target > motor.boat.top_speed),
			"%s mass %.0f kg, draft %.2f m, target %.1f m/s" % [id, v.mass, draft, target])
	if "--break=sink" in flags:
		v.buoyancy_off = true
	await _wait(5)
	var rest := level - draft - float(b.hull[0].y)
	var offset := 0.0
	var lean := 0.0
	for i in 60:
		await get_tree().physics_frame
		offset += (v.global_position.y - rest) / 60.0
		lean = maxf(lean, rad_to_deg(acos(clampf(v.global_basis.y.y, -1, 1))))
	_say(absf(offset) < 0.055 and lean < 3.0, "%s waterline error %.3f m, lean %.1f degrees" % [id, offset, lean])
	if failed:
		return
	_stand(v.to_global(Vector3(-2.5, 0.4, 0)))
	await _wait(0.6)
	me._use()
	await _wait(0.7)
	_say(me.vehicle == v and v.driver_id == 1, id + " boarded by host")
	if failed:
		return
	guest_do.rpc_id(peer, "stand", v.to_global(Vector3(2.5, 0.4, 0)), Vector3.ZERO)
	await _wait(1.6)
	guest_do.rpc_id(peer, "use", Vector3.ZERO, Vector3.ZERO)
	await _wait(1.7)
	_say(v.seat_of(peer) >= 0 and guest_seen.get("in_car", false), id + " guest takes a passenger seat")
	if failed:
		return
	var start: Vector3 = v.global_position
	me.auto_drive = Vector3(1, 0, 0)
	await _wait(7.5)
	var speed: float = v.linear_velocity.dot(v.global_basis.z)
	_say(start.distance_to(v.global_position) > 45 and speed > 0.82 * target and speed < 1.12 * target
			and (speed < 13.5 if light else speed > 16.5) and v.seat_of(peer) >= 0,
			"%s %.2f m/s with guest aboard, motorboat rated %.1f" % [id, speed, motor.boat.top_speed])
	var forward: Vector3 = v.global_basis.z
	me.auto_drive = Vector3(1, 0.65, 0)
	await _wait(2)
	var turn := rad_to_deg(forward.angle_to(v.global_basis.z))
	_say(turn > 20 and v.global_basis.y.y > 0.75, "%s turned %.1f degrees" % [id, turn])
	me.auto_drive = Vector3.ZERO
	await _shoal(v, id, rest)
	_place(v, deep, -heading, rest)
	await _wait(1)
	v.global_basis = v.global_basis * Basis(Vector3.BACK, deg_to_rad(55))
	v.sleeping = false
	await get_tree().physics_frame
	var tipped: float = v.global_basis.y.y
	await _wait(5)
	_say(tipped < 0.8 and v.global_basis.y.y > 0.98 and absf(v.global_position.y - rest) < 0.1,
			"%s recovers from roll, up %.2f to %.2f" % [id, tipped, v.global_basis.y.y])
	# Transfer control at rest, keeping the guest aboard through the roll and the bank.
	guest_do.rpc_id(peer, "use", Vector3.ZERO, Vector3.ZERO)
	await _wait(1.6)
	_say(v.seat_of(peer) < 0 and not guest_seen.get("in_car", true), id + " guest leaves at rest")
	me.auto_drive = null
	me._use()
	await _wait(1.0)
	_stand(v.global_position + Vector3.RIGHT * 10)
	guest_seen.clear()
	guest_do.rpc_id(peer, "stand", v.to_global(Vector3(-2.5, 0.4, 0)), Vector3.ZERO)
	await _wait(1.5)
	guest_do.rpc_id(peer, "use", Vector3.ZERO, Vector3.ZERO)
	await _wait(1.6)
	_say(v.driver_id == peer and guest_seen.get("in_car", false),
			"%s guest takes helm, driver %s peer %s seat %d report %s" % [id, v.driver_id, peer, v.seat_of(peer), guest_seen])
	if failed:
		return
	var part: String = CRAFT[id]
	v.hurt(110.0, 0, {"part": part})
	_say(v.has_lost(part) and not v.wrecked and v.health > 0, id + " lost " + part + " with hull intact")
	start = v.global_position
	var input := Vector3.ZERO if "--break=guest" in flags else Vector3(1, 0.14, 0)
	guest_do.rpc_id(peer, "drive", Vector3.ZERO, input)
	await _wait(4.5)
	guest_do.rpc_id(peer, "drive", Vector3.ZERO, Vector3.ZERO)
	guest_do.rpc_id(peer, "report", Vector3.ZERO, Vector3.ZERO)
	await _wait(1.6)
	var travel := start.distance_to(v.global_position)
	_say(v.driver_id == peer and travel > 18 and guest_seen.get("predicting", false)
			and guest_seen.get("in_car", false) and guest_seen.get("boat", Vector3.INF).distance_to(start) > 15,
			"%s guest drives after damage, %.1f m on host, guest %s" % [id, travel, guest_seen])
	if light and not failed:
		# An oar can be lost under power. A lost outboard must cut thrust.
		v.hurt(110.0, 0, {"part": "outboard"})
		guest_do.rpc_id(peer, "drive", Vector3.ZERO, Vector3(1, 0, 0))
		await _wait(1.2)
		_say(v.has_lost("outboard") and v.air_seen == Vector3.ZERO and v.driver_id == peer,
				id + " lost motor cuts thrust")
		guest_do.rpc_id(peer, "drive", Vector3.ZERO, Vector3.ZERO)
	guest_do.rpc_id(peer, "use", Vector3.ZERO, Vector3.ZERO)
	await _wait(1)
	v.queue_free()
	await _wait(0.5)


func _place(v: Node3D, at: Vector3, look: Vector3, y: float) -> void:
	v.global_transform = Transform3D(Basis.looking_at(look, Vector3.UP), Vector3(at.x, y, at.z))
	v.linear_velocity = Vector3.ZERO
	v.angular_velocity = Vector3.ZERO
	v.sleeping = false


func _shoal(v: Node3D, id: String, rest: float) -> void:
	_place(v, bank + heading * 13, heading, rest)
	await _wait(1)
	me.auto_drive = Vector3(0.24, 0, 0)
	var touched := false
	for i in 600:
		await get_tree().physics_frame
		if v.afloat_stats.get("aground", 0.0) > 0:
			touched = true
			break
	var here: Vector3 = v.global_position
	me.auto_drive = Vector3(0, 0, 1)
	await _wait(4.5)
	var back: float = (v.global_position - here).dot(heading)
	_say(touched and back > 3 and v.afloat_stats.get("aground", 1.0) == 0,
			"%s bank contact %s, reversed %.1f m into clear water" % [id, touched, back])
	me.auto_drive = Vector3.ZERO


func _say(ok: bool, what: String) -> void:
	print("RIVER_BOATS ", "ok " if ok else "FAIL ", what)
	if not ok:
		failed += 1


func _end() -> void:
	if multiplayer.is_server():
		print("RIVER_BOATS: PASS" if not failed else "RIVER_BOATS: FAIL (%d)" % failed)
	get_tree().quit(1 if failed else 0)
