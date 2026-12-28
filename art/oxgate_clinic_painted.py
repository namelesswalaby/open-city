"""The painted clinic: today's `oxgate_clinic` (72 x 36 m, three storeys, parapet 13.2 m, the atrium's crest 14.4 m) drawn
the painted way. A working outpatient clinic: blinds half down upstairs, the waiting room's ferns and notices downstairs,
the hours taped beside the doors, oxygen in its cage and the clinical bins at the ends.

Same two ways in, lobby, desk, waiting chairs, kiosk and solid shape as today's model, which is not changed. Window bays,
the cobalt band, the blank sign panels, the shut side doors and everything stacked at the ends are paint. It has a far
copy, <name>_far.

Run with:  python3 art/build.py oxgate_clinic_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import kit_furniture_store_painted as fs
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin

np = op.np
DARK, card = fs.DARK, fs.card

X, N, S, T = 36.0, -18.0, 18.0, 0.36
BOT, FLOOR, F2, CEIL, PAR, ROOF, CREST, ATRIUM = -0.45, 0.04, 4.40, 4.24, 13.20, 12.65, 14.40, 14.10
LX, IN, IS = 13.88, N + T, S - T              # the lobby's inner faces
RX, VZ = 7.14, 16.20                          # the recess: its inner half width, and its back wall's face
SOFFIT = 4.05
BAYS = (-31.5, -25.5, -19.5, -13.5, 13.5, 19.5, 25.5, 31.5)
END_BAYS = (-12.0, -4.5, 4.5, 12.0)
COLUMNS = (-6.80, -2.60, 2.60, 6.80)
CLUSTERS = ((-8.20, 7.50), (-8.20, -7.50), (8.20, 10.60), (8.20, -10.60))
DOORS = {1: (0.0, 2.80, FLOOR, 2.59), -1: (0.0, 2.60, FLOOR, 2.59)}

STYLE = dict(seed=9151, trim="#4c5660", white="#e5e3dc", dark="#c5c2b8", cobalt="#26527a")


# ------------------------------------------------------------------ outside
def plant(q, x, y, big=1.0):
    q.fill("#8a5a3c", q.poly([(x - 0.2 * big, y), (x + 0.2 * big, y), (x + 0.27 * big, y + 0.4 * big), (x - 0.27 * big, y + 0.4 * big)]))
    for dx, dy, r in ((0, 0.8, 0.33), (-0.24, 0.62, 0.22), (0.24, 0.66, 0.24), (0.04, 1.1, 0.22)):
        q.fill("#3f6a42", q.oval(x + dx * big, y + dy * big, r * big, r * big * 0.85))
        q.light(q.oval(x + (dx - 0.07) * big, y + (dy + 0.08) * big, r * 0.4 * big, r * 0.3 * big), "#c8e0a0", 0.3)


def bay(w, a, i, note=None):
    """A three-storey window bay: two spandrels, three panes, what the floor inside shows."""
    q = w.cut(a - 1.73, a + 1.73, 1.40, 12.00, "bay at %.1f" % a)
    q.fill(STYLE["dark"])
    q.raised(0, 0, q.mw, q.mh, 0.05)
    for floor, (y0, y1) in enumerate(((1.40, 3.92), (4.78, 8.22), (9.08, 12.0))):
        b, t = y0 - 1.40 + (0.12 if not floor else 0), y1 - 1.40 - (0.12 if floor == 2 else 0)
        k = i * 3 + floor
        blind = (0.0, 0.35, 0.6, 0.2, 0.85)[(k * 7) % 5] if floor else 0.0
        warm = 0.7 if (k * 5) % 7 < 2 or not floor else 0.0
        op.pane(q, 0.11, b, q.mw - 0.11, t, seed_x=a + floor, warm=warm, blind=blind)
        if floor and (k * 3) % 8 == 1:                                    # somebody at the window
            q.fill("#31404a", q.oval(1.1, b + 1.25, 0.17, 0.2))
            q.fill("#31404a", q.poly([(0.72, b), (1.5, b), (1.36, b + 1.0), (0.86, b + 1.0)]))
        if floor == 1 and i % 4 == 2:
            plant(q, 2.55, b, 0.8)
        if not floor:
            m = q.box(0.11, b, q.mw - 0.11, t)
            q.fill("#d9e2e4", m * ((q.X / 0.24) % 1 < 0.55) * q.box(0.11, b + 1.05, q.mw - 0.11, t), 0.45)     # vertical blinds
            if i % 2 == 0:
                plant(q, 0.75, b + 0.05)
                q.fill("#34506b", q.box(1.8, b, 3.0, b + 0.5))
                q.fill("#34506b", q.box(1.9, b + 0.4, 2.9, b + 0.95))
            else:
                plant(q, 2.7, b + 0.05, 0.85)
            if note:
                card(q, note, 1.14 if i % 2 else 2.32, b + 1.55, 2.0, 1.25, "#f3f4ee", STYLE["cobalt"])
        q.fill(STYLE["trim"], q.box(q.mw / 2 - 0.04, b, q.mw / 2 + 0.04, t))
        q.shade(q.box(0.11, t - 0.16, q.mw - 0.11, t), NIGHT, 0.4)
    for y in (4.35, 8.65):
        q.fill(STYLE["dark"], q.box(0, y - 1.40 - 0.43, q.mw, y - 1.40 + 0.43))
        q.light(q.box(0, y - 1.40 + 0.36, q.mw, y - 1.40 + 0.43), "#ffffff", 0.35)
        q.shade(q.box(0, y - 1.40 - 0.43, q.mw, y - 1.40 - 0.35), SOOT, 0.5)
        for x in (0.5, 1.7, 2.9):
            q.drip(x, y - 1.40 - 0.43, 0.5, 0.09, STAIN, 0.25)
    w.band(1.24, 1.40, "#d6d3ca", a - 1.83, a + 1.83)
    w.r.drip(w.x(a - 1.6), 1.24 - BOT, 0.9, 0.12, STAIN, 0.35)
    w.r.drip(w.x(a + 1.55), 1.24 - BOT, 0.6, 0.1, STAIN, 0.3)


def precast(w, a0, a1, top):
    r = w.r
    r.fill(STYLE["white"])
    r.mottle(3.0, 2.0, 0.07)
    y = r.Y + w.y0
    r.shade((((y - 0.25) / 2.15) % 1 < 0.014) | (((r.X + 0.2) / 3.0) % 1 < 0.006), "#8a877c", 0.55)
    fs.footing(w, a0, a1, BOT, 0.42)
    r.shade(w.box(a0, a1, top - 1.1, top) * oh.ramp(y, top - 1.1, top) * (0.35 + 0.65 * r.noise(0.5, 1.4)), STAIN, 0.5)


def front(w, south):
    """The south or north face: two wings, and over the recess the atrium's glass."""
    r = w.r
    precast(w, -X, X, PAR)
    w.band(PAR - 0.2, PAR, STYLE["dark"])
    for a in (-X + 0.35, -22.5, 22.5, X - 0.35):
        r.fill(STYLE["dark"], w.box(a - 0.25, a + 0.25, 0.42, PAR - 0.2), 0.8)
    notes = ("FLU/SHOTS", None, "WALK/INS", None, None, "BLOOD/DRAWS", None, "MASKS/PLEASE")
    if not south:
        notes = (None, "FREE/CHECKS", None, None, "NOW/HIRING", None, "FLU/SHOTS", None)
    for i, a in enumerate(BAYS):
        bay(w, a, i + (0 if south else 3), notes[i])
    w.band(4.16, 4.44, STYLE["cobalt"], -X + 0.05, X - 0.05)
    # the atrium: its crest, the cap, the three-storey glass, the blank sign
    precast_top = w.box(-7.5, 7.5, PAR - 0.2, CREST)
    r.fill(STYLE["white"], precast_top)
    w.band(CREST - 0.2, CREST, STYLE["cobalt"], -7.7, 7.7)
    for a in (-7.5, 7.5):
        r.shade(w.box(a - 0.05, a + 0.05, 4.44, CREST - 0.2), SOOT, 0.6)
    q = w.cut(-6.28, 6.28, 6.32, 12.88, "atrium glass")
    q.fill(STYLE["trim"])
    for i in range(4):
        for j in range(2):
            x0, y0 = 0.08 + i * 3.1, 0.08 + j * 3.2
            op.pane(q, x0 + 0.05, y0 + 0.05, x0 + 3.05, y0 + 3.15, seed_x=i * 3 + j, warm=0.55 if (i + 2 * j) % 3 else 0.25)
    for j, y in enumerate((0.13, 3.33)):                                   # the stair and the landings behind the glass
        q.fill("#e8e4d8", q.box(0.1, y + 0.9, 12.46, y + 1.0), 0.75)
        for x in np.arange(0.5, 12.3, 0.62):
            q.fill("#8d969c", q.box(x, y, x + 0.05, y + 0.9), 0.6)
        q.fill("#aab3b7", q.line(6.5 if j else 3.3, y, 9.3 if j else 6.1, y + 3.0, 0.35), 0.55)
    plant(q, 1.2, 0.13, 1.4)
    plant(q, 11.3, 3.33, 1.2)
    q.fill("#31404a", q.oval(4.6, 4.95, 0.17, 0.2))
    q.fill("#31404a", q.poly([(4.25, 3.33), (4.95, 3.33), (4.82, 4.72), (4.38, 4.72)]))
    q = w.cut(-6.50, 6.50, 4.62, 5.58, "sign panel")                      # blank: the clinic's name goes on it
    q.fill(STYLE["trim"])
    q.fill("#f6f5f0", q.box(0.07, 0.07, q.mw - 0.07, q.mh - 0.07))
    q.mottle(2.0, 0.5, 0.04)
    for x in (0.8, 4.9, 8.6, 12.1):
        q.drip(x, q.mh - 0.07, 0.55, 0.08, STAIN, 0.22)
    for a in (-9.3, 9.3):
        x = w.x(a)
        r.fill(STYLE["cobalt"], r.box(x - 0.45, 1.9 - BOT, x + 0.45, 2.8 - BOT))
        r.fill("#f6f5f0", r.box(x - 0.13, 2.05 - BOT, x + 0.13, 2.65 - BOT))
        r.fill("#f6f5f0", r.box(x - 0.30, 2.22 - BOT, x + 0.30, 2.48 - BOT))


