extends Node3D
## The city: a grid of blocks on shaped ground, loaded around players and put away behind them.
##
## A map file lists which block sits in which grid cell, and how high the land is at each
## road junction (the corners of the cells):
##     { "cell_size": 100, "water_level": 0, "seabed": -6,
##       "heights": { "origin": [-2, -2], "rows": [[3, 5, 9], [3, 4, 7], ...] },
##       "cells": [ { "at": [0, 0], "block": "base:block_one" }, ... ] }
## "rows" run north to south, each row west to east, starting at the junction "origin".
## Any junction not listed sits on the seabed.
##
## The sea lies at "water_level" everywhere. Water that stands higher (a reservoir, a tarn)
## is listed under "waters", each with its own level and the cells it lies in:
##       "waters": [ { "name": "The reservoir", "level": 60, "cells": [[11, -30], [12, -30]] } ]
## Inside those cells everything below that level is under water: you swim in it, it is
## drawn, and the shore shows on the map. The land round the cells has to stand above the
## level, or the water would end in a wall (tools/make_map.py checks). See water_at().
##
## A big map is easier drawn than listed. "grid" is a picture of the map, one letter a cell,
## and "legend" says which block each letter is ("turns", the same shape, gives each cell
## 0-3 quarter turns so one block does not look the same everywhere):
##       "legend": { "T": "base:terrace", "~": "base:shore" },
##       "grid": { "origin": [-1, -1], "rows": ["~~~", "~T~", "~~~"], "turns": ["000", "010", "000"] }
## Anything in "cells" is added on top (a cell there can also give "turn" and "height").
##
## Streets run along every side of a block unless the block says "roads": false. Extra roads
## through open country are listed as runs of junctions joined by straight lines:
##       "roads": [ [[4, -6], [4, 6]], [[-6, 6], [7, 6], [7, -6]] ]
## A road that lies anywhere (a ring, a curve, a diagonal, a bridge) is a "way": a run of
## places in metres with its lanes, speed and rank. core/ways.gd says how they are written
## and what the city makes of them; way_strips() hands their shape to whatever draws them.
## Some roads matter more than others. "main_roads" lists them the same way, each with an
## optional "speed" (metres a second, instead of what the blocks beside it say) and "rank"
## (1 unless you say; a higher rank beats a lower one):
##       "main_roads": [ { "run": [[-6, 0], [7, 0]], "speed": 11 }, { "run": [[0, -6], [0, 6]] } ]
## Where roads meet, the ranks decide who goes first (see line_at()):
##   - a road of higher rank has the right of way; the others get a broken give-way line;
##   - roads of equal rank all get a stop line, if they are town streets, and take turns;
##   - where a road only bends or carries on (two ways in), nothing is painted.
## A main road has a double line down its middle.
## Traffic lights. If the map has "traffic_lights", every junction where main roads meet
## (three or more of its arms belong to main roads) gets them instead of stop lines:
##       "traffic_lights": { "green": 12, "amber": 3, "gap": 1.5,
##                           "model": "base:models/traffic_light.glb",
##                           "also": [[2, 3]], "not": [[0, 6]], "main_roads": true }
##   green, amber   seconds each way shows green, then amber
##   gap            seconds everything is red between one way and the other
##   model          the post: its front faces the traffic it is for; its surfaces with the
##                  roles "lamp_red", "lamp_amber" and "lamp_green" are lit one at a time
##   also, not      junctions to add (any with three or more ways in) or leave out
##   main_roads     false: only the junctions listed under "also"
##   six_arms       false: no lights at the corners where a way's two arms meet four street
##                  arms (six_arm_corners); otherwise they have three phases: the way's arms,
##                  then north-south, then east-west, with a post facing each arm
## North-south traffic and east-west traffic take turns. The host counts the time and
## tells everyone each change, so every machine shows the same colours (see light_for()).
##
## The ground between junctions is worked out from those numbers:
##   - a junction is flat, at its listed height;
##   - a street runs smoothly from one junction's height to the next, level from kerb to kerb;
##   - a block follows the land between its four junctions. Every building gets a level
##     patch of ground under it (a building you can walk into gets one at the height of its
##     door), and the land meets the patch over a few metres. "pad": false on a building
##     leaves the ground alone; "pad": "some name" makes several buildings share one level.
##   - a block can add rolling ground of its own: "rough": 2.5 is that many metres of rise
##     and fall. It fades away towards streets and towards neighbours that have none.
##   - "level": true makes the whole block one level pad instead (a quay, a parade ground),
##     at the average of its four junctions or its own "height", with a bank round the edge.
## A block is a data file in a mod's blocks/ folder (buildings, paint, things, paths), drawn
## relative to the centre of its cell. Buildings and things are listed as if the ground were
## flat; the city stands each one on the land where it is.
##
## Blocks come and go in two stages, so nothing appears in plain sight:
##   - the SHELL (ground, buildings, lamp posts) is built far off, inside the haze, on every
##     player's machine, for the blocks round that player (the host: round every player);
##   - the LIFE of a block (its cars, furniture, glass, route-finding) is the host's, and only
##     exists close to a player. When everyone has left, its things are put away with their
##     exact positions and brought back when someone returns.
## Further off than that, every block has a rough stand-in (the far view, far_view.gd): its
## land, a plain box for each building, a box of leaves for each tree. It shows faintly
## through the haze, so hills and the skyline are there from anywhere. "far_view": false
## in the map file leaves it out. The map's ways are in it too, one ribbon mesh for the
## whole map (FarView.build_ways); "far_ways": false leaves only them out.

const MapBuilder := preload("res://core/map_builder.gd")
const Look := preload("res://core/look.gd")
const FarView := preload("res://core/far_view.gd")
const Batch := preload("res://core/batch.gd")
const BuildingDetail := preload("res://core/building_detail.gd")
const BlockScene := preload("res://core/block_scene.gd")
const Baked := preload("res://core/baked.gd")
const Ways := preload("res://core/ways.gd")
const Districts := preload("res://core/districts.gd")
const StreetPiece := preload("res://core/street_piece.gd")
const Land := preload("res://core/land.gd")

const SHELL_KEEP := 50.0         # a built block is kept this much further out than it would be built, so that turning round on the edge builds nothing twice
const LIVE_WITHIN := 110.0       # a block this close to a player is brought to life
const SLEEP_BEYOND := 160.0      # a block this far from every player has its things put away
const LIT_WITHIN := 130.0        # street lamps only cast light this close (far ones still glow)
const WORK_BUDGET_USEC := 2500   # each step, pieces of block work are done until this much time has gone (see _work)
const THINGS_BUDGET_USEC := 2000 # a block's things come out a few at a time, this long each step
const HURRY_BUDGET_USEC := 6000  # ...and this much block work each step while someone stands where nothing is built or alive yet (they arrived from nowhere: a respawn, a guest joining)
const RIDING_NEEDS := 20.0       # a block this close to a player in a vehicle is built at once if it is still missing: a car cannot wait for its ground
const BUILD_PIECES := ["heights", "heights 2", "ground", "solid", "street", "street things", "buildings", "trees"]
# Loading ahead of speed (iteration 135, Part 1; docs/lessons/streaming.md rows 3, 5 and 7). A
# map may give any of these its own under "stream": {"feed": 8, "least_reach": 400, ...}.
const STREAM := {
	"feed": 10.7,          # squares a second the loader is trusted to build, until it has measured its own (two thirds of the most measured, Iteration 144, the Mac, 60 frames a second)
	"supply_secs": 10.0,   # the loader's own supply (squares built a second while it had squares waiting) is measured over about this many seconds of such work (item 42; over 4 it swung from 10.5 to 6.1 and back in twenty seconds of the city at 30 frames a second, with one square's 300 ms street)...
	"supply_share": 0.9,   # ...and this share of it is trusted as the feed (the reach for a speed comes from that, not from "feed")...
	"supply_least": 2.0,   # ...never under this many squares a second...
	"supply_most": 40.0,   # ...nor over this many
	"supply_after": 1.0,   # ...and only once this many seconds of work have been measured ("feed" until then)
	"supply_fall": 0.1,    # the feed follows the measure down by at most this share a second (as "cut")...
	"supply_rise": 0.1,    # ...and up by at most this share a second (up at once, a measure of 9 that jumped to 18 as the mover left the city doubled the reach in ten seconds)
	"least_reach": 350.0,  # a fast mover's built disc is never cut below this radius
	"lead_secs": 2.0,      # the disc is centred this many seconds ahead along the speed...
	"smooth_secs": 0.5,    # ...the speed smoothed over this long
	"air_height": 80.0,    # an anchor in an aircraft more than this far above the ground wakes nothing
	"late_share": 0.85,    # a square inside this share of its mover's reach (the design said half: at 30 frames a second the front of the disc lagged unseen, Iteration 149)...
	"late_secs": 2.0,      # ...waiting this long: the reach is cut...
	"cut": 0.1,            # ...by this share a second (never under least_reach)...
	"regrow": 0.05,        # ...and grows back by this share of the view a second while nothing is late
	"behind": 0.75,        # a square inside this share of the reach still waiting: the loader has HURRY_BUDGET_USEC
	"start_secs": 1.0,     # a square that will be outside its disc this many seconds from now is not begun (it would be dropped half built)
	"ceiling_ms": 12.0,    # a frame's block work begins no piece that would, by what it has lately taken on squares like this, take it past this (A7)...
	"ceiling_margin": 1.0, # ...with this much to spare (1.15 cut the jet's supply at 30 frames a second by a sixth, Iteration 158)...
	"street_slice_ms": 4.0, # a square's ways are drawn a part at a time, each frame's share begun while this much of it is left (item 39: the circle's square was 300 ms in one frame)
	"ceiling_peak": 0.0,  # ...and this share of its recent slowest counted against it as well as its mean (1.0 cost the same, and gained nothing over 1.15)
	"heights_jobs": 4.0,   # squares' heights worked out on other threads at once, at most (item 23: with no cap the loader began 30 a frame, the pool's queue backed up, and squares begun on the trailing side were dropped half built waiting for theirs)
}
const TELEPORT := 250.0  # an anchor that moves this far in one step was put there: its speed starts again from 0
const ROUTES_PENDING := 1        # a waking block's stage while its routes are worked out on another thread
const THINGS := 2                # ...and while its things come out
const ROAD_HALF := 7.0           # half the width of the road between two blocks
const LANE := 3.5                # how far right of the centre line traffic drives
const NAV_BORDER := 3.0
const PAD := 34.0                # a "level" block is level out to this far from its centre...
const BANK := 39.5               # ...and has met the pavement by here
const PAD_MARGIN := 1.0          # the ground is level this far past a building's walls...
const PAD_HOLD := 3.0            # ...or this far, round a building you can walk into (a full square of the ground mesh, corner to corner)
const PAD_BLEND := 5.0           # ...and has rejoined the land this much further out
const PAD_EDGE := 38.5           # patches fade out between here...
const PAD_EDGE_END := 42.5       # ...and here, so pavements and streets keep their own shape
const PAD_BUCKET := 10.0
const ROUGH_FLAT := 9.0          # rolling ground stays this far back from the edge of a block
const RAMP_EASE := 0.14          # how much of a street's length is spent easing into and out of its slope
const FENCE_PIECE := 5.0         # long thin things (fences, hedges) step down a slope in pieces this long
const LOT := 39.0                # the block's own ground colour reaches this far
const STAND_STEEP := 0.4         # ground that falls more than this in a metre is a bank: nothing a block places is stood on one...
const STAND_REACH := 8           # ...it is stood on gentler ground up to this many metres away
const TREE_MODELS := ["base:models/tree_oak.glb"]      # what a scatter plants if it names no "models" and the map has no "tree_models"
const TREE_FLAT := {"tinted": ["leaves", "leaves_dark"]}
const STREET_SLOTS := [-33.0, -22.0, -11.0, 11.0, 22.0, 33.0]      # places along one side of a block's pavement where the street mix may stand something (lamp posts have the middle and the corners)
const STOP_LINE_AT := 11.6       # a stop line is this far from the middle of its junction (as the ground shader paints it and the traffic script expects it)
const KERB_LINE := 0.65          # things on the kerb line stand this far in from the kerb...
const BACK_LINE := 3.45          # ...and things on the back line this far, against the lot
const SCATTER_ROOM := 0.7        # a scattered tree stands at least this far from a building's wall (half that from a fence or a hedge)
const WAY_ROOM := 2.0           # ...and at least this far past the edge of a way's strip (half its width from its middle line)
const KEEP_OFF_WAY := 0.5       # J6: a block's things stand this far outside a way's outer edge (its pavement's back), or WAY_ROOM past its strip, whichever is further (on_way_strip)
const NO_FOOT_KINDS := ["motorway", "ramp"]      # ways nobody walks on, beside or across (a map may give its own "no_foot_kinds")
const FOOT_ROOM := 3.0           # ...out to this far past the edge of their lanes (a hard shoulder)
const FOOT_HEIGHT := 3.0       # ...at the road's own height: this far over or under it (a bridge over it, a deck over you) is not on it
const SCATTER_DOOR := 3.0        # ...and this much ground outside a door is kept clear of them
const STEP := 2.0                # size of one square of the ground mesh
const MAX_PAINT := 40
const WIRE_PIECES := 6           # a wire between two poles hangs in this many straight pieces
const FAR_COUNTRY_TILE := 16     # open country seen from far off is one sheet, cut into pieces this many squares a side
# The far sheet of open country leaves out every square whose real ground is built: one
# dot of `built` for each square of the map's extent says which.
const FAR_COUNTRY_SHADER := """
shader_type spatial;
uniform sampler2D built : filter_nearest, repeat_disable;
uniform vec4 box;
varying vec2 place;
void vertex() {
	place = ((MODEL_MATRIX * vec4(VERTEX, 1.0)).xz - box.xy) * box.zw;
}
void fragment() {
	if (texture(built, place).r > 0.5) {
		discard;
	}
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 1.0;
}
"""

var main: Node
var map: Dictionary = {}
var cell_size := 100.0
var shell_within := 240.0        # a block this close to a player has its ground and buildings built (the rule "View distance" sets it)
var shell_beyond := 290.0        # ...and they are taken down beyond this
var water_level := 0.0
var seabed := -6.0
var waters: Array = []           # the map's "waters": water standing above the sea, each {name, level, cells}
var _water_of: Dictionary = {}   # Vector2i cell -> the level of the water lying in it (only cells of "waters")
var _lands: Dictionary = {}      # Vector2i square -> land_at(), worked out once each
var cells: Dictionary = {}       # Vector2i -> {block_id, block, root, live, stash, visited, pad, level; building, waking while under way}
## Open country: every square inside the map's "extent" that the map lists no block for.
## It has no entry in `cells`. Its entry is made the first time something asks about the
## square (cell_at()), kept in _open while anything is built or left there, and dropped
## again when everyone has gone: a map of forty thousand squares costs what its listed
## blocks cost, and what stands near the players.
var country: Dictionary = {}     # the block open country is made of (the map's "country"); empty when the map has none
var country_id := ""             # ...and what it is called in logs
var has_country := false
var lo := Vector2i.ZERO          # the map reaches from this square...
var hi := Vector2i.ZERO          # ...to this one: its "extent", and every listed block
var _ext_lo := Vector2i.ZERO     # the "extent" alone: open country is from here...
var _ext_hi := Vector2i(-1, -1)  # ...to here
var _open: Dictionary = {}       # Vector2i -> the entries of open country that exist just now (the same form as in `cells`)
var _up: Dictionary = {}         # Vector2i -> true: every square with something built or half built on it. refresh() looks at these and at what is near a player, never at the whole map.
var corner_h: Dictionary = {}    # Vector2i junction -> height
var roads: Dictionary = {}       # Vector2i junction -> Array of junctions it connects to (those you may drive to from it: see arms())
var foot_guard := true           # false: no_foot() says no everywhere (only for tools/foot_ways.gd to show its check can fail)
var districts: RefCounted        # which district each square is in, and the look its ways wear there (core/districts.gd; the map's "districts", mods/*/districts/)
var ways: RefCounted             # the map's "ways": roads that lie anywhere (core/ways.gd). Their junctions are keys in `roads` too; corner_pos() says where each is.
var stats := {"loads": 0, "unloads": 0, "wakes": 0, "sleeps": 0, "stashed": 0, "restored": 0}
var lamps_lit := false
var keep_off_ways := true        # J6 (on_way_strip); tools/tighten.gd's --tighten-make=lamps turns it off
var _tick := 0.0
var _to_wake: Array = []         # cells waiting to be brought to life, nearest first (refresh() makes the lists)
var _to_build: Array = []        # cells waiting to be built, nearest first
var _hurry := false              # block work has HURRY_BUDGET_USEC each step (refresh() decides)
var _missing := 0                # how many cells at the head of _to_build are close to a player and not there at all: they are built before anything else
## For script mods and tools: places (Vector3) that are kept built, and on the host alive,
## as if a player stood there. Empty it again when you are done; each place costs what a
## player standing there costs.
var extra_anchors: Array = []
var keep_look := false           # tools/country.gd: refresh() keeps the squares it looked at in last_look, to check none it needed was missed
var last_look: Dictionary = {}   # Vector2i -> true (only with keep_look)
var _worked_frame := -1
var _rest_until := 0             # no block work before this frame
var stream := STREAM.duplicate() # STREAM with the map's "stream" over it (setup)
var fault_street_whole := false  # tools/ahead.gd --ahead-fault=street: a square's ways built in one piece, as before item 39 (A7 street must fail)
var ahead_old := false           # tools/ahead.gd --ahead=old, or --stream=old with any tool: the lead, the reach and the budget by the second turned off (the loader as before item 8)
var fault_far_first := false     # tools/ahead.gd --ahead-fault=far: a made fault, the reach ignored (the disc is the view) and the far squares built first (A4 must fail)
var _heights_jobs: Dictionary = {}   # Vector2i square -> {"task": WorkerThreadPool id, "job": its copies and, once done, its "out"}: a square's heights being worked out on another thread (item 23; _heights_start)
var bake := true                # the kept city (core/baked.gd; on by default since step 2): a square's street kept in a file under user://baked/ and read from it the next time, if its stamp is still the one this machine works out (F7); --bake=off reads and writes nothing
var bake_stats := {"read": 0, "kept": 0, "stale": 0, "refused": {}, "read_ms": 0.0, "read_most": 0.0, "read_most_at": ""}
var heights_on_main := false     # --heights=main (with any tool): a square's heights worked out on the main thread in two pieces, as before item 23, to compare
var fault_heights := false       # --heights-fault: a made fault, a heights job is handed its squares without the ways (tools/heights.gd must FAIL)
var _est: Dictionary = {}        # what a piece of block work takes: "piece|block|ways" (and "piece" alone) -> [mean, recent slowest] in ms (_fits, A7)
var fault_starve := false       # tools/ahead.gd --ahead-fault=starve: a made fault, a square begun is not finished first (A4's drops must come back)
var fault_ceiling := false       # tools/ahead.gd --ahead-fault=ceiling: a made fault, a piece is judged by its average alone, and a waking piece not at all (A7 must fail)
var forced_budget_usec := 0      # tools/ahead.gd A8: when above 0, block work has this long a step, hurry or not
var supply := 0.0                # item 42: squares built a second by _work while squares were waiting, measured as it runs (0 = not yet: STREAM.feed)
var supply_secs := 0.0           # ...seconds of such work measured so far
var feed_now := 0.0              # ...and the feed it gives, as it stands (feed())
var fault_supply := false        # tools/ahead.gd --ahead-fault=supply: the feed held at STREAM.feed, as before item 42 (a made fault)
var _supply_clock := -1.0
var _supply_busy := false
var _work_loads := 0
var reach_cap := 0.0             # the self-correcting cap on every anchor's reach (0 = not set yet: the view)
var _movers: Dictionary = {}     # an anchor's key -> {"at", "vel", "t"}: where it was, its smoothed speed (see _anchor_list)
var _waiting_since: Dictionary = {}   # a square inside half its anchor's reach, still waiting -> when it began to wait
var _behind := false             # a square inside STREAM.behind of a reach is waiting (refresh decides): HURRY_BUDGET_USEC
var _stream_clock := -1.0
const FREE_PILE := 8              # more blocks than this waiting to be freed: one goes each step, whatever else is waiting
var _to_free: Array = []          # blocks taken down, hidden, waiting to be freed a few at a time: [root, cell] (see _put_by)
var frame_log: Array = []         # the pieces of block work done in the newest frame that did any, "name ms" (tools/arrive.gd prints them for a slow frame)
var frame_logged := -1            # ...and that frame
var _routes_frame := -1           # the frame a block's routes were last placed in, and how many were placed in it
var _routes_in_frame := 0
var _baking: Array = []          # blocks whose routes are being worked out on another thread: [mesh, cell, its waking, root id] (see _collect_routes)
var _lamp_mat: ShaderMaterial
var _flat: Dictionary = {}       # model file -> the model flattened for drawing in batches (null if missing)
var _see_through: Dictionary = {}  # colour -> the see-through material for it (a shelter's glass)
var _solid_shapes: Dictionary = {} # street thing id -> its collision boxes, made once
var _wire_mats: Dictionary = {}    # colour -> the material telegraph wires of that colour are drawn with
var broken_things: Dictionary = {} # "cx,cz,n" -> true: street things broken this game (the host's word, shared; see break_thing)
var _splinter_mats: Dictionary = {}  # colour -> the material a broken thing's splinters are drawn with
var _ground_shader: Shader
var _ground_indices := PackedInt32Array()
var _segments: Array = []
var _ranks: Dictionary = {}      # a stretch of road (see _road_key) -> {"rank", "speed"}, for the map's main roads
var signal_posts: Array = []     # every traffic light post: [junction, the junction its road comes from, where it stands (y 0), the way its traffic is going]
var signals: Dictionary = {}     # a junction with traffic lights -> true if east-west goes first there (so not every light in town changes as one)
var signal_ways: Dictionary = {} # a junction with lights where a way crosses the squares' streets (two way arms, four street arms) -> true: it has three phases, the way's arms, then north-south, then east-west
var signal_step := 0             # where the lights are in their round, 0 to SIGNAL_ROUND - 1, in threes (green, amber, all red): a junction of two phases goes round it three times (0 green one way, 3 the other), one of three twice (0 the way's arms, 3 north-south, 6 east-west). The host counts; everyone is told.
var signal_third := true         # a six-arm corner's way arms have a phase of their own (the --ways check turns it off once, to show that it fails)
var _signal_time := 0.0
var _signal_mats: Array = []     # the lamps' materials, [red, amber, green] for each set: 0 the way that goes first, 1 the other way (two phases); 2 the way's arms, 3 north-south, 4 east-west (a six-arm corner)
const SIGNAL_ROUND := 18         # steps in the lights' whole round: three each for green, amber and all red, for six (two phases) and nine (three) at once
var _signal_root: Node3D
var _lines: Dictionary = {}      # a lane into a junction (Vector4i: from x, y, into x, y) -> [what is painted across it, has it the right of way]
var _noise: FastNoiseLite
var far: Dictionary = {}         # Vector2i -> the cell's stand-in, seen through the haze (see far_view.gd)
var _built_mask: Image           # one dot for each square of the extent: white where the real ground is built (see FAR_COUNTRY_SHADER)
var _built_tex: ImageTexture
var _mask_stale := false
var far_ways: Dictionary = {}    # the map's ways seen from far off, one mesh (FarView.build_ways); {} for none
var far_groups: Dictionary = {}  # a group of cells (FarView.group_of) -> [the node of its cells' own stand-ins, the node of the group drawn whole, its cells]


func setup(m: Node, map_def: Dictionary) -> void:
	main = m
	map = map_def
	broken_things = (Net.shared.get("broken_things", {}) as Dictionary).duplicate()
	cell_size = float(map.get("cell_size", 100.0))
	water_level = float(map.get("water_level", 0.0))
	seabed = float(map.get("seabed", water_level - 6.0))
	ahead_old = "--stream=old" in OS.get_cmdline_user_args()     # (with any tool: the loader as before item 8, to compare)
	heights_on_main = "--heights=main" in OS.get_cmdline_user_args()
	bake = not "--bake=off" in OS.get_cmdline_user_args()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bake-dir="):
			Baked.tag = a.get_slice("=", 1)
		elif a == "--bake-fault=k3":
			Baked.fault_k3 = true
	Batch.keep_places = bake
	fault_heights = "--heights-fault" in OS.get_cmdline_user_args()
	var own_stream: Dictionary = map.get("stream", {})
	for key in own_stream:
		if stream.has(key):
			stream[key] = float(own_stream[key])
	waters = map.get("waters", [])
	for w in waters:
		for c in w.get("cells", []):
			_water_of[Vector2i(int(c[0]), int(c[1]))] = float(w.get("level", water_level))
	_noise = FastNoiseLite.new()
	_noise.noise_type = FastNoiseLite.TYPE_SIMPLEX
	_noise.seed = int(map.get("seed", 7))
	_noise.frequency = 1.0 / float(map.get("rough_size", 55.0))
	_noise.fractal_octaves = 2
	var heights: Dictionary = map.get("heights", {})
	var first: Array = heights.get("origin", [0, 0])
	var rows: Array = heights.get("rows", [])
	for j in rows.size():
		for i in rows[j].size():
			corner_h[Vector2i(int(first[0]) + i, int(first[1]) + j)] = float(rows[j][i])
	var blocks: Dictionary = BlockScene.merge(Mods.data("blocks"))      # data files, and blocks made as scenes in the editor
	BuildingDetail.set_facades(Mods.data("facades"))
	var listed: Dictionary = {}          # Vector2i -> what the map says about that cell
	var grid: Dictionary = map.get("grid", {})
	var legend: Dictionary = map.get("legend", {})
	var g0: Array = grid.get("origin", [0, 0])
	var g_rows: Array = grid.get("rows", [])
	var g_turns: Array = grid.get("turns", [])
	for j in g_rows.size():
		var row := str(g_rows[j])
		for i in row.length():
			if not legend.has(row[i]):
				if row[i] != " " and row[i] != ".":
					push_warning("City: the map's grid uses '%s', which is not in its legend." % row[i])
				continue
			var entry := {"block": str(legend[row[i]])}
			if j < g_turns.size() and i < str(g_turns[j]).length():
				entry["turn"] = int(str(g_turns[j])[i])
			listed[Vector2i(int(g0[0]) + i, int(g0[1]) + j)] = entry
	for c in map.get("cells", []):
		var at: Array = c.get("at", [0, 0])
		listed[Vector2i(int(at[0]), int(at[1]))] = c
	for k: Vector2i in listed:
		var c: Dictionary = listed[k]
		var id := str(c.get("block", ""))
		if not blocks.has(id):
			push_warning("City: block '%s' is not installed." % id)
			continue
		var block: Dictionary = MapBuilder.turned(blocks[id], int(c.get("turn", 0)))
		var pad := (corner_height(k) + corner_height(k + Vector2i(1, 0)) + corner_height(k + Vector2i(0, 1)) + corner_height(k + Vector2i(1, 1))) * 0.25
		cells[k] = {
			"block_id": id, "block": block, "turn": int(c.get("turn", 0)), "root": null, "live": false, "stash": [], "visited": false,
			"pad": float(c.get("height", block.get("height", pad))), "level": bool(block.get("level", false)),
			"rough": float(block.get("rough", 0.0)),
		}
	lo = Vector2i(1 << 20, 1 << 20)
	hi = Vector2i(-(1 << 20), -(1 << 20))
	for k: Vector2i in cells:
		lo = lo.min(k)
		hi = hi.max(k)
	# Open country: "extent": [west, north, east, south] in squares, both ends counted, and
	# "country": a block's id, or a block written out there. Streets and pavements are the
	# listed blocks'; open country never asks for one.
	var ext = map.get("extent")
	if ext is Array and ext.size() == 4:
		_ext_lo = Vector2i(int(ext[0]), int(ext[1]))
		_ext_hi = Vector2i(int(ext[2]), int(ext[3]))
		var given = map.get("country", {})
		if given is String and not blocks.has(given):
			push_warning("City: the map's country block '%s' is not installed." % given)
		var def: Dictionary = blocks.get(given, {}) if given is String else (given if given is Dictionary else {})
		country = def.duplicate()
		country["roads"] = false
		country["pavement_ring"] = false
		country.erase("compound")
		country_id = str(given) if given is String else "open country"
		has_country = _ext_hi.x >= _ext_lo.x and _ext_hi.y >= _ext_lo.y
		if has_country:
			lo = lo.min(_ext_lo)
			hi = hi.max(_ext_hi)
	if cells.is_empty() and not has_country:
		lo = Vector2i.ZERO
		hi = Vector2i.ZERO
	_fence_compounds()
	_build_roads()
	_build_sea()
	_build_far_country()
	NavigationServer3D.map_set_cell_size(get_world_3d().navigation_map, 0.5)
	far_ways = {}
	if map.get("far_view", true):
		var holder := Node3D.new()
		holder.name = "FarView"
		add_child(holder)
		var began := Time.get_ticks_msec()
		far_groups.clear()
		far = FarView.build(self, holder, far_groups)
		stats["far_view_ms"] = Time.get_ticks_msec() - began
		far_ways = FarView.build_ways(self, holder) if map.get("far_ways", true) else {}
		if not far_ways.is_empty():
			stats["far_ways_ms"] = far_ways["ms"]
			stats["far_ways_triangles"] = far_ways["triangles"]
	if not (map.get("street_things", true) is bool and not map.get("street_things", true)):
		for id: String in Mods.data("street"):       # ready before the first block needs them
			street_mesh(id)
	_stand_signals()
	if not Net.shared_changed.is_connected(_on_shared):
		Net.shared_changed.connect(_on_shared)
	_on_shared("signals", Net.shared.get("signals", 0))
	refresh(true)


