extends Skeleton3D
## One skin on nineteen controls. Poses are in metres, local +Z forward, foot origin.
## The previous model keeps its named attachment and gameplay nodes. Only visual
## transforms change here. No additional network state or changes to seat ownership.
const Geometry := preload("res://core/human_geometry.gd")
const Kinds := preload("res://core/kinds.gd")
const Look := preload("res://core/look.gd")
const Gait := preload("res://core/gait.gd")
const Moves := preload("res://core/moves.gd")
const PHASES := 48
const SIDES := ["_l", "_r"]
const BONE_COUNT := 19
var surface := MeshInstance3D.new()
var design: Dictionary
var style := 0
var distant := false
var sitting := 0.0
var frames: Array[Transform3D] = []
var original := {}
var distance := 0.0
var cutoff := 15.0
var step_length := 0.635
var clock := 0.0
var lean := 0.0
var leg := 1.0
var train: Node3D
var last_phase := -1
var seat_drop := 0.82
var gait_row := {}                # "gait" in the figure's file, or empty: the walk as it was
var own := 0                      # their own number
var strides := 0                  # whole strides walked: each step lands in its own way
var push := 0.0                   # how hard they are speeding up (below 0: slowing down)
var was_speed := 0.0
var carried := {}                 # how their mood is carried (one of "carriage" in the gait row)
var seat_time := 0.35
var stood := 0.0                  # seconds on their feet, as drawn: somebody first seen on a seat does not sit down on it
var going_down := {}              # the move they are sitting down in
var seat_anchor := Vector3.ZERO
var seat_yaw := 0.0
var floor_body: CollisionObject3D
var wardrobe := false
var lifting := false
var pose_only := false
var entering := 0.0
var fall_from: Array[Basis] = []
var was_down := false
var last_down := Transform3D.IDENTITY
var rise_from: Array[Transform3D] = []
var _carried: Node3D               # what was held by the risen hand in the last frame, and not by the arm it hangs on
var _carried_home: Transform3D     # its own place on that arm
var _lay_in_hand: Variant = null   # where it lay in the right hand while they were down
var _lay: Node3D                   # and which thing that was
static var stays_on_arm := false   # checks: what is held hangs on the standing arm while they get up, as it did before 2027-01-01
var rise_time := 0.0
var moves := Moves.new()          # the recorded moves laid over what is worked out here (core/moves.gd)
var pace := 0.0                   # metres a second, for the walk
## Which part of the figure each bone belongs to, and goes with.
const PART_OF := {"hips": "hips", "waist": "torso", "chest": "torso", "collar_l": "torso", "collar_r": "torso",
	"neck": "head", "head": "head",
	"upper_l": "upper_arm_l", "fore_l": "forearm_l", "hand_l": "forearm_l", "upper_r": "upper_arm_r", "fore_r": "forearm_r", "hand_r": "forearm_r",
	"thigh_l": "thigh_l", "shin_l": "shin_l", "shoe_l": "shin_l", "thigh_r": "thigh_r", "shin_r": "shin_r", "shoe_r": "shin_r"}
## The bone at each part's own joint, and the bone its stump is left on.
const JOINT_OF := {"head": "neck", "upper_arm_l": "upper_l", "upper_arm_r": "upper_r", "forearm_l": "fore_l", "forearm_r": "fore_r",
	"thigh_l": "thigh_l", "thigh_r": "thigh_r", "shin_l": "shin_l", "shin_r": "shin_r"}
const STUMP_ON := {"head": "chest", "upper_arm_l": "collar_l", "upper_arm_r": "collar_r", "forearm_l": "upper_l", "forearm_r": "upper_r",
	"thigh_l": "hips", "thigh_r": "hips", "shin_l": "thigh_l", "shin_r": "thigh_r"}
const NOTHING := Basis(Vector3(0.0001, 0, 0), Vector3(0, 0.0001, 0), Vector3(0, 0, 0.0001))    # (a bone drawn at this size is not seen)
var gone := {}                    # bones cut off -> true: drawn as nothing from then on
var soft := false                 # a skin whose points follow more than one bone (core/painted_rig.gd)
var stumps := {}                  # part -> the node on the stump it left (the raw end)
var blood := "#8a0a0a"
static var blocks_again := false  # made fault (tools/limb_match.gd, --limbmatch-break=blocks): what was drawn before 2026-12-23
var limp_rest := {}
var limp_boxes := {}
const LIMP_BONES := {
	"head": ["head", "neck"],
	"upper_arm_l": ["upper_l"], "upper_arm_r": ["upper_r"],
	"forearm_l": ["fore_l", "hand_l"], "forearm_r": ["fore_r", "hand_r"],
	"thigh_l": ["thigh_l"], "thigh_r": ["thigh_r"],
	"shin_l": ["shin_l", "shoe_l"], "shin_r": ["shin_r", "shoe_r"]
}

## What core/human_geometry.gd is asked for (the arguments of load_design) for this figure's shape: by its own number,
## the outfit, the build and, for a woman, the bust and seat.
static func shape_of(f, config: Dictionary, street: bool) -> Array:
	var style: int = f.street_style(f.pick, int(config.count)) if street else 0
	var fit: Array = config.get("shoulder_fit", {}).get("%02d" % style, [])
	var builds: Array = config.get("builds", {}).get("%02d" % style, [])
	var build := Geometry.AUTHORED
	if street and not builds.is_empty():
		var pair = builds[f.number_for(f.pick, "street build") % builds.size()]
		if pair is Array and pair.size() == 2:
			build = Vector2(clampf(float(pair[0]), 0, 1), clampf(float(pair[1]), 0, 1))
	var form := float(config.get("forms", {}).get("%02d" % style, 0.0)) if street else 0.0
	# Each person's own bust and seat, one step of each from human_rig.curves.
	var curves := Vector3.ONE
	if form > 0.0:
		var steps: Dictionary = config.get("curves", {})
		var bust: Array = steps.get("bust", [1.0])
		var seat: Array = steps.get("seat", [1.0])
		if not bust.is_empty() and not seat.is_empty():
			curves = Vector3(float(bust[f.number_for(f.pick, "bust") % bust.size()]), float(seat[f.number_for(f.pick, "seat") % seat.size()]), 1.0)
		# A share of the women are a vixen: fuller still, and more cinched at the waist.
		var vixen: Dictionary = steps.get("vixen", {})
		# Not for the designs listed under "not" (the older people).
		if not ("%02d" % style) in vixen.get("not", []) and f.number_for(f.pick, "vixen") % 1000 < int(float(vixen.get("share", 0.0)) * 1000.0):
			# And a share of those, stronger still (human_rig.curves.vixen.strong).
			var strong: Dictionary = vixen.get("strong", {})
			if f.number_for(f.pick, "strong vixen") % 1000 < int(float(strong.get("share", 0.0)) * 1000.0):
				vixen = strong
			curves = Vector3(float(vixen.get("bust", 1.0)), float(vixen.get("seat", 1.0)), float(vixen.get("cinch", 1.0)))
	# A share of the jocks are built stronger still (human_rig.jock).
	var power := 1.0
	var jock: Dictionary = config.get("jock", {})
	if Geometry.athlete(build) > 0.0 and f.number_for(f.pick, "strong jock") % 1000 < int(float(jock.get("strong_share", 0.0)) * 1000.0):
		power = float(jock.get("strong", 1.0))
	return [f.mod_dir.path_join(config.folder), style, f.look, false, fit, build, form, curves, power]