def portal(w, south):
    """The back wall of the recessed way in: sidelights with notices taped up, the open door."""
    r = w.r
    door = DOORS[1 if south else -1]
    precast(w, -RX, RX, 4.15)
    for a, note in ((-4.5, "HOURS/7 TO 7" if south else "DROP OFF/ONLY"), (4.5, "MASKS/PLEASE" if south else "FLU SHOTS/TODAY")):
        def show(q, x0, y0, x1, y1, a=a, note=note):
            plant(q, x0 + 0.45 if a < 0 else x1 - 0.45, y0, 1.1)
            card(q, note, (x0 + x1) / 2 + (0.66 if a < 0 else -0.66), y0 + 1.75, 1.16, 0.85, "#f3f4ee", STYLE["cobalt"])
        fs.showwindow(w, a - 1.3, a + 1.3, 0.25, 3.55, "sidelight %+d" % (1 if a > 0 else -1), STYLE["trim"], 2, show, warm=0.6, back="#8f8a7a")
    w.doorway(door[0], door[1], door[2], door[3], STYLE, "doorway", hall="#8d8a80")
    q = w.cut(-door[1] / 2 - 0.14, door[1] / 2 + 0.14, 2.76, 3.60, "transom")
    q.fill(STYLE["trim"])
    op.pane(q, 0.09, 0.09, q.mw - 0.09, q.mh - 0.09, warm=0.8)
    q.letters("ENTRANCE", q.mw / 2, 0.27, 0.3, "#f6f6ee", thick=0.22, thin=0.15, serif=False, shade="#1d1a18")
    r.shade(oh.ramp(r.Y, 2.6 - BOT, SOFFIT - BOT), SOOT, 0.4)


