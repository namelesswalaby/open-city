extends RefCounted
## Recorded moves for people (mods/<mod>/animations/<name>.json, written by tools/move_from_glb.py), posed on
## core/human_rig.gd's nineteen bones. A move holds turns, and the hips' place in leg lengths, so each
## person keeps their own arms, legs and shoulders. Drawing only: nothing here moves the body itself.
##
## The figure's file says who does which ("moves", mods/base/figures/person.json; what each key means is in
## mods/base/animations/README.md). Which move somebody is in follows from their shared `pose`, their own number and
## whether they stand still, all known on every machine, so a guest sees the host's people do it and nothing new is sent.
## Over the rig's own standing or walking body: the feet stay the rig's, on the ground. A blow, a gun, a fall,
## something in the hand or any other pose ends it at once (human_rig.gd draw()).
const SIDES := ["_l", "_r"]
const MOUTH := Vector3(0, 0.052, 0.09)     # between the lips, from the head's joint
const ANKLE := 0.08
const TOE := Vector3(0, -0.08, 0.19)          # from the ankle, as the rig rolls a shoe
const HEEL := Vector3(0, -0.08, -0.08)
const PHASES := 128              # a walk is worked out once at so many places in a stride, for everybody
const ARM := [6, 13]              # where core/human_geometry.gd's BONES have upper_l and upper_r; the forearm and the hand follow
const BONES := ["hips", "waist", "chest", "head", "upper_l", "fore_l", "hand_l", "upper_r", "fore_r", "hand_r",
	"thigh_l", "shin_l", "shoe_l", "thigh_r", "shin_r", "shoe_r"]
## The furthest a bone may turn from the one it hangs on, in degrees. A move past one is refused by name.
const LIMITS := {"waist": ["hips", 75.0], "chest": ["waist", 60.0], "head": ["chest", 100.0],
	"fore_l": ["upper_l", 170.0], "fore_r": ["upper_r", 170.0], "hand_l": ["fore_l", 115.0], "hand_r": ["fore_r", 115.0],
	"shin_l": ["thigh_l", 165.0], "shin_r": ["thigh_r", 165.0], "shoe_l": ["shin_l", 100.0], "shoe_r": ["shin_r", 100.0]}
static var kept := {}             # path -> the move, or {} where there is none or it was refused
static var refused := {}          # path -> why
static var off := "--moves-off" in OS.get_cmdline_user_args()      # the game without them, to see and time the difference
static var told := NAN            # tests only: the city's clock, as told
static var _now := NAN           # the city's clock this frame, looked up once for everybody
static var _now_frame := -1
static var broke := ""            # made faults, tests only (tools/check_npc_anim_clips.gd --break=)

var name := ""                    # the move they are in ("" for none), still set while it fades out
var weight := 0.0                 # 0 to 1: how far into it they are
var time := 0.0                   # seconds since it began
var _pose := ""                   # the pose they were last drawn in
var still := 0.0                  # seconds they have stood with nothing to do
var phone: MeshInstance3D
var _asked := ""             # a move done once because of something they said (said()), and how long it has left
var _asked_left := 0.0
var level := true            # the ground under both feet is as high: nobody goes down on a knee on a stair
var _props := {}             # a move's name -> the thing in the hand while it is done
var _showing := ""           # the move whose thing is in sight
var _face_of = null          # the rig whose face a move has changed
var _seated := false         # the move they are in is a way to sit
var _round := {}             # what is round the seat they are on: {"back", "room"}, looked at now and then
var _round_for := 0.0
var _holder = null           # the rig whose hand is closed round the phone
var _config: Dictionary
var _dir := ""
var _own := 0.0                   # 0 to 1, their own, the same on every machine
var _full := [false, false]
var _sleeve := 0.0
var _found := {}                  # a move's name -> the move
var far := false                  # too far off for more than the held pose
var _gait := {}
var _gait_share := 0.0
var _gait_far := 0.0
var _gait_until := 0.0


static func read(path: String) -> Dictionary:
	if not kept.has(path):
		var raw = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		var why := "no such move" if not raw is Dictionary else fault(raw)
		kept[path] = _unpack(raw) if why == "" else {}
		if why != "":
			refused[path] = why
			push_warning("move %s refused: %s" % [path, why])
	return kept[path]


## What is wrong with a move's file, or "".
static func fault(raw: Dictionary) -> String:
	if not (raw.get("turns") is Dictionary and raw.get("hips") is Array and raw.hips.size() >= 2 and float(raw.get("length", 0.0)) > 0.0):
		return "it needs length, hips (two or more) and turns"
	for bone in raw.turns:
		if not BONES.has(bone):
			return "nobody has a joint named %s" % bone
	for bone in BONES:
		if not raw.turns.has(bone) or raw.turns[bone].size() != raw.hips.size():
			return "%s needs a turn for every one of the %d frames" % [bone, raw.hips.size()]
	if raw.has("feet"):
		for side in SIDES:
			if not (raw.feet is Dictionary and raw.feet.get(side) is Array and raw.feet[side].size() == raw.hips.size()):
				return "feet needs %s, with a place for every one of the %d frames" % [side, raw.hips.size()]
	if raw.has("face") and not (raw.face is Array and raw.face.size() == raw.hips.size() and raw.face.all(func(row): return row is Array and row.size() == 4)):
		return "face needs four numbers for every one of the %d frames" % raw.hips.size()
	if broke == "limit":
		return ""
	for bone in LIMITS:
		for k in raw.hips.size():
			var bend := rad_to_deg(_quat(raw.turns[LIMITS[bone][0]][k]).angle_to(_quat(raw.turns[bone][k])))
			if bend > float(LIMITS[bone][1]):
				return "%s is turned %.0f degrees at frame %d, past its limit of %.0f" % [bone, bend, k, LIMITS[bone][1]]
	return ""


static func _quat(q: Array) -> Quaternion:
	return Quaternion(q[0], q[1], q[2], q[3]).normalized()


