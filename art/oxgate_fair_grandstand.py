"""Oxgate fairgrounds: the grandstand on the dirt track (`oxgate_fair_grandstand`), 1926.

A timber stand that grew. The roofed part is the first; the judges' box was hung across the
passage beside it when somebody lost a photo finish; the open planks at the west end came
second hand from a ball park, and the platform with the ramp at the east end is the newest.
The county owns it, the racing club rents it, and the fair sells corn dogs underneath.

People come in from behind (+Z, the fairgrounds' side), through the passages; the track is
in front of it to the north (-Z), as at the university's stadium.

Every tier is one box; the boards, the numbers of the rows, the faded pennants on the back
and the dirt are painted into one image (art/lib/oxgate_paint.py).

Game axes (x east, y up, z south), front +Z, zero in the middle (120 x 16 m).

    python3 build.py oxgate_fair_grandstand      (run from the art folder)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
from oc_game import Build
from oxgate_mill_church_hall import door, loft, pad, rail, sheet, wall
from oxgate_paint import Skin

NAME = "oxgate_fair_grandstand"
COLOURS = {
    "white": "#e4dfd0", "back": "#e4dfd0", "red": "#a23b2e", "riser": "#a23b2e", "plank": "#a98a60", "step": "#e4dfd0",
    "grey_plank": "#8d8a80", "grey_riser": "#5c6063", "roof": "#6c7672", "under": "#cfc8b4", "steel": "#4a5054",
    "glass": "#46606a", "earth": "#8d7a60", "flag": "#a23b2e", "sign_panel": "#efe8d6",
}
Z0, RUN, RISE = -5.0, 0.85, 0.4      # the first tier's edge, each tier's depth and height
X0, X1 = -34.0, 21.0                 # the roofed stand
OPEN = ((-30.4, 2.4, 0.0, 2.6), (-23.4, 5.2, 1.05, 2.5), (-15.0, 3.4, 1.05, 2.5), (-8.6, 2.4, 0.0, 2.6), (0.6, 6.4, 1.05, 2.5), (9.4, 2.4, 0.0, 2.6), (16.2, 4.2, 1.05, 2.5))


# --- the painters ---------------------------------------------------------------------------
def clap(colour, wear="#8f8468"):
    def paint(p):
        p.fill(colour, 0.08)
        p.boards(0.2, tone=0.07, dark=0.72)
        p.lay(p.noise(0.5, 0.12) > 0.8, wear, 0.35)                 # where it has come off
        p.grime(0.0, 0.7, 0.35)
    return paint


def planks(colour, tone=0.16):
    def paint(p):
        p.fill(colour, 0.12)
        p.boards(0.28, tone=tone, dark=0.5)
        p.stains("#4c3f2d", 0.25, 1.1, 0.4)
    return paint


def risers(colour):
    """A riser: worn boards, and a row number now and then as a pale plate."""
    def paint(p):
        p.fill(colour, 0.12)
        p.lay(p.noise(0.35, 0.1) > 0.74, "#8a765a", 0.5)
        p.shade(p.Y > p.y1 - 0.07, 0.45)
        p.lay((p.U % 5.1 < 0.22) & (p.Y > 0.1) & (p.Y < 0.27), "#e4dfd0", 0.8)
    return paint


def back_wall(p):
    """The fair's side: cream boards, a red band with pennants, stains under the gutter."""
    clap("#e4dfd0")(p)
    p.rect(p.u0, p.u1, 4.1, 4.9, "#a23b2e", 0.92)
    p.rect(p.u0, p.u1, 3.98, 4.06, "#a23b2e", 0.8)
    for i, u in enumerate(np.arange(X0 + 0.8, X1, 1.15)):
        if i % 11 not in (4, 5):                                   # two that nobody has painted again
            p.poly([(u - 0.42, 4.82), (u + 0.42, 4.82), (u, 4.2)], ("#e8c25a", "#e4dfd0", "#4f7f8c")[i % 3], 0.85)
    for u, w, s, h in OPEN:
        p.rect(u - w / 2 - 0.12, u + w / 2 + 0.12, max(s - 0.12, 0), h + 0.12, "#a23b2e")
        if s > 0:                                                  # tongue and groove below the counters, scuffed by boots
            p.rect(u - w / 2 - 0.12, u + w / 2 + 0.12, 0.0, s - 0.1, "#5d7f86")
            p.shade((np.abs(p.U - u) < w / 2 + 0.12) & (p.Y < s - 0.1) & (p.U % 0.22 < 0.05), 0.7)
    p.shade(p.noise(0.8) * (p.Y < 1.0) > 0.62, 0.78)
    for u in (-26.4, -18.4, -10.4, -2.6, 5.4, 13.0):
        p.streak(u, 6.0, 3.5, 0.3, "#6b5236", 0.4)
    # bills pasted beside the doors, one over another
    for i, (u, y, w, h) in enumerate(((-28.4, 1.0, 0.7, 1.0), (-27.7, 1.2, 0.6, 0.9), (-11.9, 0.9, 0.8, 1.2), (-6.6, 1.1, 0.6, 0.9), (-5.9, 0.9, 0.7, 1.1), (6.5, 1.0, 0.8, 1.1), (11.6, 1.1, 0.7, 1.0), (12.3, 1.3, 0.6, 0.8))):
        p.rect(u, u + w, y, y + h, ("#d8b45a", "#c9d0c0", "#b8593f", "#dfd6bd")[i % 4])
        p.rect(u + 0.08, u + w - 0.08, y + h * 0.62, y + h * 0.85, "#3b3a38", 0.7)
        p.rect(u + 0.08, u + w - 0.2, y + h * 0.2, y + h * 0.26, "#3b3a38", 0.5)
        p.rect(u + 0.08, u + w - 0.12, y + h * 0.36, y + h * 0.42, "#3b3a38", 0.5)


