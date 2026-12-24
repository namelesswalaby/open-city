extends Node
## Check, written ahead of the water: what Oxgate's big river must hold once W2 and W3 are dug (cards R02 and R03), played. The
## host only, with the real map:
##     -- --host --riverahead --map=base:region --port=24601
##     ... --riverahead-only=closed        C1 alone
##     ... --riverahead-crossing=2         one crossing only (2 is row_4_1 over W2, 1 is col_-6_1 over W3)
##     ... --riverahead-make-closure       C1 on a closure this check stands itself at the plan's bank top of each crossing,
##                                         the road being whole there today: the same solid shapes as Bottom Road's closures at
##                                         the gorge (Windows 724: Type III barricades, 1.22 x 1.52 x 7.64 m, and a crash
##                                         barrier 3 m behind, 0.3 x 0.75 x 16 m), so the check can be tried before the water
##     ... --riverahead-break=nosolid      a made fault: every solid shape within 8 m of each closed end taken away before the
##                                         car is sent at it: C1 must FAIL
##     ... --riverahead-only=reef          R1 alone
##     ... --riverahead-reef-at=x,z        R1 at the river's place nearest x, z instead of the seam (to try it on water dug today)
##     ... --riverahead-only=trip          T1 alone
##     ... --riverahead-trip-to=N          T1 only to the river's place N (23 is W1's end, 46 the split, 73 the west edge)
##     ... --riverahead-break=reef         a made fault: a bar of ground 0.5 m over the water, 40 m wide, across the river at the
##                                         seam (or at --riverahead-reef-at), added to the map before the city is built: R1 must FAIL
## Checks:
##   C1 each closed end of a road the river cuts (R02 and R03, "Done when": a car driven at each closed end of the road is stopped
##      by the barrier, short of the drop). A closed end is the first or last place of the road, or of a way named after it
##      (row_4_1_west and the like), within 250 m of the plan's crossing (docs/cards/data/oxgate_ring.json, "crossings"), on the
##      way's last stretch towards the river. A sedan is put 45 m back from it in the traffic's lane, already at 15 m/s, at full
##      throttle with its wheel straight for 9 s. It must never pass the end by more than 3 m, never drop more than 1.5 m under
##      the end's height, and stay on its wheels. Where the road runs whole over the crossing on a deck, C1 says so and has
##      nothing to try. Where the river is not dug yet and the road is whole on the land, C1 FAILS: there is no closure.
##   R1 no reef at the seam where W3 opens W2's end (card R03: "a reef left at (-8772, 5579)" must FAIL): along the river's middle
##      150 m each way from (-8772.1, 5578.9), every 5 m, the game's ground under the water by 2.5 m, and across the water at the
##      seam every 5 m to 60 m each side, by 0.5 m (tools/oxgate_bigriver.gd B1's figures). It FAILS until W3 is dug.
##   T1 a motorboat from the gorge below Main's bridge up the whole big river to its last place at the map's west edge, never
##      aground (cards R02 and R03, "Done when"; the lake end, from the lake up to the gorge, is Mark's water helper's). Steered by
##      tools/oxgate_bigriver.gd's own B4 (_board, _drive). It FAILS until W2 and W3 are dug: the boat stops at W1's end.
## Ends with OXGATE_RIVER_AHEAD: PASS or FAIL, and exits nonzero on FAIL.