def ends(w, east):
    r = w.r
    precast(w, N, S, PAR)
    w.band(PAR - 0.2, PAR, STYLE["dark"])
    w.band(4.16, 4.44, STYLE["cobalt"])
    for i, z in enumerate(END_BAYS):
        bay(w, z, i + (5 if east else 1), "X-RAY/AND LAB" if (i == 1 and east) else None)
    y = lambda v: v - BOT
    if east:                                                              # the shut staff door, the bins, the chairs
        q = w.cut(-0.95, 0.95, FLOOR, 2.55, "staff door")
        q.fill(STYLE["trim"])
        for x in (0.1, 0.98):
            q.fill("#66747e", q.box(x, 0, x + 0.82, 2.4))
            q.raised(x + 0.12, 0.2, x + 0.7, 1.15, 0.03, sunk=True)
            op.pane(q, x + 0.24, 1.5, x + 0.58, 2.15, lights=False)
        card(r, "STAFF ONLY", w.x(0.0), y(2.95), 1.7, 0.36, "#f3f4ee", "#2b3840", tape=False)
        for z, c in ((8.0, "#a8342c"), (-8.0, "#3d5a44")):
            x = w.x(z)
            r.shade(r.box(x - 0.9, y(0.05), x + 1.1, y(1.5)), NIGHT, 0.4)
            r.fill(c, r.box(x - 1.0, y(0.25), x + 0.95, y(1.55)))
            r.fill("#2a2e30", r.box(x - 1.08, y(1.5), x + 1.03, y(1.7)))
            for dx in (-0.55, 0.15):
                r.raised(x + dx, y(0.45), x + dx + 0.55, y(1.3), 0.05)
            for dx in (-0.75, 0.7):
                r.fill(DARK, r.oval(x + dx, y(0.2), 0.14, 0.14))
            r.shade(r.box(x - 1.0, y(0.25), x + 0.95, y(1.55)) * r.noise(0.3, 0.3), RUST, 0.45)
        card(r, "CLINICAL WASTE", w.x(8.0), y(2.0), 1.7, 0.34, "#e8c53a", "#2b2825", tape=False)
    else:                                                                 # oxygen in its cage, the generator, meters
        x = w.x(0.0)
        r.fill("#70767a", r.box(x - 1.9, y(FLOOR), x + 1.9, y(0.18)))
        for i in range(8):
            c = x - 1.55 + i * 0.44
            r.fill("#3f6a4a" if i != 5 else "#a4a7a0", r.box(c - 0.15, y(0.18), c + 0.15, y(1.55)))
            r.fill("#3f6a4a", r.oval(c, y(1.55), 0.15, 0.12))
            r.fill("#c9ccc8", r.box(c - 0.05, y(1.64), c + 0.05, y(1.82)))
            r.light(r.box(c - 0.09, y(0.25), c - 0.04, y(1.45)), "#ffffff", 0.3)
        for i in range(20):
            c = x - 1.9 + i * 0.2
            r.fill("#4a5054", r.box(c, y(FLOOR), c + 0.025, y(2.15)), 0.75)
        for v in (0.9, 2.15):
            r.fill("#4a5054", r.box(x - 1.9, y(v), x + 1.9, y(v + 0.06)))
        card(r, "OXYGEN - NO SMOKING", x, y(2.55), 2.8, 0.42, "#e8c53a", "#2b2825", tape=False)
        x = w.x(-8.3)
        r.shade(r.box(x - 1.3, y(FLOOR), x + 1.5, y(1.6)), NIGHT, 0.4)
        r.fill("#c9b98a", r.box(x - 1.4, y(FLOOR), x + 1.35, y(1.75)))
        for i in range(9):
            r.fill("#565044", r.box(x - 1.2, y(0.35 + i * 0.12), x + 0.2, y(0.41 + i * 0.12)))
        r.raised(x + 0.4, y(0.3), x + 1.2, y(1.5), 0.05)
        w.pipe(-6.9, 1.7, 4.0, "#8f938f", 0.1)
        fs.meters(w, 8.0, BOT, 3)
    for z in (-16.9, 16.9):
        w.pipe(z, 0.45, PAR - 0.25, "#b2b8bd", 0.16)
    for z in (-15.0, -8.0, 2.0, 9.5, 15.4):
        r.drip(w.x(z), y(PAR - 0.2), r.rng.uniform(1.0, 2.6), 0.25, STAIN, 0.3)


