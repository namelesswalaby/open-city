"""Megacorp's great hall, its fittings (the PC's item 351, Windows 194; walaby, 2026-12-09, of Windows 189 and
190: he meant the feel of a great old railway terminal's main concourse, but underground; "this is just a
highway platform with some cafe assets on it"). The pieces a concourse is furnished with, each a model of
its own so that a hall places as many as it wants (instanced, not built into the hall), each standing on its
own floor at y 0, its middle at x 0 and z 0, y up:

  megacorp_kiosk_clock       the information kiosk at the hall's middle: a round counter of wood with a navy
                             top and a brass foot rail, eight sides of 4.4 m across, round a stone column that
                             carries a four-faced brass clock 5 m up (a face to each of +x, -x, +z, -z, each
                             0.55 m across with its hands at ten past ten), a brass finial over it.
  megacorp_departures_board  the great board for the hall's end wall, facing +z: 12 m wide and 4.6 m high in a
                             brass frame, ten rows of flaps in three columns (the flap kind: dark tiles, the
                             time and place lit amber on them, a white head row), DEPARTURES in brass over it
                             and the company's mark at each end. Its back is at z 0: hang it on a wall.
  megacorp_hall_lamp         a bronze lamp standard 6.2 m tall: a stone plinth, a fluted bronze column, four
                             globes on a cross arm and one on top.
  megacorp_hall_bench        a double bench of wood and brass, 2.4 m long, a seat each side of a shared back.

Lit roles (core/blocks/glow.gd in the scene that places them): "clock_face", "flap_text", "flap_head", "lamp".
Colours from mods/base/brands/megacorp.json for the mark. Run: python art/build.py megacorp_concourse_kit
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
from oc_game import Build, bl

with open(os.path.join(HERE, "..", "mods", "base", "brands", "megacorp.json"), encoding="utf-8") as f:
    BC = json.load(f)["colors"]

COLOURS = {
    "mark_disc": BC["disc"], "mark_letter": BC["letter"], "brass": "#c9a24a", "bronze": "#6e4f2e",
    "navy": "#14213d", "stone": "#d6d0c4", "stone_dark": "#9a9488", "wood": "#7a5a3a", "wood_dark": "#4e3826",
    "clock_face": "#fbf6e8", "hand": "#1a1a1a", "flap": "#16171a", "flap_text": "#ffbe55", "flap_head": "#f4f3ee",
    "lamp": "#fff1d6",
}
GLOSSY = ("brass", "bronze", "mark_disc", "stone", "flap")

CLOCK_Y = 5.0          # the clock faces' middle
CLOCK_R = 0.55         # a face's radius
CLOCK_HALF = 0.62      # the clock's case, half its width: the faces stand on it


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.25 if role in GLOSSY else 0.8) for role, colour in COLOURS.items()}


def disc(b, c, r, depth, mat, axis, sides=24):
    """A disc whose face looks along the game's axis "x", "y" or "z"."""
    b.seen.disc(bl(c), r, depth, mat, axis={"x": "x", "y": "z", "z": "y"}[axis], sides=sides)


def ring(b, c, r, t, mat, axis, n=24):
    """A ring of brass beams round c, in the plane across the game's axis."""
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        u, v = r * math.cos(a), r * math.sin(a)
        pts.append({"x": (c[0], c[1] + v, c[2] + u), "z": (c[0] + u, c[1] + v, c[2]), "y": (c[0] + u, c[1], c[2] + v)}[axis])
    for a, z in zip(pts, pts[1:]):
        b.beam(a, z, t, t, mat)


LETTERS = {
    "M": [((0, 0), (0, 6)), ((0, 6), (2, 3)), ((2, 3), (4, 6)), ((4, 6), (4, 0))],
    "E": [((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((0, 3), (3, 3))],
    "D": [((0, 0), (0, 6)), ((0, 6), (3, 6)), ((3, 6), (4, 5)), ((4, 5), (4, 1)), ((4, 1), (3, 0)), ((3, 0), (0, 0))],
    "P": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3))],
    "A": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((0, 3), (4, 3))],
    "R": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3)), ((1.5, 3), (4, 0))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
    "U": [((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 6))],
    "S": [((4, 6), (0, 6)), ((0, 6), (0, 3)), ((0, 3), (4, 3)), ((4, 3), (4, 0)), ((4, 0), (0, 0))],
}


