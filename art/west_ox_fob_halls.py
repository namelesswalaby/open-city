"""FOB Toadhop. Build with python3 art/build.py west_ox_fob_halls.
Centered on the slab, long axis X, public approaches on +Z. Rotate the pool
to face the vehicle court. Dimensions are roof pixels from West Ox v4.
"""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_house
import oc_painter as op
import oc_trade as trade
from oc_game import wall_pieces

# Long and short dimensions, eaves, finish, entrance board.
PLAN = {
    "barracks": (24, 9, 4.5, "#aea98a", "QUARTERS"),
    "motor_pool": (46, 16, 9, "#748073", "MOTOR POOL"),
    "warehouse": (43, 15, 10, "#929581", "SUPPLY"),
    "command": (12, 11, 5, "#66777a", "TOADHOP"),
    "helipad": (25, 25, 0, "#858582", ""),
}
INK, GOLD, WHITE = "#252e36", "#e4ad39", "#edead5"


def pad(r):
    # Saw cuts, patched slabs, tire scrub and a repainted touchdown ring.
    r.blocks("#888a86", 5, 5, .095, "#505859", vary=.068, offset=0)
    r.mottle(2, 3, .07, warm=False)
    for x in (20, 28, 36, 52):
        r.shade(r.line(x, 12, x + 3, 42, .6, .35), INK, .23)
    for i in (2, 70):
        r.fill(WHITE, r.box(i, 2, i + .45, 70.45))
        r.fill(WHITE, r.box(2, i, 70.45, i + .45))
    ring = r.oval(36, 36, 26, 26) - r.oval(36, 36, 24.6, 24.6)
    r.fill(GOLD, ring)
    for x in (25, 43):
        r.fill(WHITE, r.box(x, 22, x + 4, 50))
    r.fill(WHITE, r.box(29, 34, 43, 38))
    for x in (5, 67):
        for y in (5, 67):
            r.fill(GOLD, r.box(x - 2, y - 2, x + 2, y + 2))
            r.fill(INK, r.box(x - 1, y - 1, x + 1, y + 1))
    r.letters("TH 01", 36, 4, 3.5, WHITE, serif=False)
    r.mottle(.7, .8, .075, warm=False)


