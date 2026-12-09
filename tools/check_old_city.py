"""The old city in its quarry stone (the PC's item 277): does the map draw the Plat as its lore says?

    python tools/check_old_city.py [--break=towers|model]

Reads mods/base/maps/region.json (written by tools/make_region.py) and the four block scenes of
tools/make_old_city.py. Prints one line a verdict and ends OLDCITY: PASS or OLDCITY: FAIL (n).

  C1  the four scenes exist, each building in them is a model of art/old_city.py's kit that is in
      mods/base/models/ and imported (its .import beside it), and each has a height for the far view;
  C2  the Circle (mods/base/lore/city.md, "The Fronts", "The Towers"): of its four quarters (the two
      squares next to the circle's greens on each corner), two are the stone fronts on both their
      squares, and the other two hold the towers (base:towers, base:megacorp_tower or base:bank) on both;
  C3  towers stand only there: no base:towers anywhere else inside the Plat;
  C4  Statehouse Square, Clerks' Rows and Ditch Walk are drawn: at least four squares of halls, four
      of rows, three of the Walk; the Quarter (the Plat's west half, west of the circle) holds no
      offices, towers or shops besides the shops at the rows' ends;
  C5  the Walk's public buildings stand on the Plat's north row, east of the Quarter;
  C6  the fronts go "a block down each avenue": of the two squares beside each avenue's first square
      past the circle's quarters, at least six of the eight are fronts.

--break=towers reads one fronts square as towers (C2 and C3 must fail); --break=model asks for a
model that is not there (C1 must fail); --break=avenue reads three avenue fronts as shops (C6 must fail).
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")
MODELS = os.path.join(ROOT, "mods", "base", "models")
SCENES = ("circle_fronts", "statehouse_square", "clerks_rows", "ditch_walk")
PLAT = (-7, -9, 10)             # the Plat's first square (i, j) and its size, as PLAT in tools/make_region.py
GREENS = ("base:circle_green", "base:circle_monument")
TOWERS = ("base:towers", "base:megacorp_tower", "base:bank")      # Open City Bank is one of the Towers (item 324)

brk = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
fails = 0


def verdict(name, ok, what):
    global fails
    fails += 0 if ok else 1
    print("%s %s: %s" % (name, "PASS" if ok else "FAIL", what))


# C1: the scenes and their models.
bad = []
count = 0
for sc in SCENES:
    path = os.path.join(BLOCKS, sc + ".tscn")
    if not os.path.exists(path):
        bad.append(sc + ".tscn missing")
        continue
    text = open(path, encoding="utf-8").read()
    models = re.findall(r'path="res://mods/base/models/([a-z0-9_]+)\.glb"', text)
    if brk == "model":
        models.append("city_nothing_old")
    for m in models:
        count += 1
        if not m.startswith("city_") or not os.path.exists(os.path.join(MODELS, m + ".glb")) or not os.path.exists(os.path.join(MODELS, m + ".glb.import")):
            bad.append(m)
    inst = len(re.findall(r'parent="Buildings" instance=', text))
    if inst == 0 or text.count("metadata/height") < inst:
        bad.append(sc + ": %d buildings, %d heights" % (inst, text.count("metadata/height")))
verdict("C1", not bad, "%d models in %d scenes, all the kit's and imported" % (count, len(SCENES)) if not bad else "wrong: " + ", ".join(bad))

# The Plat as the map draws it.
region = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
grid, legend = region["grid"], region["legend"]
oi, oj = grid["origin"]


def at(i, j):
    ch = grid["rows"][j - oj][i - oi]
    return legend.get(ch, "")


i0, j0, n = PLAT
plat = {(i, j): at(i, j) for i in range(i0, i0 + n) for j in range(j0, j0 + n)}
greens = sorted(k for k, v in plat.items() if v in GREENS)
if len(greens) != 4:
    verdict("C2", False, "the circle's greens: %d squares, not 4" % len(greens))
    print("OLDCITY: FAIL (%d)" % (fails + 1))
    sys.exit(1)
gi = sorted({i for i, _ in greens})
gj = sorted({j for _, j in greens})
quarters = {}
for name, (ci, cj, si, sj) in {"north-west": (gi[0], gj[0], -1, -1), "north-east": (gi[1], gj[0], 1, -1),
                                "south-west": (gi[0], gj[1], -1, 1), "south-east": (gi[1], gj[1], 1, 1)}.items():
    quarters[name] = [(ci, cj + sj), (ci + si, cj)]          # the square beyond the green on each axis
if brk == "towers":
    plat[quarters["north-east"][0]] = "base:towers"
kinds = {q: [plat[s] for s in sq] for q, sq in quarters.items()}
stone = [q for q, ks in kinds.items() if all(k == "base:circle_fronts" for k in ks)]
glass = [q for q, ks in kinds.items() if all(k in TOWERS for k in ks)]
verdict("C2", len(stone) == 2 and len(glass) == 2,
        "the Circle's quarters: stone %s, towers %s (%s)" % (stone, glass, "; ".join("%s %s" % (q, "/".join(k.split(":")[1] for k in ks)) for q, ks in kinds.items())))

in_quarters = {s for q in glass for s in quarters[q]}
stray = sorted(s for s, v in plat.items() if v == "base:towers" and s not in in_quarters)
verdict("C3", not stray, "towers only on the two quarters the lore gives them" if not stray else "towers elsewhere in the Plat: %s" % stray)

counts = {b: sum(1 for v in plat.values() if v == b) for b in ("base:statehouse_square", "base:clerks_rows", "base:ditch_walk")}
west = gi[0] - 1                      # the Quarter: the Plat's columns west of the circle's quarters
quarter_bad = sorted((s, v) for s, v in plat.items() if s[0] < west and v in ("base:offices", "base:towers"))
ok4 = counts["base:statehouse_square"] >= 4 and counts["base:clerks_rows"] >= 4 and counts["base:ditch_walk"] >= 3 and not quarter_bad
verdict("C4", ok4, "halls %d, rows %d, the Walk %d; offices or towers in the Quarter: %s" % (
    counts["base:statehouse_square"], counts["base:clerks_rows"], counts["base:ditch_walk"], quarter_bad or "none"))

walk = sorted(s for s, v in plat.items() if v == "base:ditch_walk")
verdict("C5", all(j == j0 and i > west for i, j in walk), "the Walk on %s (the north row is j %d, the Quarter west of i %d)" % (walk, j0, west))

firsts = {(gi[0] - 1, gj[0] - 1): (1, 1), (gi[1] + 1, gj[0] - 1): (-1, 1), (gi[0] - 1, gj[1] + 1): (1, -1), (gi[1] + 1, gj[1] + 1): (-1, -1)}
beside = []
for (ai, aj), (di, dj) in firsts.items():      # the avenue's first square, and the way back to the circle
    beside += [(ai - di, aj), (ai, aj - dj)]   # the two squares beside it, away from the circle's quarters
if brk == "avenue":
    for sq in beside[:3]:
        plat[sq] = "base:shops"
fronts = [sq for sq in beside if plat.get(sq) == "base:circle_fronts"]
verdict("C6", len(fronts) >= 6, "fronts on %d of the 8 squares beside the avenues' first squares (%s)" % (
    len(fronts), ", ".join("%s %s" % (sq, plat.get(sq, "?").split(":")[-1]) for sq in beside)))

print("OLDCITY: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
sys.exit(1 if fails else 0)
