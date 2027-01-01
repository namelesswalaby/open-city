extends Node
## Check: the limb that comes off (walaby's play test, 2026-12-17: "severed limbs appear as v1 body
## type block parts, not the revised v2"). Both halves, headless, with the drawn bodies built:
##     -- --host --limbmatch --draw-bodies --port=N               the host (waits up to 60 s for a guest)
##     -- --join=127.0.0.1 --limbmatch --draw-bodies --port=N     the guest, beside it
##     -- --host --limbmatch --limbmatch-solo --draw-bodies           the host alone
##     -- ... --limbmatch-break=blocks                                   made fault, on both: the old model's parts are shown again
## Four street people of different outfits and builds, a resident of the Branches, an officer, an android and
## each player lose every part that comes off, one after another: on their feet, then lying loose. Before
## and after each, this machine works out from the meshes themselves what is drawn (every triangle
## where its bone puts it, in the colour its material gives it; nothing is asked of the figure):
##   L1  the person still wears the rest of their skin, and shows no part of the old block model
##   L2  the piece has the skin that limb had: the same area (AREA) and colours (COLOUR), and starts
##       where the limb was (PLACE)
##   L3  its length and width are the limb's before the cut (SIZE; a tenth would do)
##   L4  the lost limb is not drawn on the body
##   L5  a raw end within STUMP of the joint, on the body and on the piece, no wider than the limb
##     -- --host --limbmatch --limbmatch-late --draw-bodies     a guest who joins when limbs are already off is shown the same:
##                                             the rest of the skin, a raw end at each joint. Start the guest
##                                             (the line above) after "LIMBMATCH late: waiting" prints
## An android wears its own model, so its piece is that model's part; so does a person whose figure asks for no skin. Then six limbs off two people of one
## design at once: what that takes, the first time and the second.
## --limbmatch-share=2, on the host: the second six painted people alone, and so on (the sweep runs every share).
## --limbmatch-dump=FOLDER writes every triangle, raw ends too, of the body and the piece after each cut there (host only).
## The last line is LIMBMATCH: PASS or LIMBMATCH: FAIL (n).

const PARTS := ["forearm_l", "upper_arm_l", "forearm_r", "upper_arm_r", "shin_l", "thigh_l", "shin_r", "thigh_r", "head"]
const AREA := 0.03
const SIZE := 0.015
const COLOUR := 0.02
const PLACE := 0.03
const STUMP := 0.13

const SHARE := 6                     # painted people in one run: each takes about 23 s with a guest
var main: Node
var combat: Node
var failed := 0
var solo := false
var late := false
var _before := {}                # what this machine drew of the part before the cut
var _known := {}
var _report = null
var _meshes := {}                # mesh -> its arrays


