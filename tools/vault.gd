extends "res://tools/arcade.gd"
## Isolated host diagnostic. Uses the existing input, scoring and walk checks.
## The only cabinet must come from the streamed Main Street shop.

func _finish_vault() -> void:
	print("VAULT: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)


func run() -> void:
	main = get_parent()
	get_tree().create_timer(110.0).timeout.connect(func():
		print("VAULT: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	arc = get_node_or_null("/root/Hooks/base_arcade")
	_say(multiplayer.is_server() and arc != null and arc.checking and arc.arcades.has("test_arcade"), "host, private check mode, actual cabinet hook and data")
	if failed > 0:
		_finish_vault()
		return
	Net.ui_open = false
	main.economy.force = 1
	var outside := Vector3(-7837.6, 0.0, 7959.6)
	outside.y = main.city.stand_on(outside) + 0.6
	me.teleport(outside)
	var nearby: Callable = func() -> bool:
		return main.city.is_loaded(Vector2i(-78, 80)) and not arc.places.is_empty()
	await _until(nearby, 65.0)
	await _wait(0.6)
	var hits: Array[Node3D] = []
	for node in get_tree().get_nodes_in_group("arcade_places"):
		if node is Node3D and node.get_parent().get_meta("about", "") == "The Vault":
			hits.append(node)
	_say(hits.size() == 1 and nearby.call(), "one real cabinet under The Vault after streaming")
	if failed > 0:
		_finish_vault()
		return
	var cab: Node3D = hits[0]
	var pos: Vector3 = cab.global_position
	var k: String = arc.key_of("test_arcade", pos)
	_say(Vector2(pos.x, pos.z).distance_to(Vector2(-7834.2, 7966.5)) < 0.02 and cab.global_basis.z.dot(Vector3.FORWARD) > 0.999, "street-facing foot at %s" % pos)
	_say(arc.places.has(k) and arc.places[k]["node"] == cab and Vector2(me.global_position.x, me.global_position.z).distance_to(Vector2(outside.x, outside.z)) < 1.0 and arc.offers_for(me).is_empty(), "registered at this shop, no arcade offer from pavement")
	if failed > 0:
		_finish_vault()
		return
	var conf: Dictionary = arc.arcades["test_arcade"]
	var g: Dictionary = conf["game"]
	var key := "peer %d" % int(me.get("peer_id"))
	var peer := int(me.get("peer_id"))

	# --- A1: idle.
	await _stand(cab, Vector3(0, 0, 0.9), Vector3(0, 0, 0))
	var won: Dictionary = main.offers.look(me)
	_say(arc.places.has(k) and int(_arec(k).get("player", -1)) == 0 and str(won.get("verb", "")) == "arcade" and str(won.get("label", "")).contains("CONE RUN") and arc.shown_sig(k) != "(no picture)",
		"A1 the cabinet stands idle: the offer is '%s' (%s)" % [won.get("verb", ""), won.get("label", "")])

	if failed > 0:
		_finish_vault()
		return

	# --- A2: a coin.
	var purse: int = main.economy.purse(key)
	main.offers.press(me, "use")
	await _until(func(): return not arc.mine.is_empty(), 3.0)
	_say(main.economy.purse(key) == purse - int(conf["price"]) and int(_arec(k).get("player", 0)) == peer and Net.ui_open and not arc.mine.is_empty(),
		"A2 a coin in: the purse %d -> %d, the game is %s's, held at the cabinet %s, '%s'" % [purse, main.economy.purse(key), _arec(k).get("player", 0), Net.ui_open, _arec(k).get("line", "")])

	if failed > 0:
		_finish_vault()
		return

	# --- A3: played to a score with the keys, then into a cone.
	var steered := 0
	var t := 0.0
	while not arc.mine.is_empty() and t < 60.0:
		var n := int(arc.mine["tick"])
		var lane := int(arc.mine["lane"])
		var r: Dictionary = arc.result(g, int(arc.mine["seed"]), arc.mine["moves"], n)
		var want := lane
		var crash := int(r["score"]) >= 6
		var sd := int(arc.mine["seed"])
		if n < 2:
			want = 0
		elif n < 4:
			want = 1
		elif crash:                            # into the cone that reaches the foot next, one lane over at most
			for l in [lane - 1, lane + 1]:
				if l >= 0 and l < int(g["lanes"]) and not _safe(g, sd, n + 1, l):
					want = l
		else:
			want = _plan(g, sd, n, lane)
		if want != lane:
			steered += 1
			await _key("move_left" if want < lane else "move_right")
		else:
			await _wait(0.05)
		t += 0.06
	await _until(func(): return int(_arec(k).get("player", 0)) == 0, 3.0)
	var rec := _arec(k)
	var predicted: Dictionary = arc.result(g, int(rec.get("seed", 0)), rec.get("moves", []), int(rec.get("tick", 0)))
	var best: Array = rec.get("best", [])
	_say(int(rec.get("over", -1)) >= 0 and int(rec.get("score", 0)) >= 6 and int(predicted["score"]) == int(rec["score"]) and int(predicted["over"]) == int(rec["over"]) and steered >= 2 and rec["moves"].size() >= 3,
		"A3 played with %d key presses: over at tick %d, scored %d (worked out again from the record: %d)" % [steered, int(rec.get("over", -1)), int(rec.get("score", 0)), int(predicted["score"])])
	_say(not best.is_empty() and str(best[0][0]) == str(conf["lines"]["name"]) % peer and int(best[0][1]) == int(rec.get("score", -1)) and str(rec.get("line", "")).begins_with("NEW HIGH SCORE"),
		"A3 the high scores %s, the cabinet says '%s'" % [best, rec.get("line", "")])
	await _wait(0.5)
	_say(not Net.ui_open and arc.mine.is_empty(), "A3 after the game the player is free: held %s" % Net.ui_open)

	# --- A4: a second game, walked away from.
	main.offers.press(me, "use")
	await _until(func(): return not arc.mine.is_empty(), 3.0)
	await _wait(1.2)
	var mid := int(_arec(k).get("tick", 0))
	await _key("use")
	await _until(func(): return int(_arec(k).get("player", 0)) == 0, 2.0)
	await _wait(0.3)
	var walked := await _walks()
	_say(mid > 0 and int(_arec(k).get("player", 0)) == 0 and str(_arec(k).get("line", "")).begins_with("Walked off") and not Net.ui_open and walked > 0.5,
		"A4 walked away at tick %d: '%s', held %s, then walked %.2f m" % [mid, _arec(k).get("line", ""), Net.ui_open, walked])
	_finish_vault()
