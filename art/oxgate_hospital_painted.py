"""The painted county hospital: today's `oxgate_hospital` (160.0 x 68.0 m, two-storey podium, five-storey tower to 22.8 m,
penthouse, helipad, porte-cochere, walkable lobby) drawn the painted way, in the brick its wing shares.

The ground storey is now red brick under the pale panels. Wards are lit all night in places, blinds are half down, a
window is full of get-well balloons, one pane is boarded, one run of panels was replaced and does not match. Staff
smoke outside the east door, against orders: the pail, the ends, the yellowed panel. Windows, lift doors and lamps are
paint. Same doorways, floors and solid shape as today's. Sign boards stay blank.

The paints at the top are the hospital wing's too (art/oxgate_hospital_wing_painted.py).

Run with:  python3 art/build.py oxgate_hospital_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from kit_motor_court_painted import wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, ramp

BRICKC, PRECAST, COPING, COBALT, DOORC, WALNUT, CHAIR = "#9a5a44", "#e4e1d8", "#c2beb3", "#234f78", "#3b444d", "#6b492e", "#34546b"
ST = dict(trim="#8d959c", sash="#7b848c", cloth="#8fa9b8")


# ------------------------------------------------------------------ what both buildings are painted with
def cladding(r, brick_to=0.0, joint=3.4, rise=1.2, panel=PRECAST):
    """Pale panels over a brick ground storey."""
    op.stone(r, panel, h=rise, w=joint, vary=0.012, chance=0.2)
    r.shade(ramp(r.noise(1.5, 4.0), 0.65, 0.9), STAIN, 0.12)
    if brick_to:
        m = r.box(0, 0, r.mw, brick_to)[..., None]
        under = r.px.copy()
        op.brick(r, BRICKC, course=0.22, length=0.55)
        r.shade((1 - ramp(r.Y, 0.0, 1.0)) * (0.4 + 0.6 * r.noise(0.7, 0.3)), SOOT, 0.6)
        r.px[:] = under * (1 - m) + r.px * m
        r.fill(COPING, r.box(0, brick_to - 0.16, r.mw, brick_to + 0.08))
        r.shade(r.box(0, brick_to - 0.32, r.mw, brick_to - 0.16), SOOT, 0.5)


def glazing(r, x0, x1, y0, y1, states, step=3.4, frame=COPING, sash=ST["sash"]):
    """A run of ward windows. states: one letter a pane: . dark, l lit all night, b blind half down, c curtain drawn,
    f flowers and a balloon, p boarded."""
    n = max(1, round((x1 - x0) / step))
    w = (x1 - x0) / n
    r.fill(frame, r.box(x0 - 0.15, y0 - 0.22, x1 + 0.15, y1 + 0.15))
    r.shade(r.box(x0 - 0.15, y1 + 0.15, x1 + 0.15, y1 + 0.35), SOOT, 0.35)
    for i in range(n):
        s = states[i % len(states)]
        a, b = x0 + i * w, x0 + (i + 1) * w
        r.fill(sash, r.box(a, y0, b, y1))
        op.pane(r, a + 0.09, y0 + 0.08, b - 0.09, y1 - 0.08, blind=0.55 if s == "b" else 0.0, seed_x=i * 1.9 + y0,
                warm=0.75 if s == "l" else 0.0, lights=s == "l")
        if s == "c":
            oh.cloth(r, a + 0.09, y0 + 0.08, a + w * 0.62, y1 - 0.08, "plain")
        elif s == "f":
            for dx, c in ((0.3, "#d8482f"), (0.5, "#e8c53a"), (0.42, "#4f7fc4")):
                r.fill(c, r.oval(a + w * dx, y0 + 1.2 + dx * 0.6, 0.24, 0.30))
                r.fill("#e9e4d6", r.line(a + w * dx, y0 + 0.9 + dx * 0.6, a + w * 0.4, y0 + 0.4, 0.04))
            r.fill("#7da657", r.oval(a + w * 0.68, y0 + 0.45, 0.35, 0.28))
            r.fill("#a5512f", r.box(a + w * 0.63, y0 + 0.08, a + w * 0.73, y0 + 0.3))
        elif s == "p":
            r.fill("#b08b5a", r.box(a + 0.09, y0 + 0.08, b - 0.09, y1 - 0.08))
            r.shade(r.box(a + 0.09, y0 + 0.08, b - 0.09, y1 - 0.08) * r.noise(0.8, 0.1, 2), STAIN, 0.55)
        r.fill(sash, r.box(a + 0.09, y0 + (y1 - y0) * 0.3, b - 0.09, y0 + (y1 - y0) * 0.3 + 0.08))
    r.light(r.box(x0 - 0.15, y0 - 0.06, x1 + 0.15, y0), "#ffffff", 0.3)


def band(r, y0, y1, colour=COBALT):
    r.fill(colour, r.box(0, y0, r.mw, y1))
    r.light(r.box(0, y1 - 0.06, r.mw, y1), "#ffffff", 0.25)
    r.shade(r.box(0, y0 - 0.14, r.mw, y0), SOOT, 0.45)


def streaks(r, places, a=0.35):
    for x, y, l in places:
        r.drip(x, y, l, 0.22, STAIN, a)


def paints(s, p, roof_dark="#46494d"):
    """Roofs, ground and indoor surfaces, shared."""
    r = p["roof"] = s.place(160, 160, 16.0, 16.0, name="flat roof")
    op.tar(r, 3.2)
    r.shade(1.0, roof_dark, 0.35)
    r = p["paving"] = s.place(128, 64, 12.0, 6.0, name="paving")
    r.blocks("#8e908c", 1.5, 1.5, 0.03, "#5f605c", vary=0.04, offset=0.0)
    r.shade(ramp(r.noise(2.0, 1.5), 0.55, 0.8), STAIN, 0.4)
    r = p["floor"] = s.place(128, 128, 8.0, 8.0, name="terrazzo floor")
    r.blocks("#e3e0d8", 2.0, 2.0, 0.03, "#8a8578", vary=0.02, offset=0.0)
    r.mottle(0.12, 0.12, 0.05)
    r.shade(ramp(r.noise(2.5, 2.5), 0.55, 0.85), STAIN, 0.25)
    r = p["ceil"] = s.place(96, 96, 10.0, 10.0, name="ceiling")
    op.plaster(r, "#f2efe8")
    r.fill("#c9c5ba", r.box(3.3, 3.6, 6.7, 6.4))
    r.fill("#fff3d6", r.box(3.6, 3.9, 6.4, 6.1))
    for x in (0, 9.95):
        r.shade(r.box(x, 0, x + 0.05, 10), SOOT, 0.3)


def plain_wall(s, p, key, name, px, mw, mh, dado=COBALT):
    r = p[key] = s.place(*px, mw, mh, name=name)
    r.fill("#efece3")
    r.mottle(1.5, 1.0, 0.05)
    r.fill(dado, r.box(0, 1.05, mw, 1.30))
    r.fill("#b9b5aa", r.box(0, 0, mw, 0.18))
    r.shade((1 - ramp(r.Y, 0.0, 1.0)) * r.noise(0.5, 0.4), STAIN, 0.3)
    return r


def lift(r, x):
    r.fill("#848e98", r.box(x - 1.0, 0, x + 1.0, 2.65))
    r.fill("#aeb6bc", r.box(x - 0.88, 0, x + 0.88, 2.5))
    r.fill("#3a4046", r.box(x - 0.025, 0, x + 0.025, 2.5))
    r.light(r.line(x - 0.7, 0.3, x - 0.25, 2.3, 0.25, 0.1), "#ffffff", 0.3)
    r.fill("#e8c860", r.oval(x, 2.9, 0.12, 0.12))


def doorway(r, x, wide, high, frame=COPING):
    """A portal's casing, and the dark beyond for the far copy."""
    r.fill(frame, r.box(x - wide / 2 - 0.3, 0, x + wide / 2 + 0.3, high + 0.3))
    r.fill("#24303a", r.box(x - wide / 2, 0, x + wide / 2, high))
    r.light(r.box(x - wide / 2, high * 0.55, x + wide / 2, high), "#cfe6e6", 0.12)


