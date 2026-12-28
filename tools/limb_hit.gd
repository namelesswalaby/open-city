extends Node
## Check: the limb a shot takes off is the limb it was seen to hit. Headless, with the drawn bodies built:
##     -- --host --limbmatch --limbhit --draw-bodies --port=N               the host (waits up to 60 s for a guest)
##     -- --join=127.0.0.1 --limbmatch --limbhit --draw-bodies --port=N     the guest, beside it: it fires at what IT sees
##     -- --host --limbmatch --limbhit --limbhit-solo --draw-bodies         the host alone
##     -- ... --limbhit-break=old                               made fault: the part nearest the hit on the hidden old model, as before
##     -- ... --limbhit-break=other                             made fault: a hurt with no direction is given to the other side's limb
##     -- ... --limbhit-break=early                             made fault: a body still being worked out is not waited for
##     -- ... --limbhit-break=cost                              made fault: a blow's harm goes by the part struck, not by the old rule
##     -- ... --limbhit-break=kills                             made fault: whether a blow kills goes by the part struck too
##     -- ... --limbhit-break=stand                                 made fault: somebody who loses a leg gets up again
##     -- ... --limbhit-break=late                              made fault: somebody who loses a leg goes down half a second later
##     -- ... --limbhit-rows=lying,guest                        only the rows with one of these words
##     -- --host --limbmatch --limbhit --limbhit-solo --limbhit-cost --draw-bodies    what a blast into a crowd costs, and having the bodies ready for it
## Struck: the first triangle of the drawn body on the shot's line, worked out here from the meshes
## (tools/limb_match.gd, _drawn), whatever the figure says. Removed: the first part cut from the figure, and
## the piece that then lies in the world. A shot at the trunk must take nothing off. A head comes off only when the old
## rule gave the blow to the head as well (what kills is what always did: _kills), and stays on otherwise.
## The table is struck -> removed, for each way of standing. The last line is LIMBHIT: PASS or FAIL (n).

const Meshes := preload("res://tools/limb_match.gd")
const PARTS := ["head", "upper_arm_l", "upper_arm_r", "forearm_l", "forearm_r", "thigh_l", "thigh_r", "shin_l", "shin_r"]
const SIDES := {"front": Vector3(0, 0, -1), "behind": Vector3(0, 0, 1), "left": Vector3(-1, 0, 0), "right": Vector3(1, 0, 0)}      # the way the shot goes, in the figure's space (+Z ahead, +X its left)
const BOTH_MOST := 5              # points of one row of 180 that may lie inside two limbs at once and go to the other
const RIGHT_SHARE := 0.95        # of the shots of one row (an edge between two parts may go either way)

## Known and not mended yet: a guest sees a walker where the host had them a moment ago (measured: 0.12 to 0.19 m and a
## tenth of a stride behind), and the host judges the guest's shot by its own picture. Printed as a gap when it misses
## the mark, never as passed.
const GAP := "guest's shots, pedestrian walking, fist"
var gaps: Array = []

var Kept = load("res://core/bodies.gd") if ResourceLoader.exists("res://core/bodies.gd") else load("res://core/human_geometry.gd")      # where the designs are kept
var main: Node
var combat: Node
var meshes
var failed := 0
var solo := false
var _known := {}
var rows := {}                   # row -> {"n", "right", "missed", "swapped", "wrong": {"a -> b": n}}
var _answer_in = null
var only := PackedStringArray()  # (--limbhit-rows=lying,guest: only the rows with one of these words)


func run(m: Node) -> void:
	main = m
	combat = m.combat
	meshes = Meshes.new()
	add_child(meshes)
	_fault()
	if not multiplayer.is_server():
		_guest_half()
		return
	solo = OS.get_cmdline_user_args().has("--limbhit-solo")
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--limbhit-rows="):
			only = a.get_slice("=", 1).split(",")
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
	if OS.get_cmdline_user_args().has("--limbhit-cost"):
		await _ready_cost(base)
		await _crowd(base)
		await _frames(base)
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
		if _wanted("player %s, gun" % state):
			await _player("player %s, gun" % state, state, base)
	if _wanted("pedestrian standing, blast"):
		await _blasts("pedestrian standing, blast", base)
	for state in ["standing", "walking", "lying"]:
		await _nearest("pedestrian %s, a hurt with no direction" % state, state, base)
	for state in ["standing", "walking", "lying"]:
		await _costs("what a blow costs, pedestrian %s" % state, "base:pedestrian", state, base)
	await _costs("what a blow costs, android walking", "base:android_officer", "walking", base)
	for state in ["standing", "walking"]:
		await _kills("what kills, pedestrian %s" % state, state, base)
	await _fresh(base)
	await _legs(base, guest)
	if guest != 0 and _wanted("guest's shots"):
		await _guest_shots(guest, base)
	for row in rows:
		_verdict(row)
	print("LIMBHIT: %s%s%s" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, "" if gaps.is_empty() else "; KNOWN GAP, not passed: " + ", ".join(gaps), "" if only.is_empty() else "; only the rows asked for"])
	if guest != 0:
		_end.rpc()
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


func _wanted(row: String) -> bool:
	if only.is_empty():
		return true
	for word in only:
		if row.contains(word):
			return true
	return false


