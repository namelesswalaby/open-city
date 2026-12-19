extends Node
## Item 638's guard: a ramp is paved from end to end (walaby's playtest, 2026-12-18: "from what I
## can tell so far there are still disconnected ramps"). tools/check_ways.py judges a ramp's line
## (it shares its places with the roads it joins); this judges what the game draws on that line.
##     godot --headless --path . tools/ramp_ends.tscn -- --solo --map=base:region --no-capture --weather=clear --rule=base:traffic=0
## Nothing is built: it reads core/ways.gd as the game has set it up. Every ramp of the map is
## walked along its middle line every STEP metres, and at each station across its lane (the
## middle and both edges, EDGE_IN inside them). A point is paved where one of these draws road:
##   - a stretch (its own or another way's), inside what ways.drawn_span() says is drawn of it,
##     within that way's paving (ways.paved_of). A drawn junction takes a stretch from its join
##     on, and an arm whose join is past its first stretch takes the next stretches too
##     (ways._clip_from);
##   - a drawn junction's ground (junctions.ground_of), where its surface is not under the land.
## Two faults, each a run GAP_LEAST m long or more along the ramp:
##   bare    nothing drawn: the junction took the stretches out to its join, but its ground is
##           drawn along the straight line of the arm's first stretch, and the ramp bends away
##           from that line before the join (the road stops; cars wait at the junction's line);
##   buried  the land stands BURIED or more over the junction's surface (core/ways.gd
##           junction_surface): grass through the road;
##   dark    the junction's surface is wound facing down (core/ways.gd junction_faces_up: only a
##           junction the map marks as a slip's faces up), and Godot lights it from below: a black
##           wedge where the ramp's road should be (the DEVLOG's K5; walaby's "disconnected ramps"
##           at the North-South / East-West interchange).
## One line a fault: RAMPENDS gap <way> from (x, z) to (x, z), <m> m: <what, where across>; under
## it (and for every ramp named in --ramp-ends-only), the junctions at the ramp's two ends as their
## records have them (reach: the arm's first stretch; join: how far the junction takes the road).
## Ends RAMPENDS: PASS or RAMPENDS: FAIL. --ramp-ends-only=a,b judges only the named ramps (the
## rest are still walked and listed, "not judged"). --ramp-ends-profile=NAME prints one ramp every
## 4 m. Made faults, each must FAIL: --ramp-ends-break=ground takes every junction's ground away,
## so every ramp's ends are bare; --ramp-ends-break=flat draws the junctions' surfaces corner to
## corner again (core/ways.gd drape_junctions), and the buried runs come back.
const Ways := preload("res://core/ways.gd")

const STEP := 0.5          # metres between stations along a ramp
const EDGE_IN := 0.3       # a lane's outer edge is sampled this far inside the paving
const GAP_LEAST := 1.0     # unpaved this far along, or more, is a gap
const BUCKET := 25.0       # the stretches' spatial hash
const BURIED := 0.02       # a junction's surface the land stands this far over, or more, is buried (it is drawn LIFT, 0.08 m, over the land at its corners; 2 cm for the ground mesh's own steps)

var failures := 0
var main: Node
var ways
var _hash: Dictionary = {}     # Vector2i bucket -> PackedInt32Array of stretch ids
var _span: Dictionary = {}     # stretch id -> Vector2 drawn span
var _paved: Dictionary = {}    # way index -> its paving's half-width
var _tris: Dictionary = {}     # junction key -> its drawn surface's triangles (Vector3 corners)
var _deepest := -INF           # the most the land stood over a junction's surface, of the samples since it was reset
var _run_deepest := -INF
var _no_ground := false        # --ramp-ends-break=ground


func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")


