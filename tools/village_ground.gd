extends Node
## Development tool: is the ground round the mill solid where it is drawn, and drawn where it
## is solid? (item 72; walaby, 2026-12-07: "there's a lot of ground around the mill that isn't
## solid".)
##     -- --host --port=24601 --villageground --map=base:region
## Keeps the mill falls' square built (tools/mill_place.gd does the same), then walks a grid
## every metre across the mill village's whole footprint, in the set's frame: the yard, the
## street, the green, both banks of the creek, round the dam, the covered bridge's approaches,
## the shore under the mill's works. At each point:
##   - the drawn ground: the top of what is drawn as ground there (the city's ground, the
##     banks, the village's street, yard and green sheets), found by a ray against copies of
##     those meshes on a layer of their own, both faces;
##   - a hole: under the drawn ground, a ray against everything solid finds nothing within
##     0.5 m below it (a player or a car would sink or fall there);
##   - an invisible step: the top of the solid ground (the city's ground, the banks) stands
##     more than 0.5 m over the drawn ground, or is solid where nothing is drawn.
## Points in water deeper than the drawn ground (the creek bed, the pool) are counted apart and
## do not fail (one swims there); those on land fail. Ends with VILLAGE_GROUND: PASS or FAIL,
## the places listed by kind, 5 m squares merged.
##   - the player teleported from 4 km off by the big map's teleport to six places in the village
##     (whose square is not built when asked) stands on the banks' top once it is built, not
##     under it (the fault walaby found, item 72; core/player.gd, _restand_on_ground).
##     --villageground-off      removes the banks' solid (one piece), to see the check fail
##     --villageground-norestand  the player's restanding off (core/player.gd, restand_off), to see
##                              the teleports fail; with --villageground-shots, pictures from there
##     --villageground-once     leaves out going away and coming back
##     --villageground-shots    (with a window) pictures of the worst places, .test/village_ground/

const CELL := Vector2i(-64, -67)
const SHADOW := 1 << 19             # the drawn ground's copies: a layer nothing in the game uses
const X_RANGE := Vector2(-130.0, 130.0)    # the banks' whole reach (core/blocks/banks.gd: reach -125..125)
const Z_RANGE := Vector2(-170.0, 90.0)     # ...and their run with its tapers (-125 - 40 .. 45 + 40)
const TOL := 0.5

