"""The painted hospital wing: today's `oxgate_hospital_wing` (70.0 x 33.0 m, four storeys to 17.6 m, recessed south
loggia, walkable lobby) drawn the painted way, in the main hospital's brick and pale panels.

It was paid for by a donor, and shows it: bronze window frames where the hospital has grey. The wards are still wards:
lamps on late, a window of balloons, a boarded pane, a run of panels that was replaced and does not match, and the
night shift's pail by the loggia door. Windows, lift doors and the donor wall are paint. Same doorways, floor and solid
shape as today's. The donor's two sign panels stay blank.

Run with:  python3 art/build.py oxgate_hospital_wing_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from kit_motor_court_painted import wall
from oc_painter import NIGHT, SOOT, Sheet, Skin, ramp
from oxgate_hospital_painted import (CHAIR, COPING, PRECAST, WALNUT, band, bays, bench, cladding, flat, glazing, lift,
                                     paints, plain_wall, smokers, streaks)

BRONZE, DOORC = "#61513d", "#423a32"
W, E, N, S, T = -35.0, 35.0, -16.5, 16.5, 0.38
Y0, F2, TOP = 0.04, 4.60, 17.60
ZI = S - 1.80                                                                # the back of the loggia
CEIL = F2 - 0.17
UP = ((5.80, 7.90), (9.00, 11.10), (12.20, 14.30))
LOW = (1.05, 3.55)


def face(r, at, rows, states):
    """A stretch of wall with its ribbon windows. at(x) -> where x of the building falls on the piece; rows: (x0, x1,
    y0, y1) in building terms."""
    cladding(r, 4.45)
    for i, (x0, x1, y0, y1) in enumerate(rows):
        a, b = sorted((at(x0), at(x1)))
        glazing(r, a, b, y0 - Y0, y1 - Y0, states[i % len(states)], 2.8, frame=BRONZE, sash=BRONZE)
    band(r, 4.29 - Y0, 4.51 - Y0, BRONZE)
    for y in (15.38, 17.22):
        r.fill(BRONZE, r.box(0, y - 0.08 - Y0, r.mw, y + 0.08 - Y0))
    r.fill(COPING, r.box(0, r.mh - 0.16, r.mw, r.mh))
    r.shade(r.box(0, r.mh - 0.34, r.mw, r.mh - 0.16), SOOT, 0.35)


def paint(st, png):
    s = Sheet(1024, 768, ss=3, seed=st["seed"])
    p = {}
    h = TOP - Y0
    lo_hi = (LOW,) + UP
    for key, x0, states in (("west", W, ("..b.l....", "l.c..b...", ".b..f.l..", "..l.b...c")), ("east", 7.0, ("c...l..b.", "..b..l...", "l..c...b.", ".p..b.l.."))):
        r = p[key] = s.place(336, 211, 28.0, h, name="front of the " + key + " half")
        a, b = (-33.0, -8.5) if key == "west" else (8.5, 33.0)
        face(r, lambda x: x - x0, [(a, b, y0, y1) for y0, y1 in lo_hi], states)
        streaks(r, ((5.0, 5.7, 1.3), (17.0, 8.9, 1.5), (23.0, 12.1, 1.2)))
        if key == "east":                                                    # the run that was replaced, and never matched
            r.shade(r.box(9.0, 7.95, 17.0, 8.85), "#c9bfa4", 0.65)
    r = p["mid"] = s.place(168, 161, 14.0, h - 4.16, name="front over the loggia")     # y from 4.20
    cladding(r, 0.0)
    for (y0, y1), states in zip(((6.0, 7.9),) + UP[1:], (".lf..", "b..l.", "..c.b")):
        glazing(r, 1.2, 12.8, y0 - 4.20, y1 - 4.20, states, 2.3, frame=BRONZE, sash=BRONZE)
    for y in (4.40, 15.38, 17.22):
        r.fill(BRONZE, r.box(0, y - 0.10 - 4.20, 14.0, y + 0.10 - 4.20))
    r.fill(COPING, r.box(0, r.mh - 0.16, 14.0, r.mh))

    r = p["north"] = s.place(420, 211, 35.0, h, name="north half")           # u = 0 at the building's middle on one half
    face(r, lambda x: x, [(2.0, 31.5, y0, y1) for y0, y1 in lo_hi], ("..l.b....c", ".b....l...", "c...l..b..", "..b.p...l."))
    streaks(r, ((6.0, 5.7, 1.4), (19.0, 8.9, 1.1), (27.0, 12.1, 1.5)))
    r = p["side"] = s.place(396, 211, 33.0, h, name="end wall")              # u = z + 16.5
    face(r, lambda z: z + 16.5, [(-13.5, 13.5, y0, y1) for y0, y1 in UP] + [(-13.5, -3.5) + LOW, (3.5, 13.5) + LOW],
         ("..b..l.c..", ".l....b...", "c..b...l..", ".bl.", "..c."))
    streaks(r, ((5.0, 5.7, 1.6), (21.0, 8.9, 1.2), (28.0, 12.1, 1.4)))

    r = p["porch"] = s.place(216, 68, 14.4, 4.30 - Y0, name="loggia wall")   # u = x + 7.2
    cladding(r, 4.45)
    for x in (-4.3, 4.3):
        glazing(r, x + 7.2 - 1.2, x + 7.2 + 1.2, 0.21, 3.56, "l" if x > 0 else ".", 1.2, frame=BRONZE, sash=BRONZE)
    r.fill(BRONZE, r.box(5.65, 0, 8.75, 3.71))
    glazing(r, 5.8, 8.6, 2.73, 3.56, "l", 2.8, frame=BRONZE, sash=BRONZE)
    r.fill("#e9e4d6", r.box(9.4, 1.2, 10.0, 2.0))                           # visiting hours
    for i in range(5):
        r.shade(r.box(9.47, 1.3 + i * 0.13, 9.93, 1.35 + i * 0.13), NIGHT, 0.55)
    smokers(r, 12.6)

    paints(s, p)
    p.update(oh.swatches(s, dict(precast=PRECAST, coping=COPING, bronze=BRONZE, sign="#f7f5ee", walnut=WALNUT, chair=CHAIR,
                                 carpet="#69736b", concrete="#8e908c")))
    r = p["leaf"] = s.place(24, 64, 1.12, 2.56, name="door leaf")
    r.fill(DOORC)
    op.pane(r, 0.14, 0.35, 0.98, 2.36, lights=False)
    r.fill("#c9cccc", r.box(0.19, 1.05, 0.93, 1.13))

    # ---------------- indoors
    h = CEIL - Y0
    dado = BRONZE
    plain_wall(s, p, "plain", "plain wall indoors", (144, 40), 14.0, h, dado)
    r = plain_wall(s, p, "lifts", "lift wall", (320, 44), 32.24, h, dado)    # facing west, u = z + 16.12
    for z in (-5.0, 0.0, 5.0):
        lift(r, z + 16.12)
    for z in (-10.5, 10.5):
        r.fill("#4c7a52", r.box(z + 16.12 - 0.5, 2.3, z + 16.12 + 0.5, 2.65))
    r = plain_wall(s, p, "donor", "donor wall", (160, 44), 13.72, h, dado)   # facing east, u = 16.12 - z
    u = 16.12 - 8.2
    r.fill(BRONZE, r.box(u - 2.6, 1.0, u + 2.6, 2.7))
    r.fill("#f7f5ee", r.box(u - 2.4, 1.15, u + 2.4, 2.55))
    r = plain_wall(s, p, "inporch", "lobby side of the loggia wall", (168, 44), 14.0, h, dado)      # u = 7 - x
    for x in (-4.3, 4.3):
        r.fill(BRONZE, r.box(7 - x - 1.3, 0.15, 7 - x + 1.3, 3.65))
        r.fill("#cfdcd8", r.box(7 - x - 1.2, 0.21, 7 - x + 1.2, 3.56))
        r.fill(BRONZE, r.box(7 - x - 0.05, 0.21, 7 - x + 0.05, 3.56))
    r.fill(BRONZE, r.box(5.5, 0, 8.5, 3.65))
    r.fill("#cfdcd8", r.box(5.6, 2.73, 8.4, 3.56))
    r = p["desk"] = s.place(96, 20, 6.4, 1.04, name="concierge desk")
    oh.planks(r, WALNUT, 0.34)
    for i in range(4):
        r.raised(0.25 + i * 1.55, 0.16, 1.5 + i * 1.55, 0.84, 0.08, sunk=True)
    s.save(png)
    return s, p


def model(s, p, st, far, hits):
    k = Skin(s)
    cop, sg, br = p["coping"].uv(), p["sign"].uv(), p["bronze"].uv()
    pre, con = p["precast"].uv(), p["concrete"].uv()
    door_n = [] if far else [(0.0, 2.4, Y0, Y0 + 2.50)]
    # ---------------- the four fronts
    k.south(W, -7.0, Y0, TOP, S, p["west"].uv())
    k.south(7.0, E, Y0, TOP, S, p["east"].uv())
    k.south(-7.0, 7.0, 4.20, TOP, S, p["mid"].uv())
    wall(k, p["north"], "north", W, 0.0, Y0, TOP, N, holes=door_n, low=0.80, high=0.96)
    wall(k, p["north"], "north", 0.0, E, Y0, TOP, N, holes=door_n, low=0.80, high=0.96)
    wall(k, p["side"], "west", N, S, Y0, TOP, W, holes=door_n, low=0.80, high=0.96)
    k.east(N, S, Y0, TOP, E, p["side"].uv())
    k.box(-12.0, 12.0, 15.475, 17.125, S - 0.01, S + 0.13, sg, "S" if far else "SEWUD")          # blank: the donor frieze
    k.box(-6.0, 6.0, 4.50, 5.40, S - 0.01, S + 0.11, sg, "S" if far else "SEWUD")                # blank: the entrance board
    # ---------------- the loggia
    holes = [] if far else [(0.0, 2.8, Y0, Y0 + 2.65)]
    if far:
        k.south(-7.0 + T, 7.0 - T, Y0, 4.20, ZI, p["porch"].uv())
    else:
        wall(k, p["porch"], "south", -7.0 + T, 7.0 - T, Y0, 4.19, ZI, origin=(-7.2, 7.2), holes=holes, low=0.60, high=0.70)
    for x in (-6.4, -2.5, 2.5, 6.4):
        k.box(x - 0.25, x + 0.25, Y0, 4.20, S - 0.59, S - 0.09, pre, "S" if far else "SNEW")
    k.east(ZI, S, Y0, 4.20, -7.0 + T, pre, tint=0.8)
    k.west(ZI, S, Y0, 4.20, 7.0 - T, pre, tint=0.8)
    # ---------------- the parapet and the roof
    deck = TOP - 0.39
    for x0, x1, z0, z1 in ((W - 0.11, E + 0.11, S - 0.44, S + 0.06), (W - 0.11, E + 0.11, N - 0.06, N + 0.44),
                           (W - 0.06, W + 0.44, N + 0.44, S - 0.44), (E - 0.44, E + 0.06, N + 0.44, S - 0.44)):
        k.box(x0, x1, TOP, TOP + 0.24, z0, z1, cop, "SNEWU")
    k.north(W + 0.44, E - 0.44, deck, TOP, S - 0.44, pre)
    k.south(W + 0.44, E - 0.44, deck, TOP, N + 0.44, pre)
    k.east(N + 0.44, S - 0.44, deck, TOP, W + 0.44, pre)
    k.west(N + 0.44, S - 0.44, deck, TOP, E - 0.44, pre)
    if far:
        k.up(W + 0.44, E - 0.44, N + 0.44, S - 0.44, deck, p["roof"].uv())
        oh.bake(k, strength=0.3, inset=2.0)
        return k
    flat(k, p["roof"], W + 0.44, E - 0.44, N + 0.44, S - 0.44, deck, 24.0)
    # ---------------- outside at the foot
    k.down(-7.0 + T, 7.0 - T, ZI, S, 4.19, p["ceil"].uv())
    k.up(-7.0 + T, 7.0 - T, ZI, S, Y0 + 0.004, p["paving"].uv())
    k.south(W, E, -0.45, Y0, S, con)
    k.north(W, E, -0.45, Y0, N, con)
    k.east(N, S, -0.45, Y0, E, con)
    k.west(N, S, -0.45, Y0, W, con)
    oh.jambs(k, cop, "north", -1.2, 1.2, Y0, Y0 + 2.50, N, T, sill=con)
    oh.jambs(k, cop, "west", -1.2, 1.2, Y0, Y0 + 2.50, W, T, sill=con)
    oh.jambs(k, br, "south", -1.4, 1.4, Y0, Y0 + 2.65, ZI, T, sill=con)

    # ---------------- indoors: the lobby and the west corridor (the rest of the floor is walled off)
    k.start_inside()
    fl, ce, plain = p["floor"], p["ceil"], p["plain"]
    x0, x1, zn, zs = -13.87, 13.87, N + T, S - T
    f = Y0 + 0.024
    flat(k, fl, x0, x1, zn, ZI - T, f, 10.0)
    for a, b in ((x0, -7.0), (7.0, x1)):
        k.up(a, b, ZI - T, zs, f, fl.uv())
    flat(k, fl, W + T, x0, -2.28, 2.28, f, 11.0)
    flat(k, ce, x0, x1, zn, ZI - T, CEIL, 10.0, down=True)
    for a, b in ((x0, -7.0), (7.0, x1)):
        k.down(a, b, ZI - T, zs, CEIL, ce.uv())
    flat(k, ce, W + T, x0, -2.28, 2.28, CEIL, 11.0, down=True)
    wall(k, plain, "south", x0, 0.0, Y0, CEIL, zn, holes=[(0.0, 2.4, Y0, Y0 + 2.50)])
    wall(k, plain, "south", 0.0, x1, Y0, CEIL, zn, holes=[(0.0, 2.4, Y0, Y0 + 2.50)])
    wall(k, p["inporch"], "north", -7.0, 7.0, Y0, CEIL, ZI - T, holes=[(0.0, 2.8, Y0, Y0 + 2.65)])
    for a, b in ((x0, -7.0), (7.0, x1)):
        k.north(a, b, Y0, CEIL, zs, plain.uv(0, 0, b - a, CEIL - Y0))
    k.west(ZI - T, zs, Y0, CEIL, -7.0, plain.uv(0, 0, zs - ZI + T, CEIL - Y0))
    k.east(ZI - T, zs, Y0, CEIL, 7.0, plain.uv(0, 0, zs - ZI + T, CEIL - Y0))
    wall(k, p["lifts"], "west", zn, zs, Y0, CEIL, x1)
    wall(k, p["donor"], "east", 2.40, zs, Y0, CEIL, x0)
    k.east(zn, -2.40, Y0, CEIL, x0, plain.uv())
    for z, way in ((-2.28, "south"), (2.28, "north")):
        bays(k, [plain], way, W + T, x0, Y0, CEIL, z, 2)
    for a, b in ((-2.40, -2.28), (2.28, 2.40)):                              # the ends of the corridor's walls
        k.east(a, b, Y0, CEIL, x0, plain.uv(0, 0, 0.12, CEIL - Y0))
    wall(k, plain, "east", -2.28, 2.28, Y0, CEIL, W + T, holes=[(0.0, 2.4, Y0, Y0 + 2.50)])
    for x in (-1.32, 1.32):
        oh.leaf(k, p["leaf"], "z", x, ZI - T - 1.14, ZI - T - 0.02, 0.05, 2.61, 0.03, ZI - T - 1.14)
    for x in (-1.14, 1.14):
        oh.leaf(k, p["leaf"], "z", x, N + T + 0.02, N + T + 1.02, 0.05, 2.47, 0.03, N + T + 1.02)
    for z in (-1.14, 1.14):
        oh.leaf(k, p["leaf"], "x", z, W + T + 0.02, W + T + 1.02, 0.05, 2.47, 0.03, W + T + 1.02)
    # the desk, the lounges
    wd = p["walnut"]
    k.box(7.625, 8.775, Y0, Y0 + 1.04, -1.70, 4.70, p["desk"].uv(), "EW")
    k.box(7.625, 8.775, Y0, Y0 + 1.04, -1.70, 4.70, wd.uv(), "SN")
    k.box(7.55, 8.85, Y0 + 1.04, Y0 + 1.10, -1.78, 4.78, pre, "SNEWU")
    k.box(8.2, 8.3, Y0 + 1.10, Y0 + 1.48, 0.2, 0.8, br, "SNEWU")
    for lz in (-8.2, 8.2):
        k.up(-9.9, -5.3, lz - 2.2, lz + 2.2, f + 0.01, p["carpet"].uv())
        for sx in (-1.3, 1.3):
            for sz in (-1.15, 1.15):
                x, z = -7.6 + sx, lz + sz
                bench(k, p, x, z, 0.76, 0.76, Y0, Y0 + 0.48, p["chair"])
                a, b = sorted((x + (0.38 if sx > 0 else -0.38), x + (0.18 if sx > 0 else -0.18)))
                k.box(a, b, Y0 + 0.48, Y0 + 0.84, z - 0.38, z + 0.38, p["chair"].uv(), "SNEWU")
        bench(k, p, -7.6, lz, 1.2, 0.86, Y0, Y0 + 0.49, wd)

    def inside(q):
        if W + T - 0.02 < q[0] < 14.0 and N + T - 0.02 < q[2] < S - T + 0.02 and 0.0 < q[1] < CEIL + 0.01 and not (abs(q[0]) < 6.99 and q[2] > ZI - 0.1):
            return 0.93
        return None
    oh.bake(k, strength=0.4, inset=1.5, inside=inside)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "oxgate_hospital_wing", {"": dict(seed=4402)}, paint, model, "The painted hospital wing.")