## The plan's crossings of the big river by ordinary roads (docs/cards/data/oxgate_ring.json "crossings" 2 and 1): the road, the
## river's middle on it, and the distance between the plan's bank tops.
const CROSSINGS := {2: {"way": "row_4_1", "at": Vector2(-8697.0, 6350.0), "banks": 296.0}, 1: {"way": "col_-6_1", "at": Vector2(-9650.0, 5584.0), "banks": 270.0}}
const CAR := "base:sedan"
const BACK := 45.0           # the car starts this far back from the end, on the road's line
const PAST := 3.0            # its middle may pass the end's place by this much (the barricades stand at or just past it)
const DROP := 1.5            # and never fall this far under the end's height
const ROW := 1 << 20         # a made place's key is (its number, ROW) (core/ways.gd)
## The big river's middle, the plan's own places (docs/cards/data/oxgate_ring.json), the way up from the gorge's north end: W1 to
## place 23 (-8607.7, 6672.0), W2 to place 46, the split (-8772.1, 5578.9), W3 to place 73 at the map's west edge.
const RIVER := [Vector2(-8300.0, 7750.0), Vector2(-8300.0, 7700.0), Vector2(-8300.0, 7650.0), Vector2(-8300.0, 7600.0), Vector2(-8301.1, 7551.1), Vector2(-8302.2, 7501.1),
	Vector2(-8303.7, 7451.1), Vector2(-8305.9, 7401.2), Vector2(-8309.8, 7351.4), Vector2(-8315.9, 7301.7), Vector2(-8324.7, 7252.5), Vector2(-8336.1, 7203.8),
	Vector2(-8349.7, 7155.7), Vector2(-8365.6, 7108.3), Vector2(-8383.7, 7061.7), Vector2(-8404.2, 7016.1), Vector2(-8426.8, 6971.5), Vector2(-8450.7, 6927.6),
	Vector2(-8475.8, 6884.4), Vector2(-8502.3, 6842.0), Vector2(-8529.0, 6799.7), Vector2(-8555.4, 6757.3), Vector2(-8582.1, 6715.0), Vector2(-8607.7, 6672.0),
	Vector2(-8630.4, 6627.5), Vector2(-8650.9, 6581.9), Vector2(-8668.6, 6535.1), Vector2(-8682.0, 6487.0), Vector2(-8690.7, 6437.8), Vector2(-8695.5, 6388.0),
	Vector2(-8697.0, 6338.1), Vector2(-8694.3, 6288.2), Vector2(-8688.2, 6238.5), Vector2(-8680.7, 6189.1), Vector2(-8672.4, 6139.8), Vector2(-8662.7, 6090.8),
	Vector2(-8653.8, 6041.6), Vector2(-8647.6, 5992.0), Vector2(-8642.6, 5942.2), Vector2(-8640.7, 5892.3), Vector2(-8643.9, 5842.4), Vector2(-8651.6, 5793.0),
	Vector2(-8664.1, 5744.6), Vector2(-8682.8, 5698.3), Vector2(-8707.6, 5654.9), Vector2(-8737.3, 5614.8), Vector2(-8772.1, 5578.9), Vector2(-8787.5, 5566.1),
	Vector2(-8828.8, 5538.1), Vector2(-8873.4, 5515.6), Vector2(-8920.4, 5498.6), Vector2(-8969.3, 5488.3), Vector2(-9019.1, 5483.7), Vector2(-9069.0, 5483.0),
	Vector2(-9118.9, 5486.8), Vector2(-9168.2, 5494.9), Vector2(-9217.2, 5504.8), Vector2(-9266.0, 5515.9), Vector2(-9314.2, 5529.0), Vector2(-9362.5, 5542.1),
	Vector2(-9411.2, 5553.3), Vector2(-9460.1, 5563.8), Vector2(-9509.3, 5572.8), Vector2(-9558.9, 5579.0), Vector2(-9608.7, 5582.9), Vector2(-9658.7, 5584.1),
	Vector2(-9708.6, 5582.3), Vector2(-9758.3, 5577.0), Vector2(-9807.7, 5569.0), Vector2(-9856.7, 5559.1), Vector2(-9905.2, 5546.8), Vector2(-9953.1, 5532.6),
	Vector2(-10000.9, 5518.0), Vector2(-10048.9, 5503.9)]
const BR := preload("res://tools/oxgate_bigriver.gd")     # its B4's _board and _drive steer the boat (T1)
const SEAM := Vector2(-8772.1, 5578.9)      # W2's end, which W3 opens (card R03: "a reef left at (-8772, 5579)")
const SEAM_REACH := 150.0                    # the middle is looked at this far each way from the seam

var main: Node
var me: Node3D
var city: Node
var failed := 0
var said := 0
var _hold := Vector3.INF


