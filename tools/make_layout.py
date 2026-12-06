#!/usr/bin/env python3
"""The new map's layout, as walaby agreed it on 2026-12-05: where things are, in metres.

    python tools/make_layout.py          writes art/map/layout.json and art/map/layout.svg
    python tools/make_layout.py --check  only checks it, writes nothing

This is the plan the new map is built from, not a map the game reads yet: the game's
roads still run from junction to junction of 100 m squares (core/city.gd), and a ring
road cannot. When roads can lie anywhere, tools/make_map.py takes its shapes from here.

The shapes are borrowed from two real cities of the American Midwest (a ring motorway,
two motorways crossing by the centre, a circle with diagonal avenues, a race oval; two
rivers meeting beside downtown, a college town to the east), at the game's scale and
with nothing of theirs by name. x is east, z is south, the middle of the ring is 0, 0.

Change a number here and run it; do not edit what it writes. It ends with LAYOUT: PASS
or LAYOUT: FAIL, and the checks are the things walaby asked for (from a plane you cannot
see the other side) and the things a later stage relies on (the rivers meet, each
motorway crosses the ring).
"""
import json
import math
import os
import sys

M = 40.0                 # metres to one unit of the sketch the layout was agreed on
MID = (290.0, 300.0)     # the sketch's unit that is 0, 0 here

SIGHT = 3500.0           # how far a pilot sees before the haze closes (to be judged on the PC)
EDGE = [-10000.0, -10400.0, 10000.0, 10400.0]     # west, north, east, south

RING = {"rx": 3520.0, "rz": 3400.0, "lanes": 6, "speed": 31}
COUNTRY_GRID = 1600.0    # a country road every mile, both ways, outside the ring


def at(px, py):
    return [round((px - MID[0]) * M, 1), round((py - MID[1]) * M, 1)]


def curve(points, steps=24):
    """A cubic curve through sketch units, as a run of places in metres."""
    a, b, c, d = points
    out = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u * u * u * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t * t * t * d[0]
        y = u * u * u * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t * t * t * d[1]
        out.append(at(x, y))
    return out


def joined(*curves):
    out = []
    for run in curves:
        out += run if not out else run[1:]
    return out


def ring_run(steps=72):
    return [[round(RING["rx"] * math.cos(2 * math.pi * i / steps), 1),
             round(RING["rz"] * math.sin(2 * math.pi * i / steps), 1)] for i in range(steps + 1)]


MOTORWAYS = [
    {"name": "north_south", "lanes": 6, "speed": 31,
     "run": curve([(308, 40), (304, 200), (294, 380), (300, 560)])},
    {"name": "east_west", "lanes": 6, "speed": 31, "sunken": [-1200.0, 1600.0],     # between these x it runs in a cutting
     "run": curve([(40, 314), (200, 311), (380, 300), (540, 290)])},
]

RIVERS = [
    {"name": "main", "width": 60.0,
     "run": joined(curve([(40, 70), (150, 140), (240, 220), (265, 294)]),
                   curve([(265, 294), (278, 330), (262, 440), (240, 560)]))},
    {"name": "east", "width": 40.0, "into": "main",
     "run": joined(curve([(540, 215), (460, 225), (380, 260), (328, 328)]),
                   curve([(328, 328), (315, 340), (290, 340), (270, 326)], 8))},
]

LAKES = [{"name": "reservoir", "at": at(450, 150), "rx": 1040.0, "rz": 520.0}]

CIRCLE = {"at": at(284, 288), "radius": 60.0, "avenues": 700.0}     # downtown's circle, and how far its four diagonals run

DISTRICTS = [     # inside the ring; the edges are drawn when the streets are
    {"name": "downtown", "at": at(284, 288)},
    {"name": "capitol", "at": at(274, 292)},
    {"name": "college", "at": at(345, 285)},
    {"name": "industry", "at": at(248, 340)},
    {"name": "race_oval", "at": at(228, 272)},
]

