"""Writes mods/base/maps/region.json: the new map, 20 km by 20.8 km, from art/map/layout.json.

Run:  python tools/make_map.py     (writes city.json as before, then this file)
 or:  python tools/make_region.py  (this file alone)
Check: python tools/check_ways.py  (ends "WAYS: PASS" or "WAYS: FAIL")

This is the first stage that can be driven: the ground, the rivers and the reservoir as
water, and the roads. No blocks ("grid" is empty): they come where something is built.
The game does not load this file yet; city.json stays the game's map.

THE FILE (what is the same as city.json means the same):

  "name", "spawn" [x, y, z] in metres (y is metres ABOVE the ground there, as in city.json:
      the game adds the land's height; writing the land's own height in it drops the player), "cell_size" 100,
  "water_level" 0, "seabed", "verge_color", "legend" {}, "grid" (no rows), "roads" [],
  "main_roads" [].

  "heights": { "origin": [i, j], "rows": [[...], ...] }   as in city.json: one number for
      every corner of the 100 m squares, rows north to south, each west to east. Corner
      [i, j] is at ((i - 0.5) * 100, (j - 0.5) * 100) metres. The rows cover the whole
      extent and half a square beyond it. A river is corners below "water_level"; there is
      no sea, and no corner is as low as "seabed".

  "waters": [ { "name", "level", "cells": [[x, z], ...] } ]   as in city.json: the reservoir,
      standing above water_level. Cell [x, z] is the square whose middle is (x * 100, z * 100).

  "extent": [west, north, east, south]   the map's edge in SQUARES, both ends counted (the form
      core/city.gd reads): square k spans (k - 0.5) * 100 to (k + 0.5) * 100 m, so
      [-100, -104, 99, 103] reaches -10,050 to 9,950 m east-west and -10,450 to 10,350 m
      north-south. Nothing is built, and nobody is meant to go, beyond it. Every place of a
      way is inside it (a run that would leave it stops at its last place inside).

  "country": what the ground is where there is no block, in the form tools/country.gd makes
      ("made_map"): { "name": "Open country", "rough": 2.5 (metres the ground rolls from the
      heights), "ground_color": "#5f6e48", "verge_color": "#5f6e48", "scatter": [] }.
      "scatter" is the list of trees and the like that core/city.gd reads, and stays [] until
      the rules below have a form.
  "region_rules": { "grid": 1600, "base_height": 8.0, "scatter": {...} }   nothing reads it: what the
      PC wants on open ground, by rule and not by block. "grid": a country road every this
      many metres (they are in "ways"); "base_height": the plain's height. "scatter": the open
      country's fields, hedges and woods, in the form of Ada's design (DEVLOG "Windows 28",
      part 2): "paint_reach", "seed", "patches" and a "scatter" list of land, hedge, tree and
      thing entries, written exactly as they will stand in "country" once the Mac's reader is
      in. tools/check_scatter.py holds the design's arithmetic and checks them ("SCATTER: PASS").

  "rivers": [ { "name", "width", "run": [[x, z], ...] } ]   the rivers' middles and true widths,
      for whoever draws banks and bridges. The water itself is in "heights": the corners
      within RIVER_REACH of a river's middle are RIVER_BED, so a river is wider in the ground
      than its "width" (the corners are 100 m apart).

  "canals": [ { "name", "bed", "run": [[x, z], ...] } ]   a canal's corners, each lowered to "bed" in
      "heights", open to a river at both ends (CANAL). The levees (LEVEE) are raised corners in
      "heights", with no key of their own.

  "ways": the roads, in the form of NOW.md, "For the PC's map":
      { "name", "kind": "motorway" | "avenue" | "country" | "ramp",
        "run": [[x, z] or [x, z, y], ...], "closed", "lanes", "median", "speed", "rank", "one_way" }
      - A run mixes places of two numbers (the road lies on the land) and of three (its own
        height: a bridge). The first and last place of a stretch of three carry the land's
        own height, so the deck starts and ends on the ground.
      - Where two runs are to join, the same place (to 0.1 m) is in both. Where they cross
        without one, the upper has heights there, 6.5 m above the lower.
      - A motorway is joined only by ramps. Traffic keeps right, so a ramp leaves to the
        right of the way it comes from and joins from the right: one ramp in each quarter
        of a crossing, each a right turn.
      - The east-west motorway's cutting is in the land (the corners beside it are lowered)
        from its west end to the interchange; east of TRUE_CUT_FROM it is a true cut, the
        way's own "cut" span with heights and walls (core/ways.gd), 40 m clear of every block.
      - The metro's Ditch Line (DITCH) is written as the map's "lines" record and held here to
        Part 3's rules (tools/check_lines.py holds it again): Yards on the bank by the canal,
        South Ditch under the plat's south edge, College Hill beside the true cut's north wall.
        DITCH_LOOSE=1 in the environment prints a failing line's faults instead of stopping.
      - The country roads lie on the lines of the corners, so a block can stand beside one.
      - The circle's middle line is 62 m from the centre, not 60, with 19 places: at 60 m
        no number of places is both 20 m apart and 20 degrees or less a bend with room to spare.
"""
import bisect, json, math, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT = os.path.join(HERE, "..", "art", "map", "layout.json")
OUT = os.environ.get("REGION_OUT") or os.path.join(HERE, "..", "mods", "base", "maps", "region.json")     # (REGION_OUT: tools/make_oxgate_water.py's town check writes the map without the lake somewhere else)
# The ring of 1968 (item 244) is the game's ring since Windows 184, on the line walaby's defaults gave it
# (Windows 158: the east-west junction off the Sedge, the levee 175 m off it, Lake Road and Quarry Road,
# no stub yet). The old ellipse is still built when asked, `python tools/make_map.py --ring=ellipse`,
# and then written to ELLIPSE_OUT, outside the game, to compare the two.
import sys
sys.path.insert(0, HERE)
import north_arrivals
import damhead_lake
import make_pharma_works  # noqa: E402  (Wendwater's works north of the city, the PC's item 287: its squares and scenes)
import make_mrmc  # noqa: E402  (Megacorp's robot works west of the ring, the PC's item 320: its squares and scenes)
import make_prison  # noqa: E402  (Wyrlstone State Prison west of the robot works, the PC's item 331: its squares and scenes)
import make_oxgate_flats  # noqa: E402  (Oxgate's river flats at its new site, a block at a time: docs/towns/oxgate.md, detail drawing 3)
import make_oxgate_crossroads  # noqa: E402  (Oxgate's highway strip, a pad at a time: detail drawing 6)
import make_oxgate_hospital  # noqa: E402  (Oxgate's hospital superblock and the map's streets round it: detail drawing 6)
import make_oxgate_main  # noqa: E402  (Oxgate's Main Street west of the highway, a block at a time: docs/towns/oxgate_slice.md)
import make_oxgate_college  # noqa: E402  (Oxgate's second college, at Main's east end: art/map/oxgate_campus.png)
import make_oxgate_edge  # noqa: E402  (Oxgate's ragged edge, a side of town at a time: NOW.md item 553)
import make_oxgate_highway  # noqa: E402  (the shops on Oxgate's highway outside the strip, a place at a time: docs/towns/oxgate_town.md)
import make_oxgate_downtown  # noqa: E402  (Oxgate's downtown beside Main Street, a signed piece at a time: docs/towns/oxgate.md)
import make_oxgate_county  # noqa: E402  (Oxgate's county building, police and the streets behind them: docs/towns/oxgate_slice.md)
import make_oxgate_campus  # noqa: E402  (Oxgate's university, the row that faces the town: docs/towns/oxgate_slice.md)
import make_oxgate_quad  # noqa: E402
import make_oxgate_east  # noqa: E402  (Oxgate's east side, a place at a time: docs/towns/oxgate_town.md)
import make_oxgate_streets  # noqa: E402  (Oxgate's streets of homes, each a line of data in tools/oxgate_streets/)
import make_oxgate_lakeside  # noqa: E402  (Oxgate's lake shore: the boat launch and what else stands by the water, tools/make_oxgate_lakeside.py)
import make_oxgate_south  # noqa: E402  (Oxgate's south side and the fairgrounds, a piece at a time: docs/towns/oxgate_town.md)
import make_oxgate_works_west  # noqa: E402  (Oxgate's glass works' way out and the dark mills: docs/towns/oxgate.md, detail drawings 2 and 3)
import make_oxgate_cereal  # noqa: E402  (Oxgate's cereal works: docs/towns/oxgate.md, detail drawing 2)
import make_oxgate_freight_row  # noqa: E402  (Oxgate's freight row, north of Depot Street: docs/towns/oxgate.md, detail drawing 1)
import make_oxgate_stadium  # noqa: E402  (Oxgate University north of Station Street: detail drawing 5)
import make_oxgate_market  # noqa: E402  (Oxgate's library, Market Road and the shops round them: docs/towns/oxgate.md, detail drawing 1)
import make_oxgate_north  # noqa: E402  (Oxgate's north side, a piece at a time: docs/towns/oxgate_town.md)
import make_oxgate_river  # noqa: E402  (Oxgate's river at Main: the gorge and Main Street's bridge over it, docs/towns/oxgate_slice.md section 3)
import make_oxgate_water  # noqa: E402  (Oxgate's open water along the south, a piece at a time: docs/towns/oxgate_brief.md section 1)
import make_oxgate_park  # noqa: E402  (what stands in the riverside park, and the ground its dock, ramp and landing need)
import make_west_ox  # noqa: E402  (West Ox: the ground, the levee, the sloughs and the roads west of the river, NAM-92)
import make_oxgate_bigriver  # noqa: E402  (Oxgate's big river, W1 to W3, dug from the gorge's north end: cards R01 to R03)
import make_oxgate_arm_bridges  # noqa: E402  (bridges over the smaller arm's crossings, one as each piece of the water lands)
import make_oxgate_arm  # noqa: E402  (Oxgate's smaller arm of water, S1 to S8, dug beside the lake on a branch of its own)
import make_sw_site1  # noqa: E402  (the outer south-west's converted-housing quarter: docs/towns/sw_spec.md)
import make_sw_site2  # noqa: E402  (the unfinished theme park, a yard to drive in: docs/towns/sw_spec.md)
import make_sw_launches  # noqa: E402  (the two South Wend boat launches: docs/towns/sw_spec.md)
import make_sw_rural  # noqa: E402  (Old Wyrlstone's open ground and the two south-west crossroads: docs/towns/sw_spec.md)
import downtown_bridges
import country_curves  # noqa: E402  (the country roads' square corners turned into curves, last of all)
RING_1968 = "--ring=ellipse" not in sys.argv
ELLIPSE_OUT = os.path.join(HERE, "..", ".test", "region_ellipse.json")
PICTURE = os.path.join(HERE, "..", ".test", "region_ways.svg")

CELL = 100.0
WATER = 0.0
SEABED = -6.0
PLAIN = 8.0                 # the height of the flat the city stands on
BANK = 2.0                  # the land beside a river
RIVER_BED = -4.0
RIVER_REACH = 75.0          # corners this near a river's middle are its bed
VALLEY = {"main": 900.0, "east": 1100.0, "outflow": 1000.0}     # how far from a river the land has come back up
CUT_DEPTH = 6.0             # the east-west motorway's cutting
CUT_LEAD = 300.0            # metres over which it goes down into it and comes up
TRUE_CUT_FROM = 800.0       # east of the interchange the cutting is a true cut, the way's own "cut" with walls (item 48)
TRUE_CUT_REACH = 40.0       # no block's square within this of the true cut's middle line: its floor, wall and the line beside it
# The metro's first line (DEVLOG, Iteration 228, Parts 3 and 5; queue item 48). Its corners (x, z)
# are joined by straights and rounded by arcs of "radius" (the check's least is 150 m); the last two
# corners are worked out: "beside" metres north of the motorway's middle, at x = "turn_x" and "end_x".
# Its height: "open_y" in the open (the cutting's floor, which is 2 m), "under_y" under the plat
# (0.5 m over the water, M2: the plat is only 6.6 to 7.7 m high there, and the box needs 5.8 m of
# it), and the true cut's own floor east of "turn_x". Where it lies is worked out from the land.
DITCH = {
    "name": "ditch_line", "title": "The Ditch Line", "kind": "metro", "headway": 40, "speed": 22,
    "corners": [(-775.0, -330.0), (-775.0, 170.0), (-380.0, 170.0), (-180.0, 30.0), (110.0, 30.0),
                (220.0, -40.0), (560.0, -40.0)],
    "radius": [160.0, 200.0, 200.0, 200.0, 200.0, 200.0, 200.0],
    "beside": 24.0, "turn_x": 800.0, "end_x": 1320.0,
    "open_y": 2.0, "under_y": 0.5, "step": 20.0,
    "stations": [
        {"name": "yards", "title": "Yards", "at": (-775.0, -220.0), "block": "base:station_open"},
        # (-31, not -70: at -70 the stair ran east out of the warehouses' square into the north-south street at x -50,
        # 6.8 m into its carriageway, a car stuck on its railings; walaby, 2026-12-07; the PC's item 71, tools/station_lanes.gd).
        # At -31 the stair, whose top is 22 m east of the station's place, lies in the works' yard east of that street,
        # between the chimney (its yard x 24.4 to 27.6, z 3.4 to 6.6) and the two parked cars (z 27.7 on).
        # Item 352 (walaby, 2026-12-09 07:10: "many stations in the city have stairs in the middle of the road"; 07:05: in the
        # city "the stairs going down from the pavement ... on whichever side of the road you are on"): back to x -50, the
        # station's middle under the north-south street, its two stairs (12 to 24.8 m from the middle, art/metro_station.py)
        # coming up on the street's two pavements, one each side: the hall is the underpass. tools/station_lanes.gd checks both.
        {"name": "south_ditch", "title": "South Ditch", "at": (-50.0, 30.0), "block": "base:station_under"},
        {"name": "college_hill", "title": "College Hill", "at": (1200.0, None), "block": "base:station_open"},
    ],
}
BOX_HALF = 4.7              # the box's half width outside (8.4 m inside, walls 0.5: Part 3)
BOX_TALL = 5.0              # rail floor to the roof's top (4.5 m clear, roof 0.5)
COVER = 0.8                 # the least land over the roof
PORTAL_CLEAR = 8.0 + 4.0    # a portal lies this far past every road's outer edge: core/ways.gd's BLEND + 4 m (item 461)
SQUARE_STREET_HALF = 7.0    # a square's street, kerb to kerb and pavements: core/square.gd's ROAD_HALF
FILL_FACE = 3.0             # the fill over a moved portal's box: its face (core/earthworks.gd's default)...
FILL_HALF = BOX_HALF + FILL_FACE + 1.0      # ...and its half width, so the box's whole width has its full height


def earth_fill(h, p, ring, y, face):
    """core/earthworks.gd's "fill" level at p: lerp(h, max(h, y), smoothstep(0, face, d)), d how far
    inside the closed line `ring` p is (0 outside)."""
    inside, least = False, 1e9
    for n in range(len(ring)):
        a, b = ring[n], ring[(n + 1) % len(ring)]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            inside = not inside
        ab = (b[0] - a[0], b[1] - a[1])
        t = max(0.0, min(1.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / max(ab[0] * ab[0] + ab[1] * ab[1], 1e-9)))
        least = min(least, math.hypot(p[0] - a[0] - ab[0] * t, p[1] - a[1] - ab[1] * t))
    if not inside:
        return h
    t = min(1.0, least / face)
    t = t * t * (3.0 - 2.0 * t)
    return h + (max(h, y) - h) * t
LINE_CUT_REACH = 15.0       # no block's square within this of an open stretch that is in a cut...
SETBACK = 8.0               # ...measured to the square less this: its street's half and pavement, where no building stands
LEVEL_REACH = 120.0         # corners this near a motorway take the land's height on it: the land is level across it
RESERVOIR = {"level": 30.0, "bed": 18.0, "rim": 34.0}
# Study 35, East 1. Only the uphill corner exceeds the underside clearance.
# Apply a cut inside the eastern family row. Keep the original grade elsewhere.
BRANCHES_CUT = {
    "name": "branches_e1", "kind": "works", "face": 1.0, "bare": False,
    "levels": [{"how": "cut", "y": 33.50,
                "line": [[round(6679.303 + .985528318*u + .169510871*v,3),
                          round(-5310.527 - .169510871*u + .985528318*v,3)]
                         # Keep the 11 m strip by the road on grade at +34 m.
                         # The cut begins 60.4 m from the service road.
                         for u,v in ((56,-49),(84.6,-49),(84.6,-8),(56,-8))]}],
    "ramps": [],
}

# Item 602 (walaby, 2026-12-18: "this should be parking under here for the public reservoir and branches
# public trail access"; draft 2 approved, "build draft 2"): the lake-side ramp, a two-lane road off the
# Damhead service road, down the dip east of East 1's north wing (its walls reach the ground north of
# about z -5412 for x under 6740), to the opening under East 1's deck at 17.5 m, where the public level
# of the parking is. The way carries its own heights, falling evenly, and is a cut all its length
# (core/ways.gd: the land is taken down to it and a retaining wall stands wherever the land is higher;
# it goes some 10 m down through the hump). End the descent before the first aisle.
# The old end at (6790, -5252) left a 0.6 m lip under the P2 soffit. Finish the
# last 11 m with the level concrete apron. Residents climb inside the garage.
BRANCHES_RAMP_PLAN = [(6750.7, -5434.9), (6765.0, -5400.0), (6774.0, -5340.0), (6780.0, -5290.0), (6787.1, -5262.8)]
BRANCHES_RAMP_FOOT = 17.5


def parking_bed(west, north, east, south):
    """East 1's survey frame, as in art/branches_parking.py."""
    return [[round(6679.303 + .985528318*u + .169510871*v, 2),
             round(-5310.527 - .169510871*u + .985528318*v, 2)]
            for u, v in ((west, north), (east, north), (east, south), (west, south))]


BRANCHES_LAKE_RAMP = {
    "name": "branches_lake_ramp", "kind": "works", "ways": ["branches_lake_ramp"], "face": 4.0, "bare": False,
    # Earthwork edges feather inwards over 4 m. Include that length and one
    # ground mesh interval beyond the retaining walls, especially at the turns.
    "levels": [{"how": "set", "y": BRANCHES_RAMP_FOOT - .25, "line": parking_bed(86, 59, 111, 124)},
               {"how": "cut", "y": BRANCHES_RAMP_FOOT - .6, "line": parking_bed(2, 56, 98, 124)}],
    "ramps": [],
}

# The hotel rowing shed sits below the crest road, with a dry staff approach
# and water under the lakeward end of the jetty. Leave the road profile alone.
ROWING_BANK = {
    "name": "damhead_rowing_bank", "kind": "works", "ways": ["damhead_service"], "face": 4.0, "bare": True,
    "levels": [
        {"how": "set", "y": 30.55, "line": [[6510, -5495], [6534, -5495], [6534, -5468], [6510, -5468]]},
        {"how": "cut", "y": 27, "line": [[6516, -5514], [6532, -5514], [6532, -5491], [6516, -5491]]},
    ],
    "ramps": [{"width": 3, "run": None}],       # filled in below: rowing_switchback()
}


def rowing_switchback():
    """The staff way up from the shed's rear door (6519.75, -5474.5, floor 30.55) to the crest road's
    shoulder (34 m), item 506. The bank between them is 14 m deep and rises 3.45 m, and the shed and the
    road stay where they are, so the way is a switchback along the bank, west and back, built as an exit
    discharge ramp is (IBC 1012): 1 in 12 at most (1012.2), no run rising more than 0.76 m (1012.4), a
    landing of 1.525 m between runs and at the turn (1012.6). Six runs of 0.575 m, each 6.9 m long, three
    to a leg; the legs 5 m apart. Not drawn: the handrails and edge protection 1012.8 and 1012.10 ask for."""
    x0, z_door, z_low, z_high, z_road = 6519.75, -5474.0, -5471.5, -5466.5, -5455.0
    y, top, runs, per_leg, land = 30.55, 34.0, 6, 3, 1.525
    rise = (top - y) / runs
    run = rise * 12.0
    pts = [[x0, z_door, y], [x0, z_low, y]]
    x, step = x0, -1.0
    for leg, z in enumerate([z_low, z_high]):
        if leg:
            pts.append([round(x, 3), z, round(y, 3)])     # the turn: a landing across the bank
        for n in range(per_leg):
            x += step * run
            y += rise
            pts.append([round(x, 3), z, round(y, 3)])
            if n < per_leg - 1:
                x += step * land
                pts.append([round(x, 3), z, round(y, 3)])
        step = -step
    pts.append([x0, z_road, top])                # on to the road's shoulder, level
    return pts


ROWING_BANK["ramps"][0]["run"] = rowing_switchback()

# A bare working face, level road shoulders and a low tailrace into the outflow.
# The first cut only excludes field dressing on land already below its height.
DAM_WORKS = {
    "name": "damhead_outlet", "kind": "works", "ways": ["damhead_service"], "face": 4.0, "bare": True,
    "levels": [
        {"how": "cut", "y": 40, "line": [[6250, -5470], [6550, -5470], [6500, -5320], [6300, -5320]]},
        {"how": "set", "y": 34, "line": [[6260, -5462], [6540, -5462], [6540, -5439], [6260, -5439]]},
        {"how": "set", "y": 34, "line": [[6280, -5468], [6318, -5468], [6318, -5432], [6280, -5432]]},
        # Step the bank just inside the downstream concrete face, including at
        # the crest where the road's level pad would bury the top of the ribs.
        *[{"how": "cut", "y": y, "line": [[6318, z], [6482, z], [6482, -5357], [6318, -5357]]}
          for z, y in [(-5445, 26), (-5428, 19), (-5411, 12), (-5393, 5), (-5375, 1)]],
        {"how": "cut", "y": -2, "line": [[6409, -5368], [6431, -5368], [6435, -5310], [6405, -5310]]},
        {"how": "set", "y": 1.35, "line": [[6431, -5379], [6465, -5379], [6465, -5338], [6431, -5338]]},
    ],
}
HILLS = [                   # (x, z, height, width): the high ground the towns stand on
    (6500.0, -7000.0, 85.0, 2300.0),      # the hills the reservoir lies in
    (9000.0, -5800.0, 35.0, 1500.0),      # above the lake town
    (8200.0, 5900.0, 60.0, 1900.0),       # the quarry hills
    (-7300.0, 7600.0, 22.0, 2600.0),      # the farm town's rise
    (-5200.0, -8200.0, 38.0, 2200.0),     # above the mill town
    (-8800.0, -2500.0, 30.0, 2000.0),
    (1500.0, 8800.0, 26.0, 2200.0),
    (2500.0, -8800.0, 34.0, 2000.0),
]
# A town of these kinds, which stands on a river's bank, gets a road over the river to the
# nearest corner of the country roads on the far side (DEVLOG, Windows 14 and Windows 30).
# "bank": dry land kept at each end of it before the water (the deck runs 40 m past the water
# and may not reach a junction), "least"/"most": how long it may be, "speed": m/s.
LINK_CENTRE = 1.25          # ...and starts from a street's end, not the centre, only where that is this many times shorter
LINK_ARMS = 35.0            # a town's link leaves and meets at this many degrees or more from every other arm (J7 refuses under 30)
# A town's link whose last stretch is drawn, not straight: Market Road comes into Oxgate from corner to corner of the
# downtown squares, so it meets every street at a corner (Windows 720). Its places from the old line to Water and Main.
LINK_LINES = {"farm_town": [(-7675.0, 7500.0), (-7712.5, 7575.0), (-7750.0, 7650.0), (-7800.0, 7700.0), (-7850.0, 7750.0), (-7900.0, 7800.0),
                            (-7950.0, 7850.0), (-8005.0, 7896.0), (-8050.0, 7950.0)]}          # (the last but one: tools/make_oxgate_main.py, MARKET_LINE)
TOWN_BRIDGE = {"kinds": ["mill"], "bank": 80.0, "least": 300.0, "most": 3000.0, "speed": 14}
# Blocks set by hand on squares of open country (city.gd: "cells"). The mill falls: the dam,
# its falls, the covered bridge and the grist mill on the Wend's nearest reach to the mill town,
# one Godot scene (mods/base/blocks/mill_falls.tscn) that stands the set at the river's own
# height and turns it to the flow (DEVLOG, Windows 73).
# A town with a plan (DEVLOG, Windows 84, Part 3, rules F1 to F5): its squares, from one corner
# square to the other, each carrying the district's letter in the map's "districts"; its two
# streets' kind ("main_street", so the district's look reaches them: F3); which end of its
# streets the road to it meets ("west": the east-west street's west end, never across a square:
# F3); and the block each square of the plan is to hold (tools/check_town.py T1 reads them; a
# block goes into "cells" when its scene is installed). Stanehollow's blocks are Part 3's table.
TOWN_PLANS = {
    "quarry_town": {
        "name": "Stanehollow", "squares": [[70, 53], [73, 56]], "district": "base:quarry_town", "letter": "q",
        "arms": "main_street", "link_from": "west",
        "blocks": {
            "71,54": "base:stanehollow_pub", "72,54": "base:stanehollow_chapel",
            "71,55": "base:stanehollow_works", "72,55": "base:stanehollow_shops",
            "70,54": "base:stone_row", "73,54": "base:stone_row", "73,55": "base:stone_row", "71,53": "base:stone_row",
            "72,53": "base:stone_row", "71,56": "base:stone_row", "72,56": "base:stone_row",
            "70,55": "base:stone_farm",
            "70,53": "base:walled_field", "73,53": "base:walled_field", "70,56": "base:walled_field", "73,56": "base:walled_field",
            "74,53": "base:quarry_crusher", "74,54": "base:quarry_gate", "74,55": "base:quarry_yard",     # the pit's top, outside the plan's squares (no letter)
            "75,53": "base:quarry_bench", "77,53": "base:quarry_crane", "76,55": "base:quarry_slip", "78,56": "base:quarry_leap",   # inside the rim (item 59)
        },
        # A block's quarter turns on its square (each takes its north side to the east): stone_row fronts the street past
        # its north side, so each of its squares is turned to bring that side round to its street (item 51).
        "turns": {"70,54": 2, "73,54": 2, "73,55": 0, "71,53": 1, "72,53": 3, "71,56": 1, "72,56": 3,
                  "70,56": 2, "73,56": 2},   # walled_field's gateway is in its south wall: the south corners' turned to face the town (item 55)
    },
    # Oxgate, the market town (the PC's item 274): the Street's rows of brick-and-board houses on the twelve squares
    # beside its two streets, Yard End's sale yard south of the cross (Windows 156: "the sale_yard_end ... side s"), and
    # paddocks on the four corners; Steve's Food n Stuff on the Street's north side by the cross (item 377). Each row faces its street (oxgate_row fronts the street past its north side); the wear
    # of every building is the district's own data (mods/base/districts/farm_town.json, "buildings"; tools/make_oxgate.py).
    "farm_town": {
        "name": "Oxgate", "squares": [[-70, 66], [-67, 69]], "district": "base:farm_town", "letter": "f",
        "arms": "main_street", "link_from": "west",
        "blocks": {
            "-69,67": "base:oxgate_steves", "-68,67": "base:oxgate_row_b", "-69,68": "base:oxgate_row_c", "-68,68": "base:oxgate_row_a",
            "-70,67": "base:oxgate_row_b", "-67,67": "base:oxgate_row_c", "-70,68": "base:oxgate_row_a", "-67,68": "base:oxgate_row_b",
            "-69,66": "base:oxgate_row_c", "-68,66": "base:oxgate_row_a", "-69,69": "base:oxgate_row_b", "-68,69": "base:oxgate_sale_yard",
            "-70,66": "base:oxgate_paddock", "-67,66": "base:oxgate_paddock", "-70,69": "base:oxgate_paddock", "-67,69": "base:oxgate_paddock",
        },
        "turns": {"-69,67": 2, "-68,67": 2, "-70,67": 2, "-67,67": 2,       # north of the east-west street: turned to face south
                  "-69,66": 1, "-69,69": 1,                                  # west of the north-south street: face east
                  "-68,66": 3, "-68,69": 3},                                 # east of it: face west
    },
}
# Exit 204. One forecourt north of the walk-in store, parking on either side. The forecourt (item 636:
# art/walabys_forecourt.py, 156 x 44 m under one canopy) is the block on (8, 53), but its scene stands the
# canopy 110 m south of that square's middle (walabys_forecourt.tscn, the Forecourt node), over (8, 54):
# its south edge 30 m from the store's veranda (walaby, 2026-12-19: "those gas pumps are like four business
# days away from the store"; 140 m before). It reaches 28 m into the aprons east and west of it; until
# Windows 516 six squares of separate canopies stood at x 7 to 9, z 52 and 53.
WALABYS_CELLS = []
if RING_1968:
    for z in range(52, 57):
        for x in range(6, 11):
            kind = "apron"
            if (x, z) == (8, 55):
                kind = "store"
            elif x in (6, 10) and z in (52, 53, 54, 55):
                kind = "parking"
            elif (x, z) == (8, 53):
                kind = "forecourt"
            elif z == 54 and x == 8:
                kind = "crossing"
            WALABYS_CELLS.append({"at": [x, z], "block": "base:walabys_" + kind})

HAND_CELLS = [{"at": [-64, -67], "block": "base:mill_falls"},      # (stays first: the map's mark for the mill reads this line)
              {"at": [9, -3], "block": "base:eastfield_row"},      # the shops beside the Mega Mart, painted: tools/make_eastfield_row.py (a sample for the older city)
              # The Wend ferry's landings (item 242), on squares of open water: tools/make_ferry.py writes the blocks
              # and the route, and holds these squares in its LANDINGS (change both together).
              {"at": [-22, -26], "block": "base:ferry_coldacre"}, {"at": [-9, -3], "block": "base:ferry_yards"},
              {"at": [-9, 10], "block": "base:ferry_meet"},
              # The first Omni Mart filling station (the PC's item 376), on the Quarry Road's south side just past its
              # exit off the ring, the way to Stanehollow: tools/make_omni_mart.py writes the block, turned to the road.
              {"at": [22, 16], "block": "base:omni_mart_quarry_road"},
              # Damhead's local streets and building pads wait for the new shore.
              # The Branches. D6 sets the model's origin. The two pairs of foundation
              # strips occupy the flanking squares, so field hedges must stop here.
              {"at": [61, -53], "block": "base:branches_w1_flank"},
              {"at": [62, -53], "block": "base:branches_w1"},
              {"at": [63, -53], "block": "base:branches_w1_flank"},
              {"at": [62, -51], "block": "base:branches_w2"},
              *[{"at": [x, z], "block": "base:branches_w1_flank"}
                for x in (61, 62, 63) for z in (-52, -51) if (x,z) != (62,-51)],
              {"at": [67, -53], "block": "base:branches_e1"},
              {"at": [67, -51], "block": "base:branches_e2"},
              # Item 602: the lake-side ramp runs down through this square by design (BRANCHES_LAKE_RAMP).
              {"at": [68, -53], "block": "base:branches_ramp_flank"},
              *[{"at": [x,z], "block": "base:branches_w1_flank"}
                for x in (66,67,68) for z in (-53,-52,-51) if (x,z) not in ((67,-53),(67,-51),(68,-53))],
              {"at": [64, -52], "block": "base:branches_north"},
              {"at": [65, -49], "block": "base:branches_south"},
              {"at": [62, -50], "block": "base:branches_w3"},
              {"at": [67, -50], "block": "base:branches_e3"},
              {"at": [63, -48], "block": "base:branches_w4"},
              {"at": [68, -48], "block": "base:branches_e4"},
              *[{"at": [x,z], "block": "base:branches_w1_flank"}
                for x in (61,62,63,64,66,67,68,69) for z in (-50,-49,-48)
                if (x,z) not in ((62,-50),(67,-50),(63,-48),(68,-48))
                and (x,z) not in ((64,-50),(69,-50),(61,-48),(66,-48))],
              {"at": [65, -55], "block": "base:damhead_boathouse"}]
# Player homes on the map (the PC's item 65; Ada's design, Iteration 216, S4; core/home.gd reads the
# map's "homes"). A cottage (base:cottage, mods/base/homes/) stands in the middle of a home plot
# (base:home_plot, a garden square with nothing else on it) set on a square of open country beside
# the town, so nothing a block builds can meet it; its door faces +Z (south), its drive is on its
# east side. The houseboat (the vehicle base:houseboat, which carries its home) is moored on the
# Wend (the river "main") at the reach nearest the spawn that is clear of every way, lying along
# the flow, its mooring (the motorboat's berth, 4 m to its +X) towards the middle of the river.
# Ids are written here, never made from a place (S4). tools/check_homes.py checks them.
HOME_PLOTS = [
    # the home by the start: the family house (base:house, item 316; walaby, 2026-12-08: "we need a proper like
    # six bedroom house with a garage at a minimum"), its garden the house plot. The id stays, so a home taken is kept.
    {"id": "cottage_spawn", "at": [3, -6], "home": "base:house", "block": "base:house_plot"},
    {"id": "cottage_docks", "at": [-12, -2]},    # the old west quarter, by the docks and the canal
    {"id": "cottage_south", "at": [-2, 10]},     # the town's south edge
]
HOME_PLOT_BLOCK = "base:home_plot"
HOUSEBOAT = {"id": "wend_houseboat", "vehicle": "base:houseboat", "river": "main", "clear": 40.0, "in": 14.0}

# Keep the surveyed places for joins. Traffic, paving and parked cars all use
# the same short chords. Ease the survey's rounding error out between places.
BAY_LONG = 6.0
BAY_CLEAR = 4.0
CIRCLE_STEP = 2.3


def circle_approach(w, mid):
    # The surveyed mouths are off the axes. Bring each arm back to its
    # diagonal or axis between the two shop corners, tangent to the street.
    path = w["run"]
    a, b = (complex(x - mid[0], z - mid[1]) for x, z in path[:2])
    axis = b / abs(b)
    local = a / axis
    if abs(local.imag) < 0.5:
        return
    # Leave at least 30 degrees to the ring. The arc finishes where its
    # tangent reaches the street, clear of the fronts at 74 m.
    turn = min(2 * math.atan2(abs(local.imag), 74 - local.real),
               math.radians(59.2) - abs(math.atan2(local.imag, local.real)))
    radius = abs(local.imag) / (1 - math.cos(turn))
    finish = local.real + radius * math.sin(turn)
    count = math.ceil(math.degrees(turn) / 2.6)
    samples = []
    for n in range(1, count + 1):
        t = turn * (1 - n / count)
        p = axis * complex(finish - radius * math.sin(t), math.copysign(radius * (1 - math.cos(t)), local.imag))
        samples.append([round(mid[0] + p.real, 5), round(mid[1] + p.imag, 5)])
    w["survey"] = [0] + list(range(len(samples) + 1, len(path) + len(samples)))
    w["run"] = path[:1] + samples + path[1:]


