extends Node
## Check: Oxgate's big river in the game (tools/make_oxgate_bigriver.py writes it; cards R01 to R03). The python check reads the
## map; this one plays it. The host only, with the real map:
##     -- --host --bigriver --map=base:region --port=24601
##     ... --bigriver-only=ground       the land only (no boat, swimmer or walker)
##     ... --bigriver-break=reef        a made fault: a bar of ground 0.5 m over the water across the channel at the join with the
##                                      gorge, z 7550 (a fill earthwork added to the map before the city is built): B1 must FAIL
##     ... --bigriver-break=seamreef    the same bar 160 m before the river's last built place: B1 must FAIL
##     ... --bigriver-break=wettown     an ordinary Oxgate square dug under the sea: B2 must FAIL (the arm's walls and the park's own squares are left out of B2)
##     ... --bigriver-break=ridge       the land beside the river's west bank stands 25 m higher (a fill added): B3 must FAIL
##     ... --bigriver-break=armlow   the deck over the smaller arm lowered to 7 m: B2 must FAIL; =armpool a pool dug 44 m outside that arm's cut: B1 must FAIL; =armwide the corners of its mouth dug away: B5 must FAIL
## Checks:
##   B1 no reef, no dry pocket: along the river's middle from the gorge below Main to 120 m short of the end, and across the water
##      at five places, the game's ground is under the water by 2.5 m (the middle) or 0.5 m (across); the lattice every 40 m over the
##      line and 300 m beyond it has no wet place outside the line (a pit the earthwork did not mean)
##   B2 nothing wet that was dry: no corner or place of an Oxgate square, and no place of a road or railway within the box, is under
##      the water
##   B3 the banks in the game: every 10 m round the line, across the face metre by metre, none steeper than 27.5 degrees
##   B4 a motorboat from the gorge below Main's bridge, under it, up the river to 120 m short of its end and back, never aground
##   B5 a swimmer climbs out on both banks at places along the river, with no key but forward
##   B6 a person walks up the steepest bank, from the bed's edge to the top
##   B7 the plain deck of row_4_1 (R02): the road is one road over the river, on 500 m of deck 24 m up; a person runs it both ways, from
##      the land before it to the land past it, on its surface: never under it, and over nothing stood on it
##     ... --bigriver-only=face         the land and B6b, the walk up the steepest square of it
##     ... --bigriver-only=deck         the land and B7; --bigriver-break=gap (the deck's solid gone) and =block (a 1 m box on the land before it): B7 must FAIL
## Ends with OXGATE_BIGRIVER_GAME: PASS or FAIL, and exits nonzero on FAIL.

const Movement := preload("res://core/movement.gd")
const NAME := "oxgate_bigriver"
const ARM_ROAD := "col_-5_1"     # the road over the smaller arm's last bridge, 600 m from this river (tools/make_oxgate_arm_bridges.py)
const BOAT := "base:motorboat"
## The river's middle, the way up from the gorge (the final plan's own places, tools/make_oxgate_bigriver.py ARM, reversed): the boat's route.
const MIDDLE := [Vector2(-8300, 7750), Vector2(-8300, 7700), Vector2(-8300, 7650), Vector2(-8300, 7600), Vector2(-8301.1, 7551.1), Vector2(-8302.2, 7501.1), Vector2(-8303.7, 7451.1), Vector2(-8305.9, 7401.2),
	Vector2(-8309.8, 7351.4), Vector2(-8315.9, 7301.7), Vector2(-8324.7, 7252.5), Vector2(-8336.1, 7203.8), Vector2(-8349.7, 7155.7),
	Vector2(-8365.6, 7108.3), Vector2(-8383.7, 7061.7), Vector2(-8404.2, 7016.1), Vector2(-8426.8, 6971.5), Vector2(-8450.7, 6927.6),
	Vector2(-8475.8, 6884.4), Vector2(-8502.3, 6842.0), Vector2(-8529.0, 6799.7), Vector2(-8555.4, 6757.3), Vector2(-8582.1, 6715.0),
	Vector2(-8607.7, 6672.0),
	Vector2(-8630.4, 6627.5), Vector2(-8650.9, 6581.9), Vector2(-8668.6, 6535.1), Vector2(-8682.0, 6487.0), Vector2(-8690.7, 6437.8), Vector2(-8695.5, 6388.0), Vector2(-8697.0, 6338.1), Vector2(-8694.3, 6288.2), Vector2(-8688.2, 6238.5), Vector2(-8680.7, 6189.1), Vector2(-8672.4, 6139.8), Vector2(-8662.7, 6090.8), Vector2(-8653.8, 6041.6), Vector2(-8647.6, 5992.0), Vector2(-8642.6, 5942.2), Vector2(-8640.7, 5892.3), Vector2(-8643.9, 5842.4), Vector2(-8651.6, 5793.0), Vector2(-8664.1, 5744.6), Vector2(-8682.8, 5698.3), Vector2(-8707.6, 5654.9), Vector2(-8737.3, 5614.8), Vector2(-8772.1, 5578.9),
	Vector2(-8787.5, 5566.1), Vector2(-8828.8, 5538.1), Vector2(-8873.4, 5515.6), Vector2(-8920.4, 5498.6), Vector2(-8969.3, 5488.3), Vector2(-9019.1, 5483.7), Vector2(-9069.0, 5483.0), Vector2(-9118.9, 5486.8), Vector2(-9168.2, 5494.9), Vector2(-9217.2, 5504.8), Vector2(-9266.0, 5515.9), Vector2(-9314.2, 5529.0), Vector2(-9362.5, 5542.1), Vector2(-9411.2, 5553.3), Vector2(-9460.1, 5563.8), Vector2(-9509.3, 5572.8), Vector2(-9558.9, 5579.0), Vector2(-9608.7, 5582.9), Vector2(-9658.7, 5584.1), Vector2(-9708.6, 5582.3), Vector2(-9758.3, 5577.0), Vector2(-9807.7, 5569.0), Vector2(-9856.7, 5559.1), Vector2(-9905.2, 5546.8), Vector2(-9953.1, 5532.6), Vector2(-10000.9, 5518.0), Vector2(-10048.9, 5503.9), Vector2(-10096.9, 5489.8), Vector2(-10144.8, 5475.7), Vector2(-10192.8, 5461.6), Vector2(-10221.6, 5453.2)]
