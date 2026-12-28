extends "res://tools/oxgate_activity_views.gd"
## Private staged measurement. The parent still owns the actual streamed
## cabinet, placement, prompt, camera, frame output, mute and timeout.
func _game() -> void:
	_say(site == "vault" and staged and not revisit and arc.checking, "isolated staged score pass only")
	if failed > 0:
		return
	var saved_eye := eye.global_transform
	var k := key_id
	var conf: Dictionary = arc.arcades["test_arcade"]
	var g: Dictionary = conf["game"]
	var key := "peer %d" % int(me.get("peer_id"))
	var peer := int(me.get("peer_id"))
	# --- A2: a coin.
	var purse: int = main.economy.purse(key)
	main.offers.press(me, "use")
	await _until(func(): return not arc.mine.is_empty(), 3.0)
	_say(main.economy.purse(key) == purse - int(conf["price"]) and int(_arec(k).get("player", 0)) == peer and Net.ui_open and not arc.mine.is_empty(),
		"A2 a coin in: the purse %d -> %d, the game is %s's, held at the cabinet %s, '%s'" % [purse, main.economy.purse(key), _arec(k).get("player", 0), Net.ui_open, _arec(k).get("line", "")])

	if failed > 0:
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

	if failed > 0:
		return
	var pl: Dictionary = arc.places[k]
	var leaders := (pl["best"] as Label3D).text
	var voice := (pl["voice"] as Label3D).text
	print("SCORE_VIEW list=", leaders.replace("\n", "/"), " voice=", voice, " score=", (pl["score"] as Label3D).text)
	_say(voice == rec["line"] and leaders.contains(str(best[0][0])) and leaders.contains(str(best[0][1])), "actual score and name on real labels")
	_say(not pl["sound"].playing and eye.global_position.distance_to(saved_eye.origin) < 0.02 and eye.global_basis.z.dot(saved_eye.basis.z) > 0.999, "same silent offer view")
	await _shot("leaders")
	if failed == 0:
		await _stand(anchor,Vector3(0,0,1.9),Vector3.ZERO)
		_aim_at(anchor.to_global(Vector3(0,1.04,0.3)))
		await _shot("leaders_cabinet")
