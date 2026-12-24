extends Node
## Check: Oxgate's smaller arm of water, in the game (tools/make_oxgate_arm.py digs it; job cards docs/cards/R04 to R11). The
## python check reads the map; this one plays it, on the lake's pattern (tools/oxgate_water.gd). The host only.
##     -- --host --oxarm --map=base:region
##     ... --oxarm-only=ground    the land, the banks, the far view and the corner map only (no boat, swimmer or walk)
##     ... --oxarm-break=reef     a made fault: a bar of land over the water across the mouth, where the arm meets the lake: A1 and A5 must FAIL
##     ... --oxarm-break=bar      a made fault: a bar of land over the water 6 km up, half way along the open stretch: A1 must FAIL
##     ... --oxarm-break=far      a made fault: the far country read 40 m to one side: A4 must FAIL
##     ... --far-cut-off            the far country drawn from its squares' corners alone, as before Iteration 1183: A4 must FAIL
##     ... --oxarm-break=nostair  a made fault: the stairs' solid shapes are taken away: A3 must FAIL
##     ... --oxarm-break=open     a made fault: the barricades' solid shapes are taken away: A8 must FAIL
##     ... --oxarm-break=heap     a made fault: a bar of earth just past the lake's end of the walls: A3e must FAIL
##     ... --oxarm-break=sums     a made fault: the map tool's heights read 0.2 m higher: A3e must FAIL
##     ... --oxarm-only=walls     the walled stretch only (A3)
##     ... --oxarm-only=roads     the closed roads only (A8, A8t)
##     ... --oxarm-only=bridges   the bridges only (A10, A11)
##     ... --oxarm-only=pictures  (in a window) two pictures into .test/arm_pics: from the bank by row_3_1's first bridge, and from over the big river to the split
##     ... --oxarm-only=split     where the arm opens into the big river: the boat out and in (A12), the swimmers of the last 250 m, every 40 m (A6)
##     ... --oxarm-break=cliff    a made fault: the nearest bank there stands up like a wall: A6 must FAIL
##     ... --oxarm-break=shut     a made fault: a bar of land across the arm just before the big river: A1 and A12 must FAIL
##     ... --oxarm-break=low      a made fault: a beam hung 4 m over the water under each bridge: A10 must FAIL
##     ... --oxarm-break=nofill   a made fault: the ground not filled up at the bridges' ends: A11 must FAIL
##     ... --oxarm-break=shortdeck  a made fault: each bridge's deck stops one place (25 m) short, the road on the cut's slope: A2 must FAIL
##     ... --oxarm-only=bank      the banks and the walk up the steepest (A9, A7)
##     ... --oxarm-break=aside    a made fault: the walker of A7 set off along the bank, not up it: A7 must FAIL
##     ... --oxarm-break=steep    a made fault: every bank of the arm cut over 20 m, not 66: A9 must FAIL
## The arm's middle line is the ring's (docs/cards/data/oxgate_ring.json), as far as the map's own cuts (oxgate_arm_*) hold it,
## so a new piece needs no new number here. The numbers are the lake check's (W1 to W9; W3 and W8 are its launch's: none here).
##   A1 no reef: along the middle and 10 m either side, every 5 m, from the lake's bed to 15 m short of the far end, 2 m of water or more;
##      past the far end the land closes it, or, where the arm opens into the big river, the water goes on as deep to that river's middle
##   A2 nothing wet that was dry: no place of an Oxgate square, and no place of a road or railway, is in the cut or wet beside it (but
##      within 8 m of a bridge's last corner a road may lie inside the cut's line, where the ground is filled up to it)
##   A4 the far view: no dry place by the arm more than 6 m from the water is under it in the far country as that is drawn (that it does not show the natural stretches is said, not judged)
##   A4m the corner map paints the arm's water as water and its banks as land (the lake's W4m, its rule for the painting's own edge too)
##   A3 the stretch between concrete walls: 4 m deep from wall to wall, a wall a swimmer cannot get through, and on both sides
##      the stairs out: a swimmer goes from the middle of the water to a stair, up it and on up the slope behind to open ground
##   A5 a motorboat goes from the lake up the arm to within 55 m of its far end, and back, never aground
##   A12 where the arm opens into the big river, one goes out into it, 400 m up it, 400 m down it and into the arm again;
##   A3e at the walls' four ends the solid ground is as deep, there is water to come in by to 12 m past them, a person walks from the
##      grass and along the bank from outside onto the walk and off again, and the solid ground is where the map tool reckons it (TOLD)
##   A6 swimmers climb out on both banks at each place, 160 m apart along every natural stretch, with no key but forward
##   A7 a person walks up the steepest bank from the water
##   A8 each road the water cuts: at each closed end a car driven at it and a person walking at it are stopped by the barricades, short
##      of the bank; A8t traffic sent to a closed end turns round there, and no car or walker comes past it
##   A10 each bridge's deck is solid from bank to bank and a boat has room under it; A11 past each end of its model the ground is up to the road
##   A9 the banks: every 10 m of both, across the face metre by metre, none steeper than 27.5 degrees
## Ends with OXGATE_ARM_GAME: PASS or FAIL, and exits nonzero on FAIL.

const Movement := preload("res://core/movement.gd")
const FarView := preload("res://core/far_view.gd")
const RING := "res://docs/cards/data/oxgate_ring.json"
const STRETCHES := ["smaller arm, mouth", "smaller arm, between walls", "smaller arm, north and east"]      # from the lake up
const RIVER := ["the river, before the split", "west arm, split to the park"]      # (and the big river's two at the arm's far end)
const NAME := "oxgate_arm"
const BOAT := "base:motorboat"
const CAR := "base:sedan"
const CLOSED := "oxgate_arm_closed"
const BRIDGE := "oxgate_arm_bridge"
const KIT_HALF := {"kit_bridge_road_130": 65.0, "kit_bridge_road_180": 90.0, "kit_bridge_road_300": 150.0}      # from a bridge's middle to the end of its model (tools/make_oxgate_arm_bridges.py, KITS)
const END_DROP := 0.5            # past that end the road stands no more than this over the ground beside it
const BRIDGE_CLEAR := 7.5        # the room a boat has under a bridge (tools/make_oxgate_arm_bridges.py)
const LAKE_AT := [Vector2(-1960, 8330), Vector2(-2058, 8222), Vector2(-2084, 8190)]       # the boat's start on the lake, and its way in to the mouth's first place
const STOP_SHORT := 55.0         # the boat turns this far from the far end (the cards)
const WALLS_X := -2085.0         # the walled stretch (tools/make_oxgate_arm.py WALLS): its middle, half the water's width
const WALLS_HALF := 20.0
const WALLS_Z := [7125.0, 8000.0]                 # from where to where along it the walls stand, and how their walk falls over the last piece of each end
const WALK := {"end": 25.0, "low": 1.5, "top": 4.1}
# Heights of the ground by the walls' ends as tools/make_oxgate_arm.py reckons them, [x, z, y]: that check holds its sums to this table and
# A3e holds the game's solid ground to it. New ones after the ground is changed: python3 tools/make_oxgate_arm.py --told
const TOLD := [[-2061.3, 7125.3, 1.427], [-2059.4, 7127.7, 1.649], [-2057.6, 7133.1, 2.194], [-2108.7, 7125.3, 1.469], [-2110.6, 7130.9, 2.166], [-2112.3, 7141.2, 4.024], [-2061.4, 7999.6, 1.442], [-2059.3, 7995.2, 1.817], [-2057.7, 7987.5, 2.459], [-2108.8, 7999.4, 1.462], [-2110.4, 7993.3, 2.243], [-2112.6, 7981.7, 4.19], [-2060.7, 7118.3, 0.314], [-2109.1, 8006.6, 1.178], [-2080.3, 7119.4, -3.274], [-2090.6, 8005.3, -3.383]]
const STAIR_AT := {-1.0: -25.0, 1.0: 25.0}        # and, in each whole square of it, the stair of each side
const WALLS_MID := "oxgate_arm_walls_mid"
const FAR_EDGE := 6.0
const ARM_WATER := 100.0         # water wider than this to one side of the middle is not the arm's own any more
const SWIM_EVERY := 160.0        # swimmers this often along the arm, one to each bank

var main: Node
var me: Node3D
var city: Node
var failed := 0
var said := 0
var cuts: Array = []             # each cut to the bed: {name, face, line}
var mid: Array = []              # the arm's middle as dug, every 5 m, from the lake: [place, width, the way across, how far along]
var length := 0.0
var steepest_at := Vector2.ZERO
var steepest_way := Vector2.ZERO
var closed: Array = []           # each closed end of a road: [its last place, the way the traffic comes at it]
var bridges: Array = []          # each bridge over the arm: {"way": its road, "deck": its deck's places (x, height, z), "at": the one nearest the arm's middle}
var walls: Array = []            # the walled stretch's squares with stairs in them, their middles


