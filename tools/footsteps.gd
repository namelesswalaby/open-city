extends Node
## Check (pool P91, "footsteps on every surface"): a step for each surface, found where it should
## be, taken walking, running and landing, and the same on a guest.
##     -- --host --footsteps --footsteps-guest --port=N      the host (waits for a guest to watch)
##     -- --join=127.0.0.1 --footsteps --port=N              beside it, a few seconds later
##     ... --footsteps-break=wood    that surface's files taken out of the data: must FAIL (F1)
##   F1  every surface the item names (REQUIRED) and every surface movement/steps.json's rules can
##       give has at least one take that loads (core/footsteps.gd `streams`);
##   F2  the city's ground is told apart: the middle of a street is asphalt and its footway
##       pavement, a dirt track gravel, a line's open bed gravel, open country grass, deep water
##       water, a metro line's box tiles (each that the map has; one it lacks is said, not failed);
##   F3  floors high in the air, one for each of wood, metal, stone (no mark: the fallback), tiles
##       (a node named "Station") and a gravel one marked with a "step" meta: walked across, each
##       gives its own steps and no other, about one a stride; run across, fewer a metre;
##   F4  dropped 1.5 m onto a floor: a landing step;
##   F6  (host) no body in the built world has lost its surface to a name Godot made for it;
##   F5  (host, with a guest) the host's copy of the guest's body takes steps on the guest's wood
##       floor, from the position it is sent alone.
## The host ends FOOTSTEPS: PASS or FOOTSTEPS: FAIL (n); the guest FOOTSTEPS guest: PASS or FAIL (n).

const Footsteps := preload("res://core/footsteps.gd")

const REQUIRED := ["asphalt", "pavement", "grass", "gravel", "wood", "metal", "stone", "water", "tiles"]
const FLOOR := 60.0
const AT := Vector3(340.0, 0.0, -340.0)
const GUEST_OFF := Vector3(0.0, 0.0, 60.0)
const WATCH := 120.0

var main: Node
var me: Node3D
var failed := 0
var guest := false
var base := Vector3.ZERO
var _watched := false


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	guest = not args.has("--host")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	base = AT + (GUEST_OFF if guest else Vector3.ZERO)
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:traffic", "base:police"]:
			Rules.set_value(rule, 0)
	for a in args:
		if a.begins_with("--footsteps-break="):
			Footsteps.conf().get("surfaces", {}).erase(a.get_slice("=", 1))
	var who := "guest" if guest else "host"

	# F1: a step for every surface.
	var wanted := {}
	for s in REQUIRED + Footsteps.named_surfaces():
		wanted[s] = true
	var none: Array = []
	var takes := 0
	for s: String in wanted:
		var n := Footsteps.streams(s).size()
		takes += n
		if n == 0:
			none.append(s)
	_say(none.is_empty(), "F1 %d surfaces (%s), %d takes in all%s" % [wanted.size(), ", ".join(wanted.keys()), takes,
		"" if none.is_empty() else "; NO STEP for " + ", ".join(none)])

	# F2: the city's ground (the host only: the guest's map is the same).
	if not guest:
		_city_ground()
		_renamed_floors()

	# F3, F4: floors in the air. Both machines build both rows, so each sees the other's body stand.
	var kinds := [["wood", "step", "wood"], ["metal", "step", "metal"], ["stone", "", "stone"], ["tiles", "name", "Station"], ["gravel", "step", "gravel"]]
	# Each row its own names (item 255): two siblings both called "StationFloor" leave the second renamed by
	# Godot ("@StaticBody3D@N"), without "Station", and the guest's tiles floor was stone on every run.
	for row in 2:
		for i in kinds.size():
			_floor(AT + GUEST_OFF * row + Vector3(i * 8.0, 0, 0), kinds[i], "Host" if row == 0 else "Guest")
	await _wait(0.5)
	var watching: bool = multiplayer.is_server() and args.has("--footsteps-guest")
	if watching:
		_watch_guest()
	for i in kinds.size():
		var surface: String = kinds[i][0]
		var walk := await _walk(base + Vector3(i * 8.0, 0, 0), false)
		var run_it := await _walk(base + Vector3(i * 8.0, 0, 0), true)
		var others: Dictionary = walk["counts"].duplicate()
		others.merge(run_it["counts"])
		others.erase(surface)
		var w_n: int = walk["counts"].get(surface, 0)
		var r_n: int = run_it["counts"].get(surface, 0)
		var w_per := w_n / maxf(float(walk["far"]), 0.1)
		var r_per := r_n / maxf(float(run_it["far"]), 0.1)
		var stride := float(Footsteps.conf().get("stride", 0.75))
		_say(w_n >= 3 and r_n >= 3 and others.is_empty() and absf(w_per * stride - 1.0) < 0.35 and r_per < w_per,
			"F3 %s: walking %d steps over %.1f m (%.2f a stride), running %d over %.1f m (fewer a metre: %s), other surfaces %s" % [
			surface, w_n, walk["far"], w_per * stride, r_n, run_it["far"], r_per < w_per, others])
	var before: int = me.footsteps.landings
	me.velocity = Vector3.ZERO
	me.global_position = base + Vector3(0, FLOOR + 1.5, 0)
	await _wait(1.5)
	_say(me.footsteps.landings > before and me.footsteps.last == "wood", "F4 dropped 1.5 m onto the wood floor: %d landing steps, the last step on %s" % [me.footsteps.landings - before, me.footsteps.last])
	if guest:
		me.global_position = base + Vector3(0, FLOOR + 0.05, 0)      # stand still where the host can see us until it has looked
		await _wait(3.0)
	if watching:
		while not _watched:
			await get_tree().physics_frame
	print("FOOTSTEPS%s: %s" % [" guest" if guest else "", "PASS" if failed == 0 else "FAIL (%d)" % failed])
	get_tree().quit()


