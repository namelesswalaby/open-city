"""Writes Wendwater Laboratories' works north of the city, one block scene a square (the PC's item
287; walaby, 2026-12-08: a big drug company's works north of the city, from his sketch of the
region: "pharma factory"):

  mods/base/blocks/wendwater_<col><row>.tscn    col a to j west to east (squares i -11 to -2),
                                                row 1 to 4 south to north (squares j -81 to -84)

    python tools/make_pharma_works.py            then python tools/make_region.py puts them on the map
    python tools/make_pharma_works.py --check    checks the plan only, writes nothing

The site is 1 km along the country road row_-5_1 (z -8050, its south edge) and 400 m deep, its
middle at about (-650, -8250): some 8 km north of the ring's middle and 0.6 km west of it, 1.2 km
west of the north motorway, whose junction with the same road (the diamond at z -8050) is the way
in from the city; the road's west end meets Tolvermill's link at (-6450, -8050), the way to the
town. It is short of the sketch's 1.5 km across, said in the DEVLOG (Windows entry for item 287).

The models are art/pharma_works.py's (python art/build.py pharma_works). This only places them:
change the plan or the numbers here and run it, do not hand-edit the scenes. tools/make_region.py
imports cells() from here, so the map and the scenes never disagree.

Block metres: x east, z south, the square's edge 50 m from the middle. No block has streets of its
own ("roads": false, no pavement ring): the country road past the front row is the map's. A fence
runs round the whole site (on the squares' outer sides, 4 to 10 m in from their edges), with two
gaps in the front: the main gate (gatehouse, barrier, sign) and the lorry gate (barrier, hut).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKS = os.path.join(HERE, "..", "mods", "base", "blocks")

I0, J0 = -11, -81            # the front row's west square
# The plan, north row first (j -84, -83, -82, -81), west to east. L lawn, P staff car park, B the
# lab block, G the main gate, H a production hall, T tanks, S the stacks, Y the lorry yard, Q the
# lorry gate.
PLAN = [
    "LLLLLLLLLL",
    "LTHHSHHTYL",
    "LHHLLHHTYL",
    "LPPBGPPLQL",
]
KINDS = {"L": "lawn", "P": "car park", "B": "lab", "G": "gate", "H": "hall", "T": "tanks", "S": "stacks", "Y": "lorry yard", "Q": "lorry gate"}
GROUND = {"L": "Color(0.36, 0.47, 0.27, 1)", "default": "Color(0.52, 0.53, 0.52, 1)"}
FENCE = {"w": -46.0, "e": 46.0, "n": -46.0, "s": 40.0}   # where each outer side's fence stands in its square
FENCE_LEN = 10.0
GAPS = {"G": (0.0, 14.0), "Q": (-7.0, 7.0)}              # the front fence's gap, x from and to

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
TURN = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"     # a quarter turn: a fence's length runs north-south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"

MODELS = ["hall", "lab", "tank", "stack", "piperack", "gatehouse", "barrier", "sign", "fence", "car_park", "yard", "trailer"]
HEIGHTS = {"hall": 13.0, "lab": 14.0, "tank": 15.0, "stack": 32.0, "gatehouse": 5.5, "piperack": 6.5, "sign": 3.8, "trailer": 4.0}
FLAT = ("car_park", "yard", "barrier")                    # drawn on or near the ground: no pad, no stand-in

# What stands on each kind of square: (model, transform, x, z).
STANDS = {
    "L": [],
    "P": [("car_park", ID, 0.0, -22.0), ("car_park", ID, 0.0, 18.0)],
    "B": [("lab", ID, 0.0, 28.0), ("car_park", ID, 0.0, -24.0)],
    "G": [("gatehouse", ID, -2.0, 30.0), ("barrier", ID, 1.6, 26.0), ("sign", ID, -26.0, 36.0)],
    "H": [("hall", ID, 0.0, 22.0), ("piperack", ID, 0.0, -34.0)],
    "T": [("tank", ID, x, z) for z in (-15.0, 6.0) for x in (-25.0, -8.0, 9.0)] + [("piperack", ID, -8.0, 26.0)],
    "S": [("stack", ID, -15.0, -12.0), ("stack", ID, 15.0, -12.0), ("tank", ID, -15.0, 22.0), ("tank", ID, 15.0, 22.0),
          ("piperack", ID, 0.0, 5.0)],
    "Y": [("yard", ID, 0.0, 0.0), ("trailer", ID, -24.0, -2.0), ("trailer", ID, -4.0, -2.0), ("trailer", ID, 22.0, 4.0)],
    "Q": [("yard", ID, 0.0, -12.0), ("barrier", BACK, 6.0, 30.0), ("gatehouse", ID, -16.0, 34.0)],
}


def squares():
    """[(i, j, letter)] for every square of the plan."""
    out = []
    for r, row in enumerate(PLAN):
        j = J0 - (len(PLAN) - 1 - r)
        for c, ch in enumerate(row):
            out.append((I0 + c, j, ch))
    return out


def name_of(i, j):
    return "wendwater_%s%d" % ("abcdefghij"[i - I0], J0 - j + 1)


def middle():
    """The site's middle in metres [x, z]."""
    return [(I0 + (len(PLAN[0]) - 1) / 2) * 100.0, (J0 - (len(PLAN) - 1) / 2) * 100.0]