def circle_bays(out_ways, mid):
    circle = next(w for w in out_ways if w["name"] == "circle")
    places = circle["run"]
    ends = {tuple(p) for w in out_ways if w is not circle for p in (w["run"][0], w["run"][-1])}
    radius = 62.0
    angles = [math.atan2(mid[1] - z, x - mid[0]) % math.tau for x, z in places]
    angles.append(math.tau)
    run, survey = [], []
    for i, p in enumerate(places):
        survey.append(len(run))
        if tuple(p) not in ends:
            p = [round(mid[0] + radius * math.cos(angles[i]), 5),
                 round(mid[1] - radius * math.sin(angles[i]), 5)]
        run.append(p)
        span = angles[i + 1] - angles[i]
        pieces = math.ceil(math.degrees(span) / CIRCLE_STEP)
        err = math.dist(p, mid) - radius
        end = places[(i + 1) % len(places)]
        end_err = math.dist(end, mid) - radius if tuple(end) in ends else 0
        for j in range(1, pieces):
            t = j / pieces
            a = angles[i] + t * span
            r = radius + err * (1 - t) ** 3 + end_err * t ** 3
            run.append([round(mid[0] + r * math.cos(a), 5), round(mid[1] - r * math.sin(a), 5)])
    circle.update(run=run, survey=survey)
    half_lanes = circle["lanes"] * circle.get("lane_width", 3.5) / 2
    off = half_lanes + circle["parking"] / 2
    arms = {}
    for w in out_ways:
        if w is circle:
            continue
        for end in (w["run"][0], w["run"][-1]):
            if end in places:
                circle_approach(w, mid)
                # Set the crossing on the arm where it clears the ring's
                # outer kerb. Distances here follow the bends of the arm.
                s = 0.0
                for a, b in zip(w["run"], w["run"][1:]):
                    length = math.dist(a, b)
                    if math.dist(b, mid) >= radius + half_lanes + circle["parking"] + 0.5:
                        t = (radius + half_lanes + circle["parking"] + 0.5 - math.dist(a, mid)) / (math.dist(b, mid) - math.dist(a, mid))
                        w["crossing"] = round(s + length * t, 3)
                        break
                    s += length
                arms[places.index(end)] = w.get("lanes", 2) * w.get("lane_width", 3.5) / 2 + w.get("median", 0.0) / 2 + 3.8
    joins = sorted(arms)
    bays = []
    marks = []
    # Space the marks on the shorter, park-side arc. Leave the same clear
    # space for the crossings on both sides. A straight car sits on the
    # tangent, with its ends a little further out than its middle.
    for k, a in enumerate(joins):
        b = joins[(k + 1) % len(joins)]
        start = angles[a] + (arms[a] + BAY_CLEAR) / (radius - off)
        stop = angles[b] + (math.tau if b == 0 else 0) - (arms[b] + BAY_CLEAR) / (radius - off)
        step = (BAY_LONG + 0.1) / (radius - off)
        count = min(3, int((stop - start) / step))
        for side, name in ((1, "shop"), (-1, "park")):
            r = radius + side * off - BAY_LONG ** 2 / (8 * radius)
            for n in range(count):
                angle = (start + stop) / 2 + (n - (count - 1) / 2) * step
                bays.append([round(mid[0] + r * math.cos(angle), 3), round(mid[1] - r * math.sin(angle), 3),
                             round(math.degrees(angle) + 180, 2) % 360, name])
        if count:
            for n in range(count + 1):
                angle = (start + stop) / 2 + (n - count / 2) * step
                marks.append(round(angle * radius, 4))
    circle["bay_marks"] = marks
    circle["bays"] = bays


def homes_record(out_rivers, out_ways, spawn):
    """The map's "homes" and the plots' "cells". The houseboat's berth: of the river's points, the
    one nearest the spawn whose place (moved HOUSEBOAT["in"] metres in from the right bank, as the
    river runs) is more than HOUSEBOAT["clear"] metres from every way's middle."""
    homes, cells = [], []
    for p in HOME_PLOTS:
        cells.append({"at": list(p["at"]), "block": p.get("block", HOME_PLOT_BLOCK)})
        homes.append({"id": p["id"], "home": p.get("home", "base:cottage"), "at": [p["at"][0] * CELL, p["at"][1] * CELL], "yaw": 0})
    hb = HOUSEBOAT
    river = next(r for r in out_rivers if r["name"] == hb["river"])
    run = river["run"]
    best = None
    for i in range(1, len(run) - 1):
        d = unit(sub(run[i + 1], run[i - 1]))
        side = right_of(d)
        at = add(run[i][:2], mul(side, river["width"] / 2.0 - hb["in"]))
        near = min(min(dist(at, q[:2]) for q in w["run"]) for w in out_ways)
        if near <= hb["clear"]:
            continue
        far = dist(at, (spawn[0], spawn[2]))
        if best is None or far < best[0]:
            yaw = math.degrees(math.atan2(d[0], d[1]))        # its front (+Z) along the flow
            best = (far, at, yaw)
    homes.append({"id": hb["id"], "vehicle": hb["vehicle"], "at": [round(best[1][0], 1), round(best[1][1], 1)],
                  "yaw": round(best[2], 1), "height": 0.0})
    return homes, cells
# The worked-out pit and the dirt track (the lore: "The dirt track is in a worked-out pit"; DEVLOG,
# Windows 84, Part 2 and Part 5 item 13; the PC's item 60). An earthwork as Iteration 239 reads it:
# one level cut 8 m into the land's middle height, a rounded oblong about 250 by 180 m, grassed over
# ("bare", so no tree or hedge stands on the track); a ramp no steeper than 1 in 8 brings the way in
# down its south face. On its floor an oval of dirt (kind "dirt_track", mods/base/ways/ways_look.json),
# its bends nearly as tight as a way may be (core/ways.gd and tools/check_ways.py: places 20 m or more
# apart, 20 degrees or less at each; 18 at a radius of 65 m keeps both after rounding); the way in leaves the country road row_3_1 at one of its places, 95 m south of the
# pit. The few things on the floor are a block scene with no streets of its own (tools/make_old_pit.py),
# on the square under the start line. The far view: the corners are NOT lowered here (a corner 100 m
# off would pull the land outside into a bowl); 8 m is not seen from far. tools/check_earth.py reads
# these, and any earthwork added to EARTHWORKS (item 57's Old Hole is the next).
OLD_PIT = {
    "name": "old_pit", "middle": (6000.0, 4565.0), "half": (125.0, 90.0), "round": 30.0, "corner_step": 15.0,
    "floor": 25.5, "face": 3.0, "color": "#617447", "face_color": "#6e5f49",
    "track": {"name": "old_pit_track", "half": 95.0, "radius": 65.0, "bend": 18.0, "side_step": 30.0, "lanes": 2, "speed": 12},
    "lane": {"name": "old_pit_lane", "from": (6050.0, 4750.0), "on": "row_3_1_east", "to_bend": 1, "ramp_top_z": 4735.0,
             "ramp_short": 14.0, "ramp_width": 12.0, "lanes": 2, "speed": 10},
    "block": {"at": [60, 46], "block": "base:old_pit_track"},
}
DIRT_TRACK = "dirt_track"
# The Old Hole, Stanehollow's quarry (DEVLOG, Windows 84, Part 2 and Part 5 item 9; the PC's item 57):
# an earthwork as Iteration 239 reads it. The rim is Ada's 13 places, clockwise from the north-west,
# with two places added on its own edges (so its shape is unchanged) where the benches narrow into
# the Leap. Each level's line is the rim brought in by an inset at each rim place, along the corner's
# bisector, so an inset changes smoothly along an edge: 0 at the Leap's two places, where every line
# runs with the rim and the face is one drop from the land into the water. "middle" and "floor" are
# those insets for the middle bench and the floor; the flooded floor is the floor brought in 20 m
# more (0 at the Leap) and cut off north of "wet_north"; the sump's hole is "hole" metres along the
# Leap from its north place and "hole_in" in from it. The four ramps are the haul road (from the
# yard's road end at x 7450 down the west face to the top bench by the mouth, back south to the
# middle bench, north into the dry floor, and a slip south into the water); the scree way up on
# foot is left out (35 degrees is not a ramp by tools/check_earth.py's 1 in 8). The station bench
# ("station": not read by core/earthworks.gd) is the top bench's north side, the metro's to use:
# level at 58.0, straight for 230 m, its mouth in the north-west face. The far view: each corner
# inside the rim is lowered towards the level it stands in, as far as the land then still stands
# at or over every level where that level is meant to be level, and "keep" metres over the top
# bench for "out" metres outside the rim (so the faces stay cut faces, not slopes).
OLD_HOLE = {
    "name": "stanehollow_quarry", "face": 3.0, "color": "#8b8780", "face_color": "#77736b",
    "rim": [(7470, 5300), (7560, 5270), (7680, 5265), (7790, 5290), (7840, 5370), (7845, 5480), (7845, 5575),
            (7845, 5600), (7815, 5700), (7794.0, 5713.6), (7730, 5755), (7610, 5760), (7510, 5720), (7465, 5610), (7455, 5450)],
    "middle": [40, 45, 45, 40, 6, 6, 6, 0, 0, 6, 28, 28, 28, 28, 28],
    "floor":  [70, 70, 70, 65, 12, 12, 12, 0, 0, 12, 56, 56, 56, 56, 56],
    "levels": {"top": 58.0, "middle": 46.0, "floor": 38.5, "wet": 33.0, "hole": 26.0},
    "wet_in": 20.0, "wet_north": 5500.0, "leap": (7, 8), "hole": (22.0, 82.0), "hole_in": 40.0,
    "water": {"name": "The Sump", "level": 37.0},
    "ramps": [
        {"width": 10.0, "run": [(7448.0, 5444.0, None), (7462.0, 5438.0, None), (7470.0, 5360.0, 58.0)]},      # the land's height at None, the slope even between the ends
        {"width": 10.0, "run": [(7484.0, 5350.0, 58.0), (7495.0, 5480.0, 46.0)]},
        {"width": 10.0, "run": [(7500.0, 5510.0, 46.0), (7545.0, 5450.0, 38.5)]},
        {"width": 10.0, "run": [(7600.0, 5470.0, 38.5), (7600.0, 5525.0, 33.0)]},
    ],
    "station": {"y": 58.0, "run": [[7555.0, 5290.0], [7785.0, 5305.0]], "mouth": [7480.0, 5300.0]},
    "keep": 5.0, "out": 20.0, "grid": 5.0,
}
STEP = 120.0               # places on a curve are about this far apart (20 to 150 is allowed)
DECK_STEP = 45.0            # ...and this far on a bridge
CLEAR = 6.5                 # a bridge's deck is this far above the road under it (5 is the least allowed)
# The bridge rule (DEVLOG, iteration 135, Part 3): a deck over water has its ends (abutments)
# 3.0 m or more above the water (B3), and over water 30 m or more across it is 4.5 m or more
# above it (B4); it climbs from its ends no steeper than 1 in 12 (B5). A way on the land is
# kept 2.0 m above water near it (B1), for the game's roll. A little over each, for rounding.
ABUTMENT = 3.2
CROWN = 4.8
CROWN_SPAN = 30.0
DECK_CLIMB = 12.0           # metres along for each metre up, at most
DRY = 2.3                   # a town's streets keep to land this far above the water (B1's 2.0 and the edges)
# The game rolls open country up and down by up to its "rough" (2.5 m, from Godot's own noise,
# so not known here), and a way on the land rolls with it: CLEAR's 1.5 m to spare can fall
# short. A crossing the game's ways tool measured short is listed here and gets the whole roll
# more (Windows 31: col_-3_1 over east_west was 4.9 m apart, the motorway 1.6 m above the map's
# own land there).
ROLL = 2.5
ROLLING = {("col_-3_1", "east_west")}   # (the way over, the way under)
RISE_FLAT, RISE_RUN = 40.0, 140.0     # a bridge is level this far each side of the crossing, then comes down over this far
# The ring of 1968's levels (item 244; the layout's `ring_line` stretches). A bank or levee is the land's
# corners within LEVEL_REACH of it raised to the stretch's height over the land, eased off over RING_EASE
# towards the land, the cut or the trestle. The cut goes down over RING_CUT_RAMP at each end, its places
# RING_CUT_STEP apart or less ("cut" in core/ways.gd, Iteration 184). The trestle is a deck level at
# PLAIN + its height (the docks and yards are at the plain), climbing from the land over VIADUCT_LEAD.
RING_EASE = 200.0
RING_CUT_RAMP = 150.0
RING_CUT_STEP = 50.0
VIADUCT_LEAD = 200.0        # (17 m from land at 5 m by the Meet is 144 m at 1 in 12: 120 m gave 1 in 10)
RING_MOST = 80.0            # the ring of 1968's places at most this far apart: its 600 m bends turn under 20 degrees at a place
RADIAL_INSIDE = {"lake_road": 450.0, "quarry_road": 60.0}   # how far inside the ring of 1968 each begins: Lake Road's junction has room for its inner ramps; the Sedge is just inside Quarry Road's
RADIAL_VIA = {"lake_road": [(4600.0, -3600.0), (7100.0, -3800.0)], "quarry_road": []}   # each one's bends: Lake Road's keep it 30 degrees or more off the rows (J7) and climb the reservoir hills' flank at 1 in 11, not 1 in 8
RADIAL_BEND = 300.0         # the radius of each of those bends (100 m places turn under 20 degrees on it)
RADIAL_END = {"lake_road": (7950.0, -4850.0), "quarry_road": (6350.0, 4300.0)}   # where each ends, on a country road: Lake Road at the corner its town's link meets (the town's own street end would put two arms 10 degrees apart, J7); Quarry Road on col_4_3 450 m short of that corner, which it could not reach both 30 degrees off the col (J7) and 60 m off the old pit (E2)
RING_RAMP_SHORT = 250.0     # where 350 m arms reach a river, a ring junction's ramps leave and join this far from the crossing (item 244: the east-west junction, between the 1950 edge and the Sedge)
RING_RAMP_RIVER = 120.0     # a ring junction's ramps may come this near a river's middle (40 m wide) where 200 m leaves none
RING_RAMP_LEAVES = math.radians(22.0) # steeper slip gore angle on the ring's junctions so each mouth fits within one ring stretch and straight ramp nose
MOTORWAY = {"kind": "motorway", "lanes": 6, "median": 4.0, "speed": 31, "rank": 3}
RAMP_LEAVES = math.radians(12.0)      # the angle at which a ramp leaves and joins
PLAT_SLIP_NOSE = 105.0      # the Plat's on slip runs at least its last this many metres onto the north-south motorway straight
                            # (item 638): a slip meeting at RAMP_LEAVES has its junction's ground reach some 80 to 95 m up it,
                            # drawn along the line of the slip's last stretch, and where the slip bent inside that reach its
                            # road was missing (tools/ramp_ends.gd)
# Item 647 (walaby, 2026-12-19, approving art/map/plan_east_end.svg draft 3): the east end of East-West, the
# diamond with col_6_2 cut down in a hurry to a T. Only the western exit and entrance are made, and each meets
# a single-lane roundabout at its top on the country road (walaby: "we need to start making highway ramps
# accessible from both lanes of traffic. why dont you start putting roundabouts at the top"), so both directions
# of the country road reach the way on and the way off can turn either way. 40 m across (131 ft), inside NCHRP
# Report 672's single-lane 105 to 150 ft; ROUNDABOUT_R is the lane's middle line. tools/plan_east_end.py draws it.
EAST_END = ("col_6_2", "east_west")
ROAD_STOP = ("row_3_1", "north_south")
ROAD_STOP_CENTRE = (327.35, 4750.0)
ROAD_STOP_TOP = 19.3
ROAD_STOP_LENGTHS = (91.0, 244.0, 375.0, 183.0)  # taper, slowing lane, joining lane and merge
ROAD_STOP_REACH = 230.0  # from the crossing to the land, leaving 147.5 m to come down from each ring
EAST_END_MOUTH = (9174.1, -348.4)   # a place of East-West's, where the ramps of item 647 left and joined it: kept a hard place
                                    # (item 660's ramps join elsewhere by name), as without it its places from x 4100 to the
                                    # east end move by 0.1 m
ROUNDABOUT_ICD = 40.0
ROUNDABOUT_R = ROUNDABOUT_ICD / 2 - 2.5
ROUNDABOUT_STEP = 9.0           # its line drawn a place every 9 m or less between its four hard places (north, west, south, east)
# Item 660 (walaby, 2026-12-20 10:05: the two roundabouts "Close, like Carmel"; his complaints of 2026-12-19: the
# ramps' angles and lengths, the land under them in humps and dips): the east end rebuilt to Indiana's ramp
# terminals (docs/ramps.md, the Indiana Design Manual, Chapter 48). The two rings stand EAST_END_APART apart
# on col_6_2, one each side of the motorway, level with the bridge's deck (Keystone Parkway's are under 88.4 m
# apart, ASPIRE, Fall 2010), on a filled shelf; the deck is level out to each ring's far place, then comes down
# over RISE_RUN. The exit leaves East-West's outer lane's edge in a parallel lane, a 300 ft taper and 800 ft
# beside it (48-4.01(02) and (04)), then climbs to the south ring; the entrance comes down from the north ring
# and runs beside the motorway 1,230 ft (Figure 48-4H, 70 mph motorway, 35 mph curve) and a 600 ft taper
# (48-4.02(02)). Neither shares a place with East-West: each names the place it joins (item 707, core/ways.gd).
# The climb is graded under the ramp (an earthwork's ramp sets its places' heights) at EAST_END_GRADE at most,
# level where it meets the ring and where it meets the motorway (48-5.04(01)).
EAST_END_APART = 130.0          # between the rings' centres: the nearest that leaves each end of the bridge a stretch of 20 m on the
                                # shelf, clear of the motorway's levelled land (EAST_END_CLEAR), that is not deck, so its parapets stop short
                                # of the ring (core/ways.gd fits a deck's rails over the whole stretch)
EAST_END_FLAT = EAST_END_APART / 2 + ROUNDABOUT_R     # the deck is level this far each side of the crossing: out to each ring's far place
EAST_END_LANE = 14.25           # a ramp's middle line off East-West's in its parallel lane: the outer lane's edge (12.5) and half a lane
EAST_END_NOSE = EAST_END_LANE   # ...and at its ends, where it is joined to the motorway: the middle of the lane beside the outer lane, never
                                # the outer lane's edge (the rail opens for a ramp 12.35 to 19.45 m out: core/ways.gd); the taper is not drawn
EAST_END_TAPER = 300 * 0.3048   # the exit's beginning taper (48-4.01(02))
EAST_END_DECEL = 800 * 0.3048   # its parallel lane beside the motorway (48-4.01(04))
EAST_END_ACCEL = 1230 * 0.3048  # the entrance's acceleration lane (Figure 48-4H)
EAST_END_MERGE = 600 * 0.3048   # its merge taper (48-4.02(02))
EAST_END_CURVE = 400.0          # each ramp's turn between the motorway and the ring, along the motorway, where it climbs (240 m left 140 m
                                # to climb 7 m past the motorway's levelled land: over 5%)
EAST_END_LANDING = 30.0         # level and straight into the ring's place
EAST_END_GRADE = 0.05           # the climb at its steepest, at most (5% up; 48-5.04(01))
EAST_END_FACE = 20.0            # the shelf's fill comes down to the land over this (smoothstep: 1 in 2 at its steepest for 7 m)
EAST_END_SHELF = ROUNDABOUT_ICD / 2 + 4.0             # ...and is level this far from a ring's centre
EAST_END_CLEAR = 27.0           # the climb's places carry heights this far or more off East-West's middle line, past the land it levels (core/ways.gd)
EAST_END_LIFT = 0.2             # ...the first this much over the land as the game makes it, which is not rolled there (EAST_END_BARE)
EAST_END_BARE = 17.0            # the land round each ramp's turn and climb and its ring is bare (core/earthworks.gd): no roll, no field
                                # or tree by rule, from this far off East-West's middle line (its places keep theirs). Rolled, the land
                                # under the turn's first places stood up to 2 m off the motorway's, and the road climbed 10% to meet it
                                # (Codex, measuring review/660)
EAST_END_STEP_Y = 0.5           # the fill under a climb, a level every this many metres up
EAST_END_SIDE = 7.0             # ...each level this far each side of the ramp's middle line (its paving and core/ways.gd's LEVEL), then down over EAST_END_FACE
EAST_END_INNER = 20.0           # ...and no fill nearer East-West's middle line than this: its places and paving keep their land
EAST_END_KEEP = 16.0            # a ramp's place in the parallel lane this far or more along from East-West's places (check_ways.py J7: 20 m apart)


def lake_road_junctions(ways):
    """The two failed northeast crossings on the drive to the Branches.

    Keep the existing approach points, bridges and slip junctions. Split
    through roads at the circle so there is no straight shortcut across it.
    """
    def approach(road, name, run, start):
        part = dict(road, name=name, run=run)
        if "slip_junctions" in road:
            indices = [i-start for i in road["slip_junctions"] if start <= i < start+len(run)]
            if indices:
                part["slip_junctions"] = indices
            else:
                del part["slip_junctions"]
        return part

    for label, at, names in [
            ("lake_fields", (4051.0, -3250.0), {"lake_road": "lake_road_east", "row_-2_2": "row_-2_2_east"}),
            ("lake_town", (7950.0, -4850.0), {"col_5_1": "col_5_1_south", "row_-3_2": None,
                                              "lake_town_link": None, "lake_road_east": None})]:
        # Keep at least 20 m between adjacent mouths without moving the
        # crossing. Open the tight angles over the last approach segment.
        count, bearing, mouths = ((16, -96, (3, 6, 11, 14)) if label == "lake_fields"
                                  else (15, -76, (0, 3, 6, 9, 12)))
        circle = []
        for k in range(count):
            a = math.radians(bearing - k * 360 / count)
            circle.append([round(at[0] + 18.6 * math.cos(a), 1), round(at[1] + 18.6 * math.sin(a), 1)])
        used = set()

        def mouth(point):
            target = min(mouths, key=lambda i: math.dist(circle[i], point[:2]))
            assert target not in used, (label, point)
            used.add(target)
            return circle[target]

        for name, continuation in names.items():
            road = next(w for w in ways if w["name"] == name)
            places = road["run"]
            i = places.index(list(at))
            if i == 0:
                places[0] = mouth(places[1])
            elif i == len(places)-1:
                places[-1] = mouth(places[-2])
            else:
                assert continuation and "cut" not in road
                head = places[:i] + [mouth(places[i-1])]
                tail = [mouth(places[i+1])] + places[i+1:]
                ways.append(approach(road, continuation, tail, i))
                ways[ways.index(road)] = approach(road, name, head, 0)
        assert len(used) == (4 if label == "lake_fields" else 5)
        ways.append({"name": "roundabout_" + label, "kind": "country", "run": circle,
                     "closed": True, "lanes": 1, "one_way": True, "speed": 7, "rank": 2, "look": "roundabout"})


def roundabout_places(centre, digits=1):
    """The four hard places of a roundabout's lane, due north, west, south and east of its centre, in the order
    traffic keeps right goes round them: against the clock seen from above (north is -z)."""
    cx, cz = centre
    r = ROUNDABOUT_R
    return [(round(cx, digits), round(cz - r, digits)), (round(cx - r, digits), round(cz, digits)), (round(cx, digits), round(cz + r, digits)), (round(cx + r, digits), round(cz, digits))]


def roundabout_run(centre, digits=1):
    """The lane's places, the four hard ones and ROUNDABOUT_STEP apart between them, on the true circle."""
    cx, cz = centre
    hard = roundabout_places(centre, digits)
    run = []
    for k in range(4):
        a0 = math.atan2(hard[k][1] - cz, hard[k][0] - cx)
        a1 = math.atan2(hard[(k + 1) % 4][1] - cz, hard[(k + 1) % 4][0] - cx)
        turn = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi        # a quarter, the short way
        parts = int(math.ceil(abs(turn) * ROUNDABOUT_R / ROUNDABOUT_STEP))
        run.append(list(hard[k]))
        for j in range(1, parts):
            a = a0 + turn * j / parts
            # To 0.1 m whatever `digits` is: the Road Stop's west ring has one 2 cm off a square's edge (x 250), which left a
            # stretch too short to keep its width.
            run.append([round(cx + ROUNDABOUT_R * math.cos(a), 1), round(cz + ROUNDABOUT_R * math.sin(a), 1)])
    return run
SLIP_MOUTHS_LIT = ("north_south_to_east_west_", "east_west_to_north_south_", "plat_to_north_south_", "north_south_to_plat_")   # item 638: the interchanges whose slip mouths face up (below)
PLAT_SLIP_RADIUS = 100.0    # ...and turns from the edge road onto it on one arc of this radius
DIAMONDS = (3, 5)           # the country lines (counted from the middle) that are joined to a motorway they cross
OWN_JUNCTIONS = {("col_-4_2", "east_west")}   # one more diamond (the way over, the way under): the robot works' own slips (item 320, tools/make_mrmc.py)
NO_JUNCTIONS = {("col_-5_1", "east_west")}    # a diamond line's crossing left with none: the prison is reached from the robot works' junction instead (item 350, tools/make_prison.py ROAD)
CIRCLE_WEST = 173.1         # where the west axis meets the circle (degrees from east, against the clock)
CIRCLE_PARKING = 2.4        # metres of parking bays each side of the circle's two lanes, park side and shop side (item 285; core/ways.gd "parking")
PLAT_DIAGONAL = 5           # corners an avenue runs through after leaving the circle
GREENS = {"V": "base:avenue_square", "W": "base:circle_green", "N": "base:circle_monument"}     # block scenes by tools/make_green_blocks.py
PLAT = {                    # the city inside the ring, tonight: 100 squares round the circle (DEVLOG, Windows 15)
    "origin": [-7, -9],
    "rows": [
        ".TTSThhTh.",       # h: Ditch Walk's public buildings, east of the Statehouse Quarter (item 277)
        "k.TSMMST.J",       # k: Clerks' Rows, the terraces between the Statehouse and the west ditch (item 277)
        "kK.FMMF.TT",
        "SkF.OF.FTS",       # F: the Circle's stone fronts, on its two listed quarters, north-east and south-west, and a block down each avenue (item 277)
        "kqqc..FMST",       # c: the Megacorp tower, by the circle (item 271); q: Statehouse Square's stone halls (item 277)
        "kqqF..bMST",       # the towers keep only the two quarters the lore gives them: north-west (Megacorp's) and south-east; b: Open City Bank (item 324)
        "DCF.FO.FAT",
        "TT.FMMB.ET",
        "G.TSPPST.I",
        ".GITLTGIG.",
    ],
    "legend": {"T": "base:terrace", "S": "base:shops", "M": "base:offices", "O": "base:towers", "G": "base:warehouses",
               "I": "base:works", "P": "base:park", "B": "base:block_one", "D": "base:depot", "C": "base:town_hall",
               "K": "base:police_station", "A": "base:hospital", "E": "base:fire_station", "L": "base:school",
               "J": "base:filling_station", "c": "base:megacorp_tower", "b": "base:bank",
               # the old city in its quarry stone (item 277; tools/make_old_city.py, art/old_city.py)
               "F": "base:circle_fronts", "q": "base:statehouse_square", "k": "base:clerks_rows", "h": "base:ditch_walk"},
    "seed": 11,                                 # one draw of randrange(4) a listed square, rows north to south
    "turns": {(-6, -7): 3, (-6, -3): 3, (1, -3): 1, (1, -2): 0, (-3, 0): 2, (2, -8): 3, (-1, -4): 2},     # K, C, A, E, L, J, b (the bank faces the avenue off the Circle, north): set after the draws
    "main_roads": [
        {"run": [[-7, -9], [3, -9], [3, 1], [-7, 1], [-7, -9]], "speed": 12},       # the edge: the corner squares are not listed
        {"run": [[-2, -9], [-2, -5]], "speed": 11}, {"run": [[-2, -3], [-2, 1]], "speed": 11},
        {"run": [[-7, -4], [-3, -4]], "speed": 11}, {"run": [[-1, -4], [3, -4]], "speed": 11},
    ],
    # Capital street playtest (527), on the offices' south pavement facing the Circle.
    "spawn": (-200.0, -559.0),
    "spawn_yaw": 180.0,
    # Where the houseboat's berth is looked for from: the spawn as it was before item 314, so that
    # moving the spawn does not move the boat.
    "houseboat_from": (-200.0, -559.0),
    # where each slip leaves or joins the motorway, and its corner. The on slip joined at z = -450 until
    # Windows 21: that is under the east bridge, so it joins 110 m north of it now.
    "slips": {"off_z": -1200.0, "off_corner": [3, -8], "on_z": -560.0, "on_corner": [3, -7]},
}
# The two bridges over the motorways and the half diamond on the far side of each (Windows 15,
# part 6; DEVLOG, Windows 21). A bridge is a way of its own along a line of corners, from the
# plat's last corner to the far side's first, along the plat's axis carried on. Its deck is
# level "flat" metres each side of the crossing, then comes down at "grade" (None: to the
# land, at the deck's end, "reach" from the crossing); a deck end above the land stands on a
# bank. The half diamond is on the far side's carriageway (traffic keeps right, so the one
# with the far side on its right): an off ramp leaves it "off" metres before the crossing and
# comes to the bridge road at "meet" metres from the plat's corner, and an on ramp sets off
# from there and joins it "on" metres after the crossing.
BRIDGES = [
    {"name": "east_bridge", "from": [3, -4], "to": [7, -4], "over": "north_south", "flat": 20.0, "reach": 130.0, "grade": None,
     "meet": 320.0, "off": 150.0, "on": 220.0, "tilt": 35.0, "ramps": ("north_south_to_east_side_1", "east_side_to_north_south_1")},
    {"name": "south_bridge", "from": [-2, 1], "to": [-2, 5], "over": "east_west", "flat": 20.0, "reach": 120.0, "grade": 0.0125,
     "meet": 310.0, "off": 360.0, "on": 190.0, "tilt": 35.0, "ramps": ("east_west_to_south_side_1", "south_side_to_east_west_1")},
]
EAST = {                    # the east side, over the east bridge (DEVLOG, Windows 21)
    # Squares [7..14, -9..-1]. Its west edge (x = 650) is 230 m from the north-south motorway and
    # 80 m from the half diamond; its south edge (z = -50) 200 m from the east-west motorway's
    # cutting. Works and warehouses by the motorways, offices and shops along the axis, terraces
    # and houses out to the east.
    "origin": [7, -9],
    "rows": [
        "GGITTHHU",         # j = -9
        "GIISTHHU",
        "RRSSTTHH",
        "MMSPPTHU",
        "JMSPPSTH",         # j = -5: the filling station where the bridge comes in
        "MMSSLSTH",         # j = -4: south of the axis; a school at [11, -4]
        "GrSMMSTU",         # r: Mega Mart, by the north-south motorway (item 271)
        "GGISTTHU",
        "IIGGTTHH",         # j = -1, above the cutting
    ],
    "legend": {"G": "base:warehouses", "I": "base:works", "T": "base:terrace", "H": "base:houses", "U": "base:bungalows",
               "S": "base:shops", "R": "base:retail", "M": "base:offices", "P": "base:park", "J": "base:filling_station",
               "L": "base:school", "r": "base:mega_mart"},
    "seed": 13,
    "turns": {(7, -5): 0, (11, -4): 2, (8, -3): 1},     # the filling station and the school face the axis; Mega Mart's car park faces west, to the motorway
    "main_roads": [
        {"run": [[7, -9], [15, -9], [15, 0], [7, 0], [7, -9]], "speed": 12},     # its edge
        {"run": [[7, -4], [15, -4]], "speed": 11},                               # the plat's east axis carried on over the bridge
        {"run": [[11, -9], [11, 0]], "speed": 11},                               # a cross road
    ],
}
SOUTH = {                   # the south side, over the south bridge (DEVLOG, Windows 21)
    # Squares [-6..2, 5..9]. Its north edge (z = 450) is 250 m from the cutting's motorway and 90 m
    # from the half diamond; its east edge (x = 250) 140 m from the north-south motorway; its west
    # edge (x = -650) a square back from the main river's bed. The land falls from 8 m in the
    # east to 2 m by the river. Shops along the axis, terraces and houses on the slope, a park
    # and a green by the water, warehouses and works by the interchange.
    "origin": [-6, 5],
    "rows": [
        "PTTSSTTGG",        # j = 5
        "PTHSSHTGI",
        "PHHSRHTII",
        "PHUSLUHTT",        # j = 8: a school on the axis
        "QHUUHUHHT",        # j = 9: the green by the river
    ],
    "legend": {"P": "base:park", "T": "base:terrace", "S": "base:shops", "G": "base:warehouses", "H": "base:houses",
               "I": "base:works", "R": "base:retail", "U": "base:bungalows", "L": "base:school", "Q": "base:village_green"},
    "seed": 14,
    "turns": {(-2, 8): 1},                      # the school faces the axis (its west side)
    "main_roads": [
        {"run": [[-6, 5], [3, 5], [3, 10], [-6, 10], [-6, 5]], "speed": 12},     # its edge
        {"run": [[-2, 5], [-2, 10]], "speed": 11},                               # the plat's south axis carried on over the bridge
        {"run": [[-6, 7], [3, 7]], "speed": 11},                                 # a cross road
    ],
}
WEST = {                    # over the main river to the west (Windows 15, part 8, third; DEVLOG, Windows 32)
    # Squares [-22..-13, -12..0], west of the main river and short of its bank: every corner of a
    # listed square is 180 m or more from the river's middle (the levees stand nearer, LEVEE), and
    # the east edge steps back with the river, which runs from the north-west to the south-east.
    # The rail era's district: X docks along the bank, facing the water (3, east), warehouses and
    # works behind them, a depot (the rail yard) at [-17, -7], then shops, terraces and houses out
    # to the west. Its south row's corners are 220 m from the east-west motorway; the ring is
    # 1.5 km off. Reached over the two street bridges (WEST_BRIDGES); nothing else leads to it.
    "origin": [-22, -12],
    "rows": [
        "TTHGGX....",       # j = -12
        "TTHGIX....",
        "HTTGIGX...",
        "HTSGIGX...",
        "HTSSGIGX..",       # j = -8: the north bridge comes in at [-14, -8]
        "HHTSGDGX..",       # j = -7: the depot
        "UHTSSGIGX.",
        "UHTSSGGGX.",
        "UHTSLSGGG.",       # j = -4: south of the axis; the south bridge comes in at [-13, -4]
        "UHTTSSGIGX",
        "PHHTSSGIGX",
        "PHHTTSGGIG",
        "UHHTTSGIGG",       # j = 0
    ],
    "legend": {"T": "base:terrace", "H": "base:houses", "U": "base:bungalows", "S": "base:shops", "G": "base:warehouses",
               "I": "base:works", "D": "base:depot", "X": "base:docks", "L": "base:school", "P": "base:park"},
    "seed": 15,
    "turns": {(-18, -4): 2},                    # the school faces the axis; the docks face the river (below)
    "face_river": "X",
    "main_roads": [
        {"run": [[-13, -4], [-22, -4]], "speed": 11},        # the plat's west axis carried on over the south bridge
        {"run": [[-18, -12], [-18, 1]], "speed": 11},        # a cross road
    ],
}
# The two street bridges over the main river (and over the canal, CANAL), each a way of its own
# along a line of corners from the plat's west edge to the west side's first corner. The deck
# rule makes each water span a bridge (40 m of deck past the water each end), as for the mill
# town's; the river and the canal are two spans with the levee between them.
WEST_BRIDGES = [
    {"name": "west_bridge", "from": [-7, -4], "to": [-13, -4]},         # the plat's west axis, z = -450
    {"name": "north_west_bridge", "from": [-7, -8], "to": [-14, -8]},   # z = -850, south of the old highway
]
# The canal (layout "places": "a walk beside still water, down the west side of the plat"): a line
# of corners lowered to "bed", 100 m west of the plat's edge road, from the river at its south end
# up to z = -950 and back west to the river along it. Its bed is shallow (still water, 1 m) so
# that the water starts 78 m from the edge road's corners and the street bridges' decks begin
# clear of their junctions there (the deck rule wants 20 m).
CANAL = {"name": "canal", "bed": -1.0, "corners": [[-8, j] for j in range(0, -10, -1)] + [[-9, -9], [-10, -9], [-11, -9]]}
# The levees: inside the ring, along the main river where the city stands (z from -1350 to 50), the
# corners just beyond its bed ("reach" from its middle) are raised to "height", unless a block or
# a main road stands on that corner or a motorway levelled it. Where the canal meets the river the
# canal wins: the levee is open there.
LEVEE = {"river": "main", "height": 5.0, "reach": 175.0, "z": [-1350.0, 50.0]}
NORTH = {                   # the north side: the plat grown north to the ring (Windows 15, part 8, first; DEVLOG, Windows 20)
    # Squares [-7..2, -31..-10], the plat's ten columns carried north. Its last corner line,
    # j = -31 (z = -3150), is the last one more than 120 m from the ring's middle line
    # (168 m at x = -750); the north-south motorway is 178 m or more east of its east edge
    # (x = 250) and the old highway leaves the plat's north-west corner westwards, so
    # nothing crosses it. Rows north to south, the plat's letters and these: H houses,
    # U bungalows, Y estate, Z sports ground, Q village green, R retail.
    "origin": [-7, -31],
    "rows": [
        "UUHHPPHHUU",       # j = -31, along the ring
        "UYHHPPHHYU",
        "HYHUHHUHYH",
        "HHUUZZUUHH",
        "UHHULLUHHU",       # j = -27: a school either side of the north axis
        "HHYHHHHYHH",
        "HUYHSJHYUH",       # j = -25: a filling station on the north axis
        "UUHHSSHHUU",
        "YYHUQQUHYY",       # j = -23: the village green
        "HHUUQQUUHH",
        "HHYHSSHYHH",
        "UHHUSRUHHU",       # j = -20: shops on the cross road
        "HHUULLUUHH",       # j = -19: the second pair of schools
        "HYHHPPHHYH",
        "HYHUPPUHYH",
        "UHHHZZHHHU",
        "HHUYHHYUHH",
        "TTHHSSHHTT",       # j = -14: terraces and shops, the plat's edge coming north
        "TSHHSSHHST",
        "TTSTSSTSTT",
        "STTSRRSTTS",
        "TSTSSSSTST",       # j = -10, across the street from the plat's north row
    ],
    "legend": {"H": "base:houses", "U": "base:bungalows", "Y": "base:estate", "Z": "base:sports_ground",
               "Q": "base:village_green", "R": "base:retail"},
    "seed": 12,                                 # its own draws, so the plat's turns do not move
    "turns": {(-2, -25): 1,                     # the filling station faces the north axis (its west side); turns as the plat's: 1 west, 3 east
              (-3, -27): 3, (-2, -27): 1, (-3, -19): 3, (-2, -19): 1},     # each school faces the axis between the pair
    "main_roads": [
        {"run": [[-7, -9], [-7, -31], [3, -31], [3, -9]], "speed": 12},        # its edge, joined to the plat's
        {"run": [[-2, -9], [-2, -31]], "speed": 11},                           # the north axis: the plat's carried on
        {"run": [[-7, -20], [3, -20]], "speed": 11},                           # the cross road
    ],
}
NORTH_EAST = {              # out to the ring: the last era's wide lots and curved streets (Windows 15, part 8, fourth; DEVLOG, Windows 47)
    # Squares [7..18, -31..-10], east of the north-south motorway (its west edge, x = 650, is 190 m
    # or more from it) and north of the east side, whose north edge road it shares (j = -9). Its
    # north edge is the ring's frontage by the rule of Windows 15 part 6 ("stop"): it steps down
    # with the ring, each column's top square the last whose corners are all more than 120 m from
    # the ring's middle line, and nothing runs on towards it. The motorway era's lots: retail,
    # estates, sports grounds, a filling station on the crescent, warehouses and works along the
    # motorway, bungalows and houses between. "." on the crescent's squares (CRESCENT) and
    # beyond the frontage. Rows north to south, columns west to east.
    "origin": [7, -31],
    "rows": [
        "UU..........",     # j = -31
        "UYYY........",     # j = -30: the crescent comes to the frontage at [11, -30]
        "GYYU..YY....",
        "GUUHH..YRR..",
        "GHUUZZ.JRRYY",     # j = -27: a filling station on the crescent
        "GUHHZZ..RRYY",
        "IUHULLR.SSUY",     # j = -25: a school pair
        "IHYULLR..SUY",
        "GHYUPPP..RUY",
        "GUHYPPPR.RHU",
        "GUHYHHUR.RHU",
        "IYYUHHUJ.SHH",     # j = -20: a filling station on the crescent
        "IYYUSSSR.RUH",
        "GHUHSRRR.ZZU",
        "GHUHUYY..ZZU",
        "GUHUYYH..LLH",     # j = -16: a school pair east of the crescent
        "IUHUHYU.RQQU",
        "IHUUYH..RQQH",
        "GHUUYH.RRUHH",
        "GGHHU..JRHUH",     # j = -12: a filling station on the crescent
        "GGSS..RRSSHU",
        "GISS..RRSSTU",     # j = -10, across the east side's north edge road
    ],
    "legend": {"U": "base:bungalows", "Y": "base:estate", "G": "base:warehouses", "I": "base:works", "H": "base:houses",
               "Z": "base:sports_ground", "R": "base:retail", "J": "base:filling_station", "L": "base:school",
               "P": "base:park", "S": "base:shops", "Q": "base:village_green", "T": "base:terrace"},
    "seed": 16,                                 # its own draws, so no other part's turns move
    "turns": {(14, -27): 1, (14, -20): 3, (14, -12): 1},     # the filling stations face the crescent
    "main_roads": [
        # its edge: up beside the motorway, along the frontage step by step, down the east side to the east side's edge
        {"run": [[7, -9], [7, -31], [9, -31], [9, -30], [13, -30], [13, -29], [15, -29], [15, -28], [17, -28], [17, -27],
                 [19, -27], [19, -9], [15, -9]], "speed": 12},
    ],
}
# The crescent (Windows 15, part 8, fourth: "curved streets ... as ways with blocks beside them"):
# one circular arc, a way of its own, from the east side's cross road where it meets that side's
# north edge (corner [11, -9]) to the frontage road (corner [11, -30]). It leaves heading north-east
# and arrives heading north-west, so it meets the streets at each end 45 degrees from every one of
# them (J7 wants 30), and turns 90 degrees in 2.3 km (R 1485 m, its bulge 435 m east). Between its
# ends it meets no street: every square it passes through, or passes within "clear" metres of, is
# not listed (NORTH_EAST's "."), so the blocks stand beside it with their own streets round them.
# Item 282 (walaby's photo of a suburban crossroads): the avenues past the old centre wear the
# suburbs' look (mods/base/ways/ways_look.json "avenue_suburb": a verge, wooden utility poles with
# their wires, cobra-head lamps). The four diagonals take it only past SUBURB_BEYOND m from the
# circle's middle (core/districts.gd own_look()); the crescent and the bridges' avenues all along.
SUBURB = "avenue_suburb"
SUBURB_BEYOND = 320.0
CRESCENT = {"name": "crescent", "from": [11, -9], "to": [11, -30], "leaves": -45.0, "clear": 10.0,
            "props": {"kind": "avenue", "lanes": 2, "speed": 13, "rank": 2, "look": SUBURB}}


