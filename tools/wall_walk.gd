extends RefCounted
## Helper for the checks (item 218; walaby and a playtester, 2026-12-07: "I got stuck in the wall"):
## the host's own player (its capsule, its step-up, its move, the keys held as a player holds them)
## walked against every wall of one walked-into building, inside and out.
##
##   var walk = preload("res://tools/wall_walk.gd").new()
##   var r: Dictionary = await walk.run(tool_node, main.local_player(), building_xf, room)
##
## `building_xf` takes the building's own metres (x east, z south, its front face on z = s) to the
## world. `room`: {w, e, n, s} the outer faces, {t} the walls' thickness, {outside} which faces have
## open ground before them ("front", "back", "west", "east": a terrace's gables do not), {doors}
## [[face, middle, width]] (the hugs stop at a door's jambs), {keep_out} [Rect2 in x/z] furniture
## inside (no point is stood by it or walked away into it).
##
## Pushes: at every STEP m along each face, inside and out, the player walks into the wall for
## WALK_IN s, turns and walks away for WALK_BACK s: it must make STUCK_AWAY m and never be lifted
## more than 0.3 m. Hugs: along each face, leaning 12 degrees into it, from corner to corner (a door
## or a piece of furniture breaks the way into runs): it must not stall (under 0.25 m in 0.6 s).
## Returns {pushes, stuck: [text], risen: [text], hugs, stalls: [text]}.

const STEP := 0.6
const WALK_IN := 0.35
const WALK_BACK := 0.6
const STUCK_AWAY := 0.6
const OFF_OUT := 0.75           # a push's start, off the outer face
const OFF_IN := 0.6             # off the inner face
const HUG_OFF := 0.45           # a hug's line, off the face

var node: Node
var me: Node3D
var xf: Transform3D
var verbose := false


func run(n: Node, player: Node3D, building: Transform3D, room: Dictionary) -> Dictionary:
	node = n
	me = player
	xf = building
	var w := float(room["w"])
	var e := float(room["e"])
	var nn := float(room["n"])
	var s := float(room["s"])
	var t := float(room.get("t", 0.5))
	var outside: Array = room.get("outside", ["front", "back", "west", "east"])
	var keep: Array = room.get("keep_out", [])
	var doors: Array = room.get("doors", [])
	# Each face: [name, a point on its line at the start, along (unit), the outward normal, its length]
	var faces := [
		["front", Vector3(w, 0, s), Vector3(1, 0, 0), Vector3(0, 0, 1), e - w],
		["back", Vector3(w, 0, nn), Vector3(1, 0, 0), Vector3(0, 0, -1), e - w],
		["west", Vector3(w, 0, nn), Vector3(0, 0, 1), Vector3(-1, 0, 0), s - nn],
		["east", Vector3(e, 0, nn), Vector3(0, 0, 1), Vector3(1, 0, 0), s - nn],
	]
	var out := {"pushes": 0, "stuck": [], "risen": [], "hugs": 0, "stalls": []}
	for f in faces:
		var fname: String = f[0]
		var o: Vector3 = f[1]
		var along: Vector3 = f[2]
		var nrm: Vector3 = f[3]
		var long: float = f[4]
		for side in ["out", "in"]:
			if side == "out" and not fname in outside:
				continue
			var off := OFF_OUT if side == "out" else -(t + OFF_IN)
			var lo := 0.3 if side == "out" else t + OFF_IN
			var d := -nrm if side == "out" else nrm          # toward the wall
			var k := lo
			while k <= long - lo + 0.01:
				var p := o + along * k + nrm * off
				if side == "in" and _blocked(p, -d, keep):
					k += STEP
					continue
				var r := await _push(p, d)
				out["pushes"] += 1
				var tag := "%s %s (%.1f, %.1f)" % [side + "side the", fname, p.x, p.z]
				if r["away"] < STUCK_AWAY:
					out["stuck"].append("%s: %.2f m away, ended at (%.2f, %.2f)" % [tag, r["away"], r["at"].x, r["at"].z])
				if r["rise"] > 0.3:
					out["risen"].append("%s: lifted %.2f m" % [tag, r["rise"]])
				if verbose:
					print("WALLWALK push %s: away %.2f, rise %.2f" % [tag, r["away"], r["rise"]])
				k += STEP
			# Hugs along the face, in runs free of doors and furniture.
			var hoff := HUG_OFF if side == "out" else -(t + HUG_OFF)
			var runs: Array = []
			var start := -1.0
			var k2 := 0.0
			while k2 <= long + 0.001:
				var p := o + along * k2 + nrm * hoff
				var free := k2 >= (0.35 if side == "out" else t + 0.4) and k2 <= long - (0.35 if side == "out" else t + 0.4) \
					and not _in_door(fname, k2, w, nn, doors) and not _near_keep(p, keep, 0.45)
				if free and start < 0.0:
					start = k2
				elif not free and start >= 0.0:
					runs.append([start, k2 - 0.1])
					start = -1.0
				k2 += 0.1
			if start >= 0.0:
				runs.append([start, long - 0.35])
			for run in runs:
				if run[1] - run[0] < 1.2:
					continue
				var a: Vector3 = o + along * (run[0] + 0.1) + nrm * hoff
				var b: Vector3 = o + along * (run[1] - 0.1) + nrm * hoff
				var r := await _hug(a, b, d)
				out["hugs"] += 1
				var tag := "%sside the %s, %.1f to %.1f" % [side, fname, run[0], run[1]]
				if verbose:
					print("WALLWALK hug %s: %s" % [tag, "stalled at (%.2f, %.2f)" % [r["at"].x, r["at"].z] if r["stalled"] else "went"])
				if r["stalled"]:
					out["stalls"].append("%s (stalled at (%.2f, %.2f))" % [tag, r["at"].x, r["at"].z])
	Input.action_release("move_fwd")
	if room.has("drop"):
		out["drops"] = 0
		out["wedged"] = []
		await _drops(room, faces, t, out)
	return out