def smokers(r, x):
    """Where the staff stand: the pail, the ends, the panel gone yellow."""
    r.fill("#7f8588", r.box(x, 0.0, x + 0.4, 0.75))
    r.fill("#d9d2bc", r.oval(x + 0.2, 0.75, 0.22, 0.07))
    for i in range(16):
        r.fill("#f3ead6", r.box(x - 0.6 + i * 0.11, 0.015 * (i % 3), x - 0.53 + i * 0.11, 0.05 + 0.015 * (i % 3)))
    r.shade(r.oval(x + 0.5, 1.6, 0.8, 1.4, 1.0), "#c9a54a", 0.35)


def bays(k, pics, way, a0, a1, y0, y1, at, n):
    """A long wall as n bays, the pictures taken in turn; way: where it faces."""
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        getattr(k, way)(a, b, y0, y1, at, pics[i % len(pics)].uv())


def flat(k, r, x0, x1, z0, z1, y, big, down=False):
    """A floor or roof in tiles of about `big` metres."""
    oh.floor(k, r, x0, x1, z0, z1, y, big=big, down=down)


def bench(k, p, x, z, w, d, y0, y1, pic):
    k.box(x - w / 2, x + w / 2, y0, y1, z - d / 2, z + d / 2, pic.uv(), "SNEWU")