static func _unpack(raw: Dictionary) -> Dictionary:
	var out := {"length": maxf(0.01, float(raw.length)), "loop": bool(raw.get("loop", false)), "hips": _points(raw.hips), "turns": {}, "feet": {}}
	var mean := Vector3.ZERO
	for p in out.hips:
		mean += p / out.hips.size()
	out.mean = mean
	for bone in raw.turns:
		var list: Array[Quaternion] = []
		for q in raw.turns[bone]:
			list.append(_quat(q))
		out.turns[bone] = list
	out.arms = [[out.turns.upper_l, out.turns.fore_l, out.turns.hand_l], [out.turns.upper_r, out.turns.fore_r, out.turns.hand_r]]
	for side in raw.get("feet", {}):
		out.feet[side] = _points(raw.feet[side])
	out.face = PackedVector4Array()
	for row in raw.get("face", []):
		out.face.append(Vector4(row[0], row[1], row[2], row[3]))
	if not out.feet.is_empty():
		_lay_out(out)
	return out


## A walk's turns at PHASES places in a stride, once, so that a crowd walking does not each work them out in every frame: nobody is
## more than half of one of them (5 mm of the way) from where they should be. The feet and hips are still found in between.
static func _lay_out(move: Dictionary) -> void:
	var trunk := {"hips": [], "waist": [], "chest": [], "head": []}
	var arms := [[[], [], []], [[], [], []]]           # left and right: upper arm, forearm, hand, as the chest has them
	var shoes := {"_l": [], "_r": []}
	for i in PHASES:
		var at := place(move, move.length * i / PHASES)
		for bone in trunk:
			trunk[bone].append(turned(move, bone, at))
		var chest: Basis = trunk.chest[i].inverse()
		for side in 2:
			for j in 3:
				arms[side][j].append(chest * turned(move, ["upper", "fore", "hand"][j] + SIDES[side], at))
			shoes[SIDES[side]].append(turned(move, "shoe" + SIDES[side], at))
	# The middle of each arm's swing: an arm that swings less stays nearer to it.
	move.arms_mid = []
	for side in 2:
		var mids := []
		for j in 3:
			var sum := Quaternion(0, 0, 0, 0)
			var first := (arms[side][j][0] as Basis).get_rotation_quaternion()
			for b: Basis in arms[side][j]:
				var q := b.get_rotation_quaternion()
				sum += q if q.dot(first) > 0.0 else -q
			mids.append(Basis(sum.normalized()))
		move.arms_mid.append(mids)
	move.trunk = trunk
	move.arms_at = arms
	move.shoes = shoes


static func _nearest(phase: float) -> int:
	return posmod(roundi(phase * PHASES), PHASES)


## The same move with the arms going further about their mean, `more` times: one recorded for a small screen looks stiff on a street.
static func _livelier(move: Dictionary, more: float) -> Dictionary:
	var out := move.duplicate()
	out.turns = move.turns.duplicate()
	for bone in BONES.slice(4, 10):
		var list: Array = move.turns[bone]
		var mean := Quaternion(0, 0, 0, 0)
		for q: Quaternion in list:
			mean += q if q.dot(list[0]) > 0.0 else -q
		mean = mean.normalized()
		var wide: Array[Quaternion] = []
		for q: Quaternion in list:
			var off_mean := mean.inverse() * (q if q.dot(mean) > 0.0 else -q)
			wide.append((mean * Quaternion(off_mean.get_axis().normalized(), off_mean.get_angle() * more) if off_mean.get_angle() > 0.001 else q).normalized())
		out.turns[bone] = wide
	out.arms = [[out.turns.upper_l, out.turns.fore_l, out.turns.hand_l], [out.turns.upper_r, out.turns.fore_r, out.turns.hand_r]]
	return out


static func _points(list: Array) -> PackedVector3Array:
	var out := PackedVector3Array()
	for p in list:
		out.append(Vector3(p[0], p[1], p[2]))
	return out


## Where `time` falls in a move: the frame before it, and how far on to the next (0 to 1).
static func place(move: Dictionary, at_time: float) -> Vector2:
	var t: float = fposmod(at_time, move.length) if move.loop else clampf(at_time, 0.0, move.length)
	var last: int = move.hips.size() - 1
	var at: float = t / move.length * last
	var k := mini(int(at), last - 1)
	return Vector2(k, 0.0 if broke == "interp" else at - k)


static func turned(move: Dictionary, bone: String, at: Vector2) -> Basis:
	var list: Array = move.turns[bone]
	return Basis((list[int(at.x)] as Quaternion).slerp(list[int(at.x) + 1], at.y))


static func along(points: PackedVector3Array, at: Vector2) -> Vector3:
	return points[int(at.x)].lerp(points[int(at.x) + 1], at.y)


## Put `rig` wholly in the move as it is `time` seconds in, feet and all. Fills rig.frames; the caller applies them.
static func pose(rig, move: Dictionary, at_time: float) -> void:
	var at := place(move, at_time)
	var size: float = 0.83 * rig.leg
	var root: Vector3 = along(move.hips, at) * size + Vector3.UP * ANKLE
	var hip := turned(move, "hips", at)
	rig.spine(root, hip, turned(move, "waist", at), turned(move, "chest", at), turned(move, "head", at), 0.0)
	_arms(rig, move, at, 1.0)
	for i in 2:
		var side: String = SIDES[i]
		var thigh := turned(move, "thigh" + side, at)
		var shin := turned(move, "shin" + side, at)
		var socket: Vector3 = root + hip * Vector3((1.0 if i == 0 else -1.0) * 0.09 * rig.design.hips, 0, 0)
		var knee: Vector3 = socket + thigh * Vector3.DOWN * 0.42 * rig.leg
		rig.put("thigh" + side, socket, thigh)
		rig.put("shin" + side, knee, shin)
		rig.put("shoe" + side, knee + shin * Vector3.DOWN * 0.41 * rig.leg, turned(move, "shoe" + side, at))


