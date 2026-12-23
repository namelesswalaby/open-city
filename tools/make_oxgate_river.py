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
    python tools/make_oxgate_river.py --write         writes the stair's block scene (mods/base/blocks/oxgate_gorge_stair.tscn)

tools/make_region.py reads it: lower() sets the gorge's corners in the map's "heights", earthworks() goes into
the map's "earthworks", and bridge() turns the places of `row_5_1` over the gorge into a deck with a height of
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

REACH says which corners are lowered so far, north to south; a piece at a time. Its two ends close as slopes,
100 m long, until the next piece opens them.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
IN_THE_MAP = True       # The gorge, Main's bridge and the bluff stair, put in the map by tools/make_region.py. False on main until the river is whole
                        # (2026-12-22: it stopped at both ends, a pond a kilometre long). True on the branch oxgate/water (Windows 723), where the
                        # water is being joined to the river; it lands on main only when it is.
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""

MAIN = 7950.0                                   # Main Street's middle line (row_5_1)
WAY = "row_5_1"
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
REACH = (76, 100 if BREAK == "short" else 101)                               # the corners lowered so far, by their row: z 7550 to 10050, from the gorge's north end to the shore (Windows 724; it was (76, 84), the park's length)
BOTTOM, BOTTOM_WEST = "row_6_1", "row_6_1_west" # Bottom Road crosses the gorge on the line z 9550 (a corner row of the squares): it is cut there, with no bridge until a later job. Its east part keeps the name
BOTTOM_Z = 9550.0
BOTTOM_END = -8440.0 if BREAK == "overrun" else -8450.0    # the west part's last place: the corner on the west bank's top (a country road ends on a corner, tools/check_ways.py); the land is flat 7 m either side of it (core/square.gd), the rim 7 m on
CLOSED = {                                      # the two ends at the gorge's rims, each closed by a block of its own: a row of the game's Type III barricades (MUTCD 6K.02, the kit's
    #   model) facing the traffic, and behind them a run of the game's crash barrier across the road's width. Both are solid: a car is stopped at the barricades.
    #   (square, the barricades' middle line x, the rail's x, which way the traffic comes from: -1 from the west, +1 from the east)
    "west": {"cell": (-84, 96), "bars": -8447.8, "rail": -8444.8, "from": -1.0},
    "east": {"cell": (-81, 96), "bars": -8056.6, "rail": -8058.4, "from": 1.0},
}
CLOSED_W = 16.0                                 # the rail's run across the road (the corner's flat strip is 14 m wide)
BARS = [-2.6, 0.0, 2.6]
SHORE_Z = 10050.0                               # where the plan's open water begins at the gorge's mouth (plan_oxgate_town.py, SHORE: z 10055 at x -7950, 10060 at -8700)
RING_SOUTH = [(-8300, 8500), (-8330, 9000), (-8290, 9550), (-8265, 9860)]     # the plan's river line south of the park (plan_oxgate_town.py, RING); (-8240, 10120) is in the open water, piece 5                         # the barricades across the road (2.44 m wide each, kit_type3_barricade): 7.6 m of 7 m of road
BED_COLS, FOOT_COL = (-83, -82), -81            # the corners at x -8350 and -8250 are the bed; those at -8150 the park
PARK_Z = (7560.0, 8320.0)                       # the park, north to south (the signed drawing's)
STEP = 20.0                                     # a line's places are this far apart
DECK = [-8097.0, -8129.0, -8161.0, -8193.0, -8225.0, -8257.0, -8289.0, -8321.0, -8353.0, -8385.0, -8417.0]   # the bridge's places between its ends, 32 m apart (the slice's piers)
OWN_WAYS = [WAY, "col_-5_1", "farm_town_link"]  # the roads that meet at the bridge's east end: the cut is built for them
# The west bank's spurs: (middle z, half its length along the bank, how far east its nose comes, its top). Uneven on purpose:
# a shoulder in the north, the bridge's own abutment, and a long low point in the south that pushes the water's edge out.
SPURS = [] if BREAK == "mirror" else [(7650.0, 95.0, -8380.0, 22.0), (7965.0, 105.0, -8390.0, 28.0), (8228.0, 140.0, -8332.0, 7.0)]
EAST_CORNER, WEST_CORNER = (-80, 80), (-84, 80)  # the bridge's two ends, as corners of the squares: the west one is raised to the east one's height, and the deck is level
LOOK = {"name": "main_street" if BREAK == "bare" else "main_street_bridge", "within": [-8250.0, MAIN, 212.0]}    # the bridge wears Main's look: kerbs and a walk each side (mods/base/ways/ways_look.json)
TOOL_FAULTS = ("park", "wet", "steep", "mirror", "deck", "dry", "stair", "roadsteep", "bare", "nogate", "pier", "overrun", "short")
MAP_FAULTS = ("prior", "nocut", "noy", "sag", "nostair", "noroad", "nojoin", "nobench", "nolook", "nowest", "noout", "twolane", "whole", "open")
WALK = 29.43                                    # the bridge's walks, as the game stands a person on them (the road's 29.20 + 0.08 + the 0.15 kerb)
STAIR_CELL = (-81, 80)                          # the square the stair's block is on: the bank south of the bridge's east end
STAIR_AT = (-8104.0, -2.0 if BREAK == "stair" else PARK, 7966.5)    # the stair's middle, and its foot's height (art/oxgate_gorge_stair.py)
STAIR_LEN, STAIR_RISE = 84.0, 28.43             # its length, and its rise from the park to the walk; 3 m level at each end
LANDING = (-8063.0, -8061.0, 7961.0, 7968.46)   # the stone landing at the stair's head, part of the bridge's model: x west to east, z north to south
BRIDGE_AT = (-8253.5, 0.0, MAIN)                # where the bridge's model stands: the water's level under the bridge's middle (art/oxgate_gorge_bridge.py)
BRIDGE_ENDS = (-8444.0, -8063.0)                # its railings, land to land
LOOKS = os.path.join(ROOT, "mods", "base", "ways", "ways_look.json")
PAINTED = os.path.join(ROOT, "mods", "base", "painted.json")
MODELS = os.path.join(ROOT, "mods", "base", "models")
SCENE = os.path.join(ROOT, "mods", "base", "blocks", "oxgate_gorge_stair.tscn")
BRIDGE_SCENE = os.path.join(ROOT, "mods", "base", "blocks", "oxgate_gorge_bridge.tscn")
GATE = (-8178.25, -8175.75)                     # the opening in the model's south railing kept for the lift (art/oxgate_gorge_bridge.py: LIFT_X 76.5, 1.25 each side): shut by a plain gate until the lift stands there
RAIL_Z = 10.82                                  # the railings' middle line, from the bridge's own (the model: 10.64 to 11.0)
WEST_SCENE = os.path.join(ROOT, "mods", "base", "blocks", "oxgate_gorge_bridge_west.tscn")
CLOSED_SCENE = os.path.join(ROOT, "mods", "base", "blocks", "oxgate_gorge_closed_%s.tscn")     # Bottom Road's two ends at the gorge (CLOSED)
WEST_CELL = (-84, 80)                           # the square at the bridge's west end: it holds that end's railings as solid shapes alone, for a player whose view is too short to have the model's square built yet
WEST_RAILS = (-8444.0, -8350.0)                 # what they cover, west to east
VIEW_LEAST = 160.0                              # the shortest view the game allows (mods/base/rules/view_distance.json)
BRIDGE_CELL = (-82, 80)                         # the square the bridge's model is built with: x -8250 to -8150, so the bridge's far end is 194 m from it and its near end 87 (a square is built by its distance from the player: in the stair's it would go at the west end, 294 m off, on a short view distance)
ROAD = "oxgate_park_road"                       # the park's road: down from Water Street north of Main, along the bank's foot under the bridge, up again south of it (the slice: "you can drive down one and up the other")
ROAD_TOP = (STREET, 7602.0)                     # where it leaves Water Street: a place of its own on that road
ROAD_BENDS = [(-8064.9, 7616.9), (-8074.8, 7634.8)]   # it leaves at 45 degrees and comes round to the bank's line in two bends of 16 (no bend of a way is over 20, tools/check_ways.py)...
ROAD_FOOT = (-8139.0, MAIN - 35.0)              # ...and runs straight down the bank's face to its foot, the bank's own ground within 2 m of it all the way...
ROAD_PARK = [(-8148.5 - (6.0 if BREAK == "pier" else 0.0), MAIN - 12.0), (-8151.5 - (6.0 if BREAK == "pier" else 0.0), MAIN + 16.0), (-8149.0, MAIN + 42.0)]   # ...then level along the bank's foot: under the bridge between its pier at x -8157 and the stair's foot at -8146, the park all on its west side
ROAD_UP_FOOT = (-8139.0, MAIN + 70.0)           # where it leaves the park again, 35 m further from Main than it came down
ROAD_UP_BENDS = [(-8074.8, 8296.0), (-8064.9, 8314.0)]   # up the bank's face in one straight, then round to Water Street in two bends of 16 and 18...
ROAD_OUT = (STREET, 8328.0)                     # ...which it meets 378 m south of Main (the north end: 348 m north)
ROAD_UP_N = 9                                   # its stretches up the bank, each some 31 m
ROAD_LANES = 1                                  # one lane, one way: 4.1 m of road is what goes between the pier and the stair's foot with 2.5 m to spare each side
ROAD_CLEAR = 2.5                                # the least there is to be between the road's edge and the pier, and the stair's foot
PIER = (-8158.2, -8155.8, MAIN - 9.6, MAIN + 9.6)       # the bridge's pier west of the road: x west to east, z north to south (art/oxgate_gorge_bridge.py, PIERS: 96.5 from its middle)
STAIR_FOOT = (-8146.0, -8140.0, MAIN + 14.54, MAIN + 18.46)   # the stair's foot and its first steps, the same way
ROAD_N = 8 if BREAK == "roadsteep" else 10      # its stretches down the bank, each some 32 m
ROAD_MOUTH = 0.25                               # the road's fall over its first stretch, at Water Street: all but level
ROAD_W = 18.0                                   # the bench cut and filled for it in the bank (the Branches' lake ramp: 18 m)
ROAD_BED = 0.12                                 # the bench lies this far under the road (core/ways.gd pulls the land to the road itself)
BANK_W = -8443.0                                # where the west bank starts down (7 m east of the corners at -8450)


