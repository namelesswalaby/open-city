extends RefCounted
## A person's errand in the street (docs/people.md P3, section 6, Job 6): one slot on the person,
## `errand` = {name, steps, i, since}, host only. Its steps are read here; the person (core/npc.gd) holds
## the slot and calls `think` every `think_every` seconds (each person's turn set off by their number)
## and `step` every frame in its rung of the ladder (P1: after stepping aside, before the weather, a seat
## and the path). Any reaction drops it whole (`drop`); somebody frightened inside a shop makes for its
## doorway first. Places are found from the shops' records (core/hours_keeper.gd), never written per
## block: only doors stood near a player are known, so nothing is lived out of sight (P6).
## The data: mods/base/people/street_errands.json (errands.json is item 292's, where walkers go).
##
## A step is one of: {"go": "doorway" | "inside" | "outside" | "aside" | "path"}, {"wait": [a, b], "pose"},
## {"carry": [a, b]} (walk on along their way, pose "carry", so many seconds). "path" ends the errand.
## Each "go" step has `give_up` seconds (the errand's): longer getting there and the errand is dropped.
## Events: person_errand {entity, name, step} at each step begun, step "done" or "dropped".

const FILE := "res://mods/base/people/street_errands.json"
static var _data: Dictionary = {}
static var break_mode := ""      # made fault: --errands-break=stay (a reaction never drops an errand), =shut (a shut shop is gone into), =road (item 473: the road is not looked at)
static var taken := 0            # errands begun on this host (for the checks)
static var dropped := 0          # ...dropped by a reaction or give_up


static func data() -> Dictionary:
	if _data.is_empty():
		_data = {"think_every": 0.5, "every": [30, 90], "errands": []}
		var f := FileAccess.open(FILE, FileAccess.READ)
		if f != null:
			var d = JSON.parse_string(f.get_as_text())
			if d is Dictionary:
				_data.merge(d, true)
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--errands-break="):
				break_mode = a.get_slice("=", 1)
	return _data


static func row(name: String) -> Dictionary:
	for r in data().get("errands", []):
		if str(r.get("name", "")) == name:
			return r
	return {}


static func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


static func _keeper(p: Node3D):
	var k = p.get_tree().current_scene.get("hours_keeper")
	return k if k != null and k.has_method("place_at") else null


## May this person take an errand now? (Host; walking a way of their own, alone, nothing else in hand.)
static func free_for(p: Node3D) -> bool:
	return p.errand.is_empty() and p.path.size() >= 2 and p.party == "" and p.party_leader == null and p.robot.is_empty() \
		and not p.has_meta("police_unit") and not p.has_meta("keeper") and p.seat == "" and p.cover == null and p.aboard == "" \
		and busy(p) == "" and not _off_way(p)


## Item 473: is the person where no errand may begin: on a crossing of their way, or in a road's driving
## lanes? (A junction is no lane in city.in_lanes: one crossing there is on_crossing.)
static func _off_way(p: Node3D) -> bool:
	if break_mode == "road":
		return false
	if p.has_method("on_crossing") and p.on_crossing():
		return true
	return lanes_at(p, p.global_position)


## In a road's lanes at `at`'s place on the ground (as city.lanes_between looks: a street errand is walked
## at street level, and a floor stood over the map for a check is judged by the road under it).
static func lanes_at(p: Node3D, at: Vector3) -> bool:
	var city = p.get_tree().current_scene.get("city")
	if city == null or not city.has_method("in_lanes"):
		return false
	return city.in_lanes(Vector3(at.x, city.height(at.x, at.z), at.z))


## Would the straight walk from the person to `door` go through a road's lanes? (A "go" step walks a
## straight line, so a door over a road is not picked; item 473.)
static func road_between(p: Node3D, door: Vector3) -> bool:
	if break_mode == "road":
		return false
	var city = p.get_tree().current_scene.get("city")
	if city == null or not city.has_method("lanes_between"):
		return false
	return city.lanes_between(p.global_position, door, 0.5)


## What reaction they are in ("" for none): any of these drops an errand (P3).
static func busy(p: Node3D) -> String:
	if p.dead or p.downed or p.knocked > 0.0 or p.holder != 0:
		return "down"
	if p.scared > 0.0:
		return "scared"
	if p.angry > 0.0:
		return "angry"
	if p.watching > 0.0:
		return "watching"
	if p.hands_up > 0.0:
		return "hands_up"
	if p._found_do != "" or p._helping != null:
		return "body"
	if p.breaking != "":
		return "break"
	if p.seat != "" or p.cover != null or p.aboard != "":
		return "elsewhere"
	return ""


## The open place of `trade` nearest the person within `within` m, or {} (a shut one is never gone into).
static func place_near(p: Node3D, trade: String, within: float) -> Dictionary:
	var k = _keeper(p)
	if k == null:
		return {}
	var best: Dictionary = {}
	var best_d := within
	for key in k.doors:
		var d: Dictionary = k.doors[key]
		if str(d.get("trade", "")) != trade:
			continue
		if k.is_shut(d) and not k.is_broken(key) and break_mode != "shut":
			continue
		var door: Vector3 = d["door_at"]
		var dist := Vector2(door.x - p.global_position.x, door.z - p.global_position.z).length()
		if dist < best_d and not road_between(p, door):
			best_d = dist
			best = d
	return best


