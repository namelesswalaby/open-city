extends Node
## Check: a car that scrapes along a roadside rail slides on. The rails' solids are boxes laid end to end,
## and a car pressed on one could catch the corner of the next, stop dead or be thrown on its side.
## For each place a car is sent at each of SPEEDS m/s into the rail at ANGLE degrees, both ways along the road,
## and held against it for RUN metres by its steering. It must not lose JERK m/s in a tenth of a
## second (somewhat more where the road itself has a corner) once it has settled on the rail, come to lie on its side, or go through or over the rail.
##     godot --headless --path . --fixed-fps 60 tools/rail_scrape.tscn -- --host --map=base:region --bake=off
## (--bake=off: it reads where the rails run as they are built; a square read from the kept city's files is not built)
##     ... --scrape-only=ramp,median      some of the places
##     ... --scrape-tries=N               N starts for each speed, side and direction
## Ends RAIL_SCRAPE: PASS or FAIL.
const PLACES := [
	# [name, way, the rail's kind, near (x, z)]
	["motorway", "east_west", "base:crash_barrier", Vector2(-700, 193)],
	["ring_bend", "ring", "base:crash_barrier", Vector2(0, 0)],
	["ramp", "north_south_to_east_west_1", "base:crash_barrier", Vector2(554, 240)],
	["ramp_corner", "north_south_to_east_west_1", "base:crash_barrier", Vector2(478, 318)],
	["ramp_mouth", "north_south_to_east_west_1", "base:crash_barrier", Vector2(424, 411)],
	["median", "east_west", "base:median_barrier", Vector2(-700, 193)],
	["ring_median", "ring", "base:median_barrier", Vector2(0, 0)],
	["motorway_bridge", "ring", "base:parapet", Vector2(2021, 698)],
	["highway_bridge", "old_highway", "base:parapet", Vector2(-1851, -2917)],
	["kerb_rail", "west_bridge", "base:crash_barrier", Vector2.INF],
]
const SPEEDS := [20.0, 30.0]
const ANGLE := 10.0
const PRESS := 2.0        # degrees into the rail it is steered once it lies on it
const RUN := 90.0
const JERK := 6.0
const CORNER := 0.5       # at a corner of the road a rail turns the car aside at once: this part of that knock is allowed on top of JERK
const SETTLE := 0.35      # seconds after the first touch: the first knock is the driver's own
const LEAST := 50.0       # metres it must come along the rail, slowed or not
const WAIT := 2.6         # metres from the rail to the car's middle at the start

var main: Node
var city: Node
var me: Node3D
var hold := Vector3.ZERO
var tries := 2
var failed: Array = []
var line := PackedVector2Array()      # the way's middle line, and how far along it each point is
var along := PackedFloat32Array()


func _ready() -> void:
	call_deferred("_run")


func _physics_process(_d: float) -> void:
	if me != null and hold != Vector3.ZERO:
		me.global_position = hold
		me.velocity = Vector3.ZERO


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var only: Array = []
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--scrape-only="):
			only = Array(arg.get_slice("=", 1).split(","))
		elif arg.begins_with("--scrape-tries="):
			tries = int(arg.get_slice("=", 1))
	for name: String in only:
		if not PLACES.any(func(p: Array): return p[0] == name):
			print("RAIL_SCRAPE: --scrape-only names %s, which is no place of this check" % name)
			failed.append("no place " + name)
	city.ways.keep_sweeps = true
	if city.bake:
		print("RAIL_SCRAPE needs --bake=off")
		failed.append("the kept city is on")
	for place: Array in PLACES:
		if only.is_empty() or only.has(place[0]):
			await _place(place)
	print("RAIL_SCRAPE: %s" % ("PASS" if failed.is_empty() else "FAIL: " + ", ".join(failed)))
	get_tree().quit(0 if failed.is_empty() else 1)