def cells():
    """The map's "cells" for the works (tools/make_region.py): each square whose scene is written."""
    return [{"at": [i, j], "block": "base:" + name_of(i, j)} for i, j, _ in squares()
            if os.path.exists(os.path.join(BLOCKS, name_of(i, j) + ".tscn"))]


def sides(i, j):
    """The outer sides of the site this square is on."""
    i1, j1 = I0 + len(PLAN[0]) - 1, J0 - (len(PLAN) - 1)
    return [s for s, on in (("w", i == I0), ("e", i == i1), ("n", j == j1), ("s", j == J0)) if on]


def fence_pieces(ch, side):
    """[(transform, x, z)] for one side's fence."""
    out = []
    at = FENCE[side]
    k = -50.0 + FENCE_LEN / 2
    while k < 50.0:
        if side in ("n", "s"):
            gap = GAPS.get(ch) if side == "s" else None
            if not (gap and k + FENCE_LEN / 2 > gap[0] and k - FENCE_LEN / 2 < gap[1]):
                out.append((ID, k, at))
        elif k < FENCE["s"]:                     # west and east sides stop at the front fence's line
            out.append((TURN, at, k))
        k += FENCE_LEN
    return out


def scene(i, j, ch):
    name = name_of(i, j)
    out = []
    w = out.append
    w("[gd_scene format=3]\n")
    w('[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]')
    used = sorted({m for m, *_ in STANDS[ch]} | ({"fence"} if sides(i, j) else set()))
    for m in used:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/pharma_%s.glb" id="%s"]' % (m, m))
    w("")
    w('[node name="%s" type="Node3D"]' % name)
    w('script = ExtResource("block")')
    w('title = "Wendwater Laboratories: %s"' % KINDS[ch])
    w("ground_color = %s" % GROUND.get(ch, GROUND["default"]))
    if ch != "L":
        w("level = true")
    w('more = {"pavement_ring": false, "roads": false}')
    w('metadata/_about = "Wendwater Laboratories\' works, [%d, %d]: %s (the PC\'s item 287). Written by tools/make_pharma_works.py: do not edit by hand."\n'
      % (i, j, KINDS[ch]))
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    n = {}
    for m, t, x, z in STANDS[ch]:
        n[m] = n.get(m, 0) + 1
        w('[node name="%s%d" parent="Buildings" instance=ExtResource("%s")]' % (m.title().replace("_", ""), n[m], m))
        w("transform = " + t % (x, 0, z))
        if m in FLAT:
            w("metadata/pad = false")
        else:
            w('metadata/pad = "works"')
            w("metadata/height = %s" % HEIGHTS[m])
        w("")
    if sides(i, j):
        w('[node name="Fence" type="Node3D" parent="."]\n')
        k = 0
        for side in sides(i, j):
            for t, x, z in fence_pieces(ch, side):
                k += 1
                w('[node name="Fence%d" parent="Fence" instance=ExtResource("fence")]' % k)
                w("transform = " + t % (x, 0, z))
                w("metadata/pad = false")
                w("")
    return "\n".join(out).rstrip() + "\n"