## Drops (room "drop": the feet's height to drop from): at every STEP m along each inner face, the
## body let fall from that height DROP_OFF m off the face (over whatever stands there: a counter,
## an altar). It must come to rest standing on something (is_on_floor), not held up between a
## piece of furniture and the wall in a gap narrower than itself.
const DROP_OFF := 0.4
func _drops(room: Dictionary, faces: Array, t: float, out: Dictionary) -> void:
	var h := float(room["drop"])
	var shape := CapsuleShape3D.new()
	shape.radius = 0.35
	shape.height = 1.8
	var space := me.get_world_3d().direct_space_state
	for f in faces:
		var o: Vector3 = f[1]
		var along: Vector3 = f[2]
		var nrm: Vector3 = f[3]
		var long: float = f[4]
		var k := t + DROP_OFF
		while k <= long - t - DROP_OFF + 0.01:
			var p: Vector3 = o + along * k - nrm * (t + DROP_OFF) + Vector3.UP * h
			k += STEP
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = shape
			q.transform = Transform3D(Basis(), xf * (p + Vector3.UP * 0.92))
			q.exclude = [(me as CollisionObject3D).get_rid()]
			if not space.intersect_shape(q, 1).is_empty():
				continue                                   # (no room to start there: inside a piece, or under the ceiling)
			me.global_position = xf * p
			me.velocity = Vector3.ZERO
			var settled := 0.0
			while settled < 0.8:
				me.velocity.x = 0.0
				me.velocity.z = 0.0
				await node.get_tree().physics_frame
				settled += node.get_physics_process_delta_time()
			out["drops"] += 1
			var on: bool = (me as CharacterBody3D).is_on_floor()
			var at: Vector3 = xf.affine_inverse() * me.global_position
			if verbose:
				print("WALLWALK drop (%.1f, %.1f) from %.2f: %s at %.2f m" % [p.x, p.z, h, "standing" if on else "HELD", at.y])
			if not on:
				out["wedged"].append("(%.1f, %.1f): held at %.2f m" % [p.x, p.z, at.y])


