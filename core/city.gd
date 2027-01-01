extends "res://core/city_shape.gd"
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
## Water is a matter of place (item 354): only where the ground is under a body's surface, and never
## inside a sealed volume, a box that stays dry even below the sea (a tunnel's bore, a basement):
##       "dry": [ { "name": "the bore under the Wend", "min": [x, y, z], "max": [x, y, z] } ]
## (core/dry.gd; a block scene marks one with a node's metadata "dry"). See water_over().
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
## A street can be given over to the store beside it with "store_roads": [ { "from": [8, -2], "to": [9, -2], "lot": [8, -3] } ]:
## a narrower road of the store's own, driven in from the junction "from" and shut at "to" (_take_store_roads).
##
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
##   masts          [{"kinds": ["avenue"], "min_width": 12, "model": "base:models/traffic_light_mast.glb"}, ...]:
##                  a post on a way of one of these kinds (any, if none listed) at least this wide
##                  wears this model instead (a mast arm over its lanes); the first that fits.
##                  Its lamps are lit by the same roles and the same rule (item 282).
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

const FarView := preload("res://core/far_view.gd")
const WaterView := preload("res://core/water_view.gd")
const Baked := preload("res://core/baked.gd")
const BlockMerge := preload("res://core/block_merge.gd")
const BakeAhead := preload("res://core/bake_ahead.gd")
const Middle := preload("res://core/middle.gd")
const SquareFade := preload("res://core/square_fade.gd")

const SHELL_KEEP := 50.0         # a built block is kept this much further out than it would be built, so that turning round on the edge builds nothing twice
const LIVE_WITHIN := 110.0       # a block this close to a player is brought to life
const SLEEP_BEYOND := 160.0      # a block this far from every player has its things put away
const LIT_WITHIN := 130.0        # street lamps only cast light this close (far ones still glow)
const WORK_BUDGET_USEC := 2500   # each step, pieces of block work are done until this much time has gone (see _work)
const THINGS_BUDGET_USEC := 2000 # a block's things come out a few at a time, this long each step
const HURRY_BUDGET_USEC := 6000  # ...and this much block work each step while someone stands where nothing is built or alive yet (they arrived from nowhere: a respawn, a guest joining)
const RIDING_NEEDS := 20.0       # a block this close to a player in a vehicle is built at once if it is still missing: a car cannot wait for its ground
const BUILD_PIECES := ["heights", "heights 2", "ground", "solid", "street", "street things", "buildings", "trees", "lines"]   # "lines": the metro's box under the land (core/lines.gd, M6), after the rest whichever way it was made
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
	"buildings_slice_ms": 4.0, # a square's buildings are made a few at a time, each frame's share begun while this much of it is left (item 60: a block of bungalows was 12 to 13 ms in one frame)
	"ceiling_peak": 0.0, # ...and this share of its recent slowest counted against it as well as its mean (1.0 cost the same, and gained nothing over 1.15)
	"title_bake_ms": 25.0, # the kept city's bake on the title screen does this long a frame (core/bake_ahead.gd)...
	"idle_speed": 6.0,     # ...and in play bakes a piece a frame when the loader has nothing to do and nobody is faster than this (m/s)
	"idle_hold_secs": 1.0, # ...a piece too long for ceiling_ms is held this long, everybody standing still and the loader done, and then...
	"idle_most_ms": 24.0,  # ...let through once if it lately took no more than this; a square with a longer one is passed over, and left to the loader or a later try
	"idle_rings": 10.0,    # ...on squares at most this many rings of squares round the first player (item 442: unbounded, 541 squares out to the map's edge were built at 0 km/h in walaby's play of 0.593; the disc itself reaches ring 6 standing); 0: the whole map
	"middle_far": 2000.0,  # the middle level (core/middle.gd; the kept city, step 6) is drawn out to this many metres; 0: none
	"stamp_wait_secs": 5.0, # a square waits this long at most for the files its stamp needs hashed on another thread (item 537), then hashes them itself
	"heights_jobs": 4.0,   # squares' heights worked out on other threads at once, at most (item 23: with no cap the loader began 30 a frame, the pool's queue backed up, and squares begun on the trailing side were dropped half built waiting for theirs)
	"square_fade": 0.8,    # seconds a near square shown where it can be seen comes in over, see-through to whole, over the far level, which goes only then (item 315: from the air the built disc's front edge, 900 m ahead, is in plain sight inside the haze, and squares switched in there, 480 a minute in view at 50 m/s; core/square_fade.gd); 0: at once
	"square_fade_beyond": 160.0, # ...when it is further than this from every player (nearer, a square is wanted whole at once: it is under somebody); and only nearer than the haze's end, where it can be seen
	"keep_mb": 2048.0,     # item 381: a square taken down is kept in memory, out of the tree (not drawn, no physics), up to this many megabytes of squares, the least lately seen freed first; coming back puts it back at once, nothing built or read (docs/lessons/what_we_missed.md row 10: the old games freed a section on leaving it because they had 32 MB). 0: freed, as before
	"things_fade": 0.6,    # seconds a block's things (parked cars, bins, benches, glass) and the walkers put out near a player come in over, see-through to whole, instead of snapping into sight (item 162: they were the pop-in while driving, 60 to 200 m off, well inside the haze; core/fade_in.gd); 0: at once
}
const JUMP_STEP := 40.0  # ...and in one physics step this far (item 436): the jet's 130 m/s is 2 m a step, a guest's position comes ten times a second
const TELEPORT := 250.0  # an anchor that moves this far in one step was put there: its speed starts again from 0
const ROUTES_PENDING := 1        # a waking block's stage while its routes are worked out on another thread
const THINGS := 2                # ...and while its things come out
const LANE := 3.5                # how far right of the centre line traffic drives
const NAV_BORDER := 3.0
const STAND_STEEP := 0.4         # ground that falls more than this in a metre is a bank: nothing a block places is stood on one...
const PARK_STEEP := 0.18       # ...nor a parked car on ground falling more than this (about the steepest street, 1 in 6, where tools/slopes.gd shows one stays put; item 306)
const STAND_REACH := 8           # ...it is stood on gentler ground up to this many metres away
const NO_FOOT_KINDS := ["motorway", "ramp"]      # ways nobody walks on, beside or across (a map may give its own "no_foot_kinds")
const FOOT_ROOM := 3.0           # ...out to this far past the edge of their lanes (a hard shoulder)
const FOOT_HEIGHT := 3.0       # ...at the road's own height: this far over or under it (a bridge over it, a deck over you) is not on it
const FAR_COUNTRY_TILE := 16     # open country seen from far off is one sheet, cut into pieces this many squares a side
# The far sheet of open country leaves out every square whose real ground is built: one
# dot of `built` for each square of the map's extent says which.
const FAR_COUNTRY_SHADER := """
shader_type spatial;
uniform sampler2D built : filter_nearest, repeat_disable;
uniform vec4 box;
varying vec2 place;
void vertex() {
	// UV is the middle of the square a point belongs to (item 28): a skirt's points lie on the
	// square's edge, where its own position cannot say which square it is.
	place = (UV - box.xy) * box.zw;
}
void fragment() {
	vec4 t = texture(built, place);
	if (t.r > 0.5 || t.g > 0.5) {
		discard;                 // (red: the real ground is built; green: a middle tile stands here)
	}
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 1.0;
}
"""
# Item 28 (Windows 56: "a thin blue line traces the stepped outline of the built squares"): a
# far square's plane, from its corners alone, stands up to metres above or below the real
# ground along their shared edge, and through the step the sea plane showed. Each far square
# hangs a skirt this deep from its four edges, in its own colour, lit as the ground is; between
# two far squares it lies under the land and is never seen.
const FAR_SKIRT := 14.0
# ...but an earthwork can cut the real ground far deeper than that (Stanehollow Quarry's pit, 34 m,
# Windows 96): a far square it reaches into hangs its skirt to below the lowest real ground along
# its edges, measured at FAR_SKIRT_SAMPLES places on each, FAR_SKIRT_MARGIN further (_far_skirt_for).
const FAR_SKIRT_SAMPLES := 24
const FAR_SKIRT_MARGIN := 2.0
# An earthwork's water seen from far off: a far square of open country an earthwork reaches into, whose real
# ground lies under the water there where its four corners' sheet stands over it (Oxgate's big river, 150 m wide
# between corners 100 m apart, showed as dry land from afar), is drawn from the real ground on a lattice
# FAR_CUT_STEP metres apart instead (_far_cut), so the water's sheet shows through. tools/far_water.gd checks it.
const FAR_CUT_STEP := 10.0

var main: Node
var far_skirt := FAR_SKIRT    # how deep the far squares' skirts are, as built (FAR_SKIRT; 0 with --far-skirt-fault)
var far_skirt_of: Dictionary = {}     # Vector2i far square -> its skirt's depth where an earthwork made it deeper than far_skirt (tools/haze.gd reads it)
var far_cut: Dictionary = {}          # Vector2i far square -> true: drawn from the real ground because an earthwork's water lies in it (_far_cut_points; tools/far_water.gd)
var _far_cut_looked := 0             # far squares whose real ground was looked at for it, and how long that took
var _far_cut_usec := 0
var _far_cut_off := false             # --far-cut-off: no square is (tools/far_water.gd's FW1 must FAIL)
var _far_skirt_earth := true          # false with --far-skirt-fault=earth: no square's skirt is made deeper (tools/haze.gd's seam must FAIL at the quarry)
var shell_within := 240.0        # a block this close to a player has its ground and buildings built (the rule "View distance" sets it)
var shell_beyond := 290.0        # ...and they are taken down beyond this
var _up: Dictionary = {}         # Vector2i -> true: every square with something built or half built on it. refresh() looks at these and at what is near a player, never at the whole map.
var foot_guard := true           # false: no_foot() says no everywhere (only for tools/foot_ways.gd to show its check can fail)
var lane_guard := true           # false: people walk the lanes and traffic neither slows nor honks for them (item 213; only for tools/road_walk.gd to show its check can fail)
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
var square_fade_old := false     # tools/heli_popin.gd --square-fade-old: squares switched in at once, the far level hidden the same frame (as before item 315; the check must FAIL)
var fault_far_first := false     # tools/ahead.gd --ahead-fault=far: a made fault, the reach ignored (the disc is the view) and the far squares built first (A4 must fail)
var _heights_jobs: Dictionary = {}   # Vector2i square -> {"task": WorkerThreadPool id, "job": its copies and, once done, its "out"}: a square's heights being worked out on another thread (item 23; _heights_start)
var ground_refused := {}             # L4 (M5): squares whose kept file's ground piece was refused for a line's hole, this run (tools/lines.gd)
var lines_box_off := OS.get_cmdline_user_args().has("--lines-break=box")   # made fault: no square builds the metro's box (tools/lines.gd's "walk it", "kept" and "cost" must FAIL)
var fault_keptback := OS.get_cmdline_user_args().has("--keptback-break")   # made fault: a square's file never asked for in play (tools/kept_back.gd must FAIL)
var fault_idle_tally := OS.get_cmdline_user_args().has("--keptback-break=idle")   # made fault (item 420): the idle bake's squares tallied with the loader's, as before (tools/kept_back.gd --keptback-stale must FAIL)
var bake := true                # the kept city (core/baked.gd; on by default since step 2): a square's street kept in a file under user://baked/ and read from it the next time, if its stamp is still the one this machine works out (F7); --bake=off reads and writes nothing
var broken_kinds: Dictionary = {}   # host: what each thing in broken_things was and the day it broke, {"cx,cz,n": {"id", "day"}} (kept in the world file, core/main.gd _keep_world; what machines share stays key to true)
var knock: Node = null           # a car knocks a street thing loose (core/knock.gd)
var bake_ahead: Node = null      # the bake on the title screen and when idle (core/bake_ahead.gd; null with --bake=off)
var square_file_log = null       # an Array while a tool measures (tools/ahead.gd --ahead-file): each square's file, [square, reading ms, stamp ms] (item 537)
var stamp_near_waits := false   # a tool's made fault (tools/ahead.gd --stamp-hole): a square missing beside a player waits for its stamp's files too
var _stamp_behind := false      # a square gave up waiting for its stamp's files: none waits until all that was asked for is back (item 537)
var _saving: Dictionary = {}     # squares whose files are being finished off on another thread: k -> stamp (_write_square)
var _file_behind := false        # a square's own file came too late: no more are asked for until all are in (_files_late)
var _stamp_out: Dictionary = {}  # squares begun and waiting for the files their stamps need: k -> true (item 537; _stamp_waiting)
var written: Dictionary = {}     # square -> the stamp of the file _write_square wrote for it this run (core/bake_ahead.gd takes its own out)
var bake_stats := {"read": 0, "kept": 0, "stale": 0, "refused": {}, "read_ms": 0.0, "read_most": 0.0, "read_most_at": ""}
var heights_on_main := false     # --heights=main (with any tool): a square's heights worked out on the main thread in two pieces, as before item 23, to compare
var _est: Dictionary = {}        # what a piece of block work takes: "piece|block|ways" (and "piece" alone) -> [mean, recent slowest] in ms (_fits, A7)
var fault_starve := false       # tools/ahead.gd --ahead-fault=starve: a made fault, a square begun is not finished first (A4's drops must come back)
var fault_ceiling := false       # tools/ahead.gd --ahead-fault=ceiling: a made fault, a piece is judged by its average alone, and a waking piece not at all (A7 must fail)
var surface_grid_always := "--surface-grid-always" in OS.get_cmdline_user_args()   # surface() always builds the whole grid, as before 2026-12-18 (_surface_direct)
var forced_budget_usec := 0      # tools/ahead.gd A8: when above 0, block work has this long a step, hurry or not
var supply := 0.0                # item 42: squares built a second by _work while squares were waiting, measured as it runs (0 = not yet: STREAM.feed)
var supply_secs := 0.0           # ...seconds of such work measured so far
var feed_now := 0.0              # ...and the feed it gives, as it stands (feed())
var fault_teleport_lead := false  # tools/arrive.gd --arrive-break=teleport (item 436): a jump under TELEPORT read as one step's speed, as before (ARRIVE RESPAWN must fail)
var fault_supply := false       # tools/ahead.gd --ahead-fault=supply: the feed held at STREAM.feed, as before item 42 (a made fault)
var _supply_clock := -1.0
var _supply_busy := false
var _work_loads := 0
var trim_until := 0.0            # (item 495) seconds on the clock until which refresh() takes down squares past the discs' reach, not past the keep margin: set when a guest leaves
var reach_cap := 0.0             # the self-correcting cap on every anchor's reach (0 = not set yet: the view)
var _movers: Dictionary = {}     # an anchor's key -> {"at", "vel", "t"}: where it was, its smoothed speed (see _anchor_list)
var _waiting_since: Dictionary = {}   # a square inside half its anchor's reach, still waiting -> when it began to wait
var _behind := false             # a square inside STREAM.behind of a reach is waiting (refresh decides): HURRY_BUDGET_USEC
var _stream_clock := -1.0
const FREE_PILE := 8              # more blocks than this waiting to be freed: one goes each step, whatever else is waiting
var _to_free: Array = []          # blocks taken down, hidden, waiting to be freed (or kept, item 381) a few at a time: [root, cell] (see _put_by)
var _kept: Dictionary = {}        # item 381: Vector2i -> {"root", "mb", "seen"}: squares taken down and kept out of the tree, to be put back at once (_keep, _take_kept)
var kept_mb := 0.0                # ...what they hold together, by each one's measure (megabytes)
var mb_of: Dictionary = {}        # Vector2i -> what square k took in memory as it was built (megabytes: the process's memory and the card's, before its first piece and after its last; tools/keep_squares.gd)
var frame_log: Array = []         # the pieces of block work done in the newest frame that did any, "name ms" (tools/arrive.gd prints them for a slow frame)
var frame_logged := -1            # ...and that frame
var _named_ms := 0.0             # the pieces' time added up: what is left of a long part of the city's step has no name yet (_name_rest)
const NAMED_MS := 12.0           # a part of the step with this much unnamed is named in the frame's log, so the lag report's "Doing" is never empty for it
var fault_unnamed := "--lagrec-break=parts" in OS.get_cmdline_user_args()   # neither is named, as before (L19 must FAIL)
var fault_stall_ms := 0          # tools/lag_recorder.gd (L19): the city's work and a kept file's opening each take this much longer
var fault_refused_unasked := false   # --bakefiles-fault=tally: a refused file is looked for only after it is read, and it is gone by then (tools/bake_files.gd must FAIL)
var _routes_frame := -1           # the frame a block's routes were last placed in, and how many were placed in it
var _routes_in_frame := 0
var _baking: Array = []          # blocks whose routes are being worked out on another thread: [mesh, cell, its waking, root id] (see _collect_routes)
var _splinter_mats: Dictionary = {}  # colour -> the material a broken thing's splinters are drawn with
var signal_step := 0             # green, amber, all red for each turn. Two turns go round three times, three turns twice. The host counts and tells everyone.
var signal_third := true         # the --ways check turns off the extra turn once to show that it fails
var _signal_phases: Dictionary = {}   # a junction with lights -> {each arm traffic comes in along: its turn}
var _signal_time := 0.0
var _signal_mats: Array = []     # [red, amber, green] for each turn, two sets for a two-phase junction and three more for a three-phase junction
const SIGNAL_ROUND := 18         # steps in the lights' whole round: three each for green, amber and all red, for six (two phases) and nine (three) at once
var _signal_root: Node3D
var _built_mask: Image           # one dot for each square of the extent: red where the real ground is built, green where a middle tile holds it (see FAR_COUNTRY_SHADER, core/middle.gd)
var _built_tex: ImageTexture
var _mask_box := Vector4.ZERO    # the mask's place on the map, as the shaders read it
var _near_in: Dictionary = {}    # square -> true: its real square's last piece is in (_far_show)
var mid_on: Dictionary = {}      # square -> true: a middle tile holds it just now (middle_cover)
var middle: Dictionary = {}      # the middle level's state (core/middle.gd, begin/update)
var _mask_stale := false
var far_ways: Dictionary = {}    # the map's ways seen from far off, one mesh (FarView.build_ways); {} for none
var far_groups: Dictionary = {}  # a group of cells (FarView.group_of) -> [the node of its cells' own stand-ins, the node of the group drawn whole, its cells]
var log_appear := false          # tools/drive_popin.gd: while true, appear_log gets [what, square, a middle tile held it, its far box showed] each time a near square is shown whole ("square") or a middle tile covers one ("middle")
var appear_log: Array = []


