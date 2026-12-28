extends Node
## Check: Oxgate's open water, piece 1, in the game (tools/make_oxgate_water.py writes it; docs/towns/oxgate_brief.md,
## section 1). The python check reads the map; this one plays it. The host only.
##     -- --host --oxwater --map=base:region --port=24931
##     ... --oxwater-only=ground        the land, the far view and the corner map only (no boat, swimmer or car)
##     ... --oxwater-only=face          the land and only the lake face at (-3130, 9790): a swimmer 10 m off it climbs out, a walker goes up it
##     ... --oxwater-only=west          the land and only piece 2's boat run (west to within 50 m of x -4900 and back)
##     ... --oxwater-only=car           the land and the car down the ramp; with a window, also two pictures of the launch
##                                      in .test/river_pics/ (from above, and on foot at the road's corner)
##     ... --oxwater-dump=PATH          also writes the game's ground at the shore, the ramp and the edges to PATH (JSON),
##                                      for holding it to the python tool's own arithmetic
##     ... --oxwater-roll=PATH          also writes the land's roll (core/square.gd: what a bare earthwork takes out by its
##                                      bare_t) every 2 m over each square within 230 m of the shore, to PATH (JSON
##                                      [i, j, [51 x 51 metres, north-west first]]), so the python tool can reckon the game's banks
##     ... --oxwater-break=reef --oxwater-seam   the same bar across the seam of the two pieces instead, x -3400, z 10000 to
##                                      10600 (core/main.gd lets only the reef through): W1 and the west run of W5 must FAIL
##     ... --oxwater-break=reef --oxwater-seam2  the same bar across the seam of pieces 2 and 3, x -4900, z 10200 to 10600:
##                                      W1 and the west run of W5 must FAIL
##     ... --oxwater-break=reef --oxwater-flood  a pit to the bed in one of the smaller arm's own squares, beside its cut: W2 must FAIL
##     ... --oxwater-break=reef         a made fault: a bar of land 0.5 m over the water across the channel at x -2600
##                                      (a fill earthwork added to the map before the city is built): W1 must FAIL, and W5 too
##     ... --oxwater-only=mouth         the land and only the swimmer in the gorge's mouth
##     ... --oxwater-noland             a made fault: a shore place put in open water, in the gorge's mouth; W6's land line must
##                                      FAIL (with --oxwater-only=ground too)
##     ... --oxwater-farwet         a made fault: one more corner east of the gorge's mouth taken as the bed in the far view's own sum, so that it
##                                      draws water on dry land well behind the shore; W4 must FAIL (with --oxwater-only=ground)
##     ... --oxwater-stray          a made fault: the daymark's block looked for 7 squares west, in the lake, not on its named square; W2 must FAIL (the same)
##     ... --oxwater-noturn             a made fault: the swimmer in the mouth does not turn to the land; W6's mouth line must FAIL
## Checks:
##   W1 no reef, dry pocket or wall: the ground past the face is the bed, every 10 m over the piece; along the main
##      river's middle from the shore's south-east corner to the map's edge the water is 2 m deep or more; across the
##      south edge, from z 10200 to 10700, nothing stands over the water
##   W2 nothing wet that was dry: no corner or place of an Oxgate square, and no place of a road or railway within
##      400 m, is under the water within 150 m of the water's line (the gorge at Main is the river's own and is left out)
##   W3 the launch: the game's ground along the ramp's middle is the ramp's own height, the land 2.5 m beside it within
##      1 m, no step where it leaves the road, and 1.5 m of water at its end
##   W4 the far view and the corner map agree with the water: where the ground is wet the corners say wet (counted, and
##      how far inside the true shore the far one stands), and nowhere do they say wet where it is dry
##   W5 a motorboat from the ramp's wet end along the builder's route to the main river, north out of the piece and
##      back, never aground; the depth under its keel logged every 2 s
##   W6 a swimmer climbs out at points along the shore, with no key but forward; every such point has land behind it (in every
##      run, the ground's too); and one in the gorge's open mouth turns to the nearest land and gets out there
##   W7 a person walks up the steepest bank, from the bed's edge to the top
##   W8 a car driven down the ramp gets to the water without being stopped (what happens to it there is logged)
## Ends with OXGATE_WATER_GAME: PASS or FAIL, and exits nonzero on FAIL.

const Buoyancy := preload("res://core/buoyancy.gd")
const Earthworks := preload("res://core/earthworks.gd")
const Movement := preload("res://core/movement.gd")
const NAME := "oxgate_water"
const BOAT := "base:motorboat"
const CAR := "base:sedan"
const SEAM := -3400.0           # where piece 2 joins piece 1
const SEAM2 := -4900.0          # where piece 3 joins piece 2
const SEAM3 := -6700.0          # where piece 4 joins piece 3
const SEAM4 := -8700.0          # where piece 5 joins piece 4
const EDGE_X := -10050.0        # the map's west edge: the water runs off it, as off the south edge
const WEST := -10230.0          # piece 5's line runs this far (past the map's edge)
const EDGE_Z := 10450.0
const ROAD_END := Vector2(-3250.0, 9550.0)
## The builder's route (its claim), from the ramp's wet end out to the main river's middle and north out of the piece.
const ROUTE := [Vector2(-3060, 9880), Vector2(-2100, 9900), Vector2(-1893, 9812), Vector2(-1767, 9107), Vector2(-1604, 8165), Vector2(-1506, 7576), Vector2(-1411, 6987)]
## Shore places to climb out at: on the open shore west to east, and the draw's east side.
const SHORE_AT := [Vector2(-10040, 10062), Vector2(-9900, 10057), Vector2(-9700, 10066), Vector2(-9400, 10042), Vector2(-9100, 10016), Vector2(-8800, 10053), Vector2(-8610, 10064), Vector2(-8434, 10061), Vector2(-7950, 10062), Vector2(-7496, 10084), Vector2(-6994, 10072), Vector2(-6610, 10070), Vector2(-6400, 10088), Vector2(-6000, 10102), Vector2(-5500, 10043), Vector2(-5000, 10092), Vector2(-3600, 9935), Vector2(-4100, 10000), Vector2(-4600, 10045), Vector2(-4880, 10090), Vector2(-3320, 9860), Vector2(-3060, 9745), Vector2(-2943, 9644), Vector2(-2757, 9171), Vector2(-2377, 9652), Vector2(-2054, 8075), Vector2(-1699, 7720)]
## Pieces 2 to 5: from the ramp's wet end west along the open water to within 55 m of the map's west edge, x -10050 (south of the shore's places
## (-3400, 9890), (-3820, 9980), (-4300, 10010), (-4900, 10095), (-5600, 10040), (-6150, 10110), (-6700, 10060), (-7300, 10090), (-7950, 10055), (-8700, 10060)), and back.
const ROUTE_W := [Vector2(-3060, 9880), Vector2(-3300, 10040), Vector2(-3800, 10200), Vector2(-4300, 10250), Vector2(-4900, 10270), Vector2(-5500, 10260), Vector2(-6000, 10270), Vector2(-6400, 10270), Vector2(-6700, 10270), Vector2(-7300, 10270), Vector2(-7900, 10270), Vector2(-8400, 10270), Vector2(-8700, 10270), Vector2(-9300, 10270), Vector2(-9800, 10270), Vector2(-10030, 10270)]
const STEEPEST := Vector2(-3230, 9734)
## The lake's steepest face on the game's own triangles (every 2 m square of the bank, tools/make_oxgate_water.py check 7b): 31.3 degrees
## here against the 27.5 limit, a place the sections' 10 m samples never read (the foot of the face is 52 m out from the line, so a swimmer 10 m off it starts 62 m out, and must get out; a walker must go up it).
const FACE_AT := Vector2(-3130, 9790)
const MOVED := Vector2(-8434, 10061)    # one of SHORE_AT: it was MOUTH until the gorge was run out into the lake there (Windows 763)
const MOUTH := Vector2(-8305, 10052)    # the lake's line across the gorge's mouth: open water both ways
const FAR_EDGE := 10.0                  # W4: a dry place this near real water is the shore's own edge to a far view drawn from corners 100 m apart
const LAND_WITHIN := 60.0               # how far behind the line a shore place's land may begin

var main: Node
var me: Node3D
var city: Node
var failed := 0
var said := 0
var line := PackedVector2Array()
var face := 66.0
var bed := -4.0
var ramp: Array = []
var river: Array = []
var _spawned: Array = []
var dump: Array = []
var shore := PackedVector2Array()
var steep3_at := Vector2(-4957.0, 10095.0)      # (set by W9: piece 3's steepest bank, which W7 walks up as well)
var steep4_at := Vector2(-6806.0, 10064.0)      # (set by W9: piece 4's)
var steep5_at := Vector2(-9856.0, 10056.0)      # (set by W9: piece 5's)


## --oxwater-break=reef: a bar of land across the channel, before the city is built (core/main.gd _ready).
static func made_map(m: Dictionary) -> Dictionary:
	var out := m.duplicate(true)
	if "--oxwater-seam4" in OS.get_cmdline_user_args():     # (the same bar across the seam at x -8700, where piece 5 joins piece 4)
		out["earthworks"].append({"name": "oxwater_break_seam4", "face": 4.0, "levels": [{"how": "fill", "y": 0.5,
			"line": [[-8715.0, 10200.0], [-8685.0, 10200.0], [-8685.0, 10600.0], [-8715.0, 10600.0]]}]})
		print("OXWATER --oxwater-break=reef --oxwater-seam4: a bar of land 0.5 m over the water at x -8715 to -8685, z 10200 to 10600")
		return out
	if "--oxwater-seam3" in OS.get_cmdline_user_args():     # (the same bar across the seam at x -6700, where piece 4 joins piece 3)
		out["earthworks"].append({"name": "oxwater_break_seam3", "face": 4.0, "levels": [{"how": "fill", "y": 0.5,
			"line": [[-6715.0, 10200.0], [-6685.0, 10200.0], [-6685.0, 10600.0], [-6715.0, 10600.0]]}]})
		print("OXWATER --oxwater-break=reef --oxwater-seam3: a bar of land 0.5 m over the water at x -6715 to -6685, z 10200 to 10600")
		return out
	if "--oxwater-seam2" in OS.get_cmdline_user_args():     # (the same bar across the seam at x -4900, where piece 3 joins piece 2)
		out["earthworks"].append({"name": "oxwater_break_seam2", "face": 4.0, "levels": [{"how": "fill", "y": 0.5,
			"line": [[-4915.0, 10200.0], [-4885.0, 10200.0], [-4885.0, 10600.0], [-4915.0, 10600.0]]}]})
		print("OXWATER --oxwater-break=reef --oxwater-seam2: a bar of land 0.5 m over the water at x -4915 to -4885, z 10200 to 10600")
		return out
	if "--oxwater-seam" in OS.get_cmdline_user_args():      # (with --oxwater-break=reef, which is what core/main.gd lets through: the bar is at the seam, not at x -2600)
		out["earthworks"].append({"name": "oxwater_break_seam", "face": 4.0, "levels": [{"how": "fill", "y": 0.5,
			"line": [[-3415.0, 10000.0], [-3385.0, 10000.0], [-3385.0, 10600.0], [-3415.0, 10600.0]]}]})
		print("OXWATER --oxwater-break=reef --oxwater-seam: a bar of land 0.5 m over the water at x -3415 to -3385, z 10000 to 10600")
		return out
	if "--oxwater-flood" in OS.get_cmdline_user_args():     # (a pit to the bed in a square of the smaller arm's walls, 28 m beside the arm's cut: W2 must FAIL)
		out["earthworks"].append({"name": "oxwater_break_flood", "face": 4.0, "levels": [{"how": "cut", "y": -4.0,
			"line": [[-2146.0, 7755.0], [-2116.0, 7755.0], [-2116.0, 7795.0], [-2146.0, 7795.0]]}]})
		print("OXWATER --oxwater-break=reef --oxwater-flood: a pit to the bed at x -2146 to -2116, z 7755 to 7795, beside the smaller arm")
		return out
	if not "--oxwater-break=reef" in OS.get_cmdline_user_args():
		return m
	out["earthworks"].append({"name": "oxwater_break_reef", "face": 4.0, "levels": [{"how": "fill", "y": 0.5,
		"line": [[-2615.0, 9500.0], [-2585.0, 9500.0], [-2585.0, 10600.0], [-2615.0, 10600.0]]}]})
	print("OXWATER --oxwater-break=reef: a bar of land 0.5 m over the water at x -2615 to -2585, z 9500 to 10600")
	return out


