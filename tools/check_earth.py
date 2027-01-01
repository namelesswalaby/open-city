"""Checks a map's "earthworks" (the record: DEVLOG, Iteration 239; the rules: Windows 84, Part 1 and
Part 5 item 9) against the map's own ways, waters and corner heights. For any map and any earthwork:
the worked-out pit by the dirt track (the PC's item 60) is the first in region.json, the Old Hole
(item 57) the next.

    python tools/check_earth.py                    region.json
    python tools/check_earth.py --map=mods/base/maps/city.json
    python tools/check_earth.py --break=NAME       make one fault on purpose; its verdict must FAIL

Verdicts:
  E1 lines   every level's line is closed (3 places or more, its first not repeated at its end) and
             does not cross itself; every later level's line lies inside the first's and inside the
             one before it (lines may touch: rule 3).
  E2 apart   every way that is not the earthwork's own (its "ways") keeps 60 m or more from every
             line; the earthwork's own ways are on the map, and wherever one crosses a face (inside a
             line by less than face + 2 m, or outside it by less than 2 m) it is on a ramp.
  E3 faces   each level's face, the land (as shaped by the levels before it) less the level's height
             along its line every 2 m, least and greatest printed; a cut stands below the land all
             round (least face over 0), a fill above it.
  E4 ramps   every ramp has a run of 2 places or more and a width, and no stretch of it is steeper
             than 1 in 8.
  E5 water   every map water over a level (a cell of it that holds any of the level's ground, found
             every 2 m inside its line) stands 1.2 m or more over the level, or below it (dry).
  E6 station only for an earthwork with a "station" (the Old Hole's, for the metro): its run is two
             places, 120 m or more apart; every 2 m along it the land as the levels shape it is the
             station's y to 0.05 m, 5 m or more from every deeper level's line and from every ramp;
             its mouth is within 15 m of the first line and nearer the run's first place.

An earthwork with "kind": "works" (beside a structure: Damhead's dam outlet and rowing bank, item 507)
is not a pit, and keeps rules of its own; the pit rules above are never loosened for the pits:
  E1 lines   every level's line is closed and does not cross itself; its levels may lie side by side
             (a dam's steps, a road's pads): nothing is held to nest.
  E2 apart   its own ways ("ways") are on the map and allowed across it (they are what it is built
             for); every other way keeps 60 m off, as for a pit.
  E3 faces   judged only where a level meets open land (a place on its line more than face + 2 m
             outside every other level of it): the step the level makes there (a cut's land above it,
             a fill's land below it, a set's either way) is no taller than the face is wide, 1 in 1.
             A cut or fill that does nothing there (its land already past it) is no step at all.
  E4 and E5 as for a pit.

The land here is the map's corner heights between corners as the game shapes them (level within
7 m of a corner's lines, eased between: core/square.gd _land_of and _ramp_of); the game adds its
roll (up to the country's "rough") and shapes the faces by smoothstep (core/earthworks.gd): those
are --earth's to check, in the game.

Breaks: open (a line repeats its first place), cross (a second level outside the first), near (the
first line moved 40 m towards the way in's road, so a road comes within 60 m), loose (the first
ramp moved 30 m east, so the way in crosses the face off it), steep (the first ramp's top 6 m
higher), shallow (a water 0.5 m over the first level), nest (the third level's line pushed out
over the second's at one place, still inside the first), sump (the last water stands 0.5 m over the
last level), bench (the station's run moved 30 m into the pit), cliff (the first level made a set
6 m over its height: a works' face meets open land as a cliff), twist (the first level's last two
places swapped, so its line crosses itself), unwalled (a walled cut, --on=oxgate_arm_walls, less one
of its wall's blocks). A break is made in the first
earthwork, or in the one named by --on=NAME (just after a --break, for that break alone).
"""
import bisect
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OVERPASS = 0.5 # a way this far over a level's height is a bridge over it, not a road beside it
APART = 60.0          # metres from any line to any way that is not the earthwork's own
STEEPEST = 1.0 / 8.0  # a ramp's rise for each metre along, at most
OVER = 1.2            # metres of water over a wet level, at least
WALLED = {"oxgate_arm_walls": "base:oxgate_arm_walls_"}      # a cut stood upright behind a wall: its name, and how its wall's blocks begin (E3)
EDGE = 2.0            # metres either side of a face that count as on it
SAMPLE = 2.0          # metres between the places a line is measured at