func _in_door(face: String, k: float, w: float, nn: float, doors: Array) -> bool:
	for dr in doors:
		if str(dr[0]) != face:
			continue
		var mid := float(dr[1]) - (w if face in ["front", "back"] else nn)
		if absf(k - mid) < float(dr[2]) * 0.5 + 0.45:
			return true
	return false


func _near_keep(p: Vector3, keep: Array, grow: float) -> bool:
	for r: Rect2 in keep:
		if r.grow(grow).has_point(Vector2(p.x, p.z)):
			return true
	return false


## Would walking away from `p` along `away` for a metre and a half run into furniture?
func _blocked(p: Vector3, away: Vector3, keep: Array) -> bool:
	for i in 8:
		if _near_keep(p + away * (0.2 * i), keep, 0.4):
			return true
	return false


func _face(d: Vector3) -> void:
	var wd := xf.basis * d
	me.rotation.y = atan2(-wd.x, -wd.z)


func _place(p: Vector3, d: Vector3) -> Vector3:
	var start := xf * p + Vector3.UP * 0.05
	# Stood on whatever floor is there (a step, a raised chancel), not inside it.
	var q := PhysicsRayQueryParameters3D.create(xf * (p + Vector3.UP * 1.2), xf * (p + Vector3.DOWN * 1.0))
	q.exclude = [(me as CollisionObject3D).get_rid()]
	var hit := me.get_world_3d().direct_space_state.intersect_ray(q)
	if not hit.is_empty():
		start = hit["position"] + Vector3.UP * 0.05
	me.global_position = start
	me.velocity = Vector3.ZERO
	for i in 4:
		_face(d)
		me.global_position = Vector3(start.x, me.global_position.y, start.z)
		await node.get_tree().physics_frame
	return start


func _push(p: Vector3, d: Vector3) -> Dictionary:
	await _place(p, d)
	var floor_y: float = me.global_position.y
	Input.action_press("move_fwd")
	var t := 0.0
	while t < WALK_IN:
		_face(d)
		await node.get_tree().physics_frame
		t += node.get_physics_process_delta_time()
	var turned: Vector3 = me.global_position
	var rise: float = turned.y - floor_y
	t = 0.0
	while t < WALK_BACK:
		_face(-d)
		await node.get_tree().physics_frame
		t += node.get_physics_process_delta_time()
		if Vector2(me.global_position.x - turned.x, me.global_position.z - turned.z).length() < 1.0:
			rise = maxf(rise, me.global_position.y - floor_y)       # (the wall's doing; further on, a step or a seat is the room's)
	Input.action_release("move_fwd")
	var here: Vector3 = me.global_position
	return {"away": Vector2(here.x - turned.x, here.z - turned.z).length(), "rise": rise, "at": xf.affine_inverse() * here}


func _hug(a: Vector3, b: Vector3, wall: Vector3) -> Dictionary:
	var along := (b - a).normalized()
	var lean := (along + wall * tan(deg_to_rad(12.0))).normalized()
	await _place(a, lean)
	Input.action_press("move_fwd")
	var t := 0.0
	var last_t := 0.0
	var made := 0.0
	var stalled := false
	var long := (b - a).length()
	var back := xf.affine_inverse()
	while t < long / 1.5 + 2.0:
		_face(lean)
		await node.get_tree().physics_frame
		t += node.get_physics_process_delta_time()
		var now := ((back * me.global_position) - a).dot(along)
		if now >= long:
			break
		if now > made + 0.25:
			made = now
			last_t = t
		elif t - last_t > 0.6:
			stalled = true
			break
	Input.action_release("move_fwd")
	return {"stalled": stalled, "at": back * me.global_position}
