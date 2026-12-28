extends Node3D
## A visible body made of separate parts, coloured by role: a person whose limbs swing
## as it moves, or a car whose panels come off. Pedestrians, players and vehicles use it.
##
## A figure is a data file in a mod's figures/ folder:
##     { "model": "models/person.glb",
##       "stride": 0.75,                                     metres per step
##       "swing": { "thigh_l": 0.6, "thigh_r": -0.6 },       part -> how far it swings (radians; sign = which way first)
##       "knees": { "shin_l": -0.8, "shin_r": 0.8 },         part -> how far it folds back while its limb comes forward
##       "elbows": { "forearm_l": { "follows": "upper_arm_l", "bend": 0.15, "more": 0.4 } },
##                              part -> it folds forward (the way an elbow does) while the figure walks: by
##                              "bend" all the time, and by "more" on top as the swinging part it follows
##                              comes forward. Radians; nothing while standing still.
##       "poses": { "aim": { "upper_arm_r": -1.35 } },       named poses: part -> fixed angle: one number
##                              (radians, forward and back) or [x, y, z] to turn it on all three axes
##       "aims": ["upper_arm_l", "upper_arm_r"],             the posed parts that tip up and down with `aim`
##       "strokes": { "swim": { "rate": 0.5, "parts": { "upper_arm_r": [1.7, 0], "upper_arm_l": [1.7, 3.14] } } },
##                             while moving in that pose, each part named sweeps from the pose's angle by up to
##                             so many radians and back; the second number puts it out of step with the others
##       "pose_speed": 26,                                   how quickly the body moves into and out of a pose
##                              (per second: 26 is nine tenths of the way in under a tenth of a second; 0 = at once)
##       "flinch": { "parts": { "torso": 0.36, "head": 0.4 }, "rise": 0.05, "time": 0.45, "full_at": 20, "least": 0.45 },
##                              hit, the body jerks away from the blow and comes back: each part named tips by
##                              that many radians (at a blow of full_at or more; a light one by `least` of
##                              it), there in `rise` seconds and back by `time`. See flinch().
##       "voice": { "hurt": ["sounds/hurt.wav"], "pitch": [0.86, 1.2], "gain_db": -4, "loudness": 4, "far": 60, "gap": 0.3 },
##                              sounds this body makes, heard from where it stands: a list of files in the
##                              same mod for each kind (one is picked each time; swap or add recordings).
##                              pitch: each person keeps one pitch between these two, the same on every
##                              machine. gap: seconds before the same body speaks again. See voice().
##       "variants": { "hair": ["hair_short", "hair_long", ""], "beard": ["", "", "beard"] },
##                              swappable pieces in the model: each figure keeps one name from
##                              each list ("" = none; a name listed twice is twice as likely)
##       "limp": { "head": { "swing": 35 }, ... },           which parts go limp, and their joints (see core/limp.gd)
##       "feet": { "legs": { "shin_l": "thigh_l" }, "sole": [0, -0.48, 0.04] },   each foot put on what is under it,
##                              the hips lowered to the lower one and the other leg bent (stairs, slopes; see plant())
##       "near": { "cab": 30 } }                             parts drawn only within so many metres of the camera,
##                              and casting no shadow: detail seen only up close (a cab's inside, item 281)
## The model's parts are separate objects with their origins at the joints
## (see art/MODELLING.md), which is all the animation needs: no skeleton, no keyframes.
##
##     const Figure := preload("res://core/figure.gd")
##     var f := Figure.new()
##     if f.build("base:person", {"shirt": Color.RED}):    # role -> colour
##     f.build("base:person", colors, {"pick": 1234, "size": Vector3(1.1, 1.05, 1.05)})
##         pick: any whole number; the same number picks the same variants on every machine
##         size: wider (x) and taller (y and z, which must match so swinging limbs keep their shape)
##         look: { group: piece } chosen pieces (a player's wardrobe); one not in the group's list is ignored
##         add_child(f)
##     else:
##         f.free()

const HumanRig := preload("res://core/human_rig.gd")
const PersonMotion := preload("res://core/person_motion.gd")
const Look := preload("res://core/look.gd")
const WoundLook := preload("res://core/wound_look.gd")      # (how holes, opened parts and chunks look)
const Aboard := preload("res://core/aboard.gd")      # (what carries the body: stride() measures the walk in its space)
const KICK_TIME := 0.16          # seconds for a shot's kick to settle

var def: Dictionary = {}
## The body it is drawn with (null: none, the model is drawn). Whoever asks for it has it: one that is still being worked out
## (`later`, in build) is waited for, so nobody meets a half made one.
var human: HumanRig:
	get:
		if not _coming.is_empty():
			_body_now()
		return human
var _coming: Dictionary = {}     # how to dress it once its shape is there; empty: nothing is awaited
static var at_once := false      # made fault (tools/body_shapes.gd, --bodyshapes-break=atonce): nobody waits, as before 2026-12-24
var step_metres := 0.0
var motion: PersonMotion
var parts: Dictionary = {}       # part name -> Node3D
var roles: Dictionary = {}       # role name -> ShaderMaterial (one per role, shared by its parts)
static var shared_poses: Dictionary = {}   # poses any person may take (mods/base/people/poses.json, set by core/people.gd): a figure's own "poses" win
var pose := ""                   # a name from "poses", or "" for none. The body moves into it over a moment ("pose_speed").
var under := ""                  # a second pose, taken under the first: a part the first does not name takes this one's angle (crouched legs under aiming arms)
var flip := false                # take the pose mirrored, left for right: parts ending _l and _r swap (a punch with the other hand)
var speed := 0.0                 # metres per second it is moving at, smoothed
var limp := false                # true while core/limp.gd has hold of the limbs: the figure leaves them alone
var size := Vector3.ONE          # how much wider and taller than the model this one is
var look: Dictionary = {}        # variant group -> the piece this figure kept ("" for none)
var held: Node3D                 # what is in its hand (see hold()), or null
var held_follows := false        # what it holds turns with the arm that holds it (a bat), instead of staying level and pointing ahead (a gun)
var aim := 0.0                   # radians above (+) or below (-) level that it is aiming: whoever owns the figure sets it.
								 # What it holds points that way, and the posed parts listed in "aims" tip with it.
var _aim_now := 0.0              # ...as shown: it follows `aim` quickly but not in jumps
var _kick := 0.0                 # 1 just after a shot, back to 0 in a moment
var _kick_by := 0.0              # radians the last shot kicked the aim up
var _rest: Dictionary = {}
var _rest_at: Dictionary = {}    # part name -> where its joint sits on its parent
var _phase := 0.0
var _stroke := 0.0               # like _phase, but never wound back: what a pose's "strokes" turn on
var _last := Vector3.INF         # where it was last frame, in the carrier's space (stride())
var _last_on: Node3D = null      # ...and that carrier, or null for the world
var _carrier: Node3D = null      # carrier()'s last find
static var break_world := false  # tests: measure the walk in the world's space, as before item 173 (tools/ride_stride.gd --ridestride-break)
var _pose_now: Dictionary = {}   # part name -> the turn the pose gives it right now, from its rest (it eases to the pose's)
var pick := 0                    # the number its looks (and its voice) were picked by
var mod_dir := ""                # the folder of the mod its file is in
var flinches := 0                # how many times it has flinched (see flinch())
var voiced := 0                  # how many times it has made a sound (see voice())
var _flinch_t := -1.0            # seconds into a flinch, or -1
var _flinch_way := Vector3.ZERO  # the way the blow was going, in the figure's own space, level
var _flinch_by := 0.0            # how hard, 0 to 1
var _voice_at := -10.0


## A big whole number that is always the same for the same pick and name, and quite
## different for the next pick along: for choosing looks so that everyone sees the same
## person. (A plain hash of "pick name" will not do: its last digits hardly change.)
static func number_for(pick: int, what: String) -> int:
	return int(rand_from_seed(hash(what) * 1000003 + pick * 7919)[0]) & 0x7fffffff


## Are bodies posed and dressed on this machine? Not on a headless one, unless a check asks for it
## with --draw-bodies (tools/limb_match.gd): nothing reaches a screen, but the drawn body is there to measure.
static var drawn_here := DisplayServer.get_name() != "headless" or OS.get_cmdline_user_args().has("--draw-bodies")


## Returns false (and builds nothing) if the figure or its model cannot be found.
func build(figure_id: String, colors: Dictionary = {}, o: Dictionary = {}) -> bool:
	def = Mods.data("figures").get(figure_id, {})
	if def.is_empty():
		return false
	var model: Node3D = Mods.model(Mods.dir_of(figure_id.get_slice(":", 0)).path_join(str(def.get("model", ""))))
	if model == null:
		return false
	name = "Figure"
	pick = int(o.get("pick", 0))
	mod_dir = Mods.dir_of(figure_id.get_slice(":", 0))
	add_child(model)
	_model = model
	size = o.get("size", Vector3.ONE)
	model.scale = size
	# Swappable pieces: keep one of each group, by the caller's number, and drop the rest.
	# They are decoration: they hang from a part and go where it goes, but take no hits.
	var extras: Dictionary = {}
	var variants: Dictionary = def.get("variants", {})
	for group in variants:
		var names: Array = variants[group]
		if names.is_empty():
			continue
		look[group] = str(names[number_for(int(o.get("pick", 0)), str(group)) % names.size()])
		var chosen = (o.get("look", {}) as Dictionary).get(group)       # a piece chosen (a player's wardrobe), if it is one of these
		if chosen is String and names.has(chosen):
			look[group] = chosen
		for n in names:
			extras[str(n)] = true
	for n in model.find_children("*", "Node3D", true, false):
		if extras.has(str(n.name)) and not look.values().has(str(n.name)):
			n.get_parent().remove_child(n)
			n.free()
	roles = Look.convert(model, colors)
	for n in model.find_children("*", "Node3D", true, false):
		if extras.has(str(n.name)):
			continue
		parts[str(n.name)] = n
		_rest[str(n.name)] = n.rotation
		_rest_at[str(n.name)] = n.position
	if def.has("motion"):
		motion = PersonMotion.new(parts, def["motion"], number_for(pick, "motion"))
	if def.has("human_rig") and not o.get("mechanical", false) and drawn_here:
		var how := {"street": bool(o.get("street_looks", false)), "fixed": o.get("fixed", {})}
		# "later": this one is put down where nobody sees them, so a shape not met before is worked out on another thread
		# (20 ms of it) and they are drawn from the frame it is there, two or three on. Until then nothing is drawn.
		if bool(o.get("later", false)) and not at_once and _rig().to_come(self, def.human_rig, how.street):
			_coming = how
			_model.visible = false
		else:
			_put_on(how)
	var near: Dictionary = def.get("near", {})
	for part_name in near:
		var g := parts.get(part_name) as GeometryInstance3D
		if g != null:
			g.visibility_range_end = float(near[part_name])
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Nothing to animate (a car): no need to run every frame.
	set_process(not (def.get("swing", {}).is_empty() and def.get("knees", {}).is_empty() and def.get("poses", {}).is_empty() and def.get("flinch", {}).is_empty()))
	return true


