"""Oxgate south side: the south side church (`oxgate_south_church`), 1851, and its graveyard.

The oldest church in the town, built of stones the farmers were glad to be rid of. No tower:
the front gable carries on up as a bellcote with one bell. The roof sweeps down low on the
east, over the aisle they added when the canal brought more people, and the door is at the
corner because the graves already had the middle. The graves lie a few degrees off the
church and the street: they were here before either. Nobody new goes in.

Everything flat is painted into one image (art/lib/oxgate_paint.py): the stones, the coloured
windows, the shingles, the carpet and the light on it, the moss on the graves.

Game axes (x east, y up, z south), front +Z, zero in the middle of the lot (24 x 32 m).

    python3 build.py oxgate_south_church      (run from the art folder)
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
from oc_game import Build, bl
from oxgate_mill_church_hall import T, door, footing, loft, pad, rail, sheet, wall
from oxgate_paint import Skin

NAME = "oxgate_south_church"
COLOURS = {
    "stone": ("#8b8171", 0.95),       # field stone, brown and grey
    "trim": ("#cfc6b0", 0.85),        # cut stone: the bellcote's cap, the graves
    "roof": ("#4a4540", 0.95),
    "wood": ("#6b4a30", 0.75),        # doors, pews, posts, the porch
    "plaster": ("#e4dcc8", 0.9),
    "glass": ("#5b7f8c", 0.25),
    "iron": ("#2e2f30", 0.6),
    "carpet": ("#74302f", 0.95),
    "cedar": ("#3f5a3a", 0.95),
    "grave": ("#b9b2a0", 0.9), "grave_b": ("#8f8672", 0.9),
    "sign_panel": ("#efe8d6", 0.5),
}

W, M, E, N, S = -10.6, -2.4, 0.8, -12.4, 5.0     # west wall, arcade, aisle wall, back, front
RX, RIDGE, EAVE, LOW = -6.5, 9.4, 3.9, 2.7
PROFILE = [(W, EAVE), (RX, RIDGE), (M, EAVE), (E, LOW)]


GLASS = ("#b8473a", "#d8a53c", "#3f6fa0", "#5e9460", "#d9cfa8")
# the pointed windows of each wall: (middle, width, sill, point)
FRONT_W = ((-5.0, 1.5, 1.5, 5.6), (-0.7, 0.8, 0.9, 2.5))
BACK_W = ((-7.3, 0.9, 1.9, 5.2), (-5.7, 0.9, 1.9, 6.2))
WEST_W = tuple((z, 0.8, 1.2, 3.3) for z in (2.6, -0.6, -3.8, -10.4))
EAST_W = tuple((z, 0.7, 0.85, 2.15) for z in (2.4, -1.6, -4.4))


def stones(p):
    p.rubble(0.42, ("#8d8371", "#75705f", "#9a8c74", "#6b6a66", "#87705c"), "#b3a88f")
    p.shade(p.noise(2.5) - 0.5, 1.3)


def outside(windows, damp=0.0):
    def paint(p):
        stones(p)
        for k in (p.u0, p.u1 - 0.45):                      # squared stones at the corners
            q = (p.U >= k) & (p.U < k + 0.45)
            p.lay(q, "#b0a58d", 0.55)
            p.shade(q & ((p.Y % 0.5) < 0.05), 0.6)
        p.grime(0.0, 1.0, 0.5, "#38402a" if damp else "#3a3428")
        if damp:
            p.lay(p.noise(1.8) * (p.Y < 1.9) > 1 - damp, "#56683a", 0.45)          # moss on the north side
        for u, w, s, h in windows:
            p.lancet(u, w, s, h, "#c9bfa7", GLASS)
            p.rect(u - w / 2 - 0.3, u + w / 2 + 0.3, s - 0.34, s - 0.2, "#c9bfa7")
            p.streak(u - w / 2, s - 0.34, 0.9)
            p.streak(u + w / 2, s - 0.34, 0.7)
    return paint


def inside(windows):
    def paint(p):
        p.fill("#ded4be", 0.10, 2.0)
        p.stains("#b9a987", 0.3)
        p.rect(p.u0, p.u1, 0.0, 1.05, "#7a5638")
        k = (p.Y < 1.05) & ((p.U % 0.16) < 0.03)
        p.shade(k, 0.7)
        p.rect(p.u0, p.u1, 1.02, 1.1, "#5b3f29")
        p.rect(p.u0, p.u1, 0.0, 0.14, "#4a3322")
        for u, w, s, h in windows:
            if s < 1.2:                                     # the panelling stops for a low window
                p.rect(u - w / 2 - 0.3, u + w / 2 + 0.3, s - 0.3, 1.2, "#ded4be")
            p.lancet(u, w, s, h, "#efe7d3", GLASS, inner=True)
        p.shade(p.Y > 0, 1.0)
    return paint


def nave_floor(p):
    """Boards, the carpet with its worn middle, and the colours the west windows throw."""
    p.fill("#7d5837", 0.12)
    p.boards(0.18, upright=True)
    z = -p.Y
    run = (np.abs(p.U + 8.9) < 0.55) & (z < 5.0) & (z > -8.1)
    p.lay(run, "#7c2f31")
    p.lay(run & (np.abs(np.abs(p.U + 8.9) - 0.45) < 0.04), "#c79a4b")
    p.lay(run & (np.abs(p.U + 8.9) < 0.3), "#99605a", 0.35)
    for k, (zw, w, s, h) in enumerate(WEST_W[:3]):
        for i in range(3):
            p.poly([(-7.0 + i * 0.55, -zw - 0.4 + i * 0.2), (-6.5 + i * 0.55, -zw - 0.2 + i * 0.2), (-6.5 + i * 0.55, -zw + 0.5 + i * 0.2), (-7.0 + i * 0.55, -zw + 0.3 + i * 0.2)], GLASS[(i + k) % 4], 0.22)
    p.shade((z > 4.0) & (np.abs(p.U + 8.9) > 0.55) & (np.abs(p.U + 8.9) < 1.0), 0.8)


def shingles(p):
    p.fill("#4b4842", 0.16, 1.4)
    p.courses(0.34, 0.24, 0.2, 0.05, "#24221f")
    p.stains("#5d6440", 0.4, 1.8, 0.4)


def planks(p):
    p.fill("#6b4a30", 0.12)
    p.boards(0.2)


def lichen(p):
    """A grave: lettering nobody can read any more, lichen, a dark foot."""
    for y, w in ((0.74, 0.3), (0.64, 0.22), (0.54, 0.32), (0.44, 0.18)):
        p.rect(0.5 - w, 0.5 + w, y - 0.025, y + 0.025, "#5f5a4c", 0.5)
    p.lay(p.noise(0.22) > 0.68, "#98a063", 0.6)
    p.grime(0.0, 0.4, 0.5, "#3f4a2c")


def grave(b, x, z, w, h, m, kind="round", turn=8.0, lean=0.0, t=0.14, mat="trim"):
    """A stone at (x, z), turned about the vertical, leaning back or forward (metres at the top)."""
    a = math.radians(turn)
    k = w / 2
    pts = {"round": [(-k, -0.3), (k, -0.3), (k, h * 0.8), (k * 0.5, h), (-k * 0.5, h), (-k, h * 0.8)],
           "square": [(-k, -0.3), (k, -0.3), (k, h), (-k, h)],
           "point": [(-k, -0.3), (k, -0.3), (k, h * 0.72), (0.0, h), (-k, h * 0.72)],
           "broken": [(-k, -0.3), (k, -0.3), (k, h * 0.45), (k * 0.2, h * 0.7), (-k, h)]}[kind]

    def at(u, y, d):
        d += lean * max(y, 0.0) / h
        return (x + u * math.cos(a) + d * math.sin(a), y, z - u * math.sin(a) + d * math.cos(a))
    loft(b, [at(u, y, -t / 2) for u, y in pts], [at(u, y, t / 2) for u, y in pts], m[mat], solid=True)


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["stone"]

    pad(b, W, E, N, S, m["wood"])
    pad(b, E, 5.2, N, -7.4, m["wood"])
    footing(b, W, E, N, S, m["stone"], out=0.12)
    footing(b, E, 5.2, N, -7.4, m["stone"], out=0.12)
    b.slab([(-10.4, S), (-7.4, S), (-7.4, 10.2), (-5.4, 16.0), (-7.6, 16.0), (-10.4, 10.6)], -0.3, 0.04, m["stone"], solid=True)

    # --- the walls ---
    dg = (-8.9, 1.7, 0.0, 2.5)
    wall(b, "x", S - T / 2, W, E, PROFILE, m["stone"], [dg], line=m["plaster"], out=1)
    wall(b, "x", N + T / 2, W, E, PROFILE, m["stone"], line=m["plaster"], out=-1)
    wall(b, "z", W + T / 2, N, S, EAVE, m["stone"], line=m["plaster"], out=-1)
    vest = (-9.8, 1.1, 0.0, 2.15)
    wall(b, "z", E - T / 2, N, S, LOW, m["stone"], [vest], line=m["plaster"], out=1)
    door(b, "x", S - T / 2, 1, dg, m, leaves=2, leaf="wood", frame="wood", light=False)
    for z in (4.6, -5.4):                                                       # two buttresses, where the wall leaned
        loft(b, [(W + 0.05, -0.4, z - 0.35), (W - 0.75, -0.4, z - 0.35), (W - 0.75, 1.4, z - 0.35), (W + 0.05, 3.3, z - 0.35)],
             [(W + 0.05, -0.4, z + 0.35), (W - 0.75, -0.4, z + 0.35), (W - 0.75, 1.4, z + 0.35), (W + 0.05, 3.3, z + 0.35)], m["stone"], solid=True)

    # --- the roof: steep on the west, sweeping low on the east ---
    z0, z1 = N - 0.25, S + 0.25
    k = (RIDGE - EAVE) / (RX - W)
    roofs = []
    roofs.append(([(W - 0.4, EAVE - 0.4 * k + 0.24, z0), (W - 0.4, EAVE - 0.4 * k + 0.24, z1), (RX, RIDGE + 0.24, z1), (RX, RIDGE + 0.24, z0)], 0.26, m["roof"]))
    roofs.append(([(RX, RIDGE + 0.24, z0), (RX, RIDGE + 0.24, z1), (M, EAVE + 0.24, z1), (M, EAVE + 0.24, z0)], 0.26, m["roof"]))
    roofs.append(([(M, EAVE + 0.24, z0), (M, EAVE + 0.24, z1), (E + 0.45, LOW + 0.08, z1), (E + 0.45, LOW + 0.08, z0)], 0.26, m["roof"]))
    for args in roofs:
        sheet(b, *args, under=m["wood"])

    # --- the bellcote ---
    bz = S - 0.3
    for x, y0 in ((RX - 0.85, 7.7), (RX + 0.85, 7.7)):
        b.box((x, (y0 + 11.2) / 2, bz), (0.55, 11.2 - y0, 0.7), m["stone"], solid=True)
    b.box((RX, 9.35, bz), (1.2, 0.3, 0.7), m["trim"])
    loft(b, [(RX - 1.4, 11.2, bz - 0.45), (RX + 1.4, 11.2, bz - 0.45), (RX, 12.5, bz - 0.45)], [(RX - 1.4, 11.2, bz + 0.45), (RX + 1.4, 11.2, bz + 0.45), (RX, 12.5, bz + 0.45)], m["trim"], solid=True)
    b.box((RX, 13.0, bz), (0.12, 1.1, 0.12), m["iron"])
    b.box((RX, 13.15, bz), (0.6, 0.12, 0.1), m["iron"])
    b.seen.lathe(bl((RX, 0, bz))[:2], [(9.9, 0.46), (10.15, 0.34), (10.65, 0.26), (10.8, 0.0)], 8, m["iron"])
    b.beam((RX - 0.6, 10.85, bz), (RX + 0.6, 10.85, bz), 0.12, 0.12, m["wood"])

    # --- the porch at the corner ---
    for x in (-10.2, -7.6):
        b.box((x, 0.45, 6.3), (0.3, 0.9, 2.4), m["stone"], solid=True)
        b.box((x, 1.6, 7.35), (0.16, 1.5, 0.16), m["wood"], solid=True)
    for xa, xb in ((-10.6, -8.9), (-8.9, -7.2)):
        ya, yb = (2.2, 3.9) if xa < -9 else (3.9, 2.2)
        sheet(b, [(xa, ya, S), (xa, ya, 7.8), (xb, yb, 7.8), (xb, yb, S)], 0.16, m["roof"], under=m["wood"])
    b.box((-8.9, 2.42, 7.35), (2.8, 0.16, 0.16), m["wood"])

    # --- the vestry ---
    wall(b, "x", -7.4 - T / 2, E, 5.2, [(E, 2.6), (5.2, 2.6)], m["stone"], line=m["plaster"], out=1)
    wall(b, "x", N + T / 2, E, 5.2, 2.6, m["stone"], line=m["plaster"], out=-1)
    vd = (-8.6, 1.1, 0.0, 2.15)
    ve = [(N, 2.6), ((N - 7.4) / 2, 4.3), (-7.4, 2.6)]
    wall(b, "z", 5.2 - T / 2, N, -7.4, ve, m["stone"], [vd], line=m["plaster"], out=1)
    door(b, "z", 5.2 - T / 2, 1, vd, m, leaf="wood", frame="wood", light=False)
    zm = (N - 7.4) / 2
    for a, ya, c, yc in ((N - 0.35, 2.55, zm, 4.5), (zm, 4.5, -7.05, 2.55)):
        xa, xc = (-2.75 if y > 3 else 1.2 for y in (ya, yc))                 # the ridge runs back into the big roof
        roofs.append(([(xa, ya, a), (5.5, ya, a), (5.5, yc, c), (xc, yc, c)], 0.1, m["roof"]))
        sheet(b, *roofs[-1], under=m["wood"])
    b.box((3.4, 0.4, N + T + 0.45), (1.8, 0.8, 0.8), m["wood"], solid=True)
    b.box((1.2, 1.0, -11.6), (0.6, 2.0, 0.9), m["wood"], solid=True)

    # --- inside ---
    b.box((M, 3.75, (N + S) / 2), (0.3, 0.4, S - N - 0.6), m["wood"], solid=True)
    for z in (-8.2, -3.9, 0.6):
        b.box((M, 1.8, z), (0.26, 3.6, 0.26), m["wood"], solid=True)
        b.box((RX, 5.0, z), (6.6, 0.24, 0.24), m["wood"])
    b.box(((W + M) / 2, 0.12, -10.4), (M - W - 0.4, 0.24, 3.4), m["wood"], solid=True, faces={"top": m["carpet"]})
    loft(b, [(-9.3, 0.04, -8.1), (-9.3, 0.24, -8.7), (-9.3, 0.0, -8.7)], [(-6.9, 0.04, -8.1), (-6.9, 0.24, -8.7), (-6.9, 0.0, -8.7)], m["wood"], solid=True)
    b.box((-6.4, 0.74, -11.3), (2.2, 1.0, 0.8), m["trim"], solid=True)
    b.box((-3.6, 0.95, -9.3), (0.9, 1.4, 0.8), m["wood"], solid=True)            # the pulpit
    for i in range(8):
        z = -6.2 + 1.2 * i
        for x0, x1 in ((-7.6, -3.1), (-1.6, 0.35)):
            if x0 > -2 and i in (0, 7):
                continue                                                        # the stove; the font
            b.box(((x0 + x1) / 2, 0.24, z), (x1 - x0, 0.42, 0.42), m["wood"], solid=True)
            b.box(((x0 + x1) / 2, 0.5, z + 0.24), (x1 - x0, 0.92, 0.07), m["wood"], solid=True)
    b.box((-0.9, 0.55, -6.4), (0.7, 1.05, 0.7), m["iron"], solid=True)
    b.box((-0.9, 2.1, -6.4), (0.18, 2.3, 0.18), m["iron"])
    b.seen.lathe(bl((-0.9, 0, 2.6))[:2], [(0.0, 0.25), (0.6, 0.2), (0.75, 0.42), (1.0, 0.42)], 8, m["trim"])
    b.hit((-0.9, 0.5, 2.6), (0.7, 1.0, 0.7))
    b.box((-0.9, 0.7, -11.6), (1.7, 1.3, 0.7), m["wood"], solid=True)           # the harmonium
    b.box((-2.95, 2.1, N + T + 0.03), (0.8, 1.0, 0.05), m["sign_panel"])        # the hymn board

    # --- the graveyard: rows eight degrees off everything else ---
    rows = [((-2.6, 8.2), "round .8 1.0 0,square .6 .8 .1,round .7 1.1 -.12,x,point .7 1.3 0,round .6 .7 .2,square .9 1.0 0"),
            ((-3.6, 10.9), "x,point .6 1.0 .1,round .8 1.2 0,broken .7 .8 0,x,square .7 .9 -.1,round .7 .9 .15,round .7 .95 0"),
            ((-2.0, 13.4), "round .7 .8 -.15,x,square .8 1.1 0,round .6 .9 .1,point .7 1.2 0,x,broken .8 .6 0"),
            ((3.6, -1.6), "round .7 .9 0,x,square .7 .8 .12,round .8 1.1 -.1"),
            ((3.4, 1.4), "point .7 1.2 0,round .6 .8 .18,x,round .7 1.0 0"),
            ((4.0, 4.4), "x,square .8 1.0 -.08,round .7 .7 .1,round .8 1.1 0")]
    c, s = math.cos(math.radians(8)), math.sin(math.radians(8))
    for (x, z), text in rows:
        for i, word in enumerate(text.split(",")):
            if word != "x":
                kind, w, h, lean = word.split()
                u = 1.75 * i
                grave(b, x + u * c, z - u * s, float(w), float(h), m, kind, 8 + 5 * ((i * 7) % 3 - 1), float(lean) * 1.3, mat="grave" if i % 3 else "grave_b")
    b.box((9.2, 0.35, -4.2), (1.0, 0.7, 2.1), m["stone"], solid=True)           # a table tomb
    b.box((9.2, 0.76, -4.2), (1.2, 0.12, 2.3), m["trim"], solid=True)
    b.box((8.4, 0.35, 7.4), (1.1, 0.7, 1.1), m["trim"], solid=True)             # the mill owner's obelisk
    loft(b, [(8.0, 0.7, 7.0), (8.8, 0.7, 7.0), (8.8, 0.7, 7.8), (8.0, 0.7, 7.8)], [(8.25, 3.6, 7.25), (8.6, 3.6, 7.25), (8.6, 3.6, 7.6), (8.25, 3.6, 7.6)], m["trim"], solid=True)
    b.box((8.6, 0.8, -9.6), (0.36, 1.6, 0.36), m["wood"], solid=True)           # the cedar
    b.seen.lathe(bl((8.6, 0, -9.6))[:2], [(1.0, 0.6), (1.5, 1.9), (3.6, 1.3), (6.8, 0.0)], 7, m["cedar"], turn=12)
    # iron rails round it, stone posts at the path, the gate stuck half open
    fence = [(-3.6, 15.6), (11.7, 15.6), (11.7, -15.4), (-6.0, -15.4)]
    for (xa, za), (xb, zb) in zip(fence, fence[1:]):
        rail(b, (xa, 0.0, za), (xb, 0.0, zb), m["iron"], h=1.1, every=2.6, bars=2)
    rail(b, (-11.7, 0.0, 15.6), (-8.2, 0.0, 15.6), m["iron"], h=1.1, every=2.6, bars=2)
    rail(b, (-5.0, 0.0, 15.3), (-4.3, 0.0, 14.2), m["iron"], h=1.1, every=1.3, bars=2)
    for x in (-8.0, -4.9, -3.6):
        b.box((x, 0.7, 15.6), (0.5, 1.7, 0.5), m["stone"], solid=True)
        b.box((x, 1.6, 15.6), (0.62, 0.14, 0.62), m["trim"])
    b.box((-10.4, 1.0, 13.6), (0.12, 2.0, 0.12), m["wood"], solid=True)
    b.box((-10.4, 1.5, 13.72), (1.5, 0.9, 0.08), m["sign_panel"])

    notes = ("Oxgate south side: the south side church, 1851, on a lot of 24 x 32 m with its closed graveyard. Field stone, no "
             "tower: a bellcote on the front gable (13.5 m to the cross), a steep roof that sweeps low over an east aisle, a "
             "timber porch at the south-west corner, a vestry with its own door. Step-free 1.7 m door; nave, aisle and vestry "
             "walkable, the chancel up a 0.2 m slope. Graves stand eight degrees off the church. One painted image "
             "(everything flat), two surfaces. Blank sign boards (sign_panel).")

    # --- the paint ---
    skin = Skin(NAME)
    ys = (0.0, RIDGE)
    skin.elev("x", S, 1, (W, E), ys, ("stone",), outside(FRONT_W))
    skin.elev("x", N, -1, (W, E), ys, ("stone",), outside(BACK_W, 0.42))
    skin.elev("z", W, -1, (N, S), (0.0, EAVE), ("stone",), outside(WEST_W))
    skin.elev("z", E, 1, (N, S), (0.0, LOW), ("stone",), outside(EAST_W))
    skin.elev("z", 5.2, 1, (N, -7.4), (0.0, 4.3), ("stone",), outside(((-11.0, 0.7, 1.0, 2.2),)))
    skin.elev("x", S - T, -1, (W, E), ys, ("plaster",), inside(FRONT_W), px=26)
    skin.elev("x", N + T, 1, (W, E), ys, ("plaster",), inside(BACK_W), px=26)
    skin.elev("z", W + T, 1, (N, S), (0.0, EAVE), ("plaster",), inside(WEST_W), px=26)
    skin.elev("z", E - T, -1, (N, S), (0.0, LOW), ("plaster",), inside(EAST_W), px=26)
    skin.elev("y", 0.04, 1, (W, E), (-S, -N), ("wood",), nave_floor, px=22, slack=0.02)
    skin.strip("roof", 6.9, shingles, px=20)
    skin.strip("stone", 2.6, stones, px=34)
    skin.strip("plaster", 2.8, inside(()), px=20)
    skin.strip("wood", 1.2, planks, px=40)
    for role in ("trim", "iron", "carpet", "cedar"):
        skin.swatch(role, COLOURS[role][0], (lambda p: p.stains("#8b8f62", 0.3, 0.4)) if role == "trim" else (lambda p: (p.shade(p.noise(0.08, 0.2) - 0.5, 1.9), p.shade(1 - p.Y, 0.7))) if role == "cedar" else None, side=48 if role == "cedar" else 20)
    skin.swatch("grave", COLOURS["grave"][0], lichen, side=44)
    skin.swatch("grave_b", COLOURS["grave_b"][0], lichen, side=44)

    # --- from far away: the outline ---
    f = Build(NAME + "_far", None)
    shell = [(W, 0.0)] + PROFILE + [(E, 0.0)]
    loft(f, [(x, y, N) for x, y in shell], [(x, y, S) for x, y in shell], m["stone"])
    v = [(5.2, 0.0, N), (5.2, 2.6, N), (5.2, 4.3, zm), (5.2, 2.6, -7.4), (5.2, 0.0, -7.4)]
    loft(f, [(E - 2.0, y, z) for x, y, z in v], v, m["stone"])
    for args in roofs:
        sheet(f, *args)
    f.box((RX, 10.0, bz), (2.0, 2.4, 0.6), m["stone"])
    loft(f, [(RX - 1.4, 11.2, bz - 0.45), (RX + 1.4, 11.2, bz - 0.45), (RX, 12.5, bz - 0.45)], [(RX - 1.4, 11.2, bz + 0.45), (RX + 1.4, 11.2, bz + 0.45), (RX, 12.5, bz + 0.45)], m["trim"])
    f.box((-8.9, 1.7, 6.4), (3.0, 3.4, 2.6), m["wood"])
    f.seen.lathe(bl((8.6, 0, -9.6))[:2], [(0.0, 0.3), (1.5, 1.9), (6.8, 0.0)], 5, m["cedar"])
    f.box((8.4, 1.6, 7.4), (0.6, 3.2, 0.6), m["trim"])
    for z, w in ((8.0, 10.0), (12.0, 11.0), (1.0, 5.0)):
        f.box((8.0 if w < 9 else 3.4, 0.45, z), (w, 0.9, 0.12), m["grave"])

    skin.finish(b, notes, (("front", 32, 16), ("back", 205, 22)), (0.0, 4.0, 0.0), zoom=0.95, far=f)


if __name__ == "__main__":
    build()
