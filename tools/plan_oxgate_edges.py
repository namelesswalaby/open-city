#!/usr/bin/env python3
"""The rest of walaby's brief of 2026-12-22 (docs/towns/oxgate_brief.md, 2 to 6 and 9): the home plots, with one lane of six homes drawn in
full; the river homes; the newer bridge on row_3_1; the theme park nobody built; the students' path and the strip redrawn round it; and what
each part of the town comes to, for the build order. A drawing: nothing in the game reads it. x is east, z is south, metres.

    python tools/plan_oxgate_edges.py            the checks (PLAN_EDGES: PASS or FAIL)
    python tools/plan_oxgate_edges.py --draw     and art/map/oxgate_{plots,lane,river_homes,newer_bridge,theme_park,path}.png
    --break=small | bare | zebra | sealed | dark | low | steep | flood | pile | squeeze | open | unguarded | bell | lots | stall | stripes     made faults, each must FAIL
"""
import json
import math
import os
import random
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
import plan_oxgate_districts as D           # noqa: E402

O, G, W = D.O, D.G, D.W
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
HALF_ACRE = 2023.0

# ---- 2. the home plots: lanes off the mile roads, plots of half an acre and more, trees between them ----------------------
# (name, zone, its line, the narrowest and widest plot, how deep)
LANES = [
    ("Sawmill Lane", "Highway plots", [(-7150, 3150), (-7170, 3290), (-7110, 3420), (-7140, 3560), (-7230, 3680), (-7210, 3830)], None, None),
    ("Quarry Turn", "Highway plots", [(-8050, 3560), (-7900, 3600), (-7760, 3540), (-7590, 3610), (-7480, 3760), (-7540, 3920), (-7480, 4080)], (58, 95), (70, 105)),
    ("Bend Lane", "Highway plots", [(-7700, 4750), (-7690, 4590), (-7590, 4470), (-7430, 4430), (-7300, 4330)], (55, 90), (60, 95)), ("Ridge Lane", "Highway plots", [(-6450, 3700), (-6590, 3740), (-6720, 3680), (-6850, 3760), (-6880, 3930)], (60, 100), (70, 110)),
    ("Hollow Road", "North-west plots", [(-9650, 3900), (-9450, 3860), (-9260, 3950), (-9060, 3880), (-8870, 3960), (-8660, 3900), (-8420, 3980), (-8050, 3950)], (65, 130), (75, 115)),
    ("Stump Lane", "North-west plots", [(-9060, 3880), (-9010, 3730), (-9070, 3580), (-8960, 3440), (-8990, 3330)], (60, 100), (70, 110)), ("Clay Pit Lane", "North-west plots", [(-8660, 3900), (-8690, 4070), (-8610, 4230), (-8680, 4390), (-8620, 4530)], (60, 110), (70, 110)),
    ("Levee Lane", "Far bank plots", [(-9650, 5500), (-9470, 5540), (-9290, 5470), (-9110, 5550), (-8930, 5500), (-8800, 5620), (-8820, 5800), (-8740, 5960)], (60, 110), (70, 105)), ("Alder Lane", "Far bank plots", [(-9110, 5550), (-9150, 5370), (-9060, 5200), (-9110, 5030)], (60, 100), (70, 100)),
    ("Cannery Lane", "Inside the bend", [(-6450, 5050), (-6620, 5080), (-6790, 5060), (-6960, 5160), (-7090, 5290), (-7270, 5320), (-7420, 5430)], (46, 80), (50, 75)), ("Island Lane", "Inside the bend", [(-8050, 5490), (-7900, 5470), (-7760, 5490), (-7640, 5450), (-7540, 5510)], (46, 80), (50, 70)),
    ("Meadow Lane", "North meadow plots", [(-5900, 4750), (-5880, 4900), (-5780, 5030), (-5820, 5190), (-5730, 5340), (-5780, 5470)], (50, 85), (55, 85)), ("Track Lane", "North meadow plots", [(-5450, 4750), (-5470, 4880), (-5380, 5000), (-5420, 5130)], (50, 90), (55, 80)),
    ("Whistle Lane", "Railway plots", [(-4850, 5350), (-4680, 5320), (-4530, 5400), (-4340, 5370), (-4180, 5460), (-3980, 5520), (-3780, 5480), (-3560, 5560), (-3250, 5540)], (50, 90), (55, 85)), ("Signal Lane", "Railway plots", [(-4530, 5400), (-4560, 5250), (-4500, 5120)], (50, 80), (50, 75)),
    ("Osier Lane", "East bend plots", [(-3250, 5900), (-3080, 5870), (-2910, 5940), (-2720, 5920), (-2560, 6020), (-2490, 6170)], (55, 95), (60, 90)),
]
# 3. The river homes: over the river, still Oxgate. Lanes off the road by the motorway, down to the water.
RIVER_LANES = [
    ("Ferry Lane", "River homes", [(-50, 6750), (-240, 6790), (-430, 6740), (-640, 6800), (-840, 6760), (-1010, 6770), (-1130, 6870), (-1160, 7030), (-1215, 7190), (-1245, 7380), (-1290, 7540)], (42, 75), (50, 80)),
    ("Skiff Lane", "River homes", [(-430, 6740), (-460, 6920), (-390, 7090), (-450, 7260), (-400, 7420)], (46, 80), (55, 85)),
    ("Landing Road", "River homes", [(-50, 7950), (-270, 7980), (-500, 7920), (-720, 7990), (-930, 7950), (-1130, 8020), (-1280, 8005), (-1360, 8100), (-1385, 8260), (-1440, 8420), (-1465, 8590), (-1475, 8740)], (40, 70), (48, 75)),
    ("Anchor Lane", "River homes", [(-720, 7990), (-760, 7820), (-700, 7670), (-770, 7530)], (46, 80), (55, 80)), ("Tiller Lane", "River homes", [(-500, 7920), (-480, 8110), (-560, 8280), (-520, 8470)], (46, 85), (55, 85)),
    ("Long Reach Lane", "River homes", [(-50, 9050), (-260, 9020), (-470, 9090), (-690, 9040), (-900, 9110), (-1110, 9060), (-1330, 9080), (-1460, 9040), (-1500, 9160), (-1530, 9300), (-1575, 9430)], (44, 80), (50, 85)),
]
LANDING = {"bar": (-1385, 7945, -1363, 7967), "store": (-1385, 7975, -1367, 7991), "lot": (-1350, 7922, -1285, 7976), "slip": [(-1365, 8004), (-1440, 8000), (-1540, 7996)]}

