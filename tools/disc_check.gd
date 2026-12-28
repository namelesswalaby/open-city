extends SceneTree
## godot --path . -s res://tools/disc_check.gd -- --host --map=base:region
## --disc-break lets a throw go through a wall. The blocked-pass check must fail.
## --disc-watch leaves the local player by the touchline for ordinary play.
const FIELD := Vector2i(-2, -16)
const KEY := "base:disc_practice"
var main: Node
var sport: Node
var me: Node3D
var failed := false
var camera: Camera3D


func _initialize() -> void:
	change_scene_to_file("res://core/main.tscn")
	_run()


func _wait(until: Callable, seconds: float) -> bool:
	for step in ceili(seconds * Engine.physics_ticks_per_second):
		if until.call():
			return true
		await physics_frame
	return until.call()


func _say(ok: bool, label: String) -> void:
	failed = failed or not ok
	print("DISC: ", "ok " if ok else "FAIL ", label)


func _shot(label: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/disc_check"))
	_say(root.get_texture().get_image().save_png("res://.test/disc_check/" + label + ".png") == OK, label)


func _run() -> void:
	await scene_changed
	main = current_scene
	await _wait(func(): return main.in_game and main.local_player() != null, 30.0)
	me = main.local_player()
	sport = root.get_node_or_null("Hooks/base_ultimate")
	if me == null or sport == null or main.map_id != "base:region":
		_say(false, "requires region host and practice script")
		_done()
		return
	var flight = load("res://core/disc_flight.gd")
	var x := Vector3.RIGHT
	_say(is_equal_approx(flight.reach_time(-x, x, x, -x, 0.4), 0.4), "swept crossing during a long frame")
	_say(flight.reach_time(-x, x, Vector3.UP, Vector3.UP, 0.4) == INF, "outside reach stays a miss")
	var center: Vector3 = main.city.origin(FIELD)
	me.teleport(main.ground(center + Vector3(50, 0, 88)) + Vector3.UP)
	var ready := await _wait(func(): return sport.phase in ["hold", "flight", "windup"], 58.0)
	var ambient := root.get_node("Hooks/base_ambient")
	_say(ready, "natural pickup at %s phase=%s walkers=%d wanted=%d" % [sport.cell, sport.phase, ambient.walkers.size(), ambient._want_walkers])
	if not ready:
		_done()
		return
	center = sport.center
	me.teleport(center + Vector3(0, 1, 24))
	if "--disc-watch" in OS.get_cmdline_user_args():
		return
	camera = Camera3D.new()
	main.add_child(camera)
	camera.global_position = center + Vector3(0, 3.5, 31)
	camera.look_at(center + Vector3(0, 1.35, 15))
	camera.fov = 47
	camera.make_current()
	var players: Array = sport.pair.duplicate()
	for p in players:
		_say(ambient.walkers.any(func(w): return w.node == p) and p.errand.get("name") == KEY, "ordinary walker with one errand")
	var connected := await _connect_guest()
	_say(connected, "late guest receives current practice")
	if not connected:
		_done()
		return
	await physics_frame
	if is_instance_valid(guest_sport.disc):
		guest_sport.disc.layers = 0
	var seq: int = sport.serial
	_say(await _wait(func(): return sport.phase == "hold" and sport.passes >= 1, 6.0), "stationary catch")
	if sport.phase != "hold":
		_done()
		return
	await _shot("hold")
	var runner: Node3D = sport.pair[1 - sport.holder]
	var before := runner.global_position
	var seen := await _wait(func(): return sport.phase == "flight" and sport.age >= 0.45, 5.0)
	_say(seen and sport.disc.visible and sport.serial > seq, "one visible flight")
	if not seen:
		_done()
		return
	_say(guest_sport.view.get("serial") == sport.serial and guest_sport.view.has("target") and guest_sport.disc.visible, "guest received this release")
	await _shot("pass")
	_say(await _wait(func(): return sport.phase == "hold" and sport.pair[sport.holder] == runner, 3.0), "moving catch")
	_say(before.distance_to(runner.global_position) > 0.6, "receiver moved %.2f m" % before.distance_to(runner.global_position))
	if sport.phase != "hold":
		_done()
		return
	_say(await _wait(func(): return guest_sport.view.get("holder") == str(runner.name), 0.5), "guest sees the same catcher")
	await _shot("catch")
	var prior: int = sport.passes
	var wall := StaticBody3D.new()
	var col := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.3, 4, 12)
	col.shape = box
	wall.add_child(col)
	main.add_child(wall)
	wall.global_position = center + Vector3(0, 2, 15)
	if "--disc-break" in OS.get_cmdline_user_args():
		wall.collision_layer = 0
	var stopped := await _wait(func(): return sport.phase == "blocked" or sport.passes > prior, 6.0)
	_say(stopped and sport.phase == "blocked" and sport.passes == prior, "wall prevents catch")
	_say(await _wait(func(): return guest_sport.view.has("down"), 0.5), "guest sees drop")
	wall.queue_free()
	if failed:
		_done()
		return
	_say(await _wait(func(): return sport.phase == "retrieve", 3.0), "pursue the dropped disc when clear")
	_say(await _wait(func(): return sport.passes > prior, 38.0), "same pair completes a pass after obstruction")
	_say(await _wait(func(): return sport.phase == "flight", 5.0), "another throw")
	if sport.phase == "flight":
		var p: Node3D = sport.pair[0]
		p.scared = 3.0
		await physics_frame
		await physics_frame
		_say(sport.phase == "rest" and p.scared > 0.0 and p.errand.is_empty(), "fear takes priority")
	_say(await _wait(func(): return guest_sport.view.is_empty(), 0.5), "guest sees practice end")
	await physics_frame
	_say(not sport.disc.visible and not main.map_view.extra_places.has(KEY) and players.all(func(p): return not is_instance_valid(p) or p.errand.get("name") != KEY), "disc, marker and both slots released")
	_done()


