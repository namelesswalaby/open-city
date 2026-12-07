extends Node
## Development tool (item 80; walaby, 2026-12-06 20:15: "lots of curbs and sidewalks need
## fixing"): a person walks along a pavement and across a side road, driven, not counted.
##     -- --host --kerbwalk --map=base:region --port=24611     (no window; about a minute)
##     ... --kerbwalk-wall      a step PERSON_STEP high laid across each side road's mouth: must FAIL
##     ... --kerbwalk-at=72,54  that junction only (item 80, Iteration 264)
## At up to PLACES junctions of base:region where a kerbed way runs straight through (two arms
## opposite, within 10 degrees, both kerbed) and another arm meets it from one side, the host's
## own player is put on the through way's pavement on that side, START m short of the junction's
## join, facing along it, and walks (move_fwd held) straight on across the side arm's mouth to
## the pavement beyond. At each place:
##   - it gets there: within REACH m of a point START m past the far join, in TIME s;
##   - it is never held up: no STALL s in which it moves less than 0.5 m;
##   - it ends up on the pavement: its feet the kerb's height (within 0.1 m) over the road there.
## Ends KERBWALK: PASS or KERBWALK: FAIL (n).

const Ways := preload("res://core/ways.gd")

const PLACES := 6
const START := 6.0
const REACH := 1.5
const TIME := 25.0
const STALL := 2.0
const PERSON_STEP := 0.8
const ASIDE := 0.6               # a person held up steps this far aside (away from the road, then towards it) and tries again

var main: Node
var city: Node
var me: Node3D
var failed := 0
var said := 0
var wall := false
var in_line: Array = []          # walks that got through only by stepping aside: something stands on the pavement's middle line


func run(m: Node) -> void:
	main = m
	wall = OS.get_cmdline_user_args().has("--kerbwalk-wall")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var W = city.ways
	if W == null or W.list.is_empty():
		_say(false, "the map %s has ways with kerbs to walk along (run with --map=base:region)" % main.map_id)
		_end()
		return
	var J = W.junction_records()
	var picks: Array = []
	var keys: Array = J.records.keys()
	keys.sort()
	var only := ""                   # (--kerbwalk-at=i,j: that one junction only, all of its walks)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--kerbwalk-at="):
			only = arg.get_slice("=", 1)
	for j in keys:
		var rec: Dictionary = J.records[j]
		if only != "" and "%d,%d" % [j.x, j.y] != only:
			continue
		var pick := _pick(W, rec)
		if not pick.is_empty():
			picks.append(pick)
	print("KERBWALK %d junctions where a kerbed way runs through with a side road; walking at %d of them" % [picks.size(), mini(PLACES, picks.size())])
	_say(picks.size() > 0, "junctions to walk across: %d" % picks.size())
	var all := OS.get_cmdline_user_args().has("--kerbwalk-all")      # (every one of them, not PLACES)
	var step := 1 if all else maxi(1, picks.size() / PLACES)
	var n := 0
	var i := 0
	while i < picks.size() and (all or n < PLACES):
		await _walk(picks[i])
		n += 1
		i += step
	_end()


## A junction's walk, or {}: [from, to, the side arm's mouth, its name, kerb height].
func _pick(W, rec: Dictionary) -> Dictionary:
	var arms: Array = rec["arms"]
	if arms.size() < 3:
		return {}
	for a: Dictionary in arms:
		if int(a["way"]) < 0 or not W._kerbed(a):
			continue
		for c: Dictionary in arms:
			if c == a or int(c["way"]) < 0 or not W._kerbed(c):
				continue
			var ua: Vector2 = a["dir"]
			var uc: Vector2 = c["dir"]
			if ua.dot(uc) > -cos(deg_to_rad(10.0)):
				continue
			for b: Dictionary in arms:
				if b == a or b == c:
					continue
				var ub: Vector2 = b["dir"]
				var side := Vector2(-ua.y, ua.x)
				if side.dot(ub) < 0.0:
					side = -side
				if side.dot(ub) < 0.7:
					continue
				var off := (float(a["paved"]) + float(a["outer"])) * 0.5 + float(a["kerb_w"]) * 0.5
				var at: Vector2 = rec["at"]
				var from: Vector2 = at + ua * (float(a["join"]) + START) + side * off
				var to: Vector2 = at + uc * (float(c["join"]) + START) + side * off
				return {"key": rec["key"], "from": from, "to": to, "mouth": at + ub * (off / side.dot(ub)), "b_dir": ub, "b_half": float(b["paved"]), "kerb_h": float(a["kerb_h"]), "side_v": side, "side": "way %s" % b["way"] if int(b["way"]) >= 0 else "a street"}
	return {}


