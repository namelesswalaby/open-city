extends Node
## Development tool: people who are somebody (core/people.gd, mods/base/scripts/people.gd,
## core/person_card.gd).
##     -- --host --folk
## WHO THEY ARE. Everybody is worked out from a number: the census is the same however
## often it is taken; a block's people are in households that share a name; jobs come out
## in the shares the data gives, each done at a block of the right kind; by the clock a
## person is at their day's place in their hours and at home out of them.
## THE CAST, on a floor high over the map. What is done to somebody is written down with
## who did it and who was there to see it. A card gives their name and what they do, and
## only the deeds the player asking was there for, never their character. The card is on
## the screen only while the control is held, beside the crosshair, clear of the rest.
## THE STREETS. The pavements fill with residents of those streets, nobody twice. Three
## are wronged (one hit, one who loses a hand, one who loses a leg) and one is killed; the
## player goes away until they are all gone, and comes back. The first two are on their
## own street again, the second still without the hand; the one who lost a leg is not; and
## the first knows the player again and runs or comes on, while somebody untouched does
## neither. The dead one's place stays empty while a player is near and while the killer
## is wanted, then a stranger has it. The cast is kept to its size, and comes back whole
## from being written out as text (for the day the game has saves).
## Ends with FOLK: PASS or FAIL.

const People := preload("res://core/people.gd")
const Reactions := preload("res://core/reactions.gd")
const EXPECTED := 18             # lines of verdict: fewer means a part did not run
const KIND := "base:pedestrian"
const UP := 300.0                # the floor's height over the ground: out of sight of every street

var main: Node
var people: Node
var me: Node3D
var failed := 0
var said := 0
var stage_at := Vector3.ZERO