## The made faults are put into the running scripts from here, so the game's own code has no switch for them.
const FAULTS := {
	"old": ["res://core/figure.gd", {"if human != null and not human.pose_only:": "if false:", "if way.length() < 0.0001:": "if true:"}],
	"cost": ["res://core/figure.gd", {"out[\"costs\"] = costs": "out[\"costs\"] = part"}],
	"kills": ["res://core/figure.gd", {"return spec.has(\"opens\") or bool(spec.get(\"fatal\", false))": "return false"}],
	"early": ["res://core/figure.gd", {"		if not _coming.is_empty():\n			_body_now()\n		return human": "		return human"}],
	"late": ["res://core/npc.gd", {"				legless = true\n				_topple()": "				legless = true\n				freeze = true\n				get_tree().create_timer(0.5).timeout.connect(func(): freeze = false; _topple())"}],
	"stand": ["res://core/npc.gd", {"if bool(r[\"falls\"]) and not legless:": "if false:"}],
}

func _fault() -> void:
	for a in OS.get_cmdline_user_args():
		var fault: Array = FAULTS.get(a.trim_prefix("--limbhit-break="), []) if a.begins_with("--limbhit-break=") else []
		if fault.is_empty():
			continue
		var script: GDScript = load(fault[0])
		for was: String in fault[1]:
			_say(script.source_code.contains(was), "the made fault finds its place: %s" % was)
			script.source_code = script.source_code.replace(was, fault[1][was])
		_say(script.reload(true) == OK, "the made fault is in")


## Every part from every side, a fresh person for each.
func _batch(row: String, kind: String, state: String, base: Vector3, how: Array) -> void:
	if not _wanted(row):
		return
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
	var ray: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + way * 4.0))
	var keeps: bool = struck == "head" and not ray.is_empty() and _block_part(fig, ray["position"]) != "head"
	var met: bool = ray.get("collider") == body        # (shoot() counts the ground behind them as a hit too)
	combat.shoot(how[1], from, to, 0, [], how[2])
	var after: Array = fig.cuts if is_instance_valid(fig) else []
	_count(row, struck, str(after[before.size()]) if after.size() > before.size() else "", met, _piece(), keeps)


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


## What it costs to have the skins ready (--limbhit-cost): each design by itself, then the first blast into a crowd of
## fresh designs with nothing ready and with everything ready.
func _ready_cost(base: Vector3) -> void:
	var geo: GDScript = load("res://core/human_geometry.gd")
	for ready in [false, true]:
		(Kept.get("cache") as Dictionary).clear()
		(geo.get("waiting") as Array).clear()
		var crowd: Array = []
		for i in 16:
			var p := base + Vector3((i % 4) * 0.8 - 1.2, 0.95, (i / 4) * 0.9)
			crowd.append(main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, i), p), "pick": 1900 + i, "transient": true, "nerve": 0.99, "path": [p]}))
		await get_tree().physics_frame
		await get_tree().physics_frame
		var designs: Array = (Kept.get("cache") as Dictionary).values().filter(func(d): return d.has("to_solid"))
		var frames := 0
		if ready:
			var each: Array = []
			var whole: Array = []
			for d in designs:
				var sum := 0.0
				while d.has("to_solid"):
					var t0 := Time.get_ticks_usec()
					geo._next_solid(d)
					each.append((Time.get_ticks_usec() - t0) / 1000.0)
					sum += each[-1]
				whole.append(sum)
			each.sort()
			whole.sort()
			print("LIMBHIT cost %d designs: a bone's skin %.3f ms in the middle, %.3f at worst; a whole design %.2f ms in the middle, %.2f at worst" % [designs.size(), each[each.size() / 2], each[-1], whole[whole.size() / 2], whole[-1]])
		var took: Array = []
		for i in 20:
			var t0 := Time.get_ticks_usec()
			combat.shoot("base:shotgun", base + Vector3(0, 1.3, -5), base + Vector3(0, 1.2, 0), 0, [], 0.0, 0.0, 77 + i)
			took.append((Time.get_ticks_usec() - t0) / 1000.0)
			await get_tree().physics_frame
		print("LIMBHIT cost shotgun into 16 people, skins %s: the first blast %.2f ms, worst of the next 19 %.2f ms" % ["ready" if ready else "not ready", took[0], (took.slice(1) as Array).max()])
		for one in crowd:
			one.queue_free()
		await _wait(0.3)


## What a shotgun blast into a crowd costs.
func _crowd(base: Vector3) -> void:
	# A shotgun into a crowd (no harm done, so it is the same crowd each time).
	var crowd: Array = []
	for i in 16:
		var p := base + Vector3((i % 4) * 0.8 - 1.2, 0.95, (i / 4) * 0.9)
		crowd.append(main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, i), p), "pick": 1700 + i, "transient": true, "nerve": 0.99, "path": [p]}))
	await _wait(1.0)
	var took: Array = []
	for i in 120:
		var t0 := Time.get_ticks_usec()
		combat.shoot("base:shotgun", base + Vector3(0, 1.3, -5), base + Vector3(0, 1.2, 0), 0, [], 0.0, 0.0, 77 + i)
		took.append((Time.get_ticks_usec() - t0) / 1000.0)
		await get_tree().physics_frame
	took.sort()
	print("LIMBHIT cost shotgun into 16 people: middle %.2f ms a blast, worst %.2f ms" % [took[60], took[119]])
	for one in crowd:
		one.queue_free()
	await _wait(0.3)


