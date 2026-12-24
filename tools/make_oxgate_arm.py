#!/usr/bin/env python3
"""Oxgate's smaller arm of water, S1 to S8 (job cards docs/cards/R04 to R11), dug a piece at a time from the lake upstream.

    python tools/make_oxgate_arm.py                 checks the map as stored (OXGATE_ARM: PASS / FAIL)
    python tools/make_oxgate_arm.py --break=NAME    a made fault, which must FAIL:
      made in a copy of the map, the tool left right (what a stale or damaged region.json looks like):
        whole (a cut road left lying across the water), open (one end of a cut road without its barricades),
        reef (a bar of land left across the mouth, where the arm opens the lake's shore),
        lip (the filled ground at the bridges' last corners dug 0.5 m under the road), nocut (the arm's cut gone), nowall (the walls' ground left out: the water stops at the first bend), noroll (its second earthwork, that takes the land's roll out along it, gone),
        short (the walls' bed ends 2 m past them and not 3: the outermost metre is shallower), turned (one square of wall half round),
        bump (a hump of land on the bank straight ahead of the far end),
        ridge (the land along the arm stands 20 m higher: a bank too steep to walk),
        wet (a corner of an Oxgate square lowered to the bed)
      made in the tool (the map is built from it, not read):
        nofill (the ground not filled up to the road past the bridges' ends), nopath (no path beside the walls' falling ends), dry (the bed raised over the water), steep (a 20 m face: a bank nobody walks out over),
        ruled (both shores straight from the arm's first place to its last), mirror (one shore the other's twin)

tools/make_region.py reads it: lower() comes after the lake's, earthworks() after the lake's in the list, cut_roads() after
every road is laid, cells() in the list of blocks. The map it writes (mods/base/maps/region.json) is generated: when two
branches both change it, merge them and run `python3 tools/make_region.py` again, never merge the file by hand.

The middle line and the width of the water are the ring's own (docs/cards/data/oxgate_ring.json); its places run the way the
water flows, and the pieces are dug the other way, so the line here runs from the lake up.

How it is made:
  1. A stretch between natural banks is one bare earthwork (core/earthworks.gd): one level cut to the bed (BED), the land
     coming down to it over FACES metres inside the line. The water's edge lies where the cut passes 0, so the line stands off
     the middle by half the water's width and as far again as the face takes to come down from the land there to the water.
     The mouth's face is the lake's, 66 m; upstream it is 88 m, one face all the way, so that the bank stays under 27.5
     degrees where the land climbs to 23 m. Each bank wanders a few metres more by itself, so neither is ruled nor the other's twin.
  2. Its second, `_roll`, moves no ground: it takes the land's roll out within ROLL_FACE of the line, as the lake's does, so
     the bank is the cut's alone.
  3. An end is round: the two banks close in a half circle past the last place, the same slope as the banks. The next piece
     opens it.
  4. No corner of the map's squares goes down. The lake lowers a corner only where the 200 m of ground round it is bed, and
     the arm is never that wide: a lowered corner would move dry land. So the far country, drawn from the corners alone, does
     not show the arm; the ground near a player, the water and the maps do.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
RING = os.path.join(ROOT, "docs", "cards", "data", "oxgate_ring.json")
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import make_oxgate_arm_bridges  # noqa: E402  (which roads a bridge carries over the arm)
import check_earth as E  # noqa: E402  (the land between corners, as the game makes it, and a line's inside)

IN_THE_MAP = True       # The arm's water, put in the map by tools/make_region.py.
NAME = "oxgate_arm"     # Earthworks of the arm are named oxgate_arm_* (the lake's are oxgate_water_*).
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
TOOL_FAULTS = ("dry", "steep", "ruled", "mirror", "nopath", "nofill")
MAP_FAULTS = ("whole", "open", "reef", "lip", "nocut", "nowall", "noroll", "short", "turned", "bump", "step", "heap", "sums", "ridge", "wet")

CELL = 100.0
BED = 0.5 if BREAK == "dry" else -4.0           # the water's bed (the ring's own, and the lake's)
FACES = {"mouth": 66.0, "north": 88.0}          # the land comes down to the bed over this, inside the line: the mouth's as the lake's; wider upstream, where the land climbs to 23 m
if BREAK == "steep":
    FACES = {name: 20.0 for name in FACES}
FILL_FACE, FILL_UP, FILL_STEP, FILL_DEEP = 6.0, 0.40, 1.0, 15.0      # the ground filled up to a road at a bridge's end: low steps, one FILL_STEP under the other down to FILL_DEEP, 0.40 m down for each metre out, each with this face
END_DROP = 0.3                                  # a road past a bridge's end stands no more than this over the ground beside it
ROLL_FACE = 24.0                                # the land's roll comes out over this many metres inside the line
TONGUE = 426.4                                  # the land between the arm and today's river, waterline to waterline, as first dug (the card asks for 430): no later cut may narrow it
RAMP_BLEND = 2.0                                # a ramp's sides run out over this many metres (core/earthworks.gd)
ROLL_Y = 200.0                                  # ... its level a cut so high that it moves no ground
STEEPEST = math.tan(math.radians(27.5))         # no natural bank steeper (the cards)
MOUTH_ON = [(-2084.0, 8190.0), (-2058.0, 8222.0)]     # the mouth's line goes on past its last place, bending with the lake's bank, until all of its round end lies in the lake's own bed
# The stretches between natural banks: (name, the ring's stretch, from, to: the end nearer the lake first). A stretch grows at
# its far end as the pieces are dug.
MOUTH, NORTH = "mouth", "north"
NATURAL = {MOUTH: ("smaller arm, mouth", (-2100.0, 8150.0), (-2085.0, 8000.0)),
           NORTH: ("smaller arm, north and east", (-2085.0, 7119.9), (-8771.0, 5577.0))}
# The stretch between concrete walls: straight, along one line of the squares' own 2 m steps, so the game's ground stands true to it.
WALLS = {
    "x": -2085.0, "z": (7125.0, 8000.0),        # its middle line, and from where to where along it the walls stand
    "half": 20.0,                               # half the water's width: the wall's face
    "back": 23.0, "face": 2.0,                  # behind the wall the ground drops to the bed between 23 and 21 m from the middle, the steepest the game's 2 m steps make; the wall's own model (art/oxgate_arm_wall.py) stands before it and its coping reaches over it
    "top": 4.0, "walk": 25.0,                   # the ground behind it, level with the coping out to here
    "slope": 39.0,                              # and the slope over that comes up to the land's own height here: 45 degrees at its steepest where the land is 13 m, so a person climbs it
    "past": 3.0,                                # the channel's bed goes on this far past the walls' ends (its face is 2 m and the ground's corners are 2 m apart, on the even metres): full depth from the walls' first metre to their last
    "end": 25.0, "low": 1.5, "coping": 4.1, "reach": 3.5,       # the last piece of each wall: how long, and its walk's height at its very end, from the coping's; how far back the walk reaches from the wall's face
    "path": (24.0, 2.0),                        # beside that falling walk the ground is a path at its height, this far from the middle and this wide: no gap under the slab, no bank over it
    "short": 10.0,                              # the slope begins this far inside the walls' two ends, where the natural bank has come down to it
}
SECTION = 25.0                                  # one piece of the wall
STAIR_AT = {1.0: 25.0, -1.0: -25.0}             # a stair on each side in every whole square, this far north or south of its middle: a way out every 100 m on each side
BLOCK = "oxgate_arm_walls_%s"                   # the walls' block scenes: "mid" for a whole square, "south" and "north" for the two ends
SCENES = os.path.join(ROOT, "mods", "base", "blocks")
# The roads the arm cuts, from the lake up: the road, where it crosses, its two ends (corners of the squares, clear of the bank), which
# of its two parts takes a name of its own (the shorter), and that name. A road is cut once the arm is dug as far as its crossing.
# A road with a bridge over the arm is not here: tools/make_oxgate_arm_bridges.py has all six.
ROADS = [
]
CLOSED = "oxgate_arm_closed"                    # the one block at every end: barricades and a rail, turned to the traffic
BARS_ON, RAIL_ON = 2.2, 5.2                     # they stand this far past the road's last place (the land is level 7 m round a corner of the squares)
BARS, CLOSED_W = (-2.6, 0.0, 2.6), 16.0         # the barricades across the road (2.44 m each), and the rail's length across road and shoulders
SPLIT = (-8771.0, 5577.0)                       # the ring's last place, in the middle of the big river (tools/make_oxgate_bigriver.py's cut)
SPLIT_BOAT = ((-8718.0, 5550.0), (-8715.0, 5680.0))     # a boat's way out of the arm: from its middle to the river's own bed
SPLIT_STOP, SPLIT_WIDE = 0.6, 14.0              # the arm's line stops this far along its last stretch of the ring, so its round end takes little of the river's far bank; and its north bank stands this much further out by the split, where the two cuts' faces meet at a corner (28.3 degrees without it)
STRAY = 2.5                                     # a bank strays this far, at most, from the ring's width


# ---- the ring ---------------------------------------------------------------------------------------------------------------
def ring(name):
    """A stretch of the ring from the lake's end up: [[x, z, width]]."""
    with open(RING, encoding="utf-8") as f:
        return [list(map(float, p)) for p in next(s for s in json.load(f)["stretches"] if s["name"] == name)["points"]][::-1]


