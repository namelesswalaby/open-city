extends "res://tools/arcade.gd"
## Real 810 Main only. No synthetic places, performances or note actions.

func _end() -> void:
	print("STRICKLAND: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)


func run() -> void:
	main = get_parent()
	get_tree().create_timer(105.0).timeout.connect(func():
		print("STRICKLAND: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	gtr = get_node_or_null("/root/Hooks/base_guitar")
	_say(multiplayer.is_server() and gtr != null and gtr.guitars.has("test_guitar"), "host and original guitar data")
	if failed > 0:
		_end()
		return
	Net.ui_open = false
	var start := Vector3(-7332.25, 0, 7959.5)
	start.y = main.city.stand_on(start) + 0.6
	me.teleport(start)
	await _until(func(): return main.city.is_loaded(Vector2i(-73, 80)) and not gtr.places.is_empty(), 65.0)
	await _wait(0.6)
	var hits: Array[Node3D] = []
	for node in get_tree().get_nodes_in_group("guitar_places"):
		if node is Node3D and node.get_parent().get_meta("about", "") == "Strickland Guitars":
			hits.append(node)
	_say(hits.size() == 1 and main.city.is_loaded(Vector2i(-73, 80)), "one 810 Main instrument")
	if failed > 0:
		_end()
		return
	var gp: Node3D = hits[0]
	var pos := gp.global_position
	var gk: String = gtr.key_of("test_guitar", pos)
	_say(Vector2(pos.x, pos.z).distance_to(Vector2(-7327.44, 7968.0)) < 0.02 and gp.global_basis.z.dot(Vector3.LEFT) > 0.999, "world hook frame")
	_say(gtr.places.has(gk) and gtr.places[gk]["node"] == gp and Vector2(me.global_position.x, me.global_position.z).distance_to(Vector2(start.x, start.z)) < 1.0 and gtr.offers_for(me).is_empty(), "registered, no street offer")
	if failed > 0:
		_end()
		return
	var body: Node3D = gtr.places[gk]["body"]
	var hook: Vector3 = gp.global_transform * Vector3(0, 1.5, 0)
	var stand := Vector3(0, 0, 0.9)
	var peer := int(me.get("peer_id"))
	for trial in 2:
		await _stand(gp, stand, Vector3.ZERO)
		var won: Dictionary = main.offers.look(me)
		_say(str(won.get("verb", "")) == "guitar" and won.get("thing") == gtr and body.global_position.distance_to(hook) < 0.05, "offered at hook")
		if failed > 0:
			_end()
			return
		main.offers.press(me, "use")
		await _until(func(): return gtr.held == gk, 3.0)
		await _wait(0.3)
		_say(int(_grec(gk).get("holder", 0)) == peer and gtr.held == gk and Net.ui_open and body.global_position.distance_to(me.global_position) < 1.5, "picked up")
		if failed > 0:
			_end()
			return
		if trial == 0:
			await _key("use")
		else:
			var to: Vector3 = gp.global_transform * Vector3(0, 0, 7)
			to.y = main.city.stand_on(to) + 0.2
			me.teleport(to)
		await _until(func(): return int(_grec(gk).get("holder", -1)) == 0, 3.0)
		await _wait(0.3)
		var line: String = gtr.guitars["test_guitar"]["lines"]["back" if trial == 0 else "stays"]
		_say(int(_grec(gk).get("holder", -1)) == 0 and str(_grec(gk).get("line", "")) == line and gtr.held == "" and not Net.ui_open and body.global_position.distance_to(hook) < 0.05, "return %d, back on hook and player released" % trial)
		if failed > 0:
			_end()
			return
		if trial == 0:
			var walked := await _walks()
			_say(walked > 0.5, "walked %.2f m" % walked)
		else:
			_say(gtr.offers_for(me).is_empty(), "no offer beyond hold range")
	_end()