const GORGE_START := Vector2(-8335.0, 8120.0)       # in the gorge's water, south of Main's bridge (z 7950)
const NORTH_END := 120.0                            # the river's last built place less this is as far as the boat goes
const SPLIT_AT := 45                                 # the place of MIDDLE that is the split, (-8772.1, 5578.9): W3 starts there
const SWIM_AT := [2, 5, 8, 11, 14, 17, 25, 29, 33, 37, 41, 45, 49, 53, 57, 61, 65, 69, 73]              # places of MIDDLE the swimmers start from, both banks

var main: Node
var me: Node3D
var city: Node
var failed := 0
var said := 0
var line := PackedVector2Array()
var smaller: Array = []         # the smaller arm's cuts to the bed (tools/make_oxgate_arm.py): its water is no pit, and its own check's (tools/oxgate_arm.gd)
var face := 96.0
var bed := -4.0
var _spawned: Array = []
var steep_at := Vector2.ZERO
var steep_dir := Vector2.ZERO
# A KNOWN SHORTFALL, not a limit: 37 squares of 2 m, by their near corner, at the waterline on the gorge's own edge are steeper than 27.5
# degrees: x, and from which z to which. Owner: the gorge's builder, who eases them as a piece of its own; that commit empties JOIN here and in
# tools/make_oxgate_bigriver.py. Until then no worse than 32, and B6b walks a person up the steepest of them.
const JOIN := {-8242: [7540.0, 7560.0], -8240: [7532.0, 7560.0], -8238: [7534.0, 7554.0]}
var tri_slope := 0.0            # the steepest face of the game's ground (a triangle of a 2 m square), where, and which way is uphill
var tri_else := 0.0             # the same, but for the squares of JOIN
var tri_at := Vector2.ZERO
var tri_up := Vector2.ZERO
var tri_h: Array = []


## --bigriver-break=...: a bar of ground (or a ridge) added to the map before the city is built (core/main.gd _ready).
static func made_map(m: Dictionary) -> Dictionary:
	var out := m.duplicate(true)
	var args := OS.get_cmdline_user_args()
	if "--bigriver-break=gap" in args or "--bigriver-break=block" in args:
		return out                # (faults of the deck, made in B7: the ground is left as it is)
	if "--bigriver-break=ridge" in args:
		out["earthworks"].append({"name": "bigriver_break_ridge", "face": 30.0, "levels": [{"how": "fill", "y": 60.0,
			"line": [[-8700.0, 6700.0], [-8450.0, 6700.0], [-8450.0, 7300.0], [-8700.0, 7300.0]]}]})
		print("BIGRIVER --bigriver-break=ridge: the land west of the river at x -8700 to -8450, z 6700 to 7300 filled to 60 m")
		return out
	if "--bigriver-break=armlow" in args:
		for w in out["ways"]:
			if str(w["name"]) == ARM_ROAD:
				for q: Array in w["run"]:
					if q.size() > 2 and float(q[1]) > 5000.0 and float(q[1]) < 5600.0:
						q[2] = minf(float(q[2]), 7.0)
		print("BIGRIVER --bigriver-break=armlow: the deck over the smaller arm 7 m over the water, 7.5 wanted")
		return out
	if "--bigriver-break=armpool" in args:
		out["earthworks"].append({"name": "bigriver_break_armpool", "face": 2.0, "levels": [{"how": "cut", "y": -4.0,
			"line": [[-8180.0, 5410.0], [-8080.0, 5410.0], [-8080.0, 5500.0], [-8180.0, 5500.0]]}]})
		print("BIGRIVER --bigriver-break=armpool: a pool dug 44 m outside the smaller arm's cut, x -8180 to -8080, z 5410 to 5500")
		return out
	if "--bigriver-break=armwide" in args:
		var half: Array = []                # (half a circle of 135 m about the swimmers' place at the split, on the arm's side)
		for a in range(-95, 100, 10):
			var q := Vector2(-8737.3, 5614.8) + Vector2(0.7, -0.714).rotated(deg_to_rad(a)) * 135.0
			half.append([q.x, q.y])
		out["earthworks"].append({"name": "bigriver_break_armwide", "face": 2.0, "levels": [{"how": "cut", "y": -4.0, "line": half}]})
		print("BIGRIVER --bigriver-break=armwide: both corners of the smaller arm's mouth dug away, no bank on that side within 120 m of (-8737, 5615)")
		return out
	if "--bigriver-break=wettown" in args:
		# an ordinary Oxgate square dug 12 m under the sea: B2 must still FAIL on a wet town square (not the arm's walls, not the park's)
		for c in out.get("cells", []):
			var blk := str(c.get("block", ""))
			if "oxgate" in blk and not "oxgate_gorge" in blk and not "oxgate_arm_" in blk and not "oxgate_park_" in blk and float(c["at"][0]) < -80.0:
				var cx := (float(c["at"][0]) - 0.5) * 100.0
				var cz := (float(c["at"][1]) - 0.5) * 100.0
				out["earthworks"].append({"name": "bigriver_break_wettown", "face": 2.0, "levels": [{"how": "cut", "y": -12.0,
					"line": [[cx - 30.0, cz - 30.0], [cx + 30.0, cz - 30.0], [cx + 30.0, cz + 30.0], [cx - 30.0, cz + 30.0]]}]})
				print("BIGRIVER --bigriver-break=wettown: the square [%d, %d] (%s) dug 12 m under the sea" % [int(c["at"][0]), int(c["at"][1]), blk])
				break
		return out
	if "--bigriver-break=noshore" in args:
		# the river filled up with ground over 600 m of its length at the middle of a swimmer's place: no shore there, and no water
		out["earthworks"].append({"name": "bigriver_break_noshore", "face": 6.0, "levels": [{"how": "fill", "y": 6.0,
			"line": [[-8760.0, 5760.0], [-8500.0, 5760.0], [-8500.0, 6180.0], [-8760.0, 6180.0]]}]})
		print("BIGRIVER --bigriver-break=noshore: the water filled in at x -8760 to -8500, z 5760 to 6180")
		return out
	if "--bigriver-break=splitreef" in args:
		# W3 (R03): a reef left at the seam where it opens W2's end, the split at (-8772.1, 5578.9): the same bar across the river there
		var c := Vector2(-8772.1, 5578.9)
		var tt := (Vector2(-8737.3, 5614.8) - Vector2(-8787.5, 5566.1)).normalized()
		var nn := Vector2(-tt.y, tt.x)
		var sbar: Array = []
		for pr in [[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]]:
			var q: Vector2 = c + nn * (110.0 * float(pr[0])) + tt * (20.0 * float(pr[1]))
			sbar.append([q.x, q.y])
		out["earthworks"].append({"name": "bigriver_break_splitreef", "face": 4.0, "levels": [{"how": "fill", "y": 0.5, "line": sbar}]})
		print("BIGRIVER --bigriver-break=splitreef: a bar of ground 0.5 m over the water across the river at the split")
		return out
	var bar: Array = [[-8420.0, 7530.0], [-8180.0, 7530.0], [-8180.0, 7570.0], [-8420.0, 7570.0]]
	if "--bigriver-break=seamreef" in args:
		bar = [[-8709.6, 5797.2], [-8553.7, 5641.9], [-8582.0, 5613.6], [-8737.8, 5768.9]]
	out["earthworks"].append({"name": "bigriver_break_reef", "face": 4.0, "levels": [{"how": "fill", "y": 0.5, "line": bar}]})
	print("BIGRIVER --bigriver-break: a bar of ground 0.5 m over the water across the channel at %s" % [bar[0]])
	return out