## The script its body is drawn by: its to_come says whether the shape has still to be worked out, its install puts it on.
func _rig() -> GDScript:
	return HumanRig


func _put_on(how: Dictionary) -> void:
	human = _rig().new()
	if human.install(self, def.human_rig, how.street, how.fixed):
		add_child(human)
	else:
		human.free()
		human = null


## Is its body still being worked out? (Asking for `human` would wait for it.)
func body_to_come() -> bool:
	return not _coming.is_empty()


func _body_now() -> void:
	var how := _coming
	_coming = {}
	_model.visible = true
	_put_on(how)
	if human != null:
		for node in human.original:       # (it may be fading in: core/fade_in.gd)
			human.surface.transparency = node.transparency
			break


## The walk: the figure works out its own speed from how far it moved, so it needs nothing
## from the network: wherever the body goes, on any machine, the legs follow. It is measured in
## the space of whatever carries the body (carrier(): a train's car, a bus, a houseboat), so a
## person standing in a car at 40 m/s stands still and one walking in it walks (item 173).
## Called from _process; a test calls it itself, since a headless machine draws no limbs.
func stride(delta: float) -> void:
	var on := carrier()
	if on != _last_on:            # stepped on or off: the last place was in the other space
		_last = Vector3.INF
		_last_on = on
	var now := global_position if on == null else on.global_transform.affine_inverse() * global_position
	var step := Vector3.ZERO if _last == Vector3.INF else now - _last
	_last = now
	step.y = 0.0                  # (a carrier's own up: its floor is level in its own space)
	var v := step.length() / maxf(delta, 0.001)
	# A teleport, not a stride: judged by the physics step, since a body moves only on one, and
	# a frame shorter than it (a 144 Hz screen) sees a whole step's move in a part of the time.
	if step.length() / maxf(delta, 1.0 / maxf(1.0, Engine.physics_ticks_per_second)) > 30.0:
		v = 0.0
	step_metres = v * delta
	speed = lerpf(speed, v, minf(1.0, delta * 10.0))
	_phase = fmod(_phase + v * delta / float(def.get("stride", 0.75)) * PI, TAU)
	_stroke = fmod(_stroke + v * delta / float(def.get("stride", 0.75)) * PI, TAU * 100.0)


## What carries this body, or null: the walkable thing (core/aboard.gd) named by the nearest
## ancestor's `aboard` (a player's or a person's, shared on every machine). For tests,
## break_world = true measures in the world again, as before item 173.
func carrier() -> Node3D:
	if break_world or not is_inside_tree():
		return null
	var n := get_parent()
	for i in 4:
		if n == null:
			return null
		var a = n.get("aboard")
		if a is String:
			if a == "":
				return null
			if _carrier == null or not is_instance_valid(_carrier) or String(_carrier.name) != a:
				_carrier = Aboard.find(get_tree(), a)
			return _carrier
		n = n.get_parent()
	return null


func _process(delta: float) -> void:
	if not _coming.is_empty():
		if _rig().to_come(self, def.human_rig, _coming.street):
			return
		_body_now()
	if parts.is_empty() or not drawn_here or not is_visible_in_tree():
		return
	if human != null:
		if _out_of_view():
			_unseen += delta              # (perf/overnight: no limbs worked out for nobody to see; the time is kept)
			return
		human.draw(self, delta + _unseen)
		_unseen = 0.0
	else:
		animate(delta)


## perf/overnight: a person walking, standing or sat down plainly, well out of the camera's view, is not posed this frame:
## nobody sees it. The time not posed is kept (_unseen) and given to the next pose, so the stride carries on where
## it would have been. Anyone down, hurt, acting, sitting down, holding something or getting up is posed as ever, and so is
## anyone within OUT_MARGIN m of the view (a shadow at the screen's edge). --figure-cull-off poses everyone.
const OUT_MARGIN := 4.0
static var cull_off := OS.get_cmdline_user_args().has("--figure-cull-off")
static var _planes: Array = []
static var _planes_frame := -1
var _unseen := 0.0


func _out_of_view() -> bool:
	# (Sat down and settled, a rider on a train, a person on a bench: only breath moves; sitting down or getting
	# up is posed every frame.)
	var settled: bool = pose == "sit" and human.sitting >= 1.0       # (its _pose_now is the sitting pose, eased in by now)
	if cull_off or limp or pulped or (pose != "" and not settled) or under != "" or _flinch_t >= 0.0 or is_instance_valid(held):
		return false
	if not lost.is_empty() or not opened.is_empty() or not broken.is_empty() or (not _pose_now.is_empty() and not settled):
		return false
	if human.was_down or not human.rise_from.is_empty() or (human.sitting > 0.0 and not settled) or human.entering > 0.0:
		return false
	if _unseen > 1.0:
		return false                       # (a pose a second at least, whatever: nothing drifts far)
	var frame := Engine.get_process_frames()
	if frame != _planes_frame:
		_planes_frame = frame
		var cam := get_viewport().get_camera_3d()
		_planes = cam.get_frustum() if cam != null else []
	if _planes.is_empty():
		return false
	var at := global_position + Vector3.UP
	for pl: Plane in _planes:
		if pl.distance_to(at) > OUT_MARGIN:
			return true
	return false


## One frame of the limbs: the walk, the pose, a flinch, the aim, then the feet put on what is under
## them. Called from _process; a check calls it itself, since a headless machine draws no limbs.
func animate(delta: float) -> void:
	if motion != null:
		motion.clear(limp)
	var flinching := _flinch_t >= 0.0
	if limp:
		if _model != null:
			_model.position.y = 0.0                      # lying loose: physics has the limbs
		_last = Vector3.INF
		speed = 0.0
		_flinch_t = -1.0
		return
	stride(delta)
	var amount := clampf(speed / 1.2, 0.0, 1.0) * (1.0 + 0.5 * clampf((speed - 2.0) / 3.0, 0.0, 1.0))
	if amount < 0.02:
		_phase = lerpf(_phase, 0.0, minf(1.0, delta * 6.0))      # settle back to standing

	# The pose: each part it names eases to its angle, and a part the pose lets go eases
	# back to its rest before the walk has it again.
	var fixed: Dictionary = pose_turns()
	var pose_speed := float(def.get("pose_speed", 26.0))
	var ease_by := 1.0 if pose_speed <= 0.0 else 1.0 - exp(-delta * pose_speed)
	for part_name in fixed:
		if not _pose_now.has(part_name):
			_pose_now[part_name] = Vector3.ZERO
	for part_name in _pose_now.keys():
		var to: Vector3 = fixed.get(part_name, Vector3.ZERO)
		var turn_now: Vector3 = _pose_now[part_name].lerp(to, ease_by)
		if not fixed.has(part_name) and turn_now.length() < 0.02:
			_pose_now.erase(part_name)
			if parts.has(part_name):
				parts[part_name].rotation = _rest[part_name]
		else:
			_pose_now[part_name] = turn_now
	var swing: Dictionary = def.get("swing", {})
	for part_name in swing:
		if parts.has(part_name) and not _pose_now.has(part_name):
			parts[part_name].rotation.x = _rest[part_name].x + sin(_phase) * amount * float(swing[part_name])
	var knees: Dictionary = def.get("knees", {})
	for part_name in knees:
		if parts.has(part_name) and not _pose_now.has(part_name):
			var k := float(knees[part_name])
			parts[part_name].rotation.x = _rest[part_name].x + absf(k) * maxf(0.0, signf(k) * cos(_phase)) * amount
	var elbows: Dictionary = def.get("elbows", {})
	for part_name in elbows:
		if parts.has(part_name) and not _pose_now.has(part_name):
			var e: Dictionary = elbows[part_name]
			var leads := float(swing.get(str(e.get("follows", "")), 0.0))
			var forward := maxf(0.0, -sin(_phase) * signf(leads))        # 1 when the arm it hangs from is furthest forward
			parts[part_name].rotation.x = _rest[part_name].x - (float(e.get("bend", 0.15)) + float(e.get("more", 0.4)) * forward) * amount
	# A flinch: the parts it names tip the way the blow was going, quickly, and come back.
	if _flinch_t >= 0.0:
		_flinch_t += delta
		var by := flinch_now()
		var conf: Dictionary = def.get("flinch", {})
		var tips: Dictionary = conf.get("parts", {})
		var about := Vector3(_flinch_way.z, 0.0, -_flinch_way.x)      # a turn about this tips the top of a part the way of the blow
		for part_name in tips:
			if parts.has(part_name) and is_instance_valid(parts[part_name]) and not _pose_now.has(part_name):
				parts[part_name].basis = Basis(about, by * float(tips[part_name])) * Basis.from_euler(_rest[part_name])
		if _flinch_t >= float(conf.get("time", 0.45)):
			_flinch_t = -1.0
	# Aiming up or down: the parts in "aims" turn about the line through the shoulders, and
	# what is in the hand turns with them, so hands stay on the gun. A shot kicks it up.
	_aim_now = lerpf(_aim_now, clampf(aim, -1.1, 1.1), minf(1.0, delta * 14.0))
	_kick = maxf(0.0, _kick - delta / KICK_TIME)
	var tip: float = _aim_now + _kick_by * _kick
	var tipped := Basis(Vector3.RIGHT, -tip)          # the model faces +Z, so up is a turn the negative way about X
	var aims: Array = def.get("aims", [])
	# A stroke: while the figure moves in this pose, the parts named sweep from the pose's
	# angle by up to so much and back, each in its own turn (swimming arms).
	var stroke: Dictionary = def.get("strokes", {}).get(pose, {})
	var stroke_parts: Dictionary = stroke.get("parts", {})
	var low_stroke: Dictionary = def.get("strokes", {}).get(under, {}) if under != "" else {}
	var low_parts: Dictionary = low_stroke.get("parts", {})
	for part_name in _pose_now:
		if parts.has(part_name):
			var turn: Vector3 = _rest[part_name] + _pose_now[part_name]
			if stroke_parts.has(part_name):
				var sweep: Array = stroke_parts[part_name]
				turn.x += float(sweep[0]) * (0.5 - 0.5 * cos(_stroke * float(stroke.get("rate", 1.0)) + float(sweep[1]))) * clampf(speed / 1.2, 0.0, 1.0)
			elif low_parts.has(part_name):
				var low_sweep: Array = low_parts[part_name]
				turn.x += float(low_sweep[0]) * (0.5 - 0.5 * cos(_stroke * float(low_stroke.get("rate", 1.0)) + float(low_sweep[1]))) * clampf(speed / 1.2, 0.0, 1.0)
			if aims.has(part_name):
				parts[part_name].basis = tipped * Basis.from_euler(turn)
			else:
				parts[part_name].rotation = turn
	# What is in the hand points the way the figure faces, tipped to the aim, whatever the arm does.
	if is_instance_valid(held) and held.is_inside_tree() and not held_follows:
		held.global_basis = global_basis.orthonormalized() * tipped
	if motion != null:
		motion.draw(self, delta, flinching)
	plant(delta)