def at_split():
    """Is the arm dug all the way, open into the big river?"""
    return NATURAL[NORTH][2] == SPLIT


def middle(name):
    """The middle line of a natural stretch as dug so far, lake's end first: [[x, z, width]]."""
    of, a, b = NATURAL[name]
    pts = ring(of)
    at = [min(range(len(pts)), key=lambda n: math.dist(pts[n][:2], q)) for q in (a, b)]
    out = pts[at[0]:at[1] + 1]
    if at_split() and name == NORTH:
        p, q = out[-2], out[-1]
        out[-1] = [p[k] + (q[k] - p[k]) * SPLIT_STOP for k in range(len(p))]
    if name == MOUTH:
        out = [[x, z, out[0][2]] for x, z in MOUTH_ON[::-1]] + out
    return out


def even(pts, step=20.0):
    """A line's places (any numbers along) every `step` metres or so, its own places kept."""
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(round(math.dist(a[:2], b[:2]) / step)))
        out += [[a[i] + (b[i] - a[i]) * k / n for i in range(len(a))] for k in range(n)]
    return out + [list(pts[-1])]


def run_of(pts):
    """How far along each place of a line is."""
    out = [0.0]
    for a, b in zip(pts, pts[1:]):
        out.append(out[-1] + math.dist(a[:2], b[:2]))
    return out


# ---- the land ---------------------------------------------------------------------------------------------------------------
class Ground(E.Land):
    """The map's land between corners, from a dictionary of corner heights."""
    def __init__(self, H):
        self.cell = CELL
        self.H = H
        self.j_max = max(k[1] for k in H)

    def corner(self, i, j):
        return self.H[(i, min(j, self.j_max))]


class Line:
    """A closed line, asked many times how far inside it a place is: exact within `reach` metres, `reach` beyond. Its edges are
    kept by row for the inside and by square for the distance, so a line of a thousand places costs no more than a short one."""
    def __init__(self, line, reach=80.0):
        self.reach = reach
        self.near, self.rows = {}, {}
        self.box = [f(p[k] for p in line) for k in (0, 1) for f in (min, max)]
        for a, b in E.edges([tuple(p[:2]) for p in line]):
            for j in range(int(math.floor(min(a[1], b[1]) / CELL)), int(math.floor(max(a[1], b[1]) / CELL)) + 1):
                self.rows.setdefault(j, []).append((a, b))
            for i in range(int(math.floor((min(a[0], b[0]) - reach) / CELL)), int(math.floor((max(a[0], b[0]) + reach) / CELL)) + 1):
                for j in range(int(math.floor((min(a[1], b[1]) - reach) / CELL)), int(math.floor((max(a[1], b[1]) + reach) / CELL)) + 1):
                    self.near.setdefault((i, j), []).append((a, b))

    def inside(self, p):
        c = False
        for a, b in self.rows.get(int(math.floor(p[1] / CELL)), []):
            if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
                c = not c
        return c

    def depth(self, p):
        near = self.near.get((int(math.floor(p[0] / CELL)), int(math.floor(p[1] / CELL))), [])
        d = min([E.seg_dist(p, a, b) for a, b in near] + [self.reach])
        return d if self.inside(p) else -d