def lower(H):
    """The gorge's corners, set in the map's heights (H: (i, j) -> metres) once the roads are laid."""
    for j in range(REACH[0], REACH[1] + 1):
        for i in BED_COLS:
            H[(i, j)] = BED
        H[(FOOT_COL, j)] = PARK
    if EAST_CORNER in H:
        H[WEST_CORNER] = H[EAST_CORNER]         # the bridge's west landing comes up 0.9 m to its east one: a level deck
    return H


def corners():
    """The corners lower() sets."""
    return [(i, j) for j in range(REACH[0], REACH[1] + 1) for i in BED_COLS + (FOOT_COL,)] + [WEST_CORNER]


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


def earthworks(road=None):
    """`road`: the park road's places (roads() makes them), for the benches under its two legs."""
    z0, z1 = (REACH[0] - 1.5) * CELL + 2.0, (REACH[1] - 0.5) * CELL + 98.0       # the footprint: the lowered corners and the slopes at both ends
    n = int(round((PARK_Z[1] - PARK_Z[0]) / STEP))
    zs = [PARK_Z[0] + k * STEP for k in range(n + 1)]
    gorge = {"name": "oxgate_gorge", "kind": "works", "ways": OWN_WAYS + [BOTTOM, BOTTOM_WEST], "face": SLOPE, "bare": True,
             "levels": [{"how": "cut", "y": 60.0, "line": [[BANK_W - 5.0, z0], [TOP, z0], [TOP, z1], [BANK_W - 5.0, z1]]},
                        {"how": "set", "y": PARK, "line": [[round(shore(z) - SLOPE, 1), z] for z in zs] + [[FOOT + 10.0, PARK_Z[1]], [FOOT + 10.0, PARK_Z[0]]]}],
             "ramps": road_bench(road) if road else []}
    if road:
        gorge["ways"] = OWN_WAYS + [BOTTOM, BOTTOM_WEST, ROAD]
    out = [gorge]
    if SPURS:
        out.append({"name": "oxgate_gorge_west", "kind": "works", "ways": OWN_WAYS, "face": FACE_W, "bare": False,
                    "levels": [spur(*s) for s in SPURS], "ramps": []})
    return out