func _place(place: Array) -> void:
	var ways = city.ways
	var way: Dictionary = {}
	for w: Dictionary in ways.list:
		if w["name"] == place[1]:
			way = w
	line = PackedVector2Array()
	along = PackedFloat32Array()
	for k: Vector2i in way["keys"]:
		var p: Vector2 = ways.flat(k)
		along.append(0.0 if line.is_empty() else along[-1] + line[-1].distance_to(p))
		line.append(p)
	var near: Vector2 = place[3]
	if near == Vector2.ZERO:      # the sharpest bend that lies on the land
		var best := 0.0
		for i in range(2, line.size() - 2):
			var bend := absf((line[i] - line[i - 1]).angle_to(line[i + 1] - line[i]))
			if bend > best and not ways.is_deck(way["keys"][i - 1], way["keys"][i]) and not ways.is_deck(way["keys"][i], way["keys"][i + 1]):
				best = bend
				near = line[i]
		print("RAIL_SCRAPE %s: a bend of %.1f degrees at %s" % [place[0], rad_to_deg(best), near.round()])
	elif near == Vector2.INF:
		near = line[line.size() / 2]
	hold = Vector3(near.x, city.height(near.x, near.y) + 30.0, near.y)
	me.global_position = hold
	await _settled(60.0)
	var mid := _station(near)
	var faults := 0
	var ran := 0
	var short := 0
	var said: Array = []
	for side: float in [-1.0, 1.0]:
		var rail: Array = []          # [how far along the way, point, height]
		for sw: Dictionary in ways.sweeps_made:
			if sw["id"] != place[2] or sw["name"] != place[1] or (sw["side"] != side and place[2] != "base:median_barrier"):
				continue
			for q: Array in sw["row"]:
				var p := Vector2(q[0].x, q[0].z)
				var s := _station(p)
				if float(q[1]) < 0.01 and absf(s - mid) < 130.0:
					rail.append([s, p, q[0].y])
		if place[2] == "base:parapet":      # (not swept: its line worked out from the road's own width, on the decks)
			var d := maxf(0.0, mid - 130.0)
			while d < minf(along[-1], mid + 130.0):
				var i := clampi(along.bsearch(d), 1, along.size() - 1)
				if ways.is_deck(way["keys"][i - 1], way["keys"][i]):
					var look: String = ways.look_name_at(way["keys"][i - 1], way["keys"][i])
					var t := (line[i] - line[i - 1]).normalized()
					var q := line[i - 1].lerp(line[i], (d - along[i - 1]) / (along[i] - along[i - 1]))
					var p: Vector2 = q + Vector2(-t.y, t.x) * side * (float(way["width"]) * 0.5 + ways.outside_of(way, look if look != "" else str(way["kind"])) - 0.4)
					rail.append([d, p, ways.height_on(way["keys"][i - 1], way["keys"][i], p.x, p.y)])
				d += 2.0
		rail.sort_custom(func(a, b): return a[0] < b[0])
		var once: Array = []             # (a square built again brings its points again)
		for q: Array in rail:
			if once.is_empty() or q[0] - once[-1][0] > 0.05:
				once.append(q)
		rail = _longest(once, mid)
		if rail.size() < 20 or rail[-1][0] - rail[0][0] < RUN * 0.6:
			print("RAIL_SCRAPE %s side %d: only %d points of it there" % [place[0], int(side), rail.size()])
			short += 1
			continue
		print("RAIL_SCRAPE %s side %d: the rail runs from %.0f m before the place to %.0f m past it" % [place[0], int(side), mid - rail[0][0], rail[-1][0] - mid])
		for dir: float in [1.0, -1.0]:
			for speed: float in SPEEDS:
				for n in tries:
					var r: Array = await _car(rail, mid, side, dir, speed, n * 1.37 + 0.2, place[2] == "base:median_barrier")
					ran += 1
					if r[0] != "":
						faults += 1
						said.append("side %d %s %.0f m/s try %d: %s" % [int(side), "on" if dir > 0.0 else "back", speed, n, r[0]])
					print("RAIL_SCRAPE %s side %d %s %.0f m/s try %d: %s (%s)" % [place[0], int(side), "on" if dir > 0.0 else "back", speed, n, "slid on" if r[0] == "" else "CAUGHT " + r[0], r[1]])
	var ok := faults == 0 and ran > 0 and short == 0
	print("RAIL_SCRAPE %s: %s. %d of %d cars caught%s" % [place[0], "ok" if ok else ("FAILED, %d of its sides not there" % short if short > 0 else "FAILED"), faults, ran, "" if said.is_empty() else ": " + "; ".join(said)])
	if not ok:
		failed.append(place[0])


