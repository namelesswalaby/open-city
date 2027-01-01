extends RefCounted
## Small turns over the person's existing walk and shared poses. Drawing only. Keep the
## hips, feet, camera and the hand used by actual held things under their usual owners.
const JOINTS := ["torso", "head", "upper_arm_l", "forearm_l", "upper_arm_r", "forearm_r"]
var bones: Array[Node3D] = []
var base: Array[Vector3] = []
var offset: float
var style: float
var near_sq: float
var check_every: float
var pace: float
var applied := false
var checking := 0.0
var listener: Node3D
var speaking := false
var reply_at := -10000
var phone: MeshInstance3D
# Looking at the player (item 633): a passer-by within "range" metres, with the player in front of them,
# turns the head, then the shoulders, toward the player and holds it. Nerve sets how long (data: "regard").
static var regard_off := false          # tests only (--regard-break=off)
var regard: Dictionary
var regard_near_sq := 0.0
var regard_amount := 0.0                # 0 to 1: how far round they have turned toward the player
var regard_held := 0.0                  # seconds the player has been in view
var regard_face := 0.0                  # radians to the player from the way they face
var regard_in := false
static var case_meshes := {}      # a colour -> its case
static var screen_mesh: BoxMesh


func _init(parts: Dictionary, config: Dictionary, variant: int) -> void:
	for part in JOINTS:
		if not parts.has(part):
			bones.clear()
			return
		bones.append(parts[part])
		base.append(Vector3.ZERO)
	offset = (variant % 10007) * 0.009
	style = float((variant >> 14) % 997) / 997.0
	near_sq = pow(float(config.get("near", 30.0)), 2.0)
	pace = 0.84 + 0.34 * float((variant >> 7) % 1031) / 1031.0
	regard = config.get("regard", {})
	regard_near_sq = pow(float(regard.get("range", 0.0)), 2.0)
	check_every = float(config.get("check_phone", 0.0)) * (0.87 + 0.41 * style)


## Undo only our last pass, before Figure writes this frame's walk, flinch or action.
func clear(loose: bool) -> void:
	if applied:
		if not loose:
			for i in bones.size():
				if is_instance_valid(bones[i]):
					bones[i].rotation = base[i]
		applied = false
	if loose:
		_hide_phone()


func _hide_phone() -> void:
	checking = 0.0
	if is_instance_valid(phone):
		phone.visible = false


func attend(other: Node3D, answering: bool) -> void:
	listener = other
	speaking = answering
	reply_at = Time.get_ticks_msec()


func _pulse(t: float, rise: float, hold: float, fall: float) -> float:
	return smoothstep(0.0, rise, t) * (1.0 - smoothstep(rise + hold, rise + hold + fall, t))


func draw(f: Node3D, delta: float, flinching: bool) -> void:
	var pose: String = f.pose
	if bones.is_empty() or not f.is_inside_tree() or flinching or f.under != "" or is_instance_valid(f.held) or not f.lost.is_empty() or f.pulped or (pose != "" and pose != "talk" and pose != "sit" and pose != "lean" and pose != "phone"):
		_hide_phone()
		return
	var camera := f.get_viewport().get_camera_3d()
	var distance := camera.global_position.distance_squared_to(f.global_position) if camera != null else 0.0
	if distance >= near_sq or f.global_basis.y.normalized().y < 0.95:
		_hide_phone()
		return
	# The host clock is already shared for trains. No timers, world queries or new messages.
	var main := f.get_tree().current_scene
	var clock: Node = main.get("trains") if main != null else null
	var now := float(clock.now()) if clock != null and clock.clock_known() else Time.get_ticks_msec() * 0.001
	# The camera only says whether this figure is drawn closely; the look goes to the player's body
	# (item 633 run 2: aiming at the camera turned them the wrong way when it was beside the player).
	# Only people look: a player's own figure (or another player's) never does.
	var target := regard_target(f.get_tree()) if f.get_parent() != null and f.get_parent().is_in_group("npcs") else null
	if target != null and target != f.get_parent():
		var at := target.global_position
		regard_see(f, at, at.distance_squared_to(f.global_position))
	else:
		regard_in = false
	var weight := 1.0 - smoothstep(0.64 * near_sq, near_sq, distance)
	sample(f, delta, now, weight)


## The player on this machine, looked up once a frame for every person drawn (a crowd costs one lookup).
static var _target_frame := -1
static var _target: Node3D
static func regard_target(tree: SceneTree) -> Node3D:
	var frame := Engine.get_process_frames()
	if frame != _target_frame:
		_target_frame = frame
		var main: Node = tree.current_scene if tree != null else null
		_target = main.local_player() if main != null and main.has_method("local_player") else null
	return _target if is_instance_valid(_target) else null