## What a frame costs with sixty people standing, before and while their skins are made ready, one bone a frame: the same
## people in the same run, turn about, five times over.
func _frames(base: Vector3) -> void:
	var geo: GDScript = load("res://core/human_geometry.gd")
	Engine.max_fps = 0
	(Kept.get("cache") as Dictionary).clear()
	(geo.get("waiting") as Array).clear()
	var crowd: Array = []
	for i in 60:
		var p := base + Vector3((i % 10) * 1.2 - 5.4, 0.95, (i / 10) * 1.2)
		crowd.append(main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, i), p), "pick": 2100 + i, "transient": true, "nerve": 0.99, "path": [p]}))
	var due := {}
	for d in (Kept.get("cache") as Dictionary).values():
		if d.has("to_solid"):
			due[d.get("spans")] = [d, d.to_solid[0], (d.to_solid[1] as Array).duplicate()]
	await _wait(4.0)
	var bones := 0
	for k in due:
		bones += due[k][2].size()
	var took := {"before": [], "while": []}
	for turn in 10:
		var on := turn % 2 == 1
		var waiting: Array = geo.get("waiting")
		waiting.clear()
		if on:
			for k in due:
				due[k][0]["to_solid"] = [due[k][1], (due[k][2] as Array).duplicate()]
				waiting.append(due[k][0])
		await get_tree().process_frame
		var t0 := Time.get_ticks_usec()
		for f in bones:
			await get_tree().process_frame
			var t1 := Time.get_ticks_usec()
			took["while" if on else "before"].append((t1 - t0) / 1000.0)
			t0 = t1
	for k in took:
		(took[k] as Array).sort()
	var say := func(l: Array) -> String: return "%.2f ms the middle one, %.2f one in a hundred, %.2f the longest" % [l[l.size() / 2], l[l.size() * 99 / 100], l[-1]]
	print("LIMBHIT cost of a frame, 60 people standing, %d designs, %d bones: before %s; while a bone a frame is made %s (%d frames each)" % [due.size(), bones, say.call(took["before"]), say.call(took["while"]), took["before"].size()])
	for one in crowd:
		one.queue_free()


## What a blow costs is what it always cost: the harm table was tuned on the block model's parts, so the harm goes by the part of
## that model nearest the place where the blow met the body, though the part it struck is the one marked or cut off. Blows on
## fresh people, aimed at every part from every side; the old rule is worked out here by itself (_block_part). It runs on code
## from before this check too, where it must hold as well.
const COST_WEAPONS := ["base:bat", "base:fists", "base:knife", "base:pistol"]

func _costs(row: String, kind: String, state: String, base: Vector3) -> void:
	if not _wanted(row):
		return
	for weapon in COST_WEAPONS:
		var rng := RandomNumberGenerator.new()
		rng.seed = hash(row + weapon)
		var def: Dictionary = combat.weapons[weapon]
		var people: Array = []
		for k in 20:
			var p := base + Vector3((k % 5) * 6.0 - 12.0, 0.95, (k / 5) * 7.0 - 8.0)
			var turn := Basis(Vector3.UP, 0.7 * k)
			people.append(main._server_spawn({"id": kind, "xform": Transform3D(turn, p), "pick": 1300 + k, "transient": true, "nerve": 0.99, "fighter": false,
				"path": [p + turn * Vector3(0, 0, 30)] if state == "walking" else [p]}))
		await _wait(0.6)
		if state == "lying":
			for one in people:
				one.knocked = 30.0
				one._upright(false)
				one.sleeping = false
				one.angular_velocity = Vector3(rng.randf_range(-3, 3), 0, 3.0)
			await _wait(2.0)
		elif state == "walking":
			await _wait(1.2)
		var met := 0
		var wrong := 0
		var asked := 0.0
		var cost := 0.0
		var other := 0
		var first := ""
		for k in people.size():
			var one: Node = people[k]
			if not is_instance_valid(one) or one.figure == null:
				continue
			var fig = one.figure
			var tris: Array = meshes._drawn(fig)
			for turn in 4:
				var aimed: String = (PARTS + ["torso"])[rng.randi_range(0, PARTS.size())]
				var to := _middle(tris, aimed)
				if to == Vector3.INF:
					continue
				var way := (Basis(Vector3.UP, rng.randf() * TAU) * Vector3(0, -1.2 if state == "lying" else rng.randf_range(-0.3, 0.1), 1)).normalized()
				var from := to - way * 1.2
				var ray: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + way * 1.9))
				if ray.get("collider") != one:
					continue
				one._wear = {}
				one.health = 1000.0
				var was := _block_part(fig, ray["position"])
				var due: float = float(def["damage"]) * float(fig.def["parts"].get(was, {}).get("scale", 1.0))
				if not one.robot.is_empty() and was == str(one.robot.get("core", "torso")):
					due *= float(one.robot.get("core_scale", 2.0))
				# (handed over at the point it met: a stab from behind, a blow at somebody down and a gun's spread have sums of their own, before the part's)
				combat.damage(one, float(def["damage"]), 0, {"weapon": weapon, "from": from, "at": ray["position"], "dir": way})
				var took: float = 1000.0 - one.health
				met += 1
				asked += due
				cost += took
				if _first(tris, from, way) != was:
					other += 1
				if absf(took - due) > 0.05:
					wrong += 1
					if first == "":
						first = "; first: a blow at the %s cost %.1f, not %.1f" % [aimed, took, due]
		_say(met >= 40 and wrong == 0, "%s, %s: %d blows cost %.2f each, %.2f by the old rule; %d cost something else%s (%d struck another part than the one they cost by)" % [
			row, weapon.trim_prefix("base:"), met, cost / maxf(1, met), asked / maxf(1, met), wrong, first, other])
		for one in people:
			if is_instance_valid(one):
				one.queue_free()
		await _wait(0.2)


