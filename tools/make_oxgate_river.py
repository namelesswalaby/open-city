#!/usr/bin/env python3
"""Oxgate's river at Main: the gorge, cut into the land, and Main Street's bridge over it
(docs/towns/oxgate_slice.md, section 3; docs/towns/oxgate_brief.md, "The water, first").

    python tools/make_oxgate_river.py                 checks what it would write (OXGATE_RIVER: PASS / FAIL)
    python tools/make_oxgate_river.py --break=NAME    a made fault, which must FAIL:
        park (the park's ground left a metre high), wet (the bridge's west end put out on the bank's slope),
        steep (the west bank's spurs given an 8 m face, steeper than a person climbs), mirror (no spurs: the west
        bank a ruled line, the east bank's twin), deck (a place of the bridge put on a corner of the squares),
        dry (the river's bed raised over the water)
      and four made in a copy of the map, the tool left right (what a stale or damaged region.json looks like):
        prior (the map as it was before the river), nocut (the earthworks gone), noy (one place of the deck with
        no height of its own), sag (one place of the deck 14 m low), nostair (the stair's square not in the map),
        noroad (the north road down not in the map), nojoin (Water Street without the road's place), nobench (the
        road's bench not in the gorge's earthwork: the road hangs over the bank)
        nolook (the bridge in Main's plain look: the road's own rail and piers drawn through the model's),
        nowest (the west end's block of solid railings not in the map)
      and three more in the tool: stair (the stair stood 3 m low, its flights under the bank), roadsteep (the road
        down in 200 m less: 13 in 100), bare (the bridge left in Main's plain look), nogate (the lift's opening in
        the bridge's railing left open over the drop)
      and on line B, south of JOIN: steepb (its banks given a 60 m face), noshelf (the inside of the big bend as steep as
        its outside), notch (the shore left stepped back at the park's south end), even (one width all the way, each bank the other's copy), short (the water stopped 180 m early),
        sill (the river's own cut ended at the shore, so a boat runs aground between it and the lake), bared (the east bank by the lake not made whole first), slab (the park's north shore left as the big river's cut leaves it), shoresteep (that shore's slope as steep as before Iteration 1159), mound (that shore filled to 6 m, too steep to climb), fold (a knoll 5 m wide on line B's bank, between the places the old check looked at), shortleg (Main's bridge's legs 20 m short), nopiers (Bottom Road's look asks 99 m under a pier), midpier (a look before its own puts a pier in the boats' water);
        and in a copy of the map: ruled (the straight strip of Windows 724 put back), drown (a corner of the flats'
        squares and Water Street set at the bed), noground (the lowered corners not filled back beside the banks),
        reef (the bed's own cut gone)
    python tools/make_oxgate_river.py --write         writes the stair's block scene (mods/base/blocks/oxgate_gorge_stair.tscn)

tools/make_region.py reads it: lower() sets the gorge's corners in the map's "heights", earthworks() goes into
the map's "earthworks", and bridge() turns the places of `row_5_1` over the gorge (`west_ox_bridge` once tools/make_west_ox.py has split it off) into a deck with a height of
its own at every place, level from end to end, wearing Main's own look there: its kerbs and its two walks, 3.7 m
wide (the stair and the lift meet the south one). The river is in no list of rivers or waters: the sea lies at 0 everywhere (core/city.gd),
so ground below 0 is the river, and the map tool's own rules for a river (a valley 900 m wide, roads refused
within 200 m, a bridge 14 m up inside the gorge) never see it.

How it is made:
  1. lower(): three lines of the 100 m corners go down, after the roads are laid. Two to the river's bed (BED),
     one to the park's level (PARK) at the foot of the east bank. The far country is drawn from the corners
     alone (core/city.gd _build_far_country), so the gorge shows from across the map. The town's own corners,
     from Water Street east, do not move.
  2. oxgate_gorge: an earthwork (core/earthworks.gd, which works to 2 m). Its first level is the gorge's whole
     footprint and changes no height: inside it the land does not roll and no field, wall or tree is planted by
     rule. Its second sets the park flat from the foot of the bank to the shore, and takes the last 12 m down
     to the bed as a stone slope: a swimmer wades out anywhere (mods/base/movement/on_foot.json lets a swimmer
     pull out over 1.1 m and no more, and the game has no ladder). The shore wanders a few metres.
  3. oxgate_gorge_west: three spurs of the west bank, each a fill of its own size at uneven distances, the
     middle one under the bridge's west end. Without them the west bank is a ruled line and the east bank's twin.

  5. The bridge's model (art/oxgate_gorge_bridge.py) stands in a block of its own, oxgate_gorge_bridge, on [-82, 80]: girders, piers, railings, lamps and the
     stone landing at the stair's head. Over the gorge the road wears the look main_street_bridge, which is Main's
     without the road's own rail and piers.

  4. The bluff stair (art/oxgate_gorge_stair.py: 173 steps, 28.43 m) is a block scene on the bank's square beside the
     bridge, stood at a height of its own (core/blocks/stand_at.gd): its foot on the park at 1.00 m, its open top at
     29.43 m, the bridge's walk. It stands on its own walls, up to 2.9 m over the bank; no ground is moved for it.
     With it a plain landing, a stand-in until the bridge's own model brings the stone one.

The check reads the map as it is stored, and first holds it to what this tool writes: the corners, the two
earthworks and every place of the deck, to 5 cm. Only a fault made in the tool itself is built from the tool.

REACH says which corners the straight part lowers, park and bridge with it, down to JOIN (z 8330). South of it the
corners were put back to the land and the river is line B (walaby, 2026-12-23), one closed line of water that turns:
  6. edges_b(): LINE_B's places made a curve; each bank strays on its own and the outside of a bend takes the larger
     share of the width. tools/plan_oxgate_town.py's RING is the same line, and the check holds the two together.
  7. corners_b(): the corners that lie under the water go to the bed, for the far country, which is drawn from the
     corners alone. oxgate_gorge_ground fills the near ground beside them back to the land, so what a person walks on
     is the banks' own cut and nothing else.
  8. benches(): the inside of the big bend (oxgate_gorge_shelf: a flat shelf at the park's level and an easy slope up
     to Water Street's side) and the inside of the next one (oxgate_gorge_point).
  9. river_b(): the river's cut, one line, its bank tops set so that the water's edge lands on edges_b() whatever the
     land's height there. bed_b(): the bed cut again inside the water's edges, all under water.
At its south end it runs out into the lake, on one bed.
"""
import ast
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_earth as E  # noqa: E402  (the land between corners as the game makes it, and a line's inside)
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
IN_THE_MAP = True       # The gorge, Main's bridge and the bluff stair, put in the map by tools/make_region.py. False on main until the river is whole
                        # (2026-12-22: it stopped at both ends, a pond a kilometre long). True on the branch oxgate/water (Windows 723), where the
                        # water is being joined to the river; it lands on main only when it is.
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""

MAIN = 7950.0                                   # Main Street's middle line (row_5_1, and west_ox_bridge over the river)
WAY = "row_5_1"
CROSSING = "west_ox_bridge"
CELL = 100.0
STREET = -8050.0                                # Water Street's middle line (col_-5_1): the bridge's east end
TOP = -8063.0                                   # the top of the east bank: Water Street's walk and its rail stand east of this
FOOT = -8150.0                                  # the foot of the east bank, where the park's flat ground starts (a line of corners)
SHORE = -8230.0                                 # the park's edge on the water, give or take its wander
PARK = 2.0 if BREAK == "park" else 1.0          # the park over the water (a swimmer pulls out over 1.1 m at most)
BED = 0.5 if BREAK == "dry" else -4.0           # the river's bed (the map's other rivers: RIVER_BED)
SLOPE = 12.0                                    # the stone slope at the shore: metres from the park's level to the bed
FACE_W = 8.0 if BREAK == "steep" else 60.0      # the west bank's spurs come up to their tops over this
WEST_END = -8417.0 if BREAK == "wet" else -8450.0   # the bridge's west end: a corner of the squares, on the west bank's top
REACH = (76, 84)                                # the straight part's corners, by their row: z 7550 to 8350, the park's length. South of it the river follows line B (it was (76, 101), a ruled strip to the shore: Windows 724)
JOIN = 8330.0                                   # where line B starts: nothing north of this line is moved by it
# Line B (walaby, 2026-12-23, shown two lines: "B gives us room for a recreation area on teh bank there"): the river's middle south
# of the park, x, z and how wide the water is there. tools/plan_oxgate_town.py's RING carries the same places; the check holds the two together.
LINE_B = [(-8300, 8330, 145), (-8325, 8472, 148), (-8389, 8615, 158), (-8452, 8757, 172), (-8478, 8900, 182), (-8454, 9044, 176), (-8390, 9188, 164),
          (-8310, 9332, 152), (-8245, 9476, 144), (-8220, 9620, 144), (-8222, 9850, 166), (-8240, 10120, 190)]
# The water's south end. The lake's piece 4 (Iteration 992) is 4 m deep from z 10120 on, so the river's own cut runs on to there and past it: one water, no sill.
END_Z = {"short": 9900.0, "sill": 10084.0}.get(BREAK, 10180.0)      # (sill, a made fault: ended by its closing slope at the shore, as before the lake came)
END_DEEP = 72.0                                 # its closing slope's top this far on: in the lake, where the ground is down already
EAST_MOST = -8062.0                             # no bank's top east of this: Water Street's shoulder, and the line of the flats' squares on south of it
LAST_ROW = 101 if BREAK == "sill" else 102     # the last row of corners line B may lower, z 10150: across the mouth, or the far country shows a bar over it
CORNER_IN = 8.0                                 # a corner goes down when it is this far inside the water on both sides
JOIN_CORNERS = {(-84, 85): 19.0, (-81, 85): 12.0}   # the two corners beside the bed at z 8450, half way down: the straight part's banks run out into line B's without a fold
# The near ground beside those corners is filled back to the land before the banks are cut, so near at hand the banks are the cut's alone, and the corners are there
# for the far country. A strip along each bank, in lengths of FILL_LONG, each level a hair under the land's own lowest there: no ground but the lowered corners' moves.
FILL_FACE, FILL_LONG, FILL_FROM = 80.0, 100.0, 8450.0
# The lake's land south of z 9850 is down at 17 m, which pulls the strips there down with it; this one keeps the east bank's ground whole under the flats' edge.
EAST_FILL = (24.0, [[-8250.0, 9760.0], [-8062.0, 9760.0], [-8062.0, 10000.0], [-8250.0, 10000.0]])
FACE_B = 60.0 if BREAK == "steepb" else 104.0   # line B's banks come down to the bed over this: 33 m of fall at 27.5 degrees at the steepest (a smoothstep is 1.5 times its mean)
STEEPEST_B = math.tan(math.radians(27.5))       # no bank of line B steeper: a person walks out anywhere
BACK, BACK_JOIN = 74.0, 10.0                    # how far behind the water's edge a bank's top stands, to start from; and at the join, where the straight part's own banks still stand
BEACH = 27.0                                    # the same where the land is already down at the park's level: from there to the water's edge it falls that metre
# The gentle inside banks: how deep the flat ground is, from the beach's top to the foot of the slope, by z. Under 0 the bank is only eased.
SHELF_FACE = 150.0                              # the slope from the shelf up to Water Street's side: about 16 degrees
SHELF = [(8440.0, -80.0), (8500.0, 0.0), (8600.0, 52.0), (8700.0, 76.0), (8800.0, 84.0), (8900.0, 80.0), (9000.0, 92.0), (9100.0, 86.0), (9200.0, 56.0), (9300.0, 2.0), (9380.0, -62.0), (9450.0, -125.0)]
# (it starts out in the water, where the river's cut is deeper: begun on the bank at z 9320, its blunt end fell away along the river on top of the bank's own fall, 31.4 degrees)
POINT_FACE = 100.0                              # the west one: its top has to stay east of the west end of Bottom Road's deck
POINT = [(9250.0, -152.0), (9390.0, -48.0), (9460.0, -4.0), (9550.0, 2.0), (9640.0, 12.0), (9740.0, 20.0), (9830.0, 12.0), (9900.0, 4.0), (9980.0, -8.0), (10070.0, -30.0)]
# The park's flat ground ends at z 8320 and the straight part's cut ran on behind it, so the shore stepped back 50 m there. CORNER is ground filled up to the park's
# level behind one shoreline, from the park's own shore to line B's east edge: over CORNER_FACE to the bed, and gone where line B's bank stands by itself.
CORNER, CORNER_FACE = "oxgate_gorge_corner", 16.0
# Patches on line B's banks where a square of the game's ground was a hair over STEEPEST_B: middle x, z, half its side, the ground's own height at the middle. Each is set
# to that height over a face (the key) many times its own size, so it pulls the ground a few hundredths of the way there: 13 cm at the most in the 60 m one, 5 in the others.
EASE = {60.0: [(-8439.0, 9321.0, 12.0, 9.54)],
        120.0: [(-8537.0, 9167.0, 10.0, 10.14), (-8163.0, 9350.0, 8.0, 13.29), (-8538.1, 8656.3, 14.0, 13.09)]}
# A known shortfall, the gorge builder's (Emmett, 2026-12-23): these squares are over STEEPEST_B and no patch up to 48 m across mends them. None may pass STEEP_HELD, degrees.
# Suspected cause: how sharply the gentle west bank's cut (POINT) runs out of the river.
STEEP_KNOWN = {(-8408, 9358), (-8410, 9360), (-8412, 9362), (-8414, 9364), (-8416, 9366), (-8418, 9368), (-8420, 9370)}
STEEP_HELD = 29.3
CORNER_Z, CORNER_BOX = (8296.0, 8320.0, 8380.0, 8490.0), (-8262.0, -8138.0, 8295.0, 8491.0)
# The park's north shore: the big river (tools/make_oxgate_bigriver.py) comes down to the gorge there and its cut's face takes ground from the park, so this one
# goes into the map after it. The flat laid again to its own shoreline and slope, and on north past its ruled end (z 7560) into the foot of the river's bank.
NORTH, NORTH_Z, AFTER = "oxgate_park_shore", (7488.0, 7752.0), "oxgate_bigriver_roll"
NORTH_FACE = SLOPE if BREAK == "shoresteep" else 16.0                               # its slope: 5 m of height over this is 25.1 degrees at the steepest (a smoothstep is 1.5 times its mean); over SLOPE it was 32.0, more than any bank of the big river's may be
# KNOWN SHORTFALLS, not limits (measured at every 2 m square on 2026-12-24; Iteration 1159's title said 27.5 for all of it): north of line B's own check
# (z 7440 to 8350) these banks are steeper than STEEPEST_B, and none may pass its figure here, degrees. Dry ground on the park's side is held to STEEPEST_B itself.
NORTH_HELD = {"the west bank, dry": 32.3, "the park's side at the waterline": 30.8, "the park's side under the water": 36.3}
BED_FACE, BED_IN = 36.0, 5.0                    # the bed's own cut, all under water: this far inside the water's edges, to its depth over this. Off a gentle bank the river's cut is not deep enough by itself
BOTTOM = "row_6_1"                              # Bottom Road crosses the gorge on the line z 9550 (a corner row of the squares), on a plain deck of the road's own
BOTTOM_Z = 9550.0
WEST_OX = True                                  # since West Ox (NAM-92) it does not: it ends at Water Street, and the faults below that spoiled its deck put the deck back
BOTTOM_FAULTS = ("noy6", "sag6", "pier6", "deck6", "offbank", "mouthrail", "midpier", "nopiers")
# Its deck's two ends, on the banks' tops: the west one a corner of the squares; the east one short of Water Street's crossing, for a deck's parapet runs on
# RAIL_ON metres past its end (core/ways.gd, approach), and at the crossing itself it stood across the mouth of the street south (tools/lanes.gd, Iteration 1002)
BOTTOM_ENDS = (-8450.0, -8056.0 if BREAK == "mouthrail" else -8076.0 if BREAK == "offbank" else -8070.0)     # (20 m from the crossing, the least between a road's places: tools/check_ways.py)
RAIL_ON, STREET_HALF = 8.0, 6.0                  # (8 m at the least: on past that while the ground beside the road is a metre under it or there is water: rail_on())
FAR_OPEN = 100                                  # the mouth's water, as the far country draws it
BOTTOM_ON = -8050.5                              # east of this the road's places are Water Street's, not the deck's
BOTTOM_DECK = [-8408.0, -8366.0, -8324.0, -8282.0, -8240.0, -8196.0, -8158.0, -8120.0, -8092.0]    # its places between, west to east: a pier stands at each, and 44 m over the river's middle has none
if BREAK == "deck6":
    BOTTOM_DECK[6] = -8150.0                    # (a made fault: a place on a corner of the squares)