# ------------------------------------------------------------------ indoors
def lobby_wall(w, a0, a1):
    r = w.r
    r.fill("#f1efe8")
    r.mottle(2.5, 1.5, 0.05)
    w.band(FLOOR, 0.22, "#5c6d7d")
    w.band(0.95, 1.05, "#b68c60")
    w.band(3.35, 3.55, STYLE["cobalt"])
    r.shade(oh.ramp(r.Y, r.mh - 0.5, r.mh), STAIN, 0.2)


def poster(w, a, y, text, wide=1.3, paper="#f3f4ee", ink=None):
    card(w.r, text, w.x(a), y - w.y0, wide, 0.8, paper, ink or STYLE["cobalt"], tape=False)


def side_wall(s, p, name, way, east):
    """A long side of the lobby: the shut lifts and department doors."""
    w = p[name] = Wall(s, way, IN, IS, FLOOR, F2, 576, "east wall indoors" if east else "west wall indoors")
    lobby_wall(w, IN, IS)
    r = w.r
    for z, label in ((-6.0, "ELEVATOR"), (-3.0, "ELEVATOR")):
        x = w.x(z)
        r.fill("#4c5660", r.box(x - 0.85, 0, x + 0.85, 2.42 - FLOOR))
        r.fill("#98a1a8", r.box(x - 0.75, 0, x + 0.75, 2.30 - FLOOR))
        r.fill("#4c5660", r.box(x - 0.015, 0, x + 0.015, 2.30 - FLOOR))
        r.light(r.line(x - 0.6, 0.3, x - 0.2, 2.0, 0.1), "#ffffff", 0.3)
        # East wall: the registration panel (local y 1.2-2.9, z -3.6 to 5.6) covers the z -3.0 door's usual label height,
        # so that one sits above it: base 3.0 local, glyphs 0.20 high -> top 3.20, clear of the panel (2.9) and the cobalt band (3.31).
        base = 3.0 if east and z == -3.0 else 2.55 - FLOOR
        r.letters(label, x, base, 0.20, STYLE["cobalt"], thick=0.22, thin=0.15, serif=False)
    x = w.x(7.5)
    r.fill("#4c5660", r.box(x - 1.0, 0, x + 1.0, 2.42 - FLOOR))
    r.fill("#b68c60", r.box(x - 0.9, 0, x + 0.9, 2.30 - FLOOR))
    r.fill("#4c5660", r.box(x - 0.015, 0, x + 0.015, 2.30 - FLOOR))
    for d in (-0.45, 0.45):
        r.fill("#c4dbe2", r.box(x + d - 0.15, 1.35, x + d + 0.15, 1.95))
    r.letters("X-RAY AND LAB" if east else "EXAM ROOMS", x, 2.55 - FLOOR, 0.24, STYLE["cobalt"], thick=0.22, thin=0.15, serif=False)
    poster(w, 1.6 if not east else -12.0, 2.0, "WASH YOUR/HANDS")
    poster(w, -10.5 if not east else 12.6, 2.0, "FLU SHOTS/ASK AT DESK")
    if east:
        x = w.x(1.0)
        r.fill("#b68c60", r.box(x - 4.6, 1.2, x + 4.6, 2.9))
        for i in range(30):
            r.fill(("#26527a", "#a8342c", "#3f6a42", "#c99636", "#e6e2d6")[i % 5], r.box(x - 4.4 + i * 0.29, 1.35, x - 4.17 + i * 0.29, 1.95))
        r.letters("REGISTRATION", x, 2.3, 0.42, "#f6f5f0", thick=0.22, thin=0.15, serif=False)
    else:
        for z in (13.0, -13.6):
            plant(r, w.x(z), 0.0, 1.5)


