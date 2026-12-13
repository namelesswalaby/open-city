extends Node
## Check: people walk out together (docs/people.md Job 3; hours/people.json "together" and
## "party_size", core/people.gd knows, mods/base/scripts/people.gd party_for, ambient.gd _put_party,
## core/npc.gd _party_step, _talk_step, _party_over).
##     -- --host --together [--port=N]
## In the town at 13:00 with the share forced to 1: parties are put out, every member knows their
## leader; over 60 s of walking no member is more than 2.5 m from their place's leader, nor in the
## lanes while the leader is not (crossing); leaders stop to talk, the others stand facing them in
## the "talk" pose; a shot scatters a party (the party word gone from each) and nobody is stuck 10 s
## later; at share 0 nobody new is put out in a party, and the walkers wanted are still all there
## (parties count within the Pedestrians rule).
##     -- --host --together=guest   with   -- --join=127.0.0.1 --together=guest   beside it
## The same, the host sending the guest where it has each member: the guest must have each within a
## metre (TOGETHER guest: PASS). Made faults: --together-break=alone (nobody put out together),
## --together-break=apart (followers walk their own way) and --together-break=meant (a follower's own
## hurry is taken for a blow): TOGETHER: FAIL.

const People := preload("res://core/people.gd")
const NEAR := 2.5

var main: Node
var city: Node
var ambient: Node
var failed := 0
var tag := "TOGETHER"
var g_ok := 0
var g_all := 0
var g_worst := 0.0