def arc_between(a, b, head_deg, step=10.0):
    """A circular arc from point a, leaving at head_deg (0 east, 90 south: x east, z south), to point b."""
    t = (math.cos(math.radians(head_deg)), math.sin(math.radians(head_deg)))
    ch = (b[0] - a[0], b[1] - a[1])
    length = math.hypot(*ch)
    ang = math.atan2(t[0] * ch[1] - t[1] * ch[0], t[0] * ch[0] + t[1] * ch[1])     # from the heading to the chord
    radius = length / (2 * math.sin(abs(ang)))
    side = 1 if ang > 0 else -1
    mid = (a[0] - t[1] * side * radius, a[1] + t[0] * side * radius)
    a0 = math.atan2(a[1] - mid[1], a[0] - mid[0])
    k = max(2, int(math.ceil(abs(2 * ang) * radius / step)))
    pts = [(mid[0] + radius * math.cos(a0 + 2 * ang * n / k), mid[1] + radius * math.sin(a0 + 2 * ang * n / k)) for n in range(k + 1)]
    pts[0], pts[-1] = tuple(a), tuple(b)
    return pts


def crescent_squares(spec):
    """Every square the crescent passes through, or passes within its "clear" metres of (but not at
    its two end corners, where it meets the streets)."""
    A = ((spec["from"][0] - 0.5) * CELL, (spec["from"][1] - 0.5) * CELL)
    B = ((spec["to"][0] - 0.5) * CELL, (spec["to"][1] - 0.5) * CELL)
    pts = arc_between(A, B, spec["leaves"], 2.0)
    out, s = set(), 0.0
    total = sum(dist(p, q) for p, q in zip(pts, pts[1:]))
    for p, q in zip(pts, pts[1:]):
        s += dist(p, q)
        if s < 3.0 or s > total - 3.0:
            continue
        d = unit(sub(q, p))
        for o in ([0.0] if (s < 25.0 or s > total - 25.0) else [-spec["clear"], 0.0, spec["clear"]]):
            x, z = p[0] - d[1] * o, p[1] + d[0] * o
            out.add((math.floor(x / CELL + 0.5), math.floor(z / CELL + 0.5)))
    return out


# The open country's fields, hedges and woods, by rule (Ada's design, DEVLOG "Windows 28", part 2).
# These are the keys that join "country" when the Mac's reader is in (part 6, step 3: one line,
# country.update(COUNTRY_RULES)); until then they are kept under "region_rules"."scatter", which
# nothing reads. tools/check_scatter.py holds the arithmetic and checks them.
# The crops of the country round Oxgate (NOW.md item 553, point 7; walaby, 2026-12-15: "Yes, fields"), the first of six
# steps against the checkerboard (staging/gemini_desktop/reply_3.md, Job 2): the same fields, in four muted colours of
# a Midwest high summer, by their share of the land, where the country's own four are two greens and two tans a
# quarter each. The game has no seasons, so one is chosen: high summer, when its trees are in leaf.
# {colour: parts in 25}: field corn 48 in 100, soybeans 36, winter wheat cut to straw 12, hay 4.
# The box is two sections of 16 squares each way, on the fields' own lines (every 4 squares), so no field is cut.
OXGATE_CROP_PARTS = {"#48663e": 12, "#5f7d49": 9, "#b59e68": 3, "#73845c": 1}
OXGATE_COUNTRY = [[-80, 60, -49, 91]]
OXGATE_CROPS = [{"squares": OXGATE_COUNTRY, "colors": [c for c, n in OXGATE_CROP_PARTS.items() for _ in range(n)]}]
# Item 556 (walaby, 2026-12-15: "Yes, ask the Mac"): inside the box the fields are long rectangles, not 200 m squares
# (staging/gemini_desktop/reply_3.md, Job 2). Each section of "every" squares (from the box's corner) takes one of the
# "layouts" by hash, turned or mirrored by hash (core/square.gd, land_at). A layout is its fields, [x, y, w, h] in
# squares across the section; a square in none is rough ground. Each is by area 112 to 128 in 256 in fields of 4 by 8
# and larger, 80 to 96 in 4 by 4 and 2 by 4, 48 rough; in each 8 by 8 quarter the 2 by 4 fields lie the same way.
OXGATE_LAYOUTS = [
    [[0, 0, 12, 4], [12, 0, 4, 8], [4, 4, 8, 4], [0, 4, 4, 4], [12, 8, 4, 2], [12, 10, 4, 2], [12, 12, 4, 2], [12, 14, 4, 2],
     [8, 8, 4, 4], [8, 12, 4, 4], [0, 8, 4, 4]],
    [[0, 0, 8, 8], [0, 8, 8, 4], [8, 0, 4, 4], [12, 0, 4, 4], [8, 4, 2, 4], [10, 4, 2, 4], [12, 4, 2, 4], [14, 4, 2, 4],
     [12, 8, 4, 8], [8, 8, 4, 4]],
    [[0, 0, 4, 12], [4, 0, 8, 8], [12, 0, 4, 2], [12, 2, 4, 2], [12, 4, 4, 2], [12, 6, 4, 2], [4, 8, 4, 4], [8, 8, 4, 4],
     [12, 8, 4, 4], [0, 12, 4, 4]]]


def field_turned(layout, turn, every=16):
    """A field layout turned as core/square.gd turns one by hash: 4 swaps x and y, then 1 mirrors x and 2 mirrors y."""
    out = []
    for x, y, w, h in layout:
        if turn & 4:
            x, y, w, h = y, x, h, w
        out.append([every - x - w if turn & 1 else x, every - y - h if turn & 2 else y, w, h])
    return out


# NAM-90: Oxgate has built on 586 of the box's 1,024 squares, and what was left of the layouts the hash had picked was
# 35 in 100 large and 29 rough, with a field of one square and 2 by 4 fields lying across each other. The same three
# layouts, in seven places so that each of the box's four sections meets one of its own (the hash lands on 5, 1, 3 and
# 6): the north-west and south-east sections as they were, the south-west and north-east chosen by trying every layout
# and turn against what is still open. Building on more of the box can put it out again: tools/check_scatter.py says.
OXGATE_FIELDS = [{"squares": OXGATE_COUNTRY, "every": 16, "layouts": [
    OXGATE_LAYOUTS[0], field_turned(OXGATE_LAYOUTS[1], 3), OXGATE_LAYOUTS[2], field_turned(OXGATE_LAYOUTS[2], 7), OXGATE_LAYOUTS[1],
    OXGATE_LAYOUTS[2], OXGATE_LAYOUTS[2]]}]
# The field lines there (walaby, 2026-12-15: "Yes, fencerows"): the country's rule stands hedges below 24 m and
# dry-stone walls above, and this ground is above, so the prairie had dry-stone walls. Here a line is a farm's wire
# fence in 20 m runs (mods/base/street/fencerow.json), whatever the height. Fewer of them: most fences came out when
# the stock went (staging/gemini_desktop/reply_2.md, the farmland table), so 35 lines in 100 where the walls had 70,
# and one run in seven is down, which is how a tractor gets in: no gate. A run is 20 m, so it keeps 12 m from a way.
OXGATE_FENCEROWS = {"squares": OXGATE_COUNTRY, "thing": "base:fencerow", "every": 20.0, "share": 0.35, "holes": 0.15, "gate": {},
                    "where": {"ways": [12, 12], "water": [0.5, 0.5]}}
TREES = ["models/tree_oak.glb", "models/tree_poplar.glb", {"model": "models/tree_pine.glb", "leaves": ["#27503a", "#2f5a40"]}]
COUNTRY_RULES = {
    "paint_reach": 50,
    "seed": 5,
    "patches": {
        "wood":   {"seed": 1, "every": 600, "chance": 0.5,  "across": [220, 420], "lobes": 3, "edge": 30},
        "forest": {"seed": 2, "every": 500, "chance": 0.75, "across": [300, 500], "lobes": 3, "edge": 40},
    },
    "scatter": [
        {"kind": "land", "name": "forest", "seed": 5, "where": {"patch": "forest", "height": [40, 50]}, "colors": ["#3f5136"]},
        {"kind": "land", "name": "wood",   "seed": 6, "where": {"patch": "wood", "height": [3, 5, 45, 55]}, "colors": ["#4d6b3c"]},
        {"kind": "land", "name": "meadow", "seed": 7, "where": {"height": [0.3, 0.3, 5, 7]}, "colors": ["#5d7a3e", "#667f42"]},
        {"kind": "land", "name": "field",  "seed": 3, "plot": 2, "join": 0.3, "share": 0.8,
         "where": {"height": [5, 7, 40, 45]}, "colors": ["#6b7a45", "#8a8a4a", "#59693d", "#9a8c55"],
         "colors_within": OXGATE_CROPS, "fields_within": OXGATE_FIELDS},
        {"kind": "land", "name": "moor",   "seed": 8, "where": {"height": [55, 65]}, "colors": ["#6f6e4a"]},

        {"kind": "hedge", "seed": 4, "thing": "base:hedge", "every": 5.0, "share": 0.7, "lands": ["field", "meadow"],
         "gate": {"thing": "base:field_gate", "chance": 0.5}, "holes": 0.06,
         "where": {"ways": [2, 2], "water": [0.5, 0.5], "height": [-1000, -1000, 22, 26]},
         "within": [OXGATE_FENCEROWS]},
        # Item 348: up the slopes the field lines are dry-stone walls (Windows 86's), not hedges: the same share
        # and lands (its own seed, so its own lines); the height bands meet at 24 m, so a piece is one or the other.
        {"kind": "hedge", "seed": 9, "thing": "base:dry_wall", "every": 5.0, "share": 0.7, "lands": ["field", "meadow"],
         "gate": {"thing": "base:dry_wall_gateposts", "chance": 0.4}, "holes": 0.04,
         "where": {"ways": [2, 2], "water": [0.5, 0.5], "height": [22, 26, 1000, 1000]},
         "within": [{"squares": OXGATE_COUNTRY, "share": 0.0},      # (no dry-stone walls on the prairie: the entry above fences it)
                    # the west end of Main Street's bridge: Main is a country road there that wears a main street's pavements, and a wall 2 m off its
                    # lanes stood across the north footway. 10 m off them in this square alone (tools/oxgate_gorge.gd G27).
                    {"squares": [[-84, 79, -84, 79]], "where": {"ways": [10, 10], "water": [0.5, 0.5], "height": [22, 26, 1000, 1000]}}]},

        {"kind": "tree", "seed": 11, "count": 60, "area": [-50, -50, 50, 50], "gap": 4.5, "height": [7, 13], "models": TREES,
         "where": {"patch": "wood", "height": [3, 5, 45, 55], "ways": [6, 15], "water": [0.5, 1.5]}},
        {"kind": "tree", "seed": 12, "count": 70, "area": [-50, -50, 50, 50], "gap": 4.2, "height": [10, 15],
         "models": [{"model": "models/tree_pine.glb", "leaves": ["#22452f", "#274c33", "#1f3f2c"]}],
         "where": {"patch": "forest", "height": [40, 50], "ways": [8, 20]}},
        {"kind": "tree", "seed": 13, "count": 2, "area": [-50, -50, 50, 50], "gap": 20, "height": [7, 12],
         "lands": ["field", "rough", "meadow"], "where": {"ways": [6, 12], "water": [0.5, 1.5]}},
        {"kind": "tree", "seed": 14, "count": 3, "area": [-50, -50, 50, 50], "gap": 14, "height": [3, 5.5],
         "lands": ["moor"], "models": [{"model": "models/tree_pine.glb", "leaves": ["#3a5238", "#44583a"], "width": 1.3}],
         "where": {"ways": [6, 12]}},
        {"kind": "thing", "seed": 15, "things": ["base:rock_a", "base:rock_b", "base:rock_c"], "count": 3,
         "area": [-50, -50, 50, 50], "gap": 6, "lands": ["moor"], "where": {"ways": [5, 10]}},
        {"kind": "thing", "seed": 16, "things": ["base:reeds"], "count": 12, "tries": 120,
         "area": [-50, -50, 50, 50], "gap": 2, "water": [-0.3, 0.6]},
    ],
}


# Item 348: the map sections (tools/map_sections.json) whose open country has its land by rule so far. One is
# added when its section is done (CLAUDE.md, the map's lane: one section at a time); the rest stay plain green.
LAND_SECTIONS = ["country_south_west", "country_north_west", "country_north_east"]


def lands_within():
    """{"in": the boxes of LAND_SECTIONS, "out": the boxes of every section listed before the first of them
    (they claim their squares first, as map_sections.json says)}."""
    secs = json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["sections"]
    names = [s["name"] for s in secs]
    first = min(names.index(n) for n in LAND_SECTIONS)
    return {"sections": list(LAND_SECTIONS),
            "in": [b for s in secs if s["name"] in LAND_SECTIONS for b in s["squares"]],
            "out": [b for s in secs[:first] for b in s["squares"]]}


# Item 384 (Windows 207, Part 1, CR3 and CR4): the corner radii's roll-out gate, by section. One box for each
# box of map_sections.json's sections that have squares, in their order, [i0, j0, i1, j1, on]; a junction whose
# middle lies in a box that is off has square corners whatever its looks' corner_radius (core/junctions.gd,
# _corners_on). A section is on when its "done" holds CORNERS_ITEM, and one more may be: CORNERS_IN_HAND, the
# section a session is rounding now. When every section is done the key goes (tools/check_ways_look.py, J7 (c)).
CORNERS_ITEM = "384"
CORNERS_IN_HAND = ""


def corners_gate():
    secs = json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["sections"]
    return {"corners": [list(b) + [1 if CORNERS_ITEM in s.get("done", {}) or s["name"] == CORNERS_IN_HAND else 0]
                        for s in secs for b in s.get("squares", [])],
            # Oxgate: the north mile road, Water Street and Bottom Road. Inclusive corner keys, surface winding only.
            "face_up": [[-78, 64, -69, 64], [-80, 88, -80, 97], [-80, 96, -77, 96]]}


# --- geometry ----------------------------------------------------------------------------

def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
def unit(a):
    n = math.hypot(a[0], a[1])
    return (a[0] / n, a[1] / n)
def right_of(d):
    """The right-hand side of somebody going along d (x east, z south, seen from above)."""
    return (-d[1], d[0])
def turned(d, angle):
    """d turned to the right by angle."""
    r = right_of(d)
    return (d[0] * math.cos(angle) + r[0] * math.sin(angle), d[1] * math.cos(angle) + r[1] * math.sin(angle))
def damhead_ridge(x, z):
    """A high back to the north shore. Stop short of the rim and the three country roads."""
    if not (4850 < x < 7850 and -7950 < z < -6650):
        return 0.0
    # The crest bends inland at the saddle. The eastern spur faces Upper Street.
    crest = -7300 + 95 * math.sin((x - 6000) / 300)
    across = smooth(-7950, crest, z) * (1 - smooth(crest, -6650, z))
    along = smooth(4850, 5650, x) * (1 - smooth(7090, 7850, x))
    west = 64 * math.exp(-((x - 5630) / 365) ** 2)
    east = 105 * math.exp(-((x - 6940) / 440) ** 2)
    return (71 + west + east) * across * along


def damhead_spurs(x, z):
    """Two shoulders above the north shore, split by a cleft below the saddle."""
    if not (5750 < x < 7350 and -7450 < z < -6550):
        return 0.0
    t = smooth(-7450, -6950, z)
    west = 113 * math.exp(-((x - 6160 + 65 * t) / 206) ** 2)
    east = 151 * math.exp(-((x - 6990 + 245 * t) / 249) ** 2)
    outline = smooth(5750, 5950, x) * (1 - smooth(7090, 7350, x))
    toe = -6670 + 35 * math.cos((x - 6730) / 120)
    return (west + east) * outline * t * (1 - smooth(toe - 218, toe + 78, z))