## The arms, from wherever rig.spine() put the shoulders, `by` of the way from where they are (0 to 1) to the move's.
## The move's arms turn with the chest, so a chest that is not turned as the recorded one was still has its hands right.
## `were`: how the arms are turned now, from _arms_now(); none is the move's alone. This is most of what a move costs, for
## everybody near in every frame: hence the places of the bones by number. `full`: left and right, an arm to leave alone.
static func _arms(rig, move: Dictionary, at: Vector2, by: float, were: Array[Basis] = [], full: Array = [false, false]) -> void:
	var frames: Array[Transform3D] = rig.frames
	var chest: Basis = frames[2].basis * turned(move, "chest", at).inverse()
	var k := int(at.x)
	var blend := by < 1.0 and not were.is_empty()
	for i in 2:
		if full[i]:
			continue
		var bone: int = ARM[i]
		var lists: Array = move.arms[i]
		var shoulder := frames[bone].origin
		var upper := chest * Basis((lists[0][k] as Quaternion).slerp(lists[0][k + 1], at.y))
		var fore := chest * Basis((lists[1][k] as Quaternion).slerp(lists[1][k + 1], at.y))
		var hand := chest * Basis((lists[2][k] as Quaternion).slerp(lists[2][k + 1], at.y))
		if blend:
			# Joint by joint down the arm, as an elbow bends: two far apart turns in the open could go round either way.
			var j := i * 3
			var in_fore := (were[j].transposed() * were[j + 1]).slerp(upper.transposed() * fore, by)
			var in_hand := (were[j + 1].transposed() * were[j + 2]).slerp(fore.transposed() * hand, by)
			upper = were[j].slerp(upper, by)
			fore = upper * in_fore
			hand = fore * in_hand
		var elbow := shoulder - upper.y * 0.31
		frames[bone] = Transform3D(upper, shoulder)
		frames[bone + 1] = Transform3D(fore, elbow)
		frames[bone + 2] = Transform3D(hand, elbow - fore.y * 0.26)


static func _arms_now(rig) -> Array[Basis]:
	var out: Array[Basis] = []
	for bone in ARM:
		for j in 3:
			out.append((rig.frames[bone + j] as Transform3D).basis.orthonormalized())
	return out


## --- One person's ------------------------------------------------------------------------------

## `own`: the person's own number. Their share of the recorded walk, and which moves they have, come from it.
## `hands`: the boxes round their modelled hands, left and right. One much bigger than a hand has a bag or a stick in it.
## `sleeve`: how thick their forearm is, in metres, sleeve and all.
func setup(config: Dictionary, dir: String, own: int, hands: Array = [], sleeve := 0.0) -> void:
	for i in hands.size():
		_full[i] = (hands[i] as AABB).size.length() > 0.42
	_sleeve = sleeve
	_config = config
	_dir = dir
	_own = float(posmod(own * 7919, 10007)) / 10007.0
	var walking: Dictionary = config.get("walk", {})
	if walking.has("move"):
		_gait = find(str(walking.move))
		if not _gait.is_empty() and _gait.feet.is_empty():
			if not refused.has(str(walking.move)):
				push_warning("move %s is no walk: it says nothing of the feet" % walking.move)
				refused[str(walking.move)] = "no feet"
			_gait = {}
		var share: Array = walking.get("share", [1.0, 1.0])
		_gait_share = lerpf(float(share[0]), float(share[1]), _own)
		_gait_far = lerpf(float(share[0]), float(share[1]), 0.5)
		_gait_until = float(walking.get("until", 2.6))


func find(move_name: String) -> Dictionary:
	if not _found.has(move_name):
		var path := _dir.path_join("animations/%s.json" % move_name)
		var more := float(_config.get("more", {}).get(move_name, 1.0))
		var key := path if more == 1.0 else "%s|%.2f" % [path, more]
		if not kept.has(key):
			var plain := read(path)
			kept[key] = _livelier(plain, more) if not plain.is_empty() else {}
		_found[move_name] = kept[key]
	return _found[move_name]


## How far they are in the recorded walk at this speed (0 to 1): all of its steps, since a foot half in one walk and half in
## another slides, and share() of how it carries the trunk and the arms.
func gait(speed: float) -> float:
	return 0.0 if off or _gait.is_empty() else 1.0 - smoothstep(_gait_until - 0.4, _gait_until, speed)


## `own` false: everybody's, far off.
func share(own := true) -> float:
	return _gait_share if own else _gait_far


## One foot of the recorded walk at `phase` (0 to 1): the ankle over the ground, as far out to the side as the rig has it, and the shoe's turn.
func step(rig, side: String, phase: float, ankle: Vector3, shoe: Basis, by: float) -> Transform3D:
	var p := along(_gait.feet[side], place(_gait, phase * _gait.length))
	var turn: Basis = _gait.shoes[side][_nearest(phase)]
	# However the shoe is rolled, its lowest end is as far off the ground as the move has it: for any length of leg it never sinks.
	var up: float = p.y * 0.83 * rig.leg - minf((turn * TOE).y, (turn * HEEL).y)
	return Transform3D(turn if by >= 1.0 else shoe.slerp(turn, by), ankle.lerp(Vector3(ankle.x, up, p.z * 2.0 * rig.step_length), by))


## The recorded walk's hips over the rig's own (`root`, a place).
func carry(rig, phase: float, root: Vector3, level: float, by: float) -> Vector3:
	var p: Vector3 = along(_gait.hips, place(_gait, phase * _gait.length)) * 0.83 * rig.leg
	return root.lerp(Vector3(p.x, p.y + ANKLE + level, root.z), by)