## The feet on what is under them (item 337; walaby, 2026-12-08: "characters legs clip thru the
## staricase while walking up it"). The figure's file says which legs: "feet": {"legs": {"shin_l":
## "thigh_l", ...}, "sole": [x, y, z] (the bottom of the foot in the shin's space), "near": metres from
## the camera it is done within, "up": highest a foot reaches up, "down": lowest the hips go}. Each
## frame, after the walk: a ray straight down at each foot finds the ground under it, as a height over
## the body's own floor (its origin); the hips (the whole model) go down to the lower foot's ground (or
## up, a little, to a higher one), and the other leg bends at hip and knee so that its foot comes up by
## what is left. Flat ground: both heights 0, nothing changes. In the air (no ground near either
## foot), in a pose that holds the legs, or lying loose: the model eases back to its place. For looks
## only: every machine does its own. Returns the lowest any sole ended below its ground (metres, for
## the checks), or -1 when it did nothing.
var feet_off := false               # tests: leave the feet as the walk has them (tools/stair_bed.gd --stairbed-break=feet)
var _hip := 0.0                     # metres the model is moved up (+) or down (-) for the feet, eased
var _model: Node3D                  # the model under the figure (what the hips' move moves)
var foot_gap: Dictionary = {}       # part -> after the last plant, how far its sole is above (+) its ground (metres; for the checks)

func plant(delta: float) -> float:
	var conf: Dictionary = def.get("feet", {})
	if conf.is_empty() or _model == null or not is_inside_tree():
		return -1.0
	var legs: Dictionary = conf.get("legs", {})
	var want := 0.0
	var gaps := {}                  # shin -> ground height over the origin
	var ok := not feet_off and not limp
	if ok:
		for shin in legs:
			if _pose_now.has(shin) or _pose_now.has(str(legs[shin])):
				ok = false
	if ok:
		var cam := get_viewport().get_camera_3d() if get_viewport() != null else null
		if cam != null and DisplayServer.get_name() != "headless" and cam.global_position.distance_to(global_position) > float(conf.get("near", 30.0)):
			ok = false
	var origin_y := global_position.y
	var up_v := global_basis.y.normalized()
	if ok and absf(up_v.y) < 0.95:
		ok = false                  # (tipped over: a fall, a bed)
	_model.position.y = 0.0
	var sole_at: Vector3 = _v3(conf.get("sole", [0, -0.48, 0]))
	var space := get_world_3d().direct_space_state if ok else null
	var reach_up := float(conf.get("up", 0.5))
	var reach_down := float(conf.get("down", 0.35))
	if ok:
		var own := _owner_body()
		for shin in legs:
			var s: Node3D = parts.get(shin)
			if s == null or not is_instance_valid(s):
				continue
			var sole: Vector3 = s.global_transform * sole_at
			var q := PhysicsRayQueryParameters3D.create(Vector3(sole.x, origin_y + reach_up + 0.05, sole.z), Vector3(sole.x, origin_y - reach_down - 0.1, sole.z))
			q.collision_mask = own.collision_mask if own != null and own.collision_mask != 0 else 1
			if own != null:
				q.exclude = [own.get_rid()]
			var hit := space.intersect_ray(q)
			if hit.is_empty() or hit.collider is CharacterBody3D or hit.collider is RigidBody3D:
				gaps[shin] = INF
			else:
				gaps[shin] = clampf(hit.position.y - origin_y, -reach_down, reach_up)
		var grounded := false
		for shin in gaps:
			if gaps[shin] != INF:
				grounded = true
		if not grounded:
			ok = false
		else:
			want = INF
			for shin in gaps:
				if gaps[shin] == INF:
					gaps[shin] = 0.0
				want = minf(want, gaps[shin])
			want = clampf(want, -reach_down, float(conf.get("lift", 0.12)))
	var ease_by := 1.0 if delta <= 0.0 else 1.0 - exp(-delta * float(conf.get("ease", 18.0)))
	_hip = lerpf(_hip, want if ok else 0.0, ease_by)
	if absf(_hip) < 0.0005 and not ok:
		_hip = 0.0
	_model.position.y = _hip / maxf(0.01, scale.y)
	foot_gap.clear()
	if not ok:
		return -1.0
	var worst := INF
	for shin in legs:
		var s: Node3D = parts.get(shin)
		var t: Node3D = parts.get(str(legs[shin]))
		if s == null or t == null or not is_instance_valid(s) or not is_instance_valid(t):
			continue
		var sole: Vector3 = s.global_transform * sole_at
		var ground: float = origin_y + float(gaps.get(shin, 0.0))
		var raise := ground - sole.y
		if raise > 0.003:
			_reach(t, s, sole_at, sole + Vector3.UP * minf(raise, reach_up))
			sole = s.global_transform * sole_at
		foot_gap[shin] = sole.y - ground
		worst = minf(worst, sole.y - ground)
	return worst if worst != INF else -1.0


## Bend a leg (its thigh and shin, turned about their own x as the walk turns them) so that the point
## `sole_at` of the shin comes to `target` (in the world), as near as the leg's length lets it: two
## bones, worked in the plane the leg swings in.
func _reach(thigh: Node3D, shin: Node3D, sole_at: Vector3, target: Vector3) -> void:
	var parent: Node3D = thigh.get_parent()
	var t: Vector3 = parent.global_transform.affine_inverse() * target - thigh.position
	var u: Vector3 = shin.position          # (a leg turns only about x: its other turns are left at 0)
	var v: Vector3 = sole_at
	var l1 := Vector2(u.y, u.z).length()
	var l2 := Vector2(v.y, v.z).length()
	var d := clampf(Vector2(t.y, t.z).length(), absf(l1 - l2) + 0.001, l1 + l2 - 0.001)
	# |u + R(b) v| = d: A cos b + B sin b = c
	var a_ := u.y * v.y + u.z * v.z
	var b_ := u.z * v.y - u.y * v.z
	var c := (d * d - l1 * l1 - l2 * l2) * 0.5
	var r := sqrt(a_ * a_ + b_ * b_)
	if r < 0.0001:
		return
	var phi := atan2(b_, a_)
	var b := phi + acos(clampf(c / r, -1.0, 1.0))          # (the knee folds back, as a knee does)
	var w := Vector2(u.y + v.y * cos(b) - v.z * sin(b), u.z + v.y * sin(b) + v.z * cos(b))
	var a := atan2(t.z, t.y) - atan2(w.y, w.x)
	thigh.rotation.x = wrapf(a, -PI, PI)
	shin.rotation.x = wrapf(b, -PI, PI)


## The physics body this figure belongs to (a player's, a person's), or null.
func _owner_body() -> CollisionObject3D:
	var n := get_parent()
	for i in 4:
		if n == null:
			return null
		if n is CollisionObject3D:
			return n
		n = n.get_parent()
	return null


static func _v3(a) -> Vector3:
	if a is Array and a.size() == 3:
		return Vector3(float(a[0]), float(a[1]), float(a[2]))
	return Vector3.ZERO


## Hit: jerk away from a blow that was going `way` (a direction in the world; nothing
## known = straight back), and come back. `amount` is the harm done: see "flinch" in the
## figure's file. For looks only; every machine does its own. False if this body has no
## flinch or is lying limp.
func flinch(way: Vector3, amount: float = 1000.0) -> bool:
	var conf: Dictionary = def.get("flinch", {})
	if conf.is_empty() or limp or not is_inside_tree():
		return false
	var local: Vector3 = global_basis.orthonormalized().inverse() * way
	local.y = 0.0
	_flinch_way = local.normalized() if local.length() > 0.01 else Vector3(0.0, 0.0, -1.0)
	_flinch_by = clampf(amount / maxf(0.01, float(conf.get("full_at", 30.0))), float(conf.get("least", 0.45)), 1.0)
	_flinch_t = 0.0
	flinches += 1
	return true


## How far into a flinch the body is right now: 0 (not at all) to 1 (a hard blow, at its furthest).
func flinch_now() -> float:
	if _flinch_t < 0.0:
		return 0.0
	var conf: Dictionary = def.get("flinch", {})
	var rise := maxf(0.001, float(conf.get("rise", 0.05)))
	if _flinch_t < rise:
		return _flinch_by * _flinch_t / rise
	var left := 1.0 - (_flinch_t - rise) / maxf(0.01, float(conf.get("time", 0.45)) - rise)
	return _flinch_by * maxf(0.0, left) * maxf(0.0, left)


