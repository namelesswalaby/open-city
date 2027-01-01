@tool       # (only so that Godot's editor may run its static drawing code for a road scene: core/roads/road.gd)
extends RefCounted
## Ways: roads that can lie anywhere on the map, not only along the sides of its squares.
##
## A map file lists them beside "roads" and "main_roads", which go on meaning what they mean:
##     "ways": [
##       { "name": "ring", "kind": "motorway", "run": [[3520.0, 0.0], [3506.6, 296.3], ...],
##         "closed": true, "lanes": 6, "median": 4.0, "speed": 31, "rank": 3 },
##       { "name": "ring_off_12", "kind": "ramp", "run": [...], "lanes": 1, "one_way": true, "speed": 16 } ]
##   run      places in metres, x east and z south. A third number is the height of the road
##            there ([x, z, y]); with two numbers the road lies on the land.
##   closed   the last place joins the first
##   lanes    all of them, both directions together; a lane is 3.5 m, or the way's "lane_width"
##   lane_width  (optional) metres a lane of this way alone is wide
##   shoulder    (optional) metres of shoulder this way alone has each side, over its look's
##   median   metres between the two directions (0 if absent)
##   one_way  traffic goes in the order of the places only
##   speed    metres a second; rank: as for "main_roads" (1 if absent)
##   kind     the map's to name; handed to whatever draws the road
##
## Junctions. The city knows a junction by a key (a Vector2i) and asks where it is
## (city.corner_pos). A corner of the squares keeps its key [i, j]. Every other place of a
## run gets a key made here, (its number, ROW), numbered in the order of the file, so every
## machine makes the same ones. Two places within a metre of each other are one junction
## (so two runs meet by giving the same place), and a place within a metre of a corner of
## the squares is that corner. Runs that cross anywhere else do not meet: one goes over
## the other (crossings() lists them, with how far apart in height they are).
##
## A ramp's named join (item 707). A ramp built to the rules leaves or joins a motorway at its
## outer lane's edge, metres off its middle line, where no place of the motorway lies, so it
## cannot meet it by sharing a place. Its end may name the place it joins instead:
##     "joins": [{"end": "last", "way": "east_west", "place": 41, "side": "right"}]
##   end      "first" (an exit: traffic comes off the motorway onto the ramp's first place) or
##            "last" (an entrance: from the ramp's last place onto the motorway)
##   way      the motorway's name; place: the number of its place, in its run, from 0
##   side     the motorway's carriageway the ramp is on, "right" or "left" of the order of its
##            places (traffic keeps right, so "right" runs in that order)
## The end is linked to that place for traffic, one way, the ramp's way round (city.roads), and
## nothing else: no junction is drawn there, nothing of either road moves, and arms() leaves the
## link out, so the drawing sees the ramp's end as an end. tools/check_ways.py judges where the
## end lies (on that side, within the motorway's paving, beside the place, the way traffic runs);
## the game takes the map's word and says only what it cannot find. The 1 m rule is unchanged.
##
## The ground. A stretch between two places on the land (either end given with two numbers)
## shapes the land: level from side to side out to LEVEL past the road's edge, a straight
## slope from one place's height to the next, and back to the land's own shape over BLEND.
## Where two roads run side by side (a ramp joining at a shallow angle) the one of higher
## rank keeps its own surface and the other is bent to meet it, so near a meeting a road's
## ground can be a little off its straight slope: draw on city.height(), not on the slope.
## A stretch whose two ends are both given a height is a deck: the land is left alone and
## the road is solid by itself (a bridge; a ramp climbing to one).
##
## A cut (Iteration 184, for the PC's Windows 57, Part 7): a way may say "cut": true, or
## "cut": [[first place, last place], ...] (numbers in its run, from 0). A stretch between two
## places with heights that lies in a cut is not a deck: it is a road down in the land. The
## land is pulled down to it, level out to LEVEL past the road's edge as anywhere, and comes
## back up to its own height over CUT_BANK, not BLEND; a retaining wall WALL_THICK thick,
## solid, stands from the floor's edge over that bank, its top level with the land behind.
## So a cut is the road's own width and some 16 m more, where lowering the 100 m corners of
## the land (as tools/make_region.py does for the east-west motorway) makes one 300 m wide.
## Like a bridge, its first and last place should carry the land's own height there, so that
## it goes down from the land and comes up to it: walls are drawn only where the land stands
## WALL_LEAST or more above the road. A square's street cannot cross a cut (its ground is the
## land, which the cut has taken away): what crosses it is a way with a deck.
##
## What is drawn here is a plain strip, so that a way can be driven the day it is read.
## Whatever draws roads properly asks city.way_strips(cell) and draws its own.

const ROW := 1 << 20        # a made junction's key is (its number, ROW)
const JOIN := 1.0           # places this close are one junction
const LANE := 3.5           # a lane's width where a way gives no "lane_width" of its own, and on the squares' streets
const VERGE := 1.0          # a kind with no look (mods/*/ways/) is drawn this much wider than its lanes, each side; a look says its own (outside())
const LEVEL := 3.0          # the land is level this far past the road's outer edge (its pavement, if it has one)...
const BLEND := 8.0          # ...and is its own shape again this much further out
const BUCKET := 10.0
const OUTRANKS := 40.0      # where two ways shape the same ground, each rank counts this many times the one below
const LIFT := 0.08          # the plain strip lies this far above the ground it is drawn on
const STRIP_STEP := 4.0     # ...and follows it in pieces this long
const DECK_THICK := 0.6
const CUT_BANK := 2.0       # beside a cut the land comes back to its own height over this (one step of the ground's mesh)
const WALL_THICK := 5.0     # a cut's wall reaches this far from the floor's edge: past the bank and the ground's next triangles, so no gap shows behind its top
const WALL_LEAST := 0.5     # a wall is drawn where the land stands at least this far above the road
const MOUTH_CLEAR := 12.0   # ...but none within this of a junction of three ways or more at a cut's end: its first metres lie in the other ways' paving (item 602: the Branches' lake-side ramp stood a wall on the Damhead service road)
const WALL_FOOT := 0.5      # its solid reaches this far below the road
const WALL_LIP := 0.15      # its top (a coping) stands this far above the land, which may rise between two of its stations
const CUT_PARAPET := 1.0    # and a parapet this high on its edge over the road (item 269: walaby's photos, cars over the metro cut's lip); a look's "cut_parapet" says its own, 0 none
const PARAPET_THICK := 0.3
const CROSS_CLEAR := 3.0    # and none within this of a road's paved edge where it crosses over the cut (item 208: the parapet stood 1 m proud across the street and the south bridge's deck over the metro cut)
const STATION_CLEAR := 40.0  # no parapet this near (metres across the land) a line's station: its platforms' ramps meet the cut's edge there (item 204); a look's "station_clear" says its own
const KERB_GAP := 8.0       # metres past the widest way at a meeting place that no kerb has a shape (Ada's J8)
const KERB_FOOT := 0.4      # a kerb's solid reaches this far below the road (it meets the land however the land lies)
const NEAREST := 20.0       # places of a run should be at least this far apart...
const FURTHEST := 150.0     # ...at most this far...
const SHARPEST := 20.0      # ...and bend no more than this many degrees at one place

var city: Node
var list: Array = []                 # each way: {index, name, kind, lanes, median, speed, rank, one_way, closed, width, keys, segs}
var place: Dictionary = {}           # a made key -> where it is (y is NAN until somebody asks: see pos())
var given: Dictionary = {}           # a made key -> the height the map gives the road there
var edges: Dictionary = {}           # a stretch (city._road_key) -> its number in the lists below
var into: Dictionary = {}            # a junction -> the junctions a one-way stretch comes in from (they are not in city.roads[junction])
var joins: Dictionary = {}           # a ramp's named join (city._road_key) -> {from, to, way, onto, place, side} (item 707: in city.roads for traffic, not a stretch, not an arm)
var joined: Dictionary = {}          # a junction at either end of a named join -> true (so arms() looks only there)
var seg: Array = []                  # stretch -> PackedFloat32Array [ax, az, bx, bz, height at a, at b (NAN until asked), half the levelled width, 1 if a deck, how much its pull on the land counts]
var seg_keys: Array = []             # stretch -> [key a, key b], in the order of the run
var seg_way := PackedInt32Array()    # stretch -> which way
var seg_at := PackedInt32Array()     # stretch -> which place of its way it starts at
var in_cell: Dictionary = {}         # square -> PackedInt32Array: the stretches whose middle line crosses it
var near: Dictionary = {}            # square -> true: a way may shape the land here
var shut: Dictionary = {}            # item 837: a stretch (Vector4i a, b, both directions) of a way the map says is "traffic": false -> true; everyday cars keep off it, the player and police do not ask
var faults: Array = []               # what is wrong with the map's ways, in words
var _grid: Dictionary = {}           # square -> its stretches by 10 m bucket (made when first asked for)
var _material: StandardMaterial3D
var _rail_materials: Dictionary = {}     # "metal|rough" -> the swept rails' material (item 236)
var _pattern_material: ShaderMaterial    # the looks' patterns (setts, slabs, a rough kerb's blocks): core/ways_pattern.gdshader
const PATTERNS := {"setts": 1, "slabs": 2, "blocks": 3, "chips": 4}
var _looks = null                    # kind -> what it wears (look_of)
var kerb_gap := true                 # no kerb shapes near where ways or streets meet (Ada's J8; tools/kerbs.gd turns it off to show its check fails)
var kerb_solid := true               # kerbs and pavements are solid (tools/kerbs.gd turns it off to show its checks fail)
var kerb_grind_marks := true         # kerbs' lips marked as edges a board grinds (tools/kerbs.gd --kerbs-nogrind turns it off to show its check fails)
var kerb_clear := true               # no kerb shape where it would stand on another way's paving (tools/way_traffic.gd turns it off to show its check fails)
var cut_junctions := true            # Ada's J1: a kerb or pavement is cut where it would lie in another road's carriageway (--tighten-uncut turns it off to show the finder fails)
var things_clear := not OS.get_cmdline_user_args().has("--things-in-roads")      # no lamp or street thing along a way where it would stand in a street's or another way's carriageway (where an avenue crosses a corner of the squares, its lamps stood in the streets' lanes and stopped the cars turning there; --things-in-roads puts them back, for tools/junction_traffic.gd to fail on)
var keep_drawn := false              # build() keeps what it drew that is not carriageway in `drawn` (tools/tighten.gd reads it)
var keep_piers := false              # build() keeps each pier column it stands in `piers_made` (tools/piers.gd reads it)
var piers_left: Array = []           # ...and each bent it planned and could not stand: {at, own, name, why}
var piers_made: Array = []           # each {at (its foot's middle, in the world, on the land), top, bottom, size: Vector2(across, along), side, along: Vector3, own, name, cap}
var deck_grass := OS.get_cmdline_user_args().has("--bridgeedges-break=grass")      # true: a look's verge lies on its decks too, and tools/bridge_edges.gd must FAIL
var deck_barrier_gaps := OS.get_cmdline_user_args().has("--bridgeedges-break=gaps")     # (a made fault: the kerb barriers' solids every 4 m of each stretch, holes at its joints, as first built)
var deck_barrier_seams := OS.get_cmdline_user_args().has("--bridges-break=seams")     # (a made fault: those rails' solids as square boxes end to end, as first built: a car scraping along catches on a joint)
var rail_seams := OS.get_cmdline_user_args().has("--scrape-break=seams")      # (a made fault: every other rail's solids as square boxes end to end, as they were: tools/rail_scrape.gd must FAIL)
var deck_barrier_ends := OS.get_cmdline_user_args().has("--bridgeedges-break=ends")     # (a made fault: those solids kept upright to a bridge's end, over a rail turned down into the deck)
var rail_bridges := not OS.get_cmdline_user_args().has("--railbridge-break=bare")   # false: a rail deck is the bare slab again, no piers or parapets (tools/rail_bridge.gd must FAIL; item 364)
var piers_clear := not OS.get_cmdline_user_args().has("--piers-break=lanes")   # false: piers stand where the look puts them, roads below or not (tools/piers.gd must FAIL)
var drawn: Array = []                # each {what ("kerb" or "line"), own, name, points: PackedVector3Array (in the world: a kerb piece's four corners and its middle, a dash's ends and middle)}
var fit_rails := true                # the bridge rule, B6 to B8: rails fitted, carried on, never missing (--tighten-make=unfit turns it off to show the finder fails)
var carry_rails := true              # B7: a deck's rail carries on along its approaches (--tighten-make=uncarried turns it off to show the finder fails)
var junctions = null                # core/junctions.gd, made once (junction_records()): the stretches are drawn from join to join, and the junction draws the ground between (Iteration 159, N5 to N7)
var draw_junctions := not OS.get_cmdline_user_args().has("--junctions-undrawn")   # (--junctions-undrawn: every stretch to the middle as before, for the finder to fail on)
var junction_paint := not _made("nopaint")   # N8: the junctions' crossings and waiting lines (--tighten-make=nopaint leaves them out: the finder's "crossings" must come back)
var slot_lamps := not _made("noslots")        # N9: a lamp in each corner slot of a drawn junction (--tighten-make=noslots: none, and the finder's "slot_lamps" must fail)
var keep_out := not _made("nokeepout")        # N9's keep-out: nothing along a stretch, nor of a block's, within a drawn junction's ground and KEEP_OUT more (--tighten-make=nokeepout: the finder's "kept_out" must fail)
const KEEP_OUT := 0.5
const SLOT_LAMP_DEG := 60.0       # a corner slot gets a lamp only where its two arms are this far apart or more
var corner_pieces := not _made("nocorners")   # (the junctions' corner kerbs and pavements left out: the finder's corner gaps must come back)
var join_short := 0.1 if _made("short") else 0.0   # (every stretch drawn this much short of its join: the finder's join must fail)
var dressed_corners := not _made("undressed")  # (item 80, second pass: a junction's arm wears its stretch's district look, look_name_at; --tighten-make=undressed: the kind's own, and Stanehollow's corners end in mid-air again)
var sweep_rails := not _made("unswept")      # (item 236: a street thing with a "sweep" is drawn as one run along its way, _sweep_rail; --tighten-make=unswept: as 4 m pieces again)
var sweep_gap := 0.5 if _made("sweepgap") else 0.0   # (each swept piece drawn this much short at both ends: tools/rail_look.gd's "joined" must fail)
var keep_sweeps := false             # build() keeps each swept run's piece in `sweeps_made` (tools/rail_look.gd reads it)
var sweeps_made: Array = []          # each {id, a, b (its ends, in the world: the profile's origin), drop_a, drop_b (how far each end is turned down), samples}
var drop_way_ends := not _made("wayend")      # (item 80, second pass: a stretch's kerb comes down to the road where nothing kerbed carries it on, _bare_end; --tighten-make=wayend: it stops at full height, and must be found)
var drop_bare_ends := not _made("kerbstop")   # (item 80: a junction's corner kerb comes down to a street with no pavement beside it; --tighten-make=kerbstop: it ends there in mid-air, and must be found)
var no_ramps := _made("noramps")     # (--tighten-make=noramps: a town road's kerbs run on at full height past its crossings, for tools/oxgate_corners.gd to find)
var corner_backs := _made("cornerback")   # (a corner's pavement shows its back again, as it did: tools/oxgate_downtown.gd must see it)
var ring_corners := _made("overlap")   # (a junction paves its street corners where a block's pavement ring already does: the finder's overlap must be found)
var _junctions_in: Dictionary = {}   # square -> the drawn records whose place lies in it
var _clip_from: Dictionary = {}      # a stretch (city._road_key) past an arm's first one -> [the key it is taken from, metres]: where the junction's ground reaches on into it
var corner_keeps_height := not _made("cornerpull")   # item 12: a place with a height is a corner of the squares only if the corner is at that height (--tighten-make=cornerpull: taken as the corner whatever its height, as before, for --ways' "places" to fail)
const HEIGHT_JOIN := 0.05            # ...this near it (the tolerance two runs' heights for one place already have)
var cut_into_land := not OS.get_cmdline_user_args().has("--trench-break=deck")     # a cut's stretches lie in the land (tools/trench.gd's made fault makes them decks again)
var cut_walls := not OS.get_cmdline_user_args().has("--trench-break=walls")        # a cut has its walls (tools/trench.gd's made fault leaves them out)
var cut_parapets := not OS.get_cmdline_user_args().has("--trench-break=parapet")   # and a parapet on them (item 269; tools/trench.gd's made fault leaves it out)
var cross_gaps := not OS.get_cmdline_user_args().has("--bridges-break=parapet")      # and a gap in it where a road crosses over (item 208; the bridges check's made fault leaves the gap out)
var mouth_walls := OS.get_cmdline_user_args().has("--mouth-break=walls")           # a road cut's walls stand in a junction's mouth too (item 602's made fault: the wall comes back on the service road)
var cut_seg: Dictionary = {}         # stretch -> true: it lies in a cut
# Item 28 (Windows 49: "A thin green line across the whole road marks where the deck meets the
# bank: the grass shows through"): a deck's paving is drawn LIFT above its road, as a way on the
# land is drawn LIFT above the land, so the two meet at a deck's end with no step, and the land
# (held at the road's height round the approach's end) lies under the deck's top, never level with
# it. Its solid stays at the road's height, as the land's does. --tighten-make=decklow draws the
# deck at its road's height again, for --tighten's "deck_ends" to fail; =deckhigh half as high again (for --helland=bridge).
var deck_lift := 0.0 if _made("decklow") else LIFT * 1.5 if _made("deckhigh") else LIFT
var pier_lift := deck_lift - (0.01 if _made("piergap") else 0.0)   # (--tighten-make=piergap: every pier 1 cm short of its deck, tools/piers.gd must fail)
static var deck_ceiling := not _made("deckland")   # the land held under a deck's road (_under_decks; --tighten-make=deckland: not)
var _approaches: Dictionary = {}     # stretch -> approach()
var _mouth_sides := {}               # short, undrawn junction -> side of the continuing way that opens
var _spans: Dictionary = {}          # a stretch's two keys -> mouth_span()
const APPROACH_MIN := 8.0           # a deck's rail carries on at least this far off the deck (the bridge rule, B7)
const LAMP_REACH := 10.0             # a lamp's height and a little: none stands where a line's deck is lower than this over its foot (L10)
const WAY_LAMP_REACH := 12.0         # a way's lamp, its arm and a little: none stands where another way's carriageway is lower than this over its foot (item 159)
var lamps_under_ways := not OS.get_cmdline_user_args().has("--lanes-break=lamps")   # (false: the lamps under a crossing way's deck stand again, and tools/lanes.gd must FAIL)
const THING_CLEAR := 1.0           # a lamp or street thing along a way stands at least this far from another road's carriageway
const CUT_STEP := 1.0                # a kerb is looked at this often along its piece for the cut...
const CUT_TRUE := 0.25               # ...and the cut found to this
const DROP := 1.5                    # a kerb cut short comes down to the road over this (J4)
const CORNER_MOST := 150.0           # a corner point is never further than this along an arm (J3)
const BEND_SHORT := 40.0             # a closed way's junction whose arm's first stretch is shorter than this (the circle) is not drawn from its record yet (_drawable)


var _slips := {}                     # junction key -> through way at a slip junction

func setup(c: Node, defs) -> void:
	city = c
	_ring_keys = {}                  # (item 647: made again from this map's ways when first asked)
	_shape_seg = seg
	if lines_road and defs is Array:
		defs = defs + _lines_as_ways(city.map.get("lines", []))
	if not defs is Array:
		_lay_lines(city.map.get("lines", []))
		return
	var cs: float = city.cell_size
	var found: Dictionary = {}       # a metre of the map -> the made keys there
	var runs: Array = []
	var shared: Dictionary = {}
	var named: Array = []            # [the way's number, its "joins"] (item 707: linked once every way is read)
	joins = {}
	joined = {}
	for d in defs:
		if not d is Dictionary or not d.get("run") is Array or d["run"].size() < 2:
			faults.append("a way with no run of two places or more")
			continue
		var lanes := maxi(1, int(d.get("lanes", 2)))
		var wide := LANE
		if d.has("lane_width"):
			if _valid_width(d["lane_width"]) and d["lane_width"] > 0:
				wide = float(d["lane_width"])
			else:
				push_warning("Ways: %s has an invalid lane_width, using %s m." % [d.get("name", list.size()), LANE])
		var median := maxf(0.0, float(d.get("median", 0.0)))
		var parking := maxf(0.0, float(d.get("parking", 0.0)))    # (item 285: a lane of parking bays each side, outside the driving lanes)
		var w := {
			"index": list.size(), "name": str(d.get("name", "way %d" % list.size())), "kind": str(d.get("kind", "")),
			"lanes": lanes, "median": median, "speed": maxf(1.0, float(d.get("speed", city.map.get("road_speed", 9.0)))),
			"rank": maxi(1, int(d.get("rank", 1))), "one_way": bool(d.get("one_way", false)), "closed": bool(d.get("closed", false)),
			"width": lanes * wide + median + 2.0 * parking, "parking": parking, "keys": [], "segs": PackedInt32Array(),
			"lane_width": wide,
			"look": d.get("look", ""),        # (item 282: a look of its own, over its district's: core/districts.gd look_name())
		}
		if d.has("shoulder"):
			if _valid_width(d["shoulder"]) and d["shoulder"] >= 0:
				w["shoulder"] = float(d["shoulder"])
			else:
				push_warning("Ways: %s has an invalid shoulder, using the look's default." % w["name"])
		var keys: Array = []
		var high: Array = []
		# A sampled run lists the surveyed indices separately. As with a ramp's
		# shape, its intermediate keys must never snap to nearby roads.
		var survey := PackedInt32Array(d.get("survey", []))
		for p in d["run"]:
			if not p is Array or p.size() < 2:
				faults.append("%s: a place that is not [x, z] or [x, z, y]" % w["name"])
				continue
			var key: Vector2i
			if not survey.is_empty() and not survey.has(keys.size()):
				key = Vector2i(place.size(), ROW)
				place[key] = Vector3(p[0], NAN, p[1])
			else:
				key = _key_at(float(p[0]), float(p[1]), found, float(p[2]) if p.size() >= 3 else NAN)
			if p.size() >= 3 and key.y == ROW:
				if not given.has(key):
					given[key] = float(p[2])
				elif absf(float(given[key]) - float(p[2])) > 0.05:
					faults.append("%s: its height at (%.1f, %.1f) is %.2f, and another run says %.2f there" % [w["name"], float(p[0]), float(p[1]), float(p[2]), float(given[key])])
			keys.append(key)
			high.append(p.size() >= 3)
		if w["closed"] and keys.size() > 2:
			keys.append(keys[0])
			high.append(high[0])
		w["keys"] = keys
		for key in keys:
			shared[key] = int(shared.get(key, 0)) + 1
		for i in d.get("slip_junctions", []):
			if int(i) >= 0 and int(i) < keys.size():
				_slips[keys[int(i)]] = w["index"]
		list.append(w)
		if d.has("joins"):
			named.append([w["index"], d["joins"]])
		var cut_spans: Array = []        # [first, last] place numbers of the run that lie in a cut
		var cut_def = d.get("cut", false)
		if cut_def is bool and cut_def:
			cut_spans.append([0, keys.size()])
		elif cut_def is Array:
			for span in cut_def:
				if span is Array and span.size() == 2:
					cut_spans.append([int(span[0]), int(span[1])])
				else:
					faults.append("%s: a cut that is not [first place, last place]" % w["name"])
		runs.append([w, high, cut_spans, d])

	# Allocate the map's places first. Curve samples must never renumber another road
	# or be mistaken for a meeting by the metre-wide junction search.
	for run in runs:
		var w: Dictionary = run[0]
		var high: Array = run[1]
		var cut_spans: Array = run[2]
		var d: Dictionary = run[3]
		var keys: Array = w["keys"]
		w["places"] = keys
		if d.has("survey") or d.has("crossing"):
			w["sampled"] = true
			if d.has("crossing"):
				w["crossing"] = float(d["crossing"])
			w["stations"] = [0.0]
			for i in keys.size() - 1:
				w["stations"].append(float(w["stations"][-1]) + flat(keys[i]).distance_to(flat(keys[i + 1])))
			if d.has("bay_marks"):
				w["bay_marks"] = d["bay_marks"]
		var spans: Array = []
		if w["kind"] == "ramp" and not w["closed"] and keys.size() > 2 and not "--break=straight" in OS.get_cmdline_user_args():
			spans = _ramp_shape(w, d, shared) if d.has("shape") else _round_ramp(w, high, shared)
			keys = w["keys"]
			w["spans"] = spans
		var no_cars: bool = not bool(d.get("traffic", true)) and not OS.get_cmdline_user_args().has("--notraffic-old")
		w["traffic"] = not no_cars      # (item 837, run 2: core/far_crowd.gd leaves such a way out of its far lanes)
		for n in keys.size() - 1:
			var a: Vector2i = keys[n]
			var b: Vector2i = keys[n + 1]
			if a == b:
				faults.append("%s: places %d and %d are within a metre of each other" % [w["name"], n, n + 1])
				continue
			var edge: Vector4i = city._road_key(a, b)
			if edges.has(edge):
				faults.append("%s: the stretch from place %d is already a stretch of %s" % [w["name"], n, list[seg_way[edges[edge]]]["name"]])
				continue
			var pa := flat(a)
			var pb := flat(b)
			var id := seg.size()
			edges[edge] = id
			var original: int = n if spans.is_empty() else spans[n]
			var raised: bool = high[original] and high[original + 1]
			var in_cut: bool = cut_into_land and raised and cut_spans.any(func(c): return original >= int(c[0]) and original + 1 <= int(c[1]))
			if in_cut:
				cut_seg[id] = true
			seg.append(PackedFloat32Array([pa.x, pa.y, pb.x, pb.y, NAN, NAN, w["width"] * 0.5 + outside_of(w, str(w["kind"])) + LEVEL, 1.0 if raised and not in_cut else 0.0, pow(OUTRANKS, mini(int(w["rank"]), 4) - 1),
					CUT_BANK if in_cut else BLEND]))
			if w.has("stations") and not (raised and not in_cut):
				# The portal flags precede the identity of a sampled ramp.
				seg[id].append(0.0)
				seg[id].append(float(w["index"]))
			seg_keys.append([a, b])
			seg_way.append(w["index"])
			seg_at.append(n)
			w["segs"].append(id)
			_join(a, b, w["one_way"])
			if no_cars:
				shut[Vector4i(a.x, a.y, b.x, b.y)] = true
				shut[Vector4i(b.x, b.y, a.x, a.y)] = true
			city._ranks[edge] = {"rank": w["rank"], "speed": w["speed"]}
			# Which squares its middle line crosses, and which it may shape the land of.
			var reach: float = seg[id][6] + BLEND
			var lo := Vector2i(roundi((minf(pa.x, pb.x) - reach) / cs), roundi((minf(pa.y, pb.y) - reach) / cs))
			var hi := Vector2i(roundi((maxf(pa.x, pb.x) + reach) / cs), roundi((maxf(pa.y, pb.y) + reach) / cs))
			for j in range(lo.y, hi.y + 1):
				for i in range(lo.x, hi.x + 1):
					var k := Vector2i(i, j)
					near[k] = true
					var cut := _clip(pa, pb, k)
					if cut.x <= cut.y:
						if not in_cell.has(k):
							in_cell[k] = PackedInt32Array()
						in_cell[k].append(id)
	_link_joins(named)
	_lay_lines(city.map.get("lines", []))


# A shaped ramp has one list of intermediate [x,z,y] samples per surveyed
# stretch. Only its places may join another way. The grade is also used on
# land, where a place with a design height need not be a bridge.
func _ramp_shape(w: Dictionary, d: Dictionary, shared: Dictionary) -> Array:
	var keys: Array = w["places"]
	var shape: Array = d["shape"]
	var grade: Array = d["grade"]
	if shape.size() != keys.size() - 1 or grade.size() != keys.size():
		faults.append("%s: wrong number of ramp spans or heights" % w["name"])
		return []
	var path: Array = [keys[0]]
	var stations: Array = [0.0]
	var spans: Array = []
	for i in keys.size() - 1:
		var end: Vector2i = keys[i + 1]
		for q: Array in shape[i]:
			var key := Vector2i(place.size(), ROW)
			place[key] = Vector3(q[0], q[2], q[1])
			given[key] = q[2]
			path.append(key)
		if i + 1 < keys.size() - 1 and shared[end] == 1 and end.y == ROW and not city.roads.has(end):
			given[end] = grade[i + 1]
		path.append(end)
		while spans.size() < path.size() - 1:
			var n := spans.size()
			stations.append(float(stations[-1]) + flat(path[n]).distance_to(flat(path[n + 1])))
			spans.append(i)
	w["keys"] = path
	w["stations"] = stations
	w["shaped"] = true
	return spans


# Round an isolated corner with a quadratic tangent to both chords. Keep a straight
# nose at either end and leave room for the next corner. The same parameter eases
# the rise, so even a straight climb can need more than one piece.
func _round_ramp(w: Dictionary, high: Array, shared: Dictionary) -> Array:
	var source: Array = w["keys"]
	var points: Array = []
	for key: Vector2i in source:
		points.append(city.corner_pos(key))
	var path: Array = [source[0]]
	var spans: Array = []
	var stations: Array = [0.0]
	var distance := 0.0
	for i in range(1, source.size() - 1):
		var a: Vector3 = points[i - 1]
		var b: Vector3 = points[i]
		var c: Vector3 = points[i + 1]
		var before := Vector2(b.x - a.x, b.z - a.z)
		var after := Vector2(c.x - b.x, c.z - b.z)
		var first := before.length()
		var last := after.length()
		var turn := absf(before.angle_to(after))
		var grade_in := (b.y - a.y) / maxf(0.01, first)
		var grade_out := (c.y - b.y) / maxf(0.01, last)
		var change := absf(grade_out - grade_in)
		var key: Vector2i = source[i]
		var pieces := ceili(maxf(rad_to_deg(turn) / 1.2, change / 0.004))
		if pieces <= 1 or shared[key] > 1 or city.roads.has(key) or minf(first, last) < 0.01:
			path.append(key)
			spans.append(i - 1)
			distance += first
			stations.append(distance)
			continue
		# Limit the cut across the corner to 1.5 m and the reach along either
		# chord to less than half its length. The middle keeps the old key.
		var reach := minf(0.46 * minf(first, last), 3.0 / maxf(0.001, sin(turn * 0.5)))
		var left := b.lerp(a, reach / first)
		var right := b.lerp(c, reach / last)
		# At a bank the deck must meet the land at its original height.
		# Ease on the deck side only, matching both slopes and the rise.
		var bank: bool = high[i] and high[i - 1] != high[i + 1]
		if bank:
			pieces = maxi(pieces, ceili(8.0 * change / 0.004))
		pieces += pieces % 2
		for j in pieces + 1:
			var t := float(j) / pieces
			var p := left.lerp(b, t).lerp(b.lerp(right, t), t)
			if bank:
				var u := 2.0 * t - 1.0
				var grade := grade_in if u < 0.0 else grade_out
				var v := absf(u)
				if (u < 0.0) == high[i - 1]:
					var other := grade_out if u < 0.0 else grade_in
					grade = lerpf(other, grade, v * (2.0 - v))
				p.y = b.y + reach * u * grade
			# An isolated point snapped to a square corner cannot move that corner.
			var sample := key if j * 2 == pieces and key.y == ROW else Vector2i(place.size(), ROW)
			place[sample] = p
			if high[i]:
				given[sample] = p.y
			path.append(sample)
			spans.append(i - 1 if j * 2 <= pieces else i)
			stations.append(distance + first + (2.0 * t - 1.0) * reach)
		distance += first
	path.append(source[-1])
	spans.append(source.size() - 2)
	stations.append(distance + Vector2(points[-2].x, points[-2].z).distance_to(Vector2(points[-1].x, points[-1].z)))
	w["keys"] = path
	w["stations"] = stations
	return spans


# A ramp's named joins (item 707; the form is in this file's notes at the top): each end
# linked, one way, to the motorway's place it names, in city.roads only. Linked after every
# way is read, as a ramp may come before its motorway in the file. What cannot be found is a
# fault; where the end lies is tools/check_ways.py's to judge.
func _link_joins(named: Array) -> void:
	var by_name: Dictionary = {}
	for w: Dictionary in list:
		by_name[w["name"]] = w
	for entry: Array in named:
		var ramp: Dictionary = list[entry[0]]
		if not entry[1] is Array:
			faults.append("%s: \"joins\" is not a list" % ramp["name"])
			continue
		for j in entry[1]:
			if not j is Dictionary:
				faults.append("%s: a join that is not {end, way, place, side}" % ramp["name"])
				continue
			var end := str(j.get("end", ""))
			var onto = by_name.get(str(j.get("way", "")))
			var at = j.get("place")
			var side := str(j.get("side", ""))
			var keys: Array = ramp["keys"]
			if ramp["closed"] or not end in ["first", "last"]:
				faults.append("%s: a join's end is \"%s\": \"first\" or \"last\" of a way that is not closed" % [ramp["name"], end])
				continue
			if onto == null:
				faults.append("%s: its %s place joins \"%s\", which is no way of this map" % [ramp["name"], end, str(j.get("way", ""))])
				continue
			if not (at is float or at is int) or int(at) != at or int(at) < 0 or int(at) >= (onto["keys"] as Array).size() - (1 if onto["closed"] else 0):
				faults.append("%s: its %s place joins %s at place %s, which it has not" % [ramp["name"], end, onto["name"], str(at)])
				continue
			if not side in ["right", "left"]:
				faults.append("%s: its %s place's join to %s is on side \"%s\": \"right\" or \"left\"" % [ramp["name"], end, onto["name"], side])
				continue
			var there: Vector2i = onto["keys"][int(at)]
			var mine: Vector2i = keys[0] if end == "first" else keys[keys.size() - 1]
			var from: Vector2i = there if end == "first" else mine
			var to: Vector2i = mine if end == "first" else there
			var edge: Vector4i = city._road_key(from, to)
			if from == to or edges.has(edge) or joins.has(edge):
				faults.append("%s: its %s place already meets %s at place %d" % [ramp["name"], end, onto["name"], int(at)])
				continue
			for key in [from, to]:
				if not city.roads.has(key):
					city.roads[key] = []
			city.roads[from].append(to)
			joins[edge] = {"from": from, "to": to, "way": ramp["index"], "onto": onto["index"], "place": int(at), "side": side}
			joined[from] = true
			joined[to] = true
			city._ranks[edge] = {"rank": ramp["rank"], "speed": ramp["speed"]}      # (its speed is the ramp's: road_speed())