func run(m: Node) -> void:
	main = m
	combat = m.combat
	var rig: GDScript = load("res://core/human_rig.gd")
	if OS.get_cmdline_user_args().has("--limbmatch-break=blocks"):
		rig.set("blocks_again", true)
	if not multiplayer.is_server():
		_guest_half()
		return
	solo = OS.get_cmdline_user_args().has("--limbmatch-solo")
	late = OS.get_cmdline_user_args().has("--limbmatch-late")
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:dodging", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var guest := 0
	var at: Vector3 = main.local_player().global_position
	if not solo:
		if late:
			await _before_guest(at)
		var waited := 0.0
		while multiplayer.get_peers().is_empty() and waited < (150.0 if late else 60.0):
			await _wait(0.5)
			waited += 0.5
		_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
		if not multiplayer.get_peers().is_empty():
			guest = multiplayer.get_peers()[0]
	await _wait(2.0)
	if guest != 0:
		if late:
			await _joined_late(guest)
	if late:
		_finish(guest)
		return
	var stage := [["street 1", "base:pedestrian", 1001], ["street 2", "base:pedestrian", 1007], ["street 3", "base:pedestrian", 1012], ["street 4", "base:pedestrian", 1020],
		["resident", "base:branches_resident", 1003], ["officer", "base:officer", 1004], ["android", "base:android_officer", 1005]]
	var share := _share()
	if share > 1:                      # (the first share takes the others too)
		stage = []
	var everybody := _painted()
	stage.append_array(everybody.slice((share - 1) * SHARE, share * SHARE))
	_say(not stage.is_empty(), "share %d: painted people %d to %d of %d" % [share, (share - 1) * SHARE + 1, mini(share * SHARE, everybody.size()), everybody.size()])
	if share == 1:
		_every_share_runs(everybody.size())
	var i := 0
	for loose in [false, true]:
		for s in stage:
			i += 1
			var one: Node = await _person(at + Vector3(4.0 + (i % 7) * 2.0, 1, 4.0), s[1], s[2])
			if one == null or one.figure == null:
				_say(false, "%s: is there" % s[0])
				continue
			if str(s[0]).begins_with("painted "):
				_say("painted " + str(one.figure.painted.get("name", "")) == s[0], "%s: is in their own painted skin, not the old body" % s[0])
			if one.figure.human != null and not loose:
				print("LIMBMATCH %s wears design %d, build %s" % [s[0], one.figure.human.style, one.figure.size])
			await _take_apart(s[0], one, 0, guest, loose)
		if share > 1:
			continue
		await _take_apart("player", main.local_player(), 1, guest, loose)
		if guest != 0:
			await _take_apart("guest's player", main.players.get_node(str(guest)), guest, guest, loose)
	if share > 1:
		_finish(guest)
		return
	# Somebody whose figure asks for no such skin (a mod's own person) comes apart as they always did.
	# (Taken out of the figure's data here alone, so this one is judged on the host only.)
	var def: Dictionary = Mods.data("figures")["base:person"]
	var rig_was = def["human_rig"]
	for loose in [false, true]:
		def.erase("human_rig")
		var plain: Node = await _person(at + Vector3(4, 1, 7), "base:pedestrian", 1009)
		def["human_rig"] = rig_was
		_say(plain != null and plain.figure != null and plain.figure.human == null, "no new skin: is there, on the old model")
		await _take_apart("no new skin", plain, 0, 0, loose)
	await _six(at)
	_finish(guest)


## Which share of the painted people this run takes apart: --limbmatch-share=2 is the second six. With no switch, the first.
func _share() -> int:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--limbmatch-share="):
			return maxi(1, int(arg.get_slice("=", 1)))
	return 1


## The sweep holds a run for every share, or the newest people would be taken apart by nobody.
func _every_share_runs(people: int) -> void:
	var listed := FileAccess.get_file_as_string("res://tools/sweep.json")
	for n in range(2, ceili(float(people) / SHARE) + 1):
		_say(listed.contains("\"--limbmatch-share=%d\"" % n), "tools/sweep.json runs share %d" % n)


## One of each painted person (human_rig.painted): the first pick whose street design they have taken.
func _painted() -> Array:
	var out := []
	var conf: Dictionary = Mods.data("figures")["base:person"]["human_rig"]
	var figure: GDScript = load("res://core/figure.gd")
	for number in conf.get("painted", {}):
		for pick in range(1001, 9000):
			if "%02d" % (1 + figure.number_for(pick, "street body") % int(conf.count)) == number:
				out.append(["painted " + str(conf.painted[number].name), "base:pedestrian", pick])
				break
	return out


func _finish(guest: int) -> void:
	print("LIMBMATCH: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	if guest != 0:
		_end.rpc()
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 else 1)


func _person(at: Vector3, kind: String, pick: int) -> Node:
	var spot: Vector3 = main.ground(at)
	var one: Node = main._server_spawn({"id": kind, "xform": Transform3D(Basis(), spot + Vector3.UP * 0.95), "path": [spot], "pick": pick, "transient": true})
	await _wait(0.6)
	return one


## A guest who joins when the limbs are already off: a person on their feet, one lying loose and the
## host's player have each lost some before anybody else is in.
var _late: Array = []

func _before_guest(at: Vector3) -> void:
	for one in [["on their feet", 1001, "forearm_l,shin_r", false], ["lying", 1007, "upper_arm_r,forearm_r,head", true]]:
		var body: Node = await _person(at + Vector3(-4.0 - _late.size() * 2.0, 1, 4.0), "base:pedestrian", one[1])
		if one[3]:
			body.knocked = 300.0
			body._upright(false)
			body.sleeping = false
			body.angular_velocity = Vector3(0.3, 0.1, 3.0)
		body.lost = one[2]
		body._show_lost(false)
		_late.append([one[0], str(body.name), false, str(one[2]).split(",")])
	combat.lost[1] = ["forearm_r", "shin_l"]
	main.local_player().show_lost(combat.lost[1])
	Net.share("lost", combat.lost)
	_late.append(["the host's player", "1", true, PackedStringArray(["forearm_r", "shin_l"])])
	_say(multiplayer.get_peers().is_empty(), "joining late: the limbs were off before the guest was in")
	print("LIMBMATCH late: waiting")