## The pitch this person's voice is played at: the same on every machine.
func voice_pitch() -> float:
	var span: Array = def.get("voice", {}).get("pitch", [1.0, 1.0])
	return lerpf(float(span[0]), float(span[1]), float(number_for(pick, "voice") % 1000) / 999.0)


## Make a sound of this kind ("hurt") from where the body stands: one of the files the
## figure's "voice" lists for it. False if it has none, or spoke less than "gap" seconds ago.
func voice(kind: String) -> bool:
	var conf: Dictionary = def.get("voice", {})
	var files: Array = conf.get(kind, [])
	var now := Time.get_ticks_msec() / 1000.0
	if files.is_empty() or not is_inside_tree() or now - _voice_at < float(conf.get("gap", 0.3)):
		return false
	var stream: AudioStream = Mods.sound(mod_dir.path_join(str(files[randi() % files.size()])))
	if stream == null:
		return false
	_voice_at = now
	voiced += 1
	if DisplayServer.get_name() == "headless":
		return true
	var speaker := AudioStreamPlayer3D.new()
	speaker.stream = stream
	speaker.position = Vector3(0.0, 1.5 * size.y, 0.0)
	speaker.volume_db = float(conf.get("gain_db", -4.0))
	speaker.bus = "Voices"
	speaker.unit_size = float(conf.get("loudness", 4.0))
	speaker.max_distance = float(conf.get("far", 60.0))
	speaker.pitch_scale = voice_pitch() * randf_range(0.97, 1.03)
	add_child(speaker)
	speaker.finished.connect(speaker.queue_free)
	speaker.play()
	return true


## What the pose asks of each part right now: part name -> its turn from rest (x, y, z).
## Mirrored when `flip` is set: left and right parts swap, and the turns to the side with them.
func pose_turns() -> Dictionary:
	var out: Dictionary = {}
	var own: Dictionary = def.get("poses", {})
	var asked: Dictionary = own.get(pose, shared_poses.get(pose, {})) if pose != "" else {}
	if under != "":
		asked = own.get(under, shared_poses.get(under, {})).merged(asked, true)
	for part_name in asked:
		var by = asked[part_name]
		var turn: Vector3 = Vector3(by[0], by[1], by[2]) if by is Array else Vector3(float(by), 0, 0)
		var part := str(part_name)
		if flip:
			if part.ends_with("_l"):
				part = part.trim_suffix("_l") + "_r"
			elif part.ends_with("_r"):
				part = part.trim_suffix("_r") + "_l"
			turn = Vector3(turn.x, -turn.y, -turn.z)
		out[part] = turn
	return out


## How far into its pose a part is: 0 at rest, 1 there. (1 for a part the pose does not move.)
func pose_reached(part_name: String) -> float:
	var to: Vector3 = pose_turns().get(part_name, Vector3.ZERO)
	if to.length() < 0.001:
		return 1.0
	return clampf(_pose_now.get(part_name, Vector3.ZERO).dot(to) / to.length_squared(), 0.0, 1.0)


## Put something in the figure's hand (a weapon's model), or empty the hand with null.
## The thing's own zero goes to the hand and its +Z is its front. While the figure stands
## the thing is kept level, pointing the way the figure faces; once the figure goes limp
## it hangs from the arm, and if the arm comes off it goes with the arm.
## The hand is on the part the figure file names in "holds", at that part's lower end;
## "hand": [x, y, z] in the file puts it somewhere else (in that part's own space).
## `turn`: a Basis makes the thing follow the arm instead: it is fixed in the hand, turned
## that way in the holding part's own space (a bat, a knife: a swing of the arm swings it).
## Returns false, and leaves the thing alone, if there is nothing to hold it with.
func hold(thing: Node3D, turn: Variant = null) -> bool:
	if is_instance_valid(held):
		if held.get_parent():
			held.get_parent().remove_child(held)
		held.queue_free()
	held = null
	if thing == null:
		return true
	var part: Node3D = parts.get(str(def.get("holds", "")))
	if part == null:
		return false
	held = thing
	part.add_child(thing)
	thing.position = hand()
	held_follows = turn is Basis
	thing.basis = turn if turn is Basis else Basis(Vector3.RIGHT, PI * 0.5)       # (a gun: along the hanging arm until a pose raises it)
	return true


## A shot just left what the figure holds: the aim jumps up by `amount` times three
## degrees and settles back.
func kick(amount: float = 1.0) -> void:
	_kick = 1.0
	_kick_by = deg_to_rad(3.0) * amount


## Where the hand is, in the holding part's own space.
func hand() -> Vector3:
	var spec: Array = def.get("hand", [])
	if spec.size() >= 3:
		return Vector3(spec[0], spec[1], spec[2])
	var mi := parts.get(str(def.get("holds", ""))) as MeshInstance3D
	if mi == null or mi.mesh == null:
		return Vector3.ZERO
	var box: AABB = mi.mesh.get_aabb()
	return Vector3(box.get_center().x, box.position.y + 0.055, box.get_center().z)


## Where a part sits on its parent when the figure is standing still: its joint and its angle.
func rest_of(part_name: String) -> Transform3D:
	var at: Vector3 = _rest_at.get(part_name, Vector3.ZERO)
	if limp and human != null:
		at = human.limp_rest.get(part_name, at)
	return Transform3D(Basis.from_euler(_rest.get(part_name, Vector3.ZERO)), at)


# --- parts that take hits and come off ---
#
# The figure file can describe each part:
#     "parts": { "head":      { "scale": 2.0, "health": 45, "fatal": true },
#                "forearm_l": { "scale": 0.7, "health": 30, "bleed": 3 },
#                "thigh_l":   { "scale": 0.7, "health": 50, "bleed": 6, "falls": true, "slow": 0.5 } }
#   scale   how much a hit here counts against the whole body (default 1)
#   health  damage this part takes before it comes off; leave out for a part that never does
#   fatal   losing it kills            falls  losing it puts a pedestrian on the ground for good
#   bleed   health lost per second once it is gone      slow  a player's speed is multiplied by this
# "holds": "forearm_r" names the part a weapon is held with. "blood": "#8a0a0a" is its colour.
# For a vehicle, "crash": {"front": ["bumper_f", "headlight_l", "bonnet"], "back": [...],
# "left": [...], "right": [...]} lists what a knock on each side goes through, in order.
# The figure only shows and measures. Who has lost what is decided by the host
# (core/npc.gd for pedestrians, core/combat.gd for players) and shared from there.

var lost: Array = []             # every part that is gone, including what hung from a cut part
var cuts: Array = []             # just the parts that were cut
<<<<<<< a0ce5b057
var opened: Array = []           # parts laid open, still on (open_part)
var pulped := false              # blown apart (pulp)
var broken: Array = []           # parts broken into chunks (break_part): the trunk of someone blown apart
var chunks_made: Dictionary = {} # part -> the chunks this machine made of it (0 for a part broken out of sight)
var loose: Array = []            # every loose piece this body shed on this machine: parts, chunks, paste (clear_loose)
=======
var gibbed := false              # a burst took the whole body apart (see blast() and gib()): nothing of it is left to see but the pieces

# A burst on a body. The figure's file says how much it takes:
#     "gib": { "harm": 200,        a burst that does this much at the middle of the body takes it
#                                  all apart: every limb flies, the rest is mist and chunks
#              "core": "torso",    the part that is the middle of the body
#              "limb_reach": 0.5,  short of that, a part comes off when the burst's harm at that
#                                  part, falling to nothing at this share of the burst's radius,
#                                  uses up the part's "health"
#              "body": 0.7,        the share of a burst's harm that comes off the body's health
#                                  when it leaves the body whole (as "scale" is for one part)
#              "mist": "#c8506a", "mist_amount": 90, "chunks": 12, "chunk_speed": [3, 9] }
# No "gib": a burst takes limbs but never the whole body.
static var last_blast: Array = []      # the newest burst on this machine: [when (ms), where, throw (m/s), radius]


## Works out what a burst at `at` does to this body, without changing anything you can see
## (as hit() does for one shot). `harm` is the burst's harm at its middle and `radius` where
## it reaches nothing. Returns {"severed": [part names], "gibbed", "fatal", "falls", "bleed",
## "scale" (what to multiply the burst's harm to the whole body by)}.
func blast(at: Vector3, harm: float, radius: float, wear: Dictionary, can_sever: bool = true) -> Dictionary:
	var conf: Dictionary = def.get("gib", {})
	var out := {"severed": [], "gibbed": false, "fatal": false, "falls": false, "bleed": 0.0, "scale": float(conf.get("body", 1.0))}
	if not can_sever or gibbed or not is_inside_tree() or radius <= 0.0:
		return out
	var specs: Dictionary = def.get("parts", {})
	var core: Node3D = parts.get(str(conf.get("core", "torso")))
	if conf.has("harm") and core != null and harm * clampf(1.0 - _middle_of(core).distance_to(at) / radius, 0.0, 1.0) >= float(conf["harm"]):
		out["gibbed"] = true
		out["fatal"] = true
		return out
	var reach := radius * float(conf.get("limb_reach", 0.5))
	var off: Array = []
	for part_name in parts:
		var spec: Dictionary = specs.get(part_name, {})
		if not spec.has("health"):
			continue
		var took: float = harm * clampf(1.0 - _middle_of(parts[part_name]).distance_to(at) / reach, 0.0, 1.0)
		if took <= 0.0:
			continue
		wear[part_name] = float(wear.get(part_name, 0.0)) + took
		if float(wear[part_name]) >= float(spec["health"]):
			off.append(part_name)
	for part_name in off:
		var hangs := false                 # (a forearm goes with its upper arm: one cut, not two)
		for other in off:
			hangs = hangs or (other != part_name and (parts[other] as Node).is_ancestor_of(parts[part_name]))
		if hangs:
			continue
		var spec: Dictionary = specs[part_name]
		out["severed"].append(part_name)
		out["fatal"] = out["fatal"] or bool(spec.get("fatal", false))
		out["falls"] = out["falls"] or bool(spec.get("falls", false))
		out["bleed"] += float(spec.get("bleed", 0.0))
	return out