## Is the road from a to b a ramp's named join (item 707), not a stretch of any way?
func is_join(a: Vector2i, b: Vector2i) -> bool:
	return joined.has(a) and joins.has(city._road_key(a, b))


## How far right of a ramp's named join, from a to b, the middle of a car's lane is, `t` of the
## way along it (0 at a, 1 at b), measured square to the join: from the motorway's outer lane on
## the join's side at its place to the middle of the ramp's own lane at its end. The join is the
## lane change itself; a car on it never heads for the motorway's middle line, where its place
## lies (item 707). 0 on a road that is no join.
func join_lane(a: Vector2i, b: Vector2i, t: float) -> float:
	var j = joins.get(city._road_key(a, b))
	if j == null:
		return 0.0
	var ramp: Dictionary = list[j["way"]]
	var mw: Dictionary = list[j["onto"]]
	var d := (flat(b) - flat(a)).normalized()
	var across := Vector2(-d.y, d.x)                 # right of a to b (x east, y south: traffic keeps right)
	var mk: Array = mw["keys"]
	var pl: int = j["place"]
	var before: Vector2i = mk[pl - 1] if pl > 0 else (mk[mk.size() - 2] if mw["closed"] else mk[pl])
	var after: Vector2i = mk[pl + 1] if pl + 1 < mk.size() else mk[pl]
	var md := (flat(after) - flat(before)).normalized() * (1.0 if j["side"] == "right" else -1.0)
	var at_motor := Vector2(-md.y, md.x).dot(across) * lane_offset(mw, 0)      # lane 0 is the outer lane, beside the shoulder (Codex, 2026-12-20: it was the innermost)
	var rk: Array = ramp["keys"]
	var exit: bool = j["to"] == rk[0]
	var rd := (flat(rk[1]) - flat(rk[0])).normalized() if exit else (flat(rk[rk.size() - 1]) - flat(rk[rk.size() - 2])).normalized()
	var at_ramp := Vector2(-rd.y, rd.x).dot(across) * lane_offset(ramp, 0)
	return lerpf(at_motor, at_ramp, clampf(t, 0.0, 1.0)) if exit else lerpf(at_ramp, at_motor, clampf(t, 0.0, 1.0))


# --- a map's lines: the open and deck stretches (the metro, step L2; DEVLOG, Iteration 228) ---
# M3: a line is never a way. Its stretches borrow a way's geometry (M4: the land pulled to the
# rail's floor, a cut's bank and walls, a deck's slab) and never its membership: they are kept
# in `rail`, after the ways' stretches in what shapes the land (_shape_seg, _shape_grid) and
# nowhere else: not in `seg`, `edges`, `in_cell`, city.roads or the junction records, so
# traffic, the junctions, kerbs, lamps, the far view and the kept city's stamp of a square's
# ways never meet one. (The map's settings that are not places, "lines" among them, are part of
# every kept square's stamp: core/baked.gd.) The under stretches are L3's (core/lines.gd).

var lines = null                     # core/lines.gd, the map's lines read (null: none)
var rail: Array = []                 # each open or deck stretch of a line: {line, at (place n), a, b (Vector3: x, the rail's floor, z), deck, cut, half (the bed's), levelled, ac0, ac1 (across at each end, mitred), look}
var rail_cell: Dictionary = {}       # square -> PackedInt32Array: the rail stretches whose middle line crosses it
var _shape_seg: Array = []           # what shapes the land: `seg` itself, or seg and then the rails' rows (a rail's id there is seg.size() + its number)
var _shape_grid: Dictionary = {}     # square -> _grid's buckets with the rails' ids added (the same array where no rail is near)
var lines_road := OS.get_cmdline_user_args().has("--lines-break=road")   # made fault: the lines laid as ways, into the road graph (tools/lines.gd's "not a road" must FAIL)
var lines_land_off := OS.get_cmdline_user_args().has("--lines-break=land")   # made fault: the land not shaped to the lines (tools/lines.gd's "floor" must FAIL)
const Lines := preload("res://core/lines.gd")
const PORTAL_CAP := 2.0            # item 460: an open stretch's pull on the land stops this short of a portal's headwall
var portal_round := OS.get_cmdline_user_args().has("--portal-clear-break=round")   # made fault: the round end, as before item 460 (tools/portal_clear.gd's bore must FAIL)
const RAIL_PULL := 1.0 / OUTRANKS   # a rail's pull on the land counts for less than any way's: where a road on the land
                                     # meets a line's trench (the map's fault: it should cross on a deck the trench's
                                     # whole width), the road keeps its ground and the bed is buried there, not the road
                                     # cut away under a car (region.json's south_bridge, Iteration 241)


func _read_lines(recs) -> void:
	if lines != null or not recs is Array or recs.is_empty():
		return
	lines = Lines.new()
	lines.setup(recs, Mods.data_by_id("lines"))
	for f: String in lines.faults:
		faults.append("lines: " + f)


## The made fault: each line's open and deck stretches as a way of kind "rail".
func _lines_as_ways(recs) -> Array:
	_read_lines(recs)
	var out: Array = []
	if lines == null:
		return out
	for name: String in lines.list:
		var line: Dictionary = lines.list[name]
		for span: Array in line["lie"]:
			if span[0] == "under":
				continue
			var run: Array = []
			for n in range(int(span[1]), int(span[2]) + 1):
				var p: Vector3 = line["run"][n]
				run.append([p.x, p.z, p.y])
			out.append({"name": "%s_%d" % [name, span[1]], "kind": "rail", "run": run, "lanes": 2, "speed": 20})
	return out


func _lay_lines(recs) -> void:
	if lines_road:
		return                           # (the made fault laid them as ways)
	_read_lines(recs)
	if lines == null or lines.list.is_empty():
		return
	_shape_seg = seg.duplicate()       # (its own array from here: the ways' rows, then the rails')
	var cs: float = city.cell_size
	for name: String in lines.list:
		var line: Dictionary = lines.list[name]
		var form: Dictionary = line["form"]
		var half := float(form["box"]["inside_width"]) * 0.5
		var look: Dictionary = form.get("look", {}) if form.get("look") is Dictionary else {}
		var run: PackedVector3Array = line["run"]
		var edges_flat := flat_strip(run, 1.0, false)      # (across at each place, mitred: [left, right])
		var lie: Array = line["lie"]
		for si in lie.size():
			var span: Array = lie[si]
			if span[0] == "under":
				continue
			var deck: bool = span[0] == "deck"
			for n in range(int(span[1]), int(span[2])):
				var a: Vector3 = run[n]
				var b: Vector3 = run[n + 1]
				# Item 460: an open stretch's end at a portal is square, not round: its pull stops PORTAL_CAP short
				# of the headwall (inside the portal's hole), so the land over the buried box is never dug out.
				var cap := 0
				var sa := a
				var sb := b
				if not deck and not portal_round:
					if n == int(span[1]) and si > 0 and lie[si - 1][0] == "under":
						cap |= 1
						sa = a.move_toward(b, PORTAL_CAP)
					if n + 1 == int(span[2]) and si + 1 < lie.size() and lie[si + 1][0] == "under":
						cap |= 2
						sb = b.move_toward(a, PORTAL_CAP)
				# Open: in a cut where the land stands over the floor anywhere along it (a bank of
				# CUT_BANK and walls), else on the land or a bank (BLEND), as a way is.
				var cut := false
				if not deck:
					for t: float in [0.0, 0.5, 1.0]:
						var q := a.lerp(b, t)
						if city.base_height(q.x, q.z) - q.y >= WALL_LEAST:
							cut = true
				var r := rail.size()
				var ac0: Vector3 = (edges_flat[n][1] - edges_flat[n][0]) * 0.5
				var ac1: Vector3 = (edges_flat[n + 1][1] - edges_flat[n + 1][0]) * 0.5
				rail.append({"line": name, "at": n, "a": a, "b": b, "deck": deck, "cut": cut, "half": half, "levelled": half + LEVEL,
					"ac0": ac0, "ac1": ac1, "look": look})
				_shape_seg.append(PackedFloat32Array([sa.x, sa.z, sb.x, sb.z, sa.y, sb.y, half + LEVEL, 1.0 if deck else 0.0, RAIL_PULL,
						CUT_BANK if cut else BLEND, cap]))
				var pa := Vector2(a.x, a.z)
				var pb := Vector2(b.x, b.z)
				var reach := half + LEVEL + BLEND
				var lo := Vector2i(roundi((minf(pa.x, pb.x) - reach) / cs), roundi((minf(pa.y, pb.y) - reach) / cs))
				var hi := Vector2i(roundi((maxf(pa.x, pb.x) + reach) / cs), roundi((maxf(pa.y, pb.y) + reach) / cs))
				for j in range(lo.y, hi.y + 1):
					for i in range(lo.x, hi.x + 1):
						var k := Vector2i(i, j)
						near[k] = true
						var c := _clip(pa, pb, k)
						if c.x <= c.y:
							if not rail_cell.has(k):
								rail_cell[k] = PackedInt32Array()
							rail_cell[k].append(r)


## The rail pieces whose middle line lies in a square (as strips() for a way's): each {rail
## (its number), line (two places, the rail's floor), across, t, deck, cut, half, levelled}.
func rail_strips(k: Vector2i) -> Array:
	var out: Array = []
	for r in rail_cell.get(k, PackedInt32Array()):
		var e: Dictionary = rail[r]
		var a := Vector2(e["a"].x, e["a"].z)
		var b := Vector2(e["b"].x, e["b"].z)
		var c := _clip(a, b, k)
		if c.y - c.x < 0.000001:
			continue
		var mid := a.lerp(b, (c.x + c.y) * 0.5)
		if Vector2i(roundi(mid.x / city.cell_size), roundi(mid.y / city.cell_size)) != k:
			continue
		var line := PackedVector3Array([e["a"].lerp(e["b"], c.x), e["a"].lerp(e["b"], c.y)])
		var across := PackedVector3Array([e["ac0"].lerp(e["ac1"], c.x), e["ac0"].lerp(e["ac1"], c.y)])
		out.append({"rail": r, "name": e["line"], "line": line, "across": across, "t": [c.x, c.y], "deck": e["deck"], "cut": e["cut"],
			"half": e["half"], "levelled": e["levelled"], "look": e["look"]})
	return out


## One rail piece into a square's job: the bed, the rails, a deck's slab (solid, in WayDecks)
## and a cut's walls (in WayWalls), as a way's are made.
func _build_rail(job: Dictionary, p: Dictionary) -> void:
	var root: Node3D = job["root"]
	var off: Vector3 = job["off"]
	var mesh: Dictionary = job["mesh"]
	var look: Dictionary = p["look"]
	var line: PackedVector3Array = p["line"]
	var across: PackedVector3Array = p["across"]
	var deck: bool = p["deck"]
	var half: float = p["half"]
	var len := Vector2(line[1].x - line[0].x, line[1].z - line[0].z).length()
	var steps := 1 if deck else maxi(1, ceili(len / STRIP_STEP))
	var st: Array = []
	for n in steps + 1:
		var t := float(n) / steps
		var mid := line[0].lerp(line[1], t)
		mid.y += deck_lift if deck else LIFT
		st.append([mid - off, across[0].lerp(across[1], t), t * len])
	var form: Dictionary = lines.list[p["name"]]["form"] if lines != null and lines.list.has(p["name"]) else {}
	var bed_col := Color.from_string(str(look.get("bed_color", "#57524a")), Color.DIM_GRAY)
	_ribbon(mesh, st, -half, half, 0.0, bed_col, 0.0, len)
	var rail_col := Color.from_string(str(look.get("rail_color", "#6f6e6a")), Color.GRAY)
	var gauge := float(form.get("track_gauge", 1.435))
	var apart := float(form.get("track_apart", 3.6))
	var tracks := int(form.get("tracks", 2))
	for tr in tracks:
		var c := (tr - (tracks - 1) * 0.5) * apart
		for g: float in [-0.5, 0.5]:
			_ribbon(mesh, st, c + g * gauge - 0.04, c + g * gauge + 0.04, 0.015, rail_col, 0.0, len)
	if deck:
		var deck_col := Color.from_string(str(look.get("deck_color", "#4a4a4c")), Color.DIM_GRAY)
		var depth := float(form.get("deck_depth", DECK_THICK))
		var corners := PackedVector3Array()
		for n in 2:
			for s in [-1.0, 1.0]:
				corners.append(st[n * (st.size() - 1)][0] + st[n * (st.size() - 1)][1] * half * s)
		var under := Vector3.DOWN * depth
		_quad(mesh, corners[1] + under, corners[0] + under, corners[3] + under, corners[2] + under, deck_col, Vector3.DOWN)
		_quad(mesh, corners[0] + under, corners[0], corners[2] + under, corners[2], deck_col, -st[0][1])
		_quad(mesh, corners[1], corners[1] + under, corners[3], corners[3] + under, deck_col, st[0][1])
		var decks: StaticBody3D = job["decks"]
		if decks == null:
			decks = StaticBody3D.new()
			decks.name = "WayDecks"
			root.add_child(decks)
			job["decks"] = decks
		var shape := ConvexPolygonShape3D.new()
		var points := PackedVector3Array()
		for c in corners:
			c.y -= deck_lift
			points.append(c)
			points.append(c + under)
		shape.points = points
		var dcs := CollisionShape3D.new()
		dcs.shape = shape
		dcs.set_meta("rail", p["name"])
		decks.add_child(dcs)
		# Item 364 (walaby, 2026-12-09: the branch over the east river "a thin dark strip lying on" the
		# water): a rail deck stands on piers and has a parapet each side, as its look says.
		if rail_bridges and look.get("deck_parapet") is Dictionary:
			_rail_parapets(mesh, decks, st, half, depth, look["deck_parapet"], str(p["name"]))
		if rail_bridges and look.get("piers") is Dictionary:
			_rail_piers(p, look["piers"], half, depth, off, mesh, decks)
	if p["cut"] and cut_walls:
		var wall_col := Color.from_string(str(look.get("wall_color", "#8a877f")), Color.GRAY)
		var crossings: Array = _crossings_over(rail[int(p["rail"])]["a"], rail[int(p["rail"])]["b"], off) if cross_gaps else []
		for s: float in [-1.0, 1.0]:
			for shape in _cut_wall(mesh, st, s, float(p["levelled"]), off, wall_col, (float(look.get("cut_parapet", CUT_PARAPET)) if cut_parapets else 0.0), _stations_near(p["name"], off), float(look.get("station_clear", STATION_CLEAR)), crossings):
				var walls: StaticBody3D = job["walls"]
				if walls == null:
					walls = StaticBody3D.new()
					walls.name = "WayWalls"
					root.add_child(walls)
					job["walls"] = walls
				var wcs := CollisionShape3D.new()
				wcs.shape = shape
				wcs.set_meta("rail", p["name"])
				walls.add_child(wcs)


## Item 364: a rail deck's parapets, one each side on the slab's edge, `height` over the bed and
## `thick` thick, their outer face carried down over the slab's side so the edge reads as a girder.
## Solid: a shape in the deck's own body (outside the trains' sweep: the box's inside_width is the deck).
func _rail_parapets(mesh: Dictionary, body: StaticBody3D, st: Array, half: float, depth: float, spec: Dictionary, line_name: String) -> void:
	var h := float(spec.get("height", 1.0))
	var thick := float(spec.get("thick", 0.35))
	var col := Color.from_string(str(spec.get("color", "#6d6a63")), Color.GRAY)
	var m0: Vector3 = st[0][0]
	var m1: Vector3 = st[st.size() - 1][0]
	var a0: Vector3 = st[0][1]
	var a1: Vector3 = st[st.size() - 1][1]
	var up := Vector3.UP * h
	var down := Vector3.DOWN * depth
	for s: float in [-1.0, 1.0]:
		var in0: Vector3 = m0 + a0 * (half - thick) * s
		var in1: Vector3 = m1 + a1 * (half - thick) * s
		var out0: Vector3 = m0 + a0 * half * s
		var out1: Vector3 = m1 + a1 * half * s
		var side: Vector3 = a0 * s
		_quad(mesh, in0, in1, in0 + up, in1 + up, col, -side)                   # its inner face, to the rails
		_quad(mesh, out0 + down, out1 + down, out0 + up, out1 + up, col, side)  # its outer face, down over the slab
		_quad(mesh, in0 + up, in1 + up, out0 + up, out1 + up, col, Vector3.UP)  # its top
		var shape := ConvexPolygonShape3D.new()
		var pts := PackedVector3Array()
		for c: Vector3 in [in0, in1, out0, out1]:
			pts.append(c - Vector3.UP * deck_lift)
			pts.append(c - Vector3.UP * deck_lift + up)
		shape.points = pts
		var cs := CollisionShape3D.new()
		cs.shape = shape
		cs.set_meta("rail", line_name)
		cs.set_meta("parapet", true)
		body.add_child(cs)


## Item 364: a rail deck's piers, as its look's "piers" says (the same record a way's look has: every,
## size, across, cap, color, min_height, clear, sink, shift). A bent stands every `every` metres along
## the line, counted from the line's start, so each square stands the ones whose place falls in its
## piece whichever builds them; moved along up to `shift` of `every` to keep `clear` of a road below,
## left out where none fits or the deck is under `min_height` over the land there. Each column stands
## on the land or the river's bed, sunk `sink` into it; solid, in the deck's own body.
func _rail_piers(p: Dictionary, spec: Dictionary, half: float, depth: float, off: Vector3, mesh: Dictionary, body: StaticBody3D) -> void:
	if lines == null or not lines.list.has(p["name"]):
		return
	var name := str(p["name"])
	var line: Dictionary = lines.list[name]
	var r: Dictionary = rail[int(p["rail"])]
	var n: int = r["at"]
	var dist: PackedFloat32Array = line["dist"]
	var seg_len := dist[n + 1] - dist[n]
	var d0: float = dist[n] + seg_len * float(p["t"][0])
	var d1: float = dist[n] + seg_len * float(p["t"][1])
	# The deck span this piece is in: a bent is never moved off it.
	var lo := d0
	var hi := d1
	for span: Array in line["lie"]:
		if span[0] == "deck" and n >= int(span[1]) and n < int(span[2]):
			lo = dist[int(span[1])]
			hi = dist[int(span[2])]
	var every := maxf(4.0, float(spec.get("every", 24.0)))
	var size: Array = spec.get("size", [1.4, 1.4]) if spec.get("size") is Array else [1.4, 1.4]
	var hx := float(size[0]) * 0.5
	var hz := float(size[1]) * 0.5
	var across: Array = spec.get("across", [0.0]) if spec.get("across") is Array else [0.0]
	var cap := float(spec.get("cap", 0.0))
	var col := Color.from_string(str(spec.get("color", "#8f8c84")), Color.GRAY)
	var min_h := float(spec.get("min_height", 2.5))
	var clear := float(spec.get("clear", 1.0))
	var sink := float(spec.get("sink", 1.5))
	var reach := float(spec.get("shift", 0.4)) * every
	var near: Dictionary = _carriageways_near(-1, p["line"], half)
	var i := ceili(d0 / every)
	while i * every < d1:
		var nominal := i * every
		i += 1
		var tries: Array = [0.0]
		var o := 2.0
		while o <= reach + 0.001:
			tries.append(o)
			tries.append(-o)
			o += 2.0
		for shift: float in tries:
			var d: float = nominal + shift
			if d < lo + 2.0 or d > hi - 2.0:
				continue
			var at: Vector3 = lines.place_at(name, d)
			var ahead: Vector3 = lines.place_at(name, minf(d + 1.0, line["length"])) - lines.place_at(name, maxf(d - 1.0, 0.0))
			var dir := Vector2(ahead.x, ahead.z).normalized()
			var side2 := Vector2(-dir.y, dir.x)
			var c := Vector2(at.x, at.z)
			var top: float = at.y + deck_lift - depth
			var feet: Array = []
			var ok := true
			for f in across:
				var m: Vector2 = c + side2 * float(f) * half
				var low := INF
				var high := -INF
				for u: float in [-1.0, 0.0, 1.0]:
					for v: float in [-1.0, 0.0, 1.0]:
						var q: Vector2 = m + side2 * u * (hx + clear) + dir * v * (hz + clear)
						var g: float = city.height(q.x, q.y)
						low = minf(low, g)
						high = maxf(high, g)
						if piers_clear and in_carriageway(near, Vector3(q.x, g, q.y)):
							ok = false
				if top - high < min_h:
					ok = false
				if not ok:
					break
				feet.append([m, low])
			if not ok:
				continue
			var side3 := Vector3(side2.x, 0.0, side2.y)
			var along3 := Vector3(dir.x, 0.0, dir.y)
			for foot: Array in feet:
				var m: Vector2 = foot[0]
				var bottom: float = foot[1] - sink
				_pier_box(mesh, body, Vector3(m.x, 0.0, m.y) - off, side3, along3, hx, hz, bottom - off.y, top - off.y, col, false)
				if keep_piers:
					piers_made.append({"at": Vector3(m.x, city.height(m.x, m.y), m.y), "top": top, "bottom": bottom, "size": Vector2(hx * 2.0, hz * 2.0),
						"side": side3, "along": along3, "own": -1, "name": name, "cap": cap > 0.0, "rail": true, "d": d})
			if cap > 0.0:
				_pier_box(mesh, body, Vector3(c.x, 0.0, c.y) - off, side3, along3, half, hz * 1.2, top - cap - off.y, top - off.y, col.darkened(0.08), true)
			break


# A place's key: the corner of the squares it sits on, a made key that is already there, or a new one.
# A place with a height of its own (h) is the corner only if the corner is at that height:
# a deck passing over a corner is not the street down there, and keeps its height (item 12;
# before, it was the corner and came down to the land, Windows 39).
func _key_at(x: float, z: float, found: Dictionary, h: float = NAN) -> Vector2i:
	var cs: float = city.cell_size
	var corner := Vector2i(roundi(x / cs + 0.5), roundi(z / cs + 0.5))
	if Vector2(x - (corner.x - 0.5) * cs, z - (corner.y - 0.5) * cs).length() <= JOIN:
		if is_nan(h) or not corner_keeps_height or absf(h - city.corner_height(corner)) <= HEIGHT_JOIN:
			return corner
	var at := Vector2i(floori(x), floori(z))
	for j in range(-1, 2):
		for i in range(-1, 2):
			for key: Vector2i in found.get(at + Vector2i(i, j), []):
				var p: Vector3 = place[key]
				if Vector2(p.x - x, p.z - z).length() <= JOIN:
					return key
	var made := Vector2i(place.size(), ROW)
	place[made] = Vector3(x, NAN, z)
	if not found.has(at):
		found[at] = []
	found[at].append(made)
	return made


func _join(a: Vector2i, b: Vector2i, one_way: bool) -> void:
	for key in [a, b]:
		if not city.roads.has(key):
			city.roads[key] = []
	if not city.roads[a].has(b):
		city.roads[a].append(b)
	if not one_way:
		if not city.roads[b].has(a):
			city.roads[b].append(a)
	elif not city.roads[b].has(a):
		if not into.has(b):
			into[b] = []
		if not into[b].has(a):
			into[b].append(a)


## Where a junction is, flat: x east, z south. Any key, made or a corner of the squares.
func flat(key: Vector2i) -> Vector2:
	if key.y == ROW:
		var p: Vector3 = place[key]
		return Vector2(p.x, p.z)
	return Vector2((key.x - 0.5) * city.cell_size, (key.y - 0.5) * city.cell_size)


## Where a made junction is, with its height: what the map gives, or the land's own there, without the country's roll.
func pos(key: Vector2i) -> Vector3:
	var p: Vector3 = place[key]
	if is_nan(p.y):
		p.y = float(given[key]) if given.has(key) else (city.base_height(p.x, p.z) if _on_tracks(key) else city.graded_height(p.x, p.z))
		place[key] = p
	return p


# Do only dirt tracks and trails meet here? They go up and down with the ground they were worn into; a built road is graded.
func _on_tracks(key: Vector2i) -> bool:
	var arms: Array = city.arms(key)
	for n: Vector2i in arms:
		var w = way_of(key, n)
		if w == null or not w["kind"] in ["dirt_track", "levee_trail"]:
			return false
	return not arms.is_empty()


## Is the road between two junctions a stretch of a way?
func has(a: Vector2i, b: Vector2i) -> bool:
	return edges.has(city._road_key(a, b))


## The way a stretch belongs to (its entry in `list`), or null.
func way_of(a: Vector2i, b: Vector2i):
	var id: int = edges.get(city._road_key(a, b), -1)
	return list[seg_way[id]] if id >= 0 else null


## The look the stretch from junction j towards n is drawn with at j's end: its district's dress
## where it has one (core/districts.gd), judged on the same piece strips() draws there, so a
## junction's corner kerbs stand at the height of the kerbs they meet (item 80: Stanehollow's
## 0.07 m kerbs met corners at the kind's 0.15, an end in mid-air on each side). "" if no stretch.
## --tighten-make=undressed: the kind's own look, as before, for the finder's kerb_end to fail.
func look_name_at(j: Vector2i, n: Vector2i) -> String:
	var id: int = edges.get(city._road_key(j, n), -1)
	if id < 0:
		return ""
	var w: Dictionary = list[seg_way[id]]
	if city.districts == null or not dressed_corners:
		return str(w["kind"])
	var s := _ready_seg(id)
	var a := Vector2(s[0], s[1])
	var b := Vector2(s[2], s[3])
	var len_ab := a.distance_to(b)
	if len_ab < 0.01:
		return str(w["kind"])
	var step := minf(2.0, len_ab * 0.25) / len_ab      # (2 m in from j's end: the piece of the square j's end lies in)
	var q := a.lerp(b, step if seg_keys[id][0] == j else 1.0 - step)
	var cs: float = city.cell_size
	var cut := _clip(a, b, Vector2i(roundi(q.x / cs), roundi(q.y / cs)))
	if cut.y - cut.x < 0.000001:
		cut = Vector2(0.0, 1.0)
	var line := PackedVector3Array()
	var across := PackedVector3Array()
	for t in [cut.x, cut.y]:
		var p := a.lerp(b, t)
		line.append(Vector3(p.x, lerpf(s[4], s[5], t), p.y))
		across.append(_across(id, t))
	return city.districts.look_name({"kind": w["kind"], "width": w["width"], "line": line, "across": across, "look": w["look"]})


## How long a stretch is, on the flat.
func length(a: Vector2i, b: Vector2i) -> float:
	return flat(a).distance_to(flat(b))


# --- what traffic needs ---

## How many lanes a way has in each direction it may be driven (all of them if one way).
static func lanes_each_way(w: Dictionary) -> int:
	return int(w["lanes"]) if w["one_way"] else maxi(1, int(w["lanes"]) / 2)


## How far right of a way's middle line the middle of a lane is, for traffic going along
## it (in the order of its run, or against it on a two-way road: it is always the right of
## the driver's own direction). Lane 0 is the kerb lane, the right-hand one; a lane past
## the last is the last. On a two-way road the median and the oncoming lanes are to the left.
static func lane_offset(w: Dictionary, lane: int) -> float:
	var each := lanes_each_way(w)
	var n := clampi(lane, 0, each - 1)
	var wide := lane_width(w)
	if w["one_way"]:
		return each * wide * 0.5 - wide * (n + 0.5)
	return float(w["median"]) * 0.5 + wide * (each - n - 0.5)


static func _valid_width(value) -> bool:
	return (value is int or value is float) and is_finite(float(value))


## How wide a lane of this way is (a way's record or a strip of it): its own, or LANE.
static func lane_width(w: Dictionary) -> float:
	return float(w.get("lane_width", LANE))


## Metres of shoulder this way has each side: its own where the map gives one, else its look's,
## else `otherwise` (a look that says nothing, or no look).
static func shoulder_of(w: Dictionary, look: Dictionary, otherwise := VERGE) -> float:
	return float(w.get("shoulder", look.get("shoulder", otherwise)))


## How high the road is at a place along the stretch between two junctions: a deck's own
## height (it stands clear of the land, so the land says nothing about it), and the land's
## anywhere else (which the way has already shaped to the road).
func height_on(a: Vector2i, b: Vector2i, x: float, z: float) -> float:
	var id: int = edges.get(city._road_key(a, b), -1)
	if id < 0 or (seg[id][7] < 0.5 and not list[seg_way[id]].has("shaped")):
		return city.height(x, z)
	var s := _ready_seg(id)
	var d := Vector2(s[2] - s[0], s[3] - s[1])
	var t := clampf((Vector2(x - s[0], z - s[1])).dot(d) / maxf(d.length_squared(), 0.001), 0.0, 1.0)
	return lerpf(s[4], s[5], t)


## The top of a deck's paving as drawn at a place along stretch `id`: its road's height there
## and deck_lift (item 28).
func deck_top(id: int, x: float, z: float) -> float:
	var s := _ready_seg(id)
	var d := Vector2(s[2] - s[0], s[3] - s[1])
	var t := clampf((Vector2(x - s[0], z - s[1])).dot(d) / maxf(d.length_squared(), 0.001), 0.0, 1.0)
	return lerpf(s[4], s[5], t) + deck_lift


## Item 807: the top of the highest deck whose paving (its pavements too) is over a place, or NAN where none is.
## A walker put on a bridge's footway stands here, not on the land under it (mods/base/scripts/ambient.gd).
func deck_under(x: float, z: float) -> float:
	var k := Vector2i(roundi(x / city.cell_size), roundi(z / city.cell_size))
	if _grid.get(k) == null:
		_make_grid(k)
	var g: Array = _grid.get(k, [])
	if g.is_empty():
		return NAN
	var cs: float = city.cell_size
	var n := int(cs / BUCKET)
	var here: PackedInt32Array = g[clampi(int((z - (k.y - 0.5) * cs) / BUCKET), 0, n - 1) * n + clampi(int((x - (k.x - 0.5) * cs) / BUCKET), 0, n - 1)]
	var best := NAN
	var p := Vector2(x, z)
	for id in here:
		if id >= seg.size() or seg[id][7] < 0.5:
			continue
		var s := _ready_seg(id)
		var a := Vector2(s[0], s[1])
		var d := Vector2(s[2], s[3]) - a
		var w: Dictionary = list[seg_way[id]]
		if p.distance_to(a + d * clampf((p - a).dot(d) / maxf(d.length_squared(), 0.0001), 0.0, 1.0)) > float(w["width"]) * 0.5 + outside_of(w, str(w["kind"])):
			continue
		var top := deck_top(id, x, z)
		if is_nan(best) or top > best:
			best = top
	return best


const SEAM_LAP := [0.1, 0.5, 0.06, 0.12]  # metres a piece of a deck's kerb barrier runs on past a joint at its full thickness, and to its tip, and how far its faces draw in and its top comes down on the way (the top, so that it stays under its neighbour's over a crest, and where the rail starts to turn down): a car scraping along met the square corner of the next box and stopped dead (Windows 866)
const SLOPE_LAP := 0.14             # metres a leaning piece of a barrier runs on under the upright one beside it: its height times its lean
const SIDE_REACH := 20.0             # metres either way rail_carried looks for a road's middle line: more than half the widest road with its pavements


## Is a place on the land where a deck's rail carries on beside the road (approach()), or within `more` metres of that along it?
func rail_carried(x: float, z: float, more := 0.0) -> bool:
	if not carry_rails:
		return false
	var p := Vector2(x, z)
	var near := {}                   # (a footway may lie in the square beside the one its road's middle line crosses)
	for o: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		var q := p + o * SIDE_REACH
		for id: int in in_cell.get(Vector2i(roundi(q.x / city.cell_size), roundi(q.y / city.cell_size)), PackedInt32Array()):
			near[id] = true
	for id: int in near:
		if id >= seg.size() or seg[id][7] > 0.5:
			continue
		var span := approach(id)
		if span.y <= span.x:
			continue
		var s := _ready_seg(id)
		var a := Vector2(s[0], s[1])
		var d := Vector2(s[2], s[3]) - a
		var along := (p - a).dot(d.normalized())
		if along < maxf(span.x - more, 0.0) or along > minf(span.y + more, d.length()):
			continue
		if absf((p - a).cross(d.normalized())) <= float(list[seg_way[id]]["width"]) * 0.5 + outside_of(list[seg_way[id]], str(list[seg_way[id]]["kind"])):
			return true
	return false


## Is the stretch between two junctions a deck?
func is_deck(a: Vector2i, b: Vector2i) -> bool:
	var id: int = edges.get(city._road_key(a, b), -1)
	return id >= 0 and seg[id][7] > 0.5