static func made_map(m: Dictionary) -> Dictionary:
	var args := OS.get_cmdline_user_args()
	var out := m.duplicate(true)
	if "--oxarm-break=reef" in args:
		out["earthworks"].append({"name": "oxarm_break_reef", "face": 4.0, "levels": [{"how": "fill", "y": 0.5,
			"line": [[-2190.0, 8135.0], [-2010.0, 8135.0], [-2010.0, 8165.0], [-2190.0, 8165.0]]}]})
		print("OXARM --oxarm-break=reef: a bar of land 0.5 m over the water across the mouth, z 8135 to 8165")
	if "--oxarm-break=bar" in args:
		out["earthworks"].append({"name": "oxarm_break_bar", "face": 4.0, "levels": [{"how": "fill", "y": 0.5,
			"line": [[-4815.0, 4090.0], [-4785.0, 4090.0], [-4785.0, 4410.0], [-4815.0, 4410.0]]}]})
		print("OXARM --oxarm-break=bar: a bar of land 0.5 m over the water across the arm, x -4815 to -4785")
	if "--oxarm-break=cliff" in args:
		var end := Vector2(-8740.0, 5561.0)
		var on := Vector2(-0.886, 0.463)
		var bank := Vector2(-0.463, -0.886)
		out["earthworks"].append({"name": "oxarm_break_cliff", "face": 1.0, "levels": [{"how": "fill", "y": 6.0,
			"line": [[-220.0, 27.0], [160.0, 27.0], [160.0, 70.0], [-220.0, 70.0]].map(func(c): return [(end + on * c[0] + bank * c[1]).x, (end + on * c[0] + bank * c[1]).y])}]})
		print("OXARM --oxarm-break=cliff: the arm's north bank by the split stands up like a wall, 10 m from the bed")
	if "--oxarm-break=shut" in args:
		out["earthworks"].append({"name": "oxarm_break_shut", "face": 4.0, "levels": [{"how": "fill", "y": 0.5,
			"line": [[-8725.0, 5470.0], [-8685.0, 5470.0], [-8685.0, 5610.0], [-8725.0, 5610.0]]}]})
		print("OXARM --oxarm-break=shut: a bar of land 0.5 m over the water across the arm just before the big river")
	if "--oxarm-break=heap" in args:
		var z: float = WALLS_Z[0]
		out["earthworks"].append({"name": "oxarm_break_heap", "face": 1.0, "levels": [{"how": "fill", "y": 4.0,
			"line": [[WALLS_X - 28.0, z - 8.0], [WALLS_X + 28.0, z - 8.0], [WALLS_X + 28.0, z - 4.0], [WALLS_X - 28.0, z - 4.0]]}]})
		print("OXARM --oxarm-break=heap: a bar of earth 4 m up just past the lake's end of the walls")
	if "--oxarm-break=steep" in args:
		for e in out["earthworks"]:
			if str(e.get("name", "")).begins_with(NAME) and float(e["levels"][0]["y"]) < 0.0 and float(e["face"]) > 20.0:
				e["face"] = 20.0
		print("OXARM --oxarm-break=steep: the arm's banks come down over 20 m")
	if "--oxarm-break=shortdeck" in args:
		for c in m["cells"]:
			if BRIDGE in str(c.get("block", "")):
				var by := Vector2(float(c["at"][0]), float(c["at"][1])) * float(m["cell_size"])
				for w in out["ways"]:
					var on: Array = w["run"].filter(func(q): return q.size() > 2 and by.distance_to(Vector2(q[0], q[1])) < 260.0)
					if on.size() > 2:
						(on[0] as Array).resize(2)
						(on[-1] as Array).resize(2)
		print("OXARM --oxarm-break=shortdeck: every bridge's deck stops one place short, so the road lies on the cut's slope")
	if "--oxarm-break=nofill" in args:
		out["earthworks"] = out["earthworks"].filter(func(e): return not (str(e.get("name", "")).begins_with(NAME) and "_fill_" in str(e.get("name", ""))))
		print("OXARM --oxarm-break=nofill: the ground at the bridges' ends is not filled up to the road")
	return out


func run(m: Node) -> void:
	main = m
	name = "OxgateArmTool"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	read_map(main)
	if cuts.is_empty() or mid.size() < 20:
		_say(false, "A0 the map has the arm's cut and the ring's middle line in it (map %s: %d cuts, %d places)" % [main.map_id, cuts.size(), mid.size()])
		_end()
		return
	print("OXARM the arm as dug: %.0f m from (%.0f, %.0f) to (%.0f, %.0f), %d cuts" % [length, mid[0][0].x, mid[0][0].y, mid[-1][0].x, mid[-1][0].y, cuts.size()])
	if "--oxarm-only=walls" in OS.get_cmdline_user_args():
		await _between_walls()
		await _wall_ends()
		_end()
		return
	if "--oxarm-only=pictures" in OS.get_cmdline_user_args():
		await _pictures()
		get_tree().quit(0)
		return
	if "--oxarm-only=bank" in OS.get_cmdline_user_args():
		await _banks()
		await _walk_up()
		_end()
		return
	if "--oxarm-only=bridges" in OS.get_cmdline_user_args():
		await _bridges()
		_end()
		return
	if "--oxarm-only=split" in OS.get_cmdline_user_args():
		if _opens():
			await _out_and_in()
		await _swimmers()
		_end()
		return
	if "--oxarm-only=boat" in OS.get_cmdline_user_args():
		await _put(Vector3(LAKE_AT[0].x, 1.0, LAKE_AT[0].y), Vector3(0, 0, -1))
		await _boat()
		_end()
		return
	if "--oxarm-only=roads" in OS.get_cmdline_user_args():
		await _roads()
		_end()
		return
	await _put(Vector3(LAKE_AT[0].x, 1.0, LAKE_AT[0].y), Vector3(0, 0, -1))
	_reef()
	_dry()
	await _banks()
	_far_and_map()
	if not "--oxarm-only=ground" in OS.get_cmdline_user_args():
		await _boat()
		if _opens():
			await _out_and_in()
		await _swimmers()
		await _between_walls()
		await _wall_ends()
		await _walk_up()
		await _bridges()
		await _roads()
	_end()


## What the map has of the arm: its cuts, its closed roads, the squares of its walls, and its middle line (tools/oxgate_arm_guest.gd reads it too).
func read_map(m: Node) -> void:
	main = m
	city = main.city
	for e in city.map.get("earthworks", []):
		if str(e.get("name", "")).begins_with(NAME) and str(e["levels"][0]["how"]) == "cut" and float(e["levels"][0]["y"]) < 0.0:
			var pts := PackedVector2Array()
			for p in e["levels"][0]["line"]:
				pts.append(Vector2(float(p[0]), float(p[1])))
			var box := Rect2(pts[0], Vector2.ZERO)
			for p in pts:
				box = box.expand(p)
			cuts.append({"name": str(e["name"]), "face": float(e["face"]), "line": pts, "box": box})
	for c in city.map.get("cells", []):
		if CLOSED in str(c.get("block", "")):
			var turn := int(c.get("turn", 0))
			var corner: Vector2 = [Vector2(-50, -50), Vector2(50, -50), Vector2(50, 50), Vector2(-50, 50)][turn]
			closed.append([Vector2(float(c["at"][0]), float(c["at"][1])) * float(city.cell_size) + corner, [Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0), Vector2(0, -1)][turn]])
		if WALLS_MID in str(c.get("block", "")):
			walls.append(Vector2(float(c["at"][0]), float(c["at"][1])) * float(city.cell_size))
	_read_middle()
	for c in city.map.get("cells", []):
		if BRIDGE in str(c.get("block", "")):
			var by := Vector2(float(c["at"][0]), float(c["at"][1])) * float(city.cell_size)
			for w in city.map.get("ways", []):
				var deck: Array = []
				for p in w["run"]:
					if p.size() > 2 and by.distance_to(Vector2(float(p[0]), float(p[1]))) < 260.0:
						deck.append(Vector3(float(p[0]), float(p[2]), float(p[1])))
				if deck.size() > 2:
					var at: Vector3 = deck[0]
					for p: Vector3 in deck:
						if _near_mid(Vector2(p.x, p.z)) < _near_mid(Vector2(at.x, at.z)):
							at = p
					var scene := FileAccess.get_file_as_string("res://mods/base/blocks/%s.tscn" % str(c["block"]).get_slice(":", 1))
					var half := 0.0
					for kit: String in KIT_HALF:
						if ("/%s.glb" % kit) in scene:
							half = KIT_HALF[kit]
					bridges.append({"way": str(w["name"]), "deck": deck, "at": at, "half": half, "mid": _model_mid(scene, by, deck)})


## The middle of a bridge's model on its road: where its block's scene stands it, from the square's own corner. (The nearest place of the road.)
func _model_mid(scene: String, middle_of_square: Vector2, deck: Array) -> Vector2:
	var m := RegEx.create_from_string("transform = Transform3D\\(([^)]*)\\)").search(scene)
	var n := m.get_string(1).split_floats(",") if m != null else PackedFloat64Array()
	var p := middle_of_square + (Vector2(n[9], n[11]) if n.size() == 12 else Vector2.INF)
	var a: Vector3 = deck[0]
	var b: Vector3 = deck[deck.size() - 1]
	return Geometry2D.get_closest_point_to_segment(p, Vector2(a.x, a.z), Vector2(b.x, b.z)) if p.is_finite() else Vector2.INF