func _middle_of(part: Node3D) -> Vector3:
	var mi := part as MeshInstance3D
	if mi != null and mi.mesh != null:
		return mi.global_transform * mi.mesh.get_aabb().get_center()
	return part.global_position


## The shove a burst that has only just gone off gives a loose piece at this point (zero
## if there has been none near in the last moment).
static func blast_kick(at: Vector3) -> Vector3:
	if last_blast.size() < 4 or Time.get_ticks_msec() - int(last_blast[0]) > 700:
		return Vector3.ZERO
	var from: Vector3 = last_blast[1]
	var gap := at.distance_to(from)
	if gap > float(last_blast[3]):
		return Vector3.ZERO
	var way: Vector3 = ((at - from) / gap if gap > 0.05 else Vector3.UP) + Vector3(randf_range(-0.35, 0.35), randf_range(0.3, 0.9), randf_range(-0.35, 0.35))
	return way.normalized() * float(last_blast[2]) * (1.0 - gap / float(last_blast[3])) * randf_range(0.6, 1.0)


## The whole body comes apart: every part that can come off does, as loose pieces; what is
## left of it is not seen again; and where it stood there is a cloud of mist and a scatter
## of chunks. `quiet`: just gone (for someone who joins afterwards).
func gib(quiet: bool = false) -> void:
	if gibbed:
		return
	gibbed = true
	var conf: Dictionary = def.get("gib", {})
	var core: Node3D = parts.get(str(conf.get("core", "torso")))
	var at: Vector3 = (_middle_of(core) if core != null else global_position + Vector3.UP * 0.9) if is_inside_tree() else Vector3.ZERO
	var specs: Dictionary = def.get("parts", {})
	for part_name in parts.keys():
		if parts.has(part_name) and (specs.get(part_name, {}) as Dictionary).has("health"):
			sever(str(part_name), quiet)
	visible = false
	if quiet or not is_inside_tree():
		return
	var scene: Node = get_tree().current_scene
	var blood := str(def.get("blood", "#8a0a0a"))
	var speeds: Array = conf.get("chunk_speed", [3.0, 9.0])
	for i in int(conf.get("chunks", 12)):
		var chunk := RigidBody3D.new()
		chunk.name = "Chunk"
		chunk.mass = 0.5
		chunk.collision_layer = 0
		chunk.collision_mask = 1
		var side := randf_range(0.07, 0.17)
		var bs := BoxShape3D.new()
		bs.size = Vector3(side, side * randf_range(0.5, 1.0), side * randf_range(0.6, 1.2))
		var shape := CollisionShape3D.new()
		shape.shape = bs
		chunk.add_child(shape)
		var mesh := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = bs.size
		mesh.mesh = bm
		mesh.material_override = Look.mat(Color.from_string(blood if blood != "" else "#555555", Color.DARK_RED).darkened(randf_range(0.0, 0.35)))
		chunk.add_child(mesh)
		scene.add_child(chunk)
		chunk.global_position = at + Vector3(randf_range(-0.25, 0.25), randf_range(-0.4, 0.4), randf_range(-0.25, 0.25))
		var way := Vector3(randf_range(-1, 1), randf_range(0.2, 1.2), randf_range(-1, 1)).normalized()
		chunk.linear_velocity = way * randf_range(float(speeds[0]), float(speeds[1])) + blast_kick(chunk.global_position) * 0.5
		chunk.angular_velocity = Vector3(randf_range(-12, 12), randf_range(-12, 12), randf_range(-12, 12))
		chunk.add_to_group("debris")
		chunk.set_meta("kicked", true)
		get_tree().create_timer(float(def.get("debris_time", 25.0))).timeout.connect(chunk.queue_free)
	if DisplayServer.get_name() == "headless" or blood == "":
		return
	# The mist: a cloud that hangs and thins, and a hard spray of drops through it.
	var mist := _blood(int(conf.get("mist_amount", 90)), 0.95, 5.5)
	mist.lifetime = 1.7
	mist.spread = 180.0
	mist.gravity = Vector3(0, -1.2, 0)
	mist.damping_min = 2.5
	mist.damping_max = 4.5
	mist.scale_amount_min = 1.5
	mist.scale_amount_max = 4.0
	var thin := Curve.new()
	thin.add_point(Vector2(0.0, 1.0))
	thin.add_point(Vector2(0.6, 0.8))
	thin.add_point(Vector2(1.0, 0.0))
	mist.scale_amount_curve = thin
	(mist.mesh as BoxMesh).material = Look.mat(str(conf.get("mist", "#c8506a")), {"unshaded": true})
	var spray := _blood(120, 1.0, 10.0)
	spray.spread = 180.0
	spray.lifetime = 1.2
	for cloud: CPUParticles3D in [mist, spray]:
		scene.add_child(cloud)
		cloud.global_position = at
		cloud.emitting = true
		get_tree().create_timer(3.0).timeout.connect(cloud.queue_free)
>>>>>>> 17dab80fc89131038feface810a1a9e888233cdf


## The part nearest a point in the world (where a shot landed), or "" if none are left.
## When several are about equally near (a door lies inside the box round the whole car),
## the smallest wins.
func part_at(at: Vector3) -> String:
	var found: Array = []         # [distance, volume, name]
	var best_d := INF
	for part_name in parts:
		var mi := parts[part_name] as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		var p: Vector3 = mi.global_transform.affine_inverse() * at
		var box: AABB = mi.mesh.get_aabb()
		var d := p.distance_to(p.clamp(box.position, box.end))
		found.append([d, box.get_volume(), part_name])
		best_d = minf(best_d, d)
	var best := ""
	var best_v := INF
	for f in found:
		if f[0] <= best_d + 0.02 and f[1] < best_v:
			best_v = f[1]
			best = f[2]
	return best


## Works out what a hit at a point does, without changing anything you can see.
## `wear` is the caller's record of damage per part (the figure adds to it).
## Returns {"part", "amount" (scaled for the whole body), "severed" (a part name or ""),
## "opened" (a part name or ""), "fatal", "falls", "bleed"}.
## `how` (from core/combat.gd, what the weapon's "wounds" allow; see there):
##     "blow": {}      this one shot's harm so far, per part (the same dictionary for every
##                     pellet of one blast): what opens a part is one blow, not wear
##     "opens": true   a part with "opens" in the figure file can be opened by this blow
## A part's entry in the figure file:
##     "torso": { "opens": { "at": 55, "bleed": 12, "fatal": true } }
##              one blow of this much harm to it (from a weapon that opens) lays it open
func hit(at: Vector3, amount: float, wear: Dictionary, can_sever: bool = true, how: Dictionary = {}) -> Dictionary:
	return hit_part(part_at(at), amount, wear, can_sever, how)


## The same, for a hit on a part you name.
func hit_part(part: String, amount: float, wear: Dictionary, can_sever: bool = true, how: Dictionary = {}) -> Dictionary:
	var spec: Dictionary = def.get("parts", {}).get(part, {})
	var out := {"part": part, "amount": amount * float(spec.get("scale", 1.0)), "severed": "", "opened": "", "fatal": false, "falls": false, "bleed": 0.0}
	if part == "" or not parts.has(part):
		return out
	wear[part] = float(wear.get(part, 0.0)) + amount
	var blow = how.get("blow")
	if blow is Dictionary:
		blow[part] = float(blow.get(part, 0.0)) + amount
	if can_sever and spec.has("health") and float(wear[part]) >= float(spec["health"]):
		out["severed"] = part
		out["fatal"] = bool(spec.get("fatal", false))
		out["falls"] = bool(spec.get("falls", false))
		out["bleed"] = float(spec.get("bleed", 0.0))
	elif can_sever and bool(how.get("opens", false)) and spec.get("opens") is Dictionary and not opened.has(part) \
			and blow is Dictionary and float(blow[part]) >= float(spec["opens"].get("at", 60.0)):
		out["opened"] = part
		out["fatal"] = bool(spec["opens"].get("fatal", false))
		out["bleed"] = float(spec["opens"].get("bleed", 0.0))
	return out


## The length a straight line (from `from`, along `way`) runs inside a part's box: how much
## of the body a bullet has to get through there. 0 if it misses the box.
func path_through(part: String, from: Vector3, way: Vector3) -> float:
	var mi := parts.get(part) as MeshInstance3D
	if mi == null or mi.mesh == null or way.length() < 0.0001:
		return 0.0
	var box: AABB = mi.mesh.get_aabb()
	var inv := mi.global_transform.affine_inverse()
	var a: Vector3 = inv * from
	var d: Vector3 = inv * (from + way.normalized()) - a      # (one world metre on: the box may be scaled)
	var t0 := -INF
	var t1 := INF
	for i in 3:
		if absf(d[i]) < 0.000001:
			if a[i] < box.position[i] or a[i] > box.end[i]:
				return 0.0
			continue
		var ta := (box.position[i] - a[i]) / d[i]
		var tb := (box.end[i] - a[i]) / d[i]
		t0 = maxf(t0, minf(ta, tb))
		t1 = minf(t1, maxf(ta, tb))
	if t1 < maxf(t0, 0.0):
		return 0.0
	return t1 - maxf(t0, 0.0)          # (world metres, since d is one world metre long)


## Lay a part open (a shotgun close up: see hit_part). It stays on, with a spray of blood and
## a gash drawn across it (core/wound_look.gd; drawn when quiet too, for a late joiner).
func open_part(part_name: String, quiet: bool = false) -> bool:
	if opened.has(part_name) or not parts.has(part_name):
		return false
	opened.append(part_name)
	var wl := WoundLook.of(self)
	if wl != null:
		wl.open(part_name)
	if not quiet and is_inside_tree() and DisplayServer.get_name() != "headless" and str(def.get("blood", "#8a0a0a")) != "":
		var burst := _blood(60, 0.95, 4.0)
		get_tree().current_scene.add_child(burst)
		burst.global_position = (parts[part_name] as Node3D).global_position
		burst.emitting = true
		get_tree().create_timer(2.0).timeout.connect(burst.queue_free)
	return true


