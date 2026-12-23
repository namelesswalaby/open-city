extends Node
## Check: the limb a shot takes off is the limb it was seen to hit. Headless, with the drawn bodies built:
##     -- --host --limbhit --draw-bodies --port=N               the host (waits up to 60 s for a guest)
##     -- --join=127.0.0.1 --limbhit --draw-bodies --port=N     the guest, beside it: it fires at what IT sees
##     -- --host --limbhit --limbhit-solo --draw-bodies         the host alone
##     -- ... --limbhit-break=old                               made fault: the part nearest the hit on the hidden old model, as before
##     -- --host --limbhit --limbhit-tally --draw-bodies        the same seeded shots under today's rule and two others, on
##                                                       people alike in everything: hits, health lost, deaths, and what a blast into a crowd costs
## Struck: the first triangle of the drawn body on the shot's line, worked out here from the meshes
## (tools/limb_match.gd, _drawn), whatever the figure says. Removed: the first part cut from the figure, and
## the piece that then lies in the world. A shot at the trunk must take nothing off.
## The table is struck -> removed, for each way of standing. The last line is LIMBHIT: PASS or FAIL (n).

const Meshes := preload("res://tools/limb_match.gd")
const PARTS := ["head", "upper_arm_l", "upper_arm_r", "forearm_l", "forearm_r", "thigh_l", "thigh_r", "shin_l", "shin_r"]
const SIDES := {"front": Vector3(0, 0, -1), "behind": Vector3(0, 0, 1), "left": Vector3(-1, 0, 0), "right": Vector3(1, 0, 0)}      # the way the shot goes, in the figure's space (+Z ahead, +X its left)
const RIGHT_SHARE := 0.95        # of the shots of one row (an edge between two parts may go either way)

var main: Node
var combat: Node
var meshes
var failed := 0
var solo := false
var _known := {}
var rows := {}                   # row -> {"n", "right", "missed", "swapped", "wrong": {"a -> b": n}}
var _answer_in = null