## (A11) Past each end of each bridge's model the ground is up to the road: a car that leaves the road there drops no more than END_DROP.
## Asked of the solid ground 5 m to each side of the road's middle (the road itself is 4.1 m wide to a side), every metre as far as the road is a deck.
func _bridge_ends() -> void:
	var bad: Array = []
	var notes: Array = []
	for b: Dictionary in bridges:
		var deck: Array = b["deck"]
		var mid_at: Vector2 = b["mid"]
		var half: float = b["half"]
		if not mid_at.is_finite() or half <= 0.0:
			bad.append("%s: its model is not known" % b["way"])
			continue
		for way in [0, 1]:
			var end: Vector3 = deck[0] if way == 0 else deck[deck.size() - 1]
			var to := Vector2(end.x, end.z)
			var along := (to - mid_at).normalized()
			var from := mid_at + along * half
			var reach := minf(from.distance_to(to), 60.0)
			await _put(Vector3(from.x, _deck_y(deck, from) + 1.0, from.y) + Vector3(along.x, 0, along.y) * 4.0, Vector3(along.x, 0, along.y))
			await _wait(3.0)
			var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
			var worst := -INF
			var where := Vector2.ZERO
			var places := 0
			var d := 0.0
			while d <= reach:
				for off in [-5.0, 5.0]:
					var p: Vector2 = from + along * d + along.orthogonal() * off
					var y := _deck_y(deck, from + along * d)
					var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, y + 3.0, p.y), Vector3(p.x, y - 20.0, p.y), 1, [me.get_rid()]))
					places += 1
					var drop := y - float(hit["position"].y) if not hit.is_empty() else 99.0
					if drop > worst:
						worst = drop
						where = p
				d += 1.0
			var note := "%s's end by (%.0f, %.0f): the ground beside the road at most %.2f m under it, at (%.0f, %.0f), %d places" % [b["way"], from.x, from.y, maxf(worst, 0.0), where.x, where.y, places]
			notes.append(note)
			if worst > END_DROP or places < 10:
				bad.append(note)
	_say(bad.is_empty() and notes.size() == 2 * bridges.size(), "A11 past the bridges' ends the ground is up to the road (%.1f m at most): %s" % [END_DROP, "; ".join(notes if bad.is_empty() else bad)])


func _deck_y(deck: Array, p: Vector2) -> float:
	for n in deck.size() - 1:
		var a := Vector2(deck[n].x, deck[n].z)
		var b := Vector2(deck[n + 1].x, deck[n + 1].z)
		var t := (p - a).dot(b - a) / a.distance_squared_to(b)
		if t >= 0.0 and t <= 1.0:
			return lerpf(deck[n].y, deck[n + 1].y, t)
	return INF


## The ring's middle line as far as the arm is dug: its places from the lake up while they lie inside one of the cuts.
func _read_middle() -> void:
	var ring: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(RING))
	var pts: Array = []
	for want in STRETCHES:
		for s in ring["stretches"]:
			if s["name"] == want:
				var run: Array = (s["points"] as Array).duplicate()
				run.reverse()
				for p in run:
					var v := Vector3(float(p[0]), float(p[1]), float(p[2]))
					if pts.is_empty() or Vector2(pts[-1].x, pts[-1].y).distance_to(Vector2(v.x, v.y)) > 0.5:
						pts.append(v)
	var fine: Array = []
	for n in pts.size() - 1:
		var steps := maxi(1, roundi(Vector2(pts[n].x, pts[n].y).distance_to(Vector2(pts[n + 1].x, pts[n + 1].y)) / 5.0))
		for k in steps:
			fine.append(pts[n].lerp(pts[n + 1], float(k) / steps))
	fine.append(pts[-1])
	var dug: Array = []
	for v: Vector3 in fine:
		if _in_cut(Vector2(v.x, v.y)) < 40.0 and _walls_at(Vector2(v.x, v.y)) == "":
			break
		dug.append(v)
	# (the round end of a natural stretch stands past the last place by half the cut's width: back to where the water still has its width)
	while dug.size() > 2 and _in_cut(Vector2(dug[-1].x, dug[-1].y)) < _face_reach(dug[-1]) - 1.0:
		dug.pop_back()
	for n in dug.size():
		var a: Vector3 = dug[maxi(0, n - 1)]
		var b: Vector3 = dug[mini(dug.size() - 1, n + 1)]
		var way := Vector2(b.x - a.x, b.y - a.y).normalized()
		if n > 0:
			length += Vector2(dug[n - 1].x, dug[n - 1].y).distance_to(Vector2(dug[n].x, dug[n].y))
		mid.append([Vector2(dug[n].x, dug[n].y), dug[n].z, Vector2(-way.y, way.x), length])


func _face_reach(v: Vector3) -> float:
	var p := Vector2(v.x, v.y)
	if _walls_at(p) != "":
		return 0.0
	var face := 66.0                 # (the bank's face there: the water's edge lies in proportion to it, some 30 m inside the line of a 66 m one)
	for c in cuts:
		if float(c["face"]) > 40.0 and (c["box"] as Rect2).has_point(p):
			face = float(c["face"])
	return v.z / 2.0 + 30.0 * face / 66.0


## The name of the cut whose walls stand at a place, "" on a natural stretch.
func _walls_at(p: Vector2) -> String:
	for c in cuts:
		if float(c["face"]) < 5.0 and (c["box"] as Rect2).grow(14.0).has_point(p):
			return c["name"]
	return ""


## How far inside the arm's cuts a place is (the deepest of them; negative outside all).
func _in_cut(p: Vector2) -> float:
	var most := -INF
	for c in cuts:
		if not (c["box"] as Rect2).grow(400.0).has_point(p):
			continue
		var line: PackedVector2Array = c["line"]
		var best := INF
		for i in line.size():
			best = minf(best, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, line[i], line[(i + 1) % line.size()])))
		var votes := 0                 # (Geometry2D.is_point_in_polygon is wrong at the odd place: tools/oxgate_water.gd _depth)
		for jit in [Vector2.ZERO, Vector2(0.37, 0.11), Vector2(-0.21, 0.29)]:
			votes += 1 if Geometry2D.is_point_in_polygon(p + jit, line) else 0
		most = maxf(most, sqrt(best) if votes >= 2 else -sqrt(best))
	return most


func _h(x: float, z: float) -> float:
	return float(main.ground(Vector3(x, 0.0, z)).y)


func _hp(p: Vector2) -> float:
	return _h(p.x, p.y)


func _water(p: Vector2) -> float:
	return float(city.water_at(p.x, p.y))


# ---- A1: no reef -------------------------------------------------------------------------------------------------------
func _reef() -> void:
	var least := INF
	var least_at := Vector2.ZERO
	var n := 0
	var path: Array = []
	for i in LAKE_AT.size() - 1:
		var steps := roundi((LAKE_AT[i] as Vector2).distance_to(LAKE_AT[i + 1]) / 5.0)
		for k in steps:
			path.append((LAKE_AT[i] as Vector2).lerp(LAKE_AT[i + 1], float(k) / steps))
	for p: Vector2 in path:
		n += 1
		if _water(p) - _hp(p) < least:
			least = _water(p) - _hp(p)
			least_at = p
	for q in mid:
		if q[3] > length - 15.0 and not _opens():
			break
		for d in [-10.0, -5.0, 0.0, 5.0, 10.0]:
			var p: Vector2 = q[0] + q[2] * d
			n += 1
			if _water(p) - _hp(p) < least:
				least = _water(p) - _hp(p)
				least_at = p
	if _opens():          # (the arm runs into the big river: its last water must go on, as deep, to that river's middle)
		var from: Vector2 = mid[-1][0]
		var to: Vector2 = _river(0)[0]
		for d in ceili(from.distance_to(to)) + 1:
			var p: Vector2 = from.move_toward(to, d)
			n += 1
			if _water(p) - _hp(p) < least:
				least = _water(p) - _hp(p)
				least_at = p
		_say(least >= 2.0, "A1 from the lake up the arm and on into the big river's middle at (%.0f, %.0f), %.0f m past the arm's last place, %d places on the middle and 10 m either side: the shallowest water %.2f m, at (%.0f, %.0f)" % [
			to.x, to.y, from.distance_to(to), n, least, least_at.x, least_at.y])
		return
	var last: Array = mid[-1]
	var on: Vector2 = Vector2(last[2].y, -last[2].x)
	var ends := -1
	for d in 101:
		if _hp(last[0] + on * d) >= _water(last[0]):
			ends = d
			break
	var past: float = _hp(last[0] + on * 100.0)
	_say(least >= 2.0 and ends >= 0 and ends <= 45 and past > 3.0,
		"A1 from the lake up the arm, %d places on the middle and 10 m either side: the shallowest water %.2f m, at (%.0f, %.0f); at the far end the water stops %d m past the last place, and the land 100 m past it is %.1f m up" % [n, least, least_at.x, least_at.y, ends, past])


## Is this place of a road within 8 m of a bridge's last corner, and the ground there where the road is, to 0.2 m? (There the road lies on
## the land again and brings the ground up to itself, a few metres to each side: dug lower, the land comes out the same.)
func _filled(p: Vector2) -> bool:
	for b: Dictionary in bridges:
		for end: Vector3 in [b["deck"][0], b["deck"][-1]]:
			if p.distance_to(Vector2(end.x, end.z)) <= 8.0 and absf(_hp(p) - end.y) <= 0.2:
				return true
	return false


