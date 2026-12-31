#!/usr/bin/env python3
"""The squares of the region that are built on, as approved (NAM-90). Open country may only be lost on purpose.

    python3 tools/built_squares.py                        the map against the record: BUILT_SQUARES: PASS or FAIL
    python3 tools/built_squares.py --approve "NAM-90: why"  takes the map as it is now into the record, with the reason

The record is tools/built_squares.json: the map's extent, every built square as rows of [j, first i, last i], and a line
for each approved change. A job that builds on open squares, or gives some back, runs --approve and commits the record
with its map, so the change can be read beside its reason. The game's `land` check compares the squares the game itself
finds open with it (tools/land_compare.py), and `--land --land-break=lots` builds on 150 wood squares and must FAIL.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RECORD = os.path.join(HERE, "built_squares.json")
MAP = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")


def open_in(m):
    """The open squares of a map file, as core/square.gd's is_open_country has them."""
    a, b, c, d = m["extent"]
    listed = {tuple(e["at"]) for e in m.get("cells", [])}
    grid = m.get("grid", {})
    i0, j0 = grid.get("origin", [0, 0])
    for j, row in enumerate(grid.get("rows", [])):
        listed |= {(i0 + i, j0 + j) for i, ch in enumerate(row) if ch in m.get("legend", {})}
    return {(i, j) for j in range(b, d + 1) for i in range(a, c + 1)} - listed


def record():
    with open(RECORD, encoding="utf-8") as f:
        r = json.load(f)
    return r, {(i, j) for j, first, last in r["built"] for i in range(first, last + 1)}


def compare(is_open):
    """(open squares lost with no approval, squares of the record that are open again)"""
    r, built = record()
    a, b, c, d = r["extent"]
    lost = [(i, j) for j in range(b, d + 1) for i in range(a, c + 1) if (i, j) not in built and (i, j) not in is_open]
    return lost, sorted(built & is_open)


def said(lost, back):
    if not lost and not back:
        return "every built square is an approved one"
    return "%d open squares lost with no approved change%s; %d approved squares open again%s (tools/built_squares.py --approve)" % (
        len(lost), " (first %s)" % lost[:3] if lost else "", len(back), " (first %s)" % back[:3] if back else "")


def approve(m, why):
    is_open = open_in(m)
    a, b, c, d = m["extent"]
    changes, old = [], set()
    if os.path.exists(RECORD):
        r, old = record()
        changes = r["changes"]
    rows, now = [], set()
    for j in range(b, d + 1):
        for i in range(a, c + 1):
            if (i, j) in is_open:
                continue
            now.add((i, j))
            if rows and rows[-1][0] == j and rows[-1][2] == i - 1:
                rows[-1][2] = i
            else:
                rows.append([j, i, i])
    changes.append({"why": why, "built": len(now - old), "opened": len(old - now), "in_all": len(now)})
    with open(RECORD, "w", encoding="utf-8", newline="\n") as f:
        f.write('{\n"_about": "Written by tools/built_squares.py --approve; do not edit by hand. built: [j, first i, last i].",\n"extent": %s,\n"changes": [\n%s\n],\n"built": [\n%s\n]\n}\n' % (
            json.dumps(m["extent"]), ",\n".join(json.dumps(x, ensure_ascii=False) for x in changes), ",\n".join(json.dumps(x) for x in rows)))
    print("BUILT_SQUARES: %d built, %d opened, %d in all: %s" % (len(now - old), len(old - now), len(now), why))


if __name__ == "__main__":
    with open(MAP, encoding="utf-8") as f:
        the_map = json.load(f)
    if "--approve" in sys.argv:
        reason = " ".join(sys.argv[sys.argv.index("--approve") + 1:]).strip()
        if not reason:
            sys.exit("BUILT_SQUARES: say why: --approve \"NAM-90: why\"")
        approve(the_map, reason)
    else:
        lost, back = compare(open_in(the_map))
        print("BUILT_SQUARES: " + said(lost, back))
        print("BUILT_SQUARES: %s" % ("FAIL" if lost or back else "PASS"))
        sys.exit(1 if lost or back else 0)