## --riverahead-break=reef: a bar of ground across the river at the seam (or at --riverahead-reef-at), added to the map before the
## city is built (core/main.gd _ready).
static func made_map(m: Dictionary) -> Dictionary:
	var out := m.duplicate(true)
	var k := _seam_index()
	var at: Vector2 = RIVER[k]
	var t: Vector2 = ((RIVER[mini(k + 1, RIVER.size() - 1)] as Vector2) - (RIVER[maxi(k - 1, 0)] as Vector2)).normalized()
	var across := Vector2(-t.y, t.x)
	var bar: Array = []
	for c in [[-20.0, -120.0], [20.0, -120.0], [20.0, 120.0], [-20.0, 120.0]]:
		var p: Vector2 = at + t * float(c[0]) + across * float(c[1])
		bar.append([p.x, p.y])
	out["earthworks"].append({"name": "riverahead_break_reef", "face": 4.0, "levels": [{"how": "fill", "y": 0.5, "line": bar}]})
	print("RIVERAHEAD --riverahead-break=reef: a bar 0.5 m over the water, 40 m wide, across the river at (%.0f, %.0f)" % [at.x, at.y])
	return out


## The river's place R1 looks at: the seam, or the one nearest --riverahead-reef-at=x,z.
static func _seam_index() -> int:
	var k := RIVER.find(SEAM)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--riverahead-reef-at="):
			var xz := a.get_slice("=", 1).split(",")
			var want := Vector2(float(xz[0]), float(xz[1]))
			k = 0
			for i in RIVER.size():
				if (RIVER[i] as Vector2).distance_to(want) < (RIVER[k] as Vector2).distance_to(want):
					k = i
	return k


func run(m: Node) -> void:
	main = m
	name = "OxgateRiverAheadTool"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--riverahead-only="):
			only = a.get_slice("=", 1)
	if only == "" or only == "closed":
		await _closed()
	if only == "" or only == "reef":
		await _reef()
	if only == "" or only == "trip":
		await _trip()
	_end()


func _physics_process(_d: float) -> void:
	if _hold != Vector3.INF and me != null:
		me.global_position = _hold
		me.velocity = Vector3.ZERO


func _crossings() -> Array:
	var out: Array = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--riverahead-crossing="):
			out.append(int(a.get_slice("=", 1)))
	return out if not out.is_empty() else [2, 1]


func _h(x: float, z: float) -> float:
	return float(main.ground(Vector3(x, 0.0, z)).y)


## Every way of the road near the crossing: {"name", "keys": its places as Vector3}.
func _parts(road: String) -> Array:
	var out: Array = []
	for way: Dictionary in city.ways.list:
		var nm := str(way["name"])
		if nm == road or nm.begins_with(road + "_"):
			out.append(way)
	return out


func _place(way: Dictionary, k: int) -> Vector3:
	var key: Vector2i = way["keys"][k]
	return city.ways.pos(key) if key.y == ROW else city.corner_pos(key)


## The closed ends of the road at crossing n: [{"end": Vector3 (y the road's height there), "dir": Vector2 towards the river}].
## And whether the road runs whole over the crossing.
func _ends(n: int) -> Dictionary:
	var c: Dictionary = CROSSINGS[n]
	var mid: Vector2 = c["at"]
	var ends: Array = []
	var whole := false
	var deck := false
	for way: Dictionary in _parts(str(c["way"])):
		var keys: Array = way["keys"]
		if keys.size() < 2:
			continue
		var first := _place(way, 0)
		var last := _place(way, keys.size() - 1)
		for k in keys.size() - 1:
			var a := _place(way, k)
			var b := _place(way, k + 1)
			if Geometry2D.get_closest_point_to_segment(mid, Vector2(a.x, a.z), Vector2(b.x, b.z)).distance_to(mid) < 30.0:
				whole = true
				deck = deck or city.ways.is_deck(keys[k], keys[k + 1])
		for pair in [[first, _place(way, 1)], [last, _place(way, keys.size() - 2)]]:
			var e: Vector3 = pair[0]
			var before: Vector3 = pair[1]
			if Vector2(e.x, e.z).distance_to(mid) <= 250.0:
				var dir := Vector2(e.x - before.x, e.z - before.z).normalized()
				if dir.dot(mid - Vector2(e.x, e.z)) > 0.0:       # (the way's last stretch heads for the river)
					ends.append({"end": Vector3(e.x, _h(e.x, e.z), e.z), "dir": dir, "way": str(way["name"])})
	return {"ends": ends, "whole": whole, "deck": deck}