## How wide the widest road into a junction is, half of it: traffic waits this far out
## (plus a little) and counts as in the junction this near its middle. 0 for no way.
func half_width_at(j: Vector2i) -> float:
	var most := 0.0
	for n: Vector2i in city.arms(j):
		var id: int = edges.get(city._road_key(j, n), -1)
		if id >= 0:
			most = maxf(most, float(list[seg_way[id]]["width"]) * 0.5)
	return most


# A stretch with its two heights worked out.
func _ready_seg(id: int) -> PackedFloat32Array:
	var s: PackedFloat32Array = seg[id]
	if is_nan(s[4]):
		s[4] = city.corner_pos(seg_keys[id][0]).y
		s[5] = city.corner_pos(seg_keys[id][1]).y
		seg[id] = s
		if not rail.is_empty():
			_shape_seg[id] = s           # (the copy the land is shaped from, with the rails after it)
	return s


# The part of the line from a to b that lies in a square, as (from, to) along it, 0 to 1;
# from is greater than to if none of it does.
func _clip(a: Vector2, b: Vector2, k: Vector2i) -> Vector2:
	var cs: float = city.cell_size
	var t0 := 0.0
	var t1 := 1.0
	var d := b - a
	for side in 4:
		var p: float = [-d.x, d.x, -d.y, d.y][side]
		var q: float = [a.x - (k.x - 0.5) * cs, (k.x + 0.5) * cs - a.x, a.y - (k.y - 0.5) * cs, (k.y + 0.5) * cs - a.y][side]
		if absf(p) < 0.000001:
			if q < 0.0:
				return Vector2(1.0, 0.0)
		elif p < 0.0:
			t0 = maxf(t0, q / p)
		else:
			t1 = minf(t1, q / p)
	return Vector2(t0, t1)


# --- the land under a way ---

## The land at a place, as the ways near it shape it. `land` is what it would be without them.
func shaped(k: Vector2i, x: float, z: float, land: float) -> float:
	if _grid.get(k) == null:
		_make_grid(k)
	return shape_from(_shape_grid.get(k, []), _shape_seg, city.cell_size, k, x, z, land)


## Which way, if any, is under a point, and which part of it (footsteps, core/footsteps.gd):
## {"kind": the way's kind, "part": "road" (its lanes), "shoulder", "pavement" (a kerbed kind's
## kerb and footway), or for a line's open bed {"kind": "rail", "part": "rail"}}. {} off every way.
## Where two meet, the nearer's middle wins.
func paved_at(x: float, z: float) -> Dictionary:
	var k := Vector2i(roundi(x / city.cell_size), roundi(z / city.cell_size))
	if _grid.get(k) == null:
		_make_grid(k)
	var g: Array = _shape_grid.get(k, [])
	if g.is_empty():
		return {}
	var cs: float = city.cell_size
	var n := int(cs / BUCKET)
	var here: PackedInt32Array = g[clampi(int((z - (k.y - 0.5) * cs) / BUCKET), 0, n - 1) * n + clampi(int((x - (k.x - 0.5) * cs) / BUCKET), 0, n - 1)]
	var best := {}
	var best_d := INF
	var p := Vector2(x, z)
	for id in here:
		var s: PackedFloat32Array = _shape_seg[id] if id < _shape_seg.size() else seg[id]
		var a := Vector2(s[0], s[1])
		var d := Vector2(s[2], s[3]) - a
		var off := p.distance_to(a + d * clampf((p - a).dot(d) / maxf(d.length_squared(), 0.0001), 0.0, 1.0))
		if id >= seg.size():
			var r: Dictionary = rail[id - seg.size()]
			if off <= float(r["half"]) and off < best_d:
				best_d = off
				best = {"kind": "rail", "part": "rail"}
			continue
		var w: Dictionary = list[seg_way[id]]
		var half: float = float(w["width"]) * 0.5
		var kind := str(w["kind"])
		var look := look_of(kind)
		var shoulder := shoulder_of(w, look)
		if off > half + outside_of(w, kind) or off >= best_d:
			continue
		best_d = off
		best = {"kind": kind, "part": "road" if off <= half else ("shoulder" if off <= half + shoulder else "pavement")}
	return best


## Square k's stretches by bucket and the stretches they name, copied for a heights job on
## another thread (core/city.gd, _heights_snap): [grid, {stretch id: stretch}]. Made here, on
## the main thread, so the job finds every stretch ready and makes nothing.
func shape_copy(k: Vector2i) -> Array:
	if _grid.get(k) == null:
		_make_grid(k)
	var g: Array = _shape_grid.get(k, [])
	var segs := {}
	for here: PackedInt32Array in g:
		for id in here:
			segs[id] = _shape_seg[id]       # (a packed array: the job's copy is its own once either side writes)
	return [(g as Array).duplicate(), segs]


## shaped(), from what it is handed alone (`segs` an Array or a Dictionary by stretch id), so a
## heights job may run it on another thread over its own copies.
static func shape_from(g: Array, segs, cs: float, k: Vector2i, x: float, z: float, land: float) -> float:
	if g.is_empty():
		return land
	var n := int(cs / BUCKET)
	var here: PackedInt32Array = g[clampi(int((z - (k.y - 0.5) * cs) / BUCKET), 0, n - 1) * n + clampi(int((x - (k.x - 0.5) * cs) / BUCKET), 0, n - 1)]
	if here.is_empty():
		return land
	# Like the level patch under a building: each stretch pulls the land to its own slope,
	# wholly under the road, less and less out to BLEND; between two the nearer wins.
	var pull := 0.0
	var level := 0.0
	var most := 0.0
	var decks := false
	var ramps: Dictionary = {}
	for id in here:
		var s: PackedFloat32Array = segs[id]
		if s[7] > 0.5:
			decks = true                 # (a deck shapes no land: it is only a ceiling, below)
			continue
		var dx := s[2] - s[0]
		var dz := s[3] - s[1]
		var far2 := dx * dx + dz * dz
		var along := ((x - s[0]) * dx + (z - s[1]) * dz) / far2
		if s.size() > 10 and ((along < 0.0 and int(s[10]) & 1) or (along > 1.0 and int(s[10]) & 2)):
			continue                     # (item 460: a rail's square end at a portal: nothing past it)
		var t := clampf(along, 0.0, 1.0)
		var ox := x - s[0] - dx * t
		var oz := z - s[1] - dz * t
		var distance := sqrt(ox * ox + oz * oz)
		var away := distance - s[6]
		var blend := s[9]                # BLEND, or CUT_BANK beside a cut
		if away >= blend:
			continue
		away = maxf(away, 0.0)
		var f := 1.0 - smoothstep(0.0, blend, away)
		# Past its own end a stretch still holds the ground level (a round end), but says
		# less and less about how high: the next stretch of the road knows that better.
		var w := s[8] * f / maxf(away, 0.01) / (1.0 + 4.0 * (along - t) * (along - t) * far2)
		var height := lerpf(s[4], s[5], t)
		# A curve's short chords are one road. Otherwise a dozen ends on
		# the same bend outweigh the surface under the point being graded.
		if s.size() > 11:
			var road := int(s[11])
			if ramps.has(road):
				var old: Array = ramps[road]
				if old[0] <= distance:
					continue
				pull -= old[1]
				level -= old[2]
			ramps[road] = [distance, w, w * height]
		pull += w
		level += w * height
		most = maxf(most, f)
	var out := land if pull == 0.0 else lerpf(land, level / pull, most)
	if decks:
		out = _under_decks(here, segs, x, z, out)
	return out


## Item 28: the land never rises through a deck. Under a deck (beside its stretch, out to its
## outer edge) the land is held at its road's height at most, so that it lies at least
## deck_lift under the deck's drawn top; past the edge it comes back to its own height over
## CUT_BANK. Where the land is lower already (a bridge over a valley, the round end of an
## approach under a deck that climbs from it) nothing changes. --tighten-make=deckland leaves
## the land as it is, for --tighten's "deck_ends" to fail.
static func _under_decks(here: PackedInt32Array, segs, x: float, z: float, h: float) -> float:
	if not deck_ceiling:
		return h
	for id in here:
		var s: PackedFloat32Array = segs[id]
		if s[7] < 0.5 or is_nan(s[4]):
			continue
		var dx := s[2] - s[0]
		var dz := s[3] - s[1]
		var along := ((x - s[0]) * dx + (z - s[1]) * dz) / (dx * dx + dz * dz)
		if along < 0.0 or along > 1.0:
			continue                     # (past its ends the approach's stretch says how high the land is)
		var top := lerpf(s[4], s[5], along)
		if h <= top:
			continue
		var away := sqrt(pow(x - s[0] - dx * along, 2.0) + pow(z - s[1] - dz * along, 2.0)) - (s[6] - LEVEL)
		if away >= CUT_BANK:
			continue
		h = lerpf(top, h, smoothstep(0.0, CUT_BANK, maxf(away, 0.0)))
	return h


## Square k's ways by bucket (`_grid`, what the kept city's stamp reads), and the same with the
## lines' open and deck stretches added (`_shape_grid`, what the land is shaped from).
func _make_grid(k: Vector2i) -> Array:
	_shape_grid[k] = []
	var g := _make_way_grid(k)
	_shape_grid[k] = g
	if rail.is_empty() or lines_land_off:
		return g
	var rids := PackedInt32Array()
	for j in range(-1, 2):
		for i in range(-1, 2):
			for r in rail_cell.get(k + Vector2i(i, j), PackedInt32Array()):
				if not rids.has(seg.size() + r):
					rids.append(seg.size() + r)
	if rids.is_empty():
		return g
	var cs: float = city.cell_size
	var n := int(cs / BUCKET)
	var out: Array = []
	var any := false
	for j in n:
		for i in n:
			var mid := Vector2((k.x - 0.5) * cs + (i + 0.5) * BUCKET, (k.y - 0.5) * cs + (j + 0.5) * BUCKET)
			var here: PackedInt32Array = (g[j * n + i] as PackedInt32Array).duplicate() if not g.is_empty() else PackedInt32Array()
			for id in rids:
				var s: PackedFloat32Array = _shape_seg[id]
				var a := Vector2(s[0], s[1])
				var d := Vector2(s[2], s[3]) - a
				var t := clampf((mid - a).dot(d) / d.length_squared(), 0.0, 1.0)
				if mid.distance_to(a + d * t) < s[6] + BLEND + BUCKET * 0.75:
					here.append(id)
					any = true
			out.append(here)
	if any:
		_shape_grid[k] = out
	return g


func _make_way_grid(k: Vector2i) -> Array:
	_grid[k] = []                    # (so that asking for a height while this is made finds no way here, and does not come back in)
	var ids: Dictionary = {}
	for j in range(-1, 2):
		for i in range(-1, 2):
			for id in in_cell.get(k + Vector2i(i, j), PackedInt32Array()):
				ids[id] = true           # (a deck too: the land is held under it, _under_decks)
	if ids.is_empty():
		return _grid[k]
	var cs: float = city.cell_size
	var n := int(cs / BUCKET)
	var out: Array = []
	var any := false
	for id in ids:
		_ready_seg(id)
	for j in n:
		for i in n:
			var mid := Vector2((k.x - 0.5) * cs + (i + 0.5) * BUCKET, (k.y - 0.5) * cs + (j + 0.5) * BUCKET)
			var here := PackedInt32Array()
			for id in ids:
				var s: PackedFloat32Array = seg[id]
				var a := Vector2(s[0], s[1])
				var d := Vector2(s[2], s[3]) - a
				var t := clampf((mid - a).dot(d) / d.length_squared(), 0.0, 1.0)
				if mid.distance_to(a + d * t) < s[6] + BLEND + BUCKET * 0.75:
					here.append(id)
					any = true
			out.append(here)
	_grid[k] = out if any else []
	return _grid[k]


# --- what a way looks like in one square ---

## The pieces of ways whose middle line lies in a square, for whatever draws roads. Each:
##   way, name, kind, lanes, median, one_way, speed, rank   the way's own
##   width     of the lanes and the median together, in metres
##   deck      true: it stands clear of the land and is solid by itself
##   cut       true: it lies down in the land, between walls (see "A cut" above)
##   levelled  half the width of the land levelled under it, from its middle line (a cut's walls stand there)
##   line      the middle line of the piece, two places in the world, with the road's height
##   across    for each of them, which way is across the road, to the right of the run. Its
##             length is 1 except at a bend, where it is a little more, so that
##             place +/- across * width / 2 is the road's edge and pieces meet with no gap
##   ends, t   the two junctions of the stretch it is a piece of, and how far along it the piece runs
## A stretch that crosses three squares is three pieces, one in each, cut at the edges.
func strips(k: Vector2i) -> Array:
	var out: Array = []
	for id in in_cell.get(k, PackedInt32Array()):
		var s := _ready_seg(id)
		var a := Vector2(s[0], s[1])
		var b := Vector2(s[2], s[3])
		var cut := _clip(a, b, k)
		if cut.y - cut.x < 0.000001:
			continue
		var mid := a.lerp(b, (cut.x + cut.y) * 0.5)
		if Vector2i(roundi(mid.x / city.cell_size), roundi(mid.y / city.cell_size)) != k:
			continue                 # (it runs along the edge: the square next door has it)
		var w: Dictionary = list[seg_way[id]]
		var line := PackedVector3Array()
		var across := PackedVector3Array()
		for t in [cut.x, cut.y]:
			var p := a.lerp(b, t)
			line.append(Vector3(p.x, lerpf(s[4], s[5], t), p.y))
			across.append(_across(id, t))
		out.append({
			"way": w["index"], "name": w["name"], "kind": w["kind"], "lanes": w["lanes"], "median": w["median"], "one_way": w["one_way"], "parking": w["parking"],
			"speed": w["speed"], "rank": w["rank"], "width": w["width"], "deck": s[7] > 0.5, "cut": cut_seg.has(id), "levelled": s[6], "line": line, "across": across,
			"ends": seg_keys[id], "t": [cut.x, cut.y], "look": w["look"], "lane_width": w["lane_width"],
		})
		if w.has("shoulder"):
			out[-1]["shoulder"] = w["shoulder"]
	return out


# Which way is across a stretch, to the right of its run: square to it along its length,
# and at an end where its way carries on, half way between the two stretches.
func _across(id: int, t: float) -> Vector3:
	var own := _right(id)
	if t > 0.000001 and t < 0.999999:
		return own
	var w: Dictionary = list[seg_way[id]]
	var keys: Array = w["keys"]
	var at: int = seg_at[id] + (0 if t < 0.5 else 1)
	var other := -1                  # the stretch of the same way on the other side of this place
	var steps := keys.size() - 1
	var n: int = at - 1 if t < 0.5 else at
	if w["closed"]:
		n = posmod(n, steps)
	if n >= 0 and n < steps:
		other = edges.get(city._road_key(keys[n], keys[n + 1]), -1)
	if other < 0 and draw_junctions:
		# Two ways meeting end to end, and nothing else there (two arms: no junction): mitred
		# as one way's bend, so the two strips meet on one line instead of lying on each other.
		var j: Vector2i = seg_keys[id][0] if t < 0.5 else seg_keys[id][1]
		var nbs: Array = []
		for nb: Vector2i in city.arms(j):
			if not nbs.has(nb):
				nbs.append(nb)
		if nbs.size() == 2:
			var far: Vector2i = seg_keys[id][1] if t < 0.5 else seg_keys[id][0]
			var on: Vector2i = nbs[0] if nbs[1] == far else nbs[1]
			var o: int = edges.get(city._road_key(j, on), -1)
			if o >= 0 and o != id and seg_way[o] != seg_way[id]:
				var r_other := _right(o)
				# (its right as if it ran on from this stretch: turned round if it runs the other way)
				var other_runs_on: bool = seg_keys[o][0] == j if t > 0.5 else seg_keys[o][1] == j
				return mitre(own, r_other if other_runs_on else -r_other)
	if other < 0 or other == id or seg_way[other] != seg_way[id]:
		return own
	return mitre(own, _right(other))


## Across a place where a way carries on from one stretch (its right is `own`) to the next
## (`other`): half way between the two, long enough that the strip keeps its width. The
## editor's drawing of a road scene uses it too (core/roads/road.gd).
static func mitre(own: Vector3, other: Vector3) -> Vector3:
	var both := own + other
	if both.length() < 0.2:
		return own                   # (it doubles back on itself)
	both = both.normalized()
	return both / maxf(0.5, both.dot(own))


## The plain strip's edges along a run of places, flat ([left, right] for each place), as
## the game draws a way: square to each stretch, mitred where it carries on.
static func flat_strip(run: PackedVector3Array, half: float, closed: bool) -> Array:
	var out: Array = []
	var n := run.size()
	var rights: Array = []
	for i in n - 1:
		var d := run[i + 1] - run[i]
		rights.append(Vector3(-d.z, 0.0, d.x).normalized())
	if closed and n > 2:
		var d := run[0] - run[n - 1]
		rights.append(Vector3(-d.z, 0.0, d.x).normalized())
	for i in n:
		var across: Vector3
		if i == 0:
			across = mitre(rights[0], rights[-1]) if closed and n > 2 else rights[0]
		elif i >= rights.size():
			across = rights[i - 1]
		else:
			across = mitre(rights[i], rights[i - 1])
		out.append([run[i] - across * half, run[i] + across * half])
	return out


func _right(id: int) -> Vector3:
	var s: PackedFloat32Array = seg[id]
	return Vector3(-(s[3] - s[1]), 0.0, s[2] - s[0]).normalized()


## What a way of one kind wears (mods/*/ways/*.json, the form in DEVLOG, Windows 27), or {}
## for a kind no file lists, which is drawn as the plain strip. A later mod's file replaces
## a kind whole.
func look_of(kind: String) -> Dictionary:
	if _looks == null:
		_looks = {}
		var files: Dictionary = Mods.data("ways")
		for f: String in files:
			for name in files[f]:
				if not str(name).begins_with("_") and files[f][name] is Dictionary:
					_looks[str(name)] = files[f][name]
	return _looks.get(kind, {})


## Metres a way of this kind reaches past its outer lane, each side: its shoulder, and a
## kerbed kind's kerb and pavement as well (VERGE for a kind with no look).
func outside(kind: String) -> float:
	var look := look_of(kind)
	if look.is_empty():
		return VERGE
	var out := float(look.get("shoulder", VERGE))
	if look.get("kerb") is Dictionary:
		out += float(look["kerb"].get("width", 0.3)) + float(look["kerb"].get("pavement", 0.0))
	return out


## outside() for one way: its own shoulder, where it has one, in place of the look's.
func outside_of(w: Dictionary, kind: String) -> float:
	var look := look_of(kind)
	return outside(kind) + shoulder_of(w, look) - shoulder_of({}, look)


## One square's ways as their kinds' looks say (or the plain strip, for a kind with none),
## under the square's own node: the paving, median, paint, kerbs and pavements as one draw
## ("Ways"), the decks made solid ("WayDecks"), the street things along them, one draw a kind
## ("WayThings"), and their lamps ("WayLamps"). All at once: the loader builds it a piece a
## frame instead (build_begin and build_more, item 39).
func build(k: Vector2i, root: Node3D) -> void:
	var job := build_begin(k, root)
	while not job.is_empty() and not build_more(job, 0):
		pass


## Item 39: a square's ways built over several frames. build_begin readies the work (nothing is
## drawn yet; {} for a square with no ways) and build_more does the next pieces of it: each
## junction drawn here, each stretch, then the draw, the things, the lamps and the kerbs' shapes
## a batch at a time. Iterations 158 and 162: the circle's square took 300 to 395 ms in one frame.
## The ways' one material (their colours are the mesh's vertex colours), made the first time it is
## asked for: by build_begin, or by a square read back from its kept file before any was built live
## (core/baked.gd _mat_of; item 441: until then such ways drew Godot's default pale grey).
func way_material() -> StandardMaterial3D:
	if _material == null:
		_material = StandardMaterial3D.new()
		_material.vertex_color_use_as_albedo = true
		_material.vertex_color_is_srgb = true     # the look's colours are sRGB, as a colour picker gives them
		_material.roughness = 0.95
		_material.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _material


func build_begin(k: Vector2i, root: Node3D) -> Dictionary:
	var pieces := strips(k)
	pieces.append_array(rail_strips(k))      # (a line's open and deck pieces: drawn here, never handed to traffic by strips())
	junction_records()
	if pieces.is_empty() and not _junctions_in.has(k):
		return {}
	way_material()
	return {
		"k": k, "root": root, "off": root.position,
		"mesh": {"v": PackedVector3Array(), "c": PackedColorArray(), "n": PackedVector3Array()},
		# What a look lays a pattern on goes into a mesh of its own, drawn with the pattern shader.
		"pmesh": {"v": PackedVector3Array(), "c": PackedColorArray(), "n": PackedVector3Array(),
			"u": PackedVector2Array(), "u2": PackedVector2Array(), "pat": Vector2.ZERO, "dir": Vector2.RIGHT},
		"decks": null, "walls": null,
		"things": [],
		"rail_solids": [],          # [street kind, xform, which of its ends run on into the next piece]: a swept rail's solids, its pieces' boxes without their models (item 236)
		"ramp_spans": {},
		"sweep_todo": [],           # each a swept rail still to draw, _sweep_rail's arguments: one a part, after the stretches (item 205)
		"rmesh": {},                # "metal|rough" -> {v, c, n}: the swept rails, one mesh a finish (WayRails)
		"kerb_grind": [],          # the kerbs' lips, two points each, as kerb_shapes (the body's "grind" meta)
		"kerb_shapes": [],          # the kerbs' and pavements' solid, one shape a side a station (into the WayThings body)
		"lamps": {},                # "model|lights" -> [model, lights, [xforms]]
		"plain": Color(str(city.map.get("way_color", city.map.get("road_color", "#3a3a3d")))),
		"recs": _junctions_in.get(k, []), "pieces": pieces,
		"at": 0,                    # the next junction, then stretch, then finishing step
		"kerb_todo": [],            # runs whose kerb shapes are still to be made: [run, side, paved, kerb_w, kerb_h, outer, gaps, own, off, grind, from]
		"kerbs_at": 0, "kerb_body": null, "lamp_body": null,
		"steps": 0, "longest_ms": 0.0,   # how many calls it took, and the longest (the loader's stats)
		"part": "", "part_ms": 0.0,      # the slowest single part, and what it was
	}


## The next pieces of a job from build_begin, until `usec` has gone by (0: one piece). True once
## the square's ways are all built. A piece is begun only while time is left, so a call runs over
## by at most one piece: the longest is a stretch of the circle, or KERB_BATCH kerb shapes.
func build_more(job: Dictionary, usec: int) -> bool:
	var began := Time.get_ticks_usec()
	var done := false
	while true:
		var name := _next_name(job)
		var t := Time.get_ticks_usec()
		done = _build_next(job)
		var ms := (Time.get_ticks_usec() - t) / 1000.0
		if ms > float(job["part_ms"]):
			job["part_ms"] = ms
			job["part"] = name
		if done or usec <= 0 or Time.get_ticks_usec() - began >= usec:
			break
	job["steps"] = int(job["steps"]) + 1
	job["longest_ms"] = maxf(float(job["longest_ms"]), (Time.get_ticks_usec() - began) / 1000.0)
	return done


const KERB_BATCH := 64           # kerb shapes put into the body in one piece of build_more


const KERB_STATIONS := 8         # a run's stations whose kerb shapes are made in one part of build_more


## The next KERB_STATIONS stations' kerb shapes of the first run still to do (J8), and the lips a board grinds.
func _kerb_solid_part(job: Dictionary) -> void:
	var todo: Array = job["kerb_todo"]
	var t: Array = todo[0]
	var sub: Array = t[0]
	var from: int = t[10]
	var to := mini(from + KERB_STATIONS, sub.size() - 1)
	var solid := _kerb_solid(sub.slice(from, to + 1), t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8])
	var kerb_shapes: Array = job["kerb_shapes"]
	var kerb_grind: Array = job["kerb_grind"]
	kerb_shapes.append_array(solid)
	if t[9]:
		for sh: ConvexPolygonShape3D in solid:      # (its lip: the point where the kerb's top meets the pavement, at each end)
			var last: PackedVector3Array = kerb_grind[-1] if not kerb_grind.is_empty() else PackedVector3Array()
			if not last.is_empty() and last[last.size() - 1].distance_to(sh.points[1]) < 0.02:
				last.append(sh.points[6])           # (joined to the piece before: one run, one edge)
				kerb_grind[-1] = last
			else:
				kerb_grind.append(PackedVector3Array([sh.points[1], sh.points[6]]))
	t[10] = to
	if to >= sub.size() - 1:
		todo.pop_front()


## What the next part of a job is, for the stats: "junction N", "stretch N", "draw", "things", "lamps", "kerbs".
func _next_name(job: Dictionary) -> String:
	var at: int = job["at"]
	var n_recs: int = (job["recs"] as Array).size()
	var n_pieces: int = (job["pieces"] as Array).size()
	if at < n_recs:
		return "junction %d" % at
	if at < n_recs + n_pieces:
		return "stretch %d of %d" % [at - n_recs, n_pieces]
	if not (job["sweep_todo"] as Array).is_empty():
		return "swept rail"
	if not (job["kerb_todo"] as Array).is_empty():
		return "kerb shapes"
	return ["draw", "things", "lamps", "kerbs"][mini(at - n_recs - n_pieces, 3)]


func _build_next(job: Dictionary) -> bool:
	var at: int = job["at"]
	var recs: Array = job["recs"]
	var pieces: Array = job["pieces"]
	if at < recs.size():
		var rec: Dictionary = recs[at]
		_draw_junction(rec, job["mesh"], job["kerb_shapes"], job["off"], job["plain"])
		if junction_paint:
			_paint_junction(rec, job["mesh"], job["off"])
		if slot_lamps:
			_slot_lamps(rec, job["lamps"], job["off"])
	elif at < recs.size() + pieces.size():
		var p: Dictionary = pieces[at - recs.size()]
		if p.has("rail"):
			_build_rail(job, p)
		else:
			_build_piece(job, p)
	elif not (job["sweep_todo"] as Array).is_empty():
		var a: Array = (job["sweep_todo"] as Array).pop_front()
		if float(a[13]) < 0.0:
			var stand: Array = []        # (none for most: _sweep_rail lays them along the run it draws)
			if is_deck_barrier(a[1]) and not deck_barrier_gaps:
				stand = _barrier_solids(a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[8], a[9], a[10], a[11], a[12])
			elif is_deck_barrier(a[1]) or rail_seams:
				stand = _along(a[0], a[1], a[3], a[4], a[5], a[6], a[7], a[8], a[9])
			for xf in stand:
				(job["rail_solids"] as Array).append([str(a[1]["id"])] + xf if xf is Array else [str(a[1]["id"]), xf])
		_sweep_rail(job, a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7], a[8], a[9], a[10], a[11], a[12], a[13])
		return false             # ("at" stays until the rails are drawn)
	elif not (job["kerb_todo"] as Array).is_empty():
		_kerb_solid_part(job)
		return false             # ("at" stays until the runs are done)
	else:
		match at - recs.size() - pieces.size():
			0:
				_finish_mesh(job)
			1:
				_finish_things(job)
			2:
				_finish_lamps(job)
			_:
				if _finish_kerbs(job):
					return true
				return false         # (more kerb shapes: "at" stays)
	job["at"] = at + 1
	return false


# A curve may put a dozen short edges into one surveyed stretch. Find the
# neighbours once and sweep each side once, keeping every bend as a station.
func _ramp_span(job: Dictionary, own: int, outer: float) -> Dictionary:
	var w: Dictionary = list[seg_way[own]]
	var n: int = w["spans"][seg_at[own]]
	var key := Vector2i(w["index"], n)
	var cache: Dictionary = job["ramp_spans"]
	if not cache.has(key):
		var places: Array = w["places"]
		var ends := PackedVector3Array([city.corner_pos(places[n]), city.corner_pos(places[n + 1])])
		var roads := _carriageways_near(own, ends, outer)
		roads["ramp"] = true
		cache[key] = {"roads": roads, "sweeps": {}}
	return cache[key]


func _queue_ramp_sweep(job: Dictionary, group: Dictionary, args: Array) -> void:
	var own: int = args[10]
	var side: float = args[13]
	var sweeps: Dictionary = group["sweeps"]
	var previous: Array = sweeps.get(side, [])
	var st: Array = args[3]
	if not previous.is_empty() and previous[1] == args[1] and previous[0]["last_id"] == own - 1:
		var row: Array = previous[3]
		var shift: float = previous[12]
		if absf(float(row[-1][2]) - shift) < 0.001 and absf(float(st[0][2])) < 0.001:
			for n in range(1, st.size()):
				row.append([st[n][0], st[n][1], shift + st[n][2], true])
			previous[11].y = shift + args[11].y
			previous[12] = shift + args[12]
			previous[0]["last_id"] = own
			return
	args[0] = args[0].duplicate()
	args[3] = st.duplicate()
	args[0]["last_id"] = own
	sweeps[side] = args
	job["sweep_todo"].append(args)


