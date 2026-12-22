#!/usr/bin/env python3
"""Oxgate's highway through the crossroads stretch, as a road input of its own (item 776; docs/towns/oxgate.md,
detail drawing 6; tools/plan_oxgate_crossroads.py).

    python3 tools/region_oxgate_strip.py                  checks the stretch (OXGATE_STRIP: PASS / FAIL)
    python3 tools/region_oxgate_strip.py --json           prints the stretch as region.json would hold it
    python3 tools/region_oxgate_strip.py --break=median|forecourt|bounds|empty|river|river_near   a made fault, which must FAIL

Today col_-4_2 (x -6450) is two lanes from end to end. The signed-off drawing makes it four 3.5 m lanes with a
5 m raised median from Station Street (z 7650) to the mall's drive (z 8250), signals at Station Street, Main
(z 7950) and the mall's drive, 300 m apart, and right-in right-out at every other side street (no gap in the
median there). The strip's pads (tools/make_oxgate_crossroads.py) are drawn with their forecourts measured from
the highway's planned 40 m reserve, x -6470 west and -6430 east; today they are paved to the square's lot edge,
9 m nearer the road. This module says where each forecourt ends once the road is widened.

It is an input only: tools/make_region.py does not read it yet and mods/base/maps/region.json is not written
from it. One combined integration follows, with the water and rail input (item 777), on Gemini's word.
The stretch lies in the map section country_south_west (tools/map_sections.json), not oxgate.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan_oxgate_crossroads as C                          # noqa: E402  (the drawing)
import make_oxgate_crossroads as M                          # noqa: E402  (the pads)
import check_section as S                                   # noqa: E402  (who owns a place)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
SECTION = "country_south_west"
WAY = "col_-4_2"
X = C.HWY_X                                                 # -6450
Z0, Z1 = 7650.0, 8250.0                                     # the strip: Station Street's signal to the mall's drive's
LANES, LANE, MEDIAN = 4, 3.5, 5.0
RESERVE = C.W_HWY                                           # 40 m between the pads' planned edges
PAVEMENT = 4.0                                              # the least verge and pavement each side, inside the reserve
SIGNALS = [(7650.0, "Station Street"), (7950.0, "Main Street"), (8250.0, "Mall Drive")]
SIGNAL_GAP = 300.0
ER_DOOR = C.ER_DOOR                                         # the hospital's ambulance entrance, on Station Street
FIRE_LANE = [[-6339.0, 7775.0], [-6061.0, 7775.0]]         # the hospital's drive, a fire lane (the drawing's "works")
FIRE_W = C.W_DRIVE
CLEAR = 10.0                                                # the least gap from the road's paving to the river or a fire lane


def strip(brk=None):
    """The stretch, shaped as a region.json way, with what the way list cannot hold yet beside it."""
    x, z0, z1 = X, Z0, Z1
    if brk == "bounds":                                     # the strip's bounds moved off the road
        x, z0, z1 = X + 400.0, Z0 + 2000.0, Z1 + 2000.0
    run = [[x, z0 + k * 100.0] for k in range(int(round((z1 - z0) / 100.0)) + 1)]
    if brk == "empty":
        run = []
    edge = RESERVE / 2
    if brk == "forecourt":                                  # the pads left where they are today: the lot's edge
        edge = (M.CELL / 2 - M.LOT)                         # 11 m from the middle line, the forecourt 9 m deeper
    return {
        "name": WAY + "_oxgate", "of": WAY, "kind": "country", "run": run,
        "lanes": LANES, "lane": LANE, "median": 0.0 if brk == "median" else MEDIAN, "median_raised": brk != "median",
        "speed": 20, "rank": 1,
        "reserve": [x - edge, x + edge],
        "signals": [[x, z, nm] for z, nm in SIGNALS if z0 <= z <= z1],
        "median_gaps": [z for z, _ in SIGNALS if z0 <= z <= z1],
        "right_in_right_out": [z for z in side_streets() if z0 <= z <= z1 and z not in [s for s, _ in SIGNALS]],
        "forecourts": forecourts(x - edge, x + edge),
    }


def side_streets():
    """Where the drawing's side streets meet the highway, by z."""
    out = set()
    for s in C.street_list():
        a, b = s["line"][0], s["line"][-1]
        meets = min(a[0], b[0]) - 0.5 <= X <= max(a[0], b[0]) + 0.5 or min(abs(a[0] - X), abs(b[0] - X)) <= C.W_HWY / 2 + 0.5
        if s["kind"] in ("street", "existing") and a[1] == b[1] and meets:
            out.add(float(a[1]))
    return sorted(out)