func setup(m: Node, map_def: Dictionary) -> void:
	main = m
	map = map_def
	broken_things = (Net.shared.get("broken_things", {}) as Dictionary).duplicate()
	square_fade_old = "--square-fade-old" in OS.get_cmdline_user_args()
	ahead_old = "--stream=old" in OS.get_cmdline_user_args()     # (with any tool: the loader as before item 8, to compare)
	heights_on_main = "--heights=main" in OS.get_cmdline_user_args()
	bake = not "--bake=off" in OS.get_cmdline_user_args()
	far_skirt = 0.0 if "--far-skirt-fault" in OS.get_cmdline_user_args() else FAR_SKIRT     # (tools/haze.gd: with no skirt its seam check must FAIL)
	_far_skirt_earth = not "--far-skirt-fault=earth" in OS.get_cmdline_user_args()
	_far_cut_off = "--far-cut-off" in OS.get_cmdline_user_args()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bake-dir="):
			Baked.tag = a.get_slice("=", 1)
		elif a == "--bake-fault=k3":
			Baked.fault_k3 = true
		elif a.begins_with("--stamp-fault="):
			Baked.fault_hash = a.get_slice("=", 1)
		elif a == "--bake-fault=k7":
			Baked.fault_k7 = true
	Batch.keep_places = bake
	fault_heights = "--heights-fault" in OS.get_cmdline_user_args()
	var own_stream: Dictionary = map.get("stream", {})
	for key in own_stream:
		if stream.has(key):
			stream[key] = float(own_stream[key])
	for a: String in OS.get_cmdline_user_args():     # --stream-keep_mb=0 (any tool): one of the STREAM numbers, for this run
		if a.begins_with("--stream-") and a.contains("=") and stream.has(a.trim_prefix("--stream-").get_slice("=", 0)):
			stream[a.trim_prefix("--stream-").get_slice("=", 0)] = a.get_slice("=", 1).to_float()
	_shape()                        # what the map makes each square of (core/city_shape.gd: in every kept square's stamp)
	_road_grid_of = -1
	_walk_junctions.clear()
	_walk_keys.clear()
	_build_sea()
	_build_far_country()
	_bank_samples.clear()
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
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--middle-fault="):
			Middle.fault = arg.get_slice("=", 1)
	if float(stream.get("middle_far", 0.0)) > 0.0 and not "--middle=off" in OS.get_cmdline_user_args():
		middle = Middle.begin(self)
	if not (map.get("street_things", true) is bool and not map.get("street_things", true)):
		for id: String in Mods.data("street"):       # ready before the first block needs them
			street_mesh(id)
	_stand_signals()
	if not Net.shared_changed.is_connected(_on_shared):
		Net.shared_changed.connect(_on_shared)
	_on_shared("signals", Net.shared.get("signals", 0))
	refresh(true)
	if bake:                               # the kept city baked on the title screen and when idle (core/bake_ahead.gd)
		bake_ahead = BakeAhead.new()
		bake_ahead.name = "BakeAhead"
		add_child(bake_ahead)
		bake_ahead.setup(self, main)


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
		var named := _named_ms
		var refresh_began := Time.get_ticks_usec()
		refresh(false, false)
		_name_rest("listing the squares", refresh_began, named)
		if not middle.is_empty():
			Middle.update(self, middle, _anchor_list().map(func(a): return a[0]))
	elif not middle.is_empty():
		Middle.update(self, middle, [], false)      # (each frame: tiles read are put in, more asked for)
	_track_movers(delta)
	var work_began := Time.get_ticks_usec()
	var had_named := _named_ms
	_work()
	_name_rest("the city's other work", work_began, had_named)
	stats["work_usec"] = int(stats.get("work_usec", 0)) + Time.get_ticks_usec() - work_began      # block work, added up (tools/cost_tour.gd)
	if _mask_stale:
		_mask_stale = false
		_built_tex.update(_built_mask)
	if not far_ways.is_empty() and far_ways["stale"]:
		far_ways["stale"] = false
		far_ways["tex"].update(far_ways["mask"])
	stats["slowest_refresh_ms"] = maxf(float(stats.get("slowest_refresh_ms", 0.0)), (Time.get_ticks_usec() - began) / 1000.0)
	stats["step_usec"] = int(stats.get("step_usec", 0)) + Time.get_ticks_usec() - began      # the city's whole step, added up (tools/longdrive.gd)


## The same point, lifted onto the ground: y becomes "this far above the ground here".
func ground(v: Vector3) -> Vector3:
	return Vector3(v.x, v.y + height(v.x, v.z), v.z)


## The same, onto what a walker stands on (item 807): a bridge's deck over the place, where the walker's footway
## lies nearer the deck's height (`near`) than the land's, else the land. (A street under an overpass keeps its
## walkers down on the street.)
func walk_ground(v: Vector3, near: float) -> Vector3:
	var deck: float = ways.deck_under(v.x, v.z) if ways != null else NAN
	var land := height(v.x, v.z)
	var y := deck if not is_nan(deck) and absf(deck - near) < absf(land - near) else land
	return Vector3(v.x, v.y + y, v.z)


## Is this place (its feet) on a bridge's deck, and not on the land under or beside one?
func on_deck(p: Vector3) -> bool:
	var deck: float = ways.deck_under(p.x, p.z) if ways != null else NAN
	return not is_nan(deck) and absf(deck - p.y) < 0.6


## A walker's own line beside a pavement's middle, `aside` of it at every place: as given on the land, and
## DECK_LINE of it on a deck and wherever its parapet carries on along the land, where 0.9 m either way is into
## the lamp posts or the parapet.
const DECK_LINE := 0.6
func walk_line(route: Array, aside: Vector3) -> Array:
	return route.map(func(p: Vector3) -> Vector3: return p + aside * (DECK_LINE if on_deck(p) or (ways != null and ways.rail_carried(p.x, p.z, BRIDGE_WALK_STEP)) else 1.0))


## M1 (the metro): is this point inside a line's box? {} if not, else {line, floor, roof}.
## city.height() and surface() go on meaning the land's top; only what puts a thing where a
## body is asks this, or stand_on.
func under_at(p: Vector3) -> Dictionary:
	if ways == null or ways.lines == null:
		return {}
	return ways.lines.under_at(p)


## Item 354: water by place. The surface of the water over point p, or -INF where p is in no water.
## Everything that asks "is this water" (swimming, a car flooding, the camera's tint, footsteps,
## a boat's hull) asks this, and the depth is water_over(p) - p.y. A point is in water only:
##   - not inside a sealed volume: a map's or block scene's dry box (core/dry.gd) or a metro line's
##     box or a station's hall (under_at()), even below a surface: the bed over a bore is solid;
##   - inside a body of water: a held sheet's box (a mill's pool, core/held_water.gd), or where the
##     ground (height()) is below the map's water there (the sea, a river, the canal, a "waters" lake).
##     A room under dry land is not in the sea, however deep it goes.
## At or above the surface the answer is the surface as water_at() gives it, so a height over the
## water reads as before. Dry.off (--dry-break) is the old answer: one level everywhere.
func water_over(p: Vector3) -> float:
	var held := HeldWater.level_at(p.x, p.z, -INF)
	var base := _base_water(p.x, p.z)
	var top := maxf(held, base)
	if p.y >= top or Dry.off:
		return top
	if Dry.has(p) or not under_at(p).is_empty():
		return -INF
	if held > base:
		return held                              # (a sheet's water is where its box is: the scene placed it)
	if height(p.x, p.z) >= base:
		return -INF                              # (dry land here: whatever is under it is no body of water)
	return base


## Is p inside a sealed volume: a line's box or a station's hall (under_at()), or a dry box of the map's or
## a block scene's (core/dry.gd)? A body there is under the land and meant to be: it is not lifted onto the
## land (core/player.gd). (Not turned off by --dry-break, which is about the water only.)
func sealed_at(p: Vector3) -> bool:
	return Dry.has(p, true) or not under_at(p).is_empty()


## The seabed's slab (_build_sea) is solid 40 m down under the whole map, so nothing falls out of the
## world; a body in a sealed volume deeper than the seabed (a station 25 m under a forecourt, a bore under
## a river) passes through it: the slab is left out of its collisions while it is in one there, and put
## back once it is not (item 354). Called each step by core/player.gd (this machine's own body) and
## core/vehicle.gd. Cheap above the seabed: only a body within SEABED_PASS of it or under asks sealed_at().
const SEABED_PASS := 3.0
var seabed_body: StaticBody3D
func pass_seabed(body: PhysicsBody3D) -> void:
	if seabed_body == null or body == null:
		return
	var through: bool = body.global_position.y < seabed + SEABED_PASS and sealed_at(body.global_position + Vector3.UP * 0.5)
	if through != body.has_meta("through_seabed"):
		if through:
			body.add_collision_exception_with(seabed_body)
			body.set_meta("through_seabed", true)
		else:
			body.remove_collision_exception_with(seabed_body)
			body.remove_meta("through_seabed")


## How deep p is under the water (water_over(p) - p.y): -INF where it is in none.
func water_depth_at(p: Vector3) -> float:
	var top := water_over(p)
	return top - p.y if top > -INF else -INF


## Is (x, z) in or within HOLE_MARGIN of a line's opening in the ground (a station's stair well, a tunnel's
## mouth)? A block's things are not put down there (item 352).
const HOLE_MARGIN := 3.0
var _holes_break := OS.get_cmdline_user_args().has("--station-break=things")   # made fault: tools/station.gd's "clear"
func _over_a_hole(x: float, z: float) -> bool:
	if _holes_break or ways == null or ways.lines == null:
		return false
	for d: Vector2 in [Vector2.ZERO, Vector2(HOLE_MARGIN, 0), Vector2(-HOLE_MARGIN, 0), Vector2(0, HOLE_MARGIN), Vector2(0, -HOLE_MARGIN)]:
		if not ways.lines.hole_at(x + d.x, z + d.y).is_empty():
			return true
	return false


## The floor someone at this point stands over: a line's box's floor if the point is inside
## one, else the built surface (M1).
func stand_on(p: Vector3) -> float:
	var u := under_at(p)
	return float(u["floor"]) if not u.is_empty() else surface(p.x, p.z)


## How high the ground you actually stand on is: the built surface, which is flat between
## the corners of its 2 m squares, where height() is the smooth shape it was made from.
## Things are stood on this, so nothing starts a hand's breadth inside a bank.
func surface(x: float, z: float) -> float:
	var k := Vector2i(roundi(x / cell_size), roundi(z / cell_size))
	var here = cell_at(k)
	if here == null:
		return height(x, z)
	if not (here as Dictionary).has("heights") and not surface_grid_always:
		return _surface_direct(k, x, z)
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


## surface() for a square whose heights grid is not worked out yet (it is, on another thread:
## item 23). The same triangle of the same 2 m grid, but only its three corners are worked
## out, with the height() each grid point is made of, so the answer is the grid's to a
## float's rounding. Before this, a fast drive asked for squares just ahead and paid 61 ms
## on this thread for each whole grid (the stutter in walaby's lag report of 2026-12-18).
## --surface-grid-always (surface_grid_always) puts the old way back, to compare.
func _surface_direct(k: Vector2i, x: float, z: float) -> float:
	var n := int(cell_size / STEP) + 7
	var x0 := k.x * cell_size - cell_size * 0.5 - 3.0 * STEP
	var z0 := k.y * cell_size - cell_size * 0.5 - 3.0 * STEP
	var u := (x - x0) / STEP
	var v := (z - z0) / STEP
	var i := clampi(int(u), 0, n - 2)
	var j := clampi(int(v), 0, n - 2)
	var fu := u - i
	var fv := v - j
	var a := height(x0 + i * STEP, z0 + j * STEP)
	var c := height(x0 + (i + 1) * STEP, z0 + (j + 1) * STEP)
	if fu >= fv:
		var b := height(x0 + (i + 1) * STEP, z0 + j * STEP)
		return a + (b - a) * fu + (c - b) * fv
	var dd := height(x0 + i * STEP, z0 + (j + 1) * STEP)
	return a + (dd - a) * fv + (c - dd) * fu


## 0 across the junction at one end of a cell, 1 across the junction at the other. A street
## eases into its slope, holds it steady, and eases out, so a steep street is no steeper
## than it has to be.
func _ramp(s: float) -> float:
	return _ramp_of(cell_size, s)


func cell_of(pos: Vector3) -> Vector2i:
	return Vector2i(roundi(pos.x / cell_size), roundi(pos.z / cell_size))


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
## How far free_spot() looks before it gives up and leaves the place as it was: past the middle of the biggest closed
## building there is (the glass works' warehouse in Oxgate, 158 by 194 m).
const STAND_LOOK := 100.0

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


## How high the road between two junctions is at a place on it: a bridge's deck where the
## stretch is one (height() knows the land only, and the land is far below a deck), the
## ground everywhere else.
func road_height(a: Vector2i, b: Vector2i, x: float, z: float) -> float:
	if is_way(a, b):
		return ways.height_on(a, b, x, z)
	return height(x, z)


## Directed closures shared by ambient drivers and distant stand-ins. A rule
## can change these without altering the map, player routing or baked squares.
var traffic_closures: Dictionary = {}


func traffic_closed(a: Vector2i, b: Vector2i) -> bool:
	var k := Vector4i(a.x, a.y, b.x, b.y)
	return traffic_closures.has(k) or (ways != null and ways.shut.has(k))   # (item 837: the map's own "traffic": false, apart from the rule's closures)


## Is the road between two junctions broken: a sheer drop in its carriageway, where the land
## falls BROKEN_DROP or more between two places BROKEN_STEP apart along it or across it (item 268,
## walaby's photos: the town street past the ditch line's mouth has the metro cut in its north
## lane, and traffic drove into it, tipped on its lip and hung over the portal). The game's own
## drivers (traffic, the bus) do not take or start on a broken road; a player still may. A deck is
## never broken (it is its own surface over whatever lies below). Worked out once a stretch,
## anywhere, built or not. --cutlip-break=lip (tools/cutlip.gd) says no road is broken, the fault.
const BROKEN_STEP := 2.0
const BROKEN_DROP := 1.5
var break_cutlip := OS.get_cmdline_user_args().has("--cutlip-break=lip")
var _broken: Dictionary = {}         # _road_key -> true or false
func road_broken(a: Vector2i, b: Vector2i) -> bool:
	if break_cutlip:
		return false
	var key := _road_key(a, b)
	if not _broken.has(key):
		_broken[key] = _find_drop(a, b) != Vector3.INF
	return _broken[key]


## Where the sheer drop in the road between two junctions is (see road_broken), Vector3.INF if none.
func _find_drop(a: Vector2i, b: Vector2i) -> Vector3:
	var way = way_of(a, b)
	if way != null and ways.is_deck(a, b):
		return Vector3.INF
	var fa: Vector2 = corner_flat(a)
	var fb: Vector2 = corner_flat(b)
	var length := fa.distance_to(fb)
	if length < 0.5:
		return Vector3.INF
	var along := (fb - fa) / length
	var across := Vector2(-along.y, along.x)
	var half: float = (float(way["width"]) * 0.5 if way != null else ROAD_HALF) - 1.0
	var offs: Array = []
	var o := -half
	while o < half + 0.01:
		offs.append(o)
		o += BROKEN_STEP
	var prev: Array = []
	var d := 1.0
	while d <= length - 1.0:
		var row: Array = []
		for off: float in offs:
			var p: Vector2 = fa + along * d + across * off
			var h: float = height(p.x, p.y)
			if not row.is_empty() and absf(h - float(row[-1])) >= BROKEN_DROP:
				return Vector3(p.x, h, p.y)
			if not prev.is_empty() and absf(h - float(prev[row.size()])) >= BROKEN_DROP:
				return Vector3(p.x, h, p.y)
			row.append(h)
		prev = row
		d += BROKEN_STEP
	return Vector3.INF


## Is there a line of either kind across the lane that runs from junction a into junction b?
func stop_line(a: Vector2i, b: Vector2i) -> bool:
	return _lane(a, b)[0] != ""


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


# The lights' turns are worked out as soon as the roads and the lights are known. Here, not in
# core/city_shape.gd: a change there makes every kept square on every player's machine stale.
func _build_roads() -> void:
	super()
	_set_signal_phases()


# Work out the turns once, when the roads are built. A place off the grid has
# a number for a key, so use the line of the road to tell which way it runs.
func _set_signal_phases() -> void:
	_signal_phases.clear()
	for j: Vector2i in signals:
		var six := signal_ways.has(j)
		var turns := {}
		var directions := {}
		for n: Vector2i in roads.get(j, []) + ways.into.get(j, []):      # (every road traffic can come in along, a ramp's named join too)
			directions[n] = (corner_flat(n) - corner_flat(j)).normalized()
		# A store's exit has a light even though town traffic can't use the road.
		for sr: Dictionary in store_roads:
			if sr["from"] == j:
				var exit: Vector2i = sr["to"]
				directions[exit] = (corner_flat(exit) - corner_flat(j)).normalized()
		# Start with the arms nearest the grid lines. An arm can share a
		# turn only if it lines up with every road already in that turn.
		var order := directions.keys()
		order.sort_custom(func(a, b):
			var left: Vector2 = directions[a].abs()
			var right: Vector2 = directions[b].abs()
			return maxf(left.x, left.y) > maxf(right.x, right.y))
		for n: Vector2i in order:
			var d: Vector2 = directions[n]
			var north_south := absf(d.y) >= absf(d.x)
			if six:
				turns[n] = 0 if is_way(n, j) else (1 if north_south else 2)
				continue
			var first := 0 if north_south != signals[j] else 1
			var free := [true, true]
			for other: Vector2i in turns:
				if turns[other] < 2 and absf(d.dot(directions[other])) < 0.9:
					free[turns[other]] = false
			if free[first]:
				turns[n] = first
			elif free[1 - first]:
				turns[n] = 1 - first
			else:
				turns[n] = 2
				signal_ways[j] = true
		_signal_phases[j] = turns