def bridge(ways, land):
    """Main Street over the gorge: the places of row_5_1 between Water Street and the west bank become a deck.
    `land(p)` is the map's land at p. Its two ends are corners of the squares the gorge leaves alone, and carry
    the land's own height there (core/ways.gd)."""
    w = next(v for v in ways if v["name"] == WAY)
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
    """The stair's walking line at x: level for 3 m at each end, straight between (its landings and flights are within 0.6 m of that)."""
    u = (x - (STAIR_AT[0] - STAIR_LEN / 2 + 3.0)) / (STAIR_LEN - 6.0)
    return STAIR_AT[1] + STAIR_RISE * min(1.0, max(0.0, u))


def cells():
    """The squares this tool puts a block on, for the map's "cells"."""
    return ([{"at": list(STAIR_CELL), "block": "base:oxgate_gorge_stair"}] if os.path.exists(SCENE) else []) \
        + ([{"at": list(BRIDGE_CELL), "block": "base:oxgate_gorge_bridge"}] if os.path.exists(BRIDGE_SCENE) and BREAK != "bare" else []) \
        + ([{"at": list(WEST_CELL), "block": "base:oxgate_gorge_bridge_west"}] if os.path.exists(WEST_SCENE) and BREAK != "bare" else []) \
        + [{"at": list(CLOSED[k]["cell"]), "block": "base:oxgate_gorge_closed_%s" % k} for k in CLOSED if os.path.exists(CLOSED_SCENE % k)]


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
    return """[gd_scene load_steps=7 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]
[ext_resource type="PackedScene" path="res://mods/base/models/oxgate_gorge_bridge.glb" id="bridge"]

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
""" % {"bx": BRIDGE_AT[0] - cx, "bz": BRIDGE_AT[2] - cz, "by": BRIDGE_AT[1], "gw": GATE[1] - GATE[0]} + gate


