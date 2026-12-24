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
## Last: laid open by 72, then knifed by 71 with a cut that bleeds more, and not helped, the guest bleeds out by 71 (a cut is a wound of
## its owner's, core/combat.gd, 2026-12-24).
## --bodyhealth-break=unshared (downed not sent to guests) must FAIL.
##     -- --host --bodyhealth=partner   with   -- --join=127.0.0.1 --bodyhealth=partner   beside it
## Two officers 1.2 m apart, one put down, on the host and as the guest sees it. The real shotgun and the shooter gone at
## once: the partner kneels and has them up. The shooter staying: nobody helps while the partner is angry. A wound with
## nobody to blame: helped at once. Then the host alone: a helper killed, frightened or angered on their knees lets go
## and another comes, never two at a time; a friend in the street who ran from the shot comes back; and what the asking
## costs with twelve lying downed. --bodyhealth-break=once (a helper is asked for only as they go down, as it was until
## 2026-12-23) must FAIL. Ends BODYHEALTH_PARTNER: PASS or FAIL, the guest BODYHEALTH_PARTNER guest: PASS or FAIL.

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
	if mode == "partner":
		Net.no_capture = true
		if multiplayer.is_server():
			await _host_partner()
		else:
			await _guest_partner()
		return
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
	print("BODYHEALTH: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.5)
	main.quit_quietly(0 if failed == 0 else 1)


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
	_shoot(limb, "forearm_r", 34.0)
	var limb_rate: float = limb.bleed
	_open_hip(limb)
	var mixed_rate: float = limb.bleed
	var treated: bool = limb.help_up(me)
	var after_aid: float = limb.health
	Rules.set_value("base:bleeding", 0.0)
	await _wait(0.5)
	_say(treated and limb.lost.contains("forearm_r") and mixed_rate > limb_rate and limb_rate > 0.0
		and is_equal_approx(limb.bleed, limb_rate) and is_equal_approx(limb.health, after_aid),
		"mixed injury: %.2f open plus limb bleed, %.2f after aid, no health lost with the rule off (%.2f HP)" %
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


# --- =partner ------------------------------------------------------------------------------------

func _host_partner() -> void:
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
	if guest != null:
		await _wait(3.0)
		_stage()
		guest.teleport.rpc_id(int(guest.peer_id), Vector3(12, FLOOR + 1.0, 8))
		await _wait(2.0)
		for how in ["gone", "stays", "nobody"]:
			await _officers(how)
		for how in ["killed", "frightened", "angered"]:
			await _let_go(how)
		for nerve: float in [0.95, 0.5]:
			var runs: Array = []
			for i in 4:
				runs.append(await _friend_back(nerve))
			_say(runs.all(func(g: Dictionary) -> bool: return g.ran and g.most <= 1 and g.up == (g.kin and g.off <= 25.0)), "a friend in the street (nerve %.2f), four times: ran from the shot %d, calm after %s s and %s m off, still a friend by then %d, came back and had them up %d; helpers at once at most %d" % [nerve,
				runs.filter(func(g: Dictionary) -> bool: return g.ran).size(), runs.map(func(g: Dictionary) -> float: return snappedf(g.calm, 0.1)), runs.map(func(g: Dictionary) -> int: return roundi(g.off)),
				runs.filter(func(g: Dictionary) -> bool: return g.kin).size(), runs.filter(func(g: Dictionary) -> bool: return g.up).size(), runs.map(func(g: Dictionary) -> int: return g.most).max()])
		await _asking_costs()
	Net.share("bodyhealth_done", true)
	await _wait(1.0)
	print("BODYHEALTH_PARTNER: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(1.0)
	main.quit_quietly(0 if failed == 0 else 1)


func _officer(x: float, z: float) -> Node3D:
	var where := Vector3(x, FLOOR + 0.95, z)
	var o: Node3D = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), where), "path": [where], "transient": true})
	o.set_meta("police_unit", true)
	return o


