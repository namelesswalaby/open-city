extends Node
## Development tool: mood and bad days (item 318; core/mood.gd, core/npc.gd start_break and
## _break_step; mods/base/people/moods.json).
##     -- --host --mood [--port=N]
## On a floor of its own high over the map, beside the host's player:
##   1. two people are put through the same events (three shots heard, three killings seen, then
##      knocked down twice and hurt three times): the one with nerve 0.1 and temper 0.9 must
##      break, the one with nerve 1.0 and temper 0.1 must not; the first event's thoughts must
##      come from the events' own calls (hear_shot, see_harm). The tiers' "every" is made short
##      for this, so that a person in a tier breaks at the next look.
##   2. a person 200 m from any player is put through the same: nothing is felt (no mood out of sight).
##   3. each break run by hand: sulk (pose shared, stands still), fight (another person is hit and,
##      hot-tempered, hits back: a fight between two people with no player in it; a third stands
##      and watches), smash (a car is hit its strikes), set_alight (a car is set burning), and the
##      end of a break leaves the "after" thought, its mood climbing.
##   4. a mod's break, folded into the base's list, is drawn.
##   5. the cost: a look (Mood.look) timed, and what 300 people's looks cost a frame, against the
##      0.3 ms budget of docs/people.md.
## Breaks: --mood-break=deaf (nobody breaks) and --mood-break=nerve (traits weigh nothing) must FAIL.
## Ends with MOOD: PASS or FAIL.
##     -- --host --mood=guest   with   -- --join=127.0.0.1 --mood=guest   beside it
## A guest sees the same breaks: beside the guest's player the host runs a sulk, a fight between
## two people, and a car set alight; the guest must see the sulk's break and pose, both fighters
## in their fight and a blow thrown, the car burning, and every break over afterwards.
## --mood-break=unshared (breaks not sent) must FAIL. The guest ends MOOD guest: PASS or FAIL.

const FLOOR := 320.0
const KIND := "base:pedestrian"
const Mood := preload("res://core/mood.gd")
const People := preload("res://core/people.gd")