func run(m: Node) -> void:
	main = m
	combat = m.combat
	meshes = Meshes.new()
	add_child(meshes)
	if not multiplayer.is_server():
		_guest_half()
		return
	solo = OS.get_cmdline_user_args().has("--limbhit-solo")
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var guest := 0
	if not solo:
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < 60.0:
			await _wait(0.5)
			waited += 0.5
		_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
		if not multiplayer.get_peers().is_empty():
			guest = multiplayer.get_peers()[0]
	await _wait(2.0)
	var base: Vector3 = main.local_player().global_position + Vector3(0, 60, 0)
	_floor(base)
	main.local_player().teleport(base + Vector3(0, 0.1, -30))
	await _wait(0.5)
	if OS.get_cmdline_user_args().has("--limbhit-tally"):
		await _tally(base)
		await _crowd(base)
		get_tree().quit(0)
		return
	for how in [["gun", "base:shotgun", -4.0], ["fist", "base:power_fist", 0.0]]:
		for state in ["standing", "walking", "lying"]:
			await _batch("pedestrian %s, %s" % [state, how[0]], "base:pedestrian", state, base, how)
	await _batch("officer standing, gun", "base:officer", "standing", base, ["gun", "base:shotgun", -4.0])
	await _batch("officer walking, gun", "base:officer", "walking", base, ["gun", "base:shotgun", -4.0])
	await _batch("resident walking, gun", "base:branches_resident", "walking", base, ["gun", "base:shotgun", -4.0])
	await _batch("android walking, gun", "base:android_officer", "walking", base, ["gun", "base:shotgun", -4.0])
	for state in ["standing", "crouched"]:
		await _player("player %s, gun" % state, state, base)
	await _blasts("pedestrian standing, blast", base)
	if guest != 0:
		await _guest_shots(guest, base)
	for row in rows:
		_verdict(row)
	print("LIMBHIT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if guest != 0:
		_end.rpc()
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


## Every part from every side, a fresh person for each.
func _batch(row: String, kind: String, state: String, base: Vector3, how: Array) -> void:
	var shots: Array = []
	for part_name in PARTS + ["torso"]:
		for side in SIDES:
			shots.append([part_name, side])
	for first in range(0, shots.size(), 20):
		var group: Array = []
		for i in range(first, mini(first + 20, shots.size())):
			var k := i - first
			var p := base + Vector3((k % 5) * 6.0 - 12.0, 0.95, (k / 5) * 7.0 - 8.0)
			var turn := Basis(Vector3.UP, 0.7 * k)
			var one: Node = main._server_spawn({"id": kind, "xform": Transform3D(turn, p), "pick": 1100 + i, "transient": true, "nerve": 0.99, "fighter": false,
				"path": [p + turn * Vector3(0, 0, 30)] if state == "walking" else [p]})
			group.append([one, shots[i]])
		await _wait(0.6)
		if state == "lying":
			for g in group:
				g[0].knocked = 30.0
				g[0]._upright(false)
				g[0].sleeping = false
				g[0].angular_velocity = Vector3(randf_range(-3, 3), 0, 3.0)
			await _wait(2.0)
		elif state == "walking":
			await _wait(1.2)
		for g in group:
			if is_instance_valid(g[0]) and g[0].figure != null:
				_one(row, g[0], g[1][0], g[1][1], how, state == "lying")
				await get_tree().physics_frame
		await _wait(0.1)
		for g in group:
			if is_instance_valid(g[0]):
				g[0].queue_free()
		await _wait(0.2)


func _one(row: String, body: Node, part_name: String, side: String, how: Array, lying: bool) -> void:
	var fig = body.figure
	var tris: Array = meshes._drawn(fig)
	var to := _middle(tris, part_name)
	if to == Vector3.INF:
		return
	var way: Vector3 = (fig.global_basis.orthonormalized() * (SIDES[side] as Vector3))
	if lying:                       # (from round about and above, as somebody standing over them)
		way = (Vector3(way.x, 0, way.z).normalized() if Vector2(way.x, way.z).length() > 0.3 else Vector3.RIGHT) + Vector3.DOWN * 1.2
	way = way.normalized()
	var from := to - way * 2.0
	var struck := _first(tris, from, way)
	if struck == "":
		return
	_mark()
	var before: Array = fig.cuts.duplicate()
	var hits: int = combat.shoot(how[1], from, to, 0, [], how[2])
	var after: Array = fig.cuts if is_instance_valid(fig) else []
	_count(row, struck, str(after[before.size()]) if after.size() > before.size() else "", hits > 0, _piece())


func _player(row: String, state: String, base: Vector3) -> void:
	var me: Node = main.local_player()
	for part_name in PARTS + ["torso"]:
		for side in SIDES:
			combat.heal(1)
			me.teleport(base + Vector3(0, 0.1, -30))
			me.stance = "crouch" if state == "crouched" else ""
			await _wait(0.45)
			while combat.is_dead(1):
				me.ask_back()
				await _wait(0.3)
			_one(row, me, part_name, side, ["gun", "base:shotgun", -4.0], false)
			await _wait(0.1)
			if combat.is_dead(1):
				await _wait(float(Rules.get_value("base:respawn_time", 3.0)) + 0.1)
				me.ask_back()
				await _wait(0.5)
	me.stance = ""
	combat.heal(1)


## What else moves when only the part changes. Three rules, on the very same rounds: today's; (a) the limb struck
## sets what comes off and the damage; (b) it sets what comes off, the damage stays as today's rule gives it.
## Real shots, seeded, at real people in one frame, up to SHOTS each: the figure only writes down each round that
## reaches it (figure.gd, hit_log) and nobody is harmed, so all three are worked out from one list. What this leaves
## out: a limb already off still stands in the way of the next round, and bleeding is not counted.
const SHOTS := 20
const RULES := ["today", "a", "b"]
const ARMS := [["base:pistol", 6.0], ["base:smg", 6.0], ["base:shotgun", 4.0], ["base:power_fist", 1.6], ["base:knife", 1.4]]
var _figs: GDScript
var _sums := {}
var _heads := {}

func _rule(which: String) -> void:
	_figs.set("hit_old", which == "today")


func _tally(base: Vector3) -> void:
	_figs = load("res://core/figure.gd")
	for kind in ["base:pedestrian", "base:officer", "player"]:
		for state in ["standing", "walking"]:
			_sums = {}
			_heads = {}
			if kind == "player":
				var me: Node = main.local_player()
				for k in 40:
					me.teleport(base + Vector3(0, 0.1, -30))
					if state == "walking":
						Input.action_press("move_forward")
					await _wait(0.45 + 0.013 * k)
					await get_tree().physics_frame
					_judge_all(me, k, combat.max_health())
					Input.action_release("move_forward")
			else:
				var people: Array = []
				for k in 40:
					var turn := Basis(Vector3.UP, 0.7 * k)
					var p := base + Vector3((k % 8) * 7.0 - 24.0, 0.95, (k / 8) * 9.0 - 14.0)
					people.append(main._server_spawn({"id": kind, "xform": Transform3D(turn, p), "pick": 1500 + k, "transient": true, "nerve": 0.99, "fighter": false,
						"path": [p + turn * Vector3(0, 0, 30)] if state == "walking" else [p]}))
				await _wait(1.6)
				await get_tree().physics_frame
				for k in people.size():
					_judge_all(people[k], k, people[k].health)
				for one in people:
					one.queue_free()
				await _wait(0.4)
			for key in _sums:
				var v: Dictionary = _sums[key]
				print("LIMBHIT cell|%s|%s|%s|%d|%d|%d|%.1f|%d|%d|%d|%d|%d" % [kind, state, key, v["n"], v["shots"], v["hits"], v["first"], v["dead1"], v["dead"], v["kill"], v["off"], v["head"]])
			for rule in RULES.slice(0, 2):
				var h: Dictionary = _heads.get(rule, {})
				print("LIMBHIT heads|%s|%s|%s|%d|%d|%d|%d" % [kind, state, rule, h.get("head", 0), h.get("head_lost", 0), h.get("body", 0), h.get("body_head", 0)])
	_rule("a")


func _judge_all(body: Node, k: int, whole: float) -> void:
	var fig = body.figure
	var tris: Array = meshes._drawn(fig)
	var box := AABB(tris[0][1], Vector3.ZERO)
	for t in tris:
		box = box.expand(t[1])
	var facing: Basis = fig.global_basis.orthonormalized()
	var crown := _middle(tris, "head")
	var chest := _middle(tris, "torso")
	for w in ARMS:
		for aimed in ["chest", "head", "anywhere"]:
			var rng := RandomNumberGenerator.new()
			rng.seed = hash("%s %s %d" % [w[0], aimed, k])
			var turned: Basis = facing * Basis(Vector3.UP, rng.randf() * TAU)
			var shots: Array = []
			var hits := 0
			for i in SHOTS:
				var to: Vector3 = crown if aimed == "head" else (chest if aimed == "chest" else box.get_center() + turned.x * rng.randf_range(-0.3, 0.3) + Vector3.UP * rng.randf_range(-0.48, 0.48) * box.size.y)
				var from := to + turned.z * float(w[1])
				var number := rng.randi_range(1, 1 << 30)
				if i == 0:
					_count_heads(body, fig, tris, w[0], from, to, number)
				_figs.set("hit_log", [])
				if combat.shoot(w[0], from, to, 0, [], 0.0, 1.0, number) > 0:
					hits += 1
				shots.append((_figs.get("hit_log") as Array).filter(func(e): return e["fig"] == fig))
				_figs.set("hit_log", null)
			for rule in RULES:
				_work_out(rule, fig, shots, whole, "%s|%s|%s" % [w[0], aimed, rule], hits)


## The part each rule gives a round to: [what may come off, whose damage].
func _given(rule: String, fig, e: Dictionary) -> Array:
	_rule("today")
	var by_today: String = fig.part_at(e["at"])
	if rule == "today":
		return [by_today, by_today]
	_rule("a")
	var struck: String = fig.part_struck(e["at"], e["way"]) if e["way"] is Vector3 else fig.part_at(e["at"])
	return [struck, struck if rule == "a" else by_today]


func _work_out(rule: String, fig, shots: Array, whole: float, key: String, hits: int) -> void:
	var sum: Dictionary = _sums.get_or_add(key, {"n": 0, "shots": 0, "hits": 0, "first": 0.0, "dead1": 0, "dead": 0, "kill": 0, "off": 0, "head": 0})
	sum["n"] += 1
	sum["shots"] += shots.size()
	sum["hits"] += hits
	var left := whole
	var wear := {}
	var off := {}
	var dead := false
	for i in shots.size():
		var blow := {}
		for e in shots[i]:
			var g := _given(rule, fig, e)
			var r: Dictionary = fig.hit_part(g[0], e["amount"], wear, e["can_sever"] and not off.has(g[0]), {"blow": blow, "opens": e["opens"]})
			left -= float(e["amount"]) * float(fig.def.get("parts", {}).get(g[1], {}).get("scale", 1.0))
			if r["severed"] != "":
				off[r["severed"]] = true
			if r["fatal"] or left <= 0.0:
				dead = true
				break
		if i == 0:
			sum["first"] += whole - maxf(0.0, left) if not dead else whole
			sum["dead1"] += 1 if dead else 0
		if dead:
			sum["dead"] += 1
			sum["kill"] += i + 1
			break
	sum["off"] += off.size()
	sum["head"] += 1 if off.has("head") else 0


## Each round of a shot by itself: was it a drawn head it met, and is it given to the head?
func _count_heads(body: Node, fig, tris: Array, weapon: String, from: Vector3, to: Vector3, number: int) -> void:
	for d: Vector3 in combat._spray(combat.weapons[weapon], from, to, 0.0, number):
		var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + d * float(combat.weapons[weapon].get("range", 60.0))))
		if hit.is_empty() or hit.collider != body:
			continue
		var truth := _first(tris, from, d)
		if truth == "":
			continue
		for rule in ["today", "a"]:
			var given: String = _given(rule, fig, {"at": hit.position, "way": d})[0]
			var h: Dictionary = _heads.get_or_add(rule, {"head": 0, "head_lost": 0, "body": 0, "body_head": 0})
			h["head" if truth == "head" else "body"] += 1
			if truth == "head" and given != "head":
				h["head_lost"] += 1
			elif truth != "head" and given == "head":
				h["body_head"] += 1


