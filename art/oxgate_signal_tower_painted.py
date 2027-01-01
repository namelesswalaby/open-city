"""The painted signal tower: today's `oxgate_signal_tower` (brick relay room, ochre cab over it, open steel stair, hipped
slate roof, a two-arm semaphore mast) drawn the painted way.

One signalman works it and it shows: a coffee tin of ends on the step by the east door, a mug and a folded paper on the
desk, new clapboards let in under the west windows, coal dust drifted round the foot, rust run down from the catwalk.
The lower sashes are slid open, as today's are, so the levers show from the tracks. Same doorways, stair, floors and
solid shape as today's. The junction boards and the track diagram stay blank.

Run with:  python3 art/build.py oxgate_signal_tower_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from kit_motor_court_painted import wall
from oc_painter import SOOT, STAIN, Sheet, Skin, mix, ramp

X0, X1, Z0, Z1 = -2.40, 3.20, -2.10, 2.50
CX, CZ = 0.40, 0.20
WT, UT = 0.34, 0.24
FY, F2, EAVE = 0.04, 3.54, 6.75
UX0, UX1, UZ0, UZ1 = X0 - 0.06, X1 + 0.06, Z0 - 0.06, Z1 + 0.06
SILL, OPEN, HEAD = 4.55, 5.74, 6.32                              # the upper windows: open sashes below, glass above
BRICK, OCHRE, GREEN, STEEL, CONC, LIME = "#874033", "#c9a462", "#234031", "#31363d", "#9a9790", "#c6c0b3"
BAYS = {"south": (-1.96, 2.76, 4), "west": (-1.66, 2.06, 3), "east": (-1.66, 2.06, 3)}


def sash(r, u, y, w, h, lit=False):
    """A ground-floor window in the brick: stone over and under, green frames."""
    r.fill(LIME, r.box(u - w / 2 - 0.14, y + h / 2, u + w / 2 + 0.14, y + h / 2 + 0.19))
    r.fill(LIME, r.box(u - w / 2 - 0.10, y - h / 2 - 0.12, u + w / 2 + 0.10, y - h / 2))
    r.shade(r.box(u - w / 2 - 0.1, y - h / 2 - 0.3, u + w / 2 + 0.1, y - h / 2 - 0.12), SOOT, 0.45)
    r.fill(GREEN, r.box(u - w / 2, y - h / 2, u + w / 2, y + h / 2))
    for i in (-1, 1):
        for j in (-1, 1):
            a, b = u + (i - 1) * w / 4 + 0.05, y + (j - 1) * h / 4 + 0.05
            op.pane(r, a, b, a + w / 2 - 0.10, b + h / 2 - 0.10, seed_x=u + i + j, warm=0.5 if lit else 0.0, lights=lit)


def clap(r):
    op.plaster(r, OCHRE)
    r.shade((r.Y / 0.18) % 1 < 0.14, STAIN, 0.4)
    r.shade(ramp(r.noise(0.8, 1.6), 0.6, 0.86), STAIN, 0.25)


def upper(r, way, a0, a1):
    """One cab wall, u = as painted for that face: clapboard, the bay's green frames, the glass above the sashes."""
    clap(r)
    for u in (0.07, r.mw - 0.07):
        r.fill(GREEN, r.box(u - 0.07, 0, u + 0.07, r.mh))
    r.fill(GREEN, r.box(0, 0, r.mw, 0.06))
    b0, b1, n = BAYS.get(way, (-1.96, 1.30, 3))
    u0, u1 = (a1 - b1, a1 - b0) if way in ("north", "east") else (b0 - a0, b1 - a0)
    r.fill(GREEN, r.box(u0 - 0.09, SILL - F2 - 0.10, u1 + 0.09, HEAD - F2 + 0.09))
    step = (u1 - u0) / n
    for i in range(n):
        a, b = u0 + i * step + 0.05, u0 + (i + 1) * step - 0.05
        op.pane(r, a, OPEN - F2 + 0.04, b, HEAD - F2 - 0.04, seed_x=a, warm=0.6, lights=True)
        if way != "north":                                                   # cut out up close; all the far copy has
            op.pane(r, a, SILL - F2 + 0.02, b, OPEN - F2 - 0.04, seed_x=a + 7, lights=False)
        if way == "north":
            op.pane(r, a, SILL - F2 + 0.02, b, OPEN - F2 - 0.04, seed_x=a + 3, warm=0.6)


