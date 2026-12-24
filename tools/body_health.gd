extends Node
## Development tool: health by body part, pain, shock and being downed (item 319; core/body_health.gd,
## core/npc.gd _go_down and help_up, core/combat.gd _body_step; mods/base/people/body.json).
##     -- --host --bodyhealth [--port=N]
## On a floor of its own high over the map:
##   1. two people take the same pistol harm, one in the thigh, one in the chest: the leg-shot one's
##      pace must be well under the other's, and over a second of running they must cover less ground.
##   2. two take the same harm, one in the forearm, one in the chest: the arm-shot one's hands are
##      worse, so their aim spreads wider.
##   3. three pistol rounds to the chest put a person down (pain past their shock line) who does not
##      die of them: downed, alive, lying, out of any fight; left alone they bleed out.
##   4. the same to one with a friend of their party near: the friend comes over, kneels, and helps
##      them up before they bleed out; they are up and alive after.
##   5. two are laid open at the hip by one close blast, every limb on: the one helped up stops losing
##      health, the one left alone dies of it; a new cut after that bleeds again.
##   6. a limb off and the hip laid open: help binds the hip, and the stump goes on bleeding. A blunt
##      blow and a knife's cut are as they were.
## Breaks: --bodyhealth-break=unbound (help leaves an open wound bleeding, as it did until 2026-12-23),
## --bodyhealth-break=whole (a hurt part works as a whole one) and --bodyhealth-break=numb
## (no pain: nobody goes down) must FAIL. Ends with BODYHEALTH: PASS or FAIL.
##     -- --host --bodyhealth=guest   with   -- --join=127.0.0.1 --bodyhealth=guest   beside it
## The host lowers the shock line and shoots the guest's player down; the guest must see itself
## downed (its trigger refused, its pace a crawl), and a downed person in the street. The host
## stands off for three seconds (still down), then by the guest: the guest is helped up. The host
## ends BODYHEALTH: PASS or FAIL, the guest BODYHEALTH guest: PASS or FAIL.
## Then each player in turn is laid open at the hip and helped up by the other: they live, and only a stump bleeds on.
## --bodyhealth-break=unshared (downed not sent to guests) must FAIL. An officer down with nobody to blame is helped up by
## their partner, on both machines: --bodyhealth-break=nohelper (nobody is called to them) must FAIL here and on the guest.

const FLOOR := 340.0
const KIND := "base:pedestrian"
const BodyHealth := preload("res://core/body_health.gd")
const People := preload("res://core/people.gd")

var main: Node
var me: Node3D
var failed := 0


