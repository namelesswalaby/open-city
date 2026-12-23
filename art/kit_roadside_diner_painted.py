"""The painted roadside diner: today's `kit_roadside_diner` (9 x 18 m, parapet 4.69 m) drawn the painted way. Two diners.

    kit_roadside_diner_painted      a family's pie diner: cream and crimson, pie cards in the windows, red vinyl
    kit_roadside_diner_painted_b    the all-hours one: mint and mustard, green vinyl, a black and white floor

Same doors (front and back), windows, floor, booths, counter, stools, kitchen and solid shape as today's model, which is
not changed. Chrome, quilted steel, stripes, windows, the sign band (blank: the name goes on it) and everything stacked
out back are paint. Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_roadside_diner_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix

np = op.np

X, N, F, S = 4.50, -9.00, 7.90, 9.00               # half width, back wall, front wall, porch edge
IX, IN, IF = 4.26, -8.76, 7.66                     # the same walls indoors
FLOOR, CEIL, ROOF, BOT, TOP = 0.10, 3.53, 3.77, -0.45, 4.69
DOOR, BACK = (-0.65, 1.50, 0.10, 2.40), (-0.65, 1.15, 0.10, 2.25)
PASS = (2.20, 2.40, 1.10, 2.15)
FRONT_WIN = ((-2.85, 2.30, 1.00, 2.65), (2.35, 3.60, 1.00, 2.65))
WEST_WIN = tuple((z, 2.20, 1.00, 2.65) for z in (-2.60, 0.20, 3.00, 5.80))
EAST_WIN = ((5.80, 2.40, 1.00, 2.65), (2.60, 2.20, 1.60, 2.65), (-0.40, 2.20, 1.60, 2.65))
BOOTHS = ((-3.48, -2.60), (-3.48, 0.20), (-3.48, 3.00), (-3.48, 5.80), (3.48, 5.80))
STOOLS = tuple(-3.20 + i * 0.90 for i in range(8))
CHROME, DARK = "#cfd6da", "#2a2c2e"

STYLES = {
    "": dict(seed=8101, trim=CHROME, cream="#ecdfc0", stripe="#a93a2e", band="#2f787d", vinyl="#a23b31", counter="#347078",
             tile=("#e9e2d0", "#b9cdc8"), upper="#ecdfbd", wain="#8fb6b0", cafe="#c8463a",
             front=(("PIE", "BY THE SLICE"), ("EAT", "HOT COFFEE")), cards=("HELP WANTED", "PIE 2", "TODAY SOUP", ""),
             menu=("PLATES", "EGGS 4", "HASH 5", "MELT 6", "PIE 2")),
    "_b": dict(seed=8119, trim=CHROME, cream="#bdd0bd", stripe="#c9973f", band="#7c2c26", vinyl="#2f6a58", counter="#8c3a30",
               tile=("#e6e2d6", "#3a3c3e"), upper="#c7d3bf", wain="#d2b366", cafe="#d9a13f",
               front=(("EGGS", "ALL HOURS"), ("OPEN", "24 HOURS")), cards=("NO BARE FEET", "COFFEE 1", "BUS PASSES", ""),
               menu=("ALL NIGHT", "TOAST 2", "STACK 4", "CHILI 5", "JOE 1")),
}


# ------------------------------------------------------------------ outside
def quilt(r, mask, colour="#c2c9ce"):
    """Diamond-stitched stainless."""
    r.fill(colour, mask)
    a, b = ((r.X + r.Y) / 0.34) % 1, ((r.X - r.Y) / 0.34) % 1
    r.light(mask * (a < 0.5) * (b < 0.5), "#ffffff", 0.30)
    r.shade(mask * (a >= 0.5) * (b >= 0.5), "#56646e", 0.35)
    r.shade(mask * np.maximum(a < 0.07, b < 0.07), "#3c464e", 0.45)


def skin(w, st, a0, a1):
    """The wall that faces the street: enamel panels, the quilted skirt, the stripes, the chrome cap, the slab below."""
    r = w.r
    r.fill(st["cream"])
    r.mottle(1.6, 1.0, 0.05)
    for a in np.arange(0.0, r.mw, 1.21):                                 # enamel panel seams
        r.shade(r.box(a, 0, a + 0.025, r.mh), SOOT, 0.35)
        r.light(r.box(a + 0.025, 0, a + 0.05, r.mh), "#ffffff", 0.3)
    for y in (1.0, 2.75, 3.50):
        r.shade(w.box(a0, a1, y, y + 0.02), SOOT, 0.25)
    quilt(r, w.box(a0, a1, 0.10, 0.96))
    w.band(0.94, 1.02, CHROME)
    for y0, y1, c in ((2.95, 3.15, st["stripe"]), (3.25, 3.39, st["band"]), (4.23, 4.41, st["stripe"])):
        w.band(y0, y1, c)
        r.light(w.box(a0, a1, y1 - 0.07, y1 - 0.04), "#ffffff", 0.35)
    w.band(4.53, 4.69, CHROME)
    concrete(w, a0, a1)
    r.shade((1 - oh.ramp(r.Y, 0.55, 1.15)) * (0.35 + 0.65 * r.noise(0.45, 0.25)), STAIN, 0.45)
    for q in np.arange(0.4, r.mw, 1.9):
        r.drip(q + r.rng.uniform(-0.5, 0.5), 4.55 - BOT, r.rng.uniform(0.5, 1.1), 0.07, STAIN, 0.35)


def concrete(w, a0, a1):
    r = w.r
    m = w.box(a0, a1, BOT, FLOOR)
    r.fill("#918f87", m)
    r.shade(m * r.noise(0.4, 0.2), STAIN, 0.45)
    r.shade(w.box(a0, a1, FLOOR - 0.03, FLOOR), SOOT, 0.5)


def card(q, text, x, y, wide, high=0.30, paper="#f3ecd6", ink="#8c2f26"):
    """A card taped inside a window."""
    q.fill(paper, q.box(x - wide / 2, y - high / 2, x + wide / 2, y + high / 2))
    for s in (-1, 1):
        q.fill("#c9b98a", q.box(x + s * wide / 2 - 0.06, y + high / 2 - 0.04, x + s * wide / 2 + 0.06, y + high / 2 + 0.04), 0.85)
    size = min(high * 0.62, wide * 0.88 / max(1.0, len(text) * 0.86))
    q.letters(text, x, y - size / 2, size, ink, thick=0.2, thin=0.14, serif=False)


def shopwindow(w, st, win, name, words=None, note="", seats=()):
    """One picture window in its chrome frame: the room behind it, who has sat down, what is taped to the glass."""
    mid, wide, sill, head = win
    q = w.cut(mid - wide / 2 - 0.09, mid + wide / 2 + 0.09, sill - 0.10, head + 0.09, name)
    x0, y0, x1, y1 = 0.09, 0.10, q.mw - 0.09, q.mh - 0.09
    q.fill(st["trim"])
    q.mottle(0.3, 0.3, 0.07, warm=False)
    q.raised(0, 0, q.mw, q.mh, 0.03)
    op.pane(q, x0, y0, x1, y1, seed_x=mid, warm=0.62)
    m = q.box(x0, y0, x1, y1)
    for i in range(max(1, int(wide / 1.0))):                              # lamps hanging inside
        x = x0 + (i + 0.5) * (x1 - x0) / max(1, int(wide / 1.0))
        q.fill("#2a2624", q.box(x - 0.008, y1 - 0.24, x + 0.008, y1), 0.8)
        q.fill("#ffd98a", q.oval(x, y1 - 0.28, 0.16, 0.16, 0.9) * m, 0.45)
        q.fill("#e8dfc4", q.poly([(x - 0.11, y1 - 0.32), (x + 0.11, y1 - 0.32), (x + 0.04, y1 - 0.22), (x - 0.04, y1 - 0.22)]))
    if sill < 1.3:
        for i, x in enumerate(np.arange(x0 + 0.05, x1 - 0.5, 1.12)):     # booth backs, a table between
            q.fill(st["vinyl"], q.box(x, y0, x + 0.24, y0 + 0.52))
            q.fill(st["vinyl"], q.box(x + 0.80, y0, x + 1.02, y0 + 0.52) * m)
            q.light(q.box(x, y0 + 0.47, x + 0.24, y0 + 0.52), "#ffd9c0", 0.45)
            q.fill("#d9d4c2", q.box(x + 0.34, y0 + 0.14, x + 0.72, y0 + 0.19))
            q.fill("#b63a2c", q.box(x + 0.44, y0 + 0.19, x + 0.49, y0 + 0.36))
            q.fill("#e0a92e", q.box(x + 0.53, y0 + 0.19, x + 0.57, y0 + 0.33))
    for x in seats:                                                       # somebody over a cup
        a = x0 + (x1 - x0) * x
        q.fill("#2c2a2c", q.oval(a, y0 + 0.50, 0.19, 0.26))
        q.fill("#2c2a2c", q.oval(a + 0.03, y0 + 0.82, 0.11, 0.12))
    q.light(m * np.clip(1 - np.abs((q.X - x0) - (q.Y - y0) * 0.6 - (x1 - x0) * 0.55) / 0.22, 0, 1), "#dff0f0", 0.25)
    for x in np.linspace(x0, x1, max(2, round((x1 - x0) / 1.15) + 1))[1:-1]:
        q.fill(st["trim"], q.box(x - 0.03, y0, x + 0.03, y1))
        q.shade(q.box(x + 0.01, y0, x + 0.03, y1), "#46525a", 0.5)
    if words:
        cx, top = (x0 + x1) / 2, y1 - 0.66
        q.light(q.oval(cx, top + 0.14, len(words[0]) * 0.22, 0.34, 0.8), "#ff9a7a", 0.30)
        q.letters(words[0], cx, top, 0.34, "#ffb49a", thick=0.17, thin=0.11, serif=False, shade="#7a1e18")
        size = min(0.19, (x1 - x0) * 0.82 / (len(words[1]) * 0.86))
        q.letters(words[1], cx, top - 0.30, size, "#f6edd2", thick=0.19, thin=0.13, serif=False, shade="#1d1a18")
    if note:
        size = min(x1 - x0 - 0.2, 0.15 * len(note) + 0.2)
        card(q, note, x1 - size / 2 - 0.10, y0 + (0.30 if words else 0.62), size, 0.28)
    q.shade(m * (1 - oh.ramp(y1 - q.Y, 0.0, 0.22)), NIGHT, 0.5)


def crates(w, a, y, n, colour):
    r = w.r
    for i in range(n):
        x, b = w.x(a) - 0.24 + (0.04 if i % 2 else 0), y + i * 0.30 - BOT
        r.fill(colour, r.box(x, b, x + 0.48, b + 0.28))
        for j in range(4):
            r.shade(r.box(x + 0.05 + j * 0.11, b + 0.05, x + 0.12 + j * 0.11, b + 0.19), NIGHT, 0.65)
        r.light(r.box(x, b + 0.25, x + 0.48, b + 0.28), "#ffffff", 0.35)


def rear(w, st):
    """The alley wall: ribbed steel, the kitchen fan and what it has dripped, and everything stacked out back."""
    r = w.r
    r.fill("#aab2b6")
    r.fill("#c2c9cc", ((r.X / 0.22) % 1 < 0.34), 0.7)
    r.shade((r.X / 0.22) % 1 > 0.88, "#48545c", 0.5)
    r.mottle(1.5, 1.2, 0.08, warm=False)
    w.band(4.53, 4.69, CHROME)
    w.band(3.30, 3.40, "#8f989e")
    concrete(w, -X, X)
    w.doorway(*BACK, st, "back doorway", hall="#6a5a46")
    x = w.x(2.10)                                                         # the exhaust fan
    r.shade(r.box(x - 0.55, 1.95 - BOT, x + 0.65, 2.85 - BOT), NIGHT, 0.45)
    r.fill("#767e83", r.box(x - 0.55, 2.00 - BOT, x + 0.55, 2.90 - BOT))
    r.raised(x - 0.55, 2.00 - BOT, x + 0.55, 2.90 - BOT, 0.05)
    for i in range(6):
        r.fill(DARK, r.box(x - 0.45, 2.09 + i * 0.125 - BOT, x + 0.45, 2.15 + i * 0.125 - BOT))
    for dx in (-0.3, 0.05, 0.35):
        r.drip(x + dx, 2.0 - BOT, 1.4, 0.13, "#4a3a1c", 0.6)
    for a, c in ((3.55, "#3a3d40"), (2.90, "#4a5a3a")):                  # grease drums
        x = w.x(a)
        r.fill(c, r.box(x - 0.28, FLOOR - BOT, x + 0.28, 1.0 - BOT))
        r.fill("#6c7074", r.oval(x, 1.0 - BOT, 0.28, 0.06))
        for y in (0.35, 0.72):
            r.light(r.box(x - 0.28, y - BOT, x + 0.28, y + 0.04 - BOT), "#ffffff", 0.3)
        r.fill(DARK, r.oval(x, FLOOR - BOT, 0.45, 0.07), 0.8)
    crates(w, 1.90, FLOOR, 4, "#a8472f")
    crates(w, 1.35, FLOOR, 2, "#3f5e8c")
    for i, c in enumerate(("#b08b5a", "#a07a4a", "#bb9868")):             # flattened boxes leaning
        x = w.x(-2.15 - i * 0.22)
        r.fill(c, r.poly([(x - 0.4, FLOOR - BOT), (x + 0.35, FLOOR - BOT), (x + 0.45, 1.25 - BOT - i * 0.12), (x - 0.3, 1.3 - BOT - i * 0.12)]))
        r.shade(r.line(x - 0.3, 0.7 - BOT, x + 0.4, 0.68 - BOT, 0.02), SOOT, 0.6)
    x = w.x(-1.50)                                                        # a mop in its bucket
    r.fill("#c9a14e", r.box(x - 0.17, FLOOR - BOT, x + 0.17, 0.45 - BOT))
    r.fill("#a5855c", r.line(x, 0.4 - BOT, x + 0.12, 1.65 - BOT, 0.045))
    r.fill("#d8d2c2", r.oval(x + 0.13, 1.68 - BOT, 0.14, 0.10))
    for a in (-3.2, -3.75):                                              # gas bottles
        x = w.x(a)
        r.fill("#c9cbc4", r.box(x - 0.19, FLOOR - BOT, x + 0.19, 1.25 - BOT))
        r.fill("#c9cbc4", r.oval(x, 1.25 - BOT, 0.19, 0.10))
        r.shade(r.box(x + 0.06, FLOOR - BOT, x + 0.19, 1.25 - BOT), SOOT, 0.45)
        r.fill(RUST, r.box(x - 0.19, FLOOR - BOT, x + 0.19, 0.22 - BOT), 0.7)
        r.fill(DARK, r.box(x - 0.07, 1.34 - BOT, x + 0.07, 1.45 - BOT))
    r.fill("#8a6a3a", r.line(w.x(-3.2), 1.40 - BOT, w.x(-3.2), 2.55 - BOT, 0.05))
    r.fill("#8a6a3a", r.line(w.x(-3.75), 2.55 - BOT, w.x(2.6), 2.55 - BOT, 0.05))
    oh.lantern(w, 0.30, 2.45)
    x = w.x(-0.65)
    r.fill("#e9e2cc", r.box(x - 0.65, 2.62 - BOT, x + 0.65, 2.98 - BOT))
    r.letters("DELIVERIES", x, 2.71 - BOT, 0.17, "#2b2825", thick=0.2, thin=0.14, serif=False)
    w.pipe(4.3, 0.2, 4.5, "#8f989e")
    r.shade((1 - oh.ramp(r.Y, 0.55, 1.6)) * (0.3 + 0.7 * r.noise(0.5, 0.3)), STAIN, 0.55)
    w.drips(((-4.0, 4.5, 1.2), (-1.8, 4.5, 0.8), (0.6, 4.5, 1.0), (3.9, 4.5, 1.4)))


def outdoors(s, st, p):
    f = p["front"] = Wall(s, "south", -X, X, BOT, TOP, 440, "front")
    skin(f, st, -X, X)
    q = f.cut(-3.86, 3.86, 3.42, 4.21, "sign band")                      # blank: the diner's name goes on it
    q.fill(st["trim"])
    q.raised(0, 0, q.mw, q.mh, 0.035)
    q.fill("#f5f1e6", q.box(0.09, 0.09, q.mw - 0.09, q.mh - 0.09))
    q.mottle(0.9, 0.4, 0.05)
    for x in (0.45, 3.4, 6.9):
        q.drip(x, q.mh - 0.09, 0.45, 0.06, STAIN, 0.3)
    f.doorway(*DOOR, st, "front doorway", hall="#8a6a48")
    for i, (win, words) in enumerate(zip(FRONT_WIN, st["front"])):
        shopwindow(f, st, win, "front window %d" % (i + 1), words, st["cards"][0] if i else "", seats=(0.8,) if i else ())
    f.r.shade(f.box(-X, X, 2.2, 2.84) * oh.ramp(f.r.Y, 2.2 - BOT, 2.84 - BOT), SOOT, 0.45)

    b = p["back"] = Wall(s, "north", -X, X, BOT, TOP, 330, "back")
    rear(b, st)

    for way, wins in (("west", WEST_WIN), ("east", EAST_WIN)):
        w = p[way] = Wall(s, way, N, F, BOT, TOP, 700, way + " side")
        skin(w, st, N, F)
        for i, win in enumerate(wins):
            note = st["cards"][{"west": (2, 3, 1, 3), "east": (3, 2, 1)}[way][i]]
            shopwindow(w, st, win, "%s window %d" % (way, i + 1), None, note, seats=(0.3,) if (i == 1) == (way == "west") else ())
            w.drips(((win[0] - 1.0, win[2] - 0.1, 0.5), (win[0] + 1.0, win[2] - 0.1, 0.35)))
        r = w.r
        if way == "west":
            oh.meter(w, -6.0, 1.55 - 0.0)
            w.pipe(-8.6, 0.1, 4.5, "#8f989e")
            x = w.x(-7.3)
            r.fill("#767e83", r.box(x - 0.5, 1.9 - BOT, x + 0.5, 2.6 - BOT))
            for i in range(5):
                r.fill(DARK, r.box(x - 0.42, 1.97 + i * 0.12 - BOT, x + 0.42, 2.02 + i * 0.12 - BOT))
            r.drip(x, 1.9 - BOT, 1.3, 0.2, "#4a3a1c", 0.55)
        else:
            w.pipe(-8.6, 0.1, 4.5, "#8f989e")
            x = w.x(-6.4)                                                # the ice chest, padlocked
            r.shade(r.box(x - 0.85, FLOOR - BOT, x + 1.0, 1.5 - BOT), NIGHT, 0.4)
            r.fill("#e8edec", r.box(x - 0.9, FLOOR - BOT, x + 0.9, 1.55 - BOT))
            r.raised(x - 0.9, FLOOR - BOT, x + 0.9, 1.55 - BOT, 0.05)
            for dx in (-0.45, 0.45):
                r.fill("#b9c2c2", r.box(x + dx - 0.40, 0.3 - BOT, x + dx + 0.40, 1.2 - BOT))
                r.fill(DARK, r.box(x + dx - 0.05, 0.9 - BOT, x + dx + 0.05, 1.0 - BOT))
            r.letters("ICE", x, 1.24 - BOT, 0.24, "#2f5e8c", thick=0.24, thin=0.16, serif=False)

    r = p["roof"] = s.place(120, 232, 8.52, 16.42, name="roof")
    op.tar(r)
    for x, y in ((2.1, 3.0), (6.8, 9.5), (2.5, 14.0)):                    # vents
        r.fill(NIGHT, r.oval(x + 0.12, y - 0.12, 0.3, 0.3), 0.5)
        r.fill("#9aa1a4", r.oval(x, y, 0.28, 0.28))
        r.fill(DARK, r.oval(x, y, 0.14, 0.14))
    r = p["parapet"] = s.place(360, 22, 16.42, 0.78, name="parapet from the roof")
    r.fill("#b9b4a6")
    r.mottle(1.2, 0.5, 0.1)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.35), SOOT, 0.55)
    r.light(r.box(0, 0.68, r.mw, 0.78), "#ffffff", 0.3)
    r = p["monitor"] = s.place(240, 30, 8.6, 0.65, name="roof hood side")
    r.fill("#9aa2a7")
    r.mottle(1.0, 0.4, 0.08, warm=False)
    for x in np.arange(0.2, r.mw - 0.5, 0.9):
        for j in range(4):
            r.fill("#3c4246", r.box(x, 0.12 + j * 0.11, x + 0.6, 0.17 + j * 0.11))
    r.light(r.box(0, 0.58, r.mw, 0.65), "#ffffff", 0.4)
    r = p["unit"] = s.place(70, 30, 2.4, 0.95, name="roof unit side")
    r.fill("#7f878c")
    for i in range(7):
        r.fill("#33383b", r.box(0.2, 0.14 + i * 0.1, 1.5, 0.18 + i * 0.1))
    r.fill("#33383b", r.oval(1.95, 0.48, 0.32, 0.32))
    r.fill("#9aa2a7", r.oval(1.95, 0.48, 0.07, 0.07))
    r.drip(1.0, 0.14, 0.14, 0.2, RUST, 0.6)
    r = p["canopy"] = s.place(240, 14, 9.0, 0.28, name="canopy edge")
    r.fill(CHROME)
    r.fill(st["stripe"], r.box(0, 0.15, r.mw, 0.24))
    r.light(r.box(0, 0.24, r.mw, 0.28), "#ffffff", 0.6)
    r.shade(r.box(0, 0, r.mw, 0.05), NIGHT, 0.5)
    r.shade((r.X / 0.6) % 1 < 0.04, SOOT, 0.4)
    r = p["soffit"] = s.place(150, 22, 9.0, 1.10, name="under the canopy")
    r.fill("#b9c0c4")
    r.shade((r.X / 0.45) % 1 < 0.08, SOOT, 0.4)
    r.fill("#fff2c4", r.box(2.7, 0.33, 6.3, 0.78))
    for x in (3.6, 4.5, 5.4):
        r.fill("#b9a879", r.box(x, 0.33, x + 0.03, 0.78))
    r = p["porch"] = s.place(150, 22, 9.0, 1.10, name="front step")
    r.fill("#918f87")
    r.mottle(0.6, 0.4, 0.12)
    r.shade(r.oval(3.85, 0.9, 1.3, 0.7, 0.8), STAIN, 0.45)
    r.fill("#7a3a30", r.box(3.1, 0.55, 4.6, 1.05))
    r.shade(r.box(3.2, 0.62, 4.5, 0.98) * ((r.X / 0.08) % 1 < 0.4), NIGHT, 0.4)


# ------------------------------------------------------------------ indoors
def roomwindow(w, st, win, name):
    """A window from the inside: the day, the road, a half curtain."""
    mid, wide, sill, head = win
    q = w.cut(mid - wide / 2 - 0.08, mid + wide / 2 + 0.08, sill - 0.10, head + 0.08, name)
    x0, y0, x1, y1 = 0.08, 0.10, q.mw - 0.08, q.mh - 0.08
    q.fill(st["trim"])
    q.raised(0, 0, q.mw, q.mh, 0.03)
    m = q.box(x0, y0, x1, y1)
    q.fill("#c4dbe2", m)
    q.light(m * oh.ramp(q.Y, y0 + 0.5, y1), "#ffffff", 0.25)
    q.fill("#96a27a", q.box(x0, y0, x1, y0 + 0.55) * (0.75 + 0.25 * q.noise(0.3, 0.2)))
    q.fill("#6e6d70", q.box(x0, y0, x1, y0 + 0.30))
    q.fill("#d9c27a", q.box(x0, y0 + 0.13, x1, y0 + 0.16) * ((q.X / 0.5) % 1 < 0.6))
    for i, x in enumerate(np.arange(x0 + 0.2, x1 - 0.3, 0.75)):
        q.fill(("#8c6a5a", "#7c8a92", "#a9906a")[i % 3], q.box(x, y0 + 0.52, x + 0.4, y0 + 0.62 + 0.12 * (i % 2)))
    q.fill(st["cafe"], q.box(x0, y0, x1, y0 + min(0.42, (y1 - y0) * 0.35)), 0.93)
    cm = q.box(x0, y0, x1, y0 + min(0.42, (y1 - y0) * 0.35))
    q.shade(cm * (0.5 + 0.5 * np.sin(q.X * 34)), "#8a6a5a", 0.4)
    q.fill("#c9cccc", q.box(x0, y0 + min(0.42, (y1 - y0) * 0.35), x1, y0 + min(0.42, (y1 - y0) * 0.35) + 0.035))
    q.fill(st["trim"], q.box((x0 + x1) / 2 - 0.025, y0, (x0 + x1) / 2 + 0.025, y1))


def dining(w, st, a0, a1):
    """Enamel dado, a chrome rail, warm paint above."""
    r = w.r
    r.fill(st["upper"])
    r.mottle(1.4, 1.0, 0.06)
    m = w.box(a0, a1, FLOOR, 1.05)
    r.fill(st["wain"], m)
    r.shade(m * ((r.X / 0.16) % 1 < 0.14), "#44584e", 0.45)
    w.band(1.05, 1.11, CHROME)
    w.band(2.92, 2.96, st["stripe"])
    r.shade(w.box(a0, a1, FLOOR, FLOOR + 0.12), NIGHT, 0.5)
    r.shade(oh.ramp(r.Y, r.mh - 0.5, r.mh), STAIN, 0.3)


def whitetile(w, a0, a1, y1=CEIL):
    r = w.r
    m = w.box(a0, a1, FLOOR, y1)
    r.fill("#dcdcd2", m)
    r.shade(m * np.maximum((r.X / 0.20) % 1 < 0.08, (r.Y / 0.20) % 1 < 0.08), "#77786c", 0.45)
    r.shade(m * r.noise(0.9, 0.8), STAIN, 0.3)
    r.shade(w.box(a0, a1, FLOOR, 0.55) * (0.4 + 0.6 * r.noise(0.3, 0.2)), STAIN, 0.5)


def framed(r, x, y, wide, high, field):
    r.shade(r.box(x - wide / 2 + 0.03, y - high / 2 - 0.04, x + wide / 2 + 0.03, y + high / 2 - 0.04), SOOT, 0.5)
    r.fill("#5a3c24", r.box(x - wide / 2, y - high / 2, x + wide / 2, y + high / 2))
    r.fill(field, r.box(x - wide / 2 + 0.04, y - high / 2 + 0.04, x + wide / 2 - 0.04, y + high / 2 - 0.04))


def shelf(r, x0, x1, y, things="mugs"):
    r.shade(r.box(x0, y - 0.14, x1, y - 0.03), NIGHT, 0.4)
    r.fill("#c9cccc", r.box(x0, y - 0.03, x1, y + 0.02))
    x, i = x0 + 0.06, 0
    while x < x1 - 0.2:
        if things == "mugs":
            r.fill(("#f3ecd6", "#a8472f", "#f3ecd6", "#3f6e76")[i % 4], r.box(x, y + 0.02, x + 0.11, y + 0.16))
            x += 0.17
        else:
            wd, hi = r.rng.uniform(0.14, 0.24), r.rng.uniform(0.18, 0.34)
            r.fill(("#b9bdb8", "#c98d35", "#a8472f", "#d9d2bc", "#6a7a4a")[i % 5], r.box(x, y + 0.02, x + wd, y + 0.02 + hi))
            r.fill("#f0e8d0", r.box(x, y + 0.02 + hi * 0.3, x + wd, y + 0.02 + hi * 0.62), 0.8)
            x += wd + 0.05
        i += 1


def indoors(s, st, p):
    # the west wall, seen from the room
    w = p["inwest"] = Wall(s, "east", IN, IF, FLOOR, CEIL, 720, "west wall indoors")
    dining(w, st, IN, IF)
    r = w.r
    for i, win in enumerate(WEST_WIN):
        roomwindow(w, st, win, "booth window %d" % (i + 1))
        x = w.x(win[0])                                                  # the table's own jukebox selector
        r.fill("#b9bfc2", r.box(x - 0.15, 0.88, x + 0.15, 1.20))
        r.fill("#c8463a", r.oval(x, 1.20, 0.15, 0.09))
        r.fill("#f3ecd6", r.box(x - 0.11, 0.98, x + 0.11, 1.12))
    for i, z in enumerate((-1.2, 1.6, 4.4)):
        x = w.x(z)
        framed(r, x, 2.05, 0.46, 0.36, ("#8fb0c0", "#c9a14e", "#7c9a58")[i])
        r.fill("#4a5a48", r.poly([(x - 0.18, 1.93), (x + 0.18, 1.93), (x, 2.12)]))
        r.fill("#3c2616", r.box(x - 0.25, 1.50, x + 0.25, 1.56))         # coat hooks, one hat
        for d in (-0.18, 0.0, 0.18):
            r.fill("#c9a14e", r.oval(x + d, 1.49, 0.02, 0.035))
    r.fill("#5a4a3a", r.oval(w.x(1.78), 1.46, 0.17, 0.09))
    whitetile(w, IN, -4.71)
    for y in (1.5, 2.05):
        a, b = w.span(-8.3, -5.6)
        shelf(r, a, b, y - FLOOR, "cans")

    # the east wall: the back bar
    w = p["ineast"] = Wall(s, "west", IN, IF, FLOOR, CEIL, 720, "east wall indoors")
    dining(w, st, IN, IF)
    r = w.r
    for i, win in enumerate(EAST_WIN):
        roomwindow(w, st, win, "counter window %d" % (i + 1))
    a, b = w.span(-3.7, 1.35)                                            # steel splashback under the high windows
    quilt(r, r.box(a, 0.92, b, 1.40), "#b9c0c4")
    a, b = w.span(-3.7, -1.65)
    shelf(r, a, b, 1.90 - FLOOR)
    shelf(r, a, b, 2.30 - FLOOR)
    a, b = w.span(0.80, 1.40)
    shelf(r, a, b, 2.10 - FLOOR)
    x = w.x(4.11)                                                        # the menu, in the gap by the pie case
    r.fill("#5a3c24", r.box(x - 0.39, 0.92, x + 0.39, 2.62))
    r.fill("#26332e", r.box(x - 0.35, 0.98, x + 0.35, 2.56))
    for i, line in enumerate(st["menu"]):
        r.letters(line, x, 2.28 - i * 0.29, 0.11, "#f0e6c8" if i else "#e8c53a", thick=0.2, thin=0.14, serif=False)
    x = w.x(-2.65)                                                       # a calendar from the feed store
    r.fill("#f3ecd6", r.box(x - 0.2, 2.50 - FLOOR, x + 0.2, 2.82 - FLOOR))
    r.fill(st["stripe"], r.box(x - 0.2, 2.72 - FLOOR, x + 0.2, 2.82 - FLOOR))
    for j in range(3):
        r.shade(r.box(x - 0.16, 2.54 - FLOOR + j * 0.05, x + 0.16, 2.56 - FLOOR + j * 0.05) * ((r.X / 0.055) % 1 < 0.6), NIGHT, 0.6)
    whitetile(w, IN, -4.71)
    a, b = w.span(-8.6, -5.0)
    r.fill("#8a8f8f", r.line(a, 1.95, b, 1.95, 0.03))
    for i in range(9):                                                   # pans on the rail
        q = a + 0.3 + i * 0.36
        r.fill("#3a3d40", r.line(q, 1.95, q, 1.70, 0.025))
        r.fill("#4a4e52" if i % 3 else "#8a5a38", r.oval(q, 1.58, 0.14, 0.14))

    # the front wall from inside
    w = p["infront"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 384, "front wall indoors")
    dining(w, st, -IX, IX)
    r = w.r
    for i, win in enumerate(FRONT_WIN):
        roomwindow(w, st, win, "front window indoors %d" % (i + 1))
    x = w.x(0.33)
    framed(r, x, 1.85, 0.34, 0.44, "#f3ecd6")
    r.letters("PAY", x, 1.89, 0.10, "#2b2825", thick=0.22, thin=0.15, serif=False)
    r.letters("HERE", x, 1.72, 0.10, "#2b2825", thick=0.22, thin=0.15, serif=False)
    x = w.x(0.0)
    r.fill("#f3ecd6", r.box(x - 0.45, 2.55 - FLOOR, x + 0.45, 2.80 - FLOOR))
    r.letters("THANK YOU", x, 2.61 - FLOOR, 0.11, "#8c2f26", thick=0.22, thin=0.15, serif=False)

    # the partition, both faces
    holes = (DOOR, PASS)
    w = p["pass"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 384, "kitchen wall from the dining room")
    dining(w, st, -IX, IX)
    r = w.r
    x = w.x(2.2)
    r.fill("#8a9094", r.box(x - 1.25, 2.20 - FLOOR, x + 1.25, 2.32 - FLOOR))  # the ticket rail
    for i in range(6):
        a = x - 1.0 + i * 0.37 + r.rng.uniform(-0.05, 0.05)
        r.fill("#f3ecd6", r.box(a, 2.04 - FLOOR, a + 0.13, 2.24 - FLOOR))
    r.fill("#3c2616", r.oval(x, 2.75 - FLOOR, 0.27, 0.27))
    r.fill("#f3ead6", r.oval(x, 2.75 - FLOOR, 0.23, 0.23))
    r.fill("#1d1a18", r.line(x, 2.65, x + 0.04, 2.81, 0.025))
    r.fill("#1d1a18", r.line(x, 2.65, x - 0.13, 2.65, 0.03))
    x = w.x(-3.0)
    r.fill("#5a3c24", r.box(x - 0.85, 1.25, x + 0.85, 2.35))
    r.fill("#c29a66", r.box(x - 0.80, 1.30, x + 0.80, 2.30))
    for i in range(11):                                                   # snapshots and notices pinned up
        a, y = x - 0.72 + (i % 4) * 0.38 + r.rng.uniform(-0.04, 0.04), 1.38 + (i // 4) * 0.29
        r.fill(("#f3ecd6", "#9fc0c8", "#e8d27a", "#d9a0a6")[(i * 3) % 4], r.box(a, y, a + 0.27, y + 0.22))
        r.fill("#a8472f", r.oval(a + 0.13, y + 0.2, 0.025, 0.025))
    w = p["kitchen"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 384, "kitchen wall from the kitchen")
    whitetile(w, -IX, IX)
    x = w.x(-3.0)
    w.r.fill("#aeb6ba", w.r.box(x - 0.75, 0, x + 0.75, 2.25))             # the walk-in cooler
    w.r.raised(x - 0.75, 0, x + 0.75, 2.25, 0.07)
    w.r.fill(DARK, w.r.box(x + 0.45, 1.0, x + 0.6, 1.3))
    x = w.x(2.2)
    w.r.fill("#8a9094", w.r.box(x - 1.25, 2.20 - FLOOR, x + 1.25, 2.32 - FLOOR))

    # the back wall from the kitchen
    w = p["inback"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 384, "back wall indoors")
    whitetile(w, -IX, IX)
    r = w.r
    a, b = w.span(-3.9, -2.0)
    r.fill("#b9c2c6", r.box(a, 0.55, b, 0.95))                           # the sink
    for i in range(2):
        r.fill("#5a666c", r.box(a + 0.1 + i * 0.9, 0.68, a + 0.85 + i * 0.9, 0.92))
    for q in (a + 0.1, b - 0.15):
        r.fill("#8a9094", r.box(q, 0, q + 0.05, 0.55))
    r.fill("#8a9094", r.line(a + 0.9, 0.95, a + 0.9, 1.35, 0.04))
    r.fill("#8a9094", r.line(a + 0.9, 1.35, a + 0.6, 1.33, 0.04))
    shelf(r, a, b, 1.75, "cans")
    x = w.x(0.55)
    r.fill("#f3ecd6", r.box(x - 0.3, 1.25, x + 0.3, 1.95))
    r.letters("WASH", x, 1.70, 0.11, "#8c2f26", thick=0.22, thin=0.15, serif=False)
    r.letters("HANDS", x, 1.50, 0.11, "#8c2f26", thick=0.22, thin=0.15, serif=False)

    # floor and ceiling
    r = p["floor"] = s.place(200, 385, 8.52, 16.42, name="floor")        # y runs from the front door to the back
    r.fill(st["tile"][0])
    step = 0.40
    r.fill(st["tile"][1], ((np.floor(r.X / step) + np.floor(r.Y / step)) % 2).astype(np.float32))
    a = IX - 0.65                                                        # the worn way from the door
    r.shade(np.clip(1 - np.abs(r.X - a) / 0.95, 0, 1) * (0.5 + 0.5 * r.noise(0.5, 0.9)), STAIN, 0.45)
    r.shade(r.oval(a, 0.3, 1.2, 0.8, 0.7), STAIN, 0.45)
    r.shade(r.box(a + 1.35, 4.2, a + 2.4, 11.5, 0.2) * r.noise(0.3, 0.5), STAIN, 0.4)     # scuffed under the stools
    y = IF + 4.80                                                        # the kitchen's own floor past the partition
    m = r.box(0, y, r.mw, r.mh)
    r.fill("#8c5a48", m)
    r.shade(m * np.maximum((r.X / 0.2) % 1 < 0.08, (r.Y / 0.2) % 1 < 0.08), NIGHT, 0.35)
    r.shade(m * r.noise(0.7, 0.7), "#3a2c20", 0.5)
    r.fill(DARK, r.oval(a + 3.0, y + 2.0, 0.18, 0.18))
    r = p["ceiling"] = s.place(96, 184, 8.52, 16.42, name="ceiling")
    r.fill("#e6e0cc")
    r.shade(np.maximum((r.X / 0.61) % 1 < 0.05, (r.Y / 0.61) % 1 < 0.05), "#8a8268", 0.5)
    r.shade(r.noise(1.5, 1.5) ** 2, STAIN, 0.3)
    r.shade(r.oval(6.3, 13.8, 1.4, 1.8, 0.6), "#6a5a30", 0.35)            # over the griddle


def furniture(s, st, p):
    r = p["seat"] = s.place(60, 36, 1.42, 0.85, name="booth seat back")  # stitched channels
    r.fill(st["vinyl"])
    f = (r.X / 0.178) % 1
    r.light(np.clip(1 - np.abs(f - 0.4) * 4, 0, 1) * np.ones_like(r.Y), "#ffd9c0", 0.30)
    r.shade((f < 0.09) * np.ones_like(r.Y), NIGHT, 0.55)
    r.fill(mix(st["vinyl"], "#000000", 0.3), r.box(0, 0.74, r.mw, 0.85))
    r.light(r.box(0, 0.82, r.mw, 0.85), "#ffffff", 0.3)
    r = p["base"] = s.place(60, 22, 1.42, 0.52, name="booth seat front")
    r.fill(st["vinyl"])
    r.shade(r.box(0, 0, r.mw, 0.36), NIGHT, 0.2)
    quilt(r, r.box(0, 0.05, r.mw, 0.34), "#aab2b6")
    r.light(r.box(0, 0.47, r.mw, 0.52), "#ffd9c0", 0.4)
    r.shade(r.box(0, 0, r.mw, 0.07), NIGHT, 0.6)
    r = p["vinyl"] = s.place(32, 32, 0.6, 0.6, name="plain vinyl")
    r.fill(st["vinyl"])
    r.mottle(0.2, 0.2, 0.12)
    r = p["table"] = s.place(60, 40, 1.30, 0.86, name="table top")
    r.fill("#e4dcc6")
    r.mottle(0.1, 0.1, 0.06)
    r.fill(CHROME, r.box(0, 0, r.mw, r.mh) - r.box(0.04, 0.04, r.mw - 0.04, r.mh - 0.04))
    for x, y in ((0.42, 0.22), (0.86, 0.64)):
        r.shade(r.oval(x + 0.02, y - 0.02, 0.15, 0.15), SOOT, 0.4)
        r.fill("#f8f4e6", r.oval(x, y, 0.14, 0.14))
        r.fill("#d9c9a0", r.oval(x, y, 0.09, 0.09))
        r.fill("#f3ecd6", r.oval(x + 0.22, y + 0.02, 0.055, 0.055))
        r.fill("#4a2c18", r.oval(x + 0.22, y + 0.02, 0.035, 0.035))
    r.fill("#b9bfc2", r.box(0.08, 0.33, 0.20, 0.53))
    for x, c in ((0.11, "#b63a2c"), (0.17, "#e0a92e")):
        r.fill(c, r.oval(x, 0.60, 0.04, 0.04))
    r = p["counter"] = s.place(260, 44, 7.40, 1.04, name="counter front")
    r.fill(st["counter"])
    for x in np.arange(0.06, r.mw - 0.5, 0.925):
        r.raised(x, 0.22, x + 0.80, 0.86, 0.04, sunk=True)
        r.fill(st["cream"], r.box(x + 0.34, 0.26, x + 0.40, 0.82), 0.9)
    r.fill(CHROME, r.box(0, 0.93, r.mw, 0.99))
    r.fill(DARK, r.box(0, 0, r.mw, 0.12))
    r.fill(CHROME, r.box(0, 0.15, r.mw, 0.19))                            # the foot rail
    r.shade(r.noise(0.3, 0.2) * r.box(0, 0, r.mw, 0.4), STAIN, 0.5)
    r.shade(oh.ramp(r.Y, 0.92, 1.04), NIGHT, 0.4)
    r = p["behind"] = s.place(260, 44, 7.40, 1.04, name="counter from behind")
    oh.planks(r, "#9a7650", 0.5)
    for y in (0.18, 0.62):
        r.shade(r.box(0.1, y, 7.3, y + 0.30), NIGHT, 0.65)
        x = 0.2
        while x < 7.0:
            wd = r.rng.uniform(0.2, 0.42)
            r.fill(("#f3ecd6", "#b9bfc2", "#a8472f", "#d9d2bc")[r.rng.integers(4)], r.box(x, y, x + wd, y + r.rng.uniform(0.1, 0.24)))
            x += wd + r.rng.uniform(0.08, 0.3)
    r = p["top"] = s.place(36, 260, 1.02, 7.56, name="counter top")      # y runs from the front end to the back
    r.fill("#d8e0da")
    r.mottle(0.12, 0.12, 0.08, warm=False)
    r.fill(CHROME, r.box(0, 0, r.mw, r.mh) - r.box(0.05, 0.05, r.mw - 0.05, r.mh - 0.05))
    for i, z in enumerate(STOOLS):
        y = 3.68 - z
        if i % 3 != 2:
            r.fill("#f8f4e6", r.oval(0.27, y, 0.14, 0.14))
            r.fill("#c9a066" if i % 2 else "#d9c9a0", r.oval(0.27, y, 0.085, 0.085))
            r.fill("#f3ecd6", r.oval(0.46, y + 0.20, 0.055, 0.055))
            r.fill("#4a2c18", r.oval(0.46, y + 0.20, 0.035, 0.035))
        if i % 2:
            r.fill("#b9bfc2", r.box(0.60, y - 0.14, 0.78, y + 0.02))
            r.fill("#b63a2c", r.oval(0.68, y + 0.12, 0.045, 0.045))
            r.fill("#e0a92e", r.oval(0.68, y + 0.23, 0.045, 0.045))
    r.fill("#3a3d40", r.box(0.52, 6.6, 0.96, 7.15))                       # the till
    r.fill("#9aa096", r.box(0.56, 6.95, 0.92, 7.10))
    r.fill("#c9a14e", r.box(0.60, 6.65, 0.88, 6.88) * ((r.X / 0.07) % 1 < 0.6) * ((r.Y / 0.07) % 1 < 0.6))
    for y, c in ((0.9, "#8c4a2c"), (1.7, "#e8c890")):                     # cakes under glass
        r.fill("#e6f0f0", r.oval(0.70, y, 0.24, 0.24), 0.8)
        r.fill(c, r.oval(0.70, y, 0.18, 0.18))
        r.shade(r.line(0.70, y, 0.88, y + 0.04, 0.015), NIGHT, 0.6)
        r.light(r.oval(0.62, y + 0.08, 0.05, 0.05), "#ffffff", 0.8)
    r = p["pie"] = s.place(56, 24, 1.20, 0.50, name="pie case")
    r.fill("#cfe0e0")
    for i, c in enumerate(("#c98d45", "#8c3a30", "#e8d27a", "#6a4a2c", "#d9b26a", "#c98d45")):
        x, y = 0.22 + (i % 3) * 0.38, 0.06 + (i // 3) * 0.23
        r.fill("#b9bfc2", r.box(x - 0.16, y, x + 0.16, y + 0.05))
        r.fill(c, r.poly([(x - 0.15, y + 0.05), (x + 0.15, y + 0.05), (x + 0.10, y + 0.15), (x - 0.10, y + 0.15)]))
    r.light(r.line(0.1, 0.02, 0.45, 0.48, 0.07), "#ffffff", 0.6)
    r.fill(CHROME, r.box(0, 0, r.mw, r.mh) - r.box(0.035, 0.035, r.mw - 0.035, r.mh - 0.035))
    r.fill(CHROME, r.box(0, 0.24, r.mw, 0.27))
    r = p["urn"] = s.place(20, 30, 0.36, 0.56, name="coffee urn")
    r.fill("#b9c2c6")
    r.light(r.box(0.05, 0, 0.11, 0.56), "#ffffff", 0.7)
    r.shade(r.box(0.25, 0, 0.36, 0.56), "#46545c", 0.5)
    r.fill(DARK, r.box(0.14, 0.12, 0.22, 0.20))
    r.fill(DARK, r.box(0.08, 0.49, 0.28, 0.56))
    r.fill("#c8463a", r.oval(0.18, 0.36, 0.035, 0.035))
    r = p["steel"] = s.place(64, 32, 2.0, 0.95, name="steel cupboard")
    r.fill("#aab3b7")
    r.mottle(0.6, 0.2, 0.1, warm=False)
    for x in (0.06, 1.03):
        r.raised(x, 0.08, x + 0.9, 0.72, 0.04, sunk=True)
        r.fill(DARK, r.box(x + 0.3, 0.60, x + 0.6, 0.65))
    r.light(r.box(0, 0.88, r.mw, 0.95), "#ffffff", 0.5)
    r.shade(r.noise(0.3, 0.3), STAIN, 0.3)
    r = p["griddle"] = s.place(40, 100, 1.2, 3.2, name="kitchen worktop")
    r.fill("#aab3b7")
    r.fill("#33302f", r.box(0.1, 1.5, 1.1, 2.9))
    r.shade(r.noise(0.25, 0.25) * r.box(0.1, 1.5, 1.1, 2.9), "#6a3a18", 0.5)
    for x, y, c in ((0.35, 1.9, "#e8b04a"), (0.75, 2.4, "#8a4a2c"), (0.45, 2.55, "#f3ead6")):
        r.fill(c, r.oval(x, y, 0.13, 0.13))
    r.fill("#c9a066", r.box(0.2, 0.2, 0.95, 1.1))
    r.fill("#8a9094", r.line(0.3, 0.45, 0.75, 0.85, 0.04))
    p.update(oh.swatches(s, dict(chrome="#c3cacd", dark="#3a3d40", lamp="#fff5d8", concrete="#918f87")))
    for name, hall in (("leaf", "#6d7579"),):
        r = p[name] = s.place(40, 88, 1.05, 2.22, name="door leaf")
        r.fill("#8a9296")
        r.mottle(0.5, 0.9, 0.08, warm=False)
        r.fill(CHROME, r.box(0, 0, r.mw, r.mh) - r.box(0.08, 0.08, r.mw - 0.08, r.mh - 0.08))
        r.fill(st["trim"], r.box(0.18, 1.02, 0.87, 2.0))
        r.fill("#a9c8d0", r.box(0.23, 1.07, 0.82, 1.95))
        r.light(r.line(0.3, 1.15, 0.6, 1.9, 0.12), "#ffffff", 0.5)
        r.fill("#e6e9e6", r.box(0.10, 0.90, 0.95, 0.98))
        r.fill(CHROME, r.box(0.08, 0.10, 0.97, 0.45))
        r.shade(r.noise(0.2, 0.2) * r.box(0, 0, r.mw, 0.5), STAIN, 0.55)


def paint(st, png):
    s = Sheet(1024, 1504, ss=3, seed=st["seed"])
    p = {}
    outdoors(s, st, p)
    indoors(s, st, p)
    furniture(s, st, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def shell(k, p, far):
    p["front"].holed(k, F, () if far else [DOOR])
    p["back"].holed(k, N, () if far else [BACK])
    p["west"].flat(k, -X, N, F, BOT, TOP)
    p["east"].flat(k, X, N, F, BOT, TOP)
    k.up(-IX, IX, IN, IF, ROOF, p["roof"].uv())
    mon, unit, top = p["monitor"], p["unit"], p["dark"].uv()
    k.box(-1.6, 1.6, ROOF, ROOF + 0.66, -2.8, 5.8, mon.uv(), "NSEWU", uvs={"N": mon.uv(0, 0, 3.2, 0.65), "S": mon.uv(0, 0, 3.2, 0.65), "U": p["concrete"].uv()})
    k.box(-1.2, 1.2, ROOF, ROOF + 0.95, -6.55, -4.65, unit.uv(), "NSEWU", uvs={"U": p["concrete"].uv()})
    can = p["canopy"]
    k.box(-X, X, 2.84, 3.12, F, S, can.uv(), "SEWUD", uvs={"E": can.uv(0, 0, 1.1, 0.28), "W": can.uv(0, 0, 1.1, 0.28),
                                                           "U": p["concrete"].uv(), "D": p["soffit"].uv()})


def booth(k, p, cx, cz):
    wall = -1 if cx < 0 else 1
    aisle = "E" if wall < 0 else "W"
    lo, hi = cx - 0.65, cx + 0.65
    chrome = p["chrome"].uv()
    k.box(lo, hi, FLOOR + 0.72, FLOOR + 0.80, cz - 0.43, cz + 0.43, chrome, "NSU" + aisle, uvs={"U": p["table"].uv()})
    k.box(cx - 0.07, cx + 0.07, FLOOR, FLOOR + 0.72, cz - 0.07, cz + 0.07, chrome, "NSEW")
    seat, base, vin = p["seat"], p["base"], p["vinyl"]
    a, b = cx - 0.71, cx + 0.71
    for side in (-1, 1):
        c = cz + side * 0.82
        front, inner, outer = c - side * 0.28, c + side * 0.17, c + side * 0.31
        y, top = FLOOR + 0.52, FLOOR + 1.06
        way, back = ("N", "S") if side > 0 else ("S", "N")
        face = {"N": k.north, "S": k.south}
        face[way](a, b, FLOOR, y, front, base.uv())
        face[way](a, b, y, top, inner, seat.uv(0, 0.0, 1.42, 0.85))
        face[back](a, b, FLOOR, top, outer, vin.uv())
        z0, z1 = sorted((front, inner))
        k.up(a, b, z0, z1, y, vin.uv())
        z0, z1 = sorted((inner, outer))
        k.up(a, b, z0, z1, top, chrome)
        end, x = (k.east, b) if wall < 0 else (k.west, a)
        end(*sorted((front, outer)), FLOOR, y, x, vin.uv())
        end(z0, z1, y, top, x, vin.uv())


def inside(k, p, st):
    k.start_inside()
    k.up(-IX, IX, IN, IF, FLOOR + 0.012, p["floor"].uv(), vs=(0.2, 0.4, 0.6, 0.8))
    k.down(-IX, IX, IN, IF, CEIL, p["ceiling"].uv(), vs=(0.33, 0.66))
    k.up(-1.40, 0.10, IF, F, FLOOR + 0.006, p["concrete"].uv())
    k.up(-1.225, -0.075, N, IN, FLOOR + 0.006, p["concrete"].uv())
    p["inwest"].flat(k, -IX, IN, IF, FLOOR, CEIL)
    p["ineast"].flat(k, IX, IN, IF, FLOOR, CEIL)
    p["infront"].holed(k, IF, [DOOR])
    p["inback"].holed(k, IN, [BACK])
    p["pass"].holed(k, -4.71, [DOOR, PASS])
    p["kitchen"].holed(k, -4.89, [DOOR, PASS])
    chrome = p["chrome"].uv()
    oh.jambs(k, chrome, "south", -1.40, 0.10, FLOOR, 2.40, F, F - IF)
    oh.jambs(k, chrome, "north", -1.225, -0.075, FLOOR, 2.25, N, IN - N)
    oh.jambs(k, chrome, "south", -1.40, 0.10, FLOOR, 2.40, -4.71, 0.18)
    oh.jambs(k, chrome, "south", 1.00, 3.40, 1.10, 2.15, -4.71, 0.18)
    k.box(0.97, 3.43, 1.04, 1.12, -5.01, -4.59, chrome, "NSEWUD")        # the pass-through shelf
    oh.leaf(k, p["leaf"], "z", -1.36, 6.575, 7.625, FLOOR + 0.01, 2.33, 0.03, 6.575)
    oh.leaf(k, p["leaf"], "z", -1.19, -8.72, -7.76, FLOOR + 0.01, 2.19, 0.03, -7.76)
    lamp = p["lamp"].uv()
    for z in (-3.20, 0.20, 3.60, 6.20):
        k.down(-1.35, 0.05, z - 0.25, z + 0.25, CEIL - 0.03, lamp)
    for cx, cz in BOOTHS:
        booth(k, p, cx, cz)
    for z in STOOLS:
        k.box(1.255, 1.345, FLOOR, FLOOR + 0.67, z - 0.045, z + 0.045, chrome, "NSW")
        k.box(1.12, 1.48, FLOOR + 0.67, FLOOR + 0.77, z - 0.18, z + 0.18, chrome, "NSEWU", uvs={"U": p["vinyl"].uv()})
    c, b = p["counter"], p["behind"]
    k.box(1.72, 2.58, FLOOR, FLOOR + 1.02, -3.80, 3.60, c.uv(), "NSEW",
          uvs={"E": b.uv(), "N": c.uv(0, 0, 0.86, 1.04), "S": c.uv(0, 0, 0.86, 1.04)})
    k.box(1.59, 2.61, FLOOR + 1.02, FLOOR + 1.10, -3.88, 3.68, chrome, "NSEWU", uvs={"U": p["top"].uv()})
    st_ = p["steel"]
    k.box(3.44, 4.20, FLOOR, FLOOR + 0.90, -3.70, 3.50, st_.uv(), "NSWU", uvs={"N": st_.uv(0, 0, 0.76, 0.95), "S": st_.uv(0, 0, 0.76, 0.95), "U": chrome})
    pie = p["pie"]
    k.box(3.57, 4.07, FLOOR + 0.90, FLOOR + 1.40, 1.60, 2.80, pie.uv(), "NSWU", uvs={"N": pie.uv(0, 0, 0.5, 0.5), "S": pie.uv(0, 0, 0.5, 0.5), "U": chrome})
    for z in (-0.40, 0.30):
        k.box(3.64, 4.00, FLOOR + 0.90, FLOOR + 1.46, z - 0.18, z + 0.18, p["urn"].uv(), "NSWU", uvs={"U": chrome})
    k.box(1.40, 3.60, FLOOR, FLOOR + 0.92, -8.50, -5.30, st_.uv(), "NSEWU", uvs={"U": p["griddle"].uv()})
    k.box(1.35, 3.65, 2.05, 2.75, -8.55, -5.25, st_.uv(), "NSEWD", uvs={"D": p["dark"].uv()})


def model(s, p, st, far, hits):
    k = Skin(s)
    shell(k, p, far)
    if not far:
        edge, par = p["concrete"].uv(), p["parapet"]
        k.up(-X, X, F, S, FLOOR, p["porch"].uv())
        k.south(-X, X, BOT, FLOOR, S, edge)
        k.east(F, S, BOT, FLOOR, X, edge)
        k.west(F, S, BOT, FLOOR, -X, edge)
        for x in (-4.32, 4.32):
            k.box(x - 0.07, x + 0.07, FLOOR, 2.84, 8.77, 8.91, p["chrome"].uv(), "NSEW")
        k.east(IN, IF, ROOF, 4.55, -IX, par.uv())
        k.west(IN, IF, ROOF, 4.55, IX, par.uv())
        k.south(-IX, IX, ROOF, 4.55, IN, par.uv(0, 0, 8.52, 0.78))
        k.north(-IX, IX, ROOF, 4.55, IF, par.uv(0, 0, 8.52, 0.78))
        k.box(-X, X, 4.55, TOP, IF, F, p["chrome"].uv(), "UN")            # the cap, seen from above
        k.box(-X, X, 4.55, TOP, N, IN, p["chrome"].uv(), "US")
        k.box(-X, -IX, 4.55, TOP, IN, IF, p["chrome"].uv(), "UE")
        k.box(IX, X, 4.55, TOP, IN, IF, p["chrome"].uv(), "UW")
        inside(k, p, st)
    oh.bake(k, strength=0.25 if far else 0.55, inset=1.2 if far else 0.7,
            inside=None if far else lambda q: 1.08 if abs(q[0]) < IX + 0.005 and IN - 0.005 < q[2] < IF + 0.005 and 0.0 < q[1] < CEIL + 0.02 else None)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_roadside_diner", STYLES, paint, model, "The painted roadside diner.")