func run(m: Node, mode: String = "") -> void:
	main = m
	if mode == "guest":
		Net.no_capture = true
		tag = "TOGETHER_GUEST"
		if not multiplayer.is_server():
			await _guest()
			return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	ambient = Hooks.get_node_or_null("base_ambient")
	if ambient == null:
		_say(false, "no ambient script")
		_end()
		return
	var me: Node3D = main.local_player()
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
	ambient.together_force = 1.0
	# 1. parties put out, each member one their leader knows
	await _wait(20.0)
	var parties := _parties()
	var behind: Array = ambient.walkers.filter(func(w): return w.has("lead") and is_instance_valid(w["node"]))
	print("TOGETHER: %d walkers put out behind a leader still out, %d of them with their party word, %d with their leader still out, %d scattered" % [behind.size(),
		behind.filter(func(w): return w["node"].party != "").size(), behind.filter(func(w): return is_instance_valid(w["lead"])).size(), behind.filter(func(w): return w["node"].party_scattered > 0).size()])
	var members := 0
	var known := 0
	var kinds := {}
	for word in parties:
		for f in parties[word]["followers"]:
			members += 1
			var k := People.knows(int(parties[word]["leader"].person), int(f.person))
			if k != "":
				known += 1
				kinds[k] = int(kinds.get(k, 0)) + 1
	_say(parties.size() >= 2, "at 13:00 with the share at 1, %d parties are out (%d put out so far; %d walkers, %d wanted)" % [parties.size(), int(ambient.stats.get("parties_put", 0)),ambient.walkers.size(), int(ambient.stats.get("walkers_wanted", 0))])
	_say(members > 0 and known == members, "every one following knows their leader: %d of %d (%s)" % [known, members, str(kinds)])
	# 2. 60 s walking: each kept near; leaders stop to talk, the others face them
	var n := 0
	for word in parties:
		if n % 2 == 0 and is_instance_valid(parties[word]["leader"]):
			parties[word]["leader"]._talk_next = 3.0 + n          # (some stops soon, not in a minute or more)
		n += 1
	var looks := 0
	var far := 0
	var worst := 0.0
	var lanes := 0
	var far_doing := {}             # what a follower far from the leader was doing, each look
	var talks := 0
	var faced := 0
	var talk_looks := 0
	var t := 0.0
	var walked_from := {}
	for word in parties:
		if is_instance_valid(parties[word]["leader"]):
			walked_from[parties[word]["leader"]] = parties[word]["leader"].walked
	while t < 60.0:
		await _wait(0.5)
		t += 0.5
		var sent: Array = []
		for word in parties:
			var lead = parties[word]["leader"]
			if not is_instance_valid(lead) or lead.dead or lead.party != word:
				continue
			for f in parties[word]["followers"]:
				if not is_instance_valid(f) or f.dead or f.party != word:
					continue
				looks += 1
				var d: float = Vector2(f.global_position.x - lead.global_position.x, f.global_position.z - lead.global_position.z).length()
				worst = maxf(worst, d)
				if d > NEAR:
					far += 1
					var doing := "sat" if f.seat != "" or f.sitting else "errand" if not f.errand.is_empty() else "down" if f.knocked > 0.0 else "scared" if f.scared > 0.0 else "angry" if f.angry > 0.0 else "watching" if f.watching > 0.0 else "aside" if f._aside_left > 0.0 else "leader ran" if lead.scared > 0.0 else "stuck" if f._party_stuck > 0.5 else "walking"
					far_doing[doing] = int(far_doing.get(doing, 0)) + 1
				var feet := Vector3.DOWN * 0.95
				if city.in_lanes(f.global_position + feet) and not city.in_lanes(lead.global_position + feet):
					lanes += 1
				if lead.talking > 0.0 and d < 1.2:
					talk_looks += 1
					var look: Vector3 = lead.global_position - f.global_position
					var facing := Vector3(sin(f.rotation.y), 0, cos(f.rotation.y))
					var still: bool = Vector2(f.linear_velocity.x, f.linear_velocity.z).length() < 0.3 and Vector2(lead.linear_velocity.x, lead.linear_velocity.z).length() < 0.3
					if still and f.pose == "talk" and lead.pose == "talk" and facing.dot(Vector3(look.x, 0, look.z).normalized()) > 0.5:
						faced += 1
				sent.append([str(f.get_path()), f.global_position])
			sent.append([str(lead.get_path()), lead.global_position])
			if lead.talking > 0.0:
				talks += 1
		if guest != null and not sent.is_empty():
			_seen.rpc(sent)
	var moved := 0.0
	for lead in walked_from:
		if is_instance_valid(lead):
			moved += lead.walked - float(walked_from[lead])
	var followed := 0
	var lost := 0
	for word in parties:
		for f in parties[word]["followers"]:
			if is_instance_valid(f) and not f.dead:
				followed += 1
				if f.stats_lost > 0:
					lost += 1
	_say(followed > 0 and float(lost) / followed <= 0.1, "lost their leader over the 60 s (the party over for them): %d of %d (10%% at most)" % [lost, followed])
	_say(looks >= 40, "%d looks at a follower beside a leader over 60 s (40 wanted); the leaders walked %.0f m in all" % [looks, moved])
	_say(looks > 0 and float(far) / looks <= 0.03, "kept together: %d of %d looks more than %.1f m from the leader (3%% at most), the farthest %.1f m; far and: %s" % [far, looks, NEAR, worst, str(far_doing)])
	_say(looks > 0 and float(lanes) / looks <= 0.02, "out of the lanes: %d of %d looks in them with the leader not (2%% at most)" % [lanes, looks])
	_say(talk_looks > 0 and float(faced) / talk_looks >= 0.6, "they stop to talk: %d looks at a leader talking, %d of %d at a follower stood facing them in the talk pose (60%% wanted)" % [talks, faced, talk_looks])
	# 2b. one who falls behind hurries to catch up and keeps their feet (Iteration 669: their own
	# hurry, 2.2 times their pace, was taken for a blow and threw them down)
	var late: Node3D = null
	var late_lead: Node3D = null
	for word in parties:
		var lead2 = parties[word]["leader"]
		for f in parties[word]["followers"]:
			if late == null and is_instance_valid(lead2) and is_instance_valid(f) and not f.dead and f.party_leader == lead2 and f.knocked <= 0.0 and lead2.knocked <= 0.0 and lead2.scared <= 0.0 and f.seat == "":
				late = f
				late_lead = lead2
	if late == null:
		_say(false, "a follower left to put behind their leader")
	else:
		var back := Vector3(late_lead.linear_velocity.x, 0, late_lead.linear_velocity.z)
		back = -back.normalized() if back.length() > 0.2 else Vector3(-sin(late_lead.rotation.y), 0, -cos(late_lead.rotation.y))
		late.global_position = late_lead.global_position + back * 6.0
		late.linear_velocity = Vector3.ZERO
		var down := 0.0
		var top_seen := 0.0
		for i in 40:
			await _wait(0.1)
			if not is_instance_valid(late):
				break
			down = maxf(down, late.knocked)
			top_seen = maxf(top_seen, Vector2(late.linear_velocity.x, late.linear_velocity.z).length())
		_say(is_instance_valid(late) and down <= 0.0 and top_seen > late.walk_speed + 1.5, "one put 6 m behind their leader hurries (%.1f m/s seen, their walk %.1f) and keeps their feet (down for %.1f s)" % [top_seen, late.walk_speed if is_instance_valid(late) else 0.0, down])
	# 3. a shot scatters a party, and nobody is stuck after
	var hit: Array = []
	var best := INF
	for word in parties:
		var lead = parties[word]["leader"]
		if not is_instance_valid(lead) or lead.dead or lead.party != word:
			continue
		var all: Array = [lead] + parties[word]["followers"].filter(func(f): return is_instance_valid(f) and f.party == word and not f.dead)
		var dm: float = lead.global_position.distance_to(me.global_position)
		if all.size() >= 2 and dm < best:
			best = dm
			hit = all
	if hit.is_empty():
		_say(false, "a party left to shoot near")
	else:
		var from: Vector3 = hit[0].global_position + Vector3(4, 0, 0)
		for p in hit:
			p.hear_shot(from, 40.0, 1)
		await _wait(0.5)
		var over := hit.filter(func(p): return p.party == "" and p.party_leader == null)
		var ran := hit.filter(func(p): return p.scared > 0.0)
		_say(over.size() == hit.size() and ran.size() > 0, "a shot 4 m off: the party is over for %d of %d, %d ran" % [over.size(), hit.size(), ran.size()])
		await _wait(10.0)
		var was := {}
		for p in hit:
			if is_instance_valid(p):
				was[p] = p.walked
		await _wait(5.0)
		var stuck := 0
		var line := []
		for p in was:
			if is_instance_valid(p) and not p.dead:
				var w: float = p.walked - float(was[p])
				line.append("%.1f" % w)
				if w < 1.0 and not p.arrived:
					stuck += 1
		_say(stuck == 0, "10 s after, nobody stuck: walked %s m over the next 5 s" % ", ".join(line))
	# 4. share 0: nobody new in a party, and the streets still as full
	ambient.together_force = 0.0
	var old := {}
	for w in ambient.walkers:
		if is_instance_valid(w["node"]):
			old[w["node"]] = true
	for w in ambient.walkers.duplicate():
		if is_instance_valid(w["node"]) and w["node"].global_position.distance_to(me.global_position) > 60.0:
			ambient.walkers.erase(w)
			w["node"].queue_free()
	await _wait(15.0)
	var fresh := 0
	var in_party := 0
	for w in ambient.walkers:
		if is_instance_valid(w["node"]) and not old.has(w["node"]):
			fresh += 1
			if w["node"].party != "":
				in_party += 1
	_say(fresh >= 5 and in_party == 0, "at share 0, %d put out new, %d of them in a party" % [fresh, in_party])
	var wanted := int(ambient.stats.get("walkers_wanted", 0))
	_say(ambient.walkers.size() <= wanted, "the Pedestrians rule holds: %d walkers out, %d wanted" % [ambient.walkers.size(), wanted])
	if guest != null:
		_done.rpc()
		await _wait(3.0)
	_end()