func run(m: Node, mode: String = "") -> void:
	main = m
	for rule in ["base:traffic", "base:pedestrians", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:bleeding", 1.0)
	Rules.set_value("base:damage", 1.0)
	Rules.set_value("base:time_of_day", 13.0)
	if mode == "guest":
		Net.no_capture = true
		if multiplayer.is_server():
			await _host_of_guest()
		else:
			await _guest()
		return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_stage()
	me.global_position = Vector3(0, FLOOR + 1.0, 40)
	me.velocity = Vector3.ZERO
	await _wait(0.5)

	if mode == "officers" or mode == "knife":
		await _officer_numbers(mode == "knife")
		main.quit_quietly()
		return
	if mode == "rescue":
		Rules.set_value("base:respawn_on_click", false)
		await _rescue_numbers()
		main.quit_quietly()
		return
	# 1. a leg shot slows
	var leg: Node3D = await _someone(Vector3(-6, 0, 0), {})
	var chest: Node3D = await _someone(Vector3(6, 0, 0), {})
	_shoot(leg, "thigh_l", 30.0)
	_shoot(chest, "torso", 30.0)
	await _wait(0.2)
	var lp: float = leg.run_pace()
	var cp: float = chest.run_pace()
	_say(lp < cp * 0.8, "a leg shot slows: run pace %.2f m/s against %.2f for the same harm to the chest" % [lp, cp])
	var waited := 0.0
	while waited < 10.0 and (leg.knocked > 0.0 or chest.knocked > 0.0):      # (a round floors them: up first)
		await _wait(0.25)
		waited += 0.25
	await _wait(0.5)
	var from_l: Vector3 = leg.global_position
	var from_c: Vector3 = chest.global_position
	for p in [leg, chest]:
		p.scared = 2.0
		p._danger = p.global_position + Vector3(0, 0, 10)
		p._haven = null
	await _wait(1.2)
	var dl := Vector2(leg.global_position.x - from_l.x, leg.global_position.z - from_l.z).length()
	var dc := Vector2(chest.global_position.x - from_c.x, chest.global_position.z - from_c.z).length()
	_say(dl < dc * 0.85 and dc > 1.0, "...and they cover less ground running: %.2f m against %.2f in 1.2 s" % [dl, dc])
	await _clear([leg, chest])

	# 2. an arm shot widens the spread
	var arm: Node3D = await _someone(Vector3(-6, 0, 0), {})
	var body2: Node3D = await _someone(Vector3(6, 0, 0), {})
	_shoot(arm, "forearm_r", 20.0)
	_shoot(body2, "torso", 20.0)
	await _wait(0.2)
	var sa: float = arm.aim_spread / arm.hand_cap()
	var sb: float = body2.aim_spread / body2.hand_cap()
	_say(sa > sb * 1.4, "an arm shot widens their spread: %.1f degrees against %.1f for the same harm to the chest" % [sa, sb])
	await _clear([arm, body2])

	# 3. enough pain downs a person who does not die; alone, they bleed out
	var alone: Node3D = await _someone(Vector3(-6, 0, 0), {"nerve": 0.5, "temper": 0.5})
	for i in 3:
		_shoot(alone, "torso", 25.0)
		await _wait(0.1)
	await _wait(0.5)
	_say(alone.downed and not alone.dead and alone.health > 0.0 and alone.limp and alone.angry <= 0.0,
		"three rounds to the chest: downed %s, dead %s, health %.0f, lying %s (pain %.0f, line %.0f)" % [alone.downed, alone.dead, alone.health, alone.limp, float(alone.body["pain"]), alone.shock_line()])
	var t := 0.0
	while t < 30.0 and is_instance_valid(alone) and not alone.dead and alone.downed:
		await _wait(0.5)
		t += 0.5
	_say(is_instance_valid(alone) and alone.dead, "left alone, the downed person bleeds out (%.1f s; dead %s)" % [t, is_instance_valid(alone) and alone.dead])

	# 4. a friend helps a downed person up before they bleed out
	var hurt: Node3D = await _someone(Vector3(6, 0, 0), {"nerve": 0.5, "temper": 0.5, "party": "bh_pair"})
	var friend: Node3D = await _someone(Vector3(14, 0, 6), {"party": "bh_pair"})
	for i in 3:
		_shoot(hurt, "torso", 25.0)
		await _wait(0.1)
	await _wait(0.3)
	_say(hurt.downed and friend._helping == hurt, "a downed person with a friend near: downed %s, the friend coming %s" % [hurt.downed, friend._helping == hurt])
	var knelt := false
	t = 0.0
	while t < 20.0 and is_instance_valid(hurt) and not hurt.dead and hurt.downed:
		knelt = knelt or friend.pose == "kneel"
		await _wait(0.1)
		t += 0.1
	await _wait(1.5)
	_say(is_instance_valid(hurt) and not hurt.dead and not hurt.downed and hurt.helped == 1 and knelt,
		"the friend knelt (%s) and helped them up after %.1f s: alive %s, health %.0f, helped %d" % [knelt, t, is_instance_valid(hurt) and not hurt.dead, hurt.health if is_instance_valid(hurt) else 0.0, hurt.helped if is_instance_valid(hurt) else 0])
	await _clear([hurt, friend, alone])
	await _opened_wound()
	await _rescue_controls()
	_whose_rule()
	await _two_attackers()
	print("BODYHEALTH: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.5)
	main.quit_quietly()


func _opened_wound() -> void:
	var aided: Node3D = await _someone(Vector3(-12, 0, 0), {"nerve": 0.5, "temper": 0.5})
	var alone: Node3D = await _someone(Vector3(12, 0, 0), {"nerve": 0.35, "temper": 0.5})
	for victim in [aided, alone]:
		_open_hip(victim)
		_say(victim.downed and not victim.dead and victim.figure.opened.has("hips") and victim.bleed > 0.0 and victim.lost == "",
			"an open hip wound downs a person with limbs intact: health %.2f, pain %.2f, body bleed %.2f, NPC bleed %.2f, cut %.2f" %
			[victim.health, victim.body["pain"], victim.body["bleed"], victim.bleed, victim.cut_left])
	var helped: bool = aided.help_up(me)
	var after_help: float = aided.health
	_say(helped and not aided.help_up(me), "the first aid succeeds and repeated aid on the standing person does nothing")
	await _wait(5.0)
	_say(is_instance_valid(aided) and not aided.dead and is_equal_approx(aided.health, after_help),
		"the aided open wound no longer drains after 5 s: %.2f health at aid, %.2f now, NPC bleed %.2f" %
		[after_help, aided.health if is_instance_valid(aided) else 0.0, aided.bleed if is_instance_valid(aided) else -1.0])
	_say(is_instance_valid(alone) and alone.dead, "the same wound still kills without aid")
	if is_instance_valid(aided) and not aided.dead:
		main.combat.damage(aided, 5.0, 0, {"weapon": "base:knife", "bleeds": {"rate": 2.0, "time": 8.0}})
		var before: float = aided.health
		await _wait(0.5)
		_say(aided.cut_left > 0.0 and aided.health < before,
			"a second injury after aid still bleeds: %.2f to %.2f health" % [before, aided.health])
	await _clear([aided, alone])


func _open_hip(victim: Node3D, by: int = 0) -> void:
	var at: Vector3 = victim.figure.parts["hips"].global_position
	main.combat.damage(victim, 72.0, by, {"weapon": "base:shotgun", "at": at,
		"dir": Vector3.FORWARD, "opens": true, "blow": {}})


func _rescue_controls() -> void:
	var limb: Node3D = await _someone(Vector3(-12, 0, 0), {"nerve": 0.35, "temper": 0.5})
	limb.health = 160.0                       # (a person in armour: at 100, ten pellets are the end of it)
	_pellets(limb, "forearm_r", 3)
	var limb_rate: float = limb.bleed
	_pellets(limb, "hips", 7)
	var mixed_rate: float = limb.bleed
	var treated: bool = limb.help_up(me)
	var after_aid: float = limb.health
	Rules.set_value("base:bleeding", 0.0)
	await _wait(0.5)
	_say(treated and limb.lost.contains("forearm_r") and mixed_rate > limb_rate and limb_rate > 0.0
		and is_equal_approx(limb.bleed, limb_rate) and is_equal_approx(limb.health, after_aid),
		"mixed injury, ten of the shotgun's own pellets: %.2f open plus limb bleed, %.2f after aid, no health lost with the rule off (%.2f HP)" %
		[mixed_rate, limb.bleed, limb.health])
	Rules.set_value("base:bleeding", 1.0)
	await _wait(0.5)
	_say(limb.health < after_aid, "with the rule on, the remaining severed part drains health (%.2f to %.2f)" % [after_aid, limb.health])
	await _clear([limb])
	for kind in ["blunt", "cut"]:
		var traits := {"nerve": 0.3, "temper": 0.2}
		var helped: Node3D = await _someone(Vector3(-12, 0, 0), traits)
		var alone: Node3D = await _someone(Vector3(12, 0, 0), traits)
		var info := {"floors": true}
		if kind == "cut":
			info["weapon"] = "base:knife"
			info["bleeds"] = main.combat.weapons["base:knife"]["bleeds"]
		for victim in [helped, alone]:
			main.combat.damage(victim, 85.0, 0, info)
		var both_down: bool = helped.downed and alone.downed
		var pain: float = helped.body["pain"]
		var cut_before: float = helped.cut_left
		var aided: bool = helped.help_up(me)
		var hp: float = helped.health
		var alone_hp: float = alone.health
		await _wait(2.5)
		_say(both_down and aided and not helped.dead and is_equal_approx(helped.health, hp) and helped.body["pain"] < pain
			and helped.bleed == 0.0 and helped.body["bleed"] == 0.0 and helped.cut_left == 0.0 and alone.health < alone_hp
			and (cut_before > 0.0 and alone.cut_left > 0.0 if kind == "cut" else cut_before == 0.0),
			"%s control after 2.5 s: aided HP %.2f to %.2f, pain %.2f to %.2f, cut time %.2f to %.2f, body bleed %.2f, figure bleed %.2f; unaided HP %.2f to %.2f, cut time %.2f" %
			[kind, hp, helped.health, pain, helped.body["pain"], cut_before, helped.cut_left,
				helped.body["bleed"], helped.bleed, alone_hp, alone.health, alone.cut_left])
		await _clear([helped, alone])


func _shoot(who: Node3D, part: String, amount: float, by: int = 0) -> void:
	var at: Vector3 = who.figure.parts[part].global_position
	main.combat.damage(who, amount, by, {"weapon": "base:pistol", "at": at, "dir": Vector3.FORWARD})


## `n` pellets of the shotgun in one part, as one shot from close by lands them (core/combat.gd shoot).
func _pellets(who: Node3D, part: String, n: int, by: int = 0) -> void:
	var gun: Dictionary = main.combat.weapons["base:shotgun"]
	var blow := {}
	for i in n:
		if who.get("dead") == true or not who.figure.parts.has(part):
			return
		main.combat.damage(who, float(gun["damage"]), by, {"weapon": "base:shotgun", "at": who.figure.parts[part].global_position, "dir": Vector3.FORWARD,
			"sever": true, "opens": bool(gun["wounds"]["opens"]), "blow": blow})


## Two attackers, 71 and 72. One takes a forearm, the other lays them open. Helped up, only the stump bleeds, and
## the death is its maker's, whoever came last. Not helped, the open wound bleeds more, and it is that one's.
func _two_attackers() -> void:
	for first in ["the forearm", "the open wound"]:
		for helped in [true, false]:
			var victim: Node3D = await _someone(Vector3(-12, 0, 0), {"nerve": 0.35, "temper": 0.5})
			victim.health = 160.0
			for turn in 2:
				if (turn == 0) == (first == "the forearm"):
					_pellets(victim, "forearm_r", 3, 71)
				else:
					_pellets(victim, "hips", 7, 72)
			var ready: bool = victim.downed and not victim.dead and victim.lost.contains("forearm_r") and victim.figure.opened.has("hips")
			if helped:
				ready = victim.help_up(me) and ready
			victim.health = 2.0
			var t := 0.0
			while t < 5.0 and is_instance_valid(victim) and not victim.dead:
				await _wait(0.1)
				t += 0.1
			var want := 71 if helped else 72
			var got: int = victim.killed_by if is_instance_valid(victim) else -1
			_say(ready and got == want, "two attackers, %s first, %s: bled out by player %d, should be %d" % [first, "helped up" if helped else "left alone", got, want])
			await _clear([victim])


## --bodyhealth=rescue: no verdict, only numbers. The real shotgun fired at a part from seven distances, four people at a
## time: the health each has left, how fast it goes, and when they die with nobody by. Then the same with a friend
## 1.2 m off, as the files are and with one or two of their values changed for this run only: who is saved.
func _rescue_numbers() -> void:
	for part_name in ["hips", "thigh_l", "torso"]:
		for dist: float in [1.0, 2.0, 3.0, 3.9, 5.0, 8.0, 12.0]:
			await _rescue_row("alone", part_name, dist, false, {})
	for with in [{}, {"open": 4.0}, {"open": 2.0}, {"secs": 1.0}, {"secs": 0.5}, {"open": 4.0, "secs": 1.0}, {"open": 2.0, "secs": 1.0}, {"health": 120.0}]:
		for dist: float in [1.0, 3.0]:
			await _rescue_row("friend", "hips", dist, true, with)
	for n in [7, 8]:
		main.combat.heal(1)
		await _wait(0.6)
		_pellets(me, "hips", n)
		var had: float = main.combat.health_of(1)
		var t := 0.0
		while t < 8.0 and not main.combat.is_dead(1):
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
		print("RESCUE player hips %d pellets: %.0f left, down %s, dead %s after %.2f s" % [n, had, main.combat.is_downed(1), main.combat.is_dead(1), t])
		while main.combat.is_dead(1):
			await _wait(0.5)
		me.global_position = Vector3(0, FLOOR + 1.0, 40)
	print("BODYHEALTH: MEASURED")


## --bodyhealth=officers: no verdict, only numbers. An officer shot down with the real shotgun, their partner 1.2 m off:
## does the partner stay and help, with the shooter standing there, with the shooter gone, and after a quiet wound?
## =knife: only an officer put down with the player's own knife.
func _officer_numbers(knife: bool) -> void:
	BodyHealth.conf()
	if knife:
		for how in ["knife, attacker stays", "knife, attacker gone"]:
			for i in 4:
				await _officer_row(2.0, how, 1.0)
		print("BODYHEALTH: MEASURED")
		return
	var downed: Dictionary = People.body["downed"]
	for secs in [2.0, 1.0]:
		People.body["downed"] = downed.duplicate()
		People.body["downed"]["help_secs"] = secs
		for how in ["shooter stays", "shooter gone", "quiet wound"]:
			for dist: float in [2.0, 3.9]:
				for i in 3:
					await _officer_row(secs, how, dist)
	People.body["downed"] = downed
	print("BODYHEALTH: MEASURED")


func _officer_row(secs: float, how: String, dist: float) -> void:
	var pair: Array = []
	for x in [0.0, 1.2]:
		var where := Vector3(x, FLOOR + 0.95, 0)
		var o: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), where), "path": [where], "transient": true})
		o.set_meta("police_unit", true)
		pair.append(o)
	main.combat.heal(1)
	main.combat.health[1] = 100000.0
	me.global_position = Vector3(0, FLOOR + 0.05, dist)
	me.velocity = Vector3.ZERO
	await _wait(0.5)
	var victim: Node3D = pair[0]
	var partner: Node3D = pair[1]
	var had: float = victim.health
	var hips: Vector3 = victim.figure.parts["hips"].global_position
	if how == "quiet wound":
		_pellets(victim, "hips", 6)
	elif how.begins_with("knife"):
		for blow in 20:                      # (as fast as the knife's own rate, until they are down)
			if victim.downed or victim.dead:
				break
			main.combat.shoot("base:knife", me.global_position + Vector3.UP * me.shot_height(), victim.figure.parts["torso"].global_position, 1, [me.get_rid()])
			await _wait(1.0 / maxf(0.1, float(main.combat.weapons["base:knife"].get("rate", 2.0))))
	else:
		main.combat.shoot("base:shotgun", me.global_position + Vector3.UP * me.shot_height(), hips, 1, [me.get_rid()])
	if not how.ends_with("stays"):
		me.global_position = Vector3(0, FLOOR + 0.05, 140)
	var left: float = victim.health
	var state := "dead at once" if victim.dead else (("open" if not victim.figure.opened.is_empty() else "down") if victim.downed else "standing")
	var t := 0.0
	var end := ""
	var log := ""
	var last := ""
	while t < 14.0 and end == "" and state in ["open", "down"]:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var now := "gone" if not is_instance_valid(partner) else ("down" if partner.downed or partner.dead else ("helping" if partner._helping != null else ("scared" if partner.scared > 0.0 else ("angry" if partner.angry > 0.0 else "idle"))))
		if now != last:
			log += " %s at %.1f s," % [now, t]
			last = now
		if not is_instance_valid(victim) or victim.dead:
			end = "died"
		elif victim.helped > 0:
			end = "helped up"
	print("OFFICERS help %.1f s, %s, %.1f m: %.0f of %.0f left%s, %s, %s after %.2f s; the partner (nerve %.2f):%s" % [secs, how, dist, left, had, " (off: %s)" % victim.lost if is_instance_valid(victim) and victim.lost != "" else "", state, end if end != "" else "neither", t, partner.nerve if is_instance_valid(partner) else 0.0, log])
	await _clear(pair)