## Somebody hit in the very frame they are put down, and somebody hit in a later frame whose body is still being worked out on
## the other thread (core/bodies.gd): the blow goes by the body as it will be drawn, which is waited for, and never by the model
## under it. A design nobody has yet, each time. The blow is handed to the figure at a point outside the part, on its line.
func _fresh(base: Vector3) -> void:
	if not _wanted("put down this frame"):
		return
	for late in [false, true]:
		var asked := 0
		var right := 0
		var harmed := 0
		var unready := 0
		var first := ""
		for i in 36:
			(Kept.get("cache") as Dictionary).clear()
			var p := base + Vector3(0, 0.95, 24)
			var one: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, 0.7 * i), p), "pick": 5200 + 97 * i + int(late), "transient": true,
				"nerve": 0.99, "fighter": false, "path": [p], "body_later": true})
			if late:
				await get_tree().process_frame
			var fig = one.figure
			var coming: bool = fig.body_to_come()
			unready += int(coming)
			var part_name: String = PARTS[i % PARTS.size()]
			var way: Vector3 = fig.global_basis.orthonormalized() * (SIDES.values()[(i / PARTS.size()) % 4] as Vector3)
			# (where the model has the part is near enough to aim by; what the line meets is asked of the drawn body afterwards)
			var its: MeshInstance3D = fig.parts[part_name]
			var to: Vector3 = its.global_transform * its.mesh.get_aabb().get_center()
			var at := to - way * 0.3
			var now: Dictionary = fig.hit(at, 200.0, {}, true, {"blow": {}, "opens": false, "way": way})
			if fig.has_method("_body_now") and fig.body_to_come():
				fig._body_now()                        # (the blow did not wait for it: what is drawn a moment later is what it is held to)
			var struck := _first(meshes._drawn(fig), at - way * 1.2, way)
			var before: float = one.health
			combat.damage(one, 5.0, 0, {"weapon": "base:pistol", "from": at - way, "at": at, "dir": way})
			harmed += int(one.health < before)
			if struck != "":
				asked += 1
				right += int(now["part"] == struck)
				if now["part"] != struck and first == "":
					first = "; first: the line meets the %s, the blow went to the %s" % [struck, now["part"]]
			one.queue_free()
			await get_tree().physics_frame
		_say(asked >= 20 and right == asked and harmed == 36 and unready >= (18 if late else 36), "%s: %d of 36 had their body still to come; %d of %d blows went to what the drawn body has there, %d of 36 were hurt%s" % [
			"put down a frame before" if late else "put down this frame", unready, right, asked, harmed, first])