func _walk(p: Dictionary) -> void:
	var from: Vector2 = p["from"]
	var to: Vector2 = p["to"]
	var k := Vector2i(roundi(from.x / city.cell_size), roundi(from.y / city.cell_size))
	me.global_position = main.ground(Vector3(from.x, 0.0, from.y)) + Vector3.UP * 1.0
	me.velocity = Vector3.ZERO
	var waited := 0.0
	while not _loaded_round(k) and waited < 30.0:
		me.global_position = main.ground(Vector3(from.x, 0.0, from.y)) + Vector3.UP * 1.0
		me.velocity = Vector3.ZERO
		await get_tree().create_timer(0.25).timeout
		waited += 0.25
	var block: StaticBody3D = null
	if wall:
		# A step too high for a person, across the side arm's mouth, from the walk's line to the side road.
		var mouth: Vector2 = p["mouth"]
		var ub: Vector2 = p["b_dir"]
		block = StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1.0, PERSON_STEP * 2.0, ASIDE * 2.0 + 3.0)      # (thin along the walk, long across it: the sidesteps meet it too)
		cs.shape = box
		block.add_child(cs)
		add_child(block)
		var y: float = main.ground(Vector3(mouth.x, 0.0, mouth.y)).y
		block.global_transform = Transform3D(Basis(Vector3.UP, atan2(ub.x, ub.y)), Vector3(mouth.x, y, mouth.y))
	var dir := (to - from).normalized()
	var aside: Vector2 = p["side_v"]
	var tries: Array = []
	var res: Dictionary = {}
	for step_aside: float in [0.0, ASIDE, -ASIDE]:
		res = await _go(from + aside * step_aside, to + aside * step_aside, dir, float(p["kerb_h"]))
		tries.append("%.1f m aside: %s" % [step_aside, "through" if res["ok"] else "held up%s" % res["why"]])
		if res["ok"]:
			break
	if res["ok"] and tries.size() > 1:
		in_line.append("the junction %s: %s" % [p["key"], tries[0]])
	_say(res["ok"],
		"at the junction %s, along its pavement and across the side road (%s): got there %s (%.1f m off, in %.1f s), held up %.1f s at most (%.0f allowed), feet %.2f m over the road at the end (the kerb %.2f); %s" % [
			p["key"], p["side"], res["reached"], res["off"], res["t"], res["stall"], STALL, res["up"], float(p["kerb_h"]), "; ".join(tries)])
	if block != null:
		block.queue_free()


## One walk from `from` to `to`, move_fwd held: {ok, reached, off, t, stall, up, why}.
func _go(from: Vector2, to: Vector2, dir: Vector2, kerb_h: float) -> Dictionary:
	me.global_position = main.ground(Vector3(from.x, 0.0, from.y)) + Vector3.UP * 0.4
	me.velocity = Vector3.ZERO
	for i in 20:
		me.rotation.y = atan2(-dir.x, -dir.y)
		await get_tree().physics_frame
	Input.action_press("move_fwd")
	var t := 0.0
	var reached := false
	var last := Vector2(me.global_position.x, me.global_position.z)
	var last_t := 0.0
	var worst_stall := 0.0
	var dt := 1.0 / float(Engine.physics_ticks_per_second)
	while t < TIME:
		me.rotation.y = atan2(-dir.x, -dir.y)
		await get_tree().physics_frame
		t += dt
		var here := Vector2(me.global_position.x, me.global_position.z)
		if here.distance_to(to) < REACH or (here - to).dot(dir) > 0.0:
			reached = here.distance_to(to) < REACH * 2.0
			break
		if here.distance_to(last) >= 0.5:
			last = here
			last_t = t
		worst_stall = maxf(worst_stall, t - last_t)
		if t - last_t > STALL:
			break
	Input.action_release("move_fwd")
	var why := ""
	if worst_stall > STALL:
		# What stands in the way: the bodies within a metre ahead of the feet.
		var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
		var q := PhysicsShapeQueryParameters3D.new()
		var sph := SphereShape3D.new()
		sph.radius = 0.6
		q.shape = sph
		q.exclude = [me.get_rid()]
		q.transform = Transform3D(Basis(), me.global_position + Vector3(dir.x, 0.0, dir.y) * 0.6 + Vector3.UP * 0.5)
		var names: Array = []
		for hit: Dictionary in space.intersect_shape(q, 8):
			var o: Object = hit["collider"]
			names.append("%s%s" % [(o as Node).name if o is Node else str(o), " (kerbs)" if o is Node and (o as Node).has_meta("kerbs") else ""])
		why = " at (%.1f, %.1f), touching %s" % [me.global_position.x, me.global_position.z, ", ".join(names) if not names.is_empty() else "nothing"]
	for i in 10:
		await get_tree().physics_frame
	var feet: Vector3 = me.global_position
	var up: float = feet.y - (city.height(feet.x, feet.z) + Ways.LIFT)
	var off := Vector2(feet.x, feet.z).distance_to(to)
	return {"ok": reached and worst_stall <= STALL and absf(up - kerb_h) < 0.1, "reached": reached, "off": off, "t": t, "stall": worst_stall, "up": up, "why": why}


func _loaded_round(k: Vector2i) -> bool:
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			if city.in_map(k + Vector2i(dx, dz)) and not city.is_loaded(k + Vector2i(dx, dz)):
				return false
	return true


func _say(ok: bool, what: String) -> void:
	said += 1
	if not ok:
		failed += 1
	print("KERBWALK %s: %s" % ["ok" if ok else "FAIL", what])


func _end() -> void:
	print("KERBWALK things on a pavement's middle line (a person steps round them): %d%s" % [in_line.size(), ": " + "; ".join(in_line) if not in_line.is_empty() else ""])
	print("KERBWALK: PASS (%d verdicts)" % said if failed == 0 else "KERBWALK: FAIL (%d of %d)" % [failed, said])
	get_tree().quit()