## How high the recorded steps let the hips ride at `phase`, for a leg of length 1: as high as the shorter of the two legs reaches, its knee
## bent no more than `knee` says (a share of the whole leg), smoothed to one rise and fall a step. Worked out once for a walk.
func ride(phase: float, step_by_leg: float, knee: float) -> float:
	var key := Vector2(step_by_leg, knee)
	if not _gait.has("ride") or _gait.ride_key != key:
		var of := PackedFloat32Array([0.0, 0.0, 0.0, 0.0, 0.0])
		for n in PHASES:
			var high := 9.0
			for side in SIDES:
				var p := along(_gait.feet[side], place(_gait, _gait.length * n / PHASES))
				var shoe: Basis = _gait.shoes[side][n]
				var far_from: float = p.z * 2.0 * step_by_leg
				high = minf(high, p.y * 0.83 - minf((shoe * TOE).y, (shoe * HEEL).y) + sqrt(maxf(0.0, pow(0.8285 * knee, 2.0) - far_from * far_from)))
			var turn := 2.0 * TAU * n / PHASES
			for k in 5:
				of[k] += high * [0.5, cos(turn), sin(turn), cos(2.0 * turn), sin(2.0 * turn)][k] * 2.0 / PHASES
		_gait.ride_key = key
		_gait.ride = of
	var c: PackedFloat32Array = _gait.ride
	var a := 2.0 * TAU * phase
	return c[0] + c[1] * cos(a) + c[2] * sin(a) + c[3] * cos(2.0 * a) + c[4] * sin(2.0 * a)


func trunk(bone: String, phase: float, was: Basis, by: float) -> Basis:
	return was.slerp(_gait.trunk[bone][_nearest(phase)], by)


## The walk's arms, `by` of the way from where the rig has hung them.
## `wide`: how far each arm swings about its middle, 1 as recorded.
func swing(rig, phase: float, by: float, wide := [1.0, 1.0]) -> void:
	var frames: Array[Transform3D] = rig.frames
	var chest: Basis = frames[2].basis
	var n := _nearest(phase)
	for i in 2:
		if _full[i]:
			continue
		var bone: int = ARM[i]
		var lists: Array = _gait.arms_at[i]
		var as_far: float = wide[i]
		var part := []
		for j in 3:
			part.append(lists[j][n] if as_far == 1.0 else Basis((_gait.arms_mid[i][j] as Basis).get_rotation_quaternion().slerp((lists[j][n] as Basis).get_rotation_quaternion(), as_far)))
		lists = [[part[0]], [part[1]], [part[2]]]
		var was_upper := frames[bone].basis
		var was_fore := frames[bone + 1].basis
		# (joint by joint, as _arms() does: the elbow's bend is as far along as the shoulder is)
		var upper := was_upper.slerp(chest * lists[0][0], by)
		var fore := upper * (was_upper.transposed() * was_fore).slerp((lists[0][0] as Basis).transposed() * lists[1][0], by)
		var hand := fore * (was_fore.transposed() * frames[bone + 2].basis).slerp((lists[1][0] as Basis).transposed() * lists[2][0], by)
		var shoulder := frames[bone].origin
		var elbow := shoulder - upper.y * 0.31
		frames[bone] = Transform3D(upper, shoulder)
		frames[bone + 1] = Transform3D(fore, elbow)
		frames[bone + 2] = Transform3D(hand, elbow - fore.y * 0.26)


## The move this person's pose (or standing about) asks for, or "".
func wanted(f) -> String:
	if off or far or _config.is_empty() or f.limp or f.under != "" or f._flinch_t >= 0.0 or is_instance_valid(f.held) or not f.lost.is_empty():
		return ""
	if _asked != "" and f.pose != "" and not (_config.get("poses", {}) as Dictionary).has(f.pose) and broke != "fists":
		_asked = ""                      # (fists, hands up, a punch: nobody finishes a wave first)
	if _asked != "":
		return _asked
	var at := glance(f)
	if at >= 0.0:
		return "" if at < _ease() else glance_move(city_clock(f))          # (first out of whatever they were in)
	var row: Dictionary = _config.get("poses", {}).get(f.pose, {}) if f.pose != "" else _config.get("stand", {})
	if row.is_empty() or _own >= float(row.get("share", 1.0)):
		return ""
	if (_full[0] and bool(row.get("both_hands", false))) or (_full[1] and (bool(row.get("both_hands", false)) or bool(row.get("right_hand", false)))):
		return ""
	if _sleeve > float(row.get("sleeve", 9.0)):
		return ""
	var told_with := gesture(row, city_clock(f))
	var speaking: bool = not row.has("bouts") or speaks(row.bouts, city_clock(f))
	if not speaking and (told_with == "" or fposmod(city_clock(f) + _own * 977.0, _bout(row.bouts)) > find(told_with).length):      # (a laugh is laughed to its end)
		return ""
	if f.speed > 0.3 and not bool(row.get("walking", false)):
		return ""
	if told_with != "":
		return told_with
	if f.pose == "" and (still < float(row.get("after", 3.0)) or f.get_parent() == null or not f.get_parent().is_in_group("npcs")):
		return ""
	var list: Array = row.get("moves", [])
	var which := "" if list.is_empty() else str(list[int(_own * 9973.0) % list.size()])
	return "" if which == "" or find(which).is_empty() else which          # (none, or refused: the held pose, as before)


func _ease() -> float:
	return maxf(0.01, float(_config.get("ease", 0.35)))


## Somebody left waiting does a thing now and then, such as a look at the watch or a stretch ("glance" in the figure's file): how many
## seconds they are into it, or -1. When, and which, is by the city's clock, each person at their own time, so everybody on every machine sees the same one.
func glance(f) -> float:
	var row: Dictionary = _config.get("glance", {})
	if row.is_empty() or f.pose != "" or f.speed > 0.05 or still < float(row.get("after", 3.0)) or broke == "glance":
		return -1.0
	if f.get_parent() == null or not f.get_parent().is_in_group("npcs"):
		return -1.0
	return glance_at(city_clock(f))


## The same at any time of the city's clock, for somebody who stands waiting all along.
func glance_at(now: float) -> float:
	var which := glance_move(now)
	if which == "":
		return -1.0
	var at := fposmod(now + _own * 977.0, _glance_every())
	return at if at < _ease() + find(which).length else -1.0


## Which of them it is this time: each in turn, of those their hands are free for. "" for somebody who does none.
func glance_move(now: float) -> String:
	var row: Dictionary = _config.get("glance", {})
	if row.is_empty() or is_nan(now) or fposmod(_own * 7.3, 1.0) >= float(row.get("share", 1.0)):
		return ""
	return _turn_of(row.get("moves", {}), floori((now + _own * 977.0) / _glance_every()))


func _glance_every() -> float:
	return float(_config.glance.every) * (0.8 + 0.4 * _own)


