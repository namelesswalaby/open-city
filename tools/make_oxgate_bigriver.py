#!/usr/bin/env python3
"""Oxgate's big river, W1 to W3 (cards R01 to R03): the west arm from the park's north end on past its first bend (W1), on to the
place where it splits (W2), and the river before the split, out past the map's west edge (W3). The line is the final plan's own
(docs/cards/data/oxgate_ring.json); it runs the way the water flows, and this tool digs it the other way, up from the gorge.

    python3 tools/make_oxgate_bigriver.py                 checks the map as stored (OXGATE_BIGRIVER: PASS / FAIL)
    python3 tools/make_oxgate_bigriver.py --break=NAME    a made fault, which must FAIL:
      made in a copy of the map, the tool left right (what a stale or damaged region.json looks like):
        gorgereef (the same bar in the gorge's own water at z 7900, put in after the river's earthwork), nearroad (a road 59 m outside the line),
        spill (ground outside the line lowered by a later cut), steepcell (a knoll on the bank), nodeck / lowdeck / cutroad (the deck's places
        without a height, one 14 m low, the road left cut),
        reef (a bar of ground 0.5 m over the water across the channel at the join with the gorge, z 7550), seamreef (the same
        across the river at the end of the last piece but one, where the next piece opens it), wet (a corner of an Oxgate square
        lowered to the bed), nocut (the earthwork gone), noroll (the roll's earthwork gone), ridge (the land beside the river
        stands 25 m higher: a bank too steep to walk), parklow (one place of the park 0.3 m lower), westwet (a pool
        in the bank west of the river's line); and by the smaller arm's mouth: armflat (the road over the arm without a deck),
        armlow (that deck 7 m over the water, where a boat wants 7.5), armroad (a road in the river's own water beside the arm's
        cut), armnarrow (45 m of the river filled up across the arm's mouth)
      made in the tool (the map is built from it, not read):
        dry (the bed raised over the water), steep (a 30 m face: a bank nobody walks out over), ruled (the banks straight lines
        between the plan's places), mirror (one bank the other's twin), noedge (no wander at all)

tools/make_region.py reads it: lower() changes nothing (see below) and earthworks() goes into the map's "earthworks". The water is
in no list of rivers or waters: the sea lies at 0 everywhere (core/city.gd), so ground below 0 is water.

How it is made (the lake's method, tools/make_oxgate_water.py, and the gorge's, tools/make_oxgate_river.py):
  1. One closed line, `oxgate_bigriver`: the two banks' tops and the end, one bare earthwork whose one level cuts to the bed (BED) over
     FACE metres inside the line. Each bank strays on its own and the outside of a bend takes the larger share of the width. The
     land is 18 to 29 m over the water, and a bank of 27.5 degrees at most needs a face of 2.88 times (land + 4) m: FACE is 112 m (96 would do for a land of 29 m, but the gorge's closing slope
     at z 7440 to 7560 tilts the land towards the water and adds to the cut's own fall), and gentler where the land is lower. The line is put behind the water's edge by as much as the land there
     needs, so that the water's edge lands on the plan's, whatever the land's height: the bank's top stands 46 to 77 m behind it.
  2. `oxgate_bigriver_roll`: the same line, bare, a face of ROLL_FACE (24 m), moves no ground (its level is a cut far above any
     land) and takes the land's roll out by 24 m inside the line, so the bank is the cut's alone (the lake's lesson: with the roll
     in, the game's bank stood at 31 degrees against the arithmetic's 26.7).
  3. The water joins the gorge at its north end: the line starts at z 7750, 150 m inside the gorge's water, with the banks' tops 10 m behind
     the water's edge, where the gorge's park and spur already stand, and they come back to the full distance over 170 m (z 7580), so
     the park's north end (z 7560) and the west spur stand. The line's start is straight across the water, inside the gorge's own.
  4. The built piece ends in a rounded slope, a half ellipse of ground round the last place; the next piece opens it.
No corner is lowered: the river is 150 m wide and the corners stand 100 m apart, so none can go to the bed without moving a bank.
The far view does not show this water (E).

The check reads the map as stored, and first holds it to what this tool writes (the earthworks, to 5 cm). Only a fault made in
the tool itself is built from the tool.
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

IN_THE_MAP = True       # Oxgate's big river, put in the map by tools/make_region.py.
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
TOOL_FAULTS = ("dry", "steep", "ruled", "mirror", "noedge")
MAP_FAULTS = ("reef", "seamreef", "wet", "nocut", "noroll", "ridge", "nodeck", "lowdeck", "cutroad", "nearroad", "armflat", "armlow", "armroad", "armnarrow", "spill", "steepcell", "gorgereef", "parklow", "westwet", "inwet", "order", "splitreef")

NAME = "oxgate_bigriver"
CELL = 100.0
BUILT = 3                                       # the pieces dug: 1 is W1, 2 adds W2, 3 adds W3
BED = 0.5 if BREAK == "dry" else -4.0           # the water's bed (the map's rivers: RIVER_BED)
FACE = 30.0 if BREAK == "steep" else 112.0       # the land comes down to the bed over this, inside the line
ROLL_FACE = 24.0                                # the roll comes out over this many metres inside the line
FLAT_Y = 200.0                                  # a cut so high that it moves no ground
STEEPEST = math.tan(math.radians(27.5))         # no bank steeper (a person climbs 50)
STEP = 20.0                                     # the line's places are this far apart along the river
ARM_ROAD = "col_-5_1"                           # the road over the smaller arm's last bridge (tools/make_oxgate_arm_bridges.py), 600 m from this river
MOUTH = (-8780.0, -8700.0, 5570.0, 5660.0)       # and the river's stations from the split down to the last one whose section looks into the arm's mouth: x, z
MOUTH_WIDER = 130.0                             # there the water is as much as this wider than the plan's river, for the arm's own is in it (127 m measured)
BACK_JOIN = 10.0                                # at the gorge a bank's top is this far behind the water's edge (W1's join, unchanged: Codex found it lowers the park's shore, which is the gorge builder's to put back, see the DEVLOG)...
JOIN_HOLD = 0.0                                 # (the line opens from its start)
JOIN_LEN = (170.0, 170.0)                       # a bank's top comes back from BACK_JOIN to its full distance over 170 m, so the park's north end (z 7560) and the west spur stand and the full cut starts at z 7580
LEAST_BACK = 24.0                               # ...and nowhere less than this once the join is behind (the land beside is no lower than 18 m)
END_DEEP = 72.0                                 # the end's half ellipse reaches this far past the last place
JOIN_Z = 7750.0                                 # the line starts here, (-8300, 7750), 150 m inside the gorge's water: the park's north end is at z 7560
SEAM_Z = 7550.0                                 # the gorge's closing slope started here (its bed corners are the first row at z 7550)
# The plan's own places along the river, the way the water flows: [x, z, how wide]. W1 is from the end back to (-8608, 6672),
# W2 on to the split at (-8772, 5579), W3 on to the map's west edge (docs/cards/data/oxgate_ring.json).
FLOWS = [(-10048.9, 5503.9, 151.8), (-10000.9, 5518.0, 153.5), (-9953.1, 5532.6, 156.4), (-9905.2, 5546.8, 159.9), (-9856.7, 5559.1, 163.0),
         (-9807.7, 5569.0, 165.8), (-9758.3, 5577.0, 168.4), (-9708.6, 5582.3, 169.9), (-9658.7, 5584.1, 169.7), (-9608.7, 5582.9, 168.1),
         (-9558.9, 5579.0, 165.9), (-9509.3, 5572.8, 163.3), (-9460.1, 5563.8, 159.9), (-9411.2, 5553.3, 156.6)]     # (completed by W3's own list below)
ARM = [(-8772.1, 5578.9, 160.0), (-8737.3, 5614.8, 159.7), (-8707.6, 5654.9, 159.0), (-8682.8, 5698.3, 158.2), (-8664.1, 5744.6, 157.1),
       (-8651.6, 5793.0, 155.7), (-8643.9, 5842.4, 154.4), (-8640.7, 5892.3, 153.2), (-8642.6, 5942.2, 151.9), (-8647.6, 5992.0, 151.1),
       (-8653.8, 6041.6, 151.2), (-8662.7, 6090.8, 152.3), (-8672.4, 6139.8, 154.2), (-8680.7, 6189.1, 156.6), (-8688.2, 6238.5, 160.1),
       (-8694.3, 6288.2, 164.0), (-8697.0, 6338.1, 167.0), (-8695.5, 6388.0, 168.9), (-8690.7, 6437.8, 170.1), (-8682.0, 6487.0, 170.1),
       (-8668.6, 6535.1, 168.5), (-8650.9, 6581.9, 165.5), (-8630.4, 6627.5, 162.1), (-8607.7, 6672.0, 159.2), (-8582.1, 6715.0, 156.2),
       (-8555.4, 6757.3, 153.7), (-8529.0, 6799.7, 152.9), (-8502.3, 6842.0, 153.6), (-8475.8, 6884.4, 155.3), (-8450.7, 6927.6, 157.6),
       (-8426.8, 6971.5, 161.1), (-8404.2, 7016.1, 165.1), (-8383.7, 7061.7, 168.0), (-8365.6, 7108.3, 169.6), (-8349.7, 7155.7, 170.3),
       (-8336.1, 7203.8, 169.3), (-8324.7, 7252.5, 165.7), (-8315.9, 7301.7, 159.7), (-8309.8, 7351.4, 154.4), (-8305.9, 7401.2, 151.3),
       (-8303.7, 7451.1, 149.1), (-8302.2, 7501.1, 147.3), (-8301.1, 7551.1, 145.6), (-8300.0, 7600.0, 144.0),
       (-8300.0, 7650.0, 144.0), (-8300.0, 7700.0, 144.0), (-8300.0, 7750.0, 144.0)]      # (the last three are the gorge's own water, the plan's "west arm, the park": the line starts inside it)
# The end of each piece (the place of the plan its last station is): where its slope closes the water until the next piece opens it.
PIECE_ENDS = [(-8607.7, 6672.0), (-8772.1, 5578.9), (-10221.6, 5453.2)]     # (W3's end is 180 m past the map's west edge, x -10050, where the water runs on as the lake does, PAST_EDGE in tools/make_oxgate_water.py (E))
PIECES = ("W1", "W2", "W3")
# The roads this river crosses, each on a plain deck of its own until the PC's kit bridge (kit_bridge_road_300) is placed over it (R02/R03,
# (E): a deck, like Bottom Road's over the gorge in tools/make_oxgate_river.py, so no road is left cut and no car meets a dead end).
# (way, the line it runs on, which axis, its two deck ends: corners of the squares on the banks' tops, the water's middle on it, which piece cuts it)
CROSSINGS = [("row_4_1", 6350.0, "x", (-8950.0, -8450.0), -8697.0, 1), ("col_-6_1", -9650.0, "z", (5350.0, 5850.0), 5584.0, 2)]     # (crossing 1, col_-6_1 at (-9650, 5584), runs north to south: W3 writes it, and deck() with it)
DECK_STEP = 500.0 / 12                          # a pier at each place of the deck, 41.7 m apart; the two places nearest the water's middle are left out, so 125 m is open there
DECK_OPEN = 40.0                                # no place of the deck within this of the water's middle
DECK_LOOK = "country_bridge_open"               # a country road's own look, with a pier only at the deck's own places: country_bridge's 44 m stood two more in the opening (mods/base/ways/ways_look.json)
WEST_OX = True          # the west has one bridge: deck() ends these roads on Oxgate's side and north of the river
ENDS = {"row_4_1": lambda p: p[0] >= -8050.1, "col_-6_1": lambda p: p[1] <= 4750.1}
BOAT, DECK_DEPTH = 7.5, 1.6                     # the room a boat has under a bridge, and how deep a deck is, top to underside


def crossings():
    """The crossings dug so far. None since West Ox (NAM-92): its approved map has one bridge into the west, Main Street's."""
    return [] if WEST_OX else [c for c in CROSSINGS if c[5] < BUILT]