## Has this figure's shape still to be worked out? It is begun on another thread if so (core/bodies.gd).
static func to_come(f, config: Dictionary, street: bool) -> bool:
	return Geometry.ask.callv(shape_of(f, config, street))

func install(f, config: Dictionary, street: bool, fixed: Dictionary) -> bool:
	wardrobe = not street
	Geometry.Bodies.keep = int(config.get("keep_shapes", Geometry.Bodies.keep))
	var want := shape_of(f, config, street)
	style = want[1]
	blood = str(f.def.get("blood", "#8a0a0a"))
	design = Geometry.load_design.callv(want)
	if design.is_empty():
		surface.free()
		return false
	name = "HumanRig"
	cutoff = float(config.distance)
	leg = float(design.leg)
	lean = deg_to_rad(design.lean)
	step_length = float(config.step) * leg
	var settings := Kinds.sit_conf()
	seat_drop = float(settings.get("drop", 0.82))
	seat_time = maxf(0.12, float(settings.get("time", 0.35)))
	scale = f.size
	clock = (f.pick % 101) * 0.237
	build_skin(Geometry.material(f.roles, wardrobe, fixed))
	for node in f._model.find_children("*", "MeshInstance3D", true, false):
		if is_instance_valid(f.held) and (node == f.held or f.held.is_ancestor_of(node)):
			continue                       # (this body came after the gun in its hand, which stays in sight)
		original[node] = node.layers
		_set_layers(node, 0)
	fit_limp(f)
	f.process_priority = 1 # Read the part transforms after Limp has stepped this frame.
	walk(0.0, 0.0, false)
	apply_pose(frames)
	return true

func build_skin(material: ShaderMaterial) -> void:
	var bind := Skin.new()
	for key in Geometry.BONES:
		add_bone(key)
		bind.add_bind(get_bone_count() - 1, Transform3D.IDENTITY)
		frames.append(Transform3D.IDENTITY)
	surface.name = "Skin"
	surface.mesh = design.near
	surface.material_override = material
	surface.skin = bind
	surface.skeleton = NodePath("..")
	surface.custom_aabb = AABB(Vector3(-1.1, -0.8, -1.1), Vector3(2.2, 3.4, 2.2))
	add_child(surface)

# Vehicle models put the origin at the waist. Keep their own wheel and
# steering targets, and leave the lower half out as in the cabin models.
func cabin(model: Node3D, roles: Dictionary, choices: Dictionary) -> bool:
	design = Geometry.load_design(Mods.dir_of("base").path_join("models/people"), 0, choices, true)
	if design.is_empty():
		surface.free()
		return false
	name = "CabinRig"
	for part in model.find_children("*", "MeshInstance3D", true, false):
		if part.name != "wheel":
			_set_layers(part, 0)
	build_skin(Geometry.material(roles, true))
	model.add_child(self)
	position.y = -0.315
	steer(model.get_node_or_null("wheel"))
	return true

func steer(wheel: Node3D) -> void:
	var chest := turn(0, 0.105)
	spine(Vector3.ZERO, Basis.IDENTITY, chest, chest, Basis.IDENTITY, 0)
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var wrist := Vector3(s * 0.12, 0.105, 0.282)
		if wheel:
			var hand: Node3D = wheel.get_node_or_null("hand" + SIDES[i])
			if hand:
				wrist = wheel.transform * hand.position - position - Vector3(0, 0, 0.071)
		arm(i, wrist, turn(0, -PI * 0.5), Vector3(s * 0.45, -0.88, -0.6))
	apply_pose(frames)

func _ready() -> void:
	var node := get_parent()
	while node != null and not node is CollisionObject3D:
		node = node.get_parent()
	floor_body = node as CollisionObject3D

func glow(on: bool, color: Color, power: float) -> void:
	if wardrobe:
		var mat := surface.material_override as ShaderMaterial
		mat.set_shader_parameter("light_color", color)
		mat.set_shader_parameter("light_amount", power if on else 0.0)

# Godot 4.7.2 can keep a stale light pair when a live mesh changes layers
# (godotengine/godot#121989). Unpair it under its old mask first. Only
# withdraw this mesh from the renderer, leaving its children and the scene
# tree's visibility flags alone. All three commands precede the next draw.
static func _set_layers(node: MeshInstance3D, mask: int) -> void:
	if node.layers == mask:
		return
	var live := node.is_visible_in_tree()
	if live:
		RenderingServer.instance_set_visible(node.get_instance(), false)
	node.layers = mask
	if live:
		RenderingServer.instance_set_visible(node.get_instance(), true)


func show_original(show_body: bool) -> void:
	if pose_only == show_body:
		return
	pose_only = show_body
	surface.visible = not show_body
	for node in original:
		if is_instance_valid(node):
			_set_layers(node, original[node] if show_body else 0)
	if show_body:
		surface.set_instance_shader_parameter("seat_plane", -5.0)
		sitting = 0.0
		last_phase = -1

func apply_pose(values: Array) -> void:
	for i in values.size():
		set_bone_pose(i, values[i] if not gone.has(i) else gone_pose(i, values))

