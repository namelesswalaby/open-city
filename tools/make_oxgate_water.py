#!/usr/bin/env python3
"""Oxgate's open water, pieces 1 to 3: from the shore's south-east corner to x -6700 (piece 1 to x -3400, piece 2 on west of it to x -4900, piece 3 on to x -6700; docs/towns/oxgate_brief.md,
section 1, "The water, first": "Open water runs along the south ... and widens into today's river at the
south-east corner"). The route is the plan's own (tools/plan_oxgate_town.py: SHORE, SOUTH, smooth()).

    python tools/make_oxgate_water.py                 checks the map as stored (OXGATE_WATER: PASS / FAIL)
    python tools/make_oxgate_water.py --break=NAME    a made fault, which must FAIL:
      made in a copy of the map, the tool left right (what a stale or damaged region.json looks like):
        reef (a strip of corners left up at the seam with the main river), wall (the map's south edge left dry),
        wet (a corner of an Oxgate square and the road's corner at the launch lowered), nocut (the earthwork gone),
        noflat (the launch's flat, the second earthwork that takes the roll out round the ramp, gone),
        noroll (the third, that takes the roll out inside the water's whole line, gone),
        seamreef (a block of corners left up across the seam at x -3400, where piece 2 joins piece 1),
        nobench (piece 3's bench of corners left out: the land stands up to 9 m higher beside its shore),
        seam2reef (the same across the seam at x -4900, where piece 3 joins piece 2),
        ridge (the land along piece 3's shore stands 25 m higher: a bank too steep to walk)
      made in the tool (the map is built from it, not read):
        dry (the bed raised over the water), ruled (the shore a straight line from place to place of the plan),
        mirror (the shore's east half the west half's twin), step (the launch stood a metre under the road),
        steep (a 20 m face: a bank nobody walks out over)

tools/make_region.py reads it: lower() sets the water's corners in the map's "heights" after the roads are laid,
and earthworks() goes into the map's "earthworks". The water is in no list of rivers or waters: the sea lies at 0
everywhere (core/city.gd), so ground below 0 is water.

The bounds of this piece (piece 2 goes on west of x -3400):
  north   the shore's south-east corner, (-1560, 7560), where the water meets today's river
  west    x -3400, at the shore's place (-3400, 9890): closed there as a slope until piece 2 opens it
  east    the main river (the map's river "main", 60 m wide): the line runs 30 m past its middle, in its own wet
          bed, and every corner west of its middle goes down, so no ground stands between the two waters
  south   the map's last row of corners, z 10450: the water runs off the map's edge

How it is made:
  1. lower(): a corner of the squares goes to the bed (BED) when the whole 200 m of ground it carries (the four
     squares that meet at it) is ground the cut of 2 has already brought to the bed. So a corner moves no ground
     near at hand; it is there for the far country, which is drawn from the corners alone (core/city.gd
     _build_far_country). From afar the water's edge stands up to 250 m inside the true shore.
  2. oxgate_water: one bare earthwork (core/earthworks.gd). Its one level cuts to the bed along the plan's
     shore, smoothed as the plan smooths it and wandering a few metres more; the land comes down to the bed over
     FACE metres inside the line (a face is measured inward), at most 27 degrees from the 17 m land: a swimmer
     walks out anywhere (mods/base/movement/on_foot.json lets one pull up 1.1 m and no more). Bare: inside the
     line nothing is planted by rule and the land does not roll.
  3. The launch: the one place a boat can start. The road ends 240 m from the shore and 17 m over it, and a
     straight ramp cut that far through level land would stand between walls 15 m high. So the water's line runs
     up to the road's corner as a draw, a narrow dry valley that widens to the shore, its sides the same walkable
     face; the ramp (10 m wide) is its floor, from the corner of row_6_1 and col_-2_2 down to 1.5 m under the
     water at the draw's mouth. The ramp's heights are the draw's own, 6 m either side of its middle line.

The check reads the map as stored and holds it to what this tool writes; only a fault made in the tool is built
from the tool.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import check_earth as E  # noqa: E402  (the land between corners, as the game makes it, and a line's inside)

IN_THE_MAP = os.environ.get("OXGATE_WATER_OFF") is None       # (set OXGATE_WATER_OFF: the map made without the lake, for prelake() below)
# The open water of piece 1, put in the map by tools/make_region.py.
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
TOOL_FAULTS = ("benchplace", "dry", "ruled", "mirror", "step", "steep", "benchtown")
CHECK_FAULTS = ("face", "face2")      # made in check 7b only: the named face gets steeper, and a second face appears
MAP_FAULTS = ("reef", "wall", "wet", "nocut", "noflat", "noroll", "seamreef", "seam2reef", "seam3reef", "seam4reef", "edgereef", "ringland", "townlow", "benchsunk", "ridge", "nobench")

NAME = "oxgate_water"
CELL = 100.0
# The lake's one named shortfall (Emmett's ruling, 2026-12-24): the face at the launch ramp's wet end, found by check 7b on every 2 m square
# and read by no section. Owner: the water helper; removed by the launch's return (item 1085's ramp, withdrawn by 1098 from the blocks).
# The check fails if this face gets steeper or a second face over the limit appears.
NAMED_FACE = (-3130.0, 9790.0)
NAMED_DEG = 31.4                  # (31.3 degrees on main, to a tenth)
NAMED_RADIUS = 8.0
BED = 0.5 if BREAK == "dry" else -4.0           # the water's bed (the map's rivers: RIVER_BED)
FACE = 20.0 if BREAK == "steep" else 66.0       # the land comes down to the bed over this, inside the line
STEEPEST = math.tan(math.radians(27.5))         # no bank steeper (the brief: about 27 degrees; a person climbs 50)
SEAM = -3400.0                                  # piece 1's west end, where piece 2 joins it (the water is open there)
SEAM2 = -4900.0                                 # piece 2's west end, where piece 3 joins it (the water is open there)
SEAM3 = -6700.0                                 # piece 3's west end, where piece 4 joins it (the water is open there)
SEAM4 = -8700.0                                 # piece 4's west end, where piece 5 joins it (the water is open there)
EDGE_X = -10050.0                               # the map's west edge: its first column of corners (heights origin i -100)
I_MIN = -100
WEST = -10230.0                                 # piece 5's west end: the line runs this far past the map's west edge (PAST_EDGE, as past the south edge), so the water runs off the map
                                                # (E: the south edge's rule, as pieces 1 to 4: no slope there, the last corners are the bed)
EDGE_Z = 10450.0                                # the map's last row of corners
PAST_EDGE = 180.0                               # the line runs this far past it: the last corners' ground, and the face
RIVER = "main"                                  # today's river
RIVER_REACH = 75.0                              # tools/make_region.py: corners this near a river's middle are its bed
PAST_MIDDLE = 30.0                              # the line's east edge: this far past the river's middle, its half width
BENCH_Y = 17.0                                  # piece 3: the land (26 m at its west end, 18 m at x -4900) stands over a bank the face of 66 m cannot
BENCH_FROM = 100.0                              # bring down to 27.5 degrees (1.5 x (land + 4) / 66 is 0.68 at 26 m), so the corners along it and out to this far
BENCH_RISE = 0.05                               # inland are set down to BENCH_Y, and rise beyond it at this much (3 degrees) to the land's own height
STEP = 20.0                                     # the shore's places are this far apart
# The plan's shore (tools/plan_oxgate_town.py SHORE), from the place before this piece (it turns the curve at the
# west end as the plan's does) to the south-east corner. The check holds these to the plan's.
PLAN_3 = [(-7300, 10090), (-6700, 10060), (-6150, 10110), (-5600, 10040), (-4900, 10095)]       # piece 3's places (and the one before, for the curve): its shore runs from (-6700, 10060) to (-4900, 10095)
PLAN_5 = [(-10400, 10040), (-9700, 10065), (-9150, 10020)]                                       # piece 5's places (the plan's first is outside the map: the shore crosses x -10230 on the curve to it)
PLAN_4 = [(-9150, 10020), (-8700, 10060), (-7950, 10055), (-7300, 10090), (-6700, 10060)]        # piece 4's places (and the one before, for the curve): its shore runs from (-8700, 10060) to (-6700, 10060)
PLAN_W = [(-5600, 10040), (-4900, 10095), (-4300, 10010)]      # piece 2's places (and the one before, for the curve): its shore runs from (-4900, 10095) to the seam
PLAN = [(-3820, 9980), (-3400, 9890), (-2980, 9690), (-2790, 9250), (-2600, 8860), (-2290, 8560), (-2080, 8110), (-1790, 7830), (-1560, 7560)]
# The launch. The road's corner, and the draw from it to the shore.
ROAD_END = (-3250.0, 9550.0)                    # where row_6_1 and col_-2_2 end, on a corner of the squares
ROADS = ["row_6_1", "col_-2_2"]
APEX = (-3250.0, 9556.0)                        # the draw's head, 6 m off the road's middle (its edge is 5 m): the field line's hedge piece past the road's end stands inside the cut, which takes it out (W8)
BEND = (-3252.0, 9668.0)                        # the draw leaves the road southward and bends to meet the shore square on
MOUTH_AT = (-3145.0, 9769.0)                    # the shore's place nearest this is the draw's mouth
MOUTH_HALF = 60.0                               # half the draw's width at its mouth
FLAT_HALF = 40.0                                # the launch's flat: this far either side of the draw's middle line,
FLAT_TO = 0.8                                   # ... from its head to this share of its length,
FLAT_FACE = 30.0                                # ... the roll coming back over this many metres outside it (no bank steeper than the roll's own),
ROLL_FACE = 24.0                                # the roll comes out over this many metres inside the water's line (the third earthwork)
FLAT_Y = 200.0                                  # ... and its level a cut so high that it moves no ground
RAMP_WIDE = 10.0
RAMP_END = -1.5                                 # the ramp stops this far under the water
RAMP_STEP = 8.0
SIDE = RAMP_WIDE / 2 + 1.0                      # the ramp's heights are the draw's this far either side of its middle: half way out over
                                                # the 2 m the game takes to bring the land back (RAMP_BLEND), so no kerb stands beside it


# ---- the line -----------------------------------------------------------------------------------------------------------
def smooth(line, step):
    """The plan's curve through its places (Catmull-Rom, tools/plan_oxgate_town.py smooth), at about `step` metres."""
    out = []
    q = [line[0]] + list(line) + [line[-1]]
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(1, int(math.dist(b, c) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out + [tuple(line[-1])]


def wander(s, length):
    """Metres the shore strays from the plan's curve at s metres along it: nothing at its two ends."""
    ends = min(1.0, s / 90.0, (length - s) / 90.0)
    return ends * (5.0 * math.sin(s / 97.0 + 0.6) + 3.0 * math.sin(s / 41.0 + 2.2) + 1.6 * math.sin(s / 17.3 + 4.0))


def shore1():
    """The shore of piece 1, west to east: [x, z] every STEP metres or so."""
    if BREAK == "ruled":
        return [list(map(float, p)) for p in PLAN[1:]]
    plan = PLAN
    if BREAK == "mirror":        # the east half is the west half turned about the middle of the line between the ends
        a, b = PLAN[1], PLAN[-1]
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ux, uz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        half = [p for p in PLAN[1:] if (p[0] - mx) * ux + (p[1] - mz) * uz < -1.0]
        twin = []
        for p in half[::-1]:
            t = (p[0] - mx) * ux + (p[1] - mz) * uz
            twin.append((p[0] - 2 * t * ux, p[1] - 2 * t * uz))
        plan = [PLAN[0]] + half + twin
    pts = [p for p in smooth(plan, STEP) if p[0] >= SEAM - 0.01]
    if BREAK == "mirror":
        return [[round(p[0], 1), round(p[1], 1)] for p in pts]
    ss = [0.0]
    for a, b in zip(pts, pts[1:]):
        ss.append(ss[-1] + math.dist(a, b))
    out = []
    for n, p in enumerate(pts):
        a, b = pts[max(0, n - 1)], pts[min(len(pts) - 1, n + 1)]
        tx, tz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        w = wander(ss[n], ss[-1])
        out.append([round(p[0] - tz * w, 1), round(p[1] + tx * w, 1)])        # (to the land's side when w is over 0)
    return out


def shore2():
    """The shore of piece 2, (-4900, 10095) to the seam, the plan's curve and a wandering of its own (nothing at its two
    ends, so it meets piece 1's shore at the seam without a kink): [x, z] every STEP metres or so, the seam's place not in it."""
    plan = PLAN_W + [PLAN[0], PLAN[1], PLAN[2]]
    pts = [p for p in smooth(plan, STEP) if SEAM2 - 0.01 <= p[0] < SEAM - 0.01] + [tuple(PLAN[1])]
    ss = [0.0]
    for a, b in zip(pts, pts[1:]):
        ss.append(ss[-1] + math.dist(a, b))
    out = []
    for n, p in enumerate(pts[:-1]):
        a, b = pts[max(0, n - 1)], pts[n + 1]
        tx, tz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        w = wander(ss[n], ss[-1])
        out.append([round(p[0] - tz * w, 1), round(p[1] + tx * w, 1)])
    return out


def shore3():
    """The shore of piece 3, (-6700, 10060) to the place before piece 2's (-4900, 10095): the plan's curve and a wandering of its own
    (nothing at its two ends, so it meets piece 2's shore at x -4900 without a kink): [x, z] every STEP metres or so, (-4900, 10095) not in it."""
    plan = PLAN_3 + [PLAN_W[2], PLAN[0]]
    pts = [p for p in smooth(plan, STEP) if SEAM3 - 0.01 <= p[0] < SEAM2 - 0.01] + [tuple(PLAN_W[1])]
    ss = [0.0]
    for a, b in zip(pts, pts[1:]):
        ss.append(ss[-1] + math.dist(a, b))
    out = []
    for n, p in enumerate(pts[:-1]):
        a, b = pts[max(0, n - 1)], pts[n + 1]
        tx, tz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        w = wander(ss[n], ss[-1])
        out.append([round(p[0] - tz * w, 1), round(p[1] + tx * w, 1)])
    return out


def shore4():
    """The shore of piece 4, (-8700, 10060) to the place before piece 3's (-6700, 10060): the plan's curve and a wandering of its own
    (nothing at its two ends, so it meets piece 3's shore at x -6700 without a kink): [x, z] every STEP metres or so, (-6700, 10060) not in it."""
    plan = PLAN_4 + PLAN_3[2:4]
    pts = [p for p in smooth(plan, STEP) if SEAM4 - 0.01 <= p[0] < SEAM3 - 0.01] + [tuple(PLAN_4[-1])]
    ss = [0.0]
    for a, b in zip(pts, pts[1:]):
        ss.append(ss[-1] + math.dist(a, b))
    out = []
    for n, p in enumerate(pts[:-1]):
        a, b = pts[max(0, n - 1)], pts[n + 1]
        tx, tz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        w = wander(ss[n], ss[-1])
        out.append([round(p[0] - tz * w, 1), round(p[1] + tx * w, 1)])
    return out


def shore5():
    """The shore of piece 5, from the line's west end (x -10230, past the map's edge) to the place before piece 4's, (-8700, 10060): the plan's
    curve and a wandering of its own (nothing at its two ends): [x, z] every STEP metres or so, (-8700, 10060) not in it."""
    plan = PLAN_5 + PLAN_4[1:3]
    pts = [p for p in smooth(plan, STEP) if WEST - 0.01 <= p[0] < SEAM4 - 0.01] + [tuple(PLAN_4[1])]
    ss = [0.0]
    for a, b in zip(pts, pts[1:]):
        ss.append(ss[-1] + math.dist(a, b))
    out = []
    for n, p in enumerate(pts[:-1]):
        a, b = pts[max(0, n - 1)], pts[n + 1]
        tx, tz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        w = wander(ss[n], ss[-1])
        out.append([round(p[0] - tz * w, 1), round(p[1] + tx * w, 1)])
    return out


def shore():
    """The shore of the water, west to east: piece 5's, piece 4's, piece 3's, piece 2's, then piece 1's."""
    if BREAK == "mirror":        # the east half is the west half turned about the middle of the line between the water's ends
        full = PLAN_5[1:-1] + PLAN_5[:-1] + PLAN_4 + PLAN_3[2:] + PLAN_W[2:] + PLAN
        a, b = full[0], full[-1]
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ux, uz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        half = [p for p in full if (p[0] - mx) * ux + (p[1] - mz) * uz < -1.0]
        twin = []
        for p in half[::-1]:
            t = (p[0] - mx) * ux + (p[1] - mz) * uz
            twin.append((p[0] - 2 * t * ux, p[1] - 2 * t * uz))
        pts = [p for p in smooth([PLAN_5[0]] + half + twin, STEP) if p[0] >= WEST - 0.01]
        return [[round(p[0], 1), round(p[1], 1)] for p in pts]
    return shore5() + shore4() + shore3() + shore2() + shore1()


def draw_line(sh):
    """The launch's draw: (the place of the shore its mouth is at, its middle line head to mouth, its west side
    mouth to head, its east side head to mouth)."""
    at = min(range(len(sh)), key=lambda n: math.dist(sh[n], MOUTH_AT))
    mouth = sh[at]
    mid, west, east = [], [], []
    n = 30
    for k in range(n + 1):
        u = k / n
        c = [(1 - u) ** 2 * APEX[i] + 2 * u * (1 - u) * BEND[i] + u * u * mouth[i] for i in (0, 1)]
        d = [2 * (1 - u) * (BEND[i] - APEX[i]) + 2 * u * (mouth[i] - BEND[i]) for i in (0, 1)]
        L = math.hypot(d[0], d[1])
        nx, nz = -d[1] / L, d[0] / L                                         # (to the west of a line running south)
        w = MOUTH_HALF * u
        ww, we = 2.5 * u * math.sin(u * 9.0 + 1.0), 2.0 * u * math.sin(u * 7.0 + 3.0)      # (the two sides stray, each its own way)
        mid.append([c[0] + nx * (ww - we) / 2, c[1] + nz * (ww - we) / 2])                 # (the floor: half way between the sides)
        if k:
            west.append([round(c[0] + nx * (w + ww), 1), round(c[1] + nz * (w + ww), 1)])
            east.append([round(c[0] - nx * (w + we), 1), round(c[1] - nz * (w + we), 1)])
    return at, mid, west[::-1], east


def middle(z, run):
    """The river's middle at z (x), from its run; past its last place, straight on."""
    pts = [p for p in run if p[1] > 7000]
    for a, b in zip(pts, pts[1:]):
        if a[1] <= z <= b[1]:
            return a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])
    a, b = pts[-2], pts[-1]
    return a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])