def indoors(s, p):
    side_wall(s, p, "inwest", "east", False)
    side_wall(s, p, "ineast", "west", True)
    for south in (True, False):
        way = "north" if south else "south"
        w = p["inflank", south] = Wall(s, way, -LX, LX, FLOOR, F2, 448, "lobby end wall %s" % ("south" if south else "north"))
        lobby_wall(w, -LX, LX)
        for a in (-12.3, -9.6, 9.6, 12.3):
            poster(w, a, 2.1, ("STAY HOME/IF SICK", "EAT YOUR/GREENS", "GIVE BLOOD", "WALK IN/CLINIC")[int(abs(a) * 7 + south + (a > 0)) % 4])
        w = p["inportal", south] = Wall(s, way, -7.5, 7.5, FLOOR, F2, 320, "way in from indoors %s" % ("south" if south else "north"))
        lobby_wall(w, -7.5, 7.5)
        for a in (-4.5, 4.5):
            fs.daywindow(w, a - 1.3, a + 1.3, 0.35, 3.25, "sidelight indoors %+d" % (1 if a > 0 else -1), STYLE["trim"], 2)
        fs.daywindow(w, -1.35, 1.35, 2.76, 3.25, "transom indoors", STYLE["trim"], 2)
        card(w.r, "EXIT", w.x(0.0), 3.75 - FLOOR, 0.9, 0.3, "#3f7a55", "#f3f6ee", tape=False)
    r = p["floor"] = s.place(256, 325, 2 * LX, IS - IN, name="lobby floor")
    r.fill("#e4e2dc")
    r.shade(((r.X / 1.2) % 1 < 0.03) | ((r.Y / 1.2) % 1 < 0.03), "#8a8880", 0.4)
    r.mottle(1.2, 1.2, 0.08)
    r.shade(r.noise(3.0, 3.0) ** 2, STAIN, 0.25)
    for x, z in CLUSTERS:                                                 # y runs from the south wall to the north
        r.fill("#5c6d7d", r.box(x + LX - 2.2, IS - z - 2.1, x + LX + 2.2, IS - z + 2.1))
        r.shade(r.oval(x + LX, IS - z, 1.9, 1.7, 0.6), NIGHT, 0.25)
    r.fill(STYLE["cobalt"], r.box(LX - 0.12, 0, LX + 0.12, r.mh), 0.5)
    for y in (1.6, r.mh - 1.6):
        r.fill("#4a4e52", r.box(LX - 1.5, y - 0.9, LX + 1.5, y + 0.9))
        r.shade(r.oval(LX, y, 2.4, 2.0, 0.8), STAIN, 0.3)
    r = p["ceiling"] = s.place(96, 122, 2 * LX, IS - IN, name="lobby ceiling")
    r.fill("#f1efe8")
    r.shade(((r.X / 1.2) % 1 < 0.08) | ((r.Y / 1.2) % 1 < 0.08), "#9a988a", 0.4)