func run(m: Node) -> void:
	main = m
	name = "OxgateBigriverTool"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	Hooks.on("entity_spawned", func(info): _spawned.append(info["entity"]))
	var args := OS.get_cmdline_user_args()
	var rec: Dictionary = {}
	for e in city.map.get("earthworks", []):
		if str(e.get("name", "")).begins_with("oxgate_arm") and str(e["levels"][0]["how"]) == "cut" and float(e["levels"][0]["y"]) <= bed:
			smaller.append(PackedVector2Array(e["levels"][0]["line"].map(func(q): return Vector2(q[0], q[1]))))
		if str(e.get("name", "")) == NAME:
			rec = e
	if rec.is_empty():
		_say(false, "B0 the map has the earthwork %s (map %s)" % [NAME, main.map_id])
		_end()
		return
	face = float(rec["face"])
	bed = float(rec["levels"][0]["y"])
	for p in rec["levels"][0]["line"]:
		line.append(Vector2(float(p[0]), float(p[1])))
	print("BIGRIVER the earthwork: face %.0f m, bed %.1f, %d places in its line; the water at the join %.2f" % [face, bed, line.size(), city.water_at(-8300.0, 7500.0)])
	await _put(Vector3(-8300.0, 2.0, 7700.0), Vector3(0, 0, -1))
	_ground()
	_dry()
	_banks()
	_triangles()
	if "--bigriver-only=pictures" in args:
		await _pictures()
		get_tree().quit(0)
		return
	if "--bigriver-only=ground" in args:
		_end()
		return
	if "--bigriver-only=swim" in args:
		await _swimmers()
		_end()
		return
	if "--bigriver-only=face" in args:
		await _walk_face()
		_end()
		return
	if "--bigriver-only=deck" in args:
		await _deck()
		_end()
		return
	if "--bigriver-only=boat" in args:
		await _boat()
		_end()
		return
	await _boat()
	await _swimmers()
	await _walk_up()
	await _walk_face()
	await _deck()
	_end()


func _h(x: float, z: float) -> float:
	return float(main.ground(Vector3(x, 0.0, z)).y)


func _wet(x: float, z: float) -> bool:
	return _h(x, z) < float(city.water_at(x, z))


## How far inside the line a place is (negative outside). Geometry2D.is_point_in_polygon is wrong at the odd place on a lattice, so the
## side is the majority of three tries a fraction of a metre apart (as tools/oxgate_water.gd).
func _depth(p: Vector2) -> float:
	var best := INF
	var n := line.size()
	for i in n:
		best = minf(best, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, line[i], line[(i + 1) % n])))
	var votes := 0
	for jit in [Vector2.ZERO, Vector2(0.37, 0.11), Vector2(-0.21, 0.29)]:
		votes += 1 if Geometry2D.is_point_in_polygon(p + jit, line) else 0
	return sqrt(best) if votes >= 2 else -sqrt(best)


func _over_arm(p: Vector2) -> bool:
	return smaller.any(func(l): return Geometry2D.is_point_in_polygon(p, l))


func _tangent(k: int) -> Vector2:
	var a: Vector2 = MIDDLE[maxi(0, k - 1)]
	var b: Vector2 = MIDDLE[mini(MIDDLE.size() - 1, k + 1)]
	return (b - a).normalized()


# ---- B1: no reef, no dry pocket ------------------------------------------------------------------------------------------
func _ground() -> void:
	var worst := -INF
	var worst_at := Vector2.ZERO
	var n := 0
	var bad: Array = []
	var gz := 8100.0
	while gz > 7700.0:              # the gorge's own water, below Main's bridge up to the join
		var h := _h(-8300.0, gz)
		n += 1
		if h > -2.5:
			bad.append("(-8300, %.0f) %.2f m" % [gz, h])
		worst = maxf(worst, h)
		gz -= 20.0
	for k in MIDDLE.size() - 1:
		var a: Vector2 = MIDDLE[k]
		var b: Vector2 = MIDDLE[k + 1]
		var last := k == MIDDLE.size() - 2
		var s := 0.0
		while s < a.distance_to(b) - 0.1:
			var p := a.lerp(b, s / a.distance_to(b))
			s += 10.0
			if last and s > a.distance_to(b) - NORTH_END:
				continue
			var h := _h(p.x, p.y)
			n += 1
			if h > -2.5:
				bad.append("(%.0f, %.0f) %.2f m" % [p.x, p.y, h])
			if h > worst:
				worst = h
				worst_at = p
	var across := -INF
	var across_at := Vector2.ZERO
	for k in MIDDLE.size() - 4:
		var t := _tangent(k)
		var nrm := Vector2(-t.y, t.x)
		for f in [-45.0, -25.0, 0.0, 25.0, 45.0]:
			var p: Vector2 = MIDDLE[k] + nrm * f
			var h := _h(p.x, p.y)
			n += 1
			if h > across:
				across = h
				across_at = p
	# The lattice over the line and 300 m beyond: nothing wet outside the line, none dry inside it past the face.
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for p in line:
		lo = Vector2(minf(lo.x, p.x), minf(lo.y, p.y))
		hi = Vector2(maxf(hi.x, p.x), maxf(hi.y, p.y))
	var pits: Array = []
	var up_in: Array = []
	var looked := 0
	var z := lo.y - 300.0
	while z <= hi.y + 300.0:
		var x := lo.x - 300.0
		while x <= hi.x + 300.0:
			var d := _depth(Vector2(x, z))
			var h := _h(x, z)
			looked += 1
			if d < -2.0 and h < 0.0 and z < 7550.0 and x > -10050.0 and not _over_arm(Vector2(x, z)):      # (past the map's west edge the game's world is its sea: the water runs on there as the lake's does; the check holds the map's own ground)
				pits.append("(%.0f, %.0f) %.1f m, %.0f m outside" % [x, z, h, -d])
			if d >= face + 1.0 and h > bed + 0.05:
				up_in.append("(%.0f, %.0f) %.2f m" % [x, z, h])
			x += 40.0
		z += 40.0
	_say(bad.is_empty() and across < -0.5 and pits.is_empty() and up_in.is_empty() and n > 100,
		"B1 %d places of the middle (the gorge from z 8100 and the river's), the highest %.2f m at (%.0f, %.0f) (under -2.5 wanted); across the water at five places every 100 m, the highest %.2f m at (%.0f, %.0f) (under -0.5 wanted); %d lattice places over the line and 300 m round it: %d wet outside it%s, %d dry inside it past the face%s%s" % [
			n, worst, worst_at.x, worst_at.y, across, across_at.x, across_at.y, looked, pits.size(), (" (the first " + pits[0] + ")") if not pits.is_empty() else "", up_in.size(), (" (the first " + up_in[0] + ")") if not up_in.is_empty() else "",
			("; up in the middle: " + ", ".join(bad.slice(0, 4))) if not bad.is_empty() else ""])


