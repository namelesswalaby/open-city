"""The painted drive-in: today's `kit_drive_in_cafe` (12 x 20 m, low mansard to 4.55 m, drive-through on the west side) drawn
the painted way. Two counters.

    kit_drive_in_cafe_painted      burgers and shakes: tan brick, terracotta mansard, mustard trim
    kit_drive_in_cafe_painted_b    a chicken and biscuit place: painted brick, a teal mansard, red trim

Same doorways, windows, floor, counter, tables, kitchen and solid shape as today's model, which is not changed. The front
door's leaves keep their own surface, `door_leaf`, so a branch can hide them and hang its own (Gully's does). The sign on
the mansard is blank. Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_drive_in_cafe_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from kit_roadside_diner_painted import card, concrete, crates
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix

np = op.np

X, ZN, ZF, TOP, BOT = 6.0, -10.0, 9.0, 3.30, -0.45
IX, IN, IF, FLOOR, CEIL = 5.72, -9.72, 8.72, 0.08, 3.30
DOOR, BACK = (0.0, 1.80, 0.08, 2.38), (4.20, 1.15, 0.08, 2.23)
TABLES = tuple((x, z) for z in (6.80, 4.20, 1.60) for x in (-4.45, 4.45))
ALU, DARK, BRONZE = "#b4bbc0", "#23211f", "#3a352f"

STYLES = {
    "": dict(seed=8301, brick="#b07c55", upper="#ece5d5", roof="#8a4232", accent="#d49a2a", seat="#b04832", counter="#7a4e32", menu="#2c3a34",
             windows=("BURGERS", "SHAKES"), sides=("FRIES 1", "MALTS", "OPEN LATE"), board=(("BURGER 3", "DOUBLE 4"), ("FRIES 1", "SHAKE 2"), ("MALT 2", "COLA 1"))),
    "_b": dict(seed=8317, brick="#d8d0bc", upper="#e9dfc4", roof="#2f6a70", accent="#b23a2c", seat="#2f6a70", counter="#8c3a30", menu="#3a2624",
               windows=("CHICKEN", "BISCUITS"), sides=("GRAVY", "8 PIECE 9", "SWEET TEA"), board=(("2 PIECE 4", "8 PIECE 9"), ("BISCUIT 1", "SLAW 1"), ("GRAVY 1", "TEA 1"))),
}


def brickwork(w, st, a0, a1, y1=TOP):
    r = w.r
    m = w.box(a0, a1, FLOOR, y1)
    f = (r.Y / 0.15) % 1
    u = (r.X / 0.42 + 0.5 * (np.floor(r.Y / 0.15) % 2)) % 1
    r.fill(st["brick"], m)
    r.shade(m * r.noise(0.6, 0.2), "#7a5a48", 0.35)
    r.fill("#cdbfa6", m * np.maximum(f < 0.13, u < 0.045), 0.6)


def skin(w, st, a0, a1):
    r = w.r
    brickwork(w, st, a0, a1)
    w.band(2.96, TOP, st["upper"])
    w.band(2.96, 3.02, st["accent"])
    w.band(FLOOR, 0.45, "#8a7a68")
    concrete(w, a0, a1)
    r.shade(w.box(a0, a1, 3.10, TOP) * oh.ramp(r.Y, 3.10 - BOT, TOP - BOT), SOOT, 0.55)
    r.shade((1 - oh.ramp(r.Y, 0.6, 1.4)) * (0.35 + 0.65 * r.noise(0.45, 0.25)), STAIN, 0.4)


def glazing(w, st, mid, wide, sill, head, name, word="", note="", folk=None):
    """A dining window: booths and lamps beyond, a painted word on the glass, a card taped in a corner."""
    q = w.cut(mid - wide / 2 - 0.08, mid + wide / 2 + 0.08, sill - 0.09, head + 0.07, name)
    x0, y0, x1, y1 = 0.08, 0.09, q.mw - 0.08, q.mh - 0.07
    q.fill(BRONZE)
    q.light(q.box(0, q.mh - 0.03, q.mw, q.mh), "#ffffff", 0.35)
    op.pane(q, x0, y0, x1, y1, seed_x=mid, warm=0.62)
    m = q.box(x0, y0, x1, y1)
    n = max(1, int(wide / 1.2))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        q.fill("#2a2624", q.box(x - 0.008, y1 - 0.30, x + 0.008, y1), 0.8)
        q.fill("#ffd98a", q.oval(x, y1 - 0.36, 0.20, 0.20, 0.9) * m, 0.5)
        q.fill("#e8dfc4", q.oval(x, y1 - 0.33, 0.12, 0.07))
        q.fill(st["seat"], q.box(x - 0.42, y0, x - 0.20, y0 + 0.55) * m)
        q.fill(st["seat"], q.box(x + 0.20, y0, x + 0.42, y0 + 0.55) * m)
        q.fill("#d9d4c2", q.box(x - 0.16, y0 + 0.28, x + 0.16, y0 + 0.33))
    if folk is not None:
        a = x0 + (x1 - x0) * folk
        q.fill("#2c2a2c", q.oval(a, y0 + 0.55, 0.19, 0.28))
        q.fill("#2c2a2c", q.oval(a + 0.04, y0 + 0.90, 0.11, 0.12))
    q.light(m * np.clip(1 - np.abs(q.X - (q.Y - y0) * 0.6 - (x1 - x0) * 0.4) / 0.22, 0, 1), "#dff0f0", 0.25)
    for x in np.linspace(x0, x1, 3 if wide > 2 else 2)[1:-1]:
        q.fill(BRONZE, q.box(x - 0.035, y0, x + 0.035, y1))
    if word:
        size = min(0.36, (x1 - x0) * 0.8 / (len(word) * 0.9))
        q.light(q.oval((x0 + x1) / 2, y1 - 0.55, len(word) * size * 0.5, 0.36, 0.8), "#ffc46a", 0.3)
        q.letters(word, (x0 + x1) / 2, y1 - 0.72, size, "#ffe9b0", thick=0.19, thin=0.13, serif=False, shade="#8c2f1c")
    if note:
        card(q, note, x0 + (x1 - x0) * 0.72, y0 + 0.36, min(x1 - x0 - 0.2, len(note) * 0.13 + 0.2), 0.26)
    q.shade(m * (1 - oh.ramp(y1 - q.Y, 0.0, 0.2)), NIGHT, 0.5)


def service(w, st, mid, wide, text, name):
    """A drive-through window: whoever is on shift, in a paper cap, and the sign over it."""
    q = w.cut(mid - wide / 2 - 0.12, mid + wide / 2 + 0.12, 1.12, 2.70, name)
    x0, y0, x1, y1 = 0.12, 0.06, q.mw - 0.12, 1.20
    q.fill(st["upper"])
    q.fill(ALU, q.box(0.04, 0, q.mw - 0.04, y1 + 0.07))
    op.pane(q, x0, y0, x1, y1, seed_x=mid, warm=0.75)
    c = (x0 + x1) / 2 - 0.2
    q.fill(st["seat"], q.poly([(c - 0.28, y0), (c + 0.28, y0), (c + 0.18, y0 + 0.50), (c - 0.18, y0 + 0.50)]))
    q.fill("#8a5a40", q.oval(c, y0 + 0.66, 0.12, 0.14))
    q.fill("#f3ecd6", q.poly([(c - 0.14, y0 + 0.76), (c + 0.14, y0 + 0.76), (c + 0.10, y0 + 0.88), (c - 0.10, y0 + 0.88)]))
    q.fill(DARK, q.line(c + 0.11, y0 + 0.66, c + 0.04, y0 + 0.55, 0.03))
    q.fill(ALU, q.box((x0 + x1) / 2 - 0.025, y0, (x0 + x1) / 2 + 0.025, y1))
    q.fill(st["accent"], q.box(0.08, y1 + 0.10, q.mw - 0.08, q.mh - 0.02))
    q.letters(text, q.mw / 2, y1 + 0.17, min(0.20, (q.mw - 0.3) / (len(text) * 0.86)), "#fdf4dc", thick=0.22, thin=0.15, serif=False)


def rear(w, st):
    r = w.r
    brickwork(w, st, -X, X)
    w.band(2.96, TOP, st["upper"])
    concrete(w, -X, X)
    w.doorway(*BACK, dict(trim=ALU), "back doorway", hall="#6a5a46")
    x = w.x(-2.20)                                                        # the kitchen vent and its grease
    r.fill("#767e83", r.box(x - 0.65, 1.90 - BOT, x + 0.65, 2.80 - BOT))
    r.raised(x - 0.65, 1.90 - BOT, x + 0.65, 2.80 - BOT, 0.05)
    for i in range(6):
        r.fill(DARK, r.box(x - 0.55, 1.99 + i * 0.125 - BOT, x + 0.55, 2.05 + i * 0.125 - BOT))
    for d in (-0.35, 0.0, 0.3):
        r.drip(x + d, 1.9 - BOT, 1.5, 0.14, "#3a2a14", 0.65)
    x = w.x(0.9)                                                          # the dumpster
    r.shade(r.box(x - 1.1, FLOOR - BOT, x + 1.35, 1.55 - BOT), NIGHT, 0.45)
    r.fill("#3f6a4a", r.box(x - 1.2, 0.22 - BOT, x + 1.2, 1.45 - BOT))
    r.fill("#2a2c2e", r.poly([(x - 1.25, 1.45 - BOT), (x + 1.25, 1.45 - BOT), (x + 1.15, 1.68 - BOT), (x - 1.15, 1.68 - BOT)]))
    for d in (-0.6, 0.0, 0.6):
        r.shade(r.box(x + d - 0.03, 0.3 - BOT, x + d + 0.03, 1.4 - BOT), NIGHT, 0.45)
    r.fill(RUST, r.box(x - 1.2, 0.22 - BOT, x + 1.2, 0.6 - BOT) * oh.ramp(r.noise(0.2, 0.2), 0.55, 0.8), 0.7)
    for d in (-0.9, 0.9):
        r.fill(DARK, r.oval(x + d, 0.17 - BOT, 0.14, 0.14))
    for a in (-4.2, -4.85):                                              # fryer oil drums
        x = w.x(a)
        r.fill("#3a3d40", r.box(x - 0.28, FLOOR - BOT, x + 0.28, 1.0 - BOT))
        for y in (0.35, 0.72):
            r.light(r.box(x - 0.28, y - BOT, x + 0.28, y + 0.04 - BOT), "#ffffff", 0.3)
        r.fill("#6a5220", r.oval(x, FLOOR - BOT, 0.48, 0.08), 0.85)
    crates(w, 2.95, FLOOR, 4, "#c98d35")                                  # bread trays
    crates(w, 3.45, FLOOR, 2, "#a8472f")
    oh.lantern(w, 5.15, 2.45)
    w.pipe(-5.7, 0.2, 3.0, ALU)
    r.shade((1 - oh.ramp(r.Y, 0.55, 1.6)) * (0.3 + 0.7 * r.noise(0.5, 0.3)), STAIN, 0.5)
    w.drips(((-5.0, 2.96, 1.2), (-0.8, 2.96, 0.8), (2.0, 2.96, 1.0), (5.4, 2.96, 1.3)))


def outdoors(s, st, p):
    f = p["front"] = Wall(s, "south", -X, X, BOT, TOP, 520, "front")
    skin(f, st, -X, X)
    for i, x in enumerate((-3.55, 3.55)):
        glazing(f, st, x, 3.80, 0.82, 2.88, "front window %d" % (i + 1), st["windows"][i], "" if i == 0 else st["sides"][2], folk=0.2 if i else None)
    f.doorway(*DOOR, dict(trim=ALU), "front doorway", hall="#8a6a48")
    q = f.cut(-0.96, 0.96, 2.44, 2.92, "transom")
    q.fill(BRONZE)
    op.pane(q, 0.08, 0.06, q.mw - 0.08, q.mh - 0.06, seed_x=3.0, warm=0.6)
    q.letters("OPEN", q.mw / 2, 0.13, 0.22, "#ffb49a", thick=0.2, thin=0.14, serif=False, shade="#7a1e18")

    b = p["back"] = Wall(s, "north", -X, X, BOT, TOP, 480, "back")
    rear(b, st)

    w = p["east"] = Wall(s, "east", ZN, ZF, BOT, TOP, 720, "east side")
    skin(w, st, ZN, ZF)
    for i, z in enumerate((6.80, 3.80, 0.80)):
        glazing(w, st, z, 2.40, 0.82, 2.88, "east window %d" % (i + 1), note=st["sides"][i] if i != 1 else "", folk=0.7 if i == 1 else None)
    w.pipe(-8.8, 0.2, 3.0, ALU)
    oh.meter(w, -7.4, 1.4)
    w.pipe(-2.2, 0.2, 3.0, ALU)
    w.drips(((-4.0, 2.96, 1.3), (-6.0, 2.96, 0.8), (2.3, 2.96, 0.7), (5.3, 2.96, 0.9)))
    w = p["west"] = Wall(s, "west", ZN, ZF, BOT, TOP, 720, "drive through side")
    skin(w, st, ZN, ZF)
    for i, z in enumerate((6.80, 3.80)):
        glazing(w, st, z, 2.40, 0.82, 2.88, "west window %d" % (i + 1), note=st["sides"][1] if i else "")
    service(w, st, -1.80, 1.90, "PICK UP", "pickup window")
    service(w, st, -5.40, 1.40, "PAY HERE", "pay window")
    r = w.r
    x = w.x(0.9)                                                         # the menu by the lane
    r.fill(BRONZE, r.box(x - 0.55, 0.95 - BOT, x + 0.55, 2.45 - BOT))
    r.fill(st["menu"], r.box(x - 0.48, 1.02 - BOT, x + 0.48, 2.38 - BOT))
    r.letters("ORDER", x, 2.10 - BOT, 0.17, st["accent"], thick=0.23, thin=0.16, serif=False)
    for i in range(5):
        r.fill("#f0e6c8", r.box(x - 0.40, 1.15 + i * 0.17 - BOT, x + 0.12, 1.21 + i * 0.17 - BOT), 0.85)
        r.fill("#f0e6c8", r.box(x + 0.24, 1.15 + i * 0.17 - BOT, x + 0.40, 1.21 + i * 0.17 - BOT), 0.85)
    x = w.x(-8.4)
    r.letters("THANK YOU", x, 1.60 - BOT, 0.19, "#fdf4dc", thick=0.22, thin=0.15, serif=False, shade="#5a2a1c")
    for z in (-1.8, -5.4):
        r.shade(r.oval(w.x(z), 0.6 - BOT, 0.8, 0.4, 0.8), STAIN, 0.35)

    # the mansard: standing seams, the stripe along its foot
    r = p["mansard"] = s.place(720, 52, 20.34, 1.43, name="mansard")
    r.fill(st["roof"])
    r.mottle(2.0, 1.0, 0.1)
    f_ = (r.X / 0.45) % 1
    r.light((f_ < 0.10) * np.ones_like(r.Y), "#ffffff", 0.30)
    r.shade(((f_ >= 0.10) & (f_ < 0.22)) * np.ones_like(r.Y), NIGHT, 0.45)
    r.fill(st["accent"], r.box(0, 0.08, r.mw, 0.24))
    r.light(r.box(0, 0.21, r.mw, 0.24), "#ffffff", 0.45)
    r.light(r.box(0, 1.36, r.mw, 1.43), "#ffffff", 0.35)
    r.shade(r.noise(0.5, 1.5) ** 2 * np.ones_like(r.X), SOOT, 0.3)
    r = p["eaves"] = s.place(360, 8, 20.3, 0.16, name="eaves board")
    r.fill(st["upper"])
    r.shade(r.box(0, 0, r.mw, 0.05), SOOT, 0.6)
    r = p["soffit"] = s.place(150, 16, 12.5, 1.15, name="under the eaves")
    r.fill("#d8d0bc")
    r.shade((r.X / 0.4) % 1 < 0.08, SOOT, 0.35)
    r.fill("#fff2c4", r.box(4.4, 0.38, 8.1, 0.76))
    r = p["sign"] = s.place(360, 34, 9.20, 0.85, name="sign band")          # blank: the place's name goes on it
    r.fill(st["accent"])
    r.fill("#f5f1e6", r.box(0.10, 0.09, 9.10, 0.76))
    r.mottle(0.9, 0.4, 0.05)
    for x in (0.8, 4.3, 8.0):
        r.drip(x, 0.76, 0.45, 0.06, STAIN, 0.3)
    r = p["roofdeck"] = s.place(96, 160, 10.9, 18.7, name="roof deck")
    op.tar(r)
    r = p["unit"] = s.place(72, 30, 2.4, 0.72, name="roof unit")
    r.fill("#8e969e")
    for i in range(5):
        r.fill("#353a3e", r.box(0.2, 0.10 + i * 0.11, 1.5, 0.15 + i * 0.11))
    r.fill("#353a3e", r.oval(1.95, 0.36, 0.28, 0.28))
    r.drip(0.9, 0.12, 0.12, 0.2, RUST, 0.7)
    r = p["post"] = s.place(10, 112, 0.22, 3.22, name="porch post")
    r.fill(st["brick"])
    r.shade((r.Y / 0.15) % 1 < 0.13, SOOT, 0.4)
    r.fill("#8a7a68", r.box(0, 0, 0.22, 0.45))
    r = p["hood"] = s.place(120, 8, 6.2, 0.18, name="drive through hood edge")
    r.fill(st["roof"])
    r.fill(st["accent"], r.box(0, 0.04, r.mw, 0.10))
    r = p["step"] = s.place(150, 14, 12.0, 1.0, name="front walk")
    r.fill("#96948c")
    r.mottle(0.6, 0.4, 0.12)
    for x in np.arange(1.5, 12, 1.5):
        r.shade(r.box(x, 0, x + 0.04, 1.0), SOOT, 0.5)
    r.fill("#7a3a30", r.box(5.2, 0.2, 6.8, 0.85))
    r.shade(r.oval(6.0, 0.5, 2.0, 0.7, 0.8), STAIN, 0.4)


def room(w, st, a0, a1):
    r = w.r
    r.fill("#efe4c8")
    r.mottle(1.4, 1.0, 0.06)
    m = w.box(a0, a1, FLOOR, 1.05)
    r.fill(st["brick"], m)
    f = (r.Y / 0.15) % 1
    u = (r.X / 0.42 + 0.5 * (np.floor(r.Y / 0.15) % 2)) % 1
    r.fill("#c4b49a", m * np.maximum(f < 0.13, u < 0.045), 0.6)
    w.band(1.05, 1.13, st["counter"])
    w.band(2.96, 3.06, st["accent"])
    r.shade(w.box(a0, a1, FLOOR, 0.2), NIGHT, 0.5)
    r.shade(oh.ramp(r.Y, r.mh - 0.45, r.mh), STAIN, 0.3)


def dayglass(w, mid, wide, sill, head, name):
    q = w.cut(mid - wide / 2 - 0.07, mid + wide / 2 + 0.07, sill - 0.07, head + 0.07, name)
    x0, y0, x1, y1 = 0.07, 0.07, q.mw - 0.07, q.mh - 0.07
    q.fill(BRONZE)
    m = q.box(x0, y0, x1, y1)
    q.fill("#c4dbe2", m)
    q.light(m * oh.ramp(q.Y, 0.6, y1), "#ffffff", 0.25)
    q.fill("#96a27a", q.box(x0, y0, x1, y0 + 0.60) * (0.75 + 0.25 * q.noise(0.3, 0.2)))
    q.fill("#6e6d70", q.box(x0, y0, x1, y0 + 0.36))
    for i, x in enumerate(np.arange(x0 + 0.15, x1 - 0.3, 0.7)):
        q.fill(("#8c6a5a", "#7c8a92", "#a9906a")[i % 3], q.box(x, y0 + 0.58, x + 0.4, y0 + 0.68 + 0.14 * (i % 2)))
    q.fill(BRONZE, q.box((x0 + x1) / 2 - 0.025, y0, (x0 + x1) / 2 + 0.025, y1))


def tiles(w, a0, a1, y0=FLOOR, y1=CEIL):
    r = w.r
    m = w.box(a0, a1, y0, y1)
    r.fill("#dcdcd2", m)
    r.shade(m * np.maximum((r.X / 0.20) % 1 < 0.09, (r.Y / 0.20) % 1 < 0.09), "#77786c", 0.45)
    r.shade(m * r.noise(0.9, 0.8), STAIN, 0.3)
    r.shade(w.box(a0, a1, FLOOR, 0.55) * (0.4 + 0.6 * r.noise(0.3, 0.2)), STAIN, 0.5)


def poster(r, x, y, st, kind):
    r.shade(r.box(x - 0.31, y - 0.44, x + 0.35, y + 0.40), SOOT, 0.4)
    r.fill(("#e8c53a", "#c8463a", "#5c8a9a")[kind], r.box(x - 0.33, y - 0.42, x + 0.33, y + 0.42))
    if kind == 0:                                                        # a burger, or a drumstick
        for c, a, b in (("#c98d45", 0.02, 0.12), ("#6a3a20", -0.06, 0.02), ("#6a9a4a", -0.09, -0.06), ("#c98d45", -0.19, -0.09)):
            r.fill(c, r.box(x - 0.22, y + a, x + 0.22, y + b))
        r.fill("#c98d45", r.oval(x, y + 0.12, 0.22, 0.10))
    elif kind == 1:                                                      # a shake
        r.fill("#f3ecd6", r.poly([(x - 0.13, y + 0.10), (x + 0.13, y + 0.10), (x + 0.08, y - 0.26), (x - 0.08, y - 0.26)]))
        r.fill("#f2c9c0", r.oval(x, y + 0.13, 0.14, 0.09))
        r.fill("#c8463a", r.line(x + 0.02, y + 0.15, x + 0.14, y + 0.34, 0.035))
    else:
        r.fill("#e8c53a", r.poly([(x - 0.18, y + 0.14), (x + 0.18, y + 0.14), (x + 0.12, y - 0.24), (x - 0.12, y - 0.24)]))
        for i in range(6):
            r.fill("#f2dc8c", r.line(x - 0.14 + i * 0.056, y + 0.1, x - 0.16 + i * 0.064, y + 0.3, 0.035))


def indoors(s, st, p):
    w = p["infront"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 420, "front wall indoors")
    room(w, st, -IX, IX)
    for x in (-3.55, 3.55):
        dayglass(w, x, 3.80, 0.82, 2.88, "front window indoors %s" % ("west" if x < 0 else "east"))
    dayglass(w, 0.0, 1.80, 2.46, 2.88, "transom indoors")
    for way, facing, side, mids in (("inwest", "east", "west", (6.80, 3.80)), ("ineast", "west", "east", (6.80, 3.80, 0.80))):
        w = p[way] = Wall(s, facing, IN, IF, FLOOR, CEIL, 700, side + " wall indoors")
        room(w, st, IN, IF)
        for i, z in enumerate(mids):
            dayglass(w, z, 2.40, 0.82, 2.88, "%s window indoors %d" % (side, i + 1))
        r = w.r
        for i, z in enumerate((5.30, 2.30)):
            poster(r, w.x(z), 1.95, st, (i + (side == "east")) % 3)
        tiles(w, IN, -0.9)
        if side == "west":
            for z, label in ((-1.80, "PICK UP"), (-5.40, "PAY")):        # the two windows, from the kitchen side
                dayglass(w, z, 1.90 if z > -3 else 1.40, 1.12, 2.32, "service window indoors %s" % label.lower())
                x = w.x(z)
                r.fill(st["accent"], r.box(x - 0.55, 2.45, x + 0.55, 2.75))
                r.letters(label, x, 2.52, 0.16, "#fdf4dc", thick=0.23, thin=0.16, serif=False)
        else:
            a, b = w.span(-8.0, -2.0)
            for y in (1.55, 2.15):
                r.shade(r.box(a, y - 0.14, b, y - 0.03), NIGHT, 0.4)
                r.fill("#c9cccc", r.box(a, y - 0.04, b, y + 0.01))
                x, i = a + 0.08, 0
                while x < b - 0.4:
                    r.fill(("#f3ecd6", "#b08b5a", "#c8463a", "#b9bfc2")[i % 4], r.box(x, y + 0.01, x + 0.30, y + 0.20 + 0.08 * (i % 3)))
                    x += 0.44
                    i += 1
    w = p["inback"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 360, "back wall indoors")
    tiles(w, -IX, IX)
    r = w.r
    a, b = w.span(-5.2, -2.6)                                            # the walk-in
    r.fill("#aeb6ba", r.box(a, 0, b, 2.30))
    r.raised(a, 0, b, 2.30, 0.08)
    r.fill(DARK, r.box(b - 0.35, 1.0, b - 0.2, 1.35))
    a, b = w.span(-1.8, 1.8)
    r.fill("#b9c2c6", r.box(a, 0.55, b, 0.95))
    for i in range(3):
        r.fill("#5a666c", r.box(a + 0.15 + i * 1.15, 0.68, a + 1.15 + i * 1.15, 0.92))
    for x in (a + 0.1, b - 0.15):
        r.fill("#8a9094", r.box(x, 0, x + 0.06, 0.55))
    x = w.x(2.6)
    card(r, "WASH HANDS", x, 1.70, 1.25, 0.30)

    r = p["floor"] = s.place(220, 352, 11.44, 18.44, name="floor")       # y runs from the front to the back
    r.fill("#c9a988")
    r.fill("#b08a6a", ((np.floor(r.X / 0.40) + np.floor(r.Y / 0.40)) % 2).astype(np.float32))
    r.shade(np.maximum((r.X / 0.40) % 1 < 0.06, (r.Y / 0.40) % 1 < 0.06), "#6b4a38", 0.35)
    r.shade(np.clip(1 - np.abs(r.X - IX) / 1.5, 0, 1) * r.box(0, 0, r.mw, 8.6, 0.3) * (0.5 + 0.5 * r.noise(0.5, 0.9)), STAIN, 0.5)
    r.shade(r.oval(IX, 9.3, 3.4, 0.8, 0.7), STAIN, 0.45)                  # where everyone stands
    y = IF + 0.9
    m = r.box(0, y, r.mw, r.mh)
    r.fill("#8c5a48", m)
    r.shade(m * np.maximum((r.X / 0.2) % 1 < 0.09, (r.Y / 0.2) % 1 < 0.09), NIGHT, 0.35)
    r.shade(m * r.noise(0.7, 0.7), "#3a2c20", 0.5)
    r = p["ceiling"] = s.place(110, 176, 11.44, 18.44, name="ceiling")
    r.fill("#e6e0cc")
    r.shade(np.maximum((r.X / 0.61) % 1 < 0.06, (r.Y / 0.61) % 1 < 0.06), "#8a8268", 0.5)
    r.shade(r.noise(1.5, 1.5) ** 2, STAIN, 0.3)


def furniture(s, st, p):
    r = p["table"] = s.place(56, 40, 1.20, 0.84, name="table top")
    r.fill("#e4ded2")
    r.mottle(0.1, 0.1, 0.06)
    r.fill(ALU, r.box(0, 0, r.mw, r.mh) - r.box(0.04, 0.04, r.mw - 0.04, r.mh - 0.04))
    r.fill("#b9542f", r.box(0.12, 0.20, 0.52, 0.56))                      # a tray somebody left
    r.fill("#f3ecd6", r.box(0.17, 0.26, 0.36, 0.45))
    r.fill("#c8463a", r.oval(0.44, 0.47, 0.055, 0.055))
    r.fill("#b9bfc2", r.box(0.86, 0.34, 1.02, 0.52))
    r.fill("#b63a2c", r.oval(0.90, 0.58, 0.04, 0.04))
    r.fill("#e0a92e", r.oval(1.00, 0.58, 0.04, 0.04))
    r = p["seat"] = s.place(48, 18, 1.16, 0.40, name="bench seat")
    r.fill(st["seat"])
    r.mottle(0.2, 0.2, 0.12)
    r.light(r.box(0.05, 0.28, 1.11, 0.34), "#ffd9c0", 0.3)
    r.shade((r.X / 0.29) % 1 < 0.05, NIGHT, 0.5)
    r = p["counter"] = s.place(260, 40, 7.40, 1.04, name="counter front")
    r.fill(st["counter"])
    for x in np.arange(0.10, 7.0, 1.23):
        r.raised(x, 0.18, x + 1.08, 0.84, 0.05, sunk=True)
    r.fill(st["accent"], r.box(0, 0.90, r.mw, 0.98))
    r.fill(DARK, r.box(0, 0, r.mw, 0.10))
    card(r, "ORDER HERE", 3.7, 0.55, 2.0, 0.34)
    r.shade(r.noise(0.3, 0.2) * r.box(0, 0, r.mw, 0.4), STAIN, 0.5)
    r = p["behind"] = s.place(260, 40, 7.40, 1.04, name="counter from behind")
    oh.planks(r, "#9a7650", 0.5)
    for y in (0.14, 0.58):
        r.shade(r.box(0.1, y, 7.3, y + 0.34), NIGHT, 0.65)
        x = 0.2
        while x < 7.0:
            wd = r.rng.uniform(0.2, 0.42)
            r.fill(("#f3ecd6", "#b08b5a", "#c8463a", "#d9d2bc")[r.rng.integers(4)], r.box(x, y, x + wd, y + r.rng.uniform(0.1, 0.26)))
            x += wd + r.rng.uniform(0.08, 0.3)
    r = p["top"] = s.place(260, 36, 7.56, 1.02, name="counter top")
    r.fill("#dfd9cc")
    r.mottle(0.15, 0.15, 0.08, warm=False)
    r.fill(ALU, r.box(0, 0, r.mw, r.mh) - r.box(0.05, 0.05, r.mw - 0.05, r.mh - 0.05))
    for x, c in ((0.6, "#c8463a"), (0.9, "#e0a92e"), (3.5, "#f3ecd6"), (3.75, "#f3ecd6"), (6.7, "#b9bfc2")):
        r.fill(c, r.oval(x, 0.6, 0.10, 0.10))
    r.fill("#b9542f", r.box(4.6, 0.3, 5.1, 0.7))
    r = p["register"] = s.place(20, 14, 0.48, 0.30, name="register")
    r.fill("#2b2d30")
    r.fill("#a9c4a0", r.box(0.07, 0.16, 0.41, 0.25))
    r.fill("#c9cccc", r.box(0.08, 0.04, 0.40, 0.11) * ((r.X / 0.07) % 1 < 0.6))
    r = p["menu"] = s.place(256, 36, 6.40, 0.86, name="menu board")
    r.fill(st["accent"])
    r.fill(st["menu"], r.box(0.07, 0.07, 6.33, 0.79))
    for i, (a, b) in enumerate(st["board"]):
        x = 1.12 + i * 2.08
        r.letters(a, x, 0.50, 0.17, "#f0e6c8", thick=0.2, thin=0.15, serif=False)
        r.letters(b, x, 0.18, 0.17, "#e8c53a", thick=0.2, thin=0.15, serif=False)
    for x in (2.16, 4.24):
        r.fill("#f0e6c8", r.box(x, 0.16, x + 0.025, 0.70), 0.5)
    r = p["steel"] = s.place(80, 30, 2.3, 0.92, name="kitchen steel")
    r.fill("#aab3b7")
    r.mottle(0.6, 0.2, 0.1, warm=False)
    for x in (0.06, 1.18):
        r.raised(x, 0.08, x + 1.05, 0.70, 0.04, sunk=True)
        r.fill(DARK, r.box(x + 0.35, 0.58, x + 0.70, 0.63))
    r.light(r.box(0, 0.86, r.mw, 0.92), "#ffffff", 0.5)
    r.shade(r.noise(0.3, 0.3), STAIN, 0.3)
    r = p["griddle"] = s.place(96, 54, 4.6, 2.6, name="kitchen worktop")
    r.fill("#aab3b7")
    r.fill("#33302f", r.box(0.2, 0.3, 2.2, 2.3))
    r.shade(r.noise(0.25, 0.25) * r.box(0.2, 0.3, 2.2, 2.3), "#6a3a18", 0.5)
    for x, y in ((0.7, 0.8), (1.3, 1.5), (0.8, 1.9), (1.8, 0.9)):
        r.fill("#6a3a22", r.oval(x, y, 0.18, 0.18))
    for x in (2.6, 3.5):                                                  # the fryers
        r.fill("#6d7579", r.box(x, 0.6, x + 0.7, 2.0))
        r.fill("#8a6a20", r.box(x + 0.08, 0.7, x + 0.62, 1.9))
        r.shade(r.box(x + 0.08, 0.7, x + 0.62, 1.9) * ((r.X / 0.09) % 1 < 0.3), NIGHT, 0.5)
    r = p["leaf"] = s.place(34, 88, 0.84, 2.24, name="front door leaf")
    r.fill(BRONZE)
    r.fill("#a9c8d0", r.box(0.10, 0.34, 0.74, 2.12))
    r.light(r.line(0.2, 0.5, 0.5, 1.9, 0.12), "#ffffff", 0.45)
    r.fill(ALU, r.box(0.12, 1.02, 0.72, 1.10))
    r.shade(r.noise(0.2, 0.2) * r.box(0, 0, r.mw, 0.6), STAIN, 0.5)
    r = p["staffdoor"] = s.place(36, 84, 0.94, 2.08, name="staff door leaf")
    r.fill("#6d7579")
    r.raised(0.05, 0.05, 0.89, 2.03, 0.04)
    r.fill(DARK, r.box(0.70, 1.0, 0.82, 1.07))
    r.fill(ALU, r.box(0.08, 0.08, 0.86, 0.35))
    r.shade(r.noise(0.2, 0.2) * r.box(0, 0, r.mw, 0.6), STAIN, 0.5)
    p.update(oh.swatches(s, dict(alu=ALU, dark="#2b2d30", bronze=BRONZE, concrete="#8e8d87", steelplain="#8e969e", lamp="#fff6dd", upper=st["upper"])))


def paint(st, png):
    s = Sheet(1024, 1280, ss=3, seed=st["seed"])
    p = {}
    outdoors(s, st, p)
    indoors(s, st, p)
    furniture(s, st, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
EX, EZ = 6.25, 10.15                           # the eaves
LO, HI = (6.28, 10.17, 3.38), (5.45, 9.35, 4.55)


def mansard(k, p, far):
    r = p["mansard"]
    (bx, bz, by), (tx, tz, ty) = LO, HI

    def at(u, v):
        return r.uv(u, v, u, v)[:2]
    for pts, long, short in (([(-bx, bz), (bx, bz), (tx, tz), (-tx, tz)], bx, tx), ([(bx, -bz), (-bx, -bz), (-tx, -tz), (tx, -tz)], bx, tx),
                             ([(bx, bz), (bx, -bz), (tx, -tz), (tx, tz)], bz, tz), ([(-bx, -bz), (-bx, bz), (-tx, tz), (-tx, -tz)], bz, tz)):
        k.quad_uv([(x, by if i < 2 else ty, z) for i, (x, z) in enumerate(pts)],
                  [at(0, 0), at(2 * long, 0), at(long + short, 1.43), at(long - short, 1.43)])
    k.up(-tx, tx, -tz, tz, ty, p["roofdeck"].uv())
    ea = p["eaves"]
    short = ea.uv(0, 0, 12.5, 0.16)
    k.box(-EX, EX, 3.22, 3.38, -EZ, EZ, ea.uv(), "SNEW", uvs={"S": short, "N": short})
    sg = p["sign"].uv()
    k.box(-4.6, 4.6, 3.555, 4.405, 9.82, 10.09, p["upper"].uv(), "S" if far else "SEWUD", uvs={"S": sg})
    unit = p["unit"]
    k.box(-1.2, 1.2, ty, 5.29, -5.4, -3.6, unit.uv(), "NSEWU", uvs={"E": unit.uv(0, 0, 1.8, 0.72), "W": unit.uv(0, 0, 1.8, 0.72), "U": p["steelplain"].uv()})
    post = p["post"].uv()
    for x in (-5.75, 5.75):
        k.box(x - 0.11, x + 0.11, FLOOR, 3.30, 9.71, 9.93, post, ("SE" if x > 0 else "SW") if far else "NSEW")


def shell(k, p, far):
    p["front"].holed(k, ZF, () if far else [DOOR])
    p["back"].holed(k, ZN, () if far else [BACK])
    p["east"].flat(k, X, ZN, ZF, BOT, TOP)
    p["west"].flat(k, -X, ZN, ZF, BOT, TOP)


def table(k, p, cx, cz):
    wall = -1 if cx < 0 else 1
    aisle = "E" if wall < 0 else "W"
    alu, br, seat = p["alu"].uv(), p["bronze"].uv(), p["seat"]
    k.box(cx - 0.60, cx + 0.60, 0.77, 0.855, cz - 0.42, cz + 0.42, alu, "NSU" + aisle, uvs={"U": p["table"].uv()})
    k.box(cx - 0.06, cx + 0.06, FLOOR, 0.77, cz - 0.06, cz + 0.06, br, "NSEW")
    for side in (-0.70, 0.70):
        c = cz + side
        k.box(cx - 0.58, cx + 0.58, 0.47, 0.57, c - 0.20, c + 0.20, seat.uv(0, 0, 1.16, 0.1), "NSU" + aisle, uvs={"U": seat.uv()})
        k.box(cx - 0.05, cx + 0.05, FLOOR, 0.47, c - 0.05, c + 0.05, br, "S" + aisle)


def leaf(k, p, piece, x, z0, z1, y0, y1, **q):
    uv = piece.uv()
    k.east(z0, z1, y0, y1, x + 0.03, uv, **q)
    k.west(z0, z1, y0, y1, x - 0.03, uv, **q)
    k.north(x - 0.03, x + 0.03, y0, y1, z0, p["bronze"].uv(), **q)


def inside(k, p):
    k.start_inside()
    k.up(-IX, IX, IN, IF, FLOOR + 0.012, p["floor"].uv(), vs=(0.25, 0.5, 0.75))
    k.down(-IX, IX, IN, IF, CEIL - 0.002, p["ceiling"].uv(), vs=(0.5,))
    k.up(-0.9, 0.9, IF, ZF, FLOOR + 0.006, p["concrete"].uv())
    k.up(3.625, 4.775, ZN, IN, FLOOR + 0.006, p["concrete"].uv())
    p["infront"].holed(k, IF, [DOOR])
    p["inback"].holed(k, IN, [BACK])
    p["inwest"].flat(k, -IX, IN, IF, FLOOR, CEIL)
    p["ineast"].flat(k, IX, IN, IF, FLOOR, CEIL)
    leaf(k, p, p["leaf"], -0.86, 7.85, 8.69, FLOOR + 0.02, 2.34, role="door_leaf")
    leaf(k, p, p["leaf"], 0.86, 7.85, 8.69, FLOOR + 0.02, 2.34, role="door_leaf")
    leaf(k, p, p["staffdoor"], 3.68, -9.69, -8.75, FLOOR + 0.01, 2.17)
    lamp = p["lamp"].uv()
    for z in (1.80, 5.40):
        k.down(-1.6, 1.6, z - 0.30, z + 0.30, CEIL - 0.03, lamp)
    for cx, cz in TABLES:
        table(k, p, cx, cz)
    c = p["counter"]
    end = c.uv(0, 0, 0.88, 1.04)
    k.box(-3.80, 3.60, FLOOR, 1.12, -0.79, 0.09, c.uv(), "NSEW", uvs={"N": p["behind"].uv(), "E": end, "W": end})
    k.box(-3.88, 3.68, 1.12, 1.20, -0.86, 0.16, p["alu"].uv(), "NSEWU", uvs={"U": p["top"].uv()})
    reg = p["register"].uv()
    for x in (-1.60, 1.40):
        k.box(x - 0.24, x + 0.24, 1.20, 1.47, -0.56, -0.14, p["dark"].uv(), "NSEWU", uvs={"N": reg})
    menu = p["menu"].uv()
    k.box(-3.30, 3.10, 2.05, 2.91, -2.27, -2.13, p["dark"].uv(), "NSEWD", uvs={"S": menu})
    for x in (-2.6, 2.4):
        k.south(x - 0.02, x + 0.02, 2.91, CEIL, -2.20, p["dark"].uv())
    st_ = p["steel"]
    k.box(-3.90, 0.70, FLOOR, 1.00, -6.30, -3.70, st_.uv(), "NSEWU", uvs={"N": st_.uv(), "U": p["griddle"].uv()})
    k.box(-3.95, 0.75, 2.055, 2.705, -6.35, -3.65, st_.uv(), "NSEWD", uvs={"D": p["steelplain"].uv()})


def model(s, p, st, far, hits):
    k = Skin(s)
    shell(k, p, far)
    mansard(k, p, far)
    if not far:
        edge, sof = p["concrete"].uv(), p["soffit"]
        k.up(-X, X, ZF, 10.0, FLOOR, p["step"].uv())
        k.south(-X, X, BOT, FLOOR, 10.0, edge)
        k.east(ZF, 10.0, BOT, FLOOR, X, edge)
        k.west(ZF, 10.0, BOT, FLOOR, -X, edge)
        k.down(-EX, EX, ZF, EZ, 3.22, sof.uv())
        short = p["upper"].uv()
        k.down(-EX, EX, -EZ, ZN, 3.22, short)
        k.down(X, EX, ZN, ZF, 3.22, short)
        k.down(-EX, -X, ZN, ZF, 3.22, short)
        hood = p["hood"]
        k.box(-6.70, -6.0, 2.91, 3.09, -6.50, -0.30, hood.uv(), "SNWUD", uvs={"S": hood.uv(0, 0, 0.7, 0.18), "N": hood.uv(0, 0, 0.7, 0.18),
                                                                               "U": p["bronze"].uv(), "D": p["upper"].uv()})
        alu = p["alu"].uv()
        for z, w in ((-1.80, 1.90), (-5.40, 1.40)):
            k.box(-6.31, -6.0, 1.07, 1.17, z - w / 2 - 0.10, z + w / 2 + 0.10, alu, "NSWUD")
        oh.jambs(k, alu, "south", -0.9, 0.9, FLOOR, 2.38, ZF, ZF - IF)
        oh.jambs(k, alu, "north", 3.625, 4.775, FLOOR, 2.23, ZN, IN - ZN)
        inside(k, p)
    oh.bake(k, strength=0.25 if far else 0.5, inset=1.2 if far else 0.7,
            inside=None if far else lambda q: 1.08 if abs(q[0]) < IX + 0.005 and IN - 0.005 < q[2] < IF + 0.005 and 0.0 < q[1] < CEIL + 0.01 else None)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_drive_in_cafe", STYLES, paint, model, "The painted drive-in cafe. The front door leaves are a surface of their own, `door_leaf`.")
