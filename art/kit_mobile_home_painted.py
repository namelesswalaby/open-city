"""The painted single-wide: today's `kit_mobile_home` (a 20.0 x 4.3 m hull on skirting, floor 0.64 m, a side door with
a deck, four steps and an awning, a propane tank and hitch at the west end) drawn the painted way. Three households.

    kit_mobile_home_painted      a widow who keeps it nice: gold shutters, geraniums, lace, a cat, a gnome by the steps
    kit_mobile_home_painted_b    a family with small children: drawings taped up, bikes and chalk, a skirting panel gone
    kit_mobile_home_painted_c    a night driver with a radio habit: foil on the glass, rust, a dog's sign, a mast and a dish

Same doorway, floor, deck, steps and solid shape as today's model, which is not changed. Windows, shutters, stripes and
skirting ribs are paint. Each has a far copy, <name>_far.

Run with:  python3 art/build.py kit_mobile_home_painted
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix

W, S, BASE, FLOOR, TOP = 10.0, 2.15, -0.25, 0.64, 3.04
IX, IZ = 9.84, 1.99
DOOR = (-1.60, 1.02, FLOOR, 2.74)
SILL, HEAD = 1.50, 2.55
FRONT = ((-7.20, 1.25), (-4.60, 1.25), (1.80, 1.25), (5.40, 1.70), (8.10, 1.25))
BACK = ((-7.20, 1.30), (-3.50, 1.30), (1.50, 1.30), (6.20, 1.30))
FLAT = ("#d8482f", "#3f6fb0", "#e0a92e", "#4f8c44", "#d9d2bc")

STYLES = {
    "": dict(seed=6101, kind="widow", wall="#e2dac6", trim="#c29b42", door="#6a452c", roof="#8b9196", skirt="#c6c0b2"),
    "_b": dict(seed=6113, kind="family", wall="#9eb8c7", trim="#ece8de", door="#2e4a5c", roof="#7f878d", skirt="#b3b8b6"),
    "_c": dict(seed=6129, kind="driver", wall="#93a98f", trim="#c9bc9c", door="#6b3a2c", roof="#77736c", skirt="#8f877a"),
}
# what hangs in each window and sits on its sill: front then back, west to east, and the big one at the east end
WINDOWS = {
    "widow": ((("lace", ()), ("lace", ("plant",)), ("lace", ("cat",)), ("lace", ("lamp",)), ("lace", ("plant",))),
              (("lace", ()), ("blind:0.4", ("plant",)), ("lace", ()), ("lace", ())), ("lace", ("plant", "lamp"))),
    "family": ((("sheet:stars", ()), ("sheet:ducks", ()), ("none", ("drawings",)), ("blind:0.3", ("tv",)), ("none", ("boxes",))),
               (("sheet:stripes", ()), ("blind:0.6", ()), ("none", ("bottles",)), ("sheet:flowers", ())), ("none", ("drawings",))),
    "driver": ((("foil", ()), ("foil", ()), ("roller:0.5", ()), ("blind:0.8", ()), ("sheet:camo", ())),
               (("foil", ()), ("card", ()), ("none", ("bottles",)), ("sheet:tartan", ())), ("blind:0.55", ("trophies",))),
}


def cloth_of(st):
    return {"widow": "#f3ead6", "family": "#e8c9c0", "driver": "#6b6f74"}[st["kind"]]


def shell(w, st, lo, hi):
    """Ribbed aluminium with its two belt stripes and top band, and the skirting under the floor."""
    r, kind = w.r, st["kind"]
    r.fill(st["wall"])
    r.mottle(2.0, 0.9, 0.07)
    f = (r.Y / 0.14) % 1.0
    r.shade(op.np.broadcast_to(1 - op.ramp(f, 0.0, 0.35), (r.ny, r.nx)), SOOT, 0.28)
    r.light(op.np.broadcast_to(op.ramp(f, 0.6, 0.95), (r.ny, r.nx)), "#ffffff", 0.14)
    stripe = mix(st["trim"], st["wall"], 0.35)
    for y in (1.06, 2.49):
        w.band(y - 0.05, y + 0.05, stripe)
    w.band(2.78, 3.02, st["trim"])
    for q in op.np.arange(lo + 2.4, hi - 1.0, 2.4):                  # where the sheets are joined
        r.shade(w.box(q, q + 0.035, FLOOR, 2.78), SOOT, 0.4)
    for q in op.np.arange(lo + 0.5, hi, {"widow": 3.1, "family": 1.9, "driver": 1.3}[kind]):
        r.drip(w.x(q), 2.76 - w.y0, r.rng.uniform(0.4, 1.4), r.rng.uniform(0.05, 0.14), RUST if kind == "driver" else STAIN,
               {"widow": 0.2, "family": 0.35, "driver": 0.6}[kind])
    # skirting
    m = w.box(lo, hi, BASE, FLOOR - 0.12)
    r.fill(st["skirt"], m)
    r.shade(m * r.noise(0.6, 0.3), STAIN, 0.5)
    for q in op.np.arange(lo + 0.6, hi, 1.0 if hi - lo > 6 else 0.7):
        r.shade(w.box(q, q + 0.05, BASE, FLOOR - 0.12), SOOT, 0.55)
    w.band(FLOOR - 0.14, FLOOR, "#5a5f64")
    r.shade(w.box(lo, hi, BASE, 0.10), SOOT, 0.55)
    w.corners(mix(st["trim"], "#ffffff", 0.25), 0.09, TOP)


def pane(w, st, mid, wide, spec, name, shutters=True):
    hang, life = spec
    h = dict(trim=st["trim"] if st["kind"] != "family" else "#d9d5ca", cloth=cloth_of(st))
    w.window(mid, SILL, HEAD, wide, h, hang, life, lights=2, name=name)
    r = w.r
    if shutters and st["kind"] != "driver":
        for side in (-1, 1):
            if st["kind"] == "family" and side > 0 and mid > 7:      # one came off
                continue
            a, b = sorted((mid + side * (wide / 2 + 0.15), mid + side * (wide / 2 + 0.45)))
            m = w.box(a, b, SILL - 0.05, HEAD + 0.07)
            r.fill(st["trim"] if st["kind"] == "widow" else st["door"], m)
            r.shade(m * ((r.Y / 0.12) % 1 < 0.4), SOOT, 0.55)
            r.shade(w.box(a, b, SILL - 0.12, SILL - 0.05), SOOT, 0.5)
    if st["kind"] == "widow" and shutters:                            # geraniums
        r.fill("#7a5a3c", w.box(mid - wide / 2 - 0.05, mid + wide / 2 + 0.05, SILL - 0.34, SILL - 0.14))
        r.shade(w.box(mid - wide / 2 - 0.05, mid + wide / 2 + 0.05, SILL - 0.42, SILL - 0.34), NIGHT, 0.45)
        for i in range(int(wide / 0.11)):
            x, y = w.x(mid - wide / 2 + 0.06 + i * 0.11), SILL - 0.13 - w.y0
            r.fill("#4d6e46", r.oval(x, y, 0.09, 0.07))
            r.fill("#c9342c" if i % 3 else "#f2e6d0", r.oval(x + 0.02, y + 0.05, 0.035, 0.035))


def bike(r, x, y, colour, k=1.0):
    for c in (x, x + 0.9 * k):
        r.fill("#232222", r.oval(c, y, 0.26 * k, 0.26 * k))
        r.fill("#9a958a", r.oval(c, y, 0.20 * k, 0.20 * k))
    for a, b, d, e in ((0, 0, 0.4, 0.35), (0.4, 0.35, 0.78, 0.35), (0.78, 0.35, 0.9, 0), (0, 0, 0.47, 0), (0.47, 0, 0.4, 0.35), (0.47, 0, 0.78, 0.35)):
        r.fill(colour, r.line(x + a * k, y + b * k, x + d * k, y + e * k, 0.045))


def front(w, st):
    shell(w, st, -W, W)
    r, kind = w.r, st["kind"]
    w.doorway(DOOR[0], DOOR[1], DOOR[2], DOOR[3], st, "side doorway", hall="#5a4a38")
    for i, (mid, wide) in enumerate(FRONT):
        pane(w, st, mid, wide, WINDOWS[kind][0][i], "front window %d" % (i + 1))
    oh.lantern(w, -0.70, 2.30)
    oh.number(w, {"widow": "3", "family": "7", "driver": "11"}[kind], -0.60, 1.85, "#2b2825", 0.24)
    if kind == "widow":
        x, y = w.x(1.45), 0.04 - w.y0                                 # a gnome who minds the steps
        r.fill("#4f7a9a", r.poly([(x - 0.16, y), (x + 0.16, y), (x + 0.07, y + 0.30), (x - 0.07, y + 0.30)]))
        r.fill("#e8c0a0", r.oval(x, y + 0.36, 0.09, 0.09))
        r.fill("#e9e4d6", r.poly([(x - 0.09, y + 0.34), (x + 0.09, y + 0.34), (x, y + 0.20)]))
        r.fill("#c9342c", r.poly([(x - 0.11, y + 0.41), (x + 0.11, y + 0.41), (x, y + 0.66)]))
    elif kind == "family":
        bike(r, w.x(3.3), 0.28 - w.y0, "#c9342c", 0.9)
        bike(r, w.x(6.8), 0.22 - w.y0, "#e0a92e", 0.65)
        r.fill("#14120f", w.box(-9.0, -8.0, BASE, FLOOR - 0.14))     # a panel gone, and what went under it
        r.fill("#c9342c", r.oval(w.x(-8.3), 0.10 - w.y0, 0.16, 0.16))
        x, y = w.x(2.7), 1.02 - w.y0                                  # chalk
        for a, b, d, e in ((0, 0, 0.3, 0.25), (0.3, 0.25, 0.6, 0), (0.05, 0, 0.05, -0.3), (0.55, 0, 0.55, -0.3), (0.05, -0.3, 0.55, -0.3)):
            r.fill("#f6f1e2", r.line(x + a, y + b, x + d, y + e, 0.04), 0.85)
        r.fill("#e8c53a", r.oval(x + 0.95, y + 0.25, 0.13, 0.13), 0.85)
    else:
        a, b = w.span(-6.32, -5.46)
        q = r.cut(a, 1.30 - w.y0, b, 1.70 - w.y0, "dog sign")
        q.fill("#e8d27a")
        q.letters("BAD DOG", 0.43, 0.13, 0.13, "#1f1c18", thick=0.22, thin=0.13, serif=False)
        for x, y in ((3.2, 0.6), (-6.0, 0.3), (7.4, 0.5)):
            r.fill(RUST, r.oval(w.x(x), y - w.y0, 0.5, 0.3, 0.8) * r.noise(0.2, 0.2), 0.8)


def back(w, st):
    shell(w, st, -W, W)
    kind = st["kind"]
    for i, (mid, wide) in enumerate(BACK):
        pane(w, st, mid, wide, WINDOWS[kind][1][i], "back window %d" % (i + 1))
    oh.meter(w, -0.6, 1.3)
    w.pipe(8.9, 0.1, 2.75, "#8a8478")
    if kind == "driver":
        r = w.r
        m = w.box(3.2, 4.6, 0.75, 2.4)                                # a sheet of another trailer
        r.fill("#8c8f8c", m)
        r.shade(m * ((r.X / 0.1) % 1 < 0.4), SOOT, 0.4)
        r.fill(RUST, m * op.ramp(r.noise(0.25, 0.4), 0.45, 0.75), 0.65)


def end(w, st, which):
    shell(w, st, -S, S)
    if which == "east":
        h = dict(trim=st["trim"] if st["kind"] != "family" else "#d9d5ca", cloth=cloth_of(st))
        hang, life = WINDOWS[st["kind"]][2]
        w.window(0.0, 1.49, 2.63, 2.30, h, hang, life, lights=3, name="end window")
    else:
        r = w.r
        h = dict(trim=st["trim"], cloth=cloth_of(st))
        w.window(0.9, SILL, HEAD, 0.8, h, "foil" if st["kind"] == "driver" else "blind:0.6", (), name="bedroom end window")


def indoor(r, st, u0, holes):
    """Panelled walls and whatever is hung on them. u0: the house's x or z at the picture's left edge; holes: windows as (u, wide)."""
    kind = st["kind"]
    base = {"widow": "#d9c6b0", "family": "#cdd6c4", "driver": "#8a6f52"}[kind]
    r.fill(base)
    if kind == "widow":
        r.fill("#c99a94", ((r.X / 0.22) % 1 < 0.3), 0.5)
    else:
        r.shade(((r.X / 0.4) % 1 < 0.06), SOOT, 0.5)
    r.mottle(1.4, 1.0, 0.07)
    r.shade(r.noise(0.9, 1.2) ** 2, STAIN, 0.3 if kind != "driver" else 0.6)
    for u, wide in holes:
        q = r.cut(u - wide / 2 - 0.1, SILL - FLOOR - 0.1, u + wide / 2 + 0.1, HEAD - FLOOR + 0.1, "window indoors %d" % round(u * 100))
        hang = {"widow": "lace", "family": "sheet:ducks", "driver": "foil"}[kind]
        oh.daylight(q, dict(trim="#efe7d6", cloth=cloth_of(st)), hang)
    r.fill("#efe7d6" if kind != "driver" else "#5a4330", r.box(0, 0, r.mw, 0.12))
    r.shade(r.box(0, r.mh - 0.08, r.mw, r.mh), SOOT, 0.4)


def paint(st, png):
    kind = st["kind"]
    s = Sheet(1024, 1024, ss=3, seed=st["seed"])
    p = {}
    p["front"] = Wall(s, "south", -W, W, BASE, TOP, 1000, "front")
    front(p["front"], st)
    p["back"] = Wall(s, "north", -W, W, BASE, TOP, 1000, "back")
    back(p["back"], st)
    for way in ("east", "west"):
        p[way] = Wall(s, way, -S, S, BASE, TOP, 216, way + " end")
        end(p[way], st, way)
    r = p["roof"] = s.place(1000, 72, 20.28, 1.72, name="roof")
    r.fill(st["roof"])
    r.mottle(2.0, 0.6, 0.12)
    for x in op.np.arange(0.0, 20.28, 0.9):
        r.shade(r.box(x, 0, x + 0.04, r.mh), NIGHT, 0.45)
        r.light(r.box(x + 0.04, 0, x + 0.09, r.mh), "#ffffff", 0.2)
    r.fill(RUST, op.ramp(r.noise(0.9, 0.5), 0.55, 0.8), {"widow": 0.15, "family": 0.35, "driver": 0.75}[kind])
    r.shade(r.box(0, 0, r.mw, 0.08), NIGHT, 0.5)
    if kind == "driver":                                              # tyres holding the tin down
        for x in (3.0, 9.5, 14.0, 17.5):
            r.fill("#1f1e1e", r.oval(x, 0.85, 0.42, 0.42))
            r.fill(st["roof"], r.oval(x, 0.85, 0.20, 0.20))

    # indoors: u = x + IX facing south, IX - x facing north, IZ - z facing east, z + IZ facing west
    r = p["inback"] = s.place(720, 88, 2 * IX, TOP - FLOOR, name="back wall indoors")
    indoor(r, st, -IX, [(x + IX, w) for x, w in BACK])
    for i in range(10):                                               # a shelf of jars between the two kitchen windows
        x = IX - 2.55 + i * 0.3
        r.fill(FLAT[i % 5], r.box(x, 1.95, x + 0.16, 2.10 + 0.06 * (i % 3)))
    r.shade(r.box(IX - 2.65, 1.80, IX + 0.55, 1.90), NIGHT, 0.45)
    r.fill("#6b4a30", r.box(IX - 2.65, 1.90, IX + 0.55, 1.95))
    if kind == "widow":
        oh.put_up(r, "family", IX + 8.3, 1.55)
        oh.put_up(r, "clock", IX + 3.6, 1.7)
        oh.put_up(r, "landscape", IX - 5.6, 1.5)
    elif kind == "family":
        oh.put_up(r, "drawings", IX + 8.4, 1.35)
        oh.put_up(r, "drawings", IX - 5.6, 1.35)
        oh.put_up(r, "drawings", IX + 3.6, 1.2)
    else:
        oh.put_up(r, "antlers", IX + 8.3, 1.65)
        oh.put_up(r, "poster", IX + 3.7, 1.35)
        for i in range(3):                                            # the radios
            a = IX - 6.6 + i * 0.62
            r.fill("#2a2c2e", r.box(a, 0.75, a + 0.55, 1.10))
            r.fill("#e8c53a", r.box(a + 0.06, 0.93, a + 0.34, 1.03))
            r.fill("#c9cccc", r.oval(a + 0.44, 0.88, 0.06, 0.06))
        r.fill("#6b4a30", r.box(IX - 6.8, 0.68, IX - 4.6, 0.75))
    r = p["infront"] = s.place(720, 88, 2 * IX, TOP - FLOOR, name="front wall indoors")
    indoor(r, st, -IX, [(IX - x, w) for x, w in FRONT])
    r = p["inend"] = s.place(148, 88, 2 * IZ, TOP - FLOOR, name="east end indoors")    # faces west: u = z + IZ
    indoor(r, st, -IZ, [(IZ, 2.30)])
    r = p["inbed"] = s.place(148, 88, 2 * IZ, TOP - FLOOR, name="west end indoors")    # faces east: u = IZ - z
    indoor(r, st, -IZ, [(IZ - 0.9, 0.8)])
    r.fill("#6a4a3a", r.box(1.7, 0.0, 3.8, 0.95))                     # the bed, seen end on
    r.fill({"widow": "#c99a94", "family": "#3f6fb0", "driver": "#75794f"}[kind], r.box(1.8, 0.30, 3.7, 0.68))
    r.fill("#f3ead6", r.box(1.9, 0.68, 2.6, 0.88))
    r = p["part"] = s.place(98, 88, 2.64, TOP - FLOOR, name="bedroom partition")
    indoor(r, st, 0, [])
    oh.put_up(r, "mirror" if kind == "widow" else "poster2" if kind == "family" else "crack", 1.3, 1.4)
    r = p["floor"] = s.place(120, 150, 3.28, 3.98, name="floor")
    if kind == "driver":
        oh.planks(r, "#7a5c40", 0.16, 1.0)
    else:
        r.blocks("#c9b896" if kind == "widow" else "#a9b4ac", 0.41, 0.41, 0.01, "#7d6f58", vary=0.05, offset=0.0)
        r.mottle(0.9, 0.9, 0.12)
    if kind == "family":
        for i in range(16):
            x, y = r.rng.uniform(0.2, 3.0), r.rng.uniform(0.2, 3.7)
            r.fill(FLAT[i % 4], r.box(x, y, x + 0.12, y + 0.09))
    p["ceiling"] = s.place(40, 40, 3.0, 3.0, name="ceiling")
    p["ceiling"].fill("#e6e0d2")
    p["ceiling"].mottle(0.8, 0.8, 0.08)
    r = p["counter"] = s.place(208, 40, 5.2, 0.97, name="kitchen cupboards")
    r.fill({"widow": "#e3dccb", "family": "#d9c27a", "driver": "#7a5a3c"}[kind])
    for i in range(8):
        r.raised(i * 0.65 + 0.05, 0.10, i * 0.65 + 0.60, 0.74, 0.035, sunk=True)
        r.fill("#6d675c", r.box(i * 0.65 + 0.46, 0.55, i * 0.65 + 0.50, 0.68))
    r.fill("#2a2c2e", r.box(2.62, 0.05, 3.22, 0.80))
    r.fill("#8a6a48", r.box(0, 0.86, 5.2, 0.97))
    r = p["ktop"] = s.place(208, 30, 5.3, 0.74, name="worktop")
    r.fill("#b5a58c")
    r.mottle(0.6, 0.2, 0.12)
    r.fill("#a9aeae", r.box(0.6, 0.12, 1.3, 0.58))
    r.shade(r.box(0.66, 0.17, 1.24, 0.53), NIGHT, 0.5)
    r.fill("#1d1e20", r.box(2.62, 0.08, 3.22, 0.62))
    for x in (2.78, 3.06):
        for y in (0.22, 0.48):
            r.fill("#5a4038", r.oval(x, y, 0.09, 0.09))
    for i, x in enumerate((0.25, 1.7, 2.1, 3.7, 4.2, 4.9)):
        r.fill(FLAT[i % 5], r.oval(x, 0.36, 0.13, 0.13))
    r = p["sofa"] = s.place(96, 36, 2.4, 0.9, name="sofa")
    r.fill({"widow": "#7a8a6a", "family": "#b0523e", "driver": "#4a4d52"}[kind])
    r.mottle(0.15, 0.15, 0.18)
    for x in (0.8, 1.6):
        r.shade(r.box(x - 0.02, 0, x + 0.02, 0.9), NIGHT, 0.45)
    r.shade(r.box(0, 0.40, 2.4, 0.45), NIGHT, 0.45)

    r = p["deck"] = s.place(96, 56, 2.4, 1.4, name="deck boards")
    oh.planks(r, "#947452", 0.14, 0.8)
    r = p["timber"] = s.place(40, 20, 1.0, 0.5, name="dark timber")
    oh.planks(r, "#5e452e", 0.125)
    r = p["awning"] = s.place(136, 62, 3.4, 1.56, name="awning")
    r.fill("#d8d3c8" if kind != "family" else "#c9d3d8")
    for x in op.np.arange(0.0, 3.4, 0.17):
        r.shade(r.box(x, 0, x + 0.07, 1.56), SOOT, 0.3)
        r.light(r.box(x + 0.09, 0, x + 0.13, 1.56), "#ffffff", 0.3)
    r.fill(RUST, op.ramp(r.noise(0.4, 0.4), 0.55, 0.8), {"widow": 0.15, "family": 0.35, "driver": 0.75}[kind])
    r = p["tank"] = s.place(84, 48, 2.1, 1.2, name="propane tank")
    r.fill("#d9dce0")
    r.mottle(0.5, 0.3, 0.1)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.7), "#6a6f74", 0.6)
    r.light(r.box(0, 0.78, 2.1, 0.92), "#ffffff", 0.35)
    r.fill(RUST, op.ramp(r.noise(0.2, 0.2), 0.62, 0.85), {"widow": 0.2, "family": 0.3, "driver": 0.8}[kind])
    r = p["grille"] = s.place(32, 22, 0.58, 0.42, name="air conditioner")
    r.fill("#cbc3b1")
    for i in range(5):
        r.fill("#6d675c", r.box(0.05, 0.06 + i * 0.07, 0.53, 0.095 + i * 0.07))
    r = p["leaf"] = s.place(36, 84, 0.90, 2.06, name="door")
    op.door(r, 0, 0, r.mw, r.mh, st["door"], glass=True, lights=False)
    p.update(oh.swatches(s, dict(trim=st["trim"], steel="#50565c", concrete="#9a9791", unit="#cbc3b1", tin="#8f938f",
                                 lamp="#f5e3ba", skirt=st["skirt"], wood="#7a5b3e")))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ the model
def roof(k, p, far):
    r, t = p["roof"], p["trim"].uv()
    x = 10.14
    for side, way in ((1, "south"), (-1, "north")):
        getattr(k, way)(-x, x, 3.02, 3.20, side * 2.29, t)
        a, b = (-x, x) if side > 0 else (x, -x)
        k.quad([(a, 3.20, side * 2.29), (b, 3.20, side * 2.29), (b, 3.40, side * 0.60), (a, 3.40, side * 0.60)], r.uv())
    k.up(-x, x, -0.60, 0.60, 3.40, r.uv(0, 0.3, 20.28, 1.5))
    for a, way in ((x, "east"), (-x, "west")):
        d = 1 if a > 0 else -1
        getattr(k, way)(-2.29, 2.29, 3.02, 3.20, a, t)
        k.quad([(a, 3.20, d * 2.29), (a, 3.20, -d * 2.29), (a, 3.40, -d * 0.60), (a, 3.40, d * 0.60)], t)
    if not far:
        k.down(-x, x, -2.29, 2.29, 3.04, p["tin"].uv())


def tank(k, p, far):
    """The barrel, eight sides of it, lying north to south at the west end."""
    cx, cy, rad, z0, z1 = -10.72, 0.66, 0.41, -1.18, 0.98
    pts = [(cx + rad * math.cos(math.radians(22.5 + 45 * i)), cy + rad * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    pic = p["tank"]
    for i in range(8):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 8]
        if far and i not in (1, 2, 3, 4):                              # from far off: the top and the outer side
            continue
        v0, v1 = (ay - cy + rad) / (2 * rad) * 1.2, (by - cy + rad) / (2 * rad) * 1.2
        lo, hi = sorted((v0, v1))
        if hi - lo < 0.05:
            lo, hi = (0.9, 1.2) if ay > cy else (0.0, 0.3)
        k.quad([(ax, ay, z1), (ax, ay, z0), (bx, by, z0), (bx, by, z1)], pic.uv(0, lo, 2.1, hi))
    for z, order in ((z1, (1, 2, 3, 4, 5, 6, 7, 0)), (z0, (2, 1, 0, 7, 6, 5, 4, 3)))[:1 if far else 2]:
        ring = [(pts[i][0], pts[i][1], z) for i in order]
        for a, b, c, d in ((0, 1, 2, 3), (0, 3, 4, 7), (7, 4, 5, 6)):
            k.quad([ring[a], ring[b], ring[c], ring[d]], pic.uv(0, 0.2, 0.7, 0.9))
    if far:
        return
    for z in (-0.75, 0.55):
        k.box(cx - 0.33, cx + 0.33, 0.0, 0.30, z - 0.12, z + 0.12, p["concrete"].uv(), "NSWU")
    k.box(cx - 0.17, cx + 0.17, 1.02, 1.24, -0.31, 0.11, p["steel"].uv(), "NSEWU")


def model(s, p, st, far, hits):
    k = Skin(s)
    f = p["front"]
    f.holed(k, S, () if far else [DOOR])
    p["back"].flat(k, -S, -W, W, BASE, TOP)
    p["east"].flat(k, W, -S, S, BASE, TOP)
    p["west"].flat(k, -W, -S, S, BASE, TOP)
    roof(k, p, far)
    dx = DOOR[0]
    wood, dark, deck, steel = p["wood"].uv(), p["timber"].uv(), p["deck"].uv(), p["steel"].uv()
    aw, tr = p["awning"].uv(), p["trim"].uv()
    # the deck and its four steps
    k.box(dx - 1.2, dx + 1.2, FLOOR - 0.12, FLOOR, S, 3.55, wood, "SWE" if far else "SEWUD", uvs={"U": deck})
    if far:                                                            # four steps are one slope from here
        k.quad([(dx + 1.2, FLOOR, 3.48), (dx + 2.34, 0.0, 3.48), (dx + 2.34, 0.0, 2.22), (dx + 1.2, FLOOR, 2.22)], deck)
    for i in range(0 if far else 4):
        h, x = (4 - i) * 0.16, dx + 1.2 + i * 0.28
        k.box(x, x + 0.30, 0.0, h, 2.22, 3.48, wood, "NSEU", uvs={"U": p["deck"].uv(0, 0.1, 0.3, 1.36)})
    # the awning, its posts
    k.box(dx - 1.40, dx + 2.00, 2.96, 3.05, S, 3.70, tr, "SEWUD", uvs={"U": aw, "D": aw})
    for x in (dx - 1.28, dx + 1.88):
        k.box(x - 0.04, x + 0.04, 0.0 if x > dx + 1 else FLOOR, 2.96, 3.54, 3.62, steel, "S" if far else "NSEW")
    tank(k, p, far)
    k.box(-7.49, -6.91, 1.51, 1.93, -S - 0.50, -S, p["unit"].uv(), "N" if far else "NEWUD", uvs={"N": p["grille"].uv()})
    if st["kind"] == "driver":                                        # the mast and the dish
        k.box(-4.47, -4.39, 3.30, 5.10, -1.44, -1.36, steel, "SE" if far else "NSEW")
        for y, half in ((4.60, 0.55), (4.95, 0.34)):
            k.box(-4.43 - half, -4.43 + half, y, y + 0.04, -1.43, -1.39, steel, "S" if far else "NSUD")
        dish = [(6.3, 3.50, -1.0), (6.9, 3.50, -1.0), (7.05, 3.95, -1.2), (6.15, 3.95, -1.2)]
        k.quad(dish, p["unit"].uv())
        k.quad([dish[1], dish[0], dish[3], dish[2]], p["tin"].uv())
        if not far:
            k.box(6.57, 6.63, 3.36, 3.55, -1.06, -1.0, steel, "NSEW")
    if far:
        oh.bake(k, strength=0.25, inset=0.8)
        return k
    for x in (-5.2, 0.8):
        k.box(x - 0.11, x + 0.11, 3.36, 3.90, -0.61, -0.39, p["tin"].uv(), "NSEWU")
    for x in (dx - 1.12, dx + 1.12):
        for z in (2.25, 3.45):
            k.box(x - 0.06, x + 0.06, 0.0, FLOOR - 0.12, z - 0.06, z + 0.06, dark, "NSEW")
    k.box(dx - 1.18, dx - 1.10, FLOOR + 0.86, FLOOR + 0.94, S, 3.55, wood, "SEWUD")
    k.box(dx - 1.20, dx + 1.20, FLOOR + 0.86, FLOOR + 0.94, 3.46, 3.54, wood, "NSEWUD")
    for x in (dx - 1.14, dx, dx + 1.14):
        k.box(x - 0.04, x + 0.04, FLOOR, FLOOR + 0.86, 3.46, 3.54, dark, "NSEW")
    for z in (-0.35, 0.35):                                           # the hitch it came on
        k.box(-11.10, -W, 0.30, 0.42, z - 0.05, z + 0.05, steel, "NSUD")
    k.box(-11.22, -11.02, 0.26, 0.42, -0.12, 0.12, steel, "NSEWU")
    oh.jambs(k, p["trim"].uv(), "south", dx - 0.51, dx + 0.51, FLOOR, DOOR[3], S, S - IZ)

    k.start_inside()
    y0 = FLOOR + 0.02
    oh.floor(k, p["floor"], -IX, IX, -IZ, IZ, y0, big=3.3)
    k.up(dx - 0.51, dx + 0.51, IZ, S, y0, p["deck"].uv(0, 0, 1.0, 0.16))
    oh.floor(k, p["ceiling"], -IX, IX, -IZ, IZ, TOP - 0.02, big=4.0, down=True)
    y1 = TOP - 0.02
    from oc_game import wall_pieces
    r = p["infront"]                                                 # faces north: u = IX - x
    for a, b, q0, q1 in wall_pieces(-IX, IX, FLOOR, y1, [DOOR]):
        k.north(a, b, q0, q1, IZ, r.uv(IX - b, q0 - FLOOR, IX - a, q1 - FLOOR))
    k.south(-IX, IX, FLOOR, y1, -IZ, p["inback"].uv())
    k.west(-IZ, IZ, FLOOR, y1, IX, p["inend"].uv())
    k.east(-IZ, IZ, FLOOR, y1, -IX, p["inbed"].uv())
    part, cream = p["part"].uv(), p["trim"].uv()
    k.east(-IZ, 0.65, FLOOR, y1, -4.13, part)
    k.west(-IZ, 0.65, FLOOR, y1, -4.27, part)
    k.south(-4.27, -4.13, FLOOR, y1, 0.65, cream)
    door = p["leaf"]
    oh.leaf(k, door, "z", dx - 0.46, 1.12, 1.98, y0, 2.72, 0.03, 1.12)
    edge = p["wood"].uv()
    k.box(-3.70, 1.50, FLOOR, 1.58, -1.94, -1.26, p["counter"].uv(), "SEW", uvs={"E": edge, "W": edge})
    k.box(-3.75, 1.55, 1.56, 1.61, -1.97, -1.23, edge, "SEWU", uvs={"U": p["ktop"].uv()})
    sofa = p["sofa"].uv()
    k.box(4.60, 7.00, FLOOR, 1.06, -1.80, -0.90, sofa, "SEWU", uvs={"U": p["sofa"].uv(0, 0.4, 2.4, 0.9)})
    k.box(4.60, 7.00, 1.06, 1.48, -1.80, -1.52, sofa, "SEWU")
    for x in (4.60, 6.82):
        k.box(x, x + 0.18, 1.06, 1.26, -1.52, -0.90, sofa, "SEWU")
    k.box(5.20, 6.40, 1.02, 1.12, -0.23, 0.43, edge, "NSEWU")         # the low table
    for x in (5.26, 6.28):
        for z in (-0.17, 0.31):
            k.box(x, x + 0.06, FLOOR, 1.02, z, z + 0.06, p["timber"].uv(), "NSEW")
    for x in (-2.0, 4.8):                                             # ceiling lamps
        k.box(x - 0.45, x + 0.45, TOP - 0.10, TOP - 0.02, -0.22, 0.22, p["lamp"].uv(), "NSEWD")
    oh.bake(k, strength=0.45, inset=0.7,
            inside=lambda q: 0.98 if abs(q[0]) < IX + 0.005 and abs(q[2]) < IZ + 0.005 and FLOOR - 0.01 < q[1] < TOP + 0.01 else None)
    return k


if __name__ == "__main__":
    oh.houses(__file__, "kit_mobile_home", STYLES, paint, model, "The painted single-wide, three households.")
