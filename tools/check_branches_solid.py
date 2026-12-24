#!/usr/bin/env python3
"""Check: the Branches' not-solid places, by group (docs/known/branches_solid.md).

    python3 tools/check_branches_solid.py LOG [LOG ...]

Each LOG is a run of the whole-map floor check over one Branches block:
    godot --headless --path . -- --host --landsolid --landsolid-all --landsolid-block=base:branches_e4 --map=base:region
(for branches_e4, branches_w4, branches_south, branches_e2, branches_w2). The `LAND_SOLID bad:` lines
are sorted by the drawn mesh into the three groups, one line each, and the check ends BRANCHES_SOLID: PASS
only when no place is left in any of them:
  terraces   the stone courses on the downstream terraces' risers (TerracesE, TerracesW): drawn with no solid
  gallery    the gallery ring's slabs have no solid of their own (GalleryRing)
  furniture  furniture and the lift cores' tops (EstateFurniture, FamilyFurniture, TwinCores)
A place in none of them is its own line ("other"), and fails too. A log with no LAND_SOLID verdict is no PASS.
"""
import re
import sys

GROUPS = [("terraces", ("TerracesE", "TerracesW")),
          ("gallery", ("GalleryRing",)),
          ("furniture", ("EstateFurniture", "FamilyFurniture", "TwinCores"))]
BAD = re.compile(r"LAND_SOLID bad: (\S+) at square .*?: ([\d.]+) m2 .*?middle \(([-\d.]+), ([-\d.]+)\) at y ([-\d.]+), drawn by (\S+),")


def main(paths):
    found = {g: [] for g, _ in GROUPS}
    found["other"] = []
    verdicts = 0
    for p in paths:
        for line in open(p, errors="replace"):
            if re.match(r"LAND_SOLID: (PASS|FAIL)", line):
                verdicts += 1
            m = BAD.search(line)
            if not m:
                continue
            block, m2, x, z, y, mesh = m.groups()
            if not block.startswith("base:branches_"):
                continue
            g = next((g for g, names in GROUPS if any(n in mesh for n in names)), "other")
            found[g].append((block[5:], float(m2), float(x), float(z), float(y)))
    for g in [g for g, _ in GROUPS] + ["other"]:
        pl = found[g]
        where = "; ".join("%s (%.0f, %.0f) y %.1f" % (b, x, z, y) for b, _, x, z, y in pl[:30])
        print("BRANCHES_SOLID %s: %d places, %.0f m2 not solid%s" % (g, len(pl), sum(a for _, a, *_ in pl), (": " + where) if pl else ""))
    left = sum(len(v) for v in found.values())
    if not verdicts:
        print("BRANCHES_SOLID: FAIL (no LAND_SOLID verdict in the logs)")
        return 1
    print("BRANCHES_SOLID: %s" % ("PASS" if not left else "FAIL (%d places)" % left))
    return 0 if not left else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