## Is the player (at `at`, `distance_sq` away) near enough and in front of them?
func regard_see(f: Node3D, at: Vector3, distance_sq: float) -> void:
	regard_in = false
	if regard_near_sq > 0.0 and not regard_off and distance_sq < regard_near_sq:
		var to := f.to_local(at)
		var flat := to.x * to.x + to.z * to.z
		if flat > 0.25 and to.z > sqrt(flat) * float(regard.get("front", 0.5)):
			regard_in = true
			regard_face = atan2(to.x, to.z)


## Seconds a person with this nerve (0 to 1) keeps looking: a nervous one looks away sooner.
static func regard_hold(regard_cfg: Dictionary, nerve: float, style: float) -> float:
	var span: Array = regard_cfg.get("hold", [0.9, 3.6])
	return lerpf(float(span[0]), float(span[1]), clampf(nerve, 0.0, 1.0)) * (0.9 + 0.2 * style)


## Moves the turn toward the player on (while they are in view and the hold is not used up) or off.
func regard_step(delta: float, nerve: float) -> void:
	if regard_in:
		regard_held += delta
	else:
		regard_held = 0.0
	var want := 1.0 if regard_in and regard_held < regard_hold(regard, nerve, style) else 0.0
	regard_amount = move_toward(regard_amount, want, delta / float(regard.get("ease", 0.3)))