TOWNS = [
    {"name": "mill_town", "kind": "mill", "at": at(132, 135), "across": 600.0},      # on the main river
    {"name": "lake_town", "kind": "lake", "at": at(488, 170), "across": 600.0},      # by the reservoir
    {"name": "quarry_town", "kind": "quarry", "at": at(470, 436), "across": 600.0},  # south-east (walaby's sketch of 2026-12-05, night: these two changed places)
    {"name": "farm_town", "kind": "farm", "at": at(120, 470), "across": 600.0},      # south-west, beyond the airport
]

AIRPORT = {"at": at(186, 368), "runway": 1200.0, "runways": 2}     # outside the ring, to the south-west


def town_at(name):
    return [t for t in TOWNS if t["name"] == name][0]["at"]


# The metro (walaby's sketch): three lines out of downtown's circle, each dead straight
# to a town. The south-west one calls at the airport, which lies on its way. The mill
# town has no line: the old highway is its road.
METRO = [
    {"name": "lake_line", "run": [CIRCLE["at"], town_at("lake_town")], "stops": ["downtown", "lake_town"]},
    {"name": "quarry_line", "run": [CIRCLE["at"], town_at("quarry_town")], "stops": ["downtown", "quarry_town"]},
    {"name": "airport_line", "run": [CIRCLE["at"], AIRPORT["at"], town_at("farm_town")], "stops": ["downtown", "airport", "farm_town"]},
]

# The old highway (walaby's sketch): the road there was before the motorways. Out of
# downtown to the north-west, up the main river's east bank, past the mill town and on
# to the corner of the map. Two lanes, slower than a motorway.
OLD_HIGHWAY = {"name": "old_highway", "lanes": 2, "speed": 22,
               "run": [CIRCLE["at"], [-3300.0, -5140.0], [-6100.0, -7220.0], [-9740.0, -9920.0]]}


def ring_gap(p):
    """How far a place is outside the ring (less than 0: inside)."""
    k = math.hypot(p[0] / RING["rx"], p[1] / RING["rz"])
    return math.hypot(p[0], p[1]) * (1.0 - 1.0 / k) if k > 0 else -min(RING["rx"], RING["rz"])


def to_run(p, run):
    best = 1e12
    for a, b in zip(run, run[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        n = dx * dx + dz * dz
        t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / n))
        best = min(best, math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t))
    return best


def ring_crossings(run):
    sides = [ring_gap(p) > 0 for p in run]
    return sum(1 for a, b in zip(sides, sides[1:]) if a != b)


