extends Node
## Check: up both flights of South-east School's stage, and down again, on foot in the real game (Windows WNUM after
## 9375728b2: art/oxgate_southeast_school.py builds two flights of two 0.20 m treads, 1.4 m wide, at 4.2 m either side of the
## middle of the 0.60 m stage's 10.2 m front; tools/reach_up.py checks the model's rises, this checks the player's body).
## The school's square is built the way tools/oxgate_east.gd builds it; the host's own player is stood in the commons and
## walks the way tools/kerb_walk.gd walks it: turned along the way, move_fwd held, nothing else pressed (no jump, so no
## climb: core/player.gd climbs only on jump), its feet read from its position each physics step.
## For each flight, both ways:
##   up:   from the commons floor DOWN_Z m in front of the stage, in line with the flight, to UP_Z on the stage;
##   down: from there back to where it started.
## A walk passes when the player gets there (within REACH, in TIME s, never STALL s without moving 0.5 m), did not climb
## or vault, and its feet end at the height they should (the stage: RISE over the commons floor; the floor: 0) within
## FEET, inside the stage's or the commons' bounds. The heights are felt with a ray at the start and the end of each way.
## On the way up the feet are read every physics step as well, and the walk passes only by the steps: the feet stand at
## each tread's height (TREADS over the floor, within AT_TREAD) and never rise more than ONE_RISE in one step. (Without
## this, Mark's run of 34b99c896 passed with the flights taken out: the body's step-up, core/player.gd _step_up, takes a
## walker up the stage's bare 0.60 m front.) Every step-up the body makes is printed, and every stance it wore.
##     godot --headless --path . tools/oxgate_stage_walk.tscn -- --solo --map=base:region       (about a minute)
## Ends with STAGE_WALK: PASS or FAIL. Made fault, must FAIL: --stage-walk-break=step (every triangle of the two flights
## is taken out of the school's solid shape at run time, so there is no step: the walks up must FAIL on the treads' heights
## and the one big rise, however the body gets onto the stage).
## Seven verdicts: the flights in the solid shape, then for each flight its felt heights, the walk up and the walk down.

const BLOCK := "base:oxgate_east_school"
const MODEL := "oxgate_southeast_school.glb"
const RX := -12.75                # the stage's middle, x, in the model (art/oxgate_southeast_school.py)
const STAGE := [-17.85, -7.65, -13.0, -9.8]      # its top: x0 x1 z0 z1 in the model (10.2 x 3.2 m about (RX, -11.4))
const FLIGHT_X := [-4.2, 4.2]     # the flights' middles from RX; each 1.4 m wide, from the stage's front at z -9.8 to -9.2
const FLIGHT_HALF := 0.7
const FLIGHT_Z := [-9.8, -9.2]
const FLIGHT_TOP := 0.45          # the higher tread's top is 0.44 over the model's zero
const FLOOR := 0.04               # the commons floor in the model
const RISE := 0.60                # the stage over that floor
const DOWN_Z := -6.8              # the start on the floor (the tables' benches end at z -5.61)
const UP_Z := -10.8               # 1 m onto the stage
const REACH := 0.5
const TIME := 8.0
const STALL := 2.0
const FEET := 0.04
const TREADS := [0.20, 0.40]      # the two treads' tops over the commons floor: the feet must stand at one of them at least on the way up
const AT_TREAD := 0.03
const ONE_RISE := 0.40            # the most the feet may rise in one physics step on the way up. Not 0.25: core/player.gd's
                                  # _step_up lifts the body to where its round bottom rests on the next edge ahead, which from
                                  # the floor can be the second tread's nosing, about 0.31 m (worked out, not measured). With no
                                  # flights the one lift onto the stage's nosing is about 0.48 to 0.50.
const WHOLE := 240.0              # the run's own time limit, seconds

var main: Node
var me: Node3D
var school: Node3D
var failed := 0
var said := 0
var broke := ""
var done := false


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--stage-walk-break="):
			broke = a.get_slice("=", 1)
	get_tree().create_timer(WHOLE).timeout.connect(func() -> void:
		if done:
			return
		print("STAGE_WALK FAIL: not finished in %.0f s" % WHOLE)
		print("STAGE_WALK: FAIL")
		get_tree().quit(1))
	run()


