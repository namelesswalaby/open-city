#!/usr/bin/env python3
"""West Ox, first piece (OC-WO-M1): town foundations, levee, sloughs and rural roads.

    python3 tools/make_west_ox.py --audit                 read-only baseline audit of mods/base/maps/region.json (writes nothing)
    python3 tools/make_west_ox.py --check                 builds the candidate in memory from the baseline and verifies it against the baseline
    python3 tools/make_west_ox.py --check --break=NAME    a made fault in the candidate, which must FAIL (exit 1)
    python3 tools/make_west_ox.py --selftest              the clean candidate must PASS and every made fault must FAIL
    python3 tools/make_west_ox.py --verify-map [--baseline=PATH]
                                                          the stored region.json (made by tools/make_region.py) is exactly what apply()
                                                          writes over its baseline, and passes every check; the baseline is the stored
                                                          map less West Ox, or the file PATH (a copy of the map as it was before)

tools/make_region.py calls apply(m) once, after build() and before the map is written. apply() changes two keys of the map and no
other: it appends to "ways" and to "earthworks". Nothing is read from or written to anywhere but the map file named above (read only).
Python standard library only.

What is built (corners are the map's own: place (x, z) is the corner of squares (round(x/100 + 0.5), round(z/100 + 0.5))):
  1. The foundation: one bare earthwork, west_ox_pad, x -9500..-8900, z 7700..8200. The first level
     takes out the roll without cutting the ground. Two levels set the lots either side of the mile road
     to the mean corner height, with a 50 m blend inside each line. The road keeps its own grade in a
     40 m corridor. The level lots lie at x -9450..-8950, z 7750..7880 and 8020..8150.
  2. The streets: three ways across the mile road (x -9350, -9150, -8950, z 7750 to 8150) and two along it (z 7750 and 8150, x -9350 to
     -8950), "country" ways of two lanes, every place a corner of the squares. They join the mile road (row_5_1) where it already has
     a place, (x, 7950): runs that share a place are one junction (core/ways.gd), so row_5_1 is not touched. 100 m places, no heights of
     their own: they follow the land, including the approaches to the mile road.
  3. The levee: a continuous raised U north, east and south of the grid. The unpaved crest is 20 m wide
     on the straight reaches. Its crossing lifts the existing road west of the protected blocks.
  4. Shallow sloughs north and south, extending toward the east where the old gorge and edge blocks allow.
  5. Two winding country roads reach dry farmland from the grid. They end short of the through roads.
The trail surface, decks, buildings, military works and art are separate work. The middle bridge stays as built.
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
sys.dont_write_bytecode = True

CELL = 100.0
PREFIX = "west_ox_"
PAD = "west_ox_pad"
MILE_ROAD = "row_5_1"
DRAG_Z = 7950.0
LINE = [[-9500.0, 7700.0], [-8900.0, 7700.0], [-8900.0, 8200.0], [-9500.0, 8200.0]]      # the pad's line (closed; the first place is not repeated)
FACE = 50.0                                                                                # the face lies inside the line: level from x -9450..-8950, z 7750..8150
CORE = (-9450.0, -8950.0, 7750.0, 8150.0)                                                  # (x0, x1, z0, z1): the level ground
NS_X = (-9350.0, -9150.0, -8950.0)                                                         # the streets across the mile road
EW_Z = (7750.0, 8150.0)                                                                    # the streets along it
STRIP = (-100, -85, 55, 103)                                                               # country_south_west: squares i0, i1, j0, j1
WEST_EDGE = -10050.0
PROTECTED_CELLS = {(-86, 79): "base:oxgate_edge_w3", (-87, 79): "base:oxgate_edge_w4", (-86, 80): "base:oxgate_edge_w5"}
# Only the local decks, not unrelated bridges farther along the same named roads.
DECKS = {"row_4_1": (-8950, -8450, 6350, 6350), "row_6_1": (-8450, -8070, 9550, 9550),
         "col_-6_1": (-9650, -9650, 5350, 5850)}
THROUGH = tuple(DECKS)
ROAD_HALF = 20.0  # preserve the mile road and its shoulders
CLEAR = 150.0           # the pad's line keeps this far from cells, protected squares and through roads
WAY_CLEAR = 100.0       # ...and this far from every other way (the 60 m of tools/check_earth.py E2, and more)
WEST_CLEAR = 500.0      # ...and this far from the map's west edge: the patrol strip and the room for a forward base stay free
DRY = 5.0               # ground at least this high over the sea (0) everywhere on and within 300 m of the pad
MOST_SLOPE = 0.06       # no street steeper than 6 %, sampled every 10 m
FAULTS = ("cutroad", "badjoin", "wetpad", "nearthrough", "touchcell", "otherkey", "crossing", "cliff", "heights", "cellgone", "oldway", "oldearth", "strayway", "stray_place", "levee_gap", "dry_slough")


# ---- geometry (plain functions, no map) -----------------------------------------------------------------------------------------
def seg_dist(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dz * dz
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / n))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)


def edges(line):
    return [(line[k], line[(k + 1) % len(line)]) for k in range(len(line))]


def inside(p, line):
    c = False
    for a, b in edges(line):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


def signed(p, line):
    d = min(seg_dist(p, a, b) for a, b in edges(line))
    return d if inside(p, line) else -d


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0))) if e1 > e0 else (1.0 if x >= e0 else 0.0)
    return t * t * (3 - 2 * t)


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def seg_meet(a, b, c, d):
    """How two segments meet: None (apart), "overlap" (parallel and touching), or the point where they cross or touch."""
    r, s = (b[0] - a[0], b[1] - a[1]), (d[0] - c[0], d[1] - c[1])
    den = cross2(r, s)
    q = (c[0] - a[0], c[1] - a[1])
    if abs(den) < 1e-9:
        if abs(cross2(q, r)) < 1e-6 and (seg_dist(c, a, b) < 1e-6 or seg_dist(d, a, b) < 1e-6 or seg_dist(a, c, d) < 1e-6 or seg_dist(b, c, d) < 1e-6):
            return "overlap"
        return None
    t, u = cross2(q, s) / den, cross2(q, r) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return (a[0] + r[0] * t, a[1] + r[1] * t)
    return None


def box(line):
    return (min(p[0] for p in line), max(p[0] for p in line), min(p[1] for p in line), max(p[1] for p in line))


def box_gap(a, b):
    """The least distance between two boxes (x0, x1, z0, z1): 0 where they touch or overlap."""
    return math.hypot(max(a[0] - b[1], b[0] - a[1], 0.0), max(a[2] - b[3], b[2] - a[3], 0.0))


def cell_box(i, j):
    return ((i - 0.5) * CELL, (i + 0.5) * CELL, (j - 0.5) * CELL, (j + 0.5) * CELL)


def line_dist(p, line):
    return min(seg_dist(p, a, b) for a, b in edges(line))


def run_points(run, step=10.0):
    """Places along a run every `step` metres (a way's polyline): [(x, z)]."""
    out = []
    pts = [tuple(p[:2]) for p in run]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / step)))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    if pts:
        out.append(pts[-1])
    return out


