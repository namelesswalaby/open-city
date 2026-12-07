"""Where Stanehollow's pit blocks stand on the Old Hole (the PC's item 59; DEVLOG Windows 98).

    python tools/check_pit_places.py [--map=mods/base/maps/region.json] [--break=shift]

In the game every piece of a block scene stands on the land at its own zero (core/city.gd,
_stand_pieces), so each zero in tools/make_quarry_pit.py must be where the level it belongs to
is level: 3 m (a face's width) or more inside that level's line and 3 m or more outside the next
level's line. This reads the map's earthwork record (stanehollow_quarry) and checks each:
  C1 the bench: the conveyor's foot, the headwall's zero, the magazine, the drill rig and the cut
     blocks on the top bench (58.0);
  C2 the crane: the derrick's foot on the land (3 m or more outside the rim), its block hanging
     over the top bench, the bench's cut blocks on the top bench;
  C3 the slip: the slip's zero at the top of the map's last ramp (within 1 m), the drowned lorry
     on that ramp, the pump house on the dry floor (inside the floor's line, outside the flooded
     floor's);
  C4 the Leap: the ledge's zero on the rim (within 0.5 m), the signs and the fence on the land, and
     the gap's middle over the sump's hole (inside the hole's line, 3 m or more in).
Ends CHECK_PIT: PASS or FAIL. --break=shift moves every zero 12 m east: it must FAIL.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_quarry_pit as P

FACE = 3.0


def depth_in(line, p):
    """How far inside the closed line the point is (negative outside)."""
    x, z = p
    inside = False
    best = 1e9
    n = len(line)
    for i in range(n):
        (x0, z0), (x1, z1) = line[i], line[(i + 1) % n]
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0):
            inside = not inside
        dx, dz = x1 - x0, z1 - z0
        t = max(0.0, min(1.0, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz)))
        best = min(best, math.hypot(x - x0 - t * dx, z - z0 - t * dz))
    return best if inside else -best


def main():
    path = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
    shift = 0.0
    for a in sys.argv[1:]:
        if a.startswith("--map="):
            path = a.split("=", 1)[1]
        elif a == "--break=shift":
            shift = 12.0
    m = json.load(open(path, encoding="utf-8"))
    rec = next((e for e in m.get("earthworks", []) if e.get("name") == "stanehollow_quarry"), None)
    if rec is None:
        print("CHECK_PIT: FAIL (the map has no stanehollow_quarry earthwork)")
        return 1
    lv = {float(l["y"]): [tuple(p) for p in l["line"]] for l in rec["levels"]}
    top, mid, floor, wet, hole = lv[58.0], lv[46.0], lv[38.5], lv[33.0], lv[26.0]
    failed = 0

    def w(sq, p):
        return (100 * sq[0] + p[0] + shift, 100 * sq[1] + p[1])

    def say(ok, what):
        nonlocal failed
        print("PIT_PLACE %s: %s" % ("ok" if ok else "FAIL", what))
        failed += 0 if ok else 1

    def on_level(name, p, inner, outer):
        d_in, d_out = depth_in(inner, p), (-depth_in(outer, p) if outer else 99.0)
        return d_in >= FACE and d_out >= FACE, "%s at (%.0f, %.0f): %.1f m inside its level, %.1f m clear of the next" % (name, p[0], p[1], d_in, d_out)

    b = (75, 53)
    zeros = [("the conveyor's foot", P.FOOT), ("the headwall", P.HEADWALL), ("the magazine", P.MAGAZINE), ("the drill rig", P.RIG)]
    zeros += [("cut blocks %d" % (i + 1), (x, z)) for i, (x, z, _t) in enumerate(P.STACKS_BENCH)]
    for name, p in zeros:
        ok, text = on_level(name, w(b, p), top, mid)
        say(ok, "C1 the bench: " + text)
    c = (77, 53)
    d = w(c, P.DERRICK)
    say(-depth_in(top, d) >= FACE, "C2 the crane: the derrick's foot at (%.0f, %.0f) is %.1f m outside the rim, on the land" % (d[0], d[1], -depth_in(top, d)))
    tip = (P.DERRICK[0], P.DERRICK[1] + 22.0 * math.cos(math.radians(30.0)))
    ok, text = on_level("the hanging block", w(c, tip), top, mid)
    say(ok, "C2 the crane: " + text)
    for i, (x, z, _t) in enumerate(P.STACKS_CRANE):
        p = w(c, (x, z))
        if depth_in(top, p) < 0:
            say(-depth_in(top, p) >= FACE, "C2 the crane: cut blocks %d on the land, %.1f m outside the rim" % (i + 1, -depth_in(top, p)))
        else:
            ok, text = on_level("cut blocks %d" % (i + 1), p, top, mid)
            say(ok, "C2 the crane: " + text)
    s = (76, 55)
    ramp = next((r for r in rec["ramps"] if float(r["run"][-1][2]) < 37.0), None)
    st = w(s, P.SLIP_TOP)
    say(ramp is not None and math.hypot(st[0] - ramp["run"][0][0], st[1] - ramp["run"][0][1]) <= 1.0,
        "C3 the slip: its zero at (%.0f, %.0f), the ramp into the water starts at %s" % (st[0], st[1], ramp["run"][0][:2] if ramp else None))
    if ramp:
        a, z1 = ramp["run"][0], ramp["run"][-1]
        lp = w(s, P.LORRY_AT)
        ax, az, bx, bz = a[0], a[1], z1[0], z1[1]
        t = ((lp[0] - ax) * (bx - ax) + (lp[1] - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)
        off = abs((lp[0] - ax) * (bz - az) - (lp[1] - az) * (bx - ax)) / math.hypot(bx - ax, bz - az)
        say(0.0 < t < 1.0 and off < 1.0, "C3 the slip: the drowned lorry on the ramp, %.0f%% of the way down and %.1f m off its line" % (100 * t, off))
    ok, text = on_level("the pump house", w(s, P.PUMP), floor, wet)
    say(ok, "C3 the slip: " + text)
    L = (78, 56)
    lip = w(L, P.LIP)
    say(abs(depth_in(top, lip)) <= 0.5, "C4 the Leap: the ledge's zero at (%.1f, %.1f) is %.2f m from the rim" % (lip[0], lip[1], abs(depth_in(top, lip))))
    outside = [w(L, p) for p in P.SIGNS_LEAP + [P.SIGN_EAST]] + [w(L, (at[0], at[2])) for _n, _r, _x, at in P.leap_fence()]
    worst = min(-depth_in(top, p) for p in outside)
    say(worst >= 2.0, "C4 the Leap: the signs and %d fence pieces stand on the land, the nearest %.1f m outside the rim" % (len(outside) - 3, worst))
    g = w(L, P.leap_at(P.GAP_MID, -10.0))
    say(depth_in(hole, g) >= FACE, "C4 the Leap: 10 m out from the gap's middle, (%.0f, %.0f), is %.1f m inside the sump's hole (26.0, under 11 m of water)" % (g[0], g[1], depth_in(hole, g)))
    print("CHECK_PIT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
