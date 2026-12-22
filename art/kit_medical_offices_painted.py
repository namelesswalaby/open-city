"""The kit medical offices, painted: today's shape and solid (art/kit_medical_offices.py).

Run with:  python3 art/build.py kit_medical_offices_painted
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_trade as ot

F = 0.04
BRICK, PRECAST, TEAL, BRONZE = "#b9895a", "#d9d2c3", "#2f7d7c", "#4a3f34"


def ribbon(r, x0, x1, y0, y1):
    r.fill(PRECAST, r.box(x0 - 0.1, y0 - 0.16, x1 + 0.1, y1 + 0.16))
    r.shade(r.box(x0 - 0.1, y0 - 0.34, x1 + 0.1, y0 - 0.16), "#6a5040", 0.5)
    ot.glazing(r, x0, y0, x1, y1, max(2, int((x1 - x0) // 2.8)), BRONZE)


def paint(s, st):
    p = {}
    r = p["wing"] = ot.block(s, "wing", 33.5, 9.0, 26)
    op.brick(r, BRICK)
    for y0, y1 in ((1.05, 3.45), (5.35, 7.65)):
        ribbon(r, 2.0, 31.8, y0, y1)
    r.fill(TEAL, r.box(0, 4.06, 33.5, 4.30))
    ot.foot(r)
    r = p["centre"] = ot.block(s, "over the doors", 13.0, 5.05, 40)                 # y from 3.95
    r.fill(PRECAST)
    r.mottle(1.5, 0.8, 0.04)
    for y in (3.95, 4.5):
        r.shade(r.box(0, y, 13, y + 0.05), "#8a7a68", 0.5)
    r.fill(TEAL, r.box(0, 0.11, 13, 0.35))
    r.fill("#8a8276", r.box(0.4, 0.42, 12.6, 1.52))
    r.fill("#ebe5d8", r.box(0.5, 0.52, 12.5, 1.42))
    r.shade(r.box(0.5, 1.3, 12.5, 1.42), "#8a7a68", 0.45)
    ribbon(r, 1.3, 11.7, 1.65, 3.70)
    r = p["end"] = ot.block(s, "end wall", 35.28, 9.0, 24)
    op.brick(r, BRICK)
    for y0, y1 in ((1.05, 3.45), (5.35, 7.65)):
        ribbon(r, 17.64 - 15.5, 17.64 + 15.5, y0, y1)
    ot.foot(r)
    r = p["entry"] = ot.block(s, "entry", 13.4, 4.05, 40)
    r.fill(PRECAST)
    r.mottle(1.0, 0.8, 0.04)
    for c in (2.8, 10.6):
        ot.glazing(r, c - 1.1, 0.30, c + 1.1, 3.40, 2, BRONZE)
    ot.glazing(r, 5.4, F + 2.62, 8.0, 3.40, 3, BRONZE)
    r.fill(BRONZE, r.box(5.28, 0, 8.12, F + 2.62))
    ot.under(r, 0.6, 0.9)
    r = p["porch"] = ot.block(s, "porch side", 1.6, 3.95, 40)
    r.fill(PRECAST)
    r.mottle(0.6, 0.8, 0.05)
    ot.foot(r)
    ot.under(r, 0.6, 0.8)
    r = p["soffit"] = ot.block(s, "porch ceiling", 13.0, 1.6, 24)
    r.fill("#c9c1b0")
    r.fill("#fff0c8", r.box(4.2, 0.55, 8.8, 1.0))
    r = p["column"] = ot.block(s, "column", 0.44, 3.95, 40)
    r.fill(PRECAST)
    r.mottle(0.2, 0.6, 0.05)
    ot.foot(r)
    p["cope"] = ot.flat(s, "coping", "#c4bcab", 0.06)
    r = p["roof"] = ot.block(s, "roof", 79.3, 35.3, 7)
    r.fill("#55585c")
    r.mottle(3.0, 3.0, 0.1, warm=False)
    p["door"] = r = ot.block(s, "glass door leaf", 1.08, 2.42, 50)
    op.door(r, 0.04, 0.02, 1.04, 2.38, colour="#3e464e", lights=False)

    # indoors
    r = p["inner"] = ot.strip(s, "waiting room wall", 12.0, 4.15, 34)
    r.fill("#e6e2d6")
    r.mottle(1.2, 0.9, 0.04)
    r.fill(TEAL, r.box(0, 0.95, 12, 1.10))
    r.fill("#cfc8b6", r.box(0, 0, 12, 0.95))
    r.fill("#8c5c38", r.box(0, 0, 12, 0.14))
    ot.under(r, 0.5)
    r = p["suites"] = ot.block(s, "suite doors wall", 32.08, 4.15, 24)             # the doors at z -8.5, 0, 8.5
    r.fill("#e6e2d6")
    r.mottle(1.2, 0.9, 0.04)
    r.fill("#cfc8b6", r.box(0, 0, 32.08, 0.95))
    r.fill(TEAL, r.box(0, 0.95, 32.08, 1.10))
    r.fill("#8c5c38", r.box(0, 0, 32.08, 0.14))
    for z in (-8.5, 0.0, 8.5):
        c = 16.04 + z
        r.fill("#cfc8b6", r.box(c - 0.82, 0, c + 0.82, 2.42))
        r.fill("#4e3322", r.box(c - 0.70, 0, c + 0.70, 2.30))
        r.raised(c - 0.55, 0.25, c + 0.55, 1.0, 0.05, sunk=True)
        r.raised(c - 0.55, 1.2, c + 0.55, 2.1, 0.05, sunk=True)
        r.fill("#c29b48", r.box(c + 0.45, 1.05, c + 0.58, 1.12))
        r.fill("#ece6d4", r.box(c + 0.95, 1.5, c + 1.35, 1.8))
    ot.under(r, 0.5)
    r = p["inside entry"] = ot.block(s, "entry inside", 13.0, 4.15, 34)
    r.fill("#e6e2d6")
    for c in (2.6, 10.4):
        ot.glazing(r, c - 1.1, 0.26, c + 1.1, 3.36, 2, BRONZE, day=True)
    ot.glazing(r, 5.2, 2.58, 7.8, 3.36, 3, BRONZE, day=True)
    ot.under(r, 0.5)
    r = p["floor"] = ot.block(s, "floor", 25.76, 35.28, 16)
    r.fill("#ded6c6")
    r.mottle(0.9, 0.9, 0.07)
    for i in range(1, 22):
        r.shade(r.box(i * 1.2, 0, i * 1.2 + 0.04, 35.28), "#8a7a68", 0.3)
    for i in range(1, 30):
        r.shade(r.box(0, i * 1.2, 25.76, i * 1.2 + 0.04), "#8a7a68", 0.3)
    for x, z in ((-7.8, 7.2), (-7.8, -7.2), (7.6, 9.6), (7.6, -9.6)):              # the carpet under each group
        u, v = 12.88 + x, 17.64 - z
        r.fill("#5f7f86", r.box(u - 2.3, v - 2.2, u + 2.3, v + 2.2))
        r.raised(u - 2.15, v - 2.05, u + 2.15, v + 2.05, 0.12, lit="#8fb0b4", dark="#3f5a60")
    r = p["ceiling"] = ot.block(s, "ceiling", 25.76, 35.28, 10)
    r.fill("#ece8dc")
    for i in range(1, 22):
        r.shade(r.box(i * 1.2, 0, i * 1.2 + 0.05, 35.28), "#8a8a80", 0.3)
    for x in (-7.0, 0.0, 7.0):
        for z in (-11.0, 0.0, 11.0):
            u, v = 12.88 + x, 17.64 - z
            r.light(r.box(u - 1.5, v - 1.5, u + 1.5, v + 1.5, 0.3), "#fff0c0", 0.4)
            r.fill("#fff4d0", r.box(u - 1.2, v - 1.2, u + 1.2, v + 1.2))
    r = p["desk"] = ot.block(s, "reception desk", 6.8, 1.04, 48)
    r.fill("#5a3a26")
    r.mottle(1.0, 0.2, 0.1)
    for i in range(6):
        r.raised(0.1 + 1.12 * i, 0.14, 0.1 + 1.12 * i + 1.0, 0.86, 0.05, sunk=True)
    p["walnut"] = r = ot.flat(s, "walnut", "#4e3322", 0.1)
    p["top"] = ot.flat(s, "desk top", PRECAST, 0.08)
    p["chair"] = r = ot.block(s, "chair", 0.78, 0.84, 56)
    r.fill(TEAL)
    r.mottle(0.3, 0.3, 0.08)
    r.shade(r.box(0, 0.40, 0.78, 0.46), "#10302e", 0.7)
    r.shade(r.box(0.08, 0, 0.70, 0.22), "#10302e", 0.8)
    p["seat"] = ot.flat(s, "chair seat", "#3b908d", 0.1)
    p["planter"] = ot.flat(s, "planter", "#c4bcab", 0.1)
    p["leaves"] = r = ot.block(s, "plant", 0.86, 0.56, 56)
    r.fill("#3d6b3c")
    r.fill("#27472a", r.noise(0.12, 0.1) > 0.6)
    r.fill("#6f9a4e", r.noise(0.1, 0.09) > 0.66)
    return p


def model(t, p, st, far):
    for sgn, way in ((1, "south"), (-1, "north")):
        z = sgn * 18.0
        t.face(way, -40, -6.5, 0, 9.0, z, p["wing"], whole=True)
        t.face(way, 6.5, 40, 0, 9.0, z, p["wing"], whole=True)
        t.face(way, -6.5, 6.5, 3.95, 9.0, z, p["centre"], whole=True, ground=False)
        zi = sgn * 16.4
        if far:
            t.face(way, -6.5, 6.5, 0, 3.95, z, p["entry"], whole=True)
            continue
        t.wall(way, zi, -6.14, 6.14, F, 3.95, p["entry"], [(0.0, 2.6, F, F + 2.5)], Y0=0)
        za, zb = min(zi, z), max(zi, z)
        t.face("east", za, zb, F, 3.95, -6.14, p["porch"], whole=True)
        t.face("west", za, zb, F, 3.95, 6.14, p["porch"], whole=True)
        t.face("west", za, zb, F, 3.95, -6.5, p["porch"], whole=True)             # their other sides, in the waiting room
        t.face("east", za, zb, F, 3.95, 6.5, p["porch"], whole=True)
        t.flat_up(-6.5, 6.5, za, zb, F, p["cope"], whole=True)
        t.flat_up(-6.5, 6.5, za, zb, 3.95, p["soffit"], down=True, whole=True)
        for x in (-5.8, -2.5, 2.5, 5.8):
            t.box((x, (F + 3.95) / 2, sgn * 17.7), (0.44, 3.91, 0.44), p["column"], sides="SNEW")
        z0, z1 = min(sgn * 16.04, zi), max(sgn * 16.04, zi)
        for x, side in ((-1.3, "east"), (1.3, "west")):
            t.face(side, z0, z1, F, F + 2.5, x, p["walnut"], whole=True)
        t.flat_up(-1.3, 1.3, z0, z1, F + 2.5, p["walnut"], down=True, whole=True)
    for way, x in (("east", 40.0), ("west", -40.0)):
        t.face(way, -17.64, 17.64, 0, 9.0, x, p["end"], whole=True)
        for a0, a1 in ((-18, -17.64), (17.64, 18)):
            t.face(way, a0, a1, 0, 9.0, x, p["cope"], whole=True)
    ot.parapet(t, p, -40, 40, -18, 18, 8.69, 9.2, 0.41, p["roof"], p["cope"], p["cope"])
    for way, z in (("south", 18.0), ("north", -18.0)):
        t.face(way, -40, 40, 9.0, 9.2, z, p["cope"], whole=True, ground=False)
    for way, x in (("east", 40.0), ("west", -40.0)):
        t.face(way, -18, 18, 9.0, 9.2, x, p["cope"], whole=True, ground=False)
    if far:
        return

    t.inside()
    t.flat_up(-12.88, 12.88, -17.64, 17.64, F + 0.02, p["floor"], whole=True)
    t.flat_up(-12.88, 12.88, -17.64, 17.64, 4.15, p["ceiling"], down=True, whole=True)
    t.face("east", -16.04, 16.04, F, 4.15, -12.88, p["suites"], whole=True)
    t.face("west", -16.04, 16.04, F, 4.15, 12.88, p["suites"], whole=True)
    for way, x in (("east", -12.88), ("west", 12.88)):
        for a0, a1 in ((-17.64, -16.04), (16.04, 17.64)):
            t.face(way, a0, a1, F, 4.15, x, p["inner"], whole=False, Y0=F)
    for sgn, back in ((1, "north"), (-1, "south")):
        t.wall(back, sgn * 16.04, -6.5, 6.5, F, 4.15, p["inside entry"], [(0.0, 2.6, F, F + 2.5)], Y0=F)
        for a0, a1 in ((-12.88, -6.5), (6.5, 12.88)):
            t.face(back, a0, a1, F, 4.15, sgn * 17.64, p["inner"], Y0=F)
        for x in (-1.24, 1.24):
            c = sgn * (16.4 - 0.36 - 0.56)
            for way in ("east", "west"):
                t.face(way, c - 0.54, c + 0.54, F, F + 2.43, x, p["door"], whole=True)

    t.box((8.8, F + 0.52, 1.5), (1.15, 1.04, 6.8), p["walnut"], sides="SNEW", per={"E": p["desk"], "W": p["desk"]})
    t.box((8.8, F + 1.07, 1.5), (1.30, 0.06, 6.96), p["top"])
    for cx, cz in ((-7.8, 7.2), (-7.8, -7.2), (7.6, 9.6), (7.6, -9.6)):
        for dx in (-1.35, 1.35):
            for dz in (-1.2, 1.2):
                t.box((cx + dx, F + 0.42, cz + dz), (0.78, 0.84, 0.78), p["chair"], per={"U": p["seat"]})
        t.box((cx, F + 0.26, cz), (1.2, 0.46, 0.86), p["walnut"])
    for x in (-4.4, 4.4):
        for z in (-13.5, 13.5):
            t.box((x, F + 0.34, z), (0.76, 0.68, 0.76), p["planter"], sides="SNEW")
            t.box((x, F + 0.92, z), (0.86, 0.56, 0.86), p["leaves"])


ot.build(__file__, "kit_medical_offices", {"": {"seed": 55}}, paint, model,
         "Two-storey medical offices, painted: porches front and back, the waiting room with its desk, seats and planters.")
