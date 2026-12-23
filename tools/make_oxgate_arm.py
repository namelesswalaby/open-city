#!/usr/bin/env python3
"""Oxgate's smaller arm of water, S1 to S8 (job cards docs/cards/R04 to R11), dug a piece at a time from the lake upstream.

    python tools/make_oxgate_arm.py                 checks the map as stored (OXGATE_ARM: PASS / FAIL)
    python tools/make_oxgate_arm.py --break=NAME    a made fault, which must FAIL:
      made in a copy of the map, the tool left right (what a stale or damaged region.json looks like):
        reef (a bar of land left across the mouth, where the arm opens the lake's shore),
        nocut (the arm's cut gone), noroll (its second earthwork, that takes the land's roll out along it, gone),
        ridge (the land along the arm stands 20 m higher: a bank too steep to walk),
        wet (a corner of an Oxgate square lowered to the bed)
      made in the tool (the map is built from it, not read):
        dry (the bed raised over the water), steep (a 20 m face: a bank nobody walks out over),
        ruled (both shores straight from the arm's first place to its last), mirror (one shore the other's twin)

tools/make_region.py reads it: lower() comes after the lake's, earthworks() after the lake's in the list, cut_roads() after
every road is laid, cells() in the list of blocks. The map it writes (mods/base/maps/region.json) is generated: when two
branches both change it, merge them and run `python3 tools/make_region.py` again, never merge the file by hand.

The middle line and the width of the water are the ring's own (docs/cards/data/oxgate_ring.json); its places run the way the
water flows, and the pieces are dug the other way, so the line here runs from the lake up.

How it is made:
  1. A stretch between natural banks is one bare earthwork (core/earthworks.gd): one level cut to the bed (BED), the land
     coming down to it over FACE metres inside the line. The water's edge lies where the cut passes 0, so the line stands off
     the middle by half the water's width and as far again as the face takes to come down from the land there to the water:
     38 to 48 m. One face for the whole stretch (66 m, the lake's): 27.5 degrees at the most where the land is 18 m or under,
     gentler where it is lower. Each bank wanders a few metres more by itself, so neither is ruled nor the other's twin.
  2. Its second, `_roll`, moves no ground: it takes the land's roll out within ROLL_FACE of the line, as the lake's does, so
     the bank is the cut's alone.
  3. An end is round: the two banks close in a half circle past the last place, the same slope as the banks. The next piece
     opens it.
  4. No corner of the map's squares goes down. The lake lowers a corner only where the 200 m of ground round it is bed, and
     the arm is never that wide: a lowered corner would move dry land. So the far country, drawn from the corners alone, does
     not show the arm; the ground near a player, the water and the maps do.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
RING = os.path.join(ROOT, "docs", "cards", "data", "oxgate_ring.json")
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import check_earth as E  # noqa: E402  (the land between corners, as the game makes it, and a line's inside)

IN_THE_MAP = True       # The arm's water, put in the map by tools/make_region.py.
NAME = "oxgate_arm"     # Earthworks of the arm are named oxgate_arm_* (the lake's are oxgate_water_*).
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
TOOL_FAULTS = ("dry", "steep", "ruled", "mirror")
MAP_FAULTS = ("reef", "nocut", "noroll", "ridge", "wet")

CELL = 100.0
BED = 0.5 if BREAK == "dry" else -4.0           # the water's bed (the ring's own, and the lake's)
FACE = 20.0 if BREAK == "steep" else 66.0       # the land comes down to the bed over this, inside the line (the lake's)
ROLL_FACE = 24.0                                # the land's roll comes out over this many metres inside the line
ROLL_Y = 200.0                                  # ... its level a cut so high that it moves no ground
STEEPEST = math.tan(math.radians(27.5))         # no natural bank steeper (the cards)
MOUTH_ON = [(-2084.0, 8190.0), (-2058.0, 8222.0)]     # the mouth's line goes on past its last place, bending with the lake's bank, until all of its round end lies in the lake's own bed
# The stretches between natural banks: (name, the ring's stretch, from, to: the end nearer the lake first). A stretch grows at
# its far end as the pieces are dug.
MOUTH = "mouth"
NATURAL = {MOUTH: ("smaller arm, mouth", (-2100.0, 8150.0), (-2085.0, 8000.0))}
STRAY = 2.5                                     # a bank strays this far, at most, from the ring's width


# ---- the ring ---------------------------------------------------------------------------------------------------------------
def ring(name):
    """A stretch of the ring from the lake's end up: [[x, z, width]]."""
    with open(RING, encoding="utf-8") as f:
        return [list(map(float, p)) for p in next(s for s in json.load(f)["stretches"] if s["name"] == name)["points"]][::-1]