func run(m: Node) -> void:
	main = m
	_watchdog()
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if me.cam == null:
		me.make_view()             # (headless: no view, no camera, and the card looks along the camera; Iteration 451's run stopped at _look_at on it)
	people =Hooks.get_node_or_null("base_people")
	if people == null:
		print("FOLK FAIL: the people script is not running")
		print("FOLK: FAIL (1)")
		get_tree().quit()
		return
	await _wait(1.0)
	for n in get_tree().get_nodes_in_group("npcs"):
		n.queue_free()
	await _wait(0.3)
	people._census()

	_who_they_are()
	await _the_cast()
	await _the_streets()
	_kept_and_saved()

	if said != EXPECTED:
		print("FOLK FAIL: %d verdicts, %d expected: a part did not run" % [said, EXPECTED])
		failed += 1
	finished = true
	print("FOLK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


# --- who they are -------------------------------------------------------------------------

func _who_they_are() -> void:
	var all: Array = People.everyone()
	var homes: Array = People.home_cells()
	var by_sum := 0
	for cell in homes:
		by_sum += People.residents_of(cell)
	var round_trip := true
	var unique := {}
	for who in all:
		var p: Dictionary = People.parts(who)
		round_trip = round_trip and not p.is_empty() and People.number(p["cell"], p["slot"], p["gen"]) == who
		unique[who] = true
	_say(all.size() > 500 and all.size() == by_sum and round_trip and unique.size() == all.size(),
		"the census: %d people in %d blocks, each with a number of their own that says where they live (taken in %.0f ms when the game began)" % [all.size(), homes.size(), float(people.stats["census_ms"])])

	# The same however often it is worked out (and so the same on another machine: the
	# two-copy test compares the fingerprint a guest gets with the host's).
	var before: Array = all.map(func(w): return People.describe(w).duplicate(true))
	var print_before: int = People.fingerprint()
	People.learn_map(main.city.cells)
	var same := true
	for i in all.size():
		same = same and People.describe(all[i]) == before[i]
	_say(same and People.fingerprint() == print_before, "worked out again from nothing, every one of them is the same person (fingerprint %d)" % print_before)

	# Households, names.
	var households_ok := true
	var biggest := 0
	var smallest := 99
	var clashes := 0
	for cell in homes:
		var names := {}
		var houses := {}
		for slot in People.residents_of(cell):
			var d: Dictionary = People.describe(People.number(cell, slot))
			if names.has(d["name"]):
				clashes += 1
			names[d["name"]] = true
			if not houses.has(d["household"]):
				houses[d["household"]] = {"last": d["last"], "n": 0}
			households_ok = households_ok and houses[d["household"]]["last"] == d["last"]
			houses[d["household"]]["n"] += 1
		var keys: Array = houses.keys()
		for h in keys:
			biggest = maxi(biggest, int(houses[h]["n"]))
			if h != keys.max():              # (the last address in a block takes whoever is left)
				smallest = mini(smallest, int(houses[h]["n"]))
	_say(households_ok and biggest <= int(People.household[1]) and smallest >= int(People.household[0]) and clashes < all.size() * 0.02,
		"people live in households of %d to %d who share a name; %d of %d have a namesake in their own block" % [smallest, biggest, clashes, all.size()])

	# Jobs: in the shares the data gives, at a block of the right kind.
	var counts := {}
	var wrong_place := 0
	var far := 0
	var at_home_3 := 0
	var away_13 := 0
	var hours_ok := true
	var total_share := 0
	var near_only := 0               # jobs marked "only_near" (P35): judged apart, held only near their blocks
	var far_near_only := 0           # of those, held more than People.reach blocks from home
	var placeless := 0               # jobs with no block of their kinds on the map (item 272): given to nobody, so judged apart
	for j in People.jobs:
		if not People.on_map(j.get("at", [])):
			placeless += 1
		elif bool(j.get("only_near", false)):
			near_only += 1
		else:
			total_share += int(j.get("share", 1))
	var kinds_of := {}
	for j in People.jobs:
		kinds_of[str(j["name"])] = j.get("at", [])
	for who in all:
		var d: Dictionary = People.describe(who)
		counts[d["job"]] = int(counts.get(d["job"], 0)) + 1
		for j in People.jobs:
			if str(j["name"]) == d["job"] and bool(j.get("only_near", false)) and maxi(absi(d["work"].x - d["home"].x), absi(d["work"].y - d["home"].y)) > People.reach:
				far_near_only += 1
		if d["work"] != d["home"] and not kinds_of.get(d["job"], []).has(d["work_kind"]):
			wrong_place += 1
		if maxi(absi(d["work"].x - d["home"].x), absi(d["work"].y - d["home"].y)) > People.reach:
			far += 1
		if People.place(who, 3.0) == d["home"]:
			at_home_3 += 1
		if People.place(who, 13.0) != d["home"]:
			away_13 += 1
		var mid: float = fposmod(float(d["hours"][0]) + fposmod(float(d["hours"][1]) - float(d["hours"][0]), 24.0) * 0.5, 24.0)
		var off: float = fposmod(mid + 12.0, 24.0)
		if d["work"] != d["home"]:
			# (Twelve hours later: at home, or at their evening's place in its hours; Iteration 266, T4.)
			# (Or by it, late on, in a manner such as the drunk's; Iteration 266, T6.)
			var off_at: Variant = d["evening_at"] if d["evening_at"] != null and (People.in_hours(d["evening_hours"], off) or People.manner(who, off) != "") else d["home"]
			hours_ok = hours_ok and People.place(who, mid) == d["work"] and People.place(who, off) == off_at
	var worst := 0.0
	var worst_job := ""
	var held_plain := 0
	var placeless_held := 0
	for j in People.jobs:
		if not People.on_map(j.get("at", [])):
			if counts.has(str(j["name"])):
				placeless_held += 1
			continue
		if bool(j.get("only_near", false)):
			continue
		if counts.has(str(j["name"])):
			held_plain += 1
		var expect: float = all.size() * float(j.get("share", 1)) / total_share
		if expect >= 40.0:
			var out_by: float = absf(int(counts.get(str(j["name"]), 0)) - expect) / expect
			if out_by > worst:
				worst = out_by
				worst_job = str(j["name"])
	_say(held_plain == People.jobs.size() - near_only - placeless and worst < 0.35 and wrong_place == 0 and far_near_only == 0 and placeless_held == 0,
		"all %d jobs are held, in the shares the data gives (the one farthest out, %s, by %.0f%%), and nobody's day is spent at the wrong kind of block (%d); %d of %d have to go more than %d blocks from home; %d jobs only near their blocks, %d held far from one; %d with no block on the map, held by %d" % [People.jobs.size() - near_only - placeless, worst_job, worst * 100.0, wrong_place, far, all.size(), People.reach, near_only, far_near_only, placeless, placeless_held])
	_say(hours_ok and at_home_3 > all.size() * 0.9 and away_13 > all.size() * 0.5 and People.in_hours([21, 6], 23.0) and People.in_hours([21, 6], 3.0) and not People.in_hours([21, 6], 12.0) and not People.in_hours([8, 8], 8.0),
		"by the clock: in the middle of their hours everyone with a place to be is there, and twelve hours later at home; at 03:00 %d of %d are at home, at 13:00 %d are out; a night shift runs past midnight" % [at_home_3, all.size(), away_13])


# --- the cast, on a floor of its own --------------------------------------------------------

func _the_cast() -> void:
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(260, 1, 260)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage_at = Vector3(0, UP, 0)
	stage.global_position = stage_at + Vector3(0, -0.5, 0)
	await _wait(0.3)
	_put_me(stage_at + Vector3(0, 0.05, 0))
	await _wait(0.5)
	var homes: Array = People.home_cells()
	var a: int = People.number(homes[0], 0)
	var b: int = People.number(homes[2], 0)     # (not homes[0]'s slot 1: family steps into a fight for their own, core/npc.gd _friends_join)
	var c: int = People.number(homes[1], 0)
	var d: int = People.number(homes[1], 1)
	# Three within sight (ten metres ahead, to the left and right of the middle), one out of it.
	var near: Node3D = _person(a, stage_at + Vector3(0, 0.95, -10))
	var second: Node3D = _person(b, stage_at + Vector3(-5, 0.95, -10))
	var third: Node3D = _person(c, stage_at + Vector3(5, 0.95, -10))
	var unseen: Node3D = _person(d, stage_at + Vector3(0, 0.95, -90))
	await _wait(0.6)
	for body in [near, third]:          # (held where they stand: the card is tried on them. The other two are left free to run.)
		body.freeze = true

	# Deeds: who did it, and who was there.
	# (The frights first: somebody five metres from a blow may step in, and one who is angry is not frightened.)
	second.back_off(second.global_position + Vector3(1, 0, 0), 5.0)
	unseen.back_off(unseen.global_position + Vector3(1, 0, 0), 5.0)
	await _wait(0.1)
	near.hurt(5.0, 1, {"weapon": "base:fists"})
	await _wait(0.3)
	var r_near: Dictionary = people.cast.get(a, {})
	var r_second: Dictionary = people.cast.get(b, {})
	var r_unseen: Dictionary = people.cast.get(d, {})
	var hurt_deed: Dictionary = _deed(r_near, "hurt")
	_say(not hurt_deed.is_empty() and int(hurt_deed["by"]) == 1 and hurt_deed["seen"] == [1] and float(r_near["grudge"].get(1, 0.0)) >= 1.0
			and _deed(r_second, "ran").get("seen") == [1] and r_second["grudge"].is_empty()
			and not _deed(r_unseen, "ran").is_empty() and _deed(r_unseen, "ran")["seen"] == [] and not people.cast.has(c),
		"what is done to somebody is written down: a blow (by the player, seen by the player, held against them: %s), a fright ten metres off (seen, nothing held), a fright ninety metres off (written, seen by nobody: %s); somebody nothing happened to is not remembered" % [r_near.get("grudge"), _deed(r_unseen, "ran").get("seen")])

	# The card: name, job, and only what that player was there for.
	var known: Dictionary = People.describe(a)
	var card_near: Dictionary = people.card_for(near, 1)
	var card_other: Dictionary = people.card_for(near, 2)
	var card_unseen: Dictionary = people.card_for(unseen, 1)
	var card_third: Dictionary = people.card_for(third, 1)
	var all_text: String = " ".join([card_near, card_other, card_unseen, card_third, people.card_for(second, 1)].map(func(k): return "%s %s" % [k["job"], " ".join(k["lines"])])).to_lower()
	var character := ["nerve", "temper", "bold", "timid", "fighter", "coward", "brave"].filter(func(w): return all_text.contains(w))
	_say(card_near["name"] == known["name"] and card_near["job"] == known["job"] and card_near["lines"] == ["Hurt by you."]
			and card_other["name"] == known["name"] and card_other["lines"].is_empty()
			and card_unseen["lines"].is_empty() and card_third["lines"].is_empty() and card_third["name"] == People.describe(c)["name"]
			and people.card_for(second, 1)["lines"] == ["Ran from danger."] and character.is_empty(),
		"a card gives the name and what they do (%s, %s) and only what the player asking was there for (%s; another player: %s; the fright nobody saw: %s); nothing of their character is on any card (%s)" % [card_near["name"], card_near["job"], card_near["lines"], card_other["lines"], card_unseen["lines"], character])

	# On the screen: only while held, beside the crosshair, clear of everything else.
	var view: Control = main.person_card
	_look_at(near)
	await _wait(0.4)
	var up_unheld: bool = view._panel.visible
	view.hold = true
	await _wait(0.7)
	var held_target: Node3D = view.target
	var held_card: Dictionary = view.card.duplicate(true)
	# (A picture of it, for a person to judge: .test/folk/card.png)
	if DisplayServer.get_name() != "headless":        # (headless draws nothing, and has no picture to save)
		await RenderingServer.frame_post_draw
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/folk"))
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://.test/folk/card.png"))
	var up_held: bool = view._panel.visible
	var rect: Rect2 = view._panel.get_global_rect()
	var screen: Rect2 = main.hud.get_global_rect()
	var over: Array = []
	for part in [main.status_panel, main.toast_panel, main.hints, main.flight_view._panel, main.vitals_panel, main.weapons_panel, main.map_view.mini, main.help]:
		if part.is_visible_in_tree() and rect.intersects(part.get_global_rect()):
			over.append(str(part.name))
	me.pitch = 1.2                          # at the sky: nobody there
	me.pivot.rotation.x = me.pitch
	await _wait(0.5)
	var up_at_sky: bool = view._panel.visible
	_look_at(third)
	await _wait(0.7)
	var third_name: String = str(view.card.get("name", ""))
	view.hold = false
	await _wait(0.2)
	var up_after: bool = view._panel.visible
	_say(not up_unheld and up_held and is_same(held_target, near) and held_card.get("name") == known["name"] and held_card.get("lines") == ["Hurt by you."]
			and screen.encloses(rect) and over.is_empty() and not up_at_sky and third_name == People.describe(c)["name"] and not up_after,
		"the card is on the screen only while the control is held (before: %s, held: %s, at the sky: %s, let go: %s); it shows the one looked at (%s, then %s), on the screen at %s and over nothing else (%s)" % [up_unheld, up_held, up_at_sky, up_after, held_card.get("name"), third_name, rect, over])

	# The control itself: a key and a pad's button, and the button is no longer also "run".
	var keys: Array = InputMap.action_get_events("who").filter(func(e): return e is InputEventKey) if InputMap.has_action("who") else []
	var buttons: Array = InputMap.action_get_events("who").filter(func(e): return e is InputEventJoypadButton) if InputMap.has_action("who") else []
	var shared: Array = []
	for action in ["sprint", "jump", "crouch", "use", "view", "weapon_next", "weapon_prev", "menu", "weld", "undo", "remove", "map", "pause"]:
		for e in InputMap.action_get_events(action):
			for mine in buttons + keys:
				if e.is_match(mine):
					shared.append(action)
	_say(keys.size() == 1 and buttons.size() == 1 and shared.is_empty(),
		"the control has a key and a pad's button of its own (%s, button %s), which nothing else on foot uses (%s)" % [keys.map(func(e): return OS.get_keycode_string(e.physical_keycode if e.keycode == 0 else e.keycode)), buttons.map(func(e): return e.button_index), shared])

	for body in [near, second, third, unseen]:
		body.queue_free()
	people.cast.clear()
	people.out.clear()
	await _wait(0.3)


# --- the streets ----------------------------------------------------------------------------

func _the_streets() -> void:
	Rules.set_value("base:time_of_day", 3.0)        # the small hours: nearly everybody is at home
	Rules.set_value("base:town_hours", false)      # (who is drawn at 03:00, not how many: the people's day would want 1 of the 14 below; Iteration 266, T2, R9)
	# The nearest block people live in that is built round here.
	var here: Vector2i = main.city.cell_of(main.ground(Vector3(me.global_position.x, 0, me.global_position.z)))
	var homes: Array = People.home_cells().duplicate()
	homes.sort_custom(func(x: Vector2i, y: Vector2i): return (x - here).length_squared() < (y - here).length_squared())
	var cell: Vector2i = homes[0]
	var middle: Vector3 = main.ground(main.city.origin(cell)) + Vector3.UP * 1.0
	var above: Vector3 = Vector3(middle.x, middle.y + UP, middle.z)
	var floor2 := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(60, 1, 60)
	shape.shape = box
	floor2.add_child(shape)
	main.add_child(floor2)
	floor2.global_position = above + Vector3(0, -0.5, 0)
	_put_me(middle)
	await _wait(2.0)
	Rules.set_value("base:pedestrians", 14)
	# Only the pavement's own walkers are counted, not everybody in the group "npcs": a block's
	# standing people are in it too (the police station's yard guard at (0, 1), item 303, made
	# 13 of 12 here and turned this red; item 378).
	var amb: Node = Hooks.get_node("base_ambient")
	var on_pavement := func() -> Array:
		var out: Array = []
		for w in amb.walkers:
			if is_instance_valid(w["node"]) and not out.has(w["node"]):
				out.append(w["node"])
		return out
	var filled: float = await _until(func(): return on_pavement.call().size() >= 12, 25.0)
	await _wait(1.0)
	var walkers: Array = on_pavement.call()
	var residents := 0
	var numbers := {}
	var belong := 0
	var strays: Array = []
	var at_home := 0
	for w in amb.walkers:
		var body: Node3D = w["node"]
		if not is_instance_valid(body):
			continue
		numbers[body.person] = int(numbers.get(body.person, 0)) + 1
		var d: Dictionary = People.describe(body.person)
		if not d["resident"]:
			continue
		residents += 1
		var put: Vector2i = main.city.cell_of(w["from"])
		var reach_home: int = maxi(absi(d["home"].x - put.x), absi(d["home"].y - put.y))
		var reach_work: int = maxi(absi(d["work"].x - put.x), absi(d["work"].y - put.y))
		# (Or by their evening's place: a drinker is about the streets by the pub at 03:00,
		# People.place; at Iteration 471 one walker in 13 belonged to neither home nor work. item 206.)
		var reach_eve: int = 999
		if d["evening_at"] != null:
			reach_eve = maxi(absi(d["evening_at"].x - put.x), absi(d["evening_at"].y - put.y))
		if mini(mini(reach_home, reach_work), reach_eve) <= 1:
			belong += 1
		else:
			strays.append("%s (%s) put at %s: home %s, work %s, evening %s %s, at 03:00 %s" % [d["name"], d["job"], put, d["home"], d["work"], d["evening"], d["evening_at"], People.place(body.person, 3.0)])
		if d["home"] == put:
			at_home += 1
	_say(filled < 25.0 and residents >= walkers.size() * 0.9 and numbers.size() == walkers.size() and belong == residents,
		"the pavements round %s filled in %.0f s with %d people: %d are residents, nobody is there twice, %d of them belong to the block they were put on or the next (%d on their own home block at 03:00)%s" % [cell, filled, walkers.size(), residents, belong, at_home, "" if strays.is_empty() else "; not: " + ", ".join(strays)])

	# Four of them, and one left alone.
	# (The two who are to come back are ones whose own street, at this hour, has pavement a
	# returner can be put on from where the player will stand: the first run of this picked
	# somebody from a block 150 m off, who was back on a street the player was not near.)
	# (The police are on for this: the heat that keeps the dead one's place empty is the real thing. They are
	# turned on before anybody is picked, not after: people reach home and go in at any moment, and one picked
	# and gone 0.2 s later stopped the check here with a script error, 2026-12-22.)
	Rules.set_value("base:police", 1)
	await _wait(0.2)
	var mine: Array = walkers.filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion() and not n.dead and People.describe(n.person)["resident"])
	var reachable: Array = mine.filter(func(n): return _street_in_reach(People.place(n.person, 3.0), middle))
	mine = reachable + mine.filter(func(n): return not reachable.has(n))
	if mine.size() < 5 or reachable.size() < 2:
		for i in 4:
			_say(false, "too few residents on the street to go on (%d)" % mine.size())
		return
	var hit: Node3D = mine[0]
	var handless: Node3D = mine[1]
	var legless: Node3D = mine[2]
	var killed: Node3D = mine[3]
	# (The one left alone is the farthest from the four, and of none of their households: at
	# Iteration 471 it was mine[4], the hit one's housemate, near enough to be frightened or to
	# join in for their own (core/npc.gd _friends_join), and so remembered; item 206.)
	var alone: Node3D = mine[4]
	var alone_far := -1.0
	for n: Node3D in mine.slice(4):
		var kin := false
		var nd: Dictionary = People.describe(n.person)
		var gap := INF
		for f: Node3D in [hit, handless, legless, killed]:
			var fd: Dictionary = People.describe(f.person)
			kin = kin or (fd["household"] == nd["household"] and fd["home"] == nd["home"])
			gap = minf(gap, n.global_position.distance_to(f.global_position))
		if not kin and gap > alone_far:
			alone = n
			alone_far = gap
	var who_hit: int = hit.person
	var who_handless: int = handless.person
	var who_legless: int = legless.person
	var who_killed: int = killed.person
	var who_alone: int = alone.person
	var colours_before: Dictionary = main._person_colours(hit)
	hit.hurt(5.0, 1, {"weapon": "base:fists"})
	handless.hurt(80.0, 1, {"at": handless.figure.parts["forearm_l"].global_position})
	# (75, not 120: the thigh severs at 50 (figures/person.json), and 120 left them 16 of 100, so the
	# knock of the fall or a bump after it could kill them: one run in two at Iteration 451.)
	legless.hurt(75.0, 1, {"at": legless.figure.parts["thigh_r"].global_position})
	killed.hurt(1000.0, 1, {})
	await _wait(1.0)
	var lost_hand: String = str(handless.lost)
	var lost_leg: String = str(legless.lost)
	var place_key: int = people._key_of(who_killed)
	_say(people.cast.has(who_hit) and lost_hand.contains("forearm_l") and not handless.dead and lost_leg.contains("thigh_r") and legless.legless and not legless.dead
			and killed.dead and bool(people.cast[who_killed]["dead"]) and people.empty.has(place_key) and not people.cast.has(who_alone),
		"four are wronged and remembered: %s is hit, %s loses %s (alive: %s), %s loses %s and cannot stand (alive: %s), %s is killed and their place stands empty (%s); %s, left alone %.0f m off, is not remembered (%s)" % [
			_name(who_hit), _name(who_handless), lost_hand, not handless.dead, _name(who_legless), lost_leg, not legless.dead, _name(who_killed), people.empty.has(place_key), _name(who_alone), alone_far, not people.cast.has(who_alone)])

	# The dead one's place: not taken while a player is near, nor while the killer is wanted.
	var police: Node = Hooks.get_node("base_police")
	await _wait(2.0)
	var heat_near: float = float(police.heat.get(1, 0.0))
	var taken_while_near: bool = not people.empty.has(place_key)

	# Away (to the floor overhead), until every one of them has gone from the street.
	_put_me(above + Vector3(0, 0.05, 0))
	# (The dead one lies there corpse_time, and longer when somebody finds them, once it has been quiet: an officer
	# sent for the player does, in some runs. The wait was 30 s, and the player's heat ran out in it, so the place
	# was rightly taken before "still wanted" was looked at: 4 runs of 6, 2026-12-22. They stay wanted for all of it now.)
	var found: Dictionary = Reactions.event("body_found")
	var most_gone: float = float(killed.corpse_time) + float(found.get("quiet", 10.0)) + float(found.get("keeps_body", 30.0)) + 10.0
	var stay_wanted := func(): police.heat[1] = maxf(float(police.heat.get(1, 0.0)), 1.0)
	var gone: float = await _until(func(): return amb.walkers.is_empty() and people.out.is_empty(), most_gone, stay_wanted)
	if gone >= most_gone:                  # (who would not go, and why: the wait below is only as good as this one)
		for who in people.out:
			var n: Variant = people.out[who]
			if is_instance_valid(n):
				print("FOLK still out after %.0f s: %s, %.0f m from the player, dead %s, knocked %.1f, legless %s, aboard '%s', seat '%s', in the pavement's list %s, in on_foot %s, %s" % [gone, _name(who), n.global_position.distance_to(me.global_position), n.dead, n.knocked, n.legless, n.aboard, n.seat, amb.walkers.any(func(w): return is_same(w["node"], n)), amb.on_foot.has(n), {"downed": n.get("downed"), "holder": n.get("holder"), "helping": n.get("_helping"), "gone_in": n.get("_gone_in"), "freeze": n.freeze}])
		print("FOLK still walking after %.0f s: %d" % [gone, amb.walkers.size()])
	# (How long a street takes to empty is not what is being tried: the heat is put back to
	# two stars' worth here, and dies down from there by the police's own rules.)
	police.heat[1] = maxf(float(police.heat.get(1, 0.0)), 2.0)
	await _wait(2.0)
	var heat_away: float = float(police.heat.get(1, 0.0))
	var taken_while_wanted: bool = heat_away <= 0.0 or not people.empty.has(place_key)
	var cooled: float = await _until(func(): return float(police.heat.get(1, 0.0)) <= 0.0, 150.0)
	var moved_in: float = await _until(func(): return not people.empty.has(place_key), 6.0)
	Rules.set_value("base:police", 0)
	var p_killed: Dictionary = People.parts(who_killed)
	var stranger: int = People.number(p_killed["cell"], p_killed["slot"], int(people.gens.get(place_key, 0)))
	# Who is drawn for that block now: at 03:00, when the dead one was at home, and at an
	# hour when the stranger is. (A run failed here with a stranger who was never drawn: a
	# hospital porter on nights, rightly at work at 03:00.)
	var stranger_home: float = 3.0
	var stranger_hours: Array = People.describe(stranger)["hours"]
	if People.in_hours(stranger_hours, stranger_home):
		stranger_home = fmod(float(stranger_hours[1]) + 1.0, 24.0)
	var drawn_dead := 0
	var drawn_stranger := 0
	for hour in [3.0, stranger_home]:
		Rules.set_value("base:time_of_day", hour)
		for i in 400:
			var got: int = people.who_for(p_killed["cell"])
			drawn_dead += int(got == who_killed)
			if hour == stranger_home:
				drawn_stranger += int(got == stranger)
	Rules.set_value("base:time_of_day", 3.0)
	_say(gone < most_gone and heat_near > 0.0 and heat_away > 0.0 and not taken_while_near and not taken_while_wanted and cooled < 150.0 and moved_in < 6.0 and int(people.gens.get(place_key, 0)) == 1 and stranger != who_killed
			and drawn_dead == 0 and drawn_stranger > 0 and people.haunts[p_killed["cell"]].has(stranger) and not people.haunts[p_killed["cell"]].has(who_killed),
		"the dead stay dead and a stranger moves in: %s's place was not taken with a player near (taken: %s, heat %.1f) nor with the player gone and still wanted (taken: %s, heat %.1f); the heat died down in %.0f s and %.1f s later %s had it; of the people drawn for that block (400 at 03:00, 400 at an hour the stranger is at home) the dead one was %d and the stranger %d" % [
			_name(who_killed), taken_while_near, heat_near, taken_while_wanted, heat_away, cooled, moved_in, _name(stranger), drawn_dead, drawn_stranger])

	# Back again.
	var grudge_kept: bool = float(people.cast.get(who_hit, {}).get("grudge", {}).get(1, 0.0)) >= 1.0
	var due_now: Array = people.due().map(func(pair): return pair[0])
	_put_me(middle)
	var back: float = await _until(func(): return people.out.has(who_hit) and people.out.has(who_handless), 30.0)
	await _wait(1.0)
	var hit_again: Variant = people.out.get(who_hit)
	var handless_again: Variant = people.out.get(who_handless)
	var on_own_street: bool = hit_again != null and main.city.cell_of(hit_again.global_position) == People.place(who_hit, 3.0)
	var same_looks: bool = hit_again != null and not colours_before.is_empty() and main._person_colours(hit_again) == colours_before
	var still_lost: String = str(handless_again.lost) if handless_again != null else "nobody"
	var hand_card: Array = people.card_for(handless_again, 1)["lines"] if handless_again != null else []
	_say(grudge_kept and due_now.has(who_hit) and due_now.has(who_handless) and not due_now.has(who_legless) and back < 30.0 and on_own_street and same_looks
			and still_lost.contains("forearm_l") and hand_card.has("Lost the left hand to you.") and not people.out.has(who_legless) and not people.out.has(who_killed),
		"back after %.0f s away: %s and %s were on their own street again %.0f s after the player was (the same face: %s), the second still without %s and the card says so (%s); the one who lost a leg stayed at home and the dead one stayed dead" % [
			gone, _name(who_hit), _name(who_handless), back, same_looks, still_lost, hand_card])

	# Known again: the wronged one reacts, somebody untouched does not.
	# (One run in seventeen failed, its log lost; then it failed here once the untouched one was picked as the
	# one farthest from the wronged: standing beside somebody 130 m off, the player was
	# more than 150 m from the wronged one, who was taken off the street as anybody that
	# far away is, and there was nobody left to walk up to. The game was right. So: after
	# standing by the untouched one the player goes back to the middle of the block, the
	# wronged one is put back on their street as they would be for anybody, and "knew
	# again" is read from their own record whenever it happened.)
	var knows: Callable = func(): return not _deed(people.cast.get(who_hit, {}), "knew_fought").is_empty() or not _deed(people.cast.get(who_hit, {}), "knew_ran").is_empty()
	var calm: Node3D = null
	var calm_clear := -1.0
	for n in get_tree().get_nodes_in_group("npcs"):
		if people.cast.has(n.person) or n.dead or not People.describe(n.person)["resident"]:
			continue
		var clear := INF
		for wronged_one in [hit_again, handless_again]:
			if wronged_one != null and is_instance_valid(wronged_one):
				clear = minf(clear, n.global_position.distance_to(wronged_one.global_position))
		if clear > calm_clear:
			calm_clear = clear
			calm = n
	var calm_stayed := false
	var calm_found: bool = calm != null
	var calm_name: String = _name(calm.person) if calm_found else "nobody"
	var began_knowing: float = Time.get_ticks_msec() / 1000.0
	if calm_found:            # (read now: once the player goes back to the middle, somebody that far off is taken off the street, and the body then equals null)
		calm.freeze = true
		_put_me(calm.global_position + Vector3(4, 0.1, 0))
		await _wait(3.0)
		calm_stayed = calm.angry <= 0.0 and calm.scared <= 0.0 and not people.cast.has(calm.person)
		calm.freeze = false
	var reacted := INF
	var how := "nothing"
	var back_twice := 0
	if back < 30.0:                    # (not "hit_again != null": somebody taken off the street since is equal to null)
		for attempt in 3:                  # (beside them, wherever they have walked to; a wall or a lamp post can be in the way once)
			if knows.call():
				break
			if not is_instance_valid(hit_again):       # taken off the street while the player was far off: back they come
				back_twice += 1
				_put_me(middle)
				await _until(func(): return people.out.has(who_hit) and is_instance_valid(people.out[who_hit]), 30.0)
				hit_again = people.out.get(who_hit)
				if hit_again == null or not is_instance_valid(hit_again):
					break
			_put_me(hit_again.global_position + Vector3(3.5, 0.1, 0).rotated(Vector3.UP, attempt * 2.1))
			began_knowing = Time.get_ticks_msec() / 1000.0
			await _until(knows, 4.0)
		if knows.call():
			reacted = Time.get_ticks_msec() / 1000.0 - began_knowing
		await _wait(0.3)
		how = "came on" if not _deed(people.cast.get(who_hit, {}), "knew_fought").is_empty() else ("ran" if not _deed(people.cast.get(who_hit, {}), "knew_ran").is_empty() else "nothing")
		if is_instance_valid(hit_again) and how == "came on" and not (hit_again.angry > 0.0 and hit_again.foe == 1):
			how = "came on in the record only"
		if is_instance_valid(hit_again) and how == "ran" and hit_again.scared <= 0.0:
			how = "ran in the record only"
	_say(calm_found and calm_stayed and reacted < 8.0 and (how == "came on" or how == "ran"),
		"known again: with the player in sight, %s %s within %.1f s (%s by nature), and it is on their card (%s); %s, who was never touched and was %.0f m from the nearest wronged one, stood four metres from the player for 3 s and did neither (the wronged one had to be put back on the street %d times for this)" % [
			_name(who_hit), how, reacted, "one who hits back" if (hit_again != null and is_instance_valid(hit_again) and hit_again.fighter) else "one who runs", people.card_for(hit_again, 1)["lines"].slice(0, 2) if is_instance_valid(hit_again) else [], calm_name, calm_clear, back_twice])
	Rules.set_value("base:pedestrians", 0)
	_put_me(above + Vector3(0, 0.05, 0))
	await _wait(1.0)
	Rules.set_value("base:town_hours", true)


