extends Node
## Check: a person can go after a person (docs/people.md Job 2; core/npc.gd go_after_body, _quarry,
## _provoked_by_person; core/combat.gd shoot's "blame"; mods/base/scripts/people.gd "by_who").
##     -- --host --brawl [--port=N]
## On a floor of its own high over the map: one person is sent after another (go_after_body) and
## must reach them and strike them, by a person's blow (by 0, by_who their number); the struck
## one, a fighter, fights back (after the one who hit them, and strikes); a bystander 5 m off
## watches. Called off, neither stays after anyone and both walk on. A second, one who runs, is
## struck and runs. A third is killed by a blow: the cast has "killed" with by_who and no by, and
## its line reads "Killed by <the one who did it>.". No player's heat moved through any of it.
##     -- --host --brawl=guest   with   -- --join=127.0.0.1 --brawl=guest   beside it
## The same, with a guest standing near the first fight: it must see the guard go up and the
## blows thrown (BRAWL guest: PASS). Made fault --brawl-break=peer (the quarry looked up among the
## players only, as before Job 2): BRAWL: FAIL. Item 470: one fighting a person, hit by a player's
## fist, goes after the player and lands no nameless blow on the person; made fault --brawl-break=keep
## (a player's blow left foe_body set): BRAWL: FAIL. Ends with BRAWL: PASS or FAIL (BRAWL_GUEST: on =guest).

const Figure := preload("res://core/figure.gd")
const People := preload("res://core/people.gd")
const FLOOR := 320.0
const KIND := "base:pedestrian"

