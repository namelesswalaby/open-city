#!/usr/bin/env python3
"""Roofs stand where they are drawn: what a helicopter, a person or a thing thrown up there rests on is the roof that is seen.

Reads a model straight from its .glb: no game, no Blender. On a 0.5 m grid it takes the highest drawn surface and the highest
solid at each place. A place counts when the drawn top is over LOW; it is off when the solid there is more than NEAR above or
below it, or there is none. (helland lands on flat roofs only: a pitched one under a flat lid is seen here and nowhere else.)
MENDED names the models put right so far, each with the share of its places that may be off (gutters, fins, a mast). A model
mended later is added. The rest are not judged: --list says how each of them stands, and many are off for good reasons.

    python3 tools/check_roof_solids.py              the models in MENDED; ends ROOF_SOLIDS: PASS or FAIL
    python3 tools/check_roof_solids.py NAME...      just these, with the commonest differences; judged by SHARE
    python3 tools/check_roof_solids.py --list       every model that stands in a block and is over SHARE (two minutes)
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


def standing():
    names = set()
    for f in glob.glob(os.path.join(ROOT, "mods", "base", "blocks", "*.tscn")):
        names |= set(re.findall(r'mods/base/models/([A-Za-z0-9_]+)\.glb', open(f, encoding="utf-8").read()))
    return sorted(n for n in names if not n.endswith("_far") and os.path.isfile(os.path.join(ROOT, "mods", "base", "models", n + ".glb")))


def said(diff, n):
    return ", ".join("%s m at %d" % q for q in diff.most_common(n))


def main(argv):
    asked = [a for a in argv if not a.startswith("--")]
    if "--list" in argv:
        for name in standing():
            m = measure(name)
            if m and m[0] > SHARE:
                print("  %s: %.0f%% of %d places off (%s)" % (name, 100 * m[0], m[1], said(m[2], 3)))
        return 0
    bad = []
    for n, name in enumerate(asked or MENDED):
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
    print("ROOF_SOLIDS: %s (%d models)" % ("FAIL (%d)" % len(bad) if bad else "PASS", len(asked or MENDED)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