## What a shotgun blast into a crowd costs.
func _crowd(base: Vector3) -> void:
	# A shotgun into a crowd (no harm done, so it is the same crowd each time).
	var crowd: Array = []
	for i in 16:
		var p := base + Vector3((i % 4) * 0.8 - 1.2, 0.95, (i / 4) * 0.9)
		crowd.append(main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, i), p), "pick": 1700 + i, "transient": true, "nerve": 0.99, "path": [p]}))
	await _wait(1.0)
	for turn in 2:
		for old in [true, false]:
			_rule("today" if old else "a")
			var took: Array = []
			for i in 60:
				var t0 := Time.get_ticks_usec()
				combat.shoot("base:shotgun", base + Vector3(0, 1.3, -5), base + Vector3(0, 1.2, 0), 0, [], 0.0, 0.0, 77 + i)
				took.append((Time.get_ticks_usec() - t0) / 1000.0)
				await get_tree().physics_frame
			took.sort()
			print("LIMBHIT tally shotgun into 16 people, %s: middle %.2f ms a blast, worst %.2f ms" % ["old rule" if old else "as drawn", took[30], took[59]])


## A burst beside them tears a part off: never one from the far side.
func _blasts(row: String, base: Vector3) -> void:
	for i in 24:
		var p := base + Vector3(0, 0.95, 20)
		var one: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, 0.5 * i), p), "pick": 1300 + i, "transient": true, "path": [p]})
		await _wait(0.5)
		var fig = one.figure
		var side: String = SIDES.keys()[i % 4]
		var way: Vector3 = fig.global_basis.orthonormalized() * (SIDES[side] as Vector3)
		var from: Vector3 = fig.global_position + Vector3.UP * (0.4 + 0.2 * (i % 5)) - way * 2.2
		var struck := _first(meshes._drawn(fig), from, (one.global_position - from).normalized())
		_mark()
		combat.explode(from, {}, 0, "base:grenade_launcher")
		var got := str(fig.cuts[0]) if is_instance_valid(fig) and not fig.cuts.is_empty() else ""
		_count(row, "%s side" % side, got, true, _piece() if not (is_instance_valid(fig) and fig.pulped) else got)
		print("LIMBHIT blast from the %s: the line met %s, off %s%s" % [side, struck, got if got != "" else "nothing", " (blown apart)" if is_instance_valid(fig) and fig.pulped else ""])
		await _wait(0.2)
		if is_instance_valid(one):
			one.queue_free()