def check(on_map=False):
    """The plan's own rules; on_map: also what tools/make_region.py wrote and the brand's entry.
    --break=gate (the front row loses its main gate), --break=road (a way laid through the site),
    --break=cell (one square left off the map), all in memory: each must turn it red."""
    import json
    global PLAN
    fails = []
    if "--break=gate" in sys.argv:
        PLAN = PLAN[:-1] + [PLAN[-1].replace("G", "L")]
    rows = {len(r) for r in PLAN}
    if len(rows) != 1:
        fails.append("the plan's rows differ in length: %s" % sorted(rows))
    for i, j, ch in squares():
        if ch not in STANDS:
            fails.append("[%d, %d]: no kind %r" % (i, j, ch))
    front = PLAN[-1]
    for ch in ("G", "Q"):
        if ch not in front:
            fails.append("the front row has no %s (a gate onto the road)" % KINDS[ch])
    for ch, want in (("H", 4), ("T", 1), ("S", 1), ("B", 1), ("P", 2), ("Y", 1)):
        got = sum(r.count(ch) for r in PLAN)
        if got < want:
            fails.append("%d %s squares, %d wanted" % (got, KINDS[ch], want))
    # the site's middle, against the sketch: 8 km north of the ring's middle and 0.6 km west (300 m either way)
    mx = (I0 + (len(PLAN[0]) - 1) / 2) * 100.0
    mz = (J0 - (len(PLAN) - 1) / 2) * 100.0
    if abs(mx + 600.0) > 300 or abs(mz + 8000.0) > 400:
        fails.append("the site's middle (%d, %d) is not where the sketch puts it (-600, -8000)" % (mx, mz))
    for m, *_ in [s for v in STANDS.values() for s in v]:
        if not os.path.exists(os.path.join(HERE, "..", "mods", "base", "models", "pharma_%s.glb" % m)):
            fails.append("model pharma_%s.glb is not built (python art/build.py pharma_works)" % m)
    if on_map:
        root = os.path.join(HERE, "..")
        m = json.load(open(os.path.join(root, "mods", "base", "maps", "region.json"), encoding="utf-8"))
        cells = {tuple(c["at"]): c["block"] for c in m["cells"]}
        if "--break=cell" in sys.argv:
            cells.pop((I0, J0), None)
        for i, j, ch in squares():
            want = "base:" + name_of(i, j)
            if cells.get((i, j)) != want:
                fails.append("[%d, %d] holds %s on the map, not %s (run tools/make_region.py)" % (i, j, cells.get((i, j)), want))
            if not os.path.exists(os.path.join(BLOCKS, name_of(i, j) + ".tscn")):
                fails.append("%s.tscn is not written" % name_of(i, j))
        x0, x1 = (I0 - 0.5) * 100.0, (I0 + len(PLAN[0]) - 0.5) * 100.0
        z0, z1 = (J0 - len(PLAN) + 0.5) * 100.0, (J0 + 0.5) * 100.0
        ways = m["ways"] + ([{"name": "broken", "run": [[mx, z0 - 200.0], [mx, z1 + 200.0]]}] if "--break=road" in sys.argv else [])
        for w in ways:
            r = w["run"]
            for a, b in zip(r, r[1:]):
                n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 10.0))
                hit = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
                if any(x0 < x < x1 and z0 < z < z1 - 12.0 for x, z in hit):
                    fails.append("the way %s crosses the works (it may only pass along the front, z %d)" % (w["name"], z1))
                    break
        front = [w for w in m["ways"] if w["name"] == "row_-5_1"]
        if not front or not (front[0]["run"][0][0] <= -6400 and front[0]["run"][-1][0] >= 600 and all(abs(p[1] - z1) < 1 for p in front[0]["run"])):
            fails.append("row_-5_1 no longer runs past the works' front from Tolvermill's link to the motorway's junction")
        else:
            links = [w for w in m["ways"] if w["name"] == "mill_town_link"]
            west = front[0]["run"][0]
            if not links or min(abs(p[0] - west[0]) + abs(p[1] - west[1]) for p in links[0]["run"]) > 1:
                fails.append("Tolvermill's link does not meet row_-5_1's west end")
        brand = json.load(open(os.path.join(root, "mods", "base", "brands", "megacorp.json"), encoding="utf-8"))
        ww = [c for c in brand["companies"] if c["id"] == "wendwater"]
        if not ww or not all(k in ww[0].get("colors", {}) for k in ("stripe", "letters", "cladding")) or not ww[0].get("sign"):
            fails.append("megacorp.json has no wendwater company with its sign and colours")
    for f in fails:
        print("  FAIL", f)
    print("PHARMAWORKS: %s (%d squares, middle %d, %d)" % ("FAIL" if fails else "PASS", len(squares()), mx, mz))
    return not fails


def main():
    ok = check(on_map="--check" in sys.argv)
    if "--check" in sys.argv or not ok:
        sys.exit(0 if ok else 1)
    for i, j, ch in squares():
        with open(os.path.join(BLOCKS, name_of(i, j) + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
            f.write(scene(i, j, ch))
    print("wrote %d block scenes" % len(squares()))


if __name__ == "__main__":
    main()