## Six of the shotgun's pellets to the hips, with nobody to blame and no shot heard: down, nothing laid open.
func _blameless(who: Node3D) -> void:
	for i in 6:
		main.combat.damage(who, float(main.combat.weapons["base:shotgun"]["damage"]), 0, {"weapon": "base:shotgun", "at": who.figure.parts["hips"].global_position, "dir": Vector3.FORWARD})


## How many are on the way to somebody or kneeling by them.
func _helpers(who: Node3D) -> int:
	return get_tree().get_nodes_in_group("npcs").filter(func(o: Node) -> bool: return o._helping == who and not o.dead).size()


## The player whole again, and too well to be put down by the partner's pistol.
func _keep_up() -> void:
	main.combat.heal(1)
	main.combat.health[1] = 100000.0


func _officers(how: String) -> void:
	var victim: Node3D = null
	var partner: Node3D = null
	var goes := 0
	while goes < 10:            # (some are dead of the shot, or laid open and dead in under 3 s: not what this asks)
		goes += 1
		victim = _officer(0, 0)
		partner = _officer(1.2, 0)
		_keep_up()
		me.global_position = Vector3(0, FLOOR + 0.05, 3.9)
		me.velocity = Vector3.ZERO
		await _wait(0.8)
		if how == "nobody":
			_blameless(victim)
		else:
			main.combat.shoot("base:shotgun", me.global_position + Vector3.UP * me.shot_height(), victim.figure.parts["hips"].global_position, 1, [me.get_rid()])
		if victim.downed and victim.figure.opened.is_empty() and victim.lost == "":
			break
		await _clear([victim, partner])
	if how == "gone":
		me.global_position = Vector3(0, FLOOR + 0.05, 140)
	if not is_instance_valid(victim) or not victim.downed:
		_say(false, "an officer was put down (%s)" % how)
		return
	Net.share("bodyhealth_pair", [how, str(victim.name), str(partner.name)])
	var left: float = victim.health
	var was_angry := false
	var knelt := false
	var up := 0.0
	var most := 0
	var t := 0.0
	while t < (8.0 if how == "stays" else 14.0) and is_instance_valid(victim) and not victim.dead and up == 0.0:
		if how == "stays" and partner.angry <= 0.0 and t > 0.1:
			break                          # (the fight is over: what follows is not asked here)
		if how == "stays" and int(t * 60.0) % 30 == 0:
			_keep_up()
		was_angry = was_angry or partner.angry > 0.0
		knelt = knelt or partner.pose == "kneel"
		most = maxi(most, _helpers(victim))
		if victim.helped > 0:
			up = t
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	var lives: bool = is_instance_valid(victim) and not victim.dead
	match how:
		"gone":
			_say(knelt and up > 0.0 and lives and most == 1, "an officer shot down with the shotgun (%.0f health left), the shooter gone at once: the partner kneels (%s) and has them up after %.2f s, alive %s, helpers at once %d" % [left, knelt, up, lives, most])
		"stays":
			_say(was_angry and t > 3.0 and not knelt and up == 0.0, "the same with the shooter staying: the partner is angry (%s), does not kneel (%s) and has nobody up (%.2f) in %.1f s of it" % [was_angry, knelt, up, t])
		"nobody":
			_say(knelt and up > 1.9 and up < 2.5 and lives and most == 1, "an officer down with nobody to blame: the partner kneels (%s) and has them up after %.2f s, helpers at once %d" % [knelt, up, most])
	await _wait(1.2)                         # (the guest sees them stand)
	Net.share("bodyhealth_pair", [])
	await _wait(0.4)
	await _clear([victim, partner])