def west_scene():
    """The block at the bridge's west end, as text: that end's two railings as solid shapes and nothing drawn. The
    model's square is 194 m from this end, and a player whose view is shorter than that (the least is 160) has the deck
    under them before the model: these are built with the deck there, so a car is kept on it all the same."""
    cx, cz = WEST_CELL[0] * CELL, WEST_CELL[1] * CELL
    return """[gd_scene load_steps=4 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]

[sub_resource type="BoxShape3D" id="rail_shape"]
size = Vector3(%(len)s, 1.2, 0.36)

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
metadata/about = "The west end's railings as solid shapes alone, nothing drawn: the bridge's model, which draws them, is built with the square two east of this one."

[node name="Body" type="StaticBody3D" parent="BridgeWestRails"]

[node name="North" type="CollisionShape3D" parent="BridgeWestRails/Body"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.6, %(n)s)
shape = SubResource("rail_shape")

[node name="South" type="CollisionShape3D" parent="BridgeWestRails/Body"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.6, %(s)s)
shape = SubResource("rail_shape")
""" % {"len": WEST_RAILS[1] - WEST_RAILS[0], "x": (WEST_RAILS[0] + WEST_RAILS[1]) / 2 - cx, "z": MAIN - cz, "y": WALK, "n": -RAIL_Z, "s": RAIL_Z}


def cut_bottom(ways):
    """Bottom Road (row_6_1) over the gorge: its places between the rims go. Its west part becomes a way of its own,
    BOTTOM_WEST, ending at BOTTOM_END on the west bank's top; its east part keeps the name and starts at Water Street's
    end, (-8050, 9550), where the two roads meet. No bridge: that is a later job (walaby, 2026-12-23 01:18: the ground
    and the water first). Run twice, it does the same."""
    w = next(v for v in ways if v["name"] == BOTTOM)
    old = next((v for v in ways if v["name"] == BOTTOM_WEST), None)
    places = {}
    for p in (old["run"] if old else []) + w["run"]:
        places.setdefault(round(p[0], 1), p)
    run = [places[x] for x in sorted(places)]
    west = {k: v for k, v in w.items() if k != "run"}
    west["name"] = BOTTOM_WEST
    west["run"] = [p for p in run if p[0] < min(BOTTOM_END, -8450.0) - 0.1] + [[BOTTOM_END, BOTTOM_Z]]
    w["run"] = [p for p in run if p[0] >= STREET - 0.1]
    if old is not None:
        ways.remove(old)
    ways.insert(ways.index(w), west)
    return west, w


def closed_y(land, side):
    """The height a closure stands at: the land under its barricades' middle (the corner's flat top)."""
    return round(land((CLOSED[side]["bars"], BOTTOM_Z)), 2)


