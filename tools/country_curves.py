"""The country roads' square corners, turned into curves (walaby, 2027-01-01: "if theres no other connecting
roads and the road just redirects its path it wouldnt be a straight 90 degree turn, it would be a curve").

A country row and a country column end at one place with nothing else there. Both stop short of it instead, and an
arc joins them: RADII's widest that has room. 200 m is a curve taken at the road's 45 mph with about 6% banking
(217 m at 4%, 180 m at 8%: AASHTO's own sum). make_region.py applies it to the finished map, so nothing that is
laid by a country road's name or corner sees it. A corner with no room for any is left square and said."""

import math

RADII = (200.0, 180.0, 150.0, 120.0)        # 120 m: about 35 mph, the least that still reads as a country curve
STEP = 24.0                 # metres between places round the arc (the map's rule: 20 or more)
SAME = 0.5
CLEAR_SQUARE = 16.0         # from a built square
CLEAR_WAY = 40.0            # from another way's middle, or a railway's
CLEAR_WORKS = 25.0          # from ground that is cut or filled by an earthwork
DRY = 2.5                   # metres of land over the water, under both edges
HALF = 8.0                  # half the road with its verges
TILT, CLIMB = 1.4, 0.09     # the map's own rules are 1.5 m from edge to edge and 1 in 10


def _off(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / max(dx * dx + dz * dz, 1e-9)))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)


