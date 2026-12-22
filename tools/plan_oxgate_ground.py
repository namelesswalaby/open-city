#!/usr/bin/env python3
"""Oxgate's ground and water, before and after item 777's river (walaby, 2026-12-21: "maybe the best place to start is
with the terrain changes?"). It reads the game's own height grid (region.json) and lays 777's Wend and second channel
into it by the generator's own rules, three ways. Numbers and a drawing: nothing in the game reads it.

    python tools/plan_oxgate_ground.py            the numbers and the checks (PLAN_GROUND: PASS or FAIL)
    python tools/plan_oxgate_ground.py --draw     and art/map/oxgate_ground.png
    --break=bed | flat | bridge                   made faults, each must FAIL

x east, z south, metres; heights over the water, which is 0 everywhere a river runs (city.gd). The land's corners are
100 m apart, so no bank can be shaped finer than that.
"""
import heapq
import math
import os
import re
import sys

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
WAYS_OUT = [("bluffs", 0.0), ("terraces", 400.0), ("valley", 900.0)]       # how far from the middle the land is back at its old height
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
    best = 1e9
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        dx, dz = bx - ax, bz - az
        t = min(1.0, max(0.0, ((p[0] - ax) * dx + (p[1] - az) * dz) / (dx * dx + dz * dz or 1.0)))
        best = min(best, math.hypot(p[0] - ax - t * dx, p[1] - az - t * dz))
    return best


class Ground:
    """The land's corners, before (reach None) or with the rivers laid in."""
    def __init__(self, reach=None):
        self.reach, self.moved = reach, {}
        if reach is None:
            return
        x0, z0, x1, z1 = -9600, 5400, -400, 10400
        for i in range(int(x0 / CELL), int(x1 / CELL) + 2):
            for j in range(int(z0 / CELL), int(z1 / CELL) + 1):
                self.moved[(i, j)] = self.shaped(i, j)

    def shaped(self, i, j):
        h, p = self.old(i, j), ((i - .5) * CELL, (j - .5) * CELL)
        for _, line, wide, _ in LINES:
            if (wide, i, j) not in NEAR:
                NEAR[(wide, i, j)] = near(p, line)
            d, bed = NEAR[(wide, i, j)], wide / 2 + MARGIN
            if d <= bed:
                return h if BREAK == "bed" else M.RIVER_BED
            if self.reach and h > M.BANK:
                h = M.BANK + (h - M.BANK) * M.smooth(bed, self.reach, d)
        return h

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


NEAR = {}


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
    while g.at(x, z) < 0 and x < end:
        x += 0.5
    return x