func _run() -> void:
	main = get_parent()
	while not main.in_game or main.city == null:
		await get_tree().physics_frame
	await get_tree().create_timer(1.0).timeout
	ways = main.city.ways
	ways.junction_records()
	var args := OS.get_cmdline_user_args()
	var only: Array = []
	for a in args:
		if a.begins_with("--ramp-ends-only="):
			only = Array(a.split("=", true, 1)[1].split(","))
	_no_ground = args.has("--ramp-ends-break=ground")
	_index()
	var ramps := 0
	var bad_ramps: Array = []
	var gaps_all := 0
	var judged := 0
	var bare := 0
	var buried := 0
	var dark := 0
	for w: Dictionary in ways.list:
		if str(w["kind"]) != "ramp":
			continue
		ramps += 1
		var gaps := _walk(w)
		var counts := only.is_empty() or only.has(str(w["name"]))
		if counts:
			judged += 1
		for g: String in gaps:
			print("RAMPENDS gap %s%s" % [g, "" if counts else " (not judged)"])
			if counts:
				bare += 1 if g.contains(": bare") or g.contains(", bare") else 0
				buried += 1 if g.contains("buried") else 0
				dark += 1 if g.contains("dark") else 0
		if counts and (not gaps.is_empty() or not only.is_empty()):
			_why(w)
		if not gaps.is_empty():
			gaps_all += gaps.size()
			if counts:
				bad_ramps.append(str(w["name"]))
	for a in args:
		if a.begins_with("--ramp-ends-profile="):
			for w: Dictionary in ways.list:
				if str(w["name"]) == a.split("=", true, 1)[1]:
					_profile(w)
	for n: String in only:
		if not ways.list.any(func(w): return str(w["name"]) == n):
			print("RAMPENDS FAIL no ramp named %s" % n)
			failures += 1
	print("RAMPENDS %d ramps walked, %d judged; %d gaps on the map; on the judged ramps %d runs bare, %d runs buried, %d runs dark; %d judged ramps with a gap%s%s" % [ramps, judged, gaps_all, bare, buried, dark, bad_ramps.size(), (": " + ", ".join(bad_ramps)) if not bad_ramps.is_empty() else "", "; --ramp-ends-break=ground: no junction's ground counted" if _no_ground else ""])
	if not bad_ramps.is_empty():
		failures += 1
	if ramps == 0:
		print("RAMPENDS FAIL no ramps on this map")
		failures += 1
	var drawn_n := 0
	var tris_n := 0
	for j: Vector2i in ways.junctions.records:
		if ways.junctions.records[j].get("drawn", false):
			drawn_n += 1
			tris_n += ways.junction_surface(ways.junctions.records[j]).size()
	print("RAMPENDS the drawn junctions' surfaces: %d junctions, %d triangles%s" % [drawn_n, tris_n, "" if ways.drape_junctions else " (flat, corner to corner: --ramp-ends-break=flat)"])
	print("RAMPENDS: ", "PASS" if failures == 0 else "FAIL (gaps on %d ramps)" % bad_ramps.size())
	get_tree().quit(0 if failures == 0 else 2)


# Every stretch of every way, by the buckets its paving reaches, with its drawn span.
func _index() -> void:
	for w: Dictionary in ways.list:
		_paved[int(w["index"])] = ways.paved_of(w)
	for id in ways.seg.size():
		var s: PackedFloat32Array = ways.seg[id]
		var a := Vector2(s[0], s[1])
		var b := Vector2(s[2], s[3])
		var keys: Array = ways.seg_keys[id]
		_span[id] = ways.drawn_span(keys[0], keys[1], a.distance_to(b))
		var r: float = _paved[ways.seg_way[id]] + 1.0
		for gz in range(floori((minf(a.y, b.y) - r) / BUCKET), floori((maxf(a.y, b.y) + r) / BUCKET) + 1):
			for gx in range(floori((minf(a.x, b.x) - r) / BUCKET), floori((maxf(a.x, b.x) + r) / BUCKET) + 1):
				var k := Vector2i(gx, gz)
				if not _hash.has(k):
					_hash[k] = PackedInt32Array()
				_hash[k].append(id)


# What is drawn over p: "" road (a stretch, or a junction's ground standing clear of the land and
# facing up), "bare" nothing, "buried" a junction's ground the land stands over, or "dark" a
# junction's ground that faces down.
func _paving_at(p: Vector2) -> String:
	for id in _hash.get(Vector2i(floori(p.x / BUCKET), floori(p.y / BUCKET)), PackedInt32Array()):
		var s: PackedFloat32Array = ways.seg[id]
		var a := Vector2(s[0], s[1])
		var d := Vector2(s[2], s[3]) - a
		var len := d.length()
		if len < 0.001:
			continue
		var along := (p - a).dot(d / len)
		var span: Vector2 = _span[id]
		if along < span.x - 0.01 or along > span.y + 0.01:
			continue
		if absf((p - a).cross(d / len)) <= _paved[ways.seg_way[id]]:
			return ""
	var j = null if _no_ground else ways.junctions.ground_of(p)
	if j == null or not ways.junctions.records[j].get("drawn", false):
		return "bare"
	var y = _surface_y(j, p)
	if y == null:
		return ""          # (inside the outline but in the through road's own strip, which its stretches draw)
	var under: float = ways.city.height(p.x, p.y) - float(y)
	_deepest = maxf(_deepest, under)
	if under > BURIED:
		return "buried"
	return "" if ways.junction_faces_up(ways.junctions.records[j]) else "dark"


# A drawn junction's surface over p, as core/ways.gd draws it (junction_surface): null if no
# triangle of it is over p.
func _surface_y(j: Vector2i, p: Vector2):
	if not _tris.has(j):
		_tris[j] = ways.junction_surface(ways.junctions.records[j])
	for t: Array in _tris[j]:
		var a: Vector3 = t[0]
		var b: Vector3 = t[1]
		var c: Vector3 = t[2]
		var v0 := Vector2(b.x - a.x, b.z - a.z)
		var v1 := Vector2(c.x - a.x, c.z - a.z)
		var v2 := p - Vector2(a.x, a.z)
		var den := v0.cross(v1)
		if absf(den) < 0.000001:
			continue
		var u := v2.cross(v1) / den
		var v := v0.cross(v2) / den
		if u >= -0.0001 and v >= -0.0001 and u + v <= 1.0001:
			return a.y + (b.y - a.y) * u + (c.y - a.y) * v
	return null