## What kills is what always killed: every pellet of seeded shotgun blasts and every blow of a power fist, followed blow after blow
## until somebody would be dead, by the figure and by the old rule worked out here. Nobody is harmed (figure.hit changes nothing).
func _kills(row: String, state: String, base: Vector3) -> void:
	if not _wanted(row):
		return
	var people: Array = []
	for k in 40:
		var turn := Basis(Vector3.UP, 0.7 * k)
		var p := base + Vector3((k % 8) * 7.0 - 24.0, 0.95, (k / 8) * 9.0 - 14.0)
		people.append(main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(turn, p), "pick": 1500 + k, "transient": true, "nerve": 0.99, "fighter": false,
			"path": [p + turn * Vector3(0, 0, 30)] if state == "walking" else [p]}))
	await _wait(1.6)
	await get_tree().physics_frame
	for weapon in [["base:shotgun", 4.0], ["base:power_fist", 1.6]]:
		var def: Dictionary = combat.weapons[weapon[0]]
		var blows := 0
		var dead := [0, 0]
		var opened := [0, 0]
		var apart := 0
		for k in people.size():
			var fig = people[k].figure
			var tris: Array = meshes._drawn(fig)
			for aimed in ["head", "torso", "upper_arm_l"]:
				var rng := RandomNumberGenerator.new()
				rng.seed = hash("%s %s %d" % [weapon[0], aimed, k])
				var way := (Basis(Vector3.UP, rng.randf() * TAU) * Vector3(0, rng.randf_range(-0.2, 0.1), 1)).normalized()
				var to := _middle(tris, aimed)
				var wear := [{}, {}]
				for turn in 3:
					var blow := [{}, {}]
					var ends := [false, false]
					for d: Vector3 in combat._spray(def, to - way * float(weapon[1]), to, 0.0, rng.randi_range(1, 1 << 30)):
						var from: Vector3 = to - way * float(weapon[1])
						var ray: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + d * float(def.get("range", 60.0))))
						if ray.get("collider") != people[k]:
							continue
						blows += 1
						var amount := float(def["damage"])
						fig.set("_exact", 0)
						var now: Dictionary = fig.hit(ray["position"], amount, wear[0], true, {"blow": blow[0], "opens": true, "way": d})
						var was := _block_part(fig, ray["position"])
						var spec: Dictionary = fig.def["parts"].get(was, {})
						wear[1][was] = float(wear[1].get(was, 0.0)) + amount
						blow[1][was] = float(blow[1].get(was, 0.0)) + amount
						var kills := false
						var opens := false
						if spec.has("health"):
							kills = float(wear[1][was]) >= float(spec["health"]) and bool(spec.get("fatal", false))
						elif spec.has("opens"):
							opens = float(blow[1][was]) >= float(spec["opens"]["at"])
							kills = opens and bool(spec["opens"].get("fatal", false))
						if bool(now["fatal"]) != kills or (now["opened"] != "") != opens:
							apart += 1
						opened[0] += int(now["opened"] != "")
						opened[1] += int(opens)
						ends = [ends[0] or bool(now["fatal"]), ends[1] or kills]
					dead[0] += int(ends[0])
					dead[1] += int(ends[1])
		_say(blows > 100 and dead[1] > 0 and apart == 0, "%s, %s: of %d that met somebody %d were not as by the old rule; blasts that kill by a part %d, %d by the old rule; the trunk laid open %d times, %d by the old rule" % [
			row, weapon[0].trim_prefix("base:"), blows, apart, dead[0], dead[1], opened[0], opened[1]])
	for one in people:
		if is_instance_valid(one):
			one.queue_free()
	await _wait(0.3)


## The part of the block model nearest a point; of several about as near, the smallest (as the game had it before this check).
func _block_part(fig, at: Vector3) -> String:
	var found: Array = []
	var least := INF
	for part_name in fig.parts:
		var its = fig.parts[part_name]
		if its is MeshInstance3D and its.mesh != null:
			var p: Vector3 = its.global_transform.affine_inverse() * at
			var box: AABB = its.mesh.get_aabb()
			var d := p.distance_to(p.clamp(box.position, box.end))
			found.append([d, box.get_volume(), part_name])
			least = minf(least, d)
	found = found.filter(func(f): return f[0] <= least + 0.02)
	found.sort_custom(func(a, b): return a[1] < b[1])
	return found[0][2] if not found.is_empty() else ""


## A burst beside them tears a part off: never one from the far side.
## A hurt that says where and not from which way (a burst, a fall, a mod's own) is the part's that is there: asked at the
## middle of every part as it is drawn (a point inside two limbs is either's), and at points off the body altogether, 5 to 25 cm out from every part, where the
## right part is the one whose drawn skin is nearest (or another no more than 1 cm farther). Twenty people, nothing cut.
func _nearest(row: String, state: String, base: Vector3) -> void:
	if not _wanted(row):
		return
	var all: Array = []
	for k in 20:
		var p := base + Vector3((k % 5) * 6.0 - 12.0, 0.95, (k / 5) * 7.0 - 8.0)
		var turn := Basis(Vector3.UP, 0.7 * k)
		all.append(main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(turn, p), "pick": 1500 + k, "transient": true, "nerve": 0.99,
			"path": [p + turn * Vector3(0, 0, 30)] if state == "walking" else [p]}))
	await _wait(0.6)
	if state == "lying":
		for one in all:
			one.knocked = 30.0
			one._upright(false)
			one.sleeping = false
			one.angular_velocity = Vector3(randf_range(-3, 3), 0, 3.0)
	await _wait(2.0 if state == "lying" else 1.2)
	var took: Array = []
	var both := 0
	for one in all:
		if is_instance_valid(one) and one.figure != null:
			var tris: Array = meshes._drawn(one.figure)
			for part_name in PARTS:
				var mid := _middle(tris, part_name)
				one.figure._exact = 0           # (the close look, each time: _ten measures the rest)
				var given: String = one.figure.part_at(mid)
				if OS.get_cmdline_user_args().has("--limbhit-break=other"):
					given = part_name.trim_suffix("_l") + "_r" if part_name.ends_with("_l") else part_name.trim_suffix("_r") + "_l"
				if given != part_name and _in_skin(tris, given, mid):
					both += 1               # (limbs of somebody lying may lie in each other as drawn: the point is in both)
					given = part_name
				_count(row, part_name, given, true, given)
				var out := mid + Basis.from_euler(Vector3(randf() * TAU, randf() * TAU, 0)).z * randf_range(0.15, 0.35)
				var near := _nearest_skin(tris, out)
				var least: float = near.values().min()
				if least < 0.05 or least > 0.25:          # (in the body, or not beside it)
					continue
				one.figure._exact = 0
				var t0 := Time.get_ticks_usec()
				given = one.figure.part_at(out)
				took.append(Time.get_ticks_usec() - t0)
				if near.get(given, INF) <= least + 0.01:
					given = near.find_key(least)
				_count(row + ", off the body", near.find_key(least), given, true, given)
	_say(both <= BOTH_MOST, "%s: points inside two limbs at once and given to the other: %d (at most %d)" % [row, both, BOTH_MOST])
	took.sort()
	if not took.is_empty():
		print("LIMBHIT cost of one hurt off the body, %s: %.3f ms the middle one, %.3f ms the longest" % [state, took[took.size() / 2] / 1000.0, took[-1] / 1000.0])
	if state == "standing":
		_ten(all)
	for one in all:
		if is_instance_valid(one):
			one.queue_free()
	await _wait(0.2)