# ---- A2: nothing wet that was dry ----------------------------------------------------------------------------------------
func _dry() -> void:
	var cs: float = city.cell_size
	var wet: Array = []
	var squares := 0
	var nearest := INF
	for c in city.map.get("cells", []):
		if not "oxgate" in str(c.get("block", "")) or NAME in str(c.get("block", "")):
			continue
		squares += 1
		var at := Vector2(float(c["at"][0]) * cs, float(c["at"][1]) * cs)
		for q in range(0, mid.size(), 10):
			nearest = minf(nearest, at.distance_to(mid[q][0]))
		if _near_mid(at) > 400.0:
			continue
		for v in 5:
			for u in 5:
				var p := at + Vector2((u - 2) * 0.25, (v - 2) * 0.25) * cs
				if _in_cut(p) > 0.0 or _hp(p) < _water(p):
					wet.append("a square at (%.0f, %.0f), %.2f m" % [p.x, p.y, _hp(p)])
	var ways := 0
	var way_near := INF
	var way_name := ""
	for w in city.map.get("ways", []) + city.map.get("lines", []):
		var r: Array = w.get("run", [])
		for n in r.size() - 1:
			var a := Vector2(float(r[n][0]), float(r[n][1]))
			var b := Vector2(float(r[n + 1][0]), float(r[n + 1][1]))
			if minf(_near_mid(a), _near_mid(b)) > 500.0:
				continue
			var steps := maxi(1, int(a.distance_to(b) / 5.0))
			if r[n].size() > 2 and r[n + 1].size() > 2 and minf(float(r[n][2]), float(r[n + 1][2])) >= BRIDGE_CLEAR:
				continue                     # (a bridge's deck passes over the cut: A10 has it)
			for k in steps + 1:
				var p := a.lerp(b, float(k) / steps)
				ways += 1
				var d := _near_mid(p)
				if d < way_near:
					way_near = d
					way_name = str(w.get("name", "?"))
				if _in_cut(p) > 0.0 and _filled(p):
					continue                     # (the cut's lip by a bridge's end, filled up to the road)
				if _in_cut(p) > 0.0 or (d < 250.0 and _hp(p) < _water(p)):
					wet.append("%s at (%.0f, %.0f), %.2f m" % [w.get("name", "?"), p.x, p.y, _hp(p)])
	_say(wet.is_empty() and squares >= 185,
		"A2 %d Oxgate squares, the nearest %.0f m from the arm's middle; %d places of roads and railways within 500 m of it%s: %s" % [
			squares, nearest, ways, "" if way_name == "" else " (the nearest, %s, %.0f m)" % [way_name, way_near], "none wet or in the cut" if wet.is_empty() else "wet or cut: " + "; ".join(wet.slice(0, 5))])


func _near_mid(p: Vector2) -> float:
	var best := INF
	for q in range(0, mid.size(), 4):
		best = minf(best, p.distance_squared_to(mid[q][0]))
	return sqrt(best)


# ---- A9: the banks -------------------------------------------------------------------------------------------------------
func _banks() -> void:
	var limit := tan(deg_to_rad(27.5))
	var steep := 0.0
	var over := 0
	var n := 0
	var rays: Array = []             # [a place on the middle, the way over a bank from it, half the water's width]
	for i in range(0, mid.size(), 2):
		if _walls_at(mid[i][0]) == "":
			rays.append([mid[i][0], mid[i][2], mid[i][1]])
			rays.append([mid[i][0], -mid[i][2], mid[i][1]])
	var ahead: Vector2 = (mid[-1][0] - mid[-2][0]).normalized()
	for t in range(6, 180, 6):       # (and round the far end, from one bank past straight ahead to the other)
		rays.append([mid[-1][0], (mid[-1][2] as Vector2).normalized() * cos(deg_to_rad(t)) + ahead * sin(deg_to_rad(t)), mid[-1][1]])
	for ray: Array in rays:
		var q := [ray[0], ray[2]]
		n += 1
		var way: Vector2 = ray[1]
		var worst := 0.0
		var last := NAN
		for d in range(int(q[1] / 2.0) - 16, int(q[1] / 2.0) + 60):
			var p: Vector2 = q[0] + way * d
			if _in_cut(p) < -2.0:
				break
			var h := _hp(p)
			if not is_nan(last):
				worst = maxf(worst, absf(h - last))
			last = h
		if worst > limit:
			over += 1
		if worst > steep:
			steep = worst
			steepest_at = q[0]
			steepest_way = way
	# and every 2 m square of the banks, on the ground as it is built, both ways its two triangles can lie
	var near := {}
	for i in mid.size():
		if _walls_at(mid[i][0]) != "":
			continue
		var reach := float(mid[i][1]) / 2.0 + 45.0
		var c := Vector2i(((mid[i][0] as Vector2) / 2.0).floor())
		var r := int(reach / 2.0) + 1
		for dx in range(-r, r + 1):
			for dz in range(-r, r + 1):
				if Vector2(dx, dz).length() * 2.0 <= reach:
					near[c + Vector2i(dx, dz)] = true
		if i % 20 == 0:
			await get_tree().physics_frame
	var face := 0.0
	var face_at := Vector2.ZERO
	var steeper: Array = []
	var asked := 0
	for k: Vector2i in near:
		asked += 1
		if asked % 5000 == 0:
			await get_tree().physics_frame
		var a := Vector2(k) * 2.0
		var h0 := _hp(a)
		var h1 := _hp(a + Vector2(2, 0))
		var h2 := _hp(a + Vector2(2, 2))
		var h3 := _hp(a + Vector2(0, 2))
		var g := maxf(maxf(Vector2(h1 - h0, h2 - h1).length(), Vector2(h2 - h3, h3 - h0).length()), maxf(Vector2(h1 - h0, h3 - h0).length(), Vector2(h2 - h1, h2 - h3).length())) / 2.0
		if g <= face and g <= limit:
			continue
		if _in_cut(a + Vector2.ONE) < 0.0 or _walls_at(a) != "":       # (the land outside, and the walls' own stretch)
			continue
		if g > limit:
			steeper.append(a)
		if g > face:
			face = g
			face_at = a
	_say(steeper.is_empty() and asked > 20000 and face > 0.05, "A9b every one of %d squares of 2 m within 45 m of the water between natural banks: the steepest in the cut %.1f degrees at (%.0f, %.0f), %d steeper than 27.5%s" % [
		asked, rad_to_deg(atan(face)), face_at.x, face_at.y, steeper.size(), "" if steeper.is_empty() else ": %s" % str(steeper.slice(0, 5))])
	_say(over == 0 and steep > 0.05, "A9 the banks in the game: %d places, both banks every 10 m and round the far end, across the face metre by metre: the steepest falls %.2f m in a metre (%.1f degrees) beside (%.0f, %.0f), %d steeper than 27.5 degrees" % [
		n, steep, rad_to_deg(atan(steep)), steepest_at.x, steepest_at.y, over])


# ---- A4: the far view and the corner map ----------------------------------------------------------------------------------
func _far_and_map() -> void:
	var cs: float = city.cell_size
	var mv = main.map_view
	var painted: bool = mv != null and mv.image != null
	var sea := Color(str(mv.style["sea"])) if painted else Color.BLACK
	var px_m: float = 1.0 / mv.per_metre if painted else 0.0
	var squares := {}
	for q in mid:
		for off in [Vector2.ZERO, Vector2(70, 0), Vector2(-70, 0), Vector2(0, 70), Vector2(0, -70)]:
			squares[Vector2i(((q[0] + off) / cs).round())] = true
	var looked := 0
	var wet_n := 0
	var edge_n := 0
	var deck_n := 0
	var far_dry := 0
	var far_shut := 0
	var far_shut_at := Vector2.ZERO
	var far_wet := 0
	var far_wet_at := Vector2.ZERO
	var map_dry := 0
	var map_dry_at := Vector2.ZERO
	var map_wet := 0
	var map_wet_at := Vector2.ZERO
	var cache := {}
	var shift := 40.0 if "--oxarm-break=far" in OS.get_cmdline_user_args() else 0.0
	for k: Vector2i in squares:
		var water: float = city.water_of(k)
		for v in 10:
			for u in 10:
				var fu := (u + 0.5) / 10.0
				var fv := (v + 0.5) / 10.0
				var p := Vector2((k.x - 0.5 + fu) * cs, (k.y - 0.5 + fv) * cs)
				if _in_cut(p) < -20.0:
					continue
				looked += 1
				var wet := _hp(p) < water
				wet_n += int(wet)
				var far: bool = _far_top(p + Vector2(shift, 0.0), cache) <= water      # (the far country as it is drawn: 20 m triangles in a listed square, the walls' own, 10 m ones where an earthwork's water lies, and a square's corners elsewhere)
				if wet and not far:
					far_dry += 1
					if _open_water(p, water):
						far_shut += 1
						far_shut_at = p
				if far and not wet and not _wet_within(p, water, FAR_EDGE):
					far_wet += 1
					far_wet_at = p
				if not painted:
					continue
				if _under_deck(p, 4.0 + px_m):      # (the map shows the bridge's road there, not the water under it)
					deck_n += 1
					continue
				var col: Color = mv.colour_at(p.x, p.y)
				var blue := absf(col.r - sea.r) + absf(col.g - sea.g) + absf(col.b - sea.b) < 0.03
				if blue == wet:
					continue
				var edge := false          # (the ground's own waterline within one painted pixel is the painting's edge, not a fault)
				for q in 16:
					var dir := Vector2.from_angle(q * TAU / 16.0) * px_m
					for part in [0.25, 0.5, 0.75, 1.0]:
						if (_hp(p + dir * part) < water) != wet:
							edge = true
				if edge:
					edge_n += 1
				elif wet:
					map_dry += 1
					map_dry_at = p
				else:
					map_wet += 1
					map_wet_at = p
	_say(far_wet == 0 and far_shut == 0 and wet_n > 100, "A4 the far view: %d places in and beside the cut, %d of them wet; the far country as it is drawn has water at %d dry ones more than 6 m from it%s; it is dry at %d places in open water%s, and at %d of the wet ones in all, the rest within 10 m of a bank" % [
		looked, wet_n, far_wet, "" if far_wet == 0 else " (the last at (%.0f, %.0f))" % [far_wet_at.x, far_wet_at.y], far_shut, "" if far_shut == 0 else " (the last at (%.0f, %.0f))" % [far_shut_at.x, far_shut_at.y], far_dry])
	_say(painted and map_dry == 0 and map_wet == 0 and wet_n > 100, "A4m the corner map (%s, %.2f m to a pixel): of the same places it paints %d wet ones as land%s and %d dry ones as water%s; %d left out as the painting's own edge, %d as a bridge's road" % [
		"painted" if painted else "NOT PAINTED", px_m, map_dry, "" if map_dry == 0 else " (the last at (%.0f, %.0f))" % [map_dry_at.x, map_dry_at.y], map_wet, "" if map_wet == 0 else " (the last at (%.0f, %.0f))" % [map_wet_at.x, map_wet_at.y], edge_n, deck_n])


