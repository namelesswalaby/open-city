"""Can a player walk from one place in a model to another, on its solid shape, without jumping or climbing? (Windows WNUM,
Codex's review of Iteration 964: South-east School's stage was 0.60 m above the commons with no step, and a walker steps 0.50.)

Every 5 cm over the part of the model named, looking down: a standing place is the top of a solid face that looks up with no
solid over it for 1.7 m. Two places in cells side by side join. The way found is the one whose highest single rise is
least (rises up to 2 m are followed, to say how far short a way falls); it passes when that rise is no more than the
walker's step, step.height in mods/base/movement/on_foot.json.
The player's width is not counted: a way 5 cm wide is a way here.

    python tools/reach_up.py [name]           each way named in WAYS: PASS or FAIL with its highest rise, then REACH_UP: PASS or FAIL
    python tools/reach_up.py --break=step     the walker's step taken to 0.15 m: the school's stage must FAIL
"""
import heapq
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drawn_steps as ds  # noqa: E402

CELL, HEAD = ds.CELL, ds.HEAD
STEP = json.load(open(os.path.join(ds.ROOT, "mods", "base", "movement", "on_foot.json")))["step"]["height"]
if ds.BREAK == "step":
    STEP = 0.15
# model: [(what, box x0 x1 z0 z1 to look in, from (x, y, z), to (x, y, z))]
WAYS = {
    "oxgate_southeast_school": [
        ("the commons floor onto its stage", (-23.3, -2.2, -13.4, -2.0), (-12.75, 0.04, -6.0), (-12.75, 0.64, -11.4)),
    ],
}


def places(name, box):
    """{cell: [heights a player can stand at]} inside box."""
    drawn, solid = ds.triangles(name)
    x0, x1, z0, z1 = box
    nx, nz = int((x1 - x0) / CELL) + 1, int((z1 - z0) / CELL) + 1
    keep = (solid[:, :, 0].max(1) >= x0) & (solid[:, :, 0].min(1) <= x1) & (solid[:, :, 2].max(1) >= z0) & (solid[:, :, 2].min(1) <= z1)
    s = ds.hits(solid[keep], x0, z0, nx, nz, 1e9)
    out = {}
    for c, hs in s.items():
        for y, face in hs:
            if face < 0:
                continue
            if any(f < 0 and y - 0.02 <= yy <= y + HEAD for yy, f in hs):
                continue
            if any(f > 0 and y + 0.02 < yy <= y + HEAD for yy, f in hs):
                continue
            out.setdefault(c, []).append(y)
    return out, x0, z0


def way(name, box, a, b):
    """The least highest rise from a to b, or None when there is no way at all."""
    at, x0, z0 = places(name, box)

    def cell(p):
        return int((p[0] - x0) / CELL), int((p[2] - z0) / CELL)

    def nearest(p):
        c = cell(p)
        ys = at.get(c, [])
        return (c, min(ys, key=lambda y: abs(y - p[1]))) if ys and min(abs(y - p[1]) for y in ys) < 0.1 else None
    start, goal = nearest(a), nearest(b)
    if not start or not goal:
        return None, "no place to stand at %s" % ((a,) if not start else (b,))
    best = {start: 0.0}
    todo = [(0.0, start)]
    while todo:
        rise, (c, y) = heapq.heappop(todo)
        if (c, y) == goal:
            return rise, ""
        if rise > best.get((c, y), 1e9):
            continue
        i, j = c
        for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            for yy in at.get(q, []):
                up = yy - y
                if up > 2.0 or up < -2.0:
                    continue
                r = max(rise, up)
                if r < best.get((q, yy), 1e9):
                    best[(q, yy)] = r
                    heapq.heappush(todo, (r, (q, yy)))
    return None, "no way at all"


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(WAYS)
    bad = 0
    for name in names:
        for what, box, a, b in WAYS[name]:
            rise, why = way(name, box, a, b)
            ok = rise is not None and rise <= STEP
            bad += not ok
            print("%s, %s: %s, %s" % (name, what, "PASS" if ok else "FAIL", why or "highest rise on the best way %.2f m, the walker steps %.2f" % (rise, STEP)))
    print("REACH_UP: %s" % ("FAIL" if bad else "PASS"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
