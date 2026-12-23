"""The painted road hotel: today's `kit_road_hotel` (60.0 x 14.0 m, three storeys, sheltered entrance, hipped roof to
12.6 m, crest to 12.92 m) drawn the painted way. Same lobby, same doors, same solid.

Upstairs is let by the night and some of it by the month: lamps, a half-drawn blind, a towel over a sill, one pane of
card. A car once found the east wing, and the brick that went back is not the brick that came out. The night porter
smokes by the back door (the pail and the ends say so). The two sign bands stay blank.

Run with:  python3 art/build.py kit_road_hotel_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from kit_motor_court_painted import slope, wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix, ramp

W, E, N, S, EZ, T = -30.0, 30.0, -7.0, 7.0, 4.40, 0.32
F1, F2, F3, EAVE, ROOF = 0.08, 3.80, 7.00, 10.20, 12.60
LW, LE = -12.0, 12.0
IN_N, IN_S, CEIL = N + T, EZ - T, F2 - 0.02
G = F2 - F1                                                   # the ground storey

STUCCO, BRICKC, LIME, NAVY, BRONZE = "#e6dfd0", "#8d4d3a", "#d8d0c0", "#253e59", "#3a342e"
ST = dict(trim=LIME, sash="#8a8d88", cloth="#3f5a74")

# rooms upstairs, two storeys to a bay: (hang, on the sill, extra) below and above
BAYS = {
    "a": (("drape", (), ""), ("blind:0.3", ("lamp",), "")),
    "b": (("lace", ("tv",), ""), ("drape", (), "towel")),
    "c": (("blind:0.6", (), ""), ("card", (), "")),
    "d": (("sheet:stripes", ("plant",), "towel"), ("drape", ("lamp",), "")),
}
ROWS = {"south": "abdacbadbcab", "north": "cadbacdbadca"}


def room_window(r, cx, y, spec, name):
    """A guest window with its limestone sill, and the louvre of its heater under it. y: the floor, in the piece."""
    hang, life, extra = spec
    oh.window(r.cut(cx - 1.08, y + 0.58, cx + 1.08, y + 2.40, name), ST, hang, life, lights=2, glow=0.25 if "lamp" in life else 0.0)
    r.fill("#c4c6c2", r.box(cx - 0.43, y + 0.27, cx + 0.43, y + 0.61))
    for i in range(4):
        r.fill("#4a4d50", r.box(cx - 0.37, y + 0.32 + i * 0.065, cx + 0.37, y + 0.35 + i * 0.065))
    r.drip(cx - 0.3, y + 0.27, 0.5, 0.10, RUST, 0.4)
    if extra == "towel":
        r.fill("#e9e4d6", r.box(cx + 0.15, y + 0.30, cx + 0.75, y + 0.88))
        r.fill("#5c7f9a", r.box(cx + 0.15, y + 0.45, cx + 0.75, y + 0.55))


def lime_band(r, y0, y1):
    r.fill(LIME, r.box(0, y0, r.mw, y1))
    r.shade(r.box(0, y0 - 0.12, r.mw, y0), SOOT, 0.5)


def brick(r, foot=True):
    op.brick(r, BRICKC)
    if foot:
        r.shade((1 - ramp(r.Y, 0.0, 0.8)) * (0.4 + 0.6 * r.noise(0.5, 0.3)), SOOT, 0.65)


def wing(r, specs, hit=False):
    brick(r)
    for i, (hang, life) in enumerate(specs):
        cx = 2.25 + i * 4.5
        room_window(r, cx, 0.20, (hang, life, ""), "%s ground window %d" % (r.name, i))
    if hit:                                                   # where the car came in
        m = r.poly([(10.0, 0.0), (13.3, 0.0), (13.0, 0.55), (12.2, 0.75), (11.9, 0.45), (10.4, 0.62)])
        r.fill("#b0684a", m, 0.8)
        r.shade(m * ((r.X / 0.32) % 1 < 0.08), SOOT, 0.4)
        r.shade(m * ((r.Y / 0.1) % 1 < 0.2), SOOT, 0.35)
        r.shade(r.line(10.2, 0.3, 11.2, 0.42, 0.06), NIGHT, 0.5)
    r.fill(LIME, r.box(0, r.mh - 0.14, r.mw, r.mh))


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    for k, (low, high) in BAYS.items():
        r = p[k] = s.place(150, 192, 5.0, EAVE - F2, name="upper rooms " + k)
        op.plaster(r, STUCCO)
        r.shade(ramp(r.Y, r.mh - 0.8, r.mh), SOOT, 0.45)
        r.shade(ramp(r.noise(0.7, 2.0), 0.65, 0.9), STAIN, 0.10)
        lime_band(r, F3 - F2 - 0.12, F3 - F2 + 0.02)
        room_window(r, 2.5, 0.10, low, "window floor two " + k)
        room_window(r, 2.5, F3 - F2 + 0.10, high, "window floor three " + k)
        r.drip(3.55, 0.68, 0.6, 0.12, STAIN, 0.35)

    r = p["wingw"] = s.place(432, 92, 18.0, G, name="west wing")
    wing(r, (("drape", ()), ("blind:0.4", ("lamp",)), ("lace", ("plant",)), ("drape", ())))
    r = p["winge"] = s.place(432, 92, 18.0, G, name="east wing")
    wing(r, (("lace", ("cat",)), ("drape", ()), ("ply", ()), ("blind:0.7", ("tv",))), hit=True)

    # the lobby from the street; x from -12
    r = p["lobby"] = s.place(576, 92, 24.0, G, name="lobby front")
    brick(r)
    for cx, life in ((-7.2, "plant"), (7.2, "lamp")):
        q = r.cut(cx + 12 - 3.15, 0.33, cx + 12 + 3.15, 3.12, "lobby window %d" % round(cx + 12))
        q.fill(BRONZE)
        for i in range(4):
            a = 0.10 + i * 1.53
            op.pane(q, a, 0.12, a + 1.46, 2.68, seed_x=i * 1.7 + cx, warm=0.6)
        oh.life_in(q, 0.2, 0.12, 1.6, 2.6, life)
        oh.life_in(q, 4.7, 0.12, 6.1, 2.6, "lamp" if life == "plant" else "plant")
    r.fill(LIME, r.box(10.66, 0, 13.34, 3.18))
    op.pane(r, 10.9, 2.56, 13.1, 3.05, warm=0.7)
    r.fill(BRONZE, r.box(11.98, 2.52, 12.02, 3.07))
    r.fill("#c29c46", r.box(10.45, 1.25, 10.60, 1.55))                       # the night bell
    r.fill(LIME, r.box(0, r.mh - 0.14, r.mw, r.mh))

    r = p["rear"] = s.place(576, 92, 24.0, G, name="lobby back")          # seen from the north: u = 12 - x
    brick(r)
    q = r.cut(12 - 4.3, 0.73, 12 + 0.3, 2.95, "rear lounge window")
    q.fill(BRONZE)
    for i in range(3):
        op.pane(q, 0.12 + i * 1.47, 0.12, 0.12 + i * 1.47 + 1.42, 2.08, seed_x=i * 2.3, warm=0.35)
    u = 12 - 8.2
    r.fill(LIME, r.box(u - 0.94, 0, u + 0.94, 2.38))
    r.fill("#7f8588", r.box(u - 1.55, 0.0, u - 1.22, 0.62))                  # the porter's pail
    r.fill("#d9d2bc", r.oval(u - 1.385, 0.62, 0.17, 0.05))
    for i in range(14):
        r.fill("#f3ead6", r.box(u - 1.9 + i * 0.085, 0.012 * (i % 3), u - 1.86 + i * 0.085, 0.028 + 0.012 * (i % 3)))
    r.shade(r.oval(u - 1.4, 1.5, 0.5, 1.0, 1.0), SOOT, 0.35)
    r.fill("#e9e6da", r.box(u - 2.55, 0.42, u - 2.0, 0.50))                  # his chair
    r.fill("#e9e6da", r.box(u - 2.55, 0.50, u - 2.42, 0.95))
    for a in (u - 2.52, u - 2.05):
        r.fill("#e9e6da", r.box(a, 0, a + 0.05, 0.42))
    r.fill("#8f938f", r.box(2.0, 0.6, 3.2, 1.9))                             # meters
    for x in (2.15, 2.65):
        r.fill("#dfe6e4", r.oval(x + 0.18, 1.45, 0.17, 0.17))
    r.fill(LIME, r.box(0, r.mh - 0.14, r.mw, r.mh))

    r = p["cheek"] = s.place(64, 92, S - EZ, G, name="loggia side")
    brick(r)
    r.fill(LIME, r.box(0, r.mh - 0.14, r.mw, r.mh))

    for name, patched in (("west", False), ("east", True)):
        r = p[name] = s.place(224, 162, 14.0, EAVE - F1, name=name + " end")
        op.plaster(r, STUCCO)
        r.shade(ramp(r.Y, r.mh - 0.8, r.mh), SOOT, 0.45)
        q = r.box(0, 0, r.mw, G)
        r.fill(BRICKC, q)
        r.shade(q * ((r.Y / 0.3) % 1 < 0.12), SOOT, 0.4)
        r.shade((1 - ramp(r.Y, 0.0, 0.8)) * r.noise(0.5, 0.4), SOOT, 0.65)
        lime_band(r, G - 0.12, G + 0.04)
        lime_band(r, F3 - F1 - 0.12, F3 - F1 + 0.02)
        for i, y in enumerate((F2 - F1 + 0.30, F3 - F1 + 0.30)):           # the stairwell
            oh.window(r.cut(5.77, y + 0.29, 8.23, y + 2.43, "stair window %s %d" % (name, i)), ST, "none", (), lights=2, glow=0.4 if i else 0.0)
        if patched:
            r.fill("#c9bfa9", r.poly([(9.5, 4.4), (12.8, 4.6), (12.6, 6.2), (10.0, 6.0)]), 0.8)
        r.drip(r.mw * 0.18, EAVE - F1 - 0.2, 3.2, 0.35, STAIN, 0.4)
        r.drip(r.mw * 0.78, EAVE - F1 - 0.2, 2.0, 0.25, RUST, 0.35)

    r = p["crown"] = s.place(336, 60, 14.0, 2.5, name="crown")
    op.plaster(r, STUCCO)
    r.shade(ramp(r.Y, r.mh - 0.5, r.mh), SOOT, 0.45)
    lime_band(r, 0.0, 0.18)
    r.raised(1.15, 0.52, 12.85, 1.98, 0.08, sunk=True)
    for x in (0.5, 13.5):
        r.fill("#c29c46", r.oval(x, 1.25, 0.28, 0.28))
        r.fill(NAVY, r.oval(x, 1.25, 0.16, 0.16))
        r.drip(x, 0.95, 0.8, 0.14, RUST, 0.5)

    r = p["roof"] = s.place(320, 150, 12.0, 6.6, name="roof")
    oh.roofing(r, "#42474c", row=0.36, tab=0.55, mend=0, moss=0.2)
    r = p["roofm"] = s.place(320, 150, 12.0, 6.6, name="roof patched")
    oh.roofing(r, "#42474c", row=0.36, tab=0.55, mend=2, moss=0.1)

    r = p["belt"] = s.place(256, 14, 12.0, 0.24, name="belt course")
    r.fill(LIME)
    r.mottle(0.6, 0.2, 0.08)
    r.shade(ramp(r.noise(0.3, 0.1), 0.6, 0.85), STAIN, 0.5)
    r.light(r.box(0, 0.18, 12.0, 0.24), "#ffffff", 0.3)
    r = p["pier"] = s.place(20, 92, 0.68, G, name="entrance pier")
    op.brick(r, BRICKC, length=0.34)
    r.shade((1 - ramp(r.Y, 0.0, 1.2)) * r.noise(0.2, 0.3), SOOT, 0.6)
    r = p["soffit"] = s.place(288, 36, 24.0, 2.6, name="loggia ceiling")
    r.fill("#d9d4c6")
    r.mottle(1.5, 0.8, 0.10)
    r.shade(ramp(r.noise(1.2, 0.8), 0.6, 0.85), STAIN, 0.45)
    r.fill("#fff4d6", r.box(9.0, 1.0, 15.0, 1.6))
    r = p["pave"] = s.place(128, 40, 8.0, 2.6, name="entrance paving")
    r.blocks("#908f89", 0.9, 0.9, 0.02, "#5f5e58", vary=0.04, offset=0.0)
    r.shade(ramp(r.noise(1.0, 0.8), 0.55, 0.8), STAIN, 0.4)

    p.update(oh.swatches(s, dict(lime=LIME, navy=NAVY, sign="#f5f1e6", bronze=BRONZE, brass="#c29c46", wood="#5d3d2b", marble="#e8e4da",
                                 concrete="#908f89", dark="#1c1e20", case="#8c5a34", cloth="#384f63")))

    # ---------------- indoors
    hi = CEIL - F1

    def walls(r):
        oh.papered(r, "#e4dccb", dado="#5d3d2b")

    def lift(r, u):
        r.fill("#c29c46", r.box(u - 0.78, 0, u + 0.78, 2.46))
        r.fill("#8c939a", r.box(u - 0.68, 0, u + 0.68, 2.30))
        r.fill("#4a5056", r.box(u - 0.015, 0, u + 0.015, 2.30))
        r.light(r.line(u - 0.55, 0.2, u - 0.2, 2.1, 0.16, 0.06), "#ffffff", 0.25)
        r.fill("#e8c860", r.oval(u, 2.64, 0.09, 0.09))
    r = p["in_back"] = s.place(448, 80, 24.0, hi, name="lobby back wall indoors")   # u = x + 12
    walls(r)
    for x in (-8.8, -6.6):
        lift(r, x + 12)
    r.fill("#5d3d2b", r.box(9.2, 0, 14.8, 3.1))                              # the wooden wall behind the desk
    for i in range(12):
        r.shade(r.box(9.2 + i * 0.47, 0, 9.23 + i * 0.47, 3.1), NIGHT, 0.6)
    for i in range(10):                                                      # room keys, most of them gone to cards
        for j in range(3):
            x, y = 10.2 + i * 0.36, 1.6 + j * 0.34
            r.fill("#3c2616", r.box(x, y, x + 0.28, y + 0.27))
            if (i * 7 + j * 3) % 5 > 2:
                r.fill("#d9b45c", r.box(x + 0.11, y + 0.06, x + 0.17, y + 0.2))
    oh.put_up(r, "clock", 14.2, 2.6)
    q = r.cut(11.9, 0.73, 16.5, 2.95, "rear window indoors")
    oh.daylight(q, ST, "drape")
    r.fill("#5d3d2b", r.box(9.2, 0, 11.9, 3.1), 0.0)
    r = p["in_front"] = s.place(448, 80, 24.0, hi, name="lobby front wall indoors")  # u = 12 - x
    walls(r)
    for cx in (-7.2, 7.2):
        oh.daylight(r.cut(12 - cx - 3.1, 0.37, 12 - cx + 3.1, 3.07, "lobby window indoors %d" % round(12 - cx)), ST, "drape")
    for name, hang in (("in_west", (("landscape", 3.0, 2.1), ("shelf", 8.0, 1.6))), ("in_east", (("landscape", 3.2, 2.1), ("family", 8.0, 2.0)))):
        r = p[name] = s.place(208, 72, IN_S - IN_N, hi, name="lobby " + name[3:] + " wall")
        oh.papered(r, "#e4dccb", dado="#5d3d2b", hang=hang)
    r = p["in_floor"] = s.place(128, 128, 4.0, 4.0, name="lobby floor")
    r.blocks("#e3ded2", 0.8, 0.8, 0.014, "#8a8272", vary=0.035, offset=0.0)
    r.shade(ramp(r.noise(1.2, 1.2), 0.5, 0.85), STAIN, 0.3)
    r = p["rug"] = s.place(96, 128, 5.4, 7.2, name="lounge carpet")
    r.fill("#384f63")
    for a, b, c in ((0.25, 0.18, "#c29c46"), (0.5, 0.07, "#8d4d3a")):
        m = r.box(a, a, 5.4 - a, 7.2 - a) - r.box(a + b, a + b, 5.4 - a - b, 7.2 - a - b)
        r.fill(c, m)
    r.mottle(0.2, 0.2, 0.08)
    r = p["ceil"] = s.place(96, 96, 6.0, 6.0, name="lobby ceiling")
    op.plaster(r, "#f0ece2")
    r.fill("#c9c3b2", r.box(1.6, 2.5, 4.4, 3.5))
    r.fill("#fff4d6", r.box(1.8, 2.65, 4.2, 3.35))
    r = p["desk"] = s.place(200, 34, 7.6, 1.08, name="reception desk")
    oh.planks(r, "#5d3d2b", 0.36)
    for i in range(5):
        r.raised(0.2 + i * 1.48, 0.16, 1.4 + i * 1.48, 0.88, 0.06, sunk=True)
    r.fill("#c29c46", r.box(0, 0.06, 7.6, 0.12))
    r = p["buffet"] = s.place(120, 30, 4.2, 0.96, name="breakfast sideboard")
    oh.planks(r, "#5d3d2b", 0.3)
    for i in range(4):
        r.raised(0.1 + i * 1.02, 0.1, 1.02 + i * 1.02, 0.8, 0.05, sunk=True)
        r.fill("#c29c46", r.oval(0.93 + i * 1.02, 0.5, 0.05, 0.05))
    r = p["leaf"] = s.place(40, 96, 1.0, 2.44, name="glass door leaf")
    r.fill(BRONZE)
    op.pane(r, 0.10, 0.30, 0.90, 2.32, lights=False)
    r.fill("#c29c46", r.box(0.14, 1.05, 0.86, 1.11))
    r = p["back_leaf"] = s.place(32, 90, 0.78, 2.20, name="back door leaf")
    r.fill(BRONZE)
    r.raised(0.1, 0.2, 0.68, 2.0, 0.04, sunk=True)
    r.fill("#c29c46", r.box(0.55, 1.0, 0.68, 1.08))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def roof_and_crown(k, p, far):
    x0, x1, z, y = 30.28, 24.0, 7.28, EAVE + 0.04
    slope(k, p["roof"], [(-x0, y, z), (x0, y, z), (x1, ROOF, 0.3), (-x1, ROOF, 0.3)], 2 if far else 5)
    slope(k, p["roofm"], [(x0, y, -z), (-x0, y, -z), (-x1, ROOF, -0.3), (x1, ROOF, -0.3)], 2 if far else 5)
    slope(k, p["roofm"], [(x0, y, z), (x0, y, -z), (x1, ROOF, -0.3), (x1, ROOF, 0.3)], 1)
    slope(k, p["roof"], [(-x0, y, -z), (-x0, y, z), (-x1, ROOF, 0.3), (-x1, ROOF, -0.3)], 1)
    if not far:
        k.up(-x1, x1, -0.3, 0.3, ROOF, p["dark"].uv())
    st = p["crown"]
    k.box(-7.0, 7.0, 10.20, 12.70, 6.60, 7.20, p["lime"].uv(), "SNEW", uvs={"S": st.uv(), "N": st.uv()})
    k.box(-7.2, 7.2, 12.68, 12.92, 6.56, 7.28, p["navy"].uv(), "S" if far else "SNEWUD")
    k.box(-5.7, 5.7, 10.875, 12.025, 7.19, 7.29, p["sign"].uv(), "S" if far else "SEWUD")          # blank: the name is put on it
    k.box(-4.3, 4.3, 3.91, 4.45, 7.10, 7.18, p["sign"].uv(), "S" if far else "SEWUD")


def model(s, p, st, far, hits):
    k = Skin(s)
    # ---------------- the upper two storeys
    for way, z in (("south", S), ("north", N)):
        for i, c in enumerate(ROWS[way]):
            a = W + i * 5.0 if way == "south" else E - (i + 1) * 5.0
            getattr(k, way)(a, a + 5.0, F2, EAVE, z, p[c].uv())
    # ---------------- the ends, the wings, the lobby's two walls
    k.west(N, S, F1, EAVE, W, p["west"].uv())
    k.east(N, S, F1, EAVE, E, p["east"].uv())
    for way, z in (("south", S), ("north", N)):
        for x, pic in ((W, "wingw" if way == "south" else "winge"), (LE, "winge" if way == "south" else "wingw")):
            getattr(k, way)(x, x + 18.0, F1, F2, z, p[pic].uv())
    door = () if far else [(0.0, 2.40, F1, F1 + 2.50)]
    wall(k, p["lobby"], "south", LW, LE, F1, F2, EZ, holes=door, low=0.66, high=0.80)
    wall(k, p["rear"], "north", LW, LE, F1, F2, N, holes=() if far else [(8.2, 1.60, F1, F1 + 2.25)])
    oh.even(k, 0.66, 0.80, F1, F2)                                           # the loggia's sides
    k.east(EZ, S, F1, F2, LW, p["cheek"].uv())
    k.west(EZ, S, F1, F2, LE, p["cheek"].uv())
    k.even[-1][0].append(len(k.quads))
    for x in (-11.60, -3.40, 3.40, 11.60):
        k.box(x - 0.34, x + 0.34, F1, F2, S - 0.68, S, p["pier"].uv(), "S" if far else "SNEW")
        if not far:
            k.box(x - 0.39, x + 0.39, F1, F1 + 0.60, S - 0.73, S + 0.05, p["lime"].uv(), "SNEWU")
    roof_and_crown(k, p, far)
    # the belts
    bl = p["belt"]
    for y0 in (F2 - 0.12, EAVE - 0.22):
        n = 1 if far else 5
        for i in range(n):
            a, b = W - 0.12 + i * 60.24 / n, W - 0.12 + (i + 1) * 60.24 / n
            k.south(a, b, y0, y0 + 0.24, S + 0.12, bl.uv())
            k.north(a, b, y0, y0 + 0.24, N - 0.12, bl.uv())
            if not far:
                k.up(a, b, S, S + 0.12, y0 + 0.24, p["lime"].uv())
                k.up(a, b, N - 0.12, N, y0 + 0.24, p["lime"].uv())
        k.east(N - 0.12, S + 0.12, y0, y0 + 0.24, E + 0.12, bl.uv())
        k.west(N - 0.12, S + 0.12, y0, y0 + 0.24, W - 0.12, bl.uv())
    if far:
        oh.bake(k, strength=0.3, inset=1.5)
        return k
    # ---------------- the loggia and the slab's edge
    oh.even(k, 0.70, 0.70, F2 - 1, F2)
    k.down(LW, LE, EZ, S, F2 - 0.001, p["soffit"].uv())
    k.even[-1][0].append(len(k.quads))
    for i in range(3):
        k.up(LW + i * 8, LW + (i + 1) * 8, EZ, S, F1, p["pave"].uv())
    con = p["concrete"].uv()
    for x0, x1 in ((W, LW), (LW, LE), (LE, E)):
        k.south(x0, x1, -0.45, F1, S, con)
        k.north(x0, x1, -0.45, F1, N, con)
    k.east(N, S, -0.45, F1, E, con)
    k.west(N, S, -0.45, F1, W, con)

    # ---------------- the lobby
    k.start_inside()
    y = F1 + 0.028
    lime, wood, brass = p["lime"].uv(), p["wood"].uv(), p["brass"].uv()
    for a, b in ((LW, 5.7), (11.1, LE)):
        oh.floor(k, p["in_floor"], a, b, IN_N, IN_S, y, big=8.0)
    for a, b in ((IN_N, -4.2), (3.0, IN_S)):
        oh.floor(k, p["in_floor"], 5.7, 11.1, a, b, y, big=6.0)
    k.up(5.7, 11.1, -4.2, 3.0, y, p["rug"].uv())
    oh.floor(k, p["ceil"], LW, LE, IN_N, IN_S, CEIL, big=6.0, down=True)
    wall(k, p["in_back"], "south", LW, LE, F1, CEIL, IN_N, holes=[(8.2, 1.60, F1, F1 + 2.25)])
    wall(k, p["in_front"], "north", LW, LE, F1, CEIL, IN_S, holes=[(0.0, 2.40, F1, F1 + 2.50)])
    wall(k, p["in_west"], "east", IN_N, IN_S, F1, CEIL, LW)
    wall(k, p["in_east"], "west", IN_N, IN_S, F1, CEIL, LE)
    oh.jambs(k, lime, "south", -1.2, 1.2, F1, F1 + 2.50, EZ, T)
    oh.jambs(k, lime, "north", 7.4, 9.0, F1, F1 + 2.25, N, T)
    k.up(-1.2, 1.2, IN_S, EZ, F1, con)
    k.up(7.4, 9.0, N, IN_N, F1, con)
    for side in (-1, 1):
        x = side * 1.15
        oh.leaf(k, p["leaf"], "z", x, IN_S - 1.04, IN_S - 0.04, F1 + 0.01, F1 + 2.45, 0.03, IN_S - 1.04)
        x = 8.2 + side * 0.76
        oh.leaf(k, p["back_leaf"], "z", x, IN_N + 0.03, IN_N + 0.81, F1 + 0.01, F1 + 2.19, 0.03, IN_N + 0.81)
    k.box(-3.8, 3.8, F1, F1 + 1.08, -2.86, -1.94, p["desk"].uv(), "SNEW", uvs={"E": wood, "W": wood})
    k.box(-3.9, 3.9, F1 + 1.06, F1 + 1.14, -2.94, -1.86, p["marble"].uv(), "SNEWUD")
    k.box(-1.4, -0.7, F1 + 1.14, F1 + 1.55, -2.65, -2.45, p["dark"].uv(), "SNEWU")            # the desk's screen
    k.box(1.3, 1.55, F1 + 1.14, F1 + 1.24, -2.35, -2.10, brass, "SNEWU")                       # and its bell
    # the bellman's cart, with somebody's luggage still on it
    k.box(-8.2, -7.0, F1 + 0.06, F1 + 0.22, 0.04, 0.76, p["cloth"].uv(), "SNEWU")
    for x in (-8.14, -7.06):
        k.box(x - 0.03, x + 0.03, F1 + 0.22, F1 + 1.73, 0.37, 0.43, brass, "SNEW")
    k.box(-8.17, -7.03, F1 + 1.73, F1 + 1.79, 0.37, 0.43, brass, "SNEWUD")
    k.box(-8.0, -7.3, F1 + 0.22, F1 + 0.72, 0.12, 0.62, p["case"].uv(), "SNEWU")
    k.box(-7.8, -7.2, F1 + 0.72, F1 + 1.02, 0.20, 0.58, p["dark"].uv(), "SNEWU")
    k.box(-11.40, -10.20, F1 + 0.34, F1 + 0.50, -0.60, 2.20, wood, "SNEWUD")                   # the luggage bench
    for z in (-0.45, 2.05):
        k.box(-11.35, -10.25, F1, F1 + 0.34, z - 0.06, z + 0.06, p["bronze"].uv(), "SNEW")
    navy = p["cloth"].uv()
    k.box(7.4, 9.8, F1 + 0.26, F1 + 0.58, 1.17, 2.03, navy, "SNEWUD")
    k.box(7.4, 9.8, F1 + 0.43, F1 + 1.01, 1.92, 2.08, navy, "SNEWU")
    for x in (7.45, 9.75):
        k.box(x - 0.05, x + 0.05, F1, F1 + 0.26, 1.30, 1.90, p["dark"].uv(), "SNEW")
    k.box(7.9, 9.3, F1 + 0.13, F1 + 0.55, -0.16, 0.56, wood, "SNEWU")
    k.box(8.3, 8.8, F1 + 0.55, F1 + 0.58, 0.0, 0.35, p["sign"].uv(), "SNEWU")                  # yesterday's paper
    k.box(10.82, 11.68, F1, F1 + 0.96, -4.50, -0.30, wood, "SNWU", uvs={"W": p["buffet"].uv()})
    for z in (-3.6, -2.5):                                                                      # two urns for breakfast
        k.box(11.05, 11.45, F1 + 0.96, F1 + 1.42, z - 0.2, z + 0.2, p["concrete"].uv(), "SNWU")

    def inside(q):
        if LW - 0.01 < q[0] < LE + 0.01 and IN_N - 0.01 < q[2] < IN_S + 0.01 and F1 - 0.01 < q[1] < CEIL + 0.01:
            return 0.94
        return None
    oh.bake(k, strength=0.45, inset=1.0, inside=inside)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_road_hotel", {"": dict(seed=4311)}, paint, model, "The painted road hotel.")
