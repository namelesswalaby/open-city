"""Where the windows of the college's far buildings are in their pictures, for lighting them at night: art/data/<name>_far_lit.json, found where
the picture's alpha is 0.6, which is how the painter marked a window. (The near buildings' lists are written by their own builds.)

    python3 art/oxgate_college_windows.py

Then `python3 tools/make_painted_json.py --add` puts them all in mods/base/painted.json, which the game reads.
"""
import json
import os
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
DATA, MODELS = os.path.join(HERE, "data"), os.path.join(os.path.dirname(HERE), "mods", "base", "models")
HOUSES = ("main_hall", "classroom_wing", "library", "dorm_west", "dorm_north", "workshops", "shops")
MARK, LEAST = 153, 3                                      # alpha 0.6; a mark narrower than this many dots is an edge


def picture(name):
    """The first picture inside a model, as (width, height, rows of RGBA)."""
    b = open(os.path.join(MODELS, name + ".glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    v = j["bufferViews"][j["images"][0]["bufferView"]]
    p = b[28 + n + v.get("byteOffset", 0):][:v["byteLength"]]
    w, h, depth, kind, _, _, woven = struct.unpack(">IIBBBBB", p[16:29])
    assert (depth, kind, woven) == (8, 6, 0), name
    at, zipped = 8, b""
    while at < len(p):
        size, what = struct.unpack(">I4s", p[at:at + 8])
        zipped += p[at + 8:at + 8 + size] if what == b"IDAT" else b""
        at += 12 + size
    raw, rows, up = zlib.decompress(zipped), [], bytearray(w * 4)
    for y in range(h):
        f, row = raw[y * (w * 4 + 1)], bytearray(raw[y * (w * 4 + 1) + 1:(y + 1) * (w * 4 + 1)])
        for i in range(w * 4):
            a, c = (row[i - 4], up[i - 4]) if i > 3 else (0, 0)
            if f == 1:
                row[i] = (row[i] + a) & 255
            elif f == 2:
                row[i] = (row[i] + up[i]) & 255
            elif f == 3:
                row[i] = (row[i] + (a + up[i]) // 2) & 255
            elif f == 4:
                e = a + up[i] - c
                near = min((abs(e - a), 0, a), (abs(e - up[i]), 1, up[i]), (abs(e - c), 2, c))
                row[i] = (row[i] + near[2]) & 255
        rows.append(row)
        up = row
    return w, h, rows


def far_windows(name):
    w, h, rows = picture(name)
    left = {(x, y) for y in range(h) for x in range(w) if abs(rows[y][x * 4 + 3] - MARK) < 12}
    out = []
    while left:
        group, todo = [], [left.pop()]
        while todo:
            x, y = todo.pop()
            group.append((x, y))
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in left:
                    left.discard(q)
                    todo.append(q)
        xs, ys = [q[0] for q in group], [q[1] for q in group]
        if max(xs) - min(xs) + 1 >= LEAST and max(ys) - min(ys) + 1 >= LEAST:
            out.append([min(xs), min(ys), max(xs) + 1, max(ys) + 1])
    return [w, h], sorted(out, key=lambda r: (r[1], r[0]))


if __name__ == "__main__":
    for house in HOUSES:
        name = "oxgate_college_%s_far" % house
        size, found = far_windows(name)
        with open(os.path.join(DATA, name + "_lit.json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"models": {name: {"lit": {"image": size, "step": 1, "windows": found}}}}) + "\n")
        print("%-36s %4d windows" % (name, len(found)))