def checks():
    out = []

    def check(what, ok, got):
        out.append((ok, what, got))

    for town in TOWNS:
        gap = ring_gap(town["at"])
        check("%s is out of a pilot's sight from the ring (more than %d m beyond it)" % (town["name"], SIGHT + 1500),
              gap > SIGHT + 1500, round(gap))
        p = town["at"]
        edge = min(p[0] - EDGE[0], EDGE[2] - p[0], p[1] - EDGE[1], EDGE[3] - p[1])
        check("%s has country behind it (2 km or more to the map's edge)" % town["name"], edge >= 2000, round(edge))
    for i, a in enumerate(TOWNS):
        for b in TOWNS[i + 1:]:
            d = math.hypot(a["at"][0] - b["at"][0], a["at"][1] - b["at"][1])
            check("from over %s you cannot see %s (more than twice a pilot's sight apart)" % (a["name"], b["name"]),
                  d > 2 * SIGHT, round(d))
    check("from over the middle a pilot does not see past the ring's far country (the edge is more than twice the sight away)",
          min(-EDGE[0], EDGE[2], -EDGE[1], EDGE[3]) > 2 * SIGHT, [round(-EDGE[0]), round(-EDGE[1])])
    for road in MOTORWAYS:
        check("the %s motorway crosses the ring twice" % road["name"], ring_crossings(road["run"]) == 2, ring_crossings(road["run"]))
    for river in RIVERS:
        if "into" in river:
            other = [r for r in RIVERS if r["name"] == river["into"]][0]
            d = to_run(river["run"][-1], other["run"])
            check("the %s river ends in the %s river" % (river["name"], river["into"]), d < other["width"], round(d))
            check("and they meet inside the ring, beside downtown", ring_gap(river["run"][-1]) < 0
                  and math.hypot(river["run"][-1][0] - CIRCLE["at"][0], river["run"][-1][1] - CIRCLE["at"][1]) < 2500,
                  round(ring_gap(river["run"][-1])))
    for d in DISTRICTS:
        check("%s is inside the ring" % d["name"], ring_gap(d["at"]) < -200, round(ring_gap(d["at"])))
    check("the airport is outside the ring, and its runway clear of it", ring_gap(AIRPORT["at"]) > AIRPORT["runway"] / 2,
          round(ring_gap(AIRPORT["at"])))
    for line in METRO:
        ends = math.hypot(line["run"][0][0] - CIRCLE["at"][0], line["run"][0][1] - CIRCLE["at"][1])
        far = min(math.hypot(line["run"][-1][0] - t["at"][0], line["run"][-1][1] - t["at"][1]) for t in TOWNS)
        check("the metro's %s runs from downtown's circle to a town, and leaves the ring once" % line["name"],
              ends < 1 and far < 1 and ring_crossings(line["run"]) == 1, [round(ends), round(far), ring_crossings(line["run"])])
    check("the airport is a stop on the metro's airport line", to_run(AIRPORT["at"], METRO[2]["run"]) < 100 and "airport" in METRO[2]["stops"],
          round(to_run(AIRPORT["at"], METRO[2]["run"])))
    served = set(stop for line in METRO for stop in line["stops"])
    check("every town but the mill town is on the metro", sorted(t["name"] for t in TOWNS if t["name"] not in served) == ["mill_town"],
          sorted(t["name"] for t in TOWNS if t["name"] not in served))
    old = OLD_HIGHWAY["run"]
    check("the old highway leaves downtown, leaves the ring once and reaches the map's north-west corner",
          old[0] == CIRCLE["at"] and ring_crossings(old) == 1 and old[-1][0] - EDGE[0] < 500 and old[-1][1] - EDGE[1] < 500,
          [ring_crossings(old), round(old[-1][0] - EDGE[0]), round(old[-1][1] - EDGE[1])])
    check("the old highway passes the mill town (within 1 km of its middle)", to_run(town_at("mill_town"), old) < 1000, round(to_run(town_at("mill_town"), old)))
    near = min(to_run(p, RIVERS[0]["run"]) for a, b in zip(old, old[1:]) for p in [[a[0] + (b[0] - a[0]) * k / 40.0, a[1] + (b[1] - a[1]) * k / 40.0] for k in range(41)])
    check("the old highway keeps to one bank of the main river (never nearer than 100 m)", near > 100, round(near))
    check("the farm town is south-west and the quarry town south-east", town_at("farm_town")[0] < 0 < town_at("farm_town")[1] and town_at("quarry_town")[0] > 0 and town_at("quarry_town")[1] > 0,
          [town_at("farm_town"), town_at("quarry_town")])
    check("the mill town is on the main river", to_run(TOWNS[0]["at"], RIVERS[0]["run"]) < 400, round(to_run(TOWNS[0]["at"], RIVERS[0]["run"])))
    return out


def layout():
    return {
        "about": "The new map's layout in metres (x east, z south). Written by tools/make_layout.py: change that, not this.",
        "edge": EDGE, "sight": SIGHT,
        "ring": dict(RING, run=ring_run()),
        "motorways": MOTORWAYS, "rivers": RIVERS, "lakes": LAKES, "circle": CIRCLE,
        "districts": DISTRICTS, "towns": TOWNS, "airport": AIRPORT, "country_grid": COUNTRY_GRID,
        "metro": METRO, "old_highway": OLD_HIGHWAY,
    }