var main: Node
var failed := 0
var _shadow: StaticBody3D
var _ground_bodies: Array = []       # RIDs of the solid ground's bodies
var _walker: CharacterBody3D         # a person's capsule, dropped on each point as a body meets the ground (not as a ray does)
var _car: CharacterBody3D            # a car's box, the same
var _shot_prefix := ""


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	while not main.in_game:
		await get_tree().physics_frame
	var city = main.city
	city.extra_anchors = [city.origin(CELL)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	var near: Array = []
	for dx in range(-2, 3):
		for dz in range(-2, 3):
			near.append(CELL + Vector2i(dx, dz))
	while Time.get_ticks_msec() - began < 90000:
		var all := true
		for k in near:
			if city.cells.has(k) and not (city.is_loaded(k) and city.is_live(k)):
				all = false
		if all and city.is_loaded(CELL):
			break
		await get_tree().process_frame
	var root: Node3D = city.cells[CELL].get("root") if city.cells.has(CELL) else null
	var set_node: Node3D = root.find_child("MillFalls", true, false) as Node3D if root != null else null
	if set_node == null:
		_say(false, "the mill falls' set is on its square")
		_end()
		return
	# Every square under the footprint built (open country too), not only the listed ones.
	var under := {}
	var x := X_RANGE.x
	while x <= X_RANGE.y + 0.1:
		var z := Z_RANGE.x
		while z <= Z_RANGE.y + 0.1:
			under[city.cell_of(set_node.global_transform * Vector3(x, 0.0, z))] = true
			z += 10.0
		x += 10.0
	began = Time.get_ticks_msec()
	var missing: Array = []
	while Time.get_ticks_msec() - began < 90000:
		missing = []
		for k in under:
			if not city.is_loaded(k):
				missing.append(k)
		if missing.is_empty():
			break
		await get_tree().process_frame
	print("VILLAGE_GROUND: %d squares under the footprint, %d not built after %.1f s %s" % [under.size(), missing.size(), (Time.get_ticks_msec() - began) / 1000.0, str(missing)])
	for i in 30:
		await get_tree().physics_frame
	if "--villageground-off" in args:
		var b := set_node.find_child("BanksBody", true, false)
		if b != null:
			b.get_parent().remove_child(b)
			b.free()
			print("VILLAGE_GROUND: the banks' solid taken away (--villageground-off)")
	_build_shadow(set_node)
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.8
	_walker = _body(cap)
	var box := BoxShape3D.new()
	box.size = Vector3(1.9, 1.2, 4.4)
	_car = _body(box)
	for i in 3:
		await get_tree().physics_frame
	var res := _walk(set_node)
	await _drops(set_node)
	# Gone away and come back, as a player does: the square unbuilt, then built again round the
	# player (from its kept file, core/baked.gd, where it has one), and walked again.
	if not "--villageground-once" in args:
		set_node = await _away_and_back(set_node)
		if set_node != null:
			_build_shadow(set_node)
			for i in 3:
				await get_tree().physics_frame
			print("VILLAGE_GROUND: walked again after going away and coming back")
			res = _walk(set_node)
	if "--villageground-norestand" in args and main.local_player() != null:
		main.local_player().restand_off = true
		_shot_prefix = "before_"
	await _teleports()
	if "--villageground-shots" in args:
		var root2: Node3D = main.city.cells[CELL].get("root") if main.city.cells.has(CELL) else null
		set_node = root2.find_child("MillFalls", true, false) as Node3D if root2 != null else set_node
		await _shots(set_node, res)
	_end()


## As walaby comes: from far off, by the big map's teleport (main.request_teleport, a
## middle-click on the map), to places in the village whose square is not built when he asks.
## Where does he stand once it is built round him? Under the banks' top by more than 0.5 m is
## the fault: under the ground, where it is neither drawn (seen from below) nor solid.
const TELEPORT_TO := [["the street by the store", 78.0, -9.0], ["the yard", 70.0, 4.0], ["the green", 95.0, -40.0],
	["the street's south end", 78.0, 30.0], ["the west bank", -60.0, -40.0], ["the bridge road", 60.0, -9.5]]


func _teleports() -> void:
	var city = main.city
	var pl = main.local_player()
	if pl == null:
		_say(false, "the host's player is there to teleport")
		return
	city.extra_anchors = []
	Rules.set_value("base:teleport", true)      # the cheat, on (item 232 made it off by default)
	for t in TELEPORT_TO:
		var sn := _set_now()
		if sn == null:
			_say(false, "the set is there before teleporting to %s" % t[0])
			return
		var xf: Transform3D = sn.global_transform
		var banks := sn.find_child("Banks", true, false)
		var target := xf * Vector3(float(t[1]), 0.0, float(t[2]))
		var top: float = xf.origin.y + float(banks.height_at(float(t[1]), float(t[2])))
		pl.teleport(target + Vector3(4000.0, 60.0, 4000.0))
		var began := Time.get_ticks_msec()
		while Time.get_ticks_msec() - began < 30000 and city.is_loaded(CELL):
			await get_tree().process_frame
		await get_tree().process_frame
		main.request_teleport(target.x, target.z)
		began = Time.get_ticks_msec()
		while Time.get_ticks_msec() - began < 30000 and not (city.is_loaded(CELL) and _set_now() != null):
			await get_tree().physics_frame
		for i in 120:
			await get_tree().physics_frame
		var feet: float = pl.global_position.y
		if "--villageground-shots" in OS.get_cmdline_user_args() and TELEPORT_TO.find(t) < 2:
			var sn2 := _set_now()
			var eye: Vector3 = pl.global_position + Vector3.UP * 1.6
			var look: Vector3 = sn2.global_transform * Vector3(89.0, 5.0, -9.5) if TELEPORT_TO.find(t) == 0 else sn2.global_transform * Vector3(56.0, 6.0, 4.5)
			await _snap("%steleported_to_%s" % [_shot_prefix, str(t[0]).replace(" ", "_").replace("'", "")], eye, look)
		_say(feet > top - TOL, "teleported from 4 km off to %s (set %.0f, %.0f): stands at %.2f, the banks' top there %.2f (%s)" % [t[0], t[1], t[2], feet, top, "on it" if feet > top - TOL else "UNDER the ground by %.2f m" % (top - feet)])


## A picture from a point in the world towards another, in the game's own light.
func _snap(name: String, from: Vector3, to: Vector3) -> void:
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var cam := Camera3D.new()
	cam.fov = 70.0
	cam.far = 3000.0
	get_tree().root.add_child(cam)
	cam.global_position = from
	cam.look_at(to)
	cam.current = true
	for f in 20:
		await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/village_ground"))
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://.test/village_ground/%s.png" % name))
	print("VILLAGE_GROUND shot: .test/village_ground/%s.png" % name)
	cam.queue_free()


func _set_now() -> Node3D:
	var city = main.city
	if not city.cells.has(CELL):
		return null
	var root = city.cells[CELL].get("root")
	if root == null or not is_instance_valid(root):
		return null
	return (root as Node).find_child("MillFalls", true, false) as Node3D


func _away_and_back(set_node: Node3D) -> Node3D:
	var city = main.city
	var pl = main.local_player()
	if pl == null:
		return null
	var home: Vector3 = set_node.global_transform * Vector3(78.0, 6.0, -20.0)
	city.extra_anchors = []
	pl.teleport(home + Vector3(3000.0, 40.0, 3000.0))
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 60000 and city.is_loaded(CELL):
		await get_tree().process_frame
		if pl.global_position.y < -100.0:
			pl.teleport(home + Vector3(3000.0, 40.0, 3000.0))
	_say(not city.is_loaded(CELL), "the mill's square is unbuilt once the player is 4 km off (%.1f s)" % ((Time.get_ticks_msec() - began) / 1000.0))
	_shadow.queue_free()
	_ground_bodies = []
	pl.teleport(home)
	began = Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 60000 and not (city.is_loaded(CELL) and city.cells[CELL].get("root") != null and city.cells[CELL]["root"].find_child("Village", true, false) != null):
		await get_tree().process_frame
	for i in 180:
		await get_tree().physics_frame
	var root: Node3D = city.cells[CELL].get("root") if city.cells.has(CELL) else null
	var sn: Node3D = root.find_child("MillFalls", true, false) as Node3D if root != null else null
	_say(sn != null, "the mill's square built again round the player come back (%.1f s)" % ((Time.get_ticks_msec() - began) / 1000.0))
	return sn


## Copies of what is drawn as ground, on a layer of their own: the city's ground near the set
## (each square's Ground body's mesh), the banks' mesh, the village's sheets.
func _build_shadow(set_node: Node3D) -> void:
	_shadow = StaticBody3D.new()
	_shadow.name = "VillageGroundShadow"
	_shadow.collision_layer = SHADOW
	_shadow.collision_mask = 0
	get_tree().root.add_child(_shadow)
	var meshes: Array = []
	var city = main.city
	var here: Vector3 = set_node.global_position
	for g in get_tree().root.find_children("Ground", "StaticBody3D", true, false):
		var gp: Vector3 = (g as Node3D).global_position
		if Vector2(gp.x - here.x, gp.z - here.z).length() > 400.0:
			continue
		_ground_bodies.append((g as StaticBody3D).get_rid())
		for mi in (g as Node).get_children():
			if mi is MeshInstance3D:
				meshes.append(mi)
	var banks := set_node.find_child("Banks", true, false)
	if banks != null:
		var bm := banks.get_node_or_null("BanksMesh")
		if bm != null:
			meshes.append(bm)
		var bb := banks.get_node_or_null("BanksBody")
		if bb != null:
			_ground_bodies.append((bb as StaticBody3D).get_rid())
	var village := set_node.find_child("Village", true, false)
	if village != null:
		for mi in village.get_children():
			if mi is MeshInstance3D:
				meshes.append(mi)
	var n := 0
	# What lies in the creek and is stood on as ground: the sandstone ledges (core/blocks/dress.gd,
	# one MultiMesh). Not the reeds and trees, nor the boulders and edge rocks: a rock's solid box
	# (mods/base/street/rock_*.json) sits inside its rounded model, so its top stands up to 0.3 m
	# of its size over the box and its edges overhang it, which is a rock, not a hole.
	var dress := set_node.find_child("Dress", true, false)
	if DisplayServer.get_name() == "headless":
		print("VILLAGE_GROUND: (headless: a MultiMesh keeps no transforms to read, so the ledges are judged only with a window)")
		dress = null
	if dress != null:
		for mm in dress.find_children("*", "MultiMeshInstance3D", true, false):
			var kind := str(mm.get_parent().name)
			if kind != "Ledges":
				continue
			var m: MultiMesh = (mm as MultiMeshInstance3D).multimesh
			if m == null or m.mesh == null:
				continue
			var shape := m.mesh.create_trimesh_shape()
			shape.backface_collision = true
			for i in m.instance_count:
				var cs := CollisionShape3D.new()
				cs.shape = shape
				cs.transform = (mm as MultiMeshInstance3D).global_transform * m.get_instance_transform(i)
				cs.set_meta("what", "%s/%s #%d" % [kind, str(mm.name), i])
				_shadow.add_child(cs)
				n += 1
	for mi in meshes:
		var mesh: Mesh = (mi as MeshInstance3D).mesh
		if mesh == null:
			continue
		var shape := mesh.create_trimesh_shape()
		if shape == null:
			continue
		shape.backface_collision = true
		var cs := CollisionShape3D.new()
		cs.shape = shape
		cs.transform = (mi as MeshInstance3D).global_transform
		cs.set_meta("what", str((mi as Node).get_parent().name) + "/" + str((mi as Node).name))
		_shadow.add_child(cs)
		n += 1
	print("VILLAGE_GROUND: %d drawn ground pieces copied, %d solid ground bodies" % [n, _ground_bodies.size()])


func _body(shape: Shape3D) -> CharacterBody3D:
	var b := CharacterBody3D.new()
	b.collision_layer = 0
	b.collision_mask = 1
	var cs := CollisionShape3D.new()
	cs.shape = shape
	b.add_child(cs)
	get_tree().root.add_child(b)
	return b


## Does a body let down onto the drawn ground at p (its foot 1 m over it) meet something within
## 1.5 m of falling? A ray can hit a face a body passes through (Jolt's rules for a face's back).
func _lands(b: CharacterBody3D, p: Vector3, yd: float, half: float) -> bool:
	var t := Transform3D(Basis(), Vector3(p.x, yd + 1.0 + half, p.z))
	return b.test_move(t, Vector3(0.0, -1.5 - TOL, 0.0))


## Is the body, stood with its foot 1 m over the drawn ground, already in something solid?
func _inside(b: CharacterBody3D, p: Vector3, yd: float, half: float) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = (b.get_child(0) as CollisionShape3D).shape
	q.transform = Transform3D(Basis(), Vector3(p.x, yd + 1.0 + half, p.z))
	q.collision_mask = 1
	return not get_viewport().world_3d.direct_space_state.intersect_shape(q, 1).is_empty()


func _ray(from: Vector3, to: Vector3, mask: int, exclude: Array = []) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, to, mask)
	q.exclude = exclude
	q.hit_back_faces = true
	return get_viewport().world_3d.direct_space_state.intersect_ray(q)