## The far country's top at a place, as it is drawn: a square an earthwork's water lies in is drawn from the real ground on its
## own lattice (core/city.gd, _far_cut), every other one as core/far_view.gd's far_land has it.
func _far_top(p: Vector2, cache: Dictionary) -> float:
	var step: float = city.FAR_CUT_STEP
	var at := Vector2i((p / city.cell_size).round())
	if not city.far_cut.has(at):
		return FarView.far_land(city, p.x, p.y, cache)
	var lo := (Vector2(at) - Vector2(0.5, 0.5)) * float(city.cell_size)
	var q := (p - lo) / step
	var c := lo + q.floor() * step
	var f := q - q.floor()
	var a := _hp(c)
	var d := _hp(c + Vector2(step, step))
	if f.x >= f.y:
		var b := _hp(c + Vector2(step, 0.0))
		return a + (b - a) * f.x + (d - b) * f.y
	var e := _hp(c + Vector2(0.0, step))
	return a + (d - e) * f.x + (e - a) * f.y


## Is a place in open water: the ground there and at the eight places 10 m round it 0.5 m under the water or more (as tools/far_water.gd has it)?
func _open_water(p: Vector2, water: float) -> bool:
	for dz in [-10.0, 0.0, 10.0]:
		for dx in [-10.0, 0.0, 10.0]:
			if _hp(p + Vector2(dx, dz)) >= water - 0.5:
				return false
	return true


## Is a place within so many metres of the middle of a bridge's deck?
func _under_deck(p: Vector2, metres: float) -> bool:
	for b: Dictionary in bridges:
		for n in b["deck"].size() - 1:
			var a: Vector3 = b["deck"][n]
			var c: Vector3 = b["deck"][n + 1]
			if Geometry2D.get_closest_point_to_segment(p, Vector2(a.x, a.z), Vector2(c.x, c.z)).distance_to(p) <= metres:
				return true
	return false


## Is there water within so many metres of a place? (The far country's triangles are 20 m: its waterline may lie a little off the near one's.)
func _wet_within(p: Vector2, water: float, metres: float) -> bool:
	for q in 16:
		for part in [0.5, 1.0]:
			if _hp(p + Vector2.from_angle(q * TAU / 16.0) * metres * part) < water:
				return true
	return false


# ---- A5: the boat -------------------------------------------------------------------------------------------------------
func _boat() -> void:
	var v: Node3D = await _aboard("A5", LAKE_AT[0], ((LAKE_AT[1] as Vector2) - (LAKE_AT[0] as Vector2)).normalized())
	if v == null:
		return
	var legs: Array = LAKE_AT.slice(1)
	for q in range(0, mid.size(), 8):
		if mid[q][3] > length - STOP_SHORT:
			break
		legs.append(mid[q][0])
	var back := legs.duplicate()
	back.reverse()
	back.append(LAKE_AT[0])
	var up: Dictionary = await _drive(v, legs, "up", mid[-1][0])
	var down: Dictionary = await _drive(v, back, "back", Vector2.INF)
	me.auto_drive = Vector3.ZERO
	_say(up["reached"] and down["reached"] and up["aground"] == 0 and down["aground"] == 0 and up["near"] <= STOP_SHORT + 1.0 and v.global_basis.y.y > 0.8,
		"A5 a motorboat from the lake up the arm, %.0f m, as near its far end as %.0f m (%.0f wanted): %s in %.0f s, aground in %d steps, the least under its keel %.2f m at (%.0f, %.0f); and back to the lake: %s in %.0f s, aground in %d steps, the least %.2f m at (%.0f, %.0f); health %.0f" % [
			length, up["near"], STOP_SHORT, "there" if up["reached"] else "SHORT (at (%.0f, %.0f))" % [up["at"].x, up["at"].y], up["time"], up["aground"], up["least"], up["least_at"].x, up["least_at"].y,
			"there" if down["reached"] else "SHORT (at (%.0f, %.0f))" % [down["at"].x, down["at"].y], down["time"], down["aground"], down["least"], down["least_at"].x, down["least_at"].y, v.health])
	me._use()
	await _wait(1.0)
	v.queue_free()


## A motorboat at a place on the water, facing a way, with the host at its wheel; null when that fails (said under `name`).
func _aboard(what: String, at: Vector2, out: Vector2) -> Node3D:
	await _put(Vector3(at.x - 6.0, 1.0, at.y), Vector3(out.x, 0, out.y))
	await _wait(0.3)                 # (the player's own body has left the place for the physics too: a boat put into somebody is thrown 180 m up)
	var v: Node3D = main.spawn_entity({"id": BOAT, "xform": Transform3D(Basis.looking_at(-Vector3(out.x, 0, out.y), Vector3.UP), Vector3(at.x, _water(at) + 0.3, at.y)), "transient": true})
	await _wait(2.0)
	if v == null:
		_say(false, what + " a motorboat is put at (%.0f, %.0f)" % [at.x, at.y])
		return null
	var tries: Array = []
	for side in [-2.6, 2.6, -3.5, 3.5]:
		me.velocity = Vector3.ZERO
		me.global_position = v.to_global(Vector3(side, 0.5, 0.0))
		await _wait(0.5)
		var pick: Array = me.use_pick()
		me._use()
		await _wait(0.8)
		if me.vehicle == v:
			break
		tries.append("%.1f m to its side: offered %s, now %.1f m from it, %.1f m over the water" % [side, str(pick[0]) if pick[0] != "" else "nothing", me.global_position.distance_to(v.global_position), me.global_position.y - _water(Vector2(me.global_position.x, me.global_position.z))])
	if me.vehicle != v:
		_say(false, what + " the host gets in the boat at (%.0f, %.0f), %.1f m over the water, health %.0f: %s" % [v.global_position.x, v.global_position.z, v.global_position.y - _water(at), v.health, "; ".join(tries)])
		return null
	return v


# ---- A12: where the arm opens into the big river --------------------------------------------------------------------------
## Where the far end is the big river's own water: a boat goes from the arm out into it, 400 m up it to the west, back past the
## split 400 m down it, and into the arm again. (The river's middle is the ring's; nothing is asked where the arm ends in a bank.)
func _opens() -> bool:
	return not _river(0).is_empty() and _hp(_river(0)[0]) < -2.0 and (_river(0)[0] as Vector2).distance_to(mid[-1][0]) < 120.0


## 400 m of the big river's middle from the split: up it (0) or down it (1).
func _river(way: int) -> Array:
	var ring: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(RING))
	for part: Dictionary in ring["stretches"]:
		if part["name"] == RIVER[way]:
			var pts: Array = part["points"].map(func(q): return Vector2(q[0], q[1]))
			if way == 0:
				pts.reverse()
			return pts.filter(func(q): return (q as Vector2).distance_to(pts[0]) <= 400.0)
	return []


func _out_and_in() -> void:
	var from := mid.size() - 1
	while from > 0 and mid[from][3] > length - 220.0:
		from -= 1
	var v: Node3D = await _aboard("A12", mid[from][0], ((mid[from + 1][0] as Vector2) - (mid[from][0] as Vector2)).normalized())
	if v == null:
		return
	var arm: Array = []
	for q in range(from + 6, mid.size(), 6):
		arm.append(mid[q][0])
	var west := _river(0)
	var south := _river(1)
	var home := arm.duplicate()
	home.reverse()
	home.append(mid[from][0])
	var said_it: Array = []
	var good := true
	for leg: Array in [["out of the arm and up the river to the west", arm + west], ["back past the split and down the river", _turned(west) + south], ["back to the split and into the arm", _turned(south) + home]]:
		var d: Dictionary = await _drive(v, leg[1], "split", Vector2.INF)
		good = good and d["reached"] and d["aground"] == 0
		said_it.append("%s: %s in %.0f s, aground in %d steps, the least under its keel %.2f m at (%.0f, %.0f)" % [leg[0], "there" if d["reached"] else "SHORT (at (%.0f, %.0f))" % [d["at"].x, d["at"].y], d["time"], d["aground"], d["least"], d["least_at"].x, d["least_at"].y])
	me.auto_drive = Vector3.ZERO
	_say(good and west.size() > 4 and south.size() > 4 and v.global_basis.y.y > 0.8, "A12 where the arm opens into the big river, a motorboat goes %s; health %.0f" % ["; ".join(said_it), v.health])
	me._use()
	await _wait(1.0)
	v.queue_free()