## Where a bone that is cut off is put: drawn as nothing at its joint. (A smooth skin does otherwise: core/painted_rig.gd.)
func gone_pose(i: int, values: Array) -> Transform3D:
	return Transform3D(NOTHING, values[i].origin)

# The existing nine local bodies still solve contacts. Fit their joints to
# this skin, with hands and shoes included in the lower limb collision boxes.
func fit_limp(f) -> void:
	var root := Vector3(0, 0.9 + 0.83 * (leg - 1.0), 0)
	spine(root, Basis.IDENTITY, Basis.IDENTITY, Basis.IDENTITY, Basis.IDENTITY, 0)
	limp_rest.hips = root + Vector3.UP * 0.07
	var torso: Vector3 = limp_rest.hips + f._rest_at.torso
	limp_rest.head = pos("head") - torso
	for i in 2:
		var side: String = SIDES[i]
		var s := 1.0 if i == 0 else -1.0
		limp_rest["upper_arm" + side] = pos("upper" + side) - torso
		limp_rest["forearm" + side] = Vector3.DOWN * 0.31
		limp_rest["thigh" + side] = Vector3(s * 0.09 * design.hips, -0.07, 0)
		limp_rest["shin" + side] = Vector3.DOWN * 0.42 * leg
		var bounds: Dictionary = design.bounds
		limp_boxes["upper_arm" + side] = bounds["upper" + side]
		limp_boxes["thigh" + side] = bounds["thigh" + side]
		var hand: AABB = bounds["hand" + side]
		hand.position.y -= 0.26
		limp_boxes["forearm" + side] = bounds["fore" + side].merge(hand)
		var shoe: AABB = bounds["shoe" + side]
		shoe.position.y -= 0.41 * leg
		limp_boxes["shin" + side] = bounds["shin" + side].merge(shoe)

## The bones of these parts still on the body.
func _bones_of(names: Array) -> Array:
	var out: Array = []
	for i in BONE_COUNT:
		if not gone.has(i) and names.has(PART_OF[Geometry.BONES[i]]):
			out.append(i)
	return out

## Where a part's joint is drawn now, in the world.
func joint_of(part_name: String) -> Transform3D:
	return global_transform * get_bone_pose(Geometry.BONES.find(JOINT_OF[part_name]))

## A part is cut off: `names` are it and what hangs from it. Its bones are drawn as nothing from now
## on, and the raw end is left on the stump. With `keep`, returns what came off: that much of the same
## skin (human_geometry.gd, limb_meshes), in the same clothes, in the pose it was cut in (else null).
## The old model's own mesh, `part`, stays hidden in the piece (a hole, a gun in the hand hang from it).
func cut(part_name: String, names: Array, part: Node3D, keep: bool) -> Skeleton3D:
	put_back()
	for node in original.keys():
		if is_instance_valid(node) and (node == part or part.is_ancestor_of(node)):
			_set_layers(node, original[node] if blocks_again else 0)
			original.erase(node)
	var bones := _bones_of(names)
	var out: Skeleton3D = null
	if blocks_again:
		for i in bones:
			gone[i] = true
		return null
	if keep and not bones.is_empty():
		out = Skeleton3D.new()
		out.name = "Limb"
		var at: Vector3 = get_bone_pose(bones[0]).origin
		var box := AABB(at, Vector3.ZERO)
		for i in BONE_COUNT:
			out.add_bone(Geometry.BONES[i])
			var xf := get_bone_pose(i)
			if bones.has(i):
				box = box.merge(xf * (design.bounds[Geometry.BONES[i]] as AABB))
			elif not soft:
				xf = Transform3D(NOTHING, at)
			out.set_bone_pose(i, xf)
		out.set_meta("box", box)
		var meshes: Dictionary = Geometry.limb_meshes(design)
		for key in names:
			if meshes.has(key) and bones.has(Geometry.BONES.find(JOINT_OF.get(key, ""))):
				var skin := MeshInstance3D.new()
				skin.name = "Skin_" + key
				skin.mesh = meshes[key]
				skin.material_override = surface.material_override
				skin.skin = surface.skin
				skin.skeleton = NodePath("..")
				skin.custom_aabb = box.grow(0.03)
				out.add_child(skin)
	for key in stumps.keys():             # (an arm cut at the shoulder takes the raw end at its elbow with it)
		if names.has(PART_OF[STUMP_ON[key]]):
			if out != null:
				stumps[key].reparent(out, false)
			else:
				stumps[key].queue_free()
			stumps.erase(key)
	for i in bones:
		gone[i] = true
		set_bone_pose(i, Transform3D(NOTHING, get_bone_pose(i).origin))
	last_phase = -1
	if STUMP_ON.has(part_name) and not gone.has(Geometry.BONES.find(STUMP_ON[part_name])):
		stumps[part_name] = _raw_end(self, part_name, STUMP_ON[part_name], stump_end(part_name))
	if out != null and STUMP_ON.has(part_name):
		_raw_end(out, part_name + "_end", JOINT_OF[part_name], _piece_end(part_name))
	return out

const RAW := 0.72                 # how much of a limb's width its raw end is (the skin closes in at a joint)
const RAW_DEEP := 0.03
static var _raw_mesh: CylinderMesh

## The raw end on what is left: [its middle, its size], in the space of the bone it is on.
func stump_end(part_name: String) -> Array:
	var on: AABB = design.bounds[STUMP_ON[part_name]]
	var off: AABB = design.bounds[JOINT_OF[part_name]]
	var across := Vector3(minf(on.size.x, off.size.x), 0, minf(on.size.z, off.size.z)) * RAW
	if part_name.begins_with("upper_arm"):           # (the end of the shoulder, facing out)
		var out := on.end.x if part_name.ends_with("_l") else on.position.x
		return [Vector3(out, on.get_center().y, on.get_center().z), Vector3(RAW_DEEP, on.size.y * RAW, on.size.z * RAW)]
	if part_name == "head":                          # (the hole the neck stood in)
		return [Vector3(0, on.end.y - 0.01, off.get_center().z), Vector3(off.size.x * RAW, RAW_DEEP, off.size.z * RAW)]
	if part_name.begins_with("thigh"):
		var s := 1.0 if part_name.ends_with("_l") else -1.0
		return [Vector3(0.09 * s * design.hips, on.position.y, 0), Vector3(across.x, RAW_DEEP, across.z)]
	return [Vector3(0, on.position.y, 0), Vector3(across.x, RAW_DEEP, across.z)]