## The solid ground's top: the first hit among the ground's own bodies, skipping anything else.
func _ground_top(from: Vector3, to: Vector3) -> Dictionary:
	var ex: Array = []
	for i in 24:
		var h := _ray(from, to, 1, ex)
		if h.is_empty():
			return {}
		if (h["rid"] as RID) in _ground_bodies:
			return h
		ex.append(h["rid"])
	return {}


func _walk(set_node: Node3D) -> Dictionary:
	var city = main.city
	var xf := set_node.global_transform
	var pool := set_node.find_child("Pool", true, false) as Node3D
	var places := {}              # "kind|sx|sz" -> [count, x, z, worst]
	var counts := {"wet_high": 0, "wet_high_most": 0.0, "inside": 0, "falls": 0, "gaps": 0, "points": 0, "holes": 0, "steps": 0, "undrawn": 0, "wet": 0, "nothing": 0}
	var wet_holes := 0
	var worst: Array = []
	var x := X_RANGE.x
	while x <= X_RANGE.y:
		var z := Z_RANGE.x
		while z <= Z_RANGE.y:
			counts["points"] += 1
			var p := xf * Vector3(x, 0.0, z)
			var top := Vector3(p.x, p.y + 80.0, p.z)
			var bot := Vector3(p.x, p.y - 40.0, p.z)
			var d := _ray(top, bot, SHADOW)
			var g := _ground_top(top, bot)
			var water: float = city.water_at(p.x, p.z)
			if pool != null and x > -33.0 and x < 48.5 and z < -1.0 and z > -125.0:
				water = maxf(water, pool.global_position.y + 2.62)
			var kind := ""
			var by := 0.0
			if d.is_empty():
				if not g.is_empty():
					kind = "undrawn"
				else:
					counts["nothing"] += 1
					kind = "gap"
			else:
				var yd: float = d["position"].y
				var wet := water > yd + 0.05
				var s := _ray(Vector3(p.x, yd + TOL, p.z), Vector3(p.x, yd - TOL, p.z), 1)
				if s.is_empty():
					if wet:
						wet_holes += 1
					else:
						kind = "hole"
						var deeper := _ray(Vector3(p.x, yd, p.z), bot, 1)
						by = yd - (deeper["position"].y if not deeper.is_empty() else bot.y)
				elif _inside(_walker, p, yd, 0.9):
					counts["inside"] += 1           # in a building's or a wall's solid: nobody stands there
				elif not _lands(_walker, p, yd, 0.9):
					kind = "walker_falls"
				elif int(x) % 2 == 0 and int(z) % 2 == 0 and not _inside(_car, p, yd, 0.6) and not _lands(_car, p, yd, 0.6):
					kind = "car_falls"
				elif not g.is_empty() and g["position"].y > yd + TOL:
					kind = "step"
					by = g["position"].y - yd
				if wet:
					counts["wet"] += 1
					if yd - xf.origin.y > 3.0:
						counts["wet_high"] += 1
						counts["wet_high_most"] = maxf(counts["wet_high_most"], water - yd)
			if kind != "":
				var ck: String = {"hole": "holes", "step": "steps", "undrawn": "undrawn", "gap": "gaps"}.get(kind, "falls")
				counts[ck] += 1
				var key := "%s|%d|%d" % [kind, floori(x / 5.0), floori(z / 5.0)]
				if not places.has(key):
					places[key] = [0, x, z, 0.0]
				places[key][0] += 1
				places[key][3] = maxf(places[key][3], by)
				if places[key].size() < 5 and not d.is_empty():
					var owner_id: int = _shadow.shape_find_owner(int(d["shape"]))
					var sh: Node = _shadow.shape_owner_get_owner(owner_id)
					places[key].append(str(sh.get_meta("what", sh.name)) if sh != null else "?")
			z += 1.0
		x += 1.0
	var keys := places.keys()
	keys.sort_custom(func(a, b): return (1 if str(a).begins_with("gap") else 0) < (1 if str(b).begins_with("gap") else 0) or ((str(a).begins_with("gap")) == (str(b).begins_with("gap")) and places[a][0] > places[b][0]))
	var shown := 0
	for k in keys:
		var e: Array = places[k]
		if shown < 40:
			print("VILLAGE_GROUND place: %s, %d points from set (%.0f, %.0f), %.2f m%s" % [str(k).get_slice("|", 0), e[0], e[1], e[2], e[3], (", drawn by " + str(e[4])) if e.size() > 4 else ""])
		shown += 1
		worst.append([str(k).get_slice("|", 0), e[1], e[2], e[0]])
	print("VILLAGE_GROUND: %d points every 1 m over set x %.0f..%.0f, z %.0f..%.0f; %d holes, %d invisible steps, %d solid but undrawn; %d under water (%d of them with no bed within %.1f m, not failed); %d with nothing at all; %d places" % [
		counts["points"], X_RANGE.x, X_RANGE.y, Z_RANGE.x, Z_RANGE.y, counts["holes"], counts["steps"], counts["undrawn"], counts["wet"], wet_holes, TOL, counts["nothing"], places.size()])
	print("VILLAGE_GROUND: %d points whose drawn ground stands over 3 m above the set's zero (the banks' top, the street) and yet under the water's level there, by up to %.2f m" % [counts["wet_high"], counts["wet_high_most"]])
	print("VILLAGE_GROUND: %d dry points with no ground at all, drawn or solid (gaps)" % counts["gaps"])
	print("VILLAGE_GROUND: %d dry points where a person's capsule or a car's box let down onto the drawn ground meets nothing (%d points inside solids, skipped)" % [counts["falls"], counts["inside"]])
	var bad: int = counts["falls"] + counts["holes"] + counts["steps"] + counts["undrawn"] + counts["gaps"]
	_say(bad == 0, "every drawn point of the village's ground is solid within %.1f m, and nothing solid stands undrawn (%d bad points in %d places)" % [TOL, bad, places.size()])
	return {"worst": worst}