def fixtures(s, p):
    r = p["chair"] = s.place(24, 26, 0.76, 0.84, name="waiting chair side")
    r.fill("#34506b")
    r.raised(0.05, 0.45, 0.71, 0.80, 0.05)
    r.fill("#1d2a38", r.box(0.08, 0.0, 0.68, 0.22))
    r.fill("#8d969c", r.box(0, 0.36, r.mw, 0.42))
    r = p["seat"] = s.place(24, 24, 0.76, 0.76, name="waiting chair seat")
    r.fill("#3d5d7c")
    r.mottle(0.2, 0.2, 0.1)
    r.raised(0.08, 0.08, 0.68, 0.68, 0.06, sunk=True)
    r = p["low"] = s.place(36, 16, 1.15, 0.46, name="waiting table side")
    r.fill("#b68c60")
    r.shade(r.box(0, 0, r.mw, 0.09), NIGHT, 0.6)
    r = p["lowtop"] = s.place(36, 28, 1.15, 0.84, name="waiting table top")
    r.fill("#c09468")
    for x, y, c in ((0.3, 0.4, "#a8342c"), (0.6, 0.5, "#e6e2d6"), (0.85, 0.3, "#26527a")):
        r.fill(c, r.box(x - 0.14, y - 0.18, x + 0.14, y + 0.18))
        r.fill("#f3ecd6", r.box(x - 0.1, y + 0.06, x + 0.1, y + 0.11))
    r = p["desk"] = s.place(192, 22, 9.6, 1.04, name="registration desk front")
    r.fill("#b68c60")
    r.shade((r.X / 0.16) % 1 < 0.1, "#543824", 0.45)
    r.fill(STYLE["cobalt"], r.box(0, 0.62, r.mw, 0.84))
    r.letters("CHECK IN HERE", 4.8, 0.24, 0.26, "#f6f5f0", thick=0.22, thin=0.15, serif=False)
    r.shade(r.box(0, 0, r.mw, 0.1), NIGHT, 0.6)
    r = p["desktop"] = s.place(16, 160, 1.36, 9.76, name="registration desk top")
    r.fill("#e8e6de")
    for y in (1.6, 4.9, 8.2):
        r.fill("#2a2e30", r.box(0.3, y - 0.35, 0.55, y + 0.35))
        r.fill("#8d969c", r.box(0.65, y - 0.25, 1.0, y + 0.25))
        r.fill("#f8f6ee", r.box(0.75, y + 0.5, 1.1, y + 0.95))
    r = p["kiosk"] = s.place(32, 64, 0.90, 1.90, name="directory kiosk")
    r.fill(STYLE["cobalt"])
    r.fill("#f6f5f0", r.box(0.08, 0.77, 0.82, 1.73))
    for i in range(7):
        r.fill("#4c5660", r.box(0.16, 0.86 + i * 0.11, 0.62 if i % 3 else 0.74, 0.90 + i * 0.11))
    r.fill("#a8342c", r.oval(0.45, 1.64, 0.05, 0.05))
    r = p["leaf"] = s.place(24, 64, 1.12, 2.46, name="door leaf")
    r.fill("#3f4952")
    op.pane(r, 0.1, 0.22, 1.02, 2.34, warm=0.5, lights=False)
    r.fill("#b2b8bd", r.box(0.1, 1.05, 1.02, 1.13))
    r = p["porch"] = s.place(96, 16, 2 * RX, S - VZ, name="entrance floor")
    r.fill("#95938b")
    r.mottle(0.6, 0.4, 0.1)
    r.fill("#3f3a32", r.box(RX - 1.6, 0.15, RX + 1.6, 1.5))
    r.shade(r.oval(RX, 0.9, 2.6, 1.4, 0.8), STAIN, 0.3)
    r = p["soffit"] = s.place(96, 16, 2 * RX, S - VZ, name="entrance ceiling")
    r.fill("#d8d5cb")
    r.shade((r.X / 1.19) % 1 < 0.04, SOOT, 0.4)
    r.fill("#fffbe8", r.box(RX - 2.5, 0.66, RX + 2.5, 1.14))
    p.update(oh.swatches(s, dict(white=STYLE["white"], dark=STYLE["dark"], cobalt=STYLE["cobalt"], concrete="#90918e", lamp="#fffbe8",
                                 maple="#b68c60", plaster="#f1efe8", roofside="#55585c", deck="#494c50")))