func _rescue_row(what: String, part_name: String, dist: float, friends: bool, with: Dictionary) -> void:
	var opens: Dictionary = {}
	var kept := 0.0
	BodyHealth.conf()
	var downed: Dictionary = (People.body["downed"] as Dictionary).duplicate()
	if with.has("secs"):
		People.body["downed"] = downed.duplicate()
		People.body["downed"]["help_secs"] = with["secs"]
	var rows: Array = []
	for i in 4:
		var more := {"nerve": 0.5, "temper": 0.5}
		if friends:
			more["party"] = "bh_rescue%d" % i
		var x := -30.0 + i * 20.0
		var victim: Node3D = await _someone(Vector3(x, 0, 0), more)
		victim.health = float(with.get("health", 100.0))
		opens = victim.figure.def["parts"]["hips"]["opens"]
		if with.has("open"):
			kept = float(opens["bleed"]) if kept == 0.0 else kept
			opens["bleed"] = with["open"]
		var friend: Node3D = null
		if friends:
			friend = await _someone(Vector3(x + 1.2, 0, 0), more)
		rows.append({"who": victim, "friend": friend, "end": "", "t": 0.0})
	for r in rows:
		var mark: Vector3 = r.who.figure.parts[part_name].global_position
		main.combat.shoot("base:shotgun", mark + Vector3(0, 0.5, dist), mark, 1, [me.get_rid()])
		r["left"] = r.who.health
		r["state"] = "dead" if r.who.dead else (("open" if not r.who.figure.opened.is_empty() else "down") if r.who.downed else "standing")
		r["lost"] = r.who.lost
		if r.who.dead:
			r["end"] = "died"
	var t := 0.0
	while t < 10.0 and rows.any(func(r: Dictionary) -> bool: return r.end == ""):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		for r in rows:
			if r.end != "":
				continue
			var gone: bool = not is_instance_valid(r.who)
			if not gone and not r.has("rate") and t >= 0.25:
				r["rate"] = (float(r.left) - r.who.health) / t
			if gone or r.who.dead or (r.who.helped > 0 and not r.who.downed):
				r["end"] = "died" if gone or r.who.dead else "helped"
				r["t"] = t
	var said: Array = []
	for r in rows:
		said.append("%.0f left %s%s, %.1f/s, %s %.2f" % [r.left, r.state, " (off: %s)" % r.lost if r.lost != "" else "", r.get("rate", 0.0), r.end if r.end != "" else "alive", r.t])
	print("RESCUE %s %s %.1f m %s: %s" % [what, part_name, dist, with if not with.is_empty() else "as shipped", " | ".join(said)])
	if with.has("open"):
		opens["bleed"] = kept
	People.body["downed"] = downed
	var all: Array = []
	for r in rows:
		all.append_array([r.who, r.friend])
	await _clear(all)


