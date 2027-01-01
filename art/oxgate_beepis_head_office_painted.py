"""The painted Beepis head office and free cereal museum: today's `oxgate_beepis_head_office` (41.4 x 34.4 m, a museum
floor under four storeys of offices, 22 m parapet) drawn the painted way.

A firm that still sends people in early: lamps on upstairs, blinds left anyhow, a plant that has outgrown its window, a
run of brick on the alley side repointed the wrong colour. The doorman's pail of ends sits by the front pilaster. In
the museum, the mascot waves from its plinth, the cases hold old cartons, the giant carton can be walked into, and the
long wall tells the story in pictures. Windows and the wall's frames are paint. Same doorways, floor, exhibits and solid
shape as today's. The sign boards stay blank and nothing has words on it.

Run with:  python3 art/build.py oxgate_beepis_head_office_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from kit_motor_court_painted import wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp
from oc_painter_main import ring

W, E, N, S, T = -20.40, 21.00, -17.20, 17.20, 0.44
CX = (W + E) / 2
WX = E - W
FY, FL, GF, CEIL, TOP = 0.08, 0.12, 5.20, 5.14, 20.60
BRICKC, TERRA, SHADE, MARBLE, BRONZE, OAK = "#914e3d", "#e6dcc8", "#cfc2aa", "#dfd9ce", "#5e4a2f", "#6e4d2e"
GOLD, YELLOW, RED, CREAM, DOORC = "#d4a63e", "#e0b531", "#bd352c", "#f2ead8", "#4d3822"
WIN_Y = (7.12, 10.97, 14.82, 18.67)


def terracotta(r, h=0.6, w=1.4):
    op.stone(r, TERRA, h=h, w=w)
    r.shade(ramp(r.noise(1.2, 2.0), 0.6, 0.85), STAIN, 0.2)


def office(r, u, y, n):
    """One bronze-framed window upstairs, its middle at (u, y) on the piece."""
    r.fill(SHADE, r.box(u - 1.48, y - 1.33, u + 1.48, y - 1.15))
    r.fill(SHADE, r.box(u - 1.48, y + 1.15, u + 1.48, y + 1.33))
    r.shade(r.box(u - 1.48, y - 1.52, u + 1.48, y - 1.33), SOOT, 0.45)
    r.fill(BRONZE, r.box(u - 1.35, y - 1.17, u + 1.35, y + 1.17))
    for i, (a, b) in enumerate(((u - 1.27, u - 0.06), (u + 0.06, u + 1.27))):
        lit = n % 3 != 1                                                     # (two in three may light, both halves of a window together)
        op.pane(r, a, y - 1.09, b, y + 1.09, seed_x=u + i * 1.7 + y, warm=0.7 if lit else 0.0,
                blind=(0.0, 0.5, 0.0, 0.3, 0.0, 0.75, 0.0)[(n * 2 + i) % 7], lights=lit)
        r.fill(BRONZE, r.box(a, y - 0.02, b, y + 0.06))
    if n % 9 == 5:                                                           # the plant
        for k in range(14):
            r.fill(("#5d8a45", "#7da657", "#476f3a")[k % 3], r.oval(u - 0.9 + (k % 5) * 0.2, y - 0.9 + (k % 4) * 0.22, 0.17, 0.14))
        r.fill("#a5512f", r.box(u - 0.7, y - 1.09, u - 0.3, y - 0.85))
    r.drip(u - 0.8, y - 1.33, 0.9, 0.18, STAIN, 0.3)


def museum_window(r, u, n):
    """A display window of the ground floor, 4.4 m wide, its sill at 0.85."""
    r.fill(SHADE, r.box(u - 2.35, 0.69 - FY, u + 2.35, 0.87 - FY))
    r.fill(BRONZE, r.box(u - 2.28, 0.85 - FY, u + 2.28, 3.93 - FY))
    op.pane(r, u - 2.2, 0.93 - FY, u + 2.2, 3.85 - FY, seed_x=u * 1.3, warm=0.45)
    for i, c in enumerate((YELLOW, RED, CREAM)):                             # old cartons on stands, behind the glass
        a = u - 1.5 + i * 1.2 + 0.1 * (n % 3)
        r.fill("#33281c", r.box(a - 0.1, 0.93 - FY, a + 0.6, 1.35 - FY))
        r.fill(mix(c, "#000000", 0.2), r.box(a, 1.35 - FY, a + 0.5, 2.15 - FY))
        r.fill(mix("#ffffff", c, 0.3), r.oval(a + 0.25, 1.70 - FY, 0.15, 0.15), 0.8)
    for x in (u - 0.73, u + 0.73):
        r.fill(BRONZE, r.box(x - 0.04, 0.93 - FY, x + 0.04, 3.85 - FY))
    r.fill(BRONZE, r.box(u - 2.2, 3.05 - FY, u + 2.2, 3.12 - FY))


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    h = TOP - GF
    r = p["front"] = s.place(497, 185, WX, h, name="offices on Main")        # u = x - W
    op.brick(r, BRICKC, course=0.22, length=0.55)
    n = 0
    for x in (-14.5, -8.5, -2.5, 2.5, 8.5, 14.5):
        for y in WIN_Y:
            office(r, x - W, y - GF, n)
            n += 1
    r = p["fifth"] = s.place(413, 185, 34.4, h, name="offices on Fifth")     # u = z - N
    op.brick(r, BRICKC, course=0.22, length=0.55)
    for z in (-10.5, -3.5, 3.5, 10.5):
        for y in WIN_Y:
            office(r, z - N, y - GF, n)
            n += 1
    r = p["party"] = s.place(413, 185, 34.4, h, name="blind brick")
    op.brick(r, "#77402f", course=0.22, length=0.55)
    r.fill("#b5907a", r.box(20.0, 4.0, 29.0, 9.5) * ramp(r.noise(1.0, 0.8), 0.4, 0.62), 0.28)
    r.shade(ramp(r.noise(3.0, 5.0), 0.6, 0.85), SOOT, 0.35)
    for x in (4.0, 27.0):
        r.fill("#6c6f72", r.box(x, 0, x + 0.18, h))

    h = GF - FY
    r = p["ground"] = s.place(497, 62, WX, h, name="museum front")           # u = x - W
    terracotta(r)
    for i, x in enumerate((-14.8, -8.2, 8.2, 14.8)):
        museum_window(r, x - W, i)
    r.fill(DOORC, r.box(-1.8 - W, 0, 1.8 - W, 3.2))                          # behind the open doorway; all the far copy has
    r.fill("#7f8588", r.box(-3.5 - W, 0, -3.1 - W, 0.72))                    # the doorman's pail
    for i in range(12):
        r.fill("#f3ead6", r.box(-4.2 - W + i * 0.12, 0.02 * (i % 3), -4.13 - W + i * 0.12, 0.05 + 0.02 * (i % 3)))
    r.shade((1 - ramp(r.Y, 0, 0.8)) * r.noise(0.6, 0.3), SOOT, 0.5)
    r = p["ground_w"] = s.place(413, 62, 34.4, h, name="museum side")        # u = z - N
    terracotta(r)
    for i, z in enumerate((-11.0, -3.7, 3.7, 11.0)):
        museum_window(r, z - N, i + 1)
    r.shade((1 - ramp(r.Y, 0, 0.8)) * r.noise(0.6, 0.3), SOOT, 0.5)

    r = p["terra"] = s.place(64, 64, 4.0, 4.0, name="terracotta")
    terracotta(r, 0.5, 1.0)
    r = p["pilaster"] = s.place(16, 185, 1.10, TOP - GF, name="pilaster")
    r.fill(TERRA)
    for x in (0.25, 0.52, 0.79):
        r.shade(r.box(x, 0.4, x + 0.08, r.mh - 0.5), SOOT, 0.3)
    r.shade(r.noise(0.4, 2.0) ** 2, STAIN, 0.3)
    r = p["cornice"] = s.place(320, 14, 24.0, 0.68, name="cornice")
    r.fill(TERRA)
    r.shade(r.box(0, 0, 24.0, 0.16), SOOT, 0.4)
    for i in range(48):
        r.shade(r.box(i * 0.5, 0.2, i * 0.5 + 0.2, 0.4), SOOT, 0.45)
    r = p["roof"] = s.place(128, 128, 16.0, 16.0, name="flat roof")
    op.tar(r, 3.2)
    r = p["plant"] = s.place(96, 32, 9.5, 3.0, name="lift house")
    op.brick(r, "#6e382b", course=0.22, length=0.55)
    r.fill("#848e98", r.box(1.0, 0.0, 2.4, 2.2))
    r = p["louvre"] = s.place(64, 16, 7.0, 1.2, name="roof screen")
    r.fill(BRONZE)
    r.shade((r.Y / 0.17) % 1 < 0.45, NIGHT, 0.6)
    p.update(oh.swatches(s, dict(shade=SHADE, sign="#f0eadc", bronze=BRONZE, oak=OAK, marble=MARBLE, gold=GOLD,
                                 red="#b52d28", white="#f4f1e8", cream=CREAM, brick="#6e382b", soffit="#c9bfa8")))
    r = p["leaf"] = s.place(20, 64, 1.30, 3.16, name="bronze door")
    r.fill(DOORC)
    op.pane(r, 0.18, 1.1, 1.12, 2.9, lights=False)
    r.raised(0.14, 0.15, 1.16, 0.9, 0.08, sunk=True)

    # ---------------- indoors
    h = CEIL - FY

    def gallery(r):
        r.fill("#ebe5d8")
        r.mottle(1.4, 1.0, 0.05)
        r.fill(OAK, r.box(0, 0, r.mw, 0.95))
        r.light(r.box(0, 0.9, r.mw, 0.95), "#ffffff", 0.3)
        r.fill("#c9a54a", r.box(0, h - 0.55, r.mw, h - 0.45))

    width = WX - 2 * T
    r = p["timeline"] = s.place(480, 60, width, h, name="the long wall")     # u = x - (W + T)
    gallery(r)
    for i in range(7):                                                       # seven pictures, no dates
        u = -13.5 + i * 4.5 - (W + T)
        r.fill(OAK, r.box(u - 1.7, 1.3, u + 1.7, 3.2))
        r.fill(("#d9c79a", "#c9d4c0", "#e0cfb0", "#b9c8d4")[i % 4], r.box(u - 1.55, 1.45, u + 1.55, 3.05))
        r.fill("#8a9a60", r.box(u - 1.55, 1.45, u + 1.55, 1.9))
        if i % 3 == 0:                                                       # a field and a sheaf
            for k in range(7):
                r.fill(GOLD, r.line(u - 0.3 + k * 0.1, 1.8, u - 0.6 + k * 0.2, 2.7, 0.05))
        elif i % 3 == 1:                                                     # a mill with its stack
            r.fill("#a5512f", r.box(u - 0.8, 1.75, u + 0.5, 2.5))
            r.fill("#6e382b", r.box(u + 0.6, 1.75, u + 0.85, 2.9))
        else:                                                                # a bowl
            r.fill(RED, r.poly([(u - 0.7, 2.25), (u + 0.7, 2.25), (u + 0.4, 1.7), (u - 0.4, 1.7)]))
            r.fill(GOLD, r.oval(u, 2.3, 0.62, 0.22))
    r = p["in_front"] = s.place(480, 60, width, h, name="front wall indoors")      # u = E - T - x
    gallery(r)
    for x in (-14.8, -8.2, 8.2, 14.8):
        u = E - T - x
        r.fill(BRONZE, r.box(u - 2.28, 0.85 - FY, u + 2.28, 3.93 - FY))
        r.fill("#cfdcd8", r.box(u - 2.2, 0.93 - FY, u + 2.2, 3.85 - FY))
        r.fill(BRONZE, r.box(u - 0.04, 0.93 - FY, u + 0.04, 3.85 - FY))
    r = p["in_west"] = s.place(400, 60, 33.52, h, name="west wall indoors")        # u = S - T - z
    gallery(r)
    for z in (-11.0, -3.7, 3.7, 11.0):
        u = S - T - z
        r.fill(BRONZE, r.box(u - 2.28, 0.85 - FY, u + 2.28, 3.93 - FY))
        r.fill("#cfdcd8", r.box(u - 2.2, 0.93 - FY, u + 2.2, 3.85 - FY))
        r.fill(BRONZE, r.box(u - 0.04, 0.93 - FY, u + 0.04, 3.85 - FY))
    r = p["in_east"] = s.place(400, 60, 33.52, h, name="east wall indoors")
    gallery(r)
    for i, u in enumerate((3.0, 8.5, 25.0, 30.5)):                           # posters of cartons
        c = (RED, YELLOW, "#4f7fc4", "#4f9a56")[i]
        r.fill(CREAM, r.box(u - 1.0, 1.3, u + 1.0, 3.6))
        r.fill(c, r.box(u - 0.7, 1.6, u + 0.7, 3.3))
        r.fill(CREAM, r.oval(u, 2.45, 0.42, 0.42))
        r.fill(GOLD, r.oval(u, 2.45, 0.26, 0.26))
    r = p["floor"] = s.place(96, 96, 6.0, 6.0, name="terrazzo")
    r.blocks("#cfc9be", 1.5, 1.5, 0.03, "#857f72", vary=0.03, offset=0.0)
    r.mottle(0.12, 0.12, 0.06)
    r = p["ceil"] = s.place(96, 96, 8.0, 8.0, name="ceiling")
    r.fill("#f2efe8")
    r.fill("#c9c5ba", r.box(2.6, 2.6, 5.4, 5.4))
    r.fill("#fff3d6", r.box(2.9, 2.9, 5.1, 5.1))
    # the mascot's coat, one picture round it: straw, a sash, a face to the south
    r = p["sheaf"] = s.place(128, 64, 4.0, 2.2, name="oat sheaf")
    r.fill(GOLD)
    for i in range(44):
        x = i * 0.092
        r.fill(("#b98a28", "#e8c25a", "#a87a20")[i % 3], r.line(x, 0.0, x + 0.08 * ((i % 5) - 2), 2.2, 0.035), 0.8)
    r.fill("#b52d28", r.box(0, 0.70, 4.0, 0.90))
    for dx in (-0.2, 0.2):
        r.fill("#2a1d10", r.oval(3.0 + dx, 1.55, 0.07, 0.09))
        r.fill("#e98f7a", r.oval(3.0 + dx * 1.9, 1.34, 0.09, 0.06), 0.8)
    r.fill("#2a1d10", r.oval(3.0, 1.32, 0.2, 0.12) * (r.Y < 1.32))
    r = p["case"] = s.place(48, 20, 2.46, 0.92, name="display case")
    r.fill("#587b91")
    for i, c in enumerate((YELLOW, RED, "#4f9a56", CREAM)):
        a = 0.2 + i * 0.55
        r.fill(c, r.box(a, 0.08, a + 0.36, 0.56 + 0.06 * (i % 2)))
        r.fill(CREAM if c != CREAM else RED, r.oval(a + 0.18, 0.32, 0.09, 0.09))
    r.light(r.line(0.3, 0.0, 0.8, 0.92, 0.18, 0.08), "#ffffff", 0.3)
    r = p["carton"] = s.place(128, 112, 5.6, 4.4, name="giant carton")
    r.fill(YELLOW)
    r.fill(RED, r.box(0, 3.3, 5.6, 4.4))
    r.fill(CREAM, r.oval(2.8, 3.3, 1.5, 0.6))
    r.fill(CREAM, r.poly([(1.0, 1.7), (4.6, 1.7), (3.8, 0.4), (1.8, 0.4)]))
    r.fill(RED, r.box(1.35, 1.0, 4.25, 1.2))
    for i in range(26):
        r.fill(("#d79a2a", "#b97c1c", "#e8b64a")[i % 3], r.oval(1.3 + (i % 9) * 0.37, 1.75 + 0.17 * (i // 9) + 0.06 * (i % 2), 0.22, 0.13))
    for k in range(9):
        r.fill(GOLD, r.line(4.6, 0.2, 4.2 + k * 0.14, 2.6, 0.05))
    r = p["inbox"] = s.place(64, 48, 5.6, 4.4, name="inside the carton")
    r.fill("#c9a86a")
    r.shade((r.X / 0.35) % 1 < 0.5, STAIN, 0.2)
    for i in range(14):
        r.fill("#d79a2a", r.oval(0.4 + (i % 7) * 0.8, 0.8 + 1.7 * (i // 7) + 0.3 * (i % 2), 0.3, 0.17), 0.8)
    s.save(png)
    return s, p


def model(s, p, st, far, hits):
    k = Skin(s)
    terra, sh, sg, br = p["terra"].uv(), p["shade"].uv(), p["sign"].uv(), p["bronze"].uv()
    door = [] if far else [(0.0, 3.6, FY, FY + 3.20)]
    # ---------------- the museum floor and the offices over it
    wall(k, p["ground"], "south", W, E, FY, GF, S, holes=door, low=0.76, high=0.94)
    k.west(N, S, FY, GF, W, p["ground_w"].uv())
    k.east(N, S, FY, GF, E, p["party"].uv(0, 0, 34.4, GF - FY))
    k.north(W, E, FY, GF, N, p["party"].uv(0, 0, 34.4, GF - FY))
    k.south(W, E, -0.50, FY, S, sh)
    k.north(W, E, -0.50, FY, N, sh)
    k.west(N, S, -0.50, FY, W, sh)
    k.east(N, S, -0.50, FY, E, sh)
    k.south(W, E, GF, TOP, S, p["front"].uv())
    k.west(N, S, GF, TOP, W, p["fifth"].uv())
    k.east(N, S, GF, TOP, E, p["party"].uv())
    k.north(W, E, GF, TOP, N, p["party"].uv())
    co = p["cornice"].uv()
    # the belt over the museum and the great cornice (flush on the party wall)
    k.box(W - 0.45, E, GF - 0.06, GF + 0.38, -17.65, 17.65, co, "SNW" if far else "SNWUD", uvs={"U": sh, "D": p["soffit"].uv()})
    k.box(W - 0.55, E, TOP - 0.09, TOP + 0.59, -17.75, 17.75, co, "SNEW" if far else "SNEWUD", uvs={"U": sh, "D": p["soffit"].uv(), "E": sh})
    # pilasters
    pil = p["pilaster"].uv()
    for x in (-17.5, -11.5, -5.5, 5.5, 11.5, 17.5):
        k.box(x - 0.55, x + 0.55, GF + 0.38, TOP - 0.09, S, S + 0.28, pil, "S" if far else "SEW")
    for z in () if far else (-14.0, -7.0, 0.0, 7.0, 14.0):
        k.box(W - 0.28, W, GF + 0.38, TOP - 0.09, z - 0.55, z + 0.55, pil, "W" if far else "SNW")
    # ---------------- the roof
    deck = TOP + 0.87
    y0, y1 = TOP + 0.50, TOP + 1.80
    k.box(W, E, y0, y1, S - 0.70, S, terra, "SNU" if far else "SNEWU")
    k.box(W, E, y0, y1, N, N + 0.70, p["brick"].uv(), "SNU" if far else "SNEWU")
    k.box(W, W + 0.70, y0, y1, N + 0.70, S - 0.70, terra, "EWU")
    k.box(E - 0.70, E, y0, y1, N + 0.70, S - 0.70, p["brick"].uv(), "EWU")
    if far:
        k.up(W + 0.7, E - 0.7, N + 0.7, S - 0.7, deck, p["roof"].uv())
    else:
        oh.floor(k, p["roof"], W + 0.7, E - 0.7, N + 0.7, S - 0.7, deck, big=18.0)
    k.box(3.25, 12.75, deck, TOP + 3.85, -10.75, -3.25, p["plant"].uv(), "SNEW")
    k.box(3.05, 12.95, TOP + 3.81, TOP + 4.03, -10.95, -3.05, sh, "SNEWU")
    k.box(-11.5, -4.5, deck, TOP + 2.05, -4.5, 0.5, p["louvre"].uv(), "SNEWU")
    k.box(-6.0, 6.0, TOP + 1.25, TOP + 2.65, S - 0.50, S + 0.10, terra, "SNU" if far else "SNEWU")
    k.box(-5.1, 5.1, TOP + 1.49, TOP + 2.41, S + 0.10, S + 0.17, sg, "S" if far else "SEWUD")          # blank: the crown board
    # ---------------- the portal
    k.box(-4.8, 4.8, 3.575, 4.925, S, S + 0.35, terra, "S" if far else "SEWUD")
    k.box(-4.1, 4.1, 3.82, 4.78, S + 0.35, S + 0.39, sg, "S" if far else "SEWUD")                        # blank: the name board
    for sx in (-2.15, 2.15):
        k.box(sx - 0.36, sx + 0.36, FY, 3.575, S, S + 0.34, sh, "S" if far else "SEW")
    if far:
        oh.bake(k, strength=0.3, inset=2.0)
        return k
    for x in (-14.8, -8.2, 8.2, 14.8):
        k.box(x - 2.35, x + 2.35, 0.69, 0.87, S, S + 0.17, sh, "SEWUD")
    oh.jambs(k, sh, "south", -1.8, 1.8, FY, FY + 3.20, S, T, sill=sh)

    # ---------------- the museum
    k.start_inside()
    x0, x1, zn, zs = W + T, E - T - 0.08, N + T + 0.08, S - T
    oh.floor(k, p["floor"], x0, x1, zn, zs, FL, big=12.0)
    oh.floor(k, p["ceil"], x0, x1, zn, zs, CEIL, big=8.0, down=True)
    wall(k, p["in_front"], "north", x0, x1, FY, CEIL, zs, origin=(x0, E - T), holes=door)
    k.south(x0, x1, FY, CEIL, zn, p["timeline"].uv(0, 0, x1 - x0, CEIL - FY))
    k.east(zn, zs, FY, CEIL, x0, p["in_west"].uv())
    k.west(zn, zs, FY, CEIL, x1, p["in_east"].uv())
    for x in (-1.72, 1.72):
        oh.leaf(k, p["leaf"], "z", x, S - T - 1.30, S - T - 0.02, FL, FY + 3.18, 0.05, S - T - 1.30)
    oak, cream = p["oak"].uv(), p["cream"].uv()
    # the plinth under the long wall
    zp = N + T + 0.60
    k.box(-16.0, 16.0, FL, FY + 0.84, zp - 0.35, zp + 0.35, oak, "SEWU")
    # the four columns
    for cx in (-10.0, 10.0):
        for cz in (-9.5, 9.5):
            k.box(cx - 0.375, cx + 0.375, FL, CEIL, cz - 0.375, cz + 0.375, p["marble"].uv(), "SNEW")
    # four cases
    for vx, vz in ((-11.5, 4.5), (-11.5, -3.5), (-5.5, 0.5), (-5.5, -7.5)):
        k.box(vx - 1.30, vx + 1.30, FL, FY + 0.96, vz - 0.65, vz + 0.65, oak, "SNEWU")
        c = p["case"]
        k.box(vx - 1.23, vx + 1.23, FY + 0.96, FY + 1.88, vz - 0.58, vz + 0.58, c.uv(), "SNEWU",
              uvs={"E": c.uv(0, 0, 1.16, 0.92), "W": c.uv(1.16, 0, 2.32, 0.92), "U": c.uv(0, 0.8, 2.46, 0.92)})
    # the mascot on its round plinth
    mz, py = 6.50, FY + 1.15
    around = [45 * i for i in range(9)]
    mb, gold = p["marble"].uv(), p["gold"].uv()
    ring(k, 0.0, mz, [(1.55, FL), (1.48, FY + 0.25), (1.18, FY + 1.05), (1.28, py)], around, mb, turn=True)
    ring(k, 0.0, mz, [(1.28, py), (0.02, py)], around, mb, turn=True)
    for bx in (-0.34, 0.34):
        k.box(bx - 0.17, bx + 0.17, py, py + 0.44, mz - 0.20, mz + 0.36, p["bronze"].uv(), "SNEWU")
    ring(k, 0.0, mz, [(0.72, py + 0.40), (0.44, py + 1.15), (0.66, py + 1.95), (0.54, py + 2.35), (0.38, py + 2.60)], around, p["sheaf"].uv())
    ring(k, 0.0, mz, [(0.48, py + 2.52), (0.62, py + 2.75), (0.50, py + 3.02), (0.02, py + 3.12)], around, p["white"].uv(), turn=True)
    for (ax, ay, az), (bx, by, bz) in (((0.52, 1.85, 0.0), (1.18, 2.55, 0.15)), ((-0.52, 1.85, 0.0), (-0.88, 1.25, 0.10))):
        for dz, way in ((0.11, 1), (-0.11, -1)):                             # an arm: two flat faces and its top
            pts = [(ax, py + ay - 0.11, mz + az + dz), (bx, py + by - 0.11, mz + bz + dz), (bx, py + by + 0.11, mz + bz + dz), (ax, py + ay + 0.11, mz + az + dz)]
            if (bx < ax) == (way > 0):
                pts = [pts[1], pts[0], pts[3], pts[2]]
            k.quad(pts, gold)
        a, b = sorted(((ax, ay, az), (bx, by, bz)))
        k.quad([(a[0], py + a[1] + 0.11, mz + a[2] + 0.11), (b[0], py + b[1] + 0.11, mz + b[2] + 0.11),
                (b[0], py + b[1] + 0.11, mz + b[2] - 0.11), (a[0], py + a[1] + 0.11, mz + a[2] - 0.11)], gold)
    # the giant carton, open on its west side
    bx, bz, bw, bd, bh, bt = 12.20, -1.20, 3.80, 5.60, 4.40, 0.24
    xa, xb, za, zb, top = bx - bw / 2, bx + bw / 2, bz - bd / 2, bz + bd / 2, FY + bh
    carton, inbox = p["carton"], p["inbox"]
    k.south(xa, xb, FL, top, zb, carton.uv(0, 0, bw, bh))
    k.north(xa, xb, FL, top, za, carton.uv(1.8, 0, 5.6, bh))
    k.east(za, zb, FL, top, xb, carton.uv())
    wall(k, carton, "west", za, zb, FL, top, xa, holes=[(bz, 2.20, FL, FY + 2.85)], low=0.9, high=1.0)
    k.up(xa, xb, za, zb, top, p["cream"].uv())
    k.box(xa - 0.07, xa, FY + 3.05, FY + 4.05, bz - 1.9, bz + 1.9, cream, "WUD")
    k.north(xa + bt, xb - bt, FL, top - 0.20, zb - bt, inbox.uv(0, 0, bw, bh))
    k.south(xa + bt, xb - bt, FL, top - 0.20, za + bt, inbox.uv(0, 0, bw, bh))
    k.west(za + bt, zb - bt, FL, top - 0.20, xb - bt, inbox.uv())
    wall(k, inbox, "east", za + bt, zb - bt, FL, top - 0.20, xa + bt, holes=[(bz, 2.20, FL, FY + 2.85)], low=0.8, high=0.9)
    k.down(xa + bt, xb - bt, za + bt, zb - bt, top - 0.20, cream)
    oh.jambs(k, cream, "west", bz - 1.1, bz + 1.1, FL, FY + 2.85, xa, bt)
    k.box(bx + 0.50, bx + 1.30, FL, FY + 0.60, bz - 1.6, bz + 1.6, cream, "SNWU")

    def inside(q):
        if W + T - 0.02 < q[0] < E - T + 0.02 and N + T - 0.02 < q[2] < S - T + 0.02 and 0.0 < q[1] < CEIL + 0.01:
            return 0.92
        return None
    oh.bake(k, strength=0.4, inset=1.5, inside=inside)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "oxgate_beepis_head_office", {"": dict(seed=4405)}, paint, model, "The painted Beepis head office and cereal museum.")
