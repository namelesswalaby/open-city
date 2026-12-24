#!/usr/bin/env python3
"""Roofs stand where they are drawn: what a helicopter, a person or a thing thrown up there rests on is the roof that is seen.

Reads a model straight from its .glb: no game, no Blender. On a 0.5 m grid it takes the highest drawn surface and the highest
solid at each place. A place counts when the drawn top is over LOW; it is off when the solid there is more than NEAR above or
below it, or there is none. (helland lands on flat roofs only: a pitched one under a flat lid is seen here and nowhere else.)

The models in tools/roof_pieces.json have been put right, and are held to three things:
1. Every place that is off must lie in a patch named in tools/roof_known.json (gutters, fins, a mast; its box, its height and how
   far down the solid is). A row with "to_mend" is a fault that waits: it is said at the end of every run. There is no share that may be off: until 2026-12-23 there was, and 2% of a tower is its whole crown.
2. Every solid a mend added is named in roof_pieces.json, with a place on its top [x, y, z] in the model's own metres: there must
   be a solid's top within SAME of that height there, and the drawn top as well ("under": something is drawn over it, only the
   solid is asked for). So a body under a lid is asked for too, and a ridge's cap or an eave between two lines of the grid.
3. Every solid is closed: an edge with a side on one hand only is a hole in a wall.
Two things look off in a model's file and are right in the game, so they are counted apart and named (2026-12-24):
- A stair is drawn as steps and solid as one ramp through them: a place on it may be off by half a step's height, no more.
- Where a road's deck on the map lies over a model that has a height of its own, the deck is the roof (it is solid by itself).
The models of RIGHT stand on that alone and are judged by SHARE in every run.
The rest are not judged: --list says how each of them stands, and many are off for good reasons.

    python3 tools/check_roof_solids.py              the models put right; ends ROOF_SOLIDS: PASS or FAIL
    python3 tools/check_roof_solids.py NAME...      just these, with the commonest differences; one not put right is judged by SHARE
    python3 tools/check_roof_solids.py --list       every model that stands in a block and is over SHARE (two minutes)
    python3 tools/check_roof_solids.py --known NAME...   what roof_known.json would have to say for these; look at each before it goes in
    python3 tools/check_roof_solids.py --prove      takes each named piece out of the solid in turn: each must be missed
    python3 tools/check_roof_solids.py --break=KIND  a made fault, must FAIL: low (the first model's solid 0.3 m down), near (5.4 cm down,
                                                   which rounds to 5), crown (the bank tower's crown gone and not asked for by name:
                                                   the grid alone must see it), lantern (the body and posts under its lid gone), open
                                                   (one side out of the first model's solid), ramp (the ramps under the stairs of RIGHT 10 cm down), deck (one
                                                   stretch of the road's deck over the gorge bridge gone)
"""
import collections
import glob
import json
import math
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP, NEAR, LOW, SHARE, FEW = 0.5, 0.05, 2.5, 0.10, 12
SAME = 0.02
PIECES = os.path.join(ROOT, "tools", "roof_pieces.json")
KNOWN = os.path.join(ROOT, "tools", "roof_known.json")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
LOOKS = os.path.join(ROOT, "mods", "base", "ways", "ways_look.json")
DECKS = None
RIGHT = ("branches_cores", "oxgate_gorge_bridge", "oxgate_gorge_stair")    # judged by SHARE in every run: right only because a stair and a road's deck are known for what they are
UNDER = {"oxgate_gorge_bridge": 1520}     # places of it a road's deck must cover (1547 are): one stretch gone moves its share under half a percent
COMP = {5121: ("B", 1), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
WIDTH = {"SCALAR": 1, "VEC3": 3}


def triangles(path):
    """{"drawn": [...], "solid": [...]}: each triangle three (x, y, z); None if the file holds something this does not read."""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    g, data = json.loads(b[20:20 + n]), b[28 + n:]

    def read(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        code, size = COMP[a["componentType"]]
        w = WIDTH[a["type"]]
        at, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", size * w)
        return [struct.unpack_from("<%d%s" % (w, code), data, at + k * step) for k in range(a["count"])]
    out = {"drawn": [], "solid": []}
    if g.get("extensionsRequired"):
        return None
    nodes = g.get("nodes", [])
    over = {k: i for i, node in enumerate(nodes) for k in node.get("children", [])}      # (a gate hangs under its yard: each node's parent)
    for i, node in enumerate(nodes):
        if "mesh" not in node:
            continue
        line = [node]
        while i in over:
            i = over[i]
            line.append(nodes[i])
        if any(k in q for q in line for k in ("rotation", "scale", "matrix")):
            return None
        t = [sum(q.get("translation", [0, 0, 0])[k] for q in line) for k in range(3)]
        kind = "solid" if "colonly" in node.get("name", "") else "drawn"
        for p in g["meshes"][node["mesh"]]["primitives"]:
            pts = [(x + t[0], y + t[1], z + t[2]) for x, y, z in read(p["attributes"]["POSITION"])]
            idx = [q[0] for q in read(p["indices"])] if "indices" in p else range(len(pts))
            out[kind] += [(pts[idx[i]], pts[idx[i + 1]], pts[idx[i + 2]]) for i in range(0, len(idx) - 2, 3)]
    return out


def tops(tris):
    """The highest surface at each place of the grid (set off round metres, so a box's edge is not grazed)."""
    top = {}
    for a, b, c in tris:
        d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if abs(d) < 1e-7:
            continue
        for i in range(int(min(a[0], b[0], c[0]) / STEP) - 2, int(max(a[0], b[0], c[0]) / STEP) + 2):
            for j in range(int(min(a[2], b[2], c[2]) / STEP) - 2, int(max(a[2], b[2], c[2]) / STEP) + 2):
                x, z = (i + 0.37) * STEP, (j + 0.41) * STEP
                u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d
                w = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d
                if u >= 0 and w >= 0 and u + w <= 1:
                    y = u * a[1] + w * b[1] + (1 - u - w) * c[1]
                    if y > top.get((i, j), -1e9):
                        top[(i, j)] = y
    return top


def model(name):
    return triangles(os.path.join(ROOT, "mods", "base", "models", name + ".glb"))


def gaps(drawn, solid, drop=0.0):
    """{place: solid minus drawn, or None where there is no solid} of every drawn top over LOW. Not rounded: 5.4 cm is over 5."""
    return {k: solid[k] - drop - y if k in solid else None for k, y in drawn.items() if y > LOW}


RISE, RAMP = (0.08, 0.24), 0.015                            # m: a step's height, and how far past half of it a ramp may be off


def looks_up(tris):
    """The surfaces that look up, by squares of 2 m: {square: [triangles over it]}."""
    out = collections.defaultdict(list)
    for t in tris:
        a, b, c = t
        if (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]) < -1e-7:
            for i in range(math.floor(min(q[0] for q in t) / 2), math.floor(max(q[0] for q in t) / 2) + 1):
                for j in range(math.floor(min(q[2] for q in t) / 2), math.floor(max(q[2] for q in t) / 2) + 1):
                    out[(i, j)].append(t)
    return out


def highest(squares, x, z):
    return max(tops_at(squares.get((math.floor(x / 2), math.floor(z / 2)), []), x, z), key=lambda q: q[0], default=None)


def stairs(t, off):
    """Which of the places that are off are a stair as the project builds one (art/MODELLING.md): steps drawn one by one, solid as one ramp
    through them. The drawn top is level and the solid's slopes, the next step up or down the slope is one step's height away, and the ramp
    is no further off than half that height."""
    may = [k for k, gap in off.items() if gap is not None and abs(gap) <= RISE[1] / 2 + RAMP]
    if not may:
        return set()
    drawn, solid, out = looks_up(t["drawn"]), looks_up(t["solid"]), set()
    for k in may:
        x, z = place(k)
        d, s = highest(drawn, x, z), highest(solid, x, z)
        if not d or not s:
            continue
        n = plane(s[1])[0]
        n = n if n[1] > 0 else tuple(-q for q in n)
        if abs(plane(d[1])[0][1]) < 0.9995 or not 0.6 < n[1] < 0.99:
            continue
        flat = math.hypot(n[0], n[2])
        for way in (-1, 1):                                  # up the slope, then down it
            for q in range(1, 31):
                e = highest(drawn, x + way * n[0] / flat * q * 0.02, z + way * n[2] / flat * q * 0.02)
                if e is None:
                    break
                step = (e[0] - d[0]) * -way
                if abs(step) > 0.03:                         # (the next step's edge)
                    if RISE[0] <= step <= RISE[1] and abs(off[k]) <= step / 2 + RAMP:
                        out.add(k)
                    break
    return out


def decks():
    """Every stretch of road on the map that is a deck: (its two ends (x, z, height), half its width, pavements and all)."""
    global DECKS
    if DECKS is None:
        looks, DECKS = json.load(open(LOOKS, encoding="utf-8")), []
        for w in json.load(open(MAP, encoding="utf-8"))["ways"]:
            for a, b in zip(w["run"], w["run"][1:]):
                if len(a) == 3 and len(b) == 3:
                    x, z = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                    worn = [q["name"] for q in w.get("look") or [] if isinstance(q, dict) and math.hypot(x - q["within"][0], z - q["within"][1]) <= q["within"][2]] if isinstance(w.get("look"), list) else [w.get("look")]
                    look = looks.get((worn or [None])[0] or w["kind"], {})
                    kerb = look.get("kerb") or {}
                    DECKS.append((a, b, w.get("lanes", 2) * 1.75 + (w.get("median") or 0) / 2 + (look.get("shoulder") or 0) + kerb.get("width", 0) + kerb.get("pavement", 0)))
    return DECKS


def stands(name):
    """Where a model stands that has a height of its own (core/blocks/stand_at.gd): [(its nine numbers and its place in the world)]. The others
    stand on the land, and how high that is the model's file does not say."""
    out, cells = [], None
    for f in glob.glob(os.path.join(ROOT, "mods", "base", "blocks", "*.tscn")):
        text = open(f, encoding="utf-8").read()
        for i in re.findall(r'models/%s\.glb" id="([^"]+)"' % name, text):
            for body in re.findall(r'instance=ExtResource\("%s"\)\]\n((?:[^\[\n].*\n)*)' % i, text):
                high, at = re.search(r"^height = ([-0-9.]+)$", body, re.M), re.search(r"Transform3D\(([^)]*)\)", body)
                if high and at:
                    cells = cells or json.load(open(MAP, encoding="utf-8"))["cells"]
                    v = [float(q) for q in at[1].split(",")]
                    out += [(v[:9], (c["at"][0] * 100 + v[9], float(high[1]), c["at"][1] * 100 + v[11])) for c in cells
                            if c.get("block") == "base:" + os.path.basename(f)[:-5] and not c.get("turn")]
    return out


def under_deck(name, drawn, off):
    """Which of the places that are off lie under a road's deck wherever the model stands: the deck is the roof there, and it is solid by itself."""
    at = stands(name) if off else []
    if not at:
        return set()
    out = set(off)
    for m, (X, Y, Z) in at:
        near = [d for d in decks() if min(math.hypot(d[0][0] - X, d[0][1] - Z), math.hypot(d[1][0] - X, d[1][1] - Z)) < 400]
        for k in list(out):
            (x, z), y = place(k), drawn[k]
            wx, wy, wz = X + m[0] * x + m[1] * y + m[2] * z, Y + m[3] * x + m[4] * y + m[5] * z, Z + m[6] * x + m[7] * y + m[8] * z
            for a, b, half in near:
                dx, dz = b[0] - a[0], b[1] - a[1]
                u = ((wx - a[0]) * dx + (wz - a[1]) * dz) / max(dx * dx + dz * dz, 1e-6)
                if 0 <= u <= 1 and math.hypot(wx - a[0] - dx * u, wz - a[1] - dz * u) <= half and wy <= a[2] + (b[2] - a[2]) * u + NEAR:
                    break
            else:
                out.discard(k)
    return out


def is_off(gap):
    return gap is None or abs(gap) > NEAR


def measure(t, drop=0.0, name=""):
    """(share of places off, places, Counter of differences, [places of a stair, places under a road's deck]), or None: no solid of its own, or
    not read. The stairs and the places under a deck are right after all, and not counted as off."""
    if not t or not t["solid"]:
        return None
    drawn = tops(t["drawn"])
    all_ = gaps(drawn, tops(t["solid"]), drop)
    off = {k: g for k, g in all_.items() if is_off(g)}
    steps = stairs(t, off)
    decked = under_deck(name, drawn, {k: g for k, g in off.items() if k not in steps})
    diff = collections.Counter("none" if g is None else "%+.2f" % g for k, g in all_.items() if k not in steps and k not in decked)
    left = len(off) - len(steps) - len(decked)
    return (left / len(all_) if len(all_) >= FEW else 0.0), len(all_), diff, (len(steps), len(decked))


def place(k):
    return (k[0] + 0.37) * STEP, (k[1] + 0.41) * STEP


def strange(drawn, solid, known, drop=0.0):
    """[(x, z, drawn height, gap)] of the places that are off and lie in no patch known for this model."""
    out = []
    for k, gap in gaps(drawn, solid, drop).items():
        if not is_off(gap):
            continue
        (x, z), y = place(k), drawn[k]
        for x0, x1, z0, z1, y0, y1, deep in known:
            if x0 - 0.01 <= x <= x1 + 0.01 and z0 - 0.01 <= z <= z1 + 0.01 and y0 - SAME <= y <= y1 + SAME \
                    and (gap is None if deep is None else gap is not None and abs(gap) <= deep + SAME):     # (null: no solid at all there, not "any depth")
                break
        else:
            out.append((x, z, y, gap))
    return sorted(out)


def patches(t):
    """The places that are off, neighbours of about one height together: [x0, x1, z0, z1, lowest, highest, how far the solid is off, or null for none there]."""
    drawn = tops(t["drawn"])
    off = {k: g for k, g in gaps(drawn, tops(t["solid"])).items() if is_off(g)}
    seen, out = set(), []
    for k in sorted(off):
        if k in seen:
            continue
        seen.add(k)
        group = [k]
        for a, b in group:                               # (grows as it goes)
            for q in ((a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if q in off and q not in seen and abs(drawn[q] - drawn[(a, b)]) < 0.2 and (off[q] is None) == (off[k] is None):
                    seen.add(q)
                    group.append(q)
        xs, zs, ys = [place(q)[0] for q in group], [place(q)[1] for q in group], [drawn[q] for q in group]
        deep = None if off[k] is None else round(max(abs(off[q]) for q in group), 2)
        out.append([round(v, 2) for v in (min(xs), max(xs), min(zs), max(zs), min(ys), max(ys))] + [deep])
    return out


def open_edges(solid):
    """How many of the solid's edges have a side on one hand only."""
    edges = collections.Counter()
    for t in solid:
        v = [tuple(round(c, 3) for c in q) for q in t]
        edges.update((v[i], v[i - 2]) for i in range(3) if v[i] != v[i - 2])
    return sum(1 for a, b in edges if edges[(a, b)] != edges.get((b, a), 0))


def tops_at(tris, x, z):
    """[(height, triangle)] of every surface that looks up at one place."""
    out = []
    for t in tris:
        a, b, c = t
        d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if d > -1e-7:                                    # (edge on, or it looks down)
            continue
        u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d
        w = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d
        if u >= -1e-6 and w >= -1e-6 and u + w <= 1 + 1e-6:
            out.append((u * a[1] + w * b[1] + (1 - u - w) * c[1], t))
    return out


def missed(t, at, solid=None):
    """What is wrong with a named piece, or ""."""
    x, y, z = at[:3]
    if not any(abs(h - y) <= SAME for h, _ in tops_at(t["solid"] if solid is None else solid, x, z)):
        return "no solid's top at %.2f m at (%.2f, %.2f)" % (y, x, z)
    if "under" not in at[3:]:
        top = max((h for h, _ in tops_at(t["drawn"], x, z)), default=float("-inf"))
        if abs(top - y) > NEAR:
            return "drawn at %.2f m at (%.2f, %.2f), its solid at %.2f" % (top, x, z, y)
    return ""


def without(solid, at):
    """The solid with the piece under a place taken out: its flat top (or slope), and what stands under that top's corners."""
    x, y, z = at[:3]
    at_place = [t for h, t in tops_at(solid, x, z) if abs(h - y) <= SAME]
    near = lambda v: tuple(round(c, 2) for c in v)
    top, grew = {near(v) for t in at_place for v in t}, True
    p = plane(at_place[0])
    face = [t for t in solid if abs(sum(i * j for i, j in zip(plane(t)[0], p[0]))) > 0.9995 and abs(plane(t)[1] - p[1]) < 0.02]
    while grew:                                          # (the rest of the same flat face, a shared edge at a time)
        grew = False
        for t in face:
            q = {near(v) for v in t}
            if len(q & top) >= 2 and not q <= top:
                top |= q
                grew = True
    corners, high = {(v[0], v[2]) for v in top}, max(v[1] for v in top) + 0.01
    return [t for t in solid if not all((near(v)[0], near(v)[2]) in corners and v[1] <= high for v in t)]


def plane(t):
    a, b, c = t
    u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    long = sum(i * i for i in n) ** 0.5 or 1.0
    n = tuple(i / long for i in n)
    return n, sum(i * j for i, j in zip(n, a))


def pieces():
    return {m: row["pieces"] for row in json.load(open(PIECES, encoding="utf-8")) for m in row["models"]}


def broken(kind, name, t, named):
    """A made fault: (the model with it, how far its solid is let down, the pieces asked for by name)."""
    first, tower = name == next(iter(pieces())), name.startswith("oxgate_bank_tower")
    drop = {"low": 0.3, "near": 0.054}.get(kind, 0.0) if first else 0.0
    if kind == "ramp" and name in RIGHT:
        t = {"drawn": t["drawn"], "solid": [tuple((v[0], v[1] - 0.1, v[2]) for v in q) if 0.6 < abs(plane(q)[0][1]) < 0.99 else q for q in t["solid"]]}
    within = lambda q, lo, hi, reach: all(lo < v[1] < hi and max(abs(v[0]), abs(v[2])) < reach for v in q)
    if kind == "crown" and tower:
        t = {"drawn": t["drawn"], "solid": [q for q in t["solid"] if not within(q, 46.05, 47.05, 2.3)]}
        named = {what: at for what, at in named.items() if "crown" not in what}
    elif kind == "lantern" and tower:
        t = {"drawn": t["drawn"], "solid": [q for q in t["solid"] if not within(q, 43.6, 46.05, 3.1)]}
    elif kind == "open" and first:
        t = {"drawn": t["drawn"], "solid": t["solid"][1:]}
    return t, drop, named


def known():
    return {m: row["off"] for row in json.load(open(KNOWN, encoding="utf-8")) for m in row["models"]}


def prove():
    """Every named piece, taken out alone, must be missed; and how many of those the known patches alone would have let pass."""
    bad, n, let, off = [], 0, 0, known()
    for name, named in pieces().items():
        t = model(name)
        drawn = tops(t["drawn"])
        for what, at in named.items():
            n += 1
            left = without(t["solid"], at)
            if len(left) == len(t["solid"]) or not missed(t, at, left):
                bad.append("%s: %s taken out, and it is not missed" % (name, what))
            let += not strange(drawn, tops(left), off.get(name, []))
    for b in bad:
        print("FAIL: " + b)
    print("ROOF_SOLIDS prove: %s (%d pieces taken out one at a time; without its name the grid would have let %d pass)" % ("FAIL (%d)" % len(bad) if bad else "PASS", n, let))
    return 1 if bad else 0


def standing():
    names = set()
    for f in glob.glob(os.path.join(ROOT, "mods", "base", "blocks", "*.tscn")):
        names |= set(re.findall(r'mods/base/models/([A-Za-z0-9_]+)\.glb', open(f, encoding="utf-8").read()))
    return sorted(n for n in names if not n.endswith("_far") and os.path.isfile(os.path.join(ROOT, "mods", "base", "models", n + ".glb")))


def said(diff, n):
    return ", ".join("%s m at %d" % q for q in diff.most_common(n))


def right(after_all):
    """The places that look off and are not, in words."""
    return "".join("; %d more are %s" % (n, what) for n, what in zip(after_all, ("a stair: steps drawn, a ramp solid", "under a road's deck")) if n)


def main(argv):
    asked = [a for a in argv if not a.startswith("--")]
    if "--prove" in argv:
        return prove()
    if "--list" in argv:
        for name in standing():
            m = measure(model(name), 0.0, name)
            if m and (m[0] > SHARE or any(m[3])):
                print("  %s: %.0f%% of %d places off (%s)%s%s" % (name, 100 * m[0], m[1], said(m[2], 3), right(m[3]), "" if m[0] > SHARE else "; so it is not on the list"))
        return 0
    if "--known" in argv:
        for name in asked:
            print(json.dumps({"models": [name], "off": patches(model(name))}))
        return 0
    bad, count = [], 0
    named, off = pieces(), known()
    kind = next((a.partition("=")[2] or "low" for a in argv if a.startswith("--break")), "")
    for name in sorted(set(off) - set(named)):
        bad.append("%s: in roof_known.json, and no piece of it is named in roof_pieces.json" % name)
    if kind == "deck":                                       # (the stretch over the middle of the gorge bridge: the smallest hole a map can make)
        X, _, Z = stands("oxgate_gorge_bridge")[0][1]
        decks().remove(min(decks(), key=lambda d: math.hypot((d[0][0] + d[1][0]) / 2 - X, (d[0][1] + d[1][1]) / 2 - Z)))
    for name in asked or [*named, *RIGHT]:
        t, drop, asks = model(name), 0.0, named.get(name, {})
        if kind and t:
            t, drop, asks = broken(kind, name, t, asks)
        m = measure(t, drop, name)
        if m is None:
            bad.append(name + ": no solid of its own, or a file this does not read")
            continue
        share, places, diff, after_all = m
        if asked:
            print("  %s: %.0f%% of %d places off; solid minus drawn: %s%s" % (name, 100 * share, places, said(diff, 6), right(after_all)))
        if not asked and after_all[1] < UNDER.get(name, 0):
            bad.append("%s: a road's deck lies over %d of its places, %d or more should" % (name, after_all[1], UNDER[name]))
        if name not in named:
            if share > SHARE:
                bad.append("%s: %.0f%% of its %d roof places are off their solid, %.0f%% allowed (%s)" % (name, 100 * share, places, 100 * SHARE, said(diff, 3)))
            continue
        if not named[name]:
            bad.append(name + ": no piece of it is named in tools/roof_pieces.json")
        for what, at in asks.items():
            count += 1
            wrong = missed(t, at)
            if wrong:
                bad.append("%s: %s: %s" % (name, what, wrong))
        new = strange(tops(t["drawn"]), tops(t["solid"]), off.get(name, []), drop)
        if new:
            x, z, y, gap = new[len(new) // 2]
            bad.append("%s: %d of its %d roof places are off their solid and in no known patch, e.g. at (%.2f, %.2f) drawn at %.2f m, %s" % (
                name, len(new), places, x, z, y, "no solid" if gap is None else "the solid %+.3f m from it" % gap))
        holes = open_edges(t["solid"])
        if holes:
            bad.append("%s: its solid is not closed, %d edges have one side only" % (name, holes))
    for row in json.load(open(KNOWN, encoding="utf-8")):
        if "to_mend" in row and set(row["models"]) & set(asked or named):
            print("ROOF_SOLIDS note: to mend: %s: %s" % (", ".join(row["models"]), row["to_mend"]))
    for b in bad:
        print("FAIL: " + b)
    print("ROOF_SOLIDS: %s (%d models, %d pieces)" % ("FAIL (%d)" % len(bad) if bad else "PASS", len(asked or [*named, *RIGHT]), count))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