def paint(st, png):
    s = Sheet(1024, 1664, ss=3, seed=st["seed"])
    p = {}
    p["south"] = Wall(s, "south", -X, X, BOT, CREST, 1008, "south face")
    front(p["south"], True)
    p["north"] = Wall(s, "north", -X, X, BOT, CREST, 1008, "north face")
    front(p["north"], False)
    p["portal", True] = Wall(s, "south", -RX, RX, FLOOR, SOFFIT, 512, "south way in")
    portal(p["portal", True], True)
    p["portal", False] = Wall(s, "north", -RX, RX, FLOOR, SOFFIT, 512, "north way in")
    portal(p["portal", False], False)
    p["return"] = Wall(s, "east", -S, S, FLOOR, SOFFIT, 640, "side of the way in")        # long, so it serves either end
    precast(p["return"], -S, S, SOFFIT)
    for way in ("east", "west"):
        p[way] = Wall(s, way, N, S, BOT, PAR, 576, way + " end")
        ends(p[way], way == "east")
    p["roof"] = fs.roofpaint(s, 2 * (X - T), 2 * (S - T), 320, 9)
    p["parapet"] = fs.parapet_paint(s, 2 * (X - T), PAR - ROOF, "#c5c2b8")
    indoors(s, p)
    fixtures(s, p)
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def shell(k, p, far):
    for south, z, way in ((True, S, "south"), (False, N, "north")):
        w = p[way]
        w.holed(k, z, () if far else [(0.0, 2 * RX, FLOOR, SOFFIT)], top=PAR)
        w.flat(k, z, -7.5, 7.5, PAR, CREST)
    p["east"].flat(k, X, N, S, BOT, PAR)
    p["west"].flat(k, -X, N, S, BOT, PAR)
    ix, z0, z1 = X - T, N + T, S - T
    k.up(-ix, -7.5, z0, z1, ROOF, p["roof"].uv())
    k.up(7.5, ix, z0, z1, ROOF, p["roof"].uv())
    par = p["parapet"]
    for a, b in ((-ix, -7.5), (7.5, ix)):
        k.south(a, b, ROOF, PAR, z0, par.uv())
        k.north(a, b, ROOF, PAR, z1, par.uv())
    k.east(z0, z1, ROOF, PAR, -ix, par.uv())
    k.west(z0, z1, ROOF, PAR, ix, par.uv())
    cap = p["dark"].uv()
    fs.coping(k, cap, -X, X, N, S, PAR, T)
    side_ = p["roofside"].uv()                                           # the raised roof over the atrium
    k.east(z0, z1, ROOF, ATRIUM, 7.5, side_)
    k.west(z0, z1, ROOF, ATRIUM, -7.5, side_)
    k.up(-7.5, 7.5, z0, z1, ATRIUM, p["deck"].uv())
    blue, white = p["cobalt"].uv(), p["white"].uv()
    for a, b, way, face in ((z0 - 0.06, z0, "south", z0), (z1, z1 + 0.06, "north", z1)):
        k.up(-7.7, 7.7, min(a, face - T + 0.06), max(b, face + T - 0.06), CREST, blue)
        getattr(k, way)(-7.5, 7.5, ATRIUM, CREST, face, white)
    for x, way in ((7.5, "east"), (-7.5, "west")):                        # the ends of the two crests
        for za, zb in ((z1, S), (N, z0)):
            getattr(k, way)(za, zb, PAR, CREST, x, white)


def fittings(k, p):
    chair, seat, maple = p["chair"], p["seat"], p["maple"].uv()
    for cx, cz in CLUSTERS:
        for sx in (-1.30, 1.30):
            for sz in (-1.15, 1.15):
                k.box(cx + sx - 0.38, cx + sx + 0.38, FLOOR, FLOOR + 0.84, cz + sz - 0.38, cz + sz + 0.38,
                      chair.uv(), "NSEWU", uvs={"U": seat.uv()})
        low = p["low"]
        k.box(cx - 0.575, cx + 0.575, FLOOR + 0.03, FLOOR + 0.49, cz - 0.42, cz + 0.42, low.uv(), "NSEWU",
              uvs={"U": p["lowtop"].uv()})
    d = p["desk"]
    end = d.uv(0, 0, 1.2, 1.04)
    k.box(9.00, 10.20, FLOOR, FLOOR + 1.04, -3.80, 5.80, d.uv(), "NSEW", uvs={"N": end, "S": end})
    k.box(8.92, 10.28, FLOOR + 1.04, FLOOR + 1.10, -3.88, 5.88, p["white"].uv(), "NSEWU", uvs={"U": p["desktop"].uv()})
    kio = p["kiosk"]
    k.box(-4.25, -3.35, FLOOR, FLOOR + 1.90, 9.35, 9.68, kio.uv(), "NSEWU",
          uvs={"E": kio.uv(0, 0, 0.3, 1.9), "W": kio.uv(0, 0, 0.3, 1.9), "U": p["cobalt"].uv()})