def water_line(run):
    """The water's closed line: (all of it, how many of its first places are the shore and the draw)."""
    sh = shore()
    at, _, west, east = draw_line(sh)
    keep_w = [p for n, p in enumerate(sh) if n < at and math.dist(p, sh[at]) > MOUTH_HALF + 12.0]
    keep_e = [p for n, p in enumerate(sh) if n > at and math.dist(p, sh[at]) > MOUTH_HALF + 12.0]
    line = keep_w + west + [list(APEX)] + east + keep_e
    n_shore = len(line)
    north = sh[-1][1]
    zs = [north] + [p[1] for p in run if north + 1.0 < p[1] < EDGE_Z - 1.0] + [EDGE_Z, EDGE_Z + PAST_EDGE]
    line += [[round(middle(z, run) + PAST_MIDDLE, 1), round(z, 1)] for z in zs]
    line.append([WEST, EDGE_Z + PAST_EDGE])
    return line, n_shore


# ---- the land -----------------------------------------------------------------------------------------------------------
class Ground(E.Land):
    """The map's land between corners, from a dictionary of corner heights."""
    def __init__(self, H):
        self.cell = CELL
        self.H = H
        self.j_max = max(k[1] for k in H)
        self.i_min = min(k[0] for k in H)

    def corner(self, i, j):
        return self.H[(max(i, self.i_min), min(j, self.j_max))]