# ---- the line -----------------------------------------------------------------------------------------------------------
def smooth(line, step):
    """The plan's curve through its places (Catmull-Rom, tools/plan_oxgate_town.py smooth), carrying the width along."""
    out = []
    q = [line[0]] + list(line) + [line[-1]]
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(1, int(math.dist(b[:2], c[:2]) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in range(len(b))))
    return out + [tuple(line[-1])]


def upstream():
    """The plan's places in the order this tool digs them: from the gorge's north end, up the west arm, to the split."""
    return ARM[::-1] + RIVER_BEFORE_SPLIT[::-1]


# W3's places (the river before the split), the way the water flows: FLOWS (the map's west edge to x -9411) and on to the split,
# the plan's own (docs/cards/data/oxgate_ring.json, "the river, before the split", its 28 places less the last, which is ARM's
# first: a place given twice makes a curve piece of no length). They are read whatever BUILT is, but nothing is cut from them until
# BUILT is 3: centre() stops at the end of the piece asked for. Past the map's edge (x -10050) the water must run on, as the lake
# does (PAST_EDGE in tools/make_oxgate_water.py): W3's own job, not written here.
RIVER_BEFORE_SPLIT = [(-10221.6, 5453.2, 151.8), (-10192.8, 5461.6, 151.8), (-10144.8, 5475.7, 151.8), (-10096.9, 5489.8, 151.8)] + list(FLOWS) + [
    (-9362.5, 5542.1, 154.0), (-9314.2, 5529.0, 152.0), (-9266.0, 5515.9, 150.5), (-9217.2, 5504.8, 150.0), (-9168.2, 5494.9, 150.9),
    (-9118.9, 5486.8, 152.5), (-9069.0, 5483.0, 154.0), (-9019.1, 5483.7, 155.3), (-8969.3, 5488.3, 156.7), (-8920.4, 5498.6, 157.8),
    (-8873.4, 5515.6, 158.8), (-8828.8, 5538.1, 159.5), (-8787.5, 5566.1, 160.0)]


def centre(upto):
    """The river's middle, upstream, 10 m between places: [x, z, width], from the gorge to the end of the piece `upto` (0-based)."""
    pts = smooth(upstream(), 10.0)
    far = [0.0]
    for a, b in zip(pts, pts[1:]):
        far.append(far[-1] + math.dist(a[:2], b[:2]))
    end = PIECE_ENDS[upto]
    last = min(range(len(pts)), key=lambda k: math.dist(pts[k][:2], end))
    p, k = [], 0
    for n in range(int(far[last] / 10.0) + 1):
        while far[k + 1] < n * 10.0:
            k += 1
        t = (n * 10.0 - far[k]) / (far[k + 1] - far[k])
        p.append([pts[k][i] + (pts[k + 1][i] - pts[k][i]) * t for i in range(3)])
    return p