func _done() -> void:
	if guest_link != null:
		guest_link.close()
	if host_link != null:
		host_link.close()
	print("DISC: ", "FAIL" if failed else "PASS")
	main.quit_quietly(int(failed))


## Two SceneMultiplayer branches in this same Godot process. Forward only
## this activity through the real Net.share RPC, including late initial state.
var test_host: Node
var test_guest: Node
var guest_sport: Node
var host_link: ENetMultiplayerPeer
var guest_link: ENetMultiplayerPeer


func _side(label: String, link: ENetMultiplayerPeer) -> Node:
	var side := Node.new()
	side.name = label
	root.add_child(side)
	var api := SceneMultiplayer.new()
	set_multiplayer(api, side.get_path())
	api.multiplayer_peer = link
	var net: Node = load("res://core/net.gd").new()
	net.name = "Net"
	side.add_child(net)
	return net


func _connect_guest() -> bool:
	host_link = ENetMultiplayerPeer.new()
	guest_link = ENetMultiplayerPeer.new()
	host_link.set_bind_ip("127.0.0.1")
	if host_link.create_server(24879, 1) != OK:
		return false
	test_host = _side("PracticeHost", host_link)
	test_host.share(KEY, root.get_node("Net").shared[KEY])
	root.get_node("Net").shared_changed.connect(func(k, v):
		if k == KEY:
			test_host.share(k, v))
	if guest_link.create_client("127.0.0.1", 24879) != OK:
		return false
	test_guest = _side("PracticeGuest", guest_link)
	guest_sport = sport.get_script().new()
	test_guest.add_child(guest_sport)
	# In one process the autoload is the host. Bind the second renderer to
	# the guest's stream only. It sees the same physical actors in this test.
	root.get_node("Net").shared_changed.disconnect(guest_sport._receive)
	guest_sport._receive(KEY, {})
	test_guest.shared_changed.connect(guest_sport._receive)
	return await _wait(func(): return not guest_sport.view.is_empty(), 4.0)
