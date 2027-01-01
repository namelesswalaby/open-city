"""Checks a planned town on a map (DEVLOG, Windows 84, Part 3 and Part 5, item 1): for any town
in tools/make_region.py's TOWN_PLANS.

    python tools/check_town.py [--map=mods/base/maps/region.json] [--town=quarry_town]
    python tools/check_town.py --selftest      (each verdict on made maps: passes when it should, fails when it should)

  T1 every square of the plan holds its planned block (the map's "cells") and the town's letter
     (the map's "districts", its legend naming the plan's district). Red until the town's blocks
     are made (Windows 84, Part 5, items 3 to 8).
  T2 no way's strip crosses a town square's lot: the strip is the way's lanes and median and its
     look's shoulder, kerb and pavement each side (core/ways.gd, outside()); the lot is the square
     less 13 m each side (a block's ground reaches 37 m from its middle: the terrace's paint, a
     street's half and its pavement beyond it). The road to the town meets it at a street's end.
  T3 the town's two streets (<town>_street_ew and _ns) are the plan's kind ("main_street": the
     district's look reaches them; `country` never takes one).

Ends with TOWN: PASS or TOWN: FAIL (n of 3). Exit code 0 on PASS, 1 on FAIL.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_region  # noqa: E402  (TOWN_PLANS, plan_squares)

MAP = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
LOOKS = os.path.join(HERE, "..", "mods", "base", "ways", "ways_look.json")
LANE = 3.5          # core/ways.gd LANE
VERGE = 1.0         # core/ways.gd VERGE: a kind with no look
LOT = 37.0          # a lot reaches this far from its square's middle
STEP = 1.0          # metres between the places a strip is tried at


def half_width(way, looks):
    look = looks.get(way.get("kind", ""), {})
    out = float(way.get("shoulder", look.get("shoulder", VERGE)))
    if isinstance(look.get("kerb"), dict):
        out += float(look["kerb"].get("width", 0.3)) + float(look["kerb"].get("pavement", 0.0))
    return (max(1, int(way.get("lanes", 2))) * float(way.get("lane_width", LANE)) + max(0.0, float(way.get("median", 0.0)))) / 2.0 + out


def to_box(p, box):
    """Distance from a point to a box (x0, z0, x1, z1); 0 inside."""
    dx = max(box[0] - p[0], 0.0, p[0] - box[2])
    dz = max(box[1] - p[1], 0.0, p[1] - box[3])
    return math.hypot(dx, dz)


def check(m, town, looks):
    plan = make_region.TOWN_PLANS[town]
    cell = float(m.get("cell_size", 100))
    squares = make_region.plan_squares(plan)
    verdicts = []

    # T1: a block and the letter on every square
    cells = {tuple(c.get("at", [0, 0])): c.get("block", "") for c in m.get("cells", [])}
    d = m.get("districts", {}) or {}
    legend, o, rows = d.get("legend", {}), d.get("origin", [0, 0]), d.get("rows", [])
    def letter(k):
        j, i = k[1] - int(o[1]), k[0] - int(o[0])
        return rows[j][i] if 0 <= j < len(rows) and 0 <= i < len(str(rows[j])) else "."
    no_block = [k for k in squares if cells.get(k, "") != plan["blocks"].get("%d,%d" % k, "?")]
    no_letter = [k for k in squares if legend.get(letter(k)) != plan["district"]]
    ok = not no_block and not no_letter
    verdicts.append(("T1 blocks and letters", ok, "%d squares; %d without their planned block%s; %d without the letter of %s%s" % (
        len(squares), len(no_block), (" (%s)" % ", ".join("[%d, %d]" % k for k in no_block[:16])) if no_block else "",
        len(no_letter), plan["district"], (" (%s)" % ", ".join("[%d, %d]" % k for k in no_letter[:16])) if no_letter else "")))

    # T2: no way's strip over a lot
    lots = {k: (k[0] * cell - LOT, k[1] * cell - LOT, k[0] * cell + LOT, k[1] * cell + LOT) for k in squares}
    near = (min(b[0] for b in lots.values()) - 60, min(b[1] for b in lots.values()) - 60,
            max(b[2] for b in lots.values()) + 60, max(b[3] for b in lots.values()) + 60)
    crossed, worst = {}, {}
    tried = 0
    for w in m.get("ways", []):
        half = half_width(w, looks)
        run = w.get("run", [])
        for n in range(len(run) - 1):
            a, b = run[n], run[n + 1]
            if max(a[0], b[0]) < near[0] or min(a[0], b[0]) > near[2] or max(a[1], b[1]) < near[1] or min(a[1], b[1]) > near[3]:
                continue
            steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / STEP))
            for s in range(steps + 1):
                p = (a[0] + (b[0] - a[0]) * s / steps, a[1] + (b[1] - a[1]) * s / steps)
                tried += 1
                for k, box in lots.items():
                    into = half - to_box(p, box)
                    if into > 0.0:
                        crossed.setdefault(w["name"], set()).add(k)
                        worst[w["name"]] = max(worst.get(w["name"], 0.0), into)
    ok = not crossed and tried > 0
    verdicts.append(("T2 no way over a lot", ok, "%d places along ways near the town tried; %s" % (tried, "; ".join(
        "%s over %s (%.1f m into a lot)" % (n, ", ".join("[%d, %d]" % k for k in sorted(ks)), worst[n]) for n, ks in sorted(crossed.items())) or "none over a lot")))

    # T3: the streets' kind
    want = plan.get("arms", "main_street")
    streets = [w for w in m.get("ways", []) if w.get("name") in ("%s_street_ew" % town, "%s_street_ns" % town)]
    wrong = [(w["name"], w.get("kind")) for w in streets if w.get("kind") != want]
    ok = len(streets) == 2 and not wrong
    verdicts.append(("T3 the streets' kind", ok, "%d of 2 streets found; %s" % (len(streets), "; ".join("%s is %s, not %s" % (n, k, want) for n, k in wrong) or "both %s" % want)))
    return verdicts


def report(verdicts, town, where):
    print("TOWN %s on %s" % (make_region.TOWN_PLANS[town]["name"], where))
    for name, ok, text in verdicts:
        print("TOWN %s: %s. %s" % (name, "ok" if ok else "FAILED", text))
    bad = sum(1 for v in verdicts if not v[1])
    print("TOWN: PASS" if not bad else "TOWN: FAIL (%d of %d)" % (bad, len(verdicts)))
    return bad


def selftest(looks):
    """Each verdict on a made map: one where it must pass, one where it must fail."""
    town = "quarry_town"
    plan = make_region.TOWN_PLANS[town]
    squares = make_region.plan_squares(plan)
    i0, j0 = min(k[0] for k in squares), min(k[1] for k in squares)
    i1, j1 = max(k[0] for k in squares), max(k[1] for k in squares)
    cx, cz = (i0 + i1) * 50.0, (j0 + j1) * 50.0     # the corner between the middle four squares
    good = {
        "cell_size": 100,
        "cells": [{"at": list(k), "block": plan["blocks"]["%d,%d" % k]} for k in squares],
        "districts": {"origin": [i0, j0], "legend": {"q": plan["district"]}, "rows": ["q" * (i1 - i0 + 1)] * (j1 - j0 + 1)},
        "ways": [
            {"name": "%s_street_ew" % town, "kind": "main_street", "lanes": 2, "run": [[cx - 200, cz], [cx + 200, cz]]},
            {"name": "%s_street_ns" % town, "kind": "main_street", "lanes": 2, "run": [[cx, cz - 200], [cx, cz + 200]]},
            {"name": "%s_link" % town, "kind": "country", "lanes": 2, "run": [[cx - 200, cz], [cx - 800, cz - 700]]},
        ],
    }
    cases = []
    cases.append(("all good", good, [True, True, True]))
    m = json.loads(json.dumps(good)); m["cells"] = m["cells"][1:]
    cases.append(("a square with no block", m, [False, True, True]))
    m = json.loads(json.dumps(good)); m["districts"]["rows"][0] = "." + m["districts"]["rows"][0][1:]
    cases.append(("a square with no letter", m, [False, True, True]))
    m = json.loads(json.dumps(good)); m["ways"][2]["run"] = [[cx, cz], [cx - 800, cz - 700]]
    cases.append(("the link from the cross, across two squares (today's)", m, [True, False, True]))
    m = json.loads(json.dumps(good)); m["ways"][0]["kind"] = "country"
    cases.append(("a street of kind country", m, [True, True, False]))
    m = json.loads(json.dumps(good)); m["ways"][1]["run"] = [[cx + 3, cz - 200], [cx + 3, cz + 200]]
    cases.append(("a street 3 m off its line, its pavement 1 m over a lot (11 m half, 13 m to the lot)", m, [True, False, True]))
    bad = 0
    for name, mm, want in cases:
        got = [v[1] for v in check(mm, town, looks)]
        same = got == want
        bad += 0 if same else 1
        print("TOWN selftest %s: %s (wanted %s, got %s)" % (name, "ok" if same else "WRONG", want, got))
    print("TOWN_SELFTEST: PASS" if not bad else "TOWN_SELFTEST: FAIL (%d of %d)" % (bad, len(cases)))
    return bad


def main():
    args = sys.argv[1:]
    path = MAP
    town = "quarry_town"
    for a in args:
        if a.startswith("--map="):
            path = a.split("=", 1)[1]
        elif a.startswith("--town="):
            town = a.split("=", 1)[1]
    looks = json.load(open(LOOKS, encoding="utf-8"))
    if "--selftest" in args:
        sys.exit(1 if selftest(looks) else 0)
    if town not in make_region.TOWN_PLANS:
        print("TOWN: FAIL (no plan for %s in tools/make_region.py TOWN_PLANS)" % town)
        sys.exit(1)
    m = json.load(open(path, encoding="utf-8"))
    sys.exit(1 if report(check(m, town, looks), town, os.path.relpath(path, os.path.join(HERE, "..")).replace("\\", "/")) else 0)


if __name__ == "__main__":
    main()
