#!/usr/bin/env python3
"""Run from the repository root. List the squares inside the Collar and draw the map."""
from collections import Counter
import json
from math import floor, hypot
from pathlib import Path
import sys
from xml.sax.saxutils import escape

from built_squares import open_in

COLORS = {
    "built": "#967058", "road": "#454d59", "rail": "#a04742",
    "water": "#438cbc", "park": "#4a8653", "kept": "#9376b3",
    "EMPTY": "#f7df9b",
}
PARKS = {"park", "circle_green", "village_green", "ditch_walk", "sports_ground"}
SIDES = ((0, -1), (1, 0), (0, 1), (-1, 0))


def inside(x, z, ring):
    """Count crossings of a ray due east. A vertex belongs to one crossing."""
    odd = False
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        if (b > z) != (d > z) and x < a + (z - b) * (c - a) / (d - b):
            odd = not odd
    return odd


def picture(grid, legend):
    x, z = grid["origin"]
    return {(x+i, z+j): legend[ch].split(":")[-1]
            for j, row in enumerate(grid["rows"]) for i, ch in enumerate(row)
            if ch in legend}


def segments(way):
    run = way["run"]
    if way.get("closed"):
        run = run + run[:1]
    for n, (a, b) in enumerate(zip(run, run[1:])):
        if any(kind == "under" and start <= n < end
               for kind, start, end in way.get("lie", [])):
            continue
        yield a[:2], b[:2]


def length_in(a, b, center, half):
    """Clip the segment to the square, one axis at a time."""
    start, end = 0., 1.
    for p, q, mid in zip(a, b, center):
        if p == q:
            if abs(p-mid) >= half:
                return 0
            continue
        lo, hi = sorted(((mid-half-p)/(q-p), (mid+half-p)/(q-p)))
        start, end = max(start, lo), min(end, hi)
    return max(0, end-start) * hypot(b[0]-a[0], b[1]-a[1])


def crossings(ways, centers, size):
    """Count half a square of centerline on one way, even across several bends."""
    hits = {}
    for way in ways:
        lengths = Counter()
        for a, b in segments(way):
            columns, rows = [range(floor(min(u,v)/size+.5), floor(max(u,v)/size+.5)+1)
                             for u, v in zip(a, b)]
            for i in columns:
                for j in rows:
                    key = i, j
                    if key in centers:
                        lengths[key] += length_in(a, b, centers[key], size/2)
        for key, length in lengths.items():
            if length >= size/2:
                hits[key] = way["name"]
    return hits