## Which turn of the lights at b is the road from a's. At a six-arm corner
## the way goes first. Elsewhere a road crossing both pairs goes last.
func signal_phase(a: Vector2i, b: Vector2i) -> int:
	if signal_third or not signal_ways.has(b):
		return _signal_phases[b].get(a, 0)
	# The test puts the extra road back with the streets it is nearest in line with.
	var d := corner_flat(b) - corner_flat(a)
	var north_south := absf(d.y) >= absf(d.x)
	return 1 if north_south else 2


## How long each part of the lights' round lasts, in seconds: [green, amber, all red].
func signal_times() -> Array:
	var lights = map.get("traffic_lights")
	if not lights is Dictionary:
		return [12.0, 3.0, 1.5]
	return [maxf(1.0, float(lights.get("green", 12.0))), maxf(0.5, float(lights.get("amber", 3.0))), maxf(0.0, float(lights.get("gap", 1.5)))]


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
## (item 270) Looked up in a grid of ROAD_BUCKET metres, each stretch listed in every bucket its box
## touches, ring by ring outwards from the place until the nearest found is nearer than the next ring
## could be: the same answer as a look at every stretch, which on base:region was some 3 ms a call,
## two calls a step for each swaying walker (core/npc.gd _sway), 7 ms a step a person at the Green.
## green_cost_fault (--green-cost-break, tools/green_cost.gd) looks at every stretch again.
const ROAD_BUCKET := 50.0
var _road_grid := {}                  # Vector2i bucket -> PackedInt32Array of stretches (road_segments() order) whose box touches it
var _road_grid_of := -1               # how many stretches the grid was made for
var _road_grid_lo := Vector2i.ZERO
var _road_grid_hi := Vector2i.ZERO
var cost_tour_fault := "--cost-tour-break" in OS.get_cmdline_user_args()      # (tools/cost_tour.gd's fault: a 10 ms wait in every frame's block work; item 367)
var green_cost_fault := "--green-cost-break" in OS.get_cmdline_user_args()      # (any run: tools/green_cost.gd's fault, or a check run with it to compare)

func _road_grid_make() -> void:
	var all := road_segments()
	_road_grid.clear()
	_road_grid_of = all.size()
	_road_grid_lo = Vector2i(1 << 30, 1 << 30)
	_road_grid_hi = -_road_grid_lo
	for i in all.size():
		var a := corner_flat(all[i][0])
		var b := corner_flat(all[i][1])
		var lo := Vector2i(floori(minf(a.x, b.x) / ROAD_BUCKET), floori(minf(a.y, b.y) / ROAD_BUCKET))
		var hi := Vector2i(floori(maxf(a.x, b.x) / ROAD_BUCKET), floori(maxf(a.y, b.y) / ROAD_BUCKET))
		_road_grid_lo = Vector2i(mini(_road_grid_lo.x, lo.x), mini(_road_grid_lo.y, lo.y))
		_road_grid_hi = Vector2i(maxi(_road_grid_hi.x, hi.x), maxi(_road_grid_hi.y, hi.y))
		for bx in range(lo.x, hi.x + 1):
			for bz in range(lo.y, hi.y + 1):
				var k := Vector2i(bx, bz)
				if not _road_grid.has(k):
					_road_grid[k] = PackedInt32Array()
				_road_grid[k].append(i)


func on_road(pos: Vector3) -> Dictionary:
	var all := road_segments()
	if all.is_empty() or green_cost_fault:
		return _on_road_every(pos)
	if _road_grid_of != all.size():
		_road_grid_make()
	var p := Vector2(pos.x, pos.z)
	var home := Vector2i(floori(p.x / ROAD_BUCKET), floori(p.y / ROAD_BUCKET))
	var most := maxi(maxi(absi(home.x - _road_grid_lo.x), absi(home.x - _road_grid_hi.x)), maxi(absi(home.y - _road_grid_lo.y), absi(home.y - _road_grid_hi.y)))
	var best_i := -1
	var best_d := INF
	var best_t := 0.0
	var seen := {}
	for r in most + 1:
		for bx in range(home.x - r, home.x + r + 1):
			var edge := absi(bx - home.x) == r
			var bz := home.y - r
			while bz <= home.y + r:
				var list = _road_grid.get(Vector2i(bx, bz))
				if list != null:
					for i: int in list:
						if seen.has(i):
							continue
						seen[i] = true
						var a := corner_flat(all[i][0])
						var along := corner_flat(all[i][1]) - a
						var t := clampf((p - a).dot(along) / maxf(along.length_squared(), 0.001), 0.0, 1.0)
						var d := p.distance_to(a + along * t)
						if d < best_d or (d == best_d and i < best_i):      # (the first in road_segments() order on a tie, as the look at every stretch)
							best_d = d
							best_i = i
							best_t = t
				bz += 1 if edge else 2 * r        # (inside the ring: an earlier ring's; only its top and bottom rows are new)
				if r == 0:
					break
		if best_i >= 0 and best_d < r * ROAD_BUCKET:
			break                      # anything not yet seen is at least r buckets off
	if best_i < 0:
		return {}
	var seg: Array = all[best_i]
	return {"ends": [seg[0], seg[1]], "t": best_t, "length": (corner_flat(seg[1]) - corner_flat(seg[0])).length(), "off": best_d,
		"point": corner_pos(seg[0]).lerp(corner_pos(seg[1]), best_t)}


## on_road by a look at every stretch on the map (as before item 270): the fault, and the grid's own test.
func _on_road_every(pos: Vector3) -> Dictionary:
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
## A driver also needs the directed junction IDs for signals and lane widths.
## An engaged driver supplies the junction ahead. Only that search has to
## honour traffic closures and approach the first junction facing forwards.
func route(from: Vector3, to: Vector3, shortest: bool = false, junctions = null, ahead = null) -> PackedVector3Array:
	if junctions != null:
		junctions.clear()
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
	var behind = null
	if ahead != null:
		a_on = a_on and ahead == a_ends[1]
		a_back = a_back and ahead == a_ends[0]
		if not a_on and not a_back:
			return out
		behind = a_ends[0] if a_on else a_ends[1]
		if traffic_closed(behind, ahead):
			return out
		# A pin behind us on this stretch requires a trip around the block.
		# The last partial stretch must obey the same rules as a full one.
		b_on = b_on and not traffic_closed(b_ends[0], b_ends[1]) and not (b_ends[0] == ahead and b_ends[1] == behind)
		b_back = b_back and not traffic_closed(b_ends[1], b_ends[0]) and not (b_ends[1] == ahead and b_ends[0] == behind)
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
			if ahead != null and ((j == ahead and n == behind) or traffic_closed(j, n)):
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
	if junctions != null:
		junctions.append_array(back)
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
	for bw: Array in bridge_walks():         # (item 807: a bridge's footway, while a square at either end of it is alive)
		for end: Vector2i in [bw[0], bw[2]]:
			var c = _have(end)
			if c != null and c["root"] != null and c["live"]:
				out.append(bw[1])
				break
	return out


## A block with "pavement_ring": false and no pavement path of its own, of a kind listed in
## mods/*/people/footways.json (a town's blocks on the land, Stanehollow's stone flags; not the
## airfield's or the moor's), is walked along the roads that pass it: for each stretch of a way people
## may walk beside, or of a street of the squares, a footway FOOTWAY_OUT metres past its lanes' edge on this block's side, kept
## inside the square and short of its corners by the same, walked out and back (a loop of two
## points). Without it nobody at all could be put on such a town's streets (P35, Iteration 319).
## Where the way's look (its district's dress, mods/*/ways/) draws a kerb and a pavement, the
## footway runs down the middle of that pavement, past the shoulder and the kerb, and its ends stop
## at the crossing road's kerb (item 249: Stanehollow's people walked 1.2 m past the lanes, on the
## paved shoulder, "on the side of the road instead of the sidewalks"); footway_on_flags false
## (--pavewalk-old) puts them back at the edge, for the check's made fault.
const FOOTWAY_OUT := 1.2
var footway_on_flags := true
const FOOTWAY_SHORTEST := 6.0
var _footway_list = null           # the kinds of mods/*/people/footways.json, read once

func _footway_kinds() -> Array:
	if _footway_list == null:
		_footway_list = []
		for file in Mods.data("people").values():
			if file is Dictionary and file.get("footways") is Array:
				for kind in file["footways"]:
					_footway_list.append(str(kind))
	return _footway_list

## The lane bands and footways need the same local junctions. Index by actual
## position (ways can have arbitrary keys), keeping road order for tied choices.
var _walk_junctions := {}
var _walk_keys: Array = []


func walk_junctions_near(k: Vector2i) -> Array:
	if _walk_keys.size() != roads.size():
		_walk_junctions.clear()
		_walk_keys = roads.keys()
		for i in _walk_keys.size():
			var p := corner_flat(_walk_keys[i])
			var bucket := Vector2i(roundi(p.x / cell_size), roundi(p.y / cell_size))
			if not _walk_junctions.has(bucket):
				_walk_junctions[bucket] = []
			_walk_junctions[bucket].append(i)
	# A point within 1.6 cells rounds to at most two cells away.
	var candidates: Array = []
	for x in range(k.x - 2, k.x + 3):
		for z in range(k.y - 2, k.y + 3):
			var bucket := Vector2i(x, z)
			if _walk_junctions.has(bucket):
				candidates.append_array(_walk_junctions[bucket])
	candidates.sort()
	var out: Array = []
	var reach := cell_size * 1.6
	var centre := Vector2(k) * cell_size
	for i in candidates:
		var j: Vector2i = _walk_keys[i]
		var p := corner_flat(j)
		if absf(p.x - centre.x) <= reach and absf(p.y - centre.y) <= reach:
			out.append(j)
	return out


func _footways(k: Vector2i, o: Vector3) -> Array:
	var out: Array = []
	var kinds: Array = map.get("no_foot_kinds", NO_FOOT_KINDS)
	var c := Vector2(o.x, o.z)
	var half := cell_size * 0.5
	# Every stretch of road about the square, a way's or a street of the squares (Stanehollow's
	# Back Walls are the squares' own streets): [a, b, half width, walked beside].
	var near_strips: Array = []
	var seen := {}
	for j: Vector2i in walk_junctions_near(k):
		var fa := corner_flat(j)
		for n: Vector2i in arms(j):
			var key := _road_key(j, n)
			if seen.has(key):
				continue
			seen[key] = true
			var w = way_of(j, n)
			var walked: bool = w == null or (not kinds.has(str(w.get("kind", ""))) and not (ways != null and ways.is_deck(j, n)))
			var way_half: float = float(w["width"]) * 0.5 if w != null else ROAD_HALF
			# [where the footway runs from the middle, how far its ends keep from the middle]
			var lie := Vector2(way_half + FOOTWAY_OUT, way_half + FOOTWAY_OUT)
			if footway_on_flags and w != null and ways != null:
				var look: Dictionary = ways.look_of(ways.look_name_at(j, n))
				if look.is_empty():
					look = ways.look_of(str(w.get("kind", "")))
				var kerb = look.get("kerb")
				if kerb is Dictionary and float(kerb.get("pavement", 0.0)) > 0.0:
					var to_kerb: float = way_half + ways.shoulder_of(w, look, 0.0) + float(kerb.get("width", 0.3))
					lie = Vector2(to_kerb + float(kerb["pavement"]) * 0.5, to_kerb + 0.2)
			near_strips.append([fa, corner_flat(n), way_half, walked, lie])
	for st: Array in near_strips:
		if not st[3]:
			continue
		var a: Vector2 = st[0]
		var b: Vector2 = st[1]
		if a.distance_to(b) < 0.5:
			continue
		var n := (b - a).normalized().orthogonal()
		if n.dot(c - a) < 0.0:
			n = -n
		var off: float = st[4].x
		var p0 := a + n * off
		var p1 := b + n * off
		# (kept to the square shrunk by `off`; a road on the square's edge puts its footway on that
		# box's own side, so a hair of room, or rounding leaves it a millionth outside and drops it)
		var t := _clip_box(p0 - c, p1 - c, half - off + 0.01)
		if t.y - t.x <= 0.0 or p0.distance_to(p1) * (t.y - t.x) < FOOTWAY_SHORTEST:
			continue
		var q0 := p0.lerp(p1, t.x)
		var q1 := p0.lerp(p1, t.y)
		# (each end drawn back until it is FOOTWAY_OUT clear of every road's lanes: a wider
		# street crossing at the corner reaches further in than this one's own width)
		var along := (q1 - q0).normalized()
		while q0.distance_to(q1) >= FOOTWAY_SHORTEST and not _off_lanes(q0, near_strips):
			q0 += along * 0.5
		while q0.distance_to(q1) >= FOOTWAY_SHORTEST and not _off_lanes(q1, near_strips):
			q1 -= along * 0.5
		if q0.distance_to(q1) < FOOTWAY_SHORTEST:
			continue
		out.append([ground(Vector3(q0.x, 0, q0.y)), ground(Vector3(q1.x, 0, q1.y))])
	return out


static func _off_lanes(p: Vector2, strips: Array) -> bool:
	for s: Array in strips:
		if p.distance_to(Geometry2D.get_closest_point_to_segment(p, s[0], s[1])) < minf(s[4].x, s[4].y) - 0.05:
			return false
	return true


## The part [t0, t1] of the segment a..b (about the square's centre) inside the box of half side h.
static func _clip_box(a: Vector2, b: Vector2, h: float) -> Vector2:
	var t0 := 0.0
	var t1 := 1.0
	var d := b - a
	for axis in 2:
		var p := a[axis]
		var v := d[axis]
		if absf(v) < 0.000001:
			if p < -h or p > h:
				return Vector2(1, 0)
			continue
		var ta := (-h - p) / v
		var tb := (h - p) / v
		t0 = maxf(t0, minf(ta, tb))
		t1 = minf(t1, maxf(ta, tb))
	return Vector2(t0, t1)


## A block's pavement loops, less any that cross a way nobody walks on (no_foot): a loop is
## walked round and round, so one that crosses a motorway is not walked at all.
## The corners a walk round block k's pavement turns at, from its middle. Beside a store's own road its lot has no pavement, so there
## the walk goes round the other three sides and back the same way.
func ring_corners(k: Vector2i, r: float) -> Array:
	var at := [Vector3(-r, 0, -r), Vector3(r, 0, -r), Vector3(r, 0, r), Vector3(-r, 0, r)]
	var own := store_road_by(k)
	if own.is_empty() or not own["lot"]:
		return at
	var first: int = [0, 2, 1, 3][own["side"]]          # the corner after the bare side, going round
	var three: Array = range(4).map(func(i): return at[(first + i) % 4])
	return three + [three[2], three[1]]


func _foot_loops(k: Vector2i, cell: Dictionary, r: float) -> Array:
	var out: Array = []
	var o := origin(k)
	if cell["block"].get("pavement_ring", true):
		var ring: Array = []
		for p: Vector3 in ring_corners(k, r):
			ring.append(ground(Vector3(o.x + p.x, 0, o.z + p.z)))
		out.append(ring)
	var own: Array = cell["block"].get("paths", {}).get("pavement", [])
	if own.size() >= 2:
		var loop: Array = []
		for p in own:
			loop.append(o + Vector3(p[0], p[1], p[2]))
		out.append(loop)
	if out.is_empty() and cell["block"].get("pavement_ring", true) == false and _footway_kinds().has(str(cell.get("block_id", ""))):
		out.append_array(_footways(k, o))
	# (a loop with a side that runs along a road's lanes is walking in the road, item 213: left
	# out, and a block left with none is walked beside its roads instead)
	if lane_guard and not out.is_empty():
		var most := _lane_loop_most()
		var kept: Array = out.filter(func(loop: Array) -> bool:
			for i in loop.size():
				if loop.size() == 2 and i == 1:
					break
				if lanes_between(loop[i], loop[(i + 1) % loop.size()], most):
					return false
			return true)
		if kept.size() < out.size():
			lane_loops_dropped += out.size() - kept.size()
			if kept.is_empty():
				kept = _footways(k, o)
		out = kept
	if ways != null and not _foot_bands(k).is_empty():
		out = out.filter(func(loop: Array) -> bool:
			for i in loop.size():
				if no_foot_between(loop[i], loop[(i + 1) % loop.size()]):
					return false
			return true)
	return out


## Item 807: a bridge is walked ("Nobody in the game walks over a bridge": _footways leaves every deck out). A
## way named in mods/*/people/footways.json "bridges", with a deck and a look that draws a kerb and a pavement,
## gets a footway down each pavement from one end of the way to the other (its approaches on the land as well as
## its deck), at the height of what is walked there: the deck's top and its kerb on a deck, the land elsewhere.
## Each side is one loop walked there and back (its places, then the same places home), handed out while the square
## at either end of the way on that side (a block's, where the pavements are) is alive. Each end is drawn back off any street
## it meets, to that street's pavement line, so the walkers' network (core/walk_net.gd) joins it to the pavements
## at both ends. --bridgewalk-break=joint draws the ends back BRIDGE_JOINT_BREAK m more: the joint is broken, and
## tools/bridge_walk.gd must FAIL. Each entry: [the square at its first end, loop, the square at its last end].
var bridge_joint := not OS.get_cmdline_user_args().has("--bridgewalk-break=joint")
const BRIDGE_JOINT_BREAK := 60.0
const BRIDGE_WALK_STEP := 5.0     # a place of the footway this often along the land, which is not flat
var _bridge_walks = null

