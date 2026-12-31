#!/usr/bin/env python3
"""Oxgate, the whole town: the water and the layout, to walaby's brief of 2026-12-22 (docs/towns/oxgate_brief.md), laid over
today's region.json. A drawing and numbers: nothing in the game reads it. x is east, z is south, metres.

    python tools/plan_oxgate_town.py            the checks (PLAN_TOWN: PASS or FAIL)
    python tools/plan_oxgate_town.py --draw     and art/map/oxgate_town.png
    --break=junction | rail | shore | park | pinch | gap | path | far | wreck | mirror | wetblock | bankroad     made faults, each must FAIL
"""
import math
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
import plan_oxgate_master as P              # noqa: E402  (the slice's river and the signed drawings hang off it)

G, W, T = P.G, P.W, P.T
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")

# ---- the water ------------------------------------------------------------------------------------------------------
# The ring river, from today's river on the east round the north and down the west: x, z and how wide the water is there. It
# goes over the highway 430 m north of row_3_1's junction, so the junction stays dry and level. From z 7400 to 8500 it is the
# course Main's bridge and the riverside park are drawn to (oxgate_slice.md).
# W3 (card R03): the ring is two lines. RING is the ring from today's river to the split and on south down the big river to the lake; RING_WEST is
# the big river's west reach, from the map's west edge (and 180 m past it, where the water runs on as the lake does) to the split, the final
# plan's own places (tools/make_oxgate_bigriver.py, RIVER_BEFORE_SPLIT). RING's indexes 15 and 18 are the tests' made faults: they stay where they are.
RING_WEST = [(-10221.6, 5453.2, 151.8), (-10192.8, 5461.6, 151.8), (-10144.8, 5475.7, 151.8), (-10096.9, 5489.8, 151.8),
             (-10048.9, 5503.9, 151.8), (-10000.9, 5518.0, 153.5), (-9953.1, 5532.6, 156.4), (-9905.2, 5546.8, 159.9), (-9856.7, 5559.1, 163.0), (-9807.7, 5569.0, 165.8), (-9758.3, 5577.0, 168.4), (-9708.6, 5582.3, 169.9), (-9658.7, 5584.1, 169.7), (-9608.7, 5582.9, 168.1), (-9558.9, 5579.0, 165.9), (-9509.3, 5572.8, 163.3), (-9460.1, 5563.8, 159.9), (-9411.2, 5553.3, 156.6),
             (-9362.5, 5542.1, 154.0), (-9314.2, 5529.0, 152.0), (-9266.0, 5515.9, 150.5), (-9217.2, 5504.8, 150.0), (-9168.2, 5494.9, 150.9), (-9118.9, 5486.8, 152.5), (-9069.0, 5483.0, 154.0), (-9019.1, 5483.7, 155.3), (-8969.3, 5488.3, 156.7), (-8920.4, 5498.6, 157.8), (-8873.4, 5515.6, 158.8), (-8828.8, 5538.1, 159.5), (-8787.5, 5566.1, 160.0), (-8772.1, 5578.9, 160.0)]
RING = [(-1500, 7440, 150), (-1625, 7060, 140), (-1800, 6640, 150), (-1905, 6350, 145), (-2030, 6030, 150), (-2330, 5700, 165), (-2760, 5420, 155),
        (-3250, 5200, 150), (-3640, 5140, 160), (-3960, 5020, 150), (-4100, 4750, 145), (-4260, 4530, 160), (-4780, 4385, 150), (-5400, 4210, 165),
        (-5940, 4170, 175), (-6450, 4315, 150), (-6830, 4520, 150), (-7080, 4750, 145), (-7370, 4985, 160), (-7720, 5090, 150), (-8050, 5215, 145),
        (-8240, 5480, 150),
        # W2 (card R02): the big river from the split to W1's end, the final plan's own places (tools/make_oxgate_bigriver.py, ARM)
        (-8772.1, 5578.9, 160.0), (-8737.3, 5614.8, 159.7), (-8707.6, 5654.9, 159.0), (-8682.8, 5698.3, 158.2), (-8664.1, 5744.6, 157.1), (-8651.6, 5793.0, 155.7), (-8643.9, 5842.4, 154.4), (-8640.7, 5892.3, 153.2), (-8642.6, 5942.2, 151.9), (-8647.6, 5992.0, 151.1), (-8653.8, 6041.6, 151.2), (-8662.7, 6090.8, 152.3), (-8672.4, 6139.8, 154.2), (-8680.7, 6189.1, 156.6), (-8688.2, 6238.5, 160.1), (-8694.3, 6288.2, 164.0), (-8697.0, 6338.1, 167.0), (-8695.5, 6388.0, 168.9), (-8690.7, 6437.8, 170.1), (-8682.0, 6487.0, 170.1), (-8668.6, 6535.1, 168.5), (-8650.9, 6581.9, 165.5), (-8630.4, 6627.5, 162.1),
        # W1 (card R01): the big river's first bend north of the park, the final plan's own places (tools/make_oxgate_bigriver.py, ARM; tools/make_oxgate_river.py's gorge starts at (-8300, 7600))
        (-8607.7, 6672.0, 159.2), (-8502.3, 6842.0, 153.6), (-8404.2, 7016.1, 165.1), (-8336.1, 7203.8, 169.3), (-8305.9, 7401.2, 151.3), (-8300.0, 7600.0, 144.0),
        (-8300, 7950, 144), (-8300, 8150, 144),
        # south of the park, line B (walaby, 2026-12-23; the gorge is dug to it: tools/make_oxgate_river.py, LINE_B)
        (-8300, 8330, 145), (-8325, 8472, 148), (-8389, 8615, 158), (-8452, 8757, 172), (-8478, 8900, 182), (-8454, 9044, 176), (-8390, 9188, 164),
        (-8310, 9332, 152), (-8245, 9476, 144), (-8220, 9620, 144), (-8222, 9850, 166), (-8240, 10120, 190)]