func _joined_late(guest: int) -> void:
	await _wait(2.0)
	for one in _late:
		var here := _as_left(one[1], one[2], one[3])
		_report = null
		_left_there.rpc_id(guest, one[1], one[2], one[3])
		var t := 0.0
		while _report == null and t < 8.0:
			await _wait(0.2)
			t += 0.2
		for side in [["host", here], ["guest", _report if _report != null else {}]]:
			var r: Dictionary = side[1]
			var good: bool = r.has("rest") and r["skin"] and r["old"] < 0.0005 and r["limb"] < 0.0005 and r["gap"] < STUMP and absf(float(r["rest"]) - float(here["rest"])) < AREA * float(here["rest"])
			_say(good, "joining late, %s, %s: the rest of their skin %.3f m2 (the host's %.3f), old blocks %.3f, the lost limbs %.3f, the farthest raw end %.2f m from its joint" % [one[0], side[0],
				r.get("rest", -1.0), here["rest"], r.get("old", -1.0), r.get("limb", -1.0), r.get("gap", 99.0)])
	combat.heal(1)
	for one in _late:
		if not one[2]:
			main.entities.get_node(one[1]).queue_free()
	await _wait(0.5)


## What a body that has lost `names` shows.
func _as_left(key: String, player: bool, names: PackedStringArray) -> Dictionary:
	var body := _body(key, player)
	if body == null or body.figure == null:
		return {}
	var out := {"skin": body.figure.human != null, "rest": 0.0, "old": 0.0, "limb": 0.0, "gap": 0.0}
	for t in _drawn(body.figure):
		if t[0] != "":
			out["old" if not t[5] else ("limb" if names.has(t[0]) else "rest")] += t[3]
	if body.figure.human != null:
		var raw := _raw(body.figure)
		for n in names:
			if n == "forearm_r" and names.has("upper_arm_r"):       # (it went with the arm)
				continue
			var near := 99.0
			for r in raw:
				near = minf(near, r.distance_to(_joint(body.figure, n).origin))
			out["gap"] = maxf(out["gap"], near)
	return out


@rpc("authority", "reliable")
func _left_there(key: String, player: bool, names: PackedStringArray) -> void:
	_answer.rpc_id(1, _as_left(key, player, names))


## Six limbs off at once, twice: the first body of a design has its limbs cut from the skin, the next finds them made.
func _six(at: Vector3) -> void:
	for turn in ["the first of a design", "the next of that design"]:
		var one: Node = await _person(at + Vector3(6, 1, 9), "base:pedestrian", 1033)
		var worst := 0.0
		var t0 := Time.get_ticks_usec()
		one.lost = "forearm_l,forearm_r,upper_arm_l,upper_arm_r,shin_l,shin_r"
		one._show_lost(false)
		var took := (Time.get_ticks_usec() - t0) / 1000.0
		var last := t0
		for i in 12:
			await get_tree().process_frame
			worst = maxf(worst, (Time.get_ticks_usec() - last) / 1000.0)
			last = Time.get_ticks_usec()
		print("LIMBMATCH six limbs at once, %s: %.1f ms to cut them, longest frame %.1f ms" % [turn, took, worst])
		one.queue_free()
		await _wait(0.3)


@rpc("authority", "call_local", "reliable")
func _loosen(peer: int) -> void:
	var p: Node = main.players.get_node_or_null(str(peer))
	if p != null:
		p._limp.start()


@rpc("authority", "call_local", "reliable")
func _tighten(peer: int) -> void:
	var p: Node = main.players.get_node_or_null(str(peer))
	if p != null:
		p._limp.stop(0.0)