# ---- B2: nothing wet that was dry ---------------------------------------------------------------------------------------------
func _dry() -> void:
	var town: Array = []
	for c in city.map.get("cells", []):
		if "oxgate" in str(c.get("block", "")) and not "oxgate_gorge" in str(c.get("block", "")) and not "oxgate_arm_" in str(c.get("block", "")) and not "oxgate_park_" in str(c.get("block", "")):     # (the smaller arm's own walls and the park's landing, dock and pier stand in water by design; the check got looser here, Iteration 1053)
			town.append(Vector2i(int(c["at"][0]), int(c["at"][1])))
	var cs: float = city.cell_size
	var looked := 0
	var wet: Array = []
	var closest := INF
	for k: Vector2i in town:
		for v in 5:
			for u in 5:
				var x := (k.x - 0.5 + u * 0.25) * cs
				var z := (k.y - 0.5 + v * 0.25) * cs
				looked += 1
				closest = minf(closest, -_depth(Vector2(x, z)))
				if _wet(x, z):
					wet.append("an Oxgate square [%d, %d] at (%.0f, %.0f), %.2f m" % [k.x, k.y, x, z, _h(x, z)])
	var ways := 0
	var way_close := INF
	var way_close_name := ""
	for w in city.map.get("ways", []) + city.map.get("lines", []):
		var r: Array = w.get("run", [])
		for n in r.size():
			var a := Vector2(float(r[n][0]), float(r[n][1]))
			var b := a if n + 1 >= r.size() else Vector2(float(r[n + 1][0]), float(r[n + 1][1]))
			if not (a.x > -10300.0 and a.x < -7700.0 and a.y > 5200.0 and a.y < 7750.0):
				continue
			if str(w.get("name", "")) == "row_4_1" and r[n].size() > 2 and n + 1 < r.size() and r[n + 1].size() > 2 and a.x > -8951.0 and a.x < -8449.0:
				continue                # (the plain deck over the river, B7)
			if str(w.get("name", "")) == "col_-6_1" and r[n].size() > 2 and n + 1 < r.size() and r[n + 1].size() > 2 and a.y > 5349.0 and a.y < 5851.0:
				continue                # (the plain deck over W3, B7)
			var steps := maxi(1, int(a.distance_to(b) / 5.0))
			for s in steps:
				var p := a.lerp(b, float(s) / steps)
				if str(w.get("name", "")) == ARM_ROAD and r[n].size() > 2 and n + 1 < r.size() and r[n + 1].size() > 2 and minf(r[n][2], r[n + 1][2]) >= 7.5 and _over_arm(p):
					continue            # (its deck over the smaller arm, high enough for a boat)
				ways += 1
				var d := _depth(p)
				if -d < way_close:
					way_close = -d
					way_close_name = str(w.get("name", "?"))
				if _wet(p.x, p.y) or d > -60.0:
					wet.append("%s at (%.0f, %.0f), %.2f m, %.0f m from the line" % [w.get("name", "?"), p.x, p.y, _h(p.x, p.y), -d])
	_say(wet.is_empty() and town.size() >= 150 and ways > 50,
		"B2 %d places of %d Oxgate squares (the nearest %.0f m from the line) and %d places of ways near the river, every 5 m (the nearest, %s, %.0f m from the line): %s" % [
			looked, town.size(), closest, ways, way_close_name, way_close, "none wet, none within 60 m" if wet.is_empty() else "wet: " + "; ".join(wet.slice(0, 5))])


# ---- B3: the banks ------------------------------------------------------------------------------------------------------------
func _banks() -> void:
	var limit := tan(deg_to_rad(27.5))
	var steep := 0.0
	var over := 0
	var n := 0
	for k in line.size():
		var a: Vector2 = line[k]
		var b: Vector2 = line[(k + 1) % line.size()]
		var L := a.distance_to(b)
		if L < 0.5:
			continue
		var nrm := Vector2(-(b.y - a.y), b.x - a.x) / L
		if _depth(a.lerp(b, 0.5) + nrm * 3.0) < 0.0:
			nrm = -nrm
		var s := 0.0
		while s < L:
			var p := a.lerp(b, s / L)
			s += 10.0
			if p.y > 7560.0:      # (the join's own few metres, the gorge's park and spur, are the gorge's)
				continue
			n += 1
			var last := _h(p.x - nrm.x * 2.0, p.y - nrm.y * 2.0)
			var worst := 0.0
			for d in range(-1, int(face) + 4):
				var q := p + nrm * d
				var h := _h(q.x, q.y)
				worst = maxf(worst, absf(h - last))
				last = h
			if worst > limit:
				over += 1
			if worst > steep:
				steep = worst
				steep_at = p
				steep_dir = nrm
	var prof: Array = []
	for d in range(-1, int(face) + 4, 4):
		var q := steep_at + steep_dir * d
		prof.append("%.1f" % _h(q.x, q.y))
	var fine: Array = []
	var lastf := _h(steep_at.x, steep_at.y)
	for d in range(-3, int(face) + 4):
		var q := steep_at + steep_dir * d
		var hh := _h(q.x, q.y)
		if absf(hh - lastf) > 0.9:
			fine.append("d=%d %.2f->%.2f" % [d, lastf, hh])
		lastf = hh
	print("BIGRIVER B3 the metres where it jumps over 0.9 m: %s" % " ".join(fine))
	print("BIGRIVER B3 the steepest bank at (%.0f, %.0f), the ground every 4 m inward: %s" % [steep_at.x, steep_at.y, " ".join(prof)])
	_say(steep <= limit and steep > 0.05,
		"B3 the banks in the game: %d places round the line every 10 m, across the face metre by metre: the steepest falls %.2f m in a metre (%.1f degrees) at (%.0f, %.0f), %d steeper than 27.5 degrees (the builder's arithmetic: 26.8)" % [
			n, steep, rad_to_deg(atan(steep)), steep_at.x, steep_at.y, over])