func run(m: Node) -> void:
	main = m
	name = "OxgateWaterTool"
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
		if str(e.get("name", "")) == NAME:
			rec = e
	if rec.is_empty():
		_say(false, "W0 the map has the earthwork %s (map %s)" % [NAME, main.map_id])
		_end()
		return
	face = float(rec["face"])
	bed = float(rec["levels"][0]["y"])
	for p in rec["levels"][0]["line"]:
		line.append(Vector2(float(p[0]), float(p[1])))
	ramp = rec["ramps"][0]["run"]
	for r in city.map.get("rivers", []):
		if str(r.get("name", "")) == "main":
			river = r["run"]
	for q in line:      # the shore: the line less its east edge in the river (30 m past its middle) and its closing south of the map
		if absf(q.x - (_middle(q.y) + 30.0)) > 1.0 and q.y < EDGE_Z - 1.0:
			shore.append(q)
	print("OXWATER the earthwork: face %.0f m, bed %.1f, %d places in its line, %d in its ramp; the water at the piece %.2f" % [face, bed, line.size(), ramp.size(), city.water_at(-2400.0, 9900.0)])

	await _put(Vector3(-2400.0, 2.0, 9800.0), Vector3(0, 0, 1))
	_ground()
	_dry()
	_launch()
	_far_and_map()
	_banks()
	_land_behind()
	var dump_to := ""
	for a in args:
		if a.begins_with("--oxwater-dump="):
			dump_to = a.get_slice("=", 1)
	if dump_to != "":
		var f := FileAccess.open(dump_to, FileAccess.WRITE)
		f.store_string(JSON.stringify(dump))
		f.close()
		print("OXWATER the game's ground at %d places written to %s" % [dump.size(), dump_to])
	for a in args:
		if a.begins_with("--oxwater-roll="):
			_roll_dump(a.get_slice("=", 1))
	if "--oxwater-only=car" in args:
		await _pictures()
		await _car()
	elif "--oxwater-only=west" in args:
		await _boat()
	elif "--oxwater-only=face" in args:
		await _swimmers([FACE_AT], 62, "W6b", 1, 1.0)
		await _walk_up(FACE_AT)
	elif "--oxwater-only=mouth" in args:
		await _mouth_swimmer()
	elif "--oxwater-only=sump" in args:
		await _sump()
	elif not "--oxwater-only=ground" in args:
		await _boat()
		await _swimmers()
		await _mouth_swimmer()
		await _swimmers([FACE_AT], 62, "W6b", 1, 1.0)
		await _walk_up(STEEPEST)
		await _walk_up(FACE_AT)
		await _walk_up(steep3_at)
		await _walk_up(steep4_at)
		await _walk_up(steep5_at)
		await _car()
	_end()


func _h(x: float, z: float) -> float:
	return float(main.ground(Vector3(x, 0.0, z)).y)


func _wet(x: float, z: float) -> bool:
	return _h(x, z) < float(city.water_at(x, z))


## How far inside the water's line a place is (negative outside). Geometry2D.is_point_in_polygon is wrong at the odd
## place on a 10 m lattice (at (-3870, 8170) it says "inside" a line that lies 1800 m off; one metre either way it is right),
## so the side is the majority of three tries a fraction of a metre apart.
func _depth(p: Vector2) -> float:
	var best := INF
	var n := line.size()
	for i in n:
		best = minf(best, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, line[i], line[(i + 1) % n])))
	var votes := 0
	for jit in [Vector2.ZERO, Vector2(0.37, 0.11), Vector2(-0.21, 0.29)]:
		votes += 1 if Geometry2D.is_point_in_polygon(p + jit, line) else 0
	return sqrt(best) if votes >= 2 else -sqrt(best)


## How far a place is from the shore (the line's places that are not its east edge or its closing past the map).
func _shore_dist(p: Vector2) -> float:
	var best := INF
	for n in shore.size() - 1:
		best = minf(best, p.distance_to(Geometry2D.get_closest_point_to_segment(p, shore[n], shore[n + 1])))
	return best


func _middle(z: float) -> float:
	for n in river.size() - 1:
		var a: Array = river[n]
		var b: Array = river[n + 1]
		if float(a[1]) <= z and z <= float(b[1]):
			return float(a[0]) + (float(b[0]) - float(a[0])) * (z - float(a[1])) / (float(b[1]) - float(a[1]))
	var a2: Array = river[river.size() - 2]
	var b2: Array = river[river.size() - 1]
	return float(a2[0]) + (float(b2[0]) - float(a2[0])) * (z - float(a2[1])) / (float(b2[1]) - float(a2[1]))


# ---- W1: no reef, no dry pocket, no wall -------------------------------------------------------------------------------
func _ground() -> void:
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for p in line:
		lo = Vector2(minf(lo.x, p.x), minf(lo.y, p.y))
		hi = Vector2(maxf(hi.x, p.x), maxf(hi.y, p.y))
	var n := 0
	var high: Array = []
	var top := -INF
	var z := lo.y
	while z <= minf(hi.y, EDGE_Z + 100.0):
		var x := lo.x
		while x <= hi.x:
			var d := _depth(Vector2(x, z))
			if d >= face + 1.0:
				n += 1
				var h := _h(x, z)
				top = maxf(top, h)
				if h > bed + 0.05:
					high.append(Vector3(x, h, z))
			x += 10.0
		z += 10.0
	# Along the main river's middle and 30 m either side, from the shore's south-east corner to the map's edge.
	var shallow := INF
	var shallow_at := Vector2.ZERO
	var zz := 7560.0
	while zz <= EDGE_Z:
		for dx in [-30.0, -15.0, 0.0]:       # (east of the middle is the river's own bank, not this piece's)
			var x: float = _middle(zz) + dx
			var w: float = float(city.water_at(x, zz)) - _h(x, zz)
			if w < shallow:
				shallow = w
				shallow_at = Vector2(x, zz)
			if int(zz) % 100 == 0:
				dump.append([x, zz, _h(x, zz), "river"])
		zz += 10.0
	# Across the seam: from 120 m west of the middle to the middle, every 50 m of z, past the shore's face.
	var seam := -INF
	var seam_at := Vector2.ZERO
	zz = 7700.0
	while zz <= EDGE_Z:
		var x := _middle(zz) - 120.0
		while x <= _middle(zz):
			if _depth(Vector2(x, zz)) > 0.0 and _shore_dist(Vector2(x, zz)) > face + 1.0:
				var h := _h(x, zz)
				if h > seam:
					seam = h
					seam_at = Vector2(x, zz)
			x += 5.0
		zz += 50.0
	# The south edge: from z 10200 to 10700, past the west end's slope to the river's middle.
	var wall := -INF
	var wall_at := Vector2.ZERO
	var biggest_step := 0.0
	var x2 := EDGE_X + 10.0
	while x2 <= _middle(EDGE_Z):
		var last := NAN
		var z2 := 10200.0
		while z2 <= 10700.0:
			var h := _h(x2, z2)
			if h > wall:
				wall = h
				wall_at = Vector2(x2, z2)
			if not is_nan(last):
				biggest_step = maxf(biggest_step, absf(h - last))
			last = h
			if int(z2) % 50 == 0:
				dump.append([x2, z2, h, "south"])
			z2 += 5.0
		x2 += 50.0
	# The join of the two pieces: x -3400 +- 120 m, from past the shore's face to the map's edge, every 10 m of z and 20 m of x;
	# and piece 2's west end: the land at its edge (x -4900), the bed one face in.
	var join_hi := -INF
	var join_lo := INF
	var join_at := Vector2.ZERO
	var join_n := 0
	var z3 := 10100.0
	while z3 <= EDGE_Z:
		for dx in range(-120, 121, 20):
			var h3 := _h(SEAM + dx, z3)
			join_n += 1
			join_lo = minf(join_lo, h3)
			if h3 > join_hi:
				join_hi = h3
				join_at = Vector2(SEAM + dx, z3)
		z3 += 10.0
	var join2_hi := -INF
	var join2_n := 0
	z3 = 10300.0
	while z3 <= EDGE_Z:
		for dx in range(-120, 121, 20):
			join2_n += 1
			join2_hi = maxf(join2_hi, _h(SEAM2 + dx, z3))
		z3 += 10.0
	var join3_hi := -INF
	var join3_n := 0
	z3 = 10300.0
	while z3 <= EDGE_Z:
		for dx in range(-120, 121, 20):
			join3_n += 1
			join3_hi = maxf(join3_hi, _h(SEAM3 + dx, z3))
		z3 += 10.0
	var join4_hi := -INF
	var join4_n := 0
	z3 = 10300.0
	while z3 <= EDGE_Z:
		for dx in range(-120, 121, 20):
			join4_n += 1
			join4_hi = maxf(join4_hi, _h(SEAM4 + dx, z3))
		z3 += 10.0
	var west_lo := INF
	var west_foot := -INF
	z3 = 10250.0
	while z3 <= EDGE_Z:
		for dx in range(0, 121, 20):
			west_lo = minf(west_lo, _h(EDGE_X + dx, z3))
			west_foot = maxf(west_foot, _h(EDGE_X + dx, z3))
		z3 += 10.0
	var first: String = "" if high.is_empty() else ", the first at (%.0f, %.0f) %.2f m" % [high[0].x, high[0].z, high[0].y]
	_say(high.is_empty() and n > 2500 and shallow >= 2.0 and seam < -1.0 and wall < -0.5 and join_hi < bed + 0.05 and join2_hi < bed + 0.05 and join3_hi < bed + 0.05 and join4_hi < bed + 0.05 and west_foot < bed + 0.05,
		"W1 across the join of the pieces (x -3400 +- 120, z 10100 to 10450, %d places) the ground is %.2f to %.2f m (the highest at (%.0f, %.0f)); across the join of pieces 2 and 3 (x -4900 +- 120, z 10300 to 10450, %d places) the highest ground is %.2f m; across the join of pieces 3 and 4 (x -6700 +- 120, z 10300 to 10450, %d places) the highest ground is %.2f m; across the join of pieces 4 and 5 (x -8700 +- 120, z 10300 to 10450, %d places) the highest ground is %.2f m; the map's west edge x -10050, 0 to 120 m in, z 10250 to 10450: the ground %.2f to %.2f m; past the face, %d places every 10 m, %d over the bed (the highest %.2f m)%s; along the main river's middle the water is %.2f m deep at its shallowest, at (%.0f, %.0f); across the seam the highest ground is %.2f m at (%.0f, %.0f); across the south edge (z 10200 to 10700) the highest is %.2f m at (%.0f, %.0f), its biggest step %.2f m in 5 m" % [
			join_n, join_lo, join_hi, join_at.x, join_at.y, join2_n, join2_hi, join3_n, join3_hi, join4_n, join4_hi, west_lo, west_foot, n, high.size(), top, first, shallow, shallow_at.x, shallow_at.y, seam, seam_at.x, seam_at.y, wall, wall_at.x, wall_at.y, biggest_step])