## The raw end on what came off, in the space of its joint's bone.
func _piece_end(part_name: String) -> Array:
	var box: AABB = design.bounds[JOINT_OF[part_name]]
	var y := box.position.y if part_name == "head" else box.end.y
	return [Vector3(box.get_center().x, y, box.get_center().z), Vector3(box.size.x * RAW, RAW_DEEP, box.size.z * RAW)]

func _raw_end(on: Skeleton3D, part_name: String, bone: String, end: Array) -> BoneAttachment3D:
	var hold := BoneAttachment3D.new()
	hold.name = "Stump_" + part_name       # (two of one name would be renamed by the engine, and not be found)
	on.add_child(hold)
	hold.bone_name = bone
	if blood == "":
		return hold
	if _raw_mesh == null:
		_raw_mesh = CylinderMesh.new()
		_raw_mesh.top_radius = 0.5
		_raw_mesh.bottom_radius = 0.5
		_raw_mesh.height = 1.0
		_raw_mesh.radial_segments = 8
		_raw_mesh.rings = 0
	var mi := MeshInstance3D.new()
	mi.name = "Raw"
	mi.mesh = _raw_mesh
	mi.material_override = Look.mat(blood)
	var size: Vector3 = end[1]
	if _on_its_side(size):                           # lying on its side: the disc's own up is along X
		mi.transform = Transform3D(Basis(Vector3(0, size.y, 0), Vector3(-size.x, 0, 0), Vector3(0, 0, size.z)), end[0])
	else:
		mi.transform = Transform3D(Basis.from_scale(size), end[0])
	hold.add_child(mi)
	return hold

static func _on_its_side(size: Vector3) -> bool:
	return size.x < size.y

# Carry the last visible stride into the solver, including a cached far pose.
func begin_fall() -> void:
	was_down = false
	rise_from.clear()
	fall_from.clear()
	entering = 0.1
	for i in get_bone_count():
		fall_from.append(get_bone_pose(i).basis.orthonormalized())

func loose_basis(f, key: String) -> Basis:
	if not f.parts.has(key):
		return Basis.IDENTITY
	var b := part_transform(f, key).basis.orthonormalized()
	if entering > 0.0 and LIMP_BONES.has(key):
		var previous := fall_from[find_bone(LIMP_BONES[key][0])]
		return b.slerp(previous, smoothstep(0, 0.1, entering))
	return b

# Physics supplies rotation. Rebuild the chains at their actual lengths so
# temporary gaps at a solver joint never pull a wrist or knee off the skin.
func ragdoll(f) -> void:
	var hip := part_transform(f, "hips")
	var torso := loose_basis(f, "torso")
	var root := hip * (Vector3.DOWN * 0.07)
	spine(root, hip.basis.orthonormalized(), torso, torso, loose_basis(f, "head"), 0)
	for side in SIDES:
		var upper := loose_basis(f, "upper_arm" + side)
		var fore := loose_basis(f, "forearm" + side)
		var shoulder := pos("upper" + side)
		var elbow := shoulder + upper * Vector3.DOWN * 0.31
		put("upper" + side, shoulder, upper)
		put("fore" + side, elbow, fore)
		put("hand" + side, elbow + fore * Vector3.DOWN * 0.26, fore)
		var thigh := loose_basis(f, "thigh" + side)
		var shin := loose_basis(f, "shin" + side)
		var socket: Vector3 = hip * limp_rest["thigh" + side]
		var knee := socket + thigh * Vector3.DOWN * 0.42 * leg
		put("thigh" + side, socket, thigh)
		put("shin" + side, knee, shin)
		put("shoe" + side, knee + shin * Vector3.DOWN * 0.41 * leg, shin)

# The network body rights itself in a single step. Keep the last pose in
# world space while the feet tuck in and the weight comes up over the knees.
func start_rise() -> void:
	was_down = false
	if last_down.origin.distance_squared_to(global_position) > 4.0:
		return # A respawn or a teleport should take effect immediately.
	rise_time = 0.0
	rise_from.clear()
	for xf in frames:
		rise_from.append(last_down * xf)

func rising(delta: float) -> void:
	rise_time += delta
	if rise_time >= 0.64 or last_down.origin.distance_squared_to(global_position) > 6.25:
		rise_from.clear()
		return
	var local := global_transform.affine_inverse()
	var t := rise_time / 0.64
	var tuck := smoothstep(0, 0.57, t)
	var lift := smoothstep(0.39, 1.0, t)
	var push := tuck * (1.0 - lift)
	var root := (local * rise_from[0].origin).lerp(pos("hips"), smoothstep(0.0, 1.0, t))
	root.y -= 0.114 * push
	var trunk := []
	for i in [0, 1, 2, 4]:
		var b: Basis = (local.basis * rise_from[i].basis).orthonormalized()
		trunk.append(b.slerp(frames[i].basis, tuck))
	var hip: Basis = trunk[0]
	spine(root, hip, trunk[1] * turn(0, push * 0.55), trunk[2] * turn(0, push * 0.77), trunk[3] * turn(0, push * 0.31), 0)
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var side: String = SIDES[i]
		var foot := find_bone("shoe" + side)
		var start: Transform3D = local * rise_from[foot]
		var planted := Vector3(s * 0.16, 0.08, 0.11 * s)
		var ankle := start.origin.lerp(planted.lerp(frames[foot].origin, lift), tuck)
		var thigh := root + hip * Vector3(0.09 * s * design.hips, 0, 0)
		ankle = thigh + (ankle - thigh).limit_length(0.829 * leg)
		put("shoe" + side, ankle, start.basis.orthonormalized().slerp(frames[foot].basis, tuck))
		var palm := find_bone("hand" + side)
		start = local * rise_from[palm]
		var brace := Vector3(0.31 * s, 0.13, 0.42)
		var target := start.origin.lerp(brace.lerp(frames[palm].origin, lift), tuck)
		arm(i, target, start.basis.orthonormalized().slerp(frames[palm].basis, tuck), Vector3(0.66 * s, -0.32, -1))
	legs(root, hip)