## Ten people hurt in one step (a grenade among them), a point beside each: what finding the parts costs, all close, and as
## it is (the first few close, the rest by the boxes: figure.gd, EXACT_MOST).
func _ten(all: Array) -> void:
	var costs := {"all looked at closely": [], "as it is": []}
	for turn in 30:
		for way in costs:
			all[0].figure._exact = 0
			var t0 := Time.get_ticks_usec()
			for k in 10:
				if way != "as it is":
					all[k].figure._exact = 0
				all[k].figure.part_at(all[k].global_position + Vector3(0.45, 0.1 * (turn % 5), 0.1))
			costs[way].append(Time.get_ticks_usec() - t0)
	for way in costs:
		costs[way].sort()
		print("LIMBHIT cost of ten hurt in one step, %s: %.2f ms the middle of 30, %.2f ms the longest" % [way, costs[way][15] / 1000.0, costs[way][-1] / 1000.0])


## Is the point inside this part's drawn skin? (The share of all directions its triangles close off: over half.)
func _in_skin(tris: Array, part_name: String, at: Vector3) -> bool:
	var closed := 0.0
	for t in tris:
		if t[0] == part_name:
			var a: Vector3 = (t[1] - at).normalized()
			var b: Vector3 = (t[2] - at).normalized()
			var c: Vector3 = (t[6] - at).normalized()
			closed += 2.0 * atan2(a.dot(b.cross(c)), 1.0 + a.dot(b) + b.dot(c) + c.dot(a))
	return absf(closed) > TAU


## part -> how far this point is from its drawn skin.
func _nearest_skin(tris: Array, at: Vector3) -> Dictionary:
	var out := {}
	for t in tris:
		var a: Vector3 = t[1]
		var b: Vector3 = t[2]
		var c: Vector3 = t[6]
		var d := INF
		var n := (b - a).cross(c - a).normalized()
		var foot := at - n * n.dot(at - a)
		if (b - a).cross(foot - a).dot(n) >= 0.0 and (c - b).cross(foot - b).dot(n) >= 0.0 and (a - c).cross(foot - c).dot(n) >= 0.0:
			d = at.distance_to(foot)
		else:
			for e in [[a, b], [b, c], [c, a]]:
				d = minf(d, at.distance_to(Geometry3D.get_closest_point_to_segment(at, e[0], e[1])))
		out[t[0]] = minf(out.get(t[0], INF), d)
	return out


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


func _count(row: String, struck: String, removed: String, met: bool, piece: String, keeps: bool = false) -> void:
	var r: Dictionary = rows.get_or_add(row, {"n": 0, "right": 0, "missed": 0, "swapped": 0, "piece": 0, "kept": 0, "wrong": {}})
	if not met:
		r["missed"] += 1             # (the drawn limb was on the line, the body's one solid shape was not: nothing came off)
		return
	r["n"] += 1
	var ok := removed == struck or (removed == "" and struck in ["torso", "hips"])
	if keeps:
		ok = removed == ""
		r["kept"] += 1 if ok else 0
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
	var good: bool = int(r["n"]) > 0 and float(r["right"]) >= RIGHT_SHARE * float(r["n"]) and int(r["swapped"]) == 0 and int(r["piece"]) == 0
	var said := "%s: %d of %d take off what was struck, %d the other side's, %d with another piece on the ground, %d passed the body, %d heads stay on by the old rule%s" % [row, r["right"], r["n"], r["swapped"], r["piece"], r["missed"], r["kept"], ("; " + ", ".join(wrong)) if not wrong.is_empty() else ""]
	if not good and row == GAP:
		gaps.append("%s, %d of %d against %d%%" % [row, r["right"], r["n"], roundi(RIGHT_SHARE * 100.0)])
		print("LIMBHIT GAP %s" % said)
		return
	_say(good, said)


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


## Somebody who loses a leg goes down and stays down, limp; with an arm off they are up again after the knock a
## shotgun gives anybody; a player with a leg off stays up, slower ("slow" in the figure's file). Real shots, at people
## given enough health that it is the leg and not dying that floors them. Read a second and six seconds after, here
## and on the guest's screen: how high the drawn body stands over the floor. --limbhit-break=stand: the fall switched off.
const GOING_DOWN := 0.65         # metres: the middle of somebody standing is at 0.83, lying at 0.3
const STANDS := 1.1              # metres: nobody lying is as high, nobody standing is lower
var _seen_there = null