# The one lane in full: plots by where they start along Sawmill Lane, side, width, depth; then the house on each. A house's
# rooms are (name, x0, z0, x1, z1) with the road at z 0; doors are points on a wall two rooms share, or on an outside wall.
SAWMILL = [(150, 1, 78, 98), (175, -1, 92, 84), (268, 1, 66, 90), (330, -1, 74, 105), (440, 1, 88, 82), (520, -1, 70, 96)]
HOUSES = [
    ("The old farmhouse", "A widow and her grown son; she sells eggs", "kit_farmhouse, remade with rooms", 34, "a barn, a hen run, a truck that runs and one that does not", 2,
     [([("hall", 5, 0, 7, 10), ("kitchen", 0, 4.5, 5, 10), ("parlour", 0, 0, 5, 4.5), ("living room", 7, 0, 12, 6), ("wash house", 7, 6, 12, 10)], [(6, 0), (5, 7), (5, 2), (7, 3), (7, 8), (2.5, 10)]),
      ([("landing", 5, 2.5, 7, 10), ("bedroom 1", 0, 0, 5, 5), ("bedroom 2", 0, 5, 5, 10), ("bedroom 3", 7, 0, 12, 6), ("bathroom", 7, 6, 12, 10), ("box room", 5, 0, 7, 2.5)], [(5, 4), (5, 7), (7, 4), (7, 8), (6, 2.5)])]),
    ("The long low house", "A crane driver, a nurse and three children", "new", 27, "a trampoline, a pool that is green by August", 3,
     [([("entry", 8, 0, 10, 8), ("living room", 2.5, 0, 8, 8), ("den", 0, 0, 2.5, 8), ("kitchen", 10, 4, 14, 8), ("bathroom", 10, 0, 12.5, 4), ("corridor", 12.5, 2.8, 20, 4), ("bedroom 1", 14, 4, 20, 8), ("bedroom 2", 12.5, 0, 16, 2.8), ("bedroom 3", 16, 0, 20, 2.8)],
       [(9, 0), (8, 3), (2.5, 4), (10, 6), (10, 2), (13.3, 4), (16, 4), (14, 2.8), (18, 2.8), (12, 8)])]),
    ("The cabin", "A retired river pilot", "new", 41, "a woodpile, a rowing boat upside down", 1,
     [([("room", 0, 0, 8, 6), ("kitchen", 0, 6, 5, 9), ("bathroom", 5, 6, 8, 9)], [(4, 0), (2, 6), (6.5, 6), (1, 9)]), ([("loft", 1.5, 0, 6.5, 9)], [])]),
    ("The mobile home and the big shed", "Two brothers who fix engines", "kit_mobile_home, remade with rooms", 52, "a shed twice the size of the house, five cars, one theirs", 4,
     [([("lounge", 0, 0, 5, 5), ("kitchen", 0, 5, 5, 8.5), ("passage", 0, 8.5, 1.4, 13), ("bathroom", 1.4, 8.5, 5, 10.8), ("bedroom 2", 1.4, 10.8, 5, 13), ("bedroom 1", 0, 13, 5, 16.5)], [(5, 3), (2.5, 5), (.7, 8.5), (1.4, 9.5), (1.4, 12), (.7, 13), (5, 7)])]),
    ("The brick house", "A teacher at the second college and her mother", "new", 30, "roses, a greenhouse, two beehives by the trees", 2,
     [([("hall", 5.5, 0, 8, 9), ("living room", 0, 0, 5.5, 5), ("kitchen", 0, 5, 5.5, 9), ("bedroom 1", 8, 0, 13, 4.5), ("bathroom", 8, 4.5, 10.5, 9), ("bedroom 2", 10.5, 4.5, 14, 9), ("garage", -6.5, 1.5, 0, 8)], [(7, 0), (5.5, 2), (5.5, 7), (8, 2), (8, 7), (12, 4.5), (0, 6.5), (-3, 1.5), (3, 9)])]),
    ("The barn someone moved into", "A sculptor and whoever is staying", "new, on kit parts of the sale yard's barn", 46, "steel bent into birds, a kiln, a goat", 3,
     [([("workshop", 0, 0, 10, 9), ("kitchen", 0, 9, 6, 15), ("stairs", 6, 9, 10, 12), ("washroom", 6, 12, 10, 15)], [(5, 0), (3, 9), (8, 9), (6, 10.5), (6, 13.5), (0, 12)]),
      ([("stairs", 6, 9, 10, 12), ("gallery", 0, 0, 10, 9), ("bedroom 1", 0, 9, 6, 15), ("bathroom", 6, 12, 10, 15)], [(8, 9), (6, 10.5), (8, 12)])]),
]
# what stands outside each house: (what, along and behind from the middle of its front, width, depth, colour)
RED, GREY, BLUE, GLASS, SOIL = (150, 60, 48), (150, 146, 140), (92, 156, 212), (190, 220, 224), (150, 122, 84)
EXTRAS = [[("barn", -26, 18, 11, 16, RED), ("hen run", 14, 20, 8, 6, SOIL)], [("pool", 4, 14, 9, 5, BLUE), ("trampoline", -12, 16, 4, 4, (60, 60, 70))], [("woodpile", 9, 2, 5, 2, SOIL), ("boat", -10, 6, 2, 5, GREY)],
          [("shed", 9, 2, 13, 14, GREY), ("car", -10, -8, 2, 4.5, RED), ("car", -14, -3, 2, 4.5, BLUE)], [("greenhouse", 2, 15, 6, 3, GLASS), ("beehives", -14, 28, 3, 1.5, SOIL)], [("kiln", 12, 6, 3, 3, RED), ("steel", -14, -8, 5, 3, GREY)]]
if BREAK == "sealed":                       # the pilot's bathroom door bricked up
    HOUSES[2][6][0][1].remove((6.5, 6))
if BREAK == "dark":                         # a bedroom walled in on every side
    HOUSES[4][6][0][0].append(("scullery", 14, 4.5, 16, 9)); HOUSES[4][6][0][0].append(("larder", 8, 9, 16, 10)); HOUSES[4][6][0][1].extend([(14, 7), (15, 9)])
if BREAK == "flood":                        # the river lanes laid 110 m too far west
    RIVER_LANES = [(n, z, [q[0]] + [(x - 110, y) for x, y in q[1:]], w, d) for n, z, q, w, d in RIVER_LANES]

# ---- 4. the newer bridge ------------------------------------------------------------------------------------------------------
DECK_TOP = 7.0 if BREAK == "low" else 11.0  # over the water; its steel is 2 m deep, and a towboat needs 9
CREST = (-1240, -960)                       # level over the river, then down to the land each side
BRIDGE_GRADE = .075 if BREAK == "steep" else .04
SECTION = [("rail", .5), ("shoulder", 1.5), ("lane", 3.5), ("lane", 3.5), ("shoulder", 1.5), ("barrier", .5), ("path for people walking and cycling to a shift", 3.0), ("rail", .5)]

# ---- 5. the theme park: what the lorries left -----------------------------------------------------------------------------------
# (what, how many loose pieces, x, z, turned by, the pile's length and width)
PILES = [("steel tube, long", 14, -3720, 2300, 20, 12, 5), ("steel tube, short", 18, -3692, 2338, -35, 7, 5), ("timber beams", 16, -3590, 2252, 5, 8, 6), ("concrete rings", 9, -3470, 2362, 0, 11, 9), ("cable drums", 7, -3572, 2404, 60, 12, 8), ("track, straight lengths", 8, -3795, 2415, -12, 14, 6),
         ("track, curved lengths", 6, -3745, 2478, 48, 13, 8), ("crates", 15, -3315, 2262, 15, 11, 9), ("plastic seats, wrapped", 20, -3272, 2305, -20, 8, 6), ("tyres", 22, -3372, 2470, 0, 9, 9), ("scaffold planks", 14, -3640, 2612, 30, 8, 5), ("sacks of cement gone hard", 12, -3530, 2655, -8, 6, 5)]
if BREAK == "pile":
    PILES[1] = PILES[1][:2] + (-3718, 2302) + PILES[1][4:]
PARK_HUT, PARK_SLAB, PARK_BOX = (-3398, 2700, -3389, 2705), (-3670, 2490, -3610, 2535), [(-3190, 2420, -3184, 2432), (-3176, 2425, -3170, 2437)]
PARK_ROAD = [(-3250, 3150), (-3300, 3010), (-3390, 2880), (-3415, 2740), (-3450, 2580), (-3520, 2480), (-3525, 2330), (-3630, 2312)]

# ---- 6. the students' path and the strip round it ------------------------------------------------------------------------------
# What fits between the lots that are signed, 22 m, from one edge to the other: (what, metres). The first is behind Gully's, west to east.
BANDS = {
    "Thirteenth Street, behind Gully's and by the mall": [("verge", .5), ("access lane", 6.0), ("grass and trees", 5.0), ("path", 3.5), ("grass and trees", 5.0), ("hedge", 2.0)],
    "University Avenue, by the hospital": [("hedge", 1.5), ("grass", 1.5), ("path", 3.5), ("grass and trees", 5.0), ("street", 7.0), ("pavement", 3.5)],
    "Court Street, by the mall": [("hedge", 1.5), ("grass", 1.5), ("path", 3.5), ("grass and trees", 5.0), ("street", 7.0), ("pavement", 3.5)],
    "Everywhere else": [("grass and trees", 6.0), ("path", 3.5), ("grass and trees", 6.0)],
}
if BREAK == "squeeze":
    BANDS["University Avenue, by the hospital"][4] = ("street", 11.0)
LAMP = 60.0 if BREAK == "open" else 27.0

mid = lambda q: (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))


def area(q):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) / 2


def along(line, s):
    for a, b in zip(line, line[1:]):
        L = math.dist(a, b)
        if s <= L:
            return (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L), ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        s -= L
    return None, None