func _on_shared(key: String, value) -> void:
	if key == "signals":
		signal_step = posmod(int(value), SIGNAL_ROUND)
		_show_signals()
	elif key == "broken_things" and value is Dictionary:
		for k: String in value:
			if not broken_things.has(k):
				broken_things[k] = true
				_take_out(k)


func _physics_process(delta: float) -> void:
	var began := Time.get_ticks_usec()
	# The traffic lights' clock is the host's. Everyone is told each change.
	if not signals.is_empty() and main.in_game and multiplayer.is_server():
		_signal_time += delta
		if _signal_time >= float(signal_times()[signal_step % 3]):
			_signal_time = 0.0
			Net.share("signals", (signal_step + 1) % SIGNAL_ROUND)
	_tick -= delta
	if _tick <= 0.0:
		_tick = 0.25
		refresh(false, false)
	_track_movers(delta)
	_work()
	if _mask_stale:
		_mask_stale = false
		_built_tex.update(_built_mask)
	if not far_ways.is_empty() and far_ways["stale"]:
		far_ways["stale"] = false
		far_ways["tex"].update(far_ways["mask"])
	stats["slowest_refresh_ms"] = maxf(float(stats.get("slowest_refresh_ms", 0.0)), (Time.get_ticks_usec() - began) / 1000.0)


# --- the shape of the land ---

## How high the water stands over a point: the sea's level, or the level of the map's own
## water there (see "waters"). The ground may well be above it; that is dry land.
func water_at(x: float, z: float) -> float:
	if _water_of.is_empty():
		return water_level
	return _water_of.get(Vector2i(roundi(x / cell_size), roundi(z / cell_size)), water_level)


## The same for a whole cell.
func water_of(k: Vector2i) -> float:
	return _water_of.get(k, water_level)


func corner_height(n: Vector2i) -> float:
	return corner_h.get(n, seabed)


# --- the land of open country by rule (DEVLOG.md, "Windows 28"; the arithmetic is core/land.gd) ---
#   "country": { ..., "seed": 5,
#     "patches": { "wood": { "seed": 1, "every": 600, "chance": 0.5, "across": [220, 420], "lobes": 3, "edge": 30 } },
#     "scatter": [ { "kind": "land", "name": "field", "seed": 3, "plot": 2, "join": 0.3, "share": 0.8,
#                    "where": { "height": [5, 7, 40, 45] }, "colors": ["#6b7a45", ...] },
#                  { "kind": "hedge", "seed": 4, "thing": "base:hedge", "every": 5.0, "share": 0.7, "lands": ["field"],
#                    "gate": { "thing": "base:field_gate", "chance": 0.5 }, "holes": 0.06, "where": { "ways": [2, 2] } },
#                  { "kind": "tree", ..., "lands": ["field"], "where": { "patch": "wood", "ways": [6, 15] } } ] }
# A band is [a, b] or [a, b, c, d] (Land.band); "where" names bands of "height", "patch",
# "ways" (metres from a way's edge), "water" (metres above the water lying in the square) and
# "steep" (how far the ground falls in a metre); its share at a place is the least of them.

## Has the map's open country land by rule (a "seed" and "patches")?
func has_lands() -> bool:
	return country.has("patches")


## The value of one of the country's "patches" at a place in the world, 0 outside to 1 well inside.
func patch_at(patch_name: String, x: float, z: float) -> float:
	var p = (country.get("patches", {}) as Dictionary).get(patch_name)
	if not p is Dictionary:
		return 0.0
	return Land.patch(p, int(country.get("seed", 0)) * 1000 + int(p.get("seed", 0)), x, z)


## A square's height for its land: the mean of its four corners in the map's heights (no
## rolling), the sum rounded to the millimetre.
func land_height(k: Vector2i) -> float:
	return Land.mean4(corner_height(k), corner_height(k + Vector2i(1, 0)), corner_height(k + Vector2i(0, 1)), corner_height(k + Vector2i(1, 1)))


## What square k's land is, from the map alone (built or not, anywhere):
## {"name": the land entry's name, or "rough" (no entry took it) or "water", "plot": ["plot"
## or "joined", u, v] (empty for rough and water), "color": its colour ("" for rough and
## water: the block's own ground_color)}. Every square of a plot has the same answer.
func land_at(k: Vector2i) -> Dictionary:
	var got = _lands.get(k)
	if got != null:
		return got
	var out := {"name": "rough", "plot": [], "color": ""}
	if has_lands():
		var h := land_height(k)
		if h < water_of(k) + 0.3:
			out = {"name": "water", "plot": [], "color": ""}
		else:
			var seed_all := int(country.get("seed", 0))
			for e in country.get("scatter", []):
				if str(e.get("kind", "")) != "land" or _land_share(e, k, h) < 0.5:
					continue
				var n := int(e.get("plot", 1))
				var c := (seed_all * 1000 + int(e.get("seed", 0))) * 16
				var gu := Land.down(k.x, 2 * n)
				var gv := Land.down(k.y, 2 * n)
				var plot: Array
				var keep: float
				var col: float
				if Land.unit(gu, gv, c + 1) < float(e.get("join", 0.0)):
					plot = ["joined", gu, gv]
					keep = Land.unit(gu, gv, c + 2)
					col = Land.unit(gu, gv, c + 3)
				else:
					var pu := Land.down(k.x, n)
					var pv := Land.down(k.y, n)
					plot = ["plot", pu, pv]
					keep = Land.unit(pu, pv, c + 4)
					col = Land.unit(pu, pv, c + 5)
				if keep < float(e.get("share", 1.0)):
					var colours: Array = e.get("colors", ["#5f6e48"])
					out = {"name": str(e.get("name", "")), "plot": plot, "color": str(colours[mini(floori(col * colours.size()), colours.size() - 1)])}
					break
	_lands[k] = out
	return out


## A land entry's share at the middle of square k: the least of its "height" (the square's
## land_height, h) and "patch" bands. Height first: it is cheap, and a patch is not.
func _land_share(e: Dictionary, k: Vector2i, h: float) -> float:
	var where: Dictionary = e.get("where", {})
	var share := 1.0
	if where.has("height"):
		share = Land.band(h, where["height"])
	if share >= 0.5 and where.has("patch"):
		share = minf(share, patch_at(str(where["patch"]), k.x * cell_size, k.y * cell_size))
	return share


## The colour square k's ground takes from its land, or `otherwise` when it has none of its own.
func land_color(k: Vector2i, otherwise: Color) -> Color:
	var c := str(land_at(k)["color"])
	return otherwise if c == "" else _rgb(c)


## A scatter entry's share at a place (x, z from square k's middle): the least of its "where"
## bands there (1 when it has none).
func where_share(s: Dictionary, k: Vector2i, x: float, z: float) -> float:
	var where: Dictionary = s.get("where", {})
	if where.is_empty():
		return 1.0
	var o := origin(k)
	var share := 1.0
	var y := height(o.x + x, o.z + z)
	for band_name in where:
		var b = where[band_name]
		match band_name:
			"height":
				share = minf(share, Land.band(y, b))
			"patch":
				share = minf(share, patch_at(str(b), o.x + x, o.z + z))
			"ways":
				share = minf(share, Land.band(way_edge_distance(k, x, z), b))
			"water":
				share = minf(share, Land.band(y - water_of(k), b))
			"steep":
				var fall := Vector2(height(o.x + x + 1.0, o.z + z) - height(o.x + x - 1.0, o.z + z), height(o.x + x, o.z + z + 1.0) - height(o.x + x, o.z + z - 1.0)).length() * 0.5
				share = minf(share, Land.band(fall, b))
			_:
				push_warning("City: a scatter's where has '%s', which is not known." % band_name)
		if share <= 0.0:
			break
	return share


## Metres from a place (from square k's middle) to the edge of the nearest way in this
## square or the eight round it (its middle line, less half its width; decks too). 1e9 when
## there is none that near.
func way_edge_distance(k: Vector2i, x: float, z: float) -> float:
	var p := Vector2(x, z)
	var best := 1.0e9
	for band: Array in _way_bands(k):
		best = minf(best, p.distance_to(Geometry2D.get_closest_point_to_segment(p, band[0], band[1])) - (float(band[2]) - WAY_ROOM))
	return best


## Does a scatter entry plant in square k at all? Not when it names "lands" and k's land is none of them.
func _in_lands(s: Dictionary, k: Vector2i) -> bool:
	return not s.has("lands") or (s["lands"] as Array).has(land_at(k)["name"])


## Is square k open country (no block listed there, inside the extent)?
func is_open_country(k: Vector2i) -> bool:
	return has_country and not cells.has(k) and k.x >= _ext_lo.x and k.x <= _ext_hi.x and k.y >= _ext_lo.y and k.y <= _ext_hi.y

## How high the ground is at a point. Works anywhere, loaded or not.
func height(x: float, z: float) -> float:
	var k := Vector2i(roundi(x / cell_size), roundi(z / cell_size))
	return _cell_height(k, x - k.x * cell_size, z - k.y * cell_size)


## The same point, lifted onto the ground: y becomes "this far above the ground here".
func ground(v: Vector3) -> Vector3:
	return Vector3(v.x, v.y + height(v.x, v.z), v.z)


## How high the ground you actually stand on is: the built surface, which is flat between
## the corners of its 2 m squares, where height() is the smooth shape it was made from.
## Things are stood on this, so nothing starts a hand's breadth inside a bank.
func surface(x: float, z: float) -> float:
	var k := Vector2i(roundi(x / cell_size), roundi(z / cell_size))
	var here = cell_at(k)
	if here == null:
		return height(x, z)
	var grid := _height_grid(k, 3)
	var n: int = grid[0]
	var h: PackedFloat32Array = grid[1]
	var u := (x - k.x * cell_size + cell_size * 0.5) / STEP + 3.0
	var v := (z - k.y * cell_size + cell_size * 0.5) / STEP + 3.0
	var i := clampi(int(u), 0, n - 2)
	var j := clampi(int(v), 0, n - 2)
	var fu := u - i
	var fv := v - j
	var a := h[j * n + i]
	var c := h[(j + 1) * n + i + 1]
	var base: float = here["pad"]
	if fu >= fv:
		var b := h[j * n + i + 1]
		return base + a + (b - a) * fu + (c - b) * fv
	var d := h[(j + 1) * n + i]
	return base + a + (d - a) * fv + (c - d) * fu


## Which way is up from the ground at a point (for standing things on a slope).
func normal(x: float, z: float) -> Vector3:
	return Vector3(height(x - 1.0, z) - height(x + 1.0, z), 2.0, height(x, z - 1.0) - height(x, z + 1.0)).normalized()


func _cell_height(k: Vector2i, u: float, v: float) -> float:
	var h := _block_height(k, u, v)
	if ways != null and ways.near.has(k):
		return ways.shaped(k, k.x * cell_size + u, k.y * cell_size + v, h)     # a way on the land has the last word
	return h


## How high the ground would be at a point if no way ran near it (a way on the land takes
## its heights from this).
func base_height(x: float, z: float) -> float:
	var k := Vector2i(roundi(x / cell_size), roundi(z / cell_size))
	return _block_height(k, x - k.x * cell_size, z - k.y * cell_size)


func _block_height(k: Vector2i, u: float, v: float) -> float:
	var land := _land(k, u, v)
	var cell = cells.get(k)
	if cell == null and has_country:
		cell = cell_at(k)
	if cell != null and not cell["level"] and not cell.has("pads") and maxf(absf(u), absf(v)) < PAD_EDGE_END:
		_make_pads(k)
	return _block_of(cell_size, u, v, cell, land)


# --- the shape of the land as arithmetic alone (item 23) ---
# _ramp_of, _land_of and _block_of (and Ways.shape_from) are static: they cannot read a member
# of the city or make anything on the way, only what they are handed. The main thread hands
# them the city's own caches, made first if missing (_land, _block_height); a heights job on
# another thread hands them its own copies (_heights_snap, _heights_job).

## A block's levelling of `land` at (u, v) from its middle. `cell` may be null (past the map),
## and must have its "pads" made if it is not "level" and (u, v) is inside PAD_EDGE_END.
static func _block_of(cs: float, u: float, v: float, cell, land: float) -> float:
	if cell == null:
		return land
	var d := maxf(absf(u), absf(v))
	if cell["level"]:
		return lerpf(cell["pad"], land, smoothstep(PAD, BANK, d))
	if d >= PAD_EDGE_END:
		return land
	var pads: Array = cell["pads"]
	if pads.is_empty():
		return land
	var half := cs * 0.5
	var across := int(cs / PAD_BUCKET)
	var list: PackedInt32Array = cell["pad_grid"][clampi(int((v + half) / PAD_BUCKET), 0, across - 1) * across + clampi(int((u + half) / PAD_BUCKET), 0, across - 1)]
	if list.is_empty():
		return land
	# Each patch nearby pulls the ground to its own level: wholly, right by its building,
	# and less and less out to PAD_BLEND. Between two patches the nearer one wins.
	var pull := 0.0
	var level := 0.0
	var most := 0.0
	for i in list:
		var p: PackedFloat32Array = pads[i]         # centre x, centre z, half x, half z, height, margin, strength
		var dx := maxf(absf(u - p[0]) - p[2], 0.0)
		var dz := maxf(absf(v - p[1]) - p[3], 0.0)
		var away := maxf(sqrt(dx * dx + dz * dz) - p[5], 0.0)
		if away >= PAD_BLEND:
			continue
		var f := 1.0 - smoothstep(0.0, PAD_BLEND, away)
		var w := p[6] * f / maxf(away, 0.001)
		pull += w
		level += w * p[4]
		most = maxf(most, f)
	if pull == 0.0:
		return land
	return lerpf(land, level / pull, most * (1.0 - smoothstep(PAD_EDGE, PAD_EDGE_END, d)))


## The land before any building has levelled it: junctions, the streets between them, and
## a block's own rolling ground.
func _land(k: Vector2i, u: float, v: float) -> float:
	var cell = cells.get(k)
	if cell == null and has_country:
		cell = cell_at(k)
	if cell != null and cell["rough"] > 0.0 and not cell.has("rough_at"):
		_make_rough(k)
	return _land_of(cell_size, k, u, v, corner_height(k), corner_height(k + Vector2i(1, 0)), corner_height(k + Vector2i(0, 1)), corner_height(k + Vector2i(1, 1)), cell, water_of(k), _noise)


## _land from what it is handed: the square's four corner heights (north-west, north-east,
## south-west, south-east), its entry (null, or with "rough_at" made where "rough" > 0), the
## water lying in it and the noise the ground rolls by.
static func _land_of(cs: float, k: Vector2i, u: float, v: float, nw: float, ne: float, sw: float, se: float, cell, water: float, noise: FastNoiseLite) -> float:
	var ru := _ramp_of(cs, u)
	var rv := _ramp_of(cs, v)
	var north := lerpf(nw, ne, ru)
	var south := lerpf(sw, se, ru)
	var land := lerpf(north, south, rv)
	if cell == null or cell["rough"] <= 0.0:
		return land
	# How strongly the ground rolls here: full in the middle of the block, and at each edge
	# and corner whatever both sides agree on (nothing, where there is a street).
	var half := cs * 0.5
	var a := clampf((half - absf(u) - ROUGH_FLAT) / (half - ROUGH_FLAT), 0.0, 1.0)
	var b := clampf((half - absf(v) - ROUGH_FLAT) / (half - ROUGH_FLAT), 0.0, 1.0)
	a = a * a * (3.0 - 2.0 * a)
	b = b * b * (3.0 - 2.0 * b)
	var r: PackedFloat32Array = cell["rough_at"]
	var su := 0 if u < 0.0 else 2
	var sv := 0 if v < 0.0 else 6
	var amp := lerpf(lerpf(r[sv + su], r[sv + 1], a), lerpf(r[3 + su], r[4], a), b)
	amp = minf(amp, maxf(land - water - 1.0, 0.0) * 0.8)      # never dig a pond
	return land + amp * noise.get_noise_2d(k.x * cs + u, k.y * cs + v)


## 0 across the junction at one end of a cell, 1 across the junction at the other. A street
## eases into its slope, holds it steady, and eases out, so a steep street is no steeper
## than it has to be.
func _ramp(s: float) -> float:
	return _ramp_of(cell_size, s)


static func _ramp_of(cs: float, s: float) -> float:
	var t := clampf((s + cs * 0.5 - ROAD_HALF) / (cs - ROAD_HALF * 2.0), 0.0, 1.0)
	var q := RAMP_EASE
	if t < q:
		return t * t / (2.0 * q * (1.0 - q))
	if t > 1.0 - q:
		return 1.0 - (1.0 - t) * (1.0 - t) / (2.0 * q * (1.0 - q))
	return (t - q * 0.5) / (1.0 - q)


## How strongly the ground rolls at a cell's nine key points (corners, sides, middle),
## north-west first. A side or corner takes the least of the cells that share it, and
## nothing at all where a road runs, so neighbours always meet exactly.
func _make_rough(k: Vector2i) -> void:
	var out := PackedFloat32Array()
	out.resize(9)
	var own: float = cell_at(k)["rough"]
	for j in 3:
		for i in 3:
			var least := own
			if i != 1 and j != 1:
				var junction := k + Vector2i(i / 2, j / 2)
				if roads.has(junction):
					least = 0.0
				for off in [Vector2i(-1, -1), Vector2i(0, -1), Vector2i(-1, 0), Vector2i(0, 0)]:
					least = minf(least, _rough_of(junction + off))
			elif i != 1:
				least = 0.0 if _side_has_road(k, i / 2) else minf(own, _rough_of(k + Vector2i(i - 1, 0)))
			elif j != 1:
				least = 0.0 if _side_has_road(k, 2 + j / 2) else minf(own, _rough_of(k + Vector2i(0, j - 1)))
			out[j * 3 + i] = least
	var cell: Dictionary = cell_at(k)
	cell["rough_at"] = out


func _rough_of(k: Vector2i) -> float:
	var cell = cell_at(k)
	return float(cell["rough"]) if cell != null else 0.0


## Does this building get a level patch of ground under it?
func _wants_pad(b: Dictionary) -> bool:
	var pad = b.get("pad", true)
	if pad is bool and not pad:
		return false
	var size: Array = b.get("size", [10, 4, 10])
	if float(b.get("pos", [0, 0, 0])[1]) > 0.5:
		return false                          # it stands on something else
	return b.get("enterable", false) or pad is String or minf(size[0], size[2]) >= 3.0


## Work out the level patches under a block's buildings, and which part of the block each reaches.
func _make_pads(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	var pads: Array = []
	var named: Dictionary = {}                # "pad" name -> indices of the buildings sharing it
	var walk_in: Array = []
	cell["pads"] = pads
	for b in cell["block"].get("buildings", []):
		if not _wants_pad(b):
			continue
		var pos: Array = b.get("pos", [0, 0, 0])
		var size: Array = b.get("size", [10, 4, 10])
		var at := Vector2(pos[0], pos[2])
		var enter: bool = b.get("enterable", false) or b.get("walk_in", false)      # (walk_in: a model in a block scene that people walk into)
		if enter:
			# A building you walk into sits at the height of the land at its doors.
			var doors := Vector2.ZERO
			var count := 0
			for w in MapBuilder._walls(Vector3(size[0], size[1], size[2])):
				for o in b.get("openings", []):
					if str(o.get("wall", "south")) == w["name"] and float(o.get("sill", 0.0)) <= 0.0:
						var door: Vector3 = w["at"] + w["along"] * float(o.get("center", 0))
						doors += at + Vector2(door.x, door.z)
						count += 1
			if count > 0:
				at = doors / count
			walk_in.append(pads.size())
		if b.get("pad") is String:
			if not named.has(b["pad"]):
				named[b["pad"]] = []
			named[b["pad"]].append(pads.size())
		pads.append(PackedFloat32Array([pos[0], pos[2], size[0] * 0.5, size[2] * 0.5, _land(k, at.x, at.y), PAD_HOLD if enter else PAD_MARGIN, 1000.0 if enter else 1.0]))
	# Rooms that all but touch share one level, or the ground of one would poke into the other.
	for n in walk_in.size():
		for m in n:
			var p: PackedFloat32Array = pads[walk_in[n]]
			var q: PackedFloat32Array = pads[walk_in[m]]
			if absf(p[0] - q[0]) < p[2] + q[2] + PAD_HOLD * 2.0 and absf(p[1] - q[1]) < p[3] + q[3] + PAD_HOLD * 2.0:
				var tag := "_rooms_%d" % walk_in[m]
				for key in named:
					if named[key].has(walk_in[m]):
						tag = str(key)
				if not named.has(tag):
					named[tag] = [walk_in[m]]
				if not named[tag].has(walk_in[n]):
					named[tag].append(walk_in[n])
	for key in named:
		var mean := 0.0
		for i in named[key]:
			mean += pads[i][4]
		for i in named[key]:
			pads[i][4] = mean / named[key].size()
	var across := int(cell_size / PAD_BUCKET)
	var grid: Array = []
	for n in across * across:
		grid.append(PackedInt32Array())
	var half := cell_size * 0.5
	for i in pads.size():
		var p: PackedFloat32Array = pads[i]
		var reach := p[5] + PAD_BLEND
		for j in range(clampi(int((p[1] - p[3] - reach + half) / PAD_BUCKET), 0, across - 1), clampi(int((p[1] + p[3] + reach + half) / PAD_BUCKET), 0, across - 1) + 1):
			for c in range(clampi(int((p[0] - p[2] - reach + half) / PAD_BUCKET), 0, across - 1), clampi(int((p[0] + p[2] + reach + half) / PAD_BUCKET), 0, across - 1) + 1):
				grid[j * across + c].append(i)
	cell["pad_grid"] = grid


# --- where things are ---

## The centre of a cell, at the height of its pad.
func origin(k: Vector2i) -> Vector3:
	var cell = cell_at(k)
	return Vector3(k.x * cell_size, cell["pad"] if cell else seabed, k.y * cell_size)


func cell_of(pos: Vector3) -> Vector2i:
	return Vector2i(roundi(pos.x / cell_size), roundi(pos.z / cell_size))


## Is this square part of the map: a listed block, or open country?
func in_map(k: Vector2i) -> bool:
	return cells.has(k) or (has_country and k.x >= _ext_lo.x and k.x <= _ext_hi.x and k.y >= _ext_lo.y and k.y <= _ext_hi.y)


## What the city knows about a square: its entry in `cells`, or for open country the
## entry made for it the first time this is asked (and dropped again when nothing is
## built or left there and no player is near: it is the same when made again). null
## past the edge of the map. For script mods and tools too: `cells` holds only the
## blocks the map lists.
func cell_at(k: Vector2i):
	var cell = cells.get(k)
	if cell != null or not has_country:
		return cell
	cell = _open.get(k)
	if cell != null:
		return cell
	if k.x < _ext_lo.x or k.x > _ext_hi.x or k.y < _ext_lo.y or k.y > _ext_hi.y:
		return null
	var pad := (corner_height(k) + corner_height(k + Vector2i(1, 0)) + corner_height(k + Vector2i(0, 1)) + corner_height(k + Vector2i(1, 1))) * 0.25
	cell = {
		"block_id": country_id, "block": country, "turn": 0, "root": null, "live": false, "stash": [], "visited": false,
		"pad": pad, "level": false, "rough": float(country.get("rough", 0.0)), "open": true,
	}
	_open[k] = cell
	stats["country_made"] = int(stats.get("country_made", 0)) + 1
	return cell


## The same, without making anything: null for open country nobody has asked about.
func _have(k: Vector2i):
	var cell = cells.get(k)
	return cell if cell != null or not has_country else _open.get(k)


## How many squares of open country have an entry just now.
func open_count() -> int:
	return _open.size()


## Is this block's ground and shell built here?
func is_loaded(k: Vector2i) -> bool:
	var cell = _have(k)
	return cell != null and cell["root"] != null


## Host: is this block alive (its things out, route-finding ready)?
func is_live(k: Vector2i) -> bool:
	var cell = _have(k)
	return cell != null and cell["live"]


func live_count() -> int:
	var n := 0
	for k in _up:
		if cell_at(k)["live"]:
			n += 1
	return n


## True if there is solid ground loaded all round a point (junctions sit where four cells meet).
func ground_ready(pos: Vector3) -> bool:
	for off in [Vector3(-2, 0, -2), Vector3(2, 0, -2), Vector3(-2, 0, 2), Vector3(2, 0, 2)]:
		if not is_loaded(cell_of(pos + off)):
			return false
	return true


## Is there ground to stand on at this place yet? A block that is being built has it once
## its "solid" piece is done, before it can be seen. True outside the map.
func solid_at(pos: Vector3) -> bool:
	var k := cell_of(pos)
	var cell = _have(k)
	if cell == null:
		return not in_map(k)         # (open country nobody has asked about yet has no ground; past the map there is the seabed)
	if cell["root"] != null:
		return true
	var b = cell.get("building")
	return b != null and int(b["stage"]) > BUILD_PIECES.find("solid")


## The buildings near a place that are solid all through, as rectangles in the world
## (x, z), each grown by `room`: every building in the blocks' data with no way in (not
## "enterable", not a scene's piece marked "walk_in") that stands on the ground (a canopy,
## more than 3 m up, leaves the ground under it free: the rule _taken() keeps). Read from
## the data, so a block that is not built yet has them too. The square the place is in and
## those `reach` squares round it.
func solid_rects(x: float, z: float, room: float = 0.0, reach: int = 1) -> Array:
	var out: Array = []
	var k0 := cell_of(Vector3(x, 0.0, z))
	for dx in range(-reach, reach + 1):
		for dz in range(-reach, reach + 1):
			var k := k0 + Vector2i(dx, dz)
			var cell = cells.get(k)          # (open country has no buildings)
			if cell == null:
				continue
			for b in cell["block"].get("buildings", []):
				if b.get("enterable", false) or b.get("walk_in", false):
					continue
				var p: Array = b.get("pos", [0, 0, 0])
				if float(p[1]) > 3.0:
					continue
				var size: Array = b.get("size", [10, 4, 10])
				out.append(Rect2(k.x * cell_size + float(p[0]) - float(size[0]) * 0.5, k.y * cell_size + float(p[2]) - float(size[2]) * 0.5, size[0], size[2]).grow(room))
	return out


## How far a player is put from a solid building's wall by free_spot(): the body is 0.35 m
## round, and a little more keeps them off the wall's face.
const STAND_ROOM := 0.8
## How far free_spot() looks before it gives up and leaves the place as it was.
const STAND_LOOK := 60.0

## The nearest place to (x, z) where a player can be put down: on the ground, outside every
## solid building (solid_rects), STAND_ROOM clear of its walls. The place itself when it is
## free. A body put down inside a solid building stands on the ground in there and walks
## out through its wall (Jolt pushes nothing out of a box it starts in, and the box's sides
## stop only what comes from outside), so the map's teleport asks this first
## (core/main.gd, request_teleport).
func free_spot(x: float, z: float) -> Vector2:
	var q := Vector2(x, z)
	var rects := solid_rects(x, z, STAND_ROOM, 1 + ceili(STAND_LOOK / cell_size))
	var inside := func(p: Vector2) -> bool:
		for r: Rect2 in rects:
			if r.has_point(p):
				return true
		return false
	if not inside.call(q):
		return q
	# First the nearest way out of each building the place is in, straight out through its
	# nearest walls; then rings round the place, a metre apart.
	var tries: Array = []
	for r: Rect2 in rects:
		if r.has_point(q):
			tries.append(Vector2(r.position.x - 0.05, q.y))
			tries.append(Vector2(r.end.x + 0.05, q.y))
			tries.append(Vector2(q.x, r.position.y - 0.05))
			tries.append(Vector2(q.x, r.end.y + 0.05))
	tries.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.distance_squared_to(q) < b.distance_squared_to(q))
	for t: Vector2 in tries:
		if t.distance_to(q) <= STAND_LOOK and not inside.call(t):
			return t
	for ring in range(1, int(STAND_LOOK) + 1):
		var n := maxi(8, ceili(TAU * ring))
		for i in n:
			var t := q + Vector2.from_angle(TAU * i / n) * ring
			if not inside.call(t):
				return t
	return q


func loaded_count() -> int:
	var n := 0
	for k in _up:
		if cell_at(k)["root"] != null:
			n += 1
	return n


## A road junction. Junctions sit on the corners of the cells.
## Most are, and their key is which corner. A junction of a "way" that lies somewhere else
## has a key the game made for it (core/ways.gd), and this is the only way to know where it is.
func corner_pos(n: Vector2i) -> Vector3:
	if n.y == Ways.ROW:
		return ways.pos(n)
	return Vector3((n.x - 0.5) * cell_size, corner_height(n), (n.y - 0.5) * cell_size)


