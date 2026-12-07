"""Check: the blocks P59 mended by picture (DEVLOG, Windows 120) keep their dressing.

    python tools/check_block_dress.py                 ends BLOCK_DRESS: PASS or FAIL
    python tools/check_block_dress.py --break=bare    reads each block without its grass beds: D1 must FAIL
    python tools/check_block_dress.py --break=wide    draws each tree scatter over the whole cell: D2 must FAIL
    python tools/check_block_dress.py --break=inside  stands one loose thing inside a building: D3 must FAIL

Pictures of one cell of every kind of block (2026-12-07) found five that read flat and bare from
the street: block_one, depot, towers, offices, works. Each was one sheet of grey round its buildings.
  D1 planted ground: of each block's open ground (its 84 m square less its buildings' footprints),
     at least SHARE[name] is painted green (grass beds, verges, a green)
  D2 the trees can grow: every tree scatter draws inside one green bed. square.gd plants a tree only
     on green paint, so a scatter drawn over the whole cell put 4 trees of 18 asked
  D3 nothing loose (a car, a crate) stands inside a building's footprint
Reads only the block files; no Godot. Each mended block is also pictured in docs/pictures/windows120/.
"""
import json, os, sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
SHARE = {"block_one": 0.25, "depot": 0.08, "towers": 0.08, "offices": 0.10, "works": 0.05}
HALF = 42.0          # the ground a block's buildings and beds stand on, from its middle


def green(colour):
    c = colour.lstrip("#")
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return g > r + 12 and g > b + 12


def rect(pos, size):
    return (pos[0] - size[0] / 2, pos[-1] - size[-1] / 2, pos[0] + size[0] / 2, pos[-1] + size[-1] / 2)


def overlap(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def area_of(rects, clip):
    """The area of a union of rectangles inside clip, on a 0.5 m grid (exact enough here)."""
    step, n = 0.5, 0
    x = clip[0] + step / 2
    while x < clip[2]:
        z = clip[1] + step / 2
        while z < clip[3]:
            if any(r[0] <= x <= r[2] and r[1] <= z <= r[3] for r in rects):
                n += 1
            z += step
        x += step
    return n * step * step


def main():
    brk = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
    fails = 0

    def say(ok, text):
        nonlocal fails
        fails += 0 if ok else 1
        print("BLOCK_DRESS %s %s" % ("ok  " if ok else "FAIL", text))

    cell = (-HALF, -HALF, HALF, HALF)
    for name, want in SHARE.items():
        b = json.load(open(os.path.join(ROOT, "mods", "base", "blocks", name + ".json"), encoding="utf-8"))
        ground = [p for p in b.get("paint", []) if p.get("pos", [0, 0, 0])[1] == 0]
        beds = [rect(p["pos"], p["size"]) for p in ground if green(p["color"]) and brk != "bare"]
        built = [rect(x["pos"], x["size"]) for x in b.get("buildings", []) if x["pos"][1] == 0 and x["size"][0] > 1 and x["size"][2] > 1]
        open_ground = HALF * HALF * 4 - area_of(built, cell)
        planted = area_of([(max(r[0], cell[0]), max(r[1], cell[1]), min(r[2], cell[2]), min(r[3], cell[3])) for r in beds], cell)
        say(planted / open_ground >= want, "D1 %s: %.0f of %.0f m2 of open ground planted (%.0f%%, %.0f%% wanted)" % (
            name, planted, open_ground, 100 * planted / open_ground, 100 * want))
        trees = [s for s in b.get("scatter", []) if s.get("kind", "tree") == "tree"]
        stray = []
        for s in trees:
            a = [-HALF, -HALF, HALF, HALF] if brk == "wide" else s.get("area", [-40, -40, 40, 40])
            if not any(a[0] >= r[0] - 0.01 and a[1] >= r[1] - 0.01 and a[2] <= r[2] + 0.01 and a[3] <= r[3] + 0.01 for r in beds):
                stray.append(a)
        say(trees and not stray, "D2 %s: %d tree scatters, %d drawn outside every green bed%s" % (
            name, len(trees), len(stray), (" (first %s)" % stray[0]) if stray else ""))
        things = list(b.get("entities", []))
        if brk == "inside" and built:
            r = built[0]
            things.append({"id": "base:crate", "pos": [(r[0] + r[2]) / 2, 0.5, (r[1] + r[3]) / 2]})
        inside = [(e.get("id"), e["pos"]) for e in things
                  if any(r[0] + 0.3 < e["pos"][0] < r[2] - 0.3 and r[1] + 0.3 < e["pos"][2] < r[3] - 0.3 for r in built)]
        say(not inside, "D3 %s: %d loose things, %d inside a building%s" % (name, len(things), len(inside), (" (%s at %s)" % inside[0]) if inside else ""))
    print("BLOCK_DRESS: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
    sys.exit(0 if fails == 0 else 1)


main()
