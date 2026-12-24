"""Oxgate's glass batch house and rail receiving shed, painted: ribbed steel, concrete and the three bins are pictures.

Run with:  python3 art/build.py oxgate_glass_batch_house_painted
Today's shape and solid (art/oxgate_glass_batch_house.py). Sand, soda ash and lime come in under the shed, whose two
ends stand open for the cars and trucks, ride the bucket leg to the top and drop into their bins. The batch man chalks
his tallies by the door and the soda ash whitens whatever it touches.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_works as ow

SZ, SH, HX = 18.0, 9.2, 18.0
Z0, Z1 = 7.0, 29.0                                # the shed's outer faces
T = 0.6
HOLE = (SZ, 7.6, 0.0, 6.8)
BINS = ((-11.2, "sand", "#b8ab90", "#d9c49a"), (0.0, "soda ash", "#9da7b0", "#eef0ee"), (11.2, "lime", "#c3bfb2", "#e8e4d4"))
BRICK, CLAD = "#7d4035", "#7a838b"


def mixing(r, door=None):
    """A wall of the mixing house: brick bays in a concrete frame over a concrete foot."""
    ow.brickband(r, 1.6, 9.6, BRICK)
    ow.concrete(r, 0.0, 1.6)
    for x in np.arange(0.0, r.mw + 0.1, r.mw / 6):
        ow.concrete(r, 0.0, 9.6, x - 0.35, x + 0.35)
        r.shade(r.box(x + 0.35, 0, x + 0.62, 9.6), "#1c100c", 0.45)
    ow.concrete(r, 8.9, 9.6)
    for k in range(6):
        x = r.mw * (k + 0.5) / 6
        if k != door:
            ow.factory_window(r, x - 1.5, 5.6, x + 1.5, 8.0, 4, 3, lit=k in (1, 4))
    for _ in range(9):
        r.drip(float(r.rng.uniform(0, r.mw)), 8.9, float(r.rng.uniform(1.5, 6)), float(r.rng.uniform(0.2, 0.7)), "#e8e2d0", 0.3)
    if door is not None:
        x = r.mw * (door + 0.5) / 6
        r.fill("#2c3136", r.box(x - 0.95, 0, x + 0.95, 2.75))
        op.door(r, x - 0.8, 0, x + 0.8, 2.6, colour="#4c5a4d", glass=False, lights=False)
        r.fill("#d9a62c", r.box(x - 1.3, 3.0, x + 1.3, 3.2))
        r.light(r.oval(x, 3.55, 0.25, 0.22), "#ffd27a")
        op.glows(r, x - 0.3, 3.3, x + 0.3, 3.8)
        for k in range(14):                                                     # the batch man's tallies
            r.fill("#e8e4d8", r.line(x + 1.5 + 0.14 * k + 0.1 * (k // 5), 1.35, x + 1.53 + 0.14 * k + 0.1 * (k // 5), 1.85, 0.035), 0.8)
    ot.foot(r, 0.4)


def steel(r, inner=False):
    ow.cladding(r, 1.4, SH, colour=CLAD if not inner else "#5b6066", bay=6.0, at=0.0, patches=2)
    ow.concrete(r, 0.0, 1.4)
    r.fill("#33383d", r.box(0, 1.36, r.mw, 1.52))
    if inner:
        r.shade(op.ramp(r.Y, 4.0, SH), "#101214", 0.6)
        for x in np.arange(3.0, r.mw, 6.0):
            r.fill("#2c3136", r.box(x - 0.15, 0, x + 0.15, SH))
        r.fill("#d9a62c", r.box(0, 1.55, r.mw, 1.75))
        r.shade(r.box(0, 0, r.mw, 3.0) * r.noise(3.0, 1.5), "#d8d0ba", 0.25)
    ot.foot(r, 0.3)


def paint(s, st):
    p = {}
    for name, door in (("mix south", 1), ("mix north", None)):
        p[name] = r = ot.block(s, name, 36.0, 9.6, wide=780)
        mixing(r, door)
    p["mix end"] = r = ot.block(s, "mix end", 26.0, 9.6, wide=560)
    mixing(r)
    p["cope"] = r = ot.strip(s, "cope", 12.0, 0.34, 40)
    r.fill("#3a3f44")
    r.light(r.box(0, 0.27, 12, 0.34), alpha=0.4)
    r.mottle(2.0, 0.2, 0.2)
    p["deck"] = r = ot.block(s, "deck", 36.6, 26.6, wide=250)
    r.fill("#7f7b72")
    r.mottle(5.0, 5.0, 0.14)
    for x, _, _, dust in BINS:
        r.fill(dust, r.oval(x + 18.3, 13.3, 7.0, 7.6, 0.9), 0.4)
    for name, label, colour, dust in BINS:
        p[label] = r = ot.block(s, label + " bin", 30.8, 16.2, wide=470)
        r.fill(colour)
        for x in np.arange(0, r.mw, 3.08):                                      # the welded staves
            r.light(r.box(x + 0.2, 0, x + 0.9, 16.2), alpha=0.22)
            r.shade(r.box(x + 2.2, 0, x + 3.08, 16.2), "#2a2a28", 0.22)
            r.shade(r.box(x, 0, x + 0.07, 16.2), "#2a2420", 0.5)
        for y in (3.6, 8.4, 13.2):
            r.fill("#363b40", r.box(0, y - 0.16, r.mw, y + 0.16))
            r.shade(r.box(0, y - 0.55, r.mw, y - 0.16), "#20180e", 0.35)
            for x in np.arange(0.3, r.mw, 1.1):
                r.drip(float(x), y - 0.16, float(r.rng.uniform(0.3, 1.9)), 0.09, ow.RUSTY, 0.5)
        r.mottle(4.0, 3.0, 0.1)
        for x in (4.0, 12.5, 21.0, 27.5):                                       # spills from the hatch: what is inside
            r.drip(x, 16.2, float(r.rng.uniform(5, 13)), float(r.rng.uniform(0.6, 1.4)), dust, 0.6)
        for x in (7.7, 23.1):                                                   # ladder and its rest
            for side in (-0.28, 0.28):
                r.fill("#2c3136", r.box(x + side - 0.04, 0, x + side + 0.04, 16.2))
            for y in np.arange(0.2, 16.2, 0.35):
                r.fill("#2c3136", r.box(x - 0.28, y, x + 0.28, y + 0.05), 0.9)
        r.fill("#eee8da", r.oval(15.4, 5.9, 0.9, 0.9))                           # the bin's colour mark for the drivers
        r.fill({"sand": "#c9903a", "soda ash": "#3f6f9a", "lime": "#4f7a4a"}[label], r.oval(15.4, 5.9, 0.65, 0.65))
    p["cone"] = r = ot.block(s, "bin top", 9.8, 9.8, wide=160)
    r.fill("#596068")
    r.mottle(2.0, 2.0, 0.16)
    r.fill("#2c3136", r.oval(4.9, 4.9, 0.9, 0.9))
    r.fill("#e4ddc8", r.oval(5.6, 4.0, 2.4, 2.0, 0.9), 0.35)
    p["pent"] = r = ot.strip(s, "gallery side", 14.0, 3.2, 36)
    ow.cladding(r, 0.0, 3.2, colour=CLAD, bay=14.0, at=0.0, patches=1)
    for x in (2.2, 6.8, 11.2):
        ow.factory_window(r, x, 1.1, x + 1.8, 2.3, 3, 2, lit=x == 6.8)
    p["pent end"] = r = ot.block(s, "gallery end", 4.4, 3.2, 36)
    ow.cladding(r, 0.0, 3.2, colour=CLAD, bay=8.0, at=4.0, patches=0)
    r.fill("#2c3136", r.box(1.5, 0.1, 2.9, 2.3))
    p["roof"] = r = ot.strip(s, "roof sheets", 12.0, 11.6, 18)
    r.fill("#43484e")
    for x in np.arange(0, 12, 0.75):
        r.shade(r.box(x, 0, x + 0.16, r.mh), "#14181c", 0.45)
        r.light(r.box(x + 0.16, 0, x + 0.3, r.mh), alpha=0.2)
    r.mottle(3.0, 3.0, 0.14)
    for x in (1.5, 5.0, 9.2):
        r.drip(x, r.mh, float(r.rng.uniform(5, 11)), 0.5, ow.RUSTY, 0.5)
    r.shade(r.noise(4.0, 2.5) ** 2, "#d8d0ba", 0.3)
    p["rafters"] = r = ot.strip(s, "roof inside", 12.0, 11.6, 12)
    r.fill("#303236")
    for x in np.arange(0, 12, 6.0):
        r.fill("#565b60", r.box(x, 0, x + 0.3, r.mh))
    for y in np.arange(0.6, r.mh, 2.4):
        r.fill("#494e53", r.box(0, y, 12, y + 0.16))
    p["shed"] = r = ot.strip(s, "shed wall", 12.0, SH, 30)
    steel(r)
    for x in (1.4, 7.4):
        ow.factory_window(r, x, 3.6, x + 3.2, 5.6, 4, 2, lit=x < 5)
    p["shed in"] = r = ot.block(s, "shed wall inside", 2 * HX - 2 * T, SH, wide=800)
    steel(r, True)
    for x in (6.0, 18.0, 30.0):
        r.light(r.oval(x, 6.4, 3.0, 2.4, 0.9), "#ffd890", 0.4)
        r.fill("#ffe4a0", r.oval(x, 6.9, 0.22, 0.16))
        op.glows(r, x - 0.3, 6.6, x + 0.3, 7.1)
    for k, c in enumerate(("#d9a62c", "#e8e4d8", "#a03c30")):                      # hard hats on their pegs
        r.fill(c, r.oval(12.0 + 0.55 * k, 2.55, 0.22, 0.17) * r.box(11.0, 2.55, 14, 3.0))
        r.fill(c, r.box(11.74 + 0.55 * k, 2.5, 12.26 + 0.55 * k, 2.57))
    r.fill("#eee8da", r.box(22.6, 2.2, 24.4, 3.4))
    for y in np.arange(2.4, 3.3, 0.2):
        r.shade(r.box(22.75, y, 24.25 - float(r.rng.uniform(0, 0.6)), y + 0.05), "#2a2c30", 0.7)
    for name, w in (("end", Z1 - Z0), ("end in", Z1 - Z0 - 2 * T)):
        inner = name == "end in"
        p[name] = r = ot.block(s, "shed " + name, w, SH, 24)
        steel(r, inner)
        mid = w / 2
        r.fill("#2c3136", r.box(mid - 4.25, 0, mid + 4.25, 7.45))
        for x in (mid - 4.2, mid + 3.8):                                        # hazard stripes on the jambs
            m = r.box(x, 0, x + 0.4, 6.8)
            r.fill("#d9a62c", m)
            r.fill("#22242a", m * (((r.Y + r.X) % 0.8) < 0.4))
        r.fill("#d9a62c", r.box(mid - 3.8, 6.8, mid + 3.8, 7.2))
        r.fill("#22242a", r.box(mid - 3.8, 6.8, mid + 3.8, 7.2) * (((r.Y + r.X) % 0.8) < 0.4))
        r.shade(r.box(mid - 3.8, 6.1, mid + 3.8, 6.8) * r.noise(0.8, 0.4), "#1c1410", 0.5)   # knocked by a tall load
    p["gable"] = r = ot.block(s, "shed gable", Z1 - Z0, 3.4, 30)
    ow.cladding(r, 0.0, 3.4, colour="#4a5056", bay=40.0, at=20.0, patches=0)
    for y in np.arange(0.7, 1.9, 0.22):
        r.fill("#1c1e20", r.box(10.0, y, 12.0, y + 0.1))
    p["reveal"] = ot.flat(s, "portal steel", "#3c4248", 0.16)
    p["apron"] = r = ot.block(s, "apron", 2 * HX - 2 * T, 6.2, wide=700)
    r.fill("#948f85")
    r.mottle(3.0, 2.0, 0.14)
    for x in np.arange(2.0, r.mw, 5.0):
        r.fill("#33373b", r.box(x, 1.4, x + 2.8, 4.8))                             # the grates over the pits
        for y in np.arange(1.6, 4.7, 0.34):
            r.fill("#7a8086", r.box(x + 0.1, y, x + 2.7, y + 0.1))
    for x, dust in ((7.0, "#d9c49a"), (18.0, "#f0f0ec"), (29.0, "#e8e4d4")):
        r.fill(dust, r.oval(x, 3.0, 3.6, 3.0, 0.9) * r.noise(0.7, 0.7), 0.75)
    p["lip"] = r = ot.strip(s, "apron lip", 6.0, 0.8, 60)
    r.fill("#8c877d")
    r.mottle(1.0, 0.3, 0.16)
    r.fill("#d9a62c", r.box(0, 0.62, 6, 0.8))
    r.shade(r.box(0, 0, 6, 0.25), "#3a3020", 0.4)
    p["leg"] = r = ot.block(s, "bucket leg", 2.6, 30.2, 20)
    r.fill("#9aa2aa")
    for y in np.arange(0, 30.2, 2.5):
        r.fill("#646c74", r.box(0, y, 2.6, y + 0.16))
        r.light(r.box(0, y + 0.16, 2.6, y + 0.24), alpha=0.4)
        r.raised(0.55, y + 0.6, 2.05, y + 1.9, 0.08)
    r.mottle(0.6, 3.0, 0.1)
    for y in (6.0, 15.5, 24.0, 30.2):
        r.drip(float(r.rng.uniform(0.3, 2.3)), y, 5.0, 0.2, ow.RUSTY, 0.6)
    r.shade(op.ramp(r.Y, 4.0, 0.0), "#d8d0ba", 0.35)
    p["duct"] = r = ot.strip(s, "duct", 6.0, 1.6, 30)
    r.fill("#8d969e")
    for x in np.arange(0, 6, 1.5):
        r.fill("#4c5358", r.box(x, 0, x + 0.14, 1.6))
    r.mottle(1.2, 0.4, 0.14)
    r.shade(r.box(0, 0, 6, 0.4), "#20242a", 0.35)
    p["dark"] = ot.flat(s, "dark steel", "#363b40", 0.16)
    p["cap"] = ot.flat(s, "roof steel", "#43484e", 0.16)
    p["mouth"] = r = ot.block(s, "belt mouth", 3.96, 4.3, 40)
    ow.belt_mouth(r)
    p["sign"] = r = ot.block(s, "sign", 14.0, 1.6, wide=420)
    ow.signboard(r)
    return p


def mixhouse(t, p, far):
    top = 9.92 if far else 9.6                                                   # (from far off the walls go up to the roof's lip, which has no strip of its own)
    t.face("south", -18, 18, 0, top, -2.0, p["mix south"], whole=True)
    t.face("north", -18, 18, 0, top, -28.0, p["mix north"], whole=True)
    for way, x in (("east", 18.0), ("west", -18.0)):
        t.face(way, -28.0, -2.0, 0, top, x, p["mix end"], whole=True)
    if far:
        t.flat_up(-18, 18, -28, -2, top, p["deck"], whole=True)
    else:
        for way, a, b, z in (("south", -18.3, 18.3, -1.7), ("north", -18.3, 18.3, -28.3), ("east", -28.3, -1.7, 18.3), ("west", -28.3, -1.7, -18.3)):
            t.face(way, a, b, 9.58, 9.92, z, p["cope"], whole=True, ground=False)
        t.flat_up(-18.3, 18.3, -28.3, -1.7, 9.92, p["deck"], whole=True)
    sides = 5 if far else 10
    for x, label, _, _ in BINS:
        sh.round_wall(t, p[label], x, -15.0, 4.9, 9.6, 25.8, sides)
        step = 2 * np.pi / sides
        for i in range(sides):                                                  # the cone, as the solid has it
            a, b = i * step, (i + 1) * step
            lo = [(x + 4.9 * np.sin(c), 25.8, -15.0 + 4.9 * np.cos(c)) for c in (a, b)]
            hi = [(x + 0.4 * np.sin(c), 27.6, -15.0 + 0.4 * np.cos(c)) for c in (b, a)]
            at = [(4.9 + 4.9 * np.sin(c), 4.9 - 4.9 * np.cos(c)) for c in (a, b)]
            top = [(4.9 + 0.4 * np.sin(c), 4.9 - 0.4 * np.cos(c)) for c in (b, a)]
            sh.shape(t, p["cone"], lo + hi, at + top, 0.95 + 0.05 * np.cos((a + b) / 2 - 0.4))
    t.box((0.0, 28.2, -15.0), (28.0, 3.2, 4.4), p["pent"], sides="SNEW", per={"E": p["pent end"], "W": p["pent end"]})
    if not far:
        t.flat_up(-14, 14, -17.2, -12.8, 26.6, p["cap"], down=True, whole=True)
    t.box((0.0, 29.95, -15.0), (28.6, 0.3, 5.0), p["cap"], sides="SNEWU" if far else "SNEWUD")


def shed(t, p, far):
    hole = [] if far else [HOLE]
    for way, z in (("south", Z1), ("north", Z0)):
        t.face(way, -HX, HX, 0, SH, z, p["shed"])
    for way, x in (("east", HX), ("west", -HX)):
        t.wall(way, x, Z0, Z1, 0, SH, p["end"], hole, Y0=0)
    for way, x, k in (("east", HX, 1), ("west", -HX, -1)):
        za, zb = (Z1, Z0) if k > 0 else (Z0, Z1)
        sh.shape(t, p["gable"], [(x, SH, za), (x, SH, zb), (x, SH + 3.4, SZ)], [(0, 0), (22, 0), (11, 3.4)])
    run = (11.0 ** 2 + 3.4 ** 2) ** 0.5
    uv = [(0, 0), (36, 0), (36, run), (0, run)]
    sh.shape(t, p["roof"], [(-HX, SH, Z1), (HX, SH, Z1), (HX, SH + 3.4, SZ), (-HX, SH + 3.4, SZ)], uv)
    sh.shape(t, p["roof"], [(HX, SH, Z0), (-HX, SH, Z0), (-HX, SH + 3.4, SZ), (HX, SH + 3.4, SZ)], uv)


def leg(t, p, far):
    t.box((17.2, 15.1, 2.0), (2.4, 30.2, 2.6), p["leg"], sides="SNEW")
    t.box((17.2, 30.45, 2.0), (3.1, 0.9, 3.2), p["cap"], sides="SNEWU" if far else "SNEWUD")
    sh.beam(t, p["duct"], (17.2, 29.6, 2.0), (10.5, 27.4, -15.0), 1.1, 1.1)
    if far:
        return
    sh.beam(t, p["duct"], (17.2, 29.6, 2.0), (0.0, 27.6, -15.0), 0.95, 0.95)
    for y in (8.0, 16.0, 24.0):
        sh.beam(t, p["dark"], (17.2, y, 2.0), (11.2, y, -10.5), 0.36, 0.36)
    sh.beam(t, p["duct"], (0.0, 1.8, SZ - 6.0), (17.2, 2.2, 2.0), 1.6, 1.4, ends=True)


def inside(t, p):
    a, c, d = HX - T, Z0 + T, Z1 - T
    for way, z in (("north", d), ("south", c)):
        t.face(way, -a, a, 0, SH, z, p["shed in"], whole=True)
    for way, x in (("east", -a), ("west", a)):
        t.wall(way, x, c, d, 0, SH, p["end in"], [HOLE], Y0=0)
    for way, x, k in (("east", -a, -1), ("west", a, 1)):
        za, zb = (d, c) if k < 0 else (c, d)
        sh.shape(t, p["gable"], [(x, SH, za), (x, SH, zb), (x, SH + 3.2, SZ)], [(0, 0), (22, 0), (11, 3.2)], 0.45)
    run = (11.0 ** 2 + 3.4 ** 2) ** 0.5
    uv = [(0, 0), (36, 0), (36, run), (0, run)]
    sh.shape(t, p["rafters"], [(HX, SH, Z1), (-HX, SH, Z1), (-HX, SH + 3.4, SZ), (HX, SH + 3.4, SZ)], uv, 0.8)
    sh.shape(t, p["rafters"], [(-HX, SH, Z0), (HX, SH, Z0), (HX, SH + 3.4, SZ), (-HX, SH + 3.4, SZ)], uv, 0.8)
    for way, x in (("east", HX), ("west", -HX)):
        cv.reveals(t, way, x, T, [HOLE], p["reveal"])
    for z0, z1, face, way in ((8.1, 14.3, 14.3, "south"), (21.7, 27.9, 21.7, "north")):
        t.flat_up(-a, a, z0, z1, 0.8, p["apron"], whole=True)
        t.face(way, -a, a, 0, 0.8, face, p["lip"])
        t.face("north" if way == "south" else "south", -a, a, 0, 0.8, z0 if way == "south" else z1, p["lip"])


def model(t, p, st, far):
    t.stretch = True
    mixhouse(t, p, far)
    shed(t, p, far)
    leg(t, p, far)
    if far:                                                                     # (the collar's outline: without it the far conveyor ends 0.9 m short of the wall)
        t.box((-18.475, 7.15, -11.0), (0.95, 4.78, 4.5), p["dark"], sides="SNUD")
        return
    ow.collar(t, p["dark"], p["mouth"], -18.0, -1, -11.0)
    t.face("south", -7.0, 7.0, 6.8, 8.4, Z1 + 0.11, p["sign"], whole=True, ground=False)
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_glass_batch_house", {"": {"seed": 1917}}, paint, model,
         "Oxgate's glass batch house, painted: three bins for sand, soda ash and lime over the brick mixing house, the "
         "bucket leg and its chutes, the conveyor mouth toward the furnace hall, and the rail receiving shed with both "
         "ends open and the grated pits on its two aprons.")