class Line:
    """A closed line, asked many times how far inside it a place is: exact within `reach`, and `reach` beyond."""
    def __init__(self, line, reach=75.0):
        self.line = [tuple(p) for p in line]
        self.reach = reach
        self.near = {}
        for a, b in E.edges(self.line):
            for i in range(int(math.floor((min(a[0], b[0]) - reach) / CELL)), int(math.floor((max(a[0], b[0]) + reach) / CELL)) + 1):
                for j in range(int(math.floor((min(a[1], b[1]) - reach) / CELL)), int(math.floor((max(a[1], b[1]) + reach) / CELL)) + 1):
                    self.near.setdefault((i, j), []).append((a, b))

    def inside(self, p):
        return E.inside(p, self.line)

    def depth(self, p):
        near = self.near.get((int(math.floor(p[0] / CELL)), int(math.floor(p[1] / CELL))), [])
        d = min([E.seg_dist(p, a, b) for a, b in near] + [self.reach])
        return d if self.inside(p) else -d


def cut(land, line, p, face=None, bed=None):
    """The land at p with the level cut in (core/earthworks.gd, rule 2)."""
    h = land.at(p)
    t = E.smoothstep(0.0, FACE if face is None else face, line.depth(p))
    return h + (min(h, BED if bed is None else bed) - h) * t


def ramped(h, ramp, p):
    """Rule 4: the ramp's own height within half its width of its run, back to h 2 m further out."""
    half, run = ramp["width"] * 0.5, ramp["run"]
    best, at = 1e9, 0.0
    for a, b in zip(run, run[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        s = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / max(dx * dx + dz * dz, 1e-6)))
        d = math.hypot(p[0] - a[0] - dx * s, p[1] - a[1] - dz * s)
        if d < best:
            best, at = d, a[2] + (b[2] - a[2]) * s
    if best < half + 2.0:
        return h + (at - h) * (1.0 - E.smoothstep(half, half + 2.0, best))
    return h


RING_HI = (100, 104)           # the map's last corners (extent + 1): past them core/city.gd draws the far ring, quads two squares wide from even corners (the ring's 30 less the extent's lowest corner, both even)
RING_LO = (-100, -104)


def ring_height(h, x, z):
    """The height core/city.gd's far ring DRAWS at (x, z) (past the extent's last corner row): a quad two squares wide whose corners are the
    nearest corners inside the extent (clamped), two flat triangles, [0 1 2] and [0 2 3]; the ring's rise is nothing within 200 m."""
    def c(i, j):
        return h[(min(max(i, RING_LO[0]), RING_HI[0]), min(max(j, RING_LO[1]), RING_HI[1]))]
    i = int(math.floor((x / CELL + 0.5) / 2.0)) * 2
    j = int(math.floor((z / CELL + 0.5) / 2.0)) * 2
    t = [c(i, j), c(i + 2, j), c(i + 2, j + 2), c(i, j + 2)]
    u, v = (x - (i - 0.5) * CELL) / (2 * CELL), (z - (j - 0.5) * CELL) / (2 * CELL)
    if u >= v:
        return t[0] + (t[1] - t[0]) * u + (t[2] - t[1]) * v
    return t[0] + (t[2] - t[3]) * u + (t[3] - t[0]) * v


PRELAKE = os.path.join(HERE, "..", ".test", "oxgate_prelake_heights.json")