## Every part off one body, one after another, judged on each machine.
func _take_apart(who: String, body: Node, peer: int, guest: int, loose: bool) -> void:
	var what := who + (", lying" if loose else "")
	if loose and peer == 0:
		body.knocked = 90.0
		body._upright(false)
		body.sleeping = false
		body.angular_velocity = Vector3(0.3, 0.1, 3.0)
		await _wait(1.5)
	elif loose:
		_loosen.rpc(peer)
		await _wait(1.0)
	var cut: Array = []
	for part_name in PARTS:
		if not is_instance_valid(body) or not body.figure.parts.has(part_name):
			continue
		var key: String = str(peer) if peer != 0 else str(body.name)
		_note(key, peer != 0, part_name)
		if guest != 0:
			_note_there.rpc_id(guest, key, peer != 0, part_name)
			await _wait(0.25)
		cut.append(part_name)
		if peer != 0:                         # (the way a hit tells it: core/combat.gd, core/npc.gd)
			combat.lost[peer] = cut.duplicate()
			_note(key, true, part_name)
			body.show_lost(combat.lost[peer])
			Net.share("lost", combat.lost)
		else:
			_note(key, false, part_name)       # (a body lying loose has moved since)
			body.lost = ",".join(cut)
			body._show_lost(false)
		var here := _seen(key, peer != 0, part_name)
		await _wait(0.2)
		here.merge(_body_seen(key, peer != 0, part_name))
		_judge(what, part_name, "host", here)
		if guest != 0:
			_report = null
			var t := 0.0
			while _report == null and t < 8.0:          # (the word of the cut may still be on its way)
				_look.rpc_id(guest, key, peer != 0, part_name)
				await _wait(0.4)
				t += 0.4
			_judge(what, part_name, "guest", _report if _report != null else {"why": "no answer"})
	if peer != 0:
		if loose:
			_tighten.rpc(peer)
		combat.heal(peer)
	elif is_instance_valid(body):
		body.queue_free()
	await _wait(0.4)


func _judge(what: String, part_name: String, where: String, r: Dictionary) -> void:
	if r.has("why"):
		_say(false, "%s %s, %s: %s" % [what, part_name, where, r["why"]])
		return
	var w: Dictionary = r["was"]
	var p: Dictionary = r["piece"]
	var bad: Array = []
	if absf(float(p["area"]) - float(w["area"])) > AREA * float(w["area"]):
		bad.append("L2 skin %.3f m2, was %.3f" % [p["area"], w["area"]])
	var by: Vector3 = ((p["size"] as Vector3) - (w["size"] as Vector3)).abs()
	if maxf(by.x, maxf(by.y, by.z)) > SIZE:
		bad.append("L3 size %s, was %s" % [_v(p["size"]), _v(w["size"])])
	var c: Vector3 = (p["colour"] as Vector3) - (w["colour"] as Vector3)
	if c.length() > COLOUR:
		bad.append("L2 colour %s, was %s" % [_v(p["colour"]), _v(w["colour"])])
	if (p["at"] as Vector3).distance_to(w["at"]) > PLACE + float(r["slack"]):
		bad.append("L2 starts %.2f m away" % (p["at"] as Vector3).distance_to(w["at"]))
	if r["old"] > 0.0005 and w["skin"]:
		bad.append("L1 %.2f m2 of the old block model shown on the body" % r["old"])
	if r["limb"] > 0.0005:
		bad.append("L4 the limb is still on the body")
	if absf(float(r["rest"]) - float(w["rest"])) > AREA * float(w["rest"]):
		bad.append("L1 the rest of the body %.3f m2, was %.3f" % [r["rest"], w["rest"]])
	if w["bleeds"]:
		for end in ["stump", "own_end"]:
			if float(r[end]) > STUMP:
				bad.append("L5 %s %s" % ["the stump's raw end" if end == "stump" else "the piece's raw end", "missing" if float(r[end]) > 90.0 else "%.2f m from the joint" % r[end]])
	_say(bad.is_empty(), "%s %s, %s: %s" % [what, part_name, where, "%s, %.3f m2, %d triangles" % ["the limb it had" if w["skin"] else "its own model's part", p["area"], p["count"]] if bad.is_empty() else "; ".join(bad)])


# ------------------------------------------------------------------ what is drawn, from the meshes
func _body(key: String, player: bool) -> Node:
	return main.players.get_node_or_null(key) if player else main.entities.get_node_or_null(key)