## One stretch of a square's ways, into the job (build_more).
func _build_piece(job: Dictionary, p: Dictionary) -> void:
	var root: Node3D = job["root"]
	var off: Vector3 = job["off"]
	var mesh: Dictionary = job["mesh"]
	var pmesh: Dictionary = job["pmesh"]
	var decks: StaticBody3D = job["decks"]
	var walls: StaticBody3D = job["walls"]
	var things: Array = job["things"]
	var lamps: Dictionary = job["lamps"]
	var plain: Color = job["plain"]

	var look := look_of(city.districts.look_name(p) if city.districts != null else str(p["kind"]))   # (its district may dress it: core/districts.gd)
	var line: PackedVector3Array = p["line"]
	var across: PackedVector3Array = p["across"]
	var lanes_half: float = float(p["width"]) * 0.5
	var paved: float = lanes_half + shoulder_of(p, look)
	var kerb: Dictionary = look["kerb"] if look.get("kerb") is Dictionary else {}
	var kerb_w := float(kerb.get("width", 0.3)) if not kerb.is_empty() else 0.0
	var kerb_h := float(kerb.get("height", 0.15)) if not kerb.is_empty() else 0.0
	var outer: float = paved + (kerb_w + float(kerb.get("pavement", 0.0)) if not kerb.is_empty() else 0.0)
	var surface: Dictionary = look["surface"] if look.get("surface") is Dictionary else {}
	var ground_col := Color.from_string(str(surface.get("color", "")), plain)
	var deck: bool = p["deck"]
	# Stations along the piece: where the middle line is, which way is across, and how far along its stretch.
	var a_end := flat(p["ends"][0])
	var b_end := flat(p["ends"][1])
	var stretch_len := a_end.distance_to(b_end)
	var t0: float = p["t"][0]
	var t1: float = p["t"][1]
	var graded: bool = list[p["way"]].has("shaped")
	var steps := 1 if deck or graded else maxi(1, ceili(line[0].distance_to(line[1]) / STRIP_STEP))
	# N5: a stretch is drawn from one junction's join to the other's, never nearer a place,
	# and square across itself at a join (not leaning with its way's mitre at the place), so
	# that its end is the junction's join to the millimetre.
	var span_d := drawn_span(p["ends"][0], p["ends"][1], stretch_len)
	var side_a: Vector3 = across[0]
	var side_b: Vector3 = across[1]
	var own_right := _right(edges.get(city._road_key(p["ends"][0], p["ends"][1]), 0))
	if span_d.x > 0.0 and t0 < 0.000001:
		side_a = own_right
	if span_d.y < stretch_len and t1 > 0.999999:
		side_b = own_right
	var side_lo := maxf(t0 * stretch_len, span_d.x)
	var side_hi := minf(t1 * stretch_len, span_d.y)
	var st: Array = []
	for n in steps + 1:
		var t := float(n) / steps
		var mid := line[0].lerp(line[1], t)
		var side := side_a.lerp(side_b, (lerpf(t0, t1, t) * stretch_len - side_lo) / maxf(0.0001, side_hi - side_lo))
		if not deck and not graded:
			var l := mid - side * outer
			var r := mid + side * outer
			mid.y = maxf(city.height(mid.x, mid.z), maxf(city.height(l.x, l.z), city.height(r.x, r.z))) + LIFT
		else:
			mid.y += deck_lift if deck else LIFT
		st.append([mid - off, side, lerpf(t0, t1, t) * stretch_len])
		if graded:
			st[-1].append(true)
	var d0: float = st[0][2]
	var d1: float = st[st.size() - 1][2]
	d0 = maxf(d0, span_d.x)
	d1 = minf(d1, span_d.y)
	if d1 - d0 < 0.01:
		return
	var rag := float(look.get("ragged", 0.0))
	pmesh["dir"] = Vector2(across[0].x, across[0].z)
	# The paving, the ground between the carriageways, the kerbs and the pavements.
	var paving_mesh := _patterned(mesh, pmesh, surface.get("pattern"))
	var first_vertex: int = paving_mesh["v"].size() if job.has("ribbons") else 0
	_ribbon(paving_mesh, st, -paved, paved, 0.0, ground_col, d0, d1, rag, off)
	# The highway check can request the actual triangles for selected stretches. The
	# finder's nominal paving below still describes the boundary before the ragged edge.
	var trace = null
	if job.has("ribbons"):
		var id: int = edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
		if job["ribbons"].has(id):
			trace = {"span": [d0, d1], "stations": st, "surface": paving_mesh["v"].slice(first_vertex), "paint": []}
			job["ribbons"][id].append(trace)
	if keep_drawn:                   # (the paving as drawn, for the finder's "paving on paving")
		var own_p: int = edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
		var ds: Array = [d0]
		for e: Array in st:
			if e[2] > d0 + 0.01 and e[2] < d1 - 0.01:
				ds.append(e[2])
		ds.append(d1)
		for n in range(1, ds.size()):
			var pts := PackedVector3Array()
			for d: float in [ds[n - 1], ds[n]]:
				var e := _station(st, d)
				for o: float in [-paved, paved]:
					pts.append(e[0] + e[1] * o + off)
			drawn.append({"what": "paving", "own": own_p, "name": str(p["name"]), "points": pts})
	var median := float(p["median"])
	# J5: the median and the lines end at each arm's mouth where the stretch meets another road.
	var span := mouth_span(p) if cut_junctions else Vector2(-INF, INF)
	if look.get("crossings") is Dictionary and look["crossings"].get("through", false):       # (and past a crossing painted over a through road: its middle line stops short of it)
		span += Vector2(1.0, -1.0) * (float(look["crossings"].get("back", 0.7)) * 2.0 + float(look["crossings"].get("depth", 2.6)))
	var m0 := maxf(d0, span.x)
	var m1 := minf(d1, span.y)
	# A slip opens the shoulder, leaving the median and the through lanes intact.
	var inner0 := d0 if _slips.get(p["ends"][0], -1) == p["way"] else m0
	var inner1 := d1 if _slips.get(p["ends"][1], -1) == p["way"] else m1
	if median > 0.0 and look.has("median_color") and inner1 > inner0:
		var median_col := Color.from_string(str(look["median_color"]), ground_col)
		if deck and not deck_grass and not kerb.is_empty():      # (nor between the two directions: paved as its sidewalks are)
			median_col = Color.from_string(str(kerb.get("pavement_color", "#8d8d88")), Color.GRAY)
		_ribbon(mesh, st, -median * 0.5, median * 0.5, 0.01, median_col, inner0, inner1)
	var own: int = edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
	var group := _ramp_span(job, own, outer) if graded else {}
	var roads_near: Dictionary = group["roads"] if graded else (_carriageways_near(own, line, outer) if cut_junctions else {})
	if not kerb.is_empty():
		var kerb_col := Color.from_string(str(kerb.get("color", "#a19e95")), Color.GRAY)
		var walk_col := Color.from_string(str(kerb.get("pavement_color", "#8d8d88")), Color.GRAY)
		var gaps := through_gaps(p["ends"][0], p["ends"][1], stretch_len)
		var ramps := _ramps_of(p["ends"], stretch_len, kerb)
		var bare_a: bool = d0 <= span_d.x + 0.01 and _bare_end(p["ends"][0], p["ends"][1])     # (item 80: an end where nothing kerbed carries on: the kerb comes down to the road)
		var bare_b: bool = d1 >= span_d.y - 0.01 and _bare_end(p["ends"][1], p["ends"][0])
		for s: float in [-1.0, 1.0]:
			# N3: a through road leaves out its kerb and pavement over each junction's gap on
			# that side (the junction draws that ground). Then J1, J4: the kerb and pavement in
			# runs, each cut where it would lie in another road's carriageway, and brought down
			# to the road over DROP at a cut.
			var runs: Array = []
			for run_d: Vector2 in _less_gaps(d0, d1, gaps, s):
				runs.append_array(_kerb_runs(st, s, paved, kerb_w, kerb_h, outer, roads_near, off, run_d.x, run_d.y, bare_a and run_d.x <= d0 + 0.001, bare_b and run_d.y >= d1 - 0.001, ramps))
			var profile := str(kerb.get("profile", "square"))
			var kerb_pat = {"kind": "blocks", "size": 0.9, "strength": 0.7} if profile == "rough" else null
			var verge: Dictionary = look["verge"] if look.get("verge") is Dictionary else {}
			var verge_w := clampf(float(verge.get("width", 0.0)), 0.0, maxf(0.0, outer - paved - kerb_w - 0.5))
			if deck and not deck_grass:      # (no grass grows on a bridge, whatever its look says: the flags run from the kerb to the edge)
				verge_w = 0.0
			# (nor on the land beside a bridge as far as the bridge's wall runs on along it: from the deck that is the bridge still)
			var walled := approach(own) if verge_w > 0.0 and not deck and not deck_grass and carry_rails and rail_specs(look).any(func(q) -> bool: return q is Dictionary and is_rail(q)) else Vector2.ZERO
			var verge_col := Color.from_string(str(verge.get("color", "#5f7a3f")), Color.DARK_OLIVE_GREEN)
			for sub: Array in runs:
				var kerb_mesh := _patterned(mesh, pmesh, kerb_pat)    # (set again each run: the pavement's sets its own)
				if profile == "rolled":     # Part 4 (d): a rolled kerb rises from the road over its width, no upright face
					_band_slope(kerb_mesh, sub, s * paved, s * (paved + kerb_w), kerb_col)
				else:
					_band(kerb_mesh, sub, s * paved, s * (paved + kerb_w), kerb_col)
					_band_wall(kerb_mesh, sub, s * paved, true, 0.0, kerb_col, -s)
				for part: Array in _split_run(sub, walled):
					var green := 0.0 if part[1] else verge_w
					if green > 0.0:         # Part 4 (d): the verge, the first metres of the pavement past the kerb
						_band(mesh, part[0], s * (paved + kerb_w), s * (paved + kerb_w + green), verge_col)
					if outer > paved + kerb_w + green:
						_band(_patterned(mesh, pmesh, kerb.get("pavement_pattern")), part[0], s * (paved + kerb_w + green), s * outer, walk_col)
				_band_wall(mesh, sub, s * outer, false, DECK_THICK if deck else 0.6, walk_col, s)
				if keep_drawn:
					_keep(sub, s, paved, outer, own, str(p["name"]), off)
				if kerb_solid:          # J8: the kerb's shapes are made from the same runs, after the cut and the drop
					# (a few stations at a time, in later parts of the job: item 39, they were most of a circle stretch's time)
					(job["kerb_todo"] as Array).append([sub, s, paved, kerb_w, kerb_h, outer, _kerb_gaps(p, off), own if kerb_clear else -2, off, kerb.get("grind", true) and kerb_grind_marks, 0])
	# The paint.
	var slip_near: bool = not roads_near.is_empty()
	var cut_all := OS.get_cmdline_user_args().has("--tighten-overcut")     # (--tighten-overcut: every dash beside another road cut, whether or not it meets that road's lanes: the finder's "cut_stray" must come back)
	var edge0 := _intact_shoulder(p["ends"][0], p["ends"][1]) if inner0 != m0 else 0.0
	var edge1 := -_intact_shoulder(p["ends"][1], p["ends"][0]) if inner1 != m1 else 0.0
	var road: Dictionary = list[p["way"]]
	var origin := 0.0
	if road.has("sampled"):
		origin = road["stations"][seg_at[own]]
	if road.has("crossing") and junction_paint:
		var crossing: Dictionary = look.get("crossings", {})
		if not crossing.is_empty():
			var start: float = road["crossing"] + float(crossing["back"]) - origin
			var finish := start + float(crossing["depth"])
			if finish > d0 and start < d1:
				var col := Color(str(crossing["color"]))
				var gap := float(crossing["gap"])
				var stripe := float(crossing["stripe"])
				var x := -paved + gap * 0.5
				while x < paved:
					_ribbon(mesh, st, x, minf(x + stripe, paved), 0.025, col, maxf(start, d0), minf(finish, d1))
					x += stripe + gap
			m0 = maxf(m0, finish)
			inner0 = maxf(inner0, finish)
	for paint in look.get("paint", []):
		if not paint is Dictionary:
			continue
		var col := Color.from_string(str(paint.get("color", "#e8e6df")), Color.WHITE)
		var wide := float(paint.get("width", 0.15))
		var dash: Array = paint.get("dash", []) if paint.get("dash") is Array else []
		var wear := float(paint.get("wear", 0.0))
		var period := float(dash[0]) + float(dash[1]) if dash.size() >= 2 else 2.0
		var on := float(dash[0]) if dash.size() >= 2 else 2.0
		var at_n := 0
		var inside: bool = paint.get("at") in ["lanes", "inner"]
		for c: float in paint_lines(p, paint):
			var side := signf(c) if paint.get("at") == "outer" else 0.0
			var start := inner0 if inside or (side != 0.0 and side == edge0) else m0
			var finish := inner1 if inside or (side != 0.0 and side == edge1) else m1
			var continuous := false
			if side != 0.0 and cut_junctions and road.has("sampled") and road.closed:
				# Follow the cut past intermediate samples on the joining side only.
				start = maxf(d0, _cut_from(own, p.ends[0], 0, side))
				finish = minf(d1, stretch_len - _cut_from(own, p.ends[1], 0, side))
				continuous = road.has("bay_marks") and _mouth_sides.values().any(
					func(m): return m.road == p.way and m.side == -side)
			at_n += 1
			# Bay ends are set out between crossings. Split each mark on
			# the very same stations as the road, even across a joint.
			if paint.get("at") == "bays" and road.has("bay_marks"):
				for mark: float in road["bay_marks"]:
					var lo := maxf(start, mark - origin - on * 0.5)
					var hi := minf(finish, mark - origin + on * 0.5)
					if hi > lo:
						_ribbon(mesh, st, c - wide * 0.5, c + wide * 0.5, 0.02, col, lo, hi)
				continue
			var s := d0 if continuous else floorf((d0 + origin) / period) * period - origin
			while s < d1:
				var n_dash := roundi(s / period)
				if wear <= 0.0 or _hash01(int(p["way"]), n_dash * 31 + at_n, p["ends"][0].x * 7 + p["ends"][0].y) >= wear:
					var from := maxf(s, start)
					var to := finish if continuous else minf(s + on, finish)
					# A slip leaves the through lanes' paint on, but not where the ramp's own
					# lanes lie across it (J5: a dash's ends and middle in another road's lanes).
					if to > from and slip_near and (cut_all or _dash_in_carriageway(roads_near, st, c, from, to, off)):
						if keep_drawn:
							_keep_line(st, c, from, to, p, off, "cutline")
						to = from
					if to > from:
						if trace != null:
							first_vertex = mesh["v"].size()
						_ribbon(mesh, st, c - wide * 0.5, c + wide * 0.5, 0.02, col, from, to)
						if trace != null:
							trace["paint"].append({"span": [from, to], "vertices": mesh["v"].slice(first_vertex)})
						if keep_drawn:
							_keep_line(st, c, from, to, p, off)
				if continuous:
					break
				s += period
	# Part 4 (d): rails let into the road, two steel lines a track, each track centred "at"
	# metres across (+ right of the way's middle), the whole length of the piece.
	if look.get("rails") is Dictionary:
		var rails: Dictionary = look["rails"]
		var rail_col := Color.from_string(str(rails.get("color", "#6f6e6a")), Color.GRAY)
		var rail_w := float(rails.get("width", 0.08))
		var gauge := float(rails.get("gauge", 1.435))
		for a in rails.get("at", [0.0]):
			for g: float in [-0.5, 0.5]:
				var c := float(a) + g * gauge
				_ribbon(mesh, st, c - rail_w * 0.5, c + rail_w * 0.5, 0.015, rail_col, d0, d1)
	# The deck: a slab under the paving, solid, its top the road.
	if deck:
		var corners := PackedVector3Array()
		for n in 2:
			for s in [-1.0, 1.0]:
				corners.append(st[n * (st.size() - 1)][0] + st[n * (st.size() - 1)][1] * outer * s)
		var under := Vector3.DOWN * DECK_THICK
		_quad(mesh, corners[1] + under, corners[0] + under, corners[3] + under, corners[2] + under, plain.darkened(0.2), Vector3.DOWN)
		_quad(mesh, corners[0] + under, corners[0], corners[2] + under, corners[2], plain.darkened(0.2), -st[0][1])
		_quad(mesh, corners[1], corners[1] + under, corners[3], corners[3] + under, plain.darkened(0.2), st[0][1])
		if decks == null:
			decks = StaticBody3D.new()
			decks.name = "WayDecks"
			root.add_child(decks)
		var shape := ConvexPolygonShape3D.new()
		var points := PackedVector3Array()
		for c in corners:
			c.y -= deck_lift             # (the solid's top is the road, as the land is under a way on it)
			points.append(c)
			points.append(c + under)
		shape.points = points
		var cs := CollisionShape3D.new()
		cs.shape = shape
		decks.add_child(cs)
		if look.get("piers") is Dictionary:
			_piers(p, look["piers"], st, outer, off, mesh, decks)
	# A cut's walls: from the floor's edge over the bank, level with the land behind; none in a junction's mouth.
	if p["cut"] and cut_walls:
		var wall_col := Color.from_string(str(look.get("wall_color", "#8a877f")), Color.GRAY)
		var mouths: Array = []
		if not mouth_walls:
			for e in p["ends"]:
				if city.arms(e).size() > 2:
					var c: Vector3 = city.corner_pos(e) - off
					mouths.append(Vector2(c.x, c.z))
		for s: float in [-1.0, 1.0]:
			for shape in _cut_wall(mesh, st, s, float(p["levelled"]), off, wall_col, (float(look.get("cut_parapet", CUT_PARAPET)) if cut_parapets else 0.0), [], STATION_CLEAR, [], mouths):
				if walls == null:
					walls = StaticBody3D.new()
					walls.name = "WayWalls"
					root.add_child(walls)
				var wcs := CollisionShape3D.new()
				wcs.shape = shape
				walls.add_child(wcs)
	# Things along it: street things (barriers, parapets, posts) and lamps.
	for spec in rail_specs(look) if fit_rails else look.get("pieces", []):
		if not (spec is Dictionary and Mods.data("street").has(str(spec.get("id", "")))):
			continue
		if fit_rails and is_rail(spec):
			# The bridge rule, B6 and B7: a deck's rails fitted end to end over the whole
			# stretch, and carried on along an approach off the deck.
			var rail_span := Vector2(0.0, stretch_len) if deck else Vector2.ZERO if not carry_rails else approach(edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1))
			var lapped: bool = not rail_seams and is_zero_approx(float(spec.get("turn", 0.0))) and not Mods.data("street")[str(spec["id"])].has("breaks")      # (one that stands turned, or that breaks away piece by piece, keeps its own solids)
			for xf in _fitted(p, spec, st, paved, kerb_w, kerb_h, outer, off, rail_span):
				things.append({"id": str(spec["id"]), "xform": xf, "tint": 0, "bare": lapped})
			if lapped:
				_fitted_solids(job, p, spec, st, paved, kerb_w, kerb_h, outer, off, rail_span, stretch_len)
			continue
		var sweep = Mods.data("street")[str(spec["id"])].get("sweep")
		if sweep_rails and sweep is Dictionary:
			# Item 236: drawn as one run along the way's curve (the street kind's "sweep"); its
			# pieces' solids stand where they always did, without their models (item 41's).
			# Item 205: each run swept in a part of the job of its own, after the stretches (with
			# it, a motorway stretch was up to 17 ms in one part, past the frame's 12), and each side
			# in one of its own (one run was up to 11 ms); its solids with the first side.
			var rail_d := span_d
			var clear := float(spec.get("clear_at_rings", 0.0))
			if clear > 0.0:                  # (item 647: a ramp's rails stop short of a roundabout's ring, whose junction ground is not drawn)
				if _at_roundabout(p["ends"][0]):
					rail_d.x = maxf(rail_d.x, clear)
				if _at_roundabout(p["ends"][1]):
					rail_d.y = minf(rail_d.y, stretch_len - clear)
			for side: float in [-1.0, 1.0]:
				var args := [p, spec, sweep, st, paved, kerb_w, kerb_h, outer, off, roads_near, own, rail_d, stretch_len, side]
				if graded:
					_queue_ramp_sweep(job, group, args)
				else:
					job["sweep_todo"].append(args)
			continue
		for xf in _along(p, spec, st, paved, kerb_w, kerb_h, outer, off, roads_near):
			things.append({"id": str(spec["id"]), "xform": xf, "tint": 0})
	for spec in look.get("lamps", []):
		if not spec is Dictionary:
			continue
		var key := "%s|%s" % [spec.get("model", ""), spec.get("lights", [])]
		if not lamps.has(key):
			lamps[key] = [str(spec.get("model", "")), spec.get("lights", []), []]
		lamps[key][2].append_array(_along(p, spec, st, paved, kerb_w, kerb_h, outer, off, roads_near))

	job["decks"] = decks
	job["walls"] = walls


func _finish_mesh(job: Dictionary) -> void:
	var mesh: Dictionary = job["mesh"]
	var root: Node3D = job["root"]
	if not mesh["v"].is_empty():
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = mesh["v"]
		arrays[Mesh.ARRAY_NORMAL] = mesh["n"]
		arrays[Mesh.ARRAY_COLOR] = mesh["c"]
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		mi.name = "Ways"
		mi.mesh = am
		mi.material_override = _material
		root.add_child(mi)
	var pmesh: Dictionary = job["pmesh"]
	if not pmesh["v"].is_empty():
		if _pattern_material == null:
			_pattern_material = ShaderMaterial.new()
			_pattern_material.shader = load("res://core/ways_pattern.gdshader")
		var parrays: Array = []
		parrays.resize(Mesh.ARRAY_MAX)
		parrays[Mesh.ARRAY_VERTEX] = pmesh["v"]
		parrays[Mesh.ARRAY_NORMAL] = pmesh["n"]
		parrays[Mesh.ARRAY_COLOR] = pmesh["c"]
		parrays[Mesh.ARRAY_TEX_UV] = pmesh["u"]
		parrays[Mesh.ARRAY_TEX_UV2] = pmesh["u2"]
		var pam := ArrayMesh.new()
		pam.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parrays)
		var pmi := MeshInstance3D.new()
		pmi.name = "WaysPatterned"
		pmi.mesh = pam
		pmi.material_override = _pattern_material
		root.add_child(pmi)


func _finish_things(job: Dictionary) -> void:
	if not (job["things"] as Array).is_empty():
		city._stand_street_things(job["k"], job["root"], job["things"], "WayThings")
	_finish_sweeps(job)


## Item 236: the swept rails' meshes (WayRails, one a finish) and their solids: each piece's
## boxes from its street kind's "solid", in the square's WayThings body, as _stand_street_things
## gives a piece drawn from its model.
func _finish_sweeps(job: Dictionary) -> void:
	var root: Node3D = job["root"]
	var rmesh: Dictionary = job["rmesh"]
	var n_mesh := 0
	for key: String in rmesh:
		var m: Dictionary = rmesh[key]
		if (m["v"] as PackedVector3Array).is_empty():
			continue
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = m["v"]
		arrays[Mesh.ARRAY_NORMAL] = m["n"]
		arrays[Mesh.ARRAY_COLOR] = m["c"]
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		mi.name = "WayRails%d" % n_mesh
		n_mesh += 1
		mi.mesh = am
		mi.material_override = rail_material(key)
		mi.set_meta("kinds", m["kinds"])
		root.add_child(mi)
	var solids: Array = job["rail_solids"]
	if solids.is_empty():
		return
	var body: StaticBody3D = root.get_node_or_null("WayThings")
	if body == null:
		body = StaticBody3D.new()
		body.name = "WayThings"
		root.add_child(body)
	for pair: Array in solids:
		var def: Dictionary = Mods.data("street")[pair[0]]
		for s in def.get("solid", []):
			var size: Array = s.get("size", [0.4, 1.0, 0.4])
			var box := BoxShape3D.new()
			var fit: float = (pair[1] as Transform3D).basis.x.length()      # (a fitted piece's length, as a share of its kind's: 1 for the rest)
			box.size = Vector3(float(size[0]) * fit, size[1], size[2])
			var pos: Array = s.get("pos", [0, float(size[1]) * 0.5, 0])
			var cs := CollisionShape3D.new()
			cs.shape = box
			if pair.size() > 2 and not deck_barrier_seams:
				cs.shape = _lapped(box.size, pair[2], pair[3] if pair.size() > 3 else [0.0, 0.0])
			cs.transform = (pair[1] as Transform3D).orthonormalized() * Transform3D(Basis(), Vector3(float(pos[0]) * fit, pos[1], pos[2]))
			body.add_child(cs)


## A box of a barrier that runs on into its neighbour's at the ends asked for (along its own x: [the low end, the high one]), its
## two faces drawn in on the way, so that its corners stand inside the neighbour and no square corner is at the joint (SEAM_LAP).
## A piece beside an opening (one left out where another road crosses the rail) runs on 0.5 m into it: no bridge has one today.
## `bend`: the angle to the neighbour at each end, above 0 where its +z face is on the inside of the bend. The face on the outside
## draws in further, so that it stays inside the neighbour. The one on the inside runs on straight and sinks into the neighbour by
## itself: drawn in, its slant lay a hair behind the corner and turned a car that came to it back instead of along.
func _lapped(size: Vector3, on: Array, bend := [0.0, 0.0]) -> ConvexPolygonShape3D:
	var half := size * 0.5
	var out := PackedVector3Array()
	for e in 2:
		var way := -1.0 if e == 0 else 1.0
		for z: float in [-1.0, 1.0]:
			var inner: float = tan(clampf(bend[e], -1.0, 1.0)) * z
			var draw := clampf(float(SEAM_LAP[2]) - float(SEAM_LAP[1]) * inner, 0.0, half.z * 2.0 - 0.02 if inner < 0.0 else half.z)
			var full := minf(SEAM_LAP[0], 0.0005 / maxf(-inner, 0.0001))      # (on the outside of a bend nothing stands out from the neighbour: half a millimetre at most)
			var cuts: Array = [[half.x + full, half.z, half.y], [half.x + SEAM_LAP[1], half.z - draw, half.y - SEAM_LAP[3]]] if on[e] else [[half.x, half.z, half.y]]
			for c: Array in cuts:
				for y: float in [-half.y, c[2]]:
					out.append(Vector3(way * c[0], y, z * c[1]))
	var shape := ConvexPolygonShape3D.new()
	shape.points = out
	return shape


## The swept rails' material for one finish, "metal|rough" (one for every square: core/baked.gd names it "rails:<key>").
func rail_material(key: String) -> StandardMaterial3D:
	if not _rail_materials.has(key):
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.vertex_color_is_srgb = true
		mat.metallic = float(key.get_slice("|", 0))
		mat.roughness = float(key.get_slice("|", 1))
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		_rail_materials[key] = mat
	return _rail_materials[key]


# A swept rail's place and its "away from the road" at a distance along the stretch: from the
# piece's stations where it has them, else (for the run's ends, outside this square) from the
# stretch's own line. y on the land where the piece stands there, as _along has it.
func _rail_at(st: Array, d: float, reach: float, s: float, paved: float, kerb_w: float, kerb_h: float, deck: bool, off: Vector3) -> Array:
	var at := _station(st, d)
	var mid: Vector3 = at[0]
	var side: Vector3 = at[1]
	var first: float = st[0][2]
	var last: float = st[st.size() - 1][2]
	if (d < first or d > last) and last - first > 0.001:     # (beyond this square: on along the stretch's straight line)
		var dir: Vector3 = (st[st.size() - 1][0] - st[0][0]) / (last - first)
		mid = (st[0][0] + dir * (d - first)) if d < first else (st[st.size() - 1][0] + dir * (d - last))
	var pos := mid + side * reach * s
	if kerb_w > 0.0 and reach > paved:
		pos.y = mid.y + kerb_h
	elif not deck and reach > paved:
		pos.y = mid.y - LIFT if st[0].size() > 3 and st[0][3] else city.height(pos.x + off.x, pos.z + off.z) - off.y
	var away := Vector3(side.x, 0.0, side.z).normalized() * s
	return [pos, away]


## Item 236 (a playtester: guard rails "a procedural asset that follow a path", not "a bunch of
## individually placed assets"): one "pieces" entry whose street kind has a "sweep" drawn as a
## profile swept along the stretch, sampled every sweep.step metres of the stretch (the same
## places in every square, and the square's edges: so a square's part meets the next one's),
## following the land; posts every sweep.posts.every metres; and where a run truly ends (the
## way's end, a junction, a place _along leaves out: another road, a drawn junction's ground) its
## last sweep.end metres turned down into the ground. Where the stretch carries on into the next
## of its own way, the run carries on: the stations' across is mitred at a place, so both meet.
func _sweep_rail(job: Dictionary, p: Dictionary, spec: Dictionary, sweep: Dictionary, st: Array, paved: float, kerb_w: float, kerb_h: float, outer: float, off: Vector3, near: Dictionary, own: int, span_d: Vector2, stretch_len: float, only_side := 0.0) -> void:
	var on := str(spec.get("on", "both"))
	var deck: bool = p["deck"]
	if on == "land" and deck or on == "deck" and not deck:
		return
	var where := str(spec.get("where", "edge"))
	var back := float(spec.get("back", 0.0))
	var median := float(p["median"])
	var reach: float
	var sides: Array = [-1.0, 1.0]
	var lo := span_d.x
	var hi := span_d.y
	var cut_lo := lo > 0.001
	var cut_hi := hi < stretch_len - 0.001
	match where:
		"median":
			if median <= 0.0 or median < float(spec.get("median_min", 0.0)):
				return
			reach = 0.0
			sides = [1.0]
			if cut_junctions:
				var mspan := mouth_span(p)
				if mspan.x > lo + 0.001:
					lo = mspan.x
					cut_lo = true
				if mspan.y < hi - 0.001:
					hi = mspan.y
					cut_hi = true
		"pavement":
			if kerb_w <= 0.0:
				return
			reach = paved + kerb_w + back
		_:
			reach = outer + back
	if where != "median":
		match str(spec.get("sides", "both")):
			"left": sides = [-1.0]
			"right": sides = [1.0]
	if only_side != 0.0:             # (one side a part of the job: item 205)
		if not sides.has(only_side):
			return
		sides = [only_side]
	if hi - lo < 0.1:
		return
	# A stretch end that is no junction's carries the run on into the next stretch of its own
	# way, if that one wears the rail too (on the land, or a deck, as this entry says).
	var open_end := [not cut_lo, not cut_hi]
	for e in 2:
		if open_end[e]:
			var last: int = p.get("last_id", own) if e == 1 else own
			var other := _next_of_way(last, e) if last >= 0 else -1
			open_end[e] = other >= 0 and (on == "both" or (seg[other][7] > 0.5) == (on == "deck"))
	var step := maxf(0.25, float(sweep.get("step", 2.0)))
	var end_len := maxf(0.0, float(sweep.get("end", 4.0)))
	var d0: float = maxf(st[0][2], lo)
	var d1: float = minf(st[st.size() - 1][2], hi)
	if d1 - d0 < 0.01:
		return
	# Samples over the whole stretch (lo to hi), the square's own edges among them.
	var ds: Array = [lo]
	var offset := 0.0
	if own >= 0 and list[seg_way[own]].has("stations"):
		offset = list[seg_way[own]]["stations"][seg_at[own]]
	var dd := floorf((lo + offset) / step) * step + step - offset
	while dd < hi - 0.01:
		ds.append(dd)
		dd += step
	ds.append(hi)
	if p.has("last_id"):
		for station: Array in st:
			if station[2] > lo and station[2] < hi and not ds.has(station[2]):
				ds.append(station[2])
	for edge: float in [d0, d1]:
		if not ds.has(edge):
			ds.append(edge)
	ds.sort()
	var profile: Array = sweep.get("profile", []) if sweep.get("profile") is Array else []
	if profile.size() < 2:
		return
	var top := 0.0
	for q in profile:
		top = maxf(top, float(q[1]))
	var col := Color.from_string(str(sweep.get("color", "#a9adb0")), Color.GRAY)
	var key := "%.2f|%.2f" % [float(sweep.get("metal", 0.0)), float(sweep.get("rough", 0.8))]
	var rmesh: Dictionary = job["rmesh"]
	if not rmesh.has(key):
		rmesh[key] = {"v": PackedVector3Array(), "c": PackedColorArray(), "n": PackedVector3Array(), "kinds": []}
	var m: Dictionary = rmesh[key]
	var short_id := str(spec["id"]).get_slice(":", 1)
	if not (m["kinds"] as Array).has(short_id):
		(m["kinds"] as Array).append(short_id)
	var posts: Dictionary = sweep["posts"] if sweep.get("posts") is Dictionary else {}
	for s: float in sides:
		# Which samples are kept: _along's tests (another road, a drawn junction's ground, a street's carriageway).
		# Only the samples within end_len (and a step) of this square's part are tested (item 205:
		# every sample of the whole stretch was, in each square it crosses, and a motorway stretch
		# came to 16 ms in one frame). One further out changes nothing drawn here: a run's end that
		# far away turns nothing down in d0 to d1, so it is taken as kept.
		var w_lo := d0 - end_len - step
		var w_hi := d1 + end_len + step
		var kept: Array = []
		var samples := {}
		for d: float in ds:
			if d < w_lo or d > w_hi:
				kept.append(true)
				continue
			var ra := _rail_at(st, d, reach, s, paved, kerb_w, kerb_h, deck, off)
			samples[d] = ra
			var w: Vector3 = ra[0] + off
			var ok := not _on_another(own, w, near)
			if ok and where != "median" and in_drawn_ground(w):
				ok = false
			if ok and where != "median" and things_clear and not near.is_empty() and _near_carriageway(near, w, ra[1] * s):
				ok = false
			kept.append(ok)
		# Runs of kept samples; each end a true end (turned down) or one carried on.
		var n := 0
		while n < ds.size():
			if not kept[n]:
				n += 1
				continue
			var a := n
			while n + 1 < ds.size() and kept[n + 1]:
				n += 1
			var b := n
			n += 1
			if b == a:
				continue
			var ra_d: float = ds[a]
			var rb_d: float = ds[b]
			var down_a: bool = a > 0 or not open_end[0]
			var down_b: bool = b < ds.size() - 1 or not open_end[1]
			if rb_d < d0 - 0.001 or ra_d > d1 + 0.001:
				continue
			var from := maxf(ra_d, d0) + sweep_gap
			var to := minf(rb_d, d1) - sweep_gap
			if to - from < 0.01:
				continue
			var row: Array = []          # [pos, away, along, drop]
			for d: float in ds:
				if d < from - 0.001 or d > to + 0.001:
					continue
				row.append(d)
			if row.is_empty() or absf(row[0] - from) > 0.001:
				row.push_front(from)
			if absf(row[row.size() - 1] - to) > 0.001:
				row.append(to)
			var pts: Array = []
			for d: float in row:
				var ra: Array = samples[d] if samples.has(d) else _rail_at(st, d, reach, s, paved, kerb_w, kerb_h, deck, off)
				var e := INF
				if down_a:
					e = minf(e, d - ra_d)
				if down_b:
					e = minf(e, rb_d - d)
				var drop := 0.0 if end_len <= 0.0 else (1.0 - clampf(e / end_len, 0.0, 1.0)) * (top + 0.05)
				pts.append([ra[0], ra[1], drop, d])
			if not is_deck_barrier(spec) and not rail_seams:
				# Its solids, along the same run: upright to half way down a turned-down end, as they always stood there.
				var stood: Array = pts.filter(func(q: Array) -> bool: return (not down_a or q[3] > ra_d + end_len * 0.5 - 0.001) and (not down_b or q[3] < rb_d - end_len * 0.5 + 0.001))
				_lay_solids(job, str(spec["id"]), stood, maxf(0.5, float(spec.get("every", 4.0))), not down_a or from > ra_d + 0.001, not down_b or to < rb_d - 0.001, [from <= sweep_gap + 0.001, to >= stretch_len - sweep_gap - 0.001])
			_sweep_mesh(m, pts, profile, col)
			if not posts.is_empty():
				_sweep_posts(m, pts, posts, st, reach, s, paved, kerb_w, kerb_h, deck, off, offset)
			if keep_sweeps:
				sweeps_made.append({"row": pts.map(func(q: Array) -> Array: return [q[0] + off, q[2]]), "top": top, "id": str(spec["id"]), "a": pts[0][0] + off, "b": pts[pts.size() - 1][0] + off,
					"drop_a": pts[0][2], "drop_b": pts[pts.size() - 1][2], "samples": pts.size(), "side": s, "name": str(p["name"])})


# The profile (each [across, up], across away from the road) swept along the row: a band of
# two triangles for each of the profile's edges between each two samples, closed round.
func _sweep_mesh(m: Dictionary, pts: Array, profile: Array, col: Color) -> void:
	var count := profile.size()
	var area := 0.0
	for i in count:
		var p0: Array = profile[i]
		var p1: Array = profile[(i + 1) % count]
		area += float(p0[0]) * float(p1[1]) - float(p1[0]) * float(p0[1])
	var turn := 1.0 if area > 0.0 else -1.0        # (which side of each edge is outside)
	# (item 205: the arrays taken out of m while they grow, and put back after: m["v"].append(...)
	# on a packed array held in a Dictionary copies the whole of it on every call, and one motorway
	# stretch's rails came to 16 ms in one frame)
	var vv: PackedVector3Array = m["v"]
	var nn: PackedVector3Array = m["n"]
	var cc: PackedColorArray = m["c"]
	m["v"] = PackedVector3Array()
	m["n"] = PackedVector3Array()
	m["c"] = PackedColorArray()
	for j in range(1, pts.size()):
		var A: Array = pts[j - 1]
		var B: Array = pts[j]
		for i in count:
			var q0: Array = profile[i]
			var q1: Array = profile[(i + 1) % count]
			var da := float(q1[0]) - float(q0[0])
			var du := float(q1[1]) - float(q0[1])
			var out2 := Vector2(du, -da).normalized() * turn
			var a0: Vector3 = A[0] + A[1] * float(q0[0]) + Vector3.UP * (float(q0[1]) - float(A[2]))
			var a1: Vector3 = A[0] + A[1] * float(q1[0]) + Vector3.UP * (float(q1[1]) - float(A[2]))
			var b0: Vector3 = B[0] + B[1] * float(q0[0]) + Vector3.UP * (float(q0[1]) - float(B[2]))
			var b1: Vector3 = B[0] + B[1] * float(q1[0]) + Vector3.UP * (float(q1[1]) - float(B[2]))
			var na: Vector3 = ((A[1] as Vector3) * out2.x + Vector3.UP * out2.y).normalized()
			var nb: Vector3 = ((B[1] as Vector3) * out2.x + Vector3.UP * out2.y).normalized()
			# (wound as _quad winds, so the face toward its normal is the front: a two-sided
			# material turns a back face's normal round, and the median wall was drawn dark)
			if (b1 - a0).cross(a1 - a0).dot(na + nb) >= 0.0:
				vv.append_array(PackedVector3Array([a0, a1, b1, a0, b1, b0]))
				nn.append_array(PackedVector3Array([na, na, nb, na, nb, nb]))
			else:
				vv.append_array(PackedVector3Array([a0, b1, a1, a0, b0, b1]))
				nn.append_array(PackedVector3Array([na, nb, na, na, nb, nb]))
			for k in 6:
				cc.append(col)
	m["v"] = vv
	m["n"] = nn
	m["c"] = cc