def paint(st, png):
    s = Sheet(512, 1024, ss=3, seed=st["seed"])
    p = {}
    h = F2 - FY

    def brickwall(name, w):
        r = p[name] = s.place(int(w * 40), 138, w, h, name=name)
        op.brick(r, BRICK, course=0.17, length=0.45)
        r.fill(CONC, r.box(0, 0, w, 0.40))
        r.fill(LIME, r.box(0, 0.40, w, 0.50))
        return r

    def foot(r):
        r.shade((1 - ramp(r.Y, 0.1, 1.2)) * r.noise(0.5, 0.4), SOOT, 0.65)
        r.shade(ramp(r.noise(0.4, 3.0), 0.66, 0.9) * ramp(r.Y, 1.6, 3.4), SOOT, 0.3)

    r = brickwall("s", 5.6)
    sash(r, -0.85 - X0, 1.85 - FY, 1.2, 1.4, lit=True)
    sash(r, 1.65 - X0, 1.85 - FY, 1.2, 1.4)
    foot(r)
    r = brickwall("n", 5.6)
    sash(r, X1 + 0.85, 2.0 - FY, 1.1, 1.1)
    foot(r)
    r = brickwall("w", 4.6)
    sash(r, 0.2 - Z0, 1.85 - FY, 1.2, 1.4)
    foot(r)
    r = brickwall("e", 4.6)                                                    # u = Z1 - z
    r.fill(LIME, r.box(Z1 - 1.26, 2.24 - FY, Z1 + 0.16, 2.43 - FY))
    r.fill(GREEN, r.box(Z1 - 1.18, 0, Z1 + 0.08, 2.24 - FY))
    r.fill("#3a2c20", r.box(Z1 - 1.1, 0, Z1, 2.20 - FY))                       # behind the doorway; all the far copy has
    r.fill("#8a8f92", r.box(0.45, 0, 0.75, 0.34))                              # the tin of ends
    r.fill("#a5512f", r.box(0.45, 0.10, 0.75, 0.22))
    for i in range(9):
        r.fill("#f3ead6", r.box(0.8 + i * 0.07, 0.01 * (i % 3), 0.84 + i * 0.07, 0.04 + 0.01 * (i % 3)))
    foot(r)

    for way, a0, a1 in (("south", UX0, UX1), ("north", UX0, UX1), ("west", UZ0, UZ1), ("east", UZ0, UZ1)):
        r = p["u" + way] = s.place(int((a1 - a0) * 40), 128, a1 - a0, EAVE - F2, name="cab " + way)
        upper(r, way, a0, a1)
        if way == "west":
            r.fill("#e3c98f", r.box(1.4, 0.34, 2.9, 0.88) * ((r.Y / 0.18) % 1 > 0.14))        # new boards
        if way == "north":
            a, b = X1 + 0.06 - 2.90, X1 + 0.06 - 1.85
            r.fill(GREEN, r.box(a - 0.09, 0, b + 0.09, 2.27))
            r.fill("#3a2c20", r.box(a, 0, b, 5.72 - F2))
            op.pane(r, a + 0.06, 5.84 - F2, b - 0.06, 6.28 - F2, lights=False)
        r.shade(ramp(r.noise(0.12, 1.5), 0.62, 0.9) * (r.Y < SILL - F2), "#8a4a24", 0.35)     # rust off the catwalk

    r = p["in"] = s.place(208, 128, 5.24, EAVE - F2, name="cab indoors")
    r.fill("#e3dccb")
    r.mottle(0.9, 0.9, 0.07)
    r.fill("#8d6844", r.box(0, 0, 5.24, 0.9))
    r.shade((r.X / 0.22) % 1 < 0.1, STAIN, 0.3)
    r.fill(GREEN, r.box(0, SILL - F2 - 0.08, 5.24, SILL - F2))
    r = p["inbrick"] = s.place(208, 132, 5.24, h, name="relay room walls")
    op.brick(r, "#cfc8b6", course=0.17, length=0.45)
    r.fill("#5f6b66", r.box(0, 0, 5.24, 1.1))
    r.shade((1 - ramp(r.Y, 0, 1.0)) * r.noise(0.4, 0.4), SOOT, 0.4)

    r = p["concrete"] = s.place(96, 96, 4.0, 4.0, name="concrete")
    op.plaster(r, CONC)
    r.shade(ramp(r.noise(0.8, 0.8), 0.55, 0.85), SOOT, 0.3)
    r = p["floor"] = s.place(96, 96, 4.0, 4.0, name="oak floor")
    oh.planks(r, "#8d6844", 0.2, worn=0.8)
    r = p["slate"] = s.place(208, 96, 7.1, 3.4, name="slates")
    op.shingles(r, "#4a515b", row=0.22, tab=0.34)
    r.shade(ramp(r.noise(1.0, 1.0), 0.6, 0.85) * (r.Y < 1.4), "#4f5f38", 0.45)
    r = p["green"] = s.place(96, 16, 7.0, 0.5, name="green timber")
    r.fill(GREEN)
    r.mottle(0.5, 0.1, 0.1)
    r = p["chim"] = s.place(32, 96, 0.72, 2.5, name="chimney")
    op.brick(r, BRICK, course=0.14, length=0.36)
    r.shade(ramp(r.Y, 1.5, 2.5), SOOT, 0.6)
    r = p["board"] = s.place(96, 20, 2.52, 0.48, name="blank board")
    r.fill(GREEN)
    r.fill("#efeae0", r.box(0.06, 0.04, 2.46, 0.44))
    r.shade(ramp(r.noise(0.5, 0.2), 0.62, 0.9), STAIN, 0.25)
    r = p["grate"] = s.place(96, 16, 6.0, 0.45, name="grating")
    r.fill(STEEL)
    r.light((r.X / 0.16) % 1 < 0.45, "#c8d0d8", 0.22)
    r.fill("#7a4526", ramp(r.noise(0.5, 0.2), 0.6, 0.85), 0.4)
    r = p["cabinet"] = s.place(128, 80, 3.48, 2.16, name="relay cabinets")
    r.fill("#465059")
    for i in range(4):
        u = 0.45 + i * 0.90
        r.fill("#2b3238", r.box(u - 0.43, 0.06, u - 0.40, 2.10))
        r.fill("#93a7b0", r.box(u - 0.28, 1.12, u + 0.28, 1.76))
        for k in range(6):
            r.fill(("#c89f3d", "#b5332a", "#ebe9e2")[(i + k) % 3], r.oval(u - 0.18 + (k % 3) * 0.18, 1.3 + (k // 3) * 0.28, 0.05, 0.05))
    r = p["rods"] = s.place(96, 32, 2.3, 0.72, name="rod tray")
    r.fill(CONC)
    for y in (0.15, 0.29, 0.43, 0.57):
        r.fill(STEEL, r.box(0, y - 0.03, 2.3, y + 0.03))
    for x in (0.35, 1.15, 1.95):
        r.fill("#7a4526", r.box(x - 0.05, 0.05, x + 0.05, 0.67))
    r = p["desk"] = s.place(56, 32, 1.35, 0.75, name="desk top")
    r.fill("#61442c")
    r.fill("#e8e2d0", r.box(0.55, 0.12, 1.02, 0.5))                             # the folded paper
    for y in (0.2, 0.27, 0.34, 0.41):
        r.fill("#7c776a", r.box(0.6, y, 0.97, y + 0.02))
    r.fill("#c6c0b3", r.oval(1.18, 0.55, 0.09, 0.09))
    r.fill("#3a2416", r.oval(1.18, 0.55, 0.055, 0.055))
    r.fill("#c89f3d", r.box(0.15, 0.3, 0.42, 0.46))
    r = p["arm"] = s.place(64, 12, 1.55, 0.24, name="signal arm")
    r.fill("#b5332a")
    r.fill("#ebe9e2", r.box(1.02, 0, 1.22, 0.24))
    r.shade(r.noise(0.2, 0.1), SOOT, 0.2)
    r = p["lamp"] = s.place(16, 32, 0.28, 0.56, name="spectacle")
    r.fill(STEEL)
    r.fill("#2eb85c", r.oval(0.14, 0.40, 0.08, 0.08))
    r.fill("#d9362b", r.oval(0.14, 0.14, 0.08, 0.08))
    p.update(oh.swatches(s, dict(steel=STEEL, lime=LIME, mast="#b8bcc0", brass="#c89f3d", red="#b5332a", blue="#2b5d8c",
                                 yellow="#d4a62a", light="#f8e8b0", oak="#61442c", bed="#6c737a")))
    r = p["leaf"] = s.place(28, 64, 0.96, 2.16, name="green door")
    r.fill(GREEN)
    op.pane(r, 0.17, 1.05, 0.79, 1.83, lights=False)
    r.raised(0.14, 0.14, 0.82, 0.85, 0.07, sunk=True)
    s.save(png)
    return s, p


def flat(k, pts, uv):
    """A thin thing seen from both sides. pts: bottom left, bottom right, top right, top left."""
    n = len(k.quads)
    k.quad(pts, uv)
    k.quad([pts[1], pts[0], pts[3], pts[2]], uv)
    k.thin.update((n, n + 1))


def strut(k, a, b, w, axis, uv):
    """A flat bar from a to b, w wide along the axis (0 x, 1 y, 2 z)."""
    def off(q, s):
        return tuple(c + (s * w / 2 if i == axis else 0) for i, c in enumerate(q))
    flat(k, [off(a, -1), off(b, -1), off(b, 1), off(a, 1)], uv)


def model(s, p, st, far, hits):
    k = Skin(s)
    steel, green, lime = p["steel"].uv(), p["green"].uv(), p["lime"].uv()
    conc, slate = p["concrete"].uv(), p["slate"]
    door = [] if far else [(0.55, 1.10, FY, 2.24)]
    # ------------------------------------------------ the brick floor
    wall(k, p["s"], "south", X0, X1, FY, F2, Z1)
    wall(k, p["n"], "north", X0, X1, FY, F2, Z0)
    wall(k, p["w"], "west", Z0, Z1, FY, F2, X0)
    wall(k, p["e"], "east", Z0, Z1, FY, F2, X1, holes=door)
    k.box(X0 - 0.11, X1 + 0.11, 3.37, 3.55, Z0 - 0.11, Z1 + 0.11, green, "SNEW" if far else "SNEWD")
    # ------------------------------------------------ the cab
    for way, a0, a1, at in (("south", UX0, UX1, UZ1), ("north", UX0, UX1, UZ0), ("west", UZ0, UZ1, UX0), ("east", UZ0, UZ1, UX1)):
        holes = []
        if not far and way in BAYS:
            b0, b1, n = BAYS[way]
            holes = [((b0 + b1) / 2, b1 - b0, SILL, OPEN)]
        if not far and way == "north":
            holes = [(2.375, 1.05, F2, 5.72)]
        wall(k, p["u" + way], way, a0, a1, F2, EAVE, at, holes=holes, low=0.86, high=0.96)
    # ------------------------------------------------ the roof and the stove chimney
    w, d = 3.56, 3.06
    low, top = EAVE + 0.07, 9.02
    a, b, c, e = (CX - w, low, CZ + d), (CX + w, low, CZ + d), (CX + w, low, CZ - d), (CX - w, low, CZ - d)
    A, B, C, E = (CX - 0.7, top, CZ + 0.14), (CX + 0.7, top, CZ + 0.14), (CX + 0.7, top, CZ - 0.14), (CX - 0.7, top, CZ - 0.14)
    for q in ([a, b, B, A], [b, c, C, B], [c, e, E, C], [e, a, A, E]):
        k.quad(q, slate.uv())
    k.box(CX - 0.78, CX + 0.78, top, 9.18, CZ - 0.07, CZ + 0.07, steel, "SNEWU")
    k.box(CX - w + 0.06, CX + w - 0.06, EAVE - 0.01, low, CZ - d + 0.06, CZ + d - 0.06, green, "SNEW" if far else "SNEWD")
    k.box(-1.51, -0.79, 7.2, 9.90, -1.31, -0.59, p["chim"].uv(), "SNEWU", uvs={"U": lime})
    arm = p["arm"].uv()
    mx, mz = -4.35, 1.05
    mast = p["mast"].uv()
    for q in ([(-0.14, 1), (0.14, 1)], [(0.14, 1), (0.14, -1)], [(0.14, -1), (-0.14, -1)], [(-0.14, -1), (-0.14, 1)]):
        (xa, za), (xb, zb) = q
        k.quad([(mx + xa, 0.8, mz + za * 0.14), (mx + xb, 0.8, mz + zb * 0.14),
                (mx + xb * 0.54, 11.15, mz + zb * 0.075), (mx + xa * 0.54, 11.15, mz + za * 0.075)], mast)
    flat(k, [(mx - 0.06 - 1.19, 10.83, mz + 0.22), (mx - 0.06, 9.83, mz + 0.22), (mx - 0.06, 10.07, mz + 0.22), (mx - 0.06 - 1.19, 11.07, mz + 0.22)], arm)
    flat(k, [(mx - 1.53, 8.335, mz + 0.22), (mx - 0.07, 8.335, mz + 0.22), (mx - 0.07, 8.565, mz + 0.22), (mx - 1.53, 8.565, mz + 0.22)], arm)
    k.box(mx - 0.55, mx + 0.55, 0.0, 0.72, mz - 0.55, mz + 0.55, conc, "SNEWU")
    k.box(-4.63, -3.77, 0.0, 1.77, -1.09, -0.41, conc, "SNEWU")
    for x0, x1, z0, z1, y in ((X0 - 0.3, X1 + 0.3, Z0 - 0.3, Z1 + 0.3, 0.045),):
        if far:
            k.up(x0, x1, z0, z1, y, conc)
    board = p["board"].uv()
    k.plate("south", CX - 1.26, CX + 1.26, 3.72, 4.20, UZ1, board, proud=0.08)
    k.plate("west", CZ - 0.96, CZ + 0.96, 3.72, 4.20, UX0, board, proud=0.08)
    if far:                                                                      # the stair as one slope and its landing
        flat(k, [(-2.35, 0.0, -3.41), (1.70, F2 - 0.16, -3.41), (1.70, F2, -3.41), (-2.35, 0.16, -3.41)], steel)
        k.box(1.67, 3.23, 3.42, F2, -3.48, -2.10, steel, "SNEWU")
        strut(k, (3.16, 0.0, -3.42), (3.16, 3.42, -3.42), 0.14, 0, steel)
        oh.bake(k, strength=0.3, inset=1.0)
        return k
    # ------------------------------------------------ outside: lamps, ladder, platform
    for y in (9.95, 8.45):
        k.box(mx - 0.18, mx + 0.18, y - 0.19, y + 0.19, mz + 0.07, mz + 0.25, steel, "SNEWUD")
        k.plate("south", mx + 0.12, mx + 0.40, y - 0.16, y + 0.40, mz + 0.22, p["lamp"].uv())
    k.box(mx - 0.10, mx + 0.10, 11.15, 11.42, mz - 0.10, mz + 0.10, p["brass"].uv(), "SNEWU")
    for x in (mx - 0.18, mx + 0.18):
        strut(k, (x, 0.4, mz - 0.26), (x, 9.45, mz - 0.26), 0.04, 0, steel)
    for i in range(9):
        y = 0.8 + i * 1.0
        strut(k, (mx - 0.18, y, mz - 0.26), (mx + 0.18, y, mz - 0.26), 0.05, 1, steel)
    k.box(mx - 0.49, mx + 0.49, 7.32, 7.38, mz - 0.66, mz + 0.22, p["grate"].uv(), "SNEWUD")
    for x, z in ((-0.47, -0.64), (0.47, -0.64), (-0.47, 0.18), (0.47, 0.18)):
        strut(k, (mx + x, 7.38, mz + z), (mx + x, 8.28, mz + z), 0.05, 0, steel)
    strut(k, (mx - 0.47, 8.26, mz - 0.64), (mx + 0.47, 8.26, mz - 0.64), 0.05, 1, steel)
    for x in (-0.47, 0.47):
        strut(k, (mx + x, 8.26, mz - 0.64), (mx + x, 8.26, mz + 0.18), 0.05, 1, steel)
    for x in (CX - 0.72, CX + 0.72):
        strut(k, (x, 9.18, CZ), (x, 9.52, CZ), 0.07, 0, steel)
        k.box(x - 0.08, x + 0.08, 9.48, 9.64, CZ - 0.08, CZ + 0.08, p["brass"].uv(), "SNEWU")
    k.box(-1.57, -0.73, 9.78, 9.90, -1.37, -0.53, lime, "SNEWD")
    # the eaves' braces
    for x in (-2.20, -0.90, 0.40, 1.70, 3.00):
        for z, way in ((UZ1, 1), (UZ0, -1)):
            strut(k, (x, EAVE - 0.56, z), (x, EAVE, z + way * 0.54), 0.10, 0, green)
    for z in (-1.80, -0.45, 0.85, 2.20):
        for x, way in ((UX0, -1), (UX1, 1)):
            strut(k, (x, EAVE - 0.56, z), (x + way * 0.54, EAVE, z), 0.10, 2, green)
    # catwalk and boards
    grate = p["grate"].uv()
    k.box(CX - 0.2 - 3.09, CX - 0.2 + 3.09, 4.41, 4.47, UZ1 + 0.02, UZ1 + 0.46, grate, "SEWUD")
    k.box(UX0 - 0.46, UX0 - 0.02, 4.41, 4.47, CZ + 0.2 - 2.59, CZ + 0.2 + 2.59, grate, "SNWUD")
    for x in (-2.25, -1.05, 1.85, 2.95):
        strut(k, (x, 4.04, UZ1), (x, 4.42, UZ1 + 0.40), 0.05, 0, steel)
    for z in (-1.85, -0.95, 1.35, 2.25):
        strut(k, (UX0, 4.04, z), (UX0 - 0.40, 4.42, z), 0.05, 2, steel)
    # the rod run
    k.box(-4.50, -2.20, 0.0, 0.22, 2.19, 2.91, conc, "SNWU", uvs={"U": p["rods"].uv()})
    k.plate("south", -4.52, -3.88, 0.24, 1.48, -0.40, p["cabinet"].uv(0, 0.3, 0.9, 1.9))
    # the pads
    for x0, x1, z0, z1 in ((X0 - 0.3, X1 + 0.3, Z0 - 0.3, Z1 + 0.3), (-3.0, 2.8, -3.65, -2.40), (3.50, 4.20, -0.35, 1.45)):
        k.up(x0, x1, z0, z1, 0.045, conc)
    # ------------------------------------------------ the stair and its landing
    n, za, zb = 15, -3.41, -2.29
    dx, dy = 4.05 / n, (F2 - FY) / n
    for i in range(n):
        x, y = -2.35 + i * dx, FY + (i + 0.85) * dy
        k.up(x, x + dx + 0.03, za, zb, y, grate)
    k.quad([(-2.35, FY - 0.02, za), (1.70, F2 - 0.19, za), (1.70, F2 - 0.19, zb), (-2.35, FY - 0.02, zb)], steel)   # underneath
    for z in (za - 0.04, zb + 0.04):
        flat(k, [(-2.35, FY - 0.17, z), (1.70, F2 - 0.17, z), (1.70, F2 + 0.05, z), (-2.35, FY + 0.05, z)], steel)
        for lift in (0.50, 0.96):
            k.rail_bar((-2.35, FY + lift, z), (1.70, F2 + lift, z), (0, 1, 0), 0.05, steel)
        for t in (0.0, 0.5, 1.0):
            x, y = -2.35 + 4.05 * t, FY + (F2 - FY) * t
            k.rail_bar((x, y, z), (x, y + 0.98, z), (1, 0, 0), 0.055, steel)
        k.box(-0.30, -0.18, 0.0, 1.88, z - 0.06, z + 0.06, steel, "SNEW")
    k.box(1.67, 3.23, F2 - 0.12, F2, -3.48, -2.10, grate, "SNEWUD", uvs={"D": steel})
    for x in (1.74, 3.16):
        k.box(x - 0.07, x + 0.07, 0.0, F2 - 0.12, -3.49, -3.35, steel, "SNEW")
    strut(k, (1.74, 0.25, -3.42), (3.16, 3.35, -3.42), 0.09, 0, steel)
    strut(k, (3.16, 0.25, -3.42), (1.74, 3.35, -3.42), 0.09, 0, steel)
    for lift in (0.50, 0.96):
        k.rail_bar((1.70, F2 + lift, -3.45), (3.20, F2 + lift, -3.45), (0, 1, 0), 0.05, steel)
        k.rail_bar((3.20, F2 + lift, -3.45), (3.20, F2 + lift, -2.14), (0, 1, 0), 0.05, steel)
    for x, z in ((1.74, -3.45), (2.45, -3.45), (3.20, -3.45), (3.20, -2.79), (3.20, -2.16)):
        k.rail_bar((x, F2, z), (x, F2 + 1.0, z), (1, 0, 0), 0.06, steel)
    oh.jambs(k, lime, "east", 0.0, 1.10, FY, 2.24, X1, WT, sill=conc)

    # ------------------------------------------------ indoors: the relay room
    k.start_inside()
    a0, a1, b0, b1 = X0 + WT, X1 - WT, Z0 + WT, Z1 - WT
    oh.floor(k, p["concrete"], a0, a1, b0, b1, FY + 0.01, big=6.0)
    oh.floor(k, p["floor"], a0, a1, b0, b1, 3.37, big=6.0, down=True)
    ib = p["inbrick"]
    k.north(a0, a1, FY, 3.37, b1, ib.uv(0, 0, a1 - a0, 3.33))
    k.south(a0, a1, FY, 3.37, b0, ib.uv(0, 0, a1 - a0, 3.33))
    k.east(b0, b1, FY, 3.37, a0, ib.uv(0, 0, b1 - b0, 3.33))
    wall(k, ib, "west", b0, b1, FY, 3.37, a1, holes=[(0.55, 1.10, FY, 2.24)], low=0.9, high=1.0)
    oh.leaf(k, p["leaf"], "x", 1.18, X1 - 1.10, X1 - 0.14, FY + 0.04, 2.20, 0.03, X1 - 1.10)
    cab = p["cabinet"]
    k.box(X0 + 0.40, X0 + 0.96, FY, 2.22, -1.74, 1.74, steel, "SNEU", uvs={"E": cab.uv()})
    bed, oak = p["bed"].uv(), p["oak"].uv()
    k.box(-1.50, 2.30, 2.43, 2.67, 1.14, 1.56, bed, "SNEWUD")
    for i in range(5):
        x = -1.35 + i * 0.87
        strut(k, (x, 2.66, 1.35), (x, 3.37, 1.35), 0.05, 0, steel)
    k.box(-0.40, 2.00, 0.82, 0.90, 1.47, 2.16, oak, "SNEWUD")
    for x in (-0.30, 1.90):
        strut(k, (x, FY, 1.52), (x, 0.82, 1.52), 0.08, 0, steel)
    k.box(1.14, 1.56, 0.90, 1.03, 1.69, 1.95, p["red"].uv(), "SNEWU")
    # ------------------------------------------------ indoors: the cab
    c0, c1, e0, e1 = UX0 + UT, UX1 - UT, UZ0 + UT, UZ1 - UT
    oh.floor(k, p["floor"], X0 + 0.08, X1 - 0.08, Z0 + 0.08, Z1 - 0.08, F2, big=6.0)
    oh.floor(k, p["in"], c0, c1, e0, e1, EAVE - 0.02, big=6.0, down=True)
    inw = p["in"]
    for way, a, b, at, holes in (("north", c0, c1, e1, [(0.40, 4.72, SILL, OPEN)]),
                                 ("south", c0, c1, e0, [(2.375, 1.05, F2, 5.72)]),
                                 ("east", e0, e1, c0, [(0.20, 3.72, SILL, OPEN)]),
                                 ("west", e0, e1, c1, [(0.20, 3.72, SILL, OPEN)])):
        wall(k, inw, way, a, b, F2, EAVE, at, holes=holes, low=0.94, high=1.0)
    # the reveals of the open bays, and the posts between the sashes
    for way, (b0_, b1_, n) in BAYS.items():
        at = {"south": UZ1, "west": UX0, "east": UX1}[way]
        oh.jambs(k, green, way, b0_, b1_, SILL, OPEN, at, UT, sill=green)
        for i in range(1, n):
            m = b0_ + i * (b1_ - b0_) / n
            if way == "south":
                k.box(m - 0.05, m + 0.05, SILL, OPEN, at - UT, at, green, "SNEW")
            else:
                x0_, x1_ = sorted((at, at + (UT if way == "west" else -UT)))
                k.box(x0_, x1_, SILL, OPEN, m - 0.05, m + 0.05, green, "SNEW")
    oh.jambs(k, green, "north", 1.85, 2.90, F2, 5.72, UZ0, UT)
    oh.leaf(k, p["leaf"], "z", UX1 - 0.28, UZ0 + 0.25, UZ0 + 1.19, F2 + 0.02, 5.68, 0.03, UZ0 + 1.19)
    # the lever frame and its board
    k.box(-1.70, 2.40, F2, 4.42, 1.13, 1.57, bed, "SNEWU", uvs={"U": lime})
    roles = ["red", "red", "yellow", "steel", "steel", "blue", "blue", "steel", "steel", "yellow", "red", "red"]
    for i, role in enumerate(roles):
        x = -1.48 + i * 0.33
        z = 1.62 if i in (1, 4, 6, 9, 10) else 1.08
        strut(k, (x, 4.40, 1.35), (x, 5.66, z), 0.06, 0, p[role].uv())
    k.box(-0.80, 1.50, 5.59, 6.31, 1.30, 1.40, steel, "SNEWUD", uvs={"N": board, "S": steel})
    for x in (-0.65, 1.35):
        strut(k, (x, 6.31, 1.35), (x, 6.73, 1.35), 0.05, 0, steel)
    for x in (-0.70, 1.50):
        k.box(x - 0.18, x + 0.18, 6.42, 6.57, 0.07, 0.43, green, "SNEWD", uvs={"D": p["light"].uv()})
    # desk and chair
    k.box(-1.98, -0.63, 4.28, 4.36, -1.33, -0.58, oak, "SNEWUD", uvs={"U": p["desk"].uv()})
    for x in (-1.88, -0.72):
        strut(k, (x, F2, -0.95), (x, 4.28, -0.95), 0.10, 2, oak)
    k.box(-1.52, -1.08, 3.99, 4.05, -0.44, 0.0, oak, "SNEWUD")
    flat(k, [(-1.51, 4.05, -0.02), (-1.09, 4.05, -0.02), (-1.09, 4.52, -0.02), (-1.51, 4.52, -0.02)], oak)
    strut(k, (-1.30, F2, -0.22), (-1.30, 3.99, -0.22), 0.10, 0, steel)
    k.box(-1.74, -1.50, 4.62, 4.80, -1.20, -0.96, p["light"].uv(), "SNEWU")

    def inside(q):
        if X0 < q[0] < X1 and Z0 < q[2] < Z1 and 0.0 < q[1] < EAVE:
            return 0.92
        return None
    oh.bake(k, strength=0.4, inset=0.8, inside=inside)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "oxgate_signal_tower", {"": dict(seed=1904)}, paint, model, "The painted signal tower.")