# ------------------------------------------------------------------ the hospital's own
W, E, N, S, PZ, T = -80.0, 80.0, -34.0, 34.0, 26.5, 0.42
TW, TE, TN, TS = -68.0, 68.0, -18.0, 18.0
Y0, F2, POD, TOW, CLEAR = 0.04, 4.80, 9.40, 22.80, 4.40
CEIL = F2 - 0.17


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    for key, low, high in (("pod", "..b.", "l.c."), ("podb", "b...", "..lb"), ("podc", ".c.l", "bp..")):
        r = p[key] = s.place(218, 150, 13.6, POD - Y0, name="podium bay " + key)
        cladding(r, 4.45)
        glazing(r, 0.45, 13.15, 1.06, 3.56, low)
        glazing(r, 0.45, 13.15, 5.76, 8.06, high)
        band(r, 4.55, 4.90)
        streaks(r, ((3.6, 5.5, 1.2), (10.4, 5.5, 0.9), (7.0, 9.3, 1.0)))
    rows = dict(towa=("l..b.", ".c..l", "b.l.."), towb=(".b.c.", "l.f.b", "..b.l"), towc=("c..l.", ".b...", ".lc.p"))
    for key, floors in rows.items():
        r = p[key] = s.place(238, 188, 17.0, TOW + 0.28 - POD, name="ward bay " + key)
        cladding(r, 0.0)
        for i, states in enumerate(floors):
            y = 1.20 + i * 3.6
            glazing(r, 0.7, 16.3, y, y + 2.1, states, 3.1)
            streaks(r, ((4.0 + i * 3.7, y - 0.2, 1.3),))
        r.fill(COPING, r.box(0, 0, 0.35, r.mh))
        r.shade(r.box(0.35, 0, 0.55, r.mh), SOOT, 0.35)
        band(r, 20.37 - POD, 20.73 - POD)
        r.fill(COPING, r.box(0, r.mh - 0.28, r.mw, r.mh))
        if key == "towc":                                                    # the run that was replaced, and never matched
            r.shade(r.box(3.4, 11.6, 13.6, 13.0), "#c9bfa4", 0.6)

    # the doors in the north and east walls, one piece
    r = p["doorbay"] = s.place(144, 150, 9.0, POD - Y0, name="side entrance")
    cladding(r, 4.45)
    doorway(r, 4.5, 2.8, 2.65)
    glazing(r, 0.6, 8.4, 5.76, 8.06, "..", 3.9)
    band(r, 4.55, 4.90)
    r.fill("#8d9298", r.box(1.0, 3.35, 8.0, 3.75))                           # a canopy and its lamp
    r.fill("#fff3d6", r.box(4.0, 3.20, 5.0, 3.35))
    smokers(r, 6.5)
    r.fill("#c9c3b2", r.box(1.0, 1.3, 2.2, 2.1))                             # a notice, rain-spoiled
    for i in range(4):
        r.shade(r.box(1.15, 1.42 + i * 0.15, 2.05, 1.47 + i * 0.15), NIGHT, 0.5)

    r = p["front"] = s.place(678, 131, 48.4, POD - Y0, name="visitor front")     # from x = -24.2
    cladding(r, 4.45)
    for x, w in ((-16.0, 10.4), (0.0, 5.4), (16.0, 10.4)):
        glazing(r, x + 24.2 - w / 2, x + 24.2 + w / 2, 0.35, 3.80, "llb." if x else "ll", 2.7)
    for x in (-6.0, 6.0):
        doorway(r, x + 24.2, 3.2, 2.75)
        glazing(r, x + 24.2 - 1.6, x + 24.2 + 1.6, 2.90, 3.80, "l", 3.2)
    glazing(r, 2.2, 46.2, 5.76, 8.06, "..b...lc..b.f")

    r = p["canopy"] = s.place(336, 14, 48.0, 1.30, name="canopy edge")
    op.stone(r, PRECAST, h=1.3, w=6.0)
    r.fill(COBALT, r.box(0, 0.07, 48.0, 0.41))
    for x in (7.0, 19.0, 33.0, 44.0):
        r.drip(x, 1.2, 1.0, 0.25, RUST, 0.45)
    r = p["soffit"] = s.place(256, 48, 48.0, 7.5, name="canopy underside")
    r.fill("#d9d5ca")
    r.mottle(3.0, 2.0, 0.08)
    r.shade(ramp(r.noise(3.0, 2.0), 0.6, 0.85), STAIN, 0.4)
    for x in (-14.0, -6.0, 6.0, 14.0):
        r.fill("#fff3d6", r.box(x + 24 - 2.1, 3.4, x + 24 + 2.1, 4.1))

    r = p["vent"] = s.place(192, 24, 36.0, 2.8, name="penthouse")
    op.stone(r, COPING, h=1.4, w=4.0)
    r.fill("#848e98", r.box(5.0, 0.7, 31.0, 2.1))
    for i in range(7):
        r.shade(r.box(5.0, 0.75 + i * 0.2, 31.0, 0.85 + i * 0.2), NIGHT, 0.6)
    r.fill(DOORC, r.box(1.2, 0.0, 2.6, 2.1))
    streaks(r, ((8.0, 0.7, 0.7), (27.0, 0.7, 0.7)), 0.5)
    r = p["pad"] = s.place(144, 144, 18.0, 18.0, name="helipad")
    r.fill("#4a5056")
    r.mottle(2.0, 2.0, 0.12)
    y = "#e8c43a"
    r.fill(y, r.box(0.8, 0.8, 17.2, 17.2) - r.box(1.25, 1.25, 16.75, 16.75))
    for q in ((5.85, 4.8, 6.95, 13.2), (11.05, 4.8, 12.15, 13.2), (6.95, 8.45, 11.05, 9.55)):
        r.fill(y, r.box(*q))
    r.shade(ramp(r.noise(0.8, 0.8), 0.6, 0.85), SOOT, 0.5)
    r.shade(r.oval(9.0, 9.0, 4.0, 4.0, 0.8), NIGHT, 0.25)

    paints(s, p)
    p.update(oh.swatches(s, dict(precast=PRECAST, coping=COPING, cobalt=COBALT, sign="#f7f5ee", steel="#848e98", walnut=WALNUT, chair=CHAIR,
                                 foliage="#3d6b47", carpet="#5c6f78", dark="#1f2428", concrete="#8e908c")))
    r = p["leaf"] = s.place(24, 64, 1.18, 2.66, name="door leaf")
    r.fill(DOORC)
    op.pane(r, 0.15, 0.35, 1.03, 2.45, lights=False)
    r.fill("#c9cccc", r.box(0.2, 1.05, 0.98, 1.13))

    # ---------------- indoors
    h = CEIL - Y0
    r = plain_wall(s, p, "in_front", "lobby front indoors", (512, 56), 52.0, h)          # u = 26 - x
    for x, w in ((-16.0, 10.4), (0.0, 5.4), (16.0, 10.4)):
        u = 26.0 - x
        r.fill(ST["sash"], r.box(u - w / 2 - 0.1, 0.25, u + w / 2 + 0.1, 3.9))
        r.fill("#cfdcd8", r.box(u - w / 2, 0.35, u + w / 2, 3.8))
        r.fill("#93a878", r.box(u - w / 2, 0.35, u + w / 2, 1.3) * (0.7 + 0.3 * r.noise(0.6, 0.4)))
        for i in range(int(w / 2.6) + 1):
            r.fill(ST["sash"], r.box(u - w / 2 + i * 2.6, 0.35, u - w / 2 + i * 2.6 + 0.12, 3.8))
    r = plain_wall(s, p, "in_north", "lobby far wall indoors", (512, 56), 52.0, h)       # u = x + 26
    for x in (8.0, 14.0, 38.0, 44.0):
        r.fill(COBALT, r.box(x, 1.9, x + 3.2, 3.2))
        r.fill("#e9e4d6", r.box(x + 0.3, 2.2, x + 2.9, 2.32))
        r.fill("#e9e4d6", r.box(x + 0.3, 2.7, x + 2.2, 2.82))
    r = plain_wall(s, p, "in_shop", "gift shop wall", (512, 48), 60.0, h, "#8fa9b8")     # facing east, u = 26.08 - z
    a, b = 26.08 - 9.5, 26.08 + 1.5
    r.fill(WALNUT, r.box(a, 0, b, 2.6))
    cols = ("#d8482f", "#e8c53a", "#4f7fc4", "#4f9a56", "#e98fae", "#f3ead6")
    for j in range(3):
        for i in range(36):
            r.fill(cols[(i * 5 + j * 3) % 6], r.oval(a + 0.2 + i * 0.3, 0.75 + j * 0.62, 0.11, 0.17 + 0.06 * ((i + j) % 3)))
        r.shade(r.box(a, 0.52 + j * 0.62, b, 0.58 + j * 0.62), NIGHT, 0.7)
    r = plain_wall(s, p, "in_lifts", "lift wall", (336, 56), 31.0, h)                    # facing west, u = z + 33.58
    for z in (-18.0, -14.0, -10.0):
        lift(r, z + 33.58)
    r = plain_wall(s, p, "in_lifts2", "lift wall south", (256, 56), 23.5, h)             # u = z - 2.6
    for z in (10.0, 14.0, 18.0):
        lift(r, z - 2.6)
    plain_wall(s, p, "in_plain", "plain wall indoors", (192, 56), 16.0, h)
    r = p["desk"] = s.place(160, 20, 11.6, 1.08, name="visitor desk")
    oh.planks(r, WALNUT, 0.36)
    for i in range(6):
        r.raised(0.3 + i * 1.9, 0.18, 1.8 + i * 1.9, 0.86, 0.09, sunk=True)
    s.save(png)
    return s, p