func _note(key: String, player: bool, part_name: String) -> void:
	_before = {}
	_known.clear()
	for p in get_tree().get_nodes_in_group("debris"):
		_known[p.get_instance_id()] = true
	var body := _body(key, player)
	if body == null or body.figure == null:
		return
	var fig = body.figure
	var names := _under(fig, part_name)
	var joint: Transform3D = _joint(fig, part_name)
	var d := _drawn(fig)
	_before = _sum(d.filter(func(t): return names.has(t[0])), joint.orthonormalized())
	_before["rest"] = _sum(d.filter(func(t): return t[0] != "" and not names.has(t[0])), joint)["area"]
	_before["at"] = joint.origin
	_before["joint"] = joint
	_before["on"] = str(fig.parts[part_name].get_parent().name)
	_before["hung"] = fig.parts[part_name].transform
	_before["names"] = names
	_before["skin"] = fig.human != null
	_before["bleeds"] = str(fig.def.get("blood", "#8a0a0a")) != ""


## The piece, in the frame it came off.
func _seen(key: String, player: bool, part_name: String) -> Dictionary:
	var body := _body(key, player)
	if _before.is_empty() or body == null:
		return {"why": "nobody there"}
	if body.figure.parts.has(part_name):
		return {"why": "the part is still on"}
	var piece: Node3D = null
	for p in get_tree().get_nodes_in_group("debris"):
		if not _known.has(p.get_instance_id()) and p.has_node(part_name):      # (it carries the old model's own node, shown or not)
			piece = p
	if piece == null:
		return {"why": "no piece came off"}
	# In the piece's own space: it is already on its way when a guest first sees it.
	_dump(piece, "%s_%s_piece" % [key.validate_filename(), part_name])
	# (Metres along the joint's own axes, before and after: a wide body lying down has slanted ones.)
	var own := piece.global_transform.orthonormalized()
	var t := _sum(_drawn(piece).filter(func(d): return d[0] != ""), own)
	var out := {"was": _before.duplicate(), "piece": t, "own_end": 99.0, "slack": 0.0 if multiplayer.is_server() else 0.05}      # (the guest's "before" is a frame old, and a body lying loose moves)
	t["at"] = piece.global_position
	for r in _raw(piece):
		out["own_end"] = minf(out["own_end"], r.distance_to(piece.global_position))
	return out


## The body it came off, a moment later.
func _body_seen(key: String, player: bool, part_name: String) -> Dictionary:
	var body := _body(key, player)
	if body == null or _before.is_empty():
		return {}
	var fig = body.figure
	var joint: Transform3D = _joint(fig, part_name)
	var out := {"limb": 0.0, "rest": 0.0, "old": 0.0, "stump": 99.0}
	_dump(fig, "%s_%s_body" % [key.validate_filename(), part_name])
	for t in _drawn(fig):
		if t[0] == "":
			continue
		elif fig.human != null and not t[5]:
			out["old"] += t[3]
		elif _before["names"].has(t[0]):
			out["limb"] += t[3]
		else:
			out["rest"] += t[3]
	for r in _raw(fig):
		out["stump"] = minf(out["stump"], r.distance_to(joint.origin))
	return out


func _joint(fig, part_name: String) -> Transform3D:
	if fig.human != null:
		var bone: String = {"head": "neck", "upper_arm_l": "upper_l", "upper_arm_r": "upper_r", "forearm_l": "fore_l", "forearm_r": "fore_r"}.get(part_name, part_name)
		return fig.human.global_transform * fig.human.get_bone_pose(fig.human.find_bone(bone))
	if fig.parts.has(part_name):
		return fig.parts[part_name].global_transform
	# (gone from the old model: where it hung on what is left, wherever that has gone since)
	return fig.parts[_before["on"]].global_transform * (_before["hung"] as Transform3D) if fig.parts.has(_before["on"]) else _before["joint"]


## A part and what hangs from it.
func _under(fig, part_name: String) -> Array:
	var out: Array = [part_name]
	for n in fig.parts[part_name].find_children("*", "Node3D", true, false):
		if fig.parts.has(str(n.name)):
			out.append(str(n.name))
	return out


const OF := {"neck": "head", "head": "head", "upper_l": "upper_arm_l", "fore_l": "forearm_l", "hand_l": "forearm_l", "upper_r": "upper_arm_r",
	"fore_r": "forearm_r", "hand_r": "forearm_r", "shoe_l": "shin_l", "shoe_r": "shin_r", "waist": "torso", "chest": "torso", "collar_l": "torso", "collar_r": "torso"}

