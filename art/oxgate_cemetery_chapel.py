"""Oxgate: the cemetery's chapel, painted (`oxgate_cemetery_chapel`).

    python3 art/build.py oxgate_cemetery_chapel

A small chapel of 1894 in rock-faced limestone with russet brick round its windows: a nave of 9.8 x 16.2 m under a
steep slate roof, a bell turret on one corner with a copper cap and a bell to toll, a timber porch to wait under,
and a low wing for flowers and ashes with a door of its own to the graves. The nave is open to its boards.

Roofs, turret, bell, buttresses, porch and pews are shapes. Stone, brick rings, leaded glass, the rose, the niches'
bronze doors and the notice are paint.

Game axes (x east, y up, z south), front to the south, zero at the ground floor.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_painter_civic import Civic, inner_window, old, outer_window

NAME = "oxgate_cemetery_chapel"
X0, X1, XE, Z0, Z1 = -5.6, 4.2, 7.5, -8.6, 7.6                  # the nave, the wing's east side
EZ0, EZ1 = -6.2, 1.8                                            # the wing
TX0, TX1, TZ0, TZ1, TY = 1.85, 4.65, 5.05, 7.85, 6.36           # the turret's shaft
T, RX, PITCH, TOP = 0.30, -0.7, 0.582, 7.65


def roof(x):
    return TOP - PITCH * abs(x - RX)


def lean(x):
    return 4.04 - 0.19 * (x - 4.16)


PLAIN = {
    "stone_": "#b5ac98", "russet": "#8c3d2e", "oak": "#6b4a2e", "pew": "#8a5f3a", "bronze": "#b88c3a", "iron": "#2a2e34", "green": "#3d6b45", "lamp": "#fff0bd", "plaster": "#e9e2d2", "reveal": "#a89f8b", "frame": "#a89f8b",
}
RING = "#97503c"


def lancet(b, w, h, px, seed, name):
    """A round-headed window: a ring of russet brick, leaded amber glass, a stone sill; from the street and from the nave."""
    out = []
    for inside in (False, True):
        s, sill = 0.17, 0.14
        r = b.piece(w + 2 * s, h + sill + s, px, name=name + (" inside" if inside else ""))
        x0, y0, x1, y1 = s, sill, s + w, sill + h
        r.fill("#e9e2d2" if inside else RING)
        if not inside:
            for y in np.arange(y0, y1 - w / 2, 0.10):
                r.shade(r.box(0, y, r.mw, y + 0.014), "#d9cdb8", 0.6)
        cx, cy, k = (x0 + x1) / 2, y1 - w / 2, w / 2
        d, up = np.hypot(r.X - cx, r.Y - cy), (r.Y > cy) * 1.0
        if not inside:
            f = (np.arctan2(r.Y - cy, r.X - cx) / math.pi * 11) % 1.0
            r.shade(up * ((f < 0.09) | (f > 0.93)), "#d9cdb8", 0.6)
        glass = np.clip(up * (d < k) + (1 - up) * r.box(x0, y0, x1, y1), 0, 1)
        cv.lights(r, x0, y0, x1, cy, 1, 1, "#4a3a2a", 0.03, (0.0,), seed, 0.7)
        cv.stained(r, x0, y0, x1, y1, max(3, int(round(w / 0.2))), max(6, int(round(h / 0.24))), within=glass)
        wide = np.clip(up * (d < k * 0.62) + (1 - up) * r.box(cx - k * 0.62, y0, cx + k * 0.62, y1), 0, 1)      # a border, and a flower in the middle
        r.fill("#6f3a2c", glass * (1 - wide) * (((r.Y / 0.24) % 2.0) < 1.0), 0.45)
        for q in range(6):
            a = q * math.pi / 3
            r.fill("#efe0b0", r.oval(cx + math.cos(a) * 0.10, y0 + h * 0.52 + math.sin(a) * 0.10, 0.06, 0.06))
        r.fill("#8c3d2e", r.oval(cx, y0 + h * 0.52, 0.05, 0.05))
        r.fill("#3a3026", np.clip((up * (np.abs(d - k) < 0.02)) + (1 - up) * (r.box(x0 - 0.02, y0, x0 + 0.02, cy) + r.box(x1 - 0.02, y0, x1 + 0.02, cy)), 0, 1))
        r.fill("#c9c0ac", r.box(0, 0.04, r.mw, sill))
        r.shade(r.box(0, 0, r.mw, 0.04), op.SOOT, 0.7)
        if inside:
            r.light(glass, "#fff0c0", 0.18)
        else:
            r.shade(glass * op.ramp(r.Y, y1 - 0.5, y1), op.NIGHT, 0.3)
        out.append(cv.Picture(r, w, h, (s, sill, s, s)))
    return tuple(out)


def paint(b):
    k = {}
    cv.strips(b, 24, {
        "stone": (3.3, 32, lambda r: (cv.rock(r, op.NEUTRAL, 0.33, 0.62), cv.runs(r, 14, r.mh, (0.4, 1.8), "#8c857c", 0.35)), "wall", "zero"),
        "base": (0.8, 30, lambda r: cv.rock(r, "#9f9682", 0.4, 0.8), "painted", "zero"),
        "lined": (4.62, 26, lambda r: cv.lined(r, "#7a5533", "#e9e2d2", 1.3, matchboard=True, rail="#5c3f27", top=None, skirting="#3f2b1b")),
        "flags": (1.6, 30, lambda r: cv.ground(r, "#9c968a", joint=0.8), "painted", "zero"), "paving": (1.5, 26, lambda r: cv.ground(r, "#8f897d", joint=1.2)),
        "slates": (3.0, 30, lambda r: cv.slate(r, "#464c56", 0.2, 0.32, moss=0.35)), "boards": (2.0, 24, lambda r: cv.boards(r, "#8a6544", 0.16)),
        "copper": (2.4, 26, lambda r: cv.seamed(r, "#5c9080", every=0.38))})
    b.windows = {}
    big = lancet(b, 1.05, 2.2, 44, 1.0, "nave window")
    small = lancet(b, 0.8, 2.0, 40, 3.0, "narrow window")
    for q in ((1.05, 2.2), (1.1, 2.5), (1.05, 2.05)):
        b.windows[q] = big
    for q in ((0.95, 2.0), (0.8, 2.0), (0.95, 2.05)):
        b.windows[q] = small
    k["slit"] = small[0].region if hasattr(small[0], "region") else small[0]
    low = lancet(b, 1.1, 1.3, 40, 5.0, "wing window")
    for q in ((1.1, 1.3), (1.15, 1.3)):
        b.windows[q] = low
    r = b.piece(1.4, 1.4, 56, name="rose")
    d, a = np.hypot(r.X - 0.7, r.Y - 0.7), np.arctan2(r.Y - 0.7, r.X - 0.7)
    r.fill("#b5ac98")
    f = (a / math.pi * 12) % 1.0
    r.shade((d > 0.52) * ((f < 0.05) | (f > 0.96)), op.STAIN, 0.7)
    r.fill("#2a2420", (d < 0.53) * 1.0)
    for i in range(8):
        q = i * math.pi / 4
        r.fill(("#e0a43a", "#c9702c")[i % 2], r.oval(0.7 + math.cos(q) * 0.33, 0.7 + math.sin(q) * 0.33, 0.125, 0.125))
        r.fill("#8c3d2e", r.oval(0.7 + math.cos(q + 0.39) * 0.45, 0.7 + math.sin(q + 0.39) * 0.45, 0.045, 0.045))
    r.fill("#efd58a", r.oval(0.7, 0.7, 0.15, 0.15))
    r.fill("#5f8f8a", r.oval(0.7, 0.7, 0.07, 0.07))
    k["rose"] = r
    r = b.piece(1.36, 0.92, 64, name="notice")
    r.fill("#5c3f27")
    r.fill("#f3efe2", r.box(0.08, 0.08, 1.28, 0.84))
    for i, (t, h, c) in enumerate((("TODAY", 0.09, "#5c3f27"), ("NOBODY", 0.16, "#26221f"), ("BELL AT NOON REGARDLESS", 0.06, "#5c3f27"))):
        r.letters(t, 0.68, (0.68, 0.42, 0.22)[i], h, c, thick=0.2, thin=0.12, gap=0.24, serif=True)
    k["notice"] = r
    r = b.piece(2.4, 0.46, 34, name="pew")
    r.fill("#2a1c12")
    r.fill("#8a5f3a", r.box(0, 0.36, 2.4, 0.46) + r.box(0, 0, 0.12, 0.46) + r.box(2.28, 0, 2.4, 0.46))
    k["pew"] = r
    r = b.piece(2.4, 1.0, 34, name="pew back")
    r.fill("#8a5f3a")
    r.mottle(1.2, 0.15, 0.1)
    for i in range(4):
        r.raised(0.06 + 0.575 * i, 0.1, 0.60 + 0.575 * i, 0.82, 0.03)
    r.fill("#6b4a2e", r.box(0, 0.88, 2.4, 1.0))
    r.light(r.box(0, 0.97, 2.4, 1.0), "#ffffff", 0.3)
    k["back"] = r
    r = b.piece(2.6, 1.95, 40, name="niches")                                     # bronze doors, a name on each, a flower on some
    r.fill("#c9c0ac")
    for i in range(6):
        for j in range(5):
            x, y = 0.05 + 0.42 * i, 0.05 + 0.375 * j
            r.fill(op.mix("#b88c3a", "#7a5a2c", float(r.rng.random()) * 0.6), r.box(x, y, x + 0.4, y + 0.35))
            r.raised(x, y, x + 0.4, y + 0.35, 0.02)
            for h, w in ((0.21, 0.13), (0.15, 0.09)):
                r.fill("#f0dfae", r.box(x + 0.2 - w, y + h, x + 0.2 + w, y + h + 0.025))
            if r.rng.random() < 0.22:
                r.fill("#3d6b45", r.line(x + 0.33, y + 0.02, x + 0.31, y + 0.16, 0.012))
                r.fill(("#c0432e", "#f3efe2", "#d9a0b0")[int(r.rng.integers(3))], r.oval(x + 0.31, y + 0.17, 0.035, 0.035))
    k["niches"] = r
    r = b.piece(0.96, 1.16, 40, name="lectern")
    r.fill("#6b4a2e")
    r.raised(0.08, 0.1, 0.88, 1.0, 0.04)
    r.fill("#b88c3a", r.box(0.44, 0.35, 0.52, 0.85) + r.box(0.32, 0.62, 0.64, 0.69))
    k["lectern"] = r

    b.doors = {}
    for key, c, n in (("door", "#6b4a2e", "chapel door"), ("garden", "#3d5a45", "garden door")):
        r = b.piece(1.0, 2.4, 38, name=n)
        cv.boards(r, c, 0.166, upright=True)
        for y in (0.45, 1.85):
            r.fill("#1f2226", r.box(0, y, 0.8, y + 0.07) + r.oval(0.8, y + 0.035, 0.07, 0.07))
        r.fill("#1f2226", r.oval(0.88, 1.1, 0.045, 0.045))
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "russet", "stone_", "oak"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1280, seed=1894), [cv.gabled(X0 + 0.1, X1 - 0.1, Z0 + 0.1, Z1 - 0.1, roof(X0 + 0.1), TOP, "z", RX, 0.1), (X1 - 0.15, XE - 0.1, 0.0, 3.17, EZ0 + 0.1, EZ1 - 0.1)], px=38)
    k = paint(b)
    m = b.m
    fz, bz, wx, ex = Z1 - T / 2, Z0 + T / 2, X0 + T / 2, X1 - T / 2

    # --- the ground ---
    b.pad(X0, X1, Z0, Z1, "flags")
    b.pad(X1, XE, EZ0, EZ1, "flags")
    b.skirt(X0, X1, Z0, Z1, "base", out=0.03)
    b.skirt(X1, XE, EZ0, EZ1, "base", sides="nse", out=0.03)
    b.pad(-7.3, -0.28, Z1, 9.92, "paving", edge="base")
    b.pad(4.45, 7.25, EZ0 - 1.3, EZ0, "paving", edge="paving")

    # --- the nave ---
    up = lambda x: roof(x) - 0.1
    main = (-2.1, 1.8, 0.0, 2.55)
    g = [(-4.35, 0.95, 1.15, 3.15)]
    old.wall(b, "x", fz, X0, TX0, [(X0, up(X0)), (RX, up(RX)), (TX0, up(TX0))], "stone", [main] + g, line="lined", out=1, glazed=g, t=T)
    g = [(-2.15, 0.8, 1.45, 3.45), (-0.7, 1.1, 1.35, 3.85), (0.75, 0.8, 1.45, 3.45)]
    old.wall(b, "x", bz, X0, X1, [(X0, up(X0)), (RX, up(RX)), (X1, up(X1))], "stone", g, line="lined", out=-1, glazed=g, t=T)
    g = [(z, 1.05, 1.15, 3.35) for z in (-5.6, -2.2, 1.2, 4.5)]
    old.wall(b, "z", wx, Z0, Z1, up(X0), "stone", g, line="lined", out=-1, glazed=g, t=T)
    g = [(-7.1, 0.95, 1.25, 3.3)]
    old.wall(b, "z", ex, Z0, EZ0, up(X1), "stone", g, line="lined", out=1, glazed=g, t=T)
    way = (-2.1, 1.35, 0.0, 2.3)
    old.wall(b, "z", ex, EZ0, EZ1, 3.15, "lined", [way], line="lined", out=1, t=T, base=0.04)
    old.wall(b, "z", ex, EZ0, EZ1, up(X1), "stone", [], bottom=3.15, line="lined", out=1, t=T)
    g = [(3.35, 1.05, 1.25, 3.3)]
    old.wall(b, "z", ex, EZ1, TZ0, up(X1), "stone", g, line="lined", out=1, glazed=g, t=T)
    for z in (-7.3, -3.9, -0.5, 2.9, 6.2):
        b.hit((X0 - 0.16, 1.8, z), (0.34, 3.6, 0.44))
        b.block((X0 - 0.17, 1.6, z), (0.34, 3.2, 0.44), "stone", sides="nsw")
        b.poly([(X0 - 0.34, 3.2, z + 0.22), (X0 - 0.34, 3.2, z - 0.22), (X0, 3.75, z - 0.22), (X0, 3.75, z + 0.22)], "stone_", look=(-1, 1, 0))
        for s in (-1, 1):
            b.poly([(X0 - 0.34, 3.2, z + s * 0.22), (X0, 3.2, z + s * 0.22), (X0, 3.75, z + s * 0.22)], "stone_", look=(0, 0, s))
    for x in (-4.4, 2.95):
        b.block((x, 1.75, Z0 - 0.18), (0.48, 3.5, 0.36), "stone", solid=True, sides="new")
        b.rect("u", x - 0.24, x + 0.24, Z0 - 0.36, Z0, 3.5, "stone_")
    b.disc("s", (-0.95, 5.65, Z1 + 0.04), 0.7, None, 12, uv=k["rose"])

    # --- the slates: the west side whole, the east side cut round the turret ---
    za, zb = 7.93, -8.93
    xw, xe = -5.94, 4.54
    s = dict(under="boards", edge="oak", thick=0.2)
    b.slope([(xw, roof(xw), zb), (xw, roof(xw), za), (RX, TOP, za), (RX, TOP, zb)], "slates", edges=(0, 1, 3), **s)
    b.slope([(RX, TOP, zb), (RX, TOP, za), (TX0, roof(TX0), za), (TX0, roof(TX0), zb)], "slates", edges=(1, 3), **s)
    b.slope([(TX0, roof(TX0), zb), (TX0, roof(TX0), TZ0), (xe, roof(xe), TZ0), (xe, roof(xe), zb)], "slates", edges=(2, 3), **s)

    # --- the turret ---
    tx, tz = (TX0 + TX1) / 2, (TZ0 + TZ1) / 2
    b.hit((tx, TY / 2, tz), (TX1 - TX0, TY, TZ1 - TZ0))
    b.rect("s", TX0, TX1, 0.0, TY, TZ1, "stone")
    b.rect("e", TZ0, TZ1, 0.0, TY, TX1, "stone")
    b.rect("n", X1, TX1, 0.0, roof(xe), TZ0, "stone")
    b.poly([(TX0, roof(TX0) - 0.2, TZ0), (xe, roof(xe) - 0.2, TZ0), (TX1, roof(xe) - 0.2, TZ0), (TX1, TY, TZ0), (TX0, TY, TZ0)], "stone", look=(0, 0, -1))
    b.rect("w", Z1, TZ1, 0.0, TY, TX0, "stone")
    b.rect("w", TZ0, Z1, roof(TX0) - 0.2, TY, TX0, "stone")
    b.rect("w", TZ0, Z1 - T, 0.04, 4.6, TX0, "lined", base=0.04)
    b.rect("w", TZ0, Z1 - T, 4.6, roof(TX0) - 0.2, TX0, "plaster")
    b.rect("n", TX0, X1 - T, 0.04, 4.6, TZ0, "lined", base=0.04)
    b.poly([(TX0, 4.6, TZ0), (X1 - T, 4.6, TZ0), (X1 - T, roof(X1 - T) - 0.2, TZ0), (TX0, roof(TX0) - 0.2, TZ0)], "plaster", look=(0, 0, -1))
    b.rect("s", TX0, TX1, 4.46, 4.64, TZ1 + 0.03, "russet")
    b.rect("e", TZ0, TZ1, 4.46, 4.64, TX1 + 0.03, "russet")
    b.show("s", tx - 0.4, tx + 0.4, 1.5, 3.6, TZ1 + 0.03, k["slit"])
    b.show("e", tz - 0.4, tz + 0.4, 1.5, 3.6, TX1 + 0.03, k["slit"])
    b.block((tx, 6.45, tz), (2.96, 0.18, 2.96), "stone_", solid=True, sides="nsewud")
    for dx in (-1.12, 1.12):
        for dz in (-1.12, 1.12):
            b.post(tx + dx, tz + dz, 6.54, 7.95, 0.46, "stone")
    b.block((tx, 7.85, tz), (2.0, 0.14, 0.16), "oak", sides="nsd")
    b.turned(tx, tz, [(6.95, 0.42), (7.1, 0.32), (7.5, 0.24), (7.7, 0.08)], ("bronze", "bronze", "bronze"), n=8)
    c = [(tx - 1.55, 7.93, tz + 1.55), (tx + 1.55, 7.93, tz + 1.55), (tx + 1.55, 7.93, tz - 1.55), (tx - 1.55, 7.93, tz - 1.55)]
    tip = (tx, 9.75, tz)
    for i, look in enumerate(((0, 0.5, 1), (1, 0.5, 0), (0, 0.5, -1), (-1, 0.5, 0))):
        b.poly([c[i], c[(i + 1) % 4], tip], "copper", look=look)
    b.rect("d", tx - 1.55, tx + 1.55, tz - 1.55, tz + 1.55, 7.93, "oak")
    b.loft(c, [(tx + s_ * 0.08, 9.6, tz + q * 0.08) for s_, q in ((-1, 1), (1, 1), (1, -1), (-1, -1))], solid=True, seen=False)
    b.block((tx, 9.9, tz), (0.07, 0.5, 0.07), "bronze", sides="nsewu")

    # --- the porch ---
    old.door(b, "x", fz, 1, main, m, leaves=2, t=T)
    for x in (-7.02, -4.05, -0.58):
        b.block((x, 0.42, 9.64), (0.52, 0.76, 0.52), "stone_", solid=True, sides="nsewu")
        b.post(x, 9.64, 0.8, 2.86, 0.22, "oak")
        b.bar((x, 2.2, 9.6), (x, 2.95, 8.95), 0.12, 0.12, "oak")
    b.block((-3.8, 2.94, 9.64), (6.92, 0.18, 0.24), "oak", solid=True, sides="nsewd")
    b.slope([(-7.46, 3.68, Z1 - 0.02), (-7.46, 3.1, 10.08), (-0.16, 3.1, 10.08), (-0.16, 3.68, Z1 - 0.02)], "slates", under="boards", edge="oak", thick=0.14, edges=(0, 1, 2))
    b.block((-5.75, 1.56, 9.64), (1.36, 0.92, 0.1), "oak", solid=True, pics={"s": k["notice"]}, sides="nsewud")
    for x in (-6.25, -5.25):
        b.bar((x, 0.0, 9.64), (x, 1.1, 9.64), 0.08, 0.08, "oak")

    # --- the wing ---
    a = lambda x: lean(x) - 0.08
    g = [(5.85, 1.1, 1.05, 2.35)]
    old.wall(b, "x", EZ1 - T / 2, X1, XE, [(X1, a(X1)), (XE, a(XE))], "stone", g, line="lined", out=1, glazed=g, t=T)
    back = (5.85, 1.25, 0.0, 2.22)
    old.wall(b, "x", EZ0 + T / 2, X1, XE, [(X1, a(X1)), (XE, a(XE))], "stone", [back], line="lined", out=-1, t=T)
    g = [(z, 1.15, 1.05, 2.35) for z in (-3.6, -0.4)]
    old.wall(b, "z", XE - T / 2, EZ0, EZ1, a(XE), "stone", g, line="lined", out=1, glazed=g, t=T)
    old.door(b, "x", EZ0 + T / 2, -1, back, m, leaf="garden", t=T)
    b.slope([(X1 - 0.02, lean(X1), EZ1 + 0.22), (XE + 0.24, lean(XE + 0.24), EZ1 + 0.22), (XE + 0.24, lean(XE + 0.24), EZ0 - 0.22), (X1 - 0.02, lean(X1), EZ0 - 0.22)], "slates", under="oak", edge="oak", thick=0.14, edges=(0, 1, 2))
    b.rect("d", X1, XE - T, EZ0 + T, EZ1 - T, 3.12, "plaster")
    b.show("e", -5.6, -3.0, 0.75, 2.7, X1 + 0.04, k["niches"])
    b.show("e", -1.2, 1.4, 0.75, 2.7, X1 + 0.04, k["niches"])
    b.block((4.85, 0.44, EZ0 - 0.56), (0.76, 0.82, 0.62), "stone_", solid=True, sides="nsewu")
    b.rect("u", 4.57, 5.13, EZ0 - 0.77, EZ0 - 0.35, 0.87, "iron")
    b.block((4.85, 1.0, EZ0 - 0.2), (0.1, 0.4, 0.1), "bronze", sides="new")

    # --- the nave's furniture ---
    def pew(x, w, z):
        u = w / 2.4
        b.block((x, 0.27, z), (w, 0.46, 0.44), "pew", solid=True, pics={"n": k["pew"].uv(2.4 - w, 0, 2.4, 0.46)}, sides="newu")
        b.block((x, 0.56, z + 0.24), (w, 1.04, 0.07), "oak", solid=True, pics={"s": k["back"].uv(0, 0, w, 1.0), "n": k["back"].uv(0, 0, w, 1.0)}, sides="nsewu")
    for z in (-3.6, -1.5, 0.6, 2.7):
        pew(-4.15, 1.75, z)
    for z in (-4.3, 0.6, 2.7):
        pew(0.85, 2.4, z)
    b.block((-0.7, 0.09, -6.95), (6.4, 0.1, 2.4), "stone_", solid=True, sides="sewu")
    b.block((-0.7, 0.72, -6.6), (0.96, 1.16, 0.6), "oak", solid=True, pics={"s": k["lectern"]}, sides="nsewu")
    for x in (-2.45, 1.05):
        b.block((x, 0.6, -7.25), (0.38, 0.92, 0.38), "stone_", solid=True, sides="nsewu")
        b.turned(x, -7.25, [(1.06, 0.14), (1.22, 0.30), (1.42, 0.10)], ("green", "green"), n=7)
    for z in (-4.8, -0.8, 3.2):
        b.turned(-1.6, z, [(3.3, 0.08), (3.45, 0.2), (3.62, 0.08)], ("lamp", "lamp"), n=6)
        b.block((-1.6, (3.6 + roof(-1.6) - 0.2) / 2, z), (0.03, roof(-1.6) - 3.8, 0.03), "bronze", sides="nsew")

    notes = ("Oxgate's cemetery chapel, 1894: 15.2 x 19 m, a ridge of 7.7 m, a bell turret to 10.1 m. A step-free double door 1.8 x "
             "2.55 m under a timber porch, a nave of seven pews, a wing of niches with a door to the graves. One image, 1024 across, "
             "painted by the script; the limestone is the role `wall`, for the game to tint. The rooms are a part of their own, "
             "`inside`.")

    def far(f):
        for z, s_ in ((Z1, 1), (Z0, -1)):
            f.poly([(X0, 0, z), (X1, 0, z), (X1, roof(X1), z), (RX, TOP, z), (X0, roof(X0), z)], (0, 0, s_), proud=0.4)
        f.poly([(X0, 0, Z0), (X0, 0, Z1), (X0, roof(X0), Z1), (X0, roof(X0), Z0)], (-1, 0, 0), proud=0.5)
        f.poly([(X1, 0, Z0), (X1, 0, TZ0), (X1, roof(X1), TZ0), (X1, roof(X1), Z0)], (1, 0, 0), proud=0.4)
        f.ridge(xw, xe, zb, za - 0.1, roof(xw), TOP, along="z", ends="")
        f.box(TX0, TX1, 0, 6.54, TZ0, TZ1, "nsewu", proud=0.2, deep=0.2)
        for w, p in (("s", tz + 1.35), ("n", tz - 1.35)):
            for x in (tx - 1.12, tx + 1.12):
                f.poly([(x - 0.23, 6.54, p), (x + 0.23, 6.54, p), (x + 0.23, 7.93, p), (x - 0.23, 7.93, p)], (0, 0, 1 if w == "s" else -1), proud=0.2, deep=0.1)
        for w, p in (("e", tx + 1.35), ("w", tx - 1.35)):
            for z in (tz - 1.12, tz + 1.12):
                f.poly([(p, 6.54, z - 0.23), (p, 6.54, z + 0.23), (p, 7.93, z + 0.23), (p, 7.93, z - 0.23)], (1 if w == "e" else -1, 0, 0), proud=0.2, deep=0.1)
        for i, look in enumerate(((0, 0.5, 1), (1, 0.5, 0), (0, 0.5, -1), (-1, 0.5, 0))):
            f.poly([c[i], c[(i + 1) % 4], tip], look, proud=0.3, deep=0.2)
        f.poly([(-7.46, 3.68, Z1), (-7.46, 3.1, 10.08), (-0.16, 3.1, 10.08), (-0.16, 3.68, Z1)], (0, 1, 0), proud=0.3, deep=0.1)
        for x in (-7.02, -4.05, -0.58):
            f.poly([(x - 0.18, 0, 9.76), (x + 0.18, 0, 9.76), (x + 0.12, 3.0, 9.76), (x - 0.12, 3.0, 9.76)], (0, 0, 1), proud=0.3, deep=0.2)
        f.box(X1, XE, 0, a(XE), EZ0, EZ1, "nse", proud=0.3)
        for z, s_ in ((EZ1, 1), (EZ0, -1)):
            f.poly([(X1, a(XE), z), (XE, a(XE), z), (X1, a(X1), z)], (0, 0, s_), proud=0.3)
        f.poly([(X1, lean(X1), EZ1 + 0.2), (XE + 0.24, lean(XE + 0.24), EZ1 + 0.2), (XE + 0.24, lean(XE + 0.24), EZ0 - 0.2), (X1, lean(X1), EZ0 - 0.2)], (0, 1, 0), proud=0.3, deep=0.1)
    b.finish(notes, tints={"wall": "#cdc4b0"}, shots=(("front", 38, 12, 0.8), ("back", 225, 17, 0.8)), middle=(0.0, 4.2, 0.0), far=far,
             eyes=((-1.5, 1.7, 19.0, 0), (-2.1, 1.7, 12.5, 0), (-2.1, 1.7, 6.6, 350), (-0.7, 1.9, -7.8, 170), (5.2, 1.7, 1.0, 190), (5.9, 1.7, -5.4, 215), (-12.0, 1.7, 0.0, 90), (6.0, 1.7, -12.0, 180)))


if __name__ == "__main__":
    build()