def wets(g, run):
    """Each stretch of a road under water: (from, to, middle point, the river)."""
    out, ch, cur = [], 0.0, None
    for a, b in zip(run, run[1:]):
        L = math.dist(a[:2], b[:2])
        for k in range(int(L // 2) or 1):
            p = (a[0] + (b[0] - a[0]) * k * 2 / L, a[1] + (b[1] - a[1]) * k * 2 / L)
            if VIEW[0] - 700 < p[0] < VIEW[2] + 700 and p[1] > 5500 and g.at(*p) < 0:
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
            if VIEW[0] - 1500 < p[0] < VIEW[2] + 1500 and p[1] > 4800:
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


def rail(g):
    """The least the Wend Line must be cut below or lifted above the land to keep 1 in 100, its ends at the land's own
    height and boats under its bridge: found by halving. Returns metres."""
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

    wet = [c for c, _, h in pts if h < 0]
    spanned = [any(abs(c - w) <= MARGIN + CELL for w in wet) for c, _, _ in pts]

    def fits(d):
        lo = [h - d for _, _, h in pts]
        hi = [h + d for _, _, h in pts]
        for n, (_, p, h) in enumerate(pts):
            if spanned[n]:                              # over the water, and a square's length of bank each side: on the bridge
                lo[n], hi[n] = W.CLEAR_CHANNEL + W.DEPTH, 60.0
        lo[0] = hi[0] = pts[0][2]
        lo[-1] = hi[-1] = pts[-1][2]
        for order in (range(1, len(pts)), range(len(pts) - 2, -1, -1)):
            for n in order:
                m = n - 1 if order.step > 0 else n + 1
                step = abs(pts[n][0] - pts[m][0]) * RAIL_GRADE
                lo[n], hi[n] = max(lo[n], lo[m] - step), min(hi[n], hi[m] + step)
        tight = min(range(len(pts)), key=lambda n: hi[n] - lo[n])
        return hi[tight] - lo[tight] >= -1e-9, pts[tight][1], [(c, h, (u + v) / 2) for (c, _, h), u, v in zip(pts, lo, hi)]
    a, b = 0.0, 60.0
    for _ in range(20):
        a, b = (a, (a + b) / 2) if fits((a + b) / 2)[0] else ((a + b) / 2, b)
    return b, ch, fits(a)[1], sum(h < 0 for _, _, h in pts) * 20.0, fits(b)[2]


def net(g):
    """The game's roads as a graph, cut where the water is: every wet stretch is one bridge."""
    ways = [w for w in MAP["ways"] if not w.get("closed")]
    nodes, edges, bridges = {}, {}, []
    key = lambda p: (round(p[0] / 5), round(p[1] / 5))
    for w in ways:
        run = [p[:2] for p in w["run"]]
        ws = wets(g, run) if any(VIEW[0] - 700 < p[0] < VIEW[2] + 700 and p[1] > 5500 for p in run) else []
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
        if "oxgate_" in b:
            out.setdefault(GROUPS.get(b.split("oxgate_")[1].split("_")[0], "?"), []).append(tuple(c["at"]))
    return out


def study():
    before, res, bad = Ground(), {}, []

    def ok(name, good, why):
        print("  %-44s %s  %s" % (name, "pass" if good else "FAIL", why))
        if not good:
            bad.append(name)
    print("HEIGHTS TODAY, over the water: " + "; ".join("%s %.1f" % (n, before.at(x, z)) for n, x, z in PLACES))
    ok("the grid read is the game's", abs(before.at(-6450, 7950) - 31.6) < .05 and abs(before.at(-8050, 7950) - 29.2) < .05, "Main at the highway 31.6, at Water Street 29.2 (Codex's own reading)")
    for name, far in WAYS_OUT:
        g = Ground(far)
        r = res[name] = {"g": g}
        print("\n%s: %s" % (name.upper(), "the land stands as it is up to the water's edge" if not far else "the land comes down to the river over %.0f m from its middle" % far))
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
            r["park"].append((z, s, -8057 - s, g.at(-8057, z) - 0))
        print("  Water Street's riverside: " + "; ".join("at z %d dry for %.0f m from the water to the street's kerb, climbing %.0f m" % (z, w, h) for z, _, w, h in r["park"]))
        r["bridges"] = []
        for w in MAP["ways"]:
            run = [p[:2] for p in w["run"]]
            if not any(VIEW[0] - 700 < p[0] < VIEW[2] + 700 and p[1] > 5500 for p in run):
                continue
            ws = [(s, min(LINES, key=lambda q: near(s[2], q[1]))) for s in wets(g, run)]
            for (s, river), (long, deck, hull) in zip(ws, road(g, run, [(s, q[3] + W.DEPTH) for s, q in ws])):
                r["bridges"].append((w["name"], river[0], s[2], s[1] - s[0], deck, long, hull))
        for b in r["bridges"]:
            print("    bridge: %-15s over %-11s at (%.0f, %.0f): %3.0f m of water, %4.0f m of bridge and ramp, the road %2.0f m over the water" % (b[0], b[1], b[2][0], b[2][1], b[3], b[5], b[4]))
        r["rail"], total, at, wet, r["line"] = rail(g)
        print("  the Wend Line at 1 in 100, %.1f km: at best cut or lifted %.1f m from the land (tightest at (%.0f, %.0f)); %.0f m of it over water" % (total / 1000, r["rail"], at[0], at[1], wet))
        print("    its two ends, ground / rail: " + "; ".join("%.1f km %.0f / %.0f" % (c / 1000, h, t) for c, h, t in r["line"] if any(abs(c - k) < 10 for k in (0, 500, 1000, 1500, 2000, 3000, total - 3000, total - 2000, total - 1000, total - 500)))
              + "; the end %.0f / %.0f" % r["line"][-1][1:])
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
              % (vs[0], vs[-1], 5 / max(1e-6, max(abs(b - a) for a, b in zip(vs, vs[1:]))), hw[6][0][0] - 4850 - 8750 if hw else -1))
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
        ok("%s: hospital reached with one bridge shut" % name, not lost, "%d road bridges, each shut in turn, from 5 sides; the longest way round is %.1f km more (%s)%s"
           % (len(brs), far_most[0] / 1000, far_most[1], "; LOST " + str(lost[:3]) if lost else ""))
        for rn, line, wide, _ in LINES:
            inside = [p for p in line if VIEW[0] < p[0] < VIEW[2] and VIEW[1] < p[1] < VIEW[3]]
            dry = [p for p in inside if g.at(*p) >= 0]
            ok("%s: %s is laid in" % (name, rn), len(dry) < 0.05 * len(inside), "%d of %d places down its middle are wet%s" % (len(inside) - len(dry), len(inside),
               "; FOUND: a bar of land lies across it by (%.0f, %.0f): the 100 m grid is too coarse for it there" % tuple(dry[len(dry) // 2]) if dry else ""))
        trains = [("the Wend Line", W.fillet(W.railway_points())[0]), ("the first railroad", W.D.RAIL1), ("the second railroad", W.D.RAIL2)]
        r["trains"] = []
        for tn, line in trains:
            if not (isinstance(line, (list, tuple)) and len(line) > 1 and isinstance(line[0], (list, tuple))):
                continue
            left = reach(edges, HOSPITAL_AT, (), [q[:2] for q in line])
            r["trains"].append((tn, [n for n, p in outside.items() if (round(p[0] / 5), round(p[1] / 5)) not in left]))
        print("  a train stopped the whole length of a line, every road it crosses shut: " + "; ".join("%s: %s" % (t, "hospital reached from all 5 sides" if not v else "CUT OFF from " + ", ".join(v)) for t, v in r["trains"]))
        ok("%s: every road bridge is found" % name, len(r["bridges"]) == len(net(g)[1]) and len(brs) == len(r["bridges"]), "%d" % len(r["bridges"]))
    return before, res, bad


def draw(before, res):
    """art/map/oxgate_ground.png: the land today and with the river two ways, and both cut through along Main Street."""
    from PIL import Image, ImageDraw, ImageFont
    font = lambda n, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", n)
    INK, SOFT, PAGE = (255, 255, 255), (195, 194, 183), (26, 26, 25)
    LOW, HIGH, WET = (66, 50, 28), (232, 211, 163), (57, 135, 229)
    land = lambda h: tuple(round(a + (b - a) * min(1.0, max(0.0, h / 32.0))) for a, b in zip(LOW, HIGH))
    W_, MAPW, TOP = 1860, 600, 170
    x0, z0, x1, z1 = VIEW
    S = MAPW / (x1 - x0)
    MAPH = round((z1 - z0) * S)
    im = Image.new("RGB", (W_, TOP + MAPH + 1410), PAGE)
    d = ImageDraw.Draw(im)
    d.text((15, 14), "Oxgate's ground, before and after the river", INK, font(40, True))
    d.text((15, 68), "The town stands about 30 m above the water. The river has to lie at 0, so the land must either end in bluffs or slope down.", SOFT, font(24))
    shows = [("Today", before, "no river near the town"), ("A. Bluffs", res["bluffs"]["g"], "the town stays up, the river runs in a gorge"), ("B. Valley", res["valley"]["g"], "the land slopes down for 900 m, the game's own rule")]
    for n, (name, g, words) in enumerate(shows):
        ox = 15 + n * (MAPW + 15)
        P = lambda x, z: (ox + (x - x0) * S, TOP + (z - z0) * S)
        d.text((ox, TOP - 62), name, INK, font(28, True))
        d.text((ox, TOP - 30), words, SOFT, font(20))
        step = 2
        for px in range(0, MAPW, step):
            for py in range(0, MAPH, step):
                x, z = x0 + (px + 1) / S, z0 + (py + 1) / S
                h = g.at(x, z)
                if h < 0:
                    c = WET
                else:
                    shade = max(-.35, min(.35, (g.at(x + 14, z + 14) - h) / 14 * 1.4))
                    c = tuple(int(max(0, min(255, v * (1 + shade)))) for v in land(h))
                d.rectangle((ox + px, TOP + py, ox + px + step - 1, TOP + py + step - 1), fill=c)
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
            tag(-5210, 7700, "The Wend")
            tag(-8560, 8300, "Channel")
            tag(-7000, 6190, "a road lies in the water here")
    y = TOP + MAPH + 16
    d.text((15, y), "Height over the water", SOFT, font(20))
    for k in range(160):
        d.rectangle((225 + k * 2, y + 4, 226 + k * 2, y + 24), fill=land(k / 5))
    d.text((222, y + 28), "0 m", SOFT, font(18))
    d.text((520, y + 28), "32 m", SOFT, font(18))
    d.rectangle((600, y + 4, 630, y + 24), fill=WET)
    d.text((640, y), "water", SOFT, font(20))
    d.rectangle((730, y + 4, 752, y + 24), outline=SOFT, width=2)
    d.text((762, y), "a block in the game today", SOFT, font(20))
    d.text((1030, y), "dots: planned buildings, not built", SOFT, font(20))
    d.text((1370, y), "North is up. Dashed: where the river would go.", SOFT, font(20))
    marks = [(-8050, "Water Street", "rs"), (-7770, "Downtown", "ms"), (-7150, "College Ave", "ms"), (-6450, "Highway", "rs"), (-6150, "Main's shops", "ls")]
    X0, X1 = -8700, -4950

    def panel(top, name, lo, hi, vs):
        d.text((15, top), name, INK, font(28, True))
        K, base = (W_ - 120) / (hi - lo), top + 345
        Q = lambda x, h: (90 + (x - lo) * K, base - h * vs)
        for h in (0, 10, 20, 30):
            d.line([Q(lo, h), Q(hi, h)], fill=(56, 56, 53), width=1)
            d.text((80, Q(lo, h)[1]), "%d m" % h, SOFT, font(18), anchor="rm")
        return Q, vs / K

    def dashes(pts, col=INK):
        for k in range(0, len(pts) - 4, 8):
            d.line(pts[k:k + 5], fill=col, width=2)

    y += 70
    for name, key in (("A. Bluffs: cut through along Main Street", "bluffs"), ("B. Valley: cut through along Main Street", "valley")):
        g = res[key]["g"]
        Q, tall = panel(y, name, X0, X1, 7.0)
        xs = range(X0, X1 + 1, 4)
        d.polygon([Q(X0, 0), Q(X1, 0), Q(X1, -6), Q(X0, -6)], fill=WET)
        d.polygon([Q(x, max(-6, g.at(x, 7950))) for x in xs] + [Q(X1, -6), Q(X0, -6)], fill=(150, 126, 82))
        dashes([Q(x, before.at(x, 7950)) for x in xs])
        for b in res[key]["bridges"]:
            if b[0] == "row_5_1":
                on = [Q(c - 9650, h) for c, h in b[6]]
                d.line(on, fill=(20, 20, 20), width=10)
                d.line(on, fill=INK, width=5)
                d.text((Q(b[2][0], 0)[0], Q(0, b[4])[1] + 12), "bridge", INK, font(20, True), anchor="mt")
                d.text((Q(b[2][0], 0)[0], Q(0, b[4])[1] + 36), "%.0f m" % b[5], INK, font(20, True), anchor="mt")
        for x, words, side in marks:
            q = Q(x, 37)
            d.line([Q(x, g.at(x, 7950)), q], fill=SOFT, width=1)
            d.text((q[0] + {"r": 6, "m": 0, "l": -6}[side[0]], q[1] - 4), "%s, %.0f m" % (words, g.at(x, 7950)), SOFT, font(20), anchor=side)
        d.text((W_ - 25, Q(0, -6)[1] + 6), "Heights drawn %.0f times too tall. Dashed: today's ground. Looking north, west is left." % tall, SOFT, font(18), anchor="ra")
        y += 440
    line = res["bluffs"]["line"]
    Q, tall = panel(y, "The railway: Union Station (left) to Port Accord Yards, %.1f km" % (line[-1][0] / 1000), 0, line[-1][0], 7.0)
    d.polygon([Q(c, max(-6, h)) for c, h, _ in line] + [Q(line[-1][0], -6), Q(0, -6)], fill=(150, 126, 82))
    d.line([Q(c, t) for c, _, t in line], fill=INK, width=4)
    rl, _ = W.fillet(W.railway_points())
    total, prof = W.profile(rl, W.rail_bridges(rl))
    dashes([Q(k * 20, prof(k * 20.0)) for k in range(int(total // 20))], WET)
    d.text((W_ - 25, Q(0, -6)[1] + 6), "Brown: the ground, with bluffs. White: a line it could follow at 1 in 100. Blue dashes: the draft's line, which is underground for most of the way.", SOFT, font(18), anchor="ra")
    out = os.path.join(W.ROOT, "art", "map", "oxgate_ground.png")
    im.quantize(200).save(out, optimize=True)
    print("  drawn: art/map/oxgate_ground.png")


def main():
    before, res, bad = study()
    if "--draw" in sys.argv:
        draw(before, res)
    print("\nPLAN_GROUND: %s" % ("PASS" if not bad else "FAIL " + ", ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