def svg():
    s = 1.0 / M

    def xy(p):
        return "%.1f,%.1f" % ((p[0] - EDGE[0]) * s, (p[1] - EDGE[1]) * s)

    def line(run, colour, width, extra=""):
        return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" %s/>' % (" ".join(xy(p) for p in run), colour, width, extra)

    w, h = (EDGE[2] - EDGE[0]) * s, (EDGE[3] - EDGE[1]) * s
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="sans-serif" font-size="11">' % (w, h),
           '<rect width="%d" height="%d" fill="#EAF3DE"/>' % (w, h)]
    k = math.ceil(EDGE[0] / COUNTRY_GRID) * COUNTRY_GRID
    while k < EDGE[2]:
        out.append(line([[k, EDGE[1]], [k, EDGE[3]]], "#B4B2A9", 0.6))
        k += COUNTRY_GRID
    k = math.ceil(EDGE[1] / COUNTRY_GRID) * COUNTRY_GRID
    while k < EDGE[3]:
        out.append(line([[EDGE[0], k], [EDGE[2], k]], "#B4B2A9", 0.6))
        k += COUNTRY_GRID
    ring = ring_run()
    out.append('<polygon points="%s" fill="#F1EFE8"/>' % " ".join(xy(p) for p in ring))
    for lake in LAKES:
        out.append('<ellipse cx="%s" cy="%s" rx="%.1f" ry="%.1f" fill="#85B7EB"/>' % (*xy(lake["at"]).split(","), lake["rx"] * s, lake["rz"] * s))
    for river in RIVERS:
        out.append(line(river["run"], "#378ADD", max(2.0, river["width"] * s * 2), 'stroke-linecap="round"'))
    c = CIRCLE["at"]
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        r = CIRCLE["avenues"] * 0.7071
        out.append(line([c, [c[0] + dx * r, c[1] + dz * r]], "#5F5E5A", 1.2))
    out.append(line(ring, "#D85A30", 3))
    for road in MOTORWAYS:
        out.append(line(road["run"], "#D85A30", 3))
    out.append(line(OLD_HIGHWAY["run"], "#B5764F", 2))
    for metro in METRO:
        out.append(line(metro["run"], "#A144A8", 2))
    for place in TOWNS + [dict(AIRPORT, name="airport")]:
        x, y = [float(v) for v in xy(place["at"]).split(",")]
        out.append('<rect x="%.1f" y="%.1f" width="12" height="12" fill="#444441"/>' % (x - 6, y - 6))
        out.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#2C2C2A">%s</text>' % (x, y + 22, place["name"].replace("_", " ")))
    for d in DISTRICTS:
        x, y = [float(v) for v in xy(d["at"]).split(",")]
        out.append('<circle cx="%.1f" cy="%.1f" r="2" fill="#2C2C2A"/>' % (x, y))
    x, y = [float(v) for v in xy(TOWNS[0]["at"]).split(",")]
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#534AB7" stroke-width="1.5" stroke-dasharray="5 4"/>' % (x, y, SIGHT * s))
    out.append(line([[EDGE[0] + 400, EDGE[3] - 400], [EDGE[0] + 2400, EDGE[3] - 400]], "#2C2C2A", 2))
    out.append('<text x="12" y="%d" fill="#2C2C2A">2 km; the dashed circle is a pilot\'s sight; purple: metro; brown: the old highway</text>' % (h - 16))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    results = checks()
    for ok, what, got in results:
        print("%s  %s  %s" % ("ok  " if ok else "FAIL", what, got))
    failed = [r for r in results if not r[0]]
    if "--check" not in sys.argv and not failed:
        folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "map")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "layout.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(layout(), f, indent=1)
            f.write("\n")
        with open(os.path.join(folder, "layout.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg())
        print("wrote art/map/layout.json and art/map/layout.svg")
    print("LAYOUT: %s (%d checks, %d failed; the map is %.1f km by %.1f km, the ring %.1f km across)" % (
        "FAIL" if failed else "PASS", len(results), len(failed),
        (EDGE[2] - EDGE[0]) / 1000, (EDGE[3] - EDGE[1]) / 1000, RING["rx"] * 2 / 1000))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