func bridge_walks() -> Array:
	if _bridge_walks != null:
		return _bridge_walks
	_bridge_walks = []
	if ways == null:
		return _bridge_walks
	var names: Array = []
	for file in Mods.data("people").values():
		if file is Dictionary and file.get("bridges") is Array:
			names.append_array(file["bridges"])
	for w: Dictionary in ways.list:
		var keys: Array = w["keys"]
		if not names.has(str(w["name"])) or keys.size() < 2:
			continue
		var decked := false
		for n in keys.size() - 1:
			decked = decked or ways.is_deck(keys[n], keys[n + 1])
		var look: Dictionary = ways.look_of(ways.look_name_at(keys[0], keys[1]))
		if look.is_empty():
			look = ways.look_of(str(w["kind"]))
		var kerb = look.get("kerb")
		if not decked or not (kerb is Dictionary and float(kerb.get("pavement", 0.0)) > 0.0):
			push_warning("bridge walk %s: no deck, or its look draws no pavement: not walked" % w["name"])
			continue
		# (across the pavement as core/ways.gd draws it: kerb, then the verge, then the flags; the footway down
		# the flags' middle, kept far enough in that a walker's own line, 0.9 m either way, stays on them. On a deck
		# there is less room, and where its parapet carries on along the land: lamp posts or a barrier stand along the kerb
		# (ways.deck_kerbside) and the parapet's inner face is 0.53 m in from the edge, so there it lies midway between
		# the two, and a walker's own line is narrower: walk_line())
		var inner: float = float(w["width"]) * 0.5 + ways.shoulder_of(w, look, 0.0) + float(kerb.get("width", 0.3))
		var outer: float = inner + float(kerb["pavement"])
		var verge := 0.0
		if look.get("verge") is Dictionary:
			verge = clampf(float(look["verge"].get("width", 0.0)), 0.0, maxf(0.0, outer - inner - 0.5))
		var lie := clampf((inner + verge + outer) * 0.5, inner + 1.0, outer - 1.1)
		var lie_deck: float = (inner + ways.deck_kerbside(look) + outer - 0.53) * 0.5
		var rise := float(kerb.get("height", 0.15))
		for s: float in [-1.0, 1.0]:
			var line: Array = []
			for n in keys.size() - 1:
				var a: Vector2i = keys[n]
				var b: Vector2i = keys[n + 1]
				var fa := corner_flat(a)
				var fb := corner_flat(b)
				if fa.distance_to(fb) < 0.5:
					continue
				var deck: bool = ways.is_deck(a, b)
				var across := (fb - fa).normalized().orthogonal() * s
				var side := across * (lie_deck if deck else lie)
				var cuts := 1 if deck else maxi(1, ceili(fa.distance_to(fb) / BRIDGE_WALK_STEP))
				for i in range(0 if line.is_empty() else 1, cuts + 1):
					var at_deck: bool = deck or (i == cuts and n + 2 < keys.size() and ways.is_deck(b, keys[n + 2]))
					var c := fa.lerp(fb, float(i) / cuts)
					var q := c + (across * lie_deck if at_deck or ways.rail_carried(c.x, c.y, BRIDGE_WALK_STEP) else side)
					var y: float = ways.height_on(a, b, q.x, q.y) + ways.deck_lift + rise if deck else height(q.x, q.y)
					line.append(Vector3(q.x, y, q.y))
			line = _trim_walk(line, _walk_end_pull(keys[0], keys[1]), false)
			line = _trim_walk(line, _walk_end_pull(keys[keys.size() - 1], keys[keys.size() - 2]), true)
			for piece: Array in _walk_pieces(line):
				var loop: Array = piece.duplicate()
				for i in range(piece.size() - 2, 0, -1):
					loop.append(piece[i])          # (home the same way: a loop's last side runs back to its first place)
				_bridge_walks.append([cell_of(piece[0]), loop, cell_of(piece[piece.size() - 1])])
	return _bridge_walks


## A bridge's footway cut where it runs through another road's lanes (a side road meeting it along the way: a
## walker's lane guard turns them back at the kerb, core/npc.gd _lane_look): the pieces either
## side, each drawn back BRIDGE_WALK_KERB m off those lanes, so the walkers' network joins them as a crossing, where
## they look for traffic first, as from one block's pavement to the next. Pieces under BRIDGE_WALK_STEP are dropped.
const BRIDGE_WALK_KERB := 2.0
func _walk_pieces(line: Array) -> Array:
	var dense: Array = []                  # [place, in another road's lanes]
	for i in line.size() - 1:
		var a: Vector3 = line[i]
		var b: Vector3 = line[i + 1]
		var n := maxi(1, ceili(a.distance_to(b) / 0.5))
		for j in range(0 if i == 0 else 1, n + 1):
			var p := a.lerp(b, float(j) / n)
			dense.append([p, j == 0 or j == n, in_lanes(p)])
	var pieces: Array = []
	var run: Array = []
	for d: Array in dense + [[Vector3.ZERO, true, true]]:
		if not d[2]:
			run.append(d)
			continue
		if run.size() >= 2:
			var pts: Array = []
			for k in run.size():
				if run[k][1] or k == 0 or k == run.size() - 1 or k % 10 == 0:
					pts.append(run[k][0])   # (the line's own places, and one every 5 m between)
			if run.size() < dense.size():
				if run[0] != dense[0]:
					pts = _trim_walk(pts, BRIDGE_WALK_KERB, false)
				if d != [Vector3.ZERO, true, true]:
					pts = _trim_walk(pts, BRIDGE_WALK_KERB, true)
			var long := 0.0
			for k in pts.size() - 1:
				long += (pts[k] as Vector3).distance_to(pts[k + 1])
			if pts.size() >= 2 and long >= BRIDGE_WALK_STEP:
				pieces.append(pts)
		run = []
	return pieces


## How far a bridge's footway stops short of its way's end at junction j (n: the way's next place): to the
## pavement line of the widest other road there, ROAD_HALF + 2 m from its middle as a block's ring lies; 0 at a
## bare end.
func _walk_end_pull(j: Vector2i, n: Vector2i) -> float:
	var most := 0.0
	for m: Vector2i in arms(j):
		if m == n:
			continue
		var w = way_of(j, m)
		most = maxf(most, (float(w["width"]) * 0.5 if w != null else ROAD_HALF) + 2.0)
	if not bridge_joint:
		most += BRIDGE_JOINT_BREAK
	return most


## The polyline less `d` metres off its start (or its end).
static func _trim_walk(line: Array, d: float, from_end: bool) -> Array:
	var pts: Array = line.duplicate()
	if from_end:
		pts.reverse()
	while d > 0.0 and pts.size() >= 2:
		var seg_len: float = Vector2(pts[1].x - pts[0].x, pts[1].z - pts[0].z).length()
		if seg_len > d:
			pts[0] = (pts[0] as Vector3).lerp(pts[1], d / seg_len)
			break
		d -= seg_len
		pts.remove_at(0)
	if pts.size() < 2:
		return []
	if from_end:
		pts.reverse()
	return pts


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


## A player was put somewhere (player.teleport, item 436): their speed on the map starts
## again from 0 there, so the jump is not read as speed and the disc not centred past them.
func note_guest_left() -> void:
	trim_until = Time.get_ticks_msec() / 1000.0 + 2.0


func note_teleport(who: Node3D) -> void:
	if who == null or fault_teleport_lead:
		return
	_movers["p%d" % who.get_instance_id()] = {"at": who.global_position, "vel": Vector3.ZERO}


## Every physics step: each anchor's speed on the map, smoothed over STREAM.smooth_secs.
## A step longer than JUMP_STEP (or 140 m/s for the step, if more) is a jump, not a speed
## (item 436: a 140 m respawn, under TELEPORT, read as 8400 m/s and queued 80 squares); a
## guest's respawn reaches the host this way, with no note_teleport.
func _track_movers(delta: float) -> void:
	var seen := {}
	var k := minf(1.0, delta / maxf(0.01, float(stream["smooth_secs"])))
	for a: Array in _anchor_list():
		var key: String = a[1]
		var at: Vector3 = a[0]
		seen[key] = true
		var m: Dictionary = _movers.get(key, {})
		var jump := TELEPORT if fault_teleport_lead else maxf(JUMP_STEP, 140.0 * delta)
		if m.is_empty() or (at - (m["at"] as Vector3)).length() > jump:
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
	var trim_band: bool = now < trim_until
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
				# This one square is deliberately outside the loaded area. A refresh
				# must not throw away its progress every quarter second at rest.
				if bake_ahead != null and bake_ahead.mine == k and bake_ahead.stage in ["dear", "idle"] and bake_ahead.can_idle(shells):
					continue
				_drop_build(k)
		elif past > (0.0 if trim_band else SHELL_KEEP):
			_unload(k)               # (item 495: for a moment after a guest leaves, the keep margin is not kept: what only its disc built goes, not left half a SHELL_KEEP round the others)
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
	# forgotten: asked about again, it is made again the same. Not while its square is kept in
	# memory (item 416): put back, it was woken on a new cell with no heights, and working them
	# out again on the main thread made each such wake's "routes: reading shapes" 17 to 28 ms.
	# Nor while it waits in the pile to be freed or kept (_free_one would keep it under a new cell).
	if not _open.is_empty():
		var piled := {}
		for p: Array in _to_free:
			piled[p[1]] = true
		var gone: Array = []
		for k: Vector2i in _open:
			var cell: Dictionary = _open[k]
			if cell["root"] == null and not _kept.has(k) and not piled.has(k) and not cell.has("building") and not cell["live"] and not cell.has("waking") and (cell["stash"] as Array).is_empty() \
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
	if cost_tour_fault:
		var stall := Time.get_ticks_usec()
		while Time.get_ticks_usec() - stall < 10000:
			pass                     # (tools/cost_tour.gd's fault: 10 ms of every frame's block work spent waiting)
	if fault_stall_ms > 0:
		OS.delay_msec(fault_stall_ms)
	_measure_supply()
	if _to_free.size() > FREE_PILE:
		_free_one()                  # (driving on, blocks always waking: the pile is kept short)
	if not _heights_jobs.is_empty():
		_heights_reap_all()          # squares' heights back from the other thread (item 23)
	for k: Vector2i in _saving.keys():
		var err := Baked.saved(Baked.path_of(self, k))
		if err != ERR_BUSY:
			if err == OK:
				written[k] = _saving[k]
			_saving.erase(k)
	Baked.file_pump()                # the squares' own kept files, read there too
	Baked.hash_pump()                # the files the squares' stamps need, hashed on another thread (item 537)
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
	if first and bake_ahead != null and forced_budget_usec <= 0:
		var idle_began := Time.get_ticks_usec()
		var named := _named_ms
		bake_ahead.idle(int(float(stream["ceiling_ms"]) * 1000.0))   # nothing waited: the kept city bakes a piece (core/bake_ahead.gd)
		_name_rest("the idle bake", idle_began, named)
	while not _to_free.is_empty() and Time.get_ticks_usec() - began < budget and not _hurry and not _waking_near():
		_free_one()                  # blocks left behind go once somebody's arrival has had what it needs


## The process's memory and the card's, in bytes (item 381's measure of a square; the card's is 0 with no window).
func _mem_now() -> int:
	return OS.get_static_memory_usage() + int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED))


## Frees (or keeps, item 381) the oldest block taken down (see _put_by).
func _free_one() -> void:
	var gone: Array = _to_free.pop_front()
	if is_instance_valid(gone[0]):
		var began := Time.get_ticks_usec()
		if float(stream["keep_mb"]) > 0.0 and gone.size() > 2 and gone[2] and not _kept.has(gone[1]) and cell_at(gone[1])["root"] == null and not cell_at(gone[1]).has("building"):
			_keep(gone[0], gone[1])
			_piece_took("keeping", gone[1], began)
			return
		(gone[0] as Node).free()
		_piece_took("freeing", gone[1], began)
		stats["freed"] = int(stats.get("freed", 0)) + 1


## Item 381: a square taken down goes out of the tree (no drawing, no physics, in no group) and is
## kept, up to STREAM.keep_mb of them; the least lately seen are freed first.
func _keep(root: Node3D, k: Vector2i) -> void:
	root.get_parent().remove_child(root)
	var mb := float(mb_of.get(k, 0.0))
	_kept[k] = {"root": root, "mb": mb, "seen": Time.get_ticks_msec()}
	kept_mb += mb
	stats["kept_away"] = int(stats.get("kept_away", 0)) + 1
	stats["kept_most"] = maxi(int(stats.get("kept_most", 0)), _kept.size())
	while kept_mb > float(stream["keep_mb"]) and not _kept.is_empty():
		var oldest: Vector2i = k
		var when := INF
		for o: Vector2i in _kept:
			if float(_kept[o]["seen"]) < when:
				when = float(_kept[o]["seen"])
				oldest = o
		_unkeep(oldest).free()
		stats["freed"] = int(stats.get("freed", 0)) + 1
		stats["kept_freed"] = int(stats.get("kept_freed", 0)) + 1
	stats["kept_mb_most"] = maxf(float(stats.get("kept_mb_most", 0.0)), kept_mb)


func _unkeep(k: Vector2i) -> Node3D:
	var e: Dictionary = _kept[k]
	_kept.erase(k)
	kept_mb = maxf(kept_mb - float(e["mb"]), 0.0)
	return e["root"]


## Item 381: square k as it was taken down, if it is kept (or still waiting in the pile to be freed):
## back in the tree and shown at once, nothing built or read. False when there is none.
func _take_kept(k: Vector2i) -> bool:
	var root: Node3D = null
	var began := Time.get_ticks_usec()
	if _kept.has(k):
		root = _unkeep(k)
		main.world.add_child(root)
	else:
		for i in _to_free.size():
			if _to_free[i][1] == k and is_instance_valid(_to_free[i][0]) and (_to_free[i].size() < 3 or _to_free[i][2]):
				root = _to_free[i][0]
				_to_free.remove_at(i)
				break
	if root == null:
		return false
	var cell: Dictionary = cell_at(k)
	root.name = "Cell_%d_%d" % [k.x, k.y]
	root.visible = true
	cell["root"] = root
	cell["lit"] = false
	_light_cell(k)               # (its lamps as they were when it went: off now; refresh() lights them if somebody is near)
	_up[k] = true
	var old_fade: Node = root.get_node_or_null("SquareFade")
	if old_fade != null:         # (taken down while it faded in: made whole, so the new fade reads each piece's own transparency)
		old_fade.call("_apply", 0.0)
		root.remove_child(old_fade)
		old_fade.free()
	if not _fade_square(k, root):  # (item 0, the sweep's helipopin: put back at once, a kept square popped in 900 m off from the air, 430 a minute; it fades in like one built)
		_far_show(k, false)
	var mine := "%d,%d," % [k.x, k.y]
	for key: String in broken_things:         # (broken by somebody else while this machine kept the square in memory)
		if key.begins_with(mine):
			_take_out(key, true)
	_piece_took("putting back", k, began)
	stats["from_memory"] = int(stats.get("from_memory", 0)) + 1
	_note_job("put back %s from memory" % k)
	Hooks.emit("cell_loaded", {"cell": k, "from_memory": true})
	return true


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
			if (stamp_near_waits and _stamp_waiting(k)) or _heights_waiting(k) or _models_waiting(k) or _ground_waiting(k):
				continue                     # its heights (or its models, or its ground's points) are being worked out on another thread: back next frame
			if not stamp_near_waits:
				_stamp_out.erase(k)          # (item 537: not for its stamp's files: a player put here is held for its ground two seconds at most, player.gd)
			if not _fits(k, left):
				return false
			if _build_step(k, not stamp_near_waits):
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
		if cell_at(k)["root"] != null or _stamp_waiting(k) or _heights_waiting(k) or _models_waiting(k) or _ground_waiting(k):
			continue
		if not _fits(k, left):
			return false
		if _build_step(k):
			_work_loads += 1
		return true
	return false


## Square k's ground points, begun on another thread at "heights 2", not made yet (item 60: the
## "ground" piece came straight after in the same frame and waited for them, 9 to 22 ms on a busy
## machine). The loader goes on to another square and comes back next frame.
func _ground_waiting(k: Vector2i) -> bool:
	var cell: Dictionary = cell_at(k)
	if not cell.has("building") or not cell["building"].has("ground_task"):
		return false
	return not WorkerThreadPool.is_task_completed(int(cell["building"]["ground_task"]))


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
	if piece == "" and _stamp_out.has(k) and _stamp_waiting(k):
		return false                 # (the idle bake asks only this before its square's next piece: item 537)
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


## The key in _est that square k's next piece is judged by (_fits): its own kind's, or the piece's over all squares.
func _next_kind(k: Vector2i) -> String:
	var cell: Dictionary = cell_at(k)
	var piece: String = BUILD_PIECES[int(cell["building"]["stage"]) if cell.has("building") else 0]
	var own := _est_key(piece, k)
	return own if _est.has(own) else piece


## What square k's next piece has lately taken, ms (0: not known).
func _next_took(k: Vector2i) -> float:
	var e: Array = _est.get(_next_kind(k), [])
	return 0.0 if e.is_empty() else float(e[0])


## That reading worth a fifth less (core/bake_ahead.gd passed the square over for it, and so did not measure it again).
func _next_fades(k: Vector2i) -> void:
	var e: Array = _est.get(_next_kind(k), [])
	if not e.is_empty():
		e[0] = float(e[0]) * 0.8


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
	_named_ms += ms
	var parts := ""
	if piece == "heights" and ms >= NAMED_MS and not fault_unnamed and cell_at(k).has("building"):
		parts = " [%s]" % cell_at(k)["building"].get("heights_parts", "its stamp's files asked for")
	_frame_note("%s %.0f" % [piece, ms] if ms < 5.0 else "%s %.0f (%s)%s" % [piece, ms, cell_at(k)["block_id"], parts])
	return ms


func _frame_note(what: String) -> void:
	var frame := Engine.get_process_frames()
	if frame != frame_logged:
		frame_logged = frame
		frame_log = []
	frame_log.append(what)


## What a part of the step begun at `began` (usec) took beside the pieces it did (`named`: _named_ms as it began),
## put in the frame's log when it is long. walaby's 0.1.899 stood 509 ms at Oxgate's edge in a step nothing named.
func _name_rest(what: String, began: int, named: float) -> void:
	var rest := (Time.get_ticks_usec() - began) / 1000.0 - (_named_ms - named)
	if rest >= NAMED_MS and not fault_unnamed:
		_frame_note("%s %.0f" % [what, rest])
		_named_ms += rest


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
	while not _build_step(k, true):
		pass