def prelake():
    """The corner heights of the map made WITHOUT the lake (tools/make_region.py with OXGATE_WATER_OFF set, into another file): what the
    town's corners were before the cut, independent of this tool's own lower(), which would leave a corner it skips as it finds it.
    Kept in .test/ with the newest time of the generators it was made from; made again when any of them is newer."""
    import glob
    import subprocess
    srcs = glob.glob(os.path.join(HERE, "make_*.py")) + [os.path.join(HERE, "..", "art", "map", "layout.json")]
    newest = max(os.path.getmtime(f) for f in srcs)
    if os.path.exists(PRELAKE) and os.path.getmtime(PRELAKE) > newest:
        raw = json.load(open(PRELAKE))
    else:
        out = PRELAKE + ".region"
        env = dict(os.environ, OXGATE_WATER_OFF="1", REGION_OUT=out)
        subprocess.run([sys.executable, os.path.join(HERE, "make_region.py")], env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        m = json.load(open(out))
        os.remove(out)
        i0, j0 = m["heights"]["origin"]
        raw = {"%d,%d" % (i0 + a, j0 + b): y for b, row in enumerate(m["heights"]["rows"]) for a, y in enumerate(row)}
        os.makedirs(os.path.dirname(PRELAKE), exist_ok=True)
        json.dump(raw, open(PRELAKE, "w"))
    return {tuple(int(v) for v in k.split(",")): y for k, y in raw.items()}


def corners(run):
    """The corners lower() sets: those whose four squares, every 25 m of them, the cut has already brought to the bed
    (inside the line by the face or more), or that lie in the main river's own bed beside it (within RIVER_REACH of its
    middle, where the map's corners are the bed already). So a corner moves no ground the cut has not: the bank is the
    cut's alone, no steeper for the corners, and the corners are there for the far country."""
    line = Line(water_line(run)[0])
    xs = [p[0] for p in line.line]
    zs = [p[1] for p in line.line]
    out = []
    for j in range(int(min(zs) // CELL), int(round(EDGE_Z / CELL + 0.5)) + 1):
        for i in range(int(min(xs) // CELL), int(max(xs) // CELL) + 2):
            x, z = (i - 0.5) * CELL, (j - 0.5) * CELL
            if z < PLAN[-1][1] or i < I_MIN or not line.inside((x, z)):
                continue
            if all(line.depth((x + dx * 0.999, z + dz * 0.999)) >= FACE or abs(x + dx - middle(min(z + dz, EDGE_Z), run)) <= RIVER_REACH
                   for dx in range(-100, 101, 25) for dz in range(-100, 101, 25)):
                out.append((i, j))
    return out


_TOWN = []


def town_corners():
    """The corners of every square the Oxgate generators place (tools/make_oxgate_*.py cells()): the bench leaves them as they are, since
    a block is laid on its four corners' heights. (E) piece 4's bench would otherwise take 5 to 10 m off the Flats' furnace, potash and
    soda squares, which stand 105 m from the water."""
    if not _TOWN:
        out = set()
        for name in ("flats", "crossroads", "hospital", "edge", "main", "downtown", "county", "campus"):
            mod = __import__("make_oxgate_" + name)
            for c in mod.cells():
                i, j = c["at"]
                out.update((i + a, j + b) for a in (0, 1) for b in (0, 1))
        _TOWN.append(out)
    return _TOWN[0]


_PLACES = []


def place_corners():
    """The corners of the fairgrounds and Shore Park (plan_oxgate_town PLACES): inside their outline or within 40 m of its edge, as the
    check's guard has them. The bench leaves them as they are: nobody meant it to lower the fairgrounds' ground (Emmett's ruling; Sherry
    measured nine corners down, (-6250, 9950) from 24.8 to 19.58 m)."""
    if not _PLACES:
        out = set()
        try:
            import plan_oxgate_town as T
            for n, _, q in T.PLACES:
                if n in ("Fairgrounds", "Shore Park"):
                    xs = [p[0] for p in q]
                    zs = [p[1] for p in q]
                    for i in range(int(min(xs) // CELL), int(max(xs) // CELL) + 3):
                        for j in range(int(min(zs) // CELL), int(max(zs) // CELL) + 3):
                            pt = ((i - 0.5) * CELL, (j - 0.5) * CELL)
                            if E.inside(pt, q) or min(E.seg_dist(pt, a, b) for a, b in E.edges(q)) <= 40.0:
                                out.add((i, j))
        except Exception:
            pass
        _PLACES.append(out)
    return _PLACES[0]


def bench(run, H):
    """Piece 3's bench: the corners west of x -4900 that are inside the water's line or within the land's rise of it, and the height each is
    brought down to (the land as it was, if lower): BENCH_Y up to BENCH_FROM metres outside the line, then rising BENCH_RISE a metre. Piece 2's
    land (18 m at x -4900) is not above it, so the bench takes nothing there."""
    line = Line(water_line(run)[0], reach=400.0)
    out = {}
    for (i, j), h in H.items():
        x, z = (i - 0.5) * CELL, (j - 0.5) * CELL
        if x >= SEAM2 - 50.0 or z > EDGE_Z or h < BENCH_Y - 0.005 or ((i, j) in town_corners() and BREAK != "benchtown") or ((i, j) in place_corners() and BREAK != "benchplace"):
            continue
        d = -line.depth((x, z))                   # (outside: metres off the line; inside: negative)
        if d >= 399.0:
            continue
        t = BENCH_Y + BENCH_RISE * max(0.0, d - BENCH_FROM)
        if h > t - 0.005:
            out[(i, j)] = round(t, 2)
    return out


def lower(H, rivers):
    """The water's corners, set in the map's heights (H: (i, j) -> metres) once the roads are laid; and piece 3's bench."""
    run = river_run(rivers)
    for k in corners(run):
        if k in H:
            H[k] = min(H[k], BED)
    for k, t in bench(run, H).items():
        H[k] = min(H[k], t)
    return H


def river_run(rivers):
    return next(r["run"] for r in rivers if r["name"] == RIVER)


def launch(land, line):
    """The ramp: from the road's corner down the draw's floor to RAMP_END under the water."""
    _, mid, _, _ = draw_line(shore())
    path = [list(ROAD_END)]
    pts = [list(APEX)] + mid[1:]
    a, b = mid[-2], mid[-1]
    L = math.dist(a, b)
    pts += [[b[0] + (b[0] - a[0]) / L * s, b[1] + (b[1] - a[1]) / L * s] for s in range(8, 129, 8)]      # (straight on past the mouth)
    for a, b in zip([path[0]] + pts, pts):
        n = max(1, int(round(math.dist(a, b) / RAMP_STEP)))
        path += [[a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n] for k in range(1, n + 1)]
    run = [[ROAD_END[0], ROAD_END[1], round(land.at(ROAD_END) - (1.0 if BREAK == "step" else 0.0), 2)]]
    for n in range(1, len(path)):
        p, q = path[n], path[n - 1]
        L = math.dist(p, q)
        nx, nz = -(p[1] - q[1]) / L, (p[0] - q[0]) / L
        y = min(run[-1][2], (cut(land, line, (p[0] + nx * SIDE, p[1] + nz * SIDE)) + cut(land, line, (p[0] - nx * SIDE, p[1] - nz * SIDE))) / 2)
        if y <= RAMP_END:
            t = (run[-1][2] - RAMP_END) / max(run[-1][2] - y, 1e-6)
            run.append([round(q[0] + (p[0] - q[0]) * t, 1), round(q[1] + (p[1] - q[1]) * t, 1), RAMP_END])
            break
        run.append([round(p[0], 1), round(p[1], 1), round(y, 2)])
    return {"width": RAMP_WIDE, "run": run}


def flat_line():
    """The launch's flat: a strip FLAT_HALF either side of the draw's middle line, from its head to where it is FLAT_TO wide
    (past that the water's own face has taken the roll out)."""
    _, mid, _, _ = draw_line(shore())
    mid = [p for n, p in enumerate(mid) if n == 0 or n / (len(mid) - 1) <= FLAT_TO]
    left, right = [], []
    for n, c in enumerate(mid):
        a, b = mid[max(0, n - 1)], mid[min(len(mid) - 1, n + 1)]
        L = math.dist(a, b)
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        left.append([round(c[0] + nx * FLAT_HALF, 1), round(c[1] + nz * FLAT_HALF, 1)])
        right.append([round(c[0] - nx * FLAT_HALF, 1), round(c[1] - nz * FLAT_HALF, 1)])
    return left + right[::-1]


def earthworks(H, rivers):
    """The map's record: one bare earthwork, its one level the water's line, its ramp the launch (H as lower() left it); and
    the launch's flat, a second bare earthwork that moves no ground (its one level is a cut far above any land) and takes
    the land's roll out round the ramp (core/square.gd: the roll comes out by bare_t, over the first line's face). Without
    it the roll (up to 2 m) stands beside the ramp's head, where the draw is narrow and the water's face is too far in.
    The third, oxgate_water_roll, is the same for the water's whole line: bare, its face ROLL_FACE (24 m), so the roll is
    gone by 24 m inside the line and the bank is the cut's alone (the face's 66 m would take it out only slowly, and the
    roll's own slope on top of the cut's stood at 31 degrees in the game against the arithmetic's 26.7)."""
    line, _ = water_line(river_run(rivers))
    return [{"name": NAME, "kind": "works", "ways": ROADS, "face": FACE, "bare": True,
             "levels": [{"how": "cut", "y": BED, "line": line}],
             "ramps": [launch(Ground(H), Line(line))]},
            {"name": NAME + "_flat", "kind": "works", "ways": ROADS, "face": FLAT_FACE, "bare": True,
             "levels": [{"how": "cut", "y": FLAT_Y, "line": flat_line()}]},
            {"name": NAME + "_roll", "kind": "works", "ways": ROADS, "face": ROLL_FACE, "bare": True,
             "levels": [{"how": "cut", "y": FLAT_Y, "line": line}]}]


# ---- the check ----------------------------------------------------------------------------------------------------------
def same(a, b, tol=0.05):
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    return a == b


def ruled(pts, tol=1.0):
    """The longest stretch of places in a row that lie on one straight line (to `tol` metres): its length."""
    worst = 0.0
    for i in range(len(pts) - 1):
        j = i + 1
        while j < len(pts) and all(E.seg_dist(pts[k], pts[i], pts[j]) <= tol for k in range(i + 1, j)):
            worst = max(worst, math.dist(pts[i], pts[j]))
            j += 1
    return worst


def turns(pts, step=40.0):
    """How the line turns, every `step` metres along it (radians)."""
    even = E.along(pts, 1.0)
    pick = even[::int(step)]
    out = []
    for a, b, c in zip(pick, pick[1:], pick[2:]):
        t = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
        out.append((t + math.pi) % (2 * math.pi) - math.pi)
    return out


def alike(a, b):
    """How alike two rows of numbers are: 1 the same, 0 nothing in common, -1 opposite."""
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    ma, mb = sum(a) / n, sum(b) / n
    va, vb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb) if va > 0 and vb > 0 else 1.0


def check():
    if BREAK and BREAK not in TOOL_FAULTS + MAP_FAULTS + CHECK_FAULTS:
        print("no such fault: %s" % BREAK)
        return 2
    m = json.load(open(MAP, encoding="utf-8"))
    h = m["heights"]
    i0, j0 = h["origin"]
    run = river_run(m["rivers"])

    def table(rows):
        return {(i0 + a, j0 + b): y for b, row in enumerate(rows) for a, y in enumerate(row)}
    stored = table(h["rows"])
    keys = corners(run)
    if BREAK == "benchsunk":     # the STORED map has one corner of piece 3's bench inland at -4 m (Codex: it excluded itself from the expected bench and the check passed)
        _sk = sorted(k for k in bench(run, stored) if k[0] > -80 and stored[k] > 10.0)[0]
        stored[_sk] = -4.0
    before = prelake()                      # (the ground before the lake's cut: the expected bench and corners come from it, never from the stored heights the bench may have moved: Codex, piece 3)
    benched = bench(run, before)
    # What this tool writes, on this map.
    told_h = lower(dict(stored), m["rivers"])
    expect_h = lower(dict(before), m["rivers"])
    told_all = earthworks(told_h, m["rivers"])
    told_e, told_flat, told_roll = told_all[0], told_all[1], told_all[2]
    # What is checked: the map as stored, unless the fault is one made in the tool.
    road_corner = (int(round(ROAD_END[0] / CELL + 0.5)), int(round(ROAD_END[1] / CELL + 0.5)))
    town = sorted(tuple(c["at"]) for c in m["cells"] if "oxgate" in c["block"] and "oxgate_gorge" not in c["block"] and "oxgate_park_" not in c["block"])     # (the gorge's own bridge and stair stand over its cut)
    if BREAK in TOOL_FAULTS:
        print("  (a fault made in the tool: the map is built from it, not read)")
        got_h, got_e, got_flat, got_roll = told_h, told_e, told_flat, told_roll
    else:
        got_h = dict(stored)
        got_e = next((e for e in m.get("earthworks", []) if e["name"] == NAME), None)
        got_flat = next((e for e in m.get("earthworks", []) if e["name"] == NAME + "_flat"), None)
        got_roll = next((e for e in m.get("earthworks", []) if e["name"] == NAME + "_roll"), None)
        mid_j = {j: max(i for (i, jj) in keys if jj == j) for j in set(k[1] for k in keys)}
        if BREAK == "reef":
            for j in range(86, 92):
                got_h[(mid_j[j], j)] = 2.0
        elif BREAK == "seamreef":
            for k in keys:
                if abs((k[0] - 0.5) * CELL - SEAM) <= 100.0 and 10100.0 <= (k[1] - 0.5) * CELL <= 10300.0:
                    got_h[k] = 2.0
        elif BREAK == "seam2reef":
            for k in keys:
                if abs((k[0] - 0.5) * CELL - SEAM2) <= 100.0 and 10200.0 <= (k[1] - 0.5) * CELL <= 10400.0:
                    got_h[k] = 2.0
        elif BREAK == "seam3reef":
            for k in keys:
                if abs((k[0] - 0.5) * CELL - SEAM3) <= 100.0 and 10200.0 <= (k[1] - 0.5) * CELL <= 10400.0:
                    got_h[k] = 2.0
        elif BREAK == "seam4reef":
            for k in keys:
                if abs((k[0] - 0.5) * CELL - SEAM4) <= 100.0 and 10200.0 <= (k[1] - 0.5) * CELL <= 10400.0:
                    got_h[k] = 2.0
        elif BREAK == "townlow":       # one corner of the Flats' furnace, already lowered in the stored map by 9.7 m (Codex: this tool's own lower() leaves it as it finds it)
            tk = sorted(k for k in town_corners() if k in got_h and got_h[k] > 20.0)[0]
            got_h[tk] -= 9.7
        elif BREAK == "ringland":      # the last row of corners at one place of the lake left as high land (the far ring's quad then stands over the water)
            for k in keys:
                if k[1] == RING_HI[1] and abs((k[0] - 0.5) * CELL + 7800.0) < 60.0:
                    got_h[k] = 17.0
        elif BREAK == "edgereef":      # the corners along the map's west edge left up: a wall of land across the lake at the edge
            for k in keys:
                if k[0] <= I_MIN + 1 and 10300.0 <= (k[1] - 0.5) * CELL <= 10400.0:
                    got_h[k] = 2.0
        elif BREAK == "nobench":     # piece 3's bench left out: the corners along its shore stand at the land's own height
            for k in bench(run, stored):
                got_h[k] += 9.0
        elif BREAK == "ridge":      # a ridge of land standing 25 m higher along piece 3's shore: its bank is too steep to walk
            tl, tn = water_line(run)
            tline, tshore = Line(tl), tl[:tn][:60]
            for k in stored:
                p = ((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)
                if p[0] < SEAM - 200.0 and not tline.inside(p) and min(math.dist(p, q) for q in tshore) <= 220.0:
                    got_h[k] += 25.0
        elif BREAK == "wall":
            for k in keys:
                if k[1] >= 104:
                    got_h[k] = 2.0
        elif BREAK == "wet":
            got_h[road_corner] = BED
            got_h[max(town)] = BED
        elif BREAK == "nocut":
            got_e = None
        elif BREAK == "noflat":
            got_flat = None
        elif BREAK == "noroll":
            got_roll = None
    land = Ground(got_h)
    bad = []

    def ok(name, good, note):
        print("  %-48s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    # 0. the map holds what this tool writes: the corners at the bed, the earthwork to 5 cm
    if BREAK not in TOOL_FAULTS:
        off = [k for k in keys + list(benched) if abs(got_h[k] - expect_h[k]) > 0.05]
        ok("the map holds what this tool writes", not off and got_e is not None and same(told_e, got_e) and got_flat is not None and same(told_flat, got_flat) and got_roll is not None and same(told_roll, got_roll),
           "%d corners at the bed and %d on piece 3's bench, the earthwork's %d places and its ramp's %d, the launch's flat %d, the roll's %d" % (len(keys), len(benched), len(told_e["levels"][0]["line"]), len(told_e["ramps"][0]["run"]), len(told_flat["levels"][0]["line"]), len(told_roll["levels"][0]["line"])) if not off and got_e is not None and same(told_e, got_e) and got_flat is not None and same(told_flat, got_flat) and got_roll is not None and same(told_roll, got_roll)
           else "%d corners off; the earthwork %s; the launch's flat %s; the roll's %s" % (len(off), "not in the map" if got_e is None else ("as written" if same(told_e, got_e) else "not what the tool writes"), "not in the map" if got_flat is None else ("as written" if same(told_flat, got_flat) else "not what the tool writes"), "not in the map" if got_roll is None else ("as written" if same(told_roll, got_roll) else "not what the tool writes")))
    if got_e is None:
        print("OXGATE_WATER: FAIL (%s; no earthwork to check the rest by)" % ", ".join(bad))
        return 1
    face = float(got_e["face"])
    bed = float(got_e["levels"][0]["y"])
    line = Line(got_e["levels"][0]["line"])
    ramp = got_e["ramps"][0]
    told_line, n_shore = water_line(run)
    shore_pts = [tuple(p) for p in told_line[:n_shore]] if len(got_e["levels"][0]["line"]) == len(told_line) else []
    shore_pts = [tuple(p) for p in got_e["levels"][0]["line"][:n_shore]] if shore_pts else [tuple(p) for p in told_line[:n_shore]]

    def made(p):
        return ramped(cut(land, line, p, face, bed), ramp, p)
    # 1. the plan: this tool's places of the shore are the plan's, and the bounds are the piece's
    try:
        import plan_oxgate_town as T
        plan = [tuple(p) for p in T.SHORE[-len(PLAN_5[:-1] + PLAN_4 + PLAN_3[2:] + PLAN_W[2:] + PLAN):]]
        homes, places = list(T.RIVER_HOMES), {n: q for n, _, q in T.PLACES if n in ("Fairgrounds", "Shore Park")}
        said = "the plan's last %d places of its shore" % len(PLAN_5[:-1] + PLAN_4 + PLAN_3[2:] + PLAN_W[2:] + PLAN)
    except Exception as err:                                                      # (the plan is a drawing's tool: say so, and fail)
        plan, homes, places, said = [], [], {}, "tools/plan_oxgate_town.py would not load: %s" % err
    xs, zs = [p[0] for p in line.line], [p[1] for p in line.line]
    ok("the shore is the plan's, the bounds the piece's", plan == [tuple(p) for p in PLAN_5[:-1] + PLAN_4 + PLAN_3[2:] + PLAN_W[2:] + PLAN] and min(xs) >= WEST - 0.01 and min(zs) >= PLAN[-1][1] - 0.01 and len(places) == 2,
       "%s; the line runs x %.0f to %.0f, z %.0f to %.0f" % (said, min(xs), max(xs), min(zs), max(zs)))
    # 2. the town stays dry: no corner of an Oxgate square, the fairgrounds, Shore Park or the river homes is one this tool
    #    lowers, is under the water, or has ground the earthwork moves
    guard = {}
    for (i, j) in town:
        for a in (0, 1):
            for b in (0, 1):
                guard[(i + a, j + b)] = "an Oxgate square"
    # (every square of the map, whatever its block, with a corner within 300 m of the line is guarded too: the list of Oxgate's
    #  squares grows with each landing of the town, so what is checked is the squares there are, read from the map as it stands)
    wide = Line(line.line, reach=400.0)
    launch_water = set()
    for c in m["cells"]:
        i, j = c["at"]
        if "oxgate" not in c["block"] and any(-wide.depth(((i + a - 0.5) * CELL, (j + b - 0.5) * CELL)) < 300.0 for a in (0, 1) for b in (0, 1)):
            for a in (0, 1):
                for b in (0, 1):
                    k = (i + a, j + b)
                    # Only this launch expects submerged corners. A shared dry square still guards them.
                    if c["block"] == "base:sw_l_16_75" and (i, j) == (-16, 75) and k in ((-15, 75), (-15, 76)):
                        launch_water.add(k)
                    else:
                        guard.setdefault(k, "a square near the water")
    for name, poly in list(places.items()) + [("the river homes", homes)]:
        for k in stored:
            p = ((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)
            if abs(p[0] - poly[0][0]) < 3000 and abs(p[1] - poly[0][1]) < 4000 and (E.inside(p, poly) or min(E.seg_dist(p, a, b) for a, b in E.edges(poly)) <= 40.0):
                guard.setdefault(k, name)
    wet = sorted(k for k in guard.keys() | launch_water if k in keys or (k in guard and got_h[k] <= 0.0)
                 or abs(made(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) - got_h[k]) > 0.02)
    moved_town = sorted(k for k in town_corners() if k in got_h and k in before and abs(got_h[k] - before[k]) > 0.005)     # (no corner of an Oxgate square is other than the map made without the lake made it)
    named = set(places) | {"the river homes"}
    moved_places = sorted(k for k in guard if guard[k] in named and k in got_h and k in before and abs(got_h[k] - before[k]) > 0.005)     # (the fairgrounds', Shore Park's and the river homes' corners are the ground before the lake, to 5 mm)
    wet = sorted(set(wet) | set(moved_town) | set(moved_places))
    nearest = min(-line.depth(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) for k in guard) if guard else 0.0
    ok("the town, the parks and the river homes stay dry", not wet and len(town) > 0,
       "%d Oxgate squares; %d corners of theirs, the fairgrounds', Shore Park's and the river homes', the lowest %.1f m, none nearer the water's line than %s m" % (
           len(town), len(guard), min(got_h[k] for k in guard), "%.0f" % nearest if nearest < line.reach else "%.0f" % line.reach + " and more") if not wet
       else "%d Oxgate squares; wet or moved: %s" % (len(town), ", ".join("%s at [%d, %d], %.1f m" % (guard.get(k, "an Oxgate square"), k[0], k[1], got_h[k]) for k in wet[:4])))
    # 3. no road or railway is in the water or on its face: no place of a way or a line inside the line or within the face of
    #    it, but the launch's own road end; none on a lowered corner; and the land under each within 300 m is as it was
    wide3 = Line(line.line, reach=400.0)
    wrong, near_way = [], (1e9, "")
    for w in m["ways"] + m.get("lines", []):
        for p in w.get("run", []):
            if not (min(xs) - 400 < p[0] < max(xs) + 400 and min(zs) - 400 < p[1] < max(zs) + 400):
                continue
            q = (p[0], p[1])
            if -wide3.depth(q) >= 400.0 and not wide3.inside(q):
                continue                     # (the box of a line this long holds other waters' ways: only those within 400 m of this line are its business)
            d = -min(E.seg_dist(q, a, b) for a, b in E.edges(line.line)) if not line.inside(q) else 0.0
            own = math.dist(q, ROAD_END) < 0.1
            k = (int(round(q[0] / CELL + 0.5)), int(round(q[1] / CELL + 0.5)))
            if not own and -d < near_way[0]:
                near_way = (-d, w.get("name", "?"))
            if (not own and -d < face) or line.inside(q) or k in keys or land.at(q) <= 0.0 or abs(made(q) - land.at(q)) > 0.02:
                wrong.append("%s at (%.0f, %.0f), %.1f m" % (w.get("name", "?"), q[0], q[1], land.at(q)))
    ok("no road or railway is in the water or on its face", not wrong,
       "the nearest, %s, is %.0f m from the line; the launch's road end is %.0f m from it and its land does not move" % (near_way[1], near_way[0], -line.depth(ROAD_END)) if not wrong else "; ".join(wrong[:4]))
    # 4. no reef: every corner of the piece 202 m or more inside the shore and the west end (the face, and a square's
    #    diagonal) is under the water, to the river's middle and past it; and the ground itself, every 25 m, is at the bed
    #    wherever it is past the face
    shore_side = shore_pts + [(WEST, EDGE_Z + PAST_EDGE)]
    west_end = [(WEST, EDGE_Z + PAST_EDGE), shore_pts[0]]

    def from_shore(p):
        return min(min(E.seg_dist(p, a, b) for a, b in zip(shore_pts, shore_pts[1:])), E.seg_dist(p, west_end[0], west_end[1]))
    piece = [k for k in stored if line.inside(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) and from_shore(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) >= 142.0 + FACE]
    reef = sorted(k for k in piece if k[1] < 104 and got_h[k] >= 0.0)
    high, n_ground = [], 0
    z = min(zs)
    while z <= EDGE_Z - 100.0:
        x = min(xs)
        while x <= max(xs):
            if line.depth((x, z)) >= min(face + 1.0, line.reach - 1.0):
                n_ground += 1
                y = made((x, z))
                if y > bed + 0.05 or y >= 0.0:
                    high.append((x, z, y))
            x += 25.0
        z += 25.0
    ok("no reef between the shore and the river", not reef and not high and len(piece) >= 150 and n_ground >= 2500,
       "%d corners north of the last two rows under the water, the highest %.1f m; %d places of the ground past the face, the highest %.2f m" % (len(piece) - len([k for k in piece if k[1] >= 104]), max(got_h[k] for k in piece if k[1] < 104), n_ground, max(made((x, z)) for x, z in [(-2400.0, 9800.0), (-1900.0, 9000.0)])) if not reef and not high
       else "%d corners up, the first [%d, %d] at %.1f m; %d places of ground up%s" % (len(reef), reef[0][0] if reef else 0, reef[0][1] if reef else 0, got_h[reef[0]] if reef else 0.0, len(high), ", the first (%.0f, %.0f) at %.1f m" % high[0] if high else ""))
    # 5. no wall at the map's south edge: its last two rows of corners, across the piece, are under the water
    south = [k for k in piece if k[1] >= 104]
    dry = sorted(k for k in south if got_h[k] >= 0.0)
    ok("the water runs off the map's south edge", not dry and len(south) >= 24,
       "%d corners of the last two rows, z %.0f and %.0f, the highest %.1f m" % (len(south), EDGE_Z - CELL, EDGE_Z, max(got_h[k] for k in south)) if not dry
       else "%d of %d corners dry, the first [%d, %d] at %.1f m" % (len(dry), len(south), dry[0][0], dry[0][1], got_h[dry[0]]))
    # 5a. the ground the far ring DRAWS past the squares' end (z 10350 on) agrees with the cut: where the water's line holds the place by
    #     its face or more, the drawn ground is under the water (Codex's MEND on piece 4: at (-8614, 10400) the picture stood 13.2 m over the
    #     water, a boat could sail through land it could see; the corners there were land and bed, 200 m apart)
    ring_bad = []
    ring_n = 0
    ring_top = -99.0
    for zz in range(int(RING_HI[1] * CELL - CELL / 2 + 10), int(EDGE_Z + PAST_EDGE) - 10, 20):
        for xx in range(int(WEST) + 20, int(max(p[0] for p in line.line[:n_shore])) + 1, 20):
            if line.depth((float(xx), float(zz))) >= face:
                ring_n += 1
                d = ring_height(got_h, float(xx), float(zz))
                ring_top = max(ring_top, d)
                if d > -0.5:
                    ring_bad.append((xx, zz, d))
    ok("the ground drawn past the squares' end is under the water where the cut holds it", ring_n > 500 and not ring_bad,
       "%d places, z %d to %d, the highest drawn %.2f m" % (ring_n, int(RING_HI[1] * CELL - CELL / 2 + 10), int(EDGE_Z + PAST_EDGE), ring_top)
       if not ring_bad else "%d of %d places drawn over the water, the first at (%d, %d) %.2f m" % (len(ring_bad), ring_n, ring_bad[0][0], ring_bad[0][1], ring_bad[0][2]))
    # 5b. the seams at x -3400 (piece 1 to 2) and x -4900 (piece 2 to 3) are open water, not a reef: from past the shore's face to
    #     the map's south edge, across 120 m either side of each, every corner and every 10 m of ground is under the water; and
    #     piece 3's west end, x -6700, is closed by a bank (the land at its edge, the bed one face in), south from the shore's
    #     corner to the map's edge
    def open_at(at):
        z0 = min(p[1] for p in shore_pts if abs(p[0] - at) < 25.0) + face + 110.0
        ks = [k for k in stored if abs((k[0] - 0.5) * CELL - at) <= 120.0 and (k[1] - 0.5) * CELL <= EDGE_Z and line.inside(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) and from_shore(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) >= 142.0 + FACE]
        up = sorted(k for k in ks if got_h[k] >= 0.0)
        low, high, n = 1e9, -1e9, 0
        z = z0
        while z <= EDGE_Z:
            for dx in range(-120, 121, 20):
                y = made((at + dx, z))
                n += 1
                low, high = min(low, y), max(high, y)
            z += 10.0
        return z0, ks, up, low, high, n
    seam_z0, seam_ks, seam_up, seam_low, seam_high, seam_n = open_at(SEAM)
    s2_z0, s2_ks, s2_up, s2_low, s2_high, s2_n = open_at(SEAM2)
    s3_z0, s3_ks, s3_up, s3_low, s3_high, s3_n = open_at(SEAM3)
    s4_z0, s4_ks, s4_up, s4_low, s4_high, s4_n = open_at(SEAM4)
    wz = min(p[1] for p in shore_pts if abs(p[0] - EDGE_X) < 30.0) + face + 110.0
    west_edge = [made((EDGE_X, z)) for z in range(int(wz), int(EDGE_Z) + 1, 10)]        # (the map's west edge: open water to it, as to the south edge)
    west_ks = [(i, j) for i in (I_MIN, I_MIN + 1) for j in range(103, 105) if (i, j) in got_h]      # (the stored corners at the map's edge themselves, after the cut: a ground check by the cut alone cannot see them raised)
    west_in = [made((EDGE_X + dx, z)) for z in range(int(wz), int(EDGE_Z) + 1, 10) for dx in range(10, 121, 10)]
    good5b = not seam_up and len(seam_ks) >= 6 and seam_high <= bed + 0.05 and seam_high < 0.0 and not s2_up and len(s2_ks) >= 3 and s2_high <= bed + 0.05 and s2_high < 0.0 and not s3_up and len(s3_ks) >= 3 and s3_high <= bed + 0.05 and s3_high < 0.0 and not s4_up and len(s4_ks) >= 3 and s4_high <= bed + 0.05 and s4_high < 0.0 and max(west_in) <= bed + 0.05 and max(west_edge) <= bed + 0.05 and len(west_ks) >= 4 and max(got_h[k] for k in west_ks) <= bed + 0.05
    ok("the seams are open water; the west end is a bank", good5b,
       "x -3400 +- 120 m, ground z %.0f to %.0f: %d corners 208 m or more off the shore, none up (the highest %.1f m); %d places of ground, every 10 m, between %.2f and %.2f m; x -4900 +- 120 m, ground z %.0f to %.0f: %d corners, none up (the highest %.1f m); %d places, between %.2f and %.2f m; x -6700 +- 120 m, ground z %.0f to %.0f: %d corners, none up (the highest %.1f m); %d places, between %.2f and %.2f m; x -8700 +- 120 m, ground z %.0f to %.0f: %d corners, none up (the highest %.1f m); %d places, between %.2f and %.2f m; the map's west edge x %.0f, z %.0f to %.0f: the ground %.2f to %.2f m, and 10 to 120 m in at most %.2f m" % (
           seam_z0, EDGE_Z, len(seam_ks), max(got_h[k] for k in seam_ks), seam_n, seam_low, seam_high, s2_z0, EDGE_Z, len(s2_ks), max(got_h[k] for k in s2_ks), s2_n, s2_low, s2_high, s3_z0, EDGE_Z, len(s3_ks), max(got_h[k] for k in s3_ks), s3_n, s3_low, s3_high, s4_z0, EDGE_Z, len(s4_ks), max(got_h[k] for k in s4_ks), s4_n, s4_low, s4_high, EDGE_X, wz, EDGE_Z, min(west_edge), max(west_edge), max(west_in))
       if good5b else "x -3400: %d of %d corners up, the first [%d, %d] at %.1f m, its ground up to %.2f m; x -4900: %d of %d corners up, the first [%d, %d] at %.1f m, its ground up to %.2f m; x -6700: %d of %d corners up, the first [%d, %d] at %.1f m, its ground up to %.2f m; x -8700: %d of %d corners up, the first [%d, %d] at %.1f m, its ground up to %.2f m; the map's west edge at most %.2f m, 10 to 120 m in at most %.2f m" % (
           len(seam_up), len(seam_ks), seam_up[0][0] if seam_up else 0, seam_up[0][1] if seam_up else 0, got_h[seam_up[0]] if seam_up else 0.0, seam_high,
           len(s2_up), len(s2_ks), s2_up[0][0] if s2_up else 0, s2_up[0][1] if s2_up else 0, got_h[s2_up[0]] if s2_up else 0.0, s2_high,
           len(s3_up), len(s3_ks), s3_up[0][0] if s3_up else 0, s3_up[0][1] if s3_up else 0, got_h[s3_up[0]] if s3_up else 0.0, s3_high,
           len(s4_up), len(s4_ks), s4_up[0][0] if s4_up else 0, s4_up[0][1] if s4_up else 0, got_h[s4_up[0]] if s4_up else 0.0, s4_high, max(west_edge), max(west_in)))
    # 6. the main river's east bank is as it was: the line's east edge is in ground that was already wet, and no ground east
    #    of the river's middle that stands over the water moves
    edge_pts = [p for p in line.line[n_shore:] if p[1] <= EDGE_Z - CELL and p[0] > WEST + 1.0]
    edge_high = max(land.at(p) for p in edge_pts)
    moved = 0
    for z in range(int(PLAN[-1][1]) - 100, int(EDGE_Z) - 99, 20):
        for dx in range(0, 160, 10):
            p = (middle(z, run) + dx, float(z))
            if land.at(p) >= 0.0 and abs(made(p) - land.at(p)) > 0.02:
                moved += 1
    home_d = min(-line.depth(q) if not line.inside(q) else 0.0 for q in homes) if homes else 0.0
    ok("the main river's east bank is as it was", edge_high < 0.0 and moved == 0 and home_d >= line.reach,
       "the line's east edge lies in the river's bed, at most %.1f m; no dry ground east of the middle moves; the river homes over %.0f m off" % (edge_high, home_d))
    # 7. a bank a person walks out over: across the face, every 10 m of the shore, the draw and the west end, metre by metre
    steep, where = 0.0, None
    steep2, where2 = 0.0, None
    steep3, where3 = 0.0, None
    steep4, where4 = 0.0, None
    steep5, where5 = 0.0, None
    ss = [q for q in E.along(shore_pts, 10.0) if q[0] >= EDGE_X]             # (the shore west to east, from the map's west edge)
    for a, b in zip(ss, ss[1:]):
        L = math.dist(a, b)
        if L < 0.5:
            continue
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        if not line.inside((a[0] + nx * 3.0, a[1] + nz * 3.0)):
            nx, nz = -nx, -nz
        hs = [made((a[0] + nx * d, a[1] + nz * d)) for d in range(-2, int(face) + 4)]
        s = max(abs(u - v) for u, v in zip(hs, hs[1:]))
        if s > steep:
            steep, where = s, a
        if SEAM2 <= a[0] < SEAM and s > steep2:
            steep2, where2 = s, a
        if SEAM3 <= a[0] < SEAM2 and s > steep3:
            steep3, where3 = s, a
        if SEAM4 <= a[0] < SEAM3 and s > steep4:
            steep4, where4 = s, a
        if a[0] < SEAM4 and s > steep5:
            steep5, where5 = s, a
    ok("no bank steeper than a swimmer walks out over", steep <= STEEPEST and steep > 0.05,
       "the steepest falls %.2f m in a metre (%.1f degrees) at (%.0f, %.0f); piece 2's steepest %.1f degrees at (%.0f, %.0f); piece 3's %.1f degrees at (%.0f, %.0f); piece 4's %.1f degrees at (%.0f, %.0f); piece 5's %.1f degrees at (%.0f, %.0f); %d places across the face" % (steep, math.degrees(math.atan(steep)), where[0], where[1], math.degrees(math.atan(steep2)), where2[0] if where2 else 0, where2[1] if where2 else 0, math.degrees(math.atan(steep3)), where3[0] if where3 else 0, where3[1] if where3 else 0, math.degrees(math.atan(steep4)), where4[0] if where4 else 0, where4[1] if where4 else 0, math.degrees(math.atan(steep5)), where5[0] if where5 else 0, where5[1] if where5 else 0, len(ss)))
    # 7b. every face of the game's ground (core/square.gd _ground_faces: 2 m squares on even metres, the diagonal from the near corner to the
    #     far one, two triangles) across the whole bank is under 27.5 degrees, except the one named shortfall (NAMED_FACE): every square the
    #     shore's band touches, not a section every 10 m (check 7 reads one line across the bank each 10 m: a face between two of them, or
    #     along the shore, is never read). The shore is walked every 1 m and each point's line across the face every 1 m.
    def made7(q):
        y = made(q)
        if BREAK == "face" and math.dist(q, NAMED_FACE) < 3.0:
            y -= 1.5               # (a made fault: the named face steeper)
        if BREAK == "face2" and math.dist(q, (-3500.0, 9930.0)) < 3.0:
            y -= 1.5               # (a made fault: a second face)
        return y
    worst_out, worst_out_at, worst_named, n_tri, seen_sq, over = 0.0, None, 0.0, 0, set(), []
    rim = [q for q in E.along(shore_pts, 1.0) if q[0] >= EDGE_X]
    for a, b in zip(rim, rim[1:]):
        L = math.dist(a, b)
        if L < 0.2:
            continue
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        if not line.inside((a[0] + nx * 3.0, a[1] + nz * 3.0)):
            nx, nz = -nx, -nz
        for t in range(-4, int(face) + 8):
            gx, gz = int(math.floor((a[0] + nx * t) / 2.0)) * 2, int(math.floor((a[1] + nz * t) / 2.0)) * 2
            if (gx, gz) in seen_sq:
                continue
            seen_sq.add((gx, gz))
            ha, hb, hc, hd = made7((gx, gz)), made7((gx + 2, gz)), made7((gx + 2, gz + 2)), made7((gx, gz + 2))
            n_tri += 1
            sl = 0.0
            for p0, p1, p2 in (((0, 0, ha), (2, 0, hb), (2, 2, hc)), ((0, 0, ha), (2, 2, hc), (0, 2, hd))):
                det = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1])
                gxs = ((p1[2] - p0[2]) * (p2[1] - p0[1]) - (p2[2] - p0[2]) * (p1[1] - p0[1])) / det
                gzs = ((p2[2] - p0[2]) * (p1[0] - p0[0]) - (p1[2] - p0[2]) * (p2[0] - p0[0])) / det
                sl = max(sl, math.hypot(gxs, gzs))
            if math.dist((gx + 1, gz + 1), NAMED_FACE) <= NAMED_RADIUS:
                worst_named = max(worst_named, sl)
            elif sl > worst_out:
                worst_out, worst_out_at = sl, (gx, gz)
    ok("no face of the game's ground steeper than 27.5 degrees but the named one", n_tri > 100 and worst_out <= STEEPEST and math.degrees(math.atan(worst_named)) <= NAMED_DEG,
       "%d squares of 2 m across the whole bank, both triangles of each: the steepest elsewhere is %.1f degrees at %s; the named shortfall at (%.0f, %.0f), %.0f m round, is %.1f degrees (31.4 at most; owner the water helper, removed by the launch's return)" % (
           n_tri, math.degrees(math.atan(worst_out)), worst_out_at, NAMED_FACE[0], NAMED_FACE[1], NAMED_RADIUS, math.degrees(math.atan(worst_named))))
    # 8. the shore is not ruled and not a mirror (walaby: "the more things dont feel symmetrical the more its going to feel
    #    like it was made by humans")
    straight = ruled(shore_pts)
    _, _, d_west, d_east = draw_line(shore())
    plain = [p for p in shore_pts if all(math.dist(p, q) > 0.2 for q in d_west + d_east + [APEX])]      # (the shore without the launch's draw)
    tn = turns(plain)
    twin = max(alike(tn, tn[::-1]), alike(tn, [-t for t in tn[::-1]]))
    ok("the shore is not ruled and not a mirror", straight <= 300.0 and twin < 0.7,
       "its longest straight stretch is %.0f m (300 at most); its turns are %.2f like their own mirror (1 is a twin, under 0.7 wanted: the plan's one long bend east to north is 0.6 by itself)" % (straight, twin))
    # 9. the launch: the ramp starts on the road's end at the road's height, never rises, is no steeper than 1 in 8, has no
    #    wall beside it, and ends under the water
    rr = ramp["run"]
    ends = [w["run"][-1][:2] for w in m["ways"] if w["name"] in ROADS] + [w["run"][0][:2] for w in m["ways"] if w["name"] in ROADS]
    on_road = sum(math.dist(e, rr[0][:2]) < 0.1 for e in ends)
    step_up = abs(rr[0][2] - land.at(rr[0][:2]))
    grades = [(a[2] - b[2]) / math.dist(a[:2], b[:2]) for a, b in zip(rr, rr[1:])]
    beside = 0.0
    for a, b in zip(rr, rr[1:]):
        L = math.dist(a[:2], b[:2])
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        for sgn in (-1.0, 1.0):
            q = (b[0] + sgn * nx * (ramp["width"] * 0.5 + 2.5), b[1] + sgn * nz * (ramp["width"] * 0.5 + 2.5))
            beside = max(beside, abs(cut(land, line, q, face, bed) - b[2]))
    length = sum(math.dist(a[:2], b[:2]) for a, b in zip(rr, rr[1:]))
    wet_at = next((b for b in rr if b[2] <= 0.0), rr[-1])
    ok("the launch: from the road down under the water", on_road == 2 and step_up <= 0.05 and min(grades) >= -1e-6 and max(grades) <= 1 / 8.0 and beside <= 1.0 and abs(rr[-1][2] - RAMP_END) <= 0.05,
       "it starts on the end of %d roads, %.2f m off the road's %.2f m; %.0f m long, steepest 1 in %.1f; the land 2.5 m beside it within %.2f m of it; wet from (%.0f, %.0f), ends at (%.0f, %.0f) %.1f m under" % (
           on_road, step_up, land.at(rr[0][:2]), length, 1.0 / max(max(grades), 1e-6), beside, wet_at[0], wet_at[1], rr[-1][0], rr[-1][1], -rr[-1][2]))
    print("OXGATE_WATER: %s" % ("FAIL (%s)" % ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(check())
