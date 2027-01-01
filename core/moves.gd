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


func trunk(bone: String, phase: float, was: Basis, by: float) -> Basis:
	return was.slerp(_gait.trunk[bone][_nearest(phase)], by)


## The walk's arms, `by` of the way from where the rig has hung them.
func swing(rig, phase: float, by: float) -> void:
	var frames: Array[Transform3D] = rig.frames
	var chest: Basis = frames[2].basis
	var n := _nearest(phase)
	for i in 2:
		if _full[i]:
			continue
		var bone: int = ARM[i]
		var lists: Array = _gait.arms_at[i]
		var was_upper := frames[bone].basis
		var was_fore := frames[bone + 1].basis
		# (joint by joint, as _arms() does: the elbow's bend is as far along as the shoulder is)
		var upper := was_upper.slerp(chest * lists[0][n], by)
		var fore := upper * (was_upper.transposed() * was_fore).slerp((lists[0][n] as Basis).transposed() * lists[1][n], by)
		var hand := fore * (was_fore.transposed() * frames[bone + 2].basis).slerp((lists[1][n] as Basis).transposed() * lists[2][n], by)
		var shoulder := frames[bone].origin
		var elbow := shoulder - upper.y * 0.31
		frames[bone] = Transform3D(upper, shoulder)
		frames[bone + 1] = Transform3D(fore, elbow)
		frames[bone + 2] = Transform3D(hand, elbow - fore.y * 0.26)


## The move this person's pose (or standing about) asks for, or "".
func wanted(f) -> String:
	if off or far or _config.is_empty() or f.limp or f.under != "" or f._flinch_t >= 0.0 or is_instance_valid(f.held) or not f.lost.is_empty():
		return ""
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
	if row.has("bouts") and not speaks(row.bouts, city_clock(f)):
		return ""
	if f.speed > 0.3 and not bool(row.get("walking", false)):
		return ""
	var told_with := gesture(row, city_clock(f))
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
	var can: Array = moves.keys().filter(func(m): return _free(str(moves[m])) and not find(str(m)).is_empty())
	return "" if can.is_empty() else str(can[posmod(n + int(_own * 9973.0), can.size())])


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
	_show_phone(null, false)


## Lay the move over the rig's frames, which hold its own standing or walking body. `moving`: 0 standing to 1 walking,
## when only the arms and head are the move's. `look`: the turn of the head somebody paying attention has.
func lay(rig, moving: float, look: Basis, city := NAN) -> void:
	if weight <= 0.0 or name == "":
		_show_phone(null, false)
		return
	var move := find(name)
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
	var hand := str(_config.get("phone", {}).get("hand", {}).get(name, ""))
	if hand != "":
		_to_ear(rig, "_" + hand, by)
	_show_phone(rig, hand != "" and weight > 0.9, hand)          # (the hand is there by then)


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
		if is_instance_valid(_holder):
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
