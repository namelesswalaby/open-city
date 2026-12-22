"""Oxgate's second college: the big workshops on Workshop Road (`oxgate_college_workshops`).

90 x 40 m, one storey, three sheds from three decades that open into each other. On the west an
army surplus hangar, bought for a dollar in 1948 and walled in brick, with a bowed roof: engines,
truck lifts and the welding booths. In the middle the machine shop of 1966, a flat-roofed brick
hall with a glazed monitor along its roof, a low office and tool store in front of it. On the
east a ribbed steel shed of 2009, its roof falling to the back, where the carpentry class frames
one small house every autumn and takes it down again every spring.

Front (+Z) is the side the trucks come to, with the big doors: it faces Workshop Road. Game axes
(x, y up, z), zero at the middle of the footprint on the ground. The walls and furniture are
`Painted`'s, in lib/oc_college.py: plain shapes, their detail in one painted image outside and one inside.

    python3 build.py oxgate_college_workshops      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_college as cl
from oc_college import Painted
from oxgate_college_main_hall import COLOURS as MAIN, door, win

NAME = "oxgate_college_workshops"
COLOURS = {k: MAIN[k] for k in ("buff_brick", "buff_dark", "concrete", "glass", "roof", "plaster", "ceiling", "iron", "lamp", "sign_panel", "wood", "steel_sash")}
COLOURS.update({
    "hangar_roof": ("#8e9391", 0.6),     # galvanised sheet, gone dull
    "patch": ("#a7725a", 0.8),           # the sheets that rusted first
    "steel": ("#5a6066", 0.6),
    "siding": ("#c9cdc6", 0.5),          # the 2009 shed
    "siding_low": ("#3f6b70", 0.5),
    "metal_roof": ("#6d7a7c", 0.5),
    "door": ("#5b7a86", 0.6),
    "shop_floor": ("#83827c", 0.85),
    "paint_line": ("#d8b23a", 0.7),      # walkways and guards
    "machine": ("#4f7a63", 0.5),
    "machine_b": ("#66757f", 0.5),
    "tool_red": ("#a8362c", 0.5),
    "curtain": ("#c65a28", 0.7),         # welding curtains
    "timber": ("#c8a468", 0.8),
    "ply": ("#b98f58", 0.8),
    "zinc": ("#a2a7a5", 0.6),            # bare bright metal
    "deck": ("#b4b8b2", 0.6),            # the machine shop's ceiling
    "asphalt": ("#55575a", 0.95),
    "bottle": ("#4a6da0", 0.5),
})

Y0 = 0.04
A = (-44.6, -11.6, -19.4, 16.6)           # the hangar: x0, x1, z0, z1
B = (-11.6, 20.0, -16.8, 13.4)            # the machine shop
C = (20.0, 44.6, -14.8, 18.4)             # the steel shed
EAVE, RISE = 6.0, 5.2
BR = 7.0                                  # the machine shop's roof
CF, CB = 9.0, 5.7                         # the steel shed's eaves, front and back
T = 0.35


def arc(x, half, rise):
    """Height above the eaves of the hangar's bow at x from its middle."""
    r = (half * half + rise * rise) / (2 * rise)
    return math.sqrt(r * r - x * x) - (r - rise)