# ---- C1: a car at each closed end -----------------------------------------------------------------------------------------
func _closed() -> void:
	var args := OS.get_cmdline_user_args()
	var make := "--riverahead-make-closure" in args
	var nosolid := "--riverahead-break=nosolid" in args
	for n: int in _crossings():
		var c: Dictionary = CROSSINGS[n]
		var mid: Vector2 = c["at"]
		var wet := _h(mid.x, mid.y) < float(city.water_at(mid.x, mid.y))
		var found := _ends(n)
		var ends: Array = found["ends"]
		if make and ends.is_empty():
			# The check's own closure: at the plan's bank top on each side, the road's line through the crossing.
			var a := Vector2(1, 0) if str(c["way"]).begins_with("row_") else Vector2(0, 1)
			for side in [-1.0, 1.0]:
				var e: Vector2 = mid + a * side * float(c["banks"]) * 0.5
				var dir: Vector2 = -a * side
				await _put_near(Vector3(e.x, 0.0, e.y))
				_stand_closure(Vector3(e.x, _h(e.x, e.y), e.y), dir)
				ends.append({"end": Vector3(e.x, _h(e.x, e.y), e.y), "dir": dir, "way": "%s (the check's own closure)" % c["way"]})
		if ends.is_empty():
			if found["deck"] and wet:
				_say(true, "C1 crossing %d, %s: the road runs whole over the river (a deck): no closed end to try" % [n, c["way"]])
			else:
				_say(false, "C1 crossing %d, %s: no closed end within 250 m of (%.0f, %.0f) and the river is %s there: %s" % [n, c["way"], mid.x, mid.y,
					"dug" if wet else "NOT dug yet (the ground %.1f m)" % _h(mid.x, mid.y), "the road runs on whole on the land" if found["whole"] else "the road is not there"])
			continue
		var notes: Array = []
		var good := true
		for e: Dictionary in ends:
			var r: Dictionary = await _ram(e, nosolid)
			var stopped: bool = r["past"] <= PAST and r["drop"] < DROP and r["up"] > 0.7 and r["car"]
			good = good and stopped
			notes.append("%s at (%.0f, %.0f), %.1f m: a car at full throttle into it, up to %.1f m/s, its middle at the most %.1f m %s the end, %.2f m at the most under the end's height, %s%s" % [
				e["way"], e["end"].x, e["end"].z, e["end"].y, r["top"], absf(r["past"]), "PAST" if r["past"] > 0.0 else "short of", r["drop"],
				"on its wheels" if r["up"] > 0.7 else "NOT on its wheels", "; %d solid shapes taken away (--riverahead-break=nosolid)" % r["taken"] if nosolid else ""])
		_say(good, "C1 crossing %d, %s, %d closed ends: %s" % [n, c["way"], ends.size(), "; ".join(notes)])