def plots(g):
    """Every lane's plots: a list of {lane, zone, lot, house, trees, seen}. Trees stand round the edges; a house shows from the lane where they leave a gap."""
    t, out = D.Taken(), []
    for n, q in [(w["name"], [p[:2] for p in w["run"]]) for w in G.MAP["ways"] if not w.get("closed")]:
        if any(-9900 < p[0] < 700 and 2900 < p[1] < 9800 for p in q):
            t.line(q, 10.0, n)
    t.line([p for p in O.railway()[0] if p[1] > 2500], 20.0, "railway")
    for n, _, q in O.PLACES:
        if "yards" in n or "Truck" in n or "Lumber" in n:
            t.add(D.rect(min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)), n)
    t.add(D.rect(-1395, 7912, -1275, 7996), "the landing")
    lines = [(n, z, O.smooth(q, 20.0), w, d) for n, z, q, w, d in LANES + RIVER_LANES]
    for n, _, q, _, _ in lines:
        t.line(q, 5.0, n)
    for n, z, q, w, d in lines:
        total, rnd = sum(math.dist(a, b) for a, b in zip(q, q[1:])), random.Random(n)
        todo = [(s + v, side, a, b, i) for i, (s, side, a, b) in enumerate(SAWMILL) for v in range(-60, 215, 5)] if w is None else [(s, side, rnd.uniform(*w), rnd.uniform(*d), -1) for side in (1, -1) for s in range(int(rnd.uniform(15, 50)), int(total), 9)]
        stood = set()
        for k, (s, side, wide, deep, i) in enumerate(todo):
            if i in stood:
                continue
            if BREAK == "small":
                wide, deep = min(wide, 34), min(deep, 48)
            p, u = along(q, s)
            e, _ = along(q, s + wide) if s + wide < total else (None, None)
            if not e:
                continue
            L = math.dist(p, e)
            u = ((e[0] - p[0]) / L, (e[1] - p[1]) / L)
            v = (-u[1] * side, u[0] * side)
            P = lambda a, b, p=p, u=u, v=v: (p[0] + u[0] * a + v[0] * (b + 5.5), p[1] + u[1] * a + v[1] * (b + 5.5))
            lot = [P(0, 0), P(wide, 0), P(wide, deep), P(0, deep)]
            if z == "River homes" and BREAK != "flood" and min(g.at(*P(x, y)) for x in (0, wide) for y in (0, deep * .4, deep * .75)) < 2.0:
                continue                    # a garden may run down to the river, a house stands above it
            if t.hit(lot) or not (z == "River homes" and BREAK == "flood") and any(O.any_bank(c) < (12 if z == "River homes" else 25) for c in lot + [mid(lot)]):
                continue
            t.add(lot, "plot")
            stood.add(i if i >= 0 else None)
            r2 = random.Random(n + str(k) + str(side))
            back = HOUSES[i][3] if w is None else deep * r2.uniform(.32, .62)
            at = r2.uniform(.3, .6) * wide
            gate = (r2.uniform(.12, .3) if at > wide * .45 else r2.uniform(.7, .88)) * wide
            bw, bd = (12, 10) if w is None else (r2.uniform(10, 17), r2.uniform(8, 11))
            if w is None:
                rooms = HOUSES[i][6][0][0]
                x0, bw, bd = min(r[1] for r in rooms), max(r[3] for r in rooms) - min(r[1] for r in rooms), max(r[4] for r in rooms)
                at = min(max(at, bw / 2 + 5), wide - bw / 2 - 5)
            house = [P(at - bw / 2, back), P(at + bw / 2, back), P(at + bw / 2, back + bd), P(at - bw / 2, back + bd)]
            drive = [P(gate, -3), P(gate, back * .45), P(gate + (at - gate) * .4, back * .8), P(at + (bw / 2 + 5) * (1 if gate > at else -1), back + 4)]
            trees = []
            open_front = r2.random() < .25 and w is not None
            for a in [x * 4.6 for x in range(int(wide / 4.6) + 1)]:
                for b in (3, 8.5, 14) if not open_front else (3,):
                    if (not open_front or r2.random() < .25) and abs(a - gate) > 3.6:
                        trees.append(P(a + r2.uniform(-1.4, 1.4), b + r2.uniform(-1.6, 1.6)))
                trees.append(P(a, deep - r2.uniform(1, 6)))
            for b in [x * 6.5 for x in range(2, int(deep / 6.5))]:
                trees += [P(r2.uniform(.5, 5), b), P(wide - r2.uniform(.5, 5), b)]
            if BREAK == "bare":
                trees = []
            c = mid(house)
            seen = tries = 0
            for m in range(-12, 13):
                e, _ = along(q, s + wide / 2 + m * 9) if 0 < s + wide / 2 + m * 9 < total else (None, None)
                if e:
                    tries += 1
                    seen += not any(W.D.seg_dist(e, c, x, x) < 2.3 for x in trees)
            out.append({"lane": n, "zone": z, "lot": lot, "house": house, "drive": drive, "trees": trees, "seen": seen / max(1, tries), "area": wide * deep, "P": P, "at": at, "back": back, "bw": bw, "side": side, "x0": x0 if w is None else 0, "i": i})
    return out, lines


def rooms_ok():
    """Every room of the six houses can be walked to from the front door, and every room people sit or sleep in has an outside wall."""
    bad = []
    on = lambda r, p: r[1] - 1e-6 <= p[0] <= r[3] + 1e-6 and r[2] - 1e-6 <= p[1] <= r[4] + 1e-6 and (min(abs(p[0] - r[1]), abs(p[0] - r[3])) < 1e-6 or min(abs(p[1] - r[2]), abs(p[1] - r[4])) < 1e-6)
    for name, _, _, _, _, _, floors in HOUSES:
        seen = set()
        for k, (rooms, doors) in enumerate(floors):
            for a in rooms:
                for b in rooms:
                    if a is not b and min(a[3], b[3]) - max(a[1], b[1]) > .01 and min(a[4], b[4]) - max(a[2], b[2]) > .01:
                        bad.append("%s: %s over %s" % (name, a[0], b[0]))
            links = [[r[0] for r in rooms if on(r, p)] for p in doors]
            if any(len(q) not in (1, 2) for q in links):
                bad.append("%s: a door between nothing" % name)
            got = {r for q in links if len(q) == 1 for r in q} if k == 0 else {rooms[0][0]}           # the stairs, the landing or the loft: first in the list
            grow = True
            while grow:
                grow = False
                for q in links:
                    if len(q) == 2 and (q[0] in got) != (q[1] in got):
                        got |= set(q)
                        grow = True
            bad += ["%s: no way into the %s" % (name, r[0]) for r in rooms if r[0] not in got]
            for r in rooms:
                if not any(w in r[0] for w in ("bedroom", "living", "kitchen", "lounge", "room", "den", "parlour", "loft")) or "box" in r[0] or "bath" in r[0] or "wash" in r[0]:
                    continue
                free = 0.0
                for ax, side in ((0, r[1]), (0, r[3]), (1, r[2]), (1, r[4])):
                    lo, hi = (r[2], r[4]) if ax == 0 else (r[1], r[3])
                    for s in range(int((hi - lo) / .1)):
                        v = lo + s * .1 + .05
                        free += .1 * (not any(q is not r and (min(abs(side - q[1]), abs(side - q[3])) < 1e-6 and q[2] < v < q[4] if ax == 0 else min(abs(side - q[2]), abs(side - q[4])) < 1e-6 and q[1] < v < q[3]) for q in rooms))
                if free < 1.6:
                    bad.append("%s: no window in the %s" % (name, r[0]))
    return bad


def deck(x, g):
    """The newer bridge's road at x: level over the river, a steady grade down to the land."""
    d = max(0.0, CREST[0] - x, x - CREST[1])
    return max(g.at(x, 4750), DECK_TOP - d * BRIDGE_GRADE)


def ways_net(shut_x=None):
    e = {}
    key = lambda p: (round(p[0] / 5), round(p[1] / 5))
    for w in G.MAP["ways"]:
        if not w.get("closed"):
            for a, b in zip(w["run"], w["run"][1:]):
                if shut_x and w["name"] == "row_3_1" and a[0] < shut_x < b[0]:
                    continue
                for p, q in ((a, b), (b, a)):
                    e.setdefault(key(p), []).append((key(q), math.dist(a[:2], b[:2]), None))
    return e, key


def roads():
    """Every road the path could meet: (name, its line, half its width). Those there are now, the signed streets of the
    crossroads, the new ones and the drives. By the hospital and the mall the signed streets are as BANDS redraws them."""
    import plan_oxgate_crossroads as C
    out = [(w["name"], [tuple(p[:2]) for p in w["run"]], 4.5) for w in G.MAP["ways"]] + [(n, q, 3.25) for _, n, _, q in D.ROADS]
    for s in C.street_list():
        q = [tuple(p) for p in s["line"]]
        if s["kind"] != "street" or s["name"] == "Thirteenth Street" or max(p[0] for p in q) < -6400:
            continue                            # (Thirteenth is the lane, below)
        if s["name"] in ("University Avenue", "Court Street"):
            q = [(x, z + 4) for x, z in q]
        if q[0] == (-6150, 8050):                # the mall's drive starts from Court Street, wherever that lies
            q[0] = (-6150, 8054)
        out.append((s["name"], q, 7.0 if s["name"] == "Mall Drive" else 3.5))
    return out + [("the strip's lane", [(-6357.5, 7550), (-6357.5, 8450)], 3.0)] + [("a drive, " + n, q, w) for n, w, q in D.DRIVES]