func _someone(at: Vector3, more: Dictionary) -> Node3D:
	var where := Vector3(at.x, FLOOR + 0.95, at.z)
	var data := {"id": KIND, "xform": Transform3D(Basis(), where), "path": [where], "transient": true, "armed": false, "fighter": false}
	data.merge(more, true)
	var who: Node3D = main.spawn_entity(data)
	await _wait(0.3)
	who.health = 100.0
	return who


func _clear(list: Array) -> void:
	for p in list:
		if is_instance_valid(p):
			p.queue_free()
	await _wait(0.2)


func _stage() -> void:
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(300, 1, 300)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = Vector3(0, FLOOR - 0.5, 0)


func _say(ok: bool, what: String) -> void:
	print("BODYHEALTH %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


# --- =guest -------------------------------------------------------------------------------------

func _host_of_guest() -> void:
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
		print("BODYHEALTH: FAIL")
		main.quit_quietly()
		return
	await _wait(3.0)
	_stage()
	var gid := int(guest.peer_id)
	me.global_position = Vector3(10, FLOOR + 1.0, 20)
	guest.teleport.rpc_id(gid, Vector3(0, FLOOR + 1.0, 20))
	await _wait(3.0)
	# The guest sees the same injured person go down and get back up.
	var lying: Node3D = await _someone(Vector3(-5, 0, 14), {"nerve": 0.5, "temper": 0.5})
	var left: Node3D = await _someone(Vector3(5, 0, 14), {"nerve": 0.5, "temper": 0.5})      # (hurt the same and left to die)
	Net.share("bodyhealth_aided_npc", str(lying.name))
	Net.share("bodyhealth_left_npc", str(left.name))
	_open_hip(lying)
	_open_hip(left)
	await _wait(1.0)
	var treated: bool = lying.help_up(me)
	var aided_health: float = lying.health
	BodyHealth.conf()
	People.body["pain"] = (People.body["pain"] as Dictionary).duplicate()
	People.body["pain"]["shock"] = 50.0             # (a player's line, lowered: two rounds put them down)
	main.combat.heal(gid)
	await _wait(0.5)
	for i in 2:
		main.combat.damage(guest, 25.0, 0, {"weapon": "base:pistol", "at": guest.figure.parts["torso"].global_position if guest.figure else guest.global_position + Vector3.UP * 0.5,"dir": Vector3.FORWARD})
		await _wait(0.1)
	_say(bool(main.combat.bodies.get(gid, {}).get("downed", false)) and not main.combat.is_dead(gid), "the guest's player is down and alive on the host (health %.0f)" % main.combat.health_of(gid))
	await _wait(3.0)
	_say(main.combat.is_downed(gid) and main.combat.helps == 0, "stood off 10 m for three seconds: still down, nobody helped")
	me.global_position = guest.global_position + Vector3(1.0, 0.3, 0.0)
	waited = 0.0
	while waited < 6.0 and main.combat.is_downed(gid):
		await _wait(0.25)
		waited += 0.25
		me.global_position = guest.global_position + Vector3(1.0, 0.3, 0.0)
	_say(not main.combat.is_downed(gid) and main.combat.helps == 1 and not main.combat.is_dead(gid), "by the guest, the host helped them up in %.2f s (health %.0f)" % [waited, main.combat.health_of(gid)])
	await _wait(4.0)
	_say(treated and is_instance_valid(lying) and not lying.downed and not lying.dead and is_equal_approx(lying.health, aided_health),
		"the host still sees the aided NPC up and alive at %.2f health" % aided_health)
	await _officer_pair(false)
	await _officer_pair(true)
	# Players laid open, the guest and then the host, each helped up by the other.
	await _open_player(guest, gid, me, false)
	await _open_player(me, 1, guest, false)
	await _open_player(guest, gid, me, true)
	await _whose_player(guest, gid, me)
	Net.share("bodyhealth_done", true)
	await _wait(1.0)
	print("BODYHEALTH: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(1.0)
	main.quit_quietly()


## Host: two officers 1.2 m apart, one of them put down. With nobody to blame the other kneels and has them up. After the
## real shotgun, the shooter standing there, what the partner does is printed and not judged: on 2026-12-23 they were
## angry and helped nobody (--bodyhealth=officers), a known shortfall. The guest watches both by the names shared here.
func _officer_pair(shot: bool) -> void:
	var victim: Node3D = null
	var partner: Node3D = null
	main.combat.heal(1)
	await _wait(0.3)
	for go in 5:                             # (one in six or so is dead of the shot itself, and nobody can help them)
		var pair: Array = []
		for x in [-14.0, -12.8]:
			var where := Vector3(x, FLOOR + 0.95, 14)
			var o: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), where), "path": [where], "transient": true})
			o.set_meta("police_unit", true)
			pair.append(o)
		victim = pair[0]
		partner = pair[1]
		me.global_position = Vector3(-14, FLOOR + 0.05, 14 + 3.9)
		me.velocity = Vector3.ZERO
		main.combat.health[1] = 100000.0
		await _wait(0.8)
		if shot:
			main.combat.shoot("base:shotgun", me.global_position + Vector3.UP * me.shot_height(), victim.figure.parts["hips"].global_position, 1, [me.get_rid()])
		else:
			_pellets(victim, "hips", 6)
		if victim.downed:
			break
		await _clear(pair)
	if not is_instance_valid(victim) or not victim.downed:
		_say(false, "an officer was put down and not killed outright")
		return
	Net.share("bodyhealth_officer_%s" % ("shot" if shot else "quiet"), [str(victim.name), str(partner.name)])
	var knelt := false
	var angry := false
	var up := false
	var t := 0.0
	while t < 4.0:                           # (twice what helping takes)
		await _wait(0.1)
		t += 0.1
		knelt = knelt or partner.pose == "kneel"
		angry = angry or partner.angry > 0.0
		up = up or (is_instance_valid(victim) and not victim.dead and victim.helped > 0)
	if shot:
		print("BODYHEALTH known, not judged: an officer shot down with a shotgun, the shooter there: helped up %d of 1 in 4 s; the partner angry %s, knelt %s" % [int(up), angry, knelt])
	else:
		_say(knelt and up, "an officer down with nobody to blame: the partner kneels (%s) and has them up (%s)" % [knelt, up])
	await _wait(0.5)
	await _clear([victim, partner])
	main.combat.heal(1)
	me.global_position = Vector3(10, FLOOR + 1.0, 20)
	await _wait(0.5)


