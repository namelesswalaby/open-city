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
##       "limp": { "head": { "swing": 35 }, ... } }          which parts go limp, and their joints (see core/limp.gd)
## The model's parts are separate objects with their origins at the joints
## (see art/MODELLING.md), which is all the animation needs: no skeleton, no keyframes.
##
##     const Figure := preload("res://core/figure.gd")
##     var f := Figure.new()
##     if f.build("base:person", {"shirt": Color.RED}):    # role -> colour
##     f.build("base:person", colors, {"pick": 1234, "size": Vector3(1.1, 1.05, 1.05)})
##         pick: any whole number; the same number picks the same variants on every machine
##         size: wider (x) and taller (y and z, which must match so swinging limbs keep their shape)
##         add_child(f)
##     else:
##         f.free()

const Look := preload("res://core/look.gd")
const KICK_TIME := 0.16          # seconds for a shot's kick to settle

var def: Dictionary = {}
var parts: Dictionary = {}       # part name -> Node3D
var roles: Dictionary = {}       # role name -> ShaderMaterial (one per role, shared by its parts)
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
var _last := Vector3.INF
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
	# Nothing to animate (a car): no need to run every frame.
	set_process(not (def.get("swing", {}).is_empty() and def.get("knees", {}).is_empty() and def.get("poses", {}).is_empty() and def.get("flinch", {}).is_empty()))
	return true


func _process(delta: float) -> void:
	if parts.is_empty() or DisplayServer.get_name() == "headless" or not is_visible_in_tree():
		return
	if limp:                      # lying loose: physics has the limbs
		_last = Vector3.INF
		speed = 0.0
		_flinch_t = -1.0
		return
	# The figure works out its own speed from how far it moved, so it needs nothing
	# from the network: wherever the body goes, on any machine, the legs follow.
	var now := global_position
	var step := Vector3.ZERO if _last == Vector3.INF else now - _last
	_last = now
	step.y = 0.0
	var v := step.length() / maxf(delta, 0.001)
	if v > 30.0:                  # a teleport, not a stride
		v = 0.0
	speed = lerpf(speed, v, minf(1.0, delta * 10.0))
	_phase = fmod(_phase + v * delta / float(def.get("stride", 0.75)) * PI, TAU)
	_stroke = fmod(_stroke + v * delta / float(def.get("stride", 0.75)) * PI, TAU * 100.0)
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
	var asked: Dictionary = def.get("poses", {}).get(pose, {})
	if under != "":
		asked = def.get("poses", {}).get(under, {}).merged(asked, true)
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
	return Transform3D(Basis.from_euler(_rest.get(part_name, Vector3.ZERO)), _rest_at.get(part_name, Vector3.ZERO))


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
## "fatal", "falls", "bleed"}.
func hit(at: Vector3, amount: float, wear: Dictionary, can_sever: bool = true) -> Dictionary:
	return hit_part(part_at(at), amount, wear, can_sever)


## The same, for a hit on a part you name.
func hit_part(part: String, amount: float, wear: Dictionary, can_sever: bool = true) -> Dictionary:
	var spec: Dictionary = def.get("parts", {}).get(part, {})
	var out := {"part": part, "amount": amount * float(spec.get("scale", 1.0)), "severed": "", "fatal": false, "falls": false, "bleed": 0.0}
	if part == "" or not parts.has(part):
		return out
	wear[part] = float(wear.get(part, 0.0)) + amount
	if can_sever and spec.has("health") and float(wear[part]) >= float(spec["health"]):
		out["severed"] = part
		out["fatal"] = bool(spec.get("fatal", false))
		out["falls"] = bool(spec.get("falls", false))
		out["bleed"] = float(spec.get("bleed", 0.0))
	return out


## Make the figure match a list of cut parts. New cuts come off as loose pieces with
## blood; `quiet` just removes them (for someone who joins after it happened).
## Returns false if the list asks for a part back: build a new figure for that.
func set_lost(names: Array, quiet: bool = false) -> bool:
	for part_name in cuts:
		if not names.has(part_name):
			return false
	for part_name in names:
		if not cuts.has(part_name):
			sever(str(part_name), quiet)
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
	for n in [part] + part.find_children("*", "Node3D", true, false):
		if parts.has(str(n.name)):         # (not hair, hats or stump caps: they just go with it)
			parts.erase(str(n.name))
			lost.append(str(n.name))
	if is_instance_valid(held) and part.is_ancestor_of(held):
		held = null                        # what the hand held goes with the arm
	var stump: Node3D = part.get_parent()
	var joint := part.global_transform if is_inside_tree() else Transform3D.IDENTITY
	var stump_at := part.position
	_cap_stump(part_name, part, stump)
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
	var shape := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = (box.size * grown).max(Vector3(0.06, 0.06, 0.06))
	shape.shape = bs
	shape.position = box.get_center() * grown
	piece.add_child(shape)
	part.transform = Transform3D(Basis.from_scale(grown), Vector3.ZERO)
	piece.add_child(part)
	get_tree().current_scene.add_child(piece)
	piece.global_transform = joint.orthonormalized()
	var out := (joint.origin - global_position) * Vector3(1, 0, 1)
	piece.linear_velocity = out.normalized() * randf_range(1.0, 2.5) + Vector3(randf_range(-0.6, 0.6), randf_range(2.0, 3.5), randf_range(-0.6, 0.6))
	piece.angular_velocity = Vector3(randf_range(-6, 6), randf_range(-6, 6), randf_range(-6, 6))
	piece.add_to_group("debris")
	get_tree().create_timer(float(def.get("debris_time", 25.0))).timeout.connect(piece.queue_free)

	if DisplayServer.get_name() != "headless" and str(def.get("blood", "#8a0a0a")) != "":      # "blood": "" for things that do not bleed
		var burst := _blood(40, 0.9, 3.2)
		get_tree().current_scene.add_child(burst)
		burst.global_position = joint.origin
		burst.emitting = true
		get_tree().create_timer(2.0).timeout.connect(burst.queue_free)
		var drip := _blood(14, 0.0, 1.0)             # the stump keeps dripping for a while
		drip.one_shot = false
		stump.add_child(drip)
		drip.position = stump_at
		drip.emitting = true
		get_tree().create_timer(6.0).timeout.connect(drip.queue_free)      # (not a lambda holding the drip: the stump can be cleared first, when the body is made whole)
	return piece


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
	part.add_child(own)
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
	stump.add_child(left)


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
	drop.material = Look.mat(def.get("blood", "#8a0a0a"), {"unshaded": true})
	p.mesh = drop
	p.direction = Vector3.UP
	p.spread = 70.0
	p.initial_velocity_min = speed * 0.4
	p.initial_velocity_max = speed
	p.gravity = Vector3(0, -9.0, 0)
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.3
	return p
