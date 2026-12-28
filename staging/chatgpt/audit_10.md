# Pack 10 · On-duty witness to a maiming

Private proposal on codex/audit-10, base `d7d33ff3828e02b9561018ffe04b768d0edfa41d`. In the disposable copy only, apply 05 police.patch (initial SHA-256 534D9DBADF0CCAF71B162B4EAEA7D20208C71EC938BE99EE41FF83DD1B605838), then 06 `c6ed27cb68b2bbd7c4db467dbce4298b9a456a7e` once. The updated 05 has byte-identical police.gd and 06 `d22969d737101d0302eee3ba100d297787580ee0` changes only tools/body_health.gd from that version. No separate gameplay commit under the staging rule. Prerequisite SHA-256 for core/npc.gd is 5BC9357EAA993ACAD59D6C215C5689096E7954E72F5F93CCE3AE0467C0ABC6BC and mods/base/scripts/police.gd is 7BFD0C3F88BB8087C72D7B69055595AD02AE3E140D30D8643B9FB45CEA298020. Apply `10.patch` after both. It also touches mods/base/people/reactions.json and tools/friend_hurt.gd.

**Shown.** Pistol hit, forearm_r severed, two base:officer humans 3 m apart, no party or personal tie. On the old code the angry witness received no event, had fear 0, anger 5 and relentless true. First renewal moved it 2.51 m closer, no call. First failure and verdict

```text
FRIENDHURT FAIL: witness reacts to the severed forearm while pursuing
FRIENDHURT: FAIL (3)
```

A low-nerve response was blocked before pursuit could even clear it. A new cut or opening now reaches an angry human police witness through the existing sight and friend path. Party or People.knows wins over affiliation. The partner event uses friend_hurt's 12 m, 8 s cooldown, nerve below 0.3 and 4 s call. Ordinary gunfire still leaves the unit on task. A temporary flag protects this fear during pursuit updates. It expires with scared.

**After.** Witness 91002, nerve 0.1, received [partner_maimed, flee, police]. Fear 8.651 s, anger 0 and relentless false through 17 renewals. One call about peer 1, 44.37 m away. Tick 18 restored anger 5, relentless true and 10.39 m closed in two seconds. With a guest, fear 10.895 s and 21 held updates. FRIENDHURT guest: PASS witness moved 56.43 m away and 41.40 m back. High nerve, wall, android and unrelated civilian controls passed. The first fixture let the target die and held a freed callback reference. Fixed the fixture by disarming the pair and retaining IDs. A separate open hip case exposed a rescue conflict. The closest fleeing witness was assigned, broke off and left 8 HP/s bleed. Skipping that witness let a calm officer kneel and stop the drain. The patient was up after 4 s with bleed 0 and the unmodified roster witness still fleeing. FRIENDHURT: PASS and FRIENDHURT_GUEST: PASS in 37 and 44 s.

**Check.** Private profiles, port 25900, `godot --headless --path . -- --port=25900 --host --dump=8` first. LOAD fixed=311 roaming=77, exit 0. Direct unmodified entries friend_hurt, friend_hurt_guest, mood, wanted (host only) and policeguns all PASS including both named guest verdicts. Negative --friend-partner --friend-break=blind gave FRIENDHURT: FAIL (3), no fear or call, as intended. Add `--friend-partner` to the catalog friend_hurt host and to both ends of friend_hurt_guest for these two focused cases. Register separately. Limits 180 / 200 s. Logs under the worker's staging/chatgpt/.test in before, after, medic, verified, stock and blind.

**Keep 656 open.** Unconfigured officers have fixed nerve 0.5. For this event alone I reused the existing pedestrian nerve span and roster draw, retaining explicit overrides and mood. This is a candidate tuning choice. No new percentages or fictional personal ties. People.roster_pick supplies nonresident IDs while People.knows requires two residents. Drawing real personal connections and giving them greater weight needs an identity and tuning decision outside this patch. The exercise used on-foot crew with explicit half-second manager calls, a live player attacker and replicated motion. Vehicle remounts, NPC-attacker calls, drawn animation and first historical regression were not established.

## Proposed diff