## The first helper is killed, frightened or angered on their knees: another comes, and never two at a time.
func _let_go(how: String) -> void:
	_keep_up()
	me.global_position = Vector3(0, FLOOR + 0.05, 8.0 if how == "angered" else 140.0)      # (whom the angry one is after stands there: an enemy out of reach is let go at once)
	me.velocity = Vector3.ZERO
	var victim: Node3D = _officer(0, 0)
	var two: Array = [_officer(1.2, 0), _officer(-4.0, 0)]
	await _wait(0.6)
	_blameless(victim)
	var t := 0.0
	var most := 0
	var first: Node3D = null
	var let := false
	var again: Node3D = null
	var held := false               # what made the first let go still holds as the second is asked
	while t < 12.0 and not victim.dead and victim.helped == 0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		most = maxi(most, _helpers(victim))
		for o in two:
			if o._helping == victim and not o.dead:
				if first == null:
					first = o
				elif o != first and again == null:
					again = o
					held = first.dead if how == "killed" else (first.scared > 0.0 if how == "frightened" else first.angry > 0.0)
		if first != null and not let and first.pose == "kneel" and first._help_t > 0.5:
			let = true
			match how:
				"killed": main.combat.damage(first, 100000.0, 0, {})
				"frightened": first.scared = 8.0
				"angered":
					first.angry = 8.0
					first.foe = 1
	_say(let and again != null and held and most == 1 and victim.helped == 1 and not victim.dead, "a helper %s on their knees (%s): the other comes (%s) while the first is still %s (%s) and has them up after %.2f s, helpers at once %d" % [how, let, again != null, how, held, t, most])
	await _clear([victim] + two)


## Two friends in the street, one shot with the real shotgun, the shooter gone. The other runs from the shot, and a fright
## ends a party for everybody in it (npc.gd _party_over): calm again, they are nobody's friend, and do not come back, however
## near. Only one who still is a friend, and within "friend_within", would have them up. The one down has three times a
## person's health, or they would be dead before the other is calm.
func _friend_back(nerve: float) -> Dictionary:
	_keep_up()
	var hurt: Node3D = null
	var friend: Node3D = null
	for go in 8:
		hurt = await _someone(Vector3(0, 0, 0), {"nerve": 0.5, "temper": 0.5, "party": "bh_street%d" % go})
		friend = await _someone(Vector3(1.2, 0, 0), {"nerve": nerve, "temper": 0.3, "party": "bh_street%d" % go})
		hurt.health = 300.0
		me.global_position = Vector3(0, FLOOR + 0.05, 3.9)
		await _wait(0.3)
		main.combat.shoot("base:shotgun", me.global_position + Vector3.UP * me.shot_height(), hurt.figure.parts["hips"].global_position, 1, [me.get_rid()])
		if hurt.downed and hurt.figure.opened.is_empty() and hurt.lost == "":
			break
		await _clear([hurt, friend])
	me.global_position = Vector3(0, FLOOR + 0.05, 140)
	if not is_instance_valid(hurt) or not hurt.downed:
		return {"ran": false, "calm": 0.0, "off": 999.0, "kin": false, "up": false, "most": 0}
	var ran: bool = friend.scared > 0.0
	var calm := -1.0
	var off := 0.0
	var kin := false
	var most := 0
	var t := 0.0
	while t < 20.0 and (calm < 0.0 or t < calm + 8.0) and is_instance_valid(hurt) and not hurt.dead and hurt.downed:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		most = maxi(most, _helpers(hurt))
		if calm < 0.0 and friend.scared <= 0.0:
			calm = t
			off = friend.global_position.distance_to(hurt.global_position)
			kin = friend.party != "" and friend.party == hurt.party
	var up: bool = is_instance_valid(hurt) and hurt.helped == 1 and not hurt.dead
	await _clear([hurt, friend])
	return {"ran": ran, "calm": calm, "off": off, "kin": kin, "up": up, "most": most}