# One ramp walked: its gaps, in words.
func _walk(w: Dictionary) -> Array:
	var out: Array = []
	var half: float = float(w["width"]) * 0.5 - EDGE_IN
	var offs: Array = [0.0, -half, half]
	var run_from := Vector2.INF
	var run_last := Vector2.INF
	var run_len := 0.0
	var run_which := {}
	var segs: PackedInt32Array = w["segs"]
	for n in segs.size():
		var s: PackedFloat32Array = ways.seg[segs[n]]
		var a := Vector2(s[0], s[1])
		var b := Vector2(s[2], s[3])
		var len := a.distance_to(b)
		var u := (b - a) / len
		var side := Vector2(-u.y, u.x)
		var steps := maxi(1, ceili(len / STEP))
		for i in steps + (1 if n == segs.size() - 1 else 0):
			var t := float(i) / steps * len
			var c := a + u * t
			var bad: Array = []
			_deepest = -INF
			for o: float in offs:
				var what := _paving_at(c + side * o)
				if what != "":
					bad.append("%s %s" % [what, "middle" if o == 0.0 else ("left edge" if o < 0.0 else "right edge")])
			if bad.is_empty():
				if run_from != Vector2.INF:
					if run_len >= GAP_LEAST:
						out.append(_said(w, run_from, run_last, run_len, run_which))
					run_from = Vector2.INF
				continue
			if run_from == Vector2.INF:
				run_from = c
				run_len = 0.0
				run_which = {}
				_run_deepest = -INF
			else:
				run_len += c.distance_to(run_last)
			run_last = c
			_run_deepest = maxf(_run_deepest, _deepest)
			for x in bad:
				run_which[x] = int(run_which.get(x, 0)) + 1
	if run_from != Vector2.INF and run_len >= GAP_LEAST:
		out.append(_said(w, run_from, run_last, run_len, run_which))
	return out


# The junctions at a gapped ramp's two ends, as their records have them: for the ramp's arm, how
# long its first stretch is (reach), and how far the junction's ground and the clipping run (join).
func _why(w: Dictionary) -> void:
	for end in [0, w["keys"].size() - 1]:
		var j: Vector2i = w["keys"][end]
		var rec: Dictionary = ways.junctions.records.get(j, {})
		if rec.is_empty():
			print("RAMPENDS   %s's %s end: no junction record" % [w["name"], "first" if end == 0 else "last"])
			continue
		var said := "RAMPENDS   %s's %s end at (%.1f, %.1f): %s, %s;" % [w["name"], "first" if end == 0 else "last", rec["at"].x, rec["at"].y,
			"through" if rec["through"] else "a meeting", "drawn" if rec.get("drawn", false) else "not drawn"]
		for a: Dictionary in rec["arms"]:
			var nm: String = str(ways.list[int(a["way"])]["name"]) if int(a["way"]) >= 0 else "street"
			said += " [%s: reach %.1f, mouth %.1f, join %.1f%s]" % [nm, float(a["reach"]), float(a["mouth"]), float(a["join"]), "" if a["cut"] else ", runs through"]
		print(said)


# --ramp-ends-profile=NAME: every 4 m of one ramp's middle line, what is drawn there, the land's
# height and a junction surface's.
func _profile(w: Dictionary) -> void:
	var segs: PackedInt32Array = w["segs"]
	var along := 0.0
	for n in segs.size():
		var s: PackedFloat32Array = ways.seg[segs[n]]
		var a := Vector2(s[0], s[1])
		var b := Vector2(s[2], s[3])
		var len := a.distance_to(b)
		var steps := maxi(1, ceili(len / 4.0))
		for i in steps:
			var c := a.lerp(b, float(i) / steps)
			var what := _paving_at(c)
			var j = ways.junctions.ground_of(c)
			var y = _surface_y(j, c) if j != null else null
			print("RAMPENDS profile %s %.0f m (%.1f, %.1f): %s, land %.2f%s" % [w["name"], along + len * float(i) / steps, c.x, c.y,
				what if what != "" else "road", ways.city.height(c.x, c.y), "" if y == null else ", junction surface %.2f" % float(y)])
		along += len


func _said(w: Dictionary, from: Vector2, to: Vector2, len: float, which: Dictionary) -> String:
	# (a kind and place across is named if GAP_LEAST of the run has it: a lone sample at a seam,
	# where a stretch's drawn end meets a junction's outline, is not)
	var named: Array = which.keys().filter(func(k): return int(which[k]) * STEP >= GAP_LEAST)
	if named.is_empty():
		named = which.keys()
	var deep := "" if _run_deepest == -INF or not named.any(func(k): return str(k).begins_with("buried")) else ", the land up to %.2f m over the junction's surface" % _run_deepest
	return "%s from (%.1f, %.1f) to (%.1f, %.1f), %.1f m: %s%s" % [w["name"], from.x, from.y, to.x, to.y, len, ", ".join(named), deep]