def lines_gap(l1, l2):
    """The least distance between two closed lines: 0 where they cross or one holds the other."""
    for a, b in edges(l1):
        for c, d in edges(l2):
            if seg_meet(a, b, c, d) is not None:
                return 0.0
    if inside(tuple(l1[0]), l2) or inside(tuple(l2[0]), l1):
        return 0.0
    return min(min(line_dist(tuple(p), l2) for p in l1), min(line_dist(tuple(p), l1) for p in l2))


def way_gap(run, line):
    """The least distance from a way's polyline to a closed line (0 where one reaches the other or lies inside it). A way whose box is
    1000 m or more from the line's gets that box gap, which is never more than the true distance."""
    far = box_gap(box(run), box(line))
    if far >= 1000.0:
        return far
    best = 1e18
    pts = [tuple(p[:2]) for p in run]
    for a, b in zip(pts, pts[1:]):
        for c, d in edges(line):
            if seg_meet(a, b, c, d) is not None:
                return 0.0
        best = min(best, min(seg_dist(c, a, b) for c, d in edges(line)), min(seg_dist(a, c, d) for c, d in edges(line)), min(seg_dist(b, c, d) for c, d in edges(line)))
    if len(pts) == 1:
        best = line_dist(pts[0], line)
    if pts and any(inside(p, line) for p in pts):
        return 0.0
    return best


# ---- the land, as tools/check_earth.py reads it ----------------------------------------------------------------------------------
class Land:
    """The map's land between corners (core/square.gd _land_of and _ramp_of: level within 7 m of a corner's lines, eased between)."""
    def __init__(self, m):
        h = m["heights"]
        self.i0, self.j0 = h["origin"]
        self.rows = h["rows"]

    def corner(self, i, j):
        r = self.rows[max(0, min(len(self.rows) - 1, j - self.j0))]
        return r[max(0, min(len(r) - 1, i - self.i0))]

    @staticmethod
    def ramp(s):
        t = max(0.0, min(1.0, (s + CELL * 0.5 - 7.0) / (CELL - 14.0)))
        q = 0.14
        if t < q:
            return t * t / (2.0 * q * (1.0 - q))
        if t > 1.0 - q:
            return 1.0 - (1.0 - t) * (1.0 - t) / (2.0 * q * (1.0 - q))
        return (t - q * 0.5) / (1.0 - q)

    def at(self, p):
        i, j = int(math.floor(p[0] / CELL + 0.5)), int(math.floor(p[1] / CELL + 0.5))
        tx, tz = self.ramp(p[0] - i * CELL), self.ramp(p[1] - j * CELL)
        a, b, c, d = self.corner(i, j), self.corner(i + 1, j), self.corner(i, j + 1), self.corner(i + 1, j + 1)
        return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz


def shaped(land, earth, p):
    """The land after one earthwork and its ramps, without procedural roll."""
    h = land.at(p)
    face = float(earth.get("face", 3.0))
    for lv in earth["levels"]:
        t = smoothstep(0.0, face, signed(p, lv["line"]))
        y = float(lv["y"])
        how = lv.get("how", "cut")
        aim = min(h, y) if how == "cut" else (max(h, y) if how == "fill" else y)
        h += (aim - h) * t
    for ramp in earth.get("ramps", []):
        best, target = math.inf, 0.0
        for a, b in zip(ramp["run"], ramp["run"][1:]):
            d = seg_dist(p, a, b)
            if d < best:
                best = d
                dx, dz = b[0] - a[0], b[1] - a[1]
                t = max(0, min(1, ((p[0]-a[0])*dx + (p[1]-a[1])*dz) / (dx*dx + dz*dz)))
                target = a[2] + t * (b[2] - a[2])
        half = ramp["width"] / 2
        h += (target-h) * (1 - smoothstep(half, half+2, best))
    return h


def corner_heights(m, x0, x1, z0, z1):
    """Every stored corner height whose corner lies in the box: {(i, j): y}. Corner (i, j) stands at ((i - .5) * 100, (j - .5) * 100)."""
    land = Land(m)
    out = {}
    for i in range(int(math.ceil(x0 / CELL + 0.5)), int(math.floor(x1 / CELL + 0.5)) + 1):
        for j in range(int(math.ceil(z0 / CELL + 0.5)), int(math.floor(z1 / CELL + 0.5)) + 1):
            out[(i, j)] = land.corner(i, j)
    return out


# ---- the plan: what this tool adds ------------------------------------------------------------------------------------------------
def streets():
    """The new ways: [{"name", "kind", "run", ...}], in this order. Grid places sit on corners. Rural runs bend between them."""
    xs = [CORE[0] + CELL * k for k in range(1, int((CORE[1] - CORE[0]) / CELL) + 1)]            # -9350 .. -8950
    zs = [CORE[2] + CELL * k for k in range(int((CORE[3] - CORE[2]) / CELL) + 1)]               # 7750 .. 8150
    out = []
    for n, x in enumerate(NS_X, 1):
        out.append({"name": PREFIX + "ns_%d" % n, "kind": "country", "run": [[x, z] for z in zs], "lanes": 2, "speed": 10, "rank": 1})
    for name, z in zip(("north", "south"), EW_Z):
        out.append({"name": PREFIX + "ew_" + name, "kind": "country", "run": [[x, z] for x in xs], "lanes": 2, "speed": 10, "rank": 1})
    for side, run in SPURS.items():
        out.append({"name": PREFIX + "rural_" + side, "kind": "country", "run": copy.deepcopy(run),
                    "lanes": 2, "speed": 10, "rank": 1})
    return out


# A continuous U, open toward the reserved western patrol strip.
# The crest stays 60 m from the protected west-bank blocks, and rises
# through the existing mile road only west of the bridge.
LEVEE_LINE = [[-9490, 7580], [-8810, 7580], [-8810, 8320], [-9490, 8320],
              [-9490, 8200], [-8930, 8200], [-8930, 7700], [-9490, 7700]]