# ---- W2: nothing wet that was dry --------------------------------------------------------------------------------------
## The smaller arm's own blocks (tools/make_oxgate_arm.py), which stand in and over its water by design: these four and no
## other. A place of theirs may be wet inside the arm's cut to the bed, and nowhere else.
const ARM_BLOCKS := ["base:oxgate_arm_walls_north", "base:oxgate_arm_walls_mid", "base:oxgate_arm_walls_south", "base:oxgate_arm_closed"]
## And the daymark's one square in the gorge's mouth (tools/make_oxgate_park.py), on a pile where the river meets the lake: wet inside the gorge's or the
## lake's own cut to the bed. The same block on any other square may not be wet at all.
const MOUTH_SQUARES := {Vector2i(-83, 102): "base:oxgate_park_daymark"}


func _dry() -> void:
	var town: Array = []
	var arm := {}
	var mouth := {}
	for c in city.map.get("cells", []):
		if "oxgate" in str(c.get("block", "")):
			town.append(Vector2i(int(c["at"][0]), int(c["at"][1])))
			if str(c["block"]) in ARM_BLOCKS:
				arm[town[-1]] = true
			elif MOUTH_SQUARES.get(town[-1], "") == str(c["block"]):
				if "--oxwater-stray" in OS.get_cmdline_user_args():      # (a made fault: 7 squares west of the mouth, in the lake)
					town[-1] -= Vector2i(7, 0)
				else:
					mouth[town[-1]] = true
	var arm_cuts: Array = []
	var mouth_cuts: Array = []
	for e in city.map.get("earthworks", []):
		for l in e.get("levels", []) if str(e.get("name", "")).begins_with("oxgate_arm_") or str(e.get("name", "")).begins_with("oxgate_gorge") or str(e.get("name", "")) == NAME else []:
			if float(l["y"]) < 0.0:
				var cut := PackedVector2Array()
				for q in l["line"]:
					cut.append(Vector2(float(q[0]), float(q[1])))
				(arm_cuts if str(e["name"]).begins_with("oxgate_arm_") else mouth_cuts).append(cut)
	var arm_wet := 0
	var mouth_wet := 0
	var cs: float = city.cell_size
	var looked := 0
	var near_line := 0
	var wet: Array = []
	var old_wet := 0
	var closest := INF
	for k: Vector2i in town:
		for v in 5:
			for u in 5:
				var x := (k.x - 0.5 + u * 0.25) * cs
				var z := (k.y - 0.5 + v * 0.25) * cs
				looked += 1
				var d := _depth(Vector2(x, z))
				closest = minf(closest, -d)
				if d > -150.0:
					near_line += 1
				if _wet(x, z):
					if arm.has(k) and arm_cuts.any(func(cut): return Earthworks.inside(cut, Vector2(x, z))):
						arm_wet += 1
					elif mouth.has(k) and mouth_cuts.any(func(cut): return Earthworks.inside(cut, Vector2(x, z))):
						mouth_wet += 1
					elif d > -150.0 or arm.has(k) or mouth.has(k):
						wet.append("an Oxgate square [%d, %d] at (%.0f, %.0f), %.2f m" % [k.x, k.y, x, z, _h(x, z)])
					else:
						old_wet += 1
	var ways := 0
	var way_close := INF
	var way_close_name := ""
	for w in city.map.get("ways", []) + city.map.get("lines", []):
		var r: Array = w.get("run", [])
		for n in r.size():
			var a := Vector2(float(r[n][0]), float(r[n][1]))
			var b := a if n + 1 >= r.size() else Vector2(float(r[n + 1][0]), float(r[n + 1][1]))
			if not (a.x > EDGE_X - 400.0 and a.x < -1000.0 and a.y > 7100.0 and a.y < EDGE_Z + 400.0):
				continue
			var steps := maxi(1, int(a.distance_to(b) / 5.0))
			for s in steps:
				var p := a.lerp(b, float(s) / steps)
				ways += 1
				var d := _depth(p)
				if p.distance_to(ROAD_END) > 1.0 and -d < way_close:
					way_close = -d
					way_close_name = str(w.get("name", "?"))
				if d > -150.0 and _wet(p.x, p.y):
					wet.append("%s at (%.0f, %.0f), %.2f m" % [w.get("name", "?"), p.x, p.y, _h(p.x, p.y)])
				if p.distance_to(ROAD_END) > 1.0 and d > 0.0:
					wet.append("%s inside the water's line at (%.0f, %.0f), %.0f m in" % [w.get("name", "?"), p.x, p.y, d])
	_say(wet.is_empty() and town.size() >= 150 and ways > 200,
		"W2 %d places of %d Oxgate squares (%d of them within 150 m of the water's line, the nearest %.0f m from it) and %d places of ways near the piece, every 5 m (the nearest, %s, %.0f m from the line): %s; %d wet places of Oxgate's further than 150 m off (the gorge at Main, the river's own)" % [
			looked, town.size(), near_line, closest, ways, way_close_name, way_close, ("none wet" if wet.is_empty() else "%d wet: " % wet.size() + "; ".join(wet.slice(0, 5))) + "; %d wet places of the smaller arm's %d blocks inside its own cut and %d of the daymark's square inside the gorge's or the lake's, as they should be" % [arm_wet, arm.size(), mouth_wet], old_wet])


# ---- W3: the launch -----------------------------------------------------------------------------------------------------
func _launch() -> void:
	var off := 0.0
	var off_at := Vector2.ZERO
	var beside := 0.0
	var beside_at := Vector2.ZERO
	var half := 5.0
	for n in ramp.size() - 1:
		var a := Vector3(float(ramp[n][0]), float(ramp[n][2]), float(ramp[n][1]))
		var b := Vector3(float(ramp[n + 1][0]), float(ramp[n + 1][2]), float(ramp[n + 1][1]))
		var L := Vector2(b.x - a.x, b.z - a.z).length()
		var nrm := Vector2(-(b.z - a.z), b.x - a.x) / maxf(L, 0.001)
		var steps := maxi(1, int(L))
		for s in steps:
			var q := a.lerp(b, float(s) / steps)
			var h := _h(q.x, q.z)
			if absf(h - q.y) > off:
				off = absf(h - q.y)
				off_at = Vector2(q.x, q.z)
			for sgn in [-1.0, 1.0]:
				var side: Vector2 = Vector2(q.x, q.z) + nrm * float(sgn) * (half + 2.5)
				var hs := _h(side.x, side.y)
				if absf(hs - q.y) > beside:
					beside = absf(hs - q.y)
					beside_at = side
				dump.append([side.x, side.y, hs, "beside"])
			if s == 0:
				dump.append([q.x, q.z, h, "ramp"])
	# Where it leaves the road: from 60 m up the road (north) down the ramp's first 40 m, every 0.5 m.
	var path: Array = [Vector2(ROAD_END.x, ROAD_END.y - 60.0), ROAD_END]
	for n in range(1, ramp.size()):
		var p := Vector2(float(ramp[n][0]), float(ramp[n][1]))
		path.append(p)
		if p.distance_to(ROAD_END) > 40.0:
			break
	var step := 0.0
	var step_at := Vector2.ZERO
	var road_h := _h(ROAD_END.x, ROAD_END.y)
	for n in path.size() - 1:
		var a: Vector2 = path[n]
		var b: Vector2 = path[n + 1]
		var steps := maxi(1, int(a.distance_to(b) / 0.5))
		var last := _h(a.x, a.y)
		for s in range(1, steps + 1):
			var p := a.lerp(b, float(s) / steps)
			var h := _h(p.x, p.y)
			if absf(h - last) > step:
				step = absf(h - last)
				step_at = p
			last = h
	var end := Vector2(float(ramp[-1][0]), float(ramp[-1][1]))
	var deep: float = float(city.water_at(end.x, end.y)) - _h(end.x, end.y)
	_say(off <= 0.1 and beside <= 1.0 and step <= 0.15 and absf(deep - 1.5) <= 0.1,
		"W3 the ramp in the game: its middle within %.2f m of the ramp's own height (worst at (%.0f, %.0f)); the land 2.5 m beside it within %.2f m (worst at (%.0f, %.0f)); from the road (%.2f m at its end) onto it, the biggest rise in 0.5 m is %.2f m at (%.1f, %.1f); %.2f m of water at its end (%.0f, %.0f)" % [
			off, off_at.x, off_at.y, beside, beside_at.x, beside_at.y, road_h, step, step_at.x, step_at.y, deep, end.x, end.y])