## The next piece of building a block. True once the block is finished. Until then the
## half-built block is kept out of sight in cell["building"], and cell["root"] stays null.
## `at_once`: it is wanted now, so it does not wait for its stamp's files (item 537).
func _build_step(k: Vector2i, at_once: bool = false) -> bool:
	var cell: Dictionary = cell_at(k)
	if not cell.has("building") and _take_kept(k):
		return true                  # (item 381: kept since it was taken down, put back as it was)
	var mem0 := _mem_now()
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
		"heights" when bake and not at_once and not b.has("stamp_files") and _stamp_ask(k, b):
			more = true              # (item 537: the files its stamp needs are being hashed on another thread: back when they are here)
		"heights":
			_stamp_out.erase(k)
			var t_file := Time.get_ticks_usec()
			if bake:
				_square_file(k, b)   # the square's file, if it is kept and its stamp holds (core/baked.gd, F7): its heights taken from it (F5)
			var t_start := Time.get_ticks_usec()
			_heights_start(k)        # the shape of the land here, worked out on another thread (item 23) and kept for everything after
			var t_models := Time.get_ticks_usec()
			b["models"] = _models_want(k)    # and the models it will draw, read on another thread the first time (item 38; _models_waiting)
			var t_end := Time.get_ticks_usec()
			if t_end - t_file >= int(NAMED_MS * 1000.0):      # (said in the lag report: which part of a long one it was)
				var fp: Array = b.get("file_parts", [0.0, 0.0])
				b["heights_parts"] = "kept file opened %.0f, stamp %.0f, ground copied %.0f, models asked for %.0f" % [fp[0], fp[1], (t_models - t_start) / 1000.0, (t_end - t_models) / 1000.0]
			if t_end - t_file > int(float(stats.get("heights_piece_most_us", 0.0))):   # (item 537, run 2: the piece's slowest, by part)
				stats["heights_piece_most_us"] = t_end - t_file
				stats["heights_piece_most"] = "%s %s: the kept file read %.1f ms, its stamp worked out %.1f ms, snap and job begun %.1f ms, models listed and asked for %.1f ms" % [
					str(k), str(cell.get("block_id", "?")), float((b.get("file_parts", [0.0, 0.0]) as Array)[0]), float((b.get("file_parts", [0.0, 0.0]) as Array)[1]), (t_models - t_start) / 1000.0, (t_end - t_models) / 1000.0]
		"heights 2":
			_heights_finish(k)
			if not heights_on_main:  # the ground's points made from them on another thread (F5), taken at "ground"
				var job := {"h": cell["heights"], "cs": cell_size}
				b["ground_job"] = job
				b["ground_task"] = WorkerThreadPool.add_task(_ground_job.bind(job), false, "ground %s" % k)
		"ground":
			var made = null
			if b.has("ground_task"):
				WorkerThreadPool.wait_for_task_completion(int(b["ground_task"]))
				b.erase("ground_task")
				made = b["ground_job"]["out"]
			var f = b.get("file")
			if f != null and not f.ground.is_empty() and not ground_holes(k).is_empty():
				f = null                 # M5: a square with a hole has its own ground; the kept file's ground piece is refused, built live
				bake_stats["refused"]["ground: a line's hole"] = int(bake_stats["refused"].get("ground: a line's hole", 0)) + 1
				ground_refused[k] = true
			_build_terrain(k, root, made, f.ground if f != null and not f.ground.is_empty() else null)
		"solid":
			_build_ground_solid(k, root)
		"street":
			# The plain strip of a way that lies here, and its deck made solid, a part a frame
			# (item 39: the circle's square was 300 ms in one): the stage stays "street" until done.
			if not b.has("ways_job"):
				b["ways_job"] = {}
				if ways != null and not (bake and not ways.keep_drawn and _street_from_file(k, root, b)):   # (a check that reads what build() drew builds it)
					b["ways_had"] = root.get_child_count()
					b["ways_job"] = ways.build_begin(k, root)
					if (b["ways_job"] as Dictionary).is_empty() and bake and not ways.keep_drawn:
						_keep_street(k, root, [])     # (a listed square with no way: its heights and its ground's look kept all the same)
			var job: Dictionary = b["ways_job"]
			if not job.is_empty() and not ways.build_more(job, 1 << 40 if ahead_old or fault_street_whole else int(float(stream["street_slice_ms"]) * 1000.0)):
				more = true
			elif not job.is_empty():
				_note_street_job(k, job)
				if bake:
					_keep_street(k, root, root.get_children().slice(int(b["ways_had"])))   # (read off now; written after the street things, in a slice of its own)
		"street things":             # (a piece of its own since Iteration 158: with the ways, a motorway's square came to 10 to 20 ms in one frame)
			if b.get("file") != null:
				_things_from_file(k, root, b["file"])
			else:
				var had := root.get_child_count()
				_street_lamps(k, root)
				_stand_street_things(k, root)
				if b.has("keep"):        # (the square is being kept: its street things read off what was just made)
					var why := Baked.read_things(self, k, root, root.get_children().slice(had), b["keep"])
					if why != "":
						bake_stats["refused"][why] = int(bake_stats["refused"].get(why, 0)) + 1
						b.erase("keep")
		"buildings":
			var f = b.get("file")
			if f != null and f.buildings_kept:
				# The kept city (Iteration 213): put back from the file a share a frame, as built live
				# (buildings_slice_ms), then its rooms lit as built live has them.
				if not _buildings_from_file(k, root, f, b, began):
					more = true
			else:
				# A block's buildings, a few a frame (item 60: a block of bungalows was 12 to 13 ms in
				# one, past the frame's 12): the stage stays "buildings" until they are joined into their
				# mesh and the scene's pieces are stood. Part of a frame's share is begun while
				# buildings_slice_ms of it is left (--stream-buildings_slice_ms=1000: in one, as before).
				var slice := int(float(stream.get("buildings_slice_ms", 4.0)) * 1000.0)
				if ahead_old:
					slice = 1 << 40
				var full := slice
				if not b.has("bld_job"):
					b["bld_had"] = root.get_child_count()
					b["bld_job"] = MapBuilder.build_begin(_on_land(k), root)
					slice -= Time.get_ticks_usec() - began       # (the block stood on its land is part of this frame's share)
				var bj: Dictionary = b["bld_job"]
				if not bj["done"]:
					more = not MapBuilder.build_more(bj, slice)
				if not more:                 # a block scene's pieces: the scene made, then a piece a part (core/block_scene.gd)
					if not b.has("pc_job"):
						b["pc_job"] = BlockScene.pieces_begin(cell["block"])
					var pj: Dictionary = b["pc_job"]
					var left := full - (Time.get_ticks_usec() - began)
					if not pj["done"] and (left <= 0 or not BlockScene.pieces_more(pj, left)):
						more = true
				if not more:
					_stand_pieces(k, root, b["pc_job"]["out"])
					get_tree().process_frame.connect(BlockMerge.later(root.get_instance_id()), CONNECT_ONE_SHOT)      # (item 280: next frame, after NightGlass has lit its glass)
					_light_rooms(root, cell.get("lit", false))
					_note_buildings_job(k, bj)
					if b.has("keep"):    # (the square is being kept: its buildings read off what was just made; refused, the rest is kept all the same)
						var why := Baked.read_buildings(self, k, root, root.get_children().slice(int(b["bld_had"])), b["keep"])
						if why != "":
							bake_stats["refused"]["buildings: " + why] = int(bake_stats["refused"].get("buildings: " + why, 0)) + 1
		"trees":
			if b.get("trees_keep", false):
				_write_square(k, b)      # (a slice of its own: up to 5 ms to write; after the trees since Iteration 201)
			elif b.get("file") != null:
				_trees_from_file(k, root, b["file"])
			else:
				var had := root.get_child_count()
				_scatter(k, root)
				if b.has("keep"):        # (the square is being kept: its trees read off what was just made, and the file written next slice)
					var why := Baked.read_trees(self, k, root, root.get_children().slice(had), b["keep"])
					if why != "":
						bake_stats["refused"][why] = int(bake_stats["refused"].get(why, 0)) + 1
						b.erase("keep")
					else:
						b["trees_keep"] = true
						more = true
		"lines":                     # the metro's box (M6): never read into the kept file, built after it either way
			if ways != null and ways.lines != null and not lines_box_off:
				var made: Dictionary = ways.lines.build_box(k, root, root.position, cell_size)
				if int(made["pieces"]) > 0:      # (what it made, its time, and whether the rest came from the kept file: tools/lines.gd)
					root.set_meta("lines_box", made.merged({"from_file": b.get("file") != null, "ms": (Time.get_ticks_usec() - began) / 1000.0}))
				var more_made: Dictionary = ways.lines.build_stations(k, root, root.position, cell_size)     # L4: the stand-in stations and the portals' headwalls whose place is here
				if int(more_made["stations"]) + int(more_made["portals"]) > 0:
					root.set_meta("lines_stations", more_made)
	var ms := _piece_took(piece, k, began)
	b["mem"] = float(b.get("mem", 0.0)) + float(_mem_now() - mem0)     # (item 381: what its pieces took in memory, measured round each on the main thread)
	b["ms"] += ms
	b["parts"].append("%s %.1f" % [piece, ms])
	if more:
		stats["extra_steps"] = int(stats.get("extra_steps", 0)) + 1     # (a piece that took another slice: a street over several frames, a kept square's write)
		return false
	b["stage"] += 1
	if int(b["stage"]) < BUILD_PIECES.size():
		return false
	cell.erase("building")
	cell["root"] = root
	root.visible = true
	mb_of[k] = maxf(float(b["mem"]) / 1048576.0, 0.0)
	stats["built_mb"] = float(stats.get("built_mb", 0.0)) + float(mb_of[k])
	stats["built_n"] = int(stats.get("built_n", 0)) + 1
	# How long building blocks takes, and which was slowest (and where its time went): the travel tool reports it.
	stats["load_ms"] = float(stats.get("load_ms", 0.0)) + float(b["ms"])
	if float(b["ms"]) > float(stats.get("slowest_ms", 0.0)):
		stats["slowest_ms"] = float(b["ms"])
		stats["slowest"] = "%s at %s: %s ms" % [cell["block_id"], k, ", ".join(b["parts"])]
	if log_appear:
		appear_log.append(["square", k, mid_on.has(k), far.has(k) and far[k].visible])
	if not _fade_square(k, root):
		_far_show(k, false)
	stats["loads"] += 1
	# Item 380: each square finished counted as read from its kept file or built live, and why, so that
	# a lag report can tell them apart (its block work is the same in both; only the street's read is one frame).
	# Item 420: a square the idle bake (core/bake_ahead.gd) built far off, a piece a frame while nobody
	# moved, is tallied apart ("idle_live"): counted with the loader's, it filled a four-hour lag report's
	# "built live, stale" with squares nobody rode past (walaby's 0.564 report).
	var idle_bake: bool = bake_ahead != null and bake_ahead.mine == k and not fault_idle_tally
	var how := "from its kept file" if b.get("file") != null else "live (%s)" % b.get("live_why", "the kept city off" if not bake else "no file asked for")
	if idle_bake:
		how += ", by the idle bake"
	if b.get("file") != null:
		bake_stats["idle_read" if idle_bake else "squares_read"] = int(bake_stats.get("idle_read" if idle_bake else "squares_read", 0)) + 1
	else:
		var live: Dictionary = bake_stats.get("idle_live" if idle_bake else "live", {})
		live[b.get("live_why", "off")] = int(live.get(b.get("live_why", "off"), 0)) + 1
		bake_stats["idle_live" if idle_bake else "live"] = live
	_note_job("built %s %s in %.0f ms, %s" % [cell["block_id"], k, float(b["ms"]), how])
	Hooks.emit("cell_loaded", {"cell": k})
	return true


## Item 315: a square just shown, where it can be seen (further than STREAM.square_fade_beyond
## from every player, outside opaque fog's cover), comes in see-through over the far level; the
## far level there is hidden once it is whole (core/square_fade.gd). False: show it at once.
func _fade_square(k: Vector2i, root: Node3D) -> bool:
	var secs := float(stream.get("square_fade", 0.0))
	if secs <= 0.0 or square_fade_old or root == null:
		return false
	var d := _distance_to_cell(k, _anchor_list().map(func(a): return a[0]))
	var haze: float = float(main.haze.env.fog_depth_end) if main != null and main.get("haze") != null and main.haze.env != null else INF
	# In thin weather the depth curve ends while scenery is still visible.
	# Use the keeper's opaque limit in the air. Leave clear and ground streaming alone.
	if is_finite(haze) and main.haze.weather_sight > 0.0 and main.haze.air > 0.0:
		haze = main.haze.hide_beyond
	if d <= float(stream.get("square_fade_beyond", LIVE_WITHIN)) or d >= haze:
		return false
	var f: Node = SquareFade.new()
	f.name = "SquareFade"
	f.secs = secs
	f.done = func() -> void:
		if is_instance_valid(root) and cell_at(k).get("root") == root:
			_far_show(k, false)
	root.add_child(f)
	stats["squares_faded"] = int(stats.get("squares_faded", 0)) + 1
	return true


## Show or hide a cell's far-off stand-in. A group of cells with nothing built in it is
## drawn whole (two draws); once any of its cells is built the group is drawn cell by cell.
func _far_show(k: Vector2i, show: bool) -> void:
	if show:
		_near_in.erase(k)
	else:
		_near_in[k] = true
	_far_apply(k)


## A middle tile holds square k now (on), or no longer: the far view and far sheet leave it out
## while one does (core/middle.gd).
func middle_cover(k: Vector2i, on: bool) -> void:
	if on:
		if log_appear and not mid_on.has(k) and not _near_in.has(k):
			appear_log.append(["middle", k, false, far.has(k) and far[k].visible])
		mid_on[k] = true
	else:
		mid_on.erase(k)
	_far_apply(k)


## The far levels of square k as its near square and its middle tile say: a level is drawn until
## the level over it is whole (Iteration 175, section 7).
func _far_apply(k: Vector2i) -> void:
	var built := _near_in.has(k)
	var held := mid_on.has(k)
	var show := not built and not held
	if _built_mask != null and k.x >= _ext_lo.x and k.x <= _ext_hi.x and k.y >= _ext_lo.y and k.y <= _ext_hi.y:
		var red := built and Middle.fault != "mask"
		_built_mask.set_pixel(k.x - _ext_lo.x, k.y - _ext_lo.y, Color(1.0 if red else 0.0, 1.0 if held else 0.0, 0.0))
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


## A square's buildings made over several frames (item 60): stats["buildings_jobs"] = [squares,
## the longest one frame's share in ms, where, in how many frames; the slowest single part, its ms, where].
func _note_buildings_job(k: Vector2i, job: Dictionary) -> void:
	var s: Array = stats.get("buildings_jobs", [0, 0.0, "", 0, "", 0.0, ""])
	s[0] += 1
	var where := "%s %s" % [cell_at(k)["block_id"], k]
	if float(job["longest_ms"]) > float(s[1]):
		s[1] = float(job["longest_ms"])
		s[2] = where
		s[3] = int(job["steps"])
	if float(job["part_ms"]) > float(s[5]):
		s[4] = str(job["part"])
		s[5] = float(job["part_ms"])
		s[6] = where
	stats["buildings_jobs"] = s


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
func _street_from_file(k: Vector2i, root: Node3D, b: Dictionary) -> bool:
	var a := Time.get_ticks_usec()
	if not b.has("file"):
		_square_file(k, b)
	var data = b["file"]
	if data == null:
		return false
	seen_to_kept(Baked.put_street(self, k, data, root))
	var ms := (Time.get_ticks_usec() - a) / 1000.0
	bake_stats["read"] += 1
	bake_stats["read_ms"] += ms
	if ms > float(bake_stats["read_most"]):
		bake_stats["read_most"] = ms
		bake_stats["read_most_at"] = "%s %s" % [cell_at(k)["block_id"], k]
	return true


## Square k's file read once, at its first piece (b["file"]: the file, or null when there is none,
## it is of another form, or its stamp is not the one this machine works out now; b["live_why"] says
## which, for the tally of squares built live, bake_stats["live"]: item 380). A file read
## gives the square its heights at once (F5): no heights job, and no copies made for one.
func _square_file(k: Vector2i, b: Dictionary) -> void:
	var a := Time.get_ticks_usec()
	b["file"] = null
	b["live_why"] = "no file"                # (why it is built live, if it is: bake_stats["live"], item 380)
	if fault_keptback:
		return
	if bake_ahead != null and bake_ahead.mine == k and not Baked.fault_main_disk:
		b["live_why"] = bake_ahead.why       # (the idle bake's own: it has asked, and there is no good file to read)
		if b["live_why"] == "stale":
			bake_stats["stale"] += 1
		return
	var path := Baked.path_of(self, k)
	if Baked.file_here(path):                # (read on another thread while the square waited for its stamp's files)
		var want_here := Baked.expected(self, k)
		var t_load := Time.get_ticks_usec()
		var got: Array = Baked.file_take(path, want_here)
		b["file_parts"] = [(Time.get_ticks_usec() - t_load) / 1000.0, (t_load - a) / 1000.0]
		if square_file_log != null and (got[0] != null or got[1] == "stale"):
			square_file_log.append([k, b["file_parts"][0], b["file_parts"][1]])
		if got[0] == null:
			b["live_why"] = got[1]
			if got[1] == "stale":
				bake_stats["stale"] += 1
			return
		_square_file_in(k, b, got[0], a)
		return
	if b.has("file_asked") and Time.get_ticks_msec() - int(b["stamp_since"]) > 250:
		_file_behind = true                  # (wanted at once by now, and the disk has had its time)
	var too_late := _files_late()
	Baked.file_drop(path)
	if too_late:
		b["live_why"] = "file late"          # (a slow disk: built from the map and not kept again, for the file may be good; the frame does not wait for it)
		return
	if fault_stall_ms > 0:
		OS.delay_msec(fault_stall_ms)
	var there := not fault_refused_unasked and FileAccess.file_exists(path)      # (asked first: a refused file is deleted as it is read)
	var data = Baked.load_file(path)
	var t_stamp := Time.get_ticks_usec()
	b["file_parts"] = [(t_stamp - a) / 1000.0, 0.0]      # (item 537: the file read, then its stamp worked out, in ms)
	if data == null:
		if there or FileAccess.file_exists(path) or DirAccess.dir_exists_absolute(path):
			b["live_why"] = "file refused"
		return
	var want := Baked.expected(self, k)
	b["file_parts"][1] = (Time.get_ticks_usec() - t_stamp) / 1000.0
	if square_file_log != null:
		square_file_log.append([k, b["file_parts"][0], b["file_parts"][1]])
	if str(data.stamp) != want:
		bake_stats["stale"] += 1             # (built live, and kept again under the new stamp)
		b["live_why"] = "stale"
		return
	_square_file_in(k, b, data, a)