def hangar(b):
    x0, x1, z0, z1 = A
    cx, half = (x0 + x1) / 2, (x1 - x0) / 2
    b.look.update(frame="steel_sash", sill="concrete", head=None)
    b.box((cx, (Y0 - 1.5) / 2, (z0 + z1) / 2), (x1 - x0, Y0 + 1.5, z1 - z0), "concrete", solid=True, faces={"top": "shop_floor"})
    # front: one very wide door, its leaves slid back; a door for people beside it
    b.face("x", z1 - T / 2, 1, x0, x1, Y0, EAVE, "buff_brick",
           [door(-29.4, 12.0, Y0, 5.2, "void"), door(-15.0, 1.2, Y0, 2.35, "door", 1)], thick=T)
    b.box((-29.0, 5.42, z1 + 0.16), (26.6, 0.24, 0.24), "steel")                       # the door's rail
    for x, w, k in ((-38.6, 6.0, 0.12), (-20.6, 6.0, 0.12)):
        b.box((x, 2.7, z1 + k + 0.06), (w, 5.2, 0.14), "steel", solid=True, faces={"front": "hangar_leaf" if x < -30 else "hangar_leaf~", "back": "siding_low"})
    # sides and back
    b.face("z", x0 + T / 2, -1, z0, z1 - T, Y0, EAVE, "buff_brick",
           [win(z, w, 1.6, 4.4, bars=n, rails=2) for z, w, n in ((-15.8, 4.0, 3), (-10.0, 4.0, 3), (-4.4, 4.0, 3), (7.8, 5.2, 4))] + [door(1.8, 3.4, Y0, 3.8, "rolled")], thick=T)
    b.box((x0 + 0.13, 3.0, 13.4), (0.3, 2.8, 3.0), "buff_dark", faces={"left": "bricked"})                        # a window filled in
    for z in (-18.2, -12.9, -7.2, -1.2, 4.4, 11.3, 15.9):
        b.box((x0 - 0.12, EAVE / 2 - 0.2, z), (0.3, EAVE + 0.2, 0.7), "buff_dark")
    b.face("x", z0 + T / 2, -1, x0 + T, x1, Y0, EAVE, "buff_brick",
           [door(-21.4, 5.0, Y0, 4.6, "roll"), win(-39.6, 4.4, 1.6, 4.4, bars=3, rails=2), win(-31.6, 4.4, 1.6, 4.4, bars=3, rails=2), door(-14.4, 1.2, Y0, 2.35, "shut", 1)], thick=T)
    b.face("z", x1 - T / 2, 1, z0 + T, z1 - T, Y0, EAVE, "buff_brick", [door(-2.6, 6.0, Y0, 4.4, "void"), door(9.2, 1.4, Y0, 2.4, "void")], thick=T, inner="buff_brick")
    # the bowed roof, its two ends boarded with sheet
    n = 12
    us = [half * (2 * i / n - 1) for i in range(n + 1)]
    outer = [(u * (half + 0.45) / half, EAVE + arc(u, half, RISE) + 0.12) for u in us]
    inner = [(u * (half + 0.45) / half, EAVE + arc(u, half, RISE) - 0.1) for u in us]
    b.extrude([(cx, z0 - 0.4), (cx, z1 + 0.6)], outer + inner[::-1], b.m["hangar_roof"], solid=True)
    bow = [(u, EAVE + arc(u, half, RISE) - 0.05) for u in us[1:-1]]
    for za, zb in ((z0, z0 + 0.2), (z1 - 0.2, z1)):
        b.extrude([(cx, za), (cx, zb)], [(-half, EAVE), (-half + 0.01, EAVE + 0.02)] + bow + [(half - 0.01, EAVE + 0.02), (half, EAVE)], b.m["hangar_roof"], solid=True)
    for u, w in ((-6.4, 2.4), (-3.4, 3.0), (0.4, 4.0), (4.2, 3.0), (7.0, 2.0)):          # a fan of old glass in the front end
        h = arc(abs(u) + w / 2, half, RISE) - 1.1
        b.pane("x", z1 + 0.06, 1, cx + u - w / 2, cx + u + w / 2, EAVE + 0.44, EAVE + 0.5 + h, round(w / 0.8) - 1, round(h / 1.1) - 1, "steel_sash")
        b.pane("x", z1 - 0.24, -1, cx + u - w / 2, cx + u + w / 2, EAVE + 0.44, EAVE + 0.5 + h, round(w / 0.8) - 1, round(h / 1.1) - 1, "steel_sash")
    b.box((cx - 1.4, 5.86, z1 + 0.32), (9.0, 0.7, 0.1), "sign_panel")
    for z, u0, u1 in ((-8.0, 5, 6), (6.4, 8, 9), (9.0, 2, 3)):                           # patches, three winters' worth
        p, q = outer[u0], outer[u1]
        b.quad([(cx + p[0], p[1] + 0.04, z - 1.2), (cx + p[0], p[1] + 0.04, z + 1.2), (cx + q[0], q[1] + 0.04, z + 1.2), (cx + q[0], q[1] + 0.04, z - 1.2)], "patch", (0, 1, 0))
    for z, u in ((-12.0, -2.0), (0.0, 1.0), (11.0, -1.0)):
        b.drum((cx + u, z), [(EAVE + RISE - 0.1, 0.45), (EAVE + RISE + 0.7, 0.45), (EAVE + RISE + 0.75, 0.75), (EAVE + RISE + 1.15, 0.0)], 6, "steel")
    # bowstring trusses
    for z in (-15.6, -9.8, -4.0, 2.4, 8.2, 13.4):
        b.beam((x0 + T, EAVE + 0.1, z), (x1 - T, EAVE + 0.1, z), 0.16, 0.2, "steel")
        prev = None
        for u in (-11.0, -5.5, 0.0, 5.5, 11.0):
            y = EAVE + arc(u, half, RISE) - 0.12
            b.beam((cx + u, EAVE + 0.1, z), (cx + u, y, z), 0.08, 0.08, "steel")
            if prev is not None:
                b.beam((cx + prev, EAVE + 0.1, z) if u <= 0 else (cx + u, EAVE + 0.1, z), (cx + u, y, z) if u <= 0 else (cx + prev, EAVE + arc(prev, half, RISE) - 0.12, z), 0.07, 0.07, "steel")
            prev = u
        for x in (x0 + T + 0.12, x1 - T - 0.12):
            b.box((x, EAVE / 2, z), (0.24, EAVE, 0.3), "steel", solid=True)