def tin(p):
    p.fill("#6c7672", 0.1, 2.0)
    p.shade(p.U % 0.45 < 0.07, 0.72)
    p.shade((p.U % 0.45 > 0.07) & (p.U % 0.45 < 0.14), 1.15)
    p.shade(p.Y % 3.6 < 0.08, 0.7)
    p.lay(np.clip(p.noise(0.45, 5.0) * 1.6 - 0.75, 0, 1), "#8a4f30", 0.75)


def dirt(p):
    p.fill("#8d7a60", 0.16, 1.2)
    p.lay(p.noise(0.4) > 0.8, "#a69474", 0.4)
    p.lay(p.noise(2.0, 0.7) > 0.75, "#6f8048", 0.35)


def tiers(b, x0, x1, n, aisles, m, tread, riser, y0=0.5):
    """n tiers from x0 to x1, a step more in the aisles, and a slope there to walk on.
    aisles: (middle, width). Returns the top's height and its back edge."""
    for i in range(n):
        y, z = y0 + RISE * i, Z0 + RUN * i
        b.box(((x0 + x1) / 2, y - 0.2, z + RUN / 2 + 0.03), (x1 - x0, 0.4, RUN + 0.06), m[tread], solid=True, faces={"back": m[riser]})
        for u, w in aisles:
            if i:
                b.box((u, y - 0.3, z - 0.2), (w, 0.2, 0.42), m["step"])
    top, back = y0 + RISE * (n - 1), Z0 + RUN * (n - 1)
    for u, w in aisles:
        a, c = u - w / 2, u + w / 2
        run = [(0.0, Z0 - RUN * y0 / RISE * 0.95), (y0, Z0 + 0.05), (top, back + 0.05), (top - 0.35, back + 0.05), (0.0, Z0 + 0.05)]
        loft(b, [(a, y, z) for y, z in run], [(c, y, z) for y, z in run], m["step"], solid=True, seen=False)
        b.box((u, y0 / 2 - 0.02, Z0 - 0.3), (w, y0 / 2, 0.6), m["step"])
    return top, back + RUN


