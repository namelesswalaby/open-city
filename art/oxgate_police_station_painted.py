"""Oxgate's police station, painted: buff brick, ribbon windows, the desk and the lobby are pictures.

Run with:  python3 art/build.py oxgate_police_station_painted
Today's shape and solid (art/oxgate_police_station.py), on art/lib/oc_trade.py. The frieze and the boards stay blank.
The desk sergeant's cap and coffee are on the counter, a box of doughnuts is on the briefing table and a slicker hangs
by the back door.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_public as cv
import oc_painter as op
import oc_trade as ot

BUFF, LIME, ALU, NAVY, IRON, STEEL = "#bf9c66", "#d3cbb5", "#b9bec2", "#1e2c4e", "#32353a", "#70767c"
OAK, PLASTER, BLUE, YELLOW = "#8a6038", "#dcd8c8", "#3a78d8", "#e0b030"
X, Z, T, FL, CEIL = 5.8, 4.8, 0.3, 0.04, 3.79
FRONT = [(0.0, 1.6, FL, FL + 2.3)]
REAR = [(-2.85, 3.4, FL, FL + 3.2), (3.95, 1.15, FL, FL + 2.15)]


def brickwork(r):
    cv.bricks(r, BUFF, "#d8ccb0", course=0.095, length=0.3)


def stonework(r, x0, x1):
    """The limestone courses every side shares: plinth, the belt, the cornice."""
    r.fill(LIME, r.box(x0, 0, x1, 0.68))
    r.shade(r.box(x0, 0.32, x1, 0.35) + r.box(x0, 0, x1, 0.06), "#4a4030", 0.55)
    x = x0 + 0.6
    while x < x1:
        r.shade(r.box(x, 0, x + 0.02, 0.68), "#4a4030", 0.5)
        x += 1.3
    cv.band(r, 3.99, 4.21, LIME, a=x0, b=x1)
    cv.band(r, 6.82, 7.02, LIME, a=x0, b=x1)


def paint(s, st):
    p = {}
    # front: u = x + 5.8
    p["front"] = r = ot.block(s, "front", 11.6, 7.0, 70)
    brickwork(r)
    stonework(r, 0, 11.6)
    for x in (-3.65, 3.65):
        cv.ribbon(r, x + X - 1.15, 1.05, x + X + 1.15, 2.6, LIME, ALU, seed=x, blind=0.0 if x < 0 else 0.4)
    for x, b in ((-3.55, 0.3), (0.0, 0.0), (3.55, 0.55)):
        cv.ribbon(r, x + X - 1.35, 4.65, x + X + 1.35, 6.05, LIME, ALU, seed=x, blind=b)
    r.fill(ALU, r.box(X - 0.86, 0, X + 0.86, FL + 2.38))
    r.fill("#141a20", r.box(X - 0.77, 0, X + 0.77, FL + 2.3))
    r.fill(NAVY, r.box(1.96 + X - 0.41, 1.17, 1.96 + X + 0.41, 2.15))
    r.fill("#e8e4d6", r.box(1.96 + X - 0.34, 1.24, 1.96 + X + 0.34, 2.08))
    r.fill("#c8a23f", r.oval(1.96 + X, 2.03, 0.025, 0.025))
    cv.weather(r, 6, 0.35)
    p["rear"] = r = ot.block(s, "rear", 11.6, 7.0, 55)                             # u = 5.8 - x
    brickwork(r)
    stonework(r, 0, 11.6)
    cv.ribbon(r, X - 1.35 - 1.0, 1.15, X - 1.35 + 1.0, 2.55, LIME, ALU, seed=2.0, blind=0.5)
    for x in (-2.85, 2.55):
        cv.ribbon(r, X - x - 1.3, 4.65, X - x + 1.3, 6.05, LIME, ALU, seed=x)
    u = X + 2.85
    r.fill(STEEL, r.box(u - 1.84, 0, u + 1.84, FL + 3.36))
    r.fill("#1a1d20", r.box(u - 1.7, 0, u + 1.7, FL + 3.2))
    for k in range(7):                                                            # hazard stripes on the jambs
        for a in (u - 1.82, u + 1.7):
            r.fill(YELLOW, r.box(a, 0.05 + k * 0.36, a + 0.12, 0.23 + k * 0.36))
    u = X - 3.95
    r.fill(ALU, r.box(u - 0.64, 0, u + 0.64, FL + 2.22))
    r.fill("#1a1d20", r.box(u - 0.57, 0, u + 0.57, FL + 2.15))
    r.fill(IRON, r.box(u - 0.09, 2.36, u + 0.09, 2.48))
    r.light(r.oval(u, 2.3, 0.3, 0.2, 0.8), "#ffe0a0", 0.7)
    r.fill("#8a8e90", r.box(9.9, 0.7, 10.7, 1.6))                                   # meter cabinet and conduit
    r.fill("#6a6e70", r.box(10.25, 1.6, 10.33, 3.9))
    cv.weather(r, 8, 0.45)
    for name, zs_u in (("west", lambda z: z + Z), ("east", lambda z: Z - z)):
        p[name] = r = ot.block(s, name, 9.6, 7.0, 55)
        brickwork(r)
        stonework(r, 0, 9.6)
        for z in (2.05, -1.95):
            u = zs_u(z)
            cv.ribbon(r, u - 1.05, 1.1, u + 1.05, 2.55, LIME, ALU, seed=z, blind=0.0 if z > 0 else 0.35)
            cv.ribbon(r, u - 1.2, 4.65, u + 1.2, 6.05, LIME, ALU, seed=z + 1, blind=0.25 if name == "east" and z > 0 else 0.0)
        cv.weather(r, 6, 0.4)
    r = p["east"]
    r.fill(IRON, r.box(4.62, 0.68, 4.74, 6.8))                                        # downpipe

    p["pilaster"] = r = ot.block(s, "entry pier", 0.36, 6.92, 60)
    r.fill(LIME)
    r.mottle(0.2, 1.0, 0.1)
    for y in (0.68, 1.9, 3.1, 4.3, 5.5):
        r.shade(r.box(0, y, 0.36, y + 0.025), "#4a4030", 0.55)
    cv.weather(r, 1, 0.45)
    p["lime"] = r = ot.strip(s, "limestone", 6.0, 0.62, 40)
    r.fill(LIME)
    r.mottle(0.6, 0.3, 0.1)
    for k in range(5):
        r.shade(r.box(1.2 * k, 0, 1.2 * k + 0.025, 0.62), "#4a4030", 0.5)
    r.shade(r.box(0, 0, 6, 0.07), "#3a3020", 0.45)
    r.light(r.box(0, 0.55, 6, 0.62), alpha=0.35)
    p["frieze"] = r = ot.block(s, "blank frieze", 4.98, 0.66, 80)
    r.fill(NAVY)
    r.fill("#ece8d8", r.box(0.09, 0.06, 4.89, 0.6))
    r.shade(r.box(0.09, 0.52, 4.89, 0.6), "#1c2440", 0.35)
    for x in (0.84, 2.49, 4.14):
        r.light(r.poly([(x - 0.35, 0.1), (x + 0.35, 0.1), (x + 0.06, 0.6), (x - 0.06, 0.6)]), "#fff0c0", 0.25)
    r.mottle(1.0, 0.4, 0.05)
    p["marquee"] = r = ot.block(s, "marquee edge", 3.4, 0.22, 90)
    r.fill(ALU)
    r.fill(NAVY, r.box(0, 0.05, 3.4, 0.17))
    p["alu"] = r = ot.flat(s, "aluminium", ALU, 0.12)
    p["under"] = r = ot.block(s, "marquee underside", 3.4, 1.44, 40)
    r.fill("#9ca2a8")
    r.mottle(0.6, 0.3, 0.08)
    for x in (0.85, 2.55):
        r.fill("#fff0b8", r.box(x - 0.12, 0.6, x + 0.12, 0.84))
        r.light(r.oval(x, 0.72, 0.4, 0.4, 0.9), "#ffe8a0", 0.5)
    op.glows(r, 0.73, 0.6, 0.97, 0.84)
    p["roof"] = r = ot.block(s, "roof deck", 11.6, 9.6, 14)
    r.fill("#4a4c50")
    r.mottle(1.6, 1.6, 0.14)
    for k in range(1, 5):
        r.shade(r.box(0, 1.9 * k, 11.6, 1.9 * k + 0.07), "#14161a", 0.5)
    r.fill("#5c5e60", r.box(7.6, 1.6, 9.2, 2.9), 0.8)                                # a patch
    p["plant"] = r = ot.block(s, "roof plant", 2.4, 1.0, 50)
    r.fill(STEEL)
    r.mottle(0.6, 0.4, 0.1)
    for k in range(6):
        r.shade(r.box(0.25, 0.18 + 0.12 * k, 1.35, 0.24 + 0.12 * k), "#15181a", 0.65)
    r.drip(1.9, 1.0, 0.8, 0.2, "#7a4a28", 0.6)
    p["steel"] = ot.flat(s, "steel", STEEL, 0.14, 32, 24)
    p["iron"] = ot.flat(s, "iron", IRON, 0.14, 32, 24)
    p["globe"] = r = ot.block(s, "blue globe", 0.34, 0.36, 90)
    r.fill(BLUE)
    r.fill("#a8d0ff", r.oval(0.17, 0.2, 0.11, 0.12, 0.8))
    r.shade(r.box(0, 0, 0.34, 0.05) + r.box(0, 0.31, 0.34, 0.36), "#0c1c48", 0.6)
    op.glows(r, 0.02, 0.04, 0.32, 0.32)
    p["brass"] = ot.flat(s, "brass", "#c8a23f", 0.14, 32, 24)
    p["pedestal"] = r = ot.block(s, "pedestal", 0.44, 1.12, 70)
    r.fill(LIME)
    r.mottle(0.2, 0.3, 0.1)
    r.raised(0.06, 0.1, 0.38, 1.02, 0.04, sunk=True)
    cv.weather(r, 0, 0.5)
    p["bollard"] = r = ot.block(s, "bollard", 0.16, 0.9, 90)
    r.fill(IRON)
    r.fill(ALU, r.box(0, 0.74, 0.16, 0.82))
    r.light(r.box(0.02, 0, 0.05, 0.9), alpha=0.25)
    p["yellow"] = r = ot.block(s, "yellow bollard", 0.16, 0.9, 90)
    r.fill(YELLOW)
    r.fill(IRON, r.box(0, 0.6, 0.16, 0.7) + r.box(0, 0.36, 0.16, 0.46))
    r.shade((1 - op.ramp(r.Y, 0, 0.3)), "#3a2a10", 0.5)
    p["post"] = r = ot.block(s, "call post", 0.28, 2.2, 90)
    r.fill(NAVY)
    r.fill(ALU, r.box(0.05, 1.04, 0.23, 1.4))
    for k in range(5):
        r.shade(r.box(0.08, 1.22 + 0.03 * k, 0.2, 1.232 + 0.03 * k), "#101010", 0.8)
    r.fill("#c83a30", r.oval(0.14, 1.12, 0.035, 0.035))
    r.fill(ALU, r.box(0, 1.9, 0.28, 1.96))
    r.fill(BLUE, r.box(0.04, 1.96, 0.24, 2.2))
    op.glows(r, 0.04, 1.96, 0.24, 2.2)
    p["paving"] = r = ot.block(s, "entry paving", 11.8, 1.66, 48)
    r.fill("#c8c0ac")
    r.mottle(0.5, 0.5, 0.12)
    for k in range(10):
        r.shade(r.box(1.18 * k, 0, 1.18 * k + 0.025, 1.66), "#3a3428", 0.6)
    r.shade(r.box(0, 0.81, 11.8, 0.83), "#3a3428", 0.6)
    r.shade(r.oval(3.2, 0.4, 0.07, 0.05) + r.oval(8.8, 1.2, 0.06, 0.05), "#22201c", 0.6)
    p["pad"] = r = ot.block(s, "rear pad", 10.8, 1.3, 40)
    r.fill("#8e8c84")
    r.mottle(0.8, 0.5, 0.14)
    for x in (-3.95, -1.75):
        r.fill(YELLOW, r.box(x + 5.4 - 0.06, 0, x + 5.4 + 0.06, 1.3), 0.85)
    r.shade(r.oval(2.4, 0.7, 0.7, 0.4, 0.8), "#1c1a14", 0.45)                         # oil where cruisers stand

    # ---- indoors
    p["floor"] = r = ot.block(s, "floor", 11.0, 9.0, 48)                              # v = 4.5 - z
    r.fill("#c4bcaa")
    r.mottle(0.09, 0.09, 0.16)
    r.mottle(1.6, 1.4, 0.07)
    for k in range(10):
        r.shade(r.box(1.1 * k, 0, 1.1 * k + 0.02, 5.35), "#4a4438", 0.55)
    for k in range(5):
        r.shade(r.box(0, 1.1 * k, 11, 0.02 + 1.1 * k), "#4a4438", 0.55)
    r.fill("#8c8a82", r.box(0, 5.35, 11, 9.0))                                       # the port's concrete, at the back
    r.mottle(1.2, 1.0, 0.09)
    r.shade(r.box(0, 5.3, 11, 5.4), "#2a2820", 0.6)
    for x in (-3.95, -1.75):
        r.fill(YELLOW, r.box(x + 5.5 - 0.06, 5.4, x + 5.5 + 0.06, 9.0), 0.9)
    r.shade(r.oval(2.65, 7.4, 0.8, 0.9, 0.9), "#1c1a14", 0.4)
    r.fill("#2a3a60", r.box(4.4, 0.1, 6.6, 1.1))                                      # the mat inside the door
    r.shade(r.oval(5.5, 2.4, 1.2, 1.4, 0.9), "#3a3020", 0.22)
    p["ceiling"] = r = ot.block(s, "ceiling", 11.0, 9.0, 28)
    r.fill("#e4e0d2")
    r.mottle(1.0, 1.0, 0.06)
    for k in range(19):
        r.shade(r.box(0.6 * k, 0, 0.6 * k + 0.02, 9), "#6a6458", 0.4)
    for k in range(16):
        r.shade(r.box(0, 0.6 * k, 11, 0.6 * k + 0.02), "#6a6458", 0.4)
    for x in (2.55, 6.05, 9.15):
        for z in (2.35, 6.65):
            r.fill("#fff6c8", r.box(x - 0.21, z - 0.42, x + 0.21, z + 0.42))
            r.light(r.oval(x, z, 0.8, 1.1, 0.9), "#fff0b0", 0.25)
    r.shade(r.oval(8.0, 7.5, 0.5, 0.4, 0.8), "#8a7040", 0.45)

    def wall(name, wide):
        r = ot.block(s, name, wide, CEIL - FL, 60)
        cv.room(r, PLASTER, "#6a8490", 1.15, NAVY)
        return r

    def pane(r, u0, u1, y0, y1):
        r.fill(LIME, r.box(u0 - 0.08, y0 - 0.1, u1 + 0.08, y1 + 0.08))
        ot.glazing(r, u0, y0, u1, y1, panes=3, frame=ALU, day=True)
    p["in south"] = r = wall("in front", 11.0)                                       # u = 5.5 - x
    for x in (-3.65, 3.65):
        pane(r, 5.5 - x - 1.12, 5.5 - x + 1.12, 1.05, 2.58)
    r.fill(ALU, r.box(5.5 - 0.86, 0, 5.5 + 0.86, 2.4))
    r.fill("#f0e8c8", r.oval(5.5, 3.05, 0.3, 0.3))                                    # a clock, five to midnight
    r.fill("#1c1c22", r.line(5.5, 3.05, 5.48, 3.3, 0.025) + r.line(5.5, 3.05, 5.38, 3.22, 0.035))
    p["in north"] = r = wall("in rear", 11.0)                                        # u = x + 5.5
    pane(r, 6.85 - 0.97, 6.85 + 0.97, 1.15, 2.52)
    r.fill(ALU, r.box(5.5 - 2.85 - 1.84, 0, 5.5 - 2.85 + 1.84, FL + 3.36))
    for k in range(3):                                                              # lockers
        a = 4.55 + 0.45 * k
        r.fill("#5a6a70", r.box(a, 0, a + 0.42, 1.95))
        r.raised(a + 0.03, 0.08, a + 0.39, 1.88, 0.025)
        for j in range(3):
            r.shade(r.box(a + 0.1, 1.6 + 0.07 * j, a + 0.32, 1.625 + 0.07 * j), "#101418", 0.8)
    r.fill("#5a3a22", r.box(7.9, 2.1, 8.5, 2.7))                                      # keys on their hooks
    for k in range(8):
        x, y = 7.99 + 0.14 * (k % 4), 2.3 + 0.24 * (k // 4)
        r.fill("#c8a23f", r.oval(x, y + 0.04, 0.03, 0.03) + r.box(x - 0.01, y - 0.1, x + 0.01, y))
    cv.figure_coat(r, 10.55, 0.75, "#c8a830", "#22304a")                              # slicker and cap
    p["in west"] = r = wall("in west", 9.0)                                          # u = 4.5 - z
    for z in (2.05, -1.95):
        pane(r, 4.5 - z - 1.0, 4.5 - z + 1.0, 1.1, 2.53)
    r.fill(NAVY, r.box(4.5 - 2.3 - 0.93, 2.62, 4.5 - 2.3 + 0.93, 3.55))
    r.fill("#e8e4d4", r.box(4.5 - 2.3 - 0.85, 2.7, 4.5 - 2.3 + 0.85, 3.47))
    for x, y in ((1.5, 2.78), (2.0, 2.95), (2.55, 2.8)):
        r.fill("#f8f4e8", r.box(x, y, x + 0.36, y + 0.44))
        r.shade(r.box(x, y, x + 0.36, y + 0.03), "#3a3428", 0.5)
        r.fill("#c83a30", r.oval(x + 0.18, y + 0.4, 0.025, 0.025))
    p["in east"] = r = wall("in east", 9.0)                                          # u = z + 4.5
    for z in (2.05, -1.95):
        pane(r, z + 4.5 - 1.0, z + 4.5 + 1.0, 1.1, 2.53)
    r.fill("#b8342c", r.box(4.55, 0.35, 4.8, 1.0) + r.box(4.62, 1.0, 4.72, 1.12))        # extinguisher
    r.fill("#5a3a22", r.box(0.6, 2.75, 2.0, 3.55))                                    # a commendation or two
    for a in (0.72, 1.38):
        r.fill("#f0e8d0", r.box(a, 2.86, a + 0.5, 3.44))
        r.fill("#c8a23f", r.oval(a + 0.25, 3.0, 0.08, 0.08))
    p["counter"] = r = ot.block(s, "counter", 4.2, 0.96, 80)
    r.fill(OAK)
    r.mottle(0.1, 0.6, 0.14)
    for k in range(4):
        r.raised(0.12 + 1.03 * k, 0.14, 1.04 + 1.03 * k, 0.82, 0.04, sunk=True)
    r.fill(NAVY, r.box(0, 0, 4.2, 0.1))
    r.fill("#c8a23f", r.oval(2.1, 0.5, 0.2, 0.2))
    r.fill(NAVY, r.oval(2.1, 0.5, 0.11, 0.11))
    p["top"] = r = ot.block(s, "counter top", 4.28, 0.94, 70)
    r.fill(LIME)
    r.mottle(0.4, 0.3, 0.14)
    r.fill(NAVY, r.oval(0.55, 0.3, 0.2, 0.17))                                        # the sergeant's cap
    r.fill("#10141c", r.box(0.4, 0.06, 0.7, 0.14))
    r.fill("#c8a23f", r.oval(0.55, 0.23, 0.04, 0.03))
    r.fill("#f0ecdc", r.box(2.6, 0.12, 3.1, 0.5))                                     # the day book
    for k in range(6):
        r.shade(r.box(2.66, 0.17 + 0.05 * k, 3.04, 0.182 + 0.05 * k), "#202838", 0.6)
    r.fill("#e8e4dc", r.oval(3.4, 0.3, 0.09, 0.09))
    r.fill("#3a241a", r.oval(3.4, 0.3, 0.06, 0.06))
    r.fill(ALU, r.box(1.9, 0.06, 2.38, 0.4))
    p["screen"] = r = ot.block(s, "security glass", 4.1, 1.24, 64)
    r.fill("#2a4448")
    r.mottle(1.0, 0.6, 0.08)
    r.light(r.line(0.3, 0, 1.3, 1.24, 0.3, 0.2) + r.line(2.9, 0, 3.6, 1.24, 0.14, 0.1), "#d8f0f0", 0.28)
    for x in (0.0, 0.65, 2.05, 3.4, 4.04):
        r.fill(ALU, r.box(x, 0, x + 0.06, 1.24))
    r.fill(ALU, r.box(0, 1.17, 4.1, 1.24) + r.box(0, 0, 4.1, 0.05))
    r.fill("#c8a23f", r.oval(2.08, 0.5, 0.14, 0.14))
    for k in range(-2, 3):
        r.shade(r.box(1.98, 0.5 + 0.045 * k, 2.18, 0.515 + 0.045 * k), "#3a2a08", 0.8)
    p["monitor"] = r = ot.block(s, "monitor", 0.42, 0.3, 120)
    r.fill(IRON)
    r.fill("#1e6a6a", r.box(0.04, 0.04, 0.38, 0.26))
    for k in range(5):
        r.fill("#8ae8d0", r.box(0.07, 0.07 + 0.038 * k, 0.16 + 0.05 * ((k * 3) % 4), 0.084 + 0.038 * k))
    op.glows(r, 0.04, 0.04, 0.38, 0.26)
    p["bench"] = r = ot.strip(s, "bench", 1.72, 0.48, 60)
    r.fill(OAK)
    r.mottle(0.6, 0.08, 0.16)
    for y in (0.15, 0.31):
        r.shade(r.box(0, y, 1.72, y + 0.02), "#2a1808", 0.7)
    p["kiosk"] = r = ot.block(s, "kiosk", 0.56, 1.68, 90)
    r.fill(STEEL)
    r.fill(NAVY, r.box(0, 1.6, 0.56, 1.68))
    r.fill(IRON, r.box(0.05, 0.92, 0.51, 1.54))
    r.fill("#1e6a6a", r.box(0.09, 0.98, 0.47, 1.48))
    for x0, y0, x1, y1 in ((0.09, 1.1, 0.47, 1.22), (0.2, 0.98, 0.3, 1.48), (0.09, 1.34, 0.47, 1.3)):
        r.fill("#8ae8d0", r.line(x0, y0, x1, y1, 0.018))
    for x, y in ((0.16, 1.14), (0.36, 1.33), (0.27, 1.42)):
        r.fill("#ff8a50", r.oval(x, y, 0.022, 0.022))
    op.glows(r, 0.09, 0.98, 0.47, 1.48)
    r.fill("#101214", r.box(0.14, 0.72, 0.42, 0.76))
    r.fill(YELLOW, r.box(0.14, 0.45, 0.42, 0.62))
    p["table"] = r = ot.block(s, "briefing table", 2.2, 0.84, 60)
    r.fill(OAK)
    r.mottle(0.1, 0.5, 0.14)
    r.raised(0.1, 0.1, 2.1, 0.72, 0.05, sunk=True)
    p["table top"] = r = ot.block(s, "table top", 2.26, 1.06, 70)
    r.fill(LIME)
    r.mottle(0.4, 0.3, 0.12)
    r.fill("#e88aa0", r.box(0.25, 0.3, 0.85, 0.75))                                    # doughnuts, two gone
    r.fill("#f4e8d8", r.box(0.29, 0.34, 0.81, 0.71))
    for i, (x, y) in enumerate(((0.38, 0.43), (0.55, 0.43), (0.72, 0.43), (0.38, 0.62))):
        r.fill(("#b8783a", "#7a4a28", "#e890a8", "#b8783a")[i], r.oval(x, y, 0.075, 0.075))
        r.fill("#f4e8d8", r.oval(x, y, 0.022, 0.022))
    r.fill("#d8c49a", r.box(1.3, 0.2, 1.75, 0.82))                                    # a case folder and a map pin
    r.fill("#f0ecdc", r.box(1.35, 0.28, 1.7, 0.7))
    r.fill("#c83a30", r.oval(1.55, 0.64, 0.03, 0.03))
    return p


def outside(t, p, far):
    t.wall("south", Z, -X, X, 0, 7.0, p["front"], [] if far else FRONT)
    t.wall("north", -Z, -X, X, 0, 7.0, p["rear"], [] if far else REAR)
    t.face("west", -Z, Z, 0, 7.0, -X, p["west"], whole=True)
    t.face("east", -Z, Z, 0, 7.0, X, p["east"], whole=True)
    # the parapet: front with its raised crest, lower at the sides and back
    for way, at, a0, a1, top in (("south", Z, -X, X, 7.61), ("north", -Z, -X, X, 7.48), ("west", -X, -Z, Z, 7.48), ("east", X, -Z, Z, 7.48)):
        t.face(way, a0, a1, 7.0, top, at, p["lime"], ground=False)
    t.box((0, 7.77, Z - T / 2), (5.9, 0.33, T), p["lime"], sides="S" if far else "SNEWU")
    if not far:
        ia, ib = X - T, Z - T
        for way, at, a0, a1, top in (("north", ib, -X, X, 7.61), ("south", -ib, -X, X, 7.48), ("east", -ia, -ib, ib, 7.48), ("west", ia, -ib, ib, 7.48)):
            t.face(way, a0, a1, 7.14, top, at, p["lime"], ground=False)
        t.flat_up(-X, X, ib, Z, 7.61, p["lime"], whole=True)
        t.flat_up(-X, X, -Z, -ib, 7.48, p["lime"], whole=True)
        for a, b in ((-X, -ia), (ia, X)):
            t.flat_up(a, b, -ib, ib, 7.48, p["lime"], whole=True)
    t.flat_up(-X + T, X - T, -Z + T, Z - T, 7.14, p["roof"], whole=True)
    t.face("south", -2.49, 2.49, 7.03, 7.69, Z + 0.03, p["frieze"], whole=True, ground=False)
    # the entry: limestone piers and the aluminium marquee
    for x in (-1.42, 1.42):
        t.box((x, 3.41, Z + 0.08), (0.36, 6.92, 0.2), p["pilaster"], sides="S" if far else "SEW")
    t.box((0, 3.12, Z + 0.72), (3.4, 0.22, 1.44), p["marquee"], sides="SEWUD", per={"U": p["alu"], "D": p["under"]})
    # roof plant and the radio mast
    t.box((-2.25, 7.66, -1.65), (2.4, 1.04, 1.8), p["plant"], sides="SEWU" if far else "SNEWU", per={"U": p["alu"]})
    cv.strut(t, p["alu"], (3.45, 7.14, -2.35), (3.45, 10.6, -2.35), 0.12)
    if not far:
        t.box((3.45, 7.32, -2.35), (0.64, 0.36, 0.64), p["steel"], sides="SNEWU")
        for y in (9.45, 10.05):
            cv.strut(t, p["alu"], (2.97, y, -2.35), (3.93, y, -2.35), 0.05)
            cv.strut(t, p["alu"], (3.45, y, -2.83), (3.45, y, -1.87), 0.05)
        t.box((3.45, 10.52, -2.35), (0.16, 0.18, 0.16), p["globe"], sides="SNEWU")
    # the rear hood
    t.box((3.95, 2.54, -Z - 0.4), (1.6, 0.08, 0.8), p["iron"], sides="NEWUD")
    # the entry's lanterns, bollards and call post
    for x in (-1.65, 1.65):
        z = Z + 0.92
        t.box((x, 0.62, z), (0.46, 1.16, 0.46), p["pedestal"], sides="SEW" if far else "SNEWU")
        t.box((x, 1.78, z), (0.34, 0.36, 0.34), p["globe"], sides="SEW" if far else "SNEWUD")
        if not far:
            t.box((x, 1.42, z), (0.14, 0.38, 0.14), p["iron"], sides="SNEW")
            t.box((x, 1.99, z), (0.14, 0.08, 0.14), p["brass"], sides="SNEWU")
    t.box((5.15, 1.14, Z + 1.05), (0.28, 2.2, 0.24), p["post"], sides="SEW" if far else "SNEWU")
    if far:
        return
    for x in (-4.75, -2.75, 2.75, 4.15):
        t.box((x, 0.48, Z + 1.25), (0.16, 0.88, 0.16), p["bollard"], sides="SNEWU")
    for x in (-4.72, -0.98):
        t.box((x, 0.49, -Z - 0.32), (0.16, 0.9, 0.16), p["yellow"], sides="SNEWU")
    t.flat_up(-5.9, 5.9, Z, Z + 1.66, FL, p["paving"], whole=True)
    t.flat_up(-5.4, 5.4, -Z - 1.3, -Z, FL, p["pad"], whole=True)
    cv.reveals(t, p["alu"], "x", Z - T, Z, 0.0, 1.6, FL, 2.3)
    cv.reveals(t, p["steel"], "x", -Z, -Z + T, -2.85, 3.4, FL, 3.2)
    cv.reveals(t, p["alu"], "x", -Z, -Z + T, 3.95, 1.15, FL, 2.15)
    # the rolled-up port door, seen from the street
    t.face("north", -4.52, -1.18, 2.9, 3.24, -Z + 0.1, p["plant"], whole=True, ground=False)


def inside(t, p):
    a, b, c, d = -X + T, X - T, -Z + T, Z - T
    t.flat_up(a, b, c, d, FL, p["floor"], whole=True)
    t.flat_up(a, b, c, d, CEIL, p["ceiling"], down=True, whole=True)
    t.wall("north", d, a, b, FL, CEIL, p["in south"], FRONT)
    t.wall("south", c, a, b, FL, CEIL, p["in north"], REAR)
    t.face("east", c, d, FL, CEIL, a, p["in west"], whole=True)
    t.face("west", c, d, FL, CEIL, b, p["in east"], whole=True)
    t.face("south", -4.52, -1.18, 2.9, 3.24, c + 0.04, p["plant"], whole=True, ground=False)
    # the front door, swung in
    t.box((-0.7, FL + 1.13, Z - 0.86), (0.06, 2.24, 1.14), p["screen"], sides="EWSNU", per={"S": p["alu"], "N": p["alu"], "U": p["alu"]})
    # the desk and its glass
    t.box((0.55, FL + 0.48, -0.25), (4.2, 0.96, 0.86), p["counter"], sides="SNEW")
    t.box((0.55, FL + 0.99, -0.25), (4.28, 0.06, 0.94), p["top"], sides="SNEWU")
    t.box((0.55, FL + 1.66, -0.15), (4.1, 1.24, 0.08), p["screen"], sides="SNEWU", per={"E": p["alu"], "W": p["alu"], "U": p["alu"]})
    for x in (-0.45, 1.45):
        t.box((x, FL + 1.17, -0.42), (0.42, 0.3, 0.16), p["iron"], sides="NEWU")
        t.face("north", x - 0.21, x + 0.21, FL + 1.02, FL + 1.32, -0.505, p["monitor"], whole=True, ground=False)
    # waiting benches
    for z in (1.55, 3.05):
        t.box((-3.75, FL + 0.46, z), (1.72, 0.07, 0.48), p["bench"], sides="SNEWUD")
        for x in (-4.45, -3.05):
            t.box((x, FL + 0.22, z), (0.07, 0.44, 0.42), p["iron"], sides="SNEW")
    # the kiosk and the briefing table
    t.box((4.45, FL + 0.84, 2.35), (0.64, 1.68, 0.56), p["kiosk"], sides="SNEWU", per={"S": p["steel"], "N": p["steel"], "E": p["steel"], "U": p["steel"]})
    t.box((1.95, FL + 0.42, -3.15), (2.2, 0.84, 1.0), p["table"], sides="SNEW")
    t.box((1.95, FL + 0.86, -3.15), (2.26, 0.05, 1.06), p["table top"], sides="SNEWU")


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_police_station", {"": {"seed": 29}}, paint, model,
         "Oxgate's police station, painted: buff brick on a limestone plinth, ribbon windows, a blank frieze, the aluminium "
         "marquee between two blue lanterns, radio mast, the open lobby door, port and officers' door, and the walkable "
         "ground floor with the sergeant's glassed desk, benches, kiosk and briefing table.")
