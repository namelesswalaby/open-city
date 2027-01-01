extends RefCounted
## Recorded moves for people (mods/<mod>/moves/<name>.json, written by tools/move_from_glb.py), posed on
## core/human_rig.gd's nineteen bones. A move holds turns, and the hips' place in leg lengths, so each
## person keeps their own arms, legs and shoulders. Drawing only: nothing here moves the body itself.
const SIDES := ["_l", "_r"]
const ANKLE := 0.08
static var kept := {}             # path -> the move, or {} where there is none


static func read(path: String) -> Dictionary:
	if not kept.has(path):
		var raw = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		kept[path] = _unpack(raw) if raw is Dictionary else {}
	return kept[path]


static func _unpack(raw: Dictionary) -> Dictionary:
	var out := {"length": maxf(0.01, float(raw.length)), "loop": bool(raw.loop), "hips": PackedVector3Array(), "turns": {}}
	for p in raw.hips:
		out.hips.append(Vector3(p[0], p[1], p[2]))
	for bone in raw.turns:
		var list: Array[Quaternion] = []
		for q in raw.turns[bone]:
			list.append(Quaternion(q[0], q[1], q[2], q[3]).normalized())
		out.turns[bone] = list
	return out


## Put `rig` in the move as it is `time` seconds in. Fills rig.frames; the caller applies them.
static func pose(rig, move: Dictionary, time: float) -> void:
	var t: float = fposmod(time, move.length) if move.loop else clampf(time, 0.0, move.length)
	var last: int = move.hips.size() - 1
	var at: float = t / move.length * last
	var k := mini(int(at), last - 1)
	var u := at - k
	var turn := func(bone: String) -> Basis:
		var list: Array = move.turns[bone]
		return Basis((list[k] as Quaternion).slerp(list[k + 1], u))
	var size: float = 0.83 * rig.leg
	var root: Vector3 = (move.hips[k] as Vector3).lerp(move.hips[k + 1], u) * size + Vector3.UP * ANKLE
	var hip: Basis = turn.call("hips")
	rig.spine(root, hip, turn.call("waist"), turn.call("chest"), turn.call("head"), 0.0)
	for i in 2:
		var side: String = SIDES[i]
		var upper: Basis = turn.call("upper" + side)
		var fore: Basis = turn.call("fore" + side)
		var elbow: Vector3 = rig.pos("upper" + side) + upper * Vector3.DOWN * 0.31
		rig.put("upper" + side, rig.pos("upper" + side), upper)
		rig.put("fore" + side, elbow, fore)
		rig.put("hand" + side, elbow + fore * Vector3.DOWN * 0.26, turn.call("hand" + side))
		var thigh: Basis = turn.call("thigh" + side)
		var shin: Basis = turn.call("shin" + side)
		var socket: Vector3 = root + hip * Vector3((1.0 if i == 0 else -1.0) * 0.09 * rig.design.hips, 0, 0)
		var knee: Vector3 = socket + thigh * Vector3.DOWN * 0.42 * rig.leg
		rig.put("thigh" + side, socket, thigh)
		rig.put("shin" + side, knee, shin)
		rig.put("shoe" + side, knee + shin * Vector3.DOWN * 0.41 * rig.leg, turn.call("shoe" + side))