def forecourts(west_edge, east_edge):
    """For each pad that fronts the stretch: its building's front and the forecourt to the road's reserve."""
    out = []
    for row in C.ROWS:
        if row + 100 <= Z0 or row >= Z1:
            continue
        for side in ("west", "east"):
            name, w, d, fore = C.STRIP[row][0 if side == "west" else 1]
            sq = M.square(row, side)
            mid = sq[0] * M.CELL
            sgn = 1 if side == "west" else -1
            edge = west_edge if side == "west" else east_edge
            if M.center(row, side) is not None:             # a shopping center: its outparcels behind a planted strip
                c = M.center(row, side)[0]
                outs = [b for b in c if b[0].startswith("Out")]
                fronts = [mid + (max(b[6]) if side == "west" else min(b[6])) for b in outs]   # (as the drawing lays them)
                near = max(fronts) if side == "west" else min(fronts)
                out.append({"block": M.block_name(row, side), "kind": "center", "front": round(near, 2),
                            "edge": edge, "forecourt": round(sgn * (edge - near), 2),
                            "want": round(sgn * (C.HWY_X - sgn * C.W_HWY / 2 - near), 2)})   # the drawing's planted strip
            else:
                _, front, _ = M.plan(row, side)
                fx = mid + front
                out.append({"block": M.block_name(row, side), "kind": "pad", "name": name, "front": round(fx, 2),
                            "edge": edge, "forecourt": round(sgn * (edge - fx), 2), "want": float(fore)})
    return out


def seg_dist(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dz * dz
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / L)) if L else 0.0
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)