def middle(name):
    """The middle line of a natural stretch as dug so far, lake's end first: [[x, z, width]]."""
    of, a, b = NATURAL[name]
    pts = ring(of)
    at = [min(range(len(pts)), key=lambda n: math.dist(pts[n][:2], q)) for q in (a, b)]
    out = pts[at[0]:at[1] + 1]
    if name == MOUTH:
        out = [[x, z, out[0][2]] for x, z in MOUTH_ON[::-1]] + out
    return out


def even(pts, step=20.0):
    """A line's places (any numbers along) every `step` metres or so, its own places kept."""
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(round(math.dist(a[:2], b[:2]) / step)))
        out += [[a[i] + (b[i] - a[i]) * k / n for i in range(len(a))] for k in range(n)]
    return out + [list(pts[-1])]


def run_of(pts):
    """How far along each place of a line is."""
    out = [0.0]
    for a, b in zip(pts, pts[1:]):
        out.append(out[-1] + math.dist(a[:2], b[:2]))
    return out


# ---- the land ---------------------------------------------------------------------------------------------------------------
class Ground(E.Land):
    """The map's land between corners, from a dictionary of corner heights."""
    def __init__(self, H):
        self.cell = CELL
        self.H = H
        self.j_max = max(k[1] for k in H)

    def corner(self, i, j):
        return self.H[(i, min(j, self.j_max))]


class Line:
    """A closed line, asked many times how far inside it a place is: exact within `reach` metres, `reach` beyond. Its edges are
    kept by row for the inside and by square for the distance, so a line of a thousand places costs no more than a short one."""
    def __init__(self, line, reach=80.0):
        self.reach = reach
        self.near, self.rows = {}, {}
        for a, b in E.edges([tuple(p[:2]) for p in line]):
            for j in range(int(math.floor(min(a[1], b[1]) / CELL)), int(math.floor(max(a[1], b[1]) / CELL)) + 1):
                self.rows.setdefault(j, []).append((a, b))
            for i in range(int(math.floor((min(a[0], b[0]) - reach) / CELL)), int(math.floor((max(a[0], b[0]) + reach) / CELL)) + 1):
                for j in range(int(math.floor((min(a[1], b[1]) - reach) / CELL)), int(math.floor((max(a[1], b[1]) + reach) / CELL)) + 1):
                    self.near.setdefault((i, j), []).append((a, b))

    def inside(self, p):
        c = False
        for a, b in self.rows.get(int(math.floor(p[1] / CELL)), []):
            if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
                c = not c
        return c

    def depth(self, p):
        near = self.near.get((int(math.floor(p[0] / CELL)), int(math.floor(p[1] / CELL))), [])
        d = min([E.seg_dist(p, a, b) for a, b in near] + [self.reach])
        return d if self.inside(p) else -d


class Made:
    """The land with a list of the map's earthworks cut in, one after the other, as the game shapes it (core/earthworks.gd,
    rule 2; ramps left out: the arm has none, and the lake's launch is a kilometre off)."""
    def __init__(self, land, works):
        self.land = land
        self.steps = [(l["how"], float(l["y"]), float(e["face"]), Line(l["line"], max(80.0, float(e["face"]) + 1.0)))
                      for e in works for l in e["levels"] if not (l["how"] == "cut" and float(l["y"]) >= 100.0)]

    def at(self, p):
        h = self.land.at(p)
        for how, y, face, line in self.steps:
            t = E.smoothstep(0.0, face, line.depth(p))
            h += ((min(h, y) if how == "cut" else (max(h, y) if how == "fill" else y)) - h) * t
        return h


# ---- the line ---------------------------------------------------------------------------------------------------------------
def share(h):
    """How far into the face, as a share of it, a cut from land at h to the bed comes down to the water (0): smoothstep undone."""
    want = h / (h - BED) if h > 0.0 else 0.0
    lo, hi = 0.0, 1.0
    for _ in range(40):
        u = (lo + hi) / 2
        lo, hi = (u, hi) if u * u * (3 - 2 * u) < want else (lo, u)
    return lo