func _turned(places: Array) -> Array:
	var out := places.duplicate()
	out.reverse()
	return out


## Drives v through the places in turn, slowing for a bend and for the end; with `end`, on until it is STOP_SHORT from it.
func _drive(v: Node3D, places: Array, what: String, end: Vector2) -> Dictionary:
	var t := 0.0
	var aground := 0
	var least := INF
	var least_at := Vector2.ZERO
	var next := 0
	var near := INF
	var still := 0.0
	var last_log := 0.0
	var last_pos := Vector2(v.global_position.x, v.global_position.z)
	var most := 60.0 + length / 4.0
	while t < most:
		var pos := Vector2(v.global_position.x, v.global_position.z)
		if end != Vector2.INF:
			near = minf(near, pos.distance_to(end))
			if near <= STOP_SHORT:
				next = places.size()
				me.auto_drive = Vector3(-1.0, 0.0, 0.0)
				await _wait(2.0)
				break
		if next < places.size() and pos.distance_to(places[next]) < 18.0:
			next += 1
			continue
		if next >= places.size() and end == Vector2.INF:
			break
		var target: Vector2 = places[next] if next < places.size() else end
		var fwd := Vector2(v.global_basis.z.x, v.global_basis.z.z).normalized()
		var side := Vector2(v.global_basis.x.x, v.global_basis.x.z).normalized()
		var want := (target - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		var speed: float = v.linear_velocity.length()
		var top := 11.0 if absf(err) < 0.35 else 5.0
		if end != Vector2.INF and pos.distance_to(end) < STOP_SHORT + 60.0:
			top = 3.0
		me.auto_drive = Vector3(0.7 if speed < top else 0.0, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var under := INF
		for p_local: Vector3 in v.boat["hull"]:
			var p: Vector3 = v.global_transform * p_local
			under = minf(under, p.y - _h(p.x, p.z))
		if under < least:
			least = under
			least_at = pos
		if float(v.afloat_stats.get("aground", 0.0)) > 0.0:
			aground += 1
			if aground == 1:
				print("OXARM A5 %s AGROUND at (%.0f, %.0f) after %.1f s: %.2f m under the keel" % [what, pos.x, pos.y, t, under])
		if t - last_log >= 10.0:
			last_log = t
			print("OXARM A5 %s t %.0f (%.0f, %.0f) %.1f m/s, %.2f m under the keel" % [what, t, pos.x, pos.y, speed, under])
			still = still + 10.0 if pos.distance_to(last_pos) < 4.0 else 0.0
			last_pos = pos
			if still >= 20.0:
				break
	return {"reached": next >= places.size(), "time": t, "aground": aground, "least": least, "least_at": least_at, "near": near, "at": Vector2(v.global_position.x, v.global_position.z)}


# ---- A6: swimmers out ----------------------------------------------------------------------------------------------------
func _swimmers() -> void:
	var tried := 0
	var good := 0
	var bad: Array = []
	var split := "--oxarm-only=split" in OS.get_cmdline_user_args()
	var at := length - 250.0 if split else 40.0
	for q in mid:
		if _walls_at(q[0]) != "":
			at = maxf(at, q[3] + 30.0)       # (the count goes on past the walls, not through them: else it catches up in a heap at their end)
			continue
		if q[3] < at or q[3] > length - 10.0:
			continue
		at += 40.0 if split else SWIM_EVERY if length > 400.0 else 35.0
		for side: float in [-1.0, 1.0]:
			tried += 1
			var note := await _swim_out(q[0], q[2] * side)
			if note == "":
				good += 1
			else:
				bad.append(note)
	var last: Array = mid[maxi(0, mid.size() - 8)]        # (35 m short of the far end: both banks there, and straight on over the round end)
	for way: Vector2 in [last[2], -last[2], (mid[-1][0] - mid[-2][0]).normalized()]:
		tried += 1
		var note := await _swim_out(last[0], way)
		if note == "":
			good += 1
		else:
			bad.append(note)
	_say(tried >= 5 and good == tried, "A6 swimmers out at %d of %d tries, both banks at each place and straight on over the far end%s" % [good, tried, "" if bad.is_empty() else ": " + "; ".join(bad)])


## How far the water goes from a place that way, to 600 m.
func _wet_along(from: Vector2, way: Vector2, water: float) -> float:
	var far := 0.0
	while far < 600.0 and _hp(from + way * far) < water:
		far += 2.0
	return far


## Someone put in the middle of the water swims to one side with no key but forward; "" when they stand on dry ground over it.
func _swim_out(from: Vector2, way: Vector2) -> String:
	var float_at := float((Movement.conf()["swim"] as Dictionary)["float"])
	var water := _water(from)
	var note := ""
	if _wet_along(from, way, water) > ARM_WATER:        # (by the split that way is out into the big river: a player makes for the nearest bank, and so does this one)
		var near := INF
		for a in 72:
			var d := Vector2.from_angle(TAU * a / 72.0)
			var far := _wet_along(from, d, water)
			if far < near:
				near = far
				way = d
		note = ", sent to the nearest bank, %.0f m off, and not out into the open river" % near
	await _put(Vector3(from.x, water - float_at, from.y), Vector3(way.x, 0, way.y))
	await _wait(1.0)
	var swam: bool = me.stance == "swim"
	Input.action_press("move_fwd")
	var t := 0.0
	var here := from
	var out := false
	while t < 90.0 and not out:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		here = Vector2(me.global_position.x, me.global_position.z)
		out = me.stance == "" and me.is_on_floor() and me.global_position.y > water + 1.0
	Input.action_release("move_fwd")
	print("OXARM A6 from (%.0f, %.0f): %s, %s after %.0f s at (%.0f, %.0f), %.1f m over the water%s" % [from.x, from.y, "swam" if swam else "NOT swimming ('%s')" % me.stance, "out" if out else "STILL IN ('%s')" % me.stance, t, here.x, here.y, me.global_position.y - water, note])
	return "" if swam and out else "from (%.0f, %.0f) %s at (%.0f, %.0f)" % [from.x, from.y, "never swam" if not swam else "still in", here.x, here.y]


# ---- A3: between the walls -----------------------------------------------------------------------------------------------
func _between_walls() -> void:
	if walls.is_empty():
		return
	var deep_least := INF
	for at: Vector2 in walls:
		for dz in range(-45, 50, 10):
			for d in [-WALLS_HALF + 0.3, -10.0, 0.0, 10.0, WALLS_HALF - 0.3]:
				deep_least = minf(deep_least, _water(at) - _h(WALLS_X + d, at.y + dz))
	var held := 0
	var up := 0
	var tried := 0
	var bad: Array = []
	for at: Vector2 in [walls[0], walls[walls.size() / 2], walls[-1]]:
		for side: float in [-1.0, 1.0]:
			tried += 1
			var z := at.y - float(STAIR_AT[side])          # (the square's other half: bare wall)
			await _swim_at(Vector2(WALLS_X, z), Vector2(side, 0.0))
			await _along([Vector2(WALLS_X + side * 40.0, z)], 25.0)
			var reach := absf(me.global_position.x - WALLS_X)
			if reach > WALLS_HALF - 3.0 and reach < WALLS_HALF and me.global_position.y < 1.0:
				held += 1
			else:
				bad.append("the wall at (%.0f, %.0f): got to %.1f m from the middle, %.1f m up" % [WALLS_X + side * WALLS_HALF, z, reach, me.global_position.y])
			var c := at.y + float(STAIR_AT[side])
			var x := WALLS_X + side * (WALLS_HALF - 1.0)
			await _swim_at(Vector2(WALLS_X, c - side * 9.0), Vector2(side, 0.0))
			if "--oxarm-break=nostair" in OS.get_cmdline_user_args():
				for n in get_tree().root.find_children("*_stair", "CollisionShape3D", true, false) + get_tree().root.find_children("*_landing", "CollisionShape3D", true, false):
					(n as CollisionShape3D).disabled = true
			var got := await _along([Vector2(x, c - side * 7.0), Vector2(x, c + side * 4.8), Vector2(WALLS_X + side * 24.0, c + side * 4.8), Vector2(WALLS_X + side * 46.0, c + side * 4.8)], 90.0)
			print("OXARM A3 the stair at (%.0f, %.0f): %s at (%.1f, %.1f), %.1f m up, '%s'" % [x, c, "up it and over the slope" if got else "SHORT", me.global_position.x, me.global_position.z, me.global_position.y, me.stance])
			if got and me.global_position.y > 6.0:
				up += 1
			else:
				bad.append("the stair at (%.0f, %.0f): stopped at (%.0f, %.0f), %.1f m up" % [x, c, me.global_position.x, me.global_position.z, me.global_position.y])
	_say(deep_least >= 3.9 and held == tried and up == tried, "A3 between the walls: %.2f m of water or more from wall to wall in %d squares; a swimmer straight at the wall is held at %d of %d places, and gets out by the stair and up the slope behind at %d of %d%s" % [
		deep_least, walls.size(), held, tried, up, tried, "" if bad.is_empty() else ": " + "; ".join(bad)])


## A3e: the walls' four ends. The ground there as it is solid, by a ray: no shallower than between the walls; and a person goes
## from the grass onto the falling walk and off it again, no step in the way and nothing to fall through.
func _wall_ends() -> void:
	if walls.is_empty():
		return
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var least := INF
	var least_at := Vector2.ZERO
	var past := INF                 # the water just outside the walls' ends, over the middle 20 m
	var past_at := Vector2.ZERO
	var off_told := 0.0             # the most the solid ground is from TOLD, and where
	var told_at := Vector2.ZERO
	var told := 0
	var good := 0
	var tried := 0
	var bad: Array = []
	for n in 2:
		var into := 1.0 if n == 0 else -1.0
		var end: float = WALLS_Z[n]
		await _put(Vector3(WALLS_X - 30.0, _h(WALLS_X - 30.0, end + into * 10.0) + 0.3, end + into * 10.0), Vector3(1, 0, 0))
		await _wait(2.0)
		for off in [0.1, 0.5, 1.0, 1.5, 3.0]:
			for d in range(-19, 20, 2):
				var p := Vector2(WALLS_X + d, end + into * off)
				var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, 0.0, p.y), Vector3(p.x, -12.0, p.y), 1, [me.get_rid()]))
				var deep: float = _water(p) - float(hit["position"].y) if not hit.is_empty() else -99.0
				if deep < least:
					least = deep
					least_at = p
		for out_by in range(0, 13):
			for d in [-10.0, -5.0, 0.0, 5.0, 10.0]:
				var p := Vector2(WALLS_X + d, end - into * out_by)
				var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, 6.0, p.y), Vector3(p.x, -12.0, p.y), 1, [me.get_rid()]))
				var deep: float = _water(p) - float(hit["position"].y) if not hit.is_empty() else -99.0
				if deep < past:
					past = deep
					past_at = p
		for t: Array in TOLD:
			if absf(float(t[1]) - end) > 30.0:
				continue
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(t[0], 12.0, t[1]), Vector3(t[0], -12.0, t[1]), 1, [me.get_rid()]))
			var by: float = absf(float(hit["position"].y) - float(t[2]) - (0.2 if "--oxarm-break=sums" in OS.get_cmdline_user_args() else 0.0)) if not hit.is_empty() else 99.0
			told += 1
			if by > off_told:
				off_told = by
				told_at = Vector2(t[0], t[1])
		for side: float in [-1.0, 1.0]:
			# (along the bank from 7 m outside, onto the walk and 6 m along it, and out again)
			var out := Vector2(WALLS_X + side * 25.5, end - into * 7.0)
			var turn := Vector2(WALLS_X + side * 24.5, end + into * 1.5)
			await _put(Vector3(out.x, _h(out.x, out.y) + 0.3, out.y), Vector3(0, 0, into))
			await _wait(0.8)
			var there := await _along([turn, Vector2(WALLS_X + side * 21.5, end + into * 6.0)], 14.0)
			var at_y := me.global_position.y
			var back := await _along([turn, out], 14.0)
			tried += 1
			if there and absf(at_y - (WALK["low"] + (WALK["top"] - WALK["low"]) * 6.0 / WALK["end"])) < 0.25 and back:
				good += 1
			else:
				bad.append("along the bank at (%.1f, %.0f): %s, %.2f m up, and %s" % [out.x, out.y, "on" if there else "NOT on", at_y, "out again" if back else "NOT out again"])
			for in_by: float in [1.0, 2.0, 8.0, 16.0, 22.0]:
				tried += 1
				var z := end + into * in_by
				var want: float = WALK["low"] + (WALK["top"] - WALK["low"]) * in_by / WALK["end"]
				var grass := Vector2(WALLS_X + side * 30.0, z)
				var walk := Vector2(WALLS_X + side * 21.5, z)
				await _put(Vector3(grass.x, _h(grass.x, grass.y) + 0.3, grass.y), Vector3(-side, 0, 0))
				await _wait(0.8)
				var on := await _along([walk], 12.0)
				var up := me.global_position.y
				var off_it := await _along([grass], 12.0)
				if on and absf(up - want) < 0.25 and off_it:
					good += 1
				else:
					bad.append("at (%.1f, %.0f): %s, %.2f m up where the walk is %.2f, and %s" % [walk.x, z, "on" if on else "NOT on", up, want, "off again" if off_it else "NOT off again"])
	_say(least >= 3.9 and good == 24 and tried == 24 and past >= 1.5 and told == TOLD.size() and off_told <= 0.03, "A3e the walls' four ends: %.2f m of water at the least over the solid ground, at (%.0f, %.1f); a person goes from the grass, and along the bank from outside, onto the walk and off again at %d of %d places; %.2f m of water at the least to 12 m past the ends, at (%.0f, %.1f); the solid ground is at most %.3f m from the map tool's own sums at %d places, at (%.1f, %.1f)%s" % [
		least, least_at.x, least_at.y, good, tried, past, past_at.x, past_at.y, off_told, told, told_at.x, told_at.y, "" if bad.is_empty() else ": " + "; ".join(bad)])