## Take the errand `name` if its hours and place allow (true when taken). `share` is rolled unless forced.
static func try(p: Node3D, name: String, forced := true) -> bool:
	var r := row(name)
	if r.is_empty() or not free_for(p):
		return false
	if not forced and randf() >= float(r.get("share", 0.0)):
		return false
	if r.has("hours"):
		var h := float(Rules.get_value("base:time_of_day", 13.0))
		var span: Array = r["hours"]
		var a := float(span[0])
		var b := float(span[1])
		if not (h >= a and h < b if a <= b else h >= a or h < b):
			return false
	var place: Dictionary = {}
	if r.has("near"):
		place = place_near(p, str(r["near"]), float(r.get("within", 30.0)))
		if place.is_empty():
			return false
	p.errand = {"name": name, "steps": r.get("steps", []), "i": -1, "since": _now()}
	p._err = {"place": place, "give_up": float(r.get("give_up", 60.0)), "goal": null, "left": 0.0, "pose": ""}
	taken += 1
	_next(p)
	return true


## A shared activity supplies changing destinations. It still occupies the one
## errand slot and uses the normal walking, reaction and rejoin paths.
static func join_activity(p: Node3D, name: String, goal: Vector3, seconds: float) -> bool:
	if not free_for(p) or p.one_way or p.arrived or p.sitting or p.pose != "":
		return false
	p.errand = {"name": name, "steps": [{"go": "activity"}], "i": 0, "since": _now()}
	p._err = {"goal": goal, "pose": "", "give_up": seconds, "activity": name}
	taken += 1
	Hooks.emit("person_errand", {"entity": p, "name": name, "step": 0})
	return true


static func direct_activity(p: Node3D, name: String, goal: Vector3, face: Vector3, pose: String) -> void:
	if p._err.get("activity") == name:
		p._err["goal"] = goal
		p._err["face"] = face
		if p._err["pose"] != pose:
			_pose(p, pose)


static func leave_activity(p: Node3D, name: String, interrupted: bool) -> void:
	if p._err.get("activity") == name:
		_end(p, "dropped" if interrupted else "done")


## Every `think_every` s (host): perhaps draw an errand; on one, see whether this step is done or given up.
static func think(p: Node3D, secs: float) -> void:
	if p.errand.is_empty():
		p._err_next -= secs
		if p._err_next > 0.0:
			return
		var every: Array = data().get("every", [30, 90])
		p._err_next = lerpf(float(every[0]), float(every[1]), randf())
		if not free_for(p):
			return
		for r in data().get("errands", []):
			if try(p, str(r.get("name", "")), false):
				return
		return
	var s: Dictionary = p.errand["steps"][int(p.errand["i"])]
	if s.has("go") and _now() - float(p.errand["since"]) > float(p._err.get("give_up", 60.0)):
		_end(p, "dropped")          # (nobody stands at a door for ever: give_up seconds on one step)
		return
	if s.has("wait") or s.has("carry"):
		p._err["left"] = float(p._err["left"]) - secs
		if float(p._err["left"]) <= 0.0:
			_next(p)
	elif p._err.get("goal") == null:
		_next(p)


## On to the next step (or done).
static func _next(p: Node3D) -> void:
	var i := int(p.errand["i"]) + 1
	var steps: Array = p.errand["steps"]
	_pose(p, "")
	if i >= steps.size():
		_end(p, "done")
		return
	p.errand["i"] = i
	p.errand["since"] = _now()
	var s: Dictionary = steps[i]
	p._err["goal"] = null
	if s.has("go"):
		var where := str(s["go"])
		if where == "path":
			_end(p, "done")
			return
		p._err["goal"] = _spot(p, where)
		if p._err["goal"] == null:
			_end(p, "dropped")          # (nowhere to go: the place is gone)
			return
	elif s.has("wait") or s.has("carry"):
		var span = s.get("wait", s.get("carry"))
		p._err["left"] = lerpf(float(span[0]), float(span[1]), randf()) if span is Array else float(span)
		_pose(p, "carry" if s.has("carry") else str(s.get("pose", "")))
	Hooks.emit("person_errand", {"entity": p, "name": str(p.errand["name"]), "step": i})


static func _pose(p: Node3D, pose: String) -> void:
	if str(p._err.get("pose", "")) != "" and p.pose == p._err["pose"]:
		p.pose = ""                  # (only the pose the errand set: a reaction's own pose is kept)
	p._err["pose"] = pose
	if pose != "":
		p.pose = pose