def model(s, p, st, far, hits):
    k = Skin(s)
    pods = [p["pod"], p["podb"], p["podc"]]
    wards = [p["towa"], p["towb"], p["towc"], p["towb"]]
    front, db = p["front"], p["doorbay"]
    doors = [] if far else [(x, 3.2, Y0, Y0 + 2.75) for x in (-6.0, 6.0)]
    # ---------------- the podium
    bays(k, pods, "south", W, -24.0, Y0, POD, S, 2 if far else 4)
    bays(k, pods[::-1], "south", 24.0, E, Y0, POD, S, 2 if far else 4)
    if far:
        k.south(-24.2, 24.2, Y0, POD, PZ, front.uv())
    else:
        wall(k, front, "south", -24.2, 24.2, Y0, POD, PZ, holes=doors, low=0.80, high=0.95)
    k.east(PZ, S, CLEAR, POD, -24.0 + T, p["precast"].uv())                  # the returns over the drive
    k.west(PZ, S, CLEAR, POD, 24.0 - T, p["precast"].uv())
    bays(k, pods, "north", W, -4.5, Y0, POD, N, 2 if far else 6)
    bays(k, pods[1:] + pods[:1], "north", 4.5, E, Y0, POD, N, 2 if far else 6)
    wall(k, db, "north", -4.5, 4.5, Y0, POD, N, holes=() if far else [(0.0, 2.8, Y0, Y0 + 2.65)], low=0.82, high=0.98)
    bays(k, pods, "west", N, S, Y0, POD, W, 2 if far else 5)
    bays(k, pods, "east", N, -4.5, Y0, POD, E, 1 if far else 2)
    bays(k, pods[::-1], "east", 4.5, S, Y0, POD, E, 1 if far else 2)
    wall(k, db, "east", -4.5, 4.5, Y0, POD, E, holes=() if far else [(0.0, 2.6, Y0, Y0 + 2.55)], low=0.82, high=0.98)
    # ---------------- the tower
    bays(k, wards, "south", TW, TE, POD, TOW + 0.28, TS, 4 if far else 8)
    bays(k, wards[1:] + wards[:1], "north", TW, TE, POD, TOW + 0.28, TN, 4 if far else 8)
    bays(k, wards, "west", TN, TS, POD, TOW + 0.28, TW, 1 if far else 2)
    bays(k, wards[2:] + wards[:2], "east", TN, TS, POD, TOW + 0.28, TE, 1 if far else 2)
    cop, sg = p["coping"].uv(), p["sign"].uv()
    k.box(-16.0, 16.0, 20.755, 22.605, TS + 0.06, TS + 0.22, sg, "S" if far else "SEWUD")      # blank: the crown board
    k.box(-9.0, 9.0, 4.755, 5.805, S - 0.01, S + 0.11, sg, "S" if far else "SEWUD")            # blank: the visitor board
    # the drive-under
    k.south(-24.0, 24.0, CLEAR, CLEAR + 1.30, S, p["canopy"].uv())
    k.up(-24.0, 24.0, PZ, S, CLEAR + 1.30, cop)
    for x in (-23.5, -10.5, 10.5, 23.5):
        k.box(x - 0.4, x + 0.4, Y0, CLEAR, S - 0.82, S - 0.02, p["precast"].uv(), "S" if far else "SNEW")
        if not far:
            k.box(x - 0.46, x + 0.46, Y0, 0.94, S - 0.88, S + 0.04, p["cobalt"].uv(), "SNEWU")
    # ---------------- roofs
    deck = TOW - 0.10
    if far:
        k.up(TW, TE, TN, TS, deck, p["roof"].uv())
        for x0, x1, z0, z1 in ((W, TW, N, S), (TE, E, N, S), (TW, TE, N, TN), (TW, TE, TS, PZ)):
            k.up(x0, x1, z0, z1, POD - 0.05, p["roof"].uv())
    else:
        flat(k, p["roof"], TW + 0.44, TE - 0.44, TN + 0.44, TS - 0.44, deck, 34.0)
        for x0, x1, z0, z1 in ((W, TW, N, PZ), (TE, E, N, PZ), (TW, TE, N, TN), (TW, TE, TS, PZ), (W, -24.0, PZ, S), (24.0, E, PZ, S)):
            flat(k, p["roof"], x0, x1, z0, z1, POD - 0.28, 34.0)
        inner = p["precast"].uv()
        # parapets from the roof side, and their tops
        for x0, x1, z0, z1 in ((TW, TE, TS - 0.44, TS), (TW, TE, TN, TN + 0.44), (TW, TW + 0.44, TN + 0.44, TS - 0.44), (TE - 0.44, TE, TN + 0.44, TS - 0.44)):
            k.up(x0, x1, z0, z1, TOW + 0.28, cop)
        k.north(TW + 0.44, TE - 0.44, deck, TOW + 0.28, TS - 0.44, inner)
        k.south(TW + 0.44, TE - 0.44, deck, TOW + 0.28, TN + 0.44, inner)
        k.east(TN + 0.44, TS - 0.44, deck, TOW + 0.28, TW + 0.44, inner)
        k.west(TN + 0.44, TS - 0.44, deck, TOW + 0.28, TE - 0.44, inner)
        # the podium's: a coping all round, open over the drive
        for x0, x1, z0, z1 in ((W, E, N, N + 0.48), (W, -23.9, S - 0.48, S), (23.9, E, S - 0.48, S), (W, W + 0.48, N + 0.48, S - 0.48), (E - 0.48, E, N + 0.48, S - 0.48)):
            k.up(x0, x1, z0, z1, POD + 0.01, cop)
        k.south(W + 0.48, E - 0.48, POD - 0.28, POD + 0.01, N + 0.48, inner)
        k.north(W + 0.48, -23.9, POD - 0.28, POD + 0.01, S - 0.48, inner)
        k.north(23.9, E - 0.48, POD - 0.28, POD + 0.01, S - 0.48, inner)
        k.east(N + 0.48, S - 0.48, POD - 0.28, POD + 0.01, W + 0.48, inner)
        k.west(N + 0.48, S - 0.48, POD - 0.28, POD + 0.01, E - 0.48, inner)
        k.north(-24.0, 24.0, POD - 0.6, POD, PZ - 0.02, inner)
        k.up(-24.2, 24.2, PZ - T, PZ, POD, cop)
    vent = p["vent"].uv()
    k.box(-44.0, -8.0, deck, 25.60, -7.0, 7.0, vent, "SNEWU", uvs={"U": cop})
    steel = p["steel"].uv()
    k.box(31.0, 45.0, deck, 23.99, -7.0, 7.0, steel, "SNEW")
    k.box(29.0, 47.0, 23.99, 24.31, -9.0, 9.0, steel, "SNEWU" if far else "SNEWUD", uvs={"U": p["pad"].uv()})
    if far:
        oh.bake(k, strength=0.3, inset=2.0)
        return k
    # ---------------- outside at the foot
    oh.even(k, 0.62, 0.62, 0, 1)
    k.down(-24.0, 24.0, PZ, S, CLEAR, p["soffit"].uv())
    k.even[-1][0].append(len(k.quads))
    for i in range(4):
        k.up(-24.0 + i * 12, -12.0 + i * 12, PZ, S, Y0, p["paving"].uv())
    con = p["concrete"].uv()
    k.south(W, E, -0.45, Y0, S, con)
    k.north(W, E, -0.45, Y0, N, con)
    k.east(N, S, -0.45, Y0, E, con)
    k.west(N, S, -0.45, Y0, W, con)

    # ---------------- indoors: the lobby, the corridor, and the bare halls either side that the walls leave open
    k.start_inside()
    fl, ce = p["floor"], p["ceil"]
    flat(k, fl, -26.0, 26.0, N + T, PZ - T, Y0 + 0.024, 13.0)
    flat(k, fl, W + T, -26.0, N + T, PZ - T, Y0 + 0.012, 16.0)
    flat(k, fl, 26.0, E - T, N + T, PZ - T, Y0 + 0.012, 16.0)
    for x0, x1 in ((W + T, -24.0), (24.0, E - T)):
        k.up(x0, x1, PZ - T, S - T, Y0 + 0.012, fl.uv())
    flat(k, ce, W + T, E - T, N + T, PZ - T, CEIL, 13.0, down=True)
    flat(k, ce, W + T, -24.0, PZ - T, S - T, CEIL, 13.0, down=True)
    flat(k, ce, 24.0, E - T, PZ - T, S - T, CEIL, 13.0, down=True)
    plain = p["in_plain"]
    wall(k, p["in_front"], "north", -24.2, 24.2, Y0, CEIL, PZ - T, origin=(-26.0, 26.0), holes=doors)
    wall(k, p["in_north"], "south", -26.0, 26.0, Y0, CEIL, N + T, holes=[(0.0, 2.8, Y0, Y0 + 2.65)])
    bays(k, [plain], "south", W + T, -26.0, Y0, CEIL, N + T, 3)
    bays(k, [plain], "south", 26.0, E - T, Y0, CEIL, N + T, 3)
    wall(k, p["in_shop"], "east", N + T, PZ - T, Y0, CEIL, -25.86, origin=(-33.92, 26.08))
    bays(k, [plain], "west", N + T, PZ - T, Y0, CEIL, -26.14, 4)
    wall(k, p["in_lifts"], "west", N + T, -2.6, Y0, CEIL, 25.86)
    wall(k, p["in_lifts2"], "west", 2.6, PZ - T, Y0, CEIL, 26.0 - 0.14)
    for a, b in ((N + T, -2.6), (2.6, PZ - T)):                              # their backs, seen from the east hall
        bays(k, [plain], "east", a, b, Y0, CEIL, 26.14, 2)
    for z, way in ((-2.47, "south"), (2.47, "north"), (-2.73, "north"), (2.73, "south")):
        bays(k, [plain], way, 26.0, E - T, Y0, CEIL, z, 3)
    bays(k, [plain], "east", N + T, S - T, Y0, CEIL, W + T, 4)
    bays(k, [plain], "west", N + T, -2.6, Y0, CEIL, E - T, 2)
    bays(k, [plain], "west", 2.6, S - T, Y0, CEIL, E - T, 2)
    wall(k, plain, "west", -2.6, 2.6, Y0, CEIL, E - T, holes=[(0.0, 2.6, Y0, Y0 + 2.55)])
    bays(k, [plain], "north", W + T, -24.2, Y0, CEIL, S - T, 4)
    bays(k, [plain], "north", 24.2, E - T, Y0, CEIL, S - T, 4)
    k.west(PZ - T, PZ, Y0, CEIL, -24.2, p["precast"].uv())
    k.east(PZ - T, PZ, Y0, CEIL, 24.2, p["precast"].uv())
    for x in (-6.0, 6.0):
        oh.jambs(k, cop, "south", x - 1.6, x + 1.6, Y0, Y0 + 2.75, PZ, T)
        for side in (-1, 1):
            oh.leaf(k, p["leaf"], "z", x + side * 1.52, PZ - T - 1.18, PZ - T, 0.05, 2.69, 0.035, PZ - T - 1.18)
    oh.jambs(k, cop, "north", -1.4, 1.4, Y0, Y0 + 2.65, N, T)
    for x in (-1.32, 1.32):
        oh.leaf(k, p["leaf"], "z", x, N + T + 0.02, N + T + 1.14, 0.05, 2.59, 0.035, N + T + 1.14)
    oh.jambs(k, cop, "east", -1.3, 1.3, Y0, Y0 + 2.55, E, T)
    for z in (-1.22, 1.22):
        oh.leaf(k, p["leaf"], "x", z, E - T - 1.10, E - T - 0.02, 0.05, 2.50, 0.035, E - T - 1.10)

    # the desk, the shop's counter, the lounges and the planters
    wd, dk = p["walnut"], p["dark"]
    k.box(-5.8, 5.8, Y0, Y0 + 1.08, 9.825, 11.175, p["desk"].uv(), "SNEW", uvs={"E": wd.uv(), "W": wd.uv()})
    k.box(-5.9, 5.9, Y0 + 1.08, Y0 + 1.14, 9.75, 11.25, p["precast"].uv(), "SNEWU")
    k.box(-2.3, 2.3, Y0 + 1.20, Y0 + 2.10, 9.71, 9.79, p["cobalt"].uv(), "SNEWU")
    for x in (-3.0, 2.4):
        k.box(x, x + 0.6, Y0 + 1.14, Y0 + 1.55, 10.2, 10.35, dk.uv(), "SNEWU")
    k.box(-23.05, -21.95, Y0, Y0 + 1.0, -2.25, 10.25, wd.uv(), "SNEW")
    k.box(-23.12, -21.88, Y0 + 1.0, Y0 + 1.06, -2.33, 10.33, p["precast"].uv(), "SNEWU")
    k.box(-25.78, -25.02, Y0, Y0 + 2.4, -1.5, 9.5, wd.uv(), "SNEU")
    for cx in (-14.0, 14.0):
        for cz in (14.0, -12.0):
            k.up(cx - 2.9, cx + 2.9, cz - 2.4, cz + 2.4, Y0 + 0.034, p["carpet"].uv())
            for sx in (-1.75, 1.75):
                for sz in (-1.30, 1.30):
                    bench(k, p, cx + sx, cz + sz, 0.82, 0.82, Y0, Y0 + 0.50, p["chair"])
                    a, b = sorted((cx + sx + (0.41 if sx > 0 else -0.41), cx + sx + (0.21 if sx > 0 else -0.21)))
                    k.box(a, b, Y0 + 0.50, Y0 + 0.84, cz + sz - 0.41, cz + sz + 0.41, p["chair"].uv(), "SNEWU")
            bench(k, p, cx, cz, 1.55, 0.96, Y0, Y0 + 0.49, wd)
    for x in (-12.5, 0.0, 12.5):
        bench(k, p, x, 22.0, 0.95, 0.95, Y0, Y0 + 0.72, p["precast"])
        k.box(x - 0.54, x + 0.54, Y0 + 0.68, Y0 + 1.28, 21.46, 22.54, p["foliage"].uv(), "SNEWU")

    def inside(q):
        if W + T - 0.02 < q[0] < E - T + 0.02 and N + T - 0.02 < q[2] < S - T + 0.02 and 0.0 < q[1] < CEIL + 0.01:
            return 0.93
        return None
    oh.bake(k, strength=0.4, inset=1.5, inside=inside)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "oxgate_hospital", {"": dict(seed=4401)}, paint, model, "The painted county hospital.")