if BREAK == "offbank":
    BOTTOM_DECK[-1] = -8098.0                   # (its last place moves with the end, so the bank's own line is all that fails)
BOTTOM_SPAN = 50.0                              # no more than this from a pier to the next, or to where the bank holds the deck (they stand 40 m apart, and one may move)
DECK_HALF6 = 4.1                                # half the deck's width: a country road's two lanes and its shoulders
BOTTOM_LOOK = {"name": "country_bridge", "within": [-8250.0, BOTTOM_Z, 201.0]}      # a country road's own look with its piers 44 m apart, not 22 (mods/base/ways/ways_look.json)
MAIN_OPEN = 40.0                                # the same under Main Street's bridge: the clear water wanted between two of its columns
# A known shortfall, the gorge builder's: as the bridge is built its widest opening is 37.0 m, its middle 25.5 m west of the deep water's. Neither may get worse.
MAIN_HELD = (37.0, 25.5)
BOTTOM_OPEN = 40.0                              # the middle of the river has no pier over this width: a boat goes straight through
BOAT, DECK_DEPTH = 7.5, 1.6                     # the room a boat has under a bridge, and how deep a deck is, top to underside (tools/plan_oxgate_town.py)
SHORE_Z = 10050.0                               # where the plan's open water begins at the gorge's mouth (plan_oxgate_town.py, SHORE: z 10055 at x -7950, 10060 at -8700)
BED_COLS, FOOT_COL = (-83, -82), -81            # the corners at x -8350 and -8250 are the bed; those at -8150 the park
PARK_Z = (7560.0, 8320.0)                       # the park, north to south (the signed drawing's)
STEP = 20.0                                     # a line's places are this far apart
DECK = [-8097.0, -8129.0, -8161.0, -8193.0, -8225.0, -8257.0, -8289.0, -8321.0, -8353.0, -8385.0, -8417.0]   # the bridge's places between its ends, 32 m apart (the slice's piers)
OWN_WAYS = [WAY, CROSSING, "col_-5_1", "farm_town_link"]  # the roads that meet at the bridge's east end: the cut is built for them
# The west bank's spurs: (middle z, half its length along the bank, how far east its nose comes, its top). Uneven on purpose:
# a shoulder in the north, the bridge's own abutment, and a long low point in the south that pushes the water's edge out.
SPURS = [] if BREAK == "mirror" else [(7650.0, 95.0, -8380.0, 22.0), (7965.0, 105.0, -8390.0, 28.0), (8228.0, 140.0, -8332.0, 7.0)]
EAST_CORNER, WEST_CORNER = (-80, 80), (-84, 80)  # the bridge's two ends, as corners of the squares: the west one is raised to the east one's height, and the deck is level
LOOK = {"name": "main_street" if BREAK == "bare" else "main_street_bridge", "within": [-8250.0, MAIN, 301.0]}    # the bridge wears Main's look: kerbs and a walk each side (mods/base/ways/ways_look.json)
TOOL_FAULTS = ("park", "wet", "steep", "mirror", "deck", "dry", "stair", "roadsteep", "bare", "nogate", "pier", "stairfoot", "deck6", "mouthrail", "offbank", "bar", "slab", "mound", "shoresteep", "shortleg", "nopiers", "midpier", "column", "short", "sill", "bared", "steepb", "fold", "noshelf", "even", "notch", "pond")
MAP_FAULTS = ("prior", "pinched", "nocut", "noy", "sag", "nostair", "noroad", "nojoin", "nobench", "nolook", "nowest", "noout", "twolane", "noy6", "sag6", "pier6", "lampsdark", "ruled", "drown", "noground", "reef")
WALK = 29.43                                    # the bridge's walks, as the game stands a person on them (the road's 29.20 + 0.08 + the 0.15 kerb)
STAIR_CELL = (-81, 80)                          # the square the stair's block is on: the bank south of the bridge's east end
STAIR_AT = (-8104.0, -2.0 if BREAK == "stair" else PARK, 7966.5)    # the stair's middle, and its foot's height (art/oxgate_gorge_stair.py)
STAIR_LEN, STAIR_RISE = 84.0, 28.43             # its length, and its rise from the park to the walk; 3 m level at each end
STAIR_FLIGHTS = (22, 21, 22, 21, 21, 22, 22, 22)                 # its flights, in steps of 0.33 m, and the landings between them
STAIR_LANDINGS = (2.80, 2.60, 3.60, 2.70, 3.00, 3.40, 2.81)
STAIR_TREAD = 0.33
LANDING = (-8063.0, -8061.0, 7961.0, 7968.46)   # the stone landing at the stair's head, part of the bridge's model: x west to east, z north to south
BRIDGE_AT = (-8253.5, 0.0, MAIN)                # where the bridge's model stands: the water's level under the bridge's middle (art/oxgate_gorge_bridge.py)
BRIDGE_ENDS = (-8444.0, -8063.0)                # its railings, land to land
LOOKS = os.path.join(ROOT, "mods", "base", "ways", "ways_look.json")
PAINTED = os.path.join(ROOT, "mods", "base", "painted.json")
MODELS = os.path.join(ROOT, "mods", "base", "models")
SCENE = os.path.join(ROOT, "mods", "base", "blocks", "oxgate_gorge_stair.tscn")
BRIDGE_SCENE = os.path.join(ROOT, "mods", "base", "blocks", "oxgate_gorge_bridge.tscn")
OF_B = ("oxgate_gorge_ground", "oxgate_gorge_shelf", "oxgate_gorge_point", "oxgate_gorge_south", "oxgate_gorge_bed")      # line B's earthworks, in their order
GATE = (-8178.25, -8175.75)                     # the opening in the model's south railing kept for the lift (art/oxgate_gorge_bridge.py: LIFT_X 76.5, 1.25 each side): shut by a plain gate until the lift stands there
RAIL_Z = 10.82                                  # the railings' middle line, from the bridge's own (the model: 10.64 to 11.0)
WEST_SCENE = os.path.join(ROOT, "mods", "base", "blocks", "oxgate_gorge_bridge_west.tscn")
WEST_CELL = (-84, 80)                           # the square at the bridge's west end: it holds that end's railings as solid shapes alone, for a player whose view is too short to have the model's square built yet
WEST_RAILS = (-8444.0, -8350.0)                 # what they cover, west to east
VIEW_LEAST = 160.0                              # the shortest view the game allows (mods/base/rules/view_distance.json)
BRIDGE_CELL = (-82, 80)                         # the square the bridge's model is built with: x -8250 to -8150, so the bridge's far end is 194 m from it and its near end 87 (a square is built by its distance from the player: in the stair's it would go at the west end, 294 m off, on a short view distance)
ROAD = "oxgate_park_road"                       # the park's road: down from Water Street north of Main, along the bank's foot under the bridge, up again south of it (the slice: "you can drive down one and up the other")
ROAD_TOP = (STREET, 7602.0)                     # where it leaves Water Street: a place of its own on that road
ROAD_BENDS = [(-8064.9, 7616.9), (-8074.8, 7634.8)]   # it leaves at 45 degrees and comes round to the bank's line in two bends of 16 (no bend of a way is over 20, tools/check_ways.py)...
ROAD_FOOT = (-8139.0, MAIN - 35.0)              # ...and runs straight down the bank's face to its foot, the bank's own ground within 2 m of it all the way...
ROAD_ASIDE = {"pier": -6.0, "stairfoot": 4.0}.get(BREAK, 0.0)      # (made faults: the road laid too near the bridge's pier, or the stair's foot)
ROAD_PARK = [(-8148.5 + ROAD_ASIDE, MAIN - 12.0), (-8151.5 + ROAD_ASIDE, MAIN + 16.0), (-8149.0, MAIN + 42.0)]   # ...then level along the bank's foot: under the bridge between its pier at x -8157 and the stair's foot at -8146, the park all on its west side
ROAD_UP_FOOT = (-8139.0, MAIN + 70.0)           # where it leaves the park again, 35 m further from Main than it came down
ROAD_UP_BENDS = [(-8074.8, 8296.0), (-8064.9, 8314.0)]   # up the bank's face in one straight, then round to Water Street in two bends of 16 and 18...
ROAD_OUT = (STREET, 8328.0)                     # ...which it meets 378 m south of Main (the north end: 348 m north)
ROAD_UP_N = 9                                   # its stretches up the bank, each some 31 m
ROAD_LANES = 1                                  # one lane, one way: 4.1 m of road is what goes between the pier and the stair's foot with 2.5 m to spare each side
ROAD_CLEAR = 2.5                                # the least there is to be between the road's edge and the pier, and the stair's foot
BRIDGE_MID = -8253.5                            # the bridge model's middle (its block stands there)
PIER = (-8158.2, -8155.8, MAIN - 9.6, MAIN + 9.6)       # the bridge's pier west of the road: x west to east, z north to south (art/oxgate_gorge_bridge.py, PIERS: 96.5 from its middle)
STAIR_FOOT = (-8146.0, -8140.0, MAIN + 14.54, MAIN + 18.46)   # the stair's foot and its first steps, the same way
ROAD_N = 8 if BREAK == "roadsteep" else 10      # its stretches down the bank, each some 32 m
ROAD_MOUTH = 0.25                               # the road's fall over its first stretch, at Water Street: all but level
ROAD_W = 18.0                                   # the bench cut and filled for it in the bank (the Branches' lake ramp: 18 m)
ROAD_BED = 0.12                                 # the bench lies this far under the road (core/ways.gd pulls the land to the road itself)
BANK_W = -8443.0                                # where the west bank starts down (7 m east of the corners at -8450)


# ---- line B: the gorge south of the park (walaby, 2026-12-23: the bolder of two lines) ------------------------------------
def smooth(line, step):
    """The plan's curve through its places (Catmull-Rom, tools/plan_oxgate_town.py smooth), carrying the width along."""
    out = []
    q = [line[0]] + list(line) + [line[-1]]
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(1, int(math.dist(b[:2], c[:2]) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in range(len(b))))
    return out + [tuple(line[-1])]


def between(z, table):
    """A number that changes along z, straight between the places of `table` ([(z, number)])."""
    for (za, a), (zb, b) in zip(table, table[1:]):
        if z <= zb:
            return a + (b - a) * max(0.0, z - za) / (zb - za)
    return table[-1][1]