CREST = [[-9430, 7640], [-8870, 7640], [-8870, 8260], [-9430, 8260]]
LEVEE_Y = 28.8
SLOUGHS = {
    "north": [[-9250, 7300], [-9180, 7190], [-8910, 7190], [-8800, 7250],
              [-8740, 7350], [-8780, 7480], [-8890, 7510], [-9220, 7510]],
    "south": [[-9250, 8440], [-9170, 8390], [-8840, 8390], [-8810, 8430],
              [-8860, 8560], [-8950, 8730], [-9210, 8740], [-9250, 8600]],
}
# Rural roads curve back toward the dry ground. No join to either through road.
SPURS = {
    "north": [[-9350, 7750], [-9350, 7650], [-9360, 7550], [-9390, 7450],
              [-9430, 7350], [-9450, 7250], [-9440, 7150], [-9400, 7050],
              [-9340, 6970], [-9280, 6890], [-9250, 6800]],
    "south": [[-9350, 8150], [-9350, 8250], [-9360, 8350], [-9390, 8450],
              [-9430, 8550], [-9460, 8650], [-9460, 8750], [-9430, 8850],
              [-9370, 8940], [-9320, 9030], [-9300, 9130]],
}


def outer_terrain(base):
    own = [MILE_ROAD] + [w["name"] for w in streets()]
    levee = {"name": PREFIX + "levee", "kind": "works", "ways": own,
             "face": 50.0, "bare": True, "ramps": [],
             "levels": [{"how": "fill", "y": LEVEE_Y, "line": copy.deepcopy(LEVEE_LINE)}]}
    land = Land(base)
    for side, run in SPURS.items():
        start, middle, end = run[0], run[1], run[2]
        levee['ramps'].append({'width': 18.0, 'run': [[*start, pad(base)['levels'][1]['y']], [*middle, LEVEE_Y], [*end, round(land.at(end), 3)]]})
    pools = [{"name": PREFIX + "slough_" + side, "kind": "works", "ways": [],
              "face": 90.0, "bare": True, "ramps": [],
              "levels": [{"how": "cut", "y": -0.6, "line": copy.deepcopy(line)}]}
             for side, line in SLOUGHS.items()]
    return [levee, *pools]


def outer_checks(base, cand, additions, streets_new):
    """Sample the actual faces, crest, pool beds and road approaches separately."""
    land = Land(base)
    result = []
    def check(name, condition, detail):
        result.append((name, bool(condition), detail))

    def height(p):
        h = land.at(p)
        for e in additions:
            level = e["levels"][0]
            if e["name"] != PAD and signed(p, level["line"]) > 0:
                target = level["y"]
                blend = smoothstep(0, e["face"], signed(p, level["line"]))
                aim = min(h, target) if level["how"] == "cut" else max(h, target)
                h += (aim - h) * blend
        return h

    crest = run_points(CREST, 5)
    crest_heights = [height(p) for p in crest]
    check("continuous levee around the north, east and south rims",
          min(crest_heights) >= LEVEE_Y - 0.001 and min(signed(p, LEVEE_LINE) for p in crest) >= 50,
          "%d samples, %.2f to %.2f m, crown 20 m wide" % (len(crest), min(crest_heights), max(crest_heights)))
    for e in additions[1:]:
        line = e["levels"][0]["line"]
        bounds = box(line)
        clear = min(box_gap(bounds, cell_box(*c["at"])) for c in base["cells"])
        other = min((lines_gap(line, l) for _, l in other_levels(base)
                     if box_gap(bounds, box(l)) < 1000), default=1000)
        roads = min(way_gap(w["run"], line) for w in cand["ways"] if w["name"] not in e["ways"])
        check(e["name"] + " stays in the strip and clear of neighboring works, cells and roads",
              -9550 <= bounds[0] and bounds[1] <= -8450 and 5850 < bounds[2] <= bounds[3] < 9450
              and clear >= 60 and other >= 120 and roads >= 60,
              "cells %.1f m, earthworks %.1f m, other ways %.1f m" % (clear, other, roads))
        if "slough" in e["name"]:
            x0, x1, z0, z1 = bounds
            samples = [(x,z) for x in range(x0,x1+1,10) for z in range(z0,z1+1,10) if inside((x,z),line)]
            wet = [p for p in samples if height(p) < 0]
            check(e["name"] + " contains shallow water outside town",
                  len(wet) >= 20 and min(height(p) for p in samples) >= -0.601
                  and lines_gap(line, LINE) >= 60 and lines_gap(line, LEVEE_LINE) >= 60,
                  "%d wet samples at 10 m spacing, %.2f m maximum depth" % (len(wet), -min(height(p) for p in samples)))
    for w in streets_new:
        if not w["name"].startswith(PREFIX + "rural_"):
            continue
        run = w["run"]
        bends = []
        for a,b,c in zip(run,run[1:],run[2:]):
            u = (b[0]-a[0], b[1]-a[1])
            v = (c[0]-b[0], c[1]-b[1])
            bends.append(abs(math.degrees(math.atan2(cross2(u,v),u[0]*v[0]+u[1]*v[1]))))
        lengths = [math.dist(a,b) for a,b in zip(run,run[1:])]
        check(w["name"] + " winds on dry land, away from through roads",
              20 <= min(lengths) and max(lengths) <= 150 and max(bends) <= 20 and sum(bends) > 40
              and all(-9550 <= x <= -8450 and 5850 < z < 9450 and height((x,z)) >= DRY for x,z in run_points(run))
              and min(abs(x + 9650) for x,z in run) >= 150,
              "max bend %.1f degrees, total %.1f degrees, end %s" % (max(bends),sum(bends),run[-1]))
    return result


def pad(m):
    """The foundation earthwork, its level read from the stored heights."""
    h = corner_heights(m, CORE[0], CORE[1], CORE[2], CORE[3])
    y = round(sum(h.values()) / len(h), 1)
    own = [MILE_ROAD] + [w["name"] for w in streets()]
    west, east, north, south = box(LINE)
    # The first line controls bare ground, as in oxgate_bigriver_roll. The two
    # inner faces taper to the original land before they reach the mile road.
    levels = [{"how": "cut", "y": 200.0, "line": [list(p) for p in LINE]}]
    for z0, z1 in ((north, DRAG_Z - ROAD_HALF), (DRAG_Z + ROAD_HALF, south)):
        levels.append({"how": "set", "y": y, "line": [[west, z0], [east, z0], [east, z1], [west, z1]]})
    return {"name": PAD, "kind": "works", "ways": own, "face": FACE, "bare": True,
            "levels": levels, "ramps": []}


