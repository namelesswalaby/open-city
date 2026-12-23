"""The kit branch bank, painted, two paintings: today's shape and solid (art/kit_branch_bank.py).

Run with:  python3 art/build.py kit_branch_bank_painted
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_trade as ot

F = 0.08


def paint(s, st):
    p = {}
    stone = st["stone"]

    def brick(name, mw, mh):
        r = p[name] = ot.block(s, name, mw, mh, st.get("px", 40))
        op.brick(r, st["brick"])
        ot.foot(r, 0.25)
        return r

    def band(r, x0, x1):
        """The limestone top of a wall."""
        r.fill(stone, r.box(x0, 4.35, x1, r.mh))
        r.mottle(0.9, 0.5, 0.04)
        r.shade(r.box(x0, 4.27, x1, 4.35), "#5a4636", 0.5)
        r.shade(r.box(x0, 5.95, x1, 6.0), "#8a7a68", 0.6)

    def window(r, a, w, sill=0.42, head=3.85, panes=3):
        r.fill(stone, r.box(a - w / 2 - 0.2, sill - 0.2, a + w / 2 + 0.2, head + 0.22))
        ot.glazing(r, a - w / 2, sill, a + w / 2, head, panes, st["metal"])

    r = brick("front", 20.0, 4.35)
    for x in (4.8, 15.2):
        window(r, x, 6.2)
    ot.glazing(r, 8.9, 2.63, 11.1, 3.85, 2, st["metal"])
    r.fill(st["metal"], r.box(8.75, 0, 11.25, 2.62))
    r.fill(stone, r.box(0.45, 0.72, 1.45, 2.05))                                 # the cash machine
    r.fill(st["metal"], r.box(0.52, 0.78, 1.38, 1.98))
    op.pane(r, 0.66, 1.42, 1.22, 1.84, lights=True)
    for i in range(3):
        for j in range(3):
            r.fill("#c9c4b8", r.box(0.72 + 0.17 * i, 0.95 + 0.11 * j, 0.84 + 0.17 * i, 1.02 + 0.11 * j))
    ot.under(r, 0.7, 1.1)
    r = brick("west", 16.4, 6.1)                                                 # u = z - N
    window(r, 12.8, 3.6, panes=2)
    window(r, 7.8, 2.2, 1.12, 2.42, 1)
    band(r, 0, 16.4)
    r = brick("east", 16.4, 6.1)                                                 # u = FRONT_Z - z
    window(r, 3.8, 3.8, panes=2)
    window(r, 8.6, 3.4, panes=2)
    band(r, 0, 16.4)
    r = brick("back", 19.32, 6.1)                                                # u = (E - T) - x
    u = 9.66 - 6.2
    r.fill(stone, r.box(u - 0.75, 0, u + 0.75, 2.45))
    op.door(r, u - 0.6, F, u + 0.6, F + 2.2, colour="#424a52", glass=False, lights=False)
    band(r, 0, 19.32)
    r = p["portico"] = ot.block(s, "portico", 20.0, 1.75, 45)
    r.fill(stone)
    r.mottle(1.2, 0.6, 0.05)
    for i in range(1, 10):
        r.shade(r.box(i * 2.0, 0, i * 2.0 + 0.03, 1.75), "#8a7a68", 0.4)
    r.fill(op.mix(stone, "#ffffff", 0.25), r.box(0, 1.55, 20, 1.75))
    r.shade(r.box(0, 1.48, 20, 1.55), "#5a4636", 0.5)
    r.shade(r.box(0, 0, 20, 0.1), "#5a4636", 0.4)
    r.fill(st["metal"], r.box(3.1, 0.27, 16.9, 1.45))                             # the blank sign: 13.6 x 1.05
    r.fill(st["sign"], r.box(3.2, 0.345, 16.8, 1.395))
    r.shade(r.box(3.2, 1.28, 16.8, 1.395), "#8a7a68", 0.45)
    r = p["pier"] = ot.block(s, "pier", 0.68, 4.27, 40)
    r.fill(stone)
    r.mottle(0.3, 0.6, 0.06)
    r.fill(op.mix(stone, "#6a5a48", 0.35), r.box(0, 0, 0.68, 0.5))
    for y in (1.4, 2.6, 3.8):
        r.shade(r.box(0, y, 0.68, y + 0.03), "#8a7a68", 0.5)
    r = p["soffit"] = ot.block(s, "soffit", 20.0, 1.6, 20)
    r.fill(op.mix(stone, "#6a5a48", 0.35))
    r.fill("#fff0c8", r.box(7.3, 0.55, 12.7, 1.05))
    p["coping"] = ot.flat(s, "coping", op.mix(stone, "#6a5a48", 0.2), 0.06)
    p["roof"] = r = ot.block(s, "roof", 19.3, 15.7, 10)
    r.fill("#494d52")
    r.mottle(2.0, 2.0, 0.12, warm=False)
    p["plant"] = r = ot.flat(s, "roof plant", "#8b9096", 0.1)
    p["metal"] = ot.flat(s, "metal", st["metal"], 0.1)

    # indoors
    def inner(name, mw):
        r = p[name] = ot.block(s, name, mw, 4.37, 32)
        r.fill(st["plaster"])
        r.mottle(1.2, 0.9, 0.04)
        r.fill("#6b4026", r.box(0, 0, mw, 0.9))
        r.fill("#8a5a36", r.box(0, 0.9, mw, 0.98))
        ot.under(r, 0.5)
        return r
    r = inner("front inside", 19.32)                                             # u = (E - T) - x
    for x in (-5.2, 5.2):
        ot.glazing(r, 9.66 - x - 3.1, 0.34, 9.66 - x + 3.1, 3.77, 3, st["metal"], day=True)
    ot.glazing(r, 8.56, 2.55, 10.76, 3.77, 2, st["metal"], day=True)
    r = inner("back inside", 19.32)                                              # u = x - (W + T)
    u = 6.2 + 9.66
    op.door(r, u - 0.6, 0, u + 0.6, 2.2, colour="#424a52", glass=False, lights=False)
    for x in (2.2, 12.8):
        r.fill("#c9b896", r.box(x, 1.7, x + 1.6, 2.7))
        r.fill("#54707a", r.box(x + 0.12, 1.82, x + 1.48, 2.58))
    r = inner("west inside", 16.06)                                              # u = FRONT_Z - T - z
    ot.glazing(r, 7.06 - 3.8 - 1.8, 0.34, 7.06 - 3.8 + 1.8, 3.77, 2, st["metal"], day=True)
    ot.glazing(r, 7.06 + 1.2 - 1.1, 1.04, 7.06 + 1.2 + 1.1, 2.34, 1, st["metal"], day=True)
    r = inner("east inside", 16.06)                                              # u = z - (N + T)
    for z, w in ((3.6, 3.8), (-1.2, 3.4)):
        ot.glazing(r, z + 8.66 - w / 2, 0.34, z + 8.66 + w / 2, 3.77, 2, st["metal"], day=True)
    p["floor"] = r = ot.block(s, "lobby floor", 19.32, 16.06, 24)                 # u = x - (W + T), v = (FRONT_Z - T) - z
    r.fill("#d9cfbd")
    r.mottle(0.9, 0.9, 0.08)
    for i in range(1, 20):
        r.shade(r.box(i * 1.0, 0, i * 1.0 + 0.025, 16.06), "#8a7a68", 0.35)
    for i in range(1, 17):
        r.shade(r.box(0, i * 1.0, 19.32, i * 1.0 + 0.025), "#8a7a68", 0.35)
    r.fill(st["carpet"], r.box(9.66 + 4.4, 7.06 - 6.2, 9.66 + 9.2, 7.06 + 1.4))
    r.raised(9.66 + 4.5, 7.06 - 6.1, 9.66 + 9.1, 7.06 + 1.3, 0.09, lit="#c9a860", dark="#c9a860")
    p["ceiling"] = r = ot.block(s, "lobby ceiling", 19.32, 16.06, 12)
    r.fill("#e8e2d4")
    r.mottle(1.5, 1.5, 0.04)
    for x in (-4.5, 0.0, 4.5):
        for z in (-1.0, 3.6):
            r.light(r.box(9.66 + x - 1.4, 7.06 - z - 0.7, 9.66 + x + 1.4, 7.06 - z + 0.7, 0.3), "#fff0c0", 0.5)
            r.fill("#fff4d0", r.box(9.66 + x - 1.1, 7.06 - z - 0.32, 9.66 + x + 1.1, 7.06 - z + 0.32))
    r = p["teller"] = ot.block(s, "teller counter", 10.8, 1.08, 48)
    r.fill("#5a321f")
    r.mottle(1.0, 0.2, 0.1)
    for i in range(8):
        r.raised(0.12 + 1.34 * i, 0.16, 0.12 + 1.34 * i + 1.2, 0.9, 0.05, sunk=True)
    p["mahogany"] = r = ot.block(s, "desk", 1.8, 1.1, 48)
    r.fill("#5a321f")
    r.mottle(0.6, 0.2, 0.1)
    r.raised(0.12, 0.14, 1.68, 0.64, 0.05, sunk=True)
    p["marble"] = r = ot.block(s, "marble", 3.0, 1.0, 40)
    r.fill("#e4ded0")
    r.mottle(0.5, 0.2, 0.09)
    r.shade(r.noise(0.3, 0.2) > 0.68, "#a8a29a", 0.4)
    p["brass"] = ot.flat(s, "brass", "#c29b48", 0.12)
    r = p["vault"] = ot.block(s, "vault", 5.2, 3.4, 48)
    r.fill("#b8b0a2")
    r.mottle(0.8, 0.4, 0.07)
    for y in (0.85, 1.7, 2.55):
        r.shade(r.box(0, y, 5.2, y + 0.04), "#6a5a48", 0.6)
    r.fill("#5f6870", r.box(1.45, 0.12, 3.75, 2.72))
    r.fill("#c2c9cf", r.box(1.5, 0.22, 3.7, 2.62))
    r.raised(1.5, 0.22, 3.7, 2.62, 0.09)
    r.fill("#5f6870", r.oval(2.6, 1.42, 0.82, 0.82))
    r.fill("#aab2b9", r.oval(2.6, 1.42, 0.72, 0.72))
    for k in range(8):
        r.fill("#454c54", r.oval(2.6 + 0.92 * op.math.cos(k * 0.785), 1.42 + 0.92 * op.math.sin(k * 0.785), 0.07, 0.07))
    for a in ((-0.5, 0), (0.5, 0), (0, -0.5), (0, 0.5)):
        r.fill("#8a6a28", r.line(2.6, 1.42, 2.6 + a[0], 1.42 + a[1], 0.08))
    r.fill("#d9b45a", r.oval(2.6, 1.42, 0.22, 0.22))
    return p


def model(t, p, st, far):
    door = [] if far else [(0.0, 2.2, 0.0, F + 2.45)]
    t.wall("south", 7.4, -10, 10, 0, 4.35, p["front"], door)
    t.face("west", -9, 7.4, 0, 6.1, -10, p["west"], whole=True)
    t.face("east", -9, 7.4, 0, 6.1, 10, p["east"], whole=True)
    t.face("north", -9.66, 9.66, 0, 6.1, -9, p["back"], whole=True)
    for x, a0, a1 in ((0, -10, -9.66), (0, 9.66, 10)):
        t.face("north", a0, a1, 0, 6.1, -9, p["coping"], whole=True)
    # the portico
    t.face("south", -10, 10, 4.35, 6.1, 9.0, p["portico"], whole=True, ground=False)
    for way, x in (("east", 10.0), ("west", -10.0)):
        t.face(way, 7.4, 9.0, 4.35, 6.1, x, p["coping"], whole=True, ground=False)
    t.flat_up(-10, 10, 7.4, 9.0, 4.35, p["soffit"], down=True, whole=True)
    for x in (-9.65, -3.4, 3.4, 9.65):
        t.box((x, F + 2.135, 8.7), (0.68, 4.27, 0.6), p["pier"], sides="SNEW")
    ot.parapet(t, p, -10, 10, -9, 7.4, 4.67, 6.1, 0.34, p["roof"], p["coping"], p["coping"])
    t.flat_up(-10, 10, 7.4, 9.0, 6.1, p["coping"], whole=True)                    # the portico's top is deeper than a coping
    t.face("north", -9.66, 9.66, 4.67, 6.1, 7.4, p["coping"], whole=True, ground=False)
    t.box((0, 5.07, -3.5), (2.2, 0.8, 1.8), p["plant"])
    if far:
        return
    t.box((-10.16, 1.10, -1.2), (0.36, 0.16, 2.4), p["plant"], sides="SNWUD")
    t.box((-10.36, 3.08, -1.2), (0.72, 0.20, 3.8), p["coping"], sides="SNWUD")
    for way, x in (("east", -1.1), ("west", 1.1)):                                 # the doorway's sides and head
        t.face(way, 7.06, 7.4, F, F + 2.45, x, p["metal"], whole=True)
    t.flat_up(-1.1, 1.1, 7.06, 7.4, F + 2.45, p["metal"], down=True, whole=True)
    t.flat_up(-1.1, 1.1, 7.06, 9.0, F, p["coping"], whole=True)

    t.inside()
    t.flat_up(-9.66, 9.66, -8.66, 7.06, F + 0.02, p["floor"], whole=True)
    t.flat_up(-9.66, 9.66, -8.66, 7.06, 4.45, p["ceiling"], down=True, whole=True)
    t.wall("north", 7.06, -9.66, 9.66, F, 4.45, p["front inside"], [(0.0, 2.2, F, F + 2.45)])
    t.face("south", -9.66, 9.66, F, 4.45, -8.66, p["back inside"], whole=True)
    t.face("east", -8.66, 7.06, F, 4.45, -9.66, p["west inside"], whole=True)
    t.face("west", -8.66, 7.06, F, 4.45, 9.66, p["east inside"], whole=True)
    for x in (-1.05, 1.05):                                                        # the doors, swung in
        for way in ("east", "west"):
            t.face(way, 6.06, 7.02, F, F + 2.39, x, p["metal"], whole=True)
    t.box((-1.2, F + 0.56, 3.2), (1.8, 1.12, 0.72), p["mahogany"], per={"U": p["marble"]})
    t.box((-1.2, F + 1.14, 3.2), (1.92, 0.06, 0.82), p["marble"], sides="SNEW")
    t.flat_up(-2.16, -0.24, 2.79, 3.61, F + 1.17, p["marble"], whole=True)
    t.box((-0.8, F + 0.54, -2.2), (10.8, 1.08, 0.92), p["mahogany"], sides="SNEW", per={"S": p["teller"], "N": p["teller"]})
    t.box((-0.8, F + 1.10, -2.2), (11.0, 0.08, 1.08), p["marble"])
    for x in (-4.8, -2.1, 0.6, 3.3):
        t.box((x, F + 1.48, -2.2), (0.14, 0.68, 0.88), p["brass"])
    t.box((-2.5, F + 1.7, -7.7), (5.2, 3.4, 2.0), p["marble"], sides="SEWU", per={"S": p["vault"]})
    for z in (1.0, 4.4):
        t.box((7.2, F + 0.38, z), (1.7, 0.76, 0.9), p["mahogany"], sides="SNEW")
        t.box((7.2, F + 0.78, z), (1.8, 0.06, 0.98), p["marble"])


ot.build(__file__, "kit_branch_bank",
         {"": {"seed": 51, "brick": "#8d4b3a", "stone": "#dfd8ca", "metal": "#4a3f34", "sign": "#ebe5d8", "plaster": "#e8dfcc", "carpet": "#2d4738"},
          "_b": {"seed": 52, "brick": "#b98a58", "stone": "#cdc4b2", "metal": "#2f3f3c", "sign": "#d9e0d4", "plaster": "#dfe2d6", "carpet": "#5a2f38"}},
         paint, model, "A roadside branch bank, painted: portico, drive-up window, teller counter, vault door and two desks.")