# The hand comes up with the risen body, while the arm a held thing hangs on
# already stands: until they are up, the thing goes where the hand is.
func get_up(f, delta: float) -> void:
	var held: Node3D = f.held if is_instance_valid(f.held) and f.held.is_inside_tree() else null
	var at := in_right_hand(held) if held != null else Transform3D.IDENTITY
	rising(delta)
	if held == null or rise_from.is_empty() or stays_on_arm:
		return
	if _lay_in_hand is Transform3D and is_instance_valid(_lay) and _lay == held:
		at = _lay_in_hand.interpolate_with(at, smoothstep(0, 0.57, rise_time / 0.64))
	_carried = held
	_carried_home = held.transform
	held.global_transform = global_transform * frames[Geometry.AT.hand_r] * at

func in_right_hand(held: Node3D) -> Transform3D:
	return (global_transform * frames[Geometry.AT.hand_r]).affine_inverse() * held.global_transform

# Back to its own place on the arm: before each frame, and before that arm comes off.
func put_back() -> void:
	if is_instance_valid(_carried) and _carried.get_parent() != null:
		_carried.transform = _carried_home
	_carried = null

func draw(f, delta: float) -> void:
	put_back()
	if lifting:
		position = Vector3.ZERO
		rotation = Vector3.ZERO
		lifting = false
	# A missing trunk cannot support a skin, and a trunk laid open is still shown on the old one.
	# Who has lost a limb or the head keeps the skin, on their feet too.
	var pieces: bool = f.pulped or not f.parts.has("hips") or not f.parts.has("torso")
	if not f.limp:
		pieces = pieces or not f.opened.is_empty() or not f.broken.is_empty() or (blocks_again and not f.lost.is_empty())
	show_original(pieces)
	if pieces or not f.lost.is_empty() or f.pose == "sit":
		was_down = false
		rise_from.clear()
	elif was_down and global_basis.y.normalized().y > 0.78:
		# A tumbling NPC can briefly pass through vertical. Only stand
		# when the actor locks its upright axes again or the solver lets go.
		var npc := floor_body as RigidBody3D
		if not f.limp or npc == null or (npc.axis_lock_angular_x and npc.axis_lock_angular_z):
			start_rise()
		else:
			was_down = false
	if pieces or f.limp:
		moves.drop()
		f.animate(delta)
		if not pieces:
			if distant:
				surface.mesh = near_mesh()
				distant = false
			if sitting > 0.0:
				surface.set_instance_shader_parameter("seat_plane", -5.0)
				sitting = 0.0
			last_phase = -1
			entering = maxf(0.0, entering - delta)
			ragdoll(f)
			if global_basis.y.normalized().y < 0.62 and f.lost.is_empty():
				last_down = global_transform
				_lay_in_hand = in_right_hand(f.held) if is_instance_valid(f.held) and f.held.is_inside_tree() else null
				_lay = f.held if _lay_in_hand != null else null
				was_down = true
				rise_from.clear()
			elif not rise_from.is_empty():
				get_up(f, delta)
			apply_pose(frames)
		return
	was_down = false
	clock += delta
	var camera := get_viewport().get_camera_3d()
	var gap: float = f.global_position.distance_squared_to(camera.global_position) if camera else 0.0
	var seated: bool = f.pose == "sit"
	var acting: bool = (f.pose != "" and not seated and f.pose != "talk") or f.under != "" or f._flinch_t >= 0.0 or is_instance_valid(f.held)
	# A pose somebody has a recorded move for is drawn standing or walking, with the move laid over it.
	moves.seen_from(gap)
	var recorded: bool = acting and sitting == 0.0 and moves.wanted(f) != ""
	var legacy: bool = acting or seated or not f._pose_now.is_empty()
	if legacy:
		f.animate(delta)
	else:
		f.stride(delta)
		if f.motion != null:
			f.motion.clear(false)
	distance += f.step_metres / scale.y
	strides += floori(distance / (2.0 * step_length))
	distance = fposmod(distance, 2.0 * step_length)
	push = lerpf(push, clampf((f.speed - was_speed) / maxf(delta, 0.001), -3.0, 3.0), 1.0 - exp(-5.0 * delta))
	was_speed = f.speed
	var moving := smoothstep(0.05, float(gait_row.get("full_step", 1.0)), f.speed)
	pace = f.speed
	var boundary := cutoff - 0.45 if distant else cutoff
	var simple: bool = gap > boundary * boundary and rise_from.is_empty() and moving > 0.99 and not acting and f.pose == "" and sitting == 0.0 and not is_instance_valid(f.held)
	if not legacy and f.motion != null:
		if simple:
			f.motion._hide_phone()
		else:
			f.motion.draw(f, delta, false)
	if simple != distant:
		distant = simple
		surface.mesh = design.far if simple else near_mesh()
		last_phase = -1
	if simple:
		moves.drop()
		# One table of transforms per design, independent of how many wear it. Who runs has the second half of it.
		var runs: bool = moves.gait(f.speed) < 0.5
		var phase := posmod(roundi(distance * PHASES / (step_length * 2.0)), PHASES) + (PHASES if runs else 0)
		if last_phase != phase:
			if not design.has("phases"):
				design.phases = {}
			if not design.phases.has(phase):
				pace = 99.0 if runs else 0.0      # (which walk: past the recorded one's fastest, or well inside it)
				walk(float(phase) / PHASES, 1.0, false, false)
				design.phases[phase] = frames.duplicate()
			apply_pose(design.phases[phase])
			last_phase = phase
		return
	if (acting and not recorded) or global_basis.y.normalized().y < 0.75:
		moves.drop()
		if sitting > 0:
			surface.set_instance_shader_parameter("seat_plane", -5.0)
		sitting = 0.0
		copy_action(f)
	else:
		if seated or sitting > 0.0:
			seat_motion(seated, delta, f.carrier(), f.get_parent() != null and f.get_parent().is_in_group("npcs"))
		else:
			stood += delta
			walk(distance / (2.0 * step_length), moving, gap < 900.0)
		var answering: bool = f.motion != null and Time.get_ticks_msec() - f.motion.reply_at < 3600
		if f.motion != null and f.motion.applied:
			# Keep the established attention, conversation and phone motions.
			if f.parts.has("head"):
				frames[4].basis = frames[4].basis * f.parts.head.basis
			if f.motion.checking > 0.001:
				copy_arms(f, true)
			elif (f.pose == "talk" and moves.weight < 1.0) or answering:
				copy_arms(f)
		if sitting > 0.0 or seated:
			var wanted_hands: bool = answering or (f.motion != null and f.motion.checking > 0.001)
			moves.sit(self, f, delta, seated and sitting >= 1.0, wanted_hands, is_instance_valid(train) and seated, f.parts.head.basis.orthonormalized() if f.motion != null and f.motion.applied and f.parts.has("head") else Basis.IDENTITY)
		else:
			if moves._seated:
				moves.drop()
			moves.level = absf(pos("shoe_l").y - pos("shoe_r").y) < 0.03
			moves.follow(f, delta, (answering and f.pose != "phone") or (f.motion != null and f.motion.checking > 0.001))
			moves.lay(self, moving, f.parts.head.basis.orthonormalized() if f.motion != null and f.motion.applied and f.pose != "phone" and f.parts.has("head") else Basis.IDENTITY,
				Moves.city_clock(f) if moves.weight > 0.0 else NAN)
	if not rise_from.is_empty():
		get_up(f, delta)
	apply_pose(frames)