def strip_west_ox(m):
    """The map less West Ox: what the baseline is (a copy; the map given is not changed)."""
    out = copy.copy(m)
    out["ways"] = [w for w in m["ways"] if not str(w.get("name", "")).startswith(PREFIX)]
    out["earthworks"] = [e for e in m.get("earthworks", []) if not str(e.get("name", "")).startswith(PREFIX)]
    return out


def apply(m):
    """Called by tools/make_region.py after build(): West Ox's ways and earthwork go on the end of the map's lists, nothing else changes.
    Raises ValueError, naming each check, if the map is not the one this was made for (the audit below must pass first). A map with no
    mile road (the ellipse variant) is left as it is and None is returned."""
    if not any(w.get("name") == MILE_ROAD for w in m.get("ways", [])):
        return None
    base = strip_west_ox(m)
    bad = [name + ": " + note for name, ok, note in audit(base)[0] if not ok]
    if bad:
        raise ValueError("West Ox: the baseline map fails its audit: " + "; ".join(bad))
    new_ways = streets()
    new_earth = [pad(base)] + outer_terrain(base)
    candidate = dict(base, ways=base["ways"] + new_ways, earthworks=base["earthworks"] + new_earth)
    problems = [name + ": " + note for name, good, note in outer_checks(base, candidate, new_earth, new_ways) if not good]
    if problems:
        raise ValueError("West Ox outer terrain: " + "; ".join(problems))
    m["ways"] = candidate["ways"]
    m["earthworks"] = candidate["earthworks"]
    return {"ways": [w["name"] for w in streets()], "earthwork": PAD, "y": new_earth[0]["levels"][1]["y"]}


# ---- the baseline audit (read only) ------------------------------------------------------------------------------------------------
def way_named(m, name):
    return next((w for w in m.get("ways", []) if w.get("name") == name), None)


def other_levels(m):
    """Every level line of every earthwork but ours: [(earthwork name, line)]."""
    return [(e.get("name", "?"), lv["line"]) for e in m.get("earthworks", []) if not str(e.get("name", "")).startswith(PREFIX) for lv in e.get("levels", [])]


def water_boxes(m):
    """The boxes (x0, x1, z0, z1) of the map's listed waters' cells, and a note on any record this cannot read."""
    out, odd = [], 0
    for w in m.get("waters", []):
        for c in w.get("cells", []):
            if isinstance(c, (list, tuple)) and len(c) == 4:
                out.append(((min(c[0], c[2]) - 0.5) * CELL, (max(c[0], c[2]) + 0.5) * CELL, (min(c[1], c[3]) - 0.5) * CELL, (max(c[1], c[3]) + 0.5) * CELL))
            elif isinstance(c, (list, tuple)) and len(c) == 2:
                out.append(cell_box(c[0], c[1]))
            else:
                odd += 1
    return out, odd


def grid_boxes(m):
    g = m.get("grid") or {}
    try:
        gi, gj = g["origin"]
        return [cell_box(gi + di, gj + dj) for dj, row in enumerate(g["rows"]) for di, ch in enumerate(row) if ch != "."]
    except (KeyError, TypeError, ValueError):
        return []


