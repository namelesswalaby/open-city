"""Oxgate Self Storage, painted: the rows of roll-up doors are a picture, the two open units and the office are real.

Run with:  python3 art/build.py oxgate_self_storage_painted
Today's shape and solid (art/oxgate_self_storage.py), on art/lib/oc_trade.py. The chain-link fence cannot be painted
see-through (the painted material has no alpha): it is posts every 9 m and five thin rails.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_trade as ot

WALL, ROOF, ORANGE, RIB, FASCIA = "#dcd7cc", "#7c838a", "#c95f28", "#9e481b", "#b85220"
CONCRETE, POST, MESH = "#9c9890", "#9ca4ac", "#b0b8c0"
EAVE, FLOOR = 2.86, 0.06
ROWS = (-20.5, -2.5, 15.5)
OPEN = (-4.5, 7.5)


def door(r, x, bent=False, faded=0.0):
    x0, x1, y1 = x - 1.21, x + 1.21, FLOOR + 2.28
    r.fill("#8d8a82", r.box(x0 - 0.07, FLOOR, x1 + 0.07, y1 + 0.09))
    r.fill(op.mix(ORANGE, "#e8c8a0", faded), r.box(x0, FLOOR, x1, y1))
    y = FLOOR + 0.14
    while y < y1 - 0.06:
        r.fill(RIB, r.box(x0, y, x1, y + 0.035), 0.75)
        r.light(r.box(x0, y + 0.035, x1, y + 0.065), alpha=0.16)
        y += 0.16
    r.shade(r.box(x0, y1 - 0.30, x1, y1) * op.ramp(r.Y, y1 - 0.30, y1), "#5a3020", 0.6)
    r.fill("#4a4238", r.box(x - 0.30, FLOOR + 0.55, x + 0.30, FLOOR + 0.61))
    r.fill("#c9b26a", r.box(x + 0.34, FLOOR + 0.50, x + 0.44, FLOOR + 0.66))
    if bent:
        r.shade(r.oval(x - 0.4, 0.9, 0.55, 0.22, 0.9), "#3a1c10", 0.55)
        r.light(r.oval(x - 0.35, 1.02, 0.4, 0.08, 0.9), alpha=0.35)


def bays(r, odd):
    r.fill(WALL)
    r.mottle(0.9, 0.7, 0.07)
    for i in range(5):
        cx = 1.5 + 3 * i
        door(r, cx, bent=i == odd, faded=0.22 if i == (odd + 2) % 5 else 0.0)
        r.fill("#b9b4a8", r.box(cx + 1.47, 0, cx + 1.53, EAVE))
    r.fill(CONCRETE, r.box(0, 0, r.mw, 0.09))
    r.shade(r.box(0, EAVE - 0.35, r.mw, EAVE) * op.ramp(r.Y, EAVE - 0.35, EAVE), "#6a5a48", 0.7)
    op.weather(r, top=0.15, foot=0.35, runs=5)


def plain(r, pipe=None):
    r.fill(WALL)
    r.mottle(0.9, 0.7, 0.08)
    x = 0.3
    while x < r.mw:
        r.shade(r.box(x, 0, x + 0.03, r.mh), "#8a7a68", 0.35)
        x += 0.45
    r.fill(CONCRETE, r.box(0, 0, r.mw, 0.09))
    if pipe:
        r.fill("#8b8f93", r.box(pipe, 0, pipe + 0.12, r.mh))
    op.weather(r, top=0.2, foot=0.45, runs=4)


def paint(s, st):
    p = {}
    p["a"], p["b"] = ot.strip(s, "doors", 15.0, EAVE, 68), ot.strip(s, "doors other", 15.0, EAVE, 68)
    bays(p["a"], 1)
    bays(p["b"], 3)
    p["end"] = ot.block(s, "row end", 9.0, EAVE, 40)
    plain(p["end"], 1.1)
    p["roof"] = r = ot.strip(s, "roof", 15.0, 9.6, 20)
    r.fill(ROOF)
    r.mottle(2.5, 2.0, 0.09, warm=False)
    for i in range(30):
        r.shade(r.box(i * 0.5, 0, i * 0.5 + 0.08, 9.6), "#565a60", 0.45)
        r.light(r.box(i * 0.5 + 0.08, 0, i * 0.5 + 0.15, 9.6), alpha=0.14)
    p["fascia"] = r = ot.strip(s, "fascia", 15.0, 0.28, 30)
    r.fill(FASCIA)
    r.mottle(1.2, 0.3, 0.1)
    r.shade(r.box(0, 0, 15, 0.06), "#4a2a18", 0.6)
    p["locker"] = r = ot.block(s, "locker wall", 3.0, 2.8, 40)
    plain(r)
    r.shade(r.box(0, 0, 3, 2.8), "#8a7a6a", 0.35)
    for k in range(3):
        r.fill("#7a5a3c", r.box(0.2, 1.1 + 0.45 * k, 2.8, 1.15 + 0.45 * k), 0.9)
    p["slab"] = ot.flat(s, "slab", CONCRETE, 0.1)
    p["box"] = r = ot.block(s, "moving box", 0.9, 0.9, 70)
    r.fill("#a8875a")
    r.mottle(0.3, 0.3, 0.09)
    r.fill("#c9ad7c", r.box(0.36, 0, 0.54, 0.9), 0.8)
    r.shade(r.box(0, 0.86, 0.9, 0.9), "#6a4a2a", 0.6)
    r.shade(r.box(0, 0, 0.9, 0.04), "#6a4a2a", 0.6)
    r.fill("#5a3f22", r.box(0.08, 0.55, 0.30, 0.59), 0.8)
    p["drum"] = ot.flat(s, "door drum", "#b0541f", 0.1)

    # the office
    p["front"] = r = ot.block(s, "office front", 8.0, 3.2, 64)
    r.fill(WALL)
    r.mottle(0.9, 0.7, 0.07)
    r.fill(CONCRETE, r.box(0, 0, 8, 0.09))
    r.fill("#7d776c", r.box(1.83, 0, 3.17, 2.36))
    x0, x1, y0, y1 = 5.8 - 1.6, 5.8 + 1.6, FLOOR + 0.65, FLOOR + 2.05
    r.fill("#8d8a82", r.box(x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1))
    for i in range(3):
        a = x0 + i * 3.2 / 3
        op.pane(r, a + 0.04, y0 + 0.02, a + 3.2 / 3 - 0.04, y1 - 0.02, seed_x=i)
    r.fill("#f2eee2", r.box(3.45, 1.35, 3.95, 1.75))
    r.fill(RIB, r.box(3.5, 1.62, 3.9, 1.69))
    for k in range(3):
        r.fill("#55504a", r.box(3.5, 1.42 + 0.06 * k, 3.82, 1.44 + 0.06 * k), 0.7)
    op.weather(r, top=0.35, foot=0.3, runs=3)
    p["side"] = ot.block(s, "office side", 6.0, 3.2, 40)
    plain(p["side"], 5.4)
    p["blank"] = r = ot.block(s, "sign board", 5.6, 0.72, 40)
    r.fill("#ede7d9")
    r.mottle(1.2, 0.3, 0.06)
    r.raised(0.05, 0.05, 5.55, 0.67, 0.05)
    for name, window in (("inner front", True), ("inner", False)):
        p[name] = r = ot.block(s, name, 7.44 if window else 5.44, 3.14, 40)
        r.fill("#e4dccb")
        r.mottle(1.0, 0.8, 0.05)
        r.fill("#8c603c", r.box(0, 0, r.mw, 0.12))
        r.shade(r.box(0, 2.8, r.mw, 3.14) * op.ramp(r.Y, 2.8, 3.14), "#8a7a68", 0.6)
    r = p["inner front"]                                  # seen from inside: left is east
    cx = 27.72 - 25.8
    r.fill("#f2eee2", r.box(cx - 1.68, 0.57, cx + 1.68, 2.13))
    for i in range(3):
        a = cx - 1.6 + i * 3.2 / 3
        op.pane(r, a + 0.04, 0.67, a + 3.2 / 3 - 0.04, 2.03, lights=False)
        r.light(r.box(a + 0.04, 0.67, a + 3.2 / 3 - 0.04, 2.03), "#dceaf2", 0.45)
    r = p["inner"]
    r.fill("#f2eee2", r.box(1.0, 1.2, 2.3, 2.1))
    for k in range(4):
        r.fill("#55504a", r.box(1.1, 1.32 + 0.18 * k, 2.2, 1.37 + 0.18 * k), 0.8)
    r.fill("#c9d0d4", r.box(3.2, 1.1, 4.4, 2.2))
    for ix in range(4):
        for iy in range(3):
            r.fill("#b08a40", r.box(3.28 + 0.28 * ix, 1.22 + 0.32 * iy, 3.38 + 0.28 * ix, 1.38 + 0.32 * iy))
    p["floor"] = r = ot.block(s, "office floor", 8.0, 6.0, 24)
    r.fill("#b4a993")
    r.mottle(0.8, 0.8, 0.07)
    for i in range(1, 16):
        r.shade(r.box(i * 0.5, 0, i * 0.5 + 0.02, 6), "#6a5a48", 0.35)
    for i in range(1, 12):
        r.shade(r.box(0, i * 0.5, 8, i * 0.5 + 0.02), "#6a5a48", 0.35)
    p["ceil"] = r = ot.block(s, "office ceiling", 8.0, 6.0, 16)
    r.fill("#ece7dc")
    r.mottle(1.0, 1.0, 0.04)
    p["lamp"] = r = ot.flat(s, "lamp", "#fff0c8", 0.0)
    p["door"] = r = ot.block(s, "office door", 0.96, 2.16, 60)
    op.door(r, 0.04, 0.02, 0.92, 2.12, colour="#424a52", lights=False)
    p["counter"] = r = ot.block(s, "counter", 3.8, 0.96, 50)
    r.fill("#8c603c")
    r.mottle(0.9, 0.2, 0.1)
    for i in range(5):
        r.raised(0.08 + 0.74 * i, 0.12, 0.74 * i + 0.74, 0.78, 0.04, sunk=True)
    r.fill("#5a3a22", r.box(0, 0.86, 3.8, 0.96))

    p["post"] = r = ot.flat(s, "fence", POST, 0.08)
    p["wire"] = ot.flat(s, "wire", MESH, 0.05)
    p["yellow"] = r = ot.flat(s, "bollard", "#dba92a", 0.1)
    p["dark"] = ot.flat(s, "keypad", "#424a52", 0.08)
    return p


def rail(t, p, axis, at, a, b, y, h):
    for way in ("south", "north") if axis == "x" else ("east", "west"):
        t.face(way, a, b, y - h / 2, y + h / 2, at, p, whole=True, ground=False)


def rows(t, p, st, far):
    for n, cz in enumerate(ROWS):
        zs, zn = cz + 4.5, cz - 4.5
        front, back = (p["a"], p["b"]) if n != 1 else (p["b"], p["a"])
        holes = [(x, 2.5, 0.0, FLOOR + 2.35) for x in OPEN] if n == 1 and not far else []
        t.wall("south", zs, -30, 30, 0, EAVE, front, holes)
        t.wall("north", zn, -30, 30, 0, EAVE, back)
        for way, x in (("east", 30.0), ("west", -30.0)):
            t.face(way, zn, zs, 0, EAVE, x, p["end"], whole=True)
        lo, hi = EAVE, EAVE + 0.28
        for way, at in (("south", cz + 4.75), ("north", cz - 4.75)):
            t.face(way, -30.2, 30.2, lo, hi, at, p["fascia"], ground=False)
        for way, x in (("east", 30.2), ("west", -30.2)):
            t.face(way, cz - 4.75, cz + 4.75, lo, hi, x, p["drum"], whole=True, ground=False)
        t.flat_up(-30.2, 30.2, cz - 4.75, cz + 4.75, hi, p["roof"])
        t.box((0, EAVE + 0.42, cz), (60.24, 0.30, 4.86), p["roof"], sides="SNU" if far else "SNEWU")
        if not far:
            t.flat_up(-30.2, 30.2, zs, cz + 4.75, lo, p["slab"], down=True, whole=True)
            t.flat_up(-30.2, 30.2, cz - 4.75, zn, lo, p["slab"], down=True, whole=True)


def office(t, p, far):
    door_hole = [] if far else [(22.5, 1.2, 0.0, FLOOR + 2.2)]
    t.wall("south", 30.5, 20, 28, 0, 3.2, p["front"], door_hole)
    t.wall("north", 24.5, 20, 28, 0, 3.2, p["side"] if far else p["side"])
    t.face("east", 24.5, 30.5, 0, 3.2, 28.0, p["side"], whole=True)
    t.face("west", 24.5, 30.5, 0, 3.2, 20.0, p["side"], whole=True)
    t.box((24, 3.34, 27.5), (8.4, 0.28, 6.4), p["drum"], sides="SNEWU", per={"U": p["roof"]})
    if far:
        return
    t.flat_up(19.8, 28.2, 30.5, 30.7, 3.2, p["slab"], down=True, whole=True)
    t.face("south", 19.78, 28.22, 3.07, 3.49, 30.76, p["fascia"], ground=False)
    t.box((24, 3.82, 30.68), (5.6, 0.72, 0.10), p["blank"], sides="SNEWU")


def jambs(t, r, x0, x1, head, z0, z1):
    """The reveal of a doorway through a wall z0..z1."""
    t.face("east", z0, z1, FLOOR, head, x0, r, whole=True)
    t.face("west", z0, z1, FLOOR, head, x1, r, whole=True)
    t.flat_up(x0, x1, z0, z1, head, r, down=True, whole=True)


def model(t, p, st, far):
    rows(t, p, st, far)
    office(t, p, far)
    if far:
        return

    # fence, gate, bollards
    runs = [("x", -30.0, -36.5, 36.5), ("z", -36.5, -30.0, 31.0), ("z", 36.5, -30.0, 31.0),
            ("x", 31.0, -36.5, 10.0), ("x", 31.0, 16.0, 20.0), ("x", 31.0, 28.0, 36.5)]
    for axis, at, a, b in runs:
        n = max(1, int(round((b - a) / 9.0)))
        for i in range(n + 1):
            v = a + (b - a) * i / n
            c = (v, 1.34, at) if axis == "x" else (at, 1.34, v)
            t.box(c, (0.09, 2.68, 0.09), p["post"], sides="SNEW")
        for y, h, r in ((2.38, 0.07, "post"), (1.80, 0.03, "wire"), (1.20, 0.03, "wire"), (0.60, 0.03, "wire"), (0.09, 0.035, "wire")):
            rail(t, p[r], axis, at, a, b, y, h)
    z = 30.72
    for y in (2.38, 0.12):
        rail(t, p["post"], "x", z, 3.6, 9.8, y, 0.09)
    rail(t, p["wire"], "x", z, 3.6, 9.8, 1.2, 0.04)
    for gx in (3.65, 6.70, 9.75):
        t.box((gx, 1.25, z), (0.08, 2.30, 0.10), p["post"], sides="SNEW")
    for gx in (9.75, 16.25):
        t.box((gx, 0.60, 31.35), (0.22, 1.20, 0.22), p["yellow"])
    t.box((16.70, 0.68, 32.10), (0.26, 1.36, 0.26), p["dark"])

    # the jambs are seen from both sides of each opening
    for x in OPEN:
        jambs(t, p["slab"], x - 1.25, x + 1.25, FLOOR + 2.35, 1.72, 2.0)
    jambs(t, p["slab"], 21.9, 23.1, FLOOR + 2.2, 30.22, 30.5)

    t.inside()
    for x in OPEN:                                        # the two open units
        a, b, back, front = x - 1.34, x + 1.34, -2.5, 1.72
        t.flat_up(x - 1.25, x + 1.25, back, 2.0, FLOOR, p["slab"], whole=True)
        t.face("south", a, b, FLOOR, EAVE, back, p["locker"], whole=True)
        t.face("east", back, front, FLOOR, EAVE, a, p["locker"], whole=True)
        t.face("west", back, front, FLOOR, EAVE, b, p["locker"], whole=True)
        t.wall("north", front, a, b, FLOOR, EAVE, p["locker"], [(x, 2.5, 0.0, FLOOR + 2.35)])
        t.flat_up(a, b, back, front, EAVE - 0.01, p["slab"], down=True, whole=True)
        bx0 = x - 1.5
        t.box((bx0 + 1.10, FLOOR + 0.45, -1.80), (0.90, 0.90, 0.80), p["box"])
        t.box((bx0 + 2.05, FLOOR + 0.35, -1.75), (0.75, 0.70, 0.70), p["box"])
        t.box((bx0 + 1.45, FLOOR + 1.15, -1.80), (0.70, 0.50, 0.65), p["box"])
        t.box((x, FLOOR + 2.48, 1.68), (2.50, 0.26, 0.26), p["drum"], sides="SND")

    t.flat_up(20.28, 27.72, 24.78, 30.22, FLOOR, p["floor"], whole=True)
    t.flat_up(21.9, 23.1, 30.22, 30.5, FLOOR, p["slab"], whole=True)
    t.flat_up(20.28, 27.72, 24.78, 30.22, 3.2, p["ceil"], down=True, whole=True)
    t.wall("north", 30.22, 20.28, 27.72, FLOOR, 3.2, p["inner front"], [(22.5, 1.2, 0.0, FLOOR + 2.2)])
    t.face("south", 20.28, 27.72, FLOOR, 3.2, 24.78, p["inner"], whole=True)
    t.face("east", 24.78, 30.22, FLOOR, 3.2, 20.28, p["inner"], whole=True)
    t.face("west", 24.78, 30.22, FLOOR, 3.2, 27.72, p["inner"], whole=True)
    t.box((21.95, FLOOR + 1.08, 29.72), (0.06, 2.16, 0.96), p["door"], sides="EWSNU")
    t.box((25.0, FLOOR + 0.48, 26.2), (3.8, 0.96, 0.75), p["counter"])
    t.box((24.0, 3.06, 27.5), (2.4, 0.06, 1.0), p["lamp"], sides="SNEWD")


ot.build(__file__, "oxgate_self_storage", {"": {"seed": 41}}, paint, model,
         "Oxgate Self Storage, painted: three 60 m rows of roll-up doors, two units open with boxes in them, the walkable rental "
         "office, the fence with its gate slid open. The fence is posts and thin rails, not chain link.")