## The land's roll at every 2 m of each square of open country within 230 m of the shore: the land as the game makes it
## less the same land made with no roll (core/square.gd _height: the share a bare earthwork takes out by bare_t).
func _roll_dump(path: String) -> void:
	var cs: float = city.cell_size
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for p in shore:
		lo = Vector2(minf(lo.x, p.x), minf(lo.y, p.y))
		hi = Vector2(maxf(hi.x, p.x), maxf(hi.y, p.y))
	var out: Array = []
	var most := 0.0
	for j in range(int(floor((lo.y - 250.0) / cs)), int(ceil((hi.y + 250.0) / cs)) + 1):
		for i in range(int(floor((lo.x - 250.0) / cs)), int(ceil((hi.x + 250.0) / cs)) + 1):
			var k := Vector2i(i, j)
			if _shore_dist(Vector2(i * cs, j * cs)) > 230.0:
				continue
			var cell = city.cells.get(k)
			if cell == null and city.has_country:
				cell = city.cell_at(k)
			if cell == null or float(cell["rough"]) <= 0.0:
				continue
			if not cell.has("rough_at"):
				city._make_rough(k)
			if not cell["level"] and not cell.has("pads"):
				city._make_pads(k)
			var c := [city.corner_height(k), city.corner_height(k + Vector2i(1, 0)), city.corner_height(k + Vector2i(0, 1)), city.corner_height(k + Vector2i(1, 1))]
			var rows: Array = []
			for v in range(-50, 51, 2):
				for u in range(-50, 51, 2):
					var full: float = city._block_of(cs, u, v, cell, city._land(k, u, v))
					var plain: float = city._block_of(cs, u, v, cell, city._land_of(cs, k, u, v, c[0], c[1], c[2], c[3], null, city.water_of(k), city._noise, city._lake_banks.get(k)))
					rows.append(snappedf(full - plain, 0.001))
					most = maxf(most, absf(full - plain))
			out.append([i, j, rows])
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(out))
	f.close()
	print("OXWATER the land's roll over %d squares written to %s; the most %.2f m" % [out.size(), path, most])


# ---- W4m, fine: every 2 m of ground over the whole water band against the painted map (Codex, Iteration 963: the 25 m sampling missed a 4 m tile) ----
func _map_fine(cs: float, mv, sea: Color, px_m: float) -> void:
	if mv == null or mv.image == null:
		return
	if "--oxwater-badtile" in OS.get_cmdline_user_args():      # a made fault: a dry 4 m tile painted as water, at the place Codex found one
		var tx := -3578.0
		var tz := 9776.0
		for dz in range(0, 5, 1):
			for dx in range(0, 5, 1):
				var q: Vector2 = mv.to_picture(tx - 2.0 + dx, tz - 2.0 + dz)
				mv.image.set_pixel(clampi(int(q.x), 0, mv.image.get_width() - 1), clampi(int(q.y), 0, mv.image.get_height() - 1), sea)
	var step := 2.0
	var looked := 0
	var wet_dry := 0
	var dry_wet := 0
	var wet_dry_at := Vector2.ZERO
	var dry_wet_at := Vector2.ZERO
	var edge_n := 0
	var cells := 0
	var wd_first := Vector2.ZERO
	var wd_far := 0.0
	var wd_far_at := Vector2.ZERO
	var by_km := {}
	for j in range(int(floor(7500.0 / cs)), int(ceil((EDGE_Z + 50.0) / cs)) + 1):
		for i in range(int(floor(EDGE_X / cs)), int(ceil(-1400.0 / cs)) + 1):
			var k := Vector2i(i, j)
			if city.cells.has(k) or not city.in_map(k):
				continue
			if _depth(Vector2((i - 0.5 + 0.5) * cs, (j - 0.5 + 0.5) * cs)) < -250.0:
				continue
			cells += 1
			var water: float = city.water_of(k)
			var x0 := (i - 0.5) * cs
			var z0 := (j - 0.5) * cs
			for v in int(cs / step):
				for u in int(cs / step):
					var x := x0 + u * step
					var z := z0 + v * step
					var true_wet := _h(x, z) < water
					var col: Color = mv.colour_at(x, z)
					var map_wet := absf(col.r - sea.r) + absf(col.g - sea.g) + absf(col.b - sea.b) < 0.03
					looked += 1
					if true_wet == map_wet:
						continue
					var edge := false
					for q in 16:
						var dir := Vector2.from_angle(q * TAU / 16.0) * px_m
						for part in [0.25, 0.5, 0.75, 1.0]:
							if (_h(x + dir.x * part, z + dir.y * part) < water) != true_wet:
								edge = true
					if edge:
						edge_n += 1
					elif true_wet:
						wet_dry += 1
						wet_dry_at = Vector2(x, z)
						if wet_dry == 1:
							wd_first = wet_dry_at
						var dq := _depth(wet_dry_at)
						if dq > wd_far:
							wd_far = dq
							wd_far_at = wet_dry_at
						var kk := "x %d to %d, z %d to %d" % [floori(x / 1000.0) * 1000, floori(x / 1000.0) * 1000 + 1000, floori(z / 1000.0) * 1000, floori(z / 1000.0) * 1000 + 1000]
						by_km[kk] = int(by_km.get(kk, 0)) + 1
					else:
						dry_wet += 1
						dry_wet_at = Vector2(x, z)
	if wet_dry > 0:
		print("OXWATER W4m fine (diagnostic): the first wet-painted-as-land place (%.0f, %.0f); the deepest inside the line %.1f m at (%.0f, %.0f); per km: %s" % [wd_first.x, wd_first.y, wd_far, wd_far_at.x, wd_far_at.y, str(by_km)])
	_say(wet_dry == 0 and dry_wet == 0 and looked > 0,
		"W4m fine: the corner map against the ground at every %.0f m over %d cells of the water band (%d places; %d left out as the painting's own edge): %d wet places painted as land%s, %d dry places painted as water%s" % [
			step, cells, looked, edge_n, wet_dry, "" if wet_dry == 0 else " (the last at (%.0f, %.0f))" % [wet_dry_at.x, wet_dry_at.y], dry_wet, "" if dry_wet == 0 else " (the last at (%.0f, %.0f))" % [dry_wet_at.x, dry_wet_at.y]])


# ---- W4m, spill: the open country's all-land fill rounds outward, so it can spill a dot west and north (Sherry's lead, on Iteration 1096) ----
# Every all-land open square of the whole map; the 8 m of its west and north neighbours along the shared edge, every 2 m, against the painted map.
func _map_spill(cs: float, mv, sea: Color, px_m: float) -> void:
	if mv == null or mv.image == null:
		return
	var step := 2.0
	var squares := 0
	var looked := 0
	var wet_dry := 0
	var dry_wet := 0
	var first := Vector2.ZERO
	var edge_n := 0
	var by_area := {}
	var faulted := 0
	var near_road := 0
	# the roads' own lines and painted half widths (core/map_view.gd: a way is a stroke of its width, a street a ROAD_HALF square), plus the edge and a dot: a road painted over water is not a wrong place
	var lines: Array = []
	for seg in city.road_segments():
		var way = city.way_of(seg[0], seg[1])
		var half: float = (maxf(float(way["width"]) * 0.5, px_m) if way != null else city.ROAD_HALF) + px_m * 2.0 + 1.0
		var pa: Vector2 = city.corner_flat(seg[0]) if way != null else Vector2(city.corner_pos(seg[0]).x, city.corner_pos(seg[0]).z)
		var pb: Vector2 = city.corner_flat(seg[1]) if way != null else Vector2(city.corner_pos(seg[1]).x, city.corner_pos(seg[1]).z)
		lines.append([pa, pb, half])
	for j in range(city.lo.y, city.hi.y + 1):
		for i in range(city.lo.x, city.hi.x + 1):
			var k := Vector2i(i, j)
			if city.cells.has(k) or not city.in_map(k) or city._lake_banks.has(k):
				continue
			var water: float = city.water_of(k)
			if minf(minf(city.corner_height(k), city.corner_height(k + Vector2i(1, 0))), minf(city.corner_height(k + Vector2i(0, 1)), city.corner_height(k + Vector2i(1, 1)))) <= water:
				continue
			squares += 1
			var x0 := (i - 0.5) * cs
			var z0 := (j - 0.5) * cs
			for side in 2:
				var nk := k + (Vector2i(-1, 0) if side == 0 else Vector2i(0, -1))
				if not city.in_map(nk) or (city.cells.has(nk) and false):
					continue
				var nw: float = city.water_of(nk)
				for t in int(cs / step):
					for d in 4:
						var x := x0 - 1.0 - d * step if side == 0 else x0 + t * step
						var z := z0 + t * step if side == 0 else z0 - 1.0 - d * step
						var true_wet := _h(x, z) < nw
						if faulted == 0 and true_wet and "--oxwater-spillwet" in OS.get_cmdline_user_args() and mv.colour_at(x, z).is_equal_approx(sea):
							var clear := true
							for ln in lines:
								if Geometry2D.get_closest_point_to_segment(Vector2(x, z), ln[0], ln[1]).distance_to(Vector2(x, z)) <= float(ln[2]) + 20.0:
									clear = false
									break
							if clear:      # a made fault: the first wet place away from every road, 6 m square, painted as land
								faulted = 1
								print("OXWATER W4m spill: a made fault, 6 m of water painted as land at (%.0f, %.0f)" % [x, z])
								var q: Vector2 = mv.to_picture(x - 3.0, z - 3.0)
								for dz in 7:
									for dx in 7:
										mv.image.set_pixel(clampi(int(q.x) + dx, 0, mv.image.get_width() - 1), clampi(int(q.y) + dz, 0, mv.image.get_height() - 1), Color(0.55, 0.45, 0.3))
						var col: Color = mv.colour_at(x, z)
						var map_wet := absf(col.r - sea.r) + absf(col.g - sea.g) + absf(col.b - sea.b) < 0.03
						looked += 1
						if true_wet == map_wet:
							continue
						var edge := false
						for q in 16:
							var dir := Vector2.from_angle(q * TAU / 16.0) * px_m
							for part in [0.25, 0.5, 0.75, 1.0]:
								if (_h(x + dir.x * part, z + dir.y * part) < nw) != true_wet:
									edge = true
						if not edge:
							for ln in lines:
								if Geometry2D.get_closest_point_to_segment(Vector2(x, z), ln[0], ln[1]).distance_to(Vector2(x, z)) <= float(ln[2]):
									near_road += 1
									edge = true
									break
						if edge:
							edge_n += 1
						elif true_wet:
							wet_dry += 1
							if wet_dry == 1:
								first = Vector2(x, z)
							var key := "x %d, z %d" % [floori(x / 2000.0) * 2000, floori(z / 2000.0) * 2000]
							by_area[key] = int(by_area.get(key, 0)) + 1
						else:
							dry_wet += 1
	if wet_dry > 0:
		print("OXWATER W4m spill (diagnostic): the first wet-painted-as-land place (%.0f, %.0f); per 2 km: %s" % [first.x, first.y, str(by_area)])
	_say(wet_dry == 0 and dry_wet == 0 and squares > 0,
		"W4m spill: %d all-land open squares of the whole map, the 8 m of their west and north neighbours every 2 m (%d places; %d left out as the painting's own edge or a road's painted width, %d of them the road's): %d wet places painted as land, %d dry places painted as water" % [squares, looked, edge_n, near_road, wet_dry, dry_wet])