## The two cells either side of the stretch of road between two neighbouring junctions.
## (None for a stretch of a way: it lies where it likes.)
func cells_beside(a: Vector2i, b: Vector2i) -> Array:
	if is_way(a, b):
		return []
	var low := Vector2i(mini(a.x, b.x), mini(a.y, b.y))
	return [low + Vector2i(-1, 0), low] if a.x == b.x else [low + Vector2i(0, -1), low]


## Is the road between two junctions a town street: pavement on both sides, and so
## painted with crossings and stop lines? (The paint itself is in GROUND_SHADER.)
func street_marked(a: Vector2i, b: Vector2i) -> bool:
	if is_way(a, b):
		return false
	for k in cells_beside(a, b):
		if not cells.has(k) or not cells[k]["block"].get("pavement_ring", true):      # (open country has no pavement)
			return false
	return true


## Is the road between two junctions a stretch of one of the map's "ways"?
func is_way(a: Vector2i, b: Vector2i) -> bool:
	return ways != null and not ways.edges.is_empty() and ways.edges.has(_road_key(a, b))


## The way that the road between two junctions is a stretch of: {name, kind, lanes,
## median, speed, rank, one_way, closed, width, ...}; null for a street of the squares.
func way_of(a: Vector2i, b: Vector2i):
	return ways.way_of(a, b) if ways != null else null


## How high the road between two junctions is at a place on it: a bridge's deck where the
## stretch is one (height() knows the land only, and the land is far below a deck), the
## ground everywhere else.
func road_height(a: Vector2i, b: Vector2i, x: float, z: float) -> float:
	if is_way(a, b):
		return ways.height_on(a, b, x, z)
	return height(x, z)


## The pieces of ways that lie in a square, for whatever draws roads: see strips() in core/ways.gd.
func way_strips(k: Vector2i) -> Array:
	return ways.strips(k) if ways != null else []


## Every junction joined to this one by a road, whichever way its traffic runs. (`roads`
## lists only those you may drive to: a one-way stretch is missing from its far end.)
func arms(j: Vector2i) -> Array:
	var out: Array = roads.get(j, [])
	if ways != null and ways.into.has(j):
		return out + ways.into[j]
	return out


func _road_key(a: Vector2i, b: Vector2i) -> Vector4i:
	return Vector4i(a.x, a.y, b.x, b.y) if a < b else Vector4i(b.x, b.y, a.x, a.y)


## How much the road between two junctions matters: 0 for an ordinary street, 1 or more
## for one of the map's "main_roads".
func road_rank(a: Vector2i, b: Vector2i) -> int:
	return int(_ranks.get(_road_key(a, b), {}).get("rank", 0))


## What is painted across the lane that runs from junction a into junction b:
##   "stop"      a stop line: every road here is as important as the next, so all stop and take turns;
##   "give_way"  a broken line: a more important road crosses here, and its traffic does not stop;
##   "light"     a stop line under a traffic light: stop or go as light_for() says;
##   ""          nothing: this road has the right of way, or there is nothing to give way to
##               (the road only bends or carries on), or it is open country with no lines.
func line_at(a: Vector2i, b: Vector2i) -> String:
	return _lane(a, b)[0]


## Is there a line of either kind across the lane that runs from junction a into junction b?
func stop_line(a: Vector2i, b: Vector2i) -> bool:
	return _lane(a, b)[0] != ""


## Does traffic running from a into b have the right of way there: it need not slow down
## to go straight on? True where the road only carries on or bends, and on the most
## important road at a junction of unequal roads.
func right_of_way(a: Vector2i, b: Vector2i) -> bool:
	return _lane(a, b)[1]


# Traffic asks about its lane every step, so each lane is worked out once.
func _lane(a: Vector2i, b: Vector2i) -> Array:
	var key := Vector4i(a.x, a.y, b.x, b.y)
	if not _lines.has(key):
		_lines[key] = [_line_at(a, b), _right_of_way(a, b)]
	return _lines[key]


## What the traffic light shows to traffic running from junction a into junction b:
## "green", "amber" or "red"; "" if there are no lights at b. `step` is for asking about
## another moment in the round (0 to SIGNAL_ROUND - 1) than now.
func light_for(a: Vector2i, b: Vector2i, step: int = -1) -> String:
	if not signals.has(b):
		return ""
	var phase := signal_phase(a, b)
	var phases := 3 if signal_ways.has(b) else 2
	var at := posmod((signal_step if step < 0 else step) - phase * 3, phases * 3)
	return "green" if at == 0 else ("amber" if at == 1 else "red")


## Which turn of the lights at b is the road from a's: 0 or 1 at a junction of two phases
## (0 the way that goes first there); at a six-arm corner 0 for the way's arms, 1 for the
## streets that run north-south, 2 for those that run east-west.
func signal_phase(a: Vector2i, b: Vector2i) -> int:
	var north_south := a.x == b.x
	if signal_ways.has(b):
		if is_way(a, b):
			if signal_third:
				return 0
			var d := corner_pos(b) - corner_pos(a)
			north_south = absf(d.z) >= absf(d.x)         # (without the third phase: the way's arm goes with the streets it is nearest in line with)
		return 1 if north_south else 2
	return 0 if north_south != signals[b] else 1


## Junctions where a way crosses the squares' streets: exactly two arms of a way (its
## two directions through) and four of streets. They get lights of three phases.
func six_arm_corners() -> Array:
	var out: Array = []
	for j: Vector2i in roads:
		if j.y == Ways.ROW:
			continue
		var on_way := 0
		var streets := 0
		for n: Vector2i in arms(j):
			if is_way(n, j):
				on_way += 1
			elif n.y != Ways.ROW and (n - j).length_squared() == 1:
				streets += 1
		if on_way == 2 and streets == 4 and arms(j).size() == 6:
			out.append(j)
	return out


# Does a spot (y ignored) lie on the road of any arm of junction j but `own`, out from j's
# middle, within its half width and a metre? (Only where a way comes in: the squares'
# streets meet square, and their posts stand clear of each other already.)
func _in_other_road(j: Vector2i, own: Vector2i, spot: Vector3) -> bool:
	if not arms(j).any(func(m): return is_way(j, m)):
		return false
	var mid := Vector2(corner_pos(j).x, corner_pos(j).z)
	var p := Vector2(spot.x, spot.z) - mid
	for m: Vector2i in arms(j):
		if m == own:
			continue
		var along := Vector2(corner_pos(m).x, corner_pos(m).z) - mid
		var reach := along.length()
		var dir := along / maxf(reach, 0.001)
		var t := clampf(p.dot(dir), 0.0, reach)
		var w = way_of(j, m)
		var half: float = float(w["width"]) * 0.5 if w != null else ROAD_HALF
		if p.distance_to(dir * t) < half + 1.0:
			return true
	return false


## How long each part of the lights' round lasts, in seconds: [green, amber, all red].
func signal_times() -> Array:
	var lights = map.get("traffic_lights")
	if not lights is Dictionary:
		return [12.0, 3.0, 1.5]
	return [maxf(1.0, float(lights.get("green", 12.0))), maxf(0.5, float(lights.get("amber", 3.0))), maxf(0.0, float(lights.get("gap", 1.5)))]


## How much the road from a matters where it comes into b, for who gives way there: its
## rank, doubled, and one less where it is a one-way way that ends at b. A slip road that
## ends on a corner of the town gives way to the road of its own rank it comes onto (and
## still outranks the streets), as a car leaving a motorway does; a slip that starts at b
## takes nobody's priority, since no traffic arrives along it.
func _rank_into(a: Vector2i, b: Vector2i) -> int:
	var r := road_rank(a, b) * 2
	var w = way_of(a, b)
	if w != null and w["one_way"] and w["keys"][-1] == b:
		r -= 1
	return r


func _line_at(a: Vector2i, b: Vector2i) -> String:
	if signals.has(b):
		return "light"
	var others: Array = arms(b)
	if others.size() <= 2:
		return ""
	var mine := _rank_into(a, b)
	var best := mine
	var least := mine
	for n in others:
		var r := _rank_into(n, b)
		best = maxi(best, r)
		least = mini(least, r)
	if best > least:
		return "give_way" if mine < best else ""
	return "stop" if street_marked(a, b) else ""


func _right_of_way(a: Vector2i, b: Vector2i) -> bool:
	var others: Array = arms(b)
	if others.size() <= 2:
		return true
	var mine := _rank_into(a, b)
	var beats := false
	for n in others:
		var r := _rank_into(n, b)
		if r > mine:
			return false
		if r < mine:
			beats = true
	return beats


## How fast traffic means to go along the road between two junctions, in metres a second:
## a main road's own "speed" if the map gives one; otherwise the slower of what the blocks
## either side say ("road_speed" in a block file), or the map's "road_speed", or 9.
func road_speed(a: Vector2i, b: Vector2i) -> float:
	var own := float(_ranks.get(_road_key(a, b), {}).get("speed", 0.0))
	if own > 0.0:
		return own
	var usual := float(map.get("road_speed", 9.0))
	var speed := INF
	for k in cells_beside(a, b):
		if cells.has(k):                 # (the listed blocks': open country says nothing about a road's speed)
			speed = minf(speed, float(cells[k]["block"].get("road_speed", usual)))
	return speed if speed < INF else usual


## Every stretch of road as [junction_a, junction_b], each listed once.
func road_segments() -> Array:
	if _segments.is_empty():
		for a in roads:
			for b in roads[a]:
				if a < b or not roads.get(b, []).has(a):      # (a one-way stretch is listed from its near end only)
					_segments.append([a, b])
	return _segments


## Where a junction is on the flat (x east, z south), without asking how high it is.
func corner_flat(n: Vector2i) -> Vector2:
	if n.y == Ways.ROW:
		return ways.flat(n)
	return Vector2((n.x - 0.5) * cell_size, (n.y - 0.5) * cell_size)


## The stretches of road whose middle is within a distance of any of some points.
func road_segments_near(points: Array, within: float) -> Array:
	var out: Array = []
	for seg in road_segments():
		var mid: Vector2 = corner_flat(seg[0]).lerp(corner_flat(seg[1]), 0.5)
		for p: Vector3 in points:
			if Vector2(mid.x - p.x, mid.y - p.z).length() <= within:
				out.append(seg)
				break
	return out


## Junctions and mid-road points within a distance of somewhere, on loaded ground.
func road_points_near(pos: Vector3, within: float) -> Array:
	var out: Array = []
	var here := Vector2(pos.x, pos.z)
	for a in roads:
		if corner_flat(a).distance_to(here) > within:      # (the flat first: nothing asks how high the whole map's junctions are)
			continue
		var at := corner_pos(a)
		if at.distance_to(pos) <= within and ground_ready(at):
			out.append(at)
	for seg in road_segments():
		var flat: Vector2 = corner_flat(seg[0]).lerp(corner_flat(seg[1]), 0.5)
		if flat.distance_to(here) > within:
			continue
		var mid: Vector3 = ground(Vector3(flat.x, 0.0, flat.y))
		if mid.distance_to(pos) <= within and ground_ready(mid):
			out.append(mid)
	return out


## The place on the roads nearest somewhere: {"ends": [junction, junction], "t": how far
## along from the first to the second (0 to 1), "point", "length": of that stretch, "off":
## how far from the road the place is}. Empty if the map has no roads.
func on_road(pos: Vector3) -> Dictionary:
	var best := {}
	var best_d := INF
	var p := Vector2(pos.x, pos.z)
	for seg in road_segments():
		var a := corner_flat(seg[0])
		var b := corner_flat(seg[1])
		var along := b - a
		var t := clampf((p - a).dot(along) / maxf(along.length_squared(), 0.001), 0.0, 1.0)
		var d := p.distance_to(a + along * t)
		if d < best_d:
			best_d = d
			best = {"ends": [seg[0], seg[1]], "t": t, "length": along.length(), "off": d}
	if not best.is_empty():
		best["point"] = corner_pos(best["ends"][0]).lerp(corner_pos(best["ends"][1]), float(best["t"]))
	return best


## The way by road from one place to another: the points of a line that starts on the
## road nearest `from`, runs from junction to junction and ends on the road nearest `to`.
## It is the quickest way at each road's speed, so it keeps to the main roads where that
## pays; with `shortest` it is the shortest instead. Empty if there is no way. The same on
## every machine. The map draws it to the waypoint (core/map_view.gd); a script's driver
## could follow it.
func route(from: Vector3, to: Vector3, shortest: bool = false) -> PackedVector3Array:
	var out := PackedVector3Array()
	var a := on_road(from)
	var b := on_road(to)
	if a.is_empty() or b.is_empty():
		return out
	var a_ends: Array = a["ends"]
	var b_ends: Array = b["ends"]
	var a_pace := 1.0 if shortest else 1.0 / maxf(1.0, road_speed(a_ends[0], a_ends[1]))
	var b_pace := 1.0 if shortest else 1.0 / maxf(1.0, road_speed(b_ends[0], b_ends[1]))
	# A one-way stretch is left by its far end only, and reached from its near end only.
	var a_on: bool = roads.get(a_ends[0], []).has(a_ends[1])
	var a_back: bool = roads.get(a_ends[1], []).has(a_ends[0])
	var b_on: bool = roads.get(b_ends[0], []).has(b_ends[1])
	var b_back: bool = roads.get(b_ends[1], []).has(b_ends[0])
	# The cost of reaching each end of the stretch the way finishes on, from that end to the finish.
	var last := {}
	if b_on:
		last[b_ends[0]] = float(b["t"]) * float(b["length"]) * b_pace
	if b_back:
		last[b_ends[1]] = (1.0 - float(b["t"])) * float(b["length"]) * b_pace
	var cost := {}
	var heap: Array = []             # [cost, junction], the least first
	if a_back:
		cost[a_ends[0]] = float(a["t"]) * float(a["length"]) * a_pace
		_heap_push(heap, [cost[a_ends[0]], a_ends[0]])
	if a_on:
		cost[a_ends[1]] = (1.0 - float(a["t"])) * float(a["length"]) * a_pace
		_heap_push(heap, [cost[a_ends[1]], a_ends[1]])
	var came := {}
	var done := {}
	var left := last.size()
	while not heap.is_empty() and left > 0:
		var j: Vector2i = _heap_pop(heap)[1]
		if done.has(j):
			continue
		done[j] = true
		if last.has(j):
			left -= 1                # (both ends of the finish are reached: nothing further off can be quicker)
		for n: Vector2i in roads.get(j, []):
			if done.has(n):
				continue
			var step := _road_length(j, n) * (1.0 if shortest else 1.0 / maxf(1.0, road_speed(j, n)))
			if not cost.has(n) or cost[j] + step < cost[n]:
				cost[n] = cost[j] + step
				came[n] = j
				_heap_push(heap, [cost[n], n])
	var end_at = null
	var total := INF
	for e in b_ends:
		if last.has(e) and cost.has(e) and cost[e] + last[e] < total:
			total = cost[e] + last[e]
			end_at = e
	# Both on one stretch: straight along it, if that is no worse than going round.
	if (a_ends == b_ends or (a_ends[0] == b_ends[1] and a_ends[1] == b_ends[0])):
		var forward: bool = float(b["t"]) >= float(a["t"]) if a_ends == b_ends else 1.0 - float(b["t"]) >= float(a["t"])
		var direct: float = a["point"].distance_to(b["point"]) * a_pace
		if direct <= total and (a_on if forward else a_back):
			out.append(a["point"])
			out.append(b["point"])
			return out
	if end_at == null:
		return out
	var back: Array = [end_at]
	while came.has(back[-1]):
		back.append(came[back[-1]])
	back.reverse()
	out.append(a["point"])
	for j: Vector2i in back:
		out.append(corner_pos(j))
	out.append(b["point"])
	return out


# How long the road between two junctions is. (A way's stretch on the flat: asking how
# high every junction a search passes is would make the land of half the map.)
func _road_length(a: Vector2i, b: Vector2i) -> float:
	if is_way(a, b):
		return ways.length(a, b)
	return corner_pos(a).distance_to(corner_pos(b))


func _heap_push(heap: Array, item: Array) -> void:
	heap.append(item)
	var i := heap.size() - 1
	while i > 0:
		var up := (i - 1) >> 1
		if heap[up][0] <= item[0]:
			break
		heap[i] = heap[up]
		i = up
	heap[i] = item


func _heap_pop(heap: Array) -> Array:
	var top: Array = heap[0]
	var item: Array = heap.pop_back()
	var n := heap.size()
	if n == 0:
		return top
	var i := 0
	while true:
		var child := i * 2 + 1
		if child >= n:
			break
		if child + 1 < n and heap[child + 1][0] < heap[child][0]:
			child += 1
		if heap[child][0] >= item[0]:
			break
		heap[i] = heap[child]
		i = child
	heap[i] = item
	return top


## Walking loops in the loaded blocks, in world coordinates: the pavement ring
## around each block, plus any loops the block itself defines.
func pavement_loops() -> Array:
	var out: Array = []
	var r := cell_size * 0.5 - ROAD_HALF - 2.0
	for k in _up:
		var cell: Dictionary = cell_at(k)
		if cell["root"] == null or not cell["live"]:
			continue
		if not cell.has("foot_loops"):
			cell["foot_loops"] = _foot_loops(k, cell, r)
		out.append_array(cell["foot_loops"])
	return out


## A block's pavement loops, less any that cross a way nobody walks on (no_foot): a loop is
## walked round and round, so one that crosses a motorway is not walked at all.
func _foot_loops(k: Vector2i, cell: Dictionary, r: float) -> Array:
	var out: Array = []
	var o := origin(k)
	if cell["block"].get("pavement_ring", true):
		var ring: Array = []
		for p in [Vector3(-r, 0, -r), Vector3(r, 0, -r), Vector3(r, 0, r), Vector3(-r, 0, r)]:
			ring.append(ground(Vector3(o.x + p.x, 0, o.z + p.z)))
		out.append(ring)
	var own: Array = cell["block"].get("paths", {}).get("pavement", [])
	if own.size() >= 2:
		var loop: Array = []
		for p in own:
			loop.append(o + Vector3(p[0], p[1], p[2]))
		out.append(loop)
	if ways == null or _foot_bands(k).is_empty():
		return out
	return out.filter(func(loop: Array) -> bool:
		for i in loop.size():
			if no_foot_between(loop[i], loop[(i + 1) % loop.size()]):
				return false
		return true)


# --- loading and unloading ---

## How far real blocks are built from a player, in metres (the rule "View distance").
func set_view_distance(metres: float) -> void:
	shell_within = maxf(metres, SLEEP_BEYOND)
	shell_beyond = shell_within + SHELL_KEEP
	reach_cap = shell_within


# --- Loading ahead of speed (iteration 135, Part 1: rules 2 to 5) ---------------------------
# Each anchor (a player, or one of extra_anchors) has a speed on the map, smoothed. Its built
# disc is centred `lead` ahead of it along that speed, and is `reach` wide: the view distance
# for anything up to about 60 m/s, less for something faster, so that the loader can feed it
# (a clean circle the game knows, not a disc that starves from the inside). The reach of all
# of them is held under reach_cap, which falls while squares near a mover are late and grows
# back while none is: STREAM's numbers are a guess on any machine but the one measured.

## The radius of the built disc kept for an anchor moving at `v` m/s on the map.
func ahead_reach(v: float) -> float:
	var cap := shell_within if reach_cap <= 0.0 else minf(reach_cap, shell_within)
	var fed := INF if v < 0.5 else feed() * cell_size * cell_size / (2.0 * v)
	return minf(maxf(minf(fed, cap), float(stream["least_reach"])), shell_within)


## Squares a second the loader is trusted to build (item 42): a share of what it has been
## measured to build while it had squares waiting, at the frame rate it is really getting; the
## map's STREAM.feed until a second of such work has been seen (and always with ahead_old or
## the made fault).
func feed() -> float:
	if fault_supply or ahead_old or feed_now <= 0.0:
		return float(stream["feed"])
	return feed_now


## What the measure alone says the feed should be (feed() follows it from STREAM.feed, up at
## most STREAM.supply_rise and down at most STREAM.supply_fall a second). 0 until STREAM.supply_after seconds of work are measured.
func feed_measured() -> float:
	if supply_secs < float(stream["supply_after"]):
		return 0.0
	return clampf(supply * float(stream["supply_share"]), float(stream["supply_least"]), float(stream["supply_most"]))


## Once a drawn frame, from _work: the squares _work finished since the last frame, over the
## time since then, counted towards the supply only if squares were waiting to be built at the
## start of that time (a loader with nothing to do says nothing about how fast it can go).
## The mean is over about STREAM.supply_secs of such time.
func _measure_supply() -> void:
	var now := Time.get_ticks_usec() / 1000000.0
	var dt := now - _supply_clock
	var built := _work_loads
	_work_loads = 0
	if _supply_clock >= 0.0 and _supply_busy and dt > 0.0 and dt < 0.5:     # (a longer gap is a stall or a pause, not the loader's pace)
		var k := minf(1.0, dt / maxf(0.1, float(stream["supply_secs"])))
		if supply_secs <= 0.0:
			supply = float(stream["feed"]) / maxf(0.1, float(stream["supply_share"]))   # (the mean starts from the shipped figure, not from one frame)
		supply = lerpf(supply, built / dt, k)
		supply_secs += dt
	var want := feed_measured()
	if want > 0.0:
		var step := 0.0 if _supply_clock < 0.0 else clampf(now - _supply_clock, 0.0, 0.5)
		if feed_now <= 0.0:
			feed_now = float(stream["feed"])     # (the shipped figure is where it starts from)
		if want >= feed_now:
			feed_now = minf(want, feed_now * (1.0 + float(stream["supply_rise"]) * step))
		else:
			feed_now = maxf(want, feed_now * (1.0 - float(stream["supply_fall"]) * step))
	_supply_clock = now
	_supply_busy = false
	for k2: Vector2i in _to_build:
		if cell_at(k2)["root"] == null:
			_supply_busy = true
			break


## How far ahead of an anchor moving at `v` m/s its disc is centred.
func ahead_lead(v: float) -> float:
	return minf(float(stream["lead_secs"]) * v, ahead_reach(v) * 0.5)


## Puts the self-correcting cap back to the view (tools; and a new game).
func reset_reach() -> void:
	reach_cap = shell_within
	_waiting_since.clear()
	stats.erase("least_reach_cap")


## Every physics step: each anchor's speed on the map, smoothed over STREAM.smooth_secs.
func _track_movers(delta: float) -> void:
	var seen := {}
	var k := minf(1.0, delta / maxf(0.01, float(stream["smooth_secs"])))
	for a: Array in _anchor_list():
		var key: String = a[1]
		var at: Vector3 = a[0]
		seen[key] = true
		var m: Dictionary = _movers.get(key, {})
		if m.is_empty() or (at - (m["at"] as Vector3)).length() > TELEPORT:
			_movers[key] = {"at": at, "vel": Vector3.ZERO}
			continue
		var step: Vector3 = (at - (m["at"] as Vector3)) / maxf(delta, 0.0001)
		step.y = 0.0
		m["vel"] = (m["vel"] as Vector3).lerp(step, k)
		m["at"] = at
	for key in _movers.keys():
		if not seen.has(key):
			_movers.erase(key)


## [place, key, in the air]: every anchor, with a key that stays the same while it is there,
## and whether it is high in an aircraft (or, for an extra anchor, high above the ground):
## such an anchor builds its disc but wakes nothing (rule 4).
func _anchor_list() -> Array:
	var out: Array = []
	var air_h: float = float(stream["air_height"])
	if main.in_game:
		var who: Array = []
		if multiplayer.is_server():
			who = main.players.get_children()
		else:
			var me: Node3D = main.local_player()
			if me:
				who = [me]
		for p in who:
			var at: Vector3 = p.global_position
			var v = p.get("vehicle")
			var flying: bool = p.get("in_car") == true and v != null and is_instance_valid(v) and not (v.get("fly") as Dictionary).is_empty()
			out.append([at, "p%d" % p.get_instance_id(), flying and at.y - height(at.x, at.z) > air_h])
	for i in extra_anchors.size():
		var at: Vector3 = extra_anchors[i]
		out.append([at, "x%d" % i, at.y - height(at.x, at.z) > air_h])
	if out.is_empty():
		var s: Array = map.get("spawn", [0, 1, 0])
		out.append([Vector3(s[0], s[1], s[2]), "spawn", false])
	return out


## [centre, reach, speed] for each anchor's built disc.
func _shells(list: Array) -> Array:
	var out: Array = []
	for a: Array in list:
		var at: Vector3 = a[0]
		if ahead_old:
			out.append([at, shell_within, 0.0, Vector3.ZERO])
			continue
		var vel: Vector3 = (_movers.get(a[1], {}) as Dictionary).get("vel", Vector3.ZERO)
		var v := vel.length()
		var centre := at
		if v > 0.5:
			centre += vel / v * ahead_lead(v)
		out.append([centre, shell_within if fault_far_first else ahead_reach(v), v, vel])
	return out


## How far a square is from one disc's centre, on the map.
func _cell_gap(k: Vector2i, at: Vector3) -> float:
	var half := cell_size * 0.5
	var dx := maxf(absf(at.x - k.x * cell_size) - half, 0.0)
	var dz := maxf(absf(at.z - k.y * cell_size) - half, 0.0)
	return sqrt(dx * dx + dz * dz)


## Build what is near, take down what is far. Safe to call any time (for example right
## after moving a player a long way). The far ring is built nearest first, a piece each
## step. Blocks close to a player that are missing altogether (someone has arrived from
## nowhere) are built whole before this returns, which stops the game for about a tenth
## of a second a block: right for a tool or a loading screen. With at_once = false they
## are queued like the rest and the queue is given more time each step until they are
## done; that is what the game does for itself every quarter second and after a
## teleport. A player on foot waits those few frames for their ground (solid_at()).
## With everything = true the far ring is built at once too.
func refresh(everything: bool = false, at_once: bool = true) -> void:
	var list := _anchor_list()
	var anchors: Array = list.map(func(a): return a[0])
	var grounded: Array = []         # anchors that may wake blocks: not high in an aircraft (rule 4)
	for a: Array in list:
		if not a[2]:
			grounded.append(a[0])
	var shells := _shells(list)
	var riders := _riders()
	var hurry := false
	var behind := false
	var missing := 0
	var host: bool = main.in_game and multiplayer.is_server()
	var wanted: Array = []           # far shells waiting to be built: [order, cell]
	var waking: Array = []           # built blocks waiting to be brought to life: [distance, cell]
	var now := Time.get_ticks_msec() / 1000.0
	var late_now := {}
	# Which squares to look at: those within reach of a disc, and those with something
	# standing on them (which may have been left behind). Never the whole map: it may be
	# forty thousand squares, nearly all of them open country with no entry at all.
	var look: Array = []             # [cell, distance to the nearest anchor, share of its reach (0 at the centre, 1 at the edge), metres past the reach of every disc]
	var seen: Dictionary = {}
	# Each disc's squares row by row: those within SHELL_KEEP of the disc, and those near
	# enough its anchor to be built at once (LIVE_WITHIN, RIDING_NEEDS). The corners of the
	# box round a disc are neither, and refresh() does nothing there; looking at them made an
	# open-country entry for each, every round, and cost the round 5.0 ms against 1.8
	# (Iteration 149 dropped the old circle; item 50). What is built out there is in _up.
	var at_once_within := maxf(LIVE_WITHIN, RIDING_NEEDS)
	for n in shells.size():
		var s: Array = shells[n]
		var c: Vector3 = s[0]
		var a: Vector3 = list[n][0]          # (one disc for each anchor, in the same order)
		var far := float(s[1]) + SHELL_KEEP
		var mid := cell_of(c)
		var reach := int(ceil(far / cell_size)) + 1
		for j in range(maxi(mid.y - reach, lo.y), mini(mid.y + reach, hi.y) + 1):
			var span := _row_span(j, c, far)
			var by_anchor := _row_span(j, a, at_once_within)
			if by_anchor.x <= by_anchor.y:
				span = by_anchor if span.x > span.y else Vector2i(mini(span.x, by_anchor.x), maxi(span.y, by_anchor.y))
			for i in range(maxi(span.x, lo.x), mini(span.y, hi.x) + 1):
				var k := Vector2i(i, j)
				if seen.has(k):
					continue
				seen[k] = true
				if in_map(k):
					look.append(_looked(k, anchors, shells))
	for k: Vector2i in _up:
		if not seen.has(k):
			look.append(_looked(k, anchors, shells))
	if keep_look:
		last_look = {}
		for at: Array in look:
			last_look[at[0]] = true
	for at in look:
		var k: Vector2i = at[0]
		var d: float = at[1]
		var share: float = at[2]
		var past: float = at[3]
		var cell: Dictionary = cell_at(k)
		var sudden := false          # someone has arrived from nowhere (a respawn, a teleport): no time to queue
		if past > SHELL_KEEP and (cell["root"] != null or cell.has("building")) and d <= LIVE_WITHIN:
			past = 0.0               # (never under anybody's feet: a lead longer than the reach is not allowed, but a map's "stream" may try)
		if cell["root"] == null:
			if (at_once and d <= LIVE_WITHIN) or (everything and share <= 1.0) or (d <= RIDING_NEEDS and not riders.is_empty() and _distance_to_cell(k, riders) <= RIDING_NEEDS):
				_load(k)
				sudden = true
			elif (share <= 1.0 and (at[5] <= 1.0 or cell.has("building"))) or d <= LIVE_WITHIN or (cell.has("building") and past <= SHELL_KEEP):
				# (a block half built is finished unless it is left far behind)
				if d <= LIVE_WITHIN:
					hurry = true             # it should have been there long ago
					missing += 1
					wanted.append([-1000.0 + d, k])     # first of all, nearest first
				elif cell.has("building") and not fault_starve:
					wanted.append([-10.0 + share, k])   # then a square already begun: finished before another is begun, so that none is starved behind the mover by new ones ahead and dropped half built (A4)
				else:
					wanted.append([share, k])           # then by the share of its disc's reach: a clean edge (A4)
				if share <= float(stream["behind"]):
					behind = true
				if share <= float(stream["late_share"]) and at[4] > 5.0:     # (a standing player waiting for his disc to fill is not the loader falling behind)
					late_now[k] = _waiting_since.get(k, now)
			elif cell.has("building"):
				_drop_build(k)
		elif past > SHELL_KEEP:
			_unload(k)
		var dl := d if grounded.size() == anchors.size() else _distance_to_cell(k, grounded)
		if cell["root"] != null:
			if host and not cell["live"] and (dl <= LIVE_WITHIN or (cell.has("waking") and dl <= SLEEP_BEYOND)):
				if (sudden and at_once) or everything:
					_activate(k)
				else:
					waking.append([dl, k])
					if dl <= 0.0:
						hurry = true         # somebody is standing in a block that is asleep
			elif cell["live"] and d > SLEEP_BEYOND:
				_sleep(k)
			elif cell.has("waking") and dl > SLEEP_BEYOND:
				_cancel_wake(k)
			var near := d <= LIT_WITHIN
			if near != cell.get("lit", false):
				cell["lit"] = near
				_light_cell(k)
	# The rest is done a piece at a time by _work(), nearest first; bringing a near block
	# to life comes before building a far one.
	waking.sort_custom(func(x, y): return x[0] < y[0])
	wanted.sort_custom(func(x, y): return x[0] < y[0])
	if fault_far_first:
		var near_ones := wanted.slice(0, missing)
		var rest := wanted.slice(missing)
		rest.reverse()
		wanted = near_ones + rest
	_to_wake = waking.map(func(x): return x[1])
	_to_build = wanted.map(func(x): return x[1])
	_hurry = hurry
	_missing = missing
	_behind = behind and not ahead_old
	_correct_reach(late_now, now)
	if hurry:
		stats["hurries"] = int(stats.get("hurries", 0)) + 1
	stats["wakes_waiting"] = maxi(int(stats.get("wakes_waiting", 0)), waking.size())
	stats["shells_waiting"] = maxi(int(stats.get("shells_waiting", 0)), wanted.size())
	stats["looked_at"] = look.size()
	# Open country nobody is near, with nothing built on it and nothing left in it, is
	# forgotten: asked about again, it is made again the same.
	if not _open.is_empty():
		var gone: Array = []
		for k: Vector2i in _open:
			var cell: Dictionary = _open[k]
			if cell["root"] == null and not cell.has("building") and not cell["live"] and not cell.has("waking") and (cell["stash"] as Array).is_empty() \
					and not (cell["visited"] and country.has("entities")) and _distance_to_cell(k, anchors) > shell_beyond + cell_size:
				gone.append(k)
		for k: Vector2i in gone:
			_open.erase(k)
		stats["country_dropped"] = int(stats.get("country_dropped", 0)) + gone.size()