if BREAK == "junction":                     # the bend put back over the highway's junction, as the sketch has it
    RING[15] = (-6450, 4700, 150)
if BREAK == "pinch":
    RING[18] = (-7370, 4985, 30)
if BREAK == "gap":                          # the ring stops short of the open water
    RING = RING[:-3]
# The open water's shore, from the map's west edge to today's river. South and east of it is water.
SHORE = [(-10400, 10040), (-9700, 10065), (-9150, 10020), (-8700, 10060), (-7950, 10055), (-7300, 10090), (-6700, 10060), (-6150, 10110), (-5600, 10040),
         (-4900, 10095), (-4300, 10010), (-3820, 9980), (-3400, 9890), (-2980, 9690), (-2790, 9250), (-2600, 8860), (-2290, 8560), (-2080, 8110), (-1790, 7830), (-1560, 7560)]
if BREAK == "shore":
    SHORE[4:7] = [(-7950, 9880), (-7300, 9880), (-6700, 10060)]
SOUTH = SHORE + [(-1530, 7560), (-1560, 7800), (-1650, 8300), (-1800, 9200), (-1890, 9700), (-2000, 10400), (-2000, 10800), (-10400, 10800)]
MAIN = [[p[0], p[1]] for r in G.MAP["rivers"] if r["name"] == "main" for p in r["run"]]
MAIN_WIDE = next(r["width"] for r in G.MAP["rivers"] if r["name"] == "main")


def smooth(line, step=40.0):
    """A curve through the points (Catmull-Rom), carrying any third number along."""
    out = []
    q = [line[0]] + list(line) + [line[-1]]
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(1, int(math.dist(b[:2], c[:2]) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in range(len(b))))
    return out + [tuple(line[-1])]


RIVER = smooth(RING)
RIVER_WEST = smooth(RING_WEST)
SEA = smooth(SHORE) + SOUTH[len(SHORE):]


def to_line(p, line, wide=None):
    """Metres from p to a line's edge (its middle, if it has no width)."""
    best = 1e9
    for a, b in zip(line, line[1:]):
        if min(abs(a[0] - p[0]), abs(a[1] - p[1])) - 250 > best:
            continue
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1.0)))
        w = (a[2] + (b[2] - a[2]) * t if len(a) > 2 else (wide or 0.0)) / 2
        best = min(best, math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz) - w)
    return best


def inside(p, poly):
    hit = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            hit = not hit
    return hit


SEEN = {}


def bank(p):
    """Metres from p to the nearest new water, 0 or less in it. (Today's river is in the map's own heights.)"""
    k = (round(p[0]), round(p[1]))
    if k not in SEEN:
        d = to_line(p, SEA[:-8] if p[1] < 9500 and p[0] > -3500 else SEA)
        SEEN[k] = min(to_line(p, RIVER), to_line(p, RIVER_WEST), -d if inside(p, SEA) else d)
    return SEEN[k]


def any_bank(p):
    return min(bank(p), to_line(p, MAIN, MAIN_WIDE))


class Ground(G.Ground):
    """The game's own 100 m land with this water cut in: straight down from the land beside it, as the gorge is."""
    def shaped(self, i, j):
        h, p = self.old(i, j), ((i - .5) * 100.0, (j - .5) * 100.0)
        return min(h, G.M.RIVER_BED) if bank(p) <= G.MARGIN else h