# --- kept to its size, and written out ---------------------------------------------------------

func _kept_and_saved() -> void:
	var most: int = int(people.words["cast_most"])
	var wronged: Array = people.cast.keys().filter(func(w): return not people.cast[w]["grudge"].is_empty() or str(people.cast[w]["lost"]) != "")
	var body := Node3D.new()        # (a stand-in body for the crowd: it has the few things a record reads)
	body.set_script(load("res://tools/folk_body.gd"))
	main.add_child(body)
	body.global_position = me.global_position + Vector3(0, 0, -200)
	var all: Array = People.everyone()
	var forgotten_before: int = int(people.stats["forgotten"])
	for i in most + 150:
		people._note(all[all.size() - 1 - i], body, "ran", 0)
	var kept: Array = wronged.filter(func(w): return people.cast.has(w))
	_say(people.cast.size() == most and kept.size() == wronged.size() and wronged.size() >= 3 and int(people.stats["forgotten"]) - forgotten_before >= 150,
		"the cast is kept to its size: %d more people frightened leaves %d remembered (the most is %d), %d forgotten, and all %d of the wronged still among them" % [most + 150, people.cast.size(), most, int(people.stats["forgotten"]) - forgotten_before, wronged.size()])
	# Somebody new killed with the cast full (the chaos soak, Iteration 356: the record just made was
	# the one forgotten, and _killed then read a key that was gone, a SCRIPT ERROR every few minutes).
	var stranger: int = all[all.size() - 1 - (most + 151)]
	body.person = stranger
	body.add_to_group("npcs")
	people.now -= 100000.0          # (made the oldest of the least-weighed, as when everyone newer is on the street: the first to forget)
	people._killed({"entity": body, "by": 0})
	people.now += 100000.0
	body.remove_from_group("npcs")
	_say(people.cast.has(stranger) and bool(people.cast[stranger]["dead"]) and people.cast.size() <= most,
		"somebody new killed with the cast full is remembered, dead (%s), and the cast still kept to %d (%d)" % [people.cast.has(stranger) and bool(people.cast[stranger]["dead"]), most, people.cast.size()])
	body.queue_free()

	# Written out as text and read back: the same cast, the same strangers, the same cards.
	var one: int = wronged[0]
	var lines_before: Array = people.cast[one]["deeds"].map(func(d): return people.line_for(d, 1))
	var gens_before: Dictionary = people.gens.duplicate()
	var size_before: int = people.cast.size()
	var due_before: Array = people.due().map(func(pair): return pair[0])
	due_before.sort()
	var text: String = JSON.stringify(people.to_data())
	people.cast = {}
	people.gens = {}
	people.empty = {}
	people.from_data(JSON.parse_string(text))
	var due_after: Array = people.due().map(func(pair): return pair[0])
	due_after.sort()
	var lines_after: Array = people.cast.get(one, {}).get("deeds", []).map(func(d): return people.line_for(d, 1))
	_say(people.cast.size() == size_before and people.gens == gens_before and lines_after == lines_before and not lines_before.is_empty() and due_after == due_before and not due_before.is_empty(),
		"written out as %d characters of text and read back: %d people remembered, %d places a stranger has, the same %d people due back on their streets, and %s's deeds read as before (%s)" % [text.length(), people.cast.size(), people.gens.size(), due_after.size(), _name(one), lines_after.slice(0, 3)])

	# What it costs.
	var began := Time.get_ticks_usec()
	var cells: Array = People.home_cells()
	for i in 2000:
		people.who_for(cells[i % cells.size()])
	var each_us: float = (Time.get_ticks_usec() - began) / 2000.0
	began = Time.get_ticks_usec()
	for i in 200:
		people.due()
	var due_us: float = (Time.get_ticks_usec() - began) / 200.0
	_say(float(people.stats["census_ms"]) < 400.0 and each_us < 400.0 and due_us < 2000.0,
		"what it costs: the census %.0f ms once a game; choosing who walks a pavement %.0f millionths of a second; finding who is due back, with %d remembered, %.0f millionths (asked twice a second)" % [float(people.stats["census_ms"]), each_us, people.cast.size(), due_us])