var main: Node
var me: Node3D
var failed := 0
var tag := "BRAWL"


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		tag = "BRAWL_GUEST"
		if not multiplayer.is_server():
			await _guest()
			return
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var guest: Node3D = null
	if mode == "guest":
		var waited := 0.0
		while guest == null and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
			for p in main.players.get_children():
				if p != me and p.get("peer_id") != null and int(p.peer_id) != 1:
					guest = p
		_say(guest != null, "a guest joined (%.0f s)" % waited)
		if guest == null:
			_end()
			return
		await _wait(3.0)
	_stage()
	me.global_position = _on(Vector3(80, 0, 80), 1.0)        # (the host's own body well out of the way)
	await _wait(0.5)
	var people: Node = Hooks.get_node_or_null("base_people")
	var police: Node = Hooks.get_node_or_null("base_police")
	var hurts: Array = []
	var kills: Array = []
	var called: Array = []
	Hooks.on("npc_hurt", func(i): hurts.append(i))
	Hooks.on("npc_killed", func(i): kills.append(i))
	Hooks.on("crowd_called", func(i): called.append(i))

	# 1. one sent after another, who fights back; a bystander watches
	var a: Node3D = await _someone(Vector3(0, 0, 0), {"pick": 70001, "fighter": true, "nerve": 0.9, "temper": 0.9})
	var b: Node3D = await _someone(Vector3(0, 0, -8), {"pick": 70002, "fighter": true, "nerve": 0.9, "temper": 0.9})
	var c: Node3D = await _someone(Vector3(6, 0, -6), {"pick": 70003, "fighter": false, "nerve": 0.7, "temper": 0.5})
	if guest != null:
		guest.teleport.rpc_id(int(guest.peer_id), _on(Vector3(-6, 0, -4), 1.0))
		await _wait(3.0)
	a.go_after_body(b, 30.0)
	var t := 0.0
	while t < 12.0 and not (a.strikes > 0 and b.strikes > 0):
		await _wait(0.2)
		t += 0.2
	var by_a := hurts.filter(func(i): return i.get("entity") == b and int(i.get("by", -1)) == 0 and int(i.get("by_who", 0)) == a.person)
	_say(a.strikes > 0 and not by_a.is_empty(), "sent after another 8 m off, they reach them and strike: %d blows, %d landed as a person's (by 0, by_who %d) in %.1f s" % [a.strikes, by_a.size(), a.person, t])
	_say(b.foe_body == a and b.foe == 0 and b.strikes > 0, "the struck one, a fighter, fights back: after %s, %d blows" % [str(b.foe_body.name) if b.foe_body != null else "nobody", b.strikes])
	_say(c.reaction == "watched" or c.watching > 0.0, "a bystander 6 m off watched (%s)" % (c.reaction if c.reaction != "" else "nothing"))
	if guest != null:
		await _wait(4.0)                      # (the guest's eyes on a few more blows)
	a.calm()
	b.calm()
	await _wait(0.5)
	_say(a.angry <= 0.0 and b.angry <= 0.0 and a.foe_body == null and b.foe_body == null, "called off, neither is after anyone (anger %.1f / %.1f)" % [a.angry, b.angry])
	t = 0.0
	while t < 6.0 and (a.knocked > 0.0 or b.knocked > 0.0):
		await _wait(0.25)
		t += 0.25
	var was_a: float = a.walked
	var was_b: float = b.walked
	a.path = [a.global_position + Vector3(-12, 0, 0)]
	b.path = [b.global_position + Vector3(12, 0, 0)]
	a.path_i = 0
	b.path_i = 0
	await _wait(5.0)
	_say(a.walked - was_a > 2.0 and b.walked - was_b > 2.0, "neither is stuck after it: they walked on %.1f m and %.1f m" % [a.walked - was_a, b.walked - was_b])
	_clear([a, b, c])

	# 2. one who runs, struck, runs
	var a2: Node3D = await _someone(Vector3(-30, 0, 0), {"pick": 70004, "fighter": true, "nerve": 0.9, "temper": 0.9})
	var d: Node3D = await _someone(Vector3(-30, 0, -3), {"pick": 70005, "fighter": false, "nerve": 0.1, "temper": 0.2})
	a2.go_after_body(d, 15.0)
	t = 0.0
	while t < 8.0 and d.scared <= 0.0:
		await _wait(0.2)
		t += 0.2
	_say(d.scared > 0.0 and d.reaction == "fled" and d.angry <= 0.0, "one who is no fighter, struck, runs (%s, %.1f s of it)" % [d.reaction if d.reaction != "" else "nothing", d.scared])
	_clear([a2, d])

	# 3. a death by a person's blow, in the cast by their name
	var a3: Node3D = await _someone(Vector3(30, 0, 0), {"pick": 70006, "fighter": true, "nerve": 0.9, "temper": 0.9})
	var e: Node3D = await _someone(Vector3(30, 0, -3), {"pick": 70007, "fighter": false, "nerve": 0.9, "temper": 0.5})
	e.health = 1.0
	a3.go_after_body(e, 15.0)
	t = 0.0
	while t < 8.0 and not e.dead:
		await _wait(0.2)
		t += 0.2
	var k := kills.filter(func(i): return i.get("entity") == e)
	_say(e.dead and not k.is_empty() and int(k[0].get("by", -1)) == 0 and int(k[0].get("by_who", 0)) == a3.person, "killed by a person's blow: npc_killed by %s, by_who %s (%d wanted)" % [str(k[0].get("by")) if not k.is_empty() else "-", str(k[0].get("by_who")) if not k.is_empty() else "-", a3.person])
	var line := ""
	var deed: Dictionary = {}
	if people != null and people.cast.has(e.person):
		for dd in people.cast[e.person]["deeds"]:
			if dd["what"] == "killed":
				deed = dd
		if not deed.is_empty():
			line = people.line_for(deed, 1)
	var want := "Killed by %s." % (people.name_of(a3.person) if people != null else "?")
	_say(not deed.is_empty() and int(deed["by"]) == 0 and int(deed.get("by_who", 0)) == a3.person and line == want and want != "Killed by .", "the cast: \"%s\" (by %s, by_who %s; \"%s\" wanted)" % [line, str(deed.get("by", "-")), str(deed.get("by_who", "-")), want])
	await _wait(0.5)
	_say(a3.foe_body == null and a3.angry <= 0.0, "with their quarry dead, the one who did it is after nobody (anger %.1f)" % a3.angry)
	_clear([a3, e])

	# 4. the drunk who picks fights (manners.json "picks_fights"): one of its share goes for the
	# nearest person, bare hands; people near stop to watch. One not of its share never does.
	var share := float(People.manners.get("drunk", {}).get("picks_fights", {}).get("share", 0.0))
	var picker := 0
	var sober := 0
	for n in range(80001, 90000):
		var in_share: bool = Figure.number_for(n, "picks_fights") % 1000 < int(share * 1000.0)
		if in_share and picker == 0:
			picker = n
		elif not in_share and sober == 0:
			sober = n
		if picker != 0 and sober != 0:
			break
	var drunk: Node3D = await _someone(Vector3(0, 0, 40), {"pick": picker, "manner": "drunk"})
	var near: Node3D = await _someone(Vector3(0, 0, 37), {"pick": 70008, "fighter": false, "nerve": 0.9, "temper": 0.5})
	var watcher: Node3D = await _someone(Vector3(6, 0, 36), {"pick": 70009, "fighter": false, "nerve": 0.7, "temper": 0.5})
	var not_one: Node3D = await _someone(Vector3(-40, 0, 40), {"pick": sober, "manner": "drunk"})
	_say(picker != 0 and not drunk._picks.is_empty() and not_one._picks.is_empty(), "the drunk's share (%.2f) by their own number: %d picks fights, %d does not" % [share, picker, sober])
	drunk._pick_t = 0.5
	t = 0.0
	while t < 8.0 and drunk.strikes == 0:
		await _wait(0.2)
		t += 0.2
	var by_drunk := hurts.filter(func(i): return i.get("entity") == near and int(i.get("by_who", 0)) == drunk.person)
	_say(drunk.picked > 0 and drunk.strikes > 0 and not by_drunk.is_empty(), "the drunk went for the person 3 m off and struck them, bare hands (%d picked, %d blows, %.1f s)" % [drunk.picked, drunk.strikes, t])
	_say(watcher.reaction == "watched" or watcher.watching > 0.0, "and a person near stopped to watch (%s)" % (watcher.reaction if watcher.reaction != "" else "nothing"))
	_say(not_one.picked == 0, "the drunk not of the share picked no fight (%d)" % not_one.picked)
	_clear([drunk, near, watcher, not_one])

	# 5. one fighting a person, hit by a player (item 470): the player is the one now. They go after the
	# player, not the person, and no blow of theirs lands on the person nameless (by 0, by_who 0).
	var hitter: Node3D = guest if guest != null else me
	var hit_by: int = int(hitter.peer_id) if hitter.get("peer_id") != null else 1
	var near_hitter := Vector3(hitter.global_position.x, 0, hitter.global_position.z)      # (near the one who hits: a player out of sight is given up)
	var f: Node3D = await _someone(near_hitter + Vector3(0, 0, -6), {"pick": 70010, "fighter": true, "nerve": 0.9, "temper": 0.9})
	var g: Node3D = await _someone(near_hitter + Vector3(0, 0, -9), {"pick": 70011, "fighter": false, "nerve": 0.9, "temper": 0.5})     # (no fighter: a blow back from them would set the fighter on them again, rightly, and hide the fault)
	g.flees = false      # (they stand and take it, so the blows go on landing on them while the fault holds)
	f.go_after_body(g, 30.0)
	t = 0.0
	while t < 8.0 and f.strikes == 0:
		await _wait(0.2)
		t += 0.2
	f._provoked(hit_by, {"weapon": main.combat.bare})     # (as a player's fist; not hurt(): no crime in a player's name for the heat verdict below)
	var since := hurts.size()
	await _wait(0.1)
	var after: Node3D = f._quarry(get_tree().current_scene)
	_say(f.strikes > 0 and f.foe == hit_by and f.foe_body == null and after == hitter, "one fighting a person (%d blows), hit by player %d, goes after the player: foe %d, after %s" % [f.strikes, hit_by, f.foe, str(after.name) if after != null else "nobody"])
	var struck_before: int = f.strikes
	await _wait(6.0)
	var nameless := hurts.slice(since).filter(func(i): return i.get("entity") == g and int(i.get("by", -1)) == 0 and int(i.get("by_who", 0)) == 0)
	var on_g := hurts.slice(since).filter(func(i): return i.get("entity") == g)
	_say(nameless.is_empty(), "and lands no blow on the person after it with no name on it (%d blows thrown in 6 s; %d on the person, %d of them nameless: %s)" % [f.strikes - struck_before, on_g.size(), nameless.size(), str(on_g.map(func(i): return [i.get("by"), i.get("by_who")]))])
	_clear([f, g])

	var heat := 0.0
	if police != null:
		for peer in police.heat:
			heat += float(police.heat[peer])
	_say(heat == 0.0 and called.is_empty(), "no player's heat moved (%.1f) and nobody called the police about a player (%d calls)" % [heat, called.size()])
	if guest != null:
		await _wait(6.0)                       # (the guest's verdict is in its own log; the sweep reads it)
	_end()