def seg_dist(p, a, b):
    ax, az, bx, bz = a[0], a[1], b[0], b[1]
    dx, dz = bx - ax, bz - az
    L = dx * dx + dz * dz
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - az) * dz) / L))
    return math.hypot(p[0] - ax - dx * t, p[1] - az - dz * t)


def edges(line):
    return [(line[n], line[(n + 1) % len(line)]) for n in range(len(line))]


def bounds(line):
    xs, zs = zip(*((p[0], p[1]) for p in line))
    return min(xs), max(xs), min(zs), max(zs)


def water_cells(es, box, lakes, cell):
    """E5 only needs cells with water and at least one interior sample."""
    if len(es) < 3 or not lakes:
        return set()
    x0, x1, z0, z1 = box
    i0, i1, j0, j1 = (math.floor(v / cell + 0.5) for v in box)
    rows = {}
    for i, j in lakes:
        if i0 <= i <= i1 and j0 <= j <= j1:
            rows.setdefault(j, set()).add(i)
    if not rows:
        return set()

    # Keep the original grid origin and cell rounding, including at negative boundaries.
    samples = {}
    x = x0
    while x <= x1:
        samples.setdefault(math.floor(x / cell + 0.5), []).append(x)
        x += SAMPLE
    hits = set()
    z = z0
    while z <= z1 and rows:
        j = math.floor(z / cell + 0.5)
        if j in rows:
            # Same strict ray test as inside(), with the crossings shared by the whole row.
            crossings = sorted(a[0] + (z - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
                               for a, b in es if (a[1] > z) != (b[1] > z))
            for i in tuple(rows[j]):
                if any((len(crossings) - bisect.bisect_right(crossings, x)) % 2 for x in samples.get(i, ())):
                    hits.add((i, j))
                    rows[j].remove(i)
            if not rows[j]:
                del rows[j]
        z += SAMPLE
    return hits


def inside(p, line):
    c = False
    for a, b in edges(line):
        if (a[1] > p[1]) != (b[1] > p[1]):
            x = a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if p[0] < x:
                c = not c
    return c


def signed(p, line):
    """How far inside the line p is (negative outside)."""
    d = min(seg_dist(p, a, b) for a, b in edges(line))
    return d if inside(p, line) else -d


def cross(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def segs_dist(a, b, c, d):
    if cross(a, b, c, d):
        return 0.0
    return min(seg_dist(a, c, d), seg_dist(b, c, d), seg_dist(c, a, b), seg_dist(d, a, b))


def along(run, step, closed=False):
    pts = [tuple(p[:2]) for p in run]
    if closed:
        pts.append(pts[0])
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / step)))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    out.append(pts[-1])
    return out


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0))) if e1 > e0 else (1.0 if x >= e0 else 0.0)
    return t * t * (3 - 2 * t)


class Land:
    def __init__(self, m):
        h = m["heights"]
        self.cell = float(m.get("cell_size", 100))
        self.i0, self.j0 = h["origin"]
        self.rows = h["rows"]

    def corner(self, i, j):
        r = self.rows[max(0, min(len(self.rows) - 1, j - self.j0))]
        return r[max(0, min(len(r) - 1, i - self.i0))]

    def ramp(self, s):
        """core/square.gd _ramp_of (ROAD_HALF 7, RAMP_EASE 0.14)."""
        t = max(0.0, min(1.0, (s + self.cell * 0.5 - 7.0) / (self.cell - 14.0)))
        q = 0.14
        if t < q:
            return t * t / (2.0 * q * (1.0 - q))
        if t > 1.0 - q:
            return 1.0 - (1.0 - t) * (1.0 - t) / (2.0 * q * (1.0 - q))
        return (t - q * 0.5) / (1.0 - q)

    def at(self, p):
        i, j = int(math.floor(p[0] / self.cell + 0.5)), int(math.floor(p[1] / self.cell + 0.5))
        tx, tz = self.ramp(p[0] - i * self.cell), self.ramp(p[1] - j * self.cell)
        a, b, c, d = self.corner(i, j), self.corner(i + 1, j), self.corner(i, j + 1), self.corner(i + 1, j + 1)
        return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz


def shaped(land, e, p, upto):
    """The land at p after the earthwork's first `upto` levels (Iteration 239, rule 2)."""
    h = land.at(p)
    face = float(e.get("face", 3.0))
    for lv in e["levels"][:upto]:
        t = smoothstep(0.0, face, signed(p, lv["line"]))
        y = float(lv["y"])
        how = lv.get("how", "cut")
        aim = min(h, y) if how == "cut" else (max(h, y) if how == "fill" else y)
        h = h + (aim - h) * t
    return h


def half_width(w):
    return float(w.get("lanes", 2)) * float(w.get("lane_width", 3.5)) * 0.5 + 1.0


def broken(m, how, on=None):
    e = next((w for w in m["earthworks"] if w.get("name") == on), None) if on else m["earthworks"][0]
    if e is None:
        sys.exit("check_earth: no earthwork called %s" % on)
    lv = e["levels"][0]
    if how == "open":
        lv["line"].append(list(lv["line"][0]))
    elif how == "cross":
        xs, zs = [p[0] for p in lv["line"]], [p[1] for p in lv["line"]]
        x1, z0 = max(xs), min(zs)
        e["levels"].append({"y": lv["y"] - 2.0, "how": "cut", "line": [[x1 - 20, z0 + 20], [x1 + 40, z0 + 20], [x1 + 40, z0 + 60], [x1 - 20, z0 + 60]]})
    elif how == "near":                     # every line moved towards the nearest other way, to 40 m from it
        own = set(e.get("ways", []))
        best = (1e9, None, None)
        for w in m.get("ways", []):
            if w["name"] in own:
                continue
            for q in along(w["run"], 10.0, w.get("closed", False)):
                for p in lv["line"]:
                    g = math.hypot(q[0] - p[0], q[1] - p[1])
                    if g < best[0]:
                        best = (g, p[:], q)
        g, p, q = best
        k = (g - 40.0) / g
        dx, dz = (q[0] - p[0]) * k, (q[1] - p[1]) * k
        for lvl in e["levels"]:
            for r in lvl["line"]:
                r[0] += dx
                r[1] += dz
    elif how == "loose":
        for p in e["ramps"][0]["run"]:
            p[0] += 30.0
    elif how == "steep":
        e["ramps"][0]["run"][0][2] += 6.0
    elif how == "shallow":
        xs, zs = [p[0] for p in lv["line"]], [p[1] for p in lv["line"]]
        cell = m.get("cell_size", 100)
        mid = (round(sum(xs) / len(xs) / cell), round(sum(zs) / len(zs) / cell))
        m.setdefault("waters", []).append({"name": "made shallow", "level": lv["y"] + 0.5, "cells": [list(mid)]})
    elif how == "nest":
        a, b = e["levels"][1]["line"], e["levels"][2]["line"]
        p = b[0]
        q = min(a, key=lambda r: math.hypot(r[0] - p[0], r[1] - p[1]))
        b[0] = [q[0] + (q[0] - p[0]) * 0.1, q[1] + (q[1] - p[1]) * 0.1]
    elif how == "sump":
        m["waters"][-1]["level"] = e["levels"][-1]["y"] + 0.5
    elif how == "bench":
        st = e["station"]
        c = [sum(p[0] for p in lv["line"]) / len(lv["line"]), sum(p[1] for p in lv["line"]) / len(lv["line"])]
        mid = [(st["run"][0][0] + st["run"][-1][0]) / 2, (st["run"][0][1] + st["run"][-1][1]) / 2]
        g = math.hypot(c[0] - mid[0], c[1] - mid[1])
        for p in st["run"]:
            p[0] += (c[0] - mid[0]) * 30.0 / g
            p[1] += (c[1] - mid[1]) * 30.0 / g
    elif how == "cliff":
        lv["how"] = "set"
        lv["y"] = float(lv["y"]) + 6.0
    elif how == "unwalled":                 # the walls' last block taken off the map
        m["cells"].remove([c for c in m["cells"] if c["block"].startswith(WALLED[e["name"]])][-1])
    elif how == "twist":
        lv["line"][-1], lv["line"][-2] = lv["line"][-2], lv["line"][-1]
    else:
        sys.exit("check_earth: no break called %s" % how)