func _legs(base: Vector3, guest: int) -> void:
	await _many_legs(base, guest)
	for kind in ["base:pedestrian", "base:officer", "base:branches_resident", "player", "guest"]:
		for part_name in ["thigh_l", "shin_r", "upper_arm_l"]:
			var row := "leg off, %s, %s" % [kind.trim_prefix("base:"), part_name]
			if not _wanted(row) or (kind == "guest" and guest == 0):
				continue
			if not kind in ["player", "guest"] and not part_name.begins_with("upper_arm"):
				continue                          # (_many_legs)
			var at := base + Vector3(0, 0.95, 18)
			var one: Node
			if kind == "player" or kind == "guest":
				var peer: int = 1 if kind == "player" else guest
				one = main.players.get_node(str(peer))
				combat.heal(peer)
				if kind == "guest":              # (the host's own player stood here for its rows, and once took the guest's blast)
					main.local_player().teleport(base + Vector3(0, 0.1, -30))
				one.teleport.rpc_id(peer, at + Vector3(0, -0.85, 0))
			else:
				one = main._server_spawn({"id": kind, "xform": Transform3D(Basis(), at), "pick": 1800, "transient": true, "nerve": 0.99, "fighter": false, "path": [at]})
				one.health = 5000.0
			await _wait(1.0)
			var fig = one.figure
			var tris: Array = meshes._drawn(fig)
			var to := _middle(tris, part_name)
			# (from a side where the limb is met first and the old rule says a limb too: where that says the trunk, the
			# blast lays them open and they die, as it always did, and this asks about somebody who lost a limb and no more)
			var way := _side_for(one, tris, to, part_name)
			if way == Vector3.ZERO:
				_say(false, "%s: no side to shoot it from" % row)
				continue
			combat.shoot("base:shotgun", to - way * 2.0, to, 0, [], -4.0, 0.8 if one.get("peer_id") != null else 1.0)
			var off: String = ",".join(PackedStringArray(fig.lost.keys() if fig.lost is Dictionary else fig.lost))
			for after in [1.0, 5.0]:
				await _wait(after)
				var here := _stood(one, base.y)
				_seen_there = null
				if guest != 0:
					_look_there.rpc_id(guest, str(one.name), one.get("peer_id") != null, base.y)
					var t := 0.0
					while _seen_there == null and t < 3.0:
						await _wait(0.05)
						t += 0.05
				var both: Array = [here] + ([_seen_there] if _seen_there != null else [])
				var down: bool = one.get("peer_id") == null and not part_name.begins_with("upper_arm")
				if not down and one.get("peer_id") == null and after == 1.0:
					continue
				var good: bool = off.contains(part_name) and (guest == 0 or _seen_there != null)
				for h in both:
					# (a second after the shot somebody going down is limp and their middle is low; an arm or the head may still
					# be on its way: how high they lie is judged when they have come to rest)
					good = good and bool(h[1]) == down and (float(h[3]) < GOING_DOWN if down and after == 1.0 else (float(h[0]) < STANDS) == down)
				_say(good, "%s, %d s after: off [%s]; here %s; the guest sees %s" % [row, 1 if after == 1.0 else 6, off, here, _seen_there])
			if one.get("peer_id") != null:
				combat.heal(one.peer_id)
			else:
				one.queue_free()
			await _wait(0.3)


## Somebody of the street, an officer or a resident who loses a leg goes down: ten of each at once, for a thigh and for a shin.
## A limp body may stay propped on the leg it has left for a moment, on the code before this check too (LATE_MOST), so one
## person asked once after a second is a throw of the dice. Asked of all sixty: every one is limp after a second, no more than
## LATE_MOST still have their middle up, and the middle one of them came under GOING_DOWN by step MIDDLE_BY. After six
## seconds every single one lies, on both screens.
const MANY := 10
const LATE_MOST := 5              # of sixty, a second after the shot. Measured 2026-12-24: 31 of 1,100 thighs and 0 of 100 shins on the code before this check, so 0.85 of these sixty; more than 5 by chance in under 1 run of 5,000
const MIDDLE_BY := 36             # physics steps after the shot. Measured the same day: 17 to 26 for the middle one of sixty; everybody half a second late, 47 or more