func _end() -> void:
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


## The guest's half: its own floor where the host's is; every person it is sent, watched for the
## guard going up and the blows thrown (both shared by the host).
func _guest() -> void:
	var waited := 0.0
	while (main.local_player() == null or not main.in_game) and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	me = main.local_player()
	if me == null:
		get_tree().quit()
		return
	_stage()
	var guard_seen := false
	var top := 0
	var t := 0.0
	while t < 60.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		for p in get_tree().get_nodes_in_group("npcs"):
			if p.global_position.y > FLOOR - 5.0:
				guard_seen = guard_seen or bool(p.guard)
				top = maxi(top, int(p.strikes))
		if guard_seen and top >= 3:
			break
	var ok := guard_seen and top >= 3
	print("BRAWL guest %s: the guard seen up %s, the most blows seen thrown by one %d (3 wanted)" % ["ok" if ok else "FAIL", guard_seen, top])
	print("BRAWL guest: %s" % ("PASS" if ok else "FAIL"))
	await _wait(20.0)
	get_tree().quit()


func _stage() -> StaticBody3D:
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 300)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = Vector3(0, FLOOR - 0.5, 0)
	return stage


func _someone(at: Vector3, more: Dictionary) -> Node3D:
	var where := _on(at, 0.95)
	var data := {"id": KIND, "xform": Transform3D(Basis(), where), "path": [where], "transient": true}      # (a path of one point: they stand there)
	data.merge(more, true)
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.15)
	if who.health > 1.0:
		who.health = 1000.0
	return who


func _clear(list: Array) -> void:
	for p in list:
		if is_instance_valid(p):
			p.queue_free()
	await _wait(0.2)


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(v.x, FLOOR + up, v.z)


func _say(ok: bool, what: String) -> void:
	print("BRAWL %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