def smooth(a, b, v):
    t = min(1.0, max(0.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Curve:
    """A line of points, asked by how far along it (metres)."""
    def __init__(self, pts, closed=False):
        self.closed = closed
        self.p = list(pts) + ([pts[0]] if closed else [])
        self.s = [0.0]
        for n in range(1, len(self.p)):
            self.s.append(self.s[-1] + dist(self.p[n - 1], self.p[n]))
        self.length = self.s[-1]

    def _seg(self, s):
        if self.closed:
            s %= self.length
        s = min(self.length, max(0.0, s))
        lo, hi = 0, len(self.s) - 2
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.s[mid] <= s:
                lo = mid
            else:
                hi = mid - 1
        return lo, s

    def at(self, s):
        n, s = self._seg(s)
        t = (s - self.s[n]) / max(1e-9, self.s[n + 1] - self.s[n])
        return add(self.p[n], mul(sub(self.p[n + 1], self.p[n]), t))

    def tan(self, s):
        n, s = self._seg(s)
        return unit(sub(self.p[n + 1], self.p[n]))


def through(points, step=10.0):
    """A smooth line through the points (Catmull-Rom), a point every step or so."""
    out = []
    for n in range(len(points) - 1):
        p0, p1, p2, p3 = points[max(0, n - 1)], points[n], points[n + 1], points[min(len(points) - 1, n + 2)]
        parts = max(1, int(math.ceil(dist(p1, p2) / step)))
        for k in range(parts):
            t = k / parts
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    out.append(tuple(points[-1]))
    return out


def straight(a, b, step=10.0):
    parts = max(1, int(round(dist(a, b) / step)))
    return [add(a, mul(sub(b, a), k / parts)) for k in range(parts + 1)]


def bend(p0, t0, p3, t3, step=5.0):
    """A curve from p0, setting off along t0, to p3, arriving along t3."""
    k = 0.39 * dist(p0, p3)
    p1, p2 = add(p0, mul(t0, k)), sub(p3, mul(t3, k))
    parts = max(8, int(dist(p0, p3) * 1.3 / step))
    out = []
    for n in range(parts + 1):
        t = n / parts
        u = 1 - t
        out.append(tuple(u ** 3 * p0[c] + 3 * u * u * t * p1[c] + 3 * u * t * t * p2[c] + t ** 3 * p3[c] for c in (0, 1)))
    return out


def meet(a0, a1, b0, b1):
    """Where two pieces of line cross: (how far along the first, 0 to 1; the same for the second), or None."""
    r, q = sub(a1, a0), sub(b1, b0)
    den = r[0] * q[1] - r[1] * q[0]
    if abs(den) < 1e-12:
        return None
    w = sub(b0, a0)
    t = (w[0] * q[1] - w[1] * q[0]) / den
    u = (w[0] * r[1] - w[1] * r[0]) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return t, u
    return None


def crossings(curves):
    """Every place where two of the curves cross: [(name, how far along, name, how far along, where)]."""
    box = 200.0
    cells = {}
    for name, c in curves.items():
        for n in range(len(c.p) - 1):
            a, b = c.p[n], c.p[n + 1]
            for i in range(int(math.floor(min(a[0], b[0]) / box)), int(math.floor(max(a[0], b[0]) / box)) + 1):
                for j in range(int(math.floor(min(a[1], b[1]) / box)), int(math.floor(max(a[1], b[1]) / box)) + 1):
                    cells.setdefault((i, j), []).append((name, n))
    found = []
    seen = set()
    for members in cells.values():
        for x in range(len(members)):
            for y in range(x + 1, len(members)):
                (na, ia), (nb, ib) = members[x], members[y]
                if na == nb:
                    continue
                if na > nb:
                    na, ia, nb, ib = nb, ib, na, ia
                if (na, ia, nb, ib) in seen:
                    continue
                seen.add((na, ia, nb, ib))
                ca, cb = curves[na], curves[nb]
                hit = meet(ca.p[ia], ca.p[ia + 1], cb.p[ib], cb.p[ib + 1])
                if hit:
                    sa = ca.s[ia] + hit[0] * (ca.s[ia + 1] - ca.s[ia])
                    sb = cb.s[ib] + hit[1] * (cb.s[ib + 1] - cb.s[ib])
                    if not any(f[0] == na and f[2] == nb and abs(f[1] - sa) < 2.0 and abs(f[3] - sb) < 2.0 for f in found):
                        found.append((na, sa, nb, sb, ca.at(sa)))
    found.sort(key=lambda f: (f[0], f[2], f[1]))
    return found


class Near:
    """Points, found again by where they are: how far is the nearest (if within reach)."""
    def __init__(self, reach):
        self.reach = reach
        self.cells = {}

    def put(self, p, what=None):
        self.cells.setdefault((int(math.floor(p[0] / self.reach)), int(math.floor(p[1] / self.reach))), []).append((p, what))

    def nearest(self, p):
        """(distance, what) of the nearest point, or (reach, None)."""
        i, j = int(math.floor(p[0] / self.reach)), int(math.floor(p[1] / self.reach))
        best, what = self.reach, None
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                for q, w in self.cells.get((i + di, j + dj), ()):
                    d = math.hypot(q[0] - p[0], q[1] - p[1])
                    if d < best:
                        best, what = d, w
        return best, what


# --- the map ------------------------------------------------------------------------------

def filleted(corners, radii, step, keep=()):
    """Places along the straights between corners, each inner corner rounded by an arc of its
    radius, no two more than step apart; every point of keep that lies on a straight is a place.
    Returns the places and, for each corner, where its arc begins and ends (place numbers)."""
    pieces, cur = [], corners[0]
    for n in range(1, len(corners) - 1):
        a, b, c = corners[n - 1], corners[n], corners[n + 1]
        d0, d1 = unit(sub(b, a)), unit(sub(c, b))
        turn = math.atan2(d0[0] * d1[1] - d0[1] * d1[0], dot(d0, d1))
        r = radii[n - 1]
        t = r * math.tan(abs(turn) / 2)
        p_in, p_out = sub(b, mul(d0, t)), add(b, mul(d1, t))
        assert dot(sub(p_in, cur), d0) > 0 and dist(b, c) > t, ("the line's corners are too near for their arcs", n)
        pieces.append(("line", cur, p_in))
        normal = (-d0[1], d0[0]) if turn > 0 else (d0[1], -d0[0])
        centre = add(p_in, mul(normal, r))
        pieces.append(("arc", centre, r, math.atan2(p_in[1] - centre[1], p_in[0] - centre[0]), turn))
        cur = p_out
    pieces.append(("line", cur, corners[-1]))
    places, arcs = [tuple(corners[0])], []
    for piece in pieces:
        if piece[0] == "line":
            a, b = piece[1], piece[2]
            stops = sorted([0.0, 1.0] + [dot(sub(k, a), sub(b, a)) / dot(sub(b, a), sub(b, a)) for k in keep
                                         if abs((k[0] - a[0]) * (b[1] - a[1]) - (k[1] - a[1]) * (b[0] - a[0])) / dist(a, b) < 0.5
                                         and 0.0 < dot(sub(k, a), sub(b, a)) / dot(sub(b, a), sub(b, a)) < 1.0])
            for t0, t1 in zip(stops, stops[1:]):
                parts = max(1, int(math.ceil(dist(a, b) * (t1 - t0) / step)))
                places += [add(a, mul(sub(b, a), t0 + (t1 - t0) * k / parts)) for k in range(1, parts + 1)]
        else:
            _, centre, r, a0, turn = piece
            parts = max(1, int(math.ceil(r * abs(turn) / step)))
            begin = len(places) - 1
            places += [(centre[0] + r * math.cos(a0 + turn * k / parts), centre[1] + r * math.sin(a0 + turn * k / parts)) for k in range(1, parts + 1)]
            arcs.append((begin, len(places) - 1))
    return places, arcs


def ditch_line(land_of, natural, cut, out_ways, main_runs, squares, true_cut):
    """The Ditch Line's record (DEVLOG, Iteration 228, Part 3), and the checks the map can hold
    it to before tools/check_lines.py exists (Part 3's rules, as this map script can read them).
    Also the earthwork that fills over its box where the south-west portal was moved (item 461), or None."""
    land = land_of                              # (filled over the box below, once the portal is placed)
    D = DITCH
    m0, m1 = (true_cut[0][0], true_cut[0][1]), (true_cut[-1][0], true_cut[-1][1])
    md = unit(sub(m1, m0))
    north = (md[1], -md[0])                     # -z is north
    def beside(x):
        return add(add(m0, mul(md, (x - m0[0]) / md[0])), mul(north, D["beside"]))
    corners = D["corners"] + [beside(D["turn_x"]), beside(D["end_x"])]
    st_at = [s["at"] if s["at"][1] is not None else beside(s["at"][0]) for s in D["stations"]]
    pts, arcs = filleted(corners, D["radius"], D["step"], keep=st_at)
    s_of = [0.0]
    for a, b in zip(pts, pts[1:]):
        s_of.append(s_of[-1] + dist(a, b))
    st_n = [min(range(len(pts)), key=lambda n: dist(pts[n], k)) for k in st_at]
    assert all(dist(pts[n], k) < 0.01 for n, k in zip(st_n, st_at)), "a station not on a straight"
    # The heights: open_y, down to under_y before South Ditch, under_y to the turn into the cutting,
    # then up to the true cut's floor, and on its floor.
    s_down0, s_down1 = s_of[arcs[0][1]], s_of[arcs[1][0]]       # down along the cutting, so that it is under_y before the plat's edge street
    s_up0, s_up1 = s_of[arcs[5][1]], s_of[arcs[6][0]]
    ys = []
    for p, s in zip(pts, s_of):
        if s <= s_down0:
            y = D["open_y"]
        elif s <= s_down1:
            y = D["open_y"] + (D["under_y"] - D["open_y"]) * (s - s_down0) / (s_down1 - s_down0)
        elif s <= s_up0:
            y = D["under_y"]
        elif s <= s_up1:
            q = pts[arcs[6][0]]
            y = D["under_y"] + (min(land(q), max(BANK, natural(q) - cut(q))) - D["under_y"]) * (s - s_up0) / (s_up1 - s_up0)
        else:
            y = min(land(p), max(BANK, natural(p) - cut(p)))      # the true cut's floor, as the motorway's (above)
        ys.append(round(y, 2))
    run = [[round(p[0], 2), round(p[1], 2), y] for p, y in zip(pts, ys)]      # to 0.01 m: at 0.1 a straight off the grid bends to 4 km (check_lines asks 5 km at a station)

    # Sampled every 2 m along it: the place, its height, and which way it heads.
    def samples(n0, n1):
        for n in range(n0, n1):
            a, b = run[n], run[n + 1]
            parts = max(1, int(math.ceil(dist(a, b) / 2.0)))
            d = unit(sub(b, a))
            for k in range(parts + (n == n1 - 1)):
                t = k / parts
                yield (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), a[2] + (b[2] - a[2]) * t, d, n
    def cover(p, y, d):                         # the least land over the roof, across the box every 2 m or less
        r = right_of(d)
        return min(land(add(p, mul(r, o))) for o in (-BOX_HALF, -2.7, -0.7, 1.3, 3.3, BOX_HALF)) - (y + BOX_TALL)
    # Under: the run of places round South Ditch whose box has its cover all the way.
    ok = [all(cover(p, y, d) >= COVER for p, y, d, _ in samples(n, n + 1)) for n in range(len(run) - 1)]
    u0 = u1 = st_n[1]
    while u0 > 0 and ok[u0 - 1]:
        u0 -= 1
    while u1 < len(ok) and ok[u1]:
        u1 += 1
    # A portal never comes up beside a road (walaby, 2026-12-11 06:33; item 461): its place lies more than
    # a way's outer edge + BLEND + 4 m (PORTAL_CLEAR) from every way and square street. Where the
    # shallow box nears a road, the box carries on under the whole road and pavement, and the headwall
    # comes out on clear ground past it. Only the south-west portal is moved here (one section, the
    # Plat's edge and the ring); tools/check_lines.py ("portal") lists any other the rule fails.
    look = json.load(open(os.path.join(HERE, "..", "mods", "base", "ways", "ways_look.json"), encoding="utf-8"))
    def outer_of(w):                            # core/ways.gd: half the lanes, median and parking, and outside()
        k = look.get(str(w.get("look") or w["kind"]), look.get(w["kind"]))
        out = 1.0
        if isinstance(k, dict):
            out = float(w.get("shoulder", k.get("shoulder", 1.0))) + ((float(k["kerb"].get("width", 0.3)) + float(k["kerb"].get("pavement", 0.0))) if isinstance(k.get("kerb"), dict) else 0.0)
        return (int(w.get("lanes", 2)) * float(w.get("lane_width", 3.5)) + float(w.get("median", 0)) + 2.0 * float(w.get("parking", 0))) / 2 + out
    edges = set()                               # every side of every square, and the main roads' (a street may run on any)
    for i, j in squares:
        edges |= {((i, j), (i + 1, j)), ((i, j + 1), (i + 1, j + 1)), ((i, j), (i, j + 1)), ((i + 1, j), (i + 1, j + 1))}
    near_roads = [(wr[n], wr[n + 1], outer_of(e)) for e in out_ways for wr in [e["run"]] for n in range(len(wr) - 1)]
    near_roads += [(((a[0] - 0.5) * CELL, (a[1] - 0.5) * CELL), ((b[0] - 0.5) * CELL, (b[1] - 0.5) * CELL), SQUARE_STREET_HALF) for a, b in edges]
    near_roads += [(r[n], r[n + 1], SQUARE_STREET_HALF) for r in main_runs for n in range(len(r) - 1)]
    def road_clearance(p):                      # metres past every road's outer edge + PORTAL_CLEAR (below 0: too near)
        least = 1e9
        for a, b, half in near_roads:
            ab = sub(b, a)
            t = max(0.0, min(1.0, dot(sub(p, a), ab) / max(dot(ab, ab), 1e-9)))
            least = min(least, dist(p, add(a, mul(ab, t))) - half - PORTAL_CLEAR)
        return least
    old_u0 = u0
    while u0 > 0 and road_clearance(run[u0]) < 0:
        u0 -= 1
    # Where the box now runs on with thin cover, the land is filled over it ("fill", core/earthworks.gd):
    # up to COVER over the roof, across the box and a face each side, from the face's length outside
    # the portal to the place where the land was deep enough.
    fill = None
    if u0 < old_u0:
        top = round(max(run[n][2] for n in range(u0, old_u0 + 1)) + BOX_TALL + COVER, 2)
        d_in, d_out = unit(sub(run[u0 + 1], run[u0])), unit(sub(run[old_u0], run[old_u0 - 1]))
        spine = [sub(run[u0], mul(d_in, FILL_FACE + 1.0))] + [tuple(run[n][:2]) for n in range(u0, old_u0 + 1)] + [add(run[old_u0], mul(d_out, FILL_FACE + 1.0))]
        sides = []
        for n, p in enumerate(spine):
            d = unit(sub(spine[min(n + 1, len(spine) - 1)], spine[max(n - 1, 0)]))
            sides.append((add(p, mul(right_of(d), FILL_HALF)), sub(p, mul(right_of(d), FILL_HALF))))
        ring = [s[0] for s in sides] + [s[1] for s in reversed(sides)]
        fill = {"name": "ditch_line_south_west_fill", "face": FILL_FACE, "bare": False, "color": "",
                "levels": [{"y": top, "how": "fill", "line": [[round(q[0], 1), round(q[1], 1)] for q in ring]}], "ramps": [], "ways": []}
        def land(p):                            # (the checks below read the filled land, as the game will)
            return earth_fill(land_of(p), p, fill["levels"][0]["line"], top, FILL_FACE)
    lie = [["open", 0, u0], ["under", u0, u1], ["open", u1, len(run) - 1]]

    # The checks (Part 3's rules). Each says where it fails.
    bad = []
    if road_clearance(run[u0]) < 0:
        bad.append("the south-west portal within %.0f m past a road's outer edge at (%.0f, %.0f)" % (PORTAL_CLEAR, run[u0][0], run[u0][1]))
    for n in range(len(run) - 1):
        a, b = run[n], run[n + 1]
        if abs(b[2] - a[2]) / dist(a, b) > 0.04:
            bad.append("slope over 4 in 100 at place %d" % n)
    for n in range(1, len(run) - 1):
        a, b, c = run[n - 1], run[n], run[n + 1]
        cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(cross) > 1e-6:
            r = dist(a, b) * dist(b, c) * dist(a, c) / (2 * abs(cross))
            if r < 150.0:
                bad.append("a bend of %.0f m at place %d" % (r, n))
    for k, n in enumerate(st_n):
        before = [m for m in range(len(run)) if s_of[m] <= s_of[n] - 40.0 + 1e-6]
        after = [m for m in range(len(run)) if s_of[m] >= s_of[n] + 40.0 - 1e-6]
        if not before or not after:
            bad.append("%s: not 40 m of line each side" % D["stations"][k]["name"])
            continue
        lo, hi = before[-1], after[0]
        for m in range(lo + 1, hi):
            a, b, c = run[m - 1], run[m], run[m + 1]
            if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 0.01 * dist(a, b) * dist(b, c):     # half a degree: the places are rounded to 0.1 m
                bad.append("%s: not straight 40 m each side (place %d)" % (D["stations"][k]["name"], m))
        if any(abs(run[m][2] - run[n][2]) > 0.005 for m in range(lo, hi + 1)):
            bad.append("%s: not level 40 m each side" % D["stations"][k]["name"])
    under = lambda n: u0 <= n < u1
    least_cover, least_water = 1e9, 1e9
    for p, y, d, n in samples(0, len(run) - 1):
        least_water = min(least_water, y - max(WATER, 0.0))
        if y < WATER + 0.5:
            bad.append("the floor under 0.5 m over the water at (%.0f, %.0f)" % p)
        if under(n):
            least_cover = min(least_cover, cover(p, y, d))
        elif land(p) < WATER:
            bad.append("in the open over water at (%.0f, %.0f): it wants a deck" % p)
    # Open: whatever crosses is 5 m clear over the rail's floor; a square's street (on the land) never crosses.
    crossers = [(e["name"], e["run"]) for e in out_ways] + [("a square's street", [list(q) for q in r]) for r in main_runs]
    crossed = []
    for name, wr in crossers:
        for q0, q1 in zip(wr, wr[1:]):
            for n in range(len(run) - 1):
                hit = meet(run[n], run[n + 1], q0, q1)
                if hit is None:
                    continue
                t, u = hit
                p = add(run[n], mul(sub(run[n + 1], run[n]), t))
                y = run[n][2] + (run[n + 1][2] - run[n][2]) * t
                h0 = q0[2] if len(q0) > 2 else land(q0)
                h1 = q1[2] if len(q1) > 2 else land(q1)
                top = h0 + (h1 - h0) * u if len(q0) > 2 and len(q1) > 2 else land(p)
                crossed.append((name, round(p[0]), round(p[1]), "under" if under(n) else "open", round(top - y, 1)))
                if not under(n) and (top - y < 5.0 or not (len(q0) > 2 and len(q1) > 2)):     # on the land there: a crossing on the level (M4)
                    bad.append("%s crosses the open line %.1f m over its floor at (%.0f, %.0f)" % (name, top - y, p[0], p[1]))
    # Blocks kept back: from the true cut's middle line, and from the line where it is in a cut of its own.
    def near_square(p, reach, inset=0.0):
        return [(i, j) for i, j in squares
                if math.hypot(max((i - 0.5) * CELL + inset - p[0], 0.0, p[0] - (i + 0.5) * CELL + inset),
                              max((j - 0.5) * CELL + inset - p[1], 0.0, p[1] - (j + 0.5) * CELL + inset)) < reach]
    for a, b in zip(true_cut, true_cut[1:]):
        for k in range(11):
            for sq in near_square(add(a, mul(sub(b, a), k / 10)), TRUE_CUT_REACH):
                bad.append("a block's square %s within %.0f m of the true cut" % (sq, TRUE_CUT_REACH))
    for p, y, d, n in samples(0, len(run) - 1):
        if not under(n) and land(p) > y + 1.0:
            for sq in near_square(p, LINE_CUT_REACH, SETBACK):
                bad.append("a block's square %s within %.0f m of the line's cut at (%.0f, %.0f)" % (sq, LINE_CUT_REACH, p[0], p[1]))
    bad = sorted(set(bad))
    if bad and os.environ.get("DITCH_LOOSE"):      # to look at a failing line: the faults by kind, and where it lies
        print("DITCH faults: %d; under %d to %d of %d places" % (len(bad), u0, u1, len(run)))
        print("\n".join(sorted({b.split(" at ")[0] for b in bad})))
        print([(n, run[n]) for n in range(max(0, u0 - 3), min(len(run), u0 + 2))], [(n, run[n]) for n in range(max(0, u1 - 2), min(len(run), u1 + 3))])
    else:
        assert not bad, "the Ditch Line: " + "; ".join(bad[:12])
    stations = [{"name": s["name"], "title": s["title"], "at": n, "block": s["block"]} for s, n in zip(D["stations"], st_n)]
    record = {"name": D["name"], "title": D["title"], "kind": D["kind"], "run": run, "lie": lie,
              "stations": stations, "headway": D["headway"], "speed": D["speed"]}
    notes = {"length": round(s_of[-1]), "places": len(run), "under": [round(s_of[u0]), round(s_of[u1])],
             "least_cover": round(least_cover, 2), "least_over_water": round(least_water, 2),
             "stations": [(s["name"], n, run[n][0], run[n][1], run[n][2], round(land(run[n]), 1)) for s, n in zip(D["stations"], st_n)],
             "crossed": crossed, "south_west_portal": [run[u0][0], run[u0][1]], "moved_from": [run[old_u0][0], run[old_u0][1]]}
    return record, notes, fill


# The metro's quarry branch (DEVLOG, Iteration 228, Part 5 "Stanehollow"; Windows 84, Part 2, the
# station bench; the PC's item 66). A second line record, not the Ditch Line made longer: its speed in
# the open is 40 m/s, and a record has one speed (core/lines.gd), so the Ditch Line keeps its 22.
# From the Ditch Line's east end (it carries straight on from that line's last place and height) east
# beside the motorway, round over it, across the east river and the ring on decks, across country to
# the Old Hole, in at its north-west face and along the station bench (OLD_HOLE's "station") at 58.0.
# Open and deck only (M4): the floor follows the land within "climb" a metre, over each way crossed it
# is "over" metres above the road for "over_reach" metres each side, and it is a deck where it stands
# more than "deck_from" over the land or over water. The last arc ends at "face_x" (the face) so the
# line is straight and level from there along the bench; the station stands "station_in" past it.
# The land outside the north-west face is 62 to 63 m, too thin for the box (5.8 m and 0.8 of cover
# over 58.0), so the line comes in through an open cut, and the Drift's headwall (the station's scene)
# spans the cut's mouth in the face.
QUARRY = {
    "name": "quarry_line", "title": "The Quarry Branch", "kind": "metro", "headway": 240, "speed": 40,
    "turn_x": 1800.0, "radius": [600.0, 250.0], "face_x": 7555.0, "end_x": 7775.0, "step": 20.0,
    "climb": 0.035, "over": 6.4, "over_reach": 30.0, "deck_from": 2.5, "water_over": 1.5,
    "station_in": 60.0,
    # The pit's platform is the quarry's workmen's halt (the PC's item 207): Stanehollow's passengers get off in the town.
    "station": {"name": "stanehollow_quarry", "title": "Old Hole Halt", "block": "base:stanehollow_quarry_station"},
    # Stanehollow's own station (the PC's item 207; walaby, playing, 2026-12-07 17:47: "the train stations to other
    # towns like the quarry probably don't empty directly into an industrial zone, right?"). On the long straight
    # north of the town, at the foot of its north-south street carried straight on north as "road" ("street": the
    # way it carries on, "off": the road's end this far from the line's middle, clear of the station's ramp), the
    # line level for "level" metres each side of it (tools/check_lines.py: 80 m straight and level).
    "town": {"name": "stanehollow", "title": "Stanehollow", "block": "base:stanehollow_station",
             "street": "quarry_town_street_ns", "off": 26.0, "level": 46.0,
             "road": {"name": "stanehollow_station_road", "kind": "main_street", "lanes": 2, "speed": 9, "rank": 1, "step": 40.0}},
    "keep_off": [(7428.0, 5270.0), (7428.0, 5281.0), (7422.0, 5270.0)],     # the crusher's loading bank, wagons and barrels ([74, 53])
}


def quarry_line(land, out_ways, ditch, waters):
    """The quarry branch's record and its notes (QUARRY). ditch: the Ditch Line's record (it starts
    where that ends); waters: {(i, j): level} of the map's held waters."""
    Q = QUARRY
    st_bench = OLD_HOLE["station"]
    b0, b1 = tuple(st_bench["run"][0]), tuple(st_bench["run"][1])
    bd = unit(sub(b1, b0))
    level = st_bench["y"]
    def bench_at(x):
        return add(b0, mul(bd, (x - b0[0]) / bd[0]))
    e1, e0 = ditch["run"][-1], ditch["run"][-2]
    c0 = (e1[0], e1[1])
    d0 = unit(sub(c0, (e0[0], e0[1])))
    c1 = add(c0, mul(d0, (Q["turn_x"] - c0[0]) / d0[0]))
    # The last corner on the bench's line, so placed that its arc ends at face_x.
    cx = Q["face_x"] - 150.0
    for _ in range(40):
        c2 = bench_at(cx)
        dd = unit(sub(c2, c1))
        turn = math.atan2(dd[0] * bd[1] - dd[1] * bd[0], dot(dd, bd))
        t = Q["radius"][1] * math.tan(abs(turn) / 2)
        cx += Q["face_x"] - (c2[0] + bd[0] * t)
    c2 = bench_at(cx)
    face = bench_at(Q["face_x"])
    st_at = add(face, mul(bd, Q["station_in"]))
    # The town's station: the foot on the straight c1 to c2 of the road's end, the street's north end carried due
    # north to "off" metres from the line's middle.
    T = Q["town"]
    street = next(w for w in out_ways if w["name"] == T["street"])
    s_end = min(street["run"], key=lambda q: q[1])
    u = unit(sub(c2, c1))
    z_cross = c1[1] + u[1] * (s_end[0] - c1[0]) / u[0]
    road_end = (s_end[0], z_cross + T["off"] / abs(u[0]))
    town_at = add(c1, mul(u, dot(u, sub(road_end, c1))))
    assert road_end[1] < s_end[1] - 100.0, "the town's station road too short"
    pts, arcs = filleted([c0, c1, c2, bench_at(Q["end_x"])], Q["radius"], Q["step"], keep=[town_at, st_at])
    s_of = [0.0]
    for a, b in zip(pts, pts[1:]):
        s_of.append(s_of[-1] + dist(a, b))
    st_n = min(range(len(pts)), key=lambda n: dist(pts[n], st_at))
    assert dist(pts[st_n], st_at) < 0.01, "the quarry station not on a straight"
    tn = min(range(len(pts)), key=lambda n: dist(pts[n], town_at))
    assert dist(pts[tn], town_at) < 0.01, "the town's station not on a straight"
    s_face = s_of[arcs[1][1]]
    def water_at(p):
        return waters.get((int(round(p[0] / CELL)), int(round(p[1] / CELL))), WATER)

    # What the floor may not go under: the water, and each way crossed.
    floor_lo = [water_at(p) + Q["water_over"] for p in pts]
    crossed = []
    for w in out_ways:
        wr = w["run"]
        for q0, q1 in zip(wr, wr[1:]):
            for n in range(len(pts) - 1):
                hit = meet(pts[n], pts[n + 1], q0, q1)
                if hit is None:
                    continue
                tt, u = hit
                at = s_of[n] + (s_of[n + 1] - s_of[n]) * tt
                p = add(pts[n], mul(sub(pts[n + 1], pts[n]), tt))
                h0 = q0[2] if len(q0) > 2 else land(q0)
                h1 = q1[2] if len(q1) > 2 else land(q1)
                road = h0 + (h1 - h0) * u
                crossed.append([w["name"], round(p[0]), round(p[1]), round(road, 2), at])
                for m, s in enumerate(s_of):
                    if abs(s - at) <= Q["over_reach"]:
                        floor_lo[m] = max(floor_lo[m], road + Q["over"])
    # The floor: the land, or what it may not go under; then no steeper than "climb" (raised only),
    # then capped from the Ditch Line's end height (it starts in the motorway's true cut) and down to
    # the bench's level at the face, level from there on.
    g = Q["climb"]
    ys = [max(land(p), lo) for p, lo in zip(pts, floor_lo)]
    for n in range(len(ys)):
        if s_of[n] >= s_face - 1e-6:
            ys[n] = level
    for n in range(1, len(ys)):
        ys[n] = max(ys[n], ys[n - 1] - g * (s_of[n] - s_of[n - 1]))
    for n in range(len(ys) - 2, -1, -1):
        ys[n] = max(ys[n], ys[n + 1] - g * (s_of[n + 1] - s_of[n]))
    for n in range(len(ys)):
        ys[n] = min(ys[n], e1[2] + g * s_of[n])
        ys[n] = min(ys[n], level + g * max(0.0, s_face - s_of[n])) if s_of[n] < s_face - 1e-6 else level
    # Level through the town's station, at the land's height there, and from its ends no steeper than "climb"
    # back to the floor as it was (a floor no steeper than "climb" kept between two such slopes stays so).
    y_town = round(land(pts[tn]), 2)
    for n in range(len(ys)):
        off = max(0.0, abs(s_of[n] - s_of[tn]) - T["level"])
        ys[n] = min(max(ys[n], y_town - g * off), y_town + g * off)
    run = [[round(p[0], 2), round(p[1], 2), round(y, 2)] for p, y in zip(pts, ys)]

    # How each stretch lies: a deck over water or high over the land, else open; an open run of
    # fewer than 3 stretches between decks is decked too.
    def high(n):
        for k in range(5):
            f = k / 4.0
            p = add(pts[n], mul(sub(pts[n + 1], pts[n]), f))
            y = ys[n] + (ys[n + 1] - ys[n]) * f
            if land(p) < water_at(p) + 0.2 or y - land(p) > Q["deck_from"]:
                return True
        return False
    how = ["deck" if high(n) else "open" for n in range(len(run) - 1)]
    n = 0
    while n < len(how):
        k = n
        while k < len(how) and how[k] == how[n]:
            k += 1
        if how[n] == "open" and k - n < 3 and n > 0 and k < len(how):
            for m in range(n, k):
                how[m] = "deck"
        n = k
    lie = []
    for n, h in enumerate(how):
        if lie and lie[-1][0] == h:
            lie[-1][2] = n + 1
        else:
            lie.append([h, n, n + 1])

    # The checks the map can hold it to here (tools/check_lines.py holds it again, with the rest).
    bad = []
    for n in range(len(run) - 1):
        if abs(run[n + 1][2] - run[n][2]) / dist(run[n], run[n + 1]) > 0.04:
            bad.append("slope over 4 in 100 at place %d" % n)
    for n in range(1, len(run) - 1):
        a, b, c = run[n - 1], run[n], run[n + 1]
        cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(cross) > 1e-6 and dist(a, b) * dist(b, c) * dist(a, c) / (2 * abs(cross)) < 150.0:
            bad.append("a bend under 150 m at place %d" % n)
    for m in range(len(run)):
        if abs(s_of[m] - s_of[st_n]) <= 40.0 + 1e-6 and abs(run[m][2] - level) > 0.005:
            bad.append("the station not level at place %d" % m)
        if abs(s_of[m] - s_of[tn]) <= 40.0 + 1e-6 and abs(run[m][2] - y_town) > 0.005:
            bad.append("the town's station not level at place %d" % m)
    if s_of[tn] > s_of[arcs[1][0]] - 40.0:
        bad.append("the town's station within 40 m of the last bend")
    for name, x, z, road, at in crossed:
        n = max(m for m in range(len(s_of)) if s_of[m] <= at)
        y = ys[n] + (ys[min(n + 1, len(ys) - 1)] - ys[n]) * (at - s_of[n]) / max(s_of[min(n + 1, len(ys) - 1)] - s_of[n], 0.01)
        if y - 1.0 - road < 5.0:
            bad.append("%s crossed %.2f m under the deck at (%d, %d)" % (name, y - 1.0 - road, x, z))
    for k in Q["keep_off"]:
        near = min(dist(k, p) for p in pts)
        if near < 14.0:
            bad.append("%.1f m from the crusher's things at (%.0f, %.0f)" % (near, k[0], k[1]))
    if abs(run[0][2] - e1[2]) > 0.005 or dist(run[0], e1) > 0.01:
        bad.append("does not start at the Ditch Line's end")
    assert not bad, "the quarry branch: " + "; ".join(bad[:12])
    record = {"name": Q["name"], "title": Q["title"], "kind": Q["kind"], "run": run, "lie": lie,
              "stations": [{"name": T["name"], "title": T["title"], "at": tn, "block": T["block"]}, dict(Q["station"], at=st_n)],
              "headway": Q["headway"], "speed": Q["speed"]}
    # The station road: the street's north end due north to road_end, its places "step" apart or less, on the land.
    R = T["road"]
    parts = max(1, int(math.ceil((s_end[1] - road_end[1]) / R["step"])))
    road = {"name": R["name"], "kind": R["kind"],
            "run": [[round(s_end[0], 1), round(s_end[1] + (road_end[1] - s_end[1]) * k / parts, 1)] for k in range(parts + 1)],
            "lanes": R["lanes"], "speed": R["speed"], "rank": R["rank"]}
    notes = {"length": round(s_of[-1]), "places": len(run), "face": [round(face[0], 1), round(face[1], 1), round(s_face)],
             "station": [st_n, run[st_n], round(s_of[st_n])], "end": run[-1],
             "town": [tn, run[tn], round(s_of[tn]), round(land(pts[tn]), 2)], "road": road,
             "corners": [[round(v, 1) for v in c] for c in (c0, c1, c2)],
             "lie": lie, "crossed": [c[:4] for c in crossed],
             "highest_over_land": round(max(y - land(p) for p, y in zip(pts, ys)), 1),
             "deepest_cut": round(max(land(p) - y for p, y in zip(pts, ys)), 1),
             "from_crusher": round(min(dist(k, p) for k in Q["keep_off"] for p in pts), 1)}
    return record, notes


# Megacorp's own metro (the PC's item 332; walaby, 2026-12-08: "what about an employees only megacorp metro thats
# under the headquarters downtown and has two trains, one each that go straight there and back to mrmc and the pharma
# factory?"). Two lines of their own kind (mods/base/lines/megacorp.json), each a tunnel the whole way ("under", so
# the public never sees them) with two stations, non-stop: under the tower (its square [-4, -5], middle (-400, -500))
# and under each works. "corners" are [x, z]: the first and last are the run's ends, each "tail" past its end station
# (the turn-back crossover's room); "stations" are where on the straights they stand. The floor is 5.8 + "spare" under the
# land at every place and between (cover over the box, mods/base/lines/megacorp.json: 0.8 + roof 0.5 + clear 4.5 = 5.8),
# lowered only to keep "climb" a metre and each station level 40 m each side (tools/check_lines.py).
# The tower's Wendwater platform lies under the forecourt east of the tower (its middle at x 31 in the square: the
# station's hall is 20.4 m wide, art/metro_station.py), one stair rising beside the lobby's south-east corner and
# the other at the forecourt's east side, short of the street on the square's edge; Wendwater's under the works'
# inner lawn (squares [-8, -82] and [-7, -82]), its stairs rising inside the fence north of the gate. Both are
# built for a drop of 6.1 m (art/megacorp_station.py), the land over the rails at their stairs' mouths.
MEGA = {
    "kind": "megacorp", "step": 20.0, "spare": 0.2, "climb": 0.035, "radius": 600.0, "headway": 9999, "speed": 33,
    "lines": [
        # Held back ("wait"): the Main river and the canal lie between the tower and the MRMC, and a line's floor
        # never goes below the water (M2, tools/check_lines.py "water"; the game's water is a level): asked of the Mac.
        {"name": "megacorp_mrmc", "title": "Megacorp: Tower to the MRMC", "wait": "the Main river and the canal (M2)",
         "corners": [(-370.0, -460.0), (-1500.0, -460.0), (-6500.0, 150.0), (-7020.0, 150.0)],
         "stations": [{"name": "megacorp_tower_west", "title": "Megacorp Tower", "at": (-450.0, -460.0), "block": "base:megacorp_tower_station"},
                      {"name": "megacorp_mrmc", "title": "MRMC", "at": (-6920.0, 150.0), "block": "base:mrmc_station"}]},
        {"name": "megacorp_wendwater", "title": "Megacorp: Tower to Wendwater Laboratories",
         "corners": [(-369.0, -340.0), (-369.0, -1600.0), (-750.0, -7800.0), (-750.0, -8340.0)],
         "stations": [{"name": "megacorp_tower_north", "title": "Megacorp Tower", "at": (-369.0, -478.0), "block": "base:megacorp_tower_station"},
                      # z -478, not -470 (item 540): at -470 the south stair ran 7 m into the street on the square's edge (station_lanes) and
                      # its side wall stood on that junction's corner (junctionsolid); 8 m north its mouth ends on the pavement.
                      {"name": "megacorp_wendwater", "title": "Wendwater Labs", "at": (-750.0, -8180.0), "block": "base:wendwater_station"}]},
    ],
}


def megacorp_lines(land):
    """Megacorp's two lines (MEGA): the records and their notes."""
    M = MEGA
    g = M["climb"]
    records, notes = [], {}
    for L in M["lines"]:
        if L.get("wait"):
            notes[L["name"]] = {"waits": L["wait"]}
            continue
        keep = [s["at"] for s in L["stations"]]
        pts, arcs = filleted(L["corners"], [M["radius"]] * (len(L["corners"]) - 2), M["step"], keep=keep)
        s_of = [0.0]
        for a, b in zip(pts, pts[1:]):
            s_of.append(s_of[-1] + dist(a, b))
        st_n = [min(range(len(pts)), key=lambda n: dist(pts[n], k)) for k in keep]
        assert all(dist(pts[n], k) < 0.01 for n, k in zip(st_n, keep)), (L["name"], "a station not on a straight")
        # deep under the land at each place and at the quarter points of the stretches on either side
        ys = []
        for n, p in enumerate(pts):
            lo = land(p)
            for m in (n - 1, n + 1):
                if 0 <= m < len(pts):
                    for f in (0.25, 0.5):
                        lo = min(lo, land(add(p, mul(sub(pts[m], p), f))))
            ys.append(lo - 5.8 - M["spare"])
        # each station level 40 m each side (and a little more), at the lowest there
        for n in st_n:
            near = [m for m in range(len(pts)) if abs(s_of[m] - s_of[n]) <= 50.0 + 1e-6]
            y = min(ys[m] for m in near)
            for m in near:
                ys[m] = y
        # no steeper than climb: lowered only
        for n in range(1, len(ys)):
            ys[n] = min(ys[n], ys[n - 1] + g * (s_of[n] - s_of[n - 1]))
        for n in range(len(ys) - 2, -1, -1):
            ys[n] = min(ys[n], ys[n + 1] + g * (s_of[n + 1] - s_of[n]))
        run = [[round(p[0], 2), round(p[1], 2), round(y, 2)] for p, y in zip(pts, ys)]
        bad = []
        for n in range(len(run) - 1):
            if abs(run[n + 1][2] - run[n][2]) / dist(run[n], run[n + 1]) > 0.04:
                bad.append("slope over 4 in 100 at place %d" % n)
        for n in st_n:
            for m in range(len(run)):
                if abs(s_of[m] - s_of[n]) <= 40.0 + 1e-6 and abs(run[m][2] - run[n][2]) > 0.005:
                    bad.append("a station not level at place %d" % m)
        for n in range(len(run)):
            if run[n][2] < WATER + 0.5 - 0.005:
                bad.append("the floor %.2f under the water's 0.5 m at place %d (M2)" % (run[n][2], n))
        assert not bad, L["name"] + ": " + "; ".join(bad[:12])
        records.append({"name": L["name"], "title": L["title"], "kind": M["kind"], "run": run, "lie": [["under", 0, len(run) - 1]],
                        "stations": [{"name": s["name"], "title": s["title"], "at": n, "block": s["block"]} for s, n in zip(L["stations"], st_n)],
                        "headway": M["headway"], "speed": M["speed"]})
        notes[L["name"]] = {"length": round(s_of[-1]), "places": len(run),
                            "stations": [(s["name"], n, run[n], round(land(pts[n]) - run[n][2], 1)) for s, n in zip(L["stations"], st_n)],
                            "deepest": round(max(land(p) - y for p, y in zip(pts, ys)), 1)}
    return records, notes


def build():
    lay = json.load(open(LAYOUT, encoding="utf-8"))
    west, north, east, south = lay["edge"]
    i_lo, i_hi = int(round(west / CELL)), int(round(east / CELL)) + 1          # corners: half a square beyond the edge each way
    j_lo, j_hi = int(round(north / CELL)), int(round(south / CELL)) + 1
    e_w, e_n, e_e, e_s = i_lo, j_lo, i_hi - 2, j_hi - 2                        # the extent in squares, both ends counted: [-100, -104, 99, 103]
    box = ((e_w - 0.5) * CELL, (e_n - 0.5) * CELL, (e_e + 0.5) * CELL, (e_s + 0.5) * CELL)    # the same in metres: west, north, east, south
    ring_rx, ring_rz = lay["ring"]["rx"], lay["ring"]["rz"]
    lake = lay["lakes"][0]
    grid = lay["country_grid"]

    def in_ring(p, more=0.0):
        return (p[0] / (ring_rx + more)) ** 2 + (p[1] / (ring_rz + more)) ** 2 < 1.0

    def in_lake(p, more=0.0):
        return ((p[0] - lake["at"][0]) / (lake["rx"] + more)) ** 2 + ((p[1] - lake["at"][1]) / (lake["rz"] + more)) ** 2 < 1.0

    def snap_corner(v):
        return (round(v / CELL + 0.5) - 0.5) * CELL

    # The rivers.
    rivers = {r["name"]: Curve(through([tuple(p) for p in r["run"]])) for r in lay["rivers"]}
    river_near = Near(max(VALLEY.values()))
    for name, c in rivers.items():
        s = 0.0
        while s <= c.length:
            river_near.put(c.at(s), name)
            s += 10.0

    def natural(p):
        """The land before roads and water have their say."""
        x, z = p
        out = (math.hypot(x / ring_rx, z / ring_rz) - 1.0) / 0.6
        roll = smooth(0.0, 1.0, out)                 # the flat inside the ring; rolling country beyond it
        h = PLAIN + roll * (2.2 * math.sin(x / 830.0 + 1.3) * math.cos(z / 1110.0 - 0.4) + 1.6 * math.sin((x + z) / 1700.0) + 2.0)
        for hx, hz, top, wide in HILLS:
            h += top * math.exp(-((x - hx) ** 2 + (z - hz) ** 2) / (2 * wide * wide))
        h += damhead_ridge(x, z) + damhead_spurs(x, z)
        # The shoulder behind the east-shore lots. The two approaches climb
        # its gentler ends. Ease the bank down towards the water at the toe.
        if 7450 < x < 7950 and -6450 < z < -5650:
            h += 16 * math.sin(math.pi * (x - 7450) / 500) ** 4 * math.sin(math.pi * (z + 6450) / 800) ** 2
        if 7350 < x < 7550 and -6350 < z < -5750:
            h -= 11 * math.sin(math.pi * (z + 6350) / 600) ** 2 * math.sin(math.pi * (x - 7350) / 200) ** 2
        d, name = river_near.nearest(p)
        if name is not None and h > BANK:
            h = BANK + (h - BANK) * smooth(RIVER_REACH, VALLEY[name], d)
        return h

    # The roads' middle lines.
    ways = []           # in the order they are written

    def way(name, curve, props, level, soft=()):
        w = {"name": name, "curve": curve, "props": dict(props), "level": level, "hard": {}, "soft": list(soft), "decks": [], "over": [], "under": []}
        ways.append(w)
        return w

    def station(w, s, p=None):
        if w["curve"].closed:
            s %= w["curve"].length
        for have in w["hard"]:
            if abs(have - s) < 0.5:
                return w["hard"][have]
        p = p if p is not None else w["curve"].at(s)
        p = (round(p[0], 1), round(p[1], 1))
        w["hard"][s] = p
        return p

    # The ring of 1968 (DEVLOG, Windows 57, Part 2 and Part 9 step 5; item 244): the late road round
    # a city that grew first, on the layout's line (`ring_line`, tools/make_layout.py). Its places are
    # the layout's with places put between them 10 m apart or less, so how far along it a place is is
    # how far along the layout's line it is, and the layout's stretches say how each part is built.
    # (`in_ring` above is still the old ellipse: the land's roll and the country roads keep to it until
    # the fill, step 7.)
    R68 = lay["ring_line"]
    if RING_1968:
        r68 = [tuple(p) for p in R68["run"]]
        dense = []
        for a, b in zip(r68, r68[1:] + r68[:1]):
            parts = max(1, int(math.ceil(dist(a, b) / 10.0)))
            dense += [add(a, mul(sub(b, a), k / parts)) for k in range(parts)]
        ring = way("ring", Curve(dense, True), dict(MOTORWAY, closed=True), 2)
        ring["most"] = RING_MOST
        assert abs(ring["curve"].length - R68["length"]) < 1.0, (ring["curve"].length, R68["length"])
    else:                           # today's ellipse (it starts in its south-east, away from every crossing)
        ring = way("ring", Curve([(ring_rx * math.cos(math.radians(45 + 360 * n / 2400.0)), ring_rz * math.sin(math.radians(45 + 360 * n / 2400.0))) for n in range(2400)], True),
                   dict(MOTORWAY, closed=True), 2)
    STRETCHES = R68["stretches"] if RING_1968 else []
    LIFTED = ("bank", "levee", "rise")

    def ring_stretch(s):
        s %= ring["curve"].length
        return next((st for st in STRETCHES if st["from"] - 1e-6 <= s <= st["to"] + 1e-6), STRETCHES[-1])

    def ring_lift(s):
        """How far a bank, levee or rise lifts the ring over the land at s (0 on the land, in the cut and
        on the trestle), eased to 0 over RING_EASE towards a stretch that is not lifted."""
        if not STRETCHES:
            return 0.0
        L = ring["curve"].length
        s %= L
        st = ring_stretch(s)
        if st["level"] not in LIFTED:
            return 0.0
        t = (s - st["from"]) / (st["to"] - st["from"])
        h = max(0.0, st["height"][0] + (st["height"][1] - st["height"][0]) * t)
        gap = min(min(abs(s - o["from"]), abs(s - o["to"]), L - abs(s - o["from"]), L - abs(s - o["to"]))
                  for o in STRETCHES if o["level"] in ("land", "trench"))     # (held up to the trestle: its deck climbs from the levee's top)
        return h * min(1.0, gap / RING_EASE)

    def trench_depth(st, s):
        """How far the cut's floor is under the land at s: down over RING_CUT_RAMP from each end."""
        return -st["height"][0] * max(0.0, min(1.0, (s - st["from"]) / RING_CUT_RAMP, (st["to"] - s) / RING_CUT_RAMP))
    trenches = [st for st in STRETCHES if st["level"] == "trench"]
    viaducts = [st for st in STRETCHES if st["level"] == "viaduct"]
    for st in trenches:                  # the cut's places: its ends, and no more than RING_CUT_STEP apart
        parts = int(math.ceil((st["to"] - st["from"]) / RING_CUT_STEP))
        for k in range(parts + 1):
            station(ring, st["from"] + (st["to"] - st["from"]) * k / parts)
    by_name = {"ring": ring}
    for m in lay["motorways"]:
        w = way(m["name"], Curve(through([tuple(p) for p in m["run"]])), dict(MOTORWAY, lanes=m["lanes"], speed=m["speed"]), 0 if "sunken" in m else 1)
        by_name[m["name"]] = w
    sunken = [m for m in lay["motorways"] if "sunken" in m][0]
    cut_from, cut_to = sunken["sunken"]

    def cut(p):
        """How far the cutting goes down at a place on the sunken motorway."""
        return CUT_DEPTH * smooth(cut_from, cut_from + CUT_LEAD, p[0]) * (1.0 - smooth(cut_to - CUT_LEAD, cut_to, p[0]))

    # The circle and its avenues. Traffic keeps right, so it goes round against the clock.
    cx, cz = (snap_corner(v) for v in lay["circle"]["at"])      # on the nearest corner, [-2, -4]: the avenues are then exact diagonals of the squares
    circle_mid = (cx, cz)                                         # (cx and cz are used again below, for the towns)
    places = 19
    radius = 62.0
    # Nineteen even places leave none nearer due west than 10.2 m, and the west axis ran to it past the corner of the
    # Circle's shop front, 2 m from the corner to the road's middle line. So the ninth place stands nearer due west, those
    # between it and the sixth and the eighteenth spread evenly, and the rest as they were.
    even = 360.0 / places
    round_at = [n * even for n in range(places)]
    for n in range(6, 17):
        round_at[n] = (5 * even + (n - 5) * (CIRCLE_WEST - 5 * even) / 4 if n <= 9 else
                       CIRCLE_WEST + (n - 9) * (17 * even - CIRCLE_WEST) / 8)
    round_pts = [(round(cx + radius * math.cos(math.radians(-a)), 1), round(cz + radius * math.sin(math.radians(-a)), 1)) for a in round_at]
    circle = way("circle", Curve(round_pts, True), {"kind": "avenue", "closed": True, "lanes": 2, "parking": CIRCLE_PARKING, "one_way": True, "speed": 8, "rank": 2}, 9)
    for n in range(places):
        station(circle, circle["curve"].s[n], round_pts[n])
    taken = set()

    def off_circle(towards):
        want = math.atan2(towards[1] - cz, towards[0] - cx)
        order = sorted(range(places), key=lambda n: abs((math.atan2(round_pts[n][1] - cz, round_pts[n][0] - cx) - want + math.pi) % (2 * math.pi) - math.pi))
        n = [n for n in order if n not in taken][0]
        taken.add(n)
        return round_pts[n]

    reach = lay["circle"]["avenues"] * math.sqrt(0.5)
    for name, sx, sz in (("north_east", 1, -1), ("south_east", 1, 1), ("south_west", -1, 1), ("north_west", -1, -1)):
        # the avenue ends on the corner of the 100 m squares nearest to where its diagonal ends
        end = ((round((cx + sx * reach) / CELL + 0.5) - 0.5) * CELL, (round((cz + sz * reach) / CELL + 0.5) - 0.5) * CELL)
        start = off_circle(end)
        corners = [(end[0] - sx * CELL * k, end[1] - sz * CELL * k) for k in range(PLAT_DIAGONAL - 1, -1, -1)]     # every place after the first on a corner: it meets the streets there
        w = way("avenue_" + name, Curve([start] + corners), {"kind": "avenue", "lanes": 4, "speed": 14, "rank": 2,
                                                              "look": {"name": SUBURB, "beyond": [cx, cz, SUBURB_BEYOND]}}, 9)
        station(w, 0.0, start)
        for p in corners:
            station(w, dist(start, corners[0]) + dist(corners[0], p), p)
        by_name[w["name"]] = w
    # The four axes brought into the circle (Windows 37): each axis (a main road on the
    # squares' lines) stops on the corner 100 m out, and a short way of its own carries it on
    # to the circle's nearest free place. The squares either side are not listed, so no
    # street lies under it. Rank 1, as the axes: traffic coming in gives way to the circle.
    for name, dx, dz in (("north", 0, -1), ("east", 1, 0), ("south", 0, 1), ("west", -1, 0)):
        end = (cx + dx * CELL, cz + dz * CELL)
        start = off_circle(end)
        w = way("axis_" + name, Curve([start, end]), {"kind": "avenue", "lanes": 2, "speed": 11, "rank": 1}, 9)
        station(w, 0.0, start)
        station(w, dist(start, end), end)
        by_name[w["name"]] = w
    old = lay["old_highway"]
    start = by_name["avenue_north_west"]["curve"].p[-1]          # the old highway comes into town as the north-west avenue
    # NAM-124: it is driven fast, so it is wider than the country roads: 4.25 m lanes and 1.5 m of shoulder, its alone.
    highway = way(old["name"], Curve(through([start] + [tuple(p) for p in old["run"][1:]])), {"kind": "country", "lanes": old["lanes"], "speed": old["speed"], "rank": 2, "lane_width": 4.25, "shoulder": 1.5}, 3)
    station(highway, 0.0, start)
    by_name[old["name"]] = highway

    # The country roads: a line every 1600 m each way, on the corners' lines, where there is room for one.
    motor_near = Near(250.0)
    for name in [m["name"] for m in lay["motorways"]]:
        c = by_name[name]["curve"]
        s = 0.0
        while s <= c.length:
            motor_near.put(c.at(s), name)
            s += 25.0
    span = int(min(-west, east) // grid)
    nodes = {(a, b): (a * grid - CELL / 2, b * grid - CELL / 2) for a in range(-span, span + 1) for b in range(-span, span + 1)}

    def room(a, b):
        """Is there room for a country road from a to b? Not through the ring, the reservoir or the airport, not along a motorway or a river."""
        line = straight(a, b, 20.0)
        wet = 0
        for p in line:
            if in_ring(p, 300.0) or in_lake(p, 250.0) or dist(p, lay["airport"]["at"]) < 900.0:
                return False
            if river_near.nearest(p)[0] < 110.0:
                wet += 1
        if wet * 20.0 > 450.0:
            return False
        if any(river_near.nearest(p)[0] < 200.0 for p in line[:9] + line[-9:]):
            return False                         # a crossroads is not put on a bridge
        along = [p for p in line if motor_near.nearest(p)[0] < 250.0]
        if along:
            for m in lay["motorways"]:
                c = by_name[m["name"]]["curve"]
                for n in range(len(c.p) - 1):
                    if abs(c.p[n][0] - a[0]) > 2500 and abs(c.p[n][1] - a[1]) > 2500:
                        continue
                    hit = meet(a, b, c.p[n], c.p[n + 1])
                    if hit:
                        t = unit(sub(c.p[n + 1], c.p[n]))
                        if abs(dot(t, unit(sub(b, a)))) < math.cos(math.radians(45.0)) and 300.0 < hit[0] * dist(a, b) < dist(a, b) - 300.0:
                            return True          # it crosses the motorway squarely enough for a bridge, and clear of its crossroads
            return False
        return True

    country = []
    for across in (True, False):
        for line_n in range(-span, span + 1):
            chain = []
            parts = 0
            for step_n in range(-span, span + 1):
                here = (step_n, line_n) if across else (line_n, step_n)
                after = (step_n + 1, line_n) if across else (line_n, step_n + 1)
                ok = after in nodes and room(nodes[here], nodes[after])
                if not chain and ok:
                    chain = [here]
                if chain and ok:
                    chain.append(after)
                if chain and not ok:
                    parts += 1
                    a, b = nodes[chain[0]], nodes[chain[-1]]
                    pts = straight(a, b, CELL)
                    c = Curve(pts)
                    w = way("%s_%d_%d" % ("row" if across else "col", line_n, parts), c, {"kind": "country", "lanes": 2, "speed": 20, "rank": 1}, 4,
                            soft=[c.s[n] for n in range(len(pts))])
                    w["line"] = line_n
                    for node in chain:
                        station(w, dist(a, nodes[node]), nodes[node])
                    country.append(w)
                    chain = []

    # Each town gets a short cross of streets on the corner lines at its centre, and a link
    # to the nearest hard place of a country road so it joins the net.
    def would_be_land(p):
        """Land height at p from natural() plus the river-bed overlay on nearby corners."""
        fx, fz = p[0] / CELL + 0.5, p[1] / CELL + 0.5
        i, j = int(math.floor(fx)), int(math.floor(fz))
        tx_, tz_ = fx - i, fz - j
        def at_corner(ci, cj):
            p_c = ((ci - 0.5) * CELL, (cj - 0.5) * CELL)
            if river_near.nearest(p_c)[0] <= RIVER_REACH:
                return RIVER_BED
            return natural(p_c)
        a_, b_, c_, d_ = at_corner(i, j), at_corner(i + 1, j), at_corner(i, j + 1), at_corner(i + 1, j + 1)
        return (a_ * (1 - tx_) + b_ * tx_) * (1 - tz_) + (c_ * (1 - tx_) + d_ * tx_) * tz_

    def dry_line(a_end, b_end, clear=120.0):
        fine = straight(a_end, b_end, 10.0)
        for p in fine:
            if would_be_land(p) < WATER + DRY:
                return False
            if motor_near.nearest(p)[0] < clear:
                return False
            if in_ring(p, 300.0) or in_lake(p, 250.0):
                return False
        return True
    def water_once(a_end, b_end):
        """True when the line from a_end to b_end crosses water exactly once, with dry land at
        least TOWN_BRIDGE["bank"] metres long at each end, and keeps clear of the motorways,
        the ring and the lake."""
        fine = straight(a_end, b_end, 10.0)
        wet = [would_be_land(p) < WATER + 1.0 for p in fine]
        for p in fine:
            if motor_near.nearest(p)[0] < 120.0 or in_ring(p, 300.0) or in_lake(p, 250.0):
                return False
        for o in ways:                           # and crosses no road already made (a crossing would want a junction)
            q = o["curve"].p
            for n in range(len(q) - 1):
                hit = meet(a_end, b_end, q[n], q[n + 1])
                if hit and 1.0 < hit[0] * dist(a_end, b_end) < dist(a_end, b_end) - 1.0:
                    return False
        spans = sum(1 for k in range(1, len(wet)) if wet[k] and not wet[k - 1])
        edge = int(TOWN_BRIDGE["bank"] / 10.0)
        return spans == 1 and not any(wet[:edge]) and not any(wet[-edge:])
    def on_grid_line(v):
        return abs((v + CELL / 2) - round((v + CELL / 2) / grid) * grid) < 1.0
    town_ends = {}          # a town's centre and its streets' ends, for Lake Road and Quarry Road (below)
    for t in lay["towns"]:
        name = t["name"]
        if name == "lake_town":
            # Keep only the driveway from the roundabout to the service road (602).
            c = Curve(straight((7650., -5250.), (7950., -4850.), CELL))
            link = way("lake_town_link", c, {"kind": "country", "lanes": 2, "speed": 14, "rank": 1}, 4,
                       soft=c.s[1:-1])
            station(link, 0., c.p[0])
            station(link, c.length, c.p[-1])
            continue
        tx0, tz0 = snap_corner(t["at"][0]), snap_corner(t["at"][1])
        # A mill town sits on the river's bank, so nudge the centre to the nearest corner on
        # ground that is clear of the river bed and not on a country-road line.
        tx, tz = tx0, tz0
        def streets_fit(cx, cz):     # one of its two streets, at the shorter length, is on dry land (B1)
            return dry_line((cx - CELL, cz), (cx + CELL, cz)) or dry_line((cx, cz - CELL), (cx, cz + CELL))
        best_d = 1e9 if (on_grid_line(tx0) or on_grid_line(tz0) or would_be_land((tx0, tz0)) < WATER + 3.0 or not streets_fit(tx0, tz0)) else 0.0
        if best_d > 0:
            for di in range(-8, 9):
                for dj in range(-8, 9):
                    cx, cz = tx0 + di * CELL, tz0 + dj * CELL
                    if on_grid_line(cx) or on_grid_line(cz):
                        continue
                    if would_be_land((cx, cz)) < WATER + 3.0:
                        continue
                    d = math.hypot(di, dj)
                    if d < best_d and streets_fit(cx, cz):
                        best_d, tx, tz = d, cx, cz
            if best_d >= 1e9:
                continue                                    # no clear spot: skip this town
        plan = TOWN_PLANS.get(name, {})
        built_any = False
        street_ends = []
        for axis in ("ew", "ns"):
            for half in (CELL * 2.0, CELL * 1.0):
                if axis == "ew":
                    a_end, b_end = (tx - half, tz), (tx + half, tz)
                else:
                    a_end, b_end = (tx, tz - half), (tx, tz + half)
                if not (box[0] < a_end[0] and b_end[0] < box[2] and box[1] < a_end[1] and b_end[1] < box[3]):
                    continue
                if not dry_line(a_end, b_end):
                    continue
                pts = straight(a_end, b_end, CELL)
                c = Curve(pts)
                w = way("%s_street_%s" % (name, axis), c,
                        {"kind": plan.get("arms", "country"), "lanes": 2, "speed": 11, "rank": 1}, 4,
                        soft=[c.s[n] for n in range(1, len(pts) - 1)])
                station(w, 0.0, pts[0])
                station(w, c.s[len(pts) // 2], (tx, tz))
                station(w, c.length, pts[-1])
                street_ends += [pts[0], pts[-1]]
                built_any = True
                break
        if not built_any:
            continue
        town_ends[name] = ((tx, tz), list(street_ends))
        # A link from the town to the nearest hard place of a country road: from its centre, or
        # from the end of one of its streets where that is LINK_CENTRE times nearer; one that meets both ends at
        # LINK_ARMS degrees or more from every other arm there (the junction rule, J7: two arms
        # nearer than 30 degrees are the map's fault, which the junction cut cannot make right).
        def arms_from(p, own=None):
            out = []
            for other in country + ([own] if own else []):
                for s_, q in other["hard"].items():
                    if dist(p, q) <= 1.0:
                        c_ = other["curve"]
                        if s_ < c_.length - 0.5 or c_.closed:
                            out.append(c_.tan(s_ + 0.5))
                        if s_ > 0.5 or c_.closed:
                            out.append(mul(c_.tan(s_ - 0.5), -1.0))
            return out
        def apart(v, arms):
            return min([math.degrees(math.acos(max(-1.0, min(1.0, v[0] * a[0] + v[1] * a[1])))) for a in arms] or [180.0])
        nearest = min([dist((tx, tz), p) for cr in country for p in cr["hard"].values()] or [1e9])
        if nearest < CELL * 2.0 + 50.0 or nearest > 3500.0:
            continue                                        # as before J7: too near a road to want a link, or too far for one
        centre_arms = [unit(sub(e, (tx, tz))) for e in street_ends]
        starts = [((tx, tz), centre_arms)] + [(e, [unit(sub((tx, tz), e))]) for e in street_ends]
        if plan.get("link_from") == "west":         # a planned town is met at its west street's end only (F3)
            starts = [s for s in starts[1:] if s[0] == (tx - CELL * 2.0, tz)]
        best_d, best_p, best_from = 1e9, None, None
        for n_start, (start, s_arms) in enumerate(starts):
            if n_start == 1 and best_p is not None:
                best_d /= LINK_CENTRE                       # the centre's link stands (as before J7) unless a street's end is much nearer
            for cr in country:
                for s_, p in cr["hard"].items():
                    d = dist(start, p)
                    if d >= best_d or d < CELL * 2.0 + 50.0 or d > 3500.0 or d < 1.0:
                        continue
                    out = unit(sub(p, start))
                    if apart(out, s_arms) < LINK_ARMS or apart(mul(out, -1.0), arms_from(p)) < LINK_ARMS:
                        continue
                    if not dry_line(start, p, clear=120.0):
                        continue
                    best_d, best_p, best_from = d, p, start
        if best_p is None:
            continue
        pts = straight(best_from, best_p, CELL)
        if name in LINK_LINES:
            line = LINK_LINES[name]
            drawn = [min(range(len(pts)), key=lambda n: dist(pts[n], line[k])) for k in (0, -1)]
            if any(dist(pts[n], line[k]) > 0.2 for n, k in zip(drawn, (0, -1))):
                raise SystemExit("LINK_LINES: %s's link no longer runs by %s and %s: draw its last stretch again" % (name, line[0], line[-1]))
            pts[min(drawn):max(drawn) + 1] = line if drawn[0] < drawn[1] else line[::-1]
        c = Curve(pts)
        w = way("%s_link" % name, c, {"kind": "country", "lanes": 2, "speed": 14, "rank": 1}, 4,
                soft=[c.s[n] for n in range(1, len(pts) - 1)])
        station(w, 0.0, pts[0])
        station(w, c.length, pts[-1])
        # A town on a river's bank is joined across it as well (TOWN_BRIDGE; DEVLOG, Windows 14
        # left it for later): from the end of its own street nearest the far bank, straight to
        # the nearest hard place of a country road there. The deck rule below makes the water
        # span a bridge, so the line only has to cross water once, well clear of both its ends.
        if t["kind"] not in TOWN_BRIDGE["kinds"]:
            continue
        best = None
        for start in street_ends:
            for cr in country:
                for s_, p in cr["hard"].items():
                    d = dist(start, p)
                    if not (TOWN_BRIDGE["least"] <= d <= TOWN_BRIDGE["most"]) or (best and d >= best[0]):
                        continue
                    if water_once(start, p):
                        best = (d, start, p)
        if best is None:
            continue
        pts = straight(best[1], best[2], CELL)
        c = Curve(pts)
        w = way("%s_bridge" % name, c, {"kind": "country", "lanes": 2, "speed": TOWN_BRIDGE["speed"], "rank": 1}, 4,
                soft=[c.s[n] for n in range(1, len(pts) - 1)])
        station(w, 0.0, pts[0])
        station(w, c.length, pts[-1])

    # Lake Road and Quarry Road (DEVLOG, Windows 57, Part 1's radials; item 244, Windows 158's default 3,
    # taken 2026-12-08): two of the town roads older than the ring, built as country roads from
    # RADIAL_INSIDE inside the ring of 1968 out to the country roads by their town (RADIAL_END), along
    # the layout's line (`radials`), bent at RADIAL_VIA. Inside the ring they wait for the fill (step 7), which carries them
    # on to the plat. Each passes under the ring, joined to it by its ramps (as a motorway is, below).
    if RING_1968:
        for rd in lay["radials"]:
            if rd["name"] not in RADIAL_VIA:
                continue
            a, b = tuple(rd["run"][0]), tuple(rd["run"][-1])
            rc = ring["curve"]
            hit = None
            for n in range(len(rc.p)):
                m_ = meet(a, b, rc.p[n], rc.p[(n + 1) % len(rc.p)])
                if m_:
                    hit = add(a, mul(sub(b, a), m_[0]))
                    break
            assert hit is not None, rd["name"]
            end = RADIAL_END[rd["name"]]
            on = [cr for cr in country if abs(dist(cr["curve"].p[0], end) + dist(end, cr["curve"].p[-1]) - cr["curve"].length) < 0.5]
            assert on, ("not on a country road", rd["name"], end)
            end = station(on[0], dist(on[0]["curve"].p[0], end), end)        # (a country road is straight: a corner, or a new meeting on it)
            corners = [add(hit, mul(unit(sub(b, a)), -RADIAL_INSIDE[rd["name"]]))] + [tuple(v) for v in RADIAL_VIA[rd["name"]]] + [end]
            pts, _ = filleted(corners, [RADIAL_BEND] * (len(corners) - 2), CELL)
            pts = [(round(p[0], 1), round(p[1], 1)) for p in pts]
            c = Curve(pts)
            w = way(rd["name"], c, {"kind": "country", "lanes": rd["lanes"], "speed": 20, "rank": 1}, 1,
                    soft=[c.s[n] for n in range(1, len(pts) - 1)])        # (level 1: the ring passes over it, with its ramps down to it)
            w["radial"] = True
            station(w, 0.0, pts[0])
            station(w, c.length, pts[-1])
            by_name[rd["name"]] = w

    # The street bridges over the main river to the west side (WEST_BRIDGES): each from a corner
    # of the plat's edge road to a corner of the west side's streets, where the game joins it.
    street_bridges = set()
    for spec in WEST_BRIDGES:
        A = ((spec["from"][0] - 0.5) * CELL, (spec["from"][1] - 0.5) * CELL)
        B = ((spec["to"][0] - 0.5) * CELL, (spec["to"][1] - 0.5) * CELL)
        pts = straight(A, B, CELL)
        c = Curve(pts)
        w = way(spec["name"], c, {"kind": "avenue", "lanes": 2, "speed": 11, "rank": 2, "look": SUBURB}, 4,
                soft=[c.s[n] for n in range(1, len(pts) - 1)])
        station(w, 0.0, A)
        station(w, c.length, B)
        w["lead"] = 20.0        # its deck starts 20 m before the water, not 40: the canal is 100 m from the corner it starts on
        street_bridges.add(spec["name"])

    # The crescent (CRESCENT): an arc from street corner to street corner through the north-east
    # side's unlisted squares; its places are every STEP metres or less between its two ends.
    band = crescent_squares(CRESCENT)
    for (bi, bj) in band:
        for part in (NORTH, PLAT, EAST, SOUTH, WEST, NORTH_EAST):
            di, dj = bi - part["origin"][0], bj - part["origin"][1]
            if 0 <= dj < len(part["rows"]) and 0 <= di < len(part["rows"][0]):
                assert part["rows"][dj][di] == ".", ("a listed square on the crescent", bi, bj)
    A = ((CRESCENT["from"][0] - 0.5) * CELL, (CRESCENT["from"][1] - 0.5) * CELL)
    B = ((CRESCENT["to"][0] - 0.5) * CELL, (CRESCENT["to"][1] - 0.5) * CELL)
    c = Curve(arc_between(A, B, CRESCENT["leaves"]))
    w = way(CRESCENT["name"], c, CRESCENT["props"], 4)
    station(w, 0.0, A)
    station(w, c.length, B)
    street_bridges.add(CRESCENT["name"])        # it ends on street corners: one net with the circle, as the street bridges

    # A maintenance road from the lake link to the
    # concrete deck's east apron. The dam itself carries no through traffic.
    access = Curve([(6488., -5450.), (6600., -5450.), (6750., -5435.), (6970., -5400.),
                    (7200., -5320.), (7420., -5260.), (7560., -5250.), (7650., -5250.)])
    drive = way("damhead_service", access, {"kind": "country", "lanes": 2, "speed": 9, "rank": 1}, 4)
    drive["most"] = 30.0
    # Item 602: the lake-side ramp off the service road, down to the parking under East 1 (BRANCHES_LAKE_RAMP).
    def _on(n):            # the place on the service road's stretch n nearest the ramp's top
        a_, b_ = access.p[n], access.p[n + 1]
        ab_ = sub(b_, a_)
        return add(a_, mul(ab_, max(0.0, min(1.0, dot(sub(BRANCHES_RAMP_PLAN[0], a_), ab_) / dot(ab_, ab_)))))
    lake_top = min((_on(n) for n in range(len(access.p) - 1)), key=lambda q: dist(q, BRANCHES_RAMP_PLAN[0]))
    lake_way = way("branches_lake_ramp", Curve([lake_top] + BRANCHES_RAMP_PLAN[1:]),
               {"kind": "country", "lanes": 2, "speed": 7, "rank": 1}, 4)
    lake_way["most"] = 30.0

    def project(c, p):
        """How far along c is the point of it nearest p."""
        best = (1e18, 0.0)
        for n in range(len(c.p) - 1):
            a, b = c.p[n], c.p[n + 1]
            ab = sub(b, a)
            L = dot(ab, ab)
            t = 0.0 if L == 0 else min(1.0, max(0.0, dot(sub(p, a), ab) / L))
            q = add(a, mul(ab, t))
            d = dist(p, q)
            if d < best[0]:
                best = (d, c.s[n] + t * (c.s[n + 1] - c.s[n]))
        return best[1]

    if RING_1968:
        # Meet Quarry Road at right angles. At the canopy's west end the lane
        # clears both the pump island and parked car (tools/make_omni_mart.py).
        quarry = next(w["curve"] for w in ways if w["name"] == "quarry_road")
        apron = (2221.4, 1554.7)  # 11.8 m across and 3.4 m forward in the station frame
        junction = quarry.at(project(quarry, apron))
        way("omni_mart_access", Curve([junction, apron]),
            {"kind": "country", "lanes": 2, "speed": 6, "rank": 1}, 4)
        # walabys_entry runs on across the apron to 6 m short of the canopy (its north edge at z 5388 since
        # Windows 524), in the lane between the islands at x 758.6 and 767.8 (walaby, 2026-12-19: "Run the
        # road to the pumps"); it stopped at z 5170 before, 218 m of bare apron short.
        for name, run in [("walabys_entry", [(765., 4750.), (765., 5382.)]),
                          ("walabys_service", [(1550., 5600.), (1030., 5600.)])]:
            drive = way(name, Curve(run), {"kind": "country", "lanes": 2, "speed": 9, "rank": 1}, 4)
            drive["most"] = 30.0

    # Where they cross.
    curves = {w["name"]: w["curve"] for w in ways if w["level"] < 9}
    ramps = []
    said = []

    def dry(pts, reach=200.0):
        return all(river_near.nearest(p)[0] > reach and not in_lake(p, 300.0) for p in pts)

    def interchange(upper, su, lower, sl, d_upper, d_lower, speed, must, partial=False, reach=200.0, only=None, tops=None, noses=False):
        """Four ramps, one in each quarter of a crossing, each a right turn, every place more than
        reach from a river's middle. partial: the ramps that would stand nearer are left out, and two
        or more are enough (a half junction)."""
        arms = [(upper, su, 1, d_upper), (upper, su, -1, d_upper), (lower, sl, 1, d_lower), (lower, sl, -1, d_lower)]
        made = []
        for a, sa, side_a, da in arms:
            for b, sb, side_b, db in arms:
                if a is b:
                    continue
                if only is not None and not only(a, side_a, b, side_b):
                    continue
                going = mul(a["curve"].tan(sa), -side_a)                # towards the crossing, along a
                if dot(mul(b["curve"].tan(sb), side_b), right_of(going)) <= 0:
                    continue                                            # that would be a left turn
                s0, s3 = sa + side_a * da, sb + side_b * db
                if not a["curve"].closed and not (0 < s0 < a["curve"].length) or not b["curve"].closed and not (0 < s3 < b["curve"].length):
                    if partial:
                        continue            # (an arm past a road's end: Quarry Road begins at the ring)
                    assert not must, (a["name"], b["name"])
                    return False
                p0, p3 = a["curve"].at(s0), b["curve"].at(s3)
                on_ring = RING_1968 and (a is ring or b is ring) or noses     # (noses: the ring's straight gore noses, item 647)
                leave_a = (math.radians(25.0) if min(da, db) < 300.0 else RING_RAMP_LEAVES) if on_ring else RAMP_LEAVES
                leave_b = (math.radians(25.0) if min(da, db) < 300.0 else RING_RAMP_LEAVES) if on_ring else RAMP_LEAVES
                t0 = turned(mul(a["curve"].tan(s0), -side_a), leave_a)
                t3 = turned(mul(b["curve"].tan(s3), side_b), -leave_b)
                if tops is not None:            # the ramp's top meets a roundabout's place square on, not the road
                    if a is upper:
                        p0, t0 = tops(p0, p3)
                    if b is upper:
                        p3, t3 = tops(p3, p0)
                        t3 = mul(t3, -1.0)
                def make_ring_ramp(pa, pb, ta, tb):
                    w0 = (47.0 if min(da, db) < 300.0 else 63.0) if a["props"]["kind"] == "motorway" else 28.0
                    w3 = (47.0 if min(da, db) < 300.0 else 63.0) if b["props"]["kind"] == "motorway" else 28.0
                    den = ta[0] * tb[1] - ta[1] * tb[0]
                    if abs(den) > 1e-6:
                        wx, wz = pb[0] - pa[0], pb[1] - pa[1]
                        u0 = (wx * tb[1] - wz * tb[0]) / den
                        u3 = (ta[0] * wz - ta[1] * wx) / den
                        turn = abs(math.atan2(ta[0] * tb[1] - ta[1] * tb[0], dot(ta, tb)))
                        th = math.tan(turn / 2.0)
                        if u0 > 26.0 and u3 > 26.0 and th > 0.03:
                            rad0 = max(86.0, (u0 - w0) / th)
                            rad3 = max(86.0, (u3 - w3) / th)
                            rad = min((min(u0, u3) - 23.0) / th, min(rad0, rad3))
                            if rad >= 86.0 and u0 - rad * th >= 22.0 and u3 - rad * th >= 22.0:
                                apex = add(pa, mul(ta, u0))
                                fpts, _ = filleted([pa, apex, pb], [rad], 5.0)
                                return fpts, min(w0, u0 - rad * th), min(w3, u3 - rad * th)
                    return bend(pa, ta, pb, tb), 0.0, 0.0
                if on_ring:
                    pts, _, _ = make_ring_ramp(p0, p3, t0, t3)
                else:
                    pts = bend(p0, t0, p3, t3)
                if not dry(pts, reach):
                    if partial:
                        continue
                    assert not must, "a ramp from %s to %s would stand in water" % (a["name"], b["name"])
                    return False
                made.append((a, s0, b, s3, pts, on_ring, t0, t3))
        if partial and len(made) < 2 and not must:
            return False
        assert len(made) == 4 or partial and len(made) >= 2, (upper["name"], lower["name"], len(made))
        for a, s0, b, s3, pts, on_ring, t0, t3 in made:
            first = pts[0] if tops is not None and a is upper else station(a, s0)
            last = pts[-1] if tops is not None and b is upper else station(b, s3)
            if on_ring:
                rpts, n0, n3 = make_ring_ramp(first, last, t0, t3)
                c = Curve(rpts)
            else:
                n0 = n3 = 0.0
                c = Curve([first] + pts[1:-1] + [last])
            n = 1 + sum(r["name"].startswith("%s_to_%s_" % (a["name"], b["name"])) for r in ramps)
            r = way("%s_to_%s_%d" % (a["name"], b["name"], n), c, {"kind": "ramp", "lanes": 1, "one_way": True, "speed": speed, "rank": 1}, 9)
            if on_ring:
                r["most"] = 64.0        # keep each 47-63 m straight gore nose unsplit while subdividing curves cleanly
                if n0 >= 22.0 and c.length - n0 - n3 >= 22.0:
                    station(r, n0)
                if n3 >= 22.0 and c.length - n0 - n3 >= 22.0:
                    station(r, c.length - n3)
            station(r, 0.0, first)
            station(r, c.length, last)
            ramps.append(r)
        return True

    roundabout_exits = {}
    for na, sa, nb, sb, where in crossings(curves):
        a, b = [w for w in ways if w["name"] == na][0], [w for w in ways if w["name"] == nb][0]
        kinds = (a["props"]["kind"], b["props"]["kind"])
        if set(kinds) <= {"country", "main_street"}:      # (a planned town's streets are main streets, met by country roads: TOWN_PLANS)
            p = station(a, sa, where)                   # they join: the same place in both
            station(b, sb, p)
            continue
        upper, su, lower, sl = (a, sa, b, sb) if a["level"] > b["level"] else (b, sb, a, sa)
        assert upper["level"] != lower["level"], (na, nb)
        upper["over"].append((su, lower, sl))
        lower["under"].append(sl)
        if upper["props"]["kind"] == "motorway":
            # (the ring of 1968 crosses the east-west motorway at its east junction 70 m from where that
            # crosses the east river, and the ring crosses the river 108 m on: no ramp there keeps off the
            # water, so the ring passes over with none until its line moves; item 244, under "Back to Claudia")
            if upper is not ring:
                interchange(upper, su, lower, sl, 350.0, 350.0, 20, True)
            elif not interchange(upper, su, lower, sl, 350.0, 350.0, 20, False):
                if interchange(upper, su, lower, sl, 350.0, 350.0, 20, False, reach=RING_RAMP_RIVER):
                    said.append("%s joins %s with its ramps %.0f m or more from a river" % (upper["name"], lower["name"], RING_RAMP_RIVER))
                elif interchange(upper, su, lower, sl, RING_RAMP_SHORT, RING_RAMP_SHORT, 20, False, reach=RING_RAMP_RIVER):
                    said.append("%s joins %s with short ramps (%.0f m along each way), %.0f m or more from a river" % (upper["name"], lower["name"], RING_RAMP_SHORT, RING_RAMP_RIVER))
                elif interchange(upper, su, lower, sl, 350.0, 350.0, 20, False, partial=True, reach=RING_RAMP_RIVER):
                    said.append("%s joins %s with a half junction (the ramps nearer a river left out)" % (upper["name"], lower["name"]))
                else:
                    said.append("%s passes over %s with no junction (every ramp would stand by a river)" % (upper["name"], lower["name"]))
        elif upper is highway:
            interchange(upper, su, lower, sl, 240.0, 300.0, 16, True)

        elif (upper["name"], lower["name"]) in (EAST_END, ROAD_STOP):
            crossing = (upper["name"], lower["name"])
            roundabout_exits[crossing] = (upper, su)
            if crossing == ROAD_STOP:
                # Keep the old mouths as places so the motorway's spacing stays fixed.
                for side in (-1, 1):
                    station(lower, sl + side * 350.0)
                continue
            # The old East End mouth stays a hard place on East-West.
            mc = lower["curve"]
            n = min(range(len(mc.p) - 1), key=lambda i: dist(mc.p[i], EAST_END_MOUTH))
            lo, hi = mc.s[max(0, n - 1)], mc.s[min(len(mc.p) - 1, n + 1)]
            for _ in range(60):             # the place along East-West nearest EAST_END_MOUTH
                m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
                if dist(mc.at(m1), EAST_END_MOUTH) < dist(mc.at(m2), EAST_END_MOUTH):
                    hi = m2
                else:
                    lo = m1
            assert dist(mc.at(lo), EAST_END_MOUTH) < 0.1, ("EAST_END_MOUTH is not on East-West", mc.at(lo))
            station(lower, lo)
            said.append("%s meets %s at the east end: the western exit and entrance to Indiana's lengths, joined at the outer lane's edge, "
                        "a roundabout at each top %.0f m apart on raised ground (items 647, 660)" % (upper["name"], lower["name"], EAST_END_APART))
        elif (upper["name"], lower["name"]) in NO_JUNCTIONS:
            said.append("%s passes over %s with no junction (NO_JUNCTIONS)" % (upper["name"], lower["name"]))
        elif abs(upper.get("line", 0)) in DIAMONDS or (upper["name"], lower["name"]) in OWN_JUNCTIONS:
            if interchange(upper, su, lower, sl, 240.0, 350.0, 16, False):
                said.append("%s joins %s" % (upper["name"], lower["name"]))

    # The prison's road (item 350; walaby, 2026-12-09: "the prison doesn't need its own highway ramp, it
    # can use an access road from the robot factories exit"): from the robot works' junction, where its
    # north-west ramp leaves col_-4_2, west between the works' south fence and the motorway to the
    # prison's forecourt, where it ends. tools/make_prison.py holds its line (ROAD) and checks it.
    if make_prison.ROAD and make_prison.cells():
        col = [w for w in ways if w["name"] == make_prison.ROAD["from"]][0]
        start = min(col["hard"].values(), key=lambda q: dist(q, tuple(make_prison.ROAD["run"][0])))
        assert dist(start, tuple(make_prison.ROAD["run"][0])) < 1.0, ("the prison's road no longer starts on a place of", make_prison.ROAD["from"], start)
        pts = through([start] + [tuple(q) for q in make_prison.ROAD["run"][1:]], 10.0)
        c = Curve(pts)
        w = way(make_prison.ROAD["name"], c, {"kind": "country", "lanes": 2, "speed": make_prison.ROAD["speed"], "rank": 1}, 4)
        w["most"] = make_prison.ROAD["most"]     # places close enough that it keeps clear of the works' corner and bends into the forecourt
        station(w, 0.0, start)
        station(w, c.length, pts[-1])
        said.append("%s leaves %s at (%.0f, %.0f) for the prison's forecourt" % (w["name"], col["name"], start[0], start[1]))

    # Two slips between the plat's east edge and the north-south motorway's southbound side
    # (Windows 15, part 6): off it into the city from the north, out of the city onto it going
    # south. Each ends on a corner of the edge road, where the game joins it to the streets.
    ns = by_name["north_south"]
    def at_z(z):
        c = ns["curve"]
        return min((abs(c.p[n][1] - z), c.s[n]) for n in range(len(c.p)))[1]
    for name, z, corner_at, leaving in (("north_south_to_plat_1", PLAT["slips"]["off_z"], PLAT["slips"]["off_corner"], True),
                                        ("plat_to_north_south_1", PLAT["slips"]["on_z"], PLAT["slips"]["on_corner"], False)):
        s_m = at_z(z)
        on_m = ns["curve"].at(s_m)
        corner_p = ((corner_at[0] - 0.5) * CELL, (corner_at[1] - 0.5) * CELL)
        if leaving:         # it leaves to the right of the southbound side, and arrives at the corner going west
            pts = bend(on_m, turned(ns["curve"].tan(s_m), RAMP_LEAVES), corner_p, (-1.0, 0.0))
        else:               # it sets off east from the corner, turns on one arc, and joins from the right along a straight nose (item 638)
            t_in = turned(ns["curve"].tan(s_m), -RAMP_LEAVES)
            back = (on_m[1] - corner_p[1]) / t_in[1]           # from the motorway back along the nose's line to the edge road's line
            apex = sub(on_m, mul(t_in, back))
            nose = back - PLAT_SLIP_RADIUS * math.tan(math.acos(max(-1.0, min(1.0, t_in[0]))) / 2.0)
            assert nose >= PLAT_SLIP_NOSE, ("the Plat's on slip has too short a straight nose", nose)
            pts, _ = filleted([corner_p, apex, on_m], [PLAT_SLIP_RADIUS], 5.0)
        first = station(ns, s_m) if leaving else corner_p
        last = corner_p if leaving else station(ns, s_m)
        c = Curve([first] + pts[1:-1] + [last])
        r = way(name, c, {"kind": "ramp", "lanes": 1, "one_way": True, "speed": 16, "rank": 1}, 9)
        station(r, 0.0, first)
        if not leaving:
            station(r, c.length - nose)        # the nose, one straight stretch
        station(r, c.length, last)
        ramps.append(r)

    # The two bridges and their half diamonds (BRIDGES). Each bridge's places are set here, not
    # by the deck rule below: its deck is set for a street (BRIDGES' numbers), and its heights
    # are filled in once the land is known.
    made_bridges = []
    for spec in BRIDGES:
        A = ((spec["from"][0] - 0.5) * CELL, (spec["from"][1] - 0.5) * CELL)
        B = ((spec["to"][0] - 0.5) * CELL, (spec["to"][1] - 0.5) * CELL)
        u = unit(sub(B, A))
        M = by_name[spec["over"]]
        mc = M["curve"]
        hit = [(meet(A, B, mc.p[n], mc.p[n + 1]), n) for n in range(len(mc.p) - 1)]
        hit = [(h, n) for h, n in hit if h]
        assert len(hit) == 1, (spec["name"], len(hit))
        (t_b, t_m), n = hit[0]
        s_cross = t_b * dist(A, B)                                  # along the bridge
        s_m = mc.s[n] + t_m * (mc.s[n + 1] - mc.s[n])               # along the motorway
        M["under"].append(s_m)
        # the carriageway with the far side on its right, and which way along the motorway's run it goes
        sg = 1 if dot(sub(B, mc.at(s_m)), right_of(mc.tan(s_m))) > 0 else -1
        def going(s): return mul(mc.tan(s), sg)
        across = right_of(u) if dot(right_of(u), going(s_m)) > 0 else mul(right_of(u), -1)     # along the carriageway, at the bridge road
        # the bridge's places: its corner, the deck, the half diamond's meeting, the far corner
        lo, hi = s_cross - spec["reach"], s_cross + spec["reach"]
        parts = int(math.ceil((hi - lo) / DECK_STEP))
        deck = [lo + (hi - lo) * k / parts for k in range(parts + 1)]
        along = [0.0] + deck + [spec["meet"], dist(A, B)]
        assert all(along[k + 1] - along[k] >= 20.0 for k in range(len(along) - 1)), (spec["name"], along)
        pts = [add(A, mul(u, s)) for s in along]
        bw = way(spec["name"], Curve(pts), {"kind": "avenue", "lanes": 2, "speed": 11, "rank": 2, "look": SUBURB}, 9)
        for s, p in zip(along, pts):
            station(bw, s, p)
        J = station(bw, spec["meet"], pts[-2])
        # the half diamond
        off_name, on_name = spec["ramps"]
        s_off, s_on = s_m - sg * spec["off"], s_m + sg * spec["on"]
        tilt = math.radians(spec.get("tilt", 0.0))     # the ramps meet the bridge road this far from square, slanted towards the motorway
        arrive = unit(add(mul(across, math.cos(tilt)), mul(u, math.sin(tilt))))
        depart = unit(add(mul(across, math.cos(tilt)), mul(u, -math.sin(tilt))))
        for name, leaving, s_at in ((off_name, True, s_off), (on_name, False, s_on)):
            on_m = mc.at(s_at)
            if leaving:
                bent = bend(on_m, turned(going(s_at), RAMP_LEAVES), J, arrive)
                first, last = station(M, s_at), J
            else:
                bent = bend(J, depart, on_m, turned(going(s_at), -RAMP_LEAVES))
                first, last = J, station(M, s_at)
            c = Curve([first] + bent[1:-1] + [last])
            r = way(name, c, {"kind": "ramp", "lanes": 1, "one_way": True, "speed": 16, "rank": 1}, 9)
            r["most"] = 40.0        # an S-bend: places close enough that the run keeps its shallow leaving and joining
            station(r, 0.0, first)
            station(r, c.length, last)
            ramps.append(r)
        made_bridges.append((spec, bw, along, deck, s_cross, M, s_m))

    # The land: a height at every corner.
    H = {}
    for j in range(j_lo, j_hi + 1):
        for i in range(i_lo, i_hi + 1):
            H[(i, j)] = natural(((i - 0.5) * CELL, (j - 0.5) * CELL))
    # Level across every motorway (and down, for the cutting). A narrow road is left on the
    # land as it lies: levelling it would cut a step into every slope it runs along, and the
    # roads that cross it would have to climb that step.
    levelled = {}
    others_levelled = set()             # the corners another motorway levels: the ring's banks leave them be
    for w in ways:
        if w["props"]["kind"] != "motorway":
            continue
        mine = {}
        c = w["curve"]
        s = 0.0
        while s <= c.length:
            p = c.at(s)
            target = natural(p)
            if w["name"] == sunken["name"] and p[0] < TRUE_CUT_FROM + CELL:     # east of it the way is in a cut of its own (begun a square sooner, so the cut's first place is down on the lowered land)
                target = min(target, max(BANK, target - cut(p)))
            i0, j0 = int(math.floor(p[0] / CELL + 0.5)), int(math.floor(p[1] / CELL + 0.5))
            for di in (-1, 0, 1, 2):
                for dj in (-1, 0, 1, 2):
                    k = (i0 + di, j0 + dj)
                    d = math.hypot((k[0] - 0.5) * CELL - p[0], (k[1] - 0.5) * CELL - p[1])
                    if d <= LEVEL_REACH and k in H and (k not in mine or d < mine[k][0]):
                        mine[k] = (d, target)
            s += 10.0
        for k, (d, target) in mine.items():
            levelled[k] = min(levelled.get(k, 1e9), target)
        if w is not ring:
            others_levelled |= set(mine)
    H.update(levelled)
    # The rivers' beds.
    for k in H:
        if river_near.nearest(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL))[0] <= RIVER_REACH:
            H[k] = RIVER_BED
    # The levees (LEVEE), then the canal (CANAL), which is open to the river through them.
    held = set()
    for part in (NORTH, PLAT, EAST, SOUTH, WEST):
        for dj, row in enumerate(part["rows"]):
            for di, ch in enumerate(row):
                if ch != ".":
                    i, j = part["origin"][0] + di, part["origin"][1] + dj
                    held |= {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}
        for r in part["main_roads"]:
            for a, b in zip(r["run"], r["run"][1:]):
                for t in range(int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1):
                    held.add((a[0] + t * (b[0] > a[0]) - t * (b[0] < a[0]), a[1] + t * (b[1] > a[1]) - t * (b[1] < a[1])))
    on_bridges = set()          # a street bridge's line keeps the land as it was: its deck lands there, not on a levee
    for spec in WEST_BRIDGES:
        j = spec["from"][1]
        for i in range(min(spec["from"][0], spec["to"][0]), max(spec["from"][0], spec["to"][0]) + 1):
            on_bridges.add((i, j))
    levees = []
    for k in H:
        p = ((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)
        if k in held or k in levelled or k in on_bridges or not (LEVEE["z"][0] <= p[1] <= LEVEE["z"][1]) or not in_ring(p):
            continue
        d, name = river_near.nearest(p)
        if name == LEVEE["river"] and RIVER_REACH < d <= LEVEE["reach"]:
            H[k] = max(H[k], LEVEE["height"])
            levees.append(k)
    # The ring's banks and its levee (RING_EASE): each corner within LEVEL_REACH of it takes the land's
    # height at its nearest place on the ring plus the lift there, never lowered, and never under a
    # block or a main road, on a river's bed or a street bridge's line, or where another motorway levels it.
    nearest = {}
    c = ring["curve"]
    s = 0.0
    while s < c.length:
        p = c.at(s)
        i0, j0 = int(math.floor(p[0] / CELL + 0.5)), int(math.floor(p[1] / CELL + 0.5))
        for di in (-1, 0, 1, 2):
            for dj in (-1, 0, 1, 2):
                k = (i0 + di, j0 + dj)
                d = math.hypot((k[0] - 0.5) * CELL - p[0], (k[1] - 0.5) * CELL - p[1])
                if d <= LEVEL_REACH and k in H and (k not in nearest or d < nearest[k][0]):
                    nearest[k] = (d, s, p)
        s += 10.0
    banked = []
    for k, (d, s, p) in nearest.items():
        lift = ring_lift(s)
        if lift <= 0.0 or k in held or k in on_bridges or k in others_levelled:
            continue
        if river_near.nearest(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL))[0] <= RIVER_REACH:
            continue
        if natural(p) + lift > H[k]:
            H[k] = natural(p) + lift
            banked.append(k)
    if RING_1968:
        # Grade dry abutment corners within 150 m of the NW main-river bridge ends (ring[0] and ring[7]) up to 3.2 m.
        def _h_at(pt):
            fx, fz = pt[0] / CELL + 0.5, pt[1] / CELL + 0.5
            i, j = int(math.floor(fx)), int(math.floor(fz))
            tx, tz = fx - i, fz - j
            return (H[(i, j)] * (1 - tx) + H[(i + 1, j)] * tx) * (1 - tz) + (H[(i, j + 1)] * (1 - tx) + H[(i + 1, j + 1)] * tx) * tz
        wet_nw = [st for st in range(0, 801, 5) if _h_at(c.at(float(st))) < WATER + 1.0]
        if wet_nw:
            w_a, w_b = float(wet_nw[0]), float(wet_nw[-1])
            ab_ends = (c.at(max(0.0, w_a - 40.0)), c.at(min(c.length, w_b + 40.0)))
            for k, (d, s, p) in nearest.items():
                if k in held or k in on_bridges or k in others_levelled or w_a < s < w_b:
                    continue
                kp = ((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)
                if river_near.nearest(kp)[0] <= RIVER_REACH:
                    continue
                ab_d = min(dist(kp, ab_ends[0]), dist(kp, ab_ends[1]))
                if ab_d <= 150.0:
                    ab_t = 1.0 if ab_d <= 75.0 else ((150.0 - ab_d) / 75.0) ** 3
                    target = H[k] + (WATER + ABUTMENT - H[k]) * ab_t
                    if target > H[k]:
                        H[k] = target
                        if k not in banked:
                            banked.append(k)
    for k in CANAL["corners"]:
        assert tuple(k) not in held, ("the canal under a block or a main road", k)
        H[tuple(k)] = CANAL["bed"]
    # Keep the old ellipse only as the survey of the works and for unrelated road siting.
    old = {(x, z) for z in range(-57, -53) for x in range(60, 71) if in_lake((x * CELL, z * CELL))}
    reservoir = damhead_lake.basin(H, old, RESERVOIR)
    wet_cells = reservoir["cells"]
    # Carry the crest past the lip of the outflow valley, then climb the
    # east shoulder at most nine metres per hundred. Leave wet corners alone.
    for i, y in enumerate([34, 42, 50, 59, 68, 77, 85], start=68):
        for j in ([-54, -53] if i < 71 else [-54, -53, -52]):
            H[i, j] = y
    H[67, -53] = 18
    # Works yards graded level, as a real one is (item 543): each square's four corners at their mean,
    # so its pad keeps its height and the ground past the pad meets it (tools/make_mrmc.py graded).
    for i, j in make_mrmc.graded():
        four = [(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)]
        y = sum(H[k] for k in four) / 4.0
        for k in four:
            H[k] = y
    for k in H:
        H[k] = round(H[k], 1)
        assert H[k] > SEABED

    def land(p):
        fx, fz = p[0] / CELL + 0.5, p[1] / CELL + 0.5
        i, j = int(math.floor(fx)), int(math.floor(fz))
        tx, tz = fx - i, fz - j
        a, b, c, d = H[(i, j)], H[(i + 1, j)], H[(i, j + 1)], H[(i + 1, j + 1)]
        return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz

    # Bridges: over water, and over the roads below.
    def ease_climb(u):
        u = min(1.0, max(0.0, u))
        return 0.4 * u + 0.6 * (u * u * (3.0 - 2.0 * u))

    def deck_height(w, s):
        """The height of w's own deck at s, or None where it lies on the land."""
        for a, b, la, lb, rises, crowns in w["decks"]:
            if a - 1e-6 <= s <= b + 1e-6:
                base = la + (lb - la) * (s - a) / (b - a)
                for crown in crowns:            # B4: level at CROWN (or the banks' height) over the water, up to it from the ends
                    c0, c1 = crown[0], crown[1]
                    t0, t1 = (CROWN, CROWN) if len(crown) < 3 else crown[2]     # (the ring's trestle: its own top, from end to end)
                    if s < c0:
                        u = (s - a) / max(1e-9, c0 - a)
                        base = max(base, la + (t0 - la) * (ease_climb(u) if w is ring else u))
                    elif s > c1:
                        u = (b - s) / max(1e-9, b - c1)
                        base = max(base, lb + (t1 - lb) * (ease_climb(u) if w is ring else u))
                    else:
                        base = max(base, t0 + (t1 - t0) * (s - c0) / max(1e-9, c1 - c0))
                up = max([0.0] + [r * (ease_climb(1.0 - (abs(s - s0) - fl) / RISE_RUN) if w is ring else min(1.0, max(0.0, 1.0 - (abs(s - s0) - fl) / RISE_RUN))) for s0, r, fl in rises])
                return max(base + up, land(w["curve"].at(s)), WATER + BANK)
        return None

    def rise_flat(w, lower):
        """How far each side of its crossing a bridge is level: RISE_FLAT, or at the east end out to each ring (item 660)."""
        return EAST_END_FLAT if (w["name"], lower["name"]) == EAST_END else RISE_FLAT

    def height(w, s):
        y = deck_height(w, s)
        return y if y is not None else land(w["curve"].at(s))

    # The game takes a place within 1 m of a corner of the squares as that corner, at the
    # corner's height (core/ways.gd), so no place of a deck may sit on one: it would be pulled
    # down to the land or into the water.
    def by_corner(p, reach=2.5):
        return math.hypot(p[0] - (round(p[0] / CELL + 0.5) - 0.5) * CELL, p[1] - (round(p[1] / CELL + 0.5) - 0.5) * CELL) <= reach
    def off_corner(c, s, step):
        while by_corner(c.at(s)):
            s += step
        return s

    for w in sorted(ways, key=lambda w: w["level"]):
        c = w["curve"]
        def clear_of_hard(pos):
            return all(abs(have - pos) >= 24.0 for have in w["hard"])
        spans = []
        s, began = 0.0, None
        while s <= c.length:
            under = land(c.at(s)) < WATER + 1.0
            if under and began is None:
                began = s
            if not under and began is not None:
                ea, eb = began - w.get("lead", 40.0), s + w.get("lead", 40.0)
                if w is ring:   # carry levee river bridges onto the full levee top rather than landing inside the bank slope
                    while ea - 5.0 > 10.0 and ring_lift(ea) > 0.5 and land(c.at(ea)) < natural(c.at(ea)) + ring_lift(ea) - 0.4 and clear_of_hard(ea - 5.0):
                        ea -= 5.0
                    while eb + 5.0 < c.length - 10.0 and ring_lift(eb) > 0.5 and land(c.at(eb)) < natural(c.at(eb)) + ring_lift(eb) - 0.4 and clear_of_hard(eb + 5.0):
                        eb += 5.0
                spans.append([ea, eb, []])
                began = None
            s += 5.0
        assert began is None, "%s ends in water" % w["name"]
        for su, lower, sl in w["over"]:
            ends = []
            for side in (-1, 1):                 # it starts and ends on ground that has not been lowered for the road below (a cutting's side)
                e = su + side * (rise_flat(w, lower) + RISE_RUN)
                while abs(e - su) < 320.0 and land(c.at(e)) < natural(c.at(e)) + (ring_lift(e) if w is ring else 0.0) - 1.0 and clear_of_hard(e + side * 20.0):
                    e += side * 20.0
                ends.append(e)
            spans.append([ends[0], ends[1], [(su, lower, sl)]])
        if w is ring:
            for st in viaducts:
                spans.append([st["from"] - VIADUCT_LEAD, st["to"] + VIADUCT_LEAD, []])
        spans.sort()
        joined = []
        for sp in spans:
            if joined and sp[0] < joined[-1][1] + 60.0:
                joined[-1][1] = max(joined[-1][1], sp[1])
                joined[-1][2] += sp[2]
            else:
                joined.append(sp)
        for a, b, over in joined:
            a, b = off_corner(c, a, -2.5), off_corner(c, b, 2.5)
            assert a > 0 and b < c.length, "%s: a bridge at its end (%.0f to %.0f of %.0f)" % (w["name"], a, b, c.length)
            la, lb = land(c.at(a)), land(c.at(b))
            # the water under it, each stretch of it (land under the water's level)
            waters, s, began = [], a, None
            while s <= b:
                if land(c.at(s)) < WATER and began is None:
                    began = s
                if land(c.at(s)) >= WATER and began is not None:
                    waters.append((began, s))
                    began = None
                s += 2.5
            assert began is None, "%s: a deck ends in water" % w["name"]
            crowns = []
            if waters:                           # B3: the abutments
                la, lb = max(la, WATER + ABUTMENT), max(lb, WATER + ABUTMENT)
                top_w = round(max(CROWN, la, lb), 1) if w is ring else CROWN
                for w0, w1 in waters:
                    if w1 - w0 < CROWN_SPAN:
                        continue
                    # level at top_w from 5 m before the water to 5 m past it, or further in
                    # where the deck's ends are too near for 1 in DECK_CLIMB (a street bridge's 20 m)
                    c0 = off_corner(c, max(w0 - 5.0, a + max(0.0, top_w - la) * DECK_CLIMB, a + 20.0), 2.5)
                    c1 = off_corner(c, min(w1 + 5.0, b - max(0.0, top_w - lb) * DECK_CLIMB, b - 20.0), -2.5)
                    assert c0 < w0 + (w1 - w0) / 4 and c1 > w1 - (w1 - w0) / 4, "%s: no room to climb to the crown" % w["name"]
                    if crowns and c0 < crowns[-1][1] + 20.0:
                        crowns[-1] = (crowns[-1][0], c1) if top_w == CROWN else (crowns[-1][0], c1, (top_w, top_w))
                    else:
                        crowns.append((c0, c1) if top_w == CROWN else (c0, c1, (top_w, top_w)))
            if w is ring:
                for st in viaducts:
                    if a < st["from"] and st["to"] < b:
                        c0, c1 = off_corner(c, st["from"], 2.5), off_corner(c, st["to"], -2.5)
                        crowns.append((c0, c1, (PLAIN + st["height"][0], PLAIN + st["height"][1])))
            rises = []
            for su, lower, sl in over:
                base = la + (lb - la) * (su - a) / (b - a)
                more = ROLL if (w["name"], lower["name"]) in ROLLING else 0.0
                rises.append((su, max(0.0, height(lower, sl) + CLEAR + more - base), rise_flat(w, lower)))
                station(w, su)
            for have in w["hard"]:
                assert not (a - 20.0 < have < b + 20.0) or any(abs(have - su) < 0.5 for su, _, _ in over), "%s: a junction at %.0f is on the bridge from %.0f to %.0f" % (w["name"], have, a, b)
            w["decks"].append((a, b, la, lb, rises, crowns))
            station(w, a)
            station(w, b)
            for crown in crowns:                # places where the climb meets the level, so the file's lines keep the crown
                station(w, crown[0])
                station(w, crown[1])

    # The street bridges' heights: CLEAR over the motorway at the crossing, level "flat" each
    # side, then down at "grade" (or to the land at the deck's ends); never under the land.
    for spec, bw, along, deck, s_cross, M, s_m in made_bridges:
        top = height(M, s_m) + CLEAR
        ends = land(bw["curve"].at(deck[0])), land(bw["curve"].at(deck[-1]))
        fixed = []
        for s in along:
            p = bw["curve"].at(s)
            p = [round(p[0], 1), round(p[1], 1)]
            if deck[0] - 1e-6 <= s <= deck[-1] + 1e-6:
                off = max(0.0, abs(s - s_cross) - spec["flat"])
                if spec["grade"] is None:
                    end = ends[0] if s < s_cross else ends[1]
                    y = top - (top - end) * off / (spec["reach"] - spec["flat"])
                else:
                    y = top - spec["grade"] * off
                p.append(round(max(y, land(bw["curve"].at(s))), 1))
            fixed.append(p)
        bw["fixed"] = fixed

    # The places of each run.
    out_ways = []
    for w in ways:
        if "fixed" in w:
            entry = {"name": w["name"], "kind": w["props"]["kind"], "run": w["fixed"]}
            for key in ("closed", "lanes", "lane_width", "shoulder", "median", "parking", "speed", "rank", "one_way", "look"):
                if key in w["props"]:
                    entry[key] = w["props"][key]
            out_ways.append(entry)
            continue
        c = w["curve"]
        hard = sorted(w["hard"])
        if not c.closed:
            for end in (0.0, c.length):
                if not any(abs(h - end) < 0.5 for h in hard):
                    station(w, end)
            hard = sorted(w["hard"])
        marks = [(s, w["hard"][s]) for s in hard]
        for s in w["soft"]:
            if all(abs(s - h) >= 25.0 for h in hard) and deck_height(w, s % c.length if c.closed else s) is None:
                marks.append((s, None))         # (none on a deck: a soft place is a corner of the squares)
        marks.sort()
        if c.closed:
            marks.append((marks[0][0] + c.length, marks[0][1]))
        run = []
        for n in range(len(marks) - 1):
            (s0, p0), (s1, _) = marks[n], marks[n + 1]
            gap = s1 - s0
            assert gap >= 20.0, "%s: two places %.1f m apart at %.0f" % (w["name"], gap, s0)
            on_deck = deck_height(w, (s0 + s1) / 2 % c.length if c.closed else (s0 + s1) / 2) is not None
            most = DECK_STEP if on_deck else (STEP if not w["soft"] else 125.0)
            most = min(most, w.get("most", most))
            parts = max(1, int(math.ceil(gap / most - 1e-9)))
            if w["props"]["kind"] == "ramp":     # a ramp's curve is tight: places near enough that no bend is more than 15 degrees
                while True:
                    pts = [c.at(s0 + gap * k / parts) for k in range(parts + 1)]
                    turn = max([0.0] + [abs((math.atan2(pts[k + 1][1] - pts[k][1], pts[k + 1][0] - pts[k][0]) - math.atan2(pts[k][1] - pts[k - 1][1], pts[k][0] - pts[k - 1][0]) + math.pi) % (2 * math.pi) - math.pi) for k in range(1, parts)])
                    if math.degrees(turn) <= 15.0:
                        break
                    parts += 1
                    assert gap / parts >= 22.0, "%s: too tight a curve" % w["name"]
            # no place of the lower road at a crossing: the two would be taken to join there;
            # and no place of a deck on a corner of the squares
            def deck_on_corner(k):
                at = s0 + gap * k / parts
                return deck_height(w, at % c.length if c.closed else at) is not None and by_corner(c.at(at))
            def at_crossing(parts):
                return any(abs(s0 + gap * k / parts - u) < 15.0 for k in range(1, parts) for u in w["under"])
            first_parts = parts         # more places until none is at a crossing, while they stay 20 m apart; else fewer
            while at_crossing(parts) and gap / (parts + 1) >= 20.0:     # (one part always does: item 244 found a short
                parts += 1                                              # gap beside a crossing that more never cleared)
            if at_crossing(parts):
                parts = first_parts
                while parts > 1 and at_crossing(parts):
                    parts -= 1
            for k in range(parts):
                s = s0 + gap * k / parts
                if k > 0 and deck_on_corner(k):  # moved along off the corner, the nearer way
                    s = min((off_corner(c, s, 0.5), off_corner(c, s, -0.5)), key=lambda t: abs(t - s))
                    assert gap / parts - abs(s - (s0 + gap * k / parts)) >= 20.0, "%s: no room for a place off a corner at %.0f" % (w["name"], s)
                run.append((s, p0 if k == 0 else None))
        if not c.closed:
            run.append(marks[-1])
        places = []
        for s, p in run:
            p = p if p is not None else c.at(s)
            y = deck_height(w, s % c.length if c.closed else s)
            places.append([round(p[0], 1), round(p[1], 1)] + ([round(y, 1)] if y is not None else []))
        if not c.closed:        # a run that would leave the extent stops at its last place inside it
            def inside(q): return box[0] <= q[0] <= box[2] and box[1] <= q[1] <= box[3]
            while places and not inside(places[-1]):
                places.pop()
            while places and not inside(places[0]):
                places.pop(0)
        entry = {"name": w["name"], "kind": w["props"]["kind"], "run": places}
        for key in ("closed", "lanes", "lane_width", "shoulder", "median", "parking", "speed", "rank", "one_way", "look"):
            if key in w["props"]:
                entry[key] = w["props"][key]
        if w["name"] == sunken["name"]:     # the true cut: heights on its places, and a "cut" span (core/ways.gd)
            i0 = next(n for n, q in enumerate(places) if q[0] >= TRUE_CUT_FROM)
            i1 = next(n for n, q in enumerate(places) if q[0] >= cut_to)
            assert all(len(q) == 2 for q in places[i0:i1 + 1]), "a deck in the true cut"
            for n in range(i0, i1 + 1):
                q = places[n]
                y = land(q) if n in (i0, i1) else min(land(q), max(BANK, natural(q) - cut(q)))     # its ends on the land, so it goes down from it and comes up to it
                q.append(round(y, 1))
            entry["cut"] = [[i0, i1]]
            true_cut = places[i0:i1 + 1]
        if w["name"] == "branches_lake_ramp":   # item 602: its own heights, falling evenly from the land at the top to the deck at the foot, and a cut all its length
            along = [0.0]
            for q0, q1 in zip(places, places[1:]):
                along.append(along[-1] + math.hypot(q1[0] - q0[0], q1[1] - q0[1]))
            top = land(places[0])
            for q, s_ in zip(places, along):
                q.append(round(top + (BRANCHES_RAMP_FOOT - top) * s_ / along[-1], 1))
            entry["cut"] = [[0, len(places) - 1]]      # (no wall in the service road's mouth: core/ways.gd MOUTH_CLEAR)
            # A coarse ground triangle can reach through the retaining wall
            # and across the sidewalk. Keep the subgrade low to 9 m either
            # side, then rise behind the 5 m thick wall. Start far enough
            # down the slope that the rounded end misses the crossing.
            first = [round(x + (y - x) * 19.0 / along[1], 2) for x, y in zip(places[0], places[1])]
            bed = [[x, z, round(h - .12, 2)] for x, z, h in [first] + places[1:]]
            BRANCHES_LAKE_RAMP["ramps"] = [{"width": 18.0, "run": bed}]
        if w is ring and trenches:          # the ring's cut (RING_CUT_RAMP): heights on its places, and a "cut" span
            spans_ = []
            for st in trenches:
                idx = [n for n, (s, _) in enumerate(run) if st["from"] - 0.5 <= s <= st["to"] + 0.5]
                i0, i1 = idx[0], idx[-1]
                assert abs(run[i0][0] - st["from"]) < 0.5 and abs(run[i1][0] - st["to"]) < 0.5, "the ring's cut has no place at an end"
                assert all(len(q) == 2 for q in places[i0:i1 + 1]), "a deck in the ring's cut"
                for n in range(i0, i1 + 1):
                    q = places[n]
                    y = land(q) if n in (i0, i1) else max(BANK, min(land(q), natural(q)) - trench_depth(st, run[n][0]))     # (its floor 2 m over the water at least, as the true cut's)
                    q.append(round(y, 1))
                spans_.append([i0, i1])
            entry["cut"] = spans_
        out_ways.append(entry)

    if RING_1968:
        by_name = {road["name"]: road for road in out_ways}
        ring_out = by_name["ring"]
        rrun = ring_out["run"]
        rn = len(rrun)
        ring_ramps = [r for r in out_ways if r["kind"] == "ramp" and "ring" in r["name"]]
        # Align every ring slip vertex straight between its neighbours so the through strip never folds or leaves a chord gap (R3),
        # shifting shared ramp endpoints and straight-nose vertices by the same delta.
        ring_slip_idx = sorted({i for i in range(rn) for r in ring_ramps for ep in (r["run"][0], r["run"][-1])
                                if math.hypot(rrun[i][0] - ep[0], rrun[i][1] - ep[1]) < 0.5})
        for i in ring_slip_idx:
            p_prev, p_cur, p_next = rrun[(i - 1) % rn], rrun[i], rrun[(i + 1) % rn]
            if len(p_cur) >= 3:
                continue
            d_prev = math.hypot(p_cur[0] - p_prev[0], p_cur[1] - p_prev[1])
            d_next = math.hypot(p_next[0] - p_cur[0], p_next[1] - p_cur[1])
            t = d_prev / max(1e-9, d_prev + d_next)
            nx = round(p_prev[0] + (p_next[0] - p_prev[0]) * t, 1)
            nz = round(p_prev[1] + (p_next[1] - p_prev[1]) * t, 1)
            dx, dz = nx - p_cur[0], nz - p_cur[1]
            old_xy = (p_cur[0], p_cur[1])
            p_cur[0], p_cur[1] = nx, nz
            for r in ring_ramps:
                rr = r["run"]
                taper_n = min(3, max(0, len(rr) - 4))
                if (rr[0][0], rr[0][1]) == old_xy:
                    rr[0][0], rr[0][1] = nx, nz
                    if len(rr) > 2:
                        rr[1][0] = round(rr[1][0] + dx, 1)
                        rr[1][1] = round(rr[1][1] + dz, 1)
                    for step in range(1, taper_n + 1):
                        wt = (taper_n + 1 - step) / (taper_n + 1)
                        rr[1 + step][0] = round(rr[1 + step][0] + dx * wt, 1)
                        rr[1 + step][1] = round(rr[1 + step][1] + dz * wt, 1)
                if (rr[-1][0], rr[-1][1]) == old_xy:
                    rr[-1][0], rr[-1][1] = nx, nz
                    if len(rr) > 2:
                        rr[-2][0] = round(rr[-2][0] + dx, 1)
                        rr[-2][1] = round(rr[-2][1] + dz, 1)
                    for step in range(1, taper_n + 1):
                        wt = (taper_n + 1 - step) / (taper_n + 1)
                        rr[-2 - step][0] = round(rr[-2 - step][0] + dx * wt, 1)
                        rr[-2 - step][1] = round(rr[-2 - step][1] + dz * wt, 1)
        # Mark every ring-interchange slip mouth on both the ring and its partner road so through markings stay intact
        # and junction triangles wind face-up instead of shading black.
        for r in ring_ramps:
            for ep in (r["run"][0], r["run"][-1]):
                for road in out_ways:
                    if road is r or road["kind"] == "ramp":
                        continue
                    for idx, q in enumerate(road["run"]):
                        if math.hypot(q[0] - ep[0], q[1] - ep[1]) < 0.5:
                            slips = road.setdefault("slip_junctions", [])
                            if idx not in slips:
                                slips.append(idx)

    # Item 638: the slip mouths of the interchanges mended since, marked as the ring's are (above), so the
    # junction's ground there winds face up, lit like the road and not a black wedge from below (the DEVLOG's
    # K5; tools/ramp_ends.gd's "dark"), and the through road keeps its markings. One interchange at a time.
    for r in out_ways:
        if r["kind"] != "ramp" or not r["name"].startswith(SLIP_MOUTHS_LIT):
            continue
        for ep in (r["run"][0], r["run"][-1]):
            for road in out_ways:
                if road is r or road["kind"] == "ramp":
                    continue
                for idx, q in enumerate(road["run"]):
                    if math.hypot(q[0] - ep[0], q[1] - ep[1]) < 0.5:
                        slips = road.setdefault("slip_junctions", [])
                        if idx not in slips:
                            slips.append(idx)

    # The country road gives way at each ring. Its middle piece carries the bridge,
    # and the ramps join the motorway by name without moving its places (items 647, 660, 707).
    exit_earth = []
    for crossing, (upper, su) in roundabout_exits.items():
        east_end = crossing == EAST_END
        label = "east_end" if east_end else "road_stop"
        sides = ("north", "south") if east_end else ("west", "east")
        axis = 1 if east_end else 0
        digits = 1 if east_end else 2
        col = next(e for e in out_ways if e["name"] == crossing[0])
        run = col["run"]
        assert run[0][axis] < run[-1][axis]
        centres, ring_y = [], []
        for side in (-1, 1):
            s_ring = su + side * EAST_END_APART / 2
            if east_end:
                centres.append(tuple(round(v, 1) for v in upper["curve"].at(s_ring)))
                ring_y.append(round(deck_height(upper, s_ring), 1))
            else:
                centres.append((ROAD_STOP_CENTRE[0] + side * EAST_END_APART / 2, ROAD_STOP_CENTRE[1]))
                ring_y.append(ROAD_STOP_TOP)
        pieces, cur = [], []

        def ring_place(k, n):
            return list(roundabout_places(centres[k], digits)[n]) + [ring_y[k]]

        if not east_end:
            # Replace the old rise between its two neighbouring land places. Keep the
            # ring's outer mouth level and divide the descent into equal stretches.
            x, z = ROAD_STOP_CENTRE
            approach = []
            for side in (-1, 1):
                foot = x + side * ROAD_STOP_REACH
                ground = game_land(H, (foot, z))
                for n in range(4):
                    u = n / 4
                    offset = ROAD_STOP_REACH + (EAST_END_FLAT - ROAD_STOP_REACH) * u
                    approach.append([round(x + side * offset, digits), z, round(ground + (ROAD_STOP_TOP - ground) * u, 1)])
                approach.append([x + side * EAST_END_APART / 2, z, ROAD_STOP_TOP])
            run = sorted(approach + [q for q in run if abs(q[0] - x) > ROAD_STOP_REACH + 20], key=lambda q: q[0])
        k = 0
        for q in run:
            if k < len(centres) and q[axis] > centres[k][axis] - ROUNDABOUT_R - 20.0:
                before, after = ring_place(k, 1 - axis), ring_place(k, 3 - axis)
                if q[axis] < centres[k][axis] + ROUNDABOUT_R + 20.0:
                    assert len(q) == 3, "%s: ring on the land at %s" % (label, q)
                    continue                                              # in or too near the circle: left out
                cur.append(before)
                pieces.append(cur)
                cur = [after]
                k += 1
                if k < len(centres) and q[axis] > centres[k][axis] - ROUNDABOUT_R - 20.0:
                    assert len(q) == 3, "%s: ring on the land at %s" % (label, q)
                    continue
            cur.append(q)
        pieces.append(cur)
        ring_places = [q for c in centres for q in roundabout_run(c, digits)]
        for piece in pieces:                # a place of the road (not a deck's) nearer than 20 m to the ring that it does not share is left out
            piece[:] = [q for q in piece if len(q) == 3 or any(abs(q[0] - r[0]) < 0.05 and abs(q[1] - r[1]) < 0.05 for r in ring_places)
                        or min(math.hypot(q[0] - r[0], q[1] - r[1]) for r in ring_places) >= 20.0]
        assert k == len(centres) and len(pieces) == len(centres) + 1, (label, "both rings must be on " + col["name"], k)
        # the bridge between the rings: the ring's place, a stretch on its shelf to the deck's end EAST_END_CLEAR off the
        # motorway's middle line, the deck over it, and the same to the other ring
        assert len(pieces[1]) >= 2
        s_ends = [su - EAST_END_APART / 2 + ROUNDABOUT_R, su - EAST_END_CLEAR, su, su + EAST_END_CLEAR, su + EAST_END_APART / 2 - ROUNDABOUT_R]
        mid = []
        for s_ in s_ends[1:-1]:
            if not east_end:
                mid.append([round(ROAD_STOP_CENTRE[0] + s_ - su, digits), ROAD_STOP_CENTRE[1], ROAD_STOP_TOP])
                continue
            q = upper["curve"].at(s_)
            mid.append([round(q[0], 1), round(q[1], 1), round(deck_height(upper, s_), 1)])
        pieces[1] = [pieces[1][0]] + mid + [pieces[1][-1]]
        names = [col["name"], col["name"] + "_bridge", col["name"] + "_" + sides[1]]
        cuts = [[[len(pieces[0]) - 2, len(pieces[0]) - 1]], [[0, 1], [len(pieces[1]) - 2, len(pieces[1]) - 1]], [[0, 1]]]
        at = out_ways.index(col)
        out_ways.remove(col)
        for n, piece in enumerate(pieces):
            for a, b in zip(piece, piece[1:]):
                assert math.hypot(b[0] - a[0], b[1] - a[1]) >= 19.9, "%s: two places %.1f m apart" % (names[n], math.hypot(b[0] - a[0], b[1] - a[1]))
            e = dict(col, name=names[n], run=piece)
            e.pop("slip_junctions", None)
            e["cut"] = cuts[n]              # its stretch at a ring lies on the ring's shelf, pulled to its line, not a deck (item 660)
            out_ways.insert(at + n, e)

        # Measure s along the motorway in the direction from the parallel lane to
        # the ring. The lateral offset d stays positive on the motorway's right.
        mw = [e for e in out_ways if e["name"] == crossing[1]][0]
        mrun = [(q[0], q[1]) for q in mw["run"]]
        acc = [0.0]
        for a, b in zip(mrun, mrun[1:]):
            acc.append(acc[-1] + dist(a, b))
        def frame(p):
            best = None
            for i, (a, b) in enumerate(zip(mrun, mrun[1:])):
                t = unit(sub(b, a))
                u = max(0.0, min(dist(a, b), dot(sub(p, a), t)))
                f = add(a, mul(t, u))
                if best is None or dist(p, f) < best[0]:
                    best = (dist(p, f), acc[i] + u, dot(sub(p, f), right_of(t)))
            return direction * best[1], best[2]
        def place_at(s, d):
            s *= direction
            i = max(0, min(len(mrun) - 2, max(n for n in range(len(mrun) - 1) if acc[n] <= s)))
            t = unit(sub(mrun[i + 1], mrun[i]))
            return add(add(mrun[i], mul(t, s - acc[i])), mul(right_of(t), d))
        def eased(u):
            u = min(1.0, max(0.0, u))
            return u * u * (3.0 - 2.0 * u)
        def clear_of_places(s, way):
            """Move s along the approach until clear of the motorway's places (J7)."""
            while any(abs(s - direction * a) < EAST_END_KEEP for a in acc):
                s += way * 0.5
            return s
        def off_corner_xz(p):               # no ramp's place within 3 m of a corner of the squares: it would be taken for the corner
            cx_, cz_ = (round(p[0] / CELL + 0.5) - 0.5) * CELL, (round(p[1] / CELL + 0.5) - 0.5) * CELL
            return math.hypot(p[0] - cx_, p[1] - cz_) > 3.0
        made = []
        # Ring, exit or entrance, direction along the motorway, mouth and ramp name.
        ramps_at = [(1, True, 1, 1, "east_west_to_col_6_2_1"), (0, False, 1, 1, "col_6_2_to_east_west_1")] if east_end else [
            (0, True, 1, 0, "road_stop_off_south"), (0, False, -1, 2, "road_stop_on_south"),
            (1, True, -1, 2, "road_stop_off_north"), (1, False, 1, 0, "road_stop_on_north")]
        rings = ["roundabout_" + label + "_" + side for side in sides]
        own_ways = [crossing[1]] + names + rings + [r[-1] for r in ramps_at]
        taper, slowing, joining, merge = ((EAST_END_TAPER, EAST_END_DECEL, EAST_END_ACCEL, EAST_END_MERGE)
                                          if east_end else ROAD_STOP_LENGTHS)
        for k, exit_, direction, mouth, name in ramps_at:
            top = ring_y[k]
            side = direction if exit_ else -direction
            mouth_place = ring_place(k, mouth)
            s_w, d_w = frame(mouth_place)
            landing = mouth_place[:2]
            landing[1 - axis] -= direction * EAST_END_LANDING
            s_l, d_l = frame(landing)
            s_c = s_l - EAST_END_CURVE                       # where the turn leaves (or meets) the parallel lane: the gore
            fractions = [n / 10 for n in range(11)]
            if not east_end:
                fractions.insert(4, 0.35)  # the first place clear of the motorway's levelled ground
            turn = [(s_c + EAST_END_CURVE * u, side * (EAST_END_LANE + (abs(d_l) - EAST_END_LANE) * eased(u))) for u in fractions]
            high = [q for q in turn if abs(q[1]) >= EAST_END_CLEAR]  # the turn's places past the motorway's levelled land carry the climb's heights
            gore = (clear_of_places(s_c, -1), side * EAST_END_LANE)
            low = []                                         # ...those nearer lie on the land (bare: the game's land, unrolled), off the motorway's places
            for n, q in enumerate(turn[1:], 1):
                if abs(q[1]) < EAST_END_CLEAR:
                    s_q = clear_of_places(q[0], 1)
                    if turn[n + 1][0] - s_q < 20.0:
                        s_q = clear_of_places(q[0], -1)
                    low.append((s_q, side * (EAST_END_LANE + (abs(d_l) - EAST_END_LANE) * eased((s_q - s_c) / EAST_END_CURVE))))
            # the parallel lane (land places: the motorway's own surface): an exit's taper and lane before the
            # gore, an entrance's lane and taper after it, none of its places beside one of the motorway's
            if exit_:
                s0 = clear_of_places(gore[0] - slowing - taper, -1)
                # The taper ends on the same straight as the slowing lane. Move
                # the sample along that line if it is too near a motorway place.
                s1 = clear_of_places(s0 + taper, 1)
                lane = [(s0, side * EAST_END_NOSE), (s1, side * EAST_END_LANE)] + [(clear_of_places(s1 + (gore[0] - s1) * n / 3, 1), side * EAST_END_LANE) for n in (1, 2)] + [gore]
            else:
                s1 = clear_of_places(gore[0] - joining, -1)
                s0 = clear_of_places(s1 - merge, -1)
                lane = [gore] + [(clear_of_places(gore[0] - (gore[0] - s1) * n / 4, -1), side * EAST_END_LANE) for n in (1, 2, 3)] + [(s1, side * EAST_END_LANE),
                        (clear_of_places((s1 + s0) / 2, -1), side * (EAST_END_LANE + EAST_END_NOSE) / 2), (s0, side * EAST_END_NOSE)]
            # the climb: from the first high place, EAST_END_LIFT over the land there (bare, so the game's land is the
            # map's corners eased, and a cut with the land over it would get walls), eased to the ring's height at the landing
            ups = [place_at(*q) for q in high] + [tuple(mouth_place[:2])]          # (the turn's last place is the landing's start)
            along = [0.0]
            for a, b in zip(ups, ups[1:]):
                along.append(along[-1] + dist(a, b))
            y1 = game_land(H, ups[0]) + EAST_END_LIFT
            ys = [y1 + (top - y1) * eased(a / along[-2]) for a in along[:-1]] + [top]
            g = place_at(*gore)
            h_g = land(g)
            if exit_:
                pts = [place_at(*q) for q in lane + low] + ups
                hs = [None] * len(lane + low) + ys
            else:
                pts = list(reversed(ups)) + [place_at(*q) for q in list(reversed(low)) + lane]
                hs = list(reversed(ys)) + [None] * len(low + lane)
            for p in pts:
                assert off_corner_xz(p), "%s: a place on a corner of the squares at %s" % (name, p)
            for a, b in zip(pts, pts[1:]):
                assert 20.0 <= dist(a, b) <= 150.0, "%s: places %.1f m apart at %s" % (name, dist(a, b), a)
            for a, b, c in zip(pts, pts[1:], pts[2:]):
                bent = abs((math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi) % (2 * math.pi) - math.pi)
                assert math.degrees(bent) <= 15.0, "%s: a bend of %.1f degrees at %s" % (name, math.degrees(bent), b)
            prof = [h if h is not None else game_land(H, p) for p, h in zip(pts, hs)]
            prof[pts.index(g)] = h_g
            steepest = max(abs(prof[n + 1] - prof[n]) / dist(pts[n], pts[n + 1]) for n in range(pts.index(g) if exit_ else 0, pts.index(g) if not exit_ else len(pts) - 1))
            assert steepest <= EAST_END_GRADE + 1e-6, "%s: a grade of %.1f%%" % (name, steepest * 100)
            run_ = [[round(p[0], digits), round(p[1], digits)] + ([round(h, 1)] if h is not None else []) for p, h in zip(pts, hs)]
            first_high = min(n for n, h in enumerate(hs) if h is not None)
            last_high = max(n for n, h in enumerate(hs) if h is not None)
            # The link runs with traffic, from the place behind an exit or to
            # the place ahead of an entrance, in the motorway's original order.
            place = max(n for n, a in enumerate(acc) if a <= direction * s0)
            if direction < 0:
                place += 1
            join = {"end": "first" if exit_ else "last", "way": crossing[1], "place": place,
                    "side": "right" if side > 0 else "left"}
            # the climb is a cut (core/ways.gd): the land is pulled up to its line, as it is under a ring's
            made.append({"name": name, "kind": "ramp", "run": run_, "lanes": 1, "speed": 16, "rank": 1, "one_way": True,
                         "look": "ramp_roundabout", "cut": [[first_high, last_high]], "joins": [join]})
            # The land under it (an earthwork, core/earthworks.gd): a shelf of fill under the ring, level EAST_END_SHELF
            # from its centre, and under the climb a fill every EAST_END_STEP_Y up, each from where the ramp reaches
            # its height to the ring, EAST_END_SIDE each side of its middle line and down over EAST_END_FACE; none
            # nearer the motorway's middle line than EAST_END_INNER, so its places and its own land are left alone.
            def clipped(p):
                s, d = frame(p)
                return place_at(s, side * max(EAST_END_INNER, side * d)) if side * d < EAST_END_INNER else p
            ring_c = centres[k]
            shelf = [clipped((ring_c[0] + (EAST_END_SHELF + EAST_END_FACE) * math.cos(a), ring_c[1] + (EAST_END_SHELF + EAST_END_FACE) * math.sin(a)))
                     for a in [2 * math.pi * n / 24 for n in range(24)]]
            levels = [{"y": top, "how": "fill", "line": [[round(q[0], 1), round(q[1], 1)] for q in shelf]}]
            # Cut the fill from the same line and profile as the road.
            ramp = made[-1]
            ramp_shape(ramp, lambda p: game_land(H, p))
            line = []
            for i, q in enumerate(run_):
                if i == pts.index(g):
                    i_g = len(line)
                line.append([*q[:2], ramp["grade"][i]])
                if i < len(ramp["shape"]):
                    line.extend(ramp["shape"][i])
            if not exit_:
                line.reverse()
                i_g = len(line) - 1 - i_g
            lh = [q[2] for q in line]
            samples = []                                            # every 10 m from the gore to the ring: (s, d, height, along)
            a_run = 0.0
            for n in range(i_g, len(line) - 1):
                seg_len = dist(line[n], line[n + 1])
                steps = max(1, int(math.ceil(seg_len / 10.0)))
                for j in range(steps):
                    p = add(line[n], mul(sub(line[n + 1], line[n]), j / steps))
                    samples.append(frame(p) + (lh[n] + (lh[n + 1] - lh[n]) * j / steps, a_run + seg_len * j / steps))
                a_run += seg_len
            samples.append(frame(line[-1]) + (lh[-1], a_run))
            # The land can fall between the gore and the start of the raised road.
            base = h_g if east_end else min(lh[i_g:])
            y = math.floor(base / EAST_END_STEP_Y) * EAST_END_STEP_Y + EAST_END_STEP_Y
            if not east_end and ups[0][1] > ring_c[1]:
                # The southern feet dip below the gore. Filling to its height
                # would put the shoulders above the cut and bring up walls.
                # Return to the rising land in shallow steps along the outside.
                foot = round(y1 - EAST_END_LIFT, 1)
                y = max(y, math.floor(h_g / EAST_END_STEP_Y) * EAST_END_STEP_Y + EAST_END_STEP_Y)
                for n in range(7):
                    limit = round(foot + n * 0.1, 1)
                    start = ups[0][1] - 45.0
                    end = ups[0][1] + 55.0 + n * 20.0
                    outer = ups[0][0] - side * 90.0
                    # Leave the unraised places and the motorway on their own land.
                    inner = [g] + [place_at(*q) for q in low] + ups[:3]
                    edge = [[x - side * 3.5, z] for x, z in inner if start < z < end]
                    edge.sort(key=lambda p: p[1])
                    boundary = [[edge[0][0], start]] + edge + [[edge[-1][0], end], [outer, end], [outer, start]]
                    levels.append({"y": limit, "how": "cut", "line": [[round(x, 1), round(z, 1)] for x, z in boundary]})
            while y < top - 1e-6:
                from_ = next(q[3] for q in samples if q[2] >= y) - EAST_END_FACE / 2
                part = [q for q in samples if q[3] >= from_]
                outer = [place_at(q[0], side * (side * q[1] + EAST_END_SIDE + EAST_END_FACE)) for q in part]
                inner = [place_at(q[0], side * max(EAST_END_INNER, side * q[1] - EAST_END_SIDE - EAST_END_FACE)) for q in part]
                levels.append({"y": round(y, 2), "how": "fill", "line": [[round(q[0], 1), round(q[1], 1)] for q in outer + list(reversed(inner))]})
                y += EAST_END_STEP_Y
            far = max(abs(d_w), abs(d_l)) + EAST_END_SHELF + EAST_END_FACE + 10.0
            s_a, s_b = min(gore[0], s_w) - 10.0, frame(ring_c)[0] + EAST_END_SHELF + EAST_END_FACE + 10.0
            bare = [place_at(s_, side * d_) for s_, d_ in ((s_a, EAST_END_BARE), (s_b, EAST_END_BARE), (s_b, far), (s_a, far))]
            if not exit_:
                bare.reverse()
            work = label + "_" + sides[k] if east_end else name
            exit_earth.append({"name": work + "_bare", "kind": "works", "face": 3.0, "bare": True, "color": "",
                               "levels": [{"y": -50.0, "how": "fill", "line": [[round(q[0], 1), round(q[1], 1)] for q in bare]}],
                               "ramps": [], "ways": own_ways})
            exit_earth.append({"name": work, "kind": "works", "face": EAST_END_FACE, "bare": False, "color": "",
                               "levels": levels, "ramps": [], "ways": own_ways})
            beside = taper + slowing if exit_ else joining + merge
            said.append("%s: %.0f m long, %.0f m in the parallel lane (Indiana: %.0f), joins the motorway's place %d, climbs %.1f m from the gore to the ring, %.1f%% at most" % (
                name, sum(dist(a, b) for a, b in zip(pts, pts[1:])), abs(gore[0] - s0), beside, join["place"], top - h_g, steepest * 100))
        if not east_end:
            # Carry each outer mouth to the deck. The lower levels run a face
            # beyond the joint, leaving the first span clear of the bank.
            for k, sign in enumerate((-1, 1)):
                mouth, deck = pieces[0][-1:-3:-1] if k == 0 else pieces[2][:2]
                x, z, top = mouth
                reach = abs(deck[0] - x)
                start = centres[k][0]
                ground = game_land(H, deck[:2])
                y = math.floor(ground / EAST_END_STEP_Y) * EAST_END_STEP_Y + EAST_END_STEP_Y
                levels = []
                while y <= top:
                    # Stagger the toes so the smooth faces don't pile up at one edge.
                    width = EAST_END_SIDE + EAST_END_FACE + 6 * (top - y)
                    runout = reach * min(1, (top - y) / (top - deck[2])) + 4 * max(0, deck[2] - y)
                    end = round(x + sign * (runout + EAST_END_FACE), digits)
                    levels.append({"y": y, "how": "fill", "line": [
                        [start, z - width], [end, z - width], [end, z + width], [start, z + width]]})
                    y += EAST_END_STEP_Y
                exit_earth.append({"name": label + "_bank_" + sides[k], "kind": "works",
                                   "face": EAST_END_FACE, "bare": False, "color": "",
                                   "levels": levels, "ramps": [], "ways": own_ways})
        out_ways.extend(made)
        for n, c in enumerate(centres):
            out_ways.append({"name": rings[n], "kind": "country",
                             "run": [list(q) + [ring_y[n]] for q in roundabout_run(c, digits)],
                             "closed": True, "lanes": 1, "one_way": True, "speed": 7, "rank": 2, "look": "roundabout", "cut": True})
        said.append("roundabouts at (%.0f, %.0f) and (%.0f, %.0f), %.0f m apart, %.1f and %.1f m up on their shelves" % (
            centres[0][0], centres[0][1], centres[1][0], centres[1][1], dist(centres[0], centres[1]), ring_y[0], ring_y[1]))

    lake_road_junctions(out_ways)
    damhead_lake.shoulder(out_ways)

    # Leave out whatever cannot be reached from the circle.
    group = {}
    def find(k):
        while group.setdefault(k, k) != k:
            group[k] = group[group[k]]
            k = group[k]
        return k
    for n, e in enumerate(out_ways):
        for p in e["run"]:
            group[find(("at", p[0], p[1]))] = find(("way", n))
    home = find(("way", [e["name"] for e in out_ways].index("circle")))
    for n, e in enumerate(out_ways):        # a street bridge ends on street corners: the streets are one net with the circle
        if e["name"] in street_bridges:
            group[find(("way", n))] = home
    lost = [e["name"] for n, e in enumerate(out_ways) if find(("way", n)) != home]
    out_ways = [e for n, e in enumerate(out_ways) if e["name"] not in lost]

    spawn = [PLAT["spawn"][0], 1.0, PLAT["spawn"][1]]      # y is metres above the ground there: the game's city.ground() adds the land's height
    # The grid is one rectangle round all the parts, "." where none is listed.
    parts_ = (NORTH, PLAT, EAST, SOUTH, WEST, NORTH_EAST)
    for dj, row in enumerate(NORTH_EAST["rows"]):      # its "." are the crescent's squares and beyond the frontage, nothing else
        for di, ch in enumerate(row):
            sq = (NORTH_EAST["origin"][0] + di, NORTH_EAST["origin"][1] + dj)
            top = {7: -31, 8: -31, 13: -29, 14: -29, 15: -28, 16: -28, 17: -27, 18: -27}.get(sq[0], -30)
            assert (ch == ".") == (sq in band or sq[1] < top), ("the north-east side's picture", sq, ch)
    gi0 = min(p["origin"][0] for p in parts_)
    gj0 = min(p["origin"][1] for p in parts_)
    gi1 = max(p["origin"][0] + len(p["rows"][0]) for p in parts_)
    gj1 = max(p["origin"][1] + len(p["rows"]) for p in parts_)
    g_origin = [gi0, gj0]
    grid_ = [["."] * (gi1 - gi0) for _ in range(gj1 - gj0)]
    turns = [["0"] * (gi1 - gi0) for _ in range(gj1 - gj0)]
    legend = {}
    for part in parts_:                 # each part draws from its own seed, so adding one moves nothing in another
        rng = random.Random(part["seed"])
        for dj, row in enumerate(part["rows"]):
            for di, ch in enumerate(row):
                gi, gj = part["origin"][0] + di - gi0, part["origin"][1] + dj - gj0
                if ch != ".":
                    assert grid_[gj][gi] == ".", ("two parts on one square", gi + gi0, gj + gj0)
                    grid_[gj][gi] = ch
                    turns[gj][gi] = str(rng.randrange(4))
        for (i, j), t in part["turns"].items():
            turns[j - gj0][i - gi0] = str(t)
        for dj, row in enumerate(part["rows"]):     # set after the draws, so they do not move
            for di, ch in enumerate(row):
                if ch == part.get("face_river"):
                    turns[part["origin"][1] + dj - gj0][part["origin"][0] + di - gi0] = "3"
        for ch, block in part["legend"].items():
            assert legend.setdefault(ch, block) == block, ("one letter, two blocks", ch)
    # The plat's greens (Windows 37): every square its avenues cross, and the circle's four, are
    # listed after every part's draws (so no other square's turn moves), each turned to its place:
    # an avenue square's drawing has the avenue from its north-west corner to its south-east one
    # (turn 0; turn 1 the other diagonal); a quarter of the circle's green has the circle's middle
    # on its south-east corner (turn 0), and the quarter north-west of the middle carries the monument.
    for ch, block in GREENS.items():
        assert legend.setdefault(ch, block) == block, ("one letter, two blocks", ch)
    for dj, row in enumerate(PLAT["rows"]):
        for di, ch in enumerate(row):
            if ch != ".":
                continue
            i, j = PLAT["origin"][0] + di, PLAT["origin"][1] + dj
            dx, dz = i * CELL - circle_mid[0], j * CELL - circle_mid[1]      # the square's middle from the circle's
            if abs(dx) < CELL and abs(dz) < CELL:            # one of the circle's four
                ch, t = ("N", 0) if dx < 0 and dz < 0 else ("W", {(1, -1): 1, (1, 1): 2, (-1, 1): 3}[(1 if dx > 0 else -1, 1 if dz > 0 else -1)])
            else:
                ch, t = "V", 0 if dx * dz > 0 else 1
            grid_[j - gj0][i - gi0] = ch
            turns[j - gj0][i - gi0] = str(t)
    g_rows = ["".join(r) for r in grid_]
    out_rivers = []
    for r in lay["rivers"]:
        c = rivers[r["name"]]
        parts = int(math.ceil(c.length / STEP))
        out_rivers.append({"name": r["name"], "width": r["width"], "run": [[round(v, 1) for v in c.at(c.length * n / parts)] for n in range(parts + 1)]})
    hole, hole_water, hole_notes = old_hole(H, land)
    # Shared grade across the forecourt and both door thresholds.
    if RING_1968:
        for x in range(6, 12):
            for z in range(52, 58):
                H[x, z] = 16.0
    make_oxgate_works_west.lower(H)
    make_oxgate_stadium.lower(H)  # (the university's grandstand lies across two squares, level from end to end)
    make_oxgate_cereal.lower(H)  # (Oxgate's cereal works stand on one level: tools/make_oxgate_cereal.py)
    river = make_oxgate_river.IN_THE_MAP
    if river:
        make_oxgate_river.lower(H)  # (Oxgate's gorge at Main: its corners go down here, after every road and bridge of the map's own rules is laid)
    water = make_oxgate_water.IN_THE_MAP
    if water:
        make_oxgate_water.lower(H, out_rivers)  # (Oxgate's open water: its corners go down here too, after the roads)
    arm = make_oxgate_arm.IN_THE_MAP
    if arm:
        make_oxgate_arm.lower(H, out_rivers)  # (Oxgate's smaller arm: after the lake's, so a seam between them is the arm's to dig)
    bigriver = make_oxgate_bigriver.IN_THE_MAP
    if bigriver:
        make_oxgate_bigriver.lower(H, out_rivers)  # (Oxgate's big river: no corner goes down, see its docstring)
    rows = [[H[(i, j)] for i in range(i_lo, i_hi + 1)] for j in range(j_lo, j_hi + 1)]
    squares =[(gi0 + di, gj0 + dj) for dj, row in enumerate(g_rows) for di, ch in enumerate(row) if ch != "."]
    squares += [tuple(c["at"]) for c in HAND_CELLS]
    squares += [tuple(c["at"]) for c in make_pharma_works.cells()]
    squares += [tuple(c["at"]) for c in make_mrmc.cells()]
    squares += [tuple(c["at"]) for c in make_prison.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_flats.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_crossroads.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_hospital.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_edge.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_highway.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_main.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_downtown.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_county.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_campus.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_works_west.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_cereal.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_freight_row.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_market.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_south.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_lakeside.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_quad.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_stadium.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_college.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_east.cells() + make_oxgate_streets.cells()]
    squares += [tuple(c["at"]) for c in make_oxgate_north.cells()]
    squares += [tuple(c["at"]) for c in make_sw_site1.cells()]
    squares += [tuple(c["at"]) for c in make_sw_site2.cells()]
    squares += [tuple(c["at"]) for c in make_sw_rural.cells()]
    squares += [tuple(c["at"]) for c in make_sw_launches.cells()]
    make_oxgate_north.bend(out_ways)        # (the farm road through the corner where Station Street meets it)
    main_runs = [[((i - 0.5) * CELL, (j - 0.5) * CELL) for i, j in r["run"]] for r in PLAT["main_roads"] + NORTH["main_roads"] + EAST["main_roads"] + SOUTH["main_roads"] + WEST["main_roads"] + NORTH_EAST["main_roads"]]
    line, line_notes, line_fill = ditch_line(land, natural, cut, out_ways, main_runs, squares, true_cut)
    pit, pit_ways = old_pit(land, out_ways)
    out_ways += pit_ways + make_oxgate_east.ways(out_ways) + make_oxgate_south.ways(out_ways)
    make_sw_site1.join(out_ways)                        # (the housing quarter's street comes out on row_1_1)
    out_ways += make_oxgate_streets.ways(out_ways)      # (the school lane and its crossing on the mile road; then the bent streets)
    make_oxgate_cereal.ways(out_ways)                   # (Mill Street: it adds to the list itself, and needs the farm town link laid)
    make_oxgate_market.road(out_ways)                   # (Market Road is dressed as a town street between its corners there)
    mega_lines, mega_notes = megacorp_lines(land)
    q_line, q_notes = quarry_line(land, out_ways, line, {(c[0], c[1]): float(w["level"]) for w in ([{"level": RESERVOIR["level"], "cells": wet_cells}, hole_water]) for c in w["cells"]})
    out_ways.append(q_notes["road"])        # Stanehollow's station road (the PC's item 207)
    homes, home_cells = homes_record(out_rivers, out_ways, [PLAT["houseboat_from"][0], 1.0, PLAT["houseboat_from"][1]])
    circle_bays(out_ways, circle_mid)
    for w in out_ways:                      # (the mile road is Oxgate's Main Street where its blocks are built, and a country road past them)
        if w["name"] == "row_5_1" and make_oxgate_main.cells():
            w["look"] = make_oxgate_main.LOOK
    make_oxgate_college.join(out_ways)          # (Workshop Road comes out on the mile road)
    make_oxgate_east.corner(out_ways)       # (Main and the mile road are town streets for 40 m each way where they meet)
    if river:
        make_oxgate_river.bridge(out_ways, land)    # (Main Street's bridge over the gorge: its places there become a deck)
        river_road = make_oxgate_river.roads(out_ways, land)    # (the north road down to the riverside park, and its place on Water Street)
        make_oxgate_river.bottom_bridge(out_ways, land)     # (Bottom Road over the gorge, on a plain deck of the road's own)
    if bigriver:
        make_oxgate_bigriver.deck(out_ways, land)   # (the roads the big river crosses: each a plain deck until its kit bridge is placed)
    if arm:
        make_oxgate_arm.cut_roads(out_ways)         # (the roads the smaller arm cuts: each ends at the bank, closed by a block of cells())
        if make_oxgate_arm_bridges.IN_THE_MAP:
            make_oxgate_arm_bridges.bridge(out_ways, land)   # (a kit bridge's road over the arm: its places between the banks become a deck)
    return {
        "name": "Open City: the new map",
        "spawn": spawn,
        "spawn_yaw": PLAT["spawn_yaw"],
        "cell_size": int(CELL), "water_level": int(WATER), "seabed": int(SEABED),
        "verge_color": "#5f6e48",
        "extent": [e_w, e_n, e_e, e_s],
        # Item 348: the fields, hedges and woods by rule (Windows 28's step 3, at last), laid one map section at a
        # time: "lands_within" (core/square.gd, lands_here) names the sections done so far (LAND_SECTIONS).
        "country": dict({"name": "Open country", "rough": 2.5, "ground_color": "#5f6e48", "verge_color": "#5f6e48"},
                        **json.loads(json.dumps(COUNTRY_RULES)), lands_within=lands_within()),
        # West shoulder of Damhead's ridge. Reuse the forest's exact planting pattern,
        # changing the crowns and vertical layers without adding collision bodies.
        "tree_stands": [{"cells": [56, -73, 59, -70], "seed": 12, "height": [12, 22], "blend_m": 75,
                         "models": [{"model": "models/tree_pine.glb", "width": 1.55,
                                     "leaves": ["#1e3c32", "#294835", "#31563e", "#395d44"]}]}],
        "region_rules": {"grid": int(grid), "base_height": PLAIN, "scatter": COUNTRY_RULES},
        "street_mix": {"fill": 0.5},
        "traffic_lights": {"green": 12, "amber": 3, "gap": 1.5, "also": make_oxgate_main.signals() + make_oxgate_east.signals(),
                           # item 282: the wide roads and the motorway's feeders wear mast arms over their lanes
                           "masts": [{"kinds": ["avenue"], "min_width": 12, "model": "base:models/traffic_light_mast.glb"},
                                     {"kinds": ["avenue", "ramp"], "model": "base:models/traffic_light_mast_short.glb"}]},
        "legend": {ch: legend[ch] for ch in sorted({c for row in g_rows for c in row} - {"."})},
        "grid": {"origin": g_origin, "rows": g_rows, "turns": ["".join(r) for r in turns]},
        "roads": make_oxgate_hospital.roads() + make_oxgate_campus.roads() + make_oxgate_works_west.roads() + make_oxgate_cereal.roads() + make_oxgate_freight_row.roads() + make_oxgate_south.roads() + make_oxgate_quad.roads() + make_oxgate_streets.roads() + make_oxgate_north.roads(), "main_roads": PLAT["main_roads"] + NORTH["main_roads"] + EAST["main_roads"] + SOUTH["main_roads"] + WEST["main_roads"] + NORTH_EAST["main_roads"] + make_sw_site1.main_roads(),
        "earthworks": [pit, hole] + ([line_fill] if line_fill else []) + [DAM_WORKS, ROWING_BANK, BRANCHES_CUT, BRANCHES_LAKE_RAMP, north_arrivals.court()] + exit_earth + (make_oxgate_river.earthworks(river_road["run"], land) if river else []) + (make_oxgate_water.earthworks(H, out_rivers) if water else []) + (make_oxgate_arm.earthworks(H, out_rivers) if arm else []) + (make_oxgate_bigriver.earthworks(H, out_rivers) if bigriver else []) + (make_oxgate_river.north_shore() + make_oxgate_park.earthworks() if river else []) + make_oxgate_college.earthworks() + make_oxgate_highway.earthworks() + make_oxgate_south.earthworks(),
        "waters": [reservoir, hole_water],
        "rivers": out_rivers,
        "canals": [{"name": CANAL["name"], "bed": CANAL["bed"], "run": [[(i - 0.5) * CELL, (j - 0.5) * CELL] for i, j in CANAL["corners"]]}],
        "ways": out_ways + [north_arrivals.approach()] + make_oxgate_college.ways(),
        "lines": [line, q_line] + mega_lines,
        "cells": HAND_CELLS + make_oxgate_works_west.cells() + make_oxgate_cereal.cells() + make_oxgate_freight_row.cells() + make_oxgate_market.cells() + make_oxgate_south.cells() + make_oxgate_lakeside.cells() + (make_oxgate_river.cells() + make_oxgate_park.cells() if river else []) + (make_oxgate_arm.cells() if arm else []) + (make_oxgate_arm_bridges.cells() if arm and make_oxgate_arm_bridges.IN_THE_MAP else []) + make_oxgate_downtown.cells() + make_oxgate_county.cells() + make_oxgate_campus.cells() + make_oxgate_quad.cells() + make_oxgate_stadium.cells() + WALABYS_CELLS + town_cells() + make_pharma_works.cells() + make_mrmc.cells() + make_prison.cells() + make_oxgate_flats.cells() + make_oxgate_crossroads.cells() + make_oxgate_hospital.cells() + make_oxgate_edge.cells() + make_oxgate_highway.cells() + make_oxgate_north.cells() + make_oxgate_main.cells() + make_oxgate_college.cells() + make_oxgate_east.cells() + make_oxgate_streets.cells() + make_sw_site1.cells() + make_sw_site2.cells() + make_sw_rural.cells() + make_sw_launches.cells() + ([OLD_PIT["block"]] if installed(OLD_PIT["block"]["block"]) else []) + home_cells,
        "homes": homes,
        "districts": districts_record(),
        "map_view": {"places": map_places(pit, hole) + [north_arrivals.PLACE], "picture_most": 4096},   # (20 km: 5 m to a dot, so a street shows on the corner map)
        "junctions": corners_gate(),
        "heights": {"origin": [i_lo, j_lo], "rows": rows},
    }, {"lost": lost, "joined": said, "levees": len(levees), "ditch_line": line_notes, "quarry_line": q_notes, "megacorp_lines": mega_notes, "old_hole": hole_notes}


def map_places(pit, hole):
    """Places the big map names (core/map_view.gd, "map_view": {"places"}; P62): the mill falls on the
    Wend, and each earthwork at the middle of its rim. A place: {"name", "at": [x, z], "kind"}; the
    kind picks its symbol ("mill", "pit"; anything else a dot)."""
    def middle(e):
        line = e["levels"][0]["line"]
        return [round(sum(p[0] for p in line) / len(line), 1), round(sum(p[1] for p in line) / len(line), 1)]
    mill = HAND_CELLS[0]["at"]
    return [{"name": "The mill", "at": [mill[0] * CELL, mill[1] * CELL], "kind": "mill"},
            {"name": "The old pit", "at": middle(pit), "kind": "pit"},
            {"name": "The Old Hole", "at": middle(hole), "kind": "pit"}] + ([{"name": "Wendwater works", "at": make_pharma_works.middle(), "kind": "works"}]
                                                                       if make_pharma_works.cells() else [])         + ([{"name": "Megacorp robot works (MRMC)", "at": make_mrmc.middle(), "kind": "works"}] if make_mrmc.cells() else []) \
            + ([{"name": "Wyrlstone State Prison", "at": make_prison.middle(), "kind": "works"}] if make_prison.cells() else []) \
            + PLAYER_PLACES


# Places worth a trip that the big map did not name (item 625; walaby, 2026-12-18, the fun audit:
# "I love all of your recommendations"): where to jump, eat, stop on the road, look round and race.
# Each "at" is [x, z] in metres. A dot each (core/map_view.gd: any kind but "mill" and "pit").
PLAYER_PLACES = [
    {"name": "The Leap", "at": [7835.0, 5635.0], "kind": "leap"},            # the gap in the Old Hole's rim fence, 32 m down to the water
    {"name": "Gully's", "at": [-6400.0, 7800.0], "kind": "food"},            # Elm Street Center, Oxgate's strip, square (-64, 78)
    {"name": "Walaby's Road Stop", "at": [800.0, 5400.0], "kind": "stop"},   # the middle of its 25 squares, (6, 52) to (10, 56)
    {"name": "The Branches", "at": [6500.0, -5050.0], "kind": "tower"},      # on the Damhead dam, squares (61, -53) to (69, -48)
    {"name": "The Plat race", "at": [219.0, -850.0], "kind": "race"},       # the start flags (mods/base/scripts/races.gd)
]


def old_pit(land, out_ways):
    """The worked-out pit (OLD_PIT): its earthwork record and its two ways, the oval and the way in.
    land(p) is the map's corner heights between corners (the game adds its roll to it, up to the
    country's "rough")."""
    P = OLD_PIT
    (mx, mz), (hx, hz), r = P["middle"], P["half"], P["round"]
    line = []                               # a rounded oblong, clockwise from its north-west corner's end
    n_arc = max(2, int(math.ceil(math.pi * 0.5 * r / P["corner_step"])))
    for cx, cz, a0 in ((mx + hx - r, mz - hz + r, -90.0), (mx + hx - r, mz + hz - r, 0.0),
                       (mx - hx + r, mz + hz - r, 90.0), (mx - hx + r, mz - hz + r, 180.0)):
        for n in range(n_arc + 1):
            a = math.radians(a0 + 90.0 * n / n_arc)
            line.append([round(cx + r * math.cos(a), 1), round(cz + r * math.sin(a), 1)])
    t = P["track"]
    straight_x = t["half"] - t["radius"]    # the bends' middles are this far east and west of the pit's middle
    oval = []                               # clockwise from the south straight's west end (z south: a quarter turn of +90 is south)
    n_side = max(1, int(math.ceil(2.0 * straight_x / t["side_step"])))
    n_bend = int(round(180.0 / t["bend"]))
    for side, (cx, a0) in enumerate(((mx + straight_x, 90.0), (mx - straight_x, 270.0))):
        sx0 = mx - straight_x if side == 0 else mx + straight_x       # along the straight first
        sz = mz + t["radius"] if side == 0 else mz - t["radius"]
        for n in range(n_side):
            f = n / n_side
            oval.append([round(sx0 + (cx - sx0) * f, 1), round(sz, 1)])
        for n in range(n_bend):
            a = math.radians(a0 - 180.0 * n / n_bend)
            oval.append([round(cx + t["radius"] * math.cos(a), 1), round(mz + t["radius"] * math.sin(a), 1)])
    track = {"name": t["name"], "kind": DIRT_TRACK, "run": oval, "closed": True, "lanes": t["lanes"], "speed": t["speed"], "rank": 1}
    # The way in: from row_3_1's place straight to the first place of the oval's east bend past its
    # straight (where the oval meets the floor nearest the road), down a ramp from ramp_top_z.
    L = P["lane"]
    road = next(w for w in out_ways if w["name"] == L["on"])
    assert any(abs(q[0] - L["from"][0]) < 0.05 and abs(q[1] - L["from"][1]) < 0.05 for q in road["run"]), "the way in must leave a place of " + L["on"]
    end = oval[n_side + L["to_bend"]]
    a, b = L["from"], (end[0], end[1])
    k = (a[1] - L["ramp_top_z"]) / (a[1] - b[1])
    top = (a[0] + (b[0] - a[0]) * k, L["ramp_top_z"])
    run = [[a[0], a[1]]]                    # its places evenly along it, 20 to 150 m apart; the ramp's top need not be one
    whole = math.hypot(b[0] - a[0], b[1] - a[1])
    n_run = max(1, int(math.ceil(whole / 35.0)))
    for n in range(1, n_run):
        f = n / n_run
        run.append([round(a[0] + (b[0] - a[0]) * f, 1), round(a[1] + (b[1] - a[1]) * f, 1)])
    run.append([end[0], end[1]])
    lane = {"name": L["name"], "kind": DIRT_TRACK, "run": run, "lanes": L["lanes"], "speed": L["speed"], "rank": 1}
    # The ramp reaches the floor ramp_short short of the oval, so the oval's own flat strip and the
    # ramp do not meet in a step (a first run had 0.59 m in 2 m there: tools/old_pit.gd, P5).
    f = 1.0 - L["ramp_short"] / math.hypot(b[0] - top[0], b[1] - top[1])
    foot = [round(top[0] + (b[0] - top[0]) * f, 1), round(top[1] + (b[1] - top[1]) * f, 1)]
    record = {"name": P["name"], "face": P["face"], "bare": True, "color": P["color"], "face_color": P["face_color"],
              "levels": [{"y": P["floor"], "how": "cut", "line": line}],
              "ramps": [{"width": L["ramp_width"], "run": [[round(top[0], 1), round(top[1], 1), round(land(top), 1)], foot + [P["floor"]]]}],
              "ways": [t["name"], L["name"]]}
    return record, [track, lane]


def _poly_inside(p, line):
    c = False
    for n in range(len(line)):
        a, b = line[n], line[(n + 1) % len(line)]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


def _poly_depth(p, line):
    """How far inside the closed line p is (negative outside)."""
    best = 1e9
    for n in range(len(line)):
        a, b = line[n], line[(n + 1) % len(line)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = dx * dx + dz * dz
        t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / L))
        best = min(best, math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t))
    return best if _poly_inside(p, line) else -best


def _inset(rim, insets):
    """The rim brought in by insets[n] at each place, along the corner's bisector (mitred)."""
    k = len(rim)
    normals = []
    for n in range(k):
        a, b = rim[n], rim[(n + 1) % k]
        d = unit(sub(b, a))
        nm = (-d[1], d[0])
        mid = mul(add(a, b), 0.5)
        if not _poly_inside(add(mid, mul(nm, 0.5)), rim):
            nm = (d[1], -d[0])
        normals.append(nm)
    out = []
    for n in range(k):
        n0, n1 = normals[n - 1], normals[n]
        bis = unit(add(n0, n1))
        out.append([round(rim[n][0] + bis[0] * insets[n] / dot(bis, n1), 1), round(rim[n][1] + bis[1] * insets[n] / dot(bis, n1), 1)])
    return out


def _clip_south(line, z0):
    """The closed line cut off north of z0 (Sutherland-Hodgman, one half-plane)."""
    out = []
    for n in range(len(line)):
        a, b = line[n - 1], line[n]
        ina, inb = a[1] >= z0, b[1] >= z0
        if inb:
            if not ina:
                f = (z0 - a[1]) / (b[1] - a[1])
                out.append([round(a[0] + (b[0] - a[0]) * f, 1), z0])
            out.append(list(b))
        elif ina:
            f = (z0 - a[1]) / (b[1] - a[1])
            out.append([round(a[0] + (b[0] - a[0]) * f, 1), z0])
    return out


GAME_ROAD_HALF = 7.0        # core/square.gd ROAD_HALF and RAMP_EASE: the game's land is level within this of a corner's lines...
GAME_RAMP_EASE = 0.14       # ...and eases into and out of its slope between them (_ramp_of)


def game_ramp(s):
    """core/square.gd _ramp_of: how far across a square (0 to 1) the land has gone at s from its middle."""
    t = max(0.0, min(1.0, (s + CELL * 0.5 - GAME_ROAD_HALF) / (CELL - GAME_ROAD_HALF * 2.0)))
    q = GAME_RAMP_EASE
    if t < q:
        return t * t / (2.0 * q * (1.0 - q))
    if t > 1.0 - q:
        return 1.0 - (1.0 - t) * (1.0 - t) / (2.0 * q * (1.0 - q))
    return (t - q * 0.5) / (1.0 - q)


def game_land(H, p):
    """The land at p from the corner heights H as the game shapes it (core/square.gd _land_of, before
    its roll), not straight between corners as land() is."""
    i, j = int(math.floor(p[0] / CELL + 0.5)), int(math.floor(p[1] / CELL + 0.5))
    ru, rv = game_ramp(p[0] - i * CELL), game_ramp(p[1] - j * CELL)
    north = H[(i, j)] + (H[(i + 1, j)] - H[(i, j)]) * ru
    south = H[(i, j + 1)] + (H[(i + 1, j + 1)] - H[(i, j + 1)]) * ru
    return north + (south - north) * rv


def old_hole(H, land):
    """The Old Hole (OLD_HOLE): its earthwork record and its water, and the corners inside its rim
    lowered for the far view (H is changed in place; land(p) reads H)."""
    P = OLD_HOLE
    rim = [tuple(p) for p in P["rim"]]
    L = P["levels"]
    face = P["face"]
    top = [list(p) for p in rim]
    middle = _inset(rim, P["middle"])
    floor = _inset(rim, P["floor"])
    wet_insets = [0.0 if n in P["leap"] else P["floor"][n] + P["wet_in"] for n in range(len(rim))]
    wet = _clip_south(_inset(rim, wet_insets), P["wet_north"])
    a, b = rim[P["leap"][0]], rim[P["leap"][1]]
    u = unit(sub(b, a))
    inward = (-u[1], u[0]) if _poly_inside(add(mul(add(a, b), 0.5), (-u[1], u[0])), rim) else (u[1], -u[0])
    s0, s1 = P["hole"]
    hole = [[round(v, 1) for v in add(a, mul(u, s))] for s in (s0, s1)]
    hole += [[round(v, 1) for v in add(add(a, mul(u, s)), mul(inward, P["hole_in"]))] for s in (s1, s0)]
    levels = [(L["top"], top), (L["middle"], middle), (L["floor"], floor), (L["wet"], wet), (L["hole"], hole)]
    # The far view: lower each corner inside the rim, by halving, as far as the land holds.
    g = P["grid"]
    xs, zs = [p[0] for p in rim], [p[1] for p in rim]
    i0, i1 = int(math.floor(min(xs) / CELL + 0.5)), int(math.ceil(max(xs) / CELL + 0.5))
    j0, j1 = int(math.floor(min(zs) / CELL + 0.5)), int(math.ceil(max(zs) / CELL + 0.5))

    def wanted(p):
        """The least the land may be at p: the deepest level p is inside by a face or more (the
        top bench's in its own face and just outside the rim, with keep), or None."""
        d0 = _poly_depth(p, top)
        if d0 < -P["out"]:
            return None
        if d0 < face:
            return L["top"] + P["keep"]
        need = L["top"]
        for y, line in levels[1:]:
            if _poly_depth(p, line) >= face:
                need = y
        return need

    samples = {}
    for (ci, cj) in [(i, j) for j in range(j0, j1 + 1) for i in range(i0, i1 + 1)]:
        pts = []
        x0, z0 = (ci - 1.5) * CELL, (cj - 1.5) * CELL         # the four squares round the corner
        for zi in range(int(2 * CELL / g) + 1):
            for xi in range(int(2 * CELL / g) + 1):
                p = (x0 + xi * g, z0 + zi * g)
                w = wanted(p)
                if w is not None:
                    pts.append((p, w))
        samples[(ci, cj)] = pts
    lowered = []
    for _ in range(2):
        for (ci, cj) in sorted(samples):
            c = ((ci - 0.5) * CELL, (cj - 0.5) * CELL)
            if _poly_depth(c, top) < face:
                continue
            aim = L["top"]
            for y, line in levels[1:]:
                if _poly_depth(c, line) >= 0:
                    aim = y
            was = H[(ci, cj)]
            if was <= aim:
                continue
            ok = lambda: all(game_land(H, p) >= w - 1e-6 for p, w in samples[(ci, cj)])
            lo, hi = 0.0, 1.0
            H[(ci, cj)] = aim
            if not ok():
                for _ in range(12):
                    f = (lo + hi) / 2
                    H[(ci, cj)] = was + (aim - was) * f
                    if ok():
                        lo = f
                    else:
                        hi = f
                H[(ci, cj)] = was + (aim - was) * lo
            H[(ci, cj)] = math.floor(H[(ci, cj)] * 10 + 1e-6) / 10      # rounded down, as the map keeps it; checked again below
            while not ok():
                H[(ci, cj)] = round(H[(ci, cj)] + 0.1, 1)
            if H[(ci, cj)] < was:
                lowered.append(((ci, cj), was, H[(ci, cj)]))
    first = {}
    for k, w0, w1 in lowered:                               # a corner lowered on both passes: its first height, its last
        first[k] = (first.get(k, (w0,))[0], w1)
    lowered = first
    ramps = []
    for r in P["ramps"]:
        run = [list(q) for q in r["run"]]
        for q in run:
            if q[2] is None:
                q[2] = game_land(H, (q[0], q[1]))
        run = [[round(q[0], 1), round(q[1], 1), q[2]] for q in run]
        if len(run) == 3 and r["run"][1][2] is None:          # a middle place with no height: the even slope between the ends
            whole = dist(run[0][:2], run[1][:2]) + dist(run[1][:2], run[2][:2])
            run[1][2] = run[0][2] + (run[2][2] - run[0][2]) * dist(run[0][:2], run[1][:2]) / whole
        ramps.append({"width": r["width"], "run": [[q[0], q[1], round(q[2], 2)] for q in run]})
    record = {"name": P["name"], "face": face, "bare": True, "color": P["color"], "face_color": P["face_color"],
              "levels": [{"y": y, "how": "cut", "line": line} for y, line in levels],
              "ramps": ramps, "station": P["station"]}
    cells = set()
    for zi in range(int(min(zs)), int(max(zs)) + 1, 2):
        for xi in range(int(min(xs)), int(max(xs)) + 1, 2):
            if _poly_depth((xi, zi), wet) > -face:
                cells.add((int(math.floor(xi / CELL + 0.5)), int(math.floor(zi / CELL + 0.5))))
    water = {"name": P["water"]["name"], "level": P["water"]["level"], "cells": [list(c) for c in sorted(cells)]}
    return record, water, {"lowered": sorted((k, v[0], v[1]) for k, v in lowered.items()), "cells": len(cells)}


def plan_squares(plan):
    """Every square [i, j] of a town's plan, from one corner square to the other."""
    (i0, j0), (i1, j1) = plan["squares"]
    return [(i, j) for j in range(min(j0, j1), max(j0, j1) + 1) for i in range(min(i0, i1), max(i0, i1) + 1)]


def installed(block):
    """Whether a base block's scene is in mods/base/blocks/."""
    mod, name = block.split(":", 1)
    return mod == "base" and os.path.exists(os.path.join(HERE, "..", "mods", "base", "blocks", name + ".tscn"))


def town_cells():
    """The map's "cells" for the towns' planned blocks whose scenes are installed (TOWN_PLANS):
    a square of a plan gets its block once mods/base/blocks/<name>.tscn exists, so each block
    item puts its own block on the map (Stanehollow's pub, item 52, was the first)."""
    out = []
    for plan in TOWN_PLANS.values():
        for key, block in sorted(plan["blocks"].items(), key=lambda kv: tuple(int(n) for n in kv[0].split(",")[::-1])):
            mod, name = block.split(":", 1)
            if mod == "base" and os.path.exists(os.path.join(HERE, "..", "mods", "base", "blocks", name + ".tscn")):
                cell = {"at": [int(n) for n in key.split(",")], "block": block}
                if plan.get("turns", {}).get(key, 0):
                    cell["turn"] = plan["turns"][key]
                out.append(cell)
    return out


# Item 450 (walaby, 2026-12-11 04:39, Wave 2): the city's and the mill's districts, from tools/map_sections.json's
# sections in their claim order (a square two sections list is the first one's), each section's district by its
# letter here. In the Plat the Statehouse Quarter's blocks (PLAT_CAPITOL, the PLAT letters) are base:capitol, the
# rest base:downtown. The towns' letters come from TOWN_PLANS.
CITY_DISTRICTS = [("start", "base:downtown"), ("centre", "base:downtown"), ("plat", "base:downtown"),
                  ("north", "base:north_side"), ("north_east", "base:north_east"), ("east", "base:east_side"),
                  ("south", "base:south_side"), ("west", "base:industry"), ("mill", "base:mill_town")]
DISTRICT_LETTERS = {"base:downtown": "d", "base:capitol": "c", "base:north_side": "n", "base:north_east": "o",
                    "base:east_side": "e", "base:south_side": "s", "base:industry": "i", "base:mill_town": "m"}
PLAT_CAPITOL = "qkhC"


def city_districts():
    """{(i, j): district id} for the CITY_DISTRICTS sections' squares, the first claim winning."""
    secs = {s["name"]: s for s in json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["sections"]}
    plat = {}
    for dj, row in enumerate(PLAT["rows"]):
        for di, ch in enumerate(row):
            plat[(PLAT["origin"][0] + di, PLAT["origin"][1] + dj)] = ch
    out = {}
    for name, district in CITY_DISTRICTS:
        for i0, j0, i1, j1 in secs[name]["squares"]:
            for j in range(j0, j1 + 1):
                for i in range(i0, i1 + 1):
                    if (i, j) in out:
                        continue
                    out[(i, j)] = "base:capitol" if name == "plat" and plat.get((i, j), ".") in PLAT_CAPITOL else district
    return out


# Windows 372: the squares Oxgate grew into, beyond its TOWN_PLANS squares, are a district of their own
# (mods/base/districts/oxgate_edge.json), for how many walk there: with none, the whole Pedestrians rule.
EDGE_DISTRICT = ("base:oxgate_edge", "x")
# The name the game shows there (walaby, 2026-12-22): the campus says "Oxgate University", downtown and Main say "Oxgate",
# and the highway's strip, the hospital and the mall keep "the Crossroads" (mods/base/lore/city.json). A square of any later
# part says "Oxgate", unless it is in the highway's columns, ON_HIGHWAY (the road itself is at x -6450, between -65 and -64).
TOWN_DISTRICT, CAMPUS_DISTRICT = ("base:oxgate_town", "t"), ("base:oxgate_university", "u")
ON_HIGHWAY = (-66, -64)


def oxgate_district(tool, square):
    if tool in (make_oxgate_campus, make_oxgate_quad, make_oxgate_stadium):          # (the quad is the campus's north half: walaby, 2026-12-25)
        return CAMPUS_DISTRICT
    if (tool in (make_oxgate_crossroads, make_oxgate_hospital) or (tool in (make_oxgate_edge, make_oxgate_main) and square[0] > -67)
            or ON_HIGHWAY[0] <= square[0] <= ON_HIGHWAY[1]):
        return EDGE_DISTRICT
    return TOWN_DISTRICT


def edge_squares():
    out = {}
    for tool in (make_oxgate_flats, make_oxgate_crossroads, make_oxgate_hospital, make_oxgate_edge, make_oxgate_main, make_oxgate_downtown, make_oxgate_county, make_oxgate_campus, make_oxgate_quad, make_oxgate_college, make_oxgate_east, make_oxgate_streets, make_oxgate_works_west, make_oxgate_south, make_oxgate_cereal, make_oxgate_freight_row, make_oxgate_market, make_oxgate_north, make_oxgate_stadium):
        for c in tool.cells():
            out.setdefault(tuple(c["at"]), oxgate_district(tool, c["at"]))
    return out


def districts_record():
    """The map's "districts" (mods/base/districts/README.md): one letter a square, from the city's sections
    (city_districts) and TOWN_PLANS."""
    letter_at, legend = {}, {}
    for k, district in city_districts().items():
        legend[DISTRICT_LETTERS[district]] = district
        letter_at[k] = DISTRICT_LETTERS[district]
    for plan in TOWN_PLANS.values():
        legend[plan["letter"]] = plan["district"]
        for k in plan_squares(plan):
            letter_at[k] = plan["letter"]
    for k, (district, letter) in edge_squares().items():
        if k not in letter_at:
            legend[letter] = district
            letter_at[k] = letter
    if not letter_at:
        return {}
    i0, i1 = min(k[0] for k in letter_at), max(k[0] for k in letter_at)
    j0, j1 = min(k[1] for k in letter_at), max(k[1] for k in letter_at)
    return {"origin": [i0, j0], "legend": legend,
            "rows": ["".join(letter_at.get((i, j), ".") for i in range(i0, i1 + 1)) for j in range(j0, j1 + 1)]}


def check_walabys_site(cells):
    """Protect the unused parcel and reject duplicate anchors on the site."""
    expected = {tuple(c["at"]): c["block"] for c in WALABYS_CELLS}
    for cell in cells:
        x, z = cell["at"]
        if 5 <= x <= 14 and 51 <= z <= 62:
            if expected.pop((x, z), None) == cell["block"]:
                continue
            raise ValueError(f"Cell ({x}, {z}) is reserved for Walaby's Road Stop at Exit 204")



def ramp_spline(run):
    """Natural cubic by distance. Zero curvature at the mouths, a common tangent
    and curvature either side of every survey place, including the old fillets."""
    lengths = [dist(a, b) for a, b in zip(run, run[1:])]
    # Solve for the second derivatives of both coordinates together.
    upper, rhs = [0.0], [(0., 0.)]
    for i in range(1, len(run) - 1):
        a, b = lengths[i - 1:i + 1]
        den = 2 * (a + b) - a * upper[-1]
        turn = sub(mul(sub(run[i+1], run[i]), 1/b), mul(sub(run[i], run[i-1]), 1/a))
        upper.append(b / den)
        rhs.append(mul(sub(mul(turn, 6), mul(rhs[-1], a)), 1 / den))
    rhs.append((0., 0.))
    for i in reversed(range(1, len(run) - 1)):
        rhs[i] = sub(rhs[i], mul(rhs[i+1], upper[i]))

    def position(i, t):
        u = 1 - t
        base = add(mul(run[i], u), mul(run[i+1], t))
        bend = add(mul(rhs[i], u**3 - u), mul(rhs[i+1], t**3 - t))
        return add(base, mul(bend, lengths[i]**2 / 6))

    return position


def ramp_shape(w, land, lines=()):
    """Keep the junctions and the original span numbers. The extra samples
    belong to one span each and never take part in the junction search."""
    run = w["run"]
    # A survey place within a metre of a square corner uses that corner
    # in the game. Fit through its actual position and pin its height.
    fixed = []
    for i, p in enumerate(run[1:-1], 1):
        corner = [(round(x/CELL + .5)-.5)*CELL for x in p[:2]]
        if dist(p, corner) <= 1:
            p[:2] = corner
            fixed.append(i)
    point = ramp_spline(run)
    # Measure along the curve, then ease the grades over a moving window.
    # Pin the mouths and keep the long, level crest of the downtown deck.
    lengths = []
    for i in range(len(run) - 1):
        points = [point(i, j / 32) for j in range(33)]
        lengths.append(sum(dist(a, b) for a, b in zip(points, points[1:])))
    stations = [0.]
    for length in lengths:
        stations.append(stations[-1] + length)
    heights = [p[2] if len(p) == 3 else land(p) for p in run]
    # The railway passes under two ramps in the Ditch and over two at
    # the quarry. Hold the old clearance, spreading any extra climb back
    # into the approach instead of clipping it off at the crossing.
    for line in lines:
        for i, (a, b) in enumerate(zip(run, run[1:])):
            for c, d in zip(line["run"], line["run"][1:]):
                hit = meet(a, b, c, d)
                if hit is None:
                    continue
                t, u = hit
                road = heights[i] + (heights[i+1] - heights[i]) * t
                rail = c[2] + (d[2] - c[2]) * u
                if road > rail:
                    for n in (i, i+1):
                        if 0 < n < len(run)-1:
                            heights[n] = max(heights[n], road + .1)
                else:
                    for n in (i, i+1):
                        if 0 < n < len(run)-1:
                            heights[n] = min(heights[n], road - .1)

    # Start the climb early enough to follow the design grade, even
    # when the ground between two of the old places is steeper.
    for i in reversed(range(1, len(run)-1)):
        if len(run[i]) == 2:
            limit = lengths[i] * .049
            heights[i] = max(heights[i+1] - limit, min(heights[i+1] + limit, heights[i]))
    for i in range(1, len(run)-1):
        if len(run[i]) == 2:
            limit = lengths[i-1] * .049
            heights[i] = max(heights[i-1] - limit, min(heights[i-1] + limit, heights[i]))

    def height(s):
        i = max(0, min(len(lengths)-1, bisect.bisect_right(stations, s)-1))
        return heights[i] + (heights[i+1] - heights[i]) * (s - stations[i]) / lengths[i]

    def grade(s):
        half = min(20., s, stations[-1] - s)
        if half < 1e-7:
            return height(s)
        cuts = [s-half] + [d for d in stations if s-half < d < s+half] + [s+half]
        return sum((height(a) + height(b)) * (b-a) for a, b in zip(cuts, cuts[1:])) / (4*half)

    for i in fixed:
        for _ in range(4):
            heights[i] += land(run[i]) - grade(stations[i])

    def sample(i, t):
        x, z = point(i, t)
        return [round(x, 5), round(z, 5), round(grade(stations[i] + t * lengths[i]), 6)]

    # Refine the two chords at a sharp joint together, including joints
    # between spans. This also catches a change of grade on a straight.
    samples = [(i, 0., sample(i, 0.)) for i in range(len(lengths))]
    samples.append((len(lengths), 0., sample(len(lengths)-1, 1.)))
    for _ in range(12):
        split = set()
        for i in range(1, len(samples)-1):
            a, b, c = (q[2] for q in samples[i-1:i+2])
            u, v = sub(b, a), sub(c, b)
            bend = abs(math.atan2(u[0]*v[1] - u[1]*v[0], dot(u,v)))
            step = abs((c[2]-b[2])/dist(b,c) - (b[2]-a[2])/dist(a,b))
            if bend > math.radians(1.18) or step > .0039:
                split.update((i-1, i))
            elif bend > .00035:
                for n, length in ((i-1, dist(a,b)), (i, dist(b,c))):
                    if length > 36:
                        split.add(n)
        if not split:
            break
        for n in sorted(split, reverse=True):
            i, t, a = samples[n]
            j, u, b = samples[n+1]
            mid = (t + (u if i == j else 1.)) / 2
            samples.insert(n+1, (i, mid, sample(i, mid)))
    else:
        raise ValueError("could not grade " + w["name"])
    shape = [[] for _ in lengths]
    for i, t, p in samples:
        if t:
            shape[i].append(p)
    w["shape"] = shape
    w["grade"] = [round(grade(s), 6) for s in stations]
    for p, y in zip(run, w["grade"]):
        if len(p) == 3:
            p[2] = y


def curve_ramps(m):
    h = m["heights"]
    ox, oz = h["origin"]
    grid = {(ox+i, oz+j): y for j, row in enumerate(h["rows"]) for i, y in enumerate(row)}
    for w in m["ways"]:
        if w["kind"] == "ramp" and "shape" not in w:
            ramp_shape(w, lambda p: game_land(grid, p), m["lines"])


def write():
    global OUT
    if not RING_1968:
        OUT = ELLIPSE_OUT
    m, notes = build()
    if RING_1968:
        check_walabys_site(m["cells"])
        make_west_ox.apply(m)       # (last, on the finished map: it takes three of the map's own bridges out of the west)
    for name in (EAST_END[0], ROAD_STOP[0]):        # the road into an exit's first ring: its last stretch lies on the ring's shelf
        w = next(w for w in m["ways"] if w["name"] == name)     # and has no walls. The bridges laid since (row_3_1's over the arm)
        w["cut"] = [[len(w["run"]) - 2, len(w["run"]) - 1]]     # added places before it, so its number is taken again here
    downtown_bridges.apply(m)
    notes["curves"] = country_curves.apply(m)       # (after everything that is laid by a country road's name or its corners)
    curve_ramps(m)
    one = lambda v: re.sub(r"(?<=[\[,:])-0\.0(?=[,\]}])", "0.0", json.dumps(v, separators=(",", ":")))     # (minus nothing is nothing: one Python writes it, another does not)
    lines = ["{"]
    for key, v in m.items():
        if key in ("ways", "rivers"):
            lines.append("%s:[" % json.dumps(key))
            lines += ["%s%s" % (one(e), "," if n < len(v) - 1 else "") for n, e in enumerate(v)]
            lines.append("],")
        elif key == "heights":
            lines.append('"heights":{"origin":%s,"rows":[' % one(v["origin"]))
            lines += ["[%s]%s" % (",".join("%g" % h for h in row), "," if n < len(v["rows"]) - 1 else "") for n, row in enumerate(v["rows"])]
            lines.append("]}")
        else:
            lines.append("%s:%s," % (json.dumps(key), one(v)))
    lines.append("}")
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    json.load(open(OUT, encoding="utf-8"))
    kinds = {}
    for e in m["ways"]:
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    print("region.json: %d ways (%s), %d places, %d heights, %d bytes" % (
        len(m["ways"]), ", ".join("%d %s" % (n, k) for k, n in sorted(kinds.items())), sum(len(e["run"]) for e in m["ways"]),
        sum(len(r) for r in m["heights"]["rows"]), os.path.getsize(OUT)))
    if notes["joined"]:
        print("joined to a motorway: " + "; ".join(notes["joined"]))
    if notes["lost"]:
        print("left out, nothing leads to them: " + ", ".join(notes["lost"]))
    print("levee corners raised: %d" % notes["levees"])
    print("the country roads' square corners:\n  " + "\n  ".join(notes["curves"]))
    dl = notes["ditch_line"]
    print("the Ditch Line: %d m, %d places, under from %d to %d m along it, least cover %.2f m, floor at least %.2f m over the water" % (
        dl["length"], dl["places"], dl["under"][0], dl["under"][1], dl["least_cover"], dl["least_over_water"]))
    for name, n, x, z, y, ground in dl["stations"]:
        print("  station %s: place %d at (%.1f, %.1f), rail floor %.2f m, land %.1f m (%.1f m down)" % (name, n, x, z, y, ground, ground - y))
    for c in dl["crossed"]:
        print("  crossed by %s at (%d, %d), %s, %.1f m over the rail floor" % c)
    oh = notes["old_hole"]
    print("the Old Hole: %d corners lowered (%s); the Sump over %d squares" % (len(oh["lowered"]), ", ".join(
        "[%d,%d] %.1f to %.1f" % (k[0], k[1], w0, w1) for k, w0, w1 in oh["lowered"]), oh["cells"]))
    picture(m)


def picture(m):
    """The roads and the water, drawn (only if this folder has a .test to put it in)."""
    if not os.path.isdir(os.path.dirname(PICTURE)):
        return
    e = m["extent"]
    x0, z0, x1, z1 = (e[0] - 0.5) * 100, (e[1] - 0.5) * 100, (e[2] + 0.5) * 100, (e[3] + 0.5) * 100
    k = 0.1
    look = {"motorway": ("#b5482a", 4), "ramp": ("#d9892b", 1.5), "avenue": ("#2c2c2a", 2.5), "country": ("#6e6a5e", 1.5), "main_street": ("#3a3a3d", 1.5), DIRT_TRACK: ("#8a6a44", 1.5), "levee_trail": ("#a39a83", 1)}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % ((x1 - x0) * k, (z1 - z0) * k, (x1 - x0) * k, (z1 - z0) * k),
           '<rect width="100%" height="100%" fill="#dfe3cf"/>']
    first = m["heights"]["origin"]
    for j, row in enumerate(m["heights"]["rows"]):
        for i, h in enumerate(row):
            if h < m["water_level"] or h > 30:
                x, z = (first[0] + i - 0.5) * 100, (first[1] + j - 0.5) * 100
                out.append('<rect x="%.0f" y="%.0f" width="10" height="10" fill="%s"/>' % ((x - 50 - x0) * k, (z - 50 - z0) * k, "#4f86b8" if h < m["water_level"] else "#c3c8a8"))
    for w in m["waters"]:
        for x, z in w["cells"]:
            out.append('<rect x="%.0f" y="%.0f" width="10" height="10" fill="#4f86b8"/>' % ((x * 100 - 50 - x0) * k, (z * 100 - 50 - z0) * k))
    for e in m["ways"]:
        colour, wide = look[e["kind"]]
        pts = e["run"] + ([e["run"][0]] if e.get("closed") else [])
        out.append('<polyline fill="none" stroke="%s" stroke-width="%s" points="%s"/>' % (colour, wide, " ".join("%.1f,%.1f" % ((p[0] - x0) * k, (p[1] - z0) * k) for p in pts)))
        for p in e["run"]:
            if len(p) == 3:
                out.append('<circle cx="%.1f" cy="%.1f" r="1.2" fill="#ffffff" stroke="%s" stroke-width="0.5"/>' % ((p[0] - x0) * k, (p[1] - z0) * k, colour))
    out.append("</svg>")
    with open(PICTURE, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    write()