## A bullet hole, in the part's own space so it moves with the part. `kind`: "in" (where a
## round went in), "out" (where one came out), "lodged" (went in and stayed). Kept on every
## machine (core/combat.gd tells them) and drawn on the part's skin (core/wound_look.gd).
## The oldest go first past WOUNDS_KEPT.
const WOUNDS_KEPT := 24
var wounds: Array = []           # [{"part", "at": Vector3 in the part's space, "kind"}]

func add_wound(part_name: String, at_world: Vector3, kind: String) -> bool:
	var part := parts.get(part_name) as Node3D
	if part == null:
		return false
	wounds.append({"part": part_name, "at": part.global_transform.affine_inverse() * at_world, "kind": kind})
	if wounds.size() > WOUNDS_KEPT:
		wounds.pop_front()
	var wl := WoundLook.of(self)
	if wl != null:
		wl.hole(wounds.back())
	return true


## Blown apart (a grenade at the feet): every part that can come off comes off, flung out
## from `from` at about `speed` m/s, every part that can be opened is, and every part with
## "breaks" in the figure file (the trunk) then breaks into chunks: chunks and paste.
## Returns how many parts came off. The chunks are dressed and small bits of paste flung
## with them by core/wound_look.gd.
func pulp(from: Vector3, speed: float = 9.0, quiet: bool = false) -> int:
	pulped = true
	for part_name in def.get("parts", {}):
		if def["parts"][part_name].get("opens") is Dictionary:
			open_part(str(part_name), true)
	var n := 0
	var names: Array = def.get("parts", {}).keys()
	names.reverse()                  # (the figure file lists a limb before what hangs from it: the shin comes off as its own chunk first)
	for part_name in names:
		if def["parts"][part_name].has("health") and parts.has(part_name):
			var piece := sever(str(part_name), quiet)
			n += 1
			if piece != null:
				var out: Vector3 = piece.global_position - from
				out = (out.normalized() if out.length() > 0.05 else Vector3.UP) + Vector3.UP * 0.6
				piece.linear_velocity = out.normalized() * speed * randf_range(0.6, 1.2)
	# The trunk last, the child before its parent (the torso hangs from the hips), so that each
	# breaks on its own and nothing is left standing. (walaby, v0.154: "The torso seems to stay
	# intact during a direct explosion": it had no "health", so nothing ever took it off.)
	var trunk: Array = names.filter(func(p): return def["parts"][p].get("breaks") is Dictionary and parts.has(p))
	trunk.sort_custom(func(a, b): return _depth(parts[a]) > _depth(parts[b]))
	for part_name in trunk:
		if parts.has(part_name):
			break_part(str(part_name), from, speed, quiet)
			n += 1
	var wl := WoundLook.of(self)
	if wl != null and not quiet:
		wl.paste(from, speed)
	return n


## How many nodes a part hangs below (the deepest breaks first).
func _depth(n: Node) -> int:
	var d := 0
	while n != null and n != self:
		n = n.get_parent()
		d += 1
	return d


## Break a part into loose chunks, flung out from `from` at about `speed` m/s. The figure
## file says how many: "torso": { "breaks": { "chunks": 4 } }. A part without "breaks" does
## not break. Whatever still hangs from it goes with it (in a pulp nothing does by then).
## It counts as cut (in `cuts` and `lost`, so it is not put back by set_lost) and is listed
## in `broken`. Seen on this machine only, like every loose piece. Returns the chunks made
## (0 when quiet, or out of the tree: the part just goes).
## The chunks are slices of the part's box in its own colour, given raw torn ends, lumps and
## a stub of bone by core/wound_look.gd.
func break_part(part_name: String, from: Vector3, speed: float = 9.0, quiet: bool = false) -> int:
	var spec = def.get("parts", {}).get(part_name, {}).get("breaks")
	var part: Node3D = parts.get(part_name)
	if not (spec is Dictionary) or part == null:
		return 0
	var n := maxi(1, int(spec.get("chunks", 3)))
	var joint := part.global_transform if is_inside_tree() else Transform3D.IDENTITY
	var box := _box_of(part)
	var grown := joint.basis.get_scale()
	var mat: Material = null
	var mi := part as MeshInstance3D
	if mi != null and mi.mesh != null and mi.mesh.get_surface_count() > 0:
		mat = mi.get_active_material(0)
	broken.append(part_name)
	sever(part_name, true)             # (off the figure, with whatever hangs from it, no piece of its own)
	if quiet or not is_inside_tree() or n <= 0:
		return 0
	# Slices across its longest side.
	var size := box.size * grown
	var axis := 0
	for i in 3:
		if size[i] > size[axis]:
			axis = i
	var slice := size
	slice[axis] = size[axis] / float(n)
	slice = slice.max(Vector3(0.05, 0.05, 0.05))
	var look := mat
	if look == null:
		var plain := StandardMaterial3D.new()
		plain.albedo_color = Color(str(def.get("blood", "#8a0a0a")) if str(def.get("blood", "")) != "" else "#8a0a0a")
		look = plain
	var made := 0
	var rot := joint.basis.orthonormalized()
	var wl := WoundLook.of(self)
	for k in n:
		var local := box.get_center() * grown
		local[axis] = box.position[axis] * grown[axis] + slice[axis] * (float(k) + 0.5)
		var piece := RigidBody3D.new()
		piece.name = "Chunk"
		piece.mass = float(def.get("debris_mass", 4.0))
		piece.collision_layer = 0          # nothing bumps into it...
		piece.collision_mask = 1           # ...but it lands on the ground and cars shove it
		var shape := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = slice
		shape.shape = bs
		piece.add_child(shape)
		var look_mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = slice
		look_mi.mesh = bm
		look_mi.material_override = look
		piece.add_child(look_mi)
		piece.set_meta("chunk_of", part_name)
		if wl != null:
			wl.dress_chunk(piece, axis, slice)
		if str(def.get("blood", "#8a0a0a")) != "":
			piece.set_meta("blood", true)        # (core/blood.gd splashes where it lands)
		get_tree().current_scene.add_child(piece)
		loose.append(piece)
		piece.global_transform = Transform3D(rot, joint.origin + rot * local)
		var out: Vector3 = piece.global_position - from
		out = (out.normalized() if out.length() > 0.05 else Vector3.UP) + Vector3.UP * 0.6
		piece.linear_velocity = out.normalized() * speed * randf_range(0.6, 1.2) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1))
		piece.angular_velocity = Vector3(randf_range(-8, 8), randf_range(-8, 8), randf_range(-8, 8))
		piece.add_to_group("debris")
		get_tree().create_timer(float(def.get("debris_time", 25.0))).timeout.connect(piece.queue_free)
		made += 1
	chunks_made[part_name] = made
	return made


## Make the figure match a list of cut parts. New cuts come off as loose pieces with
## blood; `quiet` just removes them (for someone who joins after it happened).
## Returns false if the list asks for a part back: build a new figure for that.
func set_lost(names: Array, quiet: bool = false) -> bool:
	if gibbed and not names.has("gib"):
		return false
	for part_name in cuts:
		if not names.has(part_name) and not gibbed:
			return false
	for part_name in names:
<<<<<<< a0ce5b057
		if not cuts.has(part_name):
			if def.get("parts", {}).get(part_name, {}).get("breaks") is Dictionary:
				break_part(str(part_name), global_position + Vector3.UP * 0.2 if is_inside_tree() else Vector3.ZERO, 9.0, quiet)      # (a trunk only ever comes off in pieces)
			else:
				sever(str(part_name), quiet)
=======
		if str(part_name) == "gib":       # the whole body, apart (see gib())
			gib(quiet)
		elif not cuts.has(part_name):
			sever(str(part_name), quiet)
>>>>>>> 17dab80fc89131038feface810a1a9e888233cdf
	return true


## Can it still hold a weapon?
func can_hold() -> bool:
	return not lost.has(str(def.get("holds", "")))


## How much of its speed is left, given what has been cut.
func speed_factor() -> float:
	var f := 1.0
	for part_name in cuts:
		f *= float(def.get("parts", {}).get(part_name, {}).get("slow", 1.0))
	return f