class Ground:
    def __init__(self, m):
        self.m, self.cell = m, float(m["cell_size"])
        self.taken = {tuple(c["at"]) for c in m["cells"]}
        origin = m["grid"]["origin"]
        for j, row in enumerate(m["grid"]["rows"]):
            self.taken |= {(origin[0] + i, origin[1] + j) for i, ch in enumerate(row) if ch in m["legend"]}
        self.streets = set()                        # the squares' corners a town street touches
        for k in self.taken:
            self.streets |= {(k[0] + a, k[1] + b) for a in (0, 1) for b in (0, 1)}
        for e in m["roads"] + m["main_roads"]:
            run = e["run"] if isinstance(e, dict) else e
            for a, b in zip(run, run[1:]):
                n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
                self.streets |= {(round(a[0] + (b[0] - a[0]) * t / n), round(a[1] + (b[1] - a[1]) * t / n)) for t in range(int(n) + 1)}
        self.works = [l["line"] for w in m["earthworks"] for l in w.get("levels", []) if l.get("line")]
        self.lines = [l["run"] for l in m["lines"] if "run" in l]

    def corner(self, p):
        c = (p[0] / self.cell + 0.5, p[1] / self.cell + 0.5)
        near = (round(c[0]), round(c[1]))
        return near if math.hypot(c[0] - near[0], c[1] - near[1]) * self.cell < 2.5 else None

    def land(self, p):
        h = self.m["heights"]
        x, z = p[0] / self.cell + 0.5 - h["origin"][0], p[1] / self.cell + 0.5 - h["origin"][1]
        i, j = int(math.floor(x)), int(math.floor(z))
        x, z = x - i, z - j
        r = h["rows"]
        return (r[j][i] * (1 - x) + r[j][i + 1] * x) * (1 - z) + (r[j + 1][i] * (1 - x) + r[j + 1][i + 1] * x) * z

    def refuses(self, p, side, others):
        """Why the road can't lie at p (side: a unit across it), or None."""
        for k in [(math.floor(p[0] / self.cell + 0.5) + a, math.floor(p[1] / self.cell + 0.5) + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]:
            if k in self.taken and max(abs(p[0] - k[0] * self.cell), abs(p[1] - k[1] * self.cell)) < self.cell / 2 + CLEAR_SQUARE:
                return "the built square %s" % (k,)
        for name, run in others:
            if any(_off(p, a, b) < CLEAR_WAY for a, b in zip(run, run[1:])):
                return name
        for line in self.works:
            if any(_off(p, a, b) < CLEAR_WORKS for a, b in zip(line, line[1:] + line[:1])):
                return "an earthwork"
        edges = [self.land((p[0] + side[0] * s, p[1] + side[1] * s)) for s in (-HALF, 0.0, HALF)]
        if min(edges) < self.m["water_level"] + DRY:
            return "water"
        if max(edges) - min(edges) > TILT:
            return "a slope across the road"
        return None


def _arc(at, da, db, radius):
    """Places from the tangent point on the road that runs off along da to the one along db, both counted."""
    turn = math.pi - math.acos(max(-1.0, min(1.0, da[0] * db[0] + da[1] * db[1])))
    reach = radius * math.tan(turn / 2)
    a = (at[0] + da[0] * reach, at[1] + da[1] * reach)
    left = 1.0 if da[0] * db[1] - da[1] * db[0] > 0 else -1.0
    inward = (-da[1] * left, da[0] * left)
    mid = (a[0] + inward[0] * radius, a[1] + inward[1] * radius)
    start = math.atan2(a[1] - mid[1], a[0] - mid[0])
    n = int(radius * turn // STEP)
    return reach, [(mid[0] + radius * math.cos(start - left * turn * k / n), mid[1] + radius * math.sin(start - left * turn * k / n)) for k in range(n + 1)]


def _cut(run, reach):
    """A run that begins at the corner, its first `reach` metres off it taken away: [what is left, what went]."""
    went = [p for p in run if math.dist(p[:2], run[0][:2]) < reach - 20.0]       # (a place nearer than 20 m to the arc's end goes too)
    return run[len(went):], went


def apply(m):
    """Curves the finished map's square country corners. Returns what was done, a line for each corner."""
    ground, said = Ground(m), []
    ends = {}
    places = {}
    for w in m["ways"]:
        for n, p in enumerate(w["run"]):
            places.setdefault((round(p[0]), round(p[1])), set()).add(w["name"])
        if w["kind"] == "country" and not w.get("closed") and not w.get("one_way"):
            for end in (0, -1):
                ends.setdefault((round(w["run"][end][0]), round(w["run"][end][1])), []).append((w, end))
    for key, two in sorted(ends.items()):
        if len(two) != 2 or two[0][0] is two[1][0] or len(places[key]) != 2 or ground.corner(key) in ground.streets:
            continue
        runs = [w["run"] if end == 0 else w["run"][::-1] for w, end in two]
        at = runs[0][0][:2]
        ds = [((r[1][0] - at[0]) / math.dist(r[1][:2], at), (r[1][1] - at[1]) / math.dist(r[1][:2], at)) for r in runs]
        if abs(ds[0][0] * ds[1][0] + ds[0][1] * ds[1][1]) > 0.1:
            continue                                # (not a square corner)
        names = [w["name"] for w, _ in two]
        label = "(%d, %d) %s and %s" % (key[0], key[1], names[0], names[1])
        others = [(w["name"], w["run"]) for w in m["ways"] if w["name"] not in names] + [("a railway", r) for r in ground.lines]
        others = [(n, r) for n, r in others if any(math.dist(p[:2], at) < 800.0 for p in r)]
        why = "its roads are too short"
        for radius in RADII:
            reach, arc = _arc(at, ds[0], ds[1], radius)
            kept = [_cut(r, reach) for r in runs]
            if any(len(k[0]) < 2 for k in kept):
                continue
            gone = [p for k in kept for p in k[1]]
            # Both roads run straight that far, lie on the land, and nothing joins them there.
            if any(_off(p, at, (at[0] + d[0] * 1e4, at[1] + d[1] * 1e4)) > SAME for k, d in zip(kept, ds) for p in k[1] + k[0][:1]):
                why = "a road bends before the curve would begin"
                continue
            if any(len(p) > 2 for k in kept for p in k[1] + k[0][:1]):
                why = "a bridge or its bank"
                continue
            if any(len(places[(round(p[0]), round(p[1]))]) > 1 for p in gone if p[:2] != at) or any(ground.corner(p) in ground.streets for p in gone):
                why = "another road joins there"
                continue
            no = None
            for n, p in enumerate(arc):
                q, r = arc[max(0, n - 1)], arc[min(len(arc) - 1, n + 1)]
                long = math.dist(q, r)
                no = no or ground.refuses(p, (-(r[1] - q[1]) / long, (r[0] - q[0]) / long), others)
                if n and abs(ground.land(p) - ground.land(q)) / math.dist(p, q) > CLIMB:
                    no = no or "a steep slope"
                if 0 < n < len(arc) - 1 and ground.corner(p):
                    no = no or "a corner of the squares"        # (the game would take the place as that corner)
            if no:
                why = no
                continue
            # The first road takes the arc as its own; the second begins where it ends.
            arc = [[round(p[0], 1), round(p[1], 1)] for p in arc]
            new = [[], []]
            for i, (k, tip) in enumerate(zip(kept, (arc[0], arc[-1]))):
                rest = k[0][1:] if math.dist(k[0][0][:2], tip) < 20.0 else k[0]
                new[i] = [tip] + rest
            new[0] = arc[::-1] + new[0][1:]
            for (w, end), run in zip(two, new):
                w["run"][:] = run if end == 0 else run[::-1]
            said.append("curved  %s: radius %d m" % (label, radius))
            break
        else:
            said.append("SQUARE  %s: %s" % (label, why))
    return said