## A point for `where`, or null.
static func _spot(p: Node3D, where: String):
	var d: Dictionary = p._err.get("place", {})
	if where == "aside":
		return _aside(p)
	if d.is_empty():
		return null
	var door: Vector3 = d["door_at"]
	var floor_y := float(d["floor"])
	var r: Rect2 = d["rect"]
	var mid := r.get_center()
	var out := Vector2(door.x, door.z) - mid
	out = out.normalized() if out.length() > 0.01 else Vector2.DOWN
	match where:
		"doorway":
			return Vector3(door.x, floor_y, door.z)
		"inside":          # somewhere on the floor between its middle and the door, off the counter
			var side := Vector2(-out.y, out.x) * (randf() - 0.5) * minf(r.size.x, r.size.y) * 0.4
			var at := mid.lerp(Vector2(door.x, door.z), 0.45) + side
			return Vector3(at.x, floor_y, at.y)
		"outside":         # by the front, a pace or two off the door and to one side
			var side := Vector2(-out.y, out.x) * (1.2 + randf() * 1.3) * (1.0 if randf() < 0.5 else -1.0)
			var at := Vector2(door.x, door.z) + out * 1.6 + side
			return Vector3(at.x, floor_y, at.y)
	return null


## A stand beside their way, on the side away from the road; null (the errand dropped) when neither side
## is clear of it, or the stand would be in a road's lanes (item 473: before, they stood where they were).
static func _aside(p: Node3D):
	var here: Vector3 = p.global_position
	var way: Vector3 = p.path[p.path_i] - here
	way.y = 0.0
	if way.length() < 0.1:
		return null if _off_way(p) else here
	var side := way.normalized().cross(Vector3.UP)
	var city = p.get_tree().current_scene.get("city")
	var best := here
	var best_off := -1.0
	for s in [side, -side]:
		var at: Vector3 = here + s * 1.0
		var off := 99.0
		if city != null and city.has_method("on_road"):
			var r: Dictionary = city.on_road(at)
			off = 99.0 if r.is_empty() else float(r["off"])
		if off > best_off:
			best_off = off
			best = at
	if break_mode == "road":
		return best if best_off > 4.6 else here
	return best if best_off > 4.6 and not lanes_at(p, best) else null


static func _end(p: Node3D, how: String) -> void:
	var name := str(p.errand.get("name", ""))
	var i := int(p.errand.get("i", 0))
	_pose(p, "")
	p.errand = {}
	p._err = {}
	if how == "dropped":
		dropped += 1
	p._rejoin()
	Hooks.emit("person_errand", {"entity": p, "name": name, "step": how, "at": i})


## Host, every frame before the reactions' rungs: a reaction in hand drops the errand whole (P3). Who is
## frightened inside a shop makes for its doorway first.
static func watch(p: Node3D) -> void:
	if p.errand.is_empty() or break_mode == "stay":
		return
	var why := busy(p)
	if why == "":
		return
	if why == "scared":
		var k = _keeper(p)
		var d: Dictionary = k.place_at(p.global_position) if k != null else {}
		if not d.is_empty():
			var door: Vector3 = d["door_at"]
			p.make_for(Vector3(door.x, float(d["floor"]), door.z))
	_end(p, "dropped")


## Host, every frame in the errand's rung: walk to the step's place or stand. True while it moves them;
## false lets the rungs below run (a "carry" step walks their way, holding the shopping).
static func step(p: Node3D, delta: float, flat: Vector3, pace: float) -> bool:
	if p.errand.is_empty():
		return false
	var s: Dictionary = p.errand["steps"][int(p.errand["i"])]
	if s.has("carry"):
		return false
	if s.has("wait"):
		p.linear_velocity = Vector3(0, p.linear_velocity.y, 0)
		p._stuck = 0.0
		return true
	var goal = p._err.get("goal")
	if goal == null:
		return true
	var to: Vector3 = (goal as Vector3) - p.global_position
	to.y = 0.0
	if to.length() < 0.5:
		if p._err.has("activity"):
			p._stuck = 0.0
		else:
			p._err["goal"] = null      # there: the next think moves them on
		p.linear_velocity = Vector3(0, p.linear_velocity.y, 0)
		if p._err.has("face"):
			_face(p)
		return true
	p._stuck = p._stuck + delta if flat.length() < pace * 0.3 else 0.0
	var dir := to.normalized()
	if p._stuck > 0.6:
		dir = (dir + dir.cross(Vector3.UP) * 1.5).normalized()
	dir = p._keep_off(p._round_heavy(dir), pace, true)
	var speed := minf(pace, to.length() * 3.0 + 0.3)
	p.linear_velocity = Vector3(dir.x * speed, p.linear_velocity.y, dir.z * speed)
	if p._err.has("face") and to.length() < 6.0:
		_face(p)
	else:
		p.angular_velocity.y = wrapf(atan2(dir.x, dir.z) - p.rotation.y, -PI, PI) * 6.0
	p.walked += flat.length() * delta
	return true


static func _face(p: Node3D) -> void:
	var look: Vector3 = p._err["face"] - p.global_position
	p.angular_velocity.y = wrapf(atan2(look.x, look.z) - p.rotation.y, -PI, PI) * 6.0
