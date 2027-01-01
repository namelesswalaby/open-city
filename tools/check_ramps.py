"""Item 660: every ramp of a map measured against Indiana's ramp terminals (docs/ramps.md, from the Indiana
Design Manual, Chapter 48). Reads only the map file.

Run:  python tools/check_ramps.py [mods/base/maps/region.json]      ends "RAMPS: PASS" or "RAMPS: FAIL" (exit 1)
      python tools/check_ramps.py --selftest                         a ramp built to the rules passes and today's
                                                                     kind fails, or it prints "RAMPS SELFTEST: FAIL"

For each ramp, at its end on a motorway (the place it shares with a motorway's run):
  T1  it leaves (or joins) the motorway at the outer lane's edge, not the middle line: its shared place lies at
      least the median's half plus the lanes one way (less 0.5 m) from the motorway's middle line
  T2  its divergence (or merge) angle to the motorway is at most 2.5 degrees (INDOT: 2 deg 17' 26", 25:1, 48-4.01(03);
      an entrance's 50:1 merge taper is flatter, 48-4.02(02))
  T3  it runs beside the motorway, within a lane and a shoulder of its outer edge, for at least 335 m from that place
      (an exit: a 300 ft taper and an 800 ft parallel lane, 48-4.01(02) and (04)); an entrance at least 183 m
      (its 600 ft merge taper, 48-4.02(02); the acceleration lane before it, Figure 48-4H, is not read and not judged)
Not judged here: the land under the ramp, its grades (5% at most, 48-5.04(01)), the gore's noses, the crossroad's end.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LANE = 3.5
MOST_ANGLE = 2.5
EXIT_BESIDE = (300 + 800) * 0.3048
ENTRANCE_BESIDE = 600 * 0.3048
SHOULDER = 3.0


def unit(v):
    d = math.hypot(v[0], v[1])
    return (v[0] / d, v[1] / d) if d > 1e-9 else (0.0, 0.0)


def nearest_on(run, p):
    """The distance from p to a polyline, and the unit tangent there."""
    best = (1e18, (1.0, 0.0))
    for a, b in zip(run, run[1:]):
        ab = (b[0] - a[0], b[1] - a[1])
        L2 = ab[0] ** 2 + ab[1] ** 2
        if L2 < 1e-9:
            continue
        t = max(0.0, min(1.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / L2))
        q = (a[0] + ab[0] * t, a[1] + ab[1] * t)
        d = math.hypot(p[0] - q[0], p[1] - q[1])
        if d < best[0]:
            best = (d, unit(ab))
    return best


def judge(ways):
    motorways = [w for w in ways if w.get("kind") == "motorway"]
    lines, bad = [], 0
    for r in ways:
        if r.get("kind") != "ramp":
            continue
        run = [(p[0], p[1]) for p in r["run"]]
        found = None
        for end, order in ((0, run), (len(run) - 1, list(reversed(run)))):
            for m in motorways:
                d, tan = nearest_on([(p[0], p[1]) for p in m["run"]], run[end])
                if d < 20.0:
                    found = (m, order, end == 0, d, tan)
                    break
            if found:
                break
        if not found:
            lines.append("  --   %s: no end on a motorway (not judged)" % r["name"])
            continue
        m, order, leaves, d0, tan = found
        each = int(m.get("lanes", 6)) // 2
        lane = float(m.get("lane_width", LANE))
        edge = float(m.get("median", 0.0)) / 2 + each * lane
        t1 = d0 >= edge - 0.5
        step = unit((order[1][0] - order[0][0], order[1][1] - order[0][1]))
        ang = math.degrees(math.acos(max(-1.0, min(1.0, abs(step[0] * tan[0] + step[1] * tan[1])))))
        t2 = ang <= MOST_ANGLE
        beside, along = 0.0, 0.0
        mrun = [(p[0], p[1]) for p in m["run"]]
        for a, b in zip(order, order[1:]):
            dd, _ = nearest_on(mrun, b)
            if dd > edge + lane + SHOULDER:
                break
            along += math.dist(a, b)
        beside = along
        need = EXIT_BESIDE if leaves else ENTRANCE_BESIDE
        t3 = beside >= need
        ok = t1 and t2 and t3
        bad += 0 if ok else 1
        lines.append("  %s %s %s: %s; from the middle line %.1f m (the outer edge is %.1f) [T1 %s]; angle %.1f deg (%.1f at most) [T2 %s]; beside the motorway %.0f m (%.0f at least) [T3 %s]" % (
            "ok  " if ok else "FAIL", r["name"], "on " + m["name"], "an exit" if leaves else "an entrance",
            d0, edge, "ok" if t1 else "FAIL", ang, MOST_ANGLE, "ok" if t2 else "FAIL", beside, need, "ok" if t3 else "FAIL"))
    return lines, bad


def selftest():
    """A motorway along x, one ramp built to the rules (it leaves the outer edge, runs 340 m beside it at 1.5
    degrees out, then turns away) and one built as today's (from the middle line at 12 degrees)."""
    mw = {"name": "mw", "kind": "motorway", "lanes": 6, "median": 4.0, "run": [[x, 0.0] for x in range(0, 2001, 100)]}
    edge = 2.0 + 3 * LANE
    good = [[500.0, edge]]
    for k in range(1, 18):
        good.append([500.0 + 20.0 * k, edge + 20.0 * k * math.tan(math.radians(1.5)) * 0.5])
    good += [[good[-1][0] + 40.0, good[-1][1] + 30.0], [good[-1][0] + 70.0, good[-1][1] + 90.0]]
    today = [[500.0, 0.0]] + [[500.0 + 40.0 * k * math.cos(math.radians(12)), 40.0 * k * math.sin(math.radians(12))] for k in range(1, 8)]
    l1, b1 = judge([mw, {"name": "good", "kind": "ramp", "run": good}])
    l2, b2 = judge([mw, {"name": "today", "kind": "ramp", "run": today}])
    for l in l1 + l2:
        print(l)
    ok = b1 == 0 and b2 == 1
    print("RAMPS SELFTEST: %s (a ramp to the rules %s, one like today's %s)" % ("PASS" if ok else "FAIL", "passes" if b1 == 0 else "FAILS", "fails" if b2 else "PASSES"))
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(HERE, "..", "mods", "base", "maps", "region.json"))
    m = json.load(open(path, encoding="utf-8"))
    lines, bad = judge(m.get("ways", []))
    for l in lines:
        print(l)
    judged = sum(1 for l in lines if not l.startswith("  --"))
    print("%d ramps judged, %d fail (docs/ramps.md: Indiana Design Manual, Chapter 48)" % (judged, bad))
    print("RAMPS: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