def machine_shop(b):
    x0, x1, z0, z1 = B
    b.look.update(frame="iron", sill="concrete", head=None)
    b.box(((x0 + x1) / 2, (Y0 - 1.5) / 2, (z0 + z1) / 2), (x1 - x0, Y0 + 1.5, z1 - z0), "concrete", solid=True, faces={"top": "shop_floor"})
    b.face("x", z1 - T / 2, 1, x0, x1, Y0, 7.7, "buff_brick",
           [door(-1.4, 2.0, Y0, 2.5, "void"), door(9.6, 4.2, Y0, 4.2, "roll"), win(15.6, 5.2, 3.0, 5.6, bars=4, rails=1), win(3.2, 4.4, 4.7, 6.1, bars=3, rails=0), win(-6.6, 6.6, 4.7, 6.1, bars=5, rails=0)], thick=T)
    b.face("x", z0 + T / 2, -1, x0, x1, Y0, 7.7, "buff_brick",
           [win(x, w, 1.4, 4.6, bars=n, rails=2) for x, w, n in ((-7.4, 5.4, 4), (-0.6, 5.4, 4), (15.4, 6.6, 5))] + [door(6.8, 1.8, Y0, 2.5)], thick=T)
    for x in (-11.2, -4.0, 3.2, 10.4, 19.4):
        b.box((x, 3.7, z0 - 0.08), (0.5, 7.4, 0.26), "concrete")
    b.face("z", x0 + 0.1, -1, z0 + T, z1 - T, EAVE + 0.3, 7.7, "buff_brick", thick=0.2, inner=None)
    b.face("z", x1 - T / 2, 1, z0 + T, z1 - T, Y0, 7.7, "buff_brick", [door(0.6, 5.0, Y0, 4.4, "void")], thick=T, inner="buff_brick")
    b.ring(x0, x1, z0, z1, 7.7, 7.85, 0.06, "concrete")
    mo = (-7.6, 14.0, -8.6, -2.6)                        # the monitor's opening, nearer the back
    b.floor(x0 + 0.2, x1 - T, z0 + T, z1 - T, BR, "roof", holes=[mo], thick=0.3, under="deck")
    mx0, mx1, mz0, mz1 = mo
    for z, s in ((mz0, -1), (mz1, 1)):
        b.face("x", z + s * 0.1, s, mx0 - 0.2, mx1 + 0.2, BR - 0.3, 9.7, "steel", [win((mx0 + mx1) / 2, mx1 - mx0 - 0.4, 7.7, 9.3, bars=11, rails=0)], thick=0.2, inner=None)
    for x, s in ((mx0, -1), (mx1, 1)):
        b.box((x + s * 0.1, (BR - 0.3 + 9.7) / 2, (mz0 + mz1) / 2), (0.2, 9.7 - BR + 0.3, mz1 - mz0), "steel", solid=True)
    b.box(((mx0 + mx1) / 2, 9.8, (mz0 + mz1) / 2), (mx1 - mx0 + 1.2, 0.22, mz1 - mz0 + 1.2), "roof", solid=True, faces={"bottom": "deck"})
    for x in (-4.4, 2.8, 10.0, 16.6):                    # roof beams on pairs of columns
        b.beam((x, 6.45, z0 + T), (x, 6.45, z1 - T), 0.24, 0.5, "steel")
        for z in ((-9.0, 3.4) if x != 10.0 else (-9.0, 4.4)):
            b.box((x, 3.1, z), (0.28, 6.2, 0.28), "steel", solid=True)
            b.box((x, 0.6, z), (0.4, 1.2, 0.4), "paint_line")
    b.box((15.6, BR + 0.7, 8.4), (2.6, 1.4, 2.0), "steel", solid=True)
    b.box((-9.0, BR + 0.45, 10.0), (1.2, 0.9, 1.2), "steel")

    # the office and tool store in front, low, with the way in for people
    ox0, ox1, oz1 = -11.6, 5.0, 18.6
    b.box(((ox0 + ox1) / 2, (Y0 - 1.5) / 2, (z1 + oz1) / 2), (ox1 - ox0, Y0 + 1.5, oz1 - z1), "concrete", solid=True, faces={"top": "shop_floor"})
    b.look.update(frame="door", sill="concrete", head=None, door="tool_red")
    t = 0.3
    b.face("x", oz1 - t / 2, 1, ox0, ox1, Y0, 3.9, "buff_dark", [door(-1.4, 1.8, Y0, 2.4), win(-7.4, 5.6, 1.1, 2.7, bars=3, rails=0), win(2.4, 2.6, 1.1, 2.7, bars=1, rails=0)], thick=t)
    b.face("z", ox0 + t / 2, -1, z1 + 3.2, oz1 - t, Y0, 3.9, "buff_dark", thick=t)
    b.face("z", ox1 - t / 2, 1, z1, oz1 - t, Y0, 3.9, "buff_dark", [win(16.0, 1.6, 1.1, 2.7, bars=1, rails=0)], thick=t)
    b.box(((ox0 + ox1) / 2 + 0.2, 4.02, (z1 + oz1) / 2 + 0.2), (ox1 - ox0 + 0.6, 0.26, oz1 - z1 + 0.6), "concrete", solid=True, faces={"top": "roof"})
    b.box((-1.4, 3.0, oz1 + 0.5), (3.6, 0.16, 1.1), "concrete", solid=True)
    b.box((-1.4, 3.42, oz1 + 0.06), (4.6, 0.5, 0.08), "sign_panel")
    b.wall("z", -3.0, z1, oz1 - t, 3.85, "plaster", gaps=[(15.0, 1.1, Y0, 2.3)], bottom=Y0)
    b.wall("z", 0.4, z1, oz1 - t, 3.85, "plaster", gaps=[(17.2, 1.1, Y0, 2.3)], bottom=Y0)
    b.table(-7.6, 15.6, 1.8, 0.9, Y0)
    b.chair(-7.6, 14.7, Y0, "+z", "tool_red")
    b.box((-10.6, 0.95, 17.6), (1.0, 1.8, 0.7), "machine_b", solid=True, faces={"front": "lockers", "back": "lockers"})
    for z in (14.2, 15.4):                                # the tool store's racks
        b.shelf(3.0, z, 3.0, 0.5, 2.0, Y0, "steel", ("tool_red", "machine_b", "paint_line"))