## The steepest actual face of the ground (core/square.gd _ground_faces: 2 m squares on even metres, two triangles a-b-c and a-c-d), found
## across the face every 10 m round the line, both triangles of each square (Codex: one direction across the bank misses the slope along the river).
func _triangles() -> void:
	var seen := {}
	var n := 0
	for k in line.size():
		var a: Vector2 = line[k]
		var b: Vector2 = line[(k + 1) % line.size()]
		var L := a.distance_to(b)
		if L < 0.5:
			continue
		var nrm := Vector2(-(b.y - a.y), b.x - a.x) / L
		if _depth(a.lerp(b, 0.5) + nrm * 3.0) < 0.0:
			nrm = -nrm
		var s := 0.0
		while s < L:
			var q0 := a.lerp(b, s / L)
			s += 1.0
			if q0.y > 7560.0:
				continue
			for d in range(-2, int(face) + 6):
				var q := q0 + nrm * d
				seen[Vector2i(int(floorf(q.x / 2.0)) * 2, int(floorf(q.y / 2.0)) * 2)] = true
	var todo: Array = seen.keys()
	while not todo.is_empty():          # (the squares between two sections where the line bends, and by z 7560: every square of the face, as the map's check asks them)
		var at: Vector2i = todo.pop_back()
		for by: Vector2i in [Vector2i(2, 0), Vector2i(-2, 0), Vector2i(0, 2), Vector2i(0, -2)]:
			var next := at + by
			if seen.has(next) or next.y > 7560:
				continue
			var deep := _depth(Vector2(next) + Vector2.ONE)
			if deep >= 0.0 and deep <= face:
				seen[next] = true
				todo.append(next)
	for key: Vector2i in seen:
		var gx := float(key.x)
		var gz := float(key.y)
		if (absf(gz - 6350.0) < 16.0 and gx > -8960.0 and gx < -8440.0) or (absf(gx + 9650.0) < 16.0 and gz > 5340.0 and gz < 5860.0):
			continue                # (the deck's road verge: open country meets a way steeply, core/ways.gd shaped, card Q63; it is the road's, not the bank's)
		n += 1
		var ha := _h(gx, gz)
		var hb := _h(gx + 2.0, gz)
		var hc := _h(gx + 2.0, gz + 2.0)
		var hd := _h(gx, gz + 2.0)
		# a-b-c: (0,0) (2,0) (2,2); a-c-d: (0,0) (2,2) (0,2): the gradient of each plane in x and z
		var g1 := Vector2((hb - ha) / 2.0, (hc - hb) / 2.0)
		var g2 := Vector2((hc - hd) / 2.0, (hd - ha) / 2.0)
		var join: bool = JOIN.has(key.x) and gz >= JOIN[key.x][0] and gz <= JOIN[key.x][1]
		for g: Vector2 in [g1, g2]:
			if not join:
				tri_else = maxf(tri_else, g.length())
			if g.length() > tri_slope:
				tri_slope = g.length()
				tri_at = Vector2(gx + 1.0, gz + 1.0)
				tri_up = g.normalized()
				tri_h = [ha, hb, hc, hd]
	print("BIGRIVER B3 the steepest triangle of the ground at (%.0f, %.0f): %.1f degrees, %d squares looked at; its corners a b c d: %s" % [tri_at.x, tri_at.y, rad_to_deg(atan(tri_slope)), n, tri_h])
	_say(tri_else <= tan(deg_to_rad(27.5)) and tri_else > 0.05 and tri_slope <= tan(deg_to_rad(32.0)), "B3b no face of the game's ground steeper than 27.5 degrees: both triangles of all %d squares of the face, the steepest %.1f degrees, but for the 37 named at the waterline by the gorge (32 at most), and with them %.2f degrees at (%.0f, %.0f)" % [n, rad_to_deg(atan(tri_else)), rad_to_deg(atan(tri_slope)), tri_at.x, tri_at.y])


# ---- B4: the boat ------------------------------------------------------------------------------------------------------------
func _boat() -> void:
	var at := GORGE_START
	var out := Vector2(0, -1)
	await _put(Vector3(at.x - 6.0, 1.0, at.y), Vector3(out.x, 0, out.y))
	_spawned.clear()
	var v: Node3D = main.spawn_entity({"id": BOAT, "xform": Transform3D(Basis.looking_at(-Vector3(out.x, 0, out.y), Vector3.UP), Vector3(at.x, float(city.water_at(at.x, at.y)) + 0.3, at.y)), "transient": true})
	await _wait(2.0)
	if v == null:
		_say(false, "B4 a motorboat is put in the gorge")
		return
	await _board(v)
	if me.vehicle != v:
		_say(false, "B4 the host gets in the boat (in %s)" % [me.vehicle])
		return
	print("BIGRIVER B4 the boat at (%.0f, %.0f), %.2f m of water under its middle" % [v.global_position.x, v.global_position.z, float(city.water_at(at.x, at.y)) - _h(at.x, at.y)])
	var legs: Array = [Vector2(-8335.0, 7950.0)]
	var last := 0                                       # (the boat goes up to the map's west edge, x -10049, 120 m short of it: past it the water runs on as the sea's, where a boat is held by the world's edge)
	for k in MIDDLE.size():
		if MIDDLE[k].distance_to(Vector2(-10048.9, 5503.9)) < MIDDLE[last].distance_to(Vector2(-10048.9, 5503.9)):
			last = k
	var end: Vector2 = MIDDLE[last]
	var before: Vector2 = MIDDLE[last - 1]
	var stop := end + (before - end).normalized() * NORTH_END
	for k in last:
		if MIDDLE[k].distance_to(end) > NORTH_END + 20.0:         # (no place inside the stop's 120 m: the boat turns back there, not at the slope)
			legs.append(MIDDLE[k])
	legs.append(stop)
	var back: Array = legs.duplicate()
	back.reverse()
	back.append(Vector2(-8335.0, 8100.0))
	var res_out: Dictionary = await _drive(v, legs, "up", stop)
	var res_back: Dictionary = await _drive(v, back.slice(1), "down", Vector2(-8335.0, 8100.0))
	me.auto_drive = Vector3(0, 0, 0)
	print("BIGRIVER B4 the farthest the boat went back from its goal: up %.1f m, down %.1f m (25 at most: it turns once, at the goal)" % [res_out["back"], res_back["back"]])
	var ok: bool = res_out["reached"] and res_back["reached"] and res_out["aground"] == 0 and res_back["aground"] == 0 and v.global_basis.y.dot(Vector3.UP) > 0.8 and res_out["back"] < 25.0 and res_back["back"] < 25.0
	_say(ok, "B4 the motorboat from the gorge at z %.0f, under Main's bridge, up the river to 120 m short of its end at (%.0f, %.0f): %s in %.0f s, aground in %d steps, the least under its keel %.2f m at (%.0f, %.0f); and back down to z 8100: %s in %.0f s, aground in %d steps, the least under its keel %.2f m at (%.0f, %.0f); health %.0f" % [
		GORGE_START.y, stop.x, stop.y, "there" if res_out["reached"] else "short (stuck at (%.0f, %.0f))" % [res_out["at"].x, res_out["at"].y], res_out["time"], res_out["aground"], res_out["least"], res_out["least_at"].x, res_out["least_at"].y,
		"there" if res_back["reached"] else "short (stuck at (%.0f, %.0f))" % [res_back["at"].x, res_back["at"].y], res_back["time"], res_back["aground"], res_back["least"], res_back["least_at"].x, res_back["least_at"].y, v.health])
	me._use()
	await _wait(1.0)
	v.queue_free()