func _square_file_in(k: Vector2i, b: Dictionary, data, a: int) -> void:
	b["file"] = data
	var cell: Dictionary = cell_at(k)
	if not cell.has("heights") and data.heights.size() == Baked.heights_size(self):
		cell["heights"] = data.heights
		cell.erase("heights_half")
		bake_stats["heights"] = int(bake_stats.get("heights", 0)) + 1
	bake_stats["file_ms"] = float(bake_stats.get("file_ms", 0.0)) + (Time.get_ticks_usec() - a) / 1000.0


## Item 537: the files square k's stamp needs, asked for as it is begun. True when it has to wait for some.
## (Only a square that will want a stamp: one with a kept file, or one that will be kept, _keep_street.)
func _stamp_ask(k: Vector2i, b: Dictionary) -> bool:
	b["stamp_files"] = []
	if not cells.has(k) and way_strips(k).is_empty() and not FileAccess.file_exists(Baked.path_of(self, k)):
		return false
	var a := Time.get_ticks_usec()
	if not _stamp_behind:            # (the other thread behind: nothing more is asked of it, or it would hash what this square is about to)
		b["stamp_files"] = Baked.stamp_ask(self, k)
	if not Baked.fault_main_disk and not fault_keptback and (bake_ahead == null or bake_ahead.mine != k) and not _files_late():
		b["file_asked"] = Baked.path_of(self, k)
		Baked.file_ask(b["file_asked"])
	var ms := (Time.get_ticks_usec() - a) / 1000.0
	if ms > float(stats.get("stamp_ask_most", 0.0)):
		stats["stamp_ask_most"] = ms
		stats["stamp_ask_most_at"] = "%s %s" % [k, cell_at(k).get("block_id", "")]
	if (b["stamp_files"] as Array).is_empty() and not b.has("file_asked"):
		return false
	b["stamp_since"] = Time.get_ticks_msec()
	_stamp_out[k] = true
	stats["stamp_asks"] = int(stats.get("stamp_asks", 0)) + 1
	return true


## Has a square waited too long for its own file, and are files still being read? Until they are all in, no
## more are asked for: on a disk that slow the squares are built from the map (_square_file).
func _files_late() -> bool:
	if _file_behind and Baked.files_idle():
		_file_behind = false
	return _file_behind


## May the idle bake (core/bake_ahead.gd) or the middle level (core/middle.gd) ask for files of their own to
## be hashed? Not while a square for a player waits for its files, nor while the loader is behind for them:
## it hashes for itself until the thread has caught up. Caught up, that is let go here and not left to the
## next square: it would find the thread at work on what we asked for, and hash its files on the main thread.
func stamps_free() -> bool:
	if _stamp_behind and Baked.hash_idle():
		_stamp_behind = false
	return _stamp_out.is_empty() and not _stamp_behind


## Is square k waiting for its stamp's files, or not begun while STREAM.heights_jobs squares wait for
## theirs? A square built at once (_load), or missing right beside a player (_work_one), does not wait:
## it hashes what is missing itself; so does one that has waited STREAM.stamp_wait_secs, and after it every square until the other thread has caught
## up (else a slow disk let through four squares in five seconds, and the city ran out ahead).
func _stamp_waiting(k: Vector2i) -> bool:
	if _stamp_behind and Baked.hash_idle():
		_stamp_behind = false
	var cell: Dictionary = cell_at(k)
	if not cell.has("building"):
		return not _stamp_behind and _stamp_out.size() >= int(stream["heights_jobs"]) and not _kept.has(k)   # (one kept in memory is only put back)
	if not _stamp_out.has(k):
		return false
	var b: Dictionary = cell["building"]
	var hashed: bool = _stamp_behind or Baked.hash_ready(b["stamp_files"])
	var read: bool = not b.has("file_asked") or Baked.file_here(b["file_asked"]) or _files_late()
	if hashed and read:
		return false
	if Time.get_ticks_msec() - int(b["stamp_since"]) > float(stream["stamp_wait_secs"]) * 1000.0:
		if not hashed:
			_stamp_behind = bake_ahead == null or bake_ahead.mine != k      # (the idle bake's square is far off: nobody is behind for it)
			stats["stamp_late"] = int(stats.get("stamp_late", 0)) + 1
		if not read:
			_file_behind = true
			stats["file_late"] = int(stats.get("file_late", 0)) + 1
		return false
	return true


## Kept as built: the street piece just made, read off its nodes and written out, with the
## square's heights and its ground's look (F5). A listed square with no street is kept too.
func _keep_street(k: Vector2i, root: Node3D, made: Array) -> void:
	if made.is_empty() and not cells.has(k):
		return
	if (cell_at(k).get("building", {}) as Dictionary).get("live_why", "") == "file late":
		return
	var data = _read_square(k, root, made)
	if data is String:
		bake_stats["refused"][data] = int(bake_stats["refused"].get(data, 0)) + 1
		return
	data.stamp = Baked.expected(self, k)
	var cell: Dictionary = cell_at(k)
	if cell.has("building"):
		cell["building"]["keep"] = data      # (the street things are added to it, and it is written, at "street things")
	else:
		_write_square(k, {"keep": data})


## A square's file, read off as it was built (b["keep"]), written out.
func _write_square(k: Vector2i, b: Dictionary) -> void:
	var data = b["keep"]
	b.erase("keep")
	b.erase("trees_keep")
	bake_stats["kept"] += 1
	# On the main thread: written on a worker thread (the file holds the ways' mesh, which is also
	# in the scene) Godot crashed when it quit, in every run that kept a square (Iteration 178).
	# (What is only the file's own bytes is done on another thread, for the idle bake's squares: save_off.)
	var a := Time.get_ticks_usec()
	if main.in_game and not Baked.fault_main_disk:
		if Baked.save_off(data, Baked.path_of(self, k)) == OK:
			if bake_ahead != null and bake_ahead.mine == k:
				bake_ahead.saving[k] = [str(data.stamp), bake_ahead.stage]
			else:
				_saving[k] = str(data.stamp)
	elif Baked.save(data, Baked.path_of(self, k)) == OK:
		written[k] = str(data.stamp)         # (item 442: what the idle bake asks of a square it built, instead of reading the file back whole)
	var ms := (Time.get_ticks_usec() - a) / 1000.0
	bake_stats["keep_ms"] = float(bake_stats.get("keep_ms", 0.0)) + ms
	bake_stats["keep_most"] = maxf(float(bake_stats.get("keep_most", 0.0)), ms)


## The street things' piece put back from the square's file (the kept city, step 4: the rows).
func _things_from_file(k: Vector2i, root: Node3D, data) -> void:
	var a := Time.get_ticks_usec()
	seen_to_kept(Baked.put_things(self, k, data, root))
	if not Baked.fault_k7:
		for key: String in data.things_rows:     # K7: a thing broken in this game since the file was kept stays broken (no splinters: it broke before)
			if broken_things.has(key):
				_take_out(key, true)
		if knock != null:                        # (the kept file has no row for a thing with no body of its own)
			knock.take_out_of(k, data.things_rows)
	bake_stats["things_read"] = int(bake_stats.get("things_read", 0)) + 1
	bake_stats["things_ms"] = float(bake_stats.get("things_ms", 0.0)) + (Time.get_ticks_usec() - a) / 1000.0


## The buildings piece put back from the square's file (the kept city, step 4, Iteration 213), a
## share a frame (b["bld_put"]: Baked.put_begin's job); true once it is all back and its rooms lit.
func _buildings_from_file(k: Vector2i, root: Node3D, data, b: Dictionary, began: int) -> bool:
	var slice := int(float(stream.get("buildings_slice_ms", 4.0)) * 1000.0)
	if ahead_old:
		slice = 1 << 40
	if not b.has("bld_put"):
		b["bld_put"] = Baked.put_begin(data.buildings, root)
	var job: Dictionary = b["bld_put"]
	var done := Baked.put_more(self, job, slice - (Time.get_ticks_usec() - began))
	var ms := (Time.get_ticks_usec() - began) / 1000.0
	bake_stats["buildings_ms"] = float(bake_stats.get("buildings_ms", 0.0)) + ms
	if ms > float(bake_stats.get("buildings_most", 0.0)):
		bake_stats["buildings_most"] = ms
		bake_stats["buildings_most_at"] = "%s %s" % [cell_at(k)["block_id"], k]
	if not done:
		return false
	_light_rooms(root, cell_at(k).get("lit", false))
	stats["scene_pieces"] = int(stats.get("scene_pieces", 0)) + cell_at(k)["block"].get("pieces", []).size()
	bake_stats["buildings_read"] = int(bake_stats.get("buildings_read", 0)) + 1
	bake_stats["buildings_frames"] = maxi(int(bake_stats.get("buildings_frames", 0)), int(job["steps"]))
	return true


## The trees' piece put back from the square's file (the kept city, step 4, Iteration 201).
func _trees_from_file(k: Vector2i, root: Node3D, data) -> void:
	var a := Time.get_ticks_usec()
	Baked.put_trees(self, k, data, root)
	bake_stats["trees_read"] = int(bake_stats.get("trees_read", 0)) + 1
	bake_stats["trees_ms"] = float(bake_stats.get("trees_ms", 0.0)) + (Time.get_ticks_usec() - a) / 1000.0


## Square k's file as it would be written now: its street (read off `made`), its heights and its
## ground's look (read off the ground's material: F5). Or a String, why it cannot be kept.
func _read_square(k: Vector2i, root: Node3D, made: Array, things = null, trees = null):
	var data = Baked.read_street(self, k, root, made)
	if data is String:
		return data
	if things is Array:                  # (a tool reading a whole square at once; the loader adds them at "street things")
		var why := Baked.read_things(self, k, root, things, data)
		if why != "":
			return why
	if trees is Array:
		var why := Baked.read_trees(self, k, root, trees, data)
		if why != "":
			return why
	var cell: Dictionary = cell_at(k)
	if not cell.has("heights"):
		return "no heights"
	var look = Baked.read_ground(self, root)
	if look is String:
		return look
	data.heights = cell["heights"]
	data.ground = look
	return data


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


## During BlockScene.pieces_more the source scene and the pieces already
## taken out of it have no parent. Leaving the city can interrupt that work
## just as leaving the square can. Placed pieces belong to the tree.
static func _free_unplaced(building: Dictionary) -> void:
	var job: Dictionary = building.get("pc_job", {})
	if is_instance_valid(job.get("top")):
		job["top"].free()
	for made in job.get("out", []):
		if is_instance_valid(made[1]) and made[1].get_parent() == null:
			made[1].free()


## A half-built block has been left far behind: throw away what there is of it.
func _drop_build(k: Vector2i) -> void:
	var cell: Dictionary = cell_at(k)
	if cell["building"].has("ground_task"):          # (its ground's points still being made: let the task go)
		WorkerThreadPool.wait_for_task_completion(int(cell["building"]["ground_task"]))
	_free_unplaced(cell["building"])
	cell["building"]["root"].queue_free()
	cell.erase("building")
	_stamp_out.erase(k)              # (its stamp's files go on being hashed: the next to need them has them)
	Baked.file_drop(Baked.path_of(self, k))
	_up.erase(k)
	if bake_ahead != null and bake_ahead.mine == k:
		bake_ahead.dropped(k)            # (the idle bake's square, far off, not one the loader began: not A4's)
	else:
		stats["dropped_builds"] = int(stats.get("dropped_builds", 0)) + 1   # (tools/ahead.gd, A4: a half-built square left behind)


func _unload(k: Vector2i, keep: bool = true) -> void:
	var cell: Dictionary = cell_at(k)
	if cell["live"]:
		_sleep(k)
	elif cell.has("waking"):
		_cancel_wake(k)
	_put_by(cell["root"], k, keep)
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
func _put_by(root: Node3D, k: Vector2i, keep: bool = true) -> void:
	root.visible = false
	root.name = "Gone_%d" % root.get_instance_id()     # (a block built again here takes its name back)
	_to_free.append([root, k, keep])                   # (keep false: freed, never kept: the idle bake's far squares, core/bake_ahead.gd)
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
		main.spawn_entity(_faded(todo[n]))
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
		main.spawn_entity(_faded(todo[int(w["next"])]))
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


## A block's thing as it is made near a player: with "fade_in" (STREAM.things_fade seconds) so that
## it comes in see-through on every machine (core/fade_in.gd; a car fades itself, core/vehicle.gd).
func _faded(data):
	var secs := float(stream.get("things_fade", 0.0))
	if secs <= 0.0 or not (data is Dictionary) or (data as Dictionary).has("fade_in"):
		return data
	var d: Dictionary = (data as Dictionary).duplicate()
	d["fade_in"] = secs
	return d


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
			if _over_a_hole(xform.origin.x, xform.origin.z):
				stats["things_left_off_holes"] = int(stats.get("things_left_off_holes", 0)) + 1
				continue      # (item 352: a works yard's parked car stood on South Ditch's east stair and fell into its well)
			if not cell["level"]:
				# Stand it on the built ground and square to the slope, so a parked car is not half in the hill.
				# (Never on a bank: a block drawn for flat ground can find one of its things on the
				# edge of a building's level patch, where it would tip over and tumble down.)
				var car: bool = Mods.defs.get(str(data.get("id", "")), {}).get("kind") == "vehicle"
				var spot := off_the_bank(k, xform.origin.x, xform.origin.z, PARK_STEEP if car else STAND_STEEP)
				if car and fall_at(spot.x, spot.y) > PARK_STEEP:
					stats["cars_left_off_hills"] = int(stats.get("cars_left_off_hills", 0)) + 1
					continue          # (item 306: a parked car with no ground gentle enough near is left out, not left to roll away)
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
func off_the_bank(k: Vector2i, x: float, z: float, steep: float = STAND_STEEP) -> Vector2:
	var best := Vector2(x, z)
	var best_fall := fall_at(x, z)
	if best_fall <= steep:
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
		if best_fall <= steep * 0.5:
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
	var cell = cell_at(k)
	if cell == null:
		return []           # (past the edge of the map: no ways; the chaos soak, Iteration 356, found a person out there, 286 errors)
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


## Is a place in the world (a person's feet) in a road's driving lanes (item 213)? Within a way's
## or a street's lanes, LANE_IN inside their edge, at its height (FOOT_HEIGHT), and not where
## roads meet: a junction, out to its widest arm's half width and JUNCTION_ROOM, is where people
## cross. People on foot keep out of the lanes otherwise (core/npc.gd, _keep_off; pavement loops
## that run along them are not handed out, _foot_loops); tools/road_walk.gd measures it.
const LANE_IN := 0.4
const JUNCTION_ROOM := 4.0
var _lane_cache := {}              # cell -> {"bands": [[a, b, reach, height a, height b, deck]], "junctions": [[point, radius]]}
var _sidewalk_crossings := {}      # cell -> the sidewalk links checked by the live network

var lane_loops_dropped := 0        # pavement loops left out for running along a road's lanes (for the tests)
var _loop_most = null

func _lane_loop_most() -> float:
	if _loop_most == null:
		_loop_most = 6.0
		for file in Mods.data("people").values():
			if file is Dictionary and file.get("road_sense") is Dictionary and file["road_sense"].has("lane_loop_most"):
				_loop_most = float(file["road_sense"]["lane_loop_most"])
	return _loop_most


## A walker can be up to a meter to either side of the line on an errand.
## Keep the crossing local to the link, even where it straddles a cell edge.
func mark_sidewalk_crossing(a: Vector3, b: Vector3) -> void:
	var line := PackedVector2Array([Vector2(a.x, a.z), Vector2(b.x, b.z)])
	var k := cell_of((a + b) * 0.5)
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var square := k + Vector2i(dx, dz)
			if not _sidewalk_crossings.has(square):
				_sidewalk_crossings[square] = []
			if not _sidewalk_crossings[square].has(line):
				_sidewalk_crossings[square].append(line)


func in_lanes(p: Vector3, count_crossings := false) -> bool:
	var k := cell_of(p)
	var lb: Dictionary = _lane_bands(k)
	var q := Vector2(p.x, p.z)
	for j: Array in lb["junctions"]:
		if q.distance_to(j[0]) < j[1]:
			return false
	for band: Array in lb["bands"]:
		var a: Vector2 = band[0]
		var b: Vector2 = band[1]
		var c := Geometry2D.get_closest_point_to_segment(q, a, b)
		if q.distance_to(c) >= band[2]:
			continue
		var t := 0.0 if a.distance_squared_to(b) < 0.0001 else a.distance_to(c) / a.distance_to(b)
		var road: float = lerpf(band[3], band[4], t) if band[5] else height(c.x, c.y)
		if absf(p.y - road) < FOOT_HEIGHT:
			if not count_crossings and not band[5] and _sidewalk_crossings.has(k):
				for line: PackedVector2Array in _sidewalk_crossings[k]:
					if q.distance_to(Geometry2D.get_closest_point_to_segment(q, line[0], line[1])) <= 1.0:
						return false
			return true
	return false


## Is the walk from a to b in a road's lanes for more than `most` metres all told (looked at every metre)?
func lanes_between(a: Vector3, b: Vector3, most: float) -> bool:
	var n := maxi(1, ceili(a.distance_to(b)))
	var step := a.distance_to(b) / n
	var inside := 0.0
	for i in n + 1:
		var p := a.lerp(b, float(i) / n)
		if in_lanes(Vector3(p.x, height(p.x, p.z), p.z), true):
			inside += step
			if inside > most:
				return true
	return false