func _say(ok: bool, what: String) -> void:
	said += 1
	failed += 0 if ok else 1
	print("STAGE_WALK %s: %s" % ["ok" if ok else "FAIL", what])


## A place in the school's model, in the world.
func _at(x: float, y: float, z: float) -> Vector3:
	return school.global_transform * Vector3(x, y, z)


## What is underfoot at (x, z) in the model, felt from 2 m over its zero: the height in the model, or -INF.
func _felt(x: float, z: float) -> float:
	var q := PhysicsRayQueryParameters3D.create(_at(x, 2.0, z), _at(x, -1.0, z), 1)
	q.exclude = [me.get_rid()]
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return (school.global_transform.affine_inverse() * (hit["position"] as Vector3)).y if hit.has("position") else -INF


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	me = main.local_player()
	var city: Node = main.city
	var k := Vector2i(999999, 999999)
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		if str(c.get("block", "")) == BLOCK:
			k = Vector2i(int(c["at"][0]), int(c["at"][1]))
	if k.x == 999999:
		_say(false, "%s is not on the map" % BLOCK)
		_end()
		return
	var mid := Vector3(k.x * 100.0, 0, k.y * 100.0)
	me.global_position = main.ground(mid + Vector3(0, 0, 47)) + Vector3.UP * 0.5
	var t := 0.0
	while t < 90.0 and not city.is_loaded(k):
		await get_tree().create_timer(0.5).timeout
		t += 0.5
	await get_tree().create_timer(1.5).timeout
	var root = city.cells.get(k, {}).get("root")
	if root != null:
		for node: Node3D in (root as Node).find_children("*", "Node3D", true, false):
			if node.scene_file_path.get_file() == MODEL:
				school = node
				break
	if school == null:
		_say(false, "South-east School was not built at %s (%.0f s)" % [k, t])
		_end()
		return
	# How the flights stand in the school's solid shape (and, for the made fault, taken out of it).
	var shapes: Array = school.find_children("*", "CollisionShape3D", true, false).filter(func(s): return s.shape is ConcavePolygonShape3D)
	var each: Array = []
	for fx: float in FLIGHT_X:
		var n := 0
		for s: CollisionShape3D in shapes:
			n += _flight_faces(s, RX + fx, false)
		each.append(n)
	_say(each.min() >= 4, "the two flights in the school's solid shape (%d shapes): %s triangles" % [shapes.size(), each])
	if broke == "step":
		var gone := 0
		for fx: float in FLIGHT_X:
			for s: CollisionShape3D in shapes:
				gone += _flight_faces(s, RX + fx, true)
		print("STAGE_WALK made fault: %d triangles of the flights taken out of the solid shape" % gone)
		for i in 3:
			await get_tree().physics_frame
	for fx: float in FLIGHT_X:
		var x := RX + fx
		var floor_y := _felt(x, DOWN_Z)
		var stage_y := _felt(x, UP_Z)
		var treads := [_felt(x, -9.35), _felt(x, -9.65)]
		var rises := [treads[0] - floor_y, treads[1] - treads[0], stage_y - treads[1]]
		var side := "west" if fx < 0.0 else "east"
		_say(absf(floor_y - FLOOR) < 0.02 and absf(stage_y - floor_y - RISE) < 0.02,
			"the %s flight at x %.2f: floor %.3f, stage %.3f (%.3f over the floor), felt rises %.2f, %.2f, %.2f" % [side, x, floor_y, stage_y, stage_y - floor_y, rises[0], rises[1], rises[2]])
		var up: Dictionary = await _walk(Vector3(x, floor_y, DOWN_Z), Vector3(x, stage_y, UP_Z), floor_y)
		var on := _on_stage(up["end"])
		# (Mark's run on a221e2e28: a good walk's round body steps from the floor past the first tread's edge onto the second,
		# feet at 0.40 but never at 0.20, biggest rise 0.338; with the flights gone the one lift is 0.495. So the verdict is
		# no rise over ONE_RISE and the feet at one tread's height at least, not at every tread.)
		var by_steps: bool = float(up["most_up"]) <= ONE_RISE and (up["treads"] as Array).has(true)
		_say(up["got"] and not up["climbed"] and absf(up["feet"] - floor_y - RISE) < FEET and on and by_steps,
			"up the %s flight: feet from %.3f to %.3f over the commons floor (want %.2f within %.2f), %s, %.2f s (limit %.0f), held up %.2f s at most, ends at (%.2f, %.2f) in the model, %s%s%s" % [
				side, up["start"] - floor_y, up["feet"] - floor_y, RISE, FEET, "got there" if up["got"] else "did not get there", up["t"], TIME, up["stall"],
				up["end"].x, up["end"].z, "on the stage" if on else "NOT on the stage", ", climbed" if up["climbed"] else "", up["why"]] + "; " + _how(up) + ("" if by_steps else "; NOT up the steps"))
		var down: Dictionary = await _walk(Vector3(x, stage_y, UP_Z), Vector3(x, floor_y, DOWN_Z), floor_y)
		var off: bool = down["end"].z > FLIGHT_Z[1] and absf(down["end"].x - x) < 1.5
		_say(down["got"] and not down["climbed"] and absf(down["feet"] - floor_y) < FEET and off,
			"down the %s flight: feet from %.3f to %.3f over the commons floor (want 0 within %.2f), %s, %.2f s (limit %.0f), held up %.2f s at most, ends at (%.2f, %.2f) in the model, %s%s%s" % [
				side, down["start"] - floor_y, down["feet"] - floor_y, FEET, "got there" if down["got"] else "did not get there", down["t"], TIME, down["stall"],
				down["end"].x, down["end"].z, "on the commons floor" if off else "NOT on the commons floor", ", climbed" if down["climbed"] else "", down["why"]] + "; " + _how(down) + " (told, not judged, on the way down)")
	_end()