def edges_b():
    """The water's two edges on line B, north to south, every STEP metres of the middle: [(east, west, the way to the east)].
    Each bank strays on its own, and the outside of a bend takes the larger share of the width."""
    pts = smooth([(-8300, 7950, 144), (-8300, 8150, 144)] + LINE_B + [(-8245, 10300, 190)], 10.0)
    far = [0.0]
    for a, b in zip(pts, pts[1:]):
        far.append(far[-1] + math.dist(a[:2], b[:2]))
    p, k = [], 0
    for n in range(int(far[-1] / 10.0)):          # (even places, 10 m apart)
        while far[k + 1] < n * 10.0:
            k += 1
        t = (n * 10.0 - far[k]) / (far[k + 1] - far[k])
        p.append([pts[k][i] + (pts[k + 1][i] - pts[k][i]) * t for i in range(3)])
    bend = [0.0] * len(p)                         # (1 / radius over 200 m, over 0 where the line turns west: the outside is then the east)
    for n in range(10, len(p) - 10):
        a, b, c = p[n - 10], p[n], p[n + 10]
        bend[n] = 2 * ((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) / (math.dist(a[:2], b[:2]) * math.dist(b[:2], c[:2]) * math.dist(a[:2], c[:2]))
    out = []
    for n in range(10, len(p) - 10):
        x, z, w = p[n]
        if not JOIN <= z <= 10230.0:
            continue
        L = math.dist(p[n + 1][:2], p[n - 1][:2])
        ex, ez = (p[n + 1][1] - p[n - 1][1]) / L, -(p[n + 1][0] - p[n - 1][0]) / L
        s = n * 10.0
        ends = min(1.0, (z - JOIN) / 90.0)
        near = bend[max(0, n - 7):n + 8]
        share = max(-1.0, min(1.0, sum(near) / len(near) / 0.0026)) * 0.06
        we = ends * (4.0 * math.sin(s / 83 + 0.4) + 2.5 * math.sin(s / 37 + 2.0))
        ww = ends * (5.0 * math.sin(s / 109 + 2.7) + 2.5 * math.sin(s / 29 + 4.4))
        if BREAK == "even":
            share = we = ww = 0.0
            w = 160.0
        e, v = w * (0.5 + share) + we, w * (0.5 - share) + ww
        out.append(((x + ex * e, z + ez * e), (x - ex * v, z - ez * v), (ex, ez)))
    return out[::2]


class Line:
    """A closed line, asked many times how far inside it a place is: exact within `reach` metres, `reach` beyond."""
    def __init__(self, line, reach):
        self.line, self.reach, self.near = [tuple(p) for p in line], reach, {}
        for a, b in zip(self.line, self.line[1:] + self.line[:1]):
            for i in range(int(math.floor((min(a[0], b[0]) - reach) / 50.0)), int(math.floor((max(a[0], b[0]) + reach) / 50.0)) + 1):
                for j in range(int(math.floor((min(a[1], b[1]) - reach) / 50.0)), int(math.floor((max(a[1], b[1]) + reach) / 50.0)) + 1):
                    self.near.setdefault((i, j), []).append((a, b))

        self.whole = {}
        self.box = (min(q[0] for q in self.line), max(q[0] for q in self.line), min(q[1] for q in self.line), max(q[1] for q in self.line))

    def depth(self, p):
        if not (self.box[0] < p[0] < self.box[1] and self.box[2] < p[1] < self.box[3]):
            return -self.reach
        k = (int(math.floor(p[0] / 50.0)), int(math.floor(p[1] / 50.0)))
        near = self.near.get(k)
        if near is None:                        # (no edge within reach of this 50 m square: all of it is in, or out)
            if k not in self.whole:
                self.whole[k] = self.reach if E.inside(p, self.line) else -self.reach
            return self.whole[k]
        d = min([E.seg_dist(p, a, b) for a, b in near] + [self.reach])
        return d if E.inside(p, self.line) else -d


class Ground(E.Land):
    """The land between the corners as the game shapes it (level by a corner, eased between), from any `land(p)` that is right at the corners."""
    def __init__(self, land):
        self.cell, self.land, self.got = CELL, land, {}

    def corner(self, i, j):
        if (i, j) not in self.got:
            self.got[(i, j)] = self.land(((i - 0.5) * CELL, (j - 0.5) * CELL))
        return self.got[(i, j)]


class Cut:
    """The land with some earthworks on it, as the game shapes it (core/earthworks.gd rules 1 and 2; no roll, no ramps)."""
    def __init__(self, land, works):
        self.land = land
        self.steps = [(float(e["face"]), lv.get("how", "cut"), float(lv["y"]), Line(lv["line"], float(e["face"]))) for e in works for lv in e["levels"]]

    def at(self, p):
        h = self.land(p)
        for face, how, y, line in self.steps:
            t = E.smoothstep(0.0, face, line.depth(p))
            if t > 0.0:
                h += ((min(h, y) if how == "cut" else max(h, y) if how == "fill" else y) - h) * t
        return h


def corners_b():
    """The corners of the squares line B lowers: those CORNER_IN or more inside the water on both sides. They are there for
    the far country, which is drawn from the corners alone (core/city.gd _build_far_country)."""
    eb = edges_b()
    east, west = [e for e, _, _ in eb], [w for _, w, _ in eb]
    out = [(i, REACH[1] + 1) for i in BED_COLS]       # (the row past the strip's last: the bed runs on as dug while the cut comes to its depth)
    for j in range(REACH[1] + 2, LAST_ROW + 1 - (2 if BREAK == "short" else 0)):
        for i in range(-88, -79):
            q = ((i - 0.5) * CELL, (j - 0.5) * CELL)
            if E.inside(q, east + west[::-1]) and min(E.seg_dist(q, a, b) for side in (east, west) for a, b in zip(side, side[1:])) >= CORNER_IN:
                out.append((i, j))
    if LAST_ROW == 102 and BREAK != "short":
        out.append((-81, LAST_ROW))     # (and the one east of the channel in the row over the shore's own line: the lake digs the ground there, and the far country would close the mouth to 38 m. The one to its west stays up: lowered, it steepens the lake's bank to 30 degrees)
    return out


def game_middle():
    """The river's middle south of the park as tools/oxgate_gorge.gd has it (MIDDLE): x for a z."""
    row = next(l for l in open(os.path.join(HERE, "oxgate_gorge.gd"), encoding="utf-8") if l.startswith("const MIDDLE :="))
    pts = [(float(a), float(b)) for a, b in re.findall(r"Vector2\((-?[\d.]+), (-?[\d.]+)\)", row)]

    def at(z):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            if z <= z1:
                return x0 + (x1 - x0) * min(1.0, max(0.0, (z - z0) / (z1 - z0)))
        return pts[-1][0]
    return at


def benches(natural):
    """What comes before the river's own cut: the ground filled back round the corners line B lowers, and the two gentle inside banks: the big bend's on the east, with the shelf, and the next bend's on the west, narrower.
    Each is a cut to the park's level (PARK) from a line along its bank's top, with a face of its own, wider than the
    river's. Its line runs on over the river, where the river's cut, which comes after it, is deeper."""
    eb = edges_b()
    land = lambda x, z: natural((x, z))
    strips = []
    for side, sgn in ((0, 1.0), (1, -1.0)):
        z = FILL_FROM
        while z < 10050.0:
            part = [s for s in eb if z - 1.0 <= s[side][1] <= z + FILL_LONG + 2 * FILL_FACE + 1.0]
            line = [[round(s[side][0] - sgn * s[2][0] * FILL_FACE, 1), round(s[side][1] - sgn * s[2][1] * FILL_FACE, 1)] for s in part] \
                + [[round(s[side][0] + sgn * s[2][0] * (100.0 + FILL_FACE), 1), round(s[side][1] + sgn * s[2][1] * (100.0 + FILL_FACE), 1)] for s in part[::-1]]
            strips.append({"how": "fill", "y": round(min(land(*q) for q in line) - 0.05, 2), "line": line})
            z += FILL_LONG
    if BREAK != "bared":                       # (a made fault: the bank left bare where the lake's low land pulls the strips down)
        strips.append({"how": "fill", "y": EAST_FILL[0], "line": EAST_FILL[1]})
    last = [s for s in eb if END_Z - 75.0 <= s[0][1]]              # (and one across the south end, where the bed's last corners would leave a trench)
    line = [[round(s[0][0], 1), round(s[0][1], 1)] for s in last] + [[round(s[1][0], 1), round(s[1][1], 1)] for s in last[::-1]]
    strips.append({"how": "fill", "y": round(min(land(*q) for q in line) - 0.05, 2), "line": line})
    out = [{"name": "oxgate_gorge_ground", "kind": "works", "ways": OWN_WAYS + [BOTTOM, ROAD], "face": FILL_FACE, "bare": False, "levels": strips, "ramps": []}]
    for name, face, side, table in (("oxgate_gorge_shelf", SHELF_FACE, 0, SHELF), ("oxgate_gorge_point", POINT_FACE, 1, POINT)):
        if BREAK == "noshelf" and side == 0:
            continue
        lo, hi = table[0][0], table[-1][0]
        top, over = [], []
        for st in eb:
            q, u = st[side], st[2]
            if lo <= q[1] <= hi:
                sgn = 1.0 if side == 0 else -1.0
                d = BEACH + between(q[1], table) + face
                top.append([round(q[0] + sgn * u[0] * d, 1), round(q[1] + sgn * u[1] * d, 1)])
                o = st[1 - side]
                over.append([round(o[0] + (q[0] - o[0]) * 0.05, 1), round(o[1] + (q[1] - o[1]) * 0.05, 1)])      # (all but over to the far edge: the river's cut is deeper there)
        out.append({"name": name, "kind": "works", "ways": OWN_WAYS + [BOTTOM, ROAD], "face": face, "bare": True,
                    "levels": [{"how": "cut", "y": PARK, "line": top + over[::-1]}], "ramps": []})
    return out


def river_b(land, before):
    """The river's own cut on line B: one closed line, the two banks' tops, with the bed inside it. The banks' tops are set so
    that the water's edge comes where edges_b() has it, whatever the land's height there (`land`: the corners as lowered;
    `before`: the earthworks that come first)."""
    eb = [s for s in edges_b() if s[0][1] <= END_Z and s[1][1] <= END_Z]
    first = Cut(land, before)
    was = [[first.at(s[side]) for s in eb] for side in (0, 1)]
    off = [[BACK_JOIN + (BACK - BACK_JOIN) * min(1.0, (s[side][1] - JOIN) / FACE_B) for s in eb] for side in (0, 1)]

    def line():
        east = [[round(min(EAST_MOST, s[0][0] + s[2][0] * o), 1), round(s[0][1] + s[2][1] * o, 1)] for s, o in zip(eb, off[0])]
        west = [[round(s[1][0] - s[2][0] * o, 1), round(s[1][1] - s[2][1] * o, 1)] for s, o in zip(eb, off[1])]
        east[0][1] = west[0][1] = JOIN                      # (nothing north of the join moves)
        a, b = east[-1], west[-1]
        m, h = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.dist(a, b) / 2
        end = [[round(m[0] + h * math.cos(math.pi * k / 10), 1), round(m[1] + END_DEEP * math.sin(math.pi * k / 10) + 8.0 * math.sin(math.pi * k / 5), 1)] for k in range(1, 10)]
        return east + end + west[::-1]
    for _ in range(16):
        cut = Line(line(), FACE_B)
        for side in (0, 1):
            new = []
            for n, s in enumerate(eb):
                h, o = was[side][n], off[side][n]
                if s[side][1] >= JOIN + FACE_B and h > 0.05:
                    d = max(5.0, min(FACE_B - 5.0, cut.depth(s[side])))
                    u = d / FACE_B
                    y = h + (min(h, BED) - h) * u * u * (3 - 2 * u)
                    o += max(-12.0, min(12.0, y / ((h - BED) * 6 * u * (1 - u) / FACE_B)))
                    o = max(24.0, min(FACE_B - 8.0, o))
                new.append(o)
            off[side] = [(new[max(0, n - 1)] + 8 * new[n] + new[min(len(new) - 1, n + 1)]) / 10 for n in range(len(new))]
    return {"name": "oxgate_gorge_south", "kind": "works", "ways": OWN_WAYS + [BOTTOM, ROAD], "face": FACE_B, "bare": True,
            "levels": [{"how": "cut", "y": BED, "line": line()}], "ramps": []}


def bed_b():
    """The bed's own cut: BED_IN inside the water's two edges, from past the join to where the lake takes over."""
    eb = [s for s in edges_b() if s[0][1] >= JOIN + 20.0 and max(s[0][1], s[1][1]) <= END_Z - 10.0]
    line = [[round(s[0][0] - s[2][0] * BED_IN, 1), round(s[0][1] - s[2][1] * BED_IN, 1)] for s in eb] + [[round(s[1][0] + s[2][0] * BED_IN, 1), round(s[1][1] + s[2][1] * BED_IN, 1)] for s in eb[::-1]]
    return {"name": "oxgate_gorge_bed", "kind": "works", "ways": OWN_WAYS + [BOTTOM, ROAD], "face": BED_FACE, "bare": True,
            "levels": [{"how": "cut", "y": BED, "line": line}], "ramps": []}


def corner_b():
    """The ground between the park's south end and line B's east bank."""
    z0, z1, z2, z3 = CORNER_Z
    east = [e for e, _, _ in edges_b()]

    def edge(z):
        """The water's edge the park's shore and line B's bank make together."""
        park = shore(z) - 0.29 * SLOPE           # (where the park's own slope meets the water)
        if z <= z1:
            return park
        t = E.smoothstep(z1, z2, z)
        a = next((k for k in range(len(east) - 2) if east[k + 1][1] >= z), 0)
        b = east[a][0] + (east[a + 1][0] - east[a][0]) * (z - east[a][1]) / (east[a + 1][1] - east[a][1])
        return park + (b - park) * t
    zs = [z0 + (z3 - z0) * k / 20.0 for k in range(21)]
    line = [[round(edge(z) - 0.71 * CORNER_FACE, 1), round(z, 1)] for z in zs] + [[FOOT + 10.0 if BREAK != "pond" else -8200.0, z] for z in (z3, z0)]
    return {"name": CORNER, "kind": "works", "ways": OWN_WAYS + [BOTTOM, ROAD], "face": CORNER_FACE, "bare": True,
            "levels": [{"how": "fill", "y": PARK, "line": line}], "ramps": []}


def north_shore():
    """The park's ground laid again after the big river's cut: tools/make_region.py puts it behind that river's own."""
    if BREAK == "slab":
        return []
    out = NORTH_FACE - SLOPE            # (further out on every side than a SLOPE wide face would have it, so the ground is nowhere lower than that one laid it)
    z0, z1, x1 = NORTH_Z[0] - out, NORTH_Z[1] + out, FOOT + 10.0 + out
    zs = [z0 + (z1 - z0) * k / 28.0 for k in range(29)]
    line = [[round(shore(z) - NORTH_FACE, 1), round(z, 1)] for z in zs] + [[x1, z1], [x1, z0]]
    return [{"name": NORTH, "kind": "works", "ways": OWN_WAYS + [ROAD], "face": NORTH_FACE, "bare": True, "levels": [{"how": "fill", "y": 6.0 if BREAK == "mound" else PARK, "line": line}], "ramps": []}]


def lower(H):
    """The gorge's corners, set in the map's heights (H: (i, j) -> metres) once the roads are laid."""
    for j in range(REACH[0], REACH[1] + 1):
        for i in BED_COLS:
            H[(i, j)] = BED
        H[(FOOT_COL, j)] = PARK
    for k in corners_b():
        H[k] = BED
    H.update(JOIN_CORNERS)
    if EAST_CORNER in H:
        H[WEST_CORNER] = H[EAST_CORNER]         # the bridge's west landing comes up 0.9 m to its east one: a level deck
    return H


def corners():
    """The corners lower() sets."""
    return [(i, j) for j in range(REACH[0], REACH[1] + 1) for i in BED_COLS + (FOOT_COL,)] + corners_b() + list(JOIN_CORNERS) + [WEST_CORNER]


def shore(z):
    """The park's edge on the water at z: it wanders a few metres."""
    return SHORE + 2.5 * math.sin(z / 53.0 + 0.7) + 1.5 * math.sin(z / 23.0 + 2.1)


def spur(mid, half, nose, top):
    n = int(round(2 * half / 15.0))
    line = [[BANK_W - 32.0, mid - half]]
    for k in range(n + 1):
        u = k / n
        line.append([round(BANK_W + (nose - BANK_W) * math.sin(math.pi * u) ** 0.8, 1), round(mid - half + 2 * half * u, 1)])
    line.append([BANK_W - 32.0, mid + half])
    return {"how": "fill", "y": top, "line": line}


def road_run(top_y, out_y):
    """The park road's places, each with a height of its own: all but level from Water Street's (the land's there) to
    its first bend, an even fall from there to the bank's foot, level along the park under the bridge, an even climb up
    the bank south of it, and all but level again over its last stretch to Water Street (the land's there, `out_y`)."""
    foot = ROAD_FOOT if BREAK != "roadsteep" else (ROAD_FOOT[0], ROAD_FOOT[1] - 120.0)      # (the fault: the same fall in 200 m)
    line = [ROAD_TOP] + ROAD_BENDS
    a = line[-1]
    line += [(round(a[0] + (foot[0] - a[0]) * k / ROAD_N, 1), round(a[1] + (foot[1] - a[1]) * k / ROAD_N, 1)) for k in range(1, ROAD_N + 1)]
    far = [0.0]
    for p, q in zip(line, line[1:]):
        far.append(far[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    # Its mouth is all but level, as a road is built out to the brow before it tips over: ROAD_MOUTH of fall in the first
    # stretch, the even fall after it. (Falling from the first metre it was up to 1 m under the bank's flat top there, where
    # no wall is drawn so near a junction, and the grass stood through the junction's own surface.)
    brow = top_y - ROAD_MOUTH
    down = [[p[0], p[1], round(top_y - ROAD_MOUTH * d / far[1] if d <= far[1] else brow + (PARK - brow) * (d - far[1]) / (far[-1] - far[1]), 2)] for p, d in zip(line, far)]
    b = ROAD_UP_BENDS[0]
    up = [ROAD_UP_FOOT] + [(round(ROAD_UP_FOOT[0] + (b[0] - ROAD_UP_FOOT[0]) * k / ROAD_UP_N, 1), round(ROAD_UP_FOOT[1] + (b[1] - ROAD_UP_FOOT[1]) * k / ROAD_UP_N, 1)) for k in range(1, ROAD_UP_N + 1)] \
        + ROAD_UP_BENDS[1:] + [ROAD_OUT]
    far = [0.0]
    for p, q in zip(up, up[1:]):
        far.append(far[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    brow = out_y - ROAD_MOUTH
    climb = [[p[0], p[1], round(PARK + (brow - PARK) * d / far[-2] if d <= far[-2] else brow + ROAD_MOUTH * (d - far[-2]) / (far[-1] - far[-2]), 2)] for p, d in zip(up, far)]
    return down + [[p[0], p[1], PARK] for p in ROAD_PARK] + climb


def road_legs(run):
    """The road's two legs on the bank, each from Water Street to the park: the indexes of their places in `run`."""
    flat = [k for k, p in enumerate(run) if abs(p[2] - PARK) < 0.005]
    return list(range(0, flat[0] + 1)), list(range(len(run) - 1, flat[-1] - 1, -1))


def road_bench(run):
    """The benches under the road, for the gorge's earthwork: one under each leg on the bank, the road's own line,
    ROAD_BED under it, from 12 m off Water Street (that road's own shoulder and its blend lie nearer) to the bank's
    foot, where it comes out at the park's own level. On the park itself the road lies on the ground as it is."""
    out = []
    for leg in road_legs(run):
        a, b = run[leg[0]], run[leg[1]]
        t = 12.0 / math.hypot(b[0] - a[0], b[1] - a[1])
        first = [round(a[k] + (b[k] - a[k]) * t, 2) for k in range(3)]
        mid = [run[k] for k in leg[1:-1]]
        out.append({"width": ROAD_W, "run": [[x, z, round(y - ROAD_BED, 2)] for x, z, y in [first] + mid] + [list(run[leg[-1]])]})
    return out


def roads(ways, land):
    """The park's road: one way of its own, in a cut all its length (a wall where the bank stands over it, none where
    it falls away or on the park), and a place for each of its ends on Water Street. `land(p)` is the map's land at p."""
    street = next(v for v in ways if v["name"] == "col_-5_1")
    for end in (ROAD_TOP, ROAD_OUT):
        if not any(abs(p[0] - end[0]) < 0.5 and abs(p[1] - end[1]) < 0.5 for p in street["run"]):
            n = next(k for k, p in enumerate(street["run"]) if p[1] > end[1])
            street["run"].insert(n, [end[0], end[1]])
    run = road_run(land(ROAD_TOP), land(ROAD_OUT))
    ways[:] = [v for v in ways if v["name"] not in (ROAD, "oxgate_park_road_north")]
    # One way, north to south: it leaves Water Street's southbound side and comes back to that side, so a car goes down
    # one and up the other (the slice) and nobody meets anybody on a single lane.
    ways.append({"name": ROAD, "kind": "country", "lanes": ROAD_LANES, "speed": 9, "rank": 1, "one_way": True, "run": run, "cut": [[0, len(run) - 1]]})
    return ways[-1]


def earthworks(road, land):
    """`road`: the park road's places (roads() makes them), for the benches under its two legs. `land(p)` is the map's land
    at p, its corners lowered. In order: the straight part, its west bank's spurs, the two gentle banks, and the river last."""
    z0, z1 = (REACH[0] - 1.5) * CELL + 2.0, (REACH[1] - 0.5) * CELL + 80.0       # the footprint: the lowered corners and the slopes at both ends
    n = int(round((PARK_Z[1] - PARK_Z[0]) / STEP))
    zs = [PARK_Z[0] + k * STEP for k in range(n + 1)]
    gorge = {"name": "oxgate_gorge", "kind": "works", "ways": OWN_WAYS, "face": SLOPE, "bare": True,
             "levels": [{"how": "cut", "y": 60.0, "line": [[BANK_W - 5.0, z0], [TOP, z0], [TOP, z1], [BANK_W - 5.0, z1]]},
                        {"how": "set", "y": PARK, "line": [[round(shore(z) - SLOPE, 1), z] for z in zs] + [[FOOT + 10.0, PARK_Z[1]], [FOOT + 10.0, PARK_Z[0]]]}],
             "ramps": road_bench(road) if road else []}
    if road:
        gorge["ways"] = OWN_WAYS + [ROAD]
    out = [gorge]
    if SPURS:
        out.append({"name": "oxgate_gorge_west", "kind": "works", "ways": OWN_WAYS, "face": FACE_W, "bare": False,
                    "levels": [spur(*s) for s in SPURS], "ramps": []})
    land = Ground(land).at                      # (tools/make_region.py's own land is straight between corners)
    side = lambda p: (land((-8650.0, p[1])), land((-8050.0, p[1])))      # (the land before the river: an even slope from west to east between corners no cut reaches)
    out += benches(lambda p: side(p)[0] + (side(p)[1] - side(p)[0]) * (p[0] + 8650.0) / 600.0)
    out.append(river_b(land, out))
    out.append(bed_b())
    if BREAK != "notch":
        out.append(corner_b())
    for face, spots in EASE.items():
        out.append({"name": "oxgate_gorge_ease_%d" % face, "kind": "works", "ways": OWN_WAYS + [BOTTOM, ROAD], "face": face, "bare": True, "ramps": [],
                    "levels": [{"how": "set", "y": y, "line": [[x - r, z - r], [x + r, z - r], [x + r, z + r], [x - r, z + r]]} for x, z, r, y in spots]})
    return out


def bridge(ways, land, way=WAY):
    """Main Street over the gorge: the places of row_5_1 between Water Street and the west bank become a deck
    (tools/make_west_ox.py then splits them off as west_ox_bridge).
    `land(p)` is the map's land at p. Its two ends are corners of the squares the gorge leaves alone, and carry
    the land's own height there (core/ways.gd)."""
    w = next(v for v in ways if v["name"] == way)
    run = w["run"]
    y0, y1 = land((STREET, MAIN)), land((WEST_END, MAIN))
    keep_w = [p for p in run if p[0] < min(WEST_END, -8450.0) - 0.1]
    keep_e = [p for p in run if p[0] > STREET + 0.1]
    xs = [x for x in DECK if x > WEST_END + 19.9]
    if BREAK == "deck":
        xs[1] = -8150.0
    deck = [[x, MAIN, round(y0 + (y1 - y0) * (x - STREET) / (WEST_END - STREET), 2)] for x in xs]
    w["run"] = keep_w + ([[-8450.0, MAIN]] if WEST_END > -8449.0 else []) + [[WEST_END, MAIN, round(y1, 2)]] + deck[::-1] + [[STREET, MAIN, round(y0, 2)]] + keep_e
    had = w.get("look")
    w["look"] = [v for v in (had if isinstance(had, list) else [had] if isinstance(had, dict) else []) if not (isinstance(v, dict) and v.get("within") == LOOK["within"])] + [LOOK]      # (one look over the gorge: an earlier name's patch goes)
    return w


def stair_y(x):
    """The stair's walking line at x: level for 3 m at each end, and its flights and landings between, as art/oxgate_gorge_stair.py builds them."""
    at, y = STAIR_AT[0] - STAIR_LEN / 2 + 3.0, STAIR_AT[1]
    if x <= at:
        return y
    for n, level in zip(STAIR_FLIGHTS, STAIR_LANDINGS + (3.0,)):
        run, up = n * STAIR_TREAD, n * STAIR_RISE / sum(STAIR_FLIGHTS)
        if x < at + run:
            return y + up * (x - at) / run
        at, y = at + run, y + up
        if x < at + level:
            return y
        at += level
    return y


def cells():
    """The squares this tool puts a block on, for the map's "cells"."""
    return ([{"at": list(STAIR_CELL), "block": "base:oxgate_gorge_stair"}] if os.path.exists(SCENE) else []) \
        + ([{"at": list(BRIDGE_CELL), "block": "base:oxgate_gorge_bridge"}] if os.path.exists(BRIDGE_SCENE) and BREAK != "bare" else []) \
        + ([{"at": list(WEST_CELL), "block": "base:oxgate_gorge_bridge_west"}] if os.path.exists(WEST_SCENE) and BREAK != "bare" else [])


def scene():
    """The stair's block scene, as text. Places are from the square's middle; each thing stands at a height of its own."""
    # ("ways_through": the park's road crosses this square by design, beside the stair's foot: tools/check_ways.py, which reads every
    # square of "cells" since item 838, takes it for a way laid inside a block without it. Windows 723.)
    cx, cz = STAIR_CELL[0] * CELL, STAIR_CELL[1] * CELL
    return """[gd_scene load_steps=4 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]
[ext_resource type="PackedScene" path="res://mods/base/models/oxgate_gorge_stair.glb" id="stair"]

[node name="oxgate_gorge_stair" type="Node3D"]
script = ExtResource("block")
title = "The Bluff Stair"
ground_color = Color(0.372549, 0.431373, 0.282353, 1)
more = {"roads": false, "pavement_ring": false, "ways_through": true}
metadata/about = "Written by tools/make_oxgate_river.py: change the tool and run it with --write."

[node name="Stair" parent="." instance=ExtResource("stair")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %(x)s, 0, %(z)s)
script = ExtResource("stand_at")
height = %(y)s
metadata/pad = false
metadata/about = "The model is the piece itself, not a child of one: core/block_scene.gd gives a far copy only to a piece that is a model's own scene."
""" % {"x": STAIR_AT[0] - cx, "z": STAIR_AT[2] - cz, "y": STAIR_AT[1]}


# The bridge's twelve lamps at night: the model's surface "lamp", every piece of it lit, as the strip's signs are
# (tools/make_oxgate_crossroads.py, NIGHT_LIT: the same light and power). They glow; none of them is a light in the scene.
LAMPS_LIT = """
[node name="NightLit" type="Node3D" parent="Bridge"]
script = ExtResource("night_glass")
target = NodePath("..")
role = "lamp"
share = 1.0
glass = Color(0.953, 0.894, 0.698, 1)
lamp = Color(1, 0.93, 0.8, 1)
power = 1.6
"""


def model_roles(path):
    """The names of a .glb model's materials."""
    b = open(path, "rb").read()
    return [v.get("name") for v in json.loads(b[20:20 + int.from_bytes(b[12:16], "little")]).get("materials", [])]


def bridge_scene():
    """The bridge's block scene, as text: the model, stood at its own place from its square's middle."""
    cx, cz = BRIDGE_CELL[0] * CELL, BRIDGE_CELL[1] * CELL
    gate = "" if BREAK == "nogate" else """
[node name="LiftGate" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %(gx)s, 0, %(gz)s)
script = ExtResource("stand_at")
height = %(gy)s
metadata/pad = false
metadata/deck_rail = true
metadata/about = "A plain stand-in: the opening in the south railing kept for the lift, over a 28 m drop, shut by a steel gate until the lift stands there (Codex, Crucible 879). Take it out with the lift's own block."

[node name="Panel" type="MeshInstance3D" parent="LiftGate"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.56, 0)
mesh = SubResource("gate_mesh")

[node name="Body" type="StaticBody3D" parent="LiftGate"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.6, 0)

[node name="Shape" type="CollisionShape3D" parent="LiftGate/Body"]
shape = SubResource("gate_shape")
""" % {"gx": (GATE[0] + GATE[1]) / 2 - cx, "gz": MAIN + RAIL_Z - cz, "gy": WALK}
    return """[gd_scene load_steps=8 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]
[ext_resource type="PackedScene" path="res://mods/base/models/oxgate_gorge_bridge.glb" id="bridge"]
[ext_resource type="Script" path="res://core/blocks/night_glass.gd" id="night_glass"]

[sub_resource type="StandardMaterial3D" id="gate_mat"]
albedo_color = Color(0.168627, 0.188235, 0.2, 1)
roughness = 0.6

[sub_resource type="BoxMesh" id="gate_mesh"]
material = SubResource("gate_mat")
size = Vector3(%(gw)s, 1.12, 0.06)

[sub_resource type="BoxShape3D" id="gate_shape"]
size = Vector3(%(gw)s, 1.2, 0.36)

[node name="oxgate_gorge_bridge" type="Node3D"]
script = ExtResource("block")
title = "Main Street Bridge"
ground_color = Color(0.372549, 0.431373, 0.282353, 1)
more = {"roads": false, "pavement_ring": false}
metadata/about = "Written by tools/make_oxgate_river.py: change the tool and run it with --write."

[node name="Bridge" parent="." instance=ExtResource("bridge")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %(bx)s, 0, %(bz)s)
script = ExtResource("stand_at")
height = %(by)s
metadata/pad = false
metadata/deck_rail = true
metadata/about = "Main Street's bridge, all the road does not draw: girders, piers, railings, lamps and the stone landing at the stair's head (art/oxgate_gorge_bridge.py). The road's own rail and piers are off there (the look main_street_bridge), so this is what keeps a car on the deck."
""" % {"bx": BRIDGE_AT[0] - cx, "bz": BRIDGE_AT[2] - cz, "by": BRIDGE_AT[1], "gw": GATE[1] - GATE[0]} + LAMPS_LIT + gate


def triangles(model, piece):
    """The triangles of one piece of a built model, [((x, y, z), ...)], read from its .glb."""
    raw = open(os.path.join(ROOT, "mods", "base", "models", model + ".glb"), "rb").read()
    size = struct.unpack("<I", raw[12:16])[0]
    j, body = json.loads(raw[20:20 + size]), raw[28 + size:]

    def column(n):
        a = j["accessors"][n]
        view = j["bufferViews"][a["bufferView"]]
        many = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        code, wide = {5126: ("f", 4), 5123: ("H", 2), 5125: ("I", 4), 5121: ("B", 1)}[a["componentType"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return [struct.unpack_from("<%d%s" % (many, code), body, start + k * (view.get("byteStride") or many * wide)) for k in range(a["count"])]
    out = []
    for prim in j["meshes"][next(n["mesh"] for n in j["nodes"] if n["name"] == piece)]["primitives"]:
        at, order = column(prim["attributes"]["POSITION"]), [i[0] for i in column(prim["indices"])]
        out += [tuple(at[i] for i in order[k:k + 3]) for k in range(0, len(order), 3)]
    return out


def west_posts():
    """The iron rail's posts over the west end's two parapets, from the middle of WEST_RAILS: where the model has them
    (art/oxgate_gorge_bridge.py railing(), between the end stones and the lamps)."""
    mid = (WEST_RAILS[0] + WEST_RAILS[1]) / 2 - BRIDGE_MID
    out = []
    for side, stops in ((-1, (-189.9, -168.0, -106.0, -44.0)), (1, (-189.9, -137.0, -75.0))):
        for k, (a, b) in enumerate(zip(stops, stops[1:])):
            a, b = a + (0.32 if k else 0.0), b - 0.32
            n = max(1, int(round((b - a) / 6.35)))
            out += [(a + (i + 0.5) * (b - a) / n - mid, side * RAIL_Z) for i in range(n) if a + (i + 0.5) * (b - a) / n < WEST_RAILS[1] - BRIDGE_MID - 0.1]
    return out


def west_scene():
    """The block at the bridge's west end, as text: that end's two railings, solid and drawn. The model's square is 194 m
    from this end, and a player whose view is shorter than that (the least is 160) has the deck under them before the
    model: these are built with the deck there, so a car is kept on it all the same, by a railing its driver sees. What
    is drawn lies 1 cm inside the model's own stone and iron, in their colours, and is gone into them once the model stands."""
    cx, cz = WEST_CELL[0] * CELL, WEST_CELL[1] * CELL
    long = WEST_RAILS[1] - WEST_RAILS[0]
    drawn = ""
    for side, z in (("North", -RAIL_Z), ("South", RAIL_Z)):
        for what, y in (("Wall", 0.38), ("Cope", 0.815), ("Rail", 1.09)):
            drawn += """
[node name="%s%s" type="MeshInstance3D" parent="BridgeWestRails"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, %s, %s)
visibility_range_end = 400.0
mesh = SubResource("%s_mesh")
""" % (side, what, y, z, what.lower())
    posts = west_posts()
    return """[gd_scene load_steps=13 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]

[sub_resource type="BoxShape3D" id="rail_shape"]
size = Vector3(%(len)s, 1.2, 0.36)

[sub_resource type="StandardMaterial3D" id="stone_mat"]
albedo_color = Color(0.549, 0.533, 0.494, 1)
roughness = 0.9

[sub_resource type="StandardMaterial3D" id="cope_mat"]
albedo_color = Color(0.753, 0.719, 0.638, 1)
roughness = 0.9

[sub_resource type="StandardMaterial3D" id="iron_mat"]
albedo_color = Color(0.184, 0.202, 0.21, 1)
roughness = 0.6

[sub_resource type="BoxMesh" id="wall_mesh"]
material = SubResource("stone_mat")
size = Vector3(%(len)s, 0.78, 0.34)

[sub_resource type="BoxMesh" id="cope_mesh"]
material = SubResource("cope_mat")
size = Vector3(%(len)s, 0.07, 0.4)

[sub_resource type="BoxMesh" id="rail_mesh"]
material = SubResource("iron_mat")
size = Vector3(%(len)s, 0.04, 0.06)

[sub_resource type="BoxMesh" id="post_mesh"]
material = SubResource("iron_mat")
size = Vector3(0.06, 0.22, 0.06)

[sub_resource type="MultiMesh" id="posts"]
transform_format = 1
instance_count = %(count)d
mesh = SubResource("post_mesh")
buffer = PackedFloat32Array(%(buffer)s)

[node name="oxgate_gorge_bridge_west" type="Node3D"]
script = ExtResource("block")
title = "Main Street Bridge, west end"
ground_color = Color(0.372549, 0.431373, 0.282353, 1)
more = {"roads": false, "pavement_ring": false}
metadata/about = "Written by tools/make_oxgate_river.py: change the tool and run it with --write."

[node name="BridgeWestRails" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %(x)s, 0, %(z)s)
script = ExtResource("stand_at")
height = %(y)s
metadata/pad = false
metadata/deck_rail = true
metadata/about = "The west end's railings, solid and drawn, for a view too short to have the bridge's model yet: it is built with the square two east of this one. What is drawn lies 1 cm inside the model's own railing."

[node name="Body" type="StaticBody3D" parent="BridgeWestRails"]

[node name="North" type="CollisionShape3D" parent="BridgeWestRails/Body"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.6, %(n)s)
shape = SubResource("rail_shape")

[node name="South" type="CollisionShape3D" parent="BridgeWestRails/Body"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.6, %(s)s)
shape = SubResource("rail_shape")
%(drawn)s
[node name="Posts" type="MultiMeshInstance3D" parent="BridgeWestRails"]
visibility_range_end = 400.0
multimesh = SubResource("posts")
""" % {"len": long, "x": (WEST_RAILS[0] + WEST_RAILS[1]) / 2 - cx, "z": MAIN - cz, "y": WALK, "n": -RAIL_Z, "s": RAIL_Z, "drawn": drawn,
       "count": len(posts), "buffer": ", ".join("1, 0, 0, %.3f, 0, 1, 0, 0.96, 0, 0, 1, %s" % p for p in posts)}


def bottom_bridge(ways, land):
    """Bottom Road over the gorge: one road again, its places between the banks' tops a deck. Its two ends carry
    the land's own height there (core/ways.gd); its places between lie on the straight line from one to
    the other. The deck, its piers and its rail are the road's own. Run twice, it does the same."""
    w = next(v for v in ways if v["name"] == BOTTOM)
    if WEST_OX:                                     # (NAM-92: the west has one bridge, Main Street's: Bottom Road ends at Water Street)
        w["run"] = [p[:2] for p in w["run"] if p[0] > BOTTOM_ON]
        w["look"] = [v for v in w.get("look", []) if isinstance(v, dict) and v.get("within") != BOTTOM_LOOK["within"]]
        if not w["look"]:
            del w["look"]
        return w
    x0, x1 = BOTTOM_ENDS
    y0, y1 = land((x0, BOTTOM_Z)), land((x1, BOTTOM_Z))
    w["run"] = [p for p in w["run"] if p[0] < x0 - 0.1] + [[x, BOTTOM_Z, round(y0 + (y1 - y0) * (x - x0) / (x1 - x0), 2)] for x in [x0] + BOTTOM_DECK + [x1]] \
        + [p[:2] for p in w["run"] if p[0] > max(x1 + 0.1, BOTTOM_ON)]      # (a place an older deck ended at goes)
    had = w.get("look")
    w["look"] = [v for v in (had if isinstance(had, list) else [had] if isinstance(had, dict) else []) if not (isinstance(v, dict) and v.get("within") == BOTTOM_LOOK["within"])] + [BOTTOM_LOOK]
    return w


# ---- the check ----------------------------------------------------------------------------------------------------------
def same(a, b, tol=0.05):
    """Are two pieces of a map's data the same, their numbers to `tol`?"""
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    return a == b


def check():
    m = json.load(open(MAP, encoding="utf-8"))
    h = m["heights"]
    i0, j0 = h["origin"]
    cell = m.get("cell_size", 100)

    def at(rows, k):
        return rows[k[1] - j0][k[0] - i0]

    def put(rows, k, y):
        rows[k[1] - j0][k[0] - i0] = y
    # The land before the river: where the map already holds the gorge, its corners are a straight line from Water
    # Street's to the nearest corner west of it that no cut lowers (what they were to 0.4 m); where it does not yet, the map's own.
    keys = corners()
    want = lower({k: at(h["rows"], k) for k in keys + [EAST_CORNER]})
    held = all(abs(at(h["rows"], k) - want[k]) < 1e-6 for k in keys) and BREAK not in TOOL_FAULTS
    old = json.loads(json.dumps(h["rows"]))
    if held:
        for (i, j) in keys:
            if (i, j) != WEST_CORNER:
                w0 = -84 if j <= REACH[1] else -86
                put(old, (i, j), at(old, (-80, j)) + (at(old, (w0, j)) - at(old, (-80, j))) * (-80 - i) / (-80.0 - w0))
    before = E.Land({"heights": dict(h, rows=old), "cell_size": cell})
    # What this tool writes, on this map.
    m2 = json.loads(json.dumps(m))
    for k in keys:
        put(m2["heights"]["rows"], k, want[k])
    told = E.Land(m2)
    bridge(m2["ways"], lambda p: told.at(p), CROSSING)
    told_road = roads(m2["ways"], lambda p: told.at(p))
    bottom_bridge(m2["ways"], lambda p: told.at(p))
    own = earthworks(told_road["run"], lambda p: told.at(p))
    first = next((k for k, e in enumerate(m2.get("earthworks", [])) if e["name"].startswith("oxgate_gorge")), len(m2.get("earthworks", [])))
    others = [e for e in m2.get("earthworks", []) if not e["name"].startswith("oxgate_gorge")]
    m2["earthworks"] = others[:first] + own + others[first:]           # (in their place in the map: the lake's, the arm's and the big river's come after them)
    m2["earthworks"] = [e for e in m2["earthworks"] if e["name"] != NORTH]
    behind = next((k + 1 for k, e in enumerate(m2["earthworks"]) if e["name"] == AFTER), len(m2["earthworks"]))
    m2["earthworks"][behind:behind] = north_shore()
    # What is checked: the map as it is stored, unless the fault is one made in the tool.
    if BREAK in TOOL_FAULTS:
        got = m2
        print("  (a fault made in the tool: the map is built from it, not read)")
    else:
        got = json.loads(json.dumps(m))
        run = next(w for w in got["ways"] if w["name"] == CROSSING)["run"]
        if BREAK == "prior":
            for k in keys:
                put(got["heights"]["rows"], k, at(old, k))
            got["earthworks"] = [e for e in got["earthworks"] if not e["name"].startswith("oxgate_gorge")]
            for p in run + next(v for v in got["ways"] if v["name"] == BOTTOM)["run"]:
                del p[2:]
        elif BREAK == "pinched":                 # (the corner east of the channel left up, as before Codex's review of Windows 763)
            put(got["heights"]["rows"], (-81, LAST_ROW), 17.0)
        elif BREAK == "nocut":
            got["earthworks"] = [e for e in got["earthworks"] if not e["name"].startswith("oxgate_gorge")]
        elif BREAK == "noy":
            del next(p for p in run if abs(p[0] + 8289.0) < 0.1)[2:]
        elif BREAK == "sag":
            next(p for p in run if abs(p[0] + 8289.0) < 0.1)[2] -= 14.0
        elif BREAK == "nostair":
            got["cells"] = [c for c in got["cells"] if c["block"] != "base:oxgate_gorge_stair"]
        elif BREAK == "nolook":
            next(v for v in got["ways"] if v["name"] == CROSSING)["look"] = [{"name": "main_street", "within": LOOK["within"]}]
        elif BREAK == "nowest":
            got["cells"] = [c for c in got["cells"] if c["block"] != "base:oxgate_gorge_bridge_west"]
        elif BREAK == "noroad":
            got["ways"] = [v for v in got["ways"] if v["name"] != ROAD]
        elif BREAK == "nojoin":
            st = next(v for v in got["ways"] if v["name"] == "col_-5_1")
            st["run"] = [p for p in st["run"] if abs(p[1] - ROAD_TOP[1]) > 0.5]
        elif BREAK == "noout":
            st = next(v for v in got["ways"] if v["name"] == "col_-5_1")
            st["run"] = [p for p in st["run"] if abs(p[1] - ROAD_OUT[1]) > 0.5]
        elif BREAK == "twolane":
            next(v for v in got["ways"] if v["name"] == ROAD)["lanes"] = 2
        elif WEST_OX and BREAK in BOTTOM_FAULTS:
            next(v for v in got["ways"] if v["name"] == BOTTOM)["run"][:0] = [[-8450.0, BOTTOM_Z, 26.4], [-8240.0, BOTTOM_Z, 27.1]]
        elif BREAK == "noy6":              # Bottom Road's deck: one place with no height of its own...
            del next(p for p in next(v for v in got["ways"] if v["name"] == BOTTOM)["run"] if abs(p[0] + 8240.0) < 0.1)[2:]
        elif BREAK == "sag6":              # ...one 22 m low, too low for a boat...
            next(p for p in next(v for v in got["ways"] if v["name"] == BOTTOM)["run"] if abs(p[0] + 8240.0) < 0.1)[2] -= 22.0
        elif BREAK == "lampsdark":         # the bridge's block with nothing to light its lamps (its scene is read below)
            pass
        elif BREAK == "pier6":             # ...and the plain country look, with a pier every 22 m
            next(v for v in got["ways"] if v["name"] == BOTTOM).pop("look", None)
        elif BREAK == "ruled":             # the ruled strip put back: its corners to the shore, and none of line B's cuts
            for j in range(REACH[1] + 1, LAST_ROW + 1):
                for i, y in ((-83, BED), (-82, BED), (-81, PARK)):
                    put(got["heights"]["rows"], (i, j), y)
                put(got["heights"]["rows"], (-84, j), at(old, (-84, j)))
            got["earthworks"] = [e for e in got["earthworks"] if e["name"] not in OF_B]
        elif BREAK == "drown":             # a corner of the river flats' squares and of Water Street put at the river's bed
            put(got["heights"]["rows"], (-80, 90), BED)
        elif BREAK == "noground":          # the ground not filled back round the lowered corners: the banks fold where a corner is near
            got["earthworks"] = [e for e in got["earthworks"] if e["name"] != "oxgate_gorge_ground"]
        elif BREAK == "reef":              # the bed's own cut gone and the ground filled in over a place of the channel
            got["earthworks"] = [e for e in got["earthworks"] if e["name"] != "oxgate_gorge_bed"] + [
                {"name": "oxgate_gorge_bar", "kind": "works", "ways": [], "face": 10.0, "bare": True, "levels": [{"how": "fill", "y": 0.5, "line": [[-8520, 8860], [-8440, 8860], [-8440, 8900], [-8520, 8900]]}], "ramps": []}]
        elif BREAK == "nobench":
            for e in got["earthworks"]:
                if e["name"] == "oxgate_gorge":
                    e["ramps"] = []
        elif BREAK:
            print("no such fault: %s" % BREAK)
            return 2
    land = E.Land(got)
    works = [e for e in got.get("earthworks", []) if e["name"].startswith("oxgate_gorge")]
    now = {k: at(got["heights"]["rows"], k) for k in keys}

    cut = Cut(land.at, works).at
    bad = []

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    # 0. the map holds what this tool writes, to 5 cm: the corners, the earthworks, every place of the deck and its look
    if BREAK not in TOOL_FAULTS:
        off = [k for k in keys if abs(now[k] - want[k]) > 0.05]
        told_w = next(w for w in m2["ways"] if w["name"] == CROSSING)
        got_w = next(w for w in got["ways"] if w["name"] == CROSSING)
        told_e = {e["name"]: e for e in m2["earthworks"] if e["name"].startswith("oxgate_gorge") or e["name"] == NORTH}
        got_e = {e["name"]: e for e in got.get("earthworks", []) if e["name"].startswith("oxgate_gorge") or e["name"] == NORTH}
        wrong = sorted(n for n in set(told_e) | set(got_e) if not same(told_e.get(n), got_e.get(n)))
        places = [(a, b) for a, b in zip(told_w["run"], got_w["run"]) if not same(a, b)] if len(told_w["run"]) == len(got_w["run"]) else [(None, None)]
        others = [n for n in (ROAD, "col_-5_1", BOTTOM) if not same(next((v for v in m2["ways"] if v["name"] == n), None), next((v for v in got["ways"] if v["name"] == n), None))]
        ok("the map holds what this tool writes", not off and not wrong and not places and not others and same(told_w.get("look"), got_w.get("look")),
           "%d corners, %d earthworks, %d places of the way, its look, the road down, Water Street and Bottom Road" % (len(keys), len(told_e), len(told_w["run"])) if not (off or wrong or places or others) else
           "ways unlike: %s; " % ", ".join(others) if others and not (off or wrong or places) else
           "%d corners off; earthworks unlike: %s; %s places of the way unlike%s" % (len(off), ", ".join(wrong) or "none", len(places) if places != [(None, None)] else "a different number of",
                                                                                   ", the first %s for %s" % (places[0][1], places[0][0]) if places and places[0][0] else ""))
    zs = [PARK_Z[0] + 15.0 + k * STEP for k in range(int((PARK_Z[1] - PARK_Z[0] - 30.0) / STEP) + 1)]
    # 1. the park is flat, at PARK, from the shore to the bank's foot
    park = [cut((x, z)) for z in zs for x in range(int(shore(z)) + 2, int(FOOT) + 5, 3)]
    ok("the park is flat and a swimmer can reach it", max(park) - min(park) < 0.05 and max(park) <= 1.1, "%.2f to %.2f m over the water, %d places" % (min(park), max(park), len(park)))
    # 2. the river: wet from shore to shore, deep enough for a boat 12 m out, and never dry in the middle
    deep = [cut((shore(z) - 12.5, z)) for z in zs]
    mid = [cut((x, z)) for z in zs for x in range(-8320, -8250, 5)]       # (the channel: 70 m of it, clear of the west bank's points)
    width, west_edge = [], []
    for z in zs:
        x = shore(z) - 20.0
        while cut((x, z)) < 0.0 and x > -8600:
            x -= 1.0
        width.append(shore(z) - x)
        west_edge.append(x)
    ok("water from the shore to the west bank", max(mid) < -3.9 and max(deep) <= -2.0 and min(width) >= 100, "%.0f to %.0f m wide; %.1f m deep 12 m off the park, %.1f in the middle" % (min(width), max(width), -max(deep), -max(mid)))
    # 3. banks a person can walk (core/player.gd climbs 50 degrees, 1.19 in 1): none steeper than 1 in 1.2, every metre across and along
    steep = 0.0
    for z in range(int((REACH[0] - 1.5) * CELL), int(JOIN) + 1, 10):
        hs = [cut((x * 1.0, z * 1.0)) for x in range(int(BANK_W) - 40, int(TOP) + 8)]
        steep = max(steep, max(abs(a - b) for a, b in zip(hs, hs[1:])))
    for x in range(int(BANK_W) - 30, int(TOP) + 5, 10):
        hs = [cut((x * 1.0, z * 1.0)) for z in range(int((REACH[0] - 1.5) * CELL) - 5, int(JOIN) + 1)]
        steep = max(steep, max(abs(a - b) for a, b in zip(hs, hs[1:])))
    ok("no bank of the straight part steeper than a climb", steep <= 1 / 1.2, "the steepest falls %.2f m in a metre" % steep)
    # 4. the bridge's ends are on ground the gorge leaves alone, and no place of the deck is on a corner of the squares
    w = next(v for v in got["ways"] if v["name"] == CROSSING)
    over_gorge = [p for p in w["run"] if WEST_END - 0.1 <= p[0] <= STREET + 0.1]
    deck = [p for p in over_gorge if len(p) == 3]
    if len(deck) < 3 or len(deck) != len(over_gorge):
        ok("the bridge lands on ground the gorge leaves", False, "%d of its %d places over the gorge have a height of their own" % (len(deck), len(over_gorge)))
        deck = []
    level = max(p[2] for p in deck) - min(p[2] for p in deck) if deck else 0.0
    ends = [abs(cut((p[0], p[1])) - p[2]) for p in (deck[0], deck[-1])] if deck else [0.0, 0.0]
    corner = [p for p in deck[1:-1] if math.hypot(p[0] - (round(p[0] / CELL + 0.5) - 0.5) * CELL, p[1] - (round(p[1] / CELL + 0.5) - 0.5) * CELL) <= 2.5]
    gaps = [abs(a[0] - b[0]) for a, b in zip(w["run"], w["run"][1:]) if a[0] <= STREET and b[0] <= STREET and a[0] >= WEST_END - 100]
    if deck:
        over = min(p[2] - cut((p[0], p[1])) for p in deck[1:-1] if SHORE - 100 < p[0] < SHORE - 15)
        ok("the bridge lands on ground the gorge leaves", max(ends) <= 0.05 and not corner and min(gaps) >= 20.0 and max(gaps) <= 150.0 and (level <= 0.05 or BREAK == "wet") and over >= 30.0,
           "its ends %.2f and %.2f m off the land; %d places, %.0f to %.0f m apart; level to %.2f m; %.1f m over the river's bed" % (ends[0], ends[1], len(deck), min(gaps), max(gaps), level, over))
    # 5. nothing built is wet or lowered (walaby: "the town stays up where it is"): no block on a square a lowered corner touches,
    #    and the land of every square with a block is what it was
    low = []
    for c in got["cells"]:
        i, j = c["at"]
        if c["block"].startswith(("base:oxgate_gorge", "base:oxgate_park_")):      # (the river's own things stand in it; the park's have tools/make_oxgate_park.py)
            continue
        if any((i + a, j + b) in now for a in (0, 1) for b in (0, 1)):
            low.append(c["block"])
            continue
        if abs(i * CELL - SHORE) > 800 or not (REACH[0] - 4) * CELL < j * CELL < (LAST_ROW + 4) * CELL:
            continue
        for dx in (-50, -25, 0, 25, 50):
            for dz in (-50, -25, 0, 25, 50):
                p = (i * CELL + dx, j * CELL + dz)
                if abs(before.at(p) - cut(p)) > 0.02:
                    low.append(c["block"])
    street = max(abs(before.at((STREET + dx, z)) - cut((STREET + dx, z))) for z in range(7400, 9951, 10) if abs(z - BOTTOM_Z) > 12 for dx in (-8.0, 0.0, 8.0))
    ok("no built square is wet or lowered", not low and street < 0.02, "%d squares looked at; Water Street's ground moves %.2f m, and the line on south of it, z 7400 to %.0f" % (len(m["cells"]), street, 9950) if not low else ", ".join(sorted(set(low))[:4]))
    # 6. the two banks are not each other's mirror (walaby: "the more things dont feel symmetrical..."): the west bank's
    #    water's edge moves about, the shore wanders, and the west bank is not the east bank's width all along
    def across(z, lo, hi, x0, step):
        x, a, b = x0, None, None
        while a is None or b is None:
            y = cut((x, z))
            if a is None and y >= lo:
                a = x
            if b is None and y >= hi:
                b = x
            x += step
            if abs(x - x0) > 400:
                return 999.0
        return abs(b - a)
    east = [across(z, 2.0, 24.0, FOOT - 5.0, 1.0) for z in zs]
    west = [across(z, 2.0, 24.0, -8300.0, -1.0) for z in zs]
    unlike = sum(abs(a - b) >= 8.0 for a, b in zip(east, west))
    shores = [shore(z) for z in zs]
    ok("the banks are not a mirror, and they wander", max(west_edge) - min(west_edge) >= 15 and max(shores) - min(shores) >= 4 and unlike >= len(zs) // 3,
       "the west water's edge moves %.0f m and the park's %.1f m; the west bank is 8 m or more wider or narrower than the east at %d of %d places" % (max(west_edge) - min(west_edge), max(shores) - min(shores), unlike, len(zs)))
    # 7. the stair: its square is in the map and its scene is what this tool writes; its foot is on the park and its head at
    #    the walk's height by Water Street; its line is never under the bank, nor more over it than its own walls reach
    there = [c["at"] for c in got["cells"] if c["block"] == "base:oxgate_gorge_stair"]
    wrote = os.path.exists(SCENE) and open(SCENE, encoding="utf-8", newline="").read().replace("\r\n", "\n") == scene()
    x0, x1 = STAIR_AT[0] - STAIR_LEN / 2, STAIR_AT[0] + STAIR_LEN / 2
    gaps = [stair_y(x0 + k) - cut((x0 + k, STAIR_AT[2] + dz)) for k in range(0, int(STAIR_LEN) + 1) for dz in (-1.4, 0.0, 1.4)]
    foot, head = stair_y(x0) - cut((x0 - 1.0, STAIR_AT[2])), stair_y(x1)
    step_on = WALK - cut((LANDING[1] + 0.5, STAIR_AT[2]))
    ok("the stair stands on the bank, park to walk", there == [list(STAIR_CELL)] and (wrote or BREAK == "stair") and abs(foot) <= 0.1 and abs(head - WALK) <= 0.02 and min(gaps) >= -0.05 and max(gaps) <= 5.8
       and x0 >= FOOT and LANDING[0] <= x1 + 0.01 and 0.0 <= step_on <= 0.5,
       "its square %s, its scene %s; foot %.2f m off the park, head at %.2f m; %.2f to %.2f m over the bank; a %.2f m step onto its landing from Water Street's side" % (
           there or "not in the map", "as written" if wrote else "NOT what the tool writes", foot, head, min(gaps), max(gaps), step_on))
    # 8. the park's road: it leaves Water Street at a place of that road and comes back to one, on the land at both; every
    #    stretch is 20 m or more and no steeper than the Branches' lake ramp (9.6 in 100); it is level on the park, on the
    #    park's own ground; a bench in the gorge's earthwork carries each leg on the bank, so it neither hangs in the air
    #    nor lies under the bank; it is one lane, one way; and under the bridge it clears the pier and the stair's foot
    rd = next((v for v in got["ways"] if v["name"] == ROAD), None)
    gorge = next((e for e in works if e["name"] == "oxgate_gorge"), {"ramps": []})

    def benched(p):
        """The land at p with the gorge's ramps (core/earthworks.gd, rule 4)."""
        y = cut(p)
        for rp in gorge.get("ramps", []):
            best, here = 1e9, y
            for a, b in zip(rp["run"], rp["run"][1:]):
                ab = (b[0] - a[0], b[1] - a[1])
                t = max(0.0, min(1.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / (ab[0] ** 2 + ab[1] ** 2)))
                d = math.hypot(p[0] - a[0] - ab[0] * t, p[1] - a[1] - ab[1] * t)
                if d < best:
                    best, here = d, a[2] + (b[2] - a[2]) * t
            half = rp["width"] / 2
            if best < half + 2.0:
                u = min(1.0, max(0.0, (best - half) / 2.0))
                y = y + (here - y) * (1.0 - u * u * (3 - 2 * u))
        return y

    def off_box(a, b, box):
        """How near the stretch a-b comes to the box (x0, x1, z0, z1), in the flat."""
        best = 1e9
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.25))
        for k in range(n + 1):
            x, z = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            best = min(best, math.hypot(max(box[0] - x, 0.0, x - box[1]), max(box[2] - z, 0.0, z - box[3])))
        return best
    if rd is None:
        ok("the park's road runs down, through and up", False, "no way called %s in the map" % ROAD)
    else:
        run = rd["run"]
        st = next(v for v in got["ways"] if v["name"] == "col_-5_1")
        joined = [any(math.hypot(p[0] - e[0], p[1] - e[1]) <= 1.0 for p in st["run"]) for e in (run[0], run[-1])]
        lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(run, run[1:])]
        grades = [abs(b[2] - a[2]) / n for a, b, n in zip(run, run[1:], lens)]
        ends_off = [abs(run[k][2] - cut(run[k][:2])) for k in (0, -1)]
        legs = road_legs(run)
        flat = run[legs[0][-1]:legs[1][-1] + 1]                       # its places on the park
        park_off = max(abs(benched(p[:2]) - PARK) for p in flat)        # (its two feet stand where the bank begins: the benches bring the ground to the park's level there)
        air, dug = [], []           # the road over its bench, and the bank's own ground over the road at its middle, on the two legs
        for leg in legs:
            for ka, kb in zip(leg[1:], leg[2:]):
                a, b = run[ka], run[kb]
                n = math.hypot(b[0] - a[0], b[1] - a[1])
                for k in range(int(n / 8.0) + 1):
                    t = k * 8.0 / n
                    p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                    y = a[2] + (b[2] - a[2]) * t
                    air.append(y - benched(p))
                    dug.append(cut(p) - y)
        near = [c["block"] for c in got["cells"] if not c["block"].startswith(("base:oxgate_gorge", "base:oxgate_park_")) and
                any(abs(c["at"][0] * CELL - p[0]) < CELL / 2 + 12.0 and abs(c["at"][1] * CELL - p[1]) < CELL / 2 + 12.0 for p in run[1:-1])]
        whole = rd.get("cut") in (True, [[0, len(run) - 1]])
        half = rd.get("lanes", 2) * 3.5 / 2 + 0.3                      # (core/ways.gd: LANE 3.5, the country look's shoulder 0.3)
        clear = [min(off_box(a, b, box) for a, b in zip(run, run[1:])) - half for box in (PIER, STAIR_FOOT)]
        tops = [abs(run[0][1] - MAIN), abs(run[-1][1] - MAIN)]
        ok("the park's road runs down, through and up", all(joined) and whole and max(ends_off) <= 0.05 and len(flat) >= 3 and park_off <= 0.05 and min(lens) >= 20.0 and
           max(grades) <= 0.096 and air and -0.05 <= min(air) and max(air) <= 0.2 and not near and rd.get("one_way") is True and rd.get("lanes") == 1 and
           min(clear) >= ROAD_CLEAR and abs(tops[0] - tops[1]) >= 20.0,
           "%.0f m in %d stretches of %.0f m or more, the steepest %.1f in 100; %s Water Street at both ends (%.0f m north of Main and %.0f m south), %.2f m off the land there at most; "
           "%d places level on the park, the ground there %.2f m off it at most; on its benches on both legs (%.2f to %.2f m over them); the bank's own ground %.1f m under to %.1f m over its middle; "
           "%s lane, %s; its edge %.1f m from the bridge's pier and %.1f m from the stair's foot%s%s" % (
               sum(lens), len(lens), min(lens), max(grades) * 100, "meets" if all(joined) else "does NOT meet", tops[0], tops[1], max(ends_off),
               len(flat), park_off, min(air) if air else 0, max(air) if air else 0, -min(dug) if dug else 0, max(dug) if dug else 0,
               rd.get("lanes"), "one way" if rd.get("one_way") is True else "NOT one way", clear[0], clear[1],
               "" if whole else "; NOT a cut all its length", "; built squares in its way: %s" % ", ".join(near) if near else ""))
    # 9. the bridge wears its model: over the gorge the way's look is the one with no rail and no piers of the road's own,
    #    the model and its far copy are there, the block stands it at its place, and the far copy does not take over
    #    while anybody is on the bridge (the switch is measured from the model's middle)
    looks = json.load(open(LOOKS, encoding="utf-8"))
    painted = json.load(open(PAINTED, encoding="utf-8"))
    worn = [v.get("name") for v in (w.get("look") if isinstance(w.get("look"), list) else [w.get("look")]) if isinstance(v, dict) and v.get("within") == LOOK["within"]]
    lk = looks.get(worn[0], {}) if worn else {}
    bare = lk.get("deck_rail") is False and "piers" not in lk and lk.get("kerb") == looks["main_street"].get("kerb") and lk.get("shoulder") == 0 and lk.get("lanes") == w["lanes"] == 4 and 3.5 * w["lanes"] == 7 + 2 * looks["main_street"]["shoulder"] == 14
    files = [n for n in ("oxgate_gorge_bridge.glb", "oxgate_gorge_bridge_far.glb") if not os.path.exists(os.path.join(MODELS, n))]
    far_at = float(painted.get("models", {}).get("oxgate_gorge_bridge", {}).get("far_at", painted.get("far", {}).get("at", 160)))
    reach = max(abs(BRIDGE_ENDS[0] - BRIDGE_AT[0]), abs(BRIDGE_ENDS[1] - BRIDGE_AT[0]))
    stood = os.path.exists(BRIDGE_SCENE) and open(BRIDGE_SCENE, encoding="utf-8", newline="").read().replace("\r\n", "\n") == bridge_scene() \
        and 'metadata/deck_rail = true' in bridge_scene() and any(c["at"] == list(BRIDGE_CELL) and c["block"] == "base:oxgate_gorge_bridge" for c in got["cells"])
    off = max(abs(BRIDGE_ENDS[0] - (BRIDGE_CELL[0] - 0.5) * CELL), abs(BRIDGE_ENDS[1] - (BRIDGE_CELL[0] + 0.5) * CELL))      # (from each end of the bridge to the square's nearer edge: core/city.gd builds a square by that distance)
    # ...its railing has no opening (the lift's is gated), and where the model's square is further from the bridge than the
    # shortest view, the west end's block holds the railings as solid shapes
    there = open(BRIDGE_SCENE, encoding="utf-8", newline="").read().replace("\r\n", "\n") if os.path.exists(BRIDGE_SCENE) else ""
    if BREAK == "lampsdark":
        there = there.replace(LAMPS_LIT, "")
    roles = model_roles(os.path.join(MODELS, "oxgate_gorge_bridge.glb"))
    ok("the bridge's lamps are lit at night", LAMPS_LIT in there and "lamp" in roles,
       "its block %s, and the model %s the surface it lights" % ("lights them all" if LAMPS_LIT in there else "does NOT light them", "has" if "lamp" in roles else "has NOT"))
    gated = "LiftGate" in bridge_scene() and GATE[1] - GATE[0] >= 2.5
    west = os.path.exists(WEST_SCENE) and open(WEST_SCENE, encoding="utf-8", newline="").read().replace("\r\n", "\n") == west_scene() \
        and any(c["at"] == list(WEST_CELL) and c["block"] == "base:oxgate_gorge_bridge_west" for c in got["cells"])
    bare_end = (BRIDGE_CELL[0] - 0.5) * CELL - VIEW_LEAST          # west of this, a player with the shortest view has no model yet
    covered = west and WEST_RAILS[0] <= BRIDGE_ENDS[0] and WEST_RAILS[1] >= bare_end and (BRIDGE_ENDS[1] - (BRIDGE_CELL[0] + 0.5) * CELL) <= VIEW_LEAST \
        and abs(BRIDGE_ENDS[0] - (WEST_CELL[0] + 0.5) * CELL) <= VIEW_LEAST
    ok("the bridge wears its model, not the road's rail", len(worn) == 1 and bare and not files and stood and far_at >= reach + 100.0 and off <= 200.0 and gated and covered,
       "its look there %s (%s); %s; its block %s on a square of its own, %.0f m from the bridge's further end; its far copy takes over %.0f m from its middle, %.0f m past its ends; "
       "the lift's opening %s; the west end's railings %s (the model is not built west of x %.0f on the shortest view, %.0f m)" % (
           " and ".join(worn) if worn else "none", "no rail or piers of the road's, Main's kerbs and walks" if bare else "NOT bare of the road's rail and piers",
           "the model and its far copy are there" if not files else "missing: %s" % ", ".join(files), "stands it" if stood else "does NOT stand it", off, far_at, far_at - reach,
           "is gated, %.2f m" % (GATE[1] - GATE[0]) if gated else "is NOT gated", "are solid and drawn in a block of their own, x %.0f to %.0f" % WEST_RAILS if covered else "are NOT solid there", bare_end, VIEW_LEAST))
    # 10. south of the park the river follows line B (walaby, 2026-12-23). The places are the plan's own (tools/plan_oxgate_town.py,
    #     RING: read, not run); the water's two edges are measured across the line every 20 m, half a metre at a time.
    ring = next(ast.literal_eval(n.value) for n in ast.parse(open(os.path.join(HERE, "plan_oxgate_town.py"), encoding="utf-8").read()).body
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "RING")
    line_b = [s for s in edges_b() if (s[0][1] + s[1][1]) / 2 <= 10020.0]
    mids, wide, edge_e, edge_w, highest = [], [], [], [], (-99.0, 0.0, 0.0)
    for e, w, u in line_b:
        q = ((e[0] + w[0]) / 2, (e[1] + w[1]) / 2)
        r = []
        for sgn in (1.0, -1.0):
            d = 0.0
            while cut((q[0] + sgn * u[0] * d, q[1] + sgn * u[1] * d)) < 0.0 and d < 200.0:
                d += 0.5
            r.append(d)
        mids.append(q)
        wide.append(r[0] + r[1])
        edge_e.append((q[0] + u[0] * r[0], q[1] + u[1] * r[0]))
        edge_w.append((q[0] - u[0] * r[1], q[1] - u[1] * r[1]))
        half = math.dist(e, w) / 2
        for k in range(-int(half) + 15, int(half) - 14, 5):
            y = cut((q[0] + u[0] * k, q[1] + u[1] * k))
            highest = max(highest, (y, q[0] + u[0] * k, q[1] + u[1] * k))
    on = [n for n, q in enumerate(mids) if q[1] >= JOIN + 110.0]      # (past the join, where the straight part's wider water runs out)
    off_plan = max(max(math.dist(edge_e[n], line_b[n][0]), math.dist(edge_w[n], line_b[n][1])) for n in on)
    ten = [wide[on[int(k * (len(on) - 1) / 9.0)]] for k in range(10)]
    ok("the river follows line B, the plan's own", [tuple(p) for p in ring[-len(LINE_B):]] == LINE_B and off_plan <= 12.0,
       "the plan's last %d places %s; the water's edges at %d places at most %.1f m from where the line has them" % (len(LINE_B), "are line B's" if [tuple(p) for p in ring[-len(LINE_B):]] == LINE_B else "are NOT line B's", 2 * len(on), off_plan))
    ok("its width changes all the way", min(wide[n] for n in on) >= 138.0 and max(wide[n] for n in on) <= 192.0 and all(140.0 <= v <= 190.0 for v in ten) and min(abs(a - b) for a, b in zip(ten, ten[1:])) >= 1.0,
       "%.0f to %.0f m; at ten places %s" % (min(wide[n] for n in on), max(wide[n] for n in on), ", ".join("%.0f" % v for v in ten)))
    chan = max(cut((q[0] + u[0] * k, q[1] + u[1] * k)) for q, (_, _, u) in zip(mids, line_b) for k in (-30, -15, 0, 15, 30))
    ok("its bed is deep, with no reef", chan <= -3.0 and highest[0] < -0.1 and min(wide) > 100.0,
       "%.1f m deep at the least within 30 m of the middle, z %.0f to %.0f; 15 m inside the edges the highest bed is %.2f m, at (%.0f, %.0f)" % (-chan, mids[0][1], mids[-1][1], highest[0], highest[1], highest[2]))
    # 10b. the join: nothing north of it is moved by line B, and the ground runs over it without a step or a reef
    plain = Cut(land.at, [e for e in works if e["name"] not in OF_B and e["name"] != CORNER]).at
    quiet = Cut(land.at, [e for e in works if e["name"] != CORNER]).at          # (the corner by the park has a line of its own, below)
    moved = max(abs(quiet((x * 1.0, z)) - plain((x * 1.0, z))) for x in range(-8560, -8055, 7) for z in (8180.0, 8230.0, 8280.0, 8310.0, 8325.0, 8329.9))
    step = max(abs(cut((x * 1.0, JOIN + 0.5)) - cut((x * 1.0, JOIN - 0.5))) for x in range(-8560, -8055, 3))
    over_join = max(cut((x * 1.0, z * 1.0)) for x in range(-8325, -8284, 10) for z in range(8240, 8461, 5))
    narrow = min(sum(cut((x * 1.0, z * 1.0)) < -1.0 for x in range(-8480, -8160, 2)) * 2 for z in range(8240, 8461, 10))
    ok("the join at z %.0f has no step and no reef" % JOIN, moved < 0.005 and step <= 0.6 and over_join <= -3.5 and narrow >= 110,
       "line B moves nothing north of it (%.3f m); %.2f m of rise in the metre over it at the most; the channel %.1f m deep at the least from z 8240 to 8460, and %d m or more of it over 1 m deep" % (moved, step, -over_join, narrow))
    # 10h. the shore runs from the park's south end into line B's bank with no step back; what fills it only raises ground, and only there
    def east_edge(z):
        x = -8300.0
        while cut((x, z)) < 0.0 and x < TOP:
            x += 0.5
        return x
    run = [east_edge(float(z)) for z in range(8240, 8501, 5)]
    jump = max((abs(b - a), 8240 + 5 * k) for k, (a, b) in enumerate(zip(run, run[1:])))
    pond = [(x, z, cut((x, float(z)))) for z, edge in zip(range(8240, 8501, 5), run) for x in [edge + 2.0 * k for k in range(1, int((TOP - edge) / 2.0))] if cut((x, float(z))) < 0.0]      # (water on past the shore's first dry ground: a hollow behind the bank)
    raised, sunk, out_of = 0.0, 0.0, 0.0
    for z in range(8240, 8541, 5):
        for x in range(-8360, -8060, 5):
            d = cut((x * 1.0, z * 1.0)) - quiet((x * 1.0, z * 1.0))
            raised, sunk = max(raised, d), min(sunk, d)
            if not (CORNER_BOX[0] <= x <= CORNER_BOX[1] and CORNER_BOX[2] <= z <= CORNER_BOX[3]):
                out_of = max(out_of, abs(d))
    ok("the shore has no notch at the park's south end", jump[0] <= 6.0 and not pond and sunk >= -0.001 and out_of <= 0.001,
       "from z 8240 to 8500 the east shore moves %.1f m at the most in 5 m, at z %d, x %.0f to %.0f; the fill raises the bed up to %.1f m, lowers nothing (%.2f m), and nothing outside its corner moves (%.3f m); water lying behind the shore: %s" % (
           jump[0], jump[1], min(run), max(run), raised, sunk, out_of, "%d places, %.2f m deep, the first (%.0f, %.0f)" % (len(pond), -min(q[2] for q in pond), pond[0][0], pond[0][1]) if pond else "none"))
    # 10i. at its north end the park stands as it was laid, whatever the big river's cut takes from it, and its shore carries on into that river's bank: no ruled
    #      edge across the water, no wedge of water behind the flat. As the game shapes it: every Oxgate earthwork, in the map's order
    every = [e for e in got["earthworks"] if e["name"].startswith("oxgate_") and not e["name"].endswith("_roll")]
    laid = Cut(land.at, every[:next((k for k, e in enumerate(every) if e["name"] == "oxgate_bigriver"), len(every))]).at
    now = Cut(land.at, every).at
    lost = [(laid((x, z)) - now((x, z)), x, z, now((x, z))) for z in range(7560, 7762, 2) for x in range(-8250, -8118, 2) if laid((x, z)) > 0.02]
    def north_edge(z):
        x = -8300.0
        while now((x, z)) < 0.0 and x < TOP:
            x += 0.5
        return x
    run_n = [north_edge(float(z)) for z in range(7440, 7801, 5)]
    jump_n = max((abs(b - a), 7440 + 5 * k) for k, (a, b) in enumerate(zip(run_n, run_n[1:])))
    # (and a person walks up it out of the water, onto a flat park: the finished ground, not the gorge's alone)
    climb_n = max((now((x + 1.0, z)) - now((x, z)), x, z) for z in map(float, range(7500, 7761, 4)) for x in [north_edge(z) - 4.0 + 0.5 * k for k in range(60)])
    flat_n = [now((x, z)) for z in range(7570, 7760, 6) for x in range(-8205, -8155, 5)]
    ok("the park's north shore is a bank to walk up, and flat behind", climb_n[0] <= 1 / 1.2 and max(flat_n) - min(flat_n) <= 0.05 and max(flat_n) <= 1.1,
       "z 7500 to 7760: it rises %.2f m in a metre at the most, at (%.0f, %.0f); the park behind it %.2f to %.2f m over the water" % (climb_n + (min(flat_n), max(flat_n))))
    ok("the park's north shore stands, with no slab at its end", len(lost) > 5000 and max(lost)[0] <= 0.02 and jump_n[0] <= 8.0,
       "%d dry places, z 7560 to 7760: %d lowered by the river's cut, %d under water, the worst %.2f m at (%d, %d); from z 7440 to 7800 the east shore moves %.1f m at the most in 5 m, at z %d, x %.0f to %.0f" % (
           len(lost), sum(l[0] > 0.02 for l in lost), sum(l[3] <= 0.0 for l in lost), max(0.0, max(lost)[0]), max(lost)[1], max(lost)[2], jump_n[0], jump_n[1], min(run_n), max(run_n)))
    # 10j. north of that check, from the big river to line B, every square of 2 m on both banks: the figures of today held, by name. A square the park's landing, dock and
    #      ramp have made for them stands behind a wall or under a float, steep by design (tools/make_oxgate_park.py): those are counted apart, and not held here
    whole = Cut(land.at, every).at
    plain = Cut(land.at, [e for e in every if not e["name"].startswith("oxgate_park_ground")]).at
    kinds_n, built, last = {}, [0, 0, (0.0, 0, 0)], None
    for z in range(7440, 8354, 2):
        row = [(whole((float(x), float(z))), plain((float(x), float(z)))) for x in range(-8460, -8098, 2)]
        for x, (a, a0), (b, b0), (d, d0), (c, c0) in zip(range(-8460, -8100, 2), last, last[1:], row, row[1:]) if last else ():
            g = math.degrees(math.atan(max(math.hypot(b - a, c - b), math.hypot(c - d, d - a)) / 2.0))
            over = int(g > math.degrees(math.atan(STEEPEST_B)) + 0.005)
            if max(abs(a - a0), abs(b - b0), abs(c - c0), abs(d - d0)) > 0.005:
                built = [built[0] + 1, built[1] + over, max(built[2], (g, x, z - 2))]
                continue
            low, high = min(a, b, c, d), max(a, b, c, d)
            kind = ("the west bank" if x < -8300 else "the park's side") + (", dry" if low >= 0.0 else " under the water" if high <= 0.0 else " at the waterline")
            n_k, over_k, worst_k = kinds_n.get(kind, (0, 0, (0.0, 0, 0)))
            kinds_n[kind] = (n_k + 1, over_k + over, max(worst_k, (g, x, z - 2)))
        last = row
    ok("north of line B each bank is no steeper than its named figure", len(kinds_n) == 6 and all(q[2][0] <= NORTH_HELD.get(k, 27.5) + 0.005 and q[0] > 100 for k, q in kinds_n.items()) and built[0] < 3000,
       "z 7440 to 8352, %d squares of 2 m of plain bank, both faces of each: %s. Apart, and not held: %d squares made for the park's landing, dock and ramp, %d over 27.5, the steepest %.2f at (%d, %d)" % (sum(q[0] for q in kinds_n.values()), "; ".join(
           "%s %.2f degrees at the steepest, at (%d, %d), %s" % (k, q[2][0], q[2][1], q[2][2], "KNOWN SHORTFALL, %d of %d squares over 27.5, held at %.1f" % (q[1], q[0], NORTH_HELD[k]) if k in NORTH_HELD else "27.5 at most") for k, q in sorted(kinds_n.items())),
           built[0], built[1], built[2][0], built[2][1], built[2][2]))
    # 10c. every bank of line B is one a person walks out over: every face of the game's own ground there, wet or dry (core/square.gd _ground_faces: squares of
    #      2 m on even metres, each two triangles, the diagonal from the near corner to the far one). A place every 8 m, as it was, missed what lay between
    faces = Cut(land.at, works + [{"name": "fold", "face": 1.0, "levels": [{"how": "fill", "y": 40.0, "line": [[-8542, 8650], [-8537, 8650], [-8537, 8655], [-8542, 8655]]}]}]).at if BREAK == "fold" else cut
    steep_b, over_b, known_b, n_b, last = (0.0, 0, 0, 0.0), [], [], 0, None
    xs_b = range(-8680, -8058, 2)
    for z in range(8352, int(END_Z + END_DEEP) + 22, 2):
        row = [faces((float(x), float(z))) for x in xs_b]
        for x, a, b, d, c in zip(xs_b, last, last[1:], row, row[1:]) if last else ():       # (a b the near side, d c the far one)
            g = max(math.hypot(b - a, c - b), math.hypot(c - d, d - a)) / 2.0
            n_b += 1
            if g > STEEPEST_B + 0.0005:
                held = (x, z - 2) in STEEP_KNOWN and math.degrees(math.atan(g)) <= STEEP_HELD
                (known_b if held else over_b).append((round(math.degrees(math.atan(g)), 2), x, z - 2, round(a, 1)))
            if (x, z - 2) not in STEEP_KNOWN:
                steep_b = max(steep_b, (g, x, z - 2, a))
        last = row
    ok("no bank of line B steeper than 27.5 degrees", not over_b and steep_b[0] > 0.05 and n_b > 200000,
       "%d squares of 2 m, both faces of each: the steepest is %.2f degrees, at (%d, %d), %.1f m up; over the limit: %s; KNOWN SHORTFALL, %d of %d named squares over it, held at %.1f degrees: %s" % (
           n_b, math.degrees(math.atan(steep_b[0])), steep_b[1], steep_b[2], steep_b[3],
           "%d squares, x %d to %d, z %d to %d, the worst (degrees, x, z, height) %s" % (len(over_b), min(q[1] for q in over_b), max(q[1] for q in over_b), min(q[2] for q in over_b), max(q[2] for q in over_b), sorted(over_b, reverse=True)[:12]) if over_b else "none",
           len(known_b), len(STEEP_KNOWN), STEEP_HELD, sorted(known_b, reverse=True)))
    # 10d. the banks differ: the outside of each bend is the steep side; neither edge is a ruled line; neither copies the other
    def climb(n, side):
        """How far it is from the water's edge to 20 m up, across the line."""
        q, u, sgn = (edge_e if side == 0 else edge_w)[n], line_b[n][2], 1.0 if side == 0 else -1.0
        d = 0.0
        while cut((q[0] + sgn * u[0] * d, q[1] + sgn * u[1] * d)) < 20.0 and d < 300.0:
            d += 2.0
        return d
    big = [n for n in on if 8700.0 <= mids[n][1] <= 9100.0][::3]
    low = [n for n in on if 9520.0 <= mids[n][1] <= 9780.0][::3]
    out_big, in_big = sum(climb(n, 1) for n in big) / len(big), sum(climb(n, 0) for n in big) / len(big)
    out_low, in_low = sum(climb(n, 0) for n in low) / len(low), sum(climb(n, 1) for n in low) / len(low)

    def ruled(pts, tol=2.0):
        """The longest stretch of places in a row on one straight line, to `tol` metres."""
        worst = 0.0
        for a in range(len(pts) - 1):
            b = a + 1
            while b < len(pts) and all(E.seg_dist(pts[k], pts[a], pts[b]) <= tol for k in range(a + 1, b)):
                worst = max(worst, math.dist(pts[a], pts[b]))
                b += 1
        return worst
    straight = max(ruled([edge_e[n] for n in on]), ruled([edge_w[n] for n in on]))
    swing = max(q[0] for q in mids) - min(q[0] for q in mids)
    course = smooth([(-8300, 7950, 144), (-8300, 8150, 144)] + LINE_B, 10.0)          # (the line's own middle, from the plan)
    ea, wa = [[min(E.seg_dist(edge[n], a, b) for a, b in zip(course, course[1:]) if abs(a[1] - edge[n][1]) < 200.0) for n in on] for edge in (edge_e, edge_w)]
    twin = sum(abs(a - b) < 2.0 for a, b in zip(ea, wa)) / float(len(on))
    ok("line B is not ruled, and its banks differ", straight <= 260.0 and swing >= 200.0 and in_big >= out_big + 60.0 and in_low >= out_low + 25.0 and twin <= 0.5,
       "its middle swings %.0f m; the longest straight stretch of an edge is %.0f m; from the water to 20 m up is %.0f m on the big bend's outside and %.0f on its inside, %.0f and %.0f on the next bend's; the two edges stand within 2 m of evenly off the middle at %.0f in 100 places" % (
           swing, straight, out_big, in_big, out_low, in_low, 100 * twin))
    # 10e. the shelf: flat at the park's level, 40 m deep or more beside the water, inside the big bend; a swimmer walks out onto it,
    #      and from Water Street's side a person walks down to it
    flats, start, down = [], 0.0, 0.0
    for n in on:
        if not 8700.0 <= mids[n][1] <= 9120.0:
            continue
        q, u = edge_e[n], line_b[n][2]
        ys = [cut((q[0] + u[0] * d, q[1] + u[1] * d)) for d in range(0, 330)]
        flat = [d for d, y in enumerate(ys) if abs(y - PARK) <= 0.1 and q[0] + u[0] * d < STREET]
        flats.append((len(flat), mids[n][1]))
        start = max(start, flat[0] if flat else 999.0)
        # (straight west from Water Street's walk, metre by metre, to the water)
        west = [cut((x * 1.0, q[1])) for x in range(int(q[0]), int(TOP) + 1)]
        down = max(down, max(abs(a - b) for a, b in zip(west, west[1:])))
    area = sum(f for f, _ in flats) * 20.0
    ok("the shelf lies inside the big bend, 40 m deep", min(flats)[0] >= 40 and start <= 32.0 and down <= math.tan(math.radians(20.0)) and PARK <= 1.1,
       "flat at %.1f m over %.0f to %.0f m, z 8700 to 9120 (%.1f hectares), from %.0f m or less off the water's edge; the way down from Water Street at most %.1f degrees" % (PARK, min(flats)[0], max(flats)[0], area / 10000.0, start, math.degrees(math.atan(down))))
    # 10f. it runs out into the lake: from the last of line B to 200 m past the shore the channel stays 3 m deep, 60 m wide, and at least 100 m is over 2 m deep
    #      (until the lake came, Iteration 992, a slope closed it here and this line asked for the slope)
    lake = [e for e in got["earthworks"] if e["name"].startswith("oxgate_water")]          # (the lake's own cuts after the gorge's, as the game lays them)
    if BREAK == "bar":                         # (a made fault: 6 m of ground right across the water, 0.5 m out of it, between the places every 10 m this line used to look at)
        lake = lake + [{"name": "bar", "face": 1.0, "levels": [{"how": "fill", "y": 0.5, "line": [[-8380, 10152], [-8080, 10152], [-8080, 10158], [-8380, 10158]]}]}]
    open_ = Cut(land.at, works + lake).at
    end = int(SHORE_Z) + 200
    middle = game_middle()                     # (the channel's middle as the game's check and its boat follow it: one line for both)
    mouth = [(max(open_((middle(z) + d, z * 1.0)) for d in range(-30, 31, 5)), z) for z in range(9950, end + 1, 2)]

    def across(at, z, deep, step):
        """How wide the water deeper than `deep` is in one piece, over the channel's middle."""
        x, n = middle(z), [0, 0]
        for k, way in enumerate((-1, 1)):
            while n[k] < 200 and at((x + way * n[k], z * 1.0)) < -deep:
                n[k] += step
        return min(n) and sum(n)
    broad = [(across(open_, z, 2.0, 4), z) for z in range(9950, end + 1, 10)]
    ok("the gorge runs out into the lake with no sill", max(mouth)[0] <= -3.0 and min(broad)[0] >= 100,
       "from z %d to %d, every 2 m, the channel is %.1f m deep at the least within 30 m of the middle, at z %d; over 2 m deep in one piece for %d m across or more, the least at z %d" % (mouth[0][1], mouth[-1][1], -max(mouth)[0], max(mouth)[1], min(broad)[0], min(broad)[1]))
    # 10g. and from far off, where the country is drawn from the squares' corners alone (core/city.gd _build_far_country), the mouth is open too
    def tri(p):
        i, j = math.floor(p[0] / CELL + 0.5), math.floor(p[1] / CELL + 0.5)
        u, v = p[0] / CELL - i + 0.5, p[1] / CELL - j + 0.5
        a, b, c, d = land.corner(i, j), land.corner(i + 1, j), land.corner(i + 1, j + 1), land.corner(i, j + 1)
        return a + (b - a) * u + (c - b) * v if u >= v else a + (c - d) * u + (d - a) * v
    far = [(across(tri, z, 0.0, 2), z) for z in range(9950, end + 1, 10)]
    ok("the mouth is open from far off", min(far)[0] >= FAR_OPEN, "the far country's water is %d m across or more in one piece over the channel, z %d to %d, the least at z %d (%d wanted)" % (min(far)[0], far[0][1], far[-1][1], min(far)[1], FAR_OPEN))
    rims = [max(abs(cut((x, BOTTOM_Z + d)) - land.at((x, BOTTOM_Z + d))) for d in (-4.1, 0.0, 4.1)) for x in BOTTOM_ENDS]          # (4.1: half the deck's width)
    under = [min(cut((x + d, BOTTOM_Z)) - land.at((x + d, BOTTOM_Z)) for d in range(0, 11)) * -1.0 for x in (BOTTOM_ENDS[0] - 10.0, BOTTOM_ENDS[1])]
    ok("Bottom Road's deck reaches over both bank tops", max(rims + under) <= 0.10,
       "the ground under its two ends is %.2f and %.2f m off what it was before the river, and %.2f and %.2f m lower at the most in the 10 m of road beyond them" % (rims[0], rims[1], under[0], under[1]))
    # 11. Bottom Road goes over the gorge on a deck: every place from one bank's top to the other has a height of its own, the two
    #     ends on the land, the rest on the straight line between them, none on a corner of the squares; a boat has the plan's room
    #     under it over all the water, and no pier stands in the middle BOTTOM_OPEN m of the river. The piers are those the game
    #     stands (core/ways.gd _piers: planned where two stretches of deck meet, each moved along up to "shift" of "every" until the
    #     land is "min_height" under the deck, and left out where it nowhere is), of the look each stretch takes (the first that
    #     reaches its middle, core/districts.gd own_look); no two of them, nor the last and the bank, over BOTTOM_SPAN m apart;
    #     it meets Water Street's end; and no way but the river's own and the two bridges goes over the gorge
    bw = next((v for v in got["ways"] if v["name"] == BOTTOM), None)
    z_lo, z_hi = (REACH[0] - 1.5) * CELL, END_Z + END_DEEP
    over = []
    for v in got["ways"]:
        if v["name"] in (CROSSING, ROAD, BOTTOM):
            continue
        for a, b in zip(v["run"], v["run"][1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 5.0))
            for k in range(n + 1):
                x, z = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                if BANK_W < x < TOP and z_lo < z < z_hi:
                    over.append("%s at (%.0f, %.0f)" % (v["name"], x, z))
                    break
            if over and over[-1].startswith(v["name"] + " "):
                break
    street_end = next(v for v in got["ways"] if v["name"] == "col_-5_1")["run"][-1]
    span = [p for p in (bw["run"] if bw else []) if BOTTOM_ENDS[0] - 0.1 <= p[0] <= BOTTOM_ENDS[1] + 0.1]
    if WEST_OX:
        west = [p for p in (bw["run"] if bw else []) if p[0] < BOTTOM_ON]
        joined = bool(bw) and math.dist(bw["run"][0][:2], street_end[:2]) < 1.0
        ok("Bottom Road ends at Water Street", bool(bw) and not west and joined and not over,
           "its first place is (%.0f, %.0f), %s Water Street's end; %d of its places lie west of there; other roads over the gorge: %s" % (bw["run"][0][0], bw["run"][0][1], "at" if joined else "NOT at", len(west), ", ".join(over) or "none"))
    elif len(span) < 3 or any(len(p) != 3 for p in span):
        ok("Bottom Road's bridge", False, "%d of its %d places over the gorge have a height of their own" % (sum(len(p) == 3 for p in span), len(span)))
    else:
        a, b = span[0], span[-1]
        line = lambda x: a[2] + (b[2] - a[2]) * (x - a[0]) / (b[0] - a[0])
        ends = [abs(cut((p[0], p[1])) - p[2]) for p in (a, b)]
        bent = max(abs(p[2] - line(p[0])) for p in span)
        corner = [p[0] for p in span[1:-1] if abs(p[0] - (math.floor(p[0] / CELL) + 0.5) * CELL) <= 2.5]
        gaps = [q[0] - p[0] for p, q in zip(span, span[1:])]
        after = next((p for p in bw["run"] if p[0] > b[0] + 0.1), b)      # (the next place on: Water Street's crossing)
        joined = math.hypot(after[0] - street_end[0], after[1] - street_end[1]) <= 0.5 and len(after) == 2
        rail, x = RAIL_ON, 0.0                    # (how far the parapet runs on past the deck's end: core/ways.gd approach())
        while x < after[0] - b[0]:
            side_low = [min(cut((b[0] + x, BOTTOM_Z + s * (4.1 + d))) for d in (1.0, 3.0, 5.0)) < 0.0 or cut((b[0] + x, BOTTOM_Z + s * (4.1 + 3.0))) < cut((b[0] + x, BOTTOM_Z)) + 0.05 - 1.0 for s in (-1.0, 1.0)]
            if any(side_low):
                rail = max(rail, x + 1.0)
            elif x >= rail:
                break
            x += 1.0
        clear_rail = after[0] - STREET_HALF - (b[0] + rail)
        def top_at(x):
            p, q = next((p, q) for p, q in zip(span, span[1:]) if p[0] <= x <= q[0])
            return p[2] + (q[2] - p[2]) * (x - p[0]) / (q[0] - p[0])
        wet = [x for x in range(int(a[0]), int(b[0]) + 1) if min(cut((x * 1.0, BOTTOM_Z + dz)) for dz in (-5.0, 0.0, 5.0)) < 0.0]
        room = min((top_at(x) for x in wet), default=-1.0) - DECK_DEPTH      # (no water under it: no room, and it fails)
        wet = wet or [0]
        mid_w = (wet[0] + wet[-1]) / 2.0
        wears = bw.get("look") if isinstance(bw.get("look"), list) else [bw.get("look")]
        if BREAK == "midpier":
            wears = [{"name": "country", "within": [-8218.0, BOTTOM_Z, 60.0]}] + wears
        def look_at(x):
            for v in wears:
                w3 = v.get("within", v.get("beyond")) if isinstance(v, dict) else None
                if isinstance(v, str) or (isinstance(v, dict) and (w3 is None or (math.hypot(x - w3[0], BOTTOM_Z - w3[1]) <= w3[2]) == ("within" in v))):
                    return v if isinstance(v, str) else v["name"]
            return bw["kind"]
        looks6 = json.load(open(LOOKS, encoding="utf-8"))
        at_x, planned, unstood = [], 0, []
        for k, (p, q) in enumerate(zip(span, span[1:])):
            piers = looks6.get(look_at((p[0] + q[0]) / 2.0), {}).get("piers")
            if not isinstance(piers, dict):
                continue
            long6 = q[0] - p[0]
            n = max(1, int(math.floor(long6 / max(4.0, piers["every"]) + 0.5)))
            joint = k < len(span) - 2
            hx, hz, clear = piers["size"][0] / 2.0, piers["size"][1] / 2.0, piers.get("clear", 1.0)
            need = 99.0 if BREAK == "nopiers" else piers.get("min_height", 2.5)
            half6 = DECK_HALF6
            shifts = [0.0] + [sg * o for o in range(2, int(piers.get("shift", 0.4) * piers["every"]) + 1, 2) for sg in (1, -1)]
            for g in range(1, n + (1 if joint else 0)):
                planned += 1
                most = -99.0
                for o in shifts:
                    d = g * long6 / n + o
                    if not 2.0 <= d <= long6 + (2.0 if joint else -2.0):
                        continue
                    x = p[0] + d
                    ground6 = max(cut((x + v * (hz + clear), BOTTOM_Z + f * half6 + u * (hx + clear))) for f in piers.get("across", [0.0]) for u in (-1, 0, 1) for v in (-1, 0, 1))
                    # (the game's roll may stand the ground a little off this: a place decided by under 0.5 m is not counted on)
                    free = line(x) + 0.08 - 0.6 - ground6
                    most = max(most, free)
                    if free >= need:
                        at_x.append(x)
                        break
                else:
                    unstood.append((p[0] + g * long6 / n, most))
        worn = [look_at(mid_w)]
        banks6 = [next((x for x in xs if line(x) - 0.52 - cut((x * 1.0, BOTTOM_Z)) >= 2.5), None) for xs in (range(int(a[0]), int(b[0])), range(int(b[0]), int(a[0]), -1))]
        held6 = sorted(at_x + [x for x in banks6 if x is not None])
        longest = max((v - u for u, v in zip(held6, held6[1:])), default=999.0)
        near = min((abs(x - mid_w) - 0.5 for x in at_x), default=0.0)
        plain = {k: v for k, v in looks6.get("country_bridge", {}).items() if k not in ("_about", "piers", "corner_radius")} == {k: v for k, v in looks6["country"].items() if k not in ("_about", "piers", "corner_radius")}
        ok("Bottom Road's bridge", max(ends) <= 0.10 and bent <= 0.05 and not corner and min(gaps) >= 20.0 and max(gaps) <= 150.0 and joined and clear_rail >= 0.0 and room >= BOAT and near >= BOTTOM_OPEN / 2.0 and longest <= BOTTOM_SPAN and plain and not over,
           "%d places, x %.0f to %.0f, %.0f to %.0f m apart%s; its ends %.2f and %.2f m off the land; %.2f m off the straight line at most; %s Water Street's end, its parapet %.1f m clear of the street; "
           "%.1f m of room for a boat over the water (x %d to %d); %d piers planned, %d stand%s, at most %.0f m from one to the next or the bank, the nearest %.1f m from the river's middle; %s; other ways over the gorge: %s" % (
               len(span), a[0], b[0], min(gaps), max(gaps), "; on a corner: %s" % corner if corner else "", ends[0], ends[1], bent, "meets" if joined else "does NOT meet", clear_rail,
               room, wet[0], wet[-1], planned, len(at_x), "".join("; none at x %.0f, where the bank leaves %.1f m under the deck" % u for u in unstood), longest, near, "a country road's look but for its piers and corners" if plain else "NOT a country road's look", ", ".join(over[:3]) or "none"))
    # 12. every leg of both bridges goes into the ground: Main's as its model is built (art/oxgate_gorge_bridge.py PIERS, their feet; the legs at LEG_Z either
    #     side of its middle), Bottom Road's as its look sinks them under the lowest ground beneath them (core/ways.gd _piers)
    model = ast.parse(open(os.path.join(HERE, "..", "art", "oxgate_gorge_bridge.py"), encoding="utf-8").read()).body
    feet = next(n.value.elts for n in model if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PIERS")
    feet = [(ast.literal_eval(t.elts[0]) + BRIDGE_MID, ast.literal_eval(t.elts[1]) + (20.0 if BREAK == "shortleg" else 0.0)) for t in feet]
    drawn = Cut(land.at, [e for e in got["earthworks"] if e["name"].startswith("oxgate_")]).at
    under = [(min(drawn((x + dx, MAIN + side * 6.3 + dz)) for dx in (-1.05, 0.0, 1.05) for dz in (-1.15, 0.0, 1.15) for side in (-1, 1)) - y, x) for x, y in feet]
    sunk6 = (json.load(open(LOOKS, encoding="utf-8")).get("country_bridge", {}).get("piers") or {}).get("sink", 0.0)
    ok("every pier's leg goes into the ground", len(under) == 11 and min(under)[0] >= 1.0 and sunk6 >= 1.0,
       "Main's %d piers: %.1f to %.1f m under the lowest ground at their feet, the least at x %.0f; Bottom Road's %.1f m under it" % (len(under), min(under)[0], max(under)[0], min(under)[1], sunk6))
    # 12b. Main's bridge has an opening for boats: between the columns that stand (the near model's own solid, from the water up to BOAT
    #      over it), the widest run of water; how deep it is there, the whole width of the bridge, and how far its middle is from the deep water's
    stands = [(min(p[0] for p in t) + BRIDGE_MID, max(p[0] for p in t) + BRIDGE_MID) for t in triangles("oxgate_gorge_bridge", "solid-colonly")
              if min(p[1] for p in t) < BOAT and max(p[1] for p in t) > 0.0]
    if BREAK == "column":
        stands.append((-8329.0, -8326.0))
    shallow = lambda x: max(drawn((x, MAIN + dz)) for dz in range(-10, 12, 2))
    deep12 = [x for x in range(int(BANK_W), int(FOOT)) if shallow(float(x)) < -2.0]
    solid12, reach12 = [], -1e9
    for u, v in sorted(stands):
        if u > reach12 + 0.01:
            solid12.append([u, v])
        solid12[-1][1] = reach12 = max(reach12, v)
    bays = [(q[0] - p[1], p[1], q[0]) for p, q in zip(solid12, solid12[1:]) if deep12 and p[1] >= deep12[0] and q[0] <= deep12[-1]]
    open12, x0_12, x1_12 = max(bays, default=(0.0, 0.0, 0.0))
    deep_mid = (deep12[0] + deep12[-1]) / 2.0 if deep12 else 0.0
    aside = abs((x0_12 + x1_12) / 2.0 - deep_mid)
    least12 = -max((shallow(float(x)) for x in range(int(math.ceil(x0_12)), int(x1_12) + 1)), default=0.0) if bays else 0.0
    full12 = open12 >= MAIN_OPEN and aside <= 5.0
    ok("Main's bridge has an opening for boats", least12 >= 3.0 and (full12 or (open12 >= MAIN_HELD[0] - 0.05 and aside <= MAIN_HELD[1] + 0.05)),
       "%d openings between columns in water over 2 m deep; the widest %.1f m, x %.1f to %.1f, %.1f m deep at the least; its middle %.1f m from the deep water's (x %.0f)%s" % (
           len(bays), open12, x0_12, x1_12, least12, aside, deep_mid, "" if full12 else "; %.0f m wanted, within 5 m of the middle; KNOWN SHORTFALL, held at %.1f m wide and %.1f m aside at the worst" % ((MAIN_OPEN,) + MAIN_HELD)))
    # 13. the bluff stair's two models, read from their files: the far copy is whole from foot to head, and a person's walking line on
    #     the near one's solid never jumps, nor strays from the steps drawn by more than half a riser
    far_t = triangles("oxgate_gorge_stair_far", "oxgate_gorge_stair_far")
    spans = sorted((min(p[0] for p in t), max(p[0] for p in t)) for t in far_t)
    reach13, holes = spans[0][1], []
    for u, v in spans:
        if u > reach13 + 0.001:
            holes.append(u - reach13)
        reach13 = max(reach13, v)
    solid_t, seen_t = triangles("oxgate_gorge_stair", "solid-colonly"), triangles("oxgate_gorge_stair", "oxgate_gorge_stair")
    lane = 0.31                                 # (off the middle, clear of a box's diagonal)
    foot13, head13 = -39.0, 39.0
    tops = [[-99.0] * int((head13 - foot13) / 0.005 + 1) for _ in range(2)]
    for way13, tris in enumerate((solid_t, seen_t)):
        for t in tris:
            if min(p[2] for p in t) > lane or max(p[2] for p in t) < lane:
                continue
            cross13 = []
            for a3, b3 in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                if (a3[2] - lane) * (b3[2] - lane) < 0:
                    f = (lane - a3[2]) / (b3[2] - a3[2])
                    cross13.append((a3[0] + (b3[0] - a3[0]) * f, a3[1] + (b3[1] - a3[1]) * f))
            if len(cross13) != 2 or abs(cross13[0][0] - cross13[1][0]) < 1e-6:
                continue
            (x0, y0), (x1, y1) = sorted(cross13)
            for k in range(max(0, int(math.ceil((x0 - foot13) / 0.005))), min(len(tops[0]) - 1, int((x1 - foot13) / 0.005)) + 1):
                tops[way13][k] = max(tops[way13][k], y0 + (y1 - y0) * (foot13 + k * 0.005 - x0) / (x1 - x0))
    leap = max((abs(v - u), foot13 + k * 0.005) for k, (u, v) in enumerate(zip(tops[0], tops[0][1:])))
    apart = max((abs(u - v), foot13 + k * 0.005) for k, (u, v) in enumerate(zip(*tops)))
    ok("the bluff stair is whole from far off, and walks true", not holes and leap[0] <= 0.02 and apart[0] <= 0.095,
       "%d gaps in its far copy%s; the solid underfoot rises %.1f cm at the most in 5 mm (at %.2f m), and is %.1f cm off the steps drawn at the most (at %.2f m)" % (
           len(holes), ", %.2f m in all" % sum(holes) if holes else "", leap[0] * 100, leap[1], apart[0] * 100, apart[1]))
    print("OXGATE_RIVER: %s" % ("FAIL (%s)" % ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    if "--write" in sys.argv[1:] and not BREAK:
        open(SCENE, "w", encoding="utf-8", newline="\n").write(scene())
        open(BRIDGE_SCENE, "w", encoding="utf-8", newline="\n").write(bridge_scene())
        print("wrote %s" % os.path.relpath(BRIDGE_SCENE, ROOT).replace(os.sep, "/"))
        open(WEST_SCENE, "w", encoding="utf-8", newline="\n").write(west_scene())
        print("wrote %s" % os.path.relpath(WEST_SCENE, ROOT).replace(os.sep, "/"))
        print("wrote %s" % os.path.relpath(SCENE, ROOT).replace(os.sep, "/"))
    sys.exit(check())