func _lane_bands(k: Vector2i) -> Dictionary:
	if _lane_cache.has(k):
		return _lane_cache[k]
	var bands: Array = []
	var junctions: Array = []
	if ways != null:
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				for st: Dictionary in ways.strips(k + Vector2i(dx, dz)):
					var line: PackedVector3Array = st["line"]
					bands.append([Vector2(line[0].x, line[0].z), Vector2(line[1].x, line[1].z), float(st["width"]) * 0.5 - LANE_IN, line[0].y, line[1].y, bool(st["deck"])])
	for j: Vector2i in walk_junctions_near(k):
		var fj := corner_flat(j)
		var out_arms: Array = arms(j)
		var widest := 0.0
		for n: Vector2i in out_arms:
			var w = way_of(j, n)
			var half: float = float(w["width"]) * 0.5 if w != null else ROAD_HALF
			widest = maxf(widest, half)
			if w == null:          # a street of the squares (a way's own strips are above; a two-way street is listed from both ends)
				bands.append([fj, corner_flat(n), half - LANE_IN, 0.0, 0.0, false])
		if out_arms.size() != 2:
			junctions.append([fj, widest + JUNCTION_ROOM])
	var got := {"bands": bands, "junctions": junctions}
	_lane_cache[k] = got
	return got


## Ends of two sidewalks can face each other just past a junction's drawn ground.
## Check the arm they face across without opening its lanes to walks along the road.
func sidewalk_crossing(a: Vector3, b: Vector3, speed_limit: float, line: Array = []):
	if ways == null or no_foot_between(a, b):
		return null
	var p := Vector2(a.x, a.z)
	var q := Vector2(b.x, b.z)
	var k := cell_of((a + b) * 0.5)
	var records: Dictionary = ways.junction_records().records
	for j: Vector2i in walk_junctions_near(k):
		if not records.has(j):
			continue
		var rec: Dictionary = records[j]
		var at: Vector2 = rec["at"]
		var names := {}
		for arm: Dictionary in rec["arms"]:
			if arm["way"] >= 0:
				names[arm["way"]] = true
		if names.size() < 2:
			continue
		for arm: Dictionary in rec["arms"]:
			if arm["way"] < 0 or arm["outer"] <= arm["paved"]:
				continue
			var road: Dictionary = ways.list[arm["way"]]
			if road["lanes"] != 2 or road["median"] > 0.0 or road["speed"] > speed_limit:
				continue
			var dir: Vector2 = arm["dir"]
			var along_a := (p - at).dot(dir)
			var along_b := (q - at).dot(dir)
			var reach := minf(arm["reach"], arm["join"] + JUNCTION_ROOM)
			# Inside the drawn junction, the ordinary joins serve the corners.
			# The extra link is for sidewalk ends beyond that ground.
			if minf(along_a, along_b) < arm["join"] or maxf(along_a, along_b) > reach:
				continue
			if absf(along_a - along_b) > JUNCTION_ROOM:
				continue
			var side_a := (p - at).cross(dir)
			var side_b := (q - at).cross(dir)
			if side_a * side_b >= 0 or minf(absf(side_a), absf(side_b)) < arm["paved"]:
				continue
			if maxf(absf(side_a), absf(side_b)) > arm["outer"]:
				continue
			if _clear_sidewalk_crossing(p, q, k, arm["way"]):
				if rec["drawn"] and ways.junction_paint:
					line.append_array(_painted_walk(rec, arm, p, q, k))
				return j
	return null


## The stripes share a depth along the arm. Keep the sidewalk's distance
## from the road, and follow it to the middle of the paint on each side.
func _painted_walk(rec: Dictionary, arm: Dictionary, p: Vector2, q: Vector2, k: Vector2i) -> Array:
	var dir: Vector2 = arm["dir"]
	for mark: Dictionary in ways.junction_paint_of(rec):
		if mark["what"] != "crossing" or rec["arms"][mark["arm"]] != arm:
			continue
		var poly: PackedVector2Array = mark["poly"]
		var center := (poly[0] + poly[2]) * 0.5
		var half_depth := absf((poly[2] - poly[0]).dot(dir)) * 0.5
		var shift_p := (center - p).dot(dir)
		var shift_q := (center - q).dot(dir)
		if maxf(absf(shift_p), absf(shift_q)) > half_depth + JUNCTION_ROOM:
			return []
		var left := p + dir * shift_p
		var right := q + dir * shift_q
		if not _clear_sidewalk_crossing(left, right, k, arm["way"]):
			return []
		return [ground(Vector3(left.x, 0, left.y)), ground(Vector3(right.x, 0, right.y))]
	return []


## The whole crossing must stay on dry ground and clear of every other road and rail bed.
func _clear_sidewalk_crossing(p: Vector2, q: Vector2, k: Vector2i, way: int) -> bool:
	var kinds: Array = map.get("no_foot_kinds", NO_FOOT_KINDS)
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var square := k + Vector2i(dx, dz)
			for st: Dictionary in ways.strips(square):
				if st["way"] == way and not st["deck"] and not st["cut"] and not kinds.has(st["kind"]):
					continue
				var half: float = st["width"] * 0.5
				if st["deck"]:
					half += ways.outside_of(ways.list[st["way"]], st["kind"])
				if _touches_strip(p, q, st["line"], half):
					return false
			for rail: Dictionary in ways.rail_strips(square):
				if _touches_strip(p, q, rail["line"], rail["half"]):
					return false
	var steps := maxi(1, ceili(p.distance_to(q)))
	for i in steps + 1:
		var pt := p.lerp(q, float(i) / steps)
		if height(pt.x, pt.y) < water_at(pt.x, pt.y):
			return false
	return true


static func _touches_strip(p: Vector2, q: Vector2, line: PackedVector3Array, half: float) -> bool:
	var a := Vector2(line[0].x, line[0].z)
	var b := Vector2(line[1].x, line[1].z)
	var near := Geometry2D.get_closest_points_between_segments(p, q, a, b)
	return near[0].distance_to(near[1]) <= half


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


## Temporary samples shared by the water mesh and the distant valley floor.
## Adjacent tiles sample the same world coordinates (including the last row).
var _bank_samples := {}


func _bank_points(k: Vector2i) -> PackedVector3Array:
	if _bank_samples.has(k):
		return _bank_samples[k]
	var points := PackedVector3Array()
	var x0 := (k.x - 0.5) * cell_size
	var z0 := (k.y - 0.5) * cell_size
	for j in 21:
		for i in 21:
			var x := x0 + i * cell_size / 20.0
			var z := z0 + j * cell_size / 20.0
			points.append(Vector3(x, height(x, z), z))
	_bank_samples[k] = points
	return points


## Intersect a bed triangle with the water plane. The two sides follow
## opposite windings, as on the permanent intake and the old square sheets.
static func _bank_triangle(verts: PackedVector3Array, level: float, a: Vector3, b: Vector3, c: Vector3) -> void:
	var poly := PackedVector3Array()
	var last := c
	for p: Vector3 in [a, b, c]:
		if (p.y < level) != (last.y < level):
			poly.append(last.lerp(p, (level - last.y) / (p.y - last.y)))
		if p.y < level:
			poly.append(Vector3(p.x, level, p.z))
		last = p
	var down := Vector3.DOWN * 0.01
	for i in range(2, poly.size()):
		verts.append_array([poly[0], poly[i - 1], poly[i], poly[0] + down, poly[i] + down, poly[i - 1] + down])


func _bank_sheet(verts: PackedVector3Array, k: Vector2i, level: float) -> void:
	var p := _bank_points(k)
	for j in 20:
		var i := j * 21
		var end := i + 20
		while i < end:
			# Coalesce a submerged run into a single rectangle.
			var a := i
			while i < end and maxf(maxf(p[i].y, p[i+1].y), maxf(p[i+21].y, p[i+22].y)) < level:
				i += 1
			if i == a:
				i += 1
				if minf(minf(p[a].y, p[i].y), minf(p[a+21].y, p[i+21].y)) >= level:
					continue
			_bank_triangle(verts, level, p[a], p[i], p[i+21])
			_bank_triangle(verts, level, p[a], p[i+21], p[a+21])


## Far square k's real ground on the FAR_CUT_STEP lattice, its edges included, when an earthwork reaches into it and
## that ground is under the water (`wet`) somewhere the four corners' sheet (`top`, two triangles a b c and a c d)
## stands over it; [] otherwise, and the square is drawn from its corners as before.
func _far_cut_points(k: Vector2i, top: Array, wet: float) -> PackedVector3Array:
	if _far_cut_off or earth == null or not earth.touch.has(k) \
			or not earth.may_go_under(Rect2((k.x - 0.5) * cell_size, (k.y - 0.5) * cell_size, cell_size, cell_size), wet):
		return PackedVector3Array()
	var began := Time.get_ticks_usec()
	_far_cut_looked += 1
	var n := int(cell_size / FAR_CUT_STEP)
	var a: Vector3 = top[0]
	var b: Vector3 = top[1]
	var c: Vector3 = top[2]
	var d: Vector3 = top[3]
	# Looked for first every second place of the lattice (FAR_CUT_STEP x 2 apart), to stop at the first: most of the
	# squares an earthwork reaches into have no water hidden in them, and the real ground is dear to work out.
	var hidden := false
	for j in range(0, n + 1, 2):
		for i in range(0, n + 1, 2):
			var u := float(i) / n
			var v := float(j) / n
			if height(a.x + u * cell_size, a.z + v * cell_size) < wet:
				var sheet := (a.y + u * (b.y - a.y) + v * (c.y - b.y)) if u >= v else (a.y + u * (c.y - d.y) + v * (d.y - a.y))
				if sheet > wet:
					hidden = true
					break
		if hidden:
			break
	if not hidden:
		_far_cut_usec += Time.get_ticks_usec() - began
		return PackedVector3Array()
	var points := PackedVector3Array()
	for j in n + 1:
		for i in n + 1:
			var x := a.x + float(i) / n * cell_size
			var z := a.z + float(j) / n * cell_size
			points.append(Vector3(x, height(x, z), z))
	_far_cut_usec += Time.get_ticks_usec() - began
	far_cut[k] = true
	return points


## Far square k drawn from its real ground (_far_cut_points), coloured as the far sheet colours it, with a skirt of
## far_skirt round its edges as every far square has.
func _far_cut(k: Vector2i, points: PackedVector3Array, wet: float, sand: Color, own: Color, verts: PackedVector3Array,
		normals: PackedVector3Array, colours: PackedColorArray, uvs: PackedVector2Array, indices: PackedInt32Array) -> void:
	var n := int(cell_size / FAR_CUT_STEP)
	var w := n + 1
	var first := verts.size()
	var middle := Vector2(k) * cell_size
	for j in w:
		for i in w:
			var q := j * w + i
			var p := points[q]
			var dx := points[q + int(i < n)] - points[q - int(i > 0)]
			var dz := points[q + w * int(j < n)] - points[q - w * int(j > 0)]
			verts.append(p)
			normals.append(dz.cross(dx).normalized())
			colours.append((sand.darkened(clampf((wet - p.y) / 4.0, 0.0, 1.0) * 0.5) if p.y < wet + 1.2 else own).srgb_to_linear())
			uvs.append(middle)
			if i < n and j < n:
				var a := first + q
				indices.append_array([a, a + 1, a + w + 1, a, a + w + 1, a + w])
	for edge in [[0, 1], [n, w], [w * w - 1, -1], [w * n, -w]]:
		for i in w:
			var a: int = first + edge[0] + i * edge[1]
			var b := verts.size()
			verts.append(verts[a] - Vector3.UP * far_skirt)
			normals.append(normals[a])
			colours.append(colours[a])
			uvs.append(middle)
			if i > 0:
				var c: int = a - edge[1]
				indices.append_array([c, a, b, c, b, b - 1, c, b, a, c, b - 1, b])


## The four uncut corners can conceal an entire finger of the reservoir.
## Use the very same triangles in the distant ground and in the clipped sheet.
func _far_bank(k: Vector2i, wet: float, sand: Color, own: Color, verts: PackedVector3Array,
		normals: PackedVector3Array, colours: PackedColorArray, uvs: PackedVector2Array, indices: PackedInt32Array) -> void:
	var points := _bank_points(k)
	var first := verts.size()
	var middle := Vector2(k) * cell_size
	for j in 21:
		for i in 21:
			var n := j * 21 + i
			var p := points[n]
			var dx := points[n + int(i < 20)] - points[n - int(i > 0)]
			var dz := points[n + 21 * int(j < 20)] - points[n - 21 * int(j > 0)]
			var colour := (sand.darkened(clampf((wet - p.y) / 4.0, 0.0, 1.0) * 0.5) if p.y < wet + 1.2 else own).srgb_to_linear()
			verts.append(p)
			normals.append(dz.cross(dx).normalized())
			colours.append(colour)
			uvs.append(middle)
			if i < 20 and j < 20:
				var a := first + n
				indices.append_array([a, a+1, a+22, a, a+22, a+21])
	# Hide any gap where a coarse tile or a streamed replacement takes over.
	for edge in [[0, 1], [20, 21], [440, -1], [420, -21]]:
		for i in 21:
			var a: int = first + edge[0] + i * edge[1]
			var b := verts.size()
			verts.append(verts[a] - Vector3.UP * far_skirt)
			normals.append(normals[a])
			colours.append(colours[a])
			uvs.append(middle)
			if i > 0:
				var c: int = a - edge[1]
				indices.append_array([c, a, b, c, b, b-1, c, b, a, c, b-1, b])


## The sea and its bed: an endless floor under everything, so nothing ever falls out of the world.
func _build_sea() -> void:
	var body := StaticBody3D.new()
	body.name = "Seabed"
	seabed_body = body                       # (item 354: a body in a sealed volume under it passes through: pass_seabed())
	body.position.y = seabed
	# The sea reaches 2.5 km past the map on every side, wherever the map is and however big.
	var sea_lo := Vector2(lo)
	var sea_hi := Vector2(hi)
	var sea_mid := (sea_lo + sea_hi) * 0.5 * cell_size
	var bed := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = (sea_hi - sea_lo + Vector2.ONE) * cell_size + Vector2(5000, 5000)
	# The floor is a slab 40 m thick under the whole sea and 5 km past what is seen of it, not
	# a WorldBoundaryShape3D: Jolt makes that a square only 2 km across round the world's middle
	# (its "world_boundary_shape_size"), and past it a ditched aircraft or a car off the docks
	# sank for ever (P42, tools/airbar.gd "ditch": 63 m under the bed after 12 s and going).
	var shape := CollisionShape3D.new()
	var slab := BoxShape3D.new()
	slab.size = Vector3(plane.size.x + 10000.0, 40.0, plane.size.y + 10000.0)
	shape.shape = slab
	shape.position = Vector3(sea_mid.x, -20.0, sea_mid.y)
	body.add_child(shape)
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
	# The water's colour stands in for daylight scattered in it, so it goes with the day: at full night
	# only "water_night" of it is left, and what shows is what the water reflects (item 365: at 02:48
	# the night's blue fill lit it as a royal-blue paint, brighter than the land and the sky).
	var water_look := {"rough": 0.08, "metal": 0.2, "snap": false, "night": float(map.get("water_night", 0.12))}
	water.material_override = WaterView.sheet(water_color, water_look)
	water.add_to_group("water_sheets")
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
		var outlet: Dictionary = waters[n].get("outlet", {})
		for c in waters[n].get("cells", []):
			var mid := Vector3(float(c[0]) * cell_size, level, float(c[1]) * cell_size)
			# An outlet set supplies this cell's sheet around its opening. Keep it
			# with the lake so the intake cannot disappear as the near blocks unload.
			if outlet.get("cell") == c and _outlet_sheet(str(outlet.get("set", "")), mid, half, verts):
				continue
			var k := Vector2i(c[0], c[1])
			if _lake_banks.has(k):
				_bank_sheet(verts, k, level)
				continue
			var a := mid + Vector3(-half, 0, -half)
			var b := mid + Vector3(half, 0, -half)
			var d := mid + Vector3(half, 0, half)
			var e := mid + Vector3(-half, 0, half)
			verts.append_array([a, b, d, a, d, e, a + Vector3(0, -0.01, 0), d + Vector3(0, -0.01, 0), b + Vector3(0, -0.01, 0), a + Vector3(0, -0.01, 0), e + Vector3(0, -0.01, 0), d + Vector3(0, -0.01, 0)])
		if verts.is_empty():
			continue
		var normals := PackedVector3Array()
		for v in verts.size():
			normals.append(Vector3.UP if verts[v].y > level - 0.005 else Vector3.DOWN)
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_NORMAL] = normals
		var sheet := ArrayMesh.new()
		sheet.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var still := MeshInstance3D.new()
		still.name = "Water%d" % (n + 2)
		still.mesh = sheet
		still.material_override = WaterView.sheet(Color.from_string(str(waters[n].get("color", "")), water_color), water_look)
		still.add_to_group("water_sheets")
		still.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		still.set_meta("water", str(waters[n].get("name", "")))
		add_child(still)


func _outlet_sheet(id: String, mid: Vector3, half: float, verts: PackedVector3Array) -> bool:
	if not id.is_valid_identifier():
		return false
	var path := str(map.get("mod_dir", Mods.dir_of("base"))).path_join("sets/" + id + ".tscn")
	if not ResourceLoader.exists(path):
		return false
	var scene := load(path) as PackedScene
	if scene == null:
		return false
	var outlet := scene.instantiate()
	if not outlet is Node3D or not outlet.has_method("sheet"):
		outlet.free()
		return false
	outlet.position = mid
	outlet.call("sheet", verts, half)
	add_child(outlet)
	return true


