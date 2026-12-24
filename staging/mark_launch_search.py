#!/usr/bin/env python3
"""Shore search for a boat launch with a small lot on Oxgate's lake (oxgate_water's shore). Map data only.
Ground: tools/check_earth.py Land (corners, the square's ramp) shaped by every earthwork near the shore in map order
(rule 2 levels, rule 4 ramps); no roll, no block pads, no ways' own shaping (a lot is no nearer than 7 m to a road here)."""
import json, math, os, sys
ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
import check_earth as E

m = json.load(open(os.path.join(ROOT, "mods/base/maps/region.json")))
land = E.Land(m)
CS = float(m.get("cell_size", 100))
boat = json.load(open(os.path.join(ROOT, "mods/base/vehicles/motorboat.json")))
DRAFT = float(boat["boat"]["draft"])
NEED = DRAFT + 0.5        # water wanted at the ramp's foot: the draught and half a metre under the keel (E)
WATER = 0.0               # the lake is the sea's level (make_oxgate_water.py: ground below 0 is water)


class Line:
    def __init__(self, pts):
        self.p = [tuple(map(float, q[:2])) for q in pts]
        self.e = list(zip(self.p, self.p[1:] + self.p[:1]))
        self.buck = {}
        for n, (a, b) in enumerate(self.e):
            for i in range(int(math.floor(min(a[0], b[0]) / 50)), int(math.floor(max(a[0], b[0]) / 50)) + 1):
                for j in range(int(math.floor(min(a[1], b[1]) / 50)), int(math.floor(max(a[1], b[1]) / 50)) + 1):
                    self.buck.setdefault((i, j), []).append(n)
        self.zb = {}
        for n, (a, b) in enumerate(self.e):
            for j in range(int(math.floor(min(a[1], b[1]) / 10)), int(math.floor(max(a[1], b[1]) / 10)) + 1):
                self.zb.setdefault(j, []).append(n)
        xs = [q[0] for q in self.p]; zs = [q[1] for q in self.p]
        self.box = (min(xs), min(zs), max(xs), max(zs))

    def inside(self, p):
        c = False
        for n in self.zb.get(int(math.floor(p[1] / 10)), []):
            a, b = self.e[n]
            if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
                c = not c
        return c

    def depth(self, p, reach):
        """Signed distance, positive inside; clipped to +-reach."""
        r = int(math.ceil(reach / 50)) + 1
        bi, bj = int(math.floor(p[0] / 50)), int(math.floor(p[1] / 50))
        best = reach
        seen = set()
        for i in range(bi - r, bi + r + 1):
            for j in range(bj - r, bj + r + 1):
                for n in self.buck.get((i, j), ()):
                    if n in seen:
                        continue
                    seen.add(n)
                    best = min(best, E.seg_dist(p, *self.e[n]))
        return best if self.inside(p) else -best


works = []
for e in m["earthworks"]:
    lv = [(Line(l["line"]), float(l["y"]), l.get("how", "cut")) for l in e["levels"]]
    ramps = [(float(r.get("width", 8.0)) * 0.5, [tuple(map(float, q)) for q in r["run"]]) for r in e.get("ramps", [])]
    works.append((e["name"], float(e.get("face", 3.0)), lv, ramps))

shore_rec = next(e for e in m["earthworks"] if e["name"] == "oxgate_water")
LAKE = Line(shore_rec["levels"][0]["line"])
NEAR = (LAKE.box[0] - 400, LAKE.box[1] - 400, LAKE.box[2] + 400, LAKE.box[3] + 400)
works = [w for w in works if any(not (l[0].box[2] < NEAR[0] or l[0].box[0] > NEAR[2] or l[0].box[3] < NEAR[1] or l[0].box[1] > NEAR[3]) for l in w[2])]
print("earthworks near the lake:", [w[0] for w in works], file=sys.stderr)

cache = {}


def ground(p):
    key = (round(p[0]), round(p[1]))
    if key in cache:
        return cache[key]
    q = (float(key[0]), float(key[1]))
    h = land.at(q)
    for name, face, lv, ramps in works:
        for line, y, how in lv:
            b = line.box
            if q[0] < b[0] - face or q[0] > b[2] + face or q[1] < b[1] - face or q[1] > b[3] + face:
                continue
            t = E.smoothstep(0.0, face, line.depth(q, face + 1.0))
            aim = min(h, y) if how == "cut" else (max(h, y) if how == "fill" else y)
            h += (aim - h) * t
        for half, run in ramps:
            best, at = 1e9, None
            for a, c in zip(run, run[1:]):
                ax, az, ay = a; cx, cz, cy = c
                dx, dz = cx - ax, cz - az
                L2 = dx * dx + dz * dz
                s = max(0.0, min(1.0, ((q[0] - ax) * dx + (q[1] - az) * dz) / L2)) if L2 > 0 else 0.0
                d = math.hypot(q[0] - ax - s * dx, q[1] - az - s * dz)
                if d < best:
                    best, at = d, ay + s * (cy - ay)
            if best < half + 2.0:
                h = at if best <= half else h + (at - h) * (1.0 - (best - half) / 2.0)
    cache[key] = h
    return h