# --- helpers -----------------------------------------------------------------------------------

func _person(who: int, at: Vector3) -> Node3D:
	var body: Node3D = main.spawn_entity({"id": KIND, "xform": Transform3D(Basis(), at), "path": [at], "pick": who, "transient": true})
	people.went_out(who, body)
	return body


func _deed(record: Dictionary, what: String) -> Dictionary:
	for d in record.get("deeds", []):
		if d["what"] == what:
			return d
	return {}


func _name(who: int) -> String:
	var d: Dictionary = People.describe(who)
	return "%s (%s)" % [d["name"], str(d["job"]).to_lower()]


func _put_me(at: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = at
	main.city.refresh(false, false)


## Turn the player's view onto somebody.
func _look_at(body: Node3D) -> void:
	var to: Vector3 = body.global_position - me.global_position
	me.rotation.y = atan2(-to.x, -to.z)
	var cam: Camera3D = get_viewport().get_camera_3d()
	var from: Vector3 = cam.global_position if cam != null else me.global_position + Vector3.UP
	me.pitch = -atan2(from.y - body.global_position.y, Vector2(to.x, to.z).length() + 3.0)
	me.pivot.rotation.x = me.pitch          # (the view follows the pitch only when the mouse or stick moves it)


## Has the block at `cell` pavement that a walker can be put on while a player stands at
## `from` (ambient.gd: no nearer than 28 m, no farther than 110)?
func _street_in_reach(cell: Variant, from: Vector3) -> bool:
	if cell == null:
		return false
	for loop in main.city.pavement_loops():
		if main.city.cell_of(loop[0]) == cell:
			for i in loop.size():
				var mid: Vector3 = loop[i].lerp(loop[(i + 1) % loop.size()], 0.5)
				var d: float = Vector2(mid.x - from.x, mid.z - from.z).length()
				if d > 40.0 and d < 95.0:
					return true
	return false


## A script error stops the coroutine it is in, and the run would wait for ever (Iteration 451:
## it hung at _look_at until killed). So: a verdict and a quit whatever happens, after LIMIT.
const LIMIT := 300.0          # (a run takes 69 s on the Mac; sweep.json gives it 360)
var finished := false

func _watchdog() -> void:
	await get_tree().create_timer(LIMIT, true, false, true).timeout
	if finished:
		return
	print("FOLK FAIL: still running after %.0f s with %d of %d verdicts given: a part stopped (a SCRIPT ERROR above says where)" % [LIMIT, said, EXPECTED])
	print("FOLK: FAIL (%d)" % (failed + 1))
	get_tree().quit(1)


func _say(ok: bool, what: String) -> void:
	said += 1
	print("FOLK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## Wait until `done` says so, at most `limit` seconds; `each` (if given) is called every step.
func _until(done: Callable, limit: float, each: Callable = Callable()) -> float:
	var waited := 0.0
	while waited < limit:
		if each.is_valid():
			each.call()
		if done.call():
			return waited
		await get_tree().physics_frame
		waited += get_physics_process_delta_time()
	return limit