## The one of `moves` (a move, and the hands it takes: "l", "r" or "lr") whose turn it is the `n`th time.
func _turn_of(moves: Dictionary, n: int) -> String:
	var can: Array = moves.keys().filter(func(m): return _free(str(moves[m])) and does(str(m)) and not find(str(m)).is_empty() and (level or not _whole(str(m))))
	return "" if can.is_empty() else str(can[posmod(n + int(_own * 9973.0), can.size())])


## Is this one of theirs? "few" in the figure's file: not everybody smokes. By their own number, so always the same answer.
func does(move_name: String) -> bool:
	var few: Dictionary = _config.get("few", {})
	return not few.has(move_name) or _drawn(move_name) < float(few[move_name]) or broke == "few"


## A number from 0 to 1 that is this person's own for `what`.
func _drawn(what: String) -> float:
	return float(("%s %d" % [what, roundi(_own * 10007.0)]).hash() % 10000) / 10000.0


## Do the legs and the hips go with this move too ("whole" in the figure's file)? In any other the feet stay where they stand.
func _whole(move_name: String) -> bool:
	return (_config.get("whole", []) as Array).has(move_name)


func _free(hands: String) -> bool:
	return not (_full[0] and hands.contains("l")) and not (_full[1] and hands.contains("r"))


## Every few turns at talking somebody says it with a shrug, or points the way ("gestures" in the pose's row), and not with the
## talking move. By the city's clock, so a guest sees the same one. "" in any other turn.
func gesture(row: Dictionary, now: float) -> String:
	if not row.has("gestures") or not row.has("bouts") or is_nan(now) or broke == "gesture":
		return ""
	var n := floori((now + _own * 977.0) / _bout(row.bouts))
	var every := maxi(1, int(row.get("gesture_every", 3)))
	return _turn_of(row.gestures, floori(float(n) / every)) if posmod(n + int(_own * 9973.0), every) == 0 else ""


static func _bout(bouts: Array) -> float:
	return float(bouts[0]) + float(bouts[1])


## Something was said aloud (core/barks.gd): `event` may have a move of its own ("said" in the figure's file), done once, walking too.
func said(event: String) -> void:
	var row: Dictionary = _config.get("said", {}).get(event, {})
	if row.is_empty() or not _free(str(row.get("hands", ""))) or find(str(row.move)).is_empty() or broke == "gesture":
		return
	_asked = str(row.move)
	_asked_left = find(_asked).length + 2.0 * _ease()       # (out of what they were in, and through it once)


## Talk goes in turns: `bouts` seconds with the hands, then so many listening, each person at their own place in it by the city's clock.
func speaks(bouts: Array, now: float) -> bool:
	if is_nan(now) or broke == "turns":
		return true
	return fposmod(now + _own * 977.0, _bout(bouts)) < float(bouts[0])


## How long this person's drawing may wait for its next frame, in seconds: 0 is not at all. Somebody standing, wholly in their move,
## is as good at 30 a second as at 140, and at fewer far off. Anything else that happens to them is drawn at once.
func rest(f, gap: float) -> float:
	if weight < 1.0 or f.pose != _pose or f.speed > 0.02 or broke == "rest" or off:
		return 0.0
	var wait := 0.0
	for step_of: Array in _config.get("rest", []):
		if gap >= float(step_of[0]) * float(step_of[0]):
			wait = float(step_of[1])
	return wait * (0.85 + 0.3 * fposmod(_own * 31.0, 1.0))         # (so that they do not all fall on the same frame)


## How far off the camera is, squared. Past "near" metres people keep the held pose, which costs less.
func seen_from(gap: float) -> void:
	var near := float(_config.get("near", 60.0)) + (0.0 if far else 1.0)
	far = gap > near * near


## The city's clock, the same on every machine (core/trains.gd), or NAN where there is none yet.
static func city_clock(f) -> float:
	if not is_nan(told):
		return told
	var frame := Engine.get_process_frames()
	if frame != _now_frame:
		_now_frame = frame
		var main: Node = f.get_tree().current_scene
		var trains = main.get("trains") if main != null else null
		_now = trains.now() if trains != null and trains.clock_known() else NAN
	return _now


## Every frame: on toward the move they should be in, or out of it. `busy`: their hands are wanted for something else
## (an answer to the player, a look at a phone), so it lets go for a while.
func follow(f, delta: float, busy: bool) -> void:
	_pose = f.pose
	still = still + delta if f.pose == "" and f.speed < 0.05 else 0.0
	_asked_left -= delta
	if _asked_left <= 0.0:
		_asked = ""
	var want := "" if busy else wanted(f)
	if want != "" and want != name and weight <= 0.0:
		name = want
		time = 0.0
	time += delta
	if want != "" and want == name and _asked == "":
		var at := glance(f) if f.pose == "" else -1.0
		var row: Dictionary = _config.get("poses", {}).get(f.pose, {}) if f.pose != "" else {}
		if at >= 0.0:
			time = at - _ease()
		elif gesture(row, city_clock(f)) == name:
			time = fposmod(city_clock(f) + _own * 977.0, _bout(row.bouts))
	var move := find(name) if name != "" else {}
	var on: bool = want != "" and want == name and not move.is_empty() and (move.loop or time < move.length)
	weight = move_toward(weight, 1.0 if on else 0.0, delta / _ease())
	if weight <= 0.0 and want == "":
		name = ""


## Out of it at once: hit, falling, or doing something the recorded moves have no part in.
func drop() -> void:
	weight = 0.0
	still = 0.0
	name = ""
	_asked = ""
	_seated = false
	_round_for = 0.0
	_show_phone(null, false)
	_show_prop(null)
	_feel(null)


