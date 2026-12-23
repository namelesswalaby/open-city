#!/usr/bin/env python3
"""Oxgate's ground and water, before and after item 777's river (walaby, 2026-12-21: "maybe the best place to start is
with the terrain changes?"). It reads the game's own height grid (region.json) and lays 777's Wend and second channel
into it by the generator's own rules, four ways. Numbers and a drawing: nothing in the game reads it.

    python tools/plan_oxgate_ground.py            the numbers and the checks (PLAN_GROUND: PASS or FAIL)
    python tools/plan_oxgate_ground.py --draw     and art/map/oxgate_ground.png, oxgate_ground_rail.png
    --break=bed | flat | bridge | track | dam | deck   made faults, each must FAIL

x east, z south, metres; heights over the sea, which is where every river lies today (0). "held" keeps
the water round the town up at the top of four sloped rapids, as the map's "waters" do for the reservoir. The land's corners are
100 m apart, so no bank can be shaped finer than that.

The gorge is what was built (Windows 723 on), and it cuts the bank "held" counted on, so "held" is drawn by --draw and is not judged.
"""
import contextlib
import heapq
import io
import math
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import make_region as M                     # noqa: E402  (its curve, its smooth step, its bank and bed)
import plan_oxgate_wend as W                # noqa: E402  (777's lines and buildings)

BREAK = W.BREAK
MAP = W.load_map()
OI, OJ = MAP["heights"]["origin"]
ROWS = MAP["heights"]["rows"]
CELL = 100.0
SQUARE = open(os.path.join(W.ROOT, "core", "square.gd"), encoding="utf-8").read()
ROAD_HALF, EASE = (float(re.search(r"const %s := ([0-9.]+)" % n, SQUARE).group(1)) for n in ("ROAD_HALF", "RAMP_EASE"))     # a square's slope: level in the streets, eased
VIEW = (-8900, 6000, -4800, 10300)
MARGIN = 15.0                               # corners this far past a river's true edge are still its bed: 75 m for the channel, the generator's own RIVER_REACH
RIVERS = [("the Wend", W.WEND, W.W_WEND, W.CLEAR_WEND), ("the channel", W.CHANNEL, W.W_CHANNEL, W.CLEAR_CHANNEL)]
STEPS = [(1100.0, 5.0), (3100.0, 10.0), (5400.0, 16.0), (6300.0, 22.0)]      # the held water: the foot of each rise, metres down 777's Wend from Lowside, and the level it climbs to (New Crucible rows 386 and 389)
RAPID = 1 / 25.0                            # each rise is a slope of water, as a motorboat drove up and down in tools/boat_slope.gd (Windows 639)
WAYS_OUT = [("gorge", 0.0, []), ("terraces", 400.0, []), ("valley", 900.0, []), ("held", 0.0, STEPS)]   # how far from the middle the land is back at its old height; the water's steps
HEAD = 10300.0                              # the held water ends here, inside the map: the land past it, to the south edge, is not cut
WHOLE = (-9650, 2300, -1900, 10400)         # the ground this lays rivers in, and its roads: past the present river's own banks
PLACES = [("Main at the highway", -6450, 7950), ("Main at Water Street", -8050, 7950), ("College Avenue at Main", -7150, 7950),
          ("Union Station", *W.UNION), ("hospital's ambulance door", *W.ER_DOOR), ("Gully's", -6416, 7788), ("Oxgate Motors", -6500, 7800),
          ("the Mall", -6160, 8245), ("flats, middle", -7950, 9350), ("old village", -6850, 6750)]
GROUPS = {"strip": "the strip", "hospital": "hospital and clinic", "medical": "hospital and clinic", "clinic": "hospital and clinic", "mall": "the Mall",
          "mainnorth": "Main's shops", "mainsouth": "Main's shops", "dealer": "Main's shops", "flats": "the flats", "edge": "the east edge",
          "row": "old village", "paddock": "old village", "sale": "old village", "steves": "old village"}
HOSPITAL_AT = (-6450.0, 7650.0)             # Station Street's signal on the highway: 325 m of street, on the land, from the door
RAIL_GRADE = 0.01