## Host: one player is laid open at the hip (and has a forearm off, with `stump`) and cut with a knife, the other
## stands by and helps them up. The open wound and the cut must stop with that; the stump must not.
func _open_player(who: Node3D, id: int, helper: Node3D, stump: bool) -> void:
	var said := "%s laid open%s, helped by %s" % ["the host" if id == 1 else "the guest", " with a forearm off" if stump else "", "the guest" if id == 1 else "the host"]
	main.combat.heal(id)
	await _wait(0.6)
	if helper == me:
		me.global_position = who.global_position + Vector3(1.0, 0.3, 0.0)
	else:
		helper.teleport.rpc_id(int(helper.peer_id), who.global_position + Vector3(1.0, 0.3, 0.0))
	await _wait(0.6)
	main.combat.health[id] = 150.0          # (enough that nobody dies of it in the two seconds help takes)
	if stump:
		_shoot(who, "forearm_r", 34.0)
	var limb: float = float(main.combat._bleed.get(id, 0.0))
	_open_hip(who)
	main.combat.damage(who, 1.0, 0, {"weapon": "base:knife", "bleeds": {"rate": 2.0, "time": 20.0}})
	var rate: float = float(main.combat._bleed.get(id, 0.0))
	var down: bool = main.combat.is_downed(id) and who.figure.opened.has("hips")
	var had: int = main.combat.helps
	var t := 0.0
	while t < 5.0 and main.combat.helps == had and not main.combat.is_dead(id):
		await _wait(0.1)
		t += 0.1
	var up: bool = main.combat.helps == had + 1 and not main.combat.is_dead(id)
	_say(down and up and rate > limb and (limb > 0.0) == stump, "%s: down %s, bleeding %.1f a second (%.1f of it the stump's), up after %.1f s %s" % [said, down, rate, limb, t, up])
	var hp: float = main.combat.health_of(id)
	var after: float = float(main.combat._bleed.get(id, 0.0))
	var least := hp
	var died := false
	t = 0.0
	while t < (2.0 if stump else 5.0):
		await _wait(0.1)
		t += 0.1
		died = died or main.combat.is_dead(id)
		least = minf(least, main.combat.health_of(id))
	if stump:
		_say(up and not died and is_equal_approx(after, limb) and least < hp - 1.0, "...the stump goes on bleeding: %.1f a second, %.1f health to %.1f in 2 s" % [after, hp, least])
	else:
		_say(up and not died and after == 0.0 and least >= hp - 0.01, "...and lives: %.1f health when helped, %.1f at the least in the 5 s after, bleeding %.1f a second, dead %s" % [hp, least, after, died])