class Made:
    """The land with a list of the map's earthworks cut in, one after the other, as the game shapes it (core/earthworks.gd,
    rule 2; ramps are read for the arm's own works alone: the lake's launch is a kilometre off)."""
    def __init__(self, land, works):
        self.land = land
        self.steps = []
        for e in works:
            self.steps += [(l["how"], float(l["y"]), float(e["face"]), Line(l["line"], max(80.0, float(e["face"]) + 1.0)))
                           for l in e["levels"] if not (l["how"] == "cut" and float(l["y"]) >= 100.0)]
            self.steps += [("ramp", 0.0, float(r["width"]) / 2, r["run"]) for r in e.get("ramps", []) if e["name"].startswith(NAME)]
        self.kept = {}

    def at(self, p):
        h = self.land.at(p)
        for how, y, face, line in self.steps:
            if how == "ramp":
                (x0, z0, y0), (x1, z1, y1) = line
                t = max(0.0, min(1.0, ((p[0] - x0) * (x1 - x0) + (p[1] - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2)))
                d = math.dist(p, (x0 + (x1 - x0) * t, z0 + (z1 - z0) * t))
                h += (y0 + (y1 - y0) * t - h) * (1.0 - E.smoothstep(face, face + RAMP_BLEND, d))
                continue
            # (nothing outside a level's line is moved by it: eleven kilometres have too many levels to measure each for every place)
            if not (line.box[0] <= p[0] <= line.box[1] and line.box[2] <= p[1] <= line.box[3] and line.inside(p)):
                continue
            t = E.smoothstep(0.0, face, line.depth(p))
            h += ((min(h, y) if how == "cut" else (max(h, y) if how == "fill" else y)) - h) * t
        return h

    def solid(self, p):
        """The ground as it is drawn and stood on: triangles between corners 2 m apart (core/square.gd, _ground_faces)."""
        i, j = math.floor(p[0] / 2), math.floor(p[1] / 2)
        u, v = p[0] / 2 - i, p[1] / 2 - j

        def c(a, b):
            if (i + a, j + b) not in self.kept:
                self.kept[(i + a, j + b)] = self.at(((i + a) * 2.0, (j + b) * 2.0))
            return self.kept[(i + a, j + b)]
        h, k = c(0, 0), c(1, 1)
        if u >= v:
            m = c(1, 0)
            return h + (m - h) * u + (k - m) * v
        m = c(0, 1)
        return h + (k - m) * u + (m - h) * v


# ---- the line ---------------------------------------------------------------------------------------------------------------
def share(h):
    """How far into the face, as a share of it, a cut from land at h to the bed comes down to the water (0): smoothstep undone."""
    want = h / (h - BED) if h > 0.0 else 0.0
    lo, hi = 0.0, 1.0
    for _ in range(40):
        u = (lo + hi) / 2
        lo, hi = (u, hi) if u * u * (3 - 2 * u) < want else (lo, u)
    return lo


def stray(s, side):
    """Metres a bank stands out past the ring's width at s metres up the arm: each bank by its own waves."""
    a = (0.4, 1.9, 3.1) if side > 0 or BREAK == "mirror" else (2.7, 5.2, 0.9)
    b = (83.0, 37.0, 19.0) if side > 0 or BREAK == "mirror" else (101.0, 43.0, 16.0)
    return STRAY * (0.55 * math.sin(s / b[0] + a[0]) + 0.3 * math.sin(s / b[1] + a[1]) + 0.15 * math.sin(s / b[2] + a[2]))


def banks(name, land):
    """A natural stretch's two banks, lake's end first: (left, right), each [[x, z]], the places of the cut's line."""
    mid = even(middle(name))
    ss = run_of(mid)
    if BREAK == "ruled":
        a, b = mid[0], mid[-1]
        mid = [[a[i] + (b[i] - a[i]) * s / ss[-1] for i in range(3)] for s in ss]
    far = run_of(ring("smaller arm, mouth"))[-1] if name != MOUTH else 0.0      # (so that a wave does not start again at each stretch)
    offs = []
    ways = []
    for n, p in enumerate(mid):
        a, b = mid[max(0, n - 1)], mid[min(len(mid) - 1, n + 1)]
        L = math.dist(a[:2], b[:2])
        ways.append((-(b[1] - a[1]) / L, (b[0] - a[0]) / L))
        row = []
        for side in (1.0, -1.0):
            q = (p[0] + ways[-1][0] * side * p[2] / 2, p[1] + ways[-1][1] * side * p[2] / 2)
            wide = SPLIT_WIDE * E.smoothstep(ss[-1] - 220.0, ss[-1] - 30.0, ss[n]) if side > 0 and name == NORTH and at_split() and BREAK != "corner" else 0.0
            row.append(p[2] / 2 + FACES[name] * share(max(land.at(q), 0.5)) + wide + (0.0 if BREAK == "ruled" else stray(ss[n] + far, side)))
        offs.append(row)
    sides = ([], [])
    for n, p in enumerate(mid):
        for k, side in enumerate((1.0, -1.0)):
            near = [offs[m][k] for m in range(max(0, n - 2), min(len(mid), n + 3))]
            d = sum(near) / len(near) if BREAK != "mirror" else sum(offs[n]) / 2
            q = (p[0] + ways[n][0] * side * d, p[1] + ways[n][1] * side * d)
            if min(E.seg_dist(q, a, b) for a, b in zip(mid[max(0, n - 12):n + 12], mid[max(0, n - 12) + 1:n + 13])) >= d - 1.5:      # (inside a tight bend a place may land past the bend's own middle: it is left out, so the line never crosses itself)
                sides[k].append([round(q[0], 1), round(q[1], 1)])
    return sides


def closed(name, land):
    """The stretch's closed line: up one bank, round the far end, down the other, round the near end."""
    left, right = banks(name, land)
    mid = even(middle(name))

    def cap(centre, a, b, away):
        """From a round to b past the line's end: half an ellipse, its nose `away` from the middle's last place."""
        out = []
        ra, rb = math.dist(centre, a), math.dist(centre, b)
        ux, uz = (a[0] - centre[0]) / ra, (a[1] - centre[1]) / ra
        for k in range(1, 12):
            t = math.pi * k / 12
            r = ra + (rb - ra) * k / 12
            out.append([round(centre[0] + ux * r * math.cos(t) + away[0] * r * math.sin(t), 1), round(centre[1] + uz * r * math.cos(t) + away[1] * r * math.sin(t), 1)])
        return out

    def unit(p, q):
        L = math.dist(p[:2], q[:2])
        return ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    return left + cap(mid[-1][:2], left[-1], right[-1], unit(mid[-2], mid[-1])) + right[::-1] + cap(mid[0][:2], right[0], left[0], unit(mid[1], mid[0]))


# ---- what make_region.py calls ----------------------------------------------------------------------------------------------
def lower(H, rivers):
    """No corner goes down for the arm (the module's own words, 4)."""
    return H


def works_name(name):
    return "%s_%s" % (NAME, name)


def earthworks(H, rivers):
    """The arm's earthworks, for the map's "earthworks" list, after the lake's."""
    land = Ground(H)
    out = []
    for name in NATURAL:
        line = closed(name, land)
        mine = [n for r in roads() for n in (r["way"], r["name"])] + [b["way"] for b in make_oxgate_arm_bridges.BRIDGES if make_oxgate_arm_bridges.active(b)]
        own = {"ways": list(dict.fromkeys(mine))} if name == NORTH and mine else {}      # (the roads that end at its banks, and those a bridge carries over it)
        out.append(dict({"name": works_name(name), "kind": "works", "face": FACES[name], "bare": True, "levels": [{"how": "cut", "y": BED, "line": line}]}, **own))
        out.append(dict({"name": works_name(name) + "_roll", "kind": "works", "face": ROLL_FACE, "bare": True, "levels": [{"how": "cut", "y": ROLL_Y, "line": line}]}, **own))
    return out + fills(Made(land, out), land) + (walls_works() if WALLS else [])


def bridge_ends(land):
    """Each end of each bridge over the arm as far as it is dug: (the bridge, which end, at(d, off), the road's height at d). d is metres
    from the middle of the span, out past that end of the model (d = its half); off is metres to the side of the road's middle."""
    for b in make_oxgate_arm_bridges.BRIDGES:
        if not make_oxgate_arm_bridges.active(b):
            continue
        a, (lo, hi) = b["axis"], sorted(b["ends"])
        y0, y1 = (land.at(make_oxgate_arm_bridges.pos(b, t)) for t in (lo, hi))
        for way in (-1, 1):
            def at(d, off, b=b, a=a, way=way):
                q = [0.0, 0.0]
                q[a], q[1 - a] = b["at"][a] + way * d, b["at"][1 - a] + off
                return tuple(q)

            def deck(d, b=b, a=a, way=way, lo=lo, hi=hi, y0=y0, y1=y1):
                return y0 + (y1 - y0) * (b["at"][a] + way * d - lo) / (hi - lo)
            yield b, (("west", "east"), ("north", "south"))[a][way > 0], at, deck


def reach_of(b, end):
    """How far from the middle of the span the road is a deck on that side: to its last corner before the bridge."""
    lo, hi = sorted(b["ends"])
    c = b["at"][b["axis"]]
    return hi - c if end in ("east", "south") else c - lo


def drop_at(made, b, end, at, deck):
    """How far the road past this end stands over the ground beside it, at the most, and where."""
    return max((deck(d) - made.at(at(d, off)), at(d, off)) for d in range(int(b["half"]), int(reach_of(b, end)) + 1, 2) for off in (-5.0, -4.0, 0.0, 4.0, 5.0))


def fills(made, land):
    """The cut is wider at its top than the bridges' models are long, and the land beside a deck rolls: past a model's end the road would
    stand over the ground on nothing, with no rail. There the ground is filled up to the road as far as the road is a deck (a short step
    for every 8 m of it), and at the model's end a cone of low steps goes down to the bank, which stops short of the water. A second
    earthwork, `_roll`, moves no ground: it takes the land's roll out beside the road, as the cut's own does."""
    out = []
    for b, end, at, deck in bridge_ends(land):
        if BREAK == "nofill":
            continue
        H, far = b["half"], reach_of(b, end)

        def step(d0, d1, r, y):
            line = [at(u + r * math.cos(math.radians(t0 - 30 * k)), v + r * math.sin(math.radians(t0 - 30 * k)))
                    for (u, v), t0 in (((d0, -5.0), 270), ((d0, 5.0), 180), ((d1, 5.0), 90), ((d1, -5.0), 0)) for k in range(4)]
            return {"how": "fill", "y": round(y, 2), "line": [[round(x, 2), round(z, 2)] for x, z in line]}
        low = min(deck(H), deck(H + 8.0)) - 0.05
        levels = [step(H, H + 8.0, n * FILL_STEP / FILL_UP + FILL_FACE, low - n * FILL_STEP) for n in range(int(FILL_DEEP / FILL_STEP), 0, -1) if low - n * FILL_STEP >= 1.0]      # (none so low that it could stand in the water)
        d = H
        while d < far:
            e = min(d + 8.0, far)
            levels.append(step(d, e, FILL_FACE, min(deck(d), deck(e)) - 0.05))
            d = e
        name = "%s_fill_%s" % (b["name"].replace("_bridge", ""), end)
        out.append({"name": name, "kind": "works", "face": FILL_FACE, "bare": True, "ways": [b["way"]], "levels": levels})
        out.append({"name": name + "_roll", "kind": "works", "face": ROLL_FACE, "bare": True, "ways": [b["way"]],
                    "levels": [dict(step(H, far, ROLL_FACE + FILL_FACE, ROLL_Y), how="cut")]})
    return out


def walls_line(half, z0, z1):
    x = WALLS["x"]
    return [[x + s * half, z] for s, z in ((-1.0, z0), (1.0, z0), (1.0, z1), (-1.0, z1))]


def walls_works():
    """The ground of the walls' stretch: the slope and the level walk behind the walls, then the channel, one depth from side to side."""
    w = WALLS
    z0, z1 = w["z"]
    slope = walls_line(w["slope"], z0 + w["short"], z1 - w["short"])
    return [{"name": NAME + "_slope", "kind": "works", "face": w["slope"] - w["walk"], "bare": True, "levels": [{"how": "cut", "y": w["top"], "line": slope}],
             "ramps": [] if BREAK == "nopath" else walls_paths()},
            {"name": NAME + "_walls", "kind": "works", "face": w["face"], "bare": True, "levels": [{"how": "cut", "y": BED, "line": walls_line(w["back"], z0 - w["past"], z1 + w["past"])}]}]


def walls_paths():
    """The four paths beside the falling ends of the walls' walk: each from the walk's end up to where it is level, 0.1 m under it."""
    w = WALLS
    mid, wide = w["path"]
    low, high = w["low"] - 0.1, w["coping"] - 0.1
    return [{"width": wide, "run": [[w["x"] + side * mid, end, low], [w["x"] + side * mid, end + way * w["end"], high]]}
            for side in (-1.0, 1.0) for end, way in ((w["z"][0], 1.0), (w["z"][1], -1.0))]


def walk_at(z):
    """The walk's height over the water at z."""
    w = WALLS
    return w["low"] + (w["coping"] - w["low"]) * min(1.0, min(z - w["z"][0], w["z"][1] - z) / w["end"])


def roads():
    """The roads cut by the arm as far as it is dug."""
    line = [q for name in NATURAL for q in even(middle(name), 10.0)]
    return [r for r in ROADS if min(math.dist(r["at"], q[:2]) for q in line) < 40.0]


def cut_roads(ways):
    """The roads the arm cuts, ended at the bank in the map's "ways" (changed in place): the places between a road's two ends go, and
    one part becomes a way of its own. Run twice, it does the same."""
    for r in roads():
        a, (low, high) = r["axis"], r["ends"]
        w = next(v for v in ways if v["name"] == r["way"])
        if any(v["name"] == r["name"] for v in ways):
            continue
        parts = {"low": [p for p in w["run"] if p[a] <= low + 0.1], "high": [p for p in w["run"] if p[a] >= high - 0.1]}
        new = dict(w, name=r["name"], run=parts[r["new"]])
        w["run"] = parts["low" if r["new"] == "high" else "high"]
        ways.insert(ways.index(w) + 1, new)
    return ways


def closures():
    """What stands at each cut road's two ends: (road, end, the square, its quarter turns)."""
    out = []
    for r in roads():
        for k, side in enumerate((1.0, -1.0)):       # (the low end's traffic comes along the axis, the high end's against it)
            c = list(r["at"])
            c[r["axis"]] = r["ends"][k]
            turn = (0 if side > 0 else 2) if r["axis"] == 0 else (1 if side > 0 else 3)
            dx, dz = [(50.0, 50.0), (-50.0, 50.0), (-50.0, -50.0), (50.0, -50.0)][turn]
            out.append((r, tuple(c), (int(round((c[0] + dx) / CELL)), int(round((c[1] + dz) / CELL))), turn))
    return out


def closed_scene():
    """The block at a closed road's end, as text: Type III barricades facing the traffic, a crash barrier behind them, both solid. Unturned,
    the traffic comes from the west along the square's north edge and the road ends at its north-west corner."""
    out = """[gd_scene load_steps=6 format=3]

[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]
[ext_resource type="PackedScene" path="res://mods/base/models/kit_type3_barricade.glb" id="bar"]
[ext_resource type="PackedScene" path="res://mods/base/models/crash_barrier.glb" id="rail"]

[sub_resource type="BoxShape3D" id="bars_shape"]
size = Vector3(1.22, 1.52, %.2f)

[sub_resource type="BoxShape3D" id="rail_shape"]
size = Vector3(0.3, 0.75, %.1f)

[node name="%s" type="Node3D"]
script = ExtResource("block")
title = "Road closed at the smaller arm"
ground_color = Color(0.372549, 0.431373, 0.282353, 1)
more = {"roads": false, "pavement_ring": false, "ways_through": true}
metadata/about = "Written by tools/make_oxgate_arm.py: change the tool and run it with --write. The road is cut where the water crosses it, until its bridge is built."

[node name="Closed" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, 0, -50)
metadata/pad = false
""" % (BARS[-1] - BARS[0] + 2.44, CLOSED_W, CLOSED, -50.0 + BARS_ON)
    for k, b in enumerate(BARS):
        out += """
[node name="Barricade%d" parent="Closed" instance=ExtResource("bar")]
transform = Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, 0, 0, %.2f)
""" % (k + 1, b)
    for k in range(int(round(CLOSED_W / 4.0))):
        out += """
[node name="Rail%d" parent="Closed" instance=ExtResource("rail")]
transform = Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %.2f, 0, %.2f)
""" % (k + 1, RAIL_ON - BARS_ON, -CLOSED_W / 2 + 2.0 + 4.0 * k)
    return out + """
[node name="Body" type="StaticBody3D" parent="Closed"]

[node name="Bars" type="CollisionShape3D" parent="Closed/Body"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.76, 0)
shape = SubResource("bars_shape")

[node name="Rail" type="CollisionShape3D" parent="Closed/Body"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, 0.375, 0)
shape = SubResource("rail_shape")
""" % (RAIL_ON - BARS_ON)


def closed_cell(at, turn):
    return dict({"at": list(at), "block": "base:" + CLOSED}, **({"turn": turn} if turn else {}))


def cells():
    """The arm's blocks, for the map's "cells" list: the concrete walls, a square at a time, and what closes a cut road's ends."""
    return ([{"at": list(at), "block": "base:" + BLOCK % kind} for at, kind in wall_squares()]
            + [closed_cell(at, turn) for _, _, at, turn in closures()])


def scenes():
    """Every block scene this tool writes: {name: text}."""
    out = {BLOCK % k: wall_scene(k) for k in sorted(set(k for _, k in wall_squares()))}
    if closures():
        out[CLOSED] = closed_scene()
    return out


def as_written(name):
    """Is the scene on disk what this tool writes?"""
    path = os.path.join(SCENES, name + ".tscn")
    return os.path.exists(path) and open(path, encoding="utf-8", newline="").read().replace("\r\n", "\n") == scenes()[name]


def wall_squares():
    """The squares the walls stand in, north to south, and which of the three scenes each wears."""
    if not WALLS:
        return []
    i = int(round(WALLS["x"] / CELL))
    j0, j1 = (int(round(z / CELL)) for z in WALLS["z"])
    return [((i, j), "north" if j == j0 else ("south" if j == j1 else "mid")) for j in range(j0, j1 + 1)]


def wall_scene(kind):
    """A block scene of the walls, as text: the models along both sides of the water, and the solid shapes of each."""
    (i, j), _ = next(q for q in wall_squares() if q[1] == kind)
    x = WALLS["x"] - i * CELL
    a, b = max(WALLS["z"][0] - j * CELL, -CELL / 2), min(WALLS["z"][1] - j * CELL, CELL / 2)
    nodes, solids, shapes = [], [], []

    def turn(side):          # the models' +z (their face) to the water, and so their +x to the north on the west wall, to the south on the east
        return "0, 0, 1, 0, 1, 0, -1, 0, 0" if side < 0 else "0, 0, -1, 0, 1, 0, 1, 0, 0"

    def hull(name, side, pts):
        shapes.append('[sub_resource type="ConvexPolygonShape3D" id="%s"]\npoints = PackedVector3Array(%s)\n' % (name, ", ".join("%.3f, %.3f, %.3f" % (x + side * d, y, z) for d, y, z in pts)))
        solids.append('[node name="%s" type="CollisionShape3D" parent="Walls/Solid"]\nshape = SubResource("%s")\n' % (name, name))

    def box(side, d0, d1, y0, y1, z0, z1):
        """A solid's eight corners: d metres from the middle, y (or, at its two ends, a pair) up, z along."""
        lo, hi = y1 if isinstance(y1, tuple) else (y1, y1)
        return [(d, y, z) for d in (d0, d1) for y, z in ((y0, z0), (lo, z0), (y0, z1), (hi, z1))]
    h = WALLS["half"]
    for side, word in ((-1.0, "West"), (1.0, "East")):
        z, run = a, []
        while z < b - 0.1:
            n = min(SECTION, b - z)
            first, last = kind == "north" and z == a, kind == "south" and z + n > b - 0.1
            model = "wall"
            if first or last:        # (the end piece falls toward the end: its own +x is north on the west wall, south on the east)
                model = "end_r" if (side < 0) == first else "end_l"
                ys = (WALLS["low"], WALLS["coping"]) if first else (WALLS["coping"], WALLS["low"])
                hull("%s_end_wall" % word, side, box(side, h, h + 0.7, -4.7, (ys[0] - 0.1, ys[1] - 0.1), z, z + n))
                hull("%s_end_top" % word, side, box(side, h - 0.12, h + 3.5, -4.7, ys, z, z + n)[1::2] + box(side, h - 0.12, h + 3.5, 0.0, (ys[0] - 0.28, ys[1] - 0.28), z, z + n)[1::2])
            else:
                run += [z, z + n]
            nodes.append('[node name="%s%d" parent="Walls" instance=ExtResource("%s")]\ntransform = Transform3D(%s, %.2f, 0, %.2f)\n' % (word, len(nodes) + 1, model, turn(side), x + side * h, z + n / 2))
            z += n
        if run:
            hull("%s_wall" % word, side, box(side, h, h + 0.7, -4.7, 4.1, min(run), max(run)))
            hull("%s_top" % word, side, box(side, h - 0.12, h + 3.5, 3.82, 4.1, min(run), max(run)))
        if kind == "mid":
            c = STAIR_AT[side]
            up = 1.0 if side > 0 else -1.0         # (it climbs along its model's own +x)
            nodes.append('[node name="%sStair" parent="Walls" instance=ExtResource("stair")]\ntransform = Transform3D(%s, %.2f, 0, %.2f)\n' % (word, turn(side), x + side * h, c))
            foot, head, end = c - up * 5.65, c + up * 3.65, c + up * 5.65
            hull("%s_stair" % word, side, [(d, y, z) for d in (h - 2.0, h) for y, z in ((-4.7, foot), (-1.7, foot), (-4.7, head), (4.1, head))])
            hull("%s_landing" % word, side, box(side, h - 2.0, h, -4.7, 4.1, min(head, end), max(head, end)))
    kinds = sorted(set(n.split('ExtResource("')[1].split('"')[0] for n in nodes))
    files = {"wall": "oxgate_arm_wall", "end_r": "oxgate_arm_wall_end_r", "end_l": "oxgate_arm_wall_end_l", "stair": "oxgate_arm_wall_stair"}
    out = "[gd_scene load_steps=%d format=3]\n\n" % (3 + len(kinds) + len(shapes))
    out += '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]\n[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]\n'
    out += "".join('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]\n' % (files[k], k) for k in kinds) + "\n"
    out += "\n".join(shapes)
    out += """
[node name="%s" type="Node3D"]
script = ExtResource("block")
title = "The smaller arm, between its walls"
ground_color = Color(0.372549, 0.431373, 0.282353, 1)
more = {"roads": false, "pavement_ring": false, "ways_through": true}
metadata/about = "Written by tools/make_oxgate_arm.py: change the tool and run it with --write."

[node name="Walls" type="Node3D" parent="."]
script = ExtResource("stand_at")
height = 0.0
metadata/pad = false

""" % (BLOCK % kind)
    return out + "\n".join(nodes) + '\n[node name="Solid" type="StaticBody3D" parent="Walls"]\n\n' + "\n".join(solids)


# ---- the check --------------------------------------------------------------------------------------------------------------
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


def lake_shore(works):
    """The lake's own line (tools/make_oxgate_water.py), which the mouth opens."""
    return next(e["levels"][0]["line"] for e in works if e["name"] == "oxgate_water")


def frame(mid):
    """Each place of a line with the way across it to the left, and how far along it is: [(x, z, width, nx, nz, s)]."""
    ss = run_of(mid)
    out = []
    for n, p in enumerate(mid):
        a, b = mid[max(0, n - 1)], mid[min(len(mid) - 1, n + 1)]
        L = math.dist(a[:2], b[:2])
        out.append((p[0], p[1], p[2], -(b[1] - a[1]) / L, (b[0] - a[0]) / L, ss[n]))
    return out


def decks(run):
    """The stretches of a road that are a bridge's deck, 7.5 m over the water or more (tools/make_oxgate_arm_bridges.py): both their
    places have a height of their own. They pass over the cut; any other road in it is a fault."""
    return [(a[:2], b[:2]) for a, b in zip(run, run[1:]) if len(a) > 2 and len(b) > 2 and min(a[2], b[2]) >= 7.5]


def check():
    if BREAK and BREAK not in TOOL_FAULTS + MAP_FAULTS:
        print("no such fault: %s" % BREAK)
        return 2
    if BREAK in ("whole", "open") and not closures():
        print("no road is cut yet: nothing for --break=%s to break" % BREAK)
        return 2
    m = json.load(open(MAP, encoding="utf-8"))
    i0, j0 = m["heights"]["origin"]
    stored = {(i0 + a, j0 + b): y for b, row in enumerate(m["heights"]["rows"]) for a, y in enumerate(row)}
    told = earthworks(stored, m["rivers"])
    got_h = dict(stored)
    works = [e for e in m.get("earthworks", [])]
    town = sorted(tuple(c["at"]) for c in m["cells"] if "oxgate" in c["block"] and "oxgate_arm" not in c["block"] and "oxgate_gorge" not in c["block"] and "oxgate_park_" not in c["block"])     # (the gorge's own bridge, stair and closures stand over its cut)
    if BREAK in TOOL_FAULTS:
        print("  (a fault made in the tool: the map is built from it, not read)")
        works = [e for e in works if not e["name"].startswith(NAME)] + told
    elif BREAK == "reef":
        x, z = ring("smaller arm, mouth")[1][:2]
        works = works + [{"name": "bar", "face": 4.0, "levels": [{"how": "fill", "y": 2.0, "line": [[x - 60, z - 15], [x + 60, z - 15], [x + 60, z + 15], [x - 60, z + 15]]}]}]
    elif BREAK == "lip":
        tops = [e["levels"][-1] for e in works if e["name"].startswith(NAME) and "_fill_" in e["name"] and not e["name"].endswith("_roll")]
        works = works + [{"name": "made_lip", "face": 1.0, "levels": [{"how": "cut", "y": l["y"] - 0.5, "line": l["line"]}]} for l in tops]
    elif BREAK == "nocut":
        works = [e for e in works if e["name"] != works_name(MOUTH)]
    elif BREAK == "nowall":
        works = [e for e in works if e["name"] != NAME + "_walls"]
    elif BREAK == "short":
        e = next(e for e in works if e["name"] == NAME + "_walls")
        e["levels"][0]["line"] = walls_line(WALLS["back"], WALLS["z"][0] - 2.0, WALLS["z"][1] + 2.0)
    elif BREAK == "turned":
        next(c for c in m["cells"] if "oxgate_arm_walls_mid" in c["block"])["turn"] = 2
    elif BREAK == "bump":           # (straight ahead of the far end, half way up its bank)
        a, b = even(middle(list(NATURAL)[-1]), 10.0)[-2:]
        L = math.dist(a[:2], b[:2])
        x, z = (b[k] + (b[k] - a[k]) / L * 45.0 for k in (0, 1))
        works = works + [{"name": "made_bump", "face": 4.0, "levels": [{"how": "fill", "y": 14.0, "line": [[x - 8, z - 8], [x + 8, z - 8], [x + 8, z + 8], [x - 8, z + 8]]}]}]
    elif BREAK in ("step", "heap"):      # (a kerb of earth in the grass beside the falling walk; a bar of earth just past the lake's end of the walls)
        x, z, d = WALLS["x"], WALLS["z"][0], 28.0
        line = [[x + 26.0, z + 2.0], [x + 28.0, z + 2.0], [x + 28.0, z + 10.0], [x + 26.0, z + 10.0]] if BREAK == "step" else [[x - d, z - 8.0], [x + d, z - 8.0], [x + d, z - 4.0], [x - d, z - 4.0]]
        works = works + [{"name": "made_" + BREAK, "face": 1.0, "levels": [{"how": "fill", "y": 4.0, "line": line}]}]
    elif BREAK == "noroll":
        works = [e for e in works if e["name"] != works_name(MOUTH) + "_roll"]
    elif BREAK == "whole":
        for r in roads():
            w = next(v for v in m["ways"] if v["name"] == r["way"])
            w["run"] = sorted(w["run"] + [list(r["at"])] + next(v for v in m["ways"] if v["name"] == r["name"])["run"], key=lambda p: p[r["axis"]])
    elif BREAK == "open":
        m["cells"].remove(next(c for c in m["cells"][::-1] if c["block"] == "base:" + CLOSED))
    elif BREAK == "wet":
        got_h[max(town)] = BED
    got = [e for e in works if e["name"].startswith(NAME)]
    mids = {name: frame(even(middle(name), 10.0)) for name in NATURAL}
    channel = [(WALLS["x"], float(z), 2 * WALLS["half"], -1.0, 0.0, 0.0) for z in range(int(WALLS["z"][1]), int(WALLS["z"][0]) - 1, -5)] if WALLS else []
    far = list(NATURAL)[-1]              # (the stretch that ends in a bank: the last one dug)
    if BREAK == "ridge":
        for k in stored:
            p = ((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)
            if any(math.dist(p, q[:2]) <= 170.0 for mid in mids.values() for q in mid):
                got_h[k] += 20.0
    land = Ground(got_h)
    # (every work that comes near the arm, whatever it is called: Codex's fill named "bar" stood across the mouth unseen)
    reach = [p for name in NATURAL for p in middle(name)] + [(WALLS["x"], z) for z in WALLS["z"]] if WALLS else [p for name in NATURAL for p in middle(name)]
    lo, hi = ([f(p[k] for p in reach) + s for k in (0, 1)] for f, s in ((min, -400.0), (max, 400.0)))
    def near(e):
        pts = [p for l in e["levels"] for p in l["line"]] + [p for r in e.get("ramps", []) for p in r["run"]]
        return all(max(p[k] for p in pts) + e["face"] > lo[k] and min(p[k] for p in pts) - e["face"] < hi[k] for k in (0, 1))
    made = Made(land, [e for e in works if near(e)])
    before = Made(land, [e for e in works if near(e) and not e["name"].startswith(NAME)])
    bad = []

    def ok(name, good, note):
        print("  %-48s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    # 0. the map holds what this tool writes, to 5 cm, each line once round and none crossing itself
    if BREAK not in TOOL_FAULTS:
        names = [e["name"] for e in told]
        off = [e["name"] for e in told if not any(same(e, g) for g in got)] + [g["name"] for g in got if g["name"] not in names]
        ok("the map holds what this tool writes", not off, "%d earthworks, %d places in their lines" % (len(got), sum(len(e["levels"][0]["line"]) for e in got)) if not off else "not as written, or not in the map: %s" % ", ".join(off))
    lines = {name: Line(next((e for e in got if e["name"] == works_name(name)), {"levels": [{"line": []}]})["levels"][0]["line"]) for name in NATURAL}
    channel_line = Line(next((e for e in got if e["name"] == NAME + "_walls"), {"levels": [{"line": []}]})["levels"][0]["line"])
    slope = Line(next((e for e in got if e["name"] == NAME + "_slope"), {"levels": [{"line": []}]})["levels"][0]["line"])
    # 1. the water is where the ring has it: its edges half its width from the middle line, on both sides
    worst, where, n_wide, least_wide = 0.0, None, 0, 1e9
    lake = lake_shore(works)
    lake_line = Line(lake, 400.0)
    river_line = Line(next(e for e in works if e["name"] == "oxgate_bigriver")["levels"][0]["line"], 200.0) if at_split() else None
    for name, mid in mids.items():
        for x, z, w, nx, nz, s in mid:
            if river_line is not None and any(river_line.depth((x + nx * side * w / 2, z + nz * side * w / 2)) > -25.0 for side in (1.0, -1.0)):      # (by the split the big river's own cut takes the banks down too)
                continue
            if s > mid[-1][5] - 15.0 or (WALLS and WALLS["z"][0] - 15.0 < z < WALLS["z"][1] + 15.0):      # (at the end the round bank closes in; at the walls they stand)
                continue
            wide, both = 0.0, 0
            for side in (1.0, -1.0):
                if lake_line.depth((x + nx * side * w / 2, z + nz * side * w / 2)) > -25.0:      # (at the mouth the lake's own cut takes the bank down too)
                    continue
                both += 1
                d = 0.0
                while d < 120.0 and made.at((x + nx * side * d, z + nz * side * d)) < 0.0:
                    d += 0.5
                wide += d
                if abs(d - w / 2) > worst:
                    worst, where = abs(d - w / 2), (x, z, d, w / 2)
            if both == 2:
                least_wide = min(least_wide, wide)
            n_wide += both
    ok("the water lies where the ring has it", n_wide >= 3 and worst <= 7.0,
       "%d places of its two edges, every 10 m: at most %.1f m from the ring's (at (%.0f, %.0f): %.1f m from the middle, the ring %.1f); the narrowest %.1f m" % ((n_wide, worst) + (where or (0, 0, 0, 0)) + (least_wide,)))
    # 2. no reef: the bed along the middle and a boat's room either side, from the lake's own bed to 15 m short of the far end
    high, n_mid = (-1e9, None), 0
    for name, mid in mids.items():
        for x, z, w, nx, nz, s in mid:
            if name == far and s > mid[-1][5] - 15.0 and not at_split():
                continue
            for d in (-10.0, -5.0, 0.0, 5.0, 10.0):
                n_mid += 1
                y = made.at((x + nx * d, z + nz * d))
                if y > high[0]:
                    high = (y, (x + nx * d, z + nz * d))
    for x, z, w, nx, nz, s in channel:
        for d in (-10.0, -5.0, 0.0, 5.0, 10.0):
            n_mid += 1
            high = max(high, (made.at((x + d, z)), (x + d, z)))
    first = mids[MOUTH][0]
    into = before.at(first[:2])
    ok("no reef, from the lake's bed to the far end", high[0] <= -2.0 and into <= -3.9,
       "%d places, the middle and 10 m either side: the shallowest %.2f m, at (%.0f, %.0f); the line starts in the lake's own bed, %.2f m" % (n_mid, high[0], high[1][0], high[1][1], into))
    # 3. the far end is closed by land: 100 m past it nothing is under the water that was not before, and the bank is the land's
    ends = []
    for name, mid in [(far, mids[far])]:
        x, z, w, nx, nz, s = mid[-1]
        a = mid[-2]
        L = math.dist(a[:2], (x, z))
        ux, uz = (x - a[0]) / L, (z - a[1]) / L
        ends.append((name, made.at((x + ux * 100.0, z + uz * 100.0)), next((d for d in range(0, 101) if made.at((x + ux * d, z + uz * d)) >= 0.0), 101)))
    if at_split():
        q0, q1 = SPLIT_BOAT
        L = math.dist(q0, q1)
        ux, uz = (q1[0] - q0[0]) / L, (q1[1] - q0[1]) / L
        sill = max((made.at((q0[0] + ux * d - uz * o, q0[1] + uz * d + ux * o)), d) for d in range(0, int(L) + 1, 5) for o in (-10.0, -5.0, 0.0, 5.0, 10.0))
        ok("the arm opens into the big river", sill[0] <= -2.0 and before.at(q1) <= -3.9 and made.at(q0) <= -3.0, "from (%.0f, %.0f) in the arm to (%.0f, %.0f) in the river's own bed, %.2f m, and 10 m either side: the shallowest %.2f m" % (q0 + q1 + (before.at(q1), sill[0])))
    else:
        ok("the far end is a bank", all(y > 3.0 and d <= 45 for _, y, d in ends), "; ".join("%s: the water ends %d m past the last place, the land 100 m past it %.1f m" % (n, d, y) for n, y, d in ends))
    # 3b. the walls' stretch: the bed from wall to wall, the walk level behind each, no slope over it a person cannot climb, and a
    #     block standing in every square of it, as this tool writes it
    if WALLS:
        w = WALLS
        beds, walks, slopes = [], [], (0.0, None)
        shallow, gap, over, kerb, past, rise = (-1e9, None), (-1e9, None), (-1e9, None), (-1e9, None), (-1e9, None), (-1e9, None)
        z = w["z"][0]
        while z <= w["z"][1]:          # (the ground as it is stood on, by its triangles, over the whole of the walls and to their very ends)
            shallow = max([shallow] + [(made.solid((x, z)), (x, z)) for x in (w["x"] + d for d in (-19.9, -19.0, -10.0, 0.0, 10.0, 19.0, 19.9))])
            for side in (-1.0, 1.0):
                for d in (w["half"] + w["reach"], w["half"] + w["reach"] + 0.5, w["path"][0], w["walk"]):
                    q = (w["x"] + side * d, z)
                    y = made.solid(q)
                    gap, over = max(gap, (walk_at(z) - y, q)), max(over, (y - walk_at(z), q))
                for d in (0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0):          # (the walk's whole width, from the wall's face)
                    q = (w["x"] + side * (w["half"] + d), z)
                    over = max(over, (made.solid(q) - walk_at(z), q))
                hs = [made.solid((w["x"] + side * (w["walk"] + d / 2.0), z)) for d in range(-2, 9)]       # (from the path out over the grass, 24 to 29 m from the middle)
                kerb = max([kerb] + [(abs(b - a) * 2.0, (w["x"] + side * w["walk"], z)) for a, b in zip(hs, hs[1:])])
            z += 0.5
        for end, out in ((w["z"][0], -1.0), (w["z"][1], 1.0)):         # (just past the walls' ends: the water a boat comes in by, and the bank a person comes along)
            past = max([past] + [(made.solid((w["x"] + d, end + out * o / 2.0)), (w["x"] + d, end + out * o / 2.0)) for o in range(0, 25) for d in (-10.0, -5.0, 0.0, 5.0, 10.0)])
            for side in (-1.0, 1.0):
                hs = [made.solid((w["x"] + side * w["path"][0], end + out * o / 2.0)) for o in range(-6, 25)]
                rise = max([rise] + [(abs(b - a) * 2.0, (w["x"] + side * w["path"][0], end)) for a, b in zip(hs, hs[1:])])
        for x, z, *_ in channel:
            beds += [made.at((x + d, z)) for d in (-w["back"] + w["face"], -w["half"], -10.0, 0.0, 10.0, w["half"], w["back"] - w["face"])]
            if w["z"][0] + 30.0 <= z <= w["z"][1] - 30.0:
                walks += [made.at((x + side * d, z)) for side in (-1.0, 1.0) for d in (w["back"], w["back"] + 1.0, w["walk"])]
                for side in (-1.0, 1.0):
                    hs = [made.at((x + side * d, z)) for d in range(int(w["walk"]), int(w["slope"]) + 4)]
                    slopes = max(slopes, (max(abs(a - b) for a, b in zip(hs, hs[1:])), (x, z)))
        stand = [dict(c) for c in m["cells"] if "oxgate_arm_walls" in c["block"]]       # (the whole of each, its turn with it)
        written = all(as_written(BLOCK % k) for k in set(k for _, k in wall_squares()))
        ok("the walls: one depth from side to side, a walk behind", max(beds) <= BED + 0.05 and max(beds) < 0.0 and min(walks) >= w["top"] - 0.3 and max(walks) <= w["top"] + 0.05 and slopes[0] <= 1.05 and stand == [c for c in cells() if "walls" in c["block"]] and written,
           "%.0f m, the bed %.2f to %.2f m from wall to wall; the walk behind them %.2f to %.2f m; the slope over it %.0f degrees at its steepest; %d squares of wall %s, their scenes %s" % (
               w["z"][1] - w["z"][0], min(beds), max(beds), min(walks), max(walks), math.degrees(math.atan(slopes[0])), len(stand), "stand" if stand == [c for c in cells() if "walls" in c["block"]] else "NOT as this tool puts them", "as written" if written else "NOT as written (--write)"))
        ok("the walls: 3.9 m of water to their very ends", shallow[0] <= -3.9, "by the ground's triangles, every half metre: the shallowest %.2f m, at (%.1f, %.1f)" % (-shallow[0], *shallow[1]))
        ok("the walls: the walk and the grass meet", gap[0] <= 0.3 and over[0] <= 0.0, "both sides, every half metre from end to end: the walk stands at most %.2f m over the ground beside it, at (%.1f, %.1f); the ground at most %.2f m over the walk, at (%.1f, %.1f)" % (gap[0], *gap[1], over[0], *over[1]))
        ok("the walls: no kerb between the path and the grass", kerb[0] <= 1.0, "24 to 29 m from the middle, both sides, every half metre from end to end: the steepest %.2f m in a metre, at (%.0f, %.1f)" % (kerb[0], *kerb[1]))
        ok("the walls: open and even just past their ends", past[0] <= -1.5 and rise[0] <= 1.0, "to 12 m past each end: the middle 20 m of the water is %.2f m deep at the shallowest, at (%.0f, %.1f); along the bank onto the walk the ground changes at most %.2f m in a metre, at (%.0f, %.1f)" % (
            -past[0], *past[1], rise[0], *rise[1]))
        # (the game's check holds its solid ground to the same table, TOLD: if core/square.gd's or core/earthworks.gd's sums change, that one goes red; if this file's do, this one)
        table = re.search(r"^const TOLD := (\[.*\])", open(os.path.join(ROOT, "tools", "oxgate_arm.gd"), encoding="utf-8").read(), re.M)
        told_y = json.loads(table.group(1)) if table else []
        if "--told" in sys.argv:
            print("const TOLD := " + json.dumps([[x, z, round(made.solid((x, z)), 3)] for x, z, _ in told_y]))
        out_by = max([(abs(made.solid((x, z)) + (0.2 if BREAK == "sums" else 0.0) - y), (x, z)) for x, z, y in told_y] or [(1e9, (0.0, 0.0))])
        ok("the walls: this file's sums are the game's", len(told_y) >= 12 and out_by[0] <= 0.02, "%d places by the walls' ends: at most %.3f m from the heights the game's check holds its solid ground to, at (%.1f, %.1f)" % (len(told_y), out_by[0], *out_by[1]))
    # 4. nothing dry of the town's is wet or moved, and no road or railway is in the water or on its bank
    moved = sorted(k for k in set((i + a, j + b) for i, j in town for a in (0, 1) for b in (0, 1))
                   if got_h[k] <= 0.0 or abs(made.at(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL)) - before.at(((k[0] - 0.5) * CELL, (k[1] - 0.5) * CELL))) > 0.02)
    near_town = min(math.dist((i * CELL, j * CELL), q[:2]) - q[2] / 2 for i, j in town for mid in list(mids.values()) + [channel] for q in mid[::3])
    ok("the town stays dry", not moved and len(town) >= 185, "%d Oxgate squares, the nearest %.0f m from the water" % (len(town), near_town) if not moved
       else "wet or moved: %s" % ", ".join("[%d, %d] %.1f m" % (k[0], k[1], got_h[k]) for k in moved[:4]))
    wrong, near_way = [], (1e9, "")
    corners = [at(reach_of(b, end), 0.0) + (deck(reach_of(b, end)),) for b, end, at, deck in bridge_ends(land)]
    for w in m["ways"] + m.get("lines", []):
        over = decks(w["run"])
        for p in E.along(w["run"], 5.0):
            if any(math.dist(p, c[:2]) <= 8.0 and abs(made.at(p) - c[2]) <= 0.2 for c in corners):      # (the cut's lip by a bridge's last corner, filled up to the road)
                continue
            for name, line in list(lines.items()) + [("slope", slope)]:
                if line.inside(p) and not any(math.dist(p, a) + math.dist(p, b) - math.dist(a, b) < 0.01 for a, b in over):
                    wrong.append("%s at (%.0f, %.0f)" % (w["name"], p[0], p[1]))
            for mid in list(mids.values()) + [channel]:
                if mid and abs(p[0] - mid[0][0]) < 9000:
                    d = min(math.dist(p, q[:2]) for q in mid[::5])
                    if d < near_way[0]:
                        near_way = (d, w["name"])
    ok("no road or railway is in the cut", not wrong, "the nearest, %s, %.0f m from the arm's middle line" % (near_way[1], near_way[0]) if not wrong else "; ".join(wrong[:4]))
    # 4b. each road the water cuts ends on both banks, clear of the cut, closed by its block; no part of it is left between
    if closures():
        notes, faults = [], []
        by = {w["name"]: w for w in m["ways"]}
        taken = [tuple(c["at"]) for c in m["cells"]]
        for r, c, at_, turn in closures():
            a, low = r["axis"], c[r["axis"]] == r["ends"][0]
            w = by.get(r["name"] if (r["new"] == "low") == low else r["way"])
            end = max(w["run"], key=lambda p: p[a] if low else -p[a]) if w else (0.0, 0.0)
            gap = min(-line.depth(c) for line in lines.values())
            word = "%s at (%.0f, %.0f)" % (w["name"] if w else r["name"], c[0], c[1])
            notes.append("%s, %.0f m from the bank's top" % (word, gap))
            if math.dist(end[:2], c) > 0.1:
                faults.append("%s does not end there" % word)
            if gap < 12.0:
                faults.append("%s is only %.0f m from the cut" % (word, gap))
            if closed_cell(at_, turn) not in m["cells"]:
                faults.append("%s is not closed" % word)
            if taken.count(at_) > 1:
                faults.append("two blocks in square [%d, %d]" % at_)
        if not as_written(CLOSED):
            faults.append("its block scene is not as this tool writes it (--write)")
        ok("a cut road ends on both banks, closed", not faults, "; ".join(faults[:4] or notes))
    # 5. the tongue of land between the arm and today's river, waterline to waterline on the ground as it is drawn, above the lake's own shore
    def shore(p, ux, uz, far_off):
        """From a wet place, straight on: where the ground comes out of the water (None if it does not within so many metres)."""
        last = made.solid(p)
        for d in range(1, far_off + 1):
            q = (p[0] + ux * d, p[1] + uz * d)
            y = made.solid(q)
            if last < 0.0 <= y:
                back = y / (y - last)
                return (q[0] - ux * back, q[1] - uz * back)
            last = y
        return None
    river = even([list(p[:2]) + [60.0] for p in next(r["run"] for r in m["rivers"] if r["name"] == "main")], 4.0)
    theirs = [e for a, b in zip(river, river[1:]) if min(math.dist(a[:2], q[:2]) for mid in list(mids.values()) + [channel] for q in mid[::4]) < 700.0
              for L in [math.dist(a[:2], b[:2])] for side in (-1.0, 1.0) for e in [shore(a[:2], side * (b[1] - a[1]) / L, -side * (b[0] - a[0]) / L, 150)] if e and lake_line.depth(e) <= 0.0]       # (the river's own shore: further south the water there is the lake's cut)
    ours = [e for mid in list(mids.values()) + [channel] for q in mid if lake_line.depth(q[:2]) <= -60.0
            for side in (-1.0, 1.0) for e in [shore(q[:2], q[3] * side, q[4] * side, 60)] if e]
    tongue, a, b = min((math.dist(p, q), p, q) for p in ours for q in theirs)
    # 5b. past each end of each bridge the ground is up to the road (Emmett, 24 December: nothing goes in with a drop we know of)
    drops = [(drop_at(made, b, end, at, deck), b["way"], end) for b, end, at, deck in bridge_ends(land)]
    if drops:
        ok("the ground is up to the road at every bridge's end", max(drops)[0][0] <= END_DROP,
           "; ".join("%s %s %.2f m" % (way, end, max(0.0, d)) for (d, _), way, end in drops) + ": the most the road stands over the ground beside it, every 2 m past the model's end to 5 m either side (%.1f at most)" % END_DROP)
    ok("today's river keeps its distance", tongue >= TONGUE, "%.1f m of land from waterline to waterline at the narrowest, from (%.0f, %.0f) to (%.0f, %.0f) (%.1f, as first dug, is the least allowed; the card's 430 is not met by %.1f m: it stays as dug, Emmett's ruling)" % (tongue, *a, *b, TONGUE, max(0.0, 430.0 - tongue)))
    # 6. a bank a person walks out over: across each bank, every 10 m, metre by metre, in the two directions of the squares, with the
    #    roll the second earthwork leaves (core/square.gd: up to 2.5 m over 60 m or so, 0.13 a metre, gone ROLL_FACE inside the line)
    rolls = {name: next((e for e in got if e["name"] == works_name(name) + "_roll"), None) for name in NATURAL}
    steep, at = 0.0, None
    # (round the far end too: from its last place every 6 degrees, from one bank past straight ahead to the other)
    x, z, w, nx, nz, s = mids[far][-1]
    L = math.dist(mids[far][-2][:2], (x, z))
    ahead = ((x - mids[far][-2][0]) / L, (z - mids[far][-2][1]) / L)
    fan = [(x, z, w, nx * math.cos(t) + ahead[0] * math.sin(t), nz * math.cos(t) + ahead[1] * math.sin(t), s) for t in (math.radians(6.0 * k) for k in range(31))]
    for name, mid, sides in [(name, mid, (1.0, -1.0)) for name, mid in mids.items()] + [(far, fan, (1.0,))]:
        for x, z, w, nx, nz, s in mid:
            for side in sides:
                for d in range(int(w / 2) - 14, int(w / 2) + int(FACES[name]) + 6, 2):
                    p = (x + nx * side * d, z + nz * side * d)
                    if slope.depth(p) > -3.0 or channel_line.depth(p) > -3.0:      # (behind the walls the slope is theirs: 3b)
                        continue
                    h = made.at(p)
                    g = math.hypot(made.at((p[0] + 1.0, p[1])) - h, made.at((p[0], p[1] + 1.0)) - h)
                    deep = lines[name].depth(p)
                    if rolls[name] is None and 0.0 < deep < FACES[name]:       # (the roll stands on the bank as well)
                        g += 0.13 * (1.0 - E.smoothstep(0.0, FACES[name], deep)) + 0.05
                    if g > steep:
                        steep, at = g, p
    # (and every 2 m square of the ground on the banks, both ways its two triangles can lie: the places above are 10 m apart)
    asked, face, face_at = 0, 0.0, None
    for name in NATURAL:
        rows = {}      # (the squares a bank can lie in, by row: within the water's half and the face of the middle line)
        for x, z, w, _, _, _ in mids[name]:
            r = w / 2 + FACES[name] + 12.0
            for gz in range(int((z - r) // 2) * 2, int(z + r) + 2, 2):
                half = math.sqrt(max(0.0, r * r - (gz - z) ** 2))
                rows.setdefault(gz, set()).update(range(int((x - half) // 2) * 2, int(x + half) + 2, 2))
        for gz, row in rows.items():
            for gx in row:
                mid_ = (gx + 1.0, gz + 1.0)
                if not 0.0 <= lines[name].depth(mid_) < FACES[name] or slope.depth(mid_) > -3.0 or channel_line.depth(mid_) > -3.0:
                    continue
                asked += 1
                h0, h1, h2, h3 = (made.solid(q) for q in ((gx, gz), (gx + 2, gz), (gx + 2, gz + 2), (gx, gz + 2)))
                g = max(math.hypot(h1 - h0, h2 - h1), math.hypot(h2 - h3, h3 - h0), math.hypot(h1 - h0, h3 - h0), math.hypot(h2 - h1, h2 - h3)) / 2.0
                if g > face:
                    face, face_at = g, mid_
    ok("no bank steeper than a swimmer walks out over", 0.05 < steep <= STEEPEST and all(rolls.values()) and asked > 20000 and face <= STEEPEST,
       "the steepest %.1f degrees, at (%.0f, %.0f); of %d squares of 2 m on the banks, every one asked, the steepest %.1f at (%.0f, %.0f) (27.5 at most)%s" % (
           math.degrees(math.atan(steep)), at[0], at[1], asked, math.degrees(math.atan(face)), *(face_at or (0, 0)), "" if all(rolls.values()) else "; the roll is not taken out along: %s" % ", ".join(n for n, r in rolls.items() if r is None)))
    # 7. neither bank ruled, and neither the other's twin
    straight, twin = 0.0, 1e9
    for name in NATURAL:
        left, right = banks(name, Ground(stored))
        straight = max(straight, ruled(left), ruled(right))
        apart = []
        for q in mids[name]:
            if q[5] < (110.0 if name == MOUTH else 15.0) or q[5] > mids[name][-1][5] - 15.0:      # (past the mouth's bend into the lake, and short of the round end)
                continue
            apart.append(min(E.seg_dist(q[:2], a, b) for a, b in zip(left, left[1:])) - min(E.seg_dist(q[:2], a, b) for a, b in zip(right, right[1:])))
        if len(apart) < 10:      # (under 50 m of bank says nothing of how it wanders)
            continue
        lean = sum(apart) / len(apart)
        twin = min(twin, math.sqrt(sum((v - lean) ** 2 for v in apart) / len(apart)))
    ok("neither bank is ruled, nor the other's twin", straight <= 130.0 and twin >= 0.5,
       "the longest straight stretch %.0f m (130 at most); the two banks' distances from the middle differ by %.2f m from place to place (0.5 or more)" % (straight, twin))
    print("OXGATE_ARM: %s" % ("FAIL (%s)" % ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    if "--write" in sys.argv:
        for _name, _text in scenes().items():
            with open(os.path.join(SCENES, _name + ".tscn"), "w", encoding="utf-8", newline="\n") as _f:
                _f.write(_text)
            print("wrote mods/base/blocks/%s.tscn" % _name)
    sys.exit(check())