def samples(run):
    c = M.Curve(M.through([tuple(p) for p in run]))
    n = int(c.length // 10) + 1
    return [c.at(c.length * k / n)[:2] for k in range(n + 1)]


LINES = [(n, samples(r), w, clear) for n, r, w, clear in RIVERS]


def near(p, line):
    """How far p is from one of LINES' lines (points 10 m apart): exact, passing over each 200 m that cannot be nearest."""
    firsts = [math.dist(line[k], p) for k in range(0, len(line) - 1, 20)]
    best = min(firsts)
    for k, d in enumerate(firsts):
        if d - 201 > best:
            continue
        for (ax, az), (bx, bz) in zip(line[k * 20:k * 20 + 20], line[k * 20 + 1:k * 20 + 21]):
            dx, dz = bx - ax, bz - az
            t = min(1.0, max(0.0, ((p[0] - ax) * dx + (p[1] - az) * dz) / (dx * dx + dz * dz or 1.0)))
            best = min(best, math.hypot(p[0] - ax - t * dx, p[1] - az - t * dz))
    return best


class Ground:
    """The land's corners, before (reach None) or with the rivers laid in."""
    def __init__(self, reach=None, steps=()):
        self.reach, self.steps, self.level, self.moved = reach, steps, steps[-1][1] if steps else 0.0, {}
        if reach is None:
            return
        x0, z0, x1, z1 = -9600, 1400, -400, 10500
        for i in range(int(x0 / CELL), int(x1 / CELL) + 2):
            for j in range(int(z0 / CELL), int(z1 / CELL) + 1):
                self.moved[(i, j)] = self.shaped(i, j)

    def shaped(self, i, j):
        h, p = self.old(i, j), ((i - .5) * CELL, (j - .5) * CELL)
        if self.steps and p[1] > HEAD:
            return h
        for _, line, wide, _ in LINES:
            if (wide, i, j) not in NEAR:
                NEAR[(wide, i, j)] = near(p, line)
            d, bed = NEAR[(wide, i, j)], wide / 2 + MARGIN
            if d <= bed:
                return h if BREAK == "bed" else M.RIVER_BED + self.water(*p)
            if self.reach and h > M.BANK:
                h = M.BANK + (h - M.BANK) * M.smooth(bed, self.reach, d)
        return h

    def water(self, x, z):
        """The level water stands at here: along the Wend it climbs each rapid in turn, the channel is at the top, or 0."""
        if not self.steps:
            return 0.0
        if (x, z) not in HELD:
            line = LINES[0][1]
            q = min(range(0, len(line), 20), key=lambda n: math.dist(line[n], (x, z)))
            d, ch = min((math.dist((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (x, z)), (n + t) * 10.0)
                        for n in range(max(0, q - 21), min(len(line) - 1, q + 21)) for a, b in [line[n:n + 2]]
                        for t in [min(1.0, max(0.0, ((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / (math.dist(a, b) ** 2 or 1.0)))])
            HELD[(x, z)] = 1e9 if near((x, z), LINES[1][1]) < d else ch
        return self.level_at(HELD[(x, z)])

    def level_at(self, ch):
        h = 0.0
        for foot, level in self.steps:
            if ch >= foot:
                h = min(level, h + (ch - foot) * RAPID)
        return h

    def wet(self, x, z):
        h = self.at(x, z)
        return h < 0 or bool(self.level) and h < self.level and min(near((x, z), q[1]) - q[2] / 2 for q in LINES) < MARGIN + CELL and h < self.water(x, z)

    @staticmethod
    def old(i, j):
        i, j = min(max(i - OI, 0), len(ROWS[0]) - 1), min(max(j - OJ, 0), len(ROWS) - 1)
        return 2.0 if BREAK == "flat" else ROWS[j][i]

    def corner(self, i, j):
        return self.moved.get((i, j)) if (i, j) in self.moved else self.old(i, j)

    def at(self, x, z):
        """core/square.gd _land_of without the roll: level across a street, eased between."""
        i, j = math.floor(x / CELL + .5), math.floor(z / CELL + .5)
        fu, fv = ease(x - i * CELL), ease(z - j * CELL)
        a, b, c, d = self.corner(i, j), self.corner(i + 1, j), self.corner(i, j + 1), self.corner(i + 1, j + 1)
        return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv


NEAR, HELD = {}, {}


def ease(s):
    t = min(1.0, max(0.0, (s + CELL / 2 - ROAD_HALF) / (CELL - 2 * ROAD_HALF)))
    if t < EASE:
        return t * t / (2 * EASE * (1 - EASE))
    if t > 1 - EASE:
        return 1 - (1 - t) ** 2 / (2 * EASE * (1 - EASE))
    return (t - EASE / 2) / (1 - EASE)


def shore(g, z, start=-8200.0, end=-8050.0):
    """Going east from the channel's middle at z: where the water ends."""
    x = start
    while g.wet(x, z) and x < end:
        x += 0.5
    return x


def within(p):
    return WHOLE[0] < p[0] < WHOLE[2] and WHOLE[1] < p[1] < WHOLE[3]


def wets(g, run):
    """Each stretch of a road under water: (from, to, middle point, the river)."""
    out, ch, cur = [], 0.0, None
    for a, b in zip(run, run[1:]):
        L = math.dist(a[:2], b[:2])
        for k in range(int(L // 2) or 1):
            p = (a[0] + (b[0] - a[0]) * k * 2 / L, a[1] + (b[1] - a[1]) * k * 2 / L)
            if within(p) and g.wet(*p):
                cur = (cur[0], ch + 2 * k, cur[2] + [p]) if cur else (ch + 2 * k, ch + 2 * k, [p])
            elif cur:
                out.append(cur)
                cur = None
        ch += L
    return [(a, b, ps[len(ps) // 2]) for a, b, ps in out if b - a > 20]


def along(run, ch):
    for a, b in zip(run, run[1:]):
        L = math.dist(a[:2], b[:2])
        if ch <= L:
            return (a[0] + (b[0] - a[0]) * ch / L, a[1] + (b[1] - a[1]) * ch / L)
        ch -= L
    return tuple(run[-1][:2])


ROAD_GRADE = 0.05                           # a road's climb to its bridge: 1 in 20


def road(g, run, ws):
    """The road's own height along it, raised only: over the boats where it is wet, and nowhere steeper than ROAD_GRADE.
    Returns for each wet stretch the length up on a deck or bank (over 1 m off the land) and the deck's height over the water."""
    pts, ch = [], 0.0
    for a, b in zip(run, run[1:]):
        L = math.dist(a, b)
        for k in range(max(1, int(L // 5))):
            p = (a[0] + (b[0] - a[0]) * k * 5 / L, a[1] + (b[1] - a[1]) * k * 5 / L)
            if WHOLE[0] - 1000 < p[0] < WHOLE[2] + 1000 and p[1] > WHOLE[1] - 1000:
                pts.append([ch + 5 * k, g.at(*p)])
        ch += L
    top = [max(h, 0.0) for _, h in pts]
    for s, need in ws:
        for n, (c, _) in enumerate(pts):
            if s[0] - 5 <= c <= s[1] + 5:
                top[n] = max(top[n], need)
    for order in (range(1, len(pts)), range(len(pts) - 2, -1, -1)):
        for n in order:
            m = n - 1 if order.step > 0 else n + 1
            top[n] = max(top[n], top[m] - abs(pts[n][0] - pts[m][0]) * ROAD_GRADE)
    out = []
    for s, _ in ws:
        mid = min(range(len(pts)), key=lambda n: abs(pts[n][0] - (s[0] + s[1]) / 2))
        a = b = mid
        while a > 0 and top[a] - pts[a][1] > 1.0:
            a -= 1
        while b < len(pts) - 1 and top[b] - pts[b][1] > 1.0:
            b += 1
        deck = [(pts[n][0], top[n]) for n in range(a, b + 1)]        # a deck does not sag: no lower than straight across from any place on it to any other
        hull = []
        for q in deck:
            while len(hull) > 1 and (hull[-1][1] - hull[-2][1]) * (q[0] - hull[-2][0]) <= (q[1] - hull[-2][1]) * (hull[-1][0] - hull[-2][0]):
                hull.pop()
            hull.append(q)
        at = pts[mid][0]
        high = next(p0[1] + (p1[1] - p0[1]) * (at - p0[0]) / (p1[0] - p0[0]) for p0, p1 in zip(hull, hull[1:]) if p0[0] <= at <= p1[0])
        out.append((pts[b][0] - pts[a][0], high, hull))
    return out


def passage(g):
    """How wide the channel is where it is narrowest, 2 m deep or more, from its mouth on the Wend to where it rejoins:
    the widest way through on a 5 m net (each place's room is its distance to the nearest that is too shallow)."""
    step, line = 5.0, LINES[1][1]
    net_ = {}
    for x, z in line:
        for a in range(-24, 25):
            for b in range(-24, 25):
                net_[(round(x / step) + a, round(z / step) + b)] = 0
    deep = {k for k in net_ if g.at(k[0] * step, k[1] * step) <= g.water(k[0] * step, k[1] * step) - 2 and not (BREAK == "dam" and abs(k[0] * step + 6450) < 10)}
    room, heap = {}, []
    for k in deep:
        if any((k[0] + a, k[1] + b) not in deep for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            heapq.heappush(heap, (0.5, k, k))
    while heap:
        q, k, src = heapq.heappop(heap)
        if k in room:
            continue
        room[k] = q
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                m = (k[0] + a, k[1] + b)
                if m in deep and m not in room:
                    heapq.heappush(heap, (math.dist(m, src) + .5, m, src))
    ends = [max((k for k in deep if math.dist((k[0] * step, k[1] * step), e) < 60), key=room.get, default=None) for e in (line[30], line[-30])]
    if None in ends:
        return 0.0, tuple(line[30])
    seen, heap = set(), [(-room[ends[0]], ends[0], ends[0])]
    while heap:
        w, k, at = heapq.heappop(heap)
        if k in seen:
            continue
        seen.add(k)
        if k == ends[1]:
            return -w * 2 * step, (at[0] * step, at[1] * step)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m = (k[0] + a, k[1] + b)
            if m in deep and m not in seen:
                heapq.heappush(heap, (max(w, -room[m]), m, m if -room[m] > w else at))
    return 0.0, (-6450.0, 6425.0)


def tracks(g, bridges):
    """Every road the Wend Line crosses: (metres along the line, the road, the place, the road's height there)."""
    line, _ = W.fillet(W.railway_points())
    out = []
    for w in MAP["ways"]:
        run = [p[:2] for p in w["run"]]
        for c, p in W.crossings(run, line):
            h, d = g.at(*p), c
            for a, e in zip(w["run"], w["run"][1:]):    # a run's third number is its road's own height: a deck or a ramp
                L = math.dist(a[:2], e[:2])
                if d <= L:
                    if len(a) + len(e) > 4 and BREAK != "deck":
                        ha, he = (q[2] if len(q) > 2 else g.at(*q[:2]) for q in (a, e))
                        h = ha + (he - ha) * d / L
                    break
                d -= L
            for b in bridges:
                if b[0] == w["name"]:
                    for (c0, h0), (c1, h1) in zip(b[6], b[6][1:]):
                        if c0 <= c <= c1:
                            h = max(h, h0 + (h1 - h0) * (c - c0) / (c1 - c0))
            out.append((min(W.crossings(line, run), key=lambda q: math.dist(q[1], p))[0], w["name"], p, h))
    return sorted(out)


def metres(prof, on):
    """How much of the line a thing is true of: whole between two places where it is, half where it is at one end."""
    return sum((b[0] - a[0]) * (p + q) / 2 for a, b, p, q in zip(prof, prof[1:], on, on[1:]))


def rail(g, roads, forced=(), move=None):
    """The least the Wend Line must be cut below or lifted above the land to keep 1 in 100, its ends at the land's own
    height and level for 300 m there (777's LEVEL_ENDS), boats under its bridge, and every road (moved up or down by at most what `move` gives it) passed over or under with room: by halving
    on that depth, following every height the rail can still be at. Returns it, the length, the length over water, the
    rail's profile, what it does at each road, and its bridge over the channel. forced: {road: "over" or "level"}."""
    move = move or {}
    line, _ = W.fillet(W.railway_points())
    pts, ch = [], 0.0
    for a, b in zip(line, line[1:]):
        L = math.dist(a, b)
        for k in range(max(1, int(L // 20))):
            q = k * 20.0
            p = (a[0] + (b[0] - a[0]) * q / L, a[1] + (b[1] - a[1]) * q / L)
            pts.append((ch + q, p, g.at(*p)))
        ch += L
    pts.append((ch, line[-1], g.at(*line[-1])))
    for c in [W.LEVEL_ENDS, ch - W.LEVEL_ENDS] + [q[0] + e for q in roads for e in (-15.0, 0.0, 15.0)]:      # the level ends and each bridge's own edges, exactly
        p = along(line, c)
        pts.append((c, p, g.at(*p)))
    pts.sort(key=lambda q: q[0])
    wet = [c for c, p, _ in pts if g.wet(*p)]
    spanned = [any(abs(c - w) <= MARGIN + CELL for w in wet) for c, _, _ in pts]
    at = {}
    for c, name, _, h in roads:
        for m in range(1, len(pts) - 1):
            if abs(pts[m][0] - c) <= 15.001:            # the road's width, and a little
                at.setdefault(m, []).append((h, dict(forced).get(name), move.get(name, 0.0)))

    def allowed(n, d):
        _, p, h = pts[n]
        if pts[n][0] <= W.LEVEL_ENDS + 1e-6:
            return [(pts[0][2],) * 2]
        if pts[n][0] >= ch - W.LEVEL_ENDS - 1e-6:
            return [(pts[-1][2],) * 2]
        ok = [(g.water(*p) + W.CLEAR_CHANNEL + W.DEPTH, 90.0) if spanned[n] else (h - d, h + d)]        # on the bridge, a square's length of bank each side too
        for road_h, how, by in [] if BREAK == "track" else at.get(n, []):
            two = [(-90.0, road_h + by - W.DEPTH - W.CLEAR_TRAIN), (road_h - by + W.CLEAR_ROAD + W.DEPTH, 90.0)]
            two = two[1:] if how == "over" else [(road_h, road_h)] if how == "level" else two
            ok = [(max(a, c), min(b, e)) for a, b in ok for c, e in two if max(a, c) <= min(b, e)]
        return ok

    def follow(d):
        sets = [allowed(0, d)]
        for n in range(1, len(pts)):
            step = (pts[n][0] - pts[n - 1][0]) * RAIL_GRADE
            new = sorted((max(a - step, c), min(b + step, e)) for a, b in sets[-1] for c, e in allowed(n, d) if max(a - step, c) <= min(b + step, e) + 1e-9)
            if not new:
                return None
            sets.append(new)
        return sets
    a, b = 0.0, 90.0
    for _ in range(18):
        a, b = (a, (a + b) / 2) if follow((a + b) / 2) else ((a + b) / 2, b)
    if not follow(b):                                   # no way at any depth
        return 90.0, ch, sum(g.wet(*p) for _, p, _ in pts) * 20.0, [(c, h, h) for c, _, h in pts], [q + (q[3], False) for q in roads], (0, 0)
    sets, y, out = follow(b), pts[-1][2], [pts[-1][2]]
    for n in range(len(pts) - 2, -1, -1):               # back along it, keeping to the land where it can
        step = (pts[n + 1][0] - pts[n][0]) * RAIL_GRADE + 1e-9
        y = min((min(max(pts[n][2], max(c, y - step)), min(e, y + step)) for c, e in sets[n] if max(c, y - step) <= min(e, y + step) + 1e-6), key=lambda v: abs(v - pts[n][2]))
        out.append(y)
    out.reverse()
    prof = [(c, h, v) for (c, _, h), v in zip(pts, out)]
    did = []
    for c, name, p, h in roads:
        v = min(prof, key=lambda q: abs(q[0] - c))[2]
        did.append((c, name, p, h, v, v >= h - move.get(name, 0.0) + W.CLEAR_ROAD + W.DEPTH - .05 or v <= h + move.get(name, 0.0) - W.DEPTH - W.CLEAR_TRAIN + .05))
    high = [v - h for (_, h, v), on in zip(prof, spanned) if on]
    return b, ch, metres(prof, [g.wet(*p) for _, p, _ in pts]), prof, did, (metres(prof, spanned), max(high, default=0.0))


def net(g):
    """The game's roads as a graph, cut where the water is: every wet stretch is one bridge."""
    ways = [w for w in MAP["ways"] if not w.get("closed")]
    nodes, edges, bridges = {}, {}, []
    key = lambda p: (round(p[0] / 5), round(p[1] / 5))
    for w in ways:
        run = [p[:2] for p in w["run"]]
        ws = wets(g, run) if any(within(p) for p in run) else []
        ch = 0.0
        for a, b in zip(run, run[1:]):
            L = math.dist(a, b)
            tag = None
            for s in ws:
                if s[0] < ch + L and s[1] > ch:
                    tag = (w["name"], round(s[2][0]), round(s[2][1]))
            for p, q in ((a, b), (b, a)):
                edges.setdefault(key(p), []).append((key(q), L, tag))
            ch += L
        bridges += [(w["name"], round(s[2][0]), round(s[2][1])) for s in ws]
    return edges, bridges


def crosses(n, m, line):
    k = (n, m, len(line), line[0][0])
    if k not in CROSS:
        CROSS[k] = bool(W.crossings([[n[0] * 5, n[1] * 5], [m[0] * 5, m[1] * 5]], line))
    return CROSS[k]


CROSS = {}


def reach(edges, start, shut=(), line=()):
    s = (round(start[0] / 5), round(start[1] / 5))
    best, heap = {s: 0.0}, [(0.0, s)]
    while heap:
        d, n = heapq.heappop(heap)
        if d > best[n]:
            continue
        for m, L, tag in edges.get(n, ()):
            if tag in shut:
                continue
            if line and crosses(n, m, line):
                continue
            if d + L < best.get(m, 1e18):
                best[m] = d + L
                heapq.heappush(heap, (d + L, m))
    return best


def blocks():
    out = {}
    for c in MAP["cells"]:
        b = c["block"]
        if "oxgate_" in b and not b.startswith("base:oxgate_gorge_"):      # (the river's own blocks stand on its bank by design)
            out.setdefault(GROUPS.get(b.split("oxgate_")[1].split("_")[0], "?"), []).append(tuple(c["at"]))
    return out


def ok(bad, name, good, why):
    print("  %-44s %s  %s" % (name, "pass" if good else "FAIL", why))
    if not good:
        bad.append(name)


def study():
    before, bad = Ground(), []
    print("HEIGHTS TODAY, over the sea: " + "; ".join("%s %.1f" % (n, before.at(x, z)) for n, x, z in PLACES))
    ok(bad, "the grid read is the game's", abs(before.at(-6450, 7950) - 31.6) < .05 and abs(before.at(-8050, 7950) - 29.2) < .05, "Main at the highway 31.6, at Water Street 29.2 (Codex's own reading)")
    res = {}
    ways = WAYS_OUT if "--draw" in sys.argv else [w for w in WAYS_OUT if w[0] != "held"]
    with ProcessPoolExecutor(len(ways)) as pool:        # each way laid in and measured on its own
        for (name, _, _), (words, r, b) in zip(ways, pool.map(one, ways)):
            print(words, end="")
            res[name] = r
            bad += b if name != "held" else []      # (not built, so not judged)
    return before, res, bad


def one(way):
    words = io.StringIO()
    with contextlib.redirect_stdout(words):
        r, bad = lay(*way)
    return words.getvalue(), r, bad


def lay(name, far, level):
    before, bad, g = Ground(), [], Ground(far, level)
    r = {"g": g}
    print("\n%s: %s" % (name.upper(), "the land stands as it is and the water round the town is held at %.0f m" % level[-1][1] if level else "the land stands as it is up to the water's edge" if not far else "the land comes down to the river over %.0f m from its middle" % far))
    r["places"] = [(n, g.at(x, z)) for n, x, z in PLACES]
    print("  heights: " + "; ".join("%s %.1f" % q for q in r["places"]))
    r["cut"] = {}
    for grp, at in sorted(blocks().items()):
        drop = [max(before.corner(i + a, j + b) - g.corner(i + a, j + b) for a in (0, 1) for b in (0, 1)) for i, j in at]
        fall = [max(g.corner(i + a, j + b) for a in (0, 1) for b in (0, 1)) - min(g.corner(i + a, j + b) for a in (0, 1) for b in (0, 1)) for i, j in at]
        r["cut"][grp] = (sum(d > 1 for d in drop), len(at), max(drop), max(fall))
    print("  built blocks lowered over 1 m: " + "; ".join("%s %d of %d (most %.0f m, steepest block falls %.0f m)" % ((k,) + v) for k, v in r["cut"].items()))
    r["park"] = []
    for z in (7650, 7950, 8250):
        s = shore(g, z)
        r["park"].append((z, s, -8057 - s, g.at(-8057, z) - g.water(s, z)))
    print("  Water Street's riverside: " + "; ".join("at z %d dry for %.0f m from the water to the street's kerb, climbing %.0f m" % (z, w, h) for z, _, w, h in r["park"]))
    r["bridges"] = []
    for w in MAP["ways"]:
        run = [p[:2] for p in w["run"]]
        if not any(within(p) for p in run):
            continue
        ws = [(s, min(LINES, key=lambda q: near(s[2], q[1]))) for s in wets(g, run)]
        for (s, river), (long, deck, hull) in zip(ws, road(g, run, [(s, g.water(*s[2]) + q[3] + W.DEPTH) for s, q in ws])):
            r["bridges"].append((w["name"], river[0], s[2], s[1] - s[0], deck, long, hull))
    for b in r["bridges"]:
        print("    bridge: %-15s over %-11s at (%.0f, %.0f): %3.0f m of water, %4.0f m of bridge and ramp, the road at %2.0f m, %2.0f over the water" % (b[0], b[1], b[2][0], b[2][1], b[3], b[5], b[4], b[4] - g.water(*b[2])))
    roads = tracks(g, r["bridges"])
    by = next((k / 2 for k in range(21) if rail(g, roads, (), {q[1]: k / 2 for q in roads})[0] < 90), 10.0)      # the least that will do, to half a metre
    move = {q[1]: by for q in roads} if by else {}
    for n in list(move):                                # and only the roads that cannot stay as they are
        less = {k: v for k, v in move.items() if k != n}
        if rail(g, roads, (), less)[0] < 90:
            move = less
    r["rail"], total, wet, r["line"], r["tracks"], span = rail(g, roads, (), move)
    print("  the Wend Line, grade alone, NOT clear of the roads: at best cut or lifted %.1f m" % rail(g, [])[0])
    print("    its bridge over the channel: %.0f m long, up to %.0f m over the ground or bed under it" % span)
    asked = rail(g, [q for q in roads if q[1] in ("row_4_1", "col_-3_2")], {"row_4_1": "over", "col_-3_2": "level"})[0]
    print("    as 777 has it, over row_4_1 and level across col_-3_2, both roads at their own heights: %s" % ("no line keeps 1 in 100" if asked >= 90 else "%.1f m" % asked))
    print("  the Wend Line at 1 in 100, %.1f km: at best cut or lifted %.1f m from the land level for 300 m at both ends, %s; %.1f km of it cut or lifted over 2 m; %.0f m over water" % (total / 1000, r["rail"], "roads moved: " + (", ".join("%s by %.1f m" % q for q in move.items()) or "none"), metres(r["line"], [abs(v - h) > 2 for _, h, v in r["line"]]) / 1000, wet))
    print("    its two ends, ground / rail: " + "; ".join("%.1f km %.0f / %.0f" % (c / 1000, h, t) for c, h, t in r["line"] if any(abs(c - k) < 10 for k in (0, 500, 1000, 1500, 2000, 3000, total - 3000, total - 2000, total - 1000, total - 500)))
          + "; the end %.0f / %.0f" % r["line"][-1][1:])
    for c, n, p, h, v, _ in r["tracks"]:
        print("    %5.2f km: %s %-15s at (%.0f, %.0f), the road at %.1f m, the rail at %.1f%s" % (c / 1000, "over " if v > h else "under", n, p[0], p[1], h, v,
              "; the road must %s %.1f m" % (("go down", h + W.CLEAR_ROAD + W.DEPTH - v) if v > h else ("come up", v + W.DEPTH + W.CLEAR_TRAIN - h)) if (h - W.DEPTH - W.CLEAR_TRAIN + .05 < v < h + W.CLEAR_ROAD + W.DEPTH - .05) else ""))
    ring = [q for q in r["tracks"] if q[1] == "ring"]
    ways = {w["name"]: w["run"] for w in MAP["ways"]}
    ok(bad, "%s: a raised road is met at its deck" % name, all(abs(h - W.height_at(ways[n], p)) < .05 for _, n, p, h, _, _ in ring) and bool(ring), "; ".join("%s at %.1f m, over ground at %.1f, the rail at %.1f" % (n, h, g.at(*p), v) for _, n, p, h, v, _ in ring))
    ok(bad, "%s: the railway clears every road" % name, all(q[5] for q in r["tracks"]), "%d of %d passed with 7 m under a road's deck or 5 m over the road" % (sum(q[5] for q in r["tracks"]), len(r["tracks"])))
    banks = []
    for i, j in g.moved:
        c = ((i - .5) * CELL, (j - .5) * CELL)
        if within(c) and MARGIN < min(near(c, q[1]) - q[2] / 2 for q in LINES) < MARGIN + CELL:
            banks.append((g.corner(i, j) - g.water(*c), c))
    banks.sort()
    print("  the banks over the water, all the way from Lowside: lowest %.1f m at (%.0f, %.0f), middle %.0f, highest %.0f" % ((banks[0][0],) + banks[0][1] + (banks[len(banks) // 2][0], banks[-1][0])))
    if level:
        rim = min((g.corner(i, j), (i - .5) * CELL, (j - .5) * CELL) for i, j in g.moved if (j - .5) * CELL > HEAD and min(near(((i - .5) * CELL, (j - .5) * CELL), q[1]) - q[2] / 2 for q in LINES) < MARGIN + CELL)
        ok(bad, "%s: the water is shut in before the map's edge" % name, rim[0] >= level[-1][1] + 1.5, "past z %.0f the land by it is lowest at (%.0f, %.0f): %.1f m" % (HEAD, rim[1], rim[2], rim[0]))
        line, deep = LINES[0][1], []
        for n in range(0, len(line) - 1):                # a strip 12 m wide down the middle, every 2.5 m, to the channel's mouth
            (ax, az), (bx, bz) = line[n], line[n + 1]
            L = math.dist(line[n], line[n + 1]) or 1.0
            if not 800 <= n * 10 <= 6700:
                continue
            for t in (0.0, .25, .5, .75):
                for e in (-6, -3, 0, 3, 6):
                    x, z = ax + (bx - ax) * t - (bz - az) / L * e, az + (bz - az) * t + (bx - ax) / L * e
                    deep.append((g.water(x, z) - g.at(x, z), (n + t) * 10))
        each, was = [], 0.0
        for c, v in level:
            each.append("%.1f" % min(d for d, at in deep if c - 50 <= at <= c + (v - was) / RAPID + 50))
            was = v
        ok(bad, "%s: a boat has water under it all the way up" % name, min(deep)[0] >= 2.0, "least %.1f m, %.1f km from Lowside; at the four rapids %s m" % (min(deep)[0], min(deep)[1] / 1000, ", ".join(each)))
        ok(bad, "%s: the land holds the water in" % name, banks[0][0] >= 1.5, "rapids of %s m from %s" % (", ".join("%.0f" % (b - a) for a, b in zip([0] + [v for _, v in level], [v for _, v in level])),
           ", ".join("(%.0f, %.0f)" % LINES[0][1][int(c // 10)] for c, _ in level)))
    drive = lambda e, shut=(), line=(): reach(e, (-8050.0, 7950.0), shut, line).get((round(HOSPITAL_AT[0] / 5), round(HOSPITAL_AT[1] / 5)))
    edges, brs = net(g)
    with_viaduct = {k: list(v) for k, v in edges.items()}
    ends = [(round(x / 5), round(8750 / 5)) for x in (-8050, -6450)]
    for m, n in (ends, ends[::-1]):
        with_viaduct[m].append((n, 1600.0, None))
    km = lambda v: "no way" if v is None else "%.1f km" % (v / 1000)
    print("  Water and Main to the hospital's signal: %s; Main shut at the first railroad: %s, over bridges; the island's own roads alone: %s; with Viaduct Street built: %s"
          % (km(drive(edges)), km(drive(edges, (), W.D.RAIL1)), km(drive(edges, brs, W.D.RAIL1)), km(drive(with_viaduct, brs, W.D.RAIL1[:3]))))
    vs = [g.at(x, 8750) for x in range(-8050, -6449, 5)]
    hw = next((b for b in r["bridges"] if b[0] == "col_-4_2" and b[1] == "the Wend"), None)
    print("  Viaduct Street's ground %.0f m at Water Street, %.0f at the highway, steepest 1 in %.0f; the highway's bridge leaves the land %.0f m from its junction"
          % (vs[0], vs[-1], 5 / max(1e-6, max(abs(b - a) for a, b in zip(vs, vs[1:]))), hw[6][0][0] + next(w["run"][0][1] for w in MAP["ways"] if w["name"] == "col_-4_2") - 8750 if hw else -1))
    r["towns"] = {}
    for d, b in W.detail_buildings():
        x, z = (sum(p[k] for p in b["poly"]) / len(b["poly"]) for k in (0, 1))
        r["towns"].setdefault(d, []).append(g.at(x, z))
    print("  the signed districts' lots stand at: " + "; ".join("%s %.0f to %.0f m" % (d, min(v), max(v)) for d, v in r["towns"].items()))
    edges, brs = net(g)
    if BREAK == "bridge":
        brs = brs[:1]
    whole = reach(edges, HOSPITAL_AT)
    outside = {"north, on the highway": (-6450, 5650), "west, on Main": (-9650, 7950), "east, on Main": (-3250, 7950), "south, on Water Street": (-8050, 9550), "south, on the highway": (-6450, 9550)}
    lost, far_most = [], (0, "")
    for b in brs:
        left = reach(edges, HOSPITAL_AT, (b,))
        for n, p in outside.items():
            k = (round(p[0] / 5), round(p[1] / 5))
            if k in whole and k not in left:
                lost.append((n, b[0]))
            elif k in whole and left[k] - whole[k] > far_most[0]:
                far_most = (left[k] - whole[k], "%s with %s's bridge at (%d, %d) shut" % ((n,) + b))
    r["net"] = (len(brs), lost, far_most)
    ok(bad, "%s: hospital reached with one bridge shut" % name, not lost, "%d road bridges, each shut in turn, from 5 sides; the longest way round is %.1f km more (%s)%s"
       % (len(brs), far_most[0] / 1000, far_most[1], "; LOST " + str(lost[:3]) if lost else ""))
    for rn, line, wide, _ in LINES:
        inside = [p for p in line if VIEW[0] < p[0] < VIEW[2] and VIEW[1] < p[1] < VIEW[3]]
        dry = [p for p in inside if not g.wet(*p)]
        ok(bad, "%s: %s is laid in" % (name, rn), len(dry) < 0.05 * len(inside), "%d of %d places down its middle are wet%s" % (len(inside) - len(dry), len(inside),
           "; pinched by (%.0f, %.0f)" % tuple(dry[len(dry) // 2]) if dry else ""))
    wide_, pinch = passage(g)
    ok(bad, "%s: the channel is joined end to end" % name, wide_ >= 5, "2 m deep all along; at the narrowest, about %.0f m wide by (%.0f, %.0f). No boat was tried" % ((wide_,) + pinch))
    trains = [("the Wend Line", W.fillet(W.railway_points())[0]), ("the first railroad", W.D.RAIL1), ("the second railroad", W.D.RAIL2)]
    r["trains"] = []
    for tn, line in trains:
        if not (isinstance(line, (list, tuple)) and len(line) > 1 and isinstance(line[0], (list, tuple))):
            continue
        left = reach(edges, HOSPITAL_AT, (), [q[:2] for q in line])
        r["trains"].append((tn, [n for n, p in outside.items() if (round(p[0] / 5), round(p[1] / 5)) not in left]))
    print("  a train stopped the whole length of a line, every road it crosses shut: " + "; ".join("%s: %s" % (t, "hospital reached from all 5 sides" if not v else "CUT OFF from " + ", ".join(v)) for t, v in r["trains"]))
    ok(bad, "%s: every road bridge is found" % name, len(r["bridges"]) == len(net(g)[1]) and len(brs) == len(r["bridges"]), "%d" % len(r["bridges"]))
    return r, bad


LOW, HIGH, WET = (66, 50, 28), (232, 211, 163), (57, 135, 229)


def land(h):
    return tuple(round(a + (b - a) * min(1.0, max(0.0, h / 32.0))) for a, b in zip(LOW, HIGH))


def plate(job):
    """One map's land and water, as bytes."""
    g, wide, tall, S = job
    out, step = bytearray(wide * tall * 3), 2
    for py in range(0, tall, step):
        row = bytearray()
        for px in range(0, wide, step):
            x, z = VIEW[0] + (px + 1) / S, VIEW[1] + (py + 1) / S
            if g.wet(x, z):
                c = WET
            else:
                h = g.at(x, z)
                shade = max(-.35, min(.35, (g.at(x + 14, z + 14) - h) / 14 * 1.4))
                c = tuple(int(max(0, min(255, v * (1 + shade)))) for v in land(h))
            row += bytes(c) * step
        for k in range(step):
            if py + k < tall:
                out[(py + k) * wide * 3:(py + k + 1) * wide * 3] = row[:wide * 3]
    return bytes(out)


def draw(before, res):
    """art/map/oxgate_ground.png: the land today and with the river two ways, and both cut through along Main Street."""
    from PIL import Image, ImageDraw, ImageFont
    font = lambda n, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", round(n * 1.2))
    INK, SOFT, PAGE = (255, 255, 255), (195, 194, 183), (26, 26, 25)
    W_, MAPW, TOP = 2475, 600, 190
    x0, z0, x1, z1 = VIEW
    S = MAPW / (x1 - x0)
    MAPH = round((z1 - z0) * S)
    im = Image.new("RGB", (W_, TOP + MAPH + 2750), PAGE)
    d = ImageDraw.Draw(im)
    d.text((15, 14), "Oxgate's ground, before and after the river", INK, font(40, True))
    d.text((15, 68), "The town stands about 30 m above the sea, where every river lies today. So the river cuts a gorge, or the land slopes down, or the water is held up.", SOFT, font(24))
    shows = [("Today", before, "no river near the town"), ("Gorge", res["gorge"]["g"], "the town stays up, the river runs in a gorge"), ("Valley", res["valley"]["g"], "the land slopes down, the game's usual way"), ("Water held up", res["held"]["g"], "the river stands 7 to 9 m below the town")]
    with ProcessPoolExecutor(4) as pool:
        plates = [Image.frombytes("RGB", (MAPW, MAPH), q) for q in pool.map(plate, [(g, MAPW, MAPH, S) for _, g, _ in shows])]
    for n, (name, g, words) in enumerate(shows):
        ox = 15 + n * (MAPW + 15)
        P = lambda x, z: (ox + (x - x0) * S, TOP + (z - z0) * S)
        d.text((ox, TOP - 70), name, INK, font(28, True))
        d.text((ox, TOP - 34), words, SOFT, font(20))
        im.paste(plates[n], (ox, TOP))
        for _, b in W.detail_buildings():
            x, z = (sum(p[k] for p in b["poly"]) / len(b["poly"]) for k in (0, 1))
            q = P(x, z)
            d.point(q, fill=(60, 60, 60) if g.at(x, z) > 12 else (205, 200, 190))
        for w in MAP["ways"]:
            pts = [P(*p[:2]) for p in w["run"] if x0 <= p[0] <= x1 and z0 <= p[1] <= z1]
            if len(pts) > 1:
                d.line(pts, fill=(20, 20, 20), width=3)
        for grp, at in blocks().items():
            for i, j in at:
                a, b = P(i * CELL - 46, j * CELL - 46), P(i * CELL + 46, j * CELL + 46)
                d.rectangle(a + b, outline=(20, 20, 20), width=1)
        if n == 0:
            for _, line, wide, _ in LINES:
                for side in (-1, 1):
                    e = W.offset([list(p) for p in line[::4]], side * wide / 2)
                    q = [P(*p) for p in e]
                    for k in range(0, len(q) - 1, 2):
                        if all(ox < v[0] < ox + MAPW and TOP < v[1] < TOP + MAPH for v in q[k:k + 2]):
                            d.line(q[k:k + 2], fill=WET, width=2)
        def tag(x, z, words, anchor="mm"):
            q, f = P(x, z), font(18, True)
            b = d.textbbox(q, words, font=f, anchor=anchor)
            d.rectangle((b[0] - 5, b[1] - 3, b[2] + 5, b[3] + 3), fill=PAGE)
            d.text(q, words, INK, f, anchor=anchor)
        tag(-6850, 6750, "Old village")
        tag(-7770, 7800, "Downtown (planned)")
        tag(-6130, 8260, "Mall")
        tag(-7930, 9330, "Flats")
        tag(-6190, 7690, "Hospital")
        tag(-7050, 8480, "Old houses (planned)")
        if n:
            tag(-5230, 7700, "The Wend")
            tag(-8560, 8300, "Channel")
            tag(-7000, 6190, "a road lies in the water here")
        if n == 3:
            tag(-5190, 6560, "top rapid")
    y = TOP + MAPH + 16
    d.text((15, y), "Height over the sea", SOFT, font(20))
    for k in range(160):
        d.rectangle((255 + k * 2, y + 6, 256 + k * 2, y + 28), fill=land(k / 5))
    d.text((250, y + 30), "0 m", SOFT, font(18))
    d.text((550, y + 30), "32 m", SOFT, font(18))
    d.rectangle((680, y + 6, 710, y + 28), fill=WET)
    d.text((722, y), "water", SOFT, font(20))
    d.rectangle((840, y + 6, 862, y + 28), outline=SOFT, width=2)
    d.text((874, y), "a block in the game today", SOFT, font(20))
    d.text((1200, y), "dots: planned buildings, not built", SOFT, font(20))
    d.text((1600, y), "North is up. Dashed: where the river would go.", SOFT, font(20))
    marks = [(-8050, "Water Street", "rs"), (-7770, "Downtown", "ms"), (-7150, "College Ave", "ms"), (-6450, "Highway", "rs"), (-6150, "Main's shops", "ls")]
    X0, X1 = -8700, -4950

    def panel(top, name, lo, hi, vs):
        d.text((15, top), name, INK, font(28, True))
        K, base = (W_ - 130) / (hi - lo), top + 345
        Q = lambda x, h: (100 + (x - lo) * K, base - h * vs)
        for h in (0, 10, 20, 30):
            d.line([Q(lo, h), Q(hi, h)], fill=(56, 56, 53), width=1)
            d.text((90, Q(lo, h)[1]), "%d m" % h, SOFT, font(18), anchor="rm")
        return Q, vs / K

    def dashes(pts, col=INK):
        for k in range(0, len(pts) - 4, 8):
            d.line(pts[k:k + 5], fill=col, width=2)

    y += 80
    for name, key in (("Gorge: cut through along Main Street", "gorge"), ("Valley: cut through along Main Street", "valley"), ("Water held up: cut through along Main Street", "held")):
        g = res[key]["g"]
        Q, tall = panel(y, name, X0, X1, 7.0)
        xs = range(X0, X1 + 1, 4)
        for x in xs:
            if g.wet(x, 7950):
                d.rectangle(Q(x - 2, g.water(x, 7950)) + Q(x + 2, -6), fill=WET)
        d.polygon([Q(x, max(-6, g.at(x, 7950))) for x in xs] + [Q(X1, -6), Q(X0, -6)], fill=(150, 126, 82))
        dashes([Q(x, before.at(x, 7950)) for x in xs])
        for b in res[key]["bridges"]:
            if b[0] == "row_5_1":
                on = [Q(c + next(w["run"][0][0] for w in MAP["ways"] if w["name"] == "row_5_1"), h) for c, h in b[6]]
                d.line(on, fill=(20, 20, 20), width=10)
                d.line(on, fill=INK, width=5)
                d.text((Q(b[2][0], 0)[0], Q(0, 15 if key == "held" else b[4])[1] + 12), "bridge %.0f m" % b[5], INK, font(20, True), anchor="mt")
        for x, words, side in marks:
            q = Q(x, 37)
            d.line([Q(x, g.at(x, 7950)), q], fill=SOFT, width=1)
            d.text((q[0] + {"r": 6, "m": 0, "l": -6}[side[0]], q[1] - 4), "%s, %.0f m" % (words, g.at(x, 7950)), SOFT, font(20), anchor=side)
        d.text((W_ - 25, Q(0, -6)[1] + 6), "Heights drawn %.0f times too tall. Dashed: today's ground. Looking north, west is left." % tall, SOFT, font(18), anchor="ra")
        y += 440
    wend = LINES[0][1]
    main = next(c for w in MAP["ways"] if w["name"] == "row_5_1" for c, _ in W.crossings(wend, [q[:2] for q in w["run"]]))
    for name, key, words in (("Gorge: by boat from Lowside (left) to Main Street's bridge, %.1f km" % (main / 1000), "gorge", "one river at one level: a boat goes all the way"),
                             ("Water held up: the same trip", "held", "four rapids: a motorboat drove up and down one like these in a test")):
        g = res[key]["g"]
        Q, tall = panel(y, name, 0, main, 7.0)
        side, water = [], []
        for n in range(0, int(main // 10)):
            (ax, az), (bx, bz) = wend[n], wend[n + 1]
            L = math.dist(wend[n], wend[n + 1]) or 1.0
            off = [((ax - (bz - az) / L * e * 165), (az + (bx - ax) / L * e * 165)) for e in (-1, 1)]
            side.append(Q(n * 10, max(0, min(before.at(*q) for q in off))))
            water.append(Q(n * 10, g.water(ax, az)))
        d.polygon(side + [Q(main, -6), Q(0, -6)], fill=(150, 126, 82))
        d.polygon(water + [Q(main, -6), Q(0, -6)], fill=WET)
        was = 0.0
        for k, (c, v) in enumerate(g.steps):
            d.line([Q(c, was), Q(c + (v - was) / RAPID, v)], fill=INK, width=6)
            d.text((Q(c + 60, 0)[0], Q(0, -1)[1]), "rapid %d, %.0f m" % (k + 1, v - was), INK, font(20, True), anchor="mm")
            was = v
        d.text((Q(main / 2, 0)[0], Q(0, 34)[1]), words, INK, font(22, True), anchor="mm")
        d.text((W_ - 25, Q(0, -6)[1] + 6), "Brown: the lower bank. Blue: the river. Heights drawn %.0f times too tall." % tall, SOFT, font(18), anchor="ra")
        y += 440
    cut = y - 10
    line = res["gorge"]["line"]
    Q, tall = panel(y, "The railway: Union Station (left) to Port Accord Yards, %.1f km" % (line[-1][0] / 1000), 0, line[-1][0], 7.0)
    d.polygon([Q(c, max(-6, h)) for c, h, _ in line] + [Q(line[-1][0], -6), Q(0, -6)], fill=(150, 126, 82))
    d.line([Q(c, t) for c, _, t in line], fill=INK, width=4)
    rl, _ = W.fillet(W.railway_points())
    total, prof = W.profile(rl, W.rail_bridges(rl))
    dashes([Q(k * 20, prof(k * 20.0)) for k in range(int(total // 20))], WET)
    d.text((W_ - 25, Q(0, -6)[1] + 6), "Brown: the ground, with the gorge. White: a line it could follow at 1 in 100, clear of every road. Blue dashes: the draft's line, underground for most of the way.", SOFT, font(18), anchor="ra")
    out = os.path.join(W.ROOT, "art", "map", "oxgate_ground.png")
    im.crop((0, 0, W_, cut)).quantize(200).save(out, optimize=True)
    im.crop((0, cut, W_, im.height)).quantize(64).save(out.replace("ground.png", "ground_rail.png"), optimize=True)
    print("  drawn: art/map/oxgate_ground.png and oxgate_ground_rail.png")


def main():
    before, res, bad = study()
    if "--draw" in sys.argv:
        draw(before, res)
    print("\nPLAN_GROUND: %s" % ("PASS" if not bad else "FAIL " + ", ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