## Lay the move over the rig's frames, which hold its own standing or walking body. `moving`: 0 standing to 1 walking,
## when only the arms and head are the move's. `look`: the turn of the head somebody paying attention has.
func lay(rig, moving: float, look: Basis, city := NAN) -> void:
	if weight <= 0.0 or name == "":
		_show_phone(null, false)
		_show_prop(null)
		_feel(null)
		return
	var move := find(name)
	_feel(rig, move, place(move, time) if not move.loop else Vector2.ZERO)
	var by := smoothstep(0.0, 1.0, weight)
	# Each at their own place in it and their own pace, by the city's clock: the same on every machine.
	var t := city if not is_nan(city) and broke != "clock" else float(rig.clock)
	var at := place(move, t * (0.92 + 0.16 * _own) + _own * 60.0 if move.loop else time)
	var were: Array[Basis] = []
	if by < 1.0 or _full[0] or _full[1]:
		were = _arms_now(rig)
	var whole := by * (1.0 - moving)
	var f: Array[Transform3D] = rig.frames
	var chest: Basis = f[2].basis
	if whole > 0.0 and _whole(name):
		var soles: float = 0.5 * (rig.pos("shoe_l").y + rig.pos("shoe_r").y) - ANKLE
		body(rig, move, at, whole, Vector3(0, soles + ANKLE, 0), look)
		_to_mouth(rig, by)
		_show_phone(rig, false)
		_show_prop(rig)
		return
	if whole > 0.0:
		var root: Vector3 = f[0].origin
		var sway: Vector3 = (along(move.hips, at) - move.mean) * 0.83 * rig.leg
		root += Vector3(sway.x, minf(0.0, sway.y), sway.z) * whole
		var hip := turned(move, "hips", at)
		var waist := turned(move, "waist", at)
		chest = turned(move, "chest", at)
		if whole < 1.0:
			hip = f[0].basis.orthonormalized().slerp(hip, whole)
			waist = f[1].basis.orthonormalized().slerp(waist, whole)
			chest = f[2].basis.orthonormalized().slerp(chest, whole)
		rig.spine(root, hip, waist, chest, _head(f[4].basis, chest, move, at, look, by), 0.0)
		rig.legs(root, hip)
	else:                                        # (walking: the trunk and the legs are the walk's)
		var head := _head(f[4].basis, chest, move, at, look, by)
		var n := chest.slerp(head, 0.5)
		f[3].basis = n
		f[4] = Transform3D(head, f[3].origin + n * rig.Geometry.HEAD_OFFSET)
	var arms: Array = _full
	if arms[0] or arms[1]:                       # (the arm that carries hangs from the shoulder as it did)
		for i in 2:
			if arms[i]:
				var s := 1.0 if i == 0 else -1.0
				var shoulder: Vector3 = f[ARM[i]].origin
				rig.arm(i, shoulder + Vector3(s * 0.08, -0.55, 0.03), were[i * 3 + 2], Vector3(s * 0.55, -0.42, -1))
	_arms(rig, move, at, by, were, arms)
	_to_mouth(rig, by)
	var hand := str(_config.get("phone", {}).get("hand", {}).get(name, ""))
	if hand != "":
		_to_ear(rig, "_" + hand, by)
	_show_phone(rig, hand != "" and weight > 0.9, hand)          # (the hand is there by then)
	_show_prop(rig)


## The whole body goes `by` of the way from where the rig has it to the move: hips, legs and feet too. `base`: where the move's own
## zero is, the ankles' height over its ground. A shoe the move has on the ground is put on the ground the rig found for it, whatever
## the height of a seat or the length of a leg; one in the air goes with the hips.
func body(rig, move: Dictionary, at: Vector2, by: float, base: Vector3, look := Basis.IDENTITY) -> void:
	var f: Array[Transform3D] = rig.frames
	var were := _arms_now(rig)
	var size: float = 0.83 * rig.leg
	var hips := along(move.hips, at)
	var to: Vector3 = base + hips * size
	var root: Vector3 = f[0].origin.lerp(to, by)
	var hip := f[0].basis.orthonormalized().slerp(turned(move, "hips", at), by)
	var chest := f[2].basis.orthonormalized().slerp(turned(move, "chest", at), by)
	var stood := [rig.pos("shoe_l"), rig.pos("shoe_r")]
	rig.spine(root, hip, f[1].basis.orthonormalized().slerp(turned(move, "waist", at), by), chest, _head(f[4].basis, chest, move, at, look, by), 0.0)
	for i in 2:
		var side: String = SIDES[i]
		var s := 1.0 if i == 0 else -1.0
		var wide := Vector3(s * 0.09 * rig.design.hips, 0, 0)
		var thigh := turned(move, "thigh" + side, at)
		var knee: Vector3 = to + turned(move, "hips", at) * wide + thigh * Vector3.DOWN * 0.42 * rig.leg
		var ankle: Vector3 = knee + turned(move, "shin" + side, at) * Vector3.DOWN * 0.41 * rig.leg
		var up: float = hips.y * size + ankle.y - to.y             # (over the move's own ground: 0 is a foot flat on it)
		if broke != "soles":
			var sole := turned(move, "shoe" + side, at)
			ankle.y = maxf(lerpf(stood[i].y + up, ankle.y, smoothstep(0.04, 0.12, up)), stood[i].y - ANKLE - minf((sole * TOE).y, (sole * HEEL).y))      # (up on its toes, the toes are on the ground)
		ankle = stood[i].lerp(ankle, by)
		var socket := root + hip * wide
		var pole := Vector3(s * 0.2, 0, 1).lerp(knee - (to + ankle) * 0.5, by)
		var bent: Vector3 = rig.bend(socket, ankle, 0.42 * rig.leg, 0.41 * rig.leg, pole)
		var shoe: Basis = f[rig.Geometry.AT["shoe" + side]].basis.orthonormalized().slerp(turned(move, "shoe" + side, at), by)
		rig.put("thigh" + side, socket, rig.down(bent - socket))
		rig.put("shin" + side, bent, rig.down(ankle - bent))
		rig.put("shoe" + side, ankle, shoe)
	_arms(rig, move, at, by, were, _full)


## --- Sitting ("sit" among the poses: README.md) ---------------------------------------------------

