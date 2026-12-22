#!/usr/bin/env python3
"""Oxgate's routes (walaby, 2026-12-21: main thoroughfares with no raised middle, one scenic boulevard): which road is what,
on one map, for docs/towns/oxgate_design.md. A drawing: nothing in the game reads it.

    python tools/plan_oxgate_routes.py      checks the roads against the signed drawings, draws art/map/oxgate_routes.svg

x east, z south, in the world's metres. The boulevard is a proposal until walaby says yes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import plan_oxgate_crossroads as C          # noqa: E402
import plan_oxgate_quarter as Q             # noqa: E402
import plan_oxgate_university as U          # noqa: E402

HWY = C.HWY_X
OPEN = [("The highway", [(HWY, 7480), (HWY, 8890)]), ("Main Street", [(-8250, 7950), (-6130, 7950)]),
        ("Water Street", [(-8050, 7480), (-8050, 8890)]), ("Viaduct Street", [(-8050, 8750), (HWY, 8750)])]
BOULEVARD = [(-7150, 7850), (-7150, 8750)]
LOOP = [(HWY, 7950), (-7150, 7950), (-7150, 8750), (HWY, 8750), (HWY, 7950)]
LIGHTS = [(-7150, 7950), (-7150, 8750)]
OTHER = [(HWY, z) for z in C.SIGNALS]
PLACES = [((-7240, 7655, -6750, 7838), "The university", "Old Main faces down the avenue"), ((-7240, 7965, -7165, 8740), "", ""),
          ((-7135, 7965, -6960, 8740), "Old houses", "and their park"),
          ((-7980, 7600, -7560, 7935), "Downtown", ""), ((-7980, 7965, -7560, 8230), "", ""), ((-6320, 7700, -6160, 7768), "Hospital", ""), ((-6330, 8130, -6130, 8420), "The Mall", ""),
          ((-6540, 7775, -6470, 7830), "", "Motors"), ((-6430, 7775, -6360, 7830), "", "Gully's")]
VIEW, S, TOP = (-8330, 7470, -6080, 8900), 0.62, 96


def main():
    line_of = lambda m, name: next(q["line"] for q in m.street_list() if q["name"] == name)
    south, north, across = line_of(Q, "College Avenue"), line_of(U, "College Avenue"), line_of(Q, "Viaduct Street")
    print("  College Avenue in the signed drawings: %s in the quarter's, %s in the university's" % (south, north))
    ok = (south == [[-7150, 7950], [-7150, 8750]] and north[0][0] == -7150 and min(p[1] for p in north) == 7850
          and across[0][1] == 8750 and HWY == -6450)
    size = sum(math.dist(a, b) for a, b in zip(LOOP, LOOP[1:]))
    print("  the avenue is %.0f m; the loop is %.1f km, %.1f minutes at 35 mph without stopping" % (math.dist(*BOULEVARD), size / 1000, size / (35 * 0.44704) / 60))
    x0, z0, x1, z1 = VIEW
    W, H = (x1 - x0) * S, (z1 - z0) * S
    X, Z = lambda x: (x - x0) * S, lambda z: TOP + (z - z0) * S
    line = lambda run, col, w, more="": '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" %s/>' % (" ".join("%.0f,%.0f" % (X(a), Z(b)) for a, b in run), col, w, more)
    text = lambda x, y, words, size=21, col="#fff", more="": '<text x="%.0f" y="%.0f" font-size="%d" fill="%s" %s>%s</text>' % (x, y, size, col, more, words)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="Segoe UI, Helvetica, Arial, sans-serif">' % (W, TOP + H + 100),
         '<rect width="100%" height="100%" fill="#17181b"/>', '<rect x="0" y="%d" width="%d" height="%d" fill="#2c3036"/>' % (TOP, W, H),
         text(24, 44, "Oxgate's routes", 34, more='font-weight="700"'), text(24, 78, "Open roads you can turn off anywhere, and one boulevard to cruise.", 21, "#c9cbd1")]
    for (a, b, c, d), big, small in PLACES:
        o.append('<rect x="%.0f" y="%.0f" width="%.0f" height="%.0f" fill="%s"/>' % (X(a), Z(b), (c - a) * S, (d - b) * S, "#3d4a3c" if a in (-7240, -7135) and b == 7965 else "#3f4650"))
        if big:
            o.append(text(X((a + c) / 2), Z((b + d) / 2), big, 20, more='text-anchor="middle"'))
        if small:
            o.append(text(X((a + c) / 2), Z((b + d) / 2) + (22 if big else 6), small, 15, "#c9cbd1", 'text-anchor="middle"'))
    for n, run in OPEN:
        o.append(line(run, "#ffb23e", 10))
    o.append(line(BOULEVARD, "#36b35f", 22) + line(BOULEVARD, "#a5e8b8", 5))
    o.append(line(LOOP, "#fff", 2.5, 'stroke-dasharray="9 9"'))
    for at, col in [(p, "#ff4a3d") for p in LIGHTS] + [(p, "#8f929a") for p in OTHER]:
        o.append('<circle cx="%.0f" cy="%.0f" r="9" fill="%s" stroke="#101113" stroke-width="3"/>' % (X(at[0]), Z(at[1]), col))
    o += [text(X(-6960), Z(7950) - 12, "Main Street"), text(X(-7000), Z(8750) - 14, "Viaduct Street"),
          text(X(-6680), Z(8560), "The highway", 21), text(X(-8030), Z(8620), "Water Street"), text(X(-7560), Z(8480), "College Avenue", 21, "#a5e8b8", 'font-weight="700"')]
    y = TOP + H + 38
    for x, col, words in ((24, "#ffb23e", "no raised middle"), (290, "#36b35f", "the boulevard (proposed)"), (640, "#ff4a3d", "its two lights"), (860, "#8f929a", "lights on the highway")):
        o.append('<rect x="%d" y="%d" width="28" height="18" rx="4" fill="%s"/>' % (x, y - 15, col) + text(x + 38, y, words, 20))
    o.append(text(24, y + 38, "Dashed: a loop of %.1f km. North is up. To scale; road widths are not. Only the highway, Main and Water Street are in the game today." % (size / 1000), 17, "#8f929a"))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "map", "oxgate_routes.svg"), "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n</svg>\n")
    print("PLAN_ROUTES: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
