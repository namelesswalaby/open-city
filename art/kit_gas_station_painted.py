"""The painted gas station: today's `kit_gas_station` (18 x 17 m forecourt, store at the back, canopy 4.60 m clear) drawn
the painted way. Two stations.

    kit_gas_station_painted      teal and marigold: coffee, bait and night crawlers, propane by the door
    kit_gas_station_painted_b    a farm road one in oxblood and cream: eggs from somebody's hens, firewood, feed sacks

Same doorway, store floor, counter, aisles, coolers, pumps, islands, columns and solid shape as today's model, which is not
changed. Windows, stripes, soffit lights, pump faces, hoses, oil on the concrete and what is stacked round the store are
paint. The fascia is left blank. Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_gas_station_painted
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

W, ZB, ZF, H = 7.20, -7.60, -1.40, 4.19          # the store: half width, back, front, top
IX, IB, IF, FLOOR, CEIL, ROOF = 6.92, -7.32, -1.68, 0.14, 3.68, 3.92
PAD = 0.04
CZ, CW, CB, CT = 4.90, 7.0, 4.60, 5.65           # the fuel canopy
ISLANDS, PUMPS, COLS = (-3.6, 3.6), (CZ - 0.72, CZ + 0.72), (CZ - 1.70, CZ + 1.70)
DOOR = (0.0, 2.00, FLOOR, 2.40)
DARK, ALU = "#25282c", "#9aa1a6"

STYLES = {
    "": dict(seed=8201, main="#1f5966", accent="#e39a24", wall="#ebe7da", brick="#9d6c4d", trim=ALU, shop="#3b4c54",
             west=("HOT COFFEE", "BAIT"), east=("NIGHT CRAWLERS", "ATM INSIDE"), side="RESTROOM"),
    "_b": dict(seed=8219, main="#7a2e2a", accent="#e8d9a8", wall="#d9ddd2", brick="#8a8478", trim=ALU, shop="#5a4a3a",
               west=("FARM EGGS", "FEED"), east=("FIREWOOD", "COFFEE 1"), side="AIR FREE"),
}


def card(q, text, x, y, size=0.19, paper="#f3ecd6", ink="#8c2f26"):
    wide = len(text) * size * 0.9 + 0.16
    q.fill(paper, q.box(x - wide / 2, y - size * 0.9, x + wide / 2, y + size * 0.9))
    q.letters(text, x, y - size / 2, size, ink, thick=0.2, thin=0.14, serif=False)


def bricks(r, m, colour):
    f = (r.Y / 0.14) % 1
    row = np.floor(r.Y / 0.14)
    u = (r.X / 0.36 + 0.5 * (row % 2)) % 1
    r.fill(colour, m)
    r.shade(m * r.noise(0.5, 0.2), SOOT, 0.35)
    r.fill("#c9bba4", m * np.maximum(f < 0.14, u < 0.05), 0.75)


def fascia(w, st, a0, a1):
    r = w.r
    w.band(3.47, H, st["main"])
    w.band(3.50, 3.66, st["accent"])
    r.light(w.box(a0, a1, H - 0.07, H), "#ffffff", 0.35)
    for x in np.arange(1.8, r.mw, 2.4):
        r.shade(r.box(x, 3.47, x + 0.025, H), NIGHT, 0.4)


def block(w, st, a0, a1):
    """Painted block above a brick foot, under the fascia."""
    r = w.r
    r.fill(st["wall"])
    r.mottle(1.6, 1.0, 0.06)
    f = (r.Y / 0.30) % 1
    u = (r.X / 0.62 + 0.5 * (np.floor(r.Y / 0.30) % 2)) % 1
    r.shade(np.maximum(f < 0.08, u < 0.035), SOOT, 0.22)
    bricks(r, w.box(a0, a1, PAD, 1.05), st["brick"])
    w.band(1.05, 1.12, "#c9c4b6")
    w.grime(3.47, 0.4)
    fascia(w, st, a0, a1)
    for x in np.arange(0.9, r.mw, 2.3):
        r.drip(x + r.rng.uniform(-0.5, 0.5), 3.47, r.rng.uniform(0.6, 1.3), 0.08, STAIN, 0.35)


def shopfront(w, st, mid, notes, name):
    """Four metres of glass: the aisles and the coolers beyond, and what is taped up."""
    q = w.cut(mid - 2.14, mid + 2.14, 0.76, 2.72, name)
    x0, y0, x1, y1 = 0.09, 0.09, q.mw - 0.09, q.mh - 0.09
    q.fill(st["trim"])
    q.raised(0, 0, q.mw, q.mh, 0.035)
    op.pane(q, x0, y0, x1, y1, seed_x=mid, warm=0.55)
    m = q.box(x0, y0, x1, y1)
    for x in (0.5, 1.7, 2.9):                                            # the cooler's light, then the shelves
        q.fill("#bfe4ee", q.box(x, 0.75, x + 0.8, 1.45), 0.35)
        for y in (0.85, 1.10, 1.35):
            q.fill("#2a2c2e", q.box(x, y - 0.03, x + 0.8, y), 0.7)
    for x in (0.25, 2.45):
        q.fill("#3a302a", q.box(x, y0, x + 1.45, 0.62))
        for i in range(10):
            q.fill(("#c44536", "#d8a02e", "#3b7a57", "#e8e2cc")[i % 4], q.box(x + 0.06 + i * 0.135, 0.62 - 0.24, x + 0.17 + i * 0.135, 0.60 - 0.04 * (i % 3)), 0.85)
    q.light(m * np.clip(1 - np.abs(q.X - q.Y * 0.7 - 1.8) / 0.3, 0, 1), "#dff0f0", 0.25)
    for x in (q.mw / 2 - 0.69, q.mw / 2 + 0.69):
        q.fill(st["trim"], q.box(x - 0.035, y0, x + 0.035, y1))
        q.shade(q.box(x + 0.01, y0, x + 0.035, y1), "#3a444a", 0.55)
    card(q, notes[0], q.mw / 2 - 1.35, 1.45, 0.17 if len(notes[0]) < 11 else 0.13)
    card(q, notes[1], q.mw / 2 + 1.35, 0.45, 0.17 if len(notes[1]) < 11 else 0.12, "#f2dc6a", "#2b2825")
    q.shade(m * (1 - oh.ramp(y1 - q.Y, 0.0, 0.25)), NIGHT, 0.55)


def cage(w, a, st):
    """The propane cage."""
    r, x = w.r, w.x(a)
    r.fill("#40454a", r.box(x - 0.62, PAD, x + 0.62, 1.55))
    for j, y in enumerate((0.14, 0.82)):
        for i in range(4):
            c = x - 0.45 + i * 0.30
            r.fill("#e4e2da", r.box(c - 0.12, y, c + 0.12, y + 0.46))
            r.fill("#e4e2da", r.oval(c, y + 0.46, 0.12, 0.09))
            r.shade(r.box(c + 0.04, y, c + 0.12, y + 0.46), SOOT, 0.45)
            r.fill(DARK, r.box(c - 0.04, y + 0.52, c + 0.04, y + 0.60))
    for i in range(9):
        r.fill("#aeb4b6", r.box(x - 0.62 + i * 0.152, PAD, x - 0.605 + i * 0.152, 1.55))
    for y in (PAD, 0.74, 1.52):
        r.fill("#aeb4b6", r.box(x - 0.62, y, x + 0.62, y + 0.04))
    r.fill("#f3ecd6", r.box(x - 0.42, 1.58, x + 0.42, 1.84))
    r.letters("PROPANE", x, 1.65, 0.12, "#8c2f26", thick=0.22, thin=0.15, serif=False)


def outdoors(s, st, p):
    f = p["front"] = Wall(s, "south", -W, W, 0.0, H, 600, "store front")
    block(f, st, -W, W)
    f.doorway(*DOOR, dict(st, trim="#c3c9cc"), "store doorway", hall="#7a6a52")
    shopfront(f, st, -3.95, st["west"], "west shop window")
    shopfront(f, st, 3.95, st["east"], "east shop window")
    f.r.shade(f.box(-W, W, 2.2, 2.80) * oh.ramp(f.r.Y, 2.2, 2.80), SOOT, 0.45)
    if st["seed"] == 8201:
        cage(f, 6.6, st)
    else:                                                                 # firewood bundles under the window
        r = f.r
        x = f.x(6.35)
        for i in range(12):
            a, y = x - 0.6 + (i % 4) * 0.32, 0.20 + (i // 4) * 0.22
            r.fill("#7a5534", r.box(a, y, a + 0.29, y + 0.20))
            for j in range(3):
                r.fill("#c9a066", r.oval(a + 0.07 + j * 0.08, y + 0.07 + 0.05 * (j % 2), 0.05, 0.055))

    b = p["back"] = Wall(s, "north", -W, W, 0.0, H, 520, "store back")
    block(b, st, -W, W)
    r = b.r
    x = b.x(4.5)                                                          # the service door, shut
    r.fill("#c3c9cc", r.box(x - 0.66, PAD, x + 0.66, 2.36))
    r.fill("#59646a", r.box(x - 0.55, FLOOR, x + 0.55, 2.25))
    r.raised(x - 0.55, FLOOR, x + 0.55, 2.25, 0.04)
    r.fill(DARK, r.box(x + 0.30, 1.10, x + 0.42, 1.18))
    r.letters("STAFF", x, 1.62, 0.14, "#e8e2cc", thick=0.22, thin=0.15, serif=False)
    oh.lantern(b, 3.55, 2.55)
    x = b.x(1.1)                                                          # the dumpster
    r.shade(r.box(x - 1.0, PAD, x + 1.25, 1.55), NIGHT, 0.45)
    r.fill("#3f6a4a" if st["seed"] == 8201 else "#47586a", r.box(x - 1.1, 0.22, x + 1.1, 1.45))
    r.fill("#2a2c2e", r.poly([(x - 1.15, 1.45), (x + 1.15, 1.45), (x + 1.05, 1.68), (x - 1.05, 1.68)]))
    for d in (-0.55, 0.0, 0.55):
        r.shade(r.box(x + d - 0.03, 0.3, x + d + 0.03, 1.4), NIGHT, 0.45)
    r.fill(RUST, r.box(x - 1.1, 0.22, x + 1.1, 0.6) * oh.ramp(r.noise(0.2, 0.2), 0.55, 0.8), 0.7)
    for d in (-0.85, 0.85):
        r.fill(DARK, r.oval(x + d, 0.15, 0.13, 0.13))
    for i in range(4):                                                    # tyres nobody collected
        x = b.x(-1.6)
        r.fill("#1f1f20", r.box(x - 0.42, PAD + i * 0.23, x + 0.42, PAD + i * 0.23 + 0.21))
        r.light(r.box(x - 0.34, PAD + i * 0.23 + 0.14, x + 0.34, PAD + i * 0.23 + 0.18), "#8a8a8a", 0.35)
    for i in range(6):                                                    # pallets and washer jugs
        x = b.x(-3.4)
        r.fill("#a5855c", r.box(x - 0.6, PAD + i * 0.15, x + 0.6, PAD + i * 0.15 + 0.09))
        r.fill("#7a5a3c", r.box(x - 0.6, PAD + i * 0.15 - 0.06, x - 0.5, PAD + i * 0.15))
        r.fill("#7a5a3c", r.box(x + 0.5, PAD + i * 0.15 - 0.06, x + 0.6, PAD + i * 0.15))
    for i in range(5):
        x = b.x(-4.7 - i * 0.28)
        r.fill("#4a86b8", r.box(x - 0.11, PAD, x + 0.11, 0.40))
        r.fill("#e8c53a", r.box(x - 0.04, 0.40, x + 0.04, 0.47))
    b.pipe(-6.6, 0.2, 3.4, ALU)
    b.pipe(6.9, 0.2, 3.4, ALU)
    r.shade((1 - oh.ramp(r.Y, 0.3, 1.4)) * (0.3 + 0.7 * r.noise(0.5, 0.3)), STAIN, 0.5)

    for way in ("west", "east"):
        w = p[way] = Wall(s, way, ZB, ZF, 0.0, H, 250, way + " store side")
        block(w, st, ZB, ZF)
        r = w.r
        if way == "east":
            q = w.cut(-5.80, -3.20, 1.06, 2.66, "side window")
            q.fill(ALU)
            q.raised(0, 0, q.mw, q.mh, 0.03)
            op.pane(q, 0.09, 0.09, q.mw - 0.09, q.mh - 0.09, seed_x=2.0, warm=0.4)
            q.fill(ALU, q.box(q.mw / 2 - 0.03, 0, q.mw / 2 + 0.03, q.mh))
            card(q, st["side"], q.mw / 2, 0.5, 0.17)
            w.pipe(-7.2, 0.2, 3.4, ALU)
        else:
            oh.meter(w, -6.4, 1.45)
            x = w.x(-3.2)                                                # the restroom, round the side
            r.fill("#c3c9cc", r.box(x - 0.6, PAD, x + 0.6, 2.30))
            r.fill(st["main"], r.box(x - 0.5, FLOOR, x + 0.5, 2.20))
            r.fill(DARK, r.box(x + 0.25, 1.05, x + 0.36, 1.13))
            r.fill("#f3ecd6", r.box(x - 0.28, 1.50, x + 0.28, 1.78))
            r.letters("MEN", x, 1.57, 0.15, "#2b2825", thick=0.22, thin=0.15, serif=False)
        w.drips(((-4.5, 1.05, 0.5), (-2.0, 3.4, 1.2), (-6.8, 3.4, 0.9)))

    r = p["roof"] = s.place(200, 88, 13.84, 5.64, name="store roof")
    op.tar(r)
    r = p["parapet"] = s.place(200, 8, 13.84, 0.23, name="parapet from the roof")
    r.fill("#b9b4a6")
    r.shade(1 - oh.ramp(r.Y, 0.0, 0.15), SOOT, 0.55)
    r = p["unit"] = s.place(72, 38, 1.8, 0.95, name="roof unit")
    r.fill(ALU)
    for i in range(6):
        r.fill("#353a3e", r.box(0.15, 0.15 + i * 0.11, 1.1, 0.20 + i * 0.11))
    r.fill("#353a3e", r.oval(1.45, 0.48, 0.27, 0.27))
    r.fill(ALU, r.oval(1.45, 0.48, 0.06, 0.06))
    r.drip(0.6, 0.15, 0.15, 0.2, RUST, 0.7)
    r = p["awning"] = s.place(360, 8, 14.5, 0.16, name="awning edge")
    r.fill(st["main"])
    r.light(r.box(0, 0.12, r.mw, 0.16), "#ffffff", 0.5)
    r.shade(r.box(0, 0, r.mw, 0.04), NIGHT, 0.5)

    r = p["canopyside"] = s.place(420, 34, 14.0, 1.05, name="canopy edge")   # blank: the station's name goes on it
    r.fill(st["wall"])
    r.fill(st["main"], r.box(0, 0.60, r.mw, 1.02))
    r.fill(st["accent"], r.box(0, 0.13, r.mw, 0.31))
    r.light(r.box(0, 0.99, r.mw, 1.05), "#ffffff", 0.5)
    r.shade(r.box(0, 0, r.mw, 0.08), NIGHT, 0.5)
    for x in np.arange(2.0, r.mw, 2.0):
        r.shade(r.box(x, 0, x + 0.03, 1.05), SOOT, 0.45)
    for x in (1.1, 5.3, 8.9, 12.6):
        r.drip(x, 0.58, 0.4, 0.09, STAIN, 0.4)
    r = p["soffit"] = s.place(210, 96, 14.0, 6.4, name="under the canopy")
    r.fill("#d8d8d0")
    r.shade((r.X / 0.5) % 1 < 0.07, SOOT, 0.25)
    r.shade(r.noise(2.0, 2.0) ** 2, STAIN, 0.3)
    for lx in (-4.4, 0.0, 4.4):
        for lz in (-1.55, 1.55):
            x, y = 7.0 + lx, 3.2 - lz
            r.fill("#8a8f90", r.box(x - 0.76, y - 0.40, x + 0.76, y + 0.40))
            r.fill("#fff6df", r.box(x - 0.68, y - 0.33, x + 0.68, y + 0.33))
    r = p["roofcan"] = s.place(120, 56, 14.0, 6.4, name="canopy roof")
    r.fill("#b9b9b0")
    r.mottle(2.0, 2.0, 0.15)
    r.shade((r.X / 0.9) % 1 < 0.06, SOOT, 0.35)

    r = p["pad"] = s.place(360, 340, 18.0, 17.0, name="forecourt")       # y runs from the road to the back
    r.fill("#8d8b85")
    r.mottle(2.5, 2.5, 0.12)
    for x in np.arange(3.0, 18.0, 3.0):
        r.shade(r.box(x, 0, x + 0.04, 17), SOOT, 0.5)
    for y in np.arange(2.8, 17.0, 2.8):
        r.shade(r.box(0, y, 18, y + 0.04), SOOT, 0.5)
    zy = lambda z: 8.8 - z                                                # game z to the piece's y
    for x in (-6.0, -1.4, 1.4, 6.0):                                      # where the tyres go
        r.shade(np.clip(1 - np.abs(r.X - (9 + x)) / 0.35, 0, 1) * r.box(0, 0, 18, zy(0.2)) * (0.4 + 0.6 * r.noise(0.4, 1.5)), "#4a4440", 0.55)
    for x in (-5.0, -2.2, 2.2, 5.0):                                      # where the engines drip
        for z in (CZ - 1.0, CZ + 0.8):
            r.shade(r.oval(9 + x + r.rng.uniform(-0.3, 0.3), zy(z) + r.rng.uniform(-0.5, 0.5), 0.55, 0.75, 0.8) * (0.4 + 0.6 * r.noise(0.25, 0.25)), "#2a241c", 0.75)
    r.fill(DARK, r.box(8.6, zy(2.3), 9.4, zy(1.9)))
    for i in range(6):
        r.fill("#8d8b85", r.box(8.65 + i * 0.13, zy(2.27), 8.70 + i * 0.13, zy(1.93)))
    for x in (1.3, 3.9, 13.4, 16.0):                                      # spaces painted by the store
        r.fill("#e6e0c8", r.box(x, zy(2.4), x + 0.11, zy(0.5)), 0.8)
    r.shade(r.noise(0.1, 0.1, 1), STAIN, 0.12)

    r = p["curb"] = s.place(140, 16, 5.8, 0.18, name="island kerb")
    r.fill("#aaa89e")
    r.fill("#d9b02a", r.box(0, 0, r.mw, r.mh) * ((r.X % 0.8) < 0.4))
    r.shade(r.noise(0.3, 0.1), STAIN, 0.45)
    r = p["island"] = s.place(36, 140, 1.40, 5.80, name="island top")
    r.fill("#a8a69c")
    r.mottle(0.6, 0.6, 0.12)
    r.shade(r.noise(0.3, 0.6) ** 2, "#4a3a2c", 0.45)
    r.fill("#c9a82a", r.box(0, 0, r.mw, r.mh) - r.box(0.08, 0.08, r.mw - 0.08, r.mh - 0.08))


def apron_and_store(s, st, p):
    r = p["walk"] = s.place(300, 36, 15.6, 1.8, name="store sidewalk")
    r.fill("#a7a59c")
    r.mottle(0.8, 0.5, 0.1)
    for x in np.arange(1.3, r.mw, 1.3):
        r.shade(r.box(x, 0, x + 0.03, 1.8), SOOT, 0.5)
    r.fill("#5a3a30", r.box(6.9, 0.35, 8.7, 1.05))
    r.shade(r.oval(7.8, 0.45, 2.0, 0.7, 0.8), STAIN, 0.4)

    # indoors
    holes = [DOOR]
    w = p["infront"] = Wall(s, "north", -IX, IX, FLOOR, CEIL, 400, "front wall indoors")
    paintwall(w, st)
    for mid in (-3.95, 3.95):
        indoorwindow(w, mid - 2.05, mid + 2.05, 0.85, 2.65, "window indoors %s" % ("west" if mid < 0 else "east"), 4)
    w = p["inback"] = Wall(s, "south", -IX, IX, FLOOR, CEIL, 400, "back wall indoors")
    paintwall(w, st)
    r = w.r
    x = w.x(4.5)
    r.fill("#c3c9cc", r.box(x - 0.64, 0, x + 0.64, 2.21))
    r.fill("#6d7579", r.box(x - 0.55, 0, x + 0.55, 2.11))
    r.raised(x - 0.55, 0, x + 0.55, 2.11, 0.04)
    r.letters("STAFF", x, 1.45, 0.14, "#f3ecd6", thick=0.22, thin=0.15, serif=False)
    a, b = w.span(-5.2, 3.2)
    r.fill(st["main"], r.box(a, 2.35 - FLOOR, b, 3.05 - FLOOR))
    r.letters("COLD DRINKS", (a + b) / 2, 2.55 - FLOOR, 0.30, "#f3ecd6", thick=0.2, thin=0.14, serif=False)
    w = p["inwest"] = Wall(s, "east", IB, IF, FLOOR, CEIL, 200, "west wall indoors")
    paintwall(w, st)
    r = w.r
    for y in (1.15, 1.60, 2.05):                                          # behind the till
        a, b = w.span(-4.6, -1.9)
        r.shade(r.box(a, y - 0.14, b, y - 0.03), NIGHT, 0.4)
        r.fill("#b59a6c", r.box(a, y - 0.04, b, y + 0.01))
        x, i = a + 0.05, 0
        while x < b - 0.2:
            r.fill(("#c44536", "#e8e2cc", "#3b7a57", "#d8a02e", "#4a6a9a")[i % 5], r.box(x, y + 0.01, x + 0.14, y + 0.22 + 0.06 * (i % 3)))
            x += 0.19
            i += 1
    a, b = w.span(-7.0, -5.3)
    r.fill("#59646a", r.box(a, 0.0, b, 0.95))                             # the coffee bar
    r.fill("#d9d2bc", r.box(a - 0.05, 0.95, b + 0.05, 1.02))
    for q, c in ((a + 0.15, "#b9bfc2"), (a + 0.65, "#b9bfc2"), (a + 1.2, "#8c2f26")):
        r.fill(c, r.box(q, 1.02, q + 0.36, 1.55))
        r.fill(DARK, r.box(q + 0.08, 1.10, q + 0.28, 1.28))
    card(r, "COFFEE", (a + b) / 2, 1.90, 0.20)
    w = p["ineast"] = Wall(s, "west", IB, IF, FLOOR, CEIL, 200, "east wall indoors")
    paintwall(w, st)
    indoorwindow(w, -5.70, -3.30, 1.15, 2.55, "side window indoors", 2)
    r = w.r
    a, b = w.span(-3.0, -2.0)
    r.fill("#f3ecd6", r.box(a, 1.2, b, 2.0))
    for i in range(12):
        r.fill(("#8fb0c0", "#d9a0a6", "#e8d27a")[i % 3], r.box(a + 0.05 + (i % 4) * 0.24, 1.26 + (i // 4) * 0.24, a + 0.24 + (i % 4) * 0.24, 1.44 + (i // 4) * 0.24))

    r = p["floor"] = s.place(240, 100, 13.84, 5.64, name="store floor")  # y runs from the front to the back
    r.fill("#dcd7cb")
    r.fill("#b9c3bd", ((np.floor(r.X / 0.46) + np.floor(r.Y / 0.46)) % 2).astype(np.float32))
    r.shade(r.oval(IX, 0.3, 2.0, 1.4, 0.8), STAIN, 0.55)
    r.shade(r.noise(1.0, 0.7) ** 2, STAIN, 0.45)
    r = p["ceiling"] = s.place(150, 62, 13.84, 5.64, name="store ceiling")
    r.fill("#e6e2d4")
    r.shade(np.maximum((r.X / 0.61) % 1 < 0.05, (r.Y / 0.61) % 1 < 0.05), "#8a8268", 0.5)
    for x in (2.4, 6.9, 11.4):
        for y in (1.4, 4.1):
            r.fill("#fffbe8", r.box(x - 0.6, y - 0.15, x + 0.6, y + 0.15))
    r.shade(r.oval(9.5, 3.0, 0.7, 0.5, 0.6), STAIN, 0.6)


def paintwall(w, st):
    r = w.r
    r.fill("#e4dfcd")
    r.mottle(1.4, 1.0, 0.06)
    r.fill(st["main"], r.box(0, 2.82, r.mw, 2.98))
    r.fill(st["accent"], r.box(0, 2.74, r.mw, 2.82))
    r.shade(r.box(0, 0, r.mw, 0.14), NIGHT, 0.5)
    r.shade((1 - oh.ramp(r.Y, 0.0, 0.8)) * r.noise(0.4, 0.2), STAIN, 0.45)
    r.shade(oh.ramp(r.Y, r.mh - 0.45, r.mh), STAIN, 0.3)


def indoorwindow(w, a0, a1, sill, head, name, lights):
    q = w.cut(a0 - 0.07, a1 + 0.07, sill - 0.07, head + 0.07, name)
    x0, y0, x1, y1 = 0.07, 0.07, q.mw - 0.07, q.mh - 0.07
    q.fill(ALU)
    m = q.box(x0, y0, x1, y1)
    q.fill("#c4dbe2", m)
    q.fill("#96a27a", q.box(x0, y0, x1, y0 + 0.60))
    q.fill("#77756f", q.box(x0, y0, x1, y0 + 0.42))
    q.fill("#d9d4c2", q.box(x0, y0 + 0.62, x1, y0 + 0.90) * ((q.X % 1.9) < 0.12))
    q.fill("#8a8f90", q.box(x0, y0 + 0.90, x1, y0 + 1.02) * ((q.X % 1.9) < 1.2), 0.8)
    for i in range(1, lights):
        x = x0 + (x1 - x0) * i / lights
        q.fill(ALU, q.box(x - 0.03, y0, x + 0.03, y1))


def fittings(s, st, p):
    r = p["counter"] = s.place(96, 36, 3.0, 1.0, name="cashier counter")
    r.fill(st["shop"])
    for x in (0.08, 1.05, 2.02):
        r.raised(x, 0.14, x + 0.9, 0.80, 0.04, sunk=True)
    for i in range(14):
        r.fill(("#c44536", "#d8a02e", "#3b7a57", "#e8e2cc", "#4a6a9a")[i % 5], r.box(0.1 + i * 0.2, 0.55, 0.25 + i * 0.2, 0.74))
    r.fill("#c9cccc", r.box(0, 0.50, r.mw, 0.55))
    r.fill(DARK, r.box(0, 0, r.mw, 0.10))
    r = p["countertop"] = s.place(96, 28, 3.1, 0.82, name="counter top")
    r.fill("#d9d2bc")
    r.mottle(0.2, 0.2, 0.1)
    r.fill("#b9bfc2", r.box(0.15, 0.2, 0.75, 0.6))
    for i in range(8):
        r.fill(("#c44536", "#d8a02e", "#3b7a57", "#6a4a6a")[i % 4], r.oval(1.0 + i * 0.13, 0.25 + 0.12 * (i % 2), 0.055, 0.055))
    r.fill("#f3ecd6", r.box(2.3, 0.2, 2.75, 0.55))
    r = p["till"] = s.place(20, 14, 0.5, 0.35, name="the till")
    r.fill("#3a3d40")
    r.fill("#a9c4a0", r.box(0.07, 0.20, 0.43, 0.30))
    r.fill("#c9cccc", r.box(0.08, 0.05, 0.42, 0.14) * ((r.X / 0.07) % 1 < 0.6))
    r = p["shelf"] = s.place(128, 66, 3.2, 1.64, name="snack shelves")
    r.fill("#6b655c")
    for j in range(4):
        y = 0.08 + j * 0.39
        x, i = 0.05, j * 2
        while x < 3.0:
            wd = r.rng.uniform(0.12, 0.28)
            r.fill(("#c44536", "#d8a02e", "#3b7a57", "#e8e2cc", "#4a6a9a", "#c9783a")[i % 6], r.box(x, y + 0.05, x + wd, y + r.rng.uniform(0.22, 0.34)))
            r.fill("#f3ecd6", r.box(x + wd * 0.2, y + 0.11, x + wd * 0.8, y + 0.17), 0.8)
            x += wd + 0.025
            i += 1 + (r.rng.random() < 0.4)
        r.fill("#c9cccc", r.box(0, y, 3.2, y + 0.05))
        r.shade(r.box(0, y + 0.34, 3.2, y + 0.39), NIGHT, 0.45)
    r = p["shelfend"] = s.place(34, 66, 0.84, 1.64, name="shelf end")
    r.fill("#8a8478")
    r.fill("#f2dc6a", r.box(0.08, 1.15, 0.76, 1.55))
    r.letters("SALE", 0.42, 1.27, 0.16, "#8c2f26", thick=0.24, thin=0.16, serif=False)
    for i in range(6):
        r.fill(("#c44536", "#3b7a57", "#d8a02e")[i % 3], r.box(0.1 + (i % 3) * 0.23, 0.2 + (i // 3) * 0.42, 0.3 + (i % 3) * 0.23, 0.55 + (i // 3) * 0.42))
    r = p["shelftop"] = s.place(24, 80, 0.84, 3.2, name="shelf top")
    r.fill("#59544c")
    for i in range(12):
        r.fill(("#b08b5a", "#c44536", "#d9d2bc")[i % 3], r.box(0.15, 0.1 + i * 0.26, 0.69, 0.30 + i * 0.26), 0.9)
    r = p["cooler"] = s.place(336, 90, 8.4, 2.20, name="drink coolers")
    r.fill("#2b2f33")
    for k in range(6):
        a = 0.12 + k * 1.4
        m = r.box(a, 0.28, a + 1.16, 1.98)
        r.fill("#bfe0e8", m)
        for j in range(4):
            y = 0.34 + j * 0.41
            for i in range(7):
                c = ("#c44536", "#3b7a57", "#d8a02e", "#e8e2cc", "#4a6a9a", "#6a3a2a")[(k + j + (i // 3)) % 6]
                r.fill(c, r.box(a + 0.06 + i * 0.156, y, a + 0.17 + i * 0.156, y + 0.23))
                r.fill(c, r.box(a + 0.09 + i * 0.156, y + 0.23, a + 0.14 + i * 0.156, y + 0.31))
            r.fill("#c9cccc", r.box(a, y - 0.04, a + 1.16, y))
        r.light(r.line(a + 0.2, 0.3, a + 0.75, 1.95, 0.12) * m, "#ffffff", 0.35)
        r.fill("#c9cccc", r.box(a + 1.04, 0.85, a + 1.10, 1.45))
    r.fill("#c9cccc", r.box(0, 2.14, r.mw, 2.20))
    r = p["ice"] = s.place(66, 62, 1.65, 1.56, name="ice chest")
    r.fill("#edeae1")
    r.mottle(0.5, 0.5, 0.05)
    r.fill("#3a78a8", r.box(0.10, 1.05, 1.55, 1.45))
    r.letters("ICE", 0.82, 1.12, 0.27, "#f3f6f8", thick=0.24, thin=0.17, serif=False)
    for a in (0.12, 0.86):
        r.fill("#879096", r.box(a, 0.12, a + 0.66, 0.90))
        r.raised(a, 0.12, a + 0.66, 0.90, 0.04)
        r.fill(DARK, r.box(a + 0.26, 0.72, a + 0.40, 0.78))
    r.shade(r.box(0, 0, r.mw, 0.2) * r.noise(0.2, 0.2), STAIN, 0.6)
    r = p["air"] = s.place(26, 60, 0.62, 1.50, name="air and vacuum")
    r.fill(st["main"])
    r.fill(st["accent"], r.box(0.09, 0.93, 0.53, 1.29))
    r.letters("AIR", 0.31, 1.03, 0.16, "#2b2825", thick=0.24, thin=0.17, serif=False)
    r.fill(DARK, r.oval(0.31, 0.55, 0.20, 0.22))
    r.fill(st["main"], r.oval(0.31, 0.55, 0.12, 0.14))
    r.shade(r.box(0, 0, r.mw, 0.3), STAIN, 0.4)

    r = p["pump"] = s.place(40, 80, 0.94, 1.90, name="fuel pump face")
    r.fill(st["wall"])
    r.fill(st["main"], r.box(0, 1.08, r.mw, 1.80))
    r.fill(st["accent"], r.box(0, 1.78, r.mw, 1.90))
    r.fill(DARK, r.box(0.15, 1.30, 0.79, 1.72))
    r.fill("#a9c4a0", r.box(0.21, 1.45, 0.73, 1.66))
    for i, t in enumerate(("87", "89", "93")):
        x = 0.22 + i * 0.25
        r.fill(("#e8e2cc", "#e8e2cc", "#e8c53a")[i], r.box(x - 0.09, 1.08, x + 0.09, 1.28))
        r.letters(t, x, 1.12, 0.11, "#1d2022", thick=0.24, thin=0.18, serif=False)
    r.fill("#879096", r.box(0.15, 0.58, 0.42, 0.95))                      # the card slot
    r.fill(DARK, r.box(0.19, 0.80, 0.38, 0.86))
    r.fill(DARK, r.line(0.70, 0.95, 0.70, 0.62, 0.11))                    # the nozzle in its holder
    r.fill(st["accent"], r.box(0.62, 0.90, 0.82, 1.00))
    r.shade(r.box(0, 0, r.mw, 0.45) * (0.4 + 0.6 * r.noise(0.2, 0.2)), STAIN, 0.6)
    r = p["pumpend"] = s.place(28, 80, 0.64, 1.90, name="fuel pump end")
    r.fill(st["wall"])
    r.fill(st["main"], r.box(0, 1.08, r.mw, 1.80))
    r.fill(st["accent"], r.box(0, 1.78, r.mw, 1.90))
    for a, b, c, d in ((0.20, 1.45, 0.12, 0.55), (0.12, 0.55, 0.32, 0.22), (0.32, 0.22, 0.50, 0.60), (0.50, 0.60, 0.44, 0.95)):
        r.fill("#17181a", r.line(a, b, c, d, 0.06))
    r.shade(r.box(0, 0, r.mw, 0.3), STAIN, 0.5)

    r = p["column"] = s.place(14, 120, 0.42, 4.42, name="canopy column")
    r.fill(st["wall"])
    r.shade(r.box(0.30, 0, 0.42, 4.42), SOOT, 0.3)
    r.fill(st["main"], r.box(0, 0.0, r.mw, 0.76))
    r.fill(st["accent"], r.box(0, 0.76, r.mw, 0.86))
    r.shade(r.box(0, 0, r.mw, 0.4) * r.noise(0.2, 0.2), STAIN, 0.6)
    r = p["bollard"] = s.place(12, 30, 0.14, 0.96, name="bollard")
    r.fill("#e3b622")
    r.light(r.box(0.02, 0, 0.05, 0.96), "#ffffff", 0.5)
    r.fill(RUST, r.box(0, 0, r.mw, 0.5) * oh.ramp(r.noise(0.07, 0.1), 0.55, 0.8), 0.8)
    r = p["bin"] = s.place(20, 32, 0.42, 0.80, name="bin")
    r.fill("#3a3f44")
    r.fill(DARK, r.box(0.07, 0.58, 0.35, 0.72))
    r.fill("#c9cccc", r.box(0.06, 0.22, 0.36, 0.44))
    r.fill("#4a86b8", r.box(0.12, 0.26, 0.20, 0.40))
    p.update(oh.swatches(s, dict(alu="#c3c9cc", dark="#2b2f33", concrete="#9c9a93", steel=ALU, yellow="#e3b622", white="#edeae1")))


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    outdoors(s, st, p)
    apron_and_store(s, st, p)
    fittings(s, st, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def canopy(k, p, far):
    side = p["canopyside"]
    short = side.uv(0, 0, 6.4, 1.05)
    k.box(-CW, CW, CB, CT, CZ - 3.2, CZ + 3.2, side.uv(), "SNEWUD", uvs={"E": short, "W": short, "U": p["roofcan"].uv(), "D": p["soffit"].uv()})
    col = p["column"].uv()
    for ix in ISLANDS:
        for z in COLS:
            k.box(ix - 0.21, ix + 0.21, 0.18, CB, z - 0.21, z + 0.21, col, "SE" if far else "NSEW")
        for z in PUMPS:
            end = p["pumpend"].uv()
            k.box(ix - 0.32, ix + 0.32, 0.18, 2.08, z - 0.47, z + 0.47, p["pump"].uv(), "ES" if far else "NSEWU",
                  uvs={"N": end, "S": end, "U": p["white"].uv()})


def shell(k, p, far):
    p["front"].holed(k, ZF, () if far else [DOOR])
    p["back"].flat(k, ZB, -W, W, 0.0, H)
    p["west"].flat(k, -W, ZB, ZF, 0.0, H)
    p["east"].flat(k, W, ZB, ZF, 0.0, H)
    k.up(-IX, IX, IB, IF, ROOF, p["roof"].uv())


def outside(k, p, st, far):
    shell(k, p, far)
    canopy(k, p, far)
    if far:
        k.up(-IX - 0.28, IX + 0.28, IF, ZF, ROOF + 0.001, p["roof"].uv())
        return
    lamp = p["soffit"].uv(2.5, 1.35, 2.7, 1.55)                           # its own surface: the block lights it at night by this name
    for x in (-4.4, 0.0, 4.4):
        for z in (CZ - 1.55, CZ + 1.55):
            k.down(x - 0.675, x + 0.675, z - 0.325, z + 0.325, CB - 0.015, lamp, role="lamp_canopy")
    pad = p["pad"]
    k.up(-9.0, 9.0, -8.2, 8.8, PAD, pad.uv())
    edge = p["concrete"].uv()
    k.south(-9.0, 9.0, -0.45, PAD, 8.8, edge)
    k.north(-9.0, 9.0, -0.45, PAD, -8.2, edge)
    k.east(-8.2, 8.8, -0.45, PAD, 9.0, edge)
    k.west(-8.2, 8.8, -0.45, PAD, -9.0, edge)
    k.up(-7.8, 7.8, ZF, 0.30, FLOOR, p["walk"].uv())
    k.south(-7.8, 7.8, PAD, FLOOR, 0.30, edge)
    k.east(ZF, 0.30, PAD, FLOOR, 7.8, edge)
    k.west(ZF, 0.30, PAD, FLOOR, -7.8, edge)
    par = p["parapet"].uv()
    k.east(IB, IF, ROOF, H, -IX, par)
    k.west(IB, IF, ROOF, H, IX, par)
    k.south(-IX, IX, ROOF, H, IB, par)
    k.north(-IX, IX, ROOF, H, IF, par)
    cap = p["alu"].uv()
    k.up(-W, W, IF, ZF, H, cap)
    k.up(-W, W, ZB, IB, H, cap)
    k.up(-W, -IX, IB, IF, H, cap)
    k.up(IX, W, IB, IF, H, cap)
    aw = p["awning"]
    k.box(-7.25, 7.25, 2.78, 2.94, ZF, -0.55, aw.uv(), "SEWUD", uvs={"E": aw.uv(0, 0, 0.85, 0.16), "W": aw.uv(0, 0, 0.85, 0.16), "U": p["steel"].uv(), "D": p["white"].uv()})
    unit = p["unit"]
    k.box(-4.7, -2.9, ROOF, 4.95, -5.8, -4.4, unit.uv(), "NSEWU", uvs={"U": p["steel"].uv(), "E": unit.uv(0, 0, 1.4, 0.95), "W": unit.uv(0, 0, 1.4, 0.95)})
    ice = p["ice"]
    k.box(-3.07, -1.43, FLOOR, 1.70, -1.38, -0.54, p["white"].uv(), "SEWU", uvs={"S": ice.uv()})
    air = p["air"]
    k.box(7.54, 8.16, PAD, 1.50, -2.76, -2.24, p["dark"].uv(), "SNEWU", uvs={"S": air.uv(), "E": air.uv()})
    oh.jambs(k, p["alu"].uv(), "south", -1.0, 1.0, FLOOR, 2.40, ZF, ZF - IF)
    curb = p["curb"]
    post, bn = p["bollard"].uv(), p["bin"].uv()
    for ix in ISLANDS:
        k.up(ix - 0.7, ix + 0.7, CZ - 2.9, CZ + 2.9, 0.18, p["island"].uv())
        k.east(CZ - 2.9, CZ + 2.9, PAD, 0.18, ix + 0.7, curb.uv())
        k.west(CZ - 2.9, CZ + 2.9, PAD, 0.18, ix - 0.7, curb.uv())
        k.south(ix - 0.7, ix + 0.7, PAD, 0.18, CZ + 2.9, curb.uv(0, 0, 1.4, 0.18))
        k.north(ix - 0.7, ix + 0.7, PAD, 0.18, CZ - 2.9, curb.uv(0, 0, 1.4, 0.18))
        for sgn in (-1, 1):
            z = CZ + sgn * 2.68
            for x in (ix - 0.42, ix + 0.42):
                k.box(x - 0.07, x + 0.07, 0.18, 1.14, z - 0.07, z + 0.07, post, "NSEWU", uvs={"U": p["yellow"].uv()})
            z = CZ + sgn * 2.26
            k.box(ix - 0.21, ix + 0.21, 0.18, 0.98, z - 0.21, z + 0.21, bn, "NSEWU", uvs={"U": p["dark"].uv()})


def inside(k, p, st):
    k.start_inside()
    k.up(-IX, IX, IB, IF, FLOOR + 0.008, p["floor"].uv(), us=(0.25, 0.5, 0.75))
    k.down(-IX, IX, IB, IF, CEIL, p["ceiling"].uv(), us=(0.5,))
    k.up(-1.0, 1.0, IF, ZF, FLOOR + 0.006, p["concrete"].uv())
    p["infront"].holed(k, IF, [DOOR])
    p["inback"].flat(k, IB, -IX, IX, FLOOR, CEIL)
    p["inwest"].flat(k, -IX, IB, IF, FLOOR, CEIL)
    p["ineast"].flat(k, IX, IB, IF, FLOOR, CEIL)
    c = p["counter"]
    k.box(-6.1, -3.1, FLOOR, 1.14, -3.575, -2.825, c.uv(), "NSEW", uvs={"E": c.uv(0, 0, 0.75, 1.0), "W": c.uv(0, 0, 0.75, 1.0)})
    k.box(-6.15, -3.05, 1.14, 1.20, -3.61, -2.79, p["alu"].uv(), "NSEWU", uvs={"U": p["countertop"].uv()})
    till = p["till"]
    k.box(-5.0, -4.5, 1.20, 1.55, -3.40, -3.05, p["dark"].uv(), "NSEWU", uvs={"S": till.uv()})
    sh, end = p["shelf"].uv(), p["shelfend"].uv()
    for x in (1.2, 4.1):
        k.box(x - 0.43, x + 0.43, FLOOR, 1.78, -6.0, -2.8, sh, "NSEWU", uvs={"N": end, "S": end, "U": p["shelftop"].uv()})
    cl = p["cooler"]
    k.box(-5.2, 3.2, FLOOR, 2.34, -7.32, -6.68, p["dark"].uv(), "SEWU", uvs={"S": cl.uv()})


def model(s, p, st, far, hits):
    k = Skin(s)
    outside(k, p, st, far)
    if not far:
        inside(k, p, st)
    oh.bake(k, strength=0.25 if far else 0.5, inset=1.2 if far else 0.6,
            inside=None if far else lambda q: 1.08 if abs(q[0]) < IX + 0.005 and IB - 0.005 < q[2] < IF + 0.005 and 0.05 < q[1] < CEIL + 0.02 else None)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_gas_station", STYLES, paint, model, "The painted gas station.")