def word_z(b, mat, text, x, y, z, unit, tube):
    """`text` in tubes on a face looking +z (the reader faces -z: their right is +x), its middle at (x, y, z)."""
    wide = (len(text) * 4 + (len(text) - 1) * 1.5) * unit
    for n, ch in enumerate(text):
        u0 = n * 5.5
        for (ua, va), (ub, vb) in LETTERS[ch]:
            a = (x + (u0 + ua) * unit - wide / 2, y + (va - 3) * unit, z)
            c = (x + (u0 + ub) * unit - wide / 2, y + (vb - 3) * unit, z)
            b.beam(a, c, tube, tube, mat)
            b.box(a, (tube, tube, tube), mat)
            b.box(c, (tube, tube, tube), mat)


def mark_z(b, m, x, y, z, r):
    """The company's mark on a face looking +z: a navy disc, a brass ring, a white M."""
    disc(b, (x, y, z + 0.04), r, 0.08, m["mark_disc"], "z")
    ring(b, (x, y, z + 0.1), r * 0.86, r * 0.07, m["brass"], "z")
    w, h, t = r * 0.42, r * 0.40, r * 0.11
    strokes = [(-w, -h), (-w, h), (0.0, -h * 0.15), (w, h), (w, -h)]
    for (ua, va), (ub, vb) in zip(strokes, strokes[1:]):
        b.beam((x + ua, y + va, z + 0.11), (x + ub, y + vb, z + 0.11), t, t, m["mark_letter"])


# ---------------------------------------------------------------------------------------
# The information kiosk under the four-faced clock.
m = start()
k = Build("megacorp_kiosk_clock")
R_OUT, R_IN, SIDES = 2.2, 1.55, 8
for i in range(SIDES):
    a = 2 * math.pi * (i + 0.5) / SIDES
    if i == 6:                       # the staff's gap in the counter, on its -z side
        continue
    rm = (R_OUT + R_IN) / 2
    cx, cz = rm * math.cos(a), rm * math.sin(a)
    seg = 2 * R_OUT * math.tan(math.pi / SIDES)
    ang = a + math.pi / 2
    # the counter's side, its top and the foot rail, as beams along the side's tangent
    t = (math.cos(ang) * seg / 2, math.sin(ang) * seg / 2)
    k.beam((cx - t[0], 0.52, cz - t[1]), (cx + t[0], 0.52, cz + t[1]), R_OUT - R_IN, 1.04, m["wood"], solid=True)
    k.beam((cx - t[0] * 1.03, 1.07, cz - t[1] * 1.03), (cx + t[0] * 1.03, 1.07, cz + t[1] * 1.03), R_OUT - R_IN + 0.12, 0.06, m["navy"])
    ro = R_OUT + 0.08
    fx, fz = ro * math.cos(a), ro * math.sin(a)
    k.beam((fx - t[0], 0.16, fz - t[1]), (fx + t[0], 0.16, fz + t[1]), 0.05, 0.05, m["brass"])
    k.beam((cx - t[0], 1.11, cz - t[1]), (cx + t[0], 1.11, cz + t[1]), 0.03, 0.03, m["brass"])