func _board(v: Node3D) -> void:
	for side in [-2.6, 2.6, -3.5, 3.5]:
		me.velocity = Vector3.ZERO
		me.global_position = v.to_global(Vector3(side, 0.5, 0.0))
		await _wait(0.5)
		me._use()
		await _wait(0.8)
		if me.vehicle == v:
			return


func _drive(v: Node3D, places: Array, what: String, goal := Vector2.INF) -> Dictionary:
	var b: Dictionary = v.boat
	var t := 0.0
	var aground := 0
	var least := INF
	var least_at := Vector2.ZERO
	var next := 0
	var last_log := -10.0
	var last_pos := Vector2(v.global_position.x, v.global_position.z)
	var still := 0.0
	var nearest := INF                  # the closest it has been to `goal`, and how far back from that it has ever gone (the turns are the route's, not the boat's)
	var back := 0.0
	while next < places.size() and t < 600.0:
		var pos := Vector2(v.global_position.x, v.global_position.z)
		if goal != Vector2.INF:
			nearest = minf(nearest, pos.distance_to(goal))
			back = maxf(back, pos.distance_to(goal) - nearest)
		var target: Vector2 = places[next]
		if pos.distance_to(target) < 30.0:
			next += 1
			continue
		var fwd := Vector2(v.global_basis.z.x, v.global_basis.z.z).normalized()
		var side := Vector2(v.global_basis.x.x, v.global_basis.x.z).normalized()
		var want := (target - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		var thr := 1.0 if absf(err) < 0.7 else 0.45
		me.auto_drive = Vector3(thr, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var under := INF
		for p_local: Vector3 in b["hull"]:
			var p: Vector3 = v.global_transform * p_local
			under = minf(under, p.y - _h(p.x, p.z))
		if under < least:
			least = under
			least_at = pos
		if float(v.afloat_stats.get("aground", 0.0)) > 0.0:
			aground += 1
			print("BIGRIVER B4 %s AGROUND at (%.0f, %.0f) after %.1f s: %.2f m under the keel" % [what, pos.x, pos.y, t, under])
		if t - last_log >= 2.0:
			last_log = t
			print("BIGRIVER B4 %s t %.0f (%.0f, %.0f) %.1f m/s, %.2f m under the keel, the water %.2f m deep, heading for (%.0f, %.0f)" % [what, t, pos.x, pos.y, v.linear_velocity.length(), under, float(city.water_at(pos.x, pos.y)) - _h(pos.x, pos.y), target.x, target.y])
			still = still + 2.0 if pos.distance_to(last_pos) < 3.0 else 0.0
			last_pos = pos
			if still >= 20.0:
				break
	if next >= places.size():      # (the last place reached: brake, the boat comes to rest well short of the end's slope)
		me.auto_drive = Vector3(-1.0, 0.0, 0.0)
		var braked := 0.0
		while braked < 4.0:             # (the ground is watched through the braking too: Codex found it was not)
			await get_tree().physics_frame
			braked += 1.0 / 60.0
			var under_b := INF
			for p_local: Vector3 in b["hull"]:
				var pb: Vector3 = v.global_transform * p_local
				under_b = minf(under_b, pb.y - _h(pb.x, pb.z))
			if under_b < least:
				least = under_b
				least_at = Vector2(v.global_position.x, v.global_position.z)
			if float(v.afloat_stats.get("aground", 0.0)) > 0.0:
				aground += 1
		me.auto_drive = Vector3(0, 0, 0)
	return {"reached": next >= places.size(), "back": back, "time": t, "aground": aground, "least": least, "least_at": least_at, "at": Vector2(v.global_position.x, v.global_position.z)}


# ---- B5: swimmers out ---------------------------------------------------------------------------------------------------------
func _swimmers() -> void:
	var s: Dictionary = Movement.conf()["swim"]
	var outs: Array = []
	var good := 0
	var tried := 0
	for k: int in SWIM_AT:
		for sgn: float in [1.0, -1.0]:
			var t := _tangent(k)
			var nrm := Vector2(-t.y, t.x) * sgn
			var start := Vector2.INF
			var corner := 0                      # (how far the nearest bank is, where a swimmer was sent to it)
			for d in range(20, 120, 2):          # the water's edge on this side, then 20 m back in
				var q: Vector2 = MIDDLE[k] + nrm * d
				if float(city.water_at(q.x, q.y)) - _h(q.x, q.y) < 0.3:
					start = MIDDLE[k] + nrm * (d - 20.0)
					break
			if start == Vector2.INF and _over_arm(MIDDLE[k] + nrm * 118.0):      # (that way lies the smaller arm's mouth: to the nearest bank on that side, a corner of the mouth, as a player goes)
				var least := 120
				for a in range(-85, 90, 5):
					var way := (Vector2(-t.y, t.x) * sgn).rotated(deg_to_rad(a))
					for d in range(20, least, 2):
						var q: Vector2 = MIDDLE[k] + way * d
						if float(city.water_at(q.x, q.y)) - _h(q.x, q.y) < 0.3:
							least = d
							nrm = way
							start = MIDDLE[k] + way * (d - 20.0)
							break
				corner = least
			if start == Vector2.INF:
				outs.append("(%.0f, %.0f) side %d: no shore within 120 m" % [MIDDLE[k].x, MIDDLE[k].y, int(sgn)])
				tried += 1                  # (a missing shore is a place tried and failed, not a place skipped)
				continue
			tried += 1
			var water: float = float(city.water_at(start.x, start.y))
			await _put(Vector3(start.x, water - float(s["float"]), start.y), Vector3(nrm.x, 0, nrm.y))
			await _wait(1.0)
			var swam: bool = me.stance == "swim"
			Input.action_press("move_fwd")
			var tt := 0.0
			while tt < 120.0:
				await get_tree().physics_frame
				tt += 1.0 / 60.0
				var here := Vector2(me.global_position.x, me.global_position.z)
				if me.stance == "" and me.is_on_floor() and _h(here.x, here.y) > water + 1.0:
					break
			Input.action_release("move_fwd")
			var here := Vector2(me.global_position.x, me.global_position.z)
			var out_ok: bool = swam and me.stance == "" and me.is_on_floor() and _h(here.x, here.y) > water + 1.0
			good += int(out_ok)
			outs.append("(%.0f, %.0f) %s: %s, %s after %.0f s, %.1f m over the water" % [MIDDLE[k].x, MIDDLE[k].y, "east" if sgn > 0 else "west", "swam" if swam else "NOT swimming ('%s')" % me.stance, "out on its feet" if out_ok else "STILL IN ('%s')" % me.stance, tt, _h(here.x, here.y) - water])
			if corner > 0:                       # (said each time, so that a second one sent this way shows)
				outs[-1] += " (SENT TO THE NEAREST BANK, %d m off at a corner of the smaller arm's mouth: from 20 m short of it, %.0f m to where they stand)" % [corner, start.distance_to(here)]
			print("BIGRIVER B5 %s" % outs[-1])
	_say(good == tried and tried == SWIM_AT.size() * 2, "B5 swimmers out at %d of %d bank places tried (all %d wanted): %s" % [good, tried, SWIM_AT.size() * 2, "; ".join(outs)])


# ---- B6: up the steepest bank ---------------------------------------------------------------------------------------------------
func _walk_up() -> void:
	var p := steep_at
	var nrm := steep_dir
	var foot := p
	var low := INF
	for d in range(0, int(face) + 1):
		var q := p + nrm * d
		var h := _h(q.x, q.y)
		if h < low - 0.01:
			low = h
			foot = q
	var top := p - nrm * 6.0
	var top_h := _h(top.x, top.y)
	await _put(Vector3(foot.x, low + 0.2, foot.y), Vector3(-nrm.x, 0, -nrm.y))
	await _wait(1.0)
	Input.action_press("move_fwd")
	var t := 0.0
	while t < 90.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var here := Vector2(me.global_position.x, me.global_position.z)
		if here.distance_to(foot) >= foot.distance_to(top) - 1.0:
			break
	Input.action_release("move_fwd")
	var here := Vector2(me.global_position.x, me.global_position.z)
	var ok := here.distance_to(top) < 6.0 and me.global_position.y > top_h - 1.0           # (the intended bank top, not any distance in any direction)
	_say(ok, "B6 up the steepest bank at (%.0f, %.0f): from its foot (%.0f, %.0f) at %.1f m toward the top %.0f m off at %.1f m: %s after %.0f s, at (%.0f, %.0f), %.1f m" % [
		p.x, p.y, foot.x, foot.y, low, foot.distance_to(top), top_h, "at the top" if ok else "SHORT", t, here.x, here.y, me.global_position.y])


# ---- B6b: up the steepest actual face -------------------------------------------------------------------------------------------
func _walk_face() -> void:
	var foot := tri_at - tri_up * 14.0
	var top := tri_at + tri_up * 14.0
	await _put(Vector3(foot.x, _h(foot.x, foot.y) + 0.2, foot.y), Vector3(tri_up.x, 0, tri_up.y))
	await _wait(1.0)
	Input.action_press("move_fwd")
	var t := 0.0
	while t < 40.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if Vector2(me.global_position.x, me.global_position.z).distance_to(top) < 2.0:
			break
	Input.action_release("move_fwd")
	var here := Vector2(me.global_position.x, me.global_position.z)
	_say(here.distance_to(top) < 6.0, "B6b up the steepest face of the ground (%.1f degrees at (%.0f, %.0f)): 28 m straight up it from (%.0f, %.0f): %s after %.0f s, %.1f m from the top mark, %.1f m up" % [
		rad_to_deg(atan(tri_slope)), tri_at.x, tri_at.y, foot.x, foot.y, "at the top" if here.distance_to(top) < 6.0 else "SHORT", t, here.distance_to(top), me.global_position.y - _h(foot.x, foot.y)])


# ---- B7: the plain deck over the river ---------------------------------------------------------------------------------------------
func _deck() -> void:
	await _deck_one("row_4_1", true, 6350.0, -8950.0, -8450.0, "row_4_1 over W2")
	await _deck_one("col_-6_1", false, -9650.0, 5350.0, 5850.0, "col_-6_1 over W3")


## One road's plain deck: `along_x` says which way it runs, `at` the line it runs on, a to b its two ends along it.
func _deck_one(road: String, along_x: bool, at: float, a_end: float, b_end: float, label: String) -> void:
	var decked := 0.0
	var low := INF
	var spans := 0
	for way: Dictionary in city.ways.list:
		if way["name"] != road:
			continue
		var keys: Array = way["keys"]
		for n in keys.size() - 1:
			if city.ways.is_deck(keys[n], keys[n + 1]):
				var pa: Vector3 = city.corner_pos(keys[n])
				var pb: Vector3 = city.corner_pos(keys[n + 1])
				var ca: float = pa.x if along_x else pa.z
				var cb: float = pb.x if along_x else pb.z
				if ca > a_end - 1.0 and cb < b_end + 1.0:
					decked += absf(cb - ca)
					spans += 1
					low = minf(low, minf(pa.y, pb.y) - 1.6)
	var legs: Array = []
	for way in [1.0, -1.0]:              # (both ways, from the land before the deck to the land past it: Codex, the joins were left out)
		legs.append(await _cross_deck(way, along_x, at, a_end, b_end))
	var walked: bool = legs[0]["arrived"] and legs[1]["arrived"]
	var worst: float = minf(legs[0]["worst"], legs[1]["worst"])
	var most: float = maxf(legs[0]["most"], legs[1]["most"])
	_say(walked and absf(decked - 500.0) < 1.0 and low > 7.5 and worst > -0.5 and most < 0.6,
		"B7 %s over the river on a plain deck: %.0f m of deck in %d spans, %.1f m clear over the water at the least (a boat wants 7.5); a person runs it from 20 m before one end to 20 m past the other: east to (%.0f), %.0f s, west to (%.0f), %.0f s, %.2f to %.2f m against its surface and the land's at the joins" % [
			label, decked, spans, low, legs[0]["x"], legs[0]["t"], legs[1]["x"], legs[1]["t"], worst, most])


## A run over row_4_1's deck, east (1) or west (-1), its feet against the road's own height all the way: over the deck the straight line
## between its ends, on the land beyond them the land. --bigriver-break=gap (the deck's solid gone) and =block (a 1 m box over it) must FAIL.
func _cross_deck(way: float, along_x: bool, at: float, a_end: float, b_end: float) -> Dictionary:
	var y0: float = city.height(a_end if along_x else at, at if along_x else a_end)
	var y1: float = city.height(b_end if along_x else at, at if along_x else b_end)
	var start := a_end - 20.0 if way > 0.0 else b_end + 20.0
	var stop := b_end + 20.0 if way > 0.0 else a_end - 20.0
	var dirv := Vector3(way, 0, 0) if along_x else Vector3(0, 0, way)
	await _put(Vector3(start, city.height(start, at) + 0.6, at) if along_x else Vector3(at, city.height(at, start) + 0.6, start), dirv)
	await _wait(1.5)
	if "--bigriver-break=block" in OS.get_cmdline_user_args():
		var body := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1.0, 1.0, 12.0) if along_x else Vector3(12.0, 1.0, 1.0)
		shape.shape = box
		body.add_child(shape)
		main.add_child(body)
		var bs: float = start + way * 14.0
		body.global_position = Vector3(bs, city.height(bs, at) + 0.5, at) if along_x else Vector3(at, city.height(at, bs) + 0.5, bs)
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	var got := {"arrived": false, "t": 0.0, "x": 0.0, "worst": INF, "most": -INF}
	while got["t"] < 140.0:
		await get_tree().physics_frame
		got["t"] += 1.0 / 60.0
		var px: float = me.global_position.x if along_x else me.global_position.z
		if (px - stop) * way > 0.0:
			got["arrived"] = true
			break
		if "--bigriver-break=gap" in OS.get_cmdline_user_args() and int(got["t"] * 60.0) % 30 == 1:
			for d: Node in main.get_tree().root.find_children("WayDecks", "", true, false):
				d.get_parent().remove_child(d)
				d.queue_free()
		var want: float = lerpf(y0, y1, (px - a_end) / (b_end - a_end)) if px > a_end and px < b_end else float(city.height(px, at) if along_x else city.height(at, px))
		var over: float = me.global_position.y - want
		if me.is_on_floor() or over < -0.5:
			got["worst"] = minf(got["worst"], over)
			got["most"] = maxf(got["most"], over)
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	got["x"] = me.global_position.x if along_x else me.global_position.z
	return got


## Pictures for a look (with a window, in daylight): up the river from the park's bank, and from the bank at the bend. .test/river_pics/.
func _pictures() -> void:
	if DisplayServer.get_name() == "headless":
		print("BIGRIVER pictures: none (headless)")
		return
	var dir := ProjectSettings.globalize_path("res://.test/river_pics")
	DirAccess.make_dir_recursive_absolute(dir)
	get_window().size = Vector2i(1920, 1080)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	Net.ui_open = false
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 65.0
	main.add_child(cam)
	var views := [["r03_the_west_reach", Vector3(-9180.0, 40.0, 5620.0), Vector3(-9500.0, 0.0, 5540.0)],
		["r03_the_edge", Vector3(-9880.0, 36.0, 5640.0), Vector3(-10180.0, 0.0, 5470.0)],
		["r03_the_deck", Vector3(-9700.0, 40.0, 5260.0), Vector3(-9650.0, 15.0, 5580.0)],
		["r02_to_the_split", Vector3(-8520.0, 44.0, 6000.0), Vector3(-8730.0, 0.0, 5620.0)],
		["r02_the_deck", Vector3(-8990.0, 48.0, 6470.0), Vector3(-8560.0, 16.0, 6330.0)],
		["r01_up_the_river", Vector3(-8226.0, 30.0, 7660.0), Vector3(-8440.0, 0.0, 6960.0)],
		["r01_the_bend", Vector3(-8330.0, 38.0, 7290.0), Vector3(-8560.0, 0.0, 6760.0)]]
	for v: Array in views:
		var at: Vector3 = v[1]
		await _put(Vector3(at.x, _h(at.x, at.z) + 1.0, at.z), Vector3(0, 0, -1))
		me.visible = false
		cam.look_at_from_position(Vector3(at.x, maxf(at.y, _h(at.x, at.z) + 3.0), at.z), v[2], Vector3.UP)
		cam.current = true
		await _wait(5.0)
		await RenderingServer.frame_post_draw
		var path: String = dir.path_join(str(v[0]) + ".png")
		var err := get_viewport().get_texture().get_image().save_png(path)
		print("BIGRIVER picture %s: %s" % [v[0], "saved" if err == OK else "NOT SAVED (%d)" % err])
	cam.current = false
	cam.queue_free()
	me.visible = true


func _put(at: Vector3, facing: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	if me.vehicle != null:
		me._use()
		await _wait(0.5)
	me.rotation.y = atan2(-facing.x, -facing.z)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 30.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	me.global_position = at
	me.velocity = Vector3.ZERO
	await get_tree().physics_frame


func _say(ok: bool, what: String) -> void:
	print("BIGRIVER %s: %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	var want := 4 if "--bigriver-only=ground" in OS.get_cmdline_user_args() else 5 if "--bigriver-only=face" in OS.get_cmdline_user_args() else 6 if "--bigriver-only=deck" in OS.get_cmdline_user_args() else (5 if "--bigriver-only=boat" in OS.get_cmdline_user_args() else (5 if "--bigriver-only=swim" in OS.get_cmdline_user_args() else 10))
	print("OXGATE_BIGRIVER_GAME: %s" % ("PASS" if failed == 0 and said >= want else "FAIL (%d failed, %d of %d verdicts)" % [failed, said, want]))
	await _wait(0.3)
	get_tree().quit(1 if failed > 0 or said < want else 0)