func _count(row: String, struck: String, removed: String, met: bool, piece: String) -> void:
	var r: Dictionary = rows.get_or_add(row, {"n": 0, "right": 0, "missed": 0, "swapped": 0, "piece": 0, "wrong": {}})
	if not met:
		r["missed"] += 1             # (the drawn limb was on the line, the body's one solid shape was not: nothing came off)
		return
	r["n"] += 1
	var ok := removed == struck or (removed == "" and struck in ["torso", "hips"])
	if struck.ends_with(" side"):
		ok = not (struck == "left side" and removed.ends_with("_r")) and not (struck == "right side" and removed.ends_with("_l"))
	if removed != "" and piece != removed:
		r["piece"] += 1
	if ok:
		r["right"] += 1
		return
	if removed.length() > 2 and struck.trim_suffix("_l").trim_suffix("_r") == removed.trim_suffix("_l").trim_suffix("_r"):
		r["swapped"] += 1
	var key := "%s -> %s" % [struck, removed if removed != "" else "nothing"]
	r["wrong"][key] = int(r["wrong"].get(key, 0)) + 1


func _verdict(row: String) -> void:
	var r: Dictionary = rows[row]
	var wrong: Array = []
	for k in r["wrong"]:
		wrong.append("%s x%d" % [k, r["wrong"][k]])
	_say(int(r["n"]) > 0 and float(r["right"]) >= RIGHT_SHARE * float(r["n"]) and int(r["swapped"]) == 0 and int(r["piece"]) == 0,
		"%s: %d of %d take off what was struck, %d the other side's, %d with another piece on the ground, %d passed the body%s" % [row, r["right"], r["n"], r["swapped"], r["piece"], r["missed"], ("; " + ", ".join(wrong)) if not wrong.is_empty() else ""])