func _city_ground() -> void:
	var city = main.city
	var ways = city.ways
	var told: Array = []
	var gone: Array = []
	if ways != null:
		var kinds_seen := {}
		for w: Dictionary in ways.list:
			kinds_seen[str(w["kind"])] = int(kinds_seen.get(str(w["kind"]), 0)) + 1
		print("FOOTSTEPS F2 the map's ways by kind: %s; %d open stretches of line; %d stretches of line under the land" % [kinds_seen, ways.rail.size(), ways.lines._under.size() if ways.lines != null else 0])
		var found := {}
		for w: Dictionary in ways.list:
			var kind := str(w["kind"])
			var role := ""
			var by: Dictionary = Footsteps.conf().get("ways", {}).get(kind, {})
			if not (ways.look_of(kind).get("kerb") is Dictionary) or by.has("road") or by.has("pavement"):
				kind = ""                  # (a street here is a kerbed kind left to the default: asphalt, its footway pavement)
			if kind != "" and not found.has("street"):
				role = "street"
			elif str(w["kind"]) == "dirt_track" and not found.has("dirt_track"):
				role = "dirt_track"
			if role == "":
				continue
			for id: int in w["segs"]:
				var s: PackedFloat32Array = ways.seg[id]
				var a := Vector2(s[0], s[1])
				var b := Vector2(s[2], s[3])
				if a.distance_to(b) < 24.0:
					continue
				var mid := (a + b) * 0.5
				var across := (b - a).normalized().orthogonal()
				var half := float(w["width"]) * 0.5
				if role == "street":
					var look: Dictionary = ways.look_of(kind)
					if look.is_empty():
						continue
					var foot: float = half + float(look.get("shoulder", 0.0)) + float(look.get("kerb", {}).get("width", 0.3)) + 1.0
					var on := Footsteps.ground_at(main, mid.x, mid.y)
					var side := mid + across * foot
					var beside := Footsteps.ground_at(main, side.x, side.y)
					_say(on == "asphalt" and beside == "pavement", "F2 a street (" + kind + ") at (%.0f, %.0f): its middle %s (asphalt), %.1f m aside %s (pavement)" % [mid.x, mid.y, on, foot, beside])
				else:
					var on := Footsteps.ground_at(main, mid.x, mid.y)
					_say(on == "gravel", "F2 a dirt track at (%.0f, %.0f): %s (gravel)" % [mid.x, mid.y, on])
				found[role] = true
				break
		for role in ["street", "dirt_track"]:
			(told if found.has(role) else gone).append(role)
		if not ways.rail.is_empty():
			var r: Dictionary = ways.rail[ways.rail.size() / 2]
			var p: Vector3 = (r["a"] + r["b"]) * 0.5
			var on := Footsteps.ground_at(main, p.x, p.z)
			_say(on == "gravel", "F2 a line's open bed at (%.0f, %.0f): %s (gravel)" % [p.x, p.z, on])
			told.append("rail")
		else:
			gone.append("rail")
		if ways.lines != null and not ways.lines._under.is_empty():
			var u: Array = ways.lines._under[ways.lines._under.size() / 2]
			var p: Vector3 = (u[1] + u[2]) * 0.5 + Vector3.UP * 0.5
			var on := Footsteps.surface_at(main, null, p)
			_say(on == "tiles", "F2 inside a metro line's box at (%.0f, %.1f, %.0f): %s (tiles)" % [p.x, p.y, p.z, on])
			told.append("metro")
		else:
			gone.append("metro")
	# The grid's own streets (a map's roads between blocks, drawn by the ground's shader).
	var cs0: float = city.cell_size
	for k: Vector2i in city.cells:
		var block: Dictionary = city.cells[k].get("block", {})
		if not city._side_has_road(k, 0) or not block.get("pavement_ring", true):
			continue
		var x: float = k.x * cs0 - cs0 * 0.5
		var z: float = k.y * cs0
		if ways != null and not (ways.paved_at(x + 2.0, z).is_empty() and ways.paved_at(x + city.ROAD_HALF + 1.0, z).is_empty()):
			continue
		var on := Footsteps.ground_at(main, x + 2.0, z)
		var side := Footsteps.ground_at(main, x + city.ROAD_HALF + 1.0, z)
		_say(on == "asphalt" and side == "pavement", "F2 a street between blocks, west of block (%d, %d): 2 m in %s (asphalt), %.0f m in %s (pavement)" % [k.x, k.y, on, city.ROAD_HALF + 1.0, side])
		told.append("grid street")
		break
	# A block's paint: the first green slab (a lawn, a park) is grass.
	var lawn := false
	for k: Vector2i in city.cells:
		if lawn:
			break
		var block: Dictionary = city.cells[k].get("block", {})
		for slab in block.get("paint", []):
			var col := Color.from_string(str(slab.get("color", "#808080")), Color.GRAY)
			var size: Array = slab.get("size", [1, 0, 1])
			if slab.has("step") or not (col.g > maxf(col.r, col.b) * 1.08) or float(size[0]) < 3.0 or float(size[2]) < 3.0:
				continue
			var p: Array = slab.get("pos", [0, 0, 0])
			var x: float = k.x * cs0 + float(p[0])
			var z: float = k.y * cs0 + float(p[2])
			if ways != null and not ways.paved_at(x, z).is_empty():
				continue
			var top := true            # (a later slab over its middle would win)
			for other in block.get("paint", []).slice(block.get("paint", []).find(slab) + 1):
				var q: Array = other.get("pos", [0, 0, 0])
				var qs: Array = other.get("size", [1, 0, 1])
				if absf(float(p[0]) - float(q[0])) <= float(qs[0]) * 0.5 and absf(float(p[2]) - float(q[2])) <= float(qs[2]) * 0.5:
					top = false
			if not top:
				continue
			var on := Footsteps.ground_at(main, x, z)
			_say(on == "grass", "F2 green paint (%s) in block (%d, %d): %s (grass)" % [slab.get("color"), k.x, k.y, on])
			told.append("lawn")
			lawn = true
			break
	# Open country and deep water: the first of each on a 40 m grid over the map.
	var grass := false
	var water := false
	var cs: float = city.cell_size
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for k: Vector2i in city.cells:
		lo = Vector2(minf(lo.x, k.x * cs), minf(lo.y, k.y * cs))
		hi = Vector2(maxf(hi.x, k.x * cs), maxf(hi.y, k.y * cs))
	var x0 := lo.x
	while x0 < hi.x and not (grass and water):
		var z0 := lo.y
		while z0 < hi.y and not (grass and water):
			var k := Vector2i(roundi(x0 / cs), roundi(z0 / cs))
			if not grass and city.is_open_country(k) and ways != null and ways.paved_at(x0, z0).is_empty() \
					and float(city.water_at(x0, z0)) < city.surface(x0, z0):
				var on := Footsteps.ground_at(main, x0, z0)
				_say(on == "grass", "F2 open country at (%.0f, %.0f): %s (grass)" % [x0, z0, on])
				grass = true
			var wy := float(city.water_at(x0, z0))
			if not water and wy - city.surface(x0, z0) > 1.0:
				var on := Footsteps.surface_at(main, null, Vector3(x0, wy - 0.3, z0))
				_say(on == "water", "F2 water at (%.0f, %.0f), the feet 0.3 m under: %s (water)" % [x0, z0, on])
				water = true
			z0 += 40.0
		x0 += 40.0
	(told if grass else gone).append("open country")
	(told if water else gone).append("water")
	print("FOOTSTEPS F2 the ground told: %s; not on this map: %s" % [", ".join(told), ", ".join(gone) if not gone.is_empty() else "none"])
	if told.size() < 3:
		_say(false, "F2 fewer than three kinds of ground found on the map to tell apart")