## Inside the stage's top, in the model, 0.3 m in from its edges.
func _on_stage(p: Vector3) -> bool:
	return p.x > STAGE[0] + 0.3 and p.x < STAGE[1] - 0.3 and p.z > STAGE[2] + 0.3 and p.z < STAGE[3] - 0.3


## The triangles of one flight in a solid shape: counted, or (take) taken out. Every corner within the flight's box, and
## one at least over the floor (a piece of the commons floor under it, if the floor were cut so small, stays).
func _flight_faces(s: CollisionShape3D, x: float, take: bool) -> int:
	var shape := s.shape as ConcavePolygonShape3D
	var faces: PackedVector3Array = shape.get_faces()
	var to_model: Transform3D = school.global_transform.affine_inverse() * s.global_transform
	var kept := PackedVector3Array()
	var n := 0
	for i in range(0, faces.size(), 3):
		var inside := true
		var high := -INF
		for j in 3:
			var p: Vector3 = to_model * faces[i + j]
			high = maxf(high, p.y)
			inside = inside and absf(p.x - x) <= FLIGHT_HALF + 0.02 and p.y >= -0.01 and p.y <= FLIGHT_TOP + 0.01 and p.z >= FLIGHT_Z[0] - 0.02 and p.z <= FLIGHT_Z[1] + 0.02
		if inside and high > FLOOR + 0.02:
			n += 1
		else:
			for j in 3:
				kept.append(faces[i + j])
	if take and n > 0:
		var fresh := ConcavePolygonShape3D.new()          # (a copy: the model's shape may be shared with other copies of it)
		fresh.backface_collision = shape.backface_collision
		fresh.set_faces(kept)
		s.shape = fresh
	return n