def closed_scene(side, y):
    """A closure's block scene, as text: Type III barricades facing the traffic, a crash barrier behind them across the
    road and its shoulders, and the solid shapes of both, stood at the land's height `y` (closed_y)."""
    c = CLOSED[side]
    cx, cz = c["cell"][0] * CELL, c["cell"][1] * CELL
    turn = "0, 0, -1, 0, 1, 0, 1, 0, 0" if c["from"] < 0 else "0, 0, 1, 0, 1, 0, -1, 0, 0"     # (the models' +z, their traffic face, to the traffic: rows of the basis)
    out = """[gd_scene load_steps=7 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]
[ext_resource type="PackedScene" path="res://mods/base/models/kit_type3_barricade.glb" id="bar"]
[ext_resource type="PackedScene" path="res://mods/base/models/crash_barrier.glb" id="rail"]

[sub_resource type="BoxShape3D" id="bars_shape"]
size = Vector3(1.22, 1.52, %(bw)s)

[sub_resource type="BoxShape3D" id="rail_shape"]
size = Vector3(0.3, 0.75, %(rw)s)

[node name="oxgate_gorge_closed_%(side)s" type="Node3D"]
script = ExtResource("block")
title = "Bottom Road, closed at the gorge (%(side)s)"
ground_color = Color(0.372549, 0.431373, 0.282353, 1)
more = {"roads": false, "pavement_ring": false, "ways_through": true}
metadata/about = "Written by tools/make_oxgate_river.py: change the tool and run it with --write. Bottom Road is cut where the gorge crosses it, until its bridge is built."

[node name="Closed" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %(x)s, 0, %(z)s)
script = ExtResource("stand_at")
height = %(y)s
metadata/pad = false
metadata/about = "The road ends short of the gorge's rim: Type III barricades (MUTCD 6K.02) facing the traffic, the crash barrier behind them, both solid."
""" % {"side": side, "bw": round(BARS[-1] - BARS[0] + 2.44, 2), "rw": CLOSED_W, "x": round(c["bars"] - cx, 2), "z": round(BOTTOM_Z - cz, 2), "y": y}
    for k, b in enumerate(BARS):
        out += """
[node name="Barricade%d" parent="Closed" instance=ExtResource("bar")]
transform = Transform3D(%s, 0, 0, %s)
""" % (k + 1, turn, b)
    n = int(round(CLOSED_W / 4.0))
    for k in range(n):
        out += """
[node name="Rail%d" parent="Closed" instance=ExtResource("rail")]
transform = Transform3D(%s, %s, 0, %s)
""" % (k + 1, turn, round(c["rail"] - c["bars"], 2), -CLOSED_W / 2 + 2.0 + 4.0 * k)
    out += """
[node name="Body" type="StaticBody3D" parent="Closed"]

[node name="Bars" type="CollisionShape3D" parent="Closed/Body"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.76, 0)
shape = SubResource("bars_shape")

[node name="Rail" type="CollisionShape3D" parent="Closed/Body"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0.375, 0)
shape = SubResource("rail_shape")
""" % round(c["rail"] - c["bars"], 2)
    return out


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
    sys.path.insert(0, HERE)
    import check_earth as E
    m = json.load(open(MAP, encoding="utf-8"))
    h = m["heights"]
    i0, j0 = h["origin"]
    cell = m.get("cell_size", 100)

    def at(rows, k):
        return rows[k[1] - j0][k[0] - i0]

    def put(rows, k, y):
        rows[k[1] - j0][k[0] - i0] = y
    # The land before the river: where the map already holds the gorge, its corners are a straight line from Water
    # Street's to the west bank's (what they were to 0.4 m); where it does not yet, the map's own.
    keys = corners()
    want = lower({k: at(h["rows"], k) for k in keys + [EAST_CORNER]})
    held = all(abs(at(h["rows"], k) - want[k]) < 1e-6 for k in keys) and BREAK not in TOOL_FAULTS
    old = json.loads(json.dumps(h["rows"]))
    if held:
        for (i, j) in keys:
            if (i, j) != WEST_CORNER:
                put(old, (i, j), at(old, (-80, j)) + (at(old, (-84, j)) - at(old, (-80, j))) * (-80 - i) / 4.0)
    before = E.Land({"heights": dict(h, rows=old), "cell_size": cell})
    # What this tool writes, on this map.
    m2 = json.loads(json.dumps(m))
    for k in keys:
        put(m2["heights"]["rows"], k, want[k])
    told = E.Land(m2)
    bridge(m2["ways"], lambda p: told.at(p))
    told_road = roads(m2["ways"], lambda p: told.at(p))
    cut_bottom(m2["ways"])
    m2["earthworks"] = [e for e in m2.get("earthworks", []) if not e["name"].startswith("oxgate_gorge")] + earthworks(told_road["run"])
    # What is checked: the map as it is stored, unless the fault is one made in the tool.
    if BREAK in TOOL_FAULTS:
        got = m2
        print("  (a fault made in the tool: the map is built from it, not read)")
    else:
        got = json.loads(json.dumps(m))
        run = next(w for w in got["ways"] if w["name"] == WAY)["run"]
        if BREAK == "prior":
            for k in keys:
                put(got["heights"]["rows"], k, at(old, k))
            got["earthworks"] = [e for e in got["earthworks"] if not e["name"].startswith("oxgate_gorge")]
            for p in run:
                del p[2:]
        elif BREAK == "nocut":
            got["earthworks"] = [e for e in got["earthworks"] if not e["name"].startswith("oxgate_gorge")]
        elif BREAK == "noy":
            del next(p for p in run if abs(p[0] + 8289.0) < 0.1)[2:]
        elif BREAK == "sag":
            next(p for p in run if abs(p[0] + 8289.0) < 0.1)[2] -= 14.0
        elif BREAK == "nostair":
            got["cells"] = [c for c in got["cells"] if c["block"] != "base:oxgate_gorge_stair"]
        elif BREAK == "nolook":
            next(v for v in got["ways"] if v["name"] == WAY)["look"] = [{"name": "main_street", "within": LOOK["within"]}]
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
        elif BREAK == "whole":             # Bottom Road put back over the gorge, as the map had it before the cut
            west = next(v for v in got["ways"] if v["name"] == BOTTOM_WEST)
            east = next(v for v in got["ways"] if v["name"] == BOTTOM)
            east["run"] = west["run"][:-1] + [[x, BOTTOM_Z] for x in (-8450.0, -8350.0, -8250.0, -8150.0)] + east["run"]
            got["ways"].remove(west)
        elif BREAK == "open":              # the west end's closure not in the map
            got["cells"] = [c for c in got["cells"] if c["block"] != "base:oxgate_gorge_closed_west"]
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

    def cut(p):
        y = land.at(p)
        for e in works:
            y = E.shaped(type("L", (), {"at": staticmethod(lambda q, y=y: y)}), e, p, len(e["levels"]))
        return y
    bad = []

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    # 0. the map holds what this tool writes, to 5 cm: the corners, the earthworks, every place of the deck and its look
    if BREAK not in TOOL_FAULTS:
        off = [k for k in keys if abs(now[k] - want[k]) > 0.05]
        told_w = next(w for w in m2["ways"] if w["name"] == WAY)
        got_w = next(w for w in got["ways"] if w["name"] == WAY)
        told_e = {e["name"]: e for e in m2["earthworks"] if e["name"].startswith("oxgate_gorge")}
        got_e = {e["name"]: e for e in works}
        wrong = sorted(n for n in set(told_e) | set(got_e) if not same(told_e.get(n), got_e.get(n)))
        places = [(a, b) for a, b in zip(told_w["run"], got_w["run"]) if not same(a, b)] if len(told_w["run"]) == len(got_w["run"]) else [(None, None)]
        others = [n for n in (ROAD, "col_-5_1", BOTTOM, BOTTOM_WEST) if not same(next((v for v in m2["ways"] if v["name"] == n), None), next((v for v in got["ways"] if v["name"] == n), None))]
        ok("the map holds what this tool writes", not off and not wrong and not places and not others and same(told_w.get("look"), got_w.get("look")),
           "%d corners, %d earthworks, %d places of the way, its look, the road down and Water Street" % (len(keys), len(told_e), len(told_w["run"])) if not (off or wrong or places or others) else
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
    for z in range(int((REACH[0] - 1.5) * CELL), int((REACH[1] - 0.5) * CELL) + 100, 10):
        hs = [cut((x * 1.0, z * 1.0)) for x in range(int(BANK_W) - 40, int(TOP) + 8)]
        steep = max(steep, max(abs(a - b) for a, b in zip(hs, hs[1:])))
    for x in range(int(BANK_W) - 30, int(TOP) + 5, 10):
        hs = [cut((x * 1.0, z * 1.0)) for z in range(int((REACH[0] - 1.5) * CELL) - 5, int((REACH[1] - 0.5) * CELL) + 105)]
        steep = max(steep, max(abs(a - b) for a, b in zip(hs, hs[1:])))
    ok("no bank steeper than a person climbs", steep <= 1 / 1.2, "the steepest falls %.2f m in a metre" % steep)
    # 4. the bridge's ends are on ground the gorge leaves alone, and no place of the deck is on a corner of the squares
    w = next(v for v in got["ways"] if v["name"] == WAY)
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
        if c["block"].startswith("base:oxgate_gorge"):      # (the river's own things stand in it)
            continue
        if any((i + a, j + b) in now for a in (0, 1) for b in (0, 1)):
            low.append(c["block"])
            continue
        if abs(i * CELL - SHORE) > 600 or not (REACH[0] - 4) * CELL < j * CELL < (REACH[1] + 4) * CELL:
            continue
        for dx in (-50, -25, 0, 25, 50):
            for dz in (-50, -25, 0, 25, 50):
                p = (i * CELL + dx, j * CELL + dz)
                if abs(before.at(p) - cut(p)) > 0.02:
                    low.append(c["block"])
    street = max(abs(before.at((STREET + dx, z)) - cut((STREET + dx, z))) for z in range(7400, int(BOTTOM_Z) - 9, 10) for dx in (-8.0, 0.0, 8.0))
    ok("no built square is wet or lowered", not low and street < 0.02, "%d squares looked at; Water Street's ground moves %.2f m, z 7400 to %.0f" % (len(m["cells"]), street, BOTTOM_Z - 10) if not low else ", ".join(sorted(set(low))[:4]))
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
        near = [c["block"] for c in got["cells"] if not c["block"].startswith("base:oxgate_gorge") and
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
    bare = lk.get("deck_rail") is False and "piers" not in lk and lk.get("kerb") == looks["main_street"].get("kerb") and lk.get("shoulder") == looks["main_street"].get("shoulder")
    files = [n for n in ("oxgate_gorge_bridge.glb", "oxgate_gorge_bridge_far.glb") if not os.path.exists(os.path.join(MODELS, n))]
    far_at = float(painted.get("models", {}).get("oxgate_gorge_bridge", {}).get("far_at", painted.get("far", {}).get("at", 160)))
    reach = max(abs(BRIDGE_ENDS[0] - BRIDGE_AT[0]), abs(BRIDGE_ENDS[1] - BRIDGE_AT[0]))
    stood = os.path.exists(BRIDGE_SCENE) and open(BRIDGE_SCENE, encoding="utf-8", newline="").read().replace("\r\n", "\n") == bridge_scene() \
        and 'metadata/deck_rail = true' in bridge_scene() and any(c["at"] == list(BRIDGE_CELL) and c["block"] == "base:oxgate_gorge_bridge" for c in got["cells"])
    off = max(abs(BRIDGE_ENDS[0] - (BRIDGE_CELL[0] - 0.5) * CELL), abs(BRIDGE_ENDS[1] - (BRIDGE_CELL[0] + 0.5) * CELL))      # (from each end of the bridge to the square's nearer edge: core/city.gd builds a square by that distance)
    # ...its railing has no opening (the lift's is gated), and where the model's square is further from the bridge than the
    # shortest view, the west end's block holds the railings as solid shapes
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
           "is gated, %.2f m" % (GATE[1] - GATE[0]) if gated else "is NOT gated", "are solid in a block of their own, x %.0f to %.0f" % WEST_RAILS if covered else "are NOT solid there", bare_end, VIEW_LEAST))
    # 10. the gorge reaches the shore (Windows 724): wet from the park's south end to the last lowered row, at least 100 m
    #     of water across and 3.9 m deep in its channel all the way; the plan's river line (plan_oxgate_town.py, RING) in the
    #     water from z 8500 to 9860; and closed at the shore by a slope (the open water is piece 5), dry 100 m past the reach
    far_z = (REACH[1] - 0.5) * CELL
    south = [z * 1.0 for z in range(int(PARK_Z[1]) + 20, int(SHORE_Z) + 1, 20)]
    s_mid = [max(cut((x * 1.0, z)) for x in range(-8320, -8245, 5)) for z in south]
    s_wide = []
    for z in south:
        a = b = -8300.0
        while cut((a, z)) < 0.0 and a > -8600:
            a -= 1.0
        while cut((b, z)) < 0.0 and b < -7900:
            b += 1.0
        s_wide.append(b - a)
    ring = [(x, z, cut((x, z))) for x, z in RING_SOUTH]
    shut = cut((-8300.0, far_z + CELL))
    ok("the gorge reaches the shore, closed there by a slope", far_z >= SHORE_Z and max(s_mid) < -3.9 and min(s_wide) >= 100.0 and all(y < -2.0 for _, _, y in ring) and shut > 0.0,
       "wet from z %.0f to %.0f (the shore at %.0f): %.0f to %.0f m across, the channel %.1f m deep at the least; the plan's river line %s; at z %.0f the land is %.1f m over the water" % (
           south[0], far_z, SHORE_Z, min(s_wide), max(s_wide), -max(s_mid), ", ".join("%.1f m at (%.0f, %.0f)" % (y, x, z) for x, z, y in ring), far_z + CELL, shut))
    # 11. Bottom Road is cut where the gorge crosses it, with no bridge: its west part ends on the west bank's flat top and its east
    #     part starts at Water Street's end, joined to it; no way but the river's own has a place or a stretch over the gorge; each
    #     end is closed by its block, the barricades across the road between its end and the rim, the rail behind them on the
    #     same flat ground, inside the block's own square
    bw = next((v for v in got["ways"] if v["name"] == BOTTOM_WEST), None)
    be = next((v for v in got["ways"] if v["name"] == BOTTOM), None)
    z_lo, z_hi = (REACH[0] - 1.5) * CELL, far_z + CELL
    over = []
    for v in got["ways"]:
        if v["name"] in (WAY, ROAD):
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
    joined = be is not None and math.hypot(be["run"][0][0] - street_end[0], be["run"][0][1] - street_end[1]) <= 0.5
    w_end = bw["run"][-1] if bw else None
    half = (bw.get("lanes", 2) if bw else 2) * 3.5 / 2 + 0.3
    bars_half = (BARS[-1] - BARS[0] + 2.44) / 2
    closures = []
    for side, c in CLOSED.items():
        there = any(x["at"] == list(c["cell"]) and x["block"] == "base:oxgate_gorge_closed_%s" % side for x in got["cells"])
        y = closed_y(land.at, side)
        wrote = os.path.exists(CLOSED_SCENE % side) and open(CLOSED_SCENE % side, encoding="utf-8", newline="").read().replace("\r\n", "\n") == closed_scene(side, y)
        inside = all((c["cell"][0] - 0.5) * CELL <= x <= (c["cell"][0] + 0.5) * CELL for x in (c["bars"] - 0.61, c["bars"] + 0.61, c["rail"] - 0.15, c["rail"] + 0.15))
        flat = max(abs(land.at((x, BOTTOM_Z + dz)) - y) for x in (c["bars"] - 0.61, c["bars"] + 0.61, c["rail"]) for dz in (-bars_half, 0.0, bars_half))
        if c["from"] < 0:       # the west end: traffic from the west; the road's end, then the barricades, then the rail, then the rim
            order = w_end is not None and w_end[0] < c["bars"] - 0.61 - 1.5 and c["bars"] + 0.61 < c["rail"] - 0.15 and c["rail"] + 0.15 < BANK_W
        else:                   # the east end: traffic from the east, round Water Street's corner; the road's edge, the barricades, the rail, the rim
            order = STREET - half > c["bars"] + 0.61 and c["bars"] - 0.61 > c["rail"] + 0.15 and c["rail"] - 0.15 > TOP + 4.0
        closures.append((side, there and wrote and inside and order and flat <= 0.1 and bars_half >= half, there, wrote, inside, order, flat))
    ok("Bottom Road is cut at the gorge, both ends closed", bw is not None and be is not None and not over and joined and w_end is not None and abs(w_end[0] - BOTTOM_END) < 0.1
       and abs(land.at(w_end[:2]) - land.at((-8450.0, BOTTOM_Z))) <= 0.1 and all(c[1] for c in closures),
       "%s; its west part ends at x %s, %.2f m off the rim's flat top; its east part %s Water Street's end; ways over the gorge: %s; %s" % (
           "two ways, %s and %s" % (BOTTOM_WEST, BOTTOM) if bw and be else "NOT cut in two", "%.0f" % w_end[0] if w_end else "none",
           abs(land.at(w_end[:2]) - land.at((-8450.0, BOTTOM_Z))) if w_end else 0.0, "starts at" if joined else "does NOT start at", ", ".join(over[:3]) or "none",
           "; ".join("the %s end %s (block %s, scene %s, %s its square, %s, on ground level to %.2f m, the barricades %.1f m across the road's %.1f)" % (
               side, "closed" if okk else "NOT closed", "there" if t else "NOT there", "as written" if wr else "NOT as written", "inside" if ins else "NOT inside",
               "in order from the road to the rim" if od else "NOT in order from the road to the rim", fl, 2 * bars_half, 2 * half) for side, okk, t, wr, ins, od, fl in closures)))
    print("OXGATE_RIVER: %s" % ("FAIL (%s)" % ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    if "--write" in sys.argv[1:] and not BREAK:
        open(SCENE, "w", encoding="utf-8", newline="\n").write(scene())
        open(BRIDGE_SCENE, "w", encoding="utf-8", newline="\n").write(bridge_scene())
        print("wrote %s" % os.path.relpath(BRIDGE_SCENE, ROOT).replace(os.sep, "/"))
        open(WEST_SCENE, "w", encoding="utf-8", newline="\n").write(west_scene())
        print("wrote %s" % os.path.relpath(WEST_SCENE, ROOT).replace(os.sep, "/"))
        sys.path.insert(0, HERE)
        import check_earth
        _land = check_earth.Land(json.load(open(MAP, encoding="utf-8")))
        for _side in CLOSED:
            open(CLOSED_SCENE % _side, "w", encoding="utf-8", newline="\n").write(closed_scene(_side, closed_y(_land.at, _side)))
            print("wrote %s" % os.path.relpath(CLOSED_SCENE % _side, ROOT).replace(os.sep, "/"))
        print("wrote %s" % os.path.relpath(SCENE, ROOT).replace(os.sep, "/"))
    sys.exit(check())