# Where the path is protected, each written down by hand and held against every road it really meets: (road, x, z, how).
LIGHTS, RAISED, ZEBRA = "its own lights", "a raised crossing", "a zebra crossing"
# The second college's three were lights in the drawing; the college built zebra stripes at (-3210, 7950) on Main Street East and on
# col_-2_2 at z 7703, 7818 and 7942 (tools/make_oxgate_college.py, CROSSINGS), and the plan takes them as built (Emmett's ruling, 2026-12-23).
# The path's meeting at z 7984 is drawn 42 m from the built zebra at 7942: it stays a zebra where the drawing has it. built_zebras() below
# holds every zebra against the squares as built: where the path is on the ground, its stripes must be too.
PROTECTED = [
    ("Cemetery Lane", -4349, 8049, RAISED), ("Cemetery Lane", -3697, 9263, RAISED), ("Court Street", -6348, 8054, RAISED),
    ("Lab Street", -3574, 7801, RAISED), ("Main Street East", -3210, 7950, ZEBRA), ("Mall Drive", -6348, 8250, LIGHTS),
    ("Mallow Street", -5023, 7821, RAISED), ("Maple Street", -6348, 8450, RAISED), ("Mercer Street", -5750, 8061, RAISED),
    ("Pond Lane", -4289, 7838, RAISED), ("Pond Lane", -3868, 7852, RAISED), ("Post Street", -5750, 7851, RAISED),
    ("Rush Street", -5344, 7819, RAISED), ("Seventeenth Street", -5950, 7844, RAISED), ("Seventeenth Street", -5950, 8044, RAISED),
    ("Sixteenth Street", -6050, 7844, RAISED), ("Tern Street", -5150, 8063, RAISED), ("University Avenue", -6348, 7854, RAISED),
    ("Viaduct Street East", -6309, 8750, RAISED), ("col_-2_2", -3250, 7818, ZEBRA), ("col_-2_2", -3250, 7984, ZEBRA),
    ("col_-3_2", -4850, 7844, LIGHTS), ("col_-3_2", -4850, 8072, LIGHTS), ("col_-3_2", -4850, 9501, LIGHTS),
    ("row_5_1", -6348, 7950, LIGHTS), ("row_6_1", -6140, 9550, LIGHTS), ("row_6_1", -5926, 9550, LIGHTS),
]
def laid(colour):
    """The middles of the triangles of one colour that the built squares have laid on the ground (mods/base/ways/laid_ground.gd): world metres."""
    out = []
    at = {c["block"][5:]: c["at"] for c in json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))["cells"] if str(c.get("block", "")).startswith("base:oxgate_")}
    for name, (i, j) in at.items():
        f = os.path.join(ROOT, "mods", "base", "blocks", name + ".tscn")
        text = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
        for m in re.finditer(r'"color": "%s",\s*"lift": [0-9.]+,\s*"at": PackedVector2Array\(([^)]*)\)' % colour, text):
            v = [float(x) for x in m.group(1).split(",")]
            out += [(i * 100 + sum(v[k:k + 6:2]) / 3, j * 100 + sum(v[k + 1:k + 6:2]) / 3) for k in range(0, len(v) - 5, 6)]
    return out


def built_zebras():
    """[(place, how many triangles of stripes lie there, is the path itself laid there)] for each zebra of the list, off the squares as built."""
    stripes, path = laid("#e7e7e7") if BREAK != "stripes" else [], laid("#2f6f5e")
    near = lambda p, all_, r: sum(math.dist(p[1:3], q) < r for q in all_)
    return [("%s at (%d, %d)" % p[:3], near(p, stripes, 12), near(p, path, 14) > 0) for p in PROTECTED if p[3] == ZEBRA]


if BREAK == "zebra":                        # the college's zebra over Main Street East left out: the built main_street_east must come up bare
    PROTECTED = [p for p in PROTECTED if p[0] != "Main Street East"]
if BREAK == "unguarded":                    # Codex's: the crossing of Main by Gully's left out
    PROTECTED = [p for p in PROTECTED if p[0] != "row_5_1"]
if BREAK == "bell":                         # Codex's: Bell Street run on to the path
    D.ROADS = [(d, n, k, q[:-1] + [(-5650, 7850)] if n == "Bell Street" else q) for d, n, k, q in D.ROADS]


# The signed car parks along the path keep their edges, but no car stands on this much of them: (label, side, metres).
CLEAR = 6.75                                # from the path's middle: half of it, and 5 m
KEPT = [("visitors", "s", 2.5), ("staff", "s", 2.5), ("dragpark", "s", 2.5)]
if BREAK == "lots":                         # Codex's: cars up to the signed edge
    KEPT = []


def signed_parking():
    """Every signed car park at the crossroads: (label, its edges, the ground cars may use)."""
    out = []
    for d, b in W.detail_buildings():
        if d == "crossroads" and b["use"] == "parking":
            x0, z0, x1, z1 = min(p[0] for p in b["poly"]), min(p[1] for p in b["poly"]), max(p[0] for p in b["poly"]), max(p[1] for p in b["poly"])
            keep = next((m for n, _, m in KEPT if n == b["label"] and (n != "dragpark" or z1 > 8000)), 0.0)
            out.append((b["label"], (x0, z0, x1, z1), (x0, z0, x1, z1 - keep)))
    return out


def built_parking():
    """What the game has on them today, from its own generator: (the asphalt of each lot, every bay)."""
    import make_oxgate_hospital as H
    asphalt, bays = [], []
    for sb in H.SUPER:
        asphalt += [r for n, r, _ in H.plan(sb)[1] if "Lot" in n]
        for x0, z, segs, _, side, _ in H.rows_of(sb):
            deep = H.STALL / 2 if side else H.STALL
            bays += [(x0 + (i + k) * H.STALL_W, z - deep, x0 + (i + k + 1) * H.STALL_W, z + deep) for i, c in segs for k in range(c)]
    if BREAK == "stall":                    # one bay put on the strip kept clear by the hospital
        bays.append((-6120.0, 7833.4, -6117.3, 7838.8))
    return asphalt, bays


def meetings():
    """Where the path meets a road, from the lines themselves."""
    out = []
    for n, q, _ in roads():
        for _, p in O.PATHS:
            for c in O.cuts(p, q):
                if not any(m[0] == n and math.dist(m[1:], c) < 8 for m in out):
                    out.append((n, round(c[0]), round(c[1])))
    return sorted(out)