## No verdict: what one step of twelve people lying downed costs, with every one of them asking in it and with none.
func _asking_costs() -> void:
	me.global_position = Vector3(0, FLOOR + 0.05, -40)      # (near them: the street clears away whoever is 150 m from every player, and the guest may have left)
	me.velocity = Vector3.ZERO
	var lying: Array = []
	for i in 12:
		lying.append(await _someone(Vector3(-60 + i * 4, 0, -60), {"nerve": 0.3, "temper": 0.3}))
	var street: Array = []
	for i in 80:                             # (a busy street's worth of people about, each looked at by whoever asks)
		var where := Vector3(-60 + (i % 20) * 3, FLOOR + 0.95, -90 - int(i / 20.0) * 3)
		street.append(main.spawn_entity({"id": KIND, "xform": Transform3D(Basis(), where), "path": [where], "transient": true}))
	await _wait(0.5)
	lying = lying.filter(func(w: Variant) -> bool: return is_instance_valid(w))      # (the street may have cleared one away by now)
	for who in lying:
		_blameless(who)
	await get_tree().physics_frame
	lying = lying.filter(func(w: Variant) -> bool: return is_instance_valid(w) and w.downed)
	if lying.is_empty() or lying[0].get("_ask_left") == null:
		print("BODYHEALTH      what asking costs: nobody asks again here")
		return
	var took: Array = []
	for how in ["nobody asking", "strangers asking", "friends asking"]:
		for who in lying:                    # (all of one party, and all of it lying there: each looks at everybody and finds nobody free)
			who.party = "bh_dozen" if how == "friends asking" else ""
		var from := Time.get_ticks_usec()
		for go in 200:
			for who in lying:
				who._ask_left = 100.0 if how == "nobody asking" else 0.0
				who._downed_step(0.0)
		took.append((Time.get_ticks_usec() - from) / 200.0)
	print("BODYHEALTH      %d lying downed among %d people: a step of them all is %.0f millionths of a second with nobody asking, %.0f with every one a stranger who asks in it, %.0f with every one asking for friends in it (%.0f each; each asks once a second, not all in one step)" % [lying.size(), get_tree().get_nodes_in_group("npcs").size(), took[0], took[1], took[2], (took[2] - took[0]) / lying.size()])
	await _clear(lying + street)


