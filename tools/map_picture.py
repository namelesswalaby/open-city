"""Draws a map file as a picture, seen from above: python tools/map_picture.py [out.png]
One coloured square per block, roads drawn in, higher ground lighter. Needs Pillow."""
import json, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(__file__)
m = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "city.json"), encoding="utf-8"))
COLOURS = {
    "shore": "#4d8a8f", "terrace": "#a3785e", "depot": "#6b6f5e", "park": "#4f8a45", "block_one": "#b8a27a",
    "towers": "#6f7f90", "offices": "#8f8478", "shops": "#c98f5a", "houses": "#8fb070", "docks": "#4b4d50",
    "field": "#9aa04c", "woods": "#2f5a34",
    "moor": "#8a8a5c", "crags": "#8c8a78", "forestry": "#3d5c3e", "summit": "#8f8d78", "viewpoint": "#8a8a5c",
    "reservoir": "#3d6f8c", "reservoir_dam": "#3d6f8c", "reservoir_tower": "#3d6f8c", "dam_bank": "#7d9a5e", "dam_outfall": "#7d9a5e",
}
S = 44                                    # pixels per cell
g = m["grid"]
x0, z0 = g["origin"]
rows = g["rows"]
h0 = m["heights"]["origin"]
heights = m["heights"]["rows"]
top = max(max(r) for r in heights)


def junction_h(i, j):
    r, c = j - h0[1], i - h0[0]
    return heights[r][c] if 0 <= r < len(heights) and 0 <= c < len(heights[r]) else m["seabed"]


img = Image.new("RGB", (len(rows[0]) * S, len(rows) * S), "#2a5f7a")
d = ImageDraw.Draw(img)
roads = set()
blocks = {}
for r, line in enumerate(rows):
    for c, letter in enumerate(line):
        name = m["legend"][letter].split(":")[1]
        x, z = x0 + c, z0 + r
        blocks[(x, z)] = name
        if name == "shore":
            lift = max(junction_h(x + a, z + b) for a in (0, 1) for b in (0, 1))
            if lift < 0:
                continue
        base = Image.new("RGB", (1, 1), COLOURS.get(name, "#888888")).getpixel((0, 0))
        level = sum(junction_h(x + a, z + b) for a in (0, 1) for b in (0, 1)) / 4
        k = 0.8 + 0.45 * max(0, level) / top
        d.rectangle([c * S, r * S, c * S + S - 1, r * S + S - 1], fill=tuple(min(255, int(v * k)) for v in base))
no_roads = {"shore", "field", "woods"}
for (x, z), name in blocks.items():
    if name in no_roads:
        continue
    for a, b in (((x, z), (x + 1, z)), ((x, z + 1), (x + 1, z + 1)), ((x, z), (x, z + 1)), ((x + 1, z), (x + 1, z + 1))):
        roads.add((a, b))
for run in m.get("roads", []):
    for n in range(len(run) - 1):
        at, to = list(run[n]), list(run[n + 1])
        while at != to:
            nxt = [at[0] + (to[0] > at[0]) - (to[0] < at[0]), at[1] + (to[1] > at[1]) - (to[1] < at[1])]
            roads.add((tuple(at), tuple(nxt)))
            at = nxt
for a, b in roads:
    d.line([(a[0] - x0) * S, (a[1] - z0) * S, (b[0] - x0) * S, (b[1] - z0) * S], fill="#2c2c30", width=5)
# Main roads: wider, with a yellow line down the middle.
for entry in m.get("main_roads", []):
    run = entry["run"] if isinstance(entry, dict) else entry
    points = [((p[0] - x0) * S, (p[1] - z0) * S) for p in run]
    d.line(points, fill="#2c2c30", width=9)
    d.line(points, fill="#c9b037", width=1)
sx, _, sz = m["spawn"]
px, pz = (sx / m["cell_size"] + 0.5 - x0) * S, (sz / m["cell_size"] + 0.5 - z0) * S
d.ellipse([px - 5, pz - 5, px + 5, pz + 5], fill="#ffffff", outline="#000000")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", ".test", "map.png")
img.save(out)
print("wrote", os.path.abspath(out), img.size)