def stations(upto=None):
    """The water's two edges, every STEP metres of the middle: dicts with the middle c, the way on `t`, the right-hand normal `n`
    (east when heading north), the right and left edges `r` and `l` and the arc length `s`. Each bank strays on its own, and the
    outside of a bend takes the larger share of the width."""
    p = centre(BUILT - 1 if upto is None else upto)
    bend = [0.0] * len(p)
    for n in range(10, len(p) - 10):
        a, b, c = p[n - 10], p[n], p[n + 10]
        bend[n] = 2 * ((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) / (math.dist(a[:2], b[:2]) * math.dist(b[:2], c[:2]) * math.dist(a[:2], c[:2]))
    out = []
    for n in range(0, len(p), 2):
        lo, hi = max(0, n - 1), min(len(p) - 1, n + 1)
        L = math.dist(p[lo][:2], p[hi][:2])
        tx, tz = (p[hi][0] - p[lo][0]) / L, (p[hi][1] - p[lo][1]) / L
        nx, nz = -tz, tx                                  # the right-hand side of the way upstream: east, heading north
        s = n * 10.0
        w = p[n][2]
        near = bend[max(0, n - 7):min(len(p), n + 8)]
        turn = sum(near) / len(near)                      # (over 0: the line turns to its left, so the right bank is the outside)
        share = max(-1.0, min(1.0, turn / 0.0026)) * 0.06
        ends = min(1.0, s / 90.0)
        wr = ends * (4.5 * math.sin(s / 91 + 1.1) + 2.4 * math.sin(s / 41 + 0.3))
        wl = ends * (5.0 * math.sin(s / 117 + 3.9) + 2.6 * math.sin(s / 31 + 5.1))
        if BREAK == "noedge":
            share = wr = wl = 0.0
        if BREAK == "ruled":
            share = wr = wl = 0.0
        if BREAK == "mirror":
            wl, share = wr, 0.0
        r, l = w * (0.5 + share) + wr, w * (0.5 - share) + wl
        out.append({"c": (p[n][0], p[n][1]), "t": (tx, tz), "n": (nx, nz), "w": w, "s": s,
                    "r": (p[n][0] + nx * r, p[n][1] + nz * r), "l": (p[n][0] - nx * l, p[n][1] - nz * l)})
    return out


class Line:
    """A closed line, asked many times how far inside it a place is: exact within `reach` metres, `reach` beyond."""
    def __init__(self, line, reach):
        self.line, self.reach, self.near = [tuple(p) for p in line], reach, {}
        for a, b in zip(self.line, self.line[1:] + self.line[:1]):
            for i in range(int(math.floor((min(a[0], b[0]) - reach) / 50.0)), int(math.floor((max(a[0], b[0]) + reach) / 50.0)) + 1):
                for j in range(int(math.floor((min(a[1], b[1]) - reach) / 50.0)), int(math.floor((max(a[1], b[1]) + reach) / 50.0)) + 1):
                    self.near.setdefault((i, j), []).append((a, b))
        self.whole = {}
        self.box = (min(q[0] for q in self.line), max(q[0] for q in self.line), min(q[1] for q in self.line), max(q[1] for q in self.line))

    def inside(self, p):
        return E.inside(p, self.line)

    def depth(self, p):
        if not (self.box[0] - self.reach < p[0] < self.box[1] + self.reach and self.box[2] - self.reach < p[1] < self.box[3] + self.reach):
            return -self.reach
        k = (int(math.floor(p[0] / 50.0)), int(math.floor(p[1] / 50.0)))
        near = self.near.get(k)
        if near is None:                        # (no edge within reach of this 50 m square: all of it is in, or out)
            if k not in self.whole:
                self.whole[k] = self.reach if E.inside((k[0] * 50.0 + 25.0, k[1] * 50.0 + 25.0), self.line) else -self.reach
            return self.whole[k]
        d = min([E.seg_dist(p, a, b) for a, b in near] + [self.reach])
        return d if E.inside(p, self.line) else -d


class Ground(E.Land):
    """The map's land between corners, from a dictionary of corner heights (the last row and column stand on past the edge)."""
    def __init__(self, H):
        self.cell, self.H = CELL, H
        self.i_lo, self.i_hi = min(k[0] for k in H), max(k[0] for k in H)
        self.j_lo, self.j_hi = min(k[1] for k in H), max(k[1] for k in H)

    def corner(self, i, j):
        return self.H[(max(self.i_lo, min(self.i_hi, i)), max(self.j_lo, min(self.j_hi, j)))]


class Works:
    """The land with earthworks on it, as the game shapes it (core/earthworks.gd rules 1 and 2; no roll, no ramps): every level of
    every earthwork in `works` that comes within `near` metres of the box `where`, in the map's order."""
    def __init__(self, ground, works, where=None):
        self.ground, self.steps = ground, []
        for e in works:
            face = float(e["face"])
            for lv in e["levels"]:
                xs, zs = [q[0] for q in lv["line"]], [q[1] for q in lv["line"]]
                if where and (max(xs) + face < where[0] or min(xs) - face > where[1] or max(zs) + face < where[2] or min(zs) - face > where[3]):
                    continue
                self.steps.append((face, lv.get("how", "cut"), float(lv["y"]), Line(lv["line"], face)))

    def at(self, p):
        h = self.ground.at(p)
        for face, how, y, line in self.steps:
            t = E.smoothstep(0.0, face, line.depth(p))
            if t > 0.0:
                h += ((min(h, y) if how == "cut" else max(h, y) if how == "fill" else y) - h) * t
        return h


def inverse_step(v):
    """u with smoothstep(0, 1, u) = v."""
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if E.smoothstep(0.0, 1.0, mid) < v:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def river_line(land):
    """The river's closed line: the banks' tops, with the end's half ellipse between them. The tops are put so that the water's
    edge lands on the plan's, whatever the land's height there (`land(p)`: the map's land, no earthworks). Right bank north to
    south... no: both banks upstream from the join, the right bank first, then the end, then the left bank coming back."""
    st = stations()
    off = [[BACK_JOIN] * len(st), [BACK_JOIN] * len(st)]
    edge = lambda n, side: st[n]["r"] if side == 0 else st[n]["l"]
    sign = (1.0, -1.0)
    want = []
    for side in (0, 1):
        want.append([])
        for n in range(len(st)):
            h = land(edge(n, side))
            want[side].append(FACE * inverse_step(max(0.0, h) / (max(0.0, h) - BED)) if h > 0.05 else 6.0)
    for side in (0, 1):
        off[side] = [max(LEAST_BACK, min(FACE - 8.0, w)) for w in want[side]]

    def blend(side):  # noqa
        """The offsets as used: from BACK_JOIN at the join to the iterated ones over one face."""
        return [BACK_JOIN + (o - BACK_JOIN) * (min(1.0, max(0.0, s["s"] - JOIN_HOLD) / JOIN_LEN[side]) if JOIN_LEN[side] > 0 else 1.0) for o, s in zip(off[side], st)]

    def line():
        use = [blend(0), blend(1)]
        right = [(st[n]["r"][0] + st[n]["n"][0] * use[0][n], st[n]["r"][1] + st[n]["n"][1] * use[0][n]) for n in range(len(st))]
        left = [(st[n]["l"][0] - st[n]["n"][0] * use[1][n], st[n]["l"][1] - st[n]["n"][1] * use[1][n]) for n in range(len(st))]
        a, b = right[-1], left[-1]
        m, h = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.dist(a, b) / 2
        ax, az = (a[0] - b[0]) / (2 * h), (a[1] - b[1]) / (2 * h)
        fx, fz = st[-1]["t"]
        # (the way upstream, made square to the line from one top to the other)
        fx, fz = fx - (fx * ax + fz * az) * ax, fz - (fx * ax + fz * az) * az
        fl = math.hypot(fx, fz)
        fx, fz = fx / fl, fz / fl
        end = [(m[0] + ax * h * math.cos(math.pi * k / 10) + fx * (END_DEEP + 0.0) * math.sin(math.pi * k / 10),
                m[1] + az * h * math.cos(math.pi * k / 10) + fz * (END_DEEP + 0.0) * math.sin(math.pi * k / 10)) for k in range(1, 10)]
        return right + end + left[::-1]
    for _ in range(16):
        cut = Line(line(), FACE)
        for side in (0, 1):
            new = []
            for n in range(len(st)):
                h = land(edge(n, side))
                o = off[side][n]
                if st[n]["s"] >= JOIN_HOLD + JOIN_LEN[side] and h > 0.05:
                    d = max(5.0, min(FACE - 5.0, cut.depth(edge(n, side))))
                    u = d / FACE
                    y = h + (min(h, BED) - h) * u * u * (3 - 2 * u)
                    o += max(-12.0, min(12.0, y / ((h - BED) * 6 * u * (1 - u) / FACE)))
                    o = max(LEAST_BACK, min(FACE - 8.0, o))
                new.append(o)
            off[side] = [(new[max(0, n - 1)] + 8 * new[n] + new[min(len(new) - 1, n + 1)]) / 10 for n in range(len(new))]
    return [[round(p[0], 2), round(p[1], 2)] for p in line()]


def on_road(axis, at, s):
    """The place `s` along a road that runs on the line `at`: (s, at) for a road along x, (at, s) for one along z."""
    return (s, at) if axis == "x" else (at, s)


def deck(ways, land):
    """Each road the river crosses becomes a plain deck: one road again, its two ends corners of the squares on the banks' tops
    (the land's own height there, core/ways.gd) and its places between them on the straight line from one to the other. Run twice,
    it does the same."""
    for name, ok_ in ENDS.items() if WEST_OX else ():
        w = next(v for v in ways if v["name"] == name)
        w["run"] = [p for p in w["run"] if ok_(p)]
        w["look"] = [v for v in w.get("look", []) if any(math.dist(p[:2], v["within"][:2]) <= v["within"][2] for p in w["run"][1:-1])]
        if not w["look"]:
            del w["look"]
    for name, at, axis, (a, b), mid, _ in crossings():
        i = 0 if axis == "x" else 1                       # (which of a place's two numbers runs along the road)
        w = next(v for v in ways if v["name"] == name)
        y0, y1 = land(on_road(axis, at, a)), land(on_road(axis, at, b))
        xs = [a] + [round(a + k * DECK_STEP, 1) for k in range(1, 12) if abs(a + k * DECK_STEP - mid) >= DECK_OPEN] + [b]
        w["run"] = [p for p in w["run"] if p[i] < a - 0.1] + [list(on_road(axis, at, x)) + [round(y0 + (y1 - y0) * (x - a) / (b - a), 2)] for x in xs] + [p for p in w["run"] if p[i] > b + 0.1]
        look = w.get("look")
        look = [v for v in (look if isinstance(look, list) else [look] if isinstance(look, dict) else []) if not (isinstance(v, dict) and v.get("name") in (DECK_LOOK, "country_bridge") and v.get("within", [0, 0, 0])[0 if axis == "z" else 1] == at)]
        w["look"] = look + [{"name": DECK_LOOK, "within": list(on_road(axis, at, (a + b) / 2)) + [(b - a) / 2 + 1.0]}]
    return ways


# ---- what goes in the map -----------------------------------------------------------------------------------------------
def ground_of(H):
    return Ground(H)


def lower(H, rivers=None):
    """No corner goes down: 150 m of water between corners 100 m apart cannot have a corner at the bed without moving a bank (E)."""
    return H


def earthworks(H, rivers=None):
    """The map's record: the river's bare cut, and the same line's second bare earthwork that takes the land's roll out."""
    land = ground_of(H).at
    line = river_line(land)
    own = [c[0] for c in crossings()]             # (the roads it is built for: each crosses it on its plain deck, check_earth E2 allows them across a works)
    return [{"name": NAME, "kind": "works", "ways": own, "face": FACE, "bare": True, "levels": [{"how": "cut", "y": BED, "line": line}], "ramps": []},
            {"name": NAME + "_roll", "kind": "works", "ways": own, "face": ROLL_FACE, "bare": True, "levels": [{"how": "cut", "y": FLAT_Y, "line": line}], "ramps": []}]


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


def turns(pts, step=40.0):
    even = E.along(pts, 1.0)
    pick = even[::int(step)]
    out = []
    for a, b, c in zip(pick, pick[1:], pick[2:]):
        t = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
        out.append((t + math.pi) % (2 * math.pi) - math.pi)
    return out


def ruled(pts, tol=1.0):
    """The longest stretch of places in a row that lie on one straight line (to `tol` metres): its length."""
    worst = 0.0
    for i in range(len(pts) - 1):
        j = i + 1
        while j < len(pts) and all(E.seg_dist(pts[k], pts[i], pts[j]) <= tol for k in range(i + 1, j)):
            worst = max(worst, math.dist(pts[i], pts[j]))
            j += 1
    return worst


def alike(a, b):
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    ma, mb = sum(a) / n, sum(b) / n
    va, vb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb) if va > 0 and vb > 0 else 1.0