```diff
--- a/core/npc.gd
+++ b/core/npc.gd
@@ -90,7 +90,14 @@
 var run_speed := 4.5
 var flees := true             # runs from gunfire ("flees": false in the data file for someone who does not)
 var sees_harm := 14.0         # metres: somebody killed or run down this near, in plain sight, frightens them as a shot does ("sees_harm"; 0 = never; scaled by nerve)
-var scared := 0.0             # seconds left running away
+var scared := 0.0:             # seconds left running away
+	set(value):
+		scared = value
+		if value <= 0.0:
+			partner_fright = false
+var police_roster := false
+var partner_fright := false    # only the witnessed injury interrupts pursuit orders
+var _partner_nerve := -1.0
 var _danger := Vector3.ZERO
 var _haven = null             # while frightened: a place to make for first (see make_for); null when there is none
 var figure: Node3D            # the modelled body, if the data file names one ("figure": "base:person")
@@ -440,6 +447,12 @@
 	health = float(def.get("health", 100.0))
 	full_health = health
 	robot = Robot.of(def)
+	police_roster = robot.is_empty() and def.get("roster", "") == "police"
+	# A roster without a nerve span otherwise gets the same 0.5 for everyone.
+	# Draw as for a pedestrian only for this check. Keep ordinary combat and shock unchanged.
+	if police_roster and not data.has("nerve") and not def.has("nerve"):
+		var span = Mods.defs.get("base:pedestrian", {}).get("nerve")
+		_partner_nerve = _span(span, 1.0 - (Figure.number_for(pick, "nerve") % 1000) / 999.0)
 	corpse_time = float(def.get("corpse_time", 20.0))
 	run_speed = float(def.get("run_speed", 4.5))
 	flees = bool(def.get("flees", true))
@@ -933,7 +946,7 @@
 ## them and use what they fight with, unless `hold_fire` is set. Call it again to keep
 ## them at it; calm() calls them off.
 func go_after(peer: int, seconds: float = 20.0) -> void:
-	if dead or legless:
+	if dead or legless or (partner_fright and scared > 0.0):
 		return
 	if angry <= 0.0 or foe != peer:
 		Hooks.emit("npc_angry", {"entity": self, "at": peer})
@@ -1979,6 +1992,8 @@
 func hear_shot(from: Vector3, radius: float, by: int = 0, missed_by: float = 0.0) -> void:
 	if not multiplayer.is_server() or dead or (freeze and aboard == "" and not sitting) or holder != 0:
 		return
+	if partner_fright and scared > 0.0:
+		return
 	_why = "shot"
 	var away := global_position.distance_to(from)
 	if by != 0:
@@ -2193,6 +2208,7 @@
 			parries += 1
 			Hooks.emit("npc_blocked", {"entity": self, "by": by, "amount": amount, "took": took})
 			amount = took
+	var maimed := false
 	var core_stop := false
 	var struck := ""                     # the part it struck, for the medical history (item 434)
 	if not robot.is_empty():
@@ -2208,7 +2224,9 @@
 			if info.get("blast", false):
 				_up_grace = maxf(_up_grace, .2)  # brace against the blast impulse
 	if figure and info.has("at") and combat_here != null:
+		var opened_before := int(figure.opened.size())
 		var r: Dictionary = combat_here.hit_body(self, figure, _wear, amount, info)
+		maimed = not r["cut"].is_empty() or figure.opened.size() > opened_before
 		if not robot.is_empty() and multiplayer.is_server() and not dead:
 			var rh := Robot.on_hit(self, str(r.get("part", "")), float(r["amount"]))
 			r["amount"] = rh["amount"]
@@ -2269,7 +2287,7 @@
 			Mood.regard_by(self, by, "hurt")
 	if multiplayer.is_server() and robot.is_empty() and not info.has("blocked") and (by != 0 or by_who != 0):
 		# (before the crowd's alarm and a death's: those who know them answer as friends, not as bystanders)
-		_tell_friend_hurt(by, by_who, info["by_body"] if info.get("by_body") is Node3D else null)
+		_tell_friend_hurt(by, by_who, info["by_body"] if info.get("by_body") is Node3D else null, maimed)
 	if by_hand and (by != 0 or info.get("by_body") is Node3D) and multiplayer.is_server() and not crowd_blind:
 		_crowd_alarm(by)           # (a person's blow: by 0, so they watch and nobody calls about a player)
 	var shocked := false
@@ -2296,7 +2314,7 @@
 ## clear line ("sight"), on their feet and not already fighting, fleeing or helping, answers from the
 ## table, once each "again_after" seconds for the same doer: the player `by`, or the person `doer`
 ## (`by_who` their number). Made fault --friend-break=blind: nobody is told.
-func _tell_friend_hurt(by: int, by_who: int, doer: Node3D) -> void:
+func _tell_friend_hurt(by: int, by_who: int, doer: Node3D, maimed := false) -> void:
 	if Reactions.break_friend:
 		return
 	var space := get_world_3d().direct_space_state
@@ -2305,33 +2323,42 @@
 	for other in get_tree().get_nodes_in_group("npcs"):
 		if other == self or other == doer or other.dead or other.downed or other.legless or other.knocked > 0.0 or other.holder != 0 or other.aboard != "" or other.sitting:
 			continue
-		if other.angry > 0.0 or other.scared > 0.0 or other.hands_up > 0.0 or other._helping != null or not other.robot.is_empty():
+		var force: bool = police_roster and other.police_roster
+		var partner := force and maimed
+		if (other.angry > 0.0 and not partner) or other.scared > 0.0 or other.hands_up > 0.0 or other._helping != null or not other.robot.is_empty():
 			continue
-		var ev := Reactions.event("friend_hurt", other._kind_reactions)
+		var event := "partner_maimed" if partner else "friend_hurt"
+		var ev := Reactions.event(event, other._kind_reactions)
 		if ev.is_empty() or other.global_position.distance_to(global_position) > float(ev.get("within", 12.0)):
 			continue
 		var knows: String = "party" if party != "" and other.party == party else People.knows(person, other.person)
-		if knows == "" or now - float(other._friend_said.get(key, -INF)) < float(ev.get("again_after", 8.0)):
+		if knows == "" and force:
+			knows = "police"
+		var heard := event + key if partner else key
+		if knows == "" or now - float(other._friend_said.get(heard, -INF)) < float(ev.get("again_after", 8.0)):
 			continue
 		if bool(ev.get("sight", true)):
 			var q := PhysicsRayQueryParameters3D.create(other.global_position + Vector3.UP * 0.7, global_position + Vector3.UP * 0.3, 1, [get_rid(), other.get_rid()])
 			var hit := space.intersect_ray(q)
 			if not hit.is_empty() and hit.collider is StaticBody3D:
 				continue
-		other._friend_said[key] = now
-		other.friend_hurt(self, knows, by, by_who, doer)
+		other._friend_said[heard] = now
+		other.friend_hurt(self, knows, by, by_who, doer, event)


 ## Told one they know (`knows`) was hurt by the player `by` or the person `doer`: the first answer of
 ## the table they fit. `draw` and `fight` go for the doer; `flee` runs from them (and `calls` the police
 ## about a player; a call about a person waits for the police's design); `help` goes to the one hurt and
 ## kneels by them (_help_step). Event person_reacted {entity, event, do, by, by_who}.
-func friend_hurt(victim: Node3D, knows: String, by: int, by_who: int, doer: Node3D) -> void:
+func friend_hurt(victim: Node3D, knows: String, by: int, by_who: int, doer: Node3D, event := "friend_hurt") -> void:
 	var share := (Figure.number_for(person, "share") % 1000) / 999.0
 	var facts := {"nerve": felt_nerve(), "temper": felt_temper(), "fighter": fighter, "armed": carries != "", "manner": manner, "trait": traits(),
 		"sitting": sitting, "aboard": aboard != "", "share": share, "knows": knows,
 		"hour": float(Rules.get_value("base:time_of_day", 12.0))}
-	var row := Reactions.answer("friend_hurt", facts, _kind_reactions)
+	var partner := event == "partner_maimed"
+	if partner and _partner_nerve >= 0.0:
+		facts.nerve = clampf(_partner_nerve + kept.x, 0.0, 1.0)
+	var row := Reactions.answer(event, facts, _kind_reactions)
 	if row.is_empty():
 		return
 	var answer := str(row.get("do", "nothing"))
@@ -2343,7 +2370,7 @@
 		who = null
 	if (answer == "draw" or answer == "fight") and (who == null or not bool(Rules.get_value("base:fight_back", true))):
 		answer = "help"
-	if answer == "flee" and (not flees or who == null):
+	if answer == "flee" and ((not flees and not partner) or who == null):
 		answer = "help"
 	friend_answer = answer
 	sleeping = false
@@ -2363,8 +2390,11 @@
 				go_after_body(who, secs)
 			reaction = "joined"
 		"flee":
+			if partner:
+				_calm()
+				partner_fright = true
 			Hooks.emit("npc_scared", {"entity": self, "from": who.global_position})
-			scared = randf_range(6.0, 9.0) * (1.5 - nerve)
+			scared = randf_range(6.0, 9.0) * (1.5 - (float(facts.nerve) if partner else nerve))
 			_danger = who.global_position
 			_haven = null
 			watching = 0.0
@@ -2379,7 +2409,7 @@
 			_help_friend = true
 			_help_left = _span(row.get("secs", [8, 12]), share)
 			watching = 0.0
-	Hooks.emit("person_reacted", {"entity": self, "event": "friend_hurt", "do": answer, "by": by, "by_who": by_who, "about": victim, "knows": knows})
+	Hooks.emit("person_reacted", {"entity": self, "event": event, "do": answer, "by": by, "by_who": by_who, "about": victim, "knows": knows})


 ## What a blow would cost them through their guard (P65): `amount` if it is not blocked.
@@ -3301,7 +3331,7 @@
 	var best: Node3D = null
 	var best_d := within * within
 	for o in get_tree().get_nodes_in_group("npcs"):
-		if o == self or o.dead or o.downed or o.knocked > 0.0 or o.angry > 0.0 or o.holder != 0 or o.aboard != "" or o._helping != null:
+		if o == self or o.dead or o.downed or o.knocked > 0.0 or o.angry > 0.0 or o.partner_fright or o.holder != 0 or o.aboard != "" or o._helping != null:
 			continue
 		var friend: bool = (party != "" and o.party == party) or (officer and (o.has_meta("police_unit") or str(o.def_id).contains("officer")))
 		var dd: float = o.global_position.distance_squared_to(global_position)
--- a/mods/base/scripts/police.gd
+++ b/mods/base/scripts/police.gd
@@ -949,7 +949,7 @@
 			o.hold_fire = not may_shoot(u["target"])
 			if not u.get("roadblock", false) or u.get("met", false):     # (a roadblock's crew stand by it until their quarry comes,
 				o.go_after(u["target"], 5.0)
-			else:                                                       # and the others' gunfire does not send them running)
+			elif not o.partner_fright:     # gunfire alone does not scatter a roadblock
 				o.scared = 0.0
 		if car_ok:
 			car.siren = true
--- a/mods/base/people/reactions.json
+++ b/mods/base/people/reactions.json
@@ -9,6 +9,12 @@
         { "do": "flee",     "nerve_below": 0.75, "calls": 8 },
         { "do": "word",     "temper_from": 0.6, "words": ["Put that away.", "Go on, then."] },
         { "do": "back_off", "secs": [4, 6] }
+      ]
+    },
+    "partner_maimed": {
+      "within": 12, "sight": true, "again_after": 8,
+      "answers": [
+        { "do": "flee", "nerve_below": 0.3, "calls": 4 }
       ]
     },
     "friend_hurt": {
--- a/tools/friend_hurt.gd
+++ b/tools/friend_hurt.gd
@@ -55,6 +55,9 @@
 	var peer := int(me.peer_id)
 	me.global_position = _on(Vector3(0, 0, 5), 1.0)
 	await _wait(0.5)
+	if "--friend-partner" in OS.get_cmdline_user_args():
+		await _partner(peer, guest)
+		return
 	var said: Array = []
 	Hooks.on("person_reacted", func(i): if str(i.get("event", "")) == "friend_hurt": said.append(i))

@@ -232,6 +235,9 @@
 		get_tree().quit()
 		return
 	_stage()
+	if "--friend-partner" in OS.get_cmdline_user_args():
+		await _partner_guest()
+		return
 	var knelt := false
 	var t := 0.0
 	while t < 60.0 and not knelt:
@@ -291,3 +297,116 @@

 func _wait(seconds: float) -> void:
 	await get_tree().create_timer(seconds).timeout
+
+
+# --friend-partner, with --friendhurt or --friendhurt=guest. Give the real
+# unit manager an on-foot crew and a live target on this check's isolated floor.
+func _partner(peer: int, guest: Node3D) -> void:
+	var cops: Node = Hooks.get_node_or_null("base_police")
+	cops.set_physics_process(false) # tick its unit manager explicitly every half second
+	me.global_position = _on(Vector3(0, 0, 18), 0.1)
+	if guest != null:
+		guest.teleport.rpc_id(int(guest.peer_id), _on(Vector3(10, 0, -2), 0.1))
+	_wall(_on(Vector3(-3, 0, 0), 1.5), Vector3(0.4, 3, 3))
+	var v := await _someone(Vector3.ZERO, {"pick": 91001, "id": "base:officer", "armed": false, "fighter": false})
+	var w := await _someone(Vector3(3, 0, 0), {"pick": 91002, "id": "base:officer", "nerve": 0.1, "armed": false})
+	var brave := await _someone(Vector3(0, 0, -4), {"pick": 91003, "id": "base:officer", "nerve": 0.9})
+	var blind := await _someone(Vector3(-6, 0, 0), {"pick": 91004, "id": "base:officer", "nerve": 0.1})
+	var bot := await _someone(Vector3(0, 0, 5), {"pick": 91005, "id": "base:android_officer", "nerve": 0.1})
+	var civilian := await _someone(Vector3(4, 0, 4), {"pick": 91006, "nerve": 0.1})
+	await _wait(0.6)
+	var seen := []
+	var calls := []
+	var cuts := []
+	var victim_id := v.get_instance_id()
+	var witness_id := w.get_instance_id()
+	Hooks.on("limb_severed", func(i): if i.entity.get_instance_id() == victim_id: cuts.append(i.part))
+	Hooks.on("crowd_called", func(i): if i.entity.get_instance_id() == witness_id: calls.append(i.by))
+	Hooks.on("person_reacted", func(i): if i.entity.get_instance_id() == witness_id: seen.append([i.event, i.get("do"), i.get("knows")]))
+	var crew := [w, brave, blind, bot]
+	for o in crew:
+		o.set_meta("police_unit", true)
+	cops.heat[peer] = float(cops.response.level_at[0]) + 0.5
+	cops.units.append({"node": null, "crew_in": 0, "crew": crew, "target": peer, "idle": 0.0})
+	cops._manage_units(main, 0.0)
+	w.hear_shot(me.global_position, 40.0, peer)
+	_say(w.angry > 0.0 and w.relentless and w.scared <= 0.0, "ordinary gunfire leaves the pursuing officer on task")
+	var at: Vector3 = v.figure.parts["forearm_r"].global_position
+	v.hurt(34.0, peer, {"weapon": "base:pistol", "at": at, "dir": Vector3.FORWARD})
+	var fright := float(w.scared)
+	var start := w.global_position
+	print("PARTNER cut=", cuts, " roster=", w.def_id, " party=", w.party, " ties=", preload("res://core/people.gd").knows(v.person, w.person), " seen=", seen, " fear=", fright, " angry=", w.angry, " relentless=", w.relentless)
+	_say(cuts.has("forearm_r") and seen == [["partner_maimed", "flee", "police"]] and fright > 0.0 and w.angry == 0 and not w.relentless, "witness reacts to the severed forearm while pursuing")
+	_say(brave.scared <= 0 and brave.relentless and blind.scared <= 0 and blind.relentless and bot.scared <= 0 and bot.relentless and civilian.friend_answer == "", "high nerve, wall, android and unrelated civilian controls")
+	# Leave only the witness in pursuit. Do not let another officer reach and arrest the target.
+	for o in [brave, blind, bot]:
+		o.calm()
+	cops.units[0]["crew"] = [w]
+	Net.share("partner_witness", [str(w.name), start, me.global_position])
+	var held := 0
+	var far := 0.0
+	var resumed := false
+	for tick in 32:
+		await _wait(0.5)
+		var before := float(w.scared)
+		cops.heat[peer] = float(cops.response.level_at[0]) + 0.5
+		cops._manage_units(main, 0.0)
+		var away := w.global_position.distance_to(me.global_position) - start.distance_to(me.global_position)
+		far = maxf(far, away)
+		if tick < 3 or before <= 0:
+			print("PARTNER tick=", tick + 1, " before=", before, " after=", w.scared, " angry=", w.angry, " relentless=", w.relentless, " away=", away)
+		if before > 0 and w.scared == before and w.angry <= 0 and not w.relentless:
+			held += 1
+		if before <= 0:
+			resumed = w.angry > 0 and w.foe == peer and w.relentless
+			break
+	await _wait(2.0)
+	var back := far + start.distance_to(me.global_position) - w.global_position.distance_to(me.global_position)
+	_say(held >= 3 and far > 2.0 and calls == [peer], "pursuit ticks held %d, moved %.2f m away, calls %s" % [held, far, calls])
+	_say(resumed and back > 1.0, "pursuit resumed, closed %.2f m" % back)
+	cops.units.clear()
+	cops.heat.clear()
+	await _clear([v, w, brave, blind, bot, civilian])
+	# An opened hip downs a second partner, with no missing limb. Aid must still bind it.
+	var patient := await _someone(Vector3(25, 0, 0), {"nerve": 0.5, "temper": 0.5, "pick": 91007, "id": "base:officer"})
+	var pick := 91008
+	# Use a real roster draw for this witness, without a test override.
+	for entry in range(pick, pick + 100):
+		var person := preload("res://core/people.gd").roster_pick(entry, "police")
+		if preload("res://core/figure.gd").number_for(person, "nerve") % 1000 > 900:
+			pick = entry
+			break
+	var helper := await _someone(Vector3(28, 0, 0), {"pick": pick, "id": "base:officer"})
+	var medic := await _someone(Vector3(21, 0, 0), {"pick": 91111, "id": "base:officer", "nerve": 0.9})
+	patient.health = 100
+	helper.go_after(peer, 5.0)
+	var hip: Vector3 = patient.figure.parts["hips"].global_position
+	patient.hurt(72.0, peer, {"weapon": "base:shotgun", "at":hip, "dir":Vector3.FORWARD, "opens":true, "blow":{}})
+	print("PARTNER open player_alive=", not me.dead, " roster=", helper.person, " nerve=", helper.nerve, " answer=", helper.friend_answer)
+	var down := bool(patient.downed)
+	var assigned: bool = medic._helping == patient and helper._helping == null
+	print("PARTNER medic assigned=", assigned, " fleeing assigned=", helper._helping == patient)
+	await _wait(4.0)
+	var aided: bool = assigned and not patient.dead and not patient.downed
+	_say(patient.figure.opened.has("hips") and down and aided and patient.bleed == 0.0 and not patient.downed and helper.scared > 0, "open wound seen and aid preserved (down %s, aided %s, bleed %.2f, fear %.2f)" % [down, aided, patient.bleed, helper.scared])
+	Net.share("partner_done", true)
+	await _wait(1.0)
+	_end()
+
+
+func _partner_guest() -> void:
+	var out := 0.0
+	var back := 0.0
+	for frame in 3600:
+		await get_tree().physics_frame
+		var rec: Array = Net.shared.get("partner_witness", [])
+		if not rec.is_empty():
+			for o in get_tree().get_nodes_in_group("npcs"):
+				if str(o.name) == str(rec[0]):
+					var away: float = o.global_position.distance_to(rec[2]) - Vector3(rec[1]).distance_to(rec[2])
+					out = maxf(out, away)
+					back = maxf(back, out - away)
+		if Net.shared.get("partner_done", false):
+			break
+	print("FRIENDHURT guest: %s witness moved %.2f m away and %.2f m back" % ["PASS" if out > 2.0 and back > 1.0 else "FAIL", out, back])
+	get_tree().quit()
```