# ---- W4: the far view and the corner map --------------------------------------------------------------------------------
func _far_and_map() -> void:
	var cs: float = city.cell_size
	var mv = main.map_view
	var sea := Color(str(mv.style["sea"])) if mv != null and mv.image != null else Color.BLACK
	var px_m: float = 1.0 / mv.per_metre if mv != null and mv.image != null else 0.0      # one painted pixel of the corner map, in metres, from the map's own scale
	var wet_far_dry := 0
	var far_inside := 0.0
	var far_wet_dry := 0
	var far_edge := 0
	var far_wet_dry_at := Vector2.ZERO
	var wet_map_dry := 0
	var map_inside := 0.0
	var map_far_off := 0.0
	var map_wet_dry := 0
	var map_wet_dry_at := Vector2.ZERO
	var map_wet_dry_most := 0.0
	var map_dry_land_at := Vector2.ZERO
	var wet_n := 0
	var edge_n := 0
	var looked := 0
	for j in range(int(floor(7500.0 / cs)), int(ceil((EDGE_Z + 50.0) / cs)) + 1):
		for i in range(int(floor(EDGE_X / cs)), int(ceil(-1400.0 / cs)) + 1):
			var k := Vector2i(i, j)
			if city.cells.has(k) or not city.in_map(k):
				continue
			var a: float = city.corner_height(k)
			var b: float = city.corner_height(k + Vector2i(1, 0))
			var c: float = city.corner_height(k + Vector2i(0, 1))
			var d: float = city.corner_height(k + Vector2i(1, 1))
			if "--oxwater-farwet" in OS.get_cmdline_user_args() and k == Vector2i(-81, 101):      # (a made fault: the far view's two corners east of the mouth at the bed)
				b = -4.0
				d = -4.0
			var water: float = city.water_of(k)
			for v in 4:
				for u in 4:
					var fu := (u + 0.5) / 4.0
					var fv := (v + 0.5) / 4.0
					var x := (i - 0.5 + fu) * cs
					var z := (j - 0.5 + fv) * cs
					var dd := _depth(Vector2(x, z))
					if dd < -200.0:
						continue
					looked += 1
					var far := lerpf(lerpf(a, b, fu), lerpf(c, d, fu), fv)
					var true_wet := _h(x, z) < water
					var far_wet := far <= water
					wet_n += int(true_wet)
					if true_wet and not far_wet:
						wet_far_dry += 1
						far_inside = maxf(far_inside, dd)
					if far_wet and not true_wet and dd > 0.0:      # (outside the line: the river's own banks, as before this piece)
						var by_water := false
						for q in 16:
							var dir := Vector2.from_angle(q * TAU / 16.0) * FAR_EDGE
							for part in [0.25, 0.5, 0.75, 1.0]:
								by_water = by_water or _h(x + dir.x * part, z + dir.y * part) < water
						if by_water:
							far_edge += 1
						else:
							far_wet_dry += 1
							far_wet_dry_at = Vector2(x, z)
					if mv != null and mv.image != null:
						var col: Color = mv.colour_at(x, z)
						var map_wet := absf(col.r - sea.r) + absf(col.g - sea.g) + absf(col.b - sea.b) < 0.03
						var edge := false      # the ground's own waterline within one painted pixel: the painting's own edge, not a fault
						if true_wet != map_wet:
							for q in 16:
								var dir := Vector2.from_angle(q * TAU / 16.0) * px_m
								for part in [0.25, 0.5, 0.75, 1.0]:
									if (_h(x + dir.x * part, z + dir.y * part) < water) != true_wet:
										edge = true
							if edge:
								edge_n += 1
						if true_wet and not map_wet and not edge:
							wet_map_dry += 1
							map_inside = maxf(map_inside, dd)
							map_dry_land_at = Vector2(x, z)
							map_far_off = maxf(map_far_off, absf(dd))
						if map_wet and not true_wet and not edge and dd > 0.0:
							map_wet_dry += 1
							map_wet_dry_at = Vector2(x, z)
							map_wet_dry_most = maxf(map_wet_dry_most, dd)
	print("OXWATER W4 (the builder's claim: the far view's shore up to about 250 m inside the true one)")
	_say(far_wet_dry == 0 and far_inside <= 260.0,
		"W4 the far view: %d places of open country within 200 m of the water, %d of them wet; its corners call %d of the wet ones dry (up to %.0f m inside the line; the builder says about 250) and %d dry ones inside the line wet (%d more within %.0f m of real water, the shore's own edge)%s" % [
			looked, wet_n, wet_far_dry, far_inside, far_wet_dry, far_edge, FAR_EDGE, "" if far_wet_dry == 0 else " (the last at (%.0f, %.0f))" % [far_wet_dry_at.x, far_wet_dry_at.y]])
	_say(wet_map_dry == 0 and map_wet_dry == 0 and mv != null and mv.image != null,
		"W4m the corner map (core/map_view.gd, %s; a wrong place counts only when the ground is all wet or all dry within one painted pixel, %.2f m; %d wrong places left out as edge): of the same %d wet places it paints %d as land (up to %.0f m inside the line), and %d dry ones inside the line as water%s" % [
			"painted" if mv != null and mv.image != null else "NOT PAINTED", px_m, edge_n, wet_n, wet_map_dry, map_inside, map_wet_dry, "" if map_wet_dry == 0 else " (the last at (%.0f, %.0f))" % [map_wet_dry_at.x, map_wet_dry_at.y]])
	if wet_map_dry > 0 or map_wet_dry > 0:
		print("OXWATER W4m the places beyond the pixel: wet painted as land, the farthest %.1f m from the line (the last at (%.0f, %.0f)); dry painted as water, the farthest %.1f m inside it" % [map_far_off, map_dry_land_at.x, map_dry_land_at.y, map_wet_dry_most])
	_map_fine(cs, mv, sea, px_m)
	_map_spill(cs, mv, sea, px_m)
	if wet_far_dry > 0 or wet_map_dry > 0:
		print("OXWATER (not judged) %.0f%% of the wet places are land on the corner map and %.0f%% in the far view's corners" % [100.0 * wet_map_dry / maxf(wet_n, 1), 100.0 * wet_far_dry / maxf(wet_n, 1)])


# ---- W9: the banks in the game -----------------------------------------------------------------------------------------
## The builder's check 7, on the game's own ground: across the face every 10 m of the shore, metre by metre, the steepest.
func _banks() -> void:
	var limit := tan(deg_to_rad(27.5))
	var steep := 0.0
	var steep_at := Vector2.ZERO
	var steep_wet := 0.0
	var steep_wet_at := Vector2.ZERO
	var over := 0
	var over_draw := 0
	var over3 := 0
	var over4 := 0
	var over5 := 0
	var steep5 := 0.0
	var steep4 := 0.0
	var steep3 := 0.0
	var land_steep := 0.0
	var n := 0
	for k in shore.size() - 1:
		var a: Vector2 = shore[k]
		var b: Vector2 = shore[k + 1]
		var L := a.distance_to(b)
		if L < 0.5:
			continue
		var nrm := Vector2(-(b.y - a.y), b.x - a.x) / L
		if _depth(a + nrm * 3.0) < 0.0:
			nrm = -nrm
		var s := 0.0
		while s < L:
			var p := a.lerp(b, s / L)
			s += 10.0
			n += 1
			var worst := 0.0
			var wet := false
			var last := _h(p.x - nrm.x * 2.0, p.y - nrm.y * 2.0)
			for d in range(-1, int(face) + 4):
				var q := p + nrm * d
				var h := _h(q.x, q.y)
				if absf(h - last) > worst:
					worst = absf(h - last)
					wet = h < 0.5
				last = h
				dump.append([q.x, q.y, h, "face"])
			if p.x < SEAM2 and p.x >= SEAM3 and worst > steep3:
				steep3 = worst
				steep3_at = p
			if p.x < SEAM3 and p.x >= SEAM4 and worst > steep4:
				steep4 = worst
				steep4_at = p
			if p.x < SEAM4 and worst > steep5:
				steep5 = worst
				steep5_at = p
			if worst > limit:
				over += 1
				if p.x < SEAM2 and p.x >= SEAM3:
					over3 += 1
				if p.x < SEAM3 and p.x >= SEAM4:
					over4 += 1
				if p.x < SEAM4:
					over5 += 1
				if p.x < -3100.0 and p.y < 9800.0:
					over_draw += 1
			var own := 0.0          # the land's own, outside the line: 30 m to 2 m out
			last = _h(p.x - nrm.x * 30.0, p.y - nrm.y * 30.0)
			for d in range(-29, -1):
				var q := p + nrm * d
				var h := _h(q.x, q.y)
				own = maxf(own, absf(h - last))
				last = h
			land_steep = maxf(land_steep, own)
			if worst > steep:
				steep = worst
				steep_at = p
			if wet and worst > steep_wet:
				steep_wet = worst
				steep_wet_at = p
	print("OXWATER W9 piece 5 (west of x -8700): the steepest %.1f degrees at (%.0f, %.0f), %d places over 27.5 degrees" % [rad_to_deg(atan(steep5)), steep5_at.x, steep5_at.y, over5])
	print("OXWATER W9 piece 4 (x -8700 to -6700): the steepest %.1f degrees at (%.0f, %.0f), %d places over 27.5 degrees" % [rad_to_deg(atan(steep4)), steep4_at.x, steep4_at.y, over4])
	print("OXWATER W9 piece 3 (x -6700 to -4900): the steepest %.1f degrees at (%.0f, %.0f), %d places over 27.5 degrees" % [rad_to_deg(atan(steep3)), steep3_at.x, steep3_at.y, over3])
	_say(steep <= limit and over3 == 0 and over4 == 0 and over5 == 0,
		"W9 the banks in the game: %d places of the shore every 10 m, across the face metre by metre: the steepest falls %.2f m in a metre (%.1f degrees) at (%.0f, %.0f), %d steeper than 27.5 degrees (the builder's limit; its own arithmetic says 26.7 at (-3230, 9734)), %d of them on the draw's sides; the steepest by the water %.1f degrees at (%.0f, %.0f); the land's own outside the line, 2 to 30 m out, %.1f degrees at its steepest" % [
			n, steep, rad_to_deg(atan(steep)), steep_at.x, steep_at.y, over, over_draw, rad_to_deg(atan(steep_wet)), steep_wet_at.x, steep_wet_at.y, rad_to_deg(atan(land_steep))])