## Take a part off. It and everything hanging from it leave the figure and drop as one
## loose piece (seen on this machine only: debris is not worth sending over the network).
## Returns the loose piece, or null.
func sever(part_name: String, quiet: bool = false) -> RigidBody3D:
	var part: Node3D = parts.get(part_name)
	if part == null:
		return null
	cuts.append(part_name)
	var names: Array = []
	for n in [part] + part.find_children("*", "Node3D", true, false):
		if parts.has(str(n.name)):         # (not hair, hats or stump caps: they just go with it)
			parts.erase(str(n.name))
			lost.append(str(n.name))
			names.append(str(n.name))
	if is_instance_valid(held) and part.is_ancestor_of(held):
		held = null                        # what the hand held goes with the arm
	var stump: Node3D = part.get_parent()
	var joint := part.global_transform if is_inside_tree() else Transform3D.IDENTITY
	var stump_at := part.position
	# The body as drawn (core/human_rig.gd): what comes off is that skin, from where it was drawn.
	var skin: Skeleton3D = null
	if human != null:
		if is_inside_tree() and human.JOINT_OF.has(part_name):
			joint = human.joint_of(part_name)
		skin = human.cut(part_name, names, part, not quiet and is_inside_tree())
	if human == null or human.blocks_again:
		_cap_stump(part_name, part, stump)
	if is_glass(part_name) and not quiet and is_inside_tree():      # glass does not drop off as a panel: it bursts
		_burst(part.global_transform, _box_of(part))
		stump.remove_child(part)
		part.queue_free()
		return null
	stump.remove_child(part)
	if quiet or not is_inside_tree():
		part.queue_free()
		return null

	# The loose piece: a box the size of what came off.
	var piece := RigidBody3D.new()
	piece.name = "Debris"
	piece.mass = float(def.get("debris_mass", 4.0))
	piece.collision_layer = 0          # nothing bumps into it...
	piece.collision_mask = 1           # ...but it lands on the ground and cars shove it
	# A physics body cannot be stretched, so the piece itself is plain and the part inside
	# it keeps this figure's size.
	var grown := joint.basis.get_scale()
	var box := _box_of(part)
	if skin != null:
		skin.transform = joint.orthonormalized().affine_inverse() * human.global_transform
		box = skin.transform * (skin.get_meta("box") as AABB)
		box = AABB(box.position / grown, box.size / grown)
		piece.add_child(skin)
	var shape := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = (box.size * grown).max(Vector3(0.06, 0.06, 0.06))
	shape.shape = bs
	shape.position = box.get_center() * grown
	piece.add_child(shape)
	part.transform = Transform3D(Basis.from_scale(grown), Vector3.ZERO)
	piece.add_child(part)
	get_tree().current_scene.add_child(piece)
	loose.append(piece)
	piece.global_transform = joint.orthonormalized()
	preload("res://core/foley.gd").watch(piece, "limb")      # heard as it meets the ground, quieter than a body (card S01)
	var out := (joint.origin - global_position) * Vector3(1, 0, 1)
	piece.linear_velocity = out.normalized() * randf_range(1.0, 2.5) + Vector3(randf_range(-0.6, 0.6), randf_range(2.0, 3.5), randf_range(-0.6, 0.6))
	piece.angular_velocity = Vector3(randf_range(-6, 6), randf_range(-6, 6), randf_range(-6, 6))
	# A burst took it off: it is thrown from the burst. (If word of the burst comes after
	# the cut, on a guest, core/combat.gd throws it then.)
	var kick := blast_kick(joint.origin)
	piece.linear_velocity += kick
	piece.set_meta("born", Time.get_ticks_msec())
	piece.set_meta("kicked", kick != Vector3.ZERO)
	piece.add_to_group("debris")
	if str(def.get("blood", "#8a0a0a")) != "":
		piece.set_meta("blood", true)            # (core/blood.gd splashes where it lands)
	if def.get("twitch") is Array and (def["twitch"] as Array).size() >= 2:
		_twitch(piece, float(def["twitch"][0]), float(def["twitch"][1]))     # (a robot's part keeps moving: core/robot.gd)
	get_tree().create_timer(float(def.get("debris_time", 25.0))).timeout.connect(piece.queue_free)

	if DisplayServer.get_name() != "headless" and str(def.get("blood", "#8a0a0a")) != "":      # "blood": "" for things that do not bleed
		var burst := _blood(40, 0.9, 3.2)
		get_tree().current_scene.add_child(burst)
		burst.global_position = joint.origin
		burst.emitting = true
		get_tree().create_timer(2.0).timeout.connect(burst.queue_free)
		var drip := _blood(14, 0.0, 1.0)             # the stump keeps dripping for a while
		drip.one_shot = false
		if human != null and human.stumps.has(part_name):
			stump = human.stumps[part_name]
			stump_at = human.stump_end(part_name)[0]
		stump.add_child(drip)
		drip.position = stump_at
		drip.emitting = true
		get_tree().create_timer(6.0).timeout.connect(drip.queue_free)      # (not a lambda holding the drip: the stump can be cleared first, when the body is made whole)
	return piece


## Take away the loose pieces this body shed, wherever they lie: its owner has a whole body
## again (core/player.gd, _build_body). The pieces belong to the world, not to the figure, and
## last "debris_time" seconds, so nothing else takes them when the figure goes. Returns how many went.
func clear_loose() -> int:
	var n := 0
	for piece in loose:
		if is_instance_valid(piece) and not piece.is_queued_for_deletion():
			piece.queue_free()
			n += 1
	loose.clear()
	return n


## The raw ends where a part came off: a plate in the colour of blood on the stump and
## another on the piece. A part's entry in the figure file can say where the stump's goes
## when the joint is not at the end of what it hung from (an arm hangs beside the chest):
##     "upper_arm_l": { ..., "stump": [x, y, z, size_x, size_y, size_z] }   in the parent part's own space
## Things that do not bleed ("blood": "") get none.
func _cap_stump(part_name: String, part: Node3D, stump: Node3D) -> void:
	var blood := str(def.get("blood", "#8a0a0a"))
	var mi := part as MeshInstance3D
	if blood == "" or mi == null or mi.mesh == null:
		return
	var box: AABB = mi.mesh.get_aabb()                # in the part's own space: its joint is at zero
	var up: bool = box.end.y > -box.position.y        # does it point up from its joint (a head) or hang down?
	var across := Vector3(box.size.x * 0.92, 0.03, box.size.z * 0.92)
	var middle := Vector3(box.get_center().x, 0.0, box.get_center().z)
	var mat := Look.mat(blood)
	# On the piece: flat against the end that was joined.
	var own := MeshInstance3D.new()
	own.name = "Stump"
	var own_box := BoxMesh.new()
	own_box.size = across
	own.mesh = own_box
	own.material_override = mat
	own.position = middle + Vector3(0, (box.position.y if up else box.end.y), 0)
	part.add_child(own, true)                         # (a readable name: a second "Stump" on one part is "Stump2")
	# On what is left: where the file says, or at the end of the parent nearest the joint.
	var left := MeshInstance3D.new()
	left.name = "Stump"
	var left_box := BoxMesh.new()
	left.mesh = left_box
	left.material_override = mat
	var spec: Array = def.get("parts", {}).get(part_name, {}).get("stump", [])
	if spec.size() >= 6:
		left.position = Vector3(spec[0], spec[1], spec[2])
		left_box.size = Vector3(spec[3], spec[4], spec[5])
	else:
		left_box.size = across
		var at: Vector3 = part.position + part.basis * middle
		var parent_mesh := stump as MeshInstance3D
		if parent_mesh and parent_mesh.mesh:
			var pb: AABB = parent_mesh.mesh.get_aabb()
			at.y = maxf(at.y, pb.end.y) if up else minf(at.y, pb.position.y)
		left.position = at
	stump.add_child(left, true)


func _box_of(root: Node3D) -> AABB:
	var box := AABB()
	var first := true
	for n in [root] + root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		var rel: Transform3D = Transform3D.IDENTITY
		var walk: Node3D = mi
		while walk != root:
			rel = walk.transform * rel
			walk = walk.get_parent()
		var b: AABB = rel * mi.mesh.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box


func _blood(amount: int, burst: float, speed: float) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = amount
	p.lifetime = 0.9
	p.one_shot = true
	p.explosiveness = burst
	p.emitting = false
	p.local_coords = false
	var drop := BoxMesh.new()
	drop.size = Vector3(0.06, 0.06, 0.06)
	drop.material = Look.mat(def.get("blood", "#8a0a0a"), {"rough": 0.35})      # (lit: drawn unshaded it glowed red in the dark, pool P85)
	p.mesh = drop
	p.direction = Vector3.UP
	p.spread = 70.0
	p.initial_velocity_min = speed * 0.4
	p.initial_velocity_max = speed
	p.gravity = Vector3(0, -9.0, 0)
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.3
	return p

# --- damage that shows on a part that is still there: a car's panels and glass ---
#
# A figure file can say:
#     "parts": { "windscreen": { "health": 40, "glass": true } }
#                              a part that is all glass: it does not drop off as a panel, it
#                              bursts into pieces (and before that it can be cracked: crack())
#     "dent_depth": 0.05       metres a panel's skin is pushed in, per stage (set_dent)
#     "glass_sound": "sounds/glass.wav", "glass_gain_db": -3
# Glass is whatever in the model has the material called "glass": a door's pane as well as
# a windscreen. All of this is for looks: the caller decides when (see core/vehicle.gd).

var dented: Dictionary = {}          # part -> stage shown (1, 2)
var cracked: Dictionary = {}         # glass parts shown cracked
var paneless: Dictionary = {}        # parts whose glass has been broken out of them
var shattered := 0                   # panes burst on this machine (for tests)
var _cracked_mat: Material
var _no_glass: ShaderMaterial


func is_glass(part_name: String) -> bool:
	return bool(def.get("parts", {}).get(part_name, {}).get("glass", false))


## The meshes that are this part's own: not those of the parts that hang from it.
func _own_meshes(part: Node3D) -> Array:
	var out: Array = []
	for n in [part] + part.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		var walk: Node = mi
		while walk != part and not parts.has(str(walk.name)):
			walk = walk.get_parent()
		if walk == part:
			out.append(mi)
	return out


## Every glass surface of a part's own meshes: [[mesh instance, surface], ...].
func glass_of(part_name: String) -> Array:
	var out: Array = []
	var part: Node3D = parts.get(part_name)
	var glass = roles.get("glass")
	if part == null or glass == null:
		return out
	for mi: MeshInstance3D in _own_meshes(part):
		for i in mi.mesh.get_surface_count():
			var now: Material = mi.get_surface_override_material(i)
			if now == glass or (now != null and now == _cracked_mat):
				out.append([mi, i])
	return out