## The player put afloat at a place, facing a way.
func _swim_at(at: Vector2, way: Vector2) -> void:
	await _put(Vector3(at.x, _water(at) - float((Movement.conf()["swim"] as Dictionary)["float"]), at.y), Vector3(way.x, 0, way.y))
	await _wait(1.0)


## Goes through the places in turn, forward held and turned toward each; true when it got to the last in time.
func _along(places: Array, seconds: float) -> bool:
	var t := 0.0
	var next := 0
	Input.action_press("move_fwd")
	while t < seconds and next < places.size():
		var to: Vector2 = places[next] - Vector2(me.global_position.x, me.global_position.z)
		if to.length() < 0.7:
			next += 1
			continue
		me.rotation.y = atan2(-to.x, -to.y)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	Input.action_release("move_fwd")
	return next >= places.size()


# ---- A7: up the steepest bank --------------------------------------------------------------------------------------------
func _walk_up() -> void:
	var foot := steepest_at
	for d in 80:
		if _hp(steepest_at + steepest_way * d) > _water(steepest_at) - 0.6:
			foot = steepest_at + steepest_way * d
			break
	var top := foot
	for d in 90:
		top = foot + steepest_way * d
		if _in_cut(top) < 0.0:
			break
	var face := steepest_way.rotated(1.2) if "--oxarm-break=aside" in OS.get_cmdline_user_args() else steepest_way
	await _put(Vector3(foot.x, _hp(foot) + 0.2, foot.y), Vector3(face.x, 0, face.y))
	await _wait(1.0)
	Input.action_press("move_fwd")
	var t := 0.0
	var there := false
	var aside := 0.0                  # (metres to one side of the way straight up the bank)
	while t < 60.0 and not there:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var gone := Vector2(me.global_position.x, me.global_position.z) - foot
		aside = absf(gone.cross(steepest_way))
		there = gone.dot(steepest_way) >= foot.distance_to(top) - 1.0
	Input.action_release("move_fwd")
	await _wait(1.5)
	var over := me.global_position.y - _hp(Vector2(me.global_position.x, me.global_position.z))
	_say(there and aside < 3.0 and absf(me.global_position.y - _hp(top)) < 0.6 and me.is_on_floor() and absf(over) < 0.3, "A7 up the steepest bank from the water at (%.0f, %.0f) to its top %.0f m off, %.1f m up: %s after %.0f s, %.1f m to one side, %.2f m from the ground under the feet" % [foot.x, foot.y, foot.distance_to(top), _hp(top), "at the top" if there else "SHORT", t, aside, over])


# ---- A8: the closed roads --------------------------------------------------------------------------------------------------
## (The bridges.) Each one's deck is solid from bank to bank at the height of its road, and between its piers a boat has room under it.
## A car's drive over it, both ways, is tools/bridges.gd's (--bridges --bridges-only=<way>); the boat of A5 goes under it.
func _bridges() -> void:
	if bridges.is_empty():
		return
	var bad: Array = []
	var notes: Array = []
	for b: Dictionary in bridges:
		var at: Vector3 = b["at"]
		await _put(Vector3(at.x, at.y + 1.0, at.z), Vector3(1, 0, 0))
		await _wait(3.0)
		if "--oxarm-break=low" in OS.get_cmdline_user_args():
			var beam := StaticBody3D.new()
			var shape := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = Vector3(30.0, 0.4, 30.0)
			shape.shape = box
			beam.add_child(shape)
			main.add_child(beam)
			beam.global_position = Vector3(at.x, 4.0, at.z)
			await _wait(0.2)
		var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
		var deck: Array = b["deck"]
		var worst := 0.0
		var places := 0
		for n in deck.size() - 1:
			for k in 5:
				var p: Vector3 = (deck[n] as Vector3).lerp(deck[n + 1], k / 5.0)
				var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 2.5, 0), p - Vector3(0, 6, 0), 1, [me.get_rid()]))
				places += 1
				worst = maxf(worst, absf(float(hit["position"].y) - p.y) if not hit.is_empty() else 99.0)
		var room := INF
		var looks := 0
		for q: Array in mid:
			if (q[0] as Vector2).distance_to(Vector2(at.x, at.z)) > 20.0:
				continue
			for d in [-8.0, -4.0, 0.0, 4.0, 8.0]:
				var f: Vector2 = q[0] + q[2] * d
				var w := _water(f)
				var up: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(f.x, w + 0.3, f.y), Vector3(f.x, w + 40.0, f.y), 1, [me.get_rid()]))
				looks += 1
				if not up.is_empty():
					room = minf(room, float(up["position"].y) - w)
		var note := "%s at (%.0f, %.0f): the deck solid at %d places, %.2f m at most from its road's height; %.1f m of room under it over the middle 16 m of the water (%d looks)" % [b["way"], at.x, at.z, places, worst, room, looks]
		notes.append(note)
		if worst > 0.35 or room < BRIDGE_CLEAR or room == INF or looks < 10:
			bad.append(note)
	_say(bad.is_empty(), "A10 the bridges over the arm, %d: %s" % [bridges.size(), "; ".join(notes)])
	await _bridge_ends()


