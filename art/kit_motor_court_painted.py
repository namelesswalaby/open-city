"""The painted motor court: today's `kit_motor_court` (60.0 x 12.0 m, two storeys, outside gallery and two stairs,
hipped roof to 8.05 m) drawn the painted way. Same office, same open room 101, same stairs and gallery, same solid.

Somebody lives in room after room of it by the week: a lamp on, a sheet for a curtain, boots and a chair by the door,
a coffee can of ends where the man in the fourth room smokes, another by the office for the night clerk. One door was
replaced with bare plywood, one window is card, the roof has been patched twice. Doors, windows, air conditioners,
the ice machine and every stain are paint; what changes the outline is modelled. The sign band stays blank.

Run with:  python3 art/build.py kit_motor_court_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix, ramp

W, E, N, S, FZ, T = -30.0, 30.0, -6.0, 6.0, 3.6, 0.26
F1, F2, EAVE, ROOF = 0.10, 3.20, 6.30, 8.05
H = 3.10                                                      # a storey
GW = (W + T, -22.12)                                          # the office inside
ROOM = (-14.79, -9.21)                                        # room 101 inside
IN_N, IN_S, CEIL = N + T, FZ - T, F2 - 0.02

STUCCO, BRICKC, TEAL, TRIM = "#e6dcc8", "#9d5a42", "#2c6b70", "#f2eee4"
ST = dict(trim=TRIM, sash="#c9cdc8", cloth="#b5524a")

# what the rooms are up to, ground and upper: (window hang, on the sill, door colour, extras)
DOOR = "#a84a36"
GROUND = {
    "a": ("drape", (), DOOR, ("ac",)),
    "b": ("lace", ("tv",), DOOR, ("ac", "chair", "can")),
    "c": ("sheet:flowers", ("plant",), "#b08b5a", ("ac", "mat")),        # the new door, never painted
    "d": ("blind:0.5", ("lamp",), "#8f4030", ("ac", "cooler", "boots")),
}
UPPER = {
    "a": ("drape", (), DOOR, ("ac",)),
    "b": ("sheet:stripes", ("lamp",), DOOR, ("ac", "towel")),
    "c": ("card", (), "#8f4030", ("actape",)),
    "d": ("foil", (), DOOR, ("ac",)),
}
GROUND_ROW = "abacdbad"
UPPER_ROW = "adbacabdacab"


def stucco(r, foot=True, eave=True):
    op.plaster(r, STUCCO)
    if foot:
        r.shade((1 - ramp(r.Y, 0.0, 0.7)) * (0.4 + 0.6 * r.noise(0.4, 0.3)), SOOT, 0.6)
    if eave:
        r.shade(ramp(r.Y, r.mh - 0.6, r.mh), SOOT, 0.5)


def shut_door(r, cx, colour, ply=False):
    r.fill(TRIM, r.box(cx - 0.57, 0, cx + 0.57, 2.28))
    r.shade(r.box(cx - 0.50, 0, cx + 0.53, 2.20), NIGHT, 0.6)
    m = r.box(cx - 0.48, 0.02, cx + 0.48, 2.16)
    r.fill(colour, m)
    if ply:
        r.shade(m * r.noise(0.8, 0.06, 2), "#6b4a2c", 0.5)
        r.fill("#6d675c", r.oval(cx - 0.36, 1.9, 0.02, 0.02))
    else:
        for y0, y1 in ((0.25, 0.95), (1.20, 1.95)):
            r.raised(cx - 0.34, y0, cx + 0.34, y1, 0.035, sunk=True, a=0.4)
    r.shade(m * (1 - ramp(r.Y, 0.0, 0.8)) * r.noise(0.2, 0.4), STAIN, 0.6)
    r.fill("#d9b45c", r.oval(cx + 0.34, 1.02, 0.045, 0.045))
    r.fill("#e9e4d6", r.box(cx - 0.07, 1.78, cx + 0.07, 1.88))       # the number plate, its number long gone
    r.shade(r.oval(cx + 0.36, 1.05, 0.14, 0.20, 0.8), STAIN, 0.35)   # thumbed


def ac_unit(r, cx, tape=False):
    r.shade(r.box(cx - 0.34, 0.27, cx + 0.44, 0.74), NIGHT, 0.45)
    r.fill("#c6c8c4", r.box(cx - 0.38, 0.34, cx + 0.38, 0.78))
    for i in range(5):
        r.fill("#3c4043", r.box(cx - 0.32, 0.40 + i * 0.065, cx + 0.32, 0.43 + i * 0.065))
    r.raised(cx - 0.38, 0.34, cx + 0.38, 0.78, 0.025)
    r.drip(cx - 0.22, 0.34, 0.34, 0.07, RUST, 0.6)
    if tape:
        r.fill("#a98357", r.box(cx - 0.40, 0.55, cx + 0.40, 0.80))
        r.fill("#8d8f8c", r.line(cx - 0.42, 0.55, cx + 0.42, 0.62, 0.06))


def extras(r, door, what):
    x = door + 0.82
    if "mat" in what:
        r.fill("#4d5b4a", r.box(door - 0.45, 0, door + 0.45, 0.07))
    if "chair" in what:                                              # white plastic, facing out
        for a in (x - 0.22, x + 0.20):
            r.fill("#e9e6da", r.line(a, 0, a + 0.02, 0.45, 0.05))
        r.fill("#e9e6da", r.box(x - 0.26, 0.42, x + 0.26, 0.50))
        r.fill("#e9e6da", r.box(x - 0.24, 0.50, x + 0.24, 0.92))
        for i in range(4):
            r.shade(r.box(x - 0.18 + i * 0.11, 0.55, x - 0.12 + i * 0.11, 0.84), SOOT, 0.55)
    if "can" in what:                                                # where he smokes: the can, the ends, the wall gone yellow
        r.fill("#a8472f", r.box(door + 0.58, 0.0, door + 0.74, 0.19))
        r.fill("#d9d2bc", r.box(door + 0.58, 0.07, door + 0.74, 0.12))
        for i in range(9):
            r.fill("#f3ead6", r.box(door + 0.45 + i * 0.09, 0.012 * (i % 3), door + 0.49 + i * 0.09, 0.028 + 0.012 * (i % 3)))
        r.shade(r.oval(door + 0.70, 1.5, 0.35, 0.8, 1.0), "#c9a54a", 0.28)
    if "cooler" in what:
        op.cooler(r, x - 0.30, 0.0, 0.60, 0.40)
    if "boots" in what:
        for a in (door + 0.60, door + 0.78):
            r.fill("#6b4a2c", r.box(a, 0, a + 0.11, 0.30))
            r.fill("#6b4a2c", r.box(a, 0, a + 0.18, 0.09))
    if "towel" in what:
        r.fill("#5c7f9a", r.box(x - 0.20, 0.25, x + 0.22, 1.05))
        r.fill("#d8d4c6", r.box(x - 0.20, 0.45, x + 0.22, 0.55))


def bay(r, door, win, spec):
    hang, life, colour, what = spec
    stucco(r)
    r.fill(TEAL, r.box(0, H - 0.22, r.mw, H - 0.10))
    shut_door(r, door, colour, colour == "#b08b5a")
    oh.window(r.cut(win - 1.0, 0.78, win + 1.0, 2.40, "window of " + r.name), ST, hang, life, lights=2)
    if "ac" in what or "actape" in what:
        ac_unit(r, win, "actape" in what)
    extras(r, door, what)
    r.shade(r.box(r.mw - 0.025, 0, r.mw, r.mh), STAIN, 0.25)
    r.drip(win + 0.9, 0.84, 0.7, 0.10, STAIN, 0.35)


def brickwork(r, top):
    op.brick(r, BRICKC)
    r.shade((1 - ramp(r.Y, 0.0, 0.7)) * r.noise(0.4, 0.3), SOOT, 0.6)
    r.fill(TEAL, r.box(0, top - 0.14, r.mw, top))


def paint(st, png):
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    for k, spec in GROUND.items():
        r = p["g" + k] = s.place(176, 121, 4.5, H, name="ground room " + k)
        bay(r, 1.15, 3.05, spec)
    for k, spec in UPPER.items():
        r = p["u" + k] = s.place(190, 119, 4.95, H, name="upper room " + k)
        bay(r, 1.375, 3.275, spec)

    # the office front, one piece; x from -30
    r = p["office"] = s.place(336, 130, 8.0, H, name="office front")
    brickwork(r, H)
    for cx, wide, hang, life in ((1.9, 2.2, "blind:0.35", ("plant",)), (6.4, 2.0, "none", ("lamp",))):
        oh.window(r.cut(cx - wide / 2 - 0.13, 0.59, cx + wide / 2 + 0.13, 2.53, "office window %d" % round(cx)), ST, hang, life, lights=2, glow=0.55)
    r.fill(TRIM, r.box(3.36, 0, 5.04, 2.46))
    r.raised(3.36, 0, 5.04, 2.46, 0.04)
    r.fill("#e9e4d6", r.box(5.12, 1.35, 5.34, 1.65))                        # the card with the hours, curled
    for i in range(3):
        r.shade(r.box(5.15, 1.42 + i * 0.07, 5.30, 1.44 + i * 0.07), NIGHT, 0.7)
    r.fill("#7f8588", r.box(3.0, 0.0, 3.22, 0.55))                          # the clerk's ash pail
    r.fill("#d9d2bc", r.oval(3.11, 0.55, 0.11, 0.035))
    for i in range(12):
        r.fill("#f3ead6", r.box(2.7 + i * 0.075, 0.01 * (i % 3), 2.735 + i * 0.075, 0.025 + 0.01 * (i % 3)))
    r.shade(r.oval(3.1, 1.3, 0.4, 0.8, 1.0), SOOT, 0.3)

    r = p["alcove"] = s.place(245, 109, 7.0, H, name="ice and laundry")     # from -22
    stucco(r)
    r.fill(TEAL, r.box(0, H - 0.22, r.mw, H - 0.10))
    shut_door(r, 2.3, "#6d7873")
    r.fill("#b9c2c4", r.box(3.3, 0, 4.7, 1.6))                              # ice machine
    r.raised(3.3, 0, 4.7, 1.6, 0.04)
    r.fill("#2d3538", r.box(3.45, 0.75, 4.55, 1.25))
    r.fill("#cfe8f2", r.box(3.45, 1.30, 4.55, 1.48))
    r.drip(3.7, 0.2, 0.3, 0.3, "#4a4740", 0.7)
    r.fill("#a98357", r.box(3.7, 0.86, 4.2, 1.12))                          # a card taped over the slot
    r.shade(r.line(3.76, 0.92, 4.14, 1.06, 0.035), NIGHT, 0.8)
    for i, c in enumerate(("#d9d2bc", "#d9d2bc", "#c9c2ac")):               # sheets waiting
        r.fill(c, r.oval(5.5 + i * 0.38, 0.18 + 0.1 * (i % 2), 0.32, 0.22))
    r.fill("#5c7f86", r.box(5.2, 0, 6.6, 0.12))

    r = p["front101"] = s.place(228, 118, 6.0, H, name="room 101 front")    # from -15
    stucco(r)
    r.fill(TEAL, r.box(0, H - 0.22, r.mw, H - 0.10))
    r.fill(TRIM, r.box(0.78, 0, 2.02, 2.28))
    oh.window(r.cut(3.07, 0.69, 5.33, 2.53 - F1 + 0.0, "window of 101"), ST, "lace", ("lamp",), lights=2, glow=0.6)
    ac_unit(r, 4.2)
    r.fill("#e9e4d6", r.box(2.2, 1.6, 2.55, 1.82))
    r.letters("101", 2.375, 1.64, 0.13, "#2b2825", thick=0.2, thin=0.14, serif=False)

    r = p["endbit"] = s.place(96, 110, 2.75, H, name="utility door")
    stucco(r)
    r.fill(TEAL, r.box(0, H - 0.22, r.mw, H - 0.10))
    shut_door(r, 1.6, "#6d7873")
    r.fill("#8f938f", r.box(0.25, 0.9, 0.85, 1.75))
    r.raised(0.25, 0.9, 0.85, 1.75, 0.025)
    for x in (0.4, 0.55, 0.7):
        r.fill("#55585a", r.box(x, 1.75, x + 0.04, H))

    r = p["back"] = s.place(150, 186, 5.0, EAVE - F1, name="back wall bay")
    op.plaster(r, STUCCO)
    r.shade((1 - ramp(r.Y, 0.0, 1.0)) * r.noise(0.5, 0.4), SOOT, 0.7)
    r.shade(ramp(r.Y, 5.4, 6.2), SOOT, 0.5)
    r.fill(TEAL, r.box(0, F2 - F1 - 0.14, 5.0, F2 - F1))
    for i, y in enumerate((1.75 - F1, 4.85 - F1)):
        oh.window(r.cut(1.87, y - 0.51, 3.13, y + 0.53, "bathroom window %d" % i), ST, "lace" if i else "none", ("bottles",) if i else ())
        r.drip(2.5, y - 0.5, 1.0, 0.14, STAIN, 0.45)
    r.fill("#8a8478", r.box(0.35, 0, 0.45, EAVE - F1))
    r.shade(r.box(0.45, 0, 0.52, EAVE - F1), SOOT, 0.5)

    for name, office in (("west", True), ("east", False)):
        r = p[name] = s.place(230, 150, FZ - N, EAVE - F1, name=name + " end")
        op.plaster(r, STUCCO)
        r.shade((1 - ramp(r.Y, 0.0, 1.0)) * r.noise(0.5, 0.4), SOOT, 0.7)
        r.shade(ramp(r.Y, 5.4, 6.2), SOOT, 0.5)
        r.fill(TEAL, r.box(0, F2 - F1 - 0.14, r.mw, F2 - F1))
        if office:                                                          # z = 0 is 6 m from its left
            oh.window(r.cut(4.97, 0.95 - F1 - 0.16, 7.03, 2.25 - F1 + 0.18, "office end window"), ST, "blind:0.5", ("plant",), lights=2, glow=0.5)
            r.fill("#f2eee4", r.box(1.0, 3.9, 3.6, 4.0))
        else:
            r.fill("#b9ab90", r.poly([(2.0, 0.3), (4.3, 0.45), (4.1, 2.1), (2.3, 1.9)]), 0.8)      # a patch of newer stucco
            r.fill("#3d4a52", r.box(6.4, 3.9, 7.4, 4.9))
            r.raised(6.4, 3.9, 7.4, 4.9, 0.05)
        r.drip(r.mw * 0.3, EAVE - F1 - 0.3, 2.2, 0.25, STAIN, 0.45)
        r.drip(r.mw * 0.82, EAVE - F1 - 0.3, 1.4, 0.18, RUST, 0.4)

    r = p["roof"] = s.place(300, 154, 12.0, 6.13, name="roof")
    oh.roofing(r, "#4f4640", row=0.34, tab=0.55, mend=0, moss=0.3)
    r = p["roofm"] = s.place(300, 154, 12.0, 6.13, name="roof patched")
    oh.roofing(r, "#4f4640", row=0.34, tab=0.55, mend=2, moss=0.15)

    r = p["eave"] = s.place(256, 12, 12.0, 0.2, name="eave board")
    r.fill(TRIM)
    r.fill(TEAL, r.box(0, 0.04, 12.0, 0.16))
    r.mottle(0.5, 0.2, 0.1)
    r = p["deck"] = s.place(192, 60, 8.0, 2.4, name="gallery deck")
    r.fill("#9c9a92")
    r.mottle(0.8, 0.8, 0.12)
    r.shade(ramp(r.noise(0.5, 0.5), 0.55, 0.8), STAIN, 0.45)
    r.shade((r.X % 2.0 < 0.04).astype(float) * op.np.ones_like(r.Y), NIGHT, 0.5)
    r = p["under"] = s.place(192, 60, 8.0, 2.4, name="under the gallery")
    r.fill("#b9b3a4")
    r.mottle(0.8, 0.8, 0.12)
    r.shade(ramp(r.noise(0.7, 0.6), 0.55, 0.8), STAIN, 0.6)
    for x in (1.0, 5.0):
        r.light(r.oval(x, 1.2, 0.9, 0.8, 0.9), "#ffe6a6", 0.5)
        r.fill("#fff3d0", r.box(x - 0.35, 1.05, x + 0.35, 1.35))
    r = p["soffit"] = s.place(96, 16, 16.0, 2.6, name="under the eaves")
    r.fill("#d9d4c6")
    r.mottle(1.5, 0.8, 0.12)
    r.shade(ramp(r.noise(1.2, 0.8), 0.55, 0.8), STAIN, 0.5)
    r = p["fascia"] = s.place(192, 14, 8.0, 0.24, name="gallery edge")
    r.fill(TEAL)
    r.fill("#cfc9ba", r.box(0, 0.17, 8.0, 0.24))
    r.shade(ramp(r.noise(0.4, 0.1), 0.6, 0.85), RUST, 0.7)

    r = p["tread"] = s.place(48, 16, 1.2, 0.3, name="stair tread")
    r.fill("#76756e")
    r.light(r.box(0, 0.24, 1.2, 0.3), "#ffffff", 0.45)
    r.shade(r.oval(0.6, 0.12, 0.4, 0.15, 0.8), SOOT, 0.5)

    p.update(oh.swatches(s, dict(trim=TRIM, teal=TEAL, steel="#353c42", sign="#f5f1e6", wood="#6b4c35", sheet="#eae6dc",
                                 blanket="#3b6570", dark="#1d1f21", ac="#c6c8c4", concrete="#9c9a92")))

    # ---------------- indoors
    def room_wall(r, colour, dado=None, hang=()):
        oh.papered(r, colour, dado=dado, hang=hang)
    r = p["off_back"] = s.place(228, 88, GW[1] - GW[0], CEIL - F1, name="office back wall")
    room_wall(r, "#d9cfae", "#6b4c35", (("clock", 6.4, 2.2), ("family", 1.2, 1.8)))
    r.fill("#6b4c35", r.box(2.62, 1.30, 5.02, 2.40))                        # the key board
    for i in range(8):
        for j in range(3):
            x, y = 2.74 + i * 0.285, 1.40 + j * 0.33
            r.fill("#3c2616", r.box(x, y, x + 0.23, y + 0.27))
            if (i * 3 + j * 5) % 7 > 1:
                r.fill("#d9b45c", r.box(x + 0.09, y + 0.07, x + 0.14, y + 0.20))
    for name, hang, win in (("off_west", (("landscape", 1.4, 1.8),), IN_S - 0.0), ("off_east", (("poster2", 2.4, 1.7), ("hooks", 6.6, 1.9)), None)):
        r = p[name] = s.place(230, 75, IN_S - IN_N, CEIL - F1, name="office " + name[4:] + " wall")
        room_wall(r, "#d9cfae", "#6b4c35", hang)
        if win is not None:                                                 # seen facing east: u = IN_S - z
            oh.daylight(r.cut(IN_S - 1.0, 0.75, IN_S + 1.0, 2.25, "office end window indoors"), ST, "blind:0.5")
    r = p["off_front"] = s.place(228, 88, GW[1] - GW[0], CEIL - F1, name="office front wall")
    room_wall(r, "#d9cfae", "#6b4c35")                                      # seen facing south: u = x1 - x
    for cx, wide in ((-28.1, 2.2), (-23.6, 2.0)):
        u = GW[1] - cx
        oh.daylight(r.cut(u - wide / 2 - 0.1, 0.63, u + wide / 2 + 0.1, 2.43, "office window indoors %d" % round(-cx)), ST, "blind:0.3")
    r = p["off_floor"] = s.place(128, 128, 3.8, 3.8, name="office floor")
    r.blocks("#dfd8ca", 0.475, 0.475, 0.012, "#8a8272", vary=0.04, offset=0.0)
    r.shade(ramp(r.noise(1.0, 1.0), 0.45, 0.8), STAIN, 0.45)

    r = p["rm_side"] = s.place(230, 75, IN_S - IN_N, CEIL - F1, name="room side wall")
    room_wall(r, "#9fb0a2", None, (("landscape", 4.6, 1.9), ("crack", 7.8, 1.8)))
    r = p["rm_front"] = s.place(176, 93, ROOM[1] - ROOM[0], CEIL - F1, name="room front wall")
    room_wall(r, "#9fb0a2")                                                 # u = x1 - x
    u = ROOM[1] - -10.8
    oh.daylight(r.cut(u - 1.1, 0.75, u + 1.1, 2.25, "window of 101 indoors"), ST, "drape")
    r = p["rm_bath"] = s.place(160, 85, ROOM[1] - ROOM[0], CEIL - F1, name="bathroom partition")
    room_wall(r, "#9fb0a2", None, (("mirror", 3.6, 1.6),))
    r = p["rm_tile"] = s.place(160, 85, ROOM[1] - ROOM[0], CEIL - F1, name="bathroom wall")
    room_wall(r, "#dfe3cf", None, (("tiles", 0, 0), ("mirror", 2.8, 1.9)))
    r = p["rm_floor"] = s.place(128, 128, 3.2, 3.2, name="room carpet")
    r.fill("#6d7873")
    r.mottle(0.12, 0.12, 0.08)
    r.shade(ramp(r.noise(0.8, 0.8), 0.55, 0.8), STAIN, 0.22)
    r = p["ceil"] = s.place(64, 64, 3.0, 3.0, name="ceiling")
    op.plaster(r, "#efeae0")
    r.fill("#fff3d0", r.oval(1.5, 1.5, 0.3, 0.3))
    r.shade(r.oval(2.3, 2.4, 0.4, 0.3, 0.9), STAIN, 0.18)
    r = p["desk"] = s.place(168, 40, 4.6, 1.04, name="reception desk")
    oh.planks(r, "#6b4c35", 0.35)
    for x in (0.2, 1.7, 3.2):
        r.raised(x, 0.18, x + 1.2, 0.82, 0.05, sunk=True)
    r = p["drawers"] = s.place(64, 32, 1.8, 0.88, name="dresser front")
    r.fill("#6b4c35")
    for y in (0.08, 0.34, 0.60):
        r.raised(0.08, y, 1.72, y + 0.22, 0.03, sunk=True)
        r.fill("#c4963f", r.box(0.76, y + 0.09, 1.04, y + 0.13))
    r = p["bed"] = s.place(64, 52, 2.1, 1.75, name="bed top")
    r.fill("#3b6570")
    r.fill("#eae6dc", r.box(1.45, 0, 2.1, 1.75))
    for y in (0.45, 1.3):
        r.fill("#fbf8ee", r.box(1.62, y - 0.3, 1.98, y + 0.3))
    r.shade(r.noise(0.3, 0.2), SOOT, 0.3)
    r = p["door101"] = s.place(36, 80, 0.96, 2.08, name="door 101 leaf")
    r.fill(DOOR)
    r.raised(0.12, 0.2, 0.84, 0.9, 0.04, sunk=True)
    r.raised(0.12, 1.15, 0.84, 1.9, 0.04, sunk=True)
    r.fill("#d9b45c", r.oval(0.82, 1.0, 0.05, 0.05))
    r = p["doorof"] = s.place(40, 80, 1.05, 2.18, name="office door leaf")
    r.fill("#3d464d")
    op.pane(r, 0.14, 0.9, 0.91, 1.95, lights=False)
    r.fill("#c9cccc", r.box(0.8, 0.9, 0.92, 1.0))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def shaded(k, low, high, y0, y1, way, *a, **q):
    """One face given an even shade: under the gallery, and wherever a wall is cut round a door."""
    oh.even(k, low, high, y0, y1)
    getattr(k, way)(*a, **q)
    k.even[-1][0].append(len(k.quads))


def wall(k, r, way, a0, a1, y0, y1, at, origin=None, holes=(), low=0.78, high=0.92):
    """A piece painted for a0..a1 as seen facing `way`, put up less its holes."""
    from oc_game import wall_pieces
    turned = way in ("north", "east")
    b0, b1 = origin or (a0, a1)
    for p0, p1, q0, q1 in wall_pieces(a0, a1, y0, y1, holes):
        u = (b1 - p1) if turned else (p0 - b0)
        shaded(k, low, high, y0, y1, way, p0, p1, q0, q1, at, r.uv(u, q0 - y0, u + p1 - p0, q1 - y0))


def slope(k, r, pts, parts):
    """A roof face cut along its eaves into parts, each a copy of the picture."""
    a, b, c, d = [op.np.array(q, float) for q in pts]
    for i in range(parts):
        t0, t1 = i / parts, (i + 1) / parts
        k.quad([tuple(a + (b - a) * t0), tuple(a + (b - a) * t1), tuple(d + (c - d) * t1), tuple(d + (c - d) * t0)],
               r.uv() if not i % 2 else op.flip(r.uv()))


def stairs(k, p, x_bot, x_top):
    """Sixteen open steps: risers and treads, their two sides and the underside, and a rail with posts."""
    z0, z1 = 5.28 - 0.58, 5.28 + 0.58
    d = 1 if x_top > x_bot else -1
    dx, dy = (x_top - x_bot) / 16, (F2 - F1) / 16
    tread, steel = p["tread"].uv(), p["steel"].uv()
    for i in range(16):
        xa, xb = x_bot + i * dx, x_bot + (i + 1) * dx
        y, lo, hi = F1 + (i + 1) * dy, min(xa, xb), max(xa, xb)
        k.up(lo, hi, z0, z1, y, tread, role="painted")
        (k.west if d > 0 else k.east)(z0, z1, y - dy, y, xa, steel)
        k.south(lo, hi, y - dy, y, z1, p["concrete"].uv())                  # the step's ends, so it reads as steps from the road
        k.north(lo, hi, y - dy, y, z0, p["concrete"].uv())
    # underneath
    a, b = (x_bot, F1), (x_top, F2 - dy)
    q = [(a[0], a[1], z1), (b[0], b[1], z1), (b[0], b[1], z0), (a[0], a[1], z0)]
    k.quad(q if d < 0 else [q[1], q[0], q[3], q[2]], steel)
    teal = p["teal"].uv()
    rail = [(x_bot, F1 + 0.92, z1), (x_top, F2 + 0.92, z1), (x_top, F2 + 1.02, z1), (x_bot, F1 + 1.02, z1)]
    if d < 0:
        rail = [rail[1], rail[0], rail[3], rail[2]]
    k.quad(rail, teal)
    k.quad([rail[1], rail[0], rail[3], rail[2]], teal)
    for f in (0.0, 0.33, 0.67, 1.0):
        x, y = x_bot + (x_top - x_bot) * f, F1 + (F2 - F1) * f
        k.south(x - 0.03, x + 0.03, y, y + 0.96, z1, steel)
        k.north(x - 0.03, x + 0.03, y, y + 0.96, z1 - 0.01, steel)


def post(k, uv, x, z, y0, y1, w=0.05):
    k.south(x - w / 2, x + w / 2, y0, y1, z + 0.01, uv)
    k.north(x - w / 2, x + w / 2, y0, y1, z - 0.01, uv)


def shell(k, p, far):
    """Everything seen from outside that the near and far copies share."""
    door = () if far else [(-25.8, 1.40, F1, F1 + 2.25)]
    wall(k, p["office"], "south", W, -22.0, F1, F2, FZ, holes=door, low=0.82, high=0.95)
    wall(k, p["alcove"], "south", -22.0, -15.0, F1, F2, FZ)
    wall(k, p["front101"], "south", -15.0, -9.0, F1, F2, FZ, holes=() if far else [(-13.6, 1.10, F1, F1 + 2.15)])
    if not far:
        wall(k, p["endbit"], "south", -9.0, -8.75, F1, F2, FZ, origin=(-9.0, -6.25))
    for i, c in enumerate(GROUND_ROW):
        x = -8.75 + i * 4.5 - (0.25 if far and i == 0 else 0)
        wall(k, p["g" + c], "south", x, -8.75 + (i + 1) * 4.5, F1, F2, FZ, origin=(-8.75 + i * 4.5, -8.75 + (i + 1) * 4.5)) if not far else \
            k.south(x, -8.75 + (i + 1) * 4.5, F1, F2, FZ, p["g" + c].uv())
    wall(k, p["endbit"], "south", 27.25, 30.0, F1, F2, FZ)
    for i, c in enumerate(UPPER_ROW):
        k.south(W + i * 5.0, W + (i + 1) * 5.0, F2, EAVE, FZ, p["u" + c].uv())
    n = 4 if far else 12
    for i in range(n):
        k.north(W + i * 60 / n, W + (i + 1) * 60 / n, F1, EAVE, N, p["back"].uv())
    k.west(N, FZ, F1, EAVE, W, p["west"].uv())
    k.east(N, FZ, F1, EAVE, E, p["east"].uv())
    # the roof and its board
    x0, x1, z, y = 30.3, 25.0, 6.2, EAVE + 0.2
    slope(k, p["roof"], [(-x0, y, z), (x0, y, z), (x1, ROOF, 0.3), (-x1, ROOF, 0.3)], 2 if far else 5)
    slope(k, p["roofm"], [(x0, y, -z), (-x0, y, -z), (-x1, ROOF, -0.3), (x1, ROOF, -0.3)], 2 if far else 5)
    slope(k, p["roofm"], [(x0, y, z), (x0, y, -z), (x1, ROOF, -0.3), (x1, ROOF, 0.3)], 1)
    slope(k, p["roof"], [(-x0, y, -z), (-x0, y, z), (-x1, ROOF, 0.3), (-x1, ROOF, -0.3)], 1)
    if not far:
        k.up(-x1, x1, -0.3, 0.3, ROOF, p["steel"].uv())
    ev = p["eave"].uv()
    for i in range(1 if far else 5):
        step = 60.6 / (1 if far else 5)
        a, b = -30.3 + i * step, -30.3 + (i + 1) * step
        k.south(a, b, EAVE, y, z, ev)
        k.north(a, b, EAVE, y, -z, ev)
    k.down(-x0, x0, FZ, z, EAVE, p["soffit"].uv())                            # the underside over the gallery, and the back
    k.down(-x0, x0, -z, N, EAVE, p["trim"].uv())
    k.east(-z, z, EAVE, y, x0, ev)
    k.west(-z, z, EAVE, y, -x0, ev)
    # the blank sign band over the office
    sg = p["sign"].uv()
    k.box(-29.8, -22.2, EAVE + 0.2, EAVE + 1.1, S + 0.04, S + 0.20, sg, "S" if far else "SNEW")
    if not far:
        k.box(-29.9, -22.1, EAVE + 1.1, EAVE + 1.2, S + 0.04, S + 0.24, p["teal"].uv(), "SNEWUD")


def model(s, p, st, far, hits):
    k = Skin(s)
    shell(k, p, far)
    fa = p["fascia"]
    full = ((-30.0, -20.8), (-16.0, 24.4), (29.2, 30.0))
    narrow = ((-20.8, -16.0), (24.4, 29.2))
    teal = p["teal"].uv()
    if far:
        for x0, x1 in full:
            k.south(x0, x1, F2 - 0.19, F2 + 0.03, S + 0.05, fa.uv())
            k.up(x0, x1, FZ, S, F2, p["deck"].uv())
            k.south(x0, x1, F2 + 0.96, F2 + 1.04, S - 0.06, teal)
        for x in (-29.8, -15.8, -4.0, 8.0, 20.0, 29.8):
            k.south(x - 0.09, x + 0.09, F1, EAVE, S - 0.05, p["steel"].uv())
        for a, c in ((-20.8, -16.0), (29.2, 24.4)):
            d = 1 if c > a else -1
            q = [(a, F1 - 0.1, 5.86), (c, F2 - 0.3, 5.86), (c, F2, 5.86), (a, F1 + 0.2, 5.86)]
            k.quad(q if d > 0 else [q[1], q[0], q[3], q[2]], p["concrete"].uv())
        oh.bake(k, strength=0.3, inset=1.5)
        return k

    # ---------------- the gallery
    def strip(x0, x1, z0, z1, y, pic, down):
        n = max(1, int(op.math.ceil((x1 - x0) / 8.0 - 0.02)))
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            (k.down if down else k.up)(a, b, z0, z1, y, pic.uv(0, 0, min(8.0, b - a), pic.mh))
    for spans, zs in ((full, S), (narrow, 4.68)):
        for x0, x1 in spans:
            strip(x0, x1, FZ, zs, F2, p["deck"], False)
            strip(x0, x1, FZ, zs, F2 - 0.16, p["under"], True)
            n = max(1, int(op.math.ceil((x1 - x0) / 8.0 - 0.02)))
            for i in range(n):
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                k.south(a, b, F2 - 0.19, F2 + 0.03, zs + (0.05 if zs == S else 0), fa.uv(0, 0, min(8.0, b - a), 0.22))
    for x in (-20.8, 24.4):
        k.east(4.68, S, F2 - 0.16, F2, x, p["concrete"].uv())
    for x in (-16.0, 29.2):
        k.west(4.68, S, F2 - 0.16, F2, x, p["concrete"].uv())
    for x in (W, E):
        (k.west if x < 0 else k.east)(FZ, S, F2 - 0.16, F2, x, p["concrete"].uv())
    steel = p["steel"].uv()
    for spans, z, gap in ((((-29.9, -20.8), (-16.0, 24.4), (29.2, 29.9)), S - 0.10, 2.3), (narrow, 4.68, 1.2)):
        for x0, x1 in spans:
            k.box(x0, x1, F2 + 0.96, F2 + 1.04, z - 0.04, z + 0.04, teal, "SNU")
            k.south(x0, x1, F2 + 0.15, F2 + 0.21, z + 0.02, teal)
            k.north(x0, x1, F2 + 0.15, F2 + 0.21, z - 0.02, teal)
            n = max(1, round((x1 - x0) / gap))
            for i in range(n + 1):
                post(k, steel, x0 + (x1 - x0) * i / n, z, F2, F2 + 0.96)
    for x in (W + 0.10, E - 0.10):
        k.box(x - 0.04, x + 0.04, F2 + 0.96, F2 + 1.04, FZ, S - 0.10, teal, "EWU")
        post(k, steel, x, (FZ + S) / 2, F2, F2 + 0.96)
    for x in (-29.8, -21.0, -15.8, -10.0, -4.0, 2.0, 8.0, 14.0, 20.0, 24.2, 29.8):
        k.box(x - 0.09, x + 0.09, F1, EAVE, S - 0.23, S - 0.05, steel, "SNEW")
    stairs(k, p, -20.8, -16.0)
    stairs(k, p, 29.2, 24.4)
    # the walkway and the slab's edge
    con = p["concrete"].uv()
    for i in range(8):
        a, b = W + i * 7.5, W + (i + 1) * 7.5
        k.up(a, b, FZ, S, F1, p["deck"].uv())
        k.south(a, b, -0.45, F1, S, con)
    k.north(W, E, -0.45, F1, N, con)
    k.east(N, S, -0.45, F1, E, con)
    k.west(N, S, -0.45, F1, W, con)

    # ---------------- indoors
    k.start_inside()
    tr = p["trim"].uv()
    x0, x1 = GW
    y = F1 + 0.028
    oh.floor(k, p["off_floor"], x0, x1, IN_N, IN_S, y, big=4.6)
    oh.floor(k, p["ceil"], x0, x1, IN_N, IN_S, CEIL, big=4.6, down=True)
    wall(k, p["off_back"], "south", x0, x1, F1, CEIL, IN_N)
    wall(k, p["off_west"], "east", IN_N, IN_S, F1, CEIL, x0)
    wall(k, p["off_east"], "west", IN_N, IN_S, F1, CEIL, x1)
    wall(k, p["off_front"], "north", x0, x1, F1, CEIL, IN_S, holes=[(-25.8, 1.40, F1, F1 + 2.25)])
    oh.jambs(k, tr, "south", -26.5, -25.1, F1, F1 + 2.25, FZ, T)
    k.up(-26.5, -25.1, IN_S, FZ, F1, p["concrete"].uv())
    oh.leaf(k, p["doorof"], "z", -26.46, IN_S - 1.05, IN_S, F1 + 0.01, F1 + 2.19, 0.03, IN_S - 1.05)
    k.box(-28.3, -23.7, F1, F1 + 1.02, -2.025, -1.175, p["desk"].uv(), "SNEW", uvs={"E": p["wood"].uv(), "W": p["wood"].uv()})
    k.box(-28.38, -23.62, F1 + 1.02, F1 + 1.10, -2.09, -1.11, tr, "SNEWUD")
    k.box(-29.46, -28.74, F1 + 0.37, F1 + 0.51, -0.30, 1.90, teal, "SNEWUD")
    for z in (-0.1, 1.7):
        k.box(-29.40, -28.80, F1, F1 + 0.37, z - 0.05, z + 0.05, steel, "SNEW")
    k.box(-27.6, -27.2, F1 + 1.10, F1 + 1.32, -1.75, -1.55, p["dark"].uv(), "SNEWU")   # the telephone

    a, b = ROOM
    bath = -3.6
    oh.floor(k, p["rm_floor"], a, b, IN_N, IN_S, y, big=3.6)
    oh.floor(k, p["ceil"], a, b, IN_N, IN_S, CEIL, big=3.6, down=True)
    wall(k, p["rm_side"], "east", IN_N, IN_S, F1, CEIL, a)
    wall(k, p["rm_side"], "west", IN_N, IN_S, F1, CEIL, b)
    wall(k, p["rm_tile"], "south", a, b, F1, CEIL, IN_N)
    wall(k, p["rm_front"], "north", a, b, F1, CEIL, IN_S, holes=[(-13.6, 1.10, F1, F1 + 2.15)])
    gap = [(-13.4, 1.10, F1, F1 + 2.15)]
    wall(k, p["rm_bath"], "south", a, b, F1, CEIL, bath + 0.08, holes=gap)
    wall(k, p["rm_tile"], "north", a, b, F1, CEIL, bath - 0.08, holes=gap)
    oh.jambs(k, tr, "south", -13.95, -12.85, F1, F1 + 2.15, bath + 0.08, 0.16)
    oh.jambs(k, tr, "south", -14.15, -13.05, F1, F1 + 2.15, FZ, T)
    k.up(-14.15, -13.05, IN_S, FZ, F1, p["concrete"].uv())
    oh.leaf(k, p["door101"], "z", -14.12, IN_S - 1.0, IN_S - 0.04, F1 + 0.01, F1 + 2.09, 0.03, IN_S - 1.0)
    wd = p["wood"].uv()
    k.box(-11.50, -9.40, F1, F1 + 0.56, -1.675, 0.075, p["sheet"].uv(), "SNWU", uvs={"U": p["bed"].uv()})
    k.box(-11.52, -10.05, F1 + 0.30, F1 + 0.60, -1.70, 0.10, p["blanket"].uv(), "SNW")
    k.box(-9.38, -9.26, F1, F1 + 1.30, -1.725, 0.125, wd, "SNWU")
    for z in (-2.05, 0.45):
        k.box(-9.81, -9.29, F1, F1 + 0.64, z - 0.26, z + 0.26, wd, "SNWU")
    k.box(-9.66, -9.46, F1 + 0.64, F1 + 1.02, 0.35, 0.55, p["sheet"].uv(), "SNWEU")          # the lamp
    k.box(-14.76, -14.14, F1, F1 + 0.88, -2.10, -0.30, wd, "SNEU", uvs={"E": p["drawers"].uv()})
    k.box(-14.62, -14.22, F1 + 0.88, F1 + 1.40, -1.60, -0.80, p["dark"].uv(), "SNEWU")       # the television

    def inside(q):
        if IN_N - 0.01 < q[2] < IN_S + 0.01 and F1 - 0.01 < q[1] < CEIL + 0.01 and (GW[0] - 0.01 < q[0] < GW[1] + 0.01 or ROOM[0] - 0.01 < q[0] < ROOM[1] + 0.01):
            return 0.94
        return None
    oh.bake(k, strength=0.45, inset=1.0, inside=inside)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_motor_court", {"": dict(seed=4301)}, paint, model, "The painted motor court, let by the week.")
