#!/usr/bin/env python3
"""A town's engineering plan, drawn to scale from the map itself (walaby, 2026-12-14: "im not good with
sketches, thats why I started talking to you about an actual like engineering plan").

    python tools/make_town_plan.py damhead      writes art/map/plan_damhead.svg

The drawing has two layers. EXISTING is read from mods/base/maps/region.json every time: the water, the
roads, the blocks standing today, the earthworks, the spawn. PROPOSED is written below, in this file, as
data: the zones and roads the town's plan (docs/towns/<town>.md) asks for, each with a number that the
plan's text refers to. Nothing here changes the game: the map is built from tools/make_region.py, and a
proposal reaches it only after walaby signs the plan off.

x is east, z is south (as in the map); the drawing has north up, a scale bar and a 100 m grid.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# One entry a town. "box": west, north, east, south in metres (z grows to the south). "proposed": the plan's
# numbered items: {"n", "what", "kind", ...shape}. Shapes: "rect": [x0, z0, x1, z1]; "circle": [x, z, r];
# "line": [[x, z], ...]; "poly": [[x, z], ...] (a closed area). Kinds colour them: civic, retail, homes, lake, park, road, trail.
TOWNS = {
    "damhead": {
        "title": "Damhead: plan, draft 1 (not signed off)",
        "box": [6200, -6550, 8650, -4600],
        "proposed": [
            {"n": 1, "kind": "civic", "what": "Courthouse square: the county courthouse on a 100 m square, streets on all four sides",
             "rect": [7800, -5300, 7900, -5200]},
            {"n": 2, "kind": "retail", "what": "Upper Street: brick and limestone storefronts facing the square on all four sides",
             "rect": [7700, -5400, 8000, -5100], "hollow": True},
            {"n": 3, "kind": "road", "what": "Lake Road arrives at a single-lane roundabout (US roundabout guide)",
             "circle": [7950, -4850, 22]},
            {"n": 4, "kind": "homes", "what": "Lake homes with docks and boat lifts on the south shore, between the water and the dam road",
             "poly": [[6700, -5500], [7100, -5500], [7100, -5600], [7300, -5600], [7300, -5700], [7400, -5700], [7400, -5600],
                      [7300, -5500], [7100, -5400], [6700, -5400]]},
            {"n": 5, "kind": "lake", "what": "Marina, lakeside restaurant and public beach (the Promenade's block today)",
             "rect": [7400, -6150, 7650, -5900]},
            {"n": 6, "kind": "homes", "what": "New subdivision on former farmland, cul-de-sacs off one collector road",
             "rect": [8050, -5600, 8550, -5100]},
            {"n": 7, "kind": "park", "what": "Church and churchyard, the old town's edge above the water",
             "rect": [7600, -5500, 7700, -5400]},
            {"n": 8, "kind": "trail", "what": "Rail-trail for walkers and bikes, on the old car line's bed into the square",
             "line": [[7850, -4650], [7850, -5100]]},
        ],
    },
}

COLOUR = {"civic": "#8e5a9b", "retail": "#c0703a", "homes": "#d6b23a", "lake": "#2f8fb5", "park": "#4f9a4f",
          "road": "#c33b3b", "trail": "#7a7a2a"}


def main():
    name = (sys.argv[1:] or ["damhead"])[0]
    town = TOWNS[name]
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    cell = float(m["cell_size"])
    w0, n0, e0, s0 = town["box"]
    S = 0.4                                        # pixels a metre
    W, H = (e0 - w0) * S, (s0 - n0) * S
    PAD = 40
    LEG = 360                                      # the legend's width, to the right

    def xy(x, z):
        return "%.1f,%.1f" % (PAD + (x - w0) * S, PAD + (z - n0) * S)

    def X(x):
        return PAD + (x - w0) * S

    def Z(z):
        return PAD + (z - n0) * S

    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="sans-serif">' % (W + 2 * PAD + LEG, H + 2 * PAD + 30),
           '<rect width="100%" height="100%" fill="#f4f1e8"/>',
           '<clipPath id="frame"><rect x="%d" y="%d" width="%.1f" height="%.1f"/></clipPath><g clip-path="url(#frame)">' % (PAD, PAD, W, H)]
    # The 100 m grid (the map's squares).
    gx = int(w0 // cell) * cell
    while gx <= e0:
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%.1f" stroke="#e2ddcd" stroke-width="0.6"/>' % (X(gx), PAD, X(gx), PAD + H))
        gx += cell
    gz = int(n0 // cell) * cell
    while gz <= s0:
        out.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e2ddcd" stroke-width="0.6"/>' % (PAD, Z(gz), PAD + W, Z(gz)))
        gz += cell
    # EXISTING: water.
    for wat in m.get("waters", []):
        for c in wat.get("cells", []):
            x, z = c[0] * cell, c[1] * cell
            if w0 - cell <= x <= e0 and n0 - cell <= z <= s0:
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#a9cfe0"/>' % (X(x), Z(z), cell * S + 0.5, cell * S + 0.5))
    # EXISTING: blocks standing today.
    for c in m.get("cells", []):
        if isinstance(c, dict) and "at" in c:
            x, z = c["at"][0] * cell, c["at"][1] * cell
            if w0 <= x <= e0 and n0 <= z <= s0:
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#333" stroke-width="1.5" stroke-dasharray="4 2"/>' % (X(x), Z(z), cell * S, cell * S))
                out.append('<text x="%.1f" y="%.1f" font-size="9" fill="#333">%s</text>' % (X(x) + 2, Z(z) - 3, c["block"].split(":")[-1]))
    # EXISTING: earthworks (the dam, the rowing bank).
    for ew in m.get("earthworks", []):
        line = ew["levels"][0]["line"]
        if any(w0 <= p[0] <= e0 and n0 <= p[1] <= s0 for p in line):
            out.append('<polygon points="%s" fill="#b9a98a" fill-opacity="0.5" stroke="#7d6c4c"/>' % " ".join(xy(*p) for p in line))
            p = line[0]
            out.append('<text x="%.1f" y="%.1f" font-size="9" fill="#5b4c30">%s</text>' % (X(p[0]), Z(p[1]) - 4, ew["name"]))
    # EXISTING: roads.
    for way in m.get("ways", []):
        run = way.get("run") or []
        if not any(w0 <= p[0] <= e0 and n0 <= p[-1] <= s0 for p in run):
            continue
        width = 3.2 if way.get("lanes", 2) > 2 else 2.2
        out.append('<polyline points="%s" fill="none" stroke="#555" stroke-width="%.1f"/>' % (" ".join(xy(p[0], p[-1]) for p in run), width))
        mid = run[len(run) // 2]
        if w0 <= mid[0] <= e0 and n0 <= mid[-1] <= s0:
            out.append('<text x="%.1f" y="%.1f" font-size="8" fill="#444">%s</text>' % (X(mid[0]) + 3, Z(mid[-1]) - 3, way["name"]))
    # EXISTING: the spawn.
    sx, _, sz = m["spawn"]
    out.append('<circle cx="%.1f" cy="%.1f" r="5" fill="#000"/><text x="%.1f" y="%.1f" font-size="9">spawn</text>' % (X(sx), Z(sz), X(sx) + 7, Z(sz) + 3))
    # PROPOSED.
    for p in town["proposed"]:
        col = COLOUR[p["kind"]]
        if "rect" in p:
            x0, z0, x1, z1 = p["rect"]
            fill = "none" if p.get("hollow") else col
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.35" stroke="%s" stroke-width="2"/>' % (X(x0), Z(z0), (x1 - x0) * S, (z1 - z0) * S, fill, col))
            lx, lz = X(x0) + 4, Z(z0) + 14
        elif "circle" in p:
            x, z, r = p["circle"]
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="3"/>' % (X(x), Z(z), max(r * S, 6), col))
            lx, lz = X(x) + 10, Z(z) - 8
        elif "poly" in p:
            out.append('<polygon points="%s" fill="%s" fill-opacity="0.35" stroke="%s" stroke-width="2"/>' % (" ".join(xy(*q) for q in p["poly"]), col, col))
            lx, lz = X(p["poly"][0][0]) + 4, Z(p["poly"][0][1]) + 14
        else:
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3" stroke-dasharray="8 4"/>' % (" ".join(xy(*q) for q in p["line"]), col))
            lx, lz = X(p["line"][0][0]) + 6, Z(p["line"][0][1]) + 4
        out.append('<circle cx="%.1f" cy="%.1f" r="9" fill="%s"/><text x="%.1f" y="%.1f" font-size="11" fill="#fff" text-anchor="middle" font-weight="bold">%d</text>' % (lx, lz - 4, col, lx, lz, p["n"]))
    out.append('</g>')
    # Frame, north arrow, scale bar, title, legend.
    out.append('<rect x="%d" y="%d" width="%.1f" height="%.1f" fill="none" stroke="#222"/>' % (PAD, PAD, W, H))
    out.append('<text x="%d" y="24" font-size="16" font-weight="bold">%s</text>' % (PAD, town["title"]))
    out.append('<text x="%.1f" y="%d" font-size="12" text-anchor="middle">N ↑</text>' % (PAD + W - 20, PAD + 18))
    bar = 500
    out.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="3"/><text x="%d" y="%.1f" font-size="10">%d m</text>' % (PAD, PAD + H + 18, PAD + bar * S, PAD + H + 18, PAD, PAD + H + 30, bar))
    lx = PAD + W + 20
    out.append('<text x="%.1f" y="%d" font-size="13" font-weight="bold">Proposed (numbered in docs/towns/%s.md)</text>' % (lx, PAD + 4, name))
    yy = PAD + 26
    for p in town["proposed"]:
        out.append('<circle cx="%.1f" cy="%d" r="8" fill="%s"/><text x="%.1f" y="%d" font-size="10" fill="#fff" text-anchor="middle" font-weight="bold">%d</text>' % (lx + 8, yy - 4, COLOUR[p["kind"]], lx + 8, yy, p["n"]))
        words, row = p["what"].split(), ""
        for wd in words:
            if len(row) + len(wd) > 48:
                out.append('<text x="%.1f" y="%d" font-size="10">%s</text>' % (lx + 22, yy, row))
                yy += 13
                row = ""
            row += wd + " "
        out.append('<text x="%.1f" y="%d" font-size="10">%s</text>' % (lx + 22, yy, row))
        yy += 22
    yy += 10
    out.append('<text x="%.1f" y="%d" font-size="13" font-weight="bold">Existing (from region.json)</text>' % (lx, yy))
    for txt, sw in [("road (grey)", '<line x1="0" y1="0" x2="18" y2="0" stroke="#555" stroke-width="2.5"/>'),
                    ("block standing today (dashed)", '<rect x="0" y="-6" width="18" height="10" fill="none" stroke="#333" stroke-dasharray="4 2"/>'),
                    ("reservoir, 100 m squares", '<rect x="0" y="-6" width="18" height="10" fill="#a9cfe0"/>'),
                    ("earthwork (dam, rowing bank)", '<rect x="0" y="-6" width="18" height="10" fill="#b9a98a"/>')]:
        yy += 18
        out.append('<g transform="translate(%.1f,%d)">%s</g><text x="%.1f" y="%d" font-size="10">%s</text>' % (lx, yy, sw, lx + 26, yy + 3, txt))
    out.append("</svg>")
    path = os.path.join(ROOT, "art", "map", "plan_%s.svg" % name)
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print("PLAN: wrote %s (%d proposed items)" % (os.path.relpath(path, ROOT), len(town["proposed"])))


if __name__ == "__main__":
    main()