## The skin drawn near by. (A painted person's hands close on what they hold: core/painted_rig.gd.)
func near_mesh() -> Mesh:
	return design.near

## Close the hands: the name of a hold for the left and for the right, "" for a hand hanging open. Only a painted person has any.
func closed(_left: String, _right: String) -> void:
	pass

## What the figure holds has changed (core/figure.gd, hold()).
func holding(_f) -> void:
	pass

## The face: smile, mouth open, brows up, eyes narrowed. Only a painted person's moves (core/painted_rig.gd).
func feel(_how: Vector4) -> void:
	pass

func pos(key: String) -> Vector3:
	return frames[Geometry.AT[key]].origin

func put(key: String, p: Vector3, b: Basis) -> void:
	frames[Geometry.AT[key]] = Transform3D(b, p)

func turn(y: float, pitch := 0.0, roll := 0.0) -> Basis:
	return Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, roll)

func down(v: Vector3) -> Basis:
	return Basis(Quaternion(Vector3.DOWN, v.normalized()))

func bend(a: Vector3, b: Vector3, first: float, second: float, pole: Vector3) -> Vector3:
	var length := maxf(0.0001, a.distance_to(b))
	var along := (length * length + first * first - second * second) / (2.0 * length)
	var height := sqrt(maxf(0.0, first * first - along * along))
	var axis := (b - a) / length
	return a + axis * along + pole.slide(axis).normalized() * height

func ground(at: Vector3, sitting_now: bool) -> float:
	var p := to_global(Vector3(at.x, 0.0, at.z))
	var up := seat_drop + 0.12 if sitting_now else (0.29 if lifting else 0.53)
	var query := PhysicsRayQueryParameters3D.create(p + Vector3.UP * up, p - Vector3.UP * 0.48)
	query.collision_mask = 1
	if is_instance_valid(floor_body):
		query.exclude = [floor_body.get_rid()]
		if floor_body.collision_mask:
			query.collision_mask = floor_body.collision_mask
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty() and not hit.collider is RigidBody3D and not hit.collider is CharacterBody3D:
		var h := to_local(hit.position).y
		if absf(h) < (0.68 if sitting_now else 0.35):
			return h
	return (seat_drop - 0.45) / scale.y if sitting_now else 0.0

func legs(root: Vector3, hip: Basis, seated := false) -> void:
	for i in 2:
		var side: String = SIDES[i]
		var s := 1.0 if i == 0 else -1.0
		var thigh := root + hip * Vector3(0.09 * s * design.hips, 0, 0)
		var ankle := pos("shoe" + side)
		var knee := bend(thigh, ankle, 0.42 * leg, 0.41 * leg, Vector3(s * (0.24 if seated else 0.16), 0, 1))
		put("thigh" + side, thigh, down(knee - thigh))
		put("shin" + side, knee, down(ankle - knee))

func spine(root: Vector3, hip: Basis, waist: Basis, chest: Basis, head: Basis, breath: float) -> void:
	var belt := root + waist * Vector3(0, 0.1, 0)
	var ribs := belt + waist * Vector3(0, 0.18 + 0.0024 * breath, 0)
	var neck := ribs + chest * Vector3(0, 0.27, 0)
	var n := chest.slerp(head, 0.5)
	put("hips", root, hip)
	put("waist", belt, waist)
	put("chest", ribs, chest)
	put("neck", neck, n)
	put("head", neck + n * Geometry.HEAD_OFFSET, head)
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var at := ribs + chest * Vector3(s * 0.068 * design.span, 0.26, 0.005)
		var b := chest * turn(0, 0, -design.slope * s)
		put("collar" + SIDES[i], at, b)
		put("upper" + SIDES[i], at + b * Vector3(s * 0.122 * design.span, -0.0036, 0.0062), b)

func arm(i: int, target: Vector3, palm: Basis, pole: Vector3) -> void:
	var side: String = SIDES[i]
	var shoulder := pos("upper" + side)
	var wrist := shoulder + (target - shoulder).limit_length(0.5686)
	var elbow := bend(shoulder, wrist, 0.31, 0.26, pole)
	put("upper" + side, shoulder, down(elbow - shoulder))
	put("fore" + side, elbow, down(wrist - elbow))
	put("hand" + side, wrist, palm)

