"""What a house has round it, for the block generators (make_blocks.py, make_districts.py):
a low wall or a hedge along a boundary, a washing line, a table and chairs.

Each function returns (buildings, things): plain boxes for the block's "buildings" and
props for its "entities". Nothing here draws dice of its own; the caller passes its own
random.Random, so adding a garden does not change what the rest of the block gets.
"""

BRICK = ["#9a7a66", "#8c6f5c", "#a89a88", "#b0a898"]
HEDGE = "#3f6b3a"
SHEETS = ["#e4e0d2", "#c9d6e2", "#d8b8b0", "#b9c9a8", "#d9cf9a", "#8fa6c2"]


def box(name, x, z, w, h, d, color, y=0.0):
    out = {"id": name, "pos": [round(x, 2), y, round(z, 2)], "size": [round(w, 2), h, round(d, 2)], "color": color,
           "windows": False, "detail": False, "pad": False}
    if y > 0:
        out["footing"] = False
    return out


def boundary(name, x0, z0, x1, z1, rng, kind=None, gap=None):
    """A low brick wall or a clipped hedge from (x0, z0) to (x1, z1), which must run along x
    or along z. `gap` = (from, to) along its length leaves a way through (a garden path).
    kind: "wall" or "hedge"; left out, the dice choose. Returns (buildings, [])."""
    kind = kind or ("wall" if rng.random() < 0.55 else "hedge")
    along_x = abs(x1 - x0) >= abs(z1 - z0)
    a, b = sorted((x0, x1) if along_x else (z0, z1))
    runs = [(a, b)] if not gap else [(a, min(gap)), (max(gap), b)]
    color = rng.choice(BRICK) if kind == "wall" else HEDGE
    high, thick = (0.6, 0.3) if kind == "wall" else (0.9, 0.6)
    out = []
    for n, (p, q) in enumerate(runs):
        if q - p < 0.5:
            continue
        mid, length = (p + q) / 2, q - p
        out.append(box("%s_%d" % (name, n), mid if along_x else x0, z0 if along_x else mid,
                       length if along_x else thick, high, thick if along_x else length, color))
    return out, []


def washing_line(name, x, z, length, along_x, rng):
    """Two posts, a line between them and two or three things hung out. (x, z) is its middle."""
    out = []
    for n, s in enumerate((-1, 1)):
        px, pz = (x + s * length / 2, z) if along_x else (x, z + s * length / 2)
        out.append(box("%s_post%d" % (name, n), px, pz, 0.1, 1.9, 0.1, "#8a8478"))
    out.append(box("%s_line" % name, x, z, length if along_x else 0.03, 0.03, 0.03 if along_x else length, "#d8d8d0", y=1.82))
    hung = rng.choice([2, 3])
    for n in range(hung):
        at = (n + 0.5) / hung * (length - 0.6) - (length - 0.6) / 2
        wide, drop = round(rng.uniform(0.7, 1.1), 1), round(rng.uniform(0.7, 1.2), 1)
        out.append(box("%s_sheet%d" % (name, n), x + at if along_x else x, z if along_x else z + at,
                       wide if along_x else 0.03, drop, 0.03 if along_x else wide, rng.choice(SHEETS), y=round(1.8 - drop, 2)))
    return out, []


def table_and_chairs(x, z, along_x, rng):
    """A table with a chair at each end, and sometimes one knocked over."""
    turn = 0 if along_x else 90
    things = [{"id": "base:table", "pos": [round(x, 2), 0.38, round(z, 2)], "yaw": turn}]
    for s in (-1, 1):
        cx, cz = (x + s * 1.15, z) if along_x else (x, z + s * 1.15)
        things.append({"id": "base:chair", "pos": [round(cx, 2), 0.45, round(cz, 2)], "yaw": turn + (90 if s > 0 else -90) + rng.choice([-15, 0, 0, 20])})
    return [], things