def inside(k, p):
    k.start_inside()
    k.up(-LX, LX, -VZ + T, VZ - T, FLOOR + 0.012, p["floor"].uv(0, IS - (VZ - T), 2 * LX, IS + (VZ - T)), vs=(0.33, 0.67))
    for a, b in ((-LX, -7.5), (7.5, LX)):
        for za, zb, v0, v1 in ((VZ - T, IS, 0.0, IS - VZ + T), (IN, -VZ + T, IS + VZ - T, IS - IN)):
            k.up(a, b, za, zb, FLOOR + 0.012, p["floor"].uv(a + LX, v0, b + LX, v1))
    k.down(-LX, LX, IN, IS, CEIL, p["ceiling"].uv(), vs=(0.33, 0.67))
    p["inwest"].flat(k, -LX, IN, IS, FLOOR, F2 - 0.16)
    p["ineast"].flat(k, LX, IN, IS, FLOOR, F2 - 0.16)
    for south, sgn in ((True, 1), (False, -1)):
        flank = p["inflank", south]
        for a, b in ((-LX, -7.5), (7.5, LX)):
            flank.flat(k, sgn * IS, a, b, FLOOR, CEIL)
        door = DOORS[sgn]
        p["inportal", south].holed(k, sgn * (VZ - T), [door], top=CEIL)
        for x, way in ((7.5, "east"), (-7.5, "west")):                    # the outer sides of the recess, seen from the lobby
            za, zb = sorted((sgn * (VZ - T), sgn * IS))
            getattr(k, way)(za, zb, FLOOR, CEIL, x, p["plaster"].uv())
        for d in (-1, 1):
            x = d * (door[1] / 2 - 0.08)
            za, zb = sorted((sgn * (VZ - T - 0.02), sgn * (VZ - T - 1.14)))
            oh.leaf(k, p["leaf"], "z", x, za, zb, FLOOR + 0.02, 2.50, 0.03, sgn * (VZ - T - 0.02))
    lamp = p["lamp"].uv()
    for x in (-7.5, 0.0, 7.5):
        for z in (-11.0, 0.0, 11.0):
            k.down(x - 1.2, x + 1.2, z - 1.2, z + 1.2, CEIL - 0.02, lamp)
    fittings(k, p)


def model(s, p, st, far, hits):
    k = Skin(s)
    shell(k, p, far)
    if not far:
        conc = p["concrete"].uv()
        for south, sgn, way in ((True, 1, "south"), (False, -1, "north")):
            za, zb = sorted((sgn * VZ, sgn * S))
            k.up(-RX, RX, za, zb, FLOOR, p["porch"].uv())
            k.down(-RX, RX, za, zb, SOFFIT, p["soffit"].uv())
            p["portal", south].holed(k, sgn * VZ, [DOORS[sgn]])
            p["return"].flat(k, -RX, za, zb, FLOOR, SOFFIT)                  # the two sides of the recess, facing each other
            k.west(za, zb, FLOOR, SOFFIT, RX, p["white"].uv())
            for x in COLUMNS:
                zc = sgn * (S - 0.34)
                k.box(x - 0.24, x + 0.24, FLOOR, SOFFIT, zc - 0.24, zc + 0.24, p["dark"].uv(), "NSEW")
            oh.jambs(k, p["dark"].uv(), way, -DOORS[sgn][1] / 2, DOORS[sgn][1] / 2, FLOOR, 2.59, sgn * VZ, T)
        inside(k, p)
    oh.bake(k, strength=0.25 if far else 0.5, inset=1.5 if far else 0.8,
            inside=None if far else fs.inside_light(LX, IN, IS, CEIL))
    return k


if __name__ == "__main__":
    oh.houses(__file__, "oxgate_clinic", {"": STYLE}, paint, model, "The painted clinic.")