def audit(m):
    """The baseline map held to what West Ox needs of it. Returns ([(name, ok, note)], facts). Reads only."""
    res, facts = [], {}

    def ok(name, good, note):
        res.append((name, bool(good), note))
    pb = box(LINE)
    # 1. the footprint lies in the strip, the west patrol strip stays wide
    x_lo, x_hi, z_lo, z_hi = (STRIP[0] - 0.5) * CELL, (STRIP[1] + 0.5) * CELL, (STRIP[2] - 0.5) * CELL, (STRIP[3] + 0.5) * CELL
    ok("footprint in country_south_west, west edge kept clear", x_lo <= pb[0] and pb[1] <= x_hi and z_lo <= pb[2] and pb[3] <= z_hi and pb[0] - WEST_EDGE >= WEST_CLEAR,
       "pad line x %.0f..%.0f, z %.0f..%.0f; strip x %.0f..%.0f, z %.0f..%.0f; %.0f m from the west boundary x %.0f (%.0f wanted)" % (pb[0], pb[1], pb[2], pb[3], x_lo, x_hi, z_lo, z_hi, pb[0] - WEST_EDGE, WEST_EDGE, WEST_CLEAR))
    # 2. the mile road: its places in the footprint, and the bridge deck, as they are
    mile = way_named(m, MILE_ROAD)
    if mile is None:
        ok("the mile road (%s) is in the map" % MILE_ROAD, False, "no such way")
        return res, facts
    run = mile["run"]
    want = [CORE[0] + CELL * k for k in range(int((CORE[1] - CORE[0]) / CELL) + 1)]
    have = {round(p[0], 1): p for p in run if abs(p[1] - DRAG_Z) < 0.01}
    deck = [p for p in run if len(p) > 2]
    facts["mile_places"], facts["deck"] = len(run), (min(p[0] for p in deck), max(p[0] for p in deck), sorted({p[2] for p in deck})) if deck else None
    ok("the mile road has a bare place at every 100 m of the footprint", all(x in have and len(have[x]) == 2 for x in want),
       "places at x %s on z %.0f, none with a height of its own (it lies on the land)" % (", ".join("%.0f" % x for x in want), DRAG_Z))
    ok("the mile road's bridge deck stands (x -8450..-8050, y 29.2)", bool(deck) and min(p[0] for p in deck) <= -8450.0 + 0.1 and max(p[0] for p in deck) >= -8050.0 - 0.1 and all(abs(p[2] - 29.2) < 0.05 for p in deck),
       "%d places with a height, x %.0f to %.0f, y %s" % (len(deck), facts["deck"][0], facts["deck"][1], facts["deck"][2]) if deck else "no deck places")
    # 3. the through crossings: present, nowhere near
    said = []
    conflict = []
    for name in THROUGH:
        w = way_named(m, name)
        if w is None:
            conflict.append("%s missing" % name)
            continue
        x0, x1, z0, z1 = DECKS[name]
        d = [p for p in w["run"] if len(p) > 2 and x0 <= p[0] <= x1 and z0 <= p[1] <= z1]
        if len(d) < 2 or box(d) != DECKS[name]:
            conflict.append("%s local deck missing or changed" % name)
        gap = way_gap(w["run"], LINE)
        said.append("%s deck %s, %.0f m from the pad" % (name, "x %.0f..%.0f z %.0f..%.0f" % (min(p[0] for p in d), max(p[0] for p in d), min(p[1] for p in d), max(p[1] for p in d)) if d else "none", gap))
        if gap < CLEAR:
            conflict.append("%s is %.0f m from the pad" % (name, gap))
    ok("the through crossings are present and clear of the footprint", not conflict, "; ".join(said) if not conflict else "; ".join(conflict))
    # 4. protected squares and every other cell, the map's town grid
    cells = {tuple(c["at"]): c.get("block") for c in m.get("cells", [])}
    lost = [k for k, v in PROTECTED_CELLS.items() if cells.get(k) != v]
    near_cell = min([box_gap(pb, cell_box(*k)) for k in cells] + [1e18])
    near_grid = min([box_gap(pb, b) for b in grid_boxes(m)] + [1e18])
    ok("protected cells are in the map (oxgate_edge_w3, w4, w5)", not lost, "%s" % ", ".join("%s at %s" % (v, k) for k, v in PROTECTED_CELLS.items()) if not lost else "missing or changed: %s" % lost)
    ok("no cell or town-grid square within %.0f m of the pad" % CLEAR, near_cell >= CLEAR and near_grid >= CLEAR,
       "%d cells, the nearest %.0f m; the town grid's nearest square %.0f m" % (len(cells), min(near_cell, 99999.0), min(near_grid, 99999.0)))
    # 5. dry: every stored corner on and within 300 m of the pad, and the listed waters and rivers
    around = corner_heights(m, pb[0] - 300, pb[1] + 300, pb[2] - 300, pb[3] + 300)
    wet = sorted(k for k, v in around.items() if v < DRY)
    wbox, odd = water_boxes(m)
    near_water = min([box_gap(pb, b) for b in wbox] + [1e18])
    near_river = min([math.hypot(max(pb[0] - p[0], p[0] - pb[1], 0.0), max(pb[2] - p[1], p[1] - pb[3], 0.0)) for r in m.get("rivers", []) for p in r.get("run", [])] + [1e18])
    ok("the ground is dry: no corner under %.0f m within 300 m, no listed water or river near" % DRY, not wet and near_water >= CLEAR and near_river >= CLEAR,
       "%d corners, %.1f to %.1f m; listed waters %.0f m off (%d records unread); rivers %.0f m off; the big river and gorge are earthworks, held to by the next check" % (
           len(around), min(around.values()), max(around.values()), min(near_water, 99999.0), odd, min(near_river, 99999.0)) if not wet else "%d corners under %.0f m, the first %s at %.1f m" % (len(wet), DRY, wet[0], around[wet[0]]))
    # 6. the other earthworks (oxgate_bigriver, oxgate_gorge and the rest): no line near, none holding the pad
    near_e, hold, who = 1e18, [], ""
    for name, line in other_levels(m):
        if box_gap(pb, box(line)) > 2000.0:
            continue
        if any(inside(tuple(p), line) for p in LINE):
            hold.append(name)
        d = lines_gap(LINE, line)
        if d < near_e:
            near_e, who = d, name
    ok("no other earthwork's line within %.0f m of the pad, none holds it" % CLEAR, not hold and near_e >= CLEAR,
       "%d levels in %d earthworks; the nearest line (%s) is %.0f m off" % (len(other_levels(m)), len(m.get("earthworks", [])), who, min(near_e, 99999.0)) if not hold else "inside %s" % sorted(set(hold)))
    # 7. every other way keeps WAY_CLEAR from the pad line; the mile road is the one that crosses it
    near_w, who_w = 1e18, ""
    for w in m.get("ways", []):
        if w.get("name") == MILE_ROAD or str(w.get("name", "")).startswith(PREFIX):
            continue
        if box_gap(pb, (min(p[0] for p in w["run"]), max(p[0] for p in w["run"]), min(p[1] for p in w["run"]), max(p[1] for p in w["run"]))) > 3000.0:
            continue
        g = way_gap(w["run"], LINE)
        if g < near_w:
            near_w, who_w = g, w["name"]
    ok("no other way within %.0f m of the pad line" % WAY_CLEAR, near_w >= WAY_CLEAR, "%d ways; the nearest (%s) is %.0f m off" % (len(m.get("ways", [])), who_w, min(near_w, 99999.0)))
    # 8. the land is level enough to take a street grid
    core = corner_heights(m, CORE[0], CORE[1], CORE[2], CORE[3])
    worst = max([abs(core[k] - core[(k[0] + 1, k[1])]) for k in core if (k[0] + 1, k[1]) in core] + [abs(core[k] - core[(k[0], k[1] + 1)]) for k in core if (k[0], k[1] + 1) in core]) / CELL
    ok("the core is gentle: under 3 m of range, under 3 % between corners", max(core.values()) - min(core.values()) < 3.0 and worst < 0.03,
       "%d corners, %.1f to %.1f m (mean %.1f), the steepest %.2f %% between two" % (len(core), min(core.values()), max(core.values()), sum(core.values()) / len(core), worst * 100))
    # 9. the names are free
    names = [w.get("name") for w in m.get("ways", [])]
    taken = [n for n in [w["name"] for w in streets()] if n in names] + [PAD for e in m.get("earthworks", []) if e.get("name") == PAD]
    ok("West Ox's names are free in the baseline", not taken, "%d ways named, none starts %s" % (len(names), PREFIX) if not taken else "taken: %s" % taken)
    return res, facts


