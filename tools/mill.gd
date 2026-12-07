extends Node
## Development tool: the mill village's models (art/mill.py, art/mill_dam.py,
## art/covered_bridge.py) and the mill's block scene (mods/base/blocks/mill.tscn).
##     -- --host --mill
## Reads the mill's block scene the city's way (core/block_scene.gd) and stands its pieces
## high over the city, on a patch of ground of its own, with the dam and the covered bridge
## beside it. Then checks that:
##   - the scene is read: the mill is a walk-in building, and the wheel and the runner
##     stone are pieces (mill_wheel, mill_stone_runner; the mill's drive turns them, item 69);
##   - both turn at their speed (the angle each moves through in a measured time), and the
##     wheel's whole sweep is clear of every solid thing (it would grind into the pit);
##   - the runner stone sits on the bed stone, over the hurst's solid top;
##   - a person (a capsule 0.35 m round and 1.8 m tall, walked by move_and_slide) walks
##     from the street through the door to the stones, and up the first stair to the floor
##     above;
##   - a car (a box 2.0 x 1.5 x 4.6 m) drives through the covered bridge in either lane,
##     end to end, touching nothing, on a deck under it all the way, under 4.5 m of
##     headroom;
##   - the dam's crest is solid at its height, 2.7 m.
## Ends with MILL: PASS or FAIL. To see it fail: --mill-fat walks a person too wide for the
## door, --mill-wide drives a car too wide for the bridge.
## The falls (core/falls.gd, Windows 70): laid on the dam's crest line, the sheet runs from the
## crest's 2.7 m to the water below, the foam lies at its foot, and the sheet stands clear of the
## dam's solid face (a sheet inside the concrete would not be seen). --mill-low lays the sheet
## 1 m too low, and --mill-hug drops it straight down from the crest (no throw), to see the
## checks fail.

const BlockScene := preload("res://core/block_scene.gd")
const SCENE := "res://mods/base/blocks/mill.tscn"
const O := Vector3(0, 600, 0)                 # where the test stands, high over the city
const MILL_AT := Vector3(0, 0, 28)            # the mill's place in its block scene
# From art/mill.py (DOOR_X, S, STONES_AT, HURST, BED): where the door and the stones are in the mill's own space.
const DOOR_X := -2.8
const FRONT_Z := 5.5
const STONES := Vector3(-4.5, 0.0, 0.0)
const HURST := 0.5
const BED := 0.3
const BRIDGE_AT := Vector3(0, 0, -120)        # the bridge and the dam, beside the test's mill
const DAM_AT := Vector3(0, 0, -200)
const DAM_CREST := 2.7
const Falls := preload("res://core/falls.gd")
const SET := "res://mods/base/sets/mill_falls.tscn"
const SET_AT := Vector3(400, 0, 0)            # where the set stands, beside the test's mill
const TAIL := 0.3                             # the creek below the dam stands this far over the bed
const STONE_STOREY := 4.5                     # the mill's stone storey reaches this far below its street (art/mill.py)
const WHEEL_R := 2.55


## The dam's crest line (art/mill_dam.py; its record's notes), (x, z) in the dam's space:
## 64 m across, bowed 2.5 m upstream.
static func crest_line() -> PackedVector2Array:
	var out := PackedVector2Array()
	# Dead straight from the west bank to the east one (Windows 90; it bowed 2.5 m upstream and
	# stopped at x 32 before, with the old stepped stretch beyond).
	for i in 20:
		out.append(Vector2(-32.0 + 4.0 * i, 0.0))
	return out


static func make_falls(low := false) -> Node3D:
	var f: Node3D = Falls.new()
	f.name = "Falls"
	f.crest = crest_line()
	f.height = DAM_CREST - (1.0 if low else 0.0)
	return f

