"""The 1962 Technical College hall, painted: buff brick and blue glass behind stone fins, and the trades shop beside it.

Run with:  python3 art/build.py oxgate_tech_college_painted
Today's shape and solid (art/oxgate_tech_college.py). Students use it: a path worn to the doors, night-class lamps left
on upstairs, somebody's drawings still pinned up, a gearbox in pieces on the shop bench and oil under the lathe.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_home_paint as hm
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

BUFF, CONC, STONE, ALU, TEAL, SLATE = "#c3a574", "#cfcbc0", "#e2ddd0", "#aeb5bc", "#2f4f5e", "#41474f"
BRONZE, STEEL, WALNUT, TEAK, MTEAL, RED, YEL = "#3d352c", "#2e343b", "#5e3f2a", "#9a6c40", "#346e6b", "#a8342a", "#d6a224"
AX0, AX1, AZ0, AZ1 = -12.0, 2.8, -5.6, 4.2
SX0, SX1, SZ0, SZ1 = 2.8, 12.2, -5.6, 3.8
WT, FY, H, SH = 0.38, 0.04, 8.40, 5.95
DOOR = (0.5, 2.2, FY, 2.64)
BAY = (7.5, 3.8, FY, 3.44)
INNER = (-0.9, 1.4, FY, 2.50)
FINS = [-11.0 + 9.2 / 6 * i for i in range(7)]


def brick(r):
    cv.brickwork(r, BUFF)
    cv.grime(r, runs=int(r.mw / 2.2), high=1.6, amount=0.35)


def facade(s, name, front):
    """One long side of the teaching wing. front: seen from +z, else from -z (the picture runs the other way)."""
    r = ot.block(s, name, AX1 - AX0, H, 36)
    u = (lambda x: x - AX0) if front else (lambda x: AX1 - x)
    brick(r)
    r.fill("#8f8b80", r.box(0, 0, r.mw, 0.5))                                     # the plinth
    r.shade(r.box(0, 0.5, r.mw, 0.56), "#3a2c22", 0.5)

    def glass(xa, xb, y0, y1, marks, mulls, seed, lit):
        a, b = sorted((u(xa), u(xb)))
        r.shade(r.box(a - 0.15, y0 - 0.25, b + 0.15, y0), "#3a2c22", 0.45)
        r.fill(ALU, r.box(a - 0.08, y0 - 0.08, b + 0.08, y1 + 0.08))
        ys = [y0] + marks + [y1]
        w = (b - a) / mulls
        for i in range(mulls):
            for j, (p, q) in enumerate(zip(ys, ys[1:])):
                if 3.4 < p < 3.7:
                    r.fill(TEAL, r.box(a + i * w, p, a + (i + 1) * w, q))
                    r.light(r.box(a + i * w + 0.1, q - 0.2, a + (i + 1) * w - 0.1, q - 0.1), alpha=0.18)
                    continue
                on = (i * 5 + j * 3 + seed) % 7 < lit
                op.pane(r, a + i * w + 0.05, p + 0.05, a + (i + 1) * w - 0.05, q - 0.05, blind=(0.0, 0.3, 0.0, 0.55, 0.0)[(i + 2 * j) % 5],
                        seed_x=i * 1.7 + j, lights=on, warm=0.7 if on and i % 3 == 0 else 0.0)
        for i in range(mulls + 1):
            r.fill(ALU, r.box(a + i * w - 0.045, y0, a + i * w + 0.045, y1))
        for y in ys:
            r.fill(ALU, r.box(a, y - 0.045, b, y + 0.045))
    glass(-11.0, -1.8, 0.85, 7.85, [2.85, 3.54, 4.66, 6.40], 6, 2 if front else 4, 2)
    for x in FINS:                                                                # the fins' shadows
        a = u(x)
        r.shade(r.box(a + 0.08, 0.75, a + 0.4, 7.9), "#14202c", 0.3)
    glass(-1.4, 2.2, 4.60, 7.80, [6.20], 3, 1, 3)
    a, b = sorted((u(-0.7), u(1.7)))
    r.fill(ALU, r.box(a, 2.64, b, 2.82))
    r.shade(r.box(a, 2.82, b, 2.9), "#2a2018", 0.5)
    for x in (-11.6, 2.45):                                                       # downpipes
        a = u(x)
        r.shade(r.box(a + 0.06, 0.3, a + 0.2, H), "#2a2018", 0.45)
        r.fill("#6c6a62", r.box(a - 0.07, 0.3, a + 0.07, H))
        r.drip(a, 0.9, 0.8, 0.35, "#4a4a30", 0.55)
    if front:                                                                    # under the canopy, a noticeboard
        r.shade(r.box(u(-2.3), 2.4, u(3.0), 3.4) * op.ramp(r.Y, 2.4, 3.4), "#3a3028", 0.55)
        hm.poster(r, u(2.0), 1.1, 0.34, 0.5, "#e8d060", "#2f4f5e")
    r.shade(op.ramp(r.Y, H - 0.7, H), "#3a2c22", 0.4)
    a, b = sorted((u(-0.6), u(1.6)))
    r.fill("#2a2622", r.box(a, 0, b, 2.64))                                        # dark within: what the far copy shows
    return r


def shopwall(s, name, window):
    r = ot.block(s, name, 9.4, SH, 36)
    brick(r)
    r.fill("#8f8b80", r.box(0, 0, 9.4, 0.4))
    if window:
        r.fill(STEEL, r.box(1.0, 3.38, 8.4, 4.92))
        ot.glazing(r, 1.1, 3.45, 8.3, 4.85, 8, STEEL)
        r.fill(STONE, r.box(0.9, 3.22, 8.5, 3.40))
        r.shade(r.box(0.9, 3.05, 8.5, 3.22), "#3a2c22", 0.4)
        for x in (1.6, 4.3, 7.9):
            r.drip(x, 3.2, 1.6, 0.3, "#4a4038", 0.45)
        r.fill("#8d9298", r.box(6.9, 0.9, 7.7, 1.7))                               # the fuse box and its conduit
        r.fill(YEL, r.box(7.2, 1.15, 7.45, 1.45))
        r.fill("#6c6a62", r.box(7.28, 1.7, 7.36, 3.2))
    else:                                                                        # the front, round the roll-up door
        u = BAY[0] - SX0
        r.fill("#2a2622", r.box(u - 1.9, 0, u + 1.9, 3.44))
        r.fill(CONC, r.box(u - 2.3, 3.44, u + 2.3, 4.0))
        r.shade(r.box(u - 2.3, 3.36, u + 2.3, 3.44), "#2a2018", 0.6)
        for side in (-2.05, 2.05):
            for k in range(8):
                r.fill((YEL, "#2a2620")[k % 2], r.box(u + side - 0.11, 0.05 + 0.3 * k, u + side + 0.11, 0.35 + 0.3 * k))
        r.fill("#2c4a48", r.box(0.5, 4.5, 1.9, 5.2))                               # an extract grille
        for k in range(5):
            r.fill("#8a9298", r.box(0.6, 4.57 + 0.12 * k, 1.8, 4.62 + 0.12 * k))
    r.shade(op.ramp(r.Y, SH - 0.5, SH), "#3a2c22", 0.35)
    return r


def paint(s, st):
    p = {}
    p["front"] = facade(s, "front", True)
    p["back"] = facade(s, "back", False)
    r = p["west"] = ot.block(s, "west", 9.8, H, 30)
    brick(r)
    r.fill("#8f8b80", r.box(0, 0, 9.8, 0.5))
    for y in (3.7, 4.4):
        cv.band(r, y, y + 0.14, CONC)
    for x in (2.2, 7.4):                                                          # stair windows, slits
        r.fill(ALU, r.box(x - 0.35, 1.2, x + 0.35, 7.4))
        ot.glazing(r, x - 0.27, 1.3, x + 0.27, 7.3, 1, ALU, lit=False)
        for k in range(1, 6):
            r.fill(ALU, r.box(x - 0.3, 1.3 + k, x + 0.3, 1.38 + k))
    r.drip(5.0, 3.6, 2.2, 0.7, "#5a4a38", 0.4)
    p["upper"] = r = ot.block(s, "upper", 9.8, H, 24)
    brick(r)
    for x in (1.8, 4.9, 8.0):
        cv.window(r, x, 6.5, 1.5, 1.2, 3, 0.62, trim=STONE, frame=ALU)
    p["shopfront"] = shopwall(s, "shop front", False)
    p["shopside"] = shopwall(s, "shop side", True)

    p["fascia"] = r = ot.strip(s, "fascia", 6.0, 0.34, 64)
    r.fill(CONC)
    r.mottle(1.0, 0.3, 0.14)
    r.shade(r.box(0, 0, 6, 0.06), "#3a362c", 0.6)
    for x in (0.9, 2.7, 4.6):
        r.drip(x, 0.34, 0.3, 0.2, "#4a4438", 0.55)
    p["rooftop"] = r = ot.block(s, "roof", 15.5, 10.5, 24)
    r.fill(CONC)
    r.fill("#585c60", r.box(0.4, 0.4, 15.1, 10.1))
    r.mottle(2.5, 2.5, 0.2)
    r.mottle(0.1, 0.1, 0.12, octaves=1)
    for x, y in ((4.0, 7.8), (11.5, 3.0)):
        r.shade(r.oval(x, y, 1.1, 0.7, 0.6), "#2a2c30", 0.5)
    p["soffit"] = ot.flat(s, "soffit", "#a9a69d", 0.14)
    p["louvre"] = r = ot.block(s, "louvre", 5.6, 1.24, 40)
    r.fill("#a9a69d")
    r.mottle(1.2, 0.5, 0.14)
    r.fill(STEEL, r.box(0.7, 0.27, 4.9, 0.99))
    for k in range(5):
        r.fill("#70777f", r.box(0.75, 0.33 + 0.13 * k, 4.85, 0.39 + 0.13 * k))
    r.drip(1.4, 0.27, 0.27, 0.3, "#7a4a2a", 0.6)
    p["coping"] = r = ot.block(s, "coping", 9.76, 9.76, 28)
    r.fill("#4a5058")
    r.mottle(2.0, 2.0, 0.2)
    for m in (r.box(0, 0, 9.76, 0.25), r.box(0, 9.51, 9.76, 9.76), r.box(0, 0, 0.25, 9.76), r.box(9.51, 0, 9.76, 9.76)):
        r.fill(CONC, m)
    r.shade(r.noise(1.5, 1.5) ** 2, "#3a3428", 0.35)
    p["saw"] = r = ot.block(s, "saw roof", 8.6, 2.9, 32)
    r.fill(SLATE)
    r.mottle(1.5, 1.0, 0.16)
    for k in range(15):
        r.light(r.box(0.6 * k, 0, 0.6 * k + 0.06, 2.9), alpha=0.3)
        r.shade(r.box(0.6 * k + 0.06, 0, 0.6 * k + 0.12, 2.9), "#14181c", 0.5)
    for x in (1.1, 4.4, 7.0):
        r.drip(x, 2.6, 1.8, 0.3, "#8a5030", 0.45)
    p["sawglass"] = r = ot.block(s, "saw glass", 8.6, 1.54, 40)
    r.fill("#596068")
    ot.glazing(r, 0.2, 0.35, 8.4, 1.4, 6, STEEL)
    r.shade(r.noise(0.8, 0.4) ** 2, "#4a4a40", 0.35)                                # never washed
    p["sawend"] = r = ot.block(s, "saw end", 2.55, 1.54, 40)
    r.fill("#5a626a")
    r.mottle(0.5, 0.5, 0.14)
    for k in range(1, 8):
        r.shade(r.box(0.33 * k, 0, 0.33 * k + 0.03, 1.54), "#14181c", 0.45)
    p["fin"] = r = ot.block(s, "fin", 0.56, 7.24, 40)
    r.fill(STONE)
    r.mottle(0.3, 1.2, 0.1)
    for k in range(1, 6):
        r.shade(r.box(0, 1.2 * k, 0.56, 1.2 * k + 0.025), "#6a5e4c", 0.6)
    r.shade(1 - op.ramp(r.Y, 0, 1.0), "#7a6a50", 0.4)
    r.drip(0.28, 7.24, 2.6, 0.2, "#8a8270", 0.4)
    p["canopy"] = r = ot.block(s, "canopy edge", 5.8, 0.56, 56)
    r.fill(CONC)
    r.mottle(1.0, 0.3, 0.12)
    r.shade(r.box(0, 0, 5.8, 0.09), "#4a453c", 0.55)
    for x in (0.5, 4.9):
        r.drip(x, 0.56, 0.45, 0.2, "#5a5446", 0.6)
    p["sign"] = r = ot.block(s, "sign", 5.56, 0.64, 56)                              # blank: nobody has paid the letterer
    r.fill(BRONZE)
    r.fill("#e9e3d2", r.box(0.08, 0.06, 5.48, 0.58))
    r.mottle(1.2, 0.3, 0.07)
    for x in (0.15, 5.41):
        r.fill("#8a7a58", r.oval(x, 0.32, 0.03, 0.03))
        r.drip(x, 0.3, 0.24, 0.06, "#7a5a38", 0.5)
    p["canopyunder"] = r = ot.block(s, "canopy under", 5.8, 3.25, 32)
    r.fill("#bab6aa")
    r.mottle(1.2, 1.0, 0.12)
    for x in (1.25, 3.55):
        r.fill("#f7e6b8", r.box(x, 1.25, x + 1.35, 1.9))
        op.glows(r, x, 1.25, x + 1.35, 1.9)
    r.shade(r.oval(5.0, 2.5, 0.5, 0.4, 0.7), "#6a5030", 0.45)                       # the leak
    p["mono"] = r = ot.block(s, "monument", 3.8, 1.36, 48)
    cv.brickwork(r, BUFF)
    r.fill(BRONZE, r.box(0.24, 0.3, 3.56, 1.24))
    r.fill("#e9e3d2", r.box(0.32, 0.37, 3.48, 1.17))
    r.fill("#c89a2a", r.oval(1.9, 0.77, 0.27, 0.27))                                 # the college's cog
    r.fill("#e9e3d2", r.oval(1.9, 0.77, 0.12, 0.12))
    cv.grime(r, runs=3, high=0.5)
    p["monoend"] = r = ot.block(s, "monument end", 0.58, 1.36, 48)
    cv.brickwork(r, BUFF)
    p["cap"] = ot.flat(s, "cap", CONC, 0.18)
    p["hedge"] = r = ot.block(s, "hedge", 4.6, 0.9, 40)
    r.fill("#3a5a33")
    r.mottle(0.2, 0.2, 0.4)
    r.mottle(0.07, 0.07, 0.3, octaves=1)
    r.shade(1 - op.ramp(r.Y, 0, 0.5), "#10200c", 0.5)
    p["teak"] = r = ot.block(s, "teak", 1.85, 0.52, 56)
    r.fill(TEAK)
    r.mottle(0.6, 0.1, 0.2)
    for k in (1, 2, 3):
        r.shade(r.box(0, 0.13 * k, 1.85, 0.13 * k + 0.03), "#24160a", 0.8)
    p["iron"] = ot.flat(s, "iron", STEEL, 0.12)
    p["yellow"] = r = ot.block(s, "yellow", 0.16, 1.0, 64)
    r.fill(YEL)
    r.shade((1 - op.ramp(r.Y, 0, 0.45)) * r.noise(0.06, 0.1), "#3a2a18", 0.85)

    p["plaza"] = r = ot.block(s, "plaza", 25.2, 15.6, 30)                            # foot of the picture: the road's side
    r.fill("#b3afa5")
    r.mottle(3.0, 3.0, 0.13)
    for k in range(1, 14):
        r.shade(r.box(1.8 * k, 0, 1.8 * k + 0.05, 15.6), "#48433a", 0.5)
    for k in range(1, 9):
        r.shade(r.box(0, 1.8 * k, 25.2, 1.8 * k + 0.05), "#48433a", 0.5)
    u, v = (lambda x: x + 12.5), (lambda z: 8.7 - z)
    r.shade(r.poly([(u(-1.0), v(4.2)), (u(2.0), v(4.2)), (u(3.4), 0), (u(-2.0), 0)]), "#6a5a44", 0.18)   # the way in, worn
    r.shade(r.poly([(u(5.6), v(3.8)), (u(9.4), v(3.8)), (u(10.2), 0), (u(5.0), 0)]), "#4a4038", 0.22)
    for _ in range(14):
        r.shade(r.oval(u(float(r.rng.uniform(5.8, 9.4))), v(float(r.rng.uniform(4.2, 8.4))), 0.35, 0.22, 0.4), "#2c2822", 0.3)
    for _ in range(110):
        r.shade(r.oval(float(r.rng.uniform(1, 24)), float(r.rng.uniform(0.3, 6.0)), 0.045, 0.04), "#4a463e", 0.6)
    for _ in range(60):
        r.fill(("#8a7a2c", "#9a5a26", "#687038")[int(r.rng.integers(3))], r.oval(u(float(r.rng.uniform(-12.2, -3))), v(float(r.rng.uniform(4.6, 8.6))), 0.08, 0.055), 0.75)
    r.shade(r.box(u(-12), v(4.9), u(2.8), v(4.2)), "#4a4438", 0.2)
    p["edge"] = ot.flat(s, "plaza edge", "#8a867c", 0.18)

    # the commons
    W, D, HI = 4.47, 9.04, 8.32

    def hall(name, length):
        r = ot.block(s, name, length, HI, 34)
        cv.brickwork(r, "#c3a574")
        r.fill("#ded6c2", r.box(0, 2.8, length, HI))
        r.mottle(2.0, 2.0, 0.07)
        r.fill(WALNUT, r.box(0, 2.7, length, 2.86))
        r.fill("#8a867c", r.box(0, 0, length, 0.14))
        return r
    r = p["hfront"] = hall("hall front", W)
    ot.glazing(r, 0.45, 4.5, W - 0.5, 7.8, 3, ALU, day=True)
    r = p["hback"] = hall("hall back", W)
    ot.glazing(r, 0.5, 4.5, W - 0.45, 7.8, 3, ALU, day=True)
    r = p["hwest"] = hall("hall west", D)
    u = 3.82 - (-2.2)                                                              # the directory board
    r.fill(BRONZE, r.box(u - 0.81, 1.36, u + 0.81, 2.48))
    r.fill("#e9e3d2", r.box(u - 0.73, 1.44, u + 0.73, 2.40))
    for k in range(5):
        r.fill("#8a8478", r.box(u - 0.6, 1.58 + 0.16 * k, u + 0.55 - 0.1 * (k % 3), 1.62 + 0.16 * k))
    for k, x in enumerate((0.5, 1.7, 2.9)):                                       # students' drawings, pinned crooked
        y = 3.3 + 0.12 * (k % 2)
        r.fill("#33567a" if k == 1 else "#f2eee0", r.box(x, y, x + 0.95, y + 0.75))
        ink = "#e8f0f8" if k == 1 else "#2a3a5a"
        r.fill(ink, r.oval(x + 0.32, y + 0.38, 0.2, 0.2) - r.oval(x + 0.32, y + 0.38, 0.16, 0.16))
        for j in range(3):
            r.fill(ink, r.box(x + 0.58, y + 0.18 + 0.17 * j, x + 0.86, y + 0.21 + 0.17 * j))
    r.fill("#24282a", r.oval(4.6, 6.0, 0.55, 0.55))                                  # a clock
    r.fill("#f0ead8", r.oval(4.6, 6.0, 0.47, 0.47))
    r.fill("#24282a", r.line(4.6, 6.0, 4.6, 6.36, 0.05))
    r.fill("#24282a", r.line(4.6, 6.0, 4.88, 5.92, 0.06))
    r = p["heast"] = hall("hall east", D)
    for x, c in ((1.0, "#c8402e"), (2.0, "#e8d060"), (7.2, "#5a8a9a")):
        hm.poster(r, x, 1.25, 0.7, 0.95, c, "#2a2620")
    r.fill("#c9a86a", r.box(3.0, 3.6, 6.0, 4.3))                                     # a felt pennant, no words
    r.fill("#2f4f5e", r.poly([(3.1, 4.2), (5.9, 3.95), (3.1, 3.7)]))
    p["terrazzo"] = r = ot.block(s, "terrazzo", 4.8, 9.2, 48)
    r.fill("#d8d2c4")
    r.mottle(1.0, 1.0, 0.08)
    r.mottle(0.05, 0.05, 0.2, octaves=1)
    for k in range(1, 4):
        r.fill("#a89a78", r.box(1.2 * k, 0, 1.2 * k + 0.03, 9.2))
    for k in range(1, 8):
        r.fill("#a89a78", r.box(0, 1.2 * k, 4.8, 1.2 * k + 0.03))
    r.shade(r.box(1.8, 0, 3.6, 9.2) * r.noise(0.8, 1.5), "#6a5a40", 0.3)
    p["ceil"] = r = ot.block(s, "ceiling", W, D, 20)
    r.fill("#cfcabc")
    for k in range(1, 8):
        r.shade(r.box(0, 1.2 * k, W, 1.2 * k + 0.05), "#6a665c", 0.6)
    for y in (2.2, 6.8):
        r.fill("#f7ecc8", r.box(1.6, y - 0.3, 2.9, y + 0.3))
        op.glows(r, 1.6, y - 0.3, 2.9, y + 0.3)
    p["jamb"] = ot.flat(s, "jamb", ALU, 0.14)
    p["desk"] = r = ot.block(s, "desk", 2.4, 1.0, 48)
    r.fill(WALNUT)
    r.mottle(0.1, 0.7, 0.2)
    for k in range(1, 8):
        r.shade(r.box(0.3 * k, 0, 0.3 * k + 0.02, 1.0), "#20100a", 0.6)
    ot.foot(r, 0.4)
    p["desktop"] = r = ot.block(s, "desk top", 0.98, 2.52, 48)
    r.fill("#ddd6c6")
    r.mottle(0.3, 0.5, 0.1)
    r.fill("#f4f0e2", r.box(0.25, 0.5, 0.65, 1.0))
    r.fill("#24282a", r.box(0.2, 1.5, 0.55, 1.8))
    r.fill("#b0503a", r.oval(0.65, 2.1, 0.1, 0.1))
    p["case"] = r = ot.block(s, "vitrine", 1.85, 0.9, 56)
    r.fill("#38586a")
    for x, c in ((0.3, "#c8a040"), (0.85, "#b8c0c8"), (1.35, "#c87040")):           # the best work of the year
        r.fill(c, r.oval(x + 0.1, 0.38, 0.2, 0.2))
        r.fill("#38586a", r.oval(x + 0.1, 0.38, 0.07, 0.07))
        r.fill("#e8e4d8", r.box(x - 0.05, 0.05, x + 0.25, 0.12))
    r.fill(ALU, r.box(0, 0.84, 1.85, 0.9))
    r.light(r.line(0.2, 0.1, 0.8, 0.85, 0.12, 0.05), alpha=0.25)

    # the trades shop
    SW, SD, SHI = SX1 - WT - SX0, SZ1 - WT - (SZ0 + WT), 5.89

    def bay(name, length):
        r = ot.block(s, name, length, SHI, 32)
        cv.brickwork(r, "#b89e74")
        r.fill("#4f6a66", r.box(0, 0, length, 1.3))
        r.fill("#c8b060", r.box(0, 1.3, length, 1.38))
        r.shade((1 - op.ramp(r.Y, 0, 1.6)) * r.noise(0.6, 0.5), "#1c1810", 0.5)
        ot.under(r, 0.4, 0.8)
        return r
    r = p["sfront"] = bay("shop inside front", SW)
    r = p["sback"] = bay("shop inside back", SW)
    ot.glazing(r, 1.1, 3.4, 7.9, 4.8, 7, STEEL, day=True)
    r = p["seast"] = bay("shop inside east", SD)
    ot.glazing(r, 0.9, 3.4, 7.8, 4.8, 7, STEEL, day=True)
    r.fill("#a8845a", r.box(3.2, 1.55, 7.0, 3.05))                                  # the tool board over the bench
    for k, x in enumerate((3.55, 3.95, 4.35, 4.75)):
        r.fill("#3a4046", r.line(x, 1.9, x, 2.75 - 0.1 * k, 0.09))
        r.fill("#3a4046", r.oval(x, 2.78 - 0.1 * k, 0.12, 0.12))
    r.fill("#3a4046", r.oval(5.45, 2.35, 0.36, 0.36) - r.oval(5.45, 2.35, 0.26, 0.26))
    r.fill("#b03028", r.box(6.1, 1.8, 6.75, 2.15))
    r = p["swest"] = bay("shop inside west", SD)
    hm.poster(r, 6.6, 1.7, 0.9, 1.2, "#f0ead8", "#8a2a20")
    r.fill("#c8402e", r.box(0.6, 0.8, 0.86, 1.6))                                    # an extinguisher
    r.fill("#24282a", r.oval(8.2, 2.6, 0.3, 0.38))                                   # a welding mask on its nail
    r.fill("#7a9a50", r.box(8.05, 2.6, 8.35, 2.72))
    p["shopfloor"] = r = ot.block(s, "shop floor", 8.9, 8.9, 34)
    r.fill("#76797c")
    r.mottle(2.0, 2.0, 0.2)
    for x, y, rad in ((3.3, 4.8, 1.2), (6.8, 6.8, 0.6), (2.6, 4.2, 0.6), (5.0, 1.6, 0.8)):
        r.shade(r.oval(x, y, rad, rad * 0.7, 0.6) * r.noise(0.5, 0.5), "#14100a", 0.8)
    for k in range(22):                                                             # the yellow line round the lathe
        r.fill(YEL, r.box(1.0 + 0.2 * k, 2.6, 1.14 + 0.2 * k, 2.72), 0.85)
        r.fill(YEL, r.box(1.0 + 0.2 * k, 6.1, 1.14 + 0.2 * k, 6.22), 0.6)
    for _ in range(90):
        x, y = float(r.rng.uniform(0.5, 8.4)), float(r.rng.uniform(0.5, 8.4))
        r.fill("#c8ccd0", r.line(x, y, x + float(r.rng.uniform(-0.12, 0.12)), y + float(r.rng.uniform(-0.12, 0.12)), 0.025), 0.7)
    p["shopceil"] = r = ot.block(s, "shop ceiling", SW, SD, 16)
    r.fill("#8a8e90")
    for y in (1.3, 4.1, 6.9):
        r.fill("#c8e0e8", r.box(0.4, y - 0.55, SW - 0.4, y + 0.35))                  # up into the north lights
        r.fill("#f7ecc8", r.box(3.0, y + 0.55, 5.6, y + 0.85))
        op.glows(r, 3.0, y + 0.55, 5.6, y + 0.85)
    for y in (2.6, 5.4):
        r.fill("#3a4046", r.box(0, y, SW, y + 0.25))
    p["lathe"] = r = ot.block(s, "lathe", 2.4, 1.16, 56)
    r.fill(MTEAL)
    r.mottle(0.4, 0.3, 0.16)
    r.fill("#24383a", r.box(0.55, 0.1, 1.85, 0.6))
    r.raised(0.08, 0.08, 0.5, 1.08, 0.04)
    r.raised(1.9, 0.08, 2.32, 1.08, 0.04)
    r.fill("#c8ccd0", r.box(0, 0.98, 2.4, 1.1))
    for x in (0.9, 1.3, 1.6):
        r.fill("#c8ccd0", r.oval(x, 0.8, 0.11, 0.11))
        r.fill("#24282a", r.oval(x, 0.8, 0.04, 0.04))
    ot.foot(r, 0.5)
    p["steel"] = r = ot.block(s, "bed steel", 1.65, 0.3, 56)
    r.fill("#b4bac0")
    r.mottle(0.3, 0.08, 0.2)
    r.shade(r.box(0, 0.12, 1.65, 0.17), "#20262c", 0.6)
    p["chest"] = r = ot.block(s, "tool chest", 1.35, 1.28, 56)
    r.fill(RED)
    for k in range(6):
        r.shade(r.box(0.05, 0.12 + 0.19 * k, 1.3, 0.15 + 0.19 * k), "#2a0c08", 0.8)
        r.fill("#d0d4d8", r.box(0.3, 0.22 + 0.19 * k, 1.05, 0.25 + 0.19 * k))
    r.mottle(0.4, 0.4, 0.12)
    p["bench"] = r = ot.block(s, "bench top", 0.96, 3.6, 40)
    r.fill("#5a6066")
    r.mottle(0.3, 0.3, 0.25)
    for y, c in ((0.5, "#c8a040"), (1.0, "#b8c0c8"), (2.7, "#8a4a2a")):              # a gearbox in pieces
        r.fill(c, r.oval(0.5, y, 0.22, 0.22))
        r.fill("#2a2e32", r.oval(0.5, y, 0.07, 0.07))
    r.fill("#d8d0bc", r.box(0.15, 1.6, 0.75, 2.3))
    return p


def saw(t, p, z0, z1, far):
    x0, x1, y = 3.2, 11.8, SH
    hi, lo = y + 1.54, y + 0.14
    sh.shape(t, p["saw"], [(x0, lo, z1), (x1, lo, z1), (x1, hi, z0), (x0, hi, z0)], [(0, 0), (8.6, 0), (8.6, 2.9), (0, 2.9)], 1.05)
    sh.shape(t, p["sawglass"], [(x1, y, z0), (x0, y, z0), (x0, hi, z0), (x1, hi, z0)], [(0, 0), (8.6, 0), (8.6, 1.54), (0, 1.54)])
    e = p["sawend"]
    sh.shape(t, e, [(x1, y, z1), (x1, y, z0), (x1, hi, z0), (x1, lo, z1)], [(0, 0), (2.55, 0), (2.55, 1.54), (0, 0.14)])
    sh.shape(t, e, [(x0, y, z0), (x0, y, z1), (x0, lo, z1), (x0, hi, z0)], [(0, 0), (2.55, 0), (2.55, 0.14), (0, 1.54)])


def model(t, p, st, far):
    cx, cz = (AX0 + AX1) / 2, (AZ0 + AZ1) / 2
    # the plaza
    t.flat_up(-12.5, 12.7, -6.9, 8.7, FY, p["plaza"], whole=True)
    # the teaching wing
    t.wall("south", AZ1, AX0, AX1, FY, H, p["front"], [] if far else [DOOR], Y0=0)
    t.wall("north", AZ0, AX0, AX1, FY, H, p["back"], [] if far else [DOOR], Y0=0)
    t.face("west", AZ0, AZ1, FY, H, AX0, p["west"], whole=True)
    t.face("east", AZ0, AZ1, SH, H, AX1, p["upper"], AZ0, AZ1, Y0=0)
    t.face("east", SZ1, AZ1, FY, SH, AX1, p["west"], whole=True)
    t.box((cx, H + 0.14, cz), (AX1 - AX0 + 0.72, 0.34, AZ1 - AZ0 + 0.72), p["fascia"], sides="SNEWU" if far else "SNEWUD",
          per={"U": p["rooftop"], "D": p["soffit"]})
    t.box((-5.4, 9.02, -1.1), (5.6, 1.24, 3.6), p["louvre"], sides="SNEWU", per={"U": p["soffit"]})
    # the shop wing
    t.wall("south", SZ1, SX0, SX1, FY, SH, p["shopfront"], [] if far else [BAY], Y0=0)
    t.face("north", SX0, SX1, FY, SH, SZ0, p["shopside"], whole=True)
    t.face("east", SZ0, SZ1, FY, SH, SX1, p["shopside"], whole=True)
    scx, scz = (SX0 + SX1) / 2, (SZ0 + SZ1) / 2
    t.box((scx, SH + 0.10, scz), (9.76, 0.24, 9.76), p["fascia"], sides="SNEWU", per={"U": p["coping"]})
    for z0, z1 in ((-4.9, -2.35), (-2.15, 0.40), (0.60, 3.15)):
        saw(t, p, z0, z1, far)
    # the canopy and its sign
    t.box((0.5, 3.66, 5.75), (5.8, 0.56, 3.25), p["canopy"], sides="SEWU" if far else "SNEWUD",
          per={"U": p["soffit"], "D": p["canopyunder"]})
    t.face("south", -2.28, 3.28, 3.36, 4.00, 7.46, p["sign"], whole=True, ground=False)
    for x in (-1.75, 2.75):
        t.box((x, 1.72, 7.05), (0.18, 3.36, 0.18), p["iron"], sides="S" if far else "SNEW")
    # the monument sign and hedge
    t.box((-8.4, 0.72, 6.75), (3.8, 1.36, 0.58), p["monoend"], sides="SNEW" if far else "NEW", per={"S": p["mono"], "N": p["mono"]})
    if not far:
        t.face("south", -10.3, -6.5, 0.04, 1.40, 7.04, p["mono"], whole=True)
    t.box((-8.4, 1.44, 6.75), (3.98, 0.14, 0.72), p["cap"], sides="SNEWU")
    if far:
        return
    t.box((-8.4, 0.42, 5.40), (4.6, 0.76, 0.9), p["hedge"], sides="SNEWU")
    # the fins
    for face_z, way in ((AZ1, 1), (AZ0, -1)):
        for x in FINS:
            t.box((x, 4.35, face_z + way * 0.30), (0.16, 7.24, 0.56), p["fin"], sides="SEWUD" if way > 0 else "NEWUD")
    # the yard
    for z, o in ((-6.9, "north"), (8.7, "south")):
        t.face(o, -12.5, 12.7, 0.0, FY, z, p["edge"], whole=True, ground=False)
    for x, o in ((-12.5, "west"), (12.7, "east")):
        t.face(o, -6.9, 8.7, 0.0, FY, x, p["edge"], whole=True, ground=False)
    t.box((-4.6, 0.45, 5.85), (1.85, 0.08, 0.52), p["teak"], sides="SNEWUD")
    t.box((-4.6, 0.78, 5.63), (1.85, 0.28, 0.06), p["teak"], sides="SNEWU")
    for x in (-5.34, -3.86):
        t.box((x, 0.23, 5.85), (0.08, 0.38, 0.48), p["iron"], sides="SNEW")
    for i in range(5):
        x = -5.56 + 0.48 * i
        for z in (7.23, 7.67):
            t.box((x, 0.42, z), (0.05, 0.72, 0.05), p["iron"], sides="SNEW")
        t.box((x, 0.78, 7.45), (0.05, 0.05, 0.48), p["iron"], sides="SNEWU")
    t.box((-4.6, 0.06, 7.45), (2.4, 0.05, 0.56), p["iron"], sides="SNEWU")
    for x in (5.3, 9.7):
        t.box((x, 0.54, SZ1 + 0.36), (0.16, 1.0, 0.16), p["yellow"], sides="SNEW")
    t.box((7.5, 3.56, SZ1 + 0.04), (4.2, 0.24, 0.48), p["iron"], sides="SEWUD")
    cv.reveals(t, "south", AZ1, WT, [DOOR], p["jamb"], y_from=FY)
    cv.reveals(t, "north", AZ0, WT, [DOOR], p["jamb"], y_from=FY)
    cv.reveals(t, "south", SZ1, WT, [BAY], p["jamb"], y_from=FY)

    t.inside()
    f = 0.05
    a, b, c, d = -2.05, AX1 - WT, AZ0 + WT, AZ1 - WT
    t.wall("north", d, a, b, f, 8.36, p["hfront"], [DOOR], Y0=FY)
    t.wall("south", c, a, b, f, 8.36, p["hback"], [DOOR], Y0=FY)
    t.face("east", c, d, f, 8.36, a, p["hwest"], whole=True)
    t.wall("west", b, c, d, f, 8.36, p["heast"], [INNER], Y0=FY)
    t.flat_up(a, b, c, d, f, p["terrazzo"], whole=True)
    t.flat_up(a, b, c, d, 8.36, p["ceil"], down=True, whole=True)
    cv.reveals(t, "west", b, WT, [INNER], p["jamb"], y_from=f)
    t.flat_up(b, AX1, INNER[0] - 0.7, INNER[0] + 0.7, f, p["shopfloor"], whole=True)
    t.box((-1.35, 0.54, 1.10), (0.86, 1.0, 2.4), p["desk"], sides="SNEW")
    t.box((-1.35, 1.06, 1.10), (0.98, 0.08, 2.52), p["cap"], sides="SNEWU", per={"U": p["desktop"]})
    t.box((1.95, 0.48, -2.5), (0.95, 0.88, 1.85), p["desk"], sides="SNEW")
    t.box((1.95, 1.35, -2.5), (0.84, 0.86, 1.74), p["case"], sides="SNEWU", per={"U": p["jamb"]})
    a, b, c, d = SX0, SX1 - WT, SZ0 + WT, SZ1 - WT
    t.wall("north", d, a, b, f, 5.93, p["sfront"], [BAY], Y0=FY)
    t.face("south", a, b, f, 5.93, c, p["sback"], whole=True)
    t.wall("east", a, c, d, f, 5.93, p["swest"], [INNER], Y0=FY)
    t.face("west", c, d, f, 5.93, b, p["seast"], whole=True)
    t.flat_up(a, b, c, d, f, p["shopfloor"], whole=True)
    t.flat_up(a, b, c, d, 5.92, p["shopceil"], down=True, whole=True)
    t.box((6.2, 0.62, -1.8), (2.4, 1.16, 0.92), p["lathe"], sides="SNEWU", per={"U": p["steel"]})
    t.box((5.35, 1.52, -1.8), (0.72, 0.64, 0.86), p["lathe"], sides="SNEWU", per={"U": p["jamb"]})
    t.box((6.55, 1.29, -1.8), (1.65, 0.18, 0.28), p["steel"], sides="SNEWU")
    t.box((10.95, 0.68, 0.65), (0.76, 1.28, 1.35), p["chest"], sides="SNEWU")
    t.box((10.95, 0.88, -2.4), (0.96, 0.09, 3.6), p["iron"], sides="SNWUD", per={"U": p["bench"]})
    for z in (-3.95, -2.4, -0.85):
        t.box((10.95, 0.45, z), (0.82, 0.82, 0.10), p["iron"], sides="SNW")
    t.box((7.5, 3.30, SZ1 - 0.35), (3.8, 0.34, 0.36), p["steel"], sides="SNEWD")


ot.build(__file__, "oxgate_tech_college", {"": {"seed": 1962}}, paint, model,
         "The 1962 Technical College hall, painted: buff brick and blue glass behind stone fins, the concrete canopy, the "
         "yard with its sign, bench and bike rack; the commons and the trades shop walked in.")