## F6 (item 255): core/footsteps.gd reads a floor's surface from its name, and Godot renames a node added
## beside a sibling of the same name ("@StaticBody3D@12"), so a floor built in code could lose its mark and
## fall to the fallback. Every body in the built world whose name Godot made, with no "step" meta and nothing
## above it that names a surface, is listed: none is wanted.
func _renamed_floors() -> void:
	var fallback := str(Footsteps.conf().get("fallback", "stone"))
	var lost: Array = []
	var bodies := 0
	if OS.get_cmdline_user_args().has("--footsteps-break=rename"):     # two floors of one name side by side: F6 must FAIL
		for i in 2:
			var twin := StaticBody3D.new()
			twin.name = "Station"
			main.add_child(twin)
	var stack: Array = [main]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		stack.append_array(n.get_children())
		if not (n is StaticBody3D):
			continue
		bodies += 1
		if not str(n.name).begins_with("@"):
			continue
		if Footsteps.surface_of(main, n, (n as Node3D).global_position) == fallback and not n.has_meta("step"):
			lost.append(str(n.get_path()).trim_prefix(str(main.get_path()) + "/"))
	_say(lost.is_empty(), "F6 %d bodies in the built world; %d named by Godot and falling to %s%s" % [bodies, lost.size(), fallback,
		"" if lost.is_empty() else ": " + ", ".join(lost.slice(0, 6))])