k.box((0, 0.03, 0), (2 * R_IN, 0.06, 2 * R_IN), m["stone_dark"])                     # the kiosk's own floor
disc(k, (0, CLOCK_Y / 2, 0), 0.35, CLOCK_Y - 2 * CLOCK_HALF + 0.2, m["stone"], "y", sides=16)   # the column
k.hit((0, (CLOCK_Y - CLOCK_HALF) / 2, 0), (0.7, CLOCK_Y - CLOCK_HALF, 0.7))
disc(k, (0, 1.2, 0), 0.5, 0.12, m["brass"], "y", sides=16)                             # a brass collar at the counter's height
disc(k, (0, CLOCK_Y - CLOCK_HALF - 0.12, 0), 0.5, 0.2, m["brass"], "y", sides=16)
# the clock's case and its four faces
k.box((0, CLOCK_Y, 0), (2 * CLOCK_HALF, 2 * CLOCK_HALF, 2 * CLOCK_HALF), m["brass"])
for axis, sx, sz in (("x", 1, 0), ("x", -1, 0), ("z", 0, 1), ("z", 0, -1)):
    off = CLOCK_HALF + 0.02
    c = (sx * off, CLOCK_Y, sz * off)
    disc(k, c, CLOCK_R, 0.03, m["clock_face"], axis)
    rc = (sx * (off + 0.03), CLOCK_Y, sz * (off + 0.03))
    ring(k, rc, CLOCK_R + 0.02, 0.05, m["brass"], axis)
    # hands at ten past ten: the hour hand towards ten, the minute hand towards two (as the reader sees it)
    hc = (sx * (off + 0.04), CLOCK_Y, sz * (off + 0.04))
    right = (sz, 0, 0) if axis == "z" else (0, 0, -sx)       # the reader's right on this face
    for ang_deg, length, width in ((150.0, 0.3, 0.05), (30.0, 0.45, 0.03)):
        a = math.radians(ang_deg)
        u, v = math.cos(a) * length, math.sin(a) * length
        tip = (hc[0] + right[0] * u, hc[1] + v, hc[2] + right[2] * u)
        k.beam(hc, tip, width, width, m["hand"])
    # the twelve hour marks
    for h in range(12):
        a = 2 * math.pi * h / 12
        u, v = math.cos(a) * CLOCK_R * 0.85, math.sin(a) * CLOCK_R * 0.85
        p = (hc[0] + right[0] * u, CLOCK_Y + v, hc[2] + right[2] * u)
        k.box(p, (0.04, 0.04, 0.04), m["hand"])
k.box((0, CLOCK_Y + CLOCK_HALF + 0.08, 0), (2 * CLOCK_HALF + 0.16, 0.16, 2 * CLOCK_HALF + 0.16), m["navy"])
disc(k, (0, CLOCK_Y + CLOCK_HALF + 0.45, 0), 0.22, 0.6, m["brass"], "y", sides=12)
disc(k, (0, CLOCK_Y + CLOCK_HALF + 0.9, 0), 0.06, 0.5, m["brass"], "y", sides=8)
k.done("Megacorp's information kiosk (item 351): an eight-sided counter of wood, navy and brass round a stone column, "
       "a four-faced brass clock 5 m up. Stands on its own floor, its middle at 0.",
       shots=(("front", 30, 15), ("back", 210, 15)), middle=bl((0, 3.0, 0)))


# ---------------------------------------------------------------------------------------
# The great departures board, the flap kind, for the hall's end wall (its face looking +z).
m = start()
d = Build("megacorp_departures_board")
BW, BH, BY0 = 12.0, 4.6, 0.2            # the frame's 0.2 m below the flaps stands on y 0
ROWS, COLS = 10, 3
d.box((0, BY0 + BH / 2, 0.1), (BW + 0.4, BH + 0.4, 0.2), m["brass"], solid=True)       # the frame
d.box((0, BY0 + BH / 2, 0.16), (BW, BH, 0.2), m["navy"])
col_w = (BW - 0.6) / COLS
row_h = (BH - 0.9) / ROWS
for c in range(COLS):
    x0 = -BW / 2 + 0.3 + c * col_w
    # the head row of the column: white, lit
    d.box((x0 + col_w / 2, BY0 + BH - 0.42, 0.28), (col_w - 0.3, 0.22, 0.02), m["flap_head"])
    for r in range(ROWS):
        y = BY0 + BH - 0.75 - r * row_h
        # the flaps: a run of dark tiles, the time's four and the place's twelve, each split across its middle
        n_tiles = 17
        tw = (col_w - 0.3) / n_tiles
        for t in range(n_tiles):
            if t == 4:
                continue
            tx = x0 + 0.15 + t * tw + tw / 2
            d.box((tx, y, 0.27), (tw * 0.86, row_h * 0.8, 0.03), m["flap"])
            d.box((tx, y, 0.29), (tw * 0.86, 0.008, 0.005), m["navy"])
            # the letters lit on the flap: a lit bar of differing height, so a row reads as words from afar
            lit = (r * 7 + t * 3 + c * 5) % 11
            if t < 4 or lit > 2 and t < 4 + 6 + (r * 3 + c) % 7:
                d.box((tx, y, 0.29), (tw * 0.5, row_h * (0.42 if t < 4 else 0.3 + 0.03 * (lit % 4)), 0.006), m["flap_text"])
    if c > 0:
        d.box((x0, BY0 + BH / 2 - 0.2, 0.28), (0.04, BH - 0.8, 0.02), m["brass"])