# ------------------------------------------------------------------ what the shot meets
func _middle(tris: Array, part_name: String) -> Vector3:
	var at := Vector3.ZERO
	var area := 0.0
	for t in tris:
		if t[0] == part_name:
			at += (t[1] + t[2] + t[6]) / 3.0 * t[3]
			area += t[3]
	return at / area if area > 0.0 else Vector3.INF


func _first(tris: Array, from: Vector3, way: Vector3) -> String:
	var best := INF
	var out := ""
	for t in tris:
		if t[0] == "":
			continue
		var hit = Geometry3D.segment_intersects_triangle(from, from + way * 4.0, t[1], t[2], t[6])
		if hit == null:
			hit = Geometry3D.segment_intersects_triangle(from, from + way * 4.0, t[1], t[6], t[2])
		if hit is Vector3 and from.distance_squared_to(hit) < best:
			best = from.distance_squared_to(hit)
			out = t[0]
	return out


func _mark() -> void:
	_known.clear()
	for p in get_tree().get_nodes_in_group("debris"):
		_known[p.get_instance_id()] = true


## The first new piece in the world, by the old model's node it carries.
func _piece() -> String:
	for p in get_tree().get_nodes_in_group("debris"):
		if _known.has(p.get_instance_id()):
			continue
		for c in p.get_children():
			if PARTS.has(str(c.name)):
				return str(c.name)
	return ""


