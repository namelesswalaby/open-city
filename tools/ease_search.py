"""For one trial, not for main: the smallest shallow patch that brings each steep square of line B's banks to 27.5 degrees or under.
Run after tools/make_region.py in the same worktree: python3 tools/ease_search.py. It reads region.json and writes nothing.
A patch is a square of half side `half`, set to the ground's own height at its middle, over a face far wider than the patch,
so it pulls the ground there by a few hundredths only: centimetres."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_earth as E  # noqa: E402
import make_oxgate_river as R  # noqa: E402

got = json.load(open(R.MAP, encoding="utf-8"))
land = E.Land(got)
works = [e for e in got["earthworks"] if e["name"].startswith("oxgate_gorge")]
base, seen = R.Cut(land.at, works), {}


def ground(p):
    if p not in seen:
        seen[p] = base.at(p)
    return seen[p]


def angle(at, x, z):
    a, b, c, d = at((x, z)), at((x + 2.0, z)), at((x + 2.0, z + 2.0)), at((x, z + 2.0))
    return math.degrees(math.atan(max(math.hypot(b - a, c - b), math.hypot(c - d, d - a)) / 2.0))


over = []
for z in range(8352, int(R.END_Z + R.END_DEEP) + 20, 2):
    for x in range(-8680, -8060, 2):
        g = angle(ground, float(x), float(z))
        if g > 27.5:
            over.append((round(g, 3), x, z))
over.sort(reverse=True)
print("EASE over the limit now: %d squares: %s" % (len(over), over))
groups = []
for q in over:
    near = next((g for g in groups if any(math.dist(q[1:], p[1:]) <= 14.0 for p in g)), None)
    near.append(q) if near else groups.append([q])
for g in groups:
    cx, cz = [sum(p[k] for p in g) / len(g) + 1.0 for k in (1, 2)]
    y = round(ground((cx, cz)), 2)
    print("EASE group of %d, the worst %s, middle (%.1f, %.1f), %.2f m up" % (len(g), g[0], cx, cz, y))
    for face in (60.0, 90.0, 120.0):
        said = "nothing up to 24 m does it"
        for half in range(4, 25, 1):
            line = [[cx - half, cz - half], [cx + half, cz - half], [cx + half, cz + half], [cx - half, cz + half]]
            patch = R.Line(line, face)

            def eased(p):
                h, t = ground(p), E.smoothstep(0.0, face, patch.depth(p))
                return h + (y - h) * t if t > 0.0 else h
            m = half + 4
            x0, z0 = int((cx - m) // 2) * 2, int((cz - m) // 2) * 2
            worst = max(angle(eased, float(x), float(z)) for x in range(x0, x0 + 2 * m + 4, 2) for z in range(z0, z0 + 2 * m + 4, 2))
            if worst <= 27.48:
                spots = [(cx - half + k, cz - half + n) for k in range(2 * half + 1) for n in range(2 * half + 1)]
                said = "half %d m: the worst there %.2f degrees; the ground moves %.3f m at the most; places wet before and dry after, or the other way: %d of %d" % (
                    half, worst, max(abs(eased(p) - ground(p)) for p in spots), sum((eased(p) < 0.0) != (ground(p) < 0.0) for p in spots), len(spots))
                break
        print("EASE   face %d: %s" % (face, said))
