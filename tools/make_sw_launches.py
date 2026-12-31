#!/usr/bin/env python3
"""The outer south-west's two public boat launches on the South Wend (the river "main"): docs/towns/sw_spec.md 2.3,
docs/towns/sw_launches.md.

    python3 tools/make_sw_launches.py              writes mods/base/blocks/sw_l_*.tscn, then checks: SW_LAUNCHES: PASS or FAIL
    python3 tools/make_sw_launches.py --check      the checks only, nothing written
    python3 tools/make_sw_launches.py --break=overlap | words | outside | shift    made faults: each must FAIL

The banks here already slope 3 to 6 degrees into the water, so nothing is cut: the ramp is thin slabs on the land's
own slope, the dock is a float held at the water's height beside it, and a motorboat lies off its end.
tools/make_region.py lists the squares (cells()).
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sw_common as C                                       # noqa: E402

BOX = (-17, 37, -10, 76)
LAND = (0.373, 0.431, 0.282)
TIMBER = (0.55, 0.43, 0.30)
GROOVE = (0.52, 0.51, 0.47)
WATER = 0.0                                                 # the river's surface (the map's water_level)
DECK = 0.3                                                  # a dock's deck over the water
# The launch's numbers, in block metres (the river lies to +x). lot: (x0, z0, x1, z1); ramp: (x0, x1, z); dock: (x0, x1, z).
LAUNCHES = [
    {"at": (-11, 38), "title": "South Wend Boat Launch, North", "lot": (-37, -18, -8, 8), "ramp": (-8, 30, 14),
     "dock": (-4, 22, 20), "boat": (28, 22), "sign": (-36, 12), "trees": (-37, -37, 0, -24)},
    {"at": (-16, 75), "title": "South Wend Boat Launch, South", "lot": (-39, -18, -18, 16), "ramp": (-18, 8, 0),
     "dock": (-11, 13, 6), "boat": (19, 8), "sign": (-37, 20), "trees": (-39, -37, -20, -24)},
]


def land_of():
    """The land's height at (x, z) from the map's heights (core/city.gd _land_of, without its rolling: open ground
    beside water). Read against the game at both launches: within 5 cm."""
    with open(C.MAP, encoding="utf-8") as f:
        h = json.load(f)["heights"]
    with open(os.path.join(C.ROOT, "core", "city.gd"), encoding="utf-8") as f:
        src = f.read()
    with open(os.path.join(C.ROOT, "core", "square.gd"), encoding="utf-8") as f:
        src += f.read()
    road = float(re.search(r"const ROAD_HALF\s*:?=\s*([\d.]+)", src).group(1))
    q = float(re.search(r"const RAMP_EASE\s*:?=\s*([\d.]+)", src).group(1))
    (i0, j0), rows = h["origin"], h["rows"]

    def ramp(s):
        t = max(0.0, min(1.0, (s + 50 - road) / (100 - 2 * road)))
        if t < q:
            return t * t / (2 * q * (1 - q))
        if t > 1 - q:
            return 1 - (1 - t) ** 2 / (2 * q * (1 - q))
        return (t - q * 0.5) / (1 - q)

    def land(x, z):
        i, j = math.floor(x / 100 + 0.5), math.floor(z / 100 + 0.5)
        ru, rv = ramp(x - i * 100), ramp(z - j * 100)
        a, b = rows[j - j0], rows[j + 1 - j0]
        north = a[i - i0] + (a[i + 1 - i0] - a[i - i0]) * ru
        south = b[i - i0] + (b[i + 1 - i0] - b[i - i0]) * ru
        return north + (south - north) * rv
    return land


LAND_AT = None


def under(L, x, z):
    global LAND_AT
    LAND_AT = LAND_AT or land_of()           # (read when first asked: tools/make_region.py only wants cells())
    return LAND_AT(L["at"][0] * 100 + x, L["at"][1] * 100 + z)


def launches():
    out = [dict(L) for L in LAUNCHES]
    if "--break=shift" in sys.argv:                         # the north launch drawn 30 m up the bank
        for k in ("lot", "ramp", "dock", "boat"):
            v = list(out[0][k])
            for n in ((0, 2) if k == "lot" else (0, 1) if k in ("ramp", "dock") else (0,)):
                v[n] -= 30
            out[0][k] = tuple(v)
    return out


def build():
    out = []
    for L in launches():
        q = C.Square("sw_l", L["at"][0], L["at"][1], L["title"], LAND)
        q.more = {"roads": False, "pavement_ring": False}
        out.append(q)
        x0, z0, x1, z1 = L["lot"]
        q.rect("Lot", x0, z0, x1, z1, C.GRAVEL)
        a, b, z = L["ramp"]
        q.rect("Apron", x1 - 4, min(z0, z - 5), x1, max(z1, z + 5), C.GRAVEL)
        # thin concrete slabs lying on the bank's own slope (not paint: the beach's sand draws over paint). They have no
        # shape: a car drives on the land under them.
        for n, x in enumerate(range(a, b, 2)):
            fall = math.degrees(math.atan((under(L, x, z) - under(L, x + 2, z)) / 2))
            q.box("Ramp_%d" % n, x + 1, 0.0, z, (8.0, 0.14, 2.04), C.CONCRETE if n % 2 else GROOVE, yaw=90, pitch=round(fall, 2),
                  solid=False)
        d0, d1, dz = L["dock"]
        for n, x in enumerate(range(d0, d1, 4)):
            w = min(4, d1 - x)
            q.box("Dock_%d" % n, x + w / 2, WATER + DECK - 0.15 - under(L, x + w / 2, dz), dz, (w, 0.3, 2.4), TIMBER)
        for n, x in enumerate((d0 + 1, (d0 + d1) / 2, d1 - 0.5)):
            bed = under(L, x, dz + 1.4)
            tall = WATER + 0.9 - bed
            q.box("Pile_%d" % n, x, tall / 2, dz + 1.4, (0.3, tall, 0.3), C.STEEL)
        bx, bz = L["boat"]
        q.thing("base:motorboat", bx, bz, yaw=90, y=WATER + 0.3 - under(L, bx, bz), asleep=True)
        sx, sz = L["sign"]
        q.box("Post_1", sx, 1.2, sz, (0.18, 2.4, 0.18), C.STEEL)
        q.box("Board_1", sx, 2.6, sz, (0.1, 0.9, 3.4), (0.13, 0.30, 0.42), solid=False)
        q.label("Name", sx - 0.08, 2.6 + 0.02, sz, "PUBLIC BOAT LAUNCH", yaw=-90, size=0.55)
        q.thing("base:trash_can", x0 + 3, z0 + 3)
        q.thing("base:pickup", x0 + 9, z0 + 6, yaw=90, colour=(0.24, 0.34, 0.45))
        tx0, tz0, tx1, tz1 = L["trees"]
        q.trees(7, tx0, tz0, tx1, tz1, 500 + len(out))
        q.about = "A county launch on the South Wend: gravel lot, concrete ramp, float."
    return out


def extra(ok):
    for L in launches():
        n = L["title"].split(", ")[1]
        x0, z0, x1, z1 = L["lot"]
        low = min(under(L, x, z) for x in (x0, x1) for z in (z0, z1))
        ok("%s: the lot is dry" % n, low > WATER + 0.3, "lowest corner %.2f m" % low)
        a, b, z = L["ramp"]
        ok("%s: the ramp runs from dry land into water" % n, under(L, a, z) > WATER + 0.3 and under(L, b, z) < WATER - 1.0,
           "top %.2f, toe %.2f" % (under(L, a, z), under(L, b, z)))
        steps = [(under(L, x, z) - under(L, x + 2, z)) / 2 for x in range(a, b - 1, 2)]
        ok("%s: a car can climb the ramp" % n, max(steps) < math.tan(math.radians(8)), "%.1f degrees" % math.degrees(math.atan(max(steps))))
        d0, d1, dz = L["dock"]
        step = WATER + DECK - under(L, d0, dz)
        ok("%s: a person steps onto the dock" % n, -0.2 < step <= 0.3, "%.2f m up" % step)
        bx, bz = L["boat"]
        deep = WATER - under(L, bx, bz)
        ok("%s: the boat floats" % n, deep > 1.2 and math.hypot(bx, bz) <= 42, "%.2f m deep, %.1f m out" % (deep, math.hypot(bx, bz)))
        bed = min(under(L, x, bz) for x in range(bx, bx + 200, 10))
        ok("%s: the channel is 4 m deep" % n, bed <= WATER - 3.99, "%.2f" % bed)


def cells():
    """The map's cells for the two launches (tools/make_region.py)."""
    return [{"at": list(L["at"]), "block": "base:sw_l_%d_%d" % (-L["at"][0], L["at"][1])} for L in LAUNCHES]


if __name__ == "__main__":
    sys.exit(C.run("SW_LAUNCHES", "tools/make_sw_launches.py", build(), BOX, [], extra))