# ------------------------------------------------------------------ the guest's own shots
func _guest_shots(guest: int, base: Vector3) -> void:
	var gp: Node = main.players.get_node(str(guest))
	for state in ["standing", "walking"]:
		var i := 0
		for part_name in PARTS:
			for side in SIDES:
				i += 1
				var p := base + Vector3(0, 0.95, 25)
				var turn := Basis(Vector3.UP, 0.6 * i)
				gp.teleport.rpc_id(guest, p + Vector3(0, -0.85, -6))
				var one: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(turn, p), "pick": 1400 + i, "transient": true, "nerve": 0.99, "fighter": false,
					"path": [p + turn * Vector3(0, 0, 40)] if state == "walking" else [p]})
				await _wait(1.4)
				_answer_in = null
				_shoot_there.rpc_id(guest, str(one.name), part_name, side)
				var t := 0.0
				while _answer_in == null and t < 4.0:
					await _wait(0.05)
					t += 0.05
				if _answer_in != null and _answer_in[0] != "":
					_count("guest's shots, pedestrian %s, fist" % state, _answer_in[0], _answer_in[1], _answer_in[2], _answer_in[3])
				if is_instance_valid(one):
					one.queue_free()
				await _wait(0.1)


## The guest: go to that side of them, look, strike, and say what it saw struck and what came off here.
@rpc("authority", "reliable")
func _shoot_there(who: String, part_name: String, side: String) -> void:
	var body: Node = main.entities.get_node_or_null(who)
	var me: Node = main.local_player()
	if body == null or body.figure == null:
		_answered.rpc_id(1, ["", "", false, ""])
		return
	var fig = body.figure
	me.weapon = "base:power_fist"
	me.set_hands(true)
	var way: Vector3 = fig.global_basis.orthonormalized() * (SIDES[side] as Vector3)
	me.global_position = fig.global_position - way * 1.7 + fig.global_basis.z.normalized() * float(fig.speed) * 0.2
	me.velocity = Vector3.ZERO
	await _wait(0.35)                          # (the host has to see them there too)
	if not is_instance_valid(body):
		_answered.rpc_id(1, ["", "", false, ""])
		return
	var tris: Array = meshes._drawn(fig)
	var to := _middle(tris, part_name)
	var from: Vector3 = me.global_position + Vector3.UP * me.shot_height()
	var struck := _first(tris, from, (to - from).normalized())
	_mark()
	combat.pull_trigger("base:power_fist", to)
	var t := 0.0
	while t < 1.2 and is_instance_valid(fig) and fig.cuts.is_empty():
		await get_tree().process_frame
		t += get_process_delta_time()
	var got := str(fig.cuts[0]) if is_instance_valid(fig) and not fig.cuts.is_empty() else ""
	_answered.rpc_id(1, [struck, got, got != "" or struck in ["torso", "hips"], _piece()])


@rpc("any_peer", "reliable")
func _answered(r: Array) -> void:
	_answer_in = r


@rpc("authority", "reliable")
func _end() -> void:
	print("LIMBHIT guest: done")
	get_tree().quit(0)


func _guest_half() -> void:
	while not main.in_game:
		await get_tree().physics_frame
	var base_y := 0.0
	var t := 0.0
	while t < 500.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("LIMBHIT guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


@rpc("authority", "call_local", "reliable")
func _floor_here(at: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at + Vector3.DOWN * 0.5


func _floor(at: Vector3) -> void:
	_floor_here.rpc(at)


func _say(ok: bool, what: String) -> void:
	print("LIMBHIT %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
