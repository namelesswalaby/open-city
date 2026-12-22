#!/usr/bin/env python3
"""Oxgate's river at Main: the gorge, cut into the land, and Main Street's bridge over it
(docs/towns/oxgate_slice.md, section 3; docs/towns/oxgate_brief.md, "The water, first").

    python tools/make_oxgate_river.py                 checks what it would write (OXGATE_RIVER: PASS / FAIL)
    python tools/make_oxgate_river.py --break=NAME    a made fault, which must FAIL:
        park (the park's ground left a metre high), wet (the west bank's top moved under the bridge's west end),
        steep (the east bank squeezed into 20 m, steeper than a person climbs), mirror (the west bank made the east bank's twin),
        deck (a place of the bridge put on a corner of the squares), dry (the river's bed raised over the water)

tools/make_region.py reads it: earthworks() goes into the map's "earthworks" and bridge() turns the places of
`row_5_1` over the gorge into a deck. Nothing here touches the map's 100 m corner heights: the town stays up at
29 m and the gorge is cut out of it by core/earthworks.gd, which works to 2 m. The sea lies at 0 everywhere
(core/city.gd), so ground cut below 0 is the river.

How it is cut, in the order the game applies it:
  1. oxgate_gorge_west: a cut to the river's bed (BED) with a 62 m face. Its west line is the top of the west
     bank; its east line lies 47 m inland of the shore, so along the park the bed comes up to the shore as a
     stone slope a swimmer wades out on anywhere, not a sheer quay (mods/base/movement/on_foot.json lets a
     swimmer pull out over 1.1 m and no more, and the game has no ladder).
  2. oxgate_gorge_east: a cut to the park's level (PARK) with an 88 m face from Water Street's walk: the bank
     people sit on, then the flat park. Where the first cut is already lower it does nothing.
The two banks are different widths and the west one wanders: nothing is the mirror of anything.

REACH says how far north and south the gorge is cut so far; a piece at a time (the brief: prove one small piece,
then the rest). Its ends close as slopes until the next piece opens them.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""

MAIN = 7950.0                                   # Main Street's middle line (row_5_1)
WAY = "row_5_1"
STREET = -8050.0                                # Water Street's middle line (col_-5_1): the bridge's east end
TOP = -8063.0                                   # the top of the east bank: Water Street's walk and its rail stand east of this
FOOT = -8150.0                                  # the foot of the east bank, where the park's flat ground starts
SHORE = -8230.0                                 # the park's edge on the water
PARK = 2.0 if BREAK == "park" else 1.0          # the park over the water (a swimmer pulls out over 1.1 m at most)
BED = 0.5 if BREAK == "dry" else -4.0           # the river's bed (the map's other rivers: RIVER_BED)
FACE_E = 20.0 if BREAK == "steep" else TOP - FOOT + 1.0     # 88 m: the east bank
FACE_W = FACE_E if BREAK == "mirror" else 62.0  # the west bank, and the stone slope at the shore
SLOPE_IN = 47.0                                 # the west cut's east line lies this far inland of the shore: its face is at PARK there
WEST_END = -8421.0                              # the bridge's west end, on the west bank's top
REACH = (7770.0, 8130.0)                        # z: how far the gorge is cut so far
STEP = 20.0                                     # a line's places are this far apart
DECK = [-8097.0, -8129.0, -8161.0, -8193.0, -8225.0, -8257.0, -8289.0, -8321.0, -8353.0, -8385.0]   # the bridge's places between its ends (the slice's piers)
CELL = 100.0
OWN_WAYS = [WAY, "col_-5_1", "farm_town_link"]  # the roads that meet at the bridge's east end: the cut is built for them


def west_top(z):
    """The top of the west bank at z: it wanders, and by the bridge it stands east of the deck's west end."""
    if BREAK == "wet":
        return WEST_END - 40.0
    if BREAK == "mirror":
        return SHORE - (SHORE - FOOT) - (FOOT - TOP) - 60.0
    x = -8409.0 + 9.0 * math.sin(z / 97.0 + 1.3) + 5.0 * math.sin(z / 41.0 + 0.4)
    near = max(0.0, 1.0 - abs(z - MAIN) / 60.0)                 # by the bridge: held to -8408, so the deck lands on uncut ground
    return x + (-8408.0 - x) * near


def stations():
    n = int(round((REACH[1] - REACH[0]) / STEP))
    return [REACH[0] + k * STEP for k in range(n + 1)]


def earthworks():
    zs = stations()
    east_of_west_cut = SHORE + SLOPE_IN
    west = {"name": "oxgate_gorge_west", "kind": "works", "ways": OWN_WAYS, "face": FACE_W, "bare": True,
            "levels": [{"how": "cut", "y": BED,
                        "line": [[round(west_top(z), 1), z] for z in zs] + [[east_of_west_cut, z] for z in reversed(zs)]}],
            "ramps": []}
    east = {"name": "oxgate_gorge_east", "kind": "works", "ways": OWN_WAYS, "face": FACE_E, "bare": True,
            "levels": [{"how": "cut", "y": PARK,
                        "line": [[SHORE - 90.0, REACH[0]], [TOP, REACH[0]], [TOP, REACH[1]], [SHORE - 90.0, REACH[1]]]}],
            "ramps": []}
    return [west, east]