## Who gets the kill, by the data: three wounds of two attackers, then a tie, by each setting of body.json "bled_out".
func _whose_rule() -> void:
	var wounds: Array = []
	BodyHealth.wound(wounds, "limb", 3.0, 71)
	BodyHealth.wound(wounds, "open", 8.0, 72)
	BodyHealth.wound(wounds, "cut", 6.0, 71)
	var tie: Array = []
	BodyHealth.wound(tie, "limb", 3.0, 71)
	BodyHealth.wound(tie, "limb", 3.0, 72)
	var shipped: Dictionary = BodyHealth.part("bled_out").duplicate()
	var got: Array = [BodyHealth.bleeder(wounds, 72)[0], BodyHealth.bleeder(tie, 72)[0]]
	People.body["bled_out"] = {"kill_to": "most", "ties": "first"}
	got.append(BodyHealth.bleeder(tie, 72)[0])
	People.body["bled_out"] = {"kill_to": "last"}
	got.append(BodyHealth.bleeder(wounds, 72)[0])
	People.body["bled_out"] = shipped
	_say(got == [71, 72, 71, 72] and shipped.get("kill_to") == "most" and shipped.get("ties") == "last",
		"who gets the kill is in the data (%s): most %d, a tie %d, a tie with ties first %d, kill_to last %d" % [shipped.get("kill_to"), got[0], got[1], got[2], got[3]])