def steel_shed(b):
    x0, x1, z0, z1 = C
    t = 0.24
    top = lambda z: CB + (CF - CB) * (z - z0) / (z1 - z0)
    b.look.update(frame="siding_low", sill=None, head=None, door="siding_low")
    b.box(((x0 + x1) / 2, (Y0 - 1.5) / 2, (z0 + z1) / 2), (x1 - x0, Y0 + 1.5, z1 - z0), "concrete", solid=True, faces={"top": "shop_floor"})
    b.face("x", z1 - t / 2, 1, x0, x1, Y0, CF - 0.02, "siding", [door(26.0, 5.0, Y0, 5.4, "roll"), door(33.6, 5.0, Y0, 5.4, "rolled"), door(40.4, 1.2, Y0, 2.35, "door", 1), win(33.0, 17.0, 6.6, 7.8, bars=9, rails=0)], thick=t, inner="siding")
    b.face("x", z0 + t / 2, -1, x0, x1, Y0, CB - 0.02, "siding", [door(24.6, 1.2, Y0, 2.35, "shut", 1), win(35.0, 6.0, 3.4, 4.6, bars=3, rails=0)], thick=t, inner="siding")
    b.face("z", x1 - t / 2, 1, z0 + t, z1 - t, Y0, CB - 0.02, "siding", [door(-6.6, 3.6, Y0, 4.0, "roll"), win(6.0, 9.0, 3.4, 4.6, bars=5, rails=0)], thick=t, inner="siding")
    for x in (x1 - t / 2, x0 + t / 2):                      # the sides over the back eaves' height
        b.slab([(x - t / 2, z0 + t), (x + t / 2, z0 + t), (x + t / 2, z1 - t), (x - t / 2, z1 - t)], CB - 0.02, CB, "siding_up", solid=True,
               top_y=[top(z0 + t), top(z0 + t), top(z1 - t), top(z1 - t)], bottom_y=[CB - 0.02] * 4)
    b.face("z", x0 + t / 2, -1, z1 - 5.0, z1 - t, Y0, CB - 0.02, "siding", thick=t, inner="siding")
    s = (CF - CB) / (z1 - z0)
    b.slab([(x0 - 0.1, z0 - 0.5), (x1 + 0.4, z0 - 0.5), (x1 + 0.4, z1 + 0.9), (x0 - 0.1, z1 + 0.9)], CB, CF, "metal_roof", solid=True,
           top_y=[CB + 0.22 - s * 0.5] * 2 + [CF + 0.22 + s * 0.9] * 2, bottom_y=[CB - s * 0.5] * 2 + [CF + s * 0.9] * 2)
    for z in (-9.4, -3.6, 2.2, 8.0, 13.8):                 # portal frames
        for x in (x0 + 0.42, x1 - 0.42):
            b.box((x, top(z) / 2 - 0.1, z), (0.3, top(z) - 0.2, 0.24), "siding_low", solid=True)
        b.beam((x0 + 0.3, top(z) - 0.32, z), (x1 - 0.3, top(z) - 0.32, z), 0.2, 0.5, "siding_low")
    b.box((37.4, 6.2, z1 + 0.08), (5.0, 0.6, 0.06), "sign_panel")


