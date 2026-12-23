#!/usr/bin/env python3
"""Oxgate's river beyond the gorge at Main: the reach south to the map's edge, and Bottom Road's bridge over it
(docs/towns/oxgate_slice.md, section 3; tools/make_oxgate_river.py is the gorge itself).

    python tools/make_oxgate_reach.py                 checks the map as it is stored (OXGATE_REACH: PASS / FAIL)
    python tools/make_oxgate_reach.py --plan          checks what it would write, on the stored map (before it is in)
    python tools/make_oxgate_reach.py --break=NAME    a made fault, which must FAIL. Made in the tool:
        dam (one row of the bed left up: the river stops at a wall), mirror (no points and no meadows: two ruled
        banks, each the other's twin), steep (the points given an 8 m face), deck (a place of the bridge put on a
        corner of the squares), town (a corner of the town's side lowered: Water Street's ground moves)
      and made in a copy of the map, the tool left right:
        prior (the map as it was before the reach), nocut (its earthworks gone), noy (one place of the deck with
        no height of its own), sag (one place of the deck 14 m low)

tools/make_region.py reads it, after the gorge: lower() sets the reach's corners in the map's "heights",
earthworks() goes into the map's "earthworks", and bridge() turns the places of `row_6_1` over the river into a
deck. The river is in no list of rivers: the sea lies at 0 everywhere, so ground below 0 is the river.

How it is made, the cheap way (Dave: "plain banks and water, nothing modelled that a player cannot reach"):
  1. lower(): the gorge's bed carries on south at the same depth, to the last row of the map's heights, so the
     water runs off the map's edge and never stops at a wall. Its course is set by which 100 m corners go down in
     each row (COURSE): it swings a square west and back, through pools, and the far country, drawn from the
     corners alone, shows it. The corners 100 m west of Water Street's line never move: the town stays up.
     Here and there a corner comes down only to a few metres over the water: a meadow, a terrace.
  2. oxgate_reach_south: the reach's footprint, bank to bank. It changes no height: inside it the land does not
     roll and no field, hedge or tree is planted by rule (core/earthworks.gd, "bare").
  3. oxgate_reach_south_banks: points of land filled out from each bank, of different sizes at uneven distances,
     never one opposite another, so the water's course wanders between them. Two of them are the bridge's
     abutments.
  4. bridge(): `row_6_1` crosses on the roads' own deck, in its own look: the country road's parapets and piers.
     No model. Its ends are the two corners at the banks' tops, which do not move.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
PLAN = "--plan" in sys.argv[1:] if __name__ == "__main__" else False
CELL = 100.0
BED = -4.0                                      # the river's bed (the gorge's, and the map's other rivers')
TOWN_COL = -81                                  # the corners at x -8150, 100 m west of Water Street's line: the town's side, never lowered
SCAN = (-8660.0, -8145.0)                       # west to east: as far as any corner of the reach moves the land
GORGE_END = 84                                  # the gorge's last lowered row (tools/make_oxgate_river.py, REACH)
SOUTH = (85, 105)                               # the rows lowered here: z 8450 to 10450, the last row of the map's heights
EDGE_Z = 10350.0                                # the south edge of the map's squares
WAY = "row_6_1"                                 # Bottom Road: the one road that crosses the reach
ROAD_Z = 9550.0
ROAD_ROW = 96
# The course, row by row: which corners go down, and to what (B is the bed). It leaves the gorge on the gorge's own two
# lines, swings a square west through a pool three corners wide, comes back for the road, and swings west again to
# the map's edge: no two legs alike. A corner at a few metres is a meadow or a terrace beside the water; a swing
# always steps through one, so no bank is a wall. The three rows at the road are the plain two, its ends untouched.
B = BED
STRAIGHT = {-83: B, -82: B}
COURSE = {85: STRAIGHT, 86: STRAIGHT, 87: {-84: 14.0, -83: B, -82: B}, 88: {-84: B, -83: B, -82: B}, 89: {-84: B, -83: B, -82: 12.0},
          90: {-84: B, -83: B}, 91: {-84: B, -83: B}, 92: {-84: B, -83: B, -82: 10.0}, 93: {-84: 18.0, -83: B, -82: B}, 94: STRAIGHT,
          95: STRAIGHT, 96: STRAIGHT, 97: STRAIGHT, 98: {-84: 5.0, -83: B, -82: B}, 99: {-84: B, -83: B, -82: B},
          100: {-85: 9.0, -84: B, -83: B, -82: 8.0}, 101: {-84: B, -83: B}, 102: {-84: B, -83: B}, 103: {-84: B, -83: B, -82: 14.0},
          104: {-84: B, -83: B, -82: 16.0}, 105: {-84: B, -83: B}}
if BREAK == "mirror":
    COURSE = {j: STRAIGHT for j in COURSE}
FACE = 8.0 if BREAK == "steep" else 45.0        # a point comes up to its top over this
BACK = 25.0                                     # a point's line starts this far behind the bank's top
# The points: (where its line starts behind the bank's top (x), middle z, half its length along the bank, how far out
# its nose comes (x), its top). West and east by turns, never one opposite another. The two at ROAD_Z are the bridge's
# abutments, 1.2 m under its deck (as the gorge's west spur is under Main's).
POINTS = [] if BREAK == "mirror" else [
    (-8475.0, 8560.0, 70.0, -8338.0, 18.0), (-8125.0, 8650.0, 80.0, -8262.0, 16.0), (-8575.0, 8960.0, 80.0, -8430.0, 12.0),
    (-8225.0, 9120.0, 55.0, -8330.0, 18.0), (-8475.0, ROAD_Z, 75.0, -8392.0, 25.3), (-8125.0, ROAD_Z, 70.0, -8205.0, 26.2),
    (-8475.0, 9700.0, 50.0, -8345.0, 15.0), (-8125.0, 9840.0, 60.0, -8235.0, 13.0), (-8575.0, 10180.0, 110.0, -8440.0, 7.0),
    (-8225.0, 10120.0, 70.0, -8325.0, 13.0)]
ROAD_ENDS = (-8450.0, -8150.0)                  # the bridge's two ends: the corners at the banks' tops, which do not move
DECK = [-8420.0 + 30.0 * k for k in range(9)]   # the bridge's places between its ends, 30 m apart, none on a corner of the squares
TOOL_FAULTS = ("dam", "mirror", "steep", "deck", "town")
MAP_FAULTS = ("prior", "nocut", "noy", "sag")
NAMES = ("oxgate_reach_south", "oxgate_reach_south_banks")


def corners():
    """The corners lower() sets, with what each is set to."""
    out = {}
    for j in range(SOUTH[0], SOUTH[1] + 1):
        if BREAK == "dam" and j == 93:          # (the fault: one row of the bed left up)
            continue
        for i, y in COURSE[j].items():
            out[(i, j)] = y
    if BREAK == "town":
        out[(TOWN_COL, 90)] = 6.0               # (the fault: the bluff's top brought down beside Water Street)
    return out


def lower(H):
    """The reach's corners, set in the map's heights (H: (i, j) -> metres) once the roads are laid."""
    for k, y in corners().items():
        if k in H:
            H[k] = y
    return H


def point(base, mid, half, nose, top):
    n = int(round(2 * half / 15.0))
    line = [[base, mid - half]]
    for k in range(n + 1):
        u = k / n
        line.append([round(base + (nose - base) * math.sin(math.pi * u) ** 0.8, 1), round(mid - half + 2 * half * u, 1)])
    line.append([base, mid + half])
    return {"how": "fill", "y": top, "line": line}


def earthworks():
    # The footprint follows the course: at each row, from 2 m inside the first corner left alone on the west to 2 m
    # inside the first on the east.
    rows = list(range(SOUTH[0], SOUTH[1] + 1))
    west = [[(min(COURSE[j]) - 1.5) * CELL + 2.0, (j - 0.5) * CELL] for j in rows]
    east = [[(max(COURSE[j]) + 0.5) * CELL - 2.0, (j - 0.5) * CELL] for j in rows]
    z0 = (GORGE_END - 0.5) * CELL + 90.0
    out = [{"name": NAMES[0], "kind": "works", "ways": [WAY], "face": 12.0, "bare": True,
            "levels": [{"how": "cut", "y": 60.0, "line": [[west[0][0], z0]] + west + east[::-1] + [[east[0][0], z0]]}], "ramps": []}]
    if POINTS:
        out.append({"name": NAMES[1], "kind": "works", "ways": [WAY], "face": FACE, "bare": False,
                    "levels": [point(*p) for p in POINTS], "ramps": []})
    return out


def bridge(ways, land):
    """Bottom Road over the river: the places of row_6_1 between the banks' tops become a deck. `land(p)` is the
    map's land at p. Its two ends are corners of the squares the reach leaves alone, and carry the land's own height."""
    w = next(v for v in ways if v["name"] == WAY)
    xw, xe = ROAD_ENDS
    yw, ye = land((xw, ROAD_Z)), land((xe, ROAD_Z))
    xs = list(DECK)
    if BREAK == "deck":
        xs[2] = -8350.0
    run = w["run"]
    keep_w = [p[:2] for p in run if p[0] < xw - 0.1]
    keep_e = [p[:2] for p in run if p[0] > xe + 0.1]
    deck = [[x, ROAD_Z, round(yw + (ye - yw) * (x - xw) / (xe - xw), 2)] for x in xs]
    flip = run[0][0] > run[-1][0]
    span = [[xw, ROAD_Z, round(yw, 2)]] + deck + [[xe, ROAD_Z, round(ye, 2)]]
    w["run"] = (keep_e[:] + span[::-1] + keep_w) if flip else (keep_w + span + keep_e)
    return w


def same(a, b, tol=0.05):
    if isinstance(a, (bool, str)) or isinstance(b, (bool, str)):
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

    def at(rows, k):
        return rows[k[1] - j0][k[0] - i0]

    def put(rows, k, y):
        rows[k[1] - j0][k[0] - i0] = y
    want = corners()
    keys = sorted(want)
    held = all(abs(at(h["rows"], k) - want[k]) < 1e-6 for k in keys) and BREAK not in TOOL_FAULTS
    # The land before the reach: where the map holds it already, its corners are a straight line from Water Street's
    # (x -8050) to the country's (x -8550), which is what they were to 0.4 m; where it does not yet, the map's own.
    old = json.loads(json.dumps(h["rows"]))
    if held:
        for (i, j) in keys:
            put(old, (i, j), at(old, (-80, j)) + (at(old, (-85, j)) - at(old, (-80, j))) * (-80 - i) / 5.0)
    before = E.Land({"heights": dict(h, rows=old), "cell_size": CELL})
    # What this tool writes, on this map.
    m2 = json.loads(json.dumps(m))
    for k in keys:
        put(m2["heights"]["rows"], k, want[k])
    told = E.Land(m2)
    bridge(m2["ways"], lambda p: told.at(p))
    m2["earthworks"] = [e for e in m2.get("earthworks", []) if e["name"] not in NAMES] + earthworks()
    if BREAK in TOOL_FAULTS or PLAN:
        got = m2
        print("  (%s: the map is built from the tool, not read)" % ("a fault made in the tool" if BREAK in TOOL_FAULTS else "--plan"))
    else:
        got = json.loads(json.dumps(m))
        run = next(w for w in got["ways"] if w["name"] == WAY)["run"]
        if BREAK == "prior":
            for k in keys:
                put(got["heights"]["rows"], k, at(old, k))
            got["earthworks"] = [e for e in got["earthworks"] if e["name"] not in NAMES]
            for p in run:
                del p[2:]
        elif BREAK == "nocut":
            got["earthworks"] = [e for e in got["earthworks"] if e["name"] not in NAMES]
        elif BREAK == "noy":
            del next(p for p in run if abs(p[0] + 8300.0) < 0.1)[2:]
        elif BREAK == "sag":
            next(p for p in run if abs(p[0] + 8300.0) < 0.1)[2] -= 14.0
        elif BREAK:
            print("no such fault: %s" % BREAK)
            return 2
    land = E.Land(got)
    works = [e for e in got.get("earthworks", []) if e["name"] in NAMES]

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
    xw, xe = ROAD_ENDS
    # 0. the map holds what this tool writes, to 5 cm
    if BREAK not in TOOL_FAULTS and not PLAN:
        off = [k for k in keys if abs(at(got["heights"]["rows"], k) - want[k]) > 0.05]
        told_e = {e["name"]: e for e in m2["earthworks"] if e["name"] in NAMES}
        wrong = sorted(n for n in set(told_e) | set(e["name"] for e in works) if not same(told_e.get(n), next((e for e in works if e["name"] == n), None)))
        way_ok = same(next(w for w in m2["ways"] if w["name"] == WAY)["run"], next(w for w in got["ways"] if w["name"] == WAY)["run"])
        ok("the map holds what this tool writes", not off and not wrong and way_ok,
           "%d corners, %d earthworks, the %d places of %s" % (len(keys), len(told_e), len(next(w for w in m2["ways"] if w["name"] == WAY)["run"]), WAY) if not off and not wrong and way_ok else
           "%d corners off; earthworks unlike: %s; %s's places %s" % (len(off), ", ".join(wrong) or "none", WAY, "as written" if way_ok else "unlike"))
    zs = [(GORGE_END - 0.5) * CELL + 20.0 * k for k in range(int((EDGE_Z - (GORGE_END - 0.5) * CELL) / 20.0) + 1)]
    # 1. water all the way: at every 20 m from the gorge to the map's edge the river is wet for 60 m or more across,
    #    a boat's channel 30 m wide lies 3 m deep or deeper, and each channel overlaps the next (one course, no bar)
    edges, chans = [], []
    for z in zs:
        wet = [x for x in range(int(SCAN[0]), int(SCAN[1]) + 1) if cut((float(x), z)) < 0.0]
        deep = [x for x in range(int(SCAN[0]), int(SCAN[1]) + 1) if cut((float(x), z)) <= -3.0]
        edges.append((min(wet), max(wet)) if wet else (0, 0))
        chans.append((min(deep), max(deep)) if deep else (0, 0))
    split = sum(1 for z in zs if any(cut((float(x), z)) >= 0.0 for x in range(edges[zs.index(z)][0], edges[zs.index(z)][1] + 1)))
    foot = next((e["levels"][0]["line"] for e in works if e["name"] == NAMES[0]), None)
    stray = sum(1 for z in range(int((GORGE_END - 0.5) * CELL) + 100, int(EDGE_Z), 10) for x in range(int(SCAN[0]), int(SCAN[1]) + 1, 5)
                if cut((float(x), float(z))) < 0.3 and not (foot and E.inside((float(x), float(z)), foot)))
    widths = [b - a for a, b in edges]
    deeps = [b - a for a, b in chans]
    joined = all(min(a[1], b[1]) - max(a[0], b[0]) >= 30 for a, b in zip(chans, chans[1:]))
    ok("water from the gorge to the map's edge", min(widths) >= 60 and min(deeps) >= 30 and joined and split == 0 and stray == 0,
       "%d to %d m wide, its channel %d to %d m, %s; %d places from z %.0f to %.0f; an island at %d of them; %d places under 0.3 m outside the bare footprint" % (
           min(widths), max(widths), min(deeps), max(deeps), "one course" if joined else "BARRED", len(zs), zs[0], zs[-1], split, stray))
    # 2. banks a person can walk (core/player.gd climbs 50 degrees): none steeper than 1 in 1.2, every metre across and along
    steep = (0.0, 0, 0)
    for z in range(int(zs[0]), int(EDGE_Z) + 1, 10):
        hs = [cut((x * 1.0, z * 1.0)) for x in range(int(SCAN[0]), int(SCAN[1]) + 1)]
        steep = max(steep, max((abs(a - b), int(SCAN[0]) + n, z) for n, (a, b) in enumerate(zip(hs, hs[1:]))))
    for x in range(int(SCAN[0]), int(SCAN[1]) + 1, 10):
        hs = [cut((x * 1.0, z * 1.0)) for z in range(int(zs[0]), int(EDGE_Z) + 1)]
        steep = max(steep, max((abs(a - b), x, int(zs[0]) + n) for n, (a, b) in enumerate(zip(hs, hs[1:]))))
    ok("no bank steeper than a person climbs", steep[0] <= 1 / 1.2, "the steepest falls %.2f m in a metre, at (%d, %d)" % steep)
    # 3. the bridge: its ends on ground the reach leaves alone, every place between with a height of its own and none
    #    on a corner of the squares, its places 20 to 150 m apart, an even grade, and well over the water
    w = next(v for v in got["ways"] if v["name"] == WAY)
    over = [p for p in w["run"] if xw - 0.1 <= p[0] <= xe + 0.1]
    deck = [p for p in over if len(p) == 3]
    if len(deck) < 3 or len(deck) != len(over):
        ok("the bridge lands on ground the reach leaves", False, "%d of its %d places over the river have a height of their own" % (len(deck), len(over)))
    else:
        deck.sort()
        ends = [abs(cut((p[0], p[1])) - p[2]) for p in (deck[0], deck[-1])]
        corner = [p for p in deck[1:-1] if abs(p[0] - (round(p[0] / CELL + 0.5) - 0.5) * CELL) <= 2.5]
        gaps = [b[0] - a[0] for a, b in zip(deck, deck[1:])]
        grade = max(abs(b[2] - a[2]) / (b[0] - a[0]) for a, b in zip(deck, deck[1:]))
        line = max(abs(p[2] - (deck[0][2] + (deck[-1][2] - deck[0][2]) * (p[0] - deck[0][0]) / (deck[-1][0] - deck[0][0]))) for p in deck)
        clear = min(p[2] for p in deck if cut((p[0], p[1])) < 0.0) if any(cut((p[0], p[1])) < 0.0 for p in deck) else 0.0
        under = [p[2] - cut((p[0], p[1])) for p in deck[1:-1]]
        ok("the bridge lands on ground the reach leaves", max(ends) <= 0.05 and not corner and min(gaps) >= 20.0 and max(gaps) <= 150.0 and line <= 0.05 and clear >= 20.0 and min(under) >= 0.5,
           "its ends %.2f and %.2f m off the land at x %.0f and %.0f; %d places, %.0f to %.0f m apart; a straight grade of %.2f in 100; %.1f m over the water; the land %.1f m under it at the least" % (
               ends[0], ends[1], deck[0][0], deck[-1][0], len(deck), min(gaps), max(gaps), grade * 100.0, clear, min(under)))
    # 4. nothing built is wet or lowered (walaby: "the town stays up where it is"): no block on a square a lowered
    #    corner touches, the land of every square with a block near the reach what it was, Water Street's ground
    #    unmoved, and so every other road's (all but the bridge's own stretch)
    low = []
    for c in got["cells"]:
        i, j = c["at"]
        if any((i + a, j + b) in want for a in (0, 1) for b in (0, 1)):
            low.append(c["block"])
            continue
        if abs(i * CELL - (xw + xe) / 2) > 800 or not (SOUTH[0] - 4) * CELL < j * CELL < (SOUTH[1] + 4) * CELL:
            continue
        for dx in (-50, -25, 0, 25, 50):
            for dz in (-50, -25, 0, 25, 50):
                p = (i * CELL + dx, j * CELL + dz)
                if abs(before.at(p) - cut(p)) > 0.02:
                    low.append(c["block"])
    street = max(abs(before.at((-8050.0 + dx, z)) - cut((-8050.0 + dx, z))) for z in range(8400, 10450, 10) for dx in (-8.0, 0.0, 8.0))
    roads_moved = []
    for v in got["ways"]:
        for a, b in zip(v["run"], v["run"][1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 10.0))
            for k in range(n + 1):
                p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                if not (SCAN[0] - 300 < p[0] < SCAN[1] + 400 and zs[0] - 200 < p[1] < EDGE_Z + 200):
                    continue
                if v["name"] == WAY and xw - 0.1 <= p[0] <= xe + 0.1:
                    continue
                if abs(before.at(p) - cut(p)) > 0.02:
                    roads_moved.append(v["name"])
    town = sorted(k for k in keys if k[0] >= TOWN_COL and abs(at(got["heights"]["rows"], k) - at(old, k)) > 0.02) if BREAK not in MAP_FAULTS else []
    ok("no built square is wet or lowered", not low and street < 0.02 and not roads_moved and not town,
       "%d squares looked at; no corner moves from x %.0f east; Water Street's ground moves %.2f m; no other road's ground moves" % (len(got["cells"]), (TOWN_COL - 0.5) * CELL, street) if not low and not roads_moved and not town else
       "corners moved on the town's side: %s; %s; Water Street's ground moves %.2f m; roads moved: %s" % (town or "none", ", ".join(sorted(set(low))[:4]) or "no block", street, ", ".join(sorted(set(roads_moved))) or "none"))
    # 5. the two banks are not each other's mirror, and they wander (walaby: "the more things dont feel symmetrical..."):
    #    each water's edge moves about, the middle of the water moves, and the west bank is not the east bank's width
    def across(z, x0, step):
        x, a, b = x0, None, None
        while a is None or b is None:
            y = cut((x, z))
            if a is None and y >= 0.0:
                a = x
            if b is None and y >= 15.0:
                b = x
            x += step
            if abs(x - x0) > 500:
                return 999.0
        return abs(b - a)
    mids = [(a + b) / 2.0 for a, b in edges]
    east = [across(z, mid, 1.0) for z, mid in zip(zs, mids)]
    west = [across(z, mid, -1.0) for z, mid in zip(zs, mids)]
    unlike = sum(abs(a - b) >= 8.0 for a, b in zip(east, west))
    we, ee = [a for a, b in edges], [b for a, b in edges]
    ok("the banks are not a mirror, and they wander", max(we) - min(we) >= 60 and max(ee) - min(ee) >= 60 and max(mids) - min(mids) >= 60 and unlike >= len(zs) // 3,
       "the west water's edge moves %d m, the east's %d m and the water's middle %.0f m; the west bank is 8 m or more wider or narrower than the east at %d of %d places" % (
           max(we) - min(we), max(ee) - min(ee), max(mids) - min(mids), unlike, len(zs)))
    # 6. it is the gorge's river: at the join the bed is the gorge's, with no step, and at the map's edge it is still a river
    join = [cut((x, z)) for z in (8350.0, 8400.0, 8450.0, 8500.0) for x in (-8320.0, -8300.0, -8280.0)]
    edge = [cut((sum(chans[-1]) / 2.0 + dx, EDGE_Z)) for dx in (-20.0, 0.0, 20.0)]
    ok("one river: the gorge's, to the edge", max(join) <= BED + 0.1 and max(edge) <= BED + 0.1, "the bed at %.1f m or lower at the join and %.1f at the map's edge" % (max(join), max(edge)))
    print("OXGATE_REACH: %s" % ("PASS" if not bad else "FAIL (%s)" % ", ".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(check())