# The posts: a box every posts.every metres of the stretch (the same places in every square),
# behind the rail, from posts.sink below the land to its height less the run's drop there.
func _sweep_posts(m: Dictionary, pts: Array, posts: Dictionary, st: Array, reach: float, s: float, paved: float, kerb_w: float, kerb_h: float, deck: bool, off: Vector3, offset: float) -> void:
	var every := maxf(0.5, float(posts.get("every", 2.0)))
	var size: Array = posts.get("size", [0.1, 0.15])
	var height := float(posts.get("height", 0.7))
	var sink := float(posts.get("sink", 0.3))
	var behind := float(posts.get("back", 0.1))
	var col := Color.from_string(str(posts.get("color", "#8c9094")), Color.GRAY)
	var from: float = pts[0][3]
	var to: float = pts[pts.size() - 1][3]
	var d := ceilf((from + offset) / every) * every - offset
	var vv: PackedVector3Array = m["v"]      # (taken out while they grow, as in _sweep_mesh: item 205)
	var nn: PackedVector3Array = m["n"]
	var cc: PackedColorArray = m["c"]
	m["v"] = PackedVector3Array()
	m["n"] = PackedVector3Array()
	m["c"] = PackedColorArray()
	while d < to - 0.001:
		var j := 1
		while j < pts.size() - 1 and float(pts[j][3]) < d:
			j += 1
		var f := clampf((d - float(pts[j - 1][3])) / maxf(0.0001, float(pts[j][3]) - float(pts[j - 1][3])), 0.0, 1.0)
		var drop := lerpf(float(pts[j - 1][2]), float(pts[j][2]), f)
		var h := height - drop
		if h > 0.15:
			var ra: Array
			if st[0].size() > 3 and st[0][3]:
				ra = [pts[j - 1][0].lerp(pts[j][0], f), pts[j - 1][1].lerp(pts[j][1], f).normalized()]
			else:
				ra = _rail_at(st, d, reach, s, paved, kerb_w, kerb_h, deck, off)
			var away: Vector3 = ra[1]
			var along := away.cross(Vector3.UP).normalized()
			var c: Vector3 = ra[0] + away * behind
			var hx := float(size[0]) * 0.5
			var hz := float(size[1]) * 0.5
			var y0 := -sink
			var corners: Array = [c - away * hx - along * hz, c + away * hx - along * hz, c + away * hx + along * hz, c - away * hx + along * hz]
			for i in 4:
				var p0: Vector3 = corners[i]
				var p1: Vector3 = corners[(i + 1) % 4]
				var nrm := ((p0 + p1) * 0.5 - c).normalized()
				var v := [p0 + Vector3.UP * y0, p1 + Vector3.UP * y0, p1 + Vector3.UP * h, p0 + Vector3.UP * h]
				vv.append_array(PackedVector3Array([v[0], v[1], v[2], v[0], v[2], v[3]]))
				for k in 6:
					nn.append(nrm)
					cc.append(col)
			var t := [corners[0] + Vector3.UP * h, corners[1] + Vector3.UP * h, corners[2] + Vector3.UP * h, corners[3] + Vector3.UP * h]
			vv.append_array(PackedVector3Array([t[0], t[1], t[2], t[0], t[2], t[3]]))
			for k in 6:
				nn.append(Vector3.UP)
				cc.append(col)
		d += every
	m["v"] = vv
	m["n"] = nn
	m["c"] = cc


func _finish_lamps(job: Dictionary) -> void:
	var root: Node3D = job["root"]
	var lamps: Dictionary = job["lamps"]
	var lamp_body: StaticBody3D = null
	var dir := str(city.map.get("mod_dir", Mods.dir_of("base")))
	for key: String in lamps:
		if lines != null and not lines.list.is_empty():
			# (none stands up through a line's deck: L10; a lamp is under LAMP_REACH tall)
			var off: Vector3 = job["off"]
			lamps[key][2] = lamps[key][2].filter(func(xf: Transform3D) -> bool:
				var w := xf.origin + off
				return not lines.overhead(w.x, w.z, w.y, LAMP_REACH))
		if lamps_under_ways:
			# (nor up through another way's carriageway over its foot: north_south's median lamps stood
			# through the ring's deck where it crosses 5.6 m over them; item 159, tools/lanes.gd)
			var off2: Vector3 = job["off"]
			lamps[key][2] = lamps[key][2].filter(func(xf: Transform3D) -> bool:
				return not way_overhead(xf.origin + off2, WAY_LAMP_REACH))
		if lamps[key][2].is_empty():
			continue
		if lamp_body == null:
			lamp_body = StaticBody3D.new()
			lamp_body.name = "WayLamps"
			root.add_child(lamp_body)
		city.lamp_material()
		city._stand_lamps(lamp_body, lamps[key][2], city.model_path(lamps[key][0], dir), "Lamps", lamps[key][1])
	job["lamp_body"] = lamp_body


## The kerbs' shapes, KERB_BATCH at a time. True once all are in.
func _finish_kerbs(job: Dictionary) -> bool:
	var kerb_shapes: Array = job["kerb_shapes"]
	if kerb_shapes.is_empty():
		return true
	var root: Node3D = job["root"]
	var body: Node = job["kerb_body"]
	if body == null:
		# The kerbs go into the square's one body for its ways' things. A square with kerbs but
		# no street things on its ways (an avenue on land: its parapets are on decks only) puts
		# them in its lamps' body, its decks' or its cut's walls': a body of their own only where it has none.
		body = root.get_node_or_null("WayThings")
		if body == null:
			body = job["lamp_body"] if job["lamp_body"] != null else job["decks"]
		if body == null:
			body = root.get_node_or_null("WayWalls")      # (a cut's walls: its body is the square's only one then)
		if body == null:
			body = StaticBody3D.new()
			body.name = "WayThings"
			root.add_child(body)
		body.set_meta("kerbs", true)          # (a car's steered wheel on a kerb's face is turned by it: core/vehicle.gd)
		var kerb_grind: Array = job["kerb_grind"]
		if not kerb_grind.is_empty():       # the kerbs' lips are edges a board grinds (core/skate.gd)
			var had: Array = body.get_meta("grind", [])
			body.set_meta("grind", had + kerb_grind)
			body.add_to_group("grinds")
		job["kerb_body"] = body
	var from: int = job["kerbs_at"]
	var to := mini(from + KERB_BATCH, kerb_shapes.size())
	for n in range(from, to):
		var cs := CollisionShape3D.new()
		cs.name = "Kerb%d" % n          # (a name of its own: Godot renames a sibling's double)
		var shape: Shape3D = kerb_shapes[n]
		cs.shape = shape
		body.add_child(cs)
	job["kerbs_at"] = to
	return to >= kerb_shapes.size()


## A deck's piers (item 18; Windows 49: "No bridge has piers"), as its look's "piers" says:
## a bent (its columns, and a cap beam across under the deck) every "every" metres or so along
## the stretch, and at its far end where the next stretch is a deck too, counted from its start
## so that each square stands the same ones whichever builds them; a square stands those whose place lies in its piece. Each column stands on
## the land, or the river's bed (the land under water), sunk "sink" into it, and is solid: a
## box in the deck's own body, so a pier adds shapes and no body. A bent is moved along, up to
## "shift" of "every", until no column comes within "clear" m of a road below (another way, or
## a square's street, at the land's height); where none can be found it is left out. The cap
## is left out where a road runs under it. None where the deck is under "min_height" up.
func _piers(p: Dictionary, spec: Dictionary, st: Array, outer: float, off: Vector3, mesh: Dictionary, body: StaticBody3D) -> void:
	var id: int = edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
	if id < 0:
		return
	var a := flat(p["ends"][0])
	var b := flat(p["ends"][1])
	var length := a.distance_to(b)
	var every := maxf(4.0, float(spec.get("every", 30.0)))
	var n := maxi(1, roundi(length / every))
	var step := length / n
	# A deck is drawn as stretches of about a square each (40 m), so most bents stand at the
	# joints between two deck stretches of the way: the one ending there stands it. A stretch's
	# end on the bank (the next stretch on the land) stands none: the land holds it.
	var sg: PackedFloat32Array = seg[id]
	var b_is_seg_end := Vector2(sg[2], sg[3]).distance_to(b) < Vector2(sg[0], sg[1]).distance_to(b)
	var next := _next_of_way(id, 1 if b_is_seg_end else 0)
	var joint: bool = next >= 0 and seg[next][7] > 0.5
	var lo: float = st[0][2]
	var hi: float = st[st.size() - 1][2]
	var size: Array = spec.get("size", [1.4, 1.4]) if spec.get("size") is Array else [1.4, 1.4]
	var hx := float(size[0]) * 0.5
	var hz := float(size[1]) * 0.5
	var across: Array = spec.get("across", [0.0]) if spec.get("across") is Array else [0.0]
	var cap := float(spec.get("cap", 0.0))
	var col := Color.from_string(str(spec.get("color", "#8f8c84")), Color.GRAY)
	var min_h := float(spec.get("min_height", 2.5))
	var clear := float(spec.get("clear", 1.0))
	var sink := float(spec.get("sink", 1.5))
	var reach := float(spec.get("shift", 0.4)) * every
	var dir := (b - a) / maxf(length, 0.001)
	var side2 := Vector2(-dir.y, dir.x)
	var along3 := Vector3(dir.x, 0.0, dir.y)
	var side3 := Vector3(side2.x, 0.0, side2.y)
	var way: Dictionary = list[seg_way[id]]
	for i in range(1, n + (1 if joint else 0)):
		var nominal := i * step
		if nominal < lo or nominal > hi or (nominal == hi and hi < length - 0.01):
			continue
		# A curve can put many deck joints between two supports. Keep the
		# regular spacing along the ramp, passing over the intervening joints.
		if way.has("stations") and joint and i == n:
			var start: float = way["stations"][seg_at[id]]
			var end: float = way["stations"][seg_at[id] + 1]
			if roundi(start / every) == roundi(end / every):
				if keep_piers:
					piers_left.append({"at": Vector3(b.x, city.height(b.x, b.y), b.y), "own": id,
						"name": str(p["name"]), "why": "between scheduled supports on the curve"})
				continue
		var near: Dictionary = _carriageways_near(id, p["line"], outer)
		var tries: Array = [0.0]
		var o := 2.0
		while o <= reach + 0.001:
			tries.append(o)
			tries.append(-o)
			o += 2.0
		var stood := false
		var low_under := false
		for shift: float in tries:
			var d := nominal + shift
			if d < 2.0 or d > length + (2.0 if joint and not way.has("stations") else 0.0):
				continue
			var c := a + dir * d
			var top: float = height_on(p["ends"][0], p["ends"][1], c.x, c.y) + pier_lift - DECK_THICK      # (the underside of the deck as drawn, deck_lift over its solid: 8 cm of daylight showed over every pier)
			var feet: Array = []         # [middle (Vector2), lowest land under it]
			var ok := true
			for f in across:
				var m: Vector2 = c + side2 * float(f) * outer
				var low := INF
				var high := -INF
				for u: float in [-1.0, 0.0, 1.0]:
					for v: float in [-1.0, 0.0, 1.0]:
						var q: Vector2 = m + side2 * u * (hx + clear) + dir * v * (hz + clear)
						var g: float = city.height(q.x, q.y)
						low = minf(low, g)
						high = maxf(high, g)
						if piers_clear and in_carriageway(near, Vector3(q.x, g, q.y)):
							ok = false
				if top - high < min_h:
					ok = false
					low_under = true
				if not ok:
					break
				feet.append([m, low])
			if not ok:
				continue
			stood = true
			# The cap: across the deck's width, unless a road runs under it.
			var capped := cap > 0.0
			if capped and piers_clear:
				var x := -outer
				while x <= outer and capped:
					for v: float in [-1.0, 1.0]:
						var q: Vector2 = c + side2 * x + dir * v * hz * 1.2
						if in_carriageway(near, Vector3(q.x, city.height(q.x, q.y), q.y)):
							capped = false
					x += 1.0
			for foot: Array in feet:
				var m: Vector2 = foot[0]
				var bottom: float = foot[1] - sink
				_pier_box(mesh, body, Vector3(m.x, 0.0, m.y) - off, side3, along3, hx, hz, bottom - off.y, top - off.y, col, false)
				if keep_piers:
					piers_made.append({"at": Vector3(m.x, city.height(m.x, m.y), m.y), "top": top, "bottom": bottom, "size": Vector2(hx * 2.0, hz * 2.0),
						"side": side3, "along": along3, "own": id, "name": str(p["name"]), "cap": capped})
			if capped:
				_pier_box(mesh, body, Vector3(c.x, 0.0, c.y) - off, side3, along3, outer, hz * 1.2, top - cap - off.y, top - off.y, col.darkened(0.08), true)
			break
		if keep_piers and not stood:
			var q := a + dir * nominal
			piers_left.append({"at": Vector3(q.x, city.height(q.x, q.y), q.y), "own": id, "name": str(p["name"]),
				"why": "the land is under %.1f m below the deck's underside" % min_h if low_under else "a road below"})


# One box of a pier, drawn (its four sides, and its underside if `under`) and solid in `body`.
func _pier_box(mesh: Dictionary, body: StaticBody3D, mid: Vector3, side: Vector3, along: Vector3, hx: float, hz: float, y0: float, y1: float, col: Color, under: bool) -> void:
	var c: Array = []
	for s: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		c.append(mid + side * s.x * hx + along * s.y * hz)
	for k in 4:
		var p0: Vector3 = c[k]
		var p1: Vector3 = c[(k + 1) % 4]
		var facing := ((p0 + p1) * 0.5 - mid).normalized()
		_quad(mesh, Vector3(p0.x, y0, p0.z), Vector3(p1.x, y0, p1.z), Vector3(p0.x, y1, p0.z), Vector3(p1.x, y1, p1.z), col, facing)
	if under:
		_quad(mesh, Vector3(c[0].x, y0, c[0].z), Vector3(c[1].x, y0, c[1].z), Vector3(c[3].x, y0, c[3].z), Vector3(c[2].x, y0, c[2].z), col, Vector3.DOWN)
	var box := BoxShape3D.new()
	box.size = Vector3(hx * 2.0, y1 - y0, hz * 2.0)
	var cs := CollisionShape3D.new()
	cs.name = "Pier%d" % body.get_child_count()
	cs.shape = box
	cs.transform = Transform3D(Basis(side, Vector3.UP, -along), Vector3(mid.x, (y0 + y1) * 0.5, mid.z))
	body.add_child(cs)


## The junctions' records (core/junctions.gd), made the first time they are asked for, and
## which of them are drawn: one where a way comes in, no arm of it a deck. A junction of the
## squares' streets alone is the ground shader's until the streets are ways (Part 2).
func junction_records():
	if junctions == null:
		junctions = load("res://core/junctions.gd").new()
		junctions.setup(city)
		_junctions_in.clear()
		var n := 0
		for j: Vector2i in junctions.records:
			var rec: Dictionary = junctions.records[j]
			rec["drawn"] = draw_junctions and _drawable(rec)
			rec["n"] = n
			n += 1
			if not rec["drawn"] and draw_junctions:
				_record_mouth_side(rec)
			if rec["drawn"]:
				var k := Vector2i(roundi(rec["at"].x / city.cell_size), roundi(rec["at"].y / city.cell_size))
				if not in_cell.has(k):       # (a place on a squares' corner: drawn with a square its ways cross, which every tool builds)
					for dk: Vector2i in [Vector2i(-1, 0), Vector2i(0, -1), Vector2i(-1, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1)]:
						var q: Vector2 = (Vector2(k + dk) * city.cell_size)
						if in_cell.has(k + dk) and absf(q.x - rec["at"].x) <= city.cell_size * 0.5 + 0.01 and absf(q.y - rec["at"].y) <= city.cell_size * 0.5 + 0.01:
							k = k + dk
							break
				if not _junctions_in.has(k):
					_junctions_in[k] = []
				_junctions_in[k].append(rec)
				# An arm whose join lies past its first stretch (a curve of short stretches, the
				# circle): the stretches after it along its way are taken from there on too.
				for arm: Dictionary in rec["arms"]:
					if not arm["cut"] or int(arm["way"]) < 0:
						continue
					# A long junction's straight wedge cannot take a curved slip past
					# its first bend. Stop the paving cut there, keeping the wait line.
					if arm["kind"] == "ramp" and list[arm["way"]].has("stations") and arm["join"] > arm["reach"]:
						arm["paving_join"] = arm["reach"]
						continue
					var left: float = float(arm["join"]) - float(arm["reach"])
					var prev: Vector2i = j
					var at: Vector2i = arm["to"]
					var steps := 0
					while left > 0.0 and not junctions.records.has(at) and steps < 16:
						var next: Array = junctions._arm_keys(at)
						if next.size() != 2:
							break
						var on: Vector2i = next[0] if next[0] != prev else next[1]
						var key = city._road_key(at, on)
						if not _clip_from.has(key) or float(_clip_from[key][1]) < left:
							_clip_from[key] = [at, left]
						left -= flat(at).distance_to(flat(on))
						prev = at
						at = on
						steps += 1
	return junctions


# Short curves keep their mitres instead of drawing a straight junction wedge.
# Find the joining arm's side in run order, even at an equal-priority meeting.
func _record_mouth_side(rec: Dictionary) -> void:
	if rec.arms.size() != 3:
		return
	for arm: Dictionary in rec.arms:
		if arm.way < 0 or not _kerbed(arm):
			continue
		var road: Dictionary = list[arm.way]
		if not road.closed or not road.has("sampled"):
			continue
		var id: int = edges[city._road_key(rec.key, arm.to)]
		if seg_keys[id][0] != rec.key:
			continue
		var across := _across(id, 0.0)
		for branch: Dictionary in rec.arms:
			if branch.way == arm.way or branch.way < 0:
				continue
			var joining: Dictionary = list[branch.way]
			if joining.closed or (joining["keys"][0] != rec.key and joining["keys"][-1] != rec.key):
				continue
			var side := signf(Vector2(across.x, across.z).dot(branch.dir))
			if side != 0.0:
				_mouth_sides[rec.key] = {"road": arm.way, "branch": branch.way, "side": side}


# A joining stretch's round end must not eat the far shoulder of the through road.
func _mouth_side(own: int, other: int) -> float:
	if own >= 0 and not _mouth_sides.is_empty() and list[seg_way[own]].closed:
		var branch: Dictionary = list[seg_way[other]]
		var keys: Array = branch["keys"]
		# A curved approach can have several samples inside its mouth.
		for key: Vector2i in [keys[0], keys[-1]]:
			var mouth: Dictionary = _mouth_sides.get(key, {})
			if not mouth.is_empty() and mouth.road == seg_way[own] and mouth.branch == seg_way[other]:
				var at := flat(key)
				var a := flat(seg_keys[other][0])
				var b := flat(seg_keys[other][1])
				if minf(at.distance_to(a), at.distance_to(b)) <= branch.width:
					return mouth.side
	return 0.0


# Does a deck that leaves a junction lie level with the land there, as far as the junction's ground goes (a town's bridge
# that starts at its last corner: Main's at Water Street, Oxgate)?
func _deck_meets(rec: Dictionary, a: Dictionary) -> bool:
	for d: float in [0.0, float(a["join"])]:
		var q: Vector2 = rec["at"] + a["dir"] * d
		if absf(height_on(rec["key"], a["to"], q.x, q.y) - city.height(q.x, q.y)) > 0.05:
			return false
	return true


func _drawable(rec: Dictionary) -> bool:
	var a_way := false
	for a: Dictionary in rec["arms"]:
		if int(a["way"]) >= 0:
			a_way = true
			if is_deck(rec["key"], a["to"]) and not (ramped(rec) and _deck_meets(rec, a)):
				return false
			if list[int(a["way"])]["closed"] and float(a["reach"]) < BEND_SHORT:
				return false         # (a closed way of short stretches, the circle, bends inside its junctions' ground, and the record's arms run straight along their first stretch: left to the old drawing until they follow the bends, Iteration 173; the ring's stretches are long, and it is drawn)
	return a_way


## How far along a stretch (from key a to key b, `len` long) it is drawn: [from, to] metres
## from a. A drawn junction at an end takes the stretch from its join out (N5), unless the
## stretch is a through road's (N3), which runs on through.
func drawn_span(a: Vector2i, b: Vector2i, len: float) -> Vector2:
	var out := Vector2(0.0, len)
	if junctions == null or not draw_junctions:
		return out
	var past = _clip_from.get(city._road_key(a, b))
	if past != null:
		if past[0] == a:
			out.x = maxf(out.x, float(past[1]))
		else:
			out.y = minf(out.y, len - float(past[1]))
	for end in 2:
		var j: Vector2i = a if end == 0 else b
		var other: Vector2i = b if end == 0 else a
		var rec: Dictionary = junctions.records.get(j, {})
		if not rec.get("drawn", false):
			continue
		for arm: Dictionary in rec["arms"]:
			if arm["to"] == other and arm["cut"]:
				var d: float = float(arm.get("paving_join", arm["join"])) + join_short
				if end == 0:
					out.x = maxf(out.x, d)
				else:
					out.y = minf(out.y, len - d)
	return out


# Facing away from this junction, which shoulder can carry its stripe straight through?
func _intact_shoulder(key: Vector2i, other: Vector2i) -> float:
	if junctions == null:
		return 0.0
	var rec: Dictionary = junctions.records.get(key, {})
	if not rec.get("through", false) or rec["gaps"].size() != 1:
		return 0.0
	var first: Dictionary = rec["arms"][rec["through_arms"][0]]
	var gap := float(rec["gaps"][0]["side"])
	return -gap if first["to"] == other else gap


## A through road's gaps on this stretch (N3): each [s (-1 or +1, the side as build() counts
## it), from, to] in metres from key a, where the junction draws that side's ground.
func through_gaps(a: Vector2i, b: Vector2i, len: float) -> Array:
	var out: Array = []
	if junctions == null or not draw_junctions:
		return out
	for end in 2:
		var j: Vector2i = a if end == 0 else b
		var other: Vector2i = b if end == 0 else a
		var rec: Dictionary = junctions.records.get(j, {})
		if not rec.get("drawn", false) or not rec["through"]:
			continue
		var arms: Array = rec["arms"]
		var ia: int = rec["through_arms"][0]
		var ib: int = rec["through_arms"][1]
		var along := 0.0
		if arms[ia]["to"] == other:
			along = 1.0
		elif arms[ib]["to"] == other:
			along = -1.0
		else:
			continue
		for g: Dictionary in rec["gaps"]:
			var lo := minf(along * float(g["from"]), along * float(g["to"]))
			var hi := maxf(along * float(g["from"]), along * float(g["to"]))
			if hi <= 0.0:
				continue
			var side := float(g["side"]) * along     # +1: the side the arm's left (core/junctions.gd's li) is on, which is build()'s +s along the arm
			if end == 0:
				out.append([side, maxf(lo, 0.0), hi])
			else:
				out.append([-side, len - hi, len - maxf(lo, 0.0)])
	return out


# [d0, d1] less the gaps on side s, as spans.
static func _less_gaps(d0: float, d1: float, gaps: Array, s: float) -> Array:
	var spans: Array = [Vector2(d0, d1)]
	for g: Array in gaps:
		if float(g[0]) != s:
			continue
		var next: Array = []
		for sp: Vector2 in spans:
			if g[2] <= sp.x or g[1] >= sp.y:
				next.append(sp)
				continue
			if g[1] > sp.x:
				next.append(Vector2(sp.x, g[1]))
			if g[2] < sp.y:
				next.append(Vector2(g[2], sp.y))
		spans = next
	return spans


func _bends_inside(a: Dictionary, rec: Dictionary) -> bool:
	if int(a["way"]) < 0 or float(a["join"]) < float(a["reach"]) - 0.01:
		return false
	if junctions.records.has(a["to"]):
		return false                     # (it ends at the next junction, it does not bend)
	var nexts: Array = junctions._arm_keys(a["to"])
	if nexts.size() != 2:
		return false
	var on: Vector2i = nexts[0] if nexts[0] != rec["key"] else nexts[1]
	var u: Vector2 = (city.corner_flat(on) - city.corner_flat(a["to"])).normalized()
	return u.dot(a["dir"]) < cos(deg_to_rad(2.0))


## Item 80, second pass: is the end of the stretch from j towards n one where nothing kerbed
## carries its kerb on? True where every other arm at j is a way with no kerb (a town street
## that runs on as a country road: Stanehollow's) or there is none (a way that just ends), so
## the junction draws no corner there and the stretch's kerb comes down to the road (as at a
## cut, over DROP) instead of stopping at full height. A street of the squares at j is the
## block's to pave: not bare. --tighten-make=wayend: never bare, and those ends must be found.
func _bare_end(j: Vector2i, n: Vector2i, any := false) -> bool:
	if not drop_way_ends and not any:
		return false
	for m: Vector2i in city.arms(j):     # (every place, not only the junctions' records, which need three arms)
		if m == j or m == n:
			continue
		if way_of(j, m) == null:
			return false                 # (a street of the squares)
		if look_of(look_name_at(j, m)).get("kerb") is Dictionary:
			return false
	return true


func _kerbed(a: Dictionary) -> bool:
	return float(a["kerb_w"]) > 0.0 and float(a["kerb_h"]) > 0.0 and float(a["outer"]) > float(a["paved"]) + float(a["kerb_w"]) * 0.5


# Is a made fault of tools/tighten.gd asked for (--tighten-make=a,b,...)?
static func _made(what: String) -> bool:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--tighten-make=") and Array(arg.get_slice("=", 1).split(",")).has(what):
			return true
	return false


# Does the ground draw a block's pavement ring at this place (inside a square, off its streets)?
func _ring_at(q: Vector2) -> bool:
	var k := Vector2i(roundi(q.x / city.cell_size), roundi(q.y / city.cell_size))
	if not city.cells.has(k):
		return false
	var block: Dictionary = city.cells[k]["block"]
	if block.get("ways_through", false) or not block.get("pavement_ring", true):
		return false
	var inner: float = city.cell_size * 0.5 - city.ROAD_HALF
	return absf(q.x - k.x * city.cell_size) < inner and absf(q.y - k.y * city.cell_size) < inner


func _jy(p: Vector2) -> float:
	return city.height(p.x, p.y) + LIFT


# A drawn junction's ground, as polygons: its pieces, less a through road's own strip.
func _junction_polys(rec: Dictionary) -> Array:
	var polys: Array = []
	for piece: Dictionary in rec["pieces"]:
		polys.append(piece["outline"])
	if rec["through"]:
		var strip := _through_strip(rec)
		var cut: Array = []
		for poly: PackedVector2Array in polys:
			cut.append_array(Geometry2D.clip_polygons(poly, strip))
		polys = cut
	# Cut the curved paving out of the straight junction wedge, as for a
	# through strip. The same mitres meet the asphalt on both sides.
	for arm: Dictionary in rec["arms"]:
		if not arm.has("paving_join"):
			continue
		var way: Dictionary = list[arm["way"]]
		var ids: PackedInt32Array = way["segs"]
		var forward: bool = way["keys"][0] == rec["key"]
		var distance: float = arm["reach"]
		for i in range(1, ids.size()):
			var id: int = ids[i if forward else -1 - i]
			var ends: Array = seg_keys[id]
			var a := flat(ends[0])
			var b := flat(ends[1])
			var da := _across(id, 0.0)
			var db := _across(id, 1.0)
			var left := Vector2(da.x, da.z) * float(arm["paved"])
			var right := Vector2(db.x, db.z) * float(arm["paved"])
			var strip := PackedVector2Array([a - left, b - right, b + right, a + left])
			var rest: Array = []
			for poly: PackedVector2Array in polys:
				rest.append_array(Geometry2D.clip_polygons(poly, strip))
			polys = rest
			distance += a.distance_to(b)
			if distance > arm["join"] + float(arm["paved"]):
				break
	return polys


## A drawn junction's surface, as triangles ([a, b, c], each a Vector3 in the world): its ground's
## polygons triangulated, each corner LIFT over the land. Item 638: on a long junction (a slip's
## nose reaches 60 to 95 m up it) a triangle from corner to corner lay under the land between, and
## the grass came through the road; so a triangle's side is halved where the land along it stands
## DRAPE_TOL over the straight line between its ends, and a triangle with none to halve is split at
## its middle where the land stands over it there (_drape). (tools/ramp_ends.gd reads the same.)
func junction_surface(rec: Dictionary, polys = null) -> Array:
	var out: Array = []
	for poly: PackedVector2Array in (polys if polys != null else _junction_polys(rec)):
		if absf(_area2(poly)) < 0.01:
			continue
		var tri := Geometry2D.triangulate_polygon(poly)
		for n in range(0, tri.size(), 3):
			var v: Array = []
			for m in 3:
				var q: Vector2 = poly[tri[n + m]]
				v.append(Vector3(q.x, _jy(q), q.y))
			if drape_junctions:
				_drape(v[0], v[1], v[2], out, 0)
			else:
				out.append(v)
	return out


## The back of the ways' two-sided material goes black in daylight. Face the
## surface up at slips, ramps and the map's marked runs of street corners.
func junction_faces_up(rec: Dictionary) -> bool:
	var j: Vector2i = rec["key"]
	if _slips.has(j) or ramped(rec):
		return true
	var jm = city.map.get("junctions") if "map" in city and city.map is Dictionary else null
	if jm is Dictionary and jm.get("face_up") is Array:
		for box in jm["face_up"]:
			if box is Array and box.size() == 4 and j.x >= int(box[0]) and j.x <= int(box[2]) and j.y >= int(box[1]) and j.y <= int(box[3]):
				return true
	return false


const DRAPE_TOL := 0.01     # a junction's surface is bent where the land would stand this far over it...
const DRAPE_LEAST := 2.0    # ...on a side longer than this (the ground's own mesh is drawn in 2 m steps)
const DRAPE_DEPTH := 12
var drape_junctions := not OS.get_cmdline_user_args().has("--ramp-ends-break=flat")   # (item 638: corner to corner again, for tools/ramp_ends.gd to find buried)


# Does the land along a side stand over the straight line between its ends? Decided by the side
# alone (both its triangles halve it or neither: no crack between them).
func _side_bends(a: Vector3, b: Vector3) -> bool:
	if a.x > b.x or a.x == b.x and a.z > b.z:
		var t := a
		a = b
		b = t
	if Vector2(a.x, a.z).distance_to(Vector2(b.x, b.z)) <= DRAPE_LEAST:
		return false
	for t: float in [0.25, 0.5, 0.75]:
		var q := a.lerp(b, t)
		if _jy(Vector2(q.x, q.z)) - q.y > DRAPE_TOL:
			return true
	return false


func _mid(a: Vector3, b: Vector3) -> Vector3:
	var q := (a + b) * 0.5
	return Vector3(q.x, _jy(Vector2(q.x, q.z)), q.z)


func _drape(a: Vector3, b: Vector3, c: Vector3, out: Array, depth: int) -> void:
	if depth >= DRAPE_DEPTH:
		out.append([a, b, c])
		return
	var ab := _side_bends(a, b)
	var bc := _side_bends(b, c)
	var ca := _side_bends(c, a)
	var d := depth + 1
	if ab and bc and ca:
		var p := _mid(a, b)
		var q := _mid(b, c)
		var r := _mid(c, a)
		_drape(a, p, r, out, d)
		_drape(p, b, q, out, d)
		_drape(r, q, c, out, d)
		_drape(p, q, r, out, d)
	elif ab and bc:
		var p := _mid(a, b)
		var q := _mid(b, c)
		_drape(p, b, q, out, d)
		_drape(a, p, q, out, d)
		_drape(a, q, c, out, d)
	elif bc and ca:
		_drape(b, c, a, out, depth)       # (the same three, turned round)
	elif ca and ab:
		_drape(c, a, b, out, depth)
	elif ab:
		var p := _mid(a, b)
		_drape(a, p, c, out, d)
		_drape(p, b, c, out, d)
	elif bc:
		_drape(b, c, a, out, depth)
	elif ca:
		_drape(c, a, b, out, depth)
	else:
		# no side to halve: split at the middle if the land stands over the triangle there and it is big enough to matter
		var m := (a + b + c) / 3.0
		var area := absf((Vector2(b.x, b.z) - Vector2(a.x, a.z)).cross(Vector2(c.x, c.z) - Vector2(a.x, a.z))) * 0.5
		if area > DRAPE_LEAST * DRAPE_LEAST and _jy(Vector2(m.x, m.z)) - m.y > DRAPE_TOL:
			var mm := Vector3(m.x, _jy(Vector2(m.x, m.z)), m.z)
			_drape(a, b, mm, out, d)
			_drape(b, c, mm, out, d)
			_drape(c, a, mm, out, d)
		else:
			out.append([a, b, c])


