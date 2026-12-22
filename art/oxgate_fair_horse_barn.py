"""Oxgate fairgrounds: barn 3, the racing club's horses (`oxgate_fair_horse_barn`), 1948.

A long stable with a raised spine of windows. Stalls stand on both sides of the aisle; on
the west a deep porch runs the whole length, where horses are walked cool in the rain; on
the east half the lean-to is boarded in for hay and half is open for the sulkies. The club
painted it its own colours, mustard and navy, because the county would not pay for paint.
A groom sleeps in the office most of the summer.

Boards, stall doors on the porch side, windows, straw and hoof prints are painted into one
image (art/lib/oxgate_paint.py).

Game axes (x east, y up, z south), front +Z, zero in the middle (20 x 50 m).

    python3 build.py oxgate_fair_horse_barn      (run from the art folder)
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
from oxgate_mill_church_hall import T, door, loft, pad, sheet, wall
from oxgate_paint import Skin

NAME = "oxgate_fair_horse_barn"
COLOURS = {r: c for r, c in (
    ("board", "#c79a3e"), ("inner", "#9b7a52"), ("navy", "#2c3d55"), ("roof", "#59646b"), ("under", "#8b7152"), ("clere", "#c79a3e"),
    ("floor", "#8a7a63"), ("yard", "#8a7558"), ("hay", "#c9ab5c"), ("post", "#2c3d55"), ("steel", "#6d7376"), ("wheel", "#d8d3c4"), ("cloth", "#7f93a8"),
    ("office", "#d8ccb0"), ("sign_panel", "#efe8d6"))}

W, A0, A1, E, LE = -6.3, -1.9, 2.3, 6.3, 9.8        # west wall, the aisle, east wall, the lean-to's wall
N, S = -24.7, 24.3
CROSS = (1.2, 3.0)                                  # the passage across the middle: (z, width)
PITCH = 3.9
PROFILE = [(W, 3.2), (-2.2, 5.15), (-2.199, 6.35), (0.2, 7.3), (2.599, 6.35), (2.6, 5.15), (E, 3.2)]
MAIN = (0.2, 3.4, 0.0, 3.3)                         # the end doors
WEST = [z for z in np.arange(S - 1.9, N + 1, -PITCH) if abs(z - CROSS[0]) > 3.2]


def uprights(colour, wear="#8a7340"):
    def paint(p):
        p.fill(colour, 0.1, 1.6)
        p.boards(0.24, upright=True, tone=0.1, dark=0.68)
        p.lay(p.noise(0.16, 0.9) > 0.8, wear, 0.4)
        p.grime(0.0, 0.8, 0.5)
    return paint


def split_door(p, u, w=1.25, top_open=True):
    """A stable door that stays shut: the lower half boarded and crossed, the upper hooked back."""
    p.rect(u - w / 2 - 0.12, u + w / 2 + 0.12, 0.0, 2.42, "#2c3d55")
    p.rect(u - w / 2, u + w / 2, 0.05, 1.25, "#d3ab55")
    for a, c in ((0.05, 1.25), (1.25, 0.05)):
        p.poly([(u - w / 2, a - 0.06), (u - w / 2, a + 0.08), (u + w / 2, c + 0.08), (u + w / 2, c - 0.06)], "#2c3d55")
    p.rect(u - w / 2, u + w / 2, 1.3, 2.3, "#1a1713" if top_open else "#d3ab55")
    if top_open:
        p.rect(u + w / 2 + 0.14, u + w * 1.45, 1.3, 2.3, "#d3ab55")       # the leaf, back against the wall
        p.rect(u + w / 2 + 0.14, u + w * 1.45, 1.76, 1.84, "#2c3d55")
    p.rect(u - w / 2, u + w / 2, 1.19, 1.27, "#8d6b3e")                   # gnawed
    p.lay((np.abs(p.U - u) < 0.9) & (p.Y < 0.5) & (p.noise(0.2) > 0.45), "#5d4a32", 0.5)


def west_wall(p):
    uprights("#c79a3e")(p)
    p.rect(p.u0, p.u1, 2.95, 3.2, "#2c3d55")
    for i, z in enumerate(WEST[2:]):
        split_door(p, z, top_open=i not in (3, 7))
        p.rect(z - 0.35, z + 0.35, 2.5, 2.72, "#e9dfc4")                   # a name board, wiped every season
        p.rect(z - 0.25, z + 0.12 + 0.1 * (i % 2), 2.58, 2.64, "#6b6251", 0.7)
    for z in WEST[:2]:
        p.window(z, 1.2, 1.1, 2.2, frame="#2c3d55", sill="#2c3d55")
    p.stains("#6f5a2c", 0.2)


def end_wall(back):
    def paint(p):
        uprights("#c79a3e")(p)
        u, w, _, h = MAIN
        p.rect(u - w / 2 - 0.2, u + w / 2 + 0.2, 0.0, h + 0.2, "#2c3d55")
        for x in (-4.4, 4.6):
            p.window(x, 1.1, 1.3, 2.4, frame="#2c3d55", sill="#2c3d55", cols=2, rows=2)
        if back:
            p.window(0.2, 1.6, 4.3, 5.3, frame="#2c3d55", sill="#2c3d55", cols=3, rows=1)
        else:                                                              # the hay door, and a horseshoe over it
            p.rect(-0.7, 1.1, 4.0, 5.7, "#2c3d55")
            p.rect(-0.58, 0.98, 4.12, 5.58, "#d3ab55")
            p.poly([(-0.58, 4.12), (-0.4, 4.12), (0.98, 5.58), (0.8, 5.58)], "#2c3d55")
            r = np.hypot(p.U - 0.2, (p.Y - 6.35) * 0.9)
            p.lay((r > 0.2) & (r < 0.36) & ((p.Y > 6.2) | (np.abs(p.U - 0.2) > 0.18)), "#e9dfc4")
        p.poly([(W, 3.2), (W, 2.95), (-2.2, 4.9), (-2.2, 5.15)], "#2c3d55")
        p.poly([(E, 3.2), (E, 2.95), (2.6, 4.9), (2.6, 5.15)], "#2c3d55")
        p.streak(-4.4, 1.2, 1.0, 0.4)
    return paint


def clerestory(p):
    """The raised spine: a window every 2.4 m, a few of them boarded over."""
    p.fill("#c79a3e", 0.1)
    p.boards(0.24, upright=True, tone=0.1, dark=0.7)
    n = round((p.u1 - p.u0) / 2.4)
    for i in range(n):
        u = p.u0 + (i + 0.5) * (p.u1 - p.u0) / n
        p.window(u, 1.7, 0.35, 0.95, frame="#2c3d55", cols=3, rows=1, sill=None, edge=0.07)
        if i % 9 == 4:
            p.rect(u - 0.8, u + 0.8, 0.38, 0.93, "#9a8058")


def tin(p):
    p.fill("#59646b", 0.1, 2.2)
    p.shade(p.U % 0.5 < 0.08, 0.7)
    p.shade((p.U % 0.5 > 0.08) & (p.U % 0.5 < 0.16), 1.18)
    p.lay(np.clip(p.noise(0.5, 3.5) * 1.6 - 0.95, 0, 1), "#84503a", 0.7)
    for u, y in ((3.0, 1.2), (14.5, 0.0), (15.5, 2.4), (29.0, 0.0), (41.0, 1.2)):       # sheets that were replaced
        p.rect(u, u + 1.0, y, y + 2.4, "#99a2a6", 0.45)


def rafters(p):
    p.fill("#8b7152", 0.1)
    p.boards(0.22, tone=0.12, dark=0.6)
    p.shade(p.U % 1.95 < 0.14, 0.55)


def stable_floor(p):
    """Brick down the aisle, straw in the stalls, dung nobody has got to yet."""
    p.fill("#a38c62", 0.12, 1.0)
    p.lay(p.noise(0.16, 0.4) > 0.55, "#d3b76c", 0.7)
    p.lay(p.noise(0.4, 0.14) > 0.7, "#e0c987", 0.6)
    z = -p.Y
    aisle = ((p.U > A0) & (p.U < A1)) | (np.abs(z - CROSS[0]) < CROSS[1] / 2)
    keep = p.a.copy()
    p.fill("#87695a", 0.14, 1.2)
    p.courses(0.5, 0.25, 0.16, 0.05, "#5f5046")
    p.lay(p.noise(0.7) > 0.7, "#bfa464", 0.4)
    p.lay(~aisle, keep)
    office = (p.U < A0) & (z > WEST[1] - PITCH / 2)
    p.lay(office, "#7c6547")
    p.shade(office & (p.U % 0.3 < 0.1), 0.75)
    p.lay((p.noise(0.45) > 0.86) & (z < 12), "#4d3d28", 0.7)


def yard(p):
    """Trodden earth, with a path worn down the middle of it and hoof prints along that."""
    p.fill("#8a7558", 0.16, 1.0)
    p.lay(p.noise(0.3) > 0.72, "#b99f62", 0.4)
    k = np.clip(1 - np.abs(p.Y - p.y1 / 2) / 0.9, 0, 1)
    p.lay(k, "#6f5c44", 0.55)
    for i in range(70):
        u, y = p.rng.random() * p.u1, p.y1 / 2 + p.rng.normal(0, 0.4)
        r = np.hypot(p.U - u, p.Y - y)
        p.lay((r < 0.11) & (r > 0.05), "#4a3c2b", 0.6)


def straw(p):
    p.fill("#c9ab5c", 0.2, 0.2)
    p.lay(p.noise(0.5, 0.05) > 0.62, "#e3cc88", 0.6)
    p.lay(p.noise(0.4, 0.05) > 0.7, "#8f7436", 0.6)
    p.shade((p.U % 0.95 < 0.05) | (p.Y % 0.45 < 0.05), 0.55)


def sulky(b, x, z, m, turn=1):
    """A racing cart, its shafts on the ground."""
    for k in (-0.62, 0.62):
        b.seen.disc(bl((x + k, 0.62, z)), 0.62, 0.05, m["wheel"], axis="x", sides=12)
        b.beam((x + k * 0.6, 0.62, z), (x + k * 0.45, 0.12, z + turn * 2.1), 0.05, 0.05, m["steel"])
    b.box((x, 0.62, z), (1.2, 0.06, 0.06), m["steel"])
    b.box((x, 0.88, z - turn * 0.1), (0.5, 0.08, 0.4), m["navy"])
    b.hit((x, 0.5, z), (1.3, 1.0, 1.1))


def build():
    oc.reset()
    m = {r: oc.mat(r, c) for r, c in COLOURS.items()}
    b = Build(NAME)
    b.first = m["board"]
    pad(b, W, E, N, S, m["floor"])
    pad(b, -9.9, W, N, S, m["yard"])
    pad(b, E, LE, N, S, m["yard"])

    # --- the walls ---
    for z, out, back in ((S - T / 2, 1, False), (N + T / 2, -1, True)):
        wall(b, "x", z, W, E, PROFILE, m["board"], [MAIN], line=m["inner"], out=out)
    wall(b, "z", W + T / 2, N, S, 3.3, m["board"], [(CROSS[0], CROSS[1], 0.0, 2.7)], line=m["inner"], out=-1)
    wall(b, "z", E - T / 2, N, S, 3.3, m["board"], [(CROSS[0], CROSS[1], 0.0, 2.7), (18.0, 2.0, 0.0, 2.3)], line=m["inner"], out=1)
    for x, out in ((-2.2 + 0.08, -1), (2.6 - 0.08, 1)):
        b.box((x, 5.75, (N + S) / 2), (0.16, 1.2, S - N - 0.1), m["clere"], solid=True)
    lean = [(E, 3.2), (LE, 2.35)]
    wall(b, "x", S - 0.1, E, LE, lean, m["board"], line=m["inner"], out=1, t=0.2)              # the hay's end: boarded
    wall(b, "x", 2.9, E, LE, lean, m["board"], [(8.1, 1.3, 0.0, 2.2)], line=m["inner"], out=-1, t=0.2)
    wall(b, "z", LE - 0.1, 2.9, S, 2.37, m["board"], [(11.0, 2.6, 0.0, 2.1)], line=m["inner"], out=1, t=0.2)

    # --- the roofs ---
    z0, z1 = N - 0.5, S + 0.6
    roofs = [([(-10.0, 2.52, z0), (-10.0, 2.52, z1), (W, 3.42, z1), (W, 3.42, z0)], 0.12, m["roof"]),
             ([(W, 3.42, z0), (W, 3.42, z1), (-2.2, 5.35, z1), (-2.2, 5.35, z0)], 0.16, m["roof"]),
             ([(-2.7, 6.33, z0), (-2.7, 6.33, z1), (0.2, 7.46, z1), (0.2, 7.46, z0)], 0.14, m["roof"]),
             ([(0.2, 7.46, z0), (0.2, 7.46, z1), (3.1, 6.33, z1), (3.1, 6.33, z0)], 0.14, m["roof"]),
             ([(2.6, 5.35, z0), (2.6, 5.35, z1), (E, 3.42, z1), (E, 3.42, z0)], 0.16, m["roof"]),
             ([(E, 3.42, z0), (E, 3.42, z1), (LE + 0.2, 2.47, z1), (LE + 0.2, 2.47, z0)], 0.12, m["roof"])]
    for args in roofs:
        sheet(b, *args, under=m["under"])
    # the porch's posts, not quite even: two were moved for a lorry
    porch = (-24.2, -20.2, -16.2, -12.2, -8.2, -4.2, -0.9, 3.4, 7.4, 11.4, 14.6, 19.4, 23.8)
    for z in porch:
        b.box((-9.7, 1.24, z), (0.18, 2.48, 0.18), m["post"], solid=True)
    b.box((-9.7, 2.36, (N + S) / 2), (0.14, 0.2, S - N), m["post"])
    for za, zc in ((-24.2, -20.2), (-20.2, -16.2), (-12.2, -8.2), (7.4, 11.4), (19.4, 23.8)):
        b.box((-9.7, 1.05, (za + zc) / 2), (0.08, 0.14, zc - za), m["post"], solid=True)
    for z in (-24.4, -17.6, -10.6, -3.8):
        b.box((LE - 0.1, 1.2, z), (0.18, 2.4, 0.18), m["post"], solid=True)
    # the end doors, slid open along their rails; the back one only half way
    for z, u, w in ((S + 0.09, 3.9, 3.5), (N - 0.09, -2.1, 3.5)):
        b.box((u, 1.72, z), (w, 3.3, 0.1), m["navy"], solid=True)
        b.box(((u + 0.2) / 2, 3.45, z), (7.6, 0.12, 0.14), m["steel"])

    # --- the stalls ---
    ends = sorted({S - T} | {z - PITCH / 2 for z in WEST})
    for side, (xa, xb, front) in enumerate(((W + T, A0, A0), (A1, E - T, A1))):
        rows = WEST if side == 0 else WEST[:-1]
        for i, z in enumerate(rows):
            za, zc = z - PITCH / 2, z + PITCH / 2
            office = side == 0 and i < 2
            if i not in ((0,) if side else (0,)) or side:                  # partitions
                pass
            b.box(((xa + xb) / 2, 1.2, max(za, N + T + 0.06)), (xb - xa, 2.4 if not office else 3.0, 0.1), m["inner"], solid=True)
            b.box((front, 1.75, za), (0.18, 3.5, 0.18), m["post"], solid=True)
            if office:
                continue
            if side == 1 and i == 1:                                      # the way through to the hay
                continue
            k = 1 if (i + side) % 3 else -1
            b.box((front, 0.7, z - k * 0.62), (0.1, 1.32, PITCH - 1.42), m["navy"], solid=True)      # the front; its door stands open beside it
            if (i * 5 + side) % 4 == 0:                                    # some have somebody in: the door is shut
                b.box((front, 0.7, z + k * 1.27), (0.08, 1.3, 1.2), m["inner"], solid=True)
            else:
                b.box((front + (-0.6 if side == 0 else 0.6), 0.7, z + k * 0.66), (1.15, 1.3, 0.07), m["inner"])
            b.box((xa + 0.35 if side == 0 else xb - 0.35, 0.85, zc - 0.5), (0.6, 0.35, 0.6), m["steel"], solid=True)       # the manger
        b.box((front, 2.46, (N + S) / 2), (0.14, 0.14, S - N - 0.6), m["post"])
        b.box((front, 3.4, (N + S) / 2), (0.2, 0.24, S - N - 0.6), m["post"])
    b.box((A0, 1.25, CROSS[0] + 1.95), (0.1, 2.4, 0.9), m["inner"], solid=True)
    # the office and the tack room: boarded to the top, a door each
    z_of = WEST[1] - PITCH / 2
    d1, d2 = (WEST[0] + 0.7, 1.1, 0.0, 2.15), (WEST[1] - 0.6, 1.1, 0.0, 2.15)
    wall(b, "z", A0, z_of, S - T, 3.35, m["inner"], [d1, d2], line=m["office"], out=1, t=0.12)
    door(b, "z", A0, 1, d1, m, leaf="navy", frame="navy", light=False, t=0.12)
    b.box((-4.1, 0.3, 23.3), (1.9, 0.5, 0.85), m["cloth"], solid=True)         # the cot
    b.box((-5.6, 0.4, 21.4), (0.8, 0.8, 1.5), m["inner"], solid=True)          # the desk
    b.box((-4.7, 0.25, 21.4), (0.45, 0.5, 0.45), m["navy"])
    for i in range(4):                                                         # saddles on their poles
        b.box((W + T + 0.3, 1.0 + 0.55 * (i % 2), 17.0 + 0.45 * i), (0.55, 0.22, 0.34), m["navy"])
    b.box((-3.6, 0.35, 16.9), (1.3, 0.7, 0.6), m["inner"], solid=True)

    # --- hay, and the open side ---
    for x, z, sx, sy, sz in ((8.9, 21.6, 1.5, 2.2, 4.4), (7.4, 22.6, 1.4, 1.35, 2.6), (8.8, 5.4, 1.6, 1.8, 3.8), (7.2, 5.0, 1.0, 0.45, 1.9), (9.0, 15.6, 1.2, 0.9, 1.9)):
        b.box((x, sy / 2, z), (sx, sy, sz), m["hay"], solid=True)
    sulky(b, 8.0, -20.6, m)
    sulky(b, 8.2, -14.0, m, -1)
    sulky(b, 7.7, -8.2, m)
    for x, z, h in ((1.7, 13.0, 0.9), (-1.35, -6.0, 0.6), (1.75, -17.2, 0.9)):
        b.box((x, h / 2, z), (0.7, h, 0.9), m["navy"], solid=True)              # feed bins, a trunk
    b.box((-8.6, 0.35, -2.0), (0.9, 0.7, 2.2), m["steel"], solid=True)         # the trough on the porch
    b.box((-4.2, 2.8, S + 0.05), (2.8, 0.5, 0.1), m["sign_panel"])
    b.box((8.05, 2.0, S + 0.06), (0.9, 0.9, 0.08), m["sign_panel"])

    # --- the paint ---
    skin = Skin(NAME)
    skin.elev("z", W, -1, (N, S), (0.0, 3.3), ("board",), west_wall, px=20)
    skin.elev("x", S, 1, (W, E), (0.0, 7.3), ("board",), end_wall(False), px=26)
    skin.elev("x", N, -1, (W, E), (0.0, 7.3), ("board",), end_wall(True), px=20)
    skin.elev("y", 0.04, 1, (W, E), (-S, -N), ("floor",), stable_floor, px=11, slack=0.02)
    skin.strip("board", 3.4, uprights("#c79a3e"), px=22)
    skin.strip("inner", 3.6, uprights("#9b7a52", "#6e573b"), px=20)
    skin.strip("clere", 1.2, clerestory, px=20)
    skin.strip("roof", 4.8, tin, px=20)
    skin.strip("under", 4.8, rafters, px=14)
    skin.strip("hay", 2.4, straw, px=26)
    skin.strip("yard", 3.6, yard, px=18)
    skin.swatch("navy", COLOURS["navy"], lambda p: (p.boards(0.25, upright=True, tone=0.15), p.lay(p.noise(0.3) > 0.8, "#6d6650", 0.4)), side=40)
    skin.swatch("post", COLOURS["post"], lambda p: p.lay(p.noise(0.25) > 0.75, "#6d6650", 0.5), side=24)
    skin.swatch("wheel", "#2c2a28", lambda p: [p.lay((np.hypot(p.U - 0.5, p.Y - 0.5) < 0.42) & (np.abs(np.sin(6 * np.arctan2(p.Y - 0.5, p.U - 0.5))) > 0.25), "#a99d86")], side=48)
    skin.swatch("office", COLOURS["office"], lambda p: [p.rect(0.3 + 0.07 * i, 0.34 + 0.07 * i, 0.55, 0.72, c) for i, c in enumerate(("#3f5f9a", "#b0463a", "#d8a53c", "#3f5f9a", "#e9e4d6", "#3f5f9a"))], side=64)
    skin.swatch("steel", COLOURS["steel"])
    skin.swatch("cloth", COLOURS["cloth"], lambda p: p.shade(p.U % 0.3 < 0.12, 0.7), side=24)
    skin.thin = {"board": "post"}

    # --- from far away ---
    f = Build(NAME + "_far", None)
    ring = [(W, 0.0)] + PROFILE + [(E, 0.0)]
    loft(f, [(x, y, N) for x, y in ring], [(x, y, S) for x, y in ring], m["board"])
    for args in roofs:
        sheet(f, *args)
    for x in (-2.24, 2.64):
        f.box((x, 5.75, (N + S) / 2), (0.1, 1.2, S - N), m["clere"])
    f.box(((E + LE) / 2, 1.15, (2.9 + S) / 2), (LE - E, 2.3, S - 2.9), m["board"])
    for z in porch[::2]:
        f.box((-9.7, 1.24, z), (0.2, 2.48, 0.2), m["post"])
    f.box((3.9, 1.72, S + 0.09), (3.5, 3.3, 0.1), m["navy"])

    notes = ("Oxgate fairgrounds: barn 3, the racing club's stable, 20 x 50 m, 1948 (long axis z, front +Z). A 12.6 m barn with a "
             "raised spine of windows (7.5 m), 3.4 x 3.3 m doors at both ends, a 4.2 m aisle with 20 stalls, a passage across "
             "the middle, an office with a cot and a tack room; a deep cooling-out porch down the west side; the east lean-to "
             "boarded for hay at the front and open for sulkies behind. Step-free. The porch-side stable doors are painted and "
             "do not open. One painted image, two surfaces. Blank sign boards (sign_panel).")
    skin.finish(b, notes, (("front", 325, 18), ("back", 150, 20)), (0.0, 2.6, 0.0), zoom=0.85, far=f)


if __name__ == "__main__":
    build()