def bridge(ways, land):
    """Main Street over the gorge: the places of row_5_1 between Water Street and the west bank become a deck.
    `land(p)` is the map's land at p before the cut. Its two ends carry the land's own height (core/ways.gd)."""
    w = next(v for v in ways if v["name"] == WAY)
    run = w["run"]
    y0, y1 = land((STREET, MAIN)), land((WEST_END, MAIN))
    keep_w = [p for p in run if p[0] < WEST_END - 19.9]
    keep_e = [p for p in run if p[0] > STREET + 0.1]
    xs = list(DECK)
    if BREAK == "deck":
        xs[1] = -8150.0
    deck = [[x, MAIN, round(y0 + (y1 - y0) * (x - STREET) / (WEST_END - STREET), 2)] for x in xs]
    w["run"] = keep_w + [[WEST_END, MAIN, round(y1, 2)]] + deck[::-1] + [[STREET, MAIN, round(y0, 2)]] + keep_e
    return w


# ---- the check ----------------------------------------------------------------------------------------------------------
def check():
    sys.path.insert(0, HERE)
    import check_earth as E
    m = json.load(open(MAP, encoding="utf-8"))
    land = E.Land(m)
    works = earthworks()

    def cut(p):
        h = land.at(p)
        for e in works:
            h = E.shaped(type("L", (), {"at": staticmethod(lambda q, h=h: h)}), e, p, len(e["levels"]))
        return h
    bad = []

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    z_mid = [z for z in stations() if REACH[0] + FACE_E + 2 <= z <= REACH[1] - FACE_E - 2]
    # 1. the park is flat, at PARK, from the shore to the bank's foot
    park = [cut((x, z)) for z in z_mid for x in range(int(SHORE) + 2, int(FOOT), 3)]
    ok("the park is flat and a swimmer can reach it", max(park) - min(park) < 0.05 and max(park) <= 1.1, "%.2f to %.2f m over the water, %d places" % (min(park), max(park), len(park)))
    # 2. the river: wet from shore to shore, deep enough for a boat 12 m out, and never dry in the middle
    deep = [cut((SHORE - 12.0, z)) for z in z_mid]
    mid = [cut((x, z)) for z in z_mid for x in range(int(SHORE) - 100, int(SHORE) - 20, 5)]
    width = []
    for z in z_mid:
        x = SHORE - 20.0
        while cut((x, z)) < 0.0:
            x -= 1.0
        width.append(SHORE - x)
    ok("water from the shore to the west bank", max(mid) < -3.9 and max(deep) <= -2.0 and min(width) >= 100, "%.0f to %.0f m wide; %.1f m deep 12 m off the park, %.1f in the middle" % (min(width), max(width), -max(deep), -max(mid)))
    # 3. banks a person can walk (core/player.gd climbs 50 degrees, 1.19 in 1): none steeper than 1 in 1.2, every metre across, each 20 m along
    steep = 0.0
    for z in stations():
        xs = [x * 1.0 for x in range(int(WEST_END) - 30, int(TOP) + 5)]
        hs = [cut((x, z)) for x in xs]
        steep = max(steep, max(abs(a - b) for a, b in zip(hs, hs[1:])))
    ok("no bank steeper than a person climbs", steep <= 1 / 1.2, "the steepest falls %.2f m in a metre" % steep)
    # 4. the bridge's ends are on ground the cut leaves alone, and no place of the deck is on a corner of the squares
    ways = json.loads(json.dumps(m["ways"]))
    w = bridge(ways, land.at)
    deck = [p for p in w["run"] if len(p) == 3]
    ends = [abs(cut((p[0], p[1])) - p[2]) for p in (deck[0], deck[-1])]
    corner = [p for p in deck[1:-1] if math.hypot(p[0] - (round(p[0] / CELL + 0.5) - 0.5) * CELL, p[1] - (round(p[1] / CELL + 0.5) - 0.5) * CELL) <= 2.5]
    gaps = [abs(a[0] - b[0]) for a, b in zip(w["run"], w["run"][1:]) if a[0] <= STREET and b[0] <= STREET and a[0] >= WEST_END - 100]
    over = min(p[2] - cut((p[0], p[1])) for p in deck[1:-1] if SHORE - 100 < p[0] < SHORE)
    ok("the bridge lands on uncut ground", max(ends) <= 0.05 and not corner and min(gaps) >= 20.0 and max(gaps) <= 150.0, "its ends %.2f and %.2f m off the land; %d places, %.0f to %.0f m apart; %.1f m over the river's bed" % (ends[0], ends[1], len(deck), min(gaps), max(gaps), over))
    # 5. nothing built is wet or lowered: every square with a block keeps its ground (walaby: "the town stays up where it is")
    low = []
    for c in m["cells"]:
        i, j = c["at"]
        for dx in (-50, -25, 0, 25, 50):
            for dz in (-50, -25, 0, 25, 50):
                p = (i * CELL + dx, j * CELL + dz)
                if land.at(p) - cut(p) > 0.02:
                    low.append(c["block"])
    ok("no built square is wet or lowered", not low, "%d squares looked at" % len(m["cells"]) if not low else ", ".join(sorted(set(low))[:4]))
    # 6. the two banks are not each other's mirror (walaby: "the more things dont feel symmetrical...")
    tops = [west_top(z) for z in stations()]
    ok("the banks are not a mirror, and the west one wanders", abs(FACE_W - FACE_E) >= 10 and max(tops) - min(tops) >= 8, "faces %.0f and %.0f m; the west top moves %.0f m" % (FACE_W, FACE_E, max(tops) - min(tops)))
    print("OXGATE_RIVER: %s" % ("FAIL (%s)" % ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(check())