func walk(phase: float, moving: float, terrain: bool, individual := true) -> void:
	var t := clock if individual else 0.31 * sin(phase * TAU)
	var cycle := 2.0 * phase + 0.5
	var k := floori(cycle)
	var u := cycle - k
	var gait := sin(cycle * PI) * moving
	var twist := cos(cycle * PI) * moving
	var breathe := sin(t * (1.35 + 0.074 * (style % 8)) + style * 0.61)
	var even: bool = gait_row.is_empty() or not individual
	var standing: Dictionary = gait_row.get("stand", {})
	var shift := sin(t * 1.22 + style * 1.73) if even else Gait.weight(standing, own, t + own % 97)
	var astray := 0.0 if even else float(gait_row.walk.get("uneven", 0.0)) * moving
	var steps := strides * 2
	var lateral := lerpf(shift * (0.043 if even else float(standing.get("shift", 0.05))), -0.0247 * gait, moving)
	var hip := turn(0.15 * twist + 0.034 * shift * (1.0 - moving), 0.014, (0.8 if even else lerpf(float(standing.get("tilt", 1.6)), 0.8, moving)) * lateral + 0.052 * gait)
	var level := 0.0
	var by: float = moves.gait(pace) * moving
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var swing := k % 2 == i
		var travel := (-1.0 + 2.0 * smoothstep(0, 1, u)) if swing else 0.0
		var gap := (k + travel - 2.0 * phase) * step_length
		var lift := sin(PI * u) if swing else 0.0
		var pitch := lift * (0.28 * sin(TAU * u) + 0.14) * moving
		var shoe := turn(s * lerpf(0.194, 0.074, moving), pitch)
		var height := lift * lift * (0.0983 - 0.0243 * u) * moving
		height += maxf(0, maxf(0.1934 * sin(pitch), -0.0824 * sin(pitch)) + 0.08 * cos(pitch) - 0.08)
		var ankle := Vector3(s * lerpf(0.145, 0.0983, moving) * design.hips, 0.08 + height, lerpf(0.034 * s, gap, moving))
		if astray > 0.0:
			var n := steps + k
			ankle.x += astray * (lerpf(Gait.landing(own, n - 1), Gait.landing(own, n + 1), smoothstep(0, 1, u)) if swing else Gait.landing(own, n))
		if by > 0.0:
			var stepped: Transform3D = moves.step(self, SIDES[i], phase, ankle, shoe, by)
			ankle = stepped.origin
			shoe = stepped.basis
		var h := ground(ankle + shoe * Vector3(0, -0.08, 0.05), false) if terrain else 0.0
		ankle.y += h
		level += 0.5 * h
		put("shoe" + SIDES[i], ankle, shoe)
	var y := 0.8978 + 0.83 * (leg - 1.0) + 0.0022 * breathe * (1.0 - moving) - moving * 0.0543 + 0.0465 * gait * gait + level
	if by > 0.0:
		var hips: Vector3 = moves.carry(self, phase, Vector3(lateral, y, 0), level, by)
		lateral = hips.x
		y = hips.y
		by *= moves.share(individual)
		hip = moves.trunk("hips", phase, hip, by)
	if astray > 0.0:                   # the body goes over the foot it lands on, wherever that is
		var over := lerpf(Gait.landing(own, steps + k), Gait.landing(own, steps + k + 1), smoothstep(0.0, 1.0, u))
		lateral += 0.6 * astray * over
	if not even and by > 0.0:
		# The leg somebody stands on is nearly straight as they go over it: the hips ride as high as the recorded steps let them.
		y = lerpf(y, moves.ride(phase, step_length / leg, float(gait_row.walk.get("knee", 0.99))) * leg + level, float(gait_row.walk.get("tall", 0.0)) * smoothstep(0.0, 1.0, moving))
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var v := Vector3(lateral, 0, 0) + hip * Vector3(0.09 * s * design.hips, 0, 0) - pos("shoe" + SIDES[i])
		y = minf(y, -v.y + sqrt(maxf(0, 0.8285 * 0.8285 * leg * leg - v.x * v.x - v.z * v.z)))
	var root := Vector3(lateral, y, 0)
	var waist := turn(0.018 * shift * (1.0 - moving), 0.035 + 0.5 * lean + 0.032 * moving, -0.5 * lateral)
	var chest := turn(-0.123 * twist + 0.053 * shift * (1.0 - moving), 0.056 + lean + 0.013 * breathe + 0.038 * moving, -0.8 * lateral - 0.049 * gait)
	var head := turn(0.053 * sin(0.77 * t + style), 0.071 + 0.026 * moving + 0.028 * breathe, 0.02 * shift - 0.011 * gait)
	if by > 0.0:
		waist = moves.trunk("waist", phase, waist, by)
		chest = moves.trunk("chest", phase, chest, by)
		head = moves.trunk("head", phase, head, by)
	if not even:
		# Each step is a fall that is caught; setting off they lean into it, and stopping they lean back against it.
		var fall := (float(gait_row.walk.get("fall", 0.0)) * sin(cycle * TAU - 0.7) + float(gait_row.walk.get("lean", 0.0)) * push) * minf(1.0, moving + 0.3)
		waist = waist * turn(0, 0.5 * (fall + float(carried.get("chest", 0.0))))
		chest = chest * turn(0, fall + float(carried.get("chest", 0.0)))
		head = head * turn(0, float(carried.get("head", 0.0)) - 0.4 * fall)
	spine(root, hip, waist, chest, head, breathe)
	legs(root, hip)
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var swing := (0.29 + 0.024 * (style % 4)) * s * twist + 0.019 * sin(t * 1.95 + s)
		var spread: float = 0.0617 + design.clearance + 0.0041 * breathe + maxf(0, design.hips - design.span) * 0.17
		var hand := pos("upper" + SIDES[i]) + Vector3(s * spread, -0.5549 * cos(swing), 0.02 + 0.5215 * sin(swing))
		arm(i, hand, turn(s * 0.18, -0.81 * swing - 0.078, -s * 0.139), Vector3(s * 0.55, -0.42, -1))
	if by > 0.0:
		var wide := [1.0, 1.0]
		if not even:
			# One arm swings more than the other, and no two swings are quite alike.
			var range_of: Array = gait_row.walk.get("arms", [1.0, 1.0])
			var more := 0 if Gait.luck(own, 0, 9) > -0.5 else 1
			for i in 2:
				var at := strides * 2 + i
				var ripe := fposmod(phase + 0.5 * i, 1.0)
				var of := lerpf(Gait.luck(own, at + 2 * floori(phase + 0.5 * i), 10), Gait.luck(own, at + 2 * floori(phase + 0.5 * i) + 2, 10), smoothstep(0.0, 1.0, ripe))
				wide[i] = (float(range_of[1]) if i == more else float(range_of[0])) * (1.0 + float(gait_row.walk.get("vary", 0.0)) * of) * float(carried.get("arms", 1.0))
		moves.swing(self, phase, by, wide)
		if not even and carried.has("elbow"):         # (fists half up)
			for i in 2:
				var at: int = Moves.ARM[i]
				var fore := frames[at + 1].basis * turn(0, -float(carried.elbow))
				frames[at + 1].basis = fore
				frames[at + 2] = Transform3D(fore * turn(0, -0.15), frames[at + 1].origin - fore.y * 0.26)