## The game's own player, put 0.3 m over the drawn ground at points every 9 m across the village
## and the banks by it, left to fall and settle for half a second as in play (time enough to
## fall 1.2 m): where do they come to rest? Below the drawn ground by more than 0.5 m is a fall
## through it.
func _drops(set_node: Node3D) -> void:
	var pl = main.local_player()
	if pl == null:
		_say(false, "the host's player is there to be dropped")
		return
	var xf := set_node.global_transform
	var sunk: Array = []
	var n := 0
	var x := -40.0
	while x <= 115.0:
		var z := -112.0
		while z <= 44.0:
			var p := xf * Vector3(x, 0.0, z)
			var d := _ray(Vector3(p.x, p.y + 80.0, p.z), Vector3(p.x, p.y - 40.0, p.z), SHADOW)
			z += 9.0
			if d.is_empty() or _inside(_walker, p, d["position"].y, 0.9):
				continue
			var yd: float = d["position"].y
			if main.city.water_at(p.x, p.z) > yd:
				continue                     # in water: one swims
			n += 1
			pl.teleport(Vector3(p.x, yd + 0.3, p.z))
			for f in 30:
				await get_tree().physics_frame
			var y: float = pl.global_position.y
			if y < yd - TOL:
				sunk.append("set (%.0f, %.0f): rest %.2f, drawn %.2f" % [x, z - 9.0, y, yd])
		x += 9.0
	for w in sunk.slice(0, 30):
		print("VILLAGE_GROUND drop sinks: ", w)
	_say(sunk.is_empty(), "the player dropped 0.3 m onto the drawn ground at %d dry points every 9 m comes to rest on it (%d sink through)" % [n, sunk.size()])