func _roads() -> void:
	if closed.is_empty():
		return
	var bad: Array = []
	var notes: Array = []
	for e: Array in closed:
		var c: Vector2 = e[0]
		var way: Vector2 = e[1]
		var from := c - way * 60.0
		await _put(Vector3(from.x, _hp(from) + 0.5, from.y), Vector3(way.x, 0, way.y))
		if "--oxarm-break=open" in OS.get_cmdline_user_args():
			for n in get_tree().root.find_children("*", "CollisionShape3D", true, false):
				if n.name in ["Bars", "Rail"] and (n as Node3D).global_position.distance_to(Vector3(c.x, _hp(c), c.y)) < 20.0:
					(n as CollisionShape3D).disabled = true
		var bank := 0.0                   # (from the road's last place on to the bank's top)
		while bank < 150.0 and _in_cut(c + way * bank) <= 0.0:
			bank += 1.0
		# someone on foot, forward held
		var near := c - way * 12.0
		await _put(Vector3(near.x, _hp(near) + 0.2, near.y), Vector3(way.x, 0, way.y))
		await _wait(0.5)
		Input.action_press("move_fwd")
		await _wait(14.0)
		Input.action_release("move_fwd")
		var walked := (Vector2(me.global_position.x, me.global_position.z) - c).dot(way)
		# a car, straight at it
		var car: Node3D = main._server_spawn({"id": CAR, "xform": Transform3D(Basis.looking_at(-Vector3(way.x, 0, way.y), Vector3.UP), Vector3(from.x, _hp(from) + 0.8, from.y))}, 1)
		await _wait(1.5)
		for side in [-1.8, 1.8, -2.4, 2.4]:
			me.velocity = Vector3.ZERO
			me.global_position = car.to_global(Vector3(side, 0.5, 0.0))
			await _wait(0.5)
			me._use()
			await _wait(1.0)
			if me.vehicle == car:
				break
		var got_in: bool = me.vehicle == car
		var drove := -INF
		var t := 0.0
		while got_in and t < 14.0:
			var pos := Vector2(car.global_position.x, car.global_position.z)
			var on: float = (pos - c).dot(way)
			drove = maxf(drove, on)
			var want := (c + way * (on + 25.0) - pos).normalized()
			var err := atan2(want.dot(Vector2(car.global_basis.x.x, car.global_basis.x.z).normalized()), want.dot(Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()))
			me.auto_drive = Vector3(0.7 if car.linear_velocity.length() < 13.0 else 0.0, clampf(err * 2.0, -1.0, 1.0), 0.0)
			await get_tree().physics_frame
			t += 1.0 / 60.0
		me.auto_drive = Vector3.ZERO
		if me.vehicle != null:
			me._use()
			await _wait(1.0)
		car.queue_free()
		var ok := got_in and walked > -2.0 and walked < 2.2 and drove > -6.0 and drove < 5.0 and bank >= 12.0
		var note := "(%.0f, %.0f): on foot to %.1f m, a car to %.1f m of the road's end, the bank's top %.0f m on%s" % [c.x, c.y, walked, drove, bank, "" if got_in else ", NEVER IN THE CAR"]
		notes.append(note)
		if not ok:
			bad.append(note)
	_say(bad.is_empty(), "A8 the closed roads: %d ends of %d stop a car and a person: %s" % [closed.size() - bad.size(), closed.size(), "; ".join(notes)])
	await _traffic()


## Traffic and people let onto the roads beside each closed end in turn: whoever comes to it must turn back there.
func _traffic() -> void:
	var past: Array = []
	var came := 0
	var back := 0
	var seen_n := 0
	var walkers_n := 0
	for e: Array in closed:
		var c: Vector2 = e[0]
		var way: Vector2 = e[1]
		var stand := c - way * 45.0 + Vector2(-way.y, way.x) * 14.0
		await _put(Vector3(stand.x, _hp(stand) + 0.3, stand.y), Vector3(way.x, 0, way.y))
		Rules.set_value("base:traffic", 10)
		Rules.set_value("base:pedestrians", 10)
		var to_it := {}
		var turned := {}
		var seen := {}
		var t := 0.0
		while t < 240.0 and turned.size() < 2:
			await get_tree().physics_frame
			t += 1.0 / 60.0
			for a: Dictionary in Hooks.get_node("base_ambient").cars:
				var v: Node3D = a["node"]
				if not is_instance_valid(v):
					continue
				var p := Vector2(v.global_position.x, v.global_position.z)
				if p.distance_to(c) > 250.0:
					continue
				var id := v.get_instance_id()
				seen[id] = true
				var on := (p - c).dot(way)
				if _in_cut(p) > 0.0 or (on > 4.0 and absf((p - c).dot(Vector2(-way.y, way.x))) < 8.0 and on < 60.0):
					if past.size() < 5:
						past.append("a car at (%.0f, %.0f)" % [p.x, p.y])
				if a["b"] == _corner(c) and on > -30.0:
					to_it[id] = true
				if to_it.has(id) and a["a"] == _corner(c) and on < -30.0:
					turned[id] = true
			if int(t * 60.0) % 30 == 0:
				for w in get_tree().get_nodes_in_group("npcs"):
					var p := Vector2(w.global_position.x, w.global_position.z)
					if p.distance_to(c) < 250.0:
						walkers_n += 1
						if _in_cut(p) > 0.0 and past.size() < 5:
							past.append("a walker at (%.0f, %.0f)" % [p.x, p.y])
		Rules.set_value("base:traffic", 0)
		Rules.set_value("base:pedestrians", 0)
		await _wait(3.0)
		print("OXARM A8t at (%.0f, %.0f): %d cars seen, %d came to the end, %d turned back, in %.0f s" % [c.x, c.y, seen.size(), to_it.size(), turned.size(), t])
		came += to_it.size()
		back += turned.size()
		seen_n += seen.size()
	_say(past.is_empty() and came >= 1 and back >= 1, "A8t traffic at the closed ends: %d cars seen, %d came to an end, %d of them seen driving back; %d sights of people near; past an end or in the water: %s" % [
		seen_n, came, back, walkers_n, "none" if past.is_empty() else "; ".join(past)])


func _corner(p: Vector2) -> Vector2i:
	return Vector2i(roundi(p.x / city.cell_size + 0.5), roundi(p.y / city.cell_size + 0.5))


# ---- the pictures -------------------------------------------------------------------------------------------------------
## Two places, always the same and at 13:00, so that one taken before the arm is dug lies beside one taken after.
func _pictures() -> void:
	if DisplayServer.get_name() == "headless":
		print("OXARM pictures: none (headless)")
		return
	var dir := ProjectSettings.globalize_path("res://.test/arm_pics")
	DirAccess.make_dir_recursive_absolute(dir)
	get_window().size = Vector2i(1920, 1080)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	Net.ui_open = false
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 65.0
	main.add_child(cam)
	var views := [["r07_under_row_3_1", Vector3(-3960.0, 26.0, 4850.0), Vector3(-4110.0, 4.0, 4735.0)],
		["r11_the_split", Vector3(-8800.0, 46.0, 5700.0), Vector3(-8560.0, 0.0, 5510.0)]]
	for v: Array in views:
		var at: Vector3 = v[1]
		await _put(Vector3(at.x, _h(at.x, at.z) + 1.0, at.z), Vector3(0, 0, -1))
		me.visible = false
		cam.look_at_from_position(at, v[2], Vector3.UP)
		cam.current = true
		await _wait(5.0)
		await RenderingServer.frame_post_draw
		var path: String = dir.path_join(str(v[0]) + ".png")
		var err := get_viewport().get_texture().get_image().save_png(path)
		print("OXARM picture %s: %s" % [v[0], "saved" if err == OK else "NOT SAVED (%d)" % err])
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
	print("OXARM %s: %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	var want := 6 if "--oxarm-only=ground" in OS.get_cmdline_user_args() else 9 + 2 * int(not walls.is_empty()) + 2 * int(not closed.is_empty())
	want += int(_opens() and not "--oxarm-only=ground" in OS.get_cmdline_user_args())
	want += 2 * int(not bridges.is_empty() and not "--oxarm-only=ground" in OS.get_cmdline_user_args())
	if "--oxarm-only=bridges" in OS.get_cmdline_user_args() or "--oxarm-only=boat" in OS.get_cmdline_user_args():
		want = 2 if "--oxarm-only=bridges" in OS.get_cmdline_user_args() else 1
	if "--oxarm-only=bank" in OS.get_cmdline_user_args():
		want = 3
	if "--oxarm-only=split" in OS.get_cmdline_user_args():
		want = 2
	if "--oxarm-only=roads" in OS.get_cmdline_user_args():
		want = 2
	if "--oxarm-only=walls" in OS.get_cmdline_user_args():
		want = 2
	print("OXGATE_ARM_GAME: %s" % ("PASS" if failed == 0 and said >= want else "FAIL (%d failed, %d of %d verdicts)" % [failed, said, want]))
	await _wait(0.3)
	get_tree().quit(1 if failed > 0 or said < want else 0)