var main: Node
var failed := 0
var holder: Node3D
var set_node: Node3D
var fat := false
var wide := false


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--mill-fat" in args
	wide = "--mill-wide" in args
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "MillTest"
	main.add_child(holder)
	holder.global_position = O

	# --- The block scene, read the city's way.
	var block: Dictionary = BlockScene.read(SCENE)
	_say(not block.is_empty(), "the block scene %s is read" % SCENE)
	var walk_in := false
	for b in block.get("buildings", []):
		if str(b.get("id", "")) == "Mill" and bool(b.get("walk_in", false)):
			walk_in = true
	_say(walk_in, "the mill is listed as a walk-in building (gets level ground and a far box)")
	var ids: Array = []
	for e in block.get("pieces", []):
		ids.append(str(e["id"]))
	_say("Mill" in ids and "mill_wheel" in ids and "mill_stone_runner" in ids, "its pieces: %s" % ", ".join(ids))
	var wheel: Node3D = null
	var stones: Node3D = null
	for pair in BlockScene.pieces(block):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
		BlockScene._mark_grinds(node)          # (as the city does: the drive finds the mill_* parts, item 69)
		if entry["id"] == "mill_wheel":
			wheel = node
		elif entry["id"] == "mill_stone_runner":
			stones = node
	# The street in front of the mill: a patch of ground at the mill's street level.
	_ground(MILL_AT + Vector3(0, -0.5, 25), Vector3(60, 1, 38))
	# The bridge and the dam.
	var bridge := _model("res://mods/base/models/covered_bridge.glb", BRIDGE_AT)
	var dam := _model("res://mods/base/models/mill_dam.glb", DAM_AT)
	_say(bridge != null and dam != null, "the covered bridge and the dam load")
	for i in 10:
		await get_tree().physics_frame

	# --- Turning.
	_say(wheel != null and stones != null, "the wheel and the runner stone are pieces (mill_wheel, mill_stone_runner: the drive turns them, item 69)")
	if wheel != null and stones != null:
		await _turns(wheel, 6.0, 1.0, "the wheel")
		await _turns(stones, 120.0, 0.1, "the runner stone")
		_wheel_clear(wheel)
		var space := holder.get_world_3d().direct_space_state
		var hit := _ray(space, stones.global_position + Vector3(0, 1.6, 0), stones.global_position + Vector3(0, -2, 0))
		var gap: float = stones.global_position.y - hit.get("position", Vector3.ZERO).y if not hit.is_empty() else -1.0
		_say(absf(gap - (BED + 0.02)) < 0.04, "the runner stone's underside is %.2f m over the hurst's solid top (the bed stone is %.2f thick)" % [gap, BED])
		var want := O + MILL_AT + STONES
		_say(Vector2(stones.global_position.x - want.x, stones.global_position.z - want.z).length() < 0.02,
			"the runner stone stands over the bed stone's middle (art/mill.py STONES_AT)")

	# --- A person walks in through the door to the stones, and up the first stair.
	var base := O + MILL_AT
	var person := _person(base + Vector3(DOOR_X, 0.0, FRONT_Z + 5.0))
	var through_door := false
	var route := [Vector3(DOOR_X - 0.2, 0, FRONT_Z + 0.8), Vector3(-3.0, 0, 4.0), Vector3(-2.9, 0, 0.4)]
	var reached := true
	for p in route:
		var ok: bool = await _walk(person, base + p, 8.0)
		reached = reached and ok
		if person.global_position.z - base.z < FRONT_Z - 0.3 and absf(person.global_position.x - base.x - DOOR_X) < 0.9:
			through_door = true
	var feet := person.global_position.y - 0.9 - base.y
	var to_stones := Vector2(person.global_position.x - base.x - STONES.x, person.global_position.z - base.z - STONES.z).length()
	_say(reached and through_door and to_stones < 1.9 and absf(feet) < 0.1,
		"a person walks in through the door to the stones: %.2f m from their middle, feet at %.2f m (route %s)" % [to_stones, feet, "kept" if reached else "blocked"])
	var up := [Vector3(-1.2, 0, 0.0), Vector3(-1.2, 0, -1.0), Vector3(-1.7, 0, -4.65), Vector3(4.2, 3.0, -4.65)]
	reached = true
	for p in up:
		var ok2: bool = await _walk(person, base + p, 10.0)
		reached = reached and ok2
	feet = person.global_position.y - 0.9 - base.y
	_say(reached and feet > 2.9 and person.global_position.x - base.x > 3.3, "the person walks up the first stair to the floor above: feet at %.2f m" % feet)
	person.queue_free()

	# --- A car drives through the covered bridge.
	var space2 := holder.get_world_3d().direct_space_state
	var b0 := O + BRIDGE_AT
	var car := BoxShape3D.new()
	car.size = Vector3(4.6, 1.5, 8.0 if wide else 2.0)
	for lane in [-1.9, 1.9]:
		# The car's box stood every half metre from one approach to the other, 0.1 m over the
		# deck: any solid thing inside it at any of them is a place the car would hit.
		# (Not cast_motion: a box that starts touching something is let through by it.)
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = car
		var blocked := 0
		var first := ""
		var steps := 167
		for i in steps:
			q.transform = Transform3D(Basis.IDENTITY, b0 + Vector3(-41.5 + 0.5 * i, 0.1 + 0.75, lane))
			var hits := space2.intersect_shape(q, 1)
			if not hits.is_empty():
				blocked += 1
				if first == "":
					first = " (first at x %.1f)" % (-41.5 + 0.5 * i)
		_say(blocked == 0, "a car drives through the bridge in the lane at z %+.1f, x -41.5 to 41.5: %d of %d places touch something%s" % [lane, blocked, steps, first])
	var under := 0
	var low := 99.0
	var deck_min := 99.0
	var deck_max := -99.0
	for i in 43:
		var x := -42.0 + 2.0 * i
		var down := _ray(space2, b0 + Vector3(x, 2.0, 0), b0 + Vector3(x, -3.0, 0))
		if not down.is_empty():
			under += 1
			deck_min = minf(deck_min, down["position"].y - b0.y)
			deck_max = maxf(deck_max, down["position"].y - b0.y)
		var upr := _ray(space2, b0 + Vector3(x, 0.2, 0), b0 + Vector3(x, 12.0, 0))
		if not upr.is_empty():
			low = minf(low, upr["position"].y - b0.y)
	_say(under == 43 and deck_min > -0.05 and deck_max < 0.05, "the deck is under the car all the way: %d of 43 places, its top from %.2f to %.2f m" % [under, deck_min, deck_max])
	_say(low >= 4.5, "headroom over the deck: %.2f m (at least 4.5)" % low)

	# --- The dam's crest.
	var d0 := O + DAM_AT
	var crest := _ray(space2, d0 + Vector3(0, 8, -0.85), d0 + Vector3(0, -2, -0.85))   # the straight crest's top (it bowed to z -2.5 until Windows 90)
	var top: float = crest["position"].y - d0.y if not crest.is_empty() else -1.0
	_say(absf(top - DAM_CREST) < 0.1, "the dam's crest is solid at %.2f m (2.7 wanted)" % top)

	# --- The falls over it (core/falls.gd).
	var falls: Node3D = make_falls("--mill-low" in args)
	if "--mill-hug" in args:
		falls.throw = 0.0
	var dam_node := dam if dam != null else holder
	dam_node.add_child(falls)
	await get_tree().physics_frame
	var span: Vector2 = falls.sheet_span()
	_say(absf(span.x - DAM_CREST) < 0.05 and absf(span.y) < 0.05, "the falling sheet runs from %.2f m to %.2f m (the crest's 2.7 to the water below)" % [span.x, span.y])
	_say(falls.foam != null and falls.foam.mesh.get_aabb().size.x > 60.0, "the foam lies along the foot, %.1f m of it" % (falls.foam.mesh.get_aabb().size.x if falls.foam != null else 0.0))
	var inside := 0
	var looked := 0
	var dam_xf: Transform3D = falls.global_transform
	for p in crest_line().slice(1, 16):
		for t in [0.1, 0.3, 0.5, 0.7]:
			var q := PhysicsPointQueryParameters3D.new()
			q.position = dam_xf * falls.at(p, t)
			looked += 1
			if not space2.intersect_point(q, 1).is_empty():
				inside += 1
	_say(inside == 0, "the sheet stands clear of the dam's face: %d of %d points inside it" % [inside, looked])

	# --- The set: everything at the falls as one scene (mods/base/sets/mill_falls.tscn, Windows 71).
	await _set_checks(args)

	if "--mill-shots" in args:
		await _shots()
	print("MILL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## The set (mods/base/sets/mill_falls.tscn): the dam, its falls, the pool, the covered bridge,
## the mill and its race, as one scene. Checks that:
##   - it holds them all, the falls on the dam's crest line leaving it at the crest's height;
##   - the crest is straight and level from bank to bank, within 2 cm (Windows 90, walaby's
##     reference; the old stepped stretch and its thin falls are gone), and the falling sheet
##     does not run through the dam's solid shape;
##   - the pool stands just under the crest and reaches it along the whole span;
##   - the bridge stands just upstream of the crest (walaby, 14:58: "wouldnt the bridge be
##     above the dam?"), spanning the whole dam;
##   - the mill's stone storey reaches down to the creek bed, its wheel turns free and dips
##     into the creek below;
##   - the race takes water from the pool and brings it to the wheel's breast.
## --mill-set-off moves the bridge downstream of the crest and the race's end away from the
## wheel, to see those fail; --mill-hug (no throw) fails the thin falls too.
func _set_checks(args: PackedStringArray) -> void:
	var packed := load(SET) as PackedScene
	_say(packed != null, "the set %s loads" % SET)
	if packed == null:
		return
	var s := packed.instantiate() as Node3D
	var off := "--mill-set-off" in args
	if off:
		(s.get_node("Bridge") as Node3D).position.z = 14.0
		s.get_node("Race").set_meta("ends_at", Vector3(47.0, 2.55, 12.8))
	if "--mill-hug" in args:
		for f in s.find_children("*", "Node3D", true, false):
			if f.get_script() == Falls:
				f.throw = 0.0
	holder.add_child(s)
	set_node = s
	s.global_position = O + SET_AT
	for i in 5:
		await get_tree().physics_frame
	var missing: Array = []
	for n in ["Dam", "Falls", "Pool", "Bridge", "Mill", "Mill/Wheel", "Race"]:
		if not s.has_node(n):
			missing.append(n)
	_say(missing.is_empty(), "the set holds the dam, its falls, the pool, the bridge, the mill and its race%s" % ("" if missing.is_empty() else " (missing: %s)" % ", ".join(missing)))
	if not missing.is_empty():
		return

	# The falls on the crest.
	var falls: Node3D = s.get_node("Falls")
	var line := crest_line()
	var worst := 99.0
	if falls.crest.size() == line.size():
		worst = 0.0
		for i in line.size():
			worst = maxf(worst, falls.crest[i].distance_to(line[i]))
	var dam: Node3D = s.get_node("Dam")
	var leaves: float = falls.position.y + falls.height
	_say(worst < 0.02 and dam.position.length() < 0.01 and absf(leaves - DAM_CREST) < 0.03 and absf(falls.position.y - TAIL) < 0.03,
		"the set's falls lie on the dam's crest line (%.3f m off at most), from %.2f m down to the creek at %.2f m" % [worst, leaves, falls.position.y])

	# The crest straight and level from end to end (walaby: "the dam is completely straight
	# across the top"): a ray straight down on to the dam's solid shape every 2 m along the
	# crest's line finds it within 2 cm of one height, and the line has no bend.
	var space := s.get_world_3d().direct_space_state
	var tops: Array = []
	for i in 38:
		var x := -31.0 + 2.0 * i                # between the wing walls at -32 and 44
		var q := PhysicsRayQueryParameters3D.create(s.to_global(Vector3(x, 6.0, -0.85)), s.to_global(Vector3(x, 0.5, -0.85)))
		var hit := space.intersect_ray(q)
		tops.append(s.to_local(hit["position"]).y if not hit.is_empty() else -99.0)
	var lo: float = tops.min()
	var hi: float = tops.max()
	var bend := 0.0
	for p in line:
		bend = maxf(bend, absf(p.y - line[0].y))
	_say(hi - lo <= 0.02 and lo > 0.0 and bend < 0.01,
		"the dam's crest is straight and level: %d heights from %.3f to %.3f m along 76 m (2 cm allowed), its line %.2f m off straight" % [tops.size(), lo, hi, bend])

	# No sheet through the dam's solid shape.
	for which in [["the main falls", [falls], 1, 19]]:
		var inside := 0
		var looked := 0
		for f in which[1]:
			var xf: Transform3D = f.global_transform
			var cr: PackedVector2Array = f.crest
			for p in cr.slice(which[2], which[3]):
				for t in [0.1, 0.3, 0.5, 0.7, 0.85]:
					var q := PhysicsPointQueryParameters3D.new()
					q.position = xf * f.at(p, t)
					looked += 1
					if not space.intersect_point(q, 1).is_empty():
						inside += 1
		_say(looked > 0 and inside == 0, "in the set, %s stand clear of the dam's solid shape: %d of %d points inside it" % [which[0], inside, looked])

	# The pool.
	var pool: MeshInstance3D = s.get_node("Pool")
	var box: AABB = pool.mesh.get_aabb() if pool.mesh != null else AABB()
	var level: float = pool.position.y
	_say(level < DAM_CREST - 0.02 and level > DAM_CREST - 0.15 and box.position.x <= -32.0 and box.end.x >= 44.0 and box.end.z >= -1.0,
		"the pool stands at %.2f m, just under the crest's 2.70, from x %.1f to %.1f, reaching the crest (its downstream edge at z %.2f)" % [level, box.position.x, box.end.x, box.end.z])

	# The bridge just above the crest.
	var bridge: Node3D = s.get_node("Bridge")
	var above := 0.0 - bridge.position.z          # from the bridge's middle line to the crest (straight, at z 0)
	_say(above > 3.0 and above < 15.0 and bridge.position.x - 44.0 <= -32.0 and bridge.position.x + 44.0 >= 44.0,
		"the covered bridge stands %.1f m upstream of the crest (3 to 15 wanted), its ends at x %.1f and %.1f, past the dam's" % [above, bridge.position.x - 44.0, bridge.position.x + 44.0])

	# The mill on the creek.
	var mill: Node3D = s.get_node("Mill")
	var wheel: Node3D = s.get_node("Mill/mill_wheel")
	var foot := mill.position.y - STONE_STOREY
	var axle := s.to_local(wheel.global_position)
	_say(absf(foot) < 0.5 and axle.y - WHEEL_R < TAIL and axle.y - WHEEL_R > -0.2,
		"the mill's stone storey reaches the creek bed (its foot at %.2f m), and the wheel's foot is in the creek below (%.2f m, the water at %.2f)" % [foot, axle.y - WHEEL_R, TAIL])
	_wheel_clear(wheel)

	# The race.
	var race: Node3D = s.get_node("Race")
	var a: Vector3 = race.get_meta("starts_at", Vector3.ZERO)
	var b: Vector3 = race.get_meta("ends_at", Vector3.ZERO)
	var in_pool := a.x > 45.2 and a.x < 48.5 and a.z < -6.0 and absf(a.y - level) < 0.15
	var to_rim := Vector2(b.x - axle.x, b.y - axle.y).length()
	_say(in_pool and absf(to_rim - WHEEL_R) < 0.5 and absf(b.z - axle.z) < 0.6 and absf(b.y - axle.y) < 0.6,
		"the race takes its water from the pool (%s) and brings it to the wheel's breast: %.2f m from the axle (the rim is %.2f), %.2f m from its height" % ["in it" if in_pool else "not in it", to_rim, WHEEL_R, b.y - axle.y])


## With a window (-- --host --mill --mill-shots, no --headless): the set (above) on plain
## stand-in banks with the creek below it as water, and pictures from the photographs'
## viewpoints saved in .test/mill_shots/. Where the set goes on the map waits on the Mac's
## lane (DEVLOG, Windows 70 and 71).
func _shots() -> void:
	var at := O + SET_AT
	var group := Node3D.new()
	holder.add_child(group)
	group.global_position = at
	_patch(group, Vector3(6, -0.5, 0), Vector3(100, 1, 260), Color("6b5f4a"))               # the creek bed
	_patch(group, Vector3(-71, 6.0, 0), Vector3(70, 1, 260), Color("5f6f45"))               # the west bank, at the deck's height
	# The east bank, at the mill's street: upstream of the mill, and beyond it, leaving the wheel
	# pit and the tailrace open (the map's bank, when the set is placed, must leave them open too).
	_patch(group, Vector3(97, 3.8, -66), Vector3(98, 1, 128), Color("5f6f45"))
	_patch(group, Vector3(105, 3.8, 64), Vector3(82, 1, 132), Color("5f6f45"))
	_water(group, Vector3(6, TAIL, 75), Vector2(100, 140), Color(0.24, 0.30, 0.25, 0.85))  # the creek below the dam
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var cam := Camera3D.new()
	cam.fov = 60.0
	group.add_child(cam)
	cam.current = true
	var mill_place := Transform3D(Basis(Vector3.UP, PI / 2), Vector3(56, 4.3, 4.5))
	var mill_in := func(p: Vector3) -> Vector3: return mill_place * (p)
	var views := [
		["mill_dam_and_bridge", Vector3(26, 1.7, 42.5), Vector3(52, 5.5, 4.5)],
		["bridge_and_falls_from_downstream", Vector3(-8, 1.6, 52.5), Vector3(4, 4.5, -9.5)],
		["falls_from_bank", Vector3(44, 4.5, 6.5), Vector3(4, 1.5, -3.5)],
		["bridge_from_the_bank", Vector3(-51, 8.2, 20.5), Vector3(4, 8.5, -9.5)],
		["old_falls_and_race", Vector3(38, 2.2, 17), Vector3(42, 1.8, 1)],
		["pool_and_crest_from_upstream", Vector3(-28, 5.0, -45), Vector3(10, 2.6, -2)],
		["race_to_the_wheel", Vector3(42, 6.5, 22), Vector3(51, 2.6, 11)],
		["mill_front_and_porch", mill_in.call(Vector3(-1, 1.6, 14)), mill_in.call(Vector3(0, 4.5, 5.5))],
		["wheel_close", mill_in.call(Vector3(-13, -1.0, 3.5)), mill_in.call(Vector3(-8.3, -1.7, -2.5))],
		["stones_inside", mill_in.call(Vector3(-1.5, 1.7, 3.5)), mill_in.call(Vector3(-4.5, 0.9, 0.0))],
		["through_the_bridge", Vector3(-42, 8.1, -11.4), Vector3(4, 8.1, -11.4)],
	]
	var dir := ProjectSettings.globalize_path("res://.test/mill_shots")
	DirAccess.make_dir_recursive_absolute(dir)
	for v in views:
		cam.look_at_from_position(at + v[1], at + v[2], Vector3.UP)
		for i in 20:
			await get_tree().process_frame
		var image := get_viewport().get_texture().get_image()
		var ok := image != null and image.save_png(dir + "/" + v[0] + ".png") == OK
		_say(ok, "picture %s saved in .test/mill_shots/" % v[0])


func _water(parent: Node3D, centre: Vector3, size: Vector2, colour: Color) -> void:
	var mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = colour
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.roughness = 0.08
	mat.metallic_specular = 0.7
	plane.material = mat
	mesh.mesh = plane
	parent.add_child(mesh)
	mesh.position = centre


func _patch(parent: Node3D, centre: Vector3, size: Vector3, colour: Color) -> void:
	var mesh := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = colour
	box.material = mat
	mesh.mesh = box
	parent.add_child(mesh)
	mesh.position = centre


func _turns(node: Node3D, rpm: float, seconds: float, what: String) -> void:
	var child: Node3D = node                 # (item 69: the drive turns the part itself)
	var a: Quaternion = child.quaternion
	var t0 := Time.get_ticks_msec()
	await get_tree().create_timer(seconds).timeout
	await get_tree().process_frame
	var dt := (Time.get_ticks_msec() - t0) / 1000.0
	var moved := a.angle_to(child.quaternion)
	var want := fposmod(rpm / 60.0 * TAU * dt, TAU)
	want = minf(want, TAU - want)
	_say(moved > 0.05 and absf(moved - want) < 0.25 + want * 0.25, "%s turns: %.2f rad in %.2f s (%.2f wanted at %.0f a minute)" % [what, moved, dt, want, rpm])


func _wheel_clear(wheel: Node3D) -> void:
	var space := holder.get_world_3d().direct_space_state
	var drum := CylinderShape3D.new()
	drum.radius = 2.55
	drum.height = 1.3
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = drum
	q.transform = Transform3D(wheel.global_basis.orthonormalized() * Basis(Vector3.FORWARD, PI / 2), wheel.global_position)     # the drum's axis along the wheel's own x, its axle
	var hits := space.intersect_shape(q, 8)
	var names: Array = []
	for h in hits:
		names.append(str(h["collider"].name))
	_say(hits.is_empty(), "the wheel's sweep (2.55 m round, 1.3 m wide) touches nothing solid%s" % ("" if hits.is_empty() else ": " + ", ".join(names)))


func _person(at: Vector3) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.9 if fat else 0.35
	capsule.height = 1.8 if not fat else 1.85
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = at + Vector3(0, 0.95, 0)
	return body


## Walks the body towards a point (its feet's height ignored) at 3 m/s; true if it gets
## within 0.3 m of it across the ground in the time.
func _walk(body: CharacterBody3D, to: Vector3, seconds: float) -> bool:
	var left := seconds
	while left > 0.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		left -= dt
		var flat := Vector3(to.x - body.global_position.x, 0, to.z - body.global_position.z)
		if flat.length() < 0.3:
			return true
		var v := flat.normalized() * 3.0
		body.velocity = Vector3(v.x, body.velocity.y - 9.8 * dt if not body.is_on_floor() else 0.0, v.z)
		body.move_and_slide()
	return false


func _ground(centre: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	holder.add_child(body)
	body.position = centre


func _model(path: String, at: Vector3) -> Node3D:
	var packed := load(path) as PackedScene
	if packed == null:
		return null
	var node := packed.instantiate() as Node3D
	holder.add_child(node)
	node.position = at
	return node


func _ray(space: PhysicsDirectSpaceState3D, a: Vector3, b: Vector3) -> Dictionary:
	return space.intersect_ray(PhysicsRayQueryParameters3D.create(a, b))


func _say(ok: bool, what: String) -> void:
	print("MILL %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