## [what went wrong or "", what was seen] of one car along the rail.
func _car(rail: Array, mid: float, side: float, dir: float, speed: float, start: float, median: bool) -> Array:
	# (the place itself is half way along the run, where the rail is long enough)
	var from: float = clampf(mid - dir * (RUN * 0.5 - start), rail[0][0] + 8.0 + start, rail[-1][0] - 8.0 - start)
	var room: float = (rail[-1][0] - 8.0 - from) if dir > 0.0 else (from - rail[0][0] - 8.0)      # (the rail it has before it)
	var i := _at(rail, from)
	var t := _tangent(rail, i) * dir
	var inward := _inward(rail, i, side, median)
	var pos: Vector2 = rail[i][1] + inward * WAIT
	var go := t.rotated(signf(t.angle_to(-inward)) * deg_to_rad(ANGLE))
	var y: float = maxf(city.height(pos.x, pos.y), float(rail[i][2]))
	var go3 := Vector3(go.x, 0.0, go.y)
	var node: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(-go3, Vector3.UP), Vector3(pos.x, y + 0.6, pos.y))})
	if node == null:
		return ["no car could be put down", ""]
	node.autopilot = true
	node.in_brake = 1.0
	await get_tree().create_timer(0.8).timeout
	node.in_brake = 0.0
	node.linear_velocity = go3 * speed
	var v: Node3D = node
	if OS.get_cmdline_user_args().has("--scrape-steps"):
		PhysicsServer3D.body_set_max_contacts_reported(v.get_rid(), 16)
	var touched := -1.0
	var clock := 0.0
	var past: Array = []             # the speeds of the last tenth of a second
	var what := ""
	var worst := 0.0
	var went := 0.0
	var on_rail := 0.0
	while clock < 9.0 and what == "":
		await get_tree().physics_frame
		if not is_instance_valid(node):
			return ["the car was taken away", ""]
		clock += get_physics_process_delta_time()
		var p := Vector2(v.global_position.x, v.global_position.z)
		var s := _station(p)
		i = _at(rail, s)
		t = _tangent(rail, i) * dir
		inward = _inward(rail, i, side, median)
		var off: float = (p - rail[i][1]).dot(inward)
		went = (s - from) * dir
		if went > RUN or (s > rail[-1][0] - 8.0 if dir > 0.0 else s < rail[0][0] + 8.0):
			break
		if off < 1.5:
			on_rail += get_physics_process_delta_time()
			if touched < 0.0:
				touched = clock
		var want := t.rotated(signf(t.angle_to(-inward)) * deg_to_rad(PRESS if touched >= 0.0 else ANGLE))
		var local: Vector3 = v.global_basis.inverse() * Vector3(want.x, 0.0, want.y)
		node.in_steer = clampf(atan2(local.x, local.z) * 1.8, -1.0, 1.0)
		node.in_throttle = 1.0 if node.linear_velocity.length() < speed else 0.0
		if OS.get_cmdline_user_args().has("--scrape-steps"):
			print("RAIL_SCRAPE step %.2f at %s off %.2f speed %.1f up %.2f rail y %.2f" % [clock, v.global_position, off, node.linear_velocity.length(), v.global_basis.y.y, rail[i][2]])
			var st := PhysicsServer3D.body_get_direct_state(v.get_rid())
			for c in st.get_contact_count():
				var it: Object = st.get_contact_collider_object(c)
				print("RAIL_SCRAPE      touches %s shape %d at %s, out of it %s, push %s" % [it.name if it != null else &"?", st.get_contact_collider_shape(c), st.get_contact_collider_position(c).snappedf(0.01), st.get_contact_local_normal(c).snappedf(0.01), st.get_contact_impulse(c).snappedf(1.0)])
		past.append(node.linear_velocity.length())
		if past.size() > 7:               # (six steps of a sixtieth: a tenth of a second)
			past.pop_front()
		if touched >= 0.0 and clock - touched > SETTLE:
			worst = maxf(worst, past[0] - past[-1])
			if past[0] - past[-1] > JERK + CORNER * speed * sin(_bend_near(s)):
				what = "lost %.1f m/s in a tenth of a second, %.0f m on" % [past[0] - past[-1], went]
		if v.global_basis.y.y < 0.5:
			what = "thrown on its side, %.0f m on" % went
		elif off < -1.0:
			what = "through or over the rail, %.0f m on" % went
	if what != "" and OS.get_cmdline_user_args().has("--scrape-say"):
		_touching(v)
	var seen := "%.0f m in %.1f s, %.1f s on the rail, the worst loss %.1f m/s, %.1f m/s at the end" % [went, clock, on_rail, worst, node.linear_velocity.length()]
	if what == "" and on_rail < 0.5:
		what = "never lay on the rail"
	if what == "" and went < LEAST and went < room - 1.0:
		what = "came to a stop, %.0f m on" % went
	node.queue_free()
	await get_tree().physics_frame
	return [what, seen]


