"""The painted corner tavern: today's `kit_corner_tavern` (12 x 10 m, two brick storeys, corner pediment to 8.95 m) drawn
the painted way. Somebody keeps a bar downstairs and lets the rooms over it: neon and a fish fry in the windows, curtains,
a cat and an air conditioner upstairs, kegs and empties out back.

Same corner porch, doorway, windows, floor, bar, booths and solid shape as today's model, which is not changed. The blade
sign's two faces keep their own surface, `lamp_sign`, and are blank. Brick, stone, window frames, bottles behind the bar
and the yard's clutter are paint. It has a far copy, <name>_far.

Run with:  python3 art/build.py kit_corner_tavern_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from kit_roadside_diner_painted import card
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix

np = op.np

X, Z, BOT, FLOOR, CEIL = 6.0, 5.0, -0.50, 0.16, 3.46
IX, IZ = 5.66, 4.66
CX, CZ = 3.70, 2.70                              # the corner porch
TOP, LOW, ROOF = 8.15, 7.70, 7.37
STONE, WOOD, IRON = "#cfc8b8", "#234033", "#222528"
SOUTH_BAYS = ((-3.60, 2.70), (0.60, 2.70))
EAST_BAYS = ((-2.60, 2.50), (0.75, 2.30))
SOUTH_UP, EAST_UP, NORTH_UP = (-4.2, -1.4, 1.4, 4.2), (-3.0, 0.0, 3.0), (-3.2, 2.4)
BOOTHS = (-3.60, 0.60)

STYLES = {"": dict(seed=8401, brick="#8d4336", back="#6f3428", trim="#e9e4d6", cloth="#d9cdb4")}


def stonework(r, m):
    r.fill(STONE, m)
    r.shade(m * r.noise(0.4, 0.2), STAIN, 0.35)
    r.shade(m * ((r.X / 0.9) % 1 < 0.03), SOOT, 0.6)


def bricks(w, colour):
    op.brick(w.r, colour)


def upper(w, st, mid, sill, head, wide, hang, life, name):
    """A window of the rooms upstairs, its stone hood and sill."""
    q = w.cut(mid - wide / 2 - 0.15, mid + wide / 2 + 0.15, sill - 0.16, head + 0.34, name)
    x0, x1, y0, y1 = 0.15, q.mw - 0.15, 0.16, q.mh - 0.34
    stonework(q, q.box(0, y1, q.mw, y1 + 0.25))
    stonework(q, q.poly([(q.mw / 2 - 0.10, y1 - 0.01), (q.mw / 2 + 0.10, y1 - 0.01), (q.mw / 2 + 0.15, q.mh), (q.mw / 2 - 0.15, q.mh)]))
    q.shade(q.box(0, y1, q.mw, y1 + 0.03), SOOT, 0.6)
    stonework(q, q.box(0.02, 0, q.mw - 0.02, y0))
    q.fill(st["trim"], q.box(x0, y0, x1, y1))
    op.pane(q, x0 + 0.07, y0 + 0.07, x1 - 0.07, y1 - 0.07, seed_x=mid, warm=0.4 if life == "lamp" else 0.0)
    if hang != "none":
        oh.hang_in(q, x0 + 0.07, y0 + 0.07, x1 - 0.07, y1 - 0.07, st, hang, int(abs(mid * 3)))
    if life not in ("", "ac"):
        oh.life_in(q, x0 + 0.07, y0 + 0.07, x1 - 0.07, y1 - 0.07, life)
    m = (y0 + y1) / 2
    q.fill(st["trim"], q.box(x0, m - 0.03, x1, m + 0.03))
    q.fill(st["trim"], q.box((x0 + x1) / 2 - 0.02, y0, (x0 + x1) / 2 + 0.02, y1))
    if life == "ac":
        op.cooler(q, q.mw / 2 - 0.33, y0 + 0.02, 0.66, 0.40)
    q.shade(q.box(x0, y0, x1, y1) * (1 - oh.ramp(y1 - q.Y, 0.0, 0.22)), NIGHT, 0.55)


def bay(w, st, mid, wide, name, neon, note, folk=None):
    """A tavern window: the dark bar beyond, a tube sign, an amber light over it, green timber below."""
    q = w.cut(mid - wide / 2 - 0.11, mid + wide / 2 + 0.11, FLOOR, 3.38, name)
    y = lambda h: h - FLOOR
    x0, x1 = 0.11, q.mw - 0.11
    q.fill(WOOD)
    q.mottle(0.4, 0.4, 0.08)
    for i in range(3):                                                   # the panels under the sill
        a = x0 + 0.06 + i * (x1 - x0 - 0.06) / 3
        q.raised(a, y(0.30), a + (x1 - x0) / 3 - 0.12, y(0.82), 0.045, lit="#7aa08a", dark="#0c1a14", sunk=True)
    op.pane(q, x0, y(0.95), x1, y(2.55), seed_x=mid, warm=0.45)
    m = q.box(x0, y(0.95), x1, y(2.55))
    for i in range(int((x1 - x0) / 0.5)):                                # bottles and stools' backs beyond
        a = x0 + 0.25 + i * 0.5
        q.fill("#1c1a1a", q.oval(a, y(1.20), 0.13, 0.20) * m, 0.8)
    if folk is not None:
        a = x0 + (x1 - x0) * folk
        q.fill("#1c1a1a", q.oval(a, y(1.45), 0.20, 0.30) * m)
        q.fill("#1c1a1a", q.oval(a + 0.05, y(1.80), 0.11, 0.12))
    c = (x0 + x1) / 2
    size = min(0.34, (x1 - x0) * 0.75 / (len(neon[0]) * 0.9))
    q.light(q.oval(c, y(2.10), len(neon[0]) * size * 0.5, 0.34, 0.8), neon[1], 0.35)
    q.fill("#141014", q.box(c - len(neon[0]) * size * 0.42, y(1.88), c + len(neon[0]) * size * 0.42, y(2.02) + size, 0.06), 0.7)
    q.letters(neon[0], c, y(1.95), size, neon[1], thick=0.2, thin=0.15, serif=False)
    card(q, note, x1 - len(note) * 0.065 - 0.2, y(1.17), len(note) * 0.13 + 0.16, 0.24)
    q.fill(WOOD, q.box(c - 0.035, y(0.95), c + 0.035, y(2.55)))
    op.pane(q, x0, y(2.66), x1, y(3.23), seed_x=mid + 2, warm=0.0)
    q.fill("#d29a36", q.box(x0, y(2.66), x1, y(3.23)), 0.72)
    for a in np.arange(x0 + 0.34, x1 - 0.1, 0.34):
        q.fill(IRON, q.box(a, y(2.66), a + 0.025, y(3.23)))
    q.light(q.box(0, y(0.90), q.mw, y(0.95)), "#ffffff", 0.4)
    q.shade(m * (1 - oh.ramp(y(2.55) - q.Y, 0.0, 0.3)), NIGHT, 0.55)
    q.shade(q.box(0, 0, q.mw, y(0.5)) * q.noise(0.3, 0.2), STAIN, 0.5)


def street(w, st, a0, a1, bays, ups, hangs, far_door):
    r = w.r
    bricks(w, st["brick"])
    stonework(r, w.box(a0, a1, BOT, FLOOR))
    r.shade(w.box(a0, a1, FLOOR - 0.04, FLOOR), SOOT, 0.6)
    stonework(r, w.box(a0, a1, CEIL, 3.82))
    r.shade(w.box(a0, a1, CEIL - 0.08, CEIL), SOOT, 0.55)
    for y in (6.95, 7.45):                                               # corbelled courses under the tin
        r.shade(w.box(a0, a1, y - 0.07, y), SOOT, 0.55)
        r.light(w.box(a0, a1, y, y + 0.04), "#ffe0c0", 0.35)
    for a in np.arange(a0 + 0.3, a1, 0.3):
        r.fill("#5a2b22", w.box(a - 0.07, a + 0.07, 7.52, 7.68))
    w.band(7.70, 7.98, "#2c3135")
    r.shade(oh.ramp(r.Y, 7.1 - BOT, 7.7 - BOT) * w.box(a0, a1, 7.0, 7.70), SOOT, 0.45)
    for (mid, hang, life) in zip(ups, *hangs):
        upper(w, st, mid, 4.45, 6.45, 1.18, hang, life, "upstairs window at %d" % round(mid * 10))
        w.drips(((mid - 0.7, 4.3, 0.5), (mid + 0.66, 4.3, 0.35)), a=0.45)
    w.grime(None, 0.35)


def porch_far(w, a0, a1, mid):
    """What the far copy sees of the corner porch: the recess painted flat."""
    r = w.r
    r.fill("#1a2620", w.box(a0, a1, FLOOR, CEIL))
    r.fill(NIGHT, w.box(mid - 0.6, mid + 0.6, FLOOR, 2.5))


def timber(w, st, a0, a1):
    r = w.r
    r.fill(WOOD)
    r.mottle(0.6, 0.8, 0.1)
    r.shade((r.X / 0.16) % 1 < 0.1, NIGHT, 0.45)
    stonework(r, w.box(a0, a1, BOT, FLOOR))
    w.band(2.52, 2.60, "#c49a3a")
    r.shade(w.box(a0, a1, 3.0, CEIL) * oh.ramp(r.Y, 3.0 - BOT, CEIL - BOT), NIGHT, 0.6)
    r.shade(w.box(a0, a1, FLOOR, 0.6) * r.noise(0.2, 0.2), STAIN, 0.6)


def outdoors(s, st, p):
    f = p["south"] = Wall(s, "south", -X, X, BOT, TOP, 468, "street front")
    street(f, st, -X, X, SOUTH_BAYS, SOUTH_UP, (("drape", "blind:0.4", "lace", "sheet:stripes"), ("", "ac", "cat", "lamp")), 4.85)
    for i, (mid, wide) in enumerate(SOUTH_BAYS):
        bay(f, st, mid, wide, "tavern window %d" % (i + 1), (("ON TAP", "#ff9a6a"), ("OPEN", "#9ae6c8"))[i], ("FISH FRY", "HELP WANTED")[i], 0.75 if i else None)
    porch_far(f, CX, X, 4.85)
    e = p["east"] = Wall(s, "east", -Z, Z, BOT, TOP, 390, "side street front")
    street(e, st, -Z, Z, EAST_BAYS, EAST_UP, (("roller:0.5", "lace", "drape"), ("bottles", "", "plant")), 3.85)
    for i, (mid, wide) in enumerate(EAST_BAYS):
        bay(e, st, mid, wide, "side window %d" % (i + 1), (("BEER", "#ffd27a"), ("LIVE MUSIC", "#ff9ab8"))[i], ("POOL", "DARTS")[i], 0.3 if not i else None)
    porch_far(e, CZ, Z, 3.85)

    n = p["north"] = Wall(s, "north", -X, X, BOT, LOW, 390, "alley back")
    r = n.r
    bricks(n, st["back"])
    stonework(r, n.box(-X, X, BOT, FLOOR))
    stonework(r, n.box(-X, X, CEIL, 3.82))
    n.band(7.55, 7.70, STONE)
    for mid, hang, life in zip(NORTH_UP, ("blind:0.7", "card"), ("boxes", "")):
        upper(n, st, mid, 4.55, 6.25, 1.05, hang, life, "back window at %d" % round(mid * 10))
    x = n.x(-3.2)                                                        # the delivery door
    stonework(r, r.box(x - 0.70, 2.31 - BOT, x + 0.70, 2.49 - BOT))
    r.fill("#3a4044", r.box(x - 0.55, FLOOR - BOT, x + 0.55, 2.31 - BOT))
    r.raised(x - 0.55, FLOOR - BOT, x + 0.55, 2.31 - BOT, 0.05)
    for y in (0.5, 1.2, 1.9):
        r.fill(IRON, r.box(x - 0.55, y - BOT, x + 0.55, y + 0.05 - BOT))
        r.fill(RUST, r.box(x - 0.5, y - 0.2 - BOT, x - 0.2, y - BOT), 0.4)
    oh.lantern(n, -2.2, 2.45)
    for i, (a, y) in enumerate(((-0.6, 0), (-0.05, 0), (0.5, 0), (-0.32, 1), (0.22, 1))):     # kegs
        x, b = n.x(a), FLOOR + y * 0.62 - BOT
        r.shade(r.box(x - 0.2, b, x + 0.33, b + 0.56), NIGHT, 0.4)
        r.fill("#aab0b4", r.box(x - 0.25, b, x + 0.25, b + 0.60))
        r.light(r.box(x - 0.17, b, x - 0.08, b + 0.6), "#ffffff", 0.6)
        r.shade(r.box(x + 0.08, b, x + 0.25, b + 0.6), "#46545c", 0.55)
        for q in (0.12, 0.44):
            r.fill("#6d7579", r.box(x - 0.26, b + q, x + 0.26, b + q + 0.045))
    x = n.x(2.6)                                                         # empties in crates
    for i in range(4):
        b = FLOOR + i * 0.27 - BOT
        r.fill(("#7a5a34", "#8c3a30")[i % 2], r.box(x - 0.34, b, x + 0.34, b + 0.24))
        for j in range(6):
            r.fill("#3b6b45", r.box(x - 0.29 + j * 0.105, b + 0.16, x - 0.23 + j * 0.105, b + 0.27))
    x = n.x(4.6)
    r.fill("#3f4a40", r.box(x - 0.4, FLOOR - BOT, x + 0.4, 1.25 - BOT))
    r.fill("#2a2c2e", r.box(x - 0.45, 1.25 - BOT, x + 0.45, 1.38 - BOT))
    n.pipe(-5.6, 0.2, 7.4, "#5a6064", 0.11)
    n.pipe(5.7, 0.2, 7.4, "#5a6064", 0.11)
    r.shade((1 - oh.ramp(r.Y, 0.66, 2.0)) * (0.3 + 0.7 * r.noise(0.5, 0.3)), STAIN, 0.6)
    n.drips(((-4.8, 7.55, 2.0), (-0.9, 3.46, 1.4), (1.2, 7.55, 1.6), (4.1, 7.55, 2.4)), a=0.5)

    w = p["west"] = Wall(s, "west", -Z, Z, BOT, LOW, 320, "blank side")
    r = w.r
    bricks(w, st["back"])
    stonework(r, w.box(-Z, Z, BOT, FLOOR))
    stonework(r, w.box(-Z, Z, CEIL, 3.82))
    w.band(7.55, 7.70, STONE)
    x = w.x(-0.4)                                                        # an old painted notice, nearly gone
    r.fill("#c9b9a0", r.box(x - 2.6, 4.75 - BOT, x + 2.6, 6.45 - BOT), 0.45)
    r.letters("ROOMS", x, 5.55 - BOT, 0.62, "#e8dcc0", thick=0.2, thin=0.12, alpha=0.75)
    r.letters("BY THE WEEK", x, 4.95 - BOT, 0.30, "#e8dcc0", thick=0.2, thin=0.12, alpha=0.65)
    r.shade(w.box(-3.2, 2.4, 4.6, 6.5) * oh.ramp(r.noise(0.3, 0.2), 0.45, 0.8), "#8a5a48", 0.6)
    w.pipe(3.6, 0.2, 7.4, "#5a6064", 0.11)
    oh.meter(w, 2.7, 1.3)
    oh.meter(w, 2.2, 1.3)
    r.shade((1 - oh.ramp(r.Y, 0.66, 2.0)) * (0.3 + 0.7 * r.noise(0.5, 0.3)), STAIN, 0.6)
    w.drips(((-3.5, 7.55, 1.6), (0.8, 7.55, 1.0), (3.6, 7.55, 2.6)), a=0.5)

    # the corner porch's two walls
    d = p["porchdoor"] = Wall(s, "east", CZ, Z, BOT, CEIL, 100, "porch door wall")
    timber(d, st, CZ, Z)
    d.doorway(3.85, 1.35, FLOOR, 2.51, dict(trim="#c49a3a"), "tavern doorway", hall="#6a4a30")
    q = d.cut(3.85 - 0.72, 3.85 + 0.72, 2.66, 3.22, "over the door")
    q.fill(IRON)
    op.pane(q, 0.06, 0.06, q.mw - 0.06, q.mh - 0.06, seed_x=1.0)
    q.fill("#d29a36", q.box(0.06, 0.06, q.mw - 0.06, q.mh - 0.06), 0.75)
    q.letters("WELCOME", q.mw / 2, 0.17, 0.18, "#3a1c10", thick=0.2, thin=0.14, serif=False)
    pw = p["porchwin"] = Wall(s, "south", CX, X, BOT, CEIL, 100, "porch window wall")
    timber(pw, st, CX, X)
    q = pw.cut(4.85 - 0.75, 4.85 + 0.75, 0.95, 2.65, "porch window")
    q.fill("#c49a3a")
    op.pane(q, 0.10, 0.10, q.mw - 0.10, q.mh - 0.10, seed_x=4.0, warm=0.5)
    q.fill("#f3ecd6", q.box(0.3, 0.3, 1.2, 1.1))
    for i, t in enumerate(("TUESDAY", "TRIVIA", "8 PM")):
        q.letters(t, 0.75, 0.85 - i * 0.22, 0.13, "#8c2f26", thick=0.22, thin=0.15, serif=False)
    q.fill("#c49a3a", q.box(q.mw / 2 - 0.02, 0.1, q.mw / 2 + 0.02, 0.2))

    r = p["roof"] = s.place(120, 100, 11.32, 9.32, name="roof")
    op.tar(r)
    r = p["parapet"] = s.place(180, 16, 11.32, 0.78, name="parapet from the roof")
    r.fill("#7a4438")
    r.shade((r.Y / 0.12) % 1 < 0.18, SOOT, 0.5)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.4), SOOT, 0.5)
    r = p["cornice"] = s.place(360, 18, 12.5, 0.36, name="tin cornice")
    r.fill("#3a4248")
    for x in np.arange(0.1, 12.4, 0.3):
        r.fill("#57626a", r.oval(x + 0.08, 0.16, 0.09, 0.08))
        r.shade(r.box(x + 0.2, 0.06, x + 0.23, 0.27), NIGHT, 0.6)
    r.light(r.box(0, 0.29, r.mw, 0.36), "#cfe0e8", 0.35)
    r.shade(r.box(0, 0, r.mw, 0.05), NIGHT, 0.6)
    r = p["pediment"] = s.place(96, 24, 2.9, 0.65, name="corner pediment")
    op.brick(r, st["brick"])
    r.fill(STONE, r.oval(1.45, 0.32, 0.30, 0.26))
    r.fill("#8d4336", r.oval(1.45, 0.32, 0.17, 0.14))
    r = p["chimney"] = s.place(32, 72, 0.95, 2.48, name="chimney")
    op.brick(r, st["back"])
    r.shade(oh.ramp(r.Y, 1.6, 2.48), NIGHT, 0.55)
    r = p["awning"] = s.place(96, 44, 2.9, 1.30, name="awning")
    r.fill("#7a2a26")
    r.fill("#e3d3b0", r.box(0, 0, r.mw, r.mh) * ((r.X / 0.48) % 1 < 0.36))
    r.shade((r.X / 0.96) % 1 < 0.06, NIGHT, 0.3)
    r.shade(r.noise(0.5, 0.5) ** 2, STAIN, 0.45)
    r = p["valance"] = s.place(96, 10, 2.9, 0.24, name="awning edge")
    r.fill("#7a2a26")
    r.fill("#e3d3b0", ((r.X / 0.29) % 1 < 0.5) * (r.Y > 0.06 * np.abs(np.sin(r.X * 10.8))))
    r.light(r.box(0, 0.20, r.mw, 0.24), "#ffffff", 0.3)
    r = p["sign"] = s.place(28, 72, 0.84, 2.40, name="blade sign")
    r.fill("#1d3b2f")
    r.fill("#c49a3a", r.box(0.05, 0.08, 0.79, 2.32))
    r.fill("#ffe6a6", r.box(0.10, 0.14, 0.74, 2.26))
    r.shade(r.noise(0.3, 0.6) ** 2, STAIN, 0.3)


def indoorpane(w, mid, wide, sill, head, name):
    q = w.cut(mid - wide / 2 - 0.09, mid + wide / 2 + 0.09, sill - 0.09, head + 0.09, name)
    x0, y0, x1, y1 = 0.09, 0.09, q.mw - 0.09, q.mh - 0.09
    q.fill(WOOD)
    m = q.box(x0, y0, x1, y1)
    q.fill("#b9ced2", m)
    q.fill("#8c6a5a", q.box(x0, y0, x1, y0 + 0.55) * (0.75 + 0.25 * q.noise(0.3, 0.2)))
    q.fill("#66656a", q.box(x0, y0, x1, y0 + 0.28))
    q.fill(WOOD, q.box((x0 + x1) / 2 - 0.03, y0, (x0 + x1) / 2 + 0.03, y1))


def bar_wall(w, a0, a1):
    r = w.r
    r.fill("#b89a68")
    r.mottle(1.2, 1.0, 0.12)
    m = w.box(a0, a1, FLOOR, 1.25)
    r.fill("#4a2c1c", m)
    r.shade(m * ((r.X / 0.22) % 1 < 0.1), NIGHT, 0.6)
    w.band(1.25, 1.33, "#6a4428")
    r.shade(oh.ramp(r.Y, r.mh - 0.9, r.mh), "#4a3418", 0.6)
    r.shade(w.box(a0, a1, FLOOR, 0.3), NIGHT, 0.5)


def framed(r, x, y, wide, high, field):
    r.shade(r.box(x - wide / 2 + 0.03, y - high / 2 - 0.04, x + wide / 2 + 0.03, y + high / 2 - 0.04), NIGHT, 0.4)
    r.fill("#3c2616", r.box(x - wide / 2, y - high / 2, x + wide / 2, y + high / 2))
    r.fill(field, r.box(x - wide / 2 + 0.05, y - high / 2 + 0.05, x + wide / 2 - 0.05, y + high / 2 - 0.05))


def indoors(s, st, p):
    y = lambda h: h - FLOOR
    w = p["insouth"] = Wall(s, "north", -IX, CX - 0.34, FLOOR, CEIL, 340, "front wall indoors")
    bar_wall(w, -IX, CX)
    for i, (mid, wide) in enumerate(SOUTH_BAYS):
        indoorpane(w, mid, wide, 0.95, 2.55, "bar window %d" % (i + 1))
    w = p["ineast"] = Wall(s, "west", -IZ, CZ - 0.34, FLOOR, CEIL, 260, "side wall indoors")
    bar_wall(w, -IZ, CZ)
    for i, (mid, wide) in enumerate(EAST_BAYS):
        indoorpane(w, mid, wide, 0.95, 2.55, "bar side window %d" % (i + 1))
    w = p["inwest"] = Wall(s, "east", -IZ, IZ, FLOOR, CEIL, 340, "far wall indoors")
    bar_wall(w, -IZ, IZ)
    r = w.r
    x = w.x(1.8)                                                         # the dartboard
    r.fill("#3c2616", r.box(x - 0.55, y(1.20), x + 0.55, y(2.30)))
    r.fill("#1d1a18", r.oval(x, y(1.75), 0.40, 0.40))
    for a, c in ((0.32, "#a8472f"), (0.26, "#e8e0c8"), (0.17, "#2f6a40"), (0.11, "#e8e0c8"), (0.04, "#a8472f")):
        r.fill(c, r.oval(x, y(1.75), a, a))
    for i, z in enumerate((-3.4, -1.9, 3.4)):
        framed(r, w.x(z), y(1.95 + 0.12 * (i % 2)), 0.62, 0.48, ("#8fa0a8", "#c9a14e", "#7c8a58")[i])
    x = w.x(-0.2)                                                        # the jukebox nobody can fix
    r.fill("#7a3a24", r.box(x - 0.45, 0, x + 0.45, 1.10))
    r.fill("#7a3a24", r.oval(x, 1.10, 0.45, 0.35))
    r.fill("#f2c96a", r.oval(x, 1.10, 0.34, 0.25))
    r.fill("#2a2624", r.box(x - 0.30, 0.20, x + 0.30, 0.75))
    for i in range(5):
        r.fill("#c49a3a", r.box(x - 0.24 + i * 0.11, 0.25, x - 0.20 + i * 0.11, 0.70))

    w = p["innorth"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 440, "back bar wall")
    bar_wall(w, -IX, IX)
    r = w.r
    a, b = w.span(-4.1, 1.7)
    r.fill("#3a2214", r.box(a - 0.1, y(1.16), b + 0.1, y(2.75)))
    r.fill("#8a9ea0", r.box(a + 0.1, y(1.22), b - 0.1, y(2.60)))              # the mirror
    r.light(r.line(a + 1.0, y(1.25), a + 1.7, y(2.6), 0.35) , "#ffffff", 0.25)
    r.light(r.line(a + 3.9, y(1.25), a + 4.6, y(2.6), 0.18), "#ffffff", 0.2)
    for row, base in enumerate((1.16, 1.64, 2.14)):
        x, i = a + 0.16, row * 2
        while x < b - 0.2:
            c = ("#3b6b45", "#8a5a24", "#3b6b45", "#c9d4cc", "#8a2f26", "#d8a02e")[i % 6]
            h = 0.27 + 0.05 * (i % 3)
            r.fill(c, r.box(x, y(base), x + 0.11, y(base) + h * 0.68))
            r.fill(c, r.box(x + 0.035, y(base) + h * 0.68, x + 0.075, y(base) + h))
            r.fill("#e8dfc4", r.box(x + 0.015, y(base) + 0.06, x + 0.095, y(base) + 0.13))
            x += 0.19 + 0.04 * (i % 2)
            i += 1
    r.fill("#c49a3a", r.box(a - 0.1, y(2.72), b + 0.1, y(2.80)))
    x = w.x(3.6)
    r.fill("#26332e", r.box(x - 0.75, y(1.35), x + 0.75, y(2.55)))
    r.raised(x - 0.75, y(1.35), x + 0.75, y(2.55), 0.05, lit="#8a6a44")
    for i, t in enumerate(("DRAUGHT 2", "BOTTLE 3", "FISH FRY 6", "PEANUTS 1")):
        r.letters(t, x, y(2.28 - i * 0.26), 0.13, "#f0e6c8", thick=0.2, thin=0.14, serif=False)
    x = w.x(-3.2)                                                        # the delivery door, from inside
    r.fill("#4a4e52", r.box(x - 0.55, 0, x + 0.55, y(2.31)))
    r.raised(x - 0.55, 0, x + 0.55, y(2.31), 0.05)

    d = p["indoor"] = Wall(s, "west", CZ - 0.34, IZ, FLOOR, CEIL, 72, "door wall indoors")
    bar_wall(d, CZ - 0.34, IZ)
    d.r.fill("#6a4428", d.box(3.175 - 0.08, 4.525 + 0.08, FLOOR, 2.60))
    pw = p["inporch"] = Wall(s, "north", CX - 0.34, IX, FLOOR, CEIL, 80, "porch wall indoors")
    bar_wall(pw, CX - 0.34, IX)
    indoorpane(pw, 4.85, 1.30, 1.05, 2.55, "porch window indoors")

    r = p["floor"] = s.place(226, 186, 11.32, 9.32, name="floor")
    op.brick(r, "#76543a", course=0.16, length=1.6)
    r.shade(r.noise(1.0, 0.8) ** 2, NIGHT, 0.5)
    r.shade(r.box(1.0, 5.0, 7.5, 6.6, 0.35) * r.noise(0.3, 0.3), "#3a2416", 0.6)     # where they lean on the bar
    r.shade(r.oval(9.6, 0.9, 1.1, 1.0, 0.7), STAIN, 0.55)
    r = p["ceiling"] = s.place(114, 94, 11.32, 9.32, name="pressed tin ceiling")
    r.fill("#b7ab8a")
    r.shade(np.maximum((r.X / 0.6) % 1 < 0.08, (r.Y / 0.6) % 1 < 0.08), "#6a5a38", 0.6)
    r.light(np.maximum(np.abs((r.X / 0.6) % 1 - 0.5), np.abs((r.Y / 0.6) % 1 - 0.5)) < 0.2, "#ffffff", 0.18)
    r.shade(r.noise(1.5, 1.5) ** 2, "#6a4a18", 0.5)


def fittings(s, st, p):
    r = p["bar"] = s.place(200, 36, 6.0, 1.08, name="bar front")
    r.fill("#4a2c1c")
    r.mottle(0.8, 0.3, 0.12)
    for x in np.arange(0.1, 5.4, 0.98):
        r.raised(x, 0.20, x + 0.82, 0.90, 0.055, lit="#b88a5a", sunk=True)
    r.fill("#c49a3a", r.box(0, 0.13, r.mw, 0.19))
    r.light(r.box(0, 1.00, r.mw, 1.08), "#ffd9a0", 0.35)
    r.shade(r.box(0, 0, r.mw, 0.10), NIGHT, 0.6)
    r = p["bartop"] = s.place(200, 28, 6.15, 0.88, name="bar top")
    r.fill("#5a3420")
    r.mottle(1.5, 0.2, 0.18)
    for x, c in ((0.6, "#d8a02e"), (1.9, "#d8a02e"), (4.3, "#c9d4cc"), (5.2, "#d8a02e")):
        r.fill("#e8dcb8", r.box(x - 0.09, 0.45, x + 0.09, 0.66))
        r.fill(c, r.oval(x, 0.55, 0.06, 0.06))
    r.fill("#c9a066", r.oval(3.2, 0.5, 0.17, 0.17))                       # a bowl of peanuts
    r.fill("#8a5a30", r.oval(3.2, 0.5, 0.11, 0.11) * (r.noise(0.05, 0.05) > 0.4))
    r.light(r.box(0, 0.80, r.mw, 0.83), "#ffffff", 0.2)
    r = p["timberwood"] = s.place(48, 36, 1.35, 1.0, name="booth wood")
    r.fill("#4a2c1c")
    r.mottle(0.3, 0.5, 0.15)
    r.shade((r.X / 0.27) % 1 < 0.08, NIGHT, 0.55)
    r = p["cushion"] = s.place(36, 36, 1.05, 1.0, name="booth leather")
    r.fill("#6e2624")
    r.mottle(0.2, 0.2, 0.14)
    r.shade((r.X / 0.21) % 1 < 0.09, NIGHT, 0.5)
    r.fill("#4a2c1c", r.box(0, 0.86, r.mw, 1.0))
    r = p["tabletop"] = s.place(44, 28, 1.35, 0.85, name="booth table")
    r.fill("#6a4428")
    r.mottle(0.6, 0.15, 0.18)
    for x, y in ((0.35, 0.3), (0.9, 0.55), (1.05, 0.25)):
        r.fill("#c9b48a", r.box(x - 0.08, y - 0.08, x + 0.08, y + 0.08, 0.03))     # beer mats and what stands on them
        r.fill("#7a4a14", r.oval(x + 0.01, y, 0.045, 0.045))
    r = p["tap"] = s.place(10, 30, 0.14, 0.48, name="beer tap")
    r.fill("#c49a3a")
    r.light(r.box(0.02, 0, 0.05, 0.48), "#ffffff", 0.7)
    r.fill("#ebe5d5", r.box(0, 0.28, 0.14, 0.40))
    p.update(oh.swatches(s, dict(stone=STONE, iron=IRON, brass="#c49a3a", bronze="#2c3135", tar="#424649", soffit="#5a4a3a",
                                 wood=WOOD, lamp="#ffe6a6")))


def paint(st, png):
    s = Sheet(1024, 1280, ss=3, seed=st["seed"])
    p = {}
    outdoors(s, st, p)
    indoors(s, st, p)
    fittings(s, st, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def walls(k, p, far):
    hole = lambda mid: [] if far else [(mid, 2.30, BOT, CEIL)]
    p["south"].holed(k, Z, hole(4.85))
    p["east"].holed(k, X, hole(3.85))
    p["north"].flat(k, -Z, -X, X, BOT, LOW)
    p["west"].flat(k, -X, -Z, Z, BOT, LOW)
    k.up(-IX, IX, -IZ, IZ, ROOF, p["roof"].uv())


def crown(k, p, far):
    co = p["cornice"]
    end = co.uv(0, 0, 0.48, 0.36)
    k.box(-6.25, 6.25, 7.92, 8.28, 4.98, 5.46, co.uv(), "SU" if far else "SNEWUD", uvs={"E": end, "W": end})
    k.box(5.98, 6.46, 7.92, 8.28, -5.25, 4.98, co.uv(), "EU" if far else "EWNUD", uvs={"N": end})
    pd, st_ = p["pediment"], p["stone"].uv()
    side = pd.uv(0, 0, 0.45, 0.65)
    k.box(3.20, 6.10, 8.28, 8.80, 4.64, 5.06, pd.uv(), "SE" if far else "SNEW", uvs={"E": side, "W": side})
    k.box(5.64, 6.06, 8.28, 8.80, 2.20, 4.64, pd.uv(0, 0, 2.44, 0.65), "E" if far else "EWN", uvs={"N": side})
    k.box(3.10, 6.20, 8.80, 8.96, 4.58, 5.18, st_, "SEU" if far else "SNEWUD")
    k.box(5.58, 6.18, 8.80, 8.96, 2.10, 4.58, st_, "EU" if far else "EWNUD")
    ch = p["chimney"].uv()
    k.box(-5.575, -4.625, ROOF, 9.85, -2.275, -1.325, ch, "NSEW")
    k.box(-5.64, -4.56, 9.85, 9.98, -2.34, -1.26, st_, "SEU" if far else "NSEWUD")


def column(k, p):
    iron = p["iron"].uv()
    cx, cz = 5.76, 4.76
    ring = [(cx + 0.14 * np.cos(i * np.pi / 3), cz - 0.14 * np.sin(i * np.pi / 3)) for i in range(7)]
    for (ax, az), (bx, bz) in zip(ring, ring[1:]):
        k.quad([(ax, 0.70, az), (bx, 0.70, bz), (bx, 3.25, bz), (ax, 3.25, az)], iron)
    k.box(cx - 0.21, cx + 0.21, FLOOR, 0.70, cz - 0.21, cz + 0.21, iron, "NSEWU")
    k.box(cx - 0.22, cx + 0.22, 3.25, CEIL, cz - 0.22, cz + 0.22, iron, "NSEWD")


def awning(k, p, way, mid, wide, at):
    """A sloped canvas: top, underside, its hanging edge and the two ends."""
    a, b = mid - wide / 2 - 0.10, mid + wide / 2 + 0.10
    out = at + 1.15
    top, val = p["awning"].uv(), p["valance"].uv()
    if way == "south":
        P = lambda u, y, q: (u, y, q)
        lo, hi = a, b
    else:
        P = lambda u, y, q: (q, y, u)
        lo, hi = b, a
    k.quad([P(lo, 2.56, out), P(hi, 2.56, out), P(hi, 3.34, at), P(lo, 3.34, at)], top)
    k.quad([P(hi, 2.54, out), P(lo, 2.54, out), P(lo, 3.30, at), P(hi, 3.30, at)], top)
    k.quad([P(lo, 2.34, out), P(hi, 2.34, out), P(hi, 2.56, out), P(lo, 2.56, out)], val)
    k.quad([P(hi, 2.34, out - 0.01), P(lo, 2.34, out - 0.01), P(lo, 2.56, out - 0.01), P(hi, 2.56, out - 0.01)], val)
    iron = p["iron"].uv()
    for u in (a + 0.03, b - 0.03):                                       # the arms that hold it
        k.quad([P(u, 2.52, at), P(u, 2.52, out), P(u, 2.57, out), P(u, 2.57, at)], iron)
        k.quad([P(u, 2.52, out), P(u, 2.52, at), P(u, 2.57, at), P(u, 2.57, out)], iron)


def outside(k, p, far):
    walls(k, p, far)
    crown(k, p, far)
    if far:
        return
    stone, par = p["stone"].uv(), p["parapet"]
    p["porchdoor"].holed(k, CX, [(3.85, 1.35, FLOOR, 2.51)])
    p["porchwin"].flat(k, CZ, CX, X, BOT, CEIL)
    k.up(CX, X, CZ, Z, FLOOR, stone)
    k.south(CX, X, BOT, FLOOR, Z, stone)
    k.east(CZ, Z, BOT, FLOOR, X, stone)
    k.down(CX, X, CZ, Z, CEIL, p["soffit"].uv())
    oh.jambs(k, p["brass"].uv(), "east", 3.175, 4.525, FLOOR, 2.51, CX, 0.34)
    column(k, p)
    for mid, wide in SOUTH_BAYS:
        awning(k, p, "south", mid, wide, Z)
    for mid, wide in EAST_BAYS:
        awning(k, p, "east", mid, wide, X)
    # sills and hoods: what throws a shadow
    for x in SOUTH_UP:
        k.box(x - 0.71, x + 0.71, 4.31, 4.45, Z, Z + 0.12, stone, "SEWUD")
        k.box(x - 0.74, x + 0.74, 6.45, 6.70, Z, Z + 0.09, stone, "SEWUD")
    for z in EAST_UP:
        k.box(X, X + 0.12, 4.31, 4.45, z - 0.71, z + 0.71, stone, "ENSUD")
        k.box(X, X + 0.09, 6.45, 6.70, z - 0.74, z + 0.74, stone, "ENSUD")
    for x in NORTH_UP:
        k.box(x - 0.65, x + 0.65, 4.41, 4.55, -Z - 0.12, -Z, stone, "NEWUD")
    tin = p["bronze"].uv()
    for i in range(5):                                                   # every other bracket stands out, the rest are paint
        x = -4.8 + 2.4 * i
        k.box(x - 0.07, x + 0.07, 7.62, 7.92, Z, Z + 0.27, tin, "SEW")
    for i in range(4):
        z = -3.6 + 2.4 * i
        k.box(X, X + 0.27, 7.62, 7.92, z - 0.07, z + 0.07, tin, "ENS")
    k.east(-IZ, IZ, ROOF, LOW, -IX, par.uv(0, 0, 9.32, 0.4))
    k.west(-IZ, IZ, ROOF, TOP, IX, par.uv(0, 0, 9.32, 0.78))
    k.south(-IX, IX, ROOF, LOW, -IZ, par.uv(0, 0, 11.32, 0.4))
    k.north(-IX, IX, ROOF, TOP, IZ, par.uv())
    k.up(-X, X, IZ, Z, TOP, stone)
    k.up(IX, X, -Z, IZ, TOP, stone)
    k.up(-X, IX, -Z, -IZ, LOW, stone)
    k.up(-X, -IX, -IZ, IZ, LOW, stone)
    k.north(IX, X, LOW, TOP, -Z, stone)                                  # where the front parapet stands above the back
    k.west(IZ, Z, LOW, TOP, -X, stone)
    # the blade sign
    sg, br, iron = p["sign"].uv(), p["brass"].uv(), p["iron"].uv()
    k.box(6.48, 6.76, 4.35, 6.75, 5.20, 6.04, p["wood"].uv(), "SN")
    k.east(5.20, 6.04, 4.35, 6.75, 6.76, sg, role="lamp_sign")
    k.west(5.20, 6.04, 4.35, 6.75, 6.48, sg, role="lamp_sign")
    for y in (4.24, 6.74):
        k.box(6.45, 6.79, y, y + 0.12, 5.17, 6.07, br, "NSEWUD")
    for y in (4.65, 6.45):
        q = [(5.9, y - 0.04, 4.9), (6.56, y - 0.04, 5.56), (6.56, y + 0.04, 5.56), (5.9, y + 0.04, 4.9)]
        k.quad(q, iron)
        k.quad([q[1], q[0], q[3], q[2]], iron)


def inside(k, p):
    k.start_inside()
    fl, ce = p["floor"], p["ceiling"]
    k.up(-IX, CX - 0.34, -IZ, IZ, FLOOR + 0.012, fl.uv(0, 0, CX - 0.34 + IX, 9.32), vs=(0.33, 0.66), us=(0.5,))
    k.up(CX - 0.34, IX, -IZ, CZ - 0.34, FLOOR + 0.012, fl.uv(9.02, 2.30, 11.32, 9.32), vs=(0.5,))
    k.down(-IX, CX - 0.34, -IZ, IZ, CEIL - 0.01, ce.uv(0, 0, CX - 0.34 + IX, 9.32))
    k.down(CX - 0.34, IX, -IZ, CZ - 0.34, CEIL - 0.01, ce.uv(9.02, 0, 11.32, 7.02))
    k.up(CX - 0.34, CX, 3.175, 4.525, FLOOR + 0.006, p["stone"].uv())
    p["insouth"].flat(k, IZ, -IX, CX - 0.34, FLOOR, CEIL)
    p["ineast"].flat(k, IX, -IZ, CZ - 0.34, FLOOR, CEIL)
    p["inwest"].flat(k, -IX, -IZ, IZ, FLOOR, CEIL)
    p["innorth"].flat(k, -IZ, -IX, IX, FLOOR, CEIL)
    p["indoor"].holed(k, CX - 0.34, [(3.85, 1.35, FLOOR, 2.51)])
    p["inporch"].flat(k, CZ - 0.34, CX - 0.34, IX, FLOOR, CEIL)
    bar, wood, brass = p["bar"], p["timberwood"].uv(), p["brass"].uv()
    end = bar.uv(0, 0, 0.72, 1.08)
    k.box(-4.20, 1.80, FLOOR, FLOOR + 1.08, -2.56, -1.84, bar.uv(), "NSEW", uvs={"N": wood, "E": end, "W": end})
    k.box(-4.275, 1.875, FLOOR + 1.07, FLOOR + 1.15, -2.58, -1.70, p["iron"].uv(), "NSEWU", uvs={"U": p["bartop"].uv()})
    k.box(-4.46, -3.74, FLOOR, FLOOR + 1.08, -1.84, 0.40, bar.uv(0, 0, 2.24, 1.08), "SEW", uvs={"S": end})
    k.box(-4.46, -3.74, FLOOR + 1.08, FLOOR + 1.09, -1.70, 0.40, wood, "U")
    k.box(-4.10, 1.70, FLOOR, FLOOR + 1.00, -IZ, -4.02, wood, "SEWU")
    for y in (1.61, 2.11):
        k.box(-4.00, 1.60, y - 0.03, y + 0.03, -IZ, -4.44, brass, "SUD")
    for x in (-2.6, -1.2, 0.2):
        k.box(x - 0.07, x + 0.07, FLOOR + 1.15, FLOOR + 1.62, -2.25, -2.11, p["tap"].uv(), "NSEWU")
    cush = p["cushion"].uv()
    for x in BOOTHS:
        k.box(x - 0.675, x + 0.675, FLOOR + 0.68, FLOOR + 0.76, 3.225, 4.075, wood, "NSU", uvs={"U": p["tabletop"].uv()})
        k.box(x - 0.45, x + 0.45, FLOOR, FLOOR + 0.68, 3.55, 3.75, wood, "NSEW")
        for side in (-0.98, 0.98):
            a = x + side
            facing = "E" if side < 0 else "W"
            k.box(a - 0.24, a + 0.24, FLOOR, FLOOR + 0.96, 3.125, 4.175, wood, "NSEWU", uvs={facing: cush})
    lamp = p["lamp"].uv()
    for x, z in ((-2.0, -1.0), (1.6, 1.2)):    # shaded lamps on their flexes
        k.box(x - 0.22, x + 0.22, 2.80, 2.96, z - 0.22, z + 0.22, p["wood"].uv(), "NSEWUD", uvs={"D": lamp})
        k.south(x - 0.012, x + 0.012, 2.96, CEIL - 0.01, z, p["iron"].uv())


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, far)
    if not far:
        inside(k, p)
    oh.bake(k, strength=0.25 if far else 0.5, inset=1.2 if far else 0.7,
            inside=None if far else lambda q: 1.06 if abs(q[0]) < IX + 0.005 and abs(q[2]) < IZ + 0.005 and 0.0 < q[1] < CEIL + 0.001 else None)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_corner_tavern", STYLES, paint, model, "The painted corner tavern. The blade sign's faces are a surface of their own, `lamp_sign`.")