# ---- the candidate verification ------------------------------------------------------------------------------------------------------
def verify(base, cand):
    """The candidate against the baseline. Returns [(name, ok, note)]."""
    res = []

    def ok(name, good, note):
        res.append((name, bool(good), note))
    # 1. every other section is as it was, key by key
    keys = [k for k in base if k not in ("ways", "earthworks")]
    changed = [k for k in keys if cand.get(k) != base[k]]
    extra = [k for k in cand if k not in base]
    ok("every other section is unchanged (%d keys: heights, cells, rivers, waters, grid, roads...)" % len(keys), not changed and not extra and set(cand) == set(base),
       "all equal; heights %d rows, cells %d, rivers %d" % (len(base["heights"]["rows"]), len(base.get("cells", [])), len(base.get("rivers", []))) if not changed and not extra else "changed: %s; new: %s" % (changed, extra))
    # 2. the old ways are exactly as they were (every place, height, look), in the same order, with the new ones after
    n = len(base["ways"])
    old_same = cand["ways"][:n] == base["ways"]
    first_diff = next((w["name"] for w, v in zip(cand["ways"][:n], base["ways"]) if w != v), None)
    new_w = cand["ways"][n:]
    ok("every old way is unchanged and in its place (%d ways, the mile road and every bridge deck included)" % n, old_same and len(cand["ways"]) >= n,
       "equal place for place; %d new ways follow them" % len(new_w) if old_same else "first different: %s" % first_diff)
    ok("the new ways are West Ox's and no others", [w.get("name") for w in new_w] == [w["name"] for w in streets()] and new_w == streets(),
       "%s" % ", ".join("%s (%d places)" % (w["name"], len(w["run"])) for w in new_w) if new_w == streets() else "the new ways are not what streets() makes: %s" % [w.get("name") for w in new_w])
    # 3. all original earthworks and the new terrain in order
    k = len(base.get("earthworks", []))
    new_e = cand.get("earthworks", [])[k:]
    ok("every old earthwork is unchanged (%d, the big river and gorge included)" % k, cand.get("earthworks", [])[:k] == base.get("earthworks", []) ,
       "equal; new: %s" % [e.get("name") for e in new_e])
    if not new_w or len(new_e) != 4:
        ok('four new earthworks present', False, str(len(new_e)))
        return res
    res.extend(outer_checks(base, cand, new_e, new_w))
    ok("all four new earthworks match the generator", new_e == [pad(base)] + outer_terrain(base),
       "foundation, levee and two sloughs")
    earth = new_e[0]
    lv = earth["levels"][0]
    line = lv["line"]
    # 4. the earthwork is one the game reads (core/earthworks.gd) and tools/check_earth.py accepts (E1, E2, E3)
    simple = len(line) >= 3 and line[0] != line[-1] and not any(seg_meet(a, b, c, d) not in (None,) and not (set([tuple(a), tuple(b)]) & set([tuple(c), tuple(d)])) for i, (a, b) in enumerate(edges(line)) for j, (c, d) in enumerate(edges(line)) if j > i)
    expected = pad(base)
    ok("the earthwork has the bare footprint and both set levels clear of the mile road",
       simple and earth["levels"] == expected["levels"] and earth.get("bare") is True
       and earth.get("kind") == "works" and earth.get("face") == FACE and earth.get("ramps") == [],
       "two lots at %.1f m, face %.0f m, road corridor %.0f m" %
       (earth["levels"][1]["y"], earth["face"], 2 * ROAD_HALF))
    own = set(earth.get("ways", []))
    on_map = {w["name"] for w in cand["ways"]}
    stray = []
    for w in base["ways"]:
        if w["name"] in own:
            continue
        g = way_gap(w["run"], line)
        if g < 60.0 or (g < WAY_CLEAR):
            stray.append("%s %.0f m" % (w["name"], g))
    ok("E2: every way but its own keeps %.0f m from the line, its own are on the map" % WAY_CLEAR, not stray and own <= on_map and own == {MILE_ROAD, *(w["name"] for w in new_w)},
       "own: %s; no other way nearer than %.0f m" % (", ".join(sorted(own)), WAY_CLEAR) if not stray else "too near: %s%s" % ("; ".join(stray[:4]), "" if own <= on_map else "; own ways missing from the map: %s" % sorted(own - on_map)))
    land = Land(base)
    worst_step, at_step = 0.0, None
    for a, b in edges(line):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        for t in range(int(L // 2) + 1):
            p = (a[0] + (b[0] - a[0]) * t * 2 / L, a[1] + (b[1] - a[1]) * t * 2 / L) if L else tuple(a)
            s = abs(float(earth["levels"][1]["y"]) - land.at(p))
            if s > worst_step:
                worst_step, at_step = s, p
    ok("E3: where the face meets the land the step is no taller than the face is wide", worst_step <= float(earth["face"]),
       "the lot height differs by at most %.2f m from the land along the line (the face is %.0f m: %.1f %% grade at worst)" % (worst_step, float(earth["face"]), worst_step / float(earth["face"]) * 100))
    # 5. the streets join the mile road, and the whole is one connected graph from the bridge to the new grid
    graph = {}
    for w in [way_named(cand, MILE_ROAD)] + new_w:
        for a, b in zip(w["run"], w["run"][1:]):
            ka, kb = (round(a[0]), round(a[1])), (round(b[0]), round(b[1]))
            graph.setdefault(ka, set()).add(kb)
            graph.setdefault(kb, set()).add(ka)
    mile_places = {(round(p[0]), round(p[1])) for p in way_named(cand, MILE_ROAD)["run"]}
    start = (-8450, 7950)
    seen, todo = {start}, [start]
    while todo:
        for q in graph.get(todo.pop(), ()):
            if q not in seen:
                seen.add(q)
                todo.append(q)
    mine = {(round(p[0]), round(p[1])) for w in new_w for p in w["run"]}
    joins = sorted(q for q in mine if q in mile_places)
    lone = []
    for w in new_w:
        own_q = {(round(p[0]), round(p[1])) for p in w["run"]}
        others = {(round(p[0]), round(p[1])) for v in new_w if v is not w for p in v["run"]}
        if not (own_q & mile_places) and not (own_q & others):
            lone.append(w["name"])
    ok("road connectivity: every new place is reached from the bridge's west end along the mile road", mine <= seen and (-8050, 7950) in seen and (-9450, 7950) in seen and len(joins) >= 3 and not lone,
       "%d new places, all reached; the grid meets the mile road at %s; the bridge's two ends (-8450, -8050) and the western approach (-9450) are in one piece" % (len(mine), ", ".join("(%d, %d)" % q for q in joins)) if mine <= seen else "unreached: %s" % sorted(mine - seen)[:4])
    # 6. nothing crosses a road but at a shared place: no new way meets an old one off a place of both; the through roads are not touched
    bad_x = []
    old_boxes = [(o, box(o["run"])) for o in base["ways"] if o.get("run")]
    for w in new_w:
        for a, b in zip(w["run"], w["run"][1:]):
            for o, ob in old_boxes:
                if box_gap((min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])), ob) > 1.0:
                    continue
                for c, d in zip(o["run"], o["run"][1:]):
                    got = seg_meet(a, b, c, d)
                    if got is None:
                        continue
                    shared = got != "overlap" and any(math.dist(got, p[:2]) < 1.0 for p in (a, b)) and any(math.dist(got, p[:2]) < 1.0 for p in (c, d))
                    if not shared:
                        bad_x.append("%s meets %s at %s" % (w["name"], o["name"], got))
    touch_through = [t for t in THROUGH if way_gap(way_named(cand, t)["run"], line) < CLEAR] if all(way_named(cand, t) for t in THROUGH) else list(THROUGH)
    ok("nothing crosses a road but at a shared place; no through crossing is touched or approached", not bad_x and not touch_through,
       "the new streets meet only the mile road among existing ways, each at a place of both; row_4_1, row_6_1 and col_-6_1 are %s m or more away" % ("%.0f" % min(way_gap(way_named(cand, t)["run"], line) for t in THROUGH)) if not bad_x and not touch_through else "; ".join(bad_x[:3] + ["near the pad: %s" % touch_through]))
    off = [(w["name"], p) for w in new_w if not w["name"].startswith(PREFIX + "rural_") for p in w["run"] if len(p) != 2 or abs(p[0] / CELL + 0.5 - round(p[0] / CELL + 0.5)) > 1e-9 or abs(p[1] / CELL + 0.5 - round(p[1] / CELL + 0.5)) > 1e-9]
    ok("every grid place is a corner of the squares with no height of its own", not off, "%d places" % len(mine) if not off else "off a corner or with a height: %s" % off[:3])
    # 7. grade: the new streets and the mile road across the pad and levee
    def w_on_ramp(p, earthwork):
        return any(seg_dist(p, a, b) <= ramp["width"]/2+2 for ramp in earthwork["ramps"]
                   for a, b in zip(ramp["run"], ramp["run"][1:]))

    def grade(run, with_pad):
        pts = run_points(run, 10.0)
        hs = [shaped(land, earth, p) if with_pad else land.at(p) for p in pts]
        if with_pad:
            for i, p in enumerate(pts):
                if inside(p, new_e[1]["levels"][0]["line"]) or w_on_ramp(p, new_e[1]):
                    hs[i] = shaped(land, new_e[1], p)
        return max([abs(a - b) / 10.0 for a, b in zip(hs, hs[1:])] + [0.0]), hs
    worst_new, lowest_new = 0.0, 1e9
    for w in new_w:
        g, hs = grade(w["run"], True)
        worst_new, lowest_new = max(worst_new, g), min(lowest_new, min(hs))
    in_pad = [p for p in way_named(cand, MILE_ROAD)["run"] if CORE[0] - 100 <= p[0] <= CORE[1]]
    g_old, _ = grade(in_pad, False)
    g_new, hs_new = grade(in_pad, True)
    moved = max(abs(shaped(land, earth, p) - land.at(p)) for p in run_points(in_pad, 10.0))
    ok("grade: new streets under %.0f %%, the mile road through the pad no steeper than it was and under %.0f %%" % (MOST_SLOPE * 100, MOST_SLOPE * 100), worst_new <= MOST_SLOPE and g_new <= g_old + 1e-6 and g_new <= MOST_SLOPE and moved < 1e-6,
       "new streets %.2f %% at the steepest; mile road %.2f %% before, %.2f %% after the pad; the foundation alone moves the mile road by %.2f m at most" % (worst_new * 100, g_old * 100, g_new * 100, moved))
    approach = [(x, DRAG_Z) for x in range(-8950, -8750 + 1, 5)]
    approach_h = [shaped(land, new_e[1], p) for p in approach]
    approach_grade = max(abs(a-b)/5 for a,b in zip(approach_h, approach_h[1:]))
    ok("the western approach crosses the levee on the original mile road",
       approach_grade <= MOST_SLOPE and abs(max(approach_h)-LEVEE_Y) < 0.001
       and all(shaped(land, new_e[1], (x, DRAG_Z)) == land.at((x, DRAG_Z)) for x in range(-8810, -8449, 5)),
       "crest %.2f m, max grade %.2f%%, unchanged from x -8810 east" % (max(approach_h), 100*approach_grade))
    # 8. the original pad remains dry and its levels change nothing outside its line
    wet = [p for p in (((x), (z)) for x in range(int(box(line)[0]) - 60, int(box(line)[1]) + 61, 10) for z in range(int(box(line)[2]) - 60, int(box(line)[3]) + 61, 10)) if shaped(land, earth, p) < DRY]
    leak, n_out = 0.0, 0
    bx = box(line)
    for x in range(int(bx[0]) - 300, int(bx[1]) + 301, 10):
        for z in range(int(bx[2]) - 300, int(bx[3]) + 301, 10):
            if signed((x, z), line) < 0.0:
                n_out += 1
                leak = max(leak, abs(shaped(land, earth, (x, z)) - land.at((x, z))))
    corners = corner_heights(base, bx[0] - 300, bx[1] + 300, bx[2] - 300, bx[3] + 300)
    cand_corners = corner_heights(cand, bx[0] - 300, bx[1] + 300, bx[2] - 300, bx[3] + 300)
    ok("water and terrain: dry on the pad and 60 m round it; the pad changes no ground outside its line; no stored corner changes", not wet and leak == 0.0 and corners == cand_corners and n_out > 1000,
       "land %.1f to %.1f m on and round the pad (the sea is 0); %d places outside the line every 10 m, the most any moved is %.3f m; %d corners equal" % (
           min(shaped(land, earth, (x, z)) for x in range(int(bx[0]), int(bx[1]) + 1, 50) for z in range(int(bx[2]), int(bx[3]) + 1, 50)),
           max(shaped(land, earth, (x, z)) for x in range(int(bx[0]), int(bx[1]) + 1, 50) for z in range(int(bx[2]), int(bx[3]) + 1, 50)), n_out, leak, len(corners)) if not wet and leak == 0.0 and corners == cand_corners
       else "%d places under %.0f m; outside moved by up to %.3f m; corners %s" % (len(wet), DRY, leak, "equal" if corners == cand_corners else "DIFFER"))
    # 9. protected areas: the three edge cells, every cell, the west strip, the through decks, and the old earthworks' lines
    cells_b = {tuple(c["at"]): c.get("block") for c in base.get("cells", [])}
    cells_c = {tuple(c["at"]): c.get("block") for c in cand.get("cells", [])}
    near_cell = min([box_gap(bx, cell_box(*k)) for k in cells_c] + [1e18])
    ok("protected areas: edge cells w3, w4, w5 kept, no cell within %.0f m, west strip %.0f m wide, no old earthwork near" % (CLEAR, bx[0] - WEST_EDGE),
       all(cells_c.get(k) == v for k, v in PROTECTED_CELLS.items()) and cells_b == cells_c and near_cell >= CLEAR and bx[0] - WEST_EDGE >= WEST_CLEAR
       and not any(lines_gap(line, l) < CLEAR for _, l in other_levels(cand) if box_gap(bx, box(l)) < 2000.0),
       "the nearest cell is %.0f m off; the west boundary x %.0f is %.0f m from the line" % (min(near_cell, 99999.0), WEST_EDGE, bx[0] - WEST_EDGE))
    return res