def engines_and_welding(b):
    """What is in the hangar."""
    # a yellow walkway from the door through to the machine shop
    for x0, x1, z0, z1 in ((-29.9, -29.75, -2.0, 16.2), (-27.1, -26.95, 0.0, 16.2), (-26.95, -11.7, -0.15, 0.0), (-29.75, -11.7, -2.0, -1.85)):
        b.box(((x0 + x1) / 2, Y0 + 0.006, (z0 + z1) / 2), (x1 - x0, 0.012, z1 - z0), "paint_line")
    for x, z in ((-36.6, 8.6), (-20.2, 8.0)):               # two-post lifts
        for dx in (-1.5, 1.5):
            b.box((x + dx, 1.6, z), (0.35, 3.2, 0.45), "tool_red", solid=True)
            for dz in (-0.9, 0.9):
                b.beam((x + dx, 0.24, z), (x + dx * 0.45, 0.24, z + dz), 0.14, 0.12, "steel")
        b.box((x, 3.25, z), (3.4, 0.14, 0.3), "steel")
    b.box((-36.6, 0.6, 2.4), (1.0, 0.9, 1.4), "engine", solid=True)              # an engine on a stand
    b.box((-36.6, 1.2, 2.4), (0.7, 0.4, 1.1), "engine")
    b.table(-43.2, 4.2, 0.9, 5.6, Y0, high=0.92)
    b.table(-43.2, 11.6, 0.9, 4.2, Y0, high=0.92)
    for z in (-6.0, 13.0):
        b.box((-43.7, 0.75, z), (0.6, 1.4, 1.2), "tool_red", solid=True, faces={"right": "drawers"})            # tool chests
    # welding booths along the back, each with a bench and a curtain half drawn
    for i in range(5):
        x = -43.6 + i * 3.6
        b.box((x, 1.25, -16.6), (0.1, 2.3, 4.6), "steel", solid=True)
        if i < 4:
            b.box((x + 1.8, 0.5, -18.0), (1.6, 0.9, 0.9), "iron", solid=True)
            w = (1.4, 2.2, 0.9, 1.8)[i]
            b.box((x + w / 2 + 0.1, 1.3, -14.4), (w, 1.9, 0.05), "curtain")
            b.box((x + 1.8, 2.36, -14.4), (3.5, 0.06, 0.06), "steel")
            b.beam((x + 1.8, 1.9, -18.4), (x + 1.8, 6.6, -18.4), 0.3, 0.3, "zinc")
    for x in (-27.8, -27.3, -26.8):                         # gas bottles, chained
        b.drum((x, -18.6), [(Y0, 0.16), (1.35, 0.16), (1.5, 0.07), (1.62, 0.07)], 5, "bottle", solid_r=0.15)
    # a travelling hoist across the shop
    for x in (-43.9, -12.4):
        b.beam((x, 5.2, -13.6), (x, 5.2, 14.6), 0.24, 0.4, "paint_line")
    b.beam((-43.9, 5.5, -7.0), (-12.4, 5.5, -7.0), 0.4, 0.5, "paint_line")
    b.box((-23.0, 5.1, -7.0), (0.8, 0.5, 0.7), "steel")
    b.beam((-23.0, 5.0, -7.0), (-23.0, 3.3, -7.0), 0.04, 0.04, "iron")
    b.box((-23.0, 3.2, -7.0), (0.18, 0.3, 0.12), "tool_red")
    b.box((-21.0, 0.6, -7.4), (2.6, 1.1, 1.8), "engine", solid=True)              # a gearbox waiting under it
    b.shelf(-13.0, -11.6, 0.9, 6.0, 2.4, Y0, "steel", ("machine_b", "patch", "steel"))
    b.lights([(-36.0, 4.0), (-28.0, -9.0), (-20.0, 4.0), (-36.0, -9.0)], 5.95, 0.9, 0.9)