## One junction drawn from its record (N6, N7): its ground as one surface in the colour of
## its highest arm, and for each corner whose two arms have kerbs, one kerb and pavement from
## one arm's join round the arc to the next arm's join (a through road's arm: its tangent
## point, where its own kerb's gap ends), made solid from the same line.
func _draw_junction(rec: Dictionary, mesh: Dictionary, kerb_shapes: Array, off: Vector3, plain: Color) -> void:
	var arms: Array = rec["arms"]
	var at: Vector2 = rec["at"]
	var top: Dictionary = arms[0]
	for a: Dictionary in arms:
		if (int(a["way"]) >= 0 and int(top["way"]) < 0) or (int(a["way"]) >= 0) == (int(top["way"]) >= 0) and int(a["rank"]) > int(top["rank"]):
			top = a
	var look := look_of(str(top.get("look", top["kind"])))
	var surface: Dictionary = look["surface"] if look.get("surface") is Dictionary else {}
	if ramped(rec):                      # (a town road's corner is the town's own gray, though a country road meets it there)
		for a: Dictionary in rec["arms"]:
			var worn := look_of(str(a.get("look", a["kind"])))
			if int(a["way"]) >= 0 and worn.get("kerb") is Dictionary and worn["kerb"].get("ramps") is Dictionary and worn.get("surface") is Dictionary:
				surface = worn["surface"]
	var col := Color.from_string(str(surface.get("color", "")), plain)
	var own: int = -1000 - int(rec["n"])
	var name := "the junction at %s" % [rec["key"]]
	# N6: the surface, one piece (a through road: one each side an arm joins, less the through
	# road's own strip, which runs on through and where it bends a little at the place, its
	# mitre reaches past the straight edge the record closes the side along).
	var polys := _junction_polys(rec)
	var face_up := junction_faces_up(rec)
	for t: Array in junction_surface(rec, polys):
		_tri(mesh, t[0] - off, t[1] - off, t[2] - off, col, face_up)
	if keep_drawn:
		for poly: PackedVector2Array in polys:
			if absf(_area2(poly)) >= 0.01:
				drawn.append({"what": "paving", "own": own, "name": name, "poly": poly, "y": _jy(at)})
	if not corner_pieces:
		return
	var ramp_done: Array = _ramp_corners(rec, mesh, off, col) if ramped(rec) else []
	# N7: kerbs and pavements, corner by corner.
	for c: Dictionary in rec["corners"]:
		if c["kind"] == "open" or ramp_done.has((rec["corners"] as Array).find(c)):
			continue
		var pair := _corner_arms(rec, c)
		if pair.is_empty():
			continue
		var ai: Dictionary = pair[0]
		var aj: Dictionary = pair[1]
		var ui: Vector2 = ai["dir"]
		var uj: Vector2 = aj["dir"]
		var li := Vector2(-ui.y, ui.x)
		var rj := Vector2(uj.y, -uj.x)
		var ji: float = float(ai["join"]) if ai["cut"] else float(c["d_i"]) + float(c["t"])
		var jj: float = float(aj["join"]) if aj["cut"] else float(c["d_j"]) + float(c["t"])
		var line := PackedVector2Array([at + ui * ji + li * float(ai["paved"])])
		if c["kind"] == "corner":
			line.append_array(c["arc"])
		else:
			line.append(c["point"])
		line.append(at + uj * jj + rj * float(aj["paved"]))
		var kline := PackedVector2Array()
		for q in line:
			if kline.is_empty() or kline[-1].distance_to(q) > 0.01:
				kline.append(q)
		if kline.size() < 2:
			continue
		var back: Vector2 = c["back"] if c["kind"] == "corner" else _meet(at + li * float(ai["outer"]), ui, at + rj * float(aj["outer"]), uj)
		var bi: Vector2 = at + ui * ji + li * float(ai["outer"])
		var bj: Vector2 = at + uj * jj + rj * float(aj["outer"])
		# The kerb's back line: the kerb line moved out (away from the road) by the kerb's width,
		# which changes evenly from one arm's to the other's.
		var n_pts := kline.size()
		var normals: Array = []
		for m in n_pts - 1:
			var d := (kline[m + 1] - kline[m]).normalized()
			normals.append(Vector2(d.y, -d.x))
		if (normals[0] as Vector2).dot(li) < 0.0:
			for m in normals.size():
				normals[m] = -normals[m]
		var kback := PackedVector2Array()
		var hs: Array = []
		# Each end's height: the arm's kerb, or 0 where the corner meets a street with no pavement
		# beside it (end_h, _corner_arms: item 80, the kerb dropped to the road there, not ended in
		# mid-air); between them by the angle round the place (the kerb and its pavement alike).
		var h_i: float = float(ai.get("end_h", ai["kerb_h"]))
		var h_j: float = float(aj.get("end_h", aj["kerb_h"]))
		var a_i: float = (kline[0] - at).angle()
		var turn_ij: float = wrapf((kline[-1] - at).angle() - a_i, -PI, PI)
		var h_at := func(q: Vector2) -> float:
			if absf(turn_ij) < 0.001 or h_i == h_j:
				return (h_i + h_j) * 0.5 if h_i == h_j else h_i
			return lerpf(h_i, h_j, clampf(wrapf((q - at).angle() - a_i, -PI, PI) / turn_ij, 0.0, 1.0))
		for m in n_pts:
			var f := float(m) / float(n_pts - 1)
			var w := lerpf(float(ai["kerb_w"]), float(aj["kerb_w"]), f)
			hs.append(h_at.call(kline[m]) if h_i != h_j else h_i)
			var nv: Vector2
			if m == 0:
				nv = normals[0]
			elif m == n_pts - 1:
				nv = normals[-1]
			else:
				var both: Vector2 = normals[m - 1] + normals[m]
				nv = both.normalized() / maxf(0.5, both.normalized().dot(normals[m])) if both.length() > 0.01 else normals[m]
			kback.append(kline[m] + nv * w)
		var kerb_col := Color.from_string(str((look_of(str(ai.get("look", ai["kind"]))).get("kerb", {}) as Dictionary).get("color", "#a19e95")), Color.GRAY)
		var walk_col := Color.from_string(str((look_of(str(ai.get("look", ai["kind"]))).get("kerb", {}) as Dictionary).get("pavement_color", "#8d8d88")), Color.GRAY)
		for m in n_pts - 1:
			var a0 := Vector3(kline[m].x, _jy(kline[m]), kline[m].y) - off
			var a1 := Vector3(kline[m + 1].x, _jy(kline[m + 1]), kline[m + 1].y) - off
			var b0 := Vector3(kback[m].x, _jy(kback[m]), kback[m].y) - off
			var b1 := Vector3(kback[m + 1].x, _jy(kback[m + 1]), kback[m + 1].y) - off
			var h0: float = hs[m]
			var h1: float = hs[m + 1]
			_quad(mesh, a0 + Vector3.UP * h0, b0 + Vector3.UP * h0, a1 + Vector3.UP * h1, b1 + Vector3.UP * h1, kerb_col, Vector3.UP)
			var facing := Vector3(-normals[m].x, 0.0, -normals[m].y)
			_quad(mesh, a0, a0 + Vector3.UP * h0, a1, a1 + Vector3.UP * h1, kerb_col, facing)
			if kerb_solid:               # J8: the solid from the same line
				# (in _kerb_solid's order, five points an end: the road's edge, the kerb's top, the
				# back's top, the back's foot, the road edge's foot; tools/kerbs.gd reads 1, 2, 6, 7)
				var pts := PackedVector3Array([a0 + Vector3.UP * -LIFT, b0 + Vector3.UP * h0, b0 + Vector3.UP * h0, b0 + Vector3.UP * -KERB_FOOT, a0 + Vector3.UP * -KERB_FOOT,
					a1 + Vector3.UP * -LIFT, b1 + Vector3.UP * h1, b1 + Vector3.UP * h1, b1 + Vector3.UP * -KERB_FOOT, a1 + Vector3.UP * -KERB_FOOT])
				var shape := ConvexPolygonShape3D.new()
				shape.points = pts
				kerb_shapes.append(shape)
			if keep_drawn:
				var kp := PackedVector3Array([a0 + off + Vector3.UP * h0, b0 + off + Vector3.UP * h0, a1 + off + Vector3.UP * h1, b1 + off + Vector3.UP * h1])
				kp.append((kp[0] + kp[1] + kp[2] + kp[3]) * 0.25)
				drawn.append({"what": "kerb", "own": own, "name": name, "points": kp, "h": [h0, h1]})
		# The pavement: from the kerb's back line out to the back edges and the back corner.
		var walk := PackedVector2Array(kback)
		walk.append(bj)
		if back.distance_to(bj) > 0.01 and back.distance_to(bi) > 0.01:
			walk.append(back)
		walk.append(bi)
		var hw: float = h_at.call(back)          # (the pavement's height at its back corner; each point its own, h_at)
		var tri := Geometry2D.triangulate_polygon(walk)
		if tri.is_empty():
			junctions.faults.append("%s: the corner between arms %d and %d has a pavement that does not close" % [name, c["i"], c["j"]])
			continue
		for n in range(0, tri.size(), 3):
			var v: Array = []
			for m in 3:
				var q: Vector2 = walk[tri[n + m]]
				v.append(Vector3(q.x, _jy(q) + h_at.call(q), q.y) - off)
			_tri(mesh, v[0], v[1], v[2], walk_col, face_up and not corner_backs)      # (its back is drawn near black: a corner of sidewalk read as asphalt, Market Road, Windows 849)
		for e in [[bj, back], [back, bi]]:
			if (e[0] as Vector2).distance_to(e[1]) > 0.01:
				var p0 := Vector3(e[0].x, _jy(e[0]), e[0].y) - off
				var p1 := Vector3(e[1].x, _jy(e[1]), e[1].y) - off
				var out_n: Vector2 = ((e[0] + e[1]) * 0.5 - at).normalized()
				var h0w: float = h_at.call(e[0])
				var h1w: float = h_at.call(e[1])
				_quad(mesh, p0 + Vector3.UP * (h0w - 0.6), p0 + Vector3.UP * h0w, p1 + Vector3.UP * (h1w - 0.6), p1 + Vector3.UP * h1w, walk_col, Vector3(out_n.x, 0.0, out_n.y))
		if keep_drawn:
			var wp := PackedVector3Array()
			for q in walk:
				wp.append(Vector3(q.x, _jy(q) + h_at.call(q), q.y))
			drawn.append({"what": "kerb", "own": own, "name": name, "points": wp, "poly": walk, "y": _jy(at) + hw})
		if kerb_solid:
			for part: PackedVector2Array in Geometry2D.decompose_polygon_in_convex(walk):
				var pts := PackedVector3Array()
				for q in part:               # (the tops first: what tools/kerbs.gd reads as a shape's top corners)
					pts.append(Vector3(q.x, _jy(q) + h_at.call(q), q.y) - off)
				for q in part:
					pts.append(Vector3(q.x, _jy(q) - KERB_FOOT, q.y) - off)
				var shape := ConvexPolygonShape3D.new()
				shape.points = pts
				kerb_shapes.append(shape)


## The two arms of a corner the junction draws a kerb and pavement round (N7), as drawn (a
## street of the squares beside a kerbed way takes the way's kerb); [] where it draws none.
func _corner_arms(rec: Dictionary, c: Dictionary) -> Array:
	if c["kind"] == "open":
		return []
	var arms: Array = rec["arms"]
	var ai: Dictionary = arms[c["i"]]
	var aj: Dictionary = arms[c["j"]]
	# A street of the squares beside a kerbed way: the block's pavement ring owns the corner
	# where it has one; where it has none (a green a way crosses), the junction paves it, at
	# the way's kerb.
	if int(ai["way"]) < 0 and int(aj["way"]) >= 0 and _kerbed(aj) and c["kind"] == "corner" and (ring_corners or not _ring_at(c["back"])):
		ai = ai.duplicate()
		ai["kerb_h"] = aj["kerb_h"]
		ai["kerb_w"] = aj["kerb_w"] if float(ai["kerb_w"]) <= 0.0 else ai["kerb_w"]
		if drop_bare_ends and not _ring_at(c["back"]):
			ai["end_h"] = 0.0                # (item 80: no pavement carries on along the street, so the kerb comes down to it)
	elif int(aj["way"]) < 0 and int(ai["way"]) >= 0 and _kerbed(ai) and c["kind"] == "corner" and (ring_corners or not _ring_at(c["back"])):
		aj = aj.duplicate()
		aj["kerb_h"] = ai["kerb_h"]
		aj["kerb_w"] = ai["kerb_w"] if float(aj["kerb_w"]) <= 0.0 else aj["kerb_w"]
		if drop_bare_ends and not _ring_at(c["back"]):
			aj["end_h"] = 0.0
	if not (_kerbed(ai) and _kerbed(aj)) or not (ai["cut"] or aj["cut"]):
		return []
	if _bends_inside(ai, rec) or _bends_inside(aj, rec):
		return []                        # (an arm that bends within the junction's ground, the circle's: the record's arm runs straight on along its first stretch (Iteration 172, not verified), and a corner drawn from it lies in the next arm's lanes)
	return [ai, aj]


## N9's keep-out: does a place (in the world; y ignored) lie within a drawn junction's ground,
## or within KEEP_OUT of it? Only the junction stands things there, in its slots.
func in_drawn_ground(at: Vector3) -> bool:
	if not keep_out or not draw_junctions or junctions == null:
		return false                     # (the records are made once the lights are known: city.gd, after its signals)
	var p := Vector2(at.x, at.z)
	for q: Vector2 in [p, p + Vector2(KEEP_OUT, 0.0), p - Vector2(KEEP_OUT, 0.0), p + Vector2(0.0, KEEP_OUT), p - Vector2(0.0, KEEP_OUT)]:
		var j = junctions.ground_of(q)
		if j != null and junctions.records[j].get("drawn", false):
			return true
	return false


## Where an incoming stop or give-way line starts, in metres right of the road's middle line:
## across a one-way road from kerb to kerb; on a two-way road from the median's edge where the
## look draws a median (its "median_color"), or else from 0.35 m right of the middle, across a
## painted turning lane (item 787: the highway strip's flush 4.3 m centre lane, Option B).
## (--highway-strip-break: the old rule, stopping at the median's edge whatever the look.)
static func stop_line_start(median: float, one_way: bool, half: float, look: Dictionary) -> float:
	if one_way:
		return -half
	if look.has("median_color") or OS.get_cmdline_user_args().has("--highway-strip-break"):
		return maxf(0.35, median * 0.5)
	return 0.35


## N8: what a drawn junction paints, from its record alone (so tools read it without building):
## for each arm that is not part of a through road, the line its lane waits at (4.3 to 4.75 m
## outside the mouth, across the lanes that come in, solid or broken as city.line_at() says)
## and, where its look has "crossings" and the arm and both its neighbours have a pavement,
## a striped crossing square across the arm, kerb to kerb (0.7 to 3.3 m out). The look's own
## numbers ("crossings" in ways_look.json), these as defaults. Each:
## {what ("crossing" or "line"), arm (index), poly (PackedVector2Array), color}.
func junction_paint_of(rec: Dictionary) -> Array:
	if rec.has("paint"):
		return rec["paint"]
	var out: Array = []
	var arms: Array = rec["arms"]
	var at: Vector2 = rec["at"]
	var n_arms := arms.size()
	for i in n_arms:
		var a: Dictionary = arms[i]
		var look := look_of(str(a.get("look", a["kind"])))
		var cr: Dictionary = look["crossings"] if look.get("crossings") is Dictionary else {}
		if not a["cut"] and not cr.get("through", false):
			continue                     # (a through road's arm: it runs on through, unpainted, unless its look has people cross it there: "through")
		var u: Vector2 = a["dir"]
		var right := Vector2(u.y, -u.x)      # the incoming driver's right (traffic keeps right)
		var mouth: float = a["mouth"]
		var paved: float = a["paved"]
		var half: float = paved
		var median: float = float(a["median"])
		var one_way := false
		if int(a["way"]) >= 0:
			var w: Dictionary = list[int(a["way"])]
			half = float(w["width"]) * 0.5
			one_way = w["one_way"]
		# the line a lane waits at
		if a["incoming"] and a["cut"]:
			var kind: String = city.line_at(a["to"], rec["key"])
			var spec: Dictionary = {}
			if not cr.is_empty() and cr.get("give_way" if kind == "give_way" else "stop_line") is Dictionary:
				spec = cr["give_way" if kind == "give_way" else "stop_line"]
			if kind != "":
				var wide := float(spec.get("width", 0.45))
				var from := mouth + float(spec.get("back", 4.3))
				var col := Color.from_string(str(spec.get("color", cr.get("color", "#e8e6df"))), Color(0.9, 0.9, 0.88))
				var s0 := stop_line_start(median, one_way, half, look)
				var s1 := half
				var dash: Array = spec.get("dash", [0.715, 0.585]) if kind == "give_way" else []
				var s := s0
				while s < s1 - 0.01:
					var e := s1 if dash.is_empty() else minf(s1, s + float(dash[0]))
					out.append({"what": "line", "arm": i, "color": col, "poly": PackedVector2Array([
						at + u * from + right * s, at + u * from + right * e, at + u * (from + wide) + right * e, at + u * (from + wide) + right * s])})
					s = s1 if dash.is_empty() else e + float(dash[1])
		# the crossing
		if cr.is_empty() or float(a["outer"]) <= paved + 0.01:
			continue
		var prev: Dictionary = arms[(i - 1 + n_arms) % n_arms]
		var next: Dictionary = arms[(i + 1) % n_arms]
		if not ramped(rec) and (float(prev["outer"]) <= float(prev["paved"]) + 0.01 or float(next["outer"]) <= float(next["paved"]) + 0.01):
			continue
		var back := float(cr.get("back", 0.7))
		var depth := float(cr.get("depth", 2.6))
		var stripe := float(cr.get("stripe", 0.7))
		var gap := float(cr.get("gap", 0.7))
		var col := Color.from_string(str(cr.get("color", "#e8e6df")), Color(0.9, 0.9, 0.88))
		if cr.has("tactile") and not no_ramps:           # the ribbed pad at each end, where the kerb is down
			var pad := Color.from_string(str(cr["tactile"]), Color(0.7, 0.55, 0.2))
			for side: float in [-1.0, 1.0]:
				out.append({"what": "tactile", "arm": i, "color": pad, "poly": PackedVector2Array([
					at + u * (mouth + back) + right * side * (paved + 0.35), at + u * (mouth + back) + right * side * (paved + 0.95), at + u * (mouth + back + depth) + right * side * (paved + 0.95), at + u * (mouth + back + depth) + right * side * (paved + 0.35)])})
		var s := -paved + gap * 0.5
		while s < paved - 0.05:
			var e := minf(paved, s + stripe)
			out.append({"what": "crossing", "arm": i, "color": col, "poly": PackedVector2Array([
				at + u * (mouth + back) + right * s, at + u * (mouth + back) + right * e, at + u * (mouth + back + depth) + right * e, at + u * (mouth + back + depth) + right * s])})
			s = e + gap
	rec["paint"] = out
	return out


const PAINT_UP := 0.012      # the junction's paint lies this far above its surface

func _paint_junction(rec: Dictionary, mesh: Dictionary, off: Vector3) -> void:
	var up := ramped(rec)        # (its faces up, as its ground's: junction_faces_up)
	for one: Dictionary in junction_paint_of(rec):
		var q: PackedVector2Array = one["poly"]
		var arm: Dictionary = rec["arms"][one["arm"]]
		var v: Array = []
		for m in 4:
			var y := _jy(q[m]) + PAINT_UP
			if up and not arm.is_empty() and int(arm["way"]) >= 0 and not arm["cut"]:       # (over a through road: on its strip)
				y = _strip_y(q[m], rec["at"], arm["dir"], arm["outer"]) + PAINT_UP * 2.0
			v.append(Vector3(q[m].x, y, q[m].y) - off)
		_tri(mesh, v[0], v[1], v[2], one["color"], up)
		_tri(mesh, v[0], v[2], v[3], one["color"], up)
		if keep_drawn:
			drawn.append({"what": one["what"], "own": -1000 - int(rec["n"]), "name": "the junction at %s" % [rec["key"]], "poly": q, "arm": one["arm"], "key": rec["key"]})


## N9: a drawn junction's lamps, one in each corner slot whose corner has a pavement, upright,
## stood on the pavement's top. The model is the higher arm's look's (its first lamp that is not
## a median's); none where neither arm's look has one.
func slot_lamps_of(rec: Dictionary) -> Array:
	var out: Array = []
	var arms: Array = rec["arms"]
	for s: Dictionary in rec["slots"]:
		if s["what"] != "lamp":
			continue
		var c: Dictionary = rec["corners"][s["corner"]]
		var ai: Dictionary = arms[c["i"]]
		var aj: Dictionary = arms[c["j"]]
		var i_higher: bool = (int(ai["way"]) >= 0 and int(aj["way"]) < 0) or ((int(ai["way"]) >= 0) == (int(aj["way"]) >= 0) and int(ai["rank"]) >= int(aj["rank"]))
		var spec: Dictionary = {}
		for one: Dictionary in ([ai, aj] if i_higher else [aj, ai]):
			for l in look_of(str(one["kind"])).get("lamps", []):
				if l is Dictionary and str(l.get("where", "edge")) != "median":
					spec = l
					break
			if not spec.is_empty():
				break
		if spec.is_empty():
			continue
		# Its height is the top of what it stands on: the junction's own corner pavement (the
		# land, the strip's lift and the kerb's height), or the land where the corner is the
		# block's pavement ring or unpaved.
		# Only a corner the junction paves itself, behind its own kerb: on a block's pavement
		# ring, or a corner with no kerb, a turning car cuts across where the slot is, and stood
		# against the lamp (--junctions, avenue end (3, 1), Iteration 189: "touching WayLamps").
		# Those corners keep the lamps they had.
		# Nor a corner sharper than SLOT_LAMP_DEG: it is the inside of a turn that doubles back
		# (ambient.gd's hairpin arc touches that corner's kerb), and a car's corner swept the lamp
		# 0.65 m behind it (avenue end (3, 1): 17 cars backed up near the middle).
		var p: Vector2 = s["at"]
		var paved_by := _corner_arms(rec, c) if corner_pieces else []
		if paved_by.is_empty() or rad_to_deg(float(c["angle"])) < SLOT_LAMP_DEG:
			continue
		var y: float = _jy(p) + (float(paved_by[0]["kerb_h"]) + float(paved_by[1]["kerb_h"])) * 0.5
		out.append({"model": str(spec.get("model", "")), "lights": spec.get("lights", []), "xform": Transform3D(s["basis"], Vector3(p.x, y, p.y)), "corner": s["corner"]})
	return out


func _slot_lamps(rec: Dictionary, lamps: Dictionary, off: Vector3) -> void:
	for one: Dictionary in slot_lamps_of(rec):
		var key := "%s|%s" % [one["model"], one["lights"]]
		if not lamps.has(key):
			lamps[key] = [one["model"], one["lights"], []]
		var xf: Transform3D = one["xform"]
		xf.origin -= off
		lamps[key][2].append(xf)


# A through road's paving near its junction, as one polygon: each through arm's strip from a
# paved width behind the place out past the furthest gap, joined.
func _through_strip(rec: Dictionary) -> PackedVector2Array:
	var at: Vector2 = rec["at"]
	var far := 1.0
	for g: Dictionary in rec["gaps"]:
		far = maxf(far, maxf(absf(float(g["from"])), absf(float(g["to"]))) + 1.0)
	var rects: Array = []
	for i: int in rec["through_arms"]:
		var a: Dictionary = rec["arms"][i]
		var u: Vector2 = a["dir"]
		var l := Vector2(-u.y, u.x) * float(a["paved"])
		var back: Vector2 = at - u * float(a["paved"])
		var out: Vector2 = at + u * far
		rects.append(PackedVector2Array([back - l, out - l, out + l, back + l]))
	var merged: Array = Geometry2D.merge_polygons(rects[0], rects[1])
	return merged[0] if merged.size() == 1 else rects[0]


static func _area2(poly: PackedVector2Array) -> float:
	var s := 0.0
	for i in poly.size():
		s += poly[i].cross(poly[(i + 1) % poly.size()])
	return s * 0.5


static func _meet(p: Vector2, u: Vector2, q: Vector2, v: Vector2) -> Vector2:
	var den := u.cross(v)
	if absf(den) < 0.0001:
		return (p + q) * 0.5
	return p + u * ((q - p).cross(v) / den)


func _tri(mesh: Dictionary, a: Vector3, b: Vector3, c: Vector3, col: Color, face_up := false) -> void:
	var normal := (b - a).cross(c - a).normalized()
	var tri := PackedVector3Array([a, b, c])
	if normal.y < 0.0:
		tri = PackedVector3Array([a, c, b])
		normal = -normal
	if face_up:  # Clockwise from above, like _quad. The back face shades the slip black.
		tri.reverse()
	mesh["v"].append_array(tri)
	for n in 3:
		mesh["c"].append(col)
		mesh["n"].append(normal)
	_pattern_uv(mesh, 3)


## The mesh a band with this pattern goes into: the patterned one, its numbers set for the
## band's quads (the kind plus 0.9 x the strength; the size), or the plain one for no pattern
## ("plain", none, or a kind the form does not have).
static func _patterned(mesh: Dictionary, pmesh: Dictionary, pattern) -> Dictionary:
	if not pattern is Dictionary or not PATTERNS.has(str(pattern.get("kind", "plain"))):
		return mesh
	var strength := clampf(float(pattern.get("strength", 0.5)), 0.0, 1.0)
	pmesh["pat"] = Vector2(PATTERNS[str(pattern["kind"])] + strength * 0.9, maxf(0.05, float(pattern.get("size", 0.2))))
	return pmesh


## A patterned mesh's per-vertex numbers for the last n vertices (none for a plain mesh).
static func _pattern_uv(mesh: Dictionary, n: int) -> void:
	if not mesh.has("u"):
		return
	for i in n:
		mesh["u"].append(mesh["pat"])
		mesh["u2"].append(mesh["dir"])


# A band along a run from o0 (at the road) to o1 (at the station's height): a rolled kerb's top.
func _band_slope(mesh: Dictionary, sub: Array, o0: float, o1: float, col: Color) -> void:
	for n in range(1, sub.size()):
		var a: Array = sub[n - 1]
		var b: Array = sub[n]
		_quad(mesh, a[0] + a[1] * o0, a[0] + a[1] * o1 + Vector3.UP * a[3], b[0] + b[1] * o0, b[0] + b[1] * o1 + Vector3.UP * b[3], col, Vector3.UP)


## Where across the road (metres right of its middle line, to the right of the run) each
## line of one paint entry lies on this piece; none where the entry does not apply.
static func paint_lines(p: Dictionary, paint: Dictionary) -> Array:
	var w := float(p["width"])
	var m := float(p["median"])
	var wide := float(paint.get("width", 0.15))
	var inset := float(paint.get("inset", 0.0))
	var out: Array = []
	var lane := lane_width(p)
	match str(paint.get("at", "")):
		"outer":
			out = [w * 0.5 - inset - wide * 0.5, -(w * 0.5 - inset - wide * 0.5)]
		"inner":
			if m > 0.0:
				out = [m * 0.5 + inset + wide * 0.5, -(m * 0.5 + inset + wide * 0.5)]
		"lanes":
			if p["one_way"]:
				for i in range(1, int(p["lanes"])):
					out.append(-int(p["lanes"]) * lane * 0.5 + i * lane)
			else:
				for i in range(1, lanes_each_way(p)):
					out.append(m * 0.5 + i * lane)
					out.append(-(m * 0.5 + i * lane))
		"centre":
			if m <= 0.0 and not p["one_way"]:
				out = [0.0]
		"parking":       # (item 285) the line between the driving lanes and the bays, each side
			var pk := float(p.get("parking", 0.0))
			if pk > 0.0:
				var at := w * 0.5 - pk + inset + wide * 0.5
				out = [at, -at]
		"bays":          # (item 285) down the middle of each side's bays: dashed short and wide, it marks the bays off
			var pk := float(p.get("parking", 0.0))
			if pk > 0.0:
				out = [w * 0.5 - pk * 0.5, -(w * 0.5 - pk * 0.5)]
	if paint.has("double") and not out.is_empty():
		var two: Array = []
		for c: float in out:
			two.append(c - (float(paint["double"]) + wide) * 0.5)
			two.append(c + (float(paint["double"]) + wide) * 0.5)
		out = two
	return out


# Where things of one "pieces" or "lamps" entry stand on this piece, as transforms under the
# square's node: every "every" metres along the stretch (a joined one in the middle of each
# span, so the next square's carries on), on the sides it names, front to the road.
## With `near` (_carriageways_near), nothing stands in another road's carriageway, nor within
## THING_CLEAR of it: where an avenue crosses a corner of the squares, the streets' lanes run
## through its pavement, and a lamp there stood in the way of every car turning into them.
func _along(p: Dictionary, spec: Dictionary, st: Array, paved: float, kerb_w: float, kerb_h: float, outer: float, off: Vector3, near: Dictionary = {}) -> Array:
	var out: Array = []
	var on := str(spec.get("on", "both"))
	if on == "land" and p["deck"] or on == "deck" and not p["deck"]:
		return out
	var where := str(spec.get("where", "edge"))
	var back := float(spec.get("back", 0.0))
	var every := maxf(0.5, float(spec.get("every", 4.0)))
	var joined: bool = spec.get("joined", false)
	var median := float(p["median"])
	var reach: float
	var sides: Array
	match where:
		"median":
			if median <= 0.0 or median < float(spec.get("median_min", 0.0)):
				return out
			reach = 0.0
			sides = [1.0]
		"pavement":
			if kerb_w <= 0.0:
				return out
			reach = paved + kerb_w + back
		_:
			reach = outer + back
	if where != "median":
		match str(spec.get("sides", "both")):
			"left": sides = [-1.0]
			"right": sides = [1.0]
			_: sides = [-1.0, 1.0]
	var d0: float = st[0][2]
	var d1: float = st[st.size() - 1][2]
	var turn := deg_to_rad(float(spec.get("turn", 0.0)))
	var own: int = edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
	var clear := float(spec.get("clear_at_rings", 0.0))
	if clear > 0.0 and own >= 0:                 # (item 647: as _sweep_rail's run, its solids stop short of a roundabout's ring)
		var sg := _ready_seg(own)
		var slen := Vector2(sg[2] - sg[0], sg[3] - sg[1]).length()
		if _at_roundabout(p["ends"][0]):
			d0 = maxf(d0, clear)
		if _at_roundabout(p["ends"][1]):
			d1 = minf(d1, slen - clear)
	if where == "median" and cut_junctions:      # J5: a median's things end at its road's mouth
		var span := mouth_span(p)
		d0 = maxf(d0, span.x)
		d1 = minf(d1, span.y)
	for s: float in sides:
		var shift := every * 0.5 if joined or (spec.get("stagger", false) and s < 0.0) else 0.0
		if own >= 0 and list[seg_way[own]].has("stations"):
			shift -= float(list[seg_way[own]]["stations"][seg_at[own]])
		var d := ceilf((d0 - shift) / every) * every + shift
		while d < d1:
			var at := _station(st, d)
			var mid: Vector3 = at[0]
			var side: Vector3 = at[1]
			var pos := mid + side * reach * s
			if kerb_w > 0.0 and reach > paved:
				pos.y = mid.y + kerb_h
			elif not p["deck"] and reach > paved:
				pos.y = city.height(pos.x + off.x, pos.z + off.z) - off.y
			if _on_another(own, pos + off, near):
				d += every
				continue                 # (where another road meets or crosses it at this height, it is left out)
			if where != "median" and in_drawn_ground(pos + off):
				d += every
				continue                 # (N9's keep-out: a drawn junction's ground is its own, and its slots stand its things)
			if where != "median" and things_clear and not near.is_empty() and _near_carriageway(near, pos + off, side):
				d += every
				continue                 # (nor where a street of the squares runs through its pavement)
			var face := (-side * s).normalized()
			if face.length() < 0.5:
				face = Vector3.BACK
			var basis := Basis(Vector3.UP.cross(face).normalized(), Vector3.UP, face).rotated(Vector3.UP, turn)
			out.append(Transform3D(basis, pos))
			d += every
	return out


## Is this "pieces" entry a deck's rail (the bridge rule, B6)? One along the outer edge on
## decks, both sides.
static func is_rail(spec: Dictionary) -> bool:
	return str(spec.get("on", "both")) == "deck" and str(spec.get("where", "edge")) == "edge" and str(spec.get("sides", "both")) == "both"


## Is this "pieces" entry a barrier on a deck's kerb, both sides? Its solids are _barrier_solids': whole where it is drawn whole.
static func is_deck_barrier(spec: Dictionary) -> bool:
	return str(spec.get("on", "both")) == "deck" and str(spec.get("where", "edge")) == "pavement" and str(spec.get("sides", "both")) == "both"