## How deep far square k's skirt hangs: far_skirt, or, where an earthwork reaches into the square
## and cuts the real ground lower than that under its edges, to FAR_SKIRT_MARGIN below the lowest
## of it (kept in far_skirt_of). `top` is its four corners as drawn. With no skirt at all
## (--far-skirt-fault) none is made deeper either.
func _far_skirt_for(k: Vector2i, top: Array) -> float:
	if far_skirt <= 0.0 or not _far_skirt_earth or earth == null or not earth.touch.has(k):
		return far_skirt
	var deepest := 0.0
	for n in 4:
		var e0: Vector3 = top[n]
		var e1: Vector3 = top[(n + 1) % 4]
		for m in FAR_SKIRT_SAMPLES + 1:
			var p := e0.lerp(e1, float(m) / FAR_SKIRT_SAMPLES)
			deepest = maxf(deepest, p.y - height(p.x, p.z))
	if deepest + FAR_SKIRT_MARGIN <= far_skirt:
		return far_skirt
	far_skirt_of[k] = deepest + FAR_SKIRT_MARGIN
	return far_skirt_of[k]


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
	_built_mask = Image.create_empty(wide, deep, false, Image.FORMAT_RG8)
	_built_tex = ImageTexture.create_from_image(_built_mask)
	var shader := Shader.new()
	shader.code = FAR_COUNTRY_SHADER
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("built", _built_tex)
	_mask_box = Vector4((_ext_lo.x - 0.5) * cell_size, (_ext_lo.y - 0.5) * cell_size, 1.0 / (wide * cell_size), 1.0 / (deep * cell_size))
	mat.set_shader_parameter("box", _mask_box)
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
			var uvs := PackedVector2Array()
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
					var top: Array = [Vector3(x0, a, z0), Vector3(x0 + cell_size, b, z0), Vector3(x0 + cell_size, c, z0 + cell_size), Vector3(x0, d, z0 + cell_size)]
					var up := Vector3(0.0, d - a, cell_size).cross(Vector3(cell_size, b - a, 0.0)).normalized()
					var wet := water_of(k)
					var own := land_color(k, land)      # (its field, wood or moor, when the country has land by rule)
					if own != land:
						lands_shown += 1
					if _lake_banks.has(k):
						_far_bank(k, wet, sand, own, verts, normals, colours, uvs, indices)
						squares += 1
						continue
					var cut := _far_cut_points(k, top, wet)
					if not cut.is_empty():
						_far_cut(k, cut, wet, sand, own, verts, normals, colours, uvs, indices)
						squares += 1
						continue
					var middle := Vector2(i * cell_size, j * cell_size)
					var tints: Array = []
					for corner: Vector3 in top:
						var y := corner.y
						# colours stored in a mesh are read as light, not as paint (as far_view.gd does): unconverted, the sheet is paler than the ground it stands for
						tints.append((sand.darkened(clampf((wet - y) / 4.0, 0.0, 1.0) * 0.5) if y < wet + 1.2 else own).srgb_to_linear())
					for n in 4:
						verts.append(top[n])
						normals.append(up)
						colours.append(tints[n])
						uvs.append(middle)
					indices.append_array([first, first + 1, first + 2, first, first + 2, first + 3])
					# The skirt (FAR_SKIRT): each edge down, its face outwards; drawn both ways by the
					# winding of both triangles, so it hides the step from either side.
					var skirt := _far_skirt_for(k, top)
					for n in 4:
						var e0: Vector3 = top[n]
						var e1: Vector3 = top[(n + 1) % 4]
						var s0 := verts.size()
						verts.append_array([e0, e1, e1 - Vector3(0.0, skirt, 0.0), e0 - Vector3(0.0, skirt, 0.0)])
						for m in 4:
							normals.append(up)
							colours.append(tints[n] if m == 0 or m == 3 else tints[(n + 1) % 4])
							uvs.append(middle)
						indices.append_array([s0, s0 + 1, s0 + 2, s0, s0 + 2, s0 + 3, s0, s0 + 2, s0 + 1, s0, s0 + 3, s0 + 2])
					squares += 1
			if verts.is_empty():
				continue
			var arrays: Array = []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = verts
			arrays[Mesh.ARRAY_NORMAL] = normals
			arrays[Mesh.ARRAY_COLOR] = colours
			arrays[Mesh.ARRAY_TEX_UV] = uvs
			arrays[Mesh.ARRAY_INDEX] = indices
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			var piece := MeshInstance3D.new()
			piece.name = "Far_%d_%d" % [ti, tj]
			piece.mesh = mesh
			piece.material_override = mat
			piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			holder.add_child(piece)
	stats["far_country_squares"] = squares
	stats["far_cut_squares"] = far_cut.size()      # of them drawn from the real ground for an earthwork's water (_far_cut)
	stats["far_cut_looked"] = _far_cut_looked
	stats["far_cut_ms"] = _far_cut_usec / 1000
	stats["far_country_lands"] = lands_shown      # squares drawn in their land's own colour
	stats["far_ring_pieces"] = _build_far_ring(holder, land, sand)
	stats["far_country_ms"] = Time.get_ticks_msec() - began


## Item 296 (the PC, Windows 174): the map's edge seen from the air. The open country stopped dead at
## the extent's straight sides, and a square corner of land stood out into the sea plane: a small map
## with a square end, the fault of a remaster that drew everything to the edge. The land goes on past the
## extent as a drawn-only ring (nothing stands or is walked on there, and nothing collides), `far_ring`
## squares wide (the map's "far_ring", default 30: 3 km), in squares of two, rising from the edge's own
## heights into low rolling hills that ring the horizon, so the haze takes it and no end is seen.
## Returns how many pieces it drew (0 with "far_ring": 0, or --far-ring-off for the check's break).
func _build_far_ring(holder: Node3D, land: Color, sand: Color) -> int:
	var ring := int(map.get("far_ring", 30))
	if ring <= 0 or "--far-ring-off" in OS.get_cmdline_user_args():
		return 0
	var step := 2                                    # squares a side of one quad of the ring
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 1.0
	var lo_c := _ext_lo                              # the extent's corners, in corners
	var hi_c := _ext_hi + Vector2i.ONE
	var piece_n := 0
	var tile := FAR_COUNTRY_TILE
	for tj in range(lo_c.y - ring, hi_c.y + ring, tile):
		for ti in range(lo_c.x - ring, hi_c.x + ring, tile):
			var verts := PackedVector3Array()
			var colours := PackedColorArray()
			var indices := PackedInt32Array()
			for j in range(tj, mini(tj + tile, hi_c.y + ring), step):
				for i in range(ti, mini(ti + tile, hi_c.x + ring), step):
					# A quad of the ring is one wholly outside the extent's corners.
					if i + step > lo_c.x and i < hi_c.x and j + step > lo_c.y and j < hi_c.y:
						continue
					var cs: Array = [Vector2i(i, j), Vector2i(i + step, j), Vector2i(i + step, j + step), Vector2i(i, j + step)]
					var top: Array = []
					for c: Vector2i in cs:
						top.append(_far_ring_at(c, lo_c, hi_c))
					var first := verts.size()
					var tints: Array = []
					for n in 4:
						var y: float = (top[n] as Vector3).y
						tints.append((sand if y < water_level + 1.2 else land).srgb_to_linear())
						verts.append(top[n])
						colours.append(tints[n])
					indices.append_array([first, first + 1, first + 2, first, first + 2, first + 3])
					# Next to the extent its corners stand on the edge's, every second one: a skirt hides the slit.
					var touches := i + step >= lo_c.x - 0 and i <= hi_c.x and j + step >= lo_c.y and j <= hi_c.y
					if touches:
						for n in 4:
							var e0: Vector3 = top[n]
							var e1: Vector3 = top[(n + 1) % 4]
							var s0 := verts.size()
							verts.append_array([e0, e1, e1 - Vector3(0.0, far_skirt, 0.0), e0 - Vector3(0.0, far_skirt, 0.0)])
							for m in 4:
								colours.append(tints[n] if m == 0 or m == 3 else tints[(n + 1) % 4])
							indices.append_array([s0, s0 + 1, s0 + 2, s0, s0 + 2, s0 + 3, s0, s0 + 2, s0 + 1, s0, s0 + 3, s0 + 2])
			if verts.is_empty():
				continue
			var arrays: Array = []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = verts
			arrays[Mesh.ARRAY_COLOR] = colours
			arrays[Mesh.ARRAY_INDEX] = indices
			var st := SurfaceTool.new()
			st.create_from_arrays(arrays)
			st.generate_normals()
			var piece := MeshInstance3D.new()
			piece.name = "Ring_%d_%d" % [ti, tj]
			piece.mesh = st.commit()
			piece.material_override = mat
			piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			holder.add_child(piece)
			piece_n += 1
	return piece_n


## A corner of the far ring: the height at the extent's nearest corner, rising with the distance past
## it into low hills ("far_ring_hills" metres at their highest, default 40) that roll along the horizon.
## Where that nearest corner is under the water (the lake, a river's mouth) the ring does not climb out of
## it: it sinks to the seabed and stays flat, so the water goes on to the horizon. Where the edge is dry
## but the corners along it (within FAR_RING_TAPER_N of them) are wet, the ground slopes down to the
## seabed as it leaves the edge and its hills fade, so land and water meet with no seam.
const FAR_RING_TAPER_N := 4
func _far_ring_at(c: Vector2i, lo_c: Vector2i, hi_c: Vector2i) -> Vector3:
	var near := Vector2i(clampi(c.x, lo_c.x, hi_c.x), clampi(c.y, lo_c.y, hi_c.y))
	var h0: float = corner_h.get(near, seabed)
	var x := (c.x - 0.5) * cell_size
	var z := (c.y - 0.5) * cell_size
	var past := Vector2(c - near).length() * cell_size
	var gone := smoothstep(0.0, 300.0, past)
	if h0 <= water_level:
		return Vector3(x, lerpf(minf(h0, water_level), seabed, gone), z)     # (under the water: on down to the seabed, flat)
	# Dry: how much of the edge about this corner is wet (along the edge only; a corner of the extent has just itself).
	var along := Vector2i.ZERO
	if c.x != near.x and c.y == near.y:
		along = Vector2i(0, 1)
	elif c.y != near.y and c.x == near.x:
		along = Vector2i(1, 0)
	var wet := 0.0
	if along != Vector2i.ZERO:
		for n in range(-FAR_RING_TAPER_N, FAR_RING_TAPER_N + 1):
			var k := near + along * n
			if k.x < lo_c.x or k.x > hi_c.x or k.y < lo_c.y or k.y > hi_c.y:
				continue
			if float(corner_h.get(k, seabed)) <= water_level:
				wet += 1.0 - absf(float(n)) / float(FAR_RING_TAPER_N + 1)
		wet = minf(wet / float(FAR_RING_TAPER_N + 1), 1.0)
	var hills := float(map.get("far_ring_hills", 40.0))
	var roll := 0.55 + 0.25 * sin(x / 900.0 + 0.7) * cos(z / 1300.0 - 1.1) + 0.2 * sin((x - z) / 2100.0)
	var rise := smoothstep(200.0, 2200.0, past) * (1.0 - wet)
	var y := lerpf(h0, maxf(h0, water_level + 4.0) + hills * roll, rise)
	return Vector3(x, lerpf(y, seabed, wet * gone), z)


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
	stats["heights_reaped"] = int(stats.get("heights_reaped", 0)) + 1   # (item 537: the jobs heights_job_ms sums; "heights_jobs" counts those begun)


## No job is left running when the city goes (a script function still running on another
## thread as the program quits aborted it on the way out once: see _wake_step).
func _exit_tree() -> void:
	Baked.hash_finish()              # (first: told to stop, so that nothing below waits behind it for a thread)
	Baked.disk_finish()
	if not middle.is_empty():
		Middle.finish(middle)
	for k: Vector2i in _heights_jobs:
		WorkerThreadPool.wait_for_task_completion(int(_heights_jobs[k]["task"]))
	_heights_jobs.clear()
	for k: Vector2i in _kept.keys():     # (item 381: squares kept out of the tree are freed with the city, or they would leak: nothing else holds them)
		_unkeep(k).free()
	for k: Vector2i in _up:              # (a square half built: its ground's points may still be being made)
		var c = _have(k)
		if c != null and c.has("building"):
			if c["building"].has("ground_task"):
				WorkerThreadPool.wait_for_task_completion(int(c["building"]["ground_task"]))
			_free_unplaced(c["building"])
	if bake:                             # (what --bake did this run: tools say it with --ahead --bake)
		print("BAKE GROUNDS: %d squares' heights read from their files (files opened in %.1f ms in all); street things put back from %d (%.1f ms in all); trees put back from %d (%.1f ms in all); buildings put back from %d (%.1f ms in all; the most in one frame %.2f, %s; at most %d frames a square)" % [int(bake_stats.get("heights", 0)), float(bake_stats.get("file_ms", 0.0)), int(bake_stats.get("things_read", 0)), float(bake_stats.get("things_ms", 0.0)), int(bake_stats.get("trees_read", 0)), float(bake_stats.get("trees_ms", 0.0)), int(bake_stats.get("buildings_read", 0)), float(bake_stats.get("buildings_ms", 0.0)), float(bake_stats.get("buildings_most", 0.0)), str(bake_stats.get("buildings_most_at", "")), int(bake_stats.get("buildings_frames", 0))])
		var st: Array = Baked.stamp_stats()
		print("BAKE STREETS: %d read from their files in %.1f ms (slowest %.2f ms, %s); %d kept as built, written in %.1f ms (slowest %.2f ms); %d stale; refused: %s; stamps worked out %d (%.2f ms each, most %.2f), index %s; files refused and deleted: %s" % [bake_stats["read"], bake_stats["read_ms"], bake_stats["read_most"], bake_stats["read_most_at"], bake_stats["kept"], float(bake_stats.get("keep_ms", 0.0)), float(bake_stats.get("keep_most", 0.0)), bake_stats["stale"], str(bake_stats["refused"]), st[0], float(st[1]) / maxi(1, st[0]), st[2], "trusted" if Baked.index_trusted() else "not trusted", str(Baked.refused) if not Baked.refused.is_empty() else "none"])
		var hs: Array = Baked.hash_stats()
		print("BAKE HASHES: %d model and scene files read for the stamps in %.1f ms on the main thread (most %.1f ms, %s); %d on another in %.1f ms (%d not given back); %d squares waited for theirs; the wait given up %d times" % [
			hs[0], hs[1], hs[2], str(hs[3]).get_file(), Baked.hash_off_stats()[0], Baked.hash_off_stats()[1], Baked.hash_off_stats()[2], int(stats.get("stamp_asks", 0)), int(stats.get("stamp_late", 0))])
		Baked.write_index(self)
		if bake_ahead != null:
			print(bake_ahead.summary())


## Every finished job taken in (once a frame, from _work).
func _heights_reap_all() -> void:
	for k: Vector2i in _heights_jobs.keys():
		_heights_reap(k, false)


## Host: a breakable street thing (see core/street_piece.gd) has been broken. Everyone is
## told; each machine takes it out of its block (_take_out), and it stays gone this game.
func break_thing(key: String, by: int = 0, id := "", at := Vector3.ZERO) -> void:      # (id and at: given for a thing with no body of its own, core/knock.gd)
	if not multiplayer.is_server() or broken_things.has(key):
		return
	var piece = _piece_of(key)
	if piece != null:
		at = (piece[2] as Node3D).global_position
		id = piece[2].thing_id
	stats["things_broken"] = int(stats.get("things_broken", 0)) + 1
	if id != "":
		broken_kinds[key] = {"id": id, "day": int(Net.shared.get("day", 0))}
	Net.share_add("broken_things", key, true)      # (this one entry, not the table: a late joiner is sent the table whole)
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
func _take_out(key: String, quiet: bool = false) -> void:
	var piece = _piece_of(key)
	if piece == null:
		if knock != null:                # one with no body of its own (a sign), or not built here: it is left out when it is
			knock.take_out(key, quiet)
		return
	var body: Node3D = piece[2]
	var spec: Dictionary = Mods.data("street").get(body.thing_id, {}).get("breaks", {})
	var mm: MultiMesh = (piece[0] as MultiMeshInstance3D).multimesh
	mm.set_instance_transform(int(piece[1]), Transform3D(Basis().scaled(Vector3.ZERO), body.position))
	if not quiet and body.is_inside_tree() and body.is_visible_in_tree():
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
	var masts: Array = lights.get("masts", [])
	for one in signal_posts:
		var j: Vector2i = one[0]
		var n: Vector2i = one[1]
		if true:
			var use := path
			var mast_w = way_of(n, j) if not masts.is_empty() else null
			if mast_w != null:                   # (item 282: a way of these kinds and width wears a mast arm over its lanes; the lamps and their rule are the post's)
				for ms in masts:
					if ms is Dictionary and (ms.get("kinds", []).is_empty() or ms.get("kinds", []).has(str(mast_w["kind"]))) \
							and float(mast_w["width"]) >= float(ms.get("min_width", 0.0)):
						use = model_path(str(ms["model"]), str(map.get("mod_dir", Mods.dir_of("base"))))
						break
			var model: Node3D = Mods.model(use)
			if model == null:
				push_warning("City: no traffic light model at %s." % use)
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
				# Item 315: drawn to the map's traffic_lights "seen_to" (metres; 380, a post some 8 pixels
				# high there) and faded out over "seen_margin" past it, not cut: from the air the cut was a
				# pop every few seconds (tools/heli_popin.gd). square_fade_old: cut at 380, as before.
				mi.visibility_range_end = float(lights.get("seen_to", 380.0))
				if not square_fade_old and float(lights.get("seen_margin", 40.0)) > 0.0:
					mi.visibility_range_end_margin = float(lights.get("seen_margin", 40.0))
					mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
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
			if use != path:
				model.set_meta("mast", use)
			_signal_root.add_child(model)
			model.global_transform = Transform3D(Basis.looking_at(going, Vector3.UP), at)
			var post := CollisionShape3D.new()
			var shape := CylinderShape3D.new()
			shape.radius = 0.1 if use == path else 0.17
			shape.height = 3.0
			post.shape = shape
			body.add_child(post)
			post.global_position = at + Vector3.UP * 1.5
	_show_signals()


## What the lamps are showing on this machine, for the tests: one of "green", "amber",
## "red" for each of the two sets of lights (the roads that go first, then the others),
## and, if there are three-phase corners, for each of their three turns.
## "" for a set with no lamp lit, or more than one.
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