## A floor 6 m by 30: [surface, how it is marked ("step" a meta, "name" a node name, "" nothing), the mark].
func _floor(at: Vector3, kind: Array, row: String) -> void:
	var body := StaticBody3D.new()
	body.name = (str(kind[2]) + "Floor" if kind[1] == "name" else "TestFloor_" + str(kind[0])) + row
	if kind[1] == "step":
		body.set_meta("step", kind[2])
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(6, 1, 30)
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = box.size
	mesh.mesh = bm
	body.add_child(mesh)
	main.add_child(body)
	body.global_position = at + Vector3(0, FLOOR - 0.5, 12)
	if not str(body.name).ends_with(row):
		_say(false, "F3 a test floor was renamed by Godot to %s: its name no longer marks it" % body.name)


## Walk (or run) north... along a floor from its near end for 3 s: {counts: steps by surface, far}.
func _walk(at: Vector3, run_it: bool) -> Dictionary:
	me.velocity = Vector3.ZERO
	me.rotation.y = PI          # facing +z, along the floor
	me.global_position = at + Vector3(0, FLOOR + 0.05, 0)
	me.stamina = 1.0
	await _wait(0.6)
	var from: Vector3 = me.global_position
	var was: Dictionary = me.footsteps.counts.duplicate()
	Input.action_press("move_fwd")
	if run_it:
		Input.action_press("sprint")
	await _wait(3.0)
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	var out := {}
	for s: String in me.footsteps.counts:
		var n: int = int(me.footsteps.counts[s]) - int(was.get(s, 0))
		if n > 0:
			out[s] = n
	return {"counts": out, "far": Vector2(me.global_position.x - from.x, me.global_position.z - from.z).length()}


## The host: its copy of the guest's body, moved only by what the guest sends, steps on wood.
func _watch_guest() -> void:
	var t := 0.0
	var them: Node3D = null
	var steps := 0
	var was := -1
	while t < WATCH:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if them == null or not is_instance_valid(them):
			if was >= 0:
				break
			for p in main.players.get_children():
				if p != me and p is Node3D and not p.is_queued_for_deletion():
					them = p
			continue
		var n: int = int(them.footsteps.counts.get("wood", 0))
		if was < 0:
			was = n
		steps = n - was
		if steps >= 3 and int(them.footsteps.counts.get("metal", 0)) >= 3:
			break
	var metal: int = int(them.footsteps.counts.get("metal", 0)) if them != null and is_instance_valid(them) else 0
	_say(steps >= 3 and metal >= 3,
		"F5 the host's copy of the guest's body: %d steps on wood, %d on metal (its counts %s)" % [steps, metal,
		them.footsteps.counts if them != null and is_instance_valid(them) else {}])
	# Then wait for the guest to finish and leave (item 255): a host that quit here cut the guest off in the
	# middle of its own F3, and its log ended "The multiplayer instance isn't currently active." with no summary.
	while them != null and is_instance_valid(them) and not them.is_queued_for_deletion() and t < WATCH:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	_watched = true


func _wait(secs: float) -> void:
	var t := 0.0
	while t < secs:
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _say(ok: bool, text: String) -> void:
	if not ok:
		failed += 1
	print("FOOTSTEPS%s %s %s" % [" guest" if guest else "", "ok  " if ok else "FAIL", text])