## The guest: each pair as it is on this machine, while the host has it named.
func _guest_partner() -> void:
	var waited := 0.0
	while (main.local_player() == null or not main.in_game) and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	if main.local_player() == null:
		get_tree().quit(1)
		return
	_stage()
	var seen := {}
	var t := 0.0
	while not Net.shared.get("bodyhealth_done", false) and t < 280.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		var pair: Array = Net.shared.get("bodyhealth_pair", [])
		if pair.size() == 3:
			var s: Dictionary = seen.get_or_add(pair[0], {"down": false, "knelt": false, "up": false})
			var v: Node = main.entities.get_node_or_null(str(pair[1]))
			var o: Node = main.entities.get_node_or_null(str(pair[2]))
			if v != null and o != null:
				s["down"] = s["down"] or v.downed
				s["knelt"] = s["knelt"] or o.pose == "kneel"
				s["up"] = s["up"] or (s["down"] and not v.downed and not v.limp and v.global_basis.y.y > 0.9)
		await _wait(0.05)
		t += 0.05
	print("BODYHEALTH_PARTNER guest: saw %s" % seen)
	var ok: bool = seen.get("gone", {}).values() == [true, true, true] and seen.get("nobody", {}).values() == [true, true, true] and seen.get("stays", {}).values() == [true, false, false]
	print("BODYHEALTH_PARTNER guest: %s" % ("PASS" if ok else "FAIL"))
	await _wait(3.0)
	get_tree().quit(0 if ok else 1)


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
		main.quit_quietly(1)
		return
	await _wait(3.0)
	_stage()
	var gid := int(guest.peer_id)
	me.global_position = Vector3(10, FLOOR + 1.0, 20)
	guest.teleport.rpc_id(gid, Vector3(0, FLOOR + 1.0, 20))
	await _wait(3.0)
	# The guest sees the same injured person go down and get back up.
	var lying: Node3D = await _someone(Vector3(-5, 0, 14), {"nerve": 0.5, "temper": 0.5})
	Net.share("bodyhealth_aided_npc", str(lying.name))
	_open_hip(lying)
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
	# Players laid open, the guest and then the host, each helped up by the other.
	await _open_player(guest, gid, me, false)
	await _open_player(me, 1, guest, false)
	await _open_player(guest, gid, me, true)
	await _whose_player(guest, gid, me)
	await _whose_knife(guest, gid, me)
	Net.share("bodyhealth_done", true)
	await _wait(1.0)
	print("BODYHEALTH: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(1.0)
	main.quit_quietly(0 if failed == 0 else 1)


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


## Host: 72 lays the guest open at the hip, then 71 knifes them with a cut that bleeds more than the open wound. Not
## helped, they bleed out by player 71: a knife's cut counts as a wound of its owner, like a limb off or an open hip
## (it went unrecorded until 2026-12-24, so the open wound's owner was blamed for the cut's blood).
func _whose_knife(who: Node3D, id: int, helper: Node3D) -> void:
	var said: Array = []
	Hooks.on("player_killed", func(info: Dictionary): said.append([int(info.get("id", 0)), int(info.get("by", 0))]))
	var back := 0.0
	while main.combat.is_dead(id) and back < 10.0:
		await _wait(0.2)
		back += 0.2
	main.combat.heal(id)
	await _wait(0.6)
	helper.global_position = who.global_position + Vector3(12.0, 0.3, 0.0)
	main.combat.health[id] = 150.0
	said.clear()
	_open_hip(who, 72)
	var open_rate: float = float(main.combat._bleed.get(id, 0.0))
	main.combat.damage(who, 1.0, 71, {"weapon": "base:knife", "bleeds": {"rate": open_rate + 10.0, "time": 30.0}})
	main.combat.health[id] = 2.0
	var t := 0.0
	while t < 6.0 and said.is_empty():
		await _wait(0.1)
		t += 0.1
	_say(said == [[id, 71]], "a knife's cut bleeds more than the open wound it came after: the guest bleeds out by player 71, the cutter (%s; open wound %.1f a second)" % [said, open_rate])
	await _wait(0.5)


## The guest's half: see itself downed and helped up, and a downed person in the street.
func _guest() -> void:
	var waited := 0.0
	while (main.local_player() == null or not main.in_game) and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	me = main.local_player()
	if me == null:
		get_tree().quit(1)
		return
	_stage()
	var own := multiplayer.get_unique_id()
	var saw_down := false
	var grounded := false
	var refused := false
	var crawl := 1.0
	var saw_npc := false
	var saw_npc_recovered := false
	var up_after := false
	var t := 0.0
	while t < 90.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		var aided_name := str(Net.shared.get("bodyhealth_aided_npc", ""))
		for n in get_tree().get_nodes_in_group("npcs"):
			if str(n.name) == aided_name:
				saw_npc = saw_npc or n.downed
				saw_npc_recovered = saw_npc and not n.downed and not n.dead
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
	var ok := saw_down and refused and crawl <= 0.5 and saw_npc and saw_npc_recovered and up_after and grounded and upright
	print("BODYHEALTH guest: saw the aided NPC down %s and back up alive %s" % [saw_npc, saw_npc_recovered])
	print("BODYHEALTH guest: saw itself down %s, its trigger refused %s, its pace %.2f m/s, a downed person seen %s, helped up %s" % [saw_down, refused, crawl, saw_npc, up_after])
	t = 0.0
	while not Net.shared.get("bodyhealth_done", false) and t < 60.0 and multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		opened = opened or main.combat.is_downed(own)
		died = died or (main.combat.is_dead(own) and not Net.shared.get("bodyhealth_whose", false))
		await _wait(0.1)
		t += 0.1
	print("BODYHEALTH guest: laid open, it saw itself down again %s, and dead %s" % [opened, died])
	ok = ok and opened and not died
	print("BODYHEALTH guest: %s" % ("PASS" if ok else "FAIL"))
	await _wait(3.0)
	get_tree().quit(0 if ok else 1)