def stray(s, side):
    """Metres a bank stands out past the ring's width at s metres up the arm: each bank by its own waves."""
    a = (0.4, 1.9, 3.1) if side > 0 or BREAK == "mirror" else (2.7, 5.2, 0.9)
    b = (83.0, 37.0, 19.0) if side > 0 or BREAK == "mirror" else (101.0, 43.0, 16.0)
    return STRAY * (0.55 * math.sin(s / b[0] + a[0]) + 0.3 * math.sin(s / b[1] + a[1]) + 0.15 * math.sin(s / b[2] + a[2]))


def banks(name, land):
    """A natural stretch's two banks, lake's end first: (left, right), each [[x, z]], the places of the cut's line."""
    mid = even(middle(name))
    ss = run_of(mid)
    if BREAK == "ruled":
        a, b = mid[0], mid[-1]
        mid = [[a[i] + (b[i] - a[i]) * s / ss[-1] for i in range(3)] for s in ss]
    far = run_of(ring("smaller arm, mouth"))[-1] if name != MOUTH else 0.0      # (so that a wave does not start again at each stretch)
    offs = []
    ways = []
    for n, p in enumerate(mid):
        a, b = mid[max(0, n - 1)], mid[min(len(mid) - 1, n + 1)]
        L = math.dist(a[:2], b[:2])
        ways.append((-(b[1] - a[1]) / L, (b[0] - a[0]) / L))
        row = []
        for side in (1.0, -1.0):
            q = (p[0] + ways[-1][0] * side * p[2] / 2, p[1] + ways[-1][1] * side * p[2] / 2)
            row.append(p[2] / 2 + FACE * share(max(land.at(q), 0.5)) + (0.0 if BREAK == "ruled" else stray(ss[n] + far, side)))
        offs.append(row)
    sides = ([], [])
    for n, p in enumerate(mid):
        for k, side in enumerate((1.0, -1.0)):
            near = [offs[m][k] for m in range(max(0, n - 2), min(len(mid), n + 3))]
            d = sum(near) / len(near) if BREAK != "mirror" else sum(offs[n]) / 2
            q = (p[0] + ways[n][0] * side * d, p[1] + ways[n][1] * side * d)
            if min(E.seg_dist(q, a, b) for a, b in zip(mid[max(0, n - 12):n + 12], mid[max(0, n - 12) + 1:n + 13])) >= d - 1.5:      # (inside a tight bend a place may land past the bend's own middle: it is left out, so the line never crosses itself)
                sides[k].append([round(q[0], 1), round(q[1], 1)])
    return sides


def closed(name, land):
    """The stretch's closed line: up one bank, round the far end, down the other, round the near end."""
    left, right = banks(name, land)
    mid = even(middle(name))

    def cap(centre, a, b, away):
        """From a round to b past the line's end: half an ellipse, its nose `away` from the middle's last place."""
        out = []
        ra, rb = math.dist(centre, a), math.dist(centre, b)
        ux, uz = (a[0] - centre[0]) / ra, (a[1] - centre[1]) / ra
        for k in range(1, 12):
            t = math.pi * k / 12
            r = ra + (rb - ra) * k / 12
            out.append([round(centre[0] + ux * r * math.cos(t) + away[0] * r * math.sin(t), 1), round(centre[1] + uz * r * math.cos(t) + away[1] * r * math.sin(t), 1)])
        return out

    def unit(p, q):
        L = math.dist(p[:2], q[:2])
        return ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    return left + cap(mid[-1][:2], left[-1], right[-1], unit(mid[-2], mid[-1])) + right[::-1] + cap(mid[0][:2], right[0], left[0], unit(mid[1], mid[0]))


# ---- what make_region.py calls ----------------------------------------------------------------------------------------------
def lower(H, rivers):
    """No corner goes down for the arm (the module's own words, 4)."""
    return H


def works_name(name):
    return "%s_%s" % (NAME, name)


