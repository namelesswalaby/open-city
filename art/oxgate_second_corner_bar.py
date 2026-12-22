"""Oxgate north side, the second corner: the bar (`oxgate_second_corner_bar`).

The fourth corner building: two storeys of cream-painted brick on a base of green glazed
tile, 13 x 12 m, with its corner (-X/+Z) rounded and the bar's door in the curve under a
curved canopy. A blade sign stands off the front near the corner. The barman's flat is
over it, reached by a door on the side street and a stair a player can climb. Behind, a
keg hatch and the back door to the yard.

Game axes (x east, y up, z south), front +Z, zero at the middle of the floor.

    python3 build.py oxgate_second_corner_bar      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_second_corner_bar"
COLOURS = {
    "paint": ("#d8ccad", 0.9),        # cream paint over brick
    "tile": ("#2e5a47", 0.35),        # green glazed tile up to the sills
    "trim": ("#6a2a2a", 0.55),        # maroon window frames and the canopy fascia
    "stone": ("#bfb8a6", 0.85),       # sills, the coping
    "glass": ("#7c9aa3", 0.2),
    "glass_amber": ("#c49a5c", 0.3),  # the bar's leaded upper lights
    "door": ("#3b2a1e", 0.55),
    "floor": ("#4e3b2c", 0.8),        # dark boards
    "plaster": ("#e0d6c0", 0.9),
    "wood": ("#5b3a26", 0.6),         # the bar counter, booths, the stair
    "vinyl": ("#7d2d28", 0.55),
    "brass": ("#c4a050", 0.3),
    "roof": ("#4f5357", 0.95),
    "iron": ("#2a2d30", 0.6),
    "chrome": ("#c3cad0", 0.25),
    "felt": ("#2c6a45", 0.8),
    "lamp": ("#f6e3a0", 0.3),
    "concrete": ("#939089", 0.95),
    "sign_panel": ("#efe8d6", 0.5),
}

X0, X1, Z0, Z1 = -6.5, 6.5, -6.0, 6.0
T = 0.3
R = 3.6                               # radius of the rounded corner
CX, CZ = X0 + R, Z1 - R               # its centre
SEG = 6                               # straight pieces round the curve
FL = [0.0, 3.8, 7.0]                  # floors; 7.0 is the roof
PAR = 7.7
RUN = 1.45


def rot_box(b, c, s, deg, mat, solid=False):
    r = math.radians(deg)
    ca, sa = math.cos(r), math.sin(r)
    hx, hz = s[0] / 2, s[2] / 2
    pts = [(c[0] + lx * ca - lz * sa, c[2] + lx * sa + lz * ca) for lx, lz in ((-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz))]
    b.slab(pts, c[1] - s[1] / 2, c[1] + s[1] / 2, mat, solid=solid)


def curve(k, radius):
    """Middle point, length and turn of piece k of the curve at a radius."""
    a0 = math.radians(90 + 90 * k / SEG)
    a1 = math.radians(90 + 90 * (k + 1) / SEG)
    am = (a0 + a1) / 2
    length = 2 * radius * math.sin((a1 - a0) / 2) + 0.06
    x, z = CX + radius * math.cos(am), CZ + radius * math.sin(am)
    deg = math.degrees(math.atan2(math.cos(am), -math.sin(am)))
    return (x, z), length, deg, am


def window(b, along, at, out, mid, sill, head, w, m, bars=1, amber=False):
    h, y = head - sill, (sill + head) / 2
    split = sill + h * 0.7
    if along == "x":
        b.box((mid, y, at), (w, h, 0.05), m["glass"])
        if amber:
            b.box((mid, (split + head) / 2, at + out * 0.03), (w, head - split, 0.03), m["glass_amber"])
        b.hit((mid, y, at), (w, h, 0.1))
        b.box((mid, sill - 0.06, at + out * 0.2), (w + 0.2, 0.12, 0.22), m["stone"])
        b.box((mid, split, at + out * 0.05), (w, 0.07, 0.05), m["trim"])
        for i in range(bars):
            b.box((mid - w / 2 + w * (i + 1) / (bars + 1), y, at + out * 0.05), (0.06, h, 0.05), m["trim"])
        for s in (-1, 1):
            b.box((mid + s * w / 2, y, at + out * 0.06), (0.1, h, 0.06), m["trim"])
    else:
        b.box((at, y, mid), (0.05, h, w), m["glass"])
        if amber:
            b.box((at + out * 0.03, (split + head) / 2, mid), (0.03, head - split, w), m["glass_amber"])
        b.hit((at, y, mid), (0.1, h, w))
        b.box((at + out * 0.2, sill - 0.06, mid), (0.22, 0.12, w + 0.2), m["stone"])
        b.box((at + out * 0.05, split, mid), (0.05, 0.07, w), m["trim"])
        for i in range(bars):
            b.box((at + out * 0.05, y, mid - w / 2 + w * (i + 1) / (bars + 1)), (0.05, h, 0.06), m["trim"])
        for s in (-1, 1):
            b.box((at + out * 0.06, y, mid + s * w / 2), (0.06, h, 0.1), m["trim"])


def stair(b, x0, x1, z_start, y0, y1, m):
    """A flight climbing towards +z: drawn as steps, solid as one ramp."""
    rise = y1 - y0
    run = rise * RUN
    n = max(2, round(rise / 0.18))
    for i in range(n):
        za = z_start + run * i / n
        zb = z_start + run * (i + 1) / n
        top = y0 + rise * (i + 1) / n
        b.box(((x0 + x1) / 2, top - 0.09, (za + zb) / 2), (x1 - x0, 0.18, zb - za), m["wood"])
    b.slab([(x0, z_start), (x1, z_start), (x1, z_start + run), (x0, z_start + run)], y0 - 0.2, y1, m["wood"], solid=True, seen=False,
           top_y=[y0, y0, y1, y1], bottom_y=[y0 - 0.2, y0 - 0.2, y1 - 0.2, y1 - 0.2])
    return z_start + run


def plan(inset):
    pts = [(X0 + inset, Z0 + inset), (X1 - inset, Z0 + inset), (X1 - inset, Z1 - inset)]
    for i in range(SEG + 1):
        a = math.radians(90 + 90 * i / SEG)
        pts.append((CX + (R - inset) * math.cos(a), CZ + (R - inset) * math.sin(a)))
    return pts


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["paint"]

    # --- floors and the ground round it ---
    b.slab(plan(0.0), 0.0, 0.05, m["floor"])
    b.hit((0.0, 0.02, 0.0), (X1 - X0 + 1.0, 0.04, Z1 - Z0 + 1.0))
    b.box((0.5, 0.02, Z0 - 1.6), (10.0, 0.04, 3.2), m["concrete"])
    for x, z, sx, sz in ((X0, -1.0, 0.2, 10.0), (X1, 0.0, 0.2, 12.0), (0.0, Z0, 13.0, 0.2), (1.6, Z1, 9.8, 0.2)):
        b.box((x, -0.8, z), (sx, 1.6, sz), m["concrete"])

    # --- the rounded corner: glass either side, the door in the middle two pieces ---
    for k in range(SEG):
        (x, z), length, deg, am = curve(k, R - T / 2)
        door = k in (2, 3)
        if door:
            rot_box(b, (x, 3.275, z), (length, 1.05, T), deg, m["paint"], solid=True)
            rot_box(b, (x, 2.5, z), (length, 0.5, 0.06), deg, m["glass_amber"])
        else:
            rot_box(b, (x, 0.45, z), (length, 0.9, T), deg, m["tile"], solid=True)
            rot_box(b, (x, 1.75, z), (length, 1.7, 0.06), deg, m["glass"], solid=True)
            rot_box(b, (x, 3.45, z), (length, 0.7, T), deg, m["paint"], solid=True)
            rot_box(b, (x, 2.85, z), (length, 0.5, 0.07), deg, m["glass_amber"], solid=True)
        # upper floor: a window in every other piece
        rot_box(b, (x, (FL[1] + PAR) / 2, z), (length, PAR - FL[1], T), deg, m["paint"], solid=True)
        if k in (0, 2, 4, 5):
            (gx, gz), _, _, _ = curve(k, R + 0.01)
            rot_box(b, (gx, 5.3, gz), (length - 0.3, 1.6, 0.04), deg, m["glass"])
            (sx_, sz_), _, _, _ = curve(k, R + 0.12)
            rot_box(b, (sx_, 4.45, sz_), (length - 0.1, 0.1, 0.24), deg, m["stone"])
    # the door: two leaves, one open
    a = math.radians(90 + 45)
    door_c = (CX + (R - 0.6) * math.cos(a), CZ + (R - 0.6) * math.sin(a))
    rot_box(b, (door_c[0] + 0.3, 1.15, door_c[1] + 0.3), (0.06, 2.3, 0.8), 45.0, m["door"])
    b.slab([(CX + (R + 0.05) * math.cos(math.radians(90 + 90 * i / SEG)), CZ + (R + 0.05) * math.sin(math.radians(90 + 90 * i / SEG)))
            for i in range(2, 5)] + [(CX + (R - 0.5) * math.cos(math.radians(90 + 90 * i / SEG)), CZ + (R - 0.5) * math.sin(math.radians(90 + 90 * i / SEG)))
                                     for i in range(4, 1, -1)], 0.0, 0.06, m["stone"])          # the step, flush
    # the curved canopy over the whole curve, maroon fascia, lamps under it
    for k in range(SEG):
        (x, z), length, deg, am = curve(k, R + 0.55)
        rot_box(b, (x, 2.92, z), (length + 0.12, 0.08, 1.1), deg, m["roof"])
        (fx, fz_), flen, _, _ = curve(k, R + 1.1)
        rot_box(b, (fx, 2.85, fz_), (flen + 0.12, 0.3, 0.06), deg, m["trim"])
    for k in (1, 4):
        (x, z), _, _, _ = curve(k, R + 0.6)
        b.box((x, 2.8, z), (0.25, 0.1, 0.25), m["lamp"])

    # --- the front (+Z): three windows with amber upper lights, the blade sign ---
    fz = Z1 - T / 2
    fgaps = [(0.2, 2.0, 0.9, 3.0), (3.0, 1.4, 0.9, 3.0), (5.4, 1.1, 0.9, 3.0)]
    b.wall("x", fz, CX, X1, FL[1], m["paint"], gaps=fgaps, thick=T)
    b.box(((CX + X1) / 2, 0.45, Z1 + 0.01), (X1 - CX, 0.9, 0.04), m["tile"])
    for g in fgaps:
        window(b, "x", fz, 1, g[0], g[2], g[3], g[1], m, bars=1 if g[1] > 1.2 else 0, amber=True)
    up_f = [(-1.0, 1.0, 4.5, 6.1), (1.3, 1.0, 4.5, 6.1), (4.6, 1.3, 4.5, 6.1)]
    b.wall("x", fz, CX, X1, PAR, m["paint"], gaps=up_f, bottom=FL[1], thick=T)
    for g in up_f:
        window(b, "x", fz, 1, g[0], g[2], g[3], g[1], m)
    b.box((1.8, 3.4, Z1 + 0.05), (5.6, 0.55, 0.04), m["sign_panel"])
    # the blade: off the wall just past the curve, at the flat's floor
    bx = CX + 0.7
    for y in (4.0, 6.0):
        b.box((bx, y, Z1 + 0.35), (0.06, 0.06, 0.7), m["iron"])
    b.box((bx, 5.0, Z1 + 0.85), (0.2, 2.6, 0.9), m["trim"])
    for s in (-1, 1):
        b.box((bx + s * 0.11, 5.0, Z1 + 0.85), (0.03, 2.4, 0.72), m["sign_panel"])
    # --- the side street (-X): the flat's door, one bar window, a high window on the stair ---
    wx = X0 + T / 2
    sgaps = [(0.6, 1.2, 0.0, 2.3), (-4.6, 1.0, 1.5, 2.6)]
    b.wall("z", wx, Z0, CZ, FL[1], m["paint"], gaps=sgaps, thick=T)
    b.box((X0 - 0.01, 0.45, (Z0 + CZ) / 2), (0.04, 0.9, CZ - Z0), m["tile"])
    b.box((X0 - 0.03, 1.2, 0.6), (0.04, 2.3, 1.3), m["plaster"])                 # the doorway's reveal, painted
    b.box((X0 - 0.08, 2.45, 0.6), (0.16, 0.2, 1.5), m["stone"])
    b.box((X0 + 0.2, 1.15, 1.25), (0.8, 2.3, 0.05), m["door"])                   # the flat's door, open in
    window(b, "z", wx, -1, -4.6, 1.5, 2.6, 1.0, m, bars=0)
    up_s = [(1.2, 1.0, 4.5, 6.1), (-1.4, 1.0, 4.5, 6.1), (-4.8, 0.8, 4.8, 6.0)]
    b.wall("z", wx, Z0, CZ, PAR, m["paint"], gaps=up_s, bottom=FL[1], thick=T)
    for g in up_s:
        window(b, "z", wx, -1, g[0], g[2], g[3], g[1], m)
    # --- the east wall: blank, a painted-out ghost of a beer advert ---
    ex = X1 - T / 2
    b.wall("z", ex, Z0, Z1, PAR, m["paint"], gaps=[(-3.6, 1.0, 4.5, 6.1)], thick=T)
    window(b, "z", ex, 1, -3.6, 4.5, 6.1, 1.0, m)
    b.box((X1 + 0.02, 2.0, 1.2), (0.03, 2.2, 5.2), m["stone"])
    b.box((X1 + 0.03, 2.0, 1.2), (0.03, 1.4, 4.2), m["paint"])
    # --- the back: keg hatch, the back door, a window ---
    bz = Z0 + T / 2
    bgaps = [(4.4, 1.2, 0.0, 2.3), (0.8, 1.0, 1.2, 2.4)]
    b.wall("x", bz, X0, X1, FL[1], m["paint"], gaps=bgaps, thick=T)
    window(b, "x", bz, -1, 0.8, 1.2, 2.4, 1.0, m, bars=0)
    b.box((4.4, 2.42, Z0 - 0.2), (1.5, 0.12, 0.4), m["trim"])
    up_b = [(-3.9, 1.0, 4.5, 6.1), (-0.2, 0.7, 4.9, 6.0), (3.4, 1.0, 4.5, 6.1)]
    b.wall("x", bz, X0, X1, PAR, m["paint"], gaps=up_b, bottom=FL[1], thick=T)
    for g in up_b:
        window(b, "x", bz, -1, g[0], g[2], g[3], g[1], m)
    b.box((2.2, 0.3, Z0 - 0.7), (1.6, 0.6, 1.2), m["iron"], solid=True)          # keg hatch
    for kx in (-0.6, -0.1):
        b.box((kx, 0.3, Z0 - 0.5), (0.42, 0.6, 0.42), m["chrome"])
    b.box((-2.8, 0.6, Z0 - 0.7), (1.6, 1.2, 0.9), m["trim"], solid=True)         # bins

    # --- coping, band, roof ---
    for k in range(SEG):
        (x, z), length, deg, am = curve(k, R - T / 2)
        rot_box(b, (x, PAR + 0.06, z), (length + 0.05, 0.12, T + 0.2), deg, m["stone"])
        rot_box(b, (x, FL[1] + 0.05, z), (length + 0.05, 0.16, T + 0.12), deg, m["stone"])
    for x, z, sx, sz in (((CX + X1) / 2, Z1 - T / 2, X1 - CX + 0.1, T + 0.2), (0.0, Z0 + T / 2, X1 - X0 + 0.2, T + 0.2),
                         (X1 - T / 2, 0.0, T + 0.2, Z1 - Z0 + 0.2), (X0 + T / 2, (Z0 + CZ) / 2, T + 0.2, CZ - Z0 + 0.1)):
        b.box((x, PAR + 0.06, z), (sx, 0.12, sz), m["stone"])
        b.box((x, FL[1] + 0.05, z), (sx - 0.08 if sx > 1 else sx - 0.08, 0.16, sz - 0.08 if sz > 1 else sz - 0.08), m["stone"])
    b.slab(plan(0.15), FL[2] - 0.3, FL[2], m["roof"], solid=True)
    # the curve's parapet stands up a step, with a board, on the side towards the front
    for k in range(SEG // 2 - 1, SEG):
        (x, z), length, deg, am = curve(k, R - T / 2)
        rot_box(b, (x, PAR + 0.5, z), (length, 0.8, T), deg, m["paint"])
        rot_box(b, (x, PAR + 0.95, z), (length + 0.05, 0.12, T + 0.2), deg, m["stone"])
    b.box((4.2, PAR + 0.6, -4.4), (0.9, 1.4, 0.7), m["paint"])                   # chimney
    b.box((4.2, PAR + 1.35, -4.4), (1.0, 0.1, 0.8), m["stone"])
    b.box((-1.5, FL[2] + 0.4, -3.0), (1.6, 0.8, 1.0), m["iron"])                 # the cellar cooler's fan

    # --- the upper floor, with the stair hole ---
    SX0, SX1, SZ0 = X0 + T, X0 + T + 1.1, Z0 + T + 0.1
    z_top = SZ0 + (FL[1] - FL[0]) * RUN
    up_plan = plan(T)
    floor = [(SX1, Z0 + T), (X1 - T, Z0 + T), (X1 - T, Z1 - T)] + up_plan[3:] + [(X0 + T, z_top), (SX1, z_top)]
    b.slab(floor, FL[1] - 0.24, FL[1], m["wood"], solid=True)
    b.box((0.0, FL[1] - 0.25, 0.0), (0.01, 0.01, 0.01), m["plaster"])
    stair(b, SX0, SX1, SZ0, FL[0], FL[1], m)
    b.wall("z", SX1 + 1.1, Z0 + T, 1.45, FL[1] - 0.24, m["plaster"], thick=0.12)        # the flat's hall
    b.wall("x", 1.45, X0 + T, SX1 + 1.16, FL[1] - 0.24, m["plaster"], thick=0.12)
    # upstairs: a rail round the well, a partition with a doorway, a lamp
    b.beam((SX1 + 0.05, FL[1] + 1.0, SZ0), (SX1 + 0.05, FL[1] + 1.0, z_top - 0.7), 0.06, 0.06, m["wood"])
    b.beam((SX1 + 0.05, FL[1] + 0.5, SZ0), (SX1 + 0.05, FL[1] + 0.5, z_top - 0.7), 0.08, 1.0, m["wood"], solid=True, seen=False)
    for zz in (SZ0 + 0.3, (SZ0 + z_top) / 2, z_top - 0.7):
        b.box((SX1 + 0.05, FL[1] + 0.5, zz), (0.06, 1.0, 0.06), m["wood"])
    b.wall("x", 0.2, SX1 + 0.1, X1 - T, FL[2] - 0.3, m["plaster"], gaps=[(3.4, 0.9, FL[1], FL[1] + 2.1)], bottom=FL[1], thick=0.1)
    b.box((2.0, FL[2] - 0.36, 2.6), (0.4, 0.06, 0.4), m["lamp"])

    # --- inside the bar: the counter along the east wall, booths on the side street, a pool table ---
    b.box((4.6, 0.55, -0.4), (0.7, 1.1, 7.2), m["wood"], solid=True)
    b.box((4.55, 1.12, -0.4), (0.9, 0.06, 7.4), m["wood"])
    b.box((4.2, 0.18, -0.4), (0.05, 0.05, 7.0), m["brass"])
    b.box((X1 - T - 0.25, 1.4, -0.4), (0.45, 2.4, 6.0), m["wood"])               # back bar
    b.box((X1 - T - 0.03, 1.9, -0.4), (0.03, 1.0, 5.0), m["glass"])
    b.box((X1 - T - 0.05, 1.35, -0.4), (0.06, 0.06, 5.4), m["lamp"])
    for z in (-3.0, -1.8, -0.6, 0.6, 1.8):
        b.box((3.75, 0.38, z), (0.08, 0.7, 0.08), m["chrome"])
        b.box((3.75, 0.76, z), (0.38, 0.08, 0.38), m["vinyl"])
    for z in (-2.6, 0.1):                                                         # booths
        b.box((-2.6, 0.72, z), (1.4, 0.06, 0.8), m["wood"])
        for s in (-1, 1):
            b.box((-2.6, 0.42, z + s * 0.8), (1.4, 0.12, 0.5), m["vinyl"])
            b.box((-2.6, 0.78, z + s * 1.0), (1.4, 0.8, 0.12), m["wood"])
        b.hit((-2.6, 0.55, z), (1.5, 1.1, 2.1))
    b.box((0.6, 0.8, -3.6), (1.3, 0.2, 2.3), m["wood"])                           # pool table
    b.box((0.6, 0.91, -3.6), (1.1, 0.03, 2.1), m["felt"])
    for lx in (-0.5, 0.5):
        for lz in (-0.95, 0.95):
            b.box((0.6 + lx, 0.35, -3.6 + lz), (0.12, 0.7, 0.12), m["wood"])
    b.hit((0.6, 0.45, -3.6), (1.3, 0.9, 2.3))
    b.box((0.6, 3.2, -3.6), (0.4, 0.1, 1.2), m["lamp"])
    b.box((1.8, 0.8, Z0 + T + 0.3), (0.8, 1.6, 0.5), m["trim"], solid=True)    # jukebox
    b.box((1.8, 1.25, Z0 + T + 0.56), (0.6, 0.5, 0.03), m["lamp"])

    notes = ("Oxgate north side, the second corner: the bar. Two storeys of cream-painted brick on green glazed tile, "
             "13 x 12 m, parapet 7.7 m, its -X/+Z corner rounded (radius 3.6 m, six pieces) with the bar's step-free "
             "1.8 m doorway in the middle of the curve under a curved canopy with lamps. Amber upper lights, a blade "
             "sign near the corner, a stepped parapet over the curve. Inside: a 7 m counter along the east wall with "
             "stools and a back bar, two booths, a pool table, a jukebox. The flat over has its own 1.2 m door on the "
             "side street and a stair a player can climb (steps drawn, solid as a 35-degree ramp). Keg hatch, bins "
             "and the back door behind. Blank sign boards (sign_panel).")
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview(NAME, record["size_m"], shots=(("front", 322, 14), ("back", 150, 14)), middle=bl((0.0, 3.6, 0.0)))


if __name__ == "__main__":
    build()
