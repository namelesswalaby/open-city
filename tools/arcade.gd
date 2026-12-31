extends Node
## Check: the arcade cabinet and the shop's guitar, from data alone (item 795; mods/base/scripts/arcade.gd and
## guitar.gd, mods/base/arcades/test_arcade.json, mods/base/guitars/test_guitar.json, the test place
## tools/arcade_place.tscn). The host stands the test place on open ground by the player, shares where, and
## waits for a guest, which stands it there too. Everything through the real offers and the real input actions:
##   A1 the cabinet stands idle: nobody playing, the offer at it is to play, the screen has a picture;
##   A2 Use: the coin leaves the purse, the game is this player's, the player is held at the cabinet;
##   A3 played with Left and Right (an autopilot that reads the road) to a score, then steered into a cone: the
##      host ends it, its score is what this machine predicted, it heads the high scores; the player is free;
##   A4 a second game, Use halfway: walked away, the player is free and walks;
##   G1 Use at the guitar: held, the player held still to play;
##   G2 five people pass by; keys 1 to 5: five notes, each heard; some of the people stop to listen;
##   G3 Use: back on its hook, the player free;
##   G4 picked up again and the player moved off out of the shop: the shop puts it back and says so.
## The guest draws from the host's record alone and compares, at each change, its cabinet's screen (the very
## texture) with the picture the record makes, the high scores, the notes it heard and where the guitar hangs.
##     godot --headless --path . tools/arcade.tscn -- --host --arcade-check  (and: tools/arcade.tscn -- --join=127.0.0.1 --arcade-check)
## With --arcade-at=gullys on both (and --map=base:region) it plays the cabinet and the guitar that stand in Gully's in
## Oxgate (tools/make_oxgate_crossroads.py PLAY) instead of the test place; with a window, --arcade-shot takes three pictures
## of them into .test/arcade_pics/ and plays nothing.
## Ends with ARCADE: PASS or FAIL (ARCADE guest: for the guest). Made faults: --arcade-break=free (A2 fails),
## --arcade-break=stuck (A4 fails), --guitar-break=stuck (G3 fails), --guitar-break=nobody (G2 fails),
## --arcade-break=guest, --arcade-break=still, --guitar-break=deaf and --guitar-break=mute on the guest (the guest
## fails), --guitar-break=backwards (G2 fails), --guitar-break=hoard (G2b fails). The guest counts only distinct, advancing gameplay ticks drawn as the
## record says, and a game over only after its game was seen running; each machine compares the streams it really
## started playing with the five notes' own files, in order.

const PLACE := preload("res://tools/arcade_place.tscn")
const SHARED_AT := "arcade_check_at"
const SHARED_DONE := "arcade_check_done"