word_z(d, m["brass"], "DEPARTURES", 0.0, BY0 + BH + 0.75, 0.25, 0.09, 0.07)
for sx in (-1, 1):
    mark_z(d, m, sx * (BW / 2 - 0.9), BY0 + BH + 0.75, 0.2, 0.55)
d.box((0, BY0 + BH + 0.75, 0.1), (BW + 0.4, 1.2, 0.12), m["navy"])
d.box((0, BY0 + BH + 1.38, 0.12), (BW + 0.5, 0.06, 0.16), m["brass"])
d.done("Megacorp's departures board (item 351): 12 m by 4.6 m in a brass frame, ten rows of flaps in three columns lit amber "
       "under a white head row, DEPARTURES in brass over it, the company's mark at each end. Its back at z 0, its face to +z.",
       shots=(("front", 0, 5), ("back", 30, 15)), middle=bl((0, 3.0, 0)))


# ---------------------------------------------------------------------------------------
# A bronze lamp standard.
m = start()
L = Build("megacorp_hall_lamp")
L.box((0, 0.3, 0), (0.7, 0.6, 0.7), m["stone"], solid=True)
L.box((0, 0.62, 0), (0.78, 0.05, 0.78), m["bronze"])
disc(L, (0, 0.85, 0), 0.22, 0.4, m["bronze"], "y", sides=12)
disc(L, (0, 3.2, 0), 0.11, 4.4, m["bronze"], "y", sides=12)
L.hit((0, 3.2, 0), (0.25, 4.4, 0.25))
for i in range(8):                                          # the column's flutes
    a = 2 * math.pi * i / 8
    L.box((0.115 * math.cos(a), 3.2, 0.115 * math.sin(a)), (0.03, 4.2, 0.03), m["brass"])
disc(L, (0, 5.45, 0), 0.18, 0.12, m["bronze"], "y", sides=12)
for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    L.beam((0, 5.5, 0), (sx * 0.7, 5.62, sz * 0.7), 0.05, 0.05, m["bronze"])
    disc(L, (sx * 0.7, 5.62, sz * 0.7), 0.05, 0.12, m["brass"], "y", sides=8)
    disc(L, (sx * 0.7, 5.8, sz * 0.7), 0.17, 0.3, m["lamp"], "y", sides=12)
disc(L, (0, 6.0, 0), 0.2, 0.36, m["lamp"], "y", sides=12)
disc(L, (0, 6.22, 0), 0.06, 0.08, m["brass"], "y", sides=8)
L.done("Megacorp's bronze lamp standard (item 351): a stone plinth, a fluted bronze column, four globes on a cross arm and one "
       "on top, 6.2 m.", shots=(("front", 30, 15), ("back", 210, 15)), middle=bl((0, 3.0, 0)))


# ---------------------------------------------------------------------------------------
# A double bench of wood and brass.
m = start()
B = Build("megacorp_hall_bench")
LEN = 2.4
for sx in (-1, 1):
    for i in range(4):                                      # the seat's slats
        B.box((sx * (0.2 + i * 0.1), 0.45, 0), (0.08, 0.04, LEN), m["wood"])
B.hit((0, 0.45, 0), (1.0, 0.06, LEN))
for i in range(5):                                          # the shared back's slats
    B.box((0, 0.6 + i * 0.12, 0), (0.05, 0.08, LEN), m["wood"])
B.hit((0, 0.85, 0), (0.08, 0.6, LEN))
for dz in (-LEN / 2 + 0.1, 0.0, LEN / 2 - 0.1):             # the brass ends and middle
    B.box((0, 0.22, dz), (0.9, 0.04, 0.05), m["brass"])
    for sx in (-1, 1):
        B.box((sx * 0.42, 0.22, dz), (0.04, 0.44, 0.05), m["brass"])
        B.box((sx * 0.48, 0.62, dz), (0.04, 0.04, 0.05), m["brass"])
    B.box((0, 0.85, dz), (0.04, 0.7, 0.05), m["brass"])
B.done("Megacorp's hall bench (item 351): a double bench of wood slats on brass ends, a seat each side of a shared back, 2.4 m.",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((0, 0.5, 0)))