## Metres past the kerb's back edge that are not for walking on a bridge and its approaches: to the far side of the lamps
## standing there (the last of the land's stands right at a deck's end), or to the back of the barrier on a deck's kerb
## ("pieces", "where": "pavement"). 0.4 where a look names neither.
func deck_kerbside(look: Dictionary) -> float:
	var most := -INF
	for spec in look.get("lamps", []):
		if spec is Dictionary and str(spec.get("where", "edge")) == "pavement":
			most = maxf(most, float(spec.get("back", 0.0)) + 0.11)      # (a post's own half width)
	for spec in look.get("pieces", []):
		if spec is Dictionary and str(spec.get("on", "both")) != "land" and str(spec.get("where", "edge")) == "pavement":
			for s: Dictionary in Mods.data("street").get(str(spec.get("id", "")), {}).get("solid", []):
				var size: Array = s.get("size", [0.4, 1.0, 0.4])      # (_finish_sweeps' own defaults)
				var at: Array = s.get("pos", [0, 0, 0])
				most = maxf(most, float(spec.get("back", 0.0)) - float(at[2]) + float(size[2]) * 0.5)
	return 0.4 if most == -INF else maxf(most, 0.0)


## A kind's "pieces", with the map's rail added if its look gives none for a deck's edge, or
## there is no look (the bridge rule, B8: a mod's new kind gets a railed bridge without
## knowing the rule). The map's "rail" names it; the engine's default is base:parapet.
## A look that says "deck_rail": false gets none: its bridge's railing is a model's (Windows 674).
func rail_specs(look: Dictionary) -> Array:
	var specs: Array = look.get("pieces", []) if look.get("pieces") is Array else []
	if look.get("deck_rail", true) is bool and not look.get("deck_rail", true):      # ("deck_rail": false: a model stood beside the deck is its railing, Oxgate's bridge at Main; tools/bridges.gd crashes cars into it all the same)
		return specs
	for spec in specs:
		if spec is Dictionary and is_rail(spec) and Mods.data("street").has(str(spec.get("id", ""))):
			return specs
	var id := str(city.map.get("rail", "base:parapet"))
	var def = Mods.data("street").get(id)
	if not def is Dictionary:
		return specs
	var every := 4.0
	var solid: Array = def.get("solid", []) if def.get("solid") is Array else []
	if not solid.is_empty() and solid[0] is Dictionary and solid[0].get("size") is Array:
		every = maxf(0.5, float(solid[0]["size"][0]))
	var out := specs.duplicate()
	out.append({"id": id, "every": every, "joined": true, "where": "edge", "on": "deck", "back": -0.4, "sides": "both"})
	return out


# The bridge rule, B6: one rail entry's pieces over the part `span` (metres along the stretch)
# of the stretch this piece is cut from: n = ceil(length / every) of them, each shrunk along
# the road to length / n (never by more than an eighth: a shorter span has them overlap) and
# laid end to end, so no gap is left along a stretch, at its ends or at a square's edge. A
# square builds the pieces whose middles are on its own part. Where another road meets the
# deck at its height a piece is left out (_on_another), as _along does.
func _fitted(p: Dictionary, spec: Dictionary, st: Array, paved: float, kerb_w: float, kerb_h: float, outer: float, off: Vector3, span: Vector2) -> Array:
	var out: Array = []
	if span.y - span.x < 0.05:
		return out
	var every := maxf(0.5, float(spec.get("every", 4.0)))
	var n := maxi(1, ceili((span.y - span.x) / every - 0.001))
	var step := (span.y - span.x) / n
	var squeeze := step / every if p["kind"] == "ramp" else clampf(step / every, 0.875, 1.0)
	var reach := outer + float(spec.get("back", 0.0))
	var d0: float = st[0][2]
	var d1: float = st[st.size() - 1][2]
	var own: int = edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
	var turn := deg_to_rad(float(spec.get("turn", 0.0)))
	for i in n:
		var d := span.x + (i + 0.5) * step
		if d < d0 or d >= d1:
			continue
		var at := _station(st, d)
		var mid: Vector3 = at[0]
		var side: Vector3 = at[1]
		for s: float in [-1.0, 1.0]:
			var pos := mid + side * reach * s
			pos.y = mid.y + (kerb_h if kerb_w > 0.0 and reach > paved else 0.0)
			if _on_another(own, pos + off):
				continue
			var face := (-side * s).normalized()
			if face.length() < 0.5:
				face = Vector3.BACK
			# Item 18: on a sloping deck each piece leans with the road, so the run has no step at a
			# piece's end (level pieces climbed in stairs, and each step's end showed as a dark notch).
			var x_axis := Vector3.UP.cross(face).normalized()
			var rise: Vector3 = st[st.size() - 1][0] - st[0][0]
			if p["deck"] and rise.length() > 0.5:
				rise = rise.normalized() * signf(rise.dot(x_axis))
				x_axis = rise if absf(rise.y) < 0.3 else x_axis
			var basis := Basis(x_axis * squeeze, face.cross(x_axis).normalized(), face).rotated(Vector3.UP, turn)
			out.append(Transform3D(basis, pos))
	return out


# The solids of a run of rail laid through its points ([place of its line on the ground, away from the road, ...], along the
# road): one piece about `every` metres long after another, leaning with the run, each running on into the next (_lapped)
# and, where `on_a` or `on_b` says the run goes on past these points, into the one laid there. `corner`: which ends are their
# stretch's own, where the road may bend: that bend is read from the mitre (_bend_at). Any other end is a square's edge, and straight.
func _lay_solids(job: Dictionary, id: String, pts: Array, every: float, on_a: bool, on_b: bool, corner: Array) -> void:
	var breaks: Array = []
	var gone := INF
	for n in pts.size():
		if n > 0:
			gone += (pts[n][0] as Vector3).distance_to(pts[n - 1][0])
		if gone > every - 0.01 or n == pts.size() - 1:
			if n == pts.size() - 1 and breaks.size() > 1 and gone < 0.5:
				breaks.pop_back()        # (no sliver of a piece at the end)
			breaks.append(pts[n])
			gone = 0.0
	for n in range(1, breaks.size()):
		var a: Vector3 = breaks[n - 1][0]
		var b: Vector3 = breaks[n][0]
		if a.distance_to(b) < 0.05:
			continue
		var dir := (b - a).normalized()
		var away: Vector3 = breaks[n - 1][1] + breaks[n][1]
		var bend := [0.0, 0.0]
		if n > 1:
			bend[0] = _bend_between(a - breaks[n - 2][0], b - a, away)
		elif corner[0]:
			bend[0] = _bend_at(-dir, breaks[n - 1][1])
		if n < breaks.size() - 1:
			bend[1] = _bend_between(b - a, breaks[n + 1][0] - b, away)
		elif corner[1]:
			bend[1] = _bend_at(dir, breaks[n][1])
		var on := [on_a or n > 1, on_b or n < breaks.size() - 1]
		var face := -away
		face = (face - dir * face.dot(dir)).normalized()
		var x_axis := dir * signf(dir.dot(Vector3.UP.cross(face)))
		if x_axis.dot(dir) < 0.0:
			on.reverse()
			bend.reverse()
		(job["rail_solids"] as Array).append([id, Transform3D(Basis(x_axis * (a.distance_to(b) / _solid_length(id)), face.cross(x_axis).normalized(), face), (a + b) * 0.5), on, bend])


# How far a run turns from one piece to the next, above 0 where the road is on the inside of the bend. (Not from the "away" of the
# place between them: inside a stretch that turns evenly from one end's mitre to the other's, and the rail itself is straight.)
func _bend_between(before: Vector3, after: Vector3, away: Vector3) -> float:
	var v := Vector2(before.x, before.z)
	var w := Vector2(after.x, after.z)
	return absf(v.angle_to(w)) * -signf((w.normalized() - v.normalized()).dot(Vector2(away.x, away.z)))


# The same at a stretch's own end, where "away" is mitred, half the bend off square to the piece. `dir`: along the piece towards it.
func _bend_at(dir: Vector3, away: Vector3) -> float:
	return 2.0 * asin(clampf(Vector2(dir.x, dir.z).normalized().dot(Vector2(away.x, away.z).normalized()), -1.0, 1.0))


func _solid_length(id: String) -> float:
	for s: Dictionary in Mods.data("street")[id].get("solid", []):
		return maxf(0.1, float((s.get("size", [4.0]) as Array)[0]))
	return 4.0


# A deck's fitted rail (_fitted): its solids, through the same places, each from one piece's end to the next one's.
func _fitted_solids(job: Dictionary, p: Dictionary, spec: Dictionary, st: Array, paved: float, kerb_w: float, kerb_h: float, outer: float, off: Vector3, span: Vector2, stretch_len: float) -> void:
	if span.y - span.x < 0.05:
		return
	var every := maxf(0.5, float(spec.get("every", 4.0)))
	var n := maxi(1, ceili((span.y - span.x) / every - 0.001))
	var step := (span.y - span.x) / n
	var reach := outer + float(spec.get("back", 0.0))
	var d0: float = st[0][2]
	var d1: float = st[st.size() - 1][2]
	var own: int = edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1)
	var goes_on := [false, false]        # (does the rail go on into the next stretch)
	for e in 2:
		var other := _next_of_way(own, e) if own >= 0 else -1
		goes_on[e] = other >= 0 and (span.x < 0.001 if e == 0 else span.y > stretch_len - 0.001) and (p["deck"] or seg[other][7] > 0.5)
	for s: float in [-1.0, 1.0]:
		var at := func(d: float) -> Array:
			var got := _rail_at(st, d, reach, s, paved, kerb_w, kerb_h, true, off)
			return [got[0], got[1]]
		var run: Array = []
		var first := 0
		for i in n + 1:
			var mid := span.x + (i + 0.5) * step
			var here: bool = i < n and mid >= d0 and mid < d1 and not _on_another(own, (at.call(mid)[0] as Vector3) + off)
			if here:
				if run.is_empty():
					first = i
					run.append(at.call(span.x + i * step))
				run.append(at.call(span.x + (i + 1) * step))
			elif not run.is_empty():
				# (a run that stops at this square's edge goes on in the next one's)
				var before := span.x + (first - 0.5) * step
				_lay_solids(job, str(spec["id"]), run, 0.0, goes_on[0] if first == 0 else before < d0, goes_on[1] if i == n else mid >= d1, [first == 0 and span.x < 0.001, i == n and span.y > stretch_len - 0.001])
				run = []


# The solids of a barrier swept along a deck's kerb (is_deck_barrier), each [_along's transform, which of its ends run on into
# the next piece (_lapped)], as long as its part of the run: laid
# end to end over the stretch, and where the run is turned down into the deck (_sweep_rail's "end": the last metres
# before a bridge's own end) turned down with it, so nothing solid stands over the rail that is seen. Left out where the
# run is. (Each is square to its own stretch, and every deck that wears one is straight from stretch to stretch. At a bend
# the outer side's would open a wedge at the joint, about the bend's angle times the barrier's place from the middle: fit a piece into it
# before a curved bridge gets one; tools/bridge_edges.gd walks the line of each stretch and would not see a wedge between two.)
func _barrier_solids(p: Dictionary, spec: Dictionary, sweep: Dictionary, st: Array, paved: float, kerb_w: float, kerb_h: float, off: Vector3, near: Dictionary, own: int, span: Vector2, stretch_len: float) -> Array:
	var out: Array = []
	if kerb_w <= 0.0 or not p["deck"] or span.y - span.x < 0.05:
		return out
	var every := maxf(0.5, float(spec.get("every", 4.0)))
	var reach := paved + kerb_w + float(spec.get("back", 0.0))
	var end_len := maxf(0.0, float(sweep.get("end", 4.0))) if not deck_barrier_ends else 0.0
	var top := 0.0
	for q in sweep.get("profile", []):
		top = maxf(top, float(q[1]))
	var down := [false, false]       # which ends of this stretch are the run's own, turned down
	var last := [false, false]       # which are the run's own, turned down or not
	for e in 2:
		var other := _next_of_way(own, e) if own >= 0 else -1
		var cut: bool = span.x > 0.001 if e == 0 else span.y < stretch_len - 0.001
		last[e] = cut or other < 0 or seg[other][7] < 0.5
		down[e] = end_len > 0.0 and last[e]
	var long := span.y - span.x
	var slope := minf(end_len, long * 0.5) if down[0] and down[1] else minf(end_len, long)
	var drop := func(d: float) -> float:      # (as _sweep_rail's)
		var e := minf(d - span.x if down[0] else INF, span.y - d if down[1] else INF)
		return 0.0 if end_len <= 0.0 else (1.0 - clampf(e / end_len, 0.0, 1.0)) * (top + 0.05)
	var cuts: Array = [span.x]
	if down[0]:
		cuts.append(span.x + slope)
	if down[1]:
		cuts.append(span.y - slope)
	cuts.append(span.y)
	var d0: float = st[0][2]
	var d1: float = st[st.size() - 1][2]
	for c in range(1, cuts.size()):
		var n := ceili((cuts[c] - cuts[c - 1]) / every - 0.001)
		for i in maxi(n, 0):
			var step: float = (cuts[c] - cuts[c - 1]) / n
			if step < 0.01:
				continue
			var from: float = cuts[c - 1] + i * step
			var to := from + step
			var d := (from + to) * 0.5
			if d < d0 or d >= d1:
				continue
			for s: float in [-1.0, 1.0]:
				var mid := _rail_at(st, d, reach, s, paved, kerb_w, kerb_h, true, off)
				var at: Vector3 = mid[0] + off
				if _on_another(own, at) or in_drawn_ground(at) or things_clear and not near.is_empty() and _near_carriageway(near, at, mid[1] * s):
					continue
				var a: Vector3 = _rail_at(st, from, reach, s, paved, kerb_w, kerb_h, true, off)[0] + Vector3.DOWN * drop.call(from)
				var b: Vector3 = _rail_at(st, to, reach, s, paved, kerb_w, kerb_h, true, off)[0] + Vector3.DOWN * drop.call(to)
				var dir := (b - a).normalized()
				# (a piece leaning with the run leans its end faces too: run on a little under its upright neighbour, no wedge is left)
				if drop.call(from) > drop.call(to) + 0.01:
					b += dir * SLOPE_LAP
				elif drop.call(to) > drop.call(from) + 0.01:
					a -= dir * SLOPE_LAP
				var face: Vector3 = -mid[1]
				var x_axis := dir * signf(dir.dot(Vector3.UP.cross(face)))
				var on := [not (last[0] and from <= span.x + 0.001), not (last[1] and to >= span.y - 0.001)]
				if x_axis.dot(dir) < 0.0:
					on.reverse()
				out.append([Transform3D(Basis(x_axis * (a.distance_to(b) / every), face.cross(x_axis).normalized(), face), (a + b) * 0.5), on])
	return out


## The bridge rule, B7: the part of a stretch on the land (metres along it, as Vector2(from,
## to)) over which a deck's rail carries on from a deck stretch of the same way at one of its
## ends: from that end for as long as the ground 3 m outside the road's outer edge is more
## than a metre below the road, or water is within 5 m of the edge, and 8 m at the least; no
## further than the stretch. An empty span (to <= from) for a deck, or a stretch that meets
## no deck of its own way.
func approach(id: int) -> Vector2:
	if id < 0 or seg[id][7] > 0.5:
		return Vector2.ZERO
	if _approaches.has(id):
		return _approaches[id]
	var s := _ready_seg(id)
	var a := Vector2(s[0], s[1])
	var b := Vector2(s[2], s[3])
	var length := a.distance_to(b)
	var w: Dictionary = list[seg_way[id]]
	var out := Vector2.ZERO
	var reach: float = float(w["width"]) * 0.5 + outside_of(w, str(w["kind"]))
	for end in 2:
		var other := _next_of_way(id, end)
		if other < 0 or seg[other][7] < 0.5:
			continue
		var right := Vector2(-(b.y - a.y), b.x - a.x).normalized()
		var go := APPROACH_MIN
		var x := 0.0
		while x < length:
			var t := x / length if end == 0 else 1.0 - x / length
			var m := a.lerp(b, t)
			var l := m - right * reach
			var r := m + right * reach
			var road := maxf(city.height(m.x, m.y), maxf(city.height(l.x, l.y), city.height(r.x, r.y))) + LIFT
			var open := false
			for side: float in [-1.0, 1.0]:
				var q := m + right * side * (reach + 3.0)
				if city.height(q.x, q.y) < road - 1.0:
					open = true
				for far: float in [1.0, 3.0, 5.0]:
					var e := m + right * side * (reach + far)
					if city.height(e.x, e.y) < city.water_at(e.x, e.y):
						open = true
			if open:
				go = maxf(go, x + 1.0)
			elif x >= go:
				break
			x += 1.0
		go = minf(go, length)
		if out.y > out.x:
			out = Vector2(0.0, length)       # (a stretch between two decks: railed all along)
		else:
			out = Vector2(0.0, go) if end == 0 else Vector2(length - go, length)
	_approaches[id] = out
	return out


# The stretch of the same way on the other side of one end (0: the first place, 1: the
# second) of a stretch, or -1.
func _next_of_way(id: int, end: int) -> int:
	var w: Dictionary = list[seg_way[id]]
	var keys: Array = w["keys"]
	var steps := keys.size() - 1
	var n: int = seg_at[id] - 1 if end == 0 else seg_at[id] + 1
	if w["closed"]:
		n = posmod(n, steps)
	if n < 0 or n >= steps:
		return -1
	var other: int = edges.get(city._road_key(keys[n], keys[n + 1]), -1)
	return other if other != id and other >= 0 and seg_way[other] == seg_way[id] else -1


# Whether a place lies on another way's paving or pavement, within 3 m of its height: any
# stretch near it but `own` and the stretches of the same way that touch `own`.
func _on_another(own: int, at: Vector3, near: Dictionary = {}) -> bool:
	if near.has("ramp"):
		var p := Vector2(at.x, at.z)
		for road: Array in near.get("ways", []):
			var a: Vector2 = road[0]
			var ab: Vector2 = road[1] - a
			var t := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
			if p.distance_to(a + ab * t) < road[7] and absf(lerpf(road[4], road[5], t) - at.y) < 3.0:
				return true
		return false
	var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.z / city.cell_size))
	var keys: Array = seg_keys[own] if own >= 0 else []
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			for id in in_cell.get(k + Vector2i(dx, dz), PackedInt32Array()):
				if id == own:
					continue
				if own >= 0 and seg_way[id] == seg_way[own] and (list[seg_way[id]].has("stations") or keys.has(seg_keys[id][0]) or keys.has(seg_keys[id][1])):
					continue
				var s := _ready_seg(id)
				var a := Vector2(s[0], s[1])
				var b := Vector2(s[2], s[3])
				var ab := b - a
				var t := clampf((Vector2(at.x, at.z) - a).dot(ab) / maxf(0.0001, ab.length_squared()), 0.0, 1.0)
				var w: Dictionary = list[seg_way[id]]
				if Vector2(at.x, at.z).distance_to(a + ab * t) < float(w["width"]) * 0.5 + outside_of(w, str(w["kind"])) + 0.3 and absf(lerpf(s[4], s[5], t) - at.y) < 3.0:
					return true
	return false


## Whether a thing standing at `at` (in the world) would be on a way's paving or within
## THING_CLEAR of it: a block's street lamp at the corner an avenue cuts across stood in its lanes.
func thing_on_paving(at: Vector3) -> bool:
	if not things_clear:
		return false
	for o: Vector3 in [Vector3.ZERO, Vector3(THING_CLEAR, 0, 0), Vector3(-THING_CLEAR, 0, 0), Vector3(0, 0, THING_CLEAR), Vector3(0, 0, -THING_CLEAR)]:
		if on_paving_of_another(-1, at + o):
			return true
	return false


# Whether a thing at `at` would stand in one of these carriageways or within THING_CLEAR of
# one: the place itself, and THING_CLEAR either way across the road and along it.
func _near_carriageway(near: Dictionary, at: Vector3, side: Vector3) -> bool:
	var along := side.cross(Vector3.UP).normalized()
	for o: Vector3 in [Vector3.ZERO, side * THING_CLEAR, -side * THING_CLEAR, along * THING_CLEAR, -along * THING_CLEAR]:
		if in_carriageway(near, at + o):
			return true
	return false


## Whether a place lies on another way's paving (its lanes and shoulders, not its kerb or
## pavement), within 3 m of that way's height there: any stretch near it but `own` and the
## stretches of the same way that touch `own`. A kerb's solid there would stand in its lanes.
func on_paving_of_another(own: int, at: Vector3, side := 0.0) -> bool:
	var k := Vector2i(roundi(at.x / city.cell_size), roundi(at.z / city.cell_size))
	var keys: Array = seg_keys[own] if own >= 0 else []
	for dx in [-1, 0, 1]:
		for dz in [-1, 0, 1]:
			for id in in_cell.get(k + Vector2i(dx, dz), PackedInt32Array()):
				if id == own:
					continue
				if own >= 0 and seg_way[id] == seg_way[own] and (list[seg_way[id]].has("stations") or keys.has(seg_keys[id][0]) or keys.has(seg_keys[id][1])):
					continue
				var s := _ready_seg(id)
				var a := Vector2(s[0], s[1])
				var b := Vector2(s[2], s[3])
				var ab := b - a
				var t := clampf((Vector2(at.x, at.z) - a).dot(ab) / maxf(0.0001, ab.length_squared()), 0.0, 1.0)
				var w: Dictionary = list[seg_way[id]]
				var look := look_of(str(w["kind"]))
				var paved: float = float(w["width"]) * 0.5 + shoulder_of(w, look)
				if Vector2(at.x, at.z).distance_to(a + ab * t) >= paved:
					continue             # (item 39: the land's height only for a stretch near enough; worked out first, it was most of the circle's 300 ms)
				if side != 0.0 and _mouth_side(own, id) == -side:
					continue
				var y: float = lerpf(s[4], s[5], t) if s[7] > 0.5 else city.height(a.lerp(b, t).x, a.lerp(b, t).y)
				if absf(y - at.y) < 3.0:
					return true
	return false


# The middle line's place and the across vector at a distance along the stretch, between stations.
## Item 647: is this place on a roundabout's ring (a closed way named roundabout_*)?
var _ring_keys := {}
func _at_roundabout(key: Vector2i) -> bool:
	if _ring_keys.is_empty():
		_ring_keys[Vector2i(2147483647, 0)] = true      # (made once; the marker keeps it from being made again)
		for w: Dictionary in list:
			if w["closed"] and str(w["name"]).begins_with("roundabout_"):
				for k in w["keys"]:
					_ring_keys[k] = true
	return _ring_keys.has(key)


func _station(st: Array, d: float) -> Array:
	for n in range(1, st.size()):
		if d <= st[n][2] or n == st.size() - 1:
			var f := clampf((d - st[n - 1][2]) / maxf(0.0001, st[n][2] - st[n - 1][2]), 0.0, 1.0)
			return [st[n - 1][0].lerp(st[n][0], f), st[n - 1][1].lerp(st[n][1], f)]
	return [st[0][0], st[0][1]]


# The solid of one side's kerb and pavement (s: -1 left, +1 right), one shape a station: a
# face that leans back over the kerb stone's width, from the road up to its top, then the
# pavement's top out to its back edge, reaching KERB_FOOT below the road. A wheel finds the
# leaning face, so its spring pushes it back towards the road as well as up: a car at speed
# rides up and over the kerb, and one rolling slowly along it is turned away from it.
## With own (the piece's stretch; -2 for none), a station whose kerb or pavement would stand
## on another way's paving has no shape: where a ramp runs into a motorway at a shallow
## angle, each one's drawn kerb lies across the other's lanes for tens of metres, further
## than any gap round the meeting place (Iteration 150: a kerb at the ring's on ramp held
## every car that joined).
func _kerb_solid(st: Array, s: float, paved: float, kerb_w: float, kerb_h: float, outer: float, gaps: Array = [], own := -2, off := Vector3.ZERO) -> Array:
	var out: Array = []
	for n in range(1, st.size()):
		var near_meeting := false
		for g: Array in gaps:
			for m in [n - 1, n]:
				var at: Vector3 = st[m][0] + st[m][1] * (s * (paved + outer) * 0.5)
				if Vector2(at.x, at.z).distance_to(g[0]) < g[1]:
					near_meeting = true
		if not near_meeting and own != -2:
			for m in [n - 1, n]:
				for o: float in [paved + kerb_w * 0.5, (paved + kerb_w + outer) * 0.5, outer]:
					if not near_meeting and on_paving_of_another(own, st[m][0] + st[m][1] * (s * o) + off, s):
						near_meeting = true
		if near_meeting or (st[n].size() > 4 and st[n][4] < -LIFT and st[n - 1][4] < -LIFT and absf(st[n][4] - st[n - 1][4]) < 0.001):
			continue                         # (level with the road, at a crossing: a person walks on the land there)
		var points := PackedVector3Array()
		for m in [n - 1, n]:
			var mid: Vector3 = st[m][0]
			var side: Vector3 = st[m][1]
			var h: float = st[m][4] if st[m].size() > 4 else st[m][3] if st[m].size() > 3 else kerb_h     # (a run's station carries its own height: J4's drop)
			points.append(mid + side * (s * paved) + Vector3.UP * -LIFT)
			points.append(mid + side * (s * (paved + kerb_w)) + Vector3.UP * h)
			points.append(mid + side * (s * outer) + Vector3.UP * h)
			points.append(mid + side * (s * outer) + Vector3.UP * -KERB_FOOT)
			points.append(mid + side * (s * paved) + Vector3.UP * -KERB_FOOT)
		var shape := ConvexPolygonShape3D.new()
		shape.points = points
		out.append(shape)
	return out


## Where a piece's kerbs are to have no shapes (Ada's J8, Iteration 135): round each of its
## ends where ways meet, or a way meets a street, within the widest way there and KERB_GAP
## more, as [flat place relative to the square's root, reach]. The drawn kerb runs on across
## a junction's mouth until the junction cut is built; a solid one there would be a wall
## across the road.
func kerb_gaps_of(p: Dictionary, off: Vector3) -> Array:
	var out: Array = []
	for j: Vector2i in p["ends"]:
		if meets(j):
			var f := flat(j)
			out.append([Vector2(f.x - off.x, f.y - off.z), half_width_at(j) + KERB_GAP])
	return out


func _kerb_gaps(p: Dictionary, off: Vector3) -> Array:
	# (With the junction cut the kerb's shapes come from the cut runs, J8, and need no gap:
	# the gap was the stand-in until the cut was built.)
	return kerb_gaps_of(p, off) if kerb_gap and not cut_junctions else []


## Does a place lie in any road's carriageway at its height: any way's paving (its own too),
## or a street of the squares that no way runs along? (tools/kerbs.gd asks it of every kerb
## shape's top corners: J8.)
func in_any_carriageway(at: Vector3) -> bool:
	if on_paving_of_another(-1, at):
		return true
	var near := _carriageways_near(-1, PackedVector3Array([at, at]), 0.0)
	near.erase("ways")
	return in_carriageway(near, at)


## Is any way's carriageway over this place in the world, higher than 0.5 m over it and lower
## than `reach` (a deck crossing over it, or a way on the land above a cut)? Its own way's
## paving under it is not: that is at its height. (Item 159: a lamp is not stood under one.)
func way_overhead(at: Vector3, reach: float) -> bool:
	var cs: float = city.cell_size
	var p := Vector2(at.x, at.z)
	var k := Vector2i(roundi(at.x / cs), roundi(at.z / cs))
	var seen := {}
	for dz in [-1, 0, 1]:
		for dx in [-1, 0, 1]:
			for id in in_cell.get(k + Vector2i(dx, dz), PackedInt32Array()):
				if seen.has(id):
					continue
				seen[id] = true
				var s := _ready_seg(id)
				var a := Vector2(s[0], s[1])
				var ab := Vector2(s[2], s[3]) - a
				var t := clampf((p - a).dot(ab) / maxf(0.0001, ab.length_squared()), 0.0, 1.0)
				if p.distance_to(a + ab * t) >= paved_of(list[seg_way[id]]):
					continue
				var h := lerpf(s[4], s[5], t)
				if h > at.y + 0.5 and h < at.y + reach:
					return true
	return false


## Is this place one where ways meet, or a way meets a street (not a bend of one way)?
func meets(j: Vector2i) -> bool:
	var arms: Array = city.arms(j)
	if arms.size() != 2:
		return true
	var way := -1
	for n: Vector2i in arms:
		var id: int = edges.get(city._road_key(j, n), -1)
		if id < 0:
			return true                  # a street
		if way >= 0 and seg_way[id] != way:
			return true
		way = seg_way[id]
	return false


# --- the junction cut (Ada's design, Iteration 135, Part 2) ---

## Metres from a way's middle line to the edge of its carriageway: its lanes, median and shoulder.
## (`look`: the look a stretch of it wears, look_name_at's; its kind's where none is given.)
func paved_of(w: Dictionary, look_name := "") -> float:
	var look := look_of(look_name if look_name != "" else str(w["kind"]))
	return float(w["width"]) * 0.5 + shoulder_of(w, look)


# How far a road's carriageway reaches from its middle line along one arm of a junction: the
# way's paving, or a street's ROAD_HALF.
func _arm_paved(j: Vector2i, n: Vector2i) -> float:
	var id: int = edges.get(city._road_key(j, n), -1)
	if id < 0:
		return float(city.ROAD_HALF)
	var dressed := look_name_at(j, n)
	return paved_of(list[seg_way[id]], dressed if not look_of(dressed).is_empty() else "")


## J3: an arm's mouth, how far from the junction along that arm nothing but carriageway lies:
## the greater of its two corner points, each where the edge of its carriageway meets the
## edge of the neighbouring arm's on that side, d = (paved_n + paved_arm cos a) / sin a, for
## a neighbour less than 150 degrees round (wider is a bend, with no corner). Never more than
## CORNER_MOST; 0 where the arm only bends on.
func mouth(j: Vector2i, arm: Vector2i) -> float:
	var at: Vector2 = city.corner_flat(j)
	var mine: Vector2 = (city.corner_flat(arm) - at).normalized()
	var left := TAU
	var right := TAU
	var n_left = null
	var n_right = null
	for n: Vector2i in city.arms(j):
		if n == arm:
			continue
		var turn := fposmod(mine.angle_to((city.corner_flat(n) - at).normalized()), TAU)
		if turn < 0.0001 or turn > TAU - 0.0001:
			continue
		if turn < left:
			left = turn
			n_left = n
		if TAU - turn < right:
			right = TAU - turn
			n_right = n
	var p_arm := _arm_paved(j, arm)
	var most := 0.0
	for pair in [[left, n_left], [right, n_right]]:
		var a: float = pair[0]
		if pair[1] == null or a >= deg_to_rad(150.0):
			continue
		most = maxf(most, minf(CORNER_MOST, side_mouth(p_arm, _arm_paved(j, pair[1]), a)))
	return most


## How far along an arm (carriageway p_arm each side of its middle) its whole width is clear of
## a neighbouring arm's carriageway (p_n), a radians round: up to 90 degrees that is J3's corner
## point, (p_n + p_arm cos a) / sin a, where the near edges meet. Wider, the corner point comes
## nearer the junction than the arm's middle and far side are clear of the other road (its lanes
## start at the junction's middle), so it is the furthest a point across the arm, c from its
## middle toward the neighbour, still lies in them: p_n sin a, where c = p_n |cos a| fits in the
## arm; else p_arm sin a / |cos a|, at its near edge.
static func side_mouth(p_arm: float, p_n: float, a: float) -> float:
	var c := cos(a)
	var s := sin(a)
	if c >= 0.0:
		return maxf(0.0, (p_n + p_arm * c) / s)
	return p_n * s if p_n * -c <= p_arm else p_arm * s / -c


## J5: the part of a piece's stretch (metres along it from its first junction) outside the
## mouths of the junctions at its two ends where it meets another road; at a bend of its own
## way, or a dead end, it runs on (-INF, INF).
func mouth_span(p: Dictionary) -> Vector2:
	var a: Vector2i = p["ends"][0]
	var b: Vector2i = p["ends"][1]
	var key := Vector4i(a.x, a.y, b.x, b.y)
	if not _spans.has(key):
		var out := Vector2(-INF, INF)
		var id: int = edges.get(city._road_key(a, b), -1)
		if id >= 0:
			var from_a := _cut_from(id, a, 0)
			var from_b := _cut_from(id, b, 0)
			if from_a > 0.0:
				out.x = from_a
			if from_b > 0.0:
				out.y = flat(a).distance_to(flat(b)) - from_b
		_spans[key] = out
	return _spans[key]


# How far from its end at junction j a stretch lies inside a mouth: the mouth itself where
# the stretch meets another road at j; where its own way only bends on at j, what is left of
# a mouth further along (a slip road's nose can be longer than its last stretch).
func _cut_from(id: int, j: Vector2i, depth: int, side := 0.0) -> float:
	var o: Vector2i = seg_keys[id][1] if seg_keys[id][0] == j else seg_keys[id][0]
	var arms: Array = city.arms(j)
	if arms.size() < 2:
		return 0.0
	if meets(j):
		var opening: Dictionary = _mouth_sides.get(j, {})
		if side != 0.0 and not opening.is_empty() and opening.road == seg_way[id] and opening.side == -side:
			return 0.0
		return mouth(j, o)
	if depth > 8 and (not list[seg_way[id]].has("sampled") or depth > 32):
		return 0.0
	for n: Vector2i in arms:
		if n == o:
			continue
		var next: int = edges.get(city._road_key(j, n), -1)
		if next < 0 or next == id:
			continue
		return maxf(0.0, _cut_from(next, n, depth + 1, side) - flat(j).distance_to(flat(n)))
	return 0.0