# ---- the places -----------------------------------------------------------------------------------------------------
# (name, kind, polygon or box). What is signed is drawn from its own drawing. The parks and schools of draft 6 stood in
# mirrored pairs either side of Main; they do not now.
def box(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


PLACES = [
    ("Truck stop", "works", box(-6400, 5130, -6090, 5430)), ("Lumber and storage yards", "works", box(-6790, 5370, -6500, 5640)),
    ("Grain elevator", "farm", box(-6390, 6090, -6150, 6320)), ("Second shopping corner", "retail", box(-7190, 6410, -7060, 6540)),
    ("Rail yards", "works", box(-7050, 7150, -6550, 7440)), ("Coke works site", "dark", box(-7440, 8359, -7259, 8641)),
    ("City park and pond", "park", [(-4800, 7420), (-4560, 7385), (-4370, 7450), (-4395, 7690), (-4480, 7790), (-4790, 7770)]),
    ("Cemetery", "park", [(-4260, 8110), (-3990, 8085), (-3800, 8150), (-3830, 8350), (-4070, 8395), (-4240, 8330)]),
    ("Second college", "civic", box(-3150, 7620, -2600, 7900)),
    ("Fairgrounds", "farm", [(-6370, 9640), (-5780, 9615), (-5640, 9720), (-5670, 9930), (-6020, 9965), (-6350, 9945)]),
    ("The dump", "dark", box(-8740, 9240, -8550, 9410)), ("West bank village", "homes", [(-9150, 7760), (-8800, 7700), (-8500, 7800), (-8490, 8160), (-8760, 8260), (-9080, 8160)]),
    ("Mill Park", "park", box(-7330, 6190, -7170, 6320)), ("Mill School", "civic", box(-7150, 6200, -7060, 6320)),
    ("North field", "park", box(-7620, 5780, -7480, 5900)), ("North School", "civic", box(-7470, 5790, -7370, 5900)),
    ("Elevator Park", "park", box(-5560, 6060, -5380, 6200)), ("East School", "civic", box(-5250, 6870, -5100, 7010)), ("East ballfield", "park", box(-5450, 6860, -5270, 7030)),
    ("Orchard Park", "park", box(-4150, 6720, -3990, 6860)), ("Pond School", "civic", box(-4350, 7480, -4230, 7600)),
    ("South ballfield", "park", box(-5080, 8780, -4890, 8940)), ("South-east School", "civic", box(-4830, 8800, -4690, 8930)),
    ("Cemetery Lane green", "park", box(-3790, 8690, -3690, 8770)), ("Shore Park", "park", [(-4600, 9760), (-4310, 9730), (-4040, 9700), (-4090, 9860), (-4330, 9930), (-4590, 9950)]),
    ("Viaduct Park", "park", box(-7060, 8890, -6900, 9030)), ("South School", "civic", box(-6880, 8890, -6780, 9030)),
    ("The theme park nobody built", "dark", [(-3870, 2160), (-3430, 2120), (-3070, 2185), (-3045, 2530), (-3220, 2720), (-3590, 2800), (-3900, 2695)]),
]
if BREAK == "park":
    PLACES[6] = ("City park and pond", "park", box(-2700, 8900, -2400, 9200))
if BREAK == "wreck":                        # the theme park laid over the railway
    PLACES[-1] = (PLACES[-1][0], "dark", [(x - 500, z + 1400) for x, z in PLACES[-1][2]])
# Home plots of half an acre and more, and the river homes over the main river: (name, polygon).
PLOTS = [("North-west plots", [(-9560, 3240), (-8900, 3190), (-8170, 3260), (-8140, 3900), (-8230, 4640), (-9050, 4660), (-9590, 4560)]),
         ("Highway plots", [(-7940, 3230), (-7200, 3200), (-6580, 3280), (-6560, 4060), (-6930, 4260), (-7230, 4540), (-7600, 4660), (-7960, 4600)]),
         ("Far bank plots", [(-9570, 5760), (-9200, 5730), (-8930, 5790), (-8930, 5990), (-8900, 6260), (-9200, 6290), (-9570, 6180)]),   # (R02: its east side drawn back from the river dug to the split, 20 m of dry land at least; R03: its north half, which the west reach now crosses, is dropped (E): the plots stand on the south bank; W3 draws the rest)
         ("Inside the bend", [(-7960, 5390), (-7650, 5290), (-7280, 5150), (-7000, 4900), (-6560, 4860), (-6540, 5290), (-6830, 5330), (-6860, 5640), (-7300, 5690), (-7960, 5600)]),
         ("North meadow plots", [(-6040, 4850), (-5600, 4830), (-4930, 4840), (-4880, 5430), (-5420, 5640), (-6010, 5560), (-6050, 5090)]),
         ("Railway plots", [(-4770, 4870), (-4330, 4880), (-4130, 5160), (-3760, 5290), (-3360, 5350), (-3330, 5760), (-3900, 5820), (-4520, 5660), (-4790, 5400)]),
         ("East bend plots", [(-3170, 5440), (-2840, 5620), (-2480, 5900), (-2200, 6140), (-2110, 6270), (-2700, 6290), (-3180, 6250)])]
RIVER_HOMES = [(-1190, 6290), (-560, 6240), (180, 6330), (240, 7700), (190, 9100), (-420, 9560), (-1180, 9480), (-1560, 9330), (-1440, 8300), (-1310, 7300)]
# The passenger railway: downtown to Port Accord. It has no land to run south on, so it is proposed to end at the glass works'
# gate, short of Viaduct Street: trains with people turn at Union Station, and the last 1.2 km across Main is the works' siding.
STATION = (-7262, 7540)
SPUR = [(-7640, 8690), (-7450, 8300), (-7358, 7950), (-7300, 7700), STATION]
PASSENGER = [STATION, (-7180, 7407), (-6600, 7050), (-6450, 6700), (-6000, 6300), (-5480, 5650), (-5080, 5180), (-4760, 4800)]
FREIGHT = P.SECOND
RAIL_BRIDGES = [("passenger", (-4381, 4484)), ("freight", (-8301, 7487))]      # each railway's own bridge over the ring
if BREAK == "freight":                      # the freight line starts on the town's side: no bridge, no way west
    FREIGHT = [(-8100, 7490)] + [q for q in P.SECOND if q[0] > -8000]
GATE = (-6060.0, 9640 - 25 * 310 / 590)     # the fairgrounds' gate for people, in its fence
# The students' path, a loop: the north side of Main from the second college to Gully's, down past the mall, the fairgrounds'
# gate, and back up the east side; and the south side of Main.
PATH = [
    ("North side of Main", [(-3150, 7780), (-3330, 7830), (-3620, 7800), (-3900, 7855), (-4250, 7840), (-4520, 7830), (-4830, 7845), (-5200, 7805), (-5560, 7850), (-5850, 7848), (-5900, 7845), (-5950, 7843.5), (-6050, 7843.5), (-6200, 7843.5), (-6300, 7843.5), (-6330, 7843.5), (-6343, 7843.5), (-6347.5, 7839), (-6347.5, 7825), (-6347.5, 7790)]),
    ("South side of Main", [(-3150, 7870), (-3290, 8010), (-3560, 8065), (-3860, 8050), (-4300, 8045), (-4640, 8090), (-5050, 8055), (-5420, 8100), (-5760, 8060), (-5850, 8050), (-5900, 8045), (-5950, 8043.5), (-6150, 8043.5), (-6347.5, 8043.5)]),
    ("Past Gully's and the mall", [(-6347.5, 7790), (-6347.5, 7850), (-6347.5, 7950), (-6347.5, 8043.5), (-6347.5, 8250), (-6347.5, 8370), (-6346, 8450), (-6341, 8540), (-6330, 8640), (-6290, 8900), (-6330, 9180), (-6240, 9430), (-6130, 9560), GATE]),
    ("Up the east side", [GATE, (-5985, 9600), (-5937, 9578), (-5926, 9550), (-5915, 9522), (-5870, 9500), (-5800, 9488), (-5350, 9440), (-4900, 9505), (-4480, 9420), (-4060, 9450), (-3780, 9330), (-3560, 9080), (-3600, 8760), (-3500, 8480), (-3560, 8240), (-3430, 8100), (-3290, 8010)]),
    ("Across the college's front", [(-3150, 7780), (-3128, 7800), (-3120, 7835), (-3132, 7858), (-3150, 7870)]),
]
if BREAK == "short":                        # Codex's: the north side stops 62 m before the college
    PATH[0] = (PATH[0][0], [(-3209, 7796)] + PATH[0][1][1:])
if BREAK == "campus":                       # the two sides of Main end 90 m apart
    PATH.pop()
if BREAK == "fence":                        # the path stops 7 m short of the fairgrounds
    PATH[2:4] = [(n, [(-6060, 9620) if q == GATE else q for q in l]) for n, l in PATH[2:4]]
if BREAK == "path":                         # it runs through the hospital
    PATH[0] = (PATH[0][0], PATH[0][1][:-6] + [(-6050, 7848), (-6240, 7730), (-6345, 7850), (-6347.5, 7790)])
if BREAK == "mirror":
    PATH[1] = (PATH[1][0], [(x, 15900 - z) for x, z in PATH[0][1]])
if BREAK == "far":
    PATH[0] = (PATH[0][0], [(x, z - (420 if x < -4000 and x > -5700 else 0)) for x, z in PATH[0][1]])
PATHS = [(n, smooth(q, 20.0)) for n, q in PATH]


def railway():
    old = W.railway_points()
    up = [p for p in old if p[1] < 4200]
    if BREAK == "rail":                     # the railway crosses beside the road's bridge
        return W.fillet([list(p) for p in PASSENGER[:-1]] + [[-4280, 4840], [-4130, 4600]] + [p for p in up if p[1] < 3900], 1500.0)
    return W.fillet([list(p) for p in PASSENGER] + up, 1500.0)


def cuts(line, other):
    return [p for _, p in W.crossings([list(q[:2]) for q in line], [list(q[:2]) for q in other])]


def bridges(g):
    """Every road over new water: (road, where, metres of water, the land's height at each bank)."""
    out = []
    for w in G.MAP["ways"]:
        run = [p[:2] for p in w["run"]]
        if w.get("closed") or not any(-9700 < p[0] < -900 and 2300 < p[1] < 10400 for p in run):
            continue
        wet, at = [], [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for a, b in zip(run, run[1:]) for n in [max(1, int(math.dist(a, b) / 5))] for k in range(n)]
        for q in at + [None]:
            if q and bank(q) < 60 and g.wet(*q):
                wet.append(q)
            elif wet and (q is None or math.dist(q, wet[-1]) > 60):
                m, L = wet[len(wet) // 2], math.dist(wet[0], wet[-1])
                d = [(b - a) / (L or 1) for a, b in zip(wet[0], wet[-1])]
                out.append((w["name"], m, L, [g.at(wet[0][0] - d[0] * 90, wet[0][1] - d[1] * 90), g.at(wet[-1][0] + d[0] * 90, wet[-1][1] + d[1] * 90)]))
                wet = []
    return out


ARM_CLOSED = "base:oxgate_arm_closed"
ARM_BLOCKS = {ARM_CLOSED, "base:oxgate_arm_walls_north", "base:oxgate_arm_walls_mid", "base:oxgate_arm_walls_south",
              "base:oxgate_arm_bridge_row_4_1", "base:oxgate_arm_bridge_col_m2_2",
              "base:oxgate_arm_bridge_row_3_1_east", "base:oxgate_arm_bridge_col_m4_2",
              "base:oxgate_arm_bridge_row_3_1_far",
              "base:oxgate_arm_bridge_col_m5_1"}
if BREAK == "wetblock":                     # a later block of the arm's, not one of these, stands in its water
    G.MAP["cells"].append({"at": [-21, 80], "block": "base:oxgate_arm_later"})
if BREAK == "bankroad":                     # a road nobody has closed ends 64 m from the water (or meets one that is closed there)
    G.MAP["ways"].append({"name": "made on purpose", "kind": "road", "lanes": 2, "run": [[-2020, 6450], [-2250, 6450]]})


def study():
    bad = []

    def ok(name, good, why):
        print("  %-50s %s  %s" % (name, "pass" if good else "FAIL", why))
        if not good:
            bad.append(name)
    g = Ground(1.0)
    moved = {k for k, h in g.moved.items() if h < G.Ground.old(*k) - 0.01}
    # (the water's own blocks stand on its bank by design: the gorge's bridge and stair, tools/make_oxgate_river.py; the
    # smaller arm's walls and the block that closes a road it cuts, tools/make_oxgate_arm.py: these and no other; its bridges, tools/make_oxgate_arm_bridges.py; the
    # daymark on its pile in the gorge's mouth, tools/make_oxgate_park.py)
    built = [(tuple(c["at"]), c["block"]) for c in G.MAP["cells"] if not c["block"].startswith("base:oxgate_gorge_") and c["block"] not in ARM_BLOCKS and c["block"] != "base:oxgate_park_daymark"]
    wet = [(at, b) for at, b in built for i, j in [at] if any((i + a, j + c) in moved for a in (0, 1) for c in (0, 1))]
    ok("no square already built is wet or lowered", not wet, "%d squares on the map" % len(built) if not wet else str(wet[:4]))
    lots = min((bank(p), d) for d, b in W.detail_buildings() for p in b["poly"])
    ok("every signed building and lot is 20 m from water", lots[0] >= 20, "1,515 of them; nearest %.0f m, %s" % lots)
    edge = lambda q: [(a[0] + (b[0] - a[0]) * k / 8, a[1] + (b[1] - a[1]) * k / 8) for a, b in zip(q, q[1:] + q[:1]) for k in range(8)]
    near = sorted((min(any_bank(p) for p in edge(q)), n) for n, _, q in PLACES)
    ok("every place is dry, 20 m from water", near[0][0] >= 20, "%d places; nearest %s, %.0f m" % (len(near), near[0][1], near[0][0]))
    near = sorted((min(any_bank(p) for p in edge(q)), n) for n, q in PLOTS + [("River homes", RIVER_HOMES)])
    ok("home plots and river homes are dry", near[0][0] >= 20, "nearest %s, %.0f m" % (near[0][1], near[0][0]))
    ok("the ring leaves today's river and reaches the south", to_line(RIVER[0], MAIN, MAIN_WIDE) <= 0 and inside(RIVER[-1], SEA), "%.1f km round" % (sum(math.dist(a[:2], b[:2]) for a, b in zip(RIVER, RIVER[1:])) / 1000))
    wide = []
    for a, b in zip(RIVER[4:-3], RIVER[5:-2]):
        L = math.dist(a[:2], b[:2])
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        side = [next((s for s in range(0, 200, 4) if not g.wet(a[0] + nx * s * k, a[1] + nz * s * k)), 200) for k in (-1, 1)]
        wide.append((sum(side), round(a[0]), round(a[1])))
    ok("a boat gets round: 40 m of water at the narrowest", min(wide)[0] >= 40, "%d m, by (%d, %d), on the game's own ground" % min(wide))
    br = bridges(g)
    r3 = [b for b in br if b[0] == "row_3_1"]
    east = cuts(next(w["run"] for w in G.MAP["ways"] if w["name"] == "row_3_1"), MAIN)
    ok("row_3_1 crosses water three times", len(r3) == 2 and len(east) == 1, "the ring at " + " and ".join("(%.0f, %.0f)" % b[1] for b in r3) + ", today's river at (%.0f, %.0f)" % tuple(east[0]))
    # (a road's end the map has closed, the arm's barriers standing on it, is no junction, if it is the only road that ends
    # there; the end is one corner of the block's square, by its turn)
    tips = [tuple(w["run"][k][:2]) for w in G.MAP["ways"] for k in (0, -1)]
    shut = {(c["at"][0] * 100 + dx, c["at"][1] * 100 + dz) for c in G.MAP["cells"] if c["block"] == ARM_CLOSED for dx, dz in [((-50, -50), (50, -50), (50, 50), (-50, 50))[c.get("turn", 0)]]}
    ends = [p for p in tips if p not in shut or tips.count(p) > 1] + [p for a in ("row_3_1", "row_4_1", "row_5_1", "row_6_1") for b in ("col_-5_1", "col_-4_2", "col_-3_2", "col_-2_2")
           for p in cuts(next(w["run"] for w in G.MAP["ways"] if w["name"] == a), next(w["run"] for w in G.MAP["ways"] if w["name"] == b))]
    j = min((bank(p), round(p[0]), round(p[1])) for p in ends if -9700 < p[0] < -1000 and 3000 < p[1] < 9700)
    ok("every road junction is dry, 100 m from water", j[0] >= 100, "nearest %.0f m, (%d, %d); the highway's with row_3_1 is %.0f m off" % (*j, bank((-6450, 4750))))
    line, radii = railway()
    over = cuts(line, RIVER)
    apart = min((math.dist(p, b[1]), b[0]) for p in over for b in br) if over else (0, "none")
    ok("the passenger railway has a bridge of its own", len(over) == 1 and apart[0] >= 300 and not cuts(line, MAIN), "over the ring at " + ", ".join("(%.0f, %.0f)" % tuple(p) for p in over) + ", %.0f m from the nearest road's, %s" % apart)
    rail = [("passenger", p) for p in over] + [("freight", p) for p in cuts(FREIGHT, RIVER)]
    odd = [q for q in rail if not any(q[0] == n and math.dist(q[1], c) < 5 for n, c in RAIL_BRIDGES)] + [q for q in RAIL_BRIDGES if not any(q[0] == n and math.dist(q[1], c) < 5 for n, c in rail)]
    fx, fz = RAIL_BRIDGES[1][1]
    banks = [next((g.at(fx + k * d, fz + k * d * .133) for d in range(40, 300, 5) if g.at(fx + k * d, fz + k * d * .133) > 20), 0) for k in (-1, 1)]
    ok("each railway crosses the ring on a listed bridge", not odd and min(banks) - W.DEPTH >= W.CLEAR_WEND and min(math.dist((fx, fz), b[1]) for b in br) > 300, "the freight's at (%d, %d), %.0f m from the nearest road's, %.0f m of room for a boat" % (fx, fz, min(math.dist((fx, fz), b[1]) for b in br), min(banks) - W.DEPTH) if not odd else "not on the list, or listed and not there: " + str(odd[:3]))
    G.LINES[1] = ("the ring", G.samples([list(p[:2]) for p in RING]), 150.0, 9.0)
    cut, long, level, _ = P.profile(g, line)
    ok("its track lies on the land at 1 in 100", cut <= 5, "%.1f km, cut or lifted %.2f m at most; level crossings at %s" % (long / 1000, cut, ", ".join("%s (%.0f, %.0f)" % (n, *p) for _, n, p in level)))
    ok("its curves", min(radii)[0] >= 300, "tightest %d m, by (%.0f, %.0f)" % (min(radii)[0], *min(radii)[1]))
    ok("the works' siding stops short of Viaduct Street", max(p[1] for p in SPUR) < 8720, "%.0f m short" % (8750 - max(p[1] for p in SPUR)))
    park = PLACES[-1][2]
    lines = [w["run"] for w in G.MAP["ways"]] + [line, RIVER, RIVER_WEST, MAIN]
    hit = [k for k, r in enumerate(lines) if cuts(r, park + park[:1]) or inside(r[len(r) // 2], park)] + [b for at, b in built if inside((at[0] * 100, at[1] * 100), park)]
    gap = min(math.dist(p, q) for p in edge(park) for q in line)
    ok("the theme park stands clear of road, rail and block", not hit and gap > 60, "the railway passes %.0f m from its fence" % gap)
    shapes = [(d, b) for d, b in W.detail_buildings() if d in ("crossroads", "university") and b.get("use") != "parking"]
    clash = []
    for n, q in PATHS:
        for a, b in zip(q, q[1:]):
            for d, s in shapes:
                if abs(s["poly"][0][0] - a[0]) < 200 and abs(s["poly"][0][1] - a[1]) < 200 and min(W.D.seg_dist(a, b, c, e) for c, e in zip(s["poly"], s["poly"][1:] + s["poly"][:1])) < 3.0:
                    clash.append((s.get("label"), round(a[0]), round(a[1])))
        clash += [(m, round(p[0]), round(p[1])) for p in q[2:-2] for m, _, s in PLACES if m not in ("Second college", "Fairgrounds") and inside(p, s)]
    ok("the students' path meets no building", not clash, "%.1f km, both sides of Main and the loop" % (sum(math.dist(a, b) for _, q in PATHS for a, b in zip(q, q[1:])) / 1000) if not clash else str(sorted(set(clash))[:5]))
    off = [max(abs(p[1] - 7950) for p in q if -5900 < p[0] < -3400) for _, q in PATHS[:2]]
    ok("it is never far off Main", max(off) <= 170, "%.0f m on the north side, %.0f m on the south" % tuple(off))
    side = [[next(p[1] for p in q if abs(p[0] - x) < 15) - 7950 for x in range(-5800, -3500, 100)] for _, q in PATHS[:2]]
    same = sum(abs(a + b) < 12 for a, b in zip(*side)) / len(side[0])
    ok("its two sides are not mirrored", same < 0.5, "within 12 m of a mirror image for %.0f%% of the way" % (100 * same))
    far = lambda q, k: min(W.D.seg_dist(q, q, a, b) for a, b in zip(PATHS[k][1], PATHS[k][1][1:]))
    ends = [(PATHS[k][0], q, min(far(q, m) for m in range(len(PATHS)) if m != k)) for k in range(len(PATHS)) for q in (PATHS[k][1][0], PATHS[k][1][-1])]
    fence = lambda name: [(a, b) for n, _, q in PLACES if n == name for a, b in zip(q, q[1:] + q[:1])]
    want = [("the fairgrounds' fence", fence("Fairgrounds")), ("the college", fence("Second college")), ("Gully's", [((-6347.5, 7790), (-6347.5, 7850))])]
    touch = [[k for k in range(len(PATHS)) if min(W.D.seg_dist(c, d, a, b) for c, d in zip(PATHS[k][1], PATHS[k][1][1:]) for a, b in q) < 1] for _, q in want]
    lost = [n for (n, _), t in zip(want, touch) if not t]
    meets = {(k, m) for k in range(len(PATHS)) for m in range(len(PATHS)) if k != m and min(far(PATHS[k][1][0], m), far(PATHS[k][1][-1], m)) < 1}
    for shut in [None] + list(range(len(PATHS))):       # with any one stretch shut, one walk still takes in all three
        seen = {next(k for k in range(len(PATHS)) if k != shut)}
        while True:
            more = {b for a, b in meets | {(b, a) for a, b in meets} if a in seen and b != shut} - seen
            if not more:
                break
            seen |= more
        lost += ["%s, with %s shut" % (n, PATHS[shut][0] if shut is not None else "nothing") for (n, _), t in zip(want, touch) if not set(t) & seen]
        lost += ["%s, on its own" % PATHS[k][0] for k in range(len(PATHS)) if k not in seen and k != shut and shut is None]
    loose = max(ends, key=lambda e: e[2])
    ok("it joins up all the way round, and at both ends", loose[2] < 1 and not lost, "%d stretches; the college, Gully's and the fairgrounds' gate are joined with any one shut" % len(PATHS) if not lost and loose[2] < 1 else "%s ends %.0f m from any other; %s" % (loose[0], loose[2], "; ".join(lost[:3])))
    names = [(w["name"], w["run"]) for w in G.MAP["ways"]]
    cross = [(n, m, p) for n, q in PATHS for m, r in names for p in cuts(q, r)]
    cross = sorted({(m, round(p[0]), round(p[1])) for _, m, p in cross})
    print("  protected crossings on today's roads: " + "; ".join("%s at (%d, %d)" % c for c in cross))
    hosp = G.HOSPITAL_AT
    edges, spans = {}, []
    key = lambda p: (round(p[0] / 5), round(p[1] / 5))
    for w in G.MAP["ways"]:
        if w.get("closed"):
            continue
        for a, b in zip(w["run"], w["run"][1:]):
            tag = next((k for k, s in enumerate(br) if s[0] == w["name"] and math.dist(s[1], ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) < s[2] / 2 + math.dist(a[:2], b[:2]) / 2 + 5), None)
            for p, q in ((a, b), (b, a)):
                edges.setdefault(key(p), []).append((key(q), math.dist(a[:2], b[:2]), tag))
    town = {"downtown": (-8050, 7950), "the flats": (-8050, 9550), "the north side": (-8050, 6350), "the east side": (-4850, 7950), "the south side": (-6450, 9550), "the far bank": (-9650, 7950), "the east plots": (-3250, 6350)}
    best, worst = G.reach(edges, hosp), (0.0, "", "")
    lost = []
    for k in range(len(br)):
        r = G.reach(edges, hosp, (k,))
        for n, p in town.items():
            if key(p) not in r:
                lost.append((br[k][0], n))
            else:
                worst = max(worst, (r[key(p)] - best[key(p)], br[k][0], n))
    ok("the hospital is reached with any one bridge shut", not lost, "%d new road bridges; the longest way round is %.1f km more, %s shut, from %s" % (len(br), worst[0] / 1000, worst[1], worst[2]) if not lost else str(lost[:4]))
    for n, p, L, h in br:
        print("    bridge: %-9s at (%.0f, %.0f), %.0f m of water, the land %.0f and %.0f m over it" % (n, *p, L, *h))
    low = min((sum(h) / 2, n) for n, _, _, h in br)      # the deck runs straight from bank to bank: a boat goes under its middle
    ok("a boat fits under every new bridge", low[0] - 1.6 >= 7.5, "the lowest is %s, %.0f m over the water in the middle" % (low[1], low[0]))
    return bad, g, line, br


# ---- the picture ----------------------------------------------------------------------------------------------------
def draw(g, line, br):
    from PIL import Image, ImageDraw, ImageFont
    S, K = 2, 0.155
    X0, Z0, X1, Z1 = -9900, 1500, 900, 10400
    MW, H, TOP = int((X1 - X0) * K), int((Z1 - Z0) * K), 84
    im = Image.new("RGB", (MW * S, (H + TOP) * S), (250, 248, 242))
    d = ImageDraw.Draw(im)
    font = lambda n, b=False: ImageFont.truetype("segoeuib.ttf" if b else "segoeui.ttf", n * S)
    Q = lambda p: ((p[0] - X0) * K * S, (TOP + (p[1] - Z0) * K) * S)
    LAND, BANK, WATER, HOUSE, ROAD, TRACK = (228, 226, 206), (176, 158, 116), (92, 156, 212), (246, 218, 160), (122, 116, 106), (48, 42, 40)
    KIND = {"civic": (150, 104, 176), "retail": (214, 116, 72), "farm": (196, 150, 84), "works": (164, 148, 128), "dark": (168, 156, 170), "park": (120, 176, 104), "homes": (240, 196, 112)}
    d.rectangle([0, TOP * S, MW * S, (TOP + H) * S], fill=LAND)
    def band(pts, extra, c):
        for a, b in zip(pts, pts[1:]):
            for p in (a, b):
                k = ((p[2] if len(p) > 2 else MAIN_WIDE) + extra) * K * S / 2
                x, y = Q(p)
                d.ellipse([x - k, y - k, x + k, y + k], fill=c)
            d.line([Q(a), Q(b)], fill=c, width=int(((a[2] if len(a) > 2 else MAIN_WIDE) + extra) * K * S))
    body = [(-8030, 5640), (-7300, 5720), (-6860, 5670), (-6540, 5690), (-6100, 5600), (-5430, 5680), (-4860, 5480), (-4500, 5700), (-3900, 5860), (-3330, 5800), (-3270, 6500), (-3340, 7400), (-3290, 8200), (-3420, 9000),
            (-3700, 9500), (-4200, 9660), (-4900, 9900), (-5600, 9880), (-6600, 9950), (-7400, 9930), (-8030, 9940)]
    d.polygon([Q(p) for p in body], fill=HOUSE)
    for _, q in PLOTS + [("", RIVER_HOMES)]:
        d.polygon([Q(p) for p in smooth(q + q[:1])], fill=(236, 226, 120))
    d.line([Q(p) for p in SEA[:len(SEA) - 8]], fill=BANK, width=int(90 * K * S))
    band(RIVER, 90, BANK)
    band(RIVER_WEST, 90, BANK)
    d.polygon([Q(p) for p in SEA], fill=WATER)
    band(RIVER, 0, WATER)
    band(RIVER_WEST, 0, WATER)
    band([p for p in MAIN if p[1] > 1000], 60, WATER)
    d.rectangle([*Q(P.PARK[:2]), *Q(P.PARK[2:])], fill=KIND["park"])
    for n, k, q in PLACES:
        d.polygon([Q(p) for p in q], fill=KIND[k])
    use = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in T.USE_COLOUR.items()}
    for w in G.MAP["ways"]:
        d.line([Q(p) for p in w["run"]], fill=ROAD, width=int({"motorway": 5, "main_street": 2}.get(w["kind"], 4 if w["name"] in ("col_-4_2", "row_5_1") else 2.5) * S))
    d.line([Q((-8050, 8750)), Q((-6450, 8750))], fill=ROAD, width=3 * S)
    d.line([Q((-3250, 7950)), Q((-3000, 7950))], fill=ROAD, width=4 * S)
    for _, b in W.detail_buildings():
        d.polygon([Q(p) for p in b["poly"]], fill=use.get(b["use"], (176, 120, 84)))
    for run, wide in ((FREIGHT, 2), (SPUR, 2), (line, 4)):
        d.line([Q(p) for p in run], fill=TRACK, width=wide * S, joint="curve")
    for _, p in RAIL_BRIDGES:
        x, y = Q(p)
        d.rectangle([x - 5 * S, y - 5 * S, x + 5 * S, y + 5 * S], fill=(255, 255, 255), outline=TRACK, width=2 * S)
    for _, q in PATHS:
        d.line([Q(p) for p in q], fill=(20, 110, 90), width=4 * S, joint="curve")
    x, y = Q(STATION)
    d.rectangle([x - 6 * S, y - 6 * S, x + 6 * S, y + 6 * S], fill=(255, 255, 255), outline=TRACK, width=2 * S)
    for c in G.MAP["cells"]:
        i, j = c["at"]
        if X0 < i * 100 < X1 and Z0 < j * 100 < Z1:
            d.rectangle([*Q((i * 100 - 50, j * 100 - 50)), *Q((i * 100 + 50, j * 100 + 50))], outline=(200, 30, 60), width=S)
    def say(p, words, n=17, bold=True, c=(38, 38, 36), anchor="mm"):
        d.multiline_text(Q(p), words, c, font(n, bold), anchor=anchor, align="center", spacing=0, stroke_width=2 * S, stroke_fill=(255, 255, 255))
    for n, q in PLOTS:
        say((sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)), n, 15)
    for p, words in (((-7690, 8110), "Downtown"), ((-7690, 7260), "Cereal\nworks"), ((-7780, 9330), "River flats"), ((-7000, 7690), "University"), ((-6850, 6750), "Old village"), ((-7500, 6480), "North side"),
                     ((-6750, 9330), "South side"), ((-4900, 6500), "East side"), ((-6150, 8240), "Mall"), ((-6170, 7640), "Hospital"), ((-6000, 9790), "Fairgrounds"), ((-4590, 7590), "City park"), ((-4030, 8240), "Cemetery"),
                     ((-2870, 7750), "Second\ncollege"), ((-6250, 5280), "Truck stop"), ((-6270, 6200), "Grain elevator"), ((-3480, 2430), "The theme park\nnobody built"), ((-600, 7900), "River homes"), ((-8820, 7980), "West bank\nvillage"), ((-8640, 9470), "Dump"), ((-6800, 7290), "Rail yards")):
        say(p, words, 16)
    BLUE = (18, 74, 128)
    for p, words, a in (((-5650, 3990), "The ring river", "mm"), ((-5200, 10250), "Open water", "mm"), ((-1000, 5550), "The river,\nrunning north", "lm")):
        say(p, words, 20, True, BLUE, a)
    for p, words, a in (((-820, 4640), "The newer bridge", "lm"), ((-6380, 3500), "The highway", "lm"), ((-3880, 3700), "Passenger railway\nto Port Accord", "rm"), ((-9870, 7170), "Freight railway", "lm"), ((-9850, 7880), "Main Street road", "lm"), ((420, 3900), "Motorway", "rm"), ((-5350, 7760), "Students' path", "mm")):
        say(p, words, 14, False, (20, 90, 74) if "Stud" in words else (38, 38, 36), a)
    for _, p, _, _ in br:
        x, y = Q(p)
        d.ellipse([x - 5 * S, y - 5 * S, x + 5 * S, y + 5 * S], fill=(255, 255, 255), outline=(24, 24, 24), width=2 * S)
    d.rectangle([0, 0, MW * S, TOP * S], fill=(250, 248, 242))
    d.text((20 * S, 6 * S), "Oxgate, the whole town: the water and the layout", (38, 38, 36), font(32, True))
    d.text((20 * S, 48 * S), "North is up. Red squares are already in the game. White dots are new road bridges, white squares the railways' and the station. A drawing: nothing here is dug.", (98, 97, 90), font(18))
    d.line([Q((-9750, 10260)), Q((-8750, 10260))], fill=(24, 24, 24), width=3 * S)
    say((-9250, 10170), "1 km", 15)
    im.resize((MW, H + TOP), Image.LANCZOS).save(os.path.join(ROOT, "art", "map", "oxgate_town.png"), optimize=True)
    print("  drawn: art/map/oxgate_town.png, %d by %d" % (MW, H + TOP))


if __name__ == "__main__":
    faults, ground, track, spans = study()
    if "--draw" in sys.argv:
        draw(ground, track, spans)
    print("PLAN_TOWN: PASS" if not faults else "PLAN_TOWN: FAIL (%s)" % "; ".join(faults))
    sys.exit(1 if faults else 0)