def room():
    """The least room from the path's edge to any road's, drive's, car park's or home's cars, away from its crossings."""
    C, grid = 40, {}
    for _, q in O.PATHS:
        for a, b in zip(q, q[1:]):
            for i in range(int(min(a[0], b[0]) // C) - 1, int(max(a[0], b[0]) // C) + 2):
                for j in range(int(min(a[1], b[1]) // C) - 1, int(max(a[1], b[1]) // C) + 2):
                    grid.setdefault((i, j), []).append((a, b))
    homes, _, _, drives, _, _ = D.layout()
    things = roads() + [("a drive, " + n, q, w) for n, w, q in drives]
    ring = lambda q: q + q[:1]
    things += [("parking, " + s[1], ring(D.rect(*p)), 0.0) for s in D.SITES for p in s[5]] + [("cars at a home on " + h["street"], ring(h["cars"]), 0.0) for h in homes]
    asphalt, bays = built_parking()
    things += [("the signed car park, " + n, ring(D.rect(*q)), 0.0) for n, _, q in signed_parking()]
    things += [("asphalt in the game today", ring(D.rect(*q)), 0.0) for q in asphalt] + [("a bay in the game today", ring(D.rect(*q)), 0.0) for q in bays]
    least = (99.0, "nothing", 0, 0)
    for n, q, h in things:
        for a, b in zip(q, q[1:]):
            L = math.dist(a, b)
            if not L:
                continue
            ox, oz = -(b[1] - a[1]) / L * h, (b[0] - a[0]) / L * h
            for k in range(int(L / 2) + 2):
                t = min(1.0, k * 2 / L)
                for sgn in (1, -1) if h else (0,):
                    p = (a[0] + (b[0] - a[0]) * t + ox * sgn, a[1] + (b[1] - a[1]) * t + oz * sgn)
                    near = grid.get((int(p[0] // C), int(p[1] // C)))
                    if near:
                        r = min(W.D.seg_dist(p, p, *s) for s in near) - 1.75
                        if r < least[0] and not (h and any(math.dist(p, m[1:3]) < 20 for m in PROTECTED)):      # (a parked car has no business at a crossing)
                            least = (r, n, round(p[0]), round(p[1]))
    return least


def study():
    bad = []

    def ok(name, good, why):
        print("  %-50s %s  %s" % (name, "pass" if good else "FAIL", why))
        if not good:
            bad.append(name)
    g = O.Ground(1.0)
    all_plots, lines = plots(g)
    north, river = [p for p in all_plots if p["zone"] != "River homes"], [p for p in all_plots if p["zone"] == "River homes"]
    least = min((p["area"], p["lane"]) for p in north)
    ok("every home plot is more than half an acre", least[0] > HALF_ACRE, "%d plots on %d lanes; the smallest %.0f m2 (%s), the usual %.0f" % (len(north), len(LANES), *least, sum(p["area"] for p in north) / len(north)))
    hid = sum(p["seen"] < .25 for p in north) / len(north)
    ok("many cannot be seen from the road, some can", .4 < hid < .95, "%.0f%% are hidden from three quarters of their lane or more" % (100 * hid))
    full = [p for p in north if p["lane"] == "Sawmill Lane"]
    ok("Sawmill Lane has its six homes", len(full) == 6, "%d, drawn in full" % len(full))
    faults = rooms_ok()
    ok("you can walk to every room, and every room has a window", not faults, "%d rooms in six houses" % sum(len(r) for h in HOUSES for r, _ in h[6]) if not faults else "; ".join(faults[:4]))
    floors = min((min(g.at(*c) for c in p["house"]), p["lane"]) for p in river)
    ok("river homes stand clear of the water", floors[0] >= 2.0, "%d homes on %d lanes; the lowest floor is %.1f m over the river, %s" % (len(river), len(RIVER_LANES), *floors))
    docks = []
    for p in river:                         # a plot that comes down to the river has a jetty of its own
        edge = min(p["lot"], key=lambda c: c[0])
        z = round(sum(c[1] for c in p["lot"]) / 4)
        x = next((x for x in range(int(edge[0]) + 40, int(edge[0]) - 130, -2) if g.at(x, z) < .4), None)
        if x and not any(q is not p and q["lot"][0][1] and abs(sum(c[1] for c in q["lot"]) / 4 - z) < 25 and min(c[0] for c in q["lot"]) < edge[0] - 20 for q in river):
            docks.append((x, z, round(edge[0] - x)))
    ok("the river homes are on the river", len(docks) >= 12 and max(d[2] for d in docks) <= 130 and g.wet(*LANDING["slip"][-1]), "%d have a jetty of their own; the landing's slip is for the rest" % len(docks))
    joined = [q for _, q in [(w["name"], [p[:2] for p in w["run"]]) for w in G.MAP["ways"]]]
    left = [(n, q) for n, _, q, _, _ in lines]
    for _ in range(4):
        for n, q in list(left):
            if any(O.to_line(q[0], r) < 9 for r in joined):
                joined.append(q)
                left.remove((n, q))
    ok("every lane can be driven to", not left, "%.1f km of lanes" % (sum(math.dist(a, b) for _, _, q, _, _ in lines for a, b in zip(q, q[1:])) / 1000) if not left else ", ".join(n for n, _ in left))
    foot = [next(x for x in r if deck(x, g) <= g.at(x, 4750) + .05) for r in (range(CREST[0], -1700, -5), range(CREST[1], -300, 5))]
    low = min(deck(x, g) - W.DEPTH for x in range(-1200, -990, 5))
    ok("a towboat goes under the newer bridge", low >= W.CLEAR_WEND, "%.1f m clear, where it needs %.0f; today's road is 4.8 m over the water" % (low, W.CLEAR_WEND))
    ok("it is no steeper than 1 in 20", BRIDGE_GRADE <= .05, "1 in %.0f; %d m long, from x %d to %d, clear of the junctions at -1650 and 87" % (1 / BRIDGE_GRADE, foot[1] - foot[0], foot[0], foot[1]))
    e, key = ways_net()
    cut, _ = ways_net(-1100)
    walaby = next(w for w in G.MAP["ways"] if w["name"] == "walabys_entry")["run"][-1]
    a = G.reach(e, walaby)
    b = G.reach(cut, walaby)
    away = [(n, a.get(key(p)), b.get(key(p))) for n, p in (("Main and the highway", (-6450, 7950)), ("the flats", (-8050, 9550)), ("the second college", (-3250, 7950)))]
    print("    to Walaby's, with the bridge and without: " + "; ".join("%s %s and %s km" % (n, *["%.1f" % (v / 1000) if v else "no way" for v in (x, y)]) for n, x, y in away))
    tilt = lambda k: [(k[2] + u * math.cos(math.radians(k[4])) - v * math.sin(math.radians(k[4])), k[3] + u * math.sin(math.radians(k[4])) + v * math.cos(math.radians(k[4]))) for u, v in ((-k[5] / 2, -k[6] / 2), (k[5] / 2, -k[6] / 2), (k[5] / 2, k[6] / 2), (-k[5] / 2, k[6] / 2))]
    things = [(k[0], tilt(k)) for k in PILES] + [("the hut", D.rect(*PARK_HUT)), ("the slab", D.rect(*PARK_SLAB))] + [("a container", D.rect(*b)) for b in PARK_BOX]
    fence = O.PLACES[-1][2]
    clash = [(n, m) for i, (n, q) in enumerate(things) for m, r in things[i + 1:] if D.meet(q, r)] + [(n, "the fence") for n, q in things if not all(O.inside(c, fence) for c in q)] + [(n, "the track") for n, q in things if min(O.to_line(c, PARK_ROAD) for c in q) < 4]
    loose = sum(k[1] for k in PILES)
    ok("the theme park's piles lie apart, inside the fence", not clash and loose <= 180, "%d piles, %d loose pieces, two containers, a hut and one slab" % (len(PILES), loose) if not clash else str(clash[:3]))
    wide = {n: sum(w for _, w in b) for n, b in BANDS.items()}
    tight = [n for n, w in wide.items() if n != "Everywhere else" and abs(w - 22) > .01]
    kept = min(w for b in BANDS.values() for (a, _), (n, w), (c, _) in zip(b, b[1:], b[2:]) if n == "grass and trees" and {a, c} & {"path"} and {a, c} & {"street", "access lane"})
    ok("the path fits between the signed lots, off the road", not tight and kept >= 4.5, "22 m between them; %.0f m of grass and trees between it and any car" % kept if not tight else "%s wants %.1f m" % (tight[0], wide[tight[0]]))
    length = sum(math.dist(a, b) for _, q in O.PATHS for a, b in zip(q, q[1:]))
    met = meetings()
    name = lambda n: n.lower().removeprefix("oxgate_lane_").replace("_", " ")
    same = lambda a, b: name(a) == name(b)      # a built way's name is the drawing's: main_street_east is Main Street East, oxgate_lane_tern_street Tern Street
    bare = ["%s at (%d, %d)" % m for m in met if not any(same(p[0], m[0]) and math.dist(p[1:3], m[1:]) < 12 and p[3] for p in PROTECTED)]
    idle = ["%s at (%d, %d)" % p[:3] for p in PROTECTED if not any(same(p[0], m[0]) and math.dist(p[1:3], m[1:]) < 12 for m in met)]
    near = room()
    cross = {p[:3]: p[3] for p in PROTECTED}
    ok("it is lit all the way", LAMP <= 30, "%.1f km, %d lamps, one every %.0f m" % (length / 1000, length / LAMP, LAMP))
    lots, (_, bays) = signed_parking(), built_parking()
    out = [b for b in bays for n, e, q in lots if e[0] < (b[0] + b[2]) / 2 < e[2] and e[1] < (b[1] + b[3]) / 2 < e[3] and not (q[1] - .1 <= b[1] and b[3] <= q[3] + .1)]
    held = [n for n, e, q in lots if e != q]
    ok("the signed car parks keep their edges and their bays", not out and len(lots) == 31, "%d car parks; %d give up a 2.5 m strip to the path, and none of the %d bays in the game today is on it" % (len(lots), len(held), len(bays)) if not out else "%d bays on the strip, the first at (%d, %d)" % (len(out), out[0][0], out[0][1]))
    lights = [k for k, v in cross.items() if "lights" in v]
    ok("every road it meets has a protected crossing", met and not bare and not idle, "it meets a road %d times: %d with their own lights, %d zebras, %d raised" % (len(met), len(lights), sum(v == ZEBRA for v in cross.values()), sum(v == RAISED for v in cross.values())) if not bare and not idle else "; ".join(["bare: " + b for b in bare] + ["no road there: " + b for b in idle])[:300])
    zebras = built_zebras()
    ok("where the path is built, its zebras are striped", not [z for z in zebras if z[2] and not z[1]], "%d striped; drawn, with no path there yet: %s" % (sum(z[1] > 0 for z in zebras), ", ".join(z[0] for z in zebras if not z[2]) or "none")
       if not [z for z in zebras if z[2] and not z[1]] else "no stripes at %s" % ", ".join(z[0] for z in zebras if z[2] and not z[1]))
    ok("5 m between it and any car, but at a crossing", near[0] >= 5, "least %.1f m, by %s (%d, %d)" % near)
    print("    lights at: " + "; ".join("%s (%d, %d)" % k for k in sorted(lights)))
    homes, _, _, _, _, _ = D.layout()
    print("  what each part comes to, in 100 m squares with something on them:")
    size = {}
    for h in homes:
        size.setdefault(h["d"], [set(), 0, 0])
        p = mid(h["lot"])
        size[h["d"]][0].add((int(p[0] // 100), int(p[1] // 100)))
        size[h["d"]][1] += 1
        size[h["d"]][2] += h["n"]
    cells = lambda ps: len({(int((c[0] + 50) // 100), int((c[1] + 50) // 100)) for p in ps for c in p["lot"]})
    for n in dict.fromkeys(p["zone"] for p in all_plots):
        q = [p for p in all_plots if p["zone"] == n]
        print("    %-18s %4d squares, %4d homes" % (n, cells(q), len(q)))
    wet = [(x, z) for x in range(-9900, -900, 100) for z in range(4000, 12000, 100) if any(g.wet(x + a, z + b) for a in (25, 75) for b in (25, 75)) or O.any_bank((x + 50, z + 50)) < 0]
    print("    %-18s %4d squares of ring river and open water, to z 12000" % ("the water", len(wet)))
    for d, (c, n, m) in size.items():
        print("    %-10s %4d squares, %4d lots, %4d homes, %d places, %.1f km of streets" % (d, len(c), n, m, sum(s[0] == d for s in D.SITES), sum(math.dist(a, b) for dd, _, _, q in D.ROADS if dd == d for a, b in zip(q, q[1:])) / 1000))
    return bad, all_plots, lines, g, docks, things, cross, foot


# ---- the pictures -------------------------------------------------------------------------------------------------------------
def draw(all_plots, lines, g, docks, things, cross, foot):
    from PIL import Image, ImageDraw, ImageFont
    S = 2
    INK, SOFT, PAPER, GRASS, WATER, ROAD, TREE = (38, 38, 36), (98, 97, 90), (250, 248, 242), (226, 230, 208), (92, 156, 212), (120, 116, 110), (96, 140, 84)
    font = lambda n, b=False: ImageFont.truetype("segoeuib.ttf" if b else "segoeui.ttf", int(n * S))

    def sheet(w, h, title, sub, ground=PAPER):
        im = Image.new("RGB", (w * S, h * S), ground)
        d = ImageDraw.Draw(im)
        return im, d, (title, sub)

    def done(im, d, head, name):
        w, h = im.size[0] // S, im.size[1] // S
        d.rectangle([0, 0, w * S, 60 * S], fill=PAPER)
        d.text((16 * S, 4 * S), head[0], INK, font(26, True))
        d.text((16 * S, 37 * S), head[1], SOFT, font(14))
        im.resize((w, h), Image.LANCZOS).save(os.path.join(ROOT, "art", "map", "oxgate_%s.png" % name), optimize=True)
        print("  drawn: art/map/oxgate_%s.png, %d by %d" % (name, w, h))

    def country(name, title, sub, box, K, labels):
        x0, z0, x1, z1 = box
        im, d, head = sheet(int((x1 - x0) * K), int((z1 - z0) * K) + 60, title, sub, GRASS)
        Q = lambda p: ((p[0] - x0) * K * S, (60 + (p[1] - z0) * K) * S)
        for a, b in zip(O.RIVER, O.RIVER[1:]):
            x, y = Q(b)
            k = (a[2] + 80) * K * S / 2
            d.line([Q(a), Q(b)], fill=(176, 158, 116), width=int(2 * k))
            d.ellipse([x - k, y - k, x + k, y + k], fill=(176, 158, 116))
        for a, b in zip(O.RIVER, O.RIVER[1:]):
            x, y = Q(b)
            k = a[2] * K * S / 2
            d.line([Q(a), Q(b)], fill=WATER, width=int(2 * k))
            d.ellipse([x - k, y - k, x + k, y + k], fill=WATER)
        d.polygon([Q(p) for p in O.SEA], fill=WATER)
        for x in range(-1900, -900, 10):
            for z in range(max(z0, 4500) // 10 * 10, min(z1, 10000), 10):
                if x0 - 10 < x < x1 and g.at(x + 5, z + 5) < 0:
                    d.rectangle([*Q((x, z)), *Q((x + 10, z + 10))], fill=WATER)
        for p in all_plots:
            d.polygon([Q(c) for c in p["lot"]], fill=(210, 224, 178), outline=(170, 190, 140))
        for p in all_plots:
            for c in p["trees"]:
                x, y = Q(c)
                k = max(1.6, 2.4 * K) * S
                d.ellipse([x - k, y - k, x + k, y + k], fill=TREE)
        for w in G.MAP["ways"]:
            d.line([Q(c[:2]) for c in w["run"]], fill=ROAD, width=int(max(3, 9 * K) * S))
        for n, _, q, _, _ in lines:
            d.line([Q(c) for c in q], fill=(150, 142, 128), width=int(max(2, 6 * K) * S), joint="curve")
        d.line([Q(c) for c in O.railway()[0]], fill=(48, 42, 40), width=3 * S)
        for p in all_plots:
            d.line([Q(c) for c in p["drive"]], fill=(178, 168, 148), width=max(2, int(3 * K * S)))
            d.polygon([Q(c) for c in p["house"]], fill=(176, 92, 58))
        for x, z, _ in docks:
            if x and x0 < x < x1:
                d.line([Q((x + 6, z)), Q((x - 16, z - 3))], fill=(110, 78, 48), width=max(3, int(3 * K * S)))
        if name == "river_homes":
            for k, c in (("lot", (160, 158, 154)), ("bar", (192, 112, 58)), ("store", (176, 85, 58))):
                d.rectangle([*Q(LANDING[k][:2]), *Q(LANDING[k][2:])], fill=c)
            d.line([Q(c) for c in LANDING["slip"]], fill=(150, 142, 128), width=int(6 * K * S))
        def say(p, w, n, b=True):
            d.text(Q(p), w, INK, font(n, b), anchor="mm", stroke_width=2 * S, stroke_fill=(255, 255, 255))
        for n, _, q, _, _ in lines:
            if x0 < q[len(q) // 2][0] < x1 and z0 < q[len(q) // 2][1] < z1:
                say(q[len(q) // 2], n, 12)
        for p, w in labels:
            say(p, w, 15)
        d.line([Q((x1 - 560, z1 - 40)), Q((x1 - 60, z1 - 40))], fill=INK, width=3 * S)
        say((x1 - 310, z1 - 80), "500 m", 12, False)
        done(im, d, head, name)
    country("plots", "The home plots", "Half an acre and more each, with trees between them. Red is a house. A drawing: nothing here is built.", (-9720, 3080, -1900, 6420), .2, [((-6200, 4120), "The ring river"), ((-6230, 5280), "Truck stop")])
    country("river_homes", "The river homes", "Over the river, and still Oxgate. Brown lines at the water are jetties. A drawing: nothing here is built.", (-1750, 6300, 520, 9700), .42, [((-1500, 8900), "The river"), ((-1290, 7895), "The landing: a bar, a store, a slip"), ((250, 8700), "Motorway")])

    # Sawmill Lane, then its six floor plans
    full = sorted((p for p in all_plots if p["lane"] == "Sawmill Lane"), key=lambda p: p["i"])
    lane = next(q for n, _, q, _, _ in lines if n == "Sawmill Lane")
    x0, z0, x1, z1, K = -7350, 3140, -6990, 3870, 1.5
    im, d, head = sheet(1560, int((z1 - z0) * K) + 60, "Sawmill Lane, drawn in full: six homes", "On the left the lane, north up. On the right each house's rooms, the road at the bottom. White gaps are doors, blue is a window. A drawing.")
    Q = lambda p: ((p[0] - x0) * K * S, (60 + (p[1] - z0) * K) * S)
    d.rectangle([0, 60 * S, (x1 - x0) * K * S, im.size[1]], fill=(196, 212, 164))
    rnd = random.Random(4)
    for p in full:
        d.polygon([Q(c) for c in p["lot"]], fill=(216, 228, 186), outline=(150, 170, 120))
    for _ in range(420):
        c = (rnd.uniform(x0, x1), rnd.uniform(z0, z1))
        if O.to_line(c, lane) > 9 and not any(O.inside(c, p["lot"]) for p in full):
            x, y = Q(c)
            d.ellipse([x - 5 * S, y - 5 * S, x + 5 * S, y + 5 * S], fill=(120, 158, 104))
    d.line([Q((x0, 3150)), Q((x1, 3150))], fill=ROAD, width=int(9 * K * S))
    d.line([Q(c) for c in lane], fill=(150, 142, 128), width=int(6 * K * S), joint="curve")
    x, y = Q(lane[-1])
    d.ellipse([x - 10 * K * S, y - 10 * K * S, x + 10 * K * S, y + 10 * K * S], fill=(150, 142, 128))
    for k, p in enumerate(full):
        d.line([Q(c) for c in p["drive"]], fill=(178, 168, 148), width=int(3.4 * K * S), joint="curve")
        for r in HOUSES[k][6][0][0]:
            o = p["at"] - p["bw"] / 2 - p["x0"]
            d.polygon([Q(p["P"](o + a, p["back"] + b)) for a, b in ((r[1], r[2]), (r[3], r[2]), (r[3], r[4]), (r[1], r[4]))], fill=(176, 92, 58))
        for c in p["trees"]:
            x, y = Q(c)
            d.ellipse([x - 3.6 * S, y - 3.6 * S, x + 3.6 * S, y + 3.6 * S], fill=TREE)
        for n, u, v, w, b, c in EXTRAS[k]:
            d.polygon([Q(p["P"](p["at"] + u + e, p["back"] + v + f)) for e, f in ((0, 0), (w, 0), (w, b), (0, b))], fill=c, outline=INK)
        x, y = Q(p["P"](8, p["area"] / math.dist(p["lot"][0], p["lot"][1]) - 14))
        d.ellipse([x - 13 * S, y - 13 * S, x + 13 * S, y + 13 * S], fill=INK)
        d.text((x, y), str(k + 1), (255, 255, 255), font(15, True), anchor="mm")
    X, Y, F = 570, 72, 15.5
    for k, (name, who, model, _, yard, cars, floors) in enumerate(HOUSES):
        px, py = X + (k % 2) * 500, Y + (k // 2) * 355
        d.text((px * S, py * S), "%d. %s" % (k + 1, name), INK, font(17, True))
        d.text((px * S, (py + 23) * S), who, SOFT, font(12))
        d.text((px * S, (py + 39) * S), "Outside: " + yard, SOFT, font(12))
        fx = px
        deep = max(r[4] for r, in ((q,) for q in floors[0][0]))
        for m, (rooms, doors) in enumerate(floors):
            lo = min(r[1] for r in rooms)
            R = lambda a, b: ((fx + (a - lo) * F) * S, (py + 66 + (deep - b) * F) * S)
            for r in rooms:
                xa, ya = R(r[1], r[4])
                xb, yb = R(r[3], r[2])
                d.rectangle([xa, ya, xb, yb], fill=(244, 236, 220), outline=INK, width=2 * S)
                w = r[0].replace(" room", "\nroom") if r[3] - r[1] < 6 else r[0]
                d.multiline_text(((xa + xb) / 2, (ya + yb) / 2), w, INK, font(9 if min(r[3] - r[1], 9) > 2.6 else 7), anchor="mm", align="center", spacing=0)
            for r in rooms:                 # a window on each outside wall of a room people use
                if "hall" in r[0] or "corridor" in r[0] or "passage" in r[0] or "landing" in r[0] or "stairs" in r[0] or r[0] == "garage":
                    continue
                for (a, b), (c, e) in (((r[1], r[2]), (r[3], r[2])), ((r[1], r[4]), (r[3], r[4])), ((r[1], r[2]), (r[1], r[4])), ((r[3], r[2]), (r[3], r[4]))):
                    for t in (.5, .25, .75):
                        m0 = (a + (c - a) * t, b + (e - b) * t)
                        if not any(q is not r and q[1] - 1e-6 <= m0[0] <= q[3] + 1e-6 and q[2] - 1e-6 <= m0[1] <= q[4] + 1e-6 for q in rooms) and not any(math.dist(m0, p) < 1.3 for p in doors):
                            L = math.dist((a, b), (c, e))
                            ux, uz = (c - a) / L * .6, (e - b) / L * .6
                            d.line([R(m0[0] - ux, m0[1] - uz), R(m0[0] + ux, m0[1] + uz)], fill=(70, 150, 220), width=4 * S)
                            break
            for p in doors:
                flat = any(abs(p[1] - v) < 1e-6 and r[1] < p[0] < r[3] for r in rooms for v in (r[2], r[4]))
                a, b = (.45, 0) if flat else (0, .45)
                d.line([R(p[0] - a, p[1] - b), R(p[0] + a, p[1] + b)], fill=(255, 255, 255), width=4 * S)
            d.text((fx * S, (py + 69 + deep * F) * S), "Ground floor" if m == 0 else "Upstairs", SOFT, font(11))
            fx += (max(r[3] for r in rooms) - lo) * F + 26
    done(im, d, head, "lane")

    # the newer bridge: from the side (heights five times over), and across
    im, d, head = sheet(1500, 760, "The newer bridge, on the road to Walaby's", "From the south, heights drawn five times over. West is on the left. A drawing: nothing here is built.")
    A = lambda x, h: ((40 + (x + 1700) * 1.12) * S, (400 - h * 5 * 3.4) * S)
    xs = list(range(-1700, -440, 10))
    d.polygon([A(-1700, -6)] + [A(x, g.at(x, 4750)) for x in xs] + [A(-450, -6)], fill=(176, 158, 116))
    wet = [x for x in xs if g.at(x, 4750) < 0]
    d.polygon([A(wet[0] - 10, 0), A(wet[-1] + 10, 0)] + [A(x, min(0, g.at(x, 4750))) for x in reversed(wet)], fill=WATER)
    for x in range(foot[0] + 40, foot[1] - 20, 60):
        if not -1190 < x < -1010:
            d.line([A(x, g.at(x, 4750)), A(x, deck(x, g) - 2)], fill=(140, 134, 126), width=7 * S)
    for x in (-1200, -1000):
        d.line([A(x, g.at(x, 4750)), A(x, deck(x, g) - 2)], fill=(120, 114, 106), width=14 * S)
    d.polygon([A(x, deck(x, g)) for x in range(foot[0], foot[1] + 5, 5)] + [A(x, max(g.at(x, 4750), deck(x, g) - 2)) for x in range(foot[1], foot[0] - 5, -5)], fill=(74, 92, 104))
    d.line([A(-1265, 3.2), A(-1215, 4.8), A(-980, 4.8), A(-925, 3.2)], fill=(200, 60, 60), width=2 * S)
    T2 = lambda p, w, n=14, b=False, c=INK, a="mm": d.text(p, w, c, font(n, b), anchor=a)
    T2(A(-1100, 13.4), "The new road, %.0f m over the water" % DECK_TOP, 16, True)
    T2(A(-1100, 6.6), "9 m for a towboat", 14, True, (18, 74, 128))
    T2(A(-900, 1.0), "today's road, in red", 13, False, (170, 40, 40), "lm")
    T2(A(-1560, 13), "to Oxgate", 14)
    T2(A(-600, 13), "to Walaby's and the motorway", 14)
    x = 200.0
    T2((200 * S, 520 * S), "Across it, looking east: %.1f m" % sum(w for _, w in SECTION), 16, True, a="lm")
    for n, w in SECTION:
        c = {"lane": ROAD, "shoulder": (150, 146, 138), "rail": INK, "barrier": INK}.get(n, (20, 110, 90))
        top = 590 if n in ("rail", "barrier") else 620
        d.rectangle([x * S, top * S, (x + w * 60) * S, 640 * S], fill=c)
        if w > 1:
            T2(((x + w * 30) * S, 606 * S), "%.1f m" % w, 12)
            T2(((x + w * 30) * S, 655 * S), "walk and cycle" if "path" in n else n, 12)
        x += w * 60
    d.rectangle([200 * S, 672 * S, x * S, 700 * S], fill=(74, 92, 104))
    done(im, d, head, "newer_bridge")

    # the theme park
    x0, z0, x1, z1, K = -4000, 2060, -2950, 3190, 1.15
    im, d, head = sheet(int((x1 - x0) * K), int((z1 - z0) * K) + 60, "The theme park nobody built", "What the lorries left, for players to throw about. Its place is walaby's to say. A drawing: nothing here is built.", GRASS)
    Q = lambda p: ((p[0] - x0) * K * S, (60 + (p[1] - z0) * K) * S)
    fence = O.PLACES[-1][2]
    d.polygon([Q(p) for p in fence], fill=(214, 206, 172))
    for a, b in zip(fence, fence[1:] + fence[:1]):
        n = int(math.dist(a, b) // 24)
        for k in range(n):
            p = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (k / n, (k + .8) / n)]
            if O.to_line(p[0], PARK_ROAD) > 16 and (k * 7 + n) % 11:
                d.line([Q(c) for c in p], fill=(120, 100, 80), width=3 * S)
    d.line([Q(p) for p in O.smooth(PARK_ROAD)], fill=(176, 156, 120), width=int(7 * K * S), joint="curve")
    d.line([Q((-3250, 3190)), Q((-3250, 3150))], fill=ROAD, width=int(9 * K * S))
    for k, (n, q) in enumerate(things):
        big = [(mid(q)[0] + (p[0] - mid(q)[0]) * 1.6, mid(q)[1] + (p[1] - mid(q)[1]) * 1.6) for p in q] if k < len(PILES) else q
        d.polygon([Q(p) for p in big], fill=(176, 92, 58) if k < len(PILES) else (150, 146, 140), outline=INK)
        x, y = Q(mid(q))
        if n != "a container" or k == len(things) - 1:
            d.text((x, y - 12 * S), "%s, %d" % (n, PILES[k][1]) if k < len(PILES) else n.replace("a container", "two containers"), INK, font(13, True), anchor="mb", stroke_width=2 * S, stroke_fill=(255, 255, 255))
    x, y = Q((-3250, 3110))
    d.text((x + 12 * S, y), "a track in from the end of the road", INK, font(13), anchor="lm", stroke_width=2 * S, stroke_fill=(255, 255, 255))
    d.line([Q((-3970, 3150)), Q((-3770, 3150))], fill=INK, width=3 * S)
    d.text(Q((-3870, 3135)), "200 m", INK, font(12), anchor="mb")
    done(im, d, head, "theme_park")

    # the path: across, in four places, and the strip redrawn round it
    im, d, head = sheet(1560, 1240, "The students' path, and the strip redrawn round it", "Left, the ground from above: the path in green, its crossings white. Right, what lies between the lots, side to side. A drawing.")
    x0, z0, x1, z1, K = -6560, 7540, -5930, 8480, 1.25
    Q = lambda p: ((p[0] - x0) * K * S, (62 + (p[1] - z0) * K) * S)
    d.rectangle([0, 60 * S, (x1 - x0) * K * S, 1240 * S], fill=GRASS)
    use = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in O.T.USE_COLOUR.items()}
    COL = {"path": (20, 130, 100), "street": ROAD, "access lane": (140, 136, 128), "pavement": (214, 210, 200), "grass and trees": (150, 190, 124), "grass": (176, 208, 150), "hedge": (84, 124, 70), "verge": (176, 208, 150)}
    d.rectangle([*Q((-6464, z0)), *Q((-6436, z1))], fill=ROAD)
    d.rectangle([*Q((x0, 7941)), *Q((x1, 7959))], fill=ROAD)
    d.rectangle([*Q((-6436, 7644)), *Q((x1, 7656))], fill=ROAD)
    for n, a, b, tall in (("Thirteenth Street, behind Gully's and by the mall", (-6361, 7739), (0, z1), True), ("University Avenue, by the hospital", (-6339, 7839), (-5950, 0), False), ("Court Street, by the mall", (-6339, 8039), (-5950, 0), False)):
        v = a[0] if tall else a[1]
        for k, w in BANDS[n]:
            d.rectangle([*Q((v, a[1]) if tall else (a[0], v)), *Q((v + w, b[1]) if tall else (b[0], v + w))], fill=COL[k])
            if "trees" in k:
                for m in range(int((b[1] - a[1] if tall else b[0] - a[0]) // 11)):
                    c = (v + w / 2, a[1] + 5 + 11 * m) if tall else (a[0] + 5 + 11 * m, v + w / 2)
                    x, y = Q(c)
                    d.ellipse([x - 3.4 * S, y - 3.4 * S, x + 3.4 * S, y + 3.4 * S], fill=TREE)
            v += w
    for dd, b in W.detail_buildings():
        if dd == "crossroads" and b["use"] == "parking":
            d.polygon([Q(p) for p in b["poly"]], fill=(196, 192, 186))
    for _, e, q in signed_parking():
        if e != q:
            d.rectangle([*Q((e[0], q[3])), *Q((e[2], e[3]))], fill=COL["grass"])
    for dd, b in W.detail_buildings():
        if dd == "crossroads" and b["use"] != "parking":
            d.polygon([Q(p) for p in b["poly"]], fill=use.get(b["use"], (196, 192, 186)))
    d.rectangle([*Q((-6361, 7941)), *Q((-6339, 7959))], fill=ROAD)
    d.rectangle([(x1 - x0) * K * S, 60 * S, 1560 * S, 1240 * S], fill=PAPER)
    signed = [r for r in roads() if r[0] in ("Mall Drive", "Maple Street", "Sixteenth Street", "Seventeenth Street", "University Avenue", "Court Street")]
    for n, q, h in signed:
        if n in ("University Avenue", "Court Street"):
            q = [q[0], (-6339, q[0][1])]
        d.line([Q(p) for p in q], fill=ROAD, width=int(2 * h * K * S))
    for n, q in O.PATHS:
        d.line([Q(p) for p in q if x0 < p[0] < x1 and z0 < p[1] < z1] or [(0, 0), (0, 0)], fill=COL["path"], width=int(3.5 * K * S))
    d.rectangle([(x1 - x0) * K * S, 60 * S, 1560 * S, 1240 * S], fill=PAPER)
    for n, x, z, _ in PROTECTED:
        if x0 < x < x1 - 8 and z0 < z < z1 - 8:
            wide = next(h for m, _, h in roads() if m == n)
            up = abs(x + 6348) < 3
            for k in range(-int(wide), int(wide), 3):
                a, b = ((x - 3, z + k), (x + 3, z + k + 1.6)) if up else ((x + k, z - 3), (x + k + 1.6, z + 3))
                d.rectangle([*Q(a), *Q(b)], fill=(255, 255, 255))
    for p, w in (((-6395, 7800), "Gully's"), ((-6240, 7730), "Hospital"), ((-6160, 8245), "Mall"), ((-6250, 7950), "Main Street"), ((-6450, 7560), "The highway"), ((-6100, 7650), "Station Street")):
        d.text(Q(p), w, INK, font(14, True), anchor="mm", stroke_width=2 * S, stroke_fill=(255, 255, 255))
    y = 90
    for n, band in BANDS.items():
        d.text((820 * S, y * S), n, INK, font(17, True))
        d.text((820 * S, (y + 23) * S), "%.1f m side to side" % sum(w for _, w in band), SOFT, font(12))
        x = 820.0
        for k, w in band:
            d.rectangle([x * S, (y + 150) * S, (x + w * 31) * S, (y + 166) * S], fill=COL[k])
            m = (x + w * 15.5) * S
            if "trees" in k:
                d.rectangle([m - 2 * S, (y + 108) * S, m + 2 * S, (y + 150) * S], fill=(110, 84, 60))
                d.ellipse([m - 32 * S, (y + 52) * S, m + 32 * S, (y + 116) * S], fill=TREE)
            elif k == "path":
                d.line([(m + 40 * S, (y + 150) * S), (m + 40 * S, (y + 84) * S), (m + 20 * S, (y + 84) * S)], fill=INK, width=3 * S)
                d.ellipse([m + 14 * S, (y + 81) * S, m + 24 * S, (y + 89) * S], fill=(250, 200, 80))
                d.ellipse([m - 5 * S, (y + 108) * S, m + 3 * S, (y + 116) * S], fill=INK)
                d.line([(m - S, (y + 116) * S), (m - S, (y + 150) * S)], fill=INK, width=6 * S)
            elif k in ("street", "access lane"):
                d.rounded_rectangle([m - 27 * S, (y + 112) * S, m + 27 * S, (y + 148) * S], 8 * S, fill=(176, 92, 58))
            elif k == "hedge":
                d.rectangle([x * S, (y + 122) * S, (x + w * 31) * S, (y + 150) * S], fill=COL[k])
            d.multiline_text((m, (y + 170) * S), "%s\n%.1f m" % (k.replace("grass and trees", "grass,\ntrees").replace("access ", "access\n"), w), INK, font(10), anchor="ma", align="center", spacing=0)
            x += w * 31
        y += 285
    done(im, d, head, "path")


if __name__ == "__main__":
    wrong, *rest = study()
    if "--draw" in sys.argv:
        draw(*rest)
    print("PLAN_EDGES: PASS" if not wrong else "PLAN_EDGES: FAIL (%s)" % "; ".join(wrong))
    sys.exit(1 if wrong else 0)
