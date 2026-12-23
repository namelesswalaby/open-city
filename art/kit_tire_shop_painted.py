"""The painted tire shop: today's `kit_tire_shop` (24 x 18 m, two drive-in bays and a counter room) drawn the painted
way. Somebody patches flats here: prices lettered on the block, used tires stacked out front and back, a pegboard of
irons, a coffee pot behind the counter and a calendar nobody has turned.

Same bays, doors, counter, chairs, racks, lift posts, floor and solid shape as today's model, which is not changed. The
long sign band over the bays is left blank. Block, stripes, windows, signs and stacked tires are paint. It has a far copy.

This script also draws the muffler shop (art/kit_muffler_shop_painted.py): the same kind of building, its own facts.

Run with:  python3 art/build.py kit_tire_shop_painted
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
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin

np = op.np
BOT, FLOOR, T = -0.45, 0.08, 0.30
RUBBER, CONCRETE = "#222426", "#8e8d87"


# ------------------------------------------------------------------ small things painted
def tyre(r, x, y, rad, rim=True):
    """A tire seen face on."""
    r.fill(RUBBER, r.oval(x, y, rad, rad))
    r.light(r.oval(x - rad * 0.08, y + rad * 0.08, rad * 0.86, rad * 0.86), "#7a8088", 0.25)
    r.fill(RUBBER, r.oval(x, y, rad * 0.70, rad * 0.70))
    r.fill("#adb3b8" if rim else "#0c0d0e", r.oval(x, y, rad * 0.50, rad * 0.50))
    if rim:
        r.fill("#565d64", r.oval(x, y, rad * 0.16, rad * 0.16))


def stack(r, x, base, n, wide=0.85, high=0.25):
    """Tires lying flat on each other, seen from the side."""
    r.shade(r.box(x - wide / 2 + 0.12, base, x + wide / 2 + 0.18, base + n * high), NIGHT, 0.4)
    for i in range(n):
        a, b = x + 0.04 * ((i * 7) % 3 - 1), base + i * high
        r.fill(RUBBER, r.box(a - wide / 2, b, a + wide / 2, b + high * 0.92, 0.09))
        r.light(r.box(a - wide / 2 + 0.06, b + high * 0.66, a + wide / 2 - 0.06, b + high * 0.84), "#8a929a", 0.3)
        r.shade((np.abs((r.X / 0.07) % 1 - 0.5) < 0.18) * r.box(a - wide / 2 + 0.04, b + 0.03, a + wide / 2 - 0.04, b + high * 0.6), NIGHT, 0.6)


def drum(r, x, base, colour):
    r.fill(colour, r.box(x - 0.30, base, x + 0.30, base + 0.90))
    r.light(r.box(x - 0.20, base, x - 0.11, base + 0.90), "#ffffff", 0.35)
    r.shade(r.box(x + 0.10, base, x + 0.30, base + 0.90), NIGHT, 0.4)
    for y in (0.28, 0.60, 0.87):
        r.shade(r.box(x - 0.31, base + y, x + 0.31, base + y + 0.04), NIGHT, 0.45)
    r.fill(RUST, r.box(x - 0.3, base, x + 0.3, base + 0.18) * r.noise(0.1, 0.1), 0.7)


def board(r, x, y, wide, lines, paper, ink, size=0.24):
    """A hand-lettered board screwed to the wall. y: its top."""
    high = len(lines) * size * 1.55 + 0.20
    r.shade(r.box(x - wide / 2 + 0.05, y - high - 0.07, x + wide / 2 + 0.05, y - 0.07), NIGHT, 0.4)
    r.fill(paper, r.box(x - wide / 2, y - high, x + wide / 2, y))
    r.raised(x - wide / 2, y - high, x + wide / 2, y, 0.035)
    for i, t in enumerate(lines):
        s = min(size, wide * 0.88 / max(1.0, len(t) * 0.86))
        r.letters(t, x, y - 0.14 - i * size * 1.55 - s, s, ink, thick=0.2, thin=0.15, serif=False)
    r.shade(r.box(x - wide / 2, y - high, x + wide / 2, y) * r.noise(0.25, 0.4) ** 2, STAIN, 0.4)


def masonry(w, c):
    if c["wall"] == "block":
        op.brick(w.r, c["colour"], course=0.22, length=0.46)
    else:
        op.brick(w.r, c["colour"])


def window(w, mid, wide, sill, head, name, show="", note=""):
    """A front window in an aluminium frame, with what stands behind it."""
    q = w.cut(mid - wide / 2 - 0.07, mid + wide / 2 + 0.07, sill - 0.08, head + 0.07, name)
    x0, y0, x1, y1 = 0.07, 0.08, q.mw - 0.07, q.mh - 0.07
    q.fill("#b4bbc0")
    op.pane(q, x0, y0, x1, y1, seed_x=mid, warm=0.35)
    m = q.box(x0, y0, x1, y1)
    if show == "tires":
        for i in range(max(1, int((x1 - x0) / 0.66))):
            tyre(q, x0 + 0.36 + i * 0.68, y0 + 0.34, 0.31)
    elif show == "pipes":                                             # mufflers on their shelves, pipes through
        for h in (0.12, 0.62):
            q.fill("#3c4247", q.box(x0, y0 + h - 0.05, x1, y0 + h) * m)
            for i in range(max(1, round((x1 - x0) / 0.95))):
                a = x0 + 0.1 + i * 0.95
                q.fill("#8b9299", q.box(a, y0 + h + 0.10, a + 0.9, y0 + h + 0.17) * m)
                q.fill("#c3cacf", q.box(a + 0.17, y0 + h, a + 0.73, y0 + h + 0.28, 0.11) * m)
                q.shade(q.box(a + 0.2, y0 + h + 0.03, a + 0.7, y0 + h + 0.10) * m, NIGHT, 0.35)
    if note:
        card(q, note, (x0 + x1) / 2, y1 - 0.34, min(x1 - x0 - 0.1, len(note) * 0.15 + 0.2), 0.30)
    if x1 - x0 > 1.8:
        q.fill("#b4bbc0", q.box((x0 + x1) / 2 - 0.03, y0, (x0 + x1) / 2 + 0.03, y1))
    q.shade(m * (1 - oh.ramp(y1 - q.Y, 0.0, 0.3)), NIGHT, 0.55)
    w.r.light(w.box(mid - wide / 2 - 0.12, mid + wide / 2 + 0.12, sill - 0.14, sill - 0.08), "#ffffff", 0.45)
    w.drips(((mid - wide / 2, sill - 0.15, 0.6), (mid + wide / 2, sill - 0.15, 0.45)), a=0.4)


def inwindow(w, mid, wide, sill, head, name):
    q = w.cut(mid - wide / 2 - 0.07, mid + wide / 2 + 0.07, sill - 0.07, head + 0.07, name)
    x0, y0, x1, y1 = 0.07, 0.07, q.mw - 0.07, q.mh - 0.07
    q.fill("#8d959b")
    q.fill("#b9ced2", q.box(x0, y0, x1, y1))
    q.fill("#7f8a76", q.box(x0, y0, x1, y0 + (y1 - y0) * 0.35) * (0.75 + 0.25 * q.noise(0.3, 0.2)))
    q.fill("#66656a", q.box(x0, y0, x1, y0 + (y1 - y0) * 0.18))
    q.light(q.line(x0 + 0.3, y0, x0 + 0.9, y1, 0.18), "#ffffff", 0.25)
    for a in np.arange(x0 + 1.2, x1 - 0.3, 1.2):
        q.fill("#8d959b", q.box(a, y0, a + 0.05, y1))


def shut(w, mid, wide, high, colour, roll=False):
    """A door that stays shut."""
    r, x = w.r, w.x(mid)
    y = lambda h: h - w.y0
    r.fill("#cfc8b8", r.box(x - wide / 2 - 0.1, y(FLOOR), x + wide / 2 + 0.1, y(FLOOR + high + 0.12)))
    r.fill(colour, r.box(x - wide / 2, y(FLOOR), x + wide / 2, y(FLOOR + high)))
    if roll:
        for h in np.arange(0.4, high, 0.4):
            r.shade(r.box(x - wide / 2, y(FLOOR + h), x + wide / 2, y(FLOOR + h + 0.035)), NIGHT, 0.55)
            r.light(r.box(x - wide / 2, y(FLOOR + h - 0.04), x + wide / 2, y(FLOOR + h)), "#ffffff", 0.3)
    else:
        r.raised(x - wide / 2, y(FLOOR), x + wide / 2, y(FLOOR + high), 0.05)
        r.fill("#1d1f21", r.box(x + wide * 0.3, y(1.05), x + wide * 0.3 + 0.07, y(1.22)))
    r.fill(RUST, r.box(x - wide / 2, y(FLOOR), x + wide / 2, y(0.4)) * r.noise(0.2, 0.15), 0.6)


def bayinside(w, c, mid):
    """What the far copy sees in an open bay (cut away from the near one)."""
    r = w.r
    r.fill("#2a2c2e", w.box(mid - c["bw"] / 2, mid + c["bw"] / 2, FLOOR, FLOOR + c["bh"]))
    for s in (-1, 1):
        r.fill(c["accent"], w.box(mid + s * 1.3 - 0.1, mid + s * 1.3 + 0.1, FLOOR, FLOOR + 2.8), 0.5)


# ------------------------------------------------------------------ the outside
def outdoors(s, c, p):
    X, Z, top = c["X"], c["Z"], c["parapet"]
    f = p["front"] = Wall(s, "south", -X, X, BOT, top, 624, "front")
    r = f.r
    masonry(f, c)
    r.fill(CONCRETE, f.box(-X, X, BOT, FLOOR))
    r.mottle(0.6, 0.4, 0.05)
    for y, h, col in c["stripes"]:
        f.band(y, y + h, col)
    a, b = c["office"]
    if c.get("wainscot"):
        q = f.cut(a, b, FLOOR, 0.90, "brick under the windows")
        op.brick(q, c["wainscot"])
        q.light(q.box(0, q.mh - 0.05, q.mw, q.mh), "#fff0d8", 0.5)
    for mid in c["bays"]:
        bayinside(f, c, mid)
        bw, head = c["bw"], FLOOR + c["bh"]
        for sgn in (-1, 1):
            a0 = mid + sgn * (bw / 2 + 0.09)
            r.fill(c["accent"], f.box(a0 - 0.09, a0 + 0.09, FLOOR, head))
            r.shade(f.box(a0 - 0.09, a0 + 0.09, FLOOR, 1.5) * r.noise(0.2, 0.3), STAIN, 0.7)
        f.band(head, head + 0.20, c["accent"], mid - bw / 2 - 0.18, mid + bw / 2 + 0.18)
    for i, mid in enumerate(c["bays"]):
        r.fill("#f3ecd6", r.oval(f.x(mid), FLOOR + c["bh"] + 0.10 - BOT, 0.19, 0.19))
        r.letters(str(i + 1), f.x(mid), FLOOR + c["bh"] - 0.02 - BOT, 0.24, "#1d1f21", thick=0.24, thin=0.18, serif=False)
    for i, (mid, wide, sill, head, show, note) in enumerate(c["windows"]):
        window(f, mid, wide, sill, head, "front window %d" % (i + 1), show, note)
    mid, wide, high = c["door"]
    op.pane(r, f.x(mid) - wide / 2 + 0.06, FLOOR + high + 0.16 - BOT, f.x(mid) + wide / 2 - 0.06, c["dtop"] - 0.05 - BOT, seed_x=2.0)
    f.doorway(mid, wide, FLOOR, FLOOR + high, dict(trim="#b4bbc0"), "office door", hall="#6a645a")
    for x, y, wide, lines, paper, ink, size in c["boards"]:
        board(r, f.x(x), y - BOT, wide, lines, paper, ink, size)
    for x, n in c["stacks"]:
        stack(r, f.x(x), FLOOR - BOT - 0.02, n)
    r.fill("#d8d2c4", f.box(-c["sign"][0] / 2, c["sign"][0] / 2, c["sign"][1], c["sign"][1] + c["sign"][2]))
    r.shade((1 - oh.ramp(r.Y, 0.45, 1.6)) * r.noise(0.5, 0.35), STAIN, 0.45)
    f.drips(tuple((x, c["sign"][1] - 0.05, 0.7) for x in (-X + 1.2, -X * 0.3, X * 0.55)), a=0.35)

    b = p["back"] = Wall(s, "north", -X, X, BOT, top, 432, "back")
    r = b.r
    masonry(b, c)
    r.fill(CONCRETE, b.box(-X, X, BOT, FLOOR))
    for y, h, col in c["stripes"]:
        b.band(y, y + h, col)
    for mid, wide, high, col, roll in c["backdoors"]:
        shut(b, mid, wide, high, col, roll)
        oh.lantern(b, mid + wide / 2 + 0.45, high + 0.25)
    for kind, x, n in c["yard"]:
        if kind == "tires":
            stack(r, b.x(x), FLOOR - BOT, n)
        elif kind == "lean":
            for i in range(n):
                tyre(r, b.x(x) + i * 0.55, FLOOR - BOT + 0.42, 0.42, rim=False)
        elif kind == "drums":
            for i in range(n):
                drum(r, b.x(x) + i * 0.68, FLOOR - BOT, ("#2f5f86", "#8a2f26", "#3f5a40")[i % 3])
        elif kind == "scrap":
            for i in range(n):
                xx, yy = b.x(x) + (i % 4) * 0.42 + 0.1 * (i // 4), FLOOR - BOT + (i // 4) * 0.27
                r.fill("#7a6a5a", r.box(xx - 0.3, yy, xx + 0.3, yy + 0.24, 0.1))
                r.fill(RUST, r.box(xx - 0.3, yy, xx + 0.3, yy + 0.24) * r.noise(0.08, 0.08), 0.8)
                r.fill("#8b8f92", r.line(xx + 0.3, yy + 0.12, xx + 0.75, yy + 0.4, 0.07))
    x, y, wide, lines = c["backboard"]
    board(r, b.x(x), y - BOT, wide, lines, "#e8e0c8", "#8a2f26", 0.3)
    oh.meter(b, c["meter"], 1.2)
    oh.meter(b, c["meter"] + 0.55, 1.2)
    b.pipe(X - 0.35, 0.1, top - 0.4, "#7d848a", 0.12)
    b.pipe(-X + 0.35, 0.1, top - 0.4, "#7d848a", 0.12)
    r.shade((1 - oh.ramp(r.Y, 0.45, 2.2)) * (0.3 + 0.7 * r.noise(0.5, 0.3)), STAIN, 0.6)
    b.drips(tuple((x, top - 0.1, 1.6) for x in (-X + 2.0, -1.0, X * 0.6)), a=0.45)

    for way, key in (("west", "west"), ("east", "east")):
        e = p[key] = Wall(s, way, -Z, Z, BOT, top, 320, key + " end")
        r = e.r
        masonry(e, c)
        r.fill(CONCRETE, e.box(-Z, Z, BOT, FLOOR))
        if way == c["officeend"]:
            if c.get("wainscot"):
                q = e.cut(-Z + 0.02, Z - 0.02, FLOOR, 0.90, "brick on the " + key + " end")
                op.brick(q, c["wainscot"])
            for i, (mid, wide, sill, head, show, note) in enumerate(c["endwindows"]):
                window(e, mid, wide, sill, head, "%s window %d" % (key, i + 1), show, note)
        else:
            for i, (mid, wide, sill, head) in enumerate(c["high"]):
                window(e, mid, wide, sill, head, "%s window %d" % (key, i + 1))
            x, word, sub = c["mural"]
            r.fill("#efe6cf", e.box(x - 6.0, x + 6.0, 0.65, 2.30), 0.65)
            r.letters(word, e.x(x), 1.35 - BOT, 0.75, c["accent"], thick=0.22, thin=0.15, serif=False, alpha=0.85)
            r.letters(sub, e.x(x), 0.82 - BOT, 0.34, "#2a2c2e", thick=0.2, thin=0.14, serif=False, alpha=0.8)
            r.shade(e.box(x - 6, x + 6, 0.65, 2.3) * oh.ramp(r.noise(0.3, 0.2), 0.5, 0.8), STAIN, 0.5)
        for y, h, col in c["stripes"]:
            e.band(y, y + h, col)
        r.shade((1 - oh.ramp(r.Y, 0.45, 2.0)) * (0.3 + 0.7 * r.noise(0.5, 0.3)), STAIN, 0.5)
        e.drips(tuple((z, top - 0.1, 1.4) for z in (-Z + 1.5, 2.0, Z - 0.8)), a=0.4)

    r = p["roof"] = s.place(150, 110, 2 * X - 2 * T, 2 * Z - 2 * T, name="roof")
    op.tar(r)
    r = p["parapet"] = s.place(240, 16, 2 * X, 1.2, name="parapet from the roof")
    r.fill("#8a857a")
    r.shade((r.Y / 0.22) % 1 < 0.12, SOOT, 0.45)
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.6), SOOT, 0.55)
    r = p["coping"] = s.place(240, 10, 2 * X, 0.42, name="coping")
    r.fill(c["coping"])
    r.shade((r.X / 1.2) % 1 < 0.025, NIGHT, 0.6)
    r.mottle(0.5, 0.2, 0.08)
    r = p["band"] = s.place(360, 26, c["sign"][0], c["sign"][2], name="blank sign band")
    r.fill("#f2eddf")
    r.shade(r.noise(1.2, 0.8) ** 2, STAIN, 0.22)
    r.fill("#b4bbc0", 1 - r.box(0.08, 0.08, r.mw - 0.08, r.mh - 0.08))
    for x in np.arange(1.5, r.mw - 1, 3.0):
        r.drip(x, r.mh - 0.1, 0.8, 0.2, RUST, 0.3)
    r = p["hvac"] = s.place(56, 24, 2.2, 0.85, name="roof unit")
    r.fill("#6a737b")
    r.shade((r.Y / 0.14) % 1 < 0.4, NIGHT, 0.45)
    r.fill("#8a949c", r.box(0, 0.76, r.mw, 0.85))
    r = p["post"] = s.place(14, 44, 0.18, 1.10, name="bollard")
    r.fill("#d8a42b")
    r.fill("#1d1f21", ((r.Y - r.X) / 0.36) % 1 < 0.45)
    r.shade(r.noise(0.05, 0.1), STAIN, 0.35)


# ------------------------------------------------------------------ inside
def shopwall(w, a0, a1):
    r = w.r
    r.fill("#c9c5b8")
    r.blocks("#c9c5b8", 0.46, 0.22, 0.016, "#aaa69a", vary=0.03, lip=0.05)
    r.shade(w.box(a0, a1, FLOOR, 1.4) * (0.35 + 0.65 * r.noise(0.8, 0.5)), STAIN, 0.55)
    r.fill("#5a6068", w.box(a0, a1, FLOOR, 0.45), 0.7)
    r.shade(oh.ramp(r.Y, r.mh - 1.2, r.mh), SOOT, 0.45)


def officewall(w, c, a0, a1):
    r = w.r
    r.fill("#ded4bc")
    r.mottle(1.0, 0.9, 0.08)
    r.fill("#8d6a48", w.box(a0, a1, FLOOR, 1.05))
    r.shade(w.box(a0, a1, FLOOR, 1.05) * ((r.X / 0.3) % 1 < 0.08), NIGHT, 0.5)
    w.band(1.05, 1.13, c["accent"])
    r.shade(oh.ramp(r.Y, r.mh - 1.0, r.mh), "#6a5a3a", 0.4)
    r.shade(w.box(a0, a1, FLOOR, 0.3), NIGHT, 0.45)


def poster(r, x, y, wide, high, field, word, ink="#1d1f21"):
    r.shade(r.box(x - wide / 2 + 0.04, y - 0.04, x + wide / 2 + 0.04, y + high - 0.04), NIGHT, 0.35)
    r.fill(field, r.box(x - wide / 2, y, x + wide / 2, y + high))
    r.letters(word, x, y + 0.09, min(0.18, wide * 0.85 / (len(word) * 0.86)), ink, thick=0.22, thin=0.15, serif=False)


def shopthings(w, c, things):
    r = w.r
    y = lambda h: h - w.y0
    for kind, at in things:
        x = w.x(at)
        if kind == "pegboard":
            r.fill("#a8885a", r.box(x - 1.5, y(1.15), x + 1.5, y(2.55)))
            r.fill("#3a2c1c", ((r.X / 0.14) % 1 < 0.2) * ((r.Y / 0.14) % 1 < 0.2) * r.box(x - 1.5, y(1.15), x + 1.5, y(2.55)))
            for i in range(9):
                a, h = x - 1.3 + i * 0.32, 0.45 + 0.1 * ((i * 5) % 4)
                r.fill("#3c4247", r.box(a, y(2.40 - h), a + 0.07, y(2.40)))
                r.fill(("#b23228", "#3c4247", "#d8a42b")[i % 3], r.oval(a + 0.035, y(2.40 - h), 0.10, 0.09))
            r.fill("#6a4a2a", r.box(x - 1.7, y(0.92), x + 1.7, y(1.04)))        # the bench, against the wall
            r.fill("#3c4247", r.box(x - 1.6, y(FLOOR), x - 1.45, y(0.92)))
            r.fill("#3c4247", r.box(x + 1.45, y(FLOOR), x + 1.6, y(0.92)))
            r.shade(r.box(x - 1.45, y(FLOOR), x + 1.45, y(0.92)), NIGHT, 0.35)
            drum(r, x - 0.7, y(FLOOR), "#8a2f26")
        elif kind == "tires":
            for i in range(3):
                stack(r, x - 0.9 + i * 0.9, y(FLOOR), 6 - (i * 2) % 3)
        elif kind == "drums":
            for i in range(3):
                drum(r, x - 0.68 + i * 0.68, y(FLOOR), ("#2f5f86", "#3f5a40", "#8a2f26")[i])
        elif kind == "pipes":
            for i in range(9):
                a = x - 1.6 + i * 0.4
                r.fill("#aab2b8", r.box(a, y(0.5), a + 0.08, y(2.6 - 0.2 * (i % 3))))
                r.fill("#8b9299", r.line(a + 0.04, y(2.6 - 0.2 * (i % 3)), a + 0.22, y(2.9 - 0.2 * (i % 3)), 0.08))
            r.fill("#3c4247", r.box(x - 1.8, y(2.0), x + 1.8, y(2.1)))
        elif kind == "hose":
            r.fill("#b23228", r.oval(x, y(1.9), 0.34, 0.34))
            r.fill("#1d1f21", r.oval(x, y(1.9), 0.20, 0.20))
            r.fill("#1d1f21", r.line(x + 0.3, y(1.8), x + 0.45, y(0.5), 0.05))
        else:
            board(r, x, y(2.9), 2.2, kind.split("|"), "#e8e0c8", "#8a2f26", 0.2)


def officethings(w, c, things):
    r = w.r
    y = lambda h: h - w.y0
    for kind, at in things:
        x = w.x(at)
        if kind == "coffee":
            r.fill("#5a4632", r.box(x - 0.8, y(FLOOR), x + 0.8, y(0.95)))
            r.raised(x - 0.75, y(0.15), x + 0.75, y(0.85), 0.04, sunk=True)
            r.fill("#2a2c2e", r.box(x - 0.35, y(0.95), x + 0.05, y(1.55)))
            r.fill("#8a5a24", r.box(x - 0.28, y(1.02), x - 0.02, y(1.25)))
            r.fill("#d8a02e", r.oval(x - 0.15, y(1.45), 0.03, 0.03))
            for i in range(3):
                r.fill("#f3ecd6", r.box(x + 0.2 + i * 0.16, y(0.95), x + 0.31 + i * 0.16, y(1.12)))
        elif kind == "calendar":
            r.fill("#f3ecd6", r.box(x - 0.25, y(1.35), x + 0.25, y(2.05)))
            r.fill("#b23228", r.box(x - 0.25, y(1.80), x + 0.25, y(2.05)))
            for i in range(4):
                r.shade(r.box(x - 0.21, y(1.42 + i * 0.09), x + 0.21, y(1.43 + i * 0.09)), NIGHT, 0.6)
        elif kind == "cork":
            r.fill("#3c2616", r.box(x - 0.8, y(1.35), x + 0.8, y(2.35)))
            r.fill("#b08a58", r.box(x - 0.73, y(1.42), x + 0.73, y(2.28)))
            for i, col in enumerate(("#f3ecd6", "#e8d870", "#f3ecd6", "#a8d0e0", "#f3ecd6", "#e8b0a0")):
                a, b = x - 0.62 + (i % 3) * 0.46, 1.50 + (i // 3) * 0.38
                r.fill(col, r.box(a, y(b), a + 0.32, y(b + 0.28)))
                r.shade(r.box(a + 0.04, y(b + 0.08), a + 0.28, y(b + 0.10)), NIGHT, 0.5)
        elif kind == "machine":
            r.fill(c["accent"], r.box(x - 0.55, y(FLOOR), x + 0.55, y(2.05)))
            r.fill("#1d2428", r.box(x - 0.45, y(0.70), x + 0.2, y(1.85)))
            for i in range(12):
                r.fill(("#d8a02e", "#3f8a60", "#b23228", "#d8d3c8")[i % 4], r.box(x - 0.40 + (i % 3) * 0.19, y(0.80 + (i // 3) * 0.26), x - 0.28 + (i % 3) * 0.19, y(0.98 + (i // 3) * 0.26)))
            r.fill("#1d1f21", r.box(x - 0.45, y(0.25), x + 0.2, y(0.50)))
            r.fill("#d8d3c8", r.box(x + 0.3, y(1.0), x + 0.45, y(1.6)))
        else:
            word, field = kind.split("|")
            poster(r, x, y(1.55), 1.25, 0.85, field, word)
            tyre(r, x, y(2.08), 0.22) if c["ware"] == "tires" else r.fill("#aab2b8", r.box(x - 0.4, y(1.98), x + 0.4, y(2.18), 0.09))


def indoors(s, c, p):
    X, Z, ceil, px = c["X"], c["Z"], c["ceil"], c["px"]
    ix, iz = X - T, Z - T
    sh = (-ix, px - 0.12) if px > 0 else (px + 0.12, ix)
    of = (px + 0.12, ix) if px > 0 else (-ix, px - 0.12)
    p["shop"], p["room"] = sh, of
    fx0, fx1 = of
    f = p["infront"] = Wall(s, "north", fx0, fx1, FLOOR, ceil, 200, "counter room, front")
    officewall(f, c, fx0, fx1)
    for i, (mid, wide, sill, head, _show, _note) in enumerate(c["windows"]):
        inwindow(f, mid, wide, sill, head, "room window %d" % (i + 1))
    f = p["infrontshop"] = Wall(s, "north", sh[0], sh[1], FLOOR, ceil, 360, "shop, front")
    shopwall(f, *sh)
    for mid in c["bays"]:
        for sgn in (-1, 1):
            a = mid + sgn * (c["bw"] / 2 + 0.09)
            f.r.fill("#3c4247", f.box(a - 0.08, a + 0.08, FLOOR, FLOOR + c["bh"] + 0.2))
    shopthings(f, c, c["frontthings"])
    for key, way, a0, a1, wide, name in (("inbackshop", "south", sh[0], sh[1], 360, "shop, back"), ("inback", "south", of[0], of[1], 200, "counter room, back")):
        w = p[key] = Wall(s, way, a0, a1, FLOOR, ceil, wide, name)
        if key == "inback":
            officewall(w, c, a0, a1)
            officethings(w, c, c["backthings"])
        else:
            shopwall(w, a0, a1)
            shopthings(w, c, c["shopback"])
        for mid, dw, high, col, roll in c["backdoors"]:
            if a0 < mid < a1:
                shut(w, mid, dw, high, col, roll)
    # the two ends
    office_way = "west" if c["officeend"] == "east" else "east"         # the face that looks into the room
    e = p["inendroom"] = Wall(s, office_way, -iz, iz, FLOOR, ceil, 300, "counter room, end")
    officewall(e, c, -iz, iz)
    for i, (mid, wide, sill, head, _show, _note) in enumerate(c["endwindows"]):
        inwindow(e, mid, wide, sill, head, "end window %d" % (i + 1))
    officethings(e, c, c["endthings"])
    other = "east" if office_way == "west" else "west"
    e = p["inendshop"] = Wall(s, other, -iz, iz, FLOOR, ceil, 300, "shop, end")
    shopwall(e, -iz, iz)
    for i, (mid, wide, sill, head) in enumerate(c["high"]):
        inwindow(e, mid, wide, sill, head, "high window %d" % (i + 1))
    shopthings(e, c, c["sidethings"])
    # the wall between
    door, win = c["pdoor"], c["pwin"]
    for key, way, name in (("partshop", "west" if px > 0 else "east", "between, from the shop"), ("partroom", "east" if px > 0 else "west", "between, from the room")):
        w = p[key] = Wall(s, way, -iz, iz, FLOOR, ceil, 300, name)
        if key == "partshop":
            shopwall(w, -iz, iz)
            board(w.r, w.x(door[0]), 3.35 - FLOOR, 1.5, ["STAFF IN THE BAYS", "ONLY"], "#e8e0c8", "#8a2f26", 0.14)
        else:
            officewall(w, c, -iz, iz)
        inwindow(w, win[0], win[1], win[2], win[3], name + " window")
        w.doorway(door[0], door[1], FLOOR, FLOOR + door[2], dict(trim="#8d959b"), name + " door", hall="#5a5a54")

    wide = sh[1] - sh[0]
    r = p["shopfloor"] = s.place(240, round(240 * 2 * iz / wide), wide, 2 * iz, name="shop floor")
    r.fill("#777873")
    r.mottle(2.0, 2.0, 0.12)
    r.shade(r.noise(1.3, 1.3) ** 3, STAIN, 0.6)
    for mid in c["bays"]:
        x = mid - sh[0]
        r.shade(r.oval(x, iz + c["liftz"] * -1 + 0.0, 1.0, 1.7, 0.8) * r.noise(0.4, 0.4), NIGHT, 0.7)
        r.shade(r.oval(x + 0.3, iz - 3.6, 0.45, 0.6, 0.6), NIGHT, 0.6)
        for sgn in (-1, 1):
            a = x + sgn * 1.42
            r.fill("#d8a42b", r.box(a - 0.07, 2.0, a + 0.07, 2 * iz - 0.3) * (0.55 + 0.45 * r.noise(0.3, 0.6)))
            r.fill("#555c63", r.box(x + sgn * 1.0 - 0.2, iz - c["liftz"] - 0.6, x + sgn * 1.0 + 0.2, iz - c["liftz"] + 0.6))
    r.shade(r.box(0, 0, r.mw, 0.6, 0.5), STAIN, 0.6)
    rw = of[1] - of[0]
    r = p["roomfloor"] = s.place(110, round(110 * 2 * iz / rw), rw, 2 * iz, name="room floor")
    r.fill("#cfc8b6")
    r.fill("#8a8a84", ((np.floor(r.X / 0.5) + np.floor(r.Y / 0.5)) % 2 == 0))
    r.shade(r.noise(1.0, 1.0) ** 2, STAIN, 0.4)
    door = c["door"]
    r.shade(r.oval(door[0] - of[0], 0.9, 1.0, 1.2, 0.8), STAIN, 0.6)
    all_w = 2 * ix
    r = p["ceiling"] = s.place(240, round(240 * 2 * iz / all_w), all_w, 2 * iz, name="ceiling")
    r.fill("#8d9095")
    r.shade((r.X / 1.2) % 1 < 0.08, NIGHT, 0.4)
    r.mottle(2.0, 2.0, 0.08)
    for x, z in [(m, lz) for m in c["bays"] for lz in c["shoplamps"]] + [(c["roomx"], lz) for lz in c["roomlamps"]]:
        a, b = x + ix, z + iz
        r.light(r.oval(a, b, 1.6, 0.9, 0.9), "#fff0c8", 0.35)
        r.fill("#fff7e4", r.box(a - 0.9, b - 0.3, a + 0.9, b + 0.3))
        r.fill("#c9c2a8", r.box(a - 0.9, b - 0.02, a + 0.9, b + 0.02))


def fittings(s, c, p):
    r = p["rack"] = s.place(120, 74, 3.34, 1.80, name="rack front")
    if c["ware"] == "tires":
        r.fill("#2b2f33")
        for h in (0.45, 1.27):
            for i in range(7):
                tyre(r, 0.25 + i * 0.47, h, 0.36, rim=i % 3 == 0)
            r.fill("#7d858d", r.box(0, h - 0.42, r.mw, h - 0.35))
    else:
        r.fill("#2e343a")
        for i in range(8):
            a = 0.2 + i * 0.41
            r.fill("#aab2b8", r.box(a, 0.1, a + 0.09, 1.75))
            r.light(r.box(a + 0.015, 0.1, a + 0.035, 1.75), "#ffffff", 0.5)
        for h in (0.45, 1.15):
            r.fill("#5a626a", r.box(0, h - 0.06, r.mw, h))
            for i in range(3):
                r.fill("#c3cacf", r.box(0.2 + i * 1.1, h, 0.95 + i * 1.1, h + 0.32, 0.12))
                r.shade(r.box(0.3 + i * 1.1, h + 0.05, 0.85 + i * 1.1, h + 0.12), NIGHT, 0.3)
    for a in (0.0, r.mw - 0.08):
        r.fill("#8a929a", r.box(a, 0, a + 0.08, 1.80))
    r = p["rackend"] = s.place(22, 60, 0.68, 1.80, name="rack end")
    r.fill("#3c4247")
    r.shade(r.box(0.1, 0.1, 0.58, 1.70), NIGHT, 0.4)
    for h in (0.45, 1.27):
        r.fill(RUBBER, r.box(0.06, h - 0.30, 0.62, h + 0.30, 0.12))
    r = p["counter"] = s.place(150, 30, 5.2, 1.04, name="counter front")
    r.fill(c["counter"])
    r.mottle(0.8, 0.3, 0.1)
    for x in np.arange(0.1, 4.6, 1.02):
        r.raised(x, 0.14, x + 0.86, 0.92, 0.045, sunk=True)
    card(r, c["paynote"], r.mw * 0.38, 0.58, 1.7, 0.36)
    r.shade(r.box(0, 0, r.mw, 0.12), NIGHT, 0.6)
    r = p["top"] = s.place(150, 30, 5.36, 1.04, name="counter top")
    r.fill("#d8d3c8")
    r.mottle(0.5, 0.3, 0.12)
    for x, col in ((0.7, "#f3ecd6"), (1.3, "#e8d870"), (2.9, "#2a2c2e"), (4.2, "#a8d0e0")):
        r.shade(r.box(x + 0.04, 0.26, x + 0.54, 0.66), NIGHT, 0.3)
        r.fill(col, r.box(x, 0.30, x + 0.5, 0.70))
    r.fill("#8a2f26", r.oval(3.6, 0.55, 0.09, 0.09))
    r = p["seat"] = s.place(24, 22, 0.64, 0.56, name="chair front")
    r.fill("#1d1f21")
    r.fill("#8a929a", r.box(0.05, 0, 0.11, 0.56))
    r.fill("#8a929a", r.box(0.53, 0, 0.59, 0.56))
    r.fill(c["seat"], r.box(0, 0.36, 0.64, 0.56))
    p.update(oh.swatches(s, dict(steel="#5e676f", lift=c["accent"], door="#d5d8dc", chair=c["seat"], chest="#b23228",
                                 metal="#b4bbc0", concrete=CONCRETE, wood="#6a4a2a")))


def paint(c, st, png):
    s = Sheet(1024, c["sheet"], ss=2, seed=st["seed"])
    p = {}
    outdoors(s, c, p)
    indoors(s, c, p)
    fittings(s, c, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def outside(k, c, p, far):
    X, Z, top = c["X"], c["Z"], c["parapet"]
    bays, bw, head = c["bays"], c["bw"], FLOOR + c["bh"]
    door = c["door"]
    holes = [] if far else [(m, bw, FLOOR, head) for m in bays] + [(door[0], door[1], FLOOR, FLOOR + door[2])]
    p["front"].holed(k, Z, holes)
    p["back"].flat(k, -Z, -X, X, BOT, top)
    p["west"].flat(k, -X, -Z, Z, BOT, top)
    p["east"].flat(k, X, -Z, Z, BOT, top)
    k.up(-X + T, X - T, -Z + T, Z - T, c["roof"] + 0.02, p["roof"].uv())
    cp = p["coping"].uv()
    y0, y1 = top, top + 0.12
    if far:
        for x0, x1, z0, z1, faces in ((-X, X, Z - T, Z, "SU"), (-X, X, -Z, -Z + T, "NU"), (-X, -X + T, -Z + T, Z - T, "WU"), (X - T, X, -Z + T, Z - T, "EU")):
            k.box(x0, x1, y0, y1, z0, z1, cp, faces)
    else:
        k.box(-X - 0.05, X + 0.05, y0, y1, Z - T - 0.05, Z + 0.05, cp, "SNEWU")
        k.box(-X - 0.05, X + 0.05, y0, y1, -Z - 0.05, -Z + T + 0.05, cp, "SNEWU")
        k.box(-X - 0.05, -X + T + 0.05, y0, y1, -Z + T, Z - T, cp, "EWU")
        k.box(X - T - 0.05, X + 0.05, y0, y1, -Z + T, Z - T, cp, "EWU")
    sw, sy, sh = c["sign"]
    band = p["band"]
    edge = band.uv(0, 0, 0.3, 0.3)
    k.box(-sw / 2, sw / 2, sy, sy + sh, Z, Z + 0.09, band.uv(), "SU" if far else "SEWUD", uvs={w: edge for w in "EWUD"})
    hv = p["hvac"].uv()
    hx, hz, a, b, h = c["unit"]
    k.box(hx - a / 2, hx + a / 2, c["roof"], c["roof"] + h + 0.45, hz - b / 2, hz + b / 2, hv, "SNEWU")
    if far:
        return
    par = p["parapet"]
    ix, iz = X - T, Z - T
    k.north(-ix, ix, c["roof"], top, iz, par.uv())
    k.south(-ix, ix, c["roof"], top, -iz, par.uv())
    k.east(-iz, iz, c["roof"], top, -ix, par.uv())
    k.west(-iz, iz, c["roof"], top, ix, par.uv())
    metal, con = p["metal"].uv(), p["concrete"].uv()
    for m in bays:
        oh.jambs(k, p["steel"].uv(), "south", m - bw / 2, m + bw / 2, FLOOR, head, Z, T)
        k.up(m - bw / 2, m + bw / 2, iz, Z, FLOOR, con)
    oh.jambs(k, metal, "south", door[0] - door[1] / 2, door[0] + door[1] / 2, FLOOR, FLOOR + door[2], Z, T)
    k.up(door[0] - door[1] / 2, door[0] + door[1] / 2, iz, Z, FLOOR, con)
    x, w, y = c["brow"]
    k.box(x - w / 2, x + w / 2, y - 0.09, y + 0.09, Z, Z + 0.52, p["lift"].uv(), "SEWUD")
    for m in bays:                                                       # the posts that save the door frames
        for s in (-1, 1):
            a = m + s * (bw / 2 + c["post"])
            k.box(a - 0.09, a + 0.09, FLOOR, 1.16, Z + 0.05, Z + 0.23, p["post"].uv(), "SEWU")


def twoway(k, pts, uv):
    """A thin thing seen from both sides."""
    k.quad(pts, uv)
    k.quad([pts[1], pts[0], pts[3], pts[2]], uv)


def rack(k, p, cx, cz, along, wide):
    fr, end, st = p["rack"].uv(), p["rackend"].uv(), p["steel"].uv()
    if along == "x":
        k.box(cx - wide / 2, cx + wide / 2, FLOOR, FLOOR + 1.80, cz - 0.34, cz + 0.34, fr, "NSEWU", uvs={"E": end, "W": end, "U": st, "N": st})
    else:
        k.box(cx - 0.34, cx + 0.34, FLOOR, FLOOR + 1.80, cz - wide / 2, cz + wide / 2, fr, "NSEWU", uvs={"N": end, "S": end, "U": st, "E": st})


def inside(k, c, p):
    X, Z, px = c["X"], c["Z"], c["px"]
    ix, iz, ceil = X - T, Z - T, c["ceil"]
    bays, bw, head = c["bays"], c["bw"], FLOOR + c["bh"]
    sh, of = p["shop"], p["room"]
    k.start_inside()
    k.up(sh[0], sh[1], -iz, iz, FLOOR + 0.02, p["shopfloor"].uv(), us=(0.5,), vs=(0.25, 0.75))
    k.up(of[0], of[1], -iz, iz, FLOOR + 0.02, p["roomfloor"].uv(), vs=(0.25, 0.75))
    k.up(px - 0.12, px + 0.12, -iz, iz, FLOOR + 0.015, p["concrete"].uv())
    k.down(-ix, ix, -iz, iz, ceil, p["ceiling"].uv())
    door = c["door"]
    holes = [(m, bw, FLOOR, head) for m in bays if sh[0] < m < sh[1]]
    p["infrontshop"].holed(k, iz, holes)
    p["infront"].holed(k, iz, [(door[0], door[1], FLOOR, FLOOR + door[2])])
    p["inbackshop"].flat(k, -iz, sh[0], sh[1], FLOOR, ceil)
    p["inback"].flat(k, -iz, of[0], of[1], FLOOR, ceil)
    end_at = ix if c["officeend"] == "east" else -ix
    p["inendroom"].flat(k, end_at, -iz, iz, FLOOR, ceil)
    p["inendshop"].flat(k, -end_at, -iz, iz, FLOOR, ceil)
    dz, dw, dh = c["pdoor"]
    s = 1 if px > 0 else -1
    p["partshop"].holed(k, px - s * 0.12, [(dz, dw, FLOOR, FLOOR + dh)])
    p["partroom"].holed(k, px + s * 0.12, [(dz, dw, FLOOR, FLOOR + dh)])
    st = p["steel"].uv()
    k.south(px - 0.12, px + 0.12, FLOOR, FLOOR + dh, dz - dw / 2, st)
    k.north(px - 0.12, px + 0.12, FLOOR, FLOOR + dh, dz + dw / 2, st)
    k.down(px - 0.12, px + 0.12, dz - dw / 2, dz + dw / 2, FLOOR + dh, st)
    # the lifts
    lift, lz = p["lift"].uv(), c["liftz"]
    off, high, wide, deep = c["lift"]
    for m in c["lifts"]:
        for sg in (-1, 1):
            k.box(m + sg * off - wide / 2, m + sg * off + wide / 2, FLOOR, FLOOR + high, lz - deep / 2, lz + deep / 2, lift, "NSEW")
        k.box(m - off - wide / 2, m + off + wide / 2, FLOOR + high, FLOOR + high + 0.18, lz - 0.12, lz + 0.12, lift, "NSEWUD")
    # the doors rolled back overhead, on rails from the front wall
    y, z0 = c["stowed"]
    dr = p["door"].uv()
    for m in bays:
        k.box(m - bw / 2 + 0.04, m + bw / 2 - 0.04, y, y + 0.10, z0, z0 + 3.2, dr, "NSEWUD")
        for sg in (-1, 1):
            a = m + sg * (bw / 2 - 0.04)
            twoway(k, [(a, y, iz), (a, y, z0 + 3.2), (a, y + 0.08, z0 + 3.2), (a, y + 0.08, iz)], st)
    for cx, cz, along, wide_ in c["racks"]:
        rack(k, p, cx, cz, along, wide_)
    if c["chest"]:
        k.box(c["chest"] - 0.8, c["chest"] + 0.8, FLOOR, FLOOR + 1.04, -iz + 0.55, -iz + 1.27, p["chest"].uv(), "NSEWU")
    cx, cz, cw, cd = c["desk"]
    k.box(cx - cw / 2, cx + cw / 2, FLOOR, FLOOR + 1.04, cz - cd / 2, cz + cd / 2, p["counter"].uv(), "NSEW")
    k.box(cx - cw / 2 - 0.08, cx + cw / 2 + 0.08, FLOOR + 1.02, FLOOR + 1.10, cz - cd / 2 - 0.07, cz + cd / 2 + 0.07, p["metal"].uv(), "NSEWU", uvs={"U": p["top"].uv()})
    ch, seat = p["chair"].uv(), p["seat"].uv()
    face = "E" if c["officeend"] == "east" else "W"                      # chairs and benches look into the room
    for x0, x1, bx0, bx1, z0, z1 in c["seats"]:
        k.box(x0, x1, FLOOR, FLOOR + 0.48, z0, z1, ch, "NSEWU", uvs={face: seat} if z1 - z0 < 1 else {})
        k.box(bx0, bx1, FLOOR + 0.48, FLOOR + 0.94, z0, z1, ch, "NSEWU")


def model(c, s, p, st, far, hits):
    k = Skin(s)
    outside(k, c, p, far)
    if not far:
        inside(k, c, p)
    X, Z = c["X"], c["Z"]
    oh.bake(k, strength=0.25 if far else 0.5, inset=1.2 if far else 0.7,
            inside=None if far else lambda q: 1.06 if abs(q[0]) < X - T + 0.005 and abs(q[2]) < Z - T + 0.005 and 0.0 < q[1] < c["ceil"] + 0.001 else None)
    return k


def build(script, today, c, notes):
    oh.houses(script, today, {"": dict(seed=c["seed"])}, lambda st, png: paint(c, st, png),
              lambda s, p, st, far, hits: model(c, s, p, st, far, hits), notes)


TIRE = dict(
    seed=8501, sheet=1024, X=12.0, Z=9.0, parapet=6.20, roof=5.05, ceil=4.82,
    wall="block", colour="#d9d5c8", accent="#b23228", coping="#b4bbc0", wainscot="#8d4332", ware="tires",
    stripes=((4.06, 0.10, "#d8a42b"), (4.14, 0.24, "#b23228"), (5.82, 0.20, "#b23228")),
    sign=(18.0, 4.575, 1.15),
    bays=(-7.60, -0.60), bw=4.0, bh=3.60, post=0.24,
    office=(3.60, 12.0), officeend="east", px=3.60, door=(7.80, 1.80, 2.35), dtop=3.15, brow=(7.80, 6.80, 3.45),
    windows=((5.50, 2.20, 0.90, 3.15, "tires", "OPEN SAT"), (10.10, 2.20, 0.90, 3.15, "tires", "WE PATCH TUBES")),
    endwindows=((4.50, 2.80, 0.90, 3.15, "tires", "4 FOR 3"), (0.50, 2.80, 0.90, 3.15, "tires", "")),
    high=((-4.00, 2.60, 2.80, 3.90), (0.50, 2.60, 2.80, 3.90), (5.00, 2.60, 2.80, 3.90)),
    boards=((-4.10, 3.45, 2.6, ("USED TIRES", "FROM 25", "MOUNT & BALANCE"), "#f2ead2", "#8a2f26", 0.26),
            (2.55, 3.20, 1.8, ("FLATS", "FIXED"), "#d8a42b", "#1d1f21", 0.38),
            (-10.80, 3.00, 1.5, ("NO", "PARKING", "IN BAYS"), "#f2ead2", "#8a2f26", 0.2)),
    stacks=((-4.55, 4), (-3.55, 6), (2.20, 3), (-10.95, 5)),
    mural=(1.2, "TIRES", "NEW & USED - ALL SIZES"),
    backdoors=((-4.0, 2.80, 2.80, "#c9ccd0", True), (7.80, 1.10, 2.15, "#444c52", False)),
    yard=(("tires", 10.8, 7), ("tires", 9.85, 5), ("lean", 0.6, 6), ("tires", -8.6, 9), ("tires", -9.6, 7), ("tires", -10.6, 8), ("drums", 3.9, 3)),
    backboard=(4.8, 3.3, 3.0, ("NO DUMPING", "OF TIRES")), meter=5.6,
    frontthings=(("hose", -4.1), ("hose", 2.5)),
    shopback=(("drums", -6.2), ("tires", 2.65)),
    sidethings=(("tires", -6.4), ("pegboard", -2.0), ("hose", 1.0), ("PLUGS 15|PATCHES 20", 3.8), ("tires", 6.8)),
    backthings=(("coffee", 5.6), ("cork", 9.6), ("calendar", 11.0)),
    endthings=(("machine", -5.0), ("ROTATE EVERY 6000|#e8d870", -2.6), ("calendar", 7.0)),
    pdoor=(-2.20, 1.30, 2.20), pwin=(3.60, 4.40, 1.15, 2.85),
    lifts=(-7.60, -0.60), liftz=1.20, lift=(2.40, 3.60, 0.28, 0.34), stowed=(4.20, 4.50),
    shoplamps=(-2.50, 3.20), roomlamps=(-3.20, 2.20, 6.20), roomx=7.80,
    racks=((-8.80, -7.80, "x", 3.34), (0.40, -7.80, "x", 2.92), (11.15, 3.20, "z", 2.92)),
    chest=-4.20, desk=(7.80, -0.20, 5.20, 0.90), counter="#4c545b", paynote="PAY HERE", seat="#345972",
    seats=tuple((4.13, 4.77, 4.12, 4.24, z - 0.3, z + 0.3) for z in (4.0, 5.1, 6.2)),
    unit=(7.50, -3.50, 2.20, 1.80, 0.65),
)

if __name__ == "__main__":
    build(__file__, "kit_tire_shop", TIRE, "The painted tire shop. The long sign band is blank.")