func sample(f: Node3D, delta: float, now: float, weight: float) -> void:
	for i in bones.size():
		if not is_instance_valid(bones[i]):
			_hide_phone()
			return
		base[i] = bones[i].rotation
	applied = true
	var pose: String = f.pose
	var t := now + offset
	var step := smoothstep(0.08, 1.45, float(f.speed))
	var run := smoothstep(2.0, 4.8, float(f.speed))
	var stride := sin(float(f._phase)) * step
	var breath := sin(t * (1.35 + style * 0.48))
	var shift := sin(t * 0.83 + 0.6 * sin(t * 0.49))
	# Look, hold, let the shoulders catch up. The return glance is shorter.
	var cycle := 10.8 + 4.2 * style
	var beat := fposmod(t, cycle)
	var look_time := 0.85 + 0.34 * sin(1.71 * floorf(t / cycle) + offset)
	var side := 1.0 if sin(floorf(t / cycle) * 2.19 + offset) > 0.0 else -1.0
	var glance := side * (_pulse(beat, 0.38 * pace, look_time, 0.64 * pace) - 0.68 * _pulse(beat - 5.7, 0.28, 0.40, 0.52))
	var notice := glance * (1.0 - 0.54 * step) * (1.0 - run)
	var nerve := 0.5
	var owner_npc := f.get_parent()
	if owner_npc != null and owner_npc.get("nerve") != null:
		nerve = float(owner_npc.get("nerve"))
	regard_step(delta, nerve)
	var gaze := regard_amount * (1.0 - run) * (0.0 if pose == "phone" else 1.0)
	notice *= 1.0 - gaze
	var pitch := 0.012 * breath
	var yaw := -stride * (0.085 + 0.045 * style)
	var roll := 0.018 * shift * (1.0 - step) + 0.02 * step * cos(float(f._phase))
	var head := Vector3(0.018 * shift, -0.72 * yaw, -0.50 * roll)
	var l := base[2]
	var le := base[3]
	var r := base[4]
	var re := base[5]
	if gaze > 0.001:
		# The head leads; the shoulders follow a beat later (the square of the turn).
		var turn := clampf(regard_face, -float(regard.get("limit", 1.0)), float(regard.get("limit", 1.0)))
		head += Vector3(0.0, turn * gaze * float(regard.get("head", 0.7)), 0.0)
		yaw += turn * gaze * gaze * float(regard.get("shoulders", 0.3))
	var elapsed := (Time.get_ticks_msec() - reply_at) * 0.001
	var replying := elapsed < 3.6 and is_instance_valid(listener) and listener.is_inside_tree() and pose != "phone"
	if replying:
		var look := f.to_local(listener.global_position)
		var face := clampf(atan2(look.x, look.z), -0.8, 0.8) if look.x * look.x + look.z * look.z > 0.04 else 0.0
		var focus := _pulse(elapsed, 0.22, 2.88, 0.5) * (1.0 - run)
		var nod := _pulse(elapsed - (0.18 if speaking else 0.93), 0.18, 0.035, 0.28)
		head = Vector3(nod * 0.12, face * focus, 0.035 * shift * focus)
		if speaking:
			var beat_hand := _pulse(elapsed - 0.22, 0.34, 0.55, 0.55) * (1.0 - step)
			r = r.lerp(Vector3(-0.53, 0.28, -0.13), beat_hand)
			re = re.lerp(Vector3(-1.12, 0.0, 0.0), beat_hand)
	elif pose == "talk":
		# One quick nod, a pause, then an open-hand beat. Different phases for each listener.
		var phrase := fposmod(t * pace, 4.7 + style)
		var nod := _pulse(phrase, 0.17, 0.03, 0.24) + 0.48 * _pulse(phrase - 0.54, 0.14, 0.01, 0.22)
		var say := _pulse(phrase - 1.7, 0.30, 0.16, 0.42)
		head += Vector3(0.135 * nod, 0.08 * shift, -0.055 * say * (1.0 if style > 0.5 else -1.0))
		r += Vector3(-0.26 * say, 0.16 * say, -0.10 * say)
		re.x += 0.35 * say + 0.15 * shift
		yaw += 0.065 * say
	elif pose == "phone":
		head += Vector3(0.065 + 0.025 * breath, -0.08, 0.09)
	else:
		yaw += 0.11 * notice
		head += Vector3(0.06 * absf(notice), 0.51 * notice, 0.048 * notice)
		if pose == "sit":
			pitch += 0.09 + 0.035 * shift
			l.x -= 0.22
			r.x -= 0.19
			le.x -= 0.99 + 0.08 * shift
			re.x -= 1.08 - 0.05 * shift
		elif pose == "":
			pitch += 0.012 * step + 0.11 * run
			var rest := 1.0 - step
			l.z += 0.052 + 0.02 * shift
			r.z -= 0.052 - 0.02 * shift
			le.x -= (0.17 + 0.07 * style) * rest + 0.36 * run
			re.x -= (0.22 - 0.05 * style) * rest + 0.36 * run
			l.x += 0.055 * rest - 0.075 * stride * style
			r.x += 0.042 * rest + 0.075 * stride * (1.0 - style)
	# Only people already sitting or leaning during an errand check a screen. The player
	# keeps control of both hands. The handset is a visual, never an inventory item.
	if not replying and check_every > 6.0 and (pose == "sit" or pose == "lean") and f.get_parent().is_in_group("npcs") and step < 0.12:
		var window := _pulse(fposmod(t, check_every), 0.65, 3.0, 0.62)
		checking = move_toward(checking, window, delta * 2.4)
	else:
		checking = 0.0
	var check := checking * weight
	if check > 0.01:
		r = r.lerp(Vector3(-0.74, 0.30, 0.04), checking)
		re = re.lerp(Vector3(-1.46 + 0.035 * shift, 0.09, 0.0), checking)
		head = head.lerp(Vector3(0.49 + 0.022 * breath, -0.22, 0.025), checking)
		yaw *= 1.0 - checking
	if check > 0.44:
		if not is_instance_valid(phone):
			_make_phone(f, f.hand())
		phone.visible = true
	elif is_instance_valid(phone):
		phone.visible = false
	bones[0].rotation = base[0] + Vector3(pitch, yaw, roll) * weight
	bones[1].rotation = base[1] + head * weight
	bones[2].rotation = base[2].lerp(l, weight)
	bones[3].rotation = base[3].lerp(le, weight)
	bones[4].rotation = base[4].lerp(r, weight)
	bones[5].rotation = base[5].lerp(re, weight)


## Shared geometry, made only for an actual gesture, with no lights, shadows or physics.
func _make_phone(f, palm: Vector3) -> void:
	phone = handset(f.human.moves.case()) if f.human != null else handset()
	phone.position = palm + Vector3(0.015, -0.070, -0.030)
	phone.rotation.x = 2.62
	bones[5].add_child(phone)


static func handset(color := Color("202833")) -> MeshInstance3D:
	if not case_meshes.has(color):
		case_meshes[color] = _box(Vector3(0.083, 0.16, 0.014), color)
	if screen_mesh == null:
		screen_mesh = _box(Vector3(0.072, 0.136, 0.002), Color("77b6cb"))
	var out := MeshInstance3D.new()
	out.mesh = case_meshes[color]
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var screen := MeshInstance3D.new()
	screen.mesh = screen_mesh
	screen.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	screen.position.z = -0.008
	out.add_child(screen)
	return out


static func _box(size: Vector3, color: Color) -> BoxMesh:
	var box := BoxMesh.new()
	box.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	box.material = mat
	return box