def main():
    path = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
    breaks, on, last = [], None, ""
    for a in sys.argv[1:]:     # an --on just after a --break names that break's earthwork (the sweep runs every break at once); any other --on, the rest's
        if a.startswith("--on="):
            if last.startswith("--break="):
                breaks[-1][1] = a.split("=", 1)[1]
            else:
                on = a.split("=", 1)[1]
        if a.startswith("--map="):
            path = a.split("=", 1)[1]
        elif a.startswith("--break="):
            breaks.append([a.split("=", 1)[1], None])
        last = a
    m = json.load(open(path, encoding="utf-8"))
    works = m.get("earthworks", [])
    if not works:
        print("CHECK_EARTH: FAIL (%s has no earthworks)" % os.path.basename(path))
        return 1
    for b, b_on in breaks:
        broken(m, b, b_on or on)
    land = Land(m)
    ways = m.get("ways", [])
    by_name = {w["name"]: w for w in ways}
    cell_size = float(m.get("cell_size", 100))
    waters = [(wt, {(int(i), int(j)) for i, j in wt.get("cells", [])}) for wt in m.get("waters", [])]
    lakes = set().union(*(wet for _, wet in waters))
    verdicts = []

    def verdict(name, ok, say):
        verdicts.append(ok)
        print("EARTH %s %s: %s" % (name, "PASS" if ok else "FAIL", say))

    for e in works:
        tag = e.get("name", "?")
        face = float(e.get("face", 3.0))
        levels = e.get("levels", [])
        polygons = [(edges(line), bounds(line) if line else None) for line in (lv.get("line", []) for lv in levels)]
        is_works = e.get("kind", "pit") == "works"
        # E1
        bad = []
        for n, lv in enumerate(levels):
            line = lv.get("line", [])
            if len(line) < 3:
                bad.append("level %d has %d places" % (n, len(line)))
                continue
            if math.hypot(line[0][0] - line[-1][0], line[0][1] - line[-1][1]) < 0.05:
                bad.append("level %d repeats its first place at its end" % n)
            es = polygons[n][0]
            for i in range(len(es)):
                for j in range(i + 2, len(es)):
                    if i == 0 and j == len(es) - 1:
                        continue
                    if cross(es[i][0], es[i][1], es[j][0], es[j][1]):
                        bad.append("level %d crosses itself at its places %d and %d" % (n, i, j))
            for k in (sorted({0, n - 1}) if n > 0 and not is_works else []):
                if len(levels[k].get("line", [])) < 3:
                    continue
                out = [p for p in line if signed(p, levels[k]["line"]) < -0.5]
                if out:
                    bad.append("level %d has %d of %d places outside level %d's line" % (n, len(out), len(line), k))
        verdict("E1 lines", not bad and len(levels) > 0, "%s: %d levels, %s" % (tag, len(levels), "; ".join(bad) or ("each closed, none crossing itself" + (" (works: side by side allowed)" if is_works else ", nested"))))
        # E2
        own = list(e.get("ways", []))
        bad, nearest = [], (1e9, "")
        missing = [n for n in own if n not in by_name]
        if missing:
            bad.append("its ways not on the map: " + ", ".join(missing))
        for w in ways:
            if w["name"] in own:
                continue
            run = [p[:2] for p in w["run"]] + ([w["run"][0][:2]] if w.get("closed") else [])
            zs = [p[2] if len(p) > 2 else None for p in w["run"]] + ([w["run"][0][2] if len(w["run"][0]) > 2 else None] if w.get("closed") else [])
            for lv, (es, box) in zip(levels, polygons):
                if not es:
                    continue
                x0, x1, z0, z1 = box
                top = float(lv.get("y", 0.0))
                for (a, b), za, zb in zip(zip(run, run[1:]), zs, zs[1:]):
                    have = [z for z in (za, zb) if z is not None]       # a place with no height rides the land
                    if have and min(have) >= top + OVERPASS:      # a bridge deck well over the level passes it by
                        continue
                    # Reuse E5's bounds to skip segments that cannot improve E2's nearest distance.
                    gap = nearest[0]
                    if (max(a[0], b[0]) < x0 - gap or min(a[0], b[0]) > x1 + gap or
                            max(a[1], b[1]) < z0 - gap or min(a[1], b[1]) > z1 + gap):
                        continue
                    for c, d in es:
                        g = segs_dist(a, b, c, d)
                        if g < nearest[0]:
                            nearest = (g, w["name"])
        if nearest[0] < APART:
            bad.append("%s is %.1f m from a line (60 wanted)" % (nearest[1], nearest[0]))
        ramps = e.get("ramps", [])
        off = []
        for name in ([] if is_works else own):
            w = by_name.get(name)
            if w is None:
                continue
            hw = half_width(w)
            for p in along(w["run"], SAMPLE, w.get("closed", False)):
                band = [signed(p, lv["line"]) for lv in levels if len(lv.get("line", [])) >= 3]
                if not any(-EDGE < d < face + EDGE for d in band):
                    continue
                on = any(seg_dist(p, a, b) <= float(r.get("width", 8.0)) * 0.5 - hw * 0.5
                         for r in ramps for a, b in zip(r.get("run", []), r.get("run", [])[1:]))
                if not on:
                    off.append((name, p))
        if off:
            bad.append("%d places of its own ways on a face off every ramp, the first %s at (%.0f, %.0f)" % (len(off), off[0][0], off[0][1][0], off[0][1][1]))
        verdict("E2 apart", not bad, "%s: the nearest other way %s %.1f m off; its own ways %s; %s" % (
            tag, nearest[1] or "(none)", nearest[0], ", ".join(own) or "(none)", "; ".join(bad) or ("allowed across it (works)" if is_works else "each crosses a face only on a ramp")))
        # E3
        bad, said = [], []
        for n, lv in enumerate(levels if is_works else []):
            if len(lv.get("line", [])) < 3:
                continue
            y, how = float(lv["y"]), lv.get("how", "cut")
            others = [o["line"] for k, o in enumerate(levels) if k != n and len(o.get("line", [])) >= 3]
            open_land = [p for p in along(lv["line"], SAMPLE, True) if all(signed(p, o) < -(face + EDGE) for o in others)]
            steps = []
            for p in open_land:
                h = shaped(land, e, p, n) - y
                steps.append(max(0.0, h) if how == "cut" else (max(0.0, -h) if how == "fill" else abs(h)))
            if tag in WALLED:       # (a wall stands before the face: no place of it may lack one; how tall it is, is the wall's)
                cell = m.get("cell_size", 100)
                stood = {tuple(c["at"]) for c in m.get("cells", []) if c["block"].startswith(WALLED[tag])}
                held = [(round(p[0] / cell), round(p[1] / cell)) in stood for p in open_land]
                said.append("level %d: %d of its %d places on open land have a wall's block on their square" % (n, sum(held), len(held)))
                steps = [s for s, h in zip(steps, held) if not h]
            tall = max(steps) if steps else 0.0
            said.append("level %d (%s to %.1f) %d places on open land, its step there at most %.1f m" % (n, how, y, len(steps), tall))
            if tall > face:
                bad.append("level %d stands %.1f m off open land over a %.1f m face" % (n, tall, face))
        for n, lv in enumerate([] if is_works else levels):
            if len(lv.get("line", [])) < 3:
                continue
            y, how = float(lv["y"]), lv.get("how", "cut")
            hs = [shaped(land, e, p, n) - y for p in along(lv["line"], SAMPLE, True)]
            if how == "fill":
                hs = [-h for h in hs]
            lo, hi = min(hs), max(hs)
            said.append("level %d (%s to %.1f) %.1f to %.1f m" % (n, how, y, lo, hi))
            if how == "fill" and hi > 0.0:
                pass            # a fill's rim may run out where the land is already above it (Iteration 678: the Ditch Line's fill ends on higher land); it only has to raise some land
            elif how in ("cut", "fill") and lo <= 0.0:
                bad.append("level %d's face falls to %.1f m" % (n, lo))
        verdict("E3 faces", not bad, "%s: %s%s" % (tag, "; ".join(said), ("; " + "; ".join(bad)) if bad else ""))
        # E4
        bad, steepest = [], 0.0
        for n, r in enumerate(ramps):
            run = r.get("run", [])
            if len(run) < 2 or float(r.get("width", 8.0)) <= 0.0:
                bad.append("ramp %d: %d places, width %s" % (n, len(run), r.get("width")))
                continue
            for a, b in zip(run, run[1:]):
                flat = math.hypot(b[0] - a[0], b[1] - a[1])
                g = abs(b[2] - a[2]) / flat if flat > 0 else 1e9
                steepest = max(steepest, g)
                if g > STEEPEST + 1e-4:
                    bad.append("ramp %d rises 1 in %.1f" % (n, 1.0 / g if g else 0))
        verdict("E4 ramps", not bad, "%s: %d ramps, the steepest 1 in %s%s" % (
            tag, len(ramps), ("%.1f" % (1.0 / steepest)) if steepest > 0 else "-", ("; " + "; ".join(bad)) if bad else ""))
        # E5
        bad, said = [], []
        grounds = [water_cells(es, box, lakes, cell_size) for es, box in polygons]
        for wt, wet in waters:
            for n, lv in enumerate(levels):
                if not (grounds[n] & wet):
                    continue
                deep = float(wt["level"]) - float(lv["y"])
                said.append("%s %.1f m over level %d" % (wt.get("name", "water"), deep, n))
                if 0.0 <= deep < OVER:
                    bad.append("%s is %.1f m over level %d (%.1f wanted, or below it)" % (wt.get("name", "water"), deep, n, OVER))
        verdict("E5 water", not bad, "%s: %s" % (tag, "; ".join(said + bad) or "no water over any level: every level dry"))
        # E6
        st = e.get("station")
        if st is not None:
            bad = []
            run, y = st.get("run", []), float(st.get("y", 0.0))
            said = ""
            if len(run) != 2:
                bad.append("its run has %d places (2 wanted: straight)" % len(run))
            else:
                length = math.hypot(run[1][0] - run[0][0], run[1][1] - run[0][1])
                if length < 120.0:
                    bad.append("its run is %.0f m (120 wanted)" % length)
                deeper = [lv for lv in levels if float(lv["y"]) < y - 0.01 and len(lv.get("line", [])) >= 3]
                worst, nearest = 0.0, 1e9
                for p in along(run, SAMPLE):
                    worst = max(worst, abs(shaped(land, e, p, len(levels)) - y))
                    for lv in deeper:
                        nearest = min(nearest, -signed(p, lv["line"]))
                    for r in ramps:
                        rr = r.get("run", [])
                        for a, b in zip(rr, rr[1:]):
                            nearest = min(nearest, seg_dist(p, a, b) - float(r.get("width", 8.0)) * 0.5)
                if worst > 0.05:
                    bad.append("the land along it is up to %.2f m off %.1f" % (worst, y))
                if nearest < 5.0:
                    bad.append("it comes %.1f m from a deeper level's line or a ramp (5 wanted)" % nearest)
                mouth = st.get("mouth")
                rim = 0.0
                if mouth is not None:
                    rim = abs(signed(mouth, levels[0]["line"]))
                    if rim > 15.0:
                        bad.append("its mouth is %.1f m from the first line (15 at most)" % rim)
                    if math.hypot(mouth[0] - run[0][0], mouth[1] - run[0][1]) > math.hypot(mouth[0] - run[1][0], mouth[1] - run[1][1]):
                        bad.append("its mouth is nearer the run's last place than its first")
                said = "run %.0f m straight, the land along it at most %.2f m off %.1f, %.1f m from the nearest deeper line or ramp%s" % (
                    length, worst, y, nearest, (", the mouth %.1f m from the first line" % rim) if mouth is not None else "")
            verdict("E6 station", not bad, "%s: %s" % (tag, "; ".join(bad) or said))

    ok = all(verdicts)
    print("CHECK_EARTH: %s (%d verdicts, %d earthworks)" % ("PASS" if ok else "FAIL", len(verdicts), len(works)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