# ---- W5: the boat -------------------------------------------------------------------------------------------------------
func _boat() -> void:
	var end := Vector2(float(ramp[-1][0]), float(ramp[-1][1]))
	var before := Vector2(float(ramp[-2][0]), float(ramp[-2][1]))
	var out := (end - before).normalized()
	var at := end + out * 4.0
	await _put(Vector3(at.x - 6.0, 1.0, at.y), Vector3(out.x, 0, out.y))
	_spawned.clear()
	var v: Node3D = main.spawn_entity({"id": BOAT, "xform": Transform3D(Basis.looking_at(-Vector3(out.x, 0, out.y), Vector3.UP), Vector3(at.x, float(city.water_at(at.x, at.y)) + 0.3, at.y)), "transient": true})
	await _wait(2.0)
	if v == null:
		_say(false, "W5 a motorboat is put at the ramp's wet end")
		return
	await _board(v)
	if me.vehicle != v:
		_say(false, "W5 the host gets in the boat at the ramp's end (in %s)" % [me.vehicle])
		return
	print("OXWATER W5 the boat at (%.0f, %.0f), %.2f m of water under its middle" % [v.global_position.x, v.global_position.z, float(city.water_at(at.x, at.y)) - _h(at.x, at.y)])
	var legs: Array = ROUTE.duplicate()
	var back: Array = ROUTE.duplicate()
	back.reverse()
	back.append(end + out * 25.0)
	# Pieces 2 to 5 first (the east run ends beached on the ramp's shallows): west along the open water to within 55 m of the map's west edge, x -10050, and back to 60 m off the ramp's end.
	var west_legs: Array = ROUTE_W.duplicate()
	var west_back: Array = ROUTE_W.duplicate()
	west_back.reverse()
	west_back.append(end + out * 60.0)
	var res_w: Dictionary = await _drive(v, west_legs, "west", EDGE_X + 55.0)
	var res_wb: Dictionary = await _drive(v, west_back.slice(1), "west back")
	var west_only := "--oxwater-only=west" in OS.get_cmdline_user_args()
	var res_out: Dictionary = {} if west_only else await _drive(v, legs, "out")
	var res_back: Dictionary = {} if west_only else await _drive(v, back.slice(1), "back")
	me.auto_drive = Vector3(0, 0, 0)
	var ok_w: bool = res_w["reached"] and res_wb["reached"] and res_w["aground"] == 0 and res_wb["aground"] == 0 and res_w["min_x"] <= EDGE_X + 55.0
	var ok: bool = not west_only and res_out["reached"] and res_back["reached"] and res_out["aground"] == 0 and res_back["aground"] == 0 and v.global_basis.y.dot(Vector3.UP) > 0.8
	_say(ok_w, "W5 pieces 2 to 5: the motorboat from the ramp's end west past x -4900, -6700 and -8700 to within 55 m of the map's west edge, x -10050 (as near as x %.0f): %s in %.0f s, aground in %d steps, the least under its keel %.2f m at (%.0f, %.0f); and back to 60 m off the ramp's end: %s in %.0f s, aground in %d steps, the least under its keel %.2f m at (%.0f, %.0f); health %.0f" % [
		res_w["min_x"], "there" if res_w["reached"] else "short (stuck at (%.0f, %.0f))" % [res_w["at"].x, res_w["at"].y], res_w["time"], res_w["aground"], res_w["least"], res_w["least_at"].x, res_w["least_at"].y,
		"there" if res_wb["reached"] else "short (stuck at (%.0f, %.0f))" % [res_wb["at"].x, res_wb["at"].y], res_wb["time"], res_wb["aground"], res_wb["least"], res_wb["least_at"].x, res_wb["least_at"].y, v.health])
	if west_only:
		me._use()
		await _wait(1.0)
		v.queue_free()
		return
	_say(ok, "W5 the motorboat from the ramp's wet end east along z 9900 to the main river and north to z %.0f: %s in %.0f s, aground in %d steps, the least under its keel %.2f m at (%.0f, %.0f); and back to 25 m off the ramp's end: %s in %.0f s, aground in %d steps, the least under its keel %.2f m at (%.0f, %.0f); health %.0f" % [
		ROUTE[-1].y, "there" if res_out["reached"] else "short (stuck at (%.0f, %.0f))" % [res_out["at"].x, res_out["at"].y], res_out["time"], res_out["aground"], res_out["least"], res_out["least_at"].x, res_out["least_at"].y,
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


## Drives v through the places in turn; {reached, time, aground (steps), least (m under the keel), least_at, at}.
func _drive(v: Node3D, places: Array, what: String, stop_x := -INF) -> Dictionary:
	var b: Dictionary = v.boat
	var t := 0.0
	var aground := 0
	var least := INF
	var least_at := Vector2.ZERO
	var next := 0
	var last_log := -10.0
	var last_pos := Vector2(v.global_position.x, v.global_position.z)
	var still := 0.0
	var first_aground := ""
	var min_x := INF
	while next < places.size() and t < 600.0:
		var pos := Vector2(v.global_position.x, v.global_position.z)
		min_x = minf(min_x, pos.x)
		if pos.x <= stop_x:       # (as near the west end as asked: that is the last place reached)
			next = places.size()
			me.auto_drive = Vector3(-1.0, 0.0, 0.0)       # (brake: the boat comes to rest short of the shallows)
			await _wait(3.0)
			me.auto_drive = Vector3(0, 0, 0)
			break
		var target: Vector2 = places[next]
		if pos.distance_to(target) < 30.0:
			next += 1
			continue
		var fwd := Vector2(v.global_basis.z.x, v.global_basis.z.z).normalized()
		var side := Vector2(v.global_basis.x.x, v.global_basis.x.z).normalized()
		var want := (target - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		var thr := 1.0 if absf(err) < 0.7 else 0.45
		if stop_x > -INF and pos.x < stop_x + 150.0:      # (slowly to the west end: it is a bank, not water to run at)
			thr = minf(thr, 0.15)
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
			if first_aground == "":
				first_aground = "(%.0f, %.0f)" % [pos.x, pos.y]
				print("OXWATER W5 %s AGROUND at (%.0f, %.0f) after %.1f s: %.2f m under the keel, the water %.2f m deep there" % [what, pos.x, pos.y, t, under, float(city.water_at(pos.x, pos.y)) - _h(pos.x, pos.y)])
		if t - last_log >= 2.0:
			last_log = t
			print("OXWATER W5 %s t %.0f (%.0f, %.0f) %.1f m/s, %.2f m under the keel, the water %.2f m deep, heading for (%.0f, %.0f)" % [what, t, pos.x, pos.y, v.linear_velocity.length(), under, float(city.water_at(pos.x, pos.y)) - _h(pos.x, pos.y), target.x, target.y])
			still = still + 2.0 if pos.distance_to(last_pos) < 3.0 else 0.0
			last_pos = pos
			if still >= 20.0:
				break
	return {"reached": next >= places.size(), "time": t, "aground": aground, "least": least, "least_at": least_at, "min_x": min_x, "at": Vector2(v.global_position.x, v.global_position.z)}


# ---- W6: swimmers out ---------------------------------------------------------------------------------------------------
## A shore place as the check uses it: the line's place nearest ("p"), its normal into the water ("nrm"), and the first place
## `first` m or more out along it with `deep` m of water ("start", INF where there is none within 160 m).
func _shore_place(at: Vector2, first := 10, deep := 1.6) -> Dictionary:
	var best := 0
	for n in line.size():
		if line[n].distance_to(at) < line[best].distance_to(at):
			best = n
	var p: Vector2 = line[best]
	var tan := (line[(best + 1) % line.size()] - line[(best - 1 + line.size()) % line.size()]).normalized()
	var nrm := Vector2(-tan.y, tan.x)
	if _depth(p + nrm * 5.0) < 0.0:
		nrm = -nrm
	var start := Vector2.INF
	for d in range(first, 160, 2):
		var q := p + nrm * d
		if float(city.water_at(q.x, q.y)) - _h(q.x, q.y) >= deep and _depth(q) > 0.0:
			start = q
			break
	return {"p": p, "nrm": nrm, "start": start}


## The shore places, with the made fault's: the place that Windows 763 left in the gorge's open mouth, put back.
func _shore_list() -> Array:
	var out: Array = SHORE_AT + [STEEPEST]
	if "--oxwater-noland" in OS.get_cmdline_user_args():
		out[out.find(MOVED)] = MOUTH
	return out


## W6, the list itself: a place with water before it must have land behind it, or its swimmer swims for a shore that is not there.
func _land_behind() -> void:
	var none: Array = []
	var held := 0
	var most := 0.0
	var most_at := Vector2.ZERO
	for at: Vector2 in _shore_list():
		var s := _shore_place(at)
		if s["start"] == Vector2.INF:
			continue
		held += 1
		var p: Vector2 = s["p"]
		var water: float = float(city.water_at(s["start"].x, s["start"].y))
		var d := -(p.distance_to(s["start"]))
		while d <= LAND_WITHIN and _h(p.x - s["nrm"].x * d, p.y - s["nrm"].y * d) <= water + 1.0:
			d += 1.0
		if d > LAND_WITHIN:
			none.append("(%.0f, %.0f) has NO LAND BEHIND IT: nothing 1 m over the water within %.0f m of it, straight in. Has the shore moved? Move the place in SHORE_AT to a real bank" % [p.x, p.y, LAND_WITHIN])
		elif d > most:
			most = d
			most_at = p
	_say(none.is_empty() and held >= 6, "W6 every shore place with water before it has land behind it: %d places, the farthest land %.0f m behind the line, at (%.0f, %.0f)%s" % [
		held, most, most_at.x, most_at.y, "" if none.is_empty() else "; " + "; ".join(none)])


## One swimmer, put at `start` and held forward along `way` until on their feet a metre over the water, or for 120 s (from water under
## 1.6 m deep they may wade).
func _swim_out(start: Vector2, way: Vector2, deep := 1.6) -> Dictionary:
	var s: Dictionary = Movement.conf()["swim"]
	var water: float = float(city.water_at(start.x, start.y))
	await _put(Vector3(start.x, water - float(s["float"]), start.y), Vector3(way.x, 0, way.y))
	await _wait(1.0)
	var swam: bool = me.stance == "swim"
	Input.action_press("move_fwd")
	var t := 0.0
	var steepest := 0.0
	var last := Vector2(me.global_position.x, me.global_position.z)
	while t < 120.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var here := Vector2(me.global_position.x, me.global_position.z)
		if here.distance_to(last) > 0.5:
			steepest = maxf(steepest, absf(_h(here.x, here.y) - _h(last.x, last.y)) / here.distance_to(last))
			last = here
		if me.stance == "" and me.is_on_floor() and _h(here.x, here.y) > water + 1.0:
			break
	Input.action_release("move_fwd")
	var here := Vector2(me.global_position.x, me.global_position.z)
	var ok: bool = (swam or deep < 1.6) and me.stance == "" and me.is_on_floor() and _h(here.x, here.y) > water + 1.0
	return {"ok": ok, "swam": swam, "text": "%s after %.0f s at (%.0f, %.0f), %.1f m over the water, the ground %.0f degrees at its steepest on the way" % [
		"out on its feet" if ok else "STILL IN ('%s')" % me.stance, t, here.x, here.y, _h(here.x, here.y) - water, rad_to_deg(atan(steepest))]}


func _swimmers(places: Array = _shore_list(), first := 10, tag := "W6", need := 6, deep := 1.6) -> void:
	var outs: Array = []
	var good := 0
	var tried := 0
	for at: Vector2 in places:
		var s := _shore_place(at, first, deep)
		var p: Vector2 = s["p"]
		var start: Vector2 = s["start"]
		if start == Vector2.INF:
			outs.append("(%.0f, %.0f): no water %.1f m deep within 160 m of it, along the line's normal (a dry bank)" % [p.x, p.y, deep])
			print("OXWATER %s (%.0f, %.0f) has no water in front of it" % [tag, p.x, p.y])
			continue
		tried += 1
		var got := await _swim_out(start, -s["nrm"], deep)
		good += int(got["ok"])
		outs.append("(%.0f, %.0f): %s from %.0f m out, %s" % [p.x, p.y, "swam" if got["swam"] else "NOT swimming", p.distance_to(start), got["text"]])
		print("OXWATER %s %s" % [tag, outs[-1]])
	_say(good == tried and tried >= need, "%s swimmers out at %d of %d shore places tried with water before them (%d places): %s" % [tag, good, tried, places.size(), "; ".join(outs)])


## W6 in the gorge's mouth: a swimmer in open water, no shore ahead, turns to the nearest land and swims to it.
func _mouth_swimmer() -> void:
	var start: Vector2 = _shore_place(MOUTH)["start"]
	if start == Vector2.INF:
		_say(false, "W6 the gorge's mouth: no water 1.6 m deep at (%.0f, %.0f)" % [MOUTH.x, MOUTH.y])
		return
	var water: float = float(city.water_at(start.x, start.y))
	var way := Vector2(0, -1)      # (the made fault: straight on up the gorge, as the check swam before)
	var far := INF
	if not "--oxwater-noturn" in OS.get_cmdline_user_args():
		for k in 72:
			var u := Vector2.from_angle(TAU * k / 72.0)
			for d in range(1, 301):
				if d >= far:
					break
				if _h(start.x + u.x * d, start.y + u.y * d) > water + 1.0:
					far = d
					way = u
					break
	var got := await _swim_out(start, way)
	_say(got["ok"], "W6 a swimmer in the gorge's mouth at (%.0f, %.0f) turns to %s: %s, %s" % [start.x, start.y,
		"the nearest land, %.0f m off towards (%.0f, %.0f)" % [far, start.x + way.x * far, start.y + way.y * far] if far < INF else "no land (straight on, north)",
		"swam" if got["swam"] else "NOT swimming", got["text"]])



# ---- the Sump (Stanehollow's pit): a swimmer put in at four places round it gets out on their feet inside 60 s (Emmett's play fault, Windows 31fec2dde) ----
const SUMP_STARTS := [Vector2(7842, 5600), Vector2(7831, 5639), Vector2(7544, 5598), Vector2(7829, 5589)]      # (east, south, west, north: the checker's)
const SUMP_MIDDLE := Vector2(7690, 5600)

## The waterline places of the Sump whose bank is gentler than 27.5 degrees across the waterline (a place where a swimmer can walk out): [dry place, direction up the bank].
func _sump_beaches() -> Array:
	var out: Array = []
	var x := 7520.0
	while x <= 7860.0:
		var z := 5470.0
		while z <= 5720.0:
			var water: float = float(city.water_at(x, z))
			var hd := _h(x, z)
			if hd >= water and not (_sump_wet(x, z)):
				for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
					var q: Vector2 = Vector2(x, z) + d * 2.0
					var q2: Vector2 = Vector2(x, z) + d * 4.0
					if _sump_wet(q.x, q.y) and _sump_wet(q2.x, q2.y):
						var slope := maxf(absf(hd - _h(q.x, q.y)), absf(_h(q.x, q.y) - _h(q2.x, q2.y))) / 2.0
						if rad_to_deg(atan(slope)) < 27.5:
							# and on up the bank: six more steps of 2 m, none steeper than 27.5 degrees, ending 1 m or more over the water
							var up := true
							var prev := hd
							for k in range(1, 7):
								var u: Vector2 = Vector2(x, z) - d * 2.0 * k
								var hu := _h(u.x, u.y)
								if rad_to_deg(atan(absf(hu - prev) / 2.0)) >= 27.5:
									up = false
								prev = hu
							# and gentle across as well as along: a 45 degree face that runs askew of the grid reads as a gentle bank down its own length
							var side: Vector2 = Vector2(d.y, d.x) * 2.0
							for k in range(-2, 7):
								var u: Vector2 = Vector2(x, z) - d * 2.0 * k
								var along := (_h(u.x - d.x, u.y - d.y) - _h(u.x + d.x, u.y + d.y)) / 2.0
								var across := (_h(u.x + side.x, u.y + side.y) - _h(u.x - side.x, u.y - side.y)) / 4.0
								if rad_to_deg(atan(Vector2(along, across).length())) >= 27.5:
									up = false
							if up and prev > water + 1.0:
								out.append([Vector2(x, z), -d])
			z += 2.0
		x += 2.0
	return out


func _sump_wet(x: float, z: float) -> bool:
	return _h(x, z) < float(city.water_at(x, z)) and city.water_at(x, z) >= 36.5


func _sump_swim(start: Vector2, target: Vector2, limit: float) -> Dictionary:
	var water: float = float(city.water_at(start.x, start.y))
	var s: Dictionary = Movement.conf()["swim"]
	var way := (target - start).normalized()
	await _put(Vector3(start.x, water - float(s["float"]), start.y), Vector3(way.x, 0, way.y))
	await _wait(1.0)
	var swam: bool = me.stance == "swim"
	Input.action_press("move_fwd")
	var t := 0.0
	while t < limit:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var here := Vector2(me.global_position.x, me.global_position.z)
		if here.distance_to(target) > 2.0:
			var to := (target - here).normalized()
			me.rotation.y = atan2(-to.x, -to.y)
		if me.stance == "" and me.is_on_floor() and _h(here.x, here.y) > water + 1.0:
			break
	Input.action_release("move_fwd")
	var end := Vector2(me.global_position.x, me.global_position.z)
	var ok: bool = swam and me.stance == "" and me.is_on_floor() and _h(end.x, end.y) > water + 1.0
	return {"ok": ok, "t": t, "text": "%s after %.0f s at (%.0f, %.0f), %.1f m over the water" % ["out on its feet" if ok else "STILL IN ('%s')" % me.stance, t, end.x, end.y, _h(end.x, end.y) - water]}


func _sump() -> void:
	var beaches := _sump_beaches()
	var outs: Array = []
	var good := 0
	for named: Vector2 in SUMP_STARTS:
		# 6 m or more off the bank, in water 2 m deep or more: from the named place towards the middle
		var start := named
		var water: float = float(city.water_at(named.x, named.y))
		var d := 0.0
		while d < 120.0 and (water - _h(start.x, start.y) < 2.0 or named.distance_to(start) < 6.0):
			d += 2.0
			start = named + (SUMP_MIDDLE - named).normalized() * d
		if beaches.is_empty():
			outs.append("(%.0f, %.0f): the Sump has no bank gentler than 27.5 degrees to walk out by" % [named.x, named.y])
			print("OXWATER W6s %s" % outs[-1])
			continue
		var best: Array = beaches[0]
		for b: Array in beaches:
			if start.distance_to(b[0]) < start.distance_to(best[0]):
				best = b
		var target: Vector2 = best[0] + best[1] * 12.0
		var got := await _sump_swim(start, target, 60.0)
		good += int(got["ok"])
		outs.append("from (%.0f, %.0f) %.0f m from its bank, %.0f m to the nearest walk-out at (%.0f, %.0f): %s" % [start.x, start.y, start.distance_to(named), start.distance_to(best[0]), best[0].x, best[0].y, got["text"]])
		print("OXWATER W6s %s" % outs[-1])
	_say(good == SUMP_STARTS.size(), "W6s the Sump: swimmers out on their feet inside 60 s at %d of %d places (%d walk-out places of the bank): %s" % [good, SUMP_STARTS.size(), beaches.size(), "; ".join(outs)])

# ---- W7: up the steepest bank -------------------------------------------------------------------------------------------
func _walk_up(at: Vector2) -> void:
	var best := 0
	for n in line.size():
		if line[n].distance_to(at) < line[best].distance_to(at):
			best = n
	var p: Vector2 = line[best]
	var tan := (line[(best + 1) % line.size()] - line[(best - 1 + line.size()) % line.size()]).normalized()
	var nrm := Vector2(-tan.y, tan.x)
	if _depth(p + nrm * 5.0) < 0.0:
		nrm = -nrm
	# The face's foot: the lowest ground along the normal within the face (in the draw, short of its other side).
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
	while t < 60.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var here := Vector2(me.global_position.x, me.global_position.z)
		if here.distance_to(foot) >= foot.distance_to(top) - 1.0:
			break
	Input.action_release("move_fwd")
	var here := Vector2(me.global_position.x, me.global_position.z)
	var ok := here.distance_to(foot) >= foot.distance_to(top) - 1.5 and me.global_position.y > top_h - 1.0
	_say(ok, "W7 up the steepest bank (piece %s) at (%.0f, %.0f): from its foot (%.0f, %.0f) at %.1f m (%s) toward the top %.0f m off at %.1f m: %s after %.0f s, at (%.0f, %.0f), %.1f m" % [
		"5" if at.x < SEAM4 else ("4" if at.x < SEAM3 else ("3" if at.x < SEAM2 else "1")), p.x, p.y, foot.x, foot.y, low, "under the water" if low < float(city.water_at(foot.x, foot.y)) else "dry: this bank is the draw's, not the water's", foot.distance_to(top), top_h,
		"at the top" if ok else "SHORT", t, here.x, here.y, me.global_position.y])


# ---- W8: a car down the ramp --------------------------------------------------------------------------------------------
func _car() -> void:
	var start := Vector2(ROAD_END.x, ROAD_END.y - 40.0)
	await _put(Vector3(start.x - 4.0, _h(start.x - 4.0, start.y) + 0.5, start.y), Vector3(0, 0, 1))
	_spawned.clear()
	var car: Node3D = main._server_spawn({"id": CAR, "xform": Transform3D(Basis.looking_at(Vector3(0, 0, -1), Vector3.UP), Vector3(start.x, _h(start.x, start.y) + 0.8, start.y))}, 1)
	await _wait(2.0)
	if car == null:
		_say(false, "W8 a car is put on the road above the ramp")
		return
	for side in [-1.8, 1.8, -2.4, 2.4]:
		me.velocity = Vector3.ZERO
		me.global_position = car.to_global(Vector3(side, 0.5, 0.0))
		await _wait(0.5)
		me._use()
		await _wait(1.0)
		if me.vehicle == car:
			break
	if me.vehicle != car:
		_say(false, "W8 the host gets in the car on the road above the ramp")
		return
	var path: Array = []
	for r in ramp:
		path.append(Vector2(float(r[0]), float(r[1])))
	var end: Vector2 = path[-1]
	path.append(end + (end - path[-2]).normalized() * 40.0)
	var next := 0
	var t := 0.0
	var reached_water := -1.0
	var jolt := 0.0
	var jolt_at := Vector2.ZERO
	var last_vy := 0.0
	var slowest_dry := INF
	var slowest_at := Vector2.ZERO
	var last_log := -10.0
	var looked_ahead := false
	while t < 60.0:
		var pos := Vector2(car.global_position.x, car.global_position.z)
		while next < path.size() - 1 and pos.distance_to(path[next]) < 8.0:
			next += 1
		var fwd := Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()
		var side := Vector2(car.global_basis.x.x, car.global_basis.x.z).normalized()
		var want: Vector2 = (path[next] - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		var speed: float = car.linear_velocity.length()
		me.auto_drive = Vector3(0.5 if speed < 8.0 else 0.0, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var vy: float = car.linear_velocity.y
		if t > 1.0 and absf(vy - last_vy) > jolt:
			jolt = absf(vy - last_vy)
			jolt_at = pos
		last_vy = vy
		var wet := _wet(pos.x, pos.y)
		if t > 3.0 and not wet and speed < slowest_dry and pos.distance_to(ROAD_END) < 230.0 and pos.y > ROAD_END.y:
			slowest_dry = speed
			slowest_at = pos
		if wet and reached_water < 0.0:
			reached_water = t
			print("OXWATER W8 the car reaches the water at (%.0f, %.0f) after %.1f s, %.1f m/s" % [pos.x, pos.y, t, speed])
		if t - last_log >= 2.0:
			last_log = t
			print("OXWATER W8 t %.0f (%.0f, %.0f) y %.2f (the ground %.2f, the water %.2f) %.1f m/s" % [t, pos.x, pos.y, car.global_position.y, _h(pos.x, pos.y), city.water_at(pos.x, pos.y), speed])
			if t > 5.0 and speed < 0.5 and reached_water < 0.0 and not looked_ahead:
				looked_ahead = true
				_what_stops(car)
		if reached_water > 0.0 and t > reached_water + 15.0:
			break
	me.auto_drive = Vector3(0, 0, 0)
	var at := Vector2(car.global_position.x, car.global_position.z)
	_say(reached_water > 0.0 and slowest_dry > 1.0,
		"W8 a car driven down the ramp from 40 m up the road: %s; the slowest it went on dry ground past the road's end %.1f m/s at (%.0f, %.0f); the biggest jolt %.2f m/s in a step at (%.0f, %.0f); 15 s after: at (%.0f, %.0f), %.2f m under the water's surface, the driver %s, health %.0f" % [
			"in the water after %.1f s" % reached_water if reached_water > 0.0 else "NEVER IN THE WATER (at (%.0f, %.0f) after %.0f s)" % [at.x, at.y, t],
			slowest_dry, slowest_at.x, slowest_at.y, jolt, jolt_at.x, jolt_at.y, at.x, at.y, float(city.water_at(at.x, at.y)) - car.global_position.y,
			"still in it" if me.vehicle == car else "out ('%s')" % me.stance, float(car.get("health")) if car.get("health") != null else -1.0])


## What stands in front of a stopped car: rays ahead at three heights and three offsets across.
func _what_stops(car: Node3D) -> void:
	var space := car.get_world_3d().direct_space_state
	var fwd := car.global_basis.z.normalized()
	var side := car.global_basis.x.normalized()
	for up in [-0.3, -0.1, 0.05, 0.2, 0.6, 1.2]:
		for across in [-0.8, 0.0, 0.8]:
			var from: Vector3 = car.global_position + Vector3.UP * float(up) + side * float(across)
			var q := PhysicsRayQueryParameters3D.create(from, from + fwd * 6.0)
			q.exclude = [car.get_rid(), me.get_rid()]
			var hit := space.intersect_ray(q)
			if hit.is_empty():
				print("OXWATER W8 ahead at %.1f up, %.1f across: nothing within 6 m" % [up, across])
			else:
				var c: Object = hit["collider"]
				print("OXWATER W8 ahead at %.1f up, %.1f across: %s (%s) at (%.1f, %.2f, %.1f), %.1f m off, its face's normal %s" % [up, across, str(c.get_path()) if c is Node else str(c), c.get_class(), hit["position"].x, hit["position"].y, hit["position"].z, from.distance_to(hit["position"]), hit["normal"]])
				if up == 0.2 and across == 0.0:
					_faces_near(c, hit["position"])
	var seen := {}
	var bx := BoxShape3D.new()
	bx.size = Vector3(2.2, 1.0, 1.0)
	for ahead in range(0, 9):
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = bx
		q.exclude = [car.get_rid(), me.get_rid()]
		q.transform = Transform3D(car.global_basis, car.global_position + fwd * float(ahead) + Vector3.UP * 0.7)
		for hit in space.intersect_shape(q, 8):
			var o: Object = hit["collider"]
			var key := "%s %d" % [o.get_path() if o is Node else str(o), int(hit.get("shape", 0))]
			if not seen.has(key):
				seen[key] = true
				print("OXWATER W8 a 2.2 x 1 m box %d m ahead meets %s" % [ahead, key])
				_faces_near(o, q.transform.origin)
	print("OXWATER W8 the car is a %s, heading %s, velocity %s, angular %s, auto_drive %s" % [car.get_class(), car.global_basis.z, car.get("linear_velocity"), car.get("angular_velocity"), me.auto_drive])
	for dz in [-4.0, -2.0, 0.0, 2.0, 4.0, 6.0, 8.0]:
		var row := ""
		for dx in [-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0, 8.0]:
			row += " %6.2f" % _h(car.global_position.x + dx, car.global_position.z + dz)
		print("OXWATER W8 ground at z %+.0f from the car, x -6 to +8 every 2:%s" % [dz, row])
	for w in car.get("wheels") if car.get("wheels") is Array else []:
		if w is VehicleWheel3D:
			print("OXWATER W8 wheel %s in contact %s, skid %.2f" % [w.name, w.is_in_contact(), w.get_skidinfo()])


## The triangles of a trimesh collider within 3 m of a place: what the car's ray struck (its owner's name, then each triangle's corners).
func _faces_near(c: Object, at: Vector3) -> void:
	if not c is CollisionObject3D:
		return
	for oid in c.get_shape_owners():
		var o: Node = c.shape_owner_get_owner(oid)
		for si in c.shape_owner_get_shape_count(oid):
			var sh: Shape3D = c.shape_owner_get_shape(oid, si)
			if sh is BoxShape3D and o is Node3D:
				var bx: Vector3 = (o as Node3D).global_position
				if bx.distance_to(at) < 3.0:
					print("OXWATER W8 box of %s: size %s centred (%.2f, %.2f, %.2f)" % [o.name, (sh as BoxShape3D).size, bx.x, bx.y, bx.z])
				continue
			if not sh is ConcavePolygonShape3D:
				continue
			var f: PackedVector3Array = (sh as ConcavePolygonShape3D).get_faces()
			var xf: Transform3D = (o as Node3D).global_transform if o is Node3D else Transform3D.IDENTITY
			for t in range(0, f.size(), 3):
				var a: Vector3 = xf * f[t]
				var b: Vector3 = xf * f[t + 1]
				var d: Vector3 = xf * f[t + 2]
				if a.distance_to(at) < 3.0 or b.distance_to(at) < 3.0 or d.distance_to(at) < 3.0:
					print("OXWATER W8 face of %s (%s): (%.2f, %.2f, %.2f) (%.2f, %.2f, %.2f) (%.2f, %.2f, %.2f)" % [o.name, o.get_parent().name if o.get_parent() else "-", a.x, a.y, a.z, b.x, b.y, b.z, d.x, d.y, d.z])


## Pictures of the launch for a look (with a window): from above, and on foot at the road's corner looking down to the water.
func _pictures() -> void:
	if DisplayServer.get_name() == "headless":
		print("OXWATER pictures: none (headless)")
		return
	var dir := ProjectSettings.globalize_path("res://.test/river_pics")
	DirAccess.make_dir_recursive_absolute(dir)
	get_window().size = Vector2i(1920, 1080)
	Rules.set_value("base:day_length", 0.0)
	Net.ui_open = false
	var cam := Camera3D.new()
	cam.far = 3000.0
	cam.fov = 60.0
	main.add_child(cam)
	await _put(Vector3(ROAD_END.x, _h(ROAD_END.x, ROAD_END.y) + 0.5, ROAD_END.y + 30.0), Vector3(0, 0, 1))
	me.visible = false
	var views := [["launch_above", Vector3(-3360.0, 130.0, 9500.0), Vector3(-3180.0, 0.0, 9730.0)],
		["launch_on_foot", Vector3(ROAD_END.x, _h(ROAD_END.x, ROAD_END.y) + 1.7, ROAD_END.y - 2.0), Vector3(-3150.0, 0.0, 9780.0)]]
	for v: Array in views:
		cam.look_at_from_position(v[1], v[2], Vector3.UP)
		cam.current = true
		await _wait(4.0)
		await RenderingServer.frame_post_draw
		var path: String = dir.path_join(str(v[0]) + ".png")
		var err := get_viewport().get_texture().get_image().save_png(path)
		print("OXWATER picture %s: %s" % [v[0], "saved" if err == OK else "NOT SAVED (%d)" % err])
	cam.current = false
	cam.queue_free()
	me.visible = true


# ---- the rest -----------------------------------------------------------------------------------------------------------
## Put the player at a point, facing a way, and hold them there until the ground around is built.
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
	print("OXWATER %s: %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	var args := OS.get_cmdline_user_args()
	var want := 9 if "--oxwater-only=ground" in args else (10 if "--oxwater-only=car" in args or "--oxwater-only=west" in args or "--oxwater-only=mouth" in args or "--oxwater-only=face" in args or "--oxwater-only=sump" in args else 17)
	print("OXGATE_WATER_GAME: %s" % ("PASS" if failed == 0 and said >= want else "FAIL (%d failed, %d of %d verdicts)" % [failed, said, want]))
	await _wait(0.3)
	get_tree().quit(1 if failed > 0 or said < want else 0)