func seat_motion(on: bool, delta: float, carrier: Node3D, unhurried := false) -> void:
	# The game moves the standing origin to the seat top minus drop. During
	# entry it is still moving. On exit it snaps to the nearest free spot.
	# Blend the visible pelvis out from the old seat in the new local space.
	if on:
		seat_anchor = global_position + Vector3.UP * seat_drop
		seat_yaw = global_rotation.y
		train = carrier
		if train:
			seat_anchor = train.to_local(seat_anchor)
			seat_yaw -= train.global_rotation.y
	# Somebody of the city's who was on their feet sits down as people do, feet first (core/moves.gd, get_down()).
	if sitting == 0.0:
		going_down = moves.gets_down() if on and unhurried and carrier == null and stood > 1.0 else {}
	if not on or sitting >= 1.0:
		going_down = {}
	stood = 0.0
	sitting = move_toward(sitting, 1.0 if on else 0.0, delta / (seat_time if going_down.is_empty() else maxf(0.1, float(going_down.to) - float(going_down.from))))
	var u := smoothstep(0, 1, sitting) if going_down.is_empty() else 1.0
	var effort := sin(u * PI)
	# Let the actor resume control immediately. Visually turn towards the
	# new heading only once the legs have cleared the front edge.
	if not on and sitting > 0.0:
		var offset := seat_anchor - global_position
		var heading := seat_yaw
		if is_instance_valid(train):
			offset = train.to_global(seat_anchor) - global_position
			heading += train.global_rotation.y
		offset.y = 0
		if offset.length() < 1.6:
			global_position += offset * u
			rotation.y = wrapf(heading - global_rotation.y, -PI, PI) * smoothstep(0.03, 0.61, sitting)
			lifting = true
	var floor_y := 0.0
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var foot := Vector3(s * minf(0.15 * design.hips, 0.173 / scale.x), 0, lerpf(0.034 * s, 0.385 * leg + 0.022 * s, u))
		var ground_y := ground(foot, on)
		floor_y += 0.5 * ground_y
		foot.y = ground_y + 0.08
		put("shoe" + SIDES[i], foot, turn(0.16 * s))
	var top := floor_y + 0.45 / scale.y
	if on:
		top = lerpf(top, seat_drop / scale.y, smoothstep(0.7, 1.0, sitting))
	# The wooden slats rise two centimetres above the bench's seat marker.
	var support := minf(top + 0.02 / scale.y, floor_y + 0.61)
	surface.set_instance_shader_parameter("seat_plane", support if u > 0.85 else -5.0)
	var root := Vector3(0, lerpf(floor_y + 0.898 + 0.83 * (leg - 1.0), support + 0.08, u), 0.065 * effort)
	var breath := sin(clock * 1.51 + style * 0.33)
	var pitch := 0.043 + lean + (0.072 + 0.018 * (style % 6)) * u + 0.40 * effort + 0.012 * breath
	var yaw := sin(clock * 0.81) * 0.09
	var chest := turn(yaw * 0.66, pitch)
	spine(root, Basis.IDENTITY, turn(yaw * 0.39, 0.73 * pitch), chest, turn(yaw, 0.46 * pitch), breath)
	legs(root, Basis.IDENTITY, true)
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var rest := pos("upper" + SIDES[i]) + Vector3(s * 0.075, -0.55, 0.058)
		var lap := root + Vector3(s * (0.11 + 0.019 * (style % 4)), 0.095 + 0.013 * s, 0.326 + 0.031 * s)
		lap.z += design.clearance
		lap.y += 0.55 * design.clearance
		var knee := pos("shin" + SIDES[i]) + Vector3(0.02 * s, 0.107, -0.035)
		var hand := rest.lerp(lap.lerp(knee, effort), smoothstep(0.02, 0.76, u))
		arm(i, hand, turn(-s * 0.41 * u, -0.16 - u, -s * (0.13 + 0.35 * u)), chest * Vector3(s * 0.8, -0.61, -1.21))
	if not going_down.is_empty():
		moves.get_down(self, going_down, sitting)

func part_transform(f, key: String) -> Transform3D:
	return global_transform.affine_inverse() * f.parts[key].global_transform

func copy_arms(f, phone_only := false) -> void:
	for i in 2:
		if phone_only and i == 0:
			continue
		var side: String = SIDES[i]
		if not f.parts.has("forearm" + side):          # (off at the elbow: the rest of the arm turns as the part does)
			if f.parts.has("upper_arm" + side):
				put("upper" + side, pos("upper" + side), part_transform(f, "upper_arm" + side).basis.orthonormalized())
			continue
		var fore := part_transform(f, "forearm" + side)
		var end: Vector3 = fore * f.hand()
		var shoulder := pos("upper" + side)
		var pole := fore.origin - shoulder
		if phone_only:
			end += fore.basis * Vector3.UP * 0.05
		arm(i, end, fore.basis.orthonormalized(), pole + Vector3(0.01 if i == 0 else -0.01, 0, -0.02))

func copy_action(f) -> void:
	# Existing animation data drives the named action parts, including
	# attachments and custom shared poses. Add the spine, palms and shoes.
	var hip := part_transform(f, "hips")
	var torso := part_transform(f, "torso")
	var head := part_transform(f, "head" if f.parts.has("head") else "torso")
	var root := hip * Vector3(0, -0.07, 0)
	spine(root, hip.basis.orthonormalized(), torso.basis.orthonormalized(), torso.basis.orthonormalized(), head.basis.orthonormalized(), 0)
	copy_arms(f)
	for side in SIDES:
		if not f.parts.has("thigh" + side):
			continue
		var thigh := part_transform(f, "thigh" + side)
		put("thigh" + side, thigh.origin, thigh.basis.orthonormalized().scaled_local(Vector3(1, 1.0 / leg, 1)))
		if not f.parts.has("shin" + side):
			continue
		var shin := part_transform(f, "shin" + side)
		put("shin" + side, shin.origin, shin.basis.orthonormalized().scaled_local(Vector3(1, 1.0 / leg, 1)))
		put("shoe" + side, shin * Vector3(0, -0.40, 0), shin.basis.orthonormalized())