## [first, last] of the squares in row j that come within `r` of `at` (as _cell_gap measures,
## with a centimetre to spare); first > last when none does.
func _row_span(j: int, at: Vector3, r: float) -> Vector2i:
	var half := cell_size * 0.5
	var dz := maxf(absf(at.z - j * cell_size) - half, 0.0)
	if dz > r + 0.01:
		return Vector2i(1, 0)
	var w := sqrt(maxf(r * r - dz * dz, 0.0)) + 0.01 + half
	return Vector2i(ceili((at.x - w) / cell_size), floori((at.x + w) / cell_size))


## [cell, distance to the nearest anchor, share of the reach of the disc it is deepest in
## (0 at a centre, 1 on an edge), metres past the reach of every disc (0 or less: inside
## one), the speed of the disc it is deepest in].
func _looked(k: Vector2i, anchors: Array, shells: Array) -> Array:
	var share := INF
	var past := INF
	var v := 0.0
	var later := INF
	var ahead_s: float = float(stream["start_secs"])
	for s: Array in shells:
		var g := _cell_gap(k, s[0])
		var r: float = s[1]
		if g / r < share:
			share = g / r
			v = s[2]
		past = minf(past, g - r)
		later = minf(later, _cell_gap(k, (s[0] as Vector3) + (s[3] as Vector3) * ahead_s) / r)
	return [k, _distance_to_cell(k, anchors), share, past, v, later]


## Rule 3's correction: while a square inside STREAM.late_share of its mover's reach has waited
## STREAM.late_secs, every reach is cut by STREAM.cut a second (never under least_reach); while
## none has, the cap grows back by STREAM.regrow of the view a second.
func _correct_reach(late_now: Dictionary, now: float) -> void:
	var dt := 0.0 if _stream_clock < 0.0 else clampf(now - _stream_clock, 0.0, 1.0)
	_stream_clock = now
	_waiting_since = late_now
	if reach_cap <= 0.0:
		reach_cap = shell_within
	if ahead_old:
		return
	var late := false
	for k in late_now:
		if now - float(late_now[k]) >= float(stream["late_secs"]):
			late = true
			break
	if late:
		reach_cap = maxf(float(stream["least_reach"]), reach_cap * (1.0 - float(stream["cut"]) * dt))
		stats["reach_cuts"] = int(stats.get("reach_cuts", 0)) + 1
	else:
		reach_cap = minf(shell_within, reach_cap + float(stream["regrow"]) * shell_within * dt)
	stats["least_reach_cap"] = minf(float(stats.get("least_reach_cap", INF)), reach_cap)


## A little of the waiting block work. Building a block and bringing it to life are each
## cut into pieces (the shape of its land, its ground to look at, its ground to stand on,
## its street things, its buildings, its trees; its routes, then its things a few at a time), and each physics step does the next piece for the
## nearest block that needs one. Small pieces follow one another until WORK_BUDGET_USEC
## has gone; a big piece is the only one that step. So a drive never pays for a whole
## block in one frame.
func _work() -> void:
	var frame := Engine.get_process_frames()
	if frame == _worked_frame or frame < _rest_until:
		return                       # a slow frame runs several physics steps: no piling work into it
	_worked_frame = frame
	_measure_supply()
	if _to_free.size() > FREE_PILE:
		_free_one()                  # (driving on, blocks always waking: the pile is kept short)
	if not _heights_jobs.is_empty():
		_heights_reap_all()          # squares' heights back from the other thread (item 23)
	Mods.models_pump()               # the next model file to the other thread (item 38)
	if _collect_routes():
		return                       # placing a block's routes is the frame's one big piece
	var began := Time.get_ticks_usec()
	var budget := HURRY_BUDGET_USEC if _hurry or _behind else WORK_BUDGET_USEC
	if forced_budget_usec > 0:
		budget = forced_budget_usec
	var first := true
	while Time.get_ticks_usec() - began < budget:
		if not _work_one(0 if first else int(float(stream["ceiling_ms"]) * 1000.0) - (Time.get_ticks_usec() - began)):
			break
		first = false
	while not _to_free.is_empty() and Time.get_ticks_usec() - began < budget and not _hurry and not _waking_near():
		_free_one()                  # blocks left behind go once somebody's arrival has had what it needs


## Frees the oldest block taken down (see _put_by).
func _free_one() -> void:
	var gone: Array = _to_free.pop_front()
	if is_instance_valid(gone[0]):
		var began := Time.get_ticks_usec()
		(gone[0] as Node).free()
		_piece_took("freeing", gone[1], began)
		stats["freed"] = int(stats.get("freed", 0)) + 1


## A block near somebody is still to be brought to life (see _work_one).
func _waking_near() -> bool:
	for k: Vector2i in _to_wake:
		var cell: Dictionary = cell_at(k)
		if cell["root"] != null and not cell["live"]:
			return true
	return false


## One piece of block work. `left` (usec, 0 for the frame's first piece) is what is left
## before STREAM.ceiling_ms: a build piece that takes longer than that on average is left
## for the next frame (A7). Pieces are begun only while the budget lasts (_work).
func _work_one(left: int = 0) -> bool:
	# First, blocks that are missing right beside a player: somebody may be waiting for
	# that ground. (Waking the built blocks round them comes after, not before.)
	for i in mini(_missing, _to_build.size()):
		var k: Vector2i = _to_build[i]
		if cell_at(k)["root"] == null:
			if _heights_waiting(k) or _models_waiting(k):
				continue                     # its heights (or its models) are being worked out on another thread: back next frame
			if not _fits(k, left):
				return false
			if _build_step(k):
				_work_loads += 1
			return true
	for k: Vector2i in _to_wake:
		var cell: Dictionary = cell_at(k)
		if cell["root"] == null or cell["live"]:
			continue                     # taken down, or brought to life, since the list was made
		if cell.has("waking") and int(cell["waking"]["stage"]) == ROUTES_PENDING:
			continue                     # its routes are being worked out on another thread
		if cell.has("waking") and cell["waking"]["todo"] != null and _wake_models(cell["waking"]):
			continue                     # its things' models are being read on another thread (item 38)
		if not fault_ceiling and not _fits(k, left, _wake_piece(cell)):
			return false
		_wake_step(k)
		return true
	for k: Vector2i in _to_build:
		if cell_at(k)["root"] != null or _heights_waiting(k) or _models_waiting(k):
			continue
		if not _fits(k, left):
			return false
		if _build_step(k):
			_work_loads += 1
		return true
	return false


## The name the next piece of waking this square goes under (_wake_step, _piece_took).
func _wake_piece(cell: Dictionary) -> String:
	if not cell.has("waking") or int(cell["waking"]["stage"]) == 0:
		return "routes: reading shapes"
	return "things: listing" if cell["waking"]["todo"] == null else "things: a few"


## Does the next build piece of square k fit in `left` usec? (Always, for a frame's first piece.)
## Judged by what that piece has taken on squares like this one (the same block, the same number
## of ways in it: a street piece is 1 ms on bare country and 10 to 20 on a motorway's square),
## and by its recent slowest there, not by its average over every square: a piece begun on its
## average ran past the ceiling on one frame in thirty at 30 frames a second (Iteration 149, A7).
func _fits(k: Vector2i, left: int, piece: String = "") -> bool:
	if left <= 0 or ahead_old:
		return true
	if piece == "":
		var cell: Dictionary = cell_at(k)
		piece = BUILD_PIECES[int(cell["building"]["stage"]) if cell.has("building") else 0]
	if fault_ceiling:
		var p: Array = (stats.get("pieces", {}) as Dictionary).get(piece, [])
		return p.is_empty() or int(p[0]) == 0 or float(p[1]) / int(p[0]) * 1000.0 <= left
	var e: Array = _est.get(_est_key(piece, k), _est.get(piece, []))
	if e.is_empty():
		return true
	return maxf(float(e[0]), float(e[1]) * float(stream["ceiling_peak"])) * float(stream["ceiling_margin"]) * 1000.0 <= left


## The key a piece's time is kept under in _est: the piece, the block, and how many ways cross the square.
func _est_key(piece: String, k: Vector2i) -> String:
	return "%s|%s|%d" % [piece, cell_at(k)["block_id"], way_strips(k).size()]


## A piece's time, into _est for that kind of square and for the piece over all squares:
## [mean, lately weighted; slowest, fading by a tenth each time].
func _note_est(key: String, ms: float) -> void:
	var e: Array = _est.get(key, [])
	if e.is_empty():
		_est[key] = [ms, ms]
	else:
		e[0] = float(e[0]) * 0.8 + ms * 0.2
		e[1] = maxf(ms, float(e[1]) * 0.9)


## How long each kind of piece takes: stats["pieces"][name] = [how many, ms in all, slowest ms, where that was].
func _piece_took(piece: String, k: Vector2i, began: int) -> float:
	var ms := (Time.get_ticks_usec() - began) / 1000.0
	var all: Dictionary = stats.get("pieces", {})
	var p: Array = all.get(piece, [0, 0.0, 0.0, ""])
	p[0] += 1
	p[1] += ms
	if ms > float(p[2]):
		p[2] = ms
		p[3] = "%s %s" % [cell_at(k)["block_id"], k]
	all[piece] = p
	stats["pieces"] = all
	_note_est(piece, ms)
	_note_est(_est_key(piece, k), ms)
	var frame := Engine.get_process_frames()
	if frame != frame_logged:
		frame_logged = frame
		frame_log = []
	frame_log.append("%s %.0f" % [piece, ms] if ms < 5.0 else "%s %.0f (%s)" % [piece, ms, cell_at(k)["block_id"]])
	return ms


func _anchors() -> Array:
	var out: Array = []
	if main.in_game:
		if multiplayer.is_server():
			for p in main.players.get_children():
				out.append(p.global_position)
		else:
			var me: Node3D = main.local_player()
			if me:
				out.append(me.global_position)
	out.append_array(extra_anchors)
	if out.is_empty():
		var at: Array = map.get("spawn", [0, 1, 0])
		out.append(Vector3(at[0], at[1], at[2]))
	return out


## Where the players in vehicles are, of those this machine moves or checks: a vehicle
## falls through a block that is not there, so theirs is never left to the queue.
func _riders() -> Array:
	var out: Array = []
	if main.in_game:
		if multiplayer.is_server():
			for p in main.players.get_children():
				if p.in_car:
					out.append(p.global_position)
		else:
			var me: Node3D = main.local_player()
			if me and me.in_car:
				out.append(me.global_position)
	return out


func _distance_to_cell(k: Vector2i, anchors: Array) -> float:
	var half := cell_size * 0.5
	var best := INF
	for a in anchors:
		var dx := maxf(absf(a.x - k.x * cell_size) - half, 0.0)
		var dz := maxf(absf(a.z - k.y * cell_size) - half, 0.0)
		best = minf(best, sqrt(dx * dx + dz * dz))
	return best


## Build the parts of a block that never move, all at once. Runs on every machine.
## (Used when someone arrives suddenly; otherwise _work() does it a piece at a time.)
func _load(k: Vector2i) -> void:
	while not _build_step(k):
		pass


## The next piece of building a block. True once the block is finished. Until then the
## half-built block is kept out of sight in cell["building"], and cell["root"] stays null.
func _build_step(k: Vector2i) -> bool:
	var cell: Dictionary = cell_at(k)
	if not cell.has("building"):
		var made := Node3D.new()
		made.name = "Cell_%d_%d" % [k.x, k.y]
		made.position = origin(k)
		made.visible = false
		main.world.add_child(made)
		cell["building"] = {"root": made, "stage": 0, "ms": 0.0, "parts": []}
		_up[k] = true
	var b: Dictionary = cell["building"]
	var root: Node3D = b["root"]
	var began := Time.get_ticks_usec()
	var piece: String = BUILD_PIECES[int(b["stage"])]
	var more := false                # a piece that is not finished yet (the street, item 39): the same stage next time
	match piece:
		"heights":
			_heights_start(k)        # the shape of the land here, worked out on another thread (item 23) and kept for everything after
			b["models"] = _models_want(k)    # and the models it will draw, read on another thread the first time (item 38; _models_waiting)
		"heights 2":
			_heights_finish(k)
		"ground":
			_build_terrain(k, root)
		"solid":
			_build_ground_solid(k, root)
		"street":
			# The plain strip of a way that lies here, and its deck made solid, a part a frame
			# (item 39: the circle's square was 300 ms in one): the stage stays "street" until done.
			if not b.has("ways_job"):
				b["ways_job"] = {}
				if ways != null and not (bake and not ways.keep_drawn and _street_from_file(k, root)):   # (a check that reads what build() drew builds it)
					b["ways_had"] = root.get_child_count()
					b["ways_job"] = ways.build_begin(k, root)
			var job: Dictionary = b["ways_job"]
			if b.get("ways_keep", false):
				_keep_street(k, root, root.get_children().slice(int(b["ways_had"])))   # (a frame of its own: up to 5 ms to write)
			elif not job.is_empty() and not ways.build_more(job, 1 << 40 if ahead_old or fault_street_whole else int(float(stream["street_slice_ms"]) * 1000.0)):
				more = true
			elif not job.is_empty():
				_note_street_job(k, job)
				if bake and (ahead_old or fault_street_whole):
					_keep_street(k, root, root.get_children().slice(int(b["ways_had"])))
				elif bake:
					b["ways_keep"] = true
					more = true
		"street things":             # (a piece of its own since Iteration 158: with the ways, a motorway's square came to 10 to 20 ms in one frame)
			_street_lamps(k, root)
			_stand_street_things(k, root)
		"buildings":
			MapBuilder.build_static(_on_land(k), root)
			_place_pieces(k, root)
			_light_rooms(root, cell_at(k).get("lit", false))
		"trees":
			_scatter(k, root)
	var ms := _piece_took(piece, k, began)
	b["ms"] += ms
	b["parts"].append("%s %.1f" % [piece, ms])
	if more:
		return false
	b["stage"] += 1
	if int(b["stage"]) < BUILD_PIECES.size():
		return false
	cell.erase("building")
	cell["root"] = root
	root.visible = true
	# How long building blocks takes, and which was slowest (and where its time went): the travel tool reports it.
	stats["load_ms"] = float(stats.get("load_ms", 0.0)) + float(b["ms"])
	if float(b["ms"]) > float(stats.get("slowest_ms", 0.0)):
		stats["slowest_ms"] = float(b["ms"])
		stats["slowest"] = "%s at %s: %s ms" % [cell["block_id"], k, ", ".join(b["parts"])]
	_far_show(k, false)
	stats["loads"] += 1
	_note_job("built %s %s in %.0f ms" % [cell["block_id"], k, float(b["ms"])])
	Hooks.emit("cell_loaded", {"cell": k})
	return true


## Show or hide a cell's far-off stand-in. A group of cells with nothing built in it is
## drawn whole (two draws); once any of its cells is built the group is drawn cell by cell.
func _far_show(k: Vector2i, show: bool) -> void:
	if _built_mask != null and k.x >= _ext_lo.x and k.x <= _ext_hi.x and k.y >= _ext_lo.y and k.y <= _ext_hi.y:
		_built_mask.set_pixel(k.x - _ext_lo.x, k.y - _ext_lo.y, Color.BLACK if show else Color.WHITE)
		_mask_stale = true
	if not far_ways.is_empty():
		FarView.mask_ways(far_ways, k, not show)
	if not far.has(k):
		return
	far[k].visible = show
	var group: Array = far_groups.get(FarView.group_of(k), [])
	if group.is_empty():
		return
	var whole := true
	for other: Vector2i in group[2]:
		if not far[other].visible:
			whole = false
			break
	group[1].visible = whole
	group[0].visible = not whole


## A square's ways built over several frames (item 39): stats["street_jobs"] = [squares, the
## longest one frame's share in ms, where, how many frames that square took; the most frames, where;
## the slowest single part in that square, and its ms].
func _note_street_job(k: Vector2i, job: Dictionary) -> void:
	var s: Array = stats.get("street_jobs", [0, 0.0, "", 0, 0, "", "", 0.0])
	s[0] += 1
	var where := "%s %s" % [cell_at(k)["block_id"], k]
	if float(job["longest_ms"]) > float(s[1]):
		s[1] = float(job["longest_ms"])
		s[2] = where
		s[3] = int(job["steps"])
		s.resize(8)
		s[6] = str(job["part"])
		s[7] = float(job["part_ms"])
	if int(job["steps"]) > int(s[4]):
		s[4] = int(job["steps"])
		s[5] = where
	stats["street_jobs"] = s
	var by: Dictionary = stats.get("street_by_block", {})      # block -> [longest share ms, most frames]
	var bk := str(cell_at(k)["block_id"])
	var e: Array = by.get(bk, [0.0, 0, "", 0.0])
	by[bk] = [maxf(float(e[0]), float(job["longest_ms"])), maxi(int(e[1]), int(job["steps"])),
		str(job["part"]) if float(job["part_ms"]) > float(e[3]) else e[2], maxf(float(e[3]), float(job["part_ms"]))]
	stats["street_by_block"] = by


## The street piece's second way (core/baked.gd; the kept city, steps 1 and 2): put back from
## the square's file if it has one and its stamp is the one this machine works out now (F7).
func _street_from_file(k: Vector2i, root: Node3D) -> bool:
	var a := Time.get_ticks_usec()
	var data = Baked.load_file(Baked.path_of(self, k))
	if data == null:
		return false
	if str(data.stamp) != Baked.expected(self, k):
		bake_stats["stale"] += 1             # (built live, and kept again under the new stamp)
		return false
	Baked.put_street(self, k, data, root)
	var ms := (Time.get_ticks_usec() - a) / 1000.0
	bake_stats["read"] += 1
	bake_stats["read_ms"] += ms
	if ms > float(bake_stats["read_most"]):
		bake_stats["read_most"] = ms
		bake_stats["read_most_at"] = "%s %s" % [cell_at(k)["block_id"], k]
	return true


## Kept as built: the street piece just made, read off its nodes and written out.
func _keep_street(k: Vector2i, root: Node3D, made: Array) -> void:
	if made.is_empty():
		return
	var data = Baked.read_street(self, k, root, made)
	if data is String:
		bake_stats["refused"][data] = int(bake_stats["refused"].get(data, 0)) + 1
		return
	data.stamp = Baked.expected(self, k)
	bake_stats["kept"] += 1
	# On the main thread: written on a worker thread (the file holds the ways' mesh, which is also
	# in the scene) Godot crashed when it quit, in every run that kept a square (Iteration 178).
	var a := Time.get_ticks_usec()
	Baked.save(data, Baked.path_of(self, k))
	var ms := (Time.get_ticks_usec() - a) / 1000.0
	bake_stats["keep_ms"] = float(bake_stats.get("keep_ms", 0.0)) + ms
	bake_stats["keep_most"] = maxf(float(bake_stats.get("keep_most", 0.0)), ms)


## A block made as a scene: each thing in it that just stands there (a model, a mesh, a
## light) is copied out of the scene and stood on the land where the block puts it, turned
## as the map turns the block. See core/block_scene.gd.
func _place_pieces(k: Vector2i, root: Node3D) -> void:
	var cell: Dictionary = cell_at(k)
	var o := origin(k)
	for made in BlockScene.pieces(cell["block"]):
		var p: Array = made[0]["pos"]
		var lift: float = 0.0 if cell["level"] else height(o.x + float(p[0]), o.z + float(p[2])) - o.y
		var node: Node3D = made[1]
		node.transform = Transform3D(made[0]["basis"], Vector3(p[0], float(p[1]) + lift, p[2]))
		node.add_to_group("scene_pieces")
		root.add_child(node, true)
	stats["scene_pieces"] = int(stats.get("scene_pieces", 0)) + cell["block"].get("pieces", []).size()


## For the two-copy test: the blocks that are scenes, as this machine read them and as it
## built them. Host and guest must print the same line.
##   read:  how many kinds, in how many cells, and a number made from every such cell's
##          description (its pieces, things, buildings, paint and lamps, after turning);
##   built: for each such cell built here, how many pieces stand in it and a number made
##          from each one's name, place (to the millimetre) and turn.
func scene_sync_line(only: Array = []) -> String:
	var keys: Array = cells.keys()
	keys.sort()
	var kinds: Dictionary = {}
	var count := 0
	var read := 0
	var built: Array = []
	for k: Vector2i in keys:
		var cell: Dictionary = cell_at(k)
		var block: Dictionary = cell["block"]
		if not block.has("scene"):
			continue
		kinds[cell["block_id"]] = true
		count += 1
		read = hash([read, k, str(block.get("pieces")), str(block.get("entities")), str(block.get("buildings")), str(block.get("paint")), str(block.get("lamps"))])
		if cell["root"] == null or (not only.is_empty() and not only.has(k)):
			continue
		var parts: Array = []
		for n in cell["root"].get_children():
			if n.is_in_group("scene_pieces"):
				parts.append([str(n.name), (n.position * 1000.0).round(), (n.basis.x * 1000.0).round(), (n.basis.z * 1000.0).round()])
		parts.sort()
		built.append("%s %d pieces %d" % [k, parts.size(), hash(parts)])
	return "%d kinds in %d cells, read %d; built: %s" % [kinds.size(), count, read, "; ".join(built) if not built.is_empty() else "none"]