## Push a panel's skin in: stage 1 a dent, 2 crumpled, 0 as new. Every corner of the mesh
## moves towards the middle of the body by its own share of the depth, the same share
## whatever the stage and on every machine, so a deeper dent is the same dent, deeper.
func set_dent(part_name: String, stage: int) -> bool:
	var part: Node3D = parts.get(part_name)
	if part == null or int(dented.get(part_name, 0)) == stage:
		return false
	dented[part_name] = stage
	var depth: float = float(def.get("dent_depth", 0.05)) * stage
	var seed := float(part_name.hash() % 1000)
	for mi: MeshInstance3D in _own_meshes(part):
		if not mi.has_meta("whole"):
			mi.set_meta("whole", mi.mesh)
		var src: Mesh = mi.get_meta("whole")
		if stage <= 0:
			mi.mesh = src
			continue
		# The middle of the body (a little above the floor), as this mesh sees it.
		var to_figure := Transform3D.IDENTITY
		var walk: Node3D = mi
		while walk != self and walk != null:
			to_figure = walk.transform * to_figure
			walk = walk.get_parent() as Node3D
		var middle: Vector3 = to_figure.affine_inverse() * Vector3(0, 0.75, 0)
		if walk != self and is_inside_tree():      # a mesh not under the figure (a car's wheel rides on its VehicleWheel3D): the walk passed the figure by, so from the world (item 489)
			middle = mi.global_transform.affine_inverse() * (global_transform * Vector3(0, 0.75, 0))
		var kept: Array = []
		for i in src.get_surface_count():
			kept.append(mi.get_surface_override_material(i))
		var bent := ArrayMesh.new()
		for i in src.get_surface_count():
			var arrays: Array = src.surface_get_arrays(i)
			var kind: int = src.surface_get_primitive_type(i) if src is ArrayMesh else Mesh.PRIMITIVE_TRIANGLES     # (a primitive mesh, a motorboat's cylinder, has no such question: it is triangles; item 190's check found it)
			var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			for k in verts.size():
				var v := verts[k]
				var cell := Vector3(roundf(v.x * 40.0), roundf(v.y * 40.0), roundf(v.z * 40.0))      # corners that meet move together
				var share := absf(sin(cell.dot(Vector3(12.9898, 78.233, 37.719)) + seed) * 43758.5453)
				share -= floorf(share)
				var inward := (middle - v)
				inward.y *= 0.35
				verts[k] = v + inward.normalized() * depth * (share * 1.5 - 0.25)
			arrays[Mesh.ARRAY_VERTEX] = verts
			# Each face is lit by the way it now faces, or a dent would not show.
			var normals = arrays[Mesh.ARRAY_NORMAL]
			if normals != null and kind == Mesh.PRIMITIVE_TRIANGLES:
				var index = arrays[Mesh.ARRAY_INDEX]
				var corners: int = index.size() if index != null else verts.size()
				for t in range(0, corners - 2, 3):
					var a: int = index[t] if index != null else t
					var b: int = index[t + 1] if index != null else t + 1
					var c: int = index[t + 2] if index != null else t + 2
					var face := (verts[c] - verts[a]).cross(verts[b] - verts[a])
					if face.length_squared() < 1e-12:
						continue
					face = face.normalized()
					if face.dot(normals[a] + normals[b] + normals[c]) < 0.0:
						face = -face
					for k in [a, b, c]:
						normals[k] = (normals[k] * 0.35 + face * 0.65).normalized()
				arrays[Mesh.ARRAY_NORMAL] = normals
			bent.add_surface_from_arrays(kind, arrays)
		mi.mesh = bent
		for i in kept.size():
			mi.set_surface_override_material(i, kept[i])
	return true


## A glass part shows cracks (crazed, no longer clear) without yet giving way.
func crack(part_name: String) -> bool:
	if cracked.has(part_name) or not parts.has(part_name):
		return false
	var panes := glass_of(part_name)
	if panes.is_empty():
		return false
	if _cracked_mat == null:
		_cracked_mat = _crazed()
	for pane in panes:
		pane[0].set_surface_override_material(pane[1], _cracked_mat)
	cracked[part_name] = true
	return true


## Glass with cracks across it: the pane's own colour, and a web of white lines laid over
## it from three sides (so it needs nothing from the model). One picture, drawn once.
static var _crack_picture: ImageTexture
static var _crack_shader: Shader

func _crazed() -> Material:
	if _crack_picture == null:
		var img := Image.create(256, 256, false, Image.FORMAT_RGBA8)
		img.fill(Color(0.8, 0.88, 0.92, 0.42))
		var rng := RandomNumberGenerator.new()
		rng.seed = 7
		for hit in 3:                                     # three blows, each a star of cracks with rings between them
			var at := Vector2(rng.randf_range(40, 216), rng.randf_range(40, 216))
			var spokes := rng.randi_range(9, 13)
			for k in spokes:
				var way := Vector2.from_angle(TAU * k / spokes + rng.randf_range(-0.2, 0.2))
				var p := at
				for step in int(rng.randf_range(90, 220)):
					way = way.rotated(rng.randf_range(-0.07, 0.07))
					p += way
					img.set_pixel(posmod(int(p.x), 256), posmod(int(p.y), 256), Color(1, 1, 1, 0.95))
					if step < 60:                     # thicker near the blow
						img.set_pixel(posmod(int(p.x) + 1, 256), posmod(int(p.y), 256), Color(1, 1, 1, 0.95))
			for ring in 4:
				var radius := 10.0 + ring * rng.randf_range(11.0, 16.0)
				var from := rng.randf() * TAU
				for step in int(radius * 4.0):
					var p := at + Vector2.from_angle(from + step / radius * 0.6) * (radius + sin(step * 0.4) * 1.5)
					img.set_pixel(posmod(int(p.x), 256), posmod(int(p.y), 256), Color(1, 1, 1, 0.9))
			for dx in range(-3, 4):
				for dy in range(-3, 4):
					img.set_pixel(posmod(int(at.x) + dx, 256), posmod(int(at.y) + dy, 256), Color(1, 1, 1, 1))
		img.generate_mipmaps()
		_crack_picture = ImageTexture.create_from_image(img)
	if _crack_shader == null:      # the game's own surface shader (core/look.gd), with the picture laid over it by where the glass is on the model
		var code: String = Look.SURFACE
		code = code.replace("//@mode", "render_mode cull_disabled;
uniform sampler2D cracks : filter_linear_mipmap, repeat_enable;
varying vec3 oc_at;
varying vec3 oc_facing;")
		code = code.replace("//@snap", "oc_at = VERTEX;
	oc_facing = abs(NORMAL);
	//@snap")
		code = code.replace("//@alpha", "vec2 oc_uv = oc_facing.y > 0.75 ? oc_at.xz : (oc_facing.x > oc_facing.z ? oc_at.zy : oc_at.xy);
	vec4 oc_crack = texture(cracks, oc_uv * 1.1);
	ALBEDO = oc_crack.rgb;
	ALPHA = oc_crack.a;")
		_crack_shader = Shader.new()
		_crack_shader.code = Look.with_snap(code)
	var m := ShaderMaterial.new()
	m.shader = _crack_shader
	m.set_shader_parameter("cracks", _crack_picture)
	m.set_shader_parameter("rough", 0.5)
	return m


## The glass in a part bursts out of it; the part stays (a door keeps its skin). Quiet = it
## is simply gone (someone who joined afterwards). False if it has none left.
func break_glass(part_name: String, quiet: bool = false) -> bool:
	if paneless.has(part_name):
		return false
	var panes := glass_of(part_name)
	if panes.is_empty():
		return false
	paneless[part_name] = true
	if _no_glass == null:
		_no_glass = Look.mat(Color(0, 0, 0, 0.0), {"unshaded": true})
	for pane in panes:
		var mi: MeshInstance3D = pane[0]
		if not quiet and is_inside_tree():
			_burst(mi.global_transform, _surface_box(mi.mesh, pane[1]))
		mi.set_surface_override_material(pane[1], _no_glass)
	return true


func _surface_box(mesh: Mesh, surface: int) -> AABB:
	var verts: PackedVector3Array = mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
	if verts.is_empty():
		return mesh.get_aabb()
	var box := AABB(verts[0], Vector3.ZERO)
	for v in verts:
		box = box.expand(v)
	return box


## A pane's worth of pieces flying from where it was (`box` in the space `xform` gives), and the sound of it.
func _burst(xform: Transform3D, box: AABB) -> void:
	shattered += 1
	var at: Vector3 = xform * box.get_center()
	var file := str(def.get("glass_sound", ""))
	var sound: AudioStream = Mods.sound(mod_dir.path_join(file)) if file != "" else null
	if sound != null:
		var voice := AudioStreamPlayer3D.new()
		voice.stream = sound
		voice.volume_db = float(def.get("glass_gain_db", -3.0))
		voice.unit_size = 8.0
		voice.max_distance = 70.0
		voice.pitch_scale = randf_range(0.92, 1.1)
		voice.bus = "Crashes"
		get_tree().current_scene.add_child(voice)
		voice.global_position = at
		voice.play()
		voice.finished.connect(voice.queue_free)
	if DisplayServer.get_name() == "headless":
		return
	var bits := CPUParticles3D.new()
	bits.one_shot = true
	bits.emitting = false
	bits.amount = clampi(int(box.size.length() * 34.0), 12, 60)
	bits.lifetime = 1.3
	bits.explosiveness = 1.0
	bits.local_coords = false
	bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	bits.emission_box_extents = (box.size * xform.basis.get_scale() * 0.5).max(Vector3(0.02, 0.02, 0.02))
	var piece := PrismMesh.new()                    # a thin three-cornered sliver
	piece.size = Vector3(0.09, 0.11, 0.006)
	var glass = roles.get("glass")
	piece.material = glass if glass != null else Look.mat(Color(0.56, 0.7, 0.78), {"rough": 0.1})
	bits.mesh = piece
	var out := (at - global_position) * Vector3(1, 0, 1)
	bits.direction = (out.normalized() if out.length() > 0.05 else Vector3.UP) + Vector3.UP * 0.3
	bits.spread = 55.0
	bits.initial_velocity_min = 0.6
	bits.initial_velocity_max = 3.4
	bits.gravity = Vector3(0, -9.8, 0)
	bits.angle_min = 0.0
	bits.angle_max = 360.0
	bits.angular_velocity_min = -400.0
	bits.angular_velocity_max = 400.0
	bits.scale_amount_min = 0.35
	bits.scale_amount_max = 1.3
	get_tree().current_scene.add_child(bits)
	bits.global_transform = Transform3D(xform.basis.orthonormalized(), at)
	bits.emitting = true
	get_tree().create_timer(2.0).timeout.connect(bits.queue_free)


## A part that came off keeps twitching for `secs`, a kick of `kick` every few tenths of a second
## (a robot's: "twitch" in the figure's file, set by core/robot.gd). Every machine, as the part is.
func _twitch(piece: RigidBody3D, secs: float, kick: float) -> void:
	var t := Timer.new()
	t.wait_time = 0.25
	t.autostart = true
	piece.add_child(t)
	var left := [secs]
	t.timeout.connect(func():
		left[0] -= t.wait_time
		if left[0] <= 0.0:
			t.queue_free()
			return
		piece.set_meta("twitches", int(piece.get_meta("twitches", 0)) + 1)
		piece.apply_torque_impulse(Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * kick * piece.mass * 0.05)
		piece.apply_central_impulse(Vector3.UP * kick * piece.mass * 0.4))