# Whether a dash's ends or middle (at c across, from..to along) lie in another road's carriageway.
func _dash_in_carriageway(near: Dictionary, st: Array, c: float, from: float, to: float, off: Vector3) -> bool:
	for d: float in [from, (from + to) * 0.5, to]:
		var at := _station(st, d)
		if in_carriageway(near, at[0] + at[1] * c + off, true, signf(c)):
			return true
	return false


# What a dash of paint drew, kept for the finder: its two ends and its middle, in the world.
func _keep_line(st: Array, c: float, from: float, to: float, p: Dictionary, off: Vector3, what := "line") -> void:
	var pts := PackedVector3Array()
	for d: float in [from, (from + to) * 0.5, to]:
		var at := _station(st, d)
		pts.append(at[0] + at[1] * c + off)
	drawn.append({"what": what, "own": edges.get(city._road_key(p["ends"][0], p["ends"][1]), -1), "name": str(p["name"]), "points": pts})


# The carriageways near a piece that its kerbs may not lie in (J1): other ways' stretches
# (not its own, nor its own way's stretches that touch it), the squares' streets that no way
# runs along, and the 14 m squares where those streets meet. `line` is the piece's middle
# line in the world.
func _carriageways_near(own: int, line: PackedVector3Array, outer: float) -> Dictionary:
	var cs: float = city.cell_size
	var reach := outer + 30.0
	var lo := Vector2(minf(line[0].x, line[1].x) - reach, minf(line[0].z, line[1].z) - reach)
	var hi := Vector2(maxf(line[0].x, line[1].x) + reach, maxf(line[0].z, line[1].z) + reach)
	var keys: Array = seg_keys[own] if own >= 0 else []
	var ways_near: Array = []
	var seen: Dictionary = {}
	for j in range(roundi(lo.y / cs), roundi(hi.y / cs) + 1):
		for i in range(roundi(lo.x / cs), roundi(hi.x / cs) + 1):
			for id in in_cell.get(Vector2i(i, j), PackedInt32Array()):
				if id == own or seen.has(id):
					continue
				seen[id] = true
				if own >= 0 and seg_way[id] == seg_way[own] and (list[seg_way[id]].has("stations") or keys.has(seg_keys[id][0]) or keys.has(seg_keys[id][1])):
					continue
				var s := _ready_seg(id)
				if maxf(s[0], s[2]) < lo.x or minf(s[0], s[2]) > hi.x or maxf(s[1], s[3]) < lo.y or minf(s[1], s[3]) > hi.y:
					continue
				ways_near.append([Vector2(s[0], s[1]), Vector2(s[2], s[3]), paved_of(list[seg_way[id]]), s[7] > 0.5, s[4], s[5], float(list[seg_way[id]]["width"]) * 0.5, float(list[seg_way[id]]["width"]) * 0.5 + outside_of(list[seg_way[id]], str(list[seg_way[id]]["kind"])) + 0.3, _mouth_side(own, id)])
	var streets: Array = []
	var corners: Array = []
	var done: Dictionary = {}
	for j in range(floori(lo.y / cs + 0.5), floori(hi.y / cs + 0.5) + 1):
		for i in range(floori(lo.x / cs + 0.5), floori(hi.x / cs + 0.5) + 1):
			var c := Vector2i(i, j)
			var street_here := false
			for n: Vector2i in city.roads.get(c, []):
				if n.y == ROW or c.y == ROW or edges.has(city._road_key(c, n)):
					continue
				street_here = true
				var key: Vector4i = city._road_key(c, n)
				if not done.has(key):
					done[key] = true
					streets.append([flat(c), flat(n)])
			if street_here:
				corners.append(flat(c))
	if ways_near.is_empty() and streets.is_empty():
		return {}
	return {"ways": ways_near, "streets": streets, "corners": corners}


## Does a place in the world lie in one of these carriageways, within 3 m of its height?
func in_carriageway(near: Dictionary, at: Vector3, lanes_only := false, side := 0.0) -> bool:
	var p := Vector2(at.x, at.z)
	for w: Array in near.get("ways", []):
		if side != 0.0 and w.size() > 8 and w[8] == -side:
			continue
		var a: Vector2 = w[0]
		var ab: Vector2 = w[1] - a
		var t := clampf((p - a).dot(ab) / maxf(0.0001, ab.length_squared()), 0.0, 1.0)
		var c := a + ab * t
		if p.distance_to(c) < float(w[6] if lanes_only else w[2]):
			var y: float = lerpf(w[4], w[5], t) if w[3] else city.height(c.x, c.y)
			if absf(y - at.y) < 3.0:
				return true
	var land := NAN
	for st: Array in near.get("streets", []):
		if p.distance_to(Geometry2D.get_closest_point_to_segment(p, st[0], st[1])) < city.ROAD_HALF:
			land = city.height(at.x, at.z) if is_nan(land) else land
			if absf(land - at.y) < 3.0:
				return true
	for c: Vector2 in near.get("corners", []):
		if absf(p.x - c.x) < city.ROAD_HALF and absf(p.y - c.y) < city.ROAD_HALF:
			land = city.height(at.x, at.z) if is_nan(land) else land
			if absf(land - at.y) < 3.0:
				return true
	return false


# Whether one side's kerb and pavement at a distance along the stretch lies in a carriageway.
func _kerb_cut_at(st: Array, s: float, paved: float, kerb_w: float, kerb_h: float, outer: float, near: Dictionary, off: Vector3, d: float) -> bool:
	var at := _station(st, d)
	var mid: Vector3 = at[0] + off
	var side: Vector3 = at[1]
	for o: float in [paved, paved + kerb_w, (paved + kerb_w + outer) * 0.5, outer]:
		var q := mid + side * (s * o)
		if in_carriageway(near, Vector3(q.x, mid.y + kerb_h, q.z), false, s):
			return true
	return false


## Where a stretch's kerbs come down to a crossing, both sides of the road: its look's kerb says "ramps":
## {"run": metres it takes, "past": metres beyond the crossing it is down}. One each end where the
## stretch meets a drawn junction of three arms or more: [the junction's place along the stretch, which way
## the stretch goes from it (1 or -1), metres from it the kerb is down as far as, the run].
func _ramps_of(ends: Array, length: float, kerb: Dictionary) -> Array:
	var out: Array = []
	var spec = kerb.get("ramps")
	if not spec is Dictionary or no_ramps or junctions == null or not draw_junctions:
		return out
	for e in 2:
		var rec: Dictionary = junctions.records.get(ends[e], {})
		if not rec.get("drawn", false) or (rec["arms"] as Array).size() < 3:
			continue
		for a: Dictionary in rec["arms"]:
			if a["to"] == ends[1 - e]:
				var look := look_of(str(a.get("look", a["kind"])))
				var cr: Dictionary = look["crossings"] if look.get("crossings") is Dictionary else {}
				var flat := float(a["mouth"]) + float(cr.get("back", 0.7)) + float(cr.get("depth", 2.6)) + float(spec.get("past", 0.2))
				if a["cut"]:
					flat = maxf(flat, float(a["join"]))
				out.append([0.0 if e == 0 else length, 1.0 if e == 0 else -1.0, flat, maxf(0.5, float(spec.get("run", 2.8)))])
	return out


## Has a junction a road whose kerbs come down to its crossings (its look's kerb "ramps")? Its ground, its
## paint and its corners are then drawn as a town's are: _ramp_corners.
func ramped(rec: Dictionary) -> bool:
	for a: Dictionary in rec["arms"]:
		if _has_ramps(a):
			return true
	return false


const RAMP_SUNK := 0.08      # a ramp's solid starts this far under the ground
# Is an arm's road one whose kerbs come down to its crossings?
func _has_ramps(a: Dictionary) -> bool:
	var kerb = look_of(str(a.get("look", a["kind"]))).get("kerb")
	return not no_ramps and int(a["way"]) >= 0 and kerb is Dictionary and kerb.get("ramps") is Dictionary


const APRON := 1.2           # metres in which a street corner's ground comes down from the drawn road to the street's own

## The corners of a road whose kerbs have ramps, where a street of the squares comes in: the pavement
## level with the road from one crossing to the other, and past the junction's ground a slope of APRON down to the
## street and its pavement, which are painted on the land, LIFT lower. No solid: a person walks on the land there.
## Returns the corners it drew (their numbers): the junction rounds none of those itself.
func _ramp_corners(rec: Dictionary, mesh: Dictionary, off: Vector3, road_col: Color) -> Array:
	var done: Array = []
	var at: Vector2 = rec["at"]
	var arms: Array = rec["arms"]
	for n in (rec["corners"] as Array).size():
		var c: Dictionary = rec["corners"][n]
		if c["kind"] != "corner":
			continue
		for pair: Array in [[arms[c["i"]], arms[c["j"]]], [arms[c["j"]], arms[c["i"]]]]:
			var w: Dictionary = pair[0]
			var t: Dictionary = pair[1]
			if w["cut"] and int(w["way"]) >= 0 and int(t["way"]) >= 0 and _has_ramps(w):       # (a country road comes in beside it: only its own sidewalk, from the crossing to where its strip starts)
				var u2: Vector2 = w["dir"]
				var v2 := Vector2(-u2.y, u2.x) * signf(Vector2(-u2.y, u2.x).dot(t["dir"]))
				var x2 := Vector2(maxf(w["mouth"], city.ROAD_HALF), w["join"])
				var gray := Color.from_string(str(look_of(str(w["look"]))["kerb"].get("pavement_color", "#8d8d88")), Color.GRAY)
				_apron(mesh, at, u2, v2, x2, Vector2(w["paved"], w["outer"]), 0.0, 0.0, gray, off)
				_apron(mesh, at, u2, v2, x2, Vector2(w["outer"], float(w["outer"]) + APRON), 0.0, -LIFT - 0.01, gray, off)
				continue
			if int(w["way"]) < 0 or int(t["way"]) >= 0 or not _kerbed(w) or absf((w["dir"] as Vector2).dot(t["dir"])) > 0.02:
				continue
			var kerb = look_of(str(w.get("look", w["kind"]))).get("kerb")
			if not kerb is Dictionary or not kerb.get("ramps") is Dictionary:
				continue
			var walk := Color.from_string(str(kerb.get("pavement_color", "#8d8d88")), Color.GRAY)
			var u: Vector2 = w["dir"]
			var v: Vector2 = t["dir"]
			var px: float = t["paved"]
			var ox: float = t["outer"]
			var pz: float = w["paved"]
			var oz: float = w["outer"]
			var join: float = t["join"]
			done.append(n)
			# (a through road's pavement lies as its own strip does, a little over the land where that is not level across: the corner starts from it)
			var from := Callable() if w["cut"] else _strip_y.bind(at, u, oz)
			if w["cut"]:                 # (a road that waits here: its own pavement starts at its join)
				_apron(mesh, at, u, v, Vector2(px, w["join"]), Vector2(pz, oz), 0.0, 0.0, walk, off)
			if join > oz:
				_apron(mesh, at, u, v, Vector2(px, ox), Vector2(oz, join), 0.0, 0.0, walk, off, from)
			_apron(mesh, at, u, v, Vector2(px, ox), Vector2(join, join + APRON), 0.0, -LIFT - 0.01, walk, off)
			_apron(mesh, at, u, v, Vector2(0.0, px), Vector2(join, join + APRON), 0.0, -LIFT - 0.01, road_col, off)
	return done


# How high a way's strip lies at a place beside it, as its piece is drawn: LIFT over the highest of the land at its middle
# and at both its outer edges. `at` is a junction on it, `u` the way it goes from there.
func _strip_y(q: Vector2, at: Vector2, u: Vector2, outer: float) -> float:
	var mid := at + u * (q - at).dot(u)
	var side := Vector2(-u.y, u.x) * outer
	return maxf(city.height(mid.x, mid.y), maxf(city.height(mid.x + side.x, mid.y + side.y), city.height(mid.x - side.x, mid.y - side.y))) + LIFT


# A rectangle of ground, x along `u` and z along `v` from `at`, in steps of 2 m or less (the land's own),
# h0 over the drawn road at its near edge and h1 at its far one (`from`: the near edge's own height, a Callable of the place).
func _apron(mesh: Dictionary, at: Vector2, u: Vector2, v: Vector2, x: Vector2, z: Vector2, h0: float, h1: float, col: Color, off: Vector3, from := Callable()) -> void:
	var nx := maxi(1, ceili((x.y - x.x) / 2.0))
	var nz := maxi(1, ceili((z.y - z.x) / 2.0))
	var p := func(i: int, k: int) -> Vector3:
		var q: Vector2 = at + u * lerpf(x.x, x.y, float(i) / nx) + v * lerpf(z.x, z.y, float(k) / nz)
		var y := _jy(q)
		if from.is_valid():
			y = lerpf(from.call(q), y, float(k) / nz)
		return Vector3(q.x, y + lerpf(h0, h1, float(k) / nz), q.y) - off
	for i in nx:
		for k in nz:
			_quad(mesh, p.call(i, k), p.call(i + 1, k), p.call(i, k + 1), p.call(i + 1, k + 1), col, Vector3.UP)


# One side's kerb as runs along the piece, each a list of stations [middle, across, distance
# along the stretch, the kerb's height there]: cut where it would lie in a carriageway (J1, to
# CUT_TRUE), and at each cut brought down to the road over DROP (J4). The piece's own ends at a
# square's edge are not cuts: the next square's piece carries the kerb on.
func _kerb_runs(st: Array, s: float, paved: float, kerb_w: float, kerb_h: float, outer: float, near: Dictionary, off: Vector3, d0: float, d1: float, drop0 := false, drop1 := false, ramps: Array = []) -> Array:
	var spans: Array = []            # [from, to, cut at from, cut at to]
	if near.is_empty():
		spans.append([d0, d1, false, false])
	else:
		var n := maxi(1, ceili((d1 - d0) / CUT_STEP))
		var start := d0
		var start_cut := false
		var prev_ok := false
		var prev_d := d0
		for i in n + 1:
			var d := lerpf(d0, d1, float(i) / n)
			var ok := not _kerb_cut_at(st, s, paved, kerb_w, kerb_h, outer, near, off, d)
			if i > 0 and ok != prev_ok:
				# The edge between, to CUT_TRUE, always on the side the kerb may be.
				var good := d if ok else prev_d
				var bad := prev_d if ok else d
				while absf(good - bad) > CUT_TRUE:
					var m := (good + bad) * 0.5
					if _kerb_cut_at(st, s, paved, kerb_w, kerb_h, outer, near, off, m):
						bad = m
					else:
						good = m
				if ok:
					start = good
					start_cut = true
				else:
					spans.append([start, good, start_cut, true])
			elif i == 0 and ok:
				start = d
			prev_ok = ok
			prev_d = d
		if prev_ok:
			spans.append([start, d1, start_cut, false])
	for sp: Array in spans:
		if drop0 and sp[0] <= d0 + 0.001:
			sp[2] = true                 # (a bare end of the stretch, _bare_end: dropped as at a cut)
		if drop1 and sp[1] >= d1 - 0.001:
			sp[3] = true
	var out: Array = []
	for sp: Array in spans:
		var a: float = sp[0]
		var b: float = sp[1]
		if b - a < CUT_TRUE:
			continue
		var ds: Array = [a, b]
		if sp[2] and a + DROP < b:
			ds.append(a + DROP)
		if sp[3] and b - DROP > a:
			ds.append(b - DROP)
		for rp: Array in ramps:          # (where the kerb comes down to a crossing, and where it is up again: _ramps_of)
			for d: float in [rp[0] + rp[1] * rp[2], rp[0] + rp[1] * (rp[2] + rp[3])]:
				if d > a and d < b:
					ds.append(d)
		for e: Array in st:
			if e[2] > a and e[2] < b:
				ds.append(e[2])
		ds.sort()
		var sub: Array = []
		var last := -INF
		for d: float in ds:
			if d - last < 0.01:
				continue
			last = d
			var f := 1.0
			if sp[2]:
				f = minf(f, (d - a) / DROP)
			if sp[3]:
				f = minf(f, (b - d) / DROP)
			var at := _station(st, d)
			var g := 1.0
			for rp: Array in ramps:
				g = minf(g, clampf(((d - rp[0]) * rp[1] - rp[2]) / rp[3], 0.0, 1.0))
			# (the kerb's height as drawn, over the drawn road; and its solid's, which at a ramp comes down
			# past it to the ground a person walks on, LIFT under the drawn road as everywhere on a road, and
			# RAMP_SUNK into it: a strip lies as high as the land's highest side, so its solid would end in a lip on the lower one)
			sub.append([at[0], at[1], d, kerb_h * clampf(f, 0.0, 1.0) * g, lerpf(-LIFT - RAMP_SUNK, kerb_h, g) if g < 1.0 else kerb_h * clampf(f, 0.0, 1.0)])
		if sub.size() >= 2:
			out.append(sub)
	return out


# A run (_kerb_runs) cut where it enters and leaves `span` (metres along the stretch): [its stations, whether within the span].
func _split_run(sub: Array, span: Vector2) -> Array:
	if span.y <= span.x or span.y <= sub[0][2] or span.x >= sub[sub.size() - 1][2]:
		return [[sub, false]]
	var row: Array = [sub[0]]
	for n in range(1, sub.size()):
		var a: Array = sub[n - 1]
		var b: Array = sub[n]
		for d: float in [span.x, span.y]:
			if d > a[2] + 0.01 and d < b[2] - 0.01:
				var f: float = (d - a[2]) / (b[2] - a[2])
				row.append([a[0].lerp(b[0], f), a[1].lerp(b[1], f), d, lerpf(a[3], b[3], f), lerpf(a[4], b[4], f)])
		row.append(b)
	var out: Array = []
	for n in range(1, row.size()):
		var mid: float = (row[n - 1][2] + row[n][2]) * 0.5
		var within := mid > span.x and mid < span.y
		if out.is_empty() or out[-1][1] != within:
			out.append([[row[n - 1]], within])
		out[-1][0].append(row[n])
	return out


# A flat band across a run (o0, o1 metres right of the middle line, either order) at each
# station's own height.
func _band(mesh: Dictionary, sub: Array, o0: float, o1: float, col: Color) -> void:
	for n in range(1, sub.size()):
		var a: Array = sub[n - 1]
		var b: Array = sub[n]
		_quad(mesh, a[0] + a[1] * o0 + Vector3.UP * a[3], a[0] + a[1] * o1 + Vector3.UP * a[3], b[0] + b[1] * o0 + Vector3.UP * b[3], b[0] + b[1] * o1 + Vector3.UP * b[3], col, Vector3.UP)


# An upright band along a run at o metres across: from the road up to the station's height
# (from_road), or from `below` under that height up to it; facing `facing` (+1 to the right).
func _band_wall(mesh: Dictionary, sub: Array, o: float, from_road: bool, below: float, col: Color, facing: float) -> void:
	for n in range(1, sub.size()):
		var a: Array = sub[n - 1]
		var b: Array = sub[n]
		if from_road and a[3] < 0.005 and b[3] < 0.005:
			continue
		var pa: Vector3 = a[0] + a[1] * o
		var pb: Vector3 = b[0] + b[1] * o
		var ya0: float = 0.0 if from_road else a[3] - below
		var yb0: float = 0.0 if from_road else b[3] - below
		_quad(mesh, pa + Vector3.UP * ya0, pa + Vector3.UP * a[3], pb + Vector3.UP * yb0, pb + Vector3.UP * b[3], col, a[1] * facing)


# What a run drew, kept for the finder: each stretch between two stations, its four corners
# and its middle in the world, at the kerb's top.
func _keep(sub: Array, s: float, paved: float, outer: float, own: int, name: String, off: Vector3) -> void:
	for n in range(1, sub.size()):
		var pts := PackedVector3Array()
		for e: Array in [sub[n - 1], sub[n]]:
			for o: float in [paved, outer]:
				pts.append(e[0] + e[1] * (s * o) + Vector3.UP * e[3] + off)
		pts.append((pts[0] + pts[1] + pts[2] + pts[3]) * 0.25)
		drawn.append({"what": "kerb", "own": own, "name": name, "points": pts, "h": [sub[n - 1][3], sub[n][3]]})   # (h: the kerb's height over the road at each end, for the finder's ends in mid-air)


# A flat band from o0 to o1 metres across (o0 < o1), dy above the road, from d0 to d1 along
# the stretch. With rag, its two edges wander by up to that much, the same on every machine.
func _ribbon(mesh: Dictionary, st: Array, o0: float, o1: float, dy: float, col: Color, d0: float, d1: float, rag := 0.0, off := Vector3.ZERO) -> void:
	var before: Array = []
	var ds: Array = [d0]
	for n in st.size():
		if st[n][2] > d0 and st[n][2] < d1:
			ds.append(st[n][2])
	ds.append(d1)
	for d: float in ds:
		var at := _station(st, d)
		var mid: Vector3 = at[0] + Vector3.UP * dy
		var side: Vector3 = at[1]
		var l0 := o0
		var r0 := o1
		if rag > 0.0:
			var w := mid + off
			l0 -= rag * (0.5 + 0.5 * sin(w.x * 0.37 + w.z * 0.23) * cos(w.x * 0.11 - w.z * 0.31))
			r0 += rag * (0.5 + 0.5 * sin(w.x * 0.29 - w.z * 0.41) * cos(w.x * 0.17 + w.z * 0.13))
		var l := mid + side * l0
		var r := mid + side * r0
		if not before.is_empty():
			_quad(mesh, before[0], before[1], l, r, col, Vector3.UP)
		before = [l, r]


# An upright band at o metres across, from y0 to y1 above the road, facing `facing` (+1 to the right).
func _wall(mesh: Dictionary, st: Array, o: float, y0: float, y1: float, col: Color, d0: float, d1: float, facing: float) -> void:
	var before: Array = []
	var ds: Array = [d0]
	for n in st.size():
		if st[n][2] > d0 and st[n][2] < d1:
			ds.append(st[n][2])
	ds.append(d1)
	for d: float in ds:
		var at := _station(st, d)
		var b: Vector3 = at[0] + at[1] * o
		if not before.is_empty():
			_quad(mesh, before[0], before[1], b + Vector3.UP * y0, b + Vector3.UP * y1, col, at[1] * facing)
		before = [b + Vector3.UP * y0, b + Vector3.UP * y1]


# One side (s: -1 left, 1 right) of a cut's wall along a piece's stations: its face to the
# road and its top drawn into `mesh`, and one solid shape for each pair of stations where the
# land stands WALL_LEAST or more above the road. The face stands at the levelled floor's
# edge; the top is level with the land at the wall's back, WALL_THICK further out. On the top's
# edge over the road stands a parapet `parapet` high and PARAPET_THICK thick (item 269), drawn and
# solid, so nothing on the land beside drives or walks over the edge; 0: none.
# No parapet stands within `clear_reach` of a point of `clear` (the line's stations, square-local
# x and z: item 204, the parapet stood across Stanehollow's ramp onto its platform).
func _cut_wall(mesh: Dictionary, st: Array, s: float, levelled: float, off: Vector3, col: Color, parapet: float = CUT_PARAPET, clear: Array = [], clear_reach := STATION_CLEAR, crossings: Array = [], mouths: Array = []) -> Array:
	var shapes: Array = []
	var before: Array = []
	for e: Array in st:
		var mid: Vector3 = e[0]
		var side: Vector3 = e[1] * s
		var road := mid.y - LIFT
		var inner := mid + side * levelled
		var back := mid + side * (levelled + WALL_THICK)
		var bank := mid + side * (levelled + CUT_BANK)
		var half := (bank + back) * 0.5
		var top := maxf(maxf(city.height(back.x + off.x, back.z + off.z), city.height(bank.x + off.x, bank.z + off.z)), city.height(half.x + off.x, half.z + off.z)) - off.y + WALL_LIP
		var now := [Vector3(inner.x, road - WALL_FOOT, inner.z), Vector3(inner.x, top, inner.z), Vector3(back.x, top, back.z), Vector3(back.x, road - WALL_FOOT, back.z), top - road, side]
		var in_mouth := false
		if not before.is_empty():
			var mid_at := Vector2((before[1].x + now[1].x) * 0.5, (before[1].z + now[1].z) * 0.5)
			for c: Vector2 in mouths:
				if mid_at.distance_to(c) < MOUTH_CLEAR:
					in_mouth = true
		if not before.is_empty() and not in_mouth and maxf(float(before[4]), float(now[4])) >= WALL_LEAST:
			_quad(mesh, before[0], before[1], now[0], now[1], col, -side)
			_quad(mesh, before[1], before[2], now[1], now[2], col.lightened(0.1), Vector3.UP)
			var shape := ConvexPolygonShape3D.new()
			shape.points = PackedVector3Array([before[0], before[1], before[2], before[3], now[0], now[1], now[2], now[3]])
			shapes.append(shape)
			var by_station := false
			var at := Vector2((before[1].x + now[1].x) * 0.5, (before[1].z + now[1].z) * 0.5)
			for c: Vector2 in clear:
				if at.distance_to(c) < clear_reach:
					by_station = true
			for c: Array in crossings:
				if absf((at - c[0]).dot(c[1])) < float(c[2]) + (levelled + PARAPET_THICK) * float(c[3]):      # (a wall stands `levelled` off the middle, so a slanted road meets it that much further along)
					by_station = true
			if parapet > 0.0 and not by_station:
				var up := Vector3.UP * parapet
				var b_in: Vector3 = before[1]
				var n_in: Vector3 = now[1]
				var b_out: Vector3 = b_in + before[5] * PARAPET_THICK
				var n_out: Vector3 = n_in + now[5] * PARAPET_THICK
				var cap := col.lightened(0.18)
				_quad(mesh, b_in, b_in + up, n_in, n_in + up, col, -now[5])               # its face to the road (on with the wall's)
				_quad(mesh, b_in + up, b_out + up, n_in + up, n_out + up, cap, Vector3.UP)  # its coping
				_quad(mesh, b_out, b_out + up, n_out, n_out + up, col, now[5])             # its back, to the land
				var rail := ConvexPolygonShape3D.new()
				rail.points = PackedVector3Array([b_in, b_in + up, b_out, b_out + up, n_in, n_in + up, n_out, n_out + up])
				shapes.append(rail)
		before = now
	return shapes


# Where roads and streets cross over a rail stretch (its two places in the world, the whole stretch
# and not the piece of it in one square: a street lies on a square's edge, so its crossing is at the
# end of the pieces on both sides), for _cut_wall's gap in its parapet (item 208): each [the crossing,
# square-local x and z; the stretch's direction across the land; how far along it from the crossing
# the gap reaches: the road's paved half over the sine of their angle, plus CROSS_CLEAR; and how much
# further for each metre a wall stands off the middle, the cotangent of their angle]. The stretch
# is looked at CROSS_CLEAR past each end and more, so a road just beyond its end still makes a gap.
# A road running beside the cut crosses nothing and keeps its parapet (item 269).
const CROSS_LOOK := 20.0
func _crossings_over(from: Vector3, to: Vector3, off: Vector3) -> Array:
	var out: Array = []
	var a := Vector2(from.x, from.z)
	var b := Vector2(to.x, to.z)
	var length := a.distance_to(b)
	if length < 0.01:
		return out
	var dir := (b - a) / length
	a -= dir * CROSS_LOOK
	b += dir * CROSS_LOOK
	var found: Array = []         # [p, q, paved half]
	var mid := (a + b) * 0.5
	for sg: Array in city.road_segments_near([Vector3(mid.x, 0.0, mid.y)], length * 0.5 + CROSS_LOOK + city.cell_size):
		found.append([city.corner_flat(sg[0]), city.corner_flat(sg[1]), float(city.ROAD_HALF)])
	var ids := {}
	var cs: float = city.cell_size
	var lo := Vector2i(roundi(minf(a.x, b.x) / cs) - 1, roundi(minf(a.y, b.y) / cs) - 1)
	var hi := Vector2i(roundi(maxf(a.x, b.x) / cs) + 1, roundi(maxf(a.y, b.y) / cs) + 1)
	for j in range(lo.y, hi.y + 1):
		for i in range(lo.x, hi.x + 1):
			for id: int in in_cell.get(Vector2i(i, j), PackedInt32Array()):
				ids[id] = true
	for id: int in ids:
		if id < 0 or id >= seg.size():
			continue
		var sw: PackedFloat32Array = seg[id]
		found.append([Vector2(sw[0], sw[1]), Vector2(sw[2], sw[3]), paved_of(list[seg_way[id]])])
	for f: Array in found:
		var hit = Geometry2D.segment_intersects_segment(a, b, f[0], f[1])
		if hit == null:
			continue
		var rd: Vector2 = (f[1] - f[0]).normalized()
		var sine := maxf(absf(dir.cross(rd)), 0.3)
		out.append([Vector2(hit.x - off.x, hit.y - off.z), dir, float(f[2]) / sine + CROSS_CLEAR, absf(dir.dot(rd)) / sine])
	return out


# A rail line's stations, square-local x and z (off taken away), for _cut_wall's gap in its parapet.
func _stations_near(name: String, off: Vector3) -> Array:
	var out: Array = []
	if lines == null or not lines.list.has(name):
		return out
	var run: PackedVector3Array = lines.list[name]["run"]
	for s: Dictionary in lines.list[name]["stations"]:
		var w: Vector3 = run[int(s["at"])]
		out.append(Vector2(w.x - off.x, w.z - off.z))
	return out


# Two triangles: left and right at one end, left and right at the other, turned so that they face `facing`.
func _quad(mesh: Dictionary, l0: Vector3, r0: Vector3, l1: Vector3, r1: Vector3, col: Color, facing: Vector3) -> void:
	var tri := PackedVector3Array([l0, r1, r0, l0, l1, r1])
	var normal := (r0 - l0).cross(r1 - l0).normalized()
	if normal.dot(facing) < 0.0:
		tri = PackedVector3Array([l0, r0, r1, l0, r1, l1])
		normal = -normal
	mesh["v"].append_array(tri)
	for n in 6:
		mesh["c"].append(col)
		mesh["n"].append(normal)
	_pattern_uv(mesh, 6)


## A deterministic number from 0 to 1 for three whole numbers: the same on every machine.
static func _hash01(a: int, b: int, c: int) -> float:
	var h: int = (a * 73856093) ^ (b * 19349663) ^ (c * 83492791)
	h = (h ^ (h >> 13)) * 1274126177
	h = h ^ (h >> 16)
	return float(h & 0xFFFF) / 65535.0


# --- looking the map's ways over ---

## Every place where two stretches cross without meeting: {"at", "ways": [name, name],
## "gap": how far apart in height the two roads are there}. One should be a bridge.
func crossings() -> Array:
	var out: Array = []
	var seen: Dictionary = {}
	for k: Vector2i in in_cell:
		var here: PackedInt32Array = in_cell[k]
		for i in here.size():
			for j in range(i + 1, here.size()):
				var p: int = here[i]
				var q: int = here[j]
				var pair := Vector2i(mini(p, q), maxi(p, q))
				if seen.has(pair):
					continue
				seen[pair] = true
				if seg_keys[p].has(seg_keys[q][0]) or seg_keys[p].has(seg_keys[q][1]):
					continue
				var a := Vector2(seg[p][0], seg[p][1])
				var b := Vector2(seg[p][2], seg[p][3])
				var c := Vector2(seg[q][0], seg[q][1])
				var d := Vector2(seg[q][2], seg[q][3])
				var den := (b - a).cross(d - c)
				if absf(den) < 0.000001:
					continue
				var t := (c - a).cross(d - c) / den
				var u := (c - a).cross(b - a) / den
				if t < 0.0 or t > 1.0 or u < 0.0 or u > 1.0:
					continue
				var sp := _ready_seg(p)
				var sq := _ready_seg(q)
				var at := a.lerp(b, t)
				var yp := lerpf(sp[4], sp[5], t)
				var yq := lerpf(sq[4], sq[5], u)
				var names: Array = [list[seg_way[p]]["name"], list[seg_way[q]]["name"]]
				var said := false            # (a road crossed exactly at one of its places crosses two of its stretches: that is one crossing)
				for prior: Dictionary in out:
					if prior["ways"] == names and Vector2(prior["at"].x - at.x, prior["at"].z - at.y).length() <= JOIN:
						said = true
				if not said:
					out.append({"at": Vector3(at.x, maxf(yp, yq), at.y), "ways": names, "gap": absf(yp - yq)})
	return out


## The map's ways in numbers: how many, how many places and junctions, and how many
## stretches are shorter, longer or more sharply bent than the form asks for.
func report() -> Dictionary:
	var out := {"ways": list.size(), "stretches": seg.size(), "made": place.size(), "corners": 0, "meetings": 0, "short": 0, "long": 0, "sharp": 0, "decks": 0, "faults": faults.size()}
	var keys: Dictionary = {}
	for id in seg.size():
		for key: Vector2i in seg_keys[id]:
			keys[key] = true
		var far := Vector2(seg[id][0], seg[id][1]).distance_to(Vector2(seg[id][2], seg[id][3]))
		if far < NEAREST - 0.5:
			out["short"] += 1
		if far > FURTHEST + 0.5:
			out["long"] += 1
		if seg[id][7] > 0.5:
			out["decks"] += 1
	for key: Vector2i in keys:
		if key.y != ROW:
			out["corners"] += 1
		if city.arms(key).size() >= 3:
			out["meetings"] += 1
	for w: Dictionary in list:
		var segs: PackedInt32Array = w["segs"]
		for n in segs.size():
			if n == 0 and not w["closed"]:
				continue
			var before: int = segs[posmod(n - 1, segs.size())]
			if seg_keys[before][1] == seg_keys[segs[n]][0] and rad_to_deg(_right(before).angle_to(_right(segs[n]))) > SHARPEST + 0.5:
				out["sharp"] += 1
	return out