## A half-built block has been left far behind: throw away what there is of it.
func _drop_build(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	cell["building"]["root"].queue_free()
	cell.erase("building")
	_up.erase(k)
	stats["dropped_builds"] = int(stats.get("dropped_builds", 0)) + 1   # (tools/ahead.gd, A4: a half-built square left behind)


func _unload(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	if cell["live"]:
		_sleep(k)
	elif cell.has("waking"):
		_cancel_wake(k)
	_put_by(cell["root"], k)
	cell["root"] = null
	cell["lit"] = false
	_up.erase(k)
	_far_show(k, true)
	stats["unloads"] += 1
	_note_job("took down %s" % k)
	Hooks.emit("cell_unloaded", {"cell": k})


## A block taken down is hidden at once and freed later, a few at a time within _work()'s
## budget: freeing all the blocks a teleport leaves behind at the end of one frame made that
## frame 45 ms longer (63 ms and more; tools/arrive.gd).
func _put_by(root: Node3D, k: Vector2i) -> void:
	root.visible = false
	root.name = "Gone_%d" % root.get_instance_id()     # (a block built again here takes its name back)
	_to_free.append([root, k])
	stats["free_pile"] = maxi(int(stats.get("free_pile", 0)), _to_free.size())


## Host only: everyone has left this block. Put its things away; the shell stays.
func _sleep(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	_stash(k)
	var nav: Node = cell["root"].get_node_or_null("Navigation")
	if nav:
		nav.queue_free()
	cell["live"] = false
	stats["sleeps"] += 1
	_note_job("put away %s" % k)
	Hooks.emit("cell_slept", {"cell": k})


## Host only: a block that was being brought to life is left behind before it is ready.
## What had come out goes back with the rest.
func _cancel_wake(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	var w: Dictionary = cell["waking"]
	cell.erase("waking")
	var nav: Node = cell["root"].get_node_or_null("Navigation")
	if nav:
		nav.queue_free()
	if w["todo"] != null:
		_stash(k)
		cell["stash"].append_array((w["todo"] as Array).slice(int(w["next"])))
	_note_job("stopped waking %s" % k)


## Host only: bring a loaded block to life (route-finding and its things), all at once.
## (Used when someone arrives suddenly; otherwise _work() does it a piece at a time.)
func _activate(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	var began := Time.get_ticks_usec()
	var w = cell.get("waking")           # it may already be under way
	if (w == null or int(w["stage"]) < THINGS) and cell["block"].get("nav", true):
		var made := _routes_source(k, cell["root"])
		NavigationServer3D.bake_from_source_geometry_data(made[0], made[1])
		_place_routes(cell["root"], made[0])
	var baked := Time.get_ticks_usec()
	if w == null or w["todo"] == null:
		w = {"stage": THINGS, "todo": null, "next": 0, "ms": 0.0, "routes_ms": 0.0, "restoring": false}
		_list_things(k, w)
	cell.erase("waking")                 # (routes still being worked out on another thread are thrown away when they arrive)
	var todo: Array = w["todo"]
	for n in range(int(w["next"]), todo.size()):
		main.spawn_entity(todo[n])
		if w["restoring"]:
			stats["restored"] += 1
	var ended := Time.get_ticks_usec()
	_woke(k, float(w["ms"]) + (ended - began) / 1000.0, "routes %.1f, things %.1f ms" % [(baked - began) / 1000.0, (ended - baked) / 1000.0])


## The next piece of bringing a block to life. Its routes first: the block's solid shapes
## are read here, the routes are worked out from them on another thread, and nothing more
## is done for this block until they come back. Then its things, a few each step.
func _wake_step(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	if not cell.has("waking"):
		cell["waking"] = {"stage": 0, "todo": null, "next": 0, "ms": 0.0, "routes_ms": 0.0, "restoring": false}
	var w: Dictionary = cell["waking"]
	var began := Time.get_ticks_usec()
	if int(w["stage"]) == 0:
		if not cell["block"].get("nav", true):
			w["stage"] = THINGS
			return
		w["stage"] = ROUTES_PENDING
		var root: Node3D = cell["root"]
		var made := _routes_source(k, root)
		var mesh: NavigationMesh = made[0]
		var root_id := root.get_instance_id()      # (not the block itself: it may be taken down before the answer comes)
		# No callback goes with it: the main thread looks for the answer each step
		# (_collect_routes). A script function handed to the route-finder outlived the
		# script engine when a run quit while it worked, and aborted the program on the way out.
		_baking.append([mesh, k, w, root_id])
		NavigationServer3D.bake_from_source_geometry_data_async(mesh, made[1])
		w["ms"] += _piece_took("routes: reading shapes", k, began)
		w["routes_ms"] = w["ms"]
		return
	if w["todo"] == null:
		_list_things(k, w)
		w["ms"] += _piece_took("things: listing", k, began)
		return
	var todo: Array = w["todo"]
	while int(w["next"]) < todo.size() and Time.get_ticks_usec() - began < THINGS_BUDGET_USEC:
		var one := Time.get_ticks_usec()
		main.spawn_entity(todo[int(w["next"])])
		var took := (Time.get_ticks_usec() - one) / 1000.0
		if took > 5.0:               # (tools/ahead.gd, A7: which things are slow to make)
			var slow: Dictionary = stats.get("slow_spawns", {})
			var kind := str((todo[int(w["next"])] as Dictionary).get("id", "?"))
			var was: Array = slow.get(kind, [0, 0.0])
			slow[kind] = [int(was[0]) + 1, maxf(float(was[1]), took)]
			stats["slow_spawns"] = slow
		w["next"] += 1
		if w["restoring"]:
			stats["restored"] += 1
	w["ms"] += _piece_took("things: a few", k, began)
	if int(w["next"]) >= todo.size():
		cell.erase("waking")
		_woke(k, float(w["ms"]), "routes %.1f, things %.1f ms" % [float(w["routes_ms"]), float(w["ms"]) - float(w["routes_ms"])])


## A block whose routes have come back from the other thread is carried on with, on the
## main thread: one a frame, under _work()'s once-a-frame and rest guards (several placed
## in one step made a frame of 60 ms and more when a player arrived in woods). True if
## one was placed.
func _collect_routes() -> bool:
	for b: Array in _baking:
		if not NavigationServer3D.is_baking_navigation_mesh(b[0]):
			_baking.erase(b)
			return _routes_ready(b[1], b[2], b[3], b[0])
	return false


## Nothing waiting: every block that is wanted is built, every one that should be alive is,
## and no routes are being worked out. (tools/arrive.gd starts each place from this.)
func idle() -> bool:
	for k: Vector2i in _to_build:
		if cell_at(k)["root"] == null:
			return false
	for k: Vector2i in _to_wake:
		var cell: Dictionary = cell_at(k)
		if cell["root"] != null and not cell["live"]:
			return false
	return _baking.is_empty() and _to_free.is_empty()


## How many blocks' routes are still being worked out on another thread.
func bakes_in_flight() -> int:
	return _baking.size()


## The routes for a block have been worked out (see _wake_step).
func _routes_ready(k: Vector2i, w: Dictionary, root_id: int, mesh: NavigationMesh) -> bool:
	var cell: Dictionary = cell_at(k)
	var root := instance_from_id(root_id) as Node3D
	if root == null or root.is_queued_for_deletion() or not is_same(cell.get("waking"), w) or int(w["stage"]) != ROUTES_PENDING:
		return false                     # the block was put away, or brought to life at once, in the meantime
	var began := Time.get_ticks_usec()
	_place_routes(root, mesh)
	w["stage"] = THINGS
	w["ms"] += _piece_took("routes: placing", k, began)
	w["routes_ms"] = w["ms"]
	_rest_until = Engine.get_process_frames() + 2     # the route-finder takes the new piece in next step: leave that frame alone
	var frame := Engine.get_process_frames()
	_routes_in_frame = _routes_in_frame + 1 if frame == _routes_frame else 1
	_routes_frame = frame
	stats["routes_a_frame"] = maxi(int(stats.get("routes_a_frame", 0)), _routes_in_frame)    # (tools/arrive.gd holds it to one)
	return true


## What comes out when a block is brought to life: its things as the map has them the first
## time, and after that whatever was put away when it was last left.
func _list_things(k: Vector2i, w: Dictionary) -> void:
	var cell: Dictionary = cell_at(k)
	var o := origin(k)
	var todo: Array = []
	if not cell["visited"]:
		for data in MapBuilder.entities(_on_land(k)):
			var xform: Transform3D = data["xform"]
			xform.origin += o
			if not cell["level"]:
				# Stand it on the built ground and square to the slope, so a parked car is not half in the hill.
				# (Never on a bank: a block drawn for flat ground can find one of its things on the
				# edge of a building's level patch, where it would tip over and tumble down.)
				var spot := off_the_bank(k, xform.origin.x, xform.origin.z)
				xform.origin.y -= height(xform.origin.x, xform.origin.z)      # (now its own height above the ground)
				var x := spot.x
				var z := spot.y
				xform.origin = Vector3(x, xform.origin.y + height(x, z), z)
				xform.origin.y += surface(x, z) - height(x, z)
				var up := Vector3(surface(x - 1.0, z) - surface(x + 1.0, z), 2.0, surface(x, z - 1.0) - surface(x, z + 1.0)).normalized()
				if up.y < 0.9995:
					xform.basis = Basis(Quaternion(Vector3.UP, up)) * xform.basis
			data["xform"] = xform
			todo.append(data)
	else:
		todo = cell["stash"]
		w["restoring"] = true
	cell["stash"] = []
	cell["visited"] = true
	w["todo"] = todo
	w["next"] = 0
	var ids: Array = []
	for data in todo:
		if data is Dictionary:
			ids.append(str(data.get("id", "")))
	w["models"] = []
	for p: String in _thing_models(ids):
		Mods.model_request(p)        # (most were asked for when the square was begun; a thing put away here may be new: item 38)
		w["models"].append(p)


## How far the built ground falls in a metre at a place.
func fall_at(x: float, z: float) -> float:
	return Vector2(surface(x + 1.0, z) - surface(x - 1.0, z), surface(x, z + 1.0) - surface(x, z - 1.0)).length() * 0.5


## Where a thing a block places at (x, z) is really stood: there, unless that is a bank, in
## which case the gentlest ground within STAND_REACH metres that is clear of the block's buildings.
func off_the_bank(k: Vector2i, x: float, z: float) -> Vector2:
	var best := Vector2(x, z)
	var best_fall := fall_at(x, z)
	if best_fall <= STAND_STEEP:
		return best
	var o := origin(k)
	for r in range(1, STAND_REACH + 1):
		for n in 8:
			var at := Vector2(x, z) + Vector2.from_angle(n * TAU / 8.0) * r
			if absf(at.x - o.x) > 42.0 or absf(at.y - o.z) > 42.0:
				continue
			var inside := false
			for b in cell_at(k)["block"].get("buildings", []):
				if absf(at.x - o.x - float(b["pos"][0])) < float(b["size"][0]) * 0.5 + 2.2 and absf(at.y - o.z - float(b["pos"][2])) < float(b["size"][2]) * 0.5 + 2.2:
					inside = true
					break
			if inside:
				continue
			var fall := fall_at(at.x, at.y)
			if fall < best_fall:
				best = at
				best_fall = fall
		if best_fall <= STAND_STEEP * 0.5:
			break
	if best != Vector2(x, z):
		stats["off_banks"] = int(stats.get("off_banks", 0)) + 1
	return best


## A block has been brought to life.
func _woke(k: Vector2i, ms: float, where: String) -> void:
	var cell: Dictionary = cell_at(k)
	cell["live"] = true
	stats["wakes"] += 1
	# How long waking blocks takes, and where the slowest one's time went: the travel tool reports it.
	stats["wake_ms"] = float(stats.get("wake_ms", 0.0)) + ms
	if ms > float(stats.get("slowest_wake_ms", 0.0)):
		stats["slowest_wake_ms"] = ms
		stats["slowest_wake"] = "%s at %s: %s" % [cell["block_id"], k, where]
	_note_job("woke %s %s in %.0f ms" % [cell["block_id"], k, ms])
	Hooks.emit("cell_woke", {"cell": k})


## Remembers the last few heavy jobs and when each ran (for the travel tool).
func _note_job(what: String) -> void:
	var jobs: Array = stats.get("jobs", [])
	jobs.append([Time.get_ticks_msec(), what])
	if jobs.size() > 6:
		jobs.pop_front()
	stats["jobs"] = jobs


## Host only: put away everything in a block, remembering where it all was.
func _stash(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	for e in main.entities.get_children():
		if not e is Node3D or e.is_queued_for_deletion() or cell_of(e.position) != k:
			continue
		var data = e.get_meta("data", null)
		if e.get("driver_id"):
			continue                      # someone is driving it away
		if data == null or data.get("transient", false):
			e.queue_free()                # passing traffic, patrol cars: not worth keeping
			continue
		var keep: Dictionary = data.duplicate()
		keep["xform"] = e.transform
		keep["asleep"] = true
		if e is RigidBody3D and e.get("break_speed") == 0.0:
			keep["frozen"] = e.freeze and e.freeze_mode == RigidBody3D.FREEZE_MODE_STATIC
		cell["stash"].append(keep)
		stats["stashed"] += 1
		e.queue_free()


## What the routes for a block are worked out from: [the route mesh to fill in, the block's solid shapes].
func _routes_source(k: Vector2i, root: Node3D) -> Array:
	var mesh := NavigationMesh.new()
	mesh.cell_size = 0.5
	mesh.agent_radius = 1.5
	mesh.agent_height = 1.5
	mesh.agent_max_climb = 0.25
	mesh.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	# Bake a little past the block's edge and trim back, so neighbouring blocks join up exactly.
	mesh.border_size = NAV_BORDER
	mesh.edge_max_error = 1.0      # keeps the trimmed edge dead straight
	# No extra corners to follow the rise and fall of the ground (this is how far the mesh
	# may be from the ground before the baker adds one, in quarter metres). On rolling land
	# they came out in pairs a hand's width apart, and the slivers between them left the
	# route-finder with more than two polygons to an edge: it leaves the rest unjoined and
	# warns of "edge errors". Routes here are for steering along the flat (the police's
	# cars), so the mesh need not hug the ground. tools/navcheck.gd looks at every block.
	mesh.detail_sample_max_error = 400.0
	var half := cell_size * 0.5 + NAV_BORDER
	mesh.filter_baking_aabb = AABB(Vector3(-half, -40, -half), Vector3(half * 2.0, 90, half * 2.0))
	var source := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(mesh, source, root)
	# The ground just past the block's edge, which belongs to the neighbours.
	source.add_faces(_ground_faces(k, 3), root.global_transform)      # the parser works in world space and converts for us
	return [mesh, source]


func _place_routes(root: Node3D, mesh: NavigationMesh) -> void:
	var region := NavigationRegion3D.new()
	region.name = "Navigation"
	region.navigation_mesh = mesh
	root.add_child(region)


# --- building the fixed parts ---

## A big place made of many blocks (an airport, a barracks, a prison) is a "compound":
## every block of it says  "compound": "its name".  The game fences each side of such a
## block that does not face another block of the same compound, so the fence follows the
## outline whatever shape the map gives the place, and nobody has to draw one block for
## every kind of edge and corner.
##   "compound_open": ["north"]      sides of the block (as drawn, before the map turns it) left unfenced
##   "compound_fence": {"height": 2.6, "color": "#6f7478", "inset": 41}      (all three optional)
## A fence of the block's own that is meant to meet that outline says  "compound_run": true:
## where it would run on past the outline (out into a street) it is cut back to it.
func _fence_compounds() -> void:
	var names := ["north", "east", "south", "west"]
	var step := [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]
	var half := cell_size * 0.5
	for k: Vector2i in cells:
		var block: Dictionary = cell_at(k)["block"]
		var compound := str(block.get("compound", ""))
		if compound == "":
			continue
		var look: Dictionary = block.get("compound_fence", {})
		var inset := float(look.get("inset", 41.0))
		var tall := float(look.get("height", 2.6))
		var open: Array = []
		for side_name in block.get("compound_open", []):
			open.append(posmod(names.find(str(side_name)) + int(cell_at(k)["turn"]), 4))      # each quarter turn takes north to east
		var added: Array = []
		for side in 4:
			if open.has(side) or in_compound(k + step[side], compound):
				continue
			# The fence runs along this side, `inset` from the middle. At each end it stops at the
			# corner of the compound, runs on to the block's edge if the compound goes on that way,
			# or runs a little past it where the outline turns outwards.
			var along_x := side == 0 or side == 2
			var back := Vector2i(-1, 0) if along_x else Vector2i(0, -1)
			var ends := [-inset, inset]
			for e in 2:
				var next: Vector2i = k + (back if e == 0 else -back)
				if in_compound(next, compound):
					ends[e] = (half + (half - inset if in_compound(next + step[side], compound) else 0.0)) * (-1.0 if e == 0 else 1.0)
			var mid: float = (ends[0] + ends[1]) * 0.5
			var length: float = ends[1] - ends[0]
			var off := inset * (-1.0 if side == 0 or side == 3 else 1.0)
			added.append({
				"id": "compound_fence_%s" % names[side], "pos": [mid if along_x else off, 0, off if along_x else mid],
				"size": [length if along_x else 0.3, tall, 0.3 if along_x else length], "color": str(look.get("color", "#6f7478")),
				"windows": false, "detail": false, "pad": false, "clutter": false, "compound_fence": true,
			})
		var runs: bool = block.get("buildings", []).any(func(b): return b.get("compound_run", false))
		if added.is_empty() and not runs:
			continue
		block = block.duplicate(true)      # (an unturned block is the mod's own copy: leave that as it was)
		for b in block.get("buildings", []):
			if not b.get("compound_run", false):
				continue
			var size: Array = b["size"]
			var axis := 0 if float(size[0]) >= float(size[2]) else 2      # it runs west to east, or north to south
			var from: float = float(b["pos"][axis]) - float(size[axis]) * 0.5
			var to: float = float(b["pos"][axis]) + float(size[axis]) * 0.5
			if not in_compound(k + step[3 if axis == 0 else 0], compound):
				from = maxf(from, -inset)
			if not in_compound(k + step[1 if axis == 0 else 2], compound):
				to = minf(to, inset)
			b["pos"][axis] = (from + to) * 0.5
			size[axis] = maxf(to - from, 0.3)
		block["buildings"] = block.get("buildings", []) + added
		cells[k]["block"] = block


## Is this cell part of the compound of that name?
func in_compound(k: Vector2i, compound: String) -> bool:
	return cells.has(k) and str(cells[k]["block"].get("compound", "")) == compound


## Does this cell want streets along its sides? (Shore and open country say no.)
func _wants_roads(k: Vector2i) -> bool:
	return cells.has(k) and cells[k]["block"].get("roads", true)


## The two junctions at the ends of one side of a cell. side: 0 = west, 1 = east, 2 = north, 3 = south.
func _side_ends(k: Vector2i, side: int) -> Array:
	return [
		[k, k + Vector2i(0, 1)], [k + Vector2i(1, 0), k + Vector2i(1, 1)],
		[k, k + Vector2i(1, 0)], [k + Vector2i(0, 1), k + Vector2i(1, 1)],
	][side]


## Is there a street along this side of a cell?
func _side_has_road(k: Vector2i, side: int) -> bool:
	var ends := _side_ends(k, side)
	return roads.has(ends[0]) and roads[ends[0]].has(ends[1])


func _add_road(a: Vector2i, b: Vector2i) -> void:
	for pair in [[a, b], [b, a]]:
		if not roads.has(pair[0]):
			roads[pair[0]] = []
		if not roads[pair[0]].has(pair[1]):
			roads[pair[0]].append(pair[1])


func _build_roads() -> void:
	var beside := [Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(0, 1)]
	for k in cells:
		for side in 4:
			if _wants_roads(k) or _wants_roads(k + beside[side]):
				var ends := _side_ends(k, side)
				_add_road(ends[0], ends[1])
	# The map's own "roads": runs of junctions, joined by straight lines along the grid.
	for run in map.get("roads", []):
		for n in run.size() - 1:
			var at := Vector2i(int(run[n][0]), int(run[n][1]))
			var to := Vector2i(int(run[n + 1][0]), int(run[n + 1][1]))
			if at.x != to.x and at.y != to.y:
				push_warning("City: a road from %s to %s is not straight along the grid; skipped." % [at, to])
				continue
			while at != to:
				var next := at + Vector2i(signi(to.x - at.x), signi(to.y - at.y))
				_add_road(at, next)
				at = next
	# The map's "main_roads": the same kind of runs. They are roads too, and they outrank the rest.
	_ranks.clear()
	for entry in map.get("main_roads", []):
		var run: Array = entry.get("run", []) if entry is Dictionary else entry
		var rank := maxi(1, int(entry.get("rank", 1))) if entry is Dictionary else 1
		var speed := float(entry.get("speed", 0.0)) if entry is Dictionary else 0.0
		for n in run.size() - 1:
			var at := Vector2i(int(run[n][0]), int(run[n][1]))
			var to := Vector2i(int(run[n + 1][0]), int(run[n + 1][1]))
			if at.x != to.x and at.y != to.y:
				push_warning("City: a main road from %s to %s is not straight along the grid; skipped." % [at, to])
				continue
			while at != to:
				var next := at + Vector2i(signi(to.x - at.x), signi(to.y - at.y))
				_add_road(at, next)
				_ranks[_road_key(at, next)] = {"rank": rank, "speed": speed}
				at = next
	# The map's "ways": roads that lie anywhere. Their junctions join the rest (core/ways.gd).
	ways = Ways.new()
	ways.setup(self, map.get("ways", []))
	for fault in ways.faults:
		push_warning("City: ways: %s." % fault)
	districts = Districts.new()
	districts.fault_younger = "--districtlook-fault" in OS.get_cmdline_user_args()
	districts.setup(map.get("districts", {}), Mods.data_by_id("districts"), cell_size, func(n: String) -> bool: return not ways.look_of(n).is_empty())
	for fault in districts.faults:
		push_warning("City: districts: %s." % fault)
	# Traffic lights where main roads meet, if the map wants them.
	signals.clear()
	signal_ways.clear()
	var lights = map.get("traffic_lights")
	if lights is Dictionary:
		if lights.get("main_roads", true):
			for j: Vector2i in roads:
				var main_arms := 0
				for n: Vector2i in roads[j]:
					if road_rank(n, j) > 0:
						main_arms += 1
					if is_way(n, j):
						main_arms = -99          # (lights stand square to the grid and show by north-south or east-west: none where a way comes in. There traffic gives way by rank: line_at says "give_way" to the lesser road)
				if main_arms >= 3:
					signals[j] = posmod(j.x + j.y, 2) == 1
		var six: Array = six_arm_corners()
		if lights.get("six_arms", true):          # (a six-arm corner: lights of three phases, the way's arms first)
			for j: Vector2i in six:
				signals[j] = false
				signal_ways[j] = true
		for at in lights.get("also", []):
			var j := Vector2i(int(at[0]), int(at[1]))
			if six.has(j):
				signals[j] = false
				signal_ways[j] = true
			elif roads.get(j, []).size() >= 3:
				signals[j] = posmod(j.x + j.y, 2) == 1
		for at in lights.get("not", []):
			signals.erase(Vector2i(int(at[0]), int(at[1])))
			signal_ways.erase(Vector2i(int(at[0]), int(at[1])))
	# Where each light stands: beside the stop line, on the driver's own side of the road.
	signal_posts.clear()
	for j: Vector2i in signals:
		var mid := corner_pos(j) * Vector3(1, 0, 1)
		for n: Vector2i in arms(j):
			if not roads.get(n, []).has(j):
				continue                         # (a one-way stretch out of j: no traffic comes in along it)
			var going := ((corner_pos(j) - corner_pos(n)) * Vector3(1, 0, 1)).normalized()
			var back := STOP_LINE_AT + 0.4
			var aside := ROAD_HALF + 1.0
			var w = way_of(n, j)
			if w != null:                        # (a way: its own width)
				aside = float(w["width"]) * 0.5 + 1.0
			var spot := mid - going * back + going.cross(Vector3.UP) * aside
			while back < 60.0 and _in_other_road(j, n, spot):
				back += 1.0                      # (where a way crosses, a post by the stop line would stand in its lanes: back along the arm until it is clear)
				spot = mid - going * back + going.cross(Vector3.UP) * aside
			signal_posts.append([j, n, spot, going])
	ways.junction_records()                  # the junctions' records, which the ways are drawn from (core/junctions.gd; needs the lights above)
	# N9: at a junction the ways draw, its lights stand in its "signal" slots, not where the search
	# above put them: level with the middle of the waiting line, 0.65 m behind the kerb's face,
	# on its pavement's top (the fifth entry: metres above the land).
	if ways.junctions != null and ways.slot_lamps:
		var kept: Array = []
		for post: Array in signal_posts:
			if not ways.junctions.records.get(post[0], {}).get("drawn", false):
				kept.append(post)
		for j: Vector2i in signals:
			var rec: Dictionary = ways.junctions.records.get(j, {})
			if not rec.get("drawn", false):
				continue
			for s: Dictionary in rec["slots"]:
				if s["what"] != "signal":
					continue
				var a: Dictionary = rec["arms"][s["arm"]]
				var lift: float = ways.LIFT + float(a["kerb_h"]) if float(a["outer"]) > float(a["paved"]) + 0.01 and float(a["kerb_h"]) > 0.0 else 0.0
				var u: Vector2 = a["dir"]
				kept.append([j, a["to"], Vector3(s["at"].x, 0.0, s["at"].y), Vector3(-u.x, 0.0, -u.y), lift])
		signal_posts = kept
	_segments.clear()
	_lines.clear()


## A block's data with every building and thing stood on the ground where it is. (A
## "level" block needs none of this: everything in it stands on its one pad.) Long thin
## things such as fences and hedges are cut into short pieces that step down a slope.
func _on_land(k: Vector2i) -> Dictionary:
	var cell: Dictionary = cell_at(k)
	if cell["level"]:
		return cell["block"]
	if not cell.has("on_land"):
		var o := origin(k)
		var block: Dictionary = cell["block"].duplicate(true)
		var buildings: Array = []
		for b in block.get("buildings", []):
			var p: Array = b.get("pos", [0, 0, 0])
			var size: Array = b.get("size", [10, 4, 10])
			var long := 0 if size[0] >= size[2] else 2
			var pieces := 1
			if not b.get("enterable", false) and not _wants_pad(b) and float(p[1]) <= 0.5 and size[long] > FENCE_PIECE * 1.2:
				pieces = ceili(size[long] / FENCE_PIECE)
			for n in pieces:
				var piece: Dictionary = b if pieces == 1 else b.duplicate(true)
				var at: Array = [p[0], p[1], p[2]]
				if pieces > 1:
					var part: Array = size.duplicate()
					part[long] = size[long] / pieces
					at[long] = p[long] - size[long] * 0.5 + part[long] * (n + 0.5)
					piece["size"] = part
					piece["id"] = "%s_%d" % [b.get("id", "piece"), n]
				at[1] = p[1] + height(o.x + at[0], o.z + at[2]) - o.y
				piece["pos"] = at
				piece["on_pad"] = _wants_pad(b)
				buildings.append(piece)
		block["buildings"] = buildings
		for item in block.get("entities", []):
			var p: Array = item.get("pos", [0, 0, 0])
			item["pos"] = [p[0], p[1] + height(o.x + p[0], o.z + p[2]) - o.y, p[2]]
		cell["on_land"] = block
	return cell["on_land"]


## "scatter" in a block file plants many of one thing at random. The same seed gives the
## same result on every machine, and each cell of the map gets its own arrangement.
##   "scatter": [ { "kind": "tree", "count": 40, "area": [-40, -40, 40, 40], "gap": 4,
##                  "height": [5, 9], "seed": 1, "leaves": ["#3f6b3a", "#4a7a40"],
##                  "clear": [[x, z, radius], [x0, z0, x1, z1], ...],      (circles and rectangles kept empty)
##                  "anywhere": true,                                      (see below; leave it out)
##                  "models": ["models/tree_oak.glb", ...] } ]              (see _plant_trees)
func _scatter(k: Vector2i, root: Node3D) -> void:
	for s in cell_at(k)["block"].get("scatter", []):
		var kind := str(s.get("kind", "tree"))
		if kind == "thing" or kind == "hedge":
			continue                             # street things: stood with the rest of them (see _scattered_things)
		if kind == "land":
			continue                             # what a square of open country is (land_at): its ground's colour
		if kind != "tree":
			push_warning("City: scatter kind '%s' is not known." % s.get("kind"))
			continue
		_plant_trees(k, root, scatter_spots(k, s), s)


## Where one "scatter" entry puts its things in one cell: [[foot, height, turn], ...], with
## foot relative to the cell's origin. Always the same for the same cell and seed.
## Nothing is planted where the block has stood something else: in or against a building,
## a wall or a hedge, on a car or a prop, by a lamp, in a doorway, on ground painted as
## anything but grass (a car park, a drive, a track; a paint entry that is not green but
## can be planted says "plant": true), or out on a pavement that has a road.
## "clear" is for what the block's data cannot show; "anywhere": true turns all of this off.
func scatter_spots(k: Vector2i, s: Dictionary) -> Array:
	if str(s.get("kind", "tree")) != "tree":
		return []
	var by_rule: bool = s.has("where") or s.has("lands")      # (Windows 28: "count" tries, five draws each)
	if by_rule and not _in_lands(s, k):
		return []
	var o := origin(k)
	var taken: Array = [] if s.get("anywhere", false) else _taken(k)
	var rng := RandomNumberGenerator.new()
	rng.seed = (k.x * 73856093) ^ (k.y * 19349663) ^ (int(s.get("seed", 0)) * 83492791)
	var area: Array = s.get("area", [-40, -40, 40, 40])
	var gap := float(s.get("gap", 4.0))
	var tall: Array = s.get("height", [5, 9])
	var spots: Array = []
	for attempt in int(s.get("count", 10)) * (1 if by_rule else 6):
		if spots.size() >= int(s.get("count", 10)):
			break
		var x := rng.randf_range(area[0], area[2])
		var z := rng.randf_range(area[1], area[3])
		var keep := 0.0
		var high := 0.0
		var turn := 0.0
		if by_rule:                              # all five drawn, whether the tree stands or not
			keep = rng.randf()
			high = rng.randf_range(tall[0], tall[1])
			turn = rng.randf() * TAU
		var ok := true
		for c in s.get("clear", []):
			if c.size() >= 4:
				if x > minf(c[0], c[2]) and x < maxf(c[0], c[2]) and z > minf(c[1], c[3]) and z < maxf(c[1], c[3]):
					ok = false
			elif Vector2(x - c[0], z - c[1]).length() < float(c[2]):
				ok = false
		for spot in spots:
			if Vector2(x - spot[0].x, z - spot[0].z).length() < gap:
				ok = false
		for r: Rect2 in taken:
			if r.has_point(Vector2(x, z)):
				ok = false
				break
		if ok and not s.get("anywhere", false) and on_way_strip(k, x, z):
			ok = false
		var y := height(o.x + x, o.z + z)
		if by_rule:
			if ok and y > water_of(k) + 0.3 and keep < where_share(s, k, x, z):
				spots.append([Vector3(x, y - o.y, z), high, turn])
		elif ok and y > water_of(k) + 0.3:
			spots.append([Vector3(x, y - o.y, z), rng.randf_range(tall[0], tall[1]), rng.randf() * TAU])
	return spots


## The parts of a cell where a scatter plants nothing (see scatter_spots), as rectangles
## from the cell's middle. Worked out once for each cell.
func _taken(k: Vector2i) -> Array:
	var cell: Dictionary = cell_at(k)
	if cell.has("taken"):
		return cell["taken"]
	var block: Dictionary = cell["block"]
	var out: Array = []
	for b in block.get("buildings", []):
		var p: Array = b.get("pos", [0, 0, 0])
		var size: Array = b.get("size", [10, 4, 10])
		if float(p[1]) > 3.0:
			continue                             # a canopy: a tree can stand under it
		var room := SCATTER_ROOM if minf(size[0], size[2]) >= 1.0 else SCATTER_ROOM * 0.75
		out.append(Rect2(p[0] - size[0] * 0.5, p[2] - size[2] * 0.5, size[0], size[2]).grow(room))
		if b.get("enterable", false):
			for w in MapBuilder._walls(Vector3(size[0], 0, size[2])):
				for op in b.get("openings", []):
					if str(op.get("wall", "south")) != w["name"] or float(op.get("sill", 0.0)) > 0.3:
						continue
					var way: Vector3 = (w["at"] as Vector3).normalized()
					var mid: Vector3 = Vector3(p[0], 0, p[2]) + w["at"] + (w["along"] as Vector3) * float(op.get("center", 0)) + way * SCATTER_DOOR * 0.5
					var half := float(op.get("width", 1.4)) * 0.5 + SCATTER_ROOM
					var span := Vector2(half, SCATTER_DOOR * 0.5) if absf(way.z) > 0.5 else Vector2(SCATTER_DOOR * 0.5, half)
					out.append(Rect2(Vector2(mid.x, mid.z) - span, span * 2.0))
	for e in block.get("entities", []):
		var p: Array = e.get("pos", [0, 0, 0])
		var def: Dictionary = Mods.defs.get(str(e.get("id", "")), {})
		var reach := 3.0 if def.has("body") else 1.2      # a vehicle, or a prop
		if def.get("size") is Array:
			reach = maxf(reach, maxf(float(def["size"][0]), float(def["size"][2])) * 0.5 + 0.6)
		out.append(Rect2(p[0] - reach, p[2] - reach, reach * 2.0, reach * 2.0))
	for p in block.get("lamps", []):
		out.append(Rect2(p[0] - 1.0, p[1] - 1.0, 2.0, 2.0))
	if block.get("street_things", []) is Array:
		for t in block.get("street_things", []):
			if t is Array and t.size() >= 3:
				out.append(Rect2(float(t[1]) - 1.5, float(t[2]) - 1.5, 3.0, 3.0))
	for q in block.get("paint", []):
		var c := _rgb(q.get("color", "#808080"))
		if q.get("plant", c.g > maxf(c.r, c.b) * 1.08):
			continue                             # grass, or paint that says "plant": true (peat, a crop)
		var p: Array = q.get("pos", [0, 0, 0])
		var size: Array = q.get("size", [1, 0, 1])
		out.append(Rect2(p[0] - size[0] * 0.5, p[2] - size[2] * 0.5, size[0], size[2]).grow(0.3))
	var edge := cell_size * 0.5 - ROAD_HALF - (BACK_LINE + 0.6)      # the pavement, from its back line out
	var far := cell_size                                             # (well past the cell)
	for side in 4:
		if not _side_has_road(k, side):
			continue
		match side:
			0: out.append(Rect2(-far, -far, far - edge, far * 2.0))
			1: out.append(Rect2(edge, -far, far - edge, far * 2.0))
			2: out.append(Rect2(-far, -far, far * 2.0, far - edge))
			3: out.append(Rect2(-far, edge, far * 2.0, far - edge))
	cell["taken"] = out
	return out


## Is a place (from the cell's middle) on or beside a way (see core/ways.gd), so that a
## scatter plants nothing there? "Beside" is within half the way's width plus WAY_ROOM of
## its middle line, decks included (a tree would stand up through the bridge). The ways
## of the eight squares round this one count too: a way often runs along a square's edge,
## and a scatter's "area" can reach past it. Worked out once for each cell.
## J6 (Ada's junction rule, Iteration 135; Iteration 162): a block's things are kept out of a
## way's `outer + KEEP_OFF_WAY` (its lanes, shoulder, kerb and pavement, and half a metre more),
## where that reaches further than WAY_ROOM past its strip: the scatter's trees and hedges, the
## block's ring of lamps and lot lamps (lamp_spots), the street mix and the roadside runs
## (street_things). `keep_off_ways` false is the rule switched off (tools/tighten.gd's made fault).
func on_way_strip(k: Vector2i, x: float, z: float) -> bool:
	var p := Vector2(x, z)
	for band: Array in _way_bands(k):
		if p.distance_to(Geometry2D.get_closest_point_to_segment(p, band[0], band[1])) < (band[3] if keep_off_ways else band[2]):
			return true
	return false


## Is a place (from square k's middle) one J6 keeps a block's lamps and street things off?
## Never with the rule off (they stand where they did before it).
func kept_off_way(k: Vector2i, x: float, z: float) -> bool:
	if not keep_off_ways:
		return false
	if on_way_strip(k, x, z):
		return true
	return ways != null and ways.in_drawn_ground(Vector3(k.x * cell_size + x, 0.0, k.y * cell_size + z))      # N9's keep-out: a drawn junction's ground and half a metre more; its slots stand its things


## The middle lines of the ways near a cell, from its middle, as [a, b, reach, keep out]
## (see on_way_strip): reach is half the width and WAY_ROOM; keep out is J6's, the larger.
func _way_bands(k: Vector2i) -> Array:
	var cell: Dictionary = cell_at(k)
	if cell.has("taken_ways"):
		return cell["taken_ways"]
	var out: Array = []
	if ways != null:
		var mid := Vector2(k.x * cell_size, k.y * cell_size)
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				for st: Dictionary in ways.strips(k + Vector2i(dx, dz)):
					var line: PackedVector3Array = st["line"]
					var half := float(st["width"]) * 0.5
					out.append([Vector2(line[0].x, line[0].z) - mid, Vector2(line[1].x, line[1].z) - mid, half + WAY_ROOM, half + maxf(WAY_ROOM, ways.outside(str(st["kind"])) + KEEP_OFF_WAY)])
	cell["taken_ways"] = out
	return out


## Is a place in the world on a way nobody walks on (a motorway or a ramp: NO_FOOT_KINDS,
## or the map's "no_foot_kinds"), out to FOOT_ROOM past its lanes, and at its height? A
## street bridge over a motorway, and the land under a motorway's deck, are not on it:
## that is where people cross. People are never put there, nor walk onto it (core/npc.gd,
## pavement_loops(), mods/base/scripts/ambient.gd).
func no_foot(p: Vector3) -> bool:
	if not foot_guard:
		return false
	var q := Vector2(p.x, p.z)
	for band: Array in _foot_bands(cell_of(p)):
		var a: Vector2 = band[0]
		var b: Vector2 = band[1]
		var c := Geometry2D.get_closest_point_to_segment(q, a, b)
		if q.distance_to(c) >= band[2]:
			continue
		var t := 0.0 if a.distance_squared_to(b) < 0.0001 else a.distance_to(c) / a.distance_to(b)
		var road: float = lerpf(band[3], band[4], t) if band[5] else height(c.x, c.y)
		if absf(p.y - road) < FOOT_HEIGHT:
			return true
	return false


## The no-foot ways near a cell (its own and the eight round it), in the world, as
## [a, b, reach, height at a, height at b, deck]. Worked out once for each cell.
func _foot_bands(k: Vector2i) -> Array:
	var cell: Dictionary = cell_at(k)
	if cell.has("foot_ways"):
		return cell["foot_ways"]
	var out: Array = []
	if ways != null:
		var kinds: Array = map.get("no_foot_kinds", NO_FOOT_KINDS)
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				for st: Dictionary in ways.strips(k + Vector2i(dx, dz)):
					if not kinds.has(str(st["kind"])):
						continue
					var line: PackedVector3Array = st["line"]
					out.append([Vector2(line[0].x, line[0].z), Vector2(line[1].x, line[1].z), float(st["width"]) * 0.5 + FOOT_ROOM, line[0].y, line[1].y, bool(st["deck"])])
	cell["foot_ways"] = out
	return out


## The nearest place off the no-foot way a place is on (a metre past its reach, flat), or
## the place itself when it is on none: where somebody put out of a car there walks to.
func foot_way_out(p: Vector3) -> Vector3:
	var q := Vector2(p.x, p.z)
	for band: Array in _foot_bands(cell_of(p)):
		var a: Vector2 = band[0]
		var b: Vector2 = band[1]
		var reach: float = band[2]
		var c := Geometry2D.get_closest_point_to_segment(q, a, b)
		var off := q - c
		if off.length() >= reach:
			continue
		if off.length() < 0.01:
			off = (b - a).orthogonal()
		var out := c + off.normalized() * (reach + 1.0)
		return Vector3(out.x, p.y, out.y)
	return p


## Does a walk from a to b (on the ground) touch a no-foot way anywhere? Looked at every
## metre or so.
func no_foot_between(a: Vector3, b: Vector3) -> bool:
	var n := maxi(1, ceili(a.distance_to(b)))
	for i in n + 1:
		var p := a.lerp(b, float(i) / n)
		if no_foot(Vector3(p.x, height(p.x, p.z), p.z)):
			return true
	return false


## The full path of a model named in a block or map file. "mod:file" looks in that mod;
## anything else is looked for in `dir` (the folder of the mod the block came from).
func model_path(ref: String, dir: String) -> String:
	var mod := Mods.dir_of(ref.get_slice(":", 0)) if ref.contains(":") else ""
	return mod.path_join(ref.get_slice(":", 1)) if mod != "" else dir.path_join(ref)


## A model flattened for drawing in batches (see batch.gd). Made once and kept; null if
## the file is missing.
func flat_model(path: String, o: Dictionary = {}) -> ArrayMesh:
	if not _flat.has(path):
		var model: Node3D = Mods.model(path)
		_flat[path] = Batch.flatten(model, o)
		if model:
			model.free()
		else:
			push_warning("City: model '%s' not found; a plain stand-in is drawn." % path)
	return _flat[path]


## The kinds of tree one "scatter" entry plants: [{path, leaves, width}, ...]. Tree number
## n is kind n % size on every machine, so everyone (and the far view) sees the same wood.
func tree_kinds(k: Vector2i, s: Dictionary) -> Array:
	var dir := str(cell_at(k)["block"].get("mod_dir", Mods.dir_of("base")))
	var kinds: Array = []
	var models: Array = s.get("models", map.get("tree_models", TREE_MODELS))
	for m in (models if not models.is_empty() else TREE_MODELS):
		var d: Dictionary = m if m is Dictionary else {"model": m}
		kinds.append({
			"path": model_path(str(d.get("model", "")), dir),
			"leaves": d.get("leaves", s.get("leaves", ["#3f6b3a", "#4a7a40", "#356034"])),
			"width": float(d.get("width", 1.0)),
		})
	return kinds


## The leaf colour of tree number n of a scatter.
func tree_tint(kinds: Array, n: int) -> Color:
	var leaves: Array = kinds[n % kinds.size()]["leaves"]
	@warning_ignore("integer_division")
	return Color.from_string(str(leaves[(n / kinds.size()) % leaves.size()]), Color.DARK_GREEN)


## Trees. Each is one of the scatter's models, scaled to the tree's height, turned its own
## way, a little fatter or thinner than the next, and given its own leaf colour. All the
## trees of one kind in a block are a single draw. Trunks are solid.
##   "models": ["models/tree_oak.glb",
##              {"model": "base:models/tree_pine.glb", "leaves": ["#27503a"], "width": 1.1}]
## A model is built at any height (the game scales it), with its foot at 0 and material
## roles "bark", "leaves" and "leaves_dark"; the two leaf roles take the tree's colour.
func _plant_trees(k: Vector2i, root: Node3D, spots: Array, s: Dictionary) -> void:
	if spots.is_empty():
		return
	var body := StaticBody3D.new()
	var group_no := 1                    # a block with several scatters has "Trees", "Trees2", ... (two children of one name would have the second renamed to nothing readable)
	while root.has_node("Trees" if group_no == 1 else "Trees%d" % group_no):
		group_no += 1
	body.name = "Trees" if group_no == 1 else "Trees%d" % group_no
	root.add_child(body)
	var kinds := tree_kinds(k, s)
	var batches: Array = []              # per kind: [transforms, leaf colours]
	for kind in kinds:
		batches.append([[], []])
	var plain: Array = []                # trees whose model is missing
	for n in spots.size():
		var foot: Vector3 = spots[n][0]
		var h: float = spots[n][1]
		var kind: Dictionary = kinds[n % kinds.size()]
		var mesh := flat_model(kind["path"], TREE_FLAT)
		_trunk(body, foot, h)
		if mesh == null:
			plain.append(spots[n])
			continue
		var grow: float = h / mesh.get_aabb().end.y
		var wide: float = grow * kind["width"] * (0.86 + 0.28 * fposmod(sin(n * 12.9898 + h) * 43758.5453, 1.0))
		batches[n % kinds.size()][0].append(Transform3D(Basis(Vector3.UP, spots[n][2]).scaled(Vector3(wide, grow, wide)), foot))
		batches[n % kinds.size()][1].append(tree_tint(kinds, n))
	for i in kinds.size():
		if batches[i][0].is_empty():
			continue
		var mmi := Batch.many(flat_model(kinds[i]["path"], TREE_FLAT), batches[i][0], batches[i][1])
		mmi.name = "Kind%d" % i
		body.add_child(mmi)
	if not plain.is_empty():
		_plain_trees(body, plain, s)


## The part of a tree you can walk into.
func _trunk(body: Node3D, foot: Vector3, h: float) -> void:
	var trunk_h := h * 0.42
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.4, trunk_h + 0.6, 0.4)
	cs.shape = bs
	cs.position = foot + Vector3.UP * (trunk_h * 0.5 - 0.3)
	body.add_child(cs)


## Trees as three boxes each, for when a tree model cannot be found.
func _plain_trees(body: Node3D, spots: Array, s: Dictionary) -> void:
	var box := BoxMesh.new()
	var leaves: Array = s.get("leaves", ["#3f6b3a", "#4a7a40", "#356034"])
	var groups: Array = [[]]             # [0] trunks, then one list per leaf colour
	for c in leaves:
		groups.append([])
	for n in spots.size():
		var foot: Vector3 = spots[n][0]
		var h: float = spots[n][1]
		var turn := Basis(Vector3.UP, spots[n][2])
		var trunk_h := h * 0.42
		groups[0].append(Transform3D(turn.scaled(Vector3(0.34, trunk_h + 0.6, 0.34)), foot + Vector3.UP * (trunk_h * 0.5 - 0.3)))
		var w := h * 0.48
		var shade: Array = groups[1 + n % leaves.size()]
		shade.append(Transform3D(turn.scaled(Vector3(w, h * 0.36, w)), foot + Vector3.UP * (trunk_h + h * 0.16)))
		shade.append(Transform3D(Basis(Vector3.UP, spots[n][2] + 0.7).scaled(Vector3(w * 0.62, h * 0.3, w * 0.62)), foot + Vector3.UP * (trunk_h + h * 0.45)))
	for g in groups.size():
		var list: Array = groups[g]
		if list.is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = box
		mm.instance_count = list.size()
		for i in list.size():
			mm.set_instance_transform(i, list[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.material_override = MapBuilder._mat(s.get("trunk", "#5b4632") if g == 0 else leaves[g - 1])
		body.add_child(mmi)


## The sea and its bed: an endless floor under everything, so nothing ever falls out of the world.
func _build_sea() -> void:
	var body := StaticBody3D.new()
	body.name = "Seabed"
	body.position.y = seabed
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	body.add_child(shape)
	# The sea reaches 2.5 km past the map on every side, wherever the map is and however big.
	var sea_lo := Vector2(lo)
	var sea_hi := Vector2(hi)
	var sea_mid := (sea_lo + sea_hi) * 0.5 * cell_size
	var bed := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = (sea_hi - sea_lo + Vector2.ONE) * cell_size + Vector2(5000, 5000)
	bed.mesh = plane
	bed.position = Vector3(sea_mid.x, -0.05, sea_mid.y)
	bed.material_override = Look.mat(map.get("seabed_color", "#3d4a44"), {"snap": false})
	body.add_child(bed)
	add_child(body)
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = plane
	water.position = Vector3(sea_mid.x, water_level, sea_mid.y)
	var water_color := Color.from_string(str(map.get("water_color", "#2a5f7acc")), Color(0.16, 0.37, 0.48, 0.8))
	water.material_override = Look.mat(water_color, {"rough": 0.08, "metal": 0.2, "snap": false})
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)
	var underside := MeshInstance3D.new()       # the same surface seen from below, for a swimmer who has dived
	underside.name = "WaterUnderside"
	underside.mesh = plane
	underside.position = Vector3(sea_mid.x, water_level - 0.01, sea_mid.y)
	underside.rotation.x = PI
	underside.material_override = water.material_override
	underside.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(underside)
	# Water above the sea: one flat sheet over each one's cells, seen from above and below.
	for n in waters.size():
		var level := float(waters[n].get("level", water_level))
		var verts := PackedVector3Array()
		var half := cell_size * 0.5
		for c in waters[n].get("cells", []):
			var mid := Vector3(float(c[0]) * cell_size, level, float(c[1]) * cell_size)
			var a := mid + Vector3(-half, 0, -half)
			var b := mid + Vector3(half, 0, -half)
			var d := mid + Vector3(half, 0, half)
			var e := mid + Vector3(-half, 0, half)
			verts.append_array([a, b, d, a, d, e, a + Vector3(0, -0.01, 0), d + Vector3(0, -0.01, 0), b + Vector3(0, -0.01, 0), a + Vector3(0, -0.01, 0), e + Vector3(0, -0.01, 0), d + Vector3(0, -0.01, 0)])
		if verts.is_empty():
			continue
		var normals := PackedVector3Array()
		for v in verts.size():
			normals.append(Vector3.UP if v % 12 < 6 else Vector3.DOWN)
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_NORMAL] = normals
		var sheet := ArrayMesh.new()
		sheet.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var still := MeshInstance3D.new()
		still.name = "Water%d" % (n + 2)
		still.mesh = sheet
		still.material_override = Look.mat(Color.from_string(str(waters[n].get("color", "")), water_color), {"rough": 0.08, "metal": 0.2, "snap": false})
		still.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		still.set_meta("water", str(waters[n].get("name", "")))
		add_child(still)


## Open country seen from far off: the land as one plain sheet, a flat piece for each
## square, from the map's heights alone, in the country block's ground colour. Nothing in
## it is solid. A square's piece is left out while its real ground is built (_far_show).
## This is a stand-in so that the land does not end where the built ground does; what
## far-off country should look like is a look, and can replace it.
func _build_far_country() -> void:
	if not has_country or not map.get("far_view", true):
		return
	var began := Time.get_ticks_msec()
	var wide := _ext_hi.x - _ext_lo.x + 1
	var deep := _ext_hi.y - _ext_lo.y + 1
	_built_mask = Image.create_empty(wide, deep, false, Image.FORMAT_R8)
	_built_tex = ImageTexture.create_from_image(_built_mask)
	var shader := Shader.new()
	shader.code = FAR_COUNTRY_SHADER
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("built", _built_tex)
	mat.set_shader_parameter("box", Vector4((_ext_lo.x - 0.5) * cell_size, (_ext_lo.y - 0.5) * cell_size, 1.0 / (wide * cell_size), 1.0 / (deep * cell_size)))
	var land := _rgb(country.get("ground_color", map.get("lot_color", "#77736b")))
	var sand := _rgb(map.get("sand_color", "#b9ad86"))
	var holder := Node3D.new()
	holder.name = "FarCountry"
	add_child(holder)
	var squares := 0
	var lands_shown := 0
	for tj in range(_ext_lo.y, _ext_hi.y + 1, FAR_COUNTRY_TILE):
		for ti in range(_ext_lo.x, _ext_hi.x + 1, FAR_COUNTRY_TILE):
			var verts := PackedVector3Array()
			var normals := PackedVector3Array()
			var colours := PackedColorArray()
			var indices := PackedInt32Array()
			for j in range(tj, mini(tj + FAR_COUNTRY_TILE, _ext_hi.y + 1)):
				for i in range(ti, mini(ti + FAR_COUNTRY_TILE, _ext_hi.x + 1)):
					var k := Vector2i(i, j)
					if cells.has(k):
						continue                 # a listed block has a stand-in of its own (far_view.gd)
					var a: float = corner_h.get(k, seabed)
					var b: float = corner_h.get(k + Vector2i(1, 0), seabed)
					var c: float = corner_h.get(k + Vector2i(1, 1), seabed)
					var d: float = corner_h.get(k + Vector2i(0, 1), seabed)
					if maxf(maxf(a, b), maxf(c, d)) <= seabed + 0.01:
						continue                 # the seabed itself
					var x0 := (i - 0.5) * cell_size
					var z0 := (j - 0.5) * cell_size
					var first := verts.size()
					verts.append(Vector3(x0, a, z0))
					verts.append(Vector3(x0 + cell_size, b, z0))
					verts.append(Vector3(x0 + cell_size, c, z0 + cell_size))
					verts.append(Vector3(x0, d, z0 + cell_size))
					var up := Vector3(0.0, d - a, cell_size).cross(Vector3(cell_size, b - a, 0.0)).normalized()
					var wet := water_of(k)
					var own := land_color(k, land)      # (its field, wood or moor, when the country has land by rule)
					if own != land:
						lands_shown += 1
					for y: float in [a, b, c, d]:
						normals.append(up)
						# colours stored in a mesh are read as light, not as paint (as far_view.gd does): unconverted, the sheet is paler than the ground it stands for
						colours.append((sand.darkened(clampf((wet - y) / 4.0, 0.0, 1.0) * 0.5) if y < wet + 1.2 else own).srgb_to_linear())
					indices.append_array([first, first + 1, first + 2, first, first + 2, first + 3])
					squares += 1
			if verts.is_empty():
				continue
			var arrays: Array = []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = verts
			arrays[Mesh.ARRAY_NORMAL] = normals
			arrays[Mesh.ARRAY_COLOR] = colours
			arrays[Mesh.ARRAY_INDEX] = indices
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			var piece := MeshInstance3D.new()
			piece.name = "Far_%d_%d" % [ti, tj]
			piece.mesh = mesh
			piece.material_override = mat
			piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			holder.add_child(piece)
	stats["far_country_ms"] = Time.get_ticks_msec() - began
	stats["far_country_squares"] = squares
	stats["far_country_lands"] = lands_shown      # squares drawn in their land's own colour


## Heights over one cell (plus `extra` squares past each edge), relative to the cell's pad.
## Returns [points_per_side, PackedFloat32Array].
func _height_grid(k: Vector2i, extra: int) -> Array:
	# Worked out once, at the widest anything asks for, and kept: the mesh, the surface
	# you stand on and the route-finding all read the same numbers.
	var widest := 3
	var cell: Dictionary = cell_at(k)
	var wide := int(cell_size / STEP) + 1 + widest * 2
	if not cell.has("heights"):
		var all := PackedFloat32Array()
		all.resize(wide * wide)
		cell["heights"] = _height_rows(k, all, wide, 0, wide)
		cell.erase("heights_half")
	var kept: PackedFloat32Array = cell["heights"]
	if extra == widest:
		return [wide, kept]
	var n := int(cell_size / STEP) + 1 + extra * 2
	var skip := widest - extra
	var out := PackedFloat32Array()
	out.resize(n * n)
	for j in n:
		for i in n:
			out[j * n + i] = kept[(j + skip) * wide + i + skip]
	return [n, out]


## Rows `from` up to `to` of a cell's heights (see _height_grid, whose widest grid this fills).
func _height_rows(k: Vector2i, all: PackedFloat32Array, wide: int, from: int, to: int) -> PackedFloat32Array:
	var widest := (wide - int(cell_size / STEP) - 1) >> 1
	var base: float = cell_at(k)["pad"]
	var x0 := k.x * cell_size - cell_size * 0.5 - widest * STEP
	var z0 := k.y * cell_size - cell_size * 0.5 - widest * STEP
	for j in range(from, to):
		for i in wide:
			all[j * wide + i] = height(x0 + i * STEP, z0 + j * STEP) - base
	return all


## The shape of a cell's land is the longest piece of building it, so the piece-by-piece
## builder works it out in two halves. (Anything that asks in between works it all out at once.)
func _heights_half(k: Vector2i, second: bool) -> void:
	var cell: Dictionary = cell_at(k)
	if cell.has("heights"):
		return
	var wide := int(cell_size / STEP) + 1 + 6
	if not second:
		var fresh := PackedFloat32Array()
		fresh.resize(wide * wide)
		cell["heights_half"] = _height_rows(k, fresh, wide, 0, wide >> 1)
	elif cell.has("heights_half"):
		cell["heights"] = _height_rows(k, cell["heights_half"], wide, wide >> 1, wide)
		cell.erase("heights_half")


# --- a square's heights on another thread (item 23; Ada's design, Iteration 135, Part 1, 8) ---
# How the height caches are made safe to share: they are not shared. The job is handed copies.
# On the main thread, _heights_snap first makes every cache the heights of the square and its
# eight neighbours are read from (the open country's entries, "rough_at", "pads", the ways'
# grids and their stretches' heights), then copies what is read into a dictionary of its own:
# new dictionaries for the entries, duplicated arrays for the pads and grids, its own noise.
# Packed arrays inside are shared until written, and the job holds a reference to each from
# before it starts, so a write on the main thread copies (Godot's copy on write, its reference
# counts atomic) and never changes what the job reads. The job (_heights_job, static) reads
# only the copies and writes only into its own dictionary; the main thread reads that only
# after WorkerThreadPool says the task is done. The ground's mesh and its solid piece are made
# from the result on the main thread as before, and a square under somebody waits for its
# heights rather than being built without them (_heights_waiting).

## The first heights piece: the copies made and the job begun (or nothing, if the heights are
## known or a job for this square is already out: a square taken down and begun again picks
## up the job of the first time, whose answer is the same).
func _heights_start(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	if cell.has("heights") or _heights_jobs.has(k):
		return
	if heights_on_main:
		_heights_half(k, false)
		return
	var job := _heights_snap(k)
	_heights_jobs[k] = {"task": WorkerThreadPool.add_task(_heights_job.bind(job), false, "heights %s" % k), "job": job}
	stats["heights_jobs"] = int(stats.get("heights_jobs", 0)) + 1


## The second: the job's answer taken (waiting for it only when nothing else may go first:
## _load, a whole square at once; _work_one leaves a square whose job is out for the next frame).
func _heights_finish(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	if heights_on_main:
		_heights_half(k, true)
		return
	_heights_reap(k, true)
	if not cell.has("heights"):
		_height_grid(k, 3)               # (no job: the square was begun before a job could be had; not expected)
		stats["heights_on_main"] = int(stats.get("heights_on_main", 0)) + 1


## Is square k waiting for its heights: its job out and not done, or its heights not begun
## while STREAM.heights_jobs are out already? (_work_one goes on to another piece of work.)
func _heights_waiting(k: Vector2i) -> bool:
	var t = _heights_jobs.get(k)
	if t != null:
		return not WorkerThreadPool.is_task_completed(int(t["task"]))
	if heights_on_main or _heights_jobs.size() < int(stream["heights_jobs"]):
		return false
	var cell: Dictionary = cell_at(k)
	return not cell.has("heights") and (not cell.has("building") or int(cell["building"]["stage"]) == 0)


## --- A square's models, read on another thread the first time (item 38) ---
# The first time a square needs a model file (a block scene's, a tree's, a lamp's, one of its
# things'), reading it from the disk on the main thread cost a frame of 49 to 78 ms (Iteration
# 158: base:bunk, base:toilet). So when a square is begun (its "heights" piece) every model it
# will draw is asked for (Mods.model_request, BlockScene.request: GLTF files read by
# WorkerThreadPool, block scenes by Godot's threaded resource loading), and its "ground" piece
# is not begun until they are all back: the square waits, hidden, as it does for its heights,
# and the frame goes on with other work. Its things wait in the same way before they are made
# (_wake_models). A square wanted at once (_load) does not wait: Mods.model and
# BlockScene.pieces wait for what is still out. A file the other thread could not read is read
# again on the main thread and counted (Mods.model_stats "fallback").

## The model files square k's building and things will need that are not read yet; each one
## asked for on another thread.
func _models_want(k: Vector2i) -> Array:
	var cell: Dictionary = cell_at(k)
	var block: Dictionary = cell["block"]
	BlockScene.request(block)
	var paths: Array = []
	var dir := str(map.get("mod_dir", Mods.dir_of("base")))
	if map.get("street_lamps", true):        # (as _street_lamps decides)
		if block.get("pavement_ring", true):
			paths.append(model_path(str(map.get("lamp_model", "base:models/lamp_post.glb")), dir))
		if not block.get("lamps", []).is_empty():
			paths.append(model_path(str(map.get("lot_lamp_model", "base:models/lamp_lot.glb")), dir))
	if ways != null and ways.in_cell.has(k):  # the lamps along the ways that cross it (core/ways.gd, build)
		var kinds := {}
		for s: int in ways.in_cell[k]:
			kinds[str(ways.list[ways.seg_way[s]]["kind"])] = true
		for kind: String in kinds:
			for spec in ways.look_of(kind).get("lamps", []):
				if spec is Dictionary and str(spec.get("model", "")) != "":
					paths.append(model_path(str(spec["model"]), dir))
	for s in block.get("scatter", []):
		if str(s.get("kind", "tree")) == "tree":
			for kind: Dictionary in tree_kinds(k, s):
				paths.append(kind["path"])
	var ids: Array = []
	for e in block.get("entities", []):
		ids.append(str(e.get("id", "")))
	for b in block.get("buildings", []):
		if b.get("enterable", false):
			for e in b.get("interior", []):
				ids.append(str(e.get("id", "")))
	paths.append_array(_thing_models(ids))
	var out: Array = []
	for p: String in paths:
		if not _flat.has(p) and not out.has(p):
			Mods.model_request(p)
			out.append(p)
	return out


## The model files of the things with these ids (their definitions' "model").
func _thing_models(ids: Array) -> Array:
	var out: Array = []
	for id in ids:
		var def: Dictionary = Mods.defs.get(str(id), {})
		var p := ""
		var m := str(def.get("model", ""))
		if m.get_extension().to_lower() in ["glb", "gltf"]:
			p = str(def.get("mod_dir", "")).path_join(m)
		elif def.has("figure"):              # a vehicle wears a figure (core/figure.gd, build)
			var fid := str(def["figure"])
			var fig: Dictionary = Mods.data("figures").get(fid, {})
			if fig.has("model"):
				p = Mods.dir_of(fid.get_slice(":", 0)).path_join(str(fig["model"]))
		if p != "" and not out.has(p):
			out.append(p)
	return out


## Is square k's building waiting for its models (about to begin its ground with one still out)?
func _models_waiting(k: Vector2i) -> bool:
	var cell: Dictionary = cell_at(k)
	if not cell.has("building"):
		return false
	var b: Dictionary = cell["building"]
	if int(b["stage"]) != BUILD_PIECES.find("ground"):
		return false
	if not BlockScene.ready(cell["block"]):
		return _model_wait_noted(b)
	for p: String in b.get("models", []):
		if not Mods.model_ready(p):
			return _model_wait_noted(b)
	return false


## Counts a frame a square waited for its models (stats "model_waits": frames; "model_waited": squares).
func _model_wait_noted(w: Dictionary) -> bool:
	stats["model_waits"] = int(stats.get("model_waits", 0)) + 1
	if not w.get("model_waited", false):
		w["model_waited"] = true
		stats["model_waited"] = int(stats.get("model_waited", 0)) + 1
	return true


## Are a waking square's things waiting for their models? (Asked for when they were listed.)
func _wake_models(w: Dictionary) -> bool:
	for p: String in w.get("models", []):
		if not Mods.model_ready(p):
			return _model_wait_noted(w)
	return false


## A finished job's answer kept for its square (if the square is still being built and has
## no heights yet), and the job let go. With `wait`, an unfinished job is waited for.
func _heights_reap(k: Vector2i, wait: bool) -> void:
	var t = _heights_jobs.get(k)
	if t == null:
		return
	var id := int(t["task"])
	if not wait and not WorkerThreadPool.is_task_completed(id):
		return
	var began := Time.get_ticks_usec()
	WorkerThreadPool.wait_for_task_completion(id)
	var waited := (Time.get_ticks_usec() - began) / 1000.0
	if waited > 0.5:
		stats["heights_waited_ms"] = float(stats.get("heights_waited_ms", 0.0)) + waited
		stats["heights_waits"] = int(stats.get("heights_waits", 0)) + 1
	_heights_jobs.erase(k)
	var cell = _have(k)
	var job: Dictionary = t["job"]
	if cell != null and cell.has("building") and not cell.has("heights") and job.has("out"):
		cell["heights"] = job["out"]
		cell.erase("heights_half")
	stats["heights_job_ms"] = float(stats.get("heights_job_ms", 0.0)) + float(job.get("ms", 0.0))


## No job is left running when the city goes (a script function still running on another
## thread as the program quits aborted it on the way out once: see _wake_step).
func _exit_tree() -> void:
	for k: Vector2i in _heights_jobs:
		WorkerThreadPool.wait_for_task_completion(int(_heights_jobs[k]["task"]))
	_heights_jobs.clear()
	if bake:                             # (what --bake did this run: tools say it with --ahead --bake)
		var st: Array = Baked.stamp_stats()
		print("BAKE STREETS: %d read from their files in %.1f ms (slowest %.2f ms, %s); %d kept as built, written in %.1f ms (slowest %.2f ms); %d stale; refused: %s; stamps worked out %d (%.2f ms each, most %.2f), index %s" % [bake_stats["read"], bake_stats["read_ms"], bake_stats["read_most"], bake_stats["read_most_at"], bake_stats["kept"], float(bake_stats.get("keep_ms", 0.0)), float(bake_stats.get("keep_most", 0.0)), bake_stats["stale"], str(bake_stats["refused"]), st[0], float(st[1]) / maxi(1, st[0]), st[2], "trusted" if Baked.index_trusted() else "not trusted"])
		Baked.write_index(self)


## Every finished job taken in (once a frame, from _work).
func _heights_reap_all() -> void:
	for k: Vector2i in _heights_jobs.keys():
		_heights_reap(k, false)


## Copies of everything square k's heights are read from (see the note above), the caches made first.
func _heights_snap(k: Vector2i) -> Dictionary:
	var wide := int(cell_size / STEP) + 1 + 6
	var near := {}
	var segs := {}
	for j in range(-1, 2):
		for i in range(-1, 2):
			var q := k + Vector2i(i, j)
			var cell = cells.get(q)
			if cell == null and has_country:
				cell = cell_at(q)
			var e := {"c": PackedFloat64Array([corner_height(q), corner_height(q + Vector2i(1, 0)), corner_height(q + Vector2i(0, 1)), corner_height(q + Vector2i(1, 1))]),
				"water": water_of(q), "cell": null, "grid": null}
			if cell != null:
				if cell["rough"] > 0.0 and not cell.has("rough_at"):
					_make_rough(q)
				if not cell["level"] and not cell.has("pads"):
					_make_pads(q)
				var own := {"level": cell["level"], "pad": float(cell["pad"]), "rough": float(cell["rough"])}
				if cell.has("rough_at"):
					own["rough_at"] = cell["rough_at"]
				if cell.has("pads"):
					own["pads"] = (cell["pads"] as Array).duplicate()
					own["pad_grid"] = (cell["pad_grid"] as Array).duplicate()
				e["cell"] = own
			if ways != null and ways.near.has(q) and not fault_heights:
				var got: Array = ways.shape_copy(q)
				if not (got[0] as Array).is_empty():
					e["grid"] = got[0]
					segs.merge(got[1])
			near[q] = e
	return {"k": k, "cs": cell_size, "wide": wide, "base": float(cell_at(k)["pad"]), "near": near, "segs": segs, "noise": _noise.duplicate()}


## A square's heights from a job's copies alone: what _height_rows works out on the main
## thread, number for number (tools/heights.gd holds the two the same). Runs on another thread.
static func _heights_job(job: Dictionary) -> void:
	var began := Time.get_ticks_usec()
	var cs: float = job["cs"]
	var k: Vector2i = job["k"]
	var wide: int = job["wide"]
	var base: float = job["base"]
	var near: Dictionary = job["near"]
	var segs: Dictionary = job["segs"]
	var noise: FastNoiseLite = job["noise"]
	var widest := (wide - int(cs / STEP) - 1) >> 1
	var x0 := k.x * cs - cs * 0.5 - widest * STEP
	var z0 := k.y * cs - cs * 0.5 - widest * STEP
	var out := PackedFloat32Array()
	out.resize(wide * wide)
	for j in wide:
		for i in wide:
			var x := x0 + i * STEP
			var z := z0 + j * STEP
			var q := Vector2i(roundi(x / cs), roundi(z / cs))
			var u := x - q.x * cs
			var v := z - q.y * cs
			var e: Dictionary = near[q]
			var c: PackedFloat64Array = e["c"]     # (64-bit, as the city keeps its corners: 32 would not give the same numbers)
			var h := _block_of(cs, u, v, e["cell"], _land_of(cs, q, u, v, c[0], c[1], c[2], c[3], e["cell"], e["water"], noise))
			if e["grid"] != null:
				h = Ways.shape_from(e["grid"], segs, cs, q, q.x * cs + u, q.y * cs + v, h)
			out[j * wide + i] = h - base
	job["out"] = out
	job["ms"] = (Time.get_ticks_usec() - began) / 1000.0


## The ground as loose triangles, in the cell's own coordinates.
func _ground_faces(k: Vector2i, extra: int) -> PackedVector3Array:
	var grid := _height_grid(k, extra)
	var n: int = grid[0]
	var h: PackedFloat32Array = grid[1]
	var start := -cell_size * 0.5 - extra * STEP
	var faces := PackedVector3Array()
	faces.resize((n - 1) * (n - 1) * 6)
	var f := 0
	for j in n - 1:
		for i in n - 1:
			var a := Vector3(start + i * STEP, h[j * n + i], start + j * STEP)
			var b := Vector3(start + (i + 1) * STEP, h[j * n + i + 1], start + j * STEP)
			var c := Vector3(start + (i + 1) * STEP, h[(j + 1) * n + i + 1], start + (j + 1) * STEP)
			var d := Vector3(start + i * STEP, h[(j + 1) * n + i], start + (j + 1) * STEP)
			faces[f] = a
			faces[f + 1] = b
			faces[f + 2] = c
			faces[f + 3] = a
			faces[f + 4] = c
			faces[f + 5] = d
			f += 6
	return faces


## The ground of one cell: what you see, and its painted streets.
func _build_terrain(k: Vector2i, root: Node3D) -> void:
	var cell: Dictionary = cell_at(k)
	var block: Dictionary = cell["block"]
	var grid := _height_grid(k, 1)          # one extra square all round, for smooth shading at the edges
	var n: int = grid[0]
	var h: PackedFloat32Array = grid[1]
	var side := n - 2
	var start := -cell_size * 0.5
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	verts.resize(side * side)
	normals.resize(side * side)
	for j in side:
		for i in side:
			var gi := (j + 1) * n + (i + 1)
			verts[j * side + i] = Vector3(start + i * STEP, h[gi], start + j * STEP)
			normals[j * side + i] = Vector3(h[gi - 1] - h[gi + 1], STEP * 2.0, h[gi - n] - h[gi + n]).normalized()
	# Which corners make which triangle is the same for every block: worked out once.
	if _ground_indices.size() != (side - 1) * (side - 1) * 6:
		_ground_indices.resize((side - 1) * (side - 1) * 6)
		var f := 0
		for j in side - 1:
			for i in side - 1:
				var a := j * side + i
				_ground_indices[f] = a
				_ground_indices[f + 1] = a + 1
				_ground_indices[f + 2] = a + side + 1
				_ground_indices[f + 3] = a
				_ground_indices[f + 4] = a + side + 1
				_ground_indices[f + 5] = a + side
				f += 6
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = _ground_indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)

	var body := StaticBody3D.new()
	body.name = "Ground"
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = _ground_material(k, block)
	body.add_child(mi)
	root.add_child(body)


## ...and what you stand on: the same triangles, made solid. (A piece of its own: see _build_step.)
func _build_ground_solid(k: Vector2i, root: Node3D) -> void:
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(_ground_faces(k, 0))
	var cs := CollisionShape3D.new()
	cs.shape = shape
	root.get_node("Ground").add_child(cs)


## Streets, pavements, centre lines and the block's own paint are drawn by the ground's
## material, so they follow every slope and never flicker.
func _ground_material(k: Vector2i, block: Dictionary) -> ShaderMaterial:
	if _ground_shader == null:
		_ground_shader = Shader.new()
		_ground_shader.code = Look.with_snap(GROUND_SHADER)
	var m := ShaderMaterial.new()
	m.shader = _ground_shader
	var lot: String = block.get("ground_color", map.get("lot_color", "#77736b"))
	m.set_shader_parameter("lot", land_color(k, _rgb(lot)) if is_open_country(k) else _rgb(lot))      # (open country: its land's own colour, if it has one)
	m.set_shader_parameter("verge", _rgb(block.get("verge_color", map.get("verge_color", "#5f6e48"))))
	m.set_shader_parameter("asphalt", _rgb(map.get("road_color", "#3a3a3d")))
	m.set_shader_parameter("pavement", _rgb(map.get("pavement_color", "#8d8d88")))
	m.set_shader_parameter("line", _rgb(map.get("line_color", "#c9b037")))
	m.set_shader_parameter("sand", _rgb(map.get("sand_color", "#b9ad86")))
	m.set_shader_parameter("ring", 1.0 if block.get("pavement_ring", true) else 0.0)
	m.set_shader_parameter("half_size", cell_size * 0.5)
	m.set_shader_parameter("road_half", ROAD_HALF)
	m.set_shader_parameter("lot_half", float(block.get("paint_reach", LOT)))      # ("paint_reach": 50 paints a block to its very edge)
	m.set_shader_parameter("pad_y", float(cell_at(k)["pad"]))
	m.set_shader_parameter("water_y", water_of(k))
	var sides := Vector4()
	for side in 4:
		sides[side] = 1.0 if _side_has_road(k, side) else 0.0
	m.set_shader_parameter("sides", sides)
	var marked := Vector4()
	var beside := [Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(0, 1)]
	for side in 4:
		var other = cells.get(k + beside[side])      # (open country has no pavement, made or not)
		marked[side] = 1.0 if sides[side] > 0.5 and block.get("pavement_ring", true) and other != null and other["block"].get("pavement_ring", true) else 0.0
	m.set_shader_parameter("marked", marked)
	# The lane that arrives along each side (traffic keeps right): west side northbound,
	# east side southbound, north side eastbound, south side westbound.
	var arriving := [[k + Vector2i(0, 1), k], [k + Vector2i(1, 0), k + Vector2i(1, 1)], [k, k + Vector2i(1, 0)], [k + Vector2i(1, 1), k + Vector2i(0, 1)]]
	var stops := Vector4()
	var mains := Vector4()
	for side in 4:
		if sides[side] > 0.5:
			var kind := line_at(arriving[side][0], arriving[side][1])
			stops[side] = 2.0 if kind == "stop" or kind == "light" else (1.0 if kind == "give_way" else 0.0)
			mains[side] = 1.0 if road_rank(arriving[side][0], arriving[side][1]) > 0 else 0.0
	m.set_shader_parameter("stops", stops)
	m.set_shader_parameter("mains", mains)
	var corners := Vector4()
	var which := [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]
	for c in 4:
		corners[c] = 1.0 if roads.has(which[c]) else 0.0
	m.set_shader_parameter("junctions", corners)
	var owned := Vector4()
	if ways != null and ways.junctions != null and ways.junction_paint:
		for c in 4:
			owned[c] = 1.0 if ways.junctions.records.get(which[c], {}).get("drawn", false) else 0.0
	m.set_shader_parameter("owned", owned)
	# The block's "paint": flat coloured rectangles, later ones on top.
	var rects := PackedVector4Array()
	var colours := PackedColorArray()
	for slab in block.get("paint", []):
		if rects.size() >= MAX_PAINT:
			push_warning("City: block '%s' has more than %d paint slabs; the rest are skipped." % [cell_at(k)["block_id"], MAX_PAINT])
			break
		var at: Array = slab.get("pos", [0, 0, 0])
		var size: Array = slab.get("size", [1, 0, 1])
		rects.append(Vector4(at[0], at[2], size[0] * 0.5, size[2] * 0.5))
		colours.append(_rgb(slab.get("color", "#8d8d88")))
	m.set_shader_parameter("rect_count", rects.size())
	rects.resize(MAX_PAINT)
	colours.resize(MAX_PAINT)
	m.set_shader_parameter("rects", rects)
	m.set_shader_parameter("rect_cols", colours)
	return m


func _rgb(c) -> Color:
	return Color.from_string(str(c), Color.GRAY)


const GROUND_SHADER := """
shader_type spatial;
uniform vec3 lot : source_color = vec3(0.45);
uniform vec3 verge : source_color = vec3(0.35, 0.42, 0.28);
uniform vec3 asphalt : source_color = vec3(0.22);
uniform vec3 pavement : source_color = vec3(0.55);
uniform vec3 line : source_color = vec3(0.8, 0.7, 0.2);
uniform vec3 sand : source_color = vec3(0.72, 0.68, 0.52);
uniform vec4 sides;         // is there a street on the west, east, north, south side
uniform vec4 junctions;     // is there a junction at the NW, NE, SW, SE corner
uniform vec4 owned;         // ...one the ways draw (core/ways.gd, N8): it paints its own crossings and lines, so these are left out there
uniform float ring = 1.0;
uniform vec4 marked;        // does that side's street have pavement both sides (so it gets striped crossings)
uniform vec4 stops;         // what is painted across the lane arriving along that side: 0 nothing, 1 a broken give-way line, 2 a stop line
uniform vec4 mains;         // is that side's street a main road (a double line down its middle)
uniform float half_size = 50.0;
uniform float road_half = 7.0;
uniform float lot_half = 39.0;
uniform float pad_y = 0.0;
uniform float water_y = 0.0;
uniform int rect_count = 0;
uniform vec4 rects[40];
uniform vec4 rect_cols[40] : source_color;
varying vec3 lp;

void vertex() {
	lp = VERTEX;
	//@snap
}

void fragment() {
	vec2 p = lp.xz;
	float m = max(abs(p.x), abs(p.y));
	float world_y = lp.y + pad_y;
	vec3 col = verge;
	if (m < lot_half) {
		col = lot;
		for (int i = 0; i < rect_count; i++) {
			vec4 r = rects[i];
			if (abs(p.x - r.x) < r.z && abs(p.y - r.y) < r.w) {
				col = rect_cols[i].rgb;
			}
		}
	} else if (ring > 0.5 && m < half_size - road_half) {
		col = pavement;
		vec2 slab = fract(p / 2.0);
		if (min(slab.x, slab.y) < 0.035) {
			col *= 0.9;                                   // joints between paving slabs
		}
		if (m > half_size - road_half - 0.3) {
			col = min(pavement * 1.22, vec3(1.0));        // the kerb stone
		}
	}
	// Beach: land near the waterline turns to sand, and darkens with depth below it.
	col = mix(col, sand, clamp((water_y + 1.2 - world_y) / 1.0, 0.0, 1.0));

	float west = p.x + half_size;
	float east = half_size - p.x;
	float north = p.y + half_size;
	float south = half_size - p.y;
	bool on_x = (west < road_half && sides.x > 0.5) || (east < road_half && sides.y > 0.5);
	bool on_z = (north < road_half && sides.z > 0.5) || (south < road_half && sides.w > 0.5);
	bool corner = min(west, east) < road_half && min(north, south) < road_half;
	float junction = p.x < 0.0 ? (p.y < 0.0 ? junctions.x : junctions.z) : (p.y < 0.0 ? junctions.y : junctions.w);
	if (corner ? junction > 0.5 : (on_x || on_z)) {
		col = asphalt;
		// The line down the middle of the road (each block paints its half): single, or double on a main road.
		bool mark_x = (sides.x > 0.5 && (mains.x > 0.5 ? (west > 0.1 && west < 0.3) : west < 0.12)) || (sides.y > 0.5 && (mains.y > 0.5 ? (east > 0.1 && east < 0.3) : east < 0.12));
		bool mark_z = (sides.z > 0.5 && (mains.z > 0.5 ? (north > 0.1 && north < 0.3) : north < 0.12)) || (sides.w > 0.5 && (mains.w > 0.5 ? (south > 0.1 && south < 0.3) : south < 0.12));
		if (!corner && (mark_x || mark_z)) {
			col = line;
		}
		if (!corner) {
			// A town street has a striped crossing at each junction. The lane that arrives at
			// a junction (traffic keeps right) may have a line just before it: solid to stop,
			// broken to give way.
			bool run_z = on_x;                             // this strip runs north to south
			float across = run_z ? min(west, east) : min(north, south);
			float to_a = (run_z ? north : west) - road_half;   // metres to the junction at its north or west end
			float to_b = (run_z ? south : east) - road_half;   // ...and at its south or east end
			bool low = run_z ? west < road_half : north < road_half;   // the strip on the west or north side of this block
			float is_marked = run_z ? (low ? marked.x : marked.y) : (low ? marked.z : marked.w);
			float at_a = run_z ? (low ? junctions.x : junctions.y) : (low ? junctions.x : junctions.z);
			float at_b = run_z ? (low ? junctions.z : junctions.w) : (low ? junctions.y : junctions.w);
			at_a *= 1.0 - (run_z ? (low ? owned.x : owned.y) : (low ? owned.x : owned.z));
			at_b *= 1.0 - (run_z ? (low ? owned.z : owned.w) : (low ? owned.y : owned.w));
			if (is_marked > 0.5) {
				float near = min(at_a > 0.5 ? to_a : 99.0, at_b > 0.5 ? to_b : 99.0);
				if (near > 0.7 && near < 3.3 && fract(across / 1.4 + 0.25) < 0.5) {
					col = vec3(0.80);
				}
			}
			// West strip: northbound, stops at the north end. East strip: southbound.
			// North strip: eastbound, stops at the east end. South strip: westbound.
			float lined = run_z ? (low ? stops.x : stops.y) : (low ? stops.z : stops.w);
			float stop = run_z ? (low ? (at_a > 0.5 ? to_a : 99.0) : (at_b > 0.5 ? to_b : 99.0)) : (low ? (at_b > 0.5 ? to_b : 99.0) : (at_a > 0.5 ? to_a : 99.0));
			if (lined > 0.5 && stop > 4.3 && stop < 4.75 && across > 0.35 && (lined > 1.5 || fract(across / 1.3 + 0.2) < 0.55)) {
				col = vec3(0.80);
			}
		}
	}
	col *= mix(1.0, 0.5, clamp((water_y - world_y) / 4.0, 0.0, 1.0));
	ALBEDO = col;
	ROUGHNESS = 0.95;
}
"""


## Street lamps. Round a block with a pavement stands a ring of posts, each with its arm
## out over the road; a block adds its own inside its lot with "lamps": [[x, z], ...]
## (or [x, z, turn in degrees]), and those are lanterns on shorter posts. The models are
## the map's "lamp_model" and "lot_lamp_model"; the surface with the role "lamp" glows
## at night and the light hangs just under it. A block's posts are one draw per kind.
func _street_lamps(k: Vector2i, root: Node3D) -> void:
	if not map.get("street_lamps", true):
		return
	var spots := lamp_spots(k)
	var street: Array = spots[0]
	var lot: Array = spots[1]
	if street.is_empty() and lot.is_empty():
		return
	lamp_material()
	var body := StaticBody3D.new()
	body.name = "Lamps"
	root.add_child(body)
	var dir := str(map.get("mod_dir", Mods.dir_of("base")))
	_stand_lamps(body, street, model_path(str(map.get("lamp_model", "base:models/lamp_post.glb")), dir), "Street")
	_stand_lamps(body, lot, model_path(str(map.get("lot_lamp_model", "base:models/lamp_lot.glb")), dir), "Lot")


## Where a block's lamps stand, from the square's origin: [street ring, lot], each a list of
## Transform3D turned about the vertical only (the arm along +Z). None within a way's
## `outer + KEEP_OFF_WAY` (J6, on_way_strip). Worked out from the map alone (tools/tighten.gd
## asks it of squares it does not build).
func lamp_spots(k: Vector2i) -> Array:
	var block: Dictionary = cell_at(k)["block"]
	var o := origin(k)
	var street: Array = []
	var lot: Array = []
	if block.get("pavement_ring", true):
		var r := cell_size * 0.5 - ROAD_HALF - 0.4
		for p in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)]:
			if kept_off_way(k, p.x * r, p.y * r):
				continue                         # J6
			if keep_off_ways and ways != null and ways.thing_on_paving(Vector3(o.x + p.x * r, height(o.x + p.x * r, o.z + p.y * r), o.z + p.y * r)):
				continue                         # (Iteration 165: within a metre of a carriageway at its height, a deck's too, which J6's flat test does not weigh)
			street.append(Transform3D(Basis(Vector3.UP, atan2(p.x, p.y)), Vector3(p.x * r, height(o.x + p.x * r, o.z + p.y * r) - o.y, p.y * r)))
	for p in block.get("lamps", []):
		if not kept_off_way(k, float(p[0]), float(p[1])):
			lot.append(Transform3D(Basis(Vector3.UP, deg_to_rad(float(p[2])) if p.size() > 2 else 0.0), Vector3(p[0], height(o.x + p[0], o.z + p[1]) - o.y, p[1])))
	return [street, lot]


## The glass of every street lamp: one material, lit at night.
func lamp_material() -> ShaderMaterial:
	if _lamp_mat == null:
		_lamp_mat = Look.mat(Color(0.9, 0.88, 0.8), {"glow": map.get("lamp_color", "#ffd28c"), "glow_power": 3.0, "glow_on": lamps_lit})
	return _lamp_mat


## One kind of lamp at each of `spots`: the posts as one draw, a light under each lens
## (or at each of `lights`, in the model's own metres), and a post you can walk into.
func _stand_lamps(body: Node3D, spots: Array, path: String, label: String, lights: Array = []) -> void:
	if spots.is_empty():
		return
	var mesh := flat_model(path, {"separate": ["lamp"]})
	var tall := 5.2
	var lens := Vector3(0, 5.2, 0)
	if mesh:
		mesh.surface_set_material(1, _lamp_mat)
		tall = mesh.get_aabb().end.y
		lens = mesh.get_meta("centres", {}).get("lamp", lens)
		var posts := Batch.many(mesh, spots)
		posts.name = label
		body.add_child(posts)
	for xf: Transform3D in spots:
		if mesh == null:                 # no model: a stick with a slab on top
			MapBuilder._box(body, xf.origin + Vector3(0, 2.6, 0), Vector3(0.16, 5.2, 0.16), MapBuilder._mat("#3b3d40"), false)
			MapBuilder._box(body, xf.origin + Vector3(0, 5.28, 0), Vector3(0.7, 0.16, 0.7), _lamp_mat, false)
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(0.22, tall, 0.22)
		cs.shape = bs
		cs.position = xf.origin + Vector3.UP * tall * 0.5
		body.add_child(cs)
		var hang: Array = []
		for at in lights:
			if at is Array and at.size() >= 3:
				hang.append(Vector3(at[0], at[1], at[2]))
		if hang.is_empty():
			hang = [lens]
		for at: Vector3 in hang:
			_hang_light(body, xf * (at - Vector3(0, 0.3, 0)))


func _hang_light(body: Node3D, where: Vector3) -> void:
	var light := OmniLight3D.new()
	light.position = where
	light.light_color = Look.glow_color(_lamp_mat)
	light.light_energy = 2.6
	light.omni_range = 19.0
	light.visible = false             # switched on by _light_cell when a player is near
	light.add_to_group("street_lights")
	body.add_child(light)


# --- street things ---

## Small fixed things on pavements and in lots: benches, bins, hydrants, post boxes, signs,
## bus shelters. Each kind is a file in a mod's street/ folder:
##     { "name": "Bench", "model": "models/bench.glb",
##       "line": "back",       where on the pavement the street mix stands it: "kerb" (default) or "back"
##       "faces": "road",      which way its front looks there: "road" (default), "pavement", or
##                             "traffic" (at the cars coming along the near lane)
##       "share": 2,           how often the mix picks it (0 or missing: only where a block places it)
##       "tilts": 1.6,         it leans to follow sloping ground along this much of its width (metres)
##       "solid": [{"size": [1.7, 0.5, 0.5], "pos": [0, 0.25, 0]}],     what you bump into ("pos" is
##                             the box's middle; left out, the box stands on the ground at the thing's foot)
##       "tinted": ["bin"], "tints": ["#2f5a41", "#4a4f55"],            roles each copy colours its own
##                             way, and the colours it picks from
##       "see_through": {"glass": "#8fb4c870"},                         roles drawn see-through
##       "breaks": {"health": 45, "rammed": 4.0} }                      it can be broken: by damage, or a
##                             car this fast; then it is gone for the game (core/street_piece.gd)
## A block places its own: "street_things": [["base:bench", x, z, turn], ...] (turn in degrees;
## 0 looks south, +Z). Round every block with a pavement the map's "street_mix" stands a
## scatter of them, the same on every machine:
##     "street_mix": { "fill": 0.5, "kinds": {"base:bin": 3, "base:bench": 1} }
## Out of town, runs of them line the roads (poles, fences: _roadside) and a block can
## scatter them (rocks along a shore: _scattered_things).
## "fill" is the chance that each of the six places along a side has something; "kinds"
## (optional) replaces the kinds' own shares. A block can give its own "street_mix", or
## false for none. "street_things": false in the map file leaves them all out.
##
## Returns what stands in one cell: [{id, xform (relative to the cell's middle), tint}, ...].
## Worked out from the map alone, so it can be asked of a cell that is not built.
func street_things(k: Vector2i) -> Array:
	var out: Array = []
	if not in_map(k) or map.get("street_things", true) is bool and not map.get("street_things", true):
		return out
	var kinds: Dictionary = Mods.data("street")
	var block: Dictionary = cell_at(k)["block"]
	var o := origin(k)
	var rng := RandomNumberGenerator.new()
	rng.seed = (k.x * 73856093) ^ (k.y * 19349663) ^ (int(map.get("seed", 7)) * 40503)
	var placed = block.get("street_things", [])
	if placed is Array:
		for t in placed:
			if t is Array and t.size() >= 3 and kinds.has(str(t[0])):
				var turn := deg_to_rad(float(t[3])) if t.size() > 3 else 0.0
				out.append({"id": str(t[0]), "xform": _stood(kinds[str(t[0])], o, Vector2(t[1], t[2]), turn), "tint": rng.randi()})
	for t: Dictionary in _roadside(k):
		var at: Vector3 = t["xform"].origin
		if not kept_off_way(k, at.x, at.z):          # J6
			out.append(t)
	out.append_array(_scattered_things(k))
	var mix = block.get("street_mix", map.get("street_mix", {}))
	if not mix is Dictionary or not block.get("pavement_ring", true):
		return out
	var ids: Array = kinds.keys()
	ids.sort()
	var shares: Array = []
	var total := 0.0
	for id in ids:
		var share := float(mix["kinds"].get(id, 0.0)) if mix.has("kinds") else float(kinds[id].get("share", 0.0))
		shares.append(share)
		total += share
	if total <= 0.0:
		return out
	var fill := float(mix.get("fill", 0.5))
	var kerb := cell_size * 0.5 - ROAD_HALF
	var outward := [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]      # west, east, north, south
	for side in 4:
		var n: Vector2 = outward[side]
		var has_road := _side_has_road(k, side)
		for slot: float in STREET_SLOTS:
			# Every number is drawn whether or not it is used, so one side cannot shift the next.
			var chance := rng.randf()
			var pick := rng.randf() * total
			var along := slot + rng.randf_range(-2.5, 2.5)
			var tint := rng.randi()
			if not has_road or chance >= fill:
				continue
			var spot := n * (kerb - 1.0) + Vector2(-n.y, n.x) * along        # nothing where a traffic light stands
			var taken := false
			for post in signal_posts:
				if Vector2(post[2].x - o.x - spot.x, post[2].z - o.z - spot.y).length() < 5.0:
					taken = true
			if taken:
				continue
			var id: String = ids[-1]
			for i in ids.size():
				pick -= shares[i]
				if pick < 0.0:
					id = ids[i]
					break
			var def: Dictionary = kinds[id]
			var at := n * (kerb - (BACK_LINE if str(def.get("line", "kerb")) == "back" else KERB_LINE)) + Vector2(-n.y, n.x) * along
			if kept_off_way(k, at.x, at.y):
				continue                         # J6: nothing of the block's within a way's outer edge and half a metre
			var face := n
			match str(def.get("faces", "road")):
				"pavement":
					face = -n
				"traffic":
					face = Vector2(n.y, -n.x)      # traffic keeps right, so the near lane comes from this way
			out.append({"id": id, "xform": _stood(def, o, at, atan2(face.x, face.y)), "tint": tint})
	return out


const SIDE_NAMES := ["west", "east", "north", "south"]
const SIDE_OUT := [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]


## What lines the roads out of town: runs of street things along the sides of blocks that
## have no pavement. The map file gives the runs every such block gets:
##     "roadside": [ { "id": "base:telegraph_pole",
##                     "every": 33.333,          metres from one to the next
##                     "reach": 50,              the run covers this far either way from the middle of the side
##                     "back": 0.7,              how far in from the road's edge
##                     "turn": 90,               degrees; 0 has its front to the road
##                     "sides": ["west", "north"],      which sides of a block (all four if left out)
##                     "always": true,           even on a side with no road (a field's boundary)
##                     "wired": true,            wires are strung from each to the next (the kind's "wires")
##                     "gate": { "id": "base:field_gate", "at": [-20, 10, 25] } } ]
##                                               one piece of each run, the nearest to one of these
##                                               places along it, is this kind instead
## A block takes them with "roadside": true, or with a list of its own runs, which are added
## to the map's (and are turned with the block). Nothing is stood in water or on a traffic
## light. Returns the same as street_things.
func _roadside(k: Vector2i) -> Array:
	var out: Array = []
	var kinds: Dictionary = Mods.data("street")
	var o := origin(k)
	var kerb := cell_size * 0.5 - ROAD_HALF
	var rng := RandomNumberGenerator.new()
	rng.seed = (k.x * 73856093) ^ (k.y * 19349663) ^ 0x5bd1e995
	for e in _roadside_runs(k):
		for side in 4:
			var gate_pick := rng.randi()
			if not _run_on_side(k, e, side):
				continue
			var def: Dictionary = kinds[str(e["id"])]
			var n: Vector2 = SIDE_OUT[side]
			var turn := atan2(n.x, n.y) + deg_to_rad(float(e.get("turn", 0.0)))
			var every := maxf(float(e.get("every", 10.0)), 0.5)
			var reach := float(e.get("reach", cell_size * 0.5))
			var count := maxi(1, roundi(reach * 2.0 / every))
			var gate_at := -1
			var gate: Dictionary = e.get("gate", {})
			if kinds.has(str(gate.get("id", ""))) and not (gate.get("at", []) as Array).is_empty():
				gate_at = clampi(roundi((float(gate["at"][gate_pick % gate["at"].size()]) + reach) / every - 0.5), 0, count - 1)
			var last := -1                       # the one before this in the run, if a wire is to be strung from it
			for i in count + 1:
				var along := -reach + every * (i + 0.5)
				var at := n * (kerb - float(e.get("back", 1.0))) + Vector2(-n.y, n.x) * along
				var tint := rng.randi()
				if i == count:                   # one past the end: the first of the next block's run, for the wire to reach
					var next := k + Vector2i(roundi(-n.y), roundi(n.x))
					var joins := false
					for other in _roadside_runs(next):
						if str(other["id"]) == str(e["id"]) and _run_on_side(next, other, side):
							joins = true
					if last >= 0 and joins and height(o.x + at.x, o.z + at.y) >= water_of(next) + 0.3:
						out[last]["wire_to"] = _stood(def, o, at, turn)
					break
				var stood := not (height(o.x + at.x, o.z + at.y) < water_of(k) + 0.3)
				for post in signal_posts:
					if Vector2(post[2].x - o.x - at.x, post[2].z - o.z - at.y).length() < every * 0.5 + 0.6:
						stood = false
				if not stood:
					last = -1
					continue
				var piece := {"id": str(gate["id"]) if i == gate_at else str(e["id"]), "tint": tint, "placed": "roadside"}
				piece["xform"] = _stood(kinds[piece["id"]], o, at, turn)
				if e.get("wired", false):
					if last >= 0:
						out[last]["wire_to"] = piece["xform"]
					last = out.size()
				out.append(piece)
	return out


## The runs a cell's block has along its sides (see _roadside): the map's and its own.
func _roadside_runs(k: Vector2i) -> Array:
	var out: Array = []
	if not in_map(k):
		return out
	var own = cell_at(k)["block"].get("roadside", false)
	if own is bool and not own:
		return out
	var kinds: Dictionary = Mods.data("street")
	for e in (map.get("roadside", []) as Array) + (own if own is Array else []):
		if e is Dictionary and kinds.has(str(e.get("id", ""))):
			out.append(e)
	return out


func _run_on_side(k: Vector2i, e: Dictionary, side: int) -> bool:
	return (e.get("sides", SIDE_NAMES) as Array).has(SIDE_NAMES[side]) and (e.get("always", false) or _side_has_road(k, side))


## Street things a block scatters: a "scatter" entry with "kind": "thing".
##     { "kind": "thing", "things": ["base:rock_a", "base:rock_b"],     one of these each time
##       "count": 9, "tries": 260,          how many, and how many places are tried for them
##       "area": [-50, -50, 50, 50], "gap": 3, "seed": 31, "clear": [...],     as for trees
##       "water": [-0.8, 1.6],              only where the ground is this far above the water (the
##                                          shoreline, wherever it runs in this cell)
##       "chance": 0.3,                     only this share of cells have any
##       "steep": 0.35,                     not where the ground falls more than this in a metre
##       "turn": "downhill", "turned": 180, its front looks down the slope (and is then turned this
##                                          many degrees); left out, it is turned any way
##       "level": 0.5,                      it stands this far above the water, not on the ground
##       "over": [12, 1.0] }                with "turn": the ground this far ahead of it is at least
##                                          this far under water (a jetty reaches deep water)
## A kind whose file says "lies": true is laid flat on the slope. Things keep clear of what
## trees keep clear of, of roads, and of things scattered before them in the same block.
## Worked out once for each cell; returns the same as street_things.
func _scattered_things(k: Vector2i) -> Array:
	var cell: Dictionary = cell_at(k)
	if cell.has("scattered"):
		return cell["scattered"]
	var out: Array = []
	cell["scattered"] = out
	var kinds: Dictionary = Mods.data("street")
	var o := origin(k)
	var water := water_of(k)
	var half := cell_size * 0.5
	var used: Array = []                 # [where, how much room it wants], of everything stood so far
	var span: Array = []                 # the lowest and highest ground in the cell, roughly; found when first wanted
	for s in cell["block"].get("scatter", []):
		if str(s.get("kind", "tree")) == "hedge":
			out.append_array(_hedge_pieces(k, s, kinds))
			continue
		if str(s.get("kind", "tree")) != "thing":
			continue
		var by_rule: bool = s.has("where") or s.has("lands")      # (Windows 28: "count" tries, six draws each)
		if by_rule and not _in_lands(s, k):
			continue
		var ids: Array = (s.get("things", []) as Array).filter(func(id): return kinds.has(str(id)))
		var rng := RandomNumberGenerator.new()
		rng.seed = (k.x * 73856093) ^ (k.y * 19349663) ^ (int(s.get("seed", 0)) * 83492791)
		if ids.is_empty() or (s.has("chance") and rng.randf() >= float(s["chance"])):
			continue
		var band: Array = s.get("water", [0.3, 1.0e6])
		if span.is_empty():
			span = [INF, -INF]
			for ix in 6:
				for iz in 6:
					var h := height(o.x - half + ix * cell_size / 5.0, o.z - half + iz * cell_size / 5.0)
					span = [minf(span[0], h), maxf(span[1], h)]
		if span[0] - 1.0 > water + float(band[1]) or span[1] + 1.0 < water + float(band[0]):
			continue                             # open sea, or dry land: no shoreline here to look along
		var taken: Array = [] if s.get("anywhere", false) else _taken(k)
		var area: Array = s.get("area", [-40, -40, 40, 40])
		var gap := float(s.get("gap", 4.0))
		var count := int(s.get("count", 10))
		var made := 0
		for attempt in (count if by_rule else int(s.get("tries", count * 6))):
			if made >= count:
				break
			var x := rng.randf_range(area[0], area[2])
			var z := rng.randf_range(area[1], area[3])
			var id := str(ids[rng.randi() % ids.size()])
			var turn := rng.randf() * TAU
			var tint := rng.randi()
			var keep := rng.randf() if by_rule else 0.0
			if by_rule and keep >= where_share(s, k, x, z):
				continue
			var y := height(o.x + x, o.z + z)
			if y < water + float(band[0]) or y > water + float(band[1]):
				continue
			var ok := true
			for c in s.get("clear", []):
				if c.size() >= 4:
					if x > minf(c[0], c[2]) and x < maxf(c[0], c[2]) and z > minf(c[1], c[3]) and z < maxf(c[1], c[3]):
						ok = false
				elif Vector2(x - c[0], z - c[1]).length() < float(c[2]):
					ok = false
			for u in used:
				if Vector2(x, z).distance_to(u[0]) < maxf(gap, u[1]):
					ok = false
			for r: Rect2 in taken:
				if r.has_point(Vector2(x, z)):
					ok = false
					break
			if ok and not s.get("anywhere", false) and on_way_strip(k, x, z):
				ok = false
			for corner in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:      # the junctions at the cell's corners
				if roads.has(k + corner) and maxf(absf(x - (corner.x - 0.5) * cell_size), absf(z - (corner.y - 0.5) * cell_size)) < ROAD_HALF + 3.0:
					ok = false
			if ok and s.has("steep") and Vector2(height(o.x + x + 1.0, o.z + z) - height(o.x + x - 1.0, o.z + z), height(o.x + x, o.z + z + 1.0) - height(o.x + x, o.z + z - 1.0)).length() * 0.5 > float(s["steep"]):
				ok = false
			if not ok:
				continue
			var def: Dictionary = kinds[id]
			var up := normal(o.x + x, o.z + z)
			var down := Vector2(up.x, up.z)
			if str(s.get("turn", "")) == "downhill":
				if down.length() < 0.02:
					continue                         # level ground: no way is down
				down = down.normalized()
				if s.has("over"):
					var reach := float(s["over"][0])
					if height(o.x + x + down.x * reach, o.z + z + down.y * reach) > water - float(s["over"][1]) or height(o.x + x + down.x * reach * 0.5, o.z + z + down.y * reach * 0.5) > water - 0.2:
						continue
				turn = atan2(down.x, down.y) + deg_to_rad(float(s.get("turned", 0.0)))
			var xform := _stood(def, o, Vector2(x, z), turn)
			if def.get("lies", false):
				xform.basis = Basis(Quaternion(Vector3.UP, up)) * Basis(Vector3.UP, turn)
			if s.has("level"):
				xform = Transform3D(Basis(Vector3.UP, turn), Vector3(x, water + float(s["level"]) - o.y, z))
			out.append({"id": id, "xform": xform, "tint": tint, "placed": "scatter"})
			used.append([Vector2(x, z), float(s.get("room", gap))])
			if s.has("over"):                    # something long: its whole length is kept clear
				for step in range(1, 5):
					used.append([Vector2(x, z) + down * float(s["over"][0]) * step / 4.0, float(s.get("room", gap))])
			made += 1
	return out


## A "hedge" scatter entry's pieces in square k: runs of a street thing on the square's west
## and north lines (each square answers for those two, so no line is stood twice). A line is
## hedged when the squares either side are both open country, are not one plot of one land,
## one of them is a land in "lands", neither is water, and the line's hash is under "share"
## (Windows 28, part 2). It is cell_size / "every" pieces end to end along the line, less
## those where "where" is under 0.5 and one in "holes"; with "gate"'s chance one piece is
## that thing instead. Returns the same as street_things.
func _hedge_pieces(k: Vector2i, s: Dictionary, kinds: Dictionary) -> Array:
	var out: Array = []
	var id := str(s.get("thing", "base:hedge"))
	if not kinds.has(id) or not is_open_country(k):
		return out
	var here := land_at(k)
	var lands: Array = s.get("lands", [])
	var channel := (int(country.get("seed", 0)) * 1000 + int(s.get("seed", 0))) * 16
	var every := float(s.get("every", 5.0))
	var pieces := maxi(1, roundi(cell_size / every))
	var half := cell_size * 0.5
	var o := origin(k)
	var gate: Dictionary = s.get("gate", {})
	var gate_id := str(gate.get("thing", ""))
	for side in 2:
		var other := k + (Vector2i(-1, 0) if side == 0 else Vector2i(0, -1))
		if not is_open_country(other):
			continue
		var there := land_at(other)
		if here["name"] == there["name"] and not (here["plot"] as Array).is_empty() and here["plot"] == there["plot"]:
			continue                             # one field: no hedge across it
		if here["name"] == "water" or there["name"] == "water" or not (lands.has(here["name"]) or lands.has(there["name"])):
			continue
		if Land.unit(k.x, k.y, channel + side) >= float(s.get("share", 1.0)):
			continue
		var rng := RandomNumberGenerator.new()
		rng.seed = Land.h32(k.x, k.y, channel + 8 + side)
		var gate_at := -1
		if kinds.has(gate_id) and rng.randf() < float(gate.get("chance", 0.0)):
			gate_at = rng.randi() % pieces
		var turn := PI * 0.5 if side == 0 else 0.0          # along the line: the west line runs north-south
		for n in pieces:
			var worn := rng.randf() < float(s.get("holes", 0.0))
			var tint := rng.randi()
			var t := -half + every * (n + 0.5)
			var at := Vector2(-half, t) if side == 0 else Vector2(t, -half)
			if worn and n != gate_at:
				continue
			if where_share(s, k, at.x, at.y) < 0.5:
				continue                             # a way across the line, or the water's edge
			var piece := gate_id if n == gate_at else id
			out.append({"id": piece, "xform": _stood(kinds[piece], o, at, turn), "tint": tint, "placed": "hedge"})
	return out


## Where a street thing stands: on the ground at `at` (x, z from the cell's middle), turned,
## and leaning with the slope along its width if its file says it "tilts".
func _stood(def: Dictionary, o: Vector3, at: Vector2, turn: float) -> Transform3D:
	var basis := Basis(Vector3.UP, turn)
	var foot := Vector3(at.x, height(o.x + at.x, o.z + at.y) - o.y, at.y)
	var span := float(def.get("tilts", 0.0))
	if span > 0.0:
		var side := basis.x * span * 0.5
		var rise := height(o.x + at.x + side.x, o.z + at.y + side.z) - height(o.x + at.x - side.x, o.z + at.y - side.z)
		basis = basis * Basis(Vector3.BACK, atan2(rise, span))
		foot.y = (height(o.x + at.x + side.x, o.z + at.y + side.z) + height(o.x + at.x - side.x, o.z + at.y - side.z)) * 0.5 - o.y
	return Transform3D(basis, foot)


## One kind of street thing as a single mesh ready to draw in batches, its see-through
## parts given their material. Made once (all of them when the city is set up, so the first
## block to show a bus shelter does not pay for it); null if its model file is missing.
func street_mesh(id: String) -> ArrayMesh:
	var def: Dictionary = Mods.data("street").get(id, {})
	var clear: Dictionary = def.get("see_through", {})
	var path := model_path(str(def.get("model", "")), Mods.dir_of(id.get_slice(":", 0)))
	var fresh := not _flat.has(path)
	var mesh := flat_model(path, {"tinted": def.get("tinted", []), "separate": clear.keys()})
	if mesh and fresh:
		var roles: Array = clear.keys()
		for i in roles.size():
			var colour := str(clear[roles[i]])
			if not _see_through.has(colour):
				_see_through[colour] = Look.mat(Color.from_string(colour, Color(0.6, 0.7, 0.8, 0.45)), {"rough": 0.2})
			mesh.surface_set_material(i + 1, _see_through[colour])
	return mesh


## Builds a cell's street things: one draw for each kind, and boxes to bump into.
## (core/ways.gd hands it the things along a way, with a body name of its own.)
func _stand_street_things(k: Vector2i, root: Node3D, given = null, label := "Street") -> void:
	var things: Array = given if given is Array else street_things(k)
	if things.is_empty():
		return
	var kinds: Dictionary = Mods.data("street")
	var by_kind: Dictionary = {}          # id -> [[where], [colour]]
	var breakable: Array = []             # [key, id, its copy's number in the batch, where]
	for n in things.size():
		var t: Dictionary = things[n]
		var key := "%d,%d,%d" % [k.x, k.y, n]
		if broken_things.has(key):
			continue                     # broken earlier this game
		if not by_kind.has(t["id"]):
			by_kind[t["id"]] = [[], []]
		by_kind[t["id"]][0].append(t["xform"])
		if kinds[t["id"]].has("breaks"):
			breakable.append([key, t["id"], by_kind[t["id"]][0].size() - 1, t["xform"]])
		var tints: Array = kinds[t["id"]].get("tints", [])
		if not tints.is_empty():
			by_kind[t["id"]][1].append(Color.from_string(str(tints[int(t["tint"]) % tints.size()]), Color.GRAY))
	var body := StaticBody3D.new()
	body.name = label
	root.add_child(body)
	for id: String in by_kind:
		var def: Dictionary = kinds[id]
		var mesh := street_mesh(id)
		if mesh == null:
			continue                         # (flat_model has said which file is missing)
		var copies := Batch.many(mesh, by_kind[id][0], by_kind[id][1])
		copies.name = id.get_slice(":", 1)
		body.add_child(copies)
		if not _solid_shapes.has(id):
			var made: Array = []
			for s in def.get("solid", []):
				var size: Array = s.get("size", [0.4, 1.0, 0.4])
				var box := BoxShape3D.new()
				box.size = Vector3(size[0], size[1], size[2])
				var pos: Array = s.get("pos", [0, float(size[1]) * 0.5, 0])
				made.append([box, Vector3(pos[0], pos[1], pos[2])])
			_solid_shapes[id] = made
		if def.has("breaks"):
			continue                         # each has a body of its own, below
		for xf: Transform3D in by_kind[id][0]:
			for pair in _solid_shapes[id]:
				var cs := CollisionShape3D.new()
				cs.shape = pair[0]
				cs.transform = xf.orthonormalized() * Transform3D(Basis(), pair[1])     # (a rail fitted to its stretch is drawn shrunk: its solid keeps its size and overlaps the next)
				body.add_child(cs)
	# Things that can be broken (a wooden fence): a body each, so a shot or a car finds which.
	var pieces: Dictionary = {}           # key -> [the batch, the copy's number, its body]
	for b in breakable:
		var copies: Node = body.get_node_or_null(NodePath(str(b[1]).get_slice(":", 1)))
		if copies == null or not _solid_shapes.has(b[1]):
			continue
		var piece := StaticBody3D.new()
		piece.set_script(StreetPiece)
		piece.name = "Piece_%s" % str(b[0]).replace(",", "_")
		piece.key = b[0]
		piece.thing_id = b[1]
		piece.city = self
		piece.health = float(kinds[b[1]]["breaks"].get("health", 40.0))
		var size: Array = (kinds[b[1]].get("solid", [{}])[0] as Dictionary).get("size", [1, 1, 1])
		piece.body_size = Vector3(size[0], size[1], size[2])
		piece.transform = b[3]
		for pair in _solid_shapes[b[1]]:
			var cs := CollisionShape3D.new()
			cs.shape = pair[0]
			cs.position = pair[1]
			piece.add_child(cs)
		root.add_child(piece)
		pieces[b[0]] = [copies, b[2], piece]
	root.set_meta("street_pieces", pieces)
	# Wires, from each pole to the next: lines, hanging a little, all of a block's in one draw.
	var lines := PackedVector3Array()
	var wire_color := "#1b1c1e"
	for t in things:
		if not t.has("wire_to"):
			continue
		var def: Dictionary = kinds[t["id"]]
		wire_color = str(def.get("wire_color", wire_color))
		for at in def.get("wires", []):
			var from: Vector3 = t["xform"] * Vector3(at[0], at[1], at[2])
			var to: Vector3 = t["wire_to"] * Vector3(at[0], at[1], at[2])
			for i in WIRE_PIECES:
				for f: float in [float(i) / WIRE_PIECES, float(i + 1) / WIRE_PIECES]:
					lines.append(from.lerp(to, f) - Vector3(0, float(def.get("wire_sag", 0.6)) * 4.0 * f * (1.0 - f), 0))
	if not lines.is_empty():
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = lines
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, arrays)
		if not _wire_mats.has(wire_color):
			_wire_mats[wire_color] = Look.mat(wire_color, {"unshaded": true})
		var wires := MeshInstance3D.new()
		wires.name = "Wires"
		wires.mesh = mesh
		wires.material_override = _wire_mats[wire_color]
		wires.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(wires)


## Host: a breakable street thing (see core/street_piece.gd) has been broken. Everyone is
## told; each machine takes it out of its block (_take_out), and it stays gone this game.
func break_thing(key: String, by: int = 0) -> void:
	if not multiplayer.is_server() or broken_things.has(key):
		return
	var all := broken_things.duplicate()
	all[key] = true
	var at := Vector3.ZERO
	var id := ""
	var piece = _piece_of(key)
	if piece != null:
		at = (piece[2] as Node3D).global_position
		id = piece[2].thing_id
	stats["things_broken"] = int(stats.get("things_broken", 0)) + 1
	Net.share("broken_things", all)
	Hooks.emit("thing_broken", {"key": key, "id": id, "at": at, "by": by})


## A breakable thing's entry in its block, if the block is built here: [batch, copy, body].
func _piece_of(key: String):
	var parts := key.split(",")
	if parts.size() != 3:
		return null
	var cell = cell_at(Vector2i(int(parts[0]), int(parts[1])))
	if cell == null:
		return null
	var root: Node = cell["root"] if cell["root"] != null else (cell["building"]["root"] if cell.has("building") else null)
	if root == null or not root.has_meta("street_pieces"):
		return null
	var piece = root.get_meta("street_pieces").get(key)
	return piece if piece != null and is_instance_valid(piece[2]) else null


## Every machine: take a broken thing out of its block (if built here), in a burst of splinters.
func _take_out(key: String) -> void:
	var piece = _piece_of(key)
	if piece == null:
		return                           # not built here: it is left out when it is
	var body: Node3D = piece[2]
	var spec: Dictionary = Mods.data("street").get(body.thing_id, {}).get("breaks", {})
	var mm: MultiMesh = (piece[0] as MultiMeshInstance3D).multimesh
	mm.set_instance_transform(int(piece[1]), Transform3D(Basis().scaled(Vector3.ZERO), body.position))
	if body.is_inside_tree() and body.is_visible_in_tree():
		_splinters(body.global_transform * Vector3(0, body.body_size.y * 0.5, 0), body.body_size, str(spec.get("bits", "#8a6a44")))
	body.get_parent().get_meta("street_pieces").erase(key)
	body.queue_free()


func _splinters(at: Vector3, size: Vector3, colour: String) -> void:
	if not _splinter_mats.has(colour):
		_splinter_mats[colour] = Look.mat(colour, {})
	var bits := CPUParticles3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.5, 0.06, 0.08)
	box.material = _splinter_mats[colour]
	bits.mesh = box
	bits.one_shot = true
	bits.explosiveness = 1.0
	bits.amount = 14
	bits.lifetime = 1.6
	bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	bits.emission_box_extents = size * 0.5
	bits.direction = Vector3.UP
	bits.spread = 70.0
	bits.initial_velocity_min = 2.0
	bits.initial_velocity_max = 5.0
	bits.angular_velocity_min = -360.0
	bits.angular_velocity_max = 360.0
	bits.gravity = Vector3(0, -9.8, 0)
	add_child(bits)
	bits.global_position = at
	bits.emitting = true
	get_tree().create_timer(bits.lifetime + 0.5).timeout.connect(bits.queue_free)


const SIGNAL_LAMPS := [["lamp_red", "#ff2a1a"], ["lamp_amber", "#ffb21a"], ["lamp_green", "#2aff6a"]]


## A traffic light beside the stop line of every road into every junction that has them.
## They are few (a post per road in), so each is a model of its own, there all the time.
func _stand_signals() -> void:
	if is_instance_valid(_signal_root):
		_signal_root.queue_free()
	_signal_root = null
	_signal_mats = [[null, null, null], [null, null, null], [null, null, null], [null, null, null], [null, null, null]]
	if signals.is_empty():
		return
	var lights: Dictionary = map["traffic_lights"]
	var path := model_path(str(lights.get("model", "base:models/traffic_light.glb")), str(map.get("mod_dir", Mods.dir_of("base"))))
	_signal_root = Node3D.new()
	_signal_root.name = "Signals"
	add_child(_signal_root)
	var body := StaticBody3D.new()
	body.name = "Posts"
	_signal_root.add_child(body)
	for one in signal_posts:
		var j: Vector2i = one[0]
		var n: Vector2i = one[1]
		if true:
			var model: Node3D = Mods.model(path)
			if model == null:
				push_warning("City: no traffic light model at %s." % path)
				return
			var going: Vector3 = one[3]          # (the lamps face back along it, at the driver)
			var at: Vector3 = one[2]
			at.y = surface(at.x, at.z) + (float(one[4]) if one.size() > 4 else 0.0)
			var shared := Look.convert(model, {}, true)
			var group := signal_phase(n, j) + (2 if signal_ways.has(j) else 0)
			var meshes: Array = model.find_children("*", "MeshInstance3D", true, false)
			if model is MeshInstance3D:
				meshes.append(model)
			for mi: MeshInstance3D in meshes:
				mi.visibility_range_end = 380.0
				for i in mi.mesh.get_surface_count():
					var src: Material = mi.mesh.surface_get_material(i)
					var role := str(src.resource_name) if src else ""
					for which in SIGNAL_LAMPS.size():
						if role == SIGNAL_LAMPS[which][0]:
							if _signal_mats[group][which] == null:
								_signal_mats[group][which] = Look.mat(Look.color_of(shared[role]), {"rough": 0.3, "glow": SIGNAL_LAMPS[which][1], "glow_power": 3.0, "glow_on": false})
							mi.set_surface_override_material(i, _signal_mats[group][which])
			model.name = "Light %d %d from %d %d" % [j.x, j.y, n.x, n.y]
			model.add_to_group("traffic_lights")
			_signal_root.add_child(model)
			model.global_transform = Transform3D(Basis.looking_at(going, Vector3.UP), at)
			var post := CollisionShape3D.new()
			var shape := CylinderShape3D.new()
			shape.radius = 0.1
			shape.height = 3.0
			post.shape = shape
			body.add_child(post)
			post.global_position = at + Vector3.UP * 1.5
	_show_signals()


## What the lamps are showing on this machine, for the tests: one of "green", "amber",
## "red" for each of the two sets of lights (the roads that go first, then the others),
## and, if there are six-arm corners, for each of their three (the way's arms,
## north-south, east-west); "" for a set with no lamp lit, or more than one.
func signals_shown() -> Array:
	var out: Array = []
	for group in (_signal_mats.size() if not signal_ways.is_empty() else 2):
		var lit: Array = []
		for which in 3:
			if _signal_mats[group][which] != null and Look.is_glowing(_signal_mats[group][which]):
				lit.append(["red", "amber", "green"][which])
		out.append(lit[0] if lit.size() == 1 else "")
	return out


## Light the right lamp on every traffic light for where the round has got to.
func _show_signals() -> void:
	for group in _signal_mats.size():
		var at: int = posmod(signal_step - group * 3, 6) if group < 2 else posmod(signal_step - (group - 2) * 3, 9)
		var lit: int = 2 if at == 0 else (1 if at == 1 else 0)       # green, amber, or red
		for which in 3:
			if _signal_mats[group][which] != null:
				Look.glow(_signal_mats[group][which], which == lit)


## Switch every street lamp on or off (the time-of-day rule does this at dusk and dawn).
func set_lamps(on: bool) -> void:
	lamps_lit = on
	if _lamp_mat:
		Look.glow(_lamp_mat, on)
	for k in _up:
		if cell_at(k)["root"] != null:
			_light_cell(k)


## The lamps in a block's rooms are on day and night, while a player is near.
func _light_rooms(root: Node, on: bool) -> void:
	if root == null:
		return
	for lamp in root.find_children("RoomLight*", "OmniLight3D", true, false):
		lamp.visible = on


## A block's lamps cast light only when it is night and a player is near.
func _light_cell(k: Vector2i) -> void:
	_light_rooms(cell_at(k)["root"], cell_at(k).get("lit", false))
	var on: bool = lamps_lit and cell_at(k).get("lit", false)
	for name in ["Lamps", "WayLamps"]:          # (WayLamps: the lamps along a way, core/ways.gd)
		var lamps: Node = cell_at(k)["root"].get_node_or_null(name)
		if lamps == null:
			continue
		for child in lamps.get_children():
			if child is OmniLight3D:
				child.visible = on