def lathes(b):
    """What is in the machine shop."""
    def lathe_(x, z, m):
        b.box((x, 0.45, z), (2.4, 0.8, 0.7), m, solid=True, faces={"front": "lathe" if m == "machine" else "lathe_b", "back": "lathe~" if m == "machine" else "lathe_b~"})
        b.box((x - 0.85, 1.12, z), (0.7, 0.56, 0.6), m, solid=True, faces={"front": "head" if m == "machine" else "head_b", "right": "chuck"})
        b.box((x + 0.9, 1.02, z), (0.4, 0.34, 0.4), m)
        b.box((x + 0.2, 0.95, z), (1.4, 0.14, 0.4), "zinc")
    for x, z, m in ((-8.4, -13.0, "machine"), (-8.4, -10.2, "machine"), (-0.8, -13.0, "machine"), (-0.8, -10.0, "machine_b"), (6.2, -11.8, "machine"), (-8.4, -5.4, "machine_b"), (-1.0, -5.4, "machine")):
        lathe_(x, z, m)
    for x, z in ((13.0, -13.6), (16.4, -13.6), (13.4, -9.4)):   # milling machines
        b.box((x, 0.55, z), (0.9, 1.1, 1.0), "machine", solid=True, faces={"front": "head"})
        b.box((x, 1.2, z + 0.1), (1.5, 0.16, 0.5), "zinc")
        b.box((x, 1.5, z - 0.4), (0.5, 1.9, 0.45), "machine", solid=True)
        b.box((x, 2.2, z), (0.45, 0.6, 1.1), "machine")
        b.box((x, 1.7, z + 0.25), (0.14, 0.5, 0.14), "iron")
    for x in (-9.0, -6.4, 0.6):                                 # fitters' benches with a vice at each end
        b.table(x, 5.4, 1.2, 4.6, Y0, high=0.88)
        for dz in (-1.8, 1.7):
            b.box((x + 0.35, 1.02, 5.4 + dz), (0.24, 0.26, 0.4), "machine_b")
    b.box((16.6, 1.1, 5.4), (4.4, 2.1, 2.0), "machine_b", solid=True, faces={"front": "cutter"})               # the cutting machine the state paid for
    b.box((13.7, 1.4, 6.6), (0.5, 1.0, 0.3), "iron", solid=True, faces={"front": "screen"})
    b.shelf(19.0, 10.6, 0.8, 3.6, 2.6, Y0, "steel", ("zinc", "steel", "patch"))   # bar stock
    b.box((7.0, 1.2, 3.6), (0.1, 2.2, 4.0), "wood", solid=True, faces={"left": "notices", "right": "notices"})
    b.lights([(-7.6, 9.0), (2.0, 9.0), (6.4, 0.6), (-8.0, 0.6), (13.4, 0.6), (13.4, 9.0)], 6.1, 1.8, 0.3)