## Every triangle drawn under a node: [[part, a, b, c's sum as its middle, area, is skin], ...]; the raw
## ends, holes and gashes are left out.
func _drawn(root: Node) -> Array:
	var out: Array = []
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null or mi.layers == 0 or not mi.is_visible_in_tree() or (not _marks_too and _is_mark(mi, root)):
			continue
		var bones: Skeleton3D = mi.get_parent() as Skeleton3D
		for s in mi.mesh.get_surface_count():
			var key := "%d/%d" % [mi.mesh.get_instance_id(), s]
			if not _meshes.has(key):
				_meshes[key] = mi.mesh.surface_get_arrays(s)
			var a: Array = _meshes[key]
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var index = a[Mesh.ARRAY_INDEX]
			var n: int = index.size() if index != null and index.size() > 0 else v.size()
			var mat = mi.get_active_material(s)
			if bones != null and a[Mesh.ARRAY_BONES] != null and index != null and index.size() > 0:
				_drawn_soft(out, mi, bones, a)
			elif bones != null and a[Mesh.ARRAY_BONES] != null:
				var of: PackedInt32Array = a[Mesh.ARRAY_BONES]
				var per := of.size() / v.size()
				var place: Array = []
				for b in bones.get_bone_count():
					place.append(bones.global_transform * bones.get_bone_pose(b))
				for i in range(0, n, 3):
					var b := of[i * per]
					var p: Vector3 = place[b] * v[i]
					var q: Vector3 = place[of[(i + 1) * per]] * v[i + 1]
					var r: Vector3 = place[of[(i + 2) * per]] * v[i + 2]
					var area := (q - p).cross(r - p).length() * 0.5
					if area > 1e-9:
						var bone := bones.get_bone_name(b)
						out.append([OF.get(bone, bone), p, q, area, _skin_colour(mat, a, i), true, r])
			else:
				var part := _part_of(mi, root)
				var c := _plain_colour(mat)
				for i in range(0, n, 3):
					var i0: int = index[i] if n != v.size() or (index != null and index.size() > 0) else i
					var i1: int = index[i + 1] if index != null and index.size() > 0 else i + 1
					var i2: int = index[i + 2] if index != null and index.size() > 0 else i + 2
					var p: Vector3 = mi.global_transform * v[i0]
					var q: Vector3 = mi.global_transform * v[i1]
					var r: Vector3 = mi.global_transform * v[i2]
					var area := (q - p).cross(r - p).length() * 0.5
					if area > 1e-9:
						out.append([part, p, q, area, c, false, r])
	return out


## The same for a smooth skin, each point tied to up to four bones (a painted person, core/painted_rig.gd): a triangle is
## of the part its corners follow most, and its "colour" is where on the one image it is painted.
func _drawn_soft(out: Array, mi: MeshInstance3D, bones: Skeleton3D, a: Array) -> void:
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var of: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var by: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var place: Array = []
	for b in bones.get_bone_count():
		place.append(bones.global_transform * bones.get_bone_pose(b) * mi.skin.get_bind_pose(b))
	var at := PackedVector3Array()
	for i in v.size():
		var p := Vector3.ZERO
		for j in range(4 * i, 4 * i + 4):
			if by[j] > 0.0:
				p += (place[of[j]] as Transform3D) * v[i] * by[j]
		at.append(p)
	for i in range(0, index.size(), 3):
		var share := {}
		for c in 3:
			for j in range(4 * index[i + c], 4 * index[i + c] + 4):
				var bone := bones.get_bone_name(of[j])
				var part: String = OF.get(bone, bone)
				share[part] = float(share.get(part, 0.0)) + by[j]
		var best: String = share.keys()[0]
		for part in share:
			if share[part] > share[best]:
				best = part
		var area := (at[index[i + 1]] - at[index[i]]).cross(at[index[i + 2]] - at[index[i]]).length() * 0.5
		if area > 1e-9:
			var m := (uv[index[i]] + uv[index[i + 1]] + uv[index[i + 2]]) / 3.0
			out.append([best, at[index[i]], at[index[i + 1]], area, Vector3(m.x, m.y, 0), true, at[index[i + 2]]])


func _dump(root: Node, file: String) -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--limbmatch-dump=") and multiplayer.is_server():
			var f := FileAccess.open(arg.get_slice("=", 1).path_join(file + ".txt"), FileAccess.WRITE)
			if f == null:
				return
			_marks_too = true
			for t in _drawn(root):
				var row: Array = []
				for v: Vector3 in [t[1], t[2], t[6], t[4]]:
					row.append_array(["%.4f" % v.x, "%.4f" % v.y, "%.4f" % v.z])
				f.store_line(" ".join(row))
			_marks_too = false


