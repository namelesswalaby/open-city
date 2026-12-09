extends Node
## Development tool: damage by weapon (item 18). What each weapon does to a body, on the host:
##     godot --headless --path . -- --host --wounds --port=24611
## - a pistol round goes through a limb (and on into whoever stands behind, weaker) or lodges
##   in the trunk, and never takes a part off, however many land on the same leg;
## - a shotgun close up takes a limb off, or lays the torso open (which kills); from far off
##   it takes nothing off;
## - a grenade at someone's feet blows them apart (every limb a loose chunk, the trunk laid
##   open), and one further off hurts without taking anything off.
## Each check prints one WOUNDS line; the last line is WOUNDS: PASS or WOUNDS: FAIL (n).

var main: Node
var combat: Node
var failed := 0
var spot := Vector3.ZERO


func run(m: Node) -> void:
	main = m
	combat = m.combat
	# (base:bleeding too: since Iteration 506 a bullet wound bleeds, and the one behind, hit by the thigh
	# rounds, bled below 100 during the torso rounds; this check counts hits, tools/body_health.gd bleeding)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(2.0)
	spot = main.ground(Vector3(40, 1, 44))
	# A wide open place for it: well above the town, on a floor of our own.
	spot = Vector3(spot.x, spot.y + 60.0, spot.z)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(80, 1, 80)
	shape.shape = box
	floor_body.add_child(shape)
	main.add_child(floor_body)
	floor_body.global_position = spot + Vector3.DOWN * 0.5
	await _wait(0.3)

	var pierce_p := float(combat.weapons["base:pistol"].get("wounds", {}).get("pierce", 0.0))
	# --- how thick each part is, along a level shot from the front and from the side ---
	var one := await _person(Vector3(0, 0, 0))
	var depths := {}
	for part_name in ["torso", "hips", "head", "thigh_l", "upper_arm_r", "forearm_l", "shin_r"]:
		var mid: Vector3 = (one.figure.parts[part_name] as Node3D).global_transform * (one.figure.parts[part_name] as MeshInstance3D).mesh.get_aabb().get_center()
		var a: float = one.figure.path_through(part_name, mid - Vector3(0, 0, 1), Vector3(0, 0, 1))
		var b: float = one.figure.path_through(part_name, mid - Vector3(1, 0, 0), Vector3(1, 0, 0))
		depths[part_name] = [snappedf(a, 0.01), snappedf(b, 0.01)]
	print("WOUNDS the parts' depth front/side in metres: %s; a pistol round gets through %.2f m" % [depths, pierce_p])
	one.queue_free()

	# --- the pistol: eight rounds into one thigh, from 6 m in front; someone 2 m behind ---
	var front := await _person(Vector3(0, 0, 10))
	var behind := await _person(Vector3(0, 0, 12))
	var before: Dictionary = combat.wound_stats.duplicate()
	var behind_hurt := 0
	for i in 8:
		if not front.figure.parts.has("thigh_l"):
			break                        # (it came off: the check below fails)
		front.health = 100.0
		behind.health = 100.0
		var thigh: Vector3 = _mid(front, "thigh_l")
		combat.shoot("base:pistol", thigh + Vector3(0, 0, -6), thigh + Vector3(0, 0, 4), 0, [], 0.0, 1.0, 101 + i)
		await get_tree().physics_frame
		if behind.health < 100.0:
			behind_hurt += 1
	var through: int = combat.wound_stats["through"] - before["through"]
	_say(front.lost == "" and not front.figure.pulped, "a pistol never takes a leg off: eight rounds into one thigh, %.0f of it in wear, lost '%s'" % [front._wear.get("thigh_l", 0.0), front.lost])
	_say(through >= 6 and behind_hurt >= 6 and int(combat.wound_stats["out"] - before["out"]) >= 6,
		"a pistol round goes through a thigh and on: %d of 8 came out the far side, %d hurt the one behind, holes in %d, out %d" % [through, behind_hurt, combat.wound_stats["in"] - before["in"], combat.wound_stats["out"] - before["out"]])
	var holes: Array = front.figure.wounds.map(func(w): return "%s %s" % [w["part"], w["kind"]])
	_say(front.figure.wounds.size() >= 8, "the holes are kept on the figure for the art to draw: %d (%s ...)" % [front.figure.wounds.size(), ", ".join(holes.slice(0, 3))])
	# --- the pistol into the trunk: it lodges, and the one behind is left alone ---
	before = combat.wound_stats.duplicate()
	var behind_after := 0
	for i in 4:
		front.health = 100.0
		behind.health = 100.0
		var chest: Vector3 = _mid(front, "torso")
		combat.shoot("base:pistol", chest + Vector3(0, 0, -6), chest + Vector3(0, 0, 4), 0, [], 0.0, 1.0, 201 + i)
		await get_tree().physics_frame
		if behind.health < 100.0:
			behind_after += 1
	_say(int(combat.wound_stats["lodged"] - before["lodged"]) == 4 and behind_after == 0 and combat.wound_stats["through"] == before["through"],
		"a pistol round lodges in the torso: %d of 4 lodged, %d went through, the one behind hurt %d times" % [combat.wound_stats["lodged"] - before["lodged"], combat.wound_stats["through"] - before["through"], behind_after])
	front.queue_free()
	behind.queue_free()

	# --- the shotgun close up, at an arm from the side: a limb comes off ---
	var arm_one := await _person(Vector3(6, 0, 0))
	var blasts_needed := 0
	for i in 3:
		if arm_one.lost != "":
			break
		arm_one.health = 100.0
		var arm: Vector3 = _mid(arm_one, "upper_arm_r")
		var side := Vector3(1, 0, 0) if arm.x > arm_one.global_position.x else Vector3(-1, 0, 0)
		combat.shoot("base:shotgun", arm + side * 2.5, arm, 0, [], 0.0, 1.0, 301 + i)
		blasts_needed += 1
		await get_tree().physics_frame
	_say(arm_one.lost != "" and blasts_needed <= 2, "a shotgun at 2.5 m takes an arm off: lost '%s' after %d blast(s)" % [arm_one.lost, blasts_needed])
	arm_one.queue_free()
	# --- the shotgun close up, at the chest: the torso is laid open, and that kills ---
	var chest_one := await _person(Vector3(12, 0, 0))
	before = combat.wound_stats.duplicate()
	var chest_at: Vector3 = _mid(chest_one, "torso")
	combat.shoot("base:shotgun", chest_at + Vector3(0, 0, -2.5), chest_at, 0, [], 0.0, 1.0, 401)
	await get_tree().physics_frame
	_say(chest_one.figure.opened.has("torso") and chest_one.dead and int(combat.wound_stats["opened"] - before["opened"]) == 1,
		"a shotgun at 2.5 m lays the torso open: opened %s, dead %s, wear %.0f" % [chest_one.figure.opened, chest_one.dead, chest_one._wear.get("torso", 0.0)])
	chest_one.queue_free()
	# --- the shotgun from 8 m (past its "severs_within"), at an arm until the arm has taken more
	# than would take it off close up: nothing comes off, nothing opens ---
	var far_one := await _person(Vector3(18, 0, 0))
	var landed := 0.0
	var arm_health := float(far_one.figure.def.get("parts", {}).get("upper_arm_r", {}).get("health", 40.0))
	var far_blasts := 0
	while far_one._wear.get("upper_arm_r", 0.0) < arm_health * 1.5 and far_blasts < 40 and far_one.lost == "":
		far_one.health = 100.0
		var arm: Vector3 = _mid(far_one, "upper_arm_r")
		var side := Vector3(1, 0, 0) if arm.x > far_one.global_position.x else Vector3(-1, 0, 0)
		var was: float = far_one.health
		combat.shoot("base:shotgun", arm + side * 8.0, arm, 0, [], 0.0, 1.0, 501 + far_blasts)
		far_blasts += 1
		await get_tree().physics_frame
		landed += was - far_one.health
	_say(far_one.lost == "" and far_one.figure.opened.is_empty() and far_one._wear.get("upper_arm_r", 0.0) >= arm_health,
		"a shotgun from 8 m takes nothing off: %d blasts, %.0f harm in all, %.0f wear on the arm (it comes off at %.0f close up), lost '%s'" % [far_blasts, landed, far_one._wear.get("upper_arm_r", 0.0), arm_health, far_one.lost])
	far_one.queue_free()

	# --- a grenade at the feet: chunks and paste ---
	var feet_one := await _person(Vector3(-10, 0, 20))
	var debris_before := get_tree().get_nodes_in_group("debris").size()
	before = combat.wound_stats.duplicate()
	combat.explode(feet_one.figure.global_position + Vector3(0.4, 0.1, 0), {}, 0, "base:grenade_launcher")
	await get_tree().physics_frame
	var pieces: int = get_tree().get_nodes_in_group("debris").size() - debris_before
	var cut: Array = Array(feet_one.lost.split(",", false))
	_say(feet_one.figure.pulped and cut.size() >= 6 and feet_one.figure.opened.has("torso") and feet_one.dead and pieces >= 6 and int(combat.wound_stats["pulped"] - before["pulped"]) == 1,
		"a grenade at the feet blows them apart: %d parts off (%s), %d loose pieces, opened %s, dead %s" % [cut.size(), feet_one.lost, pieces, feet_one.figure.opened, feet_one.dead])
	# --- a grenade 5 m off: harm, nothing off ---
	var off_one := await _person(Vector3(-10, 0, 30))
	off_one.health = 400.0           # (to see what it does, not to kill)
	combat.explode(off_one.figure.global_position + Vector3(5.0, 0.3, 0), {}, 0, "base:grenade_launcher")
	await get_tree().physics_frame
	_say(off_one.lost == "" and not off_one.figure.pulped and off_one.health < 400.0, "a grenade 5 m away hurts (%.0f) and takes nothing off: lost '%s'" % [400.0 - off_one.health, off_one.lost])
	# --- the trunk in a direct blast (walaby, v0.154: "The torso seems to stay intact during a
	# direct explosion"): a grenade 0, 1 and 3 m from someone. Within the blast's "pulps_within"
	# the torso breaks into the figure file's "breaks" chunks; past "opens_within" it stays whole ---
	var bl: Dictionary = combat.weapons["base:grenade_launcher"]["blast"]
	var pulps_within := float(bl.get("pulps_within", 0.0))
	var opens_within := float(bl.get("opens_within", 0.0))
	var torso_spec: Dictionary = feet_one.figure.def.get("parts", {}).get("torso", {})
	var chunks_due := int(torso_spec.get("breaks", {}).get("chunks", 0)) if torso_spec.get("breaks") is Dictionary else 0
	print("WOUNDS the grenade's pulps_within %.1f m, opens_within %.1f m; the torso breaks into %d chunks" % [pulps_within, opens_within, chunks_due])
	var col := 0
	# (and one in front of the chest, between the two, which lays the torso open: from the side
	# the arm takes it, and comes off)
	for d in [0.0, 1.0, (pulps_within + opens_within) * 0.5, 3.0]:
		var one_more := await _person(Vector3(-20 - col * 10, 0, 20))
		col += 1
		one_more.health = 400.0
		var debris_was: Array = get_tree().get_nodes_in_group("debris")
		var between: bool = d > pulps_within and d <= opens_within
		combat.explode(one_more.figure.global_position + (Vector3(0, 1.2, -d) if between else Vector3(d, 0.1, 0)), {}, 0, "base:grenade_launcher")
		await get_tree().physics_frame
		var torso_chunks := 0
		for p in get_tree().get_nodes_in_group("debris"):
			if not debris_was.has(p) and str(p.get_meta("chunk_of", "")) == "torso":
				torso_chunks += 1
		var fig = one_more.figure
		var broken: Array = fig.get("broken") if fig.get("broken") is Array else []
		var torso_on: bool = fig.parts.has("torso")
		var opened: bool = fig.opened.has("torso")
		var state := "in %d pieces" % torso_chunks if broken.has("torso") else ("opened" if opened else ("whole" if torso_on else "gone"))
		if d <= pulps_within:
			_say(broken.has("torso") and not torso_on and chunks_due >= 2 and torso_chunks == chunks_due,
				"a grenade %.0f m from someone breaks the torso into chunks: %s (%d due), on the figure %s, %d parts off" % [d, state, chunks_due, torso_on, Array(one_more.lost.split(",", false)).size()])
		elif d > opens_within:
			_say(torso_on and not opened and broken.is_empty(), "a grenade %.0f m from someone leaves the torso whole: %s, %d parts off" % [d, state, Array(one_more.lost.split(",", false)).size()])
		else:
			_say(torso_on and opened and broken.is_empty(), "a grenade %.1f m from someone's chest lays the torso open: %s, lost '%s', torso wear %.0f" % [d, state, one_more.lost, one_more._wear.get("torso", 0.0)])
	# --- every wound was told to this machine's own figures, as it is to every machine ---
	var made: int = 0
	for k in ["in", "out", "lodged", "opened", "pulped"]:
		made += int(combat.wound_stats[k])
	_say(made > 0 and combat.wounds_seen == made and combat.wounds_kept == made, "every wound made was told and kept on its figure (%d made, %d told, %d kept)" % [made, combat.wounds_seen, combat.wounds_kept])
	print("WOUNDS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(1 if failed else 0)


## A pedestrian standing still at `offset` from the spot, facing -z, who stays put.
func _person(offset: Vector3) -> Node:
	var at := spot + offset + Vector3.UP * 0.9
	var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "transient": true})
	await _wait(0.3)
	someone.freeze = true
	someone.global_transform = Transform3D(Basis(), at)
	await get_tree().physics_frame
	return someone


## The middle of a part of someone, in the world.
func _mid(someone: Node, part_name: String) -> Vector3:
	var mi := someone.figure.parts[part_name] as MeshInstance3D
	return mi.global_transform * mi.mesh.get_aabb().get_center()


func _say(ok: bool, what: String) -> void:
	print("WOUNDS %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