## --scrape-say: every solid within reach of a caught car.
func _touching(v: Node3D) -> void:
	var ask := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(4.0, 1.0, 14.0)
	ask.shape = box
	ask.transform = Transform3D(v.global_basis.orthonormalized(), v.global_position + Vector3.UP * 0.5)
	ask.exclude = [v.get_rid()]
	print("RAIL_SCRAPE   the car at %s heading %s" % [v.global_position, v.global_basis.z])
	for hit: Dictionary in v.get_world_3d().direct_space_state.intersect_shape(ask, 400):
		var body: CollisionObject3D = hit["collider"]
		if str(body.name) == "Ground":
			continue
		var owner: Node3D = body.shape_owner_get_owner(body.shape_find_owner(hit["shape"]))
		print("RAIL_SCRAPE   by it: %s %s at %s along %s" % [body.name, owner.shape.points if owner.shape is ConvexPolygonShape3D else owner.shape.get_class(), owner.global_position, owner.global_basis.x])


## The longest part of it with no gap: past one a car meets the next run's blunt end, which is another matter.
func _longest(rail: Array, mid: float) -> Array:
	var best: Array = []
	var run: Array = []
	for q: Array in rail:
		if not run.is_empty() and q[0] - run[-1][0] > 4.5:
			run = []
		run.append(q)
		if run.size() > best.size() and not (not best.is_empty() and best[0][0] <= mid and best[-1][0] >= mid and run[0][0] > mid):
			best = run
		elif run[0][0] <= mid and q[0] >= mid:
			best = run             # (the run that holds the place itself goes before a longer one)
	return best


func _inward(rail: Array, i: int, side: float, median: bool) -> Vector2:
	var t := _tangent(rail, i)
	var right := Vector2(-t.y, t.x)
	if median:
		return right * side
	var mid := _middle(rail[i][0])
	return right * signf((mid - rail[i][1]).dot(right))


func _tangent(rail: Array, i: int) -> Vector2:
	var a := maxi(0, i - 2)
	var b := mini(rail.size() - 1, i + 2)
	return (rail[b][1] - rail[a][1]).normalized()


func _at(rail: Array, s: float) -> int:
	return clampi(rail.bsearch_custom([s], func(a, b): return a[0] < b[0]), 0, rail.size() - 1)


func _middle(s: float) -> Vector2:
	var i := clampi(along.bsearch(s), 1, along.size() - 1)
	return line[i - 1].lerp(line[i], clampf((s - along[i - 1]) / maxf(along[i] - along[i - 1], 0.01), 0.0, 1.0))


func _station(p: Vector2) -> float:
	var best := INF
	var out := 0.0
	for i in range(1, line.size()):
		var q := Geometry2D.get_closest_point_to_segment(p, line[i - 1], line[i])
		var d := p.distance_squared_to(q)
		if d < best:
			best = d
			out = along[i - 1] + line[i - 1].distance_to(q)
	return out


func _settled(most: float) -> void:
	var t := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - t < most * 1000.0:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout


## The sharpest bend of the road within 8 metres of a place along it.
func _bend_near(s: float) -> float:
	var most := 0.0
	for i in range(1, line.size() - 1):
		if absf(along[i] - s) < 8.0:
			most = maxf(most, absf((line[i] - line[i - 1]).angle_to(line[i + 1] - line[i])))
	return most