def seg_cross(a, b, c, d):
    """Whether segments ab and cd meet (touching counts)."""
    def side(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    s1, s2, s3, s4 = side(a, b, c), side(a, b, d), side(c, d, a), side(c, d, b)
    if s1 * s2 < 0 and s3 * s4 < 0:
        return True
    return (s1 == 0 and seg_dist(c, a, b) < 1e-9) or (s2 == 0 and seg_dist(d, a, b) < 1e-9) \
        or (s3 == 0 and seg_dist(a, c, d) < 1e-9) or (s4 == 0 and seg_dist(b, c, d) < 1e-9)


def seg_seg(a, b, c, d):
    """The least distance between segments ab and cd: 0 where they cross (Codex row 287: the endpoints alone
    missed a river running straight across the road)."""
    if seg_cross(a, b, c, d):
        return 0.0
    return min(seg_dist(a, c, d), seg_dist(b, c, d), seg_dist(c, a, b), seg_dist(d, a, b))


def check(brk=None):
    m = json.load(open(MAP, encoding="utf-8"))
    if brk in ("river", "river_near"):                      # a made 60 m river across the road (Codex row 287),
        zr = 7800.0 if brk == "river" else 7750.0           # and the same one at z 7750, which must also FAIL
        m.setdefault("rivers", []).append({"name": "made_river_" + brk, "width": 60.0,
                                           "run": [[-6550.0, zr], [-6350.0, zr]]})
    cfg = json.load(open(S.SECTIONS, encoding="utf-8"))
    secs = S.Sections(cfg, m)
    st = strip(brk)
    run = st["run"]
    ok = True

    def res(name, good, why):
        nonlocal ok
        ok = ok and bool(good)
        print("  %-34s %s  %s" % (name, "pass" if good else "FAIL", why))

    # Where: every point of the stretch on today's col_-4_2, inside the strip's exact bounds, and in the section.
    today = [w for w in m["ways"] if w["name"] == WAY][0]["run"]
    on = [p for p in run if any(seg_dist(p, a, b) < 0.1 for a, b in zip(today, today[1:]))]
    bounded = bool(run) and abs(run[0][1] - Z0) < 0.1 and abs(run[-1][1] - Z1) < 0.1 and all(abs(p[0] - X) < 0.1 for p in run)
    res("on the highway, the exact bounds", run and len(on) == len(run) and bounded,
        "%d of %d points on %s, from z %s to %s (wanted x %d, z %d to %d)" % (len(on), len(run), WAY,
        run[0][1] if run else "-", run[-1][1] if run else "-", X, Z0, Z1))
    owners = [secs.point_owner(p[0], p[1], m["ways"]) for p in run]
    cover = sum(1 for o in owners if o == SECTION)
    res("in its section", cover > 0 and cover == len(run),
        "%d of %d points in %s%s" % (cover, len(run), SECTION, "" if cover == len(run) else " (others: %s)" % sorted(set(map(str, owners)) - {SECTION})))
    # The road: four 3.5 m lanes, a raised 5 m median, inside the 40 m reserve with a pavement each side.
    paved = (st["lanes"] * st["lane"] + st["median"]) / 2
    res("four lanes", st["lanes"] == 4 and abs(st["lane"] - 3.5) < 0.01, "%d lanes of %.1f m (today %d)" % (st["lanes"], st["lane"], [w for w in m["ways"] if w["name"] == WAY][0]["lanes"]))
    res("a raised median", st["median"] >= 5.0 and st["median_raised"], "%.1f m, %s" % (st["median"], "raised" if st["median_raised"] else "NONE"))
    verge = (st["reserve"][1] - st["reserve"][0]) / 2 - paved
    res("inside its reserve", verge >= PAVEMENT, "%.1f m paved each side of the middle, %.1f m of verge and pavement to the pads" % (paved, verge))
    # Signals: Station Street, Main and the mall's drive, 300 m apart, each on a side street; gaps in the median only there.
    zs = [s[1] for s in st["signals"]]
    gaps = [b - a for a, b in zip(zs, zs[1:])]
    streets = side_streets()
    res("signals 300 m apart", zs == [float(z) for z in C.SIGNALS] and all(abs(g - SIGNAL_GAP) < 0.1 for g in gaps) and all(z in streets for z in zs),
        "%d at z %s, %s m apart" % (len(zs), "/".join("%d" % z for z in zs), "/".join("%d" % g for g in gaps)))
    riro = st["right_in_right_out"]
    want_riro = [z for z in streets if Z0 < z < Z1 and z not in C.SIGNALS]
    res("right-in right-out elsewhere", riro == want_riro and set(st["median_gaps"]) == set(zs) and not set(riro) & set(st["median_gaps"]),
        "%d side streets with no gap in the median (z %s); median gaps at the signals only" % (len(riro), "/".join("%d" % z for z in riro)))
    # The forecourts: each pad's building front the drawing's forecourt back from the road's reserve.
    fc = st["forecourts"]
    pads = [f for f in fc if f["kind"] == "pad"]
    off = [(f["block"], f["forecourt"], f["want"]) for f in pads if abs(f["forecourt"] - f["want"]) > 0.05]
    cen = [f for f in fc if f["kind"] == "center"]
    short = [(f["block"], f["forecourt"], f["want"]) for f in cen if f["forecourt"] < 3.0 or abs(f["forecourt"] - f["want"]) > 0.05]
    res("forecourts lined up", fc and not off and not short,
        "%d pads at the drawing's forecourt, %d centers' outparcels at its planted strip, 3 m or more%s" % (len(pads) - len(off), len(cen) - len(short),
        (": off %s" % off[:3]) if off else (": short %s" % short[:3]) if short else ""))
    # Keep clear: the ambulance's door and the hospital's fire lane, untouched by the widened road.
    if run:
        a, b = [run[0][0], run[0][1]], [run[-1][0], run[-1][1]]
        er = seg_dist(ER_DOOR, a, b) - paved
        fire = seg_seg(a, b, FIRE_LANE[0], FIRE_LANE[1]) - paved - FIRE_W / 2
        sig = any(abs(z - ER_DOOR[1] + C.D.W_STREET / 2) < 0.1 for z in zs)
    else:
        er = fire = -1.0
        sig = False
    res("the ambulance's access", er >= CLEAR and sig, "its door %.0f m from the paving, its own signal at Station Street: %s" % (er, "yes" if sig else "NO"))
    res("the fire lane at z 7775", fire >= CLEAR, "%.0f m of ground between the paving and the fire lane" % fire)
    # The river and the other waters: the road's paving keeps off them.
    near = []
    for kind in ("rivers", "canals"):
        for r in m.get(kind, []):
            half = float(r.get("width", 10.0)) / 2
            d = min((seg_seg(p, q, c, e) for p, q in zip(run, run[1:]) for c, e in zip(r["run"], r["run"][1:])), default=-1.0)
            near.append((r.get("name", kind), d - half - paved))
    for wa in m.get("waters", []):
        d = min((seg_seg(p, q, [(c[0] - 0.5) * 100, (c[1] - 0.5) * 100], [(c[0] + 0.5) * 100, (c[1] + 0.5) * 100])
                 for p, q in zip(run, run[1:]) for c in wa["cells"]), default=-1.0)
        near.append((wa.get("name", "water"), d - paved))
    closest = min(near, key=lambda t: t[1]) if near else ("none", -1.0)
    res("clear of the river", run and near and closest[1] >= CLEAR, "nearest water %s, %.0f m from the paving" % closest)
    print("OXGATE_STRIP: %s (%s, x %d, z %d to %d)" % ("PASS" if ok else "FAIL", SECTION, X, Z0, Z1))
    return ok


def main():
    brk = None
    for a in sys.argv[1:]:
        if a.startswith("--break="):
            brk = a.split("=", 1)[1]
    if "--json" in sys.argv:
        print(json.dumps(strip(brk), indent=1))
        return 0
    return 0 if check(brk) else 1


if __name__ == "__main__":
    sys.exit(main())