var main: Node
var me: Node3D
var failed := 0
var spawned: Array = []


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		if multiplayer.is_server():
			await _host_of_guest()
		else:
			await _guest()
		return
	for a in OS.get_cmdline_user_args():
		if str(a).begins_with("--mood-break="):
			Mood.tiers_ignored = Mood.tiers_ignored or str(a).contains("deaf")
			Mood.nerve_ignored = Mood.nerve_ignored or str(a).contains("nerve")
			Mood.rogue_ignored = Mood.rogue_ignored or str(a).contains("loyal")
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(500, 1, 500)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = Vector3(0, FLOOR - 0.5, 0)
	me.global_position = Vector3(0, FLOOR + 1.0, 30)
	me.velocity = Vector3.ZERO
	await _wait(0.5)
	var keep: Dictionary = People.moods.duplicate(true)
	var quick: Array = []
	for tier in People.moods.get("tiers", []):
		var t: Dictionary = (tier as Dictionary).duplicate()
		t["every"] = 0.01
		quick.append(t)
	People.moods["tiers"] = quick

	# 1. the same events, two natures
	var hot: Node3D = await _someone(Vector3(-6, 0, 0), {"nerve": 0.1, "temper": 0.9, "fighter": false})
	var cool: Node3D = await _someone(Vector3(6, 0, 0), {"nerve": 1.0, "temper": 0.1, "fighter": false})
	for p in [hot, cool]:
		p.mood_base = 0.0                 # (the same start for both: the events alone are tried)
		p.mood = 0.0
	await _wait(2.5)                      # (a look each: a player is near, so their mood is kept)
	_say(hot.breaks == 0 and cool.breaks == 0, "before the events, at mood 0: nobody breaks (%d, %d)" % [hot.breaks, cool.breaks])
	_say(hot.mood_on and cool.mood_on, "a player 30 m off: both keep a mood (%s, %s)" % [hot.mood_on, cool.mood_on])
	for p in [hot, cool]:
		for i in 3:
			p.hear_shot(p.global_position + Vector3(0, 0, -12), 40.0, 0)
			p.see_harm(p.global_position + Vector3(3, 0, -3))
			await get_tree().physics_frame
	_say(hot.felt >= 4 and cool.felt >= 4, "the shots and the killings were felt through hear_shot and see_harm (%d, %d thoughts)" % [hot.felt, cool.felt])
	for p in [hot, cool]:
		for i in 2:
			Mood.feel(p, "knocked_down")
		for i in 3:
			Mood.feel(p, "hurt")
	var waited := 0.0
	while waited < 40.0 and hot.breaks == 0:
		await _wait(0.5)
		waited += 0.5
	print("MOOD hot: mood %.0f (line %.0f), %s; cool: mood %.0f (line %.0f), %s" % [hot.mood, Mood.line(hot), str(hot.break_log), cool.mood, Mood.line(cool), str(cool.break_log)])
	_say(hot.breaks > 0, "nerve 0.1, temper 0.9: breaks (%s after %.1f s, mood %.0f past its line %.0f)" % [str(hot.break_log), waited, hot.mood, Mood.line(hot)])
	_say(cool.breaks == 0, "nerve 1.0, temper 0.1, the same events: does not break (mood %.0f, line %.0f)" % [cool.mood, Mood.line(cool)])
	_clear([hot, cool])

	# 2. out of sight
	var far: Node3D = await _someone(Vector3(0, 0, -200), {"nerve": 0.1, "temper": 0.9})
	await _wait(2.5)
	far.hear_shot(far.global_position + Vector3(0, 0, -10), 40.0, 0)
	far.see_harm(far.global_position + Vector3(3, 0, -3))
	Mood.feel(far, "hurt")
	_say(not far.mood_on and far.felt == 0 and far._thoughts.is_empty(), "200 m from any player: no mood kept, nothing felt (%s, %d)" % [far.mood_on, far.felt])
	_clear([far])
	People.moods["tiers"] = keep.get("tiers", [])

	# 3. each break by hand
	var sulker: Node3D = await _someone(Vector3(-20, 0, 10), {"nerve": 0.5, "temper": 0.5})
	sulker.start_break({"do": "sulk", "secs": 3.0})
	await _wait(1.0)
	_say(sulker.breaking == "sulk" and sulker.pose == "sulk" and Vector2(sulker.linear_velocity.x, sulker.linear_velocity.z).length() < 0.2, "sulk: pose %s, standing (%.2f m/s)" % [sulker.pose, Vector2(sulker.linear_velocity.x, sulker.linear_velocity.z).length()])
	var was: float = Mood.target(sulker)
	await _wait(2.6)
	_say(sulker.breaking == "" and sulker.pose == "" and Mood.target(sulker) > was + 20.0, "...it ends, and leaves the steam let off: mood's sum %.0f to %.0f" % [was, Mood.target(sulker)])

	var brawler: Node3D = await _someone(Vector3(20, 0, 0), {"nerve": 0.3, "temper": 0.9, "fighter": false})
	var other: Node3D = await _someone(Vector3(20, 0, -3), {"nerve": 0.6, "temper": 0.9, "fighter": false})
	var watcher: Node3D = await _someone(Vector3(28, 0, 2), {"nerve": 0.9, "temper": 0.9, "fighter": false})
	var full: float = other.health
	brawler.start_break({"do": "fight", "secs": 12.0})
	waited = 0.0
	while waited < 10.0 and (other.breaking != "fight" or other.strikes == 0):
		await _wait(0.25)
		waited += 0.25
	print("MOOD fight: brawler %s target %s (other %s, watcher %s), strikes %d, hits %d, at %s, other at %s, other %s/%s scared %.1f knocked %.1f" % [brawler.breaking, str(brawler._brk_target), str(other), str(watcher), brawler.strikes, brawler._brk_hits, str(brawler.global_position), str(other.global_position), other.breaking, other.reaction, other.scared, other.knocked])
	_say(brawler._brk_target == other and other.health < full, "fight: goes for the nearest person and hits them (%.0f of %.0f health left, %d blows)" % [other.health, full, brawler.strikes])
	_say(other.breaking == "fight" and other._brk_target == brawler and other.strikes > 0, "...who, hot-tempered, hits back (%s, %d blows; no player in it)" % [other.breaking, other.strikes])
	_say(watcher.reaction == "watched" or watcher.watching > 0.0, "...and somebody near stands and watches (%s)" % watcher.reaction)
	brawler.end_break()
	other.end_break()

	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), Vector3(-30, FLOOR + 0.6, -20)), "transient": true})
	spawned.append(car)
	await _wait(1.0)
	var smasher: Node3D = await _someone(Vector3(-30, 0, -12), {"nerve": 0.5, "temper": 0.8})
	var car_full: float = car.health
	smasher.start_break({"do": "smash", "secs": 20.0, "strikes": 4, "damage": 10})
	waited = 0.0
	while waited < 15.0 and smasher.breaking != "":
		await _wait(0.25)
		waited += 0.25
	_say(smasher._brk_hits >= 4 and car.health < car_full, "smash: walks to the car and hits it %d times (health %.0f of %.0f)" % [smasher._brk_hits, car.health, car_full])

	var car2: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), Vector3(40, FLOOR + 0.6, -40)), "transient": true})
	spawned.append(car2)
	await _wait(1.0)
	var firebug: Node3D = await _someone(Vector3(40, 0, -30), {"nerve": 0.5, "temper": 0.8})
	firebug.start_break({"do": "set_alight", "secs": 20.0})
	waited = 0.0
	while waited < 15.0 and car2.fire == 0:
		await _wait(0.25)
		waited += 0.25
	_say(car2.fire == 1 and firebug.breaking == "", "set_alight: walks to the car and sets it burning (fire %d after %.1f s), and is away from it" % [car2.fire, waited])

	# 3b. the rogue officer: the same rule (regard and temper), not police code
	var hothead: Node3D = await _someone(Vector3(-40, 0, 20), {"id": "base:officer", "temper": 0.9, "nerve": 0.8})
	var steady: Node3D = await _someone(Vector3(-50, 0, 20), {"id": "base:officer", "temper": 0.2, "nerve": 0.8})
	for o in [hothead, steady]:
		for i in 3:
			o.hurt(2.0, 1, {})              # (the host's player: peer 1)
		o.go_after(1, 5.0)
		o.hold_fire = true                  # (as the force has them when it may not shoot)
	await _wait(0.2)
	print("MOOD officers: regard %s and %s" % [str(hothead.regard), str(steady.regard)])
	hothead.calm()                          # (what mods/base/scripts/police.gd does when the player is no longer wanted)
	steady.calm()
	_say(hothead.rogue and hothead.angry > 0.0 and hothead.foe == 1 and not hothead.hold_fire, "an officer of temper 0.9 whose regard is %.0f keeps after the player when stood down (rogue %s, %.0f s, foe %d)" % [float(hothead.regard.get(1, 0.0)), hothead.rogue, hothead.angry, hothead.foe])
	_say(not steady.rogue and steady.angry <= 0.0 and steady.foe == 0, "...one of temper 0.2, the same regard, stands down (rogue %s, foe %d)" % [steady.rogue, steady.foe])
	hothead.calm()
	_say(hothead.rogue and hothead.angry > 0.0, "...and the rogue is not called off a second time (%.0f s left)" % hothead.angry)
	_clear([hothead, steady])

	# 4. a mod's break
	var minor_before: int = (People.moods.get("breaks", {}).get("minor", []) as Array).size()
	People._fold_moods({"breaks": {"minor": [{"do": "modded", "weight": 1000}]}, "thoughts": {"modded": {"value": -1}}})
	var drawn := Mood.pick(sulker, "minor")
	_say((People.moods["breaks"]["minor"] as Array).size() == minor_before + 1 and str(drawn.get("do", "")) == "modded" and People.moods["thoughts"].has("heard_shot") and People.moods["thoughts"].has("modded"), "a mod's break and thought fold into the base's lists, which keep theirs (drawn: %s)" % str(drawn.get("do", "")))
	People.moods = keep

	# 5. the cost
	var t0 := Time.get_ticks_usec()
	for i in 300:
		Mood.look(sulker, 2.0)
	var per := float(Time.get_ticks_usec() - t0) / 300.0
	var every := float(Mood.conf().get("look_every", 2.0))
	var frame_ms := per * 300.0 / (every * 60.0) / 1000.0
	_say(frame_ms < 0.3, "a look costs %.1f us; 300 people, a look each every %.1f s at 60 frames a second: %.3f ms a frame (budget 0.3)" % [per, every, frame_ms])

	_clear([sulker, brawler, other, watcher, smasher, firebug] + spawned)
	stage.queue_free()
	print("MOOD: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


func _someone(at: Vector3, more: Dictionary) -> Node3D:
	var where := Vector3(at.x, FLOOR + 0.95, at.z)
	var data := {"id": KIND, "xform": Transform3D(Basis(), where), "path": [where], "transient": true, "armed": false}
	data.merge(more, true)
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.15)
	who.health = 1000.0
	return who