def carpentry(b):
    """What is in the steel shed: this year's house, up to its roof."""
    hx0, hx1, hz0, hz1, f = 31.0, 39.6, -2.4, 6.2, 0.34
    b.box(((hx0 + hx1) / 2, (Y0 + f) / 2, (hz0 + hz1) / 2), (hx1 - hx0, f - Y0, hz1 - hz0), "ply", solid=True)
    b.slab([(33.4, hz1), (35.0, hz1), (35.0, hz1 + 0.9), (33.4, hz1 + 0.9)], 0.0, f, "timber", solid=True, top_y=[f, f, Y0, Y0], bottom_y=[0.0] * 4)
    top = f + 2.5
    def studs(along, at, a, c, gaps=(), sheet=()):
        n = round((c - a) / 0.61)
        for i in range(n + 1):
            u = a + (c - a) * i / n
            if not any(g0 < u < g1 for g0, g1 in gaps):
                b.on(along, at, 0.0, u, (f + top) / 2, 0.05, top - f, 0.1, "timber")
        for y in (f + 0.03, top, top + 0.05):
            for u0, u1 in ([(a, c)] if y > 1 else [(a, gaps[0][0]), (gaps[0][1], c)] if gaps else [(a, c)]):
                b.on(along, at, 0.0, (u0 + u1) / 2, y, u1 - u0, 0.05, 0.12, "timber")
        for u0, u1 in sheet:
            b.on(along, at, 0.08, (u0 + u1) / 2, (f + top) / 2, u1 - u0, top - f, 0.03, "ply")
        for u0, u1 in ([(a, gaps[0][0]), (gaps[0][1], c)] if gaps else [(a, c)]):
            b.on(along, at, 0.0, (u0 + u1) / 2, (f + top) / 2, u1 - u0, top - f, 0.12, b.first, solid=True, seen=False)
    studs("x", hz1, hx0, hx1, gaps=[(33.5, 34.9)], sheet=[(hx0, 33.4), (37.2, hx1)])
    studs("x", hz0, hx0, hx1)
    studs("z", hx1, hz0, hz1, sheet=[(1.0, 4.6)])
    studs("z", hx0, hz0, hz1)
    studs("z", 36.2, hz0, 2.4)
    for i in range(6):                                          # roof trusses, the last two not up yet
        z = hz0 + 0.1 + i * 1.22
        b.bar((hx0 - 0.4, top + 0.08, z), (35.3, top + 1.75, z), 0.05, 0.14, "timber")
        b.bar((hx1 + 0.4, top + 0.08, z), (35.3, top + 1.75, z), 0.05, 0.14, "timber")
        b.bar((hx0 - 0.3, top + 0.12, z), (hx1 + 0.3, top + 0.12, z), 0.05, 0.12, "timber")
    for i in range(2):
        b.bar((29.6 - 0.12 * i, 0.12, -2.0), (29.9 - 0.12 * i, 0.12, 6.4), 0.05, 0.14, "timber")
    # saws, benches, the wood store
    for x, z in ((24.6, 7.4), (24.6, 1.6)):
        b.table(x, z, 1.7, 1.2, Y0, top="zinc", high=0.88)
        b.box((x, 1.0, z), (0.04, 0.22, 0.4), "iron")
    for x in (24.0, 27.6):
        b.table(x, -4.4, 1.4, 3.0, Y0, top="timber", high=0.86)
    for y in (0.35, 1.35, 2.35):
        b.box((31.6, y, -13.4), (9.6, 0.44, 1.3), "timber", faces={"front": "boards", "back": "boards"})
        b.box((31.6, y - 0.29, -13.4), (10.0, 0.12, 1.5), "steel")
    for x in (26.7, 31.6, 36.5):
        b.box((x, 1.5, -13.4), (0.14, 3.0, 1.6), "steel")
    b.hit((31.6, 1.5, -13.4), (10.0, 3.0, 1.6))
    b.box((42.6, 0.6, 12.4), (1.3, 1.1, 2.6), "ply", solid=True)
    b.lights([(26.0, 6.0), (26.0, -6.0), (41.6, 6.0)], 5.6, 0.4, 2.2)