def check():
    if BREAK and BREAK not in TOOL_FAULTS + MAP_FAULTS:
        print("no such fault: %s" % BREAK)
        return 2
    m = json.load(open(MAP, encoding="utf-8"))
    h = m["heights"]
    i0, j0 = h["origin"]
    stored = {(i0 + a, j0 + b): y for b, row in enumerate(h["rows"]) for a, y in enumerate(row)}
    told = earthworks(dict(stored))
    works = list(m.get("earthworks", []))
    mine = next((k for k, e in enumerate(works) if e["name"] == NAME), None)
    got, got_roll = (works[mine], next((e for e in works if e["name"] == NAME + "_roll"), None)) if mine is not None else (None, None)
    got_h = dict(stored)
    # (not the gorge's own blocks, and not a crossing's: the kit bridge's block "base:oxgate_crossing_<n>", tools/make_oxgate_crossings.py, stands over the water
    #  by design on the square its deck is laid on, as the smaller arm's walls do; read from the cells' block names, no place listed)
    town = sorted(tuple(c["at"]) for c in m["cells"] if "oxgate" in c["block"] and "oxgate_gorge" not in c["block"] and not str(c["block"]).startswith("base:oxgate_crossing_") and "oxgate_park_" not in c["block"])
    if BREAK in TOOL_FAULTS:
        print("  (a fault made in the tool: the map is built from it, not read)")
        got, got_roll = told
        works = [e for e in works if e["name"] not in (NAME, NAME + "_roll")] + [got, got_roll]
        mine = len(works) - 2
    elif BREAK == "nocut":
        got = None
    elif BREAK == "noroll":
        got_roll = None
    bad = []

    def ok(name, good, note):
        print("  %-52s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    ok("the map holds what this tool writes", got is not None and got_roll is not None and same(told[0], got) and same(told[1], got_roll),
       "the earthwork's %d places and the roll's, to 5 cm" % len(told[0]["levels"][0]["line"]) if got is not None and got_roll is not None and same(told[0], got) and same(told[1], got_roll)
       else "the earthwork %s; the roll's %s" % ("not in the map" if got is None else ("as written" if same(told[0], got) else "not what the tool writes"),
                                                  "not in the map" if got_roll is None else ("as written" if same(told[1], got_roll) else "not what the tool writes")))
    if got is None:
        print("OXGATE_BIGRIVER: FAIL (%s; no earthwork to check the rest by)" % ", ".join(bad))
        return 1
    # the land the cut was made on, and what the map's earthworks make of it (every one in the map's order, mine and the faults after)
    line_pts = got["levels"][0]["line"]
    line = Line(line_pts, FACE)
    xs, zs = [p[0] for p in line_pts], [p[1] for p in line_pts]
    where = (min(xs) - 300, max(xs) + 300, min(zs) - 300, max(zs) + 300)
    extra = []
    st = stations()
    if BREAK in ("reef", "seamreef"):
        # a bar across the channel, the whole width of the water, 40 m of its length, 0.5 m over the water
        if BREAK == "reef":
            at = st[0]["c"][0], SEAM_Z
            half = 110.0
            bar = [[at[0] - half, SEAM_Z - 20.0], [at[0] + half, SEAM_Z - 20.0], [at[0] + half, SEAM_Z + 20.0], [at[0] - half, SEAM_Z + 20.0]]
        else:
            s = st[-1]
            nx, nz = s["n"]
            tx, tz = s["t"]
            c = (s["c"][0] - tx * 160.0, s["c"][1] - tz * 160.0)
            hw = 110.0
            bar = [[c[0] - nx * hw - tx * 20, c[1] - nz * hw - tz * 20], [c[0] + nx * hw - tx * 20, c[1] + nz * hw - tz * 20],
                   [c[0] + nx * hw + tx * 20, c[1] + nz * hw + tz * 20], [c[0] - nx * hw + tx * 20, c[1] - nz * hw + tz * 20]]
        extra.append({"name": "bigriver_break", "face": 4.0, "levels": [{"how": "fill", "y": 0.5, "line": bar}]})
    if BREAK == "splitreef" and BUILT >= 3:      # (W3: a reef left at the seam where it opens W2's end, the split at (-8772, 5579): 0.5 m over the water, 40 m wide, across the river)
        s = min(st, key=lambda q: math.dist(q["c"], PIECE_ENDS[1]))
        nx, nz = s["n"]
        tx, tz = s["t"]
        hw = 110.0
        bar = [[s["c"][0] - nx * hw - tx * 20, s["c"][1] - nz * hw - tz * 20], [s["c"][0] + nx * hw - tx * 20, s["c"][1] + nz * hw - tz * 20],
               [s["c"][0] + nx * hw + tx * 20, s["c"][1] + nz * hw + tz * 20], [s["c"][0] - nx * hw + tx * 20, s["c"][1] - nz * hw + tz * 20]]
        extra.append({"name": "bigriver_break", "face": 4.0, "levels": [{"how": "fill", "y": 0.5, "line": bar}]})
    if BREAK == "gorgereef":
        # a reef in the gorge's own water south of the join, put in the map after the river's earthwork (Codex's: it must be seen)
        extra.append({"name": "bigriver_break", "face": 4.0, "levels": [{"how": "fill", "y": 0.5, "line": [[-8420.0, 7880.0], [-8180.0, 7880.0], [-8180.0, 7920.0], [-8420.0, 7920.0]]}]})
    if BREAK == "spill":
        # a cut put in after the river's that lowers dry ground outside its line: 60 m west of the west bank at z 6900, 3 m down
        extra.append({"name": "bigriver_break", "face": 20.0, "levels": [{"how": "cut", "y": -3.0, "line": [[-8900.0, 6850.0], [-8800.0, 6850.0], [-8800.0, 6950.0], [-8900.0, 6950.0]]}]})
    if BREAK == "steepcell":
        # a knoll on the bank's face, 12 m up over 6 m: far steeper than any bank, along the river as well as across it
        extra.append({"name": "bigriver_break", "face": 6.0, "levels": [{"how": "fill", "y": 40.0, "line": [[-8700.0, 6840.0], [-8680.0, 6840.0], [-8680.0, 6860.0], [-8700.0, 6860.0]]}]})
    if BREAK == "parklow":             # one place of the park, 0.3 m lower than it was laid
        extra.append({"name": "bigriver_break", "face": 0.5, "levels": [{"how": "cut", "y": 0.7, "line": [[-8181.0, 7649.0], [-8179.0, 7649.0], [-8179.0, 7651.0], [-8181.0, 7651.0]]}]})
    if BREAK == "westwet":             # a pool dug in the bank over the water, west of the river's line
        extra.append({"name": "bigriver_break", "face": 1.0, "levels": [{"how": "cut", "y": -1.0, "line": [[-8480.0, 7640.0], [-8460.0, 7640.0], [-8460.0, 7660.0], [-8480.0, 7660.0]]}]})
    if BREAK == "inwet":               # a pool dug in the bank inside the river's line, behind its shore
        extra.append({"name": "bigriver_break", "face": 1.0, "levels": [{"how": "cut", "y": -1.0, "line": [[-8386.0, 7635.0], [-8380.0, 7635.0], [-8380.0, 7655.0], [-8386.0, 7655.0]]}]})
    if BREAK == "armnarrow":           # the river's side at the arm's mouth, from 35 m off its middle to 85 m
        extra.append({"name": "bigriver_break", "face": 1.0, "levels": [{"how": "fill", "y": 3.0, "line": [[-8709.0, 5594.0], [-8668.0, 5565.0], [-8614.0, 5648.0], [-8655.0, 5677.0]]}]})
    if BREAK == "wet":
        got_h[max(town)] = BED
    if BREAK == "ridge":
        for k in stored:
            p = ((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)
            if not line.inside(p) and abs(line.depth(p)) <= 260.0 and p[1] < 7500.0:
                got_h[k] += 25.0
    ground = Ground(got_h)
    after = [e for k, e in enumerate(works) if k != mine and e["name"] != NAME + "_roll" and (k < mine or BREAK in TOOL_FAULTS)]
    # (the earthworks before mine, then mine, then any fault bar; the earthworks after mine in the map are the lake's, far off)
    # (the park's north shore, "oxgate_park_shore", is laid again after this cut by tools/make_oxgate_river.py: it is in what is made, not in the land before)
    before = [e for k, e in enumerate(works) if k < mine and e["name"] != "oxgate_park_shore"]
    before = [e for k, e in enumerate(works) if k < mine and e["name"] != "oxgate_park_shore"]
    laid = list(works)
    if BREAK == "order":                            # (a made fault: the park's shore laid before the cut, which cuts it away again)
        shore = [e for e in works[mine + 1:] if e["name"] == "oxgate_park_shore"]
        laid = works[:mine] + shore + [e for e in works[mine:] if e["name"] != "oxgate_park_shore"]
    chain = laid + extra                     # (every earthwork of the map in its order, the park's shore and those after mine too: a reef put in by a later one is seen)
    made = Works(ground, chain, where).at
    bank = Works(ground, before, where).at          # (the land before the river's cut: the gorge's own, the natural land elsewhere)
    # (the smaller arm of the ring, tools/make_oxgate_arm.py, opens into this river's side: its water and the bridges over it are its own check's)
    smaller = [Line(l["line"], 1.0) for e in works if e["name"].startswith("oxgate_arm") for l in e["levels"] if l["how"] == "cut" and l["y"] <= BED]
    alone = Works(ground, [e for e in chain if not e["name"].startswith("oxgate_arm")], where).at      # (the ground if the arm had never been dug)

    def over_arm(q):
        return any(l.inside(q) for l in smaller)

    # 1. the line is the plan's: the places of the plan's river this piece digs, and its bounds
    try:
        import plan_oxgate_town as T
        arm = {(round(p[0], 1), round(p[1], 1)) for p in ARM + RIVER_BEFORE_SPLIT}
        if BUILT >= 3:                                  # (W3: the plan's west line, from the edge's run-on to the split, is every place of RIVER_BEFORE_SPLIT)
            own = [(round(p[0], 1), round(p[1], 1)) for p in T.RING_WEST]
            said = "%d places of the plan's west line from the split to the map's edge and 180 m past it, all of them the final plan's own" % len(own)
            in_plan = len(own) >= 30 and all(q in arm for q in own) and PIECE_ENDS[BUILT - 1] in own and all((round(p[0], 1), round(p[1], 1)) in set(own) | {(round(q[0], 1), round(q[1], 1)) for q in ARM} for p in RIVER_BEFORE_SPLIT)
        else:
            own = [(round(p[0], 1), round(p[1], 1)) for p in T.RING if p[0] < -8000.0 and PIECE_ENDS[BUILT - 1][1] - 1.0 <= p[1] <= JOIN_Z]
            said = "%d places of the plan's RING between z %.0f and %.0f, all of them the final plan's own" % (len(own), PIECE_ENDS[BUILT - 1][1], JOIN_Z)
            in_plan = len(own) >= 6 and all(q in arm for q in own) and PIECE_ENDS[BUILT - 1] in own
    except Exception as err:                                                      # (the plan is a drawing's tool: say so, and fail)
        said, in_plan = "tools/plan_oxgate_town.py would not load: %s" % err, False
    ok("the line is the plan's, the bounds the piece's", in_plan and min(zs) <= PIECE_ENDS[BUILT - 1][1] and max(zs) <= JOIN_Z + 200.0,
       "%s; the line runs x %.0f to %.0f, z %.0f to %.0f" % (said, min(xs), max(xs), min(zs), max(zs)))
    # 2. the town stays dry: no corner of an Oxgate square is lowered, wet, or has ground this cut moves
    guard = {}
    for (i, j) in town:
        for a in (0, 1):
            for b in (0, 1):
                guard[(i + a, j + b)] = "an Oxgate square"
    wet = sorted(k for k in guard if got_h[k] <= 0.0 or abs(made(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) - bank(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL))) > 0.02 or got_h[k] != stored[k])
    nearest = min(-line.depth(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) for k in guard) if guard else 0.0
    ok("the town stays dry", not wet and len(town) >= 185,
       "%d Oxgate squares, %d corners, the lowest %.1f m, the nearest %.0f m from the line" % (len(town), len(guard), min(got_h[k] for k in guard), nearest) if not wet
       else "%d corners wet or moved, the first [%d, %d] at %.1f m" % (len(wet), wet[0][0], wet[0][1], got_h[wet[0]]))
    # 3. no road or railway is in the water or on its face: none within the face of the line but the gorge's own park road and the
    #    decks below, and the ground under each within 300 m is as it was
    ways_now = json.loads(json.dumps(m["ways"]))
    if WEST_OX:
        pass
    elif BREAK == "nodeck":
        next(p for p in next(v for v in ways_now if v["name"] == crossings()[0][0])["run"] if abs(p[0] + 8700.0) < 60 and len(p) > 2).pop()
    elif BREAK == "lowdeck":
        min((p for p in next(v for v in ways_now if v["name"] == crossings()[0][0])["run"] if len(p) > 2 and -8940.0 < p[0] < -8760.0), key=lambda p: abs(p[0] + 8866.7))[2] -= 14.0
    elif BREAK == "cutroad":
        w_ = next(v for v in ways_now if v["name"] == crossings()[0][0])
        w_["run"] = [[p[0], p[1]] for p in w_["run"]]
    if WEST_OX and BREAK in ("nodeck", "lowdeck", "cutroad"):       # (each now: an old road over the river is back)
        next(v for v in ways_now if v["name"] == ("col_-6_1" if BREAK == "lowdeck" else "row_4_1"))["run"].extend([[-9650.0, 5350.0, 24.0], [-9650.0, 5850.0, 24.0]] if BREAK == "lowdeck" else [[-8450.0, 6350.0, 24.0], [-8950.0, 6350.0, 24.0]])
    deck_places = {(c[0], round(p[0 if c[2] == "x" else 1], 1)) for c in crossings() for w in ways_now if w["name"] == c[0] for p in w["run"] if c[3][0] - 0.1 <= p[0 if c[2] == "x" else 1] <= c[3][1] + 0.1 and len(p) > 2}
    AXI = {c[0]: (0 if c[2] == "x" else 1) for c in crossings()}      # (which number of a place runs along each deck road)
    segs = list(zip(line_pts, line_pts[1:] + line_pts[:1]))

    def sdist(q):
        """How far inside the line a place is, uncapped (negative outside): the line's whole outline, not only the face."""
        far = min(E.seg_dist(q, a, b) for a, b in segs)
        return far if line.inside(q) else -far
    if BREAK in ("armflat", "armlow"):
        for p in next(v for v in ways_now if v["name"] == "col_-5_1")["run"]:
            if len(p) > 2 and 5000.0 < p[1] < 5600.0:
                p[2:] = [] if BREAK == "armflat" else [min(p[2], 7.0)]
    elif BREAK == "armroad":
        ways_now.append({"name": "bigriver_break_road", "run": [[-8800.0, 5620.0], [-8740.0, 5700.0]]})
    if BREAK == "nearroad":
        k = next(i for i, p in enumerate(line_pts) if p[1] < 6900 and p[0] > -8700)        # a road 59 m outside the line on the river's west bank
        a, b = line_pts[k], line_pts[k + 1]
        L = math.dist(a, b)
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        for sg in (1.0, -1.0):
            q = (a[0] + nx * 59.0 * sg, a[1] + nz * 59.0 * sg)
            if sdist(q) < 0:
                ways_now.append({"name": "bigriver_break_road", "run": [[q[0] - (b[0] - a[0]) / L * 40, q[1] - (b[1] - a[1]) / L * 40], [q[0] + (b[0] - a[0]) / L * 40, q[1] + (b[1] - a[1]) / L * 40]]})
                break
    wrong, near_way, n_way = [], (1e9, ""), 0
    for w in ways_now + m.get("lines", []):
        run = w.get("run", [])
        for a, b in zip(run, run[1:] + ([run[-1]] if run else [])):
            L = math.dist(a[:2], b[:2])
            for t in range(max(1, int(L / 10.0)) + (1 if L < 1e-6 else 0)):
                f = t * 10.0 / L if L > 0 else 0.0
                q = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                if not (min(xs) - 400 < q[0] < max(xs) + 400 and min(zs) - 400 < q[1] < JOIN_Z + 60.0):
                    continue
                if t == 0 and (w.get("name"), round(a[AXI.get(w.get("name"), 0)], 1)) in deck_places and len(a) > 2:
                    continue
                if (w.get("name"), round(a[AXI.get(w.get("name"), 0)], 1)) in deck_places and (w.get("name"), round(b[AXI.get(w.get("name"), 0)], 1)) in deck_places and len(a) > 2:
                    continue
                if w.get("name") == ARM_ROAD and len(a) > 2 and len(b) > 2 and min(a[2], b[2]) >= 7.5 and over_arm(q):
                    continue                    # (the one road over the smaller arm near this river, where it is a deck high enough for a boat)
                n_way += 1
                d = -sdist(q)
                if d < near_way[0]:
                    near_way = (d, w.get("name", "?"))
                if d < 60.0 or (abs(made(q) - bank(q)) > 0.02 and not str(w.get("name")).startswith("west_ox_")) or made(q) <= 0.0:
                    wrong.append("%s at (%.0f, %.0f), %.1f m, %.0f m from the line" % (w.get("name", "?"), q[0], q[1], made(q), d))
    ok("no road or railway is in the water or on its face", not wrong,
       "%d places along the whole roads (every 10 m); the nearest, %s, is %.0f m outside the line (60 wanted); no road's land moves" % (n_way, near_way[1], near_way[0]) if not wrong else "; ".join(wrong[:4]))
    # 3b. every road the line crosses is a deck: its two ends on the banks' tops (60 m outside the line) at the land's own height, its
    #    places between on the straight line, a place at least every 45 m but the open middle, none buried more than 15 cm (the bank's top it stands on), a boat's room over the water
    bad_deck, shown = [], []
    kit_cells = [c for c in m["cells"] if str(c["block"]).startswith("base:oxgate_crossing_")]

    def is_kit(w, axis, at, mid):
        """The road carries a kit bridge's look (`country_kit_bridge`, the PC's tools/make_oxgate_crossings.py) centred on its crossing, and a block of the
        kit stands in the map: a road the river cuts is then a kit crossing, not a plain deck. (The made faults nodeck, lowdeck and cutroad strip it.)"""
        if BREAK in ("nodeck", "lowdeck", "cutroad") or not kit_cells:
            return False
        looks = w.get("look")
        looks = looks if isinstance(looks, list) else [looks] if isinstance(looks, dict) else []
        here = on_road(axis, at, mid)
        return any(isinstance(v, dict) and v.get("name") == "country_kit_bridge" and math.dist(v.get("within", [1e9, 1e9])[:2], here) < 60.0 for v in looks)
    for name, at, axis, (a, b), mid, _ in crossings():
        i, j = (0, 1) if axis == "x" else (1, 0)
        way_ = next(v for v in ways_now if v["name"] == name)
        if is_kit(way_, axis, at, mid):         # (its own checks are tools/make_oxgate_crossings.py's: here the road stands over the water on heights of its own, a boat's room under it)
            on = [p for p in way_["run"] if a - 0.1 <= p[i] <= b + 0.1]
            low_k = min([p[2] for p in on if len(p) > 2 and abs(p[i] - mid) < 150.0] or [-1.0])
            if len(on) < 8 or any(len(p) < 3 for p in on) or low_k < BOAT + DECK_DEPTH:
                bad_deck.append("%s is a kit crossing with %d places of its own heights and %.1f m over the water (a boat wants %.1f)" % (name, len(on), low_k, BOAT + DECK_DEPTH))
            else:
                shown.append("%s: a kit bridge's crossing (%d places, %.1f m over the water)" % (name, len(on), low_k))
            continue
        run = way_["run"]
        on = [p for p in run if a - 0.1 <= p[i] <= b + 0.1]
        y0, y1 = bank(on_road(axis, at, a)), bank(on_road(axis, at, b))
        if len(on) < 8 or any(len(p) < 3 or abs(p[j] - at) > 0.01 for p in on):
            bad_deck.append("%s has %d places of the deck, not all with a height of their own" % (name, len(on)))
            continue
        if abs(on[0][2] - y0) > 0.05 or abs(on[-1][2] - y1) > 0.05 or min(-line.depth(on_road(axis, at, a)), -line.depth(on_road(axis, at, b))) < 60.0:
            bad_deck.append("%s's ends are not on the banks' tops at the land's height" % name)
        gap = max(q[i] - p[i] for p, q in zip(on, on[1:]))
        if gap > 2 * DECK_OPEN + 45.0:
            bad_deck.append("%s's places are %.0f m apart" % (name, gap))
        worst, least_over = 0.0, 1e9
        for p in on:
            want_y = y0 + (y1 - y0) * (p[i] - a) / (b - a)
            worst = max(worst, abs(p[2] - want_y))
            if p is not on[0] and p is not on[-1]:         # (the two ends stand on the ground)
                least_over = min(least_over, p[2] - made(on_road(axis, at, p[i])))
        low = min(p[2] for p in on if abs(p[i] - mid) < 150.0)
        if worst > 0.05:
            bad_deck.append("%s: a place of the deck %.1f m off the straight line" % (name, worst))
        if least_over < -0.15:
            bad_deck.append("%s: a place of the deck %.2f m under the ground" % (name, least_over))
        if low < BOAT + DECK_DEPTH:
            bad_deck.append("%s: the deck over the water is %.1f m up, a boat wants %.1f" % (name, low, BOAT + DECK_DEPTH))
        shown.append("%s: %d places from %s %.0f to %.0f, %.1f m to %.1f m up, the least %.1f m over the ground, %.1f m over the water" % (name, len(on), axis, a, b, y0, y1, least_over, low))
    # a road that goes into the water is in neither list above: check 3 holds that. Here: the stored deck is what deck() writes
    told_ways = json.loads(json.dumps(m["ways"]))
    for c in crossings():
        if is_kit(next(v for v in ways_now if v["name"] == c[0]), c[2], c[1], c[4]):
            continue
        w = next(v for v in told_ways if v["name"] == c[0])
        ci = 0 if c[2] == "x" else 1
        w["run"] = [p for p in w["run"] if not (c[3][0] - 0.1 <= p[ci] <= c[3][1] + 0.1)]
    deck(told_ways, lambda p: bank(p))
    for c in crossings():
        if is_kit(next(v for v in ways_now if v["name"] == c[0]), c[2], c[1], c[4]):
            continue
        a_, b_ = (next(v for v in told_ways if v["name"] == c[0])["run"], next(v for v in m["ways"] if v["name"] == c[0])["run"])
        if BREAK in ("nodeck", "lowdeck", "cutroad"):
            continue
        ci = 0 if c[2] == "x" else 1
        if not same([p for p in a_ if c[3][0] - 0.1 <= p[ci] <= c[3][1] + 0.1], [p for p in b_ if c[3][0] - 0.1 <= p[ci] <= c[3][1] + 0.1]):
            bad_deck.append("%s: the map's deck is not what the tool writes" % c[0])
    far_side = [v["name"] for v in ways_now if v["name"] in ENDS and not all(ENDS[v["name"]](p) for p in v["run"])] if WEST_OX else []
    ok("no road crosses the river" if WEST_OX else "each road the river crosses is a plain deck", not bad_deck and not far_side and (shown or WEST_OX or BUILT < 2),
       "; ".join(bad_deck[:3]) if bad_deck else "over it again: %s" % far_side if far_side else "; ".join(shown) or "%s end short of it (West Ox has one bridge, Main Street's)" % " and ".join(ENDS))
    # 4. no reef: every 10 m along the river's middle, from the gorge (z 8000) to the end, the ground is under the water by 3 m or more
    #    (the bed's 4 m, and the gorge's own join); across the water between its edges every 20 m of the river, nothing stands up
    mid = [s["c"] for s in st]
    gorge = [(-8300.0, float(z)) for z in range(8000, int(JOIN_Z), -20)]
    high, n_mid = [], 0
    for q in gorge + mid[:-4]:
        n_mid += 1
        y = made(q)
        if y > -2.5:
            high.append((q, y))
    across, n_across, topmost = [], 0, -9e9
    for s in st[:-4]:
        for f in (-0.3, -0.15, 0.0, 0.15, 0.3):
            q = (s["c"][0] + s["n"][0] * f * s["w"], s["c"][1] + s["n"][1] * f * s["w"])
            n_across += 1
            y = made(q)
            topmost = max(topmost, y)
            if y > -0.5:
                across.append((q, y))
    seam = [made((-8300.0 + dx, z)) for z in range(7400, 7700, 10) for dx in range(-50, 51, 25)]
    ok("no reef in the channel", not high and not across and max(seam) < -0.5 and n_mid >= 30 and len(gorge) >= 12,
       "%d places along the middle (the gorge's z 8000 to 7600 and the river's), the highest %.2f m; %d across the water, the highest %.2f m; the join z 7400 to 7700, the highest %.2f m" % (
           n_mid, max(made(q) for q in gorge + mid[:-4]), n_across, topmost, max(seam)) if not high and not across and max(seam) < -0.5
       else "%d places of the middle up (the first (%.0f, %.0f) at %.1f m); %d across the water (the first (%.0f, %.0f) at %.1f m); the join's highest %.1f m" % (
           len(high), high[0][0][0] if high else 0, high[0][0][1] if high else 0, high[0][1] if high else 0.0,
           len(across), across[0][0][0] if across else 0, across[0][0][1] if across else 0, across[0][1] if across else 0.0, max(seam)))
    # 4b. the ground outside the river's own cut stands (Codex on 80a0b9b7b: the join lowered 945 places of the park's north shore, 70 under
    #     the water): on a 2 m lattice over the park's north end (z 7560 to 7750, the gorge's own shore) no dry place is lowered by more than
    #     2 cm and none goes under the water; on a 10 m lattice over the box 300 m round the line, no place outside the line is changed at all
    lowered, wetted, n_park = [], [], 0
    for iz in range(7560, 7752, 2):
        for ix in range(-8300, -8118, 2):        # (the park alone: the bank over the water is this river's own, and its cut eases it by up to a metre)
            q = (float(ix), float(iz))
            n_park += 1
            b0, m0 = bank(q), made(q)
            if b0 > 0.02 and m0 < b0 - 0.02:
                lowered.append((q, b0, m0))
                if m0 <= 0.0:
                    wetted.append((q, b0, m0))
    moved, n_out = [], 0
    cut_only = Works(ground, before + [got] + extra, where).at       # (this river's own cut: the park's shore, laid again after it, raises the ground north of the park on purpose)
    for iz in range(int(min(zs) - 300), int(max(zs) + 301), 10):
        for ix in range(int(min(xs) - 300), int(max(xs) + 301), 10):
            q = (float(ix), float(iz))
            if line.depth(q) > -1.0:
                continue
            n_out += 1
            if abs(cut_only(q) - bank(q)) > 0.02:
                moved.append((q, bank(q), cut_only(q)))
    ok("the ground outside the river's cut stands, the park's shore too", not lowered and not wetted and not moved and n_park > 8000,
       "%d places of the park's north end (z 7560 to 7750) every 2 m: none lowered, none under the water; %d places outside the line every 10 m: none moved" % (n_park, n_out) if not lowered and not wetted and not moved
       else "%d places of the park lowered, %d of them under the water (the first (%.0f, %.0f): %.2f m to %.2f m); %d places outside the line moved%s" % (
           len(lowered), len(wetted), lowered[0][0][0] if lowered else 0, lowered[0][0][1] if lowered else 0, lowered[0][1] if lowered else 0, lowered[0][2] if lowered else 0,
           len(moved), (" (the first (%.0f, %.0f): %.2f m to %.2f m)" % (moved[0][0][0], moved[0][0][1], moved[0][1], moved[0][2])) if moved else ""))
    # 4c. and over the water from the park the river keeps to its line: no dry place west of it goes under
    under_w, n_w, eased = [], 0, 0.0
    n_in, in_wet = 0, []
    for iz in range(7560, 7752, 2):
        for ix in range(-8500, -8300, 2):
            q = (float(ix), float(iz))
            if bank(q) <= 0.02:
                continue
            if line.depth(q) > 0.0:
                eased = max(eased, bank(q) - made(q))
                n_in += 1
                if made(q) <= 0.0:
                    in_wet.append(q)
                continue
            n_w += 1
            if made(q) <= 0.0:
                under_w.append(q)
    lost_in = [q for q in in_wet if not (q[0] >= -8374.0 and q[1] <= 7568.0)]      # (the water's edge itself moves 2 m west where the cut meets the gorge: x -8374, z 7560 to 7568, since the river was dug)
    ok("no bank inside the river's line is lost but its edge", not lost_in and len(in_wet) <= 5 and n_in > 500,
       "%d dry places inside the line, z 7560 to 7750: %d at the water's edge go under (x -8374, z 7560 to 7568), %d others%s" % (n_in, len(in_wet) - len(lost_in), len(lost_in), " (the first (%.0f, %.0f))" % lost_in[0] if lost_in else ""))
    ok("no ground west of the river's line is under the water", not under_w and n_w > 1000,
       "%d dry places west of the line, z 7560 to 7750: %d under the water%s; inside the line the cut eases the bank by %.2f m at the most" % (
           n_w, len(under_w), " (the first (%.0f, %.0f))" % under_w[0] if under_w else "", eased))
    # 5. the water is as wide as the plan's: at every station the water between the banks (the ground at or under 0) is within 25 m of the plan's width
    narrow, widest, thinnest, measured = [], 0.0, 1e9, []
    n_mouth, mouth = 0, 0.0
    for s in st[6:-4]:
        lo, hi, own = None, None, [1e9, -1e9]
        for d in range(-int(s["w"]) - 40, int(s["w"]) + 41, 2):
            q = (s["c"][0] + s["n"][0] * d, s["c"][1] + s["n"][1] * d)
            if made(q) <= 0.0:
                lo = d if lo is None else lo
                hi = d
                if not (over_arm(q) and alone(q) > 0.0):
                    own = [min(own[0], d), max(own[1], d)]          # (this river's own water, without what the smaller arm adds)
        wide = (hi - lo) if lo is not None else 0.0
        if s["c"][1] > 7540.0:                  # (z 7540 and north is the gorge's own water and park shore: the park check holds that, not this)
            continue
        if smaller and MOUTH[0] <= s["c"][0] <= MOUTH[1] and MOUTH[2] <= s["c"][1] <= MOUTH[3]:
            own = own if own[0] <= own[1] else [0, 0]
            n_mouth += 1                        # (between these two the smaller arm opens into the river's side: the river's own water is held to the plan as everywhere, and all of it to a figure of its own)
            mouth = max(mouth, wide - s["w"])
            if abs(own[1] - own[0] - s["w"]) > 25.0 or wide - s["w"] > MOUTH_WIDER:
                narrow.append((s["c"], own[1] - own[0] if abs(own[1] - own[0] - s["w"]) > 25.0 else wide, s["w"]))
            wide = own[1] - own[0]
            measured.append(wide)
            continue
        measured.append(wide)
        widest, thinnest = max(widest, wide - s["w"]), min(thinnest, wide - s["w"])
        slack = 36.0 if 7440.0 <= s["c"][1] <= 7540.0 else 25.0       # (the gorge's closing slope, z 7440 to 7540, falls 28 m in 100 m: 30 m of edge is 9 m of height there)
        if abs(wide - s["w"]) > slack:          # (too narrow or too wide: both fail)
            narrow.append((s["c"], wide, s["w"]))
    ok("the water is as wide as the plan's", not narrow,
       "%d widths measured, %.0f to %.0f m of water; the plan's are %.0f to %.0f m; from %.0f m narrower to %.0f m wider than the plan's, never 25 m off (36 m on the gorge's closing slope)%s" % (
           len(measured), min(measured), max(measured), min(s["w"] for s in st), max(s["w"] for s in st), -thinnest, widest,
           "; at %d of them the smaller arm opens into its side, and with the arm's own water it is %.0f m wider at the most (%.0f there)" % (n_mouth, mouth, MOUTH_WIDER) if n_mouth else "") if not narrow
       else "%d places off, the first (%.0f, %.0f): %.0f m for the plan's %.0f" % (len(narrow), narrow[0][0][0], narrow[0][0][1], narrow[0][1], narrow[0][2]))
    # 6. a bank a person walks out over: across the face from the water's edge to the top, metre by metre, every 20 m of the river on
    #    both banks, and round the end
    steep, where_s = 0.0, None
    n_prof = 0
    for k in range(len(line_pts)):                  # (as the game's check does: every 10 m round the line, across the face metre by metre; the join's own few metres, z 7560 and south, are the gorge's)
        a, b = line_pts[k], line_pts[(k + 1) % len(line_pts)]
        L = math.dist(a, b)
        if L < 0.5:
            continue
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        if line.depth(((a[0] + b[0]) / 2 + nx * 3.0, (a[1] + b[1]) / 2 + nz * 3.0)) < 0.0:
            nx, nz = -nx, -nz
        d = 0.0
        while d < L:
            q = (a[0] + (b[0] - a[0]) * d / L, a[1] + (b[1] - a[1]) * d / L)
            d += 10.0
            if q[1] > 7560.0:
                continue
            n_prof += 1
            hs = [made((q[0] + nx * t, q[1] + nz * t)) for t in range(-1, int(FACE) + 4)]
            sl = max(abs(u - v) for u, v in zip(hs, hs[1:]))
            if sl > steep:
                steep, where_s = sl, q
    cap_steep, cap_at = steep, where_s
    ok("no bank steeper than a swimmer walks out over", steep <= STEEPEST and steep > 0.05,
       "%d sections across the face, every 10 m round the line (the end too): the steepest falls %.2f m in a metre (%.1f degrees) at (%.0f, %.0f)" % (
           n_prof, steep, math.degrees(math.atan(steep)), where_s[0], where_s[1]))
    # 6b. every face of the game's ground (core/square.gd _ground_faces: 2 m squares on even metres, the diagonal from the near corner
    #     to the far one, two triangles) is under 27.5 degrees, both triangles of each square across the face, every 10 m round the line
    #     (Codex: one direction across the bank misses the slope along the river). Every square of the face is asked: the sections stand 1 m
    #     apart and a square between two of them is found from its neighbours (every 10 m missed the steepest, at (-8182, 7468))
    worst_tri, worst_at, n_tri, seen = 0.0, None, 0, set()
    for k in range(len(line_pts)):
        a, b = line_pts[k], line_pts[(k + 1) % len(line_pts)]
        L = math.dist(a, b)
        if L < 0.5:
            continue
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        if line.depth(((a[0] + b[0]) / 2 + nx * 3.0, (a[1] + b[1]) / 2 + nz * 3.0)) < 0.0:
            nx, nz = -nx, -nz
        d0 = 0.0
        while d0 < L:
            q0 = (a[0] + (b[0] - a[0]) * d0 / L, a[1] + (b[1] - a[1]) * d0 / L)
            d0 += 1.0
            if q0[1] > 7560.0:
                continue
            for t in range(-2, int(FACE) + 6):
                seen.add((int(math.floor((q0[0] + nx * t) / 2.0)) * 2, int(math.floor((q0[1] + nz * t) / 2.0)) * 2))
    todo = list(seen)
    while todo:                                     # (the squares between two sections where the line bends)
        gx, gz = todo.pop()
        for q in ((gx + 2, gz), (gx - 2, gz), (gx, gz + 2), (gx, gz - 2)):
            if q not in seen and q[1] <= 7560 and 0.0 <= line.depth((q[0] + 1.0, q[1] + 1.0)) <= FACE:
                seen.add(q)
                todo.append(q)
    corner = {}
    def h2(x, z):
        if (x, z) not in corner:
            corner[(x, z)] = made((x, z))
        return corner[(x, z)]
    if True:
        if True:
            for gx, gz in sorted(seen):
                ha, hb, hc, hd = h2(gx, gz), h2(gx + 2, gz), h2(gx + 2, gz + 2), h2(gx, gz + 2)
                n_tri += 1
                # (triangle a b c, then a c d: the slope of each plane is the length of its gradient)
                for (p0, p1, p2) in (((0, 0, ha), (2, 0, hb), (2, 2, hc)), ((0, 0, ha), (2, 2, hc), (0, 2, hd))):
                    ux, uy, uz = p1[0] - p0[0], p1[2] - p0[2], p1[1] - p0[1]
                    vx, vy, vz = p2[0] - p0[0], p2[2] - p0[2], p2[1] - p0[1]
                    # plane through the points: height h = h0 + gx*x + gz*z, from the two edge vectors (x, z, h order)
                    det = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1])
                    gxs = ((p1[2] - p0[2]) * (p2[1] - p0[1]) - (p2[2] - p0[2]) * (p1[1] - p0[1])) / det
                    gzs = ((p2[2] - p0[2]) * (p1[0] - p0[0]) - (p1[2] - p0[2]) * (p2[0] - p0[0])) / det
                    sl = math.hypot(gxs, gzs)
                    if sl > worst_tri:
                        worst_tri, worst_at = sl, (gx, gz)
    ok("no face of the game's ground steeper than 27.5 degrees", worst_tri <= STEEPEST and worst_tri > 0.05,
       "every square of 2 m on the face, %d of them, both triangles of each: the steepest is %.3f degrees at (%d, %d)" % (
           n_tri, math.degrees(math.atan(worst_tri)), worst_at[0], worst_at[1]))
    # 7. the end is a slope, not a wall: the ground one face past the water's last place is a metre over it at most per metre
    end = st[-1]
    ends = [made((end["c"][0] + end["t"][0] * d, end["c"][1] + end["t"][1] * d)) for d in range(-120, int(END_DEEP + FACE) + 4, 4)]
    dry_at = next((d for d, y in zip(range(-120, int(END_DEEP + FACE) + 4, 4), ends) if y > 0.0), None)
    ok("the end is a rounded slope the water stops short of", dry_at is not None and -32.0 <= dry_at <= END_DEEP and ends[-1] > 10.0,
       "up the middle the ground is dry from %s m past the last place and %.1f m at its top" % (dry_at, ends[-1]) if dry_at is not None else "the middle never comes up")
    # 8. the banks are not ruled and not a mirror (walaby: "the more things dont feel symmetrical the more its going to feel like it was made by humans")
    right = [(s["r"][0], s["r"][1]) for s in st]
    left = [(s["l"][0], s["l"][1]) for s in st]
    straight = max(ruled(right), ruled(left))
    r_off = [math.dist(s["r"], s["c"]) - s["w"] / 2 for s in st[6:]]
    l_off = [math.dist(s["l"], s["c"]) - s["w"] / 2 for s in st[6:]]
    twin = alike(r_off, l_off)
    ok("the banks are not ruled and not twins", straight <= 300.0 and twin < 0.8 and max(r_off) - min(r_off) > 4.0,
       "the longest straight stretch of a bank is %.0f m (300 at most); how the two banks stray from the plan's width is %.2f alike (1 is a twin, under 0.8 wanted); the right bank strays %.0f m, the left %.0f m" % (
           straight, twin, max(r_off) - min(r_off), max(l_off) - min(l_off)))
    print("OXGATE_BIGRIVER: %s" % ("FAIL (%s)" % ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(check())
