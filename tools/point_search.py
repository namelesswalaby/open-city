"""For one trial, not for main: which way for the gentle west bank's cut (POINT in tools/make_oxgate_river.py) to run out of the
river leaves no square over 27.5 degrees, and how far each moves the ground from what is on main. Run after tools/make_region.py
in the same worktree: python3 tools/point_search.py. It reads region.json and writes nothing."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_earth as E  # noqa: E402
import make_oxgate_river as R  # noqa: E402

got = json.load(open(R.MAP, encoding="utf-8"))
land = E.Land(got)
XS, ZS = range(-8580, -8318, 2), range(8960, 9602, 2)
REST = [p for p in R.POINT if p[0] >= 9550.0]


def ground(point):
    R.POINT = point
    at = R.Cut(land.at, [e for e in R.earthworks(None, land.at) if e["name"].startswith("oxgate_gorge")]).at
    return {(x, z): at((float(x), float(z))) for z in ZS for x in XS}


def steep(g):
    out = []
    for z in ZS[:-1]:
        for x in XS[:-1]:
            a, b, c, d = g[(x, z)], g[(x + 2, z)], g[(x + 2, z + 2)], g[(x, z + 2)]
            s = math.degrees(math.atan(max(math.hypot(b - a, c - b), math.hypot(c - d, d - a)) / 2.0))
            if s > 27.5:
                out.append((round(s, 2), x, z))
    return sorted(out, reverse=True)


main = ground([(9320.0, -100.0), (9390.0, -48.0), (9460.0, -4.0)] + REST)
s = steep(main)
print("POINT as on main: %d over, the worst %s" % (len(s), s[:3]))
for z0, v0 in ((9250.0, -152.0), (9200.0, -152.0), (9150.0, -152.0), (9100.0, -152.0), (9050.0, -152.0)):
    for a in (-48.0, -60.0, -75.0):
        for b in (-4.0, -12.0):
            g = ground([(z0, v0), (9390.0, a), (9460.0, b)] + REST)
            s = steep(g)
            moved = {p: g[p] - main[p] for p in g}
            far = max(moved, key=lambda p: abs(moved[p]))
            print("POINT from (%d, %d) by %d at 9390 and %d at 9460: %d over, the worst %s; the ground moves %.2f m at the most, at %s, over 0.1 m on %d m2; %d m2 change wet for dry; at z 9530 to 9570 by %.2f m at the most" % (
                z0, v0, a, b, len(s), s[:2], moved[far], far, 4 * sum(abs(v) > 0.1 for v in moved.values()),
                4 * sum((g[p] < 0.0) != (main[p] < 0.0) for p in g), max(abs(v) for p, v in moved.items() if 9530 <= p[1] <= 9570)), flush=True)
