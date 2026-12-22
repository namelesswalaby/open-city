#!/usr/bin/env python3
"""Oxgate's highway from Elm Street to Court Street, as the map holds it (docs/towns/oxgate_slice.md, piece A).

    python tools/check_oxgate_strip_road.py [--break=gap|narrow|raised|dark|low|sign|name|shift|double|slab|pad|forecourt|built|river|river_near|pond|cafe|twice|swap]

Reads mods/base/maps/region.json, mods/base/ways/ways_look.json and the pads' block scenes; changes nothing. The road
must be the one item 787 proved (tools/highway_strip_look.gd), through the middle of all four crossings, joined to the
country road at both ends, with no other road laid along it, on the land all the way, with signals at Main Street on mast
arms. All six pads that front it must be there, with no building or sign on its verge or walk and their buildings no
nearer than the drawing puts them, and it keeps off the water. Each --break= spoils one of these in memory and must FAIL.
The forecourts and the river were item 776's checks (tools/region_oxgate_strip.py, whose raised median is retired).
Ends with OXGATE_STRIP_ROAD: PASS or FAIL. It cannot say how the road looks or drives: that takes the game.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_oxgate_crossroads as M                          # noqa: E402  (what is drawn on each pad, and where)
import region_oxgate_strip as R                             # noqa: E402  (the drawing's forecourts, and segment distances)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
X, ELM, UNIVERSITY, MAIN, COURT = -6450.0, 7750.0, 7850.0, 7950.0, 8050.0
PADS = {M.block_name(row, side): (tuple(M.square(row, side)), row, side) for row in (7750, 7850, 7950) for side in ("west", "east")}   # the six that front Elm to Court, and their squares
RESERVE = 20.0                      # the drawing's reserve each side of the middle: the pads were set out from it
LEAST_FORECOURT, OFF_WATER = 3.0, 10.0                      # item 776's
LANES, LANE, TURN = 4, 3.5, 4.3
OUTER = 14.05                       # the middle line to the walk's back (item 787)
CELL = 100.0


def load(*p):
    return json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))


def nodes(name):
    """The building nodes of a block scene: (name, x, z)."""
    text = open(os.path.join(ROOT, "mods", "base", "blocks", name + ".tscn"), encoding="utf-8").read()
    out = []
    for m in re.finditer(r'\[node name="([^"]+)" parent="Buildings"[^\]]*\]\s*\ntransform = Transform3D\(([^)]*)\)', text):
        v = [float(q) for q in m[2].split(",")]
        out.append((m[1], v[9], v[11]))
    return out


def drawn(row, side):
    """What the drawing puts on a pad: name -> (how far its origin stands from the strip's middle, and its front)."""
    mid = M.square(row, side)[0] * CELL
    m, c = (1 if side == "west" else -1), M.center(row, side)
    if c is None:
        (name, _, x, _, _), front, _ = M.plan(row, side)
        out = {name.title().replace(" ", ""): (abs(mid + x - X), abs(mid + front - X))}
    else:
        out = {b[0]: (abs(mid + b[2] - X), min(abs(mid + q - X) for q in b[6])) for b in c[0]}
    x = M.pylon_at(row, side)[0]
    out["Sign"] = (abs(mid + x - X), abs(mid + x + m * M.PYLON_W / 2 - X))
    return out


def along(a, b):
    """How far a road's segment runs along the strip: the metres of z it covers while over the strip's paving and walks."""
    (x0, z0), (x1, z1) = a[:2], b[:2]
    lo, hi = 0.0, 1.0
    for p, q, least, most in ((x0, x1, X - OUTER, X + OUTER), (z0, z1, ELM, COURT)):
        if abs(q - p) < 1e-9:
            if not least < p < most:
                return 0.0
            continue
        t0, t1 = sorted(((least - p) / (q - p), (most - p) / (q - p)))
        lo, hi = max(lo, t0), min(hi, t1)
    return max(0.0, hi - lo) * abs(z1 - z0)


def main():
    brk = ([a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")] or [None])[0]
    m, looks = load("mods", "base", "maps", "region.json"), load("mods", "base", "ways", "ways_look.json")
    if brk == "twice":                                      # a second way of the strip's name (Codex, row 491)
        m["ways"].insert(0, dict(next(w for w in m["ways"] if w["name"] == "oxgate_strip"), run=[[0.0, 0.0], [100.0, 0.0]]))
    named = [w["name"] for w in m["ways"]]
    ways = {w["name"]: w for w in m["ways"]}
    lights = m["traffic_lights"]
    fails = []

    def check(what, ok, detail=""):
        print("%s  %s%s" % ("ok  " if ok else "FAIL", what, ": " + detail if detail else ""))
        if not ok:
            fails.append(what)

    twice = sorted({n for n in named if named.count(n) > 1})
    check("every way has a name of its own", not twice, ", ".join(twice) or "%d ways" % len(named))
    strip, north, south = ways.get("oxgate_strip"), ways.get("col_-4_2"), ways.get("col_-4_2_south")
    if brk == "name":
        strip = None
    if not (strip and north and south):
        check("the strip and the road each side of it are on the map", False)
        print("OXGATE_STRIP_ROAD: FAIL")
        return 1
    if brk == "gap":
        south["run"] = south["run"][1:]
    if brk == "narrow":
        strip["lanes"] = 2
    if brk == "raised":
        looks[strip["kind"]]["median_color"] = "#888888"
    if brk == "dark":
        lights["also"] = []
    if brk == "low":
        strip["run"][1].append(12.0)
    if brk == "shift":                                      # University's crossing 30 m to the east (Codex, row 487)
        strip["run"][1][0] += 30.0
    if brk == "double":                                     # a second road over the strip, corner to corner (row 487)
        ways["made_road"] = {"name": "made_road", "kind": "country", "lanes": 2, "run": [[X, ELM], [X, COURT]]}
    if brk == "slab":                                       # and one that starts and ends far outside it, 5 m off its middle
        ways["made_road"] = {"name": "made_road", "kind": "country", "lanes": 2, "run": [[X + 5, ELM - 900], [X + 5, COURT + 900]]}
    if brk == "pad":                                        # Oxgate Motors' pad missing (row 487)
        m["cells"] = [c for c in m["cells"] if c["block"] != "base:oxgate_strip_3w"]
    if brk in ("river", "river_near"):
        z = 7800.0 if brk == "river" else 7750.0
        m["rivers"].append({"name": "made_river", "width": 60.0, "run": [[-6550.0, z], [-6350.0, z]]})
    if brk == "pond":                                       # a square of water where University Plaza's neighbour stands
        m["waters"].append({"name": "made_pond", "level": 29.0, "cells": [[-64, 79]]})
    run = strip["run"]
    want = [[X, z] for z in (ELM, UNIVERSITY, MAIN, COURT)]
    check("it goes through the middle of Elm, University, Main and Court", [p[:2] for p in run] == want, " ".join("%g,%g" % tuple(p[:2]) for p in run))
    check("the country road meets it at each end, with no gap", north["run"][-1] == run[0] and south["run"][0] == run[-1])
    others = [(n, w["run"] + ([w["run"][0]] if w.get("closed") else [])) for n, w in ways.items() if n != "oxgate_strip"]
    grid = [(r_["run"] if isinstance(r_, dict) else r_) for r_ in m["roads"] + m["main_roads"]]
    others += [("the grid's road %s" % r_[0], [[(i - .5) * CELL, (j - .5) * CELL] for i, j in r_]) for r_ in grid]
    over = [(n, sum(along(a, b) for a, b in zip(r_, r_[1:]))) for n, r_ in others]
    over = ["%s, %.0f m" % q for q in over if q[1] > 1.0]
    check("no other road is laid along it", not over, "; ".join(over) or "%d looked at" % len(others))
    look = looks.get(strip["kind"], {})
    half = (strip["lanes"] * LANE + strip.get("median", 0.0)) / 2
    outer = half + look.get("shoulder", 0) + look.get("kerb", {}).get("width", 0) + look.get("kerb", {}).get("pavement", 0)
    check("four lanes and a 4.3 m turning lane, %.2f m from the middle to the walk's back" % OUTER,
          strip["lanes"] == LANES and strip.get("median") == TURN and abs(outer - OUTER) < 0.01, "%.2f m" % outer)
    check("the turning lane is paint, not a raised median", "median_color" not in look)
    check("it lies on the land all the way", all(len(p) == 2 for p in run))
    corner = [round(X / CELL + 0.5), round(MAIN / CELL + 0.5)]
    crossing = [n for n, w in ways.items() if any(p[:2] == [X, MAIN] for p in w["run"])]
    check("signals at Main Street, where the two roads cross", corner in lights.get("also", []) and len(crossing) == 2, ", ".join(crossing))
    mast = [k for k in lights["masts"] if strip["kind"] in k["kinds"] and half * 2 >= k.get("min_width", 0)]
    check("on mast arms over the lanes", bool(mast) and "mast" in mast[0]["model"])

    # The strip's own pads: which blocks stand on it is read from the map.
    if brk == "swap":                                       # Motors' pad and University Plaza's changed over (row 491)
        for c in m["cells"]:
            c["block"] = {"base:oxgate_strip_3w": "base:oxgate_strip_4w", "base:oxgate_strip_4w": "base:oxgate_strip_3w"}.get(c["block"], c["block"])
    seen, near, there, ahead = 0, [], {}, []
    for c in m["cells"]:
        i, j = c["at"]
        if abs(abs(i * CELL - X) - CELL / 2) > 1 or not ELM < j * CELL < COURT:
            continue
        block = c["block"].split(":")[1]
        there.setdefault(block, []).append((i, j))
        plan = drawn(*PADS[block][1:]) if block in PADS else {}
        for name, x, z in nodes(block):
            seen += 1
            if brk == "sign" and name == "Sign":
                x *= 1.35
            if brk == "built" and name == "OutBank":        # a bank put 14 m nearer the road than it is drawn
                x += 14.0 if i * CELL < X else -14.0
            if brk == "cafe" and block.endswith("3e") and name.startswith("OutFastFood"):     # Gully's 10 m nearer (row 491)
                x -= 10.0
            off = abs(i * CELL + x - X)
            of = max((n for n in plan if name.startswith(n)), key=len, default=None)
            if of is None:
                ahead.append("%s %s is on no drawing" % (block, name))
                continue
            front = off - (plan[of][0] - plan[of][1])       # as built: its origin, less the drawn way from origin to front
            if front < OUTER:
                near.append("%s %s, its front %.1f m from the middle" % (block, name, front))
            if front < plan[of][1] - 0.05:
                ahead.append("%s %s, its front %.1f m from the middle, drawn at %.1f" % (block, name, front, plan[of][1]))
    check("no building or sign of its pads on the verge or the walk", seen > 0 and not near, "; ".join(near) or "%d things looked at" % seen)
    wrong = ["%s at %s, not %s" % (n, there.get(n, "no square"), PADS[n][0]) for n in PADS if there.get(n) != [PADS[n][0]]] + sorted(set(there) - set(PADS))
    check("all six pads front it, each on its own square", not wrong, "; ".join(wrong) or "%d" % len(there))
    edge = 11.0 if brk == "forecourt" else RESERVE          # (measured from the lots' edge, not the reserve: 9 m deeper)
    fore = [f for f in R.forecourts(X - edge, X + edge) if f["block"] in PADS]
    off_line = ["%s %.1f m, drawn %.1f" % (f["block"], f["forecourt"], f["want"]) for f in fore
                if abs(f["forecourt"] - f["want"]) > 0.05 or f["forecourt"] < LEAST_FORECOURT]
    check("their forecourts are the drawing's, 3 m or more behind the reserve", len(fore) == len(PADS) and not off_line and outer <= RESERVE,
          "; ".join(off_line) or "least %.1f m; the walk's back is %.2f m inside the reserve" % (min(f["forecourt"] for f in fore), RESERVE - outer))
    check("no building or sign as built stands ahead of its drawn front", not ahead, "; ".join(ahead))
    paved, wet = half + look.get("shoulder", 0), []
    legs = list(zip([p[:2] for p in run], [p[:2] for p in run[1:]]))
    for r_ in m["rivers"] + m["canals"]:
        course = [q[:2] for q in r_["run"]]
        wet.append((min(R.seg_seg(a, b, c, d) for a, b in legs for c, d in zip(course, course[1:])) - float(r_.get("width", 10.0)) / 2 - paved, r_.get("name", "?")))
    for w in m["waters"]:
        wet.append((min(R.seg_dist([max((i - .5) * CELL, min((i + .5) * CELL, X)), z], [X, ELM], [X, COURT]) if not (j - .5) * CELL < ELM < (j + .5) * CELL else
                        max(0.0, abs(i * CELL - X) - CELL / 2) for i, j in w["cells"] for z in ((j - .5) * CELL, (j + .5) * CELL)) - paved, w.get("name", "?")))
    check("clear of the water by 10 m", bool(wet) and min(wet)[0] >= OFF_WATER, "nearest %s, %.0f m from the paving" % (min(wet)[1], min(wet)[0]))
    print("OXGATE_STRIP_ROAD: %s" % ("FAIL (%d)" % len(fails) if fails else "PASS"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
