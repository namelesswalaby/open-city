#!/usr/bin/env python3
"""Roofs stand where they are drawn: what a helicopter, a person or a thing thrown up there rests on is the roof that is seen.

Reads a model straight from its .glb: no game, no Blender. On a 0.5 m grid it takes the highest drawn surface and the highest
solid at each place. A place counts when the drawn top is over LOW; it is off when the solid there is more than NEAR above or
below it, or there is none. (helland lands on flat roofs only: a pitched one under a flat lid is seen here and nowhere else.)
MENDED names the models put right so far, each with the share of its places that may be off (gutters, fins, a mast). A model
mended later is added. A share alone hides a small piece that goes missing, so every solid a mend added is also named in
tools/roof_pieces.json, with a place on its top [x, y, z] in the model's own metres: there must be a solid's top within SAME of
that height there, and the drawn top as well ("under": something is drawn over it, only the solid is asked for). A model in
MENDED with no piece named fails. The rest are not judged: --list says how each of them stands, and many are off for good reasons.

    python3 tools/check_roof_solids.py              the models in MENDED; ends ROOF_SOLIDS: PASS or FAIL
    python3 tools/check_roof_solids.py NAME...      just these, with the commonest differences; judged by SHARE
    python3 tools/check_roof_solids.py --list       every model that stands in a block and is over SHARE (two minutes)
    python3 tools/check_roof_solids.py --prove      takes each named piece out of the solid in turn: each must be missed
    python3 tools/check_roof_solids.py --break      the first model's solid is let down 0.3 m first: must FAIL
"""
import collections
import glob
import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP, NEAR, LOW, SHARE, FEW = 0.5, 0.05, 2.5, 0.10, 12
SAME = 0.02
PIECES = os.path.join(ROOT, "tools", "roof_pieces.json")
COMP = {5121: ("B", 1), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
WIDTH = {"SCALAR": 1, "VEC3": 3}
MENDED = {
    "mrmc_office": 0.03,
    "kit_alley_garage_1": 0.02,
    "kit_alley_garage_1_painted": 0.02,
    "kit_alley_garage_1_painted_b": 0.02,
    "kit_alley_garage_2": 0.02,
    "kit_alley_garage_2_painted": 0.02,
    "kit_alley_garage_2_painted_b": 0.02,
    "oxgate_grain_elevator_painted": 0.35,
    "kit_dormitory_painted": 0.02,
    "kit_dormitory_painted_b": 0.02,
    "kit_shopfront_wide_painted": 0.02,
    "kit_shopfront_wide_painted_glass": 0.02,
    "kit_shopfront_wide_20_painted": 0.02,
    "kit_shopfront_wide_20_painted_glass": 0.02,
    "kit_shopfront_wide_25_painted": 0.02,
    "kit_shopfront_wide_25_painted_glass": 0.02,
    "kit_shopfront_narrow_painted": 0.02,
    "kit_shopfront_narrow_painted_glass": 0.02,
    "kit_shopfront_narrow_20_painted": 0.02,
    "kit_shopfront_narrow_20_painted_glass": 0.02,
    "kit_shopfront_narrow_25_painted": 0.02,
    "kit_shopfront_narrow_25_painted_glass": 0.02,
    "kit_shopfront_narrow_f_painted": 0.02,
    "kit_shopfront_narrow_f_painted_glass": 0.02,
    "kit_roadside_diner": 0.02,
    "kit_roadside_diner_painted": 0.02,
    "kit_roadside_diner_painted_b": 0.02,
    "oxgate_bank_tower_painted": 0.02,
    "oxgate_movie_palace": 0.02,
    "oxgate_mall": 0.005,
    "oxgate_beepis_head_office": 0.02,
    "kit_shopfront_narrow_e_painted": 0.02,
    "kit_shopfront_narrow_e_painted_glass": 0.02,
    "kit_shopfront_corner_w_painted": 0.08,
    "kit_shopfront_corner_w_painted_glass": 0.08,
    "oxgate_bowling_alley_painted": 0.05,
    "oxgate_college_shops": 0.05,
    "oxgate_office_block_1920s_painted": 0.06,
    "megacorp_tower": 0.06,
    "omni_mart_canopy": 0.05,
    "walabys_store": 0.03,
    "police_station": 0.05,
    "police_garage": 0.05,
}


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
    for node in g.get("nodes", []):
        if "mesh" not in node:
            continue
        if any(k in node for k in ("rotation", "scale", "matrix")) or node.get("children"):
            return None
        t = node.get("translation", [0, 0, 0])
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


def measure(name, drop=0.0):
    """(share of places off, places, Counter of differences), or None: no solid of its own, or not read."""
    t = triangles(os.path.join(ROOT, "mods", "base", "models", name + ".glb"))
    if not t or not t["solid"]:
        return None
    drawn, solid = tops(t["drawn"]), tops(t["solid"])
    at = [k for k in drawn if drawn[k] > LOW]
    diff = collections.Counter("none" if k not in solid else "%+.2f" % (solid[k] - drop - drawn[k]) for k in at)
    off = sum(n for d, n in diff.items() if d == "none" or abs(float(d)) > NEAR)
    return (off / len(at) if len(at) >= FEW else 0.0), len(at), diff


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


def prove():
    """Every named piece, taken out alone, must be missed; and how many of those the share would have let pass."""
    bad, n, let = [], 0, 0
    for name, named in pieces().items():
        t = triangles(os.path.join(ROOT, "mods", "base", "models", name + ".glb"))
        drawn = tops(t["drawn"])
        for what, at in named.items():
            n += 1
            left = without(t["solid"], at)
            if len(left) == len(t["solid"]) or not missed(t, at, left):
                bad.append("%s: %s taken out, and it is not missed" % (name, what))
            solid = tops(left)
            places = [k for k in drawn if drawn[k] > LOW]
            off = sum(1 for k in places if k not in solid or abs(solid[k] - drawn[k]) > NEAR)
            let += len(places) >= FEW and off / len(places) <= MENDED.get(name, SHARE)
    for b in bad:
        print("FAIL: " + b)
    print("ROOF_SOLIDS prove: %s (%d pieces taken out one at a time; the share alone would have let %d pass)" % ("FAIL (%d)" % len(bad) if bad else "PASS", n, let))
    return 1 if bad else 0


def standing():
    names = set()
    for f in glob.glob(os.path.join(ROOT, "mods", "base", "blocks", "*.tscn")):
        names |= set(re.findall(r'mods/base/models/([A-Za-z0-9_]+)\.glb', open(f, encoding="utf-8").read()))
    return sorted(n for n in names if not n.endswith("_far") and os.path.isfile(os.path.join(ROOT, "mods", "base", "models", n + ".glb")))


def said(diff, n):
    return ", ".join("%s m at %d" % q for q in diff.most_common(n))


def main(argv):
    asked = [a for a in argv if not a.startswith("--")]
    if "--prove" in argv:
        return prove()
    if "--list" in argv:
        for name in standing():
            m = measure(name)
            if m and m[0] > SHARE:
                print("  %s: %.0f%% of %d places off (%s)" % (name, 100 * m[0], m[1], said(m[2], 3)))
        return 0
    bad = []
    named, count = pieces(), 0
    for name in sorted(set(named) - set(MENDED)):
        bad.append("%s: named in roof_pieces.json and not in MENDED" % name)
    for n, name in enumerate(asked or MENDED):
        if name in MENDED and not named.get(name):
            bad.append(name + ": no piece of it is named in tools/roof_pieces.json")
        if named.get(name):
            t = triangles(os.path.join(ROOT, "mods", "base", "models", name + ".glb"))
            for what, at in named[name].items():
                count += 1
                wrong = missed(t, at) if t else "a file this does not read"
                if wrong:
                    bad.append("%s: %s: %s" % (name, what, wrong))
        m = measure(name, 0.3 if "--break" in argv and n == 0 else 0.0)
        if m is None:
            bad.append(name + ": no solid of its own, or a file this does not read")
            continue
        share, places, diff = m
        if asked:
            print("  %s: %.0f%% of %d places off; solid minus drawn: %s" % (name, 100 * share, places, said(diff, 6)))
        if share > MENDED.get(name, SHARE):
            bad.append("%s: %.0f%% of its %d roof places are off their solid, %.0f%% allowed (%s)" % (name, 100 * share, places, 100 * MENDED.get(name, SHARE), said(diff, 3)))
    for b in bad:
        print("FAIL: " + b)
    print("ROOF_SOLIDS: %s (%d models, %d pieces)" % ("FAIL (%d)" % len(bad) if bad else "PASS", len(asked or MENDED), count))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