# ---- made faults ---------------------------------------------------------------------------------------------------------------------
def fault(name, cand):
    """A made fault in the candidate (it is a copy): what a bad hook or a hand edit would leave. Each must FAIL verify()."""
    if name == "cutroad":                       # the mile road loses a place
        w = way_named(cand, MILE_ROAD)
        w["run"] = [p for p in w["run"] if abs(p[0] + 9250.0) > 0.1]
    elif name == "badjoin":                     # a street's place 5 m off the mile road's place: no junction
        w = way_named(cand, PREFIX + "ns_2")
        w["run"][2] = [w["run"][2][0] + 5.0, w["run"][2][1]]
    elif name == "wetpad":                      # a stored corner of the footprint lowered to the water
        i, j = -92, 80
        cand["heights"]["rows"][j - cand["heights"]["origin"][1]][i - cand["heights"]["origin"][0]] = -4.0
    elif name == "nearthrough":                 # the pad pushed west to the through road col_-6_1 (x -9650)
        for p in way_named_earth(cand)["levels"][0]["line"]:
            if p[0] < -9400.0:
                p[0] = -9700.0
    elif name == "touchcell":                   # the pad pushed east over the protected edge cells (x -8750 and on)
        for p in way_named_earth(cand)["levels"][0]["line"]:
            if p[0] > -9000.0:
                p[0] = -8700.0
    elif name == "otherkey":                    # a section outside the scope changes
        cand["country"] = dict(cand.get("country", {}), rough=99.0)
    elif name == "crossing":                    # a new street run north across the through road row_4_1 (z 6350)
        cand["ways"].append({"name": PREFIX + "bad", "kind": "country", "run": [[-9350.0, 7750.0], [-9350.0, 6350.0], [-9350.0, 6250.0]], "lanes": 2, "speed": 10, "rank": 1})
    elif name == "cliff":                       # a wall, not a face
        way_named_earth(cand)["levels"][1]["y"] = 120.0
    elif name == "heights":                     # one stored height far from the pad moved
        cand["heights"]["rows"][0][0] += 1.0
    elif name == "cellgone":                    # a protected edge cell removed
        cand["cells"] = [c for c in cand["cells"] if tuple(c["at"]) != (-86, 79)]
    elif name == "oldway":                      # the bridge deck's height changed
        w = way_named(cand, MILE_ROAD)
        for p in w["run"]:
            if len(p) > 2:
                p[2] = 20.0
                break
    elif name == "oldearth":                    # an old earthwork dropped
        cand["earthworks"] = [e for e in cand["earthworks"] if e.get("name") != "oxgate_bigriver"]
    elif name == "strayway":                    # a new street left out of the earthwork's own ways
        way_named_earth(cand)["ways"] = [n for n in way_named_earth(cand)["ways"] if n != PREFIX + "ew_south"]
    elif name == "levee_gap":
        next(e for e in cand["earthworks"] if e["name"] == PREFIX + "levee")["levels"][0]["y"] = 25.0
    elif name == "dry_slough":
        next(e for e in cand["earthworks"] if e["name"] == PREFIX + "slough_north")["levels"][0]["y"] = 1.0
    elif name == "stray_place":                 # a new street place off the squares' corners
        way_named(cand, PREFIX + "ew_north")["run"][1] = [-9250.0, 7762.0]
    else:
        raise ValueError("no such fault: %s" % name)
    return cand


