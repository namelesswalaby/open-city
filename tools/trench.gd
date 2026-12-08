extends Node
## Check: a way sunk in a cut, narrower than the land's 100 m squares, between walls
## (core/ways.gd, "A cut"; Iteration 184, the Mac's answer to the PC's Windows 57, Part 7).
##     -- --host --trench --port=24631       (needs no window; about a minute)
## It runs on the ways tool's own map (tools/ways.gd) with one more way: a two-lane road
## 2 km long in the hills north-west of the ring, its places 1 to 19 given heights 1 to 8 m
## below the land, "cut": [[1, 19]]. Verdicts:
##   read      the way is read with no fault; its 18 stretches between given heights are in
##             the cut and none is a deck
##   floor     every 5 m along the cut, the land at the road's middle line is the road's own
##             slope (within 5 cm): the land has been taken away for it
##   narrow    where the road is 4 m or more below the land, the land is back to its own height
##             (within 25 cm) no further from the middle than the levelled floor and CUT_BANK:
##             the cut's whole width, and at most 60 m (a 100 m square of the land is wider)
##   walls     with the squares built, a level ray from the road's middle, 1 m above it, meets
##             a wall ("WayWalls") at the floor's edge on both sides wherever the land stands
##             2 m above the road; a ray down 1.5 m behind the wall's face meets its top or the
##             land no lower than the land's own height less 10 cm (no gap to fall into)
##   parapet   (item 269: cars went over the metro cut's lip) at the same places a ray down on the
##             wall's top 15 cm behind its face meets it at least 0.8 m over the land behind: a
##             parapet stands on the edge, so nothing on the land drives or walks over it
## Made faults, each of which must fail:
##     --trench-break=deck    the cut's stretches are decks again (the land is left as it was)
##     --trench-break=walls   no walls are drawn
##     --trench-break=parapet no parapet on the walls' tops
## Ends with TRENCH: PASS or TRENCH: FAIL.

const Ways := preload("res://core/ways.gd")
const WaysTool := preload("res://tools/ways.gd")

const NAME := "cut_road"
const Z := -2020.0              # its line, off the squares' corners (a place on a corner takes no height of its own)
const X0 := -2480.0
const PLACES := 21
const DEPTHS := [0.0, 1.0, 4.0, 7.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 7.0, 4.0, 1.0, 0.0]
const VERDICTS := 5          # item 269 added "parapet"; item 204 raised this from 4
const NARROW_MOST := 60.0

var main: Node
var city: Node
var failed: Array = []
var said := 0