# ---- R1: no reef at the seam ------------------------------------------------------------------------------------------------
## Along the river's middle from SEAM_REACH m before the seam to as far past it, every 5 m, the game's ground under the water by
## 2.5 m; across the water at the seam, every 5 m out to 60 m each side of the middle, by 0.5 m (tools/oxgate_bigriver.gd B1's
## figures). The seam is W2's end, where W3 opens it, (-8772.1, 5578.9), unless --riverahead-reef-at=x,z names another place on
## the river's middle (the places of RIVER, in order: it must be one of them).
func _reef() -> void:
	var k := _seam_index()
	var seam: Vector2 = RIVER[k]
	await _put_near(Vector3(seam.x, 0.0, seam.y))
	var worst := -INF
	var worst_at := Vector2.ZERO
	var n := 0
	var pts: Array = []
	for i in range(maxi(0, k - 8), mini(RIVER.size() - 1, k + 8)):
		var a: Vector2 = RIVER[i]
		var b: Vector2 = RIVER[i + 1]
		var steps := int(a.distance_to(b) / 5.0)
		for s in steps:
			var p := a.lerp(b, float(s) / float(steps))
			if p.distance_to(seam) <= SEAM_REACH:
				pts.append(p)
	for p: Vector2 in pts:
		var d := _h(p.x, p.y) - float(city.water_at(p.x, p.y))
		n += 1
		if d > worst:
			worst = d
			worst_at = p
	var t: Vector2 = ((RIVER[mini(k + 1, RIVER.size() - 1)] as Vector2) - (RIVER[maxi(k - 1, 0)] as Vector2)).normalized()
	var across := Vector2(-t.y, t.x)
	var worst_x := -INF
	var worst_x_at := Vector2.ZERO
	for s in range(-60, 61, 5):
		var p := seam + across * float(s)
		var d := _h(p.x, p.y) - float(city.water_at(p.x, p.y))
		if d > worst_x:
			worst_x = d
			worst_x_at = p
	_say(n >= 40 and worst <= -2.5 and worst_x <= -0.5, "R1 no reef at the seam at (%.0f, %.0f): %d places along the middle %.0f m each way, the highest %.2f m against the water at (%.0f, %.0f) (2.5 under wanted); across it every 5 m to 60 m each side, the highest %.2f m at (%.0f, %.0f) (0.5 under wanted)%s" % [
		seam.x, seam.y, n, SEAM_REACH, worst, worst_at.x, worst_at.y, worst_x, worst_x_at.x, worst_x_at.y, "; --riverahead-break=reef: a bar 0.5 m over the water across it" if "--riverahead-break=reef" in OS.get_cmdline_user_args() else ""])

# ---- T1: the boat trip up the whole river -----------------------------------------------------------------------------------
## A motorboat from the gorge below Main's bridge (tools/oxgate_bigriver.gd's own start, GORGE_START), under the bridge, up the
## river's middle through W1, W2 and W3 to its last place at the map's west edge, never aground, upright at the end. The boat is
## put in, boarded and steered by oxgate_bigriver.gd's own B4 (_board and _drive), held here as a helper and never run. The lake
## end (from the lake up to the gorge) is not this check's: it starts in the gorge. --riverahead-trip-to=N stops it at the
## river's place N (0 is the gorge's north end; 23 is W1's end, 46 the split, 73 the west edge).
func _trip() -> void:
	var to := RIVER.size() - 1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--riverahead-trip-to="):
			to = clampi(int(a.get_slice("=", 1)), 1, RIVER.size() - 1)
	var helper: Node = BR.new()
	helper.name = "RiverAheadBoatHelper"
	helper.main = main
	helper.me = me
	helper.city = city
	add_child(helper)
	var start: Vector2 = BR.GORGE_START
	await _put_near(Vector3(start.x, 0.0, start.y))
	_hold = Vector3.INF
	me.global_position = Vector3(start.x - 6.0, 1.0, start.y)
	me.velocity = Vector3.ZERO
	var v: Node3D = main.spawn_entity({"id": BR.BOAT, "xform": Transform3D(Basis.looking_at(Vector3(0, 0, 1), Vector3.UP), Vector3(start.x, float(city.water_at(start.x, start.y)) + 0.3, start.y)), "transient": true})
	await _wait(2.0)
	if v == null:
		_say(false, "T1 a motorboat is put in the gorge at (%.0f, %.0f)" % [start.x, start.y])
		return
	await helper._board(v)
	if me.vehicle != v:
		_say(false, "T1 the host gets in the boat (in %s)" % [me.vehicle])
		v.queue_free()
		return
	var legs: Array = [Vector2(-8335.0, 7950.0)]
	for k in range(0, to + 1):
		legs.append(RIVER[k])
	var res: Dictionary = await helper._drive(v, legs, "up")
	me.auto_drive = Vector3(0, 0, 0)
	var end: Vector2 = RIVER[to]
	var ok: bool = res["reached"] and res["aground"] == 0 and v.global_basis.y.dot(Vector3.UP) > 0.8
	_say(ok, "T1 a motorboat from the gorge at (%.0f, %.0f), under Main's bridge, up the river by its %d places to (%.0f, %.0f)%s: %s in %.0f s, aground in %d steps, the least under its keel %.2f m at (%.0f, %.0f); health %.0f" % [
		start.x, start.y, to + 1, end.x, end.y, ", the map's west edge" if to == RIVER.size() - 1 else "", "there" if res["reached"] else "short (stuck at (%.0f, %.0f))" % [res["at"].x, res["at"].y],
		res["time"], res["aground"], res["least"], res["least_at"].x, res["least_at"].y, v.health])
	me._use()
	await _wait(1.0)
	v.queue_free()
	helper.queue_free()