var main: Node
var me: Node3D
var arc: Node
var gtr: Node
var place: Node3D
var failed := 0


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("ARCADE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func run() -> void:
	main = get_parent()
	get_tree().create_timer(200.0 if not real else 320.0).timeout.connect(func():
		print("ARCADE%s: FAIL (timed out)" % (" guest" if not multiplayer.is_server() else ""))
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	Net.ui_open = false
	me = main.local_player()
	arc = get_node_or_null("/root/Hooks/base_arcade")
	gtr = get_node_or_null("/root/Hooks/base_guitar")
	if arc == null or gtr == null:
		print("ARCADE: FAIL the keepers (mods/base/scripts/arcade.gd, guitar.gd) were not loaded: %s %s" % [arc, gtr])
		get_tree().quit(1)
		return
	if multiplayer.is_server():
		await host()
	else:
		await guest()


## Gully's own cabinet and guitar: the node they both hang on. Its square is built once somebody is near it.
const GULLYS := Vector3(-6430.0, 0.0, 7788.0)
var real := "--arcade-at=gullys" in OS.get_cmdline_user_args()

func _find_place() -> void:
	var at := GULLYS
	at.y = main.city.height(at.x, at.z) + 1.0
	if multiplayer.is_server():
		me.teleport(at)                # (a guest is sent there by the host)
	var t := 0.0
	while place == null and t < 60.0:
		await _wait(0.5)
		t += 0.5
		for n in get_tree().get_nodes_in_group("arcade_places"):
			if n.get_parent().name == "OutFastFoodGullys" and n.get_parent().has_node("Guitar"):
				place = n.get_parent()
	await _wait(2.0)


func _stand_place(at: Vector3) -> void:
	place = PLACE.instantiate()
	main.add_child(place)
	place.global_position = at


func _stand(p: Node3D, local: Vector3, look: Vector3) -> void:
	var at := p.global_transform * Vector3(local.x, 0.0, local.z)
	at.y = main.city.stand_on(at) + 0.2 if not real else p.global_position.y + 0.1
	me.teleport(at)
	var to := p.global_transform * look - at
	to.y = 0.0
	if to.length() > 0.01:
		me.global_basis = Basis.looking_at(to.normalized(), Vector3.UP)
	await _wait(0.8)


func _clear_spot() -> Vector3:
	var space := me.get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	box.size = Vector3(12.0, 2.0, 8.0)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.exclude = [me.get_rid()]
	var tries: Array = []
	for dx in range(-60, 61, 6):
		for dz in range(-60, 61, 6):
			tries.append(Vector3(dx, 0, dz))
	tries.sort_custom(func(a, b): return a.length() < b.length())
	for d: Vector3 in tries:
		var at := me.global_position + d
		at.y = main.city.stand_on(at)
		var lo := INF
		var hi := -INF
		for c in [Vector3(-3, 0, -3), Vector3(8, 0, -3), Vector3(-3, 0, 4), Vector3(8, 0, 4)]:
			var y: float = main.city.stand_on(at + c)
			lo = minf(lo, y)
			hi = maxf(hi, y)
		if hi - lo > 0.3:
			continue
		q.transform = Transform3D(Basis(), at + Vector3(2.5, 1.3 + hi - at.y, 0.5))
		if space.intersect_shape(q, 1).is_empty():
			return at
	print("ARCADE FAIL: no open patch for the test place near the spawn")
	return me.global_position


## Presses an input action for one frame, as a key would: pressed as the frame starts, before the scripts'
## _process (a timer's callback comes after it, and the press would never be "just pressed").
func _key(action: String) -> void:
	await get_tree().process_frame
	Input.action_press(action)
	await get_tree().process_frame
	await get_tree().process_frame
	Input.action_release(action)
	await get_tree().process_frame


func _until(cond: Callable, most: float) -> float:
	var t := 0.0
	while not cond.call() and t < most:
		await _wait(0.1)
		t += 0.1
	return t


## Can the player walk: back (away from the thing faced) held half a second moves them.
func _walks() -> float:
	var from := me.global_position
	Input.action_press("move_back")
	await _wait(0.6)
	Input.action_release("move_back")
	await _wait(0.2)
	return Vector2(me.global_position.x - from.x, me.global_position.z - from.z).length()


## The autopilot: is lane l clear of cones at the road's foot at tick t?
func _safe(g: Dictionary, sd: int, t: int, l: int) -> bool:
	return not arc.cones(g, sd, t - (int(g["rows"]) - 1)).has(l)


## The lane to be in now (one step at most): clear now and next tick, with a clear way on for `ahead` ticks.
func _plan(g: Dictionary, sd: int, n: int, lane: int) -> int:
	for l in [lane, lane - 1, lane + 1]:
		if l >= 0 and l < int(g["lanes"]) and _safe(g, sd, n, l) and _safe(g, sd, n + 1, l) and _way(g, sd, n + 1, l, 4):
			return l
	return lane


func _way(g: Dictionary, sd: int, t: int, l: int, ahead: int) -> bool:
	if ahead == 0:
		return true
	for m in [l, l - 1, l + 1]:
		if m >= 0 and m < int(g["lanes"]) and _safe(g, sd, t + 1, m) and _way(g, sd, t + 1, m, ahead - 1):
			return true
	return false


func _arec(k: String) -> Dictionary:
	return (Net.shared.get("arcade", {}) as Dictionary).get(k, {})


func _grec(k: String) -> Dictionary:
	return (Net.shared.get("guitar", {}) as Dictionary).get(k, {})


func host() -> void:
	main.economy.force = 1
	var at := Vector3.ZERO
	if real:
		await _find_place()
		if place == null:
			print("ARCADE: FAIL nothing to play in Gully's")
			get_tree().quit(1)
			return
		at = place.global_position
		if "--arcade-shot" in OS.get_cmdline_user_args():
			await _pictures()
			get_tree().quit(0)
			return
	else:
		at = _clear_spot()
		_stand_place(at)
	Net.share(SHARED_AT, [at.x, at.y, at.z])
	for e in main.entities.get_children():
		if e is RigidBody3D and Vector2(e.global_position.x - at.x, e.global_position.z - at.z).length() < 14.0:
			e.queue_free()
	print("ARCADE the test place stands at %s" % at.snappedf(0.01))
	var t := 0.0
	while multiplayer.get_peers().is_empty() and t < 90.0:
		await _wait(0.5)
		t += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined after %.1f s" % t)
	if real:                           # (Oxgate takes a guest a while to load: nothing is played until it stands in the room)
		for p in main.players.get_children():      # (only the host may move a player: core/player.gd teleport)
			if p != me:
				p.rpc_id(int(p.get("peer_id")), "teleport", place.global_transform * Vector3(0.0, 0.3, 4.6))
		var there := func() -> bool: return main.players.get_children().any(func(p): return p != me and p.global_position.distance_to(place.global_transform * Vector3(0, 0, 4.6)) < 4.0)
		var waited := await _until(there, 120.0)
		_say(there.call(), "the guest stood in the room with it after %.1f s more" % waited)
	await _wait(3.0)
	var cab := place.get_node("Arcade") as Node3D
	var k: String = arc.key_of("test_arcade", cab.global_position)
	var conf: Dictionary = arc.arcades["test_arcade"]
	var g: Dictionary = conf["game"]
	var key := "peer %d" % int(me.get("peer_id"))
	var peer := int(me.get("peer_id"))

	# --- A1: idle.
	await _stand(cab, Vector3(0, 0, 0.9), Vector3(0, 0, 0))
	var won: Dictionary = main.offers.look(me)
	_say(arc.places.has(k) and int(_arec(k).get("player", -1)) == 0 and str(won.get("verb", "")) == "arcade" and arc.shown_sig(k) != "(no picture)",
		"A1 the cabinet stands idle: the offer is '%s' (%s)" % [won.get("verb", ""), won.get("label", "")])

	# --- A2: a coin.
	var purse: int = main.economy.purse(key)
	main.offers.press(me, "use")
	await _until(func(): return not arc.mine.is_empty(), 3.0)
	_say(main.economy.purse(key) == purse - int(conf["price"]) and int(_arec(k).get("player", 0)) == peer and Net.ui_open and not arc.mine.is_empty(),
		"A2 a coin in: the purse %d -> %d, the game is %s's, held at the cabinet %s, '%s'" % [purse, main.economy.purse(key), _arec(k).get("player", 0), Net.ui_open, _arec(k).get("line", "")])

	# --- A3: played to a score with the keys, then into a cone.
	var steered := 0
	t = 0.0
	while not arc.mine.is_empty() and t < 60.0:
		var n := int(arc.mine["tick"])
		var lane := int(arc.mine["lane"])
		var r: Dictionary = arc.result(g, int(arc.mine["seed"]), arc.mine["moves"], n)
		var want := lane
		var crash := int(r["score"]) >= 6
		var sd := int(arc.mine["seed"])
		if crash:                            # into the cone that reaches the foot next, one lane over at most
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
	_say(int(rec.get("over", -1)) >= 0 and int(rec.get("score", 0)) >= 6 and int(predicted["score"]) == int(rec["score"]) and steered >= 2,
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
	if Net.ui_open:
		main.call("_set_ui_open", false)
	if not arc.mine.is_empty():
		arc.mine = {}

	# --- G1: the guitar, three people by it.
	var gp := place.get_node("Guitar") as Node3D
	var gk: String = gtr.key_of("test_guitar", gp.global_position)
	var gconf: Dictionary = gtr.guitars["test_guitar"]
	await _stand(gp, Vector3(0, 0, 0.9), Vector3(0, 0, 0))
	won = main.offers.look(me)
	_say(str(won.get("verb", "")) == "guitar", "G1 at the guitar the offer is '%s' (%s)" % [won.get("verb", ""), won.get("label", "")])
	main.offers.press(me, "use")
	await _until(func(): return gtr.held != "", 3.0)
	await _wait(0.3)
	var body: Node3D = gtr.places[gk]["body"]
	_say(int(_grec(gk).get("holder", 0)) == peer and gtr.held == gk and Net.ui_open and body.global_position.distance_to(me.global_position) < 1.5,
		"G1 picked up: held by %s, the player held still %s, the guitar %.2f m from them" % [_grec(gk).get("holder", 0), Net.ui_open, body.global_position.distance_to(me.global_position)])

	# --- G2: five notes, with people by.
	var people: Array = []             # people passing: they walk on toward the pavements unless they stop
	for off in [Vector3(-2.5, 0, 2.5), Vector3(-1, 0, 3.5), Vector3(2.5, 0, 2.5), Vector3(-2, 0, 4.5), Vector3(1.5, 0, 4)]:
		var pat: Vector3 = gp.global_transform * off
		pat.y = main.city.stand_on(pat) + 0.1 if not real else gp.global_position.y + 1.0
		var p: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), pat), "path": [pat], "transient": true})
		if p != null:
			people.append(p)
	for i in 5:
		await _key("menu_%d" % (i + 1))
		await _wait(0.25)
	await _wait(0.5)
	var listening := people.filter(func(p): return is_instance_valid(p) and float(p.get("watching")) > 0.0).size()
	_say(int(_grec(gk).get("notes", 0)) == 5 and int(gtr.heard_count.get(gk, 0)) == 5 and gtr.played_ok(gk, 5),
		"G2 keys 1 to 5: %d notes on the record, %d heard here, the last %d; really played here: %s (the five notes in order: %s)" % [
			int(_grec(gk).get("notes", 0)), int(gtr.heard_count.get(gk, 0)), int(_grec(gk).get("last", -1)), gtr.played.get(gk, []), gtr.played_ok(gk, 5)])
	# (what a session keeps of the notes played has an end: item 795, Codex 2026-12-23. This machine alone: _note tells nobody)
	for n in 200:
		gtr._note(gk, n % 5)
	var kept: int = (gtr.played.get(gk, []) as Array).size()
	_say(kept > 0 and kept <= 32, "G2b 200 notes more: this machine keeps the last %d of them, 32 at the most" % kept)
	_say(listening >= 1 and listening < people.size() + 1 and (_grec(gk).get("listeners", []) as Array).size() == listening,
		"G2 %d of %d people stopped to listen: '%s' (each: %s)" % [listening, people.size(), _grec(gk).get("line", ""),
			people.map(func(p): return "gone" if not is_instance_valid(p) else "%.1f m watch %.1f scared %.1f angry %.1f" % [
				p.global_position.distance_to(body.global_position), float(p.get("watching")), float(p.get("scared")), float(p.get("angry"))])])

	# --- G3: put back.
	await _key("use")
	await _until(func(): return int(_grec(gk).get("holder", -1)) == 0, 2.0)
	await _wait(0.3)
	var hook: Vector3 = gp.global_transform * Vector3(0, 1.5, 0)
	walked = await _walks()
	_say(int(_grec(gk).get("holder", -1)) == 0 and gtr.held == "" and not Net.ui_open and body.global_position.distance_to(hook) < 0.05 and walked > 0.5,
		"G3 put back: '%s', on its hook %.2f m, then walked %.2f m" % [_grec(gk).get("line", ""), body.global_position.distance_to(hook), walked])

	# --- G4: carried off.
	await _stand(gp, Vector3(0, 0, 0.9), Vector3(0, 0, 0))
	main.offers.press(me, "use")
	await _until(func(): return gtr.held != "", 3.0)
	var to: Vector3 = gp.global_transform * Vector3(0, 0, 7)
	to.y = main.city.stand_on(to) + 0.2 if not real else gp.global_position.y + 0.1
	me.teleport(to)
	await _until(func(): return int(_grec(gk).get("holder", -1)) == 0, 3.0)
	await _wait(0.3)
	_say(int(_grec(gk).get("holder", -1)) == 0 and str(_grec(gk).get("line", "")) == str(gconf["lines"]["stays"]) and gtr.held == "" and not Net.ui_open and body.global_position.distance_to(hook) < 0.05,
		"G4 carried off: '%s', back on its hook, the player free %s" % [_grec(gk).get("line", ""), not Net.ui_open])

	Net.share(SHARED_DONE, true)
	await _wait(3.0)
	print("ARCADE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## The two in Gully's, from inside, by day.
func _pictures() -> void:
	var dir := ProjectSettings.globalize_path("res://.test/arcade_pics")
	DirAccess.make_dir_recursive_absolute(dir)
	get_window().size = Vector2i(1920, 1080)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	me.teleport(place.global_transform * Vector3(0.0, 0.3, 4.6))
	me.visible = false
	var cam := Camera3D.new()
	cam.fov = 62.0
	main.add_child(cam)
	for v: Array in [["cabinet", Vector3(0.3, 1.75, 3.9), Vector3(2.4, 1.2, 8.3)], ["guitar", Vector3(-0.6, 1.7, 4.4), Vector3(-5.7, 1.3, 5.35)], ["from_the_door", Vector3(0.0, 1.7, 8.2), Vector3(-0.5, 1.4, 0.0)]]:
		cam.look_at_from_position(place.global_transform * v[1], place.global_transform * v[2], Vector3.UP)
		cam.current = true
		await _wait(3.0)
		await RenderingServer.frame_post_draw
		print("ARCADE picture %s: %s" % [v[0], error_string(get_viewport().get_texture().get_image().save_png(dir.path_join(str(v[0]) + ".png")))])


## The guest: stands the place where the host says, and checks that what it draws is what the record says.
func guest() -> void:
	var t := 0.0
	while not Net.shared.has(SHARED_AT) and t < 60.0:
		await _wait(0.25)
		t += 0.25
	if not Net.shared.has(SHARED_AT):
		print("ARCADE guest: FAIL the host never said where the place is")
		get_tree().quit(1)
		return
	var a: Array = Net.shared[SHARED_AT]
	if real:
		await _find_place()
		if place == null:
			print("ARCADE guest: FAIL nothing to play in Gully's")
			get_tree().quit(1)
			return
	else:
		_stand_place(Vector3(float(a[0]), float(a[1]), float(a[2])))
	var aside := place.global_position + Vector3(2.5, 0, 9)
	aside.y = main.city.stand_on(aside) + 0.2
	if not real:                       # (in Gully's the host has put this player in the middle of the room)
		me.teleport(aside)
	var bad := 0
	var same := 0                   # distinct gameplay ticks seen drawn as the record says, each later than the last
	var ticks := {}                 # seed -> the last gameplay tick seen drawn right
	var over_seen := false
	var best_seen := false
	var held_seen := false
	var gk := ""
	while t < 190.0 and not Net.shared.has(SHARED_DONE):
		await _wait(0.1)
		t += 0.1
		if multiplayer.get_peers().is_empty():
			break
		for k in arc.places:
			var pl: Dictionary = arc.places[k]
			var rec: Dictionary = _arec(k)
			if rec.is_empty():
				continue
			var s: Dictionary = arc.state_of(k)
			if str(pl["drawn"]) != JSON.stringify([s, rec.get("line", ""), rec.get("best", []), rec.get("player", 0)]) or int(s["seed"]) < 0:
				continue                  # not drawn yet: judged when it is
			if arc.shown_sig(k) != arc.sig_of(k, s):
				bad += 1
				print("ARCADE guest FAIL: the screen at tick %d is not the record's picture" % int(s["tick"]))
				continue
			var sd := int(s["seed"])
			if not bool(s["over"]):
				if int(s["tick"]) > int(ticks.get(sd, -1)):
					ticks[sd] = int(s["tick"])
					same += 1
				elif int(s["tick"]) < int(ticks.get(sd, -1)):
					bad += 1
					print("ARCADE guest FAIL: the screen went back from tick %d to %d" % [int(ticks[sd]), int(s["tick"])])
			elif int(ticks.get(sd, -1)) >= 5:
				over_seen = true          # a game over counts only after the game was seen running to it
			var best: Array = rec.get("best", [])
			if not best.is_empty():
				best_seen = best_seen or str(pl["best"].text).contains("%s  %d" % [str(best[0][0]), int(best[0][1])])
		for k in gtr.places:
			gk = k
			var holder := int(_grec(k).get("holder", 0))
			if holder != 0:
				var hp: Node3D = main.players.get_node_or_null(str(holder))
				if hp != null:
					held_seen = true
					if (gtr.places[k]["body"] as Node3D).global_position.distance_to(hp.global_position) > 1.5:
						bad += 1
						print("ARCADE guest FAIL: the guitar is not with its holder")
	await _wait(1.0)
	var notes := int(_grec(gk).get("notes", -1))
	var heard := int(gtr.heard_count.get(gk, 0))
	var sounded: bool = gtr.played_ok(gk, 5)
	var ok := bad == 0 and same >= 10 and over_seen and best_seen and held_seen and notes == 5 and heard == notes and sounded
	print("ARCADE guest: %s (gameplay ticks drawn as the record says %d, %d not; game over seen after its game %s, high score seen %s; the guitar held seen %s, notes %d heard %d, really played %s: %s)" % [
		"PASS" if ok else "FAIL", same, bad, over_seen, best_seen, held_seen, notes, heard, sounded, gtr.played.get(gk, [])])
	get_tree().quit(0 if ok else 1)