## Host: two attackers. 71 takes the guest's forearm, then 72 lays them open; helped up, only 71's wound bleeds, and
## if they die of it, it is 71's. Then, not helped, 72 lays them open and 71 takes the forearm: the open wound
## bleeds more, so it is 72's though 71 came last.
func _whose_player(who: Node3D, id: int, helper: Node3D) -> void:
	Net.share("bodyhealth_whose", true)          # (from here the guest does die, twice)
	var said: Array = []
	Hooks.on("player_killed", func(info: Dictionary): said.append([int(info.get("id", 0)), int(info.get("by", 0))]))
	Rules.set_value("base:respawn_on_click", false)
	for helped in [true, false]:
		var back := 0.0
		while main.combat.is_dead(id) and back < 10.0:
			await _wait(0.2)
			back += 0.2
		main.combat.heal(id)
		await _wait(0.6)
		helper.global_position = who.global_position + Vector3(1.0 if helped else 12.0, 0.3, 0.0)
		main.combat.health[id] = 150.0
		said.clear()
		if helped:
			_shoot(who, "forearm_r", 34.0, 71)
		_open_hip(who, 72)
		if not helped:
			_shoot(who, "forearm_r", 34.0, 71)
		var had: int = main.combat.helps
		var t := 0.0
		while helped and t < 4.0 and main.combat.helps == had:
			await _wait(0.1)
			t += 0.1
		var up: bool = main.combat.helps == had + (1 if helped else 0)
		main.combat.health[id] = 2.0
		t = 0.0
		while t < 6.0 and said.is_empty():
			await _wait(0.1)
			t += 0.1
		var want := 71 if helped else 72
		_say(up and said == [[id, want]], "two attackers, %s: the guest bleeds out by player %d (%s)" % ["helped up, only the first one's stump bleeds" if helped else "not helped, the first one's open wound bleeds the most", want, said])
		await _wait(0.5)