def earthworks(H, rivers):
    """The arm's earthworks, for the map's "earthworks" list, after the lake's."""
    land = Ground(H)
    out = []
    for name in NATURAL:
        line = closed(name, land)
        out.append({"name": works_name(name), "kind": "works", "face": FACE, "bare": True, "levels": [{"how": "cut", "y": BED, "line": line}]})
        out.append({"name": works_name(name) + "_roll", "kind": "works", "face": ROLL_FACE, "bare": True, "levels": [{"how": "cut", "y": ROLL_Y, "line": line}]})
    return out


def cut_roads(ways):
    """The roads the arm cuts, ended at the bank in the map's "ways" (changed in place). None yet: S1 crosses no road."""
    return ways


def cells():
    """The blocks that close those roads' ends, for the map's "cells" list. None yet."""
    return []


# ---- the check --------------------------------------------------------------------------------------------------------------
def same(a, b, tol=0.05):
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    return a == b


def ruled(pts, tol=1.0):
    """The longest stretch of places in a row that lie on one straight line (to `tol` metres): its length."""
    worst = 0.0
    for i in range(len(pts) - 1):
        j = i + 1
        while j < len(pts) and all(E.seg_dist(pts[k], pts[i], pts[j]) <= tol for k in range(i + 1, j)):
            worst = max(worst, math.dist(pts[i], pts[j]))
            j += 1
    return worst


def lake_shore(works):
    """The lake's own line (tools/make_oxgate_water.py), which the mouth opens."""
    return next(e["levels"][0]["line"] for e in works if e["name"] == "oxgate_water")


def frame(mid):
    """Each place of a line with the way across it to the left, and how far along it is: [(x, z, width, nx, nz, s)]."""
    ss = run_of(mid)
    out = []
    for n, p in enumerate(mid):
        a, b = mid[max(0, n - 1)], mid[min(len(mid) - 1, n + 1)]
        L = math.dist(a[:2], b[:2])
        out.append((p[0], p[1], p[2], -(b[1] - a[1]) / L, (b[0] - a[0]) / L, ss[n]))
    return out


