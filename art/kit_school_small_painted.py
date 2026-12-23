"""The painted ward school: today's `kit_school_small` (54.0 x 37.0 m, two storeys of classrooms, a gym behind, cupola
and boiler chimney) drawn the painted way.

A school that is used every day: paper flowers and sums in the windows, one pane boarded since a ball went through it,
the upstairs of the east end repointed in mortar that does not match, soot down the chimney, the caretaker's pail by
the yard door. Inside, pupils' pictures down the corridor, green lockers, the doors of the rooms, blackboards, two
hoops and a painted court in the gym. Windows, lockers' doors and the classroom doors are paint. Same steps, doorways,
floors, walkable rooms and solid shape as today's. The name tablet stays blank.

Run with:  python3 art/build.py kit_school_small_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import numpy as np
import oc_house as oh
import oc_painter as op
from kit_motor_court_painted import wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp

W, E, N, S, T = -27.0, 27.0, -18.5, 18.5, 0.42
BN, BS, GW, GE, GN = 0.50, 16.50, -13.0, 13.0, -17.30
FY, F2, ROOFY, PARA, GROOF, GPARA = 0.72, 4.72, 8.72, 9.55, 7.40, 8.15
FL, CEIL, GCEIL = 0.75, 4.44, 7.50

BRICKC, LIME, TRIM, DOORC, LOCKER = "#9a4b38", "#e0dacb", "#29463c", "#642a22", "#52635c"
WALL = "#e6ddc6"
PAPER = ("#e8c53a", "#d8482f", "#4f7fc4", "#4f9a56", "#e98fae")


def bricks(r, y0=FY, foot=True):
    op.brick(r, BRICKC, course=0.20, length=0.5)
    if foot:
        r.shade((1 - ramp(r.Y, 0.0, 1.1)) * (0.4 + 0.6 * r.noise(0.6, 0.3)), SOOT, 0.55)


def belt(r, y, thick=0.24):
    r.fill(LIME, r.box(0, y - thick / 2, r.mw, y + thick / 2))
    r.shade(r.box(0, y - thick / 2 - 0.12, r.mw, y - thick / 2), SOOT, 0.45)


def bank(r, cx, w, y0, y1, n):
    """A classroom's three tall lights with their stone sill and head; y in the piece's own terms."""
    x0, x1 = cx - w / 2, cx + w / 2
    r.fill(LIME, r.box(x0 - 0.12, y0 - 0.16, x1 + 0.12, y0))
    r.fill(LIME, r.box(x0 - 0.14, y1, x1 + 0.14, y1 + 0.24))
    r.shade(r.box(x0 - 0.12, y0 - 0.28, x1 + 0.12, y0 - 0.16), SOOT, 0.4)
    r.fill(TRIM, r.box(x0, y0, x1, y1))
    step = w / 3
    for i in range(3):
        a, b = x0 + i * step + 0.08, x0 + (i + 1) * step - 0.08
        op.pane(r, a, y0 + 0.08, b, y1 - 0.08, seed_x=cx + i * 1.7 + y0, warm=0.55 if (n + i) % 11 == 3 else 0.0,
                blind=0.4 if (n * 3 + i) % 7 == 2 else 0.0, lights=(n + i) % 11 == 3)
        r.fill(TRIM, r.box(a, (y0 + y1) / 2 - 0.04, b, (y0 + y1) / 2 + 0.04))
        if (n * 2 + i) % 5 == 1:                                             # pinned to the glass
            for k in range(3):
                x = a + 0.2 + k * (b - a - 0.4) / 2
                r.fill(PAPER[(n + k) % 5], r.oval(x, y0 + 0.55 + 0.1 * (k % 2), 0.14, 0.14))
                r.fill("#f3ead6", r.oval(x, y0 + 0.55 + 0.1 * (k % 2), 0.05, 0.05))
        if n == 3 and i == 2:                                                # where the ball went
            m = r.box(a, y0 + 0.08, b, (y0 + y1) / 2 - 0.04)
            r.fill("#b08b5a", m)
            r.shade(m * r.noise(0.8, 0.1, 2), STAIN, 0.55)
    r.drip(x0 + 0.3, y0 - 0.16, 0.8, 0.16, STAIN, 0.28)


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    h = PARA - FY                                                            # pieces of the bar stand from the floor up
    r = p["front"] = s.place(648, 106, 54.0, h, name="street front")         # u = x + 27
    bricks(r)
    belt(r, F2 - FY)
    for i, x in enumerate((-22.0, -15.6, -9.2, 9.2, 15.6, 22.0)):
        bank(r, x + 27.0, 4.40, 1.55 - FY, 4.05 - FY, i)
        bank(r, x + 27.0, 4.40, 5.55 - FY, 8.05 - FY, i + 6)
    bank(r, 27.0, 3.40, 5.55 - FY, 8.05 - FY, 13)
    r.fill(LIME, r.box(25.4, 0, 28.6, 3.65))
    op.pane(r, 25.6, 2.95, 28.4, 3.55, warm=0.5)
    r.fill(DOORC, r.box(25.6, 0, 28.4, 2.70))                                # behind the open doorway; all the far copy has
    r.fill("#2a1a10", r.box(26.97, 0, 27.03, 2.70))
    r.fill("#c9b79a", r.box(44.0, 5.0, 52.0, 8.9) * ramp(r.noise(1.2, 0.8), 0.45, 0.65), 0.25)     # repointed
    r = p["back"] = s.place(168, 106, 14.0, h, name="back of the classrooms")
    bricks(r)
    belt(r, F2 - FY)
    for i, x in enumerate((4.4, 9.6)):                                       # u = x + 27 on the west, as seen; mirrored east
        bank(r, x, 3.80, 1.55 - FY, 4.05 - FY, 14 + i)
        bank(r, x, 3.80, 5.55 - FY, 8.05 - FY, 16 + i)
    r.fill("#8c9296", r.box(0.8, 0, 0.98, h))
    r = p["end"] = s.place(192, 106, 16.0, h, name="end wall")               # u = z - 0.5
    bricks(r)
    belt(r, F2 - FY)
    for i, z in enumerate((5.20, 11.80)):
        bank(r, z - 0.5, 3.20, 1.55 - FY, 4.05 - FY, 18 + i)
        bank(r, z - 0.5, 3.20, 5.55 - FY, 8.05 - FY, 20 + i)
    r = p["over"] = s.place(312, 26, 26.0, PARA - 7.40, name="back wall over the gym")     # u = 13 - x
    bricks(r, foot=False)
    for i, x in enumerate((-8.0, 0.0, 8.0)):
        bank(r, 13.0 - x, 3.80, 5.55 - 7.40, 8.05 - 7.40, 22 + i)

    gh = GPARA - FY
    r = p["gym_n"] = s.place(312, 90, 26.0, gh, name="gym end")              # u = 13 - x
    bricks(r)
    for i, x in enumerate((-8.2, -3.8, 3.8, 8.2)):
        bank(r, 13.0 - x, 3.20, 3.40 - FY, 6.20 - FY, 25 + i)
    r.fill(LIME, r.box(13.0 - 1.43, 2.52, 13.0 + 1.43, 2.80))
    r.fill("#7f8588", r.box(15.0, 0.0, 15.4, 0.7))                          # the caretaker's pail and what is round it
    for i in range(12):
        r.fill("#f3ead6", r.box(14.5 + i * 0.12, 0.02 * (i % 3), 14.57 + i * 0.12, 0.05 + 0.02 * (i % 3)))
    r = p["gym_side"] = s.place(216, 90, 17.8, gh, name="gym side")          # u = z + 17.3
    bricks(r)
    for i, z in enumerate((-13.0, -8.4, -3.8)):
        bank(r, z + 17.3, 3.20, 3.40 - FY, 6.20 - FY, 29 + i)
    r.fill("#8c9296", r.box(16.6, 0, 16.78, gh))

    r = p["lime"] = s.place(64, 64, 4.0, 4.0, name="limestone")
    op.stone(r, LIME, h=0.5, w=1.2)
    r.shade(ramp(r.noise(1.0, 1.5), 0.6, 0.85), STAIN, 0.3)
    r = p["roof"] = s.place(160, 160, 16.0, 16.0, name="flat roof")
    op.tar(r, 3.2)
    r = p["slate"] = s.place(48, 28, 3.4, 1.9, name="cupola slates")
    op.shingles(r, "#3b434b", 0.22, 0.3)
    r = p["chimney"] = s.place(32, 152, 1.7, 12.28, name="chimney")
    op.brick(r, "#75382a", course=0.2, length=0.45)
    r.shade(ramp(r.Y, 8.0, 12.2), SOOT, 0.75)
    r = p["cupola"] = s.place(64, 30, 3.8, 1.7, name="cupola base")
    op.brick(r, BRICKC, course=0.2, length=0.45)
    r.fill(LIME, r.box(1.2, 0.3, 2.6, 1.4))
    r.fill("#2a3032", r.box(1.35, 0.42, 2.45, 1.28))
    for i in range(5):
        r.fill(LIME, r.box(1.35, 0.5 + i * 0.17, 2.45, 0.56 + i * 0.17))
    p.update(oh.swatches(s, dict(limelight="#e5e0d4", trim=TRIM, sign="#ece6d8", brass="#c89f42", concrete="#929088",
                                 locker=LOCKER, plain=WALL)))
    r = p["leaf"] = s.place(24, 56, 1.24, 2.62, name="door leaf")
    r.fill(DOORC)
    op.pane(r, 0.18, 1.3, 1.06, 2.35, lights=False)
    r.raised(0.16, 0.2, 1.08, 1.05, 0.07, sunk=True)
    r.fill("#c89f42", r.box(0.95, 1.1, 1.06, 1.22))

    # ---------------- indoors
    h = CEIL - FY

    def plaster(r, dado=TRIM):
        r.fill(WALL)
        r.mottle(1.3, 1.0, 0.06)
        r.fill(dado, r.box(0, 0, r.mw, 1.15))
        r.light(r.box(0, 1.10, r.mw, 1.15), "#ffffff", 0.3)
        r.shade((1 - ramp(r.Y, 0, 0.8)) * r.noise(0.5, 0.3), STAIN, 0.3)

    def classroom_door(r, u):
        r.fill("#e9e4d6", r.box(u - 0.62, 0, u + 0.62, 2.30))
        r.fill(DOORC, r.box(u - 0.53, 0, u + 0.53, 2.20))
        r.fill("#cfdcd8", r.box(u - 0.3, 1.3, u + 0.3, 1.95))
        r.fill("#c89f42", r.oval(u + 0.38, 1.0, 0.05, 0.05))

    def pictures(r, x0, x1, seed):
        x, i = x0, seed
        while x < x1:
            y = 1.55 + 0.12 * (i % 3)
            r.fill("#f3ead6", r.box(x, y, x + 0.55, y + 0.42))
            r.fill(PAPER[i % 5], r.oval(x + 0.18 + 0.1 * (i % 2), y + 0.24, 0.10, 0.10))
            r.fill(PAPER[(i + 2) % 5], r.box(x + 0.06, y + 0.05, x + 0.49, y + 0.12))
            x += 0.72
            i += 1

    length = 23.38                                                           # a corridor wall, from an end wall to the hall
    for key, seed, doors in (("corr_w", 0, (-21.0, -11.0)), ("corr_e", 7, (11.0, 21.0))):
        r = p[key] = s.place(320, 52, length, h, name="corridor wall " + key[-1])     # u = x + 26.58 west, x - 3.2 east
        plaster(r)
        for x in doors:
            classroom_door(r, x + 26.58 if x < 0 else x - 3.2)
        for x in doors:
            u = x + 26.58 if x < 0 else x - 3.2
            pictures(r, u + 1.0, u + 4.0, seed)
    r = p["rooms"] = s.place(320, 52, length, h, name="classroom wall")
    plaster(r, "#8a6a4a")
    for x in (4.0, 15.0):
        r.fill("#8a5d38", r.box(x - 0.1, 1.0, x + 4.1, 2.9))
        r.fill("#2f473c", r.box(x, 1.1, x + 4.0, 2.8))
        for i in range(4):
            r.fill("#dfe6dc", r.line(x + 0.3, 2.45 - i * 0.3, x + 1.4 + 0.5 * (i % 3), 2.45 - i * 0.3, 0.05), 0.7)
    pictures(r, 9.0, 13.0, 3)
    for x in (2.0, 13.0):
        classroom_door(r, x)

    def daylight(r, u, w, y0, y1):
        r.fill("#e9e4d6", r.box(u - w / 2 - 0.1, y0 - 0.1, u + w / 2 + 0.1, y1 + 0.1))
        r.fill("#cfdcd8", r.box(u - w / 2, y0, u + w / 2, y1))
        r.fill("#93a878", r.box(u - w / 2, y0, u + w / 2, y0 + (y1 - y0) * 0.3) * (0.7 + 0.3 * r.noise(0.5, 0.3)))
        for i in (1, 2):
            r.fill(TRIM, r.box(u - w / 2 + i * w / 3 - 0.06, y0, u - w / 2 + i * w / 3 + 0.06, y1))

    r = p["in_front"] = s.place(640, 44, 53.16, h, name="front wall indoors")        # u = 26.58 - x
    plaster(r)
    for x in (-22.0, -15.6, -9.2, 9.2, 15.6, 22.0):
        daylight(r, 26.58 - x, 4.40, 1.55 - FY, 4.05 - FY)
    r.fill("#e9e4d6", r.box(25.0, 0, 28.16, 3.65))
    r.fill("#cfdcd8", r.box(25.18, 2.95, 27.98, 3.55))
    r = p["in_back"] = s.place(176, 52, 13.58, h, name="back wall indoors")          # u = x + 26.58 on the west
    plaster(r)
    for x in (4.58, 9.78):
        daylight(r, x, 3.80, 1.55 - FY, 4.05 - FY)
    r = p["in_end"] = s.place(192, 52, 15.16, h, name="end wall indoors")            # u = z - 0.92
    plaster(r)
    for z in (5.20, 11.80):
        daylight(r, z - 0.92, 3.20, 1.55 - FY, 4.05 - FY)
    r = p["arch"] = s.place(320, 46, 25.16, h, name="gym arch wall")
    plaster(r)
    pictures(r, 3.0, 8.0, 2)
    pictures(r, 17.0, 22.0, 4)

    gh = GCEIL - FY

    def gym(r):
        r.blocks("#c9b48c", 0.6, 0.3, 0.015, "#8a7a5c", vary=0.03)
        r.shade((1 - ramp(r.Y, 0, 1.6)) * r.noise(0.8, 0.4), STAIN, 0.4)
        r.fill("#3d6b47", r.box(0, 0, r.mw, 1.5))
        r.fill("#c9a54a", r.box(0, 1.5, r.mw, 1.62))

    def hoop(r, u):
        r.fill("#f3ead6", r.box(u - 0.9, 2.5, u + 0.9, 3.6))
        r.fill("#c9473a", r.box(u - 0.3, 2.65, u + 0.3, 3.1) - r.box(u - 0.24, 2.71, u + 0.24, 3.04))
        r.fill("#e8873a", r.box(u - 0.28, 2.55, u + 0.28, 2.63))
        for i in range(5):
            r.fill("#e9e4d6", r.line(u - 0.26 + i * 0.13, 2.55, u - 0.16 + i * 0.08, 2.15, 0.025))

    r = p["in_gym_n"] = s.place(288, 78, 25.16, gh, name="gym end indoors")          # u = x + 12.58
    gym(r)
    for x in (-8.2, -3.8, 3.8, 8.2):
        daylight(r, x + 12.58, 3.20, 3.40 - FY, 6.20 - FY)
    hoop(r, 12.58)
    r = p["in_gym_side"] = s.place(208, 78, 17.44, gh, name="gym side indoors")      # u = z + 16.88 as seen facing east
    gym(r)
    for z in (-13.0, -8.4, -3.8):
        daylight(r, z + 16.88, 3.20, 3.40 - FY, 6.20 - FY)
    for x, c in ((4.3, "#c9473a"), (8.9, "#2e5a8a"), (13.5, "#c9a54a")):     # house banners, no words
        r.fill(c, r.poly([(x - 0.4, 2.4), (x, 2.0), (x + 0.4, 2.4), (x + 0.4, 3.2), (x - 0.4, 3.2)]))

    r = p["terrazzo"] = s.place(128, 128, 8.0, 8.0, name="terrazzo")
    r.blocks("#dad4c7", 2.0, 2.0, 0.03, "#8a8578", vary=0.02, offset=0.0)
    r.shade(ramp(r.noise(2.5, 2.5), 0.55, 0.85), STAIN, 0.25)
    r = p["court"] = s.place(256, 176, 25.16, 17.44, name="gym floor")
    oh.planks(r, "#b58b52", 0.3, worn=0.6)
    line = "#f3ead6"
    r.fill(line, r.box(1.5, 1.5, 23.66, 15.94) - r.box(1.65, 1.65, 23.51, 15.79))
    r.fill(line, r.box(12.5, 1.5, 12.66, 15.94))
    r.fill(line, r.oval(12.58, 8.72, 2.1, 2.1) - r.oval(12.58, 8.72, 1.95, 1.95))
    for x in (1.5, 19.6):
        r.fill("#9a4b38", r.box(x, 6.3, x + 4.06, 11.1), 0.55)
    r = p["ceil"] = s.place(96, 96, 10.0, 10.0, name="ceiling")
    op.plaster(r, "#f2efe8")
    r.fill("#c9c5ba", r.box(3.3, 3.6, 6.7, 6.4))
    r.fill("#fff3d6", r.box(3.6, 3.9, 6.4, 6.1))
    r = p["lockers"] = s.place(64, 28, 4.6, 1.84, name="lockers")
    r.fill(LOCKER)
    for i in range(10):
        x = i * 0.46
        r.fill("#2c3a34", r.box(x, 0, x + 0.04, 1.84))
        r.fill("#2c3a34", r.box(x + 0.12, 1.45, x + 0.36, 1.5))
        r.fill("#c9cccc", r.box(x + 0.34, 0.9, x + 0.39, 1.05))
        if i in (3, 7):
            r.fill(PAPER[i % 5], r.box(x + 0.1, 1.1, x + 0.3, 1.3))
    s.save(png)
    return s, p


def ring(k, uv, x0, x1, z0, z1, y0, y1, far=False, under=False):
    """The four faces of a band round a block, with its top (and underside)."""
    k.box(x0, x1, y0, y1, z0, z1, uv, "SNEW" + ("" if far else "UD" if under else "U"))


def model(s, p, st, far, hits):
    k = Skin(s)
    lm, ll, tr, ct = p["lime"].uv(), p["limelight"].uv(), p["trim"].uv(), p["concrete"].uv()
    front_door = [] if far else [(0.0, 2.8, FY, FY + 2.70)]
    yard_door = [] if far else [(0.0, 2.4, FY, FY + 2.50)]
    # ---------------- the classroom bar
    wall(k, p["front"], "south", W, E, FY, PARA, BS, holes=front_door, low=0.76, high=0.96)
    k.north(W, GW, FY, PARA, BN, p["back"].uv())
    k.north(GE, E, FY, PARA, BN, op.flip(p["back"].uv()))
    k.north(GW, GE, 7.40, PARA, BN, p["over"].uv())
    k.west(BN, BS, FY, PARA, W, p["end"].uv())
    k.east(BN, BS, FY, PARA, E, p["end"].uv())
    if far:
        k.up(W + T, E - T, BN + T, BS - T, ROOFY + 0.32, p["roof"].uv())
    else:
        k.south(W, E, -0.45, FY, BS, lm)
        k.north(W, E, -0.45, FY, BN, lm)
        k.west(BN, BS, -0.45, FY, W, lm)
        k.east(BN, BS, -0.45, FY, E, lm)
        # trim band under the parapet, the coping, the parapet's inner face, the roof
        for a, b in ((BS, BS + 0.27), (BN - 0.27, BN)):
            k.box(W - 0.27, E + 0.27, ROOFY - 0.13, ROOFY + 0.23, a, b, tr, ("S" if a == BS else "N") + "EW" + ("" if far else "UD"))
        for x0, x1 in ((W - 0.27, W), (E, E + 0.27)):
            k.box(x0, x1, ROOFY - 0.13, ROOFY + 0.23, BN, BS, tr, ("W" if x0 < 0 else "E") + ("" if far else "UD"))
        for z0, z1 in ((BS - 0.52, BS + 0.10), (BN - 0.10, BN + 0.52)):
            k.box(W - 0.14, E + 0.14, PARA - 0.01, PARA + 0.17, z0, z1, ll, "SNU" + ("" if far else "EW"))
        for x0, x1 in ((W - 0.10, W + 0.52), (E - 0.52, E + 0.10)):
            k.box(x0, x1, PARA - 0.01, PARA + 0.17, BN + 0.52, BS - 0.52, ll, "EWU")
        deck = ROOFY + 0.32
        k.north(W + T, E - T, deck, PARA, BS - T, lm)
        k.south(W + T, E - T, deck, PARA, BN + T, lm)
        k.east(BN + T, BS - T, deck, PARA, W + T, lm)
        k.west(BN + T, BS - T, deck, PARA, E - T, lm)
        oh.floor(k, p["roof"], W + T, E - T, BN + T, BS - T, deck, big=18.0)
    if far:                                                                  # far off: the trim band's face, and the footing
        k.south(W, E, ROOFY - 0.13, ROOFY + 0.23, BS + 0.27, tr)
        k.south(W, E, -0.45, FY, BS, lm)
        k.north(W, E, -0.45, FY, BN, lm)
        k.west(BN, BS, -0.45, FY, W, lm)
        k.east(BN, BS, -0.45, FY, E, lm)
        k.north(GW, GE, -0.45, FY, GN, lm)
        k.west(GN, BN, -0.45, FY, GW, lm)
        k.east(GN, BN, -0.45, FY, GE, lm)
    # ---------------- the gym
    wall(k, p["gym_n"], "north", GW, GE, FY, GPARA, GN, holes=yard_door, low=0.76, high=0.96)
    k.west(GN, BN, FY, GPARA, GW, p["gym_side"].uv())
    k.east(GN, BN, FY, GPARA, GE, op.flip(p["gym_side"].uv()))
    if far:
        k.up(GW + T, GE - T, GN + T, BN, GROOF + 0.30, p["roof"].uv(0, 0, 16.0, 16.0))
    else:
        k.north(GW, GE, -0.45, FY, GN, lm)
        k.west(GN, BN, -0.45, FY, GW, lm)
        k.east(GN, BN, -0.45, FY, GE, lm)
        k.box(GW - 0.22, GE + 0.22, GROOF - 0.10, GROOF + 0.20, GN - 0.22, GN, tr, "NEW" + ("" if far else "UD"))
        for x0, x1 in ((GW - 0.22, GW), (GE, GE + 0.22)):
            k.box(x0, x1, GROOF - 0.10, GROOF + 0.20, GN, BN, tr, ("W" if x0 < 0 else "E") + ("" if far else "UD"))
        k.box(GW - 0.12, GE + 0.12, GPARA, GPARA + 0.16, GN - 0.10, GN + 0.52, ll, "SNU" + ("" if far else "EW"))
        for x0, x1 in ((GW - 0.10, GW + 0.52), (GE - 0.52, GE + 0.10)):
            k.box(x0, x1, GPARA, GPARA + 0.16, GN + 0.52, BN, ll, "EWU")
        deck = GROOF + 0.30
        k.south(GW + T, GE - T, deck, GPARA, GN + T, lm)
        k.east(GN + T, BN, deck, GPARA, GW + T, lm)
        k.west(GN + T, BN, deck, GPARA, GE - T, lm)
        k.up(GW + T, GE - T, GN + T, BN, deck, p["roof"].uv(0, 0, 16.0, 16.0))
    # ---------------- the street portal, its steps
    for x in (-2.25, 2.25):
        k.box(x - 0.55, x + 0.55, FY, ROOFY + 0.18, BS, BS + 0.40, ll, "S" if far else "SEW")
    k.box(-2.90, 2.90, 4.33, 5.23, BS, BS + 0.44, ll, "S" if far else "SUD")
    k.box(-2.30, 2.30, 4.50, 5.06, BS + 0.40, BS + 0.48, p["sign"].uv(), "S" if far else "SEWUD")     # blank
    k.box(-3.20, 3.20, 9.09, 9.81, BS, BS + 0.49, ll, "S" if far else "SNEWUD")
    if far:
        k.box(-2.40, 2.40, 0.0, FY, BS, 18.50, ll, "SU")
    else:
        k.box(-3.20, 3.20, -0.45, FY, BS, 17.30, lm, "SEWU")
        for i in range(4):
            h, z = FY - i * 0.18, 17.30 + i * 0.30
            k.box(-2.40, 2.40, 0.0, h, z, z + 0.30, ll, "SEWU")
        for x in (-2.75, 2.75):
            k.box(x - 0.31, x + 0.31, 0.0, 1.12, 17.30, 18.50, lm, "SNEW")
            k.box(x - 0.36, x + 0.36, 1.12, 1.24, 17.25, 18.55, ll, "SNEWU")
        for i in range(4):
            h, z = FY - i * 0.18, GN - i * 0.30
            k.box(-1.70, 1.70, 0.0, h, z - 0.30, z, ct, "NEWU")
    # ---------------- cupola and chimney
    k.box(-1.9, 1.9, ROOFY + 0.08, 10.48, 6.6, 10.4, p["cupola"].uv(), "SNEW")
    if not far:
        k.box(-2.1, 2.1, 10.48, 10.72, 6.4, 10.6, ll, "SNEWUD")
    for x in (-1.35, 1.35):
        for z in (7.15, 9.85):
            k.box(x - 0.17, x + 0.17, 10.48 if far else 10.72, 12.64, z - 0.17, z + 0.17, tr, "S" if far else "SNEW")
    if not far:
        k.box(-0.36, 0.36, 11.15, 11.80, 8.14, 8.86, p["brass"].uv(), "SNEWD")
    k.box(-1.7, 1.7, 12.64, 12.92, 6.8, 10.2, tr, "SNEW" if far else "SNEWD")
    u0, v0, u1, v1 = p["slate"].uv()
    lo = ((-1.7, 6.8), (1.7, 6.8), (1.7, 10.2), (-1.7, 10.2))
    hi = ((-0.09, 8.41), (0.09, 8.41), (0.09, 8.59), (-0.09, 8.59))
    for i in (0, 1, 2, 3):                                                   # north, east, south, west, each seen from outside
        a, b = (i + 1) % 4, i
        k.quad_uv([(lo[a][0], 12.92, lo[a][1]), (lo[b][0], 12.92, lo[b][1]), (hi[b][0], 14.30, hi[b][1]), (hi[a][0], 14.30, hi[a][1])],
                  [(u0, v0), (u1, v0), ((u0 + u1) / 2, v1), ((u0 + u1) / 2, v1)])
    cx = GW - 0.90
    if not far:
        k.box(cx - 0.91, cx + 0.91, -0.45, FY, -13.41, -11.59, lm, "SNW")
    k.box(cx - 0.85, cx + 0.85, FY, 13.0, -13.35, -11.65, p["chimney"].uv(), "SNEW")
    if not far:
        k.box(cx - 0.99, cx + 0.99, 12.98, 13.22, -13.49, -11.51, ll, "SNEWU")
    if far:
        oh.bake(k, strength=0.3, inset=2.0)
        return k
    # ---------------- jambs at the two doors
    oh.jambs(k, ll, "south", -1.4, 1.4, FY, FY + 2.70, BS, T, sill=ll)
    oh.jambs(k, ll, "north", -1.2, 1.2, FY, FY + 2.50, GN, T, sill=ct)
    k.box(-1.46, 1.46, FY + 2.70, FY + 2.93, BS - 0.20, BS + 0.04, tr, "SND")

    # ---------------- indoors: classrooms, corridor, foyer
    k.start_inside()
    x0, x1, zf, zb = W + T, E - T, BS - T, BN + T
    oh.floor(k, p["terrazzo"], x0, x1, BN + 0.36, zf, FL, big=9.0)
    oh.floor(k, p["ceil"], x0, x1, BN + 0.36, zf, CEIL, big=10.0, down=True)
    wall(k, p["in_front"], "north", x0, x1, FY, CEIL, zf, holes=front_door)
    k.south(x0, GW, FY, CEIL, zb, p["in_back"].uv())
    k.south(GE, x1, FY, CEIL, zb, op.flip(p["in_back"].uv()))
    k.east(zb, zf, FY, CEIL, x0, p["in_end"].uv())
    k.west(zb, zf, FY, CEIL, x1, p["in_end"].uv())
    arch = [(0.0, 4.0, FY, FY + 2.90)]
    wall(k, p["arch"], "south", GW + T, GE - T, FY, CEIL, BN + 0.36, holes=arch)
    for cz in (6.40, 10.60):
        inner = 1 if cz < 8.5 else -1                                        # which face looks onto the corridor
        for a, b, key in ((x0, -3.20, "corr_w"), (3.20, x1, "corr_e")):
            faces = (("south", cz + 0.11, inner > 0), ("north", cz - 0.11, inner < 0))
            for way, z, corridor in faces:
                r = p[key if corridor else "rooms"]
                getattr(k, way)(a, b, FY, CEIL, z, r.uv(0, 0, b - a, CEIL - FY))
            end = k.east if a < 0 else k.west
            end(cz - 0.11, cz + 0.11, FY, CEIL, -3.20 if a < 0 else 3.20, p["plain"].uv())
        for x in (-16.0, -6.5, 6.5, 16.0):
            z = cz + inner * 0.28
            k.box(x - 2.3, x + 2.3, FL, FY + 1.84, z - 0.19, z + 0.19, p["locker"].uv(), ("S" if inner > 0 else "N") + "EWU",
                  uvs={("S" if inner > 0 else "N"): p["lockers"].uv()})
    for x in (-1.32, 1.32):
        oh.leaf(k, p["leaf"], "z", x, BS - T - 1.27, BS - T - 0.03, FL, FY + 2.63, 0.035, BS - T - 1.27)
    for x in (-1.12, 1.12):
        oh.leaf(k, p["leaf"], "z", x, GN + T + 0.03, GN + T + 1.09, FL, FY + 2.44, 0.035, GN + T + 1.09)
    # ---------------- the gym
    gx0, gx1, gn = GW + T, GE - T, GN + T
    k.up(gx0, gx1, gn, BN + 0.36, FL, p["court"].uv())
    oh.floor(k, p["ceil"], gx0, gx1, gn, BN, GCEIL, big=9.0, down=True)
    wall(k, p["in_gym_n"], "south", gx0, gx1, FY, GCEIL, gn, holes=yard_door)
    k.east(gn, BN, FY, GCEIL, gx0, p["in_gym_side"].uv())
    k.west(gn, BN, FY, GCEIL, gx1, op.flip(p["in_gym_side"].uv()))
    wall(k, p["arch"], "north", gx0, gx1, FY, CEIL, BN + 0.06, holes=arch)
    k.north(gx0, gx1, CEIL, GCEIL, BN, p["plain"].uv())
    oh.jambs(k, p["limelight"].uv(), "north", -2.0, 2.0, FY, FY + 2.90, BN + 0.06, 0.30)

    def inside(q):
        x, y, z = q
        if W + T - 0.02 < x < E - T + 0.02 and BN - 0.02 < z < BS - T + 0.02 and 0.0 < y < CEIL + 0.01:
            return 0.93
        if GW + T - 0.02 < x < GE - T + 0.02 and GN + T - 0.02 < z < BN + 0.4 and 0.0 < y < GCEIL + 0.01:
            return 0.95
        return None
    oh.bake(k, strength=0.4, inset=1.5, inside=inside)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_school_small", {"": dict(seed=4404)}, paint, model, "The painted ward school.")