## The guest's half: see itself downed and helped up, and a downed person in the street.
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
	var own := multiplayer.get_unique_id()
	var saw_down := false
	var grounded := false
	var refused := false
	var crawl := 1.0
	var seen := {"aided": {"down": false, "up": false, "not_down": false}, "left": {"down": false, "up": false, "not_down": false}}
	var up_after := false
	var t := 0.0
	while t < 90.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		# Back up is standing: not downed, not limp, the body upright. A death clears `downed` too, and `dead` is not shared.
		for which in seen:
			var n: Node = main.entities.get_node_or_null(str(Net.shared.get("bodyhealth_%s_npc" % which, "-")))
			if n != null:
				seen[which]["down"] = seen[which]["down"] or n.downed
				seen[which]["not_down"] = seen[which]["down"] and not n.downed
				seen[which]["up"] = seen[which]["down"] and not n.downed and not n.limp and n.global_basis.y.y > 0.9
		if main.combat.is_downed(own):
			if me.body_mesh.position.y <= 0.36 and absf(me.body_mesh.rotation.x + PI * 0.5) < 0.05:
				grounded = true
			if not saw_down:
				saw_down = true
				refused = main.combat.pull_trigger("base:pistol", me.global_position + Vector3(0, 1, -10)) == ""
				crawl = me._body_pace(4.0) * 4.0
		elif saw_down:
			up_after = true
			break
		await _wait(0.1)
		t += 0.1
	var opened := false
	var died := false
	await _wait(0.5)
	var upright := absf(me.body_mesh.position.y - 0.9) < 0.05 and absf(me.body_mesh.rotation.x) < 0.05
	print("BODYHEALTH guest: down at ground level ", grounded, ", upright on recovery ", upright)
	var saw_npc: bool = seen["aided"]["down"]
	var aided_up: bool = seen["aided"]["up"]
	var left_dead: bool = seen["left"]["down"] and seen["left"]["not_down"] and not seen["left"]["up"]
	var ok := saw_down and refused and crawl <= 0.5 and saw_npc and aided_up and left_dead and up_after and grounded and upright
	print("BODYHEALTH guest: saw the aided NPC down %s and back on their feet %s; the one left alone down %s, and never back up %s" % [saw_npc, aided_up, seen["left"]["down"], left_dead])
	print("BODYHEALTH guest: saw itself down %s, its trigger refused %s, its pace %.2f m/s, a downed person seen %s, helped up %s" % [saw_down, refused, crawl, saw_npc, up_after])
	t = 0.0
	var officers := {"quiet": {"down": false, "knelt": false, "up": false}, "shot": {"down": false, "knelt": false, "up": false}}
	while not Net.shared.get("bodyhealth_done", false) and t < 80.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		for which in officers:
			var names: Array = Net.shared.get("bodyhealth_officer_%s" % which, ["-", "-"])
			var v: Node = main.entities.get_node_or_null(str(names[0]))
			var by: Node = main.entities.get_node_or_null(str(names[1]))
			var seen_now: Dictionary = officers[which]
			if v != null and by != null:
				seen_now["down"] = seen_now["down"] or v.downed
				seen_now["knelt"] = seen_now["knelt"] or by.pose == "kneel"
				seen_now["up"] = seen_now["up"] or (seen_now["down"] and not v.downed and not v.limp and v.global_basis.y.y > 0.9)
		opened = opened or main.combat.is_downed(own)
		died = died or (main.combat.is_dead(own) and not Net.shared.get("bodyhealth_whose", false))
		await _wait(0.1)
		t += 0.1
	print("BODYHEALTH guest: laid open, it saw itself down again %s, and dead %s" % [opened, died])
	print("BODYHEALTH guest: an officer down with nobody to blame: %s" % officers["quiet"])
	print("BODYHEALTH guest known, not judged: an officer shot down with a shotgun: %s" % officers["shot"])
	ok = ok and opened and not died and officers["quiet"].values() == [true, true, true]
	print("BODYHEALTH guest: %s" % ("PASS" if ok else "FAIL"))
	await _wait(3.0)
	get_tree().quit()