def check():
    if BREAK and BREAK not in TOOL_FAULTS + MAP_FAULTS:
        print("no such fault: %s" % BREAK)
        return 2
    m = json.load(open(MAP, encoding="utf-8"))
    i0, j0 = m["heights"]["origin"]
    stored = {(i0 + a, j0 + b): y for b, row in enumerate(m["heights"]["rows"]) for a, y in enumerate(row)}
    told = earthworks(stored, m["rivers"])
    got_h = dict(stored)
    works = [e for e in m.get("earthworks", [])]
    town = sorted(tuple(c["at"]) for c in m["cells"] if "oxgate" in c["block"] and "oxgate_arm" not in c["block"] and "oxgate_gorge" not in c["block"])     # (the gorge's own bridge, stair and closures stand over its cut)
    if BREAK in TOOL_FAULTS:
        print("  (a fault made in the tool: the map is built from it, not read)")
        works = [e for e in works if not e["name"].startswith(NAME)] + told
    elif BREAK == "reef":
        x, z = ring("smaller arm, mouth")[1][:2]
        works = works + [{"name": "made_reef", "face": 4.0, "levels": [{"how": "fill", "y": 2.0, "line": [[x - 60, z - 15], [x + 60, z - 15], [x + 60, z + 15], [x - 60, z + 15]]}]}]
    elif BREAK == "nocut":
        works = [e for e in works if e["name"] != works_name(MOUTH)]
    elif BREAK == "noroll":
        works = [e for e in works if e["name"] != works_name(MOUTH) + "_roll"]
    elif BREAK == "wet":
        got_h[max(town)] = BED
    got = [e for e in works if e["name"].startswith(NAME)]
    mids = {name: frame(even(middle(name), 10.0)) for name in NATURAL}
    if BREAK == "ridge":
        for k in stored:
            p = ((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)
            if any(math.dist(p, q[:2]) <= 170.0 for mid in mids.values() for q in mid):
                got_h[k] += 20.0
    land = Ground(got_h)
    made = Made(land, [e for e in works if e["name"].startswith(("oxgate_", "made_"))])
    before = Made(land, [e for e in works if e["name"].startswith("oxgate_") and not e["name"].startswith(NAME)])
    bad = []

    def ok(name, good, note):
        print("  %-48s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    # 0. the map holds what this tool writes, to 5 cm, each line once round and none crossing itself
    if BREAK not in TOOL_FAULTS:
        names = [e["name"] for e in told]
        off = [e["name"] for e in told if not any(same(e, g) for g in got)] + [g["name"] for g in got if g["name"] not in names]
        ok("the map holds what this tool writes", not off, "%d earthworks, %d places in their lines" % (len(got), sum(len(e["levels"][0]["line"]) for e in got)) if not off else "not as written, or not in the map: %s" % ", ".join(off))
    lines = {name: Line(next((e for e in got if e["name"] == works_name(name)), {"levels": [{"line": []}]})["levels"][0]["line"]) for name in NATURAL}
    # 1. the water is where the ring has it: its edges half its width from the middle line, on both sides
    worst, where, n_wide, least_wide = 0.0, None, 0, 1e9
    lake = lake_shore(works)
    lake_line = Line(lake, 400.0)
    for name, mid in mids.items():
        for x, z, w, nx, nz, s in mid:
            if s > mid[-1][5] - 15.0:      # (at the end the round bank closes in)
                continue
            wide, both = 0.0, 0
            for side in (1.0, -1.0):
                if lake_line.depth((x + nx * side * w / 2, z + nz * side * w / 2)) > -25.0:      # (at the mouth the lake's own cut takes the bank down too)
                    continue
                both += 1
                d = 0.0
                while d < 120.0 and made.at((x + nx * side * d, z + nz * side * d)) < 0.0:
                    d += 0.5
                wide += d
                if abs(d - w / 2) > worst:
                    worst, where = abs(d - w / 2), (x, z, d, w / 2)
            if both == 2:
                least_wide = min(least_wide, wide)
            n_wide += both
    ok("the water lies where the ring has it", n_wide >= 3 and worst <= 7.0,
       "%d places of its two edges, every 10 m: at most %.1f m from the ring's (at (%.0f, %.0f): %.1f m from the middle, the ring %.1f); the narrowest %.1f m" % ((n_wide, worst) + (where or (0, 0, 0, 0)) + (least_wide,)))
    # 2. no reef: the bed along the middle and a boat's room either side, from the lake's own bed to 15 m short of the far end
    high, n_mid = (-1e9, None), 0
    for name, mid in mids.items():
        for x, z, w, nx, nz, s in mid:
            if s > mid[-1][5] - 15.0:
                continue
            for d in (-10.0, -5.0, 0.0, 5.0, 10.0):
                n_mid += 1
                y = made.at((x + nx * d, z + nz * d))
                if y > high[0]:
                    high = (y, (x + nx * d, z + nz * d))
    first = mids[MOUTH][0]
    into = before.at(first[:2])
    ok("no reef, from the lake's bed to the far end", high[0] <= -2.0 and into <= -3.9,
       "%d places, the middle and 10 m either side: the shallowest %.2f m, at (%.0f, %.0f); the line starts in the lake's own bed, %.2f m" % (n_mid, high[0], high[1][0], high[1][1], into))
    # 3. the far end is closed by land: 100 m past it nothing is under the water that was not before, and the bank is the land's
    ends = []
    for name, mid in mids.items():
        x, z, w, nx, nz, s = mid[-1]
        a = mid[-2]
        L = math.dist(a[:2], (x, z))
        ux, uz = (x - a[0]) / L, (z - a[1]) / L
        ends.append((name, made.at((x + ux * 100.0, z + uz * 100.0)), next((d for d in range(0, 101) if made.at((x + ux * d, z + uz * d)) >= 0.0), 101)))
    ok("the far end is a bank", all(y > 3.0 and d <= 45 for _, y, d in ends), "; ".join("%s: the water ends %d m past the last place, the land 100 m past it %.1f m" % (n, d, y) for n, y, d in ends))
    # 4. nothing dry of the town's is wet or moved, and no road or railway is in the water or on its bank
    moved = sorted(k for k in set((i + a, j + b) for i, j in town for a in (0, 1) for b in (0, 1))
                   if got_h[k] <= 0.0 or abs(made.at(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) - before.at(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL))) > 0.02)
    near_town = min(math.dist((i * CELL, j * CELL), q[:2]) - q[2] / 2 for i, j in town for mid in mids.values() for q in mid[::3])
    ok("the town stays dry", not moved and len(town) >= 185, "%d Oxgate squares, the nearest %.0f m from the water" % (len(town), near_town) if not moved
       else "wet or moved: %s" % ", ".join("[%d, %d] %.1f m" % (k[0], k[1], got_h[k]) for k in moved[:4]))
    wrong, near_way = [], (1e9, "")
    for w in m["ways"] + m.get("lines", []):
        for p in E.along(w["run"], 10.0):
            for name, line in lines.items():
                if line.inside(p):
                    wrong.append("%s at (%.0f, %.0f)" % (w["name"], p[0], p[1]))
            for mid in mids.values():
                if abs(p[0] - mid[0][0]) < 9000:
                    d = min(math.dist(p, q[:2]) for q in mid[::5])
                    if d < near_way[0]:
                        near_way = (d, w["name"])
    ok("no road or railway is in the cut", not wrong, "the nearest, %s, %.0f m from the arm's middle line" % (near_way[1], near_way[0]) if not wrong else "; ".join(wrong[:4]))
    # 5. a tongue of land 430 m wide or more stands between the arm and today's river (the card), but where the lake's own shore is
    river = next(r["run"] for r in m["rivers"] if r["name"] == "main")
    lakes = [tuple(p) for p in lake]
    tongue = min(min(E.seg_dist(q[:2], a, b) for a, b in zip(river, river[1:])) - 30.0 - q[2] / 2 for mid in mids.values() for q in mid if lake_line.depth(q[:2]) <= -60.0)
    ok("today's river keeps its distance", tongue >= 425.0, "%.0f m between the arm's water and today's river at the nearest, above the mouth (the card: at least 430)" % tongue)
    # 6. a bank a person walks out over: across each bank, every 10 m, metre by metre, in the two directions of the squares, with the
    #    roll the second earthwork leaves (core/square.gd: up to 2.5 m over 60 m or so, 0.13 a metre, gone ROLL_FACE inside the line)
    rolls = {name: next((e for e in got if e["name"] == works_name(name) + "_roll"), None) for name in NATURAL}
    steep, at = 0.0, None
    for name, mid in mids.items():
        for x, z, w, nx, nz, s in mid:
            for side in (1.0, -1.0):
                last = None
                for d in range(int(w / 2) - 14, int(w / 2) + int(FACE) + 6, 2):
                    p = (x + nx * side * d, z + nz * side * d)
                    h = made.at(p)
                    g = math.hypot(made.at((p[0] + 1.0, p[1])) - h, made.at((p[0], p[1] + 1.0)) - h)
                    deep = lines[name].depth(p)
                    if rolls[name] is None and 0.0 < deep < FACE:       # (the roll stands on the bank as well)
                        g += 0.13 * (1.0 - E.smoothstep(0.0, FACE, deep)) + 0.05
                    if g > steep:
                        steep, at = g, p
    ok("no bank steeper than a swimmer walks out over", 0.05 < steep <= STEEPEST and all(rolls.values()),
       "the steepest %.1f degrees, at (%.0f, %.0f) (27.5 at most)%s" % (math.degrees(math.atan(steep)), at[0], at[1], "" if all(rolls.values()) else "; the roll is not taken out along: %s" % ", ".join(n for n, r in rolls.items() if r is None)))
    # 7. neither bank ruled, and neither the other's twin
    straight, twin = 0.0, 1e9
    for name in NATURAL:
        left, right = banks(name, Ground(stored))
        straight = max(straight, ruled(left), ruled(right))
        apart = []
        for q in mids[name]:
            if (name == MOUTH and q[5] < 110.0) or q[5] > mids[name][-1][5] - 15.0:      # (past the mouth's bend into the lake, and short of the round end)
                continue
            apart.append(min(E.seg_dist(q[:2], a, b) for a, b in zip(left, left[1:])) - min(E.seg_dist(q[:2], a, b) for a, b in zip(right, right[1:])))
        lean = sum(apart) / len(apart)
        twin = min(twin, math.sqrt(sum((v - lean) ** 2 for v in apart) / len(apart)))
    ok("neither bank is ruled, nor the other's twin", straight <= 130.0 and twin >= 0.5,
       "the longest straight stretch %.0f m (130 at most); the two banks' distances from the middle differ by %.2f m from place to place (0.5 or more)" % (straight, twin))
    print("OXGATE_ARM: %s" % ("FAIL (%s)" % ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(check())
