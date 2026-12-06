extends Node
## Development tool: the mill village's models (art/mill.py, art/mill_dam.py,
## art/covered_bridge.py) and the mill's block scene (mods/base/blocks/mill.tscn).
##     -- --host --mill
## Reads the mill's block scene the city's way (core/block_scene.gd) and stands its pieces
## high over the city, on a patch of ground of its own, with the dam and the covered bridge
## beside it. Then checks that:
##   - the scene is read: the mill is a walk-in building, and the wheel and the runner
##     stone are pieces that turn (core/blocks/turn.gd);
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


## The dam's crest line (art/mill_dam.py; its record's notes), (x, z) in the dam's space:
## 64 m across, bowed 2.5 m upstream.
static func crest_line() -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in 17:
		var x := -32.0 + 4.0 * i
		out.append(Vector2(x, -2.5 * (1.0 - (x / 32.0) * (x / 32.0))))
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
	_say("Mill" in ids and "Wheel" in ids and "Stones" in ids, "its pieces: %s" % ", ".join(ids))
	var wheel: Node3D = null
	var stones: Node3D = null
	for pair in BlockScene.pieces(block):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
		if entry["id"] == "Wheel":
			wheel = node
		elif entry["id"] == "Stones":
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
	_say(wheel != null and wheel.has_method("angle") and stones != null and stones.has_method("angle"), "the wheel and the stones are turning nodes")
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
	var crest := _ray(space2, d0 + Vector3(0, 8, -3.0), d0 + Vector3(0, -2, -3.0))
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

	if "--mill-shots" in args:
		await _shots()
	print("MILL: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## With a window (-- --host --mill --mill-shots, no --headless): the three models set
## together roughly as in the reference photographs (the bridge over the creek, the dam's
## crest just downstream of it, the mill on the east bank at the bridge's end), on plain
## ground with no water, and pictures from the photographs' viewpoints saved in
## .test/mill_shots/. Where they really go is the PC's (its item 35); this only shows the
## models.
func _shots() -> void:
	var at := O + Vector3(400, 0, 0)
	var group := Node3D.new()
	holder.add_child(group)
	group.global_position = at
	var bed := -6.5
	_patch(group, Vector3(0, bed - 0.5, 0), Vector3(90, 1, 200), Color("6b5f4a"))            # the creek bed
	_patch(group, Vector3(-75, -0.5, 0), Vector3(70, 1, 200), Color("5f6f45"))               # the banks, at the deck's height
	_patch(group, Vector3(85, -0.5, 0), Vector3(90, 1, 200), Color("5f6f45"))
	_water(group, Vector3(0, bed + 2.62, -60), Vector2(90, 120), Color(0.30, 0.34, 0.26, 0.85))   # the pool above the dam
	_water(group, Vector3(0, bed + 0.3, 75), Vector2(90, 130), Color(0.24, 0.30, 0.25, 0.85))    # the creek below it
	var bridge := _model("res://mods/base/models/covered_bridge.glb", Vector3.ZERO)
	bridge.reparent(group, false)
	var dam := _model("res://mods/base/models/mill_dam.glb", Vector3.ZERO)
	dam.reparent(group, false)
	dam.position = Vector3(-4, bed, 9.5)
	var shot_falls := make_falls()
	dam.add_child(shot_falls)
	shot_falls.position.y = 0.3                 # the creek below stands 0.3 m over the bed
	shot_falls.height = DAM_CREST - 0.3
	var block: Dictionary = BlockScene.read(SCENE)
	var mill_place := Transform3D(Basis(Vector3.UP, PI / 2), Vector3(52, 0, 14))
	for pair in BlockScene.pieces(block):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		group.add_child(node)
		node.transform = mill_place * Transform3D(Basis.IDENTITY, -MILL_AT) * Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var cam := Camera3D.new()
	cam.fov = 60.0
	group.add_child(cam)
	cam.current = true
	var mill_in := func(p: Vector3) -> Vector3: return mill_place * (p)
	var views := [
		["mill_dam_and_bridge", Vector3(22, bed + 1.7, 52), Vector3(48, -1.0, 14)],
		["bridge_and_falls_from_downstream", Vector3(-12, bed + 1.6, 62), Vector3(0, -2.0, 0)],
		["falls_from_bank", Vector3(40, bed + 4.5, 16), Vector3(0, bed + 1.5, 6)],
		["bridge_from_the_bank", Vector3(-55, 1.7, 30), Vector3(0, 2.0, 0)],
		["mill_front_and_porch", mill_in.call(Vector3(-1, 1.6, 14)), mill_in.call(Vector3(0, 4.5, 5.5))],
		["wheel_close", mill_in.call(Vector3(-13, -1.0, 3.5)), mill_in.call(Vector3(-8.3, -1.7, -2.5))],
		["stones_inside", mill_in.call(Vector3(-1.5, 1.7, 3.5)), mill_in.call(Vector3(-4.5, 0.9, 0.0))],
		["through_the_bridge", Vector3(-46, 1.6, -1.9), Vector3(0, 1.6, -1.9)],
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
	var child: Node3D = node.get_child(0)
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
	q.transform = Transform3D(Basis(Vector3.FORWARD, PI / 2), wheel.global_position)     # the drum's axis along x, as the wheel's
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