func _clear(list: Array) -> void:
	for p in list:
		if is_instance_valid(p):
			p.queue_free()
	await _wait(0.2)


func _say(ok: bool, what: String) -> void:
	print("MOOD %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


# --- =guest -------------------------------------------------------------------------------------

func _stage() -> void:
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 300)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = Vector3(0, FLOOR - 0.5, 0)


func _host_of_guest() -> void:
	for rule in ["base:traffic", "base:pedestrians", "base:bleeding", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var waited := 0.0
	var guest: Node3D = null
	while guest == null and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
		for p in main.players.get_children():
			if p != me and p.get("peer_id") != null and int(p.peer_id) != 1:
				guest = p
	_say(guest != null, "a guest joined (%.0f s)" % waited)
	if guest == null:
		print("MOOD: FAIL")
		main.quit_quietly()
		return
	await _wait(3.0)
	_stage()
	me.global_position = Vector3(60, FLOOR + 1.0, 60)
	guest.teleport.rpc_id(int(guest.peer_id), Vector3(0, FLOOR + 1.0, 20))
	await _wait(3.0)
	var sulker: Node3D = await _someone(Vector3(-8, 0, 0), {"nerve": 0.5, "temper": 0.5})
	var a: Node3D = await _someone(Vector3(8, 0, 0), {"nerve": 0.3, "temper": 0.9, "fighter": false})
	var b: Node3D = await _someone(Vector3(8, 0, -3), {"nerve": 0.6, "temper": 0.9, "fighter": false})
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), Vector3(-12, FLOOR + 0.6, -25)), "transient": true})
	await _wait(2.0)
	sulker.start_break({"do": "sulk", "secs": 6.0})
	a.start_break({"do": "fight", "secs": 8.0})
	waited = 0.0
	while waited < 10.0 and (b.breaking != "fight" or a.strikes == 0):
		await _wait(0.25)
		waited += 0.25
	_say(sulker.breaking == "sulk" and a.strikes > 0 and b.breaking == "fight", "on the host: a sulk, and a fight between two people (%d blows)" % a.strikes)
	await _wait(9.0)
	var firebug: Node3D = await _someone(Vector3(-12, 0, -16), {"nerve": 0.5, "temper": 0.8})
	firebug.start_break({"do": "set_alight", "secs": 20.0})
	waited = 0.0
	while waited < 15.0 and car.fire == 0:
		await _wait(0.25)
		waited += 0.25
	_say(car.fire == 1, "on the host: the car set burning (%.1f s)" % waited)
	for p in [sulker, a, b, firebug]:
		p.end_break()
	await _wait(6.0)
	print("MOOD: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(1.0)
	main.quit_quietly()


## The guest's half: watch every person and car the host shows it, and judge what it saw.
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
	var seen: Dictionary = {}           # npc -> {"breaks": {do: true}, "poses": {pose: true}, "strikes0": n, "fight_strikes": n}
	var burning := false
	var t := 0.0
	var started := false
	var quiet_for := 0.0
	while t < 120.0:
		await _wait(0.1)
		t += 0.1
		var any := false
		for n in get_tree().get_nodes_in_group("npcs"):
			if not is_instance_valid(n) or n.global_position.y < FLOOR - 5.0:
				continue
			if not seen.has(n):
				seen[n] = {"breaks": {}, "poses": {}, "strikes0": int(n.strikes), "fight_strikes": 0}
			var r: Dictionary = seen[n]
			if str(n.breaking) != "":
				r["breaks"][str(n.breaking)] = true
				any = true
				started = true
				if str(n.breaking) == "fight":
					r["fight_strikes"] = int(n.strikes) - int(r["strikes0"])
			if str(n.pose) != "":
				r["poses"][str(n.pose)] = true
		for v in get_tree().get_nodes_in_group("vehicles"):
			if v.global_position.y > FLOOR - 5.0 and int(v.fire) == 1:
				burning = true
		if burning and not any:
			quiet_for += 0.1
			if quiet_for > 2.0:
				break
		else:
			quiet_for = 0.0
	var sulk := false
	var fighters := 0
	var blows := 0
	var still := 0
	for n in seen:
		var r: Dictionary = seen[n]
		if r["breaks"].has("sulk") and r["poses"].has("sulk"):
			sulk = true
		if r["breaks"].has("fight"):
			fighters += 1
			blows += int(r["fight_strikes"])
		if is_instance_valid(n) and str(n.breaking) != "":
			still += 1
	_guest_say(sulk, "the guest saw a sulk: its break and its pose")
	_guest_say(fighters >= 2 and blows > 0, "the guest saw both fighters in their fight (%d) and a blow thrown (%d)" % [fighters, blows])
	_guest_say(burning, "the guest saw the car set burning")
	_guest_say(still == 0, "the guest saw every break over afterwards (%d still on)" % still)
	print("MOOD guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(3.0)
	get_tree().quit()


func _guest_say(ok: bool, what: String) -> void:
	print("MOOD guest %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