# Roads: the map's "roads" and "main_roads" (runs of junctions; junction n at (n - 0.5) x cell) and its "ways" (metres).
segs = []
for run in m.get("roads", []):
    pts = [((r[0] - 0.5) * CS, (r[1] - 0.5) * CS) for r in run]
    segs += list(zip(pts, pts[1:]))
for ent in m.get("main_roads", []):
    run = ent.get("run", []) if isinstance(ent, dict) else ent
    pts = [((r[0] - 0.5) * CS, (r[1] - 0.5) * CS) for r in run]
    segs += list(zip(pts, pts[1:]))
for w in m.get("ways", []):
    pts = [(float(r[0]), float(r[1])) for r in w["run"]]
    for a, b in zip(pts, pts[1:]):
        segs.append((a, b, w.get("name", "")))
segs = [s if len(s) == 3 else (s[0], s[1], "grid road") for s in segs]
segs = [s for s in segs if not (max(s[0][0], s[1][0]) < NEAR[0] - 500 or min(s[0][0], s[1][0]) > NEAR[2] + 500 or max(s[0][1], s[1][1]) < NEAR[1] - 500 or min(s[0][1], s[1][1]) > NEAR[3] + 500)]


def road(p):
    best = (1e9, "")
    for a, b, n in segs:
        d = E.seg_dist(p, a, b)
        if d < best[0]:
            best = (d, n)
    return best


# The shore: the water's edge, found along the lake line's places every 20 m: from each place, along its inward normal,
# where the ground crosses the water's level. Only the line's land-facing stretches (not its east edge in the main river,
# not its closing past the map's south and west edges).
EDGE_Z = 10450.0
pts = E.along(LAKE.p + LAKE.p[:1], 20.0)
shore = []
for n in range(1, len(pts) - 1):
    p, a, b = pts[n], pts[n - 1], pts[n + 1]
    tx, tz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(tx, tz) or 1.0
    nx, nz = -tz / L, tx / L
    if not LAKE.inside((p[0] + nx * 3, p[1] + nz * 3)):
        nx, nz = -nx, -nz           # (nx, nz): into the water
    if p[1] > EDGE_Z - 30 or p[0] < -10200:
        continue
    prev = ground(p)
    if prev < WATER:
        continue                    # the line itself is in water (the river's bed)
    for s in range(2, 140, 2):
        q = (p[0] + nx * s, p[1] + nz * s)
        g = ground(q)
        if g < WATER:
            shore.append((q, (nx, nz)))
            break
print("shore places:", len(shore), file=sys.stderr)

SIZES = [(39, 18), (32, 16), (26, 14), (22, 12), (18, 10), (14, 8)]   # along the shore x landward (m); 39 x 18 is L6's own
TURNS = [-30, -15, 0, 15, 30]


def footprint(c, f, w, d):
    """Ground over a w x d lot on a 1 m grid, its water edge's middle at c, facing f (towards the water)."""
    rx, rz = -f[1], f[0]
    lo, hi = 1e9, -1e9
    for i in range(-(w // 2), w // 2 + 1):
        for j in range(0, d + 1):
            g = ground((c[0] + rx * i - f[0] * j, c[1] + rz * i - f[1] * j))
            lo, hi = min(lo, g), max(hi, g)
            if hi - lo >= 0.5:
                return None
    return lo, hi


found = []
for si, (q, nrm) in enumerate(shore[::2]):
    best = None
    for (w, d) in SIZES:
        for turn in TURNS:
            a = math.radians(turn)
            f = (nrm[0] * math.cos(a) - nrm[1] * math.sin(a), nrm[0] * math.sin(a) + nrm[1] * math.cos(a))
            for back in range(0, 160, 4):           # the lot's water edge this far back from the water's edge, against f
                c = (q[0] - f[0] * back, q[1] - f[1] * back)
                if ground(c) < WATER + 0.5:
                    continue
                fp = footprint(c, f, w, d)
                if fp is None:
                    continue
                # The ramp: from the lot's water edge along f to the first place NEED m under the water.
                foot, s = None, 0
                while s < 300:
                    s += 1
                    p = (c[0] + f[0] * s, c[1] + f[1] * s)
                    if ground(p) <= WATER - NEED:
                        foot = (p, s, WATER - ground(p))
                        break
                if foot is None:
                    continue
                rd = road((c[0] - f[0] * d, c[1] - f[1] * d))
                cand = dict(at=c, face=f, size=(w, d), turn=turn, relief=fp[1] - fp[0], top=fp[1], ramp_len=foot[1],
                            ramp_slope=(fp[1] - (WATER - NEED)) / foot[1], foot=foot[0], depth=foot[2], road=rd)
                key = (w * d, -foot[1], -rd[0])
                if best is None or key > best[0]:
                    best = (key, cand)
                break                                  # the nearest fitting setback for this size and facing
        if best is not None and best[1]["size"] == (w, d):
            break                                      # the largest size that fits here
    if best:
        found.append(best[1])
print("places with a lot:", len(found), file=sys.stderr)
json.dump(found, open(sys.argv[2], "w"))