def water_at(m, centers):
    wet = {tuple(k): lake["name"] for lake in m["waters"] for k in lake["cells"]}
    heights = m["heights"]
    x, z = heights["origin"]
    rows = heights["rows"]
    # The ground at the middle is the average of its four corner heights.
    for i, j in centers:
        corners = [rows[j-z+v][i-x+u] for u in (0, 1) for v in (0, 1)]
        if sum(corners) < 4*m["water_level"]:
            wet[i, j] = "low ground"
    for river in m["rivers"]:
        radius = river["width"]/2
        for (a,b), (c,d) in segments(river):
            dx, dz = c-a, d-b
            if not (dx or dz):
                continue
            for key, (x, z) in centers.items():
                t = max(0, min(1, ((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
                if hypot(x-a-t*dx, z-b-t*dz) <= radius:
                    wet[key] = river["name"]
    return wet


def survey(m, layout):
    size = m["cell_size"]
    ring = next(w for w in m["ways"] if w["name"] == "ring")
    if not ring["closed"]:
        raise ValueError("The ring must be closed")
    outline = [p[:2] for p in ring["run"]]
    country = open_in(m)
    blocks = picture(m["grid"], m["legend"])
    blocks.update({tuple(e["at"]): e["block"].split(":")[-1] for e in m["cells"]})
    centers = {(i,j): (i*size,j*size) for i,j in country | blocks.keys()
               if inside(i*size, j*size, outline)}
    sites = layout["fringe"] + layout["places"] + [dict(layout["airport"], name="airport")]
    kept = {tuple(floor(v/size+.5) for v in site["at"]): site["name"]
            for site in sites if "at" in site}
    roads = crossings(m["ways"], centers, size)
    rails = crossings(m["lines"], centers, size)
    water = water_at(m, centers)
    cells = {}
    for key in centers:
        if key not in country:
            block = blocks[key]
            cells[key] = ("park" if block in PARKS else "built", block)
        elif key in water:
            cells[key] = "water", water[key]
        elif key in kept:
            cells[key] = "kept", kept[key]
        elif key in rails:
            cells[key] = "rail", rails[key]
        elif key in roads:
            cells[key] = "road", roads[key]
        else:
            cells[key] = "EMPTY", ""
    return cells, outline


def patches(cells):
    left = {key for key, (kind, _) in cells.items() if kind == "EMPTY"}
    groups = []
    while left:
        start = min(left, key=lambda k: (k[1], k[0]))
        left.remove(start)
        group = {start}
        todo = [start]
        while todo:
            i, j = todo.pop()
            for dx, dz in SIDES:
                neighbor = i+dx, j+dz
                if neighbor in left:
                    left.remove(neighbor)
                    group.add(neighbor)
                    todo.append(neighbor)
        groups.append(group)
    return sorted(groups, key=len, reverse=True)


def label_at(group):
    """Find room for the number away from the edge of the patch."""
    x = sum(i for i,j in group)/len(group)
    z = sum(j for i,j in group)/len(group)
    inner = group
    while True:
        next_layer = {(i,j) for i,j in inner
                      if all((i+dx,j+dz) in inner for dx,dz in SIDES)}
        if not next_layer:
            return min(inner, key=lambda k: (hypot(k[0]-x,k[1]-z), k))
        inner = next_layer


def draw(cells, outline, groups, size):
    scale = 21
    left = min(i for i,j in cells)
    top = min(j for i,j in cells)
    width = (max(i for i,j in cells)-left+3)*scale
    height = (max(j for i,j in cells)-top+3)*scale
    def point(i,j):
        return (i-left+1.5)*scale, (j-top+1.5)*scale

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height+115}">',
           '<title>Port Accord inside the Collar</title>',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g font-family="sans-serif" fill="#20252a">',
           '<text x="20" y="31" font-size="23" font-weight="bold">Port Accord inside the Collar</text>',
           f'<text x="{width-25}" y="31" text-anchor="end" font-size="17">North ↑</text>',
           '<g transform="translate(0 45)">']
    numbers = {k:n for n, g in enumerate(groups, 1) for k in g}
    for (i,j), (kind, detail) in sorted(cells.items()):
        x, y = point(i,j)
        note = detail or f"patch {numbers[i,j]}"
        out.append(f'<rect x="{x-scale/2}" y="{y-scale/2}" width="{scale}" height="{scale}" '
                   f'fill="{COLORS[kind]}" stroke="white" stroke-width=".6">'
                   f'<title>{i}, {j} {kind} {escape(note)}</title></rect>')
    points = " ".join("%.2f,%.2f" % point(x/size,z/size) for x,z in outline)
    out.append(f'<polygon points="{points}" stroke="#222" stroke-width="2" fill="none"/>')
    out.append('<g font-weight="bold" text-anchor="middle">')
    for n, group in enumerate(groups, 1):
        x,y = point(*label_at(group))
        font = 19 if n <= 10 else 12
        out.append(f'<text x="{x}" y="{y+font*.35}" font-size="{font}" stroke="white" '
                   f'stroke-width="2" paint-order="stroke">{n}</text>')
    out.extend(['</g>', '</g>'])
    counts = Counter(kind for kind, detail in cells.values())
    for n, (kind,color) in enumerate(COLORS.items()):
        x = 20+n*(width-40)/len(COLORS)
        out.append(f'<rect x="{x}" y="{height+49}" width="18" height="18" fill="{color}"/>')
        out.append(f'<text x="{x+24}" y="{height+64}" font-size="16">{kind} {counts[kind]}</text>')
    out.append(f'<text x="20" y="{height+95}" font-size="16">One square is about {size*3.28084:.0f} feet wide. '
               f'Patch 1 is the largest. The black line follows the ring road.</text>')
    return "\n".join(out + ["</g>", "</svg>", ""])


def main():
    m = json.loads(Path("mods/base/maps/region.json").read_text(encoding="utf-8"))
    layout = json.loads(Path("art/map/layout.json").read_text(encoding="utf-8"))
    cells, outline = survey(m, layout)
    groups = patches(cells)
    counts = Counter(kind for kind, detail in cells.values())
    empty = {k for k, (kind, _) in cells.items() if kind == "EMPTY"}
    if (set().union(*groups) != empty or sum(map(len, groups)) != len(empty)
            or sum(counts[kind] for kind in COLORS) != len(cells)):
        sys.exit("EMPTY_SQUARES: FAIL")
    numbers = {k:n for n, group in enumerate(groups, 1) for k in group}
    print("i j kind patch detail")
    for (i,j), (kind, detail) in sorted(cells.items(), key=lambda item: item[0][::-1]):
        print(i, j, kind, numbers.get((i,j), "-"), detail or "-")
    for kind in COLORS:
        print(kind, counts[kind])
    print("Total", len(cells), "empty share", f"{counts['EMPTY']/len(cells):.2%}")
    print("Patches", len(groups), "sizes", *(len(group) for group in groups))
    Path("docs/empty_squares.svg").write_text(draw(cells, outline, groups, m["cell_size"]), encoding="utf-8")
    print("EMPTY_SQUARES: PASS")


if __name__ == "__main__":
    main()