## Somebody on a seat, laid over the rig's own sitting body: each has a way to sit and now and then takes another, by the city's
## clock. `on`: wholly down. `busy`: their hands are wanted elsewhere. `aboard`: on a train or a bus, where there is a back and no room.
func sit(rig, f, delta: float, on: bool, busy: bool, aboard: bool, look: Basis) -> void:
	if not _seated:
		drop()
		_seated = true
	_pose = f.pose
	_round_for -= delta
	var want := ""
	if on and not busy and not off and not far and f.under == "" and f._flinch_t < 0.0 and f.lost.is_empty() and f.get_parent() != null and f.get_parent().is_in_group("npcs"):
		if _round_for <= 0.0:
			_round = {"back": true, "room": false} if aboard else _look_round(rig, f)
			_round_for = 2.0
		want = way_to_sit(city_clock(f), _round, aboard)
	if want != name and weight <= 0.0:
		name = want
	weight = move_toward(weight, 1.0 if want != "" and want == name else 0.0, delta / (_ease() * 1.6 if on else 0.2))          # (getting up, they are out of it at once)
	if weight <= 0.0 or name == "":
		return
	var move := find(name)
	var t := city_clock(f)
	var at := place(move, (t if not is_nan(t) else float(rig.clock)) * (0.92 + 0.16 * _own) + _own * 60.0)
	# The move's hips go where the seat has them, however high it is.
	body(rig, move, at, smoothstep(0.0, 1.0, weight), rig.frames[0].origin - Vector3(0, float(move.hips[0].y) * 0.83 * rig.leg, 0), look)


## Which way to sit it is at this time of the city's clock, of those that suit the seat; "" for the rig's own.
func way_to_sit(now: float, round_it: Dictionary, aboard := false) -> String:
	var row: Dictionary = _config.get("poses", {}).get("sit", {})
	if row.is_empty() or _full[0] or _full[1] or broke == "sit":
		return ""
	var ways: Dictionary = row.get("ways", {})
	var can := []
	var total := 0.0
	for way in ways:
		if (aboard and not (row.get("aboard", []) as Array).has(way)) or (not round_it.back and (row.get("back", []) as Array).has(way)) \
				or (not round_it.room and (row.get("room", []) as Array).has(way)) or find(str(way)).is_empty():
			continue
		can.append(way)
		total += float(ways[way])
	var every := float(row.get("every", 45.0)) * (0.8 + 0.4 * _own)
	var at := _drawn("sits %d" % floori((0.0 if is_nan(now) else now) / every + _own * 977.0)) * total
	for way in can:
		at -= float(ways[way])
		if at < 0.0:
			return str(way)
	return ""


## Has the seat a back to lean on, and is there nobody on the same seat within an arm of them?
func _look_round(rig, f) -> Dictionary:
	var hips: Vector3 = rig.to_global(rig.frames[0].origin)
	var behind: Vector3 = -rig.global_basis.z.normalized()
	var ray := PhysicsRayQueryParameters3D.create(hips + Vector3.UP * 0.25 - behind * 0.1, hips + Vector3.UP * 0.3 + behind * 0.5)
	if f.get_parent() is CollisionObject3D:
		ray.exclude = [f.get_parent().get_rid()]
	var back: bool = not rig.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
	var room := true
	var main: Node = f.get_tree().current_scene
	var others: Array = f.get_tree().get_nodes_in_group("npcs")
	if main.get("players") is Node:
		others.append_array(main.players.get_children())
	for other in others:
		if other != f.get_parent() and other is Node3D and other.global_position.distance_squared_to(f.global_position) < 1.7:
			room = false
	return {"back": back, "room": room}


## Getting onto a seat, as "down" in the "sit" row has it: {move, from, to} (seconds of it), or {} for the rig's own quick way.
func gets_down() -> Dictionary:
	var down: Dictionary = _config.get("poses", {}).get("sit", {}).get("down", {})
	return {} if off or far or broke == "down" or _full[0] or _full[1] or down.is_empty() or find(str(down.move)).is_empty() else down


## `part` of the way down (0 to 1) onto the seat the rig has just been put on. The feet stay where they will be.
func get_down(rig, down: Dictionary, part: float) -> void:
	var move := find(str(down.move))
	var at := place(move, lerpf(float(down.from), float(down.to), part))
	var soles: float = 0.5 * (rig.pos("shoe_l").y + rig.pos("shoe_r").y) - ANKLE
	var there := along(move.hips, place(move, float(down.to)))
	body(rig, move, at, 1.0 - smoothstep(0.75, 1.0, part), Vector3(0, soles + ANKLE, rig.frames[0].origin.z - there.z * 0.83 * rig.leg))


## A cup or a cigarette comes all the way to the lips, whoever's head and arm it is: for the stretches of the move its row names
## ("at_mouth"), the right arm takes the place on the thing that meets the lips ("lip") to the mouth.
func _to_mouth(rig, by: float) -> void:
	var row: Dictionary = _config.get("props", {}).get(name, {})
	if not row.has("at_mouth") or broke == "lips":
		return
	var near := 0.0
	for span: Array in row.at_mouth:
		near = maxf(near, minf(smoothstep(float(span[0]) - float(row.get("lift", 0.5)), float(span[0]), time), 1.0 - smoothstep(float(span[1]), float(span[1]) + float(row.get("lift", 0.5)), time)))
	if near <= 0.0 or by <= 0.0:
		return
	var hand: Transform3D = (rig.frames[ARM[1] + 2] as Transform3D).orthonormalized()
	var lips: Vector3 = (rig.frames[4] as Transform3D).orthonormalized() * MOUTH
	rig.arm(1, hand.origin + (lips - hand * (_in_hand(row) * _v3(row.lip))) * near * by, hand.basis, rig.pos("fore_r") - rig.pos("upper_r"))


static func _in_hand(row: Dictionary) -> Transform3D:
	var turn: Array = row.get("turn", [0, 0, 0])
	return Transform3D(Basis.from_euler(Vector3(turn[0], turn[1], turn[2]) * PI / 180.0), _v3(row.at))


## --- What is in the hand, and the face -----------------------------------------------------------