var _marks_too := false

func _is_mark(n: Node, root: Node) -> bool:
	while n != null and n != root:
		var s := str(n.name)
		if s.begins_with("Stump") or s.begins_with("Hole") or s.begins_with("Opened") or n is CPUParticles3D or n.has_meta("held"):
			return true
		n = n.get_parent()
	return false


func _part_of(n: Node, root: Node) -> String:
	return str(n.name) if n != root and (PARTS.has(str(n.name)) or str(n.name) in ["torso", "hips"]) else ""       # (a hat, a gun: no part of the body)


func _raw(root: Node) -> Array:
	var out: Array = []
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		if (str(mi.name).begins_with("Stump") or str(mi.get_parent().name).begins_with("Stump")) and mi.is_visible_in_tree():
			out.append(mi.global_position)
	return out


## The colour the people's shader gives a triangle (core/human_geometry.gd, CODE).
func _skin_colour(mat: ShaderMaterial, a: Array, i: int) -> Vector3:
	var uv: Vector2 = a[Mesh.ARRAY_TEX_UV][i]
	var c: Color = a[Mesh.ARRAY_COLOR][i]
	var role: String = ["", "skin", "shirt", "trousers", "shoes", "hair", "hat", ""][int(uv.x + 0.5) % 8]
	var worn = mat.get_shader_parameter(role) if role != "" else null
	if worn is Color and worn.a > 0.5:
		c = worn.srgb_to_linear() * (uv.y * uv.y)
	return Vector3(c.r, c.g, c.b)


func _plain_colour(mat) -> Vector3:
	var c = mat.get_shader_parameter("albedo") if mat is ShaderMaterial else (mat.albedo_color if mat is StandardMaterial3D else null)
	if not c is Color:
		return Vector3.ONE
	c = c.srgb_to_linear()
	return Vector3(c.r, c.g, c.b)


## Triangles added up, in the space of the joint (as it stood before the cut).
func _sum(tris: Array, joint: Transform3D) -> Dictionary:
	var inv := joint.affine_inverse()
	var box := AABB()
	var area := 0.0
	var colour := Vector3.ZERO
	var first := true
	for t in tris:
		area += t[3]
		colour += (t[4] as Vector3) * t[3]
		for p in [t[1], t[2], t[6]]:
			var q: Vector3 = inv * p
			box = AABB(q, Vector3.ZERO) if first else box.expand(q)
			first = false
	return {"area": area, "size": box.size, "colour": colour / maxf(area, 1e-9), "count": tris.size()}


# ------------------------------------------------------------------ the guest
var _piece_seen := {}

@rpc("authority", "reliable")
func _note_there(key: String, player: bool, part_name: String) -> void:
	_note(key, player, part_name)
	_piece_seen = {}
	var t := 0.0
	var caught := func(n: Node) -> void:        # (judged at the end of the very frame it is made in, before it has moved)
		if n is RigidBody3D and n.has_node(part_name):      # (not by its name: a second "Debris" is renamed)
			(func() -> void:
				if _piece_seen.is_empty():
					var r := _seen(key, player, part_name)
					if not r.has("why"):
						_piece_seen = r).call_deferred()
	get_tree().node_added.connect(caught)
	while _piece_seen.is_empty() and t < 8.0:   # (against the frame before)
		var body := _body(key, player)
		if body != null and body.figure != null and body.figure.parts.has(part_name):
			_note(key, player, part_name)
		await get_tree().process_frame
		t += get_process_delta_time()
	get_tree().node_added.disconnect(caught)


@rpc("authority", "reliable")
func _look(key: String, player: bool, part_name: String) -> void:
	if _piece_seen.is_empty():
		return
	var r := _piece_seen.duplicate()
	r.merge(_body_seen(key, player, part_name))
	_answer.rpc_id(1, r)


@rpc("any_peer", "reliable")
func _answer(r: Dictionary) -> void:
	_report = r


@rpc("authority", "reliable")
func _end() -> void:
	print("LIMBMATCH guest: done")
	get_tree().quit(0)


func _guest_half() -> void:
	var t := 0.0
	while t < 380.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("LIMBMATCH guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


func _v(v: Vector3) -> String:
	return "(%.2f, %.2f, %.2f)" % [v.x, v.y, v.z]


func _say(ok: bool, what: String) -> void:
	print("LIMBMATCH %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