## The ways tool's map, and the cut road.
static func made_map(base: Dictionary) -> Dictionary:
	var m: Dictionary = WaysTool.made_map(base)
	m["name"] = "Trench (the trench check's own map)"
	var run: Array = []
	for n in PLACES:
		var x := X0 + n * 100.0
		if n == 0 or n == PLACES - 1:
			run.append([x, Z])
		else:
			run.append([x, Z, snappedf(WaysTool.land_at(x, Z) - float(DEPTHS[n]), 0.01)])
	m["ways"].append({"name": NAME, "kind": "country", "run": run, "lanes": 2, "speed": 20, "cut": [[1, PLACES - 2]]})
	return m


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	var ways: RefCounted = city.ways
	var w: Dictionary = {}
	for one in ways.list:
		if one["name"] == NAME:
			w = one
	if w.is_empty():
		print("TRENCH: FAIL (no way named %s: the made map was not used; run with --trench)" % NAME)
		get_tree().quit()
		return
	var segs: PackedInt32Array = w["segs"]
	var in_cut := 0
	var decks := 0
	for id in segs:
		in_cut += 1 if ways.cut_seg.has(id) else 0
		decks += 1 if ways.seg[id][7] > 0.5 else 0
	_verdict("read", ways.faults.is_empty() and segs.size() == PLACES - 1 and in_cut == PLACES - 3 and decks == 0,
		"%d stretches, %d in the cut (want %d), %d decks (want 0), faults: %s" % [segs.size(), in_cut, PLACES - 3, decks, ways.faults])

	# The floor and the width, from the map's arithmetic (no square need be built).
	var samples := 0
	var worst_floor := 0.0
	var floor_where := ""
	var deep := 0
	var widest := 0.0
	var narrow_bad := 0
	var narrow_where := ""
	var levelled := 0.0
	for id in segs:
		if not ways.cut_seg.has(id) and not _was_cut(ways, id):
			continue
		var s: PackedFloat32Array = ways.seg[id]
		var a: Vector3 = city.corner_pos(ways.seg_keys[id][0])
		var b: Vector3 = city.corner_pos(ways.seg_keys[id][1])
		levelled = s[6]
		var along := 0.0
		var length := Vector2(a.x, a.z).distance_to(Vector2(b.x, b.z))
		var across := Vector2(-(b.z - a.z), b.x - a.x).normalized()
		while along <= length:
			var t := along / length
			var p := Vector2(a.x, a.z).lerp(Vector2(b.x, b.z), t)
			var road := lerpf(a.y, b.y, t)
			samples += 1
			var off := absf(city.height(p.x, p.y) - road)
			if off > worst_floor:
				worst_floor = off
				floor_where = "(%.0f, %.0f): land %.2f, road %.2f" % [p.x, p.y, city.height(p.x, p.y), road]
			if city.base_height(p.x, p.y) - road >= 4.0:
				deep += 1
				var width := 0.0
				for side in [-1.0, 1.0]:
					var out := 0.0
					while out < NARROW_MOST:
						var q: Vector2 = p + across * side * out
						if city.height(q.x, q.y) >= city.base_height(q.x, q.y) - 0.25:
							break
						out += 0.5
					width += out
					if out > s[6] + Ways.CUT_BANK + 0.5 or out < s[6] - 0.5:
						narrow_bad += 1
						narrow_where = "(%.0f, %.0f) side %d: land back at %.1f m, the floor %.1f m and its bank %.1f m" % [p.x, p.y, side, out, s[6], Ways.CUT_BANK]
				widest = maxf(widest, width)
			along += 5.0
	_verdict("floor", samples > 300 and worst_floor < 0.05,
		"%d places every 5 m along the cut; the land at the middle line at most %.3f m off the road's slope (%s)" % [samples, worst_floor, floor_where])
	_verdict("narrow", deep > 200 and narrow_bad == 0 and widest > 0.0 and widest <= NARROW_MOST,
		"%d places 4 m or more down; the cut at most %.1f m across (the road %.1f m wide, the floor levelled to %.1f m each side of its middle, the bank %.1f m); %d sides out of place%s" % [
			deep, widest, float(w["width"]), levelled, Ways.CUT_BANK, narrow_bad, "" if narrow_where == "" else ": " + narrow_where])

	# The walls: build the squares along the cut and cast rays.
	for n in range(0, PLACES, 2):
		city.extra_anchors.append(Vector3(X0 + n * 100.0, 0.0, Z))
	city.refresh(false, false)
	await _settled(90.0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = city.get_world_3d().direct_space_state
	var rays := 0
	var missed := 0
	var off_face := 0.0
	var gaps := 0
	var miss_where := ""
	var gap_where := ""
	var parapet_rays := 0
	var low_lips := 0
	var low_where := ""
	var wall_bodies := 0
	for k: Vector2i in ways.in_cell:
		var cell = city._have(k)
		if cell != null and cell["root"] != null and cell["root"].get_node_or_null("WayWalls") != null:
			wall_bodies += 1
	for id in segs:
		if not ways.cut_seg.has(id) and not _was_cut(ways, id):
			continue
		var a2: Vector3 = city.corner_pos(ways.seg_keys[id][0])
		var b2: Vector3 = city.corner_pos(ways.seg_keys[id][1])
		var len2 := Vector2(a2.x, a2.z).distance_to(Vector2(b2.x, b2.z))
		var dir := Vector3(b2.x - a2.x, 0.0, b2.z - a2.z).normalized()
		var right := Vector3(-dir.z, 0.0, dir.x)
		var lv: float = ways.seg[id][6]
		var along2 := 5.0
		while along2 < len2 - 4.0:
			var t2 := along2 / len2
			var mid := a2.lerp(b2, t2)
			mid.y = lerpf(a2.y, b2.y, t2)
			for side in [-1.0, 1.0]:
				var face: Vector3 = mid + right * side * lv
				var behind: Vector3 = mid + right * side * (lv + 1.5)
				var land: float = city.base_height(behind.x, behind.z)
				if land - mid.y < 2.0:
					continue
				rays += 1
				var from := mid + Vector3.UP * 1.0
				var q := PhysicsRayQueryParameters3D.create(from, from + right * side * (lv + 3.0))
				var hit := space.intersect_ray(q)
				for skip in 4:           # (past a lamp post or a barrier on the way: the wall is what is asked for)
					if hit.is_empty() or str(hit["collider"].name) == "WayWalls":
						break
					q.exclude = q.exclude + [hit["rid"]]
					hit = space.intersect_ray(q)
				if hit.is_empty() or str(hit["collider"].name) != "WayWalls":
					missed += 1
					miss_where = "(%.0f, %.0f) side %d: %s" % [mid.x, mid.z, side, "nothing" if hit.is_empty() else str(hit["collider"].name)]
				else:
					off_face = maxf(off_face, absf(Vector2(hit["position"].x - face.x, hit["position"].z - face.z).length()))
				# (the highest of five rays across the edge, as the walls' face may stand up to 0.6 m off the floor's edge)
				var lip_top := -INF
				var lip_what := "nothing"
				for dl: float in [-0.3, -0.1, 0.15, 0.4, 0.6]:
					var lip: Vector3 = mid + right * side * (lv + dl)
					var on_lip := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(lip.x, land + 20.0, lip.z), Vector3(lip.x, mid.y - 2.0, lip.z)))
					if not on_lip.is_empty() and on_lip["position"].y > lip_top:
						lip_top = on_lip["position"].y
						lip_what = "%s at %.2f" % [on_lip["collider"].name, lip_top]
				parapet_rays += 1
				if lip_top < land + 0.8:
					low_lips += 1
					low_where = "(%.0f, %.0f) side %d: %s, the land %.2f" % [mid.x, mid.z, side, lip_what, land]
				var down := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(behind.x, land + 20.0, behind.z), Vector3(behind.x, mid.y - 2.0, behind.z)))
				if down.is_empty() or down["position"].y < land - 0.1:
					gaps += 1
					gap_where = "(%.0f, %.0f) side %d: %s, the land's own %.2f" % [behind.x, behind.z, side, "nothing" if down.is_empty() else "%s at %.2f" % [down["collider"].name, down["position"].y], land]
			along2 += 10.0
	_verdict("parapet", parapet_rays > 100 and low_lips == 0,
		"%d rays down on the walls' edge, %d found no parapet 0.8 m over the land (%s)" % [parapet_rays, low_lips, low_where])
	_verdict("walls", rays > 100 and missed == 0 and off_face < 0.6 and gaps == 0,
		"%d squares have walls; %d level rays where the land is 2 m up, %d missed a wall (%s), the face at most %.2f m from the floor's edge; %d rays down behind the face found a gap (%s)" % [
			wall_bodies, rays, missed, miss_where, off_face, gaps, gap_where])
	_finish()


# (Under --trench-break=deck the cut's stretches are decks: the checks still look at them.)
func _was_cut(ways: RefCounted, id: int) -> bool:
	return not ways.cut_into_land and ways.seg_way[id] < ways.list.size() and ways.list[ways.seg_way[id]]["name"] == NAME and ways.seg[id][7] > 0.5


func _finish() -> void:
	if said != VERDICTS:
		failed.append("%d verdicts given, %d expected" % [said, VERDICTS])
	print("TRENCH: %s" % ("PASS (%d verdicts)" % said if failed.is_empty() else "FAIL: " + "; ".join(failed)))
	get_tree().quit()


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("TRENCH %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


func _settled(most: float) -> void:
	var began := Time.get_ticks_msec()
	await get_tree().create_timer(0.6).timeout
	while (not city._to_build.is_empty() or not city._to_wake.is_empty()) and Time.get_ticks_msec() - began < most * 1000.0:
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(0.3).timeout