## The parties out now: word -> {leader, followers}.
func _parties() -> Dictionary:
	var out := {}
	for w in ambient.walkers:
		var node: Node = w["node"]
		if not is_instance_valid(node) or node.party == "" or not is_instance_valid(w.get("lead")):
			continue                 # (the keeper's record of who was put out behind whom, not the follower's own)
		if not out.has(node.party):
			out[node.party] = {"leader": w["lead"], "followers": []}
		out[node.party]["followers"].append(node)
	return out


@rpc("authority", "call_remote", "reliable")
func _seen(list: Array) -> void:
	for one in list:
		var n: Node3D = get_node_or_null(NodePath(str(one[0])))
		g_all += 1
		if n == null:
			continue
		var d := n.global_position.distance_to(one[1])
		g_worst = maxf(g_worst, d)
		if d <= 1.0:
			g_ok += 1


var _finished := false
@rpc("authority", "call_remote", "reliable")
func _done() -> void:
	_finished = true


## The guest's half: the host says where it has each member of a party; the guest's copy of each
## must be within a metre.
func _guest() -> void:
	var t := 0.0
	while not _finished and t < 200.0:
		await _wait(0.5)
		t += 0.5
	var ok := g_all >= 40 and float(g_ok) / g_all >= 0.95
	print("TOGETHER guest %s: %d of %d places of a party's people within 1 m on the guest (95%% wanted), the farthest %.2f m" % ["ok" if ok else "FAIL", g_ok, g_all, g_worst])
	print("TOGETHER guest: %s" % ("PASS" if ok else "FAIL"))
	await _wait(2.0)
	get_tree().quit()


func _end() -> void:
	print("%s: %s" % [tag, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	main.quit_quietly()


func _say(ok: bool, what: String) -> void:
	print("TOGETHER %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