func _put_near(at: Vector3) -> void:
	_hold = Vector3(at.x, _h(at.x, at.z) + 25.0, at.z + 20.0)
	me.global_position = _hold
	city.refresh()
	var waited := 0.0
	while (not city.ground_ready(at) or not city._to_build.is_empty()) and waited < 40.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(0.5)


## The check's own closure (--riverahead-make-closure): Bottom Road's closure at the gorge, as solid shapes, the barricades on the
## end's line across the road and the crash barrier 3 m behind them.
func _stand_closure(at: Vector3, dir: Vector2) -> void:
	var body := StaticBody3D.new()
	body.name = "RiverAheadClosure"
	add_child(body)
	body.global_transform = Transform3D(Basis.looking_at(Vector3(dir.x, 0.0, dir.y), Vector3.UP), at)
	for s in [[Vector3(7.64, 1.52, 1.22), Vector3(0.0, 0.76, 0.0)], [Vector3(16.0, 0.75, 0.3), Vector3(0.0, 0.375, -3.0)]]:
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = s[0]
		shape.shape = box
		shape.position = s[1]
		body.add_child(shape)


func _ram(e: Dictionary, nosolid: bool) -> Dictionary:
	var end: Vector3 = e["end"]
	var dir: Vector2 = e["dir"]
	var right := Vector2(-dir.y, dir.x)           # (traffic keeps right)
	var start: Vector2 = Vector2(end.x, end.z) - dir * BACK + right * 1.75
	var spot := Vector3(start.x, 0.0, start.y)
	await _put_near(spot)
	var taken := 0
	if nosolid:
		for b in get_tree().root.find_children("*", "StaticBody3D", true, false):
			var at: Vector3 = (b as Node3D).global_position
			if Vector2(at.x - end.x, at.z - end.z).length() < 8.0:
				b.queue_free()
				taken += 1
		await _wait(0.2)
	spot.y = _h(spot.x, spot.z) + 0.6
	var fwd := Vector3(dir.x, 0.0, dir.y)
	var car: Node = main.spawn_entity({"id": CAR, "xform": Transform3D(Basis.looking_at(-fwd, Vector3.UP), spot), "color": "#3060c0", "transient": true})
	if car == null:
		return {"car": false, "past": INF, "drop": INF, "up": 0.0, "top": 0.0, "taken": taken}
	car.autopilot = true
	(car as RigidBody3D).linear_velocity = fwd * 15.0
	var t := 0.0
	var past := -INF
	var drop := -INF
	var top := 0.0
	while t < 9.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if not is_instance_valid(car):
			break
		car.in_throttle = 1.0
		car.in_steer = 0.0
		car.in_brake = 0.0
		var v: Node3D = car
		var p := Vector2(v.global_position.x, v.global_position.z)
		_hold = Vector3(p.x, _h(p.x, p.y) + 25.0, p.y + 20.0)
		past = maxf(past, (p - Vector2(end.x, end.z)).dot(dir))
		drop = maxf(drop, end.y - v.global_position.y)
		top = maxf(top, (car as RigidBody3D).linear_velocity.length())
	var up := 0.0
	if is_instance_valid(car):
		up = (car as Node3D).global_basis.y.dot(Vector3.UP)
		car.queue_free()
	_hold = Vector3.INF
	return {"car": true, "past": past, "drop": drop, "up": up, "top": top, "taken": taken}


func _say(ok: bool, what: String) -> void:
	print("RIVERAHEAD %s: %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	print("OXGATE_RIVER_AHEAD: %s" % ("PASS" if failed == 0 and said >= 1 else "FAIL (%d failed, %d verdicts)" % [failed, said]))
	await _wait(0.3)
	get_tree().quit(1 if failed > 0 or said < 1 else 0)