func _shots(set_node: Node3D, res: Dictionary) -> void:
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 3000.0
	set_node.add_child(cam)
	cam.current = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/village_ground"))
	# [name, where the camera stands (set frame, metres over the banks there), what it looks at]
	var views: Array = [
		["overview_from_south", Vector3(80, 45, 75), Vector3(75, 0, -30)],
		["overview_from_west_bank", Vector3(-60, 35, -20), Vector3(60, 0, -20)],
		["yard_and_bridge_road", Vector3(84, 2, 10), Vector3(55, 0, -6)],
		["street_north", Vector3(78, 2, 36), Vector3(78, 0, -60)],
		["green", Vector3(110, 3, -50), Vector3(90, 0, -30)],
		["east_bank_edge", Vector3(118, 3, -100), Vector3(118, 0, 20)],
		["west_bank", Vector3(-110, 3, -100), Vector3(-60, 0, 20)],
		["dam_west_end", Vector3(-55, 3, -20), Vector3(-30, 0, 0)],
		["downstream_east_bank", Vector3(70, 3, 70), Vector3(50, 0, 20)],
		["bank_end_south", Vector3(40, 6, 110), Vector3(40, 0, 50)],
	]
	for w in (res["worst"] as Array).slice(0, 4):
		views.append([str(w[0]), Vector3(float(w[1]) - 9.0, 6.0, float(w[2]) - 9.0), Vector3(float(w[1]), 0.0, float(w[2]))])
	var i := 0
	var banks := set_node.find_child("Banks", true, false)
	for v in views:
		var at: Vector3 = v[1]
		var to: Vector3 = v[2]
		var gy: float = banks.height_at(at.x, at.z) if banks != null else 0.0
		var ty: float = banks.height_at(to.x, to.z) if banks != null else 0.0
		cam.position = Vector3(at.x, maxf(gy, 0.3) + at.y, at.z)
		cam.look_at(set_node.to_global(Vector3(to.x, maxf(ty, 0.3) + to.y, to.z)))
		for f in 20:
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		var name := "%s%02d_%s.png" % [_shot_prefix, i, str(v[0])]
		img.save_png(ProjectSettings.globalize_path("res://.test/village_ground/" + name))
		print("VILLAGE_GROUND shot: .test/village_ground/" + name)
		i += 1


func _end() -> void:
	main.city.extra_anchors = []
	print("VILLAGE_GROUND: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("VILLAGE_GROUND %s: %s" % ["ok" if ok else "FAIL", what])