def paint(s, kind, h, color, title):
    p = {"steel": trade.flat(s, "steel", INK)}
    if not h:
        p["pad"] = trade.block(s, "landing", 72, 72, px=10)
        pad(p["pad"])
        return p
    for key, tone in (("stripe", GOLD), ("trim", "#566154"), ("cloth", "#838871"),
                      ("pillow", "#ccc7ad"), ("wood", "#a18054")):
        p[key] = trade.flat(s, key, tone)
    r = p["vent"] = trade.strip(s, "ridge vents", 12, 1.2, px=48)
    r.fill(INK)
    for y in (.15, .35, .55, .75, .95):
        r.fill("#5d6a6c", r.box(0, y, 12, y + .09))
    for x in range(0, 12, 2):
        r.fill("#75817e", r.box(x, 0, x + .1, 1.2))
    if kind == "barracks":
        r = p["blanket"] = trade.block(s, "folded wool", 1.1, 2.3, px=64)
        r.fill("#b5b39b")
        r.fill("#65715c", r.box(0, 0, 1.1, 1.45))
        for y in (.21, .31, 1.38):
            r.fill(WHITE, r.box(0, y, 1.1, y + .04))
        r.mottle(.08, .14, .08)
    if kind == "command":
        r = p["screen"] = trade.block(s, "sector display", 1.1, .72, px=110)
        r.fill(INK)
        r.fill("#36545a", r.box(.05, .05, 1.05, .67))
        for x in np.arange(.15, 1, .1):
            r.fill("#577177", r.box(x, .05, x + .01, .67))
        r.fill("#91c0c4", r.poly([(.5,.05),(.7,.36),(.54,.67),(.6,.67),(.76,.36),(.58,.05)]))
        r.fill(GOLD, r.box(.22, .25, .39, .51))
        r.fill(WHITE, r.box(.22, .34, .98, .37))
    if kind == "motor_pool":
        for i in range(7):
            r = p[i] = trade.block(s, "bay %d" % i, 2, 1.6, px=60)
            r.fill(GOLD)
            r.letters("0%d" % (i + 1), 1, .27, 1.06, INK, serif=False)
    for key in ("wall", "glass"):
        r = p[key] = trade.strip(s, key, 16, h, px=32)
        r.fill(color)
        for x in np.arange(0, 16, .4):
            r.shade(r.box(x, 0, x + .055, h), INK, .27)
            r.light(r.box(x + .055, 0, x + .1, h), WHITE, .24)
        r.fill("#525c53", r.box(0, 0, 16, .86))
        r.fill("#95968c", r.box(0, 0, 16, .35))
        r.fill(GOLD, r.box(0, .8, 16, .92))
        for x in (0, 8):
            r.fill(INK, r.box(x, 0, x + .15, h))
            r.drip(x + .15, h, 2, .18, alpha=.36)
        if key == "glass":
            for j, x in enumerate((2, 6, 10, 14)):
                y = h - 2.85
                op.window(r, x - 1.25, y, x + 1.25, y + 1.53, frame=INK,
                          trim="#89938b", blinds=(.1 * j, .24), lights=False, seed_x=x)
        op.weather(r, neutral=True)
    r = p["roof"] = trade.strip(s, "standing seams", 24, 12, px=16)
    r.fill("#384453")
    for x in range(24):
        r.shade(r.box(x, 0, x + .10, 12), INK, .72)
        r.light(r.box(x + .10, 0, x + .16, 12), WHITE, .24)
    r.mottle(3, 5, .06, warm=False)
    r = p["deck"] = trade.strip(s, "aisle", 18, 12, px=18)
    r.blocks("#858681", 3, 3, .045, "#585b56", vary=.035, offset=0)
    for x in (1, 17):
        r.fill(GOLD, r.box(x, 0, x + .11, 12))
    if kind == "motor_pool":
        for x in (7, 11):
            r.shade(r.line(x, 0, x, 12, .65, .21), INK, .43)
        r.shade(r.oval(9, 6, 1.8, 2, .7), "#392e28", .55)
    r.mottle(.5, .7, .06)
    r = p["board"] = trade.block(s, "entry", 10, 1.6, px=64)
    r.fill(INK)
    r.fill(GOLD, r.box(0, 0, .35, 1.6))
    r.letters(title, 5.15, .34, .93, WHITE, serif=False)
    r.raised(0, 0, 10, 1.6, .05)
    r = p["guard"] = trade.block(s, "guards", 1, 2, px=64)
    r.fill(GOLD)
    for y in np.arange(-1, 2, .56):
        r.fill(INK, r.poly([(0, y), (1, y + .55), (1, y + .82), (0, y + .27)]))
    r.mottle(.12, .15, .09)
    r = p["locker"] = trade.block(s, "locker", 2, 2, px=64)
    r.fill("#606e60")
    for x in (0, 1):
        r.raised(x, 0, x + 1, 2, .055, sunk=True)
        for i in range(4):
            r.fill(INK, r.box(x + .2, 1.55 + i * .08, x + .8, 1.59 + i * .08))
        r.fill(WHITE, r.box(x + .28, 1.31, x + .72, 1.46))
        r.fill(INK, r.box(x + .1, .78, x + .16, 1.08))
    r = p["case"] = trade.block(s, "cargo", 3, 2, px=56)
    r.fill("#997c51")
    for x in (.25, 2.6):
        r.fill(INK, r.box(x, 0, x + .14, 2))
    r.fill(WHITE, r.box(.7, .65, 2.3, 1.37))
    r.letters("OX 31", 1.5, .85, .32, INK, serif=False)
    r.mottle(.2, .4, .1)
    return p