def way_named_earth(m):
    return next(e for e in m["earthworks"] if e.get("name") == PAD)


# ---- running -------------------------------------------------------------------------------------------------------------------------
def show(results, title):
    bad = []
    for name, good, note in results:
        print("  %-110s %s" % (name, "pass" if good else "FAIL"))
        print("      " + note)
        if not good:
            bad.append(name)
    print("%s: %s" % (title, "FAIL (%d: %s)" % (len(bad), "; ".join(bad)) if bad else "PASS"))
    return not bad


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def candidate_of(base):
    cand = copy.deepcopy(base)
    note = apply(cand)
    if note is None:
        raise ValueError("West Ox: the map has no %s; nothing built" % MILE_ROAD)
    return cand, note


def main(argv):
    opts = {a.split("=", 1)[0]: (a.split("=", 1)[1] if "=" in a else True) for a in argv if a.startswith("--")}
    path = opts.get("--map", MAP)
    if "--audit" in opts:
        base = strip_west_ox(load(path))
        res, facts = audit(base)
        print("baseline audit of %s (read only; West Ox's own ways and earthwork, if present, are left out first)" % os.path.relpath(path, ROOT))
        return 0 if show(res, "WEST_OX_AUDIT") else 1
    if "--check" in opts:
        base = strip_west_ox(load(path))
        pre = audit(base)[0]
        if not all(g for _, g, _ in pre):
            show(pre, "WEST_OX_AUDIT")
            return 1
        cand, note = candidate_of(base)
        name = opts.get("--break")
        if name:
            print("  (a fault made in the candidate: %s; it must FAIL)" % name)
            try:
                cand = fault(name, cand)
            except ValueError as err:
                print(err)
                return 2
        res = verify(base, cand)
        print("candidate: %d new ways, four earthworks, %s set to %.1f m" % (len(note["ways"]), note["earthwork"], note["y"]))
        return 0 if show(res, "WEST_OX") else 1
    if "--selftest" in opts:
        base = strip_west_ox(load(path))
        pre = audit(base)[0]
        if not all(g for _, g, _ in pre):
            show(pre, "WEST_OX_AUDIT")
            return 1
        cand, _ = candidate_of(base)
        clean = [n for n, g, _ in verify(base, cand) if not g]
        print("clean candidate: %s" % ("PASS" if not clean else "FAIL (%s)" % "; ".join(clean)))
        missed = []
        for f in FAULTS:
            caught = [n for n, g, _ in verify(base, fault(f, copy.deepcopy(cand))) if not g]
            print("  fault %-12s %s" % (f, "FAIL as it must (%s)" % caught[0][:70] if caught else "NOT DETECTED"))
            if not caught:
                missed.append(f)
        verdict = not clean and not missed
        print("WEST_OX_SELFTEST: %s" % ("PASS (the clean candidate passes and all %d made faults fail)" % len(FAULTS) if verdict else "FAIL (clean: %s; missed: %s)" % (clean, missed)))
        return 0 if verdict else 1
    if "--verify-map" in opts:
        stored = load(path)
        base = load(opts["--baseline"]) if isinstance(opts.get("--baseline"), str) else strip_west_ox(stored)
        pre = audit(base)[0]
        made, _ = candidate_of(base)
        res = [("the stored map is exactly what apply() makes of its baseline", made == stored, "ways %d vs %d, earthworks %d vs %d" % (len(stored["ways"]), len(made["ways"]), len(stored.get("earthworks", [])), len(made["earthworks"])))]
        res = [(n, g, t) for n, g, t in pre] + res + verify(base, stored)
        return 0 if show(res, "WEST_OX_MAP") else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