def yard(b):
    b.slab([(-44.6, 16.6), (-11.6, 16.6), (-11.6, 18.6), (5.0, 18.6), (5.0, 13.4), (20.0, 13.4), (20.0, 18.4), (44.6, 18.4), (44.6, 20.0), (-44.6, 20.0)], -0.12, 0.03, "asphalt")
    for x in (-35.9, -22.9, 7.2, 12.0, 23.2, 28.8):
        b.drum((x, 19.2 if x < 0 or x > 20 else 14.6), [(0.0, 0.11), (1.0, 0.11), (1.05, 0.0)], 6, "paint_line", solid_r=0.11)
    b.box((16.4, 0.75, 15.4), (3.6, 1.5, 2.0), "tool_red", solid=True)                 # the scrap bin
    b.box((16.4, 1.51, 15.4), (3.3, 0.06, 1.7), "patch")
    # behind: the sawdust blower and its bag, steel in a rack, a fenced gas store
    b.box((41.6, 0.9, -16.4), (1.6, 1.8, 1.6), "machine_b", solid=True, faces={"back": "vent", "front": "vent"})
    b.drum((38.4, -16.8), [(0.8, 0.3), (2.6, 1.15), (5.4, 1.15), (5.9, 0.4), (6.3, 0.4)], 8, "zinc", solid_r=0.8)
    for dx, dz in ((-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)):
        b.beam((38.4 + dx, 0.0, -16.8 + dz), (38.4 + dx, 2.6, -16.8 + dz), 0.1, 0.1, "steel")
    b.beam((38.4, 6.1, -16.8), (41.6, 3.9, -14.9), 0.5, 0.5, "zinc")
    for i, y in enumerate((0.5, 1.1, 1.7)):
        b.box((2.0 + 0.3 * i, y, -18.6), (8.4 - 0.8 * i, 0.16, 0.9), "steel")
    for x in (-1.4, 2.0, 5.2):
        b.box((x, 1.0, -18.6), (0.12, 2.0, 1.1), "iron")
    b.hit((2.0, 1.0, -18.6), (8.6, 2.0, 1.1))
    b.box((14.6, 1.1, -18.6), (4.0, 2.2, 2.2), "steel", solid=True)
    b.box((14.6, 2.25, -18.6), (4.2, 0.1, 2.4), "roof")


def build():
    c = {k: v[0] for k, v in COLOURS.items()}
    paint = {"hangar_leaf": cl.hangar_leaf(c["door"]), "bricked": cl.bricked(c["buff_dark"]), "patch": cl.plain(c["patch"], (2.4, 2.4), 0.2), "door": cl.plain(c["door"]),
             "siding_up": ("strip", 1.0, cl._sheet(c["siding"], 0.3, 0.0), "world"), "lockers": cl.lockers(c["machine_b"]), "engine": cl.engine(c["machine_b"]),
             "drawers": cl.drawers(c["tool_red"]), "books": cl.bins(c["steel"]), "lathe": cl.lathe(c["machine"]), "lathe_b": cl.lathe(c["machine_b"]),
             "head": cl.head(c["machine"]), "head_b": cl.head(c["machine_b"]), "chuck": cl.chuck(c["machine_b"]), "cutter": cl.cutter(c["machine_b"]),
             "screen": cl.screen(), "notices": cl.notices(), "boards": cl.frame_ends(c["timber"]), "timber": cl.wood(c["timber"]), "ply": cl.wood(c["ply"]),
             "curtain": cl.curtain(c["curtain"]), "vent": cl.vent(c["machine_b"]), "tool_red": cl.plain(c["tool_red"], wear=0.12)}
    b = Painted(NAME, COLOURS, "buff_brick", seed=66, paint=paint, window="hall", inside=(1024, 1024),
                indoors=[(A[0] + 0.1, A[1], A[2] + 0.1, A[3] - 0.1, -0.1, EAVE + RISE + 0.2), (B[0], B[1], B[2] + 0.1, B[3] - 0.1, -0.1, BR - 0.05),
                         (-7.6, 14.0, -8.6, -2.6, 6.5, 9.75), (C[0], C[1] - 0.1, C[2] + 0.1, C[3] - 0.1, -0.1, CF + 0.2), (-11.5, 4.9, 13.2, 18.5, -0.1, 3.95)])
    for part in (hangar, machine_shop, steel_shed, engines_and_welding, lathes, carpentry, yard):
        part(b)
    b.finish("Oxgate's second college, the big workshops. 90 x 40 m, one storey, three sheds that open into each other: a surplus "
             "hangar of 1948 with a bowed roof 11.3 m high and a 12 m door (truck lifts, welding booths, a hoist), the machine shop of 1966 "
             "under a glazed monitor (lathes, mills, benches) with an office and tool store in front, and a ribbed steel shed of 2009 with a "
             "half-framed house in it. Front (+Z), with the truck doors, is the Workshop Road side. People's doors 1.2 to 1.8 m; vehicle "
             "doors 12.0, 5.0, 5.0, 4.2 and 3.6 m wide stand open. Blank sign boards (sign_panel).",
             middle=(0.0, 4.0, 0.0), shots=(("front", 28, 22), ("back", 212, 24)))


if __name__ == "__main__":
    build()
