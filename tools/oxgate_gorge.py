"""Oxgate's gorge, its first stretch: where Main crosses the second channel at Water Street (walaby, 2026-12-21: "do the gorge").

    python tools/oxgate_gorge.py      prints the river road's heights and grade

tools/make_region.py puts this in region.json: the cut (the river lies at 0, 29 m below the town), Main's bridge over it, and a
river road from Water Street down to a landing under the bridge and back up. The drawing is tools/plan_oxgate_landing.py.
"""
import math

MAIN = 7950.0                       # Main Street, row_5_1
WATER_ST = -8050.0                  # Water Street, col_-5_1
RIM = (-8398.0, -8058.0, 7560.0, 8320.0)        # the cut's edge: west, east, north, south (the signed drawing's riverside park, north to south)
FACE = 56.0                         # how far the bank takes to come down from the town to the park
PARK = 2.0                          # the riverside park's ground, over the water: the signed drawing's is 81 m wide, along the river
SHORE = -8196.0                     # the park's edge; the river was drawn to x -8140 and lies 60 m further west to leave the park its room
CHANNEL = (-8340.0, SHORE, 7618.0, 8262.0)
CHANNEL_FACE = 14.0                 # a beach: walked out of anywhere
BED = -4.0                          # the same bed as every river on the map
LEVEL = PARK
ROAD_X = -8126.0                    # the river road runs along the back of the park, at the foot of the bank
ALONG = (7898.0, 8010.0)            # ...level between these
ENDS = (7600.0, 8300.0)             # where it leaves Water Street
RAMP_Z = 7990.0                     # the boat ramp, 1 in 8
DECK = [-8080.0, -8120.0, -8160.0, -8200.0, -8240.0, -8280.0, -8320.0, -8362.0]     # Main's bridge: never on a corner of the squares
SHAPED = ["row_5_1", "col_-5_1", "farm_town_link", "oxgate_river_road", "oxgate_boat_ramp"]

STEP = 22.0
MOUTH = 0.4                         # it falls this much over its first STEP, so that the junction is flat
TURN = (45.0, 27.0, 10.0)           # its headings off Water Street's as it leaves: 20 degrees at most at one place (tools/check_ways.py)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def bank(land, x, z):
    """The land at (x, z) with the cut in it, as core/earthworks.gd makes it."""
    h = land((x, z))
    d = min(x - RIM[0], RIM[1] - x, z - RIM[2], RIM[3] - z)
    return h + (min(h, PARK) - h) * smooth(d / FACE)


def leg(land, end):
    """The road from the landing up to Water Street at z `end`: [[x, z, height]], following the bank, so it is cut in about as much
    as it is built out. An even grade, eased at both ends."""
    way = 1 if end > MAIN else -1
    z0 = ALONG[1] if way > 0 else ALONG[0]
    top = land((WATER_ST, end))
    turn = [(WATER_ST, end)]
    for a in TURN:
        x, z = turn[-1]
        turn.append((x - STEP * math.sin(math.radians(a)), z - way * STEP * math.cos(math.radians(a))))
    last = turn[-1][1]
    n = round(abs(last - z0) / STEP)
    whole = abs(last - z0) + STEP * (len(TURN) - 1)
    high = top - MOUTH
    out = []
    for k in range(n):
        z = z0 + (last - z0) * k / n
        h = LEVEL + (high - LEVEL) * abs(z - z0) / whole
        a, b = RIM[1] - FACE, RIM[1]                            # where the bank stands at that height
        for _ in range(40):
            m = (a + b) / 2
            a, b = (m, b) if bank(land, m, MAIN + way * 150) < h else (a, m)
        a += (ROAD_X - a) * smooth(1 - abs(z - z0) / 64.0)      # out from the bank's foot as it nears the landing: the stair comes down behind it
        out.append([round(a, 1), round(z, 1), round(h, 2)])
    for k in range(len(TURN), -1, -1):
        out.append([round(turn[k][0], 1), round(turn[k][1], 1), round(LEVEL + (high - LEVEL) * (whole - STEP * (k - 1)) / whole if k else top, 2)])
    return out


def road(land):
    """Down, along the landing and up again. No place of it lies under one of the bridge's: the game would join the two."""
    north, south = leg(land, ENDS[0]), leg(land, ENDS[1])
    return north[::-1] + [[ROAD_X, 7925.0, LEVEL], [ROAD_X, RAMP_Z, LEVEL]] + south


def box(x0, x1, z0, z1):
    return [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]


def earthworks(land):
    north, south = leg(land, ENDS[0])[:-1], leg(land, ENDS[1])[:-1]
    works = {"kind": "works", "ways": SHAPED}
    return [
        dict(works, name="oxgate_gorge", face=FACE, bare=True, color="#5f6e48", face_color="#6e5f49",
             levels=[{"y": PARK, "how": "cut", "line": box(*RIM)}], ramps=[{"width": 11.0, "run": north}, {"width": 11.0, "run": south}]),
        dict(works, name="oxgate_channel", face=CHANNEL_FACE, bare=False, levels=[{"y": BED, "how": "cut", "line": box(*CHANNEL)}],
             ramps=[{"width": 9.0, "run": [[SHORE + 1.0, RAMP_Z, PARK], [SHORE - 29.0, RAMP_Z, -1.7]]}]),
    ]


def ways(land, out_ways):
    """Main's bridge in row_5_1, two corners on Water Street, and the river road. Changes the list it is given."""
    by = {w["name"]: w for w in out_ways}
    main, street = by["row_5_1"]["run"], by["col_-5_1"]["run"]
    lo, hi = main.index([-8450.0, MAIN]), main.index([WATER_ST, MAIN])
    assert hi - lo == 4, "Main's places by the gorge have changed"
    a, b = land((DECK[-1], MAIN)), land((DECK[0], MAIN))
    main[lo + 1:hi] = [[x, MAIN, round(a + (b - a) * (x - DECK[-1]) / (DECK[0] - DECK[-1]), 1)] for x in reversed(DECK)]
    for z in ENDS:
        at = next(n for n, p in enumerate(street) if p[1] > z)
        assert street[at - 1][0] == street[at][0] == WATER_ST
        street.insert(at, [WATER_ST, z])
    run = [p[:2] for p in road(land)]
    x = ROAD_X
    out_ways.append({"name": "oxgate_river_road", "kind": "country", "run": run, "lanes": 2, "speed": 11, "rank": 1})
    parts = 3
    out_ways.append({"name": "oxgate_boat_ramp", "kind": "country", "run": [[round(x + (SHORE + 4.0 - x) * k / parts, 1), RAMP_Z] for k in range(parts + 1)], "lanes": 2, "speed": 6, "rank": 1})


if __name__ == "__main__":
    import json
    import os
    import check_earth
    m = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    L = check_earth.Land(m)
    R = road(L.at)
    worst = 0.0
    for p, q in zip(R, R[1:]):
        g = abs(q[2] - p[2]) / math.hypot(q[0] - p[0], q[1] - p[1])
        worst = max(worst, g)
        print(p, "bank %.1f" % bank(L.at, p[0], p[1]), "%.1f%%" % (100 * g))
    print("steepest %.1f%%" % (100 * worst))