## The thing a move is done with ("props" in the figure's file), such as a cup: in the hand while the move lasts. No rig: put away.
func _show_prop(rig) -> void:
	var row: Dictionary = _config.get("props", {}).get(name, {}) if rig != null and broke != "prop" else {}
	if _showing != "" and (row.is_empty() or _showing != name):
		if is_instance_valid(_props.get(_showing)):
			_props[_showing].visible = false
		if is_instance_valid(_holder):
			grip(_holder, "")
		_holder = null
		_showing = ""
	if row.is_empty():
		return
	if not is_instance_valid(_props.get(name)):
		var scene := load(_dir.path_join("models/%s.glb" % row.model)) as PackedScene
		if scene == null:
			return
		var made := scene.instantiate() as Node3D
		for part in made.find_children("*", "GeometryInstance3D", true, false):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		rig.add_child(made)
		_props[name] = made
	var thing: Node3D = _props[name]
	_showing = name
	var right: Transform3D = (rig.frames[ARM[1] + 2] as Transform3D).orthonormalized()
	var size := smoothstep(0.3, 0.9, weight)         # (out of a pocket, and back into it)
	thing.visible = size > 0.01
	if bool(row.get("both", false)):                 # held open between the two hands, and folded away when they part
		var left: Transform3D = (rig.frames[ARM[0] + 2] as Transform3D).orthonormalized()
		var a := right * _v3(row.at)
		var b := left * (_v3(row.at) * Vector3(-1, 1, 1))
		var wide := a.distance_to(b)
		thing.visible = thing.visible and wide < float(row.get("apart", 0.5)) and minf(a.y, b.y) > rig.frames[0].origin.y
		if thing.visible:
			var across := (b - a) / maxf(wide, 0.001)
			var up := ((-(right.basis.y + left.basis.y)).normalized() + Vector3.UP * 0.7).slide(across).normalized()
			thing.transform = Transform3D(Basis(across, up, across.cross(up)).scaled_local(Vector3((wide + 0.05) / float(row.get("wide", 0.44)), 1, 1)), (a + b) * 0.5 + up * 0.07)
	elif thing.visible:
		var held := right * _in_hand(row)
		if bool(row.get("level", false)):            # kept from spilling: upright until it comes up to the mouth
			var chest: float = rig.frames[2].origin.y
			held.basis = Basis(Quaternion.IDENTITY.slerp(Quaternion(held.basis.y, Vector3.UP), 1.0 - smoothstep(chest - 0.05, chest + 0.1, right.origin.y))) * held.basis
		thing.transform = held.scaled_local(Vector3.ONE * size)
	var shape := str(row.get("grip", ""))
	if _holder != rig and thing.visible and rig.has_method("closed"):
		_holder = rig
		rig.closed(shape if bool(row.get("both", false)) else "", shape)


static func _v3(at: Array) -> Vector3:
	return Vector3(at[0], at[1], at[2])


## The face that goes with the move, as far as they are in it: how wide they smile (below 0, how far down the mouth is), how open the
## mouth, the brows up or down, the eyes narrowed. Only a painted person's face changes (core/painted_rig.gd).
func _feel(rig, move := {}, at := Vector2.ZERO) -> void:
	var face: PackedVector4Array = move.get("face", PackedVector4Array())
	if rig == null or face.is_empty() or broke == "face":
		if is_instance_valid(_face_of):
			_face_of.feel(Vector4.ZERO)
		_face_of = null
		return
	_face_of = rig
	rig.feel(face[int(at.x)].lerp(face[int(at.x) + 1], at.y) * weight)


static func _head(was: Basis, chest: Basis, move: Dictionary, at: Vector2, look: Basis, by: float) -> Basis:
	var to := (chest * turned(move, "chest", at).inverse() * turned(move, "head", at) * look).orthonormalized()
	return to if by >= 1.0 else was.orthonormalized().slerp(to, by)


## The hand that holds the phone goes to this person's own ear, however wide their shoulders are.
func _to_ear(rig, side: String, by: float) -> void:
	var out := 1.0 if side == "_l" else -1.0
	var wrist: Array = _config.phone.get("wrist", [0.195, -0.045, 0.1])
	var ear: Vector3 = (rig.frames[4] as Transform3D).orthonormalized() * Vector3(out * wrist[0], wrist[1], wrist[2])
	var palm: Basis = rig.frames[8 if side == "_l" else 15].basis
	var shoulder: Vector3 = rig.pos("upper" + side)
	rig.arm(0 if side == "_l" else 1, rig.pos("hand" + side).lerp(ear, by), palm, rig.pos("fore" + side) - shoulder)


## The colour of their phone's case: one of the "cases" in the figure's file, theirs on every machine.
func case() -> Color:
	var cases: Array = _config.get("phone", {}).get("cases", [])
	return Color.html(str(cases[int(_own * 9973.0) % cases.size()])) if not cases.is_empty() else Color("202833")


## Close a hand ("l" or "r") round a phone, or open both (""). Only a painted person has a hand that closes (core/human_rig.gd, closed()).
static func grip(rig, hand: String) -> void:
	if rig.has_method("closed"):
		rig.closed("phone" if hand == "l" else "", "phone" if hand == "r" else "")


## The phone at the ear, the one core/person_motion.gd draws for a look at a screen: its long side leans from ear to mouth.
func _show_phone(rig, on: bool, hand := "") -> void:
	if not on:
		if is_instance_valid(_holder) and _showing == "":
			grip(_holder, "")
			_holder = null
		if is_instance_valid(phone):
			phone.visible = false
		return
	if not is_instance_valid(phone):
		phone = load("res://core/person_motion.gd").handset(case())
		rig.add_child(phone)
	phone.visible = true
	_holder = rig
	grip(rig, hand)
	var out := 1.0 if hand == "l" else -1.0
	var ear: Array = _config.phone.get("ear", [0.135, 0.08, 0.05])
	var lean := float(_config.phone.get("lean", 0.45))
	var up := Vector3(0, cos(lean), -sin(lean))
	var back := Vector3(out, 0, 0)               # (the screen is on its -Z, toward the ear)
	phone.transform = (rig.frames[4] as Transform3D).orthonormalized() * Transform3D(Basis(up.cross(back), up, back), Vector3(out * ear[0], ear[1], ear[2]))