def build():
    oc.reset()
    m = {r: oc.mat(r, c) for r, c in COLOURS.items()}
    b = Build(NAME)
    b.first = m["plank"]
    pad(b, -60.0, 60.0, -7.9, 7.9, m["earth"])

    # --- the track's rail, with a gap for whoever has to run ---
    for xa, xb in ((-59.9, -36.9), (-34.9, 22.6), (25.4, 59.9)):
        rail(b, (xa, 0.0, -7.8), (xb, 0.0, -7.8), m["white"], h=1.1, every=4.2)

    # --- the west end: open planks from the ball park, six tiers, then nine ---
    top, back = tiers(b, -60.0, -48.6, 6, ((-54.0, 1.6),), m, "grey_plank", "grey_riser")
    rail(b, (-59.9, top, back - 0.05), (-48.6, top, back - 0.05), m["steel"], every=2.8)
    rail(b, (-59.95, 0.5, Z0 + 0.4), (-59.95, top, back - 0.4), m["steel"], every=2.2)
    top, back = tiers(b, -48.6, -38.2, 9, ((-46.9, 1.5),), m, "grey_plank", "grey_riser")
    rail(b, (-48.6, top, back - 0.05), (-38.2, top, back - 0.05), m["steel"], every=2.6)
    rail(b, (-38.25, 0.5, Z0 + 0.4), (-38.25, top, back - 0.4), m["steel"], every=2.2)
    for x in (-59.6, -54.2, -48.8):
        b.box((x, 0.95, -0.6), (0.14, 1.9, 0.14), m["steel"], solid=True)
    for x in (-48.3, -43.4, -38.5):
        b.box((x, 1.6, 2.2), (0.16, 3.2, 0.16), m["steel"], solid=True)
        b.beam((x, 0.1, 2.2), (x, 1.9, -1.2), 0.1, 0.1, m["steel"])

    # --- the roofed stand ---
    x0, x1 = X0, X1
    aisles = ((-32.9, 1.6), (-19.6, 1.7), (-4.4, 1.7), (9.2, 1.7), (20.1, 1.5))
    top, back = tiers(b, x0, x1, 12, aisles, m, "plank", "riser")
    b.box(((x0 + x1) / 2, top - 0.1, (back + 6.6) / 2), (x1 - x0, 0.2, 6.6 - back), m["plank"], solid=True)         # the walk along the top
    zb = 6.5
    ry0, ry1 = 10.4, 8.3                                                       # the roof, high to the track
    for x in (-33.8, -26.2, -18.0, -10.4, -2.6, 5.4, 13.0, 20.8):
        b.box((x, (top + 8.4) / 2, zb), (0.24, 8.4 - top, 0.24), m["white"], solid=True)
        b.box((x, 5.6, -1.55), (0.22, 7.8, 0.22), m["white"], solid=True)
        b.beam((x, 9.95, -6.2), (x, 8.05, 7.2), 0.16, 0.24, m["white"])
        b.beam((x, 7.4, -1.55), (x, 9.75, -4.9), 0.12, 0.14, m["white"])       # the braces out to the edge
        b.beam((x, 7.2, -1.55), (x, 8.55, 2.4), 0.12, 0.14, m["white"])
    roof = ([(x0 - 0.6, ry0, -7.0), (x0 - 0.6, ry1, 7.8), (x1 + 0.4, ry1, 7.8), (x1 + 0.4, ry0, -7.0)], 0.2, m["roof"])
    sheet(b, *roof, under=m["under"])
    b.box(((x0 + x1) / 2 - 0.1, ry0 - 0.42, -7.0), (x1 - x0 + 1.0, 0.7, 0.1), m["red"])
    b.box((-20.0, ry0 + 0.65, -6.6), (13.0, 1.3, 0.14), m["sign_panel"])       # the name, off to one side, toward the track
    for x in (-26.0, -14.0):
        b.beam((x, ry0 + 1.1, -6.5), (x, ry0 - 0.6, -4.6), 0.08, 0.08, m["steel"])
    for x, h in ((-33.6, 3.2), (-7.0, 2.6), (20.6, 3.2)):                       # flags
        b.box((x, ry0 + h / 2 - 0.3, -6.4), (0.07, h, 0.07), m["steel"])
        b.box((x + 0.6, ry0 + h - 0.75, -6.4), (1.15, 0.65, 0.03), m["flag"])
    # the back: boards above, open below where things are sold
    wall(b, "x", 6.7, x0, x1, 6.0, m["back"], OPEN, t=0.16)
    b.box((-23.4, 3.35, 6.86), (5.0, 0.8, 0.08), m["sign_panel"])
    b.box((0.6, 3.35, 6.86), (6.2, 0.8, 0.08), m["sign_panel"])
    for x, w in ((-23.4, 5.4), (-15.0, 3.6), (0.6, 6.6), (16.2, 4.4)):
        b.box((x, 1.03, 6.75), (w, 0.08, 0.7), m["red"], solid=True)             # the counters, their shutters propped up
        sheet(b, [(x - w / 2, 2.62, 6.78), (x + w / 2, 2.62, 6.78), (x + w / 2, 2.95, 7.85), (x - w / 2, 2.95, 7.85)], 0.06, m["red"], solid=False)
    end = [(0.0, Z0 + 0.3), (0.0, 6.7), (4.7, 6.7), (4.7, 4.3), (0.35, Z0 + 0.3)]
    for x in (x0 + 0.1, x1 - 0.1):
        loft(b, [(x - 0.08, y, z) for y, z in end], [(x + 0.08, y, z) for y, z in end], m["white"], solid=True)
    rail(b, (x0 + 0.1, 0.5, Z0 + 0.4), (x0 + 0.1, top, back - 0.4), m["white"], every=2.2)
    rail(b, (x0 + 0.1, top, back - 0.4), (x0 + 0.1, top, zb), m["white"])
    rail(b, (x1 - 0.1, 0.5, Z0 + 0.4), (x1 - 0.1, top, 3.7), m["white"], every=2.2)
    # underneath: the kitchen, the club's window, somewhere to put the harrow
    for x in (-27.4, -11.6, -5.8, 6.4, 12.6):
        b.box((x, 1.55, 4.8), (0.14, 3.1, 3.6), m["white"], solid=True)
    for x, w in ((-23.4, 5.0), (0.6, 5.0), (16.2, 3.6)):
        b.box((x, 0.5, 3.6), (w, 1.0, 0.7), m["steel"], solid=True)
    b.box((-15.0, 0.4, 4.0), (1.8, 0.8, 0.8), m["red"], solid=True)

    # --- the judges' box, over the passage at the east end of the roof ---
    jx0, jx1, jz0, jz1 = 21.0, 27.0, 0.6, 5.6
    fl = top                                                                   # level with the walk along the top
    b.box(((jx0 + jx1) / 2, fl - 0.12, (jz0 + jz1) / 2), (jx1 - jx0, 0.24, jz1 - jz0), m["plank"], solid=True, faces={"bottom": m["under"]})
    for x, z in ((jx0 + 0.3, jz0 + 0.2), (jx1 - 0.2, jz0 + 0.2), (jx1 - 0.2, jz1 - 0.2), (jx0 + 0.3, jz1 - 0.2)):
        b.box((x, (fl - 0.2) / 2, z), (0.3, fl - 0.2, 0.3), m["white"], solid=True)
    wall(b, "x", jz0 + 0.08, jx0, jx1, 8.45, m["white"], [(24.0, 5.2, fl + 1.0, 7.3)], bottom=fl, t=0.16)
    wall(b, "x", jz1 - 0.08, jx0, jx1, 8.0, m["white"], bottom=fl, t=0.16)
    side = [(jz0, 8.45), (jz1, 7.92)]
    wall(b, "z", jx1 - 0.08, jz0, jz1, side, m["white"], bottom=fl, t=0.16)
    b.hit((24.0, fl + 1.7, jz0 + 0.08), (5.2, 1.4, 0.1))                       # wide open to the track, but not to climb out of
    for x in (22.7, 24.4, 25.6):
        b.box((x, 6.6, jz0 + 0.06), (0.1, 1.5, 0.12), m["red"])
    jd = (4.75, 1.1, fl, fl + 2.15)
    wall(b, "z", jx0 + 0.08, jz0, jz1, side, m["white"], [jd], bottom=fl, t=0.16)
    door(b, "z", jx0 + 0.08, -1, jd, m, leaf="red", frame="red", light=False, t=0.16, hinge=-1)
    jroof = ([(jx0 - 0.3, 8.7, jz0 - 1.0), (jx0 - 0.3, 8.0, jz1 + 0.4), (jx1 + 0.4, 8.0, jz1 + 0.4), (jx1 + 0.4, 8.7, jz0 - 1.0)], 0.16, m["roof"])
    sheet(b, *jroof, under=m["under"])
    b.box((24.6, fl + 0.4, 1.4), (4.0, 0.8, 0.6), m["plank"], solid=True)
    for x in (23.4, 25.4):
        b.box((x, fl + 0.25, 2.3), (0.45, 0.5, 0.45), m["red"])
    b.box((26.8, 8.9, 1.2), (0.6, 0.5, 0.9), m["steel"])                       # the horn everyone hears in town

    # --- the east end: the lower stand, and the level platform with its ramp ---
    top2, back2 = tiers(b, 27.6, 45.4, 8, ((28.5, 1.6), (38.6, 1.6)), m, "plank", "riser")
    rail(b, (27.7, 0.5, Z0 + 0.4), (27.7, top2, back2 - 0.4), m["white"], every=2.2)
    rail(b, (27.6, top2, back2 - 0.05), (45.4, top2, back2 - 0.05), m["white"], every=2.9)
    rail(b, (45.3, 1.0, Z0 + 1.0), (45.3, top2, back2 - 0.4), m["white"], every=2.2)
    for x in (27.8, 33.6, 39.4, 45.2):
        b.box((x, 1.4, 1.4), (0.18, 2.8, 0.18), m["white"], solid=True)
    b.box((52.2, 0.42, -2.8), (13.6, 0.84, 4.4), m["plank"], solid=True, faces={"back": m["riser"], "front": m["riser"]})
    slope = [(59.0, 0.84), (48.6, 0.04), (48.6, 0.0), (59.0, 0.0)]
    loft(b, [(x, y, 1.0) for x, y in slope], [(x, y, 2.7) for x, y in slope], m["plank"], solid=True)
    b.box((57.95, 0.42, 0.2), (2.1, 0.84, 1.62), m["plank"], solid=True)
    rail(b, (45.5, 0.84, -4.95), (58.95, 0.84, -4.95), m["white"], h=0.85, every=2.7)
    rail(b, (58.95, 0.84, -4.95), (58.95, 0.84, 2.7), m["white"], every=2.6)
    rail(b, (59.0, 0.84, 2.65), (48.6, 0.04, 2.65), m["white"], every=2.6)
    rail(b, (56.9, 0.84, 1.0), (48.6, 0.2, 1.0), m["white"], every=2.8)
    rail(b, (56.9, 0.84, -0.6), (45.5, 0.84, -0.6), m["white"], every=2.9)
    for x in (46.4, 51.6, 55.2):                                               # shade, on three posts
        b.box((x, 2.0, -0.9), (0.14, 2.6, 0.14), m["white"], solid=True)
    shade = ([(45.6, 3.7, -5.2), (45.6, 3.2, -0.4), (56.0, 3.2, -0.4), (56.0, 3.7, -5.2)], 0.12, m["roof"])
    sheet(b, *shade, under=m["under"])
    b.box((-36.1, 3.6, 6.9), (3.6, 0.9, 0.12), m["sign_panel"])                # over the west passage
    for x in (-37.8, -34.4):
        b.box((x, 2.0, 6.9), (0.16, 4.1, 0.16), m["white"], solid=True)

    # --- the paint ---
    skin = Skin(NAME)
    skin.elev("x", 6.78, 1, (x0, x1), (0.0, 6.0), ("back",), back_wall, px=18)
    skin.strip("back", 6.0, clap("#d6cfba"), px=10)
    skin.strip("roof", 15.0, tin, px=12)
    skin.strip("white", 6.0, clap("#e4dfd0"), px=20)
    skin.strip("plank", 1.0, planks("#a98a60"), px=44)
    skin.strip("grey_plank", 1.0, planks("#8d8a80"), px=44)
    skin.strip("riser", 0.4, risers("#a23b2e"), px=40)
    skin.strip("grey_riser", 0.4, risers("#5c6063"), px=40)
    skin.strip("under", 5.0, planks("#cfc8b4", 0.06), px=12)
    skin.strip("earth", 16.0, dirt, px=12)
    skin.strip("red", 0.8, clap("#a23b2e", "#cdbb98"), px=32)
    skin.swatch("step", COLOURS["step"], lambda p: p.stains("#8b7a5c", 0.6, 0.4, 0.5))
    skin.swatch("steel", COLOURS["steel"])
    skin.swatch("post", COLOURS["white"], lambda p: (p.lay(p.noise(0.2) > 0.72, "#9a8d70", 0.5), p.grime(0.0, 0.25, 0.4)), side=32)
    skin.thin = {"white": "post"}
    skin.swatch("flag", "#a23b2e", lambda p: (p.rect(0, 1, 0.36, 0.64, "#e4dfd0"), p.shade(p.U % 0.33 < 0.12, 0.8)))

    # --- from far away: the wedges, the roofs, the back ---
    f = Build(NAME + "_far", None)
    for xa, xb, n, tread, mat in ((-60.0, -48.6, 6, "grey_plank", "grey_riser"), (-48.6, -38.2, 9, "grey_plank", "grey_riser"), (x0, x1, 12, "plank", "back"), (27.6, 45.4, 8, "plank", "white")):
        t, z = 0.5 + RISE * (n - 1), Z0 + RUN * n
        e = 6.7 if n == 12 else z
        ring = [(0.0, Z0), (0.5, Z0), (t, z - RUN), (t, e), (0.0, e)]
        loft(f, [(xa, y, q) for y, q in ring], [(xb, y, q) for y, q in ring], m[tread])
    f.box(((x0 + x1) / 2, 3.0, 6.7), (x1 - x0, 6.0, 0.16), m["back"])
    for args in (roof, jroof, shade):
        sheet(f, *args, under=m["under"])
    f.box(((x0 + x1) / 2 - 0.1, ry0 - 0.42, -7.0), (x1 - x0 + 1.0, 0.7, 0.1), m["red"])
    f.box((-20.0, ry0 + 0.65, -6.6), (13.0, 1.3, 0.14), m["white"])
    for x in (-33.8, -18.0, -2.6, 13.0, 20.8):
        f.box((x, 5.6, -1.55), (0.3, 7.8, 0.3), m["white"])
        f.box((x, 6.7, zb), (0.3, 3.4, 0.3), m["white"])
    f.box((24.0, 6.45, 3.1), (6.0, 3.1, 5.0), m["white"])
    for x in (21.3, 26.8):
        f.box((x, 2.4, 3.1), (0.3, 4.8, 4.6), m["white"])
    f.box((52.2, 0.42, -2.0), (13.6, 0.84, 6.0), m["plank"])
    f.box((0.0, 1.05, -7.8), (119.8, 0.12, 0.08), m["white"])

    notes = ("Oxgate fairgrounds: the grandstand on the dirt track, 120 x 16 m, 1926 and later. People come in on the +Z side; "
             "the track is on -Z. From the west: open grey planks (6 and 9 tiers), a 4 m passage, the roofed timber stand (55 m, "
             "12 tiers, roof 10.4 m) with counters under it, a judges' box over the second passage (its floor level with the "
             "walk along the top, its door 1.1 m), a lower stand of 8 tiers, and a level platform with a 1:13 ramp. Aisles "
             "walkable (25 degrees), the space under the roofed stand too. One painted image, two surfaces. Blank sign boards "
             "(sign_panel).")
    skin.finish(b, notes, (("front", 338, 16), ("back", 160, 18)), (0.0, 3.0, 0.0), zoom=0.8, far=f)


if __name__ == "__main__":
    build()