## One walk in the model from `a` to `b` (heights are the floor felt there), move_fwd held as tools/kerb_walk.gd holds it:
## {got, climbed, start, feet, end (in the model), t, stall, why, and what the feet did every physics step on the way:
## most_up (the biggest rise in one step), treads (were the feet ever at TREADS over `floor_y`, within AT_TREAD), lifts
## (each step-up core/player.gd's _step_up made, read from the body's stepped_up), stances (every one it wore)}.
## Heights are in the model.
func _walk(a: Vector3, b: Vector3, floor_y: float) -> Dictionary:
	var from := _at(a.x, a.y, a.z)
	var to := _at(b.x, b.y, b.z)
	var dir := Vector2(to.x - from.x, to.z - from.z).normalized()
	var goal := Vector2(to.x, to.z)
	me.global_position = from + Vector3.UP * 0.4
	me.velocity = Vector3.ZERO
	for i in 30:                                      # (down onto the floor from 0.4 m: about 0.3 s)
		me.rotation.y = atan2(-dir.x, -dir.y)
		await get_tree().physics_frame
	var to_model := school.global_transform.affine_inverse()
	var start: float = (to_model * me.global_position).y
	var climbs: int = me.climbs
	var climbed := false
	var watch := {"prev": start, "most_up": 0.0, "treads": [false, false], "lifts": [], "lifted": float(me.stepped_up), "stances": {}}
	Input.action_press("move_fwd")
	var t := 0.0
	var got := false
	var last := Vector2(me.global_position.x, me.global_position.z)
	var last_t := 0.0
	var worst := 0.0
	var dt := 1.0 / float(Engine.physics_ticks_per_second)
	while t < TIME:
		me.rotation.y = atan2(-dir.x, -dir.y)
		await get_tree().physics_frame
		t += dt
		climbed = climbed or me.stance in ["climb", "vault"]
		_watch_feet(watch, to_model, floor_y)
		var here := Vector2(me.global_position.x, me.global_position.z)
		if here.distance_to(goal) < REACH or (here - goal).dot(dir) > 0.0:
			got = here.distance_to(goal) < REACH * 2.0
			break
		if here.distance_to(last) >= 0.5:
			last = here
			last_t = t
		worst = maxf(worst, t - last_t)
		if t - last_t > STALL:
			break
	Input.action_release("move_fwd")
	for i in 10:
		await get_tree().physics_frame
		climbed = climbed or me.stance in ["climb", "vault"]
		_watch_feet(watch, to_model, floor_y)
	var end: Vector3 = to_model * me.global_position
	var why := ""
	if not got:
		why = "; stopped at (%.2f, %.2f) in the model, %.2f m short" % [end.x, end.z, Vector2(me.global_position.x, me.global_position.z).distance_to(goal)]
	return {"got": got, "climbed": climbed or me.climbs != climbs, "start": start, "feet": end.y, "end": end, "t": t, "stall": worst, "why": why,
		"most_up": watch["most_up"], "treads": watch["treads"], "lifts": watch["lifts"], "stances": (watch["stances"] as Dictionary).keys()}


## One physics step of a walk: the feet's rise since the last, whether they stand at a tread's height, any step-up, the stance.
func _watch_feet(w: Dictionary, to_model: Transform3D, floor_y: float) -> void:
	var y: float = (to_model * me.global_position).y
	w["most_up"] = maxf(float(w["most_up"]), y - float(w["prev"]))
	w["prev"] = y
	for i in TREADS.size():
		if absf(y - floor_y - float(TREADS[i])) <= AT_TREAD:
			w["treads"][i] = true
	var lifted := float(me.stepped_up)
	if lifted > float(w["lifted"]) + 0.001:
		(w["lifts"] as Array).append(snappedf(lifted - float(w["lifted"]), 0.001))
	w["lifted"] = lifted
	if str(me.stance) != "":
		w["stances"][str(me.stance)] = true


## How the feet went, for a verdict line.
func _how(r: Dictionary) -> String:
	return "the biggest rise in one physics step %.3f m (most %.2f), the feet at the treads' heights %s, the body's step-ups %s, stances %s" % [
		r["most_up"], ONE_RISE, ", ".join(range(TREADS.size()).map(func(i): return "%.2f %s" % [TREADS[i], "yes" if r["treads"][i] else "NO"])),
		r["lifts"], r["stances"] if not (r["stances"] as Array).is_empty() else "none"]


func _end() -> void:
	done = true
	print("STAGE_WALK: %s" % ("PASS (%d verdicts)" % said if failed == 0 else "FAIL (%d of %d)" % [failed, said]))
	var quiet := 0
	var waited := 0
	var city: Node = main.city
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