def model(t, p, kind, w, d, h):
    hits = []
    a, b = w / 2, d / 2
    pool = kind == "motor_pool"
    depot = kind == "warehouse"

    def box(x, y, z, width, height, depth, key, front=None, top=None):
        c, size = (x, y, z), (width, height, depth)
        hits.append((c, size))
        per = {"S": p[front or key], "U": p[top or key]}
        t.box(c, size, p[key], sides="SNEWUD", per=per)

    if not h:
        box(0, -.08, 0, w, .24, d, "steel", top="pad")
        return hits

    lanes = range(-54, 55, 18) if pool else [0]
    width, head = (14, 6.6) if pool else (2.6, 2.7)
    gaps = [(x, width, 0, head) for x in lanes]
    if depot:
        gaps.extend((x, 10, 0, 6) for x in (-36, 36))
    thick = .32
    rear = b - thick
    if pool or depot:
        t.wall("south", b, -a, a, 0, h, p["wall"], gaps)
    else:
        t.wall("south", b, -6, 6, 0, h, p["wall"], gaps)
        for l, r in ((-a, -6), (6, a)):
            t.wall("south", b, l, r, 0, h, p["glass"])
    t.wall("north", -b, -a, a, 0, h, p["glass"])
    for sign, way in ((1, "east"), (-1, "west")):
        t.wall(way, sign * a, -b, b, 0, h, p["glass"])
        hits.append(((sign * (a - thick / 2), h / 2, 0), (thick, h, d)))
    # Bound the size of collision triangles across the long rear wall.
    # A truck overlap at x=36 missed the single 126 m warehouse face.
    count = 12 if depot else 1
    step = w / count
    for i in range(count):
        hits.append(((-a + (i + .5) * step, h / 2, -b + thick / 2), (step, h, thick)))
    for l, r, lo, hi in wall_pieces(-a, a, 0, h, gaps):
        hits.append((((l + r) / 2, (lo + hi) / 2, b - thick / 2), (r - l, hi - lo, thick)))
    t.flat_up(-a, a, -b, b, .06, p["deck"])
    hits.append(((0, -.06, 0), (w, .24, d)))
    # Raised longitudinal ventilation monitor over the shop floor.
    box(0, h + .18, 0, w, .36, d, "steel", top="roof")
    if kind == "command":
        box(0, h + 1.9, -3, 21, 3.08, 13, "trim", front="glass", top="roof")
        box(-6, h + 7, -3, .42, 7.12, .42, "steel")
        if not t.far:
            for y in (7, 9, 10):
                box(-6, h + y, -3, 3.2, .16, .23, "pillow")
    else:
        box(0, h + .96, 0, w * .82, 1.2, d * .19, "vent", top="roof")
    t.face("south", -5, 5, head + .06, head + 1.66, b + .045, p["board"], whole=True)
    if t.far:
        t.face("south", -a, a, 0, h, -rear, p["wall"], light=.52)
        for sign, way in ((1, "west"), (-1, "east")):
            t.face(way, -b, b, 0, h, sign * (a - thick), p["wall"], light=.55)
        return hits
    if pool:
        for i, x in enumerate(lanes):
            t.face("south", x - 8.8, x - 6.8, 6.7, 8.3, b + .04, p[i], whole=True)
    for x, span, _, height in gaps:
        for sign, way in ((-1, "east"), (1, "west")):
            edge = x + sign * span / 2
            t.face(way, rear, b, 0, height, edge, p["steel"], whole=True)
            box(edge + sign * .24, height / 2, b + .03, .48, height, .06, "steel")
            t.face("south", edge + sign * .24 - .23, edge + sign * .24 + .23,
                   .12, 1.65, b + .075, p["guard"], whole=True)
        t.flat_up(x - span / 2, x + span / 2, rear, b, height, p["steel"], down=True)
    t.inside()
    t.wall("north", rear, -a, a, 0, h, p["wall"], gaps)
    t.wall("south", -rear, -a, a, 0, h, p["glass"])
    for sign, way in ((1, "west"), (-1, "east")):
        t.wall(way, sign * (a - thick), -rear, rear, 0, h, p["glass"])
    for x in range(6, int(a), 12):
        for sign in (-1, 1):
            box(sign * x, h - .18, 0, .28, .36, 2 * rear, "trim")
    if kind == "barracks":
        for side in (-1, 1):
            for x in range(6, 34, 4):
                for z in (-9, -3, 4, 10):
                    box(side * x, .31, z, 1.1, .5, 2.3, "trim", top="blanket")
                    box(side * x, .64, z - .79, .84, .16, .49, "pillow")
                box(side * x, 1.06, -12, 2, 2, .68, "trim", front="locker")
    elif depot:
        for x in range(-60, 61, 12):
            for z in (-16, -6, 7):
                if z > 0 and x in (-36, 0, 36):
                    continue
                height = 2 if (x // 12 + z) % 3 else 4
                box(x, .06 + height / 2, z, 4, height, 3, "wood", front="case")
    elif pool:
        for x in lanes:
            box(x, .61, -20, 6, 1.1, 1.6, "trim", front="locker", top="wood")
            box(x - 5, 1.06, -20, 2, 2, .8, "trim", front="locker")
    else:
        for x in (-9, 9):
            for z in (-8, 0, 8):
                box(x, .5, z, 7, .88, 1.8, "trim", top="wood")
                for dx in (-2, 0, 2):
                    box(x + dx, 1.3, z, 1.1, .72, .22, "steel", front="screen")
                    box(x + dx, .36, z - 1.7, .65, .6, .65, "cloth")
        box(0, 1.06, -14, 4, 2, .7, "trim", front="locker")
    return hits


def build(kind, nx, nz, h, color, title):
    base = "west_ox_fob_halls_" + kind
    sheet = op.Sheet(1024, 4096, ss=2, seed=110)
    pieces = paint(sheet, kind, h, color, title)
    trade.pack(sheet)
    for far in (False, True):
        oc.reset()
        name = base + ("_far" if far else "")
        png = os.path.join(HERE, "data", name + "_sheet.png")
        sheet.save(png, shrink=4 if far else 1)
        t = trade.T(sheet, far)
        hits = model(t, pieces, kind, nx * 2.93, nz * 2.93, h)
        k = t.k
        if k.inner is None:
            k.make(name, png)
        else:
            k.make(name, png, part="outside")
            k.make("inside", png, part="inside")
            print("OC_BUILD outside %d inside %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
        if not far:
            solid = bpy.data.objects.new("solid-colonly", bpy.data.meshes.new("solid"))
            bpy.context.scene.collection.objects.link(solid)
            oc_house.solid_boxes(solid, hits)
        op.export_painted(name, os.path.dirname(HERE),
                          "FOB Toadhop %s, %d x %d West Ox v4 pixels at 2.93 m. Front +Z." % (kind, nx, nz))


for kind, plan in PLAN.items():
    if os.environ.get("OC_ONLY", kind) == kind:
        build(kind, *plan)