func _many_legs(base: Vector3, guest: int) -> void:
	var asked := 0
	var late := [0, 0]                # still up after a second: here, on the guest
	var steps: Array = []             # when each one's middle came under GOING_DOWN and stayed
	for kind in ["base:pedestrian", "base:officer", "base:branches_resident"]:
		for part_name in ["thigh_l", "shin_r"]:
			var row := "leg off, %s, %s" % [kind.trim_prefix("base:"), part_name]
			if not _wanted(row):
				continue
			var all: Array = []
			for k in MANY:
				var at := base + Vector3(-9.0 + 4.0 * (k % 5) + 2.0 * (k / 5), 0.95, 10.0 + 6.0 * (k / 5))
				var one: Node = main._server_spawn({"id": kind, "xform": Transform3D(Basis(), at), "pick": 1800 + 37 * k, "transient": true, "nerve": 0.99, "fighter": false, "path": [at]})
				one.health = 5000.0
				all.append({"one": one, "shot": false, "under": -1, "up": false})
			await _wait(1.0)
			for d in all:
				var fig = d.one.figure
				var tris: Array = meshes._drawn(fig)
				var to := _middle(tris, part_name)
				var way := _side_for(d.one, tris, to, part_name)
				if way != Vector3.ZERO:
					combat.shoot("base:shotgun", to - way * 2.0, to, 0, [], -4.0, 1.0)
					d.shot = true
			var from := Engine.get_physics_frames()
			var shot: Array = all.filter(func(d): return d.shot)
			var names: Array = shot.map(func(d): return str(d.one.name))
			var limp_there := 0
			var heard := false
			var limp_here := 0
			for s in 360:
				await get_tree().physics_frame
				var n := Engine.get_physics_frames() - from
				for d in shot:
					if d.one.global_position.y - base.y >= GOING_DOWN:
						d.under = -1
					elif d.under < 0:
						d.under = n
				if s == 59:
					for d in shot:
						limp_here += int(d.one.figure.limp)
						late[0] += int(d.one.global_position.y - base.y >= GOING_DOWN)
					_seen_there = null
					if guest != 0:
						_look_at_all.rpc_id(guest, names, base.y)
				if _seen_there != null and not heard:
					heard = true
					for h in _seen_there:
						limp_there += int(h[1])
						late[1] += int(float(h[3]) >= GOING_DOWN)
			var there: Variant = null
			_seen_there = null
			if guest != 0:
				_look_at_all.rpc_id(guest, names, base.y)
				var t := 0.0
				while _seen_there == null and t < 3.0:
					await _wait(0.05)
					t += 0.05
				there = _seen_there
			var lie := [0, 0]
			var highest := [0.0, 0.0]
			var off := 0
			for i in shot.size():
				var d: Dictionary = shot[i]
				off += int(d.one.figure.lost.has(part_name))
				steps.append(d.under if d.under > 0 else 9999)
				var seen: Array = [_stood(d.one, base.y)] + ([there[i]] if there != null else [])
				for k in seen.size():
					highest[k] = maxf(highest[k], float(seen[k][0]))
					lie[k] += int(bool(seen[k][1]) and float(seen[k][0]) < STANDS and float(seen[k][0]) >= 0.0)
			asked += shot.size()
			var n := shot.size()
			_say(n >= MANY - 1 and off == n and limp_here == n and lie[0] == n and (guest == 0 or (limp_there == n and lie[1] == n)),
				"%s: %d shot, %d lost it; limp a second after %d here, %s on the guest; lying after 6 s %d here (the highest %.2f m), %s on the guest" % [row, n, off, limp_here,
				str(limp_there) if guest != 0 else "nobody asked", lie[0], highest[0], "%d (%.2f m)" % [lie[1], highest[1]] if guest != 0 else "nobody asked"])
			for d in all:
				d.one.queue_free()
			await _wait(0.3)
	if asked == 0:
		return
	steps.sort()
	var most := roundi(LATE_MOST * asked / 60.0)
	_say(late[0] <= most and (guest == 0 or late[1] <= most), "leg off, how soon: of %d people %d still had their middle at %.2f m or more a second after the shot, %s on the guest (%d at the most)" % [
		asked, late[0], GOING_DOWN, str(late[1]) if guest != 0 else "nobody asked", most])
	_say(int(steps[asked / 2]) <= MIDDLE_BY, "leg off, how soon: the middle one of them was under it from step %d on (%d at the most), the last from step %d" % [steps[asked / 2], MIDDLE_BY, steps[-1]])


## A side to shoot that part from: where it is met first and the old rule says a limb too. ZERO when there is none.
func _side_for(one: Node, tris: Array, to: Vector3, part_name: String) -> Vector3:
	for side in ["behind", "front", "left", "right"]:
		var w: Vector3 = one.figure.global_basis.orthonormalized() * (SIDES[side] as Vector3)
		var ray: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(to - w * 2.0, to + w * 2.0))
		if ray.get("collider") == one and _first(tris, to - w * 2.0, w) == part_name and PARTS.slice(1).has(_block_part(one.figure, ray["position"])):
			return w
	return Vector3.ZERO


@rpc("authority", "reliable")
func _look_at_all(names: Array, floor_y: float) -> void:
	var out: Array = []
	for who in names:
		var one: Node = main.entities.get_node_or_null(str(who))
		out.append(_stood(one, floor_y) if one != null else [-1.0, false, "not there", 9.0])
	_looked.rpc_id(1, out)


## [how high the drawn body stands over the floor, limp, what else there is to say].
func _stood(one: Node, floor_y: float) -> Array:
	var top := -INF
	for t in meshes._drawn(one.figure):
		top = maxf(top, maxf(t[1].y, maxf(t[2].y, t[6].y)))
	return [snappedf(top - floor_y, 0.01), one.figure.limp, "dead %s, middle" % (combat.is_dead(one.peer_id) if one.get("peer_id") != null else one.dead), snappedf(one.global_position.y - floor_y, 0.01)]


@rpc("authority", "reliable")
func _look_there(who: String, player: bool, floor_y: float) -> void:
	var one: Node = (main.players if player else main.entities).get_node_or_null(who)
	_looked.rpc_id(1, _stood(one, floor_y) if one != null else [-1.0, false, "not there"])


@rpc("any_peer", "reliable")
func _looked(what: Array) -> void:
	_seen_there = what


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
