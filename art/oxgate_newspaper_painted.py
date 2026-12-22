"""Oxgate's newspaper office and press hall, painted: the brick, the office windows and the web presses are pictures.

Run with:  python3 art/build.py oxgate_newspaper_painted
Today's shape and solid (art/oxgate_newspaper.py). The viewing window is see-through glass between its mullions, so the
presses still show from the street. The night run is on: ink on the floor, bundles by the counter, a blank masthead.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_newspaper import E, FY, HALL_H, N, OFF_H, S, SPLIT_Z, T, W

GF = 4.6
OPEN = [(-11.0, 2.2, FY, FY + 2.5), (4.0, 14.0, 0.75, 3.95)]
HZ = (N + SPLIT_Z) / 2.0
RED, DARK = "#9a4a35", "#7a3a2c"


def paint(s, st):
    p = {}
    p["front"] = r = ot.block(s, "office front", E - W, OFF_H, 27)
    cv.brickwork(r, RED)
    for wy in (7.15, 10.5):
        for k, x in enumerate((-14.0, -8.4, -2.8, 2.8, 8.4, 14.0)):
            cv.window(r, x - W, wy - 0.97, 2.6, 1.95, 3, 0.65, lit=(k + int(wy)) % 3 > 0)
    cv.window(r, -14.8 - W, 0.85, 2.8, 2.55, 3, 0.7)
    ot.glazing(r, 4.0 - W - 7.0, 0.75, 4.0 - W + 7.0, 3.95, 4)                  # up close this is cut out for real glass
    u = -11.0 - W
    r.fill(cv.LIME, r.box(u - 1.45, 0, u + 1.45, 3.0))
    ot.glazing(r, u - 1.1, FY + 2.6, u + 1.1, 2.92, 3)
    cv.band(r, 4.02 - 0.11, 4.02 + 0.11, x0=4 - W - 7.2, x1=4 - W + 7.2)
    cv.band(r, 0.59, 0.77, x0=4 - W - 7.2, x1=4 - W + 7.2)
    cv.band(r, OFF_H - 0.5, OFF_H)
    for x in (0.4, 12.0, 24.4, 36.0):
        cv.pilaster(r, x, 0.7, GF + 1.2, OFF_H - 0.5)
    cv.grime(r, 8)
    p["name"] = r = ot.block(s, "masthead", 22.0, 1.15, 40)
    r.fill("#ece6d6")
    r.raised(0.14, 0.14, 21.86, 1.01, 0.09, sunk=True)
    r.mottle(2.0, 0.5, 0.08)
    for x in (2.0, 9.0, 18.5):
        r.drip(x, 1.1, 0.9, 0.2, "#6a5a48", 0.4)
    p["hall"] = r = ot.strip(s, "press hall wall", 14.0, HALL_H, 30)
    cv.brickwork(r, DARK)
    cv.window(r, 7.0, 7.9, 7.2, 2.6, 8, 0.6)
    cv.pilaster(r, 0.0, 0.9, 0, HALL_H - 0.4, "#86432f")
    cv.pilaster(r, 14.0, 0.9, 0, HALL_H - 0.4, "#86432f")
    cv.band(r, HALL_H - 0.4, HALL_H)
    cv.grime(r, 6, 2.5)
    p["rear"] = r = ot.block(s, "loading end", E - W, HALL_H, 18)
    cv.brickwork(r, DARK)
    for x in (-14.0, -7.0, 7.0, 14.0):
        cv.window(r, E - x, 7.9, 4.0, 2.6, 4, 0.6)
    u = E
    r.fill(cv.LIME, r.box(u - 2.4, 0, u + 2.4, 3.9))
    r.fill("#4a5258", r.box(u - 2.1, 0, u + 2.1, 3.65))
    for k in range(12):
        r.shade(r.box(u - 2.1, 0.3 * k, u + 2.1, 0.3 * k + 0.07), "#14181c", 0.6)
    r.fill("#c9a23a", r.box(u - 2.1, 0, u + 2.1, 0.2))
    cv.band(r, HALL_H - 0.4, HALL_H)
    cv.grime(r, 10, 2.5)
    p["roller"] = r = ot.block(s, "van door", 3.8, 3.6, 40)
    r.fill("#4a5258")
    r.mottle(1.0, 0.6, 0.1)
    for k in range(12):
        r.shade(r.box(0, 0.3 * k, 3.8, 0.3 * k + 0.07), "#14181c", 0.6)
    r.fill("#c9a23a", r.box(0, 0, 3.8, 0.2))
    p["roof"] = r = ot.block(s, "roof", 36.0, 62.0, 6)
    op.tar(r, 3.0)
    r.mottle(5.0, 5.0, 0.12)
    p["monitor"] = r = ot.strip(s, "monitor", 7.0, 1.7, 40)
    r.fill("#5c666c")
    r.mottle(0.8, 0.8, 0.1)
    cv.window(r, 3.5, 0.55, 5.8, 0.95, 6, 0.99, trim="#8a949a")
    p["steel"] = ot.flat(s, "steel", "#3a4046", 0.14)
    p["lime"] = ot.flat(s, "dressed", "#cfc6b2", 0.1, 64, 64, (2.0, 2.0))

    p["floor"] = r = ot.block(s, "press floor", E - W, S - N, 13)
    r.fill("#8d8a82")
    r.mottle(2.0, 2.0, 0.1)
    for y in range(0, 75, 6):
        r.fill("#6a675f", r.box(0, y, r.mw, y + 0.1))
    for x in (-1.0, 1.0):                                                        # the safety lines by the presses
        r.fill("#d8b23a", r.box(4 + x * 3.0 - W - 0.1, 3 - N, 4 + x * 3.0 - W + 0.1, 24 - N))
    r.fill("#b08a5a", r.box(0, SPLIT_Z - N, r.mw, S - N))                        # the lobby's boards
    for k in range(1, 40):
        r.shade(r.box(0, SPLIT_Z - N + 0.3 * k, r.mw, SPLIT_Z - N + 0.3 * k + 0.05) * (r.Y < S - N), "#4a3018", 0.4)
    for _ in range(40):
        x, z = r.rng.uniform(17, 27), r.rng.uniform(38, 60)
        r.fill("#1c1a20", r.oval(x, z, r.rng.uniform(0.12, 0.5), r.rng.uniform(0.1, 0.35), 0.1), 0.6)
    p["inwall"] = r = ot.strip(s, "inside wall", 14.0, HALL_H, 22)
    r.fill("#c9bfa8")
    r.mottle(2.0, 2.0, 0.09)
    cv.brickwork(r.cut(0, 0, 14.0, 3.0, name="dado"), DARK)
    cv.window(r, 7.0, 7.9, 7.2, 2.6, 8, 0.6, day=True, lit=False)
    for x in (0.0, 14.0):
        r.fill("#4a5056", r.box(x - 0.3, 0, x + 0.3, HALL_H))
    ot.under(r, 0.45, 2.0)
    p["office"] = r = ot.strip(s, "lobby wall", 6.0, GF, 45)
    r.fill("#d6ccb4")
    r.mottle(1.2, 1.2, 0.08)
    r.fill("#6a4a30", r.box(0, 0, 6.0, 1.2))
    for x, y in ((0.6, 2.0), (2.1, 2.3), (4.0, 1.9)):                             # framed front pages
        r.fill("#3a2a1c", r.box(x, y, x + 1.1, y + 1.5))
        r.fill("#efe9da", r.box(x + 0.08, y + 0.08, x + 1.02, y + 1.42))
        r.fill("#22222a", r.box(x + 0.16, y + 1.18, x + 0.94, y + 1.32))
        for k in range(7):
            r.fill("#7a766c", r.box(x + 0.16, y + 0.2 + 0.13 * k, x + 0.5, y + 0.25 + 0.13 * k))
        r.fill("#6a665e", r.box(x + 0.56, y + 0.5, x + 0.94, y + 1.05))
    ot.under(r, 0.45, 0.9)
    p["ceiling"] = r = ot.strip(s, "hall ceiling", 12.0, 12.0, 30)
    r.fill("#8c867a")
    r.mottle(2.0, 2.0, 0.08)
    for k in range(4):
        r.fill("#41474e", r.box(0, 3 * k, 12, 3 * k + 0.35))
    for x in (3.0, 9.0):
        r.light(r.oval(x, 6.0, 1.6, 1.6, 1.3), "#fff0c0", 0.55)
        r.fill("#fff6d4", r.box(x - 0.6, 5.8, x + 0.6, 6.2))
    p["press"] = r = ot.block(s, "press side", 3.4, 3.1, 80)
    r.fill("#3f6b52")
    r.mottle(0.5, 0.5, 0.12)
    r.raised(0.1, 0.1, 3.3, 3.0, 0.07)
    r.fill("#1c2420", r.box(0.35, 1.2, 3.05, 2.35))
    for k in range(3):                                                           # rollers and the web running through
        r.fill("#b8bcc0", r.oval(0.9 + 0.8 * k, 1.75, 0.32, 0.32))
        r.fill("#54585e", r.oval(0.9 + 0.8 * k, 1.75, 0.09, 0.09))
    r.fill("#efe9da", r.box(0.35, 2.02, 3.05, 2.12))
    r.fill("#c8503c", r.oval(0.5, 0.8, 0.09, 0.09))
    r.fill("#d8b23a", r.oval(0.8, 0.8, 0.09, 0.09))
    for k in range(6):
        r.shade(r.box(1.6, 0.35 + 0.11 * k, 3.0, 0.4 + 0.11 * k), "#101814", 0.7)
    r.drip(2.4, 1.2, 0.8, 0.14, "#101018", 0.6)
    p["paper"] = r = ot.strip(s, "newsprint", 5.4, 1.75, 60)
    r.fill("#e6dfcc")
    r.mottle(0.3, 1.5, 0.09)
    for y in (0.1, 1.55):
        r.fill("#a8865a", r.box(0, y, 5.4, y + 0.1))
    p["rollend"] = r = ot.block(s, "roll end", 1.7, 1.7, 50)
    r.fill("#ddd5c0")
    for k in range(8):
        r.shade(r.oval(0.85, 0.85, 0.84 - 0.09 * k, 0.84 - 0.09 * k) * (1 - r.oval(0.85, 0.85, 0.81 - 0.09 * k, 0.81 - 0.09 * k)), "#8a7a58", 0.5)
    r.fill("#8a6a40", r.oval(0.85, 0.85, 0.18, 0.18))
    r.fill("#2a1c10", r.oval(0.85, 0.85, 0.08, 0.08))
    p["counter"] = r = ot.block(s, "counter", 8.2, 1.04, 45)
    r.fill("#6a4a30")
    r.mottle(0.1, 0.8, 0.14)
    for k in range(8):
        r.raised(0.14 + k, 0.14, 0.9 + k, 0.88, 0.05, sunk=True)
    p["papers"] = r = ot.block(s, "bundles", 1.0, 0.5, 60)
    r.fill("#ddd6c4")
    for k in range(9):
        r.shade(r.box(0, 0.055 * k, 1.0, 0.055 * k + 0.012), "#6a6454", 0.6)
    r.fill("#8a5a30", r.box(0.46, 0, 0.53, 0.5))
    return p


def outside(t, p, far):
    t.wall("south", S, W, E, 0, GF, p["front"], [] if far else OPEN, Y0=0)
    t.face("south", W, E, GF, OFF_H, S, p["front"], Y0=0, ground=False)
    for way, x in (("west", W), ("east", E)):
        t.face(way, SPLIT_Z, S, 0, OFF_H, x, p["hall"])
        t.face(way, N, SPLIT_Z, 0, HALL_H, x, p["hall"], N if way == "west" else None, None if way == "west" else SPLIT_Z)
    t.face("north", W, E, 0, HALL_H, N, p["rear"], whole=True)
    t.flat_up(W, E, SPLIT_Z, S, OFF_H + 0.32, p["roof"], whole=True)
    t.flat_up(W, E, N, SPLIT_Z, HALL_H + 0.36, p["roof"], whole=True)
    t.face("south", W, E, OFF_H + 0.32, HALL_H + 0.36, SPLIT_Z, p["steel"], whole=True, ground=False)
    t.box((0, OFF_H + 0.45, S - 0.24), (E - W + 0.3, 0.55, 0.56), p["lime"], sides="SNEWU")
    t.face("south", -11.0, 11.0, 4.52, 5.68, S + 0.23, p["name"], whole=True, ground=False)
    t.box((0, HALL_H + 1.21, HZ), (16.0, 1.7, 42.0), p["monitor"], sides="SNEWU", per={"U": p["roof"]})
    if far:
        return
    cv.reveals(t, "south", S, T, OPEN, p["lime"])
    for x0, x1 in ((-12.1, -9.9), (-3.0, 11.0)):
        t.flat_up(x0, x1, S - T, S, FY + 0.03 if x0 < -5 else 0.75, p["lime"], whole=True)
    t.box((4.0, 0.68, S + 0.08), (14.4, 0.18, 0.26), p["lime"], sides="SEWUD")
    for x in (-3.0, 0.5, 4.0, 7.5, 11.0):                                          # the viewing window's mullions
        cv.post(t, x, S - T / 2, 0.75, 3.95, 0.12, p["steel"])
    t.box((4.0, 2.9, S - T / 2), (14.0, 0.1, 0.1), p["steel"], sides="SNUD")
    xs = (-3.0, 0.5, 4.0, 7.5, 11.0)
    cv.see_through([(a, b, 0.75, 3.95, S - T / 2 - 0.02) for a, b in zip(xs, xs[1:])])
    for c, size in (((0.0, 3.95, N - 0.8), (5.2, 0.22, 1.6)), ((W - 0.8, 3.95, -24.0), (1.6, 0.22, 4.8))):
        t.box(c, size, p["steel"], sides="SNEWUD")
    t.face("west", -25.9, -22.1, 0.08, 3.68, W - 0.19, p["roller"], whole=True)


def inside(t, p):
    a, b, c, d = W + T, E - T, N + T, S - T
    t.flat_up(W, E, N, S, FY + 0.04, p["floor"], whole=True)
    for way, x in (("east", a), ("west", b)):
        t.face(way, c, SPLIT_Z, FY, HALL_H, x, p["inwall"])
        t.face(way, SPLIT_Z, d, FY, GF, x, p["office"])
    t.face("south", a, b, FY, HALL_H, c, p["inwall"])
    t.wall("north", d, a, b, FY, GF, p["office"], OPEN)
    t.face("north", a, b, GF, HALL_H, SPLIT_Z, p["inwall"], Y0=FY, ground=False)
    t.flat_up(a, b, SPLIT_Z, d, GF, p["office"], down=True, whole=True)
    t.flat_up(a, b, c, SPLIT_Z, HALL_H - 0.02, p["ceiling"], down=True)
    t.box((-9.98, FY + 1.25, S - T - 0.56), (0.08, 2.46, 1.06), p["counter"], sides="EWSNU")
    t.box((-11.0, FY + 0.52, 30.5), (8.2, 1.04, 0.9), p["counter"], sides="SNEWU", per={"E": p["steel"], "W": p["steel"]})
    for x, n in ((-13.6, 3), (-12.3, 2), (-8.4, 4)):
        t.box((x, FY + 1.04 + 0.08 * n, 30.5), (0.8, 0.16 * n, 0.6), p["papers"], sides="SNEWU")
    for z in (21.5, 16.0, 10.5, 5.0):
        t.box((4.0, FY + 1.55, z), (3.4, 3.1, 3.2), p["press"], sides="SNEWU", per={"U": p["steel"]})
        t.box((4.0, FY + 3.25, z), (2.6, 0.5, 2.4), p["steel"], sides="SNEWU")
        sh.round_wall(t, p["paper"], 8.6, z, 0.85, FY, FY + 1.75, 10)
        sh.cap(t, p["rollend"], 8.6, z, 0.85, FY + 1.75, 10)
    for z in (21.5, 16.0, 10.5, 5.0):                                              # the web running press to press
        if z > 5:
            t.box((4.0, FY + 3.62, z - 2.75), (1.6, 0.03, 2.3), p["paper"], sides="UD")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_newspaper", {"": {"seed": 523}}, paint, model,
         "Oxgate's newspaper office and press hall, painted: three floors of brick offices with a blank masthead, the "
         "viewing window of see-through glass (`glass_clear`), van doors, and the walkable lobby and hall with four presses and rolls.")
