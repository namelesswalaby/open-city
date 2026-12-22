"""Oxgate's steamboat-era river warehouse, painted: limestone, old brick, loading doors and small windows are pictures.

Run with:  python3 art/build.py oxgate_river_warehouse_painted
Today's shape and solid (art/oxgate_river_warehouse.py). Still in use: a crate left half way up on the front hoist, the
third-floor doors standing open on a lamp and stacked sacks, broken panes patched with boards.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_river_warehouse import E, EAVES, N, PLAT_H, RISE, S, W, WX, WZ

LIGHT, BRICK, TIMBER = "#b8b2a5", "#7e3d32", "#593e28"
WINY = (2.45, 6.45, 10.35, 14.25)


def window(r, x, y, floor, odd):
    r.fill(LIGHT, r.box(x - 0.8, y - 1.07, x + 0.8, y - 0.89))
    r.fill(LIGHT, r.box(x - 0.8, y + 0.87, x + 0.8, y + 1.09))
    r.shade(r.box(x - 0.8, y - 1.2, x + 0.8, y - 1.07), "#201008", 0.5)
    op.pane(r, x - 0.68, y - 0.89, x + 0.68, y + 0.87, seed_x=x + floor, lights=odd % 7 == 3)
    r.shade(r.box(x - 0.68, y + 0.65, x + 0.68, y + 0.87), "#0a0806", 0.55)     # set deep
    r.fill("#26292d", r.box(x - 0.03, y - 0.89, x + 0.03, y + 0.87))
    r.fill("#26292d", r.box(x - 0.68, y - 0.03, x + 0.68, y + 0.03))
    if odd % 11 == 5:                                                            # a broken light boarded over
        r.fill("#8a6a45", r.box(x - 0.66, y - 0.85, x + 0.05, y - 0.05))
        r.shade(r.line(x - 0.66, y - 0.45, x + 0.05, y - 0.4, 0.04), "#1c1006", 0.7)


def loading_door(r, x, y, open_=False):
    r.fill(LIGHT, r.box(x - 1.38, y - 1.48, x + 1.38, y - 1.3))
    r.fill(LIGHT, r.box(x - 1.38, y + 1.3, x + 1.38, y + 1.52))
    if open_:
        r.fill("#1a120c", r.box(x - 1.2, y - 1.3, x + 1.2, y + 1.3))
        r.light(r.oval(x + 0.5, y + 0.5, 0.8, 0.8, 0.7), "#ffc860", 0.45)
        r.fill("#ffe0a0", r.oval(x + 0.5, y + 0.55, 0.09, 0.12))
        op.glows(r, x + 0.3, y + 0.35, x + 0.7, y + 0.75)
        for dx, dy in ((-0.75, -1.05), (-0.25, -1.05), (0.25, -1.05), (-0.5, -0.62), (0.0, -0.62)):
            r.fill("#a89064", r.oval(x + dx, y + dy, 0.3, 0.25))
        for side in (-1.2, 0.95):                                                # the leaves folded back
            r.fill(TIMBER, r.box(x + side, y - 1.3, x + side + 0.25, y + 1.3))
        return
    r.fill(TIMBER, r.box(x - 1.2, y - 1.3, x + 1.2, y + 1.3))
    for k in range(12):
        r.shade(r.box(x - 1.2 + 0.2 * k, y - 1.3, x - 1.2 + 0.2 * k + 0.025, y + 1.3), "#140c06", 0.6)
    r.fill("#3f2b1c", r.box(x - 0.04, y - 1.3, x + 0.04, y + 1.3))
    for hy in (y - 0.75, y + 0.75):
        r.fill("#26292d", r.box(x - 1.13, hy - 0.05, x + 1.13, hy + 0.05))
    r.drip(x + 0.6, y + 1.3, 1.5, 0.14, "#8a5030", 0.4)


def wall(r, xs, doors=None, seed=0):
    """A face, left to right as seen: window middles; doors: (middle, the y of each, which floor stands open)."""
    r.fill(BRICK)
    cv.brickwork(r, BRICK)
    r.mottle(3.5, 2.5, 0.13)
    op.stone(r.cut(0, 0, r.mw, 4.5, name="ground stone %d" % seed), "#969084", 0.42, 0.95, vary=0.05)
    r.fill(LIGHT, r.box(0, 4.43, r.mw, 4.67))
    r.shade(r.box(0, 4.25, r.mw, 4.43), "#201008", 0.45)
    n = seed
    for f, y in enumerate(WINY):
        for x in xs:
            window(r, x, y, f, n * 3 + f)
            n += 1
    if doors:
        x, ys, gape = doors
        for f, y in enumerate(ys):
            loading_door(r, x, y, f == gape)
    for x0 in (0.0, r.mw - 0.74):                                                # quoins
        for q in range(1, 16):
            w = 0.74 if q % 2 == 0 else 0.5
            a = x0 if x0 == 0 else r.mw - w
            r.fill(LIGHT, r.box(a, q - 0.24, a + w, q + 0.24))
            r.shade(r.box(a, q - 0.28, a + w, q - 0.24), "#201008", 0.45)
    for _ in range(int(r.mw / 2.2)):
        r.drip(float(r.rng.uniform(0, r.mw)), float(r.rng.uniform(6, EAVES)), float(r.rng.uniform(1, 4)), 0.25, "#2c1810", 0.3)
    cv.grime(r, 6, 2.6, 0.45)
    r.shade(r.box(0, EAVES - 0.5, r.mw, EAVES) * op.ramp(r.Y, EAVES - 0.5, EAVES), "#1a0c08", 0.6)


def paint(s, st):
    p = {}
    xs = [x - W for x in (-15.0, -9.6, -4.4, 4.4, 9.6, 15.0)]
    p["front"] = r = ot.block(s, "depot street front", WX, EAVES, 24)
    wall(r, xs, (-W, (PLAT_H + 1.48, 6.2, 10.1, 14.0), 2), 1)
    p["back"] = r = ot.block(s, "river back", WX, EAVES, 22)
    wall(r, xs, (-W, (1.55, 6.2, 10.1, 14.0), 9), 4)
    p["side"] = r = ot.block(s, "side wall", WZ, EAVES, 24)
    wall(r, [z + WZ / 2 for z in (-8.4, -2.8, 2.8, 8.4)], None, 2)
    p["gable"] = r = ot.block(s, "gable", WX, RISE, 24)
    cv.brickwork(r, BRICK)
    r.mottle(2.0, 1.5, 0.12)
    for x in (WX / 2 - 4.0, WX / 2 + 4.0):
        window(r, x, 1.15, 0, 1)
    r.shade(r.box(WX / 2 - 0.6, 1.4, WX / 2 + 0.6, 2.4), "#1a0c08", 0.35)
    p["slate"] = r = ot.strip(s, "slate", 12.0, 20.4, 24)
    op.shingles(r, "#454b52", row=0.42, tab=0.55)
    r.mottle(3.0, 3.0, 0.13, warm=False)
    for _ in range(18):
        r.drip(float(r.rng.uniform(0, 12)), float(r.rng.uniform(5, 20)), float(r.rng.uniform(1.5, 6)), 0.4, "#6a5a40", 0.3)
    for x, y in ((2.5, 6.0), (8.0, 13.0)):                                       # patched courses
        r.fill("#5a4a44", r.box(x, y, x + 1.6, y + 0.84), 0.7)
    p["stone"] = r = ot.strip(s, "platform stone", 5.0, 0.76, 60)
    op.stone(r, "#757066", 0.38, 0.9, vary=0.05)
    r.shade(1 - op.ramp(r.Y, 0, 0.35), "#3a3020", 0.4)
    p["flags"] = r = ot.block(s, "platform top", 10.0, 1.6, 40)
    r.fill("#8f8b83")
    r.mottle(0.8, 0.8, 0.13)
    for x in range(1, 10):
        r.fill("#55524a", r.box(x * 1.05, 0, x * 1.05 + 0.04, 1.6))
    r.shade(r.box(3.8, 0, 6.2, 1.6), "#4a3820", 0.25)
    p["timber"] = r = ot.strip(s, "beam", 2.0, 0.36, 100)
    r.fill("#3f2b1c")
    r.mottle(0.6, 0.08, 0.22)
    r.shade(r.box(0, 0.17, 2, 0.185), "#100802", 0.6)
    p["iron"] = ot.flat(s, "iron", "#26292d", 0.18)
    p["rope"] = ot.flat(s, "rope", "#b09868", 0.2)
    p["crate"] = r = ot.block(s, "hoisted crate", 1.1, 0.9, 60)
    r.fill("#8a6a45")
    r.mottle(0.3, 0.1, 0.16)
    for y in (0.0, 0.8):
        r.fill("#593e28", r.box(0, y, 1.1, y + 0.1))
    r.fill("#593e28", r.line(0.05, 0.08, 1.05, 0.82, 0.1))
    return p


def model(t, p, st, far):
    t.stretch = False
    t.face("south", W, E, 0, EAVES, S, p["front"], whole=True)
    t.face("north", W, E, 0, EAVES, N, p["back"], whole=True)
    for way, x in (("west", W), ("east", E)):
        t.face(way, N, S, 0, EAVES, x, p["side"], whole=True)
    # the gable ends and the roof with its overhang
    for z, a in ((S, 1), (N, -1)):
        sh.shape(t, p["gable"], [(W * a, EAVES, z), (E * a, EAVES, z), (0, EAVES + RISE, z)], [(0, 0), (WX, 0), (WX / 2, RISE)])
    tip = EAVES - RISE * 0.55 / (WX / 2)
    hw, hz, top = WX / 2 + 0.55, WZ / 2 + 0.5, EAVES + RISE + 0.24
    run = (hw ** 2 + (top - tip) ** 2) ** 0.5
    uv = [(0, 0), (2 * hz, 0), (2 * hz, run), (0, run)]
    for a in (1, -1):
        sh.shape(t, p["slate"], [(hw * a, tip + 0.24, hz * a), (hw * a, tip + 0.24, -hz * a), (0, top, -hz * a), (0, top, hz * a)], uv)
        if far:
            continue
        sh.shape(t, p["timber"], [(hw * a, tip, -hz * a), (hw * a, tip, hz * a), (0, top - 0.24, hz * a), (0, top - 0.24, -hz * a)], uv, 0.6)
        t.face("east" if a > 0 else "west", -hz, hz, tip, tip + 0.24, hw * a, p["timber"], ground=False)
        for z in (hz, -hz):                                                      # the barge boards
            pts = [(hw * a, tip, z), (0, top - 0.24, z), (0, top, z), (hw * a, tip + 0.24, z)]
            cv.thin(t, p["timber"], pts, [(0, 0), (run, 0), (run, 0.24), (0, 0.24)])
    # the hoists under both peaks
    for z, a in ((S, 1), (N, -1)):
        t.box((0, EAVES + 1.85, z + a * 0.85), (0.34, 0.36, 2.0), p["timber"], sides="SNEWUD")
        if far:
            continue
        pts = [(0, EAVES + 0.3, z + a * 0.02), (0, EAVES + 1.67, z + a * 1.4), (0, EAVES + 1.67, z + a * 1.7), (0, EAVES + 0.3, z + a * 0.3)]
        cv.thin(t, p["timber"], pts, [(0, 0), (2, 0), (2, 0.25), (0, 0.25)])
        t.box((0, EAVES + 1.25, z + a * 1.68), (0.24, 0.65, 0.44), p["iron"], sides="SNEWD")
        cv.post(t, 0, z + a * 1.68, EAVES + 0.12, EAVES + 0.98, 0.08, p["iron"])
    t.box((0, PLAT_H / 2, S + 0.8), (10.0, PLAT_H, 1.6), p["stone"], sides="SEWU", per={"U": p["flags"]})
    if not far:
        cv.post(t, 0, S + 1.68, 9.9, EAVES + 0.15, 0.05, p["rope"])
        t.box((0, 9.45, S + 1.68), (1.1, 0.9, 0.9), p["crate"], sides="SNEWUD")
        t.box((0, EAVES + RISE + 0.28, 0), (0.34, 0.16, 2 * hz), p["iron"], sides="SNEWU")


ot.build(__file__, "oxgate_river_warehouse", {"": {"seed": 1871}}, paint, model,
         "Oxgate's river warehouse, painted: four storeys of rough limestone and dark brick with small deep windows, "
         "stacked loading doors, the stone platform, a slate gable roof and a hoist beam under each peak with a crate "
         "hanging from the front one.")
